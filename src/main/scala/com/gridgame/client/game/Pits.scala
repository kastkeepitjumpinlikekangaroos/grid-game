package com.gridgame.client.game

import com.gridgame.client.i18n.Messages
import com.gridgame.common.WorldRegistry
import com.gridgame.common.model.{Arena => Pit, Mob, Player, PlayerResult, ScoreEntry, Tavern}
import com.gridgame.common.protocol.{ArenaAction, ArenaPacket}

import java.util.UUID
import java.util.concurrent.{Executors, TimeUnit}
import scala.collection.mutable.ArrayBuffer

/**
 * A tavern's pit as its zone last told us (an END: design/mmo.md, *The tavern's pit*): its phase, its kind of bout,
 * who won (-1 nobody), the bout's map, when its phase ends (System.currentTimeMillis), the state's number, whether its
 * bout can be watched, and its seats, offers and bets. Replaced whole as it changes, so a frame reads one pit.
 */
final class ArenaShown(val phase: Int, val kind: Int, val winner: Int, val map: Int, val endsAtMs: Long, val version: Int,
                       val watchable: Boolean, val seats: IndexedSeq[ArenaShown.Seat], val offers: IndexedSeq[ArenaShown.Offer],
                       val bets: IndexedSeq[ArenaShown.Bet]) {
  def isIdle: Boolean = phase == Pit.Idle

  /** The seat `id` is in, or null. */
  def seatOf(id: UUID): ArenaShown.Seat = {
    var i = 0
    while (i < seats.size) { if (seats(i).player.equals(id)) return seats(i); i += 1 }
    null
  }

  def sideOf(id: UUID): Int = { val s = seatOf(id); if (s == null) -1 else s.side }

  /** Who posted it, or null. */
  def challenger: ArenaShown.Seat = seats.find(_.challenger).orNull

  /** The sides there are to win: every side someone sits on. */
  def sides: IndexedSeq[Int] = seats.map(_.side).distinct.sorted

  /** Whether anyone is seated on `side`, and the lowest side anyone is (-1 with nobody), as [[sides]] says
    * but making nothing: the pit's card asks every frame it is up. */
  def hasSide(side: Int): Boolean = {
    var i = 0
    while (i < seats.size) { if (seats(i).side == side) return true; i += 1 }
    false
  }
  def lowestSide: Int = {
    var lo = -1
    var i = 0
    while (i < seats.size) { val s = seats(i).side; if (lo < 0 || s < lo) lo = s; i += 1 }
    lo
  }

  /** Offer `id`, or null (a loop: the card asks for each of its rows every frame it is up). */
  def offerOf(id: Int): ArenaShown.Offer = {
    var i = 0
    while (i < offers.size) { if (offers(i).id == id) return offers(i); i += 1 }
    null
  }

  /** How long its phase has left at `nowMs`. */
  def msLeft(nowMs: Long): Long = Math.max(0L, endsAtMs - nowMs)

  /** How many seats a side has free: a duel's or a free-for-all's any free seat, three a side's that team's. */
  def freeSeats(side: Int): Int =
    if (kind == Pit.Teams) {
      // (Pit.seatsOfSide's seats, counted in a loop: the card asks every frame it is up)
      var free = 0
      var s = side * 3
      while (s < side * 3 + 3) {
        var taken = false
        var i = 0
        while (i < seats.size && !taken) { taken = seats(i).seat == s; i += 1 }
        if (!taken) free += 1
        s += 1
      }
      free
    } else Pit.seatsOf(kind) - seats.size

  /** What a side is called: three a side's team ("Blue", "Red"), else the fighter on it. */
  def sideName(side: Int): String =
    if (kind == Pit.Teams) Messages.t(if (side == 0) "Blue" else "Red")
    else seats.find(_.side == side).map(_.name).getOrElse("?")

  /** The bets `id` made, and the offers they made. */
  def betsOf(id: UUID): IndexedSeq[ArenaShown.Bet] = bets.filter(_.backer.equals(id))
  def offersOf(id: UUID): IndexedSeq[ArenaShown.Offer] = offers.filter(_.layer.equals(id))
}

object ArenaShown {
  final class Seat(val player: UUID, val seat: Int, val side: Int, val character: Byte, val flags: Int, val name: String) {
    def challenger: Boolean = (flags & ArenaPacket.Challenger) != 0
    def inTheBout: Boolean = (flags & ArenaPacket.InTheBout) != 0
    def goneFromIt: Boolean = (flags & ArenaPacket.GoneFromIt) != 0
  }

