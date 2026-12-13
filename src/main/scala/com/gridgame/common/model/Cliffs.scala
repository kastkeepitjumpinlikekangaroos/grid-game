package com.gridgame.common.model

/**
 * The rock that stands in masses (a mountain range, a mesa, a wall of basalt, a cliff, a shelf of
 * ice, and the two walls of built stone: sandstone and a crypt's), and how a mass of it is drawn: not
 * a cube a cell, which made of every range a slab with a staircase for an outline, but one rounded
 * solid, the natural ones rising in terraces toward their middle.
 *
 * Its outline on the ground is drawn the way the ground's own edges are ([[GroundEdges]]): it runs
 * where a bilinear blend of the cells' "this rock", one value at each cell's centre, is one half, so
 * a straight run of cells keeps its edge on the cells' own, a corner is rounded and a staircase
 * becomes a curve. That solid is cut into pieces a cell draws by looking at its neighbours
 * (scripts/cliff_art.py draws them, into the tile atlas after the tiles' own columns): a cell is
 * four quarters, one at each corner of its diamond, and what a quarter shows depends only on the
 * three cells that meet it at that corner ([[caseOf]]). Each piece stands inside its own cell's
 * column, so a mass drawn a cell at a time, far to near, sorts among the players exactly as blocks
 * do.
 *
 * A mass rises in levels ([[levels]]): the rock a few cells in from its edge stands a level higher,
 * and what is a few cells in from that edge higher again, each level the same kind of solid standing
 * on the one below. How far in a level begins wanders from place to place, and deep inside a wide
 * mass the highest level breaks up into separate heights, so a range a screen across is not one
 * flat top.
 *
 * Nothing here is a rule of the game: a cell of rock stops whoever walks into it and whatever is shot
 * at it as any block does, wherever its drawn edge runs. Where a corner of a mass is rounded off, the
 * ground beside it shows in the cell's own corner ([[groundUnder]]); where an inside corner is filled,
 * the rock reaches a little way into the open cell's corner, never as far as where anyone stands.
 */
object Cliffs {
  /** The looks a rock can have: the atlas's columns after the tiles' own, seven a look, in this
    * order (scripts/cliff_art.py, LOOKS). */
  final val Mountain = 0
  final val Peak = 1
  final val GrassCliff = 2
  final val MesaRock = 3
  final val BasaltRock = 4
  final val IceShelf = 5
  final val Masonry = 6
  final val CryptStone = 7
  val LookCount = 8

  /** A look's columns: its pieces by case, then the whole top of a cell with rock all round it. */
  val Cases = 6
  val PieceColumns: Int = Cases + 1
  /** A whole top's column, of a look's seven. */
  val TopColumn: Int = Cases

  /** How high each look stands above its foot, in display units (half the atlas's pixels). */
  val heights: Array[Int] = Array(28, 28, 28, 30, 28, 20, 25, 30)

  /** The first of a look's columns in the tile atlas. */
  def column(look: Int): Int = Tile.all.size + look * PieceColumns

  /** How many columns the atlas has: every tile's, then every look's. */
  def atlasColumns: Int = Tile.all.size + LookCount * PieceColumns

  // Each rock's looks, level by level, by tile id; null for a tile that isn't one
  private val looksById: Array[Array[Int]] = {
    val a = new Array[Array[Int]](Tile.all.map(_.id).max + 1)
    a(Tile.Mountain.id) = Array(Mountain, Peak, Peak)
    a(Tile.Cliff.id) = Array(GrassCliff, GrassCliff)
    a(Tile.Mesa.id) = Array(MesaRock, MesaRock)
    a(Tile.Basalt.id) = Array(BasaltRock, BasaltRock)
    a(Tile.IceBlock.id) = Array(IceShelf, IceShelf)
    // built stone: one level, as a wall is
    a(Tile.Wall.id) = Array(Masonry)
    a(Tile.Crypt.id) = Array(CryptStone)
    a
  }
  // Where each level's foot is above the ground, in display units
  private val liftsById: Array[Array[Int]] = looksById.map { ls =>
    if (ls == null) null else ls.scanLeft(0)((lift, look) => lift + heights(look)).init
  }

