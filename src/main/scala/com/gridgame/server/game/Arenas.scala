package com.gridgame.server.game

import com.gridgame.common.{GameClock, WorldRegistry}
import com.gridgame.common.model.{Arena, Player, Tavern}
import com.gridgame.common.observability.{Attrs, Metrics}
import com.gridgame.common.protocol.{ArenaAction, ArenaPacket, CrossingWord, GoldPacket, GoldSource}

import java.util.UUID
import java.util.concurrent.ConcurrentHashMap

/** A request about a tavern's pit, as the zone sends it on to the central server, which keeps the pit: what was
  * asked (`ArenaAction`), its kind, side, odds and offer, and the gold taken from the player's purse for it (a stake,
  * or what they put up behind odds they offer; none for the rest). */
final case class ArenaAsk(act: Byte, kind: Int = 0, side: Int = 0, odds: Int = 0, offer: Int = 0, gold: Int = 0)

/**
 * A tavern's pit as its zone was last told it by the central server (cluster/ArenaDirector), to tell its players: its
 * phase, kind, who won (-1 nobody), the bout's map, how long its phase had left as it was told (`msLeft`), its number
 * (`version`), whether its bout can be watched, and its seats, offers and bets.
 */
final case class ArenaView(phase: Int, kind: Int, winner: Int, map: Int, msLeft: Int, version: Int, watchable: Boolean,
                           seats: Seq[ArenaView.Seat], offers: Seq[ArenaView.Offer], bets: Seq[ArenaView.Bet]) {
  /** As the packets that tell it (a STATE, a SEAT a seat, an OFFER_STATE an offer, a BET a bet, an END), numbered by
    * `seq`, its phase having `msLeftNow` left. */
  def packets(seq: () => Int, msLeftNow: Int): Seq[ArenaPacket] = {
    val head = ArenaPacket.state(seq(), phase, kind, winner, map, msLeftNow, version, seats.size, offers.size, bets.size,
      watchable)
    val body = seats.map(t => ArenaPacket.seat(seq(), t.player, t.seat, t.side, t.character, t.flags, t.name)) ++
      offers.map(o => ArenaPacket.offerState(seq(), o.layer, o.id, o.side, o.odds, o.withdrawn, o.posted, o.left, o.matched,
        o.name)) ++
      bets.map(b => ArenaPacket.bet(seq(), b.backer, b.offer, b.stake, b.profit, b.name))
    (head +: body) :+ ArenaPacket.end(seq(), version)
  }
}

object ArenaView {
  final case class Seat(player: UUID, seat: Int, side: Int, character: Byte, flags: Int, name: String)
  final case class Offer(id: Int, layer: UUID, side: Int, odds: Int, withdrawn: Boolean, posted: Int, left: Int,
                         matched: Int, name: String)
  final case class Bet(backer: UUID, offer: Int, stake: Int, profit: Int, name: String)
}

/**
 * The pit of a town's tavern, as the tavern's zone plays its part in it (the MMO's: design/mmo.md, *The tavern's
 * pit*). The pit itself is the central server's (cluster/ArenaDirector), which keeps one a tavern whichever copy of it
 * its players are in, launches its bouts on match servers and pays out its book: this zone is where the tavern's
 * players are, so it is what they ask, what tells them, and what takes them out to a bout and lets them back.
 *
 *  - **A request** (ARENA, from `ClientHandler`) is held to the zone being a tavern's inside and the player alive and
 *    in it; a stake, or the gold behind odds offered, is **taken out of their purse here and now** (`Gold.payFor`: the
 *    gold there, under the purse's lock, the purse's word a PURSE that STAKED), so what is in the book is never in a
 *    purse a death would drop; and the request goes on to the central server (`ZoneRules.arena`), which judges it
 *    against the pit and answers with a WORD: put on the book, or refused, any gold taken given back with it.
 *  - **The pit as it stands** (`tellArena`: a STATE, a SEAT a seat, an OFFER_STATE an offer, a BET a bet, an END),
 *    from the central server as it changes: kept, and sent to everyone in the tavern as it is and to whoever arrives
 *    (`arenaArrives`). By TCP, to all of the room (no range: it is a room).
 *  - **The book's word to one player** (`arenaWord`), with any gold it pays them (into their purse: a PURSE from the
 *    BOOK), wherever in the world they are: whether they were here to be told.
 *  - **To a bout** (`toArena`): a fighter as the betting closes, a watcher as they ask, taken out of the tavern as
 *    through a door to it (what they carry taken, out as a leaver, their client told: CROSSING TO_THE_ARENA, the cut)
 *    and the central server told what they carry (`ZoneRules.arenaGone`), which holds it while they are away and
 *    sends them back into the tavern with it. The dead go once they are back (`arenaSweep`, every second).
 *
 * No clock of its own; nothing per tick. A match that is no world, or a world that is no tavern, takes no request.
 */
