package com.gridgame.server

import com.gridgame.common.GameClock
import com.gridgame.common.model._
import com.gridgame.common.world.WorldLoader
import com.gridgame.server.bots.WorldBots
import org.junit.Assert._
import org.junit.Test

import scala.collection.mutable

/**
 * How the MMO's own bots go about a zone (design/mmo.md, *Bots*), measured on the real zones: whether they
 * spread over its wilds as players out questing do, or walk the same ways to the same camps on top of one
 * another, and whether they move in a fight as someone at a keyboard does. The owner, 2026-11-29: "They
 * should also explore the world more randomly when questing instead of going to and from camps where they
 * often overlap with each other", and "the bots play too non-human like in that they react and move around
 * way faster than a human would react".
 *
 * Out in the wilds is out of the town and further than a talk from every giver (where everyone crowds, as
 * players do). There, a bot is **crowded** while another stands within `CrowdCells` (about two thirds of
 * a screen's half-width); the ground **covered** is how many of the wilds' blocks of `BlockCells` a bot
 * stood in; and a **beaten track** is a block of `TrackCells` that `TrackBots` or more different bots
 * stood in, the share of their time out there spent on one saying how much they walk the same ways. In a
 * fight (whenever a bot has something to strike at), a **sharp turn** is a step at a right angle or more
 * to the one before (taken within `TurnGapMs` of it), a **flick back** a step straight back after one or
 * two the other way, and a **run** a stretch of steps one way: in the owner's own session of 2026-11-29 the
 * bots that fought them turned 1.3 to 2.1 times a second, two or three steps a run, and the owner, in those
 * fights, a fifth of a time a second or less, four to six steps a run.
 */
class WorldBotsRoamTest {
  private val Zones = Seq("citadel", "wildwood", "tundra", "dunes", "metropolis")
  private val CrowdCells = 12.0
  private val BlockCells = 16
  private val TrackCells = 6
  private val TrackBots = 5
  private val TurnGapMs = 200L

  private final class Tally {
    var outSamples = 0L
    var crowded = 0L
    var onTrack = 0L
    var blocks = 0
    var wildBlocks = 0
    var fightMs = 0L
    var turns = 0
    var flicks = 0
    var steps = 0
    var runs = 0
  }

