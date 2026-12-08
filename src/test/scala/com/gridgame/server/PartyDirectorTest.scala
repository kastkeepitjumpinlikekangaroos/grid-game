package com.gridgame.server.cluster

import com.gridgame.common.WorldRegistry
import com.gridgame.common.model.Parties
import com.gridgame.common.protocol.PartyAction
import com.gridgame.server.Sim
import com.google.gson.JsonObject
import org.junit.Assert._
import org.junit.Test

import java.util.UUID
import scala.collection.mutable

/**
 * The central server's keeper of the parties of players in the MMO's world (`PartyDirector`; design/mmo.md, *Parties*),
 * on a clock of the test's own, against a zones' director of the test's (`Zones`: who is in the world, where, and what
 * each was told) and zone servers that only note what every one of them is told (`told`): an ask answered making a
 * party, its asker leading it; every refusal; a no; leaving, a leader's party handed on, a party of one being none;
 * putting out, only by its leader; out of the world out of it; an ask lapsing after its minute; joining one party out of
 * another; a member arriving in another zone told; and the fellows the zones' director places a copy by.
 */
class PartyDirectorTest {
  private def id(n: Int) = new UUID(0xFA27L, n.toLong)
  private val Alice = id(1); private val Bob = id(2); private val Carol = id(3); private val Dave = id(4)
  private val Erin = id(5); private val Frank = id(6); private val Gail = id(7); private val Hank = id(8)
  private val Citadel = WorldRegistry.mmoZoneIndex("citadel")
  private val Wildwood = WorldRegistry.mmoZoneIndex("wildwood")

  /** The zones' director as the keeper asks it: who is in the world, as whom and where, and what each was told. */
  private final class Zones extends PartyZones {
    val in = mutable.Map.empty[UUID, ZoneDirector.Profile]
    val words = mutable.Buffer.empty[(UUID, PartySpec.Word)]
    def enter(ids: UUID*): Unit = ids.foreach(i => in(i) = ZoneDirector.Profile(s"p${i.getLeastSignificantBits}", 3.toByte, Citadel))
    def isInTheWorld(p: UUID): Boolean = in.contains(p)
    def profileOf(p: UUID): ZoneDirector.Profile = in.getOrElse(p, null)
    def sendToPlayer(p: UUID)(m: (UUID, Long) => JsonObject): Boolean = {
      if (!in.contains(p)) return false
      words += (p -> PartySpec.wordFrom(m(new UUID(1, 1), 1L)))
      true
    }
    def wordsTo(p: UUID): Seq[PartySpec.Word] = words.collect { case (`p`, w) => w }.toSeq
    def last(p: UUID): PartySpec.Word = wordsTo(p).last
  }

  private val zones = new Zones
  // Every party as each zone server was told it, in order, and whoever was told gone from it
  private val told = mutable.Buffer.empty[(Parties.Shown, Seq[UUID])]
  private val keeper = new PartyDirector(zones, m => told += PartySpec.partyFrom(m))

  private def ask(who: UUID, whom: UUID): Unit = keeper.request(who, PartyAction.ASK, whom, yes = false)
  private def answer(who: UUID, asker: UUID, yes: Boolean = true): Unit = keeper.request(who, PartyAction.ANSWER, asker, yes)
  private def leave(who: UUID): Unit = keeper.request(who, PartyAction.LEAVE, null, yes = false)
  private def putOut(who: UUID, whom: UUID): Unit = keeper.request(who, PartyAction.PUT_OUT, whom, yes = false)
  private def members(of: UUID): Seq[UUID] = keeper.partyOf(of).members.map(_.id)
  private def refusal(p: UUID): Int = { val w = zones.last(p); assertEquals(Parties.Word.Refused, w.word); w.why }

  /** `ids` in one party, `ids.head` leading it, each asked in by them in turn. */
  private def party(ids: UUID*): Unit = ids.tail.foreach { m => ask(ids.head, m); answer(m, ids.head) }