  /** Whether a tile is rock that is drawn in masses. */
  def is(t: Tile): Boolean = t.id < looksById.length && looksById(t.id) != null

  /** How many levels a mass of the tile can rise in. */
  def levelsOf(t: Tile): Int = looksById(t.id).length

  /** The look of a level (from 1) of a tile's rock. */
  def look(t: Tile, level: Int): Int = looksById(t.id)(level - 1)

  /** How far above the ground a level's foot is, in display units. */
  def lift(t: Tile, level: Int): Int = liftsById(t.id)(level - 1)

  /** How bright a level is drawn, of what its art is: a rock's highest level as painted, each one
    * below it a step darker, so a mass reads as rising toward its middle even where two levels' tops
    * are one colour and only a line parts them. */
  def light(t: Tile, level: Int): Float = 1f - LevelShade * (levelsOf(t) - level)
  private val LevelShade = 0.075f

  /** The top of the highest rock there is, above the ground, in display units: how far above its
    * own cell anything of a mass can be drawn (what stands on it besides: [[crown]]). */
  val Tallest: Int = looksById.filter(_ != null).map(_.map(heights(_)).sum).max

  // ── What stands on a mass ──

  // What grows or lies on each rock's levels: a few props of the map's own, by tile id, level by level
  private val crownsById: Array[Array[Array[Tile]]] = {
    val a = new Array[Array[Array[Tile]]](looksById.length)
    val ledge = Array[Tile](Tile.Rock, Tile.Pine, Tile.Rock, Tile.Pine, Tile.Bush)
    val snow = Array[Tile](Tile.Pine, Tile.Rock, Tile.Pine, Tile.Rock, Tile.Snowman)
    a(Tile.Mountain.id) = Array(ledge, snow, snow)
    val meadow = Array[Tile](Tile.Tree, Tile.Bush, Tile.Rock, Tile.Tree, Tile.Mushroom, Tile.Bush)
    a(Tile.Cliff.id) = Array(meadow, meadow)
    val desert = Array[Tile](Tile.Cactus, Tile.Rock, Tile.Cactus, Tile.Bones, Tile.Rock)
    a(Tile.Mesa.id) = Array(desert, desert)
    val scorched = Array[Tile](Tile.MagmaRock, Tile.CharredTree, Tile.MagmaRock, Tile.Rock)
    a(Tile.Basalt.id) = Array(scorched, scorched)
    val frozen = Array[Tile](Tile.Rock, Tile.Pine, Tile.Rock)
    a(Tile.IceBlock.id) = Array(frozen, frozen)
    // nothing stands on a wall
    a(Tile.Wall.id) = Array(Array.empty[Tile])
    a(Tile.Crypt.id) = Array(Array.empty[Tile])
    a
  }

  /**
   * What stands on the top of cell (x, y) of a mass, whose top is level `level` of `t`'s rock: a
   * prop of the map's own (a boulder, a pine, a cactus), or null, which is most cells. They stand
   * here and there over a wide top, more of them together in some places than in others, so a
   * plateau is somewhere and not a floor; nobody walks there, so they are in nobody's way. The
   * renderer asks only for a cell whose whole top shows, and draws the prop standing on it.
   */
  def crown(t: Tile, level: Int, x: Int, y: Int): Tile = {
    val kinds = crownsById(t.id)(level - 1)
    if (kinds.length == 0) return null
    val chance = CrownSparse + CrownGrove * Math.max(0f, noise(x, y, 6, 4000 + t.id) - 0.5f) * 2f
    val h = hash(x, y, 9000 + level)
    if (h >= chance) null
    else kinds((hash(x, y, 9100) * kinds.length).toInt % kinds.length)
  }
  private val CrownSparse = 0.04f
  private val CrownGrove = 0.3f

