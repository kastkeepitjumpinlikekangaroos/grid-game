package com.gridgame.common.model

import com.gridgame.common.Constants
import org.junit.Assert._
import org.junit.Test

import java.io.File
import javax.imageio.ImageIO

/**
 * The rock that stands in masses (Cliffs): which tiles it is, how a mass rises in levels toward its
 * middle, which piece each quarter of a cell is, what lies under a mass's edge and stands on its
 * top, and that the pieces scripts/cliff_art.py draws into the tile atlas are the ones the game
 * asks for, at the heights it lifts them to.
 */
class CliffsTest {
  import Cliffs._

  private val legend = Map[Char, Tile]('.' -> Tile.Grass, 's' -> Tile.Sand, 'w' -> Tile.Water, 'T' -> Tile.Tree,
    'P' -> Tile.Palm, 'M' -> Tile.Mountain, 'C' -> Tile.Cliff, 'B' -> Tile.Basalt, 'E' -> Tile.Mesa,
    'I' -> Tile.IceBlock, 'W' -> Tile.Wall, '#' -> Tile.Castle)

  private def world(rows: String*): WorldData = {
    val tiles: Array[Array[Tile]] = rows.map(row => row.map(legend).toArray[Tile]).toArray
    new WorldData("test", rows.head.length, rows.length, tiles, Seq(new Position(0, 0)))
  }

  /** A map of grass with a square of `tile` in it, `margin` cells of grass all round. */
  private def island(tile: Tile, size: Int, margin: Int = 2): WorldData = {
    val n = size + 2 * margin
    val tiles = Array.tabulate[Tile](n, n) { (y, x) =>
      if (x >= margin && y >= margin && x < margin + size && y < margin + size) tile else Tile.Grass
    }
    new WorldData("island", n, n, tiles, Seq(new Position(0, 0)))
  }

  // natural rock, which rises in levels, and the two walls of built stone, which don't
  private val natural = Seq(Tile.Mountain, Tile.Cliff, Tile.Mesa, Tile.Basalt, Tile.IceBlock)
  private val built = Seq(Tile.Wall, Tile.Crypt)
  private val rocks = natural ++ built

  @Test def rockAndBuiltStoneAreDrawnInMassesAndNoBuildingIs(): Unit = {
    assertEquals(rocks.toSet, Tile.all.filter(is).toSet)
    for (t <- rocks) {
      assertEquals(s"${t.name} is a block to the game", TileForm.Block, t.form)
      assertFalse(t.name, t.walkable)
      if (natural.contains(t)) assertTrue(s"${t.name} rises in levels", levelsOf(t) >= 2)
      else assertEquals(s"${t.name} is one level, as a wall is", 1, levelsOf(t))
      // each level stands on the one below
      for (lv <- 1 to levelsOf(t)) {
        val below = (1 until lv).map(k => heights(look(t, k))).sum
        assertEquals(s"${t.name} level $lv", below, lift(t, lv))
        assertTrue(s"${t.name} level $lv is drawn darker than the one above", lv == levelsOf(t) || light(t, lv) < light(t, lv + 1))
      }
      assertEquals(s"${t.name}'s highest level is drawn as painted", 1f, light(t, levelsOf(t)), 1e-6f)
      assertTrue(Tallest >= lift(t, levelsOf(t)) + heights(look(t, levelsOf(t))))
    }
    for (t <- Seq(Tile.Fence, Tile.House, Tile.Castle, Tile.Gatehouse, Tile.EnergyField, Tile.Tree, Tile.Grass, Tile.Water))
      assertFalse(t.name, is(t))
  }

  @Test def aQuartersPieceIsSaidByTheThreeCellsAtItsCorner(): Unit = {
    assertEquals("a corner: neither edge neighbour is rock", 0, caseOf(x = false, y = false, diagonal = false))
    assertEquals("two cells touching at a corner each round theirs", 0, caseOf(x = false, y = false, diagonal = true))
    assertEquals(1, caseOf(x = true, y = false, diagonal = false))
    assertEquals(2, caseOf(x = false, y = true, diagonal = false))
    assertEquals("the edge turns outward round the open cell", 3, caseOf(x = true, y = false, diagonal = true))
    assertEquals(4, caseOf(x = false, y = true, diagonal = true))
    assertEquals("all top", 5, caseOf(x = true, y = true, diagonal = true))
    assertEquals("all top, whoever fills the open corner", 5, caseOf(x = true, y = true, diagonal = false))
    // the back corner first and the front one last: a piece runs on under those drawn after it
    assertEquals(List(North, West, East, South), drawOrder.toList)
    assertEquals(List((-1, -1), (1, -1), (1, 1), (-1, 1)), cornerX.zip(cornerY).toList)
  }

