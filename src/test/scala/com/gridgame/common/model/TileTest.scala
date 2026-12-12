package com.gridgame.common.model

import com.gridgame.common.Constants
import org.junit.Assert._
import org.junit.Test

import java.io.File
import javax.imageio.ImageIO

/**
 * How tiles stand on the map (TileForm), what a prop is drawn standing in (Tile.groundUnder), and
 * that the tileset scripts/generate_tiles.py draws agrees with both: a column for every tile, a
 * ground tile that covers its diamond, a prop that leaves its ground showing.
 */
class TileTest {

  private def world(rows: String*): WorldData = {
    val legend = Map[Char, Tile]('.' -> Tile.Grass, 's' -> Tile.Sand, 'p' -> Tile.Path, 'n' -> Tile.Snow,
      'T' -> Tile.Tree, 'P' -> Tile.Palm, 'R' -> Tile.Rock, 'w' -> Tile.Water, '#' -> Tile.Wall, 'F' -> Tile.Footing)
    val tiles: Array[Array[Tile]] = rows.map(row => row.map(legend).toArray[Tile]).toArray
    new WorldData("test", rows.head.length, rows.length, tiles, Seq(new Position(0, 0)))
  }

  @Test def walkableGroundAndNothingElseIsGround(): Unit = {
    for (t <- Tile.all) assertEquals(t.name, t.walkable, t.form eq TileForm.Ground)
  }

  @Test def waterAndLavaArePoolsNotWalls(): Unit = {
    for (t <- Seq(Tile.Water, Tile.DeepWater, Tile.Lava)) {
      assertEquals(t.name, TileForm.Pool, t.form)
      assertFalse(t.name, t.walkable)
    }
  }

  @Test def everyPropGrowsOutOfWalkableGround(): Unit = {
    val props = Tile.all.filter(_.form eq TileForm.Prop)
    assertTrue(props.contains(Tile.Tree) && props.contains(Tile.Palm) && props.contains(Tile.Snowman))
    for (t <- props) {
      assertFalse(t.name, t.walkable)
      assertEquals(t.name, TileForm.Ground, t.ground.form)
    }
  }

  @Test def tileIdsRunWithoutGapsAndRoundTrip(): Unit = {
    // an id is its column in sprites/tiles.png
    assertEquals(Tile.all.indices.toList, Tile.all.map(_.id).toList)
    assertEquals(Tile.all.size, Tile.all.map(_.name).distinct.size)
    for (t <- Tile.all) {
      assertSame(t, Tile.fromId(t.id))
      assertSame(t, Tile.fromName(t.name))
    }
  }

  @Test def aPropStandsInItsOwnGroundWhenAnyIsBesideIt(): Unit = {
    // The palm's own ground is sand. Grass comes first in the order the neighbours are looked at
    // (south, east, west, north), but there is sand to the north.
    val w = world(
      ".s.",
      ".P.",
      "...")
    assertSame(Tile.Sand, Tile.groundUnder(w, 1, 1))
  }

  @Test def otherwiseInWhateverGroundIsAroundIt(): Unit = {
    // a palm in a meadow stands on grass, a tree by a path on the path if that is all there is
    assertSame(Tile.Grass, Tile.groundUnder(world("...", ".P.", "..."), 1, 1))
    assertSame(Tile.Path, Tile.groundUnder(world("#p#", "#T#", "#w#"), 1, 1))
  }

  @Test def andInItsOwnGroundWithNoGroundAroundIt(): Unit = {
    // deep in a forest, on an islet in a pool, or in the corner of the map
    assertSame(Tile.Grass, Tile.groundUnder(world("TTT", "TTT", "TTT"), 1, 1))
    assertSame(Tile.Sand, Tile.groundUnder(world("www", "wPw", "www"), 1, 1))
    assertSame(Tile.Grass, Tile.groundUnder(world("TT", "TT"), 0, 0))
  }

