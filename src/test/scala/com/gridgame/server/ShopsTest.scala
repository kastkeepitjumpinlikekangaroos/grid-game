package com.gridgame.server

import com.gridgame.common.Constants
import com.gridgame.common.model.{Gold => Coin, _}
import com.gridgame.common.protocol._
import org.junit.Assert._
import org.junit.Test

import java.util.UUID
import java.util.concurrent.{CountDownLatch, CyclicBarrier, Executors, TimeUnit}

/**
 * A town's shop as a zone's server keeps it (design/mmo.md, *Shops*; server/game `Shops`), on a clock of
 * the test's own: its keeper sells whoever stands by them the items that lie on the ground, at the shop's
 * prices, for the gold in their purse and while they have room for it, the gold taken and the item given
 * as one, and the buyer told both; refused, told why, nothing taken or given; two at once with the gold
 * for one buying one; nothing of it in a match. And the two things that came with it: no item lies on a
 * building's floor for the taking, and no fence goes up on or beside a door.
 *
 * The zone is a room of the test's own named as the Citadel's shop is (its one region the room, so it is
 * an inside to the server), with Flint, its keeper, at (Kx, Ky), Captain Aldric across the room (who sells
 * nothing), and the room's door out on its near edge.
 */
class ShopsTest {
  private val Size = 40
  private val Kx = 20
  private val Ky = 8
  private val Flint = NpcDef.keeperOf("citadel_shop")
  // Before the counter, two cells from the keeper, where a buyer stands
  private val Bx = Kx
  private val By = Ky + 2
  private val Door = Gate("door", "citadel", "shop", 19, Size - 1, 3, 1, 20, Size - 5, door = true)
  private val Shop_ = com.gridgame.common.model.Shop

  private def room(keeper: Boolean = true, region: String = WorldRegistryTitle): WorldData = {
    val tiles = Array.fill[Tile](Size, Size)(Tile.Grass)
    new WorldData("shop", Size, Size, tiles, Seq(new Position(5, 30), new Position(35, 30)), "indoors",
      Seq(Region(region, "indoors", Size / 2, Size / 2, Size)), Seq(Door), null, Nil,
      (if (keeper) Seq(Npc(Flint.key, Kx, Ky)) else Nil) :+ Npc("aldric", 5, 5))
  }
  private def WorldRegistryTitle: String = com.gridgame.common.WorldRegistry.mmoZoneTitle("citadel_shop")

  private def shop(clock: com.gridgame.common.GameClock.Manual, on: WorldData = room(), persistent: Boolean = true): SimMatch =
    new SimMatch(clock, on, persistent = persistent)

  private var seq = 0
  /** `p` asks to buy one of `item` at `price` (the shop's, unless the test says otherwise), as their
    * client would: what they were sent since. */
  private def buy(m: TestMatch, p: Player, item: ItemType, price: Int = -1): Seq[Packet] =
    buyId(m, p, item.id, if (price >= 0) price else Shop_.priceOf(item))
  private def buyId(m: TestMatch, p: Player, itemId: Byte, price: Int): Seq[Packet] = {
    seq += 1
    assertFalse("nothing of it is anyone else's to hear",
      m.instance.handler.processPacket(PacketSerializer.deserialize(GoldPacket.buy(seq, p.getId, itemId, price).serialize()), null, null))
    m.tcpSent(p)
  }
  private def golds(sent: Seq[Packet]): Seq[GoldPacket] = sent.collect { case g: GoldPacket => g }
  private def refusals(sent: Seq[Packet]): Seq[Byte] = golds(sent).filter(_.getAction == GoldAction.BUY_REFUSED).map(_.getWord)
  private def inventory(m: TestMatch, p: Player): Seq[ItemType] = m.instance.itemManager.getInventory(p.getId).map(_.itemType).toSeq
  private def at(p: Player, x: Int, y: Int): Unit = p.setPosition(new Position(x, y))