  final class Offer(val id: Int, val layer: UUID, val side: Int, val odds: Int, val withdrawn: Boolean, val posted: Int,
                    val left: Int, val matched: Int, val name: String) {
    /** The most a backer may stake on it now. */
    def coverable: Int = if (withdrawn) 0 else Pit.coveredBy(left, odds)
  }

  final class Bet(val backer: UUID, val offer: Int, val stake: Int, val profit: Int, val name: String)

  val Idle = new ArenaShown(Pit.Idle, 0, -1, 0, 0L, 0, false, IndexedSeq.empty, IndexedSeq.empty, IndexedSeq.empty)
}

/**
 * A trip out of a tavern to a bout of its pit and back (design/mmo.md, *The tavern's pit*), to fight it (`role`
 * `Fighter`) or watch it (`Watcher`): from the tavern's cut (CROSSING TO_THE_ARENA) until we are back in the world (the
 * tavern's GAME_STARTING after the central server's CROSSING FROM_THE_ARENA). `inBout` from the bout's own
 * GAME_STARTING; `over` once its scores are told (its SCORE_END); `leaving` once we asked out of it; `returning` once
 * the central server said we go back.
 */
final class ArenaTrip(val role: Byte, val tavern: String) {
  val startedNs: Long = System.nanoTime()
  @volatile var inBout = false
  @volatile var over = false
  @volatile var overAtMs = 0L
  @volatile var leaving = false
  @volatile var returning = false
  // Who won, in words, and the scoreboard's size they were made for (the render thread's: Pits.boutWinnerWords)
  private[game] var winnerWords: String = _
  private[game] var winnerWordsFor = -1
  def watching: Boolean = role == Pits.Watcher
}

/**
 * A tavern's pit, as the client keeps it (design/mmo.md, *The tavern's pit*): **the pit as its zone last told us**
 * (`arena`, an `ArenaShown`: a STATE, a SEAT a seat, an OFFER_STATE an offer, a BET a bet, taken whole at its END),
 * **the book's word to us** (`arenaNotice`, a WORD: put on the book, refused and why, what came back, won or lost), and
 * **asking** (a challenge posted, a seat taken or given up, the seats fixed, odds offered, an offer backed or taken
 * off, the bout watched: an ARENA to the zone's server, `goesToMatch`; nothing sent that we know it would refuse for
 * want of gold or of being in a tavern, the HUD saying why).
 *
 * **A trip to a bout and back** (`arenaTrip`): the tavern's cut (CROSSING TO_THE_ARENA: everything of the tavern
 * forgotten as through a door, the frame fading through "The Pit"), the bout's MATCH_ASSIGN connected to as a
 * crossing's (MatchConnection), its GAME_STARTING a match's (we are out of the world's ways while it lasts:
 * `isMmoMode` false, so it has its clock, its opening and its scoreboard), its end shown in the match's window rather
 * than the menus (`boutOver`), the central server's CROSSING FROM_THE_ARENA the cut of the bout, and the tavern's
 * GAME_STARTING the world again (`isMmoMode` true) with what we carried. **Watching**, we have no player in the bout:
 * the camera is on a fighter (`watched`, cycled by `watchNext`), nothing we press does anything but that and leaving.
 * Should nothing come of a trip in `Pits.TripTimeoutMs`, we go back into the world at the hub.
 */
trait Pits { this: GameClient =>
  @volatile var arena: ArenaShown = ArenaShown.Idle
  /** What the HUD says of the book's last word to us, for a moment. Null for none. */
  @volatile var arenaNotice: Pits.Notice = _
  /** A trip to a bout under way, or null. */
  @volatile var arenaTrip: ArenaTrip = _
  /** Whom a watcher's camera is on, or null (the first fighter there is). */
  @volatile var watched: UUID = _
  /** A count that moves with every change of the pit or the notice: what a painter makes its words by. */
  @volatile var arenaVersion: Int = 0

  // A state being told, STATE to END (the packet thread's alone)
  private var head: ArenaPacket = _
  private val seatsTold = ArrayBuffer.empty[ArenaShown.Seat]
  private val offersTold = ArrayBuffer.empty[ArenaShown.Offer]
  private val betsTold = ArrayBuffer.empty[ArenaShown.Bet]

