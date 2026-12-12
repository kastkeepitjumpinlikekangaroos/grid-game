package com.gridgame.server

import com.gridgame.common.GameClock
import com.gridgame.common.model._
import com.gridgame.common.world.WorldLoader
import com.gridgame.server.bots.WorldBots
import org.junit.Assert._
import org.junit.Test

import scala.collection.mutable

/**
 * How often a player out questing in one of the MMO's zones meets its bots (design/mmo.md, *Bots*): the
 * owner's "regularly but not constantly", measured from where a player is.
 *
 * It was first measured from the bots' own places, each bot standing in for someone doing quests, and
 * said someone was on the screen an eighth of the time with ten a zone. A player met them hardly ever:
 * the bots walk the same ways to the same givers and lands, so they meet each other, and nobody else,
 * on those ways; they wait in their town; and each one kept away from any camp someone was at, from across
 * the zone, so nobody hunting at one saw a bot come by. Measured from a player's place the ten were on
 * the screen a twenty-fifth of the time, and a fiftieth at a camp. So the player here is a player of the
 * zone, not a bot: in its registry, counted as one (the zone keeps one bot fewer), its camp left it by
 * the bots that come up to it, walking out to a land, from camp to camp of it (half a minute to a minute
 * at each, where a player fights) and back to a giver or the town, by the shortest way and as straight
 * as it goes, at a player's pace; safe, so nothing strikes it and it strikes nothing.
 *
 * Three zones of the world as it is (four times as wide as when this was first measured), twenty minutes
 * each after one to set off: the Citadel, one ringed by water and one closed in by ranges.
 *
 * On the screen is within `ViewCells` (a window of 1440 by 900 at the camera's widest shows as many
 * cells); someone new is a bot coming onto it who wasn't on it in the last `ApartMs`.
 */
class WorldBotsMeetTest {
  private val ViewCells = 20.0
  private val ApartMs = 30000L
  private val StepX = Array(-1, 0, 1, -1, 1, -1, 0, 1)
  private val StepY = Array(-1, -1, -1, 0, 0, 1, 1, 1)

  // The Citadel (the hub: a pinwheel of valleys), one ringed by water (the Archipelago's thirty islands) and one
  // closed in by ranges (the Hollow's two hollows and the gorge between)
  private val Zones = Seq("citadel", "archipelago", "hollow")
  /** The suite's run: the seed, of the five measured, whose three zones came nearest the five's own middle. */
  private val Seed = 2

  /** What the player saw, at what: walking, at a camp, by a giver or in the town. */
  private final class Seen {
    var ms = 0L
    var onScreen = 0L
    var met = 0
    def share: Double = if (ms == 0) 0.0 else onScreen.toDouble / ms
    def every: Double = if (met == 0) Double.PositiveInfinity else ms / 1000.0 / met
  }

  /** The player's way about the zone (see the class): where it is, and what it is about. */
  private final class Quester(world: WorldData, town: Region, start: Position, random: java.util.Random) {
    private val w = world.width
    private val open = new Array[Boolean](w * world.height)
    private val dist = new Array[Int](w * world.height)
    private val queue = new Array[Int](w * world.height)
    var x: Int = start.getX
    var y: Int = start.getY
    private var goalX = x
    private var goalY = y
    private var waitMs = 0L
    private var waitedMs = 0L
    private var arrived = true
    private var plan = List[(Int, Int, Long)]()
    private val lands = world.camps.map(_.area).distinct

    // Where it can walk: what the town can be walked to from
    search(x, y)
    dist.indices.foreach(i => open(i) = dist(i) != Int.MaxValue)

    /** 0 walking, 1 at a camp, 2 by a giver or in the town. */
    def doing: Int = if (!arrived) 0 else if (waitMs >= 30000) 1 else 2

