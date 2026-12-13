package com.gridgame.common.model

import org.junit.Assert._
import org.junit.Test

/** Terrain queries and where players are put down. */
class WorldDataTest {
  @Test def offTheMapIsWall(): Unit = {
    val w = WorldData.createEmpty(10, 10)
    assertEquals(Tile.Wall, w.getTile(-1, 0))
    assertEquals(Tile.Wall, w.getTile(10, 5))
    assertFalse(w.isWalkable(5, -1))
    assertFalse("setTile off the map changes nothing", w.setTile(10, 10, Tile.Grass))
  }

  @Test def aDiagonalStepGoesBetweenOpenCellsOnly(): Unit = {
    val w = WorldData.createEmpty(20, 20)
    assertTrue("in the open", w.canStep(10, 10, 1, 1))
    w.setTile(11, 10, Tile.Wall)
    assertFalse("past a wall's corner", w.canStep(10, 10, 1, 1))
    assertFalse("the same corner from the other side", w.canStep(11, 11, -1, -1))
    assertTrue("a straight step beside it", w.canStep(10, 10, 0, 1))
    assertTrue("a diagonal the other way", w.canStep(10, 10, -1, 1))
    w.setTile(10, 11, Tile.Rock)
    assertFalse("between two blocks touching at a corner", w.canStep(11, 11, -1, -1))
    assertFalse("onto a wall", w.canStep(10, 10, 1, 0))
    assertTrue("a straight step passes no corner", w.cornersOpen(10, 10, 1, 0))
  }

  @Test def spawnsAreKeptApartWhenTheMapAllows(): Unit = {
    val w = new WorldData("w", 120, 120, Array.fill(120, 120)(Tile.Grass: Tile),
      Seq(new Position(10, 10), new Position(12, 10), new Position(100, 100)))
    for (_ <- 0 until 50) {
      val sp = w.getValidSpawnPoint(Set((10, 10)))
      assertEquals("the only spawn point far enough from (10, 10)", new Position(100, 100), sp)
    }
  }

  /** Where a life may begin on `w` with no spawn point that will do, worked out the long way, every cell looked
    * at (as `getValidSpawnPoint` did until 2026-12-11): the cells anyone can walk on that `accept` allows, fifty
    * cells from everyone, or on a map with none that far, twenty-five, twelve, five, one. */
  private def placesTheLongWay(w: WorldData, taken: Set[(Int, Int)], accept: (Int, Int) => Boolean): Set[(Int, Int)] = {
    def apart(d: Int) = (for (y <- 0 until w.height; x <- 0 until w.width
      if w.isWalkable(x, y) && accept(x, y) && taken.forall { case (ox, oy) => Math.sqrt((x - ox).toDouble * (x - ox) + (y - oy).toDouble * (y - oy)) >= d })
      yield (x, y)).toSet
    Seq(50, 25, 12, 5, 1).iterator.map(apart).find(_.nonEmpty).getOrElse(Set.empty)
  }

  @Test def withNoSpawnPointThatWillDoALifeBeginsWhereItAlwaysCould(): Unit = {
    // Cells drawn at random, and every cell looked at only where few will do: the same places as looking at
    // every cell every time gave, on maps open and cluttered, crowded and not, the whole map or a half of it
    val rnd = new scala.util.Random(3)
    var crowded = 0
    for (round <- 1 to 150) {
      val side = 20 + rnd.nextInt(120)
      val tiles = Array.fill[Tile](side, side)(Tile.Grass)
      val walls = rnd.nextInt(4) match { case 0 => 0.0; case 1 => 0.2; case 2 => 0.6; case _ => 0.97 }
      for (y <- 0 until side; x <- 0 until side if rnd.nextDouble() < walls) tiles(y)(x) = Tile.Wall
      // (Its one spawn point taken, so none will do)
      val w = new WorldData("w", side, side, tiles, Seq(new Position(side / 2, side / 2)))
      w.setTile(side / 2, side / 2, Tile.Grass)
      val taken = (Seq((side / 2, side / 2)) ++ Seq.fill(rnd.nextInt(12))((rnd.nextInt(side), rnd.nextInt(side)))).toSet
      val half: (Int, Int) => Boolean = if (rnd.nextBoolean()) (_, _) => true else (x, _) => x < side / 2
      val places = placesTheLongWay(w, taken, half)
      if (places.nonEmpty) {
        if (places.size * 20 < side * side) crowded += 1
        for (_ <- 0 until 8) {
          val p = w.getValidSpawnPoint(taken, half)
          assertTrue(s"round $round: (${p.getX},${p.getY}) on a map of $side, $walls walls, ${taken.size} taken, of ${places.size} places",
            places((p.getX, p.getY)))
        }
        // Few places: every one of them is somewhere a life begins
        if (places.size <= 3) {
          val got = (0 until 200).map(_ => w.getValidSpawnPoint(taken, half)).map(p => (p.getX, p.getY)).toSet
          assertEquals(s"round $round: each of its ${places.size} places", places, got)
        }
      }
    }
    assertTrue(s"maps where few cells will do among them: $crowded", crowded > 20)
  }

