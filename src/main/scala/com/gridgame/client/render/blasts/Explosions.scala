package com.gridgame.client.render.blasts

import GLBlastRenderers._
import BlastKit._
import Pieces._
import Toon._

/**
 * Explosions: a cartoon blast's whole anatomy — a white-hot flash, a fireball popping out past its size, billowing
 * and coming apart as it cools, what it throws flying out on arcs that fall and bounce, smoke rolling up and
 * shrinking away, and on the ground a scorch, cracks and a ring racing out to the edge of what it hit. Each is its
 * thrower's, the end of the projectile that set it off: the Soldier's frag throws olive shrapnel and its pull ring,
 * his rocket a red fin and a ring of smoke rolling out; the Bombardier's comic bomb a KA-BOOM and a cloud of black
 * smoke its eyes peer out of, his cluster its bomblets on their red strap, his shark rocket its teeth; the Cyborg's
 * arm rocket a ball of cyan plasma, the Railgunner's EMP coil rings and copper; the Pirate's cannonball white
 * powder smoke, splinters and the ball itself; the Pilot's napalm a sheet of fire and oily smoke; the Inferno's
 * blast his own grinning face in a tower of fire; the Magma Knight's eruption a fountain of lava; a mine its hazard
 * plates.
 */
private[blasts] object Explosions {
  // Heat ramps, hottest first: white-hot, yellow, orange, red, smoke. A fireball's clouds run down one as they cool.
  private val PAL_FIRE = Array(1f, 0.98f, 0.86f, 1f, 0.84f, 0.26f, 1f, 0.5f, 0.1f, 0.78f, 0.16f, 0.06f, 0.3f, 0.26f, 0.25f)
  private val PAL_PLASMA = Array(0.94f, 1f, 1f, 0.45f, 0.94f, 1f, 0.16f, 0.6f, 1f, 0.2f, 0.18f, 0.66f, 0.36f, 0.42f, 0.52f)
  private val PAL_EMP = Array(0.96f, 0.99f, 1f, 0.55f, 0.82f, 1f, 0.28f, 0.48f, 1f, 0.26f, 0.26f, 0.6f, 0.34f, 0.36f, 0.44f)
  private val PAL_CANNON = Array(1f, 0.97f, 0.8f, 1f, 0.72f, 0.24f, 0.86f, 0.42f, 0.16f, 0.66f, 0.62f, 0.58f, 0.8f, 0.79f, 0.76f)
  private val PAL_NAPALM = Array(1f, 0.96f, 0.72f, 1f, 0.74f, 0.18f, 0.98f, 0.4f, 0.06f, 0.6f, 0.12f, 0.04f, 0.14f, 0.12f, 0.12f)
  private val PAL_INFERNO = Array(1f, 1f, 0.9f, 1f, 0.88f, 0.32f, 1f, 0.52f, 0.1f, 0.74f, 0.14f, 0.05f, 0.3f, 0.2f, 0.2f)
  private val PAL_ERUPTION = Array(1f, 0.92f, 0.6f, 1f, 0.62f, 0.12f, 0.9f, 0.26f, 0.04f, 0.46f, 0.1f, 0.04f, 0.24f, 0.21f, 0.2f)

  // Tones: ink, shade, body, light, hot
  private val SMOKE = pal(0x221E1C, 0x58524C, 0x7C756E, 0xA59E95, 0xD0CAC0)
  private val SMOKE_BLACK = pal(0x08080C, 0x1C1C24, 0x31313C, 0x55556A, 0x8A8AA0)
  private val SMOKE_POWDER = pal(0x38342F, 0xA29D94, 0xCBC7BE, 0xEEEBE4, 0xFFFFFF)
  private val SMOKE_OIL = pal(0x060404, 0x1A1512, 0x2C2521, 0x4A3F38, 0x6A5E56)
  private val SMOKE_ASH = pal(0x120E0C, 0x36302D, 0x4E4643, 0x726864, 0x968C86)
  private val SMOKE_STEEL = pal(0x12161E, 0x4C5566, 0x6C7788, 0x99A4B6, 0xC8D0DC)

  private val RING_FIRE = pal(0x3C1404, 0xB2400F, 0xF2801E, 0xFFC84E, 0xFFF8DC)
  private val RING_BOMB = pal(0x3C2004, 0xC07A0A, 0xFFC21A, 0xFFE680, 0xFFFFFF)
  private val RING_PLASMA = pal(0x06203C, 0x1E78C8, 0x3FC0FF, 0xA6EEFF, 0xFFFFFF)
  private val RING_EMP = pal(0x0A1442, 0x2A52C8, 0x4C8CFF, 0xA8CCFF, 0xF4F8FF)
  private val RING_POWDER = pal(0x3A3530, 0x8E887E, 0xCFC9BE, 0xF2EEE6, 0xFFFFFF)
  private val RING_LAVA = pal(0x3C0E02, 0xB83A06, 0xFF6A10, 0xFFB040, 0xFFF2B4)
  private val RING_MINE = pal(0x2C2404, 0xA88412, 0xF2C21A, 0xFFE88A, 0xFFFFFF)

  private val FLASH_FIRE = pal(0x5A1C04, 0, 0, 0xFFB52A, 0)
  private val FLASH_BLUE = pal(0x0A2852, 0, 0, 0x6AD8FF, 0)
  private val FLASH_EMP = pal(0x0C1A50, 0, 0, 0x7AA8FF, 0)

  private val SPARK_FIRE = pal(0x5A1C04, 0, 0, 0xFFC050, 0xFFF6C8)
  private val SPARK_STEEL = pal(0x1C1E24, 0, 0, 0xB8BEC8, 0xE8ECF2)
  private val SPARK_BLUE = pal(0x0A2050, 0, 0, 0x7AD8FF, 0xE8FAFF)

  // What blows apart
  private val OLIVE = pal(0x141A0A, 0x4A5226, 0x6B783D, 0xA3B266, 0xC9D69A)
  private val DIRT = pal(0x1E140A, 0x4A3622, 0x6E5236, 0x9C7C56, 0xC0A07A)
  private val STEEL = pal(0x16181E, 0x5A606C, 0x8A909C, 0xD4DAE4, 0xFFFFFF)
  private val FIN_RED = pal(0x2A0606, 0x8E1A12, 0xE0331F, 0xFF7A62, 0xFFFFFF)  // the rocket's warhead red (agent 07's)
  private val HULL = pal(0x1E2228, 0x8A9098, 0xC8CDD4, 0xF2F4F8, 0xFFFFFF)
  private val SHELL = pal(0x040406, 0x15151C, 0x2B2B38, 0x7A7F98, 0xFFFFFF)
  private val STRAP = pal(0x2A0604, 0x8A100E, 0xDB2924, 0xFF7A6A, 0x2B2B38)
  private val TOOTH = pal(0x2A2A30, 0xC8C8CC, 0xF6F6F2, 0xFFFFFF, 0xFFFFFF)
  private val GUNMETAL = pal(0x0C0E14, 0x262A36, 0x3D4252, 0x8A93AA, 0xFFFFFF)
  private val COPPER = pal(0x2E1404, 0xA45E1E, 0xEB9442, 0xFFD08A, 0xFFFFFF)
  private val WOOD = pal(0x24140A, 0x5E3C1C, 0x94663A, 0xC89A62, 0xE6C08A)
  private val IRON = pal(0x060608, 0x18181C, 0x2E2E34, 0x8E8E98, 0xE8E8EE)
  private val NAPALM_GLOB = pal(0x3A1004, 0xC04808, 0xFF8A1E, 0xFFC050, 0xFFF4B0)
  private val LAVA_GLOB = pal(0x3A0C02, 0xB83806, 0xFF7A16, 0xFFB848, 0xFFF0A8)
  private val CRUST = pal(0x0E0807, 0x2A1E1B, 0x3E2E2A, 0xFF7A1A, 0xFFB050)
  private val HAZARD = pal(0x0E0D0B, 0x2E2C28, 0x45433C, 0x8C887E, 0xF2C21A)

  private val FLAME_NAPALM = pal(0x3A0A02, 0, 0xF0500E, 0xFFD24A, 0xFFF6C0)
  private val FLAME_INFERNO = pal(0x420A02, 0, 0xFF5A10, 0xFFE05A, 0xFFF8D0)

  private var _hr = 0f
  private var _hg = 0f
  private var _hb = 0f

  /** The colour `heat` of the way up a heat ramp (0 smoke, 1 white-hot), into _hr/_hg/_hb. */
  private def heatColor(pal: Array[Float], heat: Float): Unit = {
    val x = (1f - clamp01(heat)) * 4f
    val i = Math.min(3, x.toInt)
    val f = x - i
    val o = i * 3
    _hr = mix(pal(o), pal(o + 3), f); _hg = mix(pal(o + 1), pal(o + 4), f); _hb = mix(pal(o + 2), pal(o + 5), f)
  }

  // A fireball's clouds, worked out once and drawn in two passes
  private val _kx = new Array[Float](7)
  private val _ky = new Array[Float](7)
  private val _kr = new Array[Float](7)
  private val _kh = new Array[Float](7)
  private val _ko = new Array[Float](7)
  // Where the fireball's heart was last drawn, for what is drawn in it (the Inferno's face)
  private var fbX = 0f
  private var fbY = 0f
  private var fbR = 0f

  /**
   * The fireball: `n` clouds of fire (up to 7) bunched over where it went off, popping out past their size and back
   * over a tenth of the blast, billowing and rolling, white-hot at first and cooling down `pal` toward its smoke as
   * they drift apart and rise, shrinking away by `end`. About `size` of the footprint across, as the old lobes were,
   * so it hides whoever stands in it no more. Inked as one mass (every ink before any body).
   */
  private def fireball(n0: Int, size: Float, end: Float, rise: Float, pal: Array[Float], lift: Float = 0.16f,
                       t0: Float = 0.012f, tall: Float = 0.9f): Unit = {
    if (layer != AIR || T >= end || T < t0) return
    val n = Math.min(7, n0)
    val pop = popBack(seg(T, t0, t0 + 0.085f))
    val p = (T - t0) / (end - t0)
    val apart = smooth(seg(p, 0.22f, 1f))
    val shrink = 1f - 0.62f * smooth(seg(p, 0.45f, 1f))
    val R = W * size
    val baseY = cy - H * lift - rise * k * easeOut(p)
    val a = 1f - smooth(seg(p, 0.82f, 1f))
    var i = 0
    while (i < n) {
      val d = if (i == 0) 0f else 0.38f + 0.18f * h01(seed, 200 + i)
      val th = if (i == 0) -PI * 0.5f else (i - 1 + 0.4f * hash(seed, 210 + i)) * TWO_PI / (n - 1)
      val c = cosf(th); val s = sinf(th)
      _kr(i) = R * (if (i == 0) 0.6f else 0.4f + 0.1f * h01(seed, 220 + i)) * pop * shrink * (1f + 0.12f * p)
      _kx(i) = cx + c * d * R * (1f + 0.75f * apart)
      // the upper ones rise faster: the whole thing is a column of hot air
      _ky(i) = baseY + s * d * R * 0.8f * (1f + 0.6f * apart) - (if (s < 0f) rise * 0.5f * k * p else 0f)
      _kh(i) = 1f - seg(T, t0 + 0.04f + 0.05f * d, end * (0.7f + 0.25f * (1f - d)))
      _ko(i) = hash(seed, 230 + i) * 3f + p * 2.2f * (if ((i & 1) == 0) 1f else -1f)
      i += 1
    }
    fbX = _kx(0); fbY = _ky(0); fbR = _kr(0)
    i = 0
    while (i < n) {
      heatColor(pal, _kh(i) - 0.55f)
      cloudInk(_kx(i), _ky(i), _kr(i), _kr(i) * tall, _ko(i), seed + 240 + i, 2.5f * k,
        _hr * 0.3f, _hg * 0.26f, _hb * 0.26f, 0.95f * a)
      i += 1
    }
    i = 0
    while (i < n) {
      val h = _kh(i)
      heatColor(pal, h + 0.02f); val lr = _hr; val lg = _hg; val lb = _hb
      heatColor(pal, h - 0.26f); val br = _hr; val bg = _hg; val bb = _hb
      heatColor(pal, h - 0.42f)
      cloudBody(_kx(i), _ky(i), _kr(i), _kr(i) * tall, _ko(i), seed + 240 + i, lr, lg, lb, br, bg, bb, _hr, _hg, _hb, a)
      i += 1
    }
  }

  /** A comic KA-BOOM: a burst `size` of the footprint across popping out past its size over [t0, t0 + 0.1] and
    * shrinking away by `end`, white-hot at its heart, yellow, red at its points. */
  private def kaboom(x: Float, y: Float, size: Float, t0: Float, end: Float, spikes: Int, sd: Int): Unit = {
    if (layer != AIR) return
    val u = seg(T, t0, end)
    if (u <= 0f || u >= 1f) return
    val pop = popBack(seg(u, 0f, 0.3f))
    val r = W * size * pop * (1f - 0.55f * smooth(seg(u, 0.45f, 1f)))
    val a = 1f - smooth(seg(u, 0.75f, 1f))
    burst(x, y, r, 0.86f, spikes, 0.56f, hash(seed, sd) * 0.5f + u * 0.4f, seed + sd, 2.8f * k,
      0.32f, 0.06f, 0.03f, 1f, 1f, 0.9f, 1f, 0.86f, 0.18f, 0.94f, 0.22f, 0.1f, a)
  }

  /** A bomblet going off at ground point (x, y) at `t0`: a small KA-BOOM, its ring on the ground, a puff of black
    * smoke. */
  private def bomblet(x: Float, y: Float, t0: Float, size: Float, sd: Int): Unit = {
    val u = seg(T, t0, t0 + 0.34f)
    if (u <= 0f || u >= 1f) return
    if (layer == GROUND) {
      val q = easeOut3(seg(u, 0f, 0.45f))
      val a = 1f - smooth(seg(u, 0.3f, 0.7f))
      if (a > 0.02f) {
        // a small ring of its own: two strokes of fourteen, where a blast's ring is two ribbons of twenty-eight
        val rx = W * size * 1.6f * (0.2f + 0.8f * q); val ry = H * size * 1.6f * (0.2f + 0.8f * q)
        val lw = 3.4f * k * (1f - 0.5f * q)
        sb.strokeOval(x, y, rx, ry, lw + 2.8f * k, RING_BOMB(INK), RING_BOMB(INK + 1), RING_BOMB(INK + 2), 0.9f * a, 14)
        sb.strokeOval(x, y, rx, ry, lw, RING_BOMB(BODY), RING_BOMB(BODY + 1), RING_BOMB(BODY + 2), a, 14)
      }
    } else {
      val pop = popBack(seg(u, 0f, 0.18f))
      val r = W * size * 1.15f * pop * (1f - smooth(seg(u, 0.3f, 0.6f)))
      if (r > 1.5f) burst(x, y - H * size * 0.6f, r, 0.86f, 7, 0.56f, hash(seed, sd) * 0.6f, seed + sd, 2.2f * k,
        0.32f, 0.06f, 0.03f, 1f, 1f, 0.9f, 1f, 0.86f, 0.18f, 0.94f, 0.22f, 0.1f, 1f)
      val sp = seg(u, 0.2f, 1f)
      if (sp > 0f && sp < 1f) {
        val sr = W * size * (0.45f + 0.45f * easeOut(sp)) * (1f - 0.6f * smooth(seg(sp, 0.5f, 1f)))
        val sa = 0.92f * (1f - smooth(seg(sp, 0.6f, 1f)))
        cloudP(x, y - H * size * 0.6f - 14f * k * easeOut(sp), sr, sr * 0.82f, sp * 1.6f + sd, seed + sd, 1.8f * k,
          SMOKE_BLACK, sa)
      }
    }
  }

  /** The Pirate's cannonball, bowled out of its own blast: bouncing twice and rolling to a stop. */
  private def cannonball(): Unit = {
    if (layer != AIR) return
    val u = seg(T, 0.02f, 0.92f)
    if (u <= 0f || u >= 1f) return
    val th = hash(seed, 77) * PI
    val c = cosf(th); val s = sinf(th)
    val rho = 0.12f + 0.66f * easeOut(u)
    val bounce = Math.abs(sinf(u * PI * 2.2f)) * 16f * k * (1f - u) * (1f - u)
    val x = gx(c, rho); val groundY = gy(s, rho)
    val br = 5.4f * k
    val y = groundY - br - bounce
    val a = 1f - smooth(seg(u, 0.82f, 1f))
    sb.fillOval(x, groundY, br * 1.15f, br * 0.42f, 0f, 0f, 0f, 0.3f * a, 10)
    sb.fillOval(x, y, br + 1.8f, br + 1.8f, IRON(INK), IRON(INK + 1), IRON(INK + 2), a, 14)
    sb.fillOval(x, y, br, br, IRON(BODY), IRON(BODY + 1), IRON(BODY + 2), a, 14)
    sb.fillOval(x - br * 0.3f, y - br * 0.32f, br * 0.42f, br * 0.34f, IRON(LIGHT), IRON(LIGHT + 1), IRON(LIGHT + 2), a, 10)
    sb.fillOval(x - br * 0.42f, y - br * 0.44f, br * 0.14f, br * 0.11f, 1f, 1f, 1f, a, 6)
  }

  /** The Bombardier's bomb's eyes, peering out of its own black smoke as it clears: two white eyes under an angry
    * brow, blinking once. */
  private def bombEyes(x: Float, y: Float, a: Float): Unit = {
    if (a <= 0.02f) return
    val blink = { val b = (MS % 900f) / 900f; if (b > 0.86f && b < 0.94f) 0.15f else 1f }
    val er = 3.6f * k; val gap = 4.6f * k
    var e = -1
    while (e <= 1) {
      val ex = x + e * gap
      sb.fillOval(ex, y, er + 1.2f, er * blink + 1.2f, 0.02f, 0.02f, 0.03f, a, 10)
      sb.fillOval(ex, y, er, er * blink, 1f, 1f, 1f, a, 10)
      if (blink > 0.5f) sb.fillOval(ex + e * -0.6f * k, y + 0.6f * k, er * 0.42f, er * 0.5f, 0.04f, 0.04f, 0.05f, a, 8)
      // the brow, down toward the middle: angry
      sb.strokeLine(ex - e * er * 1.1f, y - er * 1.25f, ex + e * er * 0.9f, y - er * 0.55f, 2f * k, 0.02f, 0.02f, 0.03f, a)
      e += 2
    }
  }

  /** The Inferno's face in his fire: angry eyes and a grin, the hot white of the fire's heart, coming as the fire
    * stands tallest and going as it cools. */
  private def infernoFace(x: Float, y: Float, sz: Float, a: Float): Unit = {
    if (a <= 0.02f) return
    var e = -1
    while (e <= 1) {
      // an eye: a wedge whose top slopes down to its inner end, glaring
      val ex = x + e * sz * 0.36f; val ey = y - sz * 0.14f
      _xs(0) = ex + e * sz * 0.2f; _ys(0) = ey - sz * 0.16f
      _xs(1) = ex - e * sz * 0.22f; _ys(1) = ey + sz * 0.04f
      _xs(2) = ex + e * sz * 0.06f; _ys(2) = ey + sz * 0.17f
      sb.fillPolygon(_xs, _ys, 3, 0.36f, 0.05f, 0.02f, a)
      e += 2
    }
    // a wide grin, its corners up
    _xs(0) = x - sz * 0.5f; _ys(0) = y + sz * 0.18f
    _xs(1) = x + sz * 0.5f; _ys(1) = y + sz * 0.18f
    _xs(2) = x + sz * 0.2f; _ys(2) = y + sz * 0.46f
    _xs(3) = x - sz * 0.2f; _ys(3) = y + sz * 0.46f
    sb.fillPolygon(_xs, _ys, 4, 0.36f, 0.05f, 0.02f, a)
    sb.strokeLine(x - sz * 0.3f, y + sz * 0.24f, x + sz * 0.3f, y + sz * 0.24f, sz * 0.08f, 1f, 0.94f, 0.6f, a)
  }

  /** The frag's pull ring, flung out of the blast spinning and landing in the dirt. */
  private def pullRing(): Unit = {
    if (layer != AIR) return
    val u = seg(T, 0.02f, 0.85f)
    if (u <= 0f || u >= 1f) return
    val th = hash(seed, 91) * PI - PI * 0.5f
    val land = 0.55f
    val rho = 0.1f + 0.8f * easeOut(Math.min(1f, u / land))
    val z = if (u < land) { val v = u / land; 52f * k * 4f * v * (1f - v) } else 0f
    val x = gx(cosf(th), rho); val gy0 = gy(sinf(th), rho)
    val y = gy0 - z - 3f * k
    val a = 1f - smooth(seg(u, 0.8f, 1f))
    val spin = Math.abs(cosf(Math.min(u, land) * 22f))
    val rr = 3.6f * k
    if (z > 2f) sb.fillOval(x, gy0, rr, rr * 0.4f, 0f, 0f, 0f, 0.2f * a, 8)
    sb.strokeOval(x, y, rr * (0.3f + 0.7f * spin), rr, 3.4f * k, STEEL(INK), STEEL(INK + 1), STEEL(INK + 2), a, 9)
    sb.strokeOval(x, y, rr * (0.3f + 0.7f * spin), rr, 1.6f * k, STEEL(LIGHT), STEEL(LIGHT + 1), STEEL(LIGHT + 2), a, 9)
  }

  private[blasts] def explosion(st: Int): Unit = {
    val pal = (st: @scala.annotation.switch) match {
      case S_PLASMA => PAL_PLASMA
      case S_EMP => PAL_EMP
      case S_CANNON => PAL_CANNON
      case S_NAPALM => PAL_NAPALM
      case S_INFERNO => PAL_INFERNO
      case S_ERUPTION => PAL_ERUPTION
      case _ => PAL_FIRE
    }
    // ── On the ground: the scorch, the cracks, the ring racing out to the edge of what it hit ──
    (st: @scala.annotation.switch) match {
      case S_ERUPTION =>
        lavaPool(0.5f, 1f, 0.5f, 0.08f, 0.24f, 0.08f, 0.05f, 1)
        shock(0f, 0.5f, 7f, RING_LAVA)
      case S_NAPALM =>
        soot(0.95f, 9, 0.1f, 0.05f, 0.03f, 0.5f, 0.72f)
        shock(0f, 0.48f, 7f, RING_FIRE)
      case S_PLASMA =>
        soot(0.55f, 8, 0.04f, 0.08f, 0.14f, 0.5f)
        cracks(5, 0.6f, 0.02f, 0.12f, 3.2f, 0.05f, 0.08f, 0.12f, 0.75f, 0.5f, 0.95f, 1f, 0.9f)
        shock(0f, 0.45f, 7f, RING_PLASMA)
      case S_EMP =>
        soot(0.55f, 8, 0.05f, 0.06f, 0.1f, 0.5f)
        cracks(5, 0.55f, 0.02f, 0.12f, 3f, 0.08f, 0.07f, 0.07f, 0.7f)
        // Coil rings, one after another, as off the Railgunner's slugs
        shock(0f, 0.36f, 5f, RING_EMP)
        shock(0.07f, 0.44f, 4.2f, RING_EMP)
        shock(0.14f, 0.52f, 3.4f, RING_EMP)
      case S_CANNON =>
        soot(0.55f, 9, 0.07f, 0.05f, 0.04f, 0.55f, 0.7f)
        cracks(6, 0.62f, 0.02f, 0.1f, 3.6f, 0.1f, 0.08f, 0.06f, 0.75f)
        shock(0f, 0.5f, 7f, RING_POWDER)
      case S_INFERNO =>
        soot(0.72f, 10, 0.12f, 0.04f, 0.02f, 0.55f)
        cracks(6, 0.62f, 0.02f, 0.14f, 3.6f, 0.12f, 0.05f, 0.03f, 0.75f, 1f, 0.6f, 0.15f, 0.9f)
        shock(0f, 0.48f, 8f, RING_FIRE)
      case S_BOMB | S_CLUSTER | S_BOMB_ROCKET =>
        soot(0.66f, 10, 0.05f, 0.04f, 0.05f, 0.55f)
        cracks(5, 0.58f, 0.02f, 0.1f, 3.4f, 0.08f, 0.06f, 0.05f, 0.72f)
        shock(0f, 0.46f, 8.5f, RING_BOMB)
      case S_MINE =>
        soot(0.6f, 9, 0.07f, 0.06f, 0.05f, 0.55f)
        cracks(6, 0.6f, 0.02f, 0.12f, 3.4f, 0.09f, 0.07f, 0.06f, 0.72f)
        shock(0f, 0.46f, 7f, RING_MINE)
      case _ => // S_FRAG, S_ROCKET
        soot(0.62f, 9, 0.08f, 0.06f, 0.05f, 0.55f)
        cracks(6, 0.6f, 0.02f, 0.12f, 3.4f, 0.09f, 0.07f, 0.06f, 0.74f)
        shock(0f, 0.46f, 7.5f, RING_FIRE)
    }

    // ── Standing: napalm's sheet of fire and the inferno's ring of it; the rocket's smoke rolling out ──
    if (st == S_NAPALM) flameField(7, 0.86f, ringOf = false, 28f, 7f, 0.02f, 0.18f, 0.6f, FLAME_NAPALM, 1)
    if (st == S_INFERNO) flameField(7, 0.8f, ringOf = true, 31f, 7.4f, 0.04f, 0f, 0.55f, FLAME_INFERNO, 2)
    if (st == S_ROCKET || st == S_BOMB_ROCKET) {
      // a ring of smoke rolling out along the ground
      val u = seg(T, 0.08f, 0.95f)
      if (u > 0f && u < 1f && layer == GROUND) {
        val sp = if (st == S_ROCKET) SMOKE else SMOKE_BLACK
        val q = 0.3f + 0.58f * easeOut(u)
        val a = 0.92f * Math.min(1f, u * 8f) * (1f - smooth(seg(u, 0.62f, 1f)))
        puffRing(6, q, (10f + 6f * easeOut(u)) * (1f - 0.45f * smooth(seg(u, 0.5f, 1f))), u * 1.6f, 7, sp, a)
      }
    }
    // The bomblets of a cluster, going off one after another round the first
    if (st == S_CLUSTER) {
      var i = 0
      while (i < 5) {
        val th = (i + 0.4f * hash(seed, 500 + i)) * TWO_PI / 5
        val rr = 0.5f + 0.35f * h01(seed, 510 + i)
        bomblet(gx(cosf(th), rr), gy(sinf(th), rr), 0.12f + 0.07f * i, 0.16f, 520 + i)
        i += 1
      }
    }

    if (layer != AIR) return

    // ── The blast itself. What it throws is drawn first, so it comes out of the fireball instead of being
    // painted across it ──
    (st: @scala.annotation.switch) match {
      case S_FRAG =>
        // The Soldier's frag: olive shrapnel, its pull ring, dirt, grey smoke
        flashStar(0.04f, 0.36f, 10, FLASH_FIRE)
        sparks(10, 0f, 0.3f, 1.05f, 8f, 20f, 2.5f, SPARK_STEEL, 1)
        chunks(K_SHARD, 8, 0.01f, 0.9f, 0.95f, 44f, 3.8f, OLIVE, 2)
        chunks(K_CHIP, 4, 0.01f, 0.85f, 0.8f, 30f, 3f, DIRT, 3, shadow = false)
        pullRing()
        fireball(5, 0.4f, 0.44f, 14f, pal)
        smoke(4, 0.26f, 1f, 0.12f, 46f, 12f, 21f, SMOKE, 0.84f, 1, out = 0.08f, lift = 28f)
      case S_ROCKET =>
        // The Soldier's rocket: its red fins and steel hull flung out, a ring of smoke rolling along the ground
        flashStar(0.04f, 0.38f, 10, FLASH_FIRE)
        sparks(12, 0f, 0.34f, 1.05f, 14f, 22f, 2.4f, SPARK_FIRE, 1)
        chunks(K_CHIP, 3, 0.01f, 0.85f, 0.85f, 40f, 4.2f, FIN_RED, 2)
        chunks(K_SHARD, 4, 0.01f, 0.85f, 0.8f, 34f, 3.6f, HULL, 3)
        fireball(6, 0.39f, 0.43f, 18f, pal)
        smoke(2, 0.3f, 1f, 0.1f, 46f, 13f, 22f, SMOKE, 0.85f, 3, lift = 28f)
      case S_BOMB =>
        // The Bombardier's comic bomb: KA-BOOM, its black shell, and a cloud of black smoke its eyes peer out of
        flashStar(0.04f, 0.38f, 10, FLASH_FIRE)
        chunks(K_SHARD, 7, 0.01f, 0.85f, 0.9f, 40f, 3.6f, SHELL, 2)
        sparks(9, 0f, 0.34f, 0.95f, 16f, 16f, 2.4f, SPARK_FIRE, 3)
        kaboom(cx, cy - H * 0.32f, 0.56f, 0.01f, 0.36f, 10, 1)
        smoke(3, 0.18f, 1f, 0.2f, 40f, 12f, 20f, SMOKE_BLACK, 0.92f, 1, out = 0.2f, lift = 22f)
        // and its eyes, peering out of the cloud left where it was as the smoke clears
        val eu = seg(T, 0.2f, 1f)
        if (eu > 0f && eu < 1f) {
          val ey = cy - H * 0.3f - 30f * k * easeOut(eu)
          val er = W * 0.24f * popBack(seg(eu, 0f, 0.2f)) * (1f - 0.5f * smooth(seg(eu, 0.6f, 1f)))
          val ea = 1f - smooth(seg(eu, 0.72f, 1f))
          cloudP(cx, ey, er, er * 0.82f, eu * 1.2f, seed + 77, 2f * k, SMOKE_BLACK, ea)
          val wu = seg(eu, 0.22f, 0.88f)
          if (wu > 0f && wu < 1f) bombEyes(cx, ey + er * 0.05f, life(wu, 0.12f, 0.75f))
        }
      case S_CLUSTER =>
        flashStar(0.04f, 0.36f, 10, FLASH_FIRE)
        chunks(K_PLATE, 3, 0.01f, 0.8f, 0.9f, 38f, 3.6f, STRAP, 2)
        chunks(K_SHARD, 3, 0.01f, 0.8f, 0.85f, 36f, 3.6f, SHELL, 3)
        kaboom(cx, cy - H * 0.3f, 0.44f, 0.01f, 0.32f, 10, 1)
        smoke(3, 0.16f, 0.9f, 0.16f, 40f, 11f, 20f, SMOKE_BLACK, 0.88f, 1, out = 0.14f, lift = 22f)
      case S_BOMB_ROCKET =>
        // The Bombardier's shark rocket: KA-BOOM, its teeth and hull flung out, a ring of black smoke
        flashStar(0.04f, 0.36f, 10, FLASH_FIRE)
        sparks(12, 0f, 0.36f, 1.05f, 14f, 20f, 2.4f, SPARK_FIRE, 1)
        chunks(K_CHIP, 4, 0.01f, 0.8f, 0.85f, 36f, 2.8f, TOOTH, 2)
        chunks(K_SHARD, 3, 0.01f, 0.8f, 0.8f, 32f, 3.6f, HULL, 3)
        kaboom(cx, cy - H * 0.32f, 0.52f, 0.01f, 0.34f, 10, 1)
      case S_PLASMA =>
        // The Cyborg's arm rocket: a ball of cyan plasma, arcs out of it, hex plates of his gunmetal
        flashStar(0.04f, 0.36f, 10, FLASH_BLUE)
        chunks(K_BLOCK, 6, 0.01f, 0.8f, 0.85f, 30f, 3f, GUNMETAL, 2)
        sparks(10, 0f, 0.32f, 1f, 12f, 18f, 2.2f, SPARK_BLUE, 3)
        fireball(5, 0.32f, 0.38f, 10f, pal)
        if (T < 0.34f) {
          val epoch = (MS / 70f).toInt
          val a = 1f - smooth(T / 0.34f)
          var i = 0
          while (i < 3) {
            val th = hash(seed, 300 + i + epoch * 3) * PI + i * 2.1f
            zap(cx, cy - H * 0.2f, gx(cosf(th), 0.78f), gy(sinf(th), 0.78f), 3, 7f * k, seed + epoch * 7 + i,
              4.2f * k, RING_PLASMA, a)
            i += 1
          }
        }
        smoke(2, 0.34f, 0.95f, 0.06f, 40f, 8f, 13f, SMOKE_STEEL, 0.45f, 4, lift = 42f)
      case S_EMP =>
        // The Railgunner's EMP: a blue pulse, his copper coils and gunmetal blown apart, static crawling round
        // the edge of what it caught
        flashStar(0.04f, 0.36f, 12, FLASH_EMP)
        chunks(K_SLIVER, 6, 0f, 0.75f, 0.95f, 30f, 3.4f, COPPER, 1)
        chunks(K_SHARD, 5, 0.01f, 0.8f, 0.85f, 26f, 3.2f, GUNMETAL, 2)
        sparks(10, 0f, 0.36f, 1f, 10f, 16f, 2.2f, SPARK_BLUE, 3)
        fireball(4, 0.34f, 0.4f, 12f, pal)
        if (T > 0.06f && T < 0.52f) {
          val epoch = (MS / 80f).toInt
          val a = life(seg(T, 0.06f, 0.52f), 0.2f, 0.5f)
          var i = 0
          while (i < 4) {
            val th = (i + 0.5f * hash(seed + epoch, 400 + i)) * TWO_PI / 4
            zap(gx(cosf(th), 0.92f), gy(sinf(th), 0.92f), gx(cosf(th + 0.42f), 0.96f), gy(sinf(th + 0.42f), 0.96f),
              2, 3.2f * k, seed * 3 + epoch * 5 + i, 3f * k, RING_EMP, a, tipW = 0.5f)
            i += 1
          }
        }
        smoke(2, 0.3f, 1f, 0.08f, 40f, 8f, 14f, SMOKE_STEEL, 0.6f, 3, lift = 34f)
      case S_CANNON =>
        // The Pirate's cannonball: a puff of flame in a great bank of white powder smoke, splinters, the ball
        flashStar(0.04f, 0.36f, 9, FLASH_FIRE)
        chunks(K_SLIVER, 9, 0.01f, 0.85f, 0.95f, 40f, 3.6f, WOOD, 2)
        sparks(6, 0f, 0.3f, 0.9f, 10f, 14f, 2.2f, SPARK_FIRE, 3)
        fireball(3, 0.3f, 0.26f, 8f, pal)
        smoke(6, 0.03f, 1f, 0.26f, 32f, 14f, 23f, SMOKE_POWDER, 0.82f, 1, out = 0.36f, lift = 10f)
        cannonball()
      case S_NAPALM =>
        // The Pilot's napalm: the bomb's olive casing, globs of burning jelly, a fireball and oily black smoke
        flashStar(0.04f, 0.4f, 10, FLASH_FIRE)
        chunks(K_GLOB, 6, 0f, 0.6f, 0.95f, 30f, 2.7f, NAPALM_GLOB, 1)
        chunks(K_SHARD, 4, 0.01f, 0.8f, 0.8f, 34f, 3.4f, OLIVE, 2)
        fireball(5, 0.39f, 0.32f, 10f, pal)
        smoke(4, 0.2f, 1f, 0.24f, 54f, 11f, 19f, SMOKE_OIL, 0.84f, 2, lift = 30f)
      case S_INFERNO =>
        // The Inferno's blast: a tower of his fire, grinning out of it, in a ring of flame
        flashStar(0.045f, 0.4f, 12, FLASH_FIRE)
        sparks(12, 0.02f, 0.5f, 0.9f, 40f, 16f, 2.2f, SPARK_FIRE, 1)
        fireball(7, 0.43f, 0.49f, 30f, pal, tall = 1.05f)
        val fu = seg(T, 0.07f, 0.44f)
        if (fu > 0f && fu < 1f) infernoFace(fbX, fbY + fbR * 0.06f, fbR * 1.25f, life(fu, 0.12f, 0.72f))
        smoke(3, 0.42f, 1f, 0.1f, 54f, 11f, 21f, SMOKE_ASH, 0.75f, 2, lift = 40f)
      case S_ERUPTION =>
        // The Magma Knight's eruption: lava bombs thrown high, crust, a fountain of fire and a column of ash
        flashStar(0.05f, 0.5f, 10, FLASH_FIRE)
        chunks(K_GLOB, 9, 0f, 0.85f, 1f, 72f, 3.6f, LAVA_GLOB, 1)
        chunks(K_BLOCK, 6, 0f, 0.8f, 0.9f, 52f, 3.4f, CRUST, 2)
        fireball(5, 0.33f, 0.34f, 16f, pal)
        smoke(4, 0.14f, 1f, 0.08f, 80f, 11f, 20f, SMOKE_ASH, 0.82f, 3, lift = 32f)
      case _ => // S_MINE
        // A mine: its hazard plates and casing blown apart, a blue spark of its fuse
        flashStar(0.04f, 0.36f, 10, FLASH_FIRE)
        chunks(K_PLATE, 6, 0.01f, 0.8f, 0.9f, 38f, 3.4f, HAZARD, 1)
        sparks(9, 0f, 0.34f, 1f, 14f, 16f, 2.2f, SPARK_BLUE, 2)
        fireball(5, 0.37f, 0.4f, 12f, pal)
        smoke(2, 0.3f, 1f, 0.08f, 42f, 9f, 16f, SMOKE_STEEL, 0.65f, 3, lift = 34f)
    }
  }
}
