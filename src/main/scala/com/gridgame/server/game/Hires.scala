package com.gridgame.server.game

import com.gridgame.common.GameClock
import com.gridgame.common.model.{CharacterDef, Escort, Hireling, Mob, Player, Position, Quest, Townsfolk, WorldBot}
import com.gridgame.common.observability.{Attrs, Metrics}
import com.gridgame.common.protocol._

import java.util.UUID
import java.util.concurrent.ConcurrentHashMap
import java.util.concurrent.atomic.{AtomicLong, AtomicReferenceArray}

/** One hireling walking with whoever hired them (Hires): a Companion (Companions: the player they are in the
  * match, whose they are, the look they wear, what they are doing), with when the hire ends, the party they are
  * one of and their place in it. */
private[server] final class HireState(owner: UUID, player: Player, kind: CharacterDef,
                                      /** When the hour is up (GameClock). */
                                      val until: Long,
                                      val party: Party,
                                      /** Their place in the party (Hireling.isPlace): what both ends name them by. */
                                      val place: Int) extends Companion(owner, player, kind) {
  /** After anyone, their look's own walk, as a player of it chases and gets away (Hireling.FightPace); following,
    * a traveller's (Hireling.FollowPace). */
  override def stepPace: Double = if (target != null) Hireling.FightPace else Hireling.FollowPace
}

/** Everyone walking with one player for hire (Hires): up to Hireling.MostAtOnce, each in a place of their own,
  * and the players in a fight with any of them or their hirer. */
private[server] final class Party(val owner: UUID) {
  /** Who walks in each place, or null: a place is taken under the hires' lock (`Hires.hireLock`) and given up by
    * whoever had it, as they fall or go (a compare-and-set, any thread); read by anyone. */
  val places = new AtomicReferenceArray[HireState](Hireling.MostAtOnce)

  /** The players (and other players' hirelings) in a fight with the party or their hirer, and when the last
    * blow between them landed (GameClock): told of by whatever thread the blow landed on (Hires.hireSawBlow),
    * read on the mobs' clock and by every blow that asks whether one of theirs lands (Hires.hireMayStrike). A
    * fight of one of them is all of theirs. */
  val foes = new ConcurrentHashMap[UUID, java.lang.Long]()

  /** The first place nobody has, or -1. */
  def freePlace: Int = {
    var i = 0
    while (i < Hireling.MostAtOnce) { if (places.get(i) == null) return i; i += 1 }
    -1
  }

  /** Is `id` one of the party? Allocates nothing. */
  def has(id: UUID): Boolean = {
    var i = 0
    while (i < Hireling.MostAtOnce) {
      val h = places.get(i)
      if (h != null && h.player.getId.equals(id)) return true
      i += 1
    }
    false
  }

  /** A mob in a fight with one of the party or their hirer: every one of them is after it. */
  def sawMob(mob: Player, now: Long): Unit = {
    var i = 0
    while (i < Hireling.MostAtOnce) {
      val h = places.get(i)
      if (h != null) { h.foe = mob; h.foeAt = now }
      i += 1
    }
  }
}

