package com.gridgame.server

import com.gridgame.common.model.{Player, Position}
import com.gridgame.server.net.{Outbox, RateLimiter, ReplayGuard, ServerNetwork, Sessions, UdpBatches}
import io.netty.bootstrap.Bootstrap
import io.netty.channel.{Channel, ChannelInboundHandlerAdapter, ChannelOption}
import io.netty.channel.nio.NioEventLoopGroup
import io.netty.channel.socket.nio.NioDatagramChannel

import java.lang.management.ManagementFactory
import java.net.{InetAddress, InetSocketAddress, StandardSocketOptions}
import java.nio.ByteBuffer
import java.nio.channels.{DatagramChannel, SelectionKey, Selector}
import java.security.SecureRandom
import java.util.UUID
import java.util.concurrent.atomic.{AtomicLong, LongAdder}

/**
 * What it costs the server to send each of `n` players `k` packets a tick, through its real Outbox
 * and a real UDP socket on loopback: a datagram a packet, as every match sent them until 2026-11-15
 * (each a batch of one now, the same bytes signed), against one datagram a player a tick
 * (UdpBatches), as matches send them now (design/networking.md, *One datagram a tick*). The two are
 * run in turn, three times, in one process; the CPU is the caller's (keeping, signing, writing) and
 * the UDP loop's (sending), a packet at a time. Not a test.
 *
 * With `--sockets=1,2,4`, what several sockets on the one port send where one sent before
 * (plans/mmo-scale-1-udp-threads.md): for each count, that many sockets bound to one port as the
 * server binds them (ServerNetwork.bindUdpSockets, SO_REUSEPORT), each on an event loop of its own,
 * the players shared out among them by the Outbox, a datagram a player a tick, signed and written two
 * ways in turn — on the caller's thread, as the tick did, or on each socket's own thread, as the
 * server does — and the datagrams a second in all and the CPU of each thread for each. The players'
 * clients are `--sinks=32` sockets read by two threads.
 *
 * {{{
 * OTEL_SDK_DISABLED=true bazel run //src/test/scala/com/gridgame/server:fanout_bench -- 100 18 900
 * OTEL_SDK_DISABLED=true bazel run //src/test/scala/com/gridgame/server:fanout_bench -- 1000 18 300 --sockets=1,2,4
 * }}}
 * (players, packets each a tick, ticks)
 */
object FanoutBench {
  private val Known = Set("sockets", "sinks", "transport")

  def main(args: Array[String]): Unit = {
    val (flagArgs, positional) = args.partition(_.startsWith("--"))
    val flags = flagArgs.map { a =>
      val kv = a.drop(2).split("=", 2)
      if (!Known(kv(0))) { System.err.println(s"fanout_bench: --${kv(0)}? (${Known.mkString(", ")})"); System.exit(2) }
      kv(0) -> (if (kv.length > 1) kv(1) else "")
    }.toMap
    val n = if (positional.length > 0) positional(0).toInt else 100
    val k = if (positional.length > 1) positional(1).toInt else 18
    val rounds = if (positional.length > 2) positional(2).toInt else 900
    flags.get("sockets") match {
      case Some(counts) =>
        val epoll = flags.get("transport").map(_ == "epoll").getOrElse(ServerNetwork.epollWanted())
        sockets(n, k, rounds, counts.split(',').map(_.trim.toInt).toSeq, flags.get("sinks").map(_.toInt).getOrElse(32), epoll)
      case None => perPacketAgainstBatched(n, k, rounds)
    }
    System.exit(0)
  }

