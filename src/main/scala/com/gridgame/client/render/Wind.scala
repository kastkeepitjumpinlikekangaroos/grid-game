package com.gridgame.client.render

/**
 * The wind over the world, as everything that leans with it asks it (render/CLAUDE.md, *The wind*): the
 * trees, bushes, reeds and crops of the terrain (world/TerrainPainter), a landmark that says it sways
 * (LandmarkDef.sway: a balloon on its tether, a banner, a kite), the clouds' shadows over the ground
 * (world/CloudShadowPainter) and what the wildlife drifts on (Wildlife).
 *
 * It blows across the screen from left to right, a little down it, in **gusts that travel**: a gust is a
 * band lying across the wind, and passes over a wood as a wave, the trees it has reached leaning and
 * shaking while those ahead of it still stand quiet. [[lean]] is how far something at a point of the
 * world leans at a moment, from upright (0) to all the way over (1): the gust's strength there, and on top
 * of it a quick shake of its own, each thing in its own time by where it stands. A function of the place and the time alone: nothing is kept, so a thing
 * off the screen for a minute comes back into the same wind, two clients see the same gust, and the
 * golden frames' stopped clock stops it.
 *
 * Its sines are read from a table (a few thousand props ask every frame, where a `Math.sin` each would be
 * a tenth of a frame's making), and it allocates nothing.
 */
object Wind {
  /** Which way it blows over the map, in cells a second along x and y: toward more x and less y, which is
    * to the right across the screen, and a little toward more of both, which is down it. */
  val BlowX = 2.6f
  val BlowY = -1.9f

  private val TableBits = 10
  private val TableSize = 1 << TableBits
  private val TableMask = TableSize - 1
  private val table: Array[Float] = Array.tabulate(TableSize)(i => Math.sin(i * 2 * Math.PI / TableSize).toFloat)
  private val Turns = (TableSize / (2 * Math.PI)).toFloat

  /** The sine of `radians`, to the table's step (a third of a degree): for things that sway. */
  @inline def sin(radians: Float): Float = table((radians * Turns).toInt & TableMask)

  // A gust: two waves along the wind, a long slow one and a shorter one over it, so no two gusts are alike
  private val LongWave = 0.085f     // radians a cell along the wind
  private val ShortWave = 0.23f
  private val LongPace = 0.52f      // radians a second
  private val ShortPace = 1.31f
  // ...and across it a slow waver, so a gust's front isn't a ruled line
  private val Across = 0.05f
  // The shake of a thing in a gust: about a second and a half a swing
  private val Shake = 4.1f

  /** The time the wind is asked for, in seconds, from the frame's clock: taken round every hour, so a float
    * holds it to the millisecond. */
  @inline def seconds(clockMs: Long): Float = Math.floorMod(clockMs, 3600000L) / 1000f

  /**
   * How strongly the wind is blowing at (wx, wy) at `t` seconds ([[seconds]]): 0 in a lull to 1 in the middle
   * of a gust.
   */
  def gust(wx: Float, wy: Float, t: Float): Float = {
    // how far along the wind the point is (in its own cells), and how far across it
    val along = wx * 0.81f - wy * 0.59f
    val across = wx * 0.59f + wy * 0.81f
    val g = 0.5f + 0.34f * sin(along * LongWave - t * LongPace + sin(across * Across) * 1.3f) +
      0.16f * sin(along * ShortWave - t * ShortPace + 1.7f)
    if (g < 0f) 0f else if (g > 1f) 1f else g
  }

  /**
   * How far something standing at (wx, wy) leans at `t` seconds, from 0 (upright) to 1 (all the way over,
   * downwind): a little always, more in a gust, and shaking as it leans, each thing in its own time.
   */
  def lean(wx: Float, wy: Float, t: Float): Float = {
    val g = gust(wx, wy, t)
    val own = wx * 1.37f + wy * 2.11f
    (0.1f + 0.55f * g) + (0.1f + 0.25f * g) * sin(t * Shake + own)
  }

  // ── What of the terrain leans with it ──

  /** How far the top of each tile's art leans in the strongest gust, in units, by the tile's id: nought for
    * everything that isn't a plant or a cloth (most of them). A tree's crown goes a few units over and its
    * foot stays where it is; reeds and bamboo go further, a bush and a dead tree hardly at all. */
  private val sways: Array[Float] = {
    import com.gridgame.common.model.Tile
    val out = new Array[Float](256)
    def set(t: Tile, units: Float): Unit = if (t.id >= 0 && t.id < out.length) out(t.id) = units
    set(Tile.Tree, 2.6f); set(Tile.Maple, 2.6f); set(Tile.Sakura, 2.6f); set(Tile.JungleTree, 2.4f)
    set(Tile.Palm, 3.4f); set(Tile.Bamboo, 3.6f); set(Tile.Reeds, 3.0f); set(Tile.GiantFlower, 2.6f)
    set(Tile.Pine, 2.0f); set(Tile.Cypress, 2.0f); set(Tile.Mangrove, 1.4f); set(Tile.Bush, 1.2f)
    set(Tile.DeadTree, 0.9f); set(Tile.CharredTree, 0.7f); set(Tile.Thorns, 0.8f)
    set(Tile.Banner, 2.0f); set(Tile.Scarecrow, 0.8f)
    // the Reef's kelp, tall weed standing as the sea left it, swaying as it did in the water (its coral stands stiff)
    set(Tile.Kelp, 3.8f)
    out
  }

  /** How far the top of the art of the tile with this id leans in the strongest gust, in units: nought for one
    * the wind doesn't move. */
  @inline def swayOf(tileId: Int): Float = sways(tileId & 0xFF)
}