/**
 * The hirelings of a world that doesn't end (the MMO's: design/mmo.md, *Hirelings*; common/model `Hireling`).
 * Any of a town's people (Towns) may be hired, for gold, to walk with whoever paid them for an hour, **up to
 * Hireling.MostAtOnce at once**, a party (`Party`) each in a place of their own: each a player of the match nobody
 * plays, as a mob is, a `Player` in the registry with a hireling's id (`Hireling.is`, which is a mob's too, so
 * nothing scores, counts, journals or seats them), wearing the look of the townsperson they were and **fighting
 * as a player of that look does**: as tough as one (Hireling.healthOf), their primary as often (AttackEveryMs, a
 * player's wait) and as hard, after anyone at the look's own walk (`HireState.stepPace`). What is theirs is here;
 * how they walk and strike is every companion's (Companions), a traveller's on an escort too, and a companion
 * steps onto no cell another of their player's stands on.
 *
 *  - **Hired by asking** (`hireRequest`, from ChestRequests: GOLD HIRE), judged against the server's own view:
 *    the townsperson there is, alive, within a talk of the player (`Hireling.inReach`, with the server's slack),
 *    the price the one the player was shown, the town not after the player, a place in their party nobody has,
 *    and the gold in their purse. **The gold taken and the hireling made are one step** (`Gold.payFor`, under the
 *    purse's lock). Hired, the player is told their purse (a PURSE that HIRED) and their hireling (GOLD HIRELING,
 *    HIRED: their place, the id they go by here, the look, how long the hire has left); **the townsperson's place
 *    is taken by another of the town, at their home** (Towns.hiredAway), so the town is never short of anyone and
 *    nobody's hire takes anyone from anyone else. Refused, the player is told why (HIRE_REFUSED, `ShopRefusal`:
 *    PARTY_FULL with every place taken), and so is the journal.
 *  - **They follow their hirer and fight beside them** (`tickHires`, on the mobs' clock: Companions.engage): the
 *    nearest of whatever is in a fight with the party or their hirer, within Hireling.GuardCells of their hirer:
 *    **a mob** after them or their hirer, that struck either or was struck by either within Hireling.EngagedMs,
 *    as a traveller does, or that struck any of the party or was struck by their hirer (`Party.sawMob`); and **a
 *    player** (anyone but a town's people and the travellers, so another player's hireling too) who struck any of
 *    the party or their hirer, or whom their hirer struck, within Hireling.FoeMs (`hireSawBlow`, which the
 *    registry's witness tells of every blow that lands, any thread: `Party.foes`, the whole party's). Their own
 *    blows keep no quarrel going: a player who stops fighting is let be ten seconds after the last blow between
 *    them and the party or their hirer.
 *  - **Whose blows land on whom** (GameInstance.isTeammate, asked as whose blow on whom): theirs on the world's
 *    mobs and on whoever is in a fight with them (`hireMayStrike`), on nobody else, so they start no fight and a
 *    stray shot of theirs flies through a bystander; on them, a mob's, and any player's but their hirer's (and
 *    another hireling's only in a fight with them), and nothing of a town's people's or a traveller's. **A blow
 *    of theirs is their hirer's** to a town (Towns.blowLanded: a fight they keep up in a town breaks its peace
 *    for their hirer) and to the tally (Lives: a kill of theirs is their hirer's, a mob's toward their quests);
 *    struck in a town, they are a player whose peace was broken, and wanted as their hirer is.
 *  - **Killed, the hire is over** (`hireFell`, from Lives.recordKill): everyone in sight sees them die, their
 *    hirer is told (HIRELING, FELL), their place is free at once, and they lie where they fell Hireling.FallenMs
 *    and are gone; the gold is spent. Nothing is scored and nothing drops. **Their hirer dying, the whole party
 *    falls with them** (`hireFallsWith`) and is back beside them as they are (`hireBackWith`, from
 *    Lives.respawn).
 *  - **The hour up, they go home** (HIRELING, EXPIRED), and **let go by their hirer** (GOLD DISMISS,
 *    naming the place), the same (DISMISSED): each hire on its own.
 *  - **They go wherever their hirer goes**: out of this world with them (`dismissHireOf`, from every way out of
 *    it: leaving, a gate, a door, a zone moved), each one's place, what is left of their hire and their health
 *    carried (`hiresCarried`: Carried.hires), and into the next beside their hirer, as hurt as they went, in the
 *    places they had (`hireArrives`), their hirer told the id each goes by there and which places are empty
 *    (HIRELING, SYNC: `tellHireOnArrival`). A fight of any of them is their hirer's at a gate (`partyInAFight`).
 *    **Leaving the world ends the hire**: nothing outlives a visit.
 *
 * Their two tables (the parties by hirer, the hirelings by id), a party's places and its `foes` are anyone's; the
 * rest is the mobs' clock's.
 */
trait Hires { this: GameInstance =>
  // Each hirer's party, by their id, from their first hire here until they leave; and each hireling walking with
  // someone (or lying where they fell), by their own
  private val parties = new ConcurrentHashMap[UUID, Party]()
  private val hiresById = new ConcurrentHashMap[UUID, HireState]()
  private val newParty: java.util.function.Function[UUID, Party] = owner => new Party(owner)
  // How many the world has had: the next one's number (Hireling.id)
  private val hiresMade = new AtomicLong()
  // Taken under it: a place in a party, and the hiring, so two of a player's requests at once can't both have the
  // last place. Taken before the purse's lock (Gold.payFor), never inside it, and no player's lock inside it
  private val hireLock = new Object

