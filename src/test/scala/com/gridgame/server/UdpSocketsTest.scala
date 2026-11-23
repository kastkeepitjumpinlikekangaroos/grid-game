package com.gridgame.server

import com.gridgame.common.model.{Player, Position}
import com.gridgame.common.protocol._
import com.gridgame.server.net.{Outbox, PacketRouter, RateLimiter, ReplayGuard, ServerNetwork, Sessions, UdpHandler}
import io.netty.channel._
import io.netty.channel.socket.DatagramPacket
import org.junit.Assert._
import org.junit.{After, Test}

import java.net.{DatagramSocket, InetAddress, InetSocketAddress, SocketTimeoutException}
import java.util.UUID
import java.util.concurrent.{ConcurrentLinkedQueue, TimeUnit}
import java.util.concurrent.atomic.AtomicInteger
import scala.collection.mutable
import scala.jdk.CollectionConverters._

/**
 * The server's UDP sockets, real ones on loopback (ServerNetwork.bindUdpSockets, Outbox;
 * plans/mmo-scale-1-udp-threads.md): several on the one port, a thread each, as GRIDGAME_UDP_THREADS
 * binds them. A player's datagrams all leave by one socket, in the order sent, and every one from the
 * server's address and port; the players are shared out; whatever arrives on any socket is handled;
 * one socket full drops only its own players' datagrams. Each socket's pipeline has a recorder in
 * front of its handler, which notes every datagram written through that socket and every one read.
 */
class UdpSocketsTest {
  private val loopback = InetAddress.getLoopbackAddress
  private val rateLimiter = new RateLimiter()
  private val replay = new ReplayGuard()
  private val sessions = new Sessions(rateLimiter, replay)
  private var seq = 0
  private def nextSeq(): Int = { seq += 1; seq }

  /** What went through each socket: written (to whom, the first packet's number) and read. */
  private final case class Written(socket: Int, to: InetSocketAddress, firstSeq: Int)
  private val written = new ConcurrentLinkedQueue[Written]()
  private val readOn = new ConcurrentLinkedQueue[Integer]()
  /** What the UDP handlers passed on, by player. */
  private val handled = new ConcurrentLinkedQueue[UUID]()

  private val router = new PacketRouter {
    def handleIncomingPacket(packet: Packet, tcpCh: Channel, udpSender: InetSocketAddress): Unit = handled.add(packet.getPlayerId)
    def handleDisconnect(channel: Channel): Unit = ()
  }

  private var group: EventLoopGroup = _
  private val clients = mutable.Buffer[DatagramSocket]()

  @After def close(): Unit = {
    clients.foreach(_.close())
    if (group != null) group.shutdownGracefully(0, 1, TimeUnit.SECONDS).sync()
  }

  /** `count` sockets as the server binds them, each with a recorder ahead of its real UdpHandler. */
  private def bind(count: Int, sharePort: Boolean = ServerNetwork.canSharePort): Seq[Channel] = {
    group = ServerNetwork.udpLoops(count)
    val index = new AtomicInteger()
    ServerNetwork.bindUdpSockets(group, 0, count, () => {
      val i = index.getAndIncrement()
      new ChannelInitializer[Channel] {
        def initChannel(ch: Channel): Unit = ch.pipeline().addLast(recorder(i), new UdpHandler(sessions, rateLimiter, replay, router))
      }
    }, sharePort)
  }

  private def recorder(socket: Int): ChannelDuplexHandler = new ChannelDuplexHandler {
    override def write(ctx: ChannelHandlerContext, msg: AnyRef, promise: ChannelPromise): Unit = {
      msg match {
        case d: DatagramPacket =>
          val c = d.content()
          // A batch's first packet's number: bytes [3, 7) of the datagram ([0] marker, [1] count, then the packet)
          written.add(Written(socket, d.recipient(), c.getInt(c.readerIndex() + 3)))
        case _ =>
      }
      ctx.write(msg, promise)
    }
    override def channelRead(ctx: ChannelHandlerContext, msg: AnyRef): Unit = {
      readOn.add(Integer.valueOf(socket))
      ctx.fireChannelRead(msg)
    }
  }

