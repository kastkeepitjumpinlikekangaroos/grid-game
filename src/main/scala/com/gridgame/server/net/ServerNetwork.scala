package com.gridgame.server.net

import com.gridgame.common.Constants
import io.netty.bootstrap.Bootstrap
import io.netty.bootstrap.ServerBootstrap
import io.netty.channel._
import io.netty.channel.epoll.Epoll
import io.netty.channel.epoll.EpollDatagramChannel
import io.netty.channel.epoll.EpollEventLoopGroup
import io.netty.channel.nio.NioEventLoopGroup
import io.netty.channel.socket.SocketChannel
import io.netty.channel.socket.nio.NioChannelOption
import io.netty.channel.socket.nio.NioDatagramChannel
import io.netty.channel.socket.nio.NioServerSocketChannel
import io.netty.channel.unix.UnixChannelOption
import io.netty.handler.codec.LengthFieldBasedFrameDecoder
import io.netty.handler.codec.LengthFieldPrepender
import io.netty.handler.ssl.SslContext
import io.netty.util.concurrent.FastThreadLocalThread

import java.net.InetSocketAddress
import java.net.StandardSocketOptions
import java.util.concurrent.ThreadFactory
import java.util.concurrent.atomic.AtomicInteger
import scala.jdk.CollectionConverters._

/**
 * The server's sockets: TLS over TCP for everything that must arrive, and UDP for what can be lost,
 * both on `port`. Each TCP connection gets a pipeline of TLS, length framing and a [[TcpHandler]].
 *
 * UDP is `udpThreads` sockets on the one port (SO_REUSEPORT), each on an event loop of its own
 * (threads `udp-loop-1`...), each with a [[UdpHandler]] of its own, on Linux's own transport where it
 * can be had (epoll: a flush's datagrams handed to the system many at a call, `sendmmsg`) and NIO
 * everywhere else; [[Outbox]] sends each player's
 * datagrams from one of them, always the same, and a tick's datagrams are signed and written on the
 * socket's thread (design/networking.md, *One datagram a tick*). What arrives: Linux shares it among
 * the sockets by the sender's address and port, so a player's datagrams always reach the same one; a
 * Mac hands all of it to one socket. One socket where the system can't share a port (Windows).
 *
 * The UDP sockets have event loops of their own. On one of the TCP connections' loops, as UDP was
 * once, it waited behind whatever one of those connections was doing — a login's password hash, a
 * database query — and every player's steps and shots stopped for that long.
 */
final class ServerNetwork(port: Int, sslCtx: SslContext, newTcpHandler: () => TcpHandler,
                          newUdpHandler: () => UdpHandler, outbox: Outbox,
                          udpThreads: Int = ServerNetwork.udpThreadsWanted()) {
  private var bossGroup: NioEventLoopGroup = _
  private var workerGroup: NioEventLoopGroup = _
  private var udpGroup: EventLoopGroup = _
  private var tcpServerChannel: Channel = _
  @volatile private var udpChannels: Seq[Channel] = Nil
  @volatile private var bound: Int = port

  /** The port it listens on: `port`, or the one the system chose if that was 0 (TCP's and UDP's,
    * the same number). */
  def boundPort: Int = bound

  /**
   * Listen on TCP and UDP. On port 0, a port the system chooses for TCP and the same number for UDP
   * (a zone server inside the central server listens wherever nothing else does: GameServer); if
   * that number is taken for UDP, another is chosen, a few times at most.
   */
  def bind(): Unit = {
    bossGroup = new NioEventLoopGroup(1)
    workerGroup = new NioEventLoopGroup()
    var tries = 0
    var done = false
    while (!done) {
      try { bindOn(port); done = true }
      catch {
        case e: Exception if port == 0 && tries < 5 && udpChannels.isEmpty =>
          // The TCP port the system chose was taken for UDP: let it go, and ask again
          tries += 1
          if (tcpServerChannel != null) tcpServerChannel.close().sync()
          if (udpGroup != null) udpGroup.shutdownGracefully()
          tcpServerChannel = null
          udpGroup = null
          System.err.println(s"Server network: port $bound was taken for UDP ($e); trying another")
      }
    }
  }

  private def bindOn(port: Int): Unit = {
    // TCP Server
    val tcpBootstrap = new ServerBootstrap()
    tcpBootstrap.group(bossGroup, workerGroup)
      .channel(classOf[NioServerSocketChannel])
      .childHandler(new ChannelInitializer[SocketChannel] {
        override def initChannel(ch: SocketChannel): Unit = {
          ch.pipeline()
            .addLast(sslCtx.newHandler(ch.alloc()))
            .addLast(new LengthFieldBasedFrameDecoder(Constants.PACKET_SIZE + 2, 0, 2, 0, 2))
            .addLast(new LengthFieldPrepender(2))
            .addLast(newTcpHandler())
        }
      })
      .option[java.lang.Integer](ChannelOption.SO_BACKLOG, 128)
      .childOption[java.lang.Boolean](ChannelOption.TCP_NODELAY, true)
      .childOption[java.lang.Boolean](ChannelOption.SO_KEEPALIVE, true)
      .childOption(ChannelOption.WRITE_BUFFER_WATER_MARK, new WriteBufferWaterMark(64 * 1024, 256 * 1024))

    tcpServerChannel = tcpBootstrap.bind(port).sync().channel()
    bound = tcpServerChannel.localAddress().asInstanceOf[InetSocketAddress].getPort
    println(s"TCP server listening on port $bound")

    // UDP: as many sockets on the port as asked, a thread each
    udpGroup = ServerNetwork.udpLoops(udpThreads)
    udpChannels = ServerNetwork.bindUdpSockets(udpGroup, bound, udpThreads, () => newUdpHandler())
    outbox.attachUdpChannels(udpChannels)
    println(s"UDP server listening on port $bound: ${ServerNetwork.describe(udpChannels)}")
  }

  /** Block until the TCP socket closes. */
  def awaitClose(): Unit = tcpServerChannel.closeFuture().sync()

  def stop(): Unit = {
    if (tcpServerChannel != null) tcpServerChannel.close().sync()
    udpChannels.foreach(_.close().sync())
    if (bossGroup != null) bossGroup.shutdownGracefully()
    if (workerGroup != null) workerGroup.shutdownGracefully()
    if (udpGroup != null) udpGroup.shutdownGracefully()
  }
}

