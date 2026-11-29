package com.gridgame.client

import com.gridgame.client.audio.AudioManager
import com.gridgame.client.game.Gold
import com.gridgame.client.input.GLKeyboardHandler
import com.gridgame.client.render.{MatchMenu, QuestPanel}
import com.gridgame.common.{Constants, WorldRegistry}
import com.gridgame.common.model._
import com.gridgame.common.protocol._
import org.junit.Assert._
import org.junit.{After, Test}
import org.lwjgl.glfw.GLFW._

import scala.collection.mutable

/**
 * A town's shop as the client keeps it (design/mmo.md, *Shops*; client/game `Gold`), through the real
 * keyboard handler (headless), with the shop's card on the client's own log: F by the keeper brings up
 * their goods, not a talk; Buy asks the zone's server for one at the price the card shows and changes
 * nothing here until it answers; its PURSE that SPENT is our gold, said in a notice and heard as coins,
 * no gain shown rising; the item comes as any item put in our inventory; without the gold, or the room,
 * nothing is asked and the HUD says why; a refusal the player can mend is said, one that isn't ours or
 * that they can't mend isn't; and nothing is bought from anyone who keeps no shop.
 */
class GameClientShopTest {
  private val Keeper = NpcDef.keeperOf("citadel_shop")
  private val Kx = 11
  private val Ky = 4
  private val giver = Npc("aldric", 40, 40)
  private val shop: WorldData = {
    val base = WorldData.createEmpty(60, 60)
    val title = WorldRegistry.mmoZoneTitle("citadel_shop")
    new WorldData(title, 60, 60, base.tiles, base.spawnPoints, "indoors",
      Seq(Region(title, "indoors", 30, 30, 40)), Nil, null, Nil, Seq(Npc(Keeper.key, Kx, Ky), giver))
  }
  private val t = new TestClient(shop)
  private val c = t.client
  private val panel = new QuestPanel(c.questLog)
  panel.onBuy = item => c.buyItem(item)
  private val keys = new GLKeyboardHandler(c, new MatchMenu(), panel)
  private var seq = 90000
  private val heard = mutable.Buffer[String]()
  AudioManager.heardBy = name => heard.synchronized(heard += name)

  @After def quiet(): Unit = AudioManager.heardBy = null

  private def nextSeq(): Int = { seq += 1; seq }

  /** In the world, in the shop, standing at (x, y) (before its counter by default), with `gold`. */
  private def inTheShop(gold: Int, x: Int = Kx, y: Int = Ky + 2): Unit = {
    c.joinMmo()
    t.lobby(LobbyAction.JOINED, lobbyId = 40, status = 1)
    t.startMatch(spawn = (x, y))
    t.receive(GoldPacket.purse(nextSeq(), t.id, gold, 0, GoldSource.SYNC, x, y))
    t.clearSent()
    heard.clear()
  }

  private def press(key: Int): Unit = keys.invoke(0L, key, 0, GLFW_PRESS, 0)
  private def asked: Seq[(Byte, Int)] = t.sent.collect { case g: GoldPacket if g.getAction == GoldAction.BUY => (g.getItem, g.getPrice) }
  private def given(item: ItemType): Unit =
    t.receive(new ItemPacket(nextSeq(), t.id, Kx, Ky + 2, item.id, nextSeq(), ItemAction.INVENTORY))

  @Test def fByTheKeeperBringsUpTheirGoodsAndBuyAsksTheServer(): Unit = {
    inTheShop(gold = 300)
    assertEquals(Keeper.key, c.npcInReach.npc)
    assertSame(c.npcInReach, c.shopkeeperInReach)
    press(GLFW_KEY_F)
    assertTrue("their goods, not a talk", panel.isShop)
    // The keyboard down to the shield, and F buys one at the price the card shows
    for (_ <- 0 to Shop.Goods.indexOf(ItemType.Shield)) press(GLFW_KEY_DOWN)
    press(GLFW_KEY_F)
    assertEquals(Seq((ItemType.Shield.id, Shop.ShieldPrice)), asked)
    assertTrue("up for more", panel.isShop)
    // Nothing changes here until the server says
    assertEquals(300, c.gold)
    assertEquals(0, c.getInventoryCount)
    assertNull(c.goldNotice)
  }

