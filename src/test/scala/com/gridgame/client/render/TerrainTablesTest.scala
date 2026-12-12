package com.gridgame.client.render

import com.gridgame.common.model.{Cliffs, GroundEdges, Position, Region, Tile, WorldData}
import org.junit.Assert._
import org.junit.Test

/**
 * What the terrain's painters read of a map (TerrainTables): worked out once a map, by whoever asks
 * first, and what the map's own rules say (Cliffs, GroundEdges). The render thread worked them out in
 * its first frame of every map, 60 to 100 ms for a zone of the MMO's world; now whoever loads the map
 * does, and the painters only ask.
 */
class TerrainTablesTest {
  // Grass, with a block of rock wide enough to rise a level, a pond, a prop and a road
  private def map(): WorldData = {
    val w = 40; val h = 30
    val tiles = Array.fill[Tile](h, w)(Tile.Grass)
    for (y <- 4 to 18; x <- 5 to 22) tiles(y)(x) = Tile.Mountain
    for (y <- 20 to 25; x <- 26 to 34) tiles(y)(x) = Tile.Water
    for (x <- 0 until w) tiles(27)(x) = Tile.Path
    tiles(22)(8) = Tile.Tree
    new WorldData("tables", w, h, tiles, Seq(new Position(1, 1)))
  }

  @Test def theyAreWhatTheMapsRulesSay(): Unit = {
    val world = map()
    val t = TerrainTables.of(world)
    assertEquals((40, 30), (t.w, t.h))
    assertArrayEquals(Cliffs.levels(world), t.levels)
    // (a cell's layer is its byte's low bits: the bit over them says an edge passes through it)
    assertArrayEquals(GroundEdges.layers(world), t.layers.map(l => (l & GroundEdges.LayerMask).toByte))
    assertTrue("the rock rises", t.levels.exists(l => (l & Cliffs.LevelMask) >= 2))
    for (y <- 0 until t.h; x <- 0 until t.w) {
      val i = y * t.w + x
      assertEquals(s"an edge through ($x,$y)", GroundEdges.hasEdge(GroundEdges.layers(world), t.w, t.h, x, y), t.edged(i))
      val top = t.levels(i) & Cliffs.LevelMask
      if (top == 0) assertEquals(0, t.whole(i) | t.crowns(i) | t.grounds(i))
      else {
        // its whole top is a level's where the eight cells round it are that rock at that level too
        for (level <- 1 to top) {
          val all = (for (dy <- -1 to 1; dx <- -1 to 1 if dx != 0 || dy != 0) yield (x + dx, y + dy)).forall { case (nx, ny) =>
            nx >= 0 && ny >= 0 && nx < t.w && ny < t.h && (t.levels(ny * t.w + nx) & Cliffs.LevelMask) >= level &&
              (world.tiles(ny)(nx) eq world.tiles(y)(x))
          }
          assertEquals(s"level $level all round ($x,$y)", all, (t.whole(i) & (1 << (level - 1))) != 0)
        }
        val under = if ((t.levels(i) & Cliffs.Edge) != 0) Cliffs.groundUnder(world, x, y) else null
        assertEquals(s"the ground under ($x,$y)", if (under == null) -1 else under.id, TerrainTables.tileIdIn(t.grounds(i)))
        val crown = if ((t.whole(i) & (1 << (top - 1))) != 0) Cliffs.crown(world.tiles(y)(x), top, x, y, world.skyOfGround(x, y)) else null
        assertEquals(s"what stands on ($x,$y)", if (crown == null) -1 else crown.id, TerrainTables.tileIdIn(t.crowns(i)))
      }
    }
    assertTrue("the pond has a shore, the road a verge", (0 until t.w * t.h).count(t.edged) > 20)
    assertTrue("ground shows under the rock's rounded corners", t.grounds.exists(_ != 0))
  }

  @Test def everyTileATableCanKeepIsReadBackAsItself(): Unit = {
    // What stands on a rock's top and the ground under its corner are kept as a tile's id and one more
    // in a byte: ids from 127 on are negative bytes, and were read back as no tile at all (no tile of
    // the nine zones' is past 105; the new zones' start at 106 and pass 127 in the second of them)
    assertEquals("none", -1, TerrainTables.tileIdIn(0.toByte))
    for (id <- 0 to 254) assertEquals(s"tile $id", id, TerrainTables.tileIdIn(TerrainTables.keep(id)))
    for (t <- Tile.all) assertEquals(t.name, t.id, TerrainTables.tileIdIn(TerrainTables.keep(t.id)))
    assertTrue("every tile there is fits", Tile.all.map(_.id).max <= 254)
  }

  @Test def anEdgeIsKeptInABitOverALayersOwn(): Unit = {
    // A cell's layer is six bits of its byte (GroundEdges.Bits), and whether an edge passes through it a bit over them
    assertEquals(0, GroundEdges.LayerMask & TerrainTables.Edged)
    assertTrue("every layer in its six bits", GroundEdges.MostCount - 1 <= GroundEdges.LayerMask)
    assertTrue("and the bit in the byte", TerrainTables.Edged <= 0x80)
  }

  /** The tables' ground against a map made afresh with the tiles as they are now. */
  private def assertGroundIsTheMaps(what: String, world: WorldData, t: TerrainTables): Unit = {
    val fresh = GroundEdges.layers(world)
    for (cy <- 0 until t.h; cx <- 0 until t.w) {
      val i = cy * t.w + cx
      assertEquals(s"$what: the layer of ($cx,$cy)", fresh(i), (t.layers(i) & GroundEdges.LayerMask).toByte)
      assertEquals(s"$what: an edge through ($cx,$cy)", GroundEdges.hasEdge(fresh, t.w, t.h, cx, cy), t.edged(i))
    }
  }

