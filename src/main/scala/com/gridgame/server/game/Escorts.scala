package com.gridgame.server.game

import com.gridgame.common.{GameClock, WorldRegistry}
import com.gridgame.common.model._
import com.gridgame.common.protocol._

import java.util.UUID
import java.util.concurrent.ConcurrentHashMap
import java.util.concurrent.atomic.AtomicLong

/** One traveller walking with someone (Escorts): the player they are in the match, whose they are, their
  * quest, and what they are doing. The flags marked volatile are anyone's; the rest is the mobs' clock's
  * own (Escorts.tickEscorts). */
private[server] final class EscortState(val owner: UUID, val quest: QuestDef, val player: Player, val kind: CharacterDef,
                                        /** The town they are taken to, if this world is the zone it is in; else null. */
                                        val home: Region) {
  /** What they strike with (their look's primary), how far off that lands, and how near they come. */
  val blow: ProjectileDef = ProjectileDef.get(kind.primaryProjectileType)
  val reach: Float = Townsfolk.reachOf(blow)
  val standOff: Float = Townsfolk.standOffCells(kind)

  /** Out of the world: nothing more is done about them. */
  @volatile var gone = false
  /** Fallen with their player, who died: dead until they are back, the two together. */
  @volatile var down = false
  /** When they fell of their own (0: they haven't), and when they came home (0: not yet). */
  @volatile var fellAt = 0L
  @volatile var homeAt = 0L
  /** The last mob in a fight with them or their player (striking either, or struck by either), and when:
    * told of by whatever thread the blow landed on (Escorts.escortSawBlow). */
  @volatile var foe: Player = _
  @volatile var foeAt = 0L

  /** The mob they are after, and where it stood at the last look (to aim where it is going). */
  var target: Player = _
  var targetSeenX = 0
  var targetSeenY = 0
  /** When their last step fell due (Movement.nextStepFrom), and when they last struck. */
  var lastStep = 0L
  var struckAt = 0L
  /** How many of their intervals the step they just took takes (Movement.intervalsFor: two across the
    * screen). */
  var stepIntervals = 1
  /** Since when they have been further from their player than they follow from without coming nearer,
    * and the nearest they came meanwhile. */
  var behindSince = 0L
  var behindBest: Float = Float.MaxValue

  // The way they are following round whatever is between them and where they are going: the cells from
  // their next step on, each y * 65536 + x, what they were found for, and the cell the next follows from
  val route = new Array[Int](Escorts.RouteCells)
  var routeLength = 0
  var routeNext = 0
  var routeGoalX = 0
  var routeGoalY = 0
  var routeFromX: Int = Escorts.Nowhere
  var routeFromY = 0
  /** When a way was last looked for, and when none was found: none is looked for again for a moment. */
  var searchedAt = 0L
  var noWayAt = 0L

  def clearRoute(): Unit = { routeLength = 0; routeNext = 0; routeFromX = Escorts.Nowhere }

  /** Walking with their player still: not gone, home, fallen or down. */
  def walking: Boolean = !gone && homeAt == 0L && fellAt == 0L && !down
}

/**
 * The travellers of a world that doesn't end walking with whoever took them home (the MMO's escorts:
 * design/mmo.md, *Escorts*; common/model `Escort`). Each is a player of the match nobody plays, as a mob
 * is: a `Player` in the registry with a traveller's id (`Escort.is`, which is a mob's too, so nothing
 * scores, counts, journals or seats them), wearing the look of the traveller they are, so they are told
 * to whoever is in sight of them, drawn, struck and killed as a player is. What is theirs is here:
 *
 *  - **One player in the whole world has each at a time** (`escortHolderOf`): whoever has them here, or
 *    as the central server last said (ZoneRules.travellerOutWith: it keeps who has whom across every zone
 *    and copy of one, each zone telling it as a take begins and an escort ends, `escortTaken`,
 *    `escortOver`; a player leaving the world lets theirs go there). Taking one someone has is refused
 *    (Quests: TAKEN), and a take that lost a race with one in another copy of this zone is called off
 *    (`escortCalledOff`). While anyone has them their spot stands empty: everyone in the zone they wait in
 *    is told whether they are out (QUEST AWAY: `tellTravellersOut`, at every look round as it changes,
 *    and to an arrival).
 *  - **Picked up beside their giver's spot** (`escortBegins`, from Quests: the escort taken), and in a zone
 *    their player comes into carrying them (Carried.escort), beside where their player arrives
 *    (`escortArrives`), safe as long as their player is.
 *  - **They follow their player**, to within Escort.FollowCells, at Escort.Pace times their walk (or a
 *    player's, the quicker), round whatever is between (TownWays, a box of the ground round them);
 *    further than Escort.CatchUpCells from them, or no nearer in Escort.StuckMs, they are put down beside
 *    them (`catchUp`): whoever blinked across water hasn't lost them.
 *  - **They set upon whatever mob is in a fight with them or their player** (after either, striking
 *    either, or struck by either within Escort.EngagedMs: `escortSawBlow` is told of every blow that
 *    lands), within Escort.GuardCells of their player, the nearest, striking with their look's primary
 *    every Escort.AttackEveryMs once near enough with nothing solid between, aimed where it is going.
 *    Their last blow is their player's kill, toward their quests (Quests.questKill).
 *  - **Anyone but their own player may strike them down** (GameInstance.isTeammate, asked as whose blow
 *    on whom): a mob's blow lands on them and so does any other player's, for the mischief of it; their
 *    own player's, a town's people's and another traveller's don't; and nothing of theirs lands on anyone
 *    but a mob. Struck in a town, they are a player whose peace was broken (Towns.blowLanded). The mobs
 *    set upon them as upon a player (Mobs.think).
 *  - **Killed, the escort has failed** (`escortFell`, from Lives.recordKill): no longer their player's
 *    (Quests: `QuestLog.fail`), they lie where they fell Escort.FallenMs and are gone, and they are back
 *    where they waited at once, for whoever reaches them first, their player too, to take afresh.
 *    **Their player dying, they fall with them** (`escortFallsWith`, nothing of the escort lost) and are
 *    back beside them as they are (`escortBackWith`, from Lives.respawn).
 *  - **Brought into the town of the zone they are taken to, they are home** (`escortHome`): the quest is
 *    done and pays (Quests), and they stand there Escort.HomeMs and are gone.
 *  - **They go wherever their player goes**: out of this world with them (`dismissEscortOf`, from every
 *    way out of it: leaving, a gate, a door, a zone moved), their health carried (`escortCarried`).
 *
 * All of it runs on the mobs' clock (Mobs.tickMobs calls `tickEscorts`): a step as it falls due, and a
 * look round every Mobs.ThinkMs. The two tables of who walks with whom are anyone's to read and write: a
 * request is a connection's thread, a death the projectile tick's or the player tick's, a respawn its
 * own, an arrival the zone server's.
 */
