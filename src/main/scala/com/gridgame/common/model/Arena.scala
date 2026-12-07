package com.gridgame.common.model

import com.gridgame.common.WorldRegistry

import java.util.UUID
import scala.collection.mutable

/**
 * The pit of a town's tavern in the MMO's world (design/mmo.md, *The tavern's pit*): whoever is in the tavern
 * challenges the room to a bout (a duel, three a side, or a free-for-all), others take the seats, the room bets on
 * who wins, and the bout is fought as a match of the arenas on a match server while anyone else in the tavern may
 * watch it. One challenge at a time a tavern. The rules both ends keep: the kinds of bout and their seats, the
 * phases a challenge goes through and how long each lasts, the odds a player may offer, what a stake wins, who may
 * bet on what, and who won (the server's `ArenaDirector` holds everyone to them; the client offers only what they
 * allow and draws what they say).
 *
 * **The book is an exchange** (the owner's "players should be able to offer odds and bet on the outcome"): a
 * player **offers odds** on a side winning, from a ladder of them ([[Ladder]]), putting up gold for what they
 * would pay out (their liability), and anyone else **backs** an offer with a stake up to what it still covers. If
 * the side wins, the backer has their stake back and what the odds win them ([[profitOf]]) out of the offer's
 * gold; if not, whoever offered has the stake and their own gold back. A bout with no winner (a draw, everyone
 * gone, the match lost) gives everyone back what they put in. Gold never comes from nowhere: what is paid out is
 * what was put in ([[ArenaBook.settle]]).
 */
object Arena {
  // ── Kinds of bout ──────────────────────────────────────────────────────────

  /** One against one: a free-for-all of two, as the ranked duel is. */
  final val Duel: Byte = 0
  /** Three a side: a Teams match of three a team. */
  final val Teams: Byte = 1
  /** A free-for-all of three to six. */
  final val Brawl: Byte = 2

  def isKind(kind: Int): Boolean = kind >= Duel && kind <= Brawl

  /** What the code and the logs call a kind. */
  def kindName(kind: Int): String = kind match {
    case Duel => "duel"
    case Teams => "three a side"
    case Brawl => "free-for-all"
    case _ => "?"
  }

  /** How many seats a challenge of this kind has. */
  def seatsOf(kind: Int): Int = kind match {
    case Duel => 2
    case Teams => 6
    case _ => 6
  }

  /** How many must be seated before the betting can begin: every seat of a duel and of three a side, three of a
    * free-for-all's six (its challenger says when, or it begins by itself as the last seat is taken). */
  def fewestToBegin(kind: Int): Int = kind match {
    case Brawl => 3
    case k => seatsOf(k)
  }

  /** How many sides a bout of this kind has, which is how many ways it can be won: a duel's two fighters, three a
    * side's two teams, a free-for-all's every seat. */
  def sidesOf(kind: Int): Int = kind match {
    case Teams => 2
    case k => seatsOf(k)
  }

  /** The side a seat is on: a duel's and a free-for-all's seat is its own side; three a side's first three seats
    * are the first team's (Blue, the match's team 1) and the last three the second's (Red, team 2). */
  def sideOfSeat(kind: Int, seat: Int): Int = if (kind == Teams) seat / 3 else seat

  /** The seats of a side, in order. */
  def seatsOfSide(kind: Int, side: Int): Range =
    if (kind == Teams) (side * 3) until (side * 3 + 3) else side to side

  /** Is a bout of this kind won by one of two sides? Then laying odds on the other side is backing one's own. */
  def twoSided(kind: Int): Boolean = kind == Duel || kind == Teams

  /** How long its bout is played for, in minutes (a match's length: design/match-flow.md). */
  def minutesOf(kind: Int): Int = kind match {
    case Duel => 3
    case _ => 4
  }

  /** The match's mode: a free-for-all (0), or Teams (1). */
  def gameModeOf(kind: Int): Byte = if (kind == Teams) 1.toByte else 0.toByte

