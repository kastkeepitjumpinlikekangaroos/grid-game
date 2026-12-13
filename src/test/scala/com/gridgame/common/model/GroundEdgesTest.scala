package com.gridgame.common.model

import com.gridgame.common.Constants
import org.junit.Assert._
import org.junit.Test

import java.io.File
import javax.imageio.ImageIO

/**
 * Where two kinds of ground meet (GroundEdges): which ground spills over which, that what spills is
 * the colour its own tiles are painted, and that the edge is one edge — the same drawn from either
 * cell it passes between, mirrored with the ground, never over the middle of a cell, standing on a
 * riser only where it faces the camera.
 */
class GroundEdgesTest {
  import GroundEdges._

  private val legend = Map[Char, Tile]('.' -> Tile.Grass, 'f' -> Tile.Flowers, 'p' -> Tile.Path, 's' -> Tile.Sand,
    'n' -> Tile.Snow, 'i' -> Tile.Ice, 'w' -> Tile.Water, 'W' -> Tile.DeepWater, 'd' -> Tile.Dirt,
    'k' -> Tile.Planks, '#' -> Tile.Wall, 'T' -> Tile.Tree, 'c' -> Tile.Circuit, 'v' -> Tile.Void,
    'L' -> Tile.Lava, 'r' -> Tile.Cinder, 'a' -> Tile.Ash, 'u' -> Tile.Dune, 'g' -> Tile.DeadGrass, 'C' -> Tile.Cloud,
    'S' -> Tile.Slate)

  private def world(rows: String*): WorldData = {
    val tiles: Array[Array[Tile]] = rows.map(row => row.map(legend).toArray[Tile]).toArray
    new WorldData("test", rows.head.length, rows.length, tiles, Seq(new Position(0, 0)))
  }

  private val layered = Seq(Tile.Void,
    // (the Aerie's cloud, the lowest but open space: every ground spills over it, on a drop of bare rock)
    Tile.Cloud,
    Tile.Circuit, Tile.DeepWater,
    // (the Tangle's black water, under the water: every ground spills over it as over water)
    Tile.Blackwater,
    Tile.Water, Tile.Lava,
    // (the Metropolis's coolant, over the lava: a pool every ground spills over, glowing where anything meets it)
    Tile.Coolant,
    // (the Arcanum's aether, over the coolant: its chasms, a pool every ground spills over, glowing where anything meets it)
    Tile.Aether,
    Tile.Stone, Tile.Cobblestone,
    // (the Carnival's boards, over the cobbles: a paving, everything that grows spilling over it, over the water on its piles)
    Tile.Boards,
    // (the Ironpeaks' hexstone, the giants' causeway's columns' tops, over the boards: a paving, everything that grows
    // spilling over it, standing on a riser of dark column faces)
    Tile.Hexstone,
    // (the Reef's mosaics, the drowned city's paving, over the hexstone: a paving, everything that grows spilling over it,
    // the seabed's sand drifting over its edge)
    Tile.Mosaic,
    // (the Metropolis's asphalt, over the cobbles: laid as a paving is, everything that grows spilling over it)
    Tile.Asphalt,
    Tile.Ice, Tile.Dirt,
    // (the Ironpeaks' slag, over the dirt and its gravel: the grass and the path spill over it)
    Tile.Slag,
    Tile.Path, Tile.Sand,
    // (the Reef's seabed, over the beach's sand: the sea's floor dried pale, its coral grit and its weed its details)
    Tile.Seabed,
    Tile.Dune, Tile.Snow, Tile.Cinder, Tile.Ash,
    // (the Aerie's slate, which only grass spills over)
    Tile.Slate,
    Tile.Grass, Tile.DeadGrass,
    // each added since on the top unless it must lie among them: the Hollow's turf, the Arcanum's, the Carnival's
    Tile.AutumnGrass, Tile.Gloam, Tile.Turf)
  // The pavings: laid in pieces, their tiles a pattern, but low layers all the same, so that whatever
  // grows spills over a road's edge (and the Metropolis's asphalt, which lies as low and is one colour to its edge; and
  // the Carnival's boards, a pier's and a boardwalk's, its pattern its planks to its edge; and the Ironpeaks' hexstone, its
  // columns' tops in rows that run on into the next cell; and the Reef's mosaics, its tesserae in panels to its edge)
  private val paved = Seq(Tile.Stone, Tile.Cobblestone, Tile.Boards, Tile.Hexstone, Tile.Mosaic)
  private val lyingLow = paved :+ Tile.Asphalt

