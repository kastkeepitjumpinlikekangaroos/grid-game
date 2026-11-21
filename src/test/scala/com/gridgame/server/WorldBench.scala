package com.gridgame.server

import com.gridgame.common.GameClock
import com.gridgame.common.WorldRegistry
import com.gridgame.common.model._
import com.gridgame.common.protocol._
import com.gridgame.server.game.{GameInstance, MatchHost, TickStats}
import com.gridgame.server.lobby.MatchLauncher
import com.gridgame.server.net.{Outbox, RateLimiter, ReplayGuard, Sessions}
import io.netty.bootstrap.{Bootstrap, ServerBootstrap}
import io.netty.channel._
import io.netty.channel.local.{LocalAddress, LocalChannel, LocalServerChannel}
import io.netty.channel.nio.NioEventLoopGroup
import io.netty.channel.socket.nio.NioDatagramChannel
import io.netty.util.ReferenceCountUtil

import java.lang.management.ManagementFactory
import java.net.InetSocketAddress
import java.nio.ByteBuffer
import java.nio.channels.DatagramChannel
import java.security.SecureRandom
import java.util.UUID
import java.util.concurrent.atomic.AtomicLong
import scala.collection.mutable

/**
 * What one world costs to play with `--players` in it: the MMO's world (the Realm, or `--map`), a
 * real `GameInstance` on its own clocks, its players walking and firing as clients do — a step every
 * step's time through the match's own handler and validator, the primary every half second at
 * whoever is nearest — and everything it says sent through the real Outbox: datagrams down a UDP
 * socket on loopback, TCP down a channel a player. Told by range (design/mmo.md, *Told only what is
 * near*), or with `--all` everyone told everything, as a match is, to see what range saves.
 *
 * It says, a stage at a time: how late the world's ticks ran and how long they took, the CPU of the
 * tick's thread, the UDP loop and the rest, the packets said and how many players each went to,
 * and the datagrams and bytes that went out. Not a test.
 *
 * {{{
 * OTEL_SDK_DISABLED=true bazel run //src/test/scala/com/gridgame/server:world_bench -- --players=200,400,800 --spread=world
 * }}}
 *
 *  - `--players=a,b,c`  a stage for each, one after another in the same world
 *  - `--spread=world`   where they are put: `world` (every region's spawn points), `hub` (all in
 *                       the hub, a crowd), or `crowd:<cells>` (all within that many cells of the
 *                       hub's middle)
 *  - `--seconds=20`     how long each stage is measured, after `--warm=8` seconds
 *  - `--all`            everyone told everything
 *  - `--still=0.3`      the share of players standing still (they still fire)
 *  - `--peace`          nobody fires
 *
 * What it leaves out: the players' packets come from this process's own thread, not through the
 * UDP socket, its signatures and its replay window (the driver's CPU is counted apart, as "players").
 */
object WorldBench {
  private def arg(args: Array[String], name: String, default: String): String =
    args.find(_.startsWith(s"--$name=")).map(_.drop(name.length + 3)).getOrElse(default)

