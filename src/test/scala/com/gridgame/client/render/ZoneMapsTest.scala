package com.gridgame.client.render

import com.gridgame.common.WorldRegistry
import com.gridgame.common.model.{Gate, Playable, Position, Region, Tile, WorldData}
import com.gridgame.common.world.WorldLoader
import org.junit.Assert._
import org.junit.Test

/**
 * The picture a zone's map is drawn from (ZoneMaps; hud/ZoneMapPainter: what Tab holds up in the MMO's
 * world): a texel a cell in its tile's colour, what stands up lit from the top left of the screen and
 * shaded in its lee, the apron darkened and fading out to nothing at the map's edge, the texels past the
 * map clear; made once a map, by whoever loads it, and only for a map of the MMO's world.
 */
class ZoneMapsTest {
  // A zone in small: grass, its own ground 60 x 50 inside an apron 10 cells deep, a block of rock in it, a
  // pond, a town and a gate on its west border
  private val W = 80; private val H = 70; private val Apron = 10
  private def zone(): WorldData = {
    val tiles = Array.fill[Tile](H, W)(Tile.Grass)
    for (y <- 20 to 35; x <- 20 to 40) tiles(y)(x) = Tile.Mountain
    for (y <- 45 to 52; x <- 50 to 60) tiles(y)(x) = Tile.Water
    new WorldData("zone", W, H, tiles, Seq(new Position(15, 15)),
      regions = Seq(Region("Town", "sky", 60, 20, 6, hub = true)),
      gates = Seq(Gate("west", "next", "east", Apron, 30, 6, 7, Apron + 8, 33)),
      play = Playable(Apron, Apron, W - 2 * Apron, H - 2 * Apron))
  }

  private def a(argb: Int): Int = (argb >>> 24) & 0xFF
  private def lum(argb: Int): Int = ((argb >> 16) & 0xFF) + ((argb >> 8) & 0xFF) + (argb & 0xFF)
  private def dimmed(c: Int, by: Float): Int = {
    def ch(v: Int): Int = Math.round(Math.min(1f, v / 255f * by) * 255f)
    0xFF000000 | (ch((c >> 16) & 0xFF) << 16) | (ch((c >> 8) & 0xFF) << 8) | ch(c & 0xFF)
  }

  @Test def eachCellIsItsTilesColourSeenFromAbove(): Unit = {
    val p = ZoneMaps.paint(zone(), TerrainTables.of(zone()))
    assertEquals((W, H), (p.w, p.h))
    // open grass, nothing beside it standing up: the grass's colour, a little under it so the marks stand out
    assertEquals(dimmed(Tile.Grass.color, ZoneMaps.Dim), p.argb(15, 15))
    // a pond in the middle of it: water's, a little further under
    assertEquals(dimmed(Tile.Water.color, ZoneMaps.Dim * ZoneMaps.PoolDim), p.argb(55, 48))
  }

  @Test def whatStandsUpIsLitTowardTheTopLeftAndShadesItsLee(): Unit = {
    val world = zone()
    val p = ZoneMaps.paint(world, TerrainTables.of(world))
    val grass = p.argb(15, 15)
    // The rock's face toward the light (its west edge: up the screen and to the left) is brighter than its top
    // well inside, which is level all round
    val top = p.argb(30, 28)
    assertTrue("the rock's lit face", lum(p.argb(20, 28)) > lum(top))
    // and the ground in its lee, just past its east edge, darker than open grass
    assertTrue("the ground in the rock's lee", lum(p.argb(41, 28)) < lum(grass))
  }

  @Test def theApronIsDarkenedAndFadesOutToTheMapsEdge(): Unit = {
    val world = zone()
    val p = ZoneMaps.paint(world, TerrainTables.of(world))
    // The zone's own ground is opaque to its edge...
    for (x <- Apron until W - Apron) {
      assertEquals(255, a(p.argb(x, Apron)))
      assertEquals(255, a(p.argb(x, H - Apron - 1)))
    }
    // ...and the apron past it darker, and less there the further out, to nothing at the map's edge
    val inside = p.argb(30, Apron + 2)
    var last = 256
    for (y <- Apron - 1 to 0 by -1) {
      val c = p.argb(30, y)
      assertTrue(s"($y) darker than the zone's own grass", lum(c) < lum(inside))
      assertTrue(s"($y) fading out", a(c) < last)
      last = a(c)
    }
    assertTrue("nothing at the edge", a(p.argb(30, 0)) <= 25)
    assertTrue("most of it at the border", a(p.argb(30, Apron - 1)) >= (ZoneMaps.ApronAlpha * 255 * 0.85).toInt)
  }

