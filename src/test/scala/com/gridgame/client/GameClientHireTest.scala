package com.gridgame.client

import com.gridgame.client.audio.AudioManager
import com.gridgame.client.game.Gold
import com.gridgame.client.input.GLKeyboardHandler
import com.gridgame.client.render.{MatchMenu, QuestPanel}
import com.gridgame.common.WorldRegistry
import com.gridgame.common.model._
import com.gridgame.common.protocol._
import org.junit.Assert._
import org.junit.{After, Test}
import org.lwjgl.glfw.GLFW._

import java.util.UUID
import scala.collection.mutable

/**
 * A hire as the client keeps it (design/mmo.md, *Hirelings*; client/game `Hires`), through the real keyboard
 * handler (headless), with the quests' cards on the client's own log: F by one of a town's people (with nobody
 * of the zone's people and no chest in reach) brings up their hire; Hire asks the zone's server at the price the
 * card shows and changes nothing here until it answers; its PURSE that HIRED is our gold and a notice, its
 * HIRELING who walks with us in which place of our party, by the id they go by here, the look and how long is
 * left; a party of six, each by their place, one's end leaving the rest; without the gold, with every place
 * taken or wanted by the town, nothing is asked and the HUD says why; F by one of our own hirelings brings up
 * their card, whose Dismiss takes a second press and names their place; F by a town's people and our party at
 * once asks the town's, and a card up stays on whoever it is for while they are in reach, whoever walks nearer; the
 * hire's end is said (fallen, the hour up, let go); a refusal the player can mend is said; a gate keeps the party
 * but the ids, an arrival's word of an empty place forgets whoever didn't come across, and a new match forgets it.
 */
class GameClientHireTest {
  private val Fx = 30
  private val Fy = 30
  private val Folk = Townsfolk.id(3)
  private val Look = CharacterId.Monk
  private val town: WorldData = {
    val base = WorldData.createEmpty(60, 60)
    new WorldData("The Citadel", 60, 60, base.tiles, base.spawnPoints, "sky",
      Seq(Region("The Citadel", "sky", 30, 30, 25, hub = true)), Nil, null, Nil, Nil)
  }
  private val t = new TestClient(town)
  private val c = t.client
  private val panel = new QuestPanel(c.questLog)
  panel.onHire = who => { val folk = c.getPlayers.get(who); if (folk != null) c.hireFolk(folk) }
  panel.onDismiss = who => c.dismissHireling(who)
  private val keys = new GLKeyboardHandler(c, new MatchMenu(), panel)
  private var seq = 70000
  private val heard = mutable.Buffer[String]()
  AudioManager.heardBy = name => heard.synchronized(heard += name)

  @After def quiet(): Unit = AudioManager.heardBy = null

  private def nextSeq(): Int = { seq += 1; seq }

  /** In the world, in the town, standing two cells from one of its people, with `gold`. */
  private def inTown(gold: Int): Unit = {
    c.joinMmo()
    t.lobby(LobbyAction.JOINED, lobbyId = 40, status = 1)
    t.startMatch(spawn = (Fx + 2, Fy))
    t.join(Folk, Fx, Fy, "Townsfolk", Look.id, health = 200)
    t.receive(GoldPacket.purse(nextSeq(), t.id, gold, 0, GoldSource.SYNC, Fx, Fy))
    t.clearSent()
    heard.clear()
  }

  private def press(key: Int): Unit = keys.invoke(0L, key, 0, GLFW_PRESS, 0)
  private def asked: Seq[(UUID, Int)] = t.sent.collect { case g: GoldPacket if g.getAction == GoldAction.HIRE => (g.getWho, g.getPrice) }
  private def dismissals: Seq[Int] = t.sent.collect { case g: GoldPacket if g.getAction == GoldAction.DISMISS => g.getPlace }

