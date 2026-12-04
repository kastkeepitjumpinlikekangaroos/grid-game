package com.gridgame.client.render
package world

import com.gridgame.client.gl.RenderQuality

/**
 * The shadows of clouds crossing the ground (render/CLAUDE.md, *A world that lives*): in a zone of the MMO's
 * world under an open daylight sky (Backgrounds' `cloudShadows`: not a night, a dusk, a canopy or a city's
 * rain), big soft patches of shade drifting over everything with the wind, a few on the screen at a time.
 *
 * **They are shade in the light map, not paint over the scene** (LightSystem.addShade): the ambient light a
 * little less and a little bluer under each, so the ground, what stands on it and whoever walks under one are
 * shaded alike, and a patch a third of the screen across is a quarter-size oval in a quarter-size target.
 * Painted over the scene the same patches were a few million blended pixels a frame at a 4K display's own
 * lines. So there are none at Low, which has no light map; and none where the wind doesn't blow.
 *
 * **Where each is, is a function of the place and the time**: the sky is a lattice of plots [[Plot]] cells
 * square, each with a cloud or none by a hash of it, and the whole lattice drifts downwind (Wind.BlowX, BlowY, a
 * fifth of a gust's pace). Nothing is kept from frame to frame, and nothing allocated.
 */
private[render] final class CloudShadowPainter(ctx: RenderContext) {
  import ctx._
  import CloudShadowPainter._

  /** This frame's shade, to the light map: after the frame's lights are cleared, before they are drawn. */
  def cast(): Unit = {
    if (!living || !RenderQuality.wind || !RenderQuality.lighting || !background.cloudShadows) return
    val t = Wind.seconds(frameTimeMs)
    val driftX = Wind.BlowX * Drift * t
    val driftY = Wind.BlowY * Drift * t
    val i0 = Math.floor((viewStartX - driftX - Reach) / Plot).toInt
    val i1 = Math.floor((viewEndX - driftX + Reach) / Plot).toInt
    val j0 = Math.floor((viewStartY - driftY - Reach) / Plot).toInt
    val j1 = Math.floor((viewEndY - driftY + Reach) / Plot).toInt
    var j = j0
    while (j <= j1) {
      var i = i0
      while (i <= i1) {
        val h = Wildlife.mix(i, j, 911)
        if ((h & 0xFF) < Share) {
          val wx = (i + 0.2f + 0.6f * ((h >>> 8) & 0xFF) / 255f) * Plot + driftX
          val wy = (j + 0.2f + 0.6f * ((h >>> 16) & 0xFF) / 255f) * Plot + driftY
          val r = Least + (Most - Least) * ((h >>> 24) & 0xFF) / 255f
          val sx = worldToScreenX(wx, wy).toFloat
          val sy = worldToScreenY(wx, wy).toFloat
          // a round of cloud over the map is an oval on the screen, twice as wide as tall: longer across the wind
          val rx = r * HW * 1.9f; val ry = r * HH * 1.5f
          if (sx > -rx && sx < canvasW + rx && sy > -ry && sy < canvasH + ry)
            lightSystem.addShade(sx, sy, rx, ry, Depth * (0.75f + 0.25f * ((h >>> 12) & 0xF) / 15f))
        }
        i += 1
      }
      j += 1
    }
  }
}

private[render] object CloudShadowPainter {
  /** The sky's plots, in cells: a cloud in most of them. */
  val Plot = 44f
  /** Of 256 plots, how many have a cloud. */
  val Share = 150
  /** A cloud's shadow, in cells from its middle to its edge: from the least to the most. */
  val Least = 7f
  val Most = 12f
  /** How far past the cells on the screen a cloud's middle may be and its shadow still reach them. */
  val Reach = 16f
  /** How much less the ambient light is at a shadow's middle. */
  val Depth = 0.2f
  /** How fast the clouds go, as a share of the wind's own pace over the map. */
  val Drift = 0.2f
}