  @Test def aLandmarksFootingIsCoverWithNothingOfItsOwnToDraw(): Unit = {
    // What a landmark of the MMO's wonders stands on (design/mmo.md, *Wonders*): nobody walks or shoots
    // through it, and the game draws the ground round it under it, as under a prop, and the landmark over it
    assertFalse(Tile.Footing.walkable)
    assertTrue("a shot stops at it", Tile.Footing.stopsProjectiles)
    assertEquals(TileForm.Prop, Tile.Footing.form)
    for (f <- 0 until 4; y <- 0 until CellH; x <- 0 until CellW)
      assertEquals(s"nothing is drawn of it (frame $f, $x, $y)", 0, alpha(Tile.Footing, f, x, y))
  }

  @Test def aFootingStandsInTheGroundRoundItHoweverFarInItIs(): Unit = {
    // beside ground, as any prop: the ground beside it
    assertSame(Tile.Sand, Tile.groundUnder(world("sss", "sFs", "sss"), 1, 1))
    // shut in by other cells of footing (the middle of a wide one): the nearest ground, a ring at a time
    val wide = world(
      "nnnnnnn",
      "nFFFFFn",
      "nFFFFFn",
      "nFFFFFn",
      "nFFFFFn",
      "nFFFFFn",
      "nnnnnnn")
    for (y <- 1 to 5; x <- 1 to 5) assertSame(s"($x, $y)", Tile.Snow, Tile.groundUnder(wide, x, y))
    // standing in water (a landmark out in a lake): the water, which any other prop would not take
    val afloat = world(
      "wwwww",
      "wFFFw",
      "wFFFw",
      "wFFFw",
      "wwwww")
    for (y <- 1 to 3; x <- 1 to 3) assertSame(s"($x, $y)", Tile.Water, Tile.groundUnder(afloat, x, y))
    // ...but ground before water, where a ring has both
    assertSame(Tile.Sand, Tile.groundUnder(world("wwwww", "wFFFw", "wFFFs", "wFFFw", "wwwww"), 2, 2))
    // and with nothing in reach, grass, as a prop with no ground of its own
    assertSame(Tile.Grass, Tile.groundUnder(world("FF", "FF"), 0, 0))
  }

  // -- the tileset --------------------------------------------------------------------------

  private lazy val atlas = ImageIO.read(new File("sprites/tiles.png"))
  private val CellW = Constants.TILE_ATLAS_CELL_W
  private val CellH = Constants.TILE_ATLAS_CELL_H

  private def alpha(tile: Tile, frame: Int, x: Int, y: Int): Int =
    (atlas.getRGB(tile.id * CellW + x, frame * CellH + y) >>> 24) & 0xFF

  @Test def theTilesetHasAColumnForEveryTile(): Unit = {
    // Adding a tile without rerunning scripts/generate_tiles.py draws it as grass. After the tiles'
    // own columns come the pieces a mass of rock is drawn from (Cliffs; CliffsTest holds those)
    assertEquals("columns", Cliffs.atlasColumns * CellW, atlas.getWidth)
    assertEquals("four rows", 4 * CellH, atlas.getHeight)
  }

  @Test def theTilesetDrawsEachTileAsItsFormSays(): Unit = {
    // The diamond a tile stands on is centred at (40, 92), 80 wide and 40 tall. Just inside its
    // left and right corners is ground a prop leaves showing and a ground tile covers.
    val (cx, cy) = (CellW / 2, 92)
    for (t <- Tile.all; f <- 0 until 4) {
      val corners = Seq(alpha(t, f, 3, cy), alpha(t, f, CellW - 4, cy))
      t.form match {
        case TileForm.Ground | TileForm.Pool =>
          assertEquals(s"${t.name} covers its diamond", 255, alpha(t, f, cx, cy))
          assertTrue(s"${t.name} covers its diamond", corners.forall(_ == 255))
          assertEquals(s"${t.name} is flat", 0, alpha(t, f, cx, cy - 30))
        case TileForm.Block =>
          assertTrue(s"${t.name} fills its cell", corners.forall(_ == 255))
          assertEquals(s"${t.name} rises off the ground", 255, alpha(t, f, cx, cy - 22))
        case TileForm.Prop =>
          assertTrue(s"${t.name} leaves its ground showing", corners.forall(_ == 0))
      }
    }
  }