  /** The server says someone walks with us for hire in `place`: `id` here, wearing `look`, with `ms` left. */
  private def hiredAs(id: UUID, change: Byte = HireChange.HIRED, ms: Int = Hireling.ForMs.toInt, place: Int = 0,
                      look: CharacterId = Look): Unit = {
    t.join(id, Fx + 3, Fy + 1, "Monk", look.id, health = 200)
    t.receive(GoldPacket.hireling(nextSeq(), t.id, place, change, id, look.id, ms))
  }
  private def over(change: Byte, place: Int = 0): Unit =
    t.receive(GoldPacket.hireling(nextSeq(), t.id, place, change, null, Look.id, 0))
  private def ids: Seq[UUID] = c.party.toSeq.map(h => if (h == null) null else h.id)
  /** A frame, as the quests' painter has the cards look at it (QuestPanelPainter.draw). */
  private def frameAsDrawn(): Unit = panel.frame(c.npcInReach, inWorld = true, panel.isHire && c.inHireReach(panel.hireOf))

  @Test def fByOneOfATownsPeopleBringsUpTheirHireAndHireAsksTheServer(): Unit = {
    inTown(gold = 3000)
    assertNull("nobody of the zone's people", c.npcInReach)
    assertEquals(Folk, c.hireInReach.getId)
    press(GLFW_KEY_F)
    assertTrue("their hire", panel.isHire)
    assertFalse(panel.ownHire)
    assertEquals((Folk, Look.id.toInt), (panel.hireOf, panel.hireLook))
    // F hires them, at the price the card shows
    press(GLFW_KEY_F)
    assertEquals(Seq((Folk, Hireling.Price)), asked)
    assertFalse("put away", panel.isOpen)
    // Nothing changes here until the server says
    assertEquals(3000, c.gold)
    assertFalse(c.hasHireling)
    assertNull(c.goldNotice)
  }

  @Test def notNowOrWalkingOffPutsTheHireAway(): Unit = {
    inTown(gold = 3000)
    press(GLFW_KEY_F)
    assertTrue(panel.isHire)
    press(GLFW_KEY_ESCAPE)
    assertFalse(panel.isOpen)
    assertTrue(asked.isEmpty)
    press(GLFW_KEY_F)
    // Walking off: nobody to talk to
    t.receive(new PlayerUpdatePacket(nextSeq(), t.id, Packet.getCurrentTimestamp, new Position(Fx + 20, Fy + 20), 0xFF00AA00,
      100, 0, 0, CharacterId.Wizard.id, 0, 1))
    frameAsDrawn()
    assertFalse(panel.isOpen)
    assertTrue(asked.isEmpty)
  }

  @Test def theServersWordIsWhatWeHaveAndWhoWalksWithUs(): Unit = {
    inTown(gold = 3000)
    val gains = c.goldLog.heard
    t.receive(GoldPacket.hiredPurse(nextSeq(), t.id, 1000, Hireling.Price, Look.id, Fx, Fy))
    assertEquals(1000, c.gold)
    val n = c.goldNotice
    assertEquals((Gold.Hired, Hireling.Price), (n.kind, n.amount))
    assertFalse("news, not a refusal", n.refusal)
    assertEquals("Hired the Monk for 2,000 gold: with you for an hour", n.text)
    assertEquals("coins changing hands", Seq("coins"), heard.toList)
    assertEquals("no gain shown rising", gains, c.goldLog.heard)
    val them = Hireling.id(1)
    val before = System.currentTimeMillis()
    hiredAs(them)
    assertTrue(c.hasHireling)
    assertEquals(1, c.hireCount)
    val one = c.hiredOne(them)
    assertNotNull(one)
    assertEquals((0, them, Look.id.toInt), (one.place, one.id, one.look))
    assertSame(one, c.party(0))
    assertTrue(c.isOurHireling(them))
    assertFalse(c.isOurHireling(Folk))
    val left = c.hireMsLeft(one, System.currentTimeMillis())
    assertTrue(s"an hour: $left", left > Hireling.ForMs - 2000 && left <= Hireling.ForMs)
    assertTrue(one.until >= before + Hireling.ForMs)
    // Fallen: the hire is over, and said in a refusal's berry
    over(HireChange.FELL)
    assertFalse(c.hasHireling)
    assertNull(c.hiredOne(them))
    assertEquals(0L, c.soonestHireMsLeft(System.currentTimeMillis()))
    assertEquals("Your Monk fell: the hire is over", c.goldNotice.text)
    assertTrue(c.goldNotice.refusal)
    // The hour up, and let go
    hiredAs(Hireling.id(2))
    over(HireChange.EXPIRED)
    assertEquals("Your Monk’s hour is up", c.goldNotice.text)
    hiredAs(Hireling.id(3))
    over(HireChange.DISMISSED)
    assertEquals("You let your Monk go", c.goldNotice.text)
    // An end with nobody in that place says nothing; someone else's word is nothing of ours, nor a place no party has
    c.goldNotice = null
    over(HireChange.DISMISSED)
    assertNull(c.goldNotice)
    t.receive(GoldPacket.hireling(nextSeq(), UUID.randomUUID(), 0, HireChange.HIRED, Hireling.id(9), Look.id, 1000))
    t.receive(GoldPacket.hireling(nextSeq(), t.id, Hireling.MostAtOnce, HireChange.HIRED, Hireling.id(9), Look.id, 1000))
    t.receive(GoldPacket.hireling(nextSeq(), t.id, -1, HireChange.HIRED, Hireling.id(9), Look.id, 1000))
    assertFalse(c.hasHireling)
  }

