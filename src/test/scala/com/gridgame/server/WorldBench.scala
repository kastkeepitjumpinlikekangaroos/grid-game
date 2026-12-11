package com.gridgame.server

import com.gridgame.common.{BuildInfo, Constants, GameClock, WorldRegistry}
import com.gridgame.common.model._
import com.gridgame.common.protocol._
import com.gridgame.server.game.{GameInstance, MatchHost, Nearby, TickStats}
import com.gridgame.server.lobby.MatchLauncher
import com.gridgame.server.net.{Outbox, PacketRouter, RateLimiter, ReplayGuard, ServerNetwork, Sessions, UdpHandler}
import io.netty.bootstrap.{Bootstrap, ServerBootstrap}
import io.netty.channel._
import io.netty.channel.local.{LocalAddress, LocalChannel, LocalServerChannel}
import io.netty.util.ReferenceCountUtil

import java.lang.management.ManagementFactory
import java.net.{InetAddress, InetSocketAddress}
import java.nio.ByteBuffer
import java.nio.channels.{DatagramChannel, SelectionKey, Selector}
import java.security.SecureRandom
import java.util.UUID
import java.util.concurrent.{ConcurrentLinkedQueue, CountDownLatch, Executors, TimeUnit}
import java.util.concurrent.atomic.{AtomicLong, LongAdder}
import scala.collection.mutable

/**
 * What one world costs to play with `--players` in it: a zone of the MMO's world (the hub's, or `--map`), a
 * real `GameInstance` on its own clocks, its players walking and firing as clients do — a step every
 * step's time, the primary every half second, a heartbeat every second — through the match's own
 * handler and validator, and everything it says sent through the real Outbox: datagrams down the
 * server's own UDP socket (ServerNetwork.bindUdp) on loopback, TCP down a channel a player. Told by
 * range (design/mmo.md, *Told only what is near*), or with `--all` everyone told everything, as a
 * match is, to see what range saves.
 *
 * It says, a stage at a time: how late the world's ticks ran and how long they took, the CPU of each
 * of the server's threads (the tick's, the UDP loop's, TCP's loops, the match's other clocks), the
 * packets said and how many players each went to, the datagrams and bytes that went out and how many
 * were dropped, and whether the stage **held** by the yardstick's rule (plans/mmo-scale-0-overview.md,
 * *The yardstick*; design/mmo.md, *How many it holds*) or was **full**, and what filled. Not a test.
 *
 * {{{
 * OTEL_SDK_DISABLED=true bazel run //src/test/scala/com/gridgame/server:world_bench -- --players=1000,2000 --spread=world
 * OTEL_SDK_DISABLED=true bazel run //src/test/scala/com/gridgame/server:world_bench -- --spread=density:100 --find
 * }}}
 *
 *  - `--players=a,b,c`   a stage for each, one after another in the same world (players added, or
 *                        taken out, to make each); with `--find`, the first is where it starts
 *  - `--spread=world`    where they are put: `world` (the map's spawn points, a zone's region's: the
 *                        `spread` scenario), `hub` (all in the hub, a crowd: `crowd`), `crowd:<cells>` (all
 *                        within that many cells of the hub's middle), or `density:<v>` (evenly over the
 *                        open ground of a square round the hub sized so each has about `v` others in
 *                        sight, whatever their number: `density:100` is the `brawl` scenario)
 *  - `--find`            stages of `--step=500` more players until one is full, then halved in on
 *                        the edge, to within 5% (50 players at least); `--max=20000` at most
 *  - `--inbound=udp`     the players' packets come as signed datagrams from sockets of their own,
 *                        through the server's real UdpHandler (the session, the source address, the
 *                        signature, the rate limit, the replay window) on the UDP loop, as a real
 *                        client's do; `direct` (the default) hands them to the match's handler from
 *                        the bench's own thread, which leaves the way in and the handler's cost out
 *  - `--udp-threads=1`   the server's UDP sockets on its port, a thread each (ServerNetwork, as
 *                        GRIDGAME_UDP_THREADS has the server bind them); each thread judged alone
 *  - `--sign=socket`     where a tick's datagrams are signed and written: on each socket's own thread,
 *                        as the server does, or (`caller`) on the tick's, as it did before
 *  - `--transport=`      the UDP sockets' transport: `epoll` (Linux's own) or `nio`; by default what
 *                        the server takes there (epoll on Linux, NIO elsewhere)
 *  - `--hand-out=`       where the world's listeners' halves play each tick's tape (game/Nearby.HandOut):
 *                        `sockets` (a half a UDP socket, on its thread: the server's), `tick` (one, on
 *                        the tick's thread, as before the pass was cut in two), `beside` (a half a
 *                        socket, each on a thread of its own, `hand-out-N`, judged like a UDP thread), or
 *                        `none` (no half plays anything: each tape is written and let go of, nothing
 *                        handed out or sent by the pass)
 *  - `--send=none`       the Outbox given nowhere to send (Outbox `sendsNowhere`): nothing signed or
 *                        written to any socket or connection, every packet counted as what it would have
 *                        been, and the stage's datagrams and bandwidth those it would have sent. With
 *                        `--hand-out=none` and the players' packets handed in, a stage is the world's
 *                        server alone, its telling elsewhere, as relays would have it
 *                        (plans/mmo-scale-2-relays.md, *Before building anything*); `all` by default
 *  - `--backlog-stacks`  whenever a socket's backlog is past three quarters of where it drops, what
 *                        its thread is doing (its state and top frames, looked at every 10ms: each
 *                        look stops the thread a moment), tallied a stage
 *  - `--sinks-spin`      the players' sockets read by threads that never sleep: on loopback a datagram
 *                        sent to a sleeping reader costs the sender its wake-up, which a network card
 *                        wouldn't
 *  - `--seconds=20`      how long each stage is measured, after `--warm=8` seconds
 *  - `--csv=file`        each stage appended to it as a row (a header first if it is new), with
 *                        `--where=` (default: the system, its cores, Java) and `--label=` in it
 *  - `--all`             everyone told everything
 *  - `--still=0.3`       the share of players standing still (they still fire, and say where they
 *                        are twice a second)
 *  - `--peace`           nobody fires
 *  - `--map=f`           a map under worlds/: a zone of the MMO's world (`realm/citadel.json`, the hub's,
 *                        by default: the world is played a zone at a time, and no map is all of it since
 *                        2026-12-11), whose `world` is its own region's spawn points and whose `hub` and
 *                        `density:<v>` are round that region; `density:<v>` past what the zone's ground
 *                        can give is the whole zone, evenly. Or a file anywhere, by its whole path: a
 *                        scratch zone (`scripts/tile_zone.py`'s, a zone laid n by n to measure a big one on)
 *  - `--seed=7`
 *
 * What it leaves out: TCP is a channel in this process (no TLS, no socket); the players are its own
 * threads' (their CPU counted apart, as "players" and "sink"); and their clients are a socket each
 * for a few players, not a machine each. On Linux, loopback charges the receiving end's kernel work to
 * the sending thread, which a network card wouldn't.
 */
object WorldBench {
  /** Every flag it takes: anything else is refused, so a flag mistyped isn't a run wasted. */
  private val Known = Set("players", "spread", "seconds", "warm", "all", "still", "peace", "map", "seed",
    "find", "step", "max", "inbound", "csv", "where", "label", "udp-threads", "sign", "backlog-stacks", "sinks-spin", "transport",
    "hand-out", "send")