trait Escorts { this: GameInstance =>
  // Each traveller walking with someone, by their player's id and by their own
  private val escortsByOwner = new ConcurrentHashMap[UUID, EscortState]()
  private val escortsById = new ConcurrentHashMap[UUID, EscortState]()
  // How many the world has had: the next one's number (Escort.id)
  private val escortsMade = new AtomicLong()
  // The search every traveller finds their way by, moved round whoever is searching: the clock's own
  private lazy val escortWays = new TownWays(0, 0, 2 * Escorts.SearchReach + 1, 2 * Escorts.SearchReach + 1)
  // How many cells their ways looked at since the last look round, and in this step: no more than
  // Escorts.LookBudget and StepBudget, so a crowd of them finding their ways is spread over the steps
  private var escortSearched = 0
  private var escortSearchedThisStep = 0
  // Scratch for a look round: the mob each traveller should be after, as it is found
  private var foundFoe: Player = _
  private var foundFoeSq = 0f
  // Who the world's players were last told has each of its travellers (`escortsWaitingHere`), by quest:
  // the clock's own (`tellTravellersOut`)
  private val travellersToldOut = new Array[UUID](QuestDef.Count)

  /** Taken under it: who has a traveller, and the taking (Quests), so two players asking at once can't
    * both have them. */
  private[game] val escortTakeLock = new Object

  /** The escorts whose givers wait in this zone: those its map stands (each zone's town has one). */
  private[game] lazy val escortsWaitingHere: Array[QuestDef] = {
    val w = world
    if (w == null) Array.empty
    else QuestDef.all.filter(q => q.isEscort && w.npc(q.giver.key) != null).toArray
  }

  /** Has anyone in this world ever had a traveller walking with them? (GameInstance.isTeammate asks it of
    * every blow in a world without mobs or towns: once true, it is asked of them.) */
  @volatile private[game] var escortsEver = false

  /** How many of the match's registry are travellers walking with someone. */
  private[game] def escortCount: Int = escortsById.size

  /** The traveller walking with `owner`, as the match has them, or null. */
  private[server] def escortOf(owner: UUID): Player = {
    val e = escortsByOwner.get(owner)
    if (e == null || e.gone) null else e.player
  }

  /** The state of the traveller walking with `owner`, or null (the tests'). */
  private[server] def escortStateOf(owner: UUID): EscortState = escortsByOwner.get(owner)

  /** Whose traveller the player `id` is (their player's id), or null for anyone who is none. */
  private[game] def escortOwnerOf(id: UUID): UUID = {
    if (!Escort.is(id)) return null
    val e = escortsById.get(id)
    if (e == null) null else e.owner
  }

  /** Who has the traveller of the escort `q` walking with them, as this world knows it: someone here, or
    * someone anywhere in the world as the central server last said (ZoneRules.travellerOutWith); null
    * for nobody: they wait where they wait, for anyone to take. One fallen, or home, is nobody's. */
  private[game] def escortHolderOf(q: QuestDef): UUID = {
    val it = escortsByOwner.values().iterator()
    while (it.hasNext) {
      val e = it.next()
      if ((e.quest eq q) && !e.gone && e.fellAt == 0L && e.homeAt == 0L) return e.owner
    }
    val z = zone
    if (z == null) null else z.travellerOutWith(q.giver.key)
  }

  /** `owner` here has taken the traveller of `q` (Quests): the central server told, which keeps one
    * player in the world with each. */
  private[game] def escortTaken(q: QuestDef, owner: UUID): Unit = {
    val z = zone
    if (z != null) z.escortTaken(q.giver.key, owner)
  }

