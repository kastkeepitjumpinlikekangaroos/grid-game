package com.gridgame.server

import com.gridgame.common.GameClock
import com.gridgame.common.model.{Gold => Coin, _}
import com.gridgame.common.protocol._
import com.gridgame.server.cluster.ZoneSpec
import com.gridgame.server.game.{Carried, ZoneRules}
import org.junit.Assert._
import org.junit.Test

import java.util.UUID
import java.util.concurrent.{CountDownLatch, CyclicBarrier, Executors, TimeUnit}
import scala.collection.mutable

/**
 * A town's tavern as a zone's server keeps it (design/mmo.md, *Taverns*; server/game `Taverns`), on a clock of
 * the test's own: its barkeep pours whoever stands by them a beer, for a little gold, drunk there and then, the
 * gold taken and the drink put in them as one; the drinker told what they have left and how long they are drunk
 * for, everyone in sight that it was drunk, and how drunk the drinker is as that changes; six in them at once and
 * no more; refused, told why, nothing taken; drink wearing off on the player tick, a death taking it all away, and
 * a gate or a door carrying it; two at once with the gold for one, or room for one more, pouring one; nothing of
 * it in a match.
 *
 * The zone is a room of the test's own named as the Citadel's tavern is (its one region the room, so it is an
 * inside to the server), with Old Garrick, its barkeep, at (Kx, Ky), Flint the shopkeeper across the room (who
 * pours nothing), and the room's door out on its near edge.
 */
class TavernsTest {
  private val Size = 40
  private val Kx = 20
  private val Ky = 8
  private val Garrick = NpcDef.keeperOf("citadel_tavern")
  private val Flint = NpcDef.keeperOf("citadel_shop")
  // Before the bar, two cells from the barkeep, where a drinker stands; and by the shopkeeper
  private val Bx = Kx
  private val By = Ky + 2
  private val Fx = 6
  private val Fy = 30
  private val Door = Gate("door", "citadel", "tavern", 19, Size - 1, 3, 1, 20, Size - 5, door = true)
  private val Beer = Tavern.Beer

  private def room(barkeep: Boolean = true): WorldData = {
    val tiles = Array.fill[Tile](Size, Size)(Tile.Grass)
    new WorldData("tavern", Size, Size, tiles, Seq(new Position(5, 20), new Position(35, 20)), "indoors",
      Seq(Region(com.gridgame.common.WorldRegistry.mmoZoneTitle("citadel_tavern"), "indoors", Size / 2, Size / 2, Size)),
      Seq(Door), null, Nil, (if (barkeep) Seq(Npc(Garrick.key, Kx, Ky)) else Nil) :+ Npc(Flint.key, Fx, Fy))
  }

  private def tavern(clock: GameClock.Manual, on: WorldData = room(), persistent: Boolean = true): SimMatch =
    new SimMatch(clock, on, persistent = persistent)

  private var seq = 0
  /** `p` asks for one of `drink` at `price` (the tavern's, unless the test says otherwise), as their client
    * would: what they were sent since. */
  private def order(m: TestMatch, p: Player, drink: Drink = Beer, price: Int = -1): Seq[Packet] =
    orderId(m, p, drink.id, if (price >= 0) price else drink.price)
  private def orderId(m: TestMatch, p: Player, drinkId: Byte, price: Int): Seq[Packet] = {
    seq += 1
    assertFalse("nothing of it is anyone else's to hear as it comes",
      m.instance.handler.processPacket(PacketSerializer.deserialize(GoldPacket.drink(seq, p.getId, drinkId, price).serialize()), null, null))
    m.tcpSent(p)
  }
  private def golds(sent: Seq[Packet]): Seq[GoldPacket] = sent.collect { case g: GoldPacket => g }
  private def refusals(sent: Seq[Packet]): Seq[Byte] = golds(sent).filter(_.getAction == GoldAction.DRINK_REFUSED).map(_.getWord)
  private def purses(sent: Seq[Packet]): Seq[GoldPacket] = golds(sent).filter(_.getAction == GoldAction.PURSE)
  private def drank(sent: Seq[Packet]): Seq[GoldPacket] = golds(sent).filter(_.getAction == GoldAction.DRANK)
  /** The levels the updates about `who` among `sent` say, in order. */
  private def levelsTold(sent: Seq[Packet], who: Player): Seq[Int] =
    sent.collect { case u: PlayerUpdatePacket if u.getPlayerId == who.getId => Tavern.levelIn(u.getEffectFlags2) }
  private def at(p: Player, x: Int, y: Int): Unit = p.setPosition(new Position(x, y))

