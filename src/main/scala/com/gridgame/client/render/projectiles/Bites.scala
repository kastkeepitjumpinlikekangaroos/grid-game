package com.gridgame.client.render.projectiles

import com.gridgame.common.model.Projectile
import com.gridgame.client.gl.ShapeBatch
import ProjectileKit._
import Shafts.fillFat

/**
 * The short strikes, closing on the hitbox with the foot, the jaws or the tail behind them, each its
 * thrower's (render/projectiles/CLAUDE.md, *Kicks, claws, bites and stings*): the birds' kicks (a bird of
 * prey's foot, its talons hooked, a star where it strikes), jaws snapping (the Vampire's, and the mobs'
 * bites: a rat's incisors, a jackal's fangs, the great jaws, the monitor's venom, the salamander's fire, a
 * beak, a crab's pincer), claw marks raking with the claws that make them, the Scorpion's tail, his flung
 * barb and the bee's sting, the Minotaur's horn, the Wolf's spirit lunging, and the Shark lunging (drawn on
 * its surge by Tethers).
 *
 * Every one is inked round its whole silhouette, its ink filled behind it (`fillFat`, a fan pushed out, a
 * band fattened) rather than stroked round, in flat tones lit from the upper left with a hard shine, and
 * nothing soft under it: the ink and the bloom carry it.
 */
