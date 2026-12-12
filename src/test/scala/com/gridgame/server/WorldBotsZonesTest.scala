package com.gridgame.server

import com.gridgame.common.GameClock
import com.gridgame.common.model._
import com.gridgame.common.world.WorldLoader
import com.gridgame.server.bots.WorldBots
import com.gridgame.server.game.ItemManager
import org.junit.Assert._
import org.junit.Test

import scala.collection.mutable

/**
 * The MMO's own bots in every zone of the world (design/mmo.md, *Bots*), each played for minutes on a
 * clock of the test's own, on its real map with its camps, givers, town and gates: what WorldBotsTest
 * holds a rule at a time is held here as the zones' own ground makes it go, islands, peaks, canals and
 * all.
 */
class WorldBotsZonesTest {
  private val Zones = Seq("citadel", "wildwood", "tundra", "archipelago", "necropolis", "colony", "cinderlands", "dunes",
    "acropolis", "hollow", "tangle", "aerie", "shogunate", "metropolis")

  private def zone(clock: GameClock.Manual, name: String): (SimMatch, WorldBots) = {
    val m = new SimMatch(clock, WorldLoader.load(s"worlds/realm/$name.json"), persistent = true, byRange = true)
    m.instance.mobRandom = new java.util.Random(7)
    m.instance.townRandom = new java.util.Random(7)
    val bots = new WorldBots(m.instance)
    // (Its tables of ways made as they are asked for: the zone is played on a clock of the test's own)
    bots.waysOn = WorldBots.WaysAtOnce
    bots.random = new java.util.Random(11)
    m.instance.botController = bots
    (m, bots)
  }

  private var explored = 0

  @Test def everyZonesBotsQuestFightComeAndGoWithoutAHitch(): Unit = {
    Zones.foreach(playZone)
    // ...and now and then off exploring between two quests, as players do (the owner: "explore the world more
    // randomly when questing"): about one in five times a quest is done, a few times a zone in these minutes
    // (2026-11-29: 72 in all, one to eight a zone)
    assertTrue(s"went exploring: $explored times", explored >= Zones.size)
  }