  /** `amount` of gold into `p`'s purse the way any comes off the ground: laid where they stand, and taken once
    * it has settled. */
  private def give(m: SimMatch, p: Player, amount: Int): Unit = {
    val had = m.instance.goldOf(p.getId)
    val where = p.getPosition
    m.instance.layGold(where.getX, where.getY, amount)
    m.clock.advance(Coin.SettleMs)
    m.tick()
    assertEquals(had + amount, m.instance.goldOf(p.getId))
    m.clearSent()
  }

  private def drinker(m: SimMatch, gold: Int, connected: Boolean = true): Player = {
    val p = m.join(CharacterId.Wizard, Bx, By, connected = connected)
    if (gold > 0) give(m, p, gold)
    p
  }

  // ── Drinking ─────────────────────────────────────────────────────────────

  @Test def aPlayerDrinksABeerAndEveryoneSeesIt(): Unit = Sim() { clock =>
    val m = tavern(clock)
    val p = drinker(m, 100)
    val friend = m.join(CharacterId.Monk, Bx + 3, By + 2)
    m.clearSent()
    val sent = order(m, p)
    // Their purse, as it is poured: all they have left, what it cost, which drink, where the barkeep stands, and how
    // long they are drunk for now
    val purse = purses(sent)
    assertEquals(1, purse.size)
    assertEquals(GoldSource.DRANK, purse.head.getWord)
    assertEquals((100 - Beer.price, Beer.price, Beer.id, Kx, Ky, Tavern.MsPerDrink.toInt),
      (purse.head.getTotal, purse.head.getAmount, purse.head.getItem, purse.head.getX, purse.head.getY, purse.head.getDrunkMs))
    assertEquals(100 - Beer.price, m.instance.goldOf(p.getId))
    assertTrue("no refusal", refusals(sent).isEmpty)
    // ...and that they drank it, as everyone in sight is told, them too: where, which, how drunk now and for how long
    val seen = drank(sent)
    assertEquals(1, seen.size)
    assertEquals((p.getId, Beer.id, Bx, By, Tavern.Tipsy, Tavern.MsPerDrink.toInt),
      (seen.head.getPlayerId, seen.head.getItem, seen.head.getX, seen.head.getY, seen.head.getWord.toInt, seen.head.getDrunkMs))
    assertTrue("the purse first", sent.indexOf(purse.head) < sent.indexOf(seen.head))
    // ...and how drunk they are now, by TCP, which a datagram lost would leave them not knowing
    assertEquals(Seq(Tavern.Tipsy), levelsTold(sent, p))
    assertEquals(Tavern.Tipsy, m.instance.drunkLevel(p.getId))
    // Everyone else saw it drunk, and sees them tipsy; nothing of anyone's purse
    val theirs = m.sent(friend)
    assertEquals(Seq(p.getId), drank(theirs).map(_.getPlayerId))
    assertTrue(purses(theirs).isEmpty)
    assertEquals(Seq(Tavern.Tipsy), levelsTold(theirs, p).distinct)
    // The journal says what was drunk, from whom, for how much
    assertTrue(m.instance.journal.lines.exists(l => l.contains("drank a Beer for 5 gold from Old Garrick: 1 in them")))
  }

