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
    // From anywhere to anywhere: each step a side's neighbour, nearer by one, home in as many as it says
    val zones = WorldRegistry.MmoZones
    for (from <- zones; to <- zones) {
      var at = from
      var steps = 0
      while (at != to) {
        val i = zones.indexOf(at)
        val (col, row) = (i % 3, i / 3)
        val next = Escort.nextGate(at, to) match {
          case "east" => zones(row * 3 + col + 1)
          case "west" => zones(row * 3 + col - 1)
          case "south" => zones((row + 1) * 3 + col)
          case "north" => zones((row - 1) * 3 + col)
        }
        assertEquals(s"$at -> $next is a step nearer $to", Escort.gatesBetween(at, to) - 1, Escort.gatesBetween(next, to))
        at = next
        steps += 1
      }
      assertEquals(s"$from to $to", Escort.gatesBetween(from, to), steps)
    }
  }
}
