package com.gridgame.client.render

import com.gridgame.common.model.{CharacterId, Hireling, ItemType, Npc, NpcDef, Pet, QuestDef, QuestLog, QuestState, Shop, Tavern, Townsfolk}
import org.junit.Assert._
import org.junit.Test

import scala.collection.mutable

/**
 * The quests' two cards (design/mmo.md, *Quests*; render/QuestPanel), with no window: the talk at
 * each of its stages and what its main button asks at each; laid out inside its card, clear of the
 * middle of any window; a press and a release on one button pressing it, and no other; the quest
 * log's rows in order, a quest given up only on a second press within three seconds; the keyboard
 * about both; and a card put away once we are no longer by whoever it is with. And a shop's card
 * (design/mmo.md, *Shops*): a keeper's talk is their goods, a row for each with its Buy, each asking for
 * one of its item and staying up for more, the keyboard down the rows, laid out clear of the window's
 * middle and inside the card. And a tavern's (*Taverns*): a barkeep's talk is their drinks, the same. And a
 * hire (*Hirelings*): one of a town's people's, Hire asking for them and Not now putting it away; our own
 * hireling's, Close and a Dismiss that asks only on a second press within three seconds; laid out as the talk
 * is, and put away once we are by someone else or nobody. And a shop's pets (*Pets*): its card's Pets turning it to
 * them and Goods back, Adopt asking for the pet that shop sells, a Let go on each place with a pet in it asking only on
 * a second press within three seconds, the keyboard down them, laid out against the right and put away as we walk off.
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
  panel.onBuy = t => asked += (("buy", t.id.toInt))
  panel.onDrink = d => asked += (("drink", d.id.toInt))
  panel.onHire = who => asked += (("hire", who.getLeastSignificantBits.toInt))
  panel.onDismiss = who => asked += (("dismiss", who.getLeastSignificantBits.toInt))
  panel.onAdopt = p => asked += (("adopt", p.id.toInt))
  panel.onLetGo = place => asked += (("let go", place))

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

  // ── A shop's card ────────────────────────────────────────────────────────

  private val flint = Npc(NpcDef.keeperOf("citadel_shop").key, 11, 4)
  private def layShop(w: Float = 1280f, h: Float = 720f): Unit = panel.layoutShop(w, h, bodyLines = 2, lineH = 23f, bottomClear = 104f)

  @Test def aKeepersTalkIsTheirShopsGoods(): Unit = {
    assertTrue(panel.openTalk(flint))
    assertTrue(panel.isShop)
    assertFalse(panel.isTalk || panel.isLog)
    assertEquals(flint, panel.npc)
    assertSame(flint.who, panel.who)
    assertNull("no quest", panel.quest)
    assertFalse(panel.hasSecondary)
    // Nobody who keeps a shop: no shop
    panel.close()
    assertFalse(panel.openShop(giver))
    assertFalse(panel.openShop(null))
    assertFalse(panel.isOpen)
  }

  @Test def eachRowsBuyAsksForOneOfItsItemAndTheCardStaysUp(): Unit = {
    panel.openTalk(flint)
    layShop()
    for (i <- Shop.Goods.indices) click(QuestPanel.BuyBase + i)
    assertEquals(Shop.Goods.map(t => ("buy", t.id.toInt)), asked.toSeq)
    assertTrue("up for more: the server's word changes the purse, not the card", panel.isShop)
    for (i <- Shop.Goods.indices) assertSame(Shop.Goods(i), panel.goodsAt(i))
    // Close closes it, and asks nothing
    asked.clear()
    click(QuestPanel.Primary)
    assertFalse(panel.isOpen)
    assertTrue(asked.isEmpty)
  }

  @Test def theKeyboardGoesDownTheRowsAndBuysWhatItIsOn(): Unit = {
    panel.openTalk(flint)
    layShop()
    assertFalse("nothing on the keyboard until it is used", panel.focusVisible)
    panel.navigate(0, 1)
    assertEquals(QuestPanel.BuyBase, panel.focus)
    panel.activateMain()
    panel.navigate(0, 1)
    panel.activateFocused()
    assertEquals(Seq(("buy", ItemType.Heart.id.toInt), ("buy", ItemType.Star.id.toInt)), asked.toSeq)
    // Down past the last row is Close, and no further; back up is the last row
    for (_ <- 1 to 10) panel.navigate(0, 1)
    assertEquals(QuestPanel.Primary, panel.focus)
    panel.navigate(0, -1)
    assertEquals(QuestPanel.BuyBase + Shop.Goods.size - 1, panel.focus)
    for (_ <- 1 to Shop.Goods.size - 1) panel.navigate(0, -1)
    assertEquals("up to the first row", QuestPanel.BuyBase, panel.focus)
    // ...and up past it is its Pets, at its head (design/mmo.md, *Pets*), and no further
    for (_ <- 1 to 10) panel.navigate(0, -1)
    assertEquals("no further up than its Pets", QuestPanel.Secondary, panel.focus)
    // Without the keyboard, F again closes it, as the log
    panel.close(); panel.openTalk(flint); layShop()
    asked.clear()
    panel.activateMain()
    assertFalse(panel.isOpen)
    assertTrue(asked.isEmpty)
  }

  @Test def theShopsCardIsLaidOutAgainstTheRightClearOfTheMiddleAndItsControlsInsideIt(): Unit = {
    for ((w, h) <- Seq((1280f, 720f), (1920f, 1080f), (2560f, 1440f), (1024f, 640f))) {
      panel.openTalk(flint)
      layShop(w, h)
      assertTrue(s"$w x $h: against the right", panel.panelX + panel.panelW <= w - 16f)
      assertTrue(s"$w x $h: clear of the middle, where we and the keeper stand", panel.panelX > w / 2 + 30f || w < 1100f)
      assertTrue(s"$w x $h: on the window", panel.panelY >= 16f && panel.panelY + panel.panelH <= h)
      val ids = QuestPanel.Primary +: Shop.Goods.indices.map(QuestPanel.BuyBase + _)
      for (id <- ids) {
        assertTrue(s"$w x $h: control $id inside the card",
          panel.x(id) >= panel.panelX && panel.x(id) + panel.w(id) <= panel.panelX + panel.panelW &&
            panel.y(id) >= panel.panelY && panel.y(id) + panel.h(id) <= panel.panelY + panel.panelH)
        assertEquals(id, panel.controlAt(panel.x(id) + 2, panel.y(id) + 2))
      }
      // The rows one under another, none over the next
      for (i <- 1 until Shop.Goods.size)
        assertTrue(panel.y(QuestPanel.BuyBase + i) >= panel.y(QuestPanel.BuyBase + i - 1) + panel.h(QuestPanel.BuyBase + i - 1))
      assertTrue("Close under the rows", panel.y(QuestPanel.Primary) > panel.y(QuestPanel.BuyBase + Shop.Goods.size - 1))
      panel.close()
    }
  }

  @Test def theShopIsPutAwayAsWeWalkOffAndAClickOffItClosesIt(): Unit = {
    panel.openTalk(flint)
    layShop()
    panel.frame(flint, inWorld = true)
    assertTrue(panel.isShop)
    panel.frame(null, inWorld = true)
    assertFalse("walked off", panel.isOpen)
    panel.openTalk(flint); layShop()
    panel.frame(giver, inWorld = true)
    assertFalse("by someone else", panel.isOpen)
    panel.openTalk(flint); layShop()
    panel.pointerPressed(10f, 10f)
    assertFalse("a click off it", panel.isOpen)
    assertTrue(asked.isEmpty)
  }

  // ── A shop's pets ────────────────────────────────────────────────────────

  private def layPets(ours: Array[Byte], w: Float = 1280f, h: Float = 720f): Unit =
    panel.layoutPets(w, h, descLines = 2, lineH = 23f, bottomClear = 104f, ours)
  private val Corgi = Pet.all.find(_.key == "corgi").get
  private def pets(ids: Int*): Array[Byte] = { val a = Pet.none; ids.zipWithIndex.foreach { case (p, i) => a(i) = p.toByte }; a }

  @Test def aShopsPetsAreAButtonAtTheHeadOfItsCardAndGoodsTakesItBack(): Unit = {
    panel.openTalk(flint)
    layShop()
    assertTrue("its Pets at its head, over the rows", panel.y(QuestPanel.Secondary) + panel.h(QuestPanel.Secondary) <= panel.y(QuestPanel.BuyBase))
    click(QuestPanel.Secondary)
    assertTrue("its pets", panel.isPets)
    assertEquals(flint, panel.npc)
    assertSame("the pet this keeper's shop sells: the Citadel's", Corgi, panel.petForSale)
    assertTrue(asked.isEmpty)
    layPets(pets())
    click(QuestPanel.Secondary)
    assertTrue("Goods: back to the shop's", panel.isShop)
    assertEquals(flint, panel.npc)
    // A barkeep has no pets, nor anyone who keeps no shop
    assertFalse(panel.openPets(Npc(NpcDef.keeperOf("citadel_tavern").key, 5, 4)))
    assertFalse(panel.openPets(giver))
    assertFalse(panel.openPets(null))
  }

  @Test def adoptAsksForThePetThatShopSellsAndTheCardStaysUp(): Unit = {
    // Each keeper's shop its own town's pet
    for (k <- NpcDef.keepers.filter(_.keepsShop)) {
      asked.clear()
      val npc = Npc(k.key, 11, 4)
      assertTrue(panel.openPets(npc))
      layPets(pets(1))
      click(QuestPanel.BuyBase)
      assertEquals(Seq(("adopt", Pet.soldBy(k).id.toInt)), asked.toSeq)
      assertTrue(s"${k.name}'s: up for more", panel.isPets)
      panel.close()
    }
    assertEquals("fourteen shops, fourteen pets", Pet.all.size, NpcDef.keepers.filter(_.keepsShop).map(Pet.soldBy).distinct.size)
  }

  @Test def letGoIsOnEachPlaceWithAPetAndAsksOnlyOnASecondPressWithinThreeSeconds(): Unit = {
    panel.openPets(flint)
    layPets(pets(1, 0, 11))
    assertTrue("a Let go for each pet", panel.w(QuestPanel.BuyBase + 1) > 0f && panel.w(QuestPanel.BuyBase + 3) > 0f)
    assertEquals("none for an empty place", 0f, panel.w(QuestPanel.BuyBase + 2), 0f)
    click(QuestPanel.BuyBase + 3)
    assertTrue("pressed once: nothing yet", asked.isEmpty)
    assertTrue(panel.letGoArmedOn(2))
    assertFalse(panel.letGoArmedOn(0))
    click(QuestPanel.BuyBase + 3)
    assertEquals(Seq(("let go", 2)), asked.toSeq)
    assertFalse(panel.letGoArmedOn(2))
    asked.clear()
    // Three seconds and the first press is forgotten
    click(QuestPanel.BuyBase + 1)
    now += QuestPanel.AbandonConfirmMs
    assertFalse(panel.letGoArmedOn(0))
    click(QuestPanel.BuyBase + 1)
    assertTrue("a first press again", asked.isEmpty)
    now += QuestPanel.AbandonConfirmMs - 1
    click(QuestPanel.BuyBase + 1)
    assertEquals(Seq(("let go", 0)), asked.toSeq)
    assertTrue("the card stays up", panel.isPets)
  }

  @Test def theKeyboardGoesDownAdoptEachLetGoGoodsAndClose(): Unit = {
    panel.openPets(flint)
    layPets(pets(0, 5, 0))
    assertFalse(panel.focusVisible)
    panel.navigate(0, 1)
    assertEquals("Adopt first", QuestPanel.BuyBase, panel.focus)
    panel.navigate(0, 1)
    assertEquals("the one Let go there is", QuestPanel.BuyBase + 2, panel.focus)
    panel.navigate(0, 1)
    assertEquals(QuestPanel.Secondary, panel.focus)
    panel.navigate(0, 1)
    assertEquals(QuestPanel.Primary, panel.focus)
    panel.navigate(0, 1)
    assertEquals("no further", QuestPanel.Primary, panel.focus)
    for (_ <- 1 to 3) panel.navigate(0, -1)
    assertEquals(QuestPanel.BuyBase, panel.focus)
    panel.activateFocused()
    assertEquals(Seq(("adopt", Corgi.id.toInt)), asked.toSeq)
    panel.activateMain()
    assertEquals("F presses what the keyboard is on", Seq(("adopt", Corgi.id.toInt), ("adopt", Corgi.id.toInt)), asked.toSeq)
  }

  @Test def thePetsCardIsLaidOutAgainstTheRightItsControlsInsideItAndPutAwayAsWeWalkOff(): Unit = {
    for ((w, h) <- Seq((1280f, 720f), (1920f, 1080f), (2560f, 1440f), (1024f, 640f)); have <- 0 to Pet.MostAtOnce) {
      panel.openPets(flint)
      val ours = pets(Seq(1, 7, 13).take(have): _*)
      layPets(ours, w, h)
      assertTrue(s"$w x $h: against the right", panel.panelX + panel.panelW <= w - 16f)
      assertTrue(s"$w x $h: clear of the middle", panel.panelX > w / 2 + 30f || w < 1100f)
      assertTrue(s"$w x $h: on the window, clear of the tray", panel.panelY >= 16f && panel.panelY + panel.panelH <= h - 104f + 0.5f)
      val ids = Seq(QuestPanel.Primary, QuestPanel.Secondary, QuestPanel.BuyBase) ++ (0 until have).map(QuestPanel.BuyBase + 1 + _)
      for (id <- ids) {
        assertTrue(s"$w x $h: control $id inside the card",
          panel.x(id) >= panel.panelX && panel.x(id) + panel.w(id) <= panel.panelX + panel.panelW &&
            panel.y(id) >= panel.panelY && panel.y(id) + panel.h(id) <= panel.panelY + panel.panelH)
        assertEquals(id, panel.controlAt(panel.x(id) + 2, panel.y(id) + 2))
      }
      for (a <- ids; b <- ids if a < b)
        assertFalse(s"$w x $h: $a and $b apart",
          panel.x(a) < panel.x(b) + panel.w(b) && panel.x(b) < panel.x(a) + panel.w(a) &&
            panel.y(a) < panel.y(b) + panel.h(b) && panel.y(b) < panel.y(a) + panel.h(a))
      panel.close()
    }
    panel.openPets(flint)
    layPets(pets(1))
    panel.frame(flint, inWorld = true)
    assertTrue(panel.isPets)
    panel.frame(null, inWorld = true)
    assertFalse("walked off", panel.isOpen)
    panel.openPets(flint); layPets(pets(1))
    panel.frame(giver, inWorld = true)
    assertFalse("by someone else", panel.isOpen)
  }

  // ── A tavern's card ──────────────────────────────────────────────────────

  private val garrick = Npc(NpcDef.keeperOf("citadel_tavern").key, 5, 4)
  private def layTavern(w: Float = 1280f, h: Float = 720f): Unit =
    panel.layoutTavern(w, h, bodyLines = 2, lineH = 23f, bottomClear = 104f)

  @Test def aBarkeepsTalkIsTheirDrinks(): Unit = {
    assertTrue(panel.openTalk(garrick))
    assertTrue(panel.isTavern)
    assertFalse(panel.isTalk || panel.isLog || panel.isShop)
    assertSame(garrick.who, panel.who)
    assertNull("no quest", panel.quest)
    // Nobody who keeps a tavern: no tavern; and a shopkeeper's talk is still their goods
    panel.close()
    assertFalse(panel.openTavern(giver))
    assertFalse(panel.openTavern(flint))
    assertFalse(panel.openTavern(null))
    assertTrue(panel.openTalk(flint))
    assertTrue(panel.isShop)
  }

  @Test def aDrinkAsksForOneAndTheCardStaysUpForAnother(): Unit = {
    panel.openTalk(garrick)
    layTavern()
    for (i <- Tavern.Drinks.indices) click(QuestPanel.BuyBase + i)
    click(QuestPanel.BuyBase)
    assertEquals(Tavern.Drinks.map(d => ("drink", d.id.toInt)) :+ (("drink", Tavern.Beer.id.toInt)), asked.toSeq)
    assertTrue("up for another", panel.isTavern)
    for (i <- Tavern.Drinks.indices) assertSame(Tavern.Drinks(i), panel.drinkAt(i))
    // The keyboard: onto the first row, and down past the last is Close
    panel.navigate(0, 1)
    assertEquals(QuestPanel.BuyBase, panel.focus)
    for (_ <- 1 to 5) panel.navigate(0, 1)
    assertEquals(QuestPanel.Primary, panel.focus)
    panel.navigate(0, -1)
    assertEquals(QuestPanel.BuyBase + Tavern.Drinks.size - 1, panel.focus)
    asked.clear()
    panel.activateMain()
    assertEquals(Seq(("drink", Tavern.Drinks.last.id.toInt)), asked.toSeq)
    // Close closes it, and asks nothing
    asked.clear()
    click(QuestPanel.Primary)
    assertFalse(panel.isOpen)
    assertTrue(asked.isEmpty)
  }

  @Test def theTavernsCardIsLaidOutAgainstTheRightAndPutAwayAsWeWalkOff(): Unit = {
    for ((w, h) <- Seq((1280f, 720f), (1920f, 1080f), (2560f, 1440f), (1024f, 640f))) {
      panel.openTalk(garrick)
      layTavern(w, h)
      assertTrue(s"$w x $h: against the right", panel.panelX + panel.panelW <= w - 16f)
      assertTrue(s"$w x $h: clear of the middle", panel.panelX > w / 2 + 30f || w < 1100f)
      assertTrue(s"$w x $h: on the window", panel.panelY >= 16f && panel.panelY + panel.panelH <= h)
      for (id <- QuestPanel.Primary +: Tavern.Drinks.indices.map(QuestPanel.BuyBase + _)) {
        assertTrue(s"$w x $h: control $id inside the card",
          panel.x(id) >= panel.panelX && panel.x(id) + panel.w(id) <= panel.panelX + panel.panelW &&
            panel.y(id) >= panel.panelY && panel.y(id) + panel.h(id) <= panel.panelY + panel.panelH)
        assertEquals(id, panel.controlAt(panel.x(id) + 2, panel.y(id) + 2))
      }
      assertTrue("Close under the rows", panel.y(QuestPanel.Primary) > panel.y(QuestPanel.BuyBase + Tavern.Drinks.size - 1))
      panel.close()
    }
    panel.openTalk(garrick); layTavern()
    panel.frame(garrick, inWorld = true)
    assertTrue(panel.isTavern)
    panel.frame(null, inWorld = true)
    assertFalse("walked off", panel.isOpen)
    panel.openTalk(garrick); layTavern()
    panel.frame(garrick, inWorld = false)
    assertFalse("out of the world", panel.isOpen)
  }

  @Test def aHireAsksForOneOfATownsPeopleAndNotNowPutsItAway(): Unit = {
    val folk = Townsfolk.id(4)
    assertFalse("nobody", panel.openHire(null, CharacterId.Monk.id, own = false))
    assertTrue(panel.openHire(folk, CharacterId.Monk.id, own = false))
    assertTrue(panel.isHire)
    assertFalse(panel.ownHire)
    assertTrue("hire, or not now", panel.hasSecondary)
    layTalk()
    assertTrue("laid out as the talk is: clear of the middle", panel.panelX > 1280f / 2)
    for (id <- Seq(QuestPanel.Primary, QuestPanel.Secondary)) {
      assertTrue(panel.x(id) >= panel.panelX && panel.x(id) + panel.w(id) <= panel.panelX + panel.panelW)
      assertTrue(panel.y(id) >= panel.panelY && panel.y(id) + panel.h(id) <= panel.panelY + panel.panelH)
    }
    click(QuestPanel.Secondary)
    assertFalse("not now", panel.isOpen)
    assertTrue(asked.isEmpty)
    panel.openHire(folk, CharacterId.Monk.id, own = false); layTalk()
    click(QuestPanel.Primary)
    assertEquals(Seq(("hire", folk.getLeastSignificantBits.toInt)), asked.toSeq)
    assertFalse("asked, and away", panel.isOpen)
    // F does the same
    panel.openHire(folk, CharacterId.Monk.id, own = false)
    panel.activateMain()
    assertEquals(2, asked.size)
  }

  @Test def ourHirelingsCardDismissesOnlyOnASecondPress(): Unit = {
    val ours = Hireling.id(2)
    panel.openHire(ours, CharacterId.Monk.id, own = true); layTalk()
    assertTrue(panel.ownHire)
    click(QuestPanel.Secondary)
    assertTrue("armed, and nothing asked", panel.dismissArmed && asked.isEmpty)
    assertTrue(panel.isOpen)
    now += QuestPanel.AbandonConfirmMs
    assertFalse("its three seconds are up", panel.dismissArmed)
    click(QuestPanel.Secondary)
    assertTrue(asked.isEmpty)
    now += 1000
    click(QuestPanel.Secondary)
    assertEquals("theirs", Seq(("dismiss", ours.getLeastSignificantBits.toInt)), asked.toSeq)
    assertFalse(panel.isOpen)
    // Close asks nothing
    panel.openHire(ours, CharacterId.Monk.id, own = true); layTalk()
    click(QuestPanel.Primary)
    assertFalse(panel.isOpen)
    assertEquals(1, asked.size)
  }

  @Test def aHireStaysUpWhileWhoeverItIsForIsInReachAndNoLonger(): Unit = {
    // Whether they are still in reach is the client's to say (GameClient.inHireReach), whoever else is nearer
    // (GameClientHireTest): the card keeps to it
    val folk = Townsfolk.id(4)
    panel.openHire(folk, CharacterId.Monk.id, own = false); layTalk()
    panel.frame(null, inWorld = true, hireStillInReach = true)
    assertTrue("still by them", panel.isOpen)
    assertEquals("and still about them", folk, panel.hireOf)
    panel.frame(null, inWorld = true, hireStillInReach = false)
    assertFalse("out of reach", panel.isOpen)
    panel.openHire(folk, CharacterId.Monk.id, own = false); layTalk()
    panel.frame(null, inWorld = false, hireStillInReach = true)
    assertFalse("out of the world", panel.isOpen)
  }
}
