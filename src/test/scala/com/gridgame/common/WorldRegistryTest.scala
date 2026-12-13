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

  @Test def everyZoneHasTwoAdventuresBeneathItsWonders(): Unit = {
    // (design/mmo.md, *Adventures*: a zone each, beneath a wonder, named for its zone and its wonder's key; a zone built
    // in two halves has its two with its second: aZoneAwaitingItsSightsIsAZoneOfTheWorldWithNoAdventuresYet)
    assertEquals(WorldRegistry.MmoZones.count(z => !WorldRegistry.MmoZonesAwaitingSights.contains(z)) * 2,
      WorldRegistry.MmoAdventures.size)
    for (a <- WorldRegistry.MmoAdventures) {
      val zone = WorldRegistry.mmoAdventureZoneOf(a)
      val wonder = WorldRegistry.mmoAdventureWonderOf(a)
      assertTrue(a, WorldRegistry.isMmoAdventure(a))
      assertTrue(a, WorldRegistry.isMmoBeyondADoor(a))
      assertFalse(a, WorldRegistry.isMmoInterior(a))
      assertNull(a, WorldRegistry.mmoBuildingOf(a))
      assertFalse(a, WorldRegistry.MmoZones.contains(a))
      assertEquals(a, WorldRegistry.mmoAdventure(zone, wonder))
      assertEquals(a, zone, WorldRegistry.mmoTownOf(a))
      assertNull(a, WorldRegistry.mmoZoneCell(a))
      assertEquals(a, WorldRegistry.mmoZoneOf(WorldRegistry.mmoZoneFile(a)))
      assertTrue(a, WorldRegistry.mmoZoneTitle(a).startsWith("Beneath "))
      // WORLD_INFO carries 55 bytes of its map's name
      assertTrue(a, WorldRegistry.mmoZoneFile(a).getBytes("UTF-8").length <= 55)
    }
    assertEquals("Beneath the Wyrm's Rest", WorldRegistry.mmoZoneTitle("necropolis_wyrms_rest"))
    assertEquals("Beneath Old Jack", WorldRegistry.mmoZoneTitle("hollow_old_jack"))
    for (zone <- WorldRegistry.MmoZones ++ WorldRegistry.MmoInteriors) {
      assertFalse(zone, WorldRegistry.isMmoAdventure(zone))
      assertNull(zone, WorldRegistry.mmoAdventureZoneOf(zone))
    }
    assertTrue(WorldRegistry.isMmoBeyondADoor("citadel_tavern"))
    assertFalse(WorldRegistry.isMmoBeyondADoor("citadel"))
    assertFalse(WorldRegistry.isMmoAdventure(null))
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
    assertEquals((3, 1), WorldRegistry.mmoZoneCell("metropolis"))
    assertEquals("metropolis", WorldRegistry.mmoNeighbour("shogunate", "south"))
    assertEquals("shogunate", WorldRegistry.mmoNeighbour("metropolis", "north"))
    assertEquals("metropolis", WorldRegistry.mmoNeighbour("colony", "east"))
    assertEquals("colony", WorldRegistry.mmoNeighbour("metropolis", "west"))
    // the Arcanum in the grid's empty cell (2026-12-12): the Metropolis's south and the Acropolis's east are borders now
    assertEquals((3, 2), WorldRegistry.mmoZoneCell("arcanum"))
    assertEquals("arcanum", WorldRegistry.mmoNeighbour("metropolis", "south"))
    assertEquals("metropolis", WorldRegistry.mmoNeighbour("arcanum", "north"))
    assertEquals("arcanum", WorldRegistry.mmoNeighbour("acropolis", "east"))
    assertEquals("acropolis", WorldRegistry.mmoNeighbour("arcanum", "west"))
    assertNull(WorldRegistry.mmoNeighbour("arcanum", "south"))
    // the Carnival in the sixth column's middle (2026-12-12): the Metropolis's east is a border now; north and south of it
    // the Ironpeaks and the Reef, once built, and nothing east of it ever (the world's edge)
    assertEquals((4, 1), WorldRegistry.mmoZoneCell("carnival"))
    assertEquals("carnival", WorldRegistry.mmoNeighbour("metropolis", "east"))
    assertEquals("metropolis", WorldRegistry.mmoNeighbour("carnival", "west"))
    assertNull(WorldRegistry.mmoNeighbour("carnival", "east"))
    // the Ironpeaks in the sixth column's top (2026-12-13): the Shogunate's east and the Carnival's north are borders now,
    // and nothing north or east of it ever (the world's edge)
    assertEquals((4, 0), WorldRegistry.mmoZoneCell("ironpeaks"))
    assertEquals("ironpeaks", WorldRegistry.mmoNeighbour("shogunate", "east"))
    assertEquals("shogunate", WorldRegistry.mmoNeighbour("ironpeaks", "west"))
    assertEquals("ironpeaks", WorldRegistry.mmoNeighbour("carnival", "north"))
    assertEquals("carnival", WorldRegistry.mmoNeighbour("ironpeaks", "south"))
    assertNull(WorldRegistry.mmoNeighbour("ironpeaks", "north"))
    assertNull(WorldRegistry.mmoNeighbour("ironpeaks", "east"))
    // the Reef in the sixth column's foot (2026-12-13), the last of the grid's cells: the Carnival's south and the Arcanum's
    // east are borders now, and nothing south or east of it ever (the world's edge)
    assertEquals((4, 2), WorldRegistry.mmoZoneCell("reef"))
    assertEquals("reef", WorldRegistry.mmoNeighbour("carnival", "south"))
    assertEquals("carnival", WorldRegistry.mmoNeighbour("reef", "north"))
    assertEquals("reef", WorldRegistry.mmoNeighbour("arcanum", "east"))
    assertEquals("arcanum", WorldRegistry.mmoNeighbour("reef", "west"))
    assertNull(WorldRegistry.mmoNeighbour("reef", "south"))
    assertNull(WorldRegistry.mmoNeighbour("reef", "east"))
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

  @Test def aZoneAwaitingItsSightsIsAZoneOfTheWorldWithNoAdventuresYet(): Unit = {
    // A zone built in two halves (plans/mmo-bigger-world-8-zones.md) waits here between them: a zone of the world with its
    // insides, and nothing beneath wonders it hasn't got yet; the second half takes it out with its adventures
    for (zone <- WorldRegistry.MmoZonesAwaitingSights) {
      assertTrue(s"$zone is a zone of the world", WorldRegistry.MmoZones.contains(zone))
      for (b <- WorldRegistry.MmoBuildings) assertTrue(s"$zone has its $b", WorldRegistry.MmoInteriors.contains(s"${zone}_$b"))
      assertEquals(s"$zone has no adventures yet", Nil, WorldRegistry.MmoAdventures.filter(a => WorldRegistry.mmoAdventureZoneOf(a) == zone))
    }
    // ...and every other zone has its two
    for (zone <- WorldRegistry.MmoZones.filterNot(WorldRegistry.MmoZonesAwaitingSights))
      assertEquals(zone, 2, WorldRegistry.MmoAdventures.count(a => WorldRegistry.mmoAdventureZoneOf(a) == zone))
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
    // The adventures of the fourteen after all of them, two a zone in the zones' order (56 to 83), never to move
    assertEquals(56, WorldRegistry.mmoZoneIndex("tundra_frozen_leviathan"))
    assertEquals(62, WorldRegistry.mmoZoneIndex("necropolis_wyrms_rest"))
    assertEquals(83, WorldRegistry.mmoZoneIndex("metropolis_sun_engine"))
    val fourteen = nine ++ Seq("hollow", "tangle", "aerie", "shogunate", "metropolis")
    assertEquals(fourteen, WorldRegistry.MmoZones.take(14))
    val theirs = WorldRegistry.MmoAdventures.filter(a => fourteen.contains(WorldRegistry.mmoAdventureZoneOf(a)))
    assertEquals(28, theirs.size)
    for ((a, i) <- theirs.zipWithIndex) assertEquals(a, 56 + i, WorldRegistry.mmoZoneIndex(a))
    assertEquals(WorldRegistry.MmoZones.flatMap(z => WorldRegistry.MmoAdventures.filter(a => WorldRegistry.mmoAdventureZoneOf(a) == z)),
      WorldRegistry.MmoAdventures)
    // ...each zone added since right before its town's three insides
    for (zone <- WorldRegistry.MmoZones.drop(nine.size)) {
      val i = WorldRegistry.mmoZoneIndex(zone)
      assertTrue(s"$zone after the nine's insides", i >= 36)
      assertEquals(s"$zone, then its insides", WorldRegistry.MmoBuildings.map(b => s"${zone}_$b"), WorldRegistry.MmoAllZones.slice(i + 1, i + 4))
    }
    // The first zone added after the fourteen's adventures, the Arcanum, its insides and its two adventures: the numbers
    // they were given, never to move (plans/mmo-bigger-world-8-zones.md)
    for ((zone, i) <- Seq("arcanum", "arcanum_shop", "arcanum_tavern", "arcanum_bank", "arcanum_unfinished_spell",
                          "arcanum_the_stacks").zipWithIndex)
      assertEquals(zone, 84 + i, WorldRegistry.mmoZoneIndex(zone))
    assertEquals("Beneath the Unfinished Spell", WorldRegistry.mmoZoneTitle("arcanum_unfinished_spell"))
    assertEquals("Beneath the Stacks", WorldRegistry.mmoZoneTitle("arcanum_the_stacks"))
    // ...and the second, the Carnival, its insides and its two adventures
    for ((zone, i) <- Seq("carnival", "carnival_shop", "carnival_tavern", "carnival_bank", "carnival_grand_wheel",
                          "carnival_laughing_gate").zipWithIndex)
      assertEquals(zone, 90 + i, WorldRegistry.mmoZoneIndex(zone))
    assertEquals("The Carnival", WorldRegistry.mmoZoneTitle("carnival"))
    assertEquals("The Box Office", WorldRegistry.mmoZoneTitle("carnival_bank"))
    assertEquals("Beneath the Grand Wheel", WorldRegistry.mmoZoneTitle("carnival_grand_wheel"))
    assertEquals("Beneath the Laughing Gate", WorldRegistry.mmoZoneTitle("carnival_laughing_gate"))
    // ...and the third, the Ironpeaks, its insides and its two adventures
    for ((zone, i) <- Seq("ironpeaks", "ironpeaks_shop", "ironpeaks_tavern", "ironpeaks_bank", "ironpeaks_sleeping_giant",
                          "ironpeaks_great_lift").zipWithIndex)
      assertEquals(zone, 96 + i, WorldRegistry.mmoZoneIndex(zone))
    assertEquals("The Ironpeaks", WorldRegistry.mmoZoneTitle("ironpeaks"))
    assertEquals("The Strongroom", WorldRegistry.mmoZoneTitle("ironpeaks_bank"))
    assertEquals("Beneath the Sleeping Giant", WorldRegistry.mmoZoneTitle("ironpeaks_sleeping_giant"))
    assertEquals("Beneath the Great Lift", WorldRegistry.mmoZoneTitle("ironpeaks_great_lift"))
    // ...and the fourth and last, the Reef, its insides and its two adventures
    for ((zone, i) <- Seq("reef", "reef_shop", "reef_tavern", "reef_bank", "reef_maelstrom", "reef_the_pearl").zipWithIndex)
      assertEquals(zone, 102 + i, WorldRegistry.mmoZoneIndex(zone))
    assertEquals("The Reef", WorldRegistry.mmoZoneTitle("reef"))
    assertEquals("The Beachcomber's", WorldRegistry.mmoZoneTitle("reef_shop"))
    assertEquals("The Diving Bell", WorldRegistry.mmoZoneTitle("reef_tavern"))
    assertEquals("The Counting House", WorldRegistry.mmoZoneTitle("reef_bank"))
    assertEquals("Beneath the Maelstrom", WorldRegistry.mmoZoneTitle("reef_maelstrom"))
    assertEquals("Beneath the Pearl", WorldRegistry.mmoZoneTitle("reef_the_pearl"))
    // ...and each zone added after the fourteen's adventures past every one of them (84 on), its insides and then its
    // own adventures after it: nothing that was there moves for it (a zone written in among the first fourteen's rows
    // would have moved all twenty-eight adventures)
    for (zone <- WorldRegistry.MmoZones.drop(fourteen.size)) {
      val i = WorldRegistry.mmoZoneIndex(zone)
      assertTrue(s"$zone after the fourteen's adventures", i >= 84)
      val own = WorldRegistry.MmoAdventures.filter(a => WorldRegistry.mmoAdventureZoneOf(a) == zone)
      assertEquals(s"$zone, then its insides, then its adventures", WorldRegistry.MmoBuildings.map(b => s"${zone}_$b") ++ own,
        WorldRegistry.MmoAllZones.slice(i + 1, i + 4 + own.size))
    }
    // The zones and the insides are read off the one list, in its order
    assertEquals(WorldRegistry.MmoAllZones.filter(WorldRegistry.MmoZones.contains), WorldRegistry.MmoZones)
    assertEquals(WorldRegistry.MmoAllZones.filter(WorldRegistry.MmoInteriors.contains), WorldRegistry.MmoInteriors)
    assertEquals(WorldRegistry.MmoAllZones.filter(WorldRegistry.MmoAdventures.contains), WorldRegistry.MmoAdventures)
    assertEquals(WorldRegistry.MmoAllZones.toSet,
      (WorldRegistry.MmoZones ++ WorldRegistry.MmoInteriors ++ WorldRegistry.MmoAdventures).toSet)
    assertEquals("no zone twice", WorldRegistry.MmoAllZones.size, WorldRegistry.MmoAllZones.distinct.size)
    // CROSSING carries it in a byte read unsigned, and a PARTY's MEMBER too, whose 255 is "on their way"
    assertTrue(s"${WorldRegistry.MmoAllZones.size} places, each in a byte but 255", WorldRegistry.MmoAllZones.size <= 255)
    for ((zone, i) <- WorldRegistry.MmoAllZones.zipWithIndex) {
      assertEquals(zone, i, WorldRegistry.mmoZoneIndex(zone))
      assertEquals(zone, WorldRegistry.mmoZoneAt(i))
      // ...in a byte, read unsigned (GameEventPacket.getZoneIndex: PacketRoundTripTest has it at a place past 127)
      assertEquals(zone, WorldRegistry.mmoZoneAt(i.toByte & 0xFF))
    }
    assertEquals(-1, WorldRegistry.mmoZoneIndex("nowhere"))
    // A number of no zone's is the hub's
    assertEquals(WorldRegistry.MmoHubZone, WorldRegistry.mmoZoneAt(-1))
    assertEquals(WorldRegistry.MmoHubZone, WorldRegistry.mmoZoneAt(WorldRegistry.MmoAllZones.size))
  }
}