  /** `owner`'s escort `q` is over here (failed, brought home, given up, called off): the central server
    * told, and the traveller free for whoever comes next. (A player leaving the world, or crossing out of
    * this zone with them, says nothing: the server knows one, and the next zone has them.) */
  private[game] def escortOver(q: QuestDef, owner: UUID): Unit = {
    val z = zone
    if (z != null) z.escortEnded(q.giver.key, owner)
  }

  /** The central server says `owner`'s take of the traveller `npc` lost a race with someone in another
    * zone (a copy of this one, on another server, took them a moment before): the escort called off, the
    * traveller gone, and `owner` told someone else has them (Quests.escortTakenFirst). */
  private[server] def escortCalledOff(owner: UUID, npc: String): Unit = {
    val e = escortsByOwner.get(owner)
    if (e == null || e.gone || e.quest.giver.key != npc) return
    dismiss(e, "someone else in the world took them first")
    val p = registry.get(owner)
    if (p != null) escortTakenFirst(p, e.quest)
    escortOver(e.quest, owner)
  }

  /** Everyone here told of each traveller waiting in this zone who is out with someone now and wasn't at
    * the last telling, or back and wasn't (QUEST AWAY): at every look round, on the mobs' clock. */
  private def tellTravellersOut(): Unit = {
    val qs = escortsWaitingHere
    var i = 0
    while (i < qs.length) {
      val q = qs(i)
      val holder = escortHolderOf(q)
      val told = travellersToldOut(q.id)
      if (holder != told && (holder == null || !holder.equals(told))) {
        travellersToldOut(q.id) = holder
        broadcastToInstance(QuestPacket.away(outbox.nextSeq(), q.id, holder))
        journal.note(s"${q.giver.name} ${if (holder != null) s"out with ${holder.toString.take(8)}" else "back where they wait"}")
      }
      i += 1
    }
  }

  /** The id the traveller of the escort `q` walking with `owner` goes by here, or null. */
  private[game] def escortIdFor(owner: UUID, q: QuestDef): UUID = {
    val e = escortsByOwner.get(owner)
    if (e == null || e.gone || (e.quest ne q) || e.fellAt != 0L) null else e.player.getId
  }

  // ── Coming and going ───────────────────────────────────────────────────

  /**
   * The traveller of the escort `q` walks with `owner` from now on, standing on the open cell nearest
   * (x, y) (their giver's spot, or where `owner` arrived) that is on no gate's pad: whole, or with
   * `health` if more than none; safe until `safeUntil` (an arrival's two seconds, as their player's). Told
   * to whoever is in sight. Any traveller who walked with `owner` before is gone. Returns them, or null
   * if there is nowhere near to stand them.
   */
  private[game] def escortBegins(owner: Player, q: QuestDef, x: Int, y: Int, health: Int = 0, safeUntil: Long = 0L): Player = {
    if (world == null || q == null || !q.isEscort) return null
    val spot = escortSpotNear(x, y, avoid = owner.getPosition)
    if (spot == null) return null
    val who = q.giver
    val kind = CharacterDef.get(who.look)
    val id = Escort.id(escortsMade.getAndIncrement(), who)
    val most = Escort.healthOf(kind)
    val p = new Player(id, who.name, spot, Player.generateColorFromUUID(id), most, most)
    p.setCharacterId(kind.id.id)
    if (health > 0) p.setHealth(Math.min(health, p.getMaxHealth))
    if (safeUntil > 0L) p.setSafeUntil(safeUntil)
    val title = WorldRegistry.mmoZoneTitle(q.to)
    val home = world.regions.find(_.name == title).orNull
    val e = new EscortState(owner.getId, q, p, kind, home)
    e.lastStep = GameClock.now()
    escortsEver = true
    val before = escortsByOwner.put(owner.getId, e)
    if (before != null) dismiss(before, "made way for another")
    escortsById.put(id, e)
    registry.add(p)
    broadcastToInstance(new PlayerJoinPacket(outbox.nextSeq(), id, spot, p.getColorRGB, p.getName, p.getHealth,
      p.getCharacterId, p.getTeamId))
    journal.note(owner, s"walks with ${who.name}, taking them home to ${WorldRegistry.mmoZoneTitle(q.to)}, from (${spot.getX},${spot.getY})")
    p
  }

  /**
   * `owner` has arrived carrying `carried` (through a gate or a door, or moved with their zone): the
   * traveller of an escort of theirs walking with them comes too, beside where they stand, with the health
   * they carried (whole, if they carried none), safe as long as they are. Before anyone sees either.
   */
  private[game] def escortArrives(owner: Player, carried: Carried): Unit = {
    if (carried == null) return
    val walking = carried.quests.find { e =>
      val q = QuestDef.get(e.quest)
      q != null && q.isEscort && e.state == QuestState.Active && e.progress == Escort.With
    }
    if (walking.isEmpty) return
    val at = owner.getPosition
    escortBegins(owner, QuestDef.get(walking.get.quest), at.getX, at.getY, carried.escort, owner.getSafeUntil)
  }