trait Arenas { this: GameInstance =>
  // The pit as the central server last told it, to send whoever arrives, and when it was told (GameClock)
  @volatile private var arenaShown: ArenaView = _
  @volatile private var arenaShownAt = 0L
  // Whoever the central server wants out to a bout who couldn't go yet (dead): their role, and since when
  private val toArenaLater = new ConcurrentHashMap[UUID, java.lang.Long]()
  private val toArenaRole = new ConcurrentHashMap[UUID, java.lang.Byte]()

  /** The tavern this world is, by its zone's name ("citadel_tavern"), or null: a match, a zone that is no tavern's
    * inside, or a world no central server keeps a pit for. */
  private[server] def tavernHere: String = {
    val z = zone
    val name = if (z == null) null else z.zoneName
    if (name != null && WorldRegistry.isMmoInterior(name) && WorldRegistry.mmoBuildingOf(name) == Tavern.Building) name
    else null
  }

  private def refuseArena(player: Player, why: Byte, what: String): Unit = {
    Metrics.validationFailed.add(1L, Attrs.VfArena)
    journal.refused(player, s"pit: $what refused (${Arena.Refusal.nameOf(why)})")
    try outbox.sendRaw(ArenaPacket.refused(outbox.nextSeq(), player.getId, why).serialize(), true, player)
    catch { case _: Exception => }
  }

