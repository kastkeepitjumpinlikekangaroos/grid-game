package com.gridgame.server.game

import com.gridgame.common.{GameClock, WorldRegistry}
import com.gridgame.common.model._
import com.gridgame.common.protocol._

import java.util.UUID
import java.util.concurrent.ConcurrentHashMap
import java.util.concurrent.atomic.AtomicLong

/** One traveller walking with someone (Escorts): a Companion (Companions: the player they are in the match,
  * whose they are, what they are doing), with their quest and where home is. */
private[server] final class EscortState(owner: UUID, val quest: QuestDef, player: Player, kind: CharacterDef,
                                        /** The town they are taken to, if this world is the zone it is in; else null. */
                                        val home: Region) extends Companion(owner, player, kind) {
  /** When they came home (0: not yet). */
  @volatile var homeAt = 0L

  /** Walking with their player still: not gone, home, fallen or down. */
  override def walking: Boolean = super.walking && homeAt == 0L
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

  /** Does the traveller walking with `owner`, if they are not `except`, stand alive on (x, y)? (Companions: a
    * companion steps onto no cell another of their player's stands on.) Allocates nothing. */
  private[game] def escortStandsOn(owner: UUID, except: Companion, x: Int, y: Int): Boolean = {
    val e = escortsByOwner.get(owner)
    if (e == null || (e eq except) || e.gone || e.player.isDead) return false
    val at = e.player.getPosition
    at.getX == x && at.getY == y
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
    val spot = companionSpotNear(x, y, avoid = owner.getPosition, owner = owner.getId)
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
    startsWalking(e)
    escortsEver = true
    val before = escortsByOwner.put(owner.getId, e)
    if (before != null) dismiss(before, "made way for another")
    escortsById.put(id, e)
    companionAppears(p)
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

  /** Out of the world: out of the registry, and whoever saw them told they have gone. Once, under their own
    * lock (Companions.companionGone): a step on the mobs' clock as their player leaves on another thread is told
    * before their going or not at all. */
  private def dismiss(e: EscortState, why: String): Unit = {
    val first = companionGone(e) {
      escortsByOwner.remove(e.owner, e)
      escortsById.remove(e.player.getId, e)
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
  private[game] def escortFallsWith(owner: UUID): Unit = fallWith(escortsByOwner.get(owner))

  /** `owner` is back (Lives.respawn): whoever fell with them is back beside them, whole. */
  private[game] def escortBackWith(owner: Player): Unit = backWith(escortsByOwner.get(owner.getId))

  /** Where the traveller `id`, fallen with their player, comes back (Lives.respawn): beside their player.
    * Null for anyone who is no traveller of this world. */
  private[server] def escortHomeFor(id: UUID): Position = {
    if (!Escort.is(id)) return null
    val e = escortsById.get(id)
    if (e == null) null else companionHome(e)
  }

  /** Has the traveller walking with `owner` taken or dealt damage so lately that a gate won't let their
    * player through (Crossing.FightMs)? A fight of theirs is their player's. */
  private[game] def escortInAFight(owner: UUID, now: Long): Boolean = companionInAFight(escortsByOwner.get(owner), now)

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

  /** Is `id` one of the world's mobs (no town's people, nobody's traveller, nobody's hireling)? Allocates
    * nothing. */
  private[game] def isWorldMob(id: UUID): Boolean = Mob.is(id) && !Townsfolk.is(id) && !Escort.is(id) && !Hireling.is(id)

  // ── The clock ──────────────────────────────────────────────────────────

  /** One pass on the mobs' clock (Companions.tickCompanions): a look round if one is due, then every step
    * that has fallen due. */
  private[game] def tickEscorts(now: Long, look: Boolean): Unit = {
    if (look) tellTravellersOut()
    if (escortsByOwner.isEmpty) return
    val it = escortsByOwner.values().iterator()
    while (it.hasNext) {
      val e = it.next()
      if (!e.gone && look) thinkOfEscort(e, now)
      if (!e.gone) takeCompanionSteps(e, now)
    }
  }

  private def thinkOfEscort(e: EscortState, now: Long): Unit = {
    val p = e.player
    val owner = registry.get(e.owner)
    if (owner == null) { dismiss(e, "their player is gone"); return }
    if (e.homeAt != 0L) { if (now - e.homeAt >= Escort.HomeMs) dismiss(e, "they are home"); return }
    if (e.fellAt != 0L) { if (now - e.fellAt >= Escort.FallenMs) dismiss(e, "they fell, and went back"); return }
    if (e.down || p.isDead || owner.isDead || owner.isCrossing) { standDown(e); return }
    val pos = p.getPosition
    // Home: brought into the town of the zone they belong to
    if (e.home != null && e.home.contains(pos.getX, pos.getY)) { escortHome(e, owner, now); return }

    val far = cellsFromOwner(e, owner)
    if (far > Escort.CatchUpCells) { catchUp(e, owner); return }

    // Who they are after: the nearest mob in a fight with them or their player, within their reach of them
    val had = e.target
    if (had != null && !stillFoe(e, had, owner, now)) e.target = null
    beginLooking()
    val at = owner.getPosition
    val gx = at.getX
    val gy = at.getY
    forEachMobAfter(owner, p, gx, gy, Escort.GuardCells, considerFoe(e, _))
    val f = e.foe
    if (f != null && now - e.foeAt < Escort.EngagedMs && foeWithin(f, gx, gy, Escort.GuardCells)) considerFoe(e, f)
    engage(e, owner, had, nearestFound(), far, Escort.AttackEveryMs, now)
  }

  /** Is the mob `m` still one for `e` to be after: alive, in the world as it was, within their reach of
    * their player, and in a fight with one of the two (after either, or struck lately)? */
  private def stillFoe(e: EscortState, m: Player, owner: Player, now: Long): Boolean = {
    val at = owner.getPosition
    if (!foeWithin(m, at.getX, at.getY, Escort.GuardCells)) return false
    mobAfter(m, owner, e.player) || ((e.foe eq m) && now - e.foeAt < Escort.EngagedMs) || now - e.struckAt < Escort.EngagedMs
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
}
