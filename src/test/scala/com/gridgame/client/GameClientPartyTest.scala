package com.gridgame.client

import com.gridgame.client.game.Gold
import com.gridgame.client.input.GLKeyboardHandler
import com.gridgame.client.render.{MatchMenu, PartyPanel, QuestPanel}
import com.gridgame.common.WorldRegistry
import com.gridgame.common.model._
import com.gridgame.common.protocol._
import org.junit.Assert._
import org.junit.Test
import org.lwjgl.glfw.GLFW._

import java.util.UUID

/**
 * Our party of players as the client keeps it (design/mmo.md, *Parties*; client/game `Fellows`, render `PartyPanel`):
 * the party taken whole at its END and never half; each word a notice, an ask kept standing for its minute; asking sent
 * to the zone and what is plainly refused said here instead; whoever may be asked (near, a player, none of ours,
 * nearest first); P's card and what its buttons send; and a fellow's trap drawn as ours.
 */
class GameClientPartyTest {
  private val t = new TestClient(WorldData.createEmpty(60, 60))
  private val c = t.client
  private var seq = 90000
  private def nextSeq(): Int = { seq += 1; seq }
  private val Bob = new UUID(0xB0BL, 2L)
  private val Carol = new UUID(0xCA20L, 3L)
  private val Dave = new UUID(0xDA7EL, 4L)

  /** In the world, standing at (20, 20). */
  private def inTheWorld(): Unit = {
    c.joinMmo()
    t.lobby(LobbyAction.JOINED, lobbyId = 40, status = 1)
    t.startMatch(spawn = (20, 20))
    t.receive(new WorldInfoPacket(nextSeq(), "realm/citadel.json"))
    t.clearSent()
  }

  /** Our party as the zone tells it: a MEMBER each, then END (`end`: whether it comes). */
  private def tell(members: Seq[(UUID, String, Boolean)], end: Boolean = true): Unit = {
    members.foreach { case (who, name, leads) =>
      t.receive(PartyPacket.member(nextSeq(), t.id, who, name, 3.toByte, WorldRegistry.mmoZoneIndex("citadel"), leads))
    }
    if (end) t.receive(PartyPacket.end(nextSeq(), t.id, members.size))
  }

  private def word(w: Int, about: UUID = null, name: String = "", why: Int = 0): Unit =
    t.receive(PartyPacket.word(nextSeq(), t.id, w, about, name, why, 5.toByte))

  private def partySent: Seq[PartyPacket] = t.sent.collect { case p: PartyPacket => p }

  @Test def thePartyIsTakenWholeAtItsEndAndNeverHalf(): Unit = {
    inTheWorld()
    assertFalse(c.inParty)
    tell(Seq((t.id, "me", true), (Bob, "Bob", false)), end = false)
    assertFalse("half a party is none yet", c.inParty)
    t.receive(PartyPacket.end(nextSeq(), t.id, 2))
    assertTrue(c.inParty)
    assertEquals(Seq(t.id, Bob), c.fellowship.members.map(_.id))
    assertTrue("Bob is a fellow", c.isFellow(Bob))
    assertFalse("we are no fellow of ourselves", c.isFellow(t.id))
    assertFalse(c.isFellow(Carol))
    assertTrue("we lead it", c.leadsParty)
    assertTrue(c.alliedInParty(t.id, Bob) && !c.alliedInParty(t.id, Carol))
    // A new party, whole, in place of the last; Bob leading it
    tell(Seq((Bob, "Bob", true), (t.id, "me", false), (Carol, "Carol", false)))
    assertEquals(3, c.fellowship.size)
    assertFalse(c.leadsParty)
    // None: an END alone
    tell(Nil)
    assertFalse(c.inParty)
    assertFalse(c.isFellow(Bob))
    // Another's party is nothing to us
    t.receive(PartyPacket.member(nextSeq(), Carol, Bob, "Bob", 3.toByte, 0, leads = true))
    t.receive(PartyPacket.end(nextSeq(), Carol, 1))
    assertFalse(c.inParty)
  }