  /** A datagram a packet against a datagram a player a tick, on one socket (the bench as it was). */
  private def perPacketAgainstBatched(n: Int, k: Int, rounds: Int): Unit = {
    // Where the datagrams go: a socket of our own, counting them and the packets each carries
    val datagrams = new AtomicLong()
    val packets = new AtomicLong()
    val sink = DatagramChannel.open()
    sink.setOption[Integer](java.net.StandardSocketOptions.SO_RCVBUF, 8 << 20)
    sink.bind(new InetSocketAddress("127.0.0.1", 0))
    val to = sink.getLocalAddress.asInstanceOf[InetSocketAddress]
    val drain = new Thread(() => {
      val b = ByteBuffer.allocateDirect(2048)
      try {
        while (true) {
          b.clear(); sink.receive(b)
          datagrams.incrementAndGet()
          packets.addAndGet(b.get(1) & 0xFF) // a batch's count
        }
      } catch { case _: Exception => }
    })
    drain.setDaemon(true)
    drain.start()

    val sessions = new Sessions(new RateLimiter(), new ReplayGuard())
    val outbox = new Outbox(sessions)
    val group = new NioEventLoopGroup(1)
    val ch: Channel = new Bootstrap().group(group).channel(classOf[NioDatagramChannel])
      .option[Integer](ChannelOption.SO_SNDBUF, 4 * 1024 * 1024)
      .handler(new ChannelInboundHandlerAdapter()).bind(0).sync().channel()
    outbox.attachUdpChannel(ch)
    val batches = new UdpBatches(outbox)

    val r = new SecureRandom()
    val players = Array.tabulate(n) { i =>
      val p = new Player(UUID.randomUUID(), s"p$i", new Position(10, 10), 0, 100, 100)
      p.setUdpAddress(to)
      val token = new Array[Byte](32)
      r.nextBytes(token)
      sessions.sessionTokens.put(p.getId, token)
      p
    }
    val byId = players.map(p => p.getId -> p).toMap
    val payload = payloads(k, r)

    val mx = ManagementFactory.getThreadMXBean
    @volatile var loopId = 0L
    ch.eventLoop().submit(new Runnable { def run(): Unit = loopId = Thread.currentThread().getId }).sync()
    val me = Thread.currentThread().getId
    def settle(): Unit = ch.eventLoop().submit(new Runnable { def run(): Unit = () }).sync()
    val pk = n.toLong * k * rounds

    for (_ <- 0 until 3; batched <- Seq(false, true)) {
      Thread.sleep(300)
      val (d0, p0) = (datagrams.get(), packets.get())
      val (c0, l0, t0) = (mx.getThreadCpuTime(me), mx.getThreadCpuTime(loopId), System.nanoTime())
      for (round <- 0 until rounds) {
        if (!batched) {
          // A datagram a packet, as the tick sent them: written off the loop, one flush a tick
          for (j <- 0 until k; p <- players) outbox.sendRawBuffered(payload(j), false, p)
          outbox.flushUdp()
        } else {
          // Kept for the tick's end, then a datagram a player
          for (j <- 0 until k; p <- players) batches.keep(p, payload(j))
          batches.flush(id => byId.getOrElse(id, null))
        }
        if ((round & 15) == 15) settle()
      }
      settle()
      val (t1, c1, l1) = (System.nanoTime(), mx.getThreadCpuTime(me), mx.getThreadCpuTime(loopId))
      Thread.sleep(300)
      println(f"${if (batched) "batched" else "per-packet"}%-10s n=$n k=$k: ${(c1 - c0) / 1e3 / pk}%.3f us/pkt caller, " +
        f"${(l1 - l0) / 1e3 / pk}%.3f us/pkt UDP loop, ${((c1 - c0) + (l1 - l0)) / 1e3 / pk}%.3f us/pkt in all; " +
        f"${pk / ((t1 - t0) / 1e9)}%.0f pkt/s wall; ${datagrams.get() - d0} datagrams, " +
        f"${100.0 * (packets.get() - p0) / pk}%.0f%% of packets delivered")
    }
    group.shutdownGracefully()
  }

