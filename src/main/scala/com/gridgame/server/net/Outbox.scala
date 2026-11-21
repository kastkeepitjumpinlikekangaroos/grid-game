package com.gridgame.server.net

import com.gridgame.common.Constants
import com.gridgame.common.model.Player
import com.gridgame.common.observability.Attrs
import com.gridgame.common.observability.Metrics
import com.gridgame.common.protocol.Packet
import com.gridgame.common.protocol.PacketBatch
import com.gridgame.common.protocol.PacketSigner
import com.gridgame.common.protocol.PacketType
import io.netty.buffer.Unpooled
import io.netty.channel.Channel
import io.netty.channel.WriteBufferWaterMark
import io.netty.channel.socket.DatagramPacket

import java.util.concurrent.atomic.AtomicInteger

/**
 * Everything the server sends goes out through here: to a player over the transport its packet
 * type names, signed with that player's session token — or unsigned before they have one — and
 * counted in the metrics. The server's own packets are numbered from one counter ([[nextSeq]]).
 *
 * By TCP a packet goes as a frame of its own. By UDP everything goes as a batch (PacketBatch): a
 * match keeps what each of its players is to be sent by datagram until its tick ends ([[UdpBatches]])
 * and hands it here as one ([[sendBatch]]); a UDP packet sent any other way is a batch of one.
 */
final class Outbox(sessions: Sessions) {
  @volatile private var udpChannel: Channel = _
  private val sequenceNumber = new AtomicInteger(0)

  /** The channel UDP packets are sent from: the server binds the real one; tests attach their own
    * to see what each player is sent. It is given the backlog past which datagrams are dropped
    * rather than kept ([[UdpBacklogBytes]]). */
  def attachUdpChannel(ch: Channel): Unit = {
    ch.config().setWriteBufferWaterMark(new WriteBufferWaterMark(Outbox.UdpBacklogBytes / 2, Outbox.UdpBacklogBytes))
    udpChannel = ch
  }

  /** How many datagrams were dropped, not sent, with the socket's backlog full: a server saying
    * more than its one UDP thread can send. */
  def datagramsDropped: Long = dropped.get()
  private val dropped = new java.util.concurrent.atomic.AtomicLong()

  /** The number the server's next packet carries. */
  def nextSeq(): Int = sequenceNumber.getAndIncrement() & 0x7FFFFFFF

  /** Send a packet to a player, over the transport its type names. */
  def send(packet: Packet, player: Player): Unit = {
    if (packet.getType.tcp) {
      val ch = activeTcp(player)
      if (ch != null) {
        val data = signedFor(packet.serialize(), player)
        ch.writeAndFlush(Unpooled.wrappedBuffer(data))
        Metrics.packetsSent.add(1L, Attrs.packet(packet.getType))
        Metrics.bandwidthBytes.add(data.length.toLong, Attrs.DirOut)
      }
    } else {
      sendDatagrams(player, Array(packet.serialize()), 1, flush = true)
    }
  }

  /** Send a packet over a particular TCP channel, signed with that channel's session (a login's
    * replies, and the first packets of a join). */
  def sendVia(packet: Packet, channel: Channel): Unit = {
    if (channel != null && channel.isActive) {
      val payload = packet.serialize()
      val token = sessions.channelToToken.get(channel)
      val data = if (token != null) PacketSigner.sign(payload, token) else padToPacketSize(payload)
      channel.writeAndFlush(Unpooled.wrappedBuffer(data))
      Metrics.packetsSent.add(1L, Attrs.packet(packet.getType))
      Metrics.bandwidthBytes.add(data.length.toLong, Attrs.DirOut)
    }
  }

  /** Send a packet over the player's TCP channel whatever its type: a heartbeat's echo, which
    * keeps the client's TCP read timeout from firing. The packet is only made if the channel is
    * open to take it. Not counted, as it never was. */
  def sendOverTcp(player: Player)(packet: => Packet): Unit = {
    val ch = activeTcp(player)
    if (ch != null) ch.writeAndFlush(Unpooled.wrappedBuffer(signedFor(packet.serialize(), player)))
  }

  /** Resolve the {type, transport} attribute set for a serialized payload's first byte.
   *  Returns the UNKNOWN sentinel if the byte doesn't match a known packet type. */
  private def rawSendAttrs(data: Array[Byte], isTcp: Boolean): io.opentelemetry.api.common.Attributes = {
    if (data.length == 0) return if (isTcp) Attrs.UnknownPacket else Attrs.UnknownPacketUdp
    try Attrs.packet(PacketType.fromId(data(0)))
    catch { case _: Throwable => if (isTcp) Attrs.UnknownPacket else Attrs.UnknownPacketUdp }
  }

  /** Send pre-serialized packet bytes to a player. Serialization is done once by the caller. By UDP,
    * a batch of one: a match's datagrams go through its UdpBatches instead. */
  def sendRaw(data: Array[Byte], isTcp: Boolean, player: Player): Unit = {
    if (isTcp) {
      val ch = activeTcp(player)
      if (ch != null) {
        val signed = signedFor(data, player)
        ch.writeAndFlush(Unpooled.wrappedBuffer(signed))
        Metrics.packetsSent.add(1L, rawSendAttrs(data, isTcp = true))
        Metrics.bandwidthBytes.add(signed.length.toLong, Attrs.DirOut)
      }
    } else sendDatagrams(player, Array(data), 1, flush = true)
  }

