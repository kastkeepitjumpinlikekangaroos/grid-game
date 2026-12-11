package com.gridgame.server.game

import com.gridgame.common.Constants
import com.gridgame.common.GameClock
import com.gridgame.common.model._
import com.gridgame.common.observability.Attrs
import com.gridgame.common.observability.Metrics
import com.gridgame.common.protocol._
import com.gridgame.common.world.WorldLoader
import com.gridgame.server.net.Outbox
import com.gridgame.server.net.UdpBatches

import java.util.UUID
import java.util.concurrent.Executors
import java.util.concurrent.ScheduledExecutorService
import java.util.concurrent.TimeUnit

/**
 * One running match: its players (registry), projectiles, items and traps, its world, its teams, its
 * clock and its ticks. What happens in it is spread over the traits it is made of, a file each:
 *
 *  - Opening            its first thirty seconds: the Teams wall, the free-for-all ceasefire
 *  - Broadcasts         telling everyone in the match
 *  - PlayerSync         what everyone is told about a player, and the server moving one
 *  - ProjectileEffects  what projectiles do: moves, hits, blasts and their effects
 *  - TrapEffects        traps going off
 *  - Vitals             burns, poisons and regeneration
 *  - Lives              deaths scored, and respawns
 *  - Arrivals           players arriving in a world that doesn't end (the MMO's), and where its lives start
 *  - Crossings          a zone of the MMO's world: its gates, a player leaving through one with what they carry
 *  - Mobs               the mobs of a world whose map has camps (the MMO's zones): asleep, strolling, after someone
 *  - Quests             the quests of a world that doesn't end: each player's log, taken and handed in by its giver
 *  - Gold               the gold of a world that doesn't end: each player's purse, what a mob drops and a quest pays
 *  - Chests             the zone's chest of gold: where it stands, its guards, who opens it, where the next one goes
 *  - Shops              a town's shop (the MMO's): its keeper selling, for gold, the items that lie on the ground
 *  - Towns              the towns of a world that doesn't end: their people, and whoever broke their peace wanted by them
 *  - Escorts            the travellers of a world that doesn't end walking with whoever is taking them home
 *  - Hires              the hirelings of a world that doesn't end: a town's people hired to walk and fight with whoever paid
 *  - Companions         how a traveller and a hireling walk with their player and strike beside them
 *  - Watchers           whoever watches a match without playing in it (a bout of a tavern's pit), told all of it
 *  - Arenas             a tavern's pit (the MMO's): its requests sent on to the central server, its state told to
 *                       everyone in the tavern, a player taken out to a bout, the book's word and gold to a player
 *  - Waves              an adventure's hall (the MMO's): its zone's mobs down it in waves, a wave at a time, again
 *                       from the first when its party falls
 *  - Pets               the pets of a world that doesn't end: bought at a town's shop, who follows whom, told to
 *                       whoever is in sight of their owner
 *
 * What its players send it is ClientHandler's to judge. `start` schedules its ticks; a test calls
 * `begin` instead and runs them itself.
 *
 * `matchId` is the match's own id: its players' clients are told it (GameEvent.MATCH_INFO), and a
 * problem report names the match it is about by it, to be kept with [[journal]]. A match server's
 * match has the one the server that sent it there gave it.
 */
