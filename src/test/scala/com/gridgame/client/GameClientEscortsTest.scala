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
 * The MMO's escorts as the client keeps them (design/mmo.md, *Escorts*; client/game `Quests`), through the
 * real keyboard handler (headless): who walks with us is whom the zone's server says, by the id they go by
 * there, and nobody once it says otherwise; each change said on the HUD (taken, fallen and failed, home,
 * someone already walking with us, and them out with someone else), home putting up their thanks once; a
 * traveller out with anyone, us or someone else (as the zone says: AWAY), or home with us, no longer
 * stands where they waited, for us, and nobody talks to them there; fallen, they are back, and F offers
 * them afresh; a gate keeps the escort, forgets which of the zone left's travellers are out, and the next
 * zone says who walks with us; a new match forgets it all.
 */
class GameClientEscortsTest {
  private def escortOf(key: String): QuestDef = QuestDef.all.find(q => q.isEscort && q.giver.key == key).get
  private val Nessa = escortOf("nessa")
  private val Brand = escortOf("brand")
  private val gate = Gate("north", "wildwood", "south", padX = 20, padY = 0, padWidth = 7, padHeight = 6, arriveX = 23, arriveY = 10)
  private val waits = Npc("nessa", 30, 30)
  private val zone: WorldData = {
    val base = WorldData.createEmpty(60, 60)
    new WorldData("The Citadel", 60, 60, base.tiles, base.spawnPoints, "sky",
      Seq(Region("The Citadel", "sky", 30, 30, 20, hub = true)), Seq(gate), null, Nil, Seq(waits))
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
  private var seq = 80000
  private def nextSeq(): Int = { seq += 1; seq }

  private def inTheWorld(x: Int = waits.x + 2, y: Int = waits.y): Unit = {
    c.selectedCharacterId = CharacterId.Wizard.id
    c.joinMmo()
    t.lobby(LobbyAction.JOINED, lobbyId = 40, status = 1)
    t.startMatch(spawn = (x, y))
    t.clearSent()
  }

  private def said(q: QuestDef, state: Byte, progress: Int, change: Byte, walking: java.util.UUID = null): Unit =
    t.receive(QuestPacket.state(nextSeq(), t.id, q.id, state, progress, change, walking))
  private def asked: Seq[(Byte, Byte)] = t.sent.collect { case q: QuestPacket => (q.getAction, q.getQuest) }
  private def press(key: Int): Unit = keys.invoke(0L, key, 0, GLFW_PRESS, 0)

  @Test def whoWalksWithUsIsWhomTheZonesServerSays(): Unit = {
    inTheWorld()
    assertNull(c.escortId)
    val her = Escort.id(1, Nessa.giver)
    said(Nessa, QuestState.Active, Escort.With, QuestChange.ACCEPTED, her)
    assertEquals(her, c.escortId)
    assertTrue(c.questLog.isWith(Nessa))
    assertEquals(Quests.EscortWith, c.questNotice.kind)
    assertEquals("Nessa walks with you: take them home to The Necropolis", c.questNotice.text)
    assertFalse(c.questNotice.badNews)
    // Fallen: the escort failed, nobody walks with us, and it is bad news
    said(Nessa, QuestState.None, 0, QuestChange.LOST)
    assertNull(c.escortId)
    assertEquals(QuestState.None, c.questLog.state(Nessa.id))
    assertEquals(Quests.EscortLost, c.questNotice.kind)
    assertEquals("Nessa fell: escort failed. They went back to The Citadel", c.questNotice.text)
    assertTrue(c.questNotice.badNews)
    assertFalse("but no refusal", c.questNotice.refusal)
    // Taken afresh, by another id
    val again = Escort.id(2, Nessa.giver)
    said(Nessa, QuestState.Active, Escort.With, QuestChange.ACCEPTED, again)
    assertEquals(again, c.escortId)
    assertEquals(Quests.EscortWith, c.questNotice.kind)
    // Home: done and paid, and their thanks to put up once
    assertNull(c.escortHome)
    said(Nessa, QuestState.Done, Escort.With, QuestChange.DELIVERED)
    assertNull(c.escortId)
    assertTrue(c.questLog.isDone(Nessa.id))
    assertEquals(Quests.EscortHome, c.questNotice.kind)
    assertEquals(s"Nessa is home: ${Nessa.title} complete (+${Nessa.reward} gold)", c.questNotice.text)
    assertNotNull(c.escortHome)
    assertSame(Nessa, c.escortHome.quest)
  }

  @Test def aRefusalForAnotherWhileOneWalksWithUsNamesWhoWalksWithUs(): Unit = {
    inTheWorld()
    said(Nessa, QuestState.Active, Escort.With, QuestChange.ACCEPTED, Escort.id(1, Nessa.giver))
    t.receive(QuestPacket.refused(nextSeq(), t.id, Brand.id, QuestRefusal.ESCORTING))
    assertEquals(Quests.Escorting, c.questNotice.kind)
    assertTrue(c.questNotice.refusal)
    assertEquals("Nessa is walking with you already", c.questNotice.text)
    // Nowhere for them to stand is nothing a player can mend
    c.questNotice = null
    t.receive(QuestPacket.refused(nextSeq(), t.id, Nessa.id, QuestRefusal.NO_ROOM))
    assertNull(c.questNotice)
    // Out with someone else: whoever wants them has to take them from whoever that is
    t.receive(QuestPacket.refused(nextSeq(), t.id, Brand.id, QuestRefusal.TAKEN))
    assertEquals(Quests.Taken, c.questNotice.kind)
    assertTrue(c.questNotice.refusal)
    assertEquals("Someone else is taking Brand home", c.questNotice.text)
  }

  @Test def aTravellerWalkingWithUsOrHomeNoLongerStandsWhereTheyWaitedForUs(): Unit = {
    inTheWorld()
    assertTrue(c.standsHere(Nessa.giver))
    assertEquals("by her, she is whom we talk to", waits, c.npcInReach)
    said(Nessa, QuestState.Active, Escort.With, QuestChange.ACCEPTED, Escort.id(1, Nessa.giver))
    assertFalse("she walks with us", c.standsHere(Nessa.giver))
    assertNull("nobody to talk to where she was", c.npcInReach)
    press(GLFW_KEY_F)
    assertFalse("F opens nothing there", panel.isOpen)
    // Fallen, she is back there, and is talked to
    said(Nessa, QuestState.None, 0, QuestChange.LOST)
    assertTrue(c.standsHere(Nessa.giver))
    assertEquals(waits, c.npcInReach)
    // Home, she is no longer there
    said(Nessa, QuestState.Done, Escort.With, QuestChange.DELIVERED)
    assertFalse(c.standsHere(Nessa.giver))
    assertNull(c.npcInReach)
    // Someone with a quest to kill stands where they stand whatever we are about with them
    val aldric = QuestDef.get(0).giver
    said(QuestDef.get(0), QuestState.Done, QuestDef.get(0).count, QuestChange.TURNED_IN)
    assertTrue(c.standsHere(aldric))
  }

  @Test def fOffersAFallenTravellerAfresh(): Unit = {
    inTheWorld()
    press(GLFW_KEY_F)
    assertTrue(panel.isTalk)
    assertSame(Nessa, panel.quest)
    assertEquals(QuestPanel.Offer, panel.stage)
    press(GLFW_KEY_F)
    assertEquals("asked to take her", Seq((QuestAction.ACCEPT, Nessa.id)), asked)
    t.clearSent()
    said(Nessa, QuestState.Active, Escort.With, QuestChange.ACCEPTED, Escort.id(1, Nessa.giver))
    said(Nessa, QuestState.None, 0, QuestChange.LOST)
    press(GLFW_KEY_F)
    assertTrue(panel.isTalk)
    assertEquals("offered afresh, as to anyone", QuestPanel.Offer, panel.stage)
    assertTrue("or not now", panel.hasSecondary)
    press(GLFW_KEY_F)
    assertEquals("asked to take her", Seq((QuestAction.ACCEPT, Nessa.id)), asked)
    assertFalse(panel.isOpen)
  }

  @Test def aTravellerOutWithSomeoneElseStandsNowhereAndIsTalkedToByNobody(): Unit = {
    inTheWorld()
    val someone = java.util.UUID.randomUUID()
    assertFalse(c.travellerOut(Nessa))
    // The zone says she is out with someone: her spot empty for us too, and nobody to talk to there
    t.receive(QuestPacket.away(nextSeq(), Nessa.id, someone))
    assertTrue(c.travellerOut(Nessa))
    assertFalse(c.standsHere(Nessa.giver))
    assertNull(c.npcInReach)
    press(GLFW_KEY_F)
    assertFalse("F opens nothing there", panel.isOpen)
    assertNull("and nothing of ours is said", c.questNotice)
    // Back where she waits: there again, to be taken
    t.receive(QuestPacket.away(nextSeq(), Nessa.id, null))
    assertFalse(c.travellerOut(Nessa))
    assertTrue(c.standsHere(Nessa.giver))
    assertEquals(waits, c.npcInReach)
    // A gate's cut forgets the zone left's word: the next says its own as we arrive
    t.receive(QuestPacket.away(nextSeq(), Nessa.id, someone))
    t.receive(new GameEventPacket(nextSeq(), t.id, GameEvent.CROSSING, 40.toShort, 0, 0.toShort, 0.toShort, null, CrossingWord.GOING,
      0.toShort, 0.toShort, WorldRegistry.MmoZones.indexOf("wildwood").toByte))
    assertFalse(c.travellerOut(Nessa))
    // ...and a new match
    t.receive(QuestPacket.away(nextSeq(), Nessa.id, someone))
    t.lobby(LobbyAction.GAME_STARTING)
    assertFalse(c.travellerOut(Nessa))
  }

  @Test def aGateKeepsTheEscortAndTheNextZoneSaysWhoWalksWithUs(): Unit = {
    inTheWorld()
    said(Nessa, QuestState.Active, Escort.With, QuestChange.ACCEPTED, Escort.id(1, Nessa.giver))
    t.receive(new GameEventPacket(nextSeq(), t.id, GameEvent.CROSSING, 40.toShort, 0, 0.toShort, 0.toShort, null, CrossingWord.GOING,
      0.toShort, 0.toShort, WorldRegistry.MmoZones.indexOf("wildwood").toByte))
    assertTrue("kept through the cut", c.questLog.isWith(Nessa))
    // The next zone: our whole log again, and who walks with us there
    val there = Escort.id(1, Nessa.giver)
    t.receive(QuestPacket.log(nextSeq(), t.id))
    assertNull(c.escortId)
    c.questNotice = null
    said(Nessa, QuestState.Active, Escort.With, QuestChange.SYNC, there)
    assertEquals(there, c.escortId)
    assertNull("nothing new: nothing said", c.questNotice)
  }

  @Test def theWayHomeIsTheGateOutOfTheZoneWeAreIn(): Unit = {
    inTheWorld()
    assertNull("nobody walks with us", c.escortNextGate)
    said(Nessa, QuestState.Active, Escort.With, QuestChange.ACCEPTED, Escort.id(1, Nessa.giver))
    c.zoneHere = "citadel"
    assertEquals("the Citadel's west gate to the Necropolis", "west", c.escortNextGate)
    c.zoneHere = "tundra"
    assertEquals("south", c.escortNextGate)
    c.zoneHere = "necropolis"
    assertNull("home: into its town", c.escortNextGate)
    c.zoneHere = "citadel_tavern"
    assertNull("inside a building: out by its door", c.escortNextGate)
  }

  @Test def aNewMatchForgetsWhoWalksWithUs(): Unit = {
    inTheWorld()
    said(Nessa, QuestState.Active, Escort.With, QuestChange.ACCEPTED, Escort.id(1, Nessa.giver))
    said(Nessa, QuestState.Done, Escort.With, QuestChange.DELIVERED)
    said(Brand, QuestState.Active, Escort.With, QuestChange.ACCEPTED, Escort.id(2, Brand.giver))
    t.lobby(LobbyAction.GAME_STARTING)
    assertNull(c.escortId)
    assertNull(c.escortHome)
    assertTrue(c.questLog.isEmpty)
  }

  @Test def aTravellersThanksStayUpUntilPutAwayOrWeWalkUpToSomeone(): Unit = {
    var now = 1000L
    val home = new QuestLog
    home.set(Nessa.id, QuestState.Done, Escort.With)
    val p = new QuestPanel(home, () => now)
    p.openArrival(Nessa)
    assertTrue(p.isTalk)
    assertTrue(p.isArrival)
    assertSame(Nessa.giver, p.who)
    assertSame(Nessa, p.quest)
    assertEquals("their words as they came home", QuestPanel.Thanks, p.stage)
    assertFalse("one button: close", p.hasSecondary)
    // Nobody to stand by: up all the same
    p.frame(null, inWorld = true)
    assertTrue(p.isOpen)
    // Walking up to someone puts it away
    p.frame(waits, inWorld = true)
    assertFalse(p.isOpen)
    // ...but not whoever we stood by as it came up (home in their town, by its quest givers)
    p.openArrival(Nessa)
    p.frame(waits, inWorld = true)
    assertTrue(p.isOpen)
    p.frame(null, inWorld = true)
    assertTrue(p.isOpen)
    p.frame(Npc("brand", 40, 40), inWorld = true)
    assertFalse(p.isOpen)
    // ...and so does its time running out
    p.openArrival(Nessa)
    now += QuestPanel.ArrivalMs - 1
    p.frame(null, inWorld = true)
    assertTrue(p.isOpen)
    now += 1
    p.frame(null, inWorld = true)
    assertFalse(p.isOpen)
    // A quest to kill has no homecoming
    p.openArrival(QuestDef.get(0))
    assertFalse(p.isOpen)
  }
}
