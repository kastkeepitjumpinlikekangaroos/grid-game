package com.gridgame.client.render.projectiles

import com.gridgame.common.model.Projectile
import com.gridgame.client.gl.ShapeBatch
import ProjectileKit._
import Glyphs._
import Shafts.{fillFat, glint}

/**
 * Guns and machines, drawn as whoever fired them: the Soldier's rifle round, its tip painted red, on its
 * red tracer; the Pirate's musket ball in a billow of black powder smoke, its wadding still burning; the
 * Pilot's twin brass rounds on yellow tracers, and the strafing run he calls in as a biplane low over the
 * ground, guns flashing, his scarf streaming; the Cyborg's and the Mech Pilot's steel slug with its band of
 * cyan light; the Spaceman's ray-gun zap, rings rippling back off it; the Mech Pilot's fist, fired off its arm
 * on a roaring rocket; the Graviton's own cubes, tumbling round the singularity that holds them.
 *
 * Everything here is inked as the shafts are, its ink filled behind it (`Shafts.fillFat`), in a dark version
 * of its own colour.
 */
private[render] object Arsenal {

  // ── Rounds ──
  // A round's jacket, nose at the frame's origin, rounded; the shade along its underside, the light along its
  // top; its tip, its base, and the steel slug's band of light
  private val JACKET = Array(0.7f, 0f, 0.4f, -1.0f, -0.4f, -1.8f, -1.6f, -2.35f, -3.0f, -2.55f, -9f, -2.55f,
    -9f, 2.55f, -3.0f, 2.55f, -1.6f, 2.35f, -0.4f, 1.8f, 0.4f, 1.0f)
  private val JACKET_SHADE = Array(0.46f, 0.8f, -0.4f, 1.8f, -1.6f, 2.35f, -3.0f, 2.55f, -9f, 2.55f, -9f, 0.8f)
  private val JACKET_TOP = Array(0.7f, 0f, 0.4f, -1.0f, -0.4f, -1.8f, -1.6f, -2.35f, -3.0f, -2.55f, -9f, -2.55f,
    -9f, 0.8f, 0.46f, 0.8f)
  private val JACKET_LIT = Array(-8.4f, -2.1f, -2.7f, -2.1f, -1.2f, -1.55f, -8.4f, -1.2f)
  private val TIP = Array(0.7f, 0f, 0.4f, -1.0f, -0.4f, -1.8f, -0.9f, -2.05f, -0.9f, 2.05f, -0.4f, 1.8f, 0.4f, 1.0f)
  private val BASE = Array(-9f, -2.55f, -7.8f, -2.55f, -7.8f, 2.55f, -9f, 2.55f)
  private val GROOVE = Array(-5.9f, -2.55f, -5.4f, -2.55f, -5.4f, 2.55f, -5.9f, 2.55f)
  private val BAND = Array(-4.4f, -2.62f, -3.2f, -2.62f, -3.2f, 2.62f, -4.4f, 2.62f)
  final val TIP_NONE = 0
  final val TIP_RED = 1    // a tracer round's painted tip: the Soldier's
  final val TIP_BAND = 2   // a band of cyan light round its waist: the Cyborg's and the Mech Pilot's

  /**
   * A round point first at the frame's origin: a jacketed bullet in (jr, jg, jb) with a rounded nose, inked,
   * its underside in shade and its top lit, a groove round its waist and a darker base, a glint sweeping
   * round it as it spins; its tracer streaming back `len` from its base in (r, g, b), white-hot and flickering
   * where it leaves the base, inked; speed lines either side of it; and the air it parts peeling back off its
   * nose. `tip`: [[TIP_RED]], [[TIP_BAND]] or none.
   */
  private def tracerRound(sb: ShapeBatch, tick: Int, id: Int, len: Float, w: Float,
                          r: Float, g: Float, b: Float, a: Float,
                          jr: Float, jg: Float, jb: Float, tip: Int, ink: Float): Unit = {
    // The tracer: ink, its colour, its white-hot core, each a stroke narrowing back to a hair
    _pvX(0) = fx(-8.4f, 0f); _pvY(0) = fy(-8.4f, 0f)
    _pvX(1) = fx(-9f - len, 0f); _pvY(1) = fy(-9f - len, 0f)
    sb.strokePolylineTapered(_pvX, _pvY, 2, w * 1.5f, 1.2f, r * 0.3f, g * 0.12f, b * 0.14f, 0.9f * a, 0f)
    sb.strokePolylineTapered(_pvX, _pvY, 2, w, 0.4f, r, g, b, a, 0f)
    _pvX(1) = fx(-9f - len * 0.5f, 0f); _pvY(1) = fy(-9f - len * 0.5f, 0f)
    sb.strokePolylineTapered(_pvX, _pvY, 2, w * 0.5f, 0.2f, 1f, 0.98f, 0.82f, a, 0f)
    // where it leaves the base, hot and flickering
    val fl = 0.75f + 0.25f * hash01(id, tick / 2)
    glint(sb, fx(-9.4f, 0f), fy(-9.4f, 0f), w * 1.1f * fl, 1f, 0.94f, 0.7f, a)
    // speed lines either side of it
    var sd = -1f
    while (sd <= 1f) {
      val t = loop(tick, 0.11, (sd + 1f) * 0.27 + id * 0.19)
      _pvX(0) = fx(-11f - t * len * 0.4f, sd * 4.4f); _pvY(0) = fy(-11f - t * len * 0.4f, sd * 4.4f)
      _pvX(1) = fx(-11f - t * len * 0.4f - len * 0.45f, sd * 4.4f); _pvY(1) = fy(-11f - t * len * 0.4f - len * 0.45f, sd * 4.4f)
      sb.strokePolylineTapered(_pvX, _pvY, 2, 1.3f, 0.3f, 1f, 1f, 1f, 0.7f * (1f - t) * a, 0f)
      sd += 2f
    }
    // The air off its nose
    sd = -1f
    while (sd <= 1f) {
      _pvX(0) = fx(1.1f, 0f); _pvY(0) = fy(1.1f, 0f)
      _pvX(1) = fx(-2.6f, sd * 4.1f); _pvY(1) = fy(-2.6f, sd * 4.1f)
      _pvX(2) = fx(-7.6f, sd * 5.9f); _pvY(2) = fy(-7.6f, sd * 5.9f)
      sb.strokePolylineTapered(_pvX, _pvY, 3, 2.3f, 0.5f, 1f, 1f, 1f, 0.9f * a, 0f)
      sd += 2f
    }
    // The round: inked, its jacket, shade, tip or band, base, groove, light, a glint sweeping round it
    var n = pts(JACKET)
    fillFat(sb, _gx, _gy, n, ink, jr * 0.16f, jg * 0.1f, jb * 0.1f, a)
    n = pts(JACKET_TOP); sb.fillPolygon(_gx, _gy, n, jr, jg, jb, a)
    n = pts(JACKET_SHADE); sb.fillPolygon(_gx, _gy, n, jr * 0.68f, jg * 0.6f, jb * 0.56f, a)
    if (tip == TIP_RED) {
      n = pts(TIP); sb.fillPolygon(_gx, _gy, n, 0.92f, 0.16f, 0.12f, a)
    }
    n = pts(BASE); sb.fillPolygon(_gx, _gy, n, jr * 0.46f, jg * 0.4f, jb * 0.38f, a)
    n = pts(GROOVE); sb.fillPolygon(_gx, _gy, n, jr * 0.4f, jg * 0.34f, jb * 0.32f, a)
    n = pts(JACKET_LIT); sb.fillPolygon(_gx, _gy, n, mix(jr, 1f, 0.6f), mix(jg, 1f, 0.6f), mix(jb, 1f, 0.6f), a)
    if (tip == TIP_BAND) {
      val pu = 0.7f + 0.3f * Math.sin(tick * 0.4 + id).toFloat
      n = pts(BAND)
      fillFat(sb, _gx, _gy, n, 0.9f, 0.1f, 0.4f, 0.7f, a)
      sb.fillPolygon(_gx, _gy, n, mix(0.3f, 0.85f, pu), mix(0.85f, 1f, pu), 1f, a)
    }
    // the glint sweeps over it from its top to its foot as it turns
    val st = loop(tick, 0.14, id * 0.37)
    val gy = -2.2f + st * 4.4f
    _polyXs4(0) = fx(-7.2f, gy - 0.7f); _polyYs4(0) = fy(-7.2f, gy - 0.7f)
    _polyXs4(1) = fx(-5.9f, gy - 0.7f); _polyYs4(1) = fy(-5.9f, gy - 0.7f)
    _polyXs4(2) = fx(-6.6f, gy + 0.7f); _polyYs4(2) = fy(-6.6f, gy + 0.7f)
    _polyXs4(3) = fx(-7.9f, gy + 0.7f); _polyYs4(3) = fy(-7.9f, gy + 0.7f)
    sb.fillPolygon(_polyXs4, _polyYs4, 4, 1f, 1f, 1f, 0.8f * Math.sin(st * Math.PI).toFloat * a)
    gDot(sb, -0.2f, -1.05f, 0.7f, 0.5f, 1f, 1f, 1f, 0.95f * a, 6)
  }

  /**
   * The Soldier's rifle round: a copper-jacketed bullet, its tip painted a tracer round's red, spinning, on a
   * long red tracer white-hot where it leaves it, the shock it pushes through the air peeling back off its
   * nose.
   */
  private[projectiles] def drawRifleTracer(proj: Projectile, sx: Float, sy: Float, sb: ShapeBatch, tick: Int): Unit = {
    val phase = (tick + proj.id * 31) * 0.4
    computeAllDynamics(proj, 1f, 0.3f, 0.15f, phase)
    val a = dynAlpha
    val ds = Math.min(dynScale, 1.3f)
    screenDir(proj)
    headingFrame(sx, sy, _sdx, _sdy, 2.2f * ds)
    tracerRound(sb, tick, proj.id, 36f, 4.2f, 1f, 0.26f, 0.14f, a, 0.94f, 0.60f, 0.30f, TIP_RED, 1.7f)
    drawChargeCrackle(sx, sy, 16f * ds, 1f, 0.3f, 0.15f, a, sb, phase, proj.chargeLevel)
  }

  /**
   * The Cyborg's and the Mech Pilot's round: a steel slug with a band of cyan light round its waist, beating,
   * on a cold blue tracer.
   */
  private[projectiles] def drawSteelRound(proj: Projectile, sx: Float, sy: Float, sb: ShapeBatch, tick: Int): Unit = {
    val phase = (tick + proj.id * 31) * 0.4
    computeAllDynamics(proj, 0.4f, 0.8f, 1f, phase)
    val a = dynAlpha
    val ds = Math.min(dynScale, 1.3f)
    screenDir(proj)
    headingFrame(sx, sy, _sdx, _sdy, 2.0f * ds)
    tracerRound(sb, tick, proj.id, 32f, 4f, 0.30f, 0.76f, 1f, a, 0.78f, 0.82f, 0.90f, TIP_BAND, 1.6f)
    drawChargeCrackle(sx, sy, 16f * ds, 0.4f, 0.8f, 1f, a, sb, phase, proj.chargeLevel)
  }

  /**
   * The Pilot's guns: a pair of brass rounds side by side off his twin guns, a step apart, on yellow tracers.
   */
  private[projectiles] def drawTwinTracers(proj: Projectile, sx: Float, sy: Float, sb: ShapeBatch, tick: Int): Unit = {
    val phase = (tick + proj.id * 31) * 0.4
    computeAllDynamics(proj, 1f, 0.8f, 0.2f, phase)
    val a = dynAlpha
    val ds = Math.min(dynScale, 1.3f)
    screenDir(proj)
    val ndx = _sdx; val ndy = _sdy
    val px = -ndy; val py = ndx
    val k = 1.75f * ds

    var g = -1f
    while (g <= 1f) {
      val lead = if (g < 0f) 0f else -4f
      headingFrame(sx + px * g * 7.4f * ds + ndx * lead * k, sy + py * g * 7.4f * ds + ndy * lead * k, ndx, ndy, k)
      tracerRound(sb, tick, proj.id + (if (g < 0f) 0 else 5), 38f, 3.8f, 1f, 0.84f, 0.2f, a, 1f, 0.80f, 0.34f, TIP_NONE, 1.5f)
      g += 2f
    }
  }

  // ── The Pirate ──
  /**
   * The Pirate's flintlock: a ball of black iron, inked and shining, a flame of its wadding still burning
   * behind it, a billow of black powder smoke after it (puffs inked and lit, swelling and drifting up as they
   * fall behind) and sparks of the burning powder spitting off it.
   */
  private[projectiles] def drawMusketBall(proj: Projectile, sx: Float, sy: Float, sb: ShapeBatch, tick: Int): Unit = {
    val phase = (tick + proj.id * 31) * 0.4
    computeAllDynamics(proj, 0.5f, 0.5f, 0.5f, phase)
    val a = dynAlpha
    val ds = Math.min(dynScale, 1.3f)
    screenDir(proj)
    val ndx = _sdx; val ndy = _sdy
    val px = -ndy; val py = ndx
    val R = 6.4f * ds
    val id = proj.id

    sb.fillOval(sx, sy + 11f * ds, R * 1.1f, R * 0.4f, 0f, 0f, 0f, 0.2f * a, 9)
    // Powder smoke billowing after it, puffs swelling and drifting up as they fall behind
    var p = 3
    while (p >= 0) {
      val t = loop(tick, 0.035, p / 4.0 + id * 0.13)
      val lat = hash2(id + 3, p) * (2f + 7f * t) * ds
      val back = R + 7f * ds + t * 42f * ds
      val qx = sx - ndx * back + px * lat
      val qy = sy - ndy * back + py * lat - t * 9f * ds
      val qr = (5f + t * 9f) * ds
      val qa = (1f - t * t * t) * a
      val n = lumpPts(qx, qy, qr, qr * 0.86f, 12, t * 2f + p, id + p, 0.07f)
      sb.fillFanShaded(qx - qr * 0.3f, qy - qr * 0.35f, _gx, _gy, n, 0.62f, 0.96f, 0.96f, 0.98f, qa,
        0.70f, 0.70f, 0.74f, qa, 0.32f, 0.32f, 0.36f, qa)
      p -= 1
    }
    // Its wadding, still burning behind it
    tailDir(ndx, ndy)
    val fl = 0.85f + 0.15f * Math.sin(phase * 4.1).toFloat
    var n = teardropPts(sx - ndx * R * 0.5f, sy - ndy * R * 0.5f, R * 0.9f, _tdx, _tdy, R * 2.4f * fl, R * 2.4f, 0f,
      R * 0.2f, phase * 2, false)
    sb.fillRibbon(_gx, _gy, n, 1f, 0.42f, 0.10f, 0.9f * a)
    n = teardropPts(sx - ndx * R * 0.5f, sy - ndy * R * 0.5f, R * 0.6f, _tdx, _tdy, R * 1.5f * fl, R * 2.4f, 0f,
      R * 0.2f, phase * 2, false)
    sb.fillRibbon(_gx, _gy, n, 1f, 0.86f, 0.30f, a)
    // Sparks of the powder spitting off it
    var s = 0
    while (s < 3) {
      val t = loop(tick, 0.11, s / 3.0 + id * 0.29)
      val ang = Math.atan2(-ndy, -ndx) + hash2(id + s, (tick + s * 3) / 6) * 1.2
      val d = R + t * 16f * ds
      glint(sb, sx + Math.cos(ang).toFloat * d, sy + Math.sin(ang).toFloat * d, 4.2f * ds * (1f - t) + 0.5f,
        1f, 0.78f, 0.3f, (1f - t) * a)
      s += 1
    }
    // The ball: ink, iron lit from the upper left, a hard shine
    n = lumpPts(sx, sy, R + 1.8f, R + 1.8f, 14, 0f, 0, 0f)
    sb.fillFan(sx, sy, _gx, _gy, n, 0.04f, 0.04f, 0.05f, a)
    n = lumpPts(sx, sy, R, R, 14, 0f, 0, 0f)
    sb.fillFanShaded(sx - R * 0.35f, sy - R * 0.35f, _gx, _gy, n, 0.5f, 0.62f, 0.64f, 0.72f, a,
      0.28f, 0.29f, 0.34f, a, 0.12f, 0.12f, 0.15f, a)
    sb.fillOval(sx - R * 0.4f, sy - R * 0.42f, R * 0.3f, R * 0.22f, 1f, 1f, 1f, 0.95f * a, 7)
    // and the glow of the shot on its trailing side
    sb.fillOval(sx + ndx * R * 0.35f + R * 0.3f, sy + ndy * R * 0.35f + R * 0.42f, R * 0.22f, R * 0.14f, 1f, 0.6f, 0.3f, 0.7f * a, 6)
  }

  private var _tdx = 0f; private var _tdy = 0f
  /** The way back along (ndx, ndy), lifted a little up the screen, normalised: a tail that rises. */
  private def tailDir(ndx: Float, ndy: Float): Unit = {
    val x = -ndx; val y = -ndy - 0.25f
    val l = Math.sqrt(x * x + y * y).toFloat
    if (l < 1e-3f) { _tdx = 0f; _tdy = -1f } else { _tdx = x / l; _tdy = y / l }
  }

  // ── The Pilot's biplane ──
  private val FUSELAGE = Array(-11f, -1f, -4f, -2.4f, 5f, -2.6f, 8.2f, -1.7f, 8.2f, 1.7f, 5f, 2.6f, -4f, 2.4f, -11f, 1f)
  private val FUSE_LIT = Array(-10f, -0.9f, -4f, -2.1f, 5f, -2.3f, 7.8f, -1.4f, 7.8f, -0.5f, -10f, -0.3f)
  private val WING_TOP = Array(0.6f, -12.5f, 5f, -12.5f, 5f, 12.5f, 0.6f, 12.5f)
  private val WING_EDGE = Array(3.6f, -12.4f, 5f, -12.4f, 5f, 12.4f, 3.6f, 12.4f)
  private val WING_LOW = Array(-1.4f, -10.5f, 2.4f, -10.5f, 2.4f, 10.5f, -1.4f, 10.5f)
  private val TAILPLANE = Array(-11.4f, -4.8f, -8f, -4.3f, -8f, 4.3f, -11.4f, 4.8f)
  private val FIN = Array(-11.6f, -0.5f, -8.4f, -0.5f, -9.4f, 0.5f, -11.8f, 0.5f)
  private final val PLANE_ALT = 14f

  /**
   * The Pilot's strafing run: a red biplane, nose first and low over the ground, inked, its wings lit along
   * their leading edges, roundels on them, its guns flashing, his white scarf streaming from the cockpit, its
   * propeller a blur, banking as it goes; its shadow racing over the ground under it — where it strikes — and
   * contrails off its wingtips.
   */
  private[projectiles] def drawBiplane(proj: Projectile, sx: Float, sy: Float, sb: ShapeBatch, tick: Int): Unit = {
    val phase = (tick + proj.id * 37) * 0.35
    computeAllDynamics(proj, 0.85f, 0.25f, 0.2f, phase)
    val a = dynAlpha
    val ds = Math.min(dynScale, 1.3f)
    screenDir(proj)
    val ndx = _sdx; val ndy = _sdy
    val k = 1.4f * ds
    val bank = 0.82f + 0.18f * Math.cos(phase * 0.7).toFloat
    val alt = PLANE_ALT * ds + Math.sin(phase * 0.5).toFloat * 1.5f * ds
    val iw = 1.7f

    // Its shadow, on the ground where it strikes
    headingFrame(sx, sy, ndx, ndy, k)
    sb.fillOvalSoft(sx, sy + 1f, 15f * k, 7f * k, 0f, 0f, 0f, 0.36f * a, 0f, 9)
    var n = pts(FUSELAGE); sb.fillPolygon(_gx, _gy, n, 0f, 0f, 0f, 0.26f * a)
    n = pts(WING_TOP); sb.fillPolygon(_gx, _gy, n, 0f, 0f, 0f, 0.26f * a)
    // The plane, above it
    val cx = sx; val cy = sy - alt
    headingFrame(cx, cy, ndx, ndy, k)
    // Contrails off its wingtips
    var side = -1f
    while (side <= 1f) {
      _pvX(0) = fx(2f, side * 12.5f * bank); _pvY(0) = fy(2f, side * 12.5f * bank)
      _pvX(1) = fx(-34f, side * 12f * bank); _pvY(1) = fy(-34f, side * 12f * bank)
      sb.strokePolylineTapered(_pvX, _pvY, 2, 2.6f * ds, 0.5f, 1f, 1f, 1f, 0.7f * a, 0f)
      side += 2f
    }
    // His scarf, streaming back from the cockpit
    var i = 0
    while (i < 5) {
      val t = i / 4f
      val sw = Math.sin(tick * 0.5 - t * 3.6 + proj.id).toFloat * 1.6f * t
      _pvX(i) = fx(-3.4f - t * 13f, 1.2f + t * 1.5f + sw); _pvY(i) = fy(-3.4f - t * 13f, 1.2f + t * 1.5f + sw)
      i += 1
    }
    sb.strokePolylineTapered(_pvX, _pvY, 5, 2.8f * k, 1.4f * k, 0.14f, 0.1f, 0.12f, a, a)
    sb.strokePolylineTapered(_pvX, _pvY, 5, 1.8f * k, 0.6f * k, 0.98f, 0.97f, 0.94f, a, a)
    val ir = 0.12f; val ig = 0.05f; val ib = 0.04f
    // The lower wing, behind and in shadow, then the tailplane and fuselage, then the upper wing
    n = pts(WING_LOW); bankPts(n, bank, cx, cy)
    fillFat(sb, _gx, _gy, n, iw, ir, ig, ib, a)
    sb.fillPolygon(_gx, _gy, n, 0.55f, 0.13f, 0.11f, a)
    n = pts(TAILPLANE); fillFat(sb, _gx, _gy, n, iw, ir, ig, ib, a)
    sb.fillPolygon(_gx, _gy, n, 0.78f, 0.2f, 0.17f, a)
    n = pts(FUSELAGE); fillFat(sb, _gx, _gy, n, iw, ir, ig, ib, a)
    sb.fillPolygon(_gx, _gy, n, 0.80f, 0.20f, 0.16f, a)
    n = pts(FUSE_LIT); sb.fillPolygon(_gx, _gy, n, 0.96f, 0.36f, 0.28f, a)
    n = pts(FIN); sb.fillPolygon(_gx, _gy, n, 0.98f, 0.92f, 0.78f, a)
    n = pts(WING_TOP); bankPts(n, bank, cx, cy)
    fillFat(sb, _gx, _gy, n, iw, ir, ig, ib, a)
    sb.fillPolygon(_gx, _gy, n, 0.88f, 0.25f, 0.20f, a)
    n = pts(WING_EDGE); bankPts(n, bank, cx, cy)
    sb.fillPolygon(_gx, _gy, n, 1f, 0.5f, 0.40f, a)
    // A cream stripe down each wing, the roundels on them, and its guns flashing as it strafes
    val fire = ((tick + proj.id) / 3 & 1) == 0
    side = -1f
    while (side <= 1f) {
      gLine(sb, 0.8f, side * 4f * bank, 4.8f, side * 4f * bank, 1.3f, 0.98f, 0.92f, 0.78f, a)
      val rx = fx(2.8f, side * 9f * bank); val ry = fy(2.8f, side * 9f * bank)
      sb.fillOval(rx, ry, 2.5f * k, 2.5f * k, 0.1f, 0.18f, 0.5f, a, 9)
      sb.fillOval(rx, ry, 1.7f * k, 1.7f * k, 0.98f, 0.95f, 0.9f, a, 9)
      sb.fillOval(rx, ry, 0.8f * k, 0.8f * k, 0.86f, 0.12f, 0.12f, a, 7)
      if (fire) glint(sb, fx(6.2f, side * 3.6f * bank), fy(6.2f, side * 3.6f * bank), 4.4f * k, 1f, 0.9f, 0.4f, a)
      side += 2f
    }
    // The cockpit and the Pilot's cap and goggles in it
    gDot(sb, -2.6f, 0f, 2.2f, 1.8f, 0.1f, 0.08f, 0.1f, a, 9)
    gDot(sb, -2.8f, 0f, 1.4f, 1.3f, 0.52f, 0.34f, 0.18f, a, 8)
    gDot(sb, -2.2f, 0f, 0.5f, 0.9f, 0.6f, 0.9f, 1f, a, 6)
    // The propeller, a blur with its blades flickering round
    val pxp = fx(8.9f, 0f); val pyp = fy(8.9f, 0f)
    sb.fillOvalSoft(pxp, pyp, 6f * k, 6f * k, 0.9f, 0.9f, 0.9f, 0.5f * a, 0.12f * a, 9)
    val pa = tick * 1.7 + proj.id
    val bx = Math.cos(pa).toFloat * 5.6f * k; val by = Math.sin(pa).toFloat * 5.6f * k
    sb.strokeLine(pxp - bx, pyp - by * 0.5f, pxp + bx, pyp + by * 0.5f, 1.6f, 0.25f, 0.2f, 0.18f, 0.85f * a)
    gDot(sb, 9.2f, 0f, 1.2f, 1.2f, 0.95f, 0.82f, 0.3f, a, 6)
  }

  /** Bank the wing in _gx/_gy: draw it in toward the fuselage's line by `bank` across the heading. */
  private def bankPts(n: Int, bank: Float, cx: Float, cy: Float): Unit = {
    // The frame's across axis is (-_fs, _fc); a point's distance along it is scaled by the bank
    val ax = -_fs; val ay = _fc
    var i = 0
    while (i < n) {
      val dx = _gx(i) - cx; val dy = _gy(i) - cy
      val d = dx * ax + dy * ay
      _gx(i) -= ax * d * (1f - bank); _gy(i) -= ay * d * (1f - bank)
      i += 1
    }
  }

  // ── The Spaceman ──
  /**
   * The Spaceman's ray-gun zap, the old space operas' ray: a bolt of cyan plasma, inked, white-hot at its
   * heart, a star glinting at its point (the star on his helmet), rings of energy rippling back off it down a
   * beam fading behind it. It grows with the charge. It was an orb in the player's colour, whatever that was,
   * then a capsule in a haze of corkscrew.
   */
  private[projectiles] def drawRayZap(proj: Projectile, sx: Float, sy: Float, sb: ShapeBatch, tick: Int): Unit = {
    val phase = (tick + proj.id * 37) * 0.3
    computeAllDynamics(proj, 0.3f, 0.9f, 1f, phase)
    val a = dynAlpha
    val ds = dynScale
    screenDir(proj)
    val ndx = _sdx; val ndy = _sdy
    val k = 1.4f * ds
    val hot = _chgBright
    val id = proj.id

    sb.fillOvalSoft(sx - ndx * 8f * k, sy - ndy * 8f * k, 22f * ds * dynGlow, 15f * ds * dynGlow, 0.3f, 0.85f, 1f, 0.28f * a, 0f, 9)
    headingFrame(sx, sy, ndx, ndy, k)
    // The beam it leaves: ink, cyan, its core
    _pvX(0) = fx(-8f, 0f); _pvY(0) = fy(-8f, 0f); _pvX(1) = fx(-56f, 0f); _pvY(1) = fy(-56f, 0f)
    sb.strokePolylineTapered(_pvX, _pvY, 2, 6.4f * k, 1.4f, 0.04f, 0.12f, 0.32f, 0.8f * a, 0f)
    sb.strokePolylineTapered(_pvX, _pvY, 2, 4.4f * k, 0.6f, 0.36f, 0.88f, 1f, 0.9f * a, 0f)
    sb.strokePolylineTapered(_pvX, _pvY, 2, 1.8f * k, 0.2f, 0.9f, 1f, 1f, a, 0f)
    // Rings rippling back down it: ink, then cyan, each turned across the beam
    var r = 0
    while (r < 3) {
      val t = loop(tick, 0.055, r / 3.0 + id * 0.11)
      val lx = -6f - t * 34f
      val ra = (1.6f + t * 1.2f) * k; val rb = (5.8f + t * 3.6f) * k
      val n = rotEllipsePts(fx(lx, 0f), fy(lx, 0f), ndx, ndy, ra, rb, 12)
      val fade = 1f - t * t
      sb.strokePolygon(_gx, _gy, n, 4.4f * (1f - t) + 1.4f, 0.04f, 0.12f, 0.32f, 0.85f * fade * a)
      sb.strokePolygon(_gx, _gy, n, 2.6f * (1f - t) + 0.7f, mix(0.4f, 0.92f, 1f - t), 1f, 1f, fade * a)
      r += 1
    }
    // The bolt: ink, cyan, its white-hot heart
    val bx = fx(-0.6f, 0f); val by = fy(-0.6f, 0f)
    var n = teardropPts(bx, by, 4.4f * k + 1.8f, -ndx, -ndy, 14f * k + 2.4f, 14f * k, 0f, 0f, phase, true)
    sb.fillRibbon(_gx, _gy, n, 0.04f, 0.12f, 0.32f, a)
    n = teardropPts(bx, by, 4.4f * k, -ndx, -ndy, 14f * k, 14f * k, 0f, 0f, phase, true)
    sb.fillRibbon(_gx, _gy, n, 0.30f, 0.82f, 1f, a)
    n = teardropPts(fx(-1f, -0.5f), fy(-1f, -0.5f), 2.8f * k, -ndx, -ndy, 9f * k, 14f * k, 0f, 0f, phase, false)
    sb.fillRibbon(_gx, _gy, n, mix(0.84f, 1f, hot), 1f, 1f, a)
    // The star glinting at its point
    val tw = 0.85f + 0.15f * Math.sin(phase * 2.2).toFloat
    sb.fillStarFlare(fx(0.4f, 0f), fy(0.4f, 0f), 9.5f * k * tw, 2.2f * k, (phase * 0.4).toFloat, 0.75f, 1f, 0.95f, 0.55f, a)
    drawChargeCrackle(sx, sy, 16f * ds, 0.3f, 0.9f, 1f, a, sb, phase, proj.chargeLevel)
  }

  // ── The Mech Pilot ──
  private val FIST = Array(-4f, -7f, 4f, -7.6f, 6f, -5.6f, 6.4f, 5.6f, 4f, 7.6f, -4f, 7f)
  private val FIST_SHADE = Array(-4f, 2.6f, 6.3f, 2.6f, 6.4f, 5.6f, 4f, 7.6f, -4f, 7f)
  private val FIST_LIT = Array(-3.6f, -6.7f, 4f, -7.3f, 5.6f, -5.6f, 5.6f, -3.6f, -3.6f, -3.4f)
  private val THUMB = Array(-2.4f, -9.8f, 3f, -10.2f, 3.8f, -7.2f, -2.4f, -7f)
  private val FOREARM = Array(-13.4f, -4.8f, -4f, -5.2f, -4f, 5.2f, -13.4f, 4.8f)
  private val NOZZLE = Array(-17.2f, -6f, -13.4f, -3.8f, -13.4f, 3.8f, -17.2f, 6f)
  private val CUFF = Array(-7f, -5.4f, -4f, -5.6f, -4f, 5.6f, -7f, 5.4f)
  private val FIST_PARTS = Array(NOZZLE, FOREARM, THUMB, FIST)
  private val KNUCKLES = Array(4.4f, -6.9f, 6.1f, -5.4f, 6.2f, 5.4f, 4.4f, 6.9f)

  /**
   * The Mech Pilot's mech slam: the mech's own fist, fired off its arm — yellow armour lit and shaded, steel
   * knuckles, hazard stripes on its cuff, a power light in its wrist — knuckles first on a roaring rocket, its
   * flame the house fire's (ink, deep orange, gold, white-hot), puffs of inked smoke left behind it.
   */
  private[projectiles] def drawRocketFist(proj: Projectile, sx: Float, sy: Float, sb: ShapeBatch, tick: Int): Unit = {
    val phase = (tick + proj.id * 37) * 0.35
    computeAllDynamics(proj, 1f, 0.75f, 0.15f, phase)
    val a = dynAlpha
    val ds = Math.min(dynScale, 1.3f)
    screenDir(proj)
    val ndx = _sdx; val ndy = _sdy
    val px = -ndy; val py = ndx
    val k = 1.55f * ds
    val bx = sx - ndx * 6.4f * k; val by = sy - ndy * 6.4f * k
    val id = proj.id

    sb.fillOval(sx - ndx * 6f * k, sy + 12f * ds, 14f * ds, 4.4f * ds, 0f, 0f, 0f, 0.2f * a, 9)
    // Smoke behind the flame, inked puffs swelling as they fall behind
    var p = 1
    while (p >= 0) {
      val t = loop(tick, 0.045, p / 2.0 + id * 0.19)
      val lat = hash2(id + 4, p) * 5f * ds
      val back = 30f * k + t * 34f * ds
      val qx = bx - ndx * back + px * lat; val qy = by - ndy * back + py * lat - t * 7f * ds
      val qr = (4.6f + 7f * t) * ds
      val qa = (1f - t * t * t) * 0.9f * a
      val n = lumpPts(qx, qy, qr, qr * 0.88f, 9, t * 2f + p, id + p, 0.07f)
      sb.fillFanShaded(qx - qr * 0.3f, qy - qr * 0.35f, _gx, _gy, n, 0.6f, 0.92f, 0.92f, 0.94f, qa,
        0.64f, 0.64f, 0.68f, qa, 0.32f, 0.3f, 0.32f, qa)
      p -= 1
    }
    headingFrame(bx, by, ndx, ndy, k)
    // The rocket's flame, roaring out of the nozzle: the house fire's tones, a tongue in each
    val flick = 0.85f + 0.15f * Math.sin(phase * 5.3).toFloat
    val fx0 = fx(-17.6f, 0f); val fy0 = fy(-17.6f, 0f)
    val len = 24f * k * flick
    val wave = 1.2f * k
    var n = teardropPts(fx0, fy0, 6.6f * k, -ndx, -ndy, len + 2f, len, 0f, wave, phase * 3, false)
    sb.fillRibbon(_gx, _gy, n, 0.36f, 0.06f, 0.03f, a)
    n = teardropPts(fx0, fy0, 5.6f * k, -ndx, -ndy, len, len, 0f, wave, phase * 3, false)
    sb.fillRibbon(_gx, _gy, n, 0.96f, 0.36f, 0.08f, a)
    n = teardropPts(fx0, fy0, 4f * k, -ndx, -ndy, len * 0.66f, len, 0f, wave, phase * 3, false)
    sb.fillRibbon(_gx, _gy, n, 1f, 0.78f, 0.24f, a)
    n = teardropPts(fx0, fy0, 2.4f * k, -ndx, -ndy, len * 0.34f, len, 0f, wave, phase * 3, false)
    sb.fillRibbon(_gx, _gy, n, 1f, 1f, 0.86f, a)
    // The fist: inked as one, armour yellow, lit and shaded, the forearm steel, the nozzle dark
    val ir = 0.12f; val ig = 0.08f; val ib = 0.03f
    var q = 0
    while (q < FIST_PARTS.length) { n = pts(FIST_PARTS(q)); fillFat(sb, _gx, _gy, n, 1.8f, ir, ig, ib, a); q += 1 }
    n = pts(NOZZLE); sb.fillPolygon(_gx, _gy, n, 0.3f, 0.32f, 0.36f, a)
    gLine(sb, -16.6f, -4.6f, -16.6f, 4.6f, 1f, 1f, 0.6f, 0.2f, a)
    n = pts(FOREARM); sb.fillPolygon(_gx, _gy, n, 0.52f, 0.55f, 0.6f, a)
    gLine(sb, -13f, -3f, -7f, -3.2f, 1.6f, 0.84f, 0.88f, 0.94f, a)
    n = pts(CUFF); sb.fillPolygon(_gx, _gy, n, 0.98f, 0.8f, 0.15f, a)
    var st = 0
    while (st < 3) {
      val y0 = -4.8f + st * 3.6f
      gLine(sb, -6.6f, y0, -4.4f, y0 + 2.2f, 1.1f, 0.08f, 0.06f, 0.04f, a)
      st += 1
    }
    n = pts(THUMB); sb.fillPolygon(_gx, _gy, n, 0.95f, 0.76f, 0.14f, a)
    n = pts(FIST); sb.fillPolygon(_gx, _gy, n, 0.98f, 0.8f, 0.16f, a)
    n = pts(FIST_SHADE); sb.fillPolygon(_gx, _gy, n, 0.82f, 0.58f, 0.08f, a)
    n = pts(FIST_LIT); sb.fillPolygon(_gx, _gy, n, 1f, 0.92f, 0.48f, a)
    // The steel plate on the knuckles, and the fingers' grooves across it
    n = pts(KNUCKLES); sb.fillPolygon(_gx, _gy, n, 0.80f, 0.84f, 0.90f, a)
    gLine(sb, 4.7f, -6.4f, 6.1f, -5.6f, 0.8f, 1f, 1f, 1f, a)
    var f = 0
    while (f < 3) {
      val y = -3.8f + f * 3.8f
      gLine(sb, 1.6f, y, 6.3f, y, 1.1f, 0.30f, 0.18f, 0.04f, a)
      f += 1
    }
    gDot(sb, -1.8f, -5.2f, 2.4f, 0.9f, 1f, 1f, 1f, 0.9f * a, 7)
    // The power light in its wrist, beating
    val pu = 0.7f + 0.3f * Math.sin(phase * 2.4).toFloat
    sb.fillOvalSoft(fx(-9.6f, 0f), fy(-9.6f, 0f), 4f * k * pu, 4f * k * pu, 0.3f, 0.95f, 1f, 0.7f * a, 0f, 9)
    gDot(sb, -9.6f, 0f, 1.1f, 1.1f, 0.8f, 1f, 1f, a, 6)
  }

  // ── The Graviton ──
  private val CUBE_V = Array(-1f, -1f, -1f, 1f, -1f, -1f, 1f, 1f, -1f, -1f, 1f, -1f,
    -1f, -1f, 1f, 1f, -1f, 1f, 1f, 1f, 1f, -1f, 1f, 1f)
  // Faces as four vertex indices each, wound the same way seen from outside
  private val CUBE_F = Array(0, 3, 2, 1, 4, 5, 6, 7, 0, 1, 5, 4, 2, 3, 7, 6, 1, 2, 6, 5, 0, 4, 7, 3)
  private val _cvX = new Array[Float](8)
  private val _cvY = new Array[Float](8)
  private val _cvZ = new Array[Float](8)
  private val _hull = new Array[Int](16)
  private val _ord = new Array[Int](8)
  private val _hx = new Array[Float](8)
  private val _hy = new Array[Float](8)

  /** The outline of the cube's eight corners on screen (their convex hull, Andrew's chain) into _hx/_hy. */
  private def cubeHull(): Int = {
    var i = 0
    while (i < 8) { _ord(i) = i; i += 1 }
    // sort the corners by x, then y (insertion: eight of them)
    i = 1
    while (i < 8) {
      val v = _ord(i); var j = i - 1
      while (j >= 0 && (_cvX(_ord(j)) > _cvX(v) || (_cvX(_ord(j)) == _cvX(v) && _cvY(_ord(j)) > _cvY(v)))) { _ord(j + 1) = _ord(j); j -= 1 }
      _ord(j + 1) = v
      i += 1
    }
    var k = 0
    i = 0
    while (i < 8) {
      val c = _ord(i)
      while (k >= 2 && cross(_hull(k - 2), _hull(k - 1), c) <= 0f) k -= 1
      _hull(k) = c; k += 1
      i += 1
    }
    val lo = k + 1
    i = 6
    while (i >= 0) {
      val c = _ord(i)
      while (k >= lo && cross(_hull(k - 2), _hull(k - 1), c) <= 0f) k -= 1
      _hull(k) = c; k += 1
      i -= 1
    }
    val n = k - 1
    i = 0
    while (i < n) { _hx(i) = _cvX(_hull(i)); _hy(i) = _cvY(_hull(i)); i += 1 }
    n
  }

  @inline private def cross(o: Int, a: Int, b: Int): Float =
    (_cvX(a) - _cvX(o)) * (_cvY(b) - _cvY(o)) - (_cvY(a) - _cvY(o)) * (_cvX(b) - _cvX(o))

  /** A cube of side 2s at (cx, cy) on screen, turned about x by `ax` and about y by `ay`: inked round its
    * outline as one, its faces lit from the upper left (only those facing us are drawn, which on a cube never
    * overlap), a shine on the brightest. */
  private def cube(sb: ShapeBatch, cx: Float, cy: Float, s: Float, ax: Double, ay: Double,
                   r: Float, g: Float, b: Float, a: Float): Unit = {
    val cxr = Math.cos(ax).toFloat; val sxr = Math.sin(ax).toFloat
    val cyr = Math.cos(ay).toFloat; val syr = Math.sin(ay).toFloat
    var v = 0
    while (v < 8) {
      val x0 = CUBE_V(v * 3); val y0 = CUBE_V(v * 3 + 1); val z0 = CUBE_V(v * 3 + 2)
      val y1 = y0 * cxr - z0 * sxr; val z1 = y0 * sxr + z0 * cxr
      val x2 = x0 * cyr + z1 * syr; val z2 = -x0 * syr + z1 * cyr
      _cvX(v) = cx + x2 * s; _cvY(v) = cy + y1 * s; _cvZ(v) = z2
      v += 1
    }
    val hn = cubeHull()
    fillFat(sb, _hx, _hy, hn, 1.5f, r * 0.15f, g * 0.1f, b * 0.22f, a)
    var f = 0
    while (f < 6) {
      val i0 = CUBE_F(f * 4); val i1 = CUBE_F(f * 4 + 1); val i2 = CUBE_F(f * 4 + 2); val i3 = CUBE_F(f * 4 + 3)
      // The face's normal toward us: the screen winding of its corners
      val ex = _cvX(i1) - _cvX(i0); val ey = _cvY(i1) - _cvY(i0)
      val fx2 = _cvX(i2) - _cvX(i0); val fy2 = _cvY(i2) - _cvY(i0)
      val cr = ex * fy2 - ey * fx2
      if (cr < 0f) {
        // Lit by how far up and left it faces (z runs into the screen: a face nearer us is lit a little more)
        val mz = (_cvZ(i0) + _cvZ(i2)) * 0.5f
        val my = (_cvY(i0) + _cvY(i2)) * 0.5f - cy; val mx = (_cvX(i0) + _cvX(i2)) * 0.5f - cx
        val lit = clampF(0.62f + (-mx * 0.4f - my * 0.6f) / (s + 1e-3f) * 0.4f - mz * 0.12f, 0.32f, 1.2f)
        _polyXs4(0) = _cvX(i0); _polyYs4(0) = _cvY(i0)
        _polyXs4(1) = _cvX(i1); _polyYs4(1) = _cvY(i1)
        _polyXs4(2) = _cvX(i2); _polyYs4(2) = _cvY(i2)
        _polyXs4(3) = _cvX(i3); _polyYs4(3) = _cvY(i3)
        sb.fillPolygon(_polyXs4, _polyYs4, 4, Math.min(1f, r * lit), Math.min(1f, g * lit), Math.min(1f, b * lit), a)
        if (lit > 0.95f) {
          // a shine in its upper corner
          val qx = _cvX(i0) + (_cvX(i2) - _cvX(i0)) * 0.3f; val qy = _cvY(i0) + (_cvY(i2) - _cvY(i0)) * 0.3f
          sb.fillOval(qx, qy, s * 0.22f, s * 0.16f, 1f, 1f, 1f, 0.8f * a, 6)
        }
      }
      f += 1
    }
  }

  /**
   * The Graviton's gravity ball: the cubes that float round the Graviton (his pink and his blues), inked,
   * tumbling on their orbits round a pinprick of a singularity — black, ringed in violet light, space bending
   * round it in arcs.
   */
  private[projectiles] def drawGravityCubes(proj: Projectile, sx: Float, sy: Float, sb: ShapeBatch, tick: Int): Unit = {
    val phase = (tick + proj.id * 37) * 0.3
    computeAllDynamics(proj, 0.6f, 0.35f, 0.95f, phase)
    val a = dynAlpha
    val ds = Math.min(dynScale, 1.3f)
    screenDir(proj)
    val ndx = _sdx; val ndy = _sdy
    val orb = 18.5f * ds

    Orbs.cometTail(sb, sx, sy, ndx, ndy, 40f * ds, 16f * ds, 0.55f, 0.35f, 0.95f, 0.3f * a)
    sb.fillOvalSoft(sx, sy, 26f * ds * dynGlow, 22f * ds * dynGlow, 0.55f, 0.3f, 0.95f, 0.28f * a, 0f, 9)
    // Space bending round it
    var arc = 0
    while (arc < 2) {
      val st = (phase * (if (arc == 0) 0.4 else -0.55) + arc * 2.0).toFloat
      sb.strokeArc(sx, sy, (19f + arc * 4f) * ds, (15f + arc * 3f) * ds, st, 2.2f, 2f * ds, 0.8f, 0.64f, 1f, 0.6f * a, 10)
      arc += 1
    }
    // The cubes behind it, the singularity, the cubes in front
    var pass = 0
    while (pass < 2) {
      var c = 0
      while (c < 4) {
        val th = phase * 0.9 + c * (Math.PI / 2)
        val behind = Math.sin(th) < 0
        if (behind == (pass == 0)) {
          val cx = sx + Math.cos(th).toFloat * orb; val cy = sy + Math.sin(th).toFloat * orb * 0.38f - 1f * ds
          val sz = (4.8f + 0.7f * Math.sin(th).toFloat) * ds
          (c: @scala.annotation.switch) match {
            case 0 => cube(sb, cx, cy, sz, phase * 1.1 + c, phase * 1.4 + c * 0.7, 1f, 0.44f, 0.82f, a)
            case 1 => cube(sb, cx, cy, sz, phase * 1.3 + c, phase * 0.9 + c * 0.7, 0.54f, 0.46f, 1f, a)
            case 2 => cube(sb, cx, cy, sz, phase * 0.8 + c, phase * 1.2 + c * 0.7, 0.86f, 0.74f, 1f, a)
            case _ => cube(sb, cx, cy, sz, phase * 1.2 + c, phase * 1.0 + c * 0.7, 0.36f, 0.78f, 1f, a)
          }
        }
        c += 1
      }
      if (pass == 0) {
        // The singularity: black, a violet rim of light, a ring of bent light round it
        sb.fillOval(sx, sy, 9.2f * ds, 9.2f * ds, 0.12f, 0.04f, 0.2f, a, 16)
        sb.fillOval(sx, sy, 7.4f * ds, 7.4f * ds, 0.03f, 0.01f, 0.06f, a, 16)
        sb.strokeOval(sx, sy, 7.4f * ds, 7.4f * ds, 2.4f * ds, 0.8f, 0.5f, 1f, a, 16)
        sb.strokeOval(sx, sy, 11f * ds, 11f * ds, 1.2f * ds, 0.92f, 0.84f, 1f, 0.6f * a, 16)
        sb.fillOval(sx - 2.6f * ds, sy - 2.6f * ds, 1.5f * ds, 1.2f * ds, 0.9f, 0.8f, 1f, 0.85f * a, 7)
      }
      pass += 1
    }
  }
}