  @Test def theServersWordIsWhatWeHaveAndWhatWeBought(): Unit = {
    inTheShop(gold = 300)
    val gains = c.goldLog.heard
    t.receive(GoldPacket.spent(nextSeq(), t.id, 50, Shop.ShieldPrice, ItemType.Shield.id, Kx, Ky))
    assertEquals(50, c.gold)
    val n = c.goldNotice
    assertNotNull(n)
    assertEquals((Gold.Bought, Shop.ShieldPrice, ItemType.Shield), (n.kind, n.amount, n.item))
    assertFalse("news, not a refusal", n.refusal)
    assertEquals("Bought a Shield for 250 gold", n.text)
    assertEquals("coins changing hands", Seq("coins"), heard.toList)
    assertEquals("no gain shown rising", gains, c.goldLog.heard)
    // ...and the item, as any item put in our inventory
    given(ItemType.Shield)
    assertEquals(1, c.getItemCount(ItemType.Shield.id))
    // Someone else's purse is nothing of ours
    t.receive(GoldPacket.spent(nextSeq(), java.util.UUID.randomUUID(), 0, 25, ItemType.Heart.id, Kx, Ky))
    assertEquals(50, c.gold)
  }

  @Test def withoutTheGoldOrTheRoomNothingIsAskedAndTheHudSaysWhy(): Unit = {
    inTheShop(gold = Shop.HeartPrice - 1)
    assertTrue(c.buyItem(ItemType.Heart))
    assertTrue("nothing asked", asked.isEmpty)
    val poor = c.goldNotice
    assertEquals((Gold.Poor, Shop.HeartPrice), (poor.kind, poor.amount))
    assertTrue(poor.refusal)
    assertEquals("Not enough gold: a Heart costs 25", poor.text)
    // With the gold and no room
    t.receive(GoldPacket.purse(nextSeq(), t.id, 1000, 0, GoldSource.SYNC, Kx, Ky))
    for (_ <- 1 to Constants.MAX_INVENTORY_SIZE) given(ItemType.Heart)
    assertTrue(c.isInventoryFull)
    c.buyItem(ItemType.Heart)
    assertTrue("nothing asked", asked.isEmpty)
    assertEquals(Gold.Full, c.goldNotice.kind)
    assertEquals("Inventory full: use an item to make room", c.goldNotice.text)
    // A use makes room (a heart: a star would jump us away from the keeper), and it is asked
    c.useItem(ItemType.Heart.id)
    c.buyItem(ItemType.Heart)
    assertEquals(Seq((ItemType.Heart.id, Shop.HeartPrice)), asked)
  }

  @Test def nothingIsBoughtFromAnyoneWhoKeepsNoShop(): Unit = {
    inTheShop(gold = 1000, x = giver.x, y = giver.y + 2)
    assertEquals("someone to talk to", giver, c.npcInReach)
    assertNull("but nobody who sells", c.shopkeeperInReach)
    assertFalse(c.buyItem(ItemType.Heart))
    assertTrue(asked.isEmpty)
    // Too far from the keeper
    inTheShop(gold = 1000, x = Kx, y = Ky + 8)
    assertNull(c.shopkeeperInReach)
    assertFalse(c.buyItem(ItemType.Heart))
    assertTrue(asked.isEmpty)
  }

  @Test def aRefusalThePlayerCanMendIsSaid(): Unit = {
    inTheShop(gold = 1000)
    def refused(why: Byte, who: java.util.UUID = t.id): Gold.Notice = {
      c.goldNotice = null
      t.receive(GoldPacket.buyRefused(nextSeq(), who, ItemType.Star.id, why))
      c.goldNotice
    }
    assertEquals((Gold.Poor, Shop.StarPrice), { val n = refused(ShopRefusal.POOR); (n.kind, n.amount) })
    assertEquals(Gold.Full, refused(ShopRefusal.FULL).kind)
    assertEquals(Gold.NotByAKeeper, refused(ShopRefusal.TOO_FAR).kind)
    assertEquals("Too far from the shopkeeper", c.goldNotice.text)
    assertEquals(Gold.PriceChanged, refused(ShopRefusal.PRICE).kind)
    assertTrue(c.goldNotice.refusal)
    // Dead, or an item no shop sells: nothing to mend
    assertNull(refused(ShopRefusal.DEAD))
    assertNull(refused(ShopRefusal.NOT_SOLD))
    // Someone else's
    assertNull(refused(ShopRefusal.POOR, java.util.UUID.randomUUID()))
  }
}