  @Test def aPartyOfSixEachByTheirPlaceOnesEndLeavingTheRest(): Unit = {
    inTown(gold = 5000)
    val looks = Seq(CharacterId.Monk, CharacterId.Crusader, CharacterId.Paladin, CharacterId.Cleric, CharacterId.Bard, CharacterId.Jester)
    (0 until Hireling.MostAtOnce).foreach { i => hiredAs(Hireling.id(10 + i), place = i, look = looks(i), ms = 3600000 - i * 1000) }
    assertEquals(Hireling.MostAtOnce, c.hireCount)
    assertEquals((0 until Hireling.MostAtOnce).map(i => Hireling.id(10 + i)), ids)
    assertEquals(looks.map(_.id.toInt), c.party.toSeq.map(_.look))
    assertTrue((0 until Hireling.MostAtOnce).forall(i => c.isOurHireling(Hireling.id(10 + i))))
    // The tracker's time: the first to run out
    val soonest = c.soonestHireMsLeft(System.currentTimeMillis())
    assertTrue(s"the last hired's: $soonest", soonest <= 3600000 - 5 * 1000 && soonest > 3600000 - 5 * 1000 - 2000)
    // Full: nothing asked, and said why
    assertTrue(c.hireFolk(c.getPlayers.get(Folk)))
    assertTrue(asked.isEmpty)
    assertEquals("6 hirelings walk with you already: let one go first", c.goldNotice.text)
    assertTrue(c.goldNotice.refusal)
    // One of them falls: only theirs is over, said in their look
    over(HireChange.FELL, place = 3)
    assertEquals("Your Cleric fell: the hire is over", c.goldNotice.text)
    assertEquals(Hireling.MostAtOnce - 1, c.hireCount)
    assertNull(c.party(3))
    assertFalse(c.isOurHireling(Hireling.id(13)))
    assertTrue(c.isOurHireling(Hireling.id(14)))
    // A place free: asked
    assertTrue(c.hireFolk(c.getPlayers.get(Folk)))
    assertEquals(Seq((Folk, Hireling.Price)), asked)
    // Let one go by their id: their place asked
    assertTrue(c.dismissHireling(Hireling.id(15)))
    assertEquals(Seq(5), dismissals)
    assertFalse("nobody of ours", c.dismissHireling(Folk))
    assertEquals(Seq(5), dismissals)
  }

