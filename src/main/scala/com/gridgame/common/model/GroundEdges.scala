package com.gridgame.common.model

/**
 * Where two kinds of ground meet, the game draws one soft, inked edge instead of the tiles' staircase
 * of diamonds: the match in a shader (the client's GroundEdgePainter), the menus' map pictures on the
 * CPU ([[shade]], which the shader follows line for line).
 *
 * Every ground that meets its neighbours this way has a layer, low to high: open space (the space
 * maps' void), the Aerie's cloud, the space maps' deck, deep water, the Tangle's black water, water, lava, the
 * Metropolis's coolant, the two pavings (flagstones, then cobbles), the Metropolis's asphalt, ice, dirt, path,
 * sand, the desert's dunes, snow, the volcano's scorched rock, the ash lying on it, the Aerie's slate, grass, the
 * graveyard's grass, the Hollow's autumn grass. A ground added since the nine zones' goes where it lies among the
 * others (the black water, which every ground spills over as it does over water; the cloud, lower than all of it;
 * the slate, which only grass spills over; the coolant, a pool that glows where anything meets it as lava does;
 * the asphalt, a paving that whatever grows spills over): only the order is drawn, so the layers above it moving
 * up one in order changes no frame. A
 * ground that is one of those with a little something on it (the flowers, which are grass; snow in
 * drifts; cracked ice: [[detailOf]]) has that ground's layer, so the two lie side by side with
 * nothing drawn between them. Where layers meet, the higher spills over the lower. The edge runs where
 * a bilinear blend of the cells' "this layer or higher", one value at each cell's centre, is one
 * half: a straight run of cells keeps its edge on the cells' own edge, a corner is rounded, and a
 * staircase of cells, which is how a map draws a curve or a slope, becomes a curve. The higher ground
 * is inked along its edge, as the characters are; where that edge faces the camera it stands on a
 * riser of its own (grass on soil, snow on a bank, scorched rock on its crust, the deck on its hull,
 * over space); water carries a line of foam wherever anything meets it, lava its white heat, and
 * space a glow, the edge of the field that keeps the arena in. **Whatever ground meets the cloud stands on a
 * drop of bare rock over it** where its edge faces the camera, the deck's hull's height ([[CliffRiser]], whatever
 * riser the ground has of its own, or none), and the cloud carries a soft shade round it: the Aerie's peaks
 * standing out of their sea of cloud, which nobody falls into and every shot flies over.
 *
 * The pavings are laid in pieces, but lie low: whatever grows spills over a road's or a square's
 * edge, so a road laid on a slant is not a staircase of slabs against the sand (it was, until
 * 2026-11-26, the last of the old blocky look on the ground), and they stand over water as a quay.
 * Their tiles are a pattern, not one colour: what a paving paints over the water beside it is its
 * colour without its joints, half a cell of it at most.
 *
 * Ground that is built in pieces and stands by itself (boardwalks, metal, a gate's floor, a field's
 * rows, a room's floor) and blocks take no part (layer 0). A cell reads a neighbour like that as more
 * of its own ground, so they keep the tiles' straight edges, nothing spills over them and they spill
 * over nothing.
 */
object GroundEdges {
  /** Layers run 1 to Count - 1; 0 takes no part. The shader packs a layer into six bits ([[Bits]]),
    * the three of a row of cells in one number of a quad's colour, so there is room for 63 there; what holds a
    * layer's count down is the shader's uniforms, six of them a layer ([[MostCount]]). A ground that is another
    * with a little something on it still shares that one's layer ([[detailOf]]). */
  val Count = 32
  /** How many bits the renderer packs a layer into: three layers to a float, which holds 24 whole. Six since
    * 2026-12-12 (plans/mmo-bigger-world-7-zones-groundwork.md): at five there was room for 31 layers, eight more
    * than the 23 there are, and each zone added to the MMO's world may take two (eight zones, sixteen). */
  val Bits = 6
  /** The most layers there may be (0, which takes no part, among them): the edges' shader has six arrays of
    * them in uniforms (`GroundEdgePainter`), a vec4's room each, and a few more, where OpenGL 3.3 promises a
    * fragment shader 256 vec4s at the least: 41, room for 17 more than the 24 there are. */
  val MostCount = 41
  /** A layer in a byte of a grid of them ([[layers]]): its low [[Bits]]. The bits over them are whoever
    * keeps the grid's own ([[hasEdge]] reads through this): the client's tables keep whether an edge passes
    * through the cell in one (render `TerrainTables.Edged`, the top bit). */
  final val LayerMask = 0x3F

