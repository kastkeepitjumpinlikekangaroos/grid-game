package com.gridgame.client.render

import com.gridgame.common.model.{Npc, QuestDef, QuestLog, QuestState}
import org.junit.Assert._
import org.junit.Test

import scala.collection.mutable

/**
 * The quests' two cards (design/mmo.md, *Quests*; render/QuestPanel), with no window: the talk at
 * each of its stages and what its main button asks at each; laid out inside its card, clear of the
 * middle of any window; a press and a release on one button pressing it, and no other; the quest
 * log's rows in order, a quest given up only on a second press within three seconds; the keyboard
 * about both; and a card put away once we are no longer by whoever it is with.
 */
class QuestPanelTest {
  private val Rats = QuestDef.get(0)
  private val Boars = QuestDef.get(1)
  private val giver = Npc("aldric", 30, 30)
  private val log = new QuestLog
  private var now = 1000L
  private val panel = new QuestPanel(log, () => now)
  private val asked = mutable.Buffer[(String, Int)]()
  panel.onAccept = q => asked += (("accept", q.id.toInt))
  panel.onTurnIn = q => asked += (("turn in", q.id.toInt))
  panel.onAbandon = q => asked += (("abandon", q.id.toInt))

  private def layTalk(w: Float = 1280f, h: Float = 720f): Unit = panel.layoutTalk(w, h, bodyLines = 3, lineH = 23f, bottomClear = 104f)
  private def click(id: Int): Unit = {
    val x = panel.x(id) + panel.w(id) / 2; val y = panel.y(id) + panel.h(id) / 2
    panel.pointerMoved(x, y)
    panel.pointerPressed(x, y)
    panel.pointerReleased(x, y)
  }

  @Test def theTalkIsWithSomeoneTheGameKnowsWhoHasAQuest(): Unit = {
    assertFalse(panel.isOpen)
    assertFalse("nobody", panel.openTalk(null))
    assertFalse("someone the game doesn't know", panel.openTalk(Npc("nobody", 1, 1)))
    assertFalse(panel.isOpen)
    assertTrue(panel.openTalk(giver))
    assertTrue(panel.isTalk)
    assertSame(Rats, panel.quest)
    assertSame(Rats.giver, panel.who)
    assertEquals(giver, panel.npc)
  }

  @Test def theTalksStageIsWhereWeAreWithTheQuestAndItsMainButtonAsksForTheNextStep(): Unit = {
    panel.openTalk(giver)
    assertEquals(QuestPanel.Offer, panel.stage)
    assertTrue("take it, or not now", panel.hasSecondary)
    panel.activateMain()
    assertEquals(Seq(("accept", 0)), asked.toSeq)
    assertFalse("asked, and away: the server's word changes the log, not the card", panel.isOpen)
    assertTrue(log.isEmpty)
    asked.clear()

    log.set(Rats.id, QuestState.Active, Rats.count - 1)
    panel.openTalk(giver)
    assertEquals(QuestPanel.Underway, panel.stage)
    assertFalse("only a way to close it", panel.hasSecondary)
    panel.activateMain()
    assertEquals(Nil, asked.toSeq)
    assertFalse(panel.isOpen)

    log.set(Rats.id, QuestState.Active, Rats.count)
    panel.openTalk(giver)
    assertEquals(QuestPanel.Ready, panel.stage)
    assertTrue(panel.hasSecondary)
    panel.activateMain()
    assertEquals(Seq(("turn in", 0)), asked.toSeq)
    asked.clear()

    log.set(Rats.id, QuestState.Done, Rats.count)
    panel.openTalk(giver)
    assertEquals(QuestPanel.Thanks, panel.stage)
    assertFalse(panel.hasSecondary)
    panel.activateMain()
    assertEquals(Nil, asked.toSeq)
  }

