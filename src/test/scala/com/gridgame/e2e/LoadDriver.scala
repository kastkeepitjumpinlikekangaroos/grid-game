package com.gridgame.e2e

import com.gridgame.client.game.{ClientState, GameClient}
import com.gridgame.common.{Constants, WorldRegistry}
import com.gridgame.common.model._
import com.gridgame.common.protocol.CrossingWord
import com.gridgame.common.world.WorldLoader

import java.util.UUID
import java.util.concurrent.atomic.AtomicReference
import java.util.concurrent.{ConcurrentHashMap, Executors, TimeUnit}
import scala.collection.mutable
import scala.jdk.CollectionConverters._
import scala.util.Random

/**
 * Load on a central server and its match servers from real clients, for measuring what a match
 * server can play at once (ops/kubernetes/CLAUDE.md, *How many matches a match server plays*):
 *
 * {{{
 * load_driver --host=H --port=P --stages=4,8,16 [--players=8] [--bots=0] [--settle=40] [--hold=60]
 *             [--map=-1] [--minutes=30] [--seed=1]
 * }}}
 *
 * Matches of `--players` humans (and `--bots` bots) are added stage by stage, until there are as
 * many as the stage says. Every human is a `GameClient` signed up for the run, on a random
 * character, walking nonstop and firing its primary at someone in its match every 0.6-1s: a
 * busier match than any real one. Once a stage's matches are all being played on their match
 * servers it waits `--settle` seconds (a match's opening holds fire for its first 30), then holds
 * for `--hold` seconds, sampling every client's round trip to its match server each second, and
 * prints a line: STAGE matches, players, round trips p50/p99/max, and clients out of their match.
 * What the match servers say (their status lines: ticks, CPU, heap) and the containers' own stats
 * are read beside it. Maps are taken in turn (`--map=-1`) or one. It exits once the last stage is
 * held, its clients disconnected.
 *
 * {{{
 * load_driver --mmo --host=H --port=P --stages=100,200,300 [--spread=150] [--settle=20] [--hold=60] [--seed=1]
 * }}}
 *
 * With `--mmo` the stages are players in the MMO's world instead (design/mmo.md): each a client
 * signed up for the run, on a random character, going in as the MMO page's Enter the World does (`joinMmo`), arriving at the
 * hub and walking out to a place of its own within `--spread` cells of the hub's middle, then walking
 * about there and firing at someone in sight every 0.6-1s (the dead walk back from where they come
 * back). Its line a stage: `STAGE n: the world, n players, rtt ...`, the clients out of the world in
 * place of those out of their match. The world's server says how its ticks and CPU went in its status
 * line: the central server's with `--status-seconds` (ops/kubernetes/loadtest.sh --mmo), or the
 * server the world is played on.
 *
 * {{{
 * load_driver --mmo --cross --host=H --port=P --stages=200 [--settle=20] [--hold=60] [--seed=1]
 * }}}
 *
 * With `--cross` each player walks from gate to gate through three zones instead (design/mmo.md,
 * *Crossing*): from the hub (the Citadel) through its north gate into the Wildwood and straight back,
 * across the Citadel to its east gate, into the Colony and straight back, and round again, each leg by
 * the shortest way (a distance field from each gate's pad over its zone's open ground), firing at
 * someone in sight but not in the last fifteen cells before a gate nor for a second after one. A
 * stage's line says how many
 * crossings the hold saw and how many a second, the time each spent in neither zone (from its CROSSING
 * to its join echo: p50, p99, the worst), the gates that refused (in a fight, full, no room), and that
 * nothing was lost or made on the way: each player's health (the same, or more by what regeneration
 * gives), inventory and kills and deaths at the cut against half a second after the next zone placed
 * them, and the tallies everyone else is shown of them. The central server's CPU over the hold, from its
 * status line, over the crossings, is what a crossing costs it (ops/kubernetes/loadtest.sh --cross).
 *
 * {{{
 * load_driver --mmo --in=citadel,wildwood,colony --host=H --port=P --stages=300 [--spread=40] [--settle=20] [--hold=60]
 * }}}
 *
 * With `--in` the stage's players are shared among those zones, in turn (`--in=citadel` all in the hub's):
 * each goes in at the hub, walks through the gates the shortest way to its zone (zone by zone, then each
 * leg by its distance field, as `--cross` walks), then out to within `--spread` cells of its region's
 * middle and about there, firing at someone in sight every 0.6-1s. A stage's line says, zone by zone, its
 * players there, their round trips to its server and how many each has in sight: the load each zone's
 * server is under, for its CPU and ticks with the other zones busy against with them idle
 * (ops/kubernetes/loadtest.sh, *Zones on servers of their own*).
 */
object LoadDriver {
  private final class Hand(val c: GameClient, val id: UUID, val rnd: Random) {
    @volatile var dx = 1
    @volatile var dy = 0
    @volatile var nextShot = 0L
    // In the MMO's world: the place it walks out to, and about
    @volatile var homeX = -1
    @volatile var homeY = -1
  }

  private final class Table(val index: Int, val hands: Seq[Hand])