  /** The detail grounds, each with the plain ground whose layer it shares: that ground with a little
    * something on it, painted its colour to its edge (`GroundEdgesTest` checks the atlas), so what
    * spills over a neighbour from either is the same colour and no edge is drawn between the two. */
  val detailOf: Seq[(Tile, Tile)] = Seq(
    Tile.Flowers -> Tile.Grass, Tile.TallGrass -> Tile.Grass, Tile.LeafLitter -> Tile.Grass, Tile.Moss -> Tile.Grass,
    Tile.SnowDrift -> Tile.Snow, Tile.CrackedIce -> Tile.Ice, Tile.Shells -> Tile.Sand, Tile.Ripples -> Tile.Dune,
    Tile.Scoria -> Tile.Cinder, Tile.Rubble -> Tile.DeadGrass,
    Tile.CrackedEarth -> Tile.Dirt, Tile.Marsh -> Tile.Dirt, Tile.Gravel -> Tile.Dirt,
    Tile.RedLeaves -> Tile.AutumnGrass, Tile.Heather -> Tile.AutumnGrass,
    Tile.Petals -> Tile.Grass, Tile.Glimmer -> Tile.Gloam, Tile.Pages -> Tile.Stone, Tile.Sawdust -> Tile.Path,
    Tile.Needles -> Tile.Dirt, Tile.CoralSand -> Tile.Seabed, Tile.Wrack -> Tile.Seabed)

  private val layerById: Array[Int] = {
    val a = new Array[Int](Tile.all.map(_.id).max + 1)
    a(Tile.Void.id) = 1
    a(Tile.Cloud.id) = 2
    a(Tile.Circuit.id) = 3
    a(Tile.DeepWater.id) = 4
    a(Tile.Blackwater.id) = 5
    a(Tile.Water.id) = 6
    a(Tile.Lava.id) = 7
    a(Tile.Coolant.id) = 8
    a(Tile.Aether.id) = 9
    a(Tile.Stone.id) = 10
    a(Tile.Cobblestone.id) = 11
    a(Tile.Boards.id) = 12
    a(Tile.Hexstone.id) = 13
    a(Tile.Mosaic.id) = 14
    a(Tile.Asphalt.id) = 15
    a(Tile.Ice.id) = 16
    a(Tile.Dirt.id) = 17
    a(Tile.Slag.id) = 18
    a(Tile.Path.id) = 19
    a(Tile.Sand.id) = 20
    a(Tile.Seabed.id) = 21
    a(Tile.Dune.id) = 22
    a(Tile.Snow.id) = 23
    a(Tile.Cinder.id) = 24
    a(Tile.Ash.id) = 25
    a(Tile.Slate.id) = 26
    a(Tile.Grass.id) = 27
    a(Tile.DeadGrass.id) = 28
    a(Tile.AutumnGrass.id) = 29
    a(Tile.Gloam.id) = 30
    a(Tile.Turf.id) = 31
    for ((detail, plain) <- detailOf) a(detail.id) = a(plain.id)
    a
  }

  def layerOf(t: Tile): Int = if (t.id >= 0 && t.id < layerById.length) layerById(t.id) else 0

  /** The cloud's layer: whatever meets it stands on a drop of bare rock ([[CliffRiser]]). */
  val CloudLayer: Int = layerById(Tile.Cloud.id)

  /** The layer of the ground cell (x, y) shows: a prop's is that of the ground it stands in, and so
    * is a cell of a cliff at a rounded corner of its mass, where ground shows ([[Cliffs.groundUnder]]);
    * any other cell of a cliff shows none, and takes no part. */
  def layerAt(world: WorldData, x: Int, y: Int): Int = {
    val t = world.getTile(x, y)
    if (t.form eq TileForm.Prop) layerOf(Tile.groundUnder(world, x, y))
    else if (Cliffs.is(t)) { val g = Cliffs.groundUnder(world, x, y); if (g != null) layerOf(g) else 0 }
    else layerOf(t)
  }

  /** Every cell's layer, a row at a time. */
  def layers(world: WorldData): Array[Byte] = layers(world, world.tileIds())