  /** Are we in a tavern of the MMO's world (in it, not on our way to or from a bout)? */
  def inTavern: Boolean = {
    val z = zoneHere
    isMmoMode && arenaTrip == null && z != null && WorldRegistry.isMmoInterior(z) &&
      WorldRegistry.mmoBuildingOf(z) == Tavern.Building
  }

  /** Are we at a bout, fighting it or watching it? */
  def inBout: Boolean = { val t = arenaTrip; t != null && t.inBout }

  /** Are we watching a bout (no player of ours in it)? */
  def isWatching: Boolean = { val t = arenaTrip; t != null && t.inBout && t.watching }

  private[game] def handleArena(p: ArenaPacket): Unit = p.getAction match {
    case ArenaAction.STATE =>
      head = p
      seatsTold.clear(); offersTold.clear(); betsTold.clear()
    case ArenaAction.SEAT if head != null =>
      seatsTold += new ArenaShown.Seat(p.getPlayerId, p.getSeat, p.getSide, p.getCharacter, p.getFlags, p.getName)
    case ArenaAction.OFFER_STATE if head != null =>
      offersTold += new ArenaShown.Offer(p.getOffer, p.getPlayerId, p.getSide, p.getOdds, (p.getFlags & 1) != 0,
        p.getPosted, p.getLeft, p.getMatched, p.getName)
    case ArenaAction.BET if head != null =>
      betsTold += new ArenaShown.Bet(p.getPlayerId, p.getOffer, p.getStake, p.getProfit, p.getName)
    case ArenaAction.END =>
      val h = head
      head = null
      if (h != null && h.getVersion == p.getVersion) {
        arena = new ArenaShown(h.getPhase, h.getKind, h.getWinner, h.getMap, System.currentTimeMillis() + h.getMsLeft,
          h.getVersion, h.isWatchable, seatsTold.toIndexedSeq, offersTold.toIndexedSeq, betsTold.toIndexedSeq)
        arenaVersion += 1
      }
    case ArenaAction.WORD =>
      if (p.getPlayerId.equals(localPlayerId)) {
        arenaNotice = new Pits.Notice(p.getWord, p.getWhy, p.getSide, p.getOdds, p.getGold, p.getNet, p.getName,
          System.currentTimeMillis())
        arenaVersion += 1
      }
    case _ =>
  }

  /** What the HUD says, by us, for a moment: a request we know would be refused. */
  private def refuseHere(why: Byte): Unit = {
    arenaNotice = new Pits.Notice(Pit.Word.Refused, why, 0, 0, 0, 0, "", System.currentTimeMillis())
    arenaVersion += 1
  }

  /** An ARENA to the zone's server, if we are in a tavern (the HUD saying why not otherwise). */
  private def ask(p: ArenaPacket): Boolean =
    if (!inTavern) { refuseHere(Pit.Refusal.NotHere); false }
    else if (getIsDead) { refuseHere(Pit.Refusal.Dead); false }
    else { send(p); true }

  private def seq: Int = sequenceNumber.getAndIncrement()

  /** Challenge the room to a bout of `kind` (one at a time a tavern). */
  def postChallenge(kind: Int): Boolean = ask(ArenaPacket.post(seq, localPlayerId, kind))
  /** Take a seat in the challenge, on `side` (three a side's team: a duel or a free-for-all seats us anywhere). */
  def joinChallenge(side: Int): Boolean = ask(ArenaPacket.join(seq, localPlayerId, side))
  /** Give up our seat (ours as challenger calls it off). */
  def giveUpSeat(): Boolean = ask(ArenaPacket.unseat(seq, localPlayerId))
  /** Call our challenge off. */
  def callOffChallenge(): Boolean = ask(ArenaPacket.callOff(seq, localPlayerId))
  /** Fix our free-for-all's seats, three or more taken, and open the book. */
  def beginBrawl(): Boolean = ask(ArenaPacket.begin(seq, localPlayerId))

  /** Offer odds `odds` (their place on the ladder) on `side`, putting up `gold`: nothing sent without the gold. */
  def offerOdds(side: Int, odds: Int, gold: Int): Boolean =
    if (gold > this.gold) { refuseHere(Pit.Refusal.Poor); false }
    else ask(ArenaPacket.offer(seq, localPlayerId, side, odds, gold))

  /** Back offer `offer` with `stake`: nothing sent without the gold. */
  def backOffer(offer: Int, stake: Int): Boolean =
    if (stake > this.gold) { refuseHere(Pit.Refusal.Poor); false }
    else ask(ArenaPacket.back(seq, localPlayerId, offer, stake))