  /** Skies under which nobody builds a snowman: the Shogunate's spring (plans/mmo-zones-5-shogunate.md, my
    * call: a mountain's snowy tops there are a snowfield in a country of blossom, and a snowman on them said
    * winter), and the Metropolis's city by night (plans/mmo-zones-6-metropolis.md, my call: its own range is
    * towers, but the Colony's crags and the Shogunate's mountain come in toward its borders, and a snowman
    * standing over a city's canals was nothing a city has); the Arcanum's twilight and the Carnival's rose dusk the
    * same (a mages' country, a fair on its downs, 2026-12-12), and the Ironpeaks' overcast (worked mountains: a miner
    * builds no snowman on his slag, 2026-12-13), and the Reef's daylight (the sea's floor: no snow ever lay on it, the
    * same day). */
  val NoSnowmenUnder: Set[String] = Set("blossom", "cityscape", "arcane", "carnival", "ironpeaks", "reef")

  /** [[crown]] for a cell drawn under `sky` (the sky of the zone whose ground it is: `WorldData.skyOfGround`):
    * under a sky in [[NoSnowmenUnder]] a boulder stands where a snowman would, and everything else as it stands
    * under any other, so no other crown moves. */
  def crown(t: Tile, level: Int, x: Int, y: Int, sky: String): Tile = {
    val c = crown(t, level, x, y)
    if ((c eq Tile.Snowman) && sky != null && NoSnowmenUnder.contains(sky)) Tile.Rock else c
  }

  // ── A cell's four quarters ──

  /** The corners of a cell's diamond, in the order their pieces are in the atlas (a frame each): the
    * back one, the right, the front, the left; and which way each lies along x and y. */
  final val North = 0
  final val East = 1
  final val South = 2
  final val West = 3
  val cornerX: Array[Int] = Array(-1, 1, 1, -1)
  val cornerY: Array[Int] = Array(-1, -1, 1, 1)
  /** The order a cell's quarters are drawn in, far to near: a piece runs on a little under the ones
    * drawn after it. */
  val drawOrder: Array[Int] = Array(North, West, East, South)

  /**
   * Which piece a quarter is, from whether the three cells that meet it at its corner are the same
   * rock at its level: the one across the cell's edge along x, the one along y, and the one across
   * the corner. 0 a rounded corner (neither edge neighbour is rock: two cells that touch only at a
   * corner each round theirs); 1 and 2 a straight edge (one of them is); 3 and 4 the same with the
   * cell across the corner rock too, where the edge turns outward and fills the open cell's corner,
   * half of that this quarter's; 5 all top.
   */
  def caseOf(x: Boolean, y: Boolean, diagonal: Boolean): Int =
    if (x && y) 5
    else if (x) { if (diagonal) 3 else 1 }
    else if (y) { if (diagonal) 4 else 2 }
    else 0

  /**
   * Where a quarter's rock meets the ground in front of it: the part of its foot that faces the
   * camera, as points (x then y, in display units from the middle of the cell's diamond) along it,
   * by corner and then by piece; none for a piece with no such foot (all top, or an edge at the back).
   * It is the line the pieces are drawn to (scripts/cliff_art.py: the blend of the four cells at the
   * corner is one half along it), which the renderer lays a shadow under.
   */
  val footlines: Array[Array[Array[Float]]] = Array.tabulate(4, Cases) { (corner, piece) =>
    val sx = cornerX(corner); val sy = cornerY(corner)
    // along the corner's own axes: s toward the cell across the edge along x, t toward the one along
    // y, the cell's middle at (0, 0) and the cell across the corner at (1, 1)
    val steps = 3
    val st: Seq[(Double, Double)] = piece match {
      case 0 => (0 to steps).map { k => val s = 0.5 * (1 - k.toDouble / steps); (s, 1 - 0.5 / (1 - s)) }
      case 1 => Seq((0.0, 0.5), (0.5, 0.5))
      case 2 => Seq((0.5, 0.0), (0.5, 0.5))
      case 3 => (0 to steps).map { k => val s = (1 - Math.sqrt(0.5)) * k / steps; (s, 0.5 / (1 - s)) }
      case 4 => (0 to steps).map { k => val t = (1 - Math.sqrt(0.5)) * k / steps; (0.5 / (1 - t), t) }
      case _ => Seq.empty
    }
    val hw = com.gridgame.common.Constants.ISO_HALF_W; val hh = com.gridgame.common.Constants.ISO_HALF_H
    val pts = st.map { case (s, t) => (((s * sx - t * sy) * hw).toFloat, ((s * sx + t * sy) * hh).toFloat) }
    // the rock is on the cell's own side of the line, but for a fillet, where it is on the side away
    // from the open cell: a stretch faces the camera where the way out of the rock is down the screen
    val open: (Float, Float) = piece match {
      case 3 => ((-sy * hw).toFloat, (sy * hh).toFloat)
      case 4 => ((sx * hw).toFloat, (sx * hh).toFloat)
      case _ => (0f, 0f)
    }
    val facing = pts.sliding(2).map {
      case Seq((x0, y0), (x1, y1)) =>
        val mx = (x0 + x1) / 2; val my = (y0 + y1) / 2
        var nx = -(y1 - y0); var ny = x1 - x0
        val outX = if (piece >= 3) open._1 - mx else mx; val outY = if (piece >= 3) open._2 - my else my
        if (nx * outX + ny * outY < 0) { nx = -nx; ny = -ny }
        ny > 0.12f * Math.hypot(nx, ny).toFloat
      case _ => false
    }.toArray
    val first = facing.indexOf(true); val last = facing.lastIndexOf(true)
    if (first < 0) Array.emptyFloatArray
    else pts.slice(first, last + 2).flatMap { case (x, y) => Seq(x, y) }.toArray
  }

