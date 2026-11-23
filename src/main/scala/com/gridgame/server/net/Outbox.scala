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
import io.netty.channel.VoidChannelPromise
import io.netty.channel.WriteBufferWaterMark
import io.netty.channel.socket.DatagramPacket

import java.net.InetSocketAddress
import java.util.UUID
import java.util.concurrent.atomic.AtomicInteger
import java.util.concurrent.atomic.AtomicLong

/**
 * Everything the server sends goes out through here: to a player over the transport its packet
 * type names, signed with that player's session token — or unsigned before they have one — and
 * counted in the metrics. The server's own packets are numbered from one counter ([[nextSeq]]).
 *
 * By TCP a packet goes as a frame of its own. By UDP everything goes as a batch (PacketBatch): a
 * match keeps what each of its players is to be sent by datagram until its tick ends ([[UdpBatches]])
 * and hands it here as one ([[sendBatch]]); a UDP packet sent any other way is a batch of one.
 *
 * UDP leaves by one of the server's sockets on its port (ServerNetwork binds one or several, a thread
 * each), and **a player's datagrams always by the same one** (a hash of their id: [[socketOf]]), so a
 * tick's second datagram to them never overtakes its first. A tick's datagrams are only noted by
 * whoever hands them over ([[sendBatch]]: a match's tick, the world's pass), and handed to the
 * socket's thread a task at a time — every [[HandOffBytes]] as they are noted, and the rest when the
 * tick flushes ([[flushUdp]]) — which **signs and writes them on the socket's own thread**
 * (`signOnSocketThreads`; the benches can have the caller sign, as it once did). Signed on the tick's
 * thread, the signature and the hand-off to Netty were 40% of a full world's tick
 * (plans/mmo-scale-1-udp-threads.md). A datagram sent any other way (a correction, a join's first
 * word) is signed and written by its caller at once, as it always was.
 *
 * One with nowhere to send (`sendsNowhere`: the world bench's `--send=none`, never a server's) signs
 * nothing and writes nothing, to no socket or connection: each packet is counted as what it would have
 * been — by UDP the datagrams it would have made and their bytes, by TCP its frame — and let go of
 * ([[datagramsSentNowhere]]). What is left of a server then is everything but its sending
 * (plans/mmo-scale-2-relays.md, *Before building anything*).
 */
final class Outbox(sessions: Sessions, signOnSocketThreads: Boolean = true, sendsNowhere: Boolean = false) {
  import Outbox._

  @volatile private var sockets: Array[UdpSocket] = new Array[UdpSocket](0)
  private val sequenceNumber = new AtomicInteger(0)

  // With nowhere to send: what would have been sent
  private val nowhereDatagrams = new java.util.concurrent.atomic.LongAdder()
  private val nowhereBytes = new java.util.concurrent.atomic.LongAdder()
  private val nowhereFrames = new java.util.concurrent.atomic.LongAdder()
  /** With nowhere to send: the datagrams it would have sent, their bytes (each a batch: its header,
    * its packets and its signature), and the frames it would have written by TCP. */
  def datagramsSentNowhere: Long = nowhereDatagrams.sum
  def bytesSentNowhere: Long = nowhereBytes.sum
  def framesSentNowhere: Long = nowhereFrames.sum

  /** A frame that would have gone to the player by TCP, had they a connection open to take it. */
  private def frameNowhere(player: Player): Unit = if (activeTcp(player) != null) nowhereFrames.increment()

  /** The datagrams `payloads(0 until n)` would have made, counted and let go of. */
  private def datagramsNowhere(payloads: Array[Array[Byte]], n: Int): Unit = {
    var from = 0
    var datagrams = 0L
    var bytes = 0L
    while (from < n) {
      val count = PacketBatch.fitting(payloads, from, n)
      var i = from
      while (i < from + count) { bytes += payloads(i).length; i += 1 }
      bytes += PacketBatch.sizeOf(0)
      datagrams += 1
      from += count
    }
    nowhereDatagrams.add(datagrams)
    nowhereBytes.add(bytes)
  }

  /** The sockets UDP is sent from, all on the one port: the server binds the real ones; tests attach
    * their own to see what each player is sent. Each is given the backlog past which datagrams are
    * dropped rather than kept ([[UdpBacklogBytes]]). */
  def attachUdpChannels(channels: Seq[Channel]): Unit = {
    require(channels.nonEmpty, "no UDP socket to attach")
    sockets = channels.map { ch =>
      ch.config().setWriteBufferWaterMark(new WriteBufferWaterMark(UdpBacklogBytes / 2, UdpBacklogBytes))
      new UdpSocket(ch)
    }.toArray
  }

