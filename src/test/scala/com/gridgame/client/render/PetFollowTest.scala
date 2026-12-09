package com.gridgame.client.render

import com.gridgame.common.model.{Pet, PetDef, Position, Tile, WorldData}
import org.junit.Assert._
import org.junit.Test

import java.lang.management.ManagementFactory
import java.util.UUID

/**
 * The MMO's pets walked after their owners (design/mmo.md, *Pets*; render/PetFollow), with no window, frame by frame
 * at 60 a second on a clock of the test's own: three walk behind their owner along the way they came (round a wall's
 * corner, never through it), in order, a little apart; their owner still, they gather beside them on open ground,
 * and those that walk sit a while later; too far off, they are put down with a puff; a new one pops in, one let go
 * puffs out; an owner out of sight is forgotten; each goes by its gait; they blink and are happy now and then; their
 * owner down, they wait; and a frame makes nothing.
 */
class PetFollowTest {
  private val Frame = 1f / 60f
  private val FrameMs = 1000L / 60L
  private var now = 1000000L
  private val follow = new PetFollow
  private val me = new UUID(0L, 7L)
  private def by(keys: String*): Array[Byte] = {
    val a = Pet.none
    keys.zipWithIndex.foreach { case (k, i) => a(i) = Pet.all.find(_.key == k).get.id }
    a
  }
  private def petOf(key: String): PetDef = Pet.all.find(_.key == key).get

  /** Open grass, with a wall along x = 20 from y = 0 to 19 (a corner at (20, 19)) unless `walls` says otherwise. */
  private def field(walls: Seq[(Int, Int)] = (0 to 19).map(y => (20, y))): WorldData = {
    val w = WorldData.createEmpty(80, 80)
    for ((x, y) <- walls) w.setTile(x, y, Tile.Wall)
    w
  }

  /** One frame: `id` drawn at (x, y) with `pets`. */
  private def frame(world: WorldData, x: Float, y: Float, pets: Array[Byte], id: UUID = me, alive: Boolean = true): Unit = {
    now += FrameMs
    follow.begin(now)
    follow.owner(id, x, y, alive, pets, world, Frame)
    follow.end()
  }
  private def slots(id: UUID = me): Seq[Int] = (0 until Pet.MostAtOnce).map(follow.slotFor(id, _)).filter(s => s >= 0 && follow.shown(s))
  private def stand(world: WorldData, x: Float, y: Float, pets: Array[Byte], seconds: Double): Unit =
    for (_ <- 0 until (seconds * 60).toInt) frame(world, x, y, pets)

  /** Walk an owner from (x0, y0) to (x1, y1) at `cellsASecond`, a frame at a time; `each` after every frame. */
  private def walk(world: WorldData, x0: Float, y0: Float, x1: Float, y1: Float, pets: Array[Byte], cellsASecond: Float = 9f)
                  (each: (Float, Float) => Unit = (_, _) => ()): Unit = {
    val d = Math.hypot(x1 - x0, y1 - y0).toFloat
    val n = Math.max(1, Math.ceil(d / (cellsASecond * Frame)).toInt)
    for (i <- 1 to n) {
      val x = x0 + (x1 - x0) * i / n; val y = y0 + (y1 - y0) * i / n
      frame(world, x, y, pets)
      each(x, y)
    }
  }

  @Test def threeWalkBehindTheirOwnerAlongTheWayTheyCameAndNeverThroughAWall(): Unit = {
    val w = field()
    val pets = by("corgi", "kitten", "red_panda")
    stand(w, 10f, 10f, pets, 1)
    // Round the wall's corner: south past its end, east under it, north up its far side
    val path = Seq((10f, 10f), (10f, 24f), (30f, 24f), (30f, 8f))
    var frames = 0
    var inOrder = 0
    for (Seq((x0, y0), (x1, y1)) <- path.sliding(2)) walk(w, x0, y0, x1, y1, pets) { (ox, oy) =>
      frames += 1
      val ss = slots()
      assertEquals(3, ss.size)
      for (s <- ss) {
        val (px, py) = (follow.x(s), follow.y(s))
        assertTrue(s"pet $s on open ground at ($px, $py)", w.isTileWalkable(Math.floor(px).toInt, Math.floor(py).toInt))
        assertTrue(s"pet $s near its owner (${Math.hypot(px - ox, py - oy)})", Math.hypot(px - ox, py - oy) < PetFollow.PoofCells)
      }
      // ...each further back than the one before it, once it has had a stride to fall in
      val back = ss.map(s => Math.hypot(follow.x(s) - ox, follow.y(s) - oy))
      if (back(0) < back(1) && back(1) < back(2)) inOrder += 1
    }
    assertTrue(s"in order nearly all the way ($inOrder of $frames frames)", inOrder > frames * 0.9)
    // A little apart, the first a step behind
    val ss = slots()
    val gaps = ss.sliding(2).map { case Seq(a, b) => Math.hypot(follow.x(a) - follow.x(b), follow.y(a) - follow.y(b)) }.toSeq
    assertTrue(s"apart on the way ($gaps)", gaps.forall(g => g > 0.6 && g < 1.6))
    assertTrue("walking", ss.forall(s => follow.pose(s) == PetSprites.StepA || follow.pose(s) == PetSprites.StepB ||
      follow.pose(s) == PetSprites.Happy))
  }