  @Test def drinksAddUpLevelByLevelToSixAndNoMore(): Unit = Sim() { clock =>
    val m = tavern(clock)
    val p = drinker(m, 100)
    var levels = Seq.empty[Int]
    for (n <- 1 to Tavern.MostDrinks) {
      val sent = order(m, p)
      assertEquals(s"drink $n", n * Tavern.MsPerDrink, purses(sent).head.getDrunkMs.toLong)
      levels ++= levelsTold(sent, p)
      assertEquals(s"drink $n", Tavern.levelOf(n * Tavern.MsPerDrink), m.instance.drunkLevel(p.getId))
    }
    // Told as it changed, and only then: tipsy at one, drunk at two, smashed at four
    assertEquals(Seq(Tavern.Tipsy, Tavern.Drunk, Tavern.Smashed), levels)
    assertEquals(100 - Tavern.MostDrinks * Beer.price, m.instance.goldOf(p.getId))
    // A seventh: they have had enough, whatever is in their purse, and nothing is taken
    val seventh = order(m, p)
    assertEquals(Seq(ShopRefusal.HAD_ENOUGH), refusals(seventh))
    assertTrue(purses(seventh).isEmpty && drank(seventh).isEmpty)
    assertEquals(100 - Tavern.MostDrinks * Beer.price, m.instance.goldOf(p.getId))
    // ...until one has worn off: one millisecond short, still enough; then poured, and six in them again
    clock.advance(Tavern.MsPerDrink - 1)
    assertEquals(Seq(ShopRefusal.HAD_ENOUGH), refusals(order(m, p)))
    clock.advance(1)
    val again = order(m, p)
    assertTrue(refusals(again).isEmpty)
    assertEquals(Tavern.MostDrinks * Tavern.MsPerDrink, purses(again).head.getDrunkMs.toLong)
  }

  @Test def drinkWearsOffAndEveryoneIsToldAsItDoes(): Unit = Sim() { clock =>
    val m = tavern(clock)
    val p = drinker(m, 100)
    val friend = m.join(CharacterId.Monk, Bx + 3, By + 2)
    for (_ <- 1 to 4) order(m, p)
    assertEquals(Tavern.Smashed, m.instance.drunkLevel(p.getId))
    m.clearSent()
    // Four in them, a drink's time each: smashed for one, drunk for two, tipsy for the last, then sober, each change
    // told on the next player tick and once, to them by TCP and to everyone in sight
    def playTo(ms: Long): Unit = m.advance(ms)
    playTo(Tavern.MsPerDrink - 100)
    assertEquals(Tavern.Smashed, m.instance.drunkLevel(p.getId))
    assertTrue("nothing changed, nothing said", levelsTold(m.tcpSent(p), p).isEmpty)
    playTo(300)
    assertEquals(Tavern.Drunk, m.instance.drunkLevel(p.getId))
    assertEquals(Seq(Tavern.Drunk), levelsTold(m.tcpSent(p), p))
    assertEquals(Seq(Tavern.Drunk), levelsTold(m.sent(friend), p).distinct)
    playTo(2 * Tavern.MsPerDrink)
    assertEquals(Tavern.Tipsy, m.instance.drunkLevel(p.getId))
    assertEquals(Seq(Tavern.Tipsy), levelsTold(m.tcpSent(p), p))
    playTo(Tavern.MsPerDrink)
    assertEquals(Tavern.Sober, m.instance.drunkLevel(p.getId))
    assertEquals(Seq(Tavern.Sober), levelsTold(m.tcpSent(p), p))
    // And sober, nothing more is said of it
    playTo(Tavern.MsPerDrink)
    assertTrue(levelsTold(m.tcpSent(p), p).isEmpty)
    assertEquals(0L, m.instance.drunkMsLeft(p.getId))
  }

  @Test def everyUpdateAboutThemSaysHowDrunk(): Unit = Sim() { clock =>
    val m = tavern(clock)
    val p = drinker(m, 100)
    assertEquals(0, m.instance.stateUpdate(p).getEffectFlags2 & Tavern.DrunkMask)
    order(m, p); order(m, p)
    val flags2 = m.instance.stateUpdate(p).getEffectFlags2
    assertEquals(Tavern.Drunk, Tavern.levelIn(flags2))
    assertEquals("nothing else of it", 0, flags2 & ~Tavern.DrunkMask)
    // Someone else's say nothing of it
    val sober = m.join(CharacterId.Monk, Bx + 3, By)
    assertEquals(0, m.instance.stateUpdate(sober).getEffectFlags2 & Tavern.DrunkMask)
  }

