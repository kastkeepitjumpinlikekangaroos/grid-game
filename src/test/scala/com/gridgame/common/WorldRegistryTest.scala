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

  @Test def everyZoneHasACellOfTheGridAndItsNeighboursAreTheZonesBesideIt(): Unit = {
    val Facing = Map("north" -> "south", "east" -> "west", "south" -> "north", "west" -> "east")
    val cells = WorldRegistry.MmoZones.map(z => z -> WorldRegistry.mmoZoneCell(z))
    assertTrue("a cell each", cells.forall(_._2 != null))
    assertEquals("no two in one", cells.size, cells.map(_._2).distinct.size)
    // The hub where it always was, and the nine on the three by three they always were
    assertEquals((1, 1), WorldRegistry.mmoZoneCell(WorldRegistry.MmoHubZone))
    assertEquals((0 to 2).flatMap(r => (0 to 2).map(c => (c, r))),
      WorldRegistry.MmoZones.take(9).map(WorldRegistry.mmoZoneCell))
    // ...and the Hollow west of the Necropolis; the Tangle south of it and west of the Cinderlands, the sea west
    // and south of it; the Aerie north of the Hollow and west of the Tundra, the world's corner, the sea west and
    // north of it; the Shogunate east of the Archipelago, the world's other corner, the sea north and east of it; and the
    // Metropolis south of the Shogunate and east of the Colony, the sea east of it and south (the open cell)
    assertEquals((-1, 1), WorldRegistry.mmoZoneCell("hollow"))
    assertEquals("necropolis", WorldRegistry.mmoNeighbour("hollow", "east"))
    assertEquals("hollow", WorldRegistry.mmoNeighbour("necropolis", "west"))
    assertEquals((-1, 2), WorldRegistry.mmoZoneCell("tangle"))
    assertEquals("tangle", WorldRegistry.mmoNeighbour("hollow", "south"))
    assertEquals("hollow", WorldRegistry.mmoNeighbour("tangle", "north"))
    assertEquals("cinderlands", WorldRegistry.mmoNeighbour("tangle", "east"))
    assertEquals("tangle", WorldRegistry.mmoNeighbour("cinderlands", "west"))
    assertNull(WorldRegistry.mmoNeighbour("tangle", "west"))
    assertNull(WorldRegistry.mmoNeighbour("tangle", "south"))
    assertEquals((-1, 0), WorldRegistry.mmoZoneCell("aerie"))
    assertEquals("aerie", WorldRegistry.mmoNeighbour("hollow", "north"))
    assertEquals("hollow", WorldRegistry.mmoNeighbour("aerie", "south"))
    assertEquals("tundra", WorldRegistry.mmoNeighbour("aerie", "east"))
    assertEquals("aerie", WorldRegistry.mmoNeighbour("tundra", "west"))
    assertNull(WorldRegistry.mmoNeighbour("aerie", "west"))
    assertNull(WorldRegistry.mmoNeighbour("aerie", "north"))
    assertEquals((3, 0), WorldRegistry.mmoZoneCell("shogunate"))
    assertEquals("shogunate", WorldRegistry.mmoNeighbour("archipelago", "east"))
    assertEquals("archipelago", WorldRegistry.mmoNeighbour("shogunate", "west"))
    assertNull(WorldRegistry.mmoNeighbour("shogunate", "north"))
    assertNull(WorldRegistry.mmoNeighbour("shogunate", "east"))
    assertEquals((3, 1), WorldRegistry.mmoZoneCell("metropolis"))
    assertEquals("metropolis", WorldRegistry.mmoNeighbour("shogunate", "south"))
    assertEquals("shogunate", WorldRegistry.mmoNeighbour("metropolis", "north"))
    assertEquals("metropolis", WorldRegistry.mmoNeighbour("colony", "east"))
    assertEquals("colony", WorldRegistry.mmoNeighbour("metropolis", "west"))
    assertNull(WorldRegistry.mmoNeighbour("metropolis", "east"))
    assertNull(WorldRegistry.mmoNeighbour("metropolis", "south"))
    assertNull(WorldRegistry.mmoNeighbour("acropolis", "east"))
    for ((zone, (c, r)) <- cells; (side, (dc, dr)) <- Seq("north" -> (0, -1), "east" -> (1, 0), "south" -> (0, 1), "west" -> (-1, 0))) {
      val there = WorldRegistry.mmoNeighbour(zone, side)
      assertEquals(s"$zone's $side", cells.find(_._2 == ((c + dc, r + dr))).map(_._1).orNull, there)
      if (there != null) assertEquals(s"$zone's $side and back", zone, WorldRegistry.mmoNeighbour(there, Facing(side)))
    }
    // An inside, no zone, or no side: none
    assertNull(WorldRegistry.mmoZoneCell("citadel_tavern"))
    assertNull(WorldRegistry.mmoNeighbour("citadel_tavern", "north"))
    assertNull(WorldRegistry.mmoNeighbour("citadel", "up"))
    assertNull(WorldRegistry.mmoNeighbour(null, "north"))
  }

  @Test def aCrossingNamesEveryZoneByANumberThatFitsItsByte(): Unit = {
    // Nothing moves as the world grows: the nine keep the numbers they had before there were
    // buildings, their insides the numbers they had then, and whatever is added comes after them
    val nine = Seq("tundra", "wildwood", "archipelago", "necropolis", "citadel", "colony", "cinderlands", "dunes", "acropolis")
    for ((zone, i) <- nine.zipWithIndex) assertEquals(zone, i, WorldRegistry.mmoZoneIndex(zone))
    for ((town, t) <- nine.zipWithIndex; (b, k) <- WorldRegistry.MmoBuildings.zipWithIndex)
      assertEquals(s"${town}_$b", 9 + 3 * t + k, WorldRegistry.mmoZoneIndex(s"${town}_$b"))
    assertEquals(4, WorldRegistry.mmoZoneIndex("citadel"))
    assertEquals("the Citadel's tavern", 22, WorldRegistry.mmoZoneIndex("citadel_tavern"))
    // The first zone added since, and its insides: the numbers they were given, never to move
    for ((zone, i) <- Seq("hollow", "hollow_shop", "hollow_tavern", "hollow_bank").zipWithIndex)
      assertEquals(zone, 36 + i, WorldRegistry.mmoZoneIndex(zone))
    for ((zone, i) <- Seq("tangle", "tangle_shop", "tangle_tavern", "tangle_bank").zipWithIndex)
      assertEquals(zone, 40 + i, WorldRegistry.mmoZoneIndex(zone))
    for ((zone, i) <- Seq("aerie", "aerie_shop", "aerie_tavern", "aerie_bank").zipWithIndex)
      assertEquals(zone, 44 + i, WorldRegistry.mmoZoneIndex(zone))
    for ((zone, i) <- Seq("shogunate", "shogunate_shop", "shogunate_tavern", "shogunate_bank").zipWithIndex)
      assertEquals(zone, 48 + i, WorldRegistry.mmoZoneIndex(zone))
    for ((zone, i) <- Seq("metropolis", "metropolis_shop", "metropolis_tavern", "metropolis_bank").zipWithIndex)
      assertEquals(zone, 52 + i, WorldRegistry.mmoZoneIndex(zone))
    // ...each zone added since right before its town's three insides
    for (zone <- WorldRegistry.MmoZones.drop(nine.size)) {
      val i = WorldRegistry.mmoZoneIndex(zone)
      assertTrue(s"$zone after the nine's insides", i >= 36)
      assertEquals(s"$zone, then its insides", WorldRegistry.MmoBuildings.map(b => s"${zone}_$b"), WorldRegistry.MmoAllZones.slice(i + 1, i + 4))
    }
    // The zones and the insides are read off the one list, in its order
    assertEquals(WorldRegistry.MmoAllZones.filter(WorldRegistry.MmoZones.contains), WorldRegistry.MmoZones)
    assertEquals(WorldRegistry.MmoAllZones.filter(WorldRegistry.MmoInteriors.contains), WorldRegistry.MmoInteriors)
    assertEquals(WorldRegistry.MmoAllZones.toSet, (WorldRegistry.MmoZones ++ WorldRegistry.MmoInteriors).toSet)
    assertEquals("no zone twice", WorldRegistry.MmoAllZones.size, WorldRegistry.MmoAllZones.distinct.size)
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
