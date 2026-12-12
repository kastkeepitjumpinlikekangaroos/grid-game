package com.gridgame.common.model

import com.gridgame.common.{Constants, WorldRegistry}
import org.junit.Assert._
import org.junit.Test

/**
 * The MMO's shops as data (design/mmo.md, *Shops*; common/model `Shop`): what a shop sells and for how
 * much, held to the owner's ask ("Hearts should be cheap, and the rest should be reasonably expensive so
 * players are mindful that items are valuable") against what gold comes in; who keeps each town's shop;
 * and who a buyer stands near enough to.
 */
class ShopTest {
  private val Lumbering = CharacterDef.mobs.filter(_.moveSpeed < 0.6f)
  private val Running = CharacterDef.mobs.filter(_.moveSpeed >= 0.6f)
  private val Paid = QuestDef.all.filterNot(_.isEscort).map(_.reward)

  @Test def aShopSellsEveryItemThatLiesOnTheGroundInTheTraysOrder(): Unit = {
    assertEquals("the items that lie on the ground, each once", ItemType.spawnable.toSet, Shop.Goods.toSet)
    assertEquals(Shop.Goods.size, Shop.Goods.distinct.size)
    // The keys 1 to 8 use them in this order, and the tray holds them so (GLKeyboardHandler.processUseItem)
    assertEquals(Seq(ItemType.Heart, ItemType.Star, ItemType.Gem, ItemType.Shield, ItemType.Fence,
      ItemType.BloodDrop, ItemType.Cross, ItemType.Arrow), Shop.Goods)
    for (t <- Shop.Goods) {
      assertTrue(s"${t.name} is sold", Shop.sells(t))
      assertSame(t, Shop.goodsOf(t.id))
      assertTrue(s"${t.name} costs something", Shop.priceOf(t) > 0)
      assertTrue(s"${t.name} says what it does", t.description.trim.nonEmpty)
    }
    assertFalse(Shop.sells(null))
    for (id <- Seq(0, 9, 99, -1)) assertNull(s"no item $id", Shop.goodsOf(id.toByte))
    assertEquals(0, Shop.priceOf(null))
  }

  @Test def aHeartIsCheapAndTheRestAreDear(): Unit = {
    val heart = Shop.priceOf(ItemType.Heart)
    val rest = Shop.Goods.filterNot(_ == ItemType.Heart)
    // Cheap: the cheapest, and no more than any mob that lumbers drops (three to five of the ones that
    // run), so one comes after any fight
    assertTrue("a heart is the cheapest", rest.forall(t => Shop.priceOf(t) > heart))
    val leastLumberer = Lumbering.map(Gold.droppedBy).min
    assertTrue(s"a heart ($heart) costs no more than a mob that lumbers drops ($leastLumberer)", heart <= leastLumberer)
    // Dear: each at least four hearts and as much as the least a quest pays, none past the most
    for (t <- rest) {
      val price = Shop.priceOf(t)
      assertTrue(s"a ${t.name} ($price) is four hearts and more", price >= heart * 4)
      assertTrue(s"a ${t.name} ($price) costs what a quest pays at the least (${Paid.min})", price >= Paid.min)
      assertTrue(s"a ${t.name} ($price) costs no more than a quest pays at the most (${Paid.max})", price <= Paid.max)
      assertTrue(s"a ${t.name} ($price) is more than one of the mobs that run drops many times over",
        price >= Running.map(Gold.droppedBy).max * 10)
    }
    // Dearer the more it can turn a fight: a gem and a fence, then a star, then the shield
    assertTrue(Shop.priceOf(ItemType.Gem) <= Shop.priceOf(ItemType.Star))
    assertTrue(Shop.priceOf(ItemType.Fence) <= Shop.priceOf(ItemType.Star))
    assertTrue(Shop.priceOf(ItemType.Star) < Shop.priceOf(ItemType.Shield))
    assertEquals("the shield the dearest", Shop.Goods.map(Shop.priceOf).max, Shop.priceOf(ItemType.Shield))
  }

  @Test def whatAnItemSaysItDoesIsWhatItDoes(): Unit = {
    // A shop's card says it beside the item: five seconds of a gem's shots and of a shield's
    assertEquals(5000, Constants.GEM_DURATION_MS)
    assertEquals(5000, Constants.SHIELD_DURATION_MS)
    assertTrue(ItemType.Gem.description.contains("five seconds"))
    assertTrue(ItemType.Shield.description.contains("five seconds"))
    assertTrue(ItemType.Gem.description.contains("twice as fast"))
    assertEquals(2.0f, Constants.GEM_PROJECTILE_SPEED_MULTIPLIER, 0f)
    // A blood drop's five seconds, and a cross's half of everyone's health
    assertEquals(5000, Constants.LIFESTEAL_DURATION_MS)
    assertTrue(ItemType.BloodDrop.description.contains("five seconds"))
    assertEquals(0.5f, Constants.CROSS_HEAL_SHARE, 0f)
    assertTrue(ItemType.Cross.description.contains("half their health"))
  }

