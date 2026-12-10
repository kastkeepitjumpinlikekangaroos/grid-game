package com.gridgame.client.render.blasts

import GLBlastRenderers._
import BlastKit._
import Pieces.{gx, gy, streaks}
import Toon.{pal, shock, ring, soot, smoke, sparks, popBack, cloudInk, cloudBody, INK, SHADE, BODY, LIGHT, HOT}
import Arcana.{popFlat, spiralArm, disc, eye, twinkle}

/**
 * What pulls inward, and what shoves out, each its thrower's and the end of its projectile (agent 10's vortex bomb three
 * ways, agent 06's temporal rift): the Shadowfiend's maw opening on the ground (arms of shadow spiralling in to its
 * lips, fangs round the dark, his third eye glaring out of it) and snapping shut into a burst; the Graviton's black hole
 * (a disk of violet and magenta whirling in, his cubes sucked in after it, rings of bent light closing on it) collapsing
 * into a flash; the Inferno's whirl of fire (arms of the house fire turning in, flames dragged round into it) going up as
 * a fireball; the Chronomancer's clock lying on the ground over a whirlpool of time, its hands racing backwards, sand
 * spiralling in, his hourglass over it turning over and its sand running up; and the Graviton's repulse, gravity turned
 * inside out, rings shoving out over the ground and his cubes flung out along it.
 */