  /** A player with a session token and a client socket of their own on loopback. */
  private def player(id: UUID = UUID.randomUUID()): (Player, DatagramSocket, Array[Byte]) = {
    val client = new DatagramSocket(0, loopback)
    client.setSoTimeout(3000)
    clients += client
    val p = new Player(id, s"p${clients.size}", new Position(10, 10), 0, 100, 100)
    p.setUdpAddress(new InetSocketAddress(loopback, client.getLocalPort))
    val token = Array.fill[Byte](32)((clients.size * 7).toByte)
    sessions.sessionTokens.put(id, token)
    sessions.playerTcpAddresses.put(id, loopback)
    (p, client, token)
  }

  /** `n` updates about the player, numbered in order, as a tick keeps them. */
  private def updates(p: Player, n: Int): Array[Array[Byte]] = Array.fill(n) {
    new PlayerUpdatePacket(nextSeq(), p.getId, Packet.getCurrentTimestamp, new Position(10, 10), 0, 100, 0, 0,
      0.toByte, 0.toByte, 0).serialize()
  }

  /** What a client hears, `count` datagrams (or fewer, by the timeout): who each came from and the
    * numbers of the packets in it, its signature checked. */
  private def hear(client: DatagramSocket, token: Array[Byte], count: Int): Seq[(InetSocketAddress, Seq[Int])] = {
    val got = mutable.Buffer[(InetSocketAddress, Seq[Int])]()
    val buf = new Array[Byte](2048)
    try while (got.size < count) {
      val d = new java.net.DatagramPacket(buf, buf.length)
      client.receive(d)
      val packets = PacketBatch.verify(d.getData, d.getLength, token)
      assertNotNull("a datagram signed with the player's token", packets)
      got += ((d.getSocketAddress.asInstanceOf[InetSocketAddress], packets.toSeq.map(p => PacketSerializer.deserialize(p).getSequenceNumber)))
    } catch { case _: SocketTimeoutException => }
    got.toSeq
  }

  @Test def severalSocketsShareTheOnePort(): Unit = {
    val channels = bind(4)
    if (!ServerNetwork.canSharePort) return // (Windows: one socket, below)
    assertEquals(4, channels.size)
    val ports = channels.map(_.localAddress().asInstanceOf[InetSocketAddress].getPort).toSet
    assertEquals("one port", 1, ports.size)
    assertTrue(channels.forall(ServerNetwork.sharesPort))
    // Each on a loop of its own
    assertEquals(4, channels.map(_.eventLoop()).toSet.size)
  }