  @Test def everyTownsShopHasItsKeeperAndNoOtherBuildingHasOne(): Unit = {
    assertEquals("the building a keeper keeps", WorldRegistry.MmoBuildings.head, Shop.Building)
    val allShops = WorldRegistry.MmoInteriors.filter(z => WorldRegistry.mmoBuildingOf(z) == Shop.Building)
    assertEquals("a shop in every zone's town", WorldRegistry.MmoZones.size, allShops.size)
    // (a zone built in two halves has its keeper with its second: until then its shop stands empty, and nobody keeps
    // it; WorldRegistry.MmoZonesAwaitingSights)
    val awaiting = allShops.filter(z => WorldRegistry.MmoZonesAwaitingSights.contains(WorldRegistry.mmoTownOf(z)))
    for (z <- awaiting) assertNull(s"$z awaits its keeper", NpcDef.keeperOf(z))
    val shops = allShops.filterNot(awaiting.contains)
    assertEquals("a keeper for each, in the order the insides are", shops, NpcDef.keepers.filter(_.keepsShop).map(_.zone))
    for (z <- shops) {
      val k = NpcDef.keeperOf(z)
      assertNotNull(s"$z has a keeper", k)
      assertTrue(s"${k.name} keeps the shop", k.keepsShop)
      assertEquals(Shop.Building, k.keeps)
      assertEquals(s"${k.name} stands in it alone", Seq(k), NpcDef.in(z))
      assertTrue(s"${k.name} says a word as their card comes up", k.greeting != null && k.greeting.trim.nonEmpty)
      assertTrue(s"${k.name} gives no quest", QuestDef.givenBy(k).isEmpty)
      assertTrue(s"${k.name} wears a character's look", CharacterDef.isValid(k.look.id))
      assertNull(s"$z has no first giver", NpcDef.firstGiverOf(z))
    }
    // (A tavern has its barkeep, who keeps no shop: TavernTest; a bank has nobody yet)
    for (z <- WorldRegistry.MmoInteriors.filterNot(shops.contains)) {
      val k = NpcDef.keeperOf(z)
      if (k != null) assertFalse(s"${k.name} keeps no shop", k.keepsShop)
    }
    for (z <- WorldRegistry.MmoZones) {
      assertNull(s"nobody keeps $z, a zone", NpcDef.keeperOf(z))
      assertFalse(s"$z's first giver keeps nothing", NpcDef.firstGiverOf(z).keepsShop)
    }
    // The fourteen's after everyone of theirs with a quest, in a row (84 to 97, and their barkeeps 98 to 111: ids never
    // move); a zone added since has its people, its keepers among them, after every one of those, the next free ids
    val fourteen = WorldRegistry.MmoZones.take(14)
    val theirs = NpcDef.keepers.filter(k => fourteen.contains(WorldRegistry.mmoTownOf(k.zone)))
    val first = theirs.head.id
    assertEquals(NpcDef.all.filter(n => n.keeps == null && fourteen.contains(n.zone)).map(_.id).max + 1, first)
    assertEquals(84, first)
    assertEquals(theirs.indices.map(i => first + i), theirs.map(_.id))
    for (n <- NpcDef.all.filterNot(n => fourteen.contains(WorldRegistry.mmoTownOf(n.zone))))
      assertTrue(s"${n.name} after the fourteen's people", n.id > theirs.last.id)
    assertTrue("only quest givers have quests' words: a keeper a greeting, nobody else one",
      NpcDef.all.forall(n => (n.greeting != null) == (n.keeps != null)))
  }

  @Test def aBuyerStandsByTheNearestKeeperWithinATalk(): Unit = {
    val flint = NpcDef.keepers.head
    val other = NpcDef.keepers(1)
    val world = new WorldData("shop", 40, 40, Array.fill[Tile](40, 40)(Tile.Grass), Seq(new Position(1, 1)), "indoors",
      npcs = Seq(Npc(flint.key, 10, 10), Npc(other.key, 30, 10), Npc("aldric", 20, 20)))
    assertEquals(flint.key, Shop.keeperNear(world, 10, 13).npc)
    assertEquals("four cells off is a talk", flint.key, Shop.keeperNear(world, 10, 14).npc)
    assertNull("five is too far", Shop.keeperNear(world, 10, 15))
    assertEquals("...but for the server's slack", flint.key, Shop.keeperNear(world, 10, 15, Quest.TalkSlackCells).npc)
    assertEquals("the nearest of two", other.key, Shop.keeperNear(world, 27, 10, 10.0).npc)
    assertNull("someone with a quest sells nothing", Shop.keeperNear(world, 20, 20))
    assertNull(Shop.keeperNear(null, 10, 10))
  }
}
