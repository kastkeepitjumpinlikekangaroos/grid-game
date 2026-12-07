package com.gridgame.common.model

import com.gridgame.common.WorldRegistry
import org.junit.Assert._
import org.junit.Test

import java.util.UUID
import scala.util.Random

/**
 * A tavern's pit as data (design/mmo.md, *The tavern's pit*; common/model `Arena`, `ArenaBook`): its kinds of bout and
 * their seats, the ladder of odds and what a stake wins at each, who may bet on what (a fighter only on their own side),
 * the book's seats, offers, bets and closing, a book settled paying out exactly what was put into it whoever won, and
 * who won a bout from its standings.
 */
class ArenaTest {
  private def id(n: Int): UUID = new UUID(0x7A11L, n.toLong)
  private val Alice = id(1)
  private val Bob = id(2)
  private val Carol = id(3)
  private val Dave = id(4)
  private val Erin = id(5)
  private val Frank = id(6)

  // ── The kinds ──────────────────────────────────────────────────────────────

  @Test def eachKindHasItsSeatsSidesAndMatch(): Unit = {
    assertEquals(2, Arena.seatsOf(Arena.Duel))
    assertEquals(6, Arena.seatsOf(Arena.Teams))
    assertEquals(6, Arena.seatsOf(Arena.Brawl))
    assertEquals(2, Arena.fewestToBegin(Arena.Duel))
    assertEquals(6, Arena.fewestToBegin(Arena.Teams))
    assertEquals(3, Arena.fewestToBegin(Arena.Brawl))
    assertEquals(2, Arena.sidesOf(Arena.Duel))
    assertEquals(2, Arena.sidesOf(Arena.Teams))
    assertEquals(6, Arena.sidesOf(Arena.Brawl))
    assertEquals(Seq(0, 0, 0, 1, 1, 1), (0 until 6).map(Arena.sideOfSeat(Arena.Teams, _)))
    assertEquals(Seq(0, 1), (0 until 2).map(Arena.sideOfSeat(Arena.Duel, _)))
    assertEquals((0 until 6).toSeq, (0 until 6).map(Arena.sideOfSeat(Arena.Brawl, _)))
    assertTrue(Arena.twoSided(Arena.Duel))
    assertTrue(Arena.twoSided(Arena.Teams))
    assertFalse(Arena.twoSided(Arena.Brawl))
    assertEquals(0, Arena.gameModeOf(Arena.Duel))
    assertEquals(1, Arena.gameModeOf(Arena.Teams))
    assertEquals(0, Arena.gameModeOf(Arena.Brawl))
    for (k <- Seq(Arena.Duel, Arena.Teams, Arena.Brawl)) {
      assertTrue(Arena.isKind(k))
      assertTrue(s"a bout of ${Arena.kindName(k)} is a few minutes", Arena.minutesOf(k) >= 2 && Arena.minutesOf(k) <= 5)
      for (m <- Arena.mapsOf(k)) assertTrue(s"$m is a lobby's map", WorldRegistry.getIndex(m) >= 0)
      for (pick <- 0 until 10) assertTrue(Arena.mapsOf(k).contains(WorldRegistry.getFilename(Arena.mapIndexOf(k, _ => pick))))
    }
    assertFalse(Arena.isKind(3))
    assertFalse(Arena.isKind(-1))
  }

  // ── Odds ───────────────────────────────────────────────────────────────────

  @Test def theLadderRunsFromShortToLongWithEvensOnIt(): Unit = {
    val ratios = Arena.Ladder.map(o => o.num.toDouble / o.den)
    assertEquals("shortest first, each longer than the last", ratios.sorted, ratios)
    assertEquals(ratios.distinct.size, ratios.size)
    assertTrue(Arena.isOdds(Arena.Evens))
    assertEquals(Arena.Odds(1, 1), Arena.Ladder(Arena.Evens))
    assertFalse(Arena.isOdds(-1))
    assertFalse(Arena.isOdds(Arena.Ladder.size))
    // What a stake wins, rounded down
    val sixToFour = Arena.Ladder.indexOf(Arena.Odds(6, 4))
    assertEquals(150, Arena.profitOf(100, sixToFour))
    assertEquals(1, Arena.profitOf(1, sixToFour))
    assertEquals(25, Arena.profitOf(100, Arena.Ladder.indexOf(Arena.Odds(1, 4))))
    assertEquals(1000, Arena.profitOf(100, Arena.Ladder.indexOf(Arena.Odds(10, 1))))
    assertEquals(100, Arena.profitOf(100, Arena.Evens))
  }