  // A tile's own layer by its id as a byte holds it, and whether its cell's layer is another's to say: a
  // prop's (the ground it stands in) or a cliff's (what shows under a rounded corner, if anything)
  private val ownLayerById: Array[Byte] = Array.tabulate(256)(id => if (Tile.isId(id)) layerOf(Tile.byId(id)).toByte else 0)
  // How a cell's layer is come by, by its tile's id: its tile's own; a prop's, the ground it stands in; a
  // cliff's, what shows under a rounded corner of its mass, if anything
  private val kindById: Array[Byte] = Array.tabulate(256) { id =>
    if (!Tile.isId(id)) 0.toByte
    else { val t = Tile.byId(id); (if (Cliffs.is(t)) 2 else if (t.form eq TileForm.Prop) 1 else 0).toByte }
  }
  // For a prop: the ground it grows out of, by id; and for any tile, whether it is ground to stand a prop in
  private val groundOfById: Array[Byte] = Array.tabulate(256)(id => if (Tile.isId(id)) Tile.byId(id).ground.id.toByte else 0)
  private val isGroundById: Array[Boolean] = Array.tabulate(256)(id => Tile.isId(id) && (Tile.byId(id).form eq TileForm.Ground))
  private val footingId: Byte = Tile.Footing.id.toByte

  /** The same, for whoever has read every cell's tile's id already (`WorldData.tileIds`), with nothing asked of
    * the map for nearly all of it (a tile asked what it is is a call a cell, and a zone of the MMO's world four
    * times as wide is nine million cells, a third of them trees): a cell of plain ground or of a pool is its
    * tile's own layer; a prop's is found among its four neighbours' ids as [[Tile.groundUnder]] finds it; and a
    * cell of rock with its own rock on both sides of it one way (up and down the map, or across it) has no
    * rounded corner for ground to show under, which is all of a mass but its corners ([[Cliffs.groundUnder]]: a
    * rounded corner is one with the cell open on two sides that meet). What is left is asked as [[layerAt]]
    * asks: the cells on the map's edge, the corners of the rock, a landmark's footing with no ground beside it. */
  def layers(world: WorldData, ids: Array[Byte]): Array[Byte] = {
    val w = world.width; val h = world.height
    val out = new Array[Byte](w * h)
    var y = 0
    while (y < h) {
      val base = y * w
      val inner = y > 0 && y < h - 1
      var x = 0
      while (x < w) {
        val i = base + x
        val id = ids(i)
        val kind = kindById(id & 0xFF)
        if (kind == 0) out(i) = ownLayerById(id & 0xFF)
        else if (!inner || x == 0 || x == w - 1) out(i) = layerAt(world, x, y).toByte
        else if (kind == 2) {
          if (!((ids(i - w) == id && ids(i + w) == id) || (ids(i - 1) == id && ids(i + 1) == id)))
            out(i) = layerAt(world, x, y).toByte
        } else {
          // Tile.groundUnder: the prop's own ground if any of the four cells round it is that, otherwise
          // the first ground among them (below, right, left, above), otherwise its own
          val own = groundOfById(id & 0xFF)
          val s = ids(i + w); val e = ids(i + 1); val wst = ids(i - 1); val n = ids(i - w)
          val sG = isGroundById(s & 0xFF); val eG = isGroundById(e & 0xFF)
          val wG = isGroundById(wst & 0xFF); val nG = isGroundById(n & 0xFF)
          if ((sG && s == own) || (eG && e == own) || (wG && wst == own) || (nG && n == own)) out(i) = ownLayerById(own & 0xFF)
          else if (sG) out(i) = ownLayerById(s & 0xFF)
          else if (eG) out(i) = ownLayerById(e & 0xFF)
          else if (wG) out(i) = ownLayerById(wst & 0xFF)
          else if (nG) out(i) = ownLayerById(n & 0xFF)
          else if (id == footingId) out(i) = layerAt(world, x, y).toByte
          else out(i) = ownLayerById(own & 0xFF)
        }
        x += 1
      }
      y += 1
    }
    out
  }

  /** Cell (x, y)'s layer in a grid of them, read as `own` where it takes no part; off the grid, the
    * nearest cell on it. */
  @inline private def read(layers: Array[Byte], w: Int, h: Int, x: Int, y: Int, own: Int): Int = {
    val cx = if (x < 0) 0 else if (x >= w) w - 1 else x
    val cy = if (y < 0) 0 else if (y >= h) h - 1 else y
    val l = layers(cy * w + cx) & LayerMask
    if (l == 0) own else l
  }

