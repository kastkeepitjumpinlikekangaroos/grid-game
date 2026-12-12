package com.gridgame.common.model

import com.gridgame.common.WorldRegistry
import org.junit.Assert._
import org.junit.Test

import java.util.UUID

/**
 * The MMO's escorts as both ends keep them (design/mmo.md, *Escorts*; common/model `Escort`): a traveller
 * walking with someone told from a player, a lobby's bot, a mob and a town's people by their id alone,
 * which also says which traveller they are; three times as tough as their look, on both ends; and the
 * way home, a gate at a time across the world's grid.
 */
class EscortTest {
  private val Nessa = NpcDef.named("nessa")

  @Test def aTravellerIsToldByTheirIdAloneAndTheIdSaysWhoTheyAre(): Unit = {
    for (who <- NpcDef.all; n <- Seq(0L, 1L, 7L, 123456L)) {
      val id = Escort.id(n, who)
      assertTrue(s"${who.name}'s id ($n) is a traveller's", Escort.is(id))
      assertSame(s"...and says it is ${who.name}", who, Escort.whoIs(id))
      // A mob in all that leaves a mob off a tally or out of a count, and so a lobby's bot; no town's
      assertTrue("a mob's, to whatever leaves mobs out", Mob.is(id))
      assertTrue("a bot's: it picks nothing up and is saved in no results", TeamAssignment.isBot(id))
      assertFalse("no town's person's", Townsfolk.is(id))
    }
    assertNotEquals("two of one traveller are two ids", Escort.id(1, Nessa), Escort.id(2, Nessa))
    assertNotEquals("two travellers with one number are two ids", Escort.id(1, Nessa), Escort.id(1, NpcDef.named("brand")))
    // Which traveller is a byte of the id, read unsigned: an NpcDef's id goes to 255 (NpcDef.MostIds), and a zone
    // added since 2026-12-12 has people past 127 (eight a zone, 112 before them), who read signed were nobody
    for (npc <- Seq(0, 45, 111, 127, 128, 130, 200, 255); n <- Seq(0L, 99L)) {
      val someone = NpcDef(npc, s"someone$npc", "Someone", "Traveller", "citadel", CharacterId.Jester)
      assertEquals(s"traveller $npc", npc, Escort.npcIdOf(Escort.id(n, someone)))
    }
    assertEquals(256, NpcDef.MostIds)
    assertTrue("every NPC's id in its byte", NpcDef.all.forall(n => n.id >= 0 && n.id < NpcDef.MostIds))
    assertNull(NpcDef.get(NpcDef.MostIds))
    assertNull(NpcDef.get(-1))
    assertEquals(-1, Escort.npcIdOf(Mob.id(0)))
    // The number comes round: a world with more of them than fit still makes ids that are a traveller's
    val far = Escort.id(Long.MaxValue, Nessa)
    assertTrue(Escort.is(far))
    assertSame(Nessa, Escort.whoIs(far))
    // Nobody else is one
    for (other <- Seq(Mob.id(0), Mob.id(5000), Townsfolk.id(0), Townsfolk.id(30), new UUID(0L, 3L), UUID.randomUUID(),
      new UUID(0L, 0L))) {
      assertFalse(s"$other is no traveller", Escort.is(other))
      assertNull(Escort.whoIs(other))
    }
    assertFalse(Escort.is(null))
    assertNull(Escort.whoIs(null))
  }

  @Test def aTravellerIsThreeTimesAsToughAsTheirLookOnBothEnds(): Unit = {
    val look = CharacterDef.get(Nessa.look)
    assertEquals(look.maxHealth * Escort.HealthTimes, Escort.healthOf(look))
    // Both ends give a player their health by their id and character
    val p = new Player(Escort.id(3, Nessa), Nessa.name, new Position(5, 5), 0, 1, 1)
    p.setCharacterId(Nessa.look.id)
    assertEquals(Escort.healthOf(look), p.getMaxHealth)
    // ...and anyone else wearing the look, their look's own
    val someone = new Player(UUID.randomUUID(), "someone", new Position(5, 5), 0, 1, 1)
    someone.setCharacterId(Nessa.look.id)
    assertEquals(look.maxHealth, someone.getMaxHealth)
  }

