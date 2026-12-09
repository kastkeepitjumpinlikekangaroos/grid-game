package com.gridgame.tools

import com.gridgame.common.model.{Arena, ItemType, Parties, Pet}
import com.gridgame.common.protocol._
import org.junit.Assert._
import org.junit.Test

import java.net.InetAddress
import java.util.UUID

/**
 * The report reader's word on every packet a recording can hold (tools/ReportPackets; src/main/scala/com/gridgame/tools/
 * CLAUDE.md: a new packet type goes in `ReportPackets.fields`, and until it does its line is the packet's own toString):
 * every one of the 28 types read and described in words of its own, never its toString; every action, event, source
 * and word of the MMO's packets (the gold's, the pit's, the party's, a crossing's, a wave's) named, not a bare number;
 * the tokens, tickets and logins never shown; and bytes that aren't a packet shown as bytes.
 */
class ReportPacketsTest {
  private val Me = new UUID(0xAEL, 1L)
  private val Bob = new UUID(0xB0BL, 2L)
  private def names: PlayerNames = { val n = new PlayerNames(Me); n.learn(Bob, "Bob"); n }

  private def read(p: Packet, outgoing: Boolean = false): PacketView =
    ReportPackets.describe(p.serialize(), 0, outgoing, names)

  /** A packet of the type, as its first byte makes of 63 zeros after it (a MATCH_ASSIGN's address can't be none). */
  private def zeroed(t: PacketType): Packet =
    if (t == PacketType.MATCH_ASSIGN) MatchAssignPacket.address(1, Me, InetAddress.getByName("10.1.2.3"), 7777, new Array[Byte](32))
    else {
      val b = new Array[Byte](64)
      b(0) = t.id
      PacketSerializer.deserialize(b)
    }

  private val allTypes: Seq[PacketType] = (1 to 0x1C).map(i => PacketType.fromId(i.toByte))

  @Test def everyTypeOfPacketIsDescribedInWordsOfItsOwn(): Unit = {
    assertEquals(28, allTypes.size)
    for (t <- allTypes) {
      val p = zeroed(t)
      val v = read(p)
      assertTrue(s"$t decoded", v.decoded)
      assertEquals(t.toString, v.typeName)
      assertNotEquals(s"$t has a description of its own (ReportPackets.fields)", Clean.line(p.toString), v.detail)
    }
  }

  @Test def theMmosActionsEventsSourcesAndWordsAreNamed(): Unit = {
    def notANumber(what: String, s: String): Unit = assertFalse(s"$what is named: '$s'", s.matches("-?\\d+"))
    (0 to GoldAction.LET_GO).foreach(a => notANumber(s"gold action $a", ReportPackets.goldAction(a.toByte)))
    (0 to GoldSource.ADOPTED).foreach(s => notANumber(s"gold source $s", ReportPackets.goldSource(s.toByte)))
    (0 to 11).foreach(e => notANumber(s"game event $e", ReportPackets.gameEvent(e.toByte)))
    (Parties.Word.Asked to Parties.Word.YouJoined).foreach(w => notANumber(s"party word $w", ReportPackets.partyWord(w)))
    assertTrue("past the last is a number still", ReportPackets.goldAction((GoldAction.LET_GO + 1).toByte).matches("\\d+"))
  }

