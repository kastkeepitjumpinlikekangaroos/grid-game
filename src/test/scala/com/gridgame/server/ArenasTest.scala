package com.gridgame.server

import com.gridgame.common.model.{Arena, CharacterId, Gold => Coin, Player, Position, Region, Tile, WorldData}
import com.gridgame.common.protocol._
import com.gridgame.server.game.{ArenaAsk, ArenaView, Arenas, Carried, ZoneRules}
import com.gridgame.common.model.Gate
import org.junit.Assert._
import org.junit.Test

import java.util.UUID
import scala.collection.mutable

/**
 * A tavern's pit, the zone's side (design/mmo.md, *The tavern's pit*; server/game `Arenas`), with the central server that
 * keeps the pit played by a `ZoneRules` of the test's (`Rules`: what was sent on to it, who was sent to a bout, and
 * whether it keeps a pit at all). A `SimMatch` made `persistent` on a room of the test's own, said to be the Citadel's
 * tavern (`zoneName`); requests sent as a client's bytes, the answers read off `tcpSent`.
 *
 * A request held to a tavern, its asker alive and not crossing, and a kind there is; a stake, or the gold behind odds,
 * within the book's bounds and at odds on its ladder, out of the purse at once (a PURSE that STAKED) before it is sent
 * on, and refused without the gold, nothing taken; with no central server keeping the pit, refused and every coin back;
 * what only a match server hears from a client (LEAVE) and what only a server says (a STATE) taken from nobody here;
 * the pit told to everyone in the room and to an arrival with its time worked out anew; the book's word paying into the
 * purse before it is said, and to nobody not here; a fighter taken out of the room as through a door, carrying
 * everything, their client told the cut; the dead taken once they are back, but not once it is called off or its
 * minute has run; and nothing of it in a match.
 */
class ArenasTest {
  private val Size = 40

  private def room(): WorldData = {
    val tiles = Array.fill[Tile](Size, Size)(Tile.Grass)
    val title = com.gridgame.common.WorldRegistry.mmoZoneTitle("citadel_tavern")
    new WorldData("tavern", Size, Size, tiles, Seq(new Position(10, 30), new Position(30, 30)), "indoors",
      Seq(Region(title, "indoors", Size / 2, Size / 2, Size)), Nil, null, Nil, Nil)
  }

  /** The central server as the tavern's zone sees it. */
  private final class Rules(name: String = "citadel_tavern", keeps: Boolean = true) extends ZoneRules {
    val asked = mutable.Buffer.empty[(UUID, String, ArenaAsk)]
    val gone = mutable.Buffer.empty[(UUID, Carried, Byte)]
    def shut(zone: String): Byte = 0
    def crossed(player: Player, g: Gate, carried: Carried): Unit = ()
    def moved(player: Player, carried: Carried): Unit = ()
    def killedFromAfar(killerId: UUID, victimId: UUID, victimCharacter: Byte): Unit = ()
    override def zoneName: String = name
    override def arena(player: Player, tavern: String, ask: ArenaAsk): Boolean =
      keeps && { asked += ((player.getId, tavern, ask)); true }
    override def arenaGone(player: Player, carried: Carried, role: Byte): Unit = gone += ((player.getId, carried, role))
  }

  private def tavern(clock: com.gridgame.common.GameClock.Manual, rules: ZoneRules = new Rules()): SimMatch = {
    val m = new SimMatch(clock, room(), persistent = true)
    m.instance.zone = rules
    m
  }
  private def rulesOf(m: SimMatch): Rules = m.instance.zone.asInstanceOf[Rules]

  private def give(m: SimMatch, p: Player, amount: Int): Unit = {
    val where = p.getPosition
    m.instance.layGold(where.getX, where.getY, amount)
    m.clock.advance(Coin.SettleMs)
    m.tick()
    m.tcpSent(p)
  }

  private var seq = 0
  /** `p`'s client asks `make(seq)` of the pit: what they were told. */
  private def ask(m: SimMatch, p: Player, make: Int => ArenaPacket): Seq[Packet] = {
    seq += 1
    m.clearSent()
    m.instance.handler.processPacket(PacketSerializer.deserialize(make(seq).serialize()), null, null)
    m.tcpSent(p)
  }
  private def refusals(sent: Seq[Packet]): Seq[Int] =
    sent.collect { case a: ArenaPacket if a.getAction == ArenaAction.WORD && a.getWord == Arena.Word.Refused => a.getWhy }
  private def purses(sent: Seq[Packet]): Seq[GoldPacket] =
    sent.collect { case g: GoldPacket if g.getAction == GoldAction.PURSE => g }