  /** Buffered send: write without flushing. Call flush() or flushUdp() after a batch. */
  def sendRawBuffered(data: Array[Byte], isTcp: Boolean, player: Player): Unit = {
    if (isTcp) {
      val ch = activeTcp(player)
      if (ch != null) {
        val signed = signedFor(data, player)
        ch.write(Unpooled.wrappedBuffer(signed))
        Metrics.packetsSent.add(1L, rawSendAttrs(data, isTcp = true))
        Metrics.bandwidthBytes.add(signed.length.toLong, Attrs.DirOut)
      }
    } else sendDatagrams(player, Array(data), 1, flush = false)
  }

  /**
   * The packets `payloads(0)` to `payloads(n - 1)` (each a packet's 64 bytes, or a step's eleven in
   * a world told by range) to `player` by UDP, as few datagrams as carry them (PacketBatch.MaxBody
   * to a datagram: 18 whole packets), each signed once with the player's token. Written, not flushed: a tick hands every player theirs and then flushes once
   * ([[flushUdp]]). Nothing goes to a player with no UDP address (a bot, or a client not yet heard
   * from).
   */
  def sendBatch(player: Player, payloads: Array[Array[Byte]], n: Int): Unit =
    sendDatagrams(player, payloads, n, flush = false)

  private def sendDatagrams(player: Player, payloads: Array[Array[Byte]], n: Int, flush: Boolean): Unit = {
    val addr = player.getUdpAddress
    val ch = udpChannel
    if (addr == null || ch == null || n <= 0) return
    // More waiting to go than the socket's one thread is getting through: dropped, as a datagram
    // may be, and counted. Kept, the backlog grew without end — every tick adds to it faster than
    // it drains — until the server had no memory left, every player's updates seconds old by then.
    // What is lost is said again within moments (a step by the next, a state every few seconds)
    if (!ch.isWritable) {
      dropped.addAndGet((n + PacketBatch.MaxPackets - 1) / PacketBatch.MaxPackets)
      Metrics.packetsDropped.add(n.toLong, Attrs.ReasonUdpBacklog)
      return
    }
    val token = sessions.sessionTokens.get(player.getId)
    var from = 0
    while (from < n) {
      val count = PacketBatch.fitting(payloads, from, n)
      val data = PacketBatch.sign(payloads, from, count, token)
      val dgram = new DatagramPacket(Unpooled.wrappedBuffer(data), addr)
      if (flush) ch.writeAndFlush(dgram) else ch.write(dgram)
      Metrics.datagramsSent.add(1L)
      Metrics.bandwidthBytes.add(data.length.toLong, Attrs.DirOut)
      // Counted a run of one type at a time: a datagram is mostly two types, and a world's tick
      // sends tens of thousands of them
      var i = from
      while (i < from + count) {
        val kind = payloads(i)(0)
        var run = 1
        while (i + run < from + count && payloads(i + run)(0) == kind) run += 1
        Metrics.packetsSent.add(run.toLong, rawSendAttrs(payloads(i), isTcp = false))
        i += run
      }
      from += count
    }
  }

  /** Flush a player's TCP channel after buffered writes. */
  def flush(player: Player): Unit = {
    val ch = activeTcp(player)
    if (ch != null) ch.flush()
  }

  /** Flush the server UDP channel after buffered writes. */
  def flushUdp(): Unit = {
    val ch = udpChannel
    if (ch != null) ch.flush()
  }

  /** The player's TCP channel, if it is open. */
  private def activeTcp(player: Player): Channel = {
    val raw = player.getTcpChannel
    if (raw == null) null
    else {
      val ch = raw.asInstanceOf[Channel]
      if (ch.isActive) ch else null
    }
  }

  /** A packet's 64 bytes as they go to the player by TCP: signed with their token, or padded to size
    * before they have one. */
  private def signedFor(payload: Array[Byte], player: Player): Array[Byte] = {
    val token = sessions.sessionTokens.get(player.getId)
    if (token != null) PacketSigner.sign(payload, token) else padToPacketSize(payload)
  }

  /** Pad a 64-byte payload to 80 bytes (for pre-auth packets without HMAC). */
  private def padToPacketSize(payload: Array[Byte]): Array[Byte] = {
    if (payload.length == Constants.PACKET_SIZE) return payload
    val padded = new Array[Byte](Constants.PACKET_SIZE)
    System.arraycopy(payload, 0, padded, 0, Math.min(payload.length, Constants.PACKET_PAYLOAD_SIZE))
    padded
  }
}

object Outbox {
  /**
   * How much may wait on the UDP socket before datagrams are dropped instead of added to it: 32MB,
   * a second or so of the most one thread sends. A tick's datagrams are written in one burst, tens
   * of megabytes a second from a full world, so the mark sits well clear of a healthy burst.
   */
  val UdpBacklogBytes: Int = 32 * 1024 * 1024
}