  // ── "Holds" (plans/mmo-scale-0-overview.md, *The yardstick*) ─────────────────
  /** Datagrams dropped, of those the server meant to send (and of the players' it was sent). */
  val MaxDropped = 0.001
  /** The tick's mean running time, of its 30ms. */
  val MaxTickMs = 15.0
  /** How late a tick may start at the 99th percentile, past the latest a timer of the bench's own
    * with nothing to do, running beside it, ran in the same window ([[TimerProbe]]): that much is the
    * machine's, not the server's. A Mac coalesces timers by up to 10ms, and in Docker's VM the tick
    * ran a few ms behind the idle timer's 99th percentile at any load, now and then for minutes
    * (2026-11-21): held to that, stages of a few hundred players were "late". */
  val MaxLateMs = 5
  /** Any one of the server's threads: the tick's, each UDP loop, each TCP loop, the other clocks. */
  val MaxThreadCores = 0.70
  /** The share of the time spent collecting garbage. */
  val MaxGc = 0.05

  /** The players' sockets: each a few players' client, so the server sends to (and, on Linux, hears
    * from) many addresses, as it does in play. */
  val PlayerSocketCount = 256

  def main(args: Array[String]): Unit = {
    val flags: Map[String, String] = args.map { a =>
      if (!a.startsWith("--")) fail(s"$a: the world bench's flags all begin with --")
      val kv = a.drop(2).split("=", 2)
      if (!Known(kv(0))) fail(s"--${kv(0)} isn't one of the world bench's flags (${Known.toSeq.sorted.mkString(", ")})")
      kv(0) -> (if (kv.length > 1) kv(1) else "")
    }.toMap
    def flag(name: String, default: String): String = flags.get(name).filter(_.nonEmpty).getOrElse(default)
    val stages = flag("players", if (flags.contains("find")) "500" else "100,200,400").split(',').map(_.trim.toInt).toSeq
    val spread = Spread(flag("spread", "world"))
    val seconds = flag("seconds", "20").toInt
    val warm = flag("warm", "8").toInt
    val everyone = flags.contains("all")
    val still = flag("still", "0.3").toDouble
    val peace = flags.contains("peace")
    val map = flag("map", WorldRegistry.mmoZoneFile(WorldRegistry.MmoHubZone))
    val rng = new scala.util.Random(flag("seed", "7").toLong)
    val find = flags.contains("find")
    val step = flag("step", "500").toInt
    val maxPlayers = flag("max", "20000").toInt
    val inbound = flag("inbound", "direct")
    if (inbound != "direct" && inbound != "udp") fail(s"--inbound=$inbound: direct or udp")
    val udpIn = inbound == "udp"
    val udpThreads = flag("udp-threads", "1").toInt
    if (udpThreads < 1) fail(s"--udp-threads=$udpThreads: one at least")
    val sign = flag("sign", "socket")
    if (sign != "socket" && sign != "caller") fail(s"--sign=$sign: socket or caller")
    val epoll = flag("transport", if (ServerNetwork.epollWanted()) "epoll" else "nio") match {
      case "epoll" => if (ServerNetwork.epollAvailable) true else fail("--transport=epoll: not here (Linux only)")
      case "nio" => false
      case other => fail(s"--transport=$other: epoll or nio")
    }
    val handOut = {
      val asked = flag("hand-out", Nearby.HandOut.wanted().name)
      Nearby.HandOut.named(asked, Nearby.HandOut.forBench)
        .getOrElse(fail(s"--hand-out=$asked: ${Nearby.HandOut.forBench.map(_.name).mkString(", ")}"))
    }
    val sendNowhere = flag("send", "all") match {
      case "all" => false
      case "none" => true
      case other => fail(s"--send=$other: all or none")
    }
    val csv = flags.get("csv").filter(_.nonEmpty).map(new Csv(_))
    val where = flag("where", defaultWhere)
    val label = flag("label", "")

    // How late this machine's own timers run, with nothing to do: before anything else runs, and
    // then beside the world's tick all through. A tick that late is the machine's, not the server's
    val probe = new TimerProbe
    Thread.sleep(3000)
    val idle = probe.take()

    // ── The players' clients: sockets that hear what the server sends them ──
    val sockets = new PlayerSockets(PlayerSocketCount, 2, spin = flags.contains("sinks-spin"))

    // ── The server: sessions, the Outbox, a TCP channel a player, the world ──
    val rateLimiter = new RateLimiter()
    val replay = new ReplayGuard()
    val sessions = new Sessions(rateLimiter, replay)
    val out = new Outbox(sessions, signOnSocketThreads = sign == "socket", sendsNowhere = sendNowhere)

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
    // (a map under worlds/ by its name there, or a file anywhere by its whole path)
    val mapPath = if (new java.io.File(map).isAbsolute) map else MatchLauncher.resolveWorldPath("worlds/" + map)
    val gi = new GameInstance(1.toShort, mapPath, 0, host)
    gi.persistent = true
    // Its players fight at the hub, which the town's people would end (design/mmo.md, *Townsfolk*): what
    // is measured is what telling a fight costs, as it was before there were any
    gi.townsfolk = false
    if (!everyone) {
      gi.tellOnlyWhoIsNear()
      gi.nearby.handOutOn = handOut
    }
    gi.loadWorld()
    val world = gi.world
    require(world.spawnPoints.nonEmpty, s"$map has no spawn points")

    // What the players sent that the server took, refused, and heard at all
    val updates = new LongAdder()
    val refused = new LongAdder()
    val heard = new LongAdder()
    val errors = new LongAdder()
    // What the players' sockets sent the server, and failed to
    val sentIn = new AtomicLong()
    val unsentIn = new AtomicLong()

    /**
     * A player's packet, once checked: what GameServer.handleIncomingPacket does with a datagram from
     * a player in a match. Nothing that must come by TCP; the player heard from; a heartbeat echoed by
     * TCP (which keeps the client's read timeout from firing); anything else to the match's own
     * handler, and what it takes relayed to the rest of the world.
     */
    def take(packet: Packet, from: InetSocketAddress): Unit = try {
      if (!packet.getType.tcp) {
        heard.increment()
        val p = gi.registry.get(packet.getPlayerId)
        if (p != null) {
          p.updateHeartbeat()
          if (packet.getType == PacketType.HEARTBEAT) {
            if (from != null) p.setUdpAddress(from)
            out.sendOverTcp(p)(new HeartbeatPacket(out.nextSeq(), p.getId))
          } else if (gi.handler.processPacket(packet, null, from)) {
            gi.broadcastToInstanceExcluding(gi.relayed(packet), p.getId)
            if (packet.getType == PacketType.PLAYER_UPDATE) updates.increment()
          } else if (packet.getType == PacketType.PLAYER_UPDATE) refused.increment()
        }
      }
    } catch { case e: Exception => if (errors.sum == 0) System.err.println(s"world_bench: a packet threw: $e"); errors.increment() }

    val router = new PacketRouter {
      def handleIncomingPacket(packet: Packet, tcpCh: Channel, udpSender: InetSocketAddress): Unit = take(packet, udpSender)
      def handleDisconnect(channel: Channel): Unit = ()
    }

    // ── The server's UDP sockets: ServerNetwork's own, on one port, each on a loop of its own. With
    // --inbound=udp the players' datagrams are read and checked there by the real UdpHandler, as the
    // server's are ──
    val udpGroup = ServerNetwork.udpLoops(udpThreads, epoll)
    val udp = ServerNetwork.bindUdpSockets(udpGroup, 0, udpThreads,
      () => if (udpIn) new UdpHandler(sessions, rateLimiter, replay, router) else new ChannelInboundHandlerAdapter())
    out.attachUdpChannels(udp)
    val serverAddress = new InetSocketAddress(InetAddress.getLoopbackAddress, udp.head.localAddress().asInstanceOf[InetSocketAddress].getPort)
    val backlog = new BacklogWatch(udp, out, flags.contains("backlog-stacks"))

    gi.start()

    // ── Where players are put: round the hub, or a zone's one region (a zone of the MMO's world that
    // isn't the hub's), or the middle of a map with none ──
    val hub = Option(world.hub).orElse(world.regions.headOption)
      .getOrElse(Region("all", "sky", world.width / 2, world.height / 2, world.width))
    // The stage's square, for --spread=density: x0, y0, x1, y1
    @volatile var square: Array[Int] = null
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
    def openCellIn(sq: Array[Int]): Position = {
      var tries = 0
      while (tries < 100000) {
        val x = sq(0) + rng.nextInt(sq(2) - sq(0) + 1)
        val y = sq(1) + rng.nextInt(sq(3) - sq(1) + 1)
        if (world.isWalkable(x, y)) return new Position(x, y)
        tries += 1
      }
      world.spawnPoints(rng.nextInt(world.spawnPoints.length))
    }
    def place(): Position = spread match {
      case Spread.World => world.spawnPoints(rng.nextInt(world.spawnPoints.length))
      case Spread.Hub => openCellNear(hub.x, hub.y, hub.radius)
      case Spread.Crowd(cells) => openCellNear(hub.x, hub.y, cells)
      case Spread.Density(_) => openCellIn(square)
    }

    // ── The players ──
    val secure = new SecureRandom()
    val roster = CharacterDef.all.toIndexedSeq
    final class Walker(val p: Player, val standsStill: Boolean, val token: Array[Byte], val socket: Int) {
      val kit: CharacterDef = CharacterDef.get(p.getCharacterId)
      var seq = 0
      var nextStepAt = 0L
      var nextShotAt = 0L
      var nextBeatAt = 0L
      var heading: (Int, Int) = (1, 0)
      var home: Position = p.getPosition
      var wasDead = false
    }
    val walkers = mutable.ArrayBuffer[Walker]()
    var named = 0
    def arrive(): Unit = {
      val kit = roster(rng.nextInt(roster.size))
      val p = new Player(UUID.randomUUID(), s"p$named", place(), 0xFF336699, kit.maxHealth, kit.maxHealth)
      val socket = named % sockets.count
      named += 1
      p.setCharacterId(kit.id.id)
      p.setTcpChannel(connect())
      p.setUdpAddress(sockets.addresses(socket))
      val token = new Array[Byte](32)
      secure.nextBytes(token)
      sessions.sessionTokens.put(p.getId, token)
      // Where the session logged in from: UDP is only taken from there
      sessions.playerTcpAddresses.put(p.getId, InetAddress.getLoopbackAddress)
      gi.registry.add(p)
      gi.killTracker.registerPlayer(p.getId)
      val w = new Walker(p, rng.nextDouble() < still, token, socket)
      w.nextBeatAt = GameClock.now() + rng.nextInt(1000)
      walkers += w
    }
    def leave(w: Walker): Unit = {
      gi.handler.removePlayer(w.p.getId, "left the bench")
      sessions.sessionTokens.remove(w.p.getId)
      sessions.playerTcpAddresses.remove(w.p.getId)
      replay.removePlayer(w.p.getId)
      w.p.getTcpChannel.asInstanceOf[Channel].close()
    }

    /** A packet from `w`'s client: by its socket, signed, or (--inbound=direct) straight in. */
    def emit(w: Walker, packet: Packet): Unit =
      if (udpIn) {
        val data = PacketSigner.sign(packet.serialize(), w.token)
        val sent = try sockets.channels(w.socket).send(ByteBuffer.wrap(data), serverAddress) catch { case _: java.io.IOException => 0 }
        if (sent > 0) sentIn.incrementAndGet() else unsentIn.incrementAndGet()
      } else take(packet, sockets.addresses(w.socket))

    // The players, played from one thread: each a step when its step is due, a shot every half
    // second, a heartbeat every second
    @volatile var running = true
    val dirs = Array((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1))
    val tasks = new ConcurrentLinkedQueue[Runnable]()
    val driver = new Thread(() => {
      val local = new scala.util.Random(11)
      while (running) {
        var task = tasks.poll()
        while (task != null) { task.run(); task = tasks.poll() }
        val now = GameClock.now()
        var i = 0
        while (i < walkers.length) {
          val w = walkers(i)
          val p = w.p
          if (p.isDead) w.wasDead = true
          else {
            if (w.wasDead) {
              w.wasDead = false
              // Brought back near where they fell, as the world does; in a density's square they are
              // put back where they belong, or the dead would gather at the regions' spawn points
              spread match {
                case Spread.Density(_) => gi.moveByServer(p, w.home)
                case _ =>
              }
            }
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
                emit(w, new PlayerUpdatePacket(w.seq, p.getId, Packet.getCurrentTimestamp,
                  new Position(at.getX + dx, at.getY + dy), p.getColorRGB, p.getHealth, 0, 0, p.getCharacterId,
                  p.getTeamId, p.getServerMoves, 0, 0))
              }
            } else if (w.standsStill && now >= w.nextStepAt) {
              // Standing still, a client says where it is twice a second
              w.nextStepAt = now + 500
              w.seq += 1
              emit(w, new PlayerUpdatePacket(w.seq, p.getId, Packet.getCurrentTimestamp, p.getPosition,
                p.getColorRGB, p.getHealth, 0, 0, p.getCharacterId, p.getTeamId, p.getServerMoves, 0, 0))
            }
            if (!peace && now >= w.nextShotAt) {
              w.nextShotAt = now + 500 + local.nextInt(60)
              val at = p.getPosition
              val d = dirs(local.nextInt(dirs.length))
              val len = Math.hypot(d._1, d._2).toFloat
              w.seq += 1
              val request = ProjectilePacket.spawnRequest(w.seq, p.getId, at.getX.toFloat, at.getY.toFloat,
                p.getColorRGB, d._1 / len, d._2 / len, 0.toByte, w.kit.primaryProjectileType, AttackSlot.PRIMARY)
              // As the server reads it off the wire
              emit(w, if (udpIn) request else PacketSerializer.deserialize(request.serialize()))
            }
          }
          // Every client beats once a second, the dead's too
          if (now >= w.nextBeatAt) {
            w.nextBeatAt = now + Constants.HEARTBEAT_INTERVAL_MS
            w.seq += 1
            emit(w, new HeartbeatPacket(w.seq, p.getId))
          }
          i += 1
        }
        Thread.sleep(2)
      }
    }, "bench-players")
    driver.setDaemon(true)
    driver.start()

    /** As many players in the world as `n`, by arrivals or leavers; in a density's square, everyone
      * put afresh across the square the stage's number calls for. On the players' thread. */
    def populate(n: Int): Unit = {
      spread match {
        case Spread.Density(v) =>
          val (sq, expected) = Density.square(world, hub.x, hub.y, n, v)
          square = sq
          println(f"  density:$v with $n players: a square of ${sq(2) - sq(0) + 1} by ${sq(3) - sq(1) + 1} round the hub " +
            f"(the ground's own: about $expected%.0f in sight of each)")
        case _ =>
      }
      val done = new CountDownLatch(1)
      tasks.add(() => {
        while (walkers.size > n) leave(walkers.remove(walkers.size - 1))
        while (walkers.size < n) arrive()
        spread match {
          case Spread.Density(_) =>
            walkers.foreach { w =>
              w.home = place()
              if (!w.p.isDead) gi.moveByServer(w.p, w.home)
            }
          case _ =>
        }
        done.countDown()
      })
      done.await()
    }

    // ── Measuring a stage ──
    val mx = ManagementFactory.getThreadMXBean
    val os = ManagementFactory.getOperatingSystemMXBean.asInstanceOf[com.sun.management.OperatingSystemMXBean]
    /** Each live thread's name and CPU time, by id. */
    def threadCpu(): Map[Long, (String, Long)] = mx.getAllThreadIds.iterator.flatMap { id =>
      val info = mx.getThreadInfo(id)
      val cpu = mx.getThreadCpuTime(id)
      if (info == null || cpu < 0) None else Some(id -> (info.getThreadName, cpu))
    }.toMap
    def gcMs(): Long = { var t = 0L; ManagementFactory.getGarbageCollectorMXBeans.forEach(g => t += Math.max(0L, g.getCollectionTime)); t }

    println(s"world_bench: ${world.name} (${world.width}x${world.height}), ${if (everyone) "everyone told everything" else "told by range"}, " +
      s"${spread.scenario} (--spread=${spread.arg}), ${(still * 100).toInt}% standing still${if (peace) ", nobody firing" else ""}, " +
      s"the players' packets ${if (udpIn) "by datagram through the server's UdpHandler" else "handed to the match directly"}; " +
      s"UDP: ${ServerNetwork.describe(udp)}, " +
      (if (sendNowhere) "sent nowhere (--send=none: nothing signed or written, what would have been sent counted); "
       else s"datagrams signed on ${if (sign == "socket") "each socket's thread" else "the tick's"}; ") +
      (if (everyone) "" else s"handed out ${handOut match {
        case Nearby.HandOut.Sockets => "on the sockets' threads, a listeners' half each"
        case Nearby.HandOut.Tick => "on the tick's thread"
        case Nearby.HandOut.Beside => "on threads of their own beside the sockets', a half each"
        case Nearby.HandOut.Nowhere => "nowhere: each tick's tape written and let go of"
      }} (--hand-out=${handOut.name}); ") +
      s"$where; build ${BuildInfo.describe}")
    println(s"  this machine's timers with nothing to do: ${idle.describe}")
    println(s"  held: under ${MaxDropped * 100}% of datagrams dropped, the tick under ${MaxTickMs.toInt}ms on average and " +
      s"p99 no more than ${MaxLateMs}ms later than the latest an idle timer of the bench's own beside it ran, " +
      s"no thread of the server over $MaxThreadCores of a core, GC under ${(MaxGc * 100).toInt}%")
    println(f"${"players"}%8s ${"heard by"}%8s ${"tick ms"}%7s ${"p99 late"}%8s ${"worst"}%6s ${"tick"}%5s ${"udp"}%5s ${"tcp"}%5s " +
      f"${"clocks"}%6s ${"server"}%6s ${"players'"}%8s ${"said/s"}%7s ${"dgram/s"}%7s ${"Mbit/s"}%7s ${"kbit/s each"}%11s " +
      f"${"upd/s"}%6s ${"refused"}%7s ${"in/s"}%6s ${"in lost"}%7s ${"process"}%7s ${"gc %"}%5s ${"heap MB"}%7s " +
      f"${"tcp/s"}%6s ${"dropped"}%7s  verdict")

    val ServerGroups = Set("tick", "udp", "tcp", "clocks", "handout")
    def groupOf(name: String): String =
      if (name.startsWith("match-1-tickProjectiles")) "tick"
      else if (name.startsWith("match-1-")) "clocks"
      else if (name.startsWith("udp-loop")) "udp"
      else if (name.startsWith("hand-out")) "handout"
      else if (name.startsWith("tcp-loop")) "tcp"
      else if (name == "bench-players") "players"
      else if (name.startsWith("bench-udp-sink")) "sink"
      else "rest"
    def friendly(name: String, udpLoops: Int): String =
      if (name.startsWith("match-1-tickProjectiles")) "the tick's thread"
      else if (name.startsWith("udp-loop")) (if (udpLoops > 1) s"UDP thread ${name.stripPrefix("udp-loop-")}" else "the UDP thread")
      else if (name.startsWith("tcp-loop")) s"TCP loop ${name.stripPrefix("tcp-loop-")}"
      else if (name.startsWith("hand-out")) s"hand-out thread ${name.stripPrefix("hand-out-")}"
      else if (name.startsWith("match-1-")) s"the ${name.stripPrefix("match-1-")} clock"
      else name

    /** How many others each player has in sight, counted from where they stand (Sight's cells; a sample
      * of 400 of them, everyone against everyone): what a packet about them goes to, counted without the
      * listeners' halves (with --hand-out=none nothing is handed out, and "heard by" counts nothing).
      * After a stage's window, when nobody arrives or leaves. */
    def inSightCounted(seed: Int): Double = {
      val cells = walkers.toArray.map { w => val at = w.p.getPosition; Sight.cellOf(at.getX, at.getY) }
      if (cells.isEmpty) return 0.0
      val pick = new scala.util.Random(seed)
      val sample = Math.min(cells.length, 400)
      var total = 0L
      var k = 0
      while (k < sample) {
        val i = if (sample == cells.length) k else pick.nextInt(cells.length)
        val me = cells(i)
        var j = 0
        while (j < cells.length) { if (j != i && Sight.sees(me, cells(j))) total += 1; j += 1 }
        k += 1
      }
      total.toDouble / sample
    }

    def runStage(n: Int): Stage = {
      populate(n)
      Thread.sleep(warm * 1000L)
      TickStats.take()
      probe.take()
      val near = gi.nearby
      val (said0, told0) = if (near != null) (near.saidCount, near.toldCount) else (0L, 0L)
      val tcp0 = if (near != null) near.toldByTcp else 0L
      val skim0 = if (near != null) near.ticksSkimmed else 0L
      val (tape0, every0, one0) = if (near != null) (near.tapeEntries, near.tapeToEvery, near.tapeToOne) else (0L, 0L, 0L)
      val byType0 = if (near != null) Array.tabulate(32)(near.tcpByType.get) else new Array[Long](32)
      val dropped0 = out.datagramsDropped
      val (d0, b0, tb0) = (sockets.datagrams.sum, sockets.bytes.sum, tcpBytes.get())
      val (nd0, nb0, nf0) = (out.datagramsSentNowhere, out.bytesSentNowhere, out.framesSentNowhere)
      val (u0, r0, h0, in0, un0) = (updates.sum, refused.sum, heard.sum, sentIn.get(), unsentIn.get())
      val k0 = KernelUdp.receiveDrops()
      val (sb0, sq0) = (KernelUdp.sendRefusals(), KernelUdp.squeezed())
      backlog.take()
      val cpu0 = threadCpu()
      val (proc0, gc0) = (os.getProcessCpuTime, gcMs())
      val t0 = System.nanoTime()
      Thread.sleep(seconds * 1000L)
      val secs = (System.nanoTime() - t0) / 1e9
      val cpu1 = threadCpu()
      val (proc1, gc1) = (os.getProcessCpuTime, gcMs())
      val window = TickStats.take()
      val timers = probe.take()
      val lateBound = if (timers.percentileMs(100) == Int.MaxValue) Int.MaxValue else timers.percentileMs(100) + MaxLateMs
      val k1 = KernelUdp.receiveDrops()
      val (sb1, sq1) = (KernelUdp.sendRefusals(), KernelUdp.squeezed())
      val waited = backlog.take()
      val (nd1, nb1, nf1) = (out.datagramsSentNowhere, out.bytesSentNowhere, out.framesSentNowhere)
      val inSight = inSightCounted(n)

      // Each thread's share of a core over the window, and the most of any in each group
      val threads = cpu1.toSeq.map { case (id, (name, cpu)) =>
        (name, (cpu - cpu0.get(id).map(_._2).getOrElse(0L)) / 1e9 / secs)
      }
      def most(group: String): Double = threads.filter(t => groupOf(t._1) == group).map(_._2).foldLeft(0.0)((a, b) => Math.max(a, b))
      def all(group: String): Double = threads.filter(t => groupOf(t._1) == group).map(_._2).sum
      val udpLoops = threads.count(t => groupOf(t._1) == "udp")
      val server = ServerGroups.toSeq.map(all).sum

      val said = if (near != null) (near.saidCount - said0) / secs else 0.0
      val told = if (near != null) (near.toldCount - told0) / secs else 0.0
      val heardBy = if (said > 0) told / said else 0.0
      // What went out (with --send=none, what would have: no player's socket heard any of it)
      val dgrams = if (sendNowhere) (nd1 - nd0) / secs else (sockets.datagrams.sum - d0) / secs
      val droppedS = (out.datagramsDropped - dropped0) / secs
      // On the wire: each datagram with its UDP and IP headers, and TCP's frames as they are
      val mbit =
        if (sendNowhere) ((nb1 - nb0) + 28.0 * (nd1 - nd0) + Constants.PACKET_SIZE.toDouble * (nf1 - nf0)) * 8 / secs / 1e6
        else ((sockets.bytes.sum - b0) + 28.0 * (sockets.datagrams.sum - d0) + (tcpBytes.get() - tb0)) * 8 / secs / 1e6
      val inS = if (udpIn) (sentIn.get() - in0) / secs else (heard.sum - h0) / secs
      // The players' datagrams the server's socket never handed on: lost in its receive buffer (a
      // UDP thread too busy to read them), or refused by UdpHandler's checks
      val inLost = if (udpIn) Math.max(0L, (sentIn.get() - in0) - (heard.sum - h0)).toDouble / Math.max(1L, sentIn.get() - in0) else 0.0
      val unsentS = (unsentIn.get() - un0) / secs
      val dropShare = droppedS / Math.max(1.0, dgrams + droppedS)
      val gcShare = (gc1 - gc0) / 1000.0 / secs
      val kernelS = if (k0 >= 0 && k1 >= 0) (k1 - k0) / secs else -1.0
      val tickMs = window.busyMs / Math.max(1L, window.ticks)
      val late = window.percentileMs(99)

      val why = mutable.Buffer[String]()
      if (dropShare >= MaxDropped) why += f"${dropShare * 100}%.1f%% of datagrams dropped"
      if (inLost >= MaxDropped) why += f"${inLost * 100}%.1f%% of the players' datagrams lost on the way in"
      threads.filter(t => ServerGroups(groupOf(t._1)) && t._2 > MaxThreadCores).sortBy(-_._2)
        .foreach { case (name, c) => why += f"${friendly(name, udpLoops)} $c%.2f of a core" }
      if (tickMs >= MaxTickMs) why += f"the tick $tickMs%.1fms on average"
      if (late > lateBound) why += s"ticks late: p99 ${if (late == Int.MaxValue) ">100" else "<=" + late}ms"
      if (gcShare >= MaxGc) why += f"GC ${gcShare * 100}%.0f%% of the time"
      // What says the bench itself fell short, not the server
      val notes = mutable.Buffer[String]()
      if (most("players") > 0.85) notes += f"the bench's players' thread at ${most("players")}%.2f of a core: it may offer less than it says"
      if (most("sink") > 0.85) notes += f"a sink thread at ${most("sink")}%.2f of a core"
      if (unsentS > 0) notes += f"$unsentS%.0f of the players' datagrams a second not sent"
      if (kernelS > MaxDropped * (dgrams + inS)) notes += f"the kernel dropped $kernelS%.0f datagrams a second (full socket buffers)"
      // Linux: sends refused for a full send buffer (sendto's EAGAIN), and receiving put off to ksoftirqd
      if (sb0 >= 0 && sb1 > sb0) notes += f"the kernel refused ${(sb1 - sb0) / secs}%.0f sends a second (a send buffer full: SndbufErrors)" +
        (if (sq0 >= 0) f"; receiving put off ${(sq1 - sq0) / secs}%.0f times a second (softnet time_squeeze)" else "")
      if (errors.sum > 0) notes += s"${errors.sum} packets threw"
      val skimmed = if (near != null) near.ticksSkimmed - skim0 else 0L
      val verdict = if (why.isEmpty) "held" else "full: " + why.mkString("; ")

      val heap = (Runtime.getRuntime.totalMemory - Runtime.getRuntime.freeMemory) / 1048576
      val tcpS = if (near != null) (near.toldByTcp - tcp0) / secs else 0.0
      println(f"$n%8d $heardBy%8.1f $tickMs%7.2f ${if (late == Int.MaxValue) ">100" else "<=" + late}%8s ${window.worstMs}%6.1f " +
        f"${most("tick")}%5.2f ${most("udp")}%5.2f ${most("tcp")}%5.2f ${most("clocks")}%6.2f $server%6.2f ${all("players")}%8.2f " +
        f"$said%7.0f $dgrams%7.0f $mbit%7.1f ${mbit * 1000 / n}%11.0f ${(updates.sum - u0) / secs}%6.0f ${(refused.sum - r0) / secs}%7.1f " +
        f"$inS%6.0f ${inLost * 100}%6.2f%% ${(proc1 - proc0) / 1e9 / secs}%7.2f ${gcShare * 100}%5.1f $heap%7d $tcpS%6.0f " +
        f"${dropShare * 100}%6.2f%%  $verdict")
      if (near != null) {
        val byType = (0 until 32).map(i => (i, (near.tcpByType.get(i) - byType0(i)) / secs)).filter(_._2 >= 1).sortBy(-_._2)
        if (byType.nonEmpty) println("         by TCP: " + byType.map { case (i, r) => f"${PacketType.fromId(i.toByte)}=$r%.0f" }.mkString(" "))
      }
      println(s"         ticks: ${window.describe}; the bench's idle timer beside them: ${timers.describe}")
      println(f"         in sight of each, counted from where they stand: $inSight%.0f" +
        (if (sendNowhere) f"; sent nowhere (--send=none), what would have gone: $dgrams%.0f datagrams a second, $mbit%.1f Mbit/s, ${mbit * 1000 / n}%.0f kbit/s each" else ""))
      val udpCores = threads.filter(t => groupOf(t._1) == "udp").sortBy(t => t._1.stripPrefix("udp-loop-").toIntOption.getOrElse(0)).map(_._2)
      if (udpLoops > 1) println("         UDP threads: " + udpCores.zipWithIndex.map { case (c, i) => f"${i + 1} $c%.2f" }.mkString(", "))
      val handOutCores = threads.filter(t => groupOf(t._1) == "handout").sortBy(t => t._1.stripPrefix("hand-out-").toIntOption.getOrElse(0)).map(_._2)
      if (handOutCores.nonEmpty) println("         hand-out threads: " + handOutCores.zipWithIndex.map { case (c, i) => f"${i + 1} $c%.2f" }.mkString(", "))
      if (skimmed > 0) println(s"         a listeners' half played $skimmed ticks behind, their datagrams dropped (more than ${gi.nearby.maxBehind} waiting on it)")
      // What a relay would be sent of the world's tapes (plans/mmo-scale-2-relays.md), at most
      val (tapeS, everyMb, oneMb) = if (near != null)
        ((near.tapeEntries - tape0) / secs, (near.tapeToEvery - every0) * 8 / secs / 1e6, (near.tapeToOne - one0) * 8 / secs / 1e6)
        else (0.0, 0.0, 0.0)
      if (near != null) println(f"         the tapes: $tapeS%.0f entries a second; on a link, at most $everyMb%.1f Mbit/s to every relay and $oneMb%.1f to share among them")
      if (waited.notable) println(s"         backlog: ${waited.describe}")
      waited.stacks.foreach { case (what, n) => println(f"           $n%5d x $what") }
      notes.foreach(note => println(s"         bench: $note"))

      csv.foreach(_.row(Seq(
        java.time.LocalDate.now.toString, BuildInfo.commit + (if (BuildInfo.dirty) "+changes" else ""), label, where,
        spread.scenario, spread.arg, inbound, if (everyone) "everything" else "by range", n, f"$heardBy%.1f",
        if (why.isEmpty) "held" else "full", why.mkString("; "),
        f"$tickMs%.2f", if (late == Int.MaxValue) ">100" else late, lateBound, f"${window.worstMs}%.1f",
        f"${most("tick")}%.3f", f"${most("udp")}%.3f", udpLoops, f"${most("tcp")}%.3f", f"${most("clocks")}%.3f",
        f"$server%.3f", f"${all("players")}%.3f", f"${most("sink")}%.3f",
        f"$said%.0f", f"$dgrams%.0f", f"$mbit%.1f", f"${mbit * 1000 / n}%.0f",
        f"${(updates.sum - u0) / secs}%.0f", f"${(refused.sum - r0) / secs}%.1f", f"$inS%.0f", f"${inLost * 100}%.3f",
        f"${dropShare * 100}%.3f", f"${(proc1 - proc0) / 1e9 / secs}%.2f", f"${gcShare * 100}%.1f", heap, f"$tcpS%.0f",
        if (kernelS < 0) "" else f"$kernelS%.0f", seconds, warm, notes.mkString("; "),
        udpCores.map(c => f"$c%.3f").mkString("/"), sign, f"${waited.mostMb}%.1f", f"${waited.unwritableShare * 100}%.1f",
        if (epoll) "epoll" else "nio", if (everyone) "" else handOut.name, f"${most("handout")}%.3f", skimmed,
        f"$tapeS%.0f", f"$everyMb%.1f", f"$oneMb%.1f", if (sendNowhere) "none" else "all", f"$inSight%.1f")))
      // (Handed out nowhere, nothing is heard: the count from where they stand says how many in sight)
      Stage(n, if (heardBy > 0) heardBy else inSight, why.isEmpty, why.toSeq, server, mbit)
    }

    if (!find) stages.foreach(runStage)
    else {
      // Up by --step until a stage is full, then halved in on the edge
      var held: Stage = null
      var full: Stage = null
      var n = stages.head
      var runs = 0
      while (n > 0 && n <= maxPlayers && runs < 24) {
        var s = runStage(n)
        runs += 1
        // Full on lateness alone: measured once more before the search turns on it. A Mac now and
        // then stalls a thread for a tenth of a second or more (2026-11-21: twice in a dozen stages,
        // never when looked for), and one stall makes a window's 99th percentile
        if (!s.held && s.why.forall(_.startsWith("ticks late"))) {
          println("         (late and nothing else: measured again)")
          s = runStage(n)
          runs += 1
        }
        if (s.held) { if (held == null || s.players > held.players) held = s }
        else if (full == null || s.players < full.players) full = s
        n =
          if (full == null) n + step
          else {
            val low = if (held == null) 0 else held.players
            val mid = Math.round((low + full.players) / 2.0 / 50).toInt * 50
            if (full.players - low <= Math.max(50, low / 20) || mid <= low || mid >= full.players) -1 else mid
          }
      }
      println()
      println(s"world_bench --find, ${spread.scenario}${if (udpIn) ", inbound by UDP" else ""}: " +
        (if (held == null) "no stage held" else f"held at ${held.players} (heard by ${held.heardBy}%.0f each; ${held.serverCores}%.2f cores, ${held.mbit}%.0f Mbit/s)") +
        (if (full == null) s"; nothing full up to ${Math.min(n, maxPlayers)}" else s"; full at ${full.players} (heard by ${full.heardBy.round}): ${full.why.mkString("; ")}"))
    }

    running = false
    probe.stop()
    backlog.stop()
    gi.stop()
    sockets.close()
    udpGroup.shutdownGracefully()
    tcpGroup.shutdownGracefully()
    System.exit(0)
  }

  /** What a stage said, for --find. */
  final case class Stage(players: Int, heardBy: Double, held: Boolean, why: Seq[String], serverCores: Double, mbit: Double)

  /** Where players are put, and the scenario it is (plans/mmo-scale-0-overview.md, *Scenarios*). */
  sealed abstract class Spread(val arg: String, val scenario: String)
  object Spread {
    case object World extends Spread("world", "spread")
    case object Hub extends Spread("hub", "crowd")
    final case class Crowd(cells: Int) extends Spread(s"crowd:$cells", s"crowd:$cells")
    final case class Density(inSight: Int) extends Spread(s"density:$inSight", if (inSight == 100) "brawl" else s"density:$inSight")

    def apply(s: String): Spread = s match {
      case "world" => World
      case "hub" => Hub
      case c if c.startsWith("crowd:") => Crowd(c.drop(6).toInt)
      case d if d.startsWith("density:") => Density(d.drop(8).toInt)
      case other => fail(s"--spread=$other: world, hub, crowd:<cells> or density:<in sight>")
    }
  }

  /**
   * The square round the hub whose open ground, `n` players spread evenly over it, puts about
   * `inSight` others in sight of each: found by halving its side, each guess judged by the sight
   * cells' own rule (a player is told of the cells within `Sight.Reach` of theirs), over the open
   * ground actually in reach of each cell, so water, walls and the square's own edges count. Returns
   * the square (x0, y0, x1, y1) and how many it puts in sight of each.
   */
  object Density {
    def square(world: WorldData, cx: Int, cy: Int, n: Int, inSight: Int): (Array[Int], Double) = {
      def around(side: Int): Array[Int] = {
        val x0 = Math.max(0, Math.min(world.width - side, cx - side / 2))
        val y0 = Math.max(0, Math.min(world.height - side, cy - side / 2))
        Array(x0, y0, Math.min(world.width - 1, x0 + side - 1), Math.min(world.height - 1, y0 + side - 1))
      }
      def expected(sq: Array[Int]): Double = {
        // Open cells in each sight cell of the square, on a grid of the cells' two coordinates
        val a0 = Math.floorDiv(sq(0) - sq(3), Sight.CellSize)
        val a1 = Math.floorDiv(sq(2) - sq(1), Sight.CellSize)
        val d0 = Math.floorDiv(sq(0) + sq(1), Sight.CellSize)
        val d1 = Math.floorDiv(sq(2) + sq(3), Sight.CellSize)
        val (wa, wd) = (a1 - a0 + 1, d1 - d0 + 1)
        val open = Array.ofDim[Long](wa, wd)
        var total = 0L
        var x = sq(0)
        while (x <= sq(2)) {
          var y = sq(1)
          while (y <= sq(3)) {
            if (world.isWalkable(x, y)) {
              open(Math.floorDiv(x - y, Sight.CellSize) - a0)(Math.floorDiv(x + y, Sight.CellSize) - d0) += 1
              total += 1
            }
            y += 1
          }
          x += 1
        }
        if (total == 0) return 0.0
        // What each cell reaches (a prefix sum over the grid), weighted by who stands in it
        val sum = Array.ofDim[Long](wa + 1, wd + 1)
        for (a <- 0 until wa; d <- 0 until wd) sum(a + 1)(d + 1) = open(a)(d) + sum(a)(d + 1) + sum(a + 1)(d) - sum(a)(d)
        def box(a: Int, d: Int): Long = {
          val (la, ha) = (Math.max(0, a - Sight.Reach), Math.min(wa - 1, a + Sight.Reach))
          val (ld, hd) = (Math.max(0, d - Sight.Reach), Math.min(wd - 1, d + Sight.Reach))
          sum(ha + 1)(hd + 1) - sum(la)(hd + 1) - sum(ha + 1)(ld) + sum(la)(ld)
        }
        var weighted = 0.0
        for (a <- 0 until wa; d <- 0 until wd) if (open(a)(d) > 0) weighted += open(a)(d).toDouble * box(a, d)
        (n - 1).toDouble * weighted / total / total
      }
      var lo = 16
      var hi = Math.max(world.width, world.height)
      if (expected(around(hi)) > inSight) {
        System.err.println(s"world_bench: density:$inSight can't be had with $n players on this map: the whole of it gives " +
          f"${expected(around(hi))}%.0f in sight of each")
        return (around(hi), expected(around(hi)))
      }
      while (hi - lo > 1) {
        val mid = (lo + hi) / 2
        if (expected(around(mid)) > inSight) lo = mid else hi = mid
      }
      (around(hi), expected(around(hi)))
    }
  }

  /**
   * The players' clients: `count` sockets on loopback, which each player is given one of (a few
   * players a socket), and `threads` threads hearing what the server sends them, counting it.
   * With --inbound=udp the players send from them too.
   */
  final class PlayerSockets(val count: Int, threads: Int, spin: Boolean = false) {
    val channels: Array[DatagramChannel] = Array.fill(count) {
      val ch = DatagramChannel.open()
      // As much as the system lets a socket keep (Linux holds it to net.core.rmem_max)
      try ch.setOption[Integer](java.net.StandardSocketOptions.SO_RCVBUF, 4 << 20)
      catch { case _: java.io.IOException => ch.setOption[Integer](java.net.StandardSocketOptions.SO_RCVBUF, 1 << 20) }
      ch.bind(new InetSocketAddress(InetAddress.getLoopbackAddress, 0))
      ch.configureBlocking(false)
      ch
    }
    val addresses: Array[InetSocketAddress] = channels.map(_.getLocalAddress.asInstanceOf[InetSocketAddress])
    val datagrams = new LongAdder()
    val bytes = new LongAdder()
    @volatile private var open = true
    private val selectors = Array.fill(threads)(Selector.open())
    channels.zipWithIndex.foreach { case (ch, i) => ch.register(selectors(i % threads), SelectionKey.OP_READ) }
    selectors.zipWithIndex.foreach { case (sel, k) =>
      val t = new Thread(() => drain(sel), s"bench-udp-sink-${k + 1}")
      t.setDaemon(true)
      t.start()
    }

    private def drain(sel: Selector): Unit = {
      val b = ByteBuffer.allocateDirect(2048)
      try while (open) {
        if ((if (spin) sel.selectNow() else sel.select(200)) > 0) {
          val it = sel.selectedKeys().iterator()
          while (it.hasNext) {
            val ch = it.next().channel().asInstanceOf[DatagramChannel]
            it.remove()
            b.clear()
            while (ch.receive(b) != null) {
              datagrams.increment()
              bytes.add(b.position().toLong)
              b.clear()
            }
          }
        }
      } catch { case _: Exception => }
    }

    def close(): Unit = {
      open = false
      selectors.foreach(_.wakeup())
      channels.foreach(c => try c.close() catch { case _: Exception => })
    }
  }

  /**
   * What waits to leave by each of the server's UDP sockets, looked at every millisecond: noted by a
   * tick and not yet written (Outbox), written and not yet sent (the socket's own backlog, which
   * counts what other threads have handed its loop too), and whether the socket said it could take
   * no more. A stage's drops with its UDP threads idle say where they came from.
   */
  final class BacklogWatch(channels: Seq[Channel], out: Outbox, stacks: Boolean) {
    private val most = new java.util.concurrent.atomic.AtomicLong()
    private val looks = new java.util.concurrent.atomic.AtomicLong()
    private val unwritable = new java.util.concurrent.atomic.AtomicLong()
    private val ex = Executors.newSingleThreadScheduledExecutor(namedThreads("bench-backlog"))
    // Each socket's thread, for what it is doing when its backlog is high
    private val loopThreads: Seq[Long] = channels.map { ch =>
      @volatile var id = 0L
      ch.eventLoop().submit(new Runnable { def run(): Unit = id = Thread.currentThread().getId }).sync()
      id
    }
    private val doing = new java.util.concurrent.ConcurrentHashMap[String, java.lang.Long]()
    private val mx = ManagementFactory.getThreadMXBean
    // A line a second: datagrams dropped, looks taken and how many found a socket full, the most waiting,
    // and the most tasks queued on a socket's thread
    private val seconds = new java.util.concurrent.ConcurrentLinkedQueue[String]()
    private var secondStart = System.nanoTime()
    private var droppedAt = out.datagramsDropped
    private var secLooks, secFull = 0L
    private var secNoted = 0L
    private var secOut = 0L
    private var secTasks = 0
    ex.scheduleAtFixedRate(() => {
      val noted = out.notedBytes
      var i = 0
      var full = false
      while (i < channels.size) {
        val ch = channels(i)
        val buffer = ch.unsafe().outboundBuffer()
        val outbound = if (buffer == null) 0L else buffer.totalPendingWriteBytes()
        val notedHere = if (i < noted.length) noted(i) else 0L
        val pending = outbound + notedHere
        var m = most.get()
        while (pending > m && !most.compareAndSet(m, pending)) m = most.get()
        if (!ch.isWritable) full = true
        if (stacks) {
          secNoted = Math.max(secNoted, notedHere)
          secOut = Math.max(secOut, outbound)
          ch.eventLoop() match {
            case e: io.netty.util.concurrent.SingleThreadEventExecutor => secTasks = Math.max(secTasks, e.pendingTasks())
            case _ =>
          }
        }
        if (stacks && pending > Outbox.UdpBacklogBytes * 3L / 4 && looks.get() % 10 == 0) {
          val info = mx.getThreadInfo(loopThreads(i), 4)
          if (info != null) {
            val what = info.getThreadState + " " + info.getStackTrace.take(3).map(f => s"${f.getClassName.split('.').last}.${f.getMethodName}").mkString(" < ")
            doing.merge(what, 1L, (a: java.lang.Long, b: java.lang.Long) => a + b)
          }
        }
        i += 1
      }
      looks.incrementAndGet()
      if (full) unwritable.incrementAndGet()
      if (stacks) {
        secLooks += 1
        if (full) secFull += 1
        val now = System.nanoTime()
        if (now - secondStart >= 1000000000L) {
          val d = out.datagramsDropped
          seconds.add(f"dropped ${d - droppedAt}%6d; looks $secLooks%4d, a socket full in $secFull%3d; most noted ${secNoted / 1048576.0}%4.1fMB, " +
            f"most written and not sent ${secOut / 1048576.0}%4.1fMB, most tasks queued $secTasks")
          droppedAt = d
          secondStart = now
          secLooks = 0; secFull = 0; secNoted = 0; secOut = 0; secTasks = 0
        }
      }
    }, 1, 1, TimeUnit.MILLISECONDS)

    /** Since the last take: the most waiting on any one socket, and the share of looks some socket
      * could take no more (and, with stacks, what the socket's thread was doing then). */
    def take(): BacklogWatch.Window = {
      import scala.jdk.CollectionConverters._
      val seen = doing.asScala.toSeq.map { case (k, v) => (k, v.longValue) }.sortBy(-_._2).take(6) ++
        Iterator.continually(seconds.poll()).takeWhile(_ != null).map(line => ("second: " + line, 0L)).toSeq
      doing.clear()
      BacklogWatch.Window(most.getAndSet(0L) / 1048576.0, unwritable.getAndSet(0L).toDouble / Math.max(1L, looks.getAndSet(0L)), seen)
    }

    def stop(): Unit = ex.shutdownNow()
  }
  object BacklogWatch {
    final case class Window(mostMb: Double, unwritableShare: Double, stacks: Seq[(String, Long)]) {
      def notable: Boolean = unwritableShare > 0 || mostMb >= 4
      def describe: String = f"the most waiting on one socket ${mostMb}%.1fMB (of ${Outbox.UdpBacklogBytes / 1048576}MB before it drops)" +
        (if (unwritableShare > 0) f"; a socket full ${unwritableShare * 100}%.1f%% of the time" else "")
    }
  }

  /**
   * A 30ms timer of the bench's own with nothing to do, timed as the world's tick is (TickStats'
   * buckets), running beside it all through: how late this machine's timers run whatever the
   * server does. A Mac coalesces a timer by up to 10ms (more or less from one minute to the next),
   * and Docker's VM delivers one a few milliseconds late; a tick that late is the machine's, not the
   * server's. `take` is the window since the last, as TickStats' is.
   */
  final class TimerProbe {
    private val period = Constants.PROJECTILE_SPEED_MS * 1000000L
    private val counts = new java.util.concurrent.atomic.AtomicLongArray(TickStats.BoundsMs.length + 1)
    private val worst = new AtomicLong()
    private val ex = Executors.newSingleThreadScheduledExecutor(namedThreads("bench-timer"))
    // Its thread started and its classes loaded before the clock starts: a JVM's first executor and
    // first lambdas take milliseconds to make, which would count as every run being late
    ex.submit(new Runnable { def run(): Unit = () }).get()
    private var k = 0L
    private val tick: Runnable = () => {
      val late = System.nanoTime() - (origin + k * period)
      k += 1
      var i = 0
      while (i < TickStats.BoundsMs.length && late / 1e6 > TickStats.BoundsMs(i)) i += 1
      counts.incrementAndGet(i)
      var w = worst.get()
      while (late > w && !worst.compareAndSet(w, late)) w = worst.get()
    }
    private val origin = System.nanoTime() + period
    ex.scheduleAtFixedRate(tick, period, period, TimeUnit.NANOSECONDS)

    def take(): TickStats.Window =
      TickStats.Window(Array.tabulate(TickStats.BoundsMs.length + 1)(i => counts.getAndSet(i, 0L)), worst.getAndSet(0L) / 1e6, 0.0)

    def stop(): Unit = ex.shutdownNow()
  }

  /** Datagrams the kernel dropped for want of room in a socket's receive buffer, since it started
    * (-1 where this system won't say): /proc/net/snmp on Linux (the container's own network),
    * `netstat -s` on a Mac. */
  object KernelUdp {
    /** Linux's count of UDP sends refused for a full send buffer (or no memory), or -1. */
    def sendRefusals(): Long = snmp("SndbufErrors")

    /** Linux's count of times its receive processing ran out of budget and was put off (ksoftirqd),
      * summed over the CPUs, or -1. */
    def squeezed(): Long = try {
      val f = new java.io.File("/proc/net/softnet_stat")
      if (!f.exists()) -1L else {
        val src = scala.io.Source.fromFile(f)
        try src.getLines().map(l => java.lang.Long.parseLong(l.trim.split("\\s+")(2), 16)).sum finally src.close()
      }
    } catch { case _: Exception => -1L }

    private def snmp(field: String): Long = try {
      val f = new java.io.File("/proc/net/snmp")
      if (!f.exists()) -1L else {
        val src = scala.io.Source.fromFile(f)
        val udp = try src.getLines().filter(_.startsWith("Udp:")).map(_.split("\\s+")).toList finally src.close()
        val i = if (udp.size < 2) -1 else udp.head.indexOf(field)
        if (i < 0) -1L else udp(1)(i).toLong
      }
    } catch { case _: Exception => -1L }

    def receiveDrops(): Long = try {
      val snmp = new java.io.File("/proc/net/snmp")
      if (snmp.exists()) {
        val src = scala.io.Source.fromFile(snmp)
        val udp = try src.getLines().filter(_.startsWith("Udp:")).map(_.split("\\s+")).toList finally src.close()
        if (udp.size < 2) -1L else {
          val i = udp.head.indexOf("RcvbufErrors")
          if (i < 0) -1L else udp(1)(i).toLong
        }
      } else if (System.getProperty("os.name").startsWith("Mac")) {
        val p = new ProcessBuilder("/usr/sbin/netstat", "-s", "-p", "udp").redirectErrorStream(true).start()
        val text = new String(p.getInputStream.readAllBytes())
        p.waitFor()
        "(\\d+) dropped due to full socket buffers".r.findFirstMatchIn(text).map(_.group(1).toLong).getOrElse(-1L)
      } else -1L
    } catch { case _: Exception => -1L }
  }

  /** Each stage a row of a CSV file, appended, with a header if the file is new. */
  final class Csv(path: String) {
    private val Header = Seq("date", "commit", "label", "where", "scenario", "spread", "inbound", "told", "players",
      "heard_by", "verdict", "full_because", "tick_ms", "late_p99_ms", "late_bound_ms", "worst_late_ms",
      "tick_core", "udp_core_max", "udp_threads", "tcp_core_max", "clocks_core_max", "server_cores", "players_cores",
      "sink_core_max", "said_per_s", "dgrams_per_s", "mbit_s", "kbit_s_each", "updates_per_s", "refused_per_s",
      "in_per_s", "in_lost_pct", "dropped_pct", "process_cores", "gc_pct", "heap_mb", "tcp_per_s",
      "kernel_drops_per_s", "seconds", "warm", "bench_notes", "udp_cores", "sign", "backlog_max_mb", "unwritable_pct", "transport",
      "hand_out", "handout_core_max", "ticks_skimmed", "tape_entries_per_s", "tape_mbit_to_every", "tape_mbit_to_share",
      "send", "in_sight_counted")

    def row(fields: Seq[Any]): Unit = {
      val file = new java.io.File(path)
      val fresh = !file.exists() || file.length() == 0
      val w = new java.io.FileWriter(file, true)
      try {
        if (fresh) w.write(Header.mkString(",") + "\n")
        w.write(fields.map(f => quote(String.valueOf(f))).mkString(",") + "\n")
      } finally w.close()
    }

    private def quote(s: String): String =
      if (s.exists(c => c == ',' || c == '"' || c == '\n')) "\"" + s.replace("\"", "\"\"") + "\"" else s
  }

  /** The system, its cores and Java, and whether this is a container. */
  private def defaultWhere: String = {
    val inContainer = new java.io.File("/.dockerenv").exists()
    s"${System.getProperty("os.name")} ${System.getProperty("os.arch")}, ${Runtime.getRuntime.availableProcessors} cores" +
      s"${if (inContainer) ", in a container" else ""}, Java ${System.getProperty("java.version")}"
  }

  private def fail(why: String): Nothing = {
    System.err.println(s"world_bench: $why")
    System.exit(2)
    throw new IllegalStateException(why)
  }

  private def namedThreads(name: String): java.util.concurrent.ThreadFactory = {
    val n = new java.util.concurrent.atomic.AtomicInteger()
    (r: Runnable) => { val t = new Thread(r, s"$name-${n.incrementAndGet()}"); t.setDaemon(true); t }
  }
}