object ServerNetwork {
  /** Each UDP socket's receive buffer, asked for: a busy tick's burst of datagrams going out is a few
    * milliseconds of the socket's thread, and what arrives meanwhile waits here. Linux grants no more
    * than `net.core.rmem_max` (212,992 bytes, doubled, unless the machine's own sysctl says more: a
    * container can't raise it, nor a pod); a Mac up to `kern.ipc.maxsockbuf` (8MB). */
  val UdpReceiveBufferBytes: Int = 4 * 1024 * 1024
  /** Each UDP socket's send buffer, asked for: a tick's burst from one socket is megabytes, and a
    * datagram is the socket's until the network card has sent it. Linux grants no more than
    * `net.core.wmem_max` (the same 212,992 unless the machine says more). On loopback it never filled
    * (2026-11-21: no send refused, `SndbufErrors`, with a crowd's bursts, and 8MB allowed changed
    * nothing: plans/mmo-scale-1-udp-threads.md). */
  val UdpSendBufferBytes: Int = 4 * 1024 * 1024
  /** The most UDP sockets a server binds unless told otherwise: past four, the sending isn't what
    * runs out (plans/mmo-scale-1-udp-threads.md). */
  val MaxDefaultUdpThreads = 4

  /**
   * How many UDP sockets, and threads, to send and hear datagrams on: `GRIDGAME_UDP_THREADS`, or half
   * the machine's cores, four at most (one on a machine of one or two cores, and one where the system
   * can't share a port among sockets). Idle ones cost nothing.
   */
  def udpThreadsWanted(env: String => String = System.getenv, cores: Int = Runtime.getRuntime.availableProcessors): Int = {
    val asked = Option(env("GRIDGAME_UDP_THREADS")).map(_.trim).filter(_.nonEmpty).flatMap(_.toIntOption)
    Math.max(1, asked.getOrElse(Math.min(MaxDefaultUdpThreads, cores / 2)))
  }

  /** Linux's own transport for the UDP sockets (epoll), where it can be had: a flush's datagrams
    * many to a system call (`sendmmsg`), where NIO makes a call of each. Not where
    * `GRIDGAME_UDP_TRANSPORT=nio` says otherwise; never on a Mac or Windows. */
  def epollWanted(env: String => String = System.getenv): Boolean =
    epollAvailable && !"nio".equalsIgnoreCase(Option(env("GRIDGAME_UDP_TRANSPORT")).getOrElse("").trim)

  lazy val epollAvailable: Boolean = try Epoll.isAvailable catch { case _: Throwable => false }

  /** Can several sockets share a port here (SO_REUSEPORT): Linux and a Mac, not Windows. */
  lazy val canSharePort: Boolean = try {
    val ch = java.nio.channels.DatagramChannel.open()
    try ch.supportedOptions().contains(StandardSocketOptions.SO_REUSEPORT) finally ch.close()
  } catch { case _: Exception => false }