  /** Has anyone in this world ever had a hireling walking with them? (GameInstance.isTeammate asks it of every
    * blow in a world without mobs or towns: once true, it is asked of them.) */
  @volatile private[game] var hiresEver = false

  /** How many of the match's registry are hirelings walking with someone. */
  private[game] def hireCount: Int = hiresById.size

  /** The hireling walking with `owner` in `place` of their party, as the match has them, or null. */
  private[server] def hirelingOf(owner: UUID, place: Int = 0): Player = {
    val h = hireStateOf(owner, place)
    if (h == null || h.gone) null else h.player
  }

  /** Everyone walking with `owner` for hire, by place (the tests'). */
  private[server] def hirelingsOf(owner: UUID): Seq[Player] =
    (0 until Hireling.MostAtOnce).flatMap(i => Option(hirelingOf(owner, i)))

  /** The state of the hireling in `place` of `owner`'s party, or null (the tests'). */
  private[server] def hireStateOf(owner: UUID, place: Int = 0): HireState = {
    val party = parties.get(owner)
    if (party == null || !Hireling.isPlace(place)) null else party.places.get(place)
  }

  /** Whose hireling the player `id` is (their hirer's id), or null for anyone who is none (the world's bots:
    * a hireling's blow is their hirer's). */
  private[server] def hirerOf(id: UUID): UUID = hireOwnerOf(id)

  /** Whose hireling the player `id` is (their hirer's id), or null for anyone who is none. Allocates nothing. */
  private[game] def hireOwnerOf(id: UUID): UUID = {
    if (!Hireling.is(id)) return null
    val h = hiresById.get(id)
    if (h == null) null else h.owner
  }

  /** May a blow of the hireling `hireling` land on `victim` (a player, or another player's hireling): are the
    * victim and their party in a fight (Hireling.FoeMs)? Allocates nothing: asked of every blow of theirs
    * (GameInstance.isTeammate). */
  private[game] def hireMayStrike(hireling: UUID, victim: UUID): Boolean = {
    val h = hiresById.get(hireling)
    h != null && inAFightWith(h.party, victim, GameClock.now())
  }

  private def inAFightWith(party: Party, id: UUID, now: Long): Boolean = {
    if (party.foes.isEmpty) return false
    val at = party.foes.get(id)
    at != null && now - at.longValue() < Hireling.FoeMs
  }

  /** Does one of `owner`'s party but `except` stand alive on (x, y)? (Companions: a companion steps onto no cell
    * another of their player's stands on.) Allocates nothing. */
  private[game] def hireStandsOn(owner: UUID, except: Companion, x: Int, y: Int): Boolean = {
    val party = parties.get(owner)
    if (party == null) return false
    var i = 0
    while (i < Hireling.MostAtOnce) {
      val h = party.places.get(i)
      if (h != null && (h ne except) && !h.gone && !h.player.isDead) {
        val at = h.player.getPosition
        if (at.getX == x && at.getY == y) return true
      }
      i += 1
    }
    false
  }

  // ── Hiring ─────────────────────────────────────────────────────────────

  /** What `player`'s client asks of a hire (GOLD HIRE, DISMISS), judged against the server's own view. */
  private[game] def hireRequest(player: Player, packet: GoldPacket): Unit = {
    // Hirelings are the world's: a match has none, and says nothing of them
    if (!persistent) return
    if (packet.getAction == GoldAction.DISMISS) { dismissRequest(player, packet.getPlace); return }
    hire(player, packet.getWho, packet.getPrice, asked = true)
  }

  /** A bot of the world's own (server/bots WorldBots) hires the townsperson `folkId` it stands by, at the price, on
    * the rules a player's GOLD HIRE is held to: whether they walk with it now. A refusal is the journal's alone (no
    * client asked, and nothing a client sent was refused). */
  private[server] def botHires(bot: Player, folkId: UUID): Boolean =
    persistent && bot != null && WorldBot.is(bot.getId) && hire(bot, folkId, Hireling.Price, asked = false) == Hires.Hired

  /** How many walk with `owner` for hire. Allocates nothing. */
  private[server] def partySize(owner: UUID): Int = {
    val party = parties.get(owner)
    if (party == null) return 0
    var n = 0
    var i = 0
    while (i < Hireling.MostAtOnce) { if (party.places.get(i) != null) n += 1; i += 1 }
    n
  }