  /** A Teams match's size, for three a side. */
  def teamSizeOf(kind: Int): Int = 3

  /** The arenas' maps a bout of this kind may be fought on, one picked at random: the small ones, where two
    * fighters, or six, find one another (90 cells across or so; the Cell's 80 is for three a side, its middle a
    * wall between the halves). Each is a lobby's map, by its file (WorldRegistry). */
  def mapsOf(kind: Int): IndexedSeq[String] = kind match {
    case Duel => IndexedSeq("the_crucible.json", "the_crypt.json", "the_tomb.json")
    case Teams => IndexedSeq("the_cell.json", "the_snowglobe.json", "the_crucible.json")
    case _ => IndexedSeq("the_crucible.json", "the_crypt.json", "the_tomb.json", "the_snowglobe.json")
  }

  /** A lobby's map index for a bout of this kind, `pick` choosing among them (0 until n). */
  def mapIndexOf(kind: Int, pick: Int => Int): Int = {
    val maps = mapsOf(kind)
    val i = WorldRegistry.getIndex(maps(math.floorMod(pick(maps.size), maps.size)))
    if (i >= 0) i else 0
  }

  // ── Phases of a challenge ──────────────────────────────────────────────────

  /** Nothing on: anyone may challenge the room. */
  final val Idle = 0
  /** Posted: its seats being taken. */
  final val Gathering = 1
  /** Every seat it needs taken: the room offers odds and backs them, for [[BettingMs]]. */
  final val Betting = 2
  /** Bets closed: the fighters are on their way to the bout. */
  final val Starting = 3
  /** The bout is being fought (and may be watched). */
  final val Fighting = 4
  /** Over, the book paid out: who won is shown for [[SettledMs]], and a new challenge may be posted at once. */
  final val Settled = 5

  def phaseName(phase: Int): String = phase match {
    case Idle => "idle"
    case Gathering => "gathering"
    case Betting => "betting"
    case Starting => "starting"
    case Fighting => "fighting"
    case Settled => "settled"
    case _ => "?"
  }

  /** How long a challenge waits for its seats before it lapses. */
  final val GatherMs = 3L * 60 * 1000
  /** How long the book is open, once the seats are taken. */
  final val BettingMs = 60L * 1000
  /** How long the fighters have to be taken out of the tavern and the bout to be started on a match server before
    * it is called off (a dead fighter is taken once they are back, a match server waits for room). */
  final val StartingMs = 60L * 1000
  /** How long a bout's end is shown to whoever fought and watched it before they are back in the tavern. */
  final val ResultMs = 6000L
  /** How long a settled bout's result stays up, if nobody posts another. */
  final val SettledMs = 30L * 1000
  /** The longest anyone is away from the world at a bout, whatever happens to it: past it they are sent back to
    * the tavern by the zones' director itself. A bout is four minutes at the most. */
  final val MostAwayMs = 15L * 60 * 1000

  // ── Odds ───────────────────────────────────────────────────────────────────

  /** Odds of `num` to `den`: a backer staking `den` wins `num` (and has their stake back). */
  final case class Odds(num: Int, den: Int) {
    override def toString: String = if (num == den) "evens" else s"$num/$den"
  }

  /** The odds a player may offer, shortest first: a side the room thinks will win is offered short (1/4: a stake of
    * four wins one), one it doubts long (10/1: a stake of one wins ten). Each is its index on the wire. */
  val Ladder: IndexedSeq[Odds] = IndexedSeq(
    Odds(1, 4), Odds(1, 3), Odds(1, 2), Odds(4, 5), Odds(1, 1), Odds(6, 4), Odds(2, 1), Odds(5, 2), Odds(3, 1),
    Odds(4, 1), Odds(5, 1), Odds(8, 1), Odds(10, 1))

  /** The ladder's evens, where a card's chooser starts. */
  val Evens: Int = Ladder.indexOf(Odds(1, 1))

