package com.gridgame.client.game

import com.gridgame.client.i18n.Messages
import com.gridgame.common.WorldRegistry
import com.gridgame.common.model.{Crossing, WorldData}
import com.gridgame.common.protocol.{CrossingWord, GameEventPacket}
import com.gridgame.common.world.WorldLoader

import java.util.concurrent.{CompletableFuture, ConcurrentHashMap, Executors, TimeUnit}

/**
 * A crossing under way (GameClient.zoneChange): the zone it goes to (its name in WorldRegistry.MmoAllZones),
 * as its title is lettered, and when it began (System.nanoTime: the zone's cut heard), when the next
 * zone's world was set (its WORLD_INFO) and when it ended (the next zone's join echo placing us), each 0
 * until then. The renderer fades the frame through it by these (render/CLAUDE.md, *Through a gate*):
 * dark over `FadeOutMs`, held while we are in neither zone, light again over `FadeInMs` from when we are
 * placed (or the dark would have been whole, if that was quicker), the zone's name over it all and a
 * moment after. The next zone is never drawn half dark: from the moment its world is set the frame is
 * wholly dark however far the fade had got (a crossing on a fast network takes a few milliseconds, well
 * inside the fade), until it may come back.
 */
final class ZoneChangeState(@volatile var zone: String, val startedNs: Long, titled: String = null) {
  @volatile var switchedNs = 0L
  @volatile var placedNs = 0L

  /** What is lettered over the fade: the zone's name, or what a trip to a bout of a tavern's pit says (Pits). */
  def title: String = if (titled != null) titled else WorldRegistry.mmoZoneTitle(zone)

  /** When the frame begins to come back: once placed, and never before it would have gone wholly dark. */
  private def lightFromNs: Long = Math.max(placedNs, startedNs + (ZoneChangeState.FadeOutMs * 1000000L).toLong)

  /** How dark the world is drawn at `nowNs`: 0 not at all, 1 wholly. */
  def darkness(nowNs: Long): Float =
    if (placedNs == 0L) {
      if (switchedNs != 0L) 1f
      else Math.min(1f, Math.max(0f, (nowNs - startedNs) / 1e6f / ZoneChangeState.FadeOutMs))
    } else Math.min(1f, Math.max(0f, 1f - (nowNs - lightFromNs) / 1e6f / ZoneChangeState.FadeInMs))

  /** How strongly the zone's name is lettered over it at `nowNs`. */
  def titleAlpha(nowNs: Long): Float = {
    val in = Math.min(1f, Math.max(0f, (nowNs - startedNs) / 1e6f / ZoneChangeState.FadeOutMs))
    if (placedNs == 0L) in
    else {
      val since = (nowNs - lightFromNs) / 1e6f - ZoneChangeState.TitleHoldMs
      Math.min(in, Math.max(0f, 1f - since / ZoneChangeState.TitleFadeMs))
    }
  }

  /** Over: placed, the frame light again and the name gone. */
  def done(nowNs: Long): Boolean = placedNs != 0L && titleAlpha(nowNs) <= 0f && darkness(nowNs) <= 0f
}

object ZoneChangeState {
  val FadeOutMs = 160f
  val FadeInMs = 450f
  val TitleHoldMs = 500f
  val TitleFadeMs = 450f
}