  /** The health of the traveller walking with `owner`, to carry through a gate (0: nobody walks with
    * them, or nobody alive). */
  private[server] def escortCarried(owner: UUID): Int = {
    val e = escortsByOwner.get(owner)
    if (e == null || !e.walking || e.player.isDead) 0 else e.player.getHealth
  }

  /** `owner` is out of this world (they left it, went through a gate or a door, or were moved with their
    * zone): whoever walked with them goes with them, out of it as a leaver is. */
  private[game] def dismissEscortOf(owner: UUID, why: String = "their player left"): Unit = {
    val e = escortsByOwner.get(owner)
    if (e != null) dismiss(e, why)
  }

  /** Out of the world: out of the registry, and whoever saw them told they have gone. Once. Under their
    * own lock, as a step of theirs is told (`tryEscortStep`): a step taken on the mobs' clock as their player
    * leaves on another thread is told before their going or not at all, never after it, where it would
    * bring them back on whoever's screen it reached. */
  private def dismiss(e: EscortState, why: String): Unit = {
    val p = e.player
    val first = p.synchronized {
      if (e.gone) false
      else {
        e.gone = true
        escortsByOwner.remove(e.owner, e)
        escortsById.remove(p.getId, e)
        registry.remove(p.getId)
        broadcastToInstance(new PlayerLeavePacket(outbox.nextSeq(), p.getId))
        true
      }
    }
    if (!first) return
    val owner = registry.get(e.owner)
    if (owner != null) journal.note(owner, s"${e.quest.giver.name} is gone: $why")
  }

  /** Everyone's, as the world stops. */
  private[game] def forgetEscorts(): Unit = {
    escortsByOwner.clear()
    escortsById.clear()
  }

  /** The open cell nearest (x, y), within Escorts.SpotCells, that a traveller may stand on: none of a
    * gate's pads, and not `avoid`'s (their player's) unless there is nowhere else. Null for none at all. */
  private def escortSpotNear(x: Int, y: Int, avoid: Position): Position = {
    def free(cx: Int, cy: Int): Boolean = world.isWalkable(cx, cy) && world.gateAt(cx, cy) == null
    def notAvoided(cx: Int, cy: Int): Boolean = avoid == null || cx != avoid.getX || cy != avoid.getY
    if (free(x, y) && notAvoided(x, y)) return new Position(x, y)
    var r = 1
    while (r <= Escorts.SpotCells) {
      var best: Position = null
      var bestSq = Int.MaxValue
      var dy = -r
      while (dy <= r) {
        var dx = -r
        while (dx <= r) {
          if (Math.max(Math.abs(dx), Math.abs(dy)) == r) {
            val cx = x + dx
            val cy = y + dy
            val sq = dx * dx + dy * dy
            if (sq < bestSq && free(cx, cy) && notAvoided(cx, cy)) { best = new Position(cx, cy); bestSq = sq }
          }
          dx += 1
        }
        dy += 1
      }
      if (best != null) return best
      r += 1
    }
    if (free(x, y)) new Position(x, y) else null
  }

  // ── Falling, and coming back ───────────────────────────────────────────

  /**
   * A traveller has been killed (Lives.recordKill: a mob's blow, another player's, a burn's bite, a
   * poison's): the escort has failed. Everyone who saw is told they died, and where, by the KILL a mob's
   * death is told by; their player's escort is no longer theirs (Quests.escortFailed), the central server
   * told (`escortOver`), and they lie where they fell a moment before they are gone, back where they waited
   * for whoever reaches them first. Nothing is scored, and nothing drops.
   */
  private[game] def escortFell(killerId: UUID, victim: Player): Unit = {
    if (victim == null) return
    val e = escortsById.get(victim.getId)
    if (e == null || e.gone || e.down || e.fellAt != 0L || e.homeAt != 0L) return
    e.fellAt = GameClock.now()
    val fell = victim.getPosition
    if (killerId != null) broadcastToInstance(new GameEventPacket(
      outbox.nextSeq(),
      killerId,
      GameEvent.KILL,
      gameId,
      getRemainingSeconds,
      killTracker.getKills(killerId).toShort,
      killTracker.getDeaths(killerId).toShort,
      victim.getId,
      (victim.getCharacterId + 1).toByte,
      fell.getX.toShort,
      fell.getY.toShort
    ))
    val owner = registry.get(e.owner)
    if (owner != null) {
      // Struck down by a player (anyone but their own may: GameInstance.isTeammate), said who
      val killer = if (killerId != null && !Mob.is(killerId)) registry.get(killerId) else null
      val by = if (killer != null) s", struck down by ${killer.getName} (${killer.getId.toString.substring(0, 8)})" else ""
      journal.note(owner, s"${e.quest.giver.name} fell at (${fell.getX},${fell.getY})$by: the escort failed, and they went back to where they waited")
      escortFailed(owner, e.quest)
    }
    escortOver(e.quest, e.owner)
  }

  /** `owner` has died: whoever walks with them falls with them (dead, and nothing of their quest lost), to
    * come back beside them as they come back. */
  private[game] def escortFallsWith(owner: UUID): Unit = {
    val e = escortsByOwner.get(owner)
    if (e == null || !e.walking) return
    e.down = true
    val p = e.player
    p.synchronized {
      if (!e.gone && !p.isDead) {
        p.setHealth(0)
        broadcastToInstance(stateUpdate(p))
      }
    }
  }