  /**
   * `player` hires the townsperson `folkId` at `price`, judged against the server's own view: `Hires.Hired`, or why
   * not (a `ShopRefusal`). `asked`: a client's request, whose refusal is told to it, counted and journalled, and
   * whose hire it is told of; a bot's (`botHires`) is only journalled, and nobody is told anything.
   */
  private def hire(player: Player, folkId: UUID, price: Int, asked: Boolean): Int = {
    val id = player.getId
    def refuse(why: Byte): Int = {
      if (asked) {
        Metrics.validationFailed.add(1L, Attrs.VfHire)
        journal.refused(player, s"hire refused (${ShopRefusal.nameOf(why)}): ${if (folkId != null) folkId.toString.take(8) else "nobody"} " +
          s"for $price")
        try outbox.sendRaw(GoldPacket.hireRefused(outbox.nextSeq(), id, folkId, why).serialize(), true, player)
        catch { case _: Exception => }
      } else journal.note(player, s"a hire not had (${ShopRefusal.nameOf(why)}): ${if (folkId != null) folkId.toString.take(8) else "nobody"}")
      why
    }
    val folk = if (folkId != null && Townsfolk.is(folkId)) townspersonOf(folkId) else null
    if (folk == null) return refuse(ShopRefusal.NOT_SOLD)
    if (player.isDead) return refuse(ShopRefusal.DEAD)
    val fp = folk.player
    val at = player.getPosition
    val there = fp.getPosition
    if (fp.isDead || (registry.get(folkId) ne fp) || !Hireling.inReach(there.getX, there.getY, at.getX, at.getY, Quest.TalkSlackCells))
      return refuse(ShopRefusal.TOO_FAR)
    if (price != Hireling.Price) return refuse(ShopRefusal.PRICE)
    if (isWanted(id)) return refuse(ShopRefusal.WANTED)
    hireLock.synchronized {
      val party = parties.computeIfAbsent(id, newParty)
      val place = party.freePlace
      if (place < 0) return refuse(ShopRefusal.PARTY_FULL)
      val kind = folk.kind
      var hired: HireState = null
      val paid = payFor(player, Hireling.Price, {
        hired = hireBegins(player, party, place, kind, there.getX, there.getY, GameClock.now() + Hireling.ForMs)
        hired != null
      }) { left => GoldPacket.hiredPurse(outbox.nextSeq(), id, left, Hireling.Price, kind.id.id, there.getX, there.getY) }
      if (paid == Gold.Paid) {
        // Another of the town takes their place, at their home (Towns)
        hiredAway(folk)
        if (asked) tellHire(player, hired, HireChange.HIRED)
        journal.note(player, s"hired a ${kind.displayName} of the town for ${Hireling.Price} gold into place $place, " +
          s"from (${there.getX},${there.getY})")
        Metrics.hires.add(1L)
        Hires.Hired
      } else refuse(if (paid == Gold.Poor) ShopRefusal.POOR else ShopRefusal.TOO_FAR)
    }
  }

  /** `player` lets the hireling in `place` of their party go (GOLD DISMISS): that hire is over. With nobody in
    * that place, they are told so all the same, so a client that thought otherwise forgets them; a place no party
    * has is refused, and the journal told. */
  private def dismissRequest(player: Player, place: Int): Unit = {
    if (!Hireling.isPlace(place)) {
      Metrics.validationFailed.add(1L, Attrs.VfHire)
      journal.refused(player, s"dismiss refused: no place $place in a party")
      return
    }
    val party = parties.get(player.getId)
    val h = if (party == null) null else party.places.get(place)
    if (h != null && !h.gone && h.fellAt == 0L) hireOver(h, player, HireChange.DISMISSED, "let go by their hirer")
    else tellNobody(player, place, HireChange.DISMISSED)
  }

  /** One of `owner`'s hirelings as their hire stands, to them alone: their place, what changed (HireChange), and
    * while it runs the id they go by here, the look and how long is left. */
  private def tellHire(owner: Player, h: HireState, change: Byte): Unit = {
    val running = !h.gone && h.fellAt == 0L && !HireChange.isOver(change)
    val packet =
      if (running) GoldPacket.hireling(outbox.nextSeq(), owner.getId, h.place, change, h.player.getId, h.kind.id.id,
        Hireling.onTheWire(Hireling.leftMs(h.until, GameClock.now())))
      else GoldPacket.hireling(outbox.nextSeq(), owner.getId, h.place, change, null, h.kind.id.id, 0)
    try outbox.sendRaw(packet.serialize(), true, owner) catch { case _: Exception => }
  }