  @Test def withoutTheGoldWithAFullPartyOrWantedNothingIsAsked(): Unit = {
    inTown(gold = Hireling.Price - 1)
    press(GLFW_KEY_F)
    press(GLFW_KEY_F)
    assertTrue("not asked", asked.isEmpty)
    assertEquals((Gold.HirePoor, Hireling.Price), (c.goldNotice.kind, c.goldNotice.amount))
    assertEquals("Not enough gold: a hire costs 2,000", c.goldNotice.text)
    // As many walking with us for hire as walk with anyone; one fewer, and it is asked
    t.receive(GoldPacket.purse(nextSeq(), t.id, Hireling.Price * 2, 0, GoldSource.SYNC, Fx, Fy))
    (0 until Hireling.MostAtOnce).foreach(i => hiredAs(Hireling.id(1 + i), place = i))
    assertTrue(c.hireFolk(c.getPlayers.get(Folk)))
    assertTrue(asked.isEmpty)
    assertEquals("6 hirelings walk with you already: let one go first", c.goldNotice.text)
    (0 until Hireling.MostAtOnce).foreach(i => over(HireChange.DISMISSED, place = i))
    // Wanted by the town
    t.receive(new PlayerUpdatePacket(nextSeq(), t.id, Packet.getCurrentTimestamp, new Position(Fx + 2, Fy), 0xFF00AA00,
      100, 0, 0, CharacterId.Wizard.id, 0, 0, Townsfolk.WantedFlag))
    assertTrue(c.wantedByTown)
    assertTrue(c.hireFolk(c.getPlayers.get(Folk)))
    assertTrue(asked.isEmpty)
    assertEquals("The town wants you: nobody here will work for you", c.goldNotice.text)
    // Nobody of a town's: nothing to ask about
    assertFalse(c.hireFolk(null))
    assertFalse(c.hireFolk(c.getPlayers.get(Hireling.id(1))))
  }

  @Test def fByOurHirelingBringsUpTheirCardAndDismissTakesTwoPresses(): Unit = {
    inTown(gold = 3000)
    // Ours in the third place of the party, another further off
    val them = Hireling.id(1)
    hiredAs(them, place = 2)
    t.join(Hireling.id(2), Fx + 12, Fy + 6, "Monk", Look.id, health = 200)
    t.receive(GoldPacket.hireling(nextSeq(), t.id, 4, HireChange.HIRED, Hireling.id(2), Look.id, 1000))
    // Out of the town's reach, our hireling beside us
    t.leave(Folk)
    assertEquals(them, c.hireInReach.getId)
    press(GLFW_KEY_F)
    assertTrue(panel.isHire)
    assertTrue("ours", panel.ownHire)
    assertEquals(them, panel.hireOf)
    // Onto Dismiss (Space presses what the keyboard is on): a first press only arms it
    press(GLFW_KEY_LEFT)
    press(GLFW_KEY_SPACE)
    assertTrue(panel.dismissArmed)
    assertEquals(Nil, dismissals)
    assertTrue("still up", panel.isOpen)
    press(GLFW_KEY_SPACE)
    assertEquals("theirs, by their place", Seq(2), dismissals)
    assertFalse(panel.isOpen)
    // Nothing changes here until the server says
    assertEquals(2, c.hireCount)
    // F with the card's main button on Close: nothing asked
    press(GLFW_KEY_F)
    press(GLFW_KEY_F)
    assertEquals(Seq(2), dismissals)
    assertTrue(asked.isEmpty)
  }