/**
 * Crossing from one zone of the MMO's world into the next (design/mmo.md, *Crossing*; MatchConnection
 * has the connections). The zone we leave says so (GAME_EVENT CROSSING GOING, the cut) and we are in
 * neither zone until the next one's join echo places us:
 *
 * - **What is forgotten** (`zoneChanging`): the players, projectiles, items and traps on the ground,
 *   fences and sight, the other players' tallies: all the last zone's. **What is kept**: our character,
 *   health, inventory, effects, cooldowns, R's minute, our own tally, the kill feed and our run of
 *   kills, and the chat; each then set by what the next zone's server says (its join echo our health and
 *   where we stand, our state the effects, the inventory it sends in place of ours). The match's window
 *   stays up and the frame fades through the zone's name (`zoneChange`, the renderer's).
 * - **Input is held** until the join echo (`inNeitherZone`): no step, shot, cast, item or R, and nothing
 *   about the zone sent anywhere (MatchConnection.betweenZones).
 * - **Refused** (IN_A_FIGHT, FULL, NO_ROOM), we stay where we are and are told why (`crossingNotice`, the
 *   HUD's), and the pad is a wall to us a while: a way said shut for `ShutForMs`, and our own pads for as
 *   long as we know we are in a fight (`lastFoughtAt`, by our own reckoning: Crossing.FightMs). The server
 *   decides; this only keeps a client from walking into a refusal it can see coming.
 * - **The next zone's map is loaded ahead**, on a thread of its own, once we are within
 *   Crossing.LoadAheadCells of one of our zone's gates (`lookAhead`), and taken as its WORLD_INFO comes
 *   (`preloadedWorld`), so crossing waits for nothing of the map's.
 * - **Nothing comes**: a crossing not over within MatchConnection.CrossingTimeoutMs goes in again at the
 *   hub (`lostOnTheWay`).
 */
trait ZoneChange { this: GameClient =>
  /** The crossing under way, or the last one while its fade is still drawn; null before any (or a new
    * match, or the world gone into afresh). */
  @volatile var zoneChange: ZoneChangeState = _

  /** What the HUD says of the last refused crossing: its word (CrossingWord), the zone, and when
    * (System.currentTimeMillis). Null when there has been none. */
  @volatile var crossingNotice: ZoneChange.Notice = _

  /** Told as each crossing ends, placed in the next zone: the zone, and how long we were in neither
    * (from its cut to its join echo, ms). For the load driver and a test. */
  @volatile var crossedListener: (String, Double) => Unit = _

  /** Told as each crossing begins (the cut heard), before anything is forgotten: the zone it goes to. For
    * the load driver, to note what we carry. */
  @volatile var crossingListener: String => Unit = _

  /** When we last took or dealt damage, as far as we know (System.currentTimeMillis; 0: never). */
  @volatile private[client] var lastFoughtAt = 0L

  /** How long a crossing may take before we go in again at the hub (MatchConnection.CrossingTimeoutMs,
    * unless a test says). */
  @volatile private[client] var crossingTimeoutMs: Long = MatchConnection.CrossingTimeoutMs

  // A way the server said is shut (FULL, NO_ROOM), by zone: until when, and why
  private val shutWays = new ConcurrentHashMap[String, (java.lang.Long, java.lang.Byte)]()
  // The zones' maps loading, or loaded, ahead of a crossing, by file
  private val loadingAhead = new ConcurrentHashMap[String, CompletableFuture[WorldData]]()
  // What loads a zone's map ahead: WorldLoader, unless a test says; the app's also makes the map ready
  // to draw there, on the loader's thread (render/TerrainTables.loadMap, which ClientMain sets)
  @volatile var zoneMapLoader: String => WorldData = file => WorldLoader.load("worlds/" + file)

  /** Between the zone we left and the next: input held until the next zone has placed us. */
  def inNeitherZone: Boolean = { val z = zoneChange; z != null && z.placedNs == 0L }

  /** We took or dealt damage now: a gate won't let us through a while (Crossing.FightMs). */
  private[game] def fought(): Unit = if (isMmoMode) lastFoughtAt = System.currentTimeMillis()