class GameInstance(val gameId: Short, val worldFile: String, val durationMinutes: Int, host: MatchHost,
                   val matchId: UUID = UUID.randomUUID())
    extends Opening with Broadcasts with PlayerSync with ProjectileEffects with TrapEffects with Vitals with Lives
    with Arrivals with Crossings with Mobs with Quests with Gold with Chests with Shops with Taverns with Towns with Escorts
    with Hires with Companions with Watchers with Arenas with ItemEffects with Fellows with Waves with Pets {
  /** Where the match's packets go out. */
  def outbox: Outbox = host.outbox

  /** What each player is to be sent by datagram at the end of the tick (Broadcasts). */
  private[server] val datagrams = new UdpBatches(host.outbox)

  /**
   * Who is told what in a world told by range (the MMO's: design/mmo.md, *Told only what is near*),
   * or null: a match, where everyone hears everything. Set, by [[tellOnlyWhoIsNear]], before the
   * world begins.
   */
  @volatile private[server] var nearby: Nearby = _

  /** Tell each player of this world only what happens near them (Nearby), not all of it. */
  def tellOnlyWhoIsNear(): Unit = nearby = new Nearby(this)

  /** Is each player of this world told only what is near them? */
  def toldByRange: Boolean = nearby != null

  /** What the server saw and decided in the match, for a problem report about it (MatchJournal).
    * Before `handler`, which hands it to its validator. */
  val journal = new MatchJournal(matchId)

  val registry = new ClientRegistry()
  // Every blow that lands in the match is told to its towns, which keep their peace by it (Towns), to
  // its travellers walking with someone, who join the fights of whoever they walk with (Escorts), to its
  // hirelings, who join their hirers' (Hires), and to the world's own bots, who strike back at whoever strikes
  // them (server.bots WorldBots); and whoever struck it heals by it if a blood drop runs in them (ItemEffects)
  registry.witness = (by, victim, damage) => {
    drinkBlood(by, victim, damage)
    blowLanded(by, victim, damage)
    escortSawBlow(by, victim, damage)
    hireSawBlow(by, victim, damage)
    val bots = botController
    if (bots != null) bots.sawBlow(by, victim, damage)
  }
  val teamAssignments = new java.util.concurrent.ConcurrentHashMap[UUID, Byte]()
  var gameMode: Byte = 0 // 0=FFA, 1=Teams
  val projectileManager = new ProjectileManager(registry, isTeammate, () => divider)
  val itemManager = new ItemManager()
  val trapManager = new TrapManager(registry, isTeammate)
  val killTracker = new KillTracker()
  val handler = new ClientHandler(this)
  var world: WorldData = _
  val modifiedTiles = new java.util.concurrent.ConcurrentHashMap[(Int, Int), Int]()
  // When each modified tile changed, for a step the change hadn't reached yet (changedLately)
  private[game] val tileChangedAt = new java.util.concurrent.ConcurrentHashMap[(Int, Int), java.lang.Long]()

  /** Did the cell at (x, y) change (a fence going up) so lately that a client may not have heard
    * yet (NETWORK_TOLERANCE_MS)? A step onto it, or past its corner, was sent knowing nothing of it. */
  def changedLately(x: Int, y: Int): Boolean = {
    // (A boxed Long: read as a Scala Long, a cell that never changed came back as 0, not null)
    val at = tileChangedAt.get((x, y))
    at != null && GameClock.now() - at.longValue() < Constants.NETWORK_TOLERANCE_MS
  }

  /**
   * Does nothing of `id1`'s land on `id2`? Asked as (whose blow, on whom): every place a blow lands asks
   * it so (a shot, a splash, a trap, whose barrier stops whose shot), and with a traveller walking with
   * someone or a hireling it is not the same both ways round (Escorts, Hires).
   */
  def isTeammate(id1: UUID, id2: UUID): Boolean = {
    // Two of a party of the MMO's world, or one and the other's hireling or traveller, or theirs (Fellows): on one
    // side, whatever else either is
    if (areFellows(id1, id2)) return true
    if (hasMobs || hasTowns || escortsEver || hiresEver) {
      // Mobs are on one side, whatever the match: no mob's blow, splash or burn lands on another
      // (a town's people are mobs in this: Townsfolk.is)
      val mob1 = Mob.is(id1)
      val mob2 = Mob.is(id2)
      // A hireling (Hires): their blows land on the world's mobs, and on a player or another player's
      // hireling only in a fight with them or their hirer (hireMayStrike), so they start no fight of their own;
      // on them, a mob's lands and any player's but their hirer's, and nothing of a town's people's or of a
      // traveller's (another hireling's, as that hireling's own rule says)
      if (mob1 && Hireling.is(id1))
        return !(if (mob2 && !Hireling.is(id2)) !Townsfolk.is(id2) && !Escort.is(id2) else hireMayStrike(id1, id2))
      if (mob2 && Hireling.is(id2)) return if (mob1) Townsfolk.is(id1) || Escort.is(id1) else id1.equals(hireOwnerOf(id2))
      // A traveller walking with someone (Escorts): their blows land on the world's mobs and on nobody
      // else; on them, a mob's lands and any player's but their own player's (whoever likes mischief may
      // strike someone else's down: design/mmo.md, *Escorts*), and nothing of a town's people's or of
      // another traveller's
      if (mob1 && Escort.is(id1)) return !(mob2 && !Townsfolk.is(id2) && !Escort.is(id2))
      if (mob2 && Escort.is(id2)) return if (mob1) Townsfolk.is(id1) || Escort.is(id1) else id1.equals(escortOwnerOf(id2))
      if (mob1 && mob2) return true
      // And a town's people are on the side of everyone but whoever broke its peace: no blow of
      // theirs lands on anyone else, and nobody else's lands on them (Towns)
      if (mob1 != mob2 && Townsfolk.is(if (mob1) id1 else id2)) return !isWanted(if (mob1) id2 else id1)
    }
    if (gameMode == 0) return false
    val team1: java.lang.Byte = teamAssignments.get(id1)
    val team2: java.lang.Byte = teamAssignments.get(id2)
    team1 != null && team2 != null && team1.byteValue() != 0 && team1.byteValue() == team2.byteValue()
  }

  /** What its players are told the map is (WORLD_INFO): a file in worlds/, a zone's with its folder
    * (realm/citadel.json). Null for the world file's own name. */
  @volatile var mapName: String = _

  /** The map as WORLD_INFO names it. */
  private[server] def worldInfoName: String =
    if (mapName != null) mapName else new java.io.File(worldFile).getName

  @volatile var isPractice: Boolean = false
  /**
   * A world that doesn't end, the MMO's (design/mmo.md): no opening, no deadline and no clock, R
   * ready from the first moment as in practice, players arriving in it while it runs (Arrivals) and
   * each life starting near where the last one ended. Set before it begins.
   */
  @volatile var persistent: Boolean = false
  /** The bots playing in this match, if any: they stop with it. A zone of the MMO's world has its own
    * (server.bots WorldBots, run on its mobs' clock), set as it is opened (MatchLauncher.openWorld). */
  @volatile var botController: MatchBots = _
  // A thread for each of the match's clocks (clocked), one for its respawns and one for its end
  @volatile private var clockExecutors: Seq[ScheduledExecutorService] = Nil
  @volatile private var endExecutor: ScheduledExecutorService = _
  private[game] var respawnExecutor: ScheduledExecutorService = _
  /** When the first projectile tick was due, on System.nanoTime, and each after it every
    * PROJECTILE_SPEED_MS: how late each runs is TickStats'. 0 for a match the test ticks by hand. */
  @volatile private var tickOriginNanos: Long = 0L
  /** How late this match's own projectile ticks ran, and how long they took, since its last reading:
    * what a zone server's status line says of each of its zones (TickStats counts every match's). */
  val ticks = new TickWindow
  /** The projectile tick's name among the match's clocks (its thread: match-<id>-tickProjectiles). */
  private val ProjectileClock = "tickProjectiles"
  /** The mobs' clock's name among them (its thread: match-<id>-mobs). */
  private val MobsClock = "mobs"
  /**
   * The match clock, on the clock that only runs forward (GameClock.nanos: System.nanoTime, but
   * for a test's own): the clock the executor that ends the match counts on, so the end comes round
   * exactly when the time is up. The wall clock is no good for it. The system sets it by a few tens
   * of milliseconds, back as often as forward, every 25 minutes or so (timed, on macOS), and the
   * executor never sees it.
   */
  private var startNanos: Long = 0L
  private var endsAtNanos: Long = 0L
  /** When the match began, on the wall clock the attacks' cooldowns are timed on: R's first minute
    * counts from here (`firstResetFrom`). A test sets it back to have R ready. */
  @volatile private[server] var startedAtMs: Long = 0L
  /** What everyone's first R waits its minute from (CooldownResetRequests, the bots): the match's
    * start, so nobody has it before the fighting has gone on a while; but practice, where a player
    * goes to try a character out, has it from the first moment. */
  private[server] def firstResetFrom: Long = if (isPractice || persistent) 0L else startedAtMs
  /** How long the match lasts: its minutes, unless a test wants a shorter one. */
  private[server] var durationMs: Long = durationMinutes * 60000L
  @volatile private[game] var running = false
  private[game] val spawnLock = new Object()

  def loadWorld(): Unit = {
    if (worldFile.nonEmpty) {
      // A map that can't be loaded is no match: it used to be played as an empty world of 200 by 200 while its
      // players' clients loaded the real map (and a zone of the MMO's world opened with no gates, camps or town),
      // where now the launch fails, as any other that can't be started does (MatchLauncher)
      world = try WorldLoader.load(worldFile) catch {
        case e: Exception => throw new IllegalStateException(s"the map $worldFile couldn't be loaded: ${e.getMessage}", e)
      }
      println(s"GameInstance[$gameId]: Loaded world '${world.name}' (${world.width}x${world.height})")
    } else {
      world = WorldData.createEmpty(200, 200)
    }
  }

  /** Put the match in play: world loaded, clock running. start() also schedules the ticks that
    * drive it; tests call this alone and run the ticks themselves. */
  private[server] def begin(): Unit = {
    if (world == null) loadWorld()
    startNanos = GameClock.nanos()
    endsAtNanos = startNanos + durationMs * 1000000L
    startedAtMs = GameClock.now()
    beginOpening()
    // A world that doesn't end has its map's mobs in it from the first moment (Mobs): at home, asleep;
    // and its chest of gold somewhere in its wilds, its guards round it (Chests)
    if (persistent) {
      // ...and its items as thick on its ground as a zone's have always been (`itemsPerBatch`)
      itemManager.mostOnTheGround = mostItemsOnTheGround
      spawnMobs()
      placeFirstChest()
      // And its towns' people at their homes (Towns)
      settleTowns()
    }
    running = true
    journalStart()
  }

  /** The journal's first lines: the match, and everyone in it as it begins. */
  private def journalStart(): Unit = {
    journal.begin()
    val map = if (worldFile.nonEmpty) new java.io.File(worldFile).getName else "no map file"
    val size = if (world != null) s" (${world.width}x${world.height})" else ""
    val mode = if (gameMode == 1) "Teams" else "free-for-all"
    val length = if (persistent) "a world that doesn't end" else s"$durationMinutes min"
    journal.note(s"match $matchId began on $map$size: $mode, $length${if (isPractice) ", practice" else ""}, $describeOpening")
    registry.forEachPlayer { p => if (!Mob.is(p.getId)) {
      val pos = p.getPosition
      val team = if (p.getTeamId != 0) s", team ${p.getTeamId}" else ""
      val bot = if (TeamAssignment.isBot(p.getId)) ", a bot" else ""
      journal.note(p, s"plays ${MatchJournal.characterName(p.getCharacterId)}$team$bot, from (${pos.getX},${pos.getY})")
    }}
  }

  /** Which match this is (GameEvent.MATCH_INFO), for a problem report from a player in it to name. */
  private[server] def matchInfoPacket(): GameEventPacket =
    new GameEventPacket(outbox.nextSeq(), new UUID(0L, 0L), Packet.getCurrentTimestamp, GameEvent.MATCH_INFO,
      gameId = gameId, targetId = matchId)

  /**
   * Everything a started match does on a clock, and how often: `start` gives each a thread of its
   * own, and a test plays the same list on a clock of its own (MatchClockwork in the tests' SimKit),
   * so what is scheduled here is what both run. The projectile tick is first: `start` times it
   * (TickStats) from the moment it books it. A respawn and the match's end are booked as they
   * fall due (Lives.scheduleRespawn, endMatch), and the bots are run by their own BotController. A
   * world with mobs runs them on a clock of this list (Mobs).
   */
  private[server] def clocked: Seq[Clocked] = Seq(
    Clocked(ProjectileClock, Constants.PROJECTILE_SPEED_MS.toLong, Constants.PROJECTILE_SPEED_MS.toLong, () => tickProjectiles()),
    // Burns, poisons and regeneration
    Clocked("tickPlayers", Constants.PLAYER_TICK_MS.toLong, Constants.PLAYER_TICK_MS.toLong, () => tickPlayers()),
    // A batch as the match starts, and one every minute after
    Clocked("spawnItem", 0L, Constants.ITEM_SPAWN_INTERVAL_MS.toLong, () => spawnItemBatch(itemsPerBatch)),
    Clocked("syncTimer", Constants.TIME_SYNC_INTERVAL_S * 1000L, Constants.TIME_SYNC_INTERVAL_S * 1000L, () => syncTimer())) ++
    // A world with mobs: their steps as they fall due, and their look round (Mobs); the same clock
    // puts the zone's chest down, so a world with a chest and no mobs has it too (Chests), and runs
    // its towns' people (Towns)
    // and the travellers walking with someone, who may come into any of a world's zones (Escorts)
    (if (hasMobs || hasTowns || persistent) Seq(Clocked(MobsClock, Mobs.StepMs, Mobs.StepMs, () => tickMobs())) else Nil)

  /** How many items a batch spawns, by the size of the map: one to every 2000 cells, three at least
    * and twenty at most. **A zone of the MMO's world has them as thick on its ground as they have always
    * been there**: twenty, or one to every `ItemManager.ZoneGroundAnItem` cells of it that can be walked on if
    * that is more, which in none of the zones 720 cells across it is (the widest ground of them, the
    * Dunes's 324,000 cells, is 19 by it) and in a zone four times as wide is about three hundred. With a
    * batch of twenty and forty at the most on the ground, a zone sixteen times the size had a sixteenth of
    * the items to a screen. (A building's inside and an adventure's hall have none: `spawnItemBatch`.) */
  private[server] def itemsPerBatch: Int = {
    val bySize = Math.max(3, Math.min(20, world.width * world.height / 2000))
    if (persistent) Math.max(bySize, world.walkableCells / ItemManager.ZoneGroundAnItem) else bySize
  }

  /** How many items lie on the ground at the most: forty, or in a zone of the MMO's world two batches of
    * its own if that is more (`itemsPerBatch`: forty in today's zones). */
  private[server] def mostItemsOnTheGround: Int =
    if (persistent) Math.max(ItemManager.MostOnTheGround, 2 * itemsPerBatch) else ItemManager.MostOnTheGround

  def start(): Unit = {
    begin()

    // Helper: wrap a Runnable in try-catch so ScheduledExecutorService doesn't silently die. An
    // Error too: one escaping a periodic task cancels it for good, and the match stood still
    def safeRunnable(name: String)(body: => Unit): Runnable = new Runnable {
      def run(): Unit = try { body } catch {
        case e: Throwable =>
          System.err.println(s"GameInstance[$gameId] $name error: $e")
          journal.note(s"error in $name: ${MatchJournal.describe(e)}")
      }
    }

    // Each of the match's clocks on a thread of its own. What is due as the match starts (its first
    // items) is done here, before start returns: the launcher has everyone in the match by now, so
    // they are told of them, and nothing else of the match comes first
    clockExecutors = Nil
    clocked.foreach { c =>
      val executor = Executors.newSingleThreadScheduledExecutor(threadNamed(c.name))
      // Kept as it is made: were what is run below to throw, `stop` still finds it to shut down
      clockExecutors :+= executor
      if (c.firstAfterMs == 0L) c.run()
      val task = safeRunnable(c.name)(c.run())
      val firstMs = if (c.firstAfterMs == 0L) c.everyMs else c.firstAfterMs
      // The projectile tick is timed (TickStats) from the moment it is booked. Timed from before the
      // clocks were made, the milliseconds a JVM's first match takes to make them (executors, classes,
      // lambdas) counted against every tick it ran: a match server's status line, and the world
      // bench's verdict on a world (its only match), said ticks were late that were on time
      if (c.name == ProjectileClock) tickOriginNanos = System.nanoTime() + firstMs * 1000000L
      executor.scheduleAtFixedRate(task, firstMs, c.everyMs, TimeUnit.MILLISECONDS)
    }

    // Shared executor for respawn scheduling
    respawnExecutor = Executors.newSingleThreadScheduledExecutor(threadNamed("respawns"))

    // The end, on the clock that only runs forward: none for a world that doesn't end
    if (!persistent) {
      endExecutor = Executors.newSingleThreadScheduledExecutor(threadNamed("end"))
      endExecutor.schedule(
        safeRunnable("endMatch")(endMatch()),
        endsAtNanos - GameClock.nanos(),
        TimeUnit.NANOSECONDS
      )
    }

    Metrics.matchesStarted.add(1L, io.opentelemetry.api.common.Attributes.builder()
      .putAll(Attrs.modeOf(gameMode))
      .putAll(if (isPractice) Attrs.MatchPractice else if (persistent) Attrs.MatchMmo else Attrs.MatchCasual)
      .build())
    println(s"GameInstance[$gameId]: Started (${if (persistent) "a world that doesn't end" else s"$durationMinutes min"}), match $matchId")
  }

  /** A thread of this match's, named for it and for what it runs: a thread dump, or a profile of a
    * busy server, says whose tick is whose. */
  private def threadNamed(what: String): java.util.concurrent.ThreadFactory = (r: Runnable) => {
    val t = new Thread(r, s"match-$gameId-$what")
    t.setDaemon(false)
    t
  }

  def stop(): Unit = {
    running = false
    if (botController != null) botController.stop()
    clockExecutors.foreach { e => e.shutdown(); e.shutdownNow() }
    if (respawnExecutor != null) { respawnExecutor.shutdown(); respawnExecutor.shutdownNow() }
    if (endExecutor != null) { endExecutor.shutdown(); endExecutor.shutdownNow() }
    // Release manager state and unregister their async gauges. Without this, the
    // gauge callbacks remain registered against OTel's meter and keep reporting the
    // post-mortem sizes of projectiles/items, and across matches the callbacks
    // accumulate (memory leak + metric corruption).
    projectileManager.close()
    itemManager.close()
    trapManager.close()
    modifiedTiles.clear()
    tileChangedAt.clear()
    teamAssignments.clear()
    datagrams.clear()
    forgetMobs()
    forgetQuests()
    forgetGold()
    forgetDrinks()
    forgetPets()
    forgetChest()
    forgetTowns()
    forgetEscorts()
    forgetHires()
    forgetWaves()
    if (nearby != null) nearby.clear()
    journal.note("the match stopped")
    println(s"GameInstance[$gameId]: Stopped")
  }

  /** Rounded up: a countdown shows the second that is running out, and reads 0 once the time is up.
    * A world that doesn't end has no countdown: 0. */
  def getRemainingSeconds: Int = {
    if (persistent) return 0
    val left = endsAtNanos - GameClock.nanos()
    if (left <= 0L) 0 else ((left + 999999999L) / 1000000000L).toInt
  }

  def getElapsedSeconds: Int = ((GameClock.nanos() - startNanos) / 1000000000L).toInt

  def isTimeUp: Boolean = !persistent && GameClock.nanos() - endsAtNanos >= 0L

  def isRunning: Boolean = running

  private val projectileTickAttrs = Attrs.tickPhase("projectile")
  private val timerTickAttrs = Attrs.tickPhase("timer")

  /**
   * The projectile tick running now, or last run: 1 for the first. Every projectile packet carries
   * it (ProjectilePacket.getTick), so a client can put each position on the server's own timeline
   * and fly the projectile between them (NetProjectile). A MOVE is sent at the end of its tick; a
   * SPAWN, whenever the shot was fired, carries the tick before the one that first moves it.
   * Written by the projectile tick only.
   */
  @volatile private[game] var projectileTick = 0

  private[server] def getProjectileTick: Int = projectileTick

  private[server] def tickProjectiles(): Unit = {
    if (!running || world == null) return
    val tickStart = System.nanoTime()
    projectileTick += 1

    syncOpening()
    projectileManager.tick(world).foreach(applyProjectileEvent)
    // Traps on the ground: the ones that have run out, and the ones somebody is standing on.
    // A player who walked onto one between ticks has already sprung it (ClientHandler); this
    // catches everyone standing on one, bots and players the server itself moved included.
    applyTrapEvents(trapManager.tick(GameClock.now()))
    pickUpItemsInReach()
    // Gold lying on the ground, to whoever stands by it (Gold: a world that doesn't end has some)
    tickGold()
    // The tick's end: what it wrote by TCP flushed, and every player sent their datagram — what
    // this tick said by UDP, and everything else said that way since the last
    flushTcp()
    sendDatagrams()
    val took = System.nanoTime() - tickStart
    Metrics.tickDuration.record(took / 1e6, projectileTickAttrs)
    val origin = tickOriginNanos
    if (origin != 0L) {
      val late = tickStart - (origin + (projectileTick - 1).toLong * Constants.PROJECTILE_SPEED_MS * 1000000L)
      TickStats.record(late, took)
      ticks.record(late, took)
    }
  }

  /**
   * Every player within reach of an item takes it, once they have room for it (ItemManager holds
   * them to ten). A step takes what it reaches at once (ClientHandler), but nothing else was ever
   * checked: an item that appeared beside someone standing still stayed on the ground, and so did
   * one that had found them full after they used an item to make room, until they next stepped.
   * Bots pick up on their own tick (BotItems), and practice's passive ones not at all.
   */
  private def pickUpItemsInReach(): Unit =
    registry.forEachAwake { p =>
      // (Nor anyone on their way out through a gate or a door: what they carry was taken as they stepped onto its pad,
      // and an item put in their inventory after went nowhere)
      if (!p.isDead && !p.isCrossing && !TeamAssignment.isBot(p.getId)) {
        val pos = p.getPosition
        val taken = itemManager.checkPickup(p.getId, pos.getX, pos.getY)
        if (taken.isDefined) broadcastItemPickup(taken.get.item, p.getId)
      }
    }

  /** Is this world a building's inside (the MMO's: design/mmo.md, *Buildings*), its one region the room,
    * named for the building? Nothing lies on the floor of one for the taking: the shop sells it (*Shops*). */
  private[server] def insideABuilding: Boolean = {
    val w = world
    w != null && w.regions.size == 1 && Townsfolk.isInside(w.regions.head.name)
  }

  private[server] def spawnItemBatch(count: Int): Unit = {
    // (No item lies on a building's floor for the taking: inside a shop that is what its keeper sells; nor on an
    // adventure's hall's, which is its waves': Waves)
    if (!running || world == null || insideABuilding || world.isAdventure) return
    val zeroUUID = new UUID(0L, 0L)
    var spawned = false
    var i = 0
    while (i < count) {
      itemManager.randomItem(world).foreach { item =>
        val packet = new ItemPacket(
          outbox.nextSeq(),
          zeroUUID,
          item.x, item.y,
          item.itemType.id,
          item.id,
          ItemAction.SPAWN
        )
        broadcastBuffered(packet)
        // On the ground only now, with its SPAWN written to every channel: a PICKUP for it is
        // written after, so no client can hear of its pickup before it hears it is there
        itemManager.place(item)
        spawned = true
        Metrics.itemsSpawned.add(1L, Attrs.itemTypeAttrs(item.itemType.id))
      }
      i += 1
    }
    if (spawned) flushTcp()
  }

  /**
   * The end of the match, scheduled for the moment its time is up. The syncs below used to end it,
   * the first to find the time up, and the one due at the deadline comes round only a few
   * milliseconds after it: with the wall clock set back further than that during the match, it
   * found a second left, and the match ran on for another ten with every countdown at 0:00.
   */
  private def endMatch(): Unit = if (running) host.endGame(gameId)

  /** The time left, as everyone is told it every TIME_SYNC_INTERVAL_S. */
  private[server] def timeSyncPacket(): GameEventPacket = new GameEventPacket(
    outbox.nextSeq(),
    new UUID(0L, 0L),
    GameEvent.TIME_SYNC,
    gameId,
    getRemainingSeconds,
    0.toShort, 0.toShort, null, 0.toByte, 0.toShort, 0.toShort
  )

  /** Tell everyone the time left, while there is any (a world that doesn't end has no clock to tell). */
  private[server] def syncTimer(): Unit = {
    if (!running || isTimeUp || persistent) return
    val tickStart = System.nanoTime()
    broadcastToInstance(timeSyncPacket())
    Metrics.tickDuration.record((System.nanoTime() - tickStart) / 1e6, timerTickAttrs)
  }

}

/** One of the things a started match does on a clock (GameInstance.clocked): `run`, first
  * `firstAfterMs` after the match starts (0: as it starts) and then every `everyMs`. */
private[server] final case class Clocked(name: String, firstAfterMs: Long, everyMs: Long, run: () => Unit)