  def isOdds(index: Int): Boolean = index >= 0 && index < Ladder.size

  /** What a stake backing odds `odds` wins on top of itself, rounded down: a stake of 100 at 6/4 wins 150. */
  def profitOf(stake: Int, odds: Int): Int = {
    val o = Ladder(odds)
    ((stake.toLong * o.num) / o.den).toInt
  }

  /** The most a backer may stake at odds `odds` against `liability` of an offer's gold, which pays what it wins: the
    * biggest stake whose win, rounded down as [[profitOf]] rounds it, is no more than the gold there is. */
  def coveredBy(liability: Int, odds: Int): Int = {
    if (liability < 0) return 0
    val o = Ladder(odds)
    math.min(Int.MaxValue.toLong, ((liability.toLong + 1) * o.den - 1) / o.num).toInt
  }

  // ── Stakes ─────────────────────────────────────────────────────────────────

  /** The least a stake, or an offer's gold, may be. */
  final val LeastStake = 10
  /** The most: past any purse, short of what an Int holds once the longest odds are paid. */
  final val MostStake = 1000000
  /** The steps a card's chooser goes through. */
  val StakeSteps: IndexedSeq[Int] = IndexedSeq(10, 25, 50, 100, 250, 500, 1000, 2500, 5000, 10000, 25000, 50000, 100000)

  /** How many offers a bout's book holds, and how many bets: what is told to everyone in the tavern at each change. */
  final val MostOffers = 12
  final val MostBets = 40

  // ── Who may bet on what ────────────────────────────────────────────────────

  /**
   * May someone on side `fighterSide` of the bout (-1: nobody fighting it) back side `outcome` to win? Anyone not
   * fighting, any side. **A fighter only their own**: a bet that wins if they lose is a bout worth losing.
   */
  def mayBack(fighterSide: Int, outcome: Int): Boolean = fighterSide < 0 || fighterSide == outcome

  /**
   * May someone on side `fighterSide` (-1: nobody fighting) offer odds on `outcome` winning, which pays them if it
   * doesn't? Anyone not fighting, any side. A fighter only where it wins them nothing unless their own side wins: on
   * the other side of a bout of two sides (laying it is backing their own). Never on their own side, and never in a
   * free-for-all, where another's losing can be anyone's winning.
   */
  def mayLay(kind: Int, fighterSide: Int, outcome: Int): Boolean =
    fighterSide < 0 || (twoSided(kind) && outcome != fighterSide)

  // ── Who won ────────────────────────────────────────────────────────────────

  /**
   * The side that won a bout of `kind`, or -1 if none did (the book is void): from the match's standings
   * (`results`, placed as its end places them: design/match-flow.md, *Who wins*), who sat where (`seats`: each
   * fighter and their side) and who stayed in it to its end (`stayed`).
   *
   * **A side none of whose fighters stayed has lost**: a duel's fighter who left (or never came) loses whatever the
   * score, three a side's team with nobody left in the bout loses, and a free-for-all's leaver can't win it. Of those
   * who stayed, the side placed first alone wins; two placed first (a draw) is no winner, nor is nobody staying.
   * Three a side's teams are the match's 1 and 2, its sides 0 and 1.
   */
  def winnerOf(kind: Int, seats: Seq[(UUID, Int)], stayed: UUID => Boolean, results: Seq[PlayerResult]): Int = {
    val sideOf = seats.toMap
    val standing = seats.filter { case (id, _) => stayed(id) }
    val sidesStanding = standing.map(_._2).distinct
    if (sidesStanding.isEmpty) return -1
    if (sidesStanding.size == 1) return sidesStanding.head
    // Placed first among those who stayed (a leaver's place counts for nobody)
    val placed = results.filter(r => sideOf.contains(r.playerId) && stayed(r.playerId))
    if (placed.isEmpty) return -1
    val best = placed.map(_.rank).min
    val first = placed.filter(_.rank == best).map(r => sideOf(r.playerId)).distinct
    if (first.size == 1) first.head else -1
  }

