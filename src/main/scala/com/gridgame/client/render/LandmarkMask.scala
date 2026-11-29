package com.gridgame.client.render

import java.nio.ByteBuffer

/**
 * Where a landmark's picture is solid (world/LandmarkPainter: it fades while it hides us), as a grid of
 * [[LandmarkMask.Units]]-unit cells over the picture, each solid where most of its texels are. Asked of a
 * box over the picture, it says how much of the box the picture covers ([[share]]): so a landmark fades only
 * where its art is over us, and not while we stand in an arch's opening, under a horse's belly or between a
 * colossus's legs, where the picture is clear and we are seen through it. A box round the picture's solid
 * part (`body`, which a rectangle can only approximate) faded it there, and a box cut down to keep clear of
 * the openings left us hidden without a fade behind the parts it cut.
 *
 * Made from the picture's decoded pixels by whoever decodes it (LandmarkSprites), kept with its kind for as
 * long as the kind is drawn, and asked every frame by the render thread: it allocates nothing.
 */
final class LandmarkMask(val cols: Int, val rows: Int, solid: Array[Boolean]) {
  import LandmarkMask.Units

  /** Whether the cell (col, row) of the grid is solid; nothing outside the picture is. */
  def solidAt(col: Int, row: Int): Boolean =
    col >= 0 && row >= 0 && col < cols && row < rows && solid(row * cols + col)

  /** How much of the box from (x0, y0) to (x1, y1), in units from the picture's top left, the picture covers:
    * the share of the grid's cells whose middles fall in the box that are solid, 0 to 1 (0 for a box that
    * takes in no cell's middle). */
  def share(x0: Float, y0: Float, x1: Float, y1: Float): Float = {
    val c0 = Math.max(0, Math.ceil(x0 / Units - 0.5).toInt)
    val c1 = Math.min(cols - 1, Math.floor(x1 / Units - 0.5).toInt)
    val r0 = Math.max(0, Math.ceil(y0 / Units - 0.5).toInt)
    val r1 = Math.min(rows - 1, Math.floor(y1 / Units - 0.5).toInt)
    // Cells off the picture count as clear, in the box's own count
    val all = Math.max(0, Math.floor(x1 / Units - 0.5).toInt - Math.ceil(x0 / Units - 0.5).toInt + 1) *
      Math.max(0, Math.floor(y1 / Units - 0.5).toInt - Math.ceil(y0 / Units - 0.5).toInt + 1)
    if (all == 0) return 0f
    var n = 0
    var r = r0
    while (r <= r1) {
      var c = c0
      while (c <= c1) {
        if (solid(r * cols + c)) n += 1
        c += 1
      }
      r += 1
    }
    n.toFloat / all
  }
}

object LandmarkMask {
  /** How many of the world's units a cell of the grid is across. */
  val Units = 4

  /** A cell is solid where at least this share of its texels are. */
  private val SolidShare = 0.5f
  /** ...and a texel is solid where its alpha is over this. */
  private val SolidAlpha = 128

  /**
   * The mask of the picture whose RGBA texels, `texW` across a row and `texH` rows, are `px` (the landmark at
   * the left, `artW` units of it at `scale` texels a unit; its glow, if it has one, to the right of that, which
   * is light and hides nobody).
   */
  def of(px: ByteBuffer, texW: Int, texH: Int, artW: Int, artH: Int, scale: Int): LandmarkMask = {
    val step = Units * scale
    val cols = (artW + Units - 1) / Units
    val rows = (artH + Units - 1) / Units
    val solid = new Array[Boolean](cols * rows)
    val artTexW = Math.min(texW, artW * scale)
    var r = 0
    while (r < rows) {
      var c = 0
      while (c < cols) {
        var n = 0
        var all = 0
        var y = r * step
        while (y < Math.min(texH, (r + 1) * step)) {
          var x = c * step
          while (x < Math.min(artTexW, (c + 1) * step)) {
            all += 1
            if ((px.get((y * texW + x) * 4 + 3) & 0xFF) > SolidAlpha) n += 1
            x += 1
          }
          y += 1
        }
        solid(r * cols + c) = all > 0 && n >= all * SolidShare
        c += 1
      }
      r += 1
    }
    new LandmarkMask(cols, rows, solid)
  }
}