  /** GAME_EVENT CROSSING: the cut, a refusal, or a crossing sent to the hub instead. */
  private[game] def handleCrossing(packet: GameEventPacket): Unit = {
    // (Its number for the zone, a building's inside among them: WorldRegistry.mmoZoneIndex. A byte read as
    // one, since the insides come after the nine: 36 of them, never past 127)
    val zone = WorldRegistry.mmoZoneAt(packet.getTeamId.toInt)
    val now = System.currentTimeMillis()
    packet.getRank match {
      case CrossingWord.GOING => zoneChanging(zone)
      // Out of a tavern to a bout of its pit, and back to it from one (Pits)
      case CrossingWord.TO_THE_ARENA => arenaTripBegins(zone)
      case CrossingWord.FROM_THE_ARENA => arenaTripReturning(zone)
      case CrossingWord.TO_THE_HUB =>
        val z = zoneChange
        if (z != null && z.placedNs == 0L) {
          crossingNotice = new ZoneChange.Notice(CrossingWord.TO_THE_HUB, z.zone, now)
          z.zone = zone
        }
      case word if CrossingWord.isRefusal(word) =>
        crossingNotice = new ZoneChange.Notice(word, zone, now)
        if (word == CrossingWord.IN_A_FIGHT) lastFoughtAt = Math.max(lastFoughtAt, now - Crossing.FightMs + ZoneChange.FightRetryMs)
        else shutWays.put(zone, (java.lang.Long.valueOf(now + ZoneChange.ShutForMs), java.lang.Byte.valueOf(word)))
      case _ =>
    }
  }

  /**
   * The zone we are in says we have gone through one of its gates into `zone`: everything of it is
   * forgotten, ours kept (`zoneChanging`'s list above), input held, and the frame fades through the
   * next zone's name until its join echo places us there (`arrivedThroughGate`).
   */
  private[game] def zoneChanging(zone: String, title: String = null, timeoutMs: Long = -1L): Unit = {
    val heard = crossingListener
    if (heard != null) heard(zone)
    val state = new ZoneChangeState(zone, System.nanoTime(), title)
    zoneChange = state
    // The tavern's pit is the tavern's: the next zone says its own, if it has one
    forgetArena()
    crossingNotice = null
    forgetPlayers()
    forgetSight()
    forgetProjectiles()
    forgetItemsOnTheGround()
    forgetTraps()
    forgetChest()
    forgetAnimations()
    forgetOthersTallies()
    // A town of the zone left wants us no longer: its server lets us go, and the next knows nothing of it
    forgetWanted()
    // Whether the zone left's traveller is out is its own: the next says its own as we arrive
    forgetTravellersOut()
    // ...and the id our hireling went by: the next zone says theirs there (the hire is kept)
    forgetHirelingHere()
    // ...and the pets of everyone in it: the next zone says everyone's (ours are kept, and said again)
    forgetOthersPets()
    // Nowhere until the next zone's join echo says where; the next zone counts its own server moves
    placed = false
    serverMovesSeen = 0
    knockbacksSeen = 0
    stopMoving()
    cancelAims()
    cancelCharging()
    // Never left in neither zone: nothing within the time, and we go in again at the hub (a trip to a bout keeps a
    // watch of its own, a longer one: Pits)
    val waitMs = if (timeoutMs >= 0L) timeoutMs else crossingTimeoutMs
    if (waitMs > 0L) ZoneChange.watchdog.schedule(new Runnable {
      def run(): Unit = if ((zoneChange eq state) && state.placedNs == 0L && isMmoMode) lostOnTheWay()
    }, waitMs, TimeUnit.MILLISECONDS)
  }

  /** The next zone's join echo: we are there. What we carried was sent us before it (our health with
    * it, our state after), but the inventory, which it sends after it: ours goes, theirs in its place. */
  private[game] def arrivedThroughGate(): Unit = {
    val state = zoneChange
    if (state == null || state.placedNs != 0L) return
    loseInventoryForTheNextZone()
    state.placedNs = System.nanoTime()
    val listener = crossedListener
    if (listener != null) listener(state.zone, (state.placedNs - state.startedNs) / 1e6)
    lookAhead()
  }

  /** No crossing: a new match, the world gone into afresh, the lobby browser. */
  private[game] def forgetZoneChange(): Unit = {
    zoneChange = null
    crossingNotice = null
    lastFoughtAt = 0L
    shutWays.clear()
  }

