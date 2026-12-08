package com.gridgame.client.render

import com.gridgame.client.game.Fellows
import com.gridgame.common.model.{Parties, Player, Position}
import org.junit.Assert._
import org.junit.Test

import java.util.UUID
import scala.collection.mutable

/**
 * Our party's card (design/mmo.md, *Parties*; render/PartyPanel, drawn by hud/PartyPainter), with no window: an ask
 * standing for us with Join and Not now; our party a row each, Put out on the others' rows while we lead it and on none
 * while we don't; whoever is near enough to ask (four at the most) with Ask while we may ask anyone (in no party, or
 * leading one with room), and nobody while we may not; Leave party in a party, and Close; laid out against the window's
 * right, clear of the tray, its controls inside it and apart; a press and a release on one button pressing it, a click
 * off it putting it away; the arrows through its buttons in the order they are laid.
 */
class PartyPanelTest {
  import PartyPanel._

  private def id(n: Int) = new UUID(0xF00L, n.toLong)
  private val Me = id(0)
  private val panel = new PartyPanel
  private val asked = mutable.Buffer[String]()
  panel.onAnswer = yes => asked += s"answer $yes"
  panel.onAsk = who => asked += s"ask ${who.getLeastSignificantBits}"
  panel.onPutOut = who => asked += s"put out ${who.getLeastSignificantBits}"
  panel.onLeave = () => asked += "leave"

  private def party(ids: Seq[Int], leader: Int): Parties.Shown =
    if (ids.isEmpty) Parties.Nobody
    else Parties.Shown(1L, ids.map(n => Parties.Member(id(n), s"p$n", 3.toByte, 0, n == leader)).toIndexedSeq)
  private def near(ns: Int*): Array[Player] = {
    val a = new Array[Player](8)
    ns.zipWithIndex.foreach { case (n, i) => a(i) = new Player(id(n), s"p$n", new Position(10 + i, 10), 0) }
    a
  }

  private def lay(p: Parties.Shown, ask: Fellows.Ask = null, nearby: Array[Player] = near(), nearN: Int = 0,
                  w: Float = 1280f, h: Float = 720f, fresh: Boolean = true): Unit = {
    if (fresh) panel.close()
    panel.open()
    panel.layout(p, ask, nearby, nearN, Me, w, h, bottomClear = 104f)
  }
  private def shown: Set[Int] = (0 until ControlCount).filter(panel.has).toSet
  private def click(c: Int): Unit = {
    val x = panel.x(c) + panel.w(c) / 2; val y = panel.y(c) + panel.h(c) / 2
    panel.pointerMoved(x, y)
    panel.pointerPressed(x, y)
    panel.pointerReleased(x, y)
  }
  private val anAsk = new Fellows.Ask(id(7), "p7", 3.toByte, Long.MaxValue)

  @Test def inNoPartyWeMayAskTheNearestFourAndHaveNothingToLeave(): Unit = {
    lay(Parties.Nobody, nearby = near(1, 2, 3, 4, 5), nearN = 5)
    assertEquals(0, panel.members)
    assertEquals("the nearest four", ShownNear, panel.near)
    assertEquals(Seq(id(1), id(2), id(3), id(4)), (0 until ShownNear).map(panel.nearOnRow))
    assertEquals(Set(Close) ++ (0 until ShownNear).map(AskBase + _), shown)
    click(AskBase + 2)
    assertEquals(Seq("ask 3"), asked.toSeq)
    // Nobody near: nobody to ask, Close alone
    lay(Parties.Nobody)
    assertEquals(Set(Close), shown)
  }

  @Test def anAskStandingForUsIsJoinedOrDeclined(): Unit = {
    lay(Parties.Nobody, ask = anAsk)
    assertTrue(shown.contains(Join) && shown.contains(Decline))
    click(Join)
    click(Decline)
    assertEquals(Seq("answer true", "answer false"), asked.toSeq)
    lay(Parties.Nobody)
    assertFalse("no ask, nothing to answer", panel.has(Join) || panel.has(Decline))
  }