  /** Take our offer `offer` off the book: what nobody backed of it comes back. */
  def withdrawOffer(offer: Int): Boolean = ask(ArenaPacket.withdraw(seq, localPlayerId, offer))

  /** Go to watch the bout being fought. */
  def watchBout(): Boolean = ask(ArenaPacket.watch(seq, localPlayerId))

  /** Out of the bout we fight (a forfeit) or watch, and back to the tavern, which the central server sends us to: to
    * the bout's match server, and from now on nothing of the bout is taken (its cut). */
  def leaveBout(): Unit = {
    val t = arenaTrip
    if (t == null || !t.inBout || t.leaving) return
    t.leaving = true
    send(ArenaPacket.leave(seq, localPlayerId))
    cutTheMatch()
  }

  // ── A trip to a bout ───────────────────────────────────────────────────────

  /** The tavern's cut, out to a bout of its pit (CROSSING TO_THE_ARENA): to fight it if we sit in it, else to watch.
    * Everything of the tavern forgotten as through a door, the frame fading through the pit's name. */
  private[game] def arenaTripBegins(tavern: String): Unit = {
    val role = if (arena.seatOf(localPlayerId) != null) Pits.Fighter else Pits.Watcher
    val trip = new ArenaTrip(role, tavern)
    arenaTrip = trip
    watched = null
    zoneChanging(tavern, title = Messages.t("The Pit"), timeoutMs = 0L)
    tripWatchdog(trip)
  }

  /** Nothing come of a trip in its time (no bout, no way back): back into the world at the hub, as a crossing that
    * came to nothing does. */
  private def tripWatchdog(trip: ArenaTrip): Unit =
    Pits.watchdog.schedule(new Runnable {
      def run(): Unit = if ((arenaTrip eq trip) && !trip.inBout) {
        System.err.println("GameClient: a trip to a bout came to nothing: going in again at the hub")
        arenaTrip = null
        isMmoMode = true
        lostOnTheWay()
      }
    }, Pits.TripTimeoutMs, TimeUnit.MILLISECONDS)

  /**
   * A GAME_STARTING heard: the bout's, on a trip to it (we are out of the world's ways while it lasts: it is a match),
   * or the tavern's on our way back (the world's again). False if no trip of ours is the reason for it.
   */
  private[game] def arenaGameStarting(): Unit = {
    val t = arenaTrip
    if (t == null) return
    if (t.returning || t.inBout) {
      // Back in the world, carrying what we had (the tavern sends all of it)
      arenaTrip = null
      watched = null
      isMmoMode = true
    } else {
      t.inBout = true
      isMmoMode = false
      // Out of the bout as soon as it says so, never waiting on it longer than a bout is
      Pits.watchdog.schedule(new Runnable {
        def run(): Unit = if ((arenaTrip eq t) && !t.returning) {
          System.err.println("GameClient: no way back from a bout came: going in again at the hub")
          arenaTrip = null
          isMmoMode = true
          lostOnTheWay()
        }
      }, Pit.MostAwayMs, TimeUnit.MILLISECONDS)
    }
  }

  /** The bout's scores have all been told (its SCORE_END): shown here, in the match's window, until we are sent back
    * to the tavern; never the menus' scoreboard. Whether this was a bout's. */
  private[game] def arenaBoutOver(): Boolean = {
    val t = arenaTrip
    if (t == null || !t.inBout) return false
    if (!t.over) { t.over = true; t.overAtMs = System.currentTimeMillis() }
    true
  }

  /** The central server says we go back into the tavern (CROSSING FROM_THE_ARENA): the bout's cut (nothing more of it
    * taken; its connection is let go as the tavern's lets us in), the frame fading through the tavern's name. */
  private[game] def arenaTripReturning(tavern: String): Unit = {
    val t = arenaTrip
    if (t == null) return
    t.returning = true
    cutTheMatch()
    zoneChange = new ZoneChangeState(tavern, System.nanoTime())
  }

  /** The bout's connection lost (its match server let us go after its scores, or went away): nothing to do but wait
    * for the central server to send us back. Whether a trip of ours was the reason. */
  private[game] def arenaConnectionLost(): Boolean = arenaTrip != null

  // ── Watching ───────────────────────────────────────────────────────────────