  @Test def stillTheyGatherBesideTheirOwnerOnOpenGroundAndTheyThatWalkSit(): Unit = {
    val w = field()
    val pets = by("corgi", "fennec", "kitten")
    stand(w, 30f, 30f, pets, 0.5)
    walk(w, 30f, 30f, 40f, 30f, pets)()
    stand(w, 40f, 30f, pets, PetFollow.GatherMs / 1000.0 + 1.5)
    val ss = slots()
    val spots = ss.map(s => (follow.x(s), follow.y(s)))
    for ((x, y) <- spots) {
      val d = Math.hypot(x - 40f, y - 30f)
      assertTrue(s"beside them ($d)", d > 0.8 && d < 2.2)
    }
    for (Seq(a, b) <- spots.combinations(2)) assertTrue(s"each a spot of its own: $a $b", Math.hypot(a._1 - b._1, a._2 - b._2) > 0.9)
    // One either side on the screen and one in front: across the screen (x - y) one each way of them
    val across = spots.map { case (x, y) => (x - 40f) - (y - 30f) }
    assertTrue(s"either side ($across)", across.exists(_ < -0.5) && across.exists(_ > 0.5))
    assertTrue("standing", ss.forall(s => !Set(PetSprites.StepA, PetSprites.StepB).contains(follow.pose(s))))
    // ...facing their owner
    for (s <- ss) assertEquals((40f - follow.x(s)) - (30f - follow.y(s)) > 0f, follow.facesRight(s))
    stand(w, 40f, 30f, pets, PetFollow.SitMs / 1000.0)
    assertTrue("sitting by them a while later (happy now and then)",
      ss.forall(s => follow.pose(s) == PetSprites.Sit || follow.pose(s) == PetSprites.Happy))
    // Where a spot beside them is a wall, the next open one
    val walled = field(walls = Seq((39, 31), (41, 29)))
    val q = new UUID(0L, 9L)
    for (_ <- 0 until 120) { now += FrameMs; follow.begin(now); follow.owner(q, 40f, 30f, true, pets, walled, Frame); follow.end() }
    for (s <- slots(q)) assertTrue(s"open ground (${follow.x(s)}, ${follow.y(s)})",
      walled.isTileWalkable(Math.floor(follow.x(s)).toInt, Math.floor(follow.y(s)).toInt))
    assertEquals("three spots", 3, slots(q).map(s => (follow.x(s), follow.y(s))).distinct.size)
    // ...and open ground on the far side of a stall isn't beside them: each spot is reached from them in a straight line
    // over open ground (the first spot's line, down the screen to their left, crosses the stall at (40, 31))
    val stall = field(walls = Seq((40, 31)))
    val r = new UUID(0L, 10L)
    for (_ <- 0 until 120) { now += FrameMs; follow.begin(now); follow.owner(r, 40.5f, 30.5f, true, pets, stall, Frame); follow.end() }
    def straight(x: Float, y: Float): Boolean = (1 to 40).forall { i =>
      val k = i / 40f
      stall.isTileWalkable(Math.floor(40.5f + (x - 40.5f) * k).toInt, Math.floor(30.5f + (y - 30.5f) * k).toInt)
    }
    for (s <- slots(r)) assertTrue(s"reached from them over open ground (${follow.x(s)}, ${follow.y(s)})", straight(follow.x(s), follow.y(s)))
    // ...and none gathers where a stall in front of it, down the screen, would hide it
    val stalls = field(walls = (30 to 50).map(x => (x, 32)))
    val v = new UUID(0L, 14L)
    for (_ <- 0 until 120) { now += FrameMs; follow.begin(now); follow.owner(v, 40.5f, 30.5f, true, pets, stalls, Frame); follow.end() }
    for (s <- slots(v)) {
      val cx = Math.floor(follow.x(s)).toInt; val cy = Math.floor(follow.y(s)).toInt
      assertTrue(s"seen, nothing in front of it (${follow.x(s)}, ${follow.y(s)})",
        stalls.isTileWalkable(cx + 1, cy) && stalls.isTileWalkable(cx, cy + 1) && stalls.isTileWalkable(cx + 1, cy + 1))
    }
  }