private[render] object Bites {

  // ═══════════════════════════════════════════════════════════════
  //  SHARED: a side-on frame, a burst, a streak
  // ═══════════════════════════════════════════════════════════════

  // A side-on frame: its local origin on screen, +x along it and +y down its side, turned over when it
  // flies left so its top stays up
  private var _tox = 0f; private var _toy = 0f
  private var _tfx = 1f; private var _tfy = 0f; private var _tqx = 0f; private var _tqy = 1f
  @inline private def tx(lx: Float, ly: Float): Float = _tox + lx * _tfx + ly * _tqx
  @inline private def ty(lx: Float, ly: Float): Float = _toy + lx * _tfy + ly * _tqy

  private def sideFrame(ox: Float, oy: Float, ndx: Float, ndy: Float, s: Float): Unit = {
    val flip = if (ndx < -0.05f) -1f else 1f
    _tfx = ndx * s; _tfy = ndy * s
    _tqx = -ndy * s * flip; _tqy = ndx * s * flip
    _tox = ox; _toy = oy
  }

  private val _bx = new Array[Float](24); private val _by = new Array[Float](24)
  private val _cx = new Array[Float](24); private val _cy = new Array[Float](24)

  /** Local points (x0, y0, x1, y1, …) through the side frame into _bx/_by. Returns how many. */
  private def sidePts(local: Array[Float]): Int = {
    val n = local.length / 2
    var i = 0
    while (i < n) { _bx(i) = tx(local(i * 2), local(i * 2 + 1)); _by(i) = ty(local(i * 2), local(i * 2 + 1)); i += 1 }
    n
  }

  /** An ellipse in the side frame, turned by `tilt` in it, as `n` points (up to 24) into _bx/_by. */
  private def sideOval(cx: Float, cy: Float, rx: Float, ry: Float, tilt: Float, n: Int): Int = {
    val ct = Math.cos(tilt).toFloat; val st = Math.sin(tilt).toFloat
    var i = 0
    while (i < n) {
      val ex = Glyphs.unitC(n, i) * rx; val ey = Glyphs.unitS(n, i) * ry
      val lx = cx + ex * ct - ey * st; val ly = cy + ex * st + ey * ct
      _bx(i) = tx(lx, ly); _by(i) = ty(lx, ly)
      i += 1
    }
    n
  }

  /**
   * A cartoon impact, the star a blow makes where it lands: `spikes` (up to 12) uneven points round (x, y),
   * `rad` out, inked, in (r, g, b) going white at its heart. Three fans, 3 (2 spikes + 1) vertices.
   */
  private[projectiles] def burst(sb: ShapeBatch, x: Float, y: Float, rad: Float, spikes: Int, rot: Float, seed: Int,
                                 ir: Float, ig: Float, ib: Float, r: Float, g: Float, b: Float, a: Float): Unit = {
    if (rad < 1.5f || a <= 0.02f) return
    val n = spikes * 2
    val cr = Math.cos(rot).toFloat; val sr = Math.sin(rot).toFloat
    val w = clampF(rad * 0.15f, 1.3f, 2.8f)
    var i = 0
    while (i < n) {
      val uc = Glyphs.unitC(n, i); val us = Glyphs.unitS(n, i)
      val c = uc * cr - us * sr; val sn = us * cr + uc * sr
      val rr = if ((i & 1) == 0) rad * (0.78f + 0.22f * hash2(seed, i)) else rad * 0.42f
      _bx(i) = x + c * rr; _by(i) = y + sn * rr * 0.82f
      _cx(i) = x + c * (rr + w); _cy(i) = y + sn * (rr + w) * 0.82f
      i += 1
    }
    sb.fillFan(x, y, _cx, _cy, n, ir, ig, ib, 0.95f * a)
    sb.fillFan(x, y, _bx, _by, n, r, g, b, a)
    i = 0
    while (i < n) { _bx(i) = x + (_bx(i) - x) * 0.48f; _by(i) = y + (_by(i) - y) * 0.48f; i += 1 }
    sb.fillFan(x, y, _bx, _by, n, 1f, 1f, mix(b, 1f, 0.7f), a)
  }

  /** A streak of moving air from (x0, y0) narrowing to a hair and nothing at (x1, y1): four vertices. */
  @inline private def streak(sb: ShapeBatch, x0: Float, y0: Float, x1: Float, y1: Float, w: Float,
                             r: Float, g: Float, b: Float, a: Float): Unit = {
    if (a <= 0.02f) return
    _pvX(0) = x0; _pvY(0) = y0; _pvX(1) = x1; _pvY(1) = y1
    sb.strokePolylineTapered(_pvX, _pvY, 2, w, 0.3f, r, g, b, a, 0f)
  }

  /** How hard a strike is landing: up from nothing over the first part of its reach and gone by `end`. */
  @inline private def strikeK(end: Float): Float = {
    val t = _lifePct / end
    if (t >= 1f) 0f else Math.sin(t * Math.PI).toFloat
  }

  // ═══════════════════════════════════════════════════════════════
  //  KICKS: a bird of prey's foot (the Raptor's, the Hawk's, the Griffin's)
  // ═══════════════════════════════════════════════════════════════
  // Side on, +x the way it strikes and +y down its side, in units of about a third of its length: the
  // feathered thigh, the scaled leg, three toes fanned forward and the hind toe back, each hooked into a
  // long talon, the four of them closing on the hitbox as the foot clenches.
  private final val FOOT_ANKLE_X = -0.85f
  private final val FOOT_ANKLE_Y = -0.15f
  private final val FOOT_KNEE_X = -1.62f
  private final val FOOT_KNEE_Y = -0.8f
  // Each toe's end open (struck out) and shut (clenched): three forward, the hind toe last
  private val TOE_OPEN_X = Array(0.05f, 0.29f, 0.02f, -1.34f)
  private val TOE_OPEN_Y = Array(-0.66f, -0.12f, 0.46f, 0.3f)
  private val TOE_SHUT_X = Array(-0.08f, 0.06f, -0.14f, -1.12f)
  private val TOE_SHUT_Y = Array(-0.36f, -0.02f, 0.24f, 0.2f)
  // The feathered thigh: four feathers fanned back off the knee, each a leaf of six points (its root, up
  // one side, its tip, back down the other), the furthest back first so each lies over the one behind it.
  // Laid out once from each one's root, tip and half-width; its first side the one toward the light.
  private val FEATHER: Array[Float] = {
    val spec = Array(-1.85f, -0.82f, -3.02f, -0.6f, 0.3f,   -1.82f, -1.0f, -3.22f, -1.2f, 0.34f,
      -1.75f, -1.15f, -2.94f, -1.84f, 0.33f,   -1.6f, -1.08f, -2.08f, -2.12f, 0.3f)
    val out = new Array[Float](4 * 12)
    var k = 0
    while (k < 4) {
      val rx = spec(k * 5); val ry = spec(k * 5 + 1); val tx0 = spec(k * 5 + 2); val ty0 = spec(k * 5 + 3); val w = spec(k * 5 + 4)
      val l = Math.sqrt((tx0 - rx) * (tx0 - rx) + (ty0 - ry) * (ty0 - ry)).toFloat
      val dx = (tx0 - rx) / l; val dy = (ty0 - ry) / l
      // Across it, the side further up the frame first
      var nx = -dy; var ny = dx
      if (ny > 0f) { nx = -nx; ny = -ny }
      val u = Array(0f, 0.32f, 0.74f, 1f, 0.74f, 0.32f)
      val v = Array(0f, 1f, 0.72f, 0f, -0.72f, -1f)
      var i = 0
      while (i < 6) {
        out(k * 12 + i * 2) = rx + dx * l * u(i) + nx * w * v(i) * (if (i == 0) 0f else 1f) + (if (i == 0) 0f else 0f)
        out(k * 12 + i * 2 + 1) = ry + dy * l * u(i) + ny * w * v(i)
        i += 1
      }
      k += 1
    }
    out
  }

  /** The talon of toe `t` (3 the hind toe), from its end (ex, ey) along its unit direction (dx, dy),
    * into _pvX/_pvY, four points: on from the toe a little, then hooking down. */
  private def talonPts(t: Int, ex: Float, ey: Float, dx: Float, dy: Float, len: Float): Unit = {
    // Down its side: the hind toe points back, so its talon hooks the other way round to come forward
    val nx = if (t == 3) dy else -dy; val ny = if (t == 3) -dx else dx
    var i = 0
    while (i < 4) {
      val u = i / 3f
      val lx = ex + dx * len * (0.15f + 0.75f * u - 0.35f * u * u) + nx * len * (0.95f * u * u)
      val ly = ey + dy * len * (0.15f + 0.75f * u - 0.35f * u * u) + ny * len * (0.95f * u * u)
      _pvX(i) = tx(lx, ly); _pvY(i) = ty(lx, ly)
      i += 1
    }
  }

  /** Toe `t`'s knuckle and end, `open` struck out: into _pvX/_pvY(0..2), from the ankle. */
  private def toePts(t: Int, open: Float): Unit = {
    val ex = mix(TOE_SHUT_X(t), TOE_OPEN_X(t), open); val ey = mix(TOE_SHUT_Y(t), TOE_OPEN_Y(t), open)
    val mx = mix(FOOT_ANKLE_X, ex, 0.55f); val my = mix(FOOT_ANKLE_Y, ey, 0.55f) - 0.07f
    _pvX(0) = tx(FOOT_ANKLE_X, FOOT_ANKLE_Y); _pvY(0) = ty(FOOT_ANKLE_X, FOOT_ANKLE_Y)
    _pvX(1) = tx(mx, my); _pvY(1) = ty(mx, my)
    _pvX(2) = tx(ex, ey); _pvY(2) = ty(ex, ey)
  }

  /** Toe `t`'s talon, `open` struck out, into _pvX/_pvY(0..3). */
  private def toeTalon(t: Int, open: Float): Unit = {
    val ex = mix(TOE_SHUT_X(t), TOE_OPEN_X(t), open); val ey = mix(TOE_SHUT_Y(t), TOE_OPEN_Y(t), open)
    val mx = mix(FOOT_ANKLE_X, ex, 0.55f); val my = mix(FOOT_ANKLE_Y, ey, 0.55f) - 0.07f
    val dl = Math.max(1e-3f, Math.sqrt((ex - mx) * (ex - mx) + (ey - my) * (ey - my)).toFloat)
    talonPts(t, ex, ey, (ex - mx) / dl, (ey - my) / dl, if (t == 3) 0.86f else 0.78f)
  }

  /**
   * A bird of prey's foot striking, side on, its talons on (sx, sy): flying along (ndx, ndy), `open` 1
   * struck out wide and 0 clenched shut. `s` virtual units to a unit of it; the feathers of its thigh in
   * (fr, fg, fb), lit toward (lr, lg, lb); `barred` a falcon's pale bars across them. Every part's ink
   * first, filled behind, then every part: the hind toe, the leg, the toes and their talons, the thigh's
   * puff of feathers over the knee.
   */
  private[projectiles] def birdFoot(sb: ShapeBatch, sx: Float, sy: Float, ndx: Float, ndy: Float, s: Float,
                                    open: Float, fr: Float, fg: Float, fb: Float, lr: Float, lg: Float, lb: Float,
                                    a: Float): Unit =
    birdFoot(sb, sx, sy, ndx, ndy, s, open, fr, fg, fb, lr, lg, lb, a, barred = false)

  private[projectiles] def birdFoot(sb: ShapeBatch, sx: Float, sy: Float, ndx: Float, ndy: Float, s: Float,
                                    open: Float, fr: Float, fg: Float, fb: Float, lr: Float, lg: Float, lb: Float,
                                    a: Float, barred: Boolean): Unit = {
    val flip = if (ndx < -0.05f) -1f else 1f
    _tfx = ndx * s; _tfy = ndy * s
    _tqx = -ndy * s * flip; _tqy = ndx * s * flip
    // The talons meet about here: on the hitbox
    _tox = sx - (0.45f * _tfx + 0.18f * _tqx); _toy = sy - (0.45f * _tfy + 0.18f * _tqy)
    val ink = 0.08f * s + 1.5f
    val ir = 0.14f; val ig = 0.07f; val ib = 0.03f
    // The ink of the leg, the toes and the talons
    _pvX(0) = tx(FOOT_KNEE_X, FOOT_KNEE_Y); _pvY(0) = ty(FOOT_KNEE_X, FOOT_KNEE_Y)
    _pvX(1) = tx(FOOT_ANKLE_X, FOOT_ANKLE_Y); _pvY(1) = ty(FOOT_ANKLE_X, FOOT_ANKLE_Y)
    sb.strokePolylineTapered(_pvX, _pvY, 2, 0.5f * s + ink, 0.42f * s + ink, ir, ig, ib, 0.95f * a, 0.95f * a)
    var t = 3
    while (t >= 0) {
      toePts(t, open)
      val w0 = (if (t == 3) 0.4f else 0.36f) * s
      sb.strokePolylineTapered(_pvX, _pvY, 3, w0 + ink, 0.26f * s + ink, ir, ig, ib, 0.95f * a, 0.95f * a)
      toeTalon(t, open)
      sb.strokePolylineTapered(_pvX, _pvY, 4, 0.32f * s + ink, ink * 0.75f, ir, ig, ib, 0.95f * a, 0.95f * a)
      t -= 1
    }
    // The yellow of the leg and the toes, a lit stripe down the leg, its scales; the talons
    val yr = 1f; val yg = 0.8f; val yb = 0.24f
    t = 3
    while (t >= 0) {
      if (t == 2) {
        _pvX(0) = tx(FOOT_KNEE_X, FOOT_KNEE_Y); _pvY(0) = ty(FOOT_KNEE_X, FOOT_KNEE_Y)
        _pvX(1) = tx(FOOT_ANKLE_X, FOOT_ANKLE_Y); _pvY(1) = ty(FOOT_ANKLE_X, FOOT_ANKLE_Y)
        sb.strokePolylineTapered(_pvX, _pvY, 2, 0.5f * s, 0.42f * s, yr, yg, yb, a, a)
        _pvX(0) = tx(FOOT_KNEE_X + 0.06f, FOOT_KNEE_Y - 0.16f); _pvY(0) = ty(FOOT_KNEE_X + 0.06f, FOOT_KNEE_Y - 0.16f)
        _pvX(1) = tx(FOOT_ANKLE_X + 0.02f, FOOT_ANKLE_Y - 0.15f); _pvY(1) = ty(FOOT_ANKLE_X + 0.02f, FOOT_ANKLE_Y - 0.15f)
        sb.strokePolylineTapered(_pvX, _pvY, 2, 0.13f * s, 0.08f * s, 1f, 0.96f, 0.66f, 0.85f * a, 0.6f * a)
        var b = 0
        while (b < 3) {
          val u = 0.34f + b * 0.2f
          val cx = mix(FOOT_KNEE_X, FOOT_ANKLE_X, u); val cy = mix(FOOT_KNEE_Y, FOOT_ANKLE_Y, u)
          // Across the leg: it runs (0.77, 0.65) in the frame, so across it is (-0.65, 0.77)
          sb.strokeLine(tx(cx - 0.13f, cy + 0.16f), ty(cx - 0.13f, cy + 0.16f), tx(cx + 0.14f, cy - 0.17f),
            ty(cx + 0.14f, cy - 0.17f), 0.06f * s + 0.4f, 0.72f, 0.42f, 0.08f, 0.9f * a)
          b += 1
        }
      }
      toePts(t, open)
      val w0 = (if (t == 3) 0.4f else 0.36f) * s
      sb.strokePolylineTapered(_pvX, _pvY, 3, w0, 0.26f * s, if (t == 3) 0.88f else yr, if (t == 3) 0.66f else yg,
        if (t == 3) 0.16f else yb, a, a)
      toeTalon(t, open)
      sb.strokePolylineTapered(_pvX, _pvY, 4, 0.32f * s, 0.7f, 0.17f, 0.15f, 0.22f, a, a)
      // A glint down its back
      sb.strokeLine(_pvX(0), _pvY(0), _pvX(2), _pvY(2), 0.07f * s + 0.3f, 0.82f, 0.85f, 0.96f, 0.85f * a)
      t -= 1
    }
    // The thigh's feathers over the knee, each inked over the one behind it, lit on its upper half and in
    // its colour on the other, a falcon's pale bar across each
    var k = 0
    while (k < 4) {
      var q = 0
      while (q < 6) { _bx(q) = tx(FEATHER(k * 12 + q * 2), FEATHER(k * 12 + q * 2 + 1)); _by(q) = ty(FEATHER(k * 12 + q * 2), FEATHER(k * 12 + q * 2 + 1)); q += 1 }
      fillFat(sb, _bx, _by, 6, ink * 0.5f, ir, ig, ib, 0.95f * a)
      val lk = 0.4f + k * 0.12f
      sb.fillPolygon(_bx, _by, 4, mix(fr, lr, lk), mix(fg, lg, lk), mix(fb, lb, lk), a)
      _cx(0) = _bx(0); _cy(0) = _by(0); _cx(1) = _bx(3); _cy(1) = _by(3); _cx(2) = _bx(4); _cy(2) = _by(4); _cx(3) = _bx(5); _cy(3) = _by(5)
      val dk = 0.78f + k * 0.05f
      sb.fillPolygon(_cx, _cy, 4, fr * dk, fg * dk, fb * dk, a)
      // Its quill, and a bar across it
      sb.strokeLine(_bx(0), _by(0), mix(_bx(0), _bx(3), 0.88f), mix(_by(0), _by(3), 0.88f), 0.05f * s + 0.3f,
        fr * 0.42f, fg * 0.42f, fb * 0.42f, 0.85f * a)
      if (barred) sb.strokeLine(mix(_bx(1), _bx(2), 0.5f), mix(_by(1), _by(2), 0.5f), mix(_bx(5), _bx(4), 0.5f),
        mix(_by(5), _by(4), 0.5f), 0.12f * s, lr, lg, lb, 0.95f * a)
      k += 1
    }
  }

  /** Where the thigh of a bird's foot striking on (sx, sy) is, into (_ptX, _ptY): a leash ties on there. */
  private[projectiles] def birdFootThigh(sx: Float, sy: Float, ndx: Float, ndy: Float, s: Float): Unit = {
    val flip = if (ndx < -0.05f) -1f else 1f
    val fx = ndx * s; val fy = ndy * s
    val qx = -ndy * s * flip; val qy = ndx * s * flip
    val ox = sx - (0.45f * fx + 0.18f * qx); val oy = sy - (0.45f * fy + 0.18f * qy)
    Silhouettes._ptX = ox - 2.2f * fx - 1.25f * qx; Silhouettes._ptY = oy - 2.2f * fy - 1.25f * qy
  }

  /**
   * A bird of prey's kick: its foot struck out side on, talons first onto the hitbox, wide open as it
   * leaves and clenching shut over the end of its strike; a star bursting round the talons as it lands,
   * the rush of air streaking off it, a feather or two shaken loose. The Raptor's in its brown, the Hawk's
   * slate barred pale, the Griffin's gold. It was a brown ball with three white sticks springing out of it,
   * then a thin foot in a glow.
   */
  private[projectiles] def talonKick(fr: Float, fg: Float, fb: Float, lr: Float, lg: Float, lb: Float,
                                     gr: Float, gg: Float, gb: Float, barred: Boolean = false): GLProjectileRenderers.Renderer =
    (proj, sx, sy, sb, tick) => {
      val phase = (tick + proj.id * 29) * 0.4
      computeAllDynamics(proj, gr, gg, gb, phase)
      val a = dynAlpha
      val ds = Math.min(dynScale, 1.3f)
      screenDir(proj)
      val ndx = _sdx; val ndy = _sdy
      val px = -ndy; val py = ndx
      val s = 12f * ds
      // Struck out wide, clenching shut over the last of the strike
      val shut = clampF((_lifePct - 0.45f) / 0.45f, 0f, 1f)
      val open = 1f - shut * shut * (3f - 2f * shut)

      // The rush of air off it: three streaks from behind the toes and the heel
      var k = 0
      while (k < 3) {
        val off = (k - 1) * 8.5f * ds
        val x0 = sx - ndx * (12f + k * 5f) * ds + px * off; val y0 = sy - ndy * (12f + k * 5f) * ds + py * off
        streak(sb, x0, y0, x0 - ndx * (30f + k * 7f) * ds, y0 - ndy * (30f + k * 7f) * ds, (3.6f - k * 0.5f) * ds,
          mix(gr, 1f, 0.75f), mix(gg, 1f, 0.75f), mix(gb, 1f, 0.75f), 0.85f * a)
        k += 1
      }
      // A feather or two shaken loose, tumbling back
      var f = 0
      while (f < 2) {
        val t = Glyphs.loop(tick, 0.045, f * 0.5 + proj.id * 0.31)
        val lat = (f * 2 - 1) * (6f + 10f * t) * ds
        val fxx = sx - ndx * (22f + t * 34f) * ds + px * lat; val fyy = sy - ndy * (22f + t * 34f) * ds + py * lat + t * t * 8f * ds
        val rot = phase * 0.9 + f * 2.1
        val c = Math.cos(rot).toFloat * 5.5f * ds; val sn = Math.sin(rot).toFloat * 5.5f * ds
        _polyXs4(0) = fxx + c; _polyYs4(0) = fyy + sn * 0.6f
        _polyXs4(1) = fxx - sn * 0.35f; _polyYs4(1) = fyy + c * 0.21f
        _polyXs4(2) = fxx - c; _polyYs4(2) = fyy - sn * 0.6f
        _polyXs4(3) = fxx + sn * 0.35f; _polyYs4(3) = fyy - c * 0.21f
        val fa = (1f - t) * a
        fillFat(sb, _polyXs4, _polyYs4, 4, 0.8f, 0.14f, 0.07f, 0.03f, 0.85f * fa)
        sb.fillPolygon(_polyXs4, _polyYs4, 4, mix(fr, lr, 0.5f), mix(fg, lg, 0.5f), mix(fb, lb, 0.5f), fa)
        f += 1
      }
      // The star where the talons land, the foot over its heart
      val pk = strikeK(0.6f)
      if (pk > 0.05f)
        burst(sb, sx + ndx * 3f * ds, sy + ndy * 3f * ds, (11f + 11f * pk) * ds, 7, (phase * 0.15).toFloat, proj.id,
          gr * 0.3f, gg * 0.22f, gb * 0.18f, mix(gr, 1f, 0.35f), mix(gg, 1f, 0.35f), mix(gb, 1f, 0.35f), pk * a)
      birdFoot(sb, sx, sy, ndx, ndy, s, open, fr, fg, fb, lr, lg, lb, a, barred)
      drawChargeCrackle(sx, sy, 20f * ds, gr, gg, gb, a, sb, phase, proj.chargeLevel)
    }

  // ═══════════════════════════════════════════════════════════════
  //  JAWS: the Vampire's bite, and the mobs' bites, beaks and pincers
  // ═══════════════════════════════════════════════════════════════
  final val JAW_VAMP = 0    // the Vampire's: black lips, crimson gums, two long fangs, blood
  final val JAW_NIP = 1     // a rat's (and a scarab's): grey, two yellow incisors, whiskers
  final val JAW_BITE = 2    // a jackal's, a badger's, a bat's: tan, a fang top and bottom
  final val JAW_CHOMP = 3   // the great jaws (a turtle's, a seal's, a hippo's, a caiman's): olive, rows of teeth
  final val JAW_VENOM = 4   // the monitor's: dark green, yellow spots, a forked tongue, venom dripping
  final val JAW_SCORCH = 5  // a salamander's, an ash hound's: black, orange spots, teeth glowing, fire in its throat
  final val JAW_BEAK = 6    // a goose's, a penguin's, a vulture's, a crow's: an orange beak, hooked
  final val JAW_PINCER = 7  // the reef crab's: a red claw, its finger snapping on its thumb

  // A jaw about its hinge at (-1, 0), +x to its tip, -y away from the mouth: round over its back to its tip,
  // then back along its gum (convex). The lower jaw is the upper turned over and made shallower.
  private val JAW_UP = Array(-1.12f, 0.03f, -1.1f, -0.24f, -0.86f, -0.48f, -0.42f, -0.62f, 0.08f, -0.6f, 0.52f, -0.46f,
    0.86f, -0.24f, 1.0f, -0.02f, 0.55f, 0.05f, -0.3f, 0.07f)
  private val JAW_LO: Array[Float] = Array.tabulate(JAW_UP.length)(i => if ((i & 1) == 0) JAW_UP(i) * 0.93f - 0.06f else -JAW_UP(i) * 0.74f)
  private val BEAK_UP = Array(-1.08f, 0.04f, -1.06f, -0.22f, -0.78f, -0.42f, -0.2f, -0.44f, 0.38f, -0.3f, 0.86f, -0.08f,
    1.12f, 0.12f, 0.6f, 0.11f, -0.4f, 0.09f)
  private val BEAK_LO = Array(-1.06f, -0.03f, -0.4f, -0.05f, 0.5f, -0.04f, 0.86f, 0.0f, 0.5f, 0.2f, -0.36f, 0.3f,
    -0.98f, 0.2f)
  private val PINCER_UP = Array(-1.0f, 0.04f, -0.98f, -0.28f, -0.6f, -0.46f, 0.0f, -0.44f, 0.52f, -0.28f, 0.9f, -0.02f,
    1.0f, 0.14f, 0.55f, 0.125f, -0.3f, 0.09f)
  private val PINCER_LO = Array(-1.0f, -0.04f, -0.3f, -0.07f, 0.42f, -0.06f, 0.82f, -0.04f, 0.6f, 0.18f, 0.0f, 0.32f,
    -0.7f, 0.3f)

  // The swing of the jaw being drawn, about the hinge (-1, 0) in the side frame
  private var _jc = 1f; private var _js = 0f
  @inline private def jx(lx: Float, ly: Float): Float = { val hx = lx + 1f; tx(-1f + hx * _jc - ly * _js, hx * _js + ly * _jc) }
  @inline private def jy(lx: Float, ly: Float): Float = { val hx = lx + 1f; ty(-1f + hx * _jc - ly * _js, hx * _js + ly * _jc) }
  @inline private def swing(c: Float, sn: Float): Unit = { _jc = c; _js = sn }

  /** A jaw's outline through its swing into (xs, ys). Returns how many points. */
  private def jawPts(local: Array[Float], xs: Array[Float], ys: Array[Float]): Int = {
    val n = local.length / 2
    var i = 0
    while (i < n) { xs(i) = jx(local(i * 2), local(i * 2 + 1)); ys(i) = jy(local(i * 2), local(i * 2 + 1)); i += 1 }
    n
  }

  /** A tooth on the jaw swung now: its root `u` of the way along its gum (0 the back, 1 the tip), `len` long
    * into the mouth (`dir` +1 down from the upper jaw, -1 up from the lower), `w` wide. Into _polyXs3/_polyYs3. */
  private def toothPts(u: Float, len: Float, w: Float, dir: Float, gumY: Float): Unit = {
    val rx = -0.74f + u * 1.58f; val ry = gumY * (1f - 0.6f * u)
    _polyXs3(0) = jx(rx - w, ry - dir * 0.06f); _polyYs3(0) = jy(rx - w, ry - dir * 0.06f)
    _polyXs3(1) = jx(rx + w, ry - dir * 0.06f); _polyYs3(1) = jy(rx + w, ry - dir * 0.06f)
    _polyXs3(2) = jx(rx + w * 0.35f, ry + dir * len); _polyYs3(2) = jy(rx + w * 0.35f, ry + dir * len)
  }

  /** Teeth along the jaw swung now: `n` of them from `u0` to `u1`, `len` long, the ones in `fangs` (a bit
    * each) `fangLen`, each inked, in (r, g, b). */
  private def teeth(sb: ShapeBatch, n: Int, u0: Float, u1: Float, len: Float, w: Float, fangs: Int, fangLen: Float,
                    dir: Float, gumY: Float, ink: Float, ir: Float, ig: Float, ib: Float,
                    r: Float, g: Float, b: Float, a: Float): Unit = {
    var k = 0
    while (k < n) {
      val u = if (n == 1) u1 else u0 + (u1 - u0) * k / (n - 1)
      val fang = ((fangs >> k) & 1) == 1
      toothPts(u, if (fang) fangLen else len, if (fang) w * 1.25f else w, dir, gumY)
      fillFat(sb, _polyXs3, _polyYs3, 3, ink, ir, ig, ib, 0.95f * a)
      sb.fillPolygon(_polyXs3, _polyYs3, 3, r, g, b, a)
      k += 1
    }
  }

  // What each kind of jaws is: its size, how wide it opens, its skin (lit, body, deep), its gums, its ink
  private val J_SIZE  = Array(14f, 10f, 11f, 15f, 12.5f, 11.5f, 10f, 13f)
  private val J_OPEN  = Array(0.56f, 0.5f, 0.56f, 0.46f, 0.52f, 0.56f, 0.4f, 0.5f)
  private val J_LIT   = Array(0.52f, 0.2f, 0.34f,  0.82f, 0.8f, 0.84f,  1f, 0.86f, 0.58f,  0.7f, 0.76f, 0.52f,
    0.5f, 0.66f, 0.34f,  0.62f, 0.34f, 0.26f,  1f, 0.86f, 0.42f,  1f, 0.56f, 0.4f)
  private val J_BODY  = Array(0.3f, 0.08f, 0.17f,  0.6f, 0.58f, 0.63f,  0.82f, 0.56f, 0.3f,  0.48f, 0.56f, 0.34f,
    0.27f, 0.42f, 0.2f,  0.36f, 0.16f, 0.12f,  1f, 0.6f, 0.12f,  0.9f, 0.24f, 0.14f)
  private val J_DEEP  = Array(0.16f, 0.03f, 0.09f,  0.4f, 0.38f, 0.44f,  0.56f, 0.34f, 0.16f,  0.3f, 0.36f, 0.2f,
    0.14f, 0.26f, 0.1f,  0.2f, 0.07f, 0.05f,  0.82f, 0.4f, 0.04f,  0.62f, 0.1f, 0.06f)
  private val J_INK   = Array(0.07f, 0.01f, 0.04f,  0.14f, 0.12f, 0.16f,  0.22f, 0.11f, 0.03f,  0.1f, 0.14f, 0.06f,
    0.04f, 0.1f, 0.03f,  0.05f, 0.02f, 0.02f,  0.3f, 0.12f, 0.01f,  0.26f, 0.03f, 0.02f)
  private val J_GUM   = Array(0.88f, 0.1f, 0.2f,  0.96f, 0.56f, 0.64f,  0.86f, 0.36f, 0.4f,  0.7f, 0.34f, 0.34f,
    0.72f, 0.3f, 0.42f,  1f, 0.48f, 0.08f,  0.86f, 0.44f, 0.06f,  0.98f, 0.5f, 0.36f)

  // A bat's wing round its root (0, 0), in the side frame: its outline (the root, its front edge, three
  // tips and the scallops between them), star-shaped about (WING_CX, WING_CY), which it is fanned from
  private val WING = Array(-0.45f, 0.05f, 0f, 0f, 0.15f, -0.1f, -0.1f, -1.05f, -0.4f, -0.62f, -0.85f, -0.95f,
    -0.85f, -0.45f, -1.3f, -0.3f)
  private final val WING_CX = -0.3f
  private final val WING_CY = -0.4f

  /** A bat's wing rooted at (rx, ry) in the side frame, `k` of its size, beating (`flap` 1 spread, less folded up
    * toward the root), inked by its fan pushed out, a bone to each of two tips. */
  private def batWing(sb: ShapeBatch, rx: Float, ry: Float, k: Float, flap: Float, ink: Float,
                      ir: Float, ig: Float, ib: Float, r: Float, g: Float, b: Float, a: Float): Unit = {
    val n = WING.length / 2
    val ccx = tx(rx + WING_CX * k, ry + WING_CY * k * flap); val ccy = ty(rx + WING_CX * k, ry + WING_CY * k * flap)
    var i = 0
    while (i < n) {
      val lx = rx + WING(i * 2) * k; val ly = ry + WING(i * 2 + 1) * k * flap
      _bx(i) = tx(lx, ly); _by(i) = ty(lx, ly)
      val ox = _bx(i) - ccx; val oy = _by(i) - ccy
      val ol = Math.max(1e-3f, Math.sqrt(ox * ox + oy * oy).toFloat)
      _cx(i) = _bx(i) + ox / ol * ink * 0.5f; _cy(i) = _by(i) + oy / ol * ink * 0.5f
      i += 1
    }
    sb.fillFan(ccx, ccy, _cx, _cy, n, ir, ig, ib, 0.95f * a)
    sb.fillFan(ccx, ccy, _bx, _by, n, r, g, b, a)
    // Its bones, from the root out to two of its tips, lit
    val bw = 0.05f * Math.sqrt(_tfx * _tfx + _tfy * _tfy).toFloat + 0.6f
    sb.strokeLine(_bx(1), _by(1), _bx(3), _by(3), bw, mix(r, 1f, 0.35f), mix(g, 1f, 0.3f),
      mix(b, 1f, 0.35f), 0.9f * a)
    sb.strokeLine(_bx(1), _by(1), _bx(5), _by(5), bw, mix(r, 1f, 0.35f), mix(g, 1f, 0.3f),
      mix(b, 1f, 0.35f), 0.9f * a)
  }

  /**
   * Jaws snapping, side on, on the hitbox: the upper and the lower swung open on their hinge and snapping
   * shut over the end of the bite, each inked round, glossy toward the light, its gum along its edge and its
   * teeth into the mouth, the dark of the gullet between them going to black down the throat, a tongue in
   * it, and what is its own (`kind`: JAW_*). A star bursts round it as it strikes, and snap lines fly off
   * its tips as it shuts. (gr, gg, gb) its light. The Vampire's bite was a red lens of lips, and the mobs'
   * bites claw marks.
   */
  private[projectiles] def jaws(kind: Int, gr: Float, gg: Float, gb: Float): GLProjectileRenderers.Renderer =
    (proj, sx, sy, sb, tick) => drawJaws(kind, gr, gg, gb, proj, sx, sy, sb, tick)

  private def drawJaws(kind: Int, gr: Float, gg: Float, gb: Float, proj: Projectile, sx: Float, sy: Float,
                       sb: ShapeBatch, tick: Int): Unit = {
    val phase = (tick + proj.id * 37) * 0.35
    computeAllDynamics(proj, gr, gg, gb, phase)
    val a = dynAlpha
    val ds = Math.min(dynScale, 1.3f)
    screenDir(proj)
    val ndx = _sdx; val ndy = _sdy
    val px = -ndy; val py = ndx
    val s = J_SIZE(kind) * ds
    // Wide as it leaves, snapping shut as it reaches the end of the bite
    val shut = clampF((_lifePct - 0.35f) / 0.5f, 0f, 1f)
    val openK = 1f - shut * shut
    val openU = J_OPEN(kind) * openK; val openL = J_OPEN(kind) * 0.8f * openK
    // Each jaw's swing, worked out once: the upper lifted by openU, the lower dropped by openL
    val cU = Math.cos(openU).toFloat; val sU = -Math.sin(openU).toFloat
    val cL = Math.cos(openL).toFloat; val sL = Math.sin(openL).toFloat
    sideFrame(sx - ndx * 0.8f * s, sy - ndy * 0.8f * s, ndx, ndy, s)
    val ink = 0.07f * s + 1.3f
    val c3 = kind * 3
    val ir = J_INK(c3); val ig = J_INK(c3 + 1); val ib = J_INK(c3 + 2)
    val up = if (kind == JAW_BEAK) BEAK_UP else if (kind == JAW_PINCER) PINCER_UP else JAW_UP
    val lo = if (kind == JAW_BEAK) BEAK_LO else if (kind == JAW_PINCER) PINCER_LO else JAW_LO
    val mouth = kind != JAW_PINCER

    // Behind it: the speed of the lunge, and what it sheds
    var k = 0
    while (k < 2) {
      val off = (k * 2 - 1) * 0.42f * s
      val x0 = sx - ndx * 2f * s + px * off; val y0 = sy - ndy * 2f * s + py * off
      streak(sb, x0, y0, x0 - ndx * 2.2f * s, y0 - ndy * 2.2f * s, 0.24f * s, mix(gr, 1f, 0.7f), mix(gg, 1f, 0.7f),
        mix(gb, 1f, 0.7f), 0.75f * a)
      k += 1
    }
    if (kind == JAW_VAMP) {
      // Blood flicked off behind it, and the dark of his mist
      var i = 0
      while (i < 3) {
        val t = Glyphs.loop(tick, 0.05, i / 3.0 + proj.id * 0.13)
        val lat = hash2(proj.id + 7, i) * 0.8f * s
        val bx = sx - ndx * (1.2f * s + t * 2.6f * s) + px * lat
        val by = sy - ndy * (1.2f * s + t * 2.6f * s) + py * lat + t * t * s
        Venoms.drop(sb, bx, by, (0.17f + (1f - t) * 0.1f) * s, 0.2f, 0.01f, 0.03f, 0.8f, 0.04f, 0.08f, (1f - t) * a)
        i += 1
      }
    } else if (kind == JAW_CHOMP || kind == JAW_PINCER) {
      // Spray or dust kicked up behind the big ones
      var i = 0
      while (i < 3) {
        val t = Glyphs.loop(tick, 0.055, i / 3.0 + proj.id * 0.17)
        val lat = hash2(proj.id + 11, i) * 0.9f * s
        val bx = sx - ndx * (1.6f * s + t * 2f * s) + px * lat
        val by = sy - ndy * (1.6f * s + t * 2f * s) + py * lat - t * 0.4f * s
        val rr = (0.18f + t * 0.16f) * s
        if (kind == JAW_PINCER) Venoms.drop(sb, bx, by, rr * 0.8f, 0.1f, 0.25f, 0.45f, 0.86f, 0.95f, 1f, (1f - t) * a)
        else {
          sb.fillOval(bx, by, rr + 0.9f, rr * 0.75f + 0.9f, 0.28f, 0.22f, 0.14f, 0.7f * (1f - t) * a, 10)
          sb.fillOval(bx, by, rr, rr * 0.75f, 0.78f, 0.7f, 0.56f, (1f - t) * a, 10)
        }
        i += 1
      }
    }
    // The star of the strike behind it
    val pk = strikeK(0.55f)
    if (pk > 0.05f)
      burst(sb, sx, sy, (0.95f + 0.75f * pk) * s, 7, (phase * 0.13).toFloat, proj.id, gr * 0.3f, gg * 0.2f, gb * 0.2f,
        mix(gr, 1f, 0.3f), mix(gg, 1f, 0.3f), mix(gb, 1f, 0.3f), 0.9f * pk * a)
    if (kind == JAW_PINCER) {
      // The claw's palm behind its hinge, glossy red
      val n = sideOval(-1.38f, 0.06f, 0.72f, 0.56f, -0.2f, 14)
      fillFat(sb, _bx, _by, n, ink, ir, ig, ib, 0.95f * a)
      var i = 0
      while (i < n) { Glyphs._gx(i) = _bx(i); Glyphs._gy(i) = _by(i); i += 1 }
      Venoms.gloss(sb, tx(-1.38f, 0.06f), ty(-1.38f, 0.06f), n, 0.72f * s, 0.56f * s, 0.55f,
        J_LIT(c3), J_LIT(c3 + 1), J_LIT(c3 + 2), J_BODY(c3), J_BODY(c3 + 1), J_BODY(c3 + 2),
        J_DEEP(c3), J_DEEP(c3 + 1), J_DEEP(c3 + 2), a)
      Venoms.shine(sb, tx(-1.38f, 0.06f), ty(-1.38f, 0.06f), 0.7f * s, 0.5f * s, a)
    }
    // The gullet: from the gums' tips back down the throat, black where it goes down
    if (mouth) {
      swing(cU, sU)
      val gx = Glyphs._gx; val gy = Glyphs._gy
      gx(0) = jx(0.98f, 0.0f); gy(0) = jy(0.98f, 0.0f)
      gx(1) = jx(0.5f, 0.06f); gy(1) = jy(0.5f, 0.06f)
      gx(2) = jx(-0.35f, 0.08f); gy(2) = jy(-0.35f, 0.08f)
      gx(3) = jx(-1.04f, 0.04f); gy(3) = jy(-1.04f, 0.04f)
      swing(cL, sL)
      gx(4) = jx(-1.04f, -0.03f); gy(4) = jy(-1.04f, -0.03f)
      gx(5) = jx(-0.35f, -0.06f); gy(5) = jy(-0.35f, -0.06f)
      gx(6) = jx(0.5f, -0.04f); gy(6) = jy(0.5f, -0.04f)
      gx(7) = jx(0.92f, 0.0f); gy(7) = jy(0.92f, 0.0f)
      val ccx = (gx(2) + gx(5)) * 0.5f * 0.6f + (gx(3) + gx(4)) * 0.5f * 0.4f
      val ccy = (gy(2) + gy(5)) * 0.5f * 0.6f + (gy(3) + gy(4)) * 0.5f * 0.4f
      if (kind == JAW_SCORCH)
        sb.fillFanShaded(ccx, ccy, gx, gy, 8, 0.5f, 1f, 0.9f, 0.4f, a, 1f, 0.5f, 0.08f, a, 0.55f, 0.08f, 0.04f, a)
      else
        sb.fillFanShaded(ccx, ccy, gx, gy, 8, 0.5f, 0.1f, 0.0f, 0.03f, a, 0.34f, 0.03f, 0.08f, a, 0.6f, 0.08f, 0.14f, a)
      // The tongue lying along the lower jaw (a forked one flicking out of the monitor's)
      if (kind != JAW_BEAK) {
        val t0x = jx(-0.7f, -0.04f); val t0y = jy(-0.7f, -0.04f)
        val t1x = jx(0.25f, -0.06f); val t1y = jy(0.25f, -0.06f)
        val dx = t1x - t0x; val dy = t1y - t0y
        val dl = Math.max(1e-3f, Math.sqrt(dx * dx + dy * dy).toFloat)
        val n = Glyphs.rotEllipsePts((t0x + t1x) * 0.5f, (t0y + t1y) * 0.5f - 0.04f * s, dx / dl, dy / dl, dl * 0.55f,
          0.14f * s, 10)
        sb.fillPolygon(Glyphs._gx, Glyphs._gy, n, 0.94f, 0.44f, 0.52f, a)
        if (kind == JAW_VENOM) {
          // Flicking: out past its lips and back, forked at its end
          val fl = 0.5f + 0.5f * Math.sin(phase * 2.4).toFloat
          val ex = jx(0.95f + 0.45f * fl, -0.05f); val ey = jy(0.95f + 0.45f * fl, -0.05f)
          val mx = jx(0.6f, -0.06f); val my = jy(0.6f, -0.06f)
          sb.strokeLine(mx, my, ex, ey, 0.1f * s + 0.8f, 0.86f, 0.22f, 0.34f, a)
          sb.strokeLine(ex, ey, ex + _tfx * 0.22f - _tqx * 0.1f, ey + _tfy * 0.22f - _tqy * 0.1f, 0.06f * s + 0.6f,
            0.86f, 0.22f, 0.34f, a)
          sb.strokeLine(ex, ey, ex + _tfx * 0.22f + _tqx * 0.1f, ey + _tfy * 0.22f + _tqy * 0.1f, 0.06f * s + 0.6f,
            0.86f, 0.22f, 0.34f, a)
        }
      }
    }
    if (kind == JAW_SCORCH) {
      // Its head on fire: three tongues of the house fire licking up off it and streaming back, inked,
      // their roots behind its top; embers flying
      swing(cU, sU)
      var fdx = -ndx * 0.45f; var fdy = -ndy * 0.45f - 1f
      val fdl = Math.max(1e-3f, Math.sqrt(fdx * fdx + fdy * fdy).toFloat)
      fdx /= fdl; fdy /= fdl
      var f = 0
      while (f < 3) {
        val fl = 0.5f + 0.5f * Math.sin(phase * 2.3 + f * 2.1).toFloat
        val lx = -0.78f + f * 0.4f; val ly = -0.36f - 0.12f * (if (f == 1) 1f else 0f)
        val fx0 = jx(lx, ly); val fy0 = jy(lx, ly)
        val r = (if (f == 1) 0.3f else 0.24f) * s; val flen = ((if (f == 1) 1.05f else 0.8f) + 0.3f * fl) * s
        var n = Glyphs.teardropPts(fx0, fy0, r + ink * 0.5f, fdx, fdy, flen + ink * 0.6f, flen, 0.18f * s, 0.1f * s, phase + f, false)
        sb.fillRibbon(Glyphs._gx, Glyphs._gy, n, 0.36f, 0.06f, 0.03f, 0.95f * a)
        n = Glyphs.teardropPts(fx0, fy0, r, fdx, fdy, flen, flen, 0.18f * s, 0.1f * s, phase + f, false)
        sb.fillRibbon(Glyphs._gx, Glyphs._gy, n, 1f, 0.52f, 0.08f, a)
        if (f == 1) {
          n = Glyphs.teardropPts(fx0, fy0, r * 0.55f, fdx, fdy, flen * 0.6f, flen, 0.18f * s, 0.1f * s, phase + f, false)
          sb.fillRibbon(Glyphs._gx, Glyphs._gy, n, 1f, 0.9f, 0.36f, a)
        }
        f += 1
      }
      var e = 0
      while (e < 2) {
        val t = Glyphs.loop(tick, 0.07, e * 0.5 + proj.id * 0.21)
        val ex = jx(-0.4f, -0.6f) + fdx * t * 1.8f * s + px * (e - 0.5f) * 0.8f * s
        val ey = jy(-0.4f, -0.6f) + fdy * t * 1.8f * s
        sb.fillOval(ex, ey, 0.1f * s + 0.4f, 0.1f * s + 0.4f, 1f, 0.82f, 0.3f, (1f - t) * a, 6)
        e += 1
      }
    } else if (kind == JAW_VAMP) {
      // His far wing, in shade behind the jaws
      batWing(sb, -0.55f, -0.55f, 1.15f, 0.5f + 0.5f * Math.abs(Math.sin(phase * 1.6 + 0.4)).toFloat, ink, ir, ig, ib,
        0.2f, 0.07f, 0.18f, a)
    }
    // The ink of both jaws, filled behind
    swing(cU, sU)
    val nu = jawPts(up, _bx, _by)
    fillFat(sb, _bx, _by, nu, ink, ir, ig, ib, 0.95f * a)
    swing(cL, sL)
    val nl = jawPts(lo, _cx, _cy)
    fillFat(sb, _cx, _cy, nl, ink, ir, ig, ib, 0.95f * a)
    // Teeth into the mouth, their roots under the gums
    val tr = 1f
    val tg = if (kind == JAW_NIP) 0.86f else if (kind == JAW_SCORCH) 0.88f else 0.98f
    val tb = if (kind == JAW_NIP) 0.4f else if (kind == JAW_SCORCH) 0.42f else 0.9f
    val ti = ink * 0.55f
    swing(cU, sU)
    kind match {
      case JAW_VAMP   => teeth(sb, 5, 0.12f, 0.88f, 0.15f, 0.07f, 0x18, 0.72f, 1f, 0.06f, ti, ir, ig, ib, tr, tg, tb, a)
      case JAW_NIP    => teeth(sb, 1, 1.02f, 1.02f, 0.56f, 0.17f, 0, 0f, 1f, 0.06f, ti, ir, ig, ib, tr, tg, tb, a)
      case JAW_BITE   => teeth(sb, 5, 0.14f, 0.9f, 0.2f, 0.08f, 0x10, 0.46f, 1f, 0.06f, ti, ir, ig, ib, tr, tg, tb, a)
      case JAW_CHOMP  => teeth(sb, 6, 0.1f, 0.92f, 0.26f, 0.09f, 0, 0f, 1f, 0.06f, ti, ir, ig, ib, tr, tg, tb, a)
      case JAW_VENOM  => teeth(sb, 5, 0.12f, 0.9f, 0.18f, 0.07f, 0x10, 0.42f, 1f, 0.06f, ti, ir, ig, ib, tr, tg, tb, a)
      case JAW_SCORCH => teeth(sb, 5, 0.12f, 0.9f, 0.24f, 0.08f, 0x12, 0.4f, 1f, 0.06f, ti, ir, ig, ib, tr, tg, tb, a)
      case JAW_PINCER => teeth(sb, 3, 0.2f, 0.75f, 0.15f, 0.08f, 0, 0f, 1f, 0.07f, ti, ir, ig, ib, 0.98f, 0.66f, 0.5f, a)
      case _ =>
    }
    swing(cL, sL)
    kind match {
      case JAW_VAMP   => teeth(sb, 4, 0.16f, 0.82f, 0.18f, 0.08f, 0x8, 0.34f, -1f, -0.05f, ti, ir, ig, ib, tr, tg, tb, a)
      case JAW_NIP    => teeth(sb, 1, 0.96f, 0.96f, 0.42f, 0.15f, 0, 0f, -1f, -0.05f, ti, ir, ig, ib, tr, tg, tb, a)
      case JAW_BITE   => teeth(sb, 4, 0.16f, 0.84f, 0.18f, 0.08f, 0x8, 0.38f, -1f, -0.05f, ti, ir, ig, ib, tr, tg, tb, a)
      case JAW_CHOMP  => teeth(sb, 5, 0.12f, 0.86f, 0.24f, 0.09f, 0, 0f, -1f, -0.05f, ti, ir, ig, ib, tr, tg, tb, a)
      case JAW_VENOM  => teeth(sb, 4, 0.14f, 0.84f, 0.16f, 0.07f, 0, 0f, -1f, -0.05f, ti, ir, ig, ib, tr, tg, tb, a)
      case JAW_SCORCH => teeth(sb, 4, 0.14f, 0.84f, 0.22f, 0.08f, 0x8, 0.34f, -1f, -0.05f, ti, ir, ig, ib, tr, tg, tb, a)
      case JAW_PINCER => teeth(sb, 3, 0.25f, 0.7f, 0.15f, 0.08f, 0, 0f, -1f, -0.06f, ti, ir, ig, ib, 0.98f, 0.66f, 0.5f, a)
      case _ =>
    }
    // The jaws over the teeth's roots: glossy toward the light, deep at the rim
    var jaw = 0
    while (jaw < 2) {
      val upper = jaw == 0
      val xs = if (upper) _bx else _cx; val ys = if (upper) _by else _cy
      val n = if (upper) nu else nl
      var i = 0
      var mx = 0f; var my = 0f
      while (i < n) { mx += xs(i); my += ys(i); i += 1 }
      mx /= n; my /= n
      // Lit toward its top (the upper's round back), the lower from its middle
      if (upper) { mx = mix(mx, xs(3), 0.35f); my = mix(my, ys(3), 0.35f) }
      val lk = if (upper) 1f else 0.8f
      sb.fillFanShaded(mx, my, xs, ys, n, 0.5f,
        mix(J_BODY(c3), J_LIT(c3), lk), mix(J_BODY(c3 + 1), J_LIT(c3 + 1), lk), mix(J_BODY(c3 + 2), J_LIT(c3 + 2), lk), a,
        J_BODY(c3), J_BODY(c3 + 1), J_BODY(c3 + 2), a, J_DEEP(c3), J_DEEP(c3 + 1), J_DEEP(c3 + 2), a)
      jaw += 1
    }
    // The Vampire's bite flies on a bat's wings: the near one over the jaws
    if (kind == JAW_VAMP)
      batWing(sb, -0.9f, -0.42f, 1.35f, 0.5f + 0.5f * Math.abs(Math.sin(phase * 1.6)).toFloat, ink, ir, ig, ib,
        0.38f, 0.12f, 0.3f, a)
    // Gums along their edges (a beak's and a claw's edge is its own)
    if (kind != JAW_BEAK && kind != JAW_PINCER) {
      swing(cU, sU)
      _pvX(0) = jx(0.86f, -0.04f); _pvY(0) = jy(0.86f, -0.04f)
      _pvX(1) = jx(0.1f, -0.01f); _pvY(1) = jy(0.1f, -0.01f)
      _pvX(2) = jx(-0.8f, -0.01f); _pvY(2) = jy(-0.8f, -0.01f)
      sb.strokePolylineTapered(_pvX, _pvY, 3, 0.1f * s, 0.2f * s, J_GUM(c3), J_GUM(c3 + 1), J_GUM(c3 + 2), a, a)
      swing(cL, sL)
      _pvX(0) = jx(0.78f, 0.03f); _pvY(0) = jy(0.78f, 0.03f)
      _pvX(1) = jx(0.05f, 0.01f); _pvY(1) = jy(0.05f, 0.01f)
      _pvX(2) = jx(-0.8f, 0.01f); _pvY(2) = jy(-0.8f, 0.01f)
      sb.strokePolylineTapered(_pvX, _pvY, 3, 0.08f * s, 0.16f * s, J_GUM(c3), J_GUM(c3 + 1), J_GUM(c3 + 2), a, a)
    }
    // The light along the top of the upper jaw, a nostril, and what is its own on its face
    swing(cU, sU)
    _pvX(0) = jx(-0.78f, -0.36f); _pvY(0) = jy(-0.78f, -0.36f)
    _pvX(1) = jx(-0.26f, -0.49f); _pvY(1) = jy(-0.26f, -0.49f)
    _pvX(2) = jx(0.34f, -0.42f); _pvY(2) = jy(0.34f, -0.42f)
    sb.strokePolylineTapered(_pvX, _pvY, 3, 0.11f * s, 0.05f * s, 1f, 1f, 0.95f, 0.6f * a, 0.25f * a)
    kind match {
      case JAW_NIP | JAW_BITE | JAW_CHOMP | JAW_VENOM | JAW_SCORCH =>
        sb.fillOval(jx(0.74f, -0.26f), jy(0.74f, -0.26f), 0.07f * s + 0.5f, 0.05f * s + 0.5f, ir, ig, ib, a, 8)
      case JAW_BEAK =>
        sb.strokeLine(jx(0.1f, -0.26f), jy(0.1f, -0.26f), jx(0.36f, -0.2f), jy(0.36f, -0.2f), 0.06f * s + 0.5f, ir, ig, ib, a)
      case _ =>
    }
    if (kind == JAW_NIP) {
      // Whiskers off its nose
      val wx = jx(0.66f, -0.18f); val wy = jy(0.66f, -0.18f)
      var w = 0
      while (w < 2) {
        val ex = jx(0.4f + w * 0.12f, -0.62f + w * 0.2f); val ey = jy(0.4f + w * 0.12f, -0.62f + w * 0.2f)
        sb.strokeLine(wx, wy, ex + (ex - wx) * 0.4f, ey + (ey - wy) * 0.4f, 0.8f, 0.2f, 0.18f, 0.22f, 0.8f * a)
        w += 1
      }
    } else if (kind == JAW_VENOM || kind == JAW_SCORCH) {
      // Spots down its back
      var d = 0
      while (d < 3) {
        val lx = -0.72f + d * 0.42f; val ly = -0.4f - 0.08f * (d & 1)
        sb.fillOval(jx(lx, ly), jy(lx, ly), 0.08f * s + 0.4f, 0.065f * s + 0.4f, if (kind == JAW_VENOM) 0.96f else 1f,
          if (kind == JAW_VENOM) 0.86f else 0.56f, if (kind == JAW_VENOM) 0.3f else 0.1f, a, 8)
        d += 1
      }
    }
    // What drips off its fangs, or burns out of its throat
    if (kind == JAW_VAMP || kind == JAW_VENOM) {
      swing(cU, sU)
      val t = Glyphs.loop(tick, 0.06, proj.id * 0.29)
      val dx = jx(0.62f, 0.62f); val dy = jy(0.62f, 0.62f)
      val vr = if (kind == JAW_VAMP) 0.82f else 0.5f; val vg = if (kind == JAW_VAMP) 0.04f else 0.92f
      val vb = if (kind == JAW_VAMP) 0.08f else 0.24f
      Venoms.drop(sb, dx, dy + t * 1.2f * s, (0.13f - t * 0.04f) * s, ir, ig, ib, vr, vg, vb, (1f - t * t) * a)
    }
    // As it shuts: lines snapping off its tips
    if (shut > 0.45f) {
      val sk = (shut - 0.45f) / 0.55f
      swing(1f, 0f)
      val ox = jx(1.05f, 0f); val oy = jy(1.05f, 0f)
      var l = 0
      while (l < 3) {
        val ang = (l - 1) * 0.75f
        val c = Math.cos(ang).toFloat; val sn = Math.sin(ang).toFloat
        val ux = ndx * c - ndy * sn; val uy = ndy * c + ndx * sn
        val r0 = (0.25f + 0.3f * sk) * s; val r1 = r0 + 0.55f * s
        _pvX(0) = ox + ux * r0; _pvY(0) = oy + uy * r0; _pvX(1) = ox + ux * r1; _pvY(1) = oy + uy * r1
        sb.strokePolylineTapered(_pvX, _pvY, 2, 0.16f * s + 1.6f, 0.6f, ir, ig, ib, 0.9f * a, 0.9f * a)
        sb.strokePolylineTapered(_pvX, _pvY, 2, 0.16f * s, 0.3f, 1f, 1f, mix(gb, 1f, 0.6f), a, a)
        l += 1
      }
    }
    drawChargeCrackle(sx, sy, 1.6f * s, gr, gg, gb, a, sb, phase, proj.chargeLevel)
    if (kind == JAW_VAMP) drawReturnGhosts(sx, sy, 1.6f * s, gr, gg, gb, a, sb, proj)
  }

  // ═══════════════════════════════════════════════════════════════
  //  STINGS: the Scorpion's tail, his flung barb, a bee's
  // ═══════════════════════════════════════════════════════════════
  // The scorpion's tail, side on, from its stinger back: each segment's middle and size, in the stinger's
  // frame (its point at the origin), the root last
  private val STING_SEG_X = Array(-0.98f, -1.34f, -1.82f, -2.28f, -2.56f)
  private val STING_SEG_Y = Array(-1.04f, -1.46f, -1.62f, -1.42f, -0.98f)
  private val STING_SEG_R = Array(0.3f, 0.34f, 0.37f, 0.4f, 0.42f)

  /**
   * The Scorpion's sting: its tail side on, arched over its back, striking: a chain of armoured beads
   * growing toward its root, each inked over the last and lit on its top, the glossy venom bulb, and the
   * hooked stinger, green at its point as his is, on the hitbox, venom beading on it; a star bursting where
   * it lands, arcs of its swing. It was a smooth tube with stripes, a shrimp.
   */
  private[projectiles] def scorpionSting(vr: Float, vg: Float, vb: Float): GLProjectileRenderers.Renderer =
    (proj, sx, sy, sb, tick) => {
      val phase = (tick + proj.id * 31) * 0.4
      computeAllDynamics(proj, vr, vg, vb, phase)
      val a = dynAlpha
      val ds = Math.min(dynScale, 1.3f)
      screenDir(proj)
      val ndx = _sdx; val ndy = _sdy
      val s = 12f * ds
      // The strike: the tail curls in a little as it lands
      val curl = 0.1f * Math.sin(Math.min(1f, _lifePct * 1.4f) * Math.PI).toFloat
      sideFrame(sx, sy, ndx, ndy, s)
      val ir = 0.24f; val ig = 0.06f; val ib = 0.02f
      val ink = 0.08f * s + 1.3f

      // The arcs of its swing, outside the arch
      var k = 0
      while (k < 2) {
        val o = 0.55f + k * 0.3f
        _pvX(0) = tx(-2.8f - o * 0.2f, -1.2f - o); _pvY(0) = ty(-2.8f - o * 0.2f, -1.2f - o)
        _pvX(1) = tx(-1.7f, -2.0f - o * 0.7f); _pvY(1) = ty(-1.7f, -2.0f - o * 0.7f)
        _pvX(2) = tx(-0.5f + o * 0.3f, -1.5f - o * 0.6f); _pvY(2) = ty(-0.5f + o * 0.3f, -1.5f - o * 0.6f)
        sb.strokePolylineTapered(_pvX, _pvY, 3, 0.04f * s, 0.2f * s, 1f, 0.92f, 0.8f, 0.15f * a, (0.7f - k * 0.2f) * a)
        k += 1
      }
      // The star where it strikes
      val pk = strikeK(0.55f)
      if (pk > 0.05f)
        burst(sb, sx + ndx * 0.3f * s, sy + ndy * 0.3f * s, (0.7f + 0.55f * pk) * s, 6, (phase * 0.13).toFloat, proj.id,
          ir, ig, ib, mix(vr, 1f, 0.45f), mix(vg, 1f, 0.45f), mix(vb, 1f, 0.45f), 0.9f * pk * a)
      // The armoured segments of the tail, the root first, each a capsule along the tail inked over the one
      // behind it, lit on its top
      var i = 4
      while (i >= 0) {
        val lx = STING_SEG_X(i) + curl * i * 0.25f; val ly = STING_SEG_Y(i) + curl * i * 0.12f
        // Along the tail here: toward the next segment in (the bulb past the first)
        val nx0 = if (i == 0) -0.74f else STING_SEG_X(i - 1) + curl * (i - 1) * 0.25f
        val ny0 = if (i == 0) -0.66f else STING_SEG_Y(i - 1) + curl * (i - 1) * 0.12f
        val ax = tx(nx0, ny0) - tx(lx, ly); val ay = ty(nx0, ny0) - ty(lx, ly)
        val al = Math.max(1e-3f, Math.sqrt(ax * ax + ay * ay).toFloat)
        val r = STING_SEG_R(i) * s
        val ba = if (i == 4) 0.8f * a else a
        val cx = tx(lx, ly); val cy = ty(lx, ly)
        var n = Glyphs.rotEllipsePts(cx, cy, ax / al, ay / al, r * 1.22f + ink * 0.5f, r * 0.9f + ink * 0.5f, 9)
        sb.fillPolygon(Glyphs._gx, Glyphs._gy, n, ir, ig, ib, 0.95f * ba)
        n = Glyphs.rotEllipsePts(cx, cy, ax / al, ay / al, r * 1.22f, r * 0.9f, 9)
        sb.fillPolygon(Glyphs._gx, Glyphs._gy, n, 0.9f, 0.4f, 0.14f, ba)
        // Its lit top, and its shaded underside left showing round it
        sb.fillOval(cx + KEY_LIGHT_X * r * 0.3f, cy + KEY_LIGHT_Y * r * 0.3f, r * 0.72f, r * 0.5f, 1f, 0.66f, 0.36f, ba, 6)
        i -= 1
      }
      // The stinger, hooked down off the bulb onto the hitbox, green at its point as his is
      _pvX(0) = tx(-0.86f, -0.56f); _pvY(0) = ty(-0.86f, -0.56f)
      _pvX(1) = tx(-0.38f, -0.5f); _pvY(1) = ty(-0.38f, -0.5f)
      _pvX(2) = tx(-0.04f, -0.24f); _pvY(2) = ty(-0.04f, -0.24f)
      _pvX(3) = tx(0.04f, 0.08f); _pvY(3) = ty(0.04f, 0.08f)
      sb.strokePolylineTapered(_pvX, _pvY, 4, 0.62f * s + ink, ink * 0.8f, ir, ig, ib, 0.95f * a, 0.95f * a)
      sb.strokePolylineTapered(_pvX, _pvY, 4, 0.62f * s, 0.6f, 0.22f, 0.14f, 0.12f, a, a)
      sb.strokeLine(mix(_pvX(1), _pvX(2), 0.5f), mix(_pvY(1), _pvY(2), 0.5f), _pvX(3), _pvY(3), 0.18f * s, vr, vg, vb, a)
      sb.strokeLine(_pvX(0), _pvY(0), _pvX(2), _pvY(2), 0.08f * s + 0.3f, 0.86f, 0.84f, 0.8f, 0.85f * a)
      // The venom bulb, glossy
      val n = sideOval(-0.74f, -0.66f, 0.5f, 0.38f, -0.55f, 10)
      fillFat(sb, _bx, _by, n, ink * 0.5f, ir, ig, ib, 0.95f * a)
      var q = 0
      while (q < n) { Glyphs._gx(q) = _bx(q); Glyphs._gy(q) = _by(q); q += 1 }
      val bcx = tx(-0.74f, -0.66f); val bcy = ty(-0.74f, -0.66f)
      sb.fillPolygon(Glyphs._gx, Glyphs._gy, n, 0.95f, 0.5f, 0.16f, a)
      sb.fillOval(bcx + KEY_LIGHT_X * 0.1f * s, bcy + KEY_LIGHT_Y * 0.1f * s, 0.34f * s, 0.24f * s, 1f, 0.74f, 0.44f, a, 9)
      sb.fillOval(bcx + KEY_LIGHT_X * 0.22f * s, bcy + KEY_LIGHT_Y * 0.2f * s, 0.12f * s, 0.07f * s, 1f, 1f, 1f, 0.9f * a, 6)
      // Venom beading on its point, and dripping
      val bead = 0.5f + 0.5f * Math.sin(phase * 1.3).toFloat
      // (drawn falling off it and growing back)
      val t = Glyphs.loop(tick, 0.05, proj.id * 0.17)
      Venoms.drop(sb, sx, sy + (0.16f + t * t * 1.4f) * s, (0.11f + 0.05f * bead) * (1f - 0.4f * t) * s, ir, ig, ib, vr, vg, vb,
        (1f - t * t) * a)
      drawChargeCrackle(sx, sy, 1.6f * s, vr, vg, vb, a, sb, phase, proj.chargeLevel)
    }

  /**
   * The Scorpion's Paralytic Sting, flung: his barb flying point first, the glossy bulb and the hooked
   * stinger on the hitbox, crackling with the venom that stops a body dead, a jagged streak of it behind,
   * sparks jumping off it. It was his whole tail, flying free.
   */
  private[projectiles] def drawFlungBarb(proj: Projectile, sx: Float, sy: Float, sb: ShapeBatch, tick: Int): Unit = {
    val phase = (tick + proj.id * 31) * 0.4
    val vr = 1f; val vg = 0.88f; val vb = 0.3f
    computeAllDynamics(proj, vr, vg, vb, phase)
    val a = dynAlpha
    val ds = Math.min(dynScale, 1.3f)
    screenDir(proj)
    val ndx = _sdx; val ndy = _sdy
    val px = -ndy; val py = ndx
    val s = 12.5f * ds
    val ir = 0.24f; val ig = 0.08f; val ib = 0.02f
    val ink = 0.08f * s + 1.3f
    // Streaks of its flight, and drops of the venom flung off behind it
    var k = 0
    while (k < 2) {
      val off = (k * 2 - 1) * 0.4f * s
      val x0 = sx - ndx * 1.7f * s + px * off; val y0 = sy - ndy * 1.7f * s + py * off
      streak(sb, x0, y0, x0 - ndx * 1.9f * s, y0 - ndy * 1.9f * s, 0.22f * s, 1f, 0.95f, 0.7f, 0.75f * a)
      k += 1
    }
    var d = 0
    while (d < 2) {
      val t = Glyphs.loop(tick, 0.06, d * 0.5 + proj.id * 0.23)
      val lat = (d * 2 - 1) * (0.25f + t * 0.4f) * s
      Venoms.drop(sb, sx - ndx * (1.6f + t * 2.2f) * s + px * lat, sy - ndy * (1.6f + t * 2.2f) * s + py * lat + t * t * 0.6f * s,
        (0.13f - t * 0.05f) * s, ir, ig, ib, vr, vg, vb, (1f - t) * a)
      d += 1
    }
    // Sparks jumping off it all round, struck anew a few times a second: what stops a body dead
    val seed = proj.id * 13 + tick / 3
    var j = 0
    while (j < 3) {
      val an = phase * 1.7 + j * 2.09
      val bx = sx - ndx * 0.8f * s; val by = sy - ndy * 0.8f * s
      val c = Math.cos(an).toFloat; val sn = Math.sin(an).toFloat
      val r0 = 0.75f * s; val r1 = 1.7f * s
      val mx = bx + c * (r0 + r1) * 0.5f - sn * hash2(seed, j + 9) * 0.25f * s
      val my = by + sn * (r0 + r1) * 0.5f * 0.8f + c * hash2(seed, j + 19) * 0.25f * s
      _pvX(0) = bx + c * r0; _pvY(0) = by + sn * r0 * 0.8f; _pvX(1) = mx; _pvY(1) = my
      _pvX(2) = bx + c * r1; _pvY(2) = by + sn * r1 * 0.8f
      sb.strokePolylineTapered(_pvX, _pvY, 3, 0.26f * s + 1.8f, 1.6f, vr * 0.3f, vg * 0.22f, vb * 0.1f, 0.9f * a, 0.6f * a)
      sb.strokePolylineTapered(_pvX, _pvY, 3, 0.26f * s, 0.6f, 1f, 0.96f, 0.5f, a, 0.75f * a)
      j += 1
    }
    sideFrame(sx, sy, ndx, ndy, s)
    // The stinger hooked forward off the bulb onto the hitbox
    _pvX(0) = tx(-1.05f, -0.3f); _pvY(0) = ty(-1.05f, -0.3f)
    _pvX(1) = tx(-0.5f, -0.46f); _pvY(1) = ty(-0.5f, -0.46f)
    _pvX(2) = tx(-0.08f, -0.28f); _pvY(2) = ty(-0.08f, -0.28f)
    _pvX(3) = tx(0.04f, 0.08f); _pvY(3) = ty(0.04f, 0.08f)
    sb.strokePolylineTapered(_pvX, _pvY, 4, 0.78f * s + ink, ink * 0.8f, ir, ig, ib, 0.95f * a, 0.95f * a)
    sb.strokePolylineTapered(_pvX, _pvY, 4, 0.78f * s, 0.6f, 0.22f, 0.14f, 0.12f, a, a)
    sb.strokeLine(mix(_pvX(1), _pvX(2), 0.5f), mix(_pvY(1), _pvY(2), 0.5f), _pvX(3), _pvY(3), 0.18f * s, vr, vg, vb, a)
    sb.strokeLine(_pvX(0), _pvY(0), _pvX(2), _pvY(2), 0.07f * s + 0.3f, 0.84f, 0.82f, 0.8f, 0.85f * a)
    // The bulb, glossy orange, crackling
    val n = sideOval(-1.25f, -0.12f, 0.5f, 0.4f, -0.15f, 14)
    fillFat(sb, _bx, _by, n, ink * 0.5f, ir, ig, ib, 0.95f * a)
    var q = 0
    while (q < n) { Glyphs._gx(q) = _bx(q); Glyphs._gy(q) = _by(q); q += 1 }
    val bcx = tx(-1.25f, -0.12f); val bcy = ty(-1.25f, -0.12f)
    Venoms.gloss(sb, bcx, bcy, n, 0.5f * s, 0.4f * s, 0.55f, 1f, 0.84f, 0.5f, 0.95f, 0.52f, 0.16f, 0.68f, 0.26f, 0.07f, a)
    // Its venom glowing in a band round the bulb, crackling
    val gl = 0.75f + 0.25f * Math.sin(phase * 3.0).toFloat
    sb.strokeLine(tx(-1.36f, -0.48f), ty(-1.36f, -0.48f), tx(-1.14f, 0.26f), ty(-1.14f, 0.26f), 0.16f * s, vr, vg, vb, gl * a)
    Venoms.shine(sb, bcx, bcy, 0.48f * s, 0.38f * s, a)
    Venoms.drop(sb, sx, sy + 0.14f * s, 0.11f * s, ir, ig, ib, vr, vg, vb, a)
    drawChargeCrackle(sx, sy, 1.6f * s, vr, vg, vb, a, sb, phase, proj.chargeLevel)
  }

  /**
   * A giant bee's sting: its rear jabbing in, side on, the striped glossy abdomen, a fuzzy thorax, its
   * wings a blur over it, the black stinger on the hitbox with a drop of venom; a star where it lands.
   * It was the Scorpion's tail in yellow.
   */
  private[projectiles] def drawBeeSting(proj: Projectile, sx: Float, sy: Float, sb: ShapeBatch, tick: Int): Unit = {
    val phase = (tick + proj.id * 31) * 0.4
    computeAllDynamics(proj, 0.98f, 0.82f, 0.2f, phase)
    val a = dynAlpha
    val ds = Math.min(dynScale, 1.3f)
    screenDir(proj)
    val ndx = _sdx; val ndy = _sdy
    val px = -ndy; val py = ndx
    val s = 10.5f * ds
    sideFrame(sx, sy, ndx, ndy, s)
    val ir = 0.12f; val ig = 0.08f; val ib = 0.02f
    val ink = 0.08f * s + 1.3f
    var k = 0
    while (k < 2) {
      val off = (k * 2 - 1) * 0.5f * s
      val x0 = sx - ndx * 2.4f * s + px * off; val y0 = sy - ndy * 2.4f * s + py * off
      streak(sb, x0, y0, x0 - ndx * 1.8f * s, y0 - ndy * 1.8f * s, 0.24f * s, 1f, 0.96f, 0.7f, 0.7f * a)
      k += 1
    }
    val pk = strikeK(0.55f)
    if (pk > 0.05f)
      burst(sb, sx, sy, (0.85f + 0.65f * pk) * s, 6, (phase * 0.13).toFloat, proj.id, 0.3f, 0.2f, 0.02f,
        1f, 0.92f, 0.5f, 0.9f * pk * a)
    // The thorax behind, fuzzy black
    val thx = tx(-2.3f, -0.62f); val thy = ty(-2.3f, -0.62f)
    sb.fillOval(thx, thy, 0.46f * s + ink * 0.5f, 0.42f * s + ink * 0.5f, ir, ig, ib, 0.95f * a, 12)
    sb.fillOval(thx, thy, 0.46f * s, 0.42f * s, 0.26f, 0.2f, 0.1f, a, 12)
    sb.fillOval(thx + KEY_LIGHT_X * 0.12f * s, thy + KEY_LIGHT_Y * 0.12f * s, 0.24f * s, 0.2f * s, 0.98f, 0.8f, 0.24f, a, 8)
    // The abdomen, glossy, striped across, pointing down onto its sting
    val tilt = 0.42f
    val n = sideOval(-1.2f, -0.42f, 0.95f, 0.62f, tilt, 14)
    fillFat(sb, _bx, _by, n, ink * 0.5f, ir, ig, ib, 0.95f * a)
    // The stinger, out of its tip
    _polyXs3(0) = tx(-0.42f, -0.18f); _polyYs3(0) = ty(-0.42f, -0.18f)
    _polyXs3(1) = tx(-0.26f, 0.1f); _polyYs3(1) = ty(-0.26f, 0.1f)
    _polyXs3(2) = tx(0.04f, 0.04f); _polyYs3(2) = ty(0.04f, 0.04f)
    fillFat(sb, _polyXs3, _polyYs3, 3, ink * 0.5f, ir, ig, ib, 0.95f * a)
    sb.fillPolygon(_polyXs3, _polyYs3, 3, 0.16f, 0.12f, 0.1f, a)
    var q = 0
    while (q < n) { Glyphs._gx(q) = _bx(q); Glyphs._gy(q) = _by(q); q += 1 }
    val acx = tx(-1.2f, -0.42f); val acy = ty(-1.2f, -0.42f)
    Venoms.gloss(sb, acx, acy, n, 0.95f * s, 0.62f * s, 0.55f, 1f, 0.94f, 0.5f, 1f, 0.78f, 0.12f, 0.8f, 0.5f, 0.04f, a)
    // Its black stripes, across the abdomen
    val ct = Math.cos(tilt).toFloat; val st = Math.sin(tilt).toFloat
    var b = 0
    while (b < 3) {
      val ex = -0.5f + b * 0.42f
      val hy = 0.62f * Math.sqrt(Math.max(0f, 1f - (ex / 0.95f) * (ex / 0.95f))).toFloat * 0.92f
      val x0 = -1.2f + ex * ct + hy * st; val y0 = -0.42f + ex * st - hy * ct
      val x1 = -1.2f + ex * ct - hy * st; val y1 = -0.42f + ex * st + hy * ct
      sb.strokeLine(tx(x0, y0), ty(x0, y0), tx(x1, y1), ty(x1, y1), 0.2f * s, 0.16f, 0.1f, 0.04f, a)
      b += 1
    }
    Venoms.shine(sb, acx, acy, 0.9f * s, 0.56f * s, a)
    // Its wings, a blur beating over its back
    val beat = 0.6f + 0.4f * Math.abs(Math.sin(phase * 3.1)).toFloat
    var w = 0
    while (w < 2) {
      val wcx = tx(-1.9f + w * 0.35f, -1.25f - w * 0.1f); val wcy = ty(-1.9f + w * 0.35f, -1.25f - w * 0.1f)
      sb.fillOval(wcx, wcy, 0.5f * s * beat + 1.2f, 0.32f * s + 1.2f, 0.2f, 0.26f, 0.36f, 0.6f * a, 12)
      sb.fillOval(wcx, wcy, 0.5f * s * beat, 0.32f * s, 0.86f, 0.95f, 1f, 0.72f * a, 12)
      w += 1
    }
    Venoms.drop(sb, sx, sy + 0.14f * s, 0.1f * s, ir, ig, ib, 0.98f, 0.82f, 0.2f, a)
    drawChargeCrackle(sx, sy, 1.6f * s, 0.98f, 0.82f, 0.2f, a, sb, phase, proj.chargeLevel)
  }

  // ═══════════════════════════════════════════════════════════════
  //  HORNS: the Minotaur's gore, and the mobs' (a boar's, a stag's, a ram's, a satyr's)
  // ═══════════════════════════════════════════════════════════════
  final val HORN_MINOTAUR = 0  // ivory with growth rings, his gold band at its root
  final val HORN_BEAST = 1     // the mobs': dark horn, smaller
  private final val HORN_M = 7
  // The horn's half-width at each of its stations, root to point
  private val HORN_W: Array[Float] = Array.tabulate(HORN_M)(i => 0.44f * Math.pow(1f - i / (HORN_M - 1f), 0.8).toFloat + 0.015f)

  /**
   * A horn goring point first, its point on the hitbox and bowing up the screen whichever way it flies:
   * one curved band from its broad root to its point, inked round, lit along its top and shaded under,
   * darkening toward its point, ridged with growth rings; the Minotaur's ivory with his gold band at its
   * root. Arcs of the toss sweep over it, a star bursts at its point as it lands, and dust is kicked up
   * behind. It was a horn among three ghosts of itself in a haze.
   */
  private[projectiles] def goreHorn(kind: Int): GLProjectileRenderers.Renderer =
    (proj, sx, sy, sb, tick) => drawGoreHorn(kind, proj, sx, sy, sb, tick)

  private def drawGoreHorn(kind: Int, proj: Projectile, sx: Float, sy: Float, sb: ShapeBatch, tick: Int): Unit = {
    val phase = (tick + proj.id * 37) * 0.3
    val mino = kind == HORN_MINOTAUR
    val gr = if (mino) 1f else 0.86f; val gg = if (mino) 0.84f else 0.7f; val gb = if (mino) 0.5f else 0.5f
    computeAllDynamics(proj, gr, gg, gb, phase)
    val a = dynAlpha
    val ds = Math.min(dynScale, 1.3f)
    val s = (if (mino) 19f else 15f) * ds
    screenDir(proj)
    val ndx = _sdx; val ndy = _sdy
    // Bows up the screen whichever way it flies: local -y up
    val flip = if (ndx < -0.05f) -1f else 1f
    _tfx = ndx * s; _tfy = ndy * s; _tqx = -ndy * s * flip; _tqy = ndx * s * flip
    _tox = sx; _toy = sy
    val ir = if (mino) 0.24f else 0.16f; val ig = if (mino) 0.16f else 0.1f; val ib = if (mino) 0.08f else 0.06f
    val ink = 0.1f * s + 1.2f

    // Dust kicked up behind, inked puffs
    var d = 0
    while (d < 3) {
      val t = Glyphs.loop(tick, 0.05, d / 3.0 + proj.id * 0.11)
      val cx = tx(-2.6f - t * 1.6f, 0.9f + hash2(proj.id, d) * 0.35f); val cy = ty(-2.6f - t * 1.6f, 0.9f + hash2(proj.id, d) * 0.35f) - t * 0.5f * s
      val rr = (0.22f + t * 0.3f) * s
      sb.fillOval(cx, cy, rr + 1f, rr * 0.75f + 1f, 0.3f, 0.24f, 0.16f, 0.75f * (1f - t) * a, 10)
      sb.fillOval(cx, cy, rr, rr * 0.75f, 0.8f, 0.72f, 0.58f, (1f - t) * a, 10)
      d += 1
    }
    // Arcs of the toss sweeping over it
    var k = 0
    while (k < 2) {
      val o = 0.5f + k * 0.42f
      _pvX(0) = tx(-2.9f, -0.1f - o * 0.6f); _pvY(0) = ty(-2.9f, -0.1f - o * 0.6f)
      _pvX(1) = tx(-1.5f, -0.6f - o); _pvY(1) = ty(-1.5f, -0.6f - o)
      _pvX(2) = tx(-0.2f, -0.6f - o * 0.7f); _pvY(2) = ty(-0.2f, -0.6f - o * 0.7f)
      sb.strokePolylineTapered(_pvX, _pvY, 3, 0.04f * s, 0.18f * s, 1f, 0.95f, 0.84f, 0.1f * a, (0.75f - k * 0.25f) * a)
      k += 1
    }
    // The star at its point as it lands
    val pk = strikeK(0.55f)
    if (pk > 0.05f)
      burst(sb, sx + ndx * 0.45f * s, sy + ndy * 0.45f * s, (0.55f + 0.45f * pk) * s, 7, (phase * 0.15).toFloat, proj.id,
        ir, ig, ib, 1f, 0.92f, 0.62f, 0.9f * pk * a)
    // The horn: a band from its root (-2.6, 0.5) to its point at the hitbox, its top edge first
    val m = HORN_M
    var i = 0
    while (i < m) {
      val t = i / (m - 1f)
      val lx = -2.6f * (1f - t); val ly = 0.5f * (1f - t * t)
      // Along it: (2.6, 1.0 t) normalised; up from it: (y', -x') turned so -y is up
      val dx = 2.6f; val dy = -t
      val dl = Math.sqrt(dx * dx + dy * dy).toFloat
      val nx = dy / dl; val ny = -dx / dl
      val hw = HORN_W(i)
      val hi = hw + ink / s * 0.5f
      // Outer (top) run, then the under run reversed; the ink a band pushed out, past the point too
      Glyphs._gx(i) = tx(lx + nx * hw, ly + ny * hw); Glyphs._gy(i) = ty(lx + nx * hw, ly + ny * hw)
      Glyphs._gx(2 * m - 1 - i) = tx(lx - nx * hw, ly - ny * hw); Glyphs._gy(2 * m - 1 - i) = ty(lx - nx * hw, ly - ny * hw)
      val ex = if (i == m - 1) 0.06f else 0f
      _bx(i) = tx(lx + nx * hi + ex, ly + ny * hi); _by(i) = ty(lx + nx * hi + ex, ly + ny * hi)
      _bx(2 * m - 1 - i) = tx(lx - nx * hi + ex, ly - ny * hi); _by(2 * m - 1 - i) = ty(lx - nx * hi + ex, ly - ny * hi)
      i += 1
    }
    val n = 2 * m
    sb.fillRibbon(_bx, _by, n, ir, ig, ib, 0.95f * a)
    // Its root: a round end in the ink
    val rx = tx(-2.6f, 0.5f); val ry = ty(-2.6f, 0.5f)
    sb.fillOval(rx, ry, 0.46f * s + ink * 0.5f, 0.46f * s + ink * 0.5f, ir, ig, ib, 0.95f * a, 12)
    val lr = if (mino) 1f else 0.8f; val lg = if (mino) 0.97f else 0.7f; val lb = if (mino) 0.88f else 0.56f
    val dr = if (mino) 0.8f else 0.5f; val dg = if (mino) 0.68f else 0.4f; val db = if (mino) 0.5f else 0.3f
    sb.fillOval(rx, ry, 0.46f * s, 0.46f * s, dr, dg, db, a, 12)
    sb.fillRibbonGradient(Glyphs._gx, Glyphs._gy, n, lr, lg, lb, a, dr, dg, db, a)
    // Darker toward its point: the last third over it
    var j = 0
    while (j < 3) {
      val src = m - 3 + j
      _cx(j) = Glyphs._gx(src); _cy(j) = Glyphs._gy(src)
      _cx(5 - j) = Glyphs._gx(2 * m - 1 - src); _cy(5 - j) = Glyphs._gy(2 * m - 1 - src)
      j += 1
    }
    sb.fillRibbonGradient(_cx, _cy, 6, if (mino) 0.66f else 0.42f, if (mino) 0.56f else 0.33f, if (mino) 0.42f else 0.24f,
      0.85f * a, if (mino) 0.42f else 0.26f, if (mino) 0.33f else 0.2f, if (mino) 0.24f else 0.14f, 0.85f * a)
    // Growth rings across it near its root
    var r = 0
    while (r < 3) {
      val src = 1 + r
      sb.strokeLine(Glyphs._gx(src), Glyphs._gy(src), Glyphs._gx(2 * m - 1 - src), Glyphs._gy(2 * m - 1 - src),
        0.07f * s, dr * 0.75f, dg * 0.75f, db * 0.75f, 0.9f * a)
      r += 1
    }
    // The light along its top
    _pvX(0) = mix(Glyphs._gx(1), Glyphs._gx(2 * m - 2), 0.22f); _pvY(0) = mix(Glyphs._gy(1), Glyphs._gy(2 * m - 2), 0.22f)
    _pvX(1) = mix(Glyphs._gx(3), Glyphs._gx(2 * m - 4), 0.22f); _pvY(1) = mix(Glyphs._gy(3), Glyphs._gy(2 * m - 4), 0.22f)
    _pvX(2) = mix(Glyphs._gx(m - 2), Glyphs._gx(m + 1), 0.3f); _pvY(2) = mix(Glyphs._gy(m - 2), Glyphs._gy(m + 1), 0.3f)
    sb.strokePolylineTapered(_pvX, _pvY, 3, 0.12f * s, 0.04f * s, 1f, 1f, 0.96f, 0.9f * a, 0.4f * a)
    if (mino) {
      // His gold band round its root, inked
      val bx0 = Glyphs._gx(0); val by0 = Glyphs._gy(0); val bx1 = Glyphs._gx(n - 1); val by1 = Glyphs._gy(n - 1)
      val ax0 = mix(bx0, Glyphs._gx(1), 0.55f); val ay0 = mix(by0, Glyphs._gy(1), 0.55f)
      val ax1 = mix(bx1, Glyphs._gx(n - 2), 0.55f); val ay1 = mix(by1, Glyphs._gy(n - 2), 0.55f)
      _polyXs4(0) = bx0; _polyYs4(0) = by0; _polyXs4(1) = ax0; _polyYs4(1) = ay0
      _polyXs4(2) = ax1; _polyYs4(2) = ay1; _polyXs4(3) = bx1; _polyYs4(3) = by1
      fillFat(sb, _polyXs4, _polyYs4, 4, ink * 0.5f, ir, ig, ib, 0.95f * a)
      sb.fillPolygon(_polyXs4, _polyYs4, 4, 1f, 0.76f, 0.22f, a)
      sb.strokeLine(mix(bx0, ax0, 0.5f), mix(by0, ay0, 0.5f), mix(bx0, bx1, 0.35f) * 0.5f + mix(ax0, ax1, 0.35f) * 0.5f,
        mix(by0, by1, 0.35f) * 0.5f + mix(ay0, ay1, 0.35f) * 0.5f, 0.08f * s, 1f, 0.96f, 0.66f, 0.9f * a)
    }
    // A glint at its point
    Shafts.glint(sb, tx(-0.25f, -0.06f), ty(-0.25f, -0.06f), (0.32f + 0.12f * Math.sin(phase * 0.8).toFloat) * s,
      1f, 1f, 0.94f, 0.85f * a)
    drawChargeCrackle(sx, sy, s * 0.6f, gr, gg, gb, a, sb, phase, proj.chargeLevel)
    drawReturnGhosts(sx, sy, s * 0.5f, gr, gg, gb, a, sb, proj)
  }

  // ═══════════════════════════════════════════════════════════════
  //  CLAW MARKS: the Wolf's, the Bear's, Fenrir's, the Ghoul's, the Shark's, the Mantis's, the mobs'
  // ═══════════════════════════════════════════════════════════════
  final val RAKE_SPARKS = 0  // white sparks off the claws
  final val RAKE_BLOOD = 1   // drops of blood, falling
  final val RAKE_ICHOR = 2   // the Ghoul's green ichor, falling
  final val RAKE_SPRAY = 3   // sea spray
  final val RAKE_DUST = 4    // the Bear's dust and fur
  final val RAKE_FROST = 5   // the Wolf's frost, glinting

  /**
   * Claws raked through the air: `n` slashes, pointed at both ends and widest toward their head, slanting
   * across the way they fly side by side (`///`), each swept out from one end to the other as the swipe
   * begins, the claw that cuts it hooked at its head — slanted, not upright, and only a little curved, or a
   * set of them is `)))`, which says sound — or, `cross`, two sets of them crossed in an X. Each inked by
   * its band fattened and filled behind, its colour (er, eg, eb) deepening to (ir, ig, ib)'s at its back,
   * white-hot along its leading edge into (cr, cg, cb); streaks of the swipe behind them, a star where it
   * strikes, and what it tears off (`bits`: RAKE_*). `jag` tears them ragged (the Ghoul's). `size` scales
   * the whole. It was four straight red bars side by side (a bundle of dynamite), then lenses in a glow.
   */
  private[projectiles] def clawRake(n: Int, cross: Boolean, jag: Float, size: Float,
                                    er: Float, eg: Float, eb: Float, cr: Float, cg: Float, cb: Float,
                                    ir: Float, ig: Float, ib: Float, bits: Int): GLProjectileRenderers.Renderer =
    (proj, sx, sy, sb, tick) => {
      val phase = (tick + proj.id * 29) * 0.4
      computeAllDynamics(proj, er, eg, eb, phase)
      val a = dynAlpha
      val ds = Math.min(dynScale, 1.3f)
      screenDir(proj)
      val ndx = _sdx; val ndy = _sdy
      val px = -ndy; val py = ndx
      // A swipe as tall as whoever swung it
      val s = size * ds * 1.65f
      // Swept out as the swipe begins, each claw a beat after the one before
      val sweep = 0.4f + _lifePct * 3.2f
      val sets = if (cross) 2 else 1
      val dr = mix(er, ir, 0.55f); val dg = mix(eg, ig, 0.55f); val db = mix(eb, ib, 0.55f)
      val inkW = 0.09f * s + 1.1f

      // Streaks of the swipe behind each claw
      var k = 0
      while (k < Math.min(n * sets, 4)) {
        val off = (k - (Math.min(n * sets, 4) - 1) * 0.5f) * 0.72f * s
        val x0 = sx - ndx * 0.9f * s + px * off; val y0 = sy - ndy * 0.9f * s + py * off
        streak(sb, x0, y0, x0 - ndx * (1.6f + 0.35f * (k & 1)) * s, y0 - ndy * (1.6f + 0.35f * (k & 1)) * s, 0.2f * s,
          mix(er, 1f, 0.65f), mix(eg, 1f, 0.65f), mix(eb, 1f, 0.65f), 0.8f * a)
        k += 1
      }
      // What it tears off, streaming back
      var i = 0
      while (i < 4) {
        val t = Glyphs.loop(tick, 0.06, i / 4.0 + proj.id * 0.13)
        val lat = hash2(proj.id + 3, i) * 1.1f * s
        val bx = sx - ndx * (0.6f * s + t * 2.8f * s) + px * lat
        val by = sy - ndy * (0.6f * s + t * 2.8f * s) + py * lat + (if (bits == RAKE_BLOOD || bits == RAKE_ICHOR) t * t * 0.9f * s else 0f)
        val fa = (1f - t) * a
        bits match {
          case RAKE_BLOOD =>
            Venoms.drop(sb, bx, by, (0.14f + (1f - t) * 0.1f) * s, 0.22f, 0.01f, 0.02f, 0.78f, 0.04f, 0.06f, fa)
          case RAKE_ICHOR =>
            Venoms.drop(sb, bx, by, (0.14f + (1f - t) * 0.1f) * s, ir, ig, ib, mix(er, 0.4f, 0.3f), mix(eg, 0.8f, 0.3f),
              mix(eb, 0.2f, 0.3f), fa)
          case RAKE_SPRAY =>
            Venoms.drop(sb, bx, by, (0.1f + (1f - t) * 0.1f) * s, 0.1f, 0.25f, 0.45f, 0.86f, 0.95f, 1f, fa)
          case RAKE_DUST =>
            // Tufts of fur torn loose, tumbling
            val rot = phase * 0.7 + i * 1.9
            val c = Math.cos(rot).toFloat * 0.32f * s; val sn = Math.sin(rot).toFloat * 0.32f * s
            _pvX(0) = bx - c; _pvY(0) = by - sn * 0.6f; _pvX(1) = bx + c; _pvY(1) = by + sn * 0.6f
            sb.strokePolylineTapered(_pvX, _pvY, 2, 0.16f * s + 1.8f, 1.2f, ir, ig, ib, 0.85f * fa, 0.85f * fa)
            sb.strokePolylineTapered(_pvX, _pvY, 2, 0.16f * s, 0.4f, mix(er, 0.5f, 0.4f), mix(eg, 0.32f, 0.4f),
              mix(eb, 0.16f, 0.4f), fa, fa)
          case RAKE_FROST =>
            Shafts.glint(sb, bx, by, (0.22f + (1f - t) * 0.16f) * s, 0.9f, 0.97f, 1f, fa)
          case _ =>
            streak(sb, bx, by, bx - ndx * 0.7f * s, by - ndy * 0.7f * s, 0.16f * s, mix(er, 1f, 0.6f), mix(eg, 1f, 0.6f),
              mix(eb, 1f, 0.6f), 0.9f * fa)
        }
        i += 1
      }
      // The star of the swipe as it begins, behind the claws
      val pk = strikeK(0.45f)
      if (pk > 0.05f)
        burst(sb, sx, sy, (0.7f + 0.9f * pk) * s, 7, (phase * 0.12).toFloat, proj.id, ir, ig, ib,
          mix(er, 1f, 0.45f), mix(eg, 1f, 0.45f), mix(eb, 1f, 0.45f), 0.85f * pk * a)
      // The claws, each a cut of its own with the claw at its head
      k = 0
      while (k < n * sets) {
        val set = k / n; val j = k % n
        val tilt = if (cross) (if (set == 0) 0.95f else -0.95f) else 0.78f
        val shown = clampF(sweep - j * 0.28f - set * 0.2f, 0f, 1f)
        // The middle claw of a set the longest, as a paw's is
        rakePts(sx, sy, ndx, ndy, s, n, j, tilt, jag, proj.id + k, shown,
          if (cross) 1.25f else if (n >= 3 && j != n / 2) 0.86f else 1.08f)
        if (_rakeN >= 2) clawBand(sb, _rakeN, ndx, ndy, inkW, s, ir, ig, ib, dr, dg, db, er, eg, eb, cr, cg, cb, a,
          if (cross) 0f else shown)
        k += 1
      }
      drawChargeCrackle(sx, sy, 1.6f * s, er, eg, eb, a, sb, phase, proj.chargeLevel)
    }

  // The last claw laid by rakePts: how many points, and each one's width
  private var _rakeN = 0
  private val _rakeW = new Array[Float](12)
  private final val RAKE_PTS = 7
  // A claw's width at each of its points, nothing at either end and widest past its middle toward its head
  private val RAKE_W: Array[Float] = Array.tabulate(RAKE_PTS) { q =>
    val pr = q / (RAKE_PTS - 1f)
    if (q == 0 || q == RAKE_PTS - 1) 0f else Math.sin(Math.pow(pr, 0.8) * Math.PI).toFloat * (0.75f + 0.4f * pr)
  }

  /**
   * Claw `j` of `n` into _pvX/_pvY and _rakeW: a curve `1.25 * len` either side of its middle, at `tilt`
   * radians to the way it flies, bulging forward, the claws stacked one behind another, only the first
   * `shown` of it swept out yet. Pointed at both ends, widest toward its head (the end being swept out).
   */
  private def rakePts(sx: Float, sy: Float, ndx: Float, ndy: Float, s: Float, n: Int, j: Int, tilt: Float,
                      jag: Float, seed: Int, shown: Float, len: Float): Unit = {
    _rakeN = 0
    if (shown <= 0.02f) return
    val ct = Math.cos(tilt).toFloat; val st = Math.sin(tilt).toFloat
    // Along the claw and across it (toward the way it flies), on screen
    val cx = ndx * ct - ndy * st; val cy = ndy * ct + ndx * st
    var nx = cy; var ny = -cx
    if (nx * ndx + ny * ndy < 0f) { nx = -nx; ny = -ny }
    val off = (j - (n - 1) * 0.5f) * 0.8f * s
    val mx = sx + nx * off; val my = sy + ny * off
    val half = 1.25f * len * s
    val wk = 0.5f * s * (if (len > 1f) 1.12f else 1f)
    var q = 0
    while (q < RAKE_PTS) {
      val u = q / (RAKE_PTS - 1f) * shown
      val along = (u - 0.5f) * 2f * half
      val bulge = Math.sin(u * Math.PI).toFloat * 0.3f * s
      val tear = if (jag > 0f && q > 0 && q < RAKE_PTS - 1) (if ((q & 1) == 0) jag else -jag) * s * (0.6f + 0.4f * Glyphs.hash01(seed, q)) else 0f
      _pvX(q) = mx + cx * along + nx * (bulge + tear)
      _pvY(q) = my + cy * along + ny * (bulge + tear)
      // Widest past its middle toward the head, nothing at either end
      _rakeW(q) = RAKE_W(q) * wk
      q += 1
    }
    _rakeN = RAKE_PTS
  }

  /**
   * Paint the claw laid by rakePts (`m` points in _pvX/_pvY, `_rakeW` wide): its ink, a band fattened by
   * `inkW` and drawn out past both its ends, filled behind; its body from its colour at its leading edge to
   * the deep one at its back; a hot band white along its leading edge; and, once it is swept out, the claw
   * that cuts it hooked at its head. 3 ribbons and a stroke, where a smear, a stroked outline, a body, a
   * hot band and an edge line were five.
   */
  private def clawBand(sb: ShapeBatch, m: Int, ndx: Float, ndy: Float, inkW: Float, s: Float,
                       ir: Float, ig: Float, ib: Float, dr: Float, dg: Float, db: Float,
                       mr: Float, mg: Float, mb: Float, hr: Float, hg: Float, hb: Float, a: Float, shown: Float): Unit = {
    val chx = _pvX(m - 1) - _pvX(0); val chy = _pvY(m - 1) - _pvY(0)
    val side = if (-chy * ndx + chx * ndy >= 0f) 1f else -1f
    val n = 2 * m
    val gx = Glyphs._gx; val gy = Glyphs._gy
    var i = 0
    var tex = 0f; var tey = 0f
    while (i < m) {
      val pa = if (i == 0) 0 else i - 1; val pb = if (i == m - 1) m - 1 else i + 1
      var tx0 = _pvX(pb) - _pvX(pa); var ty0 = _pvY(pb) - _pvY(pa)
      val tl = Math.sqrt(tx0 * tx0 + ty0 * ty0).toFloat
      if (tl < 1e-4f) { tx0 = chx; ty0 = chy } else { tx0 /= tl; ty0 /= tl }
      if (i == m - 1) { tex = tx0; tey = ty0 }
      val h = _rakeW(i) * 0.5f
      val nx = -ty0 * side; val ny = tx0 * side
      val j = n - 1 - i
      // Its ink drawn out past its ends to a point
      val ext = if (i == 0) -inkW * 1.1f else if (i == m - 1) inkW * 1.1f else 0f
      val hi = if (i == 0 || i == m - 1) 0f else h + inkW
      _bx(i) = _pvX(i) + tx0 * ext + nx * hi; _by(i) = _pvY(i) + ty0 * ext + ny * hi
      _bx(j) = _pvX(i) + tx0 * ext - nx * hi; _by(j) = _pvY(i) + ty0 * ext - ny * hi
      gx(i) = _pvX(i) + nx * h; gy(i) = _pvY(i) + ny * h
      gx(j) = _pvX(i) - nx * h; gy(j) = _pvY(i) - ny * h
      _cx(i) = gx(i); _cy(i) = gy(i)
      _cx(j) = _pvX(i) + nx * h * 0.4f; _cy(j) = _pvY(i) + ny * h * 0.4f
      i += 1
    }
    sb.fillRibbon(_bx, _by, n, ir, ig, ib, 0.95f * a)
    sb.fillRibbonGradient(gx, gy, n, mr, mg, mb, a, dr, dg, db, a)
    sb.fillRibbonGradient(_cx, _cy, n, 1f, 1f, 1f, a, hr, hg, hb, a)
    // The claw at its head, hooked toward the way it flies
    if (shown > 0.3f) {
      val hx = _pvX(m - 1); val hy = _pvY(m - 1)
      val nx = -tey * side; val ny = tex * side
      val L = 0.72f * s
      _pvX(0) = hx - tex * L * 0.6f; _pvY(0) = hy - tey * L * 0.6f
      _pvX(1) = hx + tex * L * 0.12f + nx * 0.1f * s; _pvY(1) = hy + tey * L * 0.12f + ny * 0.1f * s
      _pvX(2) = hx + tex * L * 0.5f + nx * 0.42f * s; _pvY(2) = hy + tey * L * 0.5f + ny * 0.42f * s
      val ca = a * clampF((shown - 0.3f) * 4f, 0f, 1f)
      sb.strokePolylineTapered(_pvX, _pvY, 3, 0.34f * s + inkW, inkW * 0.7f, ir, ig, ib, 0.95f * ca, 0.95f * ca)
      sb.strokePolylineTapered(_pvX, _pvY, 3, 0.34f * s, 0.5f, 0.2f, 0.18f, 0.24f, ca, ca)
      sb.strokeLine(_pvX(0) + nx * 0.07f * s, _pvY(0) + ny * 0.07f * s, _pvX(1) + nx * 0.07f * s, _pvY(1) + ny * 0.07f * s,
        0.09f * s, 0.86f, 0.88f, 0.96f, 0.9f * ca)
    }
  }

  // ═══════════════════════════════════════════════════════════════
  //  THE SHARK, lunging (its jaw drag, Tethers)
  // ═══════════════════════════════════════════════════════════════
  // Side on, +x its snout and +y down its flank, in units of about a third of its length: a body that
  // tapers back into the water, the snout over a gaping jaw, the dorsal fin and a pectoral fin
  private val SHARK_SPINE_X = Array(0.05f, -0.6f, -1.3f, -2.0f, -2.6f)
  private val SHARK_SPINE_Y = Array(-0.3f, -0.34f, -0.28f, -0.16f, -0.04f)
  private val SHARK_SPINE_W = Array(0.98f, 1.1f, 0.94f, 0.64f, 0.34f)
  private val SHARK_SNOUT = Array(0.4f, -0.28f, 0.24f, -0.64f, -0.25f, -0.84f, -0.64f, -0.74f, -0.68f, -0.04f, 0.12f, -0.06f)
  private val SHARK_DORSAL = Array(-0.8f, -0.74f, -1.66f, -1.6f, -1.46f, -0.66f)
  private val SHARK_FIN = Array(-0.62f, 0.12f, -1.32f, 0.7f, -1.14f, 0.08f)

  /** The shark's frame for a strike on (sx, sy), flying along (ndx, ndy): its jaws on the hitbox. */
  private def sharkFrame(sx: Float, sy: Float, ndx: Float, ndy: Float, s: Float): Unit =
    sideFrame(sx - ndx * 0.3f * s, sy - ndy * 0.3f * s, ndx, ndy, s)

  /** Where the Shark's body sinks into the water behind it, into (_ptX, _ptY): its surge ties on there. */
  private[projectiles] def sharkTail(sx: Float, sy: Float, ndx: Float, ndy: Float, s: Float): Unit = {
    sharkFrame(sx, sy, ndx, ndy, s)
    Silhouettes._ptX = tx(-2.3f, -0.08f); Silhouettes._ptY = ty(-2.3f, -0.08f)
  }

  /**
   * The shark lunging, side on, its jaws on (sx, sy): its slate-blue back glossy over a white belly, its
   * snout over a jaw gaping `open` (1 wide, 0 snapped shut) with rows of white teeth in a red mouth, its
   * eye glaring under a brow, its dorsal fin up and a pectoral fin out, its body tapering back into the
   * water. Every convex part's ink filled behind it.
   */
  private[projectiles] def sharkHead(sb: ShapeBatch, sx: Float, sy: Float, ndx: Float, ndy: Float, s: Float,
                                     open: Float, a: Float, phase: Double): Unit = {
    sharkFrame(sx, sy, ndx, ndy, s)
    val gape = 0.12f + 0.5f * open
    val gc = Math.cos(gape).toFloat; val gs = Math.sin(gape).toFloat
    // The lower jaw, swung down about its hinge at (-0.62, -0.04)
    @inline def jawX(lx: Float, ly: Float): Float = { val hx = lx + 0.62f; val hy = ly + 0.04f; tx(-0.62f + hx * gc - hy * gs, -0.04f + hx * gs + hy * gc) }
    @inline def jawY(lx: Float, ly: Float): Float = { val hx = lx + 0.62f; val hy = ly + 0.04f; ty(-0.62f + hx * gc - hy * gs, -0.04f + hx * gs + hy * gc) }
    val inkR = 0.03f; val inkG = 0.08f; val inkB = 0.18f
    val ink = 1.4f
    // Ink round everything: the fins, the body, the snout and the jaw
    var n = sidePts(SHARK_DORSAL)
    fillFat(sb, _bx, _by, n, ink, inkR, inkG, inkB, 0.95f * a)
    n = sidePts(SHARK_FIN)
    fillFat(sb, _bx, _by, n, ink, inkR, inkG, inkB, 0.95f * a)
    var i = 0
    while (i < 5) {
      _pvX(i) = tx(SHARK_SPINE_X(i), SHARK_SPINE_Y(i)); _pvY(i) = ty(SHARK_SPINE_X(i), SHARK_SPINE_Y(i))
      _pvW(i) = SHARK_SPINE_W(i) * s + 2.8f
      _pvA(i) = (if (i == 4) 0.2f else 0.95f) * a
      i += 1
    }
    sb.strokePolylineVar(_pvX, _pvY, _pvW, _pvA, 5, inkR, inkG, inkB)
    _cx(0) = jawX(-0.62f, -0.02f); _cy(0) = jawY(-0.62f, -0.02f)
    _cx(1) = jawX(0.2f, 0.0f); _cy(1) = jawY(0.2f, 0.0f)
    _cx(2) = jawX(0.1f, 0.28f); _cy(2) = jawY(0.1f, 0.28f)
    _cx(3) = jawX(-0.52f, 0.38f); _cy(3) = jawY(-0.52f, 0.38f)
    fillFat(sb, _cx, _cy, 4, ink, inkR, inkG, inkB, 0.95f * a)
    n = sidePts(SHARK_SNOUT)
    fillFat(sb, _bx, _by, n, ink, inkR, inkG, inkB, 0.95f * a)
    // The fins and the body
    n = sidePts(SHARK_DORSAL)
    sb.fillPolygon(_bx, _by, n, 0.3f, 0.42f, 0.62f, a)
    n = sidePts(SHARK_FIN)
    sb.fillPolygon(_bx, _by, n, 0.32f, 0.44f, 0.64f, a)
    i = 0
    while (i < 5) { _pvW(i) = SHARK_SPINE_W(i) * s; _pvA(i) = (if (i == 4) 0.2f else 1f) * a; i += 1 }
    sb.strokePolylineVar(_pvX, _pvY, _pvW, _pvA, 5, 0.4f, 0.54f, 0.74f)
    // Its white belly, down the body under the snout
    i = 0
    while (i < 5) {
      _pvX(i) = tx(SHARK_SPINE_X(i), SHARK_SPINE_Y(i) + SHARK_SPINE_W(i) * 0.26f)
      _pvY(i) = ty(SHARK_SPINE_X(i), SHARK_SPINE_Y(i) + SHARK_SPINE_W(i) * 0.26f)
      _pvW(i) = SHARK_SPINE_W(i) * 0.46f * s; _pvA(i) = (if (i == 4) 0.2f else 1f) * a
      i += 1
    }
    sb.strokePolylineVar(_pvX, _pvY, _pvW, _pvA, 5, 0.94f, 0.96f, 1f)
    // The mouth: red inside, between the snout's underside and the jaw, black down its throat
    _polyXs4(0) = tx(-0.62f, -0.04f); _polyYs4(0) = ty(-0.62f, -0.04f)
    _polyXs4(1) = tx(0.16f, -0.08f); _polyYs4(1) = ty(0.16f, -0.08f)
    _polyXs4(2) = jawX(0.18f, 0.02f); _polyYs4(2) = jawY(0.18f, 0.02f)
    _polyXs4(3) = jawX(-0.62f, 0.0f); _polyYs4(3) = jawY(-0.62f, 0.0f)
    sb.fillPolygon(_polyXs4, _polyYs4, 4, 0.6f, 0.06f, 0.12f, a)
    sb.fillOval(tx(-0.46f, 0.02f), ty(-0.46f, 0.02f), 0.16f * s * (0.4f + open), 0.12f * s * (0.4f + open), 0.16f, 0.01f,
      0.04f, a, 8)
    // Teeth: down from the snout and up from the jaw, white and big
    var t = 0
    while (t < 5) {
      val u = -0.46f + t * 0.14f
      _polyXs3(0) = tx(u - 0.06f, -0.07f); _polyYs3(0) = ty(u - 0.06f, -0.07f)
      _polyXs3(1) = tx(u + 0.06f, -0.07f); _polyYs3(1) = ty(u + 0.06f, -0.07f)
      _polyXs3(2) = tx(u + 0.01f, 0.13f); _polyYs3(2) = ty(u + 0.01f, 0.13f)
      sb.fillPolygon(_polyXs3, _polyYs3, 3, 1f, 1f, 0.97f, a)
      _polyXs3(0) = jawX(u - 0.06f, 0.03f); _polyYs3(0) = jawY(u - 0.06f, 0.03f)
      _polyXs3(1) = jawX(u + 0.06f, 0.03f); _polyYs3(1) = jawY(u + 0.06f, 0.03f)
      _polyXs3(2) = jawX(u + 0.01f, -0.15f); _polyYs3(2) = jawY(u + 0.01f, -0.15f)
      sb.fillPolygon(_polyXs3, _polyYs3, 3, 1f, 1f, 0.97f, a)
      t += 1
    }
    // The jaw and the snout over the teeth's roots
    sb.fillPolygon(_cx, _cy, 4, 0.94f, 0.96f, 1f, a)
    n = sidePts(SHARK_SNOUT)
    var q = 0
    while (q < n) { Glyphs._gx(q) = _bx(q); Glyphs._gy(q) = _by(q); q += 1 }
    val scx = tx(-0.2f, -0.42f); val scy = ty(-0.2f, -0.42f)
    Venoms.gloss(sb, scx, scy, n, 0.55f * s, 0.4f * s, 0.55f, 0.6f, 0.74f, 0.92f, 0.4f, 0.54f, 0.74f, 0.28f, 0.38f, 0.56f, a)
    // Gills, the eye glaring under its brow, and the light along its back
    var g = 0
    while (g < 3) {
      val gx = -0.86f - g * 0.13f
      sb.strokeLine(tx(gx, -0.42f), ty(gx, -0.42f), tx(gx - 0.05f, -0.06f), ty(gx - 0.05f, -0.06f), 0.05f * s + 0.4f,
        0.16f, 0.24f, 0.4f, 0.85f * a)
      g += 1
    }
    val ex = tx(-0.22f, -0.46f); val ey = ty(-0.22f, -0.46f)
    sb.fillOval(ex, ey, 0.13f * s + 0.6f, 0.12f * s + 0.6f, 0.02f, 0.03f, 0.06f, a, 10)
    sb.fillOval(ex + KEY_LIGHT_X * 0.04f * s, ey + KEY_LIGHT_Y * 0.04f * s, 0.045f * s, 0.04f * s, 1f, 1f, 1f, 0.95f * a, 6)
    sb.strokeLine(tx(-0.42f, -0.68f), ty(-0.42f, -0.68f), tx(-0.02f, -0.56f), ty(-0.02f, -0.56f), 0.08f * s + 0.6f,
      inkR, inkG, inkB, a)
    sb.strokeLine(tx(-0.1f, -0.76f), ty(-0.1f, -0.76f), tx(-1.3f, -0.76f), ty(-1.3f, -0.76f), 0.07f * s, 0.66f, 0.78f, 0.94f, 0.7f * a)
  }

  // ═══════════════════════════════════════════════════════════════
  //  THE WOLF'S SPIRIT, lunging (Momentum Strike)
  // ═══════════════════════════════════════════════════════════════
  // A wolf's head in profile, +x its nose, +y down its face, in units of about half its length: skull,
  // snout, the lower jaw on its hinge, an ear, and tufts of mane swept back. Parts convex.
  private val WOLF_SKULL_X = Array(0.42f, -0.08f, -0.55f, -0.74f, -0.56f, 0.1f, 0.42f)
  private val WOLF_SKULL_Y = Array(-0.44f, -0.62f, -0.52f, -0.1f, 0.32f, 0.38f, 0.12f)
  private val WOLF_SNOUT_X = Array(1.32f, 1.1f, 0.35f, 0.2f, 0.92f)
  private val WOLF_SNOUT_Y = Array(-0.06f, -0.32f, -0.46f, -0.1f, 0.04f)
  private val WOLF_JAW_X = Array(0.22f, 1.04f, 0.98f, 0.26f)
  private val WOLF_JAW_Y = Array(0.02f, 0.1f, 0.26f, 0.32f)
  private val WOLF_EAR_X = Array(-0.06f, -0.36f, -0.62f)
  private val WOLF_EAR_Y = Array(-0.52f, -1.2f, -0.46f)
  // Four tufts of mane, each four points: its root on the skull, a side, its tip far back, the other side
  private val WOLF_MANE_X = Array(-0.4f, -1.0f, -1.72f, -0.86f,   -0.6f, -1.3f, -1.98f, -1.1f,
    -0.56f, -1.12f, -1.78f, -0.9f,   -0.16f, -0.66f, -1.36f, -0.46f)
  private val WOLF_MANE_Y = Array(-0.52f, -0.74f, -0.72f, -0.32f,   -0.24f, -0.36f, -0.2f, 0.02f,
    0.08f, 0.06f, 0.34f, 0.36f,   0.28f, 0.3f, 0.58f, 0.52f)
  private final val WOLF_HINGE_X = 0.22f
  private final val WOLF_HINGE_Y = 0.08f

  private val _wlX = new Array[Float](8)
  private val _wlY = new Array[Float](8)
  // The wolf's frame: its local origin on screen, along it and across it (flipped when it runs left, so
  // its ear stays up), and how far its jaw has dropped
  private var _wox = 0f; private var _woy = 0f
  private var _wfx = 1f; private var _wfy = 0f; private var _wqx = 0f; private var _wqy = 1f
  private var _wjc = 1f; private var _wjs = 0f

  /** A part of the wolf into _wlX/_wlY: points `from` to `from + n` of (xs, ys), swung about the jaw's
    * hinge when `jaw`. */
  private def wolfPts(xs: Array[Float], ys: Array[Float], from: Int, n: Int, jaw: Boolean): Unit = {
    var i = 0
    while (i < n) {
      var lx = xs(from + i); var ly = ys(from + i)
      if (jaw) {
        val hx = lx - WOLF_HINGE_X; val hy = ly - WOLF_HINGE_Y
        lx = WOLF_HINGE_X + hx * _wjc - hy * _wjs; ly = WOLF_HINGE_Y + hx * _wjs + hy * _wjc
      }
      _wlX(i) = _wox + lx * _wfx + ly * _wqx; _wlY(i) = _woy + lx * _wfy + ly * _wqy
      i += 1
    }
  }

  @inline private def wx(lx: Float, ly: Float): Float = _wox + lx * _wfx + ly * _wqx
  @inline private def wy(lx: Float, ly: Float): Float = _woy + lx * _wfy + ly * _wqy

  private def wolfPart(sb: ShapeBatch, xs: Array[Float], ys: Array[Float], from: Int, n: Int, jaw: Boolean,
                       ink: Float, r: Float, g: Float, b: Float, a: Float): Unit = {
    wolfPts(xs, ys, from, n, jaw)
    if (ink > 0f) fillFat(sb, _wlX, _wlY, n, ink, 0.05f, 0.07f, 0.22f, 0.95f * a)
    else sb.fillPolygon(_wlX, _wlY, n, r, g, b, a)
  }

  /**
   * The Wolf's momentum strike: the wolf's spirit lunging, a steel-blue head in profile, inked as one, its
   * jaws opening as it leaps and snapping shut as it reaches the end with a star at its fangs, its nose on
   * the hitbox, its gold eye glaring under a brow, its mane swept back in four tufts streaming into wisps
   * of spirit where a body would be.
   */
  private[projectiles] def drawSpiritWolf(proj: Projectile, sx: Float, sy: Float, sb: ShapeBatch, tick: Int): Unit = {
    val phase = (tick + proj.id * 23) * 0.4
    computeAllDynamics(proj, 0.78f, 0.86f, 1f, phase)
    val a = dynAlpha
    val ds = Math.min(dynScale, 1.3f)
    screenDir(proj)
    val ndx = _sdx; val ndy = _sdy
    val flip = if (ndx < -0.05f) -1f else 1f
    val s = 14.5f * ds
    _wox = sx - ndx * 1.3f * s; _woy = sy - ndy * 1.3f * s
    _wfx = ndx * s; _wfy = ndy * s
    _wqx = -ndy * s * 0.9f * flip; _wqy = ndx * s * 0.9f * flip
    // The jaw drops as it leaps and snaps shut as it arrives
    val open = 0.12f + 0.5f * Math.sin(Math.min(1f, _lifePct * 1.15f) * Math.PI).toFloat
    _wjc = Math.cos(open).toFloat; _wjs = Math.sin(open).toFloat

    // Wisps of spirit streaming back off the mane, and the speed of the lunge
    var w = 0
    while (w < 3) {
      val mi = w * 4 + 2
      val bx = wx(WOLF_MANE_X(mi), WOLF_MANE_Y(mi)); val by = wy(WOLF_MANE_X(mi), WOLF_MANE_Y(mi))
      var i = 0
      while (i < 4) {
        val t = i / 3f
        val sway = Math.sin(phase * 1.5 - t * 4.0 + w * 1.9).toFloat * 3.5f * ds * t
        _pvX(i) = bx - ndx * t * 30f * ds - ndy * sway; _pvY(i) = by - ndy * t * 30f * ds + ndx * sway
        i += 1
      }
      sb.strokePolylineTapered(_pvX, _pvY, 4, 5.5f * ds, 0.6f, 0.7f, 0.8f, 0.98f, 0.8f * a, 0f)
      w += 1
    }
    var side = -1
    while (side <= 1) {
      val ox = -ndy * side * 10f * ds; val oy = ndx * side * 10f * ds
      streak(sb, sx - ndx * 16f * ds + ox, sy - ndy * 16f * ds + oy, sx - ndx * 48f * ds + ox, sy - ndy * 48f * ds + oy,
        2.6f * ds, 1f, 1f, 1f, 0.6f * a)
      side += 2
    }
    // The star at its fangs as it snaps shut
    val snap = clampF((_lifePct - 0.6f) / 0.4f, 0f, 1f)
    val sk = Math.sin(snap * Math.PI).toFloat
    if (sk > 0.05f)
      burst(sb, sx + ndx * 0.2f * s, sy + ndy * 0.2f * s, (0.55f + 0.45f * sk) * s, 7, (phase * 0.12).toFloat, proj.id,
        0.05f, 0.07f, 0.22f, 0.6f, 0.78f, 1f, 0.85f * sk * a)

    // Ink round the whole head, then its parts: mane, ear, skull, jaw, snout
    val ink = 0.1f * s + 1.1f
    var m = 0
    while (m < 4) { wolfPart(sb, WOLF_MANE_X, WOLF_MANE_Y, m * 4, 4, jaw = false, ink, 0f, 0f, 0f, a); m += 1 }
    wolfPart(sb, WOLF_EAR_X, WOLF_EAR_Y, 0, 3, jaw = false, ink, 0f, 0f, 0f, a)
    wolfPart(sb, WOLF_SKULL_X, WOLF_SKULL_Y, 0, 7, jaw = false, ink, 0f, 0f, 0f, a)
    wolfPart(sb, WOLF_JAW_X, WOLF_JAW_Y, 0, 4, jaw = true, ink, 0f, 0f, 0f, a)
    wolfPart(sb, WOLF_SNOUT_X, WOLF_SNOUT_Y, 0, 5, jaw = false, ink, 0f, 0f, 0f, a)
    // The dark of its mouth between snout and jaw
    _polyXs4(0) = wx(0.24f, 0.0f); _polyYs4(0) = wy(0.24f, 0.0f)
    _polyXs4(1) = wx(1.0f, 0.02f); _polyYs4(1) = wy(1.0f, 0.02f)
    wolfPts(WOLF_JAW_X, WOLF_JAW_Y, 0, 2, jaw = true)
    _polyXs4(2) = _wlX(1); _polyYs4(2) = _wlY(1); _polyXs4(3) = _wlX(0); _polyYs4(3) = _wlY(0)
    sb.fillPolygon(_polyXs4, _polyYs4, 4, 0.3f, 0.05f, 0.14f, a)
    // Fangs, top and bottom
    var f = 0
    while (f < 4) {
      val lower = f >= 2
      val fx0 = if (f % 2 == 0) 0.92f else 0.58f
      val len = if (f % 2 == 0) 0.24f else 0.16f
      var lx0 = fx0 - 0.07f; var ly0 = if (lower) 0.08f else 0.0f
      var lx1 = fx0 + 0.07f; var ly1 = ly0
      var lx2 = fx0 + 0.01f; var ly2 = if (lower) ly0 - len else ly0 + len
      if (lower) {
        var hx = lx0 - WOLF_HINGE_X; var hy = ly0 - WOLF_HINGE_Y
        lx0 = WOLF_HINGE_X + hx * _wjc - hy * _wjs; ly0 = WOLF_HINGE_Y + hx * _wjs + hy * _wjc
        hx = lx1 - WOLF_HINGE_X; hy = ly1 - WOLF_HINGE_Y
        lx1 = WOLF_HINGE_X + hx * _wjc - hy * _wjs; ly1 = WOLF_HINGE_Y + hx * _wjs + hy * _wjc
        hx = lx2 - WOLF_HINGE_X; hy = ly2 - WOLF_HINGE_Y
        lx2 = WOLF_HINGE_X + hx * _wjc - hy * _wjs; ly2 = WOLF_HINGE_Y + hx * _wjs + hy * _wjc
      }
      _polyXs3(0) = wx(lx0, ly0); _polyYs3(0) = wy(lx0, ly0)
      _polyXs3(1) = wx(lx1, ly1); _polyYs3(1) = wy(lx1, ly1)
      _polyXs3(2) = wx(lx2, ly2); _polyYs3(2) = wy(lx2, ly2)
      sb.fillPolygon(_polyXs3, _polyYs3, 3, 1f, 1f, 1f, a)
      f += 1
    }
    // The fills: mane tufts pale, the ear, the skull glossy, the jaw, the snout
    m = 0
    while (m < 4) { wolfPart(sb, WOLF_MANE_X, WOLF_MANE_Y, m * 4, 4, jaw = false, 0f, 0.5f + m * 0.07f, 0.6f + m * 0.06f, 0.86f + m * 0.03f, a); m += 1 }
    wolfPart(sb, WOLF_EAR_X, WOLF_EAR_Y, 0, 3, jaw = false, 0f, 0.42f, 0.52f, 0.76f, a)
    wolfPts(WOLF_EAR_X, WOLF_EAR_Y, 0, 3, jaw = false)
    _polyXs3(0) = mix(_wlX(0), _wlX(2), 0.3f); _polyYs3(0) = mix(_wlY(0), _wlY(2), 0.3f)
    _polyXs3(1) = mix(_wlX(1), (_wlX(0) + _wlX(2)) * 0.5f, 0.28f); _polyYs3(1) = mix(_wlY(1), (_wlY(0) + _wlY(2)) * 0.5f, 0.28f)
    _polyXs3(2) = mix(_wlX(0), _wlX(2), 0.75f); _polyYs3(2) = mix(_wlY(0), _wlY(2), 0.75f)
    sb.fillPolygon(_polyXs3, _polyYs3, 3, 0.86f, 0.6f, 0.72f, a)
    wolfPts(WOLF_SKULL_X, WOLF_SKULL_Y, 0, 7, jaw = false)
    var q = 0
    while (q < 7) { Glyphs._gx(q) = _wlX(q); Glyphs._gy(q) = _wlY(q); q += 1 }
    val kcx = wx(-0.14f, -0.08f); val kcy = wy(-0.14f, -0.08f)
    Venoms.gloss(sb, kcx, kcy, 7, 0.6f * s, 0.5f * s, 0.55f, 0.84f, 0.9f, 1f, 0.58f, 0.68f, 0.9f, 0.4f, 0.48f, 0.74f, a)
    wolfPart(sb, WOLF_JAW_X, WOLF_JAW_Y, 0, 4, jaw = true, 0f, 0.62f, 0.72f, 0.92f, a)
    wolfPart(sb, WOLF_SNOUT_X, WOLF_SNOUT_Y, 0, 5, jaw = false, 0f, 0.76f, 0.84f, 0.98f, a)
    // The light along its snout
    sb.strokeLine(wx(0.36f, -0.36f), wy(0.36f, -0.36f), wx(1.04f, -0.24f), wy(1.04f, -0.24f), 0.08f * s, 1f, 1f, 1f, 0.75f * a)
    // The nose, and the eye, gold, glaring under its brow
    sb.fillOval(wx(1.26f, -0.12f), wy(1.26f, -0.12f), 2.8f * ds, 2.3f * ds, 0.05f, 0.07f, 0.22f, a, 8)
    val ex = wx(0.28f, -0.28f); val ey = wy(0.28f, -0.28f)
    sb.fillOval(ex, ey, 3.4f * ds, 2.7f * ds, 0.05f, 0.07f, 0.22f, a, 10)
    sb.fillOval(ex, ey, 2.5f * ds, 1.9f * ds, 1f, 0.84f, 0.2f, a, 10)
    sb.fillOval(ex + ndx * 0.6f * ds, ey + ndy * 0.6f * ds, 1f * ds, 1.4f * ds, 0.1f, 0.05f, 0.02f, a, 8)
    // Its brow, low over the eye toward the snout
    sb.strokeLine(wx(0.04f, -0.46f), wy(0.04f, -0.46f), wx(0.5f, -0.34f), wy(0.5f, -0.34f), 2.2f * ds, 0.05f, 0.07f, 0.22f, a)
  }
}
