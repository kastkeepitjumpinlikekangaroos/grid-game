package com.gridgame.client.render
package world

import com.gridgame.client.gl.RenderQuality
import com.gridgame.common.model.{Cliffs, Tile, WorldData}

/**
 * The rock that stands in masses (mountain, cliff, mesa, basalt, ice: Cliffs in common/model, which
 * has how a mass is one rounded solid rising in levels, and how it is cut into pieces a cell can
 * draw). A cell of it is drawn in the depth pass where a block would be, a level at a time from the
 * ground up: a cell with its rock all round it at a level is that level's whole top, one quad, as
 * the ground's diamonds are; a cell at the level's edge is four pieces, one for each corner of its
 * diamond, picked by the three cells that meet it there, the back one first and the front one last.
 * A level a cell's next level covers whole isn't drawn.
 *
 * Every piece stands inside its own cell's column, so drawn a diagonal at a time among the players,
 * as blocks are, a mass covers whoever stands behind it and is covered by whoever stands in front.
 *
 * The levels are worked out once for a map (40-80ms for a zone of the MMO's world, a few for an
 * arena), with which cells have a level all round them and what stands on each, by whoever loads the
 * map and on its thread, never this one's (TerrainTables): nothing of a mass changes while a match is
 * played. A frame reads a cell's from them, and for a cell at a level's edge the three cells at each
 * of its corners: nothing is allocated.
 */
