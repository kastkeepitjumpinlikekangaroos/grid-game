package com.gridgame.client.render.blasts

import GLBlastRenderers._
import BlastKit._
import Pieces.{gx, gy, glints, tendril}
import Toon.{pal, flashStar, burstP, shock, chunks, popBack, K_SLIVER, K_CHIP, INK, SHADE, BODY, LIGHT}

/** Nature, each the end of its thrower's: the Thornweaver's thorns thrust out and her rose's petals flung, and her
  * vines whipping up everywhere with roses blooming on them; the Druid's leaves bursting and fluttering down; the
  * Treant's stake splintering, and his great roots arching up out of the ground; the Spider's web. */
private[blasts] object Nature {
  // ── Palettes: ink, shade, body, light, hot ──
  // The Thornweaver's stems (0.26/0.6/0.18) and roses (0xDB4D8A, her thorn's 0xFF8EC0)
  private val STEM = pal(0x0C1E08, 0x2E6A1E, 0x46992E, 0x8ED062, 0xD8FFB0)
  private val THORN = pal(0x1A1A06, 0x4E6A1A, 0x7E9A2E, 0xC8DC7A, 0xF4FFD0)
  private val ROSE = pal(0x48081E, 0xB02A60, 0xE0508C, 0xFFA6CA, 0xFFFFFF)
  private val PETAL = pal(0x48081E, 0xC23A72, 0xF07AA8, 0xFFD0E2, 0xFFFFFF)
  // The Druid's leaves (his thorn's 0.42/0.75/0.28), a few gone gold
  private val LEAF = pal(0x10280A, 0x3E8A26, 0x5FBF47, 0xB4EC8C, 0xEAFFD6)
  private val GOLD_LEAF = pal(0x3A2604, 0xC08A1A, 0xE8B840, 0xFFE290, 0xFFF8D8)
  private val DRUID_POP = pal(0x10280A, 0x3E8A26, 0x5FBF47, 0x9CE07A, 0xFFFFFF)
  // The Treant's wood (his stake's 0.62/0.46/0.26), his bark (0.56/0.4/0.22) and moss, his sap
  private val WOOD = pal(0x24150A, 0x6E4A26, 0x9E7542, 0xDDB684, 0xF6E2C0)
  private val BARK = pal(0x1E1208, 0x5E4022, 0x8E663A, 0xC09864, 0xEAD0A6)
  private val SAP = pal(0x3A1C02, 0xB0600C, 0xEE9A22, 0xFFD27A, 0xFFF6DC)
  private val EARTH = pal(0x1E150C, 0x6E5230, 0x9E7A47, 0xD2BB94, 0xF2E6CC)
  private val DUST = pal(0x3A2E20, 0x8A7050, 0xB09470, 0xDCCAA8, 0xF4ECDC)

  /** A rose, open, at (x, y), `r` across: a scalloped head of petals, inked, lit toward the upper left, its heart a
    * deeper curl, a glint. */
  private def rose(x: Float, y: Float, r: Float, a: Float): Unit = {
    if (a <= 0.02f || r < 1f) return
    val n = 10
    var pass = 0
    while (pass < 2) {
      val e = if (pass == 0) 1.4f else 0f
      var i = 0
      while (i < n) {
        val th = i * TWO_PI / n + 0.3f
        val rr = (if ((i & 1) == 0) r else r * 0.82f) + e
        Matter.colL(i) = x + cosf(th) * rr; Matter.colY(i) = y + sinf(th) * rr * 0.86f
        i += 1
      }
      if (pass == 0) sb.fillFan(x, y, Matter.colL, Matter.colY, n, ROSE(INK), ROSE(INK + 1), ROSE(INK + 2), 0.95f * a)
      else sb.fillFanGradient(x - r * 0.3f, y - r * 0.3f, Matter.colL, Matter.colY, n, ROSE(LIGHT), ROSE(LIGHT + 1), ROSE(LIGHT + 2), a,
        ROSE(SHADE), ROSE(SHADE + 1), ROSE(SHADE + 2), a)
      pass += 1
    }
    sb.fillOval(x + r * 0.08f, y + r * 0.04f, r * 0.46f, r * 0.4f, ROSE(SHADE), ROSE(SHADE + 1), ROSE(SHADE + 2), a, 10)
    sb.strokeArc(x + r * 0.08f, y + r * 0.04f, r * 0.3f, r * 0.26f, 0.4f, 4.2f, Math.max(0.8f, r * 0.14f),
      ROSE(INK), ROSE(INK + 1), ROSE(INK + 2), 0.85f * a, 8)
    sb.fillOval(x - r * 0.42f, y - r * 0.4f, r * 0.18f, r * 0.13f, 1f, 1f, 1f, 0.9f * a, 6)
  }

  /** Vines whipping up out of the ground all over the footprint, thorned and leafed, curling, a rose blooming on the
    * tip of every other one when `roses`, and drawing back into it. Only this layer's, far to near. */
  private def vines(n0: Int, len0: Float, w0: Float, p: Array[Float], leaf: Array[Float], sd: Int, roses: Boolean): Unit = {
    val n = Math.min(24, (n0 * (0.6f + 0.4f * det) + 0.5f).toInt)
    val s0 = seed * 67 + sd * 7
    var i = 0
    while (i < n) {
      val th = (i + 0.5f * hash(s0, i)) * TWO_PI / n
      val rr = 0.25f + 0.67f * h01(s0, 10 + i)
      _ux(i) = gx(cosf(th), rr); _ordY(i) = gy(sinf(th), rr); _us(i) = rr; _uy(i) = cosf(th)
      i += 1
    }
    sortFarToNear(n)
    var j = 0
    while (j < n) {
      val i2 = _ord(j)
      val x = _ux(i2); val y = _ordY(i2)
      if (mine(y)) {
        val start = 0.02f + 0.1f * _us(i2)
        val grow = popBack(seg(T, start, start + 0.12f)) * (1f - smooth(seg(T, 0.72f + 0.06f * h01(s0, 20 + i2), 0.97f)))
        if (grow > 0.02f) {
          val side = if (_uy(i2) >= 0f) 1f else -1f
          val curl = side * (1.1f + 0.4f * h01(s0, 30 + i2)) + 0.2f * sinf(MS * 0.005f + i2)
          // the hole it came up through
          sb.fillOval(x, y, 5.4f * k + 1.2f, 2.2f * k + 1f, 0.1f, 0.07f, 0.03f, 0.85f * Math.min(1f, grow), 10)
          tendril(x, y, -PI * 0.5f + side * 0.22f + 0.15f * hash(s0, 40 + i2), len0 * k * (0.75f + 0.45f * h01(s0, 50 + i2)),
            Math.min(1f, grow), curl, w0 * k, p(BODY), p(BODY + 1), p(BODY + 2), 1f, hr = p(LIGHT), hg = p(LIGHT + 1), hb = p(LIGHT + 2))
          // thorns along it, inked dark
          var q = 2
          while (q < 8) {
            val ax = _px(q); val ay = _py(q)
            val dx = _px(q + 1) - ax; val dy = _py(q + 1) - ay
            val dl = Math.max(0.01f, Math.sqrt(dx * dx + dy * dy).toFloat)
            val ts = 2.7f * k * Math.min(1f, grow) * (if ((q & 2) == 0) 1f else -1f)
            Matter.colL(0) = ax - dx * 0.25f; Matter.colY(0) = ay - dy * 0.25f
            Matter.colL(1) = ax + dy / dl * ts + dx * 0.25f; Matter.colY(1) = ay - dx / dl * ts + dy * 0.25f
            Matter.colL(2) = ax + dx * 0.3f; Matter.colY(2) = ay + dy * 0.3f
            sb.fillPolygon(Matter.colL, Matter.colY, 3, p(INK), p(INK + 1), p(INK + 2), Math.min(1f, grow))
            q += 2
          }
          val ga = Math.min(1f, grow)
          Matter.leaf(_px(4) + side * 3f * k, _py(4), 3f * k * ga, side * 0.6f, 1f, leaf, ga)
          if (roses && i2 % 3 == 0) {
            val bloom = popBack(seg(T, start + 0.12f, start + 0.26f))
            rose(_px(8), _py(8), 5.2f * k * bloom, ga)
          }
        }
      }
      j += 1
    }
  }

  /** A great root arching up out of the ground along the ray `th`, from `r0` to `r1` of the footprint, standing `hMax`
    * high at the top of its arch when `grow` is 1: mounds of earth where it goes in and comes out, its bark inked and lit
    * along its back, rings across it, moss on it and a sprout of leaves. Never wider than its bends can carry. */
  private def rootArch(th: Float, r0: Float, r1: Float, hMax: Float, grow: Float, w0: Float, a: Float): Unit = {
    if (grow <= 0.02f || a <= 0.02f) return
    val c = cosf(th); val s = sinf(th)
    // it bows up and away from its run along the ground on the screen, so a root running up or down the screen is an
    // arch seen from its side and not a post going up and coming down its own line (which folded)
    val ds = Math.max(0.01f, Math.sqrt(c * c * W * W + s * s * H * H).toFloat)
    var bx = -s * H / ds; var by = c * W / ds
    if (by > 0f) { bx = -bx; by = -by }
    if (by > -0.2f) { bx = if (c >= 0f) Math.abs(bx) else -Math.abs(bx) }
    bx *= 0.85f; by = by * 0.85f - 0.5f
    val bl = Math.sqrt(bx * bx + by * by).toFloat
    bx /= bl; by /= bl
    val n = 7
    var i = 0
    while (i < n) {
      val u = i.toFloat / (n - 1)
      val rho = r0 + (r1 - r0) * u
      val lift = hMax * grow * sinf(u * PI)
      _px(i) = gx(c, rho) + bx * lift
      _py(i) = gy(s, rho) + by * lift
      i += 1
    }
    // a step between stations: the root is never wider than its shortest step carries
    var minStep = 1e9f
    i = 1
    while (i < n) {
      val dx = _px(i) - _px(i - 1); val dy = _py(i) - _py(i - 1)
      minStep = Math.min(minStep, Math.sqrt(dx * dx + dy * dy).toFloat)
      i += 1
    }
    val wMax = Math.min(w0, minStep * 1.1f)
    i = 0
    while (i < n) {
      val u = i.toFloat / (n - 1)
      _pw(i) = wMax * (1f - 0.45f * u) + 2.8f
      _pa(i) = 0.95f * a
      i += 1
    }
    // mounds of earth where it goes in and comes out
    sb.fillOval(gx(c, r0), gy(s, r0), w0 * 1.3f + 1.6f, w0 * 0.5f + 1.4f, EARTH(INK), EARTH(INK + 1), EARTH(INK + 2), 0.85f * a, 12)
    sb.fillOval(gx(c, r0), gy(s, r0), w0 * 1.3f, w0 * 0.5f, EARTH(SHADE), EARTH(SHADE + 1), EARTH(SHADE + 2), a, 12)
    sb.fillOval(gx(c, r1), gy(s, r1), w0 * 0.9f + 1.6f, w0 * 0.36f + 1.4f, EARTH(INK), EARTH(INK + 1), EARTH(INK + 2), 0.85f * a, 12)
    sb.fillOval(gx(c, r1), gy(s, r1), w0 * 0.9f, w0 * 0.36f, EARTH(SHADE), EARTH(SHADE + 1), EARTH(SHADE + 2), a, 12)
    sb.strokePolylineVar(_px, _py, _pw, _pa, n, BARK(INK), BARK(INK + 1), BARK(INK + 2))
    i = 0
    while (i < n) { _pw(i) -= 2.8f; _pa(i) = a; i += 1 }
    // lit along its back: the band's (-dy, dx) edge is its underside running right and its back running left
    if (c >= 0f) sb.strokePolylineVarShaded(_px, _py, _pw, _pa, n, BARK(LIGHT), BARK(LIGHT + 1), BARK(LIGHT + 2), BARK(SHADE), BARK(SHADE + 1), BARK(SHADE + 2))
    else sb.strokePolylineVarShaded(_px, _py, _pw, _pa, n, BARK(SHADE), BARK(SHADE + 1), BARK(SHADE + 2), BARK(LIGHT), BARK(LIGHT + 1), BARK(LIGHT + 2))
    // rings across its bark
    var m = 1
    while (m < n - 1) {
      val tx = _px(m + 1) - _px(m - 1); val ty = _py(m + 1) - _py(m - 1)
      val tl = Math.max(0.01f, Math.sqrt(tx * tx + ty * ty).toFloat)
      val half = _pw(m) * 0.42f
      sb.strokeLine(_px(m) - ty / tl * half, _py(m) + tx / tl * half, _px(m) + ty / tl * half, _py(m) - tx / tl * half,
        Math.max(1f, 1.2f * k), BARK(INK), BARK(INK + 1), BARK(INK + 2), 0.8f * a)
      m += 2
    }
    // moss on its back and a sprout of two leaves at its top
    sb.fillOval(_px(2), _py(2) - _pw(2) * 0.35f, _pw(2) * 0.55f, _pw(2) * 0.3f, 0.36f, 0.62f, 0.24f, 0.95f * a, 10)
    val sx = _px(3); val sy = _py(3) - _pw(3) * 0.4f
    Matter.leaf(sx - 2.6f * k, sy - 2f * k, 3.4f * k * grow, -2.4f, 1f, LEAF, a)
    Matter.leaf(sx + 2.6f * k, sy - 2f * k, 3.4f * k * grow, -0.7f, 1f, LEAF, a)
  }

  /** The Spider's web, cast out over the ground: threads racing out from the middle, then the spiral strung between
    * them, sagging a little between each pair. (No one throws a web now: the Spider's is retired.) */
  private def web(): Unit = {
    if (layer != GROUND) return
    val a = tail(T, 0.72f)
    if (a <= 0.01f) return
    val n = 12
    val out = easeOut3(seg(T, 0f, 0.18f))
    val rot = hash(seed, 1100) * 0.3f
    var i = 0
    while (i < n) {
      val th = rot + (i + 0.2f * hash(seed, 1110 + i)) * TWO_PI / n
      val rr = 0.95f + 0.05f * hash(seed, 1120 + i)
      _ux(i) = cosf(th); _uy(i) = sinf(th); _us(i) = rr
      val ex = gx(_ux(i), rr * out); val ey = gy(_uy(i), rr * out)
      sb.strokeLine(cx, cy, ex, ey, 2.8f, 0.2f, 0.2f, 0.26f, 0.35f * a)
      sb.strokeLine(cx, cy, ex, ey, 1.3f * k, 0.95f, 0.95f, 1f, 0.95f * a)
      i += 1
    }
    var ring = 0
    while (ring < 5) {
      val rr = 0.2f + 0.17f * ring
      val on = seg(T, 0.06f + 0.035f * ring, 0.14f + 0.035f * ring)
      if (on > 0f) {
        var m = 0
        i = 0
        while (i <= n) {
          val i0 = i % n
          val pr = rr * _us(i0)
          _px(m) = gx(_ux(i0), pr); _py(m) = gy(_uy(i0), pr); m += 1
          if (i < n) {
            val i1 = (i + 1) % n
            val mx = (_ux(i0) + _ux(i1)) * 0.5f; val my = (_uy(i0) + _uy(i1)) * 0.5f
            val ml = Math.sqrt(mx * mx + my * my).toFloat
            val sag = rr * 0.9f * (_us(i0) + _us(i1)) * 0.5f
            _px(m) = gx(mx / ml, sag * ml); _py(m) = gy(my / ml, sag * ml); m += 1
          }
          i += 1
        }
        val ra = a * on
        sb.strokePolyline(_px, _py, m, 2.6f, 0.2f, 0.2f, 0.26f, 0.3f * ra)
        sb.strokePolyline(_px, _py, m, 1.1f * k, 0.95f, 0.95f, 1f, 0.9f * ra)
      }
      ring += 1
    }
    sb.fillOval(cx, cy, 6f * k + 1.4f, 3.2f * k + 1.4f, 0.25f, 0.25f, 0.3f, 0.6f * a, 12)
    sb.fillOval(cx, cy, 6f * k, 3.2f * k, 0.96f, 0.96f, 1f, a, 12)
  }

  private[blasts] def nature(st: Int): Unit = {
    (st: @scala.annotation.switch) match {
      case S_THORNS =>
        // The Thornweaver's rose thorn strikes: a burst of green, thorns thrust out of the ground splaying out, her
        // rose's petals flung up and drifting down
        burstP(cx, cy - H * 0.15f, W * 0.42f * (0.8f + 0.3f * easeOut(seg(T, 0f, 0.07f))), 0.72f, 8, 0.5f,
          hash(seed, 41) * 0.6f, seed + 41, 2.4f * k, PETAL, if (layer == AIR && T < 0.09f) 1f - smooth(seg(T, 0.045f, 0.09f)) else 0f)
        shock(0f, 0.5f, 4f, STEM)
        Matter.crystalRing(6, 0.32f, 0.1f, 22f, 0f, 0.6f, THORN, 1, tilt = 1f, wK = 0.22f, spread = 0.03f)
        Matter.crystalRing(3, 0.12f, 0.05f, 17f, 0.02f, 0.56f, THORN, 2, tilt = 0.6f, wK = 0.22f, spread = 0.03f)
        Matter.leaves(7, 0.02f, 1f, 0.95f, 34f, 3.4f, PETAL, 3, petal = true)
        Matter.leaves(2, 0.02f, 0.95f, 0.8f, 28f, 3f, LEAF, 4)
      case S_LEAVES =>
        // The Druid's thorn bursts into leaves: a pop of green, leaves thrown up and fluttering down, a few gone gold,
        // a ring of wind going out under them
        flashStar(0.06f, 0.3f, 8, DRUID_POP, lift = 0.1f)
        shock(0f, 0.55f, 3.6f, LEAF)
        Matter.leaves(10, 0.01f, 1f, 1f, 38f, 4.8f, LEAF, 1)
        Matter.leaves(4, 0.02f, 1f, 0.9f, 44f, 4.6f, GOLD_LEAF, 2)
        glints(3, 0.05f, 0.7f, 0.6f, 30f, 8f, 0.85f, 1f, 0.6f, 0.9f)
      case S_SPLINTERS =>
        // The Treant's stake shatters: a thunk of wood, splinters and chips of bark thrown that fall and bounce, a leaf
        // or two off it, beads of sap, a little dust
        burstP(cx, cy - H * 0.15f, W * 0.4f * (0.8f + 0.3f * easeOut(seg(T, 0f, 0.07f))), 0.72f, 9, 0.5f,
          hash(seed, 41) * 0.6f, seed + 41, 2.4f * k, WOOD, if (layer == AIR && T < 0.09f) 1f - smooth(seg(T, 0.045f, 0.09f)) else 0f)
        shock(0f, 0.5f, 3.6f, WOOD)
        Matter.dust(5, 0.02f, 0.8f, 0.15f, 0.7f, 12f, DUST, 0.75f, 1, flat = 0.5f, inkA = 0.35f)
        chunks(K_SLIVER, 9, 0f, 0.8f, 0.95f, 36f, 4.8f, WOOD, 2)
        chunks(K_CHIP, 4, 0f, 0.75f, 0.85f, 28f, 3.6f, BARK, 3)
        Matter.leaves(3, 0f, 0.95f, 0.8f, 30f, 4f, LEAF, 4)
        Matter.drops(4, 0f, 0.5f, 0.6f, 18f, 2.8f, SAP, 5, tailK = 0.6f)
      case S_ENTANGLE =>
        // The Thornweaver's vines whip up out of the ground all over it, thorned and leafed, roses blooming on them,
        // petals coming loose and drifting
        shock(0.02f, 0.55f, 4f, STEM)
        vines(10, 52f, 7.4f, STEM, LEAF, 1, roses = true)
        Matter.leaves(5, 0.15f, 1f, 0.95f, 40f, 3.2f, PETAL, 2, petal = true, from = 0.3f)
      case S_ROOTS =>
        // The Treant's great roots arch up out of the ground, cracks running out from them, roots of his small and
        // dirt thrown, dust rolling out
        Matter.cracks(8, 0.9f, 0.02f, 0.2f, 4.6f, EARTH, 0.85f)
        shock(0f, 0.5f, 7f, EARTH)
        Matter.dust(10, 0.04f, 0.95f, 0.25f, 0.95f, 26f, DUST, 0.75f, 1, flat = 0.48f, inkA = 0.35f)
        var i = 0
        while (i < 7) {
          val th = (i + 0.4f * hash(seed, 1200 + i)) * TWO_PI / 7
          val r0 = 0.2f + 0.15f * h01(seed, 1210 + i)
          val r1 = 0.62f + 0.28f * h01(seed, 1220 + i)
          if (mine(gy(sinf(th), (r0 + r1) * 0.5f))) {
            val start = 0.03f + 0.02f * i
            val grow = popBack(seg(T, start, start + 0.16f)) * (1f - smooth(seg(T, 0.74f, 0.97f)))
            rootArch(th, r0, r1, (16f + 10f * h01(seed, 1230 + i)) * k, grow, 7.4f * k, 1f)
          }
          i += 1
        }
        vines(5, 22f, 4f, BARK, LEAF, 2, roses = false)
        chunks(K_CHIP, 10, 0.02f, 0.8f, 0.95f, 40f, 3.2f, BARK, 3)
      case _ => // S_WEB
        web()
        glints(5, 0.15f, 0.8f, 0.9f, 2f, 8f, 1f, 1f, 1f, 0.9f)
    }
  }
}