  /** Nobody in `place` of `owner`'s party, to them alone: a SYNC so (said quietly), or why not (DISMISSED). */
  private def tellNobody(owner: Player, place: Int, change: Byte): Unit =
    try outbox.sendRaw(GoldPacket.hireling(outbox.nextSeq(), owner.getId, place, change, null, 0, 0).serialize(), true, owner)
    catch { case _: Exception => }

  /**
   * A hireling wearing `kind` walks with `owner` in `place` of their `party` from now until `until`, standing on
   * the open cell nearest (x, y) (where the townsperson stood, or where `owner` arrived) that is on no gate's pad
   * and that none of `owner`'s stands on: whole, or with `health` if more than none; safe until `safeUntil` (an
   * arrival's two seconds, as their hirer's). Told to whoever is in sight. Returns them, or null if there is
   * nowhere near to stand them or the place is someone's. Under `hireLock`.
   */
  private[game] def hireBegins(owner: Player, party: Party, place: Int, kind: CharacterDef, x: Int, y: Int, until: Long,
                               health: Int = 0, safeUntil: Long = 0L): HireState = {
    if (world == null || kind == null || !Hireling.isPlace(place)) return null
    val spot = companionSpotNear(x, y, avoid = owner.getPosition, owner = owner.getId)
    if (spot == null) return null
    val id = Hireling.id(hiresMade.getAndIncrement())
    val most = Hireling.healthOf(kind)
    val p = new Player(id, kind.displayName, spot, Player.generateColorFromUUID(id), most, most)
    p.setCharacterId(kind.id.id)
    if (health > 0) p.setHealth(Math.min(health, p.getMaxHealth))
    if (safeUntil > 0L) p.setSafeUntil(safeUntil)
    val h = new HireState(owner.getId, p, kind, until, party, place)
    if (!party.places.compareAndSet(place, null, h)) return null
    startsWalking(h)
    hiresEver = true
    hiresById.put(id, h)
    companionAppears(p)
    journal.note(owner, s"walks with a hired ${kind.displayName} in place $place, " +
      s"${Hireling.leftMs(until, GameClock.now()) / 60000} minutes of hire left, from (${spot.getX},${spot.getY})")
    h
  }

  /** `owner` has arrived carrying `carried` (through a gate or a door, or moved with their zone): whoever walked
    * with them for hire comes too, each beside where they stand, in the place they had (or the first free if
    * theirs is someone's), with what was left of their hire and the health they carried, safe as long as they
    * are. Before anyone sees any of them. */
  private[game] def hireArrives(owner: Player, carried: Carried): Unit = {
    if (carried == null || carried.hires.isEmpty || !persistent) return
    val at = owner.getPosition
    val now = GameClock.now()
    hireLock.synchronized {
      val party = parties.computeIfAbsent(owner.getId, newParty)
      carried.hires.foreach { c =>
        if (c.ms > 0L && c.look >= 0 && CharacterDef.isKnown(c.look.toByte)) {
          val place = if (Hireling.isPlace(c.place) && party.places.get(c.place) == null) c.place else party.freePlace
          if (place >= 0)
            hireBegins(owner, party, place, CharacterDef.get(c.look.toByte), at.getX, at.getY, now + Math.min(c.ms, Hireling.ForMs),
              c.health, owner.getSafeUntil)
        }
      }
    }
  }

  /** `owner` has arrived carrying `carried` and been sent the world (Arrivals.arrive): if they carried anyone for
    * hire, told every place of their party as it stands here (HIRELING, SYNC: the id each goes by in this zone,
    * or nobody), so none of their client's is left without one. */
  private[game] def tellHireOnArrival(owner: Player, carried: Carried): Unit = {
    if (carried == null || carried.hires.isEmpty || !persistent) return
    val party = parties.get(owner.getId)
    var i = 0
    while (i < Hireling.MostAtOnce) {
      val h = if (party == null) null else party.places.get(i)
      if (h != null && !h.gone) tellHire(owner, h, HireChange.SYNC) else tellNobody(owner, i, HireChange.SYNC)
      i += 1
    }
  }