  @Test def aMassRisesTowardItsMiddle(): Unit = {
    for (t <- rocks) {
      val w = island(t, 24)
      val lv = levels(w)
      def at(x: Int, y: Int) = lv(y * w.width + x)
      var highest = 0
      for (y <- 0 until w.height; x <- 0 until w.width) {
        val v = at(x, y)
        val level = v & LevelMask
        if (w.getTile(x, y) ne t) assertEquals("nothing but rock has a level", 0, v)
        else {
          assertTrue(level >= 1 && level <= levelsOf(t))
          highest = Math.max(highest, level)
          val rim = (for (dy <- -1 to 1; dx <- -1 to 1) yield w.getTile(x + dx, y + dy)).exists(_ ne t)
          assertEquals(s"${t.name} ($x, $y) is on the edge of its mass", rim, (v & Edge) != 0)
          if (rim) assertEquals("the edge of a mass is its lowest ground", 1, level)
          // a level stands a ledge in from the edge of the one below: every cell round it is at
          // least the level under its own
          for (dy <- -1 to 1; dx <- -1 to 1)
            assertTrue(s"${t.name} ($x, $y) level $level has a ledge round it",
              (at(x + dx, y + dy) & LevelMask) >= level - 1)
        }
      }
      assertEquals(s"a wide mass of ${t.name} reaches its highest level", levelsOf(t), highest)
    }
  }

  @Test def aSmallMassStaysLow(): Unit = {
    for (t <- rocks; size <- 1 to 4) {
      val w = island(t, size)
      val lv = levels(w)
      for (i <- lv.indices if lv(i) != 0)
        assertEquals(s"${t.name}, $size across", 1, lv(i) & LevelMask)
    }
  }

  @Test def twoRocksSideBySideAreTwoMasses(): Unit = {
    // each ends where the other begins, so both are at their edge there
    val w = world(
      "MMMMMMEEEEEE",
      "MMMMMMEEEEEE",
      "MMMMMMEEEEEE")
    val lv = levels(w)
    assertTrue((lv(1 * 12 + 5) & Edge) != 0)
    assertTrue((lv(1 * 12 + 6) & Edge) != 0)
    assertEquals(1, lv(1 * 12 + 5) & LevelMask)
  }

  @Test def theMapsEdgeIsAMasssEdgeAndSoIsAPicturesEdge(): Unit = {
    val w = island(Tile.Mesa, 20, margin = 0)
    val all = levels(w)
    assertTrue("the map ends: so does the mass", (all(0) & Edge) != 0)
    assertTrue((all(10 * 20 + 10) & LevelMask) > 1)
    // a picture of part of a map: the mass ends where the picture does, and nothing outside it counts
    val part = levels(w, 4, 4, 9, 9)
    for (y <- 0 until 20; x <- 0 until 20) {
      val v = part(y * 20 + x)
      if (x < 4 || y < 4 || x > 9 || y > 9) assertEquals(0, v)
      else if (x == 4 || y == 4 || x == 9 || y == 9) assertEquals(1 | Edge, v)
      else assertEquals(0, v & Edge)
    }
  }

  @Test def levelsAreTheSameEveryTime(): Unit = {
    val w = island(Tile.Mountain, 30)
    assertArrayEquals(levels(w), levels(w))
  }

  @Test def theGroundBesideAMassShowsUnderItsRoundedCorners(): Unit = {
    // a cell alone has four of them: the ground in front of it before the ground behind it
    assertSame(Tile.Grass, groundUnder(world("sss", "sMs", "s.s"), 1, 1))
    assertSame(Tile.Sand, groundUnder(world("...", ".Ms", ".#."), 1, 1))
    // a pool is ground to it, and a prop is its own ground
    assertSame(Tile.Water, groundUnder(world("MMM", "MMw", "MMw"), 2, 0))
    assertSame(Tile.Sand, groundUnder(world("MMM", "MMP", "MPP"), 1, 1))
    // along a straight edge the rock fills its cell, and an inside corner it fills past: no ground
    assertNull(groundUnder(world(".s.", "MMM", "MMM"), 1, 1))
    assertNull(groundUnder(world("MMM", "MMM", "MM."), 1, 1))
    assertNull(groundUnder(world("MMM", "MMM", "MMM"), 1, 1))
    // a corner with something built at it, or other rock: its own ground, which nothing there shows
    assertSame(Tile.Mountain.ground, groundUnder(world("MM#", "MM#", "###"), 1, 1))
    assertSame(Tile.Mountain.ground, groundUnder(world("MME", "MME", "EEE"), 1, 1))
    for (t <- rocks) assertEquals(s"${t.name}'s own ground", TileForm.Ground, t.ground.form)
    // and at the corner of the map, the sky
    assertNull(groundUnder(world("MM", "MM"), 0, 0))
    assertNull(groundUnder(world("MM", "MM"), 1, 1))
  }

