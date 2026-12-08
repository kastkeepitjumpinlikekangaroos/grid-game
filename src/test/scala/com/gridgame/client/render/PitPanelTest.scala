package com.gridgame.client.render

import com.gridgame.client.game.ArenaShown
import com.gridgame.common.model.Arena
import com.gridgame.common.protocol.ArenaPacket
import org.junit.Assert._
import org.junit.Test

import java.util.UUID
import scala.collection.mutable

/**
 * A tavern's pit's card (design/mmo.md, *The tavern's pit*; render/PitPanel, drawn by hud/PitPainter), with no window:
 * what it offers at each phase (a button a kind of bout with nothing on; Join, Join Blue and Join Red only where a
 * seat is free, Leave seat, Call it off and a free-for-all's Begin for its challenger once three sit; a row an offer
 * with something left to back, ours to take off and anyone else's to back with our stake or what it still covers, six
 * at most and the rest counted, our stake's and our odds' choosers kept to what there is; Watch for anyone not fighting
 * a bout that can be watched, which puts the card away), Close at its foot; laid out against the window's right and
 * clear of the tray on every window; a press and a release on one button pressing it and no other, a click off it
 * putting it away; and the arrows going through its buttons in the order they are laid out, Enter only once they have.
 */
class PitPanelTest {
  import PitPanel._

  private val Me = new UUID(0xAEL, 1L)
  private val Bob = new UUID(0xB0BL, 2L)
  private val Cat = new UUID(0xCA7L, 3L)
  private val Dan = new UUID(0xDA0L, 4L)

  private val panel = new PitPanel
  private val asked = mutable.Buffer[String]()
  panel.onPost = k => asked += s"post $k"
  panel.onJoin = s => asked += s"join $s"
  panel.onUnseat = () => asked += "unseat"
  panel.onCallOff = () => asked += "call off"
  panel.onBegin = () => asked += "begin"
  panel.onOffer = (side, odds, gold) => asked += s"offer $side $odds $gold"
  panel.onBack = (offer, stake) => asked += s"back $offer $stake"
  panel.onWithdraw = o => asked += s"withdraw $o"
  panel.onWatch = () => asked += "watch"

  private def seat(who: UUID, n: Int, side: Int, challenger: Boolean = false): ArenaShown.Seat =
    new ArenaShown.Seat(who, n, side, 3.toByte, if (challenger) ArenaPacket.Challenger else 0, who.getMostSignificantBits.toHexString)
  private def offer(id: Int, layer: UUID, side: Int, left: Int, odds: Int = Arena.Evens, withdrawn: Boolean = false): ArenaShown.Offer =
    new ArenaShown.Offer(id, layer, side, odds, withdrawn, left, left, 0, "layer")
  private def pit(phase: Int, kind: Int, seats: Seq[ArenaShown.Seat], offers: Seq[ArenaShown.Offer] = Nil,
                  watchable: Boolean = false, winner: Int = -1): ArenaShown =
    new ArenaShown(phase, kind, winner, 0, 0L, 1, watchable, seats.toIndexedSeq, offers.toIndexedSeq, IndexedSeq.empty)

  /** The card laid out for `p` (`fresh`: brought up anew, as B does; else laid out again as the next frame does). */
  private def lay(p: ArenaShown, w: Float = 1280f, h: Float = 720f, fresh: Boolean = true): Unit = {
    if (fresh) panel.close()
    panel.open()
    panel.layout(p, Me, w, h, bottomClear = 104f)
  }
  private def shown: Set[Int] = (0 until ControlCount).filter(panel.has).toSet
  private def click(id: Int): Unit = {
    val x = panel.x(id) + panel.w(id) / 2; val y = panel.y(id) + panel.h(id) / 2
    panel.pointerMoved(x, y)
    panel.pointerPressed(x, y)
    panel.pointerReleased(x, y)
  }

  // ── What it offers ───────────────────────────────────────────────────

