package com.gridgame.client.render.blasts

import GLBlastRenderers._
import BlastKit._
import Toon.{pal, flashStar, shock, ring, cloudInk, cloudBody, popBack, INK, SHADE, BODY, LIGHT, HOT}

/** Water: the Tidecaller's splash (a crown of water, drops with weight, ripples) and his geyser (a column of
  * water standing up out of the ground, foam boiling off its top, the spray raining down round it). */
private[blasts] object Water {
  // The Tidecaller's water (his trident's blue): ink, shade, body, light, hot
  private val WATER = pal(0x0B2A5E, 0x2C73D2, 0x4FA0FF, 0xA6DBFF, 0xFFFFFF)
  // Foam, white-blue, its shade the water's light
  private val FOAM = pal(0x1B4C80, 0x9FCBF0, 0xD8EEFF, 0xFFFFFF, 0xFFFFFF)
  // The splash's pop: white at its heart, its points the water's
  private val POP = pal(0x0B2A5E, 0x2C73D2, 0x4FA0FF, 0x7EC4FF, 0xFFFFFF)

  /** A ripple going out over the ground from `q0` to `q1` of the footprint over [t0, t1], thinning as it goes. */
  private def ripple(t0: Float, t1: Float, q0: Float, q1: Float, w0: Float, a0: Float): Unit = {
    val u = seg(T, t0, t1)
    if (u <= 0f || u >= 1f) return
    val q = q0 + (q1 - q0) * easeOut(u)
    ring(q, w0 * k * (1f - 0.6f * u), 1.2f * k, WATER, a0 * Math.min(1f, u * 10f) * (1f - smooth(u)), inkA = 0.75f,
      front = HOT, back = LIGHT)
  }

  /** The Tidecaller's geyser: a column of water shooting up out of the middle, its sides waving, lit along its left,
    * foam boiling off its top, and falling back. */
  private def geyserColumn(): Unit = {
    if (layer != AIR) return
    val up = popBack(seg(T, 0.02f, 0.16f))
    val down = smooth(seg(T, 0.5f, 0.8f))
    val hgt = W * 1.0f * up * (1f - down)
    if (hgt < 3f) return
    val a = 1f - smooth(seg(T, 0.68f, 0.84f))
    val bw = W * 0.105f * (1f + 0.3f * down)
    val m = 7
    var pass = 0
    while (pass < 2) {
      val e = if (pass == 0) 1.9f else 0f
      var i = 0
      while (i < m) {
        val v = i.toFloat / (m - 1)
        val wob = sinf(v * 7f - MS * 0.022f) * 1.6f * k * v
        val half = bw * (1f - 0.22f * v) + e
        val x = cx + wob
        val y = cy - hgt * v + (if (i == 0) 1f else 0f) - (if (i == m - 1) e else 0f)
        Matter.colL(i) = x - half; Matter.colR(i) = x + half; Matter.colY(i) = y
        i += 1
      }
      Matter.column(m, pass == 0, WATER, a)
      pass += 1
    }
    // the white streak up its lit side
    Matter.streak(m, 0.45f, Math.max(1f, bw * 0.22f), WATER, 0.85f * a)
    // foam boiling off its top: three clouds inked as one
    val tx = cx + sinf(-MS * 0.022f + 7f) * 1.6f * k
    val ty = cy - hgt - bw * 0.2f
    val fs = bw * 0.95f
    var f = 0
    while (f < 3) {
      val ox = (f - 1) * bw * 0.85f; val oy = if (f == 1) -bw * 0.45f else 0f
      cloudInk(tx + ox, ty + oy, fs * (if (f == 1) 1.15f else 0.9f), fs * 0.82f, MS * 0.004f * (f - 1) + f, seed + 70 + f,
        1.7f * k, FOAM(INK), FOAM(INK + 1), FOAM(INK + 2), 0.85f * a)
      f += 1
    }
    f = 0
    while (f < 3) {
      val ox = (f - 1) * bw * 0.85f; val oy = if (f == 1) -bw * 0.45f else 0f
      cloudBody(tx + ox, ty + oy, fs * (if (f == 1) 1.15f else 0.9f), fs * 0.82f, MS * 0.004f * (f - 1) + f, seed + 70 + f,
        FOAM(LIGHT), FOAM(LIGHT + 1), FOAM(LIGHT + 2), FOAM(BODY), FOAM(BODY + 1), FOAM(BODY + 2),
        FOAM(SHADE), FOAM(SHADE + 1), FOAM(SHADE + 2), a)
      f += 1
    }
  }

  private[blasts] def water(st: Int): Unit = {
    if (st == S_SPLASH) {
      flashStar(0.07f, 0.3f, 8, POP, lift = 0.05f)
      // the water lands: a wet splat spreading and soaking away, the foam round where it struck, ripples out
      Matter.splat(0.34f, popBack(seg(T, 0f, 0.12f)), 1, WATER, 0.95f * tail(T, 0.5f), drops = 5)
      ripple(0.02f, 0.5f, 0.22f, 0.5f, 4.4f, 0.95f)
      shock(0f, 0.75f, 5f, WATER)
      ripple(0.2f, 0.85f, 0.15f, 0.7f, 3f, 0.7f)
      Matter.crown(10, 0.19f, 14f, 0f, 0.52f, WATER, 1)
      Matter.drops(6, 0.02f, 0.85f, 0.95f, 32f, 2.8f, WATER, 2)
    } else {
      // S_GEYSER
      flashStar(0.05f, 0.24f, 8, POP, lift = 0.05f)
      Matter.splat(0.3f, popBack(seg(T, 0f, 0.14f)), 1, WATER, 0.95f * tail(T, 0.6f), drops = 6)
      shock(0f, 0.6f, 6f, WATER)
      ripple(0.12f, 0.7f, 0.2f, 0.75f, 3.6f, 0.8f)
      ripple(0.3f, 0.9f, 0.2f, 0.7f, 3f, 0.6f)
      Matter.crown(8, 0.16f, 18f, 0f, 0.42f, WATER, 1)
      geyserColumn()
      // the spray off its top raining down round it, and what the crown flings
      Matter.drops(11, 0.12f, 0.95f, 0.95f, 16f, 2.8f, WATER, 2, from = 0.05f, z0 = 70f)
      Matter.drops(6, 0.01f, 0.6f, 0.7f, 30f, 2.4f, WATER, 3)
    }
  }
}
