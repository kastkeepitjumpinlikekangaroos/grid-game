package com.gridgame.client.render.projectiles

import com.gridgame.common.model.Projectile
import com.gridgame.client.gl.ShapeBatch
import ProjectileKit._
import Glyphs._

/**
 * The elementalists' shots, drawn as theirs: the Tidecaller's trident of water, the Sandstorm's whirling
 * blade of sand, the Inferno's wheel of fire with its own face in the hub. They were a ring of water on
 * the ground, a sand orb, and an orange fireball with a flower of flame round it; since the sprite quality
 * pass (2026-12-09) each is inked round its whole silhouette, in flat tones lit from the upper left.
 */
private[render] object Elements {

  private val _rx = new Array[Float](48)
  private val _ry = new Array[Float](48)

  // ── The Tidecaller ──
  // Her trident, +x its points, in convex pieces: the middle prong's spear point and its shank, the two
  // side prongs swept out and forward, the fork bowed forward between them, the coral socket on the shaft
  private val TRI_POINT = Array(3.2f, -1.4f, 5.2f, -2.7f, 9.2f, 0f, 5.2f, 2.7f, 3.2f, 1.4f)
  private val TRI_SHANK = Array(-4f, -1.3f, 3.4f, -1.3f, 3.4f, 1.3f, -4f, 1.3f)
  private val TRI_UP = Array(-5.6f, -7.6f, 2.6f, -7.8f, 7.6f, -5.4f, 2.4f, -4.4f, -5.6f, -4.6f)
  private val TRI_LOW = Array(-5.6f, 4.6f, 2.4f, 4.4f, 7.6f, 5.4f, 2.6f, 7.8f, -5.6f, 7.6f)
  private val TRI_FORK = Array(-7.8f, -7.6f, -5f, -8f, -3.2f, -2f, -3.2f, 2f, -5f, 8f, -7.8f, 7.6f)
  private val TRI_SOCKET = Array(-10.2f, -2.2f, -7.6f, -2.2f, -7.6f, 2.2f, -10.2f, 2.2f)
  private val TRI_SHAFT = Array(-19f, -1.3f, -9.6f, -1.6f, -9.6f, 1.6f, -19f, 1.3f)
  private val TRI_PARTS = Array(TRI_SHAFT, TRI_SOCKET, TRI_FORK, TRI_UP, TRI_LOW, TRI_SHANK, TRI_POINT)
  private final val ST_N = 8   // stations along the stream

  /**
   * The Tidecaller's splash: her trident in water, points first on the hitbox — a spear point between two
   * barbed side prongs on a fork bowed forward, inked as one, water-blue lit along the side toward the
   * light, the pearl of her staff glowing in its fork and her coral on its socket — its shaft running back
   * into a curling stream of the water it is made of, inked, lit along one bank and white with foam,
   * drops flung off it and bubbles rising in it, a glint of foam on its point. It grows with the charge.
   */
  private[projectiles] def drawWaterTrident(proj: Projectile, sx: Float, sy: Float, sb: ShapeBatch, tick: Int): Unit = {
    val phase = (tick + proj.id * 37) * 0.35
    computeAllDynamics(proj, 0.3f, 0.62f, 1f, phase)
    val a = dynAlpha
    val ds = dynScale
    screenDir(proj)
    val ndx = _sdx; val ndy = _sdy
    val px = -ndy; val py = ndx
    val id = proj.id
    val k = 1.35f * ds
    val bx = sx - ndx * 9.2f * k; val by = sy - ndy * 9.2f * k
    // The side of the frame toward the light: local +y (across the flight, +p) if this is 1, -y if -1
    val ls = if (px * KEY_LIGHT_X + py * KEY_LIGHT_Y > 0f) 1f else -1f

    sb.fillOvalSoft(bx - ndx * 4f * k, by - ndy * 4f * k, 22f * ds * dynGlow, 16f * ds * dynGlow, 0.3f, 0.6f, 1f, 0.24f * a, 0f, 12)

    // The stream it is made of, from the end of its shaft back: a band wavering and curling, wider toward
    // the trident, inked, lit along one bank and deep along the other, foam along its lit bank
    val sx0 = bx - ndx * 15f * k; val sy0 = by - ndy * 15f * k
    val L = 44f * ds
    var i = 0
    while (i < ST_N) {
      val t = i / (ST_N - 1f)
      val w = Math.sin(phase * 1.8 - t * 4.2).toFloat * 4f * ds * t
      val hw = (4.2f - 3.5f * t) * ds + 0.4f
      val cx = sx0 - ndx * t * L + px * w; val cy = sy0 - ndy * t * L + py * w + t * t * 3f * ds
      _rx(i) = cx + px * hw; _ry(i) = cy + py * hw
      _rx(2 * ST_N - 1 - i) = cx - px * hw; _ry(2 * ST_N - 1 - i) = cy - py * hw
      _pvX(i) = cx; _pvY(i) = cy; _pvW(i) = hw
      i += 1
    }
    // Its ink: the band pushed out across itself by the ink's half width
    i = 0
    while (i < ST_N) {
      val e = 1.3f * Math.min(1f, (ST_N - 1 - i) * 0.4f)
      gx0(i, _pvX(i) + px * (_pvW(i) + e), _pvY(i) + py * (_pvW(i) + e))
      gx0(2 * ST_N - 1 - i, _pvX(i) - px * (_pvW(i) + e), _pvY(i) - py * (_pvW(i) + e))
      i += 1
    }
    sb.fillRibbon(_gx, _gy, 2 * ST_N, 0.04f, 0.14f, 0.36f, 0.95f * a)
    // (its first run is the +p bank, which is the lit one when local +y is: ls > 0)
    if (ls > 0f) sb.fillRibbonGradient(_rx, _ry, 2 * ST_N, 0.58f, 0.88f, 1f, a, 0.14f, 0.38f, 0.82f, a)
    else sb.fillRibbonGradient(_rx, _ry, 2 * ST_N, 0.14f, 0.38f, 0.82f, a, 0.58f, 0.88f, 1f, a)
    // Foam along the lit bank, broken in two
    i = 0
    while (i < 4) {
      val j = if (ls > 0f) i else 2 * ST_N - 1 - i
      _pvX(i) = mix(_rx(j), _pvX(i), 0.35f); _pvY(i) = mix(_ry(j), _pvY(i), 0.35f)
      i += 1
    }
    sb.strokePolylineTapered(_pvX, _pvY, 4, 1.9f * ds, 0.4f, 0.95f, 1f, 1f, a, 0.2f * a)
    // Bubbles rising in the stream
    var b = 0
    while (b < 2) {
      val t = loop(tick, 0.05, b * 0.5 + id * 0.13)
      val lat = hash2(id + 2, b) * 2.4f * ds
      val qx = sx0 - ndx * t * L * 0.7f + px * lat; val qy = sy0 - ndy * t * L * 0.7f + py * lat - t * 4f * ds
      val br = (1.1f + t * 1.2f) * ds
      sb.fillOval(qx, qy, br + 0.8f, br + 0.8f, 0.04f, 0.14f, 0.36f, 0.6f * (1f - t) * a, 8)
      sb.fillOval(qx, qy, br, br, 0.86f, 0.97f, 1f, 0.9f * (1f - t) * a, 8)
      b += 1
    }

    // The trident: inked as one, then water, a lit streak down each prong's lit side
    headingFrame(bx, by, ndx, ndy, k)
    var p = 0
    while (p < TRI_PARTS.length) {
      val n = pts(TRI_PARTS(p))
      Shafts.fillFat(sb, _gx, _gy, n, 1.5f, 0.04f, 0.14f, 0.36f, 0.96f * a)
      p += 1
    }
    p = 0
    while (p < TRI_PARTS.length) {
      val n = pts(TRI_PARTS(p))
      if (p == 1) sb.fillPolygon(_gx, _gy, n, 0.96f, 0.42f, 0.38f, a)
      else sb.fillPolygon(_gx, _gy, n, 0.32f, 0.66f, 0.98f, a)
      p += 1
    }
    // The light down each prong's lit edge, the shade down the other
    gLine(sb, -3.6f, ls * 0.9f, 8f, ls * 0.2f, 1f, 0.72f, 0.94f, 1f, a)
    gLine(sb, -3.6f, -ls * 0.8f, 4f, -ls * 0.8f, 0.8f, 0.14f, 0.38f, 0.82f, a)
    val upLit = ls < 0f
    gLine(sb, -4.6f, -6.6f, 6.2f, -5.6f, 0.9f, if (upLit) 0.72f else 0.14f, if (upLit) 0.94f else 0.38f, if (upLit) 1f else 0.82f, a)
    gLine(sb, -4.6f, 6.6f, 6.2f, 5.6f, 0.9f, if (!upLit) 0.72f else 0.14f, if (!upLit) 0.94f else 0.38f, if (!upLit) 1f else 0.82f, a)
    gLine(sb, -18f, ls * 0.5f, -10.4f, ls * 0.6f, 0.8f, 0.72f, 0.94f, 1f, 0.9f * a)
    gLine(sb, -9.8f, ls * 1.2f, -8f, ls * 1.2f, 0.7f, 1f, 0.78f, 0.74f, a)
    // Her pearl, glowing in its fork
    val pr = 2.5f
    gDot(sb, -5.6f, 0f, pr + 1.2f, pr + 1.2f, 0.04f, 0.14f, 0.36f, a, 12)
    gDot(sb, -5.6f, 0f, pr, pr, 0.82f, 0.96f, 1f, a, 12)
    gDot(sb, -5.6f + KEY_LIGHT_X * 0.9f, KEY_LIGHT_Y * 0.9f, pr * 0.42f, pr * 0.42f, 1f, 1f, 1f, a, 8)
    // Foam glinting on its point
    val tw = 0.6f + 0.4f * Math.sin(phase * 1.7).toFloat
    Shafts.glint(sb, fx(8.6f, 0f), fy(8.6f, 0f), 4.6f * ds * tw, 1f, 1f, 1f, a)
    // Drops flung off its points, falling behind
    var d = 0
    while (d < 3) {
      val t = loop(tick, 0.045, d / 3.0 + id * 0.27)
      val lx = 6f - t * 16f; val ly = (d - 1) * 5.6f
      val qx = fx(lx, ly); val qy = fy(lx, ly) + t * t * 12f * ds
      val dr = (1.9f - 0.8f * t) * ds
      sb.fillOval(qx, qy, dr + 1f, dr * 1.25f + 1f, 0.04f, 0.14f, 0.36f, 0.8f * (1f - t) * a, 7)
      sb.fillOval(qx, qy, dr, dr * 1.25f, 0.62f, 0.9f, 1f, (1f - t) * a, 7)
      d += 1
    }
    drawChargeCrackle(sx, sy, 18f * ds, 0.3f, 0.62f, 1f, a, sb, phase, proj.chargeLevel)
  }

  @inline private def gx0(i: Int, x: Float, y: Float): Unit = { _gx(i) = x; _gy(i) = y }

  // ── The Sandstorm ──
  private final val SB_N = 10
  private val _blade = new Array[Float](SB_N * 4)
  private final val SB_IR = 0.3f; private final val SB_IG = 0.17f; private final val SB_IB = 0.06f

  /**
   * The Sandstorm's sand shot: a crescent of packed sand — the curve of the scimitar he carries — whirling
   * flat over the ground like a thrown boomerang, inked, pale along its cutting edge and deepening to its
   * back, a band of darker grit along it; the gap between its horns filled by the swirl of sand it whirls
   * in, so it spins as a wheel; grains flung off its edge, the sun glinting off it, dust trailing behind.
   */
  private[projectiles] def drawSandBlade(proj: Projectile, sx: Float, sy: Float, sb: ShapeBatch, tick: Int): Unit = {
    val phase = (tick + proj.id * 31) * 0.35
    computeAllDynamics(proj, 0.86f, 0.7f, 0.42f, phase)
    val a = dynAlpha
    val ds = Math.min(dynScale, 1.3f)
    screenDir(proj)
    val ndx = _sdx; val ndy = _sdy
    val px = -ndy; val py = ndx
    val id = proj.id
    val k = 1.75f * ds
    val dir = if (ndx < 0f) -1f else 1f
    val spin = (phase * 1.3).toFloat * dir
    val cx = sx; val cy = sy - 3f * ds
    val sq = 0.78f

    // Its dust trailing behind, and its shadow on the ground
    var p = 0
    while (p < 3) {
      val t = loop(tick, 0.04, p / 3.0 + id * 0.21)
      val lat = hash2(id + 7, p) * 7f * ds
      sb.fillOvalSoft(cx - ndx * (12f + t * 34f) * ds + px * lat, cy - ndy * (12f + t * 34f) * ds + py * lat + 2f * ds,
        (5f + 7f * t) * ds, (3.6f + 4f * t) * ds, 0.82f, 0.68f, 0.45f, 0.5f * (1f - t) * a, 0f, 10)
      p += 1
    }
    sb.fillOvalSoft(sx, sy + 3f * ds, 15f * k, 6f * k, 0.25f, 0.18f, 0.08f, 0.32f * a, 0f, 12)
    // The swirl of sand closing its gap: from its trailing horn back round through the open side
    Slashes.swoosh(sb, cx, cy, spin - 1.75f * dir, 2f * dir, 13.2f * k, 5f * k, sq, 10, 0f,
      0f, 0f, 0f, 0.74f, 0.52f, 0.24f, 0.98f, 0.8f, 0.44f, 0.85f * a, 0.25f)

    // The blade: an outer arc round the middle and an inner one round a point behind it, meeting at its
    // horns. Its ink is the same band pushed out across itself and drawn to a point past each horn.
    frame(cx, cy, spin, k, 1f, sq)
    val inkL = 2.3f / k
    var i = 0
    while (i < SB_N) {
      val u = -1f + 2f * i / (SB_N - 1)
      val phiO = u * 1.75f; val phiI = u * 1.291f
      val ox = Math.cos(phiO).toFloat * 13f; val oy = Math.sin(phiO).toFloat * 13f
      val ix = -6f + Math.cos(phiI).toFloat * 13.31f; val iy = Math.sin(phiI).toFloat * 13.31f
      _blade(i * 2) = ox; _blade(i * 2 + 1) = oy
      _blade((2 * SB_N - 1 - i) * 2) = ix; _blade((2 * SB_N - 1 - i) * 2 + 1) = iy
      // the ink's: out along the band's own across, and at the horns on past them
      if (i == 0 || i == SB_N - 1) {
        val hs = if (i == 0) -1f else 1f
        val hx = ox - 0.713f * inkL * 1.8f; val hy = oy + hs * 0.701f * inkL * 1.8f
        _gx(i) = fx(hx, hy); _gy(i) = fy(hx, hy)
        _gx(2 * SB_N - 1 - i) = _gx(i); _gy(2 * SB_N - 1 - i) = _gy(i)
      } else {
        val ax = ox - ix; val ay = oy - iy
        val al = Math.max(1e-3f, Math.sqrt(ax * ax + ay * ay).toFloat)
        val ex = ax / al * inkL; val ey = ay / al * inkL
        _gx(i) = fx(ox + ex, oy + ey); _gy(i) = fy(ox + ex, oy + ey)
        _gx(2 * SB_N - 1 - i) = fx(ix - ex, iy - ey); _gy(2 * SB_N - 1 - i) = fy(ix - ex, iy - ey)
      }
      i += 1
    }
    sb.fillRibbon(_gx, _gy, 2 * SB_N, SB_IR, SB_IG, SB_IB, 0.97f * a)
    val n = pts(_blade)
    sb.fillRibbonGradient(_gx, _gy, n, 1f, 0.86f, 0.5f, a, 0.76f, 0.5f, 0.2f, a)
    // A band of darker grit along it, nearer its back
    i = 0
    while (i < 7) {
      val u = -0.72f + 1.44f * i / 6f
      val ph = u * 1.55f
      val rr = 10f
      _pvX(i) = fx(-0.8f + Math.cos(ph).toFloat * rr, Math.sin(ph).toFloat * rr)
      _pvY(i) = fy(-0.8f + Math.cos(ph).toFloat * rr, Math.sin(ph).toFloat * rr)
      _pvW(i) = 1.4f * k * (1f - Math.abs(u) * 0.7f); _pvA(i) = 0.9f * a
      i += 1
    }
    sb.strokePolylineVar(_pvX, _pvY, _pvW, _pvA, 7, 0.6f, 0.42f, 0.2f)
    // Its cutting edge lit, and the sun glinting off it as it comes round
    i = 0
    while (i < 7) {
      val u = -0.8f + 1.6f * i / 6f
      val ph = u * 1.75f
      _pvX(i) = fx(Math.cos(ph).toFloat * 12.1f, Math.sin(ph).toFloat * 12.1f)
      _pvY(i) = fy(Math.cos(ph).toFloat * 12.1f, Math.sin(ph).toFloat * 12.1f)
      _pvW(i) = 1.4f * k * (1f - Math.abs(u) * 0.75f); _pvA(i) = a
      i += 1
    }
    sb.strokePolylineVar(_pvX, _pvY, _pvW, _pvA, 7, 1f, 0.97f, 0.84f)
    val gt = Math.sin(phase * 1.3 * 2).toFloat
    if (gt > 0.3f) Shafts.glint(sb, fx(13f, 0f), fy(13f, 0f), (gt - 0.3f) * 9f * ds, 1f, 1f, 0.92f, a)
    // Grains flung off its edge
    var g = 0
    while (g < 5) {
      val t = loop(tick, 0.06, g / 5.0 + id * 0.37)
      val ang = spin + g * 1.26f
      val rr = (13f + t * 12f) * k
      val gx = cx + Math.cos(ang).toFloat * rr - ndx * t * 14f * ds; val gy = cy + Math.sin(ang).toFloat * rr * sq - ndy * t * 14f * ds
      val gs = (1.4f - 0.7f * t) * ds + 0.5f
      val f = (1f - t) * a
      sb.fillRect(gx - gs - 0.7f, gy - gs - 0.7f, (gs + 0.7f) * 2f, (gs + 0.7f) * 2f, SB_IR, SB_IG, SB_IB, 0.85f * f)
      sb.fillRect(gx - gs, gy - gs, gs * 2f, gs * 2f, 0.9f, 0.72f, 0.42f, f)
      g += 1
    }
  }

  // ── The Inferno ──
  private final val WH_N = 20
  private val _oX = new Array[Float](WH_N); private val _oY = new Array[Float](WH_N)
  private val _iX = new Array[Float](WH_N); private val _iY = new Array[Float](WH_N)
  private val _ringX = new Array[Float](2 * (WH_N + 1)); private val _ringY = new Array[Float](2 * (WH_N + 1))
  // The house fire's tones (Orbs' fireball): ink, deep, middle, light
  private final val FI_R = 0.36f; private final val FI_G = 0.06f; private final val FI_B = 0.03f
  private final val F1_R = 0.94f; private final val F1_G = 0.24f; private final val F1_B = 0.05f
  private final val F2_R = 1f; private final val F2_G = 0.52f; private final val F2_B = 0.1f
  private final val F3_R = 1f; private final val F3_G = 0.84f; private final val F3_B = 0.27f

  /** The band between the ring (oX, oY) and the ring (iX, iY) inside it, point for point, as one ribbon. */
  private def ring(sb: ShapeBatch, r0: Float, g0: Float, b0: Float, r1: Float, g1: Float, b1: Float, a: Float): Unit = {
    val m = WH_N + 1
    val nn = 2 * m
    var i = 0
    while (i < m) {
      val k = if (i == WH_N) 0 else i
      _ringX(i) = _oX(k); _ringY(i) = _oY(k); _ringX(nn - 1 - i) = _iX(k); _ringY(nn - 1 - i) = _iY(k)
      i += 1
    }
    sb.fillRibbonGradient(_ringX, _ringY, nn, r0, g0, b0, a, r1, g1, b1, a)
  }

  /** Lay the rings at radii `ro` and `ri` about (cx, cy), squashed `sq` up the screen. */
  private def rings(cx: Float, cy: Float, ro: Float, ri: Float, sq: Float): Unit = {
    var i = 0
    while (i < WH_N) {
      val c = unitC(WH_N, i); val s = unitS(WH_N, i)
      _oX(i) = cx + c * ro; _oY(i) = cy + s * ro * sq
      _iX(i) = cx + c * ri; _iY(i) = cy + s * ri * sq
      i += 1
    }
  }

  private val _hubX = new Array[Float](14); private val _hubY = new Array[Float](14)

  /**
   * The Inferno's inferno blast: a wheel of fire rolling the way it goes, as the wanyūdō's — wreathed in a
   * flame streaming back and up off it, licks of fire off its rim turning with it, longest where they face
   * back; its rim a ring of fire inked inside and out, six dark spokes turning, and in its hub the
   * Inferno's own face, glaring where it rolls under angry brows with its fangs bared. Embers flung off.
   */
  private[projectiles] def drawFireWheel(proj: Projectile, sx: Float, sy: Float, sb: ShapeBatch, tick: Int): Unit = {
    val phase = (tick + proj.id * 31) * 0.35
    computeAllDynamics(proj, 1f, 0.5f, 0.1f, phase)
    val a = dynAlpha
    val ds = Math.min(dynScale, 1.3f)
    screenDir(proj)
    val ndx = _sdx; val ndy = _sdy
    val id = proj.id
    val dir = if (ndx < 0f) -1f else 1f
    val spin = (phase * 0.9).toFloat * dir
    val R = 13.5f * ds
    val cx = sx; val cy = sy - 4f * ds
    val iw = 2.8f
    // Behind it and up: where its fire streams
    val tx0 = -ndx; val ty0 = -ndy - 0.6f
    val tl = Math.sqrt(tx0 * tx0 + ty0 * ty0).toFloat
    val tdx = tx0 / tl; val tdy = ty0 / tl

    sb.fillOvalSoft(sx, sy + 5f * ds, 22f * ds, 8f * ds, 1f, 0.45f, 0.1f, 0.38f * a, 0f, 12)
    sb.fillOvalSoft(cx, cy, 25f * ds * dynGlow, 23f * ds * dynGlow, 1f, 0.5f, 0.1f, 0.26f * a, 0f, 14)
    // Embers flung off it
    var em = 0
    while (em < 4) {
      val t = loop(tick, 0.05, em / 4.0 + id * 0.29)
      val ang = spin + em * 1.57f
      val rr = R + t * 18f * ds
      val ex = cx + Math.cos(ang).toFloat * rr + tdx * t * 16f * ds; val ey = cy + Math.sin(ang).toFloat * rr + tdy * t * 16f * ds
      val es = (2f - t) * ds + 0.5f
      sb.fillOval(ex, ey, es + 1.1f, es + 1.1f, FI_R, FI_G, FI_B, 0.85f * (1f - t) * a, 6)
      sb.fillOval(ex, ey, es, es, 1f, mix(0.9f, 0.4f, t), 0.15f, (1f - t) * a, 6)
      em += 1
    }

    // Its fire: all the ink (the wreath streaming back off it, then the licks off its rim), then the fills
    val L = R * 2.3f
    val ph = phase * 2.1
    var pass = 0
    while (pass < 2) {
      if (pass == 0) inkTear(sb, cx, cy, R * 1.22f, tdx, tdy, L, L, 0f, R * 0.3f, ph, fine = true, iw)
      else {
        var n = teardropPts(cx, cy, R * 1.22f, tdx, tdy, L, L, 0f, R * 0.3f, ph)
        sb.fillRibbon(_gx, _gy, n, F1_R, F1_G, F1_B, a)
        n = teardropPts(cx, cy, R * 1f, tdx, tdy, L * 0.72f, L, 0f, R * 0.3f, ph)
        sb.fillRibbon(_gx, _gy, n, F2_R, F2_G, F2_B, a)
      }
      var f = 0
      while (f < 5) {
        val th = spin + f * (2 * Math.PI / 5)
        val ca = Math.cos(th).toFloat; val sa = Math.sin(th).toFloat
        val back = ca * tdx + sa * tdy
        var ddx = ca * 0.55f + tdx * 0.85f; var ddy = sa * 0.55f + tdy * 0.85f
        val dl = Math.max(1e-3f, Math.sqrt(ddx * ddx + ddy * ddy).toFloat)
        ddx /= dl; ddy /= dl
        val flick = 0.78f + 0.22f * Math.sin(phase * 3.4 + f * 2.3).toFloat
        val len = R * (0.5f + 0.6f * Math.max(0f, back + 0.4f)) * flick
        val rx0 = cx + ca * R * 1.02f; val ry0 = cy + sa * R
        val lr = R * 0.27f
        if (pass == 0) inkTear(sb, rx0, ry0, lr, ddx, ddy, len, len, 0f, 0f, 0.0, fine = false, iw)
        else {
          val n = teardropPts(rx0, ry0, lr, ddx, ddy, len, len, 0f, 0f, 0.0, fine = false)
          sb.fillRibbonGradient(_gx, _gy, n, F3_R, F3_G, F3_B, a, F2_R, F2_G, F2_B, a)
        }
        f += 1
      }
      pass += 1
    }

    // The rim: a ring of fire, inked inside and out, yellow at its rim and orange within
    val ro = R; val ri = R * 0.76f
    rings(cx, cy, ro + iw * 0.6f, ri - iw * 0.6f, 0.96f)
    ring(sb, FI_R, FI_G, FI_B, FI_R, FI_G, FI_B, 0.96f * a)
    rings(cx, cy, ro, ri, 0.96f)
    ring(sb, F2_R, F2_G, F2_B, F3_R, F3_G, F3_B, a)
    // Six spokes turning, dark iron glowing at its edges
    val hr = R * 0.56f
    var sp = 0
    while (sp < 6) {
      val th = spin + sp * (Math.PI / 3)
      val ca = Math.cos(th).toFloat; val sa = Math.sin(th).toFloat
      val qx = -sa; val qy = ca
      val r0 = hr * 0.8f; val r1 = ri + 0.5f
      val w0 = 3f * ds; val w1 = 2.1f * ds
      _polyXs4(0) = cx + ca * r0 + qx * (w0 + 1.4f); _polyYs4(0) = cy + (sa * r0 + qy * (w0 + 1.4f)) * 0.96f
      _polyXs4(1) = cx + ca * r1 + qx * (w1 + 1.4f); _polyYs4(1) = cy + (sa * r1 + qy * (w1 + 1.4f)) * 0.96f
      _polyXs4(2) = cx + ca * r1 - qx * (w1 + 1.4f); _polyYs4(2) = cy + (sa * r1 - qy * (w1 + 1.4f)) * 0.96f
      _polyXs4(3) = cx + ca * r0 - qx * (w0 + 1.4f); _polyYs4(3) = cy + (sa * r0 - qy * (w0 + 1.4f)) * 0.96f
      sb.fillPolygon(_polyXs4, _polyYs4, 4, FI_R, FI_G, FI_B, 0.96f * a)
      _polyXs4(0) = cx + ca * r0 + qx * w0; _polyYs4(0) = cy + (sa * r0 + qy * w0) * 0.96f
      _polyXs4(1) = cx + ca * r1 + qx * w1; _polyYs4(1) = cy + (sa * r1 + qy * w1) * 0.96f
      _polyXs4(2) = cx + ca * r1 - qx * w1; _polyYs4(2) = cy + (sa * r1 - qy * w1) * 0.96f
      _polyXs4(3) = cx + ca * r0 - qx * w0; _polyYs4(3) = cy + (sa * r0 - qy * w0) * 0.96f
      sb.fillPolygon(_polyXs4, _polyYs4, 4, 0.4f, 0.13f, 0.05f, a)
      sp += 1
    }
    // The hub, and the Inferno's own face in it, upright as the wheel turns
    var i = 0
    while (i < 14) {
      _hubX(i) = cx + unitC(14, i) * (hr + iw * 0.5f); _hubY(i) = cy + unitS(14, i) * (hr + iw * 0.5f)
      i += 1
    }
    sb.fillFan(cx, cy, _hubX, _hubY, 14, FI_R, FI_G, FI_B, 0.96f * a)
    i = 0
    while (i < 14) { _hubX(i) = cx + unitC(14, i) * hr; _hubY(i) = cy + unitS(14, i) * hr; i += 1 }
    sb.fillFanShaded(cx + KEY_LIGHT_X * hr * 0.3f, cy + KEY_LIGHT_Y * hr * 0.3f, _hubX, _hubY, 14, 0.5f,
      F3_R, F3_G, F3_B, a, F2_R, F2_G, F2_B, a, 0.98f, 0.36f, 0.06f, a)
    Surges.livingFace(sb, cx, cy + hr * 0.04f, hr * 1.22f, ndx, a, phase)
  }

  /** A teardrop's ink in the fire's ink: a copy fattened by half the ink's width, filled behind it. */
  private def inkTear(sb: ShapeBatch, x: Float, y: Float, r: Float, dx: Float, dy: Float, len: Float, spine: Float,
                      curl: Float, wave: Float, phase: Double, fine: Boolean, w: Float): Unit = {
    val n = teardropPts(x, y, r + w * 0.5f, dx, dy, len + w * 0.6f, spine, curl, wave, phase, fine)
    sb.fillRibbon(_gx, _gy, n, FI_R, FI_G, FI_B, 0.95f * dynAlpha)
  }
}