  /** What `owner` carries of their hires through a gate: each one walking with them, alive, with time left, by
    * place: the look, how long is left and their health. Whoever is down with their dead hirer has crossed with
    * nobody: the dead don't cross. */
  private[server] def hiresCarried(owner: UUID): Seq[CarriedHire] = {
    val party = parties.get(owner)
    if (party == null) return Nil
    val now = GameClock.now()
    (0 until Hireling.MostAtOnce).flatMap { i =>
      val h = party.places.get(i)
      val left = if (h == null) 0L else Hireling.leftMs(h.until, now)
      if (h == null || !h.walking || h.player.isDead || left <= 0L) None
      else Some(CarriedHire(i, h.kind.id.id & 0xFF, left, h.player.getHealth))
    }
  }

  /** `owner` is out of this world (they left it, went through a gate or a door, or were moved with their zone):
    * whoever walked with them for hire goes with them, out of it as a leaver is, and their party is no more. */
  private[game] def dismissHireOf(owner: UUID, why: String = "their hirer left"): Unit = {
    val party = parties.remove(owner)
    if (party == null) return
    var i = 0
    while (i < Hireling.MostAtOnce) {
      val h = party.places.get(i)
      if (h != null) dismissHire(h, why)
      i += 1
    }
  }

  /** The hire is over (the hour up, or let go): their hirer told why, and they are gone. */
  private def hireOver(h: HireState, owner: Player, change: Byte, why: String): Unit = {
    tellHire(owner, h, change)
    journal.note(owner, s"the hire of their ${h.kind.displayName} is over: $why")
    dismissHire(h, why)
  }

  /** Out of the world, once (Companions.companionGone), their place free. */
  private def dismissHire(h: HireState, why: String): Unit = {
    val first = companionGone(h) {
      h.party.places.compareAndSet(h.place, h, null)
      hiresById.remove(h.player.getId, h)
    }
    if (!first) return
    val owner = registry.get(h.owner)
    if (owner != null) journal.note(owner, s"their hired ${h.kind.displayName} is gone: $why")
  }

  /** Everyone's, as the world stops. */
  private[game] def forgetHires(): Unit = {
    parties.clear()
    hiresById.clear()
  }

  // ── Falling, and coming back ───────────────────────────────────────────

  /**
   * A hireling has been killed (Lives.recordKill: a mob's blow, a player's, another hireling's, a burn's bite):
   * the hire is over, and their place free at once. Everyone who saw is told they died, and where, by the KILL a
   * mob's death is told by; their hirer is told (HIRELING, FELL), and they lie where they fell a moment before
   * they are gone. Nothing is scored, and nothing drops.
   */
  private[game] def hireFell(killerId: UUID, victim: Player): Unit = {
    if (victim == null) return
    val h = hiresById.get(victim.getId)
    if (h == null || h.gone || h.down || h.fellAt != 0L) return
    h.fellAt = GameClock.now()
    h.party.places.compareAndSet(h.place, h, null)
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
    val owner = registry.get(h.owner)
    if (owner != null) {
      val killer = if (killerId != null && !Mob.is(killerId)) registry.get(killerId) else null
      val by = if (killer != null) s", struck down by ${killer.getName} (${killer.getId.toString.substring(0, 8)})" else ""
      journal.note(owner, s"their hired ${h.kind.displayName} (place ${h.place}) fell at (${fell.getX},${fell.getY})$by: the hire is over")
      tellHire(owner, h, HireChange.FELL)
    }
  }

  /** `owner` has died: their whole party falls with them, to come back beside them as they come back. */
  private[game] def hireFallsWith(owner: UUID): Unit = {
    val party = parties.get(owner)
    if (party == null) return
    var i = 0
    while (i < Hireling.MostAtOnce) { fallWith(party.places.get(i)); i += 1 }
  }

  /** `owner` is back (Lives.respawn): whoever fell with them is back beside them, whole. */
  private[game] def hireBackWith(owner: Player): Unit = {
    val party = parties.get(owner.getId)
    if (party == null) return
    var i = 0
    while (i < Hireling.MostAtOnce) { backWith(party.places.get(i)); i += 1 }
  }

  /** Where the hireling `id`, fallen with their hirer, comes back (Lives.respawn): beside their hirer. Null for
    * anyone who is no hireling of this world. */
  private[server] def hireHomeFor(id: UUID): Position = {
    if (!Hireling.is(id)) return null
    val h = hiresById.get(id)
    if (h == null) null else companionHome(h)
  }