  @Test def botsSpreadOverTheWildsAndMoveInAFightAsAPlayerDoes(): Unit = {
    val all = new Tally
    Zones.foreach { z => Sim() { clock =>
      val m = new SimMatch(clock, WorldLoader.load(s"worlds/realm/$z.json"), persistent = true, byRange = true)
      m.instance.mobRandom = new java.util.Random(7)
      m.instance.townRandom = new java.util.Random(7)
      val bots = new WorldBots(m.instance)
      // (Its tables of ways made as they are asked for: the zone is played on a clock of the test's own)
      bots.waysOn = WorldBots.WaysAtOnce
      // (Another seed: --test_env=GRIDGAME_BOTS_SEED=<seed>)
      bots.random = new java.util.Random(Option(System.getenv("GRIDGAME_BOTS_SEED")).map(_.toLong).getOrElse(11L))
      m.instance.botController = bots
      val world = m.instance.world
      val town = world.regions.head
      def wild(x: Int, y: Int): Boolean =
        !town.contains(x, y) && world.npcs.forall(n => Math.hypot(x - n.x, y - n.y) > Quest.TalkCells + 4)
      // The wilds' blocks: those with open ground out of the town
      val wildBlocks = mutable.Set[(Int, Int)]()
      var y = 0
      while (y < world.height) {
        var x = 0
        while (x < world.width) { if (world.isWalkable(x, y) && wild(x, y)) wildBlocks += ((x / BlockCells, y / BlockCells)); x += 1 }
        y += 1
      }
      val covered = mutable.Set[(Int, Int)]()
      val trackers = mutable.Map[(Int, Int), mutable.Set[java.util.UUID]]()
      val visits = mutable.Map[(Int, Int), Long]()
      val outAt = mutable.Buffer[(Int, Int)]()
      // Each bot's last cell, its last step's way, when it took it, and its run so far
      final class Walk(var x: Int, var y: Int) { var dx = 0; var dy = 0; var at = 0L; var run = 0 }
      val walks = mutable.Map[java.util.UUID, Walk]()
      val t = new Tally
      var ms = 0L
      // A minute to set off, then five, a look every 50ms (a step at a player's pace)
      while (ms < 6 * 60000L) {
        m.advance(50)
        ms += 50
        if (ms % 20000 == 0) m.clearSent()
        if (ms > 60000) {
          val them = bots.bots.filter(!_.isDead)
          them.foreach { b =>
            val at = b.getPosition
            val fighting = bots.targetOf(b.getId) != null
            val w = walks.getOrElseUpdate(b.getId, new Walk(at.getX, at.getY))
            val dx = at.getX - w.x
            val dy = at.getY - w.y
            if (Math.max(Math.abs(dx), Math.abs(dy)) == 1) {
              if (fighting) {
                t.steps += 1
                val turned = dx != w.dx || dy != w.dy
                if (w.run > 0 && turned && m.at - w.at <= TurnGapMs && dx * w.dx + dy * w.dy <= 0) t.turns += 1
                // (Straight back after a step or two: the flick the owner's recording showed, ↘ ↖ ↘)
                if (w.run > 0 && w.run <= 2 && dx == -w.dx && dy == -w.dy && m.at - w.at <= TurnGapMs) t.flicks += 1
                if (turned || m.at - w.at > TurnGapMs) { if (w.run > 0) t.runs += 1; w.run = 1 } else w.run += 1
              } else { if (w.run > 0) t.runs += 1; w.run = 0 }
              w.dx = dx; w.dy = dy; w.at = m.at
            } else if (dx != 0 || dy != 0) { if (w.run > 0) t.runs += 1; w.run = 0 }
            w.x = at.getX; w.y = at.getY
            if (fighting) t.fightMs += 50
          }
          if (ms % 500 == 0) {
            outAt.clear()
            them.foreach { b => val p = b.getPosition; if (wild(p.getX, p.getY)) outAt += ((p.getX, p.getY)) }
            outAt.foreach { case (x, y) =>
              t.outSamples += 1
              if (outAt.count { case (ox, oy) => Math.hypot(ox - x, oy - y) <= CrowdCells } > 1) t.crowded += 1
              covered += ((x / BlockCells, y / BlockCells))
            }
            them.foreach { b =>
              val p = b.getPosition
              if (wild(p.getX, p.getY)) {
                val k = (p.getX / TrackCells, p.getY / TrackCells)
                trackers.getOrElseUpdate(k, mutable.Set()) += b.getId
                visits(k) = visits.getOrElse(k, 0L) + 1
              }
            }
          }
        }
      }
      t.blocks = covered.size
      t.wildBlocks = wildBlocks.size
      val beaten = trackers.filter(_._2.size >= TrackBots).keySet
      val samplesOnBeaten = visits.iterator.filter(kv => beaten(kv._1)).map(_._2).sum
      val samplesAll = visits.valuesIterator.sum
      println(f"$z: crowded ${100.0 * t.crowded / Math.max(1, t.outSamples)}%.1f%% of their time out in the wilds; " +
        f"covered ${t.blocks} of ${t.wildBlocks} blocks (${100.0 * t.blocks / t.wildBlocks}%.0f%%); " +
        f"beaten tracks ${beaten.size} blocks, ${100.0 * samplesOnBeaten / Math.max(1, samplesAll)}%.0f%% of the blocks' visits; " +
        f"in fights ${t.fightMs / 1000}s, sharp turns ${t.turns * 1000.0 / Math.max(1, t.fightMs)}%.2f/s, " +
        f"flicks back ${t.flicks * 1000.0 / Math.max(1, t.fightMs)}%.2f/s, " +
        f"a run ${t.steps.toDouble / Math.max(1, t.runs)}%.1f steps")
      all.outSamples += t.outSamples; all.crowded += t.crowded; all.blocks += t.blocks; all.wildBlocks += t.wildBlocks
      all.fightMs += t.fightMs; all.turns += t.turns; all.steps += t.steps; all.runs += t.runs; all.flicks += t.flicks
      all.onTrack += samplesOnBeaten
    }}
    val crowded = all.crowded.toDouble / all.outSamples
    val covered = all.blocks.toDouble / all.wildBlocks
    val turns = all.turns * 1000.0 / all.fightMs
    val flicks = all.flicks * 1000.0 / all.fightMs
    val run = all.steps.toDouble / all.runs
    val beaten = all.onTrack.toDouble / all.outSamples
    val line = f"crowded ${100 * crowded}%.1f%%, on beaten tracks ${100 * beaten}%.0f%%, covered ${100 * covered}%.0f%%, " +
      f"sharp turns in a fight $turns%.2f/s, flicks back $flicks%.2f/s, a run $run%.1f steps"
    println(s"all: $line")
    // As they were (2026-11-29, before the owner's word; the bots' seeds 1 and 11): crowded 19 to 24%, 45 to 46%
    // on beaten tracks, 56 to 57% covered, 2.4 sharp turns a second in a fight, half a flick back a second and
    // 2.2 steps a run. Since (seeds 1 to 4 and 11): crowded 7 to 8%, 17 to 22% on beaten tracks, 74 to 76%
    // covered, 0.9 to 1.1 sharp turns a second, 0.16 flicks back and 4.4 to 4.5 steps
    assertTrue(s"apart, not on top of each other: $line", crowded <= 0.12)
    assertTrue(s"each its own way, not the same few tracks: $line", beaten <= 0.30)
    // All over the wilds: thirty bots in five minutes stood in three quarters of a zone's blocks while a zone was
    // 720 cells across. In a zone four times as wide (2026-12-11), sixteen times the ground, the same thirty in
    // the same five minutes stand in an eighth of them (12%: twice the blocks they covered then, and no fewer
    // tracks of their own). A zone has sixty-six now (2026-12-12, plans/mmo-bigger-world-6-play.md: with nobody
    // in it, as here, they go where they always went), and they stand in 22 to 24% of its wilds' blocks in the
    // five minutes (crowded 3.3 to 3.9%, 19 to 20% on beaten tracks): held to a sixth, past what thirty reached
    assertTrue(s"all over the wilds: $line", covered >= 1.0 / 6)
    assertTrue(s"turning as someone at a keyboard does: $line", turns <= 1.4)
    assertTrue(s"never a step or two and straight back: $line", flicks <= 0.3)
    assertTrue(s"a few steps one way at a time: $line", run >= 3.6)
  }
}