  @Test def anOffersGoldCoversTheMostAStakeAtItsOddsCanWin(): Unit = {
    val r = new Random(11)
    for (_ <- 0 until 2000) {
      val odds = r.nextInt(Arena.Ladder.size)
      val gold = 1 + r.nextInt(100000)
      val most = Arena.coveredBy(gold, odds)
      assertTrue(s"$most at ${Arena.Ladder(odds)} wins no more than $gold", Arena.profitOf(most, odds) <= gold)
      assertTrue(s"${most + 1} at ${Arena.Ladder(odds)} would win more than $gold", Arena.profitOf(most + 1, odds) > gold)
    }
  }

  // ── Who may bet on what ────────────────────────────────────────────────────

  @Test def aFighterBetsOnlyOnTheirOwnSideWinning(): Unit = {
    // Anyone not fighting, on anything
    for (k <- 0 to 2; side <- 0 until Arena.sidesOf(k)) {
      assertTrue(Arena.mayBack(-1, side))
      assertTrue(Arena.mayLay(k, -1, side))
    }
    // A fighter backs their own side and no other
    assertTrue(Arena.mayBack(1, 1))
    assertFalse(Arena.mayBack(1, 0))
    // ...lays the other side of a bout of two (which is backing their own), never their own
    assertTrue(Arena.mayLay(Arena.Duel, 0, 1))
    assertFalse(Arena.mayLay(Arena.Duel, 0, 0))
    assertTrue(Arena.mayLay(Arena.Teams, 1, 0))
    assertFalse(Arena.mayLay(Arena.Teams, 1, 1))
    // ...and lays nothing in a free-for-all, where another's losing can be anyone's winning
    for (side <- 0 until 6) assertFalse(Arena.mayLay(Arena.Brawl, 2, side))
  }

  // ── Seats ──────────────────────────────────────────────────────────────────

  @Test def aDuelSeatsTwoAndThenItsBookOpens(): Unit = {
    val b = new ArenaBook(Arena.Duel, Alice)
    assertEquals(0, b.seat(Alice, "Alice", 3, 0).toOption.get.side)
    assertEquals(Left(Arena.Refusal.Seated), b.seat(Alice, "Alice", 3, 1))
    assertFalse(b.enough)
    assertFalse("nothing to bet on yet", b.openBetting())
    // A duel's joiner takes the free seat, whichever side they asked for
    assertEquals(1, b.seat(Bob, "Bob", 5, 0).toOption.get.side)
    assertTrue(b.full)
    assertEquals(Left(Arena.Refusal.Full), b.seat(Carol, "Carol", 1, 1))
    assertEquals(Seq(0, 1), b.sides)
    assertTrue(b.openBetting())
    assertFalse(b.openBetting())
    // The seats are fixed once it is open
    assertFalse(b.unseat(Bob))
    assertEquals(Left(Arena.Refusal.Closed), b.seat(Carol, "Carol", 1, 1))
  }

  @Test def threeASideSeatsEachTeamItsThree(): Unit = {
    val b = new ArenaBook(Arena.Teams, Alice)
    b.seat(Alice, "Alice", 1, 0)
    b.seat(Bob, "Bob", 1, 0)
    b.seat(Carol, "Carol", 1, 0)
    assertEquals(Left(Arena.Refusal.Full), b.seat(Dave, "Dave", 1, 0))
    assertEquals(Left(Arena.Refusal.NoSide), b.seat(Dave, "Dave", 1, 2))
    assertEquals(1, b.seat(Dave, "Dave", 1, 1).toOption.get.side)
    assertEquals(3, b.seatOf(Dave).seat)
    // A seat given up is taken again, on its side
    assertTrue(b.unseat(Bob))
    assertFalse(b.unseat(Bob))
    assertEquals(1, b.seat(Bob, "Bob", 1, 0).toOption.get.seat)
    b.seat(Erin, "Erin", 1, 1)
    assertFalse(b.enough)
    b.seat(Frank, "Frank", 1, 1)
    assertTrue(b.full)
    assertEquals(Seq(0, 0, 0, 1, 1, 1), b.seats.map(_.side))
  }

  @Test def aFreeForAllBeginsWithThreeAndSeatsSix(): Unit = {
    val b = new ArenaBook(Arena.Brawl, Alice)
    b.seat(Alice, "Alice", 1, 0)
    b.seat(Bob, "Bob", 1, 0)
    assertFalse(b.enough)
    assertFalse(b.openBetting())
    b.seat(Carol, "Carol", 1, 4)
    assertEquals("each its own side, the first free seat", 2, b.sideOf(Carol))
    assertTrue(b.enough)
    assertFalse(b.full)
    assertTrue(b.openBetting())
    assertEquals(Seq(0, 1, 2), b.sides)
  }

