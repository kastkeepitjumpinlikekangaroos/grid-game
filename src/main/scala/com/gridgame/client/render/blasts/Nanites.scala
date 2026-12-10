package com.gridgame.client.render.blasts

import GLBlastRenderers._
import BlastKit._
import Pieces._
import Toon._

/** Nanites, the Nanoswarm's: its bolt bursting into a spray of little inked cubes that rain down and blink out, and
  * its slam a hex grid flashing over the ground as the swarm is flung out of it and spirals away. */
private[blasts] object Nanites {
  private val NANO = pal(0x04302A, 0x1A8A6E, 0x40D9A6, 0xA8FFE0, 0xFFFFFF)
  private val SPARK_NANO = pal(0x04302A, 0, 0, 0x7AFFD8, 0xF0FFFA)

  /**
   * A swarm of `n` cubes over [t0, t1]: `spiral` flings them out to `reach` of the footprint, circling there as they
   * rise and scatter; otherwise they burst up and out on arcs and rain down, bouncing once. Each blinks now and then
   * and shrinks away at the end.
   */
  private def swarm(n0: Int, t0: Float, t1: Float, reach: Float, lift: Float, size: Float, spiral: Boolean, sd: Int): Unit = {
    if (layer != AIR) return
    val u = seg(T, t0, t1)
    if (u <= 0f || u >= 1f) return
    val n = Math.max(4, (n0 * det + 0.5f).toInt)
    val s0 = seed * 13 + sd * 71
    val epoch = (MS / 85f).toInt
    var i = 0
    while (i < n) {
      val hA = hash(s0, i * 3); val hB = h01(s0, i * 3 + 1); val hC = h01(s0, i * 3 + 2)
      val v = seg(u, 0.12f * hC, 1f)
      if (v > 0f && v < 1f) {
        var x = 0f; var y = 0f
        if (spiral) {
          val dir = if ((i & 1) == 0) 1f else -1f
          val out = easeOut3(Math.min(1f, v * 2.6f))
          val th = (i + 0.5f * hA) * TWO_PI / n + dir * v * 3.4f
          val rr = reach * (0.35f + 0.65f * hB) * out
          x = gx(cosf(th), rr); y = gy(sinf(th), rr) - (6f + lift * v + 5f * sinf(MS * 0.01f + i)) * k * out
        } else {
          val th = (i + 0.5f * hA) * TWO_PI / n
          val land = 0.5f + 0.2f * hC
          val rr = 0.05f + reach * (0.4f + 0.6f * hB) * easeOut(Math.min(1f, v / land))
          val z = if (v < land) { val w = v / land; lift * k * (0.6f + 0.4f * hB) * 4f * w * (1f - w) }
                  else { val w = Math.min(1f, (v - land) / 0.2f); lift * k * 0.2f * 4f * w * (1f - w) }
          x = gx(cosf(th), rr); y = gy(sinf(th), rr) - z - 2f * k
        }
        val blink = if (((epoch + i * 3) % 7) == 0) 0.3f else 1f
        val a = blink * (1f - smooth(seg(v, 0.7f, 1f)))
        cube(x, y, size * k * (0.8f + 0.4f * hC) * (1f - 0.35f * smooth(seg(v, 0.6f, 1f))), NANO, a)
      }
      i += 1
    }
  }

  private[blasts] def nano(st: Int): Unit = {
    if (st == S_NANO_SPLASH) {
      if (layer == GROUND) {
        val u = seg(T, 0f, 0.7f)
        if (u < 1f) {
          val q = 0.3f + 0.62f * popBack(seg(u, 0f, 0.25f))
          hexBand(q, T * 0.8f, 4.6f * k, 1.4f * k, NANO, 1f - smooth(seg(u, 0.35f, 1f)))
        }
      }
      shock(0f, 0.45f, 4.6f, NANO)
      if (layer != AIR) return
      flashStar(0.04f, 0.24f, 8, NANO)
      swarm(10, 0f, 1f, 0.92f, 20f, 4.2f, spiral = false, 1)
      sparks(7, 0f, 0.4f, 0.9f, 16f, 12f, 2f, SPARK_NANO, 2)
    } else {
      // S_NANO_BURST: the swarm flung out over a flash of hex grid
      if (layer == GROUND) {
        val ga = 1f - smooth(seg(T, 0.2f, 0.5f))
        val grow = popBack(seg(T, 0f, 0.12f))
        if (ga > 0.01f) {
          val hr = 0.22f * grow
          hexBand(hr, PI / 6, 3.6f * k, 1.4f * k, NANO, ga)
          var i = 0
          while (i < 6) {
            val th = i * TWO_PI / 6
            hexBand(hr, PI / 6, 3.6f * k, 1.4f * k, NANO, ga * (0.85f - 0.1f * (i & 1)),
              cosf(th) * W * 0.44f * grow, sinf(th) * H * 0.44f * grow)
            i += 1
          }
        }
      }
      shock(0f, 0.42f, 7f, NANO)
      shock(0.1f, 0.52f, 4f, NANO)
      if (layer != AIR) return
      flashStar(0.05f, 0.3f, 8, NANO)
      swarm(36, 0f, 1f, 0.92f, 30f, 4.8f, spiral = true, 1)
      sparks(8, 0f, 0.4f, 0.9f, 18f, 14f, 2f, SPARK_NANO, 2)
    }
  }
}