  @Test def anAskAnsweredYesMakesAPartyItsAskerLeading(): Unit = Sim() { _ =>
    zones.enter(Alice, Bob)
    ask(Alice, Bob)
    assertEquals("Bob is asked, by Alice", (Parties.Word.Asked, Alice, "p1"), (zones.last(Bob).word, zones.last(Bob).about, zones.last(Bob).name))
    assertEquals("and Alice told it went", (Parties.Word.AskSent, Bob), (zones.last(Alice).word, zones.last(Alice).about))
    assertTrue("nobody is in a party yet", told.isEmpty && keeper.partyOf(Alice).isEmpty)
    answer(Bob, Alice)
    assertEquals(Seq(Alice, Bob), members(Alice))
    assertEquals(Seq(Alice, Bob), members(Bob))
    assertEquals("Alice leads it", Alice, keeper.partyOf(Bob).leader)
    assertEquals("every zone server told it, once", 1, told.size)
    assertEquals(Seq(Alice, Bob), told.last._1.members.map(_.id))
    assertEquals("each as who they are and where", Seq(("p1", Citadel), ("p2", Citadel)), told.last._1.members.map(m => (m.name, m.zone)))
    assertEquals("Bob told whose party he is in", (Parties.Word.YouJoined, Alice), (zones.last(Bob).word, zones.last(Bob).about))
    assertEquals("and Alice who came in", (Parties.Word.Joined, Bob), (zones.last(Alice).word, zones.last(Alice).about))
    assertEquals("the fellows the zones' director places a copy by", Seq(Bob), keeper.fellowsOf(Alice))
    assertEquals(Seq(Alice), keeper.fellowsOf(Bob))
    assertEquals(Nil, keeper.fellowsOf(Carol))
  }

  @Test def anAskStandsOnlyWhileItsAskerMayAskAnyoneIn(): Unit = Sim() { _ =>
    zones.enter(Alice, Bob, Carol, Dave)
    // Alice, in no party, asks Bob; then joins Carol's party, which she doesn't lead
    ask(Alice, Bob)
    party(Carol, Dave)
    ask(Carol, Alice)
    answer(Alice, Carol)
    assertEquals(Seq(Carol, Dave, Alice), members(Carol))
    // Bob saying yes to her ask doesn't put him in Carol's party, whose leader never asked him
    answer(Bob, Alice)
    assertEquals(Parties.Refusal.NoAsk, refusal(Bob))
    assertEquals(Seq(Carol, Dave, Alice), members(Carol))
    assertTrue("Bob is in no party", keeper.partyOf(Bob).isEmpty)
  }

  @Test def everyRefusal(): Unit = Sim() { _ =>
    zones.enter(Alice, Bob, Carol, Dave, Erin, Frank, Gail, Hank)
    // Nobody: out of the world, or ourselves
    ask(Alice, id(99))
    assertEquals(Parties.Refusal.Nobody, refusal(Alice))
    ask(Alice, Alice)
    assertEquals(Parties.Refusal.Nobody, refusal(Alice))
    party(Alice, Bob)
    // Already one of ours
    ask(Alice, Bob)
    assertEquals(Parties.Refusal.Already, refusal(Alice))
    // Only the leader asks anyone in
    ask(Bob, Carol)
    assertEquals(Parties.Refusal.NotLeader, refusal(Bob))
    assertTrue("and Carol was never asked", zones.wordsTo(Carol).isEmpty)
    // Someone in a party already
    party(Carol, Dave)
    ask(Alice, Carol)
    assertEquals(Parties.Refusal.InAParty, refusal(Alice))
    // No ask standing to answer
    answer(Erin, Alice)
    assertEquals(Parties.Refusal.NoAsk, refusal(Erin))
    // A full party: six, then nobody more
    party(Alice, Erin, Frank, Gail)
    assertEquals(Seq(Alice, Bob, Erin, Frank, Gail), members(Alice))
    leave(Dave)
    ask(Alice, Dave)
    answer(Dave, Alice)
    assertEquals(Parties.MostPlayers, members(Alice).size)
    ask(Alice, Hank)
    assertEquals(Parties.Refusal.Full, refusal(Alice))
    // ...and one asked before it filled finds it full as they answer
    leave(Dave)
    ask(Alice, Hank)
    ask(Alice, Carol)
    answer(Hank, Alice)
    answer(Carol, Alice)
    assertEquals(Parties.Refusal.Full, refusal(Carol))
    assertEquals(Parties.MostPlayers, members(Alice).size)
    // Putting out: only the leader, and only someone of the party
    putOut(Bob, Erin)
    assertEquals(Parties.Refusal.NotLeader, refusal(Bob))
    putOut(Alice, Dave)
    assertEquals(Parties.Refusal.Nobody, refusal(Alice))
    assertEquals(Parties.MostPlayers, members(Alice).size)
  }

  @Test def aNoIsToldItsAskerAndMakesNoParty(): Unit = Sim() { _ =>
    zones.enter(Alice, Bob)
    ask(Alice, Bob)
    answer(Bob, Alice, yes = false)
    assertEquals((Parties.Word.Declined, Bob), (zones.last(Alice).word, zones.last(Alice).about))
    assertTrue(keeper.partyOf(Alice).isEmpty && told.isEmpty)
    // ...and the ask is answered: no second answer
    answer(Bob, Alice)
    assertEquals(Parties.Refusal.NoAsk, refusal(Bob))
  }