  @Test def withNothingOnItOffersABoutOfEachKind(): Unit = {
    lay(ArenaShown.Idle)
    assertEquals(Set(Close, KindBase, KindBase + 1, KindBase + 2), shown)
    click(KindBase + Arena.Teams)
    assertEquals(Seq(s"post ${Arena.Teams}"), asked.toSeq)
    // The last bout's result up: the same, a new challenge may be posted at once
    lay(pit(Arena.Settled, Arena.Duel, Seq(seat(Bob, 0, 0, challenger = true), seat(Cat, 1, 1)), winner = 1))
    assertEquals(Set(Close, KindBase, KindBase + 1, KindBase + 2), shown)
  }

  @Test def gatheringItOffersOnlyTheSeatsFreeAndItsChallengerTheirs(): Unit = {
    // A duel with a seat free, and we in none: Join
    lay(pit(Arena.Gathering, Arena.Duel, Seq(seat(Bob, 0, 0, challenger = true))))
    assertEquals(Set(Close, JoinBase), shown)
    click(JoinBase)
    assertEquals("join 0", asked.last)
    // Three a side: Join Blue and Join Red while each has a seat; Red full, Blue alone
    val reds = Seq(seat(Cat, 3, 1), seat(Dan, 4, 1), seat(new UUID(9, 9), 5, 1))
    lay(pit(Arena.Gathering, Arena.Teams, Seq(seat(Bob, 0, 0, challenger = true))))
    assertEquals(Set(Close, JoinBase, JoinBase + 1), shown)
    click(JoinBase + 1)
    assertEquals("join 1", asked.last)
    lay(pit(Arena.Gathering, Arena.Teams, seat(Bob, 0, 0, challenger = true) +: reds))
    assertEquals(Set(Close, JoinBase), shown)
    // Seated: Leave seat, and nothing to join
    lay(pit(Arena.Gathering, Arena.Duel, Seq(seat(Bob, 0, 0, challenger = true), seat(Me, 1, 1))))
    assertEquals(Set(Close, Unseat), shown)
    click(Unseat)
    assertEquals("unseat", asked.last)
    // Its challenger: Leave seat and Call it off; a free-for-all's Begin only once three sit
    lay(pit(Arena.Gathering, Arena.Brawl, Seq(seat(Me, 0, 0, challenger = true), seat(Bob, 1, 1))))
    assertEquals(Set(Close, Unseat, CallOff), shown)
    lay(pit(Arena.Gathering, Arena.Brawl, Seq(seat(Me, 0, 0, challenger = true), seat(Bob, 1, 1), seat(Cat, 2, 2))))
    assertEquals(Set(Close, Unseat, CallOff, Begin), shown)
    click(Begin)
    click(CallOff)
    assertEquals(Seq("begin", "call off"), asked.takeRight(2).toSeq)
    // A duel's challenger never has Begin (it begins as it fills)
    lay(pit(Arena.Gathering, Arena.Duel, Seq(seat(Me, 0, 0, challenger = true))))
    assertEquals(Set(Close, Unseat, CallOff), shown)
  }