    private def search(gx: Int, gy: Int): Unit = {
      java.util.Arrays.fill(dist, Int.MaxValue)
      var head = 0
      var tail = 0
      dist(gy * w + gx) = 0
      queue(tail) = gy * w + gx
      tail += 1
      while (head < tail) {
        val c = queue(head)
        head += 1
        val cx = c % w
        val cy = c / w
        var k = 0
        while (k < 8) {
          if (world.canStep(cx, cy, StepX(k), StepY(k))) {
            val n = (cy + StepY(k)) * w + cx + StepX(k)
            if (dist(n) == Int.MaxValue) { dist(n) = dist(c) + 1; queue(tail) = n; tail += 1 }
          }
          k += 1
        }
      }
    }

    /** Out to a land, three or four of its camps, and back to its giver out there or to the town. */
    private def replan(): Unit = {
      val land = lands(random.nextInt(lands.size))
      val left = mutable.Buffer(world.camps.filter(_.area == land): _*)
      var (ax, ay) = (x, y)
      val visits = mutable.Buffer[(Int, Int, Long)]()
      (0 until Math.min(left.size, 3 + random.nextInt(2))).foreach { _ =>
        val next = left.minBy(c => Math.hypot(c.x - ax, c.y - ay) + random.nextInt(40))
        left -= next
        visits += ((next.x + random.nextInt(9) - 4, next.y + random.nextInt(9) - 4, 30000L + random.nextInt(30000)))
        ax = next.x
        ay = next.y
      }
      world.npcs.find(_.area == land) match {
        case Some(g) if random.nextBoolean() => visits += ((g.x, g.y, 4000L))
        case _ => visits += ((town.x + random.nextInt(21) - 10, town.y + random.nextInt(21) - 10, 8000L + random.nextInt(20000)))
      }
      plan = visits.toList
    }

    /** The next place of its plan it can walk to: the open cell nearest it, the way there found. */
    private def nextGoal(): Unit = {
      var found = false
      while (!found) {
        if (plan.isEmpty) replan()
        val (gx, gy, wait) = plan.head
        plan = plan.tail
        var best = -1
        var r = 0
        while (best < 0 && r < 12) {
          var bestD = Double.MaxValue
          var dy = -r
          while (dy <= r) {
            var dx = -r
            while (dx <= r) {
              val cx = gx + dx
              val cy = gy + dy
              if (cx >= 0 && cy >= 0 && cx < w && cy < world.height && open(cy * w + cx) && Math.hypot(dx, dy) < bestD) {
                bestD = Math.hypot(dx, dy)
                best = cy * w + cx
              }
              dx += 1
            }
            dy += 1
          }
          r += 1
        }
        if (best >= 0) {
          goalX = best % w
          goalY = best / w
          search(goalX, goalY)
          waitMs = wait
          found = dist(y * w + x) != Int.MaxValue
        }
      }
    }

    /** `ms` of it: a step every 50ms (a player's pace) along the way, as straight as it goes. */
    def walk(ms: Long): Unit = {
      var left = ms
      while (left > 0) {
        if (arrived) {
          if (waitedMs >= waitMs) { nextGoal(); arrived = false; waitedMs = 0 }
          else { val s = Math.min(left, waitMs - waitedMs); waitedMs += s; left -= s }
        } else {
          left -= 50
          val d = dist(y * w + x)
          if (d == 0) arrived = true
          else {
            var bx = x
            var by = y
            var bestE = Double.MaxValue
            var k = 0
            while (k < 8) {
              if (world.canStep(x, y, StepX(k), StepY(k)) && dist((y + StepY(k)) * w + x + StepX(k)) == d - 1) {
                val e = Math.hypot(goalX - (x + StepX(k)), goalY - (y + StepY(k)))
                if (e < bestE) { bestE = e; bx = x + StepX(k); by = y + StepY(k) }
              }
              k += 1
            }
            x = bx
            y = by
          }
        }
      }
    }
  }