  // ── What a player is told ──────────────────────────────────────────────────

  /** Why a request about the pit was refused. */
  object Refusal {
    /** Not in a tavern (or the pit isn't kept here: no central server). */
    final val NotHere: Byte = 0
    /** A challenge is on already: one at a time a tavern. */
    final val Busy: Byte = 1
    /** No challenge to take a seat in or bet on. */
    final val NoChallenge: Byte = 2
    /** Seated already. */
    final val Seated: Byte = 3
    /** No seat free on that side. */
    final val Full: Byte = 4
    /** Not seated. */
    final val NotSeated: Byte = 5
    /** Only the challenger may do that. */
    final val NotYours: Byte = 6
    /** Too few seated to begin the betting. */
    final val TooFew: Byte = 7
    /** Not now: the seats are fixed, or the book isn't open (yet, or any more). */
    final val Closed: Byte = 8
    /** Not the gold for it. */
    final val Poor: Byte = 9
    /** A stake, or an offer's gold, under the least or over the most. */
    final val Stake: Byte = 10
    /** No such odds on the ladder. */
    final val BadOdds: Byte = 11
    /** No such side in this bout. */
    final val NoSide: Byte = 12
    /** A fighter may bet only on their own side winning. */
    final val Fighter: Byte = 13
    /** Nobody backs their own offer. */
    final val OwnOffer: Byte = 14
    /** No such offer, or nothing left of it to back. */
    final val Gone: Byte = 15
    /** The book holds as many offers or bets as it may. */
    final val BookFull: Byte = 16
    /** Dead. */
    final val Dead: Byte = 17
    /** Nothing being fought to watch, or the watcher is fighting it. */
    final val NoBout: Byte = 18
    /** Not in a state to go anywhere (on the way through a gate, or away already). */
    final val Away: Byte = 19
    /** A kind of bout there isn't. */
    final val NoKind: Byte = 20

    def isOne(why: Int): Boolean = why >= NotHere && why <= NoKind

    def nameOf(why: Int): String = why match {
      case NotHere => "not here"
      case Busy => "a challenge is on"
      case NoChallenge => "no challenge"
      case Seated => "seated already"
      case Full => "no seat free"
      case NotSeated => "not seated"
      case NotYours => "not the challenger"
      case TooFew => "too few seated"
      case Closed => "closed"
      case Poor => "not the gold"
      case Stake => "the stake"
      case BadOdds => "no such odds"
      case NoSide => "no such side"
      case Fighter => "a fighter bets only on their own side"
      case OwnOffer => "their own offer"
      case Gone => "no such offer"
      case BookFull => "the book is full"
      case Dead => "dead"
      case NoBout => "nothing to watch"
      case Away => "away"
      case NoKind => "no such bout"
      case _ => "?"
    }
  }

  /** What a notice to one player says happened to them (an ARENA WORD). */
  object Word {
    /** A request of theirs refused: why is the notice's. Any stake taken is given back with it. */
    final val Refused: Byte = 0
    /** Their offer is on the book, for so much gold. */
    final val Offered: Byte = 1
    /** Their bet is on, a stake to win so much. */
    final val Backed: Byte = 2
    /** What was left of their offer, given back as they took it off. */
    final val Withdrawn: Byte = 3
    /** What nobody backed of their offer, given back as the betting closed. */
    final val Returned: Byte = 4
    /** The bout went their way: the book paid them so much (their stakes back with what they won). */
    final val Won: Byte = 5
    /** It didn't: they lost so much. */
    final val Lost: Byte = 6
    /** No winner (a draw, the bout called off or lost): everything they put in, back. */
    final val Void: Byte = 7
    /** Their bets came out even: what they put in, back. */
    final val Even: Byte = 8

    def isOne(word: Int): Boolean = word >= Refused && word <= Even