  @Test def onlyARoundedCornerTakesPartInTheGroundsEdges(): Unit = {
    val w = island(Tile.Cliff, 6)
    // at a corner of the mass, the layer of the ground beside it; along its edge and inside, none
    // (a cell reads it as its own)
    assertEquals(GroundEdges.layerOf(Tile.Grass), GroundEdges.layerAt(w, 2, 2))
    assertEquals(0, GroundEdges.layerAt(w, 4, 2))
    assertEquals(0, GroundEdges.layerAt(w, 4, 4))
    val sandy = world("sssss", "sEEEs", "sEEEs", "sEEEs", "sssss")
    assertEquals(GroundEdges.layerOf(Tile.Sand), GroundEdges.layerAt(sandy, 1, 1))
    assertEquals(0, GroundEdges.layerAt(sandy, 2, 1))
    assertEquals(0, GroundEdges.layerAt(sandy, 2, 2))
  }

  @Test def underTheShogunatesSpringNobodyBuildsASnowman(): Unit = {
    // plans/mmo-zones-5-shogunate.md, my call: a boulder where a snowman would stand on a mountain's snowy tops
    // under its sky (`blossom`), and every other crown, there and under any other sky, as it always was; and the
    // same under the Metropolis's city by night (`cityscape`: plans/mmo-zones-6-metropolis.md, my call too) and the
    // Arcanum's violet twilight (`arcane`: plans/mmo-bigger-world-zone-arcanum.md, my call) and the Carnival's rose dusk
    // (`carnival`: plans/mmo-bigger-world-zone-carnival.md, my call: its downs' chalk is a fair's) and the Ironpeaks' overcast
    // (`ironpeaks`: plans/mmo-bigger-world-zone-ironpeaks.md, my call: worked mountains) and the Reef's daylight (`reef`:
    // plans/mmo-bigger-world-zone-reef.md, my call: the sea's floor, where no snow ever lay)
    var snowmen = 0
    for (t <- rocks; lv <- 1 to levelsOf(t); y <- 0 until 200; x <- 0 until 200) {
      val c = crown(t, lv, x, y)
      if (c eq Tile.Snowman) snowmen += 1
      assertSame(c, crown(t, lv, x, y, "snow"))
      assertSame(c, crown(t, lv, x, y, null))
      assertSame(s"${t.name} level $lv at ($x,$y) under the blossom", if (c eq Tile.Snowman) Tile.Rock else c, crown(t, lv, x, y, "blossom"))
      assertSame(s"${t.name} level $lv at ($x,$y) under the city", if (c eq Tile.Snowman) Tile.Rock else c, crown(t, lv, x, y, "cityscape"))
      assertSame(s"${t.name} level $lv at ($x,$y) under the twilight", if (c eq Tile.Snowman) Tile.Rock else c, crown(t, lv, x, y, "arcane"))
      assertSame(s"${t.name} level $lv at ($x,$y) under the rose dusk", if (c eq Tile.Snowman) Tile.Rock else c, crown(t, lv, x, y, "carnival"))
      assertSame(s"${t.name} level $lv at ($x,$y) under the overcast", if (c eq Tile.Snowman) Tile.Rock else c, crown(t, lv, x, y, "ironpeaks"))
      assertSame(s"${t.name} level $lv at ($x,$y) on the sea's floor", if (c eq Tile.Snowman) Tile.Rock else c, crown(t, lv, x, y, "reef"))
    }
    assertTrue(s"$snowmen snowmen on the mountains' snowy tops elsewhere", snowmen > 20)
  }

  @Test def aFewThingsStandOnAWideTop(): Unit = {
    for (t <- rocks; lv <- 1 to levelsOf(t)) {
      var stood = 0
      val n = 200
      for (y <- 0 until n; x <- 0 until n) {
        val c = crown(t, lv, x, y)
        if (c != null) {
          stood += 1
          assertEquals(s"${c.name} on ${t.name} is a prop", TileForm.Prop, c.form)
          assertFalse(is(c))
        }
        assertSame(c, crown(t, lv, x, y))
      }
      val share = stood.toDouble / (n * n)
      if (built.contains(t)) assertEquals(s"nothing stands on ${t.name}", 0, stood)
      else assertTrue(s"${t.name} level $lv: $share of its cells have something on them", share > 0.03 && share < 0.2)
    }
  }

