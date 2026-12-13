package com.gridgame.client

import com.gridgame.client.game.Quests
import com.gridgame.client.input.{GLKeyboardHandler, GLMouseHandler}
import com.gridgame.client.render.{GameCamera, MatchMenu, QuestPanel}
import com.gridgame.common.WorldRegistry
import com.gridgame.common.model._
import com.gridgame.common.protocol._
import org.junit.Assert._
import org.junit.Test
import org.lwjgl.glfw.GLFW._

/**
 * The MMO's quests as the client keeps them (design/mmo.md, *Quests*; client/game `Quests`), and the
 * keys and the mouse that work them, through the real keyboard and mouse handlers (headless): our
 * log is what our zone's server says and nothing else, each change it tells of said on the HUD and a
 * sync said quietly; whoever we stand by is whom F talks to; taking, handing in and giving up are
 * asked of the zone's server and change nothing here until it answers; the log survives a gate and
 * not a new match; a card's keys work it, any other key puts it away and still does what it does, a
 * click on it works it and a click off it puts it away, and neither is a shot.
 */
class GameClientQuestsTest {
  private val Rats = QuestDef.get(0)
  private val Boars = QuestDef.get(1)
  private val gate = Gate("north", "wildwood", "south", padX = 20, padY = 0, padWidth = 7, padHeight = 6, arriveX = 23, arriveY = 10)
  private val giver = Npc("aldric", 30, 30)
  private val zone: WorldData = {
    val base = WorldData.createEmpty(60, 60)
    new WorldData("The Citadel", 60, 60, base.tiles, base.spawnPoints, "sky",
      Seq(Region("The Citadel", "sky", 30, 30, 20, hub = true)), Seq(gate), null, Nil, Seq(giver))
  }
  private val t = new TestClient(zone)
  private val c = t.client
  private val menu = new MatchMenu()
  private val panel = new QuestPanel(c.questLog)
  panel.onAccept = q => c.acceptQuest(q)
  panel.onTurnIn = q => c.turnInQuest(q)
  panel.onAbandon = q => c.abandonQuest(q)
  private val keys = new GLKeyboardHandler(c, menu, panel)
  private val mouse = new GLMouseHandler(c, new GameCamera(), menu, panel)
  private var seq = 70000

  private def nextSeq(): Int = { seq += 1; seq }

  /** In the world, in the hub's zone, standing at (x, y). */
  private def inTheWorld(x: Int = 32, y: Int = 31): Unit = {
    // A character whose primary neither charges nor is a melee swing: a click that went to the game
    // would show as a shot
    c.selectedCharacterId = CharacterDef.all.find(d => ProjectileDef.get(d.primaryProjectileType).chargeSpeedScaling.isEmpty).get.id.id
    c.joinMmo()
    t.lobby(LobbyAction.JOINED, lobbyId = 40, status = 1)
    t.startMatch(spawn = (x, y))
    c.setMouseWorldPosition(x + 6.0, y)
    t.clearSent()
  }

  private def said(q: QuestDef, state: Byte, kills: Int, change: Byte): Unit =
    t.receive(QuestPacket.state(nextSeq(), t.id, q.id, state, kills, change))
  private def asked: Seq[(Byte, Int)] = t.sent.collect { case q: QuestPacket => (q.getAction, q.getQuest) }
  private def press(key: Int): Unit = keys.invoke(0L, key, 0, GLFW_PRESS, 0)
  private def click(x: Float, y: Float): Unit = {
    mouse.onCursorPos(x, y)
    mouse.onMouseButton(GLFW_MOUSE_BUTTON_LEFT, GLFW_PRESS, 0)
    mouse.onMouseButton(GLFW_MOUSE_BUTTON_LEFT, GLFW_RELEASE, 0)
  }
  /** The talk laid out as the painter lays it out, for a window of 1280 by 720. */
  private def layTalk(): Unit = panel.layoutTalk(1280f, 720f, bodyLines = 3, lineH = 23f, bottomClear = 104f)