  @Test def eachRefusalSaysWhyAndTakesNothing(): Unit = Sim() { clock =>
    val m = tavern(clock)
    val p = drinker(m, 3)
    def nothingTaken(sent: Seq[Packet]): Unit = {
      assertTrue(purses(sent).isEmpty && drank(sent).isEmpty)
      assertEquals(Tavern.Sober, m.instance.drunkLevel(p.getId))
    }
    // Not the gold for it
    val poor = order(m, p)
    assertEquals(Seq(ShopRefusal.POOR), refusals(poor))
    nothingTaken(poor)
    assertEquals(3, m.instance.goldOf(p.getId))
    give(m, p, 50)
    // A drink no tavern pours, and a price they weren't shown
    assertEquals(Seq(ShopRefusal.NOT_SOLD), refusals(orderId(m, p, 77, 5)))
    assertEquals(Seq(ShopRefusal.PRICE), refusals(order(m, p, price = Beer.price - 1)))
    assertEquals(Seq(ShopRefusal.PRICE), refusals(order(m, p, price = Beer.price + 100)))
    // Too far from the barkeep: a talk and the server's slack away, and a step further
    at(p, Kx, Ky + (Quest.TalkCells + Quest.TalkSlackCells).toInt)
    assertTrue(refusals(order(m, p)).isEmpty)
    at(p, Kx, Ky + (Quest.TalkCells + Quest.TalkSlackCells).toInt + 1)
    val far = order(m, p)
    assertEquals(Seq(ShopRefusal.TOO_FAR), refusals(far))
    // ...and a shopkeeper pours nothing
    at(p, Fx, Fy + 2)
    assertEquals(Seq(ShopRefusal.TOO_FAR), refusals(order(m, p)))
    // The dead drink nothing
    at(p, Bx, By)
    p.setHealth(0)
    assertTrue(p.isDead)
    assertEquals(Seq(ShopRefusal.DEAD), refusals(order(m, p)))
    // Every refusal is in the journal
    assertTrue(m.instance.journal.lines.exists(_.contains("drink refused (had enough)")) ||
      m.instance.journal.lines.exists(_.contains("drink refused (not enough gold)")))
  }

  @Test def aBarkeepSellsNoItemsAndAShopkeeperPoursNoBeer(): Unit = Sim() { clock =>
    val m = tavern(clock)
    val p = drinker(m, 500)
    // Asking the barkeep for a shop's goods: by no shopkeeper
    seq += 1
    m.instance.handler.processPacket(PacketSerializer.deserialize(
      GoldPacket.buy(seq, p.getId, ItemType.Heart.id, Shop.HeartPrice).serialize()), null, null)
    val sent = m.tcpSent(p)
    assertEquals(Seq(ShopRefusal.TOO_FAR), golds(sent).filter(_.getAction == GoldAction.BUY_REFUSED).map(_.getWord))
    assertEquals(500, m.instance.goldOf(p.getId))
  }

  @Test def aRoomWithNoBarkeepPoursNothing(): Unit = Sim() { clock =>
    val m = tavern(clock, room(barkeep = false))
    val p = drinker(m, 100)
    assertEquals(Seq(ShopRefusal.TOO_FAR), refusals(order(m, p)))
    assertEquals(100, m.instance.goldOf(p.getId))
  }

  @Test def aMatchHasNoTavernAndSaysNothing(): Unit = Sim() { clock =>
    val m = tavern(clock, persistent = false)
    val p = m.join(CharacterId.Wizard, Bx, By)
    m.clearSent()
    assertTrue("not a word", golds(order(m, p)).isEmpty)
    assertEquals(Tavern.Sober, m.instance.drunkLevel(p.getId))
  }

  // ── A life, a gate, a door ───────────────────────────────────────────────