  @Test def aChangedTileIsReadAgainAsAMapMadeWithItWouldBe(): Unit = {
    // The ground's tables are kept up as tiles change under them (a fence put down or gone, in a world told by
    // range a fence put back): the map says which have, and after each the tables are what they would be made as
    val world = map()
    val t = TerrainTables.of(world)
    val rng = new java.util.Random(7)
    val changes = Seq(Tile.Fence, Tile.Water, Tile.Path, Tile.Grass, Tile.Tree, Tile.Sand, Tile.Stone)
    def change(): (Int, Int, Tile) = {
      // (never the rock: nothing of a mass changes while a match is played)
      var x = 0; var y = 0
      while ({ x = rng.nextInt(t.w); y = rng.nextInt(t.h); Cliffs.is(world.tiles(y)(x)) }) {}
      val tile = changes(rng.nextInt(changes.size))
      world.setTile(x, y, tile)
      (x, y, tile)
    }
    for (step <- 0 until 300) {
      // one change a frame, or a few at once, anywhere on the map
      val made = (0 until (if (step % 10 == 9) 7 else 1)).map(_ => change())
      t.keepUp(world)
      assertGroundIsTheMaps(s"step $step, ${made.mkString(" ")}", world, t)
    }
    // Nothing changed: nothing read (the tables are the same bytes), however often it is asked
    val before = t.layers.clone()
    for (_ <- 0 until 1000) t.keepUp(world)
    assertArrayEquals(before, t.layers)
    // More changed between two looks than the map keeps by cell: all of it read again
    for (_ <- 0 until WorldData.ChangesKept + 50) change()
    t.keepUp(world)
    assertGroundIsTheMaps("after more changes than are kept", world, t)
    // ...and a map changed before its tables were made is read as it is, with nothing owed
    val late = map()
    late.setTile(30, 10, Tile.Water)
    late.setTile(31, 10, Tile.Fence)
    val made = TerrainTables.of(late)
    assertGroundIsTheMaps("a map changed before its tables", late, made)
    late.setTile(31, 10, Tile.Grass)
    made.keepUp(late)
    assertGroundIsTheMaps("and after", late, made)
  }

  @Test def keepingUpWithNothingChangedAllocatesNothing(): Unit = {
    // Asked every frame of the map, on the render thread
    val world = map()
    val t = TerrainTables.of(world)
    world.setTile(30, 10, Tile.Fence)
    t.keepUp(world)
    val threads = java.lang.management.ManagementFactory.getThreadMXBean.asInstanceOf[com.sun.management.ThreadMXBean]
    val me = Thread.currentThread.getId
    def allocatedBy(n: Int): Long = {
      val before = threads.getThreadAllocatedBytes(me)
      var i = 0
      while (i < n) { t.keepUp(world); i += 1 }
      threads.getThreadAllocatedBytes(me) - before
    }
    allocatedBy(50000)
    val bytes = allocatedBy(50000)
    assertTrue(s"$bytes bytes over 50,000 frames", bytes < 20000)
  }

  @Test def aMapsTablesAndItsPictureGoWhenTheMapDoes(): Unit = {
    // What is made of a map is held by the map and by nothing else. Kept beside it in a table of weak keys,
    // as it was, the tables and the picture of a zone left through a gate stayed until that table was next
    // looked in: 150 MB of a zone four times as wide, until the next map was loaded
    var world = zone()
    TerrainTables.prepare(world)
    val tables = new java.lang.ref.WeakReference(TerrainTables.of(world))
    val picture = new java.lang.ref.WeakReference(ZoneMaps.of(world))
    assertNotNull(tables.get); assertNotNull(picture.get)
    world = null
    var tries = 0
    while (tries < 20 && (tables.get != null || picture.get != null)) { System.gc(); Thread.sleep(20); tries += 1 }
    assertNull("its tables, with nobody having asked for another map's", tables.get)
    assertNull("its picture", picture.get)
  }

  // A map with a region, so it has a picture to hold up (ZoneMaps.wanted)
  private def zone(): WorldData = {
    val w = 40; val h = 30
    val tiles = Array.fill[Tile](h, w)(Tile.Grass)
    for (y <- 4 to 12; x <- 5 to 16) tiles(y)(x) = Tile.Mountain
    new WorldData("kept", w, h, tiles, Seq(new Position(1, 1)), regions = Seq(Region("Town", "sky", 30, 20, 5, hub = true)))
  }

  @Test def aMapsAreWorkedOutOnce(): Unit = {
    val world = map()
    TerrainTables.prepare(world)
    val t = TerrainTables.of(world)
    assertSame(t, TerrainTables.of(world))
    assertNotSame("another map, though the same to look at, has its own", t, TerrainTables.of(map()))
  }

  @Test def preparedOnAnotherThreadTheRenderThreadWaitsForThemAndWorksOutNone(): Unit = {
    val world = map()
    val seen = new java.util.concurrent.ConcurrentLinkedQueue[TerrainTables]()
    val threads = (1 to 4).map(_ => new Thread(() => { seen.add(TerrainTables.of(world)); () }))
    threads.foreach(_.start())
    threads.foreach(_.join(10000))
    assertEquals(4, seen.size)
    val first = seen.peek()
    seen.forEach(t => assertSame(first, t))
  }
}