  /** One socket to send UDP from (a test's own). */
  def attachUdpChannel(ch: Channel): Unit = attachUdpChannels(Seq(ch))

  /** How many sockets UDP is sent from. */
  def udpSockets: Int = sockets.length

  /** The socket a player's datagrams leave by: always the same one (a test asks). */
  private[server] def udpChannelOf(playerId: UUID): Channel = {
    val all = sockets
    if (all.length == 0) null else all(socketOf(playerId, all.length)).ch
  }

  /** The `i`th socket (of `udpSockets`), or null with none: a world's listeners' half for that
    * socket's players plays on its thread (game/Nearby). */
  private[server] def udpChannelAt(i: Int): Channel = {
    val all = sockets
    if (all.length == 0) null else all(Math.floorMod(i, all.length)).ch
  }

  /** How many datagrams were dropped, not sent, with a socket's backlog full: a server saying more
    * than its UDP threads can send. */
  def datagramsDropped: Long = dropped.get()
  private val dropped = new AtomicLong()

  /** Bytes of datagrams noted for each socket and not yet written to it (the world bench watches). */
  private[server] def notedBytes: Array[Long] = sockets.map(_.notedBytes)

  /** The number the server's next packet carries. */
  def nextSeq(): Int = sequenceNumber.getAndIncrement() & 0x7FFFFFFF

