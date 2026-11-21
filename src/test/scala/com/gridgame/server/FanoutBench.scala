package com.gridgame.server

import com.gridgame.common.model.{Player, Position}
import com.gridgame.server.net.{Outbox, RateLimiter, ReplayGuard, Sessions, UdpBatches}
import io.netty.bootstrap.Bootstrap
import io.netty.channel.{Channel, ChannelInboundHandlerAdapter, ChannelOption}
import io.netty.channel.nio.NioEventLoopGroup
import io.netty.channel.socket.nio.NioDatagramChannel

import java.lang.management.ManagementFactory
import java.net.InetSocketAddress
import java.nio.ByteBuffer
import java.nio.channels.DatagramChannel
import java.security.SecureRandom
import java.util.UUID
import java.util.concurrent.atomic.AtomicLong

/**
 * What it costs the server to send each of `n` players `k` packets a tick, through its real Outbox
 * and a real UDP socket on loopback: a datagram a packet, as every match sent them until 2026-11-15
 * (each a batch of one now, the same bytes signed), against one datagram a player a tick
 * (UdpBatches), as matches send them now (design/networking.md, *One datagram a tick*). The two are
 * run in turn, three times, in one process; the CPU is the caller's (keeping, signing, writing) and
 * the UDP loop's (sending), a packet at a time. Not a test.
 *
 * {{{
 * OTEL_SDK_DISABLED=true bazel run //src/test/scala/com/gridgame/server:fanout_bench -- 100 18 900
 * }}}
 * (players, packets each a tick, ticks)
 */
object FanoutBench {
  def main(args: Array[String]): Unit = {
    val n = if (args.length > 0) args(0).toInt else 100
    val k = if (args.length > 1) args(1).toInt else 18
    val rounds = if (args.length > 2) args(2).toInt else 900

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
    val payload = Array.fill(k) {
      val b = new Array[Byte](64)
      r.nextBytes(b)
      b(0) = 0x02 // a PLAYER_UPDATE, for the metrics
      b
    }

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
    System.exit(0)
  }
}