  // ── Levels ──

  /** What [[levels]] keeps of a cell: its level in the low bits (0 for a cell that isn't rock), and
    * whether it is on the edge of its mass. */
  final val LevelMask = 0x0F
  final val Edge = 0x10

  // How far in from the edge of a level the next begins: no nearer than Ledge, and by Wander more
  // from place to place
  private val Ledge = 2.2f
  private val Wander = 2.4f
  // Deep inside the highest level it stands only where a second noise is over Break, further in
  // than Solid
  private val Solid = 7.0f
  private val Break = 0.46f

  /**
   * Every cell's level, a row at a time: 0 for a cell that isn't rock, 1 for rock at the edge of its
   * mass, more further in. A mass is the cells of one tile that touch; the map's edge is the edge of
   * a mass.
   */
  def levels(world: WorldData): Array[Byte] = levels(world, world.tileIds())

  /** The same, for whoever has read every cell's tile's id already (`WorldData.tileIds`). */
  def levels(world: WorldData, ids: Array[Byte]): Array[Byte] = levels(world, ids, 0, 0, world.width - 1, world.height - 1)

  /** The same for the cells (x0, y0) to (x1, y1) of a map alone, as if nothing lay past them: what
    * a picture of a part of a map draws (the menus'), in which a mass ends where the picture does.
    * Still a value for every cell of the map, 0 for those outside. */
  def levels(world: WorldData, x0: Int, y0: Int, x1: Int, y1: Int): Array[Byte] = levels(world, world.tileIds(), x0, y0, x1, y1)

  // Whether a tile is rock, and how many levels its rock has, by its id as a byte holds it
  private val rockById: Array[Boolean] = Array.tabulate(256)(id => id < looksById.length && looksById(id) != null)
  private val levelsById: Array[Int] = Array.tabulate(256)(id => if (rockById(id)) looksById(id).length else 0)

  /**
   * **Every pass after the first is over the cells of rock alone**, kept as a list in the map's order (and
   * over those of a level alone, from the second level up): a zone of the MMO's world four times as wide is
   * nine million cells, an eighth of them rock, and each level takes six passes. Passing over every cell of
   * the map each time, with a copy of the map's tiles to ask, a zone 3,200 a side took 350 ms and 80 MB while
   * it ran; so, 125 ms (90 with the ids in hand) and 55 MB (2026-12-11), every cell's level what it was on
   * every map there is.
   */
  private def levels(world: WorldData, ids: Array[Byte], x0: Int, y0: Int, x1: Int, y1: Int): Array[Byte] = {
    val w = world.width; val h = world.height
    val out = new Array[Byte](w * h)
    var cells = new Array[Int](1024)
    var n = 0
    var y = Math.max(0, y0)
    val yEnd = Math.min(h - 1, y1); val xEnd = Math.min(w - 1, x1)
    while (y <= yEnd) {
      var x = Math.max(0, x0)
      while (x <= xEnd) {
        val i = y * w + x
        if (rockById(ids(i) & 0xFF)) {
          out(i) = 1
          if (n == cells.length) cells = java.util.Arrays.copyOf(cells, n * 2)
          cells(n) = i
          n += 1
        }
        x += 1
      }
      y += 1
    }
    if (n == 0) return out
    // (read only at a cell of the level in hand, which that level's first pass has written)
    val depth = new Array[Float](w * h)
    var level = 1
    while (level <= MaxLevels) {
      deepen(ids, out, depth, w, h, level, cells, n)
      if (level == 1) {
        var k = 0
        while (k < n) {
          val i = cells(k)
          // (a cell that rose has its depth kept below zero)
          if (Math.abs(depth(i)) < 1.5f) out(i) = (out(i) | Edge).toByte
          k += 1
        }
      }
      // the cells that rose are the next level's, in the same order
      var m = 0
      var k = 0
      while (k < n) {
        if ((out(cells(k)) & LevelMask) > level) { cells(m) = cells(k); m += 1 }
        k += 1
      }
      n = m
      if (n == 0) level = MaxLevels
      level += 1
    }
    out
  }