  @Test def aDeathSobersThemUp(): Unit = Sim() { clock =>
    val m = tavern(clock)
    val p = drinker(m, 100)
    for (_ <- 1 to 3) order(m, p)
    assertEquals(Tavern.Drunk, m.instance.drunkLevel(p.getId))
    // A shot of someone three cells off, at one health
    val shooter = m.join(CharacterId.Spaceman, Bx + 3, By)
    p.setHealth(1)
    m.launch(shooter, ProjectileType.NORMAL, -1f, 0f)
    var ticks = 0
    while (!p.isDead && ticks < 40) { m.tick(); ticks += 1 }
    assertTrue("they died", p.isDead)
    assertEquals("all of it gone", Tavern.Sober, m.instance.drunkLevel(p.getId))
    assertEquals(0L, m.instance.drunkMsLeft(p.getId))
    m.clearSent()
    // The next life starts sober, and says so
    m.instance.respawn(p.getId)
    assertFalse(p.isDead)
    val told = levelsTold(m.tcpSent(p), p)
    assertTrue("told of the new life", told.nonEmpty)
    assertTrue(told.forall(_ == Tavern.Sober))
    // And, back at the bar (the new life began at one of the room's spawn points), where all they carried fell as
    // they died (design/mmo.md, *Gold*) and is theirs again as they walk over it, drinks afresh from one
    at(p, Bx, By)
    clock.advance(Math.max(Coin.SettleMs, Crossing.SafeMs) + 100)
    m.tick()
    assertEquals(100 - 3 * Beer.price, m.instance.goldOf(p.getId))
    m.clearSent()
    assertEquals(Tavern.MsPerDrink, purses(order(m, p)).head.getDrunkMs.toLong)
  }

  @Test def drinkIsCarriedThroughADoorAndToldToAnArrival(): Unit = Sim() { clock =>
    val m = tavern(clock)
    val went = mutable.Buffer[Carried]()
    m.instance.zone = new ZoneRules {
      def shut(zone: String): Byte = 0
      def crossed(player: Player, g: Gate, carried: Carried): Unit = went += carried
      def moved(player: Player, carried: Carried): Unit = went += carried
      def killedFromAfar(killerId: UUID, victimId: UUID, victimCharacter: Byte): Unit = ()
    }
    val p = m.arrive(CharacterId.Wizard, new Position(Bx, By))
    clock.advance(Crossing.SafeMs + 100)
    give(m, p, 100)
    for (_ <- 1 to 3) order(m, p)
    clock.advance(10000)
    val left = 3 * Tavern.MsPerDrink - 10000
    assertEquals(left, m.instance.drunkMsLeft(p.getId))
    // Out through the door, a while after the fight it never was
    at(p, Door.padX + 1, Door.padY - 1)
    clock.advance(5000)
    val leftAtTheDoor = left - 5000
    assertTrue("the step onto the door is taken", m.move(p, Door.padX + 1, Door.padY, gapMs = 1) || went.nonEmpty)
    assertEquals("gone through, once", 1, went.size)
    assertEquals("carrying how long they are drunk for yet", leftAtTheDoor - 1, went.head.drunkMs)
    assertEquals("which this zone no longer keeps", 0L, m.instance.drunkMsLeft(p.getId))
    // As the control link carries it, and back; nothing said for someone sober
    assertEquals(went.head.drunkMs, ZoneSpec.carriedFrom(ZoneSpec.carriedJson(went.head)).drunkMs)
    assertFalse(ZoneSpec.carriedJson(went.head.copy(drunkMs = 0L)).has("drunk"))
    assertEquals(0L, ZoneSpec.carriedFrom(ZoneSpec.carriedJson(went.head.copy(drunkMs = 0L))).drunkMs)
    // The town across puts it back in them, and says how drunk they came in
    val town = tavern(clock)
    val q = town.arrive(CharacterId.Wizard, new Position(10, 10), went.head, p.getId)
    assertEquals(went.head.drunkMs, town.instance.drunkMsLeft(q.getId))
    assertEquals(Tavern.levelOf(went.head.drunkMs), town.instance.drunkLevel(q.getId))
    assertTrue(levelsTold(town.tcpSent(q), q).contains(Tavern.Drunk))
    // An arrival from the hub afresh comes in sober and is told nothing of it
    val fresh = town.arrive(CharacterId.Monk)
    assertEquals(Tavern.Sober, town.instance.drunkLevel(fresh.getId))
  }