  // -- the pieces in the tileset --------------------------------------------------------------

  private lazy val atlas = ImageIO.read(new File("sprites/tiles.png"))
  private val CellW = Constants.TILE_ATLAS_CELL_W
  private val CellH = Constants.TILE_ATLAS_CELL_H

  private def alpha(column: Int, frame: Int, x: Int, y: Int): Int =
    (atlas.getRGB(column * CellW + x, frame * CellH + y) >>> 24) & 0xFF

  @Test def theTilesetHasEveryLooksPieces(): Unit = {
    assertEquals("columns: every tile's, then seven a look", atlasColumns * CellW, atlas.getWidth)
    for (lk <- 0 until LookCount; piece <- 0 until Cases; corner <- 0 until 4) {
      var any = false
      for (y <- 0 until CellH; x <- 0 until CellW) if (alpha(column(lk) + piece, corner, x, y) > 0) any = true
      assertTrue(s"look $lk piece $piece corner $corner is drawn", any)
    }
  }

  @Test def aWholeTopIsItsDiamondAtItsLooksHeight(): Unit = {
    // The diamond a cell stands on is centred at (40, 92), 80 wide and 40 tall, in the atlas's pixels,
    // which are half a display unit: a look's top is that diamond its height higher, solid all over
    // (the game draws it as exactly that, and a little past its two near edges)
    for (lk <- 0 until LookCount; f <- 0 until 4) {
      val cy = 92 - 2 * heights(lk)
      for (y <- 0 until CellH; x <- 0 until CellW) {
        val d = Math.abs(x + 0.5 - CellW / 2) / (CellW / 2) + Math.abs(y + 0.5 - cy) / 20.0
        if (d <= 1.1) assertEquals(s"look $lk top $f is solid at ($x, $y)", 255, alpha(column(lk) + TopColumn, f, x, y))
      }
      assertEquals(s"look $lk top $f is flat: nothing at its foot", 0, alpha(column(lk) + TopColumn, f, CellW / 2, 108))
    }
  }

  @Test def aPieceIsTheRockOverItsOwnQuarter(): Unit = {
    for (lk <- 0 until LookCount) {
      val h2 = 2 * heights(lk)
      val col = column(lk)
      // all top: the quarter of the top's diamond toward its corner, and nothing at the ground
      for (corner <- 0 until 4) {
        val qx = 40 + 20 * (cornerX(corner) - cornerY(corner)) / 2
        val qy = 92 - h2 + 10 * (cornerX(corner) + cornerY(corner)) / 2
        assertEquals(s"look $lk: a whole quarter is top ($corner)", 255, alpha(col + 5, corner, qx, qy))
        assertEquals(s"look $lk: a whole quarter has no face ($corner)", 0, alpha(col + 5, corner, 40, 104))
      }
      // the front corner alone: a face down to the ground under the middle of the cell, and the
      // corner itself rounded off, where the ground shows
      assertEquals(s"look $lk: the front corner's face", 255, alpha(col, South, 40, 100))
      assertEquals(s"look $lk: the front corner is rounded", 0, alpha(col, South, 40, 109))
      // the back corner has no face, only top, and is rounded too
      assertEquals(s"look $lk: the back corner is rounded", 0, alpha(col, North, 40, 92 - h2 - 18))
      assertEquals(s"look $lk: the back corner's top", 255, alpha(col, North, 40, 92 - h2 - 6))
      // a straight edge on the left: its face reaches the ground along the cell's own edge
      assertEquals(s"look $lk: the left edge's face", 255, alpha(col + 1, South, 30, 104))
      // every piece keeps to its own half of the cell, or its middle: the cell's column, so a mass
      // drawn a cell at a time sorts among whoever stands by it
      for (piece <- 0 until Cases; y <- 0 until CellH) {
        for (x <- 44 until CellW) assertEquals(s"look $lk west piece $piece at ($x, $y)", 0, alpha(col + piece, West, x, y))
        for (x <- 0 until 36) assertEquals(s"look $lk east piece $piece at ($x, $y)", 0, alpha(col + piece, East, x, y))
        for (x <- (0 until 16) ++ (64 until CellW)) {
          assertEquals(s"look $lk north piece $piece at ($x, $y)", 0, alpha(col + piece, North, x, y))
          assertEquals(s"look $lk south piece $piece at ($x, $y)", 0, alpha(col + piece, South, x, y))
        }
      }
    }
  }
}