  private val MaxLevels: Int = looksById.filter(_ != null).map(_.length).max

  /** How far each cell of `level` (the first `n` of `cells`, in the map's order) is inside it (1 at its
    * edge, by the cells' own steps and a little more across a corner), into `depth`; and every cell far
    * enough in is put up a level, if its rock has one. */
  private def deepen(ids: Array[Byte], out: Array[Byte], depth: Array[Float], w: Int, h: Int, level: Int,
                     cells: Array[Int], n: Int): Unit = {
    val Diag = 1.4142f
    @inline def in(i: Int): Boolean = (out(i) & LevelMask) >= level
    // a neighbour's part in a cell's depth: outside the cell's level (or the map), the cell is at
    // the edge; inside, a step further in than it
    @inline def from(x: Int, y: Int, id: Byte, step: Float): Float = {
      if (x < 0 || y < 0 || x >= w || y >= h) step
      else {
        val j = y * w + x
        if (in(j) && ids(j) == id) depth(j) + step else step
      }
    }
    var k = 0
    while (k < n) {
      val i = cells(k)
      val x = i % w; val y = i / w
      val id = ids(i)
      // from the cells already passed; the pass back takes the rest
      depth(i) = Math.min(Math.min(from(x - 1, y, id, 1f), from(x, y - 1, id, 1f)),
        Math.min(from(x - 1, y - 1, id, Diag), from(x + 1, y - 1, id, Diag)))
      k += 1
    }
    k = n - 1
    while (k >= 0) {
      val i = cells(k)
      val x = i % w; val y = i / w
      val id = ids(i)
      var d = depth(i)
      d = Math.min(d, Math.min(from(x + 1, y, id, 1f), from(x, y + 1, id, 1f)))
      d = Math.min(d, Math.min(from(x + 1, y + 1, id, Diag), from(x - 1, y + 1, id, Diag)))
      depth(i) = d
      k -= 1
    }
    // which cells rise: below zero in `depth` from here on marks one that does
    k = 0
    while (k < n) {
      val i = cells(k)
      val tile = ids(i) & 0xFF
      val top = levelsById(tile)
      val d = depth(i)
      var up = false
      if (level < top) {
        val x = i % w; val yy = i / w
        up = d >= Ledge + Wander * noise(x, yy, 5, level * 31 + tile)
        // the highest level, deep inside: only where it rises again
        if (up && level + 1 == top && d > Solid) up = noise(x, yy, 7, level * 57 + tile + 1000) > Break
      }
      // kept apart from the depths by its sign: a cell that rises, and how deep it is
      depth(i) = if (up) -d else d
      k += 1
    }
    // tidied: a pit a cell across in what rises is filled (a ledge's width in from the edge), and a
    // cell that rises with at most one beside it doesn't. Twice, so a spur two cells long goes too
    var pass = 0
    while (pass < 2) {
      k = 0
      while (k < n) {
        val i = cells(k)
        val x = i % w; val y = i / w
        val id = ids(i)
        @inline def rises(nx: Int, ny: Int): Boolean =
          nx >= 0 && ny >= 0 && nx < w && ny < h && { val j = ny * w + nx; in(j) && ids(j) == id && depth(j) < 0 }
        val beside = (if (rises(x - 1, y)) 1 else 0) + (if (rises(x + 1, y)) 1 else 0) +
          (if (rises(x, y - 1)) 1 else 0) + (if (rises(x, y + 1)) 1 else 0)
        val d = depth(i)
        if (d < 0 && beside <= 1) depth(i) = -d
        else if (d >= 2f && beside >= 3 && level < levelsById(id & 0xFF)) depth(i) = -d
        k += 1
      }
      pass += 1
    }
    k = 0
    while (k < n) {
      val i = cells(k)
      if (depth(i) < 0) out(i) = ((out(i) & ~LevelMask) | (level + 1)).toByte
      k += 1
    }
  }