  @Test def aLeaversDrinkIsForgotten(): Unit = Sim() { clock =>
    val m = tavern(clock)
    val p = drinker(m, 100)
    order(m, p)
    m.instance.handler.removePlayer(p.getId)
    assertEquals(0L, m.instance.drunkMsLeft(p.getId))
    assertEquals(Tavern.Sober, m.instance.drunkLevel(p.getId))
  }

  // ── Two at once ──────────────────────────────────────────────────────────
  // (The drinker has no connection, as a match's bots have none, and what each round came to is read off the
  // server's own state and its journal: two threads writing one test channel at once, as these would, can lose
  // or double what it holds, or hang it (an EmbeddedChannel runs a write on whoever calls it), where a real
  // connection's writes are queued on its own loop. Connected, a round in ten came to that)

  private def journalCount(m: TestMatch, what: String): Int = m.instance.journal.lines.count(_.contains(what))

  @Test def twoAskingAtOnceWithTheGoldForOneDrinkOne(): Unit = Sim() { clock =>
    val m = tavern(clock)
    val pool = Executors.newFixedThreadPool(2)
    try {
      for (round <- 1 to 150) {
        val p = drinker(m, Beer.price + 2, connected = false)
        val drunkBefore = journalCount(m, "drank a Beer")
        val poorBefore = journalCount(m, "drink refused (not enough gold)")
        val go = new CyclicBarrier(2)
        val done = new CountDownLatch(2)
        for (_ <- 1 to 2) pool.submit(new Runnable {
          def run(): Unit = try {
            go.await()
            m.instance.handler.processPacket(PacketSerializer.deserialize(
              GoldPacket.drink(round, p.getId, Beer.id, Beer.price).serialize()), null, null)
          } finally done.countDown()
        })
        assertTrue(done.await(10, TimeUnit.SECONDS))
        assertEquals(s"round $round: one drunk", Tavern.MsPerDrink, m.instance.drunkMsLeft(p.getId))
        assertEquals(s"round $round", 2, m.instance.goldOf(p.getId))
        assertEquals(s"round $round: one poured", drunkBefore + 1, journalCount(m, "drank a Beer"))
        assertEquals(s"round $round: one refused, for want of gold", poorBefore + 1, journalCount(m, "drink refused (not enough gold)"))
        m.instance.handler.removePlayer(p.getId)
      }
    } finally pool.shutdownNow()
  }

  @Test def twoAskingAtOnceWithRoomForOneMorePourOne(): Unit = Sim() { clock =>
    val m = tavern(clock)
    val pool = Executors.newFixedThreadPool(2)
    try {
      for (round <- 1 to 150) {
        val p = drinker(m, 100, connected = false)
        for (_ <- 1 until Tavern.MostDrinks)
          m.instance.handler.processPacket(PacketSerializer.deserialize(
            GoldPacket.drink(round, p.getId, Beer.id, Beer.price).serialize()), null, null)
        val enoughBefore = journalCount(m, "drink refused (had enough)")
        val go = new CyclicBarrier(2)
        val done = new CountDownLatch(2)
        for (_ <- 1 to 2) pool.submit(new Runnable {
          def run(): Unit = try {
            go.await()
            m.instance.handler.processPacket(PacketSerializer.deserialize(
              GoldPacket.drink(round, p.getId, Beer.id, Beer.price).serialize()), null, null)
          } finally done.countDown()
        })
        assertTrue(done.await(10, TimeUnit.SECONDS))
        assertEquals(s"round $round: six in them", Tavern.MostDrinks * Tavern.MsPerDrink, m.instance.drunkMsLeft(p.getId))
        assertEquals(s"round $round: paid for six", 100 - Tavern.MostDrinks * Beer.price, m.instance.goldOf(p.getId))
        assertEquals(s"round $round: one refused, had enough", enoughBefore + 1, journalCount(m, "drink refused (had enough)"))
        m.instance.handler.removePlayer(p.getId)
      }
    } finally pool.shutdownNow()
  }

  @Test def garrickKeepsTheCitadelsTavern(): Unit = {
    assertNotNull(Garrick)
    assertTrue(Garrick.keepsTavern)
    assertFalse(Garrick.keepsShop)
    assertEquals("citadel_tavern", Garrick.zone)
    assertEquals("Old Garrick", Garrick.name)
  }
}