  @Test def theBookOpenHasARowAnOfferWithSomethingToBackOursToTakeOff(): Unit = {
    val seats = Seq(seat(Bob, 0, 0, challenger = true), seat(Cat, 1, 1))
    val offers = Seq(
      offer(1, Dan, 0, left = 200),
      offer(2, Dan, 1, left = 5),                     // covers less than the least stake: nobody can back it
      offer(3, Me, 1, left = 5),                      // ours, though: there to take off
      offer(4, Dan, 0, left = 300, withdrawn = true)) // taken off: gone
    lay(pit(Arena.Betting, Arena.Duel, seats, offers))
    assertEquals(2, panel.rows)
    assertEquals(Seq(1, 3), Seq(panel.offerOnRow(0), panel.offerOnRow(1)))
    assertEquals(0, panel.hiddenOffers)
    assertTrue(shown.contains(RowBase) && shown.contains(RowBase + 1) && !shown.contains(RowBase + 2))
    assertTrue(Seq(StakeDown, StakeUp, SideDown, SideUp, OddsDown, OddsUp, OfferButton).forall(shown.contains))
    // Backed with our stake (100 to begin with, the steps' fourth: 10, 25, 50, 100)
    click(RowBase)
    assertEquals(s"back 1 ${panel.stake}", asked.last)
    // ...or with what it still covers, if that is less
    while (panel.stake < 500) click(StakeUp)
    click(RowBase)
    assertEquals(s"back 1 ${Arena.coveredBy(200, Arena.Evens)}", asked.last)
    // Ours: taken off
    click(RowBase + 1)
    assertEquals("withdraw 3", asked.last)
  }

  @Test def sixOffersAreShownAndTheRestCounted(): Unit = {
    val offers = (1 to 9).map(i => offer(i, Dan, i % 2, left = 1000))
    lay(pit(Arena.Betting, Arena.Duel, Seq(seat(Bob, 0, 0, challenger = true), seat(Cat, 1, 1)), offers))
    assertEquals(ShownOffers, panel.rows)
    assertEquals(3, panel.hiddenOffers)
    assertFalse(panel.has(RowBase + ShownOffers))
  }

  @Test def theChoosersKeepToWhatThereIs(): Unit = {
    val seats = Seq(seat(Bob, 0, 0, challenger = true), seat(Cat, 1, 1))
    lay(pit(Arena.Betting, Arena.Duel, seats))
    // Our stake: down to the least, up to the most, a step a press
    for (_ <- 0 until 40) click(StakeDown)
    assertEquals(Arena.StakeSteps.head, panel.stake)
    for (_ <- 0 until 40) click(StakeUp)
    assertEquals(Arena.StakeSteps.last, panel.stake)
    // The odds: along the ladder, its ends kept
    for (_ <- 0 until 40) click(OddsDown)
    assertEquals(0, panel.odds)
    for (_ <- 0 until 40) click(OddsUp)
    assertEquals(Arena.Ladder.size - 1, panel.odds)
    // The side: round the sides the pit has
    val first = panel.side
    click(SideUp)
    assertNotEquals(first, panel.side)
    click(SideUp)
    assertEquals("round again", first, panel.side)
    click(SideDown)
    assertNotEquals(first, panel.side)
    click(OfferButton)
    assertEquals(s"offer ${panel.side} ${Arena.Ladder.size - 1} ${Arena.StakeSteps.last}", asked.last)
    // A pit whose sides are others (a free-for-all's third): the side kept to one it has
    lay(pit(Arena.Betting, Arena.Brawl, Seq(seat(Bob, 0, 2, challenger = true), seat(Cat, 1, 4), seat(Dan, 2, 5))))
    assertTrue(Seq(2, 4, 5).contains(panel.side))
  }

  @Test def theBoutFoughtIsWatchedByAnyoneButItsFighters(): Unit = {
    val seats = Seq(seat(Bob, 0, 0, challenger = true), seat(Cat, 1, 1))
    lay(pit(Arena.Fighting, Arena.Duel, seats, watchable = true))
    assertEquals(Set(Close, Watch), shown)
    click(Watch)
    assertEquals("watch", asked.last)
    assertFalse("and the card is away", panel.isOpen)
    // Not yet watchable, or ours to fight: nothing to watch
    lay(pit(Arena.Fighting, Arena.Duel, seats, watchable = false))
    assertEquals(Set(Close), shown)
    lay(pit(Arena.Fighting, Arena.Duel, Seq(seat(Bob, 0, 0, challenger = true), seat(Me, 1, 1)), watchable = true))
    assertEquals(Set(Close), shown)
    // On the way to the pit, nothing at all
    lay(pit(Arena.Starting, Arena.Duel, seats))
    assertEquals(Set(Close), shown)
  }