  // ── Offers and bets ────────────────────────────────────────────────────────

  private def openDuel(): ArenaBook = {
    val b = new ArenaBook(Arena.Duel, Alice)
    b.seat(Alice, "Alice", 1, 0)
    b.seat(Bob, "Bob", 2, 1)
    assertTrue(b.openBetting())
    b
  }

  private val TwoToOne = Arena.Ladder.indexOf(Arena.Odds(2, 1))

  @Test def offersAndBetsAreHeldToTheirRules(): Unit = {
    val shut = new ArenaBook(Arena.Duel, Alice)
    shut.seat(Alice, "Alice", 1, 0)
    assertEquals("not before the book opens", Left(Arena.Refusal.Closed), shut.offer(Carol, "Carol", 0, TwoToOne, 100))
    val b = openDuel()
    assertEquals(Left(Arena.Refusal.NoSide), b.offer(Carol, "Carol", 2, TwoToOne, 100))
    assertEquals(Left(Arena.Refusal.BadOdds), b.offer(Carol, "Carol", 1, 99, 100))
    assertEquals(Left(Arena.Refusal.Stake), b.offer(Carol, "Carol", 1, TwoToOne, Arena.LeastStake - 1))
    assertEquals(Left(Arena.Refusal.Stake), b.offer(Carol, "Carol", 1, TwoToOne, Arena.MostStake + 1))
    // Too little behind long odds to cover the least stake
    assertEquals(Left(Arena.Refusal.Stake), b.offer(Carol, "Carol", 1, Arena.Ladder.indexOf(Arena.Odds(10, 1)), 50))
    // A fighter lays the other side, never their own
    assertEquals(Left(Arena.Refusal.Fighter), b.offer(Alice, "Alice", 0, TwoToOne, 100))
    val bobs = b.offer(Alice, "Alice", 1, TwoToOne, 200).toOption.get
    val carols = b.offer(Carol, "Carol", 1, TwoToOne, 200).toOption.get
    assertEquals(100, carols.coverable)
    // Nobody backs their own; a fighter backs only their own side; no more than the offer covers
    assertEquals(Left(Arena.Refusal.OwnOffer), b.back(Carol, "Carol", carols.id, 50))
    assertEquals(Left(Arena.Refusal.Fighter), b.back(Alice, "Alice", carols.id, 50))
    assertEquals(Left(Arena.Refusal.Stake), b.back(Dave, "Dave", carols.id, 101))
    assertEquals(Left(Arena.Refusal.Gone), b.back(Dave, "Dave", 99, 50))
    // Bob backs himself against Alice's offer: a fighter on their own side
    assertTrue(b.back(Bob, "Bob", bobs.id, 50).isRight)
    val dave = b.back(Dave, "Dave", carols.id, 60).toOption.get
    assertEquals(120, dave.profit)
    assertEquals(80, carols.left)
    assertEquals(40, carols.coverable)
    assertEquals(Left(Arena.Refusal.Stake), b.back(Erin, "Erin", carols.id, 41))
    assertTrue(b.back(Erin, "Erin", carols.id, 40).isRight)
    assertEquals(0, carols.left)
    assertEquals("all of it backed", Left(Arena.Refusal.Gone), b.back(Frank, "Frank", carols.id, 10))
  }

  @Test def anOfferTakenOffGivesBackWhatNobodyBacked(): Unit = {
    val b = openDuel()
    val o = b.offer(Carol, "Carol", 1, Arena.Evens, 300).toOption.get
    b.back(Dave, "Dave", o.id, 100)
    assertEquals("not someone else's", -1, b.withdraw(Dave, o.id))
    assertEquals(200, b.withdraw(Carol, o.id))
    assertEquals("once", -1, b.withdraw(Carol, o.id))
    assertEquals(Left(Arena.Refusal.Gone), b.back(Erin, "Erin", o.id, 10))
    // What was backed stays in the book until the bout is settled
    assertEquals(200L, b.held)
  }

  @Test def theBookHoldsSoManyOffersAndBets(): Unit = {
    val b = openDuel()
    for (i <- 0 until Arena.MostOffers) assertTrue(b.offer(id(100 + i), s"p$i", 1, Arena.Evens, 10000).isRight)
    assertEquals(Left(Arena.Refusal.BookFull), b.offer(id(99), "late", 1, Arena.Evens, 100))
    val first = b.offers.head.id
    for (i <- 0 until Arena.MostBets) assertTrue(b.back(id(200 + i), s"b$i", first, 10).isRight)
    assertEquals(Left(Arena.Refusal.BookFull), b.back(id(299), "late", first, 10))
  }