  /** A value from 0 to 1 that changes smoothly from cell to cell, `grain` cells across a swell. */
  private def noise(x: Int, y: Int, grain: Int, salt: Int): Float = {
    val gx = Math.floorDiv(x, grain); val gy = Math.floorDiv(y, grain)
    val fx = smooth((x - gx * grain) / grain.toFloat); val fy = smooth((y - gy * grain) / grain.toFloat)
    val a = hash(gx, gy, salt); val b = hash(gx + 1, gy, salt)
    val c = hash(gx, gy + 1, salt); val d = hash(gx + 1, gy + 1, salt)
    (a + (b - a) * fx) * (1 - fy) + (c + (d - c) * fx) * fy
  }

  @inline private def smooth(t: Float): Float = t * t * (3 - 2 * t)

  @inline private def hash(x: Int, y: Int, salt: Int): Float = {
    var h = x * 374761393 + y * 668265263 + salt * 1911520717
    h = (h ^ (h >>> 13)) * 1274126177
    ((h ^ (h >>> 16)) & 0xFFFF) * (1f / 65535f)
  }

  // ── The ground under a mass's corners ──

  /**
   * What lies flat under cell (x, y) of rock and shows where its corners are rounded off, or null
   * where nothing does. Ground shows only at a rounded corner, which is one neither of whose two
   * edge neighbours is the cell's own rock (along a straight edge the rock fills its cell, and an
   * inside corner it fills past): so it is the first ground or pool among the neighbours at such
   * corners, in front of the cell before behind it (a prop's own ground for a prop); with none of
   * those but something else on the map there (a wall, other rock), the rock's own ground; and
   * null for a cell with no rounded corner, or with nothing but the map's edge at them, where the
   * sky shows. Allocates nothing.
   */
  def groundUnder(world: WorldData, x: Int, y: Int): Tile = {
    val t = world.getTile(x, y)
    val south = !same(world, x, y + 1, t); val east = !same(world, x + 1, y, t)
    val west = !same(world, x - 1, y, t); val north = !same(world, x, y - 1, t)
    var onMap = false
    // each neighbour that is at a rounded corner: the next one round the cell is open too
    if (south && (east || west)) {
      val g = flatAt(world, x, y + 1); if (g != null) return g
      onMap |= y + 1 < world.height
    }
    if (east && (south || north)) {
      val g = flatAt(world, x + 1, y); if (g != null) return g
      onMap |= x + 1 < world.width
    }
    if (west && (south || north)) {
      val g = flatAt(world, x - 1, y); if (g != null) return g
      onMap |= x > 0
    }
    if (north && (east || west)) {
      val g = flatAt(world, x, y - 1); if (g != null) return g
      onMap |= y > 0
    }
    if (onMap) t.ground else null
  }

  @inline private def same(world: WorldData, x: Int, y: Int, t: Tile): Boolean =
    x >= 0 && y >= 0 && x < world.width && y < world.height && (world.tiles(y)(x) eq t)

  /** The ground or pool at cell (x, y), a prop's own ground for a prop; null for anything else, or
    * off the map. */
  @inline private def flatAt(world: WorldData, x: Int, y: Int): Tile = {
    if (x < 0 || y < 0 || x >= world.width || y >= world.height) null
    else {
      val n = world.tiles(y)(x)
      val f = n.form
      if ((f eq TileForm.Ground) || (f eq TileForm.Pool)) n
      else if (f eq TileForm.Prop) n.ground
      else null
    }
  }
}