  /** `amount` of gold into `p`'s purse the way any comes off the ground: laid where they stand, and taken
    * once it has settled. */
  private def give(m: SimMatch, p: Player, amount: Int): Unit = {
    val had = m.instance.goldOf(p.getId)
    val where = p.getPosition
    m.instance.layGold(where.getX, where.getY, amount)
    m.clock.advance(Coin.SettleMs)
    m.tick()
    assertEquals(had + amount, m.instance.goldOf(p.getId))
    m.tcpSent(p)
  }

  private def buyer(m: SimMatch, gold: Int): Player = {
    val p = m.join(CharacterId.Wizard, Bx, By)
    if (gold > 0) give(m, p, gold)
    p
  }

  // ── Buying ───────────────────────────────────────────────────────────────

  @Test def aPlayerBuysAnItemFromTheKeeperTheyStandByAndIsToldWhatTheyHaveLeft(): Unit = Sim() { clock =>
    val m = shop(clock)
    val p = buyer(m, 300)
    val sent = buy(m, p, ItemType.Shield)
    // Their purse, as it is bought: all they have left, what it cost, what it was, where the keeper stands
    val purse = golds(sent).filter(_.getAction == GoldAction.PURSE)
    assertEquals(1, purse.size)
    val word = purse.head
    assertEquals(GoldSource.SPENT, word.getWord)
    assertEquals((50, Shop_.ShieldPrice, ItemType.Shield.id, Kx, Ky), (word.getTotal, word.getAmount, word.getItem, word.getX, word.getY))
    assertEquals(50, m.instance.goldOf(p.getId))
    // ...then the item, into their inventory as any item put there is, under the server's own number for it
    val items = sent.collect { case i: ItemPacket => i }
    assertEquals(1, items.size)
    assertEquals((ItemAction.INVENTORY, ItemType.Shield.id, p.getId), (items.head.getAction, items.head.getItemTypeId, items.head.getPlayerId))
    assertEquals(Seq(ItemType.Shield), inventory(m, p))
    assertEquals(items.head.getItemId, m.instance.itemManager.getInventory(p.getId).head.id)
    assertTrue("the purse first, then the item", sent.indexOf(word) < sent.indexOf(items.head))
    assertTrue("no refusal", refusals(sent).isEmpty)
    // The journal says what was bought, from whom, for how much
    assertTrue(m.instance.journal.lines.exists(l => l.contains("bought a Shield for 250 gold from Flint")))
  }

  @Test def everythingAShopSellsIsSoldAtItsPrice(): Unit = Sim() { clock =>
    val m = shop(clock)
    val total = Shop_.Goods.map(Shop_.priceOf).sum
    val p = buyer(m, total)
    var left = total
    for (t <- Shop_.Goods) {
      val sent = buy(m, p, t)
      left -= Shop_.priceOf(t)
      assertEquals(s"a ${t.name}", Seq(left), golds(sent).filter(_.getAction == GoldAction.PURSE).map(_.getTotal))
    }
    assertEquals(0, m.instance.goldOf(p.getId))
    assertEquals(Shop_.Goods.toSet, inventory(m, p).toSet)
    // With nothing left, nothing more: refused, and nothing taken or given
    assertEquals(Seq(ShopRefusal.POOR), refusals(buy(m, p, ItemType.Heart)))
    assertEquals(Shop_.Goods.size, inventory(m, p).size)
  }

  @Test def theLastCoinBuysItAndOneShortDoesNot(): Unit = Sim() { clock =>
    val m = shop(clock)
    val p = buyer(m, Shop_.HeartPrice - 1)
    val short = buy(m, p, ItemType.Heart)
    assertEquals("a coin short: refused", Seq(ShopRefusal.POOR), refusals(short))
    assertTrue("...and nothing said of the purse", golds(short).forall(_.getAction != GoldAction.PURSE))
    assertTrue(short.collect { case i: ItemPacket => i }.isEmpty)
    assertEquals(Shop_.HeartPrice - 1, m.instance.goldOf(p.getId))
    assertTrue(inventory(m, p).isEmpty)
    give(m, p, 1)
    assertTrue(refusals(buy(m, p, ItemType.Heart)).isEmpty)
    assertEquals(0, m.instance.goldOf(p.getId))
    assertEquals(Seq(ItemType.Heart), inventory(m, p))
  }