  @Test def theTalkIsLaidOutInsideItsCardClearOfTheMiddleOfTheWindow(): Unit = {
    panel.openTalk(giver)
    for ((w, h) <- Seq((1280f, 720f), (1440f, 900f), (1920f, 1080f), (2560f, 1440f), (1024f, 640f))) {
      layTalk(w, h)
      assertTrue(s"$w x $h: on the window", panel.panelX >= 0 && panel.panelY >= 0 && panel.panelX + panel.panelW <= w && panel.panelY + panel.panelH <= h)
      assertTrue(s"$w x $h: clear of the tray", panel.panelY + panel.panelH <= h - 104f + 0.5f)
      // We are drawn in the middle of the window, and whoever we talk to within a talk of us
      assertTrue(s"$w x $h: clear of the middle, where we stand (from ${panel.panelX})", panel.panelX >= w / 2 + 40f)
      for (id <- Seq(QuestPanel.Primary, QuestPanel.Secondary)) {
        assertTrue(s"$w x $h: button $id in the card", panel.x(id) >= panel.panelX && panel.x(id) + panel.w(id) <= panel.panelX + panel.panelW &&
          panel.y(id) >= panel.panelY && panel.y(id) + panel.h(id) <= panel.panelY + panel.panelH)
        assertEquals(id, panel.controlAt(panel.x(id) + 1f, panel.y(id) + 1f))
      }
      assertTrue("the two apart", panel.x(QuestPanel.Secondary) + panel.w(QuestPanel.Secondary) <= panel.x(QuestPanel.Primary))
      assertTrue("its words under its head, its kills under its words, its buttons under those",
        panel.headY < panel.ruleY && panel.ruleY < panel.titleY && panel.titleY < panel.bodyY && panel.bodyY < panel.objectiveY &&
          panel.objectiveY + QuestPanel.ObjectiveH <= panel.y(QuestPanel.Primary))
    }
    // More words, a taller card
    layTalk()
    val short = panel.panelH
    panel.layoutTalk(1280f, 720f, bodyLines = 6, lineH = 23f, bottomClear = 104f)
    assertEquals(short + 3 * 23f, panel.panelH, 0.01f)
  }

  @Test def aPressAndReleaseOnOneButtonPressesItAndNoOther(): Unit = {
    panel.openTalk(giver)
    layTalk()
    // Down on Accept, dragged off, let go: nothing
    val px = panel.x(QuestPanel.Primary) + 5f; val py = panel.y(QuestPanel.Primary) + 5f
    panel.pointerPressed(px, py)
    assertEquals(QuestPanel.Primary, panel.pressed)
    panel.pointerReleased(panel.panelX + 5f, panel.panelY + 5f)
    assertTrue(panel.isOpen)
    assertEquals(Nil, asked.toSeq)
    // "Not now" closes it and asks nothing
    click(QuestPanel.Secondary)
    assertFalse(panel.isOpen)
    assertEquals(Nil, asked.toSeq)
    // A press off the card puts it away
    panel.openTalk(giver)
    layTalk()
    panel.pointerPressed(10f, 10f)
    assertFalse(panel.isOpen)
    // and one before it has ever been drawn does nothing at all
    panel.openTalk(giver)
    panel.pointerPressed(10f, 10f)
    assertTrue(panel.isOpen)
  }

  @Test def theLogHasARowForEachQuestHeldThoseUnderWayFirst(): Unit = {
    log.set(3, QuestState.Done, QuestDef.get(3).count)
    log.set(Boars.id, QuestState.Active, 4)
    log.set(5, QuestState.Active, QuestDef.get(5).count)
    panel.openLog()
    panel.layoutLog(1280f, 720f)
    assertEquals(3, panel.rows)
    assertEquals(Seq(1, 5, 3), (0 until panel.rows).map(i => panel.rowQuest(i).id.toInt))
    assertEquals(0, panel.hiddenRows)
    // A quest under way can be given up; one handed in can't
    assertTrue(panel.w(QuestPanel.AbandonBase) > 0f && panel.w(QuestPanel.AbandonBase + 1) > 0f)
    assertEquals(0f, panel.w(QuestPanel.AbandonBase + 2), 0f)
    assertTrue("on the window", panel.panelY >= 0 && panel.panelY + panel.panelH <= 720f)
    // Nothing held: no rows, and still a card with a way to close it
    log.clear()
    panel.layoutLog(1280f, 720f)
    assertEquals(0, panel.rows)
    assertTrue(panel.w(QuestPanel.Primary) > 0f)
    // Every quest there is, in a window too short for them: as many as fit, the rest counted
    for (q <- QuestDef.all) log.set(q.id, QuestState.Active, 1)
    panel.layoutLog(1280f, 480f)
    assertTrue(panel.rows < QuestDef.Count && panel.rows >= 1)
    assertEquals(QuestDef.Count, panel.rows + panel.hiddenRows)
    assertTrue(panel.panelY + panel.panelH <= 480f)
  }