  // What a cell shows at a point: its edge over its own ground, which is its layer's colour wherever
  // an edge can reach (its tile's details keep to the middle)
  private val px = 3.2 // pixels to a display unit, as on a Retina screen
  private def composite(layers: Array[Byte], w: Int, h: Int, cx: Int, cy: Int, x: Double, y: Double): (Double, Double, Double) = {
    val e = new Array[Double](4)
    shade(layers, w, h, cx, cy, x, y, px, e)
    val own = base(layers(cy * w + cx) & 0xFF)
    def ch(i: Int, s: Int) = e(i) + ((own >> s) & 0xFF) / 255.0 * (1 - e(3))
    (ch(0, 16), ch(1, 8), ch(2, 0))
  }

  private def rgb(c: Int) = (((c >> 16) & 0xFF) / 255.0, ((c >> 8) & 0xFF) / 255.0, (c & 0xFF) / 255.0)

  private def close(a: (Double, Double, Double), b: (Double, Double, Double), tol: Double): Boolean =
    Math.abs(a._1 - b._1) <= tol && Math.abs(a._2 - b._2) <= tol && Math.abs(a._3 - b._3) <= tol

  @Test def groundIsLayeredAndNothingBuiltInPiecesTakesPart(): Unit = {
    // low to high: what spills over what
    assertEquals((1 to layered.size).toList, layered.map(layerOf).toList)
    assertEquals("the flowers are grass", layerOf(Tile.Grass), layerOf(Tile.Flowers))
    // a detail ground is its plain ground with a little something on it: the same layer, so nothing
    // is drawn between the two
    for ((detail, plain) <- detailOf) {
      assertTrue(s"${plain.name} has a layer of its own", layered.contains(plain))
      assertEquals(s"${detail.name} is ${plain.name}", layerOf(plain), layerOf(detail))
      assertTrue(s"${detail.name} is walked on", detail.walkable)
    }
    assertEquals("each detail ground has one plain ground", detailOf.size, detailOf.map(_._1).distinct.size)
    assertEquals("the dirt's", Set[Tile](Tile.CrackedEarth, Tile.Marsh, Tile.Gravel, Tile.Needles), detailOf.filter(_._2 eq Tile.Dirt).map(_._1).toSet)
    assertEquals("the seabed's", Set[Tile](Tile.CoralSand, Tile.Wrack), detailOf.filter(_._2 eq Tile.Seabed).map(_._1).toSet)
    // every walkable tile is a layer's own ground, a detail of one, or built in pieces
    val built = Set[Tile](Tile.Metal, Tile.Glass, Tile.Planks, Tile.GateFloor, Tile.Wheat, Tile.Furrows,
      Tile.Threshold, Tile.Floorboards, Tile.Rug, Tile.Pumpkins, Tile.StarPaving, Tile.Paddy, Tile.RedPlanks)
    for (t <- Tile.all if t.walkable)
      assertEquals(t.name, !built.contains(t), layered.contains(t) || detailOf.exists(_._1 eq t))
    // the pavings and the asphalt lie under everything that grows, and over the water, the lava, the coolant and open space
    for (t <- lyingLow; over <- Seq(Tile.Ice, Tile.Dirt, Tile.Slag, Tile.Path, Tile.Sand, Tile.Seabed, Tile.Dune, Tile.Snow, Tile.Cinder,
                                    Tile.Ash, Tile.Slate, Tile.Grass, Tile.DeadGrass, Tile.AutumnGrass, Tile.Gloam, Tile.Turf))
      assertTrue(s"${over.name} spills over ${t.name}", layerOf(over) > layerOf(t))
    for (t <- lyingLow; under <- Seq(Tile.Void, Tile.Cloud, Tile.DeepWater, Tile.Blackwater, Tile.Water, Tile.Lava, Tile.Coolant, Tile.Aether))
      assertTrue(s"${t.name} stands over ${under.name}", layerOf(t) > layerOf(under))
    assertTrue("the renderer packs a layer into six bits", Bits == 6 && Count <= (1 << Bits) && LayerMask == (1 << Bits) - 1)
    // ...three to a float of a quad's colour, which holds 24 bits whole; and no more of them than the shader's uniforms
    // hold (six arrays of Count, a vec4 each, and six more, in the 256 vec4s OpenGL 3.3 promises a fragment shader)
    assertTrue("three layers in a float, whole", 3 * Bits <= 24)
    assertTrue(s"$Count layers, at most $MostCount", Count <= MostCount && 6 * MostCount + 6 <= 256)
    for (t <- Seq(Tile.Planks, Tile.Metal, Tile.Glass, Tile.Wall, Tile.Wheat, Tile.Furrows,
                  Tile.Threshold, Tile.Floorboards, Tile.Rug, Tile.Paddy, Tile.RedPlanks,
                  Tile.Cliff, Tile.Tree, Tile.Fence, Tile.Obsidian, Tile.Toxic, Tile.Crypt, Tile.Mesa, Tile.Basalt))
      assertEquals(t.name, 0, layerOf(t))
    assertEquals("one colour and one look a layer", Count, base.length)
    for (a <- Seq(ink, riser, riserKind, riserInk, shore)) assertEquals(Count, a.length)
    assertEquals(Count, shoreWidth.length); assertEquals(Count, shoreSoft.length)
    for (k <- 1 until Count) {
      assertEquals(s"layer $k's riser has a face and a height, or neither", riser(k) != 0, riserKind(k) != 0)
      assertEquals(s"layer $k's shore has a colour and a width, or neither", shore(k) != 0, shoreWidth(k) > 0)
    }
    // a riser reads the ground its height above each pixel, which has to stay in the nine cells round it
    for (h <- RiserHeights) assertTrue(s"riser $h", h > 0 && h < Constants.ISO_HALF_H)
  }