  // ── Asking ───────────────────────────────────────────────────────────

  @Test def aRequestIsHeldToATavernItsAskerAliveAndAKindThereIsAndTheRestSentOn(): Unit = Sim() { clock =>
    // Not a tavern: nothing sent on, refused NOT_HERE
    val street = tavern(clock, new Rules(name = "citadel"))
    val s = street.join(CharacterId.Wizard, 10, 30)
    assertEquals(Seq(Arena.Refusal.NotHere.toInt), refusals(ask(street, s, ArenaPacket.post(_, s.getId, Arena.Duel))))
    assertTrue(rulesOf(street).asked.isEmpty)

    val m = tavern(clock)
    val p = m.join(CharacterId.Wizard, 10, 30)
    assertEquals("no such bout", Seq(Arena.Refusal.NoKind.toInt), refusals(ask(m, p, ArenaPacket.post(_, p.getId, 7))))
    assertTrue(rulesOf(m).asked.isEmpty)
    // A duel posted: sent on, as it was asked, and nothing said here (the central server answers)
    assertTrue(refusals(ask(m, p, ArenaPacket.post(_, p.getId, Arena.Duel))).isEmpty)
    assertEquals(Seq((p.getId, "citadel_tavern", ArenaAsk(ArenaAction.POST, kind = Arena.Duel))), rulesOf(m).asked.toSeq)
    rulesOf(m).asked.clear()
    ask(m, p, ArenaPacket.join(_, p.getId, 1))
    ask(m, p, ArenaPacket.unseat(_, p.getId))
    ask(m, p, ArenaPacket.begin(_, p.getId))
    ask(m, p, ArenaPacket.withdraw(_, p.getId, 4))
    ask(m, p, ArenaPacket.watch(_, p.getId))
    assertEquals(Seq(ArenaAsk(ArenaAction.JOIN, side = 1), ArenaAsk(ArenaAction.UNSEAT), ArenaAsk(ArenaAction.BEGIN),
      ArenaAsk(ArenaAction.WITHDRAW, offer = 4), ArenaAsk(ArenaAction.WATCH)), rulesOf(m).asked.map(_._3).toSeq)
    rulesOf(m).asked.clear()
    // Leaving a bout is the match server's to hear, and a pit's state the server's to say: from a client here, nothing
    assertTrue(ask(m, p, ArenaPacket.leave(_, p.getId)).isEmpty)
    assertTrue(ask(m, p, s2 => ArenaPacket.state(s2, Arena.Gathering, Arena.Duel, -1, 0, 1000, 1, 0, 0, 0, false)).isEmpty)
    assertTrue(rulesOf(m).asked.isEmpty)
    // The dead ask nothing
    p.setHealth(0)
    assertEquals(Seq(Arena.Refusal.Dead.toInt), refusals(ask(m, p, ArenaPacket.post(_, p.getId, Arena.Duel))))
    assertTrue(rulesOf(m).asked.isEmpty)
  }

  @Test def aStakeIsOutOfThePurseAtOnceWithinTheBooksBoundsAndAtOddsOnItsLadder(): Unit = Sim() { clock =>
    val m = tavern(clock)
    val p = m.join(CharacterId.Wizard, 10, 30)
    give(m, p, 300)
    def gold = m.instance.goldOf(p.getId)
    assertEquals(Seq(Arena.Refusal.Stake.toInt), refusals(ask(m, p, ArenaPacket.offer(_, p.getId, 0, Arena.Evens, Arena.LeastStake - 1))))
    assertEquals(Seq(Arena.Refusal.Stake.toInt), refusals(ask(m, p, ArenaPacket.back(_, p.getId, 2, Arena.MostStake + 1))))
    assertEquals(Seq(Arena.Refusal.BadOdds.toInt), refusals(ask(m, p, ArenaPacket.offer(_, p.getId, 0, Arena.Ladder.size, 50))))
    assertEquals("a coin short", Seq(Arena.Refusal.Poor.toInt), refusals(ask(m, p, ArenaPacket.offer(_, p.getId, 0, Arena.Evens, 301))))
    assertEquals("nothing taken by any of it", 300, gold)
    assertTrue(rulesOf(m).asked.isEmpty)
    // Odds offered: their gold out of the purse at once, the purse's word, then sent on with it
    val sent = ask(m, p, ArenaPacket.offer(_, p.getId, 1, Arena.Evens, 100))
    assertTrue(refusals(sent).isEmpty)
    assertEquals(200, gold)
    val w = purses(sent)
    assertEquals(1, w.size)
    assertEquals(GoldSource.STAKED, w.head.getWord)
    assertEquals("all they have now", 200, w.head.getTotal)
    assertEquals("what it took", 100, w.head.getAmount)
    assertEquals(Seq(ArenaAsk(ArenaAction.OFFER, side = 1, odds = Arena.Evens, gold = 100)), rulesOf(m).asked.map(_._3).toSeq)
    // A stake on an offer: the same
    ask(m, p, ArenaPacket.back(_, p.getId, 3, 40))
    assertEquals(160, gold)
    assertEquals(ArenaAsk(ArenaAction.BACK, offer = 3, gold = 40), rulesOf(m).asked.last._3)
    // The least stake there is, and to the last coin
    assertTrue(refusals(ask(m, p, ArenaPacket.back(_, p.getId, 3, Arena.LeastStake))).isEmpty)
    ask(m, p, ArenaPacket.back(_, p.getId, 3, 160 - Arena.LeastStake))
    assertEquals(0, gold)
    assertEquals(4, rulesOf(m).asked.size)
  }