  @Test def aLogLongerThanTheWindowScrolls(): Unit = {
    // Every quest there is under way, in a window with room for a few of them
    for (q <- QuestDef.all) log.set(q.id, QuestState.Active, 1)
    panel.openLog()
    def lay(): Unit = panel.layoutLog(1280f, 480f)
    lay()
    val shown = panel.rows
    assertTrue(shown >= 2 && shown < QuestDef.Count)
    assertEquals("from the top", (0, QuestDef.Count - shown), (panel.rowsAbove, panel.rowsBelow))
    assertEquals(0, panel.rowQuest(0).id.toInt)
    // The wheel: a row a notch, and no further than either end
    panel.scroll(2)
    lay()
    assertEquals((2, QuestDef.Count - shown - 2), (panel.rowsAbove, panel.rowsBelow))
    assertEquals("the rows are the log's from there", (2 until 2 + shown).toSeq, (0 until shown).map(panel.rowQuest(_).id.toInt))
    assertEquals("and so is what each row's button gives up", 2 + shown - 1, { click(QuestPanel.AbandonBase + shown - 1); now += 100; click(QuestPanel.AbandonBase + shown - 1); asked.last._2 })
    asked.clear()
    panel.scroll(1000)
    lay()
    assertEquals("to the last row and no further", (QuestDef.Count - shown, 0), (panel.rowsAbove, panel.rowsBelow))
    assertEquals(QuestDef.Count - 1, panel.rowQuest(shown - 1).id.toInt)
    panel.scroll(-1000)
    lay()
    assertEquals(0, panel.rowsAbove)
    // The keyboard's way down the rows brings the row it stops on into view, scrolling no more than
    // it has to
    for (_ <- 0 until shown) panel.navigate(0, 1)
    lay()
    assertEquals((QuestPanel.AbandonBase + shown - 1, 0), (panel.focus, panel.rowsAbove))
    panel.navigate(0, 1)
    lay()
    assertEquals("one row on, the log one row down", (QuestPanel.AbandonBase + shown - 1, 1), (panel.focus, panel.rowsAbove))
    assertEquals(shown, panel.rowQuest(shown - 1).id.toInt)
    // ...and the row it is on gives up the quest it shows
    panel.activateFocused()
    panel.activateFocused()
    assertEquals(Seq(("abandon", shown)), asked.toSeq)
    // Up again, the first row shown, then the one above it scrolled to
    for (_ <- 0 until shown - 1) panel.navigate(0, -1)
    lay()
    assertEquals((QuestPanel.AbandonBase, 1), (panel.focus, panel.rowsAbove))
    panel.navigate(0, -1)
    lay()
    assertEquals((QuestPanel.AbandonBase, 0), (panel.focus, panel.rowsAbove))
    // Down past the last row there is, Close; and up from Close, the last row, scrolled to
    for (_ <- 0 until QuestDef.Count) panel.navigate(0, 1)
    lay()
    assertEquals(QuestPanel.Primary, panel.focus)
    panel.navigate(0, -1)
    lay()
    assertEquals((QuestPanel.AbandonBase + shown - 1, QuestDef.Count - shown), (panel.focus, panel.rowsAbove))
    // The wheel lets go of the row the keyboard was on: the row under it is another quest now
    panel.scroll(-1)
    assertEquals(QuestPanel.NoControl, panel.focus)
    // Opened again, from the top
    panel.close()
    panel.openLog()
    lay()
    assertEquals(0, panel.rowsAbove)
    // A log whose rows all fit doesn't scroll, nor does the talk
    log.clear()
    log.set(Rats.id, QuestState.Active, 1)
    lay()
    panel.scroll(3)
    lay()
    assertEquals((0, 0, 1), (panel.rowsAbove, panel.rowsBelow, panel.rows))
  }