  @Test def aPropTakesTheLayerOfTheGroundItStandsIn(): Unit = {
    val w = world(
      "sss",
      "sTs",
      "sss")
    assertEquals(layerOf(Tile.Sand), layerAt(w, 1, 1))
  }

  @Test def whatSpillsOverIsTheColourItsOwnTilesArePainted(): Unit = {
    // An edge paints the higher ground's colour over the lower's tile, where the tile is that colour
    // all the way to its edge: any difference shows as a patch along every edge on the map
    val atlas = ImageIO.read(new File("sprites/tiles.png"))
    val cw = Constants.TILE_ATLAS_CELL_W; val ch = Constants.TILE_ATLAS_CELL_H
    // just inside the diamond's four corners, centred at (40, 92), 80 by 40: top, right, left, bottom
    val corners = Seq((40, 74), (cw - 4, 92), (3, 92), (40, 110))
    // (but a paving's, whose tile is its slabs and the joints between them: what it paints over the
    // water beside it is its colour without its joints, half a cell of it at most)
    // (and a detail of a paving, the Arcanum's pages blown over the flagstones, is that paving's pattern too)
    for (t <- layered.filterNot(paved.contains) ++ detailOf.filterNot(d => paved.contains(d._2)).map(_._1); f <- 0 until 4) {
      // The deck's plates are two cells across, its four frames a plate's quarters (Tile.variantAt):
      // only a quarter's outer corner is the deck's margin, its others the plate's middle, a shade off
      // it. What spills over a deck cell's edge is the margin's colour.
      val at = if (t eq Tile.Circuit) Seq(corners(f)) else corners
      for ((x, y) <- at) {
        val texel = atlas.getRGB(t.id * cw + x, f * ch + y) & 0xFFFFFF
        assertEquals(f"${t.name} frame $f at ($x, $y): ${texel}%06x", base(layerOf(t)) & 0xFFFFFF, texel)
      }
    }
  }

  @Test def anEdgeReachesTheCellsRoundItAndNoFurther(): Unit = {
    val w = world(
      ".....",
      ".....",
      "..p..",
      ".....",
      ".....")
    val l = layers(w)
    for (y <- 0 until 5; x <- 0 until 5)
      assertEquals(s"($x, $y)", Math.abs(x - 2) <= 1 && Math.abs(y - 2) <= 1, hasEdge(l, 5, 5, x, y))
  }