  /** Send a packet to a player, over the transport its type names. */
  def send(packet: Packet, player: Player): Unit = {
    if (packet.getType.tcp) {
      val ch = activeTcp(player)
      if (sendsNowhere) { if (ch != null) nowhereFrames.increment() }
      else if (ch != null) {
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
    if (sendsNowhere) { if (channel != null && channel.isActive) nowhereFrames.increment() }
    else if (channel != null && channel.isActive) {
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
    if (sendsNowhere) { if (ch != null) nowhereFrames.increment() }
    else if (ch != null) ch.writeAndFlush(Unpooled.wrappedBuffer(signedFor(packet.serialize(), player)))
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
      if (sendsNowhere) { if (ch != null) nowhereFrames.increment() }
      else if (ch != null) {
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
      if (sendsNowhere) { if (ch != null) nowhereFrames.increment() }
      else if (ch != null) {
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
   * to a datagram: 18 whole packets), each signed once with the player's token. Noted, not sent: a
   * tick hands every player theirs and then flushes once ([[flushUdp]]), which has each socket's
   * thread sign and write what was noted for it. The caller may use `payloads` again once this
   * returns (the references are copied; the arrays they point to must never change). `bytes` is how
   * many bytes the packets come to, if the caller has counted them as it kept them (a world's are
   * mostly a step's eleven: counted as whole packets, a tick's worth on one socket looked several
   * times its size, and the backlog's mark dropped datagrams there was room for). Nothing goes to a
   * player with no UDP address (a bot, or a client not yet heard from).
   */
  def sendBatch(player: Player, payloads: Array[Array[Byte]], n: Int, bytes: Int = -1): Unit =
    sendDatagrams(player, payloads, n, flush = false, bytes)

  private def sendDatagrams(player: Player, payloads: Array[Array[Byte]], n: Int, flush: Boolean, bytes: Int = -1): Unit = {
    val addr = player.getUdpAddress
    if (addr == null || n <= 0) return
    if (sendsNowhere) { datagramsNowhere(payloads, n); return }
    val all = sockets
    if (all.length == 0) return
    val socket = all(socketOf(player.getId, all.length))
    val token = sessions.sessionTokens.get(player.getId)
    if (flush || !signOnSocketThreads) socket.writeNow(addr, token, payloads, n, flush)
    else socket.note(addr, token, payloads, n, if (bytes >= 0) bytes.toLong else n.toLong * Constants.PACKET_PAYLOAD_SIZE)
  }

  /** Dropped, not sent: `n` packets, as the datagrams they would have been. */
  private def drop(n: Int): Unit = {
    dropped.addAndGet((n + PacketBatch.MaxPackets - 1) / PacketBatch.MaxPackets)
    Metrics.packetsDropped.add(n.toLong, Attrs.ReasonUdpBacklog)
  }

  /** `datagrams` dropped before they were made: a tick a world's listeners' half played behind, its
    * datagrams never kept (game/Listeners), counted as the backlog's drops are. */
  def countDropped(datagrams: Int): Unit = if (datagrams > 0) {
    dropped.addAndGet(datagrams.toLong)
    Metrics.packetsDropped.add(datagrams.toLong, Attrs.ReasonUdpBacklog)
  }

  /** A datagram's packets counted, a run of one type at a time: what a caller sends itself (a
    * correction, a join's first word, or a tick the bench has the caller sign). What a socket's thread
    * sends of a tick is counted by the slab ([[UdpSocket]]'s `sent`). */
  private def counted(payloads: Array[Array[Byte]], from: Int, count: Int, bytes: Int): Unit = {
    Metrics.datagramsSent.add(1L)
    Metrics.bandwidthBytes.add(bytes.toLong, Attrs.DirOut)
    var i = from
    while (i < from + count) {
      val kind = payloads(i)(0)
      var run = 1
      while (i + run < from + count && payloads(i + run)(0) == kind) run += 1
      Metrics.packetsSent.add(run.toLong, rawSendAttrs(payloads(i), isTcp = false))
      i += run
    }
  }

  /** The metrics' attributes of a packet type by its id (its first byte), as `rawSendAttrs` has them. */
  private def udpAttrsOf(id: Int): io.opentelemetry.api.common.Attributes =
    try Attrs.packet(PacketType.fromId(id.toByte)) catch { case _: Throwable => Attrs.UnknownPacketUdp }

  /**
   * One of the server's UDP sockets, and what is waiting to leave by it. What a tick hands over is
   * noted here ([[note]]) and handed to the socket's own thread a slab at a time, a megabyte's worth
   * as it is noted and the rest when the tick flushes ([[handOff]]), which signs and writes it
   * ([[sendNoted]]); a socket's notes are taken and handed over under its lock, and its thread runs
   * them in the order they came, so nothing said to a player later goes out ahead of what was said
   * before.
   */
  private final class UdpSocket(val ch: Channel) {
    // A write needs no answer: a datagram the system refuses is lost as any datagram may be
    private val void = new VoidChannelPromise(ch, false)
    /** Written by a caller and not yet flushed. */
    @volatile private var written = false
    /** What has been noted since the last hand-over (guarded by this), and slabs done with, to be
      * used again. */
    private var noted = new Slab
    private val spares = new java.util.concurrent.ArrayBlockingQueue[Slab](8)
    /** Bytes noted and not yet written to the socket: with the socket's own backlog, what is waiting
      * to go. */
    private val waiting = new AtomicLong()
    def notedBytes: Long = waiting.get()

    /** What its thread has sent of the slab it is sending: its packets by type (their first byte), and
      * the datagrams and their bytes, told the metrics once the slab is sent ([[sentTold]]), not a
      * datagram at a time — a world's tick is tens of thousands of datagrams, and a call to the metrics
      * a run of a type in each was a tenth of the thread. Its thread's alone. */
    private val sentByType = new Array[Long](32)
    private var sentOtherwise = 0L
    private var sentDatagrams = 0L
    private var sentBytes = 0L

    private def sent(payloads: Array[Array[Byte]], from: Int, count: Int, bytes: Int): Unit = {
      sentDatagrams += 1
      sentBytes += bytes
      var i = from
      while (i < from + count) {
        val id = payloads(i)(0) & 0xFF
        if (id < sentByType.length) sentByType(id) += 1 else sentOtherwise += 1
        i += 1
      }
    }

    private def sentTold(): Unit = if (sentDatagrams > 0) {
      Metrics.datagramsSent.add(sentDatagrams)
      Metrics.bandwidthBytes.add(sentBytes, Attrs.DirOut)
      var id = 0
      while (id < sentByType.length) {
        if (sentByType(id) > 0) { Metrics.packetsSent.add(sentByType(id), udpAttrsOf(id)); sentByType(id) = 0 }
        id += 1
      }
      if (sentOtherwise > 0) { Metrics.packetsSent.add(sentOtherwise, Attrs.UnknownPacketUdp); sentOtherwise = 0 }
      sentDatagrams = 0
      sentBytes = 0
    }

    /** Sign `payloads(0 until n)` here and write them (and flush, or leave that to [[flushUdp]]). */
    def writeNow(addr: InetSocketAddress, token: Array[Byte], payloads: Array[Array[Byte]], n: Int, flush: Boolean): Unit = {
      // More waiting to go than the socket's thread is getting through: dropped, as a datagram may
      // be, and counted. Kept, the backlog grew without end — every tick adds to it faster than it
      // drains — until the server had no memory left, every player's updates seconds old by then.
      // What is lost is said again within moments (a step by the next, a state every few seconds)
      if (!ch.isWritable) { drop(n); return }
      var from = 0
      while (from < n) {
        val count = PacketBatch.fitting(payloads, from, n)
        val data = PacketBatch.sign(payloads, from, count, token)
        val dgram = new DatagramPacket(Unpooled.wrappedBuffer(data), addr)
        if (flush && from + count == n) ch.writeAndFlush(dgram, void) else ch.write(dgram, void)
        counted(payloads, from, count, data.length)
        from += count
      }
      if (!flush) written = true
    }

    /** Keep `payloads(0 until n)` (the references: the arrays never change once said), `body` bytes of
      * them, to be signed and written on the socket's thread when the tick flushes. */
    def note(addr: InetSocketAddress, token: Array[Byte], payloads: Array[Array[Byte]], n: Int, body: Long): Unit = {
      if (!ch.isWritable || waiting.get() >= UdpNotedBytes) { drop(n); return }
      // The datagrams they make: their packets, and a header and a signature each
      val bytes = body + PacketBatch.sizeOf(0).toLong * (body / PacketBatch.MaxBody + 1)
      waiting.addAndGet(bytes)
      synchronized {
        noted.add(addr, token, payloads, n, bytes)
        // A big tick goes to the socket's thread as it is noted, which sends it meanwhile: noted whole
        // first, a burst (a crowd's, a wave of respawns) waited on the tick, and only then on the thread
        if (noted.bytes >= HandOffBytes && !ch.eventLoop().inEventLoop) handOffNow()
      }
    }

    /** Whatever was written by a caller flushed, and what was noted handed to the socket's thread. */
    def flushWritten(): Unit = {
      if (written) {
        written = false
        ch.flush()
      }
      handOff()
    }

    private def handOff(): Unit = synchronized(handOffNow())

    /** What is noted, to the socket's thread (holding this). */
    private def handOffNow(): Unit = {
      if (noted.batches > 0) {
        val slab = noted
        val next = spares.poll()
        noted = if (next != null) next else new Slab
        val loop = ch.eventLoop()
        // (A test's channel runs everything on the caller's thread)
        if (loop.inEventLoop) sendNoted(slab)
        else try loop.execute(new Runnable { def run(): Unit = sendNoted(slab) })
        catch {
          // The socket's thread has stopped (the server is stopping): nothing more goes out by it
          case _: java.util.concurrent.RejectedExecutionException =>
            slab.forEachBatch(n => drop(n))
            waiting.addAndGet(-slab.bytes)
            slab.clear()
        }
      }
    }

    /** On the socket's thread: a tick's noted datagrams signed and written, flushed every
      * [[FlushEvery]] so the first leave as the rest are signed. */
    private def sendNoted(slab: Slab): Unit = {
      try {
        var sinceFlush = 0
        var b = 0
        while (b < slab.batches) {
          val addr = slab.addresses(b)
          val token = slab.tokens(b)
          var from = slab.starts(b)
          val until = from + slab.counts(b)
          // A player's batch that can't be sent (a packet the wrong size for its type: a bug) costs
          // only that player's datagrams, as it did signed on the tick
          try while (from < until) {
            val count = PacketBatch.fitting(slab.refs, from, until)
            if (!ch.isWritable) drop(count)
            else {
              val data = PacketBatch.sign(slab.refs, from, count, token)
              ch.write(new DatagramPacket(Unpooled.wrappedBuffer(data), addr), void)
              sent(slab.refs, from, count, data.length)
              sinceFlush += 1
              if (sinceFlush == FlushEvery) { ch.flush(); sinceFlush = 0 }
            }
            from += count
          } catch {
            case e: Exception => System.err.println(s"UDP: a datagram to $addr couldn't be sent: $e")
          }
          b += 1
        }
        ch.flush()
      } finally {
        sentTold()
        waiting.addAndGet(-slab.bytes)
        slab.clear()
        spares.offer(slab)
      }
    }
  }

  /** Flush a player's TCP channel after buffered writes. */
  def flush(player: Player): Unit = if (!sendsNowhere) {
    val ch = activeTcp(player)
    if (ch != null) ch.flush()
  }

  /** The tick's end: every socket written to since the last flushed, and what was noted for each
    * handed to its thread to be signed and sent. */
  def flushUdp(): Unit = {
    val all = sockets
    var i = 0
    while (i < all.length) { all(i).flushWritten(); i += 1 }
  }

  /** The same for the `i`th socket alone: a world's listeners' half, which sends only to its own
    * socket's players. On that socket's thread, what was noted is signed and written here and now. */
  def flushUdp(i: Int): Unit = {
    val all = sockets
    if (i >= 0 && i < all.length) all(i).flushWritten()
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
   * How much may wait on a UDP socket, written and not yet sent (the socket's own backlog: copies in
   * direct memory), before datagrams are dropped instead of added to it: 32MB. It fills only when the
   * system stops taking them.
   */
  val UdpBacklogBytes: Int = 32 * 1024 * 1024

  /**
   * How much may be noted for a socket and not yet written (the tick's, waiting on the socket's
   * thread) before what is said next is dropped: 64MB, about a tenth of a second of what a socket's
   * thread signs and sends (~1.1KB a datagram at ~1.65µs, epoll). A full world's tick is a few
   * megabytes a socket, a wave of respawns or a crowd's tick several times that: the mark is for a
   * thread that has fallen behind for good, not for a tick's burst. Noted, a datagram is references to
   * packets already made, so the mark costs little memory.
   */
  val UdpNotedBytes: Long = 64L * 1024 * 1024

  /** A socket's notes go to its thread every this many bytes as the tick notes them, so its thread
    * signs and sends while the tick is still noting, as it drained the tick's writes before. */
  val HandOffBytes: Long = 1024 * 1024

  /** How many of a tick's datagrams a socket's thread writes before it flushes them on their way: on
    * Linux's own transport (epoll) a flush's datagrams go to the system in one call, up to 1,024
    * (`sendmmsg`), so not too few; and the first leave as the rest are signed. */
  val FlushEvery = 256

  /** The socket a player's datagrams leave by, of `count`: always the same one for the same player. */
  def socketOf(playerId: UUID, count: Int): Int = Math.floorMod(playerId.hashCode, count)

  /**
   * One socket's datagrams of a tick, noted: each batch the player's address, their token and their
   * packets (the references, one after another in `refs`). Used again once sent, so a world's tick
   * allocates nothing to note what it says.
   */
  private final class Slab {
    var refs = new Array[Array[Byte]](1024)
    var used = 0
    var addresses = new Array[InetSocketAddress](64)
    var tokens = new Array[Array[Byte]](64)
    var starts = new Array[Int](64)
    var counts = new Array[Int](64)
    var batches = 0
    var bytes = 0L

    def add(addr: InetSocketAddress, token: Array[Byte], payloads: Array[Array[Byte]], n: Int, size: Long): Unit = {
      if (used + n > refs.length) refs = java.util.Arrays.copyOf(refs, Math.max(refs.length * 2, used + n))
      System.arraycopy(payloads, 0, refs, used, n)
      if (batches == addresses.length) {
        val more = batches * 2
        addresses = java.util.Arrays.copyOf(addresses, more)
        tokens = java.util.Arrays.copyOf(tokens, more)
        starts = java.util.Arrays.copyOf(starts, more)
        counts = java.util.Arrays.copyOf(counts, more)
      }
      addresses(batches) = addr
      tokens(batches) = token
      starts(batches) = used
      counts(batches) = n
      batches += 1
      used += n
      bytes += size
    }

    /** Each batch's count of packets. */
    def forEachBatch(fn: Int => Unit): Unit = { var b = 0; while (b < batches) { fn(counts(b)); b += 1 } }

    /** Let go of everything noted (it is sent), keeping the arrays. */
    def clear(): Unit = {
      java.util.Arrays.fill(refs.asInstanceOf[Array[AnyRef]], 0, used, null)
      java.util.Arrays.fill(addresses.asInstanceOf[Array[AnyRef]], 0, batches, null)
      java.util.Arrays.fill(tokens.asInstanceOf[Array[AnyRef]], 0, batches, null)
      used = 0
      batches = 0
      bytes = 0L
    }
  }
}
