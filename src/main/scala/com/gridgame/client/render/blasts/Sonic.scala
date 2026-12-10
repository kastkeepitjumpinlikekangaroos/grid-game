package com.gridgame.client.render.blasts

import GLBlastRenderers._
import BlastKit._
import Pieces._
import Toon._

/**
 * Sound, each its thrower's: a boom bursting at its heart and bold inked rings of it rolling out over the ground to
 * the edge of who heard it — the Bard's lilac and gold with his notes flung up, the Musician's pink and cyan with an
 * equaliser bouncing round it, the Wolf's silver waves under the moon he howls at, the Shapeshifter's jagged roar and
 * claw marks, the Harpy's shriek of sharp waves and her feathers — and the Bear's maul, the claw marks without the
 * roar.
 */
private[blasts] object Sonic {
  // ink, shade, body, light, hot
  private val LILAC = pal(0x380F52, 0x8A5AC8, 0xCC9EFF, 0xEAD8FF, 0xFFFFFF)
  private val GOLD = pal(0x4A2C04, 0xC89A2A, 0xFFD24A, 0xFFF0A8, 0xFFFFFF)
  private val PINK = pal(0x200620, 0xB0306E, 0xFF5CB8, 0xFFB0E0, 0xFFFFFF)
  private val CYAN = pal(0x08202A, 0x2AA0B0, 0x50EEFF, 0xB8FAFF, 0xFFFFFF)
  private val SILVER = pal(0x182040, 0x7A88B0, 0xB4C8F2, 0xE6EEFF, 0xFFFFFF)
  private val MOON = pal(0x24305A, 0xB8C2E0, 0xEEF0FF, 0xFFFFFF, 0xFFFFFF)
  private val ROAR = pal(0x3A1A04, 0xB8661A, 0xF2963A, 0xFFD08A, 0xFFF4D8)
  private val SHRIEK = pal(0x1F0829, 0xC0389E, 0xFF75EB, 0xFFC4F6, 0xFFFFFF)  // the Harpy's 1/0.46/0.92 inked 0.12/0.03/0.16
  private val BEAR = pal(0x2A1206, 0x8A4A1A, 0xF2963E, 0xFFD28A, 0xFFF0D0)
  private val DUST = pal(0x3A2A1A, 0x8A7458, 0xB49A78, 0xD8C4A4, 0xFFFFFF)

  /** Waves of sound: `n` rings, each `arcs` arcs with gaps between, going out one after another over [t0, t1] to
    * `reach` of the footprint, turning a little as they go, thinning; bold inked ribbons. */
  private def waves(n: Int, arcs: Int, t0: Float, t1: Float, reach: Float, w0: Float, p: Array[Float], a0: Float): Unit = {
    if (layer != GROUND) return
    var i = 0
    while (i < n) {
      val start = t0 + (t1 - t0) * 0.5f * i / Math.max(1, n - 1)
      val u = seg(T, start, start + (t1 - t0) * 0.5f)
      if (u > 0f && u < 1f) {
        val q = (0.15f + 0.85f * easeOut(u)) * reach
        val a = a0 * Math.min(1f, u * 8f) * (1f - smooth(seg(u, 0.55f, 1f)))
        val w = w0 * k * (1f - 0.5f * u)
        val rot = hash(seed, i) * PI + u * 0.6f
        val span = TWO_PI / arcs
        var j = 0
        while (j < arcs) {
          ringArc(q, w, 1.6f * k, rot + j * span, span * 0.7f, 6, p, a)
          j += 1
        }
      }
      i += 1
    }
  }

  /** The boom at the heart of it: a burst popping out past its size and gone by `end`. */
  private def boom(size: Float, end: Float, spikes: Int, p: Array[Float], lift: Float = 0.25f): Unit = {
    if (layer != AIR || T >= end) return
    val u = T / end
    val r = W * size * popBack(Math.min(1f, u * 3.5f)) * (1f - 0.5f * smooth(seg(u, 0.45f, 1f)))
    burstP(cx, cy - H * lift, r, 0.86f, spikes, 0.52f, hash(seed, 2300) * 0.5f + u * 0.5f, seed + 2300, 2.4f * k, p,
      1f - smooth(seg(u, 0.7f, 1f)))
  }

  /** Three claw marks gouged across the ground at (th, rho), torn in over [t0, t0 + 0.08]: each a tapered gouge, its
    * ink, its torn earth in `p`'s SHADE and its edge lit in its LIGHT. */
  private def clawMarks(th: Float, rho: Float, len: Float, t0: Float, a0: Float, p: Array[Float]): Unit = {
    if (layer != GROUND) return
    val grow = easeOut3(seg(T, t0, t0 + 0.08f))
    val a = a0 * tail(T, 0.6f)
    if (grow <= 0.02f || a <= 0.01f) return
    val px = gx(cosf(th), rho); val py = gy(sinf(th), rho)
    val sa = th + 1.2f
    val dx = cosf(sa) * W; val dy = sinf(sa) * H
    val dl = Math.max(0.01f, Math.sqrt(dx * dx + dy * dy).toFloat)
    val ux = dx / dl; val uy = dy / dl
    val nx = -uy; val ny = ux
    var j = -1
    while (j <= 1) {
      val off = j * 7f * k
      val l = len * k * (if (j == 0) 1f else 0.84f)
      val sx0 = px + nx * off - ux * l * 0.5f; val sy0 = py + ny * off - uy * l * 0.5f
      var i = 0
      while (i < 5) {
        val u = i / 4f * grow
        _px(i) = sx0 + ux * l * u + nx * sinf(u * PI) * l * 0.1f
        _py(i) = sy0 + uy * l * u + ny * sinf(u * PI) * l * 0.1f
        _pw(i) = 5.6f * k * sinf((i / 4f) * PI * 0.9f + 0.15f) + 3.2f
        _pa(i) = 0.92f * a
        i += 1
      }
      sb.strokePolylineVar(_px, _py, _pw, _pa, 5, p(INK), p(INK + 1), p(INK + 2))
      i = 0
      while (i < 5) { _pw(i) -= 3.2f; _pa(i) = a; i += 1 }
      sb.strokePolylineVar(_px, _py, _pw, _pa, 5, p(BODY), p(BODY + 1), p(BODY + 2))
      i = 0
      while (i < 5) { _pw(i) *= 0.42f; i += 1 }
      sb.strokePolylineVar(_px, _py, _pw, _pa, 5, p(HOT), p(HOT + 1), p(HOT + 2))
      j += 1
    }
  }

  /** The Wolf's moon: a crescent over his howl, inked, rising. */
  private def moon(x: Float, y: Float, rr: Float, a: Float): Unit = {
    if (a <= 0.02f) return
    val m = 10
    var pass = 0
    while (pass < 2) {
      val g = if (pass == 0) 2.4f * k else 0f
      var i = 0
      while (i < m) {
        val u = i.toFloat / (m - 1)
        val ang = PI * 0.5f + 0.2f + (PI - 0.4f) * u
        val ox = x + cosf(ang) * (rr + g); val oy = y + sinf(ang) * (rr + g)
        val ix = x + 0.42f * rr + cosf(ang) * (0.82f * rr - g); val iy = y + sinf(ang) * (0.82f * rr - g)
        val taper = sinf(u * PI)
        _px(i) = ox; _py(i) = oy
        _px(2 * m - 1 - i) = mix(ox, ix, taper); _py(2 * m - 1 - i) = mix(oy, iy, taper)
        i += 1
      }
      if (pass == 0) sb.fillRibbon(_px, _py, 2 * m, MOON(INK), MOON(INK + 1), MOON(INK + 2), 0.95f * a)
      else sb.fillRibbon(_px, _py, 2 * m, MOON(BODY), MOON(BODY + 1), MOON(BODY + 2), a)
      pass += 1
    }
    // a halo round it, and its craters
    sb.strokeOval(x, y, rr * 1.45f, rr * 1.45f, 2.4f * k, MOON(LIGHT), MOON(LIGHT + 1), MOON(LIGHT + 2), 0.45f * a, 24)
    sb.fillOval(x - rr * 0.62f, y - rr * 0.1f, rr * 0.12f, rr * 0.12f, MOON(SHADE), MOON(SHADE + 1), MOON(SHADE + 2), a, 8)
    sb.fillOval(x - rr * 0.5f, y + rr * 0.4f, rr * 0.08f, rr * 0.08f, MOON(SHADE), MOON(SHADE + 1), MOON(SHADE + 2), a, 6)
  }

  private[blasts] def sonic(st: Int): Unit = {
    (st: @scala.annotation.switch) match {
      case S_LUTE =>
        // The Bard's boom: lilac waves and gold rings rippling out, his notes flung up
        shock(0f, 0.42f, 6f, GOLD)
        shock(0.12f, 0.54f, 4f, GOLD)
        waves(3, 4, 0f, 0.8f, 1f, 6f, LILAC, 1f)
        if (layer != AIR) return
        boom(0.17f, 0.22f, 10, LILAC)
        debris(D_NOTE, 3, 0f, 0.9f, 0.9f, 52f, 3.8f, 0.8f, 0.55f, 1f, 1)
        debris(D_NOTE, 3, 0f, 0.9f, 0.85f, 58f, 3.6f, 1f, 0.82f, 0.3f, 2)
        glints(4, 0.05f, 0.7f, 0.8f, 30f, 10f, 1f, 0.88f, 0.4f, 0.95f)
      case S_BASS =>
        // The Musician's drop: neon rings by turns, an equaliser bouncing round it to the beat
        var i = 0
        while (i < 2) {
          val t0 = i * 0.2f
          shock(t0, t0 + 0.44f, 9f, if ((i & 1) == 0) PINK else CYAN)
          i += 1
        }
        val ea = life(T, 0.08f, 0.62f)
        if (ea > 0.01f) {
          val n = 12
          i = 0
          while (i < n) {
            val th = i * TWO_PI / n + hash(seed, 2500) * 0.3f
            _ux(i) = gx(cosf(th), 0.62f); _ordY(i) = gy(sinf(th), 0.62f)
            i += 1
          }
          sortFarToNear(n)
          var j = 0
          val e = MS / 95f
          val e0 = e.toInt
          val f = smooth(e - e0)
          while (j < n) {
            val i2 = _ord(j)
            val x = _ux(i2); val y = _ordY(i2)
            if (mine(y)) {
              val lv = mix(h01(seed + i2, e0), h01(seed + i2, e0 + 1), f)
              val hgt = (6f + 22f * lv) * k * ea
              val bw = 3.2f * k
              sb.fillRect(x - bw - 1.3f, y - hgt - 1.3f, 2f * bw + 2.6f, hgt + 1.3f, PINK(INK), PINK(INK + 1), PINK(INK + 2), 0.95f * ea)
              sb.fillRectGradient(x - bw, y - hgt, 2f * bw, hgt,
                PINK(BODY), PINK(BODY + 1), PINK(BODY + 2), ea, PINK(BODY), PINK(BODY + 1), PINK(BODY + 2), ea,
                CYAN(BODY), CYAN(BODY + 1), CYAN(BODY + 2), ea, CYAN(BODY), CYAN(BODY + 1), CYAN(BODY + 2), ea)
              sb.fillRect(x - bw, y - hgt - 2.8f * k, 2f * bw, 1.8f * k, 1f, 1f, 1f, ea)
            }
            j += 1
          }
        }
        if (layer != AIR) return
        boom(0.16f, 0.22f, 8, if (((MS / 95f).toInt & 1) == 0) PINK else CYAN)
        debris(D_NOTE, 2, 0f, 0.9f, 0.85f, 48f, 3.5f, 1f, 0.36f, 0.72f, 1)
        debris(D_NOTE, 2, 0f, 0.9f, 0.85f, 52f, 3.3f, 0.31f, 0.93f, 1f, 2)
      case S_HOWL =>
        // The Wolf howling: silver waves rolling out under his moon
        var i = 0
        while (i < 4) {
          val start = 0.16f * i
          val u = seg(T, start, start + 0.55f)
          if (u > 0f && u < 1f)
            shapedRing(0.08f + 0.92f * easeOut(u), 6f * k * (1f - 0.45f * u), 1.6f * k, 0.035f, 11, MS * 0.008f + i * 1.3f,
              zig = false, SILVER, 1f - smooth(seg(u, 0.5f, 1f)))
          i += 1
        }
        if (layer != AIR) return
        val mp = seg(T, 0f, 0.85f)
        if (mp < 1f) moon(cx + 8f * k, cy - 92f * k - 10f * k * easeOut(mp), 22f * k * popBack(Math.min(1f, mp * 5f)),
          life(mp, 0.12f, 0.62f))
        boom(0.08f, 0.3f, 8, SILVER, lift = 0.5f)
        motes(10, 0.05f, 0.9f, 0.6f, 40f, 1.4f, 0.7f, 0.82f, 1f, 0.9f, 1)
      case S_ROAR =>
        // The Shapeshifter's roar: jagged waves and claw marks raked round it, fur flying
        var i = 0
        while (i < 3) {
          val start = 0.14f * i
          val u = seg(T, start, start + 0.5f)
          if (u > 0f && u < 1f)
            shapedRing(0.1f + 0.9f * easeOut(u), 5.6f * k * (1f - 0.4f * u), 1.6f * k, 0.07f, 0, 0f, zig = true, ROAR,
              1f - smooth(seg(u, 0.5f, 1f)))
          i += 1
        }
        i = 0
        while (i < 4) {
          clawMarks((i + 0.5f) * PI * 0.5f + hash(seed, 2600) * 0.4f, 0.55f, 40f, 0.04f + 0.04f * i, 1f, ROAR)
          i += 1
        }
        if (layer != AIR) return
        boom(0.08f, 0.28f, 9, ROAR, lift = 0.35f)
        debris(D_LEAF, 8, 0f, 0.85f, 0.9f, 36f, 3.2f, 0.72f, 0.45f, 0.22f, 1)
      case S_MAUL =>
        // The Bear raking its claws all round it: six sets of claw marks torn into the ground, a ring of dust, fur
        var i = 0
        while (i < 6) {
          clawMarks((i + 0.3f) * TWO_PI / 6 + hash(seed, 2700) * 0.4f, 0.52f, 42f, 0.02f + 0.03f * i, 1f, BEAR)
          i += 1
        }
        shock(0f, 0.42f, 7f, BEAR)
        val du = seg(T, 0.04f, 0.9f)
        if (du > 0f && du < 1f) puffRing(5, 0.35f + 0.5f * easeOut(du), 10f * k * (1f - 0.5f * smooth(seg(du, 0.4f, 1f))),
          du * 1.4f, 11, DUST, 0.8f * (1f - smooth(seg(du, 0.55f, 1f))))
        if (layer != AIR) return
        debris(D_FLECK, 12, 0f, 0.7f, 0.85f, 30f, 3f, 0.55f, 0.36f, 0.2f, 2)
      case _ => // S_SHRIEK
        // The Harpy's shriek: sharp waves racing out, her razor feathers whirled up
        var i = 0
        while (i < 4) {
          val start = 0.12f * i
          val u = seg(T, start, start + 0.5f)
          if (u > 0f && u < 1f)
            shapedRing(0.1f + 0.9f * easeOut(u), 5f * k * (1f - 0.45f * u), 1.6f * k, 0.05f, 0, 0f, zig = true, SHRIEK,
              1f - smooth(seg(u, 0.5f, 1f)))
          i += 1
        }
        streaks(12, 0.02f, 0.5f, 0.2f, 1.05f, 0.3f, 3.4f, 1f, 0.62f, 0.95f, 0.9f, 1)
        if (layer != AIR) return
        boom(0.1f, 0.3f, 8, SHRIEK, lift = 0.35f)
        swirl(D_FEATHER, 12, 0f, 1f, 1f, 44f, 0.45f, 3.9f, 0.58f, 0.3f, 0.6f, 1)
        swirl(D_FEATHER, 6, 0f, 1f, 0.9f, 50f, 0.4f, 3.7f, 1f, 0.5f, 0.92f, 2)
    }
  }
}