  @Test def builtGroundKeepsItsStraightEdges(): Unit = {
    // A boardwalk takes no part, and a cell reads it as its own ground: neither spills over the other
    val w = world(
      ".kk",
      ".kk",
      "kkw")
    val l = layers(w)
    assertFalse("the grass beside the boardwalk", hasEdge(l, 3, 3, 0, 0))
    assertFalse("the boardwalk", hasEdge(l, 3, 3, 1, 1))
    assertFalse("the water beside it", hasEdge(l, 3, 3, 2, 2))
    val e = new Array[Double](4)
    shade(l, 3, 3, 0, 1, 0.45, 1.0, px, e)
    assertEquals("nothing drawn on the grass at the boardwalk's edge", 0.0, e(3), 0.0)
  }

  /** Grids of every layer, seeded. */
  private def randomGrids(n: Int, size: Int): Iterator[Array[Byte]] = {
    val rng = new java.util.Random(20261014)
    Iterator.fill(n) {
      val g = new Array[Byte](size * size)
      // patches rather than noise: a layer per 2 x 2 block, some cells changed
      for (y <- 0 until size; x <- 0 until size) {
        g(y * size + x) = (1 + ((x / 2 * 7 + y / 2 * 13 + rng.nextInt(3)) % (Count - 1))).toByte
      }
      g
    }
  }

  @Test def nothingIsDrawnOverTheMiddleOfACell(): Unit = {
    // A cell's own ground shows at its centre, where a player standing on it is drawn: what they
    // stand in is what the cell is. (A riser and its foam come closest, hanging into a pool in a
    // corner of higher ground: to within a couple of display units of its centre. Open space and the cloud
    // are the exceptions, and nobody stands in either: the deck's hull, and the drop of rock any ground stands on
    // over the cloud, as tall, hang right over a cell of them in a corner.)
    val e = new Array[Double](4)
    val size = 6
    for (g <- randomGrids(200, size); y <- 0 until size; x <- 0 until size
         if g(y * size + x) != layerOf(Tile.Void) && g(y * size + x) != layerOf(Tile.Cloud);
         (dx, dy) <- Seq((0.0, 0.0), (0.05, 0.0), (0.0, 0.05), (-0.05, 0.0), (0.0, -0.05))) {
      shade(g, size, size, x, y, x + dx, y + dy, px, e)
      assertEquals(s"cell ($x, $y)", 0.0, e(3), 0.0)
    }
  }

  @Test def anEdgeIsTheSameFromEitherCellItPassesBetween(): Unit = {
    val size = 6
    val rng = new java.util.Random(7)
    for (g <- randomGrids(200, size); _ <- 0 until 40) {
      val x = 1 + rng.nextInt(size - 3); val y = 1 + rng.nextInt(size - 3)
      val t = rng.nextDouble() - 0.5
      // on the edge between (x, y) and (x + 1, y), and between (x, y) and (x, y + 1)
      val a = composite(g, size, size, x, y, x + 0.5, y + t)
      val b = composite(g, size, size, x + 1, y, x + 0.5, y + t)
      assertTrue(s"($x, $y) | (${x + 1}, $y) at ${y + t}: $a / $b", close(a, b, 1e-9))
      val c = composite(g, size, size, x, y, x + t, y + 0.5)
      val d = composite(g, size, size, x, y + 1, x + t, y + 0.5)
      assertTrue(s"($x, $y) | ($x, ${y + 1}) at ${x + t}: $c / $d", close(c, d, 1e-9))
    }
  }

  @Test def mirroredGroundHasAMirroredEdge(): Unit = {
    // Swapping a map's x and y mirrors it left to right on the screen; the riser hangs straight down,
    // so it mirrors too
    val size = 6
    val rng = new java.util.Random(11)
    val e = new Array[Double](4); val m = new Array[Double](4)
    for (g <- randomGrids(100, size); _ <- 0 until 40) {
      val t = new Array[Byte](g.length)
      for (y <- 0 until size; x <- 0 until size) t(x * size + y) = g(y * size + x)
      val x = rng.nextDouble() * (size - 1); val y = rng.nextDouble() * (size - 1)
      val cx = Math.floor(x + 0.5).toInt; val cy = Math.floor(y + 0.5).toInt
      shade(g, size, size, cx, cy, x, y, px, e)
      shade(t, size, size, cy, cx, y, x, px, m)
      for (i <- 0 until 4) assertEquals(s"($x, $y) channel $i", e(i), m(i), 1e-9)
    }
  }