  def main(args: Array[String]): Unit = {
    val flags = args.collect { case a if a.startsWith("--") =>
      val kv = a.drop(2).split("=", 2)
      kv(0) -> (if (kv.length > 1) kv(1) else "true")
    }.toMap
    val host = flags.getOrElse("host", "127.0.0.1")
    val port = flags.getOrElse("port", "25570").toInt
    val stages = flags.getOrElse("stages", "1").split(",").map(_.trim.toInt).toSeq
    val players = flags.getOrElse("players", "8").toInt
    val bots = flags.getOrElse("bots", "0").toInt
    val settleS = flags.getOrElse("settle", "40").toInt
    val holdS = flags.getOrElse("hold", "60").toInt
    val map = flags.getOrElse("map", "-1").toInt
    val minutes = flags.getOrElse("minutes", "30").toInt
    val seed = flags.getOrElse("seed", "1").toLong
    val run = java.lang.Long.toString(System.currentTimeMillis() % 60466176L, 36)
    val roster = CharacterDef.all.map(_.id.id).toIndexedSeq
    if (flags.contains("mmo")) {
      if (flags.contains("cross")) cross(host, port, stages, flags.getOrElse("settle", "20").toInt, holdS, seed, run, roster)
      else if (flags.contains("in")) inZones(host, port, stages, flags("in").split(",").map(_.trim).filter(_.nonEmpty).toSeq,
        flags.getOrElse("spread", "40").toInt, flags.getOrElse("settle", "20").toInt, holdS, seed, run, roster)
      else mmo(host, port, stages, flags.getOrElse("spread", "150").toInt, flags.getOrElse("settle", "20").toInt,
        holdS, seed, run, roster)
      return
    }
    println(s"Load: stages ${stages.mkString(",")} of $players players${if (bots > 0) s" and $bots bots" else ""} " +
      s"against $host:$port (run $run)")

    // One copy of each map for every client: the driver's memory is its limit, not the server's
    val worlds = new ConcurrentHashMap[String, WorldData]()
    val hands = Executors.newScheduledThreadPool(4)
    val tables = mutable.Buffer[Table]()
    val failures = new java.util.concurrent.atomic.AtomicInteger()

    def waitUntil(what: String, ms: Long)(cond: => Boolean): Unit = {
      val end = System.currentTimeMillis() + ms
      while (!cond) {
        if (System.currentTimeMillis() > end) throw new RuntimeException(s"timed out waiting for $what")
        Thread.sleep(50)
      }
    }

    def signUp(name: String, rnd: Random): Hand = {
      val c = new GameClient(host, port, WorldData.createEmpty(Constants.GRID_SIZE, Constants.GRID_SIZE), name)
      c.setWorldFileListener(file => c.setWorld(worlds.computeIfAbsent(file, f => WorldLoader.load("worlds/" + f))))
      val answer = new AtomicReference[Either[String, UUID]]()
      c.authResponseListener = (ok: Boolean, id: UUID, message: String) => {
        if (ok) c.completeAuthAndJoin(id, name)
        answer.set(if (ok) Right(id) else Left(message))
      }
      c.connect()
      c.sendAuthRequest(name, "hunter22", isSignup = true)
      waitUntil(s"$name's sign-up", 30000)(answer.get != null)
      val id = answer.get.fold(m => throw new RuntimeException(s"$name refused: $m"), identity)
      c.selectCharacter(roster(rnd.nextInt(roster.size)))
      new Hand(c, id, rnd)
    }

    /** One player's hands, every step: walk on (a new way now and then, or at a wall), and fire. */
    def act(h: Hand): Unit = try {
      val c = h.c
      if (c.clientState != ClientState.PLAYING || !c.onMatchServer || c.getIsDead) return
      val world = c.getWorld
      val pos = c.getLocalPosition
      if (h.rnd.nextInt(8) == 0 || !world.isWalkable(pos.getX + h.dx, pos.getY + h.dy)) {
        val (x, y) = Seq((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1), (1, -1), (-1, 1))(h.rnd.nextInt(8))
        h.dx = x
        h.dy = y
      }
      c.movePlayer(h.dx, h.dy)
      val now = System.currentTimeMillis()
      if (now >= h.nextShot && !c.attacksLocked) {
        val others = c.getPlayers.values().asScala.iterator.filter(_.getId != h.id).toIndexedSeq
        if (others.nonEmpty) {
          val t = others(h.rnd.nextInt(others.size)).getPosition
          c.setMouseWorldPosition(t.getX + 0.5, t.getY + 0.5)
          c.pressPrimary()
          c.releasePrimary()
        }
        h.nextShot = now + 600 + h.rnd.nextInt(400)
      }
    } catch { case e: Throwable => if (failures.incrementAndGet() < 20) System.err.println(s"Load: a hand failed: $e") }

    def addTable(index: Int): Table = {
      val rnd = new Random(seed * 1000003L + index)
      val hs = (0 until players).map(k => signUp(s"ld$run${index}x$k", new Random(rnd.nextLong())))
      val host = hs.head
      val mapIndex = if (map >= 0) map else index % WorldRegistry.size
      host.c.createLobby(s"load $index", mapIndex, minutes)
      waitUntil(s"table $index's lobby", 15000)(host.c.currentLobbyId != 0)
      val lobbyId = host.c.currentLobbyId
      hs.tail.foreach(_.c.joinLobby(lobbyId))
      waitUntil(s"table $index's players in its lobby", 15000)(hs.forall(_.c.currentLobbyId == lobbyId))
      (1 to bots).foreach(_ => host.c.addBot())
      if (bots > 0) waitUntil(s"table $index's bots", 15000)(host.c.currentLobbyPlayerCount >= players + bots)
      host.c.startGame()
      val table = new Table(index, hs)
      hs.foreach { h =>
        val step = math.max(50, h.c.moveStepIntervalMs + 15).toLong
        hands.scheduleAtFixedRate(() => act(h), h.rnd.nextInt(step.toInt).toLong, step, TimeUnit.MILLISECONDS)
      }
      table
    }

    def playing(t: Table): Boolean = t.hands.forall(h => h.c.clientState == ClientState.PLAYING && h.c.onMatchServer)

    for (stage <- stages) {
      val start = System.currentTimeMillis()
      val adding = (tables.size until stage).toSeq
      // Four tables at a time: a sign-up is a password hashed on the central server
      adding.grouped(4).foreach { group =>
        val made = new ConcurrentHashMap[Int, Table]()
        val threads = group.map { i =>
          val t = new Thread(() => try made.put(i, addTable(i)) catch { case e: Throwable => System.err.println(s"Load: table $i: $e") })
          t.start()
          t
        }
        threads.foreach(_.join())
        group.foreach(i => Option(made.get(i)).foreach(tables += _))
      }
      try waitUntil(s"stage $stage's matches all playing", 120000)(tables.forall(playing))
      catch { case e: RuntimeException => System.err.println(s"Load: ${e.getMessage}: ${tables.count(playing)} of ${tables.size}") }
      println(s"STAGE-READY $stage: ${tables.count(playing)} of ${tables.size} matches playing after " +
        s"${(System.currentTimeMillis() - start) / 1000}s; settling ${settleS}s")
      Thread.sleep(settleS * 1000L)

      val holdStart = System.currentTimeMillis()
      println(s"HOLD-START $stage ${holdStart}")
      val rtts = mutable.ArrayBuffer[Int]()
      var out = 0
      for (_ <- 1 to holdS) {
        Thread.sleep(1000)
        tables.foreach(_.hands.foreach { h =>
          if (h.c.onMatchServer) { val r = h.c.lastRoundTripMs; if (r >= 0) rtts += r }
        })
      }
      out = tables.map(_.hands.count(h => !h.c.onMatchServer || h.c.clientState != ClientState.PLAYING)).sum
      val sorted = rtts.sorted
      def pct(p: Double): Int = if (sorted.isEmpty) -1 else sorted(math.min(sorted.size - 1, (p / 100 * sorted.size).toInt))
      println(s"STAGE $stage: ${tables.size} matches, ${tables.map(_.hands.size).sum} players, " +
        s"rtt p50 ${pct(50)}ms p90 ${pct(90)}ms p99 ${pct(99)}ms max ${if (sorted.isEmpty) -1 else sorted.last}ms " +
        s"(${sorted.size} samples), $out players out of their match; hold ${holdStart}-${System.currentTimeMillis()}")
    }

    hands.shutdownNow()
    tables.foreach(_.hands.foreach(h => try h.c.disconnect() catch { case _: Throwable => }))
    println("Load: done")
    System.exit(0)
  }