  @Test def withNobodyKeepingThePitItIsRefusedAndEveryCoinComesBack(): Unit = Sim() { clock =>
    val m = tavern(clock, new Rules(keeps = false))
    val p = m.join(CharacterId.Wizard, 10, 30)
    give(m, p, 300)
    val sent = ask(m, p, ArenaPacket.offer(_, p.getId, 0, Arena.Evens, 120))
    assertEquals(Seq(Arena.Refusal.NotHere.toInt), refusals(sent))
    assertEquals("every coin back", 300, m.instance.goldOf(p.getId))
    assertEquals("out, and back from the book", Seq(GoldSource.STAKED, GoldSource.BOOK), purses(sent).map(_.getWord))
    assertEquals(Seq(Arena.Refusal.NotHere.toInt), refusals(ask(m, p, ArenaPacket.post(_, p.getId, Arena.Brawl))))
  }

  @Test def aMatchHasNoPit(): Unit = Sim() { clock =>
    val m = new SimMatch(clock, room())
    m.instance.zone = new Rules()
    val p = m.join(CharacterId.Wizard, 10, 30)
    assertTrue("a match takes no request and says nothing", ask(m, p, ArenaPacket.post(_, p.getId, Arena.Duel)).isEmpty)
    assertTrue(m.instance.zone.asInstanceOf[Rules].asked.isEmpty)
  }

  // ── The pit told ─────────────────────────────────────────────────────

  private val Bob = new UUID(0xB0BL, 2L)
  private def view(msLeft: Int, version: Int = 3): ArenaView =
    ArenaView(Arena.Betting, Arena.Duel, -1, 2, msLeft, version, watchable = false,
      Seq(ArenaView.Seat(Bob, 0, 0, 3.toByte, ArenaPacket.Challenger, "Bob"), ArenaView.Seat(new UUID(1L, 1L), 1, 1, 4.toByte, 0, "Cat")),
      Seq(ArenaView.Offer(1, Bob, 1, Arena.Evens, false, 100, 100, 0, "Bob")), Nil)

  @Test def thePitIsToldToTheWholeRoomAndToAnArrivalWithItsTimeWorkedOutAnew(): Unit = Sim() { clock =>
    val m = tavern(clock)
    val p = m.join(CharacterId.Wizard, 10, 30)
    val q = m.join(CharacterId.Monk, 30, 30)
    m.clearSent()
    m.instance.tellArena(view(msLeft = 40000))
    Seq(p, q).foreach { who =>
      val told = m.tcpSent(who).collect { case a: ArenaPacket => a }
      assertEquals(s"a STATE, its seats, its offer and an END to ${who.getName}",
        Seq(ArenaAction.STATE, ArenaAction.SEAT, ArenaAction.SEAT, ArenaAction.OFFER_STATE, ArenaAction.END), told.map(_.getAction))
      assertEquals(40000, told.head.getMsLeft)
      assertEquals(3, told.last.getVersion)
    }
    assertSame(m.instance.arenaView, m.instance.arenaView)
    // Five seconds on, someone comes in: told it as it stands, with five seconds less left
    clock.advance(5000)
    val r = m.arrive(CharacterId.Spaceman)
    val told = m.tcpSent(r).collect { case a: ArenaPacket => a }
    assertEquals(ArenaAction.STATE, told.head.getAction)
    assertEquals(35000, told.head.getMsLeft)
    assertEquals(ArenaAction.END, told.last.getAction)
  }