  @Test def bettingClosedGivesBackWhatNobodyBackedOfEachOffer(): Unit = {
    val b = openDuel()
    val c = b.offer(Carol, "Carol", 1, TwoToOne, 200).toOption.get
    val d = b.offer(Dave, "Dave", 0, Arena.Evens, 50).toOption.get
    b.back(Erin, "Erin", c.id, 30)
    b.back(Frank, "Frank", d.id, 50)
    assertEquals(Set(Carol -> 140), b.closeBetting().toSet)
    assertTrue(b.isClosed)
    assertEquals(Nil, b.closeBetting())
    assertEquals(Left(Arena.Refusal.Closed), b.back(Frank, "Frank", c.id, 10))
    assertEquals(Left(Arena.Refusal.Closed), b.offer(Frank, "Frank", 1, Arena.Evens, 10))
    assertEquals(-1, b.withdraw(Carol, c.id))
  }

  // ── Settling ───────────────────────────────────────────────────────────────

  @Test def theBookPaysTheWinnersBackersAndTheLosersLayers(): Unit = {
    def book(): ArenaBook = {
      val b = openDuel()
      // Carol offers 2/1 on Bob with 200 behind it; Dave backs Bob with 100, to win 200
      val o = b.offer(Carol, "Carol", 1, TwoToOne, 200).toOption.get
      b.back(Dave, "Dave", o.id, 100)
      b.closeBetting()
      b
    }
    // Bob wins: Dave has his 100 back and the 200 it won; Carol's 200 is his
    assertEquals(Map(Dave -> ArenaPayout(300, 100), Carol -> ArenaPayout(0, 200)), book().settle(1))
    // Alice wins: Carol has her 200 back and Dave's 100
    assertEquals(Map(Dave -> ArenaPayout(0, 100), Carol -> ArenaPayout(300, 200)), book().settle(0))
    // Nobody wins: each has back what they put in
    assertEquals(Map(Dave -> ArenaPayout(100, 100), Carol -> ArenaPayout(200, 200)), book().settle(-1))
    // A side that isn't the bout's is nobody winning
    assertEquals(Map(Dave -> ArenaPayout(100, 100), Carol -> ArenaPayout(200, 200)), book().settle(5))
    // Once
    val b = book()
    b.settle(1)
    assertEquals(Map.empty, b.settle(1))
    assertTrue(b.isSettled)
    assertEquals(0L, b.held)
  }

  @Test def aBookCalledOffBeforeItClosedGivesEveryoneBackEverything(): Unit = {
    val b = openDuel()
    val o = b.offer(Carol, "Carol", 1, TwoToOne, 200).toOption.get
    b.back(Dave, "Dave", o.id, 30)
    // Nothing given back of the offer yet: all of it comes back now
    assertEquals(Map(Dave -> ArenaPayout(30, 30), Carol -> ArenaPayout(200, 200)), b.settle(-1))
  }

  /** Random books, settled every way: what is paid out is, to the coin, what was put in and not given back. */
  @Test def whatIsPaidOutIsWhatWasPutIn(): Unit = {
    val r = new Random(42)
    for (round <- 0 until 400) {
      val kind = r.nextInt(3).toByte
      val b = new ArenaBook(kind, Alice)
      val people = (1 to 12).map(id)
      people.take(Arena.seatsOf(kind)).zipWithIndex.foreach { case (p, i) => b.seat(p, s"f$i", 1, if (kind == Arena.Teams) i / 3 else 0) }
      assertTrue(b.openBetting())
      var putIn = 0L
      var givenBack = 0L
      for (_ <- 0 until 60) {
        val who = people(r.nextInt(people.size))
        r.nextInt(3) match {
          case 0 =>
            val gold = 10 + r.nextInt(2000)
            if (b.offer(who, "x", b.sides(r.nextInt(b.sides.size)), r.nextInt(Arena.Ladder.size), gold).isRight) putIn += gold
          case 1 if b.offers.nonEmpty =>
            val o = b.offers(r.nextInt(b.offers.size))
            val stake = 10 + r.nextInt(math.max(1, o.coverable))
            if (b.back(who, "x", o.id, stake).isRight) putIn += stake
          case 2 if b.offers.nonEmpty =>
            val back = b.withdraw(who, b.offers(r.nextInt(b.offers.size)).id)
            if (back >= 0) givenBack += back
          case _ =>
        }
      }
      val close = r.nextBoolean()
      if (close) givenBack += b.closeBetting().map(_._2.toLong).sum
      assertEquals(s"round $round: what the book holds", putIn - givenBack, b.held)
      val winner = r.nextInt(Arena.sidesOf(kind) + 2) - 1
      val payouts = b.settle(winner)
      assertEquals(s"round $round: settled on $winner, everything paid out", putIn - givenBack, payouts.values.map(_.paid.toLong).sum)
      assertEquals(s"round $round: everyone's still-in, all of it", putIn - givenBack, payouts.values.map(_.stillIn.toLong).sum)
      assertEquals(0L, payouts.values.map(_.net.toLong).sum)
      if (winner < 0 || !b.sides.contains(winner)) payouts.values.foreach(p => assertEquals(0, p.net))
    }
  }