  /**
   * `--mmo`: stage by stage, as many players in the MMO's world as the stage says, each walking out
   * to a place of its own within `spread` cells of the hub and fighting there.
   */
  private def mmo(host: String, port: Int, stages: Seq[Int], spread: Int, settleS: Int, holdS: Int, seed: Long,
                  run: String, roster: IndexedSeq[Byte]): Unit = {
    println(s"Load: stages ${stages.mkString(",")} of players in the MMO's world, within $spread cells of its hub, " +
      s"against $host:$port (run $run)")
    val worlds = new ConcurrentHashMap[String, WorldData]()
    val acting = Executors.newScheduledThreadPool(4)
    val hands = mutable.Buffer[Hand]()
    val failures = new java.util.concurrent.atomic.AtomicInteger()
    val dirs = Seq((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1), (1, -1), (-1, 1))

    def waitUntil(what: String, ms: Long)(cond: => Boolean): Unit = {
      val end = System.currentTimeMillis() + ms
      while (!cond) {
        if (System.currentTimeMillis() > end) throw new RuntimeException(s"timed out waiting for $what")
        Thread.sleep(50)
      }
    }
    def inTheWorld(c: GameClient): Boolean =
      c.clientState == ClientState.PLAYING && c.isMmoMode && c.isPlaced && c.getWorld.regions.nonEmpty

    /** Signed up, into the world as a random character, and given its place. */
    def arrive(name: String, rnd: Random): Hand = {
      val c = new GameClient(host, port, WorldData.createEmpty(Constants.GRID_SIZE, Constants.GRID_SIZE), name)
      c.setWorldFileListener(file => c.setWorld(worlds.computeIfAbsent(file, f => WorldLoader.load("worlds/" + f))))
      val answer = new AtomicReference[Either[String, UUID]]()
      c.authResponseListener = (ok: Boolean, id: UUID, message: String) => {
        if (ok) c.completeAuthAndJoin(id, name)
        answer.set(if (ok) Right(id) else Left(message))
      }
      c.connect()
      c.sendAuthRequest(name, "hunter22", isSignup = true)
      waitUntil(s"$name's sign-up", 30000)(answer.get != null)
      val id = answer.get.fold(m => throw new RuntimeException(s"$name refused: $m"), identity)
      c.selectCharacter(roster(rnd.nextInt(roster.size)))
      c.joinMmo()
      waitUntil(s"$name in the world", 60000)(inTheWorld(c))
      val h = new Hand(c, id, rnd)
      val world = c.getWorld
      val hub = world.hub
      var tries = 0
      while (h.homeX < 0 && tries < 10000) {
        val x = hub.x + rnd.nextInt(2 * spread + 1) - spread
        val y = hub.y + rnd.nextInt(2 * spread + 1) - spread
        if (Math.hypot(x - hub.x, y - hub.y) <= spread && world.isWalkable(x, y)) { h.homeX = x; h.homeY = y }
        tries += 1
      }
      h
    }

    /** One player's hands, every step: out to its place (or back to it after a death) and about it
      * there, and firing at someone in sight. */
    def act(h: Hand): Unit = try {
      val c = h.c
      if (c.clientState != ClientState.PLAYING || !c.isPlaced || c.getIsDead) return
      val world = c.getWorld
      val pos = c.getLocalPosition
      def open(d: (Int, Int)): Boolean = world.isWalkable(pos.getX + d._1, pos.getY + d._2)
      val far = Math.abs(pos.getX - h.homeX) + Math.abs(pos.getY - h.homeY) > 12
      if (far && h.rnd.nextInt(4) != 0) {
        // The open way that brings it nearest its place (a wall in the way is gone round, mostly)
        val ways = dirs.filter(open)
        if (ways.nonEmpty) {
          val best = ways.minBy { case (x, y) => Math.hypot(pos.getX + x - h.homeX, pos.getY + y - h.homeY) + h.rnd.nextDouble() }
          h.dx = best._1; h.dy = best._2
        }
      } else if (h.rnd.nextInt(8) == 0 || !open((h.dx, h.dy))) {
        val (x, y) = dirs(h.rnd.nextInt(dirs.size)); h.dx = x; h.dy = y
      }
      c.movePlayer(h.dx, h.dy)
      val now = System.currentTimeMillis()
      if (now >= h.nextShot && !c.attacksLocked) {
        val others = c.getPlayers.values().asScala.iterator.filter(_.getId != h.id).toIndexedSeq
        if (others.nonEmpty) {
          val t = others(h.rnd.nextInt(others.size)).getPosition
          c.setMouseWorldPosition(t.getX + 0.5, t.getY + 0.5)
          c.pressPrimary()
          c.releasePrimary()
        }
        h.nextShot = now + 600 + h.rnd.nextInt(400)
      }
    } catch { case e: Throwable => if (failures.incrementAndGet() < 20) System.err.println(s"Load: a hand failed: $e") }

    for (stage <- stages) {
      val start = System.currentTimeMillis()
      // Sixteen at a time: a sign-up is a password hashed on the central server, and arrivals are
      // one at a time there
      (hands.size until stage).grouped(16).foreach { group =>
        val made = new ConcurrentHashMap[Int, Hand]()
        val threads = group.map { i =>
          val t = new Thread(() => try made.put(i, arrive(s"mm$run$i", new Random(seed * 1000003L + i)))
            catch { case e: Throwable => System.err.println(s"Load: player $i: $e") })
          t.start()
          t
        }
        threads.foreach(_.join())
        group.foreach(i => Option(made.get(i)).foreach { h =>
          hands += h
          val step = math.max(50, h.c.moveStepIntervalMs + 15).toLong
          acting.scheduleAtFixedRate(() => act(h), h.rnd.nextInt(step.toInt).toLong, step, TimeUnit.MILLISECONDS)
        })
      }
      println(s"STAGE-READY $stage: ${hands.count(h => inTheWorld(h.c))} of ${hands.size} players in the world after " +
        s"${(System.currentTimeMillis() - start) / 1000}s; settling ${settleS}s")
      Thread.sleep(settleS * 1000L)

      val holdStart = System.currentTimeMillis()
      println(s"HOLD-START $stage $holdStart")
      val rtts = mutable.ArrayBuffer[Int]()
      for (_ <- 1 to holdS) {
        Thread.sleep(1000)
        hands.foreach { h => val r = h.c.lastRoundTripMs; if (r >= 0 && inTheWorld(h.c)) rtts += r }
      }
      val out = hands.count(h => !inTheWorld(h.c))
      val inSight = hands.map(_.c.getPlayers.size).sum.toDouble / Math.max(1, hands.size)
      val sorted = rtts.sorted
      def pct(p: Double): Int = if (sorted.isEmpty) -1 else sorted(math.min(sorted.size - 1, (p / 100 * sorted.size).toInt))
      println(f"STAGE $stage: the world, ${hands.size} players, " +
        s"rtt p50 ${pct(50)}ms p90 ${pct(90)}ms p99 ${pct(99)}ms max ${if (sorted.isEmpty) -1 else sorted.last}ms " +
        s"(${sorted.size} samples), $out players out of the world; hold $holdStart-${System.currentTimeMillis()}; " +
        f"$inSight%.0f in sight of each")
    }

    acting.shutdownNow()
    hands.foreach(h => try h.c.disconnect() catch { case _: Throwable => })
    println("Load: done")
    System.exit(0)
  }