  @Test def theBooksWordPaysIntoThePurseBeforeItIsSaidAndOnlyToWhoeverIsHere(): Unit = Sim() { clock =>
    val m = tavern(clock)
    val p = m.join(CharacterId.Wizard, 10, 30)
    m.clearSent()
    val word = ArenaPacket.word(77, p.getId, Arena.Word.Won, side = 0, gold = 250, net = 150)
    assertTrue(m.instance.arenaWord(p.getId, word, 250))
    assertEquals(250, m.instance.goldOf(p.getId))
    val sent = m.tcpSent(p)
    val purse = sent.indexWhere { case g: GoldPacket => g.getAction == GoldAction.PURSE && g.getWord == GoldSource.BOOK; case _ => false }
    val said = sent.indexWhere { case a: ArenaPacket => a.getWord == Arena.Word.Won; case _ => false }
    assertTrue(s"the gold ($purse), then the word ($said)", purse >= 0 && said > purse)
    // A word with nothing to pay
    assertTrue(m.instance.arenaWord(p.getId, ArenaPacket.word(78, p.getId, Arena.Word.Lost), 0))
    assertEquals(250, m.instance.goldOf(p.getId))
    // Nobody here by that id: the central server sends it on to wherever they are
    assertFalse(m.instance.arenaWord(UUID.randomUUID(), word, 250))
  }

  // ── Out to a bout ────────────────────────────────────────────────────

  @Test def aFighterGoesOutAsThroughADoorCarryingEverything(): Unit = Sim() { clock =>
    val m = tavern(clock)
    val p = m.join(CharacterId.Wizard, 10, 30)
    give(m, p, 420)
    m.clearSent()
    assertEquals(Arenas.Went, m.instance.toArena(p.getId, Arenas.Fighter))
    assertFalse("out of the room", m.instance.registry.contains(p.getId))
    val cut = m.tcpSent(p).collect { case e: GameEventPacket if e.getEventType == GameEvent.CROSSING => e }
    assertEquals(1, cut.size)
    assertEquals(CrossingWord.TO_THE_ARENA, cut.head.getRank)
    val gone = rulesOf(m).gone
    assertEquals(1, gone.size)
    assertEquals(p.getId, gone.head._1)
    assertEquals(Arenas.Fighter, gone.head._3)
    assertEquals("their purse with them", 420, gone.head._2.gold)
    // Gone, nobody by that id goes again
    assertEquals(Arenas.NotHere, m.instance.toArena(p.getId, Arenas.Fighter))
    assertEquals(Arenas.NotHere, m.instance.toArena(UUID.randomUUID(), Arenas.Watcher))
  }

  @Test def theDeadGoOnceTheyAreBackButNotOnceItIsCalledOffOrItsMinuteHasRun(): Unit = Sim() { clock =>
    val m = tavern(clock)
    val p = m.join(CharacterId.Wizard, 10, 30)
    val q = m.join(CharacterId.Monk, 30, 30)
    val r = m.join(CharacterId.Spaceman, 20, 10)
    Seq(p, q, r).foreach(_.setHealth(0))
    assertEquals(Arenas.Later, m.instance.toArena(p.getId, Arenas.Watcher))
    assertEquals(Arenas.Later, m.instance.toArena(q.getId, Arenas.Fighter))
    assertEquals(Arenas.Later, m.instance.toArena(r.getId, Arenas.Fighter))
    m.instance.arenaSweep()
    assertTrue("nobody goes while dead", rulesOf(m).gone.isEmpty)
    // q's is called off meanwhile
    m.instance.arenaCalledOff(q.getId)
    Seq(p, q).foreach(who => who.setHealth(who.getMaxHealth))
    m.instance.arenaSweep()
    assertEquals("p back and gone, as what they were asked out as", Seq((p.getId, Arenas.Watcher)),
      rulesOf(m).gone.map(g => (g._1, g._3)).toSeq)
    assertTrue(m.instance.registry.contains(q.getId))
    // r back only past the pit's minute: let be
    clock.advance(Arena.StartingMs + 1)
    m.instance.arenaSweep()
    r.setHealth(r.getMaxHealth)
    m.instance.arenaSweep()
    assertEquals(1, rulesOf(m).gone.size)
    assertTrue(m.instance.registry.contains(r.getId))
  }
}
