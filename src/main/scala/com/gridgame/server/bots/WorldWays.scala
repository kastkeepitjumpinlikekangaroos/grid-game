package com.gridgame.server.bots

import com.gridgame.common.model._

/**
 * The long ways across a zone of the MMO's world, for its own bots (WorldBots): from every cell of the
 * zone's ground, the step toward one cell of it (its source: a spot in its town, or a gate's arrival),
 * found once, breadth first over the whole of the ground (a step to any of the eight cells round one, a
 * diagonal only between open cells, as anyone steps, and never onto a gate's pad); and the way between
 * two cells by it: from each, step by step toward the source until the two ways meet, then out along the
 * other. Between the source and anywhere that is the shortest way there is; between two cells whose ways
 * to the source run apart until near it (two points out in open country, both far from it) it goes the
 * long way round, which is why WorldBots finds a short way by a search of its own, has a table from each
 * gate its bots leave by, and takes the shortest of the tables it has.
 *
 * A cell's step is the one the search first reached it by, the same every time, so two ways that come
 * to one cell go on as one from there: which is what lets the meeting be found from the source's end of
 * the two. A cell the source can't be walked to from is no part of it (`reaches`): a bot goes nowhere it
 * couldn't walk back from.
 *
 * The table is the map's size, a byte a cell (640KB for a zone 800 cells a side, 9MB for one of 2,960), and
 * is only read once it is made; the scratch a way is found with is the mobs' clock's alone, which runs the
 * bots. **Making one is a walk over all the zone's ground**, 14ms for a zone 800 cells a side and a
 * quarter of a second for one four times as wide: never on the mobs' clock, which is due every 10ms and
 * runs everything in the zone that walks, but on a thread of the process's own for it (`WorldWays.Thread`,
 * through a `Pending`: WorldBots asks whether each is made yet and does without until it is).
 */
private[bots] final class WorldWays(world: WorldData, val fromX: Int, val fromY: Int) {
  private val w = world.width
  private val h = world.height
  // The step (an index into StepX/StepY) from each cell toward the source; Unreached for a cell nobody
  // gets to from it, Source at the source itself
  private val toward = new Array[Byte](w * h)
  /** How many cells the table reaches: the zone's ground that can be walked to from its source. */
  val reached: Int = build()

  // A way toward the source from each end, cell by cell (the clock's alone)
  private var downA = new Array[Int](1024)
  private var downB = new Array[Int](1024)

  private def build(): Int = {
    java.util.Arrays.fill(toward, WorldWays.Unreached)
    // The cells that can be stood on, a gate's pad none of them: looked up once each here, where the
    // search would ask each of them up to eleven times
    val open = new Array[Boolean](w * h)
    var y = 0
    while (y < h) {
      var x = 0
      while (x < w) { open(y * w + x) = world.isWalkable(x, y); x += 1 }
      y += 1
    }
    world.gates.foreach { g =>
      var py = g.padY
      while (py < g.padY + g.padHeight) {
        var px = g.padX
        while (px < g.padX + g.padWidth) { if (px >= 0 && py >= 0 && px < w && py < h) open(py * w + px) = false; px += 1 }
        py += 1
      }
    }
    if (fromX < 0 || fromY < 0 || fromX >= w || fromY >= h || !open(fromY * w + fromX)) return 0
    val queue = new Array[Int](w * h)
    var head = 0
    var tail = 0
    val start = fromY * w + fromX
    toward(start) = WorldWays.Source
    queue(tail) = start
    tail += 1
    while (head < tail) {
      val c = queue(head)
      head += 1
      val cx = c % w
      val cy = c / w
      var k = 0
      while (k < 8) {
        val nx = cx + WorldWays.StepX(k)
        val ny = cy + WorldWays.StepY(k)
        if (nx >= 0 && ny >= 0 && nx < w && ny < h) {
          val n = ny * w + nx
          // A diagonal only between two open cells (WorldData.cornersOpen)
          if (toward(n) == WorldWays.Unreached && open(n) && (k < 4 || (open(cy * w + nx) && open(ny * w + cx)))) {
            toward(n) = WorldWays.Back(k)
            queue(tail) = n
            tail += 1
          }
        }
        k += 1
      }
    }
    tail
  }

  /** Can the source be walked to from (x, y)? */
  def reaches(x: Int, y: Int): Boolean = x >= 0 && y >= 0 && x < w && y < h && toward(y * w + x) != WorldWays.Unreached

  /** How long the way from (x, y) to the source is on foot, in a walker's intervals (a step straight across
    * the screen two, as anyone takes it: Movement.intervalsFor); -1 from somewhere the source can't be
    * walked to from. Allocates nothing. */
  def walk(x: Int, y: Int): Int = {
    if (!reaches(x, y)) return -1
    var c = y * w + x
    var n = 0
    var k = toward(c)
    while (k != WorldWays.Source && k != WorldWays.Unreached) {
      n += Movement.intervalsFor(WorldWays.StepX(k), WorldWays.StepY(k))
      c += WorldWays.StepY(k) * w + WorldWays.StepX(k)
      k = toward(c)
    }
    n
  }

  /** The way from cell `c` toward the source into `into`, `c` itself first: the array (grown if it had
    * to be) and its length. */
  private def descend(c0: Int, into: Array[Int]): (Array[Int], Int) = {
    var out = into
    var n = 0
    var c = c0
    var going = true
    while (going) {
      if (n == out.length) out = java.util.Arrays.copyOf(out, n * 2)
      out(n) = c
      n += 1
      val k = toward(c)
      if (k == WorldWays.Source || k == WorldWays.Unreached) going = false
      else c += WorldWays.StepY(k) * w + WorldWays.StepX(k)
    }
    (out, n)
  }

  /**
   * The way from (sx, sy) to (gx, gy) toward the source, from where the two ways there meet: written into
   * `route` from its first step on (each cell y * 65536 + x, as the towns' searches write theirs), as
   * much of it as fits. Returns how many cells the whole way has (more than were written, when it is
   * longer than `route`): 0 for no way (either end somewhere the source can't be walked to from, or the
   * two the same cell).
   */
  def way(sx: Int, sy: Int, gx: Int, gy: Int, route: Array[Int]): Int = {
    if (!reaches(sx, sy) || !reaches(gx, gy) || (sx == gx && sy == gy)) return 0
    val (a, an) = descend(sy * w + sx, downA)
    downA = a
    val (b, bn) = descend(gy * w + gx, downB)
    downB = b
    // Both end at the source; back from there, while they are one way
    var i = an - 1
    var j = bn - 1
    while (i > 0 && j > 0 && a(i - 1) == b(j - 1)) { i -= 1; j -= 1 }
    // a(i) == b(j) is where they meet: the start's way down to it, then the goal's back up from it
    var n = 0
    var k = 1
    while (k <= i && n < route.length) { route(n) = WorldWays.pack(a(k) % w, a(k) / w); n += 1; k += 1 }
    k = j - 1
    while (k >= 0 && n < route.length) { route(n) = WorldWays.pack(b(k) % w, b(k) / w); n += 1; k -= 1 }
    i + j
  }
}