  /** A player of `--in`: its client, the zone it is going to and the one it is in, its walk and shots. */
  // A building's door is no way anywhere: the players' ways keep off its step, or one would go inside
  private def onADoor(w: WorldData, x: Int, y: Int): Boolean = { val g = w.gateAt(x, y); g != null && g.door }

  private final class Settler(val c: GameClient, val id: UUID, val rnd: Random, val target: String) {
    @volatile var zoneFile: String = WorldRegistry.mmoZoneFile(WorldRegistry.MmoHubZone)
    @volatile var dx = 1
    @volatile var dy = 0
    @volatile var nextShot = 0L
    def zone: String = WorldRegistry.mmoZoneOf(zoneFile)
  }

  /**
   * `--in`: stage by stage, players in the zones named, shared among them in turn, each walking from the
   * hub to its zone and fighting round its region's middle there.
   */
  private def inZones(host: String, port: Int, stages: Seq[Int], wanted: Seq[String], spread: Int, settleS: Int,
                      holdS: Int, seed: Long, run: String, roster: IndexedSeq[Byte]): Unit = {
    val unknown = wanted.filterNot(WorldRegistry.MmoZones.contains)
    require(wanted.nonEmpty && unknown.isEmpty, s"--in names zones of the world (${WorldRegistry.MmoZones.mkString(",")}): $unknown")
    println(s"Load: stages ${stages.mkString(",")} of players in ${wanted.mkString(", ")}, within $spread cells of each " +
      s"one's region's middle, against $host:$port (run $run)")
    val worlds = new ConcurrentHashMap[String, WorldData]()
    def load(file: String): WorldData = worlds.computeIfAbsent(file, f => WorldLoader.load("worlds/" + f))
    val acting = Executors.newScheduledThreadPool(4)
    val settlers = mutable.Buffer[Settler]()
    val failures = new java.util.concurrent.atomic.AtomicInteger()
    val dirs = Seq((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1), (1, -1), (-1, 1))

    // The way from zone to zone: the gate to take out of each toward each other, by the fewest crossings
    // (The gates between zones: a building's door leads into a room, and nobody walks through one to get anywhere)
    val gatesOf: Map[String, Seq[Gate]] = WorldRegistry.MmoZones.map(z => z -> load(WorldRegistry.mmoZoneFile(z)).gates.filterNot(_.door)).toMap
    def nextGate(from: String, to: String): String = {
      val firstGate = mutable.Map[String, String]()
      val queue = new java.util.ArrayDeque[String]()
      queue.add(from)
      while (!queue.isEmpty) {
        val z = queue.poll()
        for (g <- gatesOf(z) if g.to != from && !firstGate.contains(g.to)) {
          firstGate(g.to) = firstGate.getOrElse(z, g.name)
          queue.add(g.to)
        }
      }
      firstGate.getOrElse(to, null)
    }

    // How far each cell of a zone is, walking (4-way, over open ground), from a set of cells: a gate's pad,
    // or the open cell nearest its region's middle
    def fieldFrom(w: WorldData, cells: Seq[(Int, Int)]): Array[Int] = {
      val dist = Array.fill(w.width * w.height)(Int.MaxValue)
      val queue = new java.util.ArrayDeque[Int]()
      cells.foreach { case (x, y) => dist(y * w.width + x) = 0; queue.add(y * w.width + x) }
      while (!queue.isEmpty) {
        val at = queue.poll(); val x = at % w.width; val y = at / w.width
        for ((dx, dy) <- Seq((1, 0), (-1, 0), (0, 1), (0, -1))) {
          val nx = x + dx; val ny = y + dy
          if (nx >= 0 && ny >= 0 && nx < w.width && ny < w.height && w.isWalkable(nx, ny) && !onADoor(w, nx, ny) && dist(ny * w.width + nx) == Int.MaxValue) {
            dist(ny * w.width + nx) = dist(at) + 1
            queue.add(ny * w.width + nx)
          }
        }
      }
      dist
    }
    val toGate = new ConcurrentHashMap[(String, String), Array[Int]]()
    def gateField(file: String, gate: String): Array[Int] = toGate.computeIfAbsent((file, gate), _ => {
      val w = load(file)
      val g = w.gate(gate)
      fieldFrom(w, for (x <- g.padX until g.padX + g.padWidth; y <- g.padY until g.padY + g.padHeight) yield (x, y))
    })
    val toMiddle = new ConcurrentHashMap[String, Array[Int]]()
    def middleField(file: String): Array[Int] = toMiddle.computeIfAbsent(file, _ => {
      val w = load(file)
      val r = w.regions.head
      val open = (0 to 40).iterator.flatMap(d => for (dx <- -d to d; dy <- -d to d) yield (r.x + dx, r.y + dy))
        .find { case (x, y) => w.isWalkable(x, y) }.getOrElse((r.x, r.y))
      fieldFrom(w, Seq(open))
    })

    def waitUntil(what: String, ms: Long)(cond: => Boolean): Unit = {
      val end = System.currentTimeMillis() + ms
      while (!cond) {
        if (System.currentTimeMillis() > end) throw new RuntimeException(s"timed out waiting for $what")
        Thread.sleep(50)
      }
    }
    def inTheWorld(c: GameClient): Boolean =
      c.clientState == ClientState.PLAYING && c.isMmoMode && c.isPlaced && c.getWorld.gates.nonEmpty && !c.inNeitherZone
    def settled(s: Settler): Boolean = inTheWorld(s.c) && s.zone == s.target

    /** Signed up, into the world as a random character, and on its way to its zone. */
    def arrive(name: String, rnd: Random, target: String): Settler = {
      val c = new GameClient(host, port, WorldData.createEmpty(Constants.GRID_SIZE, Constants.GRID_SIZE), name)
      val answer = new AtomicReference[Either[String, UUID]]()
      c.authResponseListener = (ok: Boolean, id: UUID, message: String) => {
        if (ok) c.completeAuthAndJoin(id, name)
        answer.set(if (ok) Right(id) else Left(message))
      }
      c.connect()
      c.sendAuthRequest(name, "hunter22", isSignup = true)
      waitUntil(s"$name's sign-up", 30000)(answer.get != null)
      val id = answer.get.fold(m => throw new RuntimeException(s"$name refused: $m"), identity)
      val s = new Settler(c, id, rnd, target)
      c.setWorldFileListener { file =>
        s.zoneFile = file
        val ahead = c.preloadedWorld(file)
        c.setWorld(if (ahead != null) ahead else load(file))
      }
      c.zoneMapLoader = file => load(file)
      c.selectCharacter(roster(rnd.nextInt(roster.size)))
      c.joinMmo()
      waitUntil(s"$name in the world", 60000)(inTheWorld(c))
      s
    }

    /** One player's hands, every step: a step on the way to its zone, or about its region's middle there,
      * and there a shot at someone in sight. */
    def act(s: Settler): Unit = try {
      val c = s.c
      if (!inTheWorld(c) || c.getIsDead) return
      val world = c.getWorld
      val pos = c.getLocalPosition
      val zone = s.zone
      if (zone == null) return
      def stepDown(dist: Array[Int]): Unit = {
        def d(x: Int, y: Int): Int = if (x < 0 || y < 0 || x >= world.width || y >= world.height) Int.MaxValue else dist(y * world.width + x)
        val here = d(pos.getX, pos.getY)
        val ways = dirs.filter { case (dx, dy) => world.canStep(pos.getX, pos.getY, dx, dy) && d(pos.getX + dx, pos.getY + dy) < here }
        if (ways.nonEmpty) {
          val (dx, dy) = ways.minBy { case (dx, dy) => d(pos.getX + dx, pos.getY + dy) * 10 + s.rnd.nextInt(10) }
          c.movePlayer(dx, dy)
        } else {
          val (dx, dy) = dirs(s.rnd.nextInt(dirs.size))
          if (world.canStep(pos.getX, pos.getY, dx, dy)) c.movePlayer(dx, dy)
        }
      }
      if (zone != s.target) {
        val gate = nextGate(zone, s.target)
        if (gate != null) stepDown(gateField(s.zoneFile, gate))
      } else {
        val dist = middleField(s.zoneFile)
        val here = dist(pos.getY * world.width + pos.getX)
        if (here > spread) stepDown(dist)
        else {
          if (s.rnd.nextInt(8) == 0 || !world.canStep(pos.getX, pos.getY, s.dx, s.dy)) {
            val (x, y) = dirs(s.rnd.nextInt(dirs.size)); s.dx = x; s.dy = y
          }
          if (world.canStep(pos.getX, pos.getY, s.dx, s.dy)) c.movePlayer(s.dx, s.dy)
        }
        val now = System.currentTimeMillis()
        if (now >= s.nextShot && !c.attacksLocked) {
          val others = c.getPlayers.values().asScala.iterator.filter(_.getId != s.id).toIndexedSeq
          if (others.nonEmpty) {
            val t = others(s.rnd.nextInt(others.size)).getPosition
            c.setMouseWorldPosition(t.getX + 0.5, t.getY + 0.5)
            c.pressPrimary()
            c.releasePrimary()
          }
          s.nextShot = now + 600 + s.rnd.nextInt(400)
        }
      }
    } catch { case e: Throwable => if (failures.incrementAndGet() < 20) System.err.println(s"Load: a settler failed: $e") }

    for (stage <- stages) {
      val start = System.currentTimeMillis()
      (settlers.size until stage).grouped(16).foreach { group =>
        val made = new ConcurrentHashMap[Int, Settler]()
        val threads = group.map { i =>
          val t = new Thread(() => try made.put(i, arrive(s"mz$run$i", new Random(seed * 1000003L + i), wanted(i % wanted.size)))
            catch { case e: Throwable => System.err.println(s"Load: player $i: $e") })
          t.start()
          t
        }
        threads.foreach(_.join())
        group.foreach(i => Option(made.get(i)).foreach { s =>
          settlers += s
          val step = math.max(50, s.c.moveStepIntervalMs + 15).toLong
          acting.scheduleAtFixedRate(() => act(s), s.rnd.nextInt(step.toInt).toLong, step, TimeUnit.MILLISECONDS)
        })
      }
      try waitUntil(s"stage $stage's players in their zones", 180000)(settlers.forall(settled))
      catch { case e: RuntimeException => System.err.println(s"Load: ${e.getMessage}: ${settlers.count(settled)} of ${settlers.size}") }
      println(s"STAGE-READY $stage: ${settlers.count(settled)} of ${settlers.size} players in their zones after " +
        s"${(System.currentTimeMillis() - start) / 1000}s; settling ${settleS}s")
      Thread.sleep(settleS * 1000L)

      val holdStart = System.currentTimeMillis()
      println(s"HOLD-START $stage $holdStart")
      val rtts = mutable.Map[String, mutable.ArrayBuffer[Int]]()
      val sights = mutable.Map[String, mutable.ArrayBuffer[Int]]()
      for (_ <- 1 to holdS) {
        Thread.sleep(1000)
        settlers.foreach { s =>
          if (settled(s)) {
            val r = s.c.lastRoundTripMs
            if (r >= 0) rtts.getOrElseUpdate(s.target, mutable.ArrayBuffer[Int]()) += r
            sights.getOrElseUpdate(s.target, mutable.ArrayBuffer[Int]()) += s.c.getPlayers.size
          }
        }
      }
      val holdEnd = System.currentTimeMillis()
      def pct(xs: Seq[Int], p: Double): Int = { val v = xs.sorted; if (v.isEmpty) -1 else v(math.min(v.size - 1, (p / 100 * v.size).toInt)) }
      val all = rtts.values.flatten.toSeq
      val out = settlers.count(s => !settled(s))
      val each = wanted.distinct.map { z =>
        val n = settlers.count(s => s.target == z && settled(s))
        val r = rtts.getOrElse(z, mutable.ArrayBuffer[Int]()).toSeq
        val seen = sights.getOrElse(z, mutable.ArrayBuffer[Int]())
        f"$z $n players, rtt p50 ${pct(r, 50)}ms p99 ${pct(r, 99)}ms, ${if (seen.isEmpty) 0.0 else seen.sum.toDouble / seen.size}%.0f in sight"
      }
      println(s"STAGE $stage: zones, ${settlers.size} players, rtt p50 ${pct(all, 50)}ms p90 ${pct(all, 90)}ms " +
        s"p99 ${pct(all, 99)}ms max ${if (all.isEmpty) -1 else all.max}ms (${all.size} samples), $out players out of their zones; " +
        s"hold $holdStart-$holdEnd; ${each.mkString("; ")}")
    }

    acting.shutdownNow()
    settlers.foreach(s => try s.c.disconnect() catch { case _: Throwable => })
    println("Load: done")
    System.exit(0)
  }