  /** How far a texel's centre lies from the middle of its cell's diamond: 1 on the diamond's edge. */
  private def diamondDistance(x: Int, y: Int): Double =
    Math.abs(x + 0.5 - CellW / 2) / (CellW / 2) + Math.abs(y + 0.5 - 92) / 20.0

  @Test def aFlatTileIsExactlyItsDiamond(): Unit = {
    // The game draws ground and pools as exact diamonds with blending off (GLTileRenderer.drawDiamond):
    // a hole inside one would show whatever was drawn before it, and art outside one is cut away.
    // The pixel-art edge is a staircase either side of the true edge, hence the margin.
    for (t <- Tile.all if (t.form eq TileForm.Ground) || (t.form eq TileForm.Pool); f <- 0 until 4;
         y <- 0 until CellH; x <- 0 until CellW) {
      val d = diamondDistance(x, y)
      if (d <= 0.94) assertEquals(s"${t.name} frame $f is solid at ($x, $y)", 255, alpha(t, f, x, y))
      if (d >= 1.06) assertEquals(s"${t.name} frame $f draws nothing at ($x, $y)", 0, alpha(t, f, x, y))
    }
  }

  @Test def aCounterRunsOnIntoTheNextCellAlongX(): Unit = {
    // Counters side by side along x are one counter (a tavern's bar): each reaches the end of its cell
    // at u = 0, where the next cell's is drawn over the last one's other end, so nothing of its own
    // may lie past it there. The ring every prop has round it (scripts/generate_tiles.py, add_contour)
    // did, and was a dark line across the counter at every cell (TOUCHING_PROPS takes it off). The end
    // of its front face is the upright at x = 12 of the cell, from the top's lip (y 60) to the floor
    // (y 86); a texel or two of the resampling's ringing is let by.
    for (f <- 0 until 4; y <- 62 to 84) {
      assertTrue(s"counter frame $f reaches its end at (12, $y)", alpha(Tile.Counter, f, 12, y) >= 240)
      assertTrue(s"counter frame $f has nothing past its end at (10, $y)", alpha(Tile.Counter, f, 10, y) < 16)
    }
  }

  @Test def aDetailOneVariantHasAloneIsRareAndScattered(): Unit = {
    // A detail one variant has alone sits at the same place in every cell of it, so the cells that show it
    // stand on the cells' grid: the black water's pads on one cell in two (four scattered variants, two with a
    // pad) were polka dots over a channel, and a great tree's parrot on every fourth tree along every row (the
    // usual rule) a lattice of red dots over a wood. A pad is one cell in twelve or so, a lotus one in
    // forty-eight, a parrot one tree in sixteen; and nowhere is one likelier for one being a step away. The
    // Aerie's star paving has its constellations on a flag in three, scattered the same way: by the usual rule a
    // floor of it was a lattice of stars.
    val n = 240
    def has(t: Tile, vs: Set[Int])(x: Int, y: Int): Boolean = vs(t.variantAt(x, y))
    def share(at: (Int, Int) => Boolean): Double = {
      var c = 0
      for (x <- 0 until n; y <- 0 until n) if (at(x, y)) c += 1
      c.toDouble / (n * n)
    }
    val pad = has(Tile.Blackwater, Set(1, 3)) _
    val parrot = has(Tile.JungleTree, Set(3)) _
    val pads = share(pad)
    val lotuses = share(has(Tile.Blackwater, Set(3)))
    val parrots = share(parrot)
    val stars = has(Tile.StarPaving, Set(2, 3)) _
    val constellations = share(stars)
    val rune = has(Tile.Glimmer, Set(3)) _
    val runes = share(rune)
    assertTrue(s"a rune in the Arcanum's glimmer about one cell in eleven ($runes)", runes > 0.06 && runes < 0.13)
    assertTrue(s"the black water's pads are about one cell in twelve ($pads)", pads > 0.05 && pads < 0.12)
    assertTrue(s"its lotuses about one in forty-eight ($lotuses)", lotuses > 0.01 && lotuses < 0.035)
    assertTrue(s"a great tree's parrot about one in sixteen ($parrots)", parrots > 0.03 && parrots < 0.09)
    assertTrue(s"a constellation on about one flag in three ($constellations)", constellations > 0.27 && constellations < 0.40)
    for ((what, at, p) <- Seq(("a pad", pad, pads), ("a parrot", parrot, parrots), ("a constellation", stars, constellations),
                              ("a rune", rune, runes));
         (dx, dy) <- Seq((1, 0), (0, 1), (1, 1), (2, 0), (4, 0), (0, 4), (4, 4), (8, 0))) {
      var one = 0
      var both = 0
      for (x <- 0 until n; y <- 0 until n if at(x, y)) { one += 1; if (at(x + dx, y + dy)) both += 1 }
      val near = both.toDouble / one
      assertTrue(s"$what ($dx, $dy) from another is no likelier than anywhere ($near against $p)", near < p * 1.6)
    }
  }