  /** `owner` is back (Lives.respawn): whoever fell with them is back beside them, whole. */
  private[game] def escortBackWith(owner: Player): Unit = {
    val e = escortsByOwner.get(owner.getId)
    if (e == null || e.gone || !e.down) return
    respawn(e.player.getId)
    e.down = false
  }

  /** Where the traveller `id`, fallen with their player, comes back (Lives.respawn): beside their player.
    * Null for anyone who is no traveller of this world. */
  private[server] def escortHomeFor(id: UUID): Position = {
    if (!Escort.is(id)) return null
    val e = escortsById.get(id)
    if (e == null) return null
    val owner = registry.get(e.owner)
    val at = if (owner != null) owner.getPosition else e.player.getPosition
    val spot = escortSpotNear(at.getX, at.getY, avoid = at)
    if (spot != null) spot else at
  }

  /** Has the traveller walking with `owner` taken or dealt damage so lately that a gate won't let their
    * player through (Crossing.FightMs)? A fight of theirs is their player's. */
  private[game] def escortInAFight(owner: UUID, now: Long): Boolean = {
    val e = escortsByOwner.get(owner)
    e != null && e.walking && !e.player.isDead && Crossing.inAFight(e.player.getLastFoughtAt, now)
  }

  /**
   * A blow of `by`'s has landed on `victim` (ClientRegistry.struck, as Towns.blowLanded is told: any
   * thread). A mob striking a traveller, or a player a traveller walks with, is in a fight with that
   * traveller; and so is a mob struck by either.
   */
  private[game] def escortSawBlow(by: UUID, victim: Player, damage: Int): Unit = {
    if (escortsByOwner.isEmpty || by == null || victim == null) return
    val struck = victim.getId
    if (isWorldMob(by)) {
      val e = if (Escort.is(struck)) escortsById.get(struck) else escortsByOwner.get(struck)
      if (e != null) {
        val mob = registry.get(by)
        if (mob != null) { e.foe = mob; e.foeAt = GameClock.now() }
      }
    } else if (isWorldMob(struck)) {
      val e = if (Escort.is(by)) escortsById.get(by) else escortsByOwner.get(by)
      if (e != null) { e.foe = victim; e.foeAt = GameClock.now() }
    }
  }

  /** Is `id` one of the world's mobs (no town's people, nobody's traveller)? Allocates nothing. */
  private def isWorldMob(id: UUID): Boolean = Mob.is(id) && !Townsfolk.is(id) && !Escort.is(id)

  // ── The clock ──────────────────────────────────────────────────────────

  /** One pass on the mobs' clock (Mobs.tickMobs): a look round if one is due, then every step that has
    * fallen due. */
  private[game] def tickEscorts(now: Long, look: Boolean): Unit = {
    if (look) tellTravellersOut()
    if (escortsByOwner.isEmpty) return
    if (look) escortSearched = 0
    escortSearchedThisStep = 0
    val it = escortsByOwner.values().iterator()
    while (it.hasNext) {
      val e = it.next()
      if (!e.gone && look) thinkOfEscort(e, now)
      if (!e.gone) takeEscortSteps(e, now)
    }
  }

  private def thinkOfEscort(e: EscortState, now: Long): Unit = {
    val p = e.player
    val owner = registry.get(e.owner)
    if (owner == null) { dismiss(e, "their player is gone"); return }
    if (e.homeAt != 0L) { if (now - e.homeAt >= Escort.HomeMs) dismiss(e, "they are home"); return }
    if (e.fellAt != 0L) { if (now - e.fellAt >= Escort.FallenMs) dismiss(e, "they fell, and went back"); return }
    if (e.down || p.isDead || owner.isDead || owner.isCrossing) {
      e.target = null
      e.clearRoute()
      e.behindSince = 0L
      return
    }
    val pos = p.getPosition
    // Home: brought into the town of the zone they belong to
    if (e.home != null && e.home.contains(pos.getX, pos.getY)) { escortHome(e, owner, now); return }

    val at = owner.getPosition
    val dx = (at.getX - pos.getX).toFloat
    val dy = (at.getY - pos.getY).toFloat
    val far = Math.sqrt(dx * dx + dy * dy).toFloat
    if (far > Escort.CatchUpCells) { catchUp(e, owner); return }

    // Who they are after: the nearest mob in a fight with them or their player, within their reach of them
    val had = e.target
    if (had != null && !stillFoe(e, had, owner, now)) e.target = null
    foundFoe = null
    foundFoeSq = Float.MaxValue
    val gx = at.getX
    val gy = at.getY
    forEachMobAfter(owner, p, gx, gy, Escort.GuardCells, considerFoe(e, _))
    val f = e.foe
    if (f != null && now - e.foeAt < Escort.EngagedMs && foeWithin(f, gx, gy)) considerFoe(e, f)
    val near = foundFoe
    foundFoe = null
    if (near != null && (near ne e.target) &&
        (e.target == null || distSq(pos, near.getPosition) < Mobs.SwitchShare * distSq(pos, e.target.getPosition))) {
      // Their first blow no sooner than a moment after they turn on it
      if (e.target == null) e.struckAt = Math.max(e.struckAt, now - Escort.AttackEveryMs + Mobs.FirstBlowMs)
      e.target = near
      val ta = near.getPosition
      e.targetSeenX = ta.getX
      e.targetSeenY = ta.getY
      e.clearRoute()
    }
    if (e.target != null) {
      e.behindSince = 0L
      strikeFoe(e, now)
      val ta = e.target.getPosition
      e.targetSeenX = ta.getX
      e.targetSeenY = ta.getY
      return
    }
    if (had != null) e.clearRoute()

    // Following: further than they follow from and no nearer in a while, stuck behind something
    if (far > Escort.FollowCells + 1.5f) {
      if (e.behindSince == 0L || far < e.behindBest - 1f) { e.behindSince = now; e.behindBest = far }
      else if (now - e.behindSince >= Escort.StuckMs) catchUp(e, owner)
    } else {
      e.behindSince = 0L
      e.behindBest = Float.MaxValue
    }
  }