  // ── What the server says ──

  @Test def ourLogIsWhatTheZonesServerSays(): Unit = {
    inTheWorld()
    assertTrue(c.questLog.isEmpty)
    assertNull(c.questNotice)
    said(Rats, QuestState.Active, 0, QuestChange.ACCEPTED)
    assertTrue(c.questLog.isActive(Rats.id))
    assertEquals("taken: said on the HUD", Quests.Accepted, c.questNotice.kind)
    assertSame(Rats, c.questNotice.quest)
    assertEquals(s"Quest accepted: ${Rats.title}", c.questNotice.text)
    // A kill counts: the tracker's flash, and no notice of its own
    val before = c.questNotice
    said(Rats, QuestState.Active, 1, QuestChange.PROGRESS)
    assertEquals(1, c.questLog.progress(Rats.id))
    assertEquals(Rats.id.toInt, c.questKillOf)
    assertTrue(c.questKillAt > 0L)
    assertSame("the notice is still the last one", before, c.questNotice)
    // The last of them: back to its giver
    said(Rats, QuestState.Active, Rats.count, QuestChange.PROGRESS)
    assertTrue(c.questLog.isReady(Rats))
    assertEquals(Quests.Ready, c.questNotice.kind)
    assertEquals(s"${Rats.title}: return to ${Rats.giver.name}", c.questNotice.text)
    said(Rats, QuestState.Done, Rats.count, QuestChange.TURNED_IN)
    assertTrue(c.questLog.isDone(Rats.id))
    assertEquals(Quests.Completed, c.questNotice.kind)
    assertFalse(c.questNotice.refusal)
    // Given up: there to take again
    said(Boars, QuestState.Active, 3, QuestChange.ACCEPTED)
    said(Boars, QuestState.None, 0, QuestChange.ABANDONED)
    assertEquals(QuestState.None, c.questLog.state(Boars.id))
    assertEquals(Quests.Abandoned, c.questNotice.kind)
  }

  @Test def anArrivalsLogIsTakenWholeAndQuietly(): Unit = {
    inTheWorld()
    said(Rats, QuestState.Active, 9, QuestChange.ACCEPTED)
    c.questNotice = null
    val version = c.questsVersion
    // The zone says our whole log: forget yours, then each quest held, with nothing announced
    t.receive(QuestPacket.log(nextSeq(), t.id))
    assertTrue("forgotten", c.questLog.isEmpty)
    said(Boars, QuestState.Active, 17, QuestChange.SYNC)
    said(QuestDef.get(3), QuestState.Done, QuestDef.get(3).count, QuestChange.SYNC)
    assertEquals(Seq(QuestLog.Entry(Boars.id, QuestState.Active, 17), QuestLog.Entry(3, QuestState.Done, QuestDef.get(3).count)), c.questLog.entries)
    assertNull("nothing new: nothing said", c.questNotice)
    assertTrue("what is drawn of it is made again", c.questsVersion > version)
  }

  @Test def wordAboutSomeoneElseOrOfNoQuestIsNothing(): Unit = {
    inTheWorld()
    t.receive(QuestPacket.state(nextSeq(), java.util.UUID.randomUUID(), Rats.id, QuestState.Active, 5, QuestChange.ACCEPTED))
    t.receive(QuestPacket.state(nextSeq(), t.id, QuestDef.Count.toByte, QuestState.Active, 5, QuestChange.ACCEPTED))
    t.receive(QuestPacket.state(nextSeq(), t.id, Rats.id, 9.toByte, 5, QuestChange.ACCEPTED))
    // and what only a client says
    t.receive(new QuestPacket(nextSeq(), t.id, QuestAction.ACCEPT, Rats.id))
    assertTrue(c.questLog.isEmpty)
    assertNull(c.questNotice)
  }