  @Test def aLifeBeginningOffTheSpawnPointsLooksAtNoMoreOfABigMapThanItNeeds(): Unit = {
    // A zone four times as wide is nine million cells: every one was looked at, and a Position made for each
    // that would do, whenever no spawn point would. Now a few cells are drawn
    val side = 1500
    val w = openWorld(side, side, new Position(100, 100))
    val taken = Set((100, 100), (700, 700))
    val mx = java.lang.management.ManagementFactory.getThreadMXBean.asInstanceOf[com.sun.management.ThreadMXBean]
    val me = Thread.currentThread().getId
    for (_ <- 0 until 20) w.getValidSpawnPoint(taken)
    val before = mx.getThreadAllocatedBytes(me)
    val began = System.nanoTime()
    val places = (0 until 200).map(_ => w.getValidSpawnPoint(taken))
    val tookMs = (System.nanoTime() - began) / 1000000L
    val each = (mx.getThreadAllocatedBytes(me) - before) / 200
    places.foreach(p => assertTrue(s"fifty cells from everyone: $p",
      taken.forall { case (x, y) => Math.hypot(p.getX - x, p.getY - y) >= 50 }))
    assertTrue("anywhere on it, not the same few cells", places.map(p => (p.getX / 300, p.getY / 300)).toSet.size > 10)
    assertTrue(s"$each bytes a place: a Position for every open cell of it was 36 MB", each < 4096)
    // (Two hundred of them in a millisecond or so; every cell of it looked at for each, some seconds)
    assertTrue(s"two hundred places in $tookMs ms: no walk over the map for one", tookMs < 1000)
  }

  @Test def aMapCountsItsGroundThatCanBeWalkedOn(): Unit = {
    val tiles = Array.fill[Tile](30, 40)(Tile.Grass)
    for (x <- 0 until 40) tiles(0)(x) = Tile.Wall
    for (y <- 0 until 30) tiles(y)(5) = Tile.Water
    assertEquals(40 * 30 - 40 - 29, new WorldData("w", 40, 30, tiles, Nil).walkableCells)
    // A zone's apron is no ground of its own
    val zone = new WorldData("z", 40, 30, tiles.map(_.clone()), Nil, play = Playable(10, 10, 20, 15))
    assertEquals(20 * 15, zone.walkableCells)
    assertEquals(40 * 30, WorldData.createEmpty(40, 30).walkableCells)
  }

  private def openWorld(w: Int, h: Int, spawns: Position*): WorldData =
    new WorldData("w", w, h, Array.fill(h, w)(Tile.Grass: Tile), spawns)