  // ── Who won ────────────────────────────────────────────────────────────────

  private def r(who: UUID, rank: Int, team: Int = 0): PlayerResult = PlayerResult(who, 0, 0, rank, team.toByte)

  @Test def theSidePlacedFirstAloneWins(): Unit = {
    val duel = Seq(Alice -> 0, Bob -> 1)
    val all: UUID => Boolean = _ => true
    assertEquals(1, Arena.winnerOf(Arena.Duel, duel, all, Seq(r(Bob, 1), r(Alice, 2))))
    assertEquals(0, Arena.winnerOf(Arena.Duel, duel, all, Seq(r(Alice, 1), r(Bob, 2))))
    assertEquals("a draw", -1, Arena.winnerOf(Arena.Duel, duel, all, Seq(r(Alice, 1), r(Bob, 1))))
    // Teams: a team's members carry its place
    val teams = Seq(Alice -> 0, Bob -> 0, Carol -> 0, Dave -> 1, Erin -> 1, Frank -> 1)
    val redWins = Seq(r(Dave, 1, 2), r(Erin, 1, 2), r(Frank, 1, 2), r(Alice, 2, 1), r(Bob, 2, 1), r(Carol, 2, 1))
    assertEquals(1, Arena.winnerOf(Arena.Teams, teams, all, redWins))
    assertEquals(-1, Arena.winnerOf(Arena.Teams, teams, all, teams.map { case (p, s) => r(p, 1, s + 1) }))
    // A free-for-all
    val brawl = Seq(Alice -> 0, Bob -> 1, Carol -> 2)
    assertEquals(2, Arena.winnerOf(Arena.Brawl, brawl, all, Seq(r(Carol, 1), r(Alice, 2), r(Bob, 3))))
    assertEquals(-1, Arena.winnerOf(Arena.Brawl, brawl, all, Seq(r(Carol, 1), r(Alice, 1), r(Bob, 3))))
  }

  @Test def aSideNobodyStayedInLoses(): Unit = {
    val duel = Seq(Alice -> 0, Bob -> 1)
    // Alice left the bout ahead on the board: Bob, still standing, wins
    assertEquals(1, Arena.winnerOf(Arena.Duel, duel, _ != Alice, Seq(r(Alice, 1), r(Bob, 2))))
    // Both left: nobody
    assertEquals(-1, Arena.winnerOf(Arena.Duel, duel, _ => false, Seq(r(Alice, 1), r(Bob, 2))))
    // Three a side: a team with someone left in it is still in it
    val teams = Seq(Alice -> 0, Bob -> 0, Carol -> 0, Dave -> 1, Erin -> 1, Frank -> 1)
    val blueAhead = Seq(r(Alice, 1, 1), r(Bob, 1, 1), r(Carol, 1, 1), r(Dave, 2, 2), r(Erin, 2, 2), r(Frank, 2, 2))
    assertEquals(0, Arena.winnerOf(Arena.Teams, teams, p => p != Alice && p != Bob, blueAhead))
    assertEquals(1, Arena.winnerOf(Arena.Teams, teams, p => p != Alice && p != Bob && p != Carol, blueAhead))
    // A free-for-all's leaver can't win it, however they placed
    val brawl = Seq(Alice -> 0, Bob -> 1, Carol -> 2)
    assertEquals(1, Arena.winnerOf(Arena.Brawl, brawl, _ != Alice, Seq(r(Alice, 1), r(Bob, 2), r(Carol, 3))))
    // Standings that name nobody of the bout: nobody
    assertEquals(-1, Arena.winnerOf(Arena.Brawl, brawl, _ => true, Seq(r(Dave, 1))))
  }
}