  @Test def itsTextureIsFourAlignedAndClearPastTheMapWithHalvings(): Unit = {
    val world = new WorldData("odd", 37, 22, Array.fill[Tile](22, 37)(Tile.Sand), Seq(new Position(1, 1)),
      regions = Seq(Region("Town", "sky", 10, 10, 4)))
    val p = ZoneMaps.paint(world, TerrainTables.of(world))
    assertEquals((40, 24), (p.texW, p.texH))
    for (y <- 0 until p.texH; x <- 0 until p.texW if x >= 37 || y >= 22) {
      assertEquals(s"($x,$y) clear", 0, a(p.argb(x, y)))
      // the colour of the map's edge beside it, so filtering brings no dark into the edge
      assertEquals(p.argb(Math.min(x, 36), Math.min(y, 21)) & 0xFFFFFF, p.argb(x, y) & 0xFFFFFF)
    }
    assertEquals(ZoneMaps.MipLevels + 1, p.levels.length)
    for (l <- 0 to ZoneMaps.MipLevels) assertEquals((p.texW >> l) * (p.texH >> l) * 4, p.levels(l).length)
    // a halving of opaque sand is that sand, opaque
    val o = (2 * (p.texW >> 1) + 2) * 4
    assertEquals(p.levels(0)(0) & 0xFF, p.levels(1)(o) & 0xFF)
    assertEquals(255, p.levels(1)(o + 3) & 0xFF)
  }

  @Test def madeOnceAMapByWhoeverLoadsItAndOnlyForTheMmosWorld(): Unit = {
    val world = zone()
    assertFalse(ZoneMaps.ready(world))
    TerrainTables.prepare(world)
    assertTrue("made as the map is made ready to draw", ZoneMaps.ready(world))
    assertSame(ZoneMaps.of(world), ZoneMaps.of(world))
    // A lobby's map has no regions and no gates: no map is held up over it (Tab is its scoreboard)
    val arena = new WorldData("arena", 30, 30, Array.fill[Tile](30, 30)(Tile.Grass), Seq(new Position(1, 1)))
    assertFalse(ZoneMaps.wanted(arena))
    TerrainTables.prepare(arena)
    assertFalse(ZoneMaps.ready(arena))
  }

  @Test def everyZoneAndInsideOfTheWorldHasAMapItsGatesOnItsEdges(): Unit = {
    for (zone <- WorldRegistry.MmoAllZones) {
      val world = WorldLoader.load("worlds/" + WorldRegistry.mmoZoneFile(zone))
      assertTrue(zone, ZoneMaps.wanted(world))
      // every way out of a zone lies on a side of its own ground, for the map's arrow to point out through
      for (g <- world.gates if !g.door) assertTrue(s"$zone ${g.name}", ZoneMapLayout.sideOf(world, g) >= 0)
      // (a building's inside and an adventure's hall are rooms, all their own: no apron)
      if (!WorldRegistry.isMmoBeyondADoor(zone)) {
        val p = ZoneMaps.paint(world, TerrainTables.of(world))
        assertEquals(zone, 255, a(p.argb(world.playX + world.playWidth / 2, world.playY + world.playHeight / 2)))
        // and out to nothing at the map's edge on each side that has an apron (a zone on the world's edge has
        // none past it: its sea is its own)
        val midX = world.playX + world.playWidth / 2; val midY = world.playY + world.playHeight / 2
        if (world.playY > 0) assertTrue(s"$zone: north", a(p.argb(midX, 0)) < 40)
        if (world.playY + world.playHeight < world.height) assertTrue(s"$zone: south", a(p.argb(midX, world.height - 1)) < 40)
        if (world.playX > 0) assertTrue(s"$zone: west", a(p.argb(0, midY)) < 40)
        if (world.playX + world.playWidth < world.width) assertTrue(s"$zone: east", a(p.argb(world.width - 1, midY)) < 40)
        assertTrue(s"$zone has an apron", world.playWidth < world.width || world.playHeight < world.height)
      }
    }
  }
}