  @Test def eachWordIsANoticeAndAnAskStandsItsMinute(): Unit = {
    inTheWorld()
    word(Parties.Word.Asked, Bob, "Bob")
    val ask = c.askStanding(System.currentTimeMillis())
    assertNotNull("Bob's ask stands", ask)
    assertEquals((Bob, "Bob", 5.toByte), (ask.from, ask.name, ask.character))
    assertEquals(Gold.PartyAsked, c.goldNotice.kind)
    assertTrue(c.goldNotice.text, c.goldNotice.text.contains("Bob") && c.goldNotice.text.contains("P"))
    assertFalse("news", c.goldNotice.refusal)
    assertNull("lapsed after its minute", c.askStanding(System.currentTimeMillis() + Parties.AskStandsMs + 1))
    // Answered: sent, and no longer standing
    assertTrue(c.answerAsk(yes = true))
    assertEquals(Seq((PartyAction.ANSWER, Bob, true)), partySent.map(p => (p.getAction, p.getWho, p.isYes)))
    assertNull(c.askStanding(System.currentTimeMillis()))
    assertFalse("nothing more to answer", c.answerAsk(yes = true))
    // In a party, any ask standing is answered
    word(Parties.Word.Asked, Carol, "Carol")
    tell(Seq((Bob, "Bob", true), (t.id, "me", false)))
    assertNull(c.askStanding(System.currentTimeMillis()))
    // The words
    for ((w, kind) <- Seq(Parties.Word.AskSent -> Gold.PartyAskSent, Parties.Word.Joined -> Gold.PartyJoined,
                          Parties.Word.YouJoined -> Gold.PartyYouJoined, Parties.Word.Left -> Gold.PartyLeft,
                          Parties.Word.Declined -> Gold.PartyDeclined, Parties.Word.Leads -> Gold.PartyLeads)) {
      word(w, Carol, "Carol")
      assertEquals(kind, c.goldNotice.kind)
      assertFalse(c.goldNotice.text, c.goldNotice.text.isEmpty)
    }
    word(Parties.Word.PutOut, Carol, "Carol")
    assertEquals("someone else put out", Gold.PartyPutOut, c.goldNotice.kind)
    word(Parties.Word.PutOut)
    assertEquals("we were", Gold.PartyYouPutOut, c.goldNotice.kind)
    assertTrue(c.goldNotice.refusal)
    for ((why, kind) <- Seq(Parties.Refusal.TooFar -> Gold.PartyTooFar, Parties.Refusal.InAParty -> Gold.PartyInAParty,
                            Parties.Refusal.Full -> Gold.PartyIsFull, Parties.Refusal.NotLeader -> Gold.PartyNotLeader,
                            Parties.Refusal.NoAsk -> Gold.PartyNoAsk, Parties.Refusal.Already -> Gold.PartyAlready,
                            Parties.Refusal.Nobody -> Gold.PartyNobody, Parties.Refusal.NotHere -> Gold.PartyNotHere)) {
      word(Parties.Word.Refused, Carol, "Carol", why)
      assertEquals(Parties.Refusal.nameOf(why), kind, c.goldNotice.kind)
      assertTrue("a refusal", c.goldNotice.refusal)
      assertFalse(c.goldNotice.text.isEmpty)
    }
  }

  @Test def askingGoesToTheZoneAndWhatIsPlainlyRefusedIsSaidHere(): Unit = {
    inTheWorld()
    t.join(Bob, 22, 20, "Bob", 3)
    t.join(Carol, 24, 20, "Carol", 4)
    val bob = c.getPlayers.get(Bob)
    val carol = c.getPlayers.get(Carol)
    assertTrue(c.askToParty(bob))
    assertEquals(Seq((PartyAction.ASK, Bob)), partySent.map(p => (p.getAction, p.getWho)))
    assertTrue("it goes to the zone's server", com.gridgame.client.game.MatchConnection.goesToMatch(partySent.head))
    t.clearSent()
    // In Bob's party, led by him: asking is his
    tell(Seq((Bob, "Bob", true), (t.id, "me", false)))
    assertFalse(c.askToParty(carol))
    assertEquals(Gold.PartyNotLeader, c.goldNotice.kind)
    // ...and Bob is ours already
    assertFalse(c.askToParty(bob))
    assertEquals(Gold.PartyAlready, c.goldNotice.kind)
    assertTrue("nothing sent", partySent.isEmpty)
    // Putting out is the leader's too; leaving is anyone's
    assertFalse(c.putOutOfParty(Bob))
    assertTrue(partySent.isEmpty)
    assertTrue(c.leaveParty())
    assertEquals(Seq(PartyAction.LEAVE), partySent.map(_.getAction))
    // Leading a full party: nobody more
    t.clearSent()
    tell((t.id, "me", true) +: (1 until Parties.MostPlayers).map(i => (new UUID(0xF00L, i.toLong), s"f$i", false)))
    assertFalse(c.askToParty(carol))
    assertEquals(Gold.PartyIsFull, c.goldNotice.kind)
    assertTrue(c.putOutOfParty(new UUID(0xF00L, 2L)))
    assertEquals(Seq((PartyAction.PUT_OUT, new UUID(0xF00L, 2L))), partySent.map(p => (p.getAction, p.getWho)))
  }

  @Test def whoeverMayBeAskedIsNearAPlayerAndNoneOfOursNearestFirst(): Unit = {
    inTheWorld()
    t.join(Bob, 26, 20, "Bob")
    t.join(Carol, 22, 20, "Carol")
    t.join(Dave, 20, 20 + Parties.AskCells.toInt + 2, "Dave")
    t.join(Mob.id(3), 21, 20, "rat", 112.toByte)
    t.join(Townsfolk.id(2), 21, 21, "townsperson")
    t.join(Hireling.id(4), 20, 21, "hireling")
    val out = new Array[Player](PartyPanel.ShownNear)
    assertEquals(2, c.askable(out))
    assertEquals("nearest first, nobody too far, no mob, a town's people or anyone's hireling", Seq(Carol, Bob), out.take(2).map(_.getId).toSeq)
    tell(Seq((t.id, "me", true), (Carol, "Carol", false)))
    assertEquals("a fellow is ours already", 1, c.askable(out))
    assertEquals(Bob, out(0).getId)
    // Only the nearest few, as many as the card has rows for
    (0 until 6).foreach(i => t.join(new UUID(0xE00L, i.toLong), 21 + i % 3, 22 + i / 3, s"e$i"))
    assertEquals(PartyPanel.ShownNear, c.askable(out))
    val d = out.map(p => Math.hypot(p.getPosition.getX - 20, p.getPosition.getY - 20))
    assertEquals("in order", d.toSeq.sorted, d.toSeq)
  }