  @Test def anAskLapsesAfterItsMinute(): Unit = Sim() { clock =>
    zones.enter(Alice, Bob, Carol)
    ask(Alice, Bob)
    ask(Alice, Carol)
    clock.advance(Parties.AskStandsMs)
    answer(Bob, Alice)
    assertEquals("on its last millisecond it stands", Seq(Alice, Bob), members(Alice))
    clock.advance(1)
    answer(Carol, Alice)
    assertEquals("past it, it has lapsed", Parties.Refusal.NoAsk, refusal(Carol))
    assertEquals(Seq(Alice, Bob), members(Alice))
  }

  @Test def leavingHandsALeadersPartyOnAndAPartyOfOneIsNone(): Unit = Sim() { _ =>
    zones.enter(Alice, Bob, Carol)
    party(Alice, Bob, Carol)
    told.clear()
    leave(Alice)
    assertEquals("Bob, who came in first after her, leads it", (Bob, Seq(Bob, Carol)), (keeper.partyOf(Carol).leader, members(Carol)))
    assertTrue(keeper.partyOf(Alice).isEmpty)
    assertEquals(Parties.Word.Leads, zones.wordsTo(Bob).map(_.word).filter(_ == Parties.Word.Leads).head)
    assertEquals("Carol told who left", (Parties.Word.Left, Alice), (zones.last(Carol).word, zones.last(Carol).about))
    assertEquals("every zone server told her gone from it", Seq(Alice), told.last._2)
    assertEquals(Nil, keeper.fellowsOf(Alice))
    // Bob leaving leaves Carol alone: no party
    leave(Bob)
    assertTrue(keeper.partyOf(Carol).isEmpty && keeper.partyOf(Bob).isEmpty)
    assertEquals("Carol told", (Parties.Word.Left, Bob), (zones.last(Carol).word, zones.last(Carol).about))
    assertEquals("the zone servers told it is no more, and both gone", (true, Set(Bob, Carol)), (told.last._1.isEmpty, told.last._2.toSet))
    assertEquals(0, keeper.count)
  }

  @Test def onlyItsLeaderPutsAnyoneOut(): Unit = Sim() { _ =>
    zones.enter(Alice, Bob, Carol)
    party(Alice, Bob, Carol)
    putOut(Alice, Carol)
    assertEquals(Seq(Alice, Bob), members(Alice))
    assertEquals("Carol told she was put out", (Parties.Word.PutOut, null), (zones.last(Carol).word, zones.last(Carol).about))
    assertEquals("and Bob who was", (Parties.Word.PutOut, Carol), (zones.last(Bob).word, zones.last(Bob).about))
    assertTrue(keeper.partyOf(Carol).isEmpty)
  }

  @Test def outOfTheWorldIsOutOfThePartyAndItsAsksLapse(): Unit = Sim() { _ =>
    zones.enter(Alice, Bob, Carol, Dave)
    party(Alice, Bob, Carol)
    ask(Alice, Dave)
    zones.in.remove(Alice)
    keeper.outOfTheWorld(Alice)
    assertEquals(Seq(Bob, Carol), members(Bob))
    assertEquals(Bob, keeper.partyOf(Carol).leader)
    answer(Dave, Alice)
    assertEquals("her ask went with her", Parties.Refusal.NoAsk, refusal(Dave))
  }

  @Test def answeringYesLeavesThePartyOneWasIn(): Unit = Sim() { _ =>
    zones.enter(Alice, Bob, Carol, Dave)
    // Alice asks Carol; meanwhile Carol makes a party of her own with Dave, then says yes to Alice
    ask(Alice, Carol)
    party(Carol, Dave)
    answer(Carol, Alice)
    assertEquals(Seq(Alice, Carol), members(Alice))
    assertTrue("hers is no more: Dave alone is no party", keeper.partyOf(Dave).isEmpty)
    assertEquals("Dave told she left", (Parties.Word.Left, Carol), (zones.last(Dave).word, zones.last(Dave).about))
    // ...and an ask of anyone in a party is refused
    ask(Dave, Carol)
    assertEquals(Parties.Refusal.InAParty, refusal(Dave))
  }

  @Test def aMemberArrivingInAnotherZoneIsToldAgain(): Unit = Sim() { _ =>
    zones.enter(Alice, Bob)
    party(Alice, Bob)
    told.clear()
    keeper.arrived(Bob)
    assertTrue("nothing changed: nothing told", told.isEmpty)
    zones.in(Bob) = zones.in(Bob).copy(zone = Wildwood)
    keeper.arrived(Bob)
    assertEquals("where he is now", Seq(Citadel, Wildwood), told.last._1.members.map(_.zone))
    keeper.arrived(Alice)
    assertEquals("and once", 1, told.size)
  }
}