  @Test def aSpawnPointFiftyCellsFromEveryoneIsFarEnoughAndOneNearerIsNot(): Unit = {
    // As the crow flies, from each of them: fifty exactly will do
    val taken = Set((100, 100))
    for ((x, y) <- Seq((150, 100), (50, 100), (100, 150), (100, 50), (130, 140), (70, 60), (60, 130))) {
      val w = openWorld(200, 200, new Position(x, y))
      for (_ <- 0 until 5) assertEquals(s"($x, $y), fifty from (100, 100)", new Position(x, y), w.getValidSpawnPoint(taken))
    }
    for ((x, y) <- Seq((149, 100), (51, 100), (100, 149), (100, 51), (130, 139), (135, 135), (100, 100), (101, 100))) {
      val w = openWorld(200, 200, new Position(x, y))
      for (_ <- 0 until 5) {
        val sp = w.getValidSpawnPoint(taken)
        assertNotEquals(s"($x, $y), nearer than fifty", new Position(x, y), sp)
        assertTrue(s"somewhere fifty off instead: $sp", Math.hypot(sp.getX - 100, sp.getY - 100) >= 50)
      }
    }
    // From every one of them, not from the nearest alone or the first
    val w = openWorld(200, 200, new Position(100, 100))
    for (_ <- 0 until 20) {
      val sp = w.getValidSpawnPoint(Set((20, 20), (180, 180), (100, 110)))
      assertTrue(s"fifty from all three: $sp", Seq((20, 20), (180, 180), (100, 110)).forall { case (ox, oy) =>
        Math.hypot(sp.getX - ox, sp.getY - oy) >= 50 })
    }
  }

  @Test def onAMapTooSmallForFiftyASpawnIsAsFarAsTheMapAllows(): Unit = {
    // Half of it, then a quarter, then five cells, then one: the furthest of those there is room for
    def nearest(side: Int, taken: Set[(Int, Int)]): Double = (0 until 30).map { _ =>
      val sp = openWorld(side, side).getValidSpawnPoint(taken)
      taken.map { case (ox, oy) => Math.hypot(sp.getX - ox, sp.getY - oy) }.min
    }.min
    // (Its corners and its middle taken, nowhere on 60x60 is fifty from them all)
    assertTrue("room for twenty-five", nearest(60, Set((0, 0), (59, 0), (0, 59), (59, 59), (30, 30))) >= 25)
    assertTrue("for twelve", nearest(24, Set((0, 0), (23, 23))) >= 12)
    assertTrue("for five", nearest(10, Set((0, 0), (9, 9))) >= 5)
    assertTrue("for one", nearest(3, Set((0, 0), (2, 2), (0, 2), (2, 0))) >= 1)
  }

  @Test def aHalfWithNowhereToStandFallsBackToTheWholeMapAndAMapWithNowhereToItsMiddle(): Unit = {
    val w = WorldData.createEmpty(20, 20)
    for (x <- 0 until 10; y <- 0 until 20) w.setTile(x, y, Tile.Wall)
    for (_ <- 0 until 10) {
      val sp = w.getValidSpawnPoint(Set.empty, (x, _) => x < 10)
      assertTrue(s"asked for the walled half: $sp", w.isWalkable(sp) && sp.getX >= 10)
    }
    val nowhere = WorldData.createEmpty(20, 30)
    for (x <- 0 until 20; y <- 0 until 30) nowhere.setTile(x, y, Tile.Wall)
    assertEquals(new Position(10, 15), nowhere.getValidSpawnPoint(Set.empty))
    assertEquals(new Position(10, 15), nowhere.getValidSpawnPoint(Set.empty, (x, _) => x < 10))
  }

  @Test def aTileIsSetOnTheMapAndNowhereElse(): Unit = {
    val w = WorldData.createEmpty(6, 4)
    for ((x, y) <- Seq((0, 0), (5, 0), (0, 3), (5, 3), (2, 1))) {
      assertTrue(s"($x, $y)", w.setTile(x, y, Tile.Water))
      assertEquals(Tile.Water, w.getTile(x, y))
    }
    for ((x, y) <- Seq((-1, 0), (6, 0), (0, -1), (0, 4), (6, 4), (-1, -1)))
      assertFalse(s"($x, $y) is off it", w.setTile(x, y, Tile.Water))
    assertEquals("five cells changed and no other", 5, (for (x <- 0 until 6; y <- 0 until 4 if w.getTile(x, y) == Tile.Water) yield 1).size)
  }