  // ── Where it is, the mouse and the keys ─────────────────────────────

  @Test def itIsLaidOutAgainstTheRightClearOfTheTrayAndItsControlsInsideIt(): Unit = {
    val offers = (1 to 9).map(i => offer(i, Dan, i % 2, left = 1000))
    val cases = Seq(ArenaShown.Idle,
      pit(Arena.Gathering, Arena.Brawl, Seq(seat(Me, 0, 0, challenger = true), seat(Bob, 1, 1), seat(Cat, 2, 2))),
      pit(Arena.Betting, Arena.Teams, Seq(seat(Bob, 0, 0, challenger = true), seat(Cat, 3, 1)), offers),
      pit(Arena.Fighting, Arena.Duel, Seq(seat(Bob, 0, 0, challenger = true), seat(Cat, 1, 1)), watchable = true))
    for ((w, h) <- Seq((1280f, 720f), (1920f, 1080f), (1024f, 768f), (2560f, 1440f)); p <- cases) {
      lay(p, w, h)
      val where = s"phase ${p.phase} on $w x $h"
      assertTrue(s"$where: against the right", panel.panelX + panel.panelW >= w - SideGap - 1f)
      assertTrue(s"$where: on the window", panel.panelX >= 16f && panel.panelY >= 16f)
      assertTrue(s"$where: on the window", panel.panelY + panel.panelH <= h)
      // Clear of the tray on every window: a full book of three a side, 608 tall with six offers, shows fewer on a
      // window 720 tall (it stood on the window's top margin, 8 over the tray), the rest counted
      assertTrue(s"$where: clear of the tray", panel.panelY + panel.panelH <= h - 104f + 0.5f)
      if (p.phase == Arena.Betting) {
        assertEquals(s"$where: every offer shown or counted", 9, panel.rows + panel.hiddenOffers)
        assertTrue(s"$where: as many shown as fit", panel.rows == ShownOffers ||
          panel.panelY + panel.panelH + OfferRowH > h - 104f + 0.5f)
      }
      assertTrue(s"$where: no wider than it is meant to be", panel.panelW <= Width && panel.panelW >= Narrowest)
      for (id <- shown) {
        assertTrue(s"$where: control $id inside the card",
          panel.x(id) >= panel.panelX && panel.x(id) + panel.w(id) <= panel.panelX + panel.panelW + 0.5f &&
            panel.y(id) >= panel.panelY && panel.y(id) + panel.h(id) <= panel.panelY + panel.panelH + 0.5f)
        for (other <- shown if other > id) {
          val apart = panel.x(id) + panel.w(id) <= panel.x(other) || panel.x(other) + panel.w(other) <= panel.x(id) ||
            panel.y(id) + panel.h(id) <= panel.y(other) || panel.y(other) + panel.h(other) <= panel.y(id)
          assertTrue(s"$where: controls $id and $other apart", apart)
        }
      }
    }
  }

  @Test def aPressAndAReleaseOnOneButtonPressItAndAClickOffItPutsItAway(): Unit = {
    lay(ArenaShown.Idle)
    // Down on one, up on another: nothing
    val (x1, y1) = (panel.x(KindBase) + 5, panel.y(KindBase) + 5)
    val (x2, y2) = (panel.x(KindBase + 2) + 5, panel.y(KindBase + 2) + 5)
    panel.pointerPressed(x1, y1)
    assertEquals(KindBase, panel.pressed)
    panel.pointerReleased(x2, y2)
    assertTrue(asked.isEmpty)
    assertEquals(NoControl, panel.pressed)
    // Hovering is hovering
    panel.pointerMoved(x2, y2)
    assertEquals(KindBase + 2, panel.hover)
    // On the card but no button: still up
    panel.pointerPressed(panel.panelX + 2, panel.panelY + 2)
    panel.pointerReleased(panel.panelX + 2, panel.panelY + 2)
    assertTrue(panel.isOpen)
    assertTrue(asked.isEmpty)
    // Off it: away, and nothing pressed
    panel.pointerPressed(5f, 5f)
    assertFalse(panel.isOpen)
    assertTrue(asked.isEmpty)
    // Close
    lay(ArenaShown.Idle)
    click(Close)
    assertFalse(panel.isOpen)
  }