  @Test def pBringsUpTheCardAndItsButtonsAsk(): Unit = {
    inTheWorld()
    t.join(Bob, 22, 20, "Bob")
    val panel = new PartyPanel
    panel.onAsk = who => { val p = c.getPlayers.get(who); if (p != null) c.askToParty(p) }
    panel.onAnswer = yes => c.answerAsk(yes)
    panel.onLeave = () => c.leaveParty()
    panel.onPutOut = who => c.putOutOfParty(who)
    val keys = new GLKeyboardHandler(c, new MatchMenu(), new QuestPanel(c.questLog), null, panel)
    keys.invoke(0L, GLFW_KEY_P, 0, GLFW_PRESS, 0)
    assertTrue("P in the world brings up the card", panel.isOpen)
    val near = new Array[Player](PartyPanel.ShownNear)
    def layout(): Unit = panel.layout(c.fellowship, c.askStanding(System.currentTimeMillis()), near, c.askable(near), t.id,
      1440f, 900f, 120f)
    layout()
    assertTrue("Bob on a row, to be asked", panel.has(PartyPanel.AskBase))
    assertFalse("no party: nothing to leave", panel.has(PartyPanel.Leave))
    panel.activate(PartyPanel.AskBase)
    assertEquals(Seq((PartyAction.ASK, Bob)), partySent.map(p => (p.getAction, p.getWho)))
    t.clearSent()
    // Carol asks us: Join answers her
    word(Parties.Word.Asked, Carol, "Carol")
    layout()
    assertTrue(panel.has(PartyPanel.Join) && panel.has(PartyPanel.Decline))
    // The keyboard goes through the buttons, and Enter presses the one it is on: the first is Join
    keys.invoke(0L, GLFW_KEY_DOWN, 0, GLFW_PRESS, 0)
    assertEquals(PartyPanel.Join, panel.focus)
    keys.invoke(0L, GLFW_KEY_ENTER, 0, GLFW_PRESS, 0)
    assertEquals(Seq((PartyAction.ANSWER, Carol, true)), partySent.map(p => (p.getAction, p.getWho, p.isYes)))
    t.clearSent()
    // In her party: our row and hers, nothing to put out (she leads it), Leave
    tell(Seq((Carol, "Carol", true), (t.id, "me", false)))
    layout()
    assertEquals(2, panel.members)
    assertFalse(panel.has(PartyPanel.PutOutBase) || panel.has(PartyPanel.PutOutBase + 1))
    assertFalse("not the leader: nobody to ask", panel.has(PartyPanel.AskBase))
    panel.activate(PartyPanel.Leave)
    assertEquals(Seq(PartyAction.LEAVE), partySent.map(_.getAction))
    assertFalse("leaving puts it away", panel.isOpen)
    // Leading one: Put out on the others' rows
    tell(Seq((t.id, "me", true), (Bob, "Bob", false)))
    keys.invoke(0L, GLFW_KEY_P, 0, GLFW_PRESS, 0)
    layout()
    assertTrue(panel.has(PartyPanel.PutOutBase + 1) && !panel.has(PartyPanel.PutOutBase))
    t.clearSent()
    panel.activate(PartyPanel.PutOutBase + 1)
    assertEquals(Seq((PartyAction.PUT_OUT, Bob)), partySent.map(p => (p.getAction, p.getWho)))
    // P again puts it away; out of the world P is nothing
    keys.invoke(0L, GLFW_KEY_P, 0, GLFW_PRESS, 0)
    assertFalse(panel.isOpen)
    c.returnToLobbyBrowser()
    keys.invoke(0L, GLFW_KEY_P, 0, GLFW_PRESS, 0)
    assertFalse(panel.isOpen)
  }

  @Test def aFellowsTrapIsDrawnAsOursAndANewMatchForgetsTheParty(): Unit = {
    inTheWorld()
    val now = System.currentTimeMillis()
    val trap = new Trap(1, Bob, 0.toByte, 21, 21, 1.toByte, now, now, now + 60000L)
    assertFalse(c.isFriendlyTrap(trap))
    tell(Seq((t.id, "me", true), (Bob, "Bob", false)))
    assertTrue(c.isFriendlyTrap(trap))
    // A crossing keeps it; a match afresh forgets it
    t.startMatch(spawn = (20, 20))
    assertFalse(c.inParty)
  }
}