  private[game] def arenaRequest(player: Player, packet: ArenaPacket): Unit = {
    if (!persistent) return
    val action = packet.getAction
    val what = ArenaAction.nameOf(action)
    // Leaving a bout is the bout's match server's to hear (MatchServer): in a tavern there is none to leave
    if (action == ArenaAction.LEAVE || !ArenaAction.isRequest(action)) return
    val tavern = tavernHere
    val z = zone
    if (tavern == null || z == null) return refuseArena(player, Arena.Refusal.NotHere, what)
    if (player.isDead) return refuseArena(player, Arena.Refusal.Dead, what)
    if (player.isCrossing) return refuseArena(player, Arena.Refusal.Away, what)
    val ask = action match {
      case ArenaAction.POST => ArenaAsk(action, kind = packet.getKind)
      case ArenaAction.JOIN => ArenaAsk(action, side = packet.getSide)
      case ArenaAction.OFFER => ArenaAsk(action, side = packet.getSide, odds = packet.getOdds, gold = packet.getGold)
      case ArenaAction.BACK => ArenaAsk(action, offer = packet.getOffer, gold = packet.getGold)
      case ArenaAction.WITHDRAW => ArenaAsk(action, offer = packet.getOffer)
      case _ => ArenaAsk(action)
    }
    if (action == ArenaAction.POST && !Arena.isKind(ask.kind)) return refuseArena(player, Arena.Refusal.NoKind, what)
    // A stake, or the gold behind odds: within the book's bounds, and out of the purse before anything else
    if (action == ArenaAction.OFFER || action == ArenaAction.BACK) {
      if (ask.gold < Arena.LeastStake || ask.gold > Arena.MostStake) return refuseArena(player, Arena.Refusal.Stake, what)
      if (action == ArenaAction.OFFER && !Arena.isOdds(ask.odds)) return refuseArena(player, Arena.Refusal.BadOdds, what)
      val at = player.getPosition
      val paid = payFor(player, ask.gold, true) { left =>
        GoldPacket.purse(outbox.nextSeq(), player.getId, left, ask.gold, GoldSource.STAKED, at.getX, at.getY)
      }
      if (paid != Gold.Paid) return refuseArena(player, Arena.Refusal.Poor, what)
      journal.note(player, s"pit: put ${ask.gold} gold into the book of $tavern ($what${if (action == ArenaAction.OFFER)
        s" ${Arena.Ladder(ask.odds)} on side ${ask.side}" else s" offer #${ask.offer}"})")
    }
    if (!z.arena(player, tavern, ask)) {
      // No central server to keep the pit (a world played alone): nothing taken stays taken
      if (ask.gold > 0) earn(player, ask.gold, GoldSource.BOOK, player.getPosition.getX, player.getPosition.getY)
      refuseArena(player, Arena.Refusal.NotHere, what)
    }
  }

  /** The pit as the central server last told it, or null. */
  def arenaView: ArenaView = arenaShown

  /** The pit as it stands, from the central server: kept for whoever arrives, and told everyone in the tavern now (a
    * STATE, a SEAT a seat, an OFFER_STATE an offer, a BET a bet, an END: the client takes the whole of it at END). By
    * TCP, to all the room: a tavern is a room, and nobody in it is out of its sight. */
  def tellArena(view: ArenaView): Unit = {
    arenaShown = view
    arenaShownAt = GameClock.now()
    val datas = view.packets(() => outbox.nextSeq(), view.msLeft).map(_.serialize())
    registry.forEachPlayer { p =>
      if (p.getTcpChannel != null && !p.isCrossing) datas.foreach(d => try outbox.sendRaw(d, true, p) catch { case _: Exception => })
    }
  }

  /** An arrival is told the pit as it stands, if this world is a tavern with one, its phase's time worked out anew. */
  private[game] def arenaArrives(player: Player): Unit = {
    val view = arenaShown
    if (view != null && player.getTcpChannel != null) {
      val left = Math.max(0L, view.msLeft - (GameClock.now() - arenaShownAt)).toInt
      view.packets(() => outbox.nextSeq(), left).foreach(p => try outbox.sendRaw(p.serialize(), true, player) catch { case _: Exception => })
    }
  }

  /**
   * The book's word to `playerId` (`word`, a WORD) and the gold it pays them (`gold`, 0 for none), if they are in
   * this world: the gold into their purse (a PURSE from the BOOK, where they stand), then the word. Whether they were
   * here to have it: if not, the central server sends it on to wherever they are now.
   */
  def arenaWord(playerId: UUID, word: ArenaPacket, gold: Int): Boolean = {
    val p = registry.get(playerId)
    if (p == null || p.isCrossing) return false
    if (gold > 0) {
      earn(p, gold, GoldSource.BOOK, p.getPosition.getX, p.getPosition.getY)
      journal.note(p, s"pit: the book paid them $gold gold (${Arena.Word.nameOf(word.getWord)})")
    }
    if (word != null) try outbox.sendRaw(word.serialize(), true, p) catch { case _: Exception => }
    true
  }

  /**
   * `playerId` goes to a bout of this tavern's pit, to fight it or watch it (`role`: ArenaRole), as the central server
   * says: out of this world as through a door to it, carrying everything, their client told (CROSSING TO_THE_ARENA,
   * the cut), and the central server told what they carry (`ZoneRules.arenaGone`). Dead, they go once they are back
   * (`arenaSweep`). What came of it: [[Arenas.Went]], [[Arenas.Later]] (dead: soon), or [[Arenas.NotHere]].
   */
  def toArena(playerId: UUID, role: Byte): Int = {
    val z = zone
    val p = registry.get(playerId)
    if (z == null || p == null || p.isCrossing) return Arenas.NotHere
    if (p.isDead) {
      toArenaLater.putIfAbsent(playerId, java.lang.Long.valueOf(GameClock.now()))
      toArenaRole.put(playerId, java.lang.Byte.valueOf(role))
      return Arenas.Later
    }
    if (!p.startCrossing()) return Arenas.NotHere
    toArenaLater.remove(playerId)
    toArenaRole.remove(playerId)
    val carried = carry(p, GameClock.now())
    journal.note(p, s"went to a bout of the pit (${if (role == Arenas.Watcher) "to watch" else "to fight"}), carrying $carried")
    handler.removePlayer(playerId, s"went to a bout of the pit")
    val here = WorldRegistry.mmoZoneIndex(tavernHere)
    try outbox.sendRaw(crossingPacket(playerId, CrossingWord.TO_THE_ARENA, if (here >= 0) tavernHere else null).serialize(), true, p)
    catch { case _: Exception => }
    z.arenaGone(p, carried, role)
    Arenas.Went
  }

  /** Nobody waits to go to a bout any more (the central server says the one asked for is off). */
  def arenaCalledOff(playerId: UUID): Unit = { toArenaLater.remove(playerId); toArenaRole.remove(playerId) }

  /** Every second (the zone server's sweep): whoever was to go to a bout dead and is back now goes; whoever has waited
    * past `Arena.StartingMs` is let be (the central server has given up on them). */
  def arenaSweep(): Unit = if (!toArenaLater.isEmpty) {
    val now = GameClock.now()
    toArenaLater.forEach { (id, since) =>
      val p = registry.get(id)
      if (p == null || now - since.longValue > Arena.StartingMs) { toArenaLater.remove(id); toArenaRole.remove(id) }
      else if (!p.isDead) {
        val role = toArenaRole.get(id)
        toArena(id, if (role != null) role.byteValue else Arenas.Fighter)
      }
    }
  }
}

object Arenas {
  /** Who goes to a bout: one of its fighters, or a watcher of it. */
  final val Fighter: Byte = 0
  final val Watcher: Byte = 1

  /** What came of taking someone to a bout. */
  final val Went = 0
  final val Later = 1
  final val NotHere = 2
}
