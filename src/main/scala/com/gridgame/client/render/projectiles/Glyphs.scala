package com.gridgame.client.render.projectiles

import com.gridgame.client.gl.ShapeBatch
import ProjectileKit._

/**
 * What the characters' own looks (Spirits, Necromancy, Relics, Venoms, Arsenal, Elements, Vortices,
 * Critters) draw with: a frame to author a shape in and stamp it where it flies, and inked shapes.
 *
 * A shape is authored once in a local frame, in glyph units, and stamped through [[frame]]: centred
 * on (cx, cy), mirrored left-right by `mirror`, turned by `rot`, scaled by `k` virtual units to a
 * glyph unit, and squashed up the screen by `squash` after it is turned (1 for a thing standing up
 * facing the camera, about 0.55 for one lying in the ground plane). [[faceFrame]] turns a thing that
 * has a front, a head in profile, say, the way it flies, mirrored rather than turned upside down when
 * it flies left and leaning at most `maxLean` toward a heading up or down the screen.
 *
 * Every shape is inked: the ink stroked round it before it is filled, so half of the ink shows outside
 * it, which is what carries a shape over sand and snow. A shape in several convex pieces is inked as
 * one ([[inkAll]] before [[fillAll]]), or the ink of each piece is drawn across the one before it.
 */