private[bots] object WorldWays {
  /**
   * A table asked for and not yet made, or made: `get` is it once it is, and null until then (and for good
   * if there is none to make: a world with no region, or whose making threw, which is said). Handed to
   * `on` to make, whatever thread that runs it on; `get` and `done` are anyone's to ask.
   */
  final class Pending(on: java.util.concurrent.Executor, make: () => WorldWays) {
    @volatile private var made: WorldWays = _
    @volatile private var finished = false
    /** Is the making over (with a table or without)? */
    def done: Boolean = finished
    def get: WorldWays = made
    on.execute(() => {
      try made = make()
      catch { case e: Throwable => System.err.println(s"WorldWays: Error: a table of ways could not be made: $e") }
      finally finished = true
    })
  }

  /** The thread a zone's tables are made on, the process's own and a daemon (`world-ways`, gone again half a
    * minute after its last table): one, so zones opened together have theirs made one after another, each
    * zone's bots about it once its own is made, and no table's making is ever beside another's on the cores
    * the zones' ticks run on. */
  val Thread: java.util.concurrent.Executor = {
    val pool = new java.util.concurrent.ThreadPoolExecutor(1, 1, 30L, java.util.concurrent.TimeUnit.SECONDS,
      new java.util.concurrent.LinkedBlockingQueue[Runnable](), (r: Runnable) => {
        val t = new java.lang.Thread(r, "world-ways")
        t.setDaemon(true)
        t
      })
    pool.allowCoreThreadTimeOut(true)
    pool
  }

  /** Made by whoever asks, there and then: a test's, which plays a zone on a clock of its own and wants its
    * bots about it at the first tick. */
  val Caller: java.util.concurrent.Executor = (r: Runnable) => r.run()

  /** A cell the source can't be walked to from, and the source itself. */
  final val Unreached: Byte = 8
  final val Source: Byte = 9
  // The eight steps, the four straight ones first
  final val StepX: Array[Int] = Array(1, -1, 0, 0, 1, 1, -1, -1)
  final val StepY: Array[Int] = Array(0, 0, 1, -1, 1, -1, 1, -1)
  /** The step back the way step `k` came: its index. */
  final val Back: Array[Byte] = Array.tabulate(8) { k =>
    (0 until 8).find(j => StepX(j) == -StepX(k) && StepY(j) == -StepY(k)).get.toByte
  }

  /** A cell of a way as the towns' searches write one (TownWays): y * 65536 + x. */
  def pack(x: Int, y: Int): Int = (y << 16) | x
  def xOf(cell: Int): Int = cell & 0xFFFF
  def yOf(cell: Int): Int = cell >>> 16

  /**
   * The ways of a zone from its town: from the spawn point of its town nearest the town's middle, where
   * its players come back to life, so every cell reached is somewhere they can walk to. Null for a world
   * with no region.
   */
  def ofTown(world: WorldData): WorldWays = {
    val town = world.regions.headOption.orNull
    if (town == null) return null
    val inTown = world.spawnPoints.filter(p => town.contains(p.getX, p.getY) && world.isWalkable(p.getX, p.getY))
    val from = if (inTown.nonEmpty) inTown.minBy(p => Math.hypot(p.getX - town.x, p.getY - town.y)) else {
      val any = world.spawnPoints.filter(p => world.isWalkable(p.getX, p.getY))
      if (any.isEmpty) return null
      any.minBy(p => Math.hypot(p.getX - town.x, p.getY - town.y))
    }
    new WorldWays(world, from.getX, from.getY)
  }
}