  /** Has any of `owner`'s party taken or dealt damage so lately that a gate won't let their hirer through
    * (Crossing.FightMs)? A fight of theirs is their hirer's. */
  private[game] def partyInAFight(owner: UUID, now: Long): Boolean = {
    val party = parties.get(owner)
    if (party == null) return false
    var i = 0
    while (i < Hireling.MostAtOnce) { if (companionInAFight(party.places.get(i), now)) return true; i += 1 }
    false
  }

  // ── Who they are in a fight with ───────────────────────────────────────

  /** The party of `id`: theirs if they are one of a party, or the one they hire; null for neither. */
  private def partyOf(id: UUID): Party =
    if (Hireling.is(id)) { val h = hiresById.get(id); if (h == null) null else h.party } else parties.get(id)

  /**
   * A blow of `by`'s has landed on `victim` (ClientRegistry.struck, as Towns.blowLanded is told: any thread). A
   * mob striking any of a party or their hirer, or struck by their hirer, is in a fight with the whole party, and
   * one struck by one of them with that one, as with a traveller. And a player (or another player's hireling) who
   * strikes any of a party or their hirer, or whom their hirer strikes, is in a fight with the whole party; never
   * a town's people or a traveller, never one of the party or their hirer, and never anyone through a hireling's
   * own blows, which keep no quarrel going. Allocates nothing for a world with nobody hired.
   */
  private[game] def hireSawBlow(by: UUID, victim: Player, damage: Int): Unit = {
    if (parties.isEmpty || by == null || victim == null) return
    val struck = victim.getId
    if (by.equals(struck)) return
    val now = GameClock.now()
    if (isWorldMob(by)) {
      val mob = registry.get(by)
      if (mob != null) {
        val party = partyOf(struck)
        if (party != null) party.sawMob(mob, now)
        // ...and every fellow's of a party of players the struck is on the side of (Fellows)
        fellowsSawMob(sideOf(struck), mob, now)
      }
      return
    }
    if (isWorldMob(struck)) {
      if (Hireling.is(by)) { val h = hiresById.get(by); if (h != null) { h.foe = victim; h.foeAt = now } }
      else {
        val party = parties.get(by)
        if (party != null) party.sawMob(victim, now)
        fellowsSawMob(by, victim, now)
      }
      return
    }
    // Between players: a town's people and the travellers are nobody's quarrel, and nor are two of a party of players
    if (Townsfolk.is(by) || Townsfolk.is(struck) || Escort.is(by) || Escort.is(struck) || areFellows(by, struck)) return
    // Whoever struck one of a party or their hirer
    val hs = partyOf(struck)
    if (hs != null && !by.equals(hs.owner) && !hs.has(by)) hs.foes.put(by, java.lang.Long.valueOf(now))
    // ...or any of a party of players they are on the side of: every fellow's hirelings' (Fellows)
    fellowsQuarrelWith(sideOf(struck), by, now)
    // ...and whoever their hirer struck, or a fellow of their hirer's party of players
    if (!Hireling.is(by)) {
      val hb = parties.get(by)
      if (hb != null && !hb.has(struck)) hb.foes.put(struck, java.lang.Long.valueOf(now))
      fellowsQuarrelWith(by, struck, now)
    }
  }

  /** `foe` is in a fight with `side` (a player) or theirs: a quarrel of the hirelings of every other of their party of
    * players here (Fellows), a fight of one of them being every one's. Allocates nothing for a player in no party. */
  private def fellowsQuarrelWith(side: UUID, foe: UUID, now: Long): Unit = {
    val shown = if (side == null) null else partyHere(side)
    if (shown == null) return
    var i = 0
    while (i < shown.members.length) {
      val m = shown.members(i).id
      if (!m.equals(side)) {
        val hp = parties.get(m)
        if (hp != null && !foe.equals(m) && !hp.has(foe)) hp.foes.put(foe, java.lang.Long.valueOf(now))
      }
      i += 1
    }
  }

  /** `mob` is in a fight with `side` (a player) or theirs: every other of their party of players here has their
    * hirelings after it. */
  private def fellowsSawMob(side: UUID, mob: Player, now: Long): Unit = {
    val shown = if (side == null) null else partyHere(side)
    if (shown == null) return
    var i = 0
    while (i < shown.members.length) {
      val m = shown.members(i).id
      if (!m.equals(side)) { val hp = parties.get(m); if (hp != null) hp.sawMob(mob, now) }
      i += 1
    }
  }