  /** Whether an edge passes through cell (x, y): it takes part, and one of the eight round it is other
    * ground that does. Nothing else in the cell's diamond can be touched by one, riser included. */
  def hasEdge(layers: Array[Byte], w: Int, h: Int, x: Int, y: Int): Boolean = {
    val own = layers(y * w + x) & LayerMask
    if (own == 0) return false
    var dy = -1
    while (dy <= 1) {
      var dx = -1
      while (dx <= 1) {
        if (read(layers, w, h, x + dx, y + dy, own) != own) return true
        dx += 1
      }
      dy += 1
    }
    false
  }

  // ── How an edge looks ──
  // Lines, risers and shores in display units, as the art is: a cell's diamond is 40 across.
  val InkWidth = 1.1
  /** The heights a riser can be, in display units: a step of soil or snow, and the deck's hull. A
    * riser reads the ground that far above each pixel, so two heights are two more looks round it;
    * neither may pass half a cell (10), or the look would leave the nine cells round it. */
  val RiserHeights: Array[Double] = Array(3.0, 8.0)

  /** Each layer's ground, the colour its tile is painted (so what spills over meets its own tiles
    * without a seam), by layer. */
  val base: Array[Int] = Array(0, Tile.Void.color, Tile.Cloud.color, Tile.Circuit.color, Tile.DeepWater.color,
    Tile.Blackwater.color, Tile.Water.color, Tile.Lava.color, Tile.Coolant.color, Tile.Aether.color, Tile.Stone.color,
    Tile.Cobblestone.color, Tile.Boards.color, Tile.Hexstone.color, Tile.Mosaic.color, Tile.Asphalt.color, Tile.Ice.color,
    Tile.Dirt.color, Tile.Slag.color, Tile.Path.color, Tile.Sand.color, Tile.Seabed.color, Tile.Dune.color, Tile.Snow.color,
    Tile.Cinder.color,
    Tile.Ash.color, Tile.Slate.color, Tile.Grass.color, Tile.DeadGrass.color, Tile.AutumnGrass.color, Tile.Gloam.color,
    Tile.Turf.color)
  /** The line round each layer's edge, a dark version of its own colour as the characters' are; 0 for
    * none (water meets deep water softly, and the black water both, and nothing is above space, nor the cloud). */
  val ink: Array[Int] = Array(0, 0, 0, 0xFF0E3A40, 0, 0, 0, 0, 0, 0, 0xFF7C766C, 0xFF5A5868, 0xFF5A3C24, 0xFF262A32,
    0xFF2A5A5E, 0xFF10141E, 0, 0xFF74472E, 0xFF241F1C, 0xFF8C6843, 0xFF91744D, 0xFF8A7E66, 0xFF946C38, 0xFF96ACD6,
    0xFF3A2228, 0xFF5C5557, 0xFF262B40, 0xFF1E5B16, 0xFF24403A, 0xFF4A3A18, 0xFF2E2460, 0xFF1A4A2C)
  /** The face of the step a layer stands on where its edge faces the camera, which of the
    * [[RiserHeights]] it is (1 or 2; 0 for a layer that lies flat), and the line at its foot. */
  val riser: Array[Int] = Array(0, 0, 0, 0xFF3E4876, 0, 0, 0, 0, 0, 0, 0, 0, 0xFF5E4430, 0xFF3A3E46, 0, 0, 0, 0,
    0xFF2E2826, 0, 0xFFCAA97E, 0xFFBCB29A, 0, 0xFFCEDEF6, 0xFF4E3438, 0, 0xFF363C54, 0xFFB0784A, 0xFF5C4A54, 0xFF8A5A34,
    0xFF5E4470, 0xFF9A6E44)
  val riserKind: Array[Int] = Array(0, 0, 0, 2, 0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 0, 0, 0, 0, 1, 0, 1, 1, 0, 1, 1, 0, 1, 1,
    1, 1, 1, 1)
  val riserInk: Array[Int] = Array(0, 0, 0, 0xFF161634, 0, 0, 0, 0, 0, 0, 0, 0, 0xFF2E1E12, 0xFF16181E, 0, 0, 0, 0,
    0xFF14100E, 0, 0xFF91744D, 0xFF8A7E66, 0, 0xFF96ACD6, 0xFF24141A, 0, 0xFF1A1E30, 0xFF4D2214, 0xFF2A2030, 0xFF3C2010,
    0xFF241838, 0xFF44200F)
  /** The drop of bare rock whatever ground meets the cloud stands on, where its edge faces the camera (the
    * deck's hull's height: [[RiserHeights]]' second), and the line at its foot. */
  val CliffRiser: Int = 0xFF8D93A6
  val CliffRiserInk: Int = 0xFF3C4154
  val CliffKind: Int = 2
  /** What a layer carries round anything higher that meets it, how wide, and whether it fades away
    * from the edge (a glow) rather than ending in a line (foam); 0 for nothing. */
  val shore: Array[Int] = Array(0, 0xFF6EE8FF, 0xFFC4CFE4, 0, 0, 0, 0xFFE2F6FF, 0xFFFFE680, 0xFFD4FF8C, 0xFF9EEBFF, 0, 0,
    0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0)
  val shoreWidth: Array[Double] = Array(0, 2.6, 3.2, 0, 0, 0, 1.25, 2.4, 2.2, 2.8, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0,
    0, 0, 0, 0, 0, 0, 0, 0, 0)
  val shoreSoft: Array[Boolean] = Array(false, true, true, false, false, false, false, true, true, true, false, false,
    false, false, false, false, false, false, false, false, false, false, false, false, false, false, false, false,
    false, false, false, false)