  @Test def leadingWePutOutAnyoneButUsAndAskWhileThereIsRoom(): Unit = {
    lay(party(Seq(0, 1, 2), leader = 0), nearby = near(5, 6), nearN = 2)
    assertEquals(3, panel.members)
    assertEquals(Seq(id(0), id(1), id(2)), (0 until 3).map(panel.memberOnRow))
    assertFalse("never ourselves", panel.has(PutOutBase))
    assertTrue(panel.has(PutOutBase + 1) && panel.has(PutOutBase + 2))
    assertTrue("Leave party", panel.has(Leave))
    assertEquals(2, panel.near)
    click(PutOutBase + 2)
    click(AskBase + 1)
    assertEquals(Seq("put out 2", "ask 6"), asked.toSeq)
    // A full party: nobody to ask
    lay(party(0 until Parties.MostPlayers, leader = 0), nearby = near(9), nearN = 1)
    assertEquals(0, panel.near)
    assertFalse(panel.has(AskBase))
    assertEquals(Parties.MostPlayers - 1, (0 until Parties.MostPlayers).count(i => panel.has(PutOutBase + i)))
  }

  @Test def notLeadingWePutNobodyOutAndAskNobody(): Unit = {
    lay(party(Seq(1, 0, 2), leader = 1), nearby = near(5), nearN = 1)
    assertEquals(Set(Close, Leave), shown)
    assertEquals(0, panel.near)
    click(Leave)
    assertEquals(Seq("leave"), asked.toSeq)
    assertFalse("leaving puts the card away", panel.isOpen)
  }

  @Test def itIsLaidOutAgainstTheRightClearOfTheTrayAndItsControlsInsideItAndApart(): Unit = {
    for ((w, h) <- Seq((1280f, 720f), (1920f, 1080f), (1024f, 768f), (2560f, 1440f));
         (p, ask, n) <- Seq((Parties.Nobody, null, 4), (party(0 until Parties.MostPlayers, 0), anAsk, 0),
           (party(Seq(0, 1, 2), 0), anAsk, 4))) {
      lay(p, ask, near(11, 12, 13, 14), n, w, h)
      val where = s"${p.size} in the party, ${if (ask != null) "an ask" else "no ask"}, on $w x $h"
      assertTrue(s"$where: against the right", panel.panelX + panel.panelW >= w - SideGap - 1f)
      assertTrue(s"$where: on the window", panel.panelX >= 16f && panel.panelY >= 16f && panel.panelY + panel.panelH <= h)
      assertTrue(s"$where: clear of the tray", panel.panelY + panel.panelH <= h - 104f + 0.5f)
      for (c <- shown) {
        assertTrue(s"$where: control $c inside the card",
          panel.x(c) >= panel.panelX && panel.x(c) + panel.w(c) <= panel.panelX + panel.panelW + 0.5f &&
            panel.y(c) >= panel.panelY && panel.y(c) + panel.h(c) <= panel.panelY + panel.panelH + 0.5f)
        for (o <- shown if o > c) {
          val apart = panel.x(c) + panel.w(c) <= panel.x(o) || panel.x(o) + panel.w(o) <= panel.x(c) ||
            panel.y(c) + panel.h(c) <= panel.y(o) || panel.y(o) + panel.h(o) <= panel.y(c)
          assertTrue(s"$where: controls $c and $o apart", apart)
        }
      }
    }
  }

  @Test def aPressAndAReleaseOnOneButtonPressItAndAClickOffItPutsItAway(): Unit = {
    lay(Parties.Nobody, ask = anAsk)
    panel.pointerPressed(panel.x(Join) + 3, panel.y(Join) + 3)
    panel.pointerReleased(panel.x(Decline) + 3, panel.y(Decline) + 3)
    assertTrue("down on one, up on another: nothing", asked.isEmpty)
    panel.pointerPressed(2f, 2f)
    assertFalse(panel.isOpen)
    assertTrue(asked.isEmpty)
    lay(Parties.Nobody)
    click(Close)
    assertFalse(panel.isOpen)
  }

  @Test def theArrowsGoThroughItsButtonsInOrderAndEnterPressesTheOneOn(): Unit = {
    lay(Parties.Nobody, ask = anAsk, nearby = near(1), nearN = 1)
    panel.activateFocused()
    assertTrue(asked.isEmpty)
    panel.navigate(1)
    assertEquals(Join, panel.focus)
    panel.navigate(1)
    assertEquals(Decline, panel.focus)
    panel.navigate(1)
    assertEquals(AskBase, panel.focus)
    panel.navigate(1)
    assertEquals(Close, panel.focus)
    panel.navigate(1)
    assertEquals(Close, panel.focus)
    panel.navigate(-2)
    panel.activateFocused()
    assertEquals(Seq("answer false"), asked.toSeq)
    // The ask gone (answered), what the keyboard was on is forgotten
    lay(Parties.Nobody, nearby = near(1), nearN = 1, fresh = false)
    assertEquals(NoControl, panel.focus)
  }
}