private[render] final class CliffPainter(ctx: RenderContext) {
  import ctx._

  private var world: WorldData = _
  private var w = 0
  private var h = 0
  // The map's levels, which of each cell's have that level all round it (its whole top is that
  // level's), what stands on its top and the ground that shows under it where its corners are rounded
  // off: worked out once a map, off this thread (TerrainTables), so a frame asks each cell on screen
  // for a byte or two, not its eight neighbours a level
  private var levels: Array[Byte] = _
  private var whole: Array[Byte] = _
  private var crowns: Array[Byte] = _
  private var grounds: Array[Byte] = _
  private val cellH = com.gridgame.common.Constants.TILE_CELL_HEIGHT

  private def ensure(world: WorldData): Unit = {
    if (world ne this.world) {
      this.world = world
      w = world.width; h = world.height
      val tables = TerrainTables.of(world)
      levels = tables.levels
      whole = tables.whole
      crowns = tables.crowns
      grounds = tables.grounds
    }
  }

  /** Whether cell (x, y) is `tile`'s rock at `level` or above. */
  @inline private def in(x: Int, y: Int, tile: Tile, level: Int): Boolean =
    x >= 0 && y >= 0 && x < w && y < h && {
      val i = y * w + x
      (levels(i) & Cliffs.LevelMask) >= level && (world.tiles(y)(x) eq tile)
    }

  /** The ground that shows under cell (x, y) of a cliff, where its corners are rounded off: null
    * for a cell that shows none, which is most of a mass. */
  def groundUnder(world: WorldData, x: Int, y: Int): Tile = {
    ensure(world)
    val id = TerrainTables.tileIdIn(grounds(y * w + x))
    if (id >= 0) Tile.byId(id) else null
  }

  /** Cell (wx, wy), which is `tile`, a cliff: every level of it that shows, from the ground up. */
  def draw(world: WorldData, wx: Int, wy: Int, tile: Tile): Unit = {
    ensure(world)
    val top = levels(wy * w + wx) & Cliffs.LevelMask
    if (top == 0) return
    beginSprites()
    val sx = worldToScreenX(wx, wy).toFloat
    val sy = worldToScreenY(wx, wy).toFloat
    val bits = whole(wy * w + wx)
    var level = 1
    while (level <= top) {
      // under the next level's whole top, nothing of this one shows
      if (level == top || (bits & (1 << level)) == 0) {
        val look = Cliffs.look(tile, level)
        val lift = Cliffs.lift(tile, level).toFloat
        val column = Cliffs.column(look)
        val light = Cliffs.light(tile, level)
        if ((bits & (1 << (level - 1))) != 0) {
          val height = Cliffs.heights(look).toFloat
          // which of its four whole tops by a rule that doesn't come round along a row: what lies on
          // one would be a lattice over a plateau
          GLTileRenderer.drawTop(spriteBatch, column + Cliffs.TopColumn, Tile.scatteredAt(wx, wy), height, sx, sy - lift, light)
          // and what stands on it, if this is as high as the cell goes
          val crown = TerrainTables.tileIdIn(crowns(wy * w + wx))
          if (level == top && crown >= 0) {
            val variant = Tile.scatteredAt(wx, wy) % GLTileRenderer.getNumFrames
            val region = GLTileRenderer.getTrimmedRegion(crown, variant)
            if (region != null) {
              val trim = GLTileRenderer.getTrimTopPx(crown, variant)
              val x = sx - HW; val y = sy - (cellH - HH) + trim - lift - height
              val sway = if (RenderQuality.wind && living) Wind.swayOf(crown) else 0f
              if (sway == 0f) spriteBatch.draw(region, x, y, tileW, tileCellH - trim, light, light, light, 1f)
              else {
                // a pine on a mountain's top leans with the wind as one on the ground does (TerrainPainter)
                val over = sway * Wind.lean(wx.toFloat, wy.toFloat, Wind.seconds(frameTimeMs)) * (tileCellH - trim) / tileCellH
                spriteBatch.drawQuad(region.texture,
                  x + over, y, region.u, region.v,
                  x + tileW + over, y, region.u2, region.v,
                  x + tileW, y + tileCellH - trim, region.u2, region.v2,
                  x, y + tileCellH - trim, region.u, region.v2,
                  light, light, light, 1f)
              }
            }
          }
        } else {
          val left = sx - HW
          val topY = sy - (cellH - HH) - lift
          var k = 0
          while (k < 4) {
            val corner = Cliffs.drawOrder(k)
            val dx = Cliffs.cornerX(corner); val dy = Cliffs.cornerY(corner)
            val piece = Cliffs.caseOf(in(wx + dx, wy, tile, level), in(wx, wy + dy, tile, level), in(wx + dx, wy + dy, tile, level))
            GLTileRenderer.drawPiece(spriteBatch, column + piece, corner, left, topY, light)
            k += 1
          }
        }
      }
      level += 1
    }
  }

  private val shadowXs = new Array[Float](4)
  private val shadowYs = new Array[Float](4)
  // as a block's shadow on the ground beside it: this deep, this dark
  private val ShadowDepth = 5f
  private val ShadowAlpha = 0.22f

  /** The shadow a mass lays on the ground along its foot, where that faces the camera: under cell
    * (wx, wy) of it, if it is at the mass's edge. A band below the line the pieces' feet are drawn
    * to (Cliffs.footlines), so it follows the mass round its corners; what of it falls under the
    * rock itself the rock is then drawn over. The caller has the shapes begun. */
  def drawFootShadow(world: WorldData, wx: Int, wy: Int, tile: Tile): Unit = {
    ensure(world)
    if ((levels(wy * w + wx) & Cliffs.Edge) == 0) return
    val sx = worldToScreenX(wx, wy).toFloat
    val sy = worldToScreenY(wx, wy).toFloat
    var corner = 1 // the right, the front and the left: the back corner's foot faces away
    while (corner < 4) {
      val dx = Cliffs.cornerX(corner); val dy = Cliffs.cornerY(corner)
      val piece = Cliffs.caseOf(in(wx + dx, wy, tile, 1), in(wx, wy + dy, tile, 1), in(wx + dx, wy + dy, tile, 1))
      val line = Cliffs.footlines(corner)(piece)
      var i = 0
      while (i + 3 < line.length) {
        shadowXs(0) = sx + line(i); shadowYs(0) = sy + line(i + 1)
        shadowXs(1) = sx + line(i + 2); shadowYs(1) = sy + line(i + 3)
        shadowXs(2) = shadowXs(1); shadowYs(2) = shadowYs(1) + ShadowDepth
        shadowXs(3) = shadowXs(0); shadowYs(3) = shadowYs(0) + ShadowDepth
        shapeBatch.fillPolygon(shadowXs, shadowYs, 4, 0.0f, 0.0f, 0.03f, ShadowAlpha)
        i += 2
      }
      corner += 1
    }
  }

  def dispose(): Unit = { world = null; levels = null; whole = null; crowns = null; grounds = null }
}
