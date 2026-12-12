package com.gridgame.client.render

import com.gridgame.common.WorldRegistry
import com.gridgame.common.model.{Camp, CharacterDef, Gate, Playable, Position, Region, Tile, WorldData}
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

  @Test def aTexelIsACellUntilTheMapIsTooBigForThat(): Unit = {
    // Today's zones, 790 to 800 across, and every inside: a texel a cell, as they always were
    assertEquals(1, ZoneMaps.scaleFor(800, 800))
    assertEquals(1, ZoneMaps.scaleFor(52, 40))
    assertEquals(1, ZoneMaps.scaleFor(ZoneMaps.MostAcross, ZoneMaps.MostAcross))
    // Past that, the least whole number of cells a side that brings it to that many texels or under
    assertEquals(2, ZoneMaps.scaleFor(ZoneMaps.MostAcross + 1, 600))
    assertEquals(2, ZoneMaps.scaleFor(600, ZoneMaps.MostAcross + 1))
    assertEquals("a zone four times as wide", 2, ZoneMaps.scaleFor(2960, 2950))
    assertEquals(2, ZoneMaps.scaleFor(2 * ZoneMaps.MostAcross, 2 * ZoneMaps.MostAcross))
    assertEquals(3, ZoneMaps.scaleFor(2 * ZoneMaps.MostAcross + 1, 100))
    assertEquals(3, ZoneMaps.scaleFor(3200, 3200))
    for (across <- Seq(1537, 2000, 2960, 3072, 3200, 4096, 6400)) {
      val scale = ZoneMaps.scaleFor(across, across)
      assertTrue(s"$across: no more than ${ZoneMaps.MostAcross} texels", (across + scale - 1) / scale <= ZoneMaps.MostAcross)
      assertTrue(s"$across: and no fewer than it need be", (across + scale - 2) / (scale - 1) > ZoneMaps.MostAcross)
    }
    // ...and a map made that wide is painted so by itself
    val wide = new WorldData("wide", ZoneMaps.MostAcross + 4, 20, Array.fill[Tile](20, ZoneMaps.MostAcross + 4)(Tile.Sand),
      Seq(new Position(1, 1)), regions = Seq(Region("Town", "sky", 10, 10, 4)))
    val p = ZoneMaps.paint(wide, TerrainTables.of(wide))
    assertEquals(2, p.scale)
    // (770 texels across and 10 down, each rounded up to four)
    assertEquals(((((ZoneMaps.MostAcross + 4) / 2) + 3) & ~3, 12), (p.texW, p.texH))
    assertEquals(1, ZoneMaps.paint(zone(), TerrainTables.of(zone())).scale)
  }

  /** What a picture a texel a cell comes to with `s` cells a side to a texel, texel (tx, ty) of it: the
    * cells' colours weighted by their alpha, their alpha's mean over the whole square (a cell of it past
    * the map's edge a clear one). Worked out the long way, for the painter's to be held to. */
  private def blended(p: ZoneMapPicture, s: Int, tx: Int, ty: Int): Int = {
    val cells = for (y <- ty * s until Math.min(p.h, ty * s + s); x <- tx * s until Math.min(p.w, tx * s + s)) yield p.argb(x, y)
    val sumA = cells.map(a).sum
    def channel(shift: Int): Int = {
      val vs = cells.map(c => (c >> shift) & 0xFF)
      if (sumA == 0) (vs.sum + cells.size / 2) / cells.size
      else (vs.zip(cells.map(a)).map { case (v, al) => v * al }.sum + sumA / 2) / sumA
    }
    (((sumA + s * s / 2) / (s * s)) << 24) | (channel(16) << 16) | (channel(8) << 8) | channel(0)
  }

  @Test def aBigMapsTexelIsTheBlendOfItsCells(): Unit = {
    val world = zone()
    val tables = TerrainTables.of(world)
    val whole = ZoneMaps.paint(world, tables, 1)
    assertEquals(1, whole.scale)
    for (s <- Seq(2, 3, 4)) {
      val p = ZoneMaps.paint(world, tables, s)
      assertEquals(s, p.scale)
      assertEquals((W, H), (p.w, p.h))
      val cw = (W + s - 1) / s; val ch = (H + s - 1) / s
      assertEquals(((cw + 3) & ~3, (ch + 3) & ~3), (p.texW, p.texH))
      var mixed = 0
      for (ty <- 0 until ch; tx <- 0 until cw) {
        val want = blended(whole, s, tx, ty)
        // (a cell is asked for by where it is on the map, whatever the picture's scale)
        assertEquals(f"$s cells a texel, texel ($tx,$ty): $want%08x", want, p.argb(tx * s, ty * s))
        assertEquals(p.argb(tx * s, ty * s), p.argb(Math.min(W - 1, tx * s + s - 1), Math.min(H - 1, ty * s + s - 1)))
        val cells = for (y <- ty * s until Math.min(H, ty * s + s); x <- tx * s until Math.min(W, tx * s + s)) yield whole.argb(x, y)
        if (cells.distinct.size > 1 && cells.map(a).distinct.size > 1) mixed += 1
      }
      // (texels over the border of the apron and over the rock's edge are of cells of several colours and
      // alphas: what a blend that didn't weigh colour by alpha would get wrong)
      if (s == 3) assertTrue(s"texels of unlike cells: $mixed", mixed > 20)
      // The map's far corner in the texture: its cells over the texels they take, not the texture's edge
      assertEquals(W.toFloat / (s * p.texW), p.u1, 1e-6f)
      assertEquals(H.toFloat / (s * p.texH), p.v1, 1e-6f)
      // past the map's texels, clear, and halved as ever
      for (y <- 0 until p.texH; x <- 0 until p.texW if x >= cw || y >= ch)
        assertEquals(s"texel ($x,$y) clear", 0, p.levels(0)((y * p.texW + x) * 4 + 3))
      for (l <- 0 to ZoneMaps.MipLevels) assertEquals((p.texW >> l) * (p.texH >> l) * 4, p.levels(l).length)
    }
    // Two cells a texel is the first halving of a texel a cell: a zone's picture at that scale is what the
    // GPU was already filtering the whole one through
    val half = ZoneMaps.paint(world, tables, 2)
    for (ty <- 0 until H / 2; tx <- 0 until W / 2; c <- 0 until 4)
      assertEquals(whole.levels(1)((ty * (whole.texW / 2) + tx) * 4 + c), half.levels(0)((ty * half.texW + tx) * 4 + c))
    // ...and a square over the map's edge is part clear: a column of one of three is a third there
    val odd = new WorldData("odd", 37, 22, Array.fill[Tile](22, 37)(Tile.Sand), Seq(new Position(1, 1)),
      regions = Seq(Region("Town", "sky", 10, 10, 4)))
    val third = ZoneMaps.paint(odd, TerrainTables.of(odd), 3)
    assertEquals((16, 8), (third.texW, third.texH))
    assertEquals(255, a(third.argb(33, 3)))
    assertEquals("the last column: one cell of the square's three across", 85, a(third.argb(36, 3)))
    assertEquals("the last row: one of three down", 85, a(third.argb(3, 21)))
    assertEquals(third.argb(33, 3) & 0xFFFFFF, third.argb(36, 3) & 0xFFFFFF)
    assertEquals(37f / 48f, third.u1, 1e-6f)
    assertEquals(22f / 24f, third.v1, 1e-6f)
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

  @Test def whatTheCardMarksIsFoundWithTheMapByWhoeverLoadsIt(): Unit = {
    // A zone with two camps (a mob the roster has, and one it hasn't), a shop's door and a gate out
    val mob = CharacterDef.mobs.head
    val base = zone()
    val world = new WorldData("zone", W, H, base.tiles, base.spawnPoints, regions = base.regions,
      gates = base.gates :+ Gate("shop", "citadel_shop", "out", 58, 22, 1, 1, 58, 24, door = true), play = base.play,
      camps = Seq(Camp(30, 40, 4, mob.id.name, 3), Camp(45, 15, 4, "nobody_at_all", 2)))
    // Nothing of it worked out until the map is made ready to draw (the loaders' thread's, for a zone ahead of a
    // gate), and then all of it, so a world's first frame reads it and makes nothing
    assertFalse(ZoneMaps.marksReady(world))
    assertFalse(DoorPlates.ready(world))
    TerrainTables.prepare(world)
    assertTrue("the card's marks, with the map", ZoneMaps.marksReady(world))
    assertTrue("the doors' plates, with the map", DoorPlates.ready(world))
    val marks = ZoneMaps.marksOf(world)
    assertSame("kept by the map", marks, ZoneMaps.marksOf(world))
    assertSame(DoorPlates.of(world), DoorPlates.of(world))
    // ...and what the card used to work out in that frame: the gate out and its side, the door and its kind,
    // the town, each camp's mob
    assertEquals(Seq("west"), marks.gates.map(_.name).toSeq)
    assertEquals(Seq(0), marks.gateIndex.toSeq)
    assertEquals(Seq(ZoneMapLayout.sideOf(world, world.gates.head)), marks.gateSide.toSeq)
    assertEquals(Seq(ZoneMapMarks.Shop), marks.doorKind.toSeq)
    assertEquals(Seq("Town"), marks.townNames.toSeq)
    assertEquals(Seq(mob.id.id, 0.toByte), marks.campMob.toSeq)
    assertEquals(Seq(30, 45), marks.campX.toSeq)
    assertEquals(Seq(WorldRegistry.mmoZoneTitle("citadel_shop")), DoorPlates.of(world).names.toSeq)
  }

  @Test def aPictureGoesToTheGpuABandAtATimeEveryRowOfEveryLevelOnce(): Unit = {
    // A zone four times as wide's picture (2,960 cells at two a texel: 1,480 texels a side) and a building's
    // inside's
    for ((texW, texH) <- Seq((1480, 1480), (52, 40), (800, 800))) {
      val levels = Array.tabulate(ZoneMaps.MipLevels + 1)(l => new Array[Byte]((texW >> l) * (texH >> l) * 4))
      val p = new ZoneMapPicture(texW, texH, texW, texH, levels)
      for (budget <- Seq(ZoneMaps.BandBytes, 1, 100000)) {
        val b = ZoneMaps.bands(p, budget)
        assertEquals(0, b.length % 3)
        var level = 0; var next = 0
        var i = 0
        while (i < b.length) {
          val (l, y, rows) = (b(i), b(i + 1), b(i + 2))
          if (l != level) { assertEquals(s"$texW: every row of level $level", texH >> level, next); assertEquals(level + 1, l); level = l; next = 0 }
          assertEquals(s"$texW: level $l's rows in order, each once", next, y)
          assertTrue("a band of rows", rows >= 1)
          assertTrue(s"$texW: no band over $budget bytes but a row", rows == 1 || rows * (texW >> l) * 4 <= budget)
          next = y + rows
          i += 3
        }
        assertEquals("every level", ZoneMaps.MipLevels, level)
        assertEquals(texH >> level, next)
      }
    }
    // A zone four times as wide goes in a dozen frames or so, never in one
    val big = new ZoneMapPicture(2960, 2960, 1480, 1480, Array.tabulate(3)(l => new Array[Byte]((1480 >> l) * (1480 >> l) * 4)), 2)
    val n = ZoneMaps.bands(big, ZoneMaps.BandBytes).length / 3
    assertTrue(s"$n bands", n >= 8 && n <= 20)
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