  /** How far above a point, in world units along each axis, is the point a riser's height above it
    * on the screen: a display unit up is half a cell's height less of wx + wy. */
  def riserLift(kind: Int): Double = RiserHeights(kind - 1) / (2.0 * com.gridgame.common.Constants.ISO_HALF_H)

  private val HW = com.gridgame.common.Constants.ISO_HALF_W.toDouble
  private val HH = com.gridgame.common.Constants.ISO_HALF_H.toDouble
  private val LiftA = riserLift(1)
  private val LiftB = riserLift(2)

  /**
   * The edge drawn over cell (cx, cy) at the world point (px, py) (cells are centred on whole
   * numbers), as premultiplied RGBA from 0 to 1 in out(0..3), all 0 where the cell's own ground
   * shows. `pxPerUnit` is how many pixels (or samples) a display unit is: the lines are as wide in
   * units at any size, and every edge is smoothed over one pixel.
   */
  def shade(layers: Array[Byte], w: Int, h: Int, cx: Int, cy: Int, px: Double, py: Double,
            pxPerUnit: Double, out: Array[Double]): Unit = {
    out(0) = 0; out(1) = 0; out(2) = 0; out(3) = 0
    val own = layers(cy * w + cx) & 0xFF
    if (own == 0) return
    // The four cells round the point, and where it is between their centres; the same for the points
    // a riser's height above it, of either height
    val x0 = Math.floor(px).toInt; val y0 = Math.floor(py).toInt
    val s = px - x0; val t = py - y0
    val l00 = read(layers, w, h, x0, y0, own); val l10 = read(layers, w, h, x0 + 1, y0, own)
    val l01 = read(layers, w, h, x0, y0 + 1, own); val l11 = read(layers, w, h, x0 + 1, y0 + 1, own)
    val ax = px - LiftA; val ay = py - LiftA
    val ax0 = Math.floor(ax).toInt; val ay0 = Math.floor(ay).toInt
    val as = ax - ax0; val at = ay - ay0
    val a00 = read(layers, w, h, ax0, ay0, own); val a10 = read(layers, w, h, ax0 + 1, ay0, own)
    val a01 = read(layers, w, h, ax0, ay0 + 1, own); val a11 = read(layers, w, h, ax0 + 1, ay0 + 1, own)
    val bx = px - LiftB; val by = py - LiftB
    val bx0 = Math.floor(bx).toInt; val by0 = Math.floor(by).toInt
    val bs = bx - bx0; val bt = by - by0
    val b00 = read(layers, w, h, bx0, by0, own); val b10 = read(layers, w, h, bx0 + 1, by0, own)
    val b01 = read(layers, w, h, bx0, by0 + 1, own); val b11 = read(layers, w, h, bx0 + 1, by0 + 1, own)
    // Nothing but the cell's own ground round the point, or round the points a riser above it: no edge
    // can reach it. Most of a cell an edge passes through is like that.
    if (l00 == own && l10 == own && l01 == own && l11 == own && a00 == own && a10 == own && a01 == own &&
        a11 == own && b00 == own && b10 == own && b01 == own && b11 == own) return

    val inkPx = InkWidth * pxPerUnit
    var cur = 0 // the ground painted at the point so far
    var k = 1
    while (k < Count) {
      if (l00 == k || l10 == k || l01 == k || l11 == k || a00 == k || a10 == k || a01 == k || a11 == k ||
          b00 == k || b10 == k || b01 == k || b11 == k) {
        val d = distance(l00, l10, l01, l11, s, t, k, pxPerUnit)
        // over the cloud, any ground stands on a drop of bare rock, whatever riser it has of its own
        val cliff = cur == CloudLayer && k != CloudLayer
        val kind = if (cliff) CliffKind else riserKind(k)
        val da =
          if (kind == 1) distance(a00, a10, a01, a11, as, at, k, pxPerUnit)
          else if (kind == 2) distance(b00, b10, b01, b11, bs, bt, k, pxPerUnit)
          else d
        val cover = clamp01(d + 0.5)
        // what lies below carries round this layer and its riser
        if (cur > 0 && shore(cur) != 0) {
          val dd = if (kind != 0) Math.max(d, da) else d
          val wPx = shoreWidth(cur) * pxPerUnit
          val reach =
            if (shoreSoft(cur)) { val f = clamp01((dd + wPx) / wPx); f * f }
            else clamp01(dd + wPx + 0.5)
          over(out, shore(cur), reach * (1 - clamp01(dd + 0.5)))
        }
        // this layer: over what is below, or, if it is the cell's own, cleared to show its tile
        if (k == own) {
          out(0) *= 1 - cover; out(1) *= 1 - cover; out(2) *= 1 - cover; out(3) *= 1 - cover
        } else over(out, base(k), cover)
        if (cover > 0.5) cur = k
        // the step it stands on, below its edge, inked along its foot
        if (kind != 0) {
          val r = clamp01(da + 0.5) * (1 - cover)
          val foot = clamp01(inkPx - da + 0.5)
          over(out, if (cliff) CliffRiser else riser(k), r * (1 - foot))
          over(out, if (cliff) CliffRiserInk else riserInk(k), r * foot)
          if (r > 0.5) cur = k
        }
        // and its line, inside its edge
        if (ink(k) != 0) over(out, ink(k), cover * clamp01(inkPx - d + 0.5))
      }
      k += 1
    }
  }

