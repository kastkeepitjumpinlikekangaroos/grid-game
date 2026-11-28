package com.gridgame.client.render

import com.gridgame.common.model.{Cliffs, GroundEdges, Position, Tile, WorldData}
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
    assertArrayEquals(GroundEdges.layers(world), t.layers)
    assertTrue("the rock rises", t.levels.exists(l => (l & Cliffs.LevelMask) >= 2))
    for (y <- 0 until t.h; x <- 0 until t.w) {
      val i = y * t.w + x
      assertSame(world.tiles(y)(x), t.tiles(i))
      assertEquals(s"an edge through ($x,$y)", GroundEdges.hasEdge(t.layers, t.w, t.h, x, y), t.edged(i))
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
    assertTrue("the pond has a shore, the road a verge", t.edged.count(identity) > 20)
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