  @Test def aFullInventoryBuysNothingAndKeepsItsGold(): Unit = Sim() { clock =>
    val m = shop(clock)
    val p = buyer(m, 1000)
    for (_ <- 1 until Constants.MAX_INVENTORY_SIZE) m.instance.itemManager.giveIfRoom(p.getId, ItemType.Star)
    assertTrue("the last room taken", refusals(buy(m, p, ItemType.Heart)).isEmpty)
    assertEquals(1000 - Shop_.HeartPrice, m.instance.goldOf(p.getId))
    val full = buy(m, p, ItemType.Heart)
    assertEquals(Seq(ShopRefusal.FULL), refusals(full))
    assertEquals("nothing taken", 1000 - Shop_.HeartPrice, m.instance.goldOf(p.getId))
    assertEquals(Constants.MAX_INVENTORY_SIZE, inventory(m, p).size)
    assertTrue(golds(full).forall(_.getAction != GoldAction.PURSE))
  }

  @Test def onlyFromWithinATalkOfTheKeeper(): Unit = Sim() { clock =>
    val m = shop(clock)
    val p = buyer(m, 1000)
    // A talk's reach and the server's slack for where it has them: 6.5 cells
    at(p, Kx, Ky + 6)
    assertTrue(refusals(buy(m, p, ItemType.Heart)).isEmpty)
    at(p, Kx, Ky + 7)
    assertEquals(Seq(ShopRefusal.TOO_FAR), refusals(buy(m, p, ItemType.Heart)))
    // By someone who sells nothing (a quest giver): nobody to buy from
    at(p, 6, 5)
    assertEquals(Seq(ShopRefusal.TOO_FAR), refusals(buy(m, p, ItemType.Heart)))
    assertEquals(Seq(ItemType.Heart), inventory(m, p))
    assertEquals(1000 - Shop_.HeartPrice, m.instance.goldOf(p.getId))
  }

  @Test def aZoneWithNoKeeperSellsNothing(): Unit = Sim() { clock =>
    val m = shop(clock, room(keeper = false))
    val p = buyer(m, 1000)
    assertEquals(Seq(ShopRefusal.TOO_FAR), refusals(buy(m, p, ItemType.Heart)))
    assertEquals(1000, m.instance.goldOf(p.getId))
  }

  @Test def theDeadBuyNothing(): Unit = Sim() { clock =>
    val m = shop(clock)
    val p = buyer(m, 1000)
    p.setHealth(0)
    assertTrue(p.isDead)
    assertEquals(Seq(ShopRefusal.DEAD), refusals(buy(m, p, ItemType.Heart)))
    assertTrue(inventory(m, p).isEmpty)
  }

  @Test def nothingIsSoldThatNoShopSellsNorAtAPriceThePlayerWasNotShown(): Unit = Sim() { clock =>
    val m = shop(clock)
    val p = buyer(m, 1000)
    for (id <- Seq(0, 9, 77, -1)) {
      val sent = buyId(m, p, id.toByte, 25)
      assertEquals(s"item $id", Seq(ShopRefusal.NOT_SOLD), refusals(sent))
      assertEquals("said of the item asked for", Seq(id.toByte), golds(sent).map(_.getItem))
    }
    // Their client's prices aren't the server's: nothing is charged that the player didn't agree to, dearer or cheaper
    for (price <- Seq(1, Shop_.ShieldPrice - 1, Shop_.ShieldPrice + 1, 0)) assertEquals(Seq(ShopRefusal.PRICE), refusals(buy(m, p, ItemType.Shield, price)))
    assertEquals(1000, m.instance.goldOf(p.getId))
    assertTrue(inventory(m, p).isEmpty)
    assertEquals("each refusal in the journal", 8, m.instance.journal.lines.count(_.contains("purchase refused")))
  }