  /**
   * `counts` sockets at a time on one port, bound as the server binds them (ServerNetwork), each on a
   * loop of its own, the players shared out among them as the Outbox shares them (a hash of their
   * id), a datagram a player a tick through a match's UdpBatches: signed and written on the caller's
   * thread, as the tick did before (plans/mmo-scale-1-udp-threads.md, phase A step 3), and on each
   * socket's own thread, as the server does now, in turn, three times each.
   */
  private def sockets(n: Int, k: Int, rounds: Int, counts: Seq[Int], sinkCount: Int, epoll: Boolean): Unit = {
    val r = new SecureRandom()
    val sinks = new Sinks(sinkCount, 2)
    val sessions = new Sessions(new RateLimiter(), new ReplayGuard())
    val players = Array.tabulate(n) { i =>
      val p = new Player(UUID.randomUUID(), s"p$i", new Position(10, 10), 0, 100, 100)
      p.setUdpAddress(sinks.addresses(i % sinkCount))
      val token = new Array[Byte](32)
      r.nextBytes(token)
      sessions.sessionTokens.put(p.getId, token)
      p
    }
    val byId = players.map(p => p.getId -> p).toMap
    val lookup: UUID => Player = id => byId.getOrElse(id, null)
    val payload = payloads(k, r)
    val mx = ManagementFactory.getThreadMXBean
    val me = Thread.currentThread().getId
    println(f"fanout_bench --sockets: $n players, $k packets each a tick, $rounds ticks a run, " +
      f"${sinkCount} sockets of the players' read by two threads; " +
      s"${System.getProperty("os.name")} ${System.getProperty("os.arch")}, ${Runtime.getRuntime.availableProcessors} cores, Java ${System.getProperty("java.version")}")

    for (count <- counts) {
      val group = ServerNetwork.udpLoops(count, epoll)
      val channels = ServerNetwork.bindUdpSockets(group, 0, count, () => new ChannelInboundHandlerAdapter())
      println(s"  ${ServerNetwork.describe(channels)}")
      // The same sockets, signed on the caller (as the tick did) or on each socket's thread
      val onCaller = new Outbox(sessions, signOnSocketThreads = false)
      val onSockets = new Outbox(sessions, signOnSocketThreads = true)
      onCaller.attachUdpChannels(channels)
      onSockets.attachUdpChannels(channels)
      val loopIds = channels.map { ch =>
        @volatile var id = 0L
        ch.eventLoop().submit(new Runnable { def run(): Unit = id = Thread.currentThread().getId }).sync()
        id
      }
      def settle(): Unit = channels.foreach(ch => ch.eventLoop().submit(new Runnable { def run(): Unit = () }).sync())

      for (_ <- 0 until 3; onSocket <- Seq(false, true)) {
        val batches = new UdpBatches(if (onSocket) onSockets else onCaller)
        Thread.sleep(300)
        val (d0, p0) = (sinks.datagrams.sum, sinks.packets.sum)
        val c0 = mx.getThreadCpuTime(me)
        val l0 = loopIds.map(mx.getThreadCpuTime)
        val t0 = System.nanoTime()
        for (round <- 0 until rounds) {
          var i = 0
          while (i < n) {
            val p = players(i)
            var j = 0
            while (j < k) { batches.keep(p, payload(j)); j += 1 }
            i += 1
          }
          batches.flush(lookup)
          if ((round & 15) == 15) settle()
        }
        settle()
        val t1 = System.nanoTime()
        val c1 = mx.getThreadCpuTime(me)
        val l1 = loopIds.map(mx.getThreadCpuTime)
        Thread.sleep(300)
        val secs = (t1 - t0) / 1e9
        // Every packet heard (the line says so), so what was heard is what was sent
        val sent = Math.max(1L, sinks.datagrams.sum - d0)
        val loops = l1.zip(l0).map { case (a, b) => a - b }
        val delivered = 100.0 * (sinks.packets.sum - p0) / (n.toLong * k * rounds)
        println(f"  sockets=$count, signed and written on ${if (onSocket) "each socket's thread" else "the caller's thread"}%-21s " +
          f"${sent / secs}%,9.0f datagrams/s (${sent / secs / count}%,.0f a socket); " +
          f"caller ${(c1 - c0) / 1e3 / sent}%.2f us/datagram (${(c1 - c0) / 1e9 / secs}%.2f of a core); " +
          f"UDP threads ${loops.sum / 1e3 / sent}%.2f us/datagram (${loops.map(l => f"${l / 1e9 / secs}%.2f").mkString(" ")} of a core); " +
          f"$delivered%.0f%% of packets heard")
      }
      channels.foreach(_.close().sync())
      group.shutdownGracefully()
    }
    sinks.close()
  }

  private def payloads(k: Int, r: SecureRandom): Array[Array[Byte]] = Array.fill(k) {
    val b = new Array[Byte](64)
    r.nextBytes(b)
    b(0) = 0x02 // a PLAYER_UPDATE, for the metrics
    b
  }

  /** The players' clients: `count` sockets on loopback read by `threads` threads, counting the
    * datagrams and the packets they carry. */
  private final class Sinks(count: Int, threads: Int) {
    val datagrams = new LongAdder()
    val packets = new LongAdder()
    private val channels = Array.fill(count) {
      val ch = DatagramChannel.open()
      try ch.setOption[Integer](StandardSocketOptions.SO_RCVBUF, 8 << 20)
      catch { case _: java.io.IOException => ch.setOption[Integer](StandardSocketOptions.SO_RCVBUF, 1 << 20) }
      ch.bind(new InetSocketAddress(InetAddress.getLoopbackAddress, 0))
      ch.configureBlocking(false)
      ch
    }
    val addresses: Array[InetSocketAddress] = channels.map(_.getLocalAddress.asInstanceOf[InetSocketAddress])
    @volatile private var open = true
    private val selectors = Array.fill(threads)(Selector.open())
    channels.zipWithIndex.foreach { case (ch, i) => ch.register(selectors(i % threads), SelectionKey.OP_READ) }
    selectors.zipWithIndex.foreach { case (sel, t) =>
      val th = new Thread(() => {
        val b = ByteBuffer.allocateDirect(2048)
        try while (open) {
          if (sel.select(200) > 0) {
            val it = sel.selectedKeys().iterator()
            while (it.hasNext) {
              val ch = it.next().channel().asInstanceOf[DatagramChannel]
              it.remove()
              b.clear()
              while (ch.receive(b) != null) {
                datagrams.increment()
                packets.add((b.get(1) & 0xFF).toLong)
                b.clear()
              }
            }
          }
        } catch { case _: Exception => }
      }, s"bench-sink-${t + 1}")
      th.setDaemon(true)
      th.start()
    }

    def close(): Unit = {
      open = false
      selectors.foreach(_.wakeup())
      channels.foreach(c => try c.close() catch { case _: Exception => })
    }
  }
}