  /** What one zone's twenty minutes came to: what the player saw (all of it, and by what they were doing), and
    * how the zone's bots stood about them. */
  private final class Played(val zone: String) {
    val all = new Seen
    val by = Array(new Seen, new Seen, new Seen)
    /** Bots within `NearCells` of the player, summed over the looks, and bots in all. */
    var near = 0L
    var bots = 0L
    var looks = 0L
    var hirelings = 0L
    var hirelingsMost = 0
    /** How long the zone's own clocks took to play its minutes (after the first), of real time. */
    var playedNs = 0L
    /** Bots within `ChestCells` of a chest that stands (in its guards' reach), summed over the looks. */
    var byAChest = 0L
    var deaths = 0
    var switched = 0
    var handedIn = 0
    def line: String =
      f"$zone: someone on the screen ${100 * all.share}%.1f%% of the time, someone new every ${all.every}%.0fs " +
        f"(walking ${100 * by(0).share}%.1f%%, every ${by(0).every}%.0fs; at a camp ${100 * by(1).share}%.1f%%, every ${by(1).every}%.0fs; " +
        f"by a giver or in the town ${100 * by(2).share}%.1f%%); ${bots.toDouble / looks}%.1f bots, ${near.toDouble / looks}%.1f of them within " +
        f"$NearCells cells of the player, ${hirelings.toDouble / looks}%.1f hirelings with them ($hirelingsMost at the most), $deaths deaths, $handedIn quests handed in, $switched changes of land, " +
        f"${100.0 * byAChest / Math.max(1L, bots)}%.2f%% of the bots' time within $ChestCells cells of a chest"
  }

  private val NearCells = 600
  /** As near a chest as its guards set upon anyone from (a mob's aggro is under this, its leash 30). */
  private val ChestCells = 14