  @Test def farOffTheyArePutDownBesideTheirOwnerWithAPuff(): Unit = {
    val w = field()
    val pets = by("corgi", "owlet")
    stand(w, 10f, 40f, pets, 2)
    // Through a gate, a star, back from a death: somewhere else at once
    frame(w, 60f, 60f, pets)
    for (s <- slots()) {
      assertTrue(s"beside them at once (${follow.x(s)}, ${follow.y(s)})", Math.hypot(follow.x(s) - 60f, follow.y(s) - 60f) < 2.5)
      assertEquals("with a puff", FrameMs * 0, follow.puffAge(s))
      assertTrue("grown from small", follow.grown(s) < 0.5f)
    }
    stand(w, 60f, 60f, pets, 1)
    for (s <- slots()) assertEquals(1f, follow.grown(s), 0f)
  }

  @Test def aNewOnePopsInHappyAndOneLetGoPuffsOut(): Unit = {
    val w = field()
    stand(w, 30f, 50f, by("frog"), 2)
    val s0 = follow.slotFor(me, 0)
    assertTrue("seen with its owner: no puff", follow.puffAge(s0) > 500L)
    frame(w, 30f, 50f, by("frog", "lamb"))
    val s1 = follow.slotFor(me, 1)
    assertTrue(follow.shown(s1))
    assertEquals("adopted: a puff", 0L, follow.puffAge(s1))
    assertEquals(PetSprites.Happy, follow.pose(s1))
    assertTrue("a heart going up", follow.heartAge(s1) >= 0L)
    // Its owner's word heard (the client's petAdopted): a puff and joy, once
    stand(w, 30f, 50f, by("frog", "lamb"), 3)
    follow.celebrate(s0)
    assertEquals(0L, follow.puffAge(s0))
    assertEquals(PetSprites.Happy, follow.pose(s0))
    // Let go: gone, with a puff where it stood
    val (x, y) = (follow.x(s1), follow.y(s1))
    frame(w, 30f, 50f, by("frog"))
    assertFalse(follow.shown(s1))
    assertTrue(follow.goneAge(s1) >= 0L)
    assertEquals(x, follow.goneXOf(s1), 0.01f)
    assertTrue(Math.abs(follow.goneYOf(s1) - y) < 1f)
    stand(w, 30f, 50f, by("frog"), 1)
    assertEquals("the puff over", -1L, follow.goneAge(s1))
  }

  @Test def anOwnerOutOfSightIsForgottenAndTheirPetsWithThem(): Unit = {
    val w = field()
    val them = new UUID(0L, 11L)
    now += FrameMs
    follow.begin(now)
    follow.owner(me, 10f, 10f, true, by("corgi"), w, Frame)
    follow.owner(them, 40f, 40f, true, by("ghost", "bot"), w, Frame)
    follow.end()
    assertEquals(2, slots(them).size)
    frame(w, 10f, 10f, by("corgi"))
    assertEquals("out of sight: forgotten", -1, follow.slotFor(them, 0))
    assertEquals(1, slots().size)
    follow.clear()
    assertEquals(-1, follow.slotFor(me, 0))
  }

  @Test def eachGoesByItsGait(): Unit = {
    val w = field()
    val pets = by("corgi", "penguin", "ghost")
    stand(w, 10f, 60f, pets, 2)
    val Seq(trot, waddle, float) = slots()
    assertEquals("a trotter on the ground standing", 0f, follow.z(trot), 0f)
    assertTrue("a floater over it", follow.z(float) > 3f)
    var trotUp = 0f; var lean = 0f; var floatLow = Float.MaxValue
    walk(w, 10f, 60f, 40f, 60f, pets) { (_, _) =>
      trotUp = Math.max(trotUp, follow.z(trot))
      lean = Math.max(lean, Math.abs(follow.leanOf(waddle)))
      floatLow = Math.min(floatLow, follow.z(float))
    }
    assertTrue(s"a trot bounces ($trotUp)", trotUp > 1f)
    assertTrue(s"a waddle leans ($lean)", lean > 0.8f)
    assertTrue(s"a float never touches the ground ($floatLow)", floatLow > 3f)
    stand(w, 40f, 60f, pets, (PetFollow.SitMs + 2000L) / 1000.0)
    assertNotEquals("a floater never sits", PetSprites.Sit, follow.pose(float))
    // A frog hops, high, and is down between hops
    val hops = by("frog")
    val them = new UUID(0L, 12L)
    var high = 0f; var down = 0
    for (i <- 0 until 120) {
      now += FrameMs
      follow.begin(now)
      follow.owner(them, 10f + i * 0.15f, 70f, true, hops, w, Frame)
      follow.end()
      val s = follow.slotFor(them, 0)
      high = Math.max(high, follow.z(s))
      if (i > 30 && follow.z(s) < 0.2f) down += 1
    }
    assertTrue(s"a frog hops high ($high)", high > 3f)
    assertTrue("and lands between hops", down > 5)
    // A flutterer's wings beat standing still
    val flutter = new UUID(0L, 13L)
    val beats = (0 until 60).map { _ =>
      now += FrameMs
      follow.begin(now); follow.owner(flutter, 50f, 50f, true, by("owlet"), w, Frame); follow.end()
      follow.pose(follow.slotFor(flutter, 0))
    }
    assertTrue(s"its wings beat ($beats)", beats.contains(PetSprites.StepA) && beats.contains(PetSprites.StepB))
    assertTrue("over a head's height", follow.z(follow.slotFor(flutter, 0)) > 8f)
  }

