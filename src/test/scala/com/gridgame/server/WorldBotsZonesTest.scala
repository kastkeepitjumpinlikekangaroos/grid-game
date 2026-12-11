package com.gridgame.server

import com.gridgame.common.GameClock
import com.gridgame.common.model._
import com.gridgame.common.world.WorldLoader
import com.gridgame.server.bots.WorldBots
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
    // Its items as they have always been in a zone this wide: twenty a batch, forty at the most. (By its
    // ground once it is wider: GameInstance.itemsPerBatch. A world made again at four times the width has
    // about three hundred a batch, and this line is then that zone's own numbers.)
    assertEquals(s"$z: its items a batch and at the most", (20, 40), (gi.itemsPerBatch, gi.mostItemsOnTheGround))
    // ...and its one chest, as a zone this wide has always had: a chest in each land is for a zone with the
    // ground for it (Chest.GroundAChest of it a land: a zone four times as wide), where it is five and this
    // line that zone's own number too. (Five in a zone this wide had its bots among chests' guards wherever
    // they went: this suite failed one run in three for it.)
    assertEquals(s"$z: one chest", 1, gi.chests.size)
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
    // The ones going walk to a gate (a zone is some seven hundred cells across, and a mob may stop them
    // on the way) or log out in their town
    var waited = 0
    while (bots.bots.size > WorldBots.Fewest && waited < 180) { m.advance(1000); waited += 1 }
    assertEquals(s"$z: the least it has, with players in it: ${bots.bots.map(b => b.getName + " " + bots.describe(b.getId)).mkString("; ")}",
      WorldBots.Fewest, bots.bots.size)
    val deaths = gi.journal.lines.count(l => l.contains("killed by") || l.contains("died of"))
    println(s"$z: handed in ${bots.handedIn}, explored ${bots.explored}, gave up ${bots.gaveUp}, stranded ${bots.stranded}, deaths $deaths")
    explored += bots.explored
    // Four minutes of thirty bots and then three: a player dies now and then, not every minute (2026-11-28:
    // five to twenty-two a zone)
    assertTrue(s"$z: deaths $deaths", deaths <= 2 * WorldBots.Most)
  }
}