  @Test def byATownsPeopleAndOurPartyFAsksTheTownsAndTheCardKeepsToWhoeverItIsFor(): Unit = {
    // The owner's bug (2026-12-07): with a party round us, the card asking a townsperson about a hire closed as one
    // of ours walked nearer, and F opened one of ours. One of ours a cell off, the townsperson two
    inTown(gold = 3000)
    val ours = Hireling.id(1)
    val other = Hireling.id(2)
    hiredAs(ours, place = 0)
    hiredAs(other, place = 1)
    t.update(ours, Fx + 3, Fy, health = 200, charId = Look.id)
    t.update(other, Fx + 2, Fy + 1, health = 200, charId = Look.id)
    assertEquals("a town's people first, ours nearer or not", Folk, c.hireInReach.getId)
    press(GLFW_KEY_F)
    assertTrue(panel.isHire)
    assertEquals((Folk, false), (panel.hireOf, panel.ownHire))
    // Ours walk about us, each nearer than the townsperson by turns: the card keeps to them
    for ((x, y) <- Seq((Fx + 1, Fy), (Fx + 2, Fy - 1), (Fx + 3, Fy + 1), (Fx + 1, Fy + 1))) {
      t.update(ours, x, y, health = 200, charId = Look.id)
      t.update(other, x + 1, y - 1, health = 200, charId = Look.id)
      frameAsDrawn()
      assertTrue(s"still up with one of ours at ($x,$y)", panel.isHire)
      assertEquals((Folk, false), (panel.hireOf, panel.ownHire))
    }
    // ...and F hires them
    press(GLFW_KEY_F)
    assertEquals(Seq((Folk, Hireling.Price)), asked)
    // With none of a town's people in reach, F talks to ours, the nearest; a townsperson strolling up meanwhile, the
    // card keeps to ours
    t.update(Folk, Fx - 20, Fy, health = 200, charId = Look.id)
    t.update(other, Fx + 5, Fy + 2, health = 200, charId = Look.id)
    assertEquals(ours, c.hireInReach.getId)
    press(GLFW_KEY_F)
    assertEquals((ours, true), (panel.hireOf, panel.ownHire))
    t.update(Folk, Fx + 2, Fy + 1, health = 200, charId = Look.id)
    frameAsDrawn()
    assertEquals("ours still", (ours, true), (panel.hireOf, panel.ownHire))
    // Out of reach, or gone, it goes: one of ours four cells and more off
    t.update(ours, Fx + 7, Fy, health = 200, charId = Look.id)
    frameAsDrawn()
    assertFalse("out of reach", panel.isOpen)
    assertFalse("one of nobody's", c.inHireReach(UUID.randomUUID()))
    assertFalse(c.inHireReach(null))
  }

  @Test def aRefusalThePlayerCanMendIsSaid(): Unit = {
    inTown(gold = 3000)
    def refused(why: Byte): String = {
      c.goldNotice = null
      t.receive(GoldPacket.hireRefused(nextSeq(), t.id, Folk, why))
      if (c.goldNotice == null) null else c.goldNotice.text
    }
    assertEquals("Too far from them to hire", refused(ShopRefusal.TOO_FAR))
    assertEquals("Not enough gold: a hire costs 2,000", refused(ShopRefusal.POOR))
    assertEquals("The town wants you: nobody here will work for you", refused(ShopRefusal.WANTED))
    assertEquals("The prices have changed: have another look", refused(ShopRefusal.PRICE))
    assertNull("dead: nothing to mend", refused(ShopRefusal.DEAD))
    assertNull(refused(ShopRefusal.NOT_SOLD))
    assertEquals("6 hirelings walk with you already: let one go first", refused(ShopRefusal.PARTY_FULL))
  }

  @Test def aGateKeepsThePartyButTheIdsAndANewMatchForgetsIt(): Unit = {
    inTown(gold = 3000)
    hiredAs(Hireling.id(1), ms = 3600000, place = 0)
    hiredAs(Hireling.id(2), ms = 3600000, place = 3)
    val until = c.party(3).until
    t.receive(new GameEventPacket(nextSeq(), t.id, GameEvent.CROSSING, 40.toShort, 0, 0.toShort, 0.toShort, null, CrossingWord.GOING,
      0.toShort, 0.toShort, WorldRegistry.MmoZones.indexOf("wildwood").toByte))
    assertEquals("kept through the cut", 2, c.hireCount)
    assertEquals("but not the ids they went by in the zone left", Seq.fill(Hireling.MostAtOnce)(null), ids)
    assertEquals(until, c.party(3).until)
    // The next zone says the id each goes by there, and that nobody came across in every other place
    c.goldNotice = null
    (0 until Hireling.MostAtOnce).foreach { i =>
      val who = if (i == 3) Hireling.id(7) else null
      t.receive(GoldPacket.hireling(nextSeq(), t.id, i, HireChange.SYNC, who, Look.id, if (who != null) 3500000 else 0))
    }
    assertEquals(Seq(null, null, null, Hireling.id(7), null, null), ids)
    assertEquals("whoever didn't come across forgotten", 1, c.hireCount)
    assertNull("nothing new: nothing said", c.goldNotice)
    // A new match: nothing of it
    t.lobby(LobbyAction.GAME_STARTING)
    assertFalse(c.hasHireling)
    assertEquals(Seq.fill(Hireling.MostAtOnce)(null), ids)
  }
}
