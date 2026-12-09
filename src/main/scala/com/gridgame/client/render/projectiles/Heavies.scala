package com.gridgame.client.render.projectiles

import com.gridgame.common.model.Projectile
import com.gridgame.client.gl.ShapeBatch
import GLProjectileRenderers.Renderer
import ProjectileKit._
import Glyphs.{_gx, _gy, loop, lumpPts, teardropPts, hash01}

/** Big things with weight, each its thrower's: the rocket (the Soldier's, the Cyborg's, the Bombardier's), the
  * boulders (rolling and bouncing on their shadows, each of what its thrower would throw) and the Tidecaller's
  * geyser. */
private[render] object Heavies {

  // ═══════════════════════════════════════════════════════════════
  //  THE ROCKET
  // ═══════════════════════════════════════════════════════════════

  final val RKT_SOLDIER = 0   // olive drab, a red warhead, a yellow band, a white star
  final val RKT_CYBORG = 1    // gunmetal, bands of cyan light, a cyan heart to its flame
  final val RKT_BOMB = 2      // the Bombardier's: blue-grey with a shark's grin and eye on its nose, hazard stripes

  // Side on, +x its nose, +y its side away from the light, in units of about an eighth of its length. The body
  // and nose are one convex outline (the ink's), filled in three bands lit to shaded and a warhead in two.
  private val RKT_HULL = Array(-6.2f, -0.85f, -1.8f, -0.85f, -0.9f, -0.66f, -0.3f, -0.3f, 0f, 0f,
    -0.3f, 0.3f, -0.9f, 0.66f, -1.8f, 0.85f, -6.2f, 0.85f)
  private val RKT_NOSE_T = Array(-1.8f, -0.85f, -0.9f, -0.66f, -0.3f, -0.3f, 0f, 0f, -1.8f, 0f)
  private val RKT_NOSE_B = Array(-1.8f, 0f, 0f, 0f, -0.3f, 0.3f, -0.9f, 0.66f, -1.8f, 0.85f)
  private val RKT_LIT = Array(-6.2f, -0.85f, -1.8f, -0.85f, -1.8f, -0.36f, -6.2f, -0.36f)
  private val RKT_MID = Array(-6.2f, -0.36f, -1.8f, -0.36f, -1.8f, 0.34f, -6.2f, 0.34f)
  private val RKT_SHD = Array(-6.2f, 0.34f, -1.8f, 0.34f, -1.8f, 0.85f, -6.2f, 0.85f)
  private val RKT_SHINE = Array(-5.7f, -0.66f, -2.2f, -0.66f, -2.3f, -0.5f, -5.6f, -0.5f)
  private val RKT_BAND = Array(-3.7f, -0.87f, -3.05f, -0.87f, -3.05f, 0.87f, -3.7f, 0.87f)
  private val RKT_FIN_A = Array(-4.4f, -0.8f, -5.9f, -2.15f, -6.7f, -2.15f, -6.25f, -0.8f)
  private val RKT_FIN_B = Array(-4.4f, 0.8f, -5.9f, 2.15f, -6.7f, 2.15f, -6.25f, 0.8f)
  private val RKT_FIN_C = Array(-4.7f, -0.14f, -6.3f, -0.2f, -6.5f, 0.2f, -4.7f, 0.14f)
  private val RKT_NOZZLE = Array(-6.15f, -0.6f, -6.85f, -0.8f, -6.85f, 0.8f, -6.15f, 0.6f)
  // The Bombardier's shark: its grin along the nose (dark red), teeth in two rows, an eye
  private val SHARK_MOUTH = Array(-0.28f, 0.1f, -2.4f, -0.18f, -2.6f, 0.2f, -1.7f, 0.66f, -0.72f, 0.42f)
  private val SHARK_TEETH = Array(
    Array(-0.62f, 0.14f, -0.94f, 0.1f, -0.8f, 0.34f), Array(-1.12f, 0.07f, -1.44f, 0.03f, -1.3f, 0.28f),
    Array(-1.62f, 0.0f, -1.94f, -0.04f, -1.8f, 0.22f), Array(-2.1f, -0.07f, -2.38f, -0.12f, -2.28f, 0.12f),
    Array(-0.96f, 0.5f, -1.26f, 0.56f, -1.06f, 0.3f), Array(-1.48f, 0.6f, -1.78f, 0.6f, -1.6f, 0.38f))
  private val _starX = new Array[Float](10)
  private val _starY = new Array[Float](10)

  // The rocket's frame: (_rx, _ry) its nose, (_rdx, _rdy) its heading, `_rk` units a local unit, `_rf` which way
  // across is its shaded side
  private var _rx = 0f; private var _ry = 0f; private var _rdx = 1f; private var _rdy = 0f; private var _rk = 1f; private var _rf = 1f
  @inline private def rx(lx: Float, ly: Float): Float = _rx + (lx * _rdx - ly * _rf * _rdy) * _rk
  @inline private def ry(lx: Float, ly: Float): Float = _ry + (lx * _rdy + ly * _rf * _rdx) * _rk
  private def rpts(local: Array[Float]): Int = {
    val n = local.length / 2
    var i = 0
    while (i < n) { _gx(i) = rx(local(i * 2), local(i * 2 + 1)); _gy(i) = ry(local(i * 2), local(i * 2 + 1)); i += 1 }
    n
  }
  @inline private def rfill(sb: ShapeBatch, local: Array[Float], r: Float, g: Float, b: Float, a: Float): Unit = {
    val n = rpts(local); sb.fillPolygon(_gx, _gy, n, r, g, b, a)
  }

  /**
   * A rocket, nose on the hitbox: a cartoon rocket side on, lit along its top and shaded along its belly (three
   * bands side by side, its warhead in two, a hard shine), its fins the near one lit and the far one dark and the
   * one toward us a dark sliver, inked as one; the house fire roaring out of its nozzle in four tongues; puffs of
   * inked smoke billowing behind it, swelling and rising. Each its thrower's (`style`): the Soldier's olive drab
   * with a red warhead, a yellow band and a white star; the Cyborg's gunmetal in bands of his cyan light, its
   * flame cyan at heart; the Bombardier's blue-grey with a shark's grin and eye painted on its nose and a band of
   * hazard stripes.
   */
  private[projectiles] def rocket(style: Int): Renderer = (proj, sx, sy, sb, tick) => {
    val phase = (tick + proj.id * 29) * 0.35
    computeAllDynamics(proj, 0.45f, 0.47f, 0.35f, phase)
    val a = dynAlpha
    val ds = Math.min(dynScale, 1.3f)
    screenDir(proj)
    val ndx = _sdx; val ndy = _sdy
    val k = 7.6f * ds
    val id = proj.id
    _rx = sx; _ry = sy; _rdx = ndx; _rdy = ndy; _rk = k; _rf = Shafts.flipOf(ndx, ndy)
    // Body, warhead, light and shade, by thrower
    val br = if (style == RKT_CYBORG) 0.5f else if (style == RKT_BOMB) 0.5f else 0.44f
    val bg = if (style == RKT_CYBORG) 0.54f else if (style == RKT_BOMB) 0.58f else 0.52f
    val bb = if (style == RKT_CYBORG) 0.62f else if (style == RKT_BOMB) 0.7f else 0.28f
    val wr = if (style == RKT_CYBORG) 0.34f else if (style == RKT_BOMB) br else 0.88f
    val wg = if (style == RKT_CYBORG) 0.36f else if (style == RKT_BOMB) bg else 0.2f
    val wb = if (style == RKT_CYBORG) 0.42f else if (style == RKT_BOMB) bb else 0.14f

    // Its shadow on the ground under it
    sb.fillOval(rx(-3.4f, 0f), sy + 13f * ds, 20f * ds, 5f * ds, 0f, 0f, 0f, 0.2f * a, 10)
    // Smoke billowing out behind, inked puffs swelling, rising and fading
    var p = 3
    while (p >= 0) {
      val t = loop(tick, 0.05, p / 4.0 + id * 0.17)
      val lat = hash2(id + 4, p) * 0.5f
      val qx = rx(-7.4f - t * 10f, lat * (1f + t * 2f)); val qy = ry(-7.4f - t * 10f, lat * (1f + t * 2f)) - t * 11f * ds
      val qr = (3.6f + 9f * t) * ds
      val qa = (1f - t * t) * 0.92f * a
      val n = lumpPts(qx, qy, qr, qr * 0.86f, 9, t * 2f + p, id + p, 0.08f)
      sb.fillFanShaded(qx - qr * 0.3f, qy - qr * 0.35f, _gx, _gy, n, 0.6f, 0.94f, 0.94f, 0.95f, qa,
        0.66f, 0.66f, 0.7f, qa, 0.3f, 0.29f, 0.31f, qa)
      p -= 1
    }
    // The flame, roaring: the house fire in four tongues (or with the Cyborg's cyan at heart)
    val flick = 0.85f + 0.15f * Math.sin(phase * 5.3).toFloat + 0.06f * hash2(tick / 2, id)
    val fx0 = rx(-6.9f, 0f); val fy0 = ry(-6.9f, 0f)
    val len = 3.6f * k * flick
    val wave = 0.18f * k
    var n = teardropPts(fx0, fy0, 1.0f * k, -ndx, -ndy, len + 2f, len, 0f, wave, phase * 3, false)
    sb.fillRibbon(_gx, _gy, n, 0.36f, 0.06f, 0.03f, a)
    n = teardropPts(fx0, fy0, 0.86f * k, -ndx, -ndy, len, len, 0f, wave, phase * 3, false)
    sb.fillRibbon(_gx, _gy, n, 0.96f, 0.36f, 0.08f, a)
    n = teardropPts(fx0, fy0, 0.62f * k, -ndx, -ndy, len * 0.66f, len, 0f, wave, phase * 3, false)
    if (style == RKT_CYBORG) sb.fillRibbon(_gx, _gy, n, 0.4f, 0.9f, 1f, a) else sb.fillRibbon(_gx, _gy, n, 1f, 0.78f, 0.24f, a)
    n = teardropPts(fx0, fy0, 0.36f * k, -ndx, -ndy, len * 0.34f, len, 0f, wave, phase * 3, false)
    sb.fillRibbon(_gx, _gy, n, 1f, 1f, 0.9f, a)

    // Inked as one: the hull, the fins, the nozzle
    val iw = 2.2f * ds
    n = rpts(RKT_FIN_A); Shafts.fillFat(sb, _gx, _gy, n, iw, 0.08f, 0.07f, 0.09f, 0.96f * a)
    n = rpts(RKT_FIN_B); Shafts.fillFat(sb, _gx, _gy, n, iw, 0.08f, 0.07f, 0.09f, 0.96f * a)
    n = rpts(RKT_NOZZLE); Shafts.fillFat(sb, _gx, _gy, n, iw, 0.08f, 0.07f, 0.09f, 0.96f * a)
    n = rpts(RKT_HULL); Shafts.fillFat(sb, _gx, _gy, n, iw, 0.08f, 0.07f, 0.09f, 0.96f * a)
    // The far fin in shade, the near one lit along its edge
    rfill(sb, RKT_FIN_A, wr * 0.62f, wg * 0.62f, wb * 0.62f, a)
    rfill(sb, RKT_FIN_B, wr, wg, wb, a)
    rfill(sb, RKT_NOZZLE, 0.26f, 0.27f, 0.31f, a)
    // The body in three bands, its warhead in two, its shine
    rfill(sb, RKT_LIT, mix(br, 1f, 0.38f), mix(bg, 1f, 0.38f), mix(bb, 1f, 0.38f), a)
    rfill(sb, RKT_MID, br, bg, bb, a)
    rfill(sb, RKT_SHD, br * 0.66f, bg * 0.66f, bb * 0.66f, a)
    rfill(sb, RKT_NOSE_T, mix(wr, 1f, 0.3f), mix(wg, 1f, 0.3f), mix(wb, 1f, 0.3f), a)
    rfill(sb, RKT_NOSE_B, wr * 0.74f, wg * 0.74f, wb * 0.74f, a)
    rfill(sb, RKT_FIN_C, wr * 0.5f, wg * 0.5f, wb * 0.5f, a)
    rfill(sb, RKT_SHINE, 1f, 1f, 1f, 0.75f * a)
    if (style == RKT_SOLDIER) {
      rfill(sb, RKT_BAND, 1f, 0.82f, 0.2f, a)
      // A white star stencilled on its side
      var i = 0
      while (i < 10) {
        val rad = if ((i & 1) == 0) 0.44f else 0.19f
        val an = -1.5708f + i * 0.6283f
        val lx = -2.45f + Math.cos(an).toFloat * rad; val ly = Math.sin(an).toFloat * rad
        _starX(i) = rx(lx, ly); _starY(i) = ry(lx, ly)
        i += 1
      }
      sb.fillFan(rx(-2.45f, 0f), ry(-2.45f, 0f), _starX, _starY, 10, 0.96f, 0.96f, 0.9f, a)
    } else if (style == RKT_CYBORG) {
      // Bands of cyan light, beating, and a light at its tip
      val pu = 0.75f + 0.25f * Math.sin(phase * 2.4).toFloat
      rfill(sb, RKT_BAND, 0.3f * pu, 0.9f * pu, 1f, a)
      _gx(0) = rx(-5.2f, -0.87f); _gy(0) = ry(-5.2f, -0.87f); _gx(1) = rx(-4.9f, -0.87f); _gy(1) = ry(-4.9f, -0.87f)
      _gx(2) = rx(-4.9f, 0.87f); _gy(2) = ry(-4.9f, 0.87f); _gx(3) = rx(-5.2f, 0.87f); _gy(3) = ry(-5.2f, 0.87f)
      sb.fillPolygon(_gx, _gy, 4, 0.3f * pu, 0.9f * pu, 1f, a)
      sb.fillOval(rx(-0.32f, 0f), ry(-0.32f, 0f), 0.24f * k, 0.24f * k, 0.6f, 1f, 1f, a, 7)
    } else {
      // The shark: its grin, its teeth, its eye; a band of hazard stripes
      rfill(sb, SHARK_MOUTH, 0.62f, 0.08f, 0.12f, a)
      var t = 0
      while (t < SHARK_TEETH.length) { rfill(sb, SHARK_TEETH(t), 0.98f, 0.97f, 0.92f, a); t += 1 }
      sb.fillOval(rx(-2.3f, -0.48f), ry(-2.3f, -0.48f), 0.26f * k, 0.22f * k, 0.98f, 0.98f, 0.96f, a, 8)
      sb.fillOval(rx(-2.2f, -0.46f), ry(-2.2f, -0.46f), 0.13f * k, 0.13f * k, 0.06f, 0.05f, 0.07f, a, 6)
      rfill(sb, RKT_BAND, 1f, 0.82f, 0.12f, a)
      var st = 0
      while (st < 3) {
        val y0 = -0.87f + st * 0.62f
        _gx(0) = rx(-3.7f, y0); _gy(0) = ry(-3.7f, y0); _gx(1) = rx(-3.7f, y0 + 0.3f); _gy(1) = ry(-3.7f, y0 + 0.3f)
        _gx(2) = rx(-3.05f, y0 + 0.56f); _gy(2) = ry(-3.05f, y0 + 0.56f); _gx(3) = rx(-3.05f, y0 + 0.26f); _gy(3) = ry(-3.05f, y0 + 0.26f)
        sb.fillPolygon(_gx, _gy, 4, 0.1f, 0.08f, 0.06f, a)
        st += 1
      }
    }
    drawChargeCrackle(sx, sy, 16f * ds, 0.9f, 0.5f, 0.2f, a, sb, phase, proj.chargeLevel)
  }

  // ═══════════════════════════════════════════════════════════════
  //  BOULDERS
  // ═══════════════════════════════════════════════════════════════

  final val ROCK_EARTH = 0    // the Earthshaker's: a clod of brown earth, a tuft of grass on it
  final val ROCK_GRANITE = 1  // the Gorilla's: grey granite, flecked
  final val ROCK_DUNG = 2     // the Beetle's: a dung ball, round, straw stuck in it
  final val ROCK_RUNE = 3     // the Golem's: grey stone, moss on it, a rune glowing cyan
  final val ROCK_SAND = 4     // the Cyclops's: a great lump of tan sandstone, banded
  final val ROCK_ROOT = 5     // the Cyclops's rooting one: the same, roots trailing off it
  final val ROCK_ICE = 6      // the Avalanche's (and the yeti's and the snowman's): blue ice under a cap of snow
  final val ROCK_MARBLE = 7   // the Colossus's: white marble, veined
  final val ROCK_CLUB = 8     // a mob's club: grey-brown stone

  // Base, shade and lit tones, and ink, for each
  private val R_BASE = Array(
    Array(0.56f, 0.4f, 0.26f), Array(0.56f, 0.56f, 0.6f), Array(0.4f, 0.31f, 0.16f), Array(0.5f, 0.53f, 0.56f),
    Array(0.78f, 0.6f, 0.4f), Array(0.78f, 0.6f, 0.4f), Array(0.44f, 0.7f, 0.94f), Array(0.9f, 0.88f, 0.84f),
    Array(0.56f, 0.5f, 0.42f))
  private val R_LIT = Array(
    Array(0.78f, 0.6f, 0.4f), Array(0.8f, 0.8f, 0.84f), Array(0.6f, 0.5f, 0.28f), Array(0.74f, 0.77f, 0.8f),
    Array(0.96f, 0.82f, 0.6f), Array(0.96f, 0.82f, 0.6f), Array(0.74f, 0.92f, 1f), Array(1f, 1f, 0.98f),
    Array(0.76f, 0.7f, 0.6f))
  private val R_SHADE = Array(
    Array(0.3f, 0.19f, 0.1f), Array(0.3f, 0.3f, 0.36f), Array(0.2f, 0.14f, 0.06f), Array(0.27f, 0.3f, 0.34f),
    Array(0.5f, 0.34f, 0.2f), Array(0.5f, 0.34f, 0.2f), Array(0.18f, 0.38f, 0.7f), Array(0.62f, 0.6f, 0.6f),
    Array(0.32f, 0.27f, 0.21f))
  private val R_INK = Array(
    Array(0.14f, 0.08f, 0.04f), Array(0.1f, 0.1f, 0.13f), Array(0.12f, 0.07f, 0.02f), Array(0.08f, 0.1f, 0.12f),
    Array(0.2f, 0.11f, 0.05f), Array(0.2f, 0.11f, 0.05f), Array(0.06f, 0.14f, 0.32f), Array(0.22f, 0.2f, 0.22f),
    Array(0.13f, 0.1f, 0.07f))

  private val _rkX = new Array[Float](24)
  private val _rkY = new Array[Float](24)

  /**
   * A boulder, its thrower's (`style`, ROCK_*): a lumpy rock rolling the way it flies and bouncing on its shadow,
   * squashed as it lands and drawn up as it leaves the ground, a thump of dust where it lands and puffs of it
   * kicked up behind; inked round as one (its outline pushed out and fanned behind it) and shaded in one fan from
   * a light up on its upper left through its tone to a shaded rim, a hard shine on it; what turns with it (cracks,
   * flecks, a tuft, moss and a rune, straw, veins, a cap of snow) sells the roll. `r` is its radius.
   */
  private[projectiles] def drawBoulder(proj: Projectile, sx: Float, sy: Float, sb: ShapeBatch, tick: Int, r: Float,
                                       style: Int): Unit = {
    val phase = (tick + proj.id * 19) * 0.3
    computeAllDynamics(proj, 0.4f, 0.32f, 0.2f, phase)
    val a = dynAlpha
    val bounceRaw = Math.sin(phase * 1.5).toFloat
    val ab = Math.abs(bounceRaw)
    val bounce = ab * 9f
    val ds = Math.min(dynScale, 1.3f)
    val rr = r * ds
    screenDir(proj)
    val ndx = _sdx; val ndy = _sdy
    val id = proj.id
    // Rolling the way it flies, about once a second
    val rot = ((tick + id * 19) * 0.1 * (if (ndx < 0f) -1 else 1)).toFloat
    // Squashed as it lands, drawn up as it leaves
    val land = if (ab < 0.25f) 1f - ab / 0.25f else 0f
    val sqx = 1f + 0.12f * land - 0.04f * (1f - land) * ab
    val sqy = 1f - 0.14f * land + 0.05f * (1f - land) * ab
    val cy = sy - bounce - rr * 0.9f * (1f - sqy) * 0.5f
    val base = R_BASE(style); val lit = R_LIT(style); val shd = R_SHADE(style); val ink = R_INK(style)
    val ice = style == ROCK_ICE
    // Dust kicked up behind it (snow for the ice), inked puffs swelling and settling
    var p = 1
    while (p >= 0) {
      val t = loop(tick, 0.05, p / 2.0 + id * 0.11)
      val qx = sx - ndx * (rr * 0.9f + t * rr * 2.2f) + hash2(id, p) * rr * 0.4f
      val qy = sy + rr * 0.25f - ndy * (rr * 0.9f + t * rr * 2.2f) - t * 7f * ds
      val qr = (3f + t * 8f) * ds
      val qa = (1f - t) * 0.7f * a
      val n = lumpPts(qx, qy, qr, qr * 0.7f, 7, t * 2f + p, id + p, 0.1f)
      if (ice) sb.fillFanShaded(qx - qr * 0.3f, qy - qr * 0.3f, _gx, _gy, n, 0.6f, 1f, 1f, 1f, qa, 0.86f, 0.93f, 1f, qa,
        0.55f, 0.7f, 0.86f, qa)
      else sb.fillFanShaded(qx - qr * 0.3f, qy - qr * 0.3f, _gx, _gy, n, 0.6f, 0.86f, 0.78f, 0.64f, qa, 0.7f, 0.6f, 0.46f, qa,
        0.46f, 0.38f, 0.28f, qa)
      p -= 1
    }
    // A thump of dust where it lands
    if (land > 0f)
      sb.strokeOval(sx, sy + rr * 0.36f, rr * (1.25f + 0.5f * (1f - land)), rr * (0.36f + 0.14f * (1f - land)),
        2.6f * land, if (ice) 0.9f else 0.76f, if (ice) 0.95f else 0.68f, if (ice) 1f else 0.54f, 0.55f * land * a, 14)
    // Its shadow, smaller the higher it bounces
    val sh = 1f - bounce * 0.025f
    sb.fillOval(sx, sy + rr * 0.36f, rr * 1.1f * sh, rr * 0.34f * sh, 0f, 0f, 0f, 0.34f * a, 12)

    // The rock: a lump turned by its roll, squashed by its bounce
    val round = style == ROCK_DUNG
    val nC = if (round) 14 else 9
    // (a rock's corners stand out up to 0.15 past its radius: drawn 0.9 of it, it is as big as it was)
    val kr = if (round) 1f else 0.9f
    val n = lumpPts(sx, cy, rr * sqx * kr, rr * 0.92f * sqy * kr, nC, rot, id * 7 + style, if (round) 0.06f else 0.15f)
    var i = 0
    while (i < n) { _rkX(i) = _gx(i); _rkY(i) = _gy(i); i += 1 }
    if (style == ROCK_ROOT) {
      // Roots trailing off it, swinging as it rolls
      var k = 0
      while (k < 3) {
        val c = (k * 4 + 1) % nC
        val x0 = _rkX(c); val y0 = _rkY(c)
        val sway = Math.sin(phase * 1.2 + k * 2).toFloat
        _pvX(0) = x0; _pvY(0) = y0
        _pvX(1) = x0 - ndx * rr * 0.45f + sway * rr * 0.12f; _pvY(1) = y0 - ndy * rr * 0.45f + rr * 0.18f
        _pvX(2) = x0 - ndx * rr * 0.85f + sway * rr * 0.28f; _pvY(2) = y0 - ndy * rr * 0.85f + rr * 0.42f
        sb.strokePolylineTapered(_pvX, _pvY, 3, 4.8f * ds, 2.4f, 0.12f, 0.08f, 0.03f, 0.92f * a, 0.8f * a)
        sb.strokePolylineTapered(_pvX, _pvY, 3, 2.8f * ds, 0.8f, 0.52f, 0.36f, 0.18f, a, a)
        k += 1
      }
    }
    // Ink: the outline pushed out from its middle and fanned behind it
    val hw = 1.7f * ds
    i = 0
    while (i < n) {
      val dx0 = _rkX(i) - sx; val dy0 = _rkY(i) - cy
      val kk = hw / Math.max(1e-3f, Math.sqrt(dx0 * dx0 + dy0 * dy0).toFloat)
      _gx(i) = _rkX(i) + dx0 * kk; _gy(i) = _rkY(i) + dy0 * kk
      i += 1
    }
    // (a ring round it, not a fan under it: filled behind, an ink shades the rock's whole area again)
    ringBand(sb, _gx, _gy, _rkX, _rkY, n, ink(0), ink(1), ink(2), 0.96f * a)
    if (round)
      // A ball, shaded in one fan: lit up toward the light, its tone, a shaded rim
      sb.fillFanShaded(sx + KEY_LIGHT_X * rr * 0.36f, cy + KEY_LIGHT_Y * rr * 0.34f, _rkX, _rkY, n, 0.62f,
        lit(0), lit(1), lit(2), a, base(0), base(1), base(2), a, shd(0), shd(1), shd(2), a)
    else {
      // A rock in planes laid side by side, each a flat tone with a hard edge: its body nudged toward the light,
      // the shade a ring round it left on its far side, and its lit top plane over the body
      var v = 0
      while (v < n) { _fX(v) = sx + (_rkX(v) - sx) * 0.84f - 0.08f * rr; _fY(v) = cy + (_rkY(v) - cy) * 0.84f - 0.1f * rr; v += 1 }
      ringBand(sb, _rkX, _rkY, _fX, _fY, n, shd(0), shd(1), shd(2), a)
      sb.fillFan(sx - 0.08f * rr, cy - 0.1f * rr, _fX, _fY, n, base(0), base(1), base(2), a)
      rockFacet(sb, sx, cy, n, 0.5f, -0.22f * rr, -0.27f * rr, lit(0), lit(1), lit(2), a)
    }
    // What turns with it
    val cr = Math.cos(rot).toFloat; val sr = Math.sin(rot).toFloat
    @inline def ox(lx: Float, ly: Float): Float = sx + (lx * cr - ly * sr) * rr * sqx
    @inline def oy(lx: Float, ly: Float): Float = cy + (lx * sr + ly * cr) * rr * 0.92f * sqy
    style match {
      case ROCK_DUNG =>
        // Straw stuck in it, rolling round with it, and lumps of it catching the light
        var k = 0
        while (k < 4) {
          val an = k * 1.6f + 0.4f
          val x0 = Math.cos(an).toFloat * 0.42f; val y0 = Math.sin(an).toFloat * 0.42f
          val x1 = x0 * 1.9f + y0 * 0.5f; val y1 = y0 * 1.9f - x0 * 0.5f
          sb.strokeLine(ox(x0, y0), oy(x0, y0), ox(x1, y1), oy(x1, y1), 1.8f * ds, 0.98f, 0.86f, 0.46f, a)
          k += 1
        }
        k = 0
        while (k < 3) {
          val an = k * 2.3f + 1.2f
          val x0 = Math.cos(an).toFloat * 0.55f; val y0 = Math.sin(an).toFloat * 0.55f
          sb.fillOval(ox(x0, y0), oy(x0, y0), rr * 0.13f, rr * 0.1f, lit(0), lit(1), lit(2), 0.9f * a, 6)
          k += 1
        }
      case ROCK_ICE =>
        // A cap of snow on it, and the ice's glint
        // (sitting on its crown whichever way it has rolled: a cap of snow that turned with it was a spot)
        val capX = sx - 0.08f * rr; val capY = cy - 0.56f * rr * sqy
        val nS = lumpPts(capX, capY, rr * 0.66f * sqx, rr * 0.32f, 9, 0.3f, id + 3, 0.12f)
        sb.fillFanShaded(capX - rr * 0.16f, capY - rr * 0.1f, _gx, _gy, nS, 0.5f, 1f, 1f, 1f, a,
          0.95f, 0.98f, 1f, a, 0.74f, 0.84f, 0.96f, a)
        Shafts.glint(sb, sx + 0.32f * rr, cy - 0.12f * rr, rr * (0.34f + 0.16f * Math.sin(phase * 1.7).toFloat), 1f, 1f, 1f, 0.9f * a)
      case _ =>
        // Cracks across it, turned with it
        var c = 0
        while (c < 2) {
          val sgn = if (c == 0) 1f else -1f
          _pvX(0) = ox(0.78f * sgn, -0.1f * sgn); _pvY(0) = oy(0.78f * sgn, -0.1f * sgn)
          _pvX(1) = ox(0.36f * sgn, 0.12f * sgn); _pvY(1) = oy(0.36f * sgn, 0.12f * sgn)
          _pvX(2) = ox(0.1f * sgn, -0.04f * sgn); _pvY(2) = oy(0.1f * sgn, -0.04f * sgn)
          if (style == ROCK_RUNE && c == 0) {
            // The Golem's rune, glowing, where the other has its crack
            val pu = 0.7f + 0.3f * Math.sin(phase * 1.6).toFloat
            sb.strokePolylineTapered(_pvX, _pvY, 3, 3.4f * ds, 2.2f * ds, 0.1f, 0.4f, 0.5f, a, a)
            sb.strokePolylineTapered(_pvX, _pvY, 3, 1.8f * ds, 1.2f * ds, 0.4f * pu, 1f * pu, 1f, a, a)
          } else if (style == ROCK_MARBLE)
            sb.strokePolylineTapered(_pvX, _pvY, 3, 1.4f * ds, 0.4f, 0.5f, 0.5f, 0.56f, 0.8f * a, 0.3f * a)
          else sb.strokePolylineTapered(_pvX, _pvY, 3, 2.2f * ds, 0.6f, ink(0), ink(1), ink(2), 0.8f * a, 0.4f * a)
          c += 1
        }
        if (style == ROCK_GRANITE || style == ROCK_CLUB || style == ROCK_SAND || style == ROCK_ROOT) {
          // Flecks, or the sandstone's bands
          var f = 0
          while (f < 3) {
            val fx0 = -0.5f + f * 0.42f; val fy0 = 0.42f - f * 0.3f
            sb.fillOval(ox(fx0, fy0), oy(fx0, fy0), rr * 0.09f, rr * 0.07f, shd(0), shd(1), shd(2), a, 6)
            f += 1
          }
        } else if (style == ROCK_EARTH || style == ROCK_RUNE) {
          // A tuft of grass (the Earthshaker's) or a patch of moss (the Golem's) on its crown, whichever way it
          // has rolled (turning with it, it was a green spot coming and going)
          val mx = sx - 0.06f * rr; val my = cy - 0.66f * rr * sqy
          val nM = lumpPts(mx, my, rr * 0.4f * sqx, rr * 0.2f, 7, 0.5f, id + 5, 0.14f)
          sb.fillFanShaded(mx - rr * 0.08f, my - rr * 0.06f, _gx, _gy, nM, 0.5f, 0.6f, 0.86f, 0.34f, a, 0.36f, 0.66f, 0.22f, a,
            0.16f, 0.36f, 0.1f, a)
          if (style == ROCK_EARTH) {
            var bl = 0
            while (bl < 3) {
              val bx = mx + (bl - 1) * rr * 0.16f
              _pvX(0) = bx; _pvY(0) = my; _pvX(1) = bx + (bl - 1) * rr * 0.1f + Math.sin(phase + bl).toFloat * 1.2f
              _pvY(1) = my - rr * (0.3f + 0.08f * bl)
              sb.strokePolylineTapered(_pvX, _pvY, 2, 2.4f * ds, 0.4f, 0.3f, 0.66f, 0.2f, a, a)
              bl += 1
            }
          }
        }
    }
    // A hard shine up toward the light
    if (!ice) sb.fillOval(sx - 0.36f * rr, cy - 0.42f * rr, rr * 0.17f, rr * 0.1f, 1f, 1f, 0.96f, 0.7f * a, 7)
    drawChargeCrackle(sx, cy, rr, 0.4f, 0.32f, 0.2f, a, sb, phase, proj.chargeLevel)
    drawReturnGhosts(sx, cy, rr, 0.4f, 0.32f, 0.2f, a, sb, proj)
  }

  private val _fX = new Array[Float](16)
  private val _fY = new Array[Float](16)
  private val _ringX = new Array[Float](36)
  private val _ringY = new Array[Float](36)

  /** The band between the closed outline (ox, oy) and the one (ix, iy) inside it, point for point, as one ribbon. */
  private def ringBand(sb: ShapeBatch, ox: Array[Float], oy: Array[Float], ix: Array[Float], iy: Array[Float], n: Int,
                       r: Float, g: Float, b: Float, a: Float): Unit = {
    val m = n + 1
    val nn = 2 * m
    var i = 0
    while (i < m) {
      val k = if (i == n) 0 else i
      _ringX(i) = ox(k); _ringY(i) = oy(k); _ringX(nn - 1 - i) = ix(k); _ringY(nn - 1 - i) = iy(k)
      i += 1
    }
    sb.fillRibbon(_ringX, _ringY, nn, r, g, b, a)
  }

  /** A plane of the rock: its outline (in _rkX/_rkY) scaled `k` about (cx, cy) and moved by (ox, oy), fanned. */
  private def rockFacet(sb: ShapeBatch, cx: Float, cy: Float, n: Int, k: Float, ox: Float, oy: Float,
                        r: Float, g: Float, b: Float, a: Float): Unit = {
    var v = 0
    while (v < n) { _gx(v) = cx + (_rkX(v) - cx) * k + ox; _gy(v) = cy + (_rkY(v) - cy) * k + oy; v += 1 }
    sb.fillFan(cx + ox, cy + oy, _gx, _gy, n, r, g, b, a)
  }

  /** A boulder of `style` and radius `r`, for the registry. */
  private[projectiles] def boulder(r: Float, style: Int): Renderer =
    (proj, sx, sy, sb, tick) => drawBoulder(proj, sx, sy, sb, tick, r, style)

  // ═══════════════════════════════════════════════════════════════
  //  THE GEYSER
  // ═══════════════════════════════════════════════════════════════

  private final val GY_M = 7
  private val _glX = new Array[Float](GY_M + 1); private val _glY = new Array[Float](GY_M + 1)
  private val _grX = new Array[Float](GY_M + 1); private val _grY = new Array[Float](GY_M + 1)
  private val _gcX = new Array[Float](GY_M + 1)
  private val _bandX = new Array[Float](2 * (GY_M + 1)); private val _bandY = new Array[Float](2 * (GY_M + 1))

  /** Lay a band between two runs of the column's stations, `ax` and `bx` at heights `ys`, into _bandX/_bandY
    * (fillRibbon's layout); `off` pushes `ax` out and `bx` in by that much (an ink). */
  private def gyBand(ax: Array[Float], bx: Array[Float], ys: Array[Float], m: Int, off: Float): Int = {
    val n = 2 * m
    var i = 0
    while (i < m) {
      _bandX(i) = ax(i) - off; _bandY(i) = ys(i)
      _bandX(n - 1 - i) = bx(i) + off; _bandY(n - 1 - i) = ys(i)
      i += 1
    }
    n
  }

  /**
   * The Tidecaller's geyser, a fountain rolling on: a column of water bursting up out of a pool where it stands,
   * inked as one, lit down its left side and deep blue down its right, a hard white streak of light up it and
   * foam spiralling up it; a splash thrown up off its top in five tongues fanned out, white at heart, a drop
   * flung off each, spray arcing out and falling; a pool ringed with foam at its foot, ripples going out. It was sixteen stacked rings of ovals in four blues, a vase.
   */
  private[projectiles] def drawGeyser(proj: Projectile, sx: Float, sy: Float, sb: ShapeBatch, tick: Int): Unit = {
    val phase = (tick + proj.id * 23) * 0.4
    computeAllDynamics(proj, 0.3f, 0.6f, 1f, phase)
    val a = dynAlpha
    val ds = dynScale
    val H = 50f * ds
    val W = 32f * ds
    val id = proj.id
    val iw = 2.2f * ds

    // Its pool on the ground: deep water ringed with foam, a ripple going out
    sb.fillOval(sx, sy, W * 1.35f, W * 0.4f, 0.1f, 0.3f, 0.66f, 0.62f * a, 18)
    sb.fillOval(sx, sy - W * 0.03f, W * 1.0f, W * 0.28f, 0.24f, 0.56f, 0.94f, 0.7f * a, 16)
    val rp = loop(tick, 0.045, id * 0.3)
    sb.strokeOval(sx, sy, W * (1.25f + 0.6f * rp), W * (0.37f + 0.18f * rp), 2.6f * (1f - rp), 0.9f, 0.97f, 1f,
      0.75f * (1f - rp) * a, 20)
    sb.strokeOval(sx, sy, W * 1.3f, W * 0.39f, 2.4f, 0.96f, 0.99f, 1f, 0.8f * a, 20)

    // The column's stations, base to top: its two sides wavering, widening toward the crown
    val m = GY_M + 1
    var i = 0
    while (i < m) {
      val t = i.toFloat / GY_M
      val y = sy - W * 0.12f - t * H
      val hw = W * (0.34f + 0.26f * t * t) + Math.sin(phase * 2.5 + i * 1.3).toFloat * 3f * ds * (0.5f + t)
      val sway = Math.sin(phase * 1.3 + t * 2.4).toFloat * 2.6f * ds * t
      _glX(i) = sx + sway - hw; _grX(i) = sx + sway + hw; _gcX(i) = sx + sway - hw * 0.12f
      _glY(i) = y
      i += 1
    }
    val topX = (_glX(GY_M) + _grX(GY_M)) * 0.5f; val topY = _glY(GY_M)
    val cw = W * 0.9f
    val ccy = topY - W * 0.1f
    // Ink round the column, then its lit left and its deep right side by side
    var n = gyBand(_glX, _grX, _glY, m, iw)
    sb.fillRibbon(_bandX, _bandY, n, 0.04f, 0.14f, 0.36f, 0.96f * a)
    n = gyBand(_glX, _gcX, _glY, m, 0f)
    sb.fillRibbonGradient(_bandX, _bandY, n, 0.58f, 0.88f, 1f, a, 0.32f, 0.66f, 0.98f, a)
    n = gyBand(_gcX, _grX, _glY, m, 0f)
    sb.fillRibbonGradient(_bandX, _bandY, n, 0.32f, 0.66f, 0.98f, a, 0.14f, 0.38f, 0.82f, a)
    // A hard streak of light up its left
    i = 0
    while (i < m) { _pvX(i) = mix(_glX(i), _gcX(i), 0.4f); _pvY(i) = _glY(i); i += 1 }
    sb.strokePolylineTapered(_pvX, _pvY, m - 1, 3.4f * ds, 1.2f * ds, 0.96f, 1f, 1f, 0.9f * a, 0.4f * a)
    // Foam spiralling up it: streaks slanting across it, rising
    var rg = 0
    while (rg < 3) {
      val t = loop(tick, 0.04, rg / 3.0 + id * 0.13)
      val fi = t * (GY_M - 2)
      val i0 = fi.toInt; val f = fi - i0
      val lx = mix(_glX(i0), _glX(i0 + 1), f); val ly = mix(_glY(i0), _glY(i0 + 1), f)
      val rx2 = mix(_grX(i0 + 1), _grX(i0 + 2), f); val ry2 = mix(_glY(i0 + 1), _glY(i0 + 2), f)
      _pvX(0) = lx + (rx2 - lx) * 0.12f; _pvY(0) = ly
      _pvX(1) = lx + (rx2 - lx) * 0.55f; _pvY(1) = (ly + ry2) * 0.5f + W * 0.06f
      _pvX(2) = rx2 - (rx2 - lx) * 0.06f; _pvY(2) = ry2
      sb.strokePolylineTapered(_pvX, _pvY, 3, 3f * ds, 1f * ds, 0.94f, 0.99f, 1f, 0.85f * (1f - t * 0.4f) * a, 0.3f * a)
      rg += 1
    }
    // Foam where it meets its pool
    i = 0
    while (i < 2) {
      val sgn = if (i == 0) -1f else 1f
      val fx0 = sx + sgn * W * 0.42f; val fy0 = sy - W * 0.04f
      val fr = W * (0.26f + 0.04f * Math.sin(phase * 2 + i * 2).toFloat)
      val nf = lumpPts(fx0, fy0, fr, fr * 0.62f, 8, (phase * 0.6).toFloat + i, id + i, 0.14f)
      sb.fillFanShaded(fx0 - fr * 0.3f, fy0 - fr * 0.3f, _gx, _gy, nf, 0.55f, 1f, 1f, 1f, a, 0.9f, 0.96f, 1f, a,
        0.56f, 0.76f, 0.96f, a)
      i += 1
    }
    // Spray flung off the crown, arcing out and falling
    var d = 0
    while (d < 7) {
      val t = loop(tick, 0.05, d / 7.0 + id * 0.21)
      val sg = if ((d & 1) == 0) -1f else 1f
      val reach = W * (0.7f + 0.9f * hash01(id, d))
      val dx = topX + sg * reach * t
      val dy = ccy - (0.9f - t) * t * W * (1.6f + hash01(id + 9, d)) + t * t * H * 0.55f
      val dr = (2.4f + 2f * hash01(id + 3, d)) * ds * (1f - 0.4f * t)
      sb.fillOval(dx, dy, dr + 1.3f, dr * 1.15f + 1.3f, 0.04f, 0.14f, 0.36f, 0.9f * (1f - t * t) * a, 7)
      sb.fillOval(dx, dy, dr, dr * 1.15f, 0.66f, 0.92f, 1f, (1f - t * t) * a, 7)
      d += 1
    }
    // The crown: a splash of water thrown up off its top in five tongues fanned out, inked as one, white at
    // heart, a drop flung off the tip of each, and foam heaped where they leave the column
    var k = 0
    while (k < 10) {
      val tk = k % 5
      val th = (tk - 2) * 0.44f + Math.sin(phase * 1.9 + tk * 2.3).toFloat * 0.07f
      val dxu = Math.sin(th).toFloat; val dyu = -Math.cos(th).toFloat
      val bx = topX + dxu * cw * 0.32f; val by = ccy + 2f * ds
      val len = W * (0.62f + 0.28f * (1f - Math.abs(tk - 2) * 0.45f) + 0.08f * Math.sin(phase * 2.6 + tk * 1.3).toFloat)
      val r0 = W * 0.2f
      if (k < 5) {
        val n = teardropPts(bx, by, r0 + iw, dxu, dyu, len + iw * 1.6f, len, 0f, 0f, 0.0, false)
        sb.fillRibbon(_gx, _gy, n, 0.04f, 0.14f, 0.36f, 0.96f * a)
      } else {
        var n = teardropPts(bx, by, r0, dxu, dyu, len, len, 0f, 0f, 0.0, false)
        sb.fillRibbon(_gx, _gy, n, 0.6f, 0.86f, 1f, a)
        n = teardropPts(bx - dyu * r0 * 0.2f, by + dxu * r0 * 0.2f, r0 * 0.6f, dxu, dyu, len * 0.72f, len, 0f, 0f, 0.0, false)
        sb.fillRibbon(_gx, _gy, n, 0.97f, 1f, 1f, a)
        // its drop, flung off its tip
        val dt = loop(tick, 0.07, tk * 0.31 + id * 0.17)
        val dd = len + W * (0.12f + 0.3f * dt)
        val qx = bx + dxu * dd; val qy = by + dyu * dd + dt * dt * W * 0.4f
        val qr = W * 0.1f * (1f - 0.4f * dt)
        sb.fillOval(qx, qy, qr + iw * 0.6f, qr * 1.15f + iw * 0.6f, 0.04f, 0.14f, 0.36f, 0.9f * (1f - dt) * a, 7)
        sb.fillOval(qx, qy, qr, qr * 1.15f, 0.8f, 0.96f, 1f, (1f - dt) * a, 7)
      }
      k += 1
    }
    val nF = lumpPts(topX, ccy + 2f * ds, cw * 0.62f, cw * 0.3f, 10, (phase * 0.5).toFloat, id + 7, 0.12f, 0.5f, phase * 2)
    sb.fillFanShaded(topX - cw * 0.2f, ccy - cw * 0.1f, _gx, _gy, nF, 0.5f, 1f, 1f, 1f, a, 0.9f, 0.97f, 1f, a,
      0.6f, 0.82f, 1f, a)
    drawChargeCrackle(sx, sy - H * 0.5f, 22f * ds, 0.3f, 0.6f, 1f, a, sb, phase, proj.chargeLevel)
  }
}