  def main(args: Array[String]): Unit = {
    val stages = arg(args, "players", "100,200,400").split(',').map(_.trim.toInt).toSeq
    val spread = arg(args, "spread", "world")
    val seconds = arg(args, "seconds", "20").toInt
    val warm = arg(args, "warm", "8").toInt
    val everyone = args.contains("--all")
    val still = arg(args, "still", "0.3").toDouble
    val peace = args.contains("--peace")
    val map = arg(args, "map", WorldRegistry.MmoWorld)
    val rng = new scala.util.Random(arg(args, "seed", "7").toLong)

    // Where the datagrams go: a socket of our own, counting them and their bytes
    val datagrams = new AtomicLong()
    val bytes = new AtomicLong()
    val sink = DatagramChannel.open()
    sink.setOption[Integer](java.net.StandardSocketOptions.SO_RCVBUF, 16 << 20)
    sink.bind(new InetSocketAddress("127.0.0.1", 0))
    val to = sink.getLocalAddress.asInstanceOf[InetSocketAddress]
    val drain = new Thread(() => {
      val b = ByteBuffer.allocateDirect(2048)
      try while (true) { b.clear(); sink.receive(b); datagrams.incrementAndGet(); bytes.addAndGet(b.position()) }
      catch { case _: Exception => }
    }, "bench-udp-sink")
    drain.setDaemon(true)
    drain.start()

    val sessions = new Sessions(new RateLimiter(), new ReplayGuard())
    val out = new Outbox(sessions)
    val udpGroup = new NioEventLoopGroup(1, namedThreads("udp-loop"))
    val udp: Channel = new Bootstrap().group(udpGroup).channel(classOf[NioDatagramChannel])
      .option[Integer](ChannelOption.SO_SNDBUF, 8 * 1024 * 1024)
      .handler(new ChannelInboundHandlerAdapter()).bind(0).sync().channel()
    out.attachUdpChannel(udp)

    // A TCP connection a player: a channel in this process whose far end throws away what it reads
    val tcpBytes = new AtomicLong()
    val tcpGroup = new DefaultEventLoopGroup(4, namedThreads("tcp-loop"))
    val local = new LocalAddress("world-bench")
    val accepted = new java.util.concurrent.LinkedBlockingQueue[Channel]()
    new ServerBootstrap().group(tcpGroup).channel(classOf[LocalServerChannel])
      .childHandler(new ChannelInitializer[LocalChannel] {
        def initChannel(ch: LocalChannel): Unit = accepted.add(ch)
      }).bind(local).sync()
    def connect(): Channel = {
      new Bootstrap().group(tcpGroup).channel(classOf[LocalChannel]).handler(new ChannelInboundHandlerAdapter {
        override def channelRead(ctx: ChannelHandlerContext, msg: AnyRef): Unit = {
          msg match { case b: io.netty.buffer.ByteBuf => tcpBytes.addAndGet(b.readableBytes()); case _ => }
          ReferenceCountUtil.release(msg)
        }
      }).connect(local).sync()
      accepted.take()
    }

    val host = new MatchHost {
      def outbox: Outbox = out
      def endGame(lobbyId: Short): Unit = ()
    }
    val gi = new GameInstance(1.toShort, MatchLauncher.resolveWorldPath("worlds/" + map), 0, host)
    gi.persistent = true
    if (!everyone) gi.tellOnlyWhoIsNear()
    gi.loadWorld()
    val world = gi.world
    require(world.spawnPoints.nonEmpty, s"$map has no spawn points")
    gi.start()

    // Where players are put
    val hub = if (world.hub != null) world.hub else Region("all", "sky", world.width / 2, world.height / 2, world.width)
    def openCellNear(cx: Int, cy: Int, within: Int): Position = {
      var tries = 0
      while (tries < 10000) {
        val x = cx + rng.nextInt(2 * within + 1) - within
        val y = cy + rng.nextInt(2 * within + 1) - within
        if (Math.hypot(x - cx, y - cy) <= within && world.isWalkable(x, y)) return new Position(x, y)
        tries += 1
      }
      world.spawnPoints(rng.nextInt(world.spawnPoints.length))
    }
    def place(): Position = spread match {
      case "world" => world.spawnPoints(rng.nextInt(world.spawnPoints.length))
      case "hub" => openCellNear(hub.x, hub.y, hub.radius)
      case s if s.startsWith("crowd:") => openCellNear(hub.x, hub.y, s.drop(6).toInt)
      case other => throw new IllegalArgumentException(s"--spread=$other: world, hub or crowd:<cells>")
    }

    val secure = new SecureRandom()
    val roster = CharacterDef.all.toIndexedSeq
    final class Walker(val p: Player, val standsStill: Boolean) {
      val kit: CharacterDef = CharacterDef.get(p.getCharacterId)
      var seq = 0
      var nextStepAt = 0L
      var nextShotAt = 0L
      var heading: (Int, Int) = (1, 0)
      var home: Position = p.getPosition
    }
    val walkers = mutable.ArrayBuffer[Walker]()
    def arrive(): Unit = {
      val kit = roster(rng.nextInt(roster.size))
      val at = place()
      val p = new Player(UUID.randomUUID(), s"p${walkers.size}", at, 0xFF336699, kit.maxHealth, kit.maxHealth)
      p.setCharacterId(kit.id.id)
      p.setTcpChannel(connect())
      p.setUdpAddress(to)
      val token = new Array[Byte](32)
      secure.nextBytes(token)
      sessions.sessionTokens.put(p.getId, token)
      gi.registry.add(p)
      gi.killTracker.registerPlayer(p.getId)
      walkers += new Walker(p, rng.nextDouble() < still)
    }

    // The players, played from one thread: each a step when its step is due, a shot every half second
    @volatile var running = true
    val steps = new AtomicLong()
    val refused = new AtomicLong()
    val shots = new AtomicLong()
    val dirs = Array((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1))
    val arrivals = new java.util.concurrent.ConcurrentLinkedQueue[Runnable]()
    val driver = new Thread(() => {
      val local = new scala.util.Random(11)
      while (running) {
        var task = arrivals.poll()
        while (task != null) { task.run(); task = arrivals.poll() }
        val now = GameClock.now()
        var i = 0
        while (i < walkers.length) {
          val w = walkers(i)
          val p = w.p
          if (!p.isDead) {
            if (!w.standsStill && now >= w.nextStepAt && !p.isFrozen && !p.isRooted) {
              w.nextStepAt = now + Movement.baseStepIntervalMs(w.kit.moveSpeed).toLong + 1
              val at = p.getPosition
              // On the way they were going, turning now and then, and back toward where they began
              // once they have wandered thirty cells from it
              if (local.nextInt(12) == 0) w.heading = dirs(local.nextInt(dirs.length))
              if (Math.abs(at.getX - w.home.getX) + Math.abs(at.getY - w.home.getY) > 30)
                w.heading = (Integer.signum(w.home.getX - at.getX), Integer.signum(w.home.getY - at.getY))
              var (dx, dy) = w.heading
              var tries = 0
              while (tries < 8 && !(world.isWalkable(at.getX + dx, at.getY + dy) && world.cornersOpen(at.getX, at.getY, dx, dy))) {
                val d = dirs(local.nextInt(dirs.length)); dx = d._1; dy = d._2; tries += 1
              }
              if (tries < 8 && (dx != 0 || dy != 0)) {
                w.heading = (dx, dy)
                w.seq += 1
                val packet = new PlayerUpdatePacket(w.seq, p.getId, Packet.getCurrentTimestamp,
                  new Position(at.getX + dx, at.getY + dy), p.getColorRGB, p.getHealth, 0, 0, p.getCharacterId,
                  p.getTeamId, p.getServerMoves, 0, 0)
                if (gi.handler.processPacket(packet, null, to)) {
                  gi.broadcastToInstanceExcluding(gi.relayed(packet), p.getId)
                  steps.incrementAndGet()
                } else refused.incrementAndGet()
              }
            } else if (w.standsStill && now >= w.nextStepAt) {
              // Standing still, a client says where it is twice a second
              w.nextStepAt = now + 500
              w.seq += 1
              val packet = new PlayerUpdatePacket(w.seq, p.getId, Packet.getCurrentTimestamp, p.getPosition,
                p.getColorRGB, p.getHealth, 0, 0, p.getCharacterId, p.getTeamId, p.getServerMoves, 0, 0)
              if (gi.handler.processPacket(packet, null, to)) gi.broadcastToInstanceExcluding(gi.relayed(packet), p.getId)
            }
            if (!peace && now >= w.nextShotAt) {
              w.nextShotAt = now + 500 + local.nextInt(60)
              val at = p.getPosition
              val d = dirs(local.nextInt(dirs.length))
              val len = Math.hypot(d._1, d._2).toFloat
              w.seq += 1
              gi.handler.processPacket(PacketSerializer.deserialize(ProjectilePacket.spawnRequest(w.seq, p.getId,
                at.getX.toFloat, at.getY.toFloat, p.getColorRGB, d._1 / len, d._2 / len, 0.toByte,
                w.kit.primaryProjectileType, AttackSlot.PRIMARY).serialize()), null, null)
              shots.incrementAndGet()
            }
          }
          i += 1
        }
        Thread.sleep(2)
      }
    }, "bench-players")
    driver.setDaemon(true)
    driver.start()

    val mx = ManagementFactory.getThreadMXBean
    val os = ManagementFactory.getOperatingSystemMXBean.asInstanceOf[com.sun.management.OperatingSystemMXBean]
    def cpuByThread(): Map[String, Long] = {
      val byName = mutable.Map[String, Long]().withDefaultValue(0L)
      for (id <- mx.getAllThreadIds) {
        val info = mx.getThreadInfo(id)
        val cpu = mx.getThreadCpuTime(id)
        if (info != null && cpu > 0) {
          val n = info.getThreadName
          val group =
            if (n.startsWith("match-1-tickProjectiles")) "tick"
            else if (n.startsWith("match-1-")) "other clocks"
            else if (n.startsWith("udp-loop")) "udp loop"
            else if (n.startsWith("tcp-loop")) "tcp loops"
            else if (n == "bench-players") "players"
            else if (n == "bench-udp-sink") "sink"
            else "rest"
          byName(group) += cpu
        }
      }
      byName.toMap
    }

    println(s"world_bench: ${world.name} (${world.width}x${world.height}), ${if (everyone) "everyone told everything" else "told by range"}, " +
      s"spread=$spread, ${(still * 100).toInt}% standing still${if (peace) ", nobody firing" else ""}")
    println(f"${"players"}%8s ${"tick ms"}%8s ${"p99 late"}%9s ${"worst"}%7s ${"tick"}%6s ${"udp"}%6s ${"tcp"}%6s ${"clocks"}%7s ${"server"}%7s ${"players'"}%8s " +
      f"${"said/s"}%8s ${"heard by"}%9s ${"dgram/s"}%8s ${"Mbit/s"}%7s ${"kbit/s each"}%11s ${"steps/s"}%8s ${"refused"}%8s ${"process"}%8s ${"gc ms/s"}%8s ${"heap MB"}%8s ${"tcp/s"}%8s ${"dropped/s"}%9s  tcp by type")
    def gcMs(): Long = { var t = 0L; ManagementFactory.getGarbageCollectorMXBeans.forEach(g => t += Math.max(0L, g.getCollectionTime)); t }

    for (n <- stages) {
      val more = n - walkers.size
      if (more > 0) {
        val done = new java.util.concurrent.CountDownLatch(1)
        arrivals.add(() => { for (_ <- 0 until more) arrive(); done.countDown() })
        done.await()
      }
      Thread.sleep(warm * 1000L)
      TickStats.take()
      val near = gi.nearby
      val (said0, told0) = if (near != null) (near.saidCount, near.toldCount) else (0L, 0L)
      val tcp0 = if (near != null) near.toldByTcp else 0L
      val byType0 = if (near != null) Array.tabulate(32)(near.tcpByType.get) else new Array[Long](32)
      val dropped0 = out.datagramsDropped
      val (d0, b0, tb0, s0, r0) = (datagrams.get(), bytes.get(), tcpBytes.get(), steps.get(), refused.get())
      val cpu0 = cpuByThread()
      val (proc0, gc0) = (os.getProcessCpuTime, gcMs())
      val t0 = System.nanoTime()
      Thread.sleep(seconds * 1000L)
      val secs = (System.nanoTime() - t0) / 1e9
      val cpu1 = cpuByThread()
      val window = TickStats.take()
      def cores(group: String): Double = (cpu1.getOrElse(group, 0L) - cpu0.getOrElse(group, 0L)) / 1e9 / secs
      val said = if (near != null) (near.saidCount - said0) / secs else 0.0
      val told = if (near != null) (near.toldCount - told0) / secs else 0.0
      val dgrams = (datagrams.get() - d0) / secs
      // On the wire: each datagram with its UDP and IP headers, and TCP's frames as they are
      val mbit = ((bytes.get() - b0) + 28.0 * (datagrams.get() - d0) + (tcpBytes.get() - tb0)) * 8 / secs / 1e6
      val server = cores("tick") + cores("udp loop") + cores("tcp loops") + cores("other clocks")
      val late = window.percentileMs(99)
      println(f"$n%8d ${window.busyMs / Math.max(1, window.ticks)}%8.2f ${if (late == Int.MaxValue) ">100" else "<=" + late}%9s ${window.worstMs}%7.1f " +
        f"${cores("tick")}%6.3f ${cores("udp loop")}%6.3f ${cores("tcp loops")}%6.3f ${cores("other clocks")}%7.3f $server%7.3f ${cores("players")}%8.3f " +
        f"$said%8.0f ${if (said > 0) told / said else 0.0}%9.1f $dgrams%8.0f $mbit%7.1f ${mbit * 1000 / n}%11.0f " +
        f"${(steps.get() - s0) / secs}%8.0f ${(refused.get() - r0) / secs}%8.1f ${(os.getProcessCpuTime - proc0) / 1e9 / secs}%8.2f " +
        f"${(gcMs() - gc0) / secs}%8.1f ${(Runtime.getRuntime.totalMemory - Runtime.getRuntime.freeMemory) / 1048576}%8d " +
        f"${if (near != null) (near.toldByTcp - tcp0) / secs else 0.0}%8.0f ${(out.datagramsDropped - dropped0) / secs}%9.0f  " +
        (if (near == null) "" else (0 until 32).map(i => (i, (near.tcpByType.get(i) - byType0(i)) / secs)).filter(_._2 >= 1)
          .sortBy(-_._2).map { case (i, n) => f"${PacketType.fromId(i.toByte)}=$n%.0f" }.mkString(" ")))
    }
    running = false
    gi.stop()
    udpGroup.shutdownGracefully()
    tcpGroup.shutdownGracefully()
    System.exit(0)
  }

  private def namedThreads(name: String): java.util.concurrent.ThreadFactory = {
    val n = new java.util.concurrent.atomic.AtomicInteger()
    (r: Runnable) => { val t = new Thread(r, s"$name-${n.incrementAndGet()}"); t.setDaemon(true); t }
  }
}