  /** `count` event loops for UDP sockets, their threads named `udp-loop-1`... (a profile, a thread
    * dump and the world bench tell them by it). */
  def udpLoops(count: Int, epoll: Boolean = epollWanted()): EventLoopGroup = {
    val threads = new ThreadFactory {
      private val n = new AtomicInteger()
      def newThread(r: Runnable): Thread = new FastThreadLocalThread(r, s"udp-loop-${n.incrementAndGet()}")
    }
    if (epoll) new EpollEventLoopGroup(count, threads) else new NioEventLoopGroup(count, threads)
  }

  /**
   * `count` UDP sockets on `port` (0: any free one, the first's), each on one of `group`'s loops in
   * turn, each read by a handler of its own (`newHandler`), sharing the port by SO_REUSEPORT when
   * there are more than one. One where the system can't share a port, which it says. Each socket is
   * also what [[Outbox]] sends from, on its loop. The server's own sockets, and the benches'
   * (WorldBench, FanoutBench), so what they measure is what the server binds.
   */
  def bindUdpSockets(group: EventLoopGroup, port: Int, count: Int, newHandler: () => ChannelHandler,
                     sharePort: Boolean = canSharePort): Seq[Channel] = {
    val n = if (count > 1 && !sharePort) {
      println(s"UDP: this system can't share a port among sockets (SO_REUSEPORT): one socket, not $count")
      1
    } else Math.max(1, count)
    // Each socket on a loop of its own, in turn (an event loop is a group of one)
    val epoll = group.isInstanceOf[EpollEventLoopGroup]
    val loops = group.iterator().asScala.map(_.asInstanceOf[EventLoop]).toIndexedSeq
    val first = bindOne(loops(0), port, n > 1, newHandler(), epoll)
    val bound = first.localAddress().asInstanceOf[InetSocketAddress].getPort
    first +: (1 until n).map(i => bindOne(loops(i % loops.size), bound, reusePort = true, newHandler(), epoll))
  }

  /** One UDP socket on `port` (0: any free one), read by `handler` on `group`'s loop, which is also
    * the thread its datagrams are sent from. */
  def bindUdp(group: EventLoopGroup, port: Int, handler: ChannelHandler): Channel =
    bindOne(group, port, reusePort = false, handler, group.isInstanceOf[EpollEventLoopGroup])

  private def bindOne(group: EventLoopGroup, port: Int, reusePort: Boolean, handler: ChannelHandler, epoll: Boolean): Channel = {
    val b = new Bootstrap().group(group)
      .channel(if (epoll) classOf[EpollDatagramChannel] else classOf[NioDatagramChannel])
      .option[java.lang.Integer](ChannelOption.SO_SNDBUF, UdpSendBufferBytes)
      .option[java.lang.Integer](ChannelOption.SO_RCVBUF, UdpReceiveBufferBytes)
      .handler(handler)
    if (reusePort) {
      if (epoll) b.option[java.lang.Boolean](UnixChannelOption.SO_REUSEPORT, java.lang.Boolean.TRUE)
      else b.option[java.lang.Boolean](NioChannelOption.of(StandardSocketOptions.SO_REUSEPORT), java.lang.Boolean.TRUE)
    }
    b.bind(port).sync().channel()
  }

  /** Does this socket share its port with others (SO_REUSEPORT)? */
  def sharesPort(ch: Channel): Boolean = {
    val on = ch match {
      case _: EpollDatagramChannel => ch.config().getOption(UnixChannelOption.SO_REUSEPORT)
      case _ => ch.config().getOption(NioChannelOption.of(StandardSocketOptions.SO_REUSEPORT))
    }
    on != null && on.booleanValue
  }

  /** What was bound, for the log: how many sockets, and the receive buffer the system granted each
    * against what was asked (Linux holds it to its `net.core.rmem_max`). */
  def describe(channels: Seq[Channel]): String = {
    val granted = try channels.head.config().getOption(ChannelOption.SO_RCVBUF).intValue catch { case _: Exception => -1 }
    val transport = if (channels.head.isInstanceOf[EpollDatagramChannel]) "epoll" else "NIO"
    val sockets = (if (channels.size == 1) "one socket" else s"${channels.size} sockets sharing it (SO_REUSEPORT), a thread each") + s" ($transport)"
    val buffer =
      if (granted < 0) ""
      else if (granted >= UdpReceiveBufferBytes) s"; a receive buffer of ${granted / 1024}KB each"
      else s"; a receive buffer of ${granted / 1024}KB each, of ${UdpReceiveBufferBytes / 1024}KB asked " +
        "(Linux grants no more than its net.core.rmem_max: the machine's sysctl, not a container's)"
    sockets + buffer
  }
}