    def nameOf(word: Int): String = word match {
      case Refused => "refused"
      case Offered => "offered"
      case Backed => "backed"
      case Withdrawn => "withdrawn"
      case Returned => "returned"
      case Won => "won"
      case Lost => "lost"
      case Void => "void"
      case Even => "even"
      case _ => "?"
    }
  }
}

/** A fighter in a seat of a challenge: who, by the name they go by and the character they play, and their side. */
final class ArenaSeat(val player: UUID, val name: String, val character: Byte, val seat: Int, val side: Int) {
  override def toString: String = s"$name (seat $seat, side $side)"
}

/**
 * Odds offered on a bout: whose, on which side winning, at which odds of the ladder, and the gold put up for it
 * (`posted`). `left` is what of that nobody has backed yet; nothing more can be backed once it is taken off
 * (`withdrawn`) or the betting closes, and what was left then is given back.
 */
final class ArenaOffer(val id: Int, val layer: UUID, val name: String, val outcome: Int, val odds: Int,
                       val posted: Int) {
  var left: Int = posted
  var withdrawn = false
  /** The stakes of the bets on it, all together. */
  var matched: Int = 0
  /** The most a backer may stake on it now. */
  def coverable: Int = if (withdrawn) 0 else Arena.coveredBy(left, odds)
  override def toString: String = s"#$id $name: ${Arena.Ladder(odds)} on side $outcome, $left of $posted left"
}

/** A stake backing an offer: whose, on which offer, how much, and what it wins on top of itself. */
final class ArenaBet(val backer: UUID, val name: String, val offer: Int, val stake: Int, val profit: Int) {
  override def toString: String = s"$name: $stake on #$offer to win $profit"
}

/** What the book pays one player as a bout is settled, and what that comes to for them: everything they still had in
  * it (`stillIn`: stakes and the backed part of their offers), and what they get back (`paid`). */
final case class ArenaPayout(paid: Int, stillIn: Int) {
  def net: Int = paid - stillIn
}

/**
 * A challenge in a tavern's pit and its book (design/mmo.md, *The tavern's pit*): its kind, who posted it, its seats,
 * the odds offered and the bets backing them. Used under one lock (the server's `ArenaDirector`'s); the client keeps
 * a copy of what it is told. Every change is judged here and either made or refused with why (`Arena.Refusal`);
 * gold is never held here, only counted: the server takes a stake out of a purse before asking, and pays out what
 * [[settle]], [[withdraw]] and [[closeBetting]] say.
 */
final class ArenaBook(val kind: Byte, val challenger: UUID) {
  require(Arena.isKind(kind), s"no kind of bout $kind")
  private val seated = new Array[ArenaSeat](Arena.seatsOf(kind))
  private val _offers = mutable.ArrayBuffer.empty[ArenaOffer]
  private val _bets = mutable.ArrayBuffer.empty[ArenaBet]
  private var nextOffer = 1
  private var open = false
  private var closed = false
  private var settled = false

  def seats: IndexedSeq[ArenaSeat] = seated.toIndexedSeq
  def fighters: Seq[ArenaSeat] = seated.toSeq.filter(_ != null)
  def seatedCount: Int = seated.count(_ != null)
  def offers: Seq[ArenaOffer] = _offers.toSeq
  def bets: Seq[ArenaBet] = _bets.toSeq
  def isOpen: Boolean = open
  def isClosed: Boolean = closed
  def isSettled: Boolean = settled

  /** The seat `player` is in, or null. */
  def seatOf(player: UUID): ArenaSeat = {
    var i = 0
    while (i < seated.length) {
      val s = seated(i)
      if (s != null && s.player.equals(player)) return s
      i += 1
    }
    null
  }

  /** The side `player` fights on, or -1. */
  def sideOf(player: UUID): Int = { val s = seatOf(player); if (s == null) -1 else s.side }

  /** Is every seat taken? */
  def full: Boolean = seatedCount == seated.length