private[blasts] object Inward {
  // ink, shade, body, light, hot
  private val MAW = pal(0x0D0214, 0x380F57, 0x6A2A8A, 0x994DD1, 0xF05CC7)            // the maw's arms: lips 0.5/0.2/0.66
  private val MAW_FLOOR = pal(0x0D0214, 0x05010A, 0x1E0830, 0x4A1A66, 0xF05CC7)
  private val LIPS = pal(0x0D0214, 0x5A2080, 0x8033A8, 0xC27AE6, 0xF7A8E0)
  private val FANG = pal(0x2A1A24, 0xB8A898, 0xF2E8DC, 0xFFFFFF, 0xFFFFFF)
  private val FIEND_EYE = pal(0x0D0214, 0x7A1A5A, 0xF25CB4, 0xFF9CD6, 0xFFE8F6)
  private val VOID = pal(0x0D0214, 0x38104F, 0x994DD1, 0xF05CC7, 0xFFC2EB)
  private val VOID_DUST = pal(0x0A0210, 0x2A0C3E, 0x42185E, 0x6A2E8A, 0x8A3AA0)
  private val VOID_SPARK = pal(0x1F0829, 0, 0, 0xF05CC7, 0xFFE0F4)
  private val DISK = pal(0x1A0533, 0x4A1E8A, 0x9E42F5, 0xE6A0FF, 0xFFE6FF)            // agent 10's violet, magenta, white-hot
  private val HOLE = pal(0x1A0533, 0x020005, 0x020005, 0x2A0A4A, 0xFFE6FF)
  private val PHOTON = pal(0x1A0533, 0xC27AFF, 0xE6A0FF, 0xFFE6FF, 0xFFFFFF)
  private val CUBE_PINK = pal(0x3A0A24, 0xB8306E, 0xFF6BC2, 0xFFB8E0, 0xFFFFFF)      // his cubes, 1/0.42/0.76
  private val CUBE_CYAN = pal(0x062A3A, 0x2A8AB8, 0x4CD6FF, 0xB0F0FF, 0xFFFFFF)      // and 0.3/0.84/1
  private val FIRE = pal(0x5C0F05, 0xC83A0A, 0xFF850F, 0xFFE65C, 0xFFF8D0)           // the house fire
  private val FLAME = pal(0x420A02, 0, 0xFF5A10, 0xFFE05A, 0xFFF8D0)
  private val RING_FIRE = pal(0x3C1404, 0xB2400F, 0xF2801E, 0xFFC84E, 0xFFF8DC)
  private val FIREBALL = pal(0x4A1004, 0xD8400C, 0xFF8A18, 0xFFE070, 0xFFFBE0)
  private val SMOKE = pal(0x1C1612, 0x48403A, 0x645A52, 0x8C827A, 0xB4AAA0)
  private val CLOCK = pal(0x291709, 0xB8862E, 0xFFC747, 0xFFDB6B, 0xFFF2B8)           // the rift's gold rim 1/0.78/0.28
  private val WHIRL = pal(0x08020F, 0x33176B, 0x7557E6, 0xC7A8FF, 0xF0E6FF)           // its whirlpool, 0.46/0.34/0.9
  private val SAND = pal(0x3A2604, 0xC8962E, 0xFFD666, 0xFFEBA8, 0xFFFFFF)            // his hourglass's sand
  private val GLASS = pal(0x1E1A3A, 0x8E9AC8, 0xD8E6FF, 0xF4F8FF, 0xFFFFFF)
  private val REP = pal(0x1C0A3D, 0x6A3FCC, 0xA66BFF, 0xD8C2FF, 0xFFFFFF)              // the Graviton's push, 0.65/0.42/1
  private val REP_PALE = pal(0x1C0A3D, 0x9A7ADB, 0xCDB8FF, 0xEEE6FF, 0xFFFFFF)
  private val REP_DUST = pal(0x241A3A, 0x6E6490, 0x9A90B8, 0xC4BCDC, 0xFFFFFF)

  private val _qx = new Array[Float](16)
  private val _qy = new Array[Float](16)
  // A clock's twelve hours round it
  private val HOUR_C = Array.tabulate(12)(i => Math.cos(i * Math.PI / 6).toFloat)
  private val HOUR_S = Array.tabulate(12)(i => Math.sin(i * Math.PI / 6).toFloat)

  /** The fangs round a maw's lips `rho` of the footprint out, `n` of them pointing in, `len` of the footprint long: inked
    * as one (every ink, then every fang), lit on their left. */
  private def fangs(n: Int, rho: Float, len: Float, rot: Float, a: Float): Unit = {
    if (layer != GROUND || a <= 0.02f || rho <= 0.02f) return
    val f = H / W
    var pass = 0
    while (pass < 2) {
      val e = if (pass == 0) 1.2f * k else 0f
      var i = 0
      while (i < n) {
        val th = rot + i * TWO_PI / n
        val c = cosf(th); val s = sinf(th)
        val hw = 0.3f * TWO_PI / n
        val r0 = W * rho + e; val r1 = Math.max(0.5f, W * (rho - len) - e)
        _qx(0) = cx + cosf(th - hw) * r0; _qy(0) = cy + sinf(th - hw) * r0 * f
        _qx(1) = cx + cosf(th + hw) * r0; _qy(1) = cy + sinf(th + hw) * r0 * f
        _qx(2) = cx + c * r1; _qy(2) = cy + s * r1 * f
        if (pass == 0) sb.fillPolygon(_qx, _qy, 3, FANG(INK), FANG(INK + 1), FANG(INK + 2), 0.92f * a)
        else sb.fillPolygon(_qx, _qy, 3, FANG(BODY), FANG(BODY + 1), FANG(BODY + 2), a)
        i += 1
      }
      pass += 1
    }
  }

  /** `n` cubes (pink and cyan by turns) on the ground being drawn in along a spiral from `rho0` to the middle over
    * [t0, t1] (`out` the other way, flung out from the middle to `rho0`, hopping), in the ground layer: they slide along
    * it, under whoever stands there. */
  private def cubes(n: Int, t0: Float, t1: Float, rho0: Float, twist: Float, size: Float, out: Boolean, sd: Int): Unit = {
    if (layer != GROUND) return
    var i = 0
    while (i < n) {
      val hA = hash(seed + sd, i); val hB = h01(seed + sd, 10 + i)
      val st = t0 + (t1 - t0) * 0.25f * hB
      val u = seg(T, st, t1)
      if (u > 0f && u < 1f) {
        val th0 = (i + 0.4f * hA) * TWO_PI / n
        val e = if (out) easeOut3(u) else u * u
        val rho = if (out) 0.1f + (rho0 * (0.75f + 0.25f * hB) - 0.1f) * e else rho0 * (0.8f + 0.2f * hB) * (1f - e)
        val ang = th0 + (if (out) 0.3f * e else twist * e)
        val hop = if (out) Math.abs(sinf(u * PI * 3f)) * (1f - u) * 7f * k else 0f
        val s = size * k * (0.8f + 0.4f * hB) * (if (out) 1f else 1f - 0.5f * e)
        val a = if (out) 1f - smooth(seg(u, 0.75f, 1f)) else Math.min(1f, u * 6f) * (1f - smooth(seg(u, 0.85f, 1f)))
        Toon.cube(gx(cosf(ang), rho), gy(sinf(ang), rho) - hop, s, if ((i & 1) == 0) CUBE_PINK else CUBE_CYAN, a)
      }
      i += 1
    }
  }

  /** The Chronomancer's hourglass at (x, y), `s` half its height, turned `ang`: two bulbs of glass inked, gold caps at
    * either end, `top` of its sand in the upper bulb and the rest heaped in the lower (as it stands now). */
  private val HX = Array(-0.78f, 0.78f, 0.84f, 0.14f, -0.14f, -0.84f)
  private val HY = Array(-1f, -1f, -0.62f, -0.06f, -0.06f, -0.62f)
  private def hourglass(x: Float, y: Float, s: Float, ang: Float, top: Float, a: Float): Unit = {
    if (a <= 0.02f || s < 2f) return
    val c = cosf(ang); val sn = sinf(ang)
    var half = 0
    while (half < 2) {
      val m = if (half == 0) 1f else -1f
      var pass = 0
      while (pass < 2) {
        val e = if (pass == 0) 1.5f * k else 0f
        var i = 0
        while (i < 6) {
          val lx = HX(i) * s + Math.signum(HX(i)) * e; val ly = (HY(i) * s - (if (i < 2 || i == 2 || i == 5) e else -e * 0.3f)) * m
          _qx(i) = x + lx * c - ly * sn; _qy(i) = y + lx * sn + ly * c
          i += 1
        }
        if (pass == 0) sb.fillPolygon(_qx, _qy, 6, GLASS(INK), GLASS(INK + 1), GLASS(INK + 2), 0.95f * a)
        else sb.fillPolygon(_qx, _qy, 6, GLASS(BODY), GLASS(BODY + 1), GLASS(BODY + 2), 0.8f * a)
        pass += 1
      }
      // its sand: `top` of it in this half's bulb when this is the top half; it lies against whichever end is down
      val frac = if (half == 0) top else 1f - top
      if (frac > 0.04f) {
        val below = (half == 1) == (c >= 0f)
        val fill = 0.9f * frac
        val yA = if (below) -0.98f + fill else -0.08f
        val yB = if (below) -0.98f else -0.08f - fill
        val wA = Math.min(0.8f, 0.14f + 0.7f * (-0.06f - yA) / 0.56f) * 0.88f
        val wB = Math.min(0.8f, 0.14f + 0.7f * (-0.06f - yB) / 0.56f) * 0.88f
        _qx(0) = -wA; _qy(0) = yA; _qx(1) = wA; _qy(1) = yA; _qx(2) = wB; _qy(2) = yB; _qx(3) = -wB; _qy(3) = yB
        var i = 0
        while (i < 4) {
          val lx = _qx(i) * s; val ly = _qy(i) * s * m
          _qx(i) = x + lx * c - ly * sn; _qy(i) = y + lx * sn + ly * c
          i += 1
        }
        sb.fillPolygon(_qx, _qy, 4, SAND(BODY), SAND(BODY + 1), SAND(BODY + 2), a)
      }
      half += 1
    }
    // the gold caps across either end, and a shine down the glass
    var end = 0
    while (end < 2) {
      val m = if (end == 0) 1f else -1f
      val ly = -1.06f * s * m
      val bx = x - ly * sn; val by = y + ly * c
      val hx = c * s * 1.02f; val hy = sn * s * 1.02f
      sb.strokeLine(bx - hx, by - hy, bx + hx, by + hy, s * 0.24f + 2.6f * k, CLOCK(INK), CLOCK(INK + 1), CLOCK(INK + 2), 0.95f * a)
      sb.strokeLine(bx - hx, by - hy, bx + hx, by + hy, s * 0.24f, CLOCK(BODY), CLOCK(BODY + 1), CLOCK(BODY + 2), a)
      end += 1
    }
    val lx0 = -0.5f * s; val ly0 = -0.72f * s; val lx1 = -0.6f * s; val ly1 = -0.5f * s
    sb.strokeLine(x + lx0 * c - ly0 * sn, y + lx0 * sn + ly0 * c, x + lx1 * c - ly1 * sn, y + lx1 * sn + ly1 * c, s * 0.12f,
      1f, 1f, 1f, 0.8f * a)
  }

  /** A clock's hand lying on the ground from the middle along screen angle `ang`, `len` of the footprint long and `w`
    * units wide at its widest: a long diamond inked, gold. */
  private def hand(ang: Float, len: Float, w: Float, a: Float): Unit = {
    if (layer != GROUND || a <= 0.02f) return
    val f = H / W
    val c = cosf(ang); val s = sinf(ang)
    var pass = 0
    while (pass < 2) {
      val e = if (pass == 0) 1.4f * k else 0f
      val l = W * len + e; val back = W * len * 0.16f + e
      val hw = w * 0.5f + e
      _qx(0) = cx - c * back; _qy(0) = cy - s * back * f
      _qx(1) = cx + c * l * 0.3f - s * hw; _qy(1) = cy + (s * l * 0.3f) * f + c * hw * f
      _qx(2) = cx + c * l; _qy(2) = cy + s * l * f
      _qx(3) = cx + c * l * 0.3f + s * hw; _qy(3) = cy + (s * l * 0.3f) * f - c * hw * f
      if (pass == 0) sb.fillPolygon(_qx, _qy, 4, CLOCK(INK), CLOCK(INK + 1), CLOCK(INK + 2), 0.95f * a)
      else sb.fillPolygon(_qx, _qy, 4, CLOCK(BODY), CLOCK(BODY + 1), CLOCK(BODY + 2), a)
      pass += 1
    }
  }

  private[blasts] def inward(st: Int): Unit = {
    (st: @scala.annotation.switch) match {
      case S_REPULSE =>
        // Gravity turned inside out: a burst on the ground, rings shoving out over it one after another, his cubes flung
        // out along the ground, streaks and dust driven away from the middle. Nothing over the heads in it.
        popFlat(0f, 0.18f, 0.42f, 12, REP, 2000)
        shock(0f, 0.42f, 11f, REP)
        shock(0.1f, 0.54f, 5f, REP_PALE)
        streaks(10, 0.02f, 0.36f, 0.15f, 1.05f, 0.35f, 3f, 0.72f, 0.55f, 1f, 0.9f, 1)
        Matter.dust(5, 0.02f, 0.8f, 0.25f, 1f, 11f, REP_DUST, 0.75f, 2010)
        cubes(6, 0f, 0.85f, 0.85f, 0f, 6.4f, out = true, 2020)

      case S_GRAVITY =>
        // The Graviton's black hole: rings of bent light closing in from the edge of all it holds, a disk whirling in to
        // a hole of black, his cubes sucked in after it; then it collapses into a flash and a ring races out
        val col = 0.7f
        popFlat(0f, 0.12f, 0.32f, 9, DISK, 2101)
        var r = 0
        while (r < 3) {
          val u = seg(T, 0.15f * r, 0.15f * r + 0.42f)
          if (u > 0f && u < 1f) ring(0.97f - 0.72f * u * u, 3.6f * k * (1f - 0.4f * u), 1.4f * k, DISK,
            Math.min(1f, u * 8f) * (1f - smooth(seg(u, 0.7f, 1f))))
          r += 1
        }
        val dp = seg(T, 0f, col)
        if (dp > 0f && dp < 1f) {
          val ga = Math.min(1f, dp * 8f) * (1f - smooth(seg(dp, 0.88f, 1f)))
          val shrink = 1f - 0.45f * smooth(dp)
          val spin = -MS * 0.0042f + hash(seed, 2100) * PI
          var j = 0
          while (j < 3) {
            spiralArm(0.8f * shrink, 0.16f * shrink, spin + j * TWO_PI / 3, 2.6f, 13f * k, 14, DISK, ga, front = HOT, back = BODY)
            j += 1
          }
        }
        cubes(6, 0.02f, col, 0.8f, 3.2f, 5.6f, out = false, 2110)
        val hr = 0.19f * easeOut3(seg(T, 0f, 0.12f)) * (1f - smooth(seg(T, col - 0.08f, col)))
        if (hr > 0.005f) {
          // the gas piling up hot round its edge, the hole, the ring of light hugging it
          ring(hr * 1.45f, 7f * k, 1.4f * k, DISK, 1f, front = BODY, back = HOT)
          disc(hr, HOLE, 1f, heart = BODY, rim = LIGHT)
          ring(hr + 0.012f, 2.6f * k, 1.1f * k, PHOTON, 1f, front = HOT, back = LIGHT)
        }
        popFlat(col - 0.01f, 0.2f, 0.55f, 12, DISK, 2120)
        shock(col - 0.02f, 0.98f, 6f, DISK)

      case S_VOID_PULL =>
        // The Shadowfiend's maw opening on the ground: arms of shadow spiralling in to its lips, fangs round the dark,
        // his third eye glaring out of it, shadow dragged in over the ground; it snaps shut and bursts
        val col = 0.66f
        popFlat(0f, 0.14f, 0.36f, 9, VOID, 2201)
        val open = easeOut3(seg(T, 0f, 0.14f)) * (1f - smooth(seg(T, col - 0.1f, col)))
        if (open > 0.01f) {
          disc(0.7f * (0.4f + 0.6f * open), MAW_FLOOR, 0.85f * open, heart = SHADE, rim = BODY, inkA = 0.6f)
          val spin = MS * 0.0036f + hash(seed, 2200) * PI
          var j = 0
          while (j < 4) {
            spiralArm(0.95f * (0.55f + 0.45f * open), 0.2f, spin + j * TWO_PI / 4, -2.3f, 10f * k, 10, MAW, open)
            j += 1
          }
          val lr = 0.25f * open
          disc(lr, MAW_FLOOR, 1f, heart = INK, rim = SHADE)
          ring(lr, 4.4f * k, 1.5f * k, LIPS, open)
          fangs(8, lr * 0.97f, lr * 0.36f, -spin * 0.5f, open)
          if (layer == GROUND)
            eye(cx, cy - 1f * k, 8.5f * k * open, smooth(seg(T, 0.08f, 0.22f)), sinf(MS * 0.004f) * 0.7f, FIEND_EYE, open)
        }
        Matter.dust(5, 0.02f, col, 0.98f, 0.18f, 11f, VOID_DUST, 0.8f, 2210, flat = 0.5f)
        popFlat(col - 0.02f, 0.22f, 0.5f, 10, VOID, 2220)
        shock(col - 0.03f, 0.97f, 7f, VOID)
        if (layer != AIR) return
        sparks(10, col, 0.98f, 0.9f, 22f, 9f, 2.2f, VOID_SPARK, 2230)

      case S_FIRE_VORTEX =>
        // The Inferno's whirl of fire: arms of the house fire turning in over the scorched ground, flames dragged round
        // and in with them; it goes up as a fireball, a ring of fire racing out, its smoke rising
        val col = 0.68f
        soot(0.62f, 10, 0.12f, 0.04f, 0.02f, 0.6f, out = 0.78f, sd = 2300)
        popFlat(0f, 0.14f, 0.36f, 9, FIRE, 2301)
        val dp = seg(T, 0f, col)
        if (dp > 0f && dp < 1f) {
          val ga = Math.min(1f, dp * 7f) * (1f - smooth(seg(dp, 0.85f, 1f)))
          val shrink = 1f - 0.4f * smooth(dp)
          val spin = -MS * 0.0048f + hash(seed, 2310) * PI
          var j = 0
          while (j < 4) {
            spiralArm(0.92f * shrink, 0.1f, spin + j * TWO_PI / 4, 2.8f, 11f * k, 14, FIRE, ga, front = LIGHT, back = SHADE)
            j += 1
          }
          // flames dragged round and in, far to near
          val n = Math.max(4, (7 * (0.6f + 0.4f * det) + 0.5f).toInt)
          var i = 0
          while (i < n) {
            val th = (i + 0.4f * hash(seed, 2320 + i)) * TWO_PI / n + spin * 0.9f + 2.2f * dp * dp
            // out at the rim, past everyone in it, till the last of the pull drags them in
            val rr = 0.86f * (1f - 0.78f * dp * dp * dp) * (0.88f + 0.12f * h01(seed, 2330 + i))
            _ux(i) = gx(cosf(th), rr); _ordY(i) = gy(sinf(th), rr); _us(i) = th
            i += 1
          }
          sortFarToNear(n)
          var jj = 0
          while (jj < n) {
            val i2 = _ord(jj)
            val y = _ordY(i2)
            if (mine(y)) {
              val up = popBack(seg(T, 0.02f + 0.02f * i2, 0.14f + 0.02f * i2))
              val h = 26f * k * up * (0.85f + 0.15f * sinf(MS * 0.02f + i2 * 1.7f)) * (1f - smooth(seg(dp, 0.7f, 0.95f)))
              // leaning the way they are swept round
              val lean = -sinf(_us(i2)) * 9f * k
              Toon.flame(_ux(i2), y, 6f * k, h, lean, (if ((i2 & 1) == 0) 1f else -1f) * 0.14f, FLAME, 1f)
            }
            jj += 1
          }
        }
        popFlat(col - 0.02f, 0.2f, 0.5f, 10, FIRE, 2340)
        shock(col - 0.02f, 0.98f, 8f, RING_FIRE)
        if (layer != AIR) return
        // the fireball: four clouds of fire popping out over where it was, cooling and rising
        val fb = seg(T, col - 0.02f, 0.9f)
        if (fb > 0f && fb < 1f) {
          val sc = popBack(Math.min(1f, fb * 5f)) * (1f - 0.55f * smooth(seg(fb, 0.35f, 1f)))
          val fa = 1f - smooth(seg(fb, 0.6f, 1f))
          var pass = 0
          while (pass < 2) {
            var i = 0
            while (i < 4) {
              val th = i * TWO_PI / 4 + 0.6f
              val x = cx + cosf(th) * W * 0.07f * (1f + fb); val y = cy - 22f * k - 26f * k * fb + sinf(th) * H * 0.07f
              val rr = (if (i == 0) 13f else 10.5f) * k * sc
              if (pass == 0) cloudInk(x, y, rr, rr * 0.86f, i + fb, seed + i, 1.9f * k, FIREBALL(INK), FIREBALL(INK + 1), FIREBALL(INK + 2), 0.92f * fa)
              else cloudBody(x, y, rr, rr * 0.86f, i + fb, seed + i, mix(FIREBALL(LIGHT), FIREBALL(BODY), fb),
                mix(FIREBALL(LIGHT + 1), FIREBALL(BODY + 1), fb), mix(FIREBALL(LIGHT + 2), FIREBALL(BODY + 2), fb),
                mix(FIREBALL(BODY), FIREBALL(SHADE), fb), mix(FIREBALL(BODY + 1), FIREBALL(SHADE + 1), fb),
                mix(FIREBALL(BODY + 2), FIREBALL(SHADE + 2), fb), FIREBALL(SHADE), FIREBALL(SHADE + 1), FIREBALL(SHADE + 2), fa)
              i += 1
            }
            pass += 1
          }
        }
        smoke(4, col + 0.1f, 1f, 0.12f, 64f, 8f, 12f, SMOKE, 0.85f, 2350, out = 0.06f, lift = 40f)
        sparks(8, col - 0.02f, 1f, 0.85f, 26f, 9f, 2.2f, FLAME, 2360)

      case _ => // S_TEMPORAL
        // The Chronomancer's rift: a clock lying on the ground over a whirlpool of time, its hands racing backwards and
        // slowing, sand spiralling in, his hourglass over it turning over and its sand running back up
        popFlat(0f, 0.16f, 0.4f, 10, CLOCK, 2400)
        val ca = life(T, 0.06f, 0.7f)
        val sc = popBack(seg(T, 0f, 0.12f))
        if (ca > 0.01f) {
          disc(0.8f * sc, WHIRL, 0.8f * ca, heart = INK, rim = BODY, inkA = 0.5f, maxPts = 16)
          val spin = MS * 0.004f + hash(seed, 2410) * PI
          var j = 0
          while (j < 2) {
            spiralArm(0.74f * sc, 0.1f, spin + j * PI, -2.4f, 7f * k, 10, WHIRL, 0.85f * ca, front = LIGHT, back = BODY)
            j += 1
          }
          ring(0.86f * sc, 5.4f * k, 1.6f * k, CLOCK, ca)
          // its hours: a wedge at each, longer at the quarters
          if (layer == GROUND) {
            val f = H / W
            var i = 0
            while (i < 12) {
              val c = HOUR_C(i); val s = HOUR_S(i)
              val long = i % 3 == 0
              val r0 = W * 0.82f * sc; val r1 = W * (if (long) 0.66f else 0.72f) * sc
              val hw = (if (long) 2.4f else 1.4f) * k
              _qx(0) = cx + c * r0 - s * hw; _qy(0) = cy + (s * r0 + c * hw) * f
              _qx(1) = cx + c * r0 + s * hw; _qy(1) = cy + (s * r0 - c * hw) * f
              _qx(2) = cx + c * r1; _qy(2) = cy + s * r1 * f
              sb.fillPolygon(_qx, _qy, 3, CLOCK(LIGHT), CLOCK(LIGHT + 1), CLOCK(LIGHT + 2), ca)
              i += 1
            }
          }
          // the hands, racing backwards and slowing
          val sweep = -(MS * 0.012f) * (1f - 0.55f * T) + hash(seed, 2420) * PI
          hand(sweep / 12f + 1.3f, 0.4f * sc, 6f * k, ca)
          hand(sweep, 0.62f * sc, 4.2f * k, ca)
          if (layer == GROUND) {
            sb.fillOval(cx, cy, 4f * k, 2.4f * k, CLOCK(HOT), CLOCK(HOT + 1), CLOCK(HOT + 2), ca, 10)
            // sand spiralling in
            var g = 0
            while (g < 5) {
              val tt = (T * 1.6f + g / 5f) % 1f
              val ang = g * 1.26f + tt * 4.2f + spin * 0.3f
              val rr = 0.78f * (1f - tt)
              val gx0 = gx(cosf(ang), rr); val gy0 = gy(sinf(ang), rr)
              val ga = ca * Math.min(1f, (1f - tt) * 3f)
              sb.fillOval(gx0, gy0, 2.1f * k, 1.7f * k, SAND(LIGHT), SAND(LIGHT + 1), SAND(LIGHT + 2), ga, 6)
              g += 1
            }
          }
        }
        if (layer != AIR) return
        // the hourglass over it: popping out, turning over, its sand running back up into the top
        val hp = seg(T, 0.02f, 0.94f)
        if (hp > 0f && hp < 1f) {
          val s = 11f * k * popBack(Math.min(1f, hp * 6f))
          val turn = PI * smooth(seg(hp, 0.06f, 0.22f))
          // upright its sand has all but run out of its top; turned over, the sand runs again, time from the start
          val top = 0.1f + 0.75f * smooth(seg(hp, 0.25f, 0.88f))
          val y = cy - (64f + 6f * sinf(hp * 6f)) * k
          hourglass(cx, y, s, turn + sinf(MS * 0.005f) * 0.06f, top, 1f - smooth(seg(hp, 0.8f, 1f)))
        }
        // shards of time turning backwards round it
        var i = 0
        while (i < 2) {
          val u = seg(T, 0.06f, 0.9f)
          if (u > 0f && u < 1f) {
            val th = (i + 0.3f * hash(seed, 2430 + i)) * PI - u * 3f
            val rr = 0.62f - 0.3f * smooth(u)
            twinkle(gx(cosf(th), rr), gy(sinf(th), rr) - (10f + 4f * sinf(MS * 0.006f + i)) * k, 3.6f * k, u * 4f + i, CLOCK,
              life(u, 0.1f, 0.75f))
          }
          i += 1
        }
    }
  }
}