  @Test def aMapCountsTheTilesChangedInItAndSaysWhich(): Unit = {
    // Whoever keeps something worked out of the tiles up to date asks the map how many have changed and which
    // (the client's ground tables, once a frame): every change through setTile, in order, a cell each
    val w = WorldData.createEmpty(40, 30)
    assertEquals(0, w.tileChanges)
    assertEquals("none yet", -1, w.tileChange(0))
    w.setTile(3, 4, Tile.Fence)
    w.setTile(39, 29, Tile.Wall)
    w.setTile(3, 4, Tile.Grass)
    assertEquals(3, w.tileChanges)
    assertEquals(Seq(4 * 40 + 3, 29 * 40 + 39, 4 * 40 + 3), (0 until 3).map(w.tileChange))
    assertEquals("not made yet", -1, w.tileChange(3))
    assertEquals(-1, w.tileChange(-1))
    // Off the map, nothing changed
    assertFalse(w.setTile(40, 0, Tile.Wall))
    assertEquals(3, w.tileChanges)
    // Only the newest are kept by cell: an older one is said to be gone, never answered with another's cell
    for (i <- 0 until WorldData.ChangesKept) w.setTile(i % 40, (i / 40) % 30, Tile.Sand)
    assertEquals(3 + WorldData.ChangesKept, w.tileChanges)
    assertEquals("the oldest three are no longer kept", Seq(-1, -1, -1), (0 until 3).map(w.tileChange))
    assertEquals("the oldest kept", 0, w.tileChange(3))
    assertEquals(1, w.tileChange(4))
    val last = WorldData.ChangesKept - 1
    assertEquals("the newest", ((last / 40) % 30) * 40 + last % 40, w.tileChange(3 + last))
    assertEquals(0, WorldData.ChangesKept & (WorldData.ChangesKept - 1))
    // ...and its tiles as ids, a byte a cell
    val ids = w.tileIds()
    assertEquals(40 * 30, ids.length)
    for (y <- 0 until 30; x <- 0 until 40) assertEquals(w.getTile(x, y).id, ids(y * 40 + x) & 0xFF)
  }

  @Test def aSpawnIsAlwaysOpenGround(): Unit = {
    val tiles = Array.fill(20, 20)(Tile.Wall: Tile)
    tiles(7)(3) = Tile.Grass
    val w = new WorldData("w", 20, 20, tiles, Seq(new Position(0, 0))) // the spawn point is in a wall
    for (_ <- 0 until 20) assertEquals(new Position(3, 7), w.getValidSpawnPoint())
  }

  @Test def aCrowdedSmallMapStillFindsSpawns(): Unit = {
    val w = WorldData.createEmpty(8, 8)
    val occupied = (for (x <- 0 until 8; y <- 0 until 8 if (x + y) % 3 != 0) yield (x, y)).toSet
    val sp = w.getValidSpawnPoint(occupied)
    assertTrue(w.isWalkable(sp))
    assertFalse("not on someone", occupied.contains((sp.getX, sp.getY)))
  }

  @Test def tilesLookUpByIdAndName(): Unit = {
    Tile.all.foreach { t =>
      assertEquals(t, Tile.fromId(t.id))
      assertEquals(t, Tile.fromName(t.name))
    }
    assertEquals(164, Tile.all.map(_.id).distinct.size)
    assertFalse(Tile.Fence.walkable)
  }

  @Test def directionsFollowMovement(): Unit = {
    assertEquals(Direction.Up, Direction.fromMovement(0, -1))
    assertEquals(Direction.Down, Direction.fromMovement(0, 1))
    assertEquals(Direction.Left, Direction.fromMovement(-1, 0))
    assertEquals(Direction.Right, Direction.fromMovement(1, 0))
    Seq(Direction.Down, Direction.Up, Direction.Left, Direction.Right).foreach(d => assertEquals(d, Direction.fromId(d.id)))
  }

  @Test def itemTypesLookUpById(): Unit = {
    ItemType.all.foreach(t => assertEquals(t, ItemType.fromId(t.id)))
    assertEquals(ItemType.all.toSet, ItemType.spawnable.toSet)
  }
}