  @Test def aMatchHasNoShopAndSaysNothing(): Unit = Sim() { clock =>
    val m = shop(clock, persistent = false)
    val p = m.join(CharacterId.Wizard, Bx, By)
    val sent = buy(m, p, ItemType.Heart)
    assertTrue("nothing said", golds(sent).isEmpty && sent.collect { case i: ItemPacket => i }.isEmpty)
    assertTrue(inventory(m, p).isEmpty)
  }

  @Test def anItemBoughtIsUsedAsAnyOther(): Unit = Sim() { clock =>
    val m = shop(clock)
    val p = buyer(m, 100)
    val bought = buy(m, p, ItemType.Heart).collect { case i: ItemPacket => i }.head
    p.setHealth(1)
    seq += 1
    m.instance.handler.processPacket(PacketSerializer.deserialize(
      new ItemPacket(seq, p.getId, Bx, By, ItemType.Heart.id, bought.getItemId, ItemAction.USE).serialize()), null, null)
    assertEquals("healed to full", p.getMaxHealth, p.getHealth)
    assertTrue("used up", inventory(m, p).isEmpty)
  }

  @Test def aPurseKeepsItsOrderWithGoldPickedUpAsItBuys(): Unit = Sim() { clock =>
    // Bought and picked up between the two: what the player is told of their purse is in the order it happened
    val m = shop(clock)
    val p = buyer(m, 30)
    m.instance.layGold(Bx, By, 40)
    m.clock.advance(Coin.SettleMs)
    m.tick()
    val sent = buy(m, p, ItemType.Heart)
    val words = golds(sent).filter(_.getAction == GoldAction.PURSE).map(g => (g.getTotal, g.getWord))
    assertEquals(Seq((70, GoldSource.GROUND), (45, GoldSource.SPENT)), words)
    assertEquals(45, m.instance.goldOf(p.getId))
  }

  // ── Two at once ──────────────────────────────────────────────────────────

  @Test def twoAskingAtOnceWithTheGoldForOneBuyOne(): Unit = Sim() { clock =>
    val m = shop(clock)
    val pool = Executors.newFixedThreadPool(2)
    try {
      for (round <- 1 to 150) {
        val p = buyer(m, Shop_.ShieldPrice + Shop_.HeartPrice)
        val go = new CyclicBarrier(2)
        val done = new CountDownLatch(2)
        for (_ <- 1 to 2) pool.submit(new Runnable {
          def run(): Unit = try {
            go.await()
            m.instance.handler.processPacket(PacketSerializer.deserialize(
              GoldPacket.buy(round, p.getId, ItemType.Shield.id, Shop_.ShieldPrice).serialize()), null, null)
          } finally done.countDown()
        })
        assertTrue(done.await(10, TimeUnit.SECONDS))
        assertEquals(s"round $round: one bought", Seq(ItemType.Shield), inventory(m, p))
        assertEquals(s"round $round", Shop_.HeartPrice, m.instance.goldOf(p.getId))
        val sent = m.tcpSent(p)
        assertEquals(Seq(ShopRefusal.POOR), refusals(sent))
        assertEquals(1, golds(sent).count(_.getAction == GoldAction.PURSE))
        m.instance.handler.removePlayer(p.getId)
      }
    } finally pool.shutdownNow()
  }