  @Test def aRefusalThePlayerCanMendIsSaid(): Unit = {
    inTheWorld()
    t.receive(QuestPacket.refused(nextSeq(), t.id, Rats.id, QuestRefusal.TOO_FAR))
    assertEquals(Quests.TooFar, c.questNotice.kind)
    assertTrue(c.questNotice.refusal)
    assertEquals(s"Too far from ${Rats.giver.name}", c.questNotice.text)
    t.receive(QuestPacket.refused(nextSeq(), t.id, Rats.id, QuestRefusal.NOT_READY))
    assertEquals(Quests.NotReady, c.questNotice.kind)
    // Two requests crossing (taken already, not held) are nothing to tell anyone
    c.questNotice = null
    for (why <- Seq(QuestRefusal.ALREADY, QuestRefusal.NOT_HELD, QuestRefusal.DEAD, QuestRefusal.UNKNOWN))
      t.receive(QuestPacket.refused(nextSeq(), t.id, Rats.id, why))
    assertNull(c.questNotice)
    assertTrue("and a refusal changes nothing", c.questLog.isEmpty)
  }

  // ── Whom we can talk to ──

  @Test def whoeverWeStandByIsWhomWeCanTalkTo(): Unit = {
    inTheWorld(giver.x + Quest.TalkCells.toInt, giver.y)
    assertEquals(giver, c.npcInReach)
    // A cell further off, nobody
    t.receive(new PlayerUpdatePacket(nextSeq(), t.id, Packet.getCurrentTimestamp, new Position(giver.x + Quest.TalkCells.toInt + 1, giver.y),
      0xFF00AA00, characterId = c.selectedCharacterId, serverMoves = 1))
    assertEquals((giver.x + Quest.TalkCells.toInt + 1, giver.y), t.at)
    assertNull(c.npcInReach)
  }

  @Test def nobodyIsTalkedToOutsideTheWorldOrDead(): Unit = {
    // A match on a map with someone standing in it
    t.startMatch(spawn = (31, 31))
    assertNull("no world, no quests", c.npcInReach)
    press(GLFW_KEY_F)
    press(GLFW_KEY_L)
    assertFalse(panel.isOpen)
    c.acceptQuest(Rats)
    assertEquals("and nothing asked", Nil, asked)
  }

  // ── Asking ──

  @Test def takingHandingInAndGivingUpAreAskedOfTheZonesServer(): Unit = {
    inTheWorld()
    c.acceptQuest(Rats)
    assertEquals(Seq((QuestAction.ACCEPT, Rats.id)), asked)
    assertTrue("to the zone's server, as a shot goes", t.sent.collect { case q: QuestPacket => q }.forall(game.MatchConnection.goesToMatch))
    assertTrue("nothing is taken here ahead of its word", c.questLog.isEmpty)
    t.clearSent()
    c.turnInQuest(Rats)
    c.abandonQuest(Boars)
    assertEquals(Seq((QuestAction.TURN_IN, Rats.id), (QuestAction.ABANDON, Boars.id)), asked)
    assertTrue(c.questLog.isEmpty)
  }

  // ── What is kept, and what is forgotten ──

  @Test def ourQuestsSurviveAGateAndNotANewMatch(): Unit = {
    inTheWorld()
    said(Rats, QuestState.Active, 12, QuestChange.ACCEPTED)
    // Through a gate: the cut forgets the zone, not our quests (the next zone says them again)
    t.receive(new GameEventPacket(nextSeq(), t.id, GameEvent.CROSSING, 40.toShort, 0, 0.toShort, 0.toShort, null, CrossingWord.GOING,
      0.toShort, 0.toShort, WorldRegistry.MmoZones.indexOf("wildwood").toByte))
    assertNotNull("crossing", c.zoneChange)
    assertEquals(12, c.questLog.progress(Rats.id))
    assertNull("in neither zone, nobody to talk to", c.npcInReach)
    // The world gone into afresh (a new match of any kind): nothing of them
    t.lobby(LobbyAction.GAME_STARTING)
    assertTrue(c.questLog.isEmpty)
    assertNull(c.questNotice)
    said(Rats, QuestState.Active, 3, QuestChange.ACCEPTED)
    c.returnToLobbyBrowser()
    assertTrue("nor back in the lobby browser", c.questLog.isEmpty)
  }