  private def considerFoe(e: EscortState, m: Player): Unit = {
    if (m.isDead) return
    val sq = distSq(e.player.getPosition, m.getPosition)
    if (sq < foundFoeSq) { foundFoeSq = sq; foundFoe = m }
  }

  private def foeWithin(m: Player, x: Int, y: Int): Boolean = {
    if (m.isDead || (registry.get(m.getId) ne m)) return false
    val at = m.getPosition
    val dx = at.getX - x
    val dy = at.getY - y
    dx * dx + dy * dy <= Escort.GuardCells * Escort.GuardCells
  }

  /** Is the mob `m` still one for `e` to be after: alive, in the world as it was, within their reach of
    * their player, and in a fight with one of the two (after either, or struck lately)? */
  private def stillFoe(e: EscortState, m: Player, owner: Player, now: Long): Boolean = {
    val at = owner.getPosition
    if (!foeWithin(m, at.getX, at.getY)) return false
    mobAfter(m, owner, e.player) || ((e.foe eq m) && now - e.foeAt < Escort.EngagedMs) || now - e.struckAt < Escort.EngagedMs
  }

  private def distSq(a: Position, b: Position): Float = {
    val dx = (a.getX - b.getX).toFloat
    val dy = (a.getY - b.getY).toFloat
    dx * dx + dy * dy
  }

  /** Put down beside their player: whoever went where they couldn't follow hasn't lost them. */
  private def catchUp(e: EscortState, owner: Player): Unit = {
    val at = owner.getPosition
    val spot = escortSpotNear(at.getX, at.getY, avoid = at)
    e.target = null
    e.clearRoute()
    e.behindSince = 0L
    e.behindBest = Float.MaxValue
    if (spot == null) return
    val p = e.player
    p.synchronized {
      if (!e.gone && !p.isDead) {
        placeByServer(p, spot)
        broadcastToInstance(stateUpdate(p))
      }
    }
  }

  /** Brought into the town of the zone they belong to: home. Their player's escort is done, and pays
    * (Quests.escortDelivered); they stand there a moment, and are gone. */
  private def escortHome(e: EscortState, owner: Player, now: Long): Unit = {
    e.homeAt = now
    e.target = null
    e.clearRoute()
    val at = e.player.getPosition
    journal.note(owner, s"brought ${e.quest.giver.name} home to ${e.home.name}, at (${at.getX},${at.getY})")
    escortDelivered(owner, e.quest, at.getX, at.getY)
    escortOver(e.quest, e.owner)
  }

  /**
   * Their blow at the mob they are after, if it is in reach, nothing solid is between them, their wait
   * since the last is over and nothing holds them. Aimed where it will be when the blow lands, as a town's
   * people aim theirs (Towns.strike). Striking ends an arrival's safety, as a player's act does.
   */
  private def strikeFoe(e: EscortState, now: Long): Unit = {
    val p = e.player
    if (now - e.struckAt < Escort.AttackEveryMs) return
    if (p.isFrozen || p.isStunned || p.isAirborne) return
    val from = p.getPosition
    val to = e.target.getPosition
    val dx = (to.getX - from.getX).toFloat
    val dy = (to.getY - from.getY).toFloat
    val dist = Math.sqrt(dx * dx + dy * dy).toFloat
    if (dist > e.reach || !clearShotFor(from.getX, from.getY, to.getX, to.getY, e.blow)) return
    e.struckAt = now
    var ax = dx
    var ay = dy
    val perTick = e.blow.effectiveSpeed(0)
    if (perTick > 0f && dist > 2f) {
      val looks = (dist / perTick) * com.gridgame.common.Constants.PROJECTILE_SPEED_MS / Mobs.ThinkMs.toFloat
      val lead = Math.min(looks, Towns.LeadLooks)
      ax += (to.getX - e.targetSeenX) * lead
      ay += (to.getY - e.targetSeenY) * lead
    }
    val aim = Math.sqrt(ax * ax + ay * ay).toFloat
    val (ndx, ndy) = if (aim < 0.01f) (1f, 0f) else (ax / aim, ay / aim)
    if (aim >= 0.01f) p.setDirection(Direction.fromMovement(Math.round(ndx), Math.round(ndy)))
    p.endSafety()
    val projectile = projectileManager.spawnProjectile(p.getId, from.getX, from.getY, ndx, ndy, p.getColorRGB, 0,
      e.kind.primaryProjectileType)
    if (projectile != null) broadcastProjectileSpawn(projectile)
  }