  @Test def aGroundsVariantsAreScatteredNotStackedDownTheScreen(): Unit = {
    // A cell and the one a step down the screen from it are (x, y) and (x + 1, y + 1). By the rule a town's walls
    // keep (a variant every four cells along a row or a column), those two were always the same variant, and a field
    // of any ground was four tiles in upright stripes, each mark of one repeated straight down the screen at every
    // cell (a beach's starfish in columns). Ground and open space's skies are scattered: a step down the screen, or
    // along a row, is another variant about three times in four, and each variant is about a quarter of a field.
    val n = 200
    for (t <- Tile.all if (t.form eq TileForm.Ground) && (t ne Tile.Circuit) && (t ne Tile.StarPaving) || (t eq Tile.Void)) {
      val counts = new Array[Int](4)
      var down = 0; var along = 0
      for (x <- 0 until n; y <- 0 until n) {
        val v = t.variantAt(x, y)
        counts(v) += 1
        if (t.variantAt(x + 1, y + 1) == v) down += 1
        if (t.variantAt(x + 1, y) == v) along += 1
      }
      val cells = (n * n).toDouble
      assertTrue(s"${t.name}: the same a step down the screen in ${down / cells} of cells", down / cells < 0.32)
      assertTrue(s"${t.name}: the same a step along a row in ${along / cells} of cells", along / cells < 0.32)
      if (t eq Tile.Glimmer) {
        // (the Arcanum's glimmer: its rune one cell in eleven, its three motes a third each of the rest)
        assertTrue(s"glimmer: its rune on ${counts(3) / cells}", counts(3) / cells > 0.06 && counts(3) / cells < 0.13)
        for (v <- 0 until 3) assertTrue(s"glimmer: mote $v on ${counts(v) / cells}", counts(v) / cells > 0.26 && counts(v) / cells < 0.35)
      } else
        for (v <- 0 until 4) assertTrue(s"${t.name}: variant $v on ${counts(v) / cells}", counts(v) / cells > 0.2 && counts(v) / cells < 0.3)
    }
    // and a town's walls still show their four faces in turn along a wall
    for (x <- 0 until 8) assertEquals(Set(0, 1, 2, 3), (x until x + 4).map(Tile.House.variantAt(_, 5)).toSet)
  }

  @Test def aBlockCoversItsWholeFootprint(): Unit = {
    // Mid-map the game draws no background at all, since every cell's ground or block covers it; a
    // gap in a block's footprint would show black
    for (t <- Tile.all if t.form eq TileForm.Block; f <- 0 until 4; y <- 0 until CellH; x <- 0 until CellW) {
      if (diamondDistance(x, y) <= 0.97) assertEquals(s"${t.name} frame $f covers ($x, $y)", 255, alpha(t, f, x, y))
    }
  }
}