  // ── The keys ──

  @Test def fTalksToWhoeverWeStandByAndThenTakesTheirQuest(): Unit = {
    inTheWorld()
    press(GLFW_KEY_F)
    assertTrue(panel.isTalk)
    assertSame(Rats, panel.quest)
    assertEquals(QuestPanel.Offer, panel.stage)
    assertEquals("nothing asked by opening it", Nil, asked)
    // F again is its main button: taken (asked of the server), and the card is away
    press(GLFW_KEY_F)
    assertFalse(panel.isOpen)
    assertEquals(Seq((QuestAction.ACCEPT, Rats.id)), asked)
    t.clearSent()
    // Under way: the talk has only a way to close it
    said(Rats, QuestState.Active, 5, QuestChange.ACCEPTED)
    press(GLFW_KEY_F)
    assertEquals(QuestPanel.Underway, panel.stage)
    assertFalse(panel.hasSecondary)
    press(GLFW_KEY_ENTER)
    assertFalse(panel.isOpen)
    assertEquals("and asks nothing", Nil, asked)
    // Every kill made: handed in from the same key
    said(Rats, QuestState.Active, Rats.count, QuestChange.PROGRESS)
    press(GLFW_KEY_F)
    assertEquals(QuestPanel.Ready, panel.stage)
    press(GLFW_KEY_F)
    assertEquals(Seq((QuestAction.TURN_IN, Rats.id)), asked)
    said(Rats, QuestState.Done, Rats.count, QuestChange.TURNED_IN)
    press(GLFW_KEY_F)
    assertEquals(QuestPanel.Thanks, panel.stage)
  }

  @Test def fFarFromAnyoneOpensNothing(): Unit = {
    inTheWorld(giver.x + 12, giver.y)
    press(GLFW_KEY_F)
    assertFalse(panel.isOpen)
  }

  @Test def escPutsACardAwayAndOnlyThenBringsUpTheMenu(): Unit = {
    inTheWorld()
    press(GLFW_KEY_F)
    press(GLFW_KEY_ESCAPE)
    assertFalse("the card is away", panel.isOpen)
    assertFalse("and the menu isn't up", menu.isOpen)
    assertEquals("declined: nothing asked", Nil, asked)
    press(GLFW_KEY_ESCAPE)
    assertTrue(menu.isOpen)
    // The menu up puts a card away
    press(GLFW_KEY_ESCAPE)
    press(GLFW_KEY_L)
    assertTrue(panel.isLog)
    press(GLFW_KEY_ESCAPE)
    press(GLFW_KEY_ESCAPE)
    assertTrue(menu.isOpen)
    assertFalse(panel.isOpen)
  }

  @Test def lBringsUpTheQuestLogAndPutsItAway(): Unit = {
    inTheWorld(10, 10)
    press(GLFW_KEY_L)
    assertTrue(panel.isLog)
    press(GLFW_KEY_L)
    assertFalse(panel.isOpen)
  }

  @Test def aQuestIsGivenUpFromTheLogOnASecondPress(): Unit = {
    inTheWorld(10, 10)
    said(Rats, QuestState.Active, 5, QuestChange.SYNC)
    said(Boars, QuestState.Active, 2, QuestChange.SYNC)
    press(GLFW_KEY_L)
    panel.layoutLog(1280f, 720f)
    assertEquals(2, panel.rows)
    // Down to the second row, Enter, Enter
    press(GLFW_KEY_DOWN)
    press(GLFW_KEY_DOWN)
    assertEquals(QuestPanel.AbandonBase + 1, panel.focus)
    press(GLFW_KEY_ENTER)
    assertTrue("armed", panel.abandonArmedOn(1))
    assertEquals("not yet asked", Nil, asked)
    press(GLFW_KEY_ENTER)
    assertEquals(Seq((QuestAction.ABANDON, Boars.id)), asked)
    assertTrue("the log stays up", panel.isLog)
  }