private[render] object Glyphs {
  private[projectiles] var _fx = 0f; private[projectiles] var _fy = 0f
  private[projectiles] var _fc = 1f; private[projectiles] var _fs = 0f
  private[projectiles] var _fk = 1f; private[projectiles] var _fm = 1f; private[projectiles] var _fq = 1f

  /** Set the frame: see the object's doc. */
  private[projectiles] def frame(cx: Float, cy: Float, rot: Float, k: Float, mirror: Float = 1f, squash: Float = 1f): Unit = {
    _fx = cx; _fy = cy; _fc = Math.cos(rot).toFloat; _fs = Math.sin(rot).toFloat; _fk = k; _fm = mirror; _fq = squash
  }

  /** The frame for a thing whose local +x is its front, flying along (ndx, ndy) on screen. */
  private[projectiles] def faceFrame(cx: Float, cy: Float, ndx: Float, ndy: Float, k: Float, maxLean: Float): Unit = {
    val m = if (ndx < -0.02f) -1f else 1f
    val rot = clampF(Math.atan2(m * ndy, m * ndx).toFloat, -maxLean, maxLean)
    frame(cx, cy, rot, k, m)
  }

  /** The frame for a thing pointing along (ndx, ndy): its local +x is the heading, exactly. */
  private[projectiles] def headingFrame(cx: Float, cy: Float, ndx: Float, ndy: Float, k: Float): Unit = {
    _fx = cx; _fy = cy; _fc = ndx; _fs = ndy; _fk = k; _fm = 1f; _fq = 1f
  }

  @inline private[projectiles] def fx(lx: Float, ly: Float): Float = _fx + (lx * _fm * _fc - ly * _fs) * _fk
  @inline private[projectiles] def fy(lx: Float, ly: Float): Float = _fy + (lx * _fm * _fs + ly * _fc) * _fk * _fq

  // Scratch for outlines in screen space
  private[projectiles] val _gx = new Array[Float](64)
  private[projectiles] val _gy = new Array[Float](64)

  /** Local points (x0, y0, x1, y1, ...) through the frame into _gx/_gy. Returns how many. */
  private[projectiles] def pts(local: Array[Float]): Int = {
    val n = local.length / 2
    var i = 0
    while (i < n) {
      val lx = local(i * 2); val ly = local(i * 2 + 1)
      _gx(i) = fx(lx, ly); _gy(i) = fy(lx, ly)
      i += 1
    }
    n
  }

  /** Local points scaled about (ox, oy) by `s` and moved by (dx, dy), through the frame. */
  private[projectiles] def ptsAt(local: Array[Float], dx: Float, dy: Float, s: Float): Int = {
    val n = local.length / 2
    var i = 0
    while (i < n) {
      val lx = local(i * 2) * s + dx; val ly = local(i * 2 + 1) * s + dy
      _gx(i) = fx(lx, ly); _gy(i) = fy(lx, ly)
      i += 1
    }
    n
  }

  /** An ellipse in the frame, turned by `tilt` in it, as `n` points in _gx/_gy (convex). */
  private[projectiles] def ovalPts(cx: Float, cy: Float, rx: Float, ry: Float, tilt: Float, n: Int): Int = {
    val ct = Math.cos(tilt).toFloat; val st = Math.sin(tilt).toFloat
    // One sin/cos for the whole ring: each point is the last turned by the step
    val cs = Math.cos(2 * Math.PI / n).toFloat; val ss = Math.sin(2 * Math.PI / n).toFloat
    var c = 1f; var s = 0f
    var i = 0
    while (i < n) {
      val ex = c * rx; val ey = s * ry
      val lx = cx + ex * ct - ey * st; val ly = cy + ex * st + ey * ct
      _gx(i) = fx(lx, ly); _gy(i) = fy(lx, ly)
      val c1 = c * cs - s * ss; s = s * cs + c * ss; c = c1
      i += 1
    }
    n
  }

  /** Stroke the outline in _gx/_gy with ink, then fill it: half of the ink shows outside it. */
  private[projectiles] def inked(sb: ShapeBatch, n: Int, inkW: Float, ir: Float, ig: Float, ib: Float, ia: Float,
                                 r: Float, g: Float, b: Float, a: Float): Unit = {
    if (inkW > 0f && ia > 0.01f) sb.strokePolygon(_gx, _gy, n, inkW, ir, ig, ib, ia)
    sb.fillPolygon(_gx, _gy, n, r, g, b, a)
  }

  /** As [[inked]], fanned from (cx, cy) in the frame: for an outline that is star-shaped about it. */
  private[projectiles] def inkedFan(sb: ShapeBatch, cx: Float, cy: Float, n: Int, inkW: Float,
                                    ir: Float, ig: Float, ib: Float, ia: Float,
                                    r: Float, g: Float, b: Float, a: Float): Unit = {
    if (inkW > 0f && ia > 0.01f) sb.strokePolygon(_gx, _gy, n, inkW, ir, ig, ib, ia)
    sb.fillFan(fx(cx, cy), fy(cx, cy), _gx, _gy, n, r, g, b, a)
  }

  /** Just the ink of each local outline in `parts`: [[fillAll]] after it fills them, inked as one. */
  private[projectiles] def inkAll(sb: ShapeBatch, parts: Array[Array[Float]], inkW: Float,
                                  ir: Float, ig: Float, ib: Float, ia: Float): Unit = {
    var p = 0
    while (p < parts.length) { val n = pts(parts(p)); sb.strokePolygon(_gx, _gy, n, inkW, ir, ig, ib, ia); p += 1 }
  }

  private[projectiles] def fillAll(sb: ShapeBatch, parts: Array[Array[Float]], r: Float, g: Float, b: Float, a: Float): Unit = {
    var p = 0
    while (p < parts.length) { val n = pts(parts(p)); sb.fillPolygon(_gx, _gy, n, r, g, b, a); p += 1 }
  }

  /** A line in the frame, `w` glyph units wide. */
  @inline private[projectiles] def gLine(sb: ShapeBatch, x0: Float, y0: Float, x1: Float, y1: Float, w: Float,
                                         r: Float, g: Float, b: Float, a: Float): Unit =
    sb.strokeLine(fx(x0, y0), fy(x0, y0), fx(x1, y1), fy(x1, y1), w * _fk, r, g, b, a)

  /** A filled ellipse in the frame, upright on screen whatever the frame's turn (a dot, an eye). */
  @inline private[projectiles] def gDot(sb: ShapeBatch, lx: Float, ly: Float, rx: Float, ry: Float,
                                        r: Float, g: Float, b: Float, a: Float, segs: Int): Unit =
    sb.fillOval(fx(lx, ly), fy(lx, ly), rx * _fk, ry * _fk * _fq, r, g, b, a, segs)

  /** A deterministic 0..1 for (a, b): the same every frame. */
  @inline private[projectiles] def hash01(a: Int, b: Int): Float = (hash2(a, b) + 1f) * 0.5f

  /** `t` wrapped into 0..1 for a looping particle: (tick * rate + offset) mod 1. */
  @inline private[projectiles] def loop(tick: Int, rate: Double, offset: Double): Float =
    (((tick * rate + offset) % 1.0 + 1.0) % 1.0).toFloat

  // The last trail's own widths and alphas, which each layer of it is made from
  private val _trW = new Array[Float](48)
  private val _trA = new Array[Float](48)

  /**
   * A tapering trail of points back from (x0, y0) along (-ndx, -ndy), `len` long, `n` points, swung
   * across the line by `wave` (a travelling sine, `waves` crests along it) and sagging `sag` at its
   * end, with widths running from `w0` to `w1` and alpha from `a0` to nothing: into _pvX/_pvY. Each
   * layer of it is then [[trailLayer]] and a `strokePolylineVar(_pvX, _pvY, _pvW, _pvA, n, ...)`.
   */
  private[projectiles] def trailPts(x0: Float, y0: Float, ndx: Float, ndy: Float, len: Float, n: Int,
                                    wave: Float, waves: Float, wavePhase: Double, w0: Float, w1: Float,
                                    a0: Float, sag: Float, aEnd: Float = 0f): Unit = {
    val px = -ndy; val py = ndx
    var i = 0
    while (i < n) {
      val t = i.toFloat / (n - 1)
      val sw = if (wave != 0f) Math.sin(wavePhase - t * waves * 2 * Math.PI).toFloat * wave * t else 0f
      _pvX(i) = x0 - ndx * len * t + px * sw
      _pvY(i) = y0 - ndy * len * t + py * sw + sag * t * t
      _trW(i) = w0 + (w1 - w0) * t
      _trA(i) = a0 * (1f - (1f - aEnd) * t)
      i += 1
    }
  }

  /** One layer of the last [[trailPts]]: its widths times `wk` plus `wAdd`, its alphas times `ak`. */
  private[projectiles] def trailLayer(n: Int, wk: Float, wAdd: Float, ak: Float): Unit = {
    var i = 0
    while (i < n) { _pvW(i) = _trW(i) * wk + wAdd; _pvA(i) = _trA(i) * ak; i += 1 }
  }

  /** A tongue of flame from (x0, y0) along the unit (dx, dy), `len` long and `w` wide at its root,
    * swaying `sway` across at its tip: into _pvX/_pvY/_pvW/_pvA, five points. */
  private[projectiles] def flameTongue(x0: Float, y0: Float, dx: Float, dy: Float, len: Float, w: Float, sway: Float,
                                       a: Float): Unit = {
    val qx = -dy; val qy = dx
    var i = 0
    while (i < 5) {
      val t = i / 4f
      _pvX(i) = x0 + dx * len * t + qx * sway * t * t
      _pvY(i) = y0 + dy * len * t + qy * sway * t * t
      _pvW(i) = w * (1f - t) * (1f - 0.25f * t) + 0.4f
      _pvA(i) = a * (1f - t * t * 0.6f)
      i += 1
    }
  }

  /** Move the last trail's points `k` of their own width across it (toward its left, seen flying):
    * for a lit fold or a seam down it. Call it after the layers that sit on the line itself. */
  private[projectiles] def trailShift(n: Int, k: Float, ndx: Float, ndy: Float): Unit = {
    var i = 0
    while (i < n) { _pvX(i) -= ndy * _trW(i) * k; _pvY(i) += ndx * _trW(i) * k; i += 1 }
  }

  /**
   * A crescent lying in the ground plane, into _gx/_gy laid out as `fillRibbon` wants a band (its
   * outer run, then its inner run reversed; the same points are its outline for `strokePolygon`, and
   * the first `segs + 1` its leading edge for `strokePolyline`). Its outer edge is an arc of radius
   * `r` about (cx, cy), `half` radians either side of the screen angle `ang`, squashed by `flat` up
   * the screen; it is `thick` deep where it is deepest, `peak` of the way along (-1 to 1, 0 the
   * middle), and drawn to a point at each horn. Returns how many points: 2 * (segs + 1).
   */
  private[projectiles] def crescentPts(cx: Float, cy: Float, ang: Float, r: Float, flat: Float, half: Float,
                                       thick: Float, peak: Float, segs: Int): Int = {
    val n = 2 * (segs + 1)
    var i = 0
    while (i <= segs) {
      val u = -1f + 2f * i / segs
      val a = ang + u * half
      val c = Math.cos(a).toFloat; val s = Math.sin(a).toFloat
      val d = if (u < peak) (peak - u) / (peak + 1f) else (u - peak) / (1f - peak)
      // Never quite nothing: two points on one spot have no direction to mitre a stroke by
      val ri = r - thick * Math.max(0.06f, Math.cos(d * (Math.PI / 2)).toFloat)
      _gx(i) = cx + c * r; _gy(i) = cy + s * r * flat
      _gx(n - 1 - i) = cx + c * ri; _gy(n - 1 - i) = cy + s * ri * flat
      i += 1
    }
    n
  }

  /**
   * A flame as one shape: a teardrop with its round head on (x, y), `r` across at its widest there,
   * and its tail `len` along the unit (dx, dy), into _gx/_gy as a `fillRibbon` band (one side, then
   * the other reversed; the same points are its outline for `strokePolygon`). The tail bends `curl`
   * across itself by its tip and wavers `wave` (a travelling sine, by `phase`), both measured along a
   * spine `spine` long, so a smaller flame laid inside a larger one with the larger one's `spine`
   * follows the same curve and stays inside it. Its sides are set off across the tail's own line, not
   * across the bent spine, so however it bends no side crosses another: a flame stroked as a wide
   * line along a wavering spine comes out in facets, each layer's off the next's. `sharp` is how soon
   * it thins: 0.5 a teardrop drawn out to a hair, 0.2 a tongue tapering evenly. Returns how many
   * points: 2 * (segs + 1).
   */
  private[projectiles] def flamePts(x: Float, y: Float, r: Float, dx: Float, dy: Float, len: Float, spine: Float,
                                    curl: Float, wave: Float, phase: Double, segs: Int, sharp: Float = 0.5f): Int = {
    val n = 2 * (segs + 1)
    val qx = -dy; val qy = dx
    // Half-width t^sharp (1 - t)^b: round at the front, widest on (x, y), drawn out to a point
    val b = sharp * len / r
    val tPeak = sharp / (sharp + b)
    val inv = r / (Math.pow(tPeak, sharp) * Math.pow(1f - tPeak, b)).toFloat
    var i = 0
    while (i <= segs) {
      val t = i.toFloat / segs
      val along = -r + (len + r) * t
      val u = if (along > 0f) along / spine else 0f
      val sway = curl * u * u + (if (wave != 0f) wave * Math.sin(phase - u * 3.2).toFloat * u else 0f)
      val h = Math.max(0.05f, inv * (Math.pow(t, sharp) * Math.pow(1f - t, b)).toFloat)
      val cx = x + dx * along + qx * sway; val cy = y + dy * along + qy * sway
      _gx(i) = cx + qx * h; _gy(i) = cy + qy * h
      _gx(n - 1 - i) = cx - qx * h; _gy(n - 1 - i) = cy - qy * h
      i += 1
    }
    n
  }

  // ── Shapes from tables made once (the orbs': no pow or trig per point) ──

  // A teardrop's stations: its round front as an arc (along -cos φ, across sin φ of its radius), then its
  // tail at fractions of its length, narrowing as (1 - s)^1.2. `fine` for a body, coarse for a lick or a drop.
  private val TD_FC = Array(Math.cos(0.16), Math.cos(0.62), Math.cos(1.05), Math.cos(Math.PI / 2)).map(_.toFloat)
  private val TD_FS = Array(Math.sin(0.16), Math.sin(0.62), Math.sin(1.05), 1.0).map(_.toFloat)
  private val TD_TS = Array(0.14f, 0.3f, 0.47f, 0.64f, 0.81f, 1f)
  private val TD_TW = TD_TS.map(s => Math.max(0.035, Math.pow(1.0 - s, 1.2)).toFloat)
  private val TD_CFC = Array(Math.cos(0.3), Math.cos(1.0), 0.0).map(_.toFloat)
  private val TD_CFS = Array(Math.sin(0.3), Math.sin(1.0), 1.0).map(_.toFloat)
  private val TD_CTS = Array(0.3f, 0.62f, 1f)
  private val TD_CTW = TD_CTS.map(s => Math.max(0.035, Math.pow(1.0 - s, 1.2)).toFloat)

  /**
   * A teardrop as one shape, quick: its round head `r` across on (x, y), its tail `len` along the unit
   * (dx, dy), bending `curl` across itself by its tip and wavering `wave` (a travelling sine, by `phase`),
   * both measured along `spine` (so a smaller one laid inside with the larger one's `spine` follows its
   * curve, as [[flamePts]]). Into _gx/_gy as a `fillRibbon` band, one side then the other reversed (the
   * same points its outline, and a fan about (x, y) while it bends no more than a flame does). `fine`
   * gives 11 stations a side, else 6. Its sides are set off across the tail's own line, so they never
   * cross. What [[flamePts]] draws with two `pow`s a point is read from a table here: an orb's flames are
   * drawn by the hundred. Returns how many points.
   */
  private[projectiles] def teardropPts(x: Float, y: Float, r: Float, dx: Float, dy: Float, len: Float,
                                       spine: Float, curl: Float, wave: Float, phase: Double,
                                       fine: Boolean = true): Int = {
    val fc = if (fine) TD_FC else TD_CFC; val fs = if (fine) TD_FS else TD_CFS
    val ts = if (fine) TD_TS else TD_CTS; val tw = if (fine) TD_TW else TD_CTW
    val nf = fc.length; val nt = ts.length
    val m = nf + nt
    val n = 2 * m
    val qx = -dy; val qy = dx
    val inv = 1f / Math.max(1f, spine)
    var i = 0
    while (i < m) {
      var along = 0f; var h = 0f; var sway = 0f
      if (i < nf) { along = -r * fc(i); h = Math.max(0.05f, r * fs(i)) }
      else {
        along = len * ts(i - nf); h = Math.max(0.05f, r * tw(i - nf))
        val u = along * inv
        sway = curl * u * u + (if (wave != 0f) wave * Math.sin(phase - u * 3.2).toFloat * u else 0f)
      }
      val cx = x + dx * along + qx * sway; val cy = y + dy * along + qy * sway
      _gx(i) = cx + qx * h; _gy(i) = cy + qy * h
      _gx(n - 1 - i) = cx - qx * h; _gy(n - 1 - i) = cy - qy * h
      i += 1
    }
    n
  }

  // The unit circle at n points, for n up to 24, made once
  private val UNIT_C: Array[Array[Float]] = Array.tabulate(25)(n => Array.tabulate(n)(i => Math.cos(2 * Math.PI * i / Math.max(1, n)).toFloat))
  private val UNIT_S: Array[Array[Float]] = Array.tabulate(25)(n => Array.tabulate(n)(i => Math.sin(2 * Math.PI * i / Math.max(1, n)).toFloat))

  /**
   * A lump (a rock, a glob, a snowball) as `n` points (up to 24) round (cx, cy) on screen into _gx/_gy:
   * an ellipse `rx` by `ry` turned by `rot`, each corner pushed in or out by up to `amp` of its radius by
   * a hash of (`seed`, the corner), and `wob` of that again swelling and settling with `phase` (a glob
   * that wobbles; 0 for a rock). Star-shaped about (cx, cy), so a fan fills it. Keep `amp` under about
   * 0.2: pulled in further, a corner dents the outline and a hull of dents is a crumpled star.
   */
  private[projectiles] def lumpPts(cx: Float, cy: Float, rx: Float, ry: Float, n: Int, rot: Float, seed: Int,
                                   amp: Float, wob: Float = 0f, phase: Double = 0.0): Int = {
    val uc = UNIT_C(n); val us = UNIT_S(n)
    val cr = Math.cos(rot).toFloat; val sr = Math.sin(rot).toFloat
    var i = 0
    while (i < n) {
      val c = uc(i) * cr - us(i) * sr; val s = us(i) * cr + uc(i) * sr
      val bump = amp * ProjectileKit.hash2(seed, i) * (if (wob != 0f) 1f + wob * Math.sin(phase + i * 2.1).toFloat else 1f)
      _gx(i) = cx + c * rx * (1f + bump); _gy(i) = cy + s * ry * (1f + bump)
      i += 1
    }
    n
  }

  /** The unit circle's `i`th of `n` points (n up to 24), from the table. */
  @inline private[projectiles] def unitC(n: Int, i: Int): Float = UNIT_C(n)(i)
  @inline private[projectiles] def unitS(n: Int, i: Int): Float = UNIT_S(n)(i)

  /** An ellipse in screen space with semi-axis `a` along the unit vector (mx, my) and `b` across it,
    * as `n` points in _gx/_gy, to be stroked as one band (strokePolygon): a ring standing across a
    * flight path turns with it. */
  private[projectiles] def rotEllipsePts(cx: Float, cy: Float, mx: Float, my: Float, a: Float, b: Float, n: Int): Int = {
    val qx = -my; val qy = mx
    val cs = Math.cos(2 * Math.PI / n).toFloat; val ss = Math.sin(2 * Math.PI / n).toFloat
    var c = 1f; var s = 0f
    var i = 0
    while (i < n) {
      _gx(i) = cx + mx * a * c + qx * b * s
      _gy(i) = cy + my * a * c + qy * b * s
      val c1 = c * cs - s * ss; s = s * cs + c * ss; c = c1
      i += 1
    }
    n
  }
}
