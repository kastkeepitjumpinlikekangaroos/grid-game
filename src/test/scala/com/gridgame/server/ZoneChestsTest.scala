package com.gridgame.server

import com.gridgame.common.model._
import com.gridgame.common.protocol._
import com.gridgame.common.world.WorldLoader
import com.gridgame.server.game.{ChestLand, ChestState}
import org.junit.Assert._
import org.junit.Test

/**
 * The chests of gold in every zone of the world as it is (design/mmo.md, *The chest*), each zone played on
 * its real map on a clock of the test's own: what GoldTest holds a rule at a time on a map made for it is
 * walked here land by land where the generator hid the spots. A zone four times as wide has a chest
 * standing in each of its lands at once (`Chest.GroundAChest`), at one of that land's own spots; opened, it
 * is gone and the next stands somewhere else in the same land, the other lands' chests where they stood.
 */
class ZoneChestsTest {
  // Every zone of the world, the hub first (as they were written out until 2026-12-12: a zone added since is walked too)
  private val Zones = com.gridgame.common.WorldRegistry.MmoZones.sortBy(z => if (z == com.gridgame.common.WorldRegistry.MmoHubZone) 0 else 1)

  private var seq = 0
  private def open(m: TestMatch, p: Player, id: Int): Seq[GoldPacket] = {
    seq += 1
    assertFalse("nothing of it is anyone else's to hear",
      m.instance.handler.processPacket(PacketSerializer.deserialize(GoldPacket.open(seq, p.getId, id).serialize()), null, null))
    m.tcpSent(p).collect { case g: GoldPacket => g }
  }

  /** `killer` kills every guard of `c`, each with a shot from beside it. */
  private def killGuards(m: SimMatch, killer: Player, c: ChestState): Unit = c.guard.mobs.foreach { g =>
    if (!g.player.isDead) {
      val at = g.player.getPosition
      killer.setPosition(new Position(at.getX + 2, at.getY))
      g.player.setHealth(1)
      m.launch(killer, ProjectileType.NORMAL, -1f, 0f)
      var ticks = 0
      while (!g.player.isDead && ticks < 40) { m.tick(); ticks += 1 }
      assertTrue("the guard was killed", g.player.isDead)
      killer.setHealth(killer.getMaxHealth)
    }
  }

  @Test def aChestStandsInEveryLandOfEveryZoneIsOpenedAndTheNextStandsElsewhereInThatLand(): Unit = Zones.foreach { z =>
    Sim() { clock =>
      val world = WorldLoader.load(s"worlds/realm/$z.json")
      val m = new SimMatch(clock, world, persistent = true)
      val gi = m.instance
      gi.mobRandom = new java.util.Random(7)
      gi.chestRandom = new java.util.Random(11)
      gi.chestAwayMs = 10000L
      val town = world.regions.head
      val home = world.spawnPoints.find(p => town.contains(p.getX, p.getY)).get
      val p = m.join(CharacterId.Wizard, home.getX, home.getY)
      p.setSafeUntil(Long.MaxValue)
      m.advance(100)

      // A land for each of the zone's five, each with the map's spots that lie in it (two and more), and
      // between them every spot the map has
      val named = world.camps.map(_.area).distinct.sorted
      val lands: Seq[ChestLand] = gi.chestLands
      assertEquals(s"$z: a land of chests for each of its lands", named, lands.map(_.name).sorted)
      assertEquals(s"$z: every spot of the map is some land's", world.chestSpots.toSet, lands.flatMap(_.spots).toSet)
      lands.foreach { land =>
        assertTrue(s"$z: the ${land.name} have two spots and more: ${land.spots.length}", land.spots.length >= 2)
        land.spots.foreach(s => assertEquals(s"$z: $s lies in the ${land.name}", land.name, Chest.landOf(world.camps, s.x, s.y)))
      }
      assertEquals(s"$z: a chest standing in each as the world begins", lands.size, gi.chests.size)

      // The walk: land by land, up to its chest, its guards killed, opened; gone, and nothing of the others
      // changed; then, its time away over and nobody near, the next of that land somewhere else in it
      var purse = gi.goldOf(p.getId)
      lands.foreach { land =>
        val c = land.standing
        assertNotNull(s"$z: the ${land.name} have their chest", c)
        assertTrue(s"$z: it stands at a spot of the ${land.name}: ${c.spot}", land.spots.contains(c.spot))
        assertTrue(s"$z: it holds ${c.gold}", c.gold >= Chest.GoldLeast && c.gold <= Chest.GoldMost)
        val kind = Chest.guardedLike(world.camps, c.spot.x, c.spot.y)
        assertEquals(s"$z: guarded by what lives in the ${land.name}, one more than a camp of it",
          (land.name, Chest.guards(kind.count)), (kind.area, c.guard.mobs.length))
        val others = lands.filter(_ ne land).map(_.standing)
        killGuards(m, p, c)
        p.setPosition(new Position(c.spot.x + 1, c.spot.y + 1))
        val heard = open(m, p, c.id)
        assertTrue(s"$z: the ${land.name}'s chest opens: ${heard.filter(_.getAction == GoldAction.REFUSED).map(_.getWord)}",
          heard.forall(_.getAction != GoldAction.REFUSED))
        // (What its guards dropped as they died may have been walked over on the way: no less than its hoard)
        val has = gi.goldOf(p.getId)
        assertTrue(s"$z: all ${c.gold} of it theirs: $purse and then $has", has >= purse + c.gold)
        purse = has
        assertNull(s"$z: and it is gone from the ${land.name}", land.standing)
        assertEquals(s"$z: every other land's chest where it stood", others, lands.filter(_ ne land).map(_.standing))
        // Back to the town, out of reach of every spot, and its time away played out
        p.setPosition(new Position(home.getX, home.getY))
        m.advance(9000)
        assertNull(s"$z: none in the ${land.name} until its time is up", land.standing)
        m.advance(2500)
        val next = land.standing
        assertNotNull(s"$z: the next stands in the ${land.name}", next)
        assertTrue(s"$z: at another spot of the ${land.name}: ${c.spot} then ${next.spot}",
          next.spot != c.spot && land.spots.contains(next.spot))
        assertEquals(s"$z: guarded and whole", next.guard.mobs.length, next.guardsAlive)
        assertEquals(s"$z: a chest in each land again", lands.size, gi.chests.size)
        purse = gi.goldOf(p.getId)
      }
      val errors = gi.journal.lines.filter(_.contains("error"))
      assertTrue(s"$z: ${errors.mkString("; ")}", errors.isEmpty)
    }
  }
}