  /**
   * Would a step of ours from (fromX, fromY) to (toX, toY) cross a gate we know won't let us through
   * now: in a fight, or into a zone the server said is shut? Then the pad is a wall to us, and the HUD
   * says why. Nothing else of a gate is any wall.
   */
  private[game] def padShut(world: WorldData, fromX: Int, fromY: Int, toX: Int, toY: Int): Boolean = {
    if (world.gates.isEmpty) return false
    val gate = Crossing.onto(world, fromX, fromY, toX, toY)
    if (gate == null) return false
    val now = System.currentTimeMillis()
    val shut = shutWays.get(gate.to)
    val why: Byte =
      if (Crossing.inAFight(lastFoughtAt, now)) CrossingWord.IN_A_FIGHT
      else if (shut != null && now < shut._1.longValue) shut._2.byteValue
      else 0
    if (why != 0) {
      val last = crossingNotice
      if (last == null || last.word != why || now - last.atMs > ZoneChange.NoticeMs / 2) crossingNotice = new ZoneChange.Notice(why, gate.to, now)
      true
    } else false
  }

  /** Within Crossing.LoadAheadCells of one of this zone's gates: the zone across loaded ahead, on a
    * thread of its own, once; the maps of zones no gate near us leads to let go. */
  private[game] def lookAhead(): Unit = {
    val world = currentWorld.get()
    if (world == null || world.gates.isEmpty || !isMmoMode) return
    val at = localPosition.get()
    val it = world.gates.iterator
    while (it.hasNext) {
      val g = it.next()
      if (Crossing.cellsFrom(g, at.getX, at.getY) <= Crossing.LoadAheadCells) {
        val file = WorldRegistry.mmoZoneFile(g.to)
        if (!loadingAhead.containsKey(file)) {
          val loader = zoneMapLoader
          loadingAhead.put(file, CompletableFuture.supplyAsync(() => loader(file), ZoneChange.loaders))
        }
      }
    }
    // A zone's map kept is a few megabytes: only those of the gates of the zone we are in
    if (loadingAhead.size > world.gates.size + 1) {
      val wanted = world.gates.map(g => WorldRegistry.mmoZoneFile(g.to)).toSet
      loadingAhead.keySet().removeIf(f => !wanted.contains(f))
    }
  }

  /** The map `file` names, if it was loaded ahead (waited for, if it is still loading): null otherwise.
    * Taken once: a map loaded ahead is the zone's own from then on. */
  def preloadedWorld(file: String): WorldData = {
    val f = loadingAhead.remove(file)
    if (f == null) null
    else try f.get(30, TimeUnit.SECONDS) catch { case _: Exception => null }
  }

  /** Is the map `file` loading, or loaded, ahead? */
  def loadingAheadOf(file: String): Boolean = loadingAhead.containsKey(file)
}

object ZoneChange {
  /** What the HUD says of a refused crossing (or one sent to the hub instead): its word, the zone, when. */
  final class Notice(val word: Byte, val zone: String, val atMs: Long) {
    def text: String = {
      val title = WorldRegistry.mmoZoneTitle(zone)
      word match {
        case CrossingWord.IN_A_FIGHT => Messages.t("No way through a gate in a fight")
        case CrossingWord.FULL => Messages.t("{0} is full", title)
        case CrossingWord.NO_ROOM => Messages.t("No server has room to open {0}", title)
        case CrossingWord.TO_THE_HUB => Messages.t("{0} could not be opened: on to the Citadel", title)
        case _ => ""
      }
    }
  }

  /** How long the HUD says why a crossing was refused. */
  val NoticeMs = 2500L
  /** How long a way said shut is a wall to us before we try it again. */
  val ShutForMs = 3000L
  /** Told we are in a fight we didn't know of, how long before we try the gate again. */
  val FightRetryMs = 1000L

  // The zones' maps loaded ahead, one at a time, off every thread that draws or hears the game
  private[game] val loaders = Executors.newSingleThreadExecutor { r =>
    val t = new Thread(r, "ZoneMapAhead")
    t.setDaemon(true)
    t
  }

  // Each crossing given up on if nothing has come of it in time
  private[game] val watchdog = Executors.newSingleThreadScheduledExecutor { r =>
    val t = new Thread(r, "CrossingWatch")
    t.setDaemon(true)
    t
  }
}