  /** Who a watcher's camera is on: `watched` while they are in the bout, else its first fighter there is (null: none
    * yet). Allocates nothing but the iterator. */
  def watchedPlayer: Player = {
    val w = watched
    val p = if (w != null) players.get(w) else null
    if (p != null) return p
    val it = players.values().iterator()
    while (it.hasNext) {
      val q = it.next()
      if (!Mob.is(q.getId)) { watched = q.getId; return q }
    }
    null
  }

  /** The camera on the next fighter (`step` 1) or the one before (-1), in the order of their ids. */
  def watchNext(step: Int): Unit = {
    val fighters = players.values().toArray(new Array[Player](0)).filter(p => !Mob.is(p.getId)).sortBy(_.getId)
    if (fighters.isEmpty) return
    val now = watchedPlayer
    val at = if (now == null) -1 else fighters.indexWhere(_.getId.equals(now.getId))
    watched = fighters(Math.floorMod(at + step, fighters.length)).getId
  }

  /**
   * Who won the bout just over, as the central server settles its book on it (`Arena.winnerOf`; design/mmo.md, *Who
   * won*): from its final standings (the scoreboard its end told) and who stayed in it. A fighter who left it, forfeiting
   * (or lost their connection to it, or never came), is no longer in the match (`players`): a side none of whose fighters
   * stayed has lost whatever its score, and the scoreboard, which still places a leaver, can have them first. An entry of
   * the side that won (a team's has its team id), or null for no winner (a draw). Made once a scoreboard, by the painter.
   */
  def boutWinner: ScoreEntry = {
    val entries = scoreboard.toArray(new Array[ScoreEntry](0)).toIndexedSeq
    if (entries.isEmpty) return null
    // A side a team (its team id), else each fighter their own (past the teams' ids)
    val sideOf = entries.zipWithIndex.map { case (e, i) => e.playerId -> (if (e.teamId != 0) e.teamId else 3 + i) }
    val kind = if (entries.exists(_.teamId != 0)) Pit.Teams else Pit.Brawl
    val stayed = (id: UUID) => id.equals(localPlayerId) || players.containsKey(id)
    val results = entries.map(e => PlayerResult(e.playerId, e.kills, e.deaths, e.rank, e.teamId.toByte))
    val side = Pit.winnerOf(kind, sideOf, stayed, results)
    if (side < 0) null
    else entries.find(e => sideOf.exists { case (id, s) => s == side && id.equals(e.playerId) && stayed(id) }).orNull
  }

  /**
   * What the HUD says of who won the bout just over (`boutWinner`): a fighter ("You won!", "Annika won!"), a team ("Blue
   * won!"), a draw, or that the fight is over with nobody on its scoreboard. Made once a trip, and again only as its
   * scoreboard changes size: the renderer, which lasts from bout to bout in the world's one window, kept them by the
   * scoreboard's size alone, and showed a second duel the first one's winner. The render thread's; allocates nothing
   * once made.
   */
  def boutWinnerWords: String = {
    val t = arenaTrip
    if (t == null) return ""
    val n = scoreboard.size()
    if (t.winnerWords == null || t.winnerWordsFor != n) {
      t.winnerWordsFor = n
      val w = boutWinner
      t.winnerWords =
        if (n == 0) Messages.t("The fight is over")
        else if (w == null) Messages.t("A draw: no winner")
        else if (w.teamId != 0) Messages.t("{0} won!", Messages.t(if (w.teamId == 1) "Blue" else "Red"))
        else {
          val p = findPlayer(w.playerId)
          Messages.t("{0} won!", if (w.playerId.equals(localPlayerId)) Messages.t("You") else if (p != null) p.getName else "?")
        }
    }
    t.winnerWords
  }

  /** The pit's state forgotten: out of the tavern (a door, a gate, a bout), a new world, the browser. */
  private[game] def forgetArena(): Unit = {
    head = null
    arena = ArenaShown.Idle
    arenaVersion += 1
  }

  /** And the trip, and the book's last word: the lobby browser. */
  private[game] def forgetArenaTrip(): Unit = {
    arenaTrip = null
    watched = null
    arenaNotice = null
  }
}

object Pits {
  /** Who goes to a bout: one of its fighters, or a watcher of it (server/game Arenas). */
  final val Fighter: Byte = 0
  final val Watcher: Byte = 1

  /** How long the HUD says the book's word. */
  val NoticeMs = 5000L

