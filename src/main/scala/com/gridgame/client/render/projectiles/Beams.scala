package com.gridgame.client.render.projectiles

import com.gridgame.common.model.Projectile
import com.gridgame.client.gl.ShapeBatch
import GLProjectileRenderers.Renderer
import ProjectileKit._
import Silhouettes._
import Glyphs._

/** What is fired straight and fast, drawn head-on-the-hitbox with its streak behind, each its thrower's: blaster
  * bolts (laserBolt: the Android's, the Photon's, the Sentinel's, the Cyclops's searing eye beam), the
  * Railgunner's slug and his sniper's needle, the Cryomancer's frost comet and the Spaceman's freeze ray,
  * Medusa's gaze (gorgonEye) and the retired blood siphon (siphonVortex).
  *
  * A beam is inked round its whole silhouette (a teardrop's fattened copy filled behind it), its body in its
  * colour, a white-hot core down it, a flare where it strikes; its glow is the bloom's, not a soft stroke the
  * length of it, which was a glowing brick and most of what it shaded. */
private[render] object Beams {
  // ── Blaster bolts (lasers, eye beam) ──
  final val BOLT_LASER = 0    // a plain bolt and a ring of force running back down it (the Android's, the drones')
  final val BOLT_PRISM = 1    // the Photon's: white-gold, its light splitting into a rainbow behind it
  final val BOLT_EYE = 2      // the Cyclops's searing beam: fat, rings of heat, flames licking off it
  final val BOLT_ION = 3      // the Android's ion shot: lightning crackling round its head
  final val BOLT_HEX = 4      // the Sentinel's: a hexagon of his shield's light turning round its head
  final val BOLT_SPECTRUM = 5 // the Photon's Prism: each bolt of the three a colour of the rainbow

  // the rainbow, for the Photon's: red, orange, yellow, green, blue, violet
  private val RAINBOW_R = Array(1f, 1f, 1f, 0.36f, 0.3f, 0.7f)
  private val RAINBOW_G = Array(0.24f, 0.56f, 0.9f, 0.92f, 0.62f, 0.36f)
  private val RAINBOW_B = Array(0.26f, 0.16f, 0.26f, 0.36f, 1f, 1f)
  // the four the Photon's light splits into behind it: red, yellow, green, blue
  private val PRISM_C = Array(0, 2, 3, 4)

  /**
   * Blaster bolt: a bolt of light, round at its head (the hitbox) and drawn to a point behind, inked round
   * as one, its colour, a white-hot core down most of it, a four-pointed flare on its head and streaks of
   * its speed either side; and its thrower's mark (`kind`). It was a thin capsule in a glowing brick.
   */
  private[projectiles] def laserBolt(kind: Int, r0: Float, g0: Float, b0: Float, len: Float = 40f,
                                     width: Float = 9f): Renderer =
    (proj, sx, sy, sb, tick) => {
      val phase = (tick + proj.id * 29) * 0.35
      computeAllDynamics(proj, r0, g0, b0, phase)
      val p = dynAlpha
      val ds = Math.min(dynScale, 1.35f)
      val w = width * ds * 1.4f; val L = len * ds * 1.2f
      screenDir(proj)
      val ndx = _sdx; val ndy = _sdy
      val px = -ndy; val py = ndx
      // its colour: the registered one, or one of the rainbow's by which of the three it is
      val hue = Math.floorMod(proj.id, 6)
      val r = if (kind == BOLT_SPECTRUM) RAINBOW_R(hue) else r0
      val g = if (kind == BOLT_SPECTRUM) RAINBOW_G(hue) else g0
      val b = if (kind == BOLT_SPECTRUM) RAINBOW_B(hue) else b0
      val ir = r * 0.16f + 0.03f; val ig = g * 0.16f + 0.02f; val ib = b * 0.2f + 0.08f
      val hr = mix(r, 1f, 0.72f); val hg = mix(g, 1f, 0.72f); val hb = mix(b, 1f, 0.72f)
      val hw = w * 0.5f

      // Streaks of its speed either side of its tail
      var sd = -1f
      while (sd <= 1f) {
        val ox = px * sd * hw * 1.7f; val oy = py * sd * hw * 1.7f
        _pvX(0) = sx - ndx * L * 0.25f + ox; _pvY(0) = sy - ndy * L * 0.25f + oy
        _pvX(1) = sx - ndx * L * 1.05f + ox; _pvY(1) = sy - ndy * L * 1.05f + oy
        sb.strokePolylineTapered(_pvX, _pvY, 2, 1.8f * ds, 0.3f, hr, hg, hb, 0.75f * p, 0f)
        sd += 2f
      }
      if (kind == BOLT_PRISM) {
        // its light splitting behind it into the rainbow, fanned out off its tail
        var c = 0
        while (c < 4) {
          val spread = (c - 1.5f) * 0.11f
          val ux = -ndx + px * spread; val uy = -ndy + py * spread
          val rc = PRISM_C(c)
          _pvX(0) = sx - ndx * L * 0.55f; _pvY(0) = sy - ndy * L * 0.55f
          _pvX(1) = _pvX(0) + ux * L * 1.1f; _pvY(1) = _pvY(0) + uy * L * 1.1f
          sb.strokePolylineTapered(_pvX, _pvY, 2, w * 0.62f, 0.4f, RAINBOW_R(rc), RAINBOW_G(rc), RAINBOW_B(rc), 0.9f * p, 0f)
          c += 1
        }
      } else if (kind == BOLT_EYE) {
        // flames licking back off it
        var f = 0
        while (f < 3) {
          val t = loop(tick, 0.07, f / 3.0 + proj.id * 0.13)
          val side = if (f == 1) -1f else 1f
          val fx0 = sx - ndx * L * (0.2f + 0.7f * t) + px * side * hw * (0.6f + t * 0.8f)
          val fy0 = sy - ndy * L * (0.2f + 0.7f * t) + py * side * hw * (0.6f + t * 0.8f) - t * 5f
          val fr = hw * 0.7f * (1f - t * 0.6f)
          val tdx = -ndx * 0.7f; val tdy = -ndy * 0.7f - 0.7f
          val tl = Math.max(1e-3f, Math.sqrt(tdx * tdx + tdy * tdy).toFloat)
          Spirits.fire(sb, fx0, fy0, fr, tdx / tl, tdy / tl, fr * 2.6f, 0f, 0f, phase, false, 1.6f,
            ir, ig, ib, 1f, 0.42f, 0.08f, 1f, 0.8f, 0.24f, 1f, 1f, 0.8f, (1f - t) * p)
          f += 1
        }
      }

      // The bolt: inked round as one, its colour deepening to its tail, its white-hot core
      var n = capsulePts(sx, sy, hw + 1.4f, ndx, ndy, L + 2f)
      sb.fillRibbon(_gx, _gy, n, ir, ig, ib, 0.95f * p)
      n = capsulePts(sx, sy, hw, ndx, ndy, L)
      sb.fillRibbonGradient(_gx, _gy, n, r, g, b, p, r * 0.7f, g * 0.7f, b * 0.7f, p)
      n = capsulePts(sx + ndx * hw * 0.08f, sy + ndy * hw * 0.08f, hw * 0.5f, ndx, ndy, L * 0.8f)
      sb.fillRibbon(_gx, _gy, n, hr, hg, hb, p)
      n = capsulePts(sx + ndx * hw * 0.12f, sy + ndy * hw * 0.12f, hw * 0.24f, ndx, ndy, L * 0.55f)
      sb.fillRibbon(_gx, _gy, n, 1f, 1f, 1f, p)

      kind match {
        case BOLT_EYE =>
          // rings of heat running back down it, widening
          var k = 0
          while (k < 2) {
            val t = ((phase * 0.22 + k * 0.5) % 1.0).toFloat
            val cx = sx - ndx * t * L * 0.6f; val cy = sy - ndy * t * L * 0.6f
            val nn = rotEllipsePts(cx, cy, px, py, w * (0.75f + t * 0.9f), w * (0.28f + t * 0.3f), 12)
            sb.strokePolygon(_gx, _gy, nn, 2.2f * (1f - t * 0.5f), hr, hg, hb, 0.85f * (1f - t) * p)
            k += 1
          }
        case BOLT_LASER | BOLT_SPECTRUM =>
          val t = ((phase * 0.3) % 1.0).toFloat
          val cx = sx - ndx * t * L * 0.8f; val cy = sy - ndy * t * L * 0.8f
          val nn = rotEllipsePts(cx, cy, px, py, w * (0.7f - t * 0.25f), w * 0.26f, 10)
          sb.strokePolygon(_gx, _gy, nn, 1.8f, hr, hg, hb, 0.8f * (1f - t) * p)
        case BOLT_ION =>
          // lightning crackling round its head, struck anew five times a second
          val strike = tick / 4
          var z = 0
          while (z < 2) {
            val an = hash01(proj.id + strike * 5, z) * 6.283f
            val c = Math.cos(an).toFloat; val s = Math.sin(an).toFloat
            val r1 = w * 0.75f; val r2 = w * 1.7f
            _pvX(0) = sx + c * r1; _pvY(0) = sy + s * r1
            _pvX(1) = sx + c * (r1 + r2) * 0.5f - s * w * 0.35f; _pvY(1) = sy + s * (r1 + r2) * 0.5f + c * w * 0.35f
            _pvX(2) = sx + c * r2; _pvY(2) = sy + s * r2
            sb.strokePolylineTapered(_pvX, _pvY, 3, 3f, 1.4f, ir, ig, ib, 0.85f * p, 0.6f * p)
            sb.strokePolylineTapered(_pvX, _pvY, 3, 1.6f, 0.6f, hr, hg, hb, p, 0.85f * p)
            z += 1
          }
        case BOLT_HEX =>
          // a hexagon of the Sentinel's shield light turning round its head
          val rot = (phase * 0.5).toFloat
          val cr = Math.cos(rot).toFloat; val sr = Math.sin(rot).toFloat
          var i = 0
          while (i < 6) {
            val uc = unitC(6, i) * cr - unitS(6, i) * sr; val us = unitS(6, i) * cr + unitC(6, i) * sr
            _gx(i) = sx + uc * w * 1.05f; _gy(i) = sy + us * w * 0.9f
            i += 1
          }
          sb.strokePolygon(_gx, _gy, 6, 3.6f, ir, ig, ib, 0.85f * p)
          sb.strokePolygon(_gx, _gy, 6, 1.7f, hr, hg, hb, 0.95f * p)
        case _ =>
      }
      // The flare where it strikes
      val fl = w * (0.82f + 0.16f * Math.sin(phase * 2.3).toFloat)
      Shafts.glint(sb, sx + ndx * hw * 0.3f, sy + ndy * hw * 0.3f, fl, 1f, 1f, 1f, 0.95f * p)
      if (kind == BOLT_PRISM || kind == BOLT_SPECTRUM)
        Shafts.glint(sb, sx + ndx * hw * 0.3f, sy + ndy * hw * 0.3f, fl * 0.62f, RAINBOW_R(hue), RAINBOW_G(hue), RAINBOW_B(hue), 0.9f * p)
      drawChargeCrackle(sx, sy, w * 1.4f, r, g, b, p, sb, phase, proj.chargeLevel)
    }

  // A bolt's outline: its round head (along -cos, across sin of the cap's angle, of its radius), then its body
  // at fractions of its length, nearly as wide for most of it and drawn to a point at its end
  private val CAP_FC = Array(Math.cos(0.4), Math.cos(1.0), 0.0).map(_.toFloat)
  private val CAP_FS = Array(Math.sin(0.4), Math.sin(1.0), 1.0).map(_.toFloat)
  private val CAP_TS = Array(0.3f, 0.58f, 0.78f, 0.92f, 1f)
  private val CAP_TW = Array(0.98f, 0.9f, 0.68f, 0.38f, 0.06f)

  /** A bolt as one shape: its round head `r` across on (x, y), its body `len` back along -(ndx, ndy), as a
   *  `fillRibbon` band into _gx/_gy (16 points). A teardrop narrowed too soon: a dart, not a bolt. */
  private def capsulePts(x: Float, y: Float, r: Float, ndx: Float, ndy: Float, len: Float): Int = {
    val nf = CAP_FC.length; val m = nf + CAP_TS.length; val n = 2 * m
    val qx = ndy; val qy = -ndx
    var i = 0
    while (i < m) {
      var along = 0f; var h = 0f
      if (i < nf) { along = -r * CAP_FC(i); h = Math.max(0.05f, r * CAP_FS(i)) }
      else { along = len * CAP_TS(i - nf); h = Math.max(0.05f, r * CAP_TW(i - nf)) }
      val cx = x - ndx * along; val cy = y - ndy * along
      _gx(i) = cx + qx * h; _gy(i) = cy + qy * h
      _gx(n - 1 - i) = cx - qx * h; _gy(n - 1 - i) = cy - qy * h
      i += 1
    }
    n
  }

  // ── Railgun slug ──
  private val SLUG_PARTS = Array(
    part(Array(-0.95f,-0.20f, 0.40f,-0.22f, 1.12f,0f, 0.40f,0.22f, -0.95f,0.20f), DKSTEEL_R, DKSTEEL_G, DKSTEEL_B, 0.30f),
    part(Array(-0.36f,-0.25f, -0.14f,-0.25f, -0.14f,0.25f, -0.36f,0.25f), 0.80f, 0.54f, 0.30f, 0.10f),
    part(Array(-0.70f,-0.10f, 0.40f,-0.12f, 0.92f,0f, 0.40f,0f, -0.70f,-0.01f), STEEL_R, STEEL_G, STEEL_B, 0.20f)
  )

  /**
   * The Railgunner's shots. His railgun (`sniper` false): a dense slug, inked as one, its point white-hot,
   * driven down a rail of light that runs straight back off it, coils of force widening as they fall behind,
   * sparks jumping between them. His sniper's beam (`sniper`): a needle of a slug on a long hairline of light,
   * a scope's glint flashing on its point. They were a small dart shedding faint rings.
   */
  private[projectiles] def railSlug(r: Float, g: Float, b: Float, size: Float = 12f, sniper: Boolean = false): Renderer =
    (proj, sx, sy, sb, tick) => {
      val phase = (tick + proj.id * 31) * 0.4
      computeAllDynamics(proj, r, g, b, phase)
      val p = dynAlpha
      val ds = Math.min(dynScale, 1.3f)
      val s = size * ds * (if (sniper) 1f else 1.2f)
      screenDir(proj)
      val ndx = _sdx; val ndy = _sdy
      val px = -ndy; val py = ndx
      val ir = r * 0.15f + 0.02f; val ig = g * 0.15f + 0.03f; val ib = b * 0.2f + 0.1f
      val hr = mix(r, 1f, 0.6f); val hg = mix(g, 1f, 0.6f); val hb = mix(b, 1f, 0.6f)

      // The rail of light it rides, straight back off it: its colour, then its white core
      val railL = s * (if (sniper) 10f else 7.5f)
      val railW = s * (if (sniper) 0.42f else 0.8f)
      _pvX(0) = sx - ndx * s * 0.5f; _pvY(0) = sy - ndy * s * 0.5f
      _pvX(1) = sx - ndx * railL; _pvY(1) = sy - ndy * railL
      sb.strokePolylineTapered(_pvX, _pvY, 2, railW, 0.3f, r, g, b, 0.9f * p, 0f)
      sb.strokePolylineTapered(_pvX, _pvY, 2, railW * 0.4f, 0.2f, 1f, 1f, 1f, p, 0f)
      // Coils of force widening as they fall behind
      val coils = if (sniper) 2 else 3
      var k = 0
      while (k < coils) {
        val t = ((tick * 0.11 + k / coils.toDouble + proj.id * 0.1) % 1.0).toFloat
        val cx = sx - ndx * s * (0.9f + t * 4.4f); val cy = sy - ndy * s * (0.9f + t * 4.4f)
        val n = rotEllipsePts(cx, cy, px, py, s * (0.55f + t * 0.6f), s * (0.2f + t * 0.16f), 10)
        sb.strokePolygon(_gx, _gy, n, 2.6f * (1f - t * 0.5f) + 1.6f, ir, ig, ib, 0.55f * (1f - t) * p)
        sb.strokePolygon(_gx, _gy, n, 2.6f * (1f - t * 0.5f), hr, hg, hb, 0.9f * (1f - t) * p)
        k += 1
      }
      if (!sniper) {
        // sparks jumping off the rail, struck anew five times a second
        val strike = tick / 4
        var z = 0
        while (z < 2) {
          val along = s * (1.4f + 2.6f * hash01(proj.id + strike * 3, z))
          val side = if (z == 0) 1f else -1f
          val bx = sx - ndx * along; val by = sy - ndy * along
          _pvX(0) = bx; _pvY(0) = by
          _pvX(1) = bx + px * side * s * 0.6f - ndx * s * 0.3f; _pvY(1) = by + py * side * s * 0.6f - ndy * s * 0.3f
          _pvX(2) = bx + px * side * s * 0.9f + ndx * s * 0.2f; _pvY(2) = by + py * side * s * 0.9f + ndy * s * 0.2f
          sb.strokePolylineTapered(_pvX, _pvY, 3, 1.8f, 0.6f, hr, hg, hb, p, 0.6f * p)
          z += 1
        }
      }
      drawPartsDirUnion(sb, SLUG_PARTS, sx, sy, ndx, ndy, s * (if (sniper) 0.85f else 1f), r, g, b, p,
        clampF(s * 0.16f, 1.6f, 3f))
      dirPoint(1.12f, 0f, sx, sy, ndx, ndy, s * (if (sniper) 0.85f else 1f))
      val fl = s * (if (sniper) 1.3f + 0.5f * Math.abs(Math.sin(phase * 1.3)).toFloat else 1f)
      Shafts.glint(sb, _ptX, _ptY, fl, 1f, 1f, 1f, 0.95f * p)
      drawChargeCrackle(sx, sy, s * 1.2f, r, g, b, p, sb, phase, proj.chargeLevel)
    }

  // ── Ice ──
  // ink, ice lit, ice in shade, frost
  private final val IC_IR = 0.05f; private final val IC_IG = 0.14f; private final val IC_IB = 0.36f
  private final val IC_R = 0.8f; private final val IC_G = 0.94f; private final val IC_B = 1f
  private final val IC_DR = 0.44f; private final val IC_DG = 0.7f; private final val IC_DB = 0.96f

  /**
   * The Cryomancer's ice beam as a travelling frost comet: a big six-armed snowflake turning slowly in the
   * ground plane, each arm inked with two branches off it and a white core, a faceted hexagon at its heart
   * with a flare on it, on a beam of frost that runs back off it and narrows to nothing, crystals of ice
   * left glittering behind. The ability flies slowly (0.3) and freezes on hit, so its head has to read as
   * ice for the whole time it is on screen. It was a thin snowflake in a mist of seven soft puffs.
   */
  private[projectiles] def drawFrostComet(proj: Projectile, sx: Float, sy: Float, sb: ShapeBatch, tick: Int): Unit = {
    val phase = (tick + proj.id * 31) * 0.3
    computeAllDynamics(proj, 0.55f, 0.85f, 1f, phase)
    val p = dynAlpha
    val ds = Math.min(dynScale, 1.4f)
    val R = 18f * ds
    screenDir(proj)
    val ndx = _sdx; val ndy = _sdy
    val px = -ndy; val py = ndx
    frostBeam(sb, sx, sy, ndx, ndy, R * 0.62f, R * 4.2f, p)
    iceBits(sb, proj, sx, sy, ndx, ndy, px, py, R, tick, p)
    snowflake(sb, sx, sy, R, phase * 0.22, p)
    drawChargeCrackle(sx, sy, R, 0.55f, 0.85f, 1f, p, sb, phase, proj.chargeLevel)
  }

  /**
   * The Spaceman's ice beam, from his ray gun: a freeze ray, a bolt of cyan inked round with a white core, rings
   * of frost rippling back down it as his zap's do, a small snowflake turning on its head. It was the Cryomancer's
   * frost comet.
   */
  private[projectiles] def drawFreezeRay(proj: Projectile, sx: Float, sy: Float, sb: ShapeBatch, tick: Int): Unit = {
    val phase = (tick + proj.id * 31) * 0.3
    computeAllDynamics(proj, 0.4f, 0.9f, 1f, phase)
    val p = dynAlpha
    val ds = Math.min(dynScale, 1.4f)
    val R = 9f * ds
    val L = R * 5f
    screenDir(proj)
    val ndx = _sdx; val ndy = _sdy
    val px = -ndy; val py = ndx
    // the ray
    var n = capsulePts(sx, sy, R * 0.6f + 1.4f, ndx, ndy, L + 2f)
    sb.fillRibbon(_gx, _gy, n, IC_IR, IC_IG, IC_IB, 0.95f * p)
    n = capsulePts(sx, sy, R * 0.6f, ndx, ndy, L)
    sb.fillRibbonGradient(_gx, _gy, n, 0.36f, 0.86f, 1f, p, 0.24f, 0.6f, 0.94f, p)
    n = capsulePts(sx, sy, R * 0.28f, ndx, ndy, L * 0.8f)
    sb.fillRibbon(_gx, _gy, n, 0.92f, 1f, 1f, p)
    // rings of frost rippling back down it
    var k = 0
    while (k < 3) {
      val t = ((phase * 0.28 + k / 3.0) % 1.0).toFloat
      val cx = sx - ndx * t * L * 0.85f; val cy = sy - ndy * t * L * 0.85f
      val nn = rotEllipsePts(cx, cy, px, py, R * (0.9f + t * 0.7f), R * (0.34f + t * 0.24f), 10)
      sb.strokePolygon(_gx, _gy, nn, 3.6f, IC_IR, IC_IG, IC_IB, 0.6f * (1f - t) * p)
      sb.strokePolygon(_gx, _gy, nn, 1.9f, IC_R, IC_G, IC_B, 0.95f * (1f - t) * p)
      k += 1
    }
    snowflake(sb, sx, sy, R * 1.05f, phase * 0.5, p)
    drawChargeCrackle(sx, sy, R, 0.4f, 0.9f, 1f, p, sb, phase, proj.chargeLevel)
  }

  /** A beam of frost back off (sx, sy) along -(ndx, ndy): `r` across at its head, `len` long, pale and drawn to
   *  nothing, its white core down it. */
  private def frostBeam(sb: ShapeBatch, sx: Float, sy: Float, ndx: Float, ndy: Float, r: Float, len: Float, p: Float): Unit = {
    var n = teardropPts(sx, sy, r, -ndx, -ndy, len, len, 0f, 0f, 0.0, fine = false)
    sb.fillRibbon(_gx, _gy, n, IC_DR, IC_DG, IC_DB, 0.55f * p)
    n = teardropPts(sx, sy, r * 0.42f, -ndx, -ndy, len * 0.8f, len, 0f, 0f, 0.0, fine = false)
    sb.fillRibbon(_gx, _gy, n, 0.92f, 0.98f, 1f, 0.85f * p)
  }

  /** Crystals of ice left glittering behind (sx, sy), inked, falling a little as they fade. */
  private def iceBits(sb: ShapeBatch, proj: Projectile, sx: Float, sy: Float, ndx: Float, ndy: Float, px: Float, py: Float,
                      R: Float, tick: Int, p: Float): Unit = {
    var i = 0
    while (i < 4) {
      val t = loop(tick, 0.04, i * 0.25 + proj.id * 0.17)
      val sway = (hash01(proj.id, i) - 0.5f) * R * 1.4f
      val ox = sx - ndx * t * R * 4f + px * sway; val oy = sy - ndy * t * R * 4f + py * sway + t * 7f
      val sz = (3.6f - t * 1.6f) * R / 15f
      _polyXs4(0) = ox; _polyYs4(0) = oy - sz * 1.4f
      _polyXs4(1) = ox + sz; _polyYs4(1) = oy
      _polyXs4(2) = ox; _polyYs4(2) = oy + sz
      _polyXs4(3) = ox - sz; _polyYs4(3) = oy
      Shafts.fillFat(sb, _polyXs4, _polyYs4, 4, 1.2f, IC_IR, IC_IG, IC_IB, 0.85f * (1f - t) * p)
      sb.fillPolygon(_polyXs4, _polyYs4, 4, IC_R, IC_G, IC_B, (1f - t) * p)
      i += 1
    }
  }

  /**
   * A snowflake `R` across turning by `rot`, tilted into the ground plane: six arms each with two branches,
   * inked, ice blue with a white core, a faceted hexagon at its heart, a flare on it. All the ink first.
   */
  private def snowflake(sb: ShapeBatch, sx: Float, sy: Float, R: Float, rot: Double, p: Float): Unit = {
    val sq = 0.8f
    val cr = Math.cos(rot).toFloat; val sr = Math.sin(rot).toFloat
    var pass = 0
    while (pass < 3) {
      var k = 0
      while (k < 6) {
        val ca = unitC(6, k) * cr - unitS(6, k) * sr; val sa = unitS(6, k) * cr + unitC(6, k) * sr
        val armL = R * (if ((k & 1) == 0) 1.06f else 0.84f)
        val ex = sx + ca * armL; val ey = sy + sa * armL * sq
        val bx = sx + ca * armL * 0.58f; val by = sy + sa * armL * 0.58f * sq
        // its branches, swept out toward the arm's tip: turned 55 degrees either way
        val c1 = ca * 0.57f - sa * 0.82f; val s1 = sa * 0.57f + ca * 0.82f
        val c2 = ca * 0.57f + sa * 0.82f; val s2 = sa * 0.57f - ca * 0.82f
        val bl = R * 0.32f
        pass match {
          case 0 =>
            sb.strokeLine(sx, sy, ex, ey, R * 0.2f + 2.6f, IC_IR, IC_IG, IC_IB, 0.95f * p)
            sb.strokeLine(bx, by, bx + c1 * bl, by + s1 * bl * sq, R * 0.12f + 2.4f, IC_IR, IC_IG, IC_IB, 0.95f * p)
            sb.strokeLine(bx, by, bx + c2 * bl, by + s2 * bl * sq, R * 0.12f + 2.4f, IC_IR, IC_IG, IC_IB, 0.95f * p)
          case 1 =>
            sb.strokeLine(sx, sy, ex, ey, R * 0.2f, if (sa < 0f) IC_R else IC_DR, if (sa < 0f) IC_G else IC_DG, IC_B, p)
            sb.strokeLine(bx, by, bx + c1 * bl, by + s1 * bl * sq, R * 0.12f, IC_R, IC_G, IC_B, p)
            sb.strokeLine(bx, by, bx + c2 * bl, by + s2 * bl * sq, R * 0.12f, IC_R, IC_G, IC_B, p)
          case _ =>
            sb.strokeLine(sx + ca * R * 0.36f, sy + sa * R * 0.36f * sq, sx + ca * armL * 0.82f, sy + sa * armL * 0.82f * sq, R * 0.07f, 1f, 1f, 1f, 0.95f * p)
        }
        k += 1
      }
      if (pass == 1) {
        // the faceted hexagon at its heart
        k = 0
        while (k < 6) {
          val ca = unitC(6, k) * cr - unitS(6, k) * sr; val sa = unitS(6, k) * cr + unitC(6, k) * sr
          _gx(k) = sx + ca * R * 0.34f; _gy(k) = sy + sa * R * 0.34f * sq
          k += 1
        }
        Shafts.fillFat(sb, _gx, _gy, 6, 1.4f, IC_IR, IC_IG, IC_IB, 0.95f * p)
        sb.fillFanShaded(sx + KEY_LIGHT_X * R * 0.1f, sy + KEY_LIGHT_Y * R * 0.08f, _gx, _gy, 6, 0.5f,
          1f, 1f, 1f, p, IC_R, IC_G, IC_B, p, IC_DR, IC_DG, IC_DB, p)
      }
      pass += 1
    }
    Shafts.glint(sb, sx, sy, R * 0.85f, 1f, 1f, 1f, 0.9f * p)
  }

  // ── Medusa's gaze ──
  // her skin: ink, lit, shade; stone: lit, shade, crack
  private final val MD_IR = 0.04f; private final val MD_IG = 0.14f; private final val MD_IB = 0.06f
  private final val MD_LR = 0.62f; private final val MD_LG = 0.86f; private final val MD_LB = 0.5f
  private final val MD_DR = 0.3f; private final val MD_DG = 0.56f; private final val MD_DB = 0.3f
  private final val ST_LR = 0.74f; private final val ST_LG = 0.72f; private final val ST_LB = 0.68f
  private final val ST_DR = 0.46f; private final val ST_DG = 0.44f; private final val ST_DB = 0.42f

  /**
   * Medusa's gaze as one of her eyes: an almond inked boldly, its lids her green skin (lit along the top),
   * a golden iris with a black slit pupil and a catchlight, blinking now and then under a scowling brow, and
   * three of her snakes writhing up off it, tongues flicking — and stone breaking away round it. Petrify's
   * (`petrify`) is the same eye turning to stone: grey lids cracked across, its snakes stone, its iris
   * burning lime, chips of stone falling off. The old stone beam was a grey rod of pebbles; then a small
   * almond in a ring of grey chips.
   */
  private[projectiles] def gorgonEye(petrify: Boolean): Renderer =
    (proj, sx, sy, sb, tick) => {
      val phase = (tick + proj.id * 27) * 0.3
      val ir = if (petrify) 0.8f else 1f
      val ig = if (petrify) 1f else 0.82f
      val ib = if (petrify) 0.4f else 0.2f
      computeAllDynamics(proj, ir, ig, ib, phase)
      val p = dynAlpha
      val ds = Math.min(dynScale, 1.35f)
      val W = 19f * ds; val H = 11f * ds
      screenDir(proj)
      val ndx = _sdx; val ndy = _sdy
      val lr = if (petrify) ST_LR else MD_LR; val lg = if (petrify) ST_LG else MD_LG; val lb = if (petrify) ST_LB else MD_LB
      val dr = if (petrify) ST_DR else MD_DR; val dg = if (petrify) ST_DG else MD_DG; val db = if (petrify) ST_DB else MD_DB

      // Stone chips breaking away round it and falling behind
      var c = 0
      while (c < 5) {
        val t = loop(tick, 0.045, c / 5.0 + proj.id * 0.19)
        val a = c * 1.26 + proj.id
        val ox = sx + Math.cos(a).toFloat * W * (0.9f + t * 0.5f) - ndx * t * W * 1.6f
        val oy = sy + Math.sin(a).toFloat * H * (0.9f + t * 0.5f) - ndy * t * W * 1.6f + t * t * 12f
        val cs = (2.8f + (c % 3)) * ds * (1f - t * 0.4f)
        _polyXs4(0) = ox - cs; _polyYs4(0) = oy
        _polyXs4(1) = ox - cs * 0.2f; _polyYs4(1) = oy - cs * 0.8f
        _polyXs4(2) = ox + cs; _polyYs4(2) = oy - cs * 0.1f
        _polyXs4(3) = ox + cs * 0.3f; _polyYs4(3) = oy + cs * 0.7f
        Shafts.fillFat(sb, _polyXs4, _polyYs4, 4, 1.2f, 0.12f, 0.11f, 0.1f, 0.9f * (1f - t) * p)
        sb.fillPolygon(_polyXs4, _polyYs4, 4, ST_LR, ST_LG, ST_LB, (1f - t) * p)
        c += 1
      }
      // Three of her snakes rearing up off it, behind it, swaying in an S, heads turned out, jaws open on a
      // flicking tongue
      val sgr = if (petrify) ST_DR else 0.28f; val sgg = if (petrify) ST_DG else 0.62f; val sgb = if (petrify) ST_DB else 0.26f
      var k = 0
      while (k < 3) {
        val sd = k - 1f
        val bx = sx + sd * W * 0.5f; val by = sy - H * 0.45f
        val ox = sd * 0.7f; val oy = -1f
        val ol = Math.sqrt(ox * ox + oy * oy).toFloat
        val ux = ox / ol; val uy = oy / ol
        val L = (if (k == 1) 16f else 18f) * ds
        var i = 0
        while (i < 6) {
          val u = i / 5f
          val wv = Math.sin(phase * 1.5 + k * 2.1 - u * 4.4).toFloat * 4.6f * ds * Math.min(1f, u * 2f)
          _pvX(i) = bx + ux * L * u - uy * wv; _pvY(i) = by + uy * L * u + ux * wv
          _pvW(i) = (5.6f - 2f * u) * ds + 2.6f; _pvA(i) = 0.95f * p
          i += 1
        }
        sb.strokePolylineVar(_pvX, _pvY, _pvW, _pvA, 6, MD_IR, MD_IG, MD_IB)
        i = 0
        while (i < 6) { _pvW(i) -= 2.6f; _pvA(i) = p; i += 1 }
        sb.strokePolylineVar(_pvX, _pvY, _pvW, _pvA, 6, sgr, sgg, sgb)
        // its head: a wedge on along its last stretch, an eye on it, its jaws open on its tongue
        val hdx0 = _pvX(5) - _pvX(4); val hdy0 = _pvY(5) - _pvY(4)
        val hl = Math.max(1e-3f, Math.sqrt(hdx0 * hdx0 + hdy0 * hdy0).toFloat)
        val hdx = hdx0 / hl; val hdy = hdy0 / hl
        val hx = _pvX(5); val hy = _pvY(5)
        val hw = 3.6f * ds
        _polyXs3(0) = hx - hdy * hw; _polyYs3(0) = hy + hdx * hw
        _polyXs3(1) = hx + hdy * hw; _polyYs3(1) = hy - hdx * hw
        _polyXs3(2) = hx + hdx * hw * 2.1f; _polyYs3(2) = hy + hdy * hw * 2.1f
        Shafts.fillFat(sb, _polyXs3, _polyYs3, 3, 1.4f, MD_IR, MD_IG, MD_IB, 0.95f * p)
        sb.fillPolygon(_polyXs3, _polyYs3, 3, sgr, sgg, sgb, p)
        sb.fillOval(hx + hdx * hw * 0.5f, hy + hdy * hw * 0.5f, 0.9f * ds, 0.9f * ds, if (petrify) 0.8f else 1f,
          if (petrify) 1f else 0.86f, if (petrify) 0.4f else 0.2f, p, 5)
        if (!petrify && ((tick / 5 + k) & 3) != 0) {
          _pvX(0) = hx + hdx * hw * 2f; _pvY(0) = hy + hdy * hw * 2f
          _pvX(1) = hx + hdx * hw * 3.4f; _pvY(1) = hy + hdy * hw * 3.4f
          sb.strokePolylineTapered(_pvX, _pvY, 2, 1.5f, 0.8f, 0.9f, 0.1f, 0.16f, p, p)
        }
        k += 1
      }

      // The lids close briefly every few seconds — a living eye, not a decal
      val bcyc = ((phase * 0.12 + proj.id * 0.37) % 1.0).toFloat
      val lid = if (bcyc > 0.94f) Math.abs(bcyc - 0.97f) / 0.03f else 1f
      val h = H * Math.max(0.12f, lid)
      // the almond, as one fan: ink pushed out, then the white of the eye shaded from its top
      val n = 7
      var i = 0
      while (i < n) {
        val t = i.toFloat / (n - 1)
        _gx(i) = sx - W + 2f * W * t; _gy(i) = sy - h * EYE_SIN(i)
        i += 1
      }
      i = 1
      while (i < n - 1) {
        val t = 1f - i.toFloat / (n - 1)
        _gx(n + i - 1) = sx - W + 2f * W * t; _gy(n + i - 1) = sy + h * EYE_SIN(n - 1 - i)
        i += 1
      }
      val m = n + n - 2
      // the lids: the almond grown, in her skin, lit along the top
      Shafts.fillFat(sb, _gx, _gy, m, 5.2f * ds, MD_IR, MD_IG, MD_IB, 0.95f * p)
      Shafts.fillFat(sb, _gx, _gy, m, 3.6f * ds, lr, lg, lb, p)
      sb.fillFanShaded(sx, sy - h * 0.3f, _gx, _gy, m, 0.6f, 1f, 0.98f, 0.9f, p, 0.92f, 0.9f, 0.8f, p, 0.64f, 0.62f, 0.56f, p)
      if (lid > 0.4f) {
        // the iris, gold to orange at its rim, the slit, a catchlight
        sb.fillOval(sx, sy, h * 0.98f, h * 0.98f, 0.5f, 0.24f, 0.04f, p, 12)
        sb.fillOval(sx, sy, h * 0.82f, h * 0.82f, ir, ig * 0.9f, ib, p, 12)
        sb.fillOval(sx - h * 0.12f, sy - h * 0.14f, h * 0.5f, h * 0.48f, mix(ir, 1f, 0.5f), mix(ig, 1f, 0.5f), mix(ib, 1f, 0.3f), p, 10)
        _polyXs4(0) = sx; _polyYs4(0) = sy - h * 0.86f
        _polyXs4(1) = sx + h * 0.2f; _polyYs4(1) = sy
        _polyXs4(2) = sx; _polyYs4(2) = sy + h * 0.86f
        _polyXs4(3) = sx - h * 0.2f; _polyYs4(3) = sy
        sb.fillPolygon(_polyXs4, _polyYs4, 4, 0.04f, 0.03f, 0.03f, p)
        sb.fillOval(sx - h * 0.34f, sy - h * 0.38f, h * 0.2f, h * 0.15f, 1f, 1f, 1f, 0.95f * p, 7)
      }
      // a scowling brow over it, low at its inner end
      _pvX(0) = sx - W * 0.95f; _pvY(0) = sy - H * 0.95f
      _pvX(1) = sx - W * 0.1f; _pvY(1) = sy - H * 1.38f
      _pvX(2) = sx + W * 0.95f; _pvY(2) = sy - H * 1.05f
      sb.strokePolylineTapered(_pvX, _pvY, 3, 4.4f * ds, 2.2f * ds, MD_IR, MD_IG, MD_IB, 0.95f * p, 0.95f * p)
      if (petrify) {
        // cracks across its stone lids
        sb.strokeLine(sx - W * 0.82f, sy - h * 0.62f, sx - W * 0.5f, sy - h * 1.05f, 1.2f, 0.2f, 0.19f, 0.18f, p)
        sb.strokeLine(sx + W * 0.55f, sy + h * 0.95f, sx + W * 0.8f, sy + h * 0.5f, 1.2f, 0.2f, 0.19f, 0.18f, p)
      }
      drawChargeCrackle(sx, sy, W, ir, ig, ib, p, sb, phase, proj.chargeLevel)
    }
  // sin(t π) at the almond's seven stations
  private val EYE_SIN = Array.tabulate(7)(i => Math.sin(i / 6.0 * Math.PI).toFloat)

  // ── Drain vortices ──
  final val SIPH_BLOOD = 0
  // a spiral arm wound in toward the core: its stations' turn and radius (of R), from its rim inward
  private val SIPH_A = Array.tabulate(7)(i => (i / 6.0 * 3.0).toFloat)
  private val SIPH_R = Array.tabulate(7)(i => (1.3 - i / 6.0 * 1.05).toFloat)

  /** A drain as a travelling whirlpool: three inked arms of blood spiralling INTO a dark core ringed in it, which
   *  is what a siphon is, drops shed behind it. The old drain beam — a tube with beads streaming along it — was
   *  the purest case of a shiny snake in the roster. (The Lich's soul drain and the Revenant's life drain, which
   *  were the other two kinds, are drawn as theirs: Necromancy. The blood siphon has no thrower now.) */
  private[projectiles] def siphonVortex(kind: Int, r: Float, g: Float, b: Float, size: Float = 15f): Renderer =
    (proj, sx, sy, sb, tick) => {
      val phase = (tick + proj.id * 33) * 0.35
      computeAllDynamics(proj, r, g, b, phase)
      val p = dynAlpha
      val ds = Math.min(dynScale, 1.35f)
      val R = size * ds
      screenDir(proj)
      val ndx = _sdx; val ndy = _sdy
      val ir = 0.18f; val ig = 0.01f; val ib = 0.04f
      var i = 0
      while (i < 3) {
        val t = loop(tick, 0.04, i / 3.0 + proj.id * 0.21)
        val tx = sx - ndx * t * R * 3f + Math.sin(i * 2.3 + phase).toFloat * R * 0.4f
        val ty = sy - ndy * t * R * 3f + t * t * 16f
        Venoms.drop(sb, tx, ty, R * 0.15f * (1f - t * 0.4f), ir, ig, ib, r, g, b, (1f - t) * p)
        i += 1
      }
      // Three arms wound in toward the core: their ink, then their blood
      var pass = 0
      while (pass < 2) {
        var arm = 0
        while (arm < 3) {
          val base = phase * 1.6 + arm * (Math.PI * 2 / 3)
          var s2 = 0
          while (s2 < 7) {
            val a = base + SIPH_A(s2)
            _pvX(s2) = sx + Math.cos(a).toFloat * R * SIPH_R(s2); _pvY(s2) = sy + Math.sin(a).toFloat * R * SIPH_R(s2) * ISO_Y
            s2 += 1
          }
          if (pass == 0) sb.strokePolylineTapered(_pvX, _pvY, 7, R * 0.24f + 2.6f, R * 0.06f + 2f, ir, ig, ib, 0.9f * p, 0.95f * p)
          else sb.strokePolylineTapered(_pvX, _pvY, 7, R * 0.24f, R * 0.06f, r, g, b, 0.9f * p, p)
          arm += 1
        }
        pass += 1
      }
      // Core: a hole ringed in the drain's colour
      sb.fillOval(sx, sy, R * 0.6f, R * 0.5f, ir, ig, ib, 0.95f * p, 12)
      sb.fillOval(sx, sy, R * 0.5f, R * 0.41f, r, g, b, p, 12)
      sb.fillOval(sx, sy + R * 0.03f, R * 0.36f, R * 0.29f, 0.04f, 0.01f, 0.03f, p, 12)
      sb.fillOval(sx - R * 0.2f, sy - R * 0.2f, R * 0.12f, R * 0.08f, 1f, 0.8f, 0.8f, 0.9f * p, 6)
      drawChargeCrackle(sx, sy, R, r, g, b, p, sb, phase, proj.chargeLevel)
    }
}