  @Test def theyBlinkAndAreHappyNowAndThenEachInItsOwnTime(): Unit = {
    val w = field()
    // (those that float, which never sit: one sitting has no picture of itself blinking, and doesn't)
    val pets = by("ghost", "bot", "lamb")
    stand(w, 30f, 30f, pets, 1)
    val ss = slots()
    val blinks = Array.fill(3)(0)
    val happy = Array.fill(3)(0)
    val wasBlinking = Array.fill(3)(false)
    val firstHappy = Array.fill(3)(-1L)
    for (_ <- 0 until 60 * 60) {
      frame(w, 30f, 30f, pets)
      for ((s, i) <- ss.zipWithIndex) {
        val p = follow.pose(s)
        if (p == PetSprites.Blink && !wasBlinking(i)) blinks(i) += 1
        wasBlinking(i) = p == PetSprites.Blink
        if (follow.heartAge(s) == 0L || (follow.heartAge(s) >= 0L && follow.heartAge(s) < FrameMs)) {
          happy(i) += 1
          if (firstHappy(i) < 0) firstHappy(i) = now
        }
      }
    }
    for (i <- 0 until 3) {
      assertTrue(s"pet $i blinks now and then (${blinks(i)} a minute)", blinks(i) >= 5 && blinks(i) <= 40)
      assertTrue(s"pet $i is happy now and then (${happy(i)} a minute)", happy(i) >= 2 && happy(i) <= 20)
    }
    assertEquals("each in its own time", 3, firstHappy.distinct.length)
  }

  @Test def theirOwnerDownTheyWaitWhereTheyAre(): Unit = {
    val w = field()
    val pets = by("corgi", "ghost")
    stand(w, 30f, 30f, pets, 2)
    val before = slots().map(s => (follow.x(s), follow.y(s)))
    for (_ <- 0 until 120) frame(w, 33f, 33f, pets, alive = false)
    assertEquals("where they were", before, slots().map(s => (follow.x(s), follow.y(s))))
    assertEquals("sitting", PetSprites.Sit, follow.pose(slots().head))
    // Back, far away: beside them with a puff
    frame(w, 60f, 20f, pets)
    for (s <- slots()) assertTrue(Math.hypot(follow.x(s) - 60f, follow.y(s) - 20f) < 2.5)
  }

  private var readPose = 0
  private var readAge = 0L
  private var readGrown = 0f

  @Test def aFrameMakesNothing(): Unit = {
    val w = field()
    val owners = (0 until 20).map(i => new UUID(0L, 100L + i)).toArray
    val pets = by("corgi", "ghost", "frog")
    var t = 0
    def oneFrame(): Unit = {
      t += 1
      now += FrameMs
      follow.begin(now)
      var i = 0
      while (i < owners.length) {
        val k = (t + i * 37) % 600
        follow.owner(owners(i), 10f + i * 3 + (if (k < 300) k else 600 - k) * 0.12f, 20f + (i % 5) * 9, true, pets, w, Frame)
        i += 1
      }
      follow.end()
      var s = 0
      while (s < follow.slots) {
        // (each read into a var: a value discarded at the end of an `if` with no `else` is boxed)
        if (follow.shown(s)) { readPose = follow.pose(s); readAge = follow.heartAge(s); readGrown = follow.grown(s) }
        s += 1
      }
    }
    for (_ <- 0 until 10000) oneFrame()
    val mx = ManagementFactory.getThreadMXBean.asInstanceOf[com.sun.management.ThreadMXBean]
    val thread = Thread.currentThread().getId
    for (_ <- 0 until 2000) mx.getThreadAllocatedBytes(thread)
    var sink = 0L
    def measure(body: => Unit): Long = { val b = mx.getThreadAllocatedBytes(thread); body; mx.getThreadAllocatedBytes(thread) - b }
    val control = measure { for (n <- 0 until 10000) sink += n }
    val bytes = measure { for (_ <- 0 until 10000) oneFrame() }
    // (anything a frame made would be sixteen bytes and more ten thousand times over: a few KB is the JIT's, once)
    assertTrue(s"10,000 frames of twenty owners allocated $bytes bytes (an empty loop $control)", bytes - control < 4096)
  }
}
