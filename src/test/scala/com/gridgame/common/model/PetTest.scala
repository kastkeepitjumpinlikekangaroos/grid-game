package com.gridgame.common.model

import com.gridgame.common.WorldRegistry
import org.junit.Assert._
import org.junit.Test

/**
 * The MMO's pets as both ends keep them (design/mmo.md, *Pets*; common/model `Pet`): fourteen, one for each town,
 * each sold by that town's shop and no other; three at once; a price set against what gold comes in and what else it
 * buys; and three places as the wire packs them.
 */
class PetTest {
  @Test def eachTownsShopSellsAPetOfItsOwn(): Unit = {
    // (but a zone built in two halves, whose shop's pet comes with its second: WorldRegistry.MmoZonesAwaitingSights)
    val whole = WorldRegistry.MmoZones.filterNot(WorldRegistry.MmoZonesAwaitingSights)
    assertEquals("one a zone of the world", whole.size, Pet.all.size)
    assertEquals("every zone's town has one", whole.toSet, Pet.all.map(_.town).toSet)
    for (z <- WorldRegistry.MmoZonesAwaitingSights) assertNull(s"$z awaits its pet", Pet.soldIn(z))
    assertEquals("ids from one, in order", (1 to Pet.all.size).toSeq, Pet.all.map(_.id.toInt))
    assertEquals("keys of their own (the art's rows)", Pet.all.size, Pet.all.map(_.key).distinct.size)
    assertEquals("names of their own", Pet.all.size, Pet.all.map(_.name).distinct.size)
    for (p <- Pet.all) {
      assertSame(p, Pet.get(p.id))
      assertTrue(Pet.isPet(p.id))
      assertSame(s"${p.name}: its town's", p, Pet.soldIn(p.town))
      assertSame(s"${p.name}: and its town's shop's", p, Pet.soldIn(WorldRegistry.mmoInterior(p.town, Shop.Building)))
      assertTrue(s"${p.name}: a gait there is", p.gait >= Pet.Trot && p.gait <= Pet.Flutter)
      assertTrue(s"${p.name}: says what it is", p.desc.nonEmpty && p.desc.length < 80)
    }
    // Who keeps each town's shop sells its pet, and nobody else sells one
    val keepers = NpcDef.keepers.filter(_.keepsShop)
    assertEquals(Pet.all.size, keepers.size)
    for (k <- keepers) assertSame(k.name, Pet.soldIn(WorldRegistry.mmoTownOf(k.zone)), Pet.soldBy(k))
    assertEquals("each a pet of their own", Pet.all.toSet, keepers.map(Pet.soldBy).toSet)
    for (n <- NpcDef.all.filterNot(_.keepsShop)) assertNull(n.name, Pet.soldBy(n))
    assertNull(Pet.soldBy(null))
    assertNull(Pet.soldIn(null))
    // ...and no id is a pet's but theirs
    for (id <- Seq(0, -1, Pet.all.size + 1, 127, -128)) assertNull(s"$id", Pet.get(id.toByte))
  }

  @Test def threeFollowAnyoneAtOnce(): Unit = {
    // The owner's number (2026-12-09: "They can have up to 3 pets at a time")
    assertEquals(3, Pet.MostAtOnce)
    assertTrue((0 until Pet.MostAtOnce).forall(Pet.isPlace))
    assertFalse(Pet.isPlace(-1) || Pet.isPlace(Pet.MostAtOnce))
    assertEquals(0, Pet.count(Pet.none))
    assertEquals(0, Pet.freePlace(Pet.none))
    assertEquals(1, Pet.freePlace(Array[Byte](3, 0, 0)))
    assertEquals("the first empty place, wherever it is", 0, Pet.freePlace(Array[Byte](0, 4, 5)))
    assertEquals(-1, Pet.freePlace(Array[Byte](3, 3, 3)))
    assertEquals(2, Pet.count(Array[Byte](3, 0, 9)))
  }

  @Test def aPetCostsAQuestsPayOrTwoAndLessThanAHire(): Unit = {
    // My number: at least what any quest pays and no more than two of the most a quest pays, dearer than anything a
    // shop sells and less than an hour of a hireling, so the first is had after an errand or two
    val pays = QuestDef.all.map(_.reward).filter(_ > 0)
    assertTrue(s"${Pet.Price} against the least quest's ${pays.min}", Pet.Price >= pays.min)
    assertTrue(s"${Pet.Price} against the most a quest pays, ${pays.max}", Pet.Price <= pays.max * 2)
    assertTrue("dearer than any item", Shop.Goods.forall(t => Shop.priceOf(t) < Pet.Price))
    assertTrue("less than a hireling's hour", Pet.Price < Hireling.Price)
  }

  @Test def threePlacesGoInThreeBytesAndComeBackMadeGood(): Unit = {
    for (a <- 0 to Pet.all.size; b <- 0 to Pet.all.size by 3; c <- Seq(0, 1, Pet.all.size)) {
      val places = Array[Byte](a.toByte, b.toByte, c.toByte)
      val packed = Pet.pack(places)
      assertTrue("three bytes", packed >= 0 && packed < (1 << 24))
      assertArrayEquals(places, Pet.unpack(packed))
      for (i <- 0 until Pet.MostAtOnce) assertEquals(places(i), Pet.placeIn(packed, i))
    }
    assertEquals(0, Pet.placeIn(Pet.pack(Array[Byte](1, 2, 3)), -1))
    assertEquals(0, Pet.pack(null))
    // An id that is no pet's, from a client or a link that made it up, is an empty place
    assertArrayEquals(Array[Byte](0, 2, 0), Pet.unpack(Pet.pack(Array[Byte](99, 2, -3))))
    assertArrayEquals(Array[Byte](0, 2, 0), Pet.cleaned(Seq[Byte](99, 2, -3, 5)))
    assertArrayEquals("no more than three", Array[Byte](1, 2, 3), Pet.cleaned(Seq[Byte](1, 2, 3, 4, 5)))
    assertArrayEquals(Pet.none, Pet.cleaned(null))
  }
}