  @Test def higherGroundStandsOnARiserWhereItsEdgeFacesTheCamera(): Unit = {
    // Grass up the screen from a path (at smaller x) faces the camera across it, and stands on a
    // step of soil; grass down the screen from it (larger x) shows only its ink
    val behind = layers(world("..pp", "..pp", "..pp", "..pp"))
    val inFront = layers(world("pp..", "pp..", "pp..", "pp.."))
    val path = rgb(base(layerOf(Tile.Path)))
    // just past the grass's edge (x = 1.5), on the path's side, a display unit down the screen
    val below = composite(behind, 4, 4, 2, 1, 1.5 + 0.05, 1.0 + 0.05)
    assertTrue(s"a riser below grass that faces the camera: $below", close(below, rgb(riser(layerOf(Tile.Grass))), 0.02))
    val above = composite(inFront, 4, 4, 1, 1, 1.5 - 0.05, 1.0 - 0.05)
    assertTrue(s"the bare path above grass in front of it: $above", close(above, path, 0.02))
  }

  @Test def anyGroundStandsOnADropOfBareRockWhereItMeetsTheCloud(): Unit = {
    // The Aerie's peaks over their sea of cloud: whatever ground meets the cloud up the screen from it stands on a
    // drop of bare rock as tall as the deck's hull, whatever riser it has of its own. Grass over the cloud stands
    // on rock, not on its soil; dirt, which over water stands on nothing, stands on rock over the cloud; slate,
    // which has a step of its own, the same
    def below(rows: String*) = composite(layers(world(rows: _*)), 4, 4, 2, 1, 1.5 + 0.05, 1.0 + 0.05)
    val rock = rgb(CliffRiser)
    for (g <- Seq('.', 'd', 'S')) {
      val c = below(Seq.fill(4)(s"$g${g}CC"): _*)
      assertTrue(s"${legend(g).name} over the cloud stands on rock: $c", close(c, rock, 0.02))
    }
    assertFalse("grass over a path stands on its soil", close(below(Seq.fill(4)("..pp"): _*), rock, 0.1))
    assertFalse("dirt over water stands on nothing", close(below(Seq.fill(4)("ddww"): _*), rock, 0.1))
    // as tall as the deck's hull: still rock most of the hull's height down the screen, where a soil step has ended
    val deep = composite(layers(world(Seq.fill(4)("..CC"): _*)), 4, 4, 2, 1, 1.5 + 0.17, 1.0 + 0.17)
    assertTrue(s"a drop as tall as the hull: $deep", close(deep, rock, 0.05))
    // ...and down the screen from the cloud (in front of it) no drop is drawn: the cloud carries its shade there
    val front = composite(layers(world(Seq.fill(4)("CC.."): _*)), 4, 4, 1, 1, 1.5 - 0.05, 1.0 - 0.05)
    assertFalse(s"nothing of rock in front: $front", close(front, rock, 0.1))
  }

  @Test def spaceGlowsRoundTheDeckFadingAwayFromIt(): Unit = {
    // the deck is down the screen from the space, so no hull covers the glow; the glow is brightest at
    // the deck's edge and gone a little way out
    val g = layers(world("vvcc", "vvcc", "vvcc", "vvcc"))
    val glow = rgb(shore(layerOf(Tile.Void)))
    val space = rgb(base(layerOf(Tile.Void)))
    def at(back: Double) = composite(g, 4, 4, 1, 1, 1.5 - back, 1.0 - back)
    def dist(a: (Double, Double, Double), b: (Double, Double, Double)) =
      Math.abs(a._1 - b._1) + Math.abs(a._2 - b._2) + Math.abs(a._3 - b._3)
    val near = at(0.01); val mid = at(0.06); val far = at(0.3)
    assertTrue(s"glow at the edge: $near", dist(near, glow) < dist(near, space) / 4)
    assertTrue(s"fading: $near, $mid", dist(mid, glow) > dist(near, glow) && dist(mid, space) < dist(near, space))
    assertTrue(s"space further out: $far", close(far, space, 0.01))
  }

  @Test def waterCarriesFoamWhereTheShoreMeetsIt(): Unit = {
    // the grass is down the screen from the water, so no riser covers the foam
    val g = layers(world("ww..", "ww..", "ww..", "ww.."))
    val c = composite(g, 4, 4, 1, 1, 1.5 - 0.04, 1.0 - 0.04)
    assertTrue(s"foam: $c", close(c, rgb(shore(layerOf(Tile.Water))), 0.05))
  }
}