  @Test def aQuestIsGivenUpOnlyOnASecondPressWithinThreeSeconds(): Unit = {
    log.set(Rats.id, QuestState.Active, 10)
    log.set(Boars.id, QuestState.Active, 4)
    panel.openLog()
    panel.layoutLog(1280f, 720f)
    click(QuestPanel.AbandonBase)
    assertTrue(panel.abandonArmedOn(0))
    assertFalse(panel.abandonArmedOn(1))
    assertEquals("armed, not asked", Nil, asked.toSeq)
    // Too late: armed again
    now += QuestPanel.AbandonConfirmMs + 1
    assertFalse(panel.abandonArmedOn(0))
    click(QuestPanel.AbandonBase)
    assertEquals(Nil, asked.toSeq)
    // The other row's button doesn't confirm this one's
    click(QuestPanel.AbandonBase + 1)
    assertEquals(Nil, asked.toSeq)
    assertTrue(panel.abandonArmedOn(1) && !panel.abandonArmedOn(0))
    now += 500
    click(QuestPanel.AbandonBase + 1)
    assertEquals(Seq(("abandon", 1)), asked.toSeq)
    assertTrue("the log stays up: the server's word takes the row away", panel.isLog)
    // Close closes
    click(QuestPanel.Primary)
    assertFalse(panel.isOpen)
  }

  @Test def theKeyboardMovesAboutBothCards(): Unit = {
    panel.openTalk(giver)
    layTalk()
    assertFalse("nothing ringed until the keyboard is used", panel.focusVisible)
    panel.navigate(-1, 0)
    assertTrue(panel.focusVisible)
    assertEquals(QuestPanel.Secondary, panel.focus)
    panel.activateFocused()
    assertFalse("Not now", panel.isOpen)
    assertEquals(Nil, asked.toSeq)
    panel.openTalk(giver)
    layTalk()
    panel.navigate(-1, 0)
    panel.navigate(1, 0)
    assertEquals(QuestPanel.Primary, panel.focus)
    panel.activateFocused()
    assertEquals(Seq(("accept", 0)), asked.toSeq)
    asked.clear()
    // The log: down its rows that can be given up, then Close, and back up
    log.set(Rats.id, QuestState.Active, 10)
    log.set(Boars.id, QuestState.Active, 4)
    log.set(3, QuestState.Done, QuestDef.get(3).count)
    panel.openLog()
    panel.layoutLog(1280f, 720f)
    panel.navigate(0, 1)
    assertEquals(QuestPanel.AbandonBase, panel.focus)
    panel.navigate(0, 1)
    assertEquals(QuestPanel.AbandonBase + 1, panel.focus)
    panel.navigate(0, 1)
    assertEquals("past the row handed in, to Close", QuestPanel.Primary, panel.focus)
    panel.navigate(0, -1)
    assertEquals(QuestPanel.AbandonBase + 1, panel.focus)
    panel.activateFocused()
    panel.activateFocused()
    assertEquals(Seq(("abandon", 1)), asked.toSeq)
    // With the keyboard nowhere, the main key closes it
    panel.openLog()
    panel.layoutLog(1280f, 720f)
    panel.activateMain()
    assertFalse(panel.isOpen)
  }

  @Test def aCardIsPutAwayOnceWeAreNoLongerByWhoeverItIsWith(): Unit = {
    panel.openTalk(giver)
    panel.frame(giver, inWorld = true)
    assertTrue(panel.isOpen)
    panel.frame(Npc("aldric", 30, 30), inWorld = true)
    assertTrue("the same one, as a map loaded again names them", panel.isOpen)
    panel.frame(null, inWorld = true)
    assertFalse("walked off", panel.isOpen)
    panel.openTalk(giver)
    panel.frame(Npc("rowan", 40, 40), inWorld = true)
    assertFalse("by someone else now", panel.isOpen)
    // The log goes with us anywhere, but not out of the world
    panel.openLog()
    panel.frame(null, inWorld = true)
    assertTrue(panel.isLog)
    panel.frame(null, inWorld = false)
    assertFalse(panel.isOpen)
    panel.toggleLog()
    assertTrue(panel.isLog)
    panel.toggleLog()
    assertFalse(panel.isOpen)
  }
}