  /** `minutes` of the zone `z` with a player out questing in it (and one more first, to set off), a look every
    * quarter second (it walks five cells in one). The player's id is the test's own, so a zone is played the
    * same every time: with a random one the registry's order, and so the bots' draws, changed run by run. */
  private def play(z: String, minutes: Int, seed: Int, most: Int = -1): Played = {
    val out = new Played(z)
    Sim() { clock =>
      // (GRIDGAME_MEET_WORLDS: another world's folder, to measure this one against)
      val worlds = Option(System.getenv("GRIDGAME_MEET_WORLDS")).getOrElse("worlds")
      val m = new SimMatch(clock, WorldLoader.load(s"$worlds/realm/$z.json"), persistent = true, byRange = true)
      m.instance.mobRandom = new java.util.Random(7)
      m.instance.townRandom = new java.util.Random(7)
      m.instance.chestRandom = new java.util.Random(7)
      val bots = new WorldBots(m.instance)
      // (Its tables of ways made as they are asked for: the zone is played on a clock of the test's own)
      bots.waysOn = WorldBots.WaysAtOnce
      bots.random = new java.util.Random(11)
      Option(System.getenv("GRIDGAME_MEET_MOST")).foreach(n => bots.most = n.toInt)
      if (most >= 0) { bots.most = most; bots.fewest = Math.min(bots.fewest, most) }
      Option(System.getenv("GRIDGAME_MEET_NEAR")).foreach(n => bots.playerNear = n.toDouble)
      Option(System.getenv("GRIDGAME_MEET_CLOSE")).foreach(n => bots.playerClose = n.toDouble)
      m.instance.botController = bots
      val world = m.instance.world
      val town = world.regions.head
      val start = world.spawnPoints.find(p => town.contains(p.getX, p.getY)).get
      // The player, there before the zone's bots are about it: the zone keeps one fewer for them
      val player = m.join(CharacterId.Wizard, start.getX, start.getY, id = new java.util.UUID(0x6d656574L, 1000L + seed))
      player.setSafeUntil(Long.MaxValue)
      val quester = new Quester(world, town, start, new java.util.Random(77 + seed))
      val lastOnScreen = mutable.Map[java.util.UUID, Long]()
      val trace = System.getenv("GRIDGAME_MEET_TRACE") != null
      var quarter = 0
      while (quarter < (minutes + 1) * 60 * 4) {
        val t0 = System.nanoTime()
        m.advance(250)
        // (What the zone's clocks took, after the minute to set off: its tables of ways are made in that one)
        if (quarter >= 60 * 4) out.playedNs += System.nanoTime() - t0
        quester.walk(250)
        player.setPosition(new Position(quester.x, quester.y))
        player.setHealth(player.getMaxHealth)
        quarter += 1
        if (quarter == 1) assertEquals(s"$z: one bot fewer for the player", Math.max(bots.fewest, bots.most - 1), bots.bots.size)
        if (quarter % 40 == 0) m.clearSent()
        if (quarter > 60 * 4) {
          var any = false
          var met = 0
          val all = bots.bots
          val chests = m.instance.chests
          all.foreach { b =>
            val d = Math.hypot(b.getPosition.getX - quester.x, b.getPosition.getY - quester.y)
            if (!b.isDead && d <= ViewCells) {
              any = true
              if (m.at - lastOnScreen.getOrElse(b.getId, Long.MinValue / 2) > ApartMs) met += 1
              lastOnScreen(b.getId) = m.at
            }
            if (d <= NearCells) out.near += 1
            out.hirelings += m.instance.partySize(b.getId)
            if (!b.isDead && chests.exists(c => Math.hypot(b.getPosition.getX - c.spot.x, b.getPosition.getY - c.spot.y) <= ChestCells)) out.byAChest += 1
          }
          out.hirelingsMost = Math.max(out.hirelingsMost, all.map(b => m.instance.partySize(b.getId)).sum)
          out.bots += all.size
          out.looks += 1
          if (trace && quarter % 80 == 0) {
            val ds = all.map(b => (Math.hypot(b.getPosition.getX - quester.x, b.getPosition.getY - quester.y), b))
            def within(r: Double) = ds.count(_._1 <= r)
            val near = ds.filter(_._1 <= NearCells)
            val doing = near.groupBy(d => bots.doingOf(d._2.getId)).map { case (k, v) => s"$k:${v.size}" }.toSeq.sorted.mkString(" ")
            val land = world.camps.minBy(c => Math.hypot(c.x - quester.x, c.y - quester.y)).area
            val mobOfLand = world.camps.find(_.area == land).map(_.mob).orNull
            val onLand = all.count(b => { val q = bots.questOf(b.getId); q != null && q.mob != null && q.mob.toString == mobOfLand })
            println(f"  $z ${m.at / 1000}%4ds player ${quester.doing} at (${quester.x},${quester.y}) in $land: within 20/50/100/250/600: " +
              f"${within(20)}/${within(50)}/${within(100)}/${within(250)}/${within(600)} doing[$doing] on its land's quest $onLand of ${all.size}")
          }
          Seq(out.all, out.by(quester.doing)).foreach { s => s.ms += 250; if (any) s.onScreen += 250; s.met += met }
        }
      }
      out.deaths = m.instance.journal.lines.count(l => l.contains("killed by") || l.contains("died of"))
      out.switched = bots.switched
      out.handedIn = bots.handedIn
    }
    out
  }