  @Test def theWheelOverTheLogScrollsItAndNothingElse(): Unit = {
    inTheWorld()
    for (q <- QuestDef.all) c.questLog.set(q.id, QuestState.Active, 1)
    press(GLFW_KEY_L)
    panel.layoutLog(1280f, 480f)
    val shown = panel.rows
    assertTrue(shown < QuestDef.Count)
    // Over the card: a row a notch, down the log as the wheel turns toward us
    mouse.onCursorPos(panel.panelX + 20f, panel.panelY + 20f)
    mouse.onScroll(-1.0)
    panel.layoutLog(1280f, 480f)
    assertEquals(1, panel.rowsAbove)
    // A trackpad's fractions add up to a row
    mouse.onScroll(-0.5)
    panel.layoutLog(1280f, 480f)
    assertEquals(1, panel.rowsAbove)
    mouse.onScroll(-0.5)
    panel.layoutLog(1280f, 480f)
    assertEquals(2, panel.rowsAbove)
    mouse.onScroll(2.0)
    panel.layoutLog(1280f, 480f)
    assertEquals(0, panel.rowsAbove)
    // Off the card, nothing; and nothing went to the game either way
    mouse.onCursorPos(5f, 5f)
    mouse.onScroll(-3.0)
    panel.layoutLog(1280f, 480f)
    assertEquals(0, panel.rowsAbove)
    assertTrue(panel.isLog)
    assertEquals("nothing asked of the server", Nil, asked)
    assertEquals("no shot", Nil, t.sentSpawns)
  }

  @Test def anyOtherKeyPutsACardAwayAndStillDoesWhatItDoes(): Unit = {
    inTheWorld()
    press(GLFW_KEY_F)
    assertTrue(panel.isOpen)
    // Q is taken up to aim, as with no card up
    press(GLFW_KEY_Q)
    assertFalse(panel.isOpen)
    // (taken up to be aimed, or cast at once if it is a slam, a phase or a barrier)
    assertTrue("Q did what Q does", c.aimedAbility == 0 || t.sent.nonEmpty)
    // A key held to walk leaves the card be until we are out of reach (the painter's frame says so)
    press(GLFW_KEY_F)
    assertTrue(panel.isOpen)
    press(GLFW_KEY_LEFT_SHIFT)
    assertTrue("a key that does nothing by itself leaves it", panel.isOpen)
    panel.frame(null, inWorld = true)
    assertFalse("walked off: away by itself", panel.isOpen)
  }

  // ── The mouse ──

  @Test def aClickOnACardWorksItAndFiresNothing(): Unit = {
    inTheWorld()
    press(GLFW_KEY_F)
    layTalk()
    click(panel.x(QuestPanel.Primary) + 10f, panel.y(QuestPanel.Primary) + 10f)
    assertEquals(Seq((QuestAction.ACCEPT, Rats.id)), asked)
    assertFalse(panel.isOpen)
    assertEquals("no shot", Nil, t.sentSpawns)
  }

  @Test def aClickOffACardPutsItAwayAndFiresNothing(): Unit = {
    inTheWorld()
    press(GLFW_KEY_F)
    layTalk()
    click(40f, 300f)
    assertFalse(panel.isOpen)
    assertEquals("declined", Nil, asked)
    assertEquals("and the click that closed it was no shot", Nil, t.sentSpawns)
    // The next click is the game's
    click(40f, 300f)
    assertEquals(1, t.sentSpawns.size)
  }
}
