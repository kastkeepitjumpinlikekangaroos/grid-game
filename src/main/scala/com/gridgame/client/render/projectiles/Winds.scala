package com.gridgame.client.render.projectiles

import com.gridgame.common.model.Projectile
import com.gridgame.client.gl.ShapeBatch
import ProjectileKit._
import Glyphs.{loop, hash01}
import Shafts.{fillFat, glint}

/**
 * Wind, drawn as whoever raised it, every gust inked and in the cartoon convention of moving air: the
 * Windwalker's wind blade a whirling mitsudomoe of three commas of wind in her mint, her teal ribbon
 * streaming off it, and her gale three fat curls of wind rolling up over a flurry of leaves; the
 * Cloudrunner's a cloudlet wearing her goggles, racing on its contrails with her yellow scarf flying, and
 * her hailstorm a storm cloud riding over its own shadow, pelting the ground with hail; the Raptor's gust a
 * bald eagle diving at the head of a blast of its golden wind. All of them were one pale crescent, and
 * then pale curls, a pale pinwheel and a flat eagle in a haze.
 *
 * A gust strikes where its wind is, a cell behind its front (ProjectileDef.hitCentreBehind), so every gust
 * carries its bulk behind the hitbox and only its leading edge on it.
 *
 * A curl of wind is three strokes along one spine: its ink, its body, and a stripe of light shifted toward
 * the light (up and left), so the curl is a lit tube; its spiral is read from a table and tightens as it
 * thins, so no stroke is ever wider than its bend can carry (no `[FOLDED]` at any heading).
 */