  /** Are there enough seated to begin the betting? */
  def enough: Boolean = seatedCount >= Arena.fewestToBegin(kind)

  /** The sides there are to win, now the seats are fixed: every side with a fighter in it. */
  def sides: Seq[Int] = fighters.map(_.side).distinct.sorted

  /**
   * `player` takes a seat on `side` (a duel's and a free-for-all's first free seat whatever the side asked; three a
   * side's first free seat on that team): the seat taken, or why not.
   */
  def seat(player: UUID, name: String, character: Byte, side: Int): Either[Byte, ArenaSeat] = {
    if (open || closed) return Left(Arena.Refusal.Closed)
    if (seatOf(player) != null) return Left(Arena.Refusal.Seated)
    val free =
      if (kind == Arena.Teams) {
        if (side < 0 || side > 1) return Left(Arena.Refusal.NoSide)
        Arena.seatsOfSide(kind, side).find(i => seated(i) == null)
      } else seated.indices.find(i => seated(i) == null)
    free match {
      case None => Left(Arena.Refusal.Full)
      case Some(i) =>
        val s = new ArenaSeat(player, name, character, i, Arena.sideOfSeat(kind, i))
        seated(i) = s
        Right(s)
    }
  }

  /** `player` gives up their seat, while the seats aren't fixed: whether they had one. */
  def unseat(player: UUID): Boolean = {
    if (open || closed) return false
    val s = seatOf(player)
    if (s == null) false else { seated(s.seat) = null; true }
  }

  /** The seats are fixed and the book opens: whether it could (enough seated, not open already). */
  def openBetting(): Boolean = {
    if (open || closed || !enough) false else { open = true; true }
  }

  /**
   * `layer` offers odds `odds` on side `outcome` winning, putting up `gold`: the offer on the book, or why not. The
   * gold has been taken from their purse already; refused, it is to be given back.
   */
  def offer(layer: UUID, name: String, outcome: Int, odds: Int, gold: Int): Either[Byte, ArenaOffer] = {
    if (!open || closed) return Left(Arena.Refusal.Closed)
    if (!Arena.isOdds(odds)) return Left(Arena.Refusal.BadOdds)
    if (!sides.contains(outcome)) return Left(Arena.Refusal.NoSide)
    if (gold < Arena.LeastStake || gold > Arena.MostStake) return Left(Arena.Refusal.Stake)
    if (!Arena.mayLay(kind, sideOf(layer), outcome)) return Left(Arena.Refusal.Fighter)
    // Too little gold to cover even the least stake at those odds is no offer
    if (Arena.coveredBy(gold, odds) < Arena.LeastStake) return Left(Arena.Refusal.Stake)
    if (_offers.size >= Arena.MostOffers) return Left(Arena.Refusal.BookFull)
    val o = new ArenaOffer(nextOffer, layer, name, outcome, odds, gold)
    nextOffer += 1
    _offers += o
    Right(o)
  }

  /** The offer numbered `id`, or null. */
  def offerOf(id: Int): ArenaOffer = _offers.find(_.id == id).orNull

  /**
   * `backer` stakes `stake` on the offer `offerId`: the bet, or why not. The stake has been taken from their purse
   * already; refused, it is to be given back. Its odds are the offer's, and what it wins comes out of what is left of
   * the offer's gold.
   */
  def back(backer: UUID, name: String, offerId: Int, stake: Int): Either[Byte, ArenaBet] = {
    if (!open || closed) return Left(Arena.Refusal.Closed)
    val o = offerOf(offerId)
    if (o == null || o.withdrawn) return Left(Arena.Refusal.Gone)
    if (o.layer.equals(backer)) return Left(Arena.Refusal.OwnOffer)
    if (!Arena.mayBack(sideOf(backer), o.outcome)) return Left(Arena.Refusal.Fighter)
    if (stake < Arena.LeastStake || stake > Arena.MostStake) return Left(Arena.Refusal.Stake)
    if (stake > o.coverable) return Left(if (o.coverable < Arena.LeastStake) Arena.Refusal.Gone else Arena.Refusal.Stake)
    if (_bets.size >= Arena.MostBets) return Left(Arena.Refusal.BookFull)
    val profit = Arena.profitOf(stake, o.odds)
    val b = new ArenaBet(backer, name, o.id, stake, profit)
    o.left -= profit
    o.matched += stake
    _bets += b
    Right(b)
  }

