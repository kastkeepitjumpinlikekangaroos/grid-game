package com.gridgame.common

import org.junit.Assert._
import org.junit.Test

/**
 * The MMO's zones as the registry names them (design/mmo.md, *Cut into zones*, *Buildings*): the nine
 * cut from the world, and after them the inside of each town's shop, tavern and bank, each a zone of
 * its own; what each is called before its map is loaded; and the number a CROSSING names each by,
 * which is its place in one list that only grows at its end.
 */
class WorldRegistryTest {
  @Test def everyTownHasAShopATavernAndABank(): Unit = {
    assertEquals(Seq("shop", "tavern", "bank"), WorldRegistry.MmoBuildings)
    assertEquals(WorldRegistry.MmoZones.size * 3, WorldRegistry.MmoInteriors.size)
    for (town <- WorldRegistry.MmoZones; b <- WorldRegistry.MmoBuildings) {
      val zone = WorldRegistry.mmoInterior(town, b)
      assertEquals(s"${town}_$b", zone)
      assertTrue(zone, WorldRegistry.MmoInteriors.contains(zone))
      assertTrue(zone, WorldRegistry.isMmoInterior(zone))
      assertEquals(zone, b, WorldRegistry.mmoBuildingOf(zone))
      assertEquals(zone, town, WorldRegistry.mmoTownOf(zone))
      assertEquals(s"realm/$zone.json", WorldRegistry.mmoZoneFile(zone))
      assertTrue(WorldRegistry.isMmoZoneFile(WorldRegistry.mmoZoneFile(zone)))
      assertEquals(zone, WorldRegistry.mmoZoneOf(WorldRegistry.mmoZoneFile(zone)))
    }
    // A zone of the nine is no building, and its own town
    for (zone <- WorldRegistry.MmoZones) {
      assertFalse(zone, WorldRegistry.isMmoInterior(zone))
      assertNull(zone, WorldRegistry.mmoBuildingOf(zone))
      assertEquals(zone, WorldRegistry.mmoTownOf(zone))
    }
    assertFalse(WorldRegistry.isMmoInterior(null))
    assertFalse(WorldRegistry.isMmoInterior("the_meadow"))
    assertNull(WorldRegistry.mmoZoneOf("the_meadow.json"))
  }

  @Test def everyBuildingHasANameOfItsOwn(): Unit = {
    val titles = WorldRegistry.MmoAllZones.map(WorldRegistry.mmoZoneTitle)
    assertEquals("no two zones called the same", titles.size, titles.distinct.size)
    for (zone <- WorldRegistry.MmoInteriors) {
      val title = WorldRegistry.mmoZoneTitle(zone)
      assertNotEquals(s"$zone has a name, not its key", zone, title)
      assertTrue(s"$zone: '$title' reads as a name", title.headOption.exists(_.isUpper) && title.length <= 28)
    }
    // The nine as they always were
    assertEquals("The Citadel", WorldRegistry.mmoZoneTitle("citadel"))
    assertEquals("The Acropolis", WorldRegistry.mmoZoneTitle("acropolis"))
    assertEquals("nowhere", WorldRegistry.mmoZoneTitle("nowhere"))
  }

  @Test def aCrossingNamesEveryZoneByANumberThatFitsItsByte(): Unit = {
    // The nine keep the numbers they had before there were buildings
    assertEquals(WorldRegistry.MmoZones, WorldRegistry.MmoAllZones.take(WorldRegistry.MmoZones.size))
    assertEquals(4, WorldRegistry.mmoZoneIndex("citadel"))
    for ((zone, i) <- WorldRegistry.MmoAllZones.zipWithIndex) {
      assertEquals(zone, i, WorldRegistry.mmoZoneIndex(zone))
      assertEquals(zone, WorldRegistry.mmoZoneAt(i))
      // CROSSING carries it in a byte, read back as one
      assertEquals(zone, WorldRegistry.mmoZoneAt(i.toByte.toInt))
    }
    assertEquals(-1, WorldRegistry.mmoZoneIndex("nowhere"))
    // A number of no zone's is the hub's
    assertEquals(WorldRegistry.MmoHubZone, WorldRegistry.mmoZoneAt(-1))
    assertEquals(WorldRegistry.MmoHubZone, WorldRegistry.mmoZoneAt(WorldRegistry.MmoAllZones.size))
  }
}