  @Test def theArrowsGoThroughItsButtonsInTheOrderTheyAreLaidAndEnterPressesTheOneOn(): Unit = {
    lay(ArenaShown.Idle)
    panel.activateFocused()
    assertTrue("nothing until the keys are used", asked.isEmpty)
    panel.navigate(1)
    assertTrue(panel.focusVisible)
    assertEquals(KindBase, panel.focus)
    panel.navigate(1); panel.navigate(1)
    assertEquals(KindBase + 2, panel.focus)
    panel.navigate(1)
    assertEquals("then Close", Close, panel.focus)
    panel.navigate(1)
    assertEquals("and no further", Close, panel.focus)
    panel.navigate(-1)
    assertEquals(KindBase + 2, panel.focus)
    panel.activateFocused()
    assertEquals(Seq(s"post ${Arena.Brawl}"), asked.toSeq)
    // From nothing, back goes to the last
    lay(ArenaShown.Idle)
    panel.navigate(-1)
    assertEquals(Close, panel.focus)
    // What the keyboard was on and is no longer laid out is forgotten
    lay(pit(Arena.Fighting, Arena.Duel, Seq(seat(Bob, 0, 0, challenger = true), seat(Cat, 1, 1)), watchable = true))
    panel.navigate(1)
    assertEquals(Watch, panel.focus)
    lay(pit(Arena.Fighting, Arena.Duel, Seq(seat(Bob, 0, 0, challenger = true), seat(Cat, 1, 1)), watchable = false), fresh = false)
    assertEquals(NoControl, panel.focus)
    // Closed, the keys do nothing
    panel.close()
    panel.navigate(1)
    assertEquals(NoControl, panel.focus)
  }

  @Test def layingTheCardOutEachFrameMakesNothing(): Unit = {
    // The card is laid out every frame it is up (hud/PitPainter.drawCard): a gathering's buttons were an
    // ArrayBuffer and a tuple each, a book's offers a filtered copy, the sides a sorted copy of the seats'
    val teams = pit(Arena.Gathering, Arena.Teams, Seq(seat(Bob, 0, 0, challenger = true), seat(Cat, 3, 1)))
    val brawl = pit(Arena.Gathering, Arena.Brawl, Seq(seat(Me, 0, 0, challenger = true), seat(Bob, 1, 1), seat(Cat, 2, 2)))
    val book = pit(Arena.Betting, Arena.Teams, Seq(seat(Bob, 0, 0, challenger = true), seat(Cat, 3, 1)),
      (0 until 9).map(i => offer(i, if (i == 4) Me else Dan, i & 1, if (i == 2) 0 else 40 + i)))
    val all = Seq(teams, brawl, book)
    panel.open()
    def frames(n: Int): Unit = {
      var i = 0
      while (i < n) { panel.layout(all(i % 3), Me, 1280f, 720f, 104f); i += 1 }
    }
    val bean = java.lang.management.ManagementFactory.getThreadMXBean.asInstanceOf[com.sun.management.ThreadMXBean]
    val me = Thread.currentThread().getId
    frames(30000)
    val before = bean.getThreadAllocatedBytes(me)
    frames(30000)
    val made = bean.getThreadAllocatedBytes(me) - before
    assertTrue(s"30,000 layouts allocated $made bytes", made < 64 * 1024)
    // and laid out as before: the book shows its open offers, the full one gone and ours among them
    panel.layout(book, Me, 1280f, 720f, 104f)
    assertEquals(8, panel.rows + panel.hiddenOffers)
  }
}