  @Test def aPlayerOutQuestingMeetsTheZonesBotsRegularlyButNotConstantly(): Unit = {
    // (Another zone, length or seed for a measure: --test_env=GRIDGAME_MEET_ZONES=citadel,tundra and so on; the
    // rule below is held only to the suite's own run)
    val asked = Seq("GRIDGAME_MEET_ZONES", "GRIDGAME_MEET_MINUTES", "GRIDGAME_MEET_SEED", "GRIDGAME_MEET_MOST", "GRIDGAME_MEET_NEAR",
      "GRIDGAME_MEET_CLOSE", "GRIDGAME_MEET_WORLDS").exists(System.getenv(_) != null)
    val zones = Option(System.getenv("GRIDGAME_MEET_ZONES")).map(_.split(",").toSeq).getOrElse(Zones)
    val minutes = Option(System.getenv("GRIDGAME_MEET_MINUTES")).map(_.toInt).getOrElse(20)
    val seed = Option(System.getenv("GRIDGAME_MEET_SEED")).map(_.toInt).getOrElse(Seed)
    val played = zones.zipWithIndex.map { case (z, i) => play(z, minutes, seed * 100 + i) }
    played.foreach(p => println(p.line))
    val ms = played.map(_.all.ms).sum
    val together = played.map(_.all.onScreen).sum.toDouble / ms
    val every = ms / 1000.0 / Math.max(1, played.map(_.all.met).sum)
    val line = f"the ${played.size} together: someone on the screen ${100 * together}%.1f%% of the time, someone new every $every%.0fs"
    println(line)
    if (!asked) {
      // The yardstick (design/mmo.md, *Bots*, *How many*; plans/mmo-bigger-world-6-play.md): someone on the screen
      // between a tenth and a sixth of the time, someone new every half minute at the least. Over thirteen runs of
      // the three (2026-12-12, sixty-six bots going where the player is) they came to 13.4% together on average,
      // 10.6 to 15.5 a run, someone new every 9 to 19 seconds in any zone: a zone's twenty minutes vary by a third
      // either way from run to run (where the player's quests take them, and the order things fall out in, which
      // no seed here fixes), so a band of a tenth to a sixth held to one run would fail one run in twenty-five. What
      // is held of a run is what tells the rule from its absence every time: half the zone's bots or near it within
      // 600 cells of the player (47 to 52% of them a run; going where they always went, 25 to 27%), someone new every
      // twenty seconds (every 10 to 13 together; going where they always went, every 24 to 36), and someone on the
      // screen within the yardstick's band and the runs' spread past it either side
      val near = played.map(_.near).sum.toDouble / played.map(_.bots).sum
      assertTrue(f"the bots where the player is: ${100 * near}%.0f%% of them within $NearCells cells; $line", near >= 0.40)
      assertTrue(s"someone new every twenty seconds: $line", every <= 20)
      assertTrue(s"regularly, not constantly: $line", together >= 0.08 && together <= 0.20)
      played.foreach { p =>
        assertTrue(s"regularly, in every zone: ${p.line}", p.all.share >= 0.05 && p.all.every <= 30)
        assertTrue(s"not constantly, in any: ${p.line}", p.all.share <= 0.27 && p.all.every >= 6)
      }
    }
  }

  /**
   * What a zone's bots cost its server (design/mmo.md, *Bots*, *What it costs*): not a test, a measure, run only
   * when asked (`--test_env=GRIDGAME_BOTS_COST=1 --test_output=all`). Five minutes of a zone with a player out
   * questing in it, on the test's clock, with none of its bots, thirty and as many as a zone has, by turns,
   * three times after a round to warm up: the real time the zone's clocks took over the five (after a minute
   * to set off), which is the mobs', the towns', the items' and the bots' work together, and what is made
   * ready to send (nobody is sent anything).
   */
  @Test def whatAZonesBotsCostItsServer(): Unit = if (System.getenv("GRIDGAME_BOTS_COST") != null) {
    val zones = Option(System.getenv("GRIDGAME_MEET_ZONES")).map(_.split(",").toSeq).getOrElse(Seq("citadel", "wildwood", "metropolis"))
    val counts = Seq(0, 30, WorldBots.Most)
    zones.foreach(z => counts.foreach(n => play(z, 5, 900, most = n)))
    zones.foreach { z =>
      val took = counts.map(_ => mutable.Buffer[Long]())
      (0 until 3).foreach { round =>
        counts.zipWithIndex.foreach { case (n, k) => took(k) += play(z, 5, 900 + round, most = n).playedNs / 1000000 }
      }
      println(s"$z: five minutes of it with a player out questing took " +
        counts.zip(took).map { case (n, t) => s"${t.mkString(", ")} ms with $n bots" }.mkString("; "))
    }
  }
}