  private def playZone(z: String): Unit = Sim() { clock =>
    val (m, bots) = zone(clock, z)
    val gi = m.instance
    m.advance(10)
    assertEquals(s"$z: as many as it has", WorldBots.Most, bots.bots.size)
    // Its items by its ground (GameInstance.itemsPerBatch: one a batch to every ItemManager.ZoneGroundAnItem cells
    // of it that can be walked on, two batches on the ground at the most), as thick as the twenty and forty a
    // zone had when it was 720 cells across: two hundred to three hundred and sixty a batch in the zones as
    // they are, four times as wide (the Archipelago's 3.3 million cells of ground, the Metropolis's 5.8)
    val batch = gi.world.walkableCells / ItemManager.ZoneGroundAnItem
    assertTrue(s"$z: $batch items a batch", batch >= 190 && batch <= 380)
    assertEquals(s"$z: its items a batch and at the most", (batch, 2 * batch), (gi.itemsPerBatch, gi.mostItemsOnTheGround))
    // ...and a chest in each of its lands at once, each land on its own clock: a zone this wide has the ground
    // for it (Chest.GroundAChest of it a land), where a zone 720 across had the one. (Five in a zone that wide
    // had its bots among chests' guards wherever they went: this suite failed one run in three for it.)
    assertEquals(s"$z: a chest a land", gi.world.camps.map(_.area).distinct.size, gi.chests.size)
    bots.bots.foreach { p =>
      val at = p.getPosition
      assertTrue(s"$z: ${p.getName} begins out of every camp's reach: $at",
        gi.world.camps.forall(c => Math.hypot(at.getX - c.x, at.getY - c.y) > Mob.LeashCells))
    }
    // Where each stood when it last moved, and since when; and when it was last fighting, mending or
    // standing about its town, any of which may have it stand still
    val still = mutable.Map[java.util.UUID, (Int, Int, Long)]()
    val busy = mutable.Map[java.util.UUID, Long]()
    val stuck = mutable.Buffer[String]()
    var second = 0
    while (second < 240) {
      m.advance(1000)
      second += 1
      // Players come: the zone keeps the least it has, and the rest go
      if (second == 150) {
        val hub = gi.world.spawnPoints.head
        (0 until WorldBots.Most).foreach(_ => m.join(CharacterId.Wizard, hub.getX, hub.getY))
      }
      bots.bots.foreach { p =>
        val at = (p.getPosition.getX, p.getPosition.getY)
        val doing = bots.doingOf(p.getId)
        if (p.isDead || doing == WorldBots.Idling || doing == WorldBots.Resting || bots.targetOf(p.getId) != null) busy(p.getId) = m.at
        still.get(p.getId) match {
          case Some((x, y, since)) if x == at._1 && y == at._2 =>
            // Standing still is a stand about its town, mending, talking to a giver (a few seconds), or a
            // fight; twenty seconds of it with none of those is stuck
            if (m.at - since == 20000 && m.at - busy.getOrElse(p.getId, 0L) >= 20000)
              stuck += s"${p.getName} at $at: ${bots.describe(p.getId)}"
          case _ => still(p.getId) = (at._1, at._2, m.at)
        }
      }
    }
    val errors = gi.journal.lines.filter(_.contains("error"))
    assertTrue(s"$z: ${errors.mkString("; ")}", errors.isEmpty)
    assertTrue(s"$z: stuck ${stuck.mkString("; ")}", stuck.isEmpty)
    assertTrue(s"$z: quests handed in ${bots.handedIn}", bots.handedIn >= 3)
    assertTrue(s"$z: goals given up ${bots.gaveUp}", bots.gaveUp <= 5)
    assertTrue(s"$z: stranded ${bots.stranded}", bots.stranded <= 1)
    // The ones going walk to the gate nearest where they were told to go, or log out in their town. A zone was
    // some seven hundred cells across, and all of them were gone within three minutes; it is 2,880 now, a gate
    // is minutes away through the camps, and one killed on the way begins again from its town (2026-12-11: four
    // zones of seven emptied in 76 to 306 seconds, the Cinderlands not in ten minutes, one of the Necropolis's
    // bots not in thirty). So what is held is the zone's own rule, that it keeps the least it has and the rest
    // are going, and that most of them have gone within ten minutes; how a bot leaves a zone this wide is
    // plans/mmo-bigger-world-6-play.md's
    // (the deaths of those four minutes, before the wait for the going, which is as long as their walk)
    val deaths = gi.journal.lines.count(l => l.contains("killed by") || l.contains("died of"))
    var waited = 0
    while (bots.bots.size > WorldBots.Fewest && waited < 600) { m.advance(1000); waited += 1 }
    val told = bots.bots.map(b => b.getName + " " + bots.describe(b.getId))
    assertEquals(s"$z: the least it has staying, with players in it, and the rest going: ${told.mkString("; ")}",
      WorldBots.Fewest, told.count(!_.contains(" leaving")))
    assertTrue(s"$z: most of the going gone within ten minutes: ${told.mkString("; ")}",
      bots.bots.size <= WorldBots.Fewest + (WorldBots.Most - WorldBots.Fewest) / 3)
    println(s"$z: handed in ${bots.handedIn}, explored ${bots.explored}, gave up ${bots.gaveUp}, stranded ${bots.stranded}, deaths $deaths, the going gone in ${waited}s")
    explored += bots.explored
    // Four minutes of thirty bots and then three: a player dies now and then, not every minute (2026-11-28:
    // five to twenty-two a zone)
    assertTrue(s"$z: deaths $deaths", deaths <= 2 * WorldBots.Most)
  }
}