  /** How long a trip to a bout may take to reach it before we go back into the world at the hub: the fighters are
    * waited for (`ArenaDirector.OutMs`), a match server for room (30s), past that the central server sends everyone
    * back itself. */
  val TripTimeoutMs = 90000L

  // Each trip given up on if nothing has come of it in time
  private[game] val watchdog = Executors.newSingleThreadScheduledExecutor { r =>
    val t = new Thread(r, "ArenaTripWatch")
    t.setDaemon(true)
    t
  }

  /** The odds as the room reads them: "evens", "2/1". */
  def oddsText(odds: Int): String =
    if (!Pit.isOdds(odds)) "?" else { val o = Pit.Ladder(odds); if (o.num == o.den) Messages.t("evens") else s"${o.num}/${o.den}" }

  /** What a kind of bout is called. */
  def kindText(kind: Int): String = kind match {
    case Pit.Duel => Messages.t("1v1 Duel")
    case Pit.Teams => Messages.t("3v3")
    case _ => Messages.t("Free-for-all")
  }

  /** The book's word to us (a WORD): what happened, why (a refusal's), the side and odds it is about, the gold it
    * speaks of, what it came to, a name it names, and when we heard it (System.currentTimeMillis). */
  final class Notice(val word: Int, val why: Int, val side: Int, val odds: Int, val gold: Int, val net: Int,
                     val name: String, val atMs: Long) {
    /** Is it bad news (a refusal, a loss)? */
    def bad: Boolean = word == Pit.Word.Refused || word == Pit.Word.Lost

    def text(shown: ArenaShown): String = word match {
      case Pit.Word.Refused => refusalText(why)
      case Pit.Word.Offered => Messages.t("Offered {0} on {1}, {2} gold behind it", oddsText(odds), shown.sideName(side), gold.toString)
      case Pit.Word.Backed => Messages.t("Backed {0} for {1} gold, to win {2}", shown.sideName(side), gold.toString, net.toString)
      case Pit.Word.Withdrawn => Messages.t("Offer taken off: {0} gold back", gold.toString)
      case Pit.Word.Returned => Messages.t("Nobody backed {0} gold of your odds: back to you", gold.toString)
      case Pit.Word.Won => Messages.t("{0} won! The book paid you {1} gold (+{2})", name, gold.toString, net.toString)
      case Pit.Word.Lost => Messages.t("{0} won: you lost {1} gold", if (name.nonEmpty) name else "?", gold.toString)
      case Pit.Word.Void => Messages.t("No winner: {0} gold back to you", gold.toString)
      case Pit.Word.Even => Messages.t("{0} won: your bets came out even", name)
      case _ => ""
    }
  }

  /** Why a request about the pit was refused, as the HUD says it. */
  def refusalText(why: Int): String = why match {
    case Pit.Refusal.NotHere => Messages.t("The pit is in a tavern")
    case Pit.Refusal.Busy => Messages.t("One fight at a time: a challenge is on")
    case Pit.Refusal.NoChallenge => Messages.t("No challenge to join")
    case Pit.Refusal.Seated => Messages.t("You have a seat already")
    case Pit.Refusal.Full => Messages.t("No seat free on that side")
    case Pit.Refusal.NotSeated => Messages.t("You have no seat")
    case Pit.Refusal.NotYours => Messages.t("Only the challenger can do that")
    case Pit.Refusal.TooFew => Messages.t("Three fighters at least for a free-for-all")
    case Pit.Refusal.Closed => Messages.t("Not now: the book isn't open")
    case Pit.Refusal.Poor => Messages.t("Not enough gold")
    case Pit.Refusal.Stake => Messages.t("That stake won't do")
    case Pit.Refusal.BadOdds => Messages.t("No such odds")
    case Pit.Refusal.NoSide => Messages.t("Nobody fights for that side")
    case Pit.Refusal.Fighter => Messages.t("A fighter bets only on their own side")
    case Pit.Refusal.OwnOffer => Messages.t("You can't back your own odds")
    case Pit.Refusal.Gone => Messages.t("Nothing left of that offer")
    case Pit.Refusal.BookFull => Messages.t("The book is full")
    case Pit.Refusal.Dead => Messages.t("Not while you're dead")
    case Pit.Refusal.NoBout => Messages.t("No fight to watch")
    case Pit.Refusal.Away => Messages.t("Not now")
    case Pit.Refusal.NoKind => Messages.t("No such fight")
    case _ => Messages.t("Refused")
  }
}