  /** Would this blow fly from one cell to the other with nothing in its way that stops a shot? Walked in
    * the half-cell steps a projectile flies in, as the mobs and a town's people judge theirs. */
  private def clearShotFor(fromX: Int, fromY: Int, toX: Int, toY: Int, blow: ProjectileDef): Boolean = {
    if (blow.passesThroughWalls) return true
    val dx = (toX - fromX).toDouble
    val dy = (toY - fromY).toDouble
    val steps = Math.ceil(Math.sqrt(dx * dx + dy * dy) * 2).toInt
    var i = 1
    while (i < steps) {
      val s = i.toDouble / steps
      if (world.stopsProjectile(Math.floor(fromX + dx * s + 0.5).toInt, Math.floor(fromY + dy * s + 0.5).toInt)) return false
      i += 1
    }
    true
  }

  // ── Walking ────────────────────────────────────────────────────────────

  /** How long one waits between two steps: Escort.Pace times as often as their character walks, or a
    * player's walk if that is quicker (Movement: a slow lengthens it as it does a player's). */
  private[server] def escortStepMs(e: EscortState): Long = {
    val p = e.player
    val pace = Movement.stepIntervalMs(Math.max(1f, e.kind.moveSpeed), charging = false, chargeLevel = 0,
      phased = p.isPhased, speedBoost = p.hasSpeedBoost, slowed = p.isSlowed, slowMultiplier = p.getSlowMultiplier)
    Math.max(1L, Math.round(pace / Escort.Pace))
  }

  /** The steps of one's that have fallen due by `now`, counted from when the last fell due, as a mob's
    * are: two at once at the most. Held, dead, fallen, down or home, they take none and save none up. A
    * step straight across the screen takes two intervals, as their player's does (Movement.intervalsFor). */
  private def takeEscortSteps(e: EscortState, now: Long): Unit = {
    val p = e.player
    if (!e.walking || p.isDead || p.isFrozen || p.isRooted || p.isStunned || p.isAirborne) { e.lastStep = now; return }
    val every = escortStepMs(e)
    var due = e.lastStep
    var steps = 0
    while (steps < 2 && now - due >= every) {
      e.stepIntervals = 1
      escortStep(e, now)
      due = Movement.nextStepFrom(due + every * e.stepIntervals, now, Mobs.ThinkMs)
      steps += 1
    }
    e.lastStep = due
  }

  /** One step: at the mob they are after, until as near as they strike from with nothing solid between;
    * or after their player, until within Escort.FollowCells of them. */
  private def escortStep(e: EscortState, now: Long): Unit = {
    val owner = registry.get(e.owner)
    if (owner == null || owner.isDead) return
    val pos = e.player.getPosition
    val x = pos.getX
    val y = pos.getY
    if (e.target != null) {
      val tp = e.target.getPosition
      val dx = (tp.getX - x).toFloat
      val dy = (tp.getY - y).toFloat
      val near = dx * dx + dy * dy <= e.standOff * e.standOff
      if (!(near && clearShotFor(x, y, tp.getX, tp.getY, e.blow))) escortWalkToward(e, tp.getX, tp.getY, now)
    } else {
      val at = owner.getPosition
      val dx = (at.getX - x).toFloat
      val dy = (at.getY - y).toFloat
      if (dx * dx + dy * dy > Escort.FollowCells * Escort.FollowCells) escortWalkToward(e, at.getX, at.getY, now)
    }
  }

  /**
   * A step toward (gx, gy): straight at it while the straight way is open, else along a way round what is
   * in it (TownWays, a box round them), kept until the goal has moved too far from where it led, they are
   * moved off it, or something new stands in it. Returns whether they stepped.
   */
  private def escortWalkToward(e: EscortState, gx: Int, gy: Int, now: Long): Boolean = {
    val pos = e.player.getPosition
    val x = pos.getX
    val y = pos.getY
    if (x == gx && y == gy) return false
    if (straightOpenFor(x, y, gx, gy)) {
      e.clearRoute()
      if (stepStraightFor(e, pos, gx - x, gy - y)) return true
    }
    val drift = Math.max(Escorts.GoalDrift, (Math.abs(gx - x) + Math.abs(gy - y)) / 4)
    val onRoute = e.routeNext < e.routeLength && e.routeFromX == x && e.routeFromY == y &&
      Math.abs(e.routeGoalX - gx) <= drift && Math.abs(e.routeGoalY - gy) <= drift
    if (!onRoute) {
      if (now - e.noWayAt < Escorts.NoWayMs || now - e.searchedAt < Escorts.SearchEveryMs ||
          escortSearched >= Escorts.LookBudget || escortSearchedThisStep >= Escorts.StepBudget) return false
      e.searchedAt = now
      if (!findEscortWay(e, x, y, gx, gy)) { e.noWayAt = now; return false }
    }
    val next = e.route(e.routeNext)
    val nx = next & 0xFFFF
    val ny = next >>> 16
    if (tryEscortStep(e, pos, nx - x, ny - y)) {
      e.routeNext += 1
      e.routeFromX = nx
      e.routeFromY = ny
      true
    } else {
      e.clearRoute()
      false
    }
  }