  @Test def aPickupAtTheMomentOfBuyingNeverMakesAnEleventh(): Unit = Sim() { clock =>
    val m = shop(clock)
    val pool = Executors.newFixedThreadPool(2)
    try {
      for (round <- 1 to 150) {
        val p = buyer(m, 1000)
        for (_ <- 1 until Constants.MAX_INVENTORY_SIZE) m.instance.itemManager.giveIfRoom(p.getId, ItemType.Star)
        val item = new Item(100000 + round, Bx, By, ItemType.Gem)
        m.instance.itemManager.place(item)
        val go = new CyclicBarrier(2)
        val done = new CountDownLatch(2)
        pool.submit(new Runnable {
          def run(): Unit = try { go.await(); m.instance.itemManager.checkPickup(p.getId, Bx, By) } finally done.countDown()
        })
        pool.submit(new Runnable {
          def run(): Unit = try {
            go.await()
            m.instance.handler.processPacket(PacketSerializer.deserialize(
              GoldPacket.buy(round, p.getId, ItemType.Heart.id, Shop_.HeartPrice).serialize()), null, null)
          } finally done.countDown()
        })
        assertTrue(done.await(10, TimeUnit.SECONDS))
        assertEquals(s"round $round", Constants.MAX_INVENTORY_SIZE, inventory(m, p).size)
        val bought = inventory(m, p).contains(ItemType.Heart)
        assertEquals(s"round $round: paid only for what was given", if (bought) 1000 - Shop_.HeartPrice else 1000, m.instance.goldOf(p.getId))
        m.tcpSent(p)
        m.instance.itemManager.clearInventory(p.getId)
        m.instance.handler.removePlayer(p.getId)
      }
    } finally pool.shutdownNow()
  }

  // ── What came with it ────────────────────────────────────────────────────

  @Test def nothingLiesOnABuildingsFloorForTheTaking(): Unit = Sim() { clock =>
    // An inside's one region is named as its building is: no item spawns there (its shop sells them)
    val inside = shop(clock)
    assertTrue(inside.instance.insideABuilding)
    inside.instance.spawnItemBatch(10)
    assertEquals(0, inside.instance.itemManager.size)
    // A town's zone, named as a town is, has them as ever
    val town = shop(clock, room(region = "The Citadel"))
    assertFalse(town.instance.insideABuilding)
    town.instance.spawnItemBatch(10)
    assertEquals(10, town.instance.itemManager.size)
  }

  @Test def noFenceGoesUpOnOrBesideADoor(): Unit = Sim() { clock =>
    val m = shop(clock)
    val p = m.join(CharacterId.Wizard, 20, Size - 5)
    p.setDirection(Direction.Down)
    def fence(x: Int, y: Int): (Int, Seq[Packet]) = {
      val item = m.instance.itemManager.giveIfRoom(p.getId, ItemType.Fence)
      seq += 1
      m.instance.handler.processPacket(PacketSerializer.deserialize(
        new ItemPacket(seq, p.getId, x, y, ItemType.Fence.id, item.id, ItemAction.USE).serialize()), null, null)
      var placed = 0
      for (yy <- 0 until Size; xx <- 0 until Size) if (m.instance.world.getTile(xx, yy) == Tile.Fence) placed += 1
      (placed, m.tcpSent(p))
    }
    // On the door's pad, and a cell and two cells in from it: none of it, and the fence given back
    for (y <- Seq(Size - 1, Size - 2, Size - 3)) {
      val (placed, sent) = fence(20, y)
      assertEquals(s"at y $y", 0, placed)
      assertTrue(s"at y $y: given back", sent.collect { case i: ItemPacket => i.getAction }.contains(ItemAction.INVENTORY))
    }
    // Three cells in: it goes up, its three cells
    assertEquals(3, fence(20, Size - 4)._1)
    // ...and one put down off the door's corner, running toward it, has only the cells clear of the door
    p.setDirection(Direction.Left)
    assertEquals("two of its three", 5, fence(17, Size - 4)._1)
    assertEquals(Tile.Fence, m.instance.world.getTile(17, Size - 5))
    assertEquals(Tile.Fence, m.instance.world.getTile(17, Size - 4))
    for (x <- 15 to 25; y <- Size - 3 until Size) assertNotEquals(s"($x,$y)", Tile.Fence, m.instance.world.getTile(x, y))
  }

  @Test def flintKeepsTheCitadelsShop(): Unit = {
    // (What this test's room stands him in)
    assertNotNull(Flint)
    assertEquals("flint", Flint.key)
    assertTrue(Flint.keepsShop)
  }
}