  /** `layer` takes their offer `offerId` off the book: what nobody backed of it, to be given back to them, or -1 if
    * it isn't theirs to take off (no such offer, someone else's, off already, or the book closed). */
  def withdraw(layer: UUID, offerId: Int): Int = {
    if (!open || closed) return -1
    val o = offerOf(offerId)
    if (o == null || o.withdrawn || !o.layer.equals(layer)) return -1
    o.withdrawn = true
    val back = o.left
    o.left = 0
    back
  }

  /** The betting closes: what nobody backed of each offer, to be given back to whoever offered it (only what is
    * owed, a player once for each offer). */
  def closeBetting(): Seq[(UUID, Int)] = {
    if (closed) return Nil
    closed = true
    open = false
    _offers.toSeq.flatMap { o =>
      val back = o.left
      o.left = 0
      if (back > 0) Some(o.layer -> back) else None
    }
  }

  /**
   * The bout is over and `winner` won (a side), or nobody did (-1, or no side of the bout: everything back). What the
   * book pays each player who still had gold in it, and what that comes to for them: a backer of the winner has their
   * stake and what it won out of the offer's gold; an offer on a side that lost has its stakes and its own gold back
   * to whoever offered it; with no winner, everyone has back what they still had in. Whatever of an offer was never
   * backed and not yet given back (the book void before it closed) goes back to whoever offered it. What is paid is,
   * to the coin, what was in: nothing more and nothing less. Once: the book is spent after (its offers and bets stay,
   * to be shown, but pay nothing more).
   */
  def settle(winner: Int): Map[UUID, ArenaPayout] = {
    if (settled) return Map.empty
    settled = true
    closed = true
    open = false
    val void = winner < 0 || !sides.contains(winner)
    val paid = mutable.LinkedHashMap.empty[UUID, Long]
    val stillIn = mutable.LinkedHashMap.empty[UUID, Long]
    def add(m: mutable.LinkedHashMap[UUID, Long], who: UUID, n: Long): Unit = m(who) = m.getOrElse(who, 0L) + n
    _offers.foreach { o =>
      val its = _bets.filter(_.offer == o.id)
      val profits = its.iterator.map(_.profit.toLong).sum
      val stakes = its.iterator.map(_.stake.toLong).sum
      add(stillIn, o.layer, o.left + profits)
      its.foreach(b => add(stillIn, b.backer, b.stake))
      if (void) {
        add(paid, o.layer, o.left + profits)
        its.foreach(b => add(paid, b.backer, b.stake))
      } else if (o.outcome == winner) {
        add(paid, o.layer, o.left)
        its.foreach(b => add(paid, b.backer, b.stake.toLong + b.profit))
      } else add(paid, o.layer, o.left + profits + stakes)
      o.left = 0
    }
    stillIn.keys.map { who =>
      who -> ArenaPayout(math.min(Int.MaxValue.toLong, paid.getOrElse(who, 0L)).toInt,
        math.min(Int.MaxValue.toLong, stillIn(who)).toInt)
    }.filter { case (_, p) => p.paid > 0 || p.stillIn > 0 }.toMap
  }

  /** Everything still in the book, all of it: what [[settle]] would pay out, whoever won (nothing once settled). */
  def held: Long =
    if (settled) 0L
    else _offers.iterator.map(o => o.left.toLong + _bets.iterator.filter(_.offer == o.id).map(b => b.profit.toLong + b.stake).sum).sum
}