  @Test def aPlayersDatagramsAllLeaveByOneSocketInTheOrderSentFromTheServersAddress(): Unit = {
    for (onSockets <- Seq(true, false)) {
      written.clear()
      val channels = bind(4)
      val outbox = new Outbox(sessions, signOnSocketThreads = onSockets)
      outbox.attachUdpChannels(channels)
      val port = channels.head.localAddress().asInstanceOf[InetSocketAddress].getPort
      // (A count the sockets don't divide: a socket taken in turn can't come round to the same player)
      val players = Seq.fill(23)(player())
      // Five ticks: 40 packets each (three datagrams), everyone's noted, then one flush
      val sent = mutable.Map[UUID, mutable.Buffer[Int]]()
      for (_ <- 0 until 5) {
        for ((p, _, _) <- players) {
          val batch = updates(p, 40)
          sent.getOrElseUpdate(p.getId, mutable.Buffer()) ++= batch.map(b => PacketSerializer.deserialize(b).getSequenceNumber)
          outbox.sendBatch(p, batch, batch.length)
        }
        outbox.flushUdp()
      }
      for ((p, client, token) <- players) {
        val heard = hear(client, token, 15)
        assertEquals(s"${p.getName}: three datagrams a tick, five ticks", 15, heard.size)
        assertTrue("every one from the server's address and port",
          heard.forall { case (from, _) => from.getPort == port && from.getAddress.isLoopbackAddress })
        assertEquals("every packet, in the order sent", sent(p.getId).toSeq, heard.flatMap(_._2))
        val by = written.asScala.filter(_.to == p.getUdpAddress).map(_.socket).toSet
        assertEquals(s"${p.getName}'s datagrams left by one socket (signed on ${if (onSockets) "the sockets' threads" else "the caller"})", 1, by.size)
        assertEquals("the one the Outbox picks for them", Outbox.socketOf(p.getId, channels.size), by.head)
      }
      close()
      clients.clear()
    }
  }

  @Test def thePlayersAreSharedOutAmongTheSockets(): Unit = {
    val channels = bind(4)
    val outbox = new Outbox(sessions)
    outbox.attachUdpChannels(channels)
    // Ids whose hashes go round the four sockets
    val players = (0 until 16).map(i => player(new UUID(1L, i.toLong)))
    for ((p, _, _) <- players) { val b = updates(p, 1); outbox.sendBatch(p, b, 1) }
    outbox.flushUdp()
    players.foreach { case (_, client, token) => assertEquals(1, hear(client, token, 1).size) }
    val perSocket = written.asScala.groupBy(_.socket).map { case (s, w) => s -> w.size }
    assertEquals(s"every socket sends for some: $perSocket", channels.size, perSocket.size)
    assertTrue(s"and none for all: $perSocket", perSocket.values.forall(_ == 4))
  }

  @Test def oneFlushSendsEverySocketItsDatagramsOfTheTick(): Unit = {
    // A flush that skipped a socket written to would leave its players a tick behind
    val channels = bind(4)
    val outbox = new Outbox(sessions)
    outbox.attachUdpChannels(channels)
    val players = (0 until 8).map(i => player(new UUID(2L, i.toLong)))
    val sent = players.map { case (p, _, _) => val b = updates(p, 5); outbox.sendBatch(p, b, 5); p.getId -> b.map(x => PacketSerializer.deserialize(x).getSequenceNumber).toSeq }.toMap
    outbox.flushUdp()
    for ((p, client, token) <- players)
      assertEquals(s"${p.getName} has everything since the last tick", sent(p.getId), hear(client, token, 1).flatMap(_._2))
  }

  @Test def aTickBiggerThanAHandOffGoesOutWholeAndInOrder(): Unit = {
    // A big tick goes to the socket's thread as it is noted (Outbox.HandOffBytes at a time), not
    // whole at the flush: every player still has everything, in order, nothing lost at a seam
    val channels = bind(1)
    val outbox = new Outbox(sessions)
    outbox.attachUdpChannels(channels)
    val players = Seq.fill(60)(player())
    val each = 300 // 17 datagrams of 18 whole packets; 60 players' are 1.2MB, more than a hand-off
    assertTrue(60L * each * 64 > Outbox.HandOffBytes)
    val sent = players.map { case (p, _, _) =>
      val b = updates(p, each)
      outbox.sendBatch(p, b, b.length, b.map(_.length).sum)
      p.getId -> b.map(x => PacketSerializer.deserialize(x).getSequenceNumber).toSeq
    }.toMap
    outbox.flushUdp()
    for ((p, client, token) <- players)
      assertEquals(s"${p.getName}: everything, in order", sent(p.getId), hear(client, token, 17).flatMap(_._2))
    assertEquals(0L, outbox.datagramsDropped)
  }

  @Test def aDatagramArrivingOnAnySocketIsHandled(): Unit = {
    val channels = bind(4)
    val (p, client, token) = player()
    // Each socket handed a signed datagram as if it had arrived there
    for (ch <- channels) {
      val data = PacketSigner.sign(new HeartbeatPacket(nextSeq(), p.getId).serialize(), token)
      ch.eventLoop().submit(new Runnable {
        def run(): Unit = ch.pipeline().fireChannelRead(new DatagramPacket(io.netty.buffer.Unpooled.wrappedBuffer(data),
          ch.localAddress().asInstanceOf[InetSocketAddress], p.getUdpAddress))
      }).sync()
    }
    assertEquals("each socket's handler checked and passed on what it read", channels.size, readOn.size)
    assertEquals(Seq.fill(channels.size)(p.getId), handled.asScala.toSeq)

    // And for real, from many players' sockets: whichever socket the system hands each to (Linux
    // shares them out by the sender's address and port; a Mac gives one socket all of them)
    handled.clear(); readOn.clear()
    val port = channels.head.localAddress().asInstanceOf[InetSocketAddress].getPort
    val senders = (0 until 32).map(_ => player())
    for ((q, c, t) <- senders) {
      val data = PacketSigner.sign(new HeartbeatPacket(nextSeq(), q.getId).serialize(), t)
      c.send(new java.net.DatagramPacket(data, data.length, new InetSocketAddress(loopback, port)))
    }
    val deadline = System.currentTimeMillis() + 3000
    while (handled.size < senders.size && System.currentTimeMillis() < deadline) Thread.sleep(10)
    assertEquals("every one handled", senders.map(_._1.getId).toSet, handled.asScala.toSet)
    println(s"UdpSocketsTest: 32 senders' datagrams arrived on ${readOn.asScala.toSet.size} of ${channels.size} sockets " +
      s"(${System.getProperty("os.name")})")
  }

  @Test def oneSocketFullDropsOnlyItsOwnPlayersDatagramsCounted(): Unit = {
    val channels = bind(4)
    val outbox = new Outbox(sessions)
    outbox.attachUdpChannels(channels)
    val players = (0 until 8).map(i => player(new UUID(3L, i.toLong)))
    val full = Outbox.socketOf(players.head._1.getId, channels.size)
    // That socket can take no more (as past its backlog)
    val stuck = channels(full)
    stuck.eventLoop().submit(new Runnable { def run(): Unit = stuck.unsafe().outboundBuffer().setUserDefinedWritability(1, false) }).sync()
    val before = outbox.datagramsDropped
    for ((p, _, _) <- players) { val b = updates(p, 20); outbox.sendBatch(p, b, b.length) } // two datagrams each
    outbox.flushUdp()
    val onFull = players.filter { case (p, _, _) => Outbox.socketOf(p.getId, channels.size) == full }
    for ((p, client, token) <- players) {
      val heard = hear(client, token, 2)
      if (onFull.exists(_._1 eq p)) assertEquals(s"${p.getName}, on the full socket: nothing", 0, heard.size)
      else assertEquals(s"${p.getName}, on another: both", 2, heard.size)
    }
    assertEquals("the full socket's players' datagrams counted as dropped", before + 2 * onFull.size, outbox.datagramsDropped)
  }

  @Test def anOutboxWithNowhereToSendWritesNothingAndCountsWhatItWouldHaveSent(): Unit = {
    // The world bench's --send=none (plans/mmo-scale-2-relays.md, *Before building anything*): the
    // same ticks through one that sends nowhere and one that sends, on the same sockets
    val channels = bind(2)
    val nowhere = new Outbox(sessions, sendsNowhere = true)
    nowhere.attachUdpChannels(channels)
    val real = new Outbox(sessions)
    real.attachUdpChannels(channels)
    val players = (0 until 6).map(i => player(new UUID(4L, i.toLong)))
    // Whole packets and a world's eleven-byte steps, a datagram's worth and more for some
    val ticks = players.zipWithIndex.map { case ((p, _, _), i) =>
      val whole = updates(p, 3 + 7 * i)
      val steps = Array.fill(5 * i)(PlayerStepPacket.short(nextSeq(), 1 + i, 10, 10))
      p -> (whole ++ steps)
    }
    for ((p, b) <- ticks) nowhere.sendBatch(p, b, b.length, b.map(_.length).sum)
    nowhere.flushUdp()
    channels.foreach(_.eventLoop().submit(new Runnable { def run(): Unit = () }).sync())
    assertTrue("nothing written to any socket", written.isEmpty)
    assertEquals("nothing dropped", 0L, nowhere.datagramsDropped)
    // What the one that sends sends, as its players' sockets hear it
    for ((p, b) <- ticks) real.sendBatch(p, b, b.length, b.map(_.length).sum)
    real.flushUdp()
    var datagrams = 0L
    var bytes = 0L
    val buf = new Array[Byte](2048)
    for ((_, client, _) <- players) {
      try while (true) {
        val d = new java.net.DatagramPacket(buf, buf.length)
        client.setSoTimeout(500)
        client.receive(d)
        datagrams += 1
        bytes += d.getLength
      } catch { case _: SocketTimeoutException => }
    }
    assertTrue(s"some players more than one datagram ($datagrams for ${players.size})", datagrams > players.size)
    assertEquals("as many datagrams counted as were sent", datagrams, nowhere.datagramsSentNowhere)
    assertEquals("and their bytes", bytes, nowhere.bytesSentNowhere)
    // By TCP, a frame counted and nothing written
    val (p, _, _) = players.head
    val tcp = new io.netty.channel.embedded.EmbeddedChannel()
    p.setTcpChannel(tcp)
    nowhere.sendRaw(updates(p, 1).head, isTcp = true, p)
    nowhere.sendRawBuffered(updates(p, 1).head, isTcp = true, p)
    nowhere.flush(p)
    assertNull("nothing written by TCP", tcp.readOutbound[AnyRef]())
    assertEquals(2L, nowhere.framesSentNowhere)
  }

  @Test def oneSocketIsAsItWas(): Unit = {
    val channels = bind(1)
    assertEquals(1, channels.size)
    assertFalse("no port shared", ServerNetwork.sharesPort(channels.head))
    val outbox = new Outbox(sessions)
    outbox.attachUdpChannels(channels)
    val players = Seq.fill(4)(player())
    val sent = players.map { case (p, _, _) => val b = updates(p, 30); outbox.sendBatch(p, b, b.length); p.getId -> b.map(x => PacketSerializer.deserialize(x).getSequenceNumber).toSeq }.toMap
    outbox.flushUdp()
    for ((p, client, token) <- players) assertEquals(sent(p.getId), hear(client, token, 2).flatMap(_._2))
  }

  @Test def aSystemThatCantShareAPortGetsOneSocket(): Unit = {
    val channels = bind(4, sharePort = false)
    assertEquals(1, channels.size)
  }

  @Test def howManyThreadsAServerTakes(): Unit = {
    def wanted(env: Map[String, String], cores: Int) = ServerNetwork.udpThreadsWanted(k => env.getOrElse(k, null), cores)
    assertEquals("what GRIDGAME_UDP_THREADS says", 3, wanted(Map("GRIDGAME_UDP_THREADS" -> "3"), 8))
    assertEquals("one at least", 1, wanted(Map("GRIDGAME_UDP_THREADS" -> "0"), 8))
    assertEquals("nonsense is the default", wanted(Map.empty, 8), wanted(Map("GRIDGAME_UDP_THREADS" -> "lots"), 8))
    assertEquals("by default half the cores", 2, wanted(Map.empty, 4))
    assertEquals("four at most", 4, wanted(Map.empty, 8))
    assertEquals(4, wanted(Map.empty, 64))
    assertEquals("one on a machine of one or two cores", 1, wanted(Map.empty, 2))
    assertEquals(1, wanted(Map.empty, 1))
  }
}
