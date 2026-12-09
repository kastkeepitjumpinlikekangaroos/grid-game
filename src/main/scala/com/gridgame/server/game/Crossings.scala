package com.gridgame.server.game

import com.gridgame.common.{GameClock, WorldRegistry}
import com.gridgame.common.model.{Crossing, Gate, Player}
import com.gridgame.common.protocol.{CrossingWord, GameEvent, GameEventPacket}

import java.util.UUID
import java.util.concurrent.ConcurrentHashMap

/**
 * What a zone of the MMO's world adds to its world (design/mmo.md, *Crossing*): whether the way through
 * each of its gates is open, and the server hosting it told as a player leaves through one, and as a shot
 * one of them left behind kills. cluster/ZoneHosting gives each zone's world one; a match, and a world
 * that is no zone, has none.
 */
trait ZoneRules {
  /** Why the way into the zone named `zone` is shut now (CrossingWord: FULL, NO_ROOM), or 0 if it is open. */
  def shut(zone: String): Byte

  /** `player` has gone through `gate`, carrying `carried`: they are out of this world, their client told,
    * and on their way to the zone across. Called once a crossing, on the thread that took the step. */
  def crossed(player: Player, gate: Gate, carried: Carried): Unit

  /** `player` has been moved out of this world, carrying `carried`, to another copy of this zone on
    * another server (this one is draining: `Crossings.moveOut`); they stood where their position says.
    * Their client is told. */
  def moved(player: Player, carried: Carried): Unit

  /** `killerId`, no longer in this world (they crossed out of it, or left the world), killed `victimId`
    * here, who played `victimCharacter`: the kill is theirs wherever they are now. */
  def killedFromAfar(killerId: UUID, victimId: UUID, victimCharacter: Byte): Unit

  /** Who has the traveller `npc` (an escort's giver, by the name the code knows them by) walking with
    * them anywhere in the world, as the central server last said, with what this server's zones have
    * said since; null for nobody (design/mmo.md, *Escorts*: one player in the world has each at a time).
    * Nobody, where no central server keeps it: the world itself is all there is. */
  def travellerOutWith(npc: String): UUID = null

  /** `player` here has taken the traveller `npc`: the central server told, which keeps who has whom and
    * calls off a take that lost a race with one in another zone. */
  def escortTaken(npc: String, player: UUID): Unit = ()

  /** `player`'s escort of the traveller `npc` is over here (failed, brought home, given up, called off). */
  def escortEnded(npc: String, player: UUID): Unit = ()

  /** The name of the zone this world is ("citadel", "citadel_tavern"), or null where nobody says. */
  def zoneName: String = null

  /** `player`, in the tavern `tavern`, asks `ask` of its pit (design/mmo.md, *The tavern's pit*), any gold of it taken
    * from their purse already: sent on to the central server, which keeps the pit and answers. Whether it could be:
    * not where there is no central server keeping one. */
  def arena(player: Player, tavern: String, ask: ArenaAsk): Boolean = false

  /** `player` has been taken out of this world to a bout of its pit (`role`: Arenas.Fighter, Watcher), carrying
    * `carried`: the central server told, which holds it while they are away. */
  def arenaGone(player: Player, carried: Carried, role: Byte): Unit = ()

  /** Is anyone in the world in a party, as the central server last said (design/mmo.md, *Parties*)? Asked of every
    * blow before `partyOf` is: a volatile read. */
  def anyParty: Boolean = false

  /** The party `playerId` is one of, as the central server last said, or null. Allocates nothing. */
  def partyOf(playerId: UUID): com.gridgame.common.model.Parties.Shown = null

  /** `player` asks `action` (a PartyAction request) of their party, about `whom` (`yes`: an ANSWER's): sent on to the
    * central server, which keeps every party and answers. Whether it could be: not where no central server keeps
    * them. */
  def party(player: Player, action: Byte, whom: UUID, yes: Boolean): Boolean = false
}

