package com.gridgame.client.render.projectiles

import com.gridgame.common.model.{Projectile, ProjectileDef}
import com.gridgame.client.gl.ShapeBatch
import ProjectileKit._
import Glyphs.{teardropPts, loop, hash01}

/**
 * What surges along the ground, drawn as whoever set it going: the Tidecaller's breaking wave, the
 * Sandstorm's rolling cloud of dust, the Inferno's living flame, the Scorpion's gob of acid, the
 * Barbarian's fissure splitting the earth. Each of them used to be the same flat crescent in its
 * own colour; since the sprite quality pass (2026-12-09) each is inked round its whole silhouette in
 * flat tones lit from the upper left, as the newer looks are.
 */
private[render] object Surges {
  private val _sx = new Array[Float](40)
  private val _sy = new Array[Float](40)
  private val _inkX = new Array[Float](40)
  private val _inkY = new Array[Float](40)

  /** The ink of a star-shaped outline (xs, ys, n points about (cx, cy)): pushed out from its middle by half
    * the ink's width and fanned behind it, half the vertices of a stroke round it. */
  private def inkFan(sb: ShapeBatch, cx: Float, cy: Float, xs: Array[Float], ys: Array[Float], n: Int, w: Float,
                     r: Float, g: Float, b: Float, a: Float): Unit = {
    val hw = w * 0.5f
    var i = 0
    while (i < n) {
      val ox = xs(i) - cx; val oy = ys(i) - cy
      val k = hw / Math.max(1e-3f, Math.sqrt(ox * ox + oy * oy).toFloat)
      _inkX(i) = xs(i) + ox * k; _inkY(i) = ys(i) + oy * k
      i += 1
    }
    sb.fillFan(cx, cy, _inkX, _inkY, n, r, g, b, a)
  }

  /** A teardrop's ink: a copy of it fattened by half the ink's width all round, filled behind it. */
  private def inkTear(sb: ShapeBatch, x: Float, y: Float, r: Float, dx: Float, dy: Float, len: Float, spine: Float,
                      curl: Float, wave: Float, phase: Double, fine: Boolean, w: Float,
                      ir: Float, ig: Float, ib: Float, a: Float): Unit = {
    val n = teardropPts(x, y, r + w * 0.5f, dx, dy, len + w * 0.6f, spine, curl, wave, phase, fine)
    sb.fillRibbon(Glyphs._gx, Glyphs._gy, n, ir, ig, ib, a)
  }

  /** A little lump of something drawn as three ovals: its ink, its body, its lit top toward the light. */
  @inline private def puff(sb: ShapeBatch, x: Float, y: Float, r: Float, sq: Float, iw: Float,
                           ir: Float, ig: Float, ib: Float, br: Float, bg: Float, bb: Float,
                           lr: Float, lg: Float, lb: Float, a: Float): Unit = {
    if (a <= 0.01f || r < 0.3f) return
    sb.fillOval(x, y, r + iw, r * sq + iw, ir, ig, ib, 0.9f * a, 10)
    sb.fillOval(x, y, r, r * sq, br, bg, bb, a, 10)
    sb.fillOval(x + KEY_LIGHT_X * r * 0.28f, y + KEY_LIGHT_Y * r * sq * 0.32f, r * 0.56f, r * sq * 0.48f, lr, lg, lb, a, 7)
  }

  // ── The Tidecaller ──
  // The wave is a ridge of water: a profile along its path — a long back slope rising to the crest,
  // a steep face in front — swept across its width. WAVE_J points across it, WAVE_K along the
  // profile: its back foot, two up the slope, the crest, halfway down the face, its front foot.
  private final val WAVE_J = 7
  private final val WAVE_K = 6
  private val PROF_X = Array(-1f, -0.62f, -0.28f, 0.04f, 0.09f, 0.11f)  // the slope's in its depth
  private val PROF_Z = Array(0f, 0.42f, 0.78f, 1f, 0.55f, 0f)
  private val _mX = new Array[Float](WAVE_J * WAVE_K)
  private val _mY = new Array[Float](WAVE_J * WAVE_K)
  private val _hJ = new Array[Float](WAVE_J)
  private val _qLx = new Array[Float](WAVE_J); private val _qLy = new Array[Float](WAVE_J)
  private val _rbX = new Array[Float](2 * WAVE_J); private val _rbY = new Array[Float](2 * WAVE_J)
  // Each band of the profile's colour, back foot to front foot: deep at the foot of the slope, glassy toward the
  // crest; under the crest the tube in the lip's shadow, and the face deepening to its foot
  private val BAND_R = Array(0.12f, 0.22f, 0.46f, 0.1f, 0.12f)
  private val BAND_G = Array(0.36f, 0.54f, 0.82f, 0.32f, 0.4f)
  private val BAND_B = Array(0.8f, 0.94f, 1f, 0.74f, 0.84f)

  /** The band of the wave between profile points k and k + 1 across columns j and j + 1: two
    * triangles split along the diagonal inside it. Foreshortened, a band can fold into a dart, and a
    * fan from the wrong corner fills outside it. */
  private def waveQuad(sb: ShapeBatch, j: Int, k: Int, a: Float): Unit = {
    val p0 = j * WAVE_K + k; val p1 = (j + 1) * WAVE_K + k
    _qx(0) = _mX(p0); _qy(0) = _mY(p0)
    _qx(1) = _mX(p1); _qy(1) = _mY(p1)
    _qx(2) = _mX(p1 + 1); _qy(2) = _mY(p1 + 1)
    _qx(3) = _mX(p0 + 1); _qy(3) = _mY(p0 + 1)
    // A dart's notch is the one corner turning against the other three, and the diagonal inside
    // the quad runs from it
    val c0 = turn(3, 0, 1) > 0f; val c1 = turn(0, 1, 2) > 0f; val c2 = turn(1, 2, 3) > 0f; val c3 = turn(2, 3, 0) > 0f
    val pos = (if (c0) 1 else 0) + (if (c1) 1 else 0) + (if (c2) 1 else 0) + (if (c3) 1 else 0)
    val d = if (pos == 3) (if (!c1 || !c3) 1 else 0) else if (pos == 1) (if (c1 || c3) 1 else 0) else 0
    val r = BAND_R(k); val g = BAND_G(k); val b = BAND_B(k)
    tri(sb, d, d + 1, d + 2, r, g, b, a)
    tri(sb, d, d + 2, (d + 3) & 3, r, g, b, a)
  }
  private val _qx = new Array[Float](4)
  private val _qy = new Array[Float](4)

  /** Which way the quad turns at corner `i`, coming from `h` and going on to `j`. */
  @inline private def turn(h: Int, i: Int, j: Int): Float =
    (_qx(i) - _qx(h)) * (_qy(j) - _qy(i)) - (_qy(i) - _qy(h)) * (_qx(j) - _qx(i))

  private def tri(sb: ShapeBatch, i: Int, j: Int, k: Int, r: Float, g: Float, b: Float, a: Float): Unit = {
    _polyXs3(0) = _qx(i); _polyYs3(0) = _qy(i)
    _polyXs3(1) = _qx(j & 3); _polyYs3(1) = _qy(j & 3)
    _polyXs3(2) = _qx(k & 3); _polyYs3(2) = _qy(k & 3)
    sb.fillPolygon(_polyXs3, _polyYs3, 3, r, g, b, a)
  }

  /** An end of the wave: its profile, standing across the flight line, inked. */
  private def waveCap(sb: ShapeBatch, j: Int, a: Float): Unit = {
    var k = 0
    while (k < WAVE_K) { _sx(k) = _mX(j * WAVE_K + k); _sy(k) = _mY(j * WAVE_K + k); k += 1 }
    val cx = (_sx(0) + _sx(WAVE_K - 1)) * 0.5f; val cy = (_sy(0) + _sy(WAVE_K - 1)) * 0.5f * 0.7f + _sy(3) * 0.3f
    sb.strokePolygon(_sx, _sy, WAVE_K, 2.4f, 0.04f, 0.14f, 0.36f, 0.9f * a)
    sb.fillFan(cx, cy, _sx, _sy, WAVE_K, 0.16f, 0.46f, 0.88f, a)
  }

  /**
   * The Tidecaller's tidal wave: a ridge of water rolling across its path, bowed forward in the
   * middle — a long back slope deepening to blue at its foot, a steep face in front — its lip curling
   * over forward off the crest with the tube dark under it, a crest of foam heaped along its top, spray
   * thrown off it and drops falling off the lip, foam where its face meets the ground, and a sheet of
   * water washing along behind it. It rises as it leaves her.
   *
   * It is modelled rather than drawn: the profile swept across its width in the world and
   * projected, its height straight up the screen, and drawn far side first, so it holds its shape
   * at every heading. A wall with no depth, tried first, stood edge-on to a wave crossing the
   * screen and came out a sliver. The lip is a band hung forward and down off the crest, as long as the
   * face is seen: side on it is a hook, from in front a lip over the dark of the tube, and from behind
   * (where the crest hides it) nothing.
   */
  private[projectiles] def drawBreakingWave(proj: Projectile, sx: Float, sy: Float, sb: ShapeBatch, tick: Int): Unit = {
    val phase = (tick + proj.id * 41) * 0.35
    computeAllDynamics(proj, 0.35f, 0.66f, 1f, phase)
    val a = dynAlpha
    val ds = Math.min(dynScale, 1.3f)
    val wl = Math.sqrt(proj.dx * proj.dx + proj.dy * proj.dy).toFloat
    val ux = if (wl > 1e-4f) proj.dx / wl else 1f
    val uy = if (wl > 1e-4f) proj.dy / wl else 0f
    // One world unit along the flight line and across it, on screen
    val ex = (ux - uy) * 20f; val ey = (ux + uy) * 10f
    val qx = (-uy - ux) * 20f; val qy = (-uy + ux) * 10f
    val el = Math.max(1f, Math.sqrt(ex * ex + ey * ey).toFloat)
    val ndx = ex / el; val ndy = ey / el
    val rise = Math.min(1f, 0.3f + _lifePct * 7f)
    val H = 25f * ds * rise
    // As wide as it strikes: its hit radius but for the half a cell a player's body adds (1.3 world
    // units across either side for the 1.8 it struck with as a fan of five; 1.9 for the one great
    // wave it is now)
    val W = (ProjectileDef.get(proj.projectileType).hitRadius - 0.5f) * ds
    val B = 0.5f * ds; val D = 1.2f * ds
    val id = proj.id

    var j = 0
    while (j < WAVE_J) {
      val u = -1f + 2f * j / (WAVE_J - 1)
      val h = H * (1f - 0.55f * u * u) * (1f + 0.06f * Math.sin(phase * 1.3 + u * 3.1).toFloat)
      _hJ(j) = h
      val bx = sx + qx * u * W - ex * u * u * B; val by = sy + qy * u * W - ey * u * u * B
      var k = 0
      while (k < WAVE_K) {
        val x = if (k < 3) PROF_X(k) * D else PROF_X(k) * ds
        _mX(j * WAVE_K + k) = bx + ex * x
        _mY(j * WAVE_K + k) = by + ey * x - PROF_Z(k) * h
        k += 1
      }
      j += 1
    }

    // The sheet of water washing along behind it, with streaks of foam in it
    j = 0
    while (j < WAVE_J) {
      val p = j * WAVE_K
      _sx(j) = _mX(p); _sy(j) = _mY(p)
      _sx(2 * WAVE_J - 1 - j) = _mX(p) - ex * 0.55f * ds; _sy(2 * WAVE_J - 1 - j) = _mY(p) - ey * 0.55f * ds
      j += 1
    }
    sb.fillRibbon(_sx, _sy, 2 * WAVE_J, 0.24f, 0.56f, 0.94f, 0.38f * a)
    var f = 0
    while (f < 3) {
      val t = loop(tick, 0.03, f / 3.0 + id * 0.21)
      val u0 = hash2(id + 9, f) * 0.55f
      val fx0 = sx + qx * u0 * W - ex * (D + 0.1f + t * 0.6f * ds); val fy0 = sy + qy * u0 * W - ey * (D + 0.1f + t * 0.6f * ds)
      _pvX(0) = fx0 + qx * 0.26f * W; _pvY(0) = fy0 + qy * 0.26f * W
      _pvX(1) = fx0 - qx * 0.26f * W; _pvY(1) = fy0 - qy * 0.26f * W
      sb.strokePolylineTapered(_pvX, _pvY, 2, 2.4f * ds, 0.4f, 0.94f, 0.99f, 1f, 0.6f * (1f - t) * a, 0f)
      f += 1
    }

    // The ridge, far side first: the far end, the columns across it from far to near — each from
    // whichever of its slope and its face is further from us — then the near end
    val nearHigh = qy >= 0f
    val farCap = if (nearHigh) 0 else WAVE_J - 1
    waveCap(sb, farCap, a)
    var c = 0
    while (c < WAVE_J - 1) {
      val col = if (nearHigh) c else WAVE_J - 2 - c
      var b = 0
      while (b < WAVE_K - 1) {
        waveQuad(sb, col, if (ndy >= 0f) b else WAVE_K - 2 - b, a)
        b += 1
      }
      c += 1
    }
    waveCap(sb, WAVE_J - 1 - farCap, a)

    // Ink along its feet, foam where its face meets the ground
    j = 0
    while (j < WAVE_J) { _sx(j) = _mX(j * WAVE_K); _sy(j) = _mY(j * WAVE_K); j += 1 }
    sb.strokePolyline(_sx, _sy, WAVE_J, 2.4f, 0.04f, 0.14f, 0.36f, 0.75f * a)
    j = 0
    while (j < WAVE_J) { _sx(j) = _mX(j * WAVE_K + 5); _sy(j) = _mY(j * WAVE_K + 5); j += 1 }
    sb.strokePolyline(_sx, _sy, WAVE_J, 4.6f * ds, 0.04f, 0.14f, 0.36f, 0.8f * a)
    sb.strokePolyline(_sx, _sy, WAVE_J, 2.8f * ds, 0.94f, 0.99f, 1f, a)

    // The crest's ink, and its line of foam
    j = 0
    while (j < WAVE_J) {
      val u = -1f + 2f * j / (WAVE_J - 1)
      _sx(j) = _mX(j * WAVE_K + 3); _sy(j) = _mY(j * WAVE_K + 3)
      _pvW(j) = (2.4f + 2.4f * (1f - u * u)) * ds; _pvA(j) = a
      j += 1
    }
    sb.strokePolyline(_sx, _sy, WAVE_J, 6.4f * ds, 0.04f, 0.14f, 0.36f, 0.85f * a)

    // The lip: curling over forward off the crest and down over the tube, as long as the face is seen (from
    // behind, the crest hides it, and it is nothing). Its tips are where the foam heaps.
    val seen = clampF((ndy + 0.5f) / 0.6f, 0f, 1f)
    val m = WAVE_J
    // Seen from in front the face is short on the screen: the lip hangs less far down it
    val drop = 0.3f * seen * (1f - 0.5f * Math.max(0f, ndy))
    j = 0
    while (j < m) {
      val u = -1f + 2f * j / (WAVE_J - 1)
      val lf = 0.38f * seen * (1f - 0.3f * u * u) * ds
      val cxj = _sx(j); val cyj = _sy(j)
      val tx = cxj + ex * lf; val ty = cyj + ey * lf + _hJ(j) * drop
      _qLx(j) = tx; _qLy(j) = ty
      j += 1
    }
    if (seen > 0.05f) {
      j = 0
      while (j < m) {
        _rbX(j) = _sx(j); _rbY(j) = _sy(j)
        _rbX(2 * m - 1 - j) = _qLx(j); _rbY(2 * m - 1 - j) = _qLy(j)
        j += 1
      }
      // The lip, lit at its root and deepening to its edge, inked along its edge (the crest's ink is its root's)
      sb.fillRibbonGradient(_rbX, _rbY, 2 * m, 0.56f, 0.88f, 1f, a, 0.26f, 0.6f, 0.96f, a)
      sb.strokePolyline(_qLx, _qLy, m, 2.6f, 0.04f, 0.14f, 0.36f, 0.95f * a)
      // Drops falling off the lip
      var d = 0
      while (d < 2) {
        val t = loop(tick, 0.055, d * 0.5 + id * 0.19)
        val jj = 2 + d * 2
        val dx0 = _qLx(jj) + ex * 0.05f * t; val dy0 = _qLy(jj) + t * t * _hJ(jj) * 0.62f
        val dr = (2f - 0.8f * t) * ds
        sb.fillOval(dx0, dy0, dr + 1.2f, dr * 1.2f + 1.2f, 0.04f, 0.14f, 0.36f, 0.9f * (1f - t) * seen * a, 7)
        sb.fillOval(dx0, dy0, dr, dr * 1.2f, 0.8f, 0.95f, 1f, (1f - t) * seen * a, 7)
        d += 1
      }
    }
    sb.strokePolylineVar(_sx, _sy, _pvW, _pvA, WAVE_J, 1f, 1f, 1f)
    // Foam heaped in lumps, bobbing: inked as one (all the ink, then the foam, set up a little off its ink so
    // the ink is its shade underneath), one foaming cap and not a string of beads. Side on it rides the lip's
    // edge, which is what makes the hook; from in front and behind it heaps on the crest
    val side = 1f - Math.abs(ndy)
    var pass = 0
    while (pass < 2) {
      j = 1
      while (j < WAVE_J - 1) {
        val u = -1f + 2f * j / (WAVE_J - 1)
        val bob = 0.5f + 0.5f * Math.sin(phase * 2.2 + j * 1.7).toFloat
        val fr = (3.6f + 1.7f * (1f - u * u) + 0.7f * bob) * ds
        val fx0 = mix(_sx(j), _qLx(j), side); val fy0 = mix(_sy(j), _qLy(j), side) - fr * (0.2f + 0.3f * (1f - seen))
        if (pass == 0) sb.fillOval(fx0, fy0 + fr * 0.06f, fr + 1.5f, fr * 0.84f + 1.7f, 0.04f, 0.14f, 0.36f, 0.95f * a, 12)
        else sb.fillOval(fx0 - fr * 0.06f, fy0 - fr * 0.1f, fr, fr * 0.8f, 1f, 1f, 1f, a, 12)
        j += 1
      }
      pass += 1
    }

    // Spray thrown up off the crest and forward
    var d = 0
    while (d < 4) {
      val t = loop(tick, 0.05, d / 4.0 + id * 0.37)
      val jj = 1 + ((hash2(id + 17, d) + 1f) * 0.5f * (WAVE_J - 3)).toInt
      val cxj = _mX(jj * WAVE_K + 3); val cyj = _mY(jj * WAVE_K + 3)
      val px0 = cxj + ndx * t * 15f * ds; val py0 = cyj + ndy * t * 8f * ds - Math.sin(t * Math.PI).toFloat * 15f * ds
      val ps = (2.6f - t * 1.2f) * ds
      sb.fillOval(px0, py0, ps + 1.1f, ps + 1.1f, 0.04f, 0.14f, 0.36f, 0.8f * (1f - t) * a, 7)
      sb.fillOval(px0, py0, ps, ps, 0.9f, 0.98f, 1f, (1f - t) * a, 7)
      d += 1
    }
  }

  // ── The Sandstorm ──
  private final val DC_N = 30
  private val _dcX = new Array[Float](DC_N)
  private val _dcY = new Array[Float](DC_N)

  /**
   * The Sandstorm's sand blast: a cloud of sand rolling forward over the ground, scalloped into five
   * billows that roll over its top the way it goes, inked as one shape, lit cream across its top and
   * tan in its belly, two swirls of grit churning in it, the sun glinting off the sand; puffs torn off
   * its back and left thinning behind, streaks of wind off its sides, grit flung off it.
   */
  private[projectiles] def drawDustCloud(proj: Projectile, sx: Float, sy: Float, sb: ShapeBatch, tick: Int): Unit = {
    val phase = (tick + proj.id * 43) * 0.35
    computeAllDynamics(proj, 0.86f, 0.72f, 0.45f, phase)
    val a = dynAlpha
    val ds = Math.min(dynScale, 1.3f)
    screenDir(proj)
    val ndx = _sdx; val ndy = _sdy
    val px = -ndy; val py = ndx
    val id = proj.id
    val dir = if (ndx < 0f) -1f else 1f
    val R = 16f * ds
    val sq = 0.74f
    val cx = sx - ndx * 10f * ds; val cy = sy - ndy * 10f * ds - 5f * ds
    val iw = 2.6f
    val roll = (phase * 0.42).toFloat * dir

    // Its shadow, and puffs torn off its back thinning behind it
    sb.fillOvalSoft(cx, cy + R * 0.72f, R * 1.2f, R * 0.34f, 0.3f, 0.2f, 0.08f, 0.3f * a, 0f, 12)
    var q = 0
    while (q < 3) {
      val t = loop(tick, 0.045, q / 3.0 + id * 0.27)
      val lat = hash2(id + 11, q) * 7f * ds
      val back = R * 0.62f + t * 32f * ds
      val qx0 = cx - ndx * back + px * lat; val qy0 = cy - ndy * back + py * lat * 0.7f - t * 5f * ds
      val qr = (7.5f - 3.6f * t) * ds
      puff(sb, qx0, qy0, qr, 0.82f, 1.3f, 0.32f, 0.2f, 0.08f, 0.82f, 0.66f, 0.4f, 0.96f, 0.87f, 0.64f, (1f - t) * a)
      q += 1
    }
    // Streaks of wind peeling off its sides
    var w = 0
    while (w < 2) {
      val side = if (w == 0) 1f else -1f
      val t = loop(tick, 0.06, w * 0.5 + id * 0.13)
      val ox = cx + px * side * R * 0.82f + ndx * R * 0.1f; val oy = cy + py * side * R * 0.82f * sq + ndy * R * 0.1f
      val bend = side * R * 0.16f * Math.sin(phase * 1.4 + w).toFloat
      _pvX(0) = ox; _pvY(0) = oy
      _pvX(1) = ox - ndx * R * (0.7f + 0.3f * t) + px * bend; _pvY(1) = oy - ndy * R * (0.7f + 0.3f * t) + py * bend
      _pvX(2) = ox - ndx * R * (1.5f + 0.5f * t) + px * side * R * 0.1f; _pvY(2) = oy - ndy * R * (1.5f + 0.5f * t) + py * side * R * 0.1f
      sb.strokePolylineTapered(_pvX, _pvY, 3, 2.6f * ds, 0.4f, 0.98f, 0.92f, 0.74f, 0.8f * a, 0f)
      w += 1
    }

    // The cloud: five billows rolling round it, a flatter belly on the ground; inked, then lit in one fan
    val cs = Math.cos(2 * Math.PI / DC_N).toFloat; val ss = Math.sin(2 * Math.PI / DC_N).toFloat
    var cc = 1f; var s = 0f
    var i = 0
    while (i < DC_N) {
      val th = i * (2 * Math.PI / DC_N)
      val bump = Math.abs(Math.sin(2.5 * th - roll)).toFloat
      val hb = 0.78f + 0.27f * bump * (1f + 0.18f * Math.sin(th * 2 + phase * 0.3).toFloat)
      val base = if (s > 0f) 1f - 0.2f * s else 1f
      _dcX(i) = cx + cc * R * hb; _dcY(i) = cy + s * R * sq * hb * base
      val c1 = cc * cs - s * ss; s = s * cs + cc * ss; cc = c1
      i += 1
    }
    inkFan(sb, cx, cy, _dcX, _dcY, DC_N, iw * 2f, 0.32f, 0.19f, 0.07f, 0.96f * a)
    sb.fillFanShaded(cx + KEY_LIGHT_X * R * 0.3f, cy + KEY_LIGHT_Y * R * 0.36f, _dcX, _dcY, DC_N, 0.5f,
      1f, 0.95f, 0.78f, a, 0.92f, 0.77f, 0.5f, a, 0.66f, 0.47f, 0.25f, a)

    // Two swirls of grit churning in it, turning the way it rolls
    var k = 0
    while (k < 2) {
      val scx = cx + (if (k == 0) -0.18f else 0.34f) * R; val scy = cy + (if (k == 0) 0.06f else -0.1f) * R * sq
      val sr = R * (if (k == 0) 0.52f else 0.34f)
      val a0 = roll * 1.6f + k * 2.4f
      var p = 0
      while (p < 6) {
        val t = p / 5f
        val ang = a0 - dir * t * 3.8f
        val rr = sr * (0.22f + 0.78f * t)
        _pvX(p) = scx + Math.cos(ang).toFloat * rr; _pvY(p) = scy + Math.sin(ang).toFloat * rr * sq
        p += 1
      }
      sb.strokePolylineTapered(_pvX, _pvY, 6, 0.8f, (if (k == 0) 2.6f else 2f) * ds, 0.58f, 0.39f, 0.18f, 0.9f * a, 0.9f * a)
      k += 1
    }
    // A hard shine on its top, and the sun glinting off the sand
    sb.fillOval(cx - R * 0.44f, cy - R * 0.5f * sq, R * 0.2f, R * 0.1f, 1f, 1f, 0.94f, 0.9f * a, 8)
    var gl = 0
    while (gl < 2) {
      val tw = Math.sin(phase * 1.1 + gl * 2.6 + id).toFloat
      if (tw > 0.2f) Shafts.glint(sb, cx + (if (gl == 0) -0.5f else 0.52f) * R, cy + (if (gl == 0) -0.12f else -0.46f) * R * sq,
        (tw - 0.2f) * 5.5f * ds, 1f, 1f, 0.9f, a)
      gl += 1
    }
    // Grit flung off it, dragged back
    var g = 0
    while (g < 7) {
      val t = loop(tick, 0.05, g / 7.0 + id * 0.31)
      val ang = roll * 1.4f + g * 0.9f
      val rr = R * (0.92f + t * 0.75f)
      val gx = cx + Math.cos(ang).toFloat * rr - ndx * t * 16f * ds
      val gy = cy + Math.sin(ang).toFloat * rr * sq - ndy * t * 16f * ds
      val gs = (1.5f - 0.7f * t) * ds + 0.4f
      val f = (1f - t) * a
      sb.fillRect(gx - gs - 0.8f, gy - gs - 0.8f, (gs + 0.8f) * 2f, (gs + 0.8f) * 2f, 0.32f, 0.19f, 0.07f, 0.85f * f)
      sb.fillRect(gx - gs, gy - gs, gs * 2f, gs * 2f, 0.86f, 0.66f, 0.36f, f)
      g += 1
    }
  }

  // ── The Inferno ──
  // A fire's tones (the house fire of Orbs' fireball): ink, the deep outer flame, the middle, the light inner
  private final val FI_R = 0.36f; private final val FI_G = 0.06f; private final val FI_B = 0.03f
  private final val F1_R = 0.94f; private final val F1_G = 0.24f; private final val F1_B = 0.05f
  private final val F2_R = 1f; private final val F2_G = 0.52f; private final val F2_B = 0.1f
  private final val F3_R = 1f; private final val F3_G = 0.84f; private final val F3_B = 0.27f

  /**
   * The Inferno's flame wave: a small one of the Inferno itself — a living flame, its round head on the
   * hitbox and its fire streaming back and up, the spiky crown of its head four licks swept back off it,
   * inked as one in the house fire's tones round a white-hot heart; its face is the Inferno's, big white
   * eyes glaring where it flies under angry brows and a grin of fangs. Embers left rising in its wake.
   */
  private[projectiles] def drawLivingFlame(proj: Projectile, sx: Float, sy: Float, sb: ShapeBatch, tick: Int): Unit = {
    val phase = (tick + proj.id * 37) * 0.35
    computeAllDynamics(proj, 1f, 0.5f, 0.1f, phase)
    val a = dynAlpha
    val ds = Math.min(dynScale, 1.3f)
    screenDir(proj)
    val ndx = _sdx; val ndy = _sdy
    val id = proj.id
    val R = 11.5f * ds
    // Behind it and up: a tail that rises must have somewhere to go at every heading
    val tx0 = -ndx; val ty0 = -ndy - 0.55f
    val tl = Math.sqrt(tx0 * tx0 + ty0 * ty0).toFloat
    val tdx = tx0 / tl; val tdy = ty0 / tl
    val qx = -tdy; val qy = tdx
    val L = 30f * ds
    val iw = clampF(R * 0.22f, 2f, 3.4f)

    sb.fillOvalSoft(sx - ndx * 6f * ds, sy - ndy * 6f * ds - 2f * ds, 27f * ds * dynGlow, 21f * ds * dynGlow,
      1f, 0.5f, 0.1f, 0.28f * a, 0f, 14)
    // Embers left behind, rising as they cool
    var e = 0
    while (e < 4) {
      val t = loop(tick, 0.045, e / 4.0 + id * 0.29)
      val lat = hash2(id + 3, e) * 9f * ds
      val bx = sx + tdx * (R + t * 40f * ds) - tdy * lat; val by = sy + tdy * (R + t * 40f * ds) + tdx * lat - t * 10f * ds
      val es = (2.2f * (1f - t) + 0.7f) * ds
      sb.fillOval(bx, by, es + 1.1f, es + 1.1f, FI_R, FI_G, FI_B, 0.85f * (1f - t) * a, 6)
      sb.fillOval(bx, by, es, es, 1f, mix(0.9f, 0.42f, t), mix(0.45f, 0.06f, t), (1f - t) * a, 6)
      e += 1
    }

    // The licks of its crown, swept back off its sides: all the ink first (theirs, then the body's), so it is
    // inked as one, then their fills tucked under the body
    val ph = phase * 2.1
    var pass = 0
    while (pass < 2) {
      var j = 0
      while (j < 4) {
        val side = if ((j & 1) == 0) 1f else -1f
        val kk = j >> 1
        val flick = 0.72f + 0.28f * Math.sin(phase * 3.3 + j * 2.3 + id).toFloat
        val back = R * (0.18f + 0.72f * kk)
        val out = R * (0.74f - 0.14f * kk)
        val rx0 = sx + tdx * back + qx * side * out; val ry0 = sy + tdy * back + qy * side * out
        var ddx = tdx * 0.78f + qx * side * 0.55f; var ddy = tdy * 0.78f + qy * side * 0.55f
        val dl = Math.sqrt(ddx * ddx + ddy * ddy).toFloat
        ddx /= dl; ddy /= dl
        val lr = R * (0.36f - 0.07f * kk)
        val ll = R * (1.5f - 0.34f * kk) * flick
        val curl = -side * lr * 0.9f
        if (pass == 0) inkTear(sb, rx0, ry0, lr, ddx, ddy, ll, ll, curl, 0f, 0.0, fine = false, iw, FI_R, FI_G, FI_B, 0.95f * a)
        else {
          val n = teardropPts(rx0, ry0, lr, ddx, ddy, ll, ll, curl, 0f, 0.0, fine = false)
          sb.fillRibbonGradient(Glyphs._gx, Glyphs._gy, n, F2_R, F2_G, F2_B, a, F1_R, F1_G, F1_B, a)
        }
        j += 1
      }
      if (pass == 0) inkTear(sb, sx, sy, R, tdx, tdy, L, L, 0f, R * 0.22f, ph, fine = true, iw, FI_R, FI_G, FI_B, 0.95f * a)
      pass += 1
    }
    // Its body: three tones each inside the last on the one spine, and its heart behind its face
    var n = teardropPts(sx, sy, R, tdx, tdy, L, L, 0f, R * 0.22f, ph)
    sb.fillRibbon(Glyphs._gx, Glyphs._gy, n, F1_R, F1_G, F1_B, a)
    n = teardropPts(sx, sy, R * 0.78f, tdx, tdy, L * 0.72f, L, 0f, R * 0.22f, ph)
    sb.fillRibbon(Glyphs._gx, Glyphs._gy, n, F2_R, F2_G, F2_B, a)
    n = teardropPts(sx + tdx * R * 0.3f, sy + tdy * R * 0.3f, R * 0.5f, tdx, tdy, L * 0.42f, L, 0f, R * 0.22f, ph, fine = false)
    sb.fillRibbon(Glyphs._gx, Glyphs._gy, n, F3_R, F3_G, F3_B, a)
    val hot = 0.9f + 0.1f * Math.sin(phase * 1.9).toFloat
    sb.fillOvalSoft(sx + tdx * R * 0.62f, sy + tdy * R * 0.62f, R * 0.34f * hot, R * 0.3f * hot, 1f, 1f, 0.86f, a, 0.4f * a, 9)

    livingFace(sb, sx, sy, R, ndx, a, phase)
  }

  /** The Inferno's face on a flame (or a wheel's hub) of radius `R` at (x, y), upright, glaring the way it
    * goes (mirrored by `ndx`): white eyes inked round with dark pupils, brows low at their inner ends, a
    * grin with two fangs. */
  private[projectiles] def livingFace(sb: ShapeBatch, x: Float, y: Float, R: Float, ndx: Float, a: Float, phase: Double): Unit = {
    val m = if (ndx < -0.12f) -1f else 1f
    val lk = m * R * 0.12f
    // A blink now and then: the eyes squeezed to slits for a moment
    val blink = if (Math.sin(phase * 0.37) > 0.985) 0.25f else 1f
    var eye = -1
    while (eye <= 1) {
      val ecx = x + lk + eye * R * 0.33f; val ecy = y - R * 0.1f
      val erx = R * 0.22f; val ery = R * 0.27f * blink
      sb.fillOval(ecx, ecy, erx + 1.2f, ery + 1.2f, 0.3f, 0.03f, 0.02f, a, 10)
      sb.fillOval(ecx, ecy, erx, ery, 1f, 0.98f, 0.9f, a, 10)
      sb.fillOval(ecx + m * erx * 0.3f, ecy + ery * 0.2f, erx * 0.56f, ery * 0.6f, 0.2f, 0.02f, 0.02f, a, 8)
      // the brow: a wedge of ink cut down across the eye's top, low at its inner end, so it glares
      _sx(0) = ecx - eye * erx * 0.75f; _sy(0) = ecy - ery * 0.15f
      _sx(1) = ecx - eye * erx * 0.95f; _sy(1) = ecy - ery * 0.95f
      _sx(2) = ecx + eye * erx * 1.35f; _sy(2) = ecy - ery * 1.55f
      _sx(3) = ecx + eye * erx * 1.3f; _sy(3) = ecy - ery * 0.75f
      sb.fillPolygon(_sx, _sy, 4, 0.3f, 0.03f, 0.02f, a)
      eye += 2
    }
    // The grin, open, two fangs hanging in it
    val mx = x + lk; val my = y + R * 0.3f
    _sx(0) = mx - R * 0.36f; _sy(0) = my - R * 0.03f
    _sx(1) = mx + R * 0.36f; _sy(1) = my - R * 0.03f
    _sx(2) = mx + R * 0.24f; _sy(2) = my + R * 0.2f
    _sx(3) = mx; _sy(3) = my + R * 0.27f
    _sx(4) = mx - R * 0.24f; _sy(4) = my + R * 0.2f
    sb.fillPolygon(_sx, _sy, 5, 0.3f, 0.03f, 0.02f, a)
    var f = -1
    while (f <= 1) {
      _sx(0) = mx + f * R * 0.17f - R * 0.07f; _sy(0) = my - R * 0.02f
      _sx(1) = mx + f * R * 0.17f + R * 0.07f; _sy(1) = my - R * 0.02f
      _sx(2) = mx + f * R * 0.17f; _sy(2) = my + R * 0.15f
      sb.fillPolygon(_sx, _sy, 3, 1f, 0.97f, 0.86f, a)
      f += 2
    }
  }

  // ── The Scorpion ──
  private final val AC_IR = 0.07f; private final val AC_IG = 0.2f; private final val AC_IB = 0.03f

  /**
   * The Scorpion's acid spray: a gob of acid — chartreuse (lime was grass), its head on the hitbox and
   * its jet wavering out behind, inked as one, lit along one side and deep along the other with a hard
   * shine on it, bubbles boiling up through it and popping; drops breaking off the jet and falling;
   * fumes curling up off it and left hanging behind.
   */
  private[projectiles] def drawAcidSpray(proj: Projectile, sx: Float, sy: Float, sb: ShapeBatch, tick: Int): Unit = {
    val phase = (tick + proj.id * 47) * 0.35
    computeAllDynamics(proj, 0.55f, 0.95f, 0.22f, phase)
    val a = dynAlpha
    val ds = Math.min(dynScale, 1.3f)
    screenDir(proj)
    val ndx = _sdx; val ndy = _sdy
    val id = proj.id
    val R = 8.6f * ds
    val gx = sx - ndx * R * 0.5f; val gy = sy - ndy * R * 0.5f
    val tdx = -ndx; val tdy = -ndy
    val qx = -tdy; val qy = tdx
    val L = 32f * ds
    val iw = 2.6f

    // Fumes curling up off it and left hanging behind
    var st = 0
    while (st < 3) {
      val t = loop(tick, 0.038, st / 3.0 + id * 0.19)
      val back = (5f + t * 22f) * ds
      val lat = hash2(id + 1, st) * 5f * ds
      val fx0 = gx + tdx * back + qx * lat; val fy0 = gy + tdy * back + qy * lat - (5f + t * 15f) * ds
      val fr = (2.8f + t * 3.6f) * ds
      val f = (1f - t) * Math.min(1f, t * 6f) * a
      sb.fillOval(fx0, fy0, fr + 1.5f, fr * 0.86f + 1.5f, AC_IR, AC_IG, AC_IB, 0.75f * f, 10)
      sb.fillOval(fx0, fy0, fr, fr * 0.86f, 0.74f, 0.88f, 0.4f, f, 10)
      sb.fillOval(fx0 - fr * 0.25f, fy0 - fr * 0.28f, fr * 0.5f, fr * 0.38f, 0.9f, 0.98f, 0.66f, f, 8)
      st += 1
    }

    // Drops breaking off the jet and falling, pointed up as a falling drop is
    var d = 0
    while (d < 3) {
      val t = loop(tick, 0.05, d / 3.0 + id * 0.23)
      val back = (6f + d * 8f + t * 8f) * ds
      val x0 = gx + tdx * back + qx * hash2(id + 7, d) * 3f * ds
      val y0 = gy + tdy * back + R * 0.3f + t * t * 16f * ds
      val dr = (2.6f - 0.9f * t) * ds
      val f = (1f - t * t) * a
      inkTear(sb, x0, y0, dr, 0f, -1f, dr * 2.1f, dr * 2.1f, 0f, 0f, 0.0, fine = false, 2.2f, AC_IR, AC_IG, AC_IB, 0.95f * f)
      val n = teardropPts(x0, y0, dr, 0f, -1f, dr * 2.1f, dr * 2.1f, 0f, 0f, 0.0, fine = false)
      sb.fillRibbonGradient(Glyphs._gx, Glyphs._gy, n, 0.8f, 0.98f, 0.26f, f, 0.42f, 0.7f, 0.06f, f)
      d += 1
    }

    // The gob and its jet: one teardrop, inked, lit along the side toward the light
    val wave = 2.4f * ds
    val ph = phase * 1.6
    inkTear(sb, gx, gy, R, tdx, tdy, L, L, 0f, wave, ph, fine = true, iw, AC_IR, AC_IG, AC_IB, 0.95f * a)
    var n = teardropPts(gx, gy, R, tdx, tdy, L, L, 0f, wave, ph)
    val litFirst = qx * KEY_LIGHT_X + qy * KEY_LIGHT_Y > 0f
    if (litFirst) sb.fillRibbonGradient(Glyphs._gx, Glyphs._gy, n, 0.78f, 0.97f, 0.24f, a, 0.38f, 0.64f, 0.05f, a)
    else sb.fillRibbonGradient(Glyphs._gx, Glyphs._gy, n, 0.38f, 0.64f, 0.05f, a, 0.78f, 0.97f, 0.24f, a)
    val ls = if (litFirst) 1f else -1f
    n = teardropPts(gx + qx * ls * R * 0.22f, gy + qy * ls * R * 0.22f, R * 0.56f, tdx, tdy, L * 0.46f, L, 0f, wave, ph, fine = false)
    sb.fillRibbon(Glyphs._gx, Glyphs._gy, n, 0.88f, 1f, 0.46f, a)
    // Bubbles boiling up through it and popping
    var b = 0
    while (b < 3) {
      val t = loop(tick, 0.07, b / 3.0 + id * 0.41)
      val along = R * (0.1f + 0.9f * hash01(id + 5, b)) + t * R * 0.4f
      val lat = hash2(id + 8, b) * R * 0.5f
      val bx = gx + tdx * along + qx * lat; val by = gy + tdy * along + qy * lat - t * R * 0.3f
      val br = (0.7f + 1.7f * t) * ds
      val f = (if (t > 0.85f) (1f - t) / 0.15f else 1f) * a
      sb.fillOval(bx, by, br, br, 0.93f, 1f, 0.6f, 0.85f * f, 8)
      sb.fillOval(bx - br * 0.32f, by - br * 0.32f, br * 0.36f, br * 0.36f, 1f, 1f, 1f, f, 6)
      b += 1
    }
    // A hard shine on the gob, toward the light
    sb.fillOval(gx + KEY_LIGHT_X * R * 0.38f, gy + KEY_LIGHT_Y * R * 0.42f, R * 0.32f, R * 0.18f, 1f, 1f, 0.88f, 0.95f * a, 8)
    sb.fillOval(gx + KEY_LIGHT_X * R * 0.02f, gy + KEY_LIGHT_Y * R * 0.66f, R * 0.09f, R * 0.08f, 1f, 1f, 0.9f, 0.85f * a, 6)
    // Hissing: two wisps curling up off its top
    var wsp = 0
    while (wsp < 2) {
      val t = loop(tick, 0.06, wsp * 0.5 + id * 0.17)
      val ox = gx + tdx * R * (0.3f + 0.9f * wsp) + (wsp - 0.5f) * R * 0.5f
      val oy = gy - R * 0.85f - t * 9f * ds
      val sw = (if (wsp == 0) 1f else -1f) * 2.4f * ds
      _pvX(0) = ox; _pvY(0) = oy
      _pvX(1) = ox + sw; _pvY(1) = oy - 3.4f * ds
      _pvX(2) = ox - sw * 0.6f; _pvY(2) = oy - 6.8f * ds
      _pvX(3) = ox + sw * 0.4f; _pvY(3) = oy - 9.6f * ds
      sb.strokePolylineTapered(_pvX, _pvY, 4, 2f * ds, 0.5f, 0.9f, 1f, 0.78f, 0.85f * (1f - t) * a, 0f)
      wsp += 1
    }
  }

  // ── The Barbarian ──
  private final val CRACK_MAX = 16
  private val _kX = new Array[Float](CRACK_MAX + 1)
  private val _kY = new Array[Float](CRACK_MAX + 1)
  private val _kD = new Array[Float](CRACK_MAX + 1)
  // Rock: ink, the face toward the light, the face away from it
  private final val RK_IR = 0.15f; private final val RK_IG = 0.08f; private final val RK_IB = 0.04f
  private final val RK_LR = 0.74f; private final val RK_LG = 0.59f; private final val RK_LB = 0.42f
  private final val RK_DR = 0.43f; private final val RK_DG = 0.3f; private final val RK_DB = 0.2f

  /** A slab of rock thrust up out of the ground at (gx, gy), `w` either side of its foot and `h` tall,
    * leaning `lean` across the screen: a chunky five-sided block, its face toward the light lit and the
    * other shaded, inked round. */
  private def slab(sb: ShapeBatch, gx: Float, gy: Float, w: Float, h: Float, lean: Float, a: Float): Unit = {
    if (h < 1f || a <= 0.01f) return
    _sx(0) = gx - w; _sy(0) = gy
    _sx(1) = gx + w; _sy(1) = gy + w * 0.28f
    _sx(2) = gx + w * 0.72f + lean; _sy(2) = gy - h * 0.78f
    _sx(3) = gx + w * 0.08f + lean; _sy(3) = gy - h
    _sx(4) = gx - w * 0.78f + lean * 0.8f; _sy(4) = gy - h * 0.68f
    sb.strokePolygon(_sx, _sy, 5, 2.4f, RK_IR, RK_IG, RK_IB, 0.95f * a)
    // Its two faces side by side, split from the foot's middle up to its peak: the one toward the light lit
    val mx = gx + w * 0.12f; val my = gy + w * 0.14f
    _qx(0) = mx; _qy(0) = my; _qx(1) = _sx(1); _qy(1) = _sy(1); _qx(2) = _sx(2); _qy(2) = _sy(2); _qx(3) = _sx(3); _qy(3) = _sy(3)
    sb.fillPolygon(_qx, _qy, 4, RK_DR, RK_DG, RK_DB, a)
    _sx(1) = mx; _sy(1) = my
    _sx(2) = _sx(3); _sy(2) = _sy(3)
    _sx(3) = _sx(4); _sy(3) = _sy(4)
    sb.fillPolygon(_sx, _sy, 4, RK_LR, RK_LG, RK_LB, a)
  }

  /**
   * The Barbarian's earthsplitter: the ground splitting open along its path. At the hitbox slabs of rock
   * burst up out of it, the split glowing red with his fury under them, dust and rocks thrown up; behind,
   * the crack it has opened — jagged, its lips of torn earth, red-hot where it is freshest, cracks
   * branching off it — stays where it opened (its kinks are keyed to points fixed along the flight line,
   * as a bolt's channel is), and the slabs it threw up sink back into it.
   */
  private[projectiles] def drawFissure(proj: Projectile, sx: Float, sy: Float, sb: ShapeBatch, tick: Int): Unit = {
    val phase = (tick + proj.id * 31) * 0.35
    computeAllDynamics(proj, 0.62f, 0.48f, 0.28f, phase)
    val a = dynAlpha
    val ds = Math.min(dynScale, 1.3f)
    val wl = Math.sqrt(proj.dx * proj.dx + proj.dy * proj.dy).toFloat
    val ux = if (wl > 1e-4f) proj.dx / wl else 1f
    val uy = if (wl > 1e-4f) proj.dy / wl else 0f
    val esx = (ux - uy) * 20f; val esy = (ux + uy) * 10f
    val spp = Math.max(1f, Math.sqrt(esx * esx + esy * esy).toFloat)
    val ndx = esx / spp; val ndy = esy / spp
    val nx = -ndy; val ny = ndx
    val along = proj.getX * ux + proj.getY * uy
    val gap = 7f * ds
    val stepW = gap / spp
    // Never further back than where it started
    val trail = Math.min(90f * ds, Math.max(gap * 2f, proj.getDistanceTraveled * spp))
    val seed = proj.id * 211

    _kX(0) = sx; _kY(0) = sy; _kD(0) = 0f
    var n = 1
    var k = Math.floor(along / stepW).toInt
    var more = true
    while (more && n < CRACK_MAX) {
      val d = (along - k * stepW) * spp
      if (d > trail) more = false
      else {
        if (d > gap * 0.4f) {
          val off = hash2(seed, k) * 5f * ds * Math.min(1f, d / gap)
          _kX(n) = sx - ndx * d + nx * off; _kY(n) = sy - ndy * d + ny * off; _kD(n) = d
          n += 1
        }
        k -= 1
      }
    }
    val k0 = Math.floor(along / stepW).toInt

    // The crack: its lips of torn earth, the split itself, red-hot in its depths where it is freshest
    var i = 0
    while (i < n) { val t = _kD(i) / trail; _pvW(i) = (11f - 5f * t) * ds; _pvA(i) = 0.8f * a * (1f - t); i += 1 }
    sb.strokePolylineVar(_kX, _kY, _pvW, _pvA, n, 0.44f, 0.3f, 0.17f)
    i = 0
    while (i < n) { val t = _kD(i) / trail; _pvW(i) = (5.6f - 2.4f * t) * ds; _pvA(i) = 0.97f * a * (1f - t * t); i += 1 }
    sb.strokePolylineVar(_kX, _kY, _pvW, _pvA, n, 0.07f, 0.03f, 0.02f)
    i = 0
    while (i < n) {
      val t = _kD(i) / trail
      _pvW(i) = 3.1f * ds * (1f - t); _pvA(i) = a * Math.max(0f, 1f - t * 1.7f)
      i += 1
    }
    sb.strokePolylineVar(_kX, _kY, _pvW, _pvA, n, 0.94f, 0.2f, 0.06f)
    val hn = Math.min(n, 5)
    if (hn >= 2) sb.strokePolylineTapered(_kX, _kY, hn, 1.7f * ds, 0.3f, 1f, 0.82f, 0.32f, a, 0f)
    // Cracks branching off it, each kinked once, thinning out
    i = 2
    while (i < n - 1) {
      val kk = k0 - i
      if (hash2(seed + 5, kk) > 0.2f) {
        val side = if (hash2(seed + 9, kk) > 0f) 1f else -1f
        val t = _kD(i) / trail
        _pvX(0) = _kX(i); _pvY(0) = _kY(i)
        _pvX(1) = _kX(i) + nx * side * 5f * ds - ndx * 4f * ds; _pvY(1) = _kY(i) + ny * side * 5f * ds * 0.7f - ndy * 4f * ds
        _pvX(2) = _kX(i) + nx * side * 9.5f * ds - ndx * 3f * ds; _pvY(2) = _kY(i) + ny * side * 9.5f * ds * 0.7f - ndy * 3f * ds
        sb.strokePolylineTapered(_pvX, _pvY, 3, 2.6f * ds * (1f - t * 0.5f), 0.4f, 0.08f, 0.04f, 0.02f, 0.9f * a * (1f - t), 0.4f * a * (1f - t))
      }
      i += 1
    }

    // The ground glowing red with his fury where it splits
    sb.fillOvalSoft(sx, sy, 10f * ds, 5f * ds, 1f, 0.3f, 0.08f, 0.6f * a, 0f, 12)
    // Slabs thrown up along it, rising at the head and sinking back behind, the far ones first
    i = n - 1
    while (i >= 1) {
      val d = _kD(i)
      if (d < 36f * ds) {
        val rise = if (d < 8f * ds) d / (8f * ds) else Math.max(0f, 1f - (d - 8f * ds) / (28f * ds))
        val kk = k0 - i
        val side = if ((kk & 1) == 0) 1f else -1f
        val hh = (8f + 5f * Math.abs(hash2(seed + 13, kk))) * ds * rise
        slab(sb, _kX(i) + nx * side * 6f * ds, _kY(i) + ny * side * 6f * ds * 0.7f, 3.6f * ds, hh, side * nx * 2.5f * ds, a)
      }
      i -= 1
    }

    // At the head: the ground bursting, slabs heaving up either side of the split, dust and rocks thrown up
    var p = 0
    while (p < 2) {
      val t = loop(tick, 0.05, p * 0.5 + proj.id * 0.17)
      val px0 = sx - ndx * t * 12f * ds + nx * (p - 0.5f) * 12f * ds; val py0 = sy - ndy * t * 12f * ds - (4f + t * 14f) * ds
      val pr = (4.5f + t * 4f) * ds; val pf = (1f - t) * a
      sb.fillOval(px0, py0, pr + 1.3f, pr * 0.8f + 1.3f, 0.32f, 0.22f, 0.12f, 0.9f * pf, 10)
      sb.fillOval(px0 + KEY_LIGHT_X * pr * 0.12f, py0 + KEY_LIGHT_Y * pr * 0.14f, pr, pr * 0.8f, 0.86f, 0.75f, 0.58f, pf, 10)
      p += 1
    }
    val burst = 0.78f + 0.22f * Math.abs(Math.sin(phase * 1.6).toFloat)
    slab(sb, sx - nx * 7f * ds, sy - ny * 5f * ds, 4.2f * ds, 15f * ds * burst, -nx * 6f * ds, a)
    slab(sb, sx + nx * 7.5f * ds, sy + ny * 5.5f * ds, 4f * ds, 13f * ds * burst, nx * 6f * ds, a)
    slab(sb, sx + ndx * 4f * ds, sy + ndy * 4f * ds + 2f * ds, 4.6f * ds, 18f * ds * burst, ndx * 2.5f * ds, a)
    var r = 0
    while (r < 4) {
      val t = loop(tick, 0.06, r / 4.0 + proj.id * 0.43)
      val side = hash2(seed + 21, r)
      val rx0 = sx + nx * side * (4f + t * 15f) * ds - ndx * t * 14f * ds
      val ry0 = sy + ny * side * (4f + t * 15f) * ds - ndy * t * 14f * ds - Math.sin(t * Math.PI).toFloat * 20f * ds
      val rs = (2.6f - t) * ds + 0.8f
      val f = (1f - t * 0.5f) * a
      // a chip of rock tumbling: a quad turned by its flight
      val tu = t * 7f + r * 1.7f
      val c = Math.cos(tu).toFloat; val sn = Math.sin(tu).toFloat
      var v = 0
      while (v < 4) {
        val lx = (if (v == 0 || v == 3) -1f else 1f) * (if (v == 1) 1.15f else 1f)
        val ly = if (v < 2) -0.8f else 0.9f
        _sx(v) = rx0 + (lx * c - ly * sn) * (rs + 1.1f); _sy(v) = ry0 + (lx * sn + ly * c) * (rs + 1.1f)
        _sx(4 + v) = rx0 + (lx * c - ly * sn) * rs; _sy(4 + v) = ry0 + (lx * sn + ly * c) * rs
        v += 1
      }
      sb.fillPolygon(_sx, _sy, 4, RK_IR, RK_IG, RK_IB, 0.92f * f)
      _sx(0) = _sx(4); _sy(0) = _sy(4); _sx(1) = _sx(5); _sy(1) = _sy(5); _sx(2) = _sx(6); _sy(2) = _sy(6); _sx(3) = _sx(7); _sy(3) = _sy(7)
      sb.fillPolygon(_sx, _sy, 4, if ((r & 1) == 0) RK_LR else RK_DR, if ((r & 1) == 0) RK_LG else RK_DG, if ((r & 1) == 0) RK_LB else RK_DB, f)
      r += 1
    }
  }

}