private[render] object Winds {
  private val _wx = new Array[Float](40)
  private val _wy = new Array[Float](40)
  // A curl's own widths and alphas, and each layer's made from them
  private val _cw = new Array[Float](24)
  private val _ca = new Array[Float](24)
  private val _iw = new Array[Float](24)
  private val _ia = new Array[Float](24)

  // ── Curls of wind ──

  // The frame a curl is laid out in: its origin, the way it is going (_cfx, _cfy), and across it toward the
  // light (_cux, _cuy), which is the side a curl rolls up on
  private var _cox = 0f; private var _coy = 0f
  private var _cfx = 1f; private var _cfy = 0f; private var _cux = 0f; private var _cuy = -1f

  private def curlFrame(ox: Float, oy: Float, ndx: Float, ndy: Float): Unit = {
    _cox = ox; _coy = oy; _cfx = ndx; _cfy = ndy
    val qx = -ndy; val qy = ndx
    if (qx * KEY_LIGHT_X + qy * KEY_LIGHT_Y >= 0f) { _cux = qx; _cuy = qy } else { _cux = -qx; _cuy = -qy }
  }

  // A curl's streak in CURL_ST points, then its spiral in CURL_K, a turn and four fifths, read from a table
  private final val CURL_ST = 3
  private final val CURL_K = 9
  private final val CURL_N = CURL_ST + CURL_K
  private val CURL_C = Array.tabulate(CURL_K)(k => Math.cos(-Math.PI / 2 + (k + 1).toDouble / CURL_K * 1.8 * Math.PI).toFloat)
  private val CURL_S = Array.tabulate(CURL_K)(k => Math.sin(-Math.PI / 2 + (k + 1).toDouble / CURL_K * 1.8 * Math.PI).toFloat)

  /**
   * A curl of wind laid out in the curl frame into _wx/_wy, its body's widths and alphas into _cw/_ca: a
   * streak running up from `tail` behind (lx0, ly0), sagging `sag` at its back, then rolling up into a
   * spiral `rc` across at its front, the cartoon sign for moving air, up toward the light (`dir` 1) or away
   * from it (-1); thickest (`w`) where the streak turns into the spiral, thin at its back and tightening to a
   * point in the spiral's heart.
   */
  private def curlPts(lx0: Float, ly0: Float, rc: Float, tail: Float, w: Float, a: Float, sag: Float, dir: Float): Unit = {
    var n = 0
    while (n < CURL_ST) {
      val u = n.toFloat / CURL_ST
      val lx = lx0 - tail * (1f - u); val ly = ly0 - dir * sag * (1f - u) * (1f - u)
      _wx(n) = _cox + lx * _cfx + ly * _cux; _wy(n) = _coy + lx * _cfy + ly * _cuy
      _cw(n) = w * (0.3f + 0.7f * u); _ca(n) = a * (0.25f + 0.75f * u)
      n += 1
    }
    var k = 0
    while (k < CURL_K) {
      val t = (k + 1).toFloat / CURL_K
      val rr = rc * (1f - 0.6f * t)
      val lx = lx0 + CURL_C(k) * rr; val ly = ly0 + dir * (rc + CURL_S(k) * rr)
      _wx(n) = _cox + lx * _cfx + ly * _cux; _wy(n) = _coy + lx * _cfy + ly * _cuy
      _cw(n) = w * (1f - 0.7f * t); _ca(n) = a
      n += 1; k += 1
    }
  }

  /**
   * One pass of the curl at (lx0, ly0) in the curl frame (see [[curlPts]]): 0 its ink, `inkW` either side
   * of its body; 1 its body; 2 a stripe of light down it, shifted toward the light, so it is a lit tube.
   * All the curls of a look are inked before any is filled, so where two touch they are one.
   */
  private def curl(sb: ShapeBatch, pass: Int, lx0: Float, ly0: Float, rc: Float, tail: Float, w: Float, sag: Float,
                   inkW: Float, r: Float, g: Float, b: Float, a: Float, dir: Float = 1f): Unit = {
    if (a <= 0.01f) return
    curlPts(lx0, ly0, rc, tail, w, a, sag, dir)
    var i = 0
    if (pass == 0) {
      while (i < CURL_N) { _iw(i) = _cw(i) + 2f * inkW; _ia(i) = 0.95f * _ca(i); i += 1 }
      sb.strokePolylineVar(_wx, _wy, _iw, _ia, CURL_N, r, g, b)
    } else if (pass == 1) {
      sb.strokePolylineVar(_wx, _wy, _cw, _ca, CURL_N, r, g, b)
    } else {
      while (i < CURL_N) {
        _wx(i) += KEY_LIGHT_X * _cw(i) * 0.2f; _wy(i) += KEY_LIGHT_Y * _cw(i) * 0.2f
        _iw(i) = _cw(i) * 0.48f; _ia(i) = _ca(i)
        i += 1
      }
      sb.strokePolylineVar(_wx, _wy, _iw, _ia, CURL_N, r, g, b)
    }
  }

  /** A streak of wind from (x0, y0) back to (x1, y1), inked, narrowing to a hair and fading out. */
  private def streak(sb: ShapeBatch, x0: Float, y0: Float, x1: Float, y1: Float, w: Float, inkW: Float,
                     ir: Float, ig: Float, ib: Float, r: Float, g: Float, b: Float, a: Float): Unit = {
    if (a <= 0.01f) return
    _wx(0) = x0; _wy(0) = y0; _wx(1) = x1; _wy(1) = y1
    sb.strokePolylineTapered(_wx, _wy, 2, w + 2f * inkW, 0.8f, ir, ig, ib, 0.9f * a, 0f)
    sb.strokePolylineTapered(_wx, _wy, 2, w, 0.3f, r, g, b, a, 0f)
  }

  // ── Leaves ──
  // A leaf in units of its half-length, +x its tip: two convex halves either side of its vein.
  private val LEAF_X = Array(1f, 0.55f, -0.2f, -0.75f, -1f)
  private val LEAF_TOP_Y = Array(0f, -0.46f, -0.54f, -0.32f, 0f)
  private val LEAF_BOT_Y = Array(0f, 0.4f, 0.48f, 0.28f, 0f)
  private val _lfX = new Array[Float](5)
  private val _lfY = new Array[Float](5)

  private def leafHalf(cx: Float, cy: Float, dx: Float, dy: Float, s: Float, w: Float, top: Boolean): Unit = {
    val qx = -dy * w; val qy = dx * w
    var i = 0
    while (i < 5) {
      val ly = if (top) LEAF_TOP_Y(i) else LEAF_BOT_Y(i)
      _lfX(i) = cx + LEAF_X(i) * s * dx + ly * qx; _lfY(i) = cy + LEAF_X(i) * s * dy + ly * qy
      i += 1
    }
  }

  /** A leaf at (cx, cy) pointing along (dx, dy), `s` long and `w` wide (narrowing as it tumbles), inked as one:
    * both halves' ink filled behind, its lit half and its shaded half, a pale vein. */
  private def leaf(sb: ShapeBatch, cx: Float, cy: Float, dx: Float, dy: Float, s: Float, w: Float, a: Float): Unit = {
    if (a <= 0.01f) return
    leafHalf(cx, cy, dx, dy, s, w, top = true); fillFat(sb, _lfX, _lfY, 5, 1.1f, 0.05f, 0.2f, 0.06f, 0.95f * a)
    leafHalf(cx, cy, dx, dy, s, w, top = false); fillFat(sb, _lfX, _lfY, 5, 1.1f, 0.05f, 0.2f, 0.06f, 0.95f * a)
    // The half toward the light lit, the other in shade
    // (the top half lies at -(across), across being (-dy, dx))
    val topLit = (-dy) * KEY_LIGHT_X + dx * KEY_LIGHT_Y < 0f
    leafHalf(cx, cy, dx, dy, s, w, top = true)
    if (topLit) sb.fillPolygon(_lfX, _lfY, 5, 0.6f, 0.9f, 0.34f, a) else sb.fillPolygon(_lfX, _lfY, 5, 0.3f, 0.64f, 0.22f, a)
    leafHalf(cx, cy, dx, dy, s, w, top = false)
    if (topLit) sb.fillPolygon(_lfX, _lfY, 5, 0.3f, 0.64f, 0.22f, a) else sb.fillPolygon(_lfX, _lfY, 5, 0.6f, 0.9f, 0.34f, a)
    sb.strokeLine(cx - dx * s * 1.25f, cy - dy * s * 1.25f, cx + dx * s * 0.7f, cy + dy * s * 0.7f, 0.9f,
      0.84f, 1f, 0.6f, 0.85f * a)
  }

  // ── The Windwalker ──
  // Her wind: ink a deep teal, a mint body, white where it is lit; her ribbon her scarf's green
  private final val WW_IR = 0.03f; private final val WW_IG = 0.27f; private final val WW_IB = 0.27f
  private final val WW_R = 0.52f; private final val WW_G = 0.9f; private final val WW_B = 0.8f

  // A comma of her wind blade: a teardrop whose spine is bent round the blade's middle and runs outward as it
  // goes back, so each tail sweeps round outside the next comma's head; its round front at (cos, sin) of the
  // head's radius, then its tail at fractions of its length narrowing as (1 - s)^1.2 (Glyphs.teardropPts'). Laid
  // out once, in units of the blade's radius at angle 0 (each station set off along its own radius, so the sides
  // never cross), as a `fillRibbon` band: its outer side, then its inner side reversed; turned and squashed
  // into the ground plane as it is drawn.
  private final val CM_M = 10
  private final val CM_N = 2 * CM_M
  private def commaLocal(rho: Double, r: Double, len: Double, out: Double): Array[Float] = {
    val fc = Array(Math.cos(0.16), Math.cos(0.62), Math.cos(1.05), 0.0)
    val fs = Array(Math.sin(0.16), Math.sin(0.62), Math.sin(1.05), 1.0)
    val ts = Array(0.16, 0.34, 0.52, 0.7, 0.86, 1.0)
    val pts = new Array[Float](2 * CM_N)
    for (i <- 0 until CM_M) {
      val (s, h) = if (i < 4) (-r * fc(i), Math.max(0.003, r * fs(i)))
        else (len * ts(i - 4), Math.max(0.003, r * Math.max(0.04, Math.pow(1.0 - ts(i - 4), 1.2))))
      // Out from rho by `out` over its length, and round by the arc it has run at the radius it has reached
      val k = out / len
      val rr = rho + (if (s > 0) k * s else 0.0)
      val th = if (s > 0) -Math.log(1 + k * s / rho) / k else -s / rho
      val j = CM_N - 1 - i
      pts(2 * i) = (Math.cos(th) * (rr + h)).toFloat; pts(2 * i + 1) = (Math.sin(th) * (rr + h)).toFloat
      pts(2 * j) = (Math.cos(th) * (rr - h)).toFloat; pts(2 * j + 1) = (Math.sin(th) * (rr - h)).toFloat
    }
    pts
  }
  private val CM_BODY = commaLocal(0.5, 0.3, 1.4, 0.45)
  private val CM_INK = commaLocal(0.5, 0.355, 1.47, 0.4725)
  private val CM_CORE = commaLocal(0.55, 0.15, 0.36, 0.05)

  /** A comma (from [[commaLocal]]) about (cx, cy), `R` across, turned to `a` and squashed `flat`, into _wx/_wy. */
  private def comma(local: Array[Float], cx: Float, cy: Float, R: Float, flat: Float, c: Float, sn: Float): Unit = {
    var i = 0
    while (i < CM_N) {
      val lx = local(2 * i); val ly = local(2 * i + 1)
      _wx(i) = cx + (lx * c - ly * sn) * R; _wy(i) = cy + (lx * sn + ly * c) * R * flat
      i += 1
    }
  }

  /**
   * The Windwalker's wind blade: a mitsudomoe of wind whirling flat over the ground — three fat commas of her
   * mint, inked deep teal, each white along its rim and white-hot at its head, their tails sweeping round
   * one another — about an inked eye; her teal ribbon streaming off it and two streaks of wind either side.
   */
  private[projectiles] def drawWindPinwheel(proj: Projectile, sx: Float, sy: Float, sb: ShapeBatch, tick: Int): Unit = {
    val phase = (tick + proj.id * 37) * 0.35
    computeAllDynamics(proj, 0.6f, 0.95f, 0.88f, phase)
    val a = dynAlpha
    val ds = Math.min(dynScale, 1.3f)
    screenDir(proj)
    val ndx = _sdx; val ndy = _sdy
    val px = -ndy; val py = ndx

    // Her ribbon, streaming back, inked
    var i = 0
    while (i < 9) {
      val t = i / 8f
      val w = Math.sin(phase * 1.3 - t * 5.0).toFloat * 5f * ds * t
      _wx(i) = sx - ndx * (10f + t * 58f) * ds + px * w; _wy(i) = sy - ndy * (10f + t * 58f) * ds + py * w
      _cw(i) = (5f * (1f - t) + 0.8f) * ds; _ca(i) = a * (1f - t * 0.85f)
      _iw(i) = _cw(i) + 2.6f; _ia(i) = 0.9f * _ca(i)
      i += 1
    }
    sb.strokePolylineVar(_wx, _wy, _iw, _ia, 9, 0.02f, 0.2f, 0.16f)
    sb.strokePolylineVar(_wx, _wy, _cw, _ca, 9, 0.12f, 0.66f, 0.52f)
    // Streaks of wind either side
    var side = -1
    while (side <= 1) {
      streak(sb, sx - ndx * 12f * ds + px * side * 11f * ds, sy - ndy * 12f * ds + py * side * 11f * ds,
        sx - ndx * 44f * ds + px * side * 13f * ds, sy - ndy * 44f * ds + py * side * 13f * ds,
        2.8f * ds, 1.1f, WW_IR, WW_IG, WW_IB, 0.92f, 1f, 0.97f, 0.85f * a)
      side += 2
    }

    // The commas, whirling: all their ink, then their bodies, then the light on their heads
    val spin = (phase * 0.95).toFloat
    val R = 24f * ds
    val flat = 0.68f
    var pass = 0
    while (pass < 3) {
      var k = 0
      while (k < 3) {
        val ang = spin + k * (2f * Math.PI.toFloat / 3f)
        val c = Math.cos(ang).toFloat; val sn = Math.sin(ang).toFloat
        if (pass == 0) {
          comma(CM_INK, sx, sy, R, flat, c, sn)
          sb.fillRibbon(_wx, _wy, CM_N, WW_IR, WW_IG, WW_IB, 0.95f * a)
        } else if (pass == 1) {
          comma(CM_BODY, sx, sy, R, flat, c, sn)
          sb.fillRibbonGradient(_wx, _wy, CM_N, 0.86f, 1f, 0.95f, a, 0.28f, 0.76f, 0.66f, a)
        } else {
          // the head's heart, white-hot, a little toward the rim
          comma(CM_CORE, sx, sy, R, flat, c, sn)
          sb.fillRibbon(_wx, _wy, CM_N, 1f, 1f, 1f, a)
        }
        k += 1
      }
      pass += 1
    }
    // The eye of it
    sb.fillOval(sx, sy, 4.6f * ds, 4.6f * ds * flat, WW_IR, WW_IG, WW_IB, 0.95f * a, 10)
    sb.fillOval(sx, sy, 2.9f * ds, 2.9f * ds * flat, 0.86f, 1f, 0.95f, a, 10)
  }

  /**
   * The Windwalker's gale: three fat curls of wind rolling up over one another as they tumble forward — a big
   * one on the front, two behind it — inked deep teal, mint lit white along their tops, two streaks of wind
   * between them, and three leaves caught up in it, tumbling round.
   */
  private[projectiles] def drawWindSwirl(proj: Projectile, sx: Float, sy: Float, sb: ShapeBatch, tick: Int): Unit = {
    val phase = (tick + proj.id * 41) * 0.35
    computeAllDynamics(proj, 0.8f, 1f, 0.94f, phase)
    val a = dynAlpha
    val ds = Math.min(dynScale, 1.3f)
    screenDir(proj)
    val ndx = _sdx; val ndy = _sdy
    val px = -ndy; val py = ndx
    val cx = sx - ndx * 18f * ds; val cy = sy - ndy * 18f * ds

    // Streaks of wind between the curls
    var side = -1
    while (side <= 1) {
      val lat = side * 3f * ds
      streak(sb, cx - ndx * 4f * ds + px * lat, cy - ndy * 4f * ds + py * lat,
        cx - ndx * 46f * ds + px * lat * 1.6f, cy - ndy * 46f * ds + py * lat * 1.6f,
        3f * ds, 1.2f, WW_IR, WW_IG, WW_IB, 0.9f, 1f, 0.96f, 0.8f * a)
      side += 2
    }

    // The curls: ink, body, light
    val b0 = 1f + 0.08f * Math.sin(phase * 0.9).toFloat
    val b1 = 1f + 0.08f * Math.sin(phase * 0.9 + 2.1).toFloat
    val b2 = 1f + 0.08f * Math.sin(phase * 0.9 + 4.2).toFloat
    val sag = Math.sin(phase * 0.7).toFloat * 3f * ds
    curlFrame(sx, sy, ndx, ndy)
    var pass = 0
    while (pass < 3) {
      val r = if (pass == 0) WW_IR else if (pass == 1) WW_R else 1f
      val g = if (pass == 0) WW_IG else if (pass == 1) WW_G else 1f
      val b = if (pass == 0) WW_IB else if (pass == 1) WW_B else 1f
      curl(sb, pass, -6f * ds, -4f * ds, 10.5f * ds * b0, 38f * ds, 6f * ds, sag, 1.5f, r, g, b, a)
      if (pass < 2) {
        curl(sb, pass, -22f * ds, 9f * ds, 7f * ds * b1, 30f * ds, 4.6f * ds, -sag, 1.3f, r, g, b, 0.95f * a)
        curl(sb, pass, -27f * ds, -14f * ds, 6.4f * ds * b2, 26f * ds, 4.2f * ds, sag, 1.3f, r, g, b, 0.92f * a)
      }
      pass += 1
    }

    // Leaves caught in it, going round over the top of it
    var l = 0
    while (l < 3) {
      val ang = phase * 0.55 + l * (2 * Math.PI / 3)
      val lx = cx + Math.cos(ang).toFloat * 21f * ds; val ly = cy + Math.sin(ang).toFloat * 12f * ds - 4f * ds
      val tumble = phase * 1.1 + l * 1.7
      val w = 0.4f + 0.6f * Math.abs(Math.cos(tumble).toFloat)
      leaf(sb, lx, ly, Math.cos(tumble * 0.7).toFloat, Math.sin(tumble * 0.7).toFloat, 6.8f * ds, 6.8f * ds * w, 0.97f * a)
      l += 1
    }
  }

  // ── The Cloudrunner ──
  // A cloud is the union of puffs (x, y, r: each r across and 0.84 r tall, y down the screen) seen from its
  // middle as a radius along each of a table of rays, its belly cut flat: one inked shape, fanned and shaded
  // in one layer (white at its top toward the light, blue-grey at its rim), where it was four ovals a puff.
  private def cloudRadii(puffs: Array[Float], n: Int, belly: Float): Array[Float] = Array.tabulate(n) { i =>
    val th = i * 2 * Math.PI / n
    val dx = Math.cos(th); val dy = Math.sin(th)
    var best = 0.0
    var p = 0
    while (p < puffs.length) {
      val cx = puffs(p); val cy = puffs(p + 1); val rr = puffs(p + 2)
      // The far crossing of the ray (dx, dy) from the middle with the puff
      val ex = cx / rr; val ey = cy / (rr * 0.84); val ux = dx / rr; val uy = dy / (rr * 0.84)
      val qa = ux * ux + uy * uy; val qb = -2 * (ux * ex + uy * ey); val qc = ex * ex + ey * ey - 1
      val disc = qb * qb - 4 * qa * qc
      if (disc >= 0) best = Math.max(best, (-qb + Math.sqrt(disc)) / (2 * qa))
      p += 3
    }
    if (dy > 1e-3 && best * dy > belly) best = belly / dy
    best.toFloat
  }
  private def rayC(n: Int): Array[Float] = Array.tabulate(n)(i => Math.cos(i * 2 * Math.PI / n).toFloat)
  private def rayS(n: Int): Array[Float] = Array.tabulate(n)(i => Math.sin(i * 2 * Math.PI / n).toFloat)

  // The cloudlet: a big puff at its front (+x), two over its top, a small one at its back, two under it
  private val LET_PUFFS = Array(6.5f, -0.5f, 7.2f, -0.5f, -4.5f, 7.6f, -7.5f, -2f, 6f, -12.5f, 1.2f, 4.4f,
    3f, 2.5f, 6f, -5f, 2.8f, 5.5f)
  private final val LET_N = 24
  private val LET_R = cloudRadii(LET_PUFFS, LET_N, 6.2f)
  private val LET_C = rayC(LET_N); private val LET_S = rayS(LET_N)
  // The storm cloud: broad, its top heaped in three puffs
  private val STORM_PUFFS = Array(-13f, 0.5f, 7.6f, -5.5f, -5f, 9.4f, 4.5f, -6f, 9.8f, 13f, -1f, 8f, 0f, 2f, 9.4f,
    -8.5f, 3f, 6.6f, 9.5f, 3f, 7f)
  private final val STORM_N = 28
  private val STORM_R = cloudRadii(STORM_PUFFS, STORM_N, 7f)
  private val STORM_C = rayC(STORM_N); private val STORM_S = rayS(STORM_N)

  private val _clX = new Array[Float](32)
  private val _clY = new Array[Float](32)
  private val _clR = new Array[Float](32)

  /** A cloud's radii this frame, `k` units to a puff unit, each swelling `wob` in its own time, into _clR. */
  private def cloudRadiiNow(radii: Array[Float], n: Int, k: Float, wob: Float, phase: Double): Unit = {
    var i = 0
    while (i < n) { _clR(i) = radii(i) * k * (1f + wob * Math.sin(phase + i * 1.7).toFloat); i += 1 }
  }

  /** The cloud's outline (from [[cloudRadiiNow]]) about (cx, cy), mirrored by `m` and pushed out `grow` units
    * all round, into _clX/_clY. */
  private def cloudPts(cs: Array[Float], sn: Array[Float], n: Int, cx: Float, cy: Float, m: Float, grow: Float): Unit = {
    var i = 0
    while (i < n) { val rad = _clR(i) + grow; _clX(i) = cx + m * cs(i) * rad; _clY(i) = cy + sn(i) * rad; i += 1 }
  }

  /** A lens of the Cloudrunner's goggles: an inked brass rim round sky-blue glass. */
  private def lens(sb: ShapeBatch, x: Float, y: Float, r: Float, a: Float): Unit = {
    sb.fillOval(x, y, r + 1.2f, r + 1.2f, 0.12f, 0.1f, 0.2f, 0.95f * a, 12)
    sb.fillOval(x, y, r, r, 0.9f, 0.68f, 0.24f, a, 12)
    sb.fillOval(x, y, r * 0.66f, r * 0.66f, 0.34f, 0.7f, 0.98f, a, 10)
  }

  /**
   * The Cloudrunner's wind blade: a cloudlet racing along, its big front puff on the hitbox, wearing her
   * goggles (an inked brass pair, sky-blue glass, a glint, the strap round its middle), on two inked
   * contrails, the end of her yellow scarf flying off its back, puffs of it shed behind.
   */
  private[projectiles] def drawCloudlet(proj: Projectile, sx: Float, sy: Float, sb: ShapeBatch, tick: Int): Unit = {
    val phase = (tick + proj.id * 43) * 0.35
    computeAllDynamics(proj, 0.9f, 0.95f, 1f, phase)
    val a = dynAlpha
    val ds = Math.min(dynScale, 1.3f) * 1.15f
    screenDir(proj)
    val ndx = _sdx; val ndy = _sdy
    val px = -ndy; val py = ndx
    val m = if (ndx < -0.02f) -1f else 1f
    // Its middle as far behind the hitbox as its front reaches the way it flies
    val reach = (12.5f * Math.abs(ndx) + 8f * Math.abs(ndy)) * ds
    val bob = Math.sin(phase * 0.8).toFloat * 0.8f * ds
    val cx = sx - ndx * reach; val cy = sy - ndy * reach + bob

    // Contrails, from its belly
    var side = -1
    while (side <= 1) {
      val bx = cx - ndx * 8f * ds + px * side * 4.5f * ds; val by = cy - ndy * 8f * ds + py * side * 4.5f * ds + 3f * ds
      streak(sb, bx, by, bx - ndx * 56f * ds, by - ndy * 56f * ds, 2.6f * ds, 1f, 0.14f, 0.2f, 0.4f, 1f, 1f, 1f, 0.85f * a)
      side += 2
    }
    // Puffs shed behind, shrinking away
    var k = 0
    while (k < 2) {
      val t = loop(tick, 0.05, k / 2.0 + proj.id * 0.29)
      val bk = (20f + t * 30f) * ds; val lat = hash2(proj.id, k) * 5f * ds
      val r = 3.8f * ds * (1f - t)
      val qx = cx - ndx * bk + px * lat; val qy = cy - ndy * bk + py * lat
      sb.fillOval(qx, qy, r + 1.3f, r * 0.86f + 1.3f, 0.14f, 0.2f, 0.4f, 0.8f * (1f - t) * a, 10)
      sb.fillOval(qx, qy, r, r * 0.86f, 1f, 1f, 1f, (1f - t) * a, 10)
      k += 1
    }
    // The scarf's end, flying off its back
    val ax = cx - m * 9f * ds; val ay = cy - 6f * ds
    var i = 0
    while (i < 8) {
      val t = i / 7f
      val w = Math.sin(phase * 1.6 - t * 5.5).toFloat * 4f * ds * t
      _wx(i) = ax - ndx * t * 34f * ds + px * w; _wy(i) = ay - ndy * t * 34f * ds + py * w - t * 3f * ds
      _cw(i) = (3.8f * (1f - t) + 0.6f) * ds; _ca(i) = a * (1f - t * 0.7f)
      _iw(i) = _cw(i) + 2.4f; _ia(i) = 0.9f * _ca(i)
      i += 1
    }
    sb.strokePolylineVar(_wx, _wy, _iw, _ia, 8, 0.4f, 0.24f, 0.02f)
    sb.strokePolylineVar(_wx, _wy, _cw, _ca, 8, 1f, 0.84f, 0.26f)

    // The cloudlet: inked as one, white at its top toward the light, blue-grey round its rim
    cloudRadiiNow(LET_R, LET_N, ds, 0.03f, phase * 0.9)
    cloudPts(LET_C, LET_S, LET_N, cx, cy, m, 2.6f)
    sb.fillFan(cx, cy, _clX, _clY, LET_N, 0.14f, 0.2f, 0.4f, 0.96f * a)
    cloudPts(LET_C, LET_S, LET_N, cx, cy, m, 0f)
    sb.fillFanShaded(cx - m * 2f * ds, cy - 5f * ds, _clX, _clY, LET_N, 0.56f,
      1f, 1f, 1f, a, 0.93f, 0.96f, 1f, a, 0.64f, 0.74f, 0.92f, a)
    // Its top puffs lit
    sb.fillOval(cx - m * 1.5f * ds, cy - 7.4f * ds, 4.2f * ds, 2.4f * ds, 1f, 1f, 1f, a, 10)
    sb.fillOval(cx + m * 6f * ds, cy - 3.8f * ds, 3.2f * ds, 2f * ds, 1f, 1f, 1f, a, 10)
    // Her goggles: the strap round its middle, the far lens, the near one, a glint
    val gy = cy - 0.8f * ds
    sb.strokeLine(cx - m * 11f * ds, gy - 1.5f * ds, cx + m * 5f * ds, gy, 2f * ds, 0.28f, 0.18f, 0.1f, a)
    lens(sb, cx + m * 9.8f * ds, gy - 0.6f * ds, 2.5f * ds, a)
    lens(sb, cx + m * 4.4f * ds, gy, 3.3f * ds, a)
    glint(sb, cx + m * 3.4f * ds, gy - 1.1f * ds, 2.4f * ds, 1f, 1f, 1f, a)
  }

  /**
   * The Cloudrunner's hailstorm: a storm cloud riding along high over its own shadow — inked as one, icy white
   * along its heaped top and slate-blue to its belly — pelting the ground under it with big hailstones, each
   * inked, glinting and streaking as it falls, that bounce where they land; frost glinting off it, streaks of
   * wind trailing it.
   */
  private[projectiles] def drawCloudPuff(proj: Projectile, sx: Float, sy: Float, sb: ShapeBatch, tick: Int): Unit = {
    val phase = (tick + proj.id * 47) * 0.35
    computeAllDynamics(proj, 0.9f, 0.95f, 1f, phase)
    val a = dynAlpha
    val ds = Math.min(dynScale, 1.3f)
    screenDir(proj)
    val ndx = _sdx; val ndy = _sdy
    val px = -ndy; val py = ndx
    val m = if (ndx < -0.02f) -1f else 1f
    val gx = sx - ndx * 16f * ds; val gy = sy - ndy * 16f * ds
    val lift = (26f + Math.sin(phase * 0.5).toFloat * 1.5f) * ds
    val cx = gx; val cy = gy - lift
    val k = ds

    // Its shadow on the ground, where it strikes, and the wind trailing it
    sb.fillOvalSoft(gx, gy, 22f * ds, 8f * ds, 0.05f, 0.08f, 0.2f, 0.36f * a, 0f, 12)
    var side = -1
    while (side <= 1) {
      val bx = cx - ndx * 14f * ds + px * side * 7f * ds; val by = cy - ndy * 14f * ds + py * side * 7f * ds + 2f * ds
      streak(sb, bx, by, bx - ndx * 40f * ds, by - ndy * 40f * ds, 3.2f * ds, 1.2f,
        0.06f, 0.09f, 0.22f, 0.92f, 0.97f, 1f, 0.85f * a)
      side += 2
    }
    // Hail, falling from its belly and bouncing where it lands
    val top = cy + 8f * ds
    var h = 0
    while (h < 8) {
      val t = loop(tick, 0.055, h / 8.0 + proj.id * 0.13)
      val lat = (hash2(proj.id + 7, h) * 6f + (h - 3.5f) * 4.4f) * ds
      val land = gy + hash2(proj.id + 11, h) * 5f * ds
      val r = (2.3f + 0.7f * hash01(proj.id, h)) * ds
      var hx = gx + lat; var hy = 0f; var al = 0f
      if (t < 0.8f) {
        val u = t / 0.8f
        hy = top + (land - top) * u * u
        al = Math.min(1f, u * 6f) * a
        // its streak, behind it as it falls
        _wx(0) = hx; _wy(0) = hy - r; _wx(1) = hx; _wy(1) = hy - r - (4f + 10f * u) * ds
        sb.strokePolylineTapered(_wx, _wy, 2, r * 1.5f, 0.3f, 0.86f, 0.95f, 1f, 0.55f * al, 0f)
      } else {
        // the bounce: up and off to the side, fading
        val u = (t - 0.8f) / 0.2f
        hx += u * 5f * ds * (if ((h & 1) == 0) 1f else -1f)
        hy = land - u * (1f - u) * 16f * ds
        al = (1f - u) * a
      }
      sb.fillOval(hx, hy, r + 1.1f, r + 1.1f, 0.05f, 0.09f, 0.24f, 0.95f * al, 10)
      sb.fillOval(hx, hy, r, r, 0.84f, 0.94f, 1f, al, 10)
      sb.fillOval(hx - r * 0.3f, hy - r * 0.32f, r * 0.42f, r * 0.36f, 1f, 1f, 1f, al, 8)
      h += 1
    }

    // The cloud: inked as one, its top lit icy white, slate-blue to its rim, its belly in shade
    cloudRadiiNow(STORM_R, STORM_N, k, 0.035f, phase * 0.7)
    cloudPts(STORM_C, STORM_S, STORM_N, cx, cy, m, 2.8f)
    sb.fillFan(cx, cy, _clX, _clY, STORM_N, 0.05f, 0.08f, 0.22f, 0.97f * a)
    cloudPts(STORM_C, STORM_S, STORM_N, cx, cy, m, 0f)
    sb.fillFanShaded(cx - m * 3f * k, cy - 9f * k, _clX, _clY, STORM_N, 0.42f,
      0.95f, 0.98f, 1f, a, 0.64f, 0.73f, 0.88f, a, 0.34f, 0.4f, 0.58f, a)
    // its belly: the lower rim's band, deep slate fading up into the cloud
    var i = 0
    var nb = 0
    while (i < STORM_N) {
      if (STORM_S(i) > 0.2f) { _wx(nb) = _clX(i); _wy(nb) = _clY(i); nb += 1 }
      i += 1
    }
    var j = 0
    while (j < nb) {
      _wx(2 * nb - 1 - j) = cx + (_wx(j) - cx) * 0.8f; _wy(2 * nb - 1 - j) = cy + (_wy(j) - cy) * 0.35f
      j += 1
    }
    sb.fillRibbonGradient(_wx, _wy, 2 * nb, 0.22f, 0.27f, 0.44f, a, 0.34f, 0.4f, 0.58f, 0f)
    // its heaped top lit
    sb.fillOval(cx - m * 5.5f * k, cy - 10f * k, 4.8f * k, 2.6f * k, 1f, 1f, 1f, a, 10)
    sb.fillOval(cx + m * 5f * k, cy - 10.8f * k, 5f * k, 2.7f * k, 1f, 1f, 1f, a, 10)
    // frost glinting off it
    val tw = 0.5f + 0.5f * Math.sin(phase * 1.3).toFloat
    glint(sb, cx + m * 15f * k, cy - 7f * k, 3.6f * ds * tw, 1f, 1f, 1f, a)
    glint(sb, cx - m * 16f * k, cy - 1f * k, 3f * ds * (1f - tw), 0.9f, 0.97f, 1f, a)
  }

  // ── The Raptor ──
  // A bald eagle seen from above, +x its beak, +y across toward its right wing, in units of about a third of
  // its length: one side from the beak round the wing (its leading edge, five primaries splayed at its tip,
  // its trailing edge) to the tip of its tail, the other mirrored. Star-shaped about (-0.2, 0), which it is
  // fanned from. Points 3 to 13 are the wing, which beats.
  private val EAGLE_HALF = Array(
    1.42f, 0f, 1.08f, 0.14f, 0.66f, 0.22f, 0.52f, 0.95f, 0.4f, 1.62f, 0.34f, 2.26f, 0.2f, 1.98f, 0.1f, 2.32f,
    -0.02f, 2f, -0.14f, 2.22f, -0.22f, 1.86f, -0.36f, 1.98f, -0.42f, 1.5f, -0.4f, 0.9f, -0.3f, 0.24f,
    -0.56f, 0.17f, -1.06f, 0.36f, -1.24f, 0.14f, -1.3f, 0f)
  private final val EAGLE_M = 19
  private final val EAGLE_N = 2 * (EAGLE_M - 1)
  private val _eX = new Array[Float](EAGLE_N)
  private val _eY = new Array[Float](EAGLE_N)
  // Its white head and its white tail, each convex, over the brown
  private val EAGLE_HEAD = Array(1.24f, 0f, 1.08f, -0.16f, 0.78f, -0.21f, 0.62f, -0.1f, 0.62f, 0.1f, 0.78f, 0.21f, 1.08f, 0.16f)
  private val EAGLE_TAIL = Array(-0.62f, 0.15f, -1.04f, 0.33f, -1.28f, 0f, -1.04f, -0.33f, -0.62f, -0.15f)
  private val EAGLE_BEAK = Array(1.56f, 0f, 1.2f, -0.1f, 1.16f, 0f, 1.2f, 0.1f)

  // The eagle's frame: its origin on screen, along it and across it
  private var _eox = 0f; private var _eoy = 0f
  private var _efx = 1f; private var _efy = 0f; private var _eqx = 0f; private var _eqy = 1f

  @inline private def ex(lx: Float, ly: Float): Float = _eox + lx * _efx + ly * _eqx
  @inline private def ey(lx: Float, ly: Float): Float = _eoy + lx * _efy + ly * _eqy

  /** The eagle's outline, its wings at `spread` and swept back `sweep`, through the frame into _eX/_eY,
    * pushed out from its fan centre (fcx, fcy) by `grow` screen units. */
  private def eaglePts(spread: Float, sweep: Float, grow: Float, fcx: Float, fcy: Float): Unit = {
    var o = 0
    var side = 0
    while (side < 2) {
      var i = if (side == 0) 0 else EAGLE_M - 2
      while (if (side == 0) i < EAGLE_M else i >= 1) {
        val wing = i >= 3 && i <= 13
        val lx = EAGLE_HALF(i * 2) - (if (wing) sweep * EAGLE_HALF(i * 2 + 1) * 0.5f else 0f)
        val ly = EAGLE_HALF(i * 2 + 1) * (if (wing) spread else 1f) * (if (side == 0) 1f else -1f)
        var x = ex(lx, ly); var y = ey(lx, ly)
        if (grow != 0f) {
          val dx = x - fcx; val dy = y - fcy
          val l = Math.max(1e-3f, Math.sqrt(dx * dx + dy * dy).toFloat)
          x += dx / l * grow; y += dy / l * grow
        }
        _eX(o) = x; _eY(o) = y; o += 1
        i += (if (side == 0) 1 else -1)
      }
      side += 1
    }
  }

  private def eaglePart(sb: ShapeBatch, local: Array[Float], r: Float, g: Float, b: Float, a: Float): Unit = {
    val n = local.length / 2
    var i = 0
    while (i < n) { _wx(i) = ex(local(i * 2), local(i * 2 + 1)); _wy(i) = ey(local(i * 2), local(i * 2 + 1)); i += 1 }
    sb.fillPolygon(_wx, _wy, n, r, g, b, a)
  }

  // The Raptor's wind: a golden cream, inked a warm brown
  private final val RP_IR = 0.32f; private final val RP_IG = 0.2f; private final val RP_IB = 0.06f

  /**
   * The Raptor's gust: a bald eagle diving at the head of a blast of its golden wind, beak first on the hitbox,
   * its wings beating — brown, golden over its coverts, its primaries splayed, its head and tail white, its beak yellow,
   * inked as one — and its wind behind it, where the gust strikes: a fat curl rolling out off each wingtip.
   */
  private[projectiles] def drawSpiritEagle(proj: Projectile, sx: Float, sy: Float, sb: ShapeBatch, tick: Int): Unit = {
    val phase = (tick + proj.id * 59) * 0.35
    computeAllDynamics(proj, 1f, 0.92f, 0.7f, phase)
    val a = dynAlpha
    val ds = Math.min(dynScale, 1.3f)
    screenDir(proj)
    val ndx = _sdx; val ndy = _sdy
    val s = 15.5f * ds
    val flap = Math.sin(phase * 0.75).toFloat
    val spread = 0.88f + 0.16f * flap
    val sweep = 0.16f * (1f - flap)
    _eox = sx - ndx * 1.56f * s; _eoy = sy - ndy * 1.56f * s
    _efx = ndx * s; _efy = ndy * s
    _eqx = -ndy * s * 0.82f; _eqy = ndx * s * 0.82f

    // Its wind, behind it: a fat curl rolling out off each wingtip
    curlFrame(sx, sy, ndx, ndy)
    val wy = 1.75f * s * 0.82f * spread
    val roll = 1f + 0.1f * Math.sin(phase * 1.1).toFloat
    var pass = 0
    while (pass < 2) {
      val r = if (pass == 0) RP_IR else 1f
      val g = if (pass == 0) RP_IG else 0.93f
      val b = if (pass == 0) RP_IB else 0.74f
      curl(sb, pass, -2.7f * s, wy * 0.72f, 6.4f * ds * roll, 30f * ds, 4.6f * ds, 0f, 1.3f, r, g, b, 0.95f * a, 1f)
      curl(sb, pass, -2.7f * s, -wy * 0.72f, 6.4f * ds * (2f - roll), 30f * ds, 4.6f * ds, 0f, 1.3f, r, g, b, 0.95f * a, -1f)
      pass += 1
    }

    // The eagle: inked as one, its brown lit toward the light and darkening to its primaries
    val fcx = ex(-0.2f, 0f); val fcy = ey(-0.2f, 0f)
    eaglePts(spread, sweep, 2.1f, fcx, fcy)
    sb.fillFan(fcx, fcy, _eX, _eY, EAGLE_N, 0.14f, 0.07f, 0.02f, 0.96f * a)
    eaglePts(spread, sweep, 0f, fcx, fcy)
    // its flight feathers brown, its coverts a golden brown over the middle of it, flat cel tones
    sb.fillFan(fcx, fcy, _eX, _eY, EAGLE_N, 0.42f, 0.26f, 0.12f, a)
    var i = 0
    while (i < EAGLE_N) { _eX(i) = fcx + (_eX(i) - fcx) * 0.6f; _eY(i) = fcy + (_eY(i) - fcy) * 0.6f; i += 1 }
    sb.fillFan(fcx, fcy, _eX, _eY, EAGLE_N, 0.7f, 0.5f, 0.26f, a)
    eaglePart(sb, EAGLE_TAIL, 1f, 0.99f, 0.95f, a)
    eaglePart(sb, EAGLE_HEAD, 1f, 1f, 0.97f, a)
    eaglePart(sb, EAGLE_BEAK, 1f, 0.78f, 0.12f, a)
  }
}