/**
 * The gates of a zone of the MMO's world, as its match plays them (design/mmo.md, *Crossing*): a step the
 * server takes from a cell off every pad onto one (StepRequests) is the crossing. Refused while the
 * player is in a fight (Crossing.FightMs: the pad is a wall to them) or while the way across is shut (a
 * full zone, or none with room to open it): the step is put back and their client told why. Otherwise
 * they go: what they carry is taken (`carry`), they are out of this world as a leaver is (whoever saw
 * them told, their traps gone, their shots flying on), their client told by TCP that they are crossing
 * and to where (the cut in what this world says to them), and the server hosting the zone told
 * (ZoneRules.crossed), which sends them on. A kill by a shot of someone no longer here is theirs, where
 * they are now (`Lives.recordKill`, `creditKill`).
 */
trait Crossings { this: GameInstance =>
  /** The zone this world is, or null: a match, or a world with no gates. Set as it opens. */
  @volatile var zone: ZoneRules = _

  // When each player was last told a crossing of theirs was refused, and last put back off a pad
  private val refusalTold = new ConcurrentHashMap[UUID, java.lang.Long]()
  private val putBack = new ConcurrentHashMap[UUID, java.lang.Long]()

  /** The gate a step of a player here from (fromX, fromY) to (toX, toY) crosses by, or null: in a zone,
    * onto a pad from a cell on none. */
  private[game] def gateCrossed(fromX: Int, fromY: Int, toX: Int, toY: Int): Gate =
    if (zone == null || world == null) null else Crossing.onto(world, fromX, fromY, toX, toY)

  /** Why `player` may not cross by `gate` now (CrossingWord), or 0 if they may. A fight of whoever walks
    * with them on an escort, or for hire, is theirs (Escorts, Hires). */
  private[game] def crossingRefused(player: Player, gate: Gate): Byte = {
    val z = zone
    if (z == null) return CrossingWord.NO_ROOM
    val now = GameClock.now()
    if (Crossing.inAFight(player.getLastFoughtAt, now) || escortInAFight(player.getId, now) || partyInAFight(player.getId, now))
      CrossingWord.IN_A_FIGHT
    else z.shut(gate.to)
  }

  /** The CROSSING `word` about the zone `to`, for `playerId`. */
  private[server] def crossingPacket(playerId: UUID, word: Byte, to: String): GameEventPacket = {
    val zoneIndex = WorldRegistry.mmoZoneIndex(to)
    new GameEventPacket(outbox.nextSeq(), playerId, GameEvent.CROSSING, gameId, 0, 0.toShort, 0.toShort, null,
      word, 0.toShort, 0.toShort, (if (zoneIndex >= 0) zoneIndex else 0).toByte)
  }

  /**
   * `player`'s step onto `gate`'s pad was refused (`why`): they are told why, once a second at most, and
   * put back where the server has them, a server move their client takes at once, at most every 250ms
   * (a client that walks on into the pad has each step refused until it hears).
   */
  private[game] def refuseCrossing(player: Player, gate: Gate, why: Byte): Unit = {
    val id = player.getId
    val now = GameClock.now()
    val told = refusalTold.get(id)
    if (told == null || now - told.longValue >= 1000L) {
      refusalTold.put(id, now)
      journal.refused(player, s"crossing refused (${CrossingWord.nameOf(why)}): by the ${gate.name} gate into ${gate.to}")
      try outbox.sendRaw(crossingPacket(id, why, gate.to).serialize(), true, player) catch { case _: Exception => }
    }
    val last = putBack.get(id)
    if (last == null || now - last.longValue >= 250L) {
      putBack.put(id, now)
      moveByServer(player, player.getPosition)
    }
  }