  // ── The clock ──────────────────────────────────────────────────────────

  /** One pass on the mobs' clock (Companions.tickCompanions): a look round if one is due, then every step that
    * has fallen due. */
  private[game] def tickHires(now: Long, look: Boolean): Unit = {
    if (hiresById.isEmpty) return
    val it = hiresById.values().iterator()
    while (it.hasNext) {
      val h = it.next()
      if (!h.gone && look) thinkOfHire(h, now)
      if (!h.gone) takeCompanionSteps(h, now)
    }
  }

  private def thinkOfHire(h: HireState, now: Long): Unit = {
    val p = h.player
    val owner = registry.get(h.owner)
    if (owner == null) { dismissHire(h, "their hirer is gone"); return }
    if (h.fellAt != 0L) { if (now - h.fellAt >= Hireling.FallenMs) dismissHire(h, "they fell"); return }
    // (A party let go of as its hirer left, a hire made in it as they went: nobody's)
    if (parties.get(h.owner) ne h.party) { dismissHire(h, "their party is no more"); return }
    if (now >= h.until) { hireOver(h, owner, HireChange.EXPIRED, "their hour is up"); return }
    forgetOldQuarrels(h.party, now)
    if (h.down || p.isDead || owner.isDead || owner.isCrossing) { standDown(h); return }

    val far = cellsFromOwner(h, owner)
    if (far > Hireling.CatchUpCells) { catchUp(h, owner); return }

    // Who they are after: the nearest in a fight with the party or their hirer, within their reach of their hirer
    val had = h.target
    if (had != null && !stillFoe(h, had, owner, now)) h.target = null
    beginLooking()
    val at = owner.getPosition
    val gx = at.getX
    val gy = at.getY
    forEachMobAfter(owner, p, gx, gy, Hireling.GuardCells, considerFoe(h, _))
    val f = h.foe
    if (f != null && now - h.foeAt < Hireling.EngagedMs && foeWithin(f, gx, gy, Hireling.GuardCells)) considerFoe(h, f)
    val foes = h.party.foes
    if (!foes.isEmpty) {
      val it = foes.entrySet().iterator()
      while (it.hasNext) {
        val e = it.next()
        if (now - e.getValue.longValue() < Hireling.FoeMs) {
          val q = registry.get(e.getKey)
          // (one who has joined their hirer's party since is no foe: Fellows)
          if (q != null && mayGoAfter(q) && !areFellows(h.owner, q.getId) && foeWithin(q, gx, gy, Hireling.GuardCells)) considerFoe(h, q)
        }
      }
    }
    engage(h, owner, had, nearestFound(), far, Hireling.AttackEveryMs, now)
  }

  /** Someone a hireling goes after: alive, not on their way out through a gate, and not an arrival still safe
    * (nothing strikes them, so nothing comes at them either). */
  private def mayGoAfter(q: Player): Boolean = !q.isDead && !q.isCrossing && !q.isSafe

  /** Is `m` still one for `h` to be after: alive, in the world as it was, within their reach of their hirer,
    * and in a fight with them, their party or their hirer (a mob after them or their hirer, or struck lately; a
    * player within Hireling.FoeMs)? */
  private def stillFoe(h: HireState, m: Player, owner: Player, now: Long): Boolean = {
    val at = owner.getPosition
    if (!foeWithin(m, at.getX, at.getY, Hireling.GuardCells)) return false
    if (isWorldMob(m.getId))
      mobAfter(m, owner, h.player) || ((h.foe eq m) && now - h.foeAt < Hireling.EngagedMs) || now - h.struckAt < Hireling.EngagedMs
    else mayGoAfter(m) && !areFellows(h.owner, m.getId) && inAFightWith(h.party, m.getId, now)
  }

  /** The quarrels nobody has kept up in Hireling.FoeMs are over: forgotten, so the table holds only fights. */
  private def forgetOldQuarrels(party: Party, now: Long): Unit = {
    if (party.foes.isEmpty) return
    val it = party.foes.entrySet().iterator()
    while (it.hasNext) {
      val e = it.next()
      if (now - e.getValue.longValue() >= Hireling.FoeMs) party.foes.remove(e.getKey, e.getValue)
    }
  }
}

private[server] object Hires {
  /** What `Hires.hire` says of a hire that was had: no `ShopRefusal`'s number. */
  final val Hired: Int = -1
}