  /** A player of `--cross`: its client, where it is going, what it carried at the last cut. */
  private final class Walker(val c: GameClient, val id: UUID, val rnd: Random) {
    @volatile var zoneFile: String = WorldRegistry.mmoZoneFile(WorldRegistry.MmoHubZone)
    @volatile var cameFrom: String = null
    @volatile var nextHubGate: String = "north"
    @volatile var nextShot = 0L
    @volatile var arrivedAt = 0L
    @volatile var lastNotice: AnyRef = null
    // At the cut: health, items by kind, kills, deaths
    @volatile var carried: (Int, Map[Byte, Int], Int, Int) = _
  }

  /**
   * `--cross`: stage by stage, players walking gate to gate through three zones (the Citadel, the
   * Wildwood north of it, the Colony east of it), each zone on whichever zone server the central server
   * opens it on, and what their crossings took.
   */
  private def cross(host: String, port: Int, stages: Seq[Int], settleS: Int, holdS: Int, seed: Long, run: String,
                    roster: IndexedSeq[Byte]): Unit = {
    println(s"Load: stages ${stages.mkString(",")} of players crossing gate to gate through the Citadel, the Wildwood " +
      s"and the Colony, against $host:$port (run $run)")
    val worlds = new ConcurrentHashMap[String, WorldData]()
    def load(file: String): WorldData = worlds.computeIfAbsent(file, f => WorldLoader.load("worlds/" + f))
    val acting = Executors.newScheduledThreadPool(4)
    val walkers = mutable.Buffer[Walker]()
    val failures = new java.util.concurrent.atomic.AtomicInteger()
    val dirs = Seq((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1), (1, -1), (-1, 1))
    // Each crossing as it ends: when, and its time in neither zone (ms)
    val crossings = new java.util.concurrent.ConcurrentLinkedQueue[(Long, Double)]()
    // What came out of each against what went in: health the same, more by regeneration alone, or off;
    // the items the same or not; the tally the same or not
    val healthSame = new java.util.concurrent.atomic.AtomicInteger()
    val healthRegen = new java.util.concurrent.atomic.AtomicInteger()
    val healthOff = new java.util.concurrent.atomic.AtomicInteger()
    val itemsSame = new java.util.concurrent.atomic.AtomicInteger()
    val itemsOff = new java.util.concurrent.atomic.AtomicInteger()
    val tallySame = new java.util.concurrent.atomic.AtomicInteger()
    val tallyOff = new java.util.concurrent.atomic.AtomicInteger()
    val refused = new ConcurrentHashMap[java.lang.Byte, java.util.concurrent.atomic.AtomicInteger]()
    val offSaid = new java.util.concurrent.atomic.AtomicInteger()
    val checks = Executors.newSingleThreadScheduledExecutor()

    // How far each cell of a zone is from a gate's pad, walking (4-way, over open ground): a walker steps
    // to whichever cell round it is nearer
    val fields = new ConcurrentHashMap[(String, String), Array[Int]]()
    def field(file: String, gate: String): Array[Int] = fields.computeIfAbsent((file, gate), _ => {
      val w = load(file)
      val g = w.gate(gate)
      val dist = Array.fill(w.width * w.height)(Int.MaxValue)
      val queue = new java.util.ArrayDeque[Int]()
      for (x <- g.padX until g.padX + g.padWidth; y <- g.padY until g.padY + g.padHeight) {
        dist(y * w.width + x) = 0; queue.add(y * w.width + x)
      }
      while (!queue.isEmpty) {
        val at = queue.poll(); val x = at % w.width; val y = at / w.width
        for ((dx, dy) <- Seq((1, 0), (-1, 0), (0, 1), (0, -1))) {
          val nx = x + dx; val ny = y + dy
          if (nx >= 0 && ny >= 0 && nx < w.width && ny < w.height && w.isWalkable(nx, ny) && !onADoor(w, nx, ny) && dist(ny * w.width + nx) == Int.MaxValue) {
            dist(ny * w.width + nx) = dist(at) + 1
            queue.add(ny * w.width + nx)
          }
        }
      }
      dist
    })

    def waitUntil(what: String, ms: Long)(cond: => Boolean): Unit = {
      val end = System.currentTimeMillis() + ms
      while (!cond) {
        if (System.currentTimeMillis() > end) throw new RuntimeException(s"timed out waiting for $what")
        Thread.sleep(50)
      }
    }
    def inTheWorld(c: GameClient): Boolean =
      c.clientState == ClientState.PLAYING && c.isMmoMode && c.isPlaced && c.getWorld.gates.nonEmpty
    def items(c: GameClient): Map[Byte, Int] =
      ItemType.all.map(t => t.id -> c.getItemCount(t.id)).filter(_._2 > 0).toMap

    /** Signed up, into the world as a random character, and walking. */
    def arrive(name: String, rnd: Random): Walker = {
      val c = new GameClient(host, port, WorldData.createEmpty(Constants.GRID_SIZE, Constants.GRID_SIZE), name)
      val answer = new AtomicReference[Either[String, UUID]]()
      c.authResponseListener = (ok: Boolean, id: UUID, message: String) => {
        if (ok) c.completeAuthAndJoin(id, name)
        answer.set(if (ok) Right(id) else Left(message))
      }
      c.connect()
      c.sendAuthRequest(name, "hunter22", isSignup = true)
      waitUntil(s"$name's sign-up", 30000)(answer.get != null)
      val id = answer.get.fold(m => throw new RuntimeException(s"$name refused: $m"), identity)
      val w = new Walker(c, id, rnd)
      c.setWorldFileListener { file =>
        w.cameFrom = WorldRegistry.mmoZoneOf(w.zoneFile)
        w.zoneFile = file
        val ahead = c.preloadedWorld(file)
        c.setWorld(if (ahead != null) ahead else load(file))
      }
      // The zone across loaded ahead into the driver's one copy of each map
      c.zoneMapLoader = file => load(file)
      c.crossingListener = _ => w.carried = (c.getLocalHealth, items(c), c.killCount, c.deathCount)
      c.crossedListener = (_, ms) => {
        crossings.add((System.currentTimeMillis(), ms))
        // Not a shot for a second: what it carried is compared half a second on, before any fight of its own
        w.arrivedAt = System.currentTimeMillis()
        val before = w.carried
        // What it carried against what the next zone says, once its inventory has come
        if (before != null) checks.schedule(new Runnable { def run(): Unit = {
          val health = c.getLocalHealth
          var off = false
          if (health == before._1) healthSame.incrementAndGet()
          else if (health > before._1 && health - before._1 <= Math.max(2, c.getSelectedCharacterMaxHealth / 25)) healthRegen.incrementAndGet()
          else { healthOff.incrementAndGet(); off = true }
          if (items(c) == before._2) itemsSame.incrementAndGet() else { itemsOff.incrementAndGet(); off = true }
          if (c.killCount == before._3 && c.deathCount == before._4) tallySame.incrementAndGet() else { tallyOff.incrementAndGet(); off = true }
          // What it was, to tell a loss from what the client hadn't yet heard at the cut
          if (off && offSaid.incrementAndGet() <= 20) println(s"OFF: ${c.playerName} as ${c.selectedCharacterId} into ${w.zoneFile}: " +
            s"health ${before._1} -> $health (max ${c.getSelectedCharacterMaxHealth}), items ${before._2} -> ${items(c)}, " +
            s"tally ${before._3}/${before._4} -> ${c.killCount}/${c.deathCount}, ${ms.toInt}ms in neither zone")
        }}, 500, TimeUnit.MILLISECONDS)
      }
      c.selectCharacter(roster(rnd.nextInt(roster.size)))
      c.joinMmo()
      waitUntil(s"$name in the world", 60000)(inTheWorld(c))
      w
    }

    /** Where `w` is going in the zone it is in: the Citadel's north and east gates in turn, straight
      * back out of the other two. */
    def target(w: Walker): String = WorldRegistry.mmoZoneOf(w.zoneFile) match {
      case "wildwood" => "south"
      case "colony" => "west"
      case _ =>
        if (w.cameFrom == "wildwood") w.nextHubGate = "east"
        else if (w.cameFrom == "colony") w.nextHubGate = "north"
        w.nextHubGate
    }

    /** One player's hands, every step: a step nearer the gate it is going to, and a shot at someone in
      * sight, but near the gate. */
    def act(w: Walker): Unit = try {
      val c = w.c
      val notice = c.crossingNotice
      if (notice != null && (notice ne w.lastNotice)) {
        w.lastNotice = notice
        refused.computeIfAbsent(notice.word, _ => new java.util.concurrent.atomic.AtomicInteger()).incrementAndGet()
      }
      if (c.clientState != ClientState.PLAYING || !c.isPlaced || c.getIsDead || c.inNeitherZone) return
      val world = c.getWorld
      if (world.gates.isEmpty || WorldRegistry.mmoZoneOf(w.zoneFile) == null) return
      val gateName = target(w)
      val g = world.gate(gateName)
      if (g == null) return
      val dist = field(w.zoneFile, gateName)
      val pos = c.getLocalPosition
      def d(x: Int, y: Int): Int = if (x < 0 || y < 0 || x >= world.width || y >= world.height) Int.MaxValue else dist(y * world.width + x)
      val here = d(pos.getX, pos.getY)
      val ways = dirs.filter { case (dx, dy) => world.canStep(pos.getX, pos.getY, dx, dy) && d(pos.getX + dx, pos.getY + dy) < here }
      if (ways.nonEmpty) {
        val (dx, dy) = ways.minBy { case (dx, dy) => d(pos.getX + dx, pos.getY + dy) * 10 + w.rnd.nextInt(10) }
        c.movePlayer(dx, dy)
      } else if (here == Int.MaxValue) {
        // Somewhere the field doesn't reach (put down by a respawn among walls): a step anywhere open
        val (dx, dy) = dirs(w.rnd.nextInt(dirs.size))
        if (world.canStep(pos.getX, pos.getY, dx, dy)) c.movePlayer(dx, dy)
      }
      val now = System.currentTimeMillis()
      if (now >= w.nextShot && now - w.arrivedAt > 1000 && !c.attacksLocked && Crossing.cellsFrom(g, pos.getX, pos.getY) > 15) {
        val others = c.getPlayers.values().asScala.iterator.filter(_.getId != w.id).toIndexedSeq
        if (others.nonEmpty) {
          val t = others(w.rnd.nextInt(others.size)).getPosition
          c.setMouseWorldPosition(t.getX + 0.5, t.getY + 0.5)
          c.pressPrimary()
          c.releasePrimary()
        }
        w.nextShot = now + 600 + w.rnd.nextInt(400)
      }
    } catch { case e: Throwable => if (failures.incrementAndGet() < 20) System.err.println(s"Load: a walker failed: $e") }

    for (stage <- stages) {
      val start = System.currentTimeMillis()
      (walkers.size until stage).grouped(16).foreach { group =>
        val made = new ConcurrentHashMap[Int, Walker]()
        val threads = group.map { i =>
          val t = new Thread(() => try made.put(i, arrive(s"mx$run$i", new Random(seed * 1000003L + i)))
            catch { case e: Throwable => System.err.println(s"Load: player $i: $e") })
          t.start()
          t
        }
        threads.foreach(_.join())
        group.foreach(i => Option(made.get(i)).foreach { w =>
          walkers += w
          val step = math.max(50, w.c.moveStepIntervalMs + 15).toLong
          acting.scheduleAtFixedRate(() => act(w), w.rnd.nextInt(step.toInt).toLong, step, TimeUnit.MILLISECONDS)
        })
      }
      println(s"STAGE-READY $stage: ${walkers.count(w => inTheWorld(w.c))} of ${walkers.size} players in the world after " +
        s"${(System.currentTimeMillis() - start) / 1000}s; settling ${settleS}s")
      Thread.sleep(settleS * 1000L)

      val holdStart = System.currentTimeMillis()
      println(s"HOLD-START $stage $holdStart")
      Seq(healthSame, healthRegen, healthOff, itemsSame, itemsOff, tallySame, tallyOff).foreach(_.set(0))
      refused.clear()
      val rtts = mutable.ArrayBuffer[Int]()
      for (_ <- 1 to holdS) {
        Thread.sleep(1000)
        walkers.foreach { w => val r = w.c.lastRoundTripMs; if (r >= 0 && inTheWorld(w.c)) rtts += r }
      }
      val holdEnd = System.currentTimeMillis()
      // What everyone else is shown of each player's kills and deaths, against their own
      var seenRight = 0; var seenWrong = 0
      for (w <- walkers; other <- walkers if (other ne w) && w.c.getPlayers.containsKey(other.id)) {
        if (w.c.killsOf(other.id) == other.c.killCount && w.c.deathsOf(other.id) == other.c.deathCount) seenRight += 1
        else seenWrong += 1
      }
      val held = crossings.asScala.filter { case (at, _) => at >= holdStart && at <= holdEnd }.map(_._2).toIndexedSeq.sorted
      def pct(xs: IndexedSeq[Double], p: Double): Double = if (xs.isEmpty) -1 else xs(math.min(xs.size - 1, (p / 100 * xs.size).toInt))
      val out = walkers.count(w => w.c.clientState != ClientState.PLAYING || !w.c.isMmoMode)
      val sortedRtt = rtts.sorted
      def rtt(p: Double): Int = if (sortedRtt.isEmpty) -1 else sortedRtt(math.min(sortedRtt.size - 1, (p / 100 * sortedRtt.size).toInt))
      val words = refused.asScala.map { case (w, n) => s"${CrossingWord.nameOf(w)} ${n.get}" }.mkString(", ")
      println(f"STAGE $stage: crossing, ${walkers.size} players, ${held.size} crossings in the hold " +
        f"(${held.size.toDouble / holdS}%.1f a second), in neither zone p50 ${pct(held, 50)}%.0fms p99 ${pct(held, 99)}%.0fms " +
        f"max ${if (held.isEmpty) -1.0 else held.last}%.0fms; refused: ${if (words.isEmpty) "none" else words}; " +
        s"health the same ${healthSame.get}, more by regeneration ${healthRegen.get}, off ${healthOff.get}; " +
        s"items the same ${itemsSame.get}, off ${itemsOff.get}; tally the same ${tallySame.get}, off ${tallyOff.get}; " +
        s"tallies shown right $seenRight, wrong $seenWrong; rtt p50 ${rtt(50)}ms p99 ${rtt(99)}ms; $out players out of the world; " +
        s"hold $holdStart-$holdEnd")
    }

    // Hands off: the last crossings over, then who everyone is said again (every other saying, every
    // Sight.SayAgainMs: a kill made by a shot left in another zone is told only to its maker, and their
    // board catches up then), and what everyone else is shown of each player's kills and deaths against
    // their own, with nothing changing them. A stage's line is taken mid-fight, where a kill a tick old
    // is still on its way to whoever saw it
    val quietMs = 2L * Sight.SayAgainMs + 2000L
    acting.shutdownNow()
    acting.awaitTermination(5, TimeUnit.SECONDS)
    Thread.sleep(quietMs)
    var right = 0; var wrong = 0
    for (w <- walkers; other <- walkers if (other ne w) && w.c.getPlayers.containsKey(other.id)) {
      if (w.c.killsOf(other.id) == other.c.killCount && w.c.deathsOf(other.id) == other.c.deathCount) right += 1
      else {
        wrong += 1
        if (wrong <= 5) println(s"QUIET-WRONG: ${w.c.playerName} shows ${other.c.playerName} " +
          s"${w.c.killsOf(other.id)}/${w.c.deathsOf(other.id)}, who has ${other.c.killCount}/${other.c.deathCount}")
      }
    }
    println(s"QUIET: nobody acting for ${quietMs / 1000.0}s, tallies shown right $right, wrong $wrong; " +
      s"${walkers.count(_.c.inNeitherZone)} in neither zone, ${walkers.count(w => !inTheWorld(w.c))} out of the world")
    checks.shutdownNow()
    walkers.foreach(w => try w.c.disconnect() catch { case _: Throwable => })
    println("Load: done")
    System.exit(0)
  }
}