  /** What `player` carries through a gate at `now`: their state, items, attack clocks, tally, quests, gold,
    * whoever walks with them on an escort (Escorts), what they have drunk (Taverns), whoever walks with them
    * for hire (Hires), and the pets that follow them (Pets). */
  private[game] def carry(player: Player, now: Long): Carried = {
    val id = player.getId
    Carried.of(player, now, itemManager.getInventory(id).map(_.itemType.id).toSeq, handler.validator.carryOut(id, now),
      killTracker.getKills(id), killTracker.getDeaths(id), questsCarried(id), goldCarried(id), escortCarried(id),
      drunkMsLeft(id), hiresCarried(id), petsCarried(id))
  }

  /**
   * `player` steps onto `gate`'s pad and goes, once (Player.startCrossing): what they carry taken, out of
   * this world as a leaver is (whoever saw them told, their traps gone, their shots flying on, a barrier
   * down), their client told they are crossing and to where, by TCP and at once, and the zone's server
   * told (ZoneRules.crossed).
   */
  private[game] def crossOut(player: Player, gate: Gate): Unit = {
    val z = zone
    if (z == null || !player.startCrossing()) return
    val id = player.getId
    val carried = carry(player, GameClock.now())
    journal.note(player, s"crossed by the ${gate.name} gate into ${gate.to}, carrying $carried")
    handler.removePlayer(id, s"went through the ${gate.name} gate into ${gate.to}")
    refusalTold.remove(id)
    putBack.remove(id)
    // The cut in what this world says to them: their client takes nothing of it after this
    try outbox.sendRaw(crossingPacket(id, CrossingWord.GOING, gate.to).serialize(), true, player) catch { case _: Exception => }
    z.crossed(player, gate, carried)
  }

  /**
   * `player` is moved out of this zone to another copy of it on another server, the one this zone is
   * played on draining (design/mmo.md, *A zone server drained*): as through a gate, but by none and
   * whatever they are doing (no fight holds them), once. What they carry is taken, they are out of this
   * world as a leaver is, their client is told by TCP and at once that they are crossing, into this same
   * zone (the cut: it fades through the zone's name, and the other copy's join echo places them where they
   * stood), and the zone's server told (ZoneRules.moved). Whether they went: not if this world is no zone,
   * or they are on their way out already.
   */
  def moveOut(player: Player, zoneName: String): Boolean = {
    val z = zone
    if (z == null || !player.startCrossing()) return false
    val id = player.getId
    val carried = carry(player, GameClock.now())
    journal.note(player, s"moved to $zoneName on another server (this one is going), carrying $carried")
    handler.removePlayer(id, s"moved to $zoneName on another server")
    refusalTold.remove(id)
    putBack.remove(id)
    try outbox.sendRaw(crossingPacket(id, CrossingWord.GOING, zoneName).serialize(), true, player) catch { case _: Exception => }
    z.moved(player, carried)
    true
  }

  /**
   * A kill a player of this world made somewhere else, with a shot they left behind in the zone they
   * crossed out of (ZoneRules.killedFromAfar there): it is theirs, counted here, and they are told of it
   * as of any kill of theirs (the victim's character with it, since nobody here knows the victim).
   * Whether they were here to have it.
   */
  def creditKill(killerId: UUID, victimId: UUID, victimCharacter: Byte): Boolean = {
    val killer = registry.get(killerId)
    if (killer == null) return false
    killTracker.creditKill(killerId)
    journal.note(killer, s"killed ${victimId.toString.take(8)} in the zone they had left, with a shot left behind there")
    try outbox.sendRaw(new GameEventPacket(outbox.nextSeq(), killerId, GameEvent.KILL, gameId, 0,
      killTracker.getKills(killerId).toShort, killTracker.getDeaths(killerId).toShort, victimId,
      (victimCharacter + 1).toByte, 0.toShort, 0.toShort).serialize(), true, killer)
    catch { case _: Exception => }
    true
  }

  /** `playerId` acted (fired, cast, threw a trap, used an item, pressed R): any safety an arrival had is
    * over (Crossing.SafeMs). */
  private[game] def acted(playerId: UUID): Unit = {
    val p = registry.get(playerId)
    if (p != null) p.endSafety()
  }
}