  /** Is the straight way from (x, y) toward (gx, gy) open, for Mobs.StraightCells of it or as far as the
    * goal: every cell of it one to stand on, no wall's corner cut, no gate's pad on it? */
  private def straightOpenFor(x: Int, y: Int, gx: Int, gy: Int): Boolean = {
    var cx = x
    var cy = y
    var n = 0
    while ((cx != gx || cy != gy) && n < Mobs.StraightCells) {
      val sx = Integer.signum(gx - cx)
      val sy = Integer.signum(gy - cy)
      if (!world.canStep(cx, cy, sx, sy) || world.gateAt(cx + sx, cy + sy) != null) return false
      cx += sx
      cy += sy
      n += 1
    }
    true
  }

  /** Straight at (dx, dy) away: the diagonal, else the longer axis, else the shorter. */
  private def stepStraightFor(e: EscortState, pos: Position, dx: Int, dy: Int): Boolean = {
    val sx = Integer.signum(dx)
    val sy = Integer.signum(dy)
    if (sx != 0 && sy != 0 && tryEscortStep(e, pos, sx, sy)) return true
    if (Math.abs(dx) >= Math.abs(dy)) (sx != 0 && tryEscortStep(e, pos, sx, 0)) || (sy != 0 && tryEscortStep(e, pos, 0, sy))
    else (sy != 0 && tryEscortStep(e, pos, 0, sy)) || (sx != 0 && tryEscortStep(e, pos, sx, 0))
  }

  /** The step (dx, dy) from `pos`, if it may be taken (no wall's corner cut, onto no gate's pad: a
    * traveller crosses only with their player, carried), it is onto neither their player nor the mob they
    * are after, and they are still where they were found (a push or a pull from the projectile tick's
    * thread moves them under their own lock: PlayerSync). */
  private def tryEscortStep(e: EscortState, pos: Position, dx: Int, dy: Int): Boolean = {
    val nx = pos.getX + dx
    val ny = pos.getY + dy
    if (!world.canStep(pos.getX, pos.getY, dx, dy) || world.gateAt(nx, ny) != null) return false
    val owner = registry.get(e.owner)
    if (owner != null) {
      val op = owner.getPosition
      if (op.getX == nx && op.getY == ny) return false
    }
    if (e.target != null) {
      val tp = e.target.getPosition
      if (tp.getX == nx && tp.getY == ny) return false
    }
    val p = e.player
    // Told under their lock, as their going is (`dismiss`): never after it
    p.synchronized {
      if ((p.getPosition ne pos) || p.isDead || e.gone) false
      else {
        p.setPosition(new Position(nx, ny))
        p.setDirection(Direction.fromMovement(dx, dy))
        e.stepIntervals = Movement.intervalsFor(dx, dy)
        broadcastToInstance(stateUpdate(p))
        true
      }
    }
  }

  /** The way from (x, y) to (gx, gy) round whatever is between, over a box of the ground round them
    * (TownWays): to the goal, or to the cell nearest it the search reached. Kept as their route. False
    * if there is nowhere nearer the goal to go than where they stand. */
  private def findEscortWay(e: EscortState, x: Int, y: Int, gx: Int, gy: Int): Boolean = {
    val ways = escortWays
    ways.moveTo(x - Escorts.SearchReach, y - Escorts.SearchReach)
    val length = ways.find(x, y, gx, gy, Escorts.SearchCells, e.route, new TownWays.Ground {
      def open(fromX: Int, fromY: Int, dx: Int, dy: Int): Boolean =
        world.canStep(fromX, fromY, dx, dy) && world.gateAt(fromX + dx, fromY + dy) == null
    })
    escortSearched += ways.searched
    escortSearchedThisStep += ways.searched
    if (length == 0) { e.clearRoute(); return false }
    e.routeLength = length
    e.routeNext = 0
    e.routeGoalX = gx
    e.routeGoalY = gy
    e.routeFromX = x
    e.routeFromY = y
    true
  }
}

object Escorts {
  /** How far each way round a traveller their way is searched for (a box twice this and one across),
    * and how many of its cells one search looks at, at the most: they follow someone within
    * Escort.CatchUpCells, so a way round what is between is a short one. */
  private[server] val SearchReach: Int = 40
  private[server] val SearchCells: Int = 4000
  /** How many cells all of a world's travellers' searches look at between two looks round, at the most,
    * and in one step of the clock: a crowd of them finding their ways is spread over the steps. */
  private[server] val LookBudget: Int = 20000
  private[server] val StepBudget: Int = 4000
  /** How much of a way is kept. */
  private[server] val RouteCells: Int = 160
  /** A route is kept while its goal has moved no further than this (and a quarter of how far off it is). */
  private[server] val GoalDrift: Int = 2
  /** After a search that found nowhere to go, how long before another; and how long between any two of one's. */
  private[server] val NoWayMs: Long = 600L
  private[server] val SearchEveryMs: Long = 150L
  /** How far from where they are to stand a traveller is looked for a cell they may stand on. */
  private[server] val SpotCells: Int = 4

  private[game] val Nowhere: Int = Int.MinValue
}