  /** The signed distance, in pixels, from a point to the edge of the ground of layer k or above
    * (positive inside), from the four cells round it and where it is between them. */
  private def distance(l00: Int, l10: Int, l01: Int, l11: Int, s: Double, t: Double, k: Int,
                       pxPerUnit: Double): Double = {
    val c00 = if (l00 >= k) 1.0 else 0.0; val c10 = if (l10 >= k) 1.0 else 0.0
    val c01 = if (l01 >= k) 1.0 else 0.0; val c11 = if (l11 >= k) 1.0 else 0.0
    val f = (1 - t) * ((1 - s) * c00 + s * c10) + t * ((1 - s) * c01 + s * c11)
    val fs = (1 - t) * (c10 - c00) + t * (c11 - c01)
    val ft = (1 - s) * (c01 - c00) + s * (c11 - c10)
    // On the screen x = (wx - wy) HW and y = (wx + wy) HH display units
    val gx = (fs - ft) / (2 * HW) / pxPerUnit
    val gy = (fs + ft) / (2 * HH) / pxPerUnit
    val g = Math.sqrt(gx * gx + gy * gy)
    if (g < 1e-9) { if (f >= 0.5) 1e4 else -1e4 } else (f - 0.5) / g
  }

  @inline private def clamp01(v: Double): Double = if (v < 0) 0 else if (v > 1) 1 else v

  /** Premultiplied `colour` at coverage `a` over out. */
  @inline private def over(out: Array[Double], colour: Int, a: Double): Unit = {
    if (a <= 0) return
    val k = 1 - a
    out(0) = ((colour >> 16) & 0xFF) / 255.0 * a + out(0) * k
    out(1) = ((colour >> 8) & 0xFF) / 255.0 * a + out(1) * k
    out(2) = (colour & 0xFF) / 255.0 * a + out(2) * k
    out(3) = a + out(3) * k
  }
}