  @Test def theWayHomeIsAGateAtATimeAcrossTheWorldsGrid(): Unit = {
    // The nine zones in rows from the north-west: the Tundra's east gate to the Wildwood, its south to
    // the Necropolis
    assertEquals("east", Escort.nextGate("tundra", "wildwood"))
    assertEquals("south", Escort.nextGate("tundra", "necropolis"))
    assertEquals("west", Escort.nextGate("citadel", "necropolis"))
    assertEquals("north", Escort.nextGate("acropolis", "colony"))
    assertEquals("across the world east or west first", "east", Escort.nextGate("tundra", "acropolis"))
    assertEquals(4, Escort.gatesBetween("tundra", "acropolis"))
    assertEquals(1, Escort.gatesBetween("citadel", "dunes"))
    assertEquals(0, Escort.gatesBetween("dunes", "dunes"))
    assertNull("home", Escort.nextGate("dunes", "dunes"))
    // A building's inside, or no zone at all, has no gate on the way
    assertNull(Escort.nextGate("citadel_tavern", "dunes"))
    assertNull(Escort.nextGate(null, "dunes"))
    assertEquals(-1, Escort.gatesBetween("citadel_tavern", "dunes"))
    // From anywhere to anywhere: each step to the zone past that side (WorldRegistry.mmoNeighbour),
    // nearer by one, home in as many as it says
    val zones = WorldRegistry.MmoZones
    for (from <- zones; to <- zones) {
      var at = from
      var steps = 0
      while (at != to) {
        val side = Escort.nextGate(at, to)
        val next = WorldRegistry.mmoNeighbour(at, side)
        assertNotNull(s"$at's $side gate, on the way to $to, leads to a zone", next)
        assertEquals(s"$at -> $next is a step nearer $to", Escort.gatesBetween(at, to) - 1, Escort.gatesBetween(next, to))
        at = next
        steps += 1
      }
      assertEquals(s"$from to $to", Escort.gatesBetween(from, to), steps)
    }
    // The nine are a whole grid: the fewest gates are as many as the cells between them
    for (from <- zones; to <- zones) {
      val ((c1, r1), (c2, r2)) = (WorldRegistry.mmoZoneCell(from), WorldRegistry.mmoZoneCell(to))
      assertEquals(s"$from to $to", Math.abs(c1 - c2) + Math.abs(r1 - r2), Escort.gatesBetween(from, to))
    }
  }

  @Test def theWayHomeGoesRoundAnEmptyCellAndNeverIntoIt(): Unit = {
    // A grid of the world's kind with its middle empty (the sea), as a cell is east of the Acropolis:
    //   a b c
    //   d . e
    //   f g h
    val cells = Map("a" -> (0, 0), "b" -> (1, 0), "c" -> (2, 0), "d" -> (0, 1), "e" -> (2, 1), "f" -> (0, 2), "g" -> (1, 2), "h" -> (2, 2))
    val byCell = cells.map(_.swap)
    val steps = Map("north" -> (0, -1), "east" -> (1, 0), "south" -> (0, 1), "west" -> (-1, 0))
    def neighbour(zone: String, side: String): String = {
      val (c, r) = cells(zone)
      val (dc, dr) = steps(side)
      byCell.getOrElse((c + dc, r + dr), null)
    }
    val ways = new Escort.Ways(cells.keys.toSeq.sorted, neighbour)
    // d to e is two cells along a row and four gates round the sea, by either side: the first gate is
    // never east (into the sea), and where the two ways are as long, south before north
    assertEquals(4, ways.gatesBetween("d", "e"))
    assertEquals("south", ways.nextGate("d", "e"))
    assertEquals(4, ways.gatesBetween("b", "g"))
    assertEquals("across the world east or west first", "east", ways.nextGate("b", "g"))
    assertEquals(3, ways.gatesBetween("a", "e"))
    assertEquals("east", ways.nextGate("a", "e"))
    assertEquals(0, ways.gatesBetween("h", "h"))
    assertNull(ways.nextGate("h", "h"))
    assertEquals(-1, ways.gatesBetween("d", "nowhere"))
    assertNull(ways.nextGate(null, "e"))
    // From anywhere to anywhere: every step a gate to a zone, a step nearer
    for (from <- cells.keys; to <- cells.keys) {
      var at = from
      var steps = 0
      while (at != to) {
        val next = neighbour(at, ways.nextGate(at, to))
        assertNotNull(s"$at to $to steps into the sea", next)
        assertEquals(s"$at -> $next is a step nearer $to", ways.gatesBetween(at, to) - 1, ways.gatesBetween(next, to))
        at = next
        steps += 1
      }
      assertEquals(s"$from to $to", ways.gatesBetween(from, to), steps)
    }
  }
}