  @Test def eachOfTheMmosPacketsSaysWhatItDid(): Unit = {
    val gold = Seq(
      GoldPacket.purse(1, Me, 400, 150, GoldSource.BOOK, 3, 4),
      GoldPacket.pile(2, 7, 3, 4, 60, 1200L),
      GoldPacket.taken(3, Bob, 7, 3, 4, 60),
      GoldPacket.chest(4, 2, 9, 9, 3),
      GoldPacket.opened(5, Me, 2, 9, 9, 800),
      GoldPacket.open(6, Me, 2),
      GoldPacket.refused(7, Me, 2, ChestRefusal.GUARDED),
      GoldPacket.buy(8, Me, ItemType.Shield.id, 250),
      GoldPacket.buyRefused(9, Me, ItemType.Shield.id, ShopRefusal.POOR),
      GoldPacket.drink(10, Me, 0.toByte, 5),
      GoldPacket.drinkRefused(11, Me, 0.toByte, ShopRefusal.POOR),
      GoldPacket.drank(12, Me, 0.toByte, 3, 4, 2, 80000),
      GoldPacket.hire(13, Me, Bob, 2000),
      GoldPacket.hireRefused(14, Me, Bob, ShopRefusal.POOR),
      GoldPacket.hireling(15, Me, 2, HireChange.HIRED, Bob, 5.toByte, 3600000),
      GoldPacket.dismiss(16, Me, 2),
      GoldPacket.adopt(17, Me, 1.toByte, Pet.Price),
      GoldPacket.adoptRefused(18, Me, 1.toByte, ShopRefusal.PETS_FULL),
      GoldPacket.pets(19, Bob, Pet.pack(Array[Byte](1, 0, 5)), PetChange.ADOPTED, 2, 5.toByte, 3, 4),
      GoldPacket.letGo(20, Me, 1))
    assertEquals("every gold action", (0 to GoldAction.LET_GO).toSet, gold.map(_.getAction.toInt).toSet)
    val arena = Seq(
      ArenaPacket.post(20, Me, Arena.Duel), ArenaPacket.join(21, Me, 1), ArenaPacket.unseat(22, Me), ArenaPacket.callOff(23, Me),
      ArenaPacket.begin(24, Me), ArenaPacket.offer(25, Me, 1, Arena.Evens, 100), ArenaPacket.back(26, Me, 3, 40),
      ArenaPacket.withdraw(27, Me, 3), ArenaPacket.watch(28, Me), ArenaPacket.leave(29, Me),
      ArenaPacket.state(30, Arena.Betting, Arena.Duel, -1, 2, 30000, 4, 2, 1, 1, true),
      ArenaPacket.seat(31, Bob, 0, 0, 3.toByte, ArenaPacket.Challenger, "Bob"),
      ArenaPacket.offerState(32, Bob, 3, 1, Arena.Evens, false, 100, 60, 40, "Bob"),
      ArenaPacket.bet(33, Me, 3, 40, 40, "me"), ArenaPacket.end(34, 4),
      ArenaPacket.word(35, Me, Arena.Word.Refused, why = Arena.Refusal.Poor, gold = 40))
    assertEquals("every pit action", (0 to 15).toSet, arena.map(_.getAction.toInt).toSet)
    val party = Seq(
      PartyPacket.ask(40, Me, Bob), PartyPacket.answer(41, Me, Bob, yes = true), PartyPacket.leave(42, Me),
      PartyPacket.putOut(43, Me, Bob), PartyPacket.member(44, Me, Bob, "Bob", 3.toByte, 2, leads = true),
      PartyPacket.end(45, Me, 2), PartyPacket.word(46, Me, Parties.Word.Refused, Bob, "Bob", Parties.Refusal.TooFar))
    assertEquals("every party action", (0 to 6).toSet, party.map(_.getAction.toInt).toSet)
    val events = Seq(
      new GameEventPacket(50, Me, GameEvent.CROSSING, 7.toShort, 0, 0.toShort, 0.toShort, null, CrossingWord.GOING,
        0.toShort, 0.toShort, 3.toByte),
      new GameEventPacket(51, Me, GameEvent.WAVE, 7.toShort, 6, 2.toShort, 9.toShort, null, 1.toByte, 0.toShort, 0.toShort))
    for (p <- gold ++ arena ++ party ++ events) {
      val v = read(p)
      assertTrue(s"$p decoded", v.decoded)
      assertTrue(s"$p says something", v.detail.trim.nonEmpty)
      assertFalse(s"$p: an action of its own, not a number (${v.action})", v.action.matches("-?\\d+"))
    }
    assertTrue(read(gold.head).detail.contains("paid by a pit's book"))
    // A pet's (design/mmo.md, *Pets*): the pets following someone by name, an empty place as nobody
    val pets = read(gold(18)).detail
    assertTrue(pets, pets.contains("Corgi Pup(1), nobody, Ghostling(5)") && pets.contains("adopted place 2: Ghostling(5)"))
    assertTrue(read(gold(17)).detail.contains("as many pets as follow anyone"))
    assertTrue(read(party(6)).detail.contains("TOO_FAR"))
    assertTrue(read(arena.last).detail.contains("not the gold"))
    assertTrue(read(events.head).detail, read(events.head).detail.contains(s"going (${com.gridgame.common.WorldRegistry.MmoAllZones(3)})"))
    assertTrue(read(events(1)).detail.contains("wave 2") && read(events(1)).detail.contains("9 left"))
  }

  @Test def whatLogsInIsNeverShown(): Unit = {
    val ticket = Array.fill[Byte](32)(0x5A)
    val assign = MatchAssignPacket.address(1, Me, InetAddress.getByName("10.1.2.3"), 7777, ticket)
    val v = read(assign)
    assertEquals("ADDRESS", v.action)
    assertTrue(v.detail, v.detail.contains("10.1.2.3:7777"))
    assertFalse("the ticket's bytes", v.detail.toLowerCase.contains("5a5a5a5a"))
    val token = read(zeroed(PacketType.SESSION_TOKEN))
    assertTrue(token.detail.contains("never shown"))
  }

  @Test def bytesThatArentAPacketAreShownAsBytes(): Unit = {
    val v = ReportPackets.describe(Array[Byte](1, 2, 3), 0, outgoing = false, names)
    assertFalse(v.decoded)
    assertTrue(v.detail.contains("010203"))
    val unknown = new Array[Byte](64)
    unknown(0) = 0x7F.toByte
    val u = ReportPackets.describe(unknown, 0, outgoing = false, names)
    assertFalse(u.decoded)
    assertEquals("type 0x7f", u.typeName)
  }
}
