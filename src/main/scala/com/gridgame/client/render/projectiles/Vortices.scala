package com.gridgame.client.render.projectiles

import com.gridgame.common.model.Projectile
import com.gridgame.client.gl.ShapeBatch
import ProjectileKit._
import Glyphs._

/**
 * The vortex bomb — a slow thing that drags everything near it in — drawn as whichever of its three
 * throwers made it, each inked and turning, with what it drags in caught in it: the Graviton's black hole,
 * its disk of hot gas whirling round it in bands, streaked as it spins, the far side's light bent up over
 * the top of the hole into a halo, and his own pink and cyan cubes tumbling into it; the Inferno's fire
 * tornado, a funnel of the house fire flaring up into a cap of smoke lit by its fire, swirls of fire rising
 * across it, his face glaring out of it, embers and burning rock whirling round it; the Shadowfiend's maw, a
 * whirlpool of shadow on the ground, its arms spiralling into a ring of fangs round the void, the fiend's
 * third eye glaring out of the dark, rubble dragged in along its arms. All three were once the same purple
 * ring on the ground.
 *
 * A vortex bomb stands where it is drawn (`_plain`): it carries no launch stretch, and it is no pull on a
 * tether, since nothing holds it (render/projectiles/CLAUDE.md, *Pulls are tied to whoever is pulling*).
 */
private[render] object Vortices {
  private val _vx = new Array[Float](40)
  private val _vy = new Array[Float](40)

  // ── The Graviton ──
  /** Half of the accretion disk (the far half behind the hole, the near half in front): its ink at the rim,
    * then bands from its cool violet edge in to its white-hot inner edge, and two streaks of its gas spiralling
    * in as it turns. */
  private def disk(sb: ShapeBatch, cx: Float, cy: Float, R: Float, tilt: Float, front: Boolean, phase: Double,
                   ds: Float, a: Float): Unit = {
    val start = if (front) 0f else Math.PI.toFloat
    val sweep = Math.PI.toFloat
    sb.fillArcBand(cx, cy, R * 2.7f, R * 2.7f * tilt, R * 2.7f + 2.6f, R * 2.7f * tilt + 2.2f, start, sweep, 14,
      0.1f, 0.02f, 0.2f, 0.95f * a, 0.95f * a)
    sb.fillArcBand(cx, cy, R * 1.3f, R * 1.3f * tilt, R * 2.72f, R * 2.72f * tilt, start, sweep, 14, 0.46f, 0.16f, 0.88f, a, a)
    sb.fillArcBand(cx, cy, R * 1.18f, R * 1.18f * tilt, R * 2.05f, R * 2.05f * tilt, start, sweep, 14, 0.9f, 0.38f, 1f, a, a)
    sb.fillArcBand(cx, cy, R * 1.08f, R * 1.08f * tilt, R * 1.5f, R * 1.5f * tilt, start, sweep, 12, 1f, 0.9f, 1f, a, a)
    // Streaks of its gas, spiralling in as it turns: each laid where its middle lies, in front or behind
    var k = 0
    while (k < 4) {
      val th0 = phase * 1.1 + k * (Math.PI / 2)
      val mid = th0 + 0.55
      if ((Math.sin(mid) >= 0) == front) {
        var i = 0
        while (i < 5) {
          val u = i / 4f
          val th = th0 + u * 1.1
          val rr = R * (2.5f - 1.1f * u)
          _vx(i) = cx + Math.cos(th).toFloat * rr; _vy(i) = cy + Math.sin(th).toFloat * rr * tilt
          i += 1
        }
        sb.strokePolylineTapered(_vx, _vy, 5, 0.6f * ds, 1.9f * ds, 1f, 0.86f, 1f, 0.2f * a, 0.95f * a)
      }
      k += 1
    }
  }

  // An isometric cube's six corners, its top corner first, each a sixth of a turn on
  private val HEX_C = Array.tabulate(6)(k => Math.cos(-Math.PI / 2 + k * Math.PI / 3).toFloat)
  private val HEX_S = Array.tabulate(6)(k => Math.sin(-Math.PI / 2 + k * Math.PI / 3).toFloat)
  private val _hx = new Array[Float](6)
  private val _hy = new Array[Float](6)

  /** One of the Graviton's cubes at (x, y), `s` from its middle to a corner, turned `rot`: its hexagon inked,
    * then its top face lit, its left face its colour and its right in shade. Pink (`pink`) or cyan. */
  private def cube(sb: ShapeBatch, x: Float, y: Float, s: Float, rot: Float, pink: Boolean, a: Float): Unit = {
    if (a <= 0.01f || s < 0.5f) return
    val cr = Math.cos(rot).toFloat; val sr = Math.sin(rot).toFloat
    var k = 0
    while (k < 6) {
      val c = HEX_C(k) * cr - HEX_S(k) * sr; val sn = HEX_S(k) * cr + HEX_C(k) * sr
      _hx(k) = x + c * (s + 1.1f); _hy(k) = y + sn * (s + 1.1f)
      k += 1
    }
    sb.fillPolygon(_hx, _hy, 6, 0.1f, 0.03f, 0.18f, 0.95f * a)
    k = 0
    while (k < 6) {
      val c = HEX_C(k) * cr - HEX_S(k) * sr; val sn = HEX_S(k) * cr + HEX_C(k) * sr
      _hx(k) = x + c * s; _hy(k) = y + sn * s
      k += 1
    }
    // top: corners 5, 0, 1 and the middle; right: the middle, 1, 2, 3; left: 4, 5, the middle, 3
    _vx(0) = _hx(5); _vy(0) = _hy(5); _vx(1) = _hx(0); _vy(1) = _hy(0); _vx(2) = _hx(1); _vy(2) = _hy(1); _vx(3) = x; _vy(3) = y
    if (pink) sb.fillPolygon(_vx, _vy, 4, 1f, 0.78f, 0.9f, a) else sb.fillPolygon(_vx, _vy, 4, 0.78f, 0.96f, 1f, a)
    _vx(0) = x; _vy(0) = y; _vx(1) = _hx(1); _vy(1) = _hy(1); _vx(2) = _hx(2); _vy(2) = _hy(2); _vx(3) = _hx(3); _vy(3) = _hy(3)
    if (pink) sb.fillPolygon(_vx, _vy, 4, 0.72f, 0.2f, 0.5f, a) else sb.fillPolygon(_vx, _vy, 4, 0.1f, 0.5f, 0.76f, a)
    _vx(0) = _hx(4); _vy(0) = _hy(4); _vx(1) = _hx(5); _vy(1) = _hy(5); _vx(2) = x; _vy(2) = y; _vx(3) = _hx(3); _vy(3) = _hy(3)
    if (pink) sb.fillPolygon(_vx, _vy, 4, 1f, 0.42f, 0.76f, a) else sb.fillPolygon(_vx, _vy, 4, 0.3f, 0.84f, 1f, a)
  }

  /** The Graviton's cubes being dragged in, those on the near side of the hole (`front`) or the far. */
  private def cubes(sb: ShapeBatch, cx: Float, cy: Float, R: Float, tilt: Float, front: Boolean, tick: Int, id: Int,
                    ds: Float, a: Float): Unit = {
    var d = 0
    while (d < 4) {
      val t = loop(tick, 0.022, d / 4.0 + id * 0.17)
      val ang = d * 1.57 + t * 5.0 + id
      if ((Math.sin(ang) >= 0) == front) {
        val rr = R * (1.25f + (1f - t) * 2.7f)
        val x = cx + Math.cos(ang).toFloat * rr; val y = cy + Math.sin(ang).toFloat * rr * tilt * 1.5f - (1f - t) * 4f * ds
        val fade = Math.min(1f, t * 5f) * Math.min(1f, (1f - t) * 8f)
        cube(sb, x, y, (3.9f * (1f - t) + 1f) * ds, (t * 7.0 + d).toFloat, (d & 1) == 0, fade * a)
      }
      d += 1
    }
  }

  /**
   * The Graviton's vortex bomb: a black hole — a hole of perfect black, a ring of light hugging it, its disk
   * of hot gas whirling round it in bands, violet at its inked rim to white-hot at its inner edge, streaked as
   * it spins, passing in front of it; the light of the disk's far side bent up over the top of the hole into a
   * halo — and
   * his own cubes, pink and cyan, tumbling in round it and gone; a violet shade on the ground under it.
   */
  private[projectiles] def drawBlackHole(proj: Projectile, sx: Float, sy: Float, sb: ShapeBatch, tick: Int): Unit = {
    val phase = (tick + proj.id * 37) * 0.3
    computeAllDynamics(proj, 0.7f, 0.4f, 1f, phase)
    val a = dynAlpha
    val ds = Math.min(dynScale, 1.3f)
    val cx = sx; val cy = sy - 7f * ds + Math.sin(phase * 0.5).toFloat * 1.2f * ds
    val R = 12f * ds
    val tilt = 0.29f + 0.04f * Math.sin(phase * 0.3).toFloat

    // Where it pulls: a violet shade on the ground
    sb.fillOvalSoft(sx, sy + 2f * ds, 30f * ds, 10f * ds, 0.26f, 0.08f, 0.5f, 0.34f * a, 0f, 12)
    cubes(sb, cx, cy, R, tilt, front = false, tick, proj.id, ds, a)
    disk(sb, cx, cy, R, tilt, front = false, phase, ds, a)
    // The far side's light, bent up over the top of the hole into a halo: inked at its edge, violet, then
    // white-hot toward the hole
    val pi = Math.PI.toFloat
    sb.fillArcBand(cx, cy, R * 1.05f, R * 1.05f, R * 1.72f + 2.4f, R * 1.62f + 2.4f, pi, pi, 16, 0.1f, 0.02f, 0.2f, 0.95f * a, 0.95f * a)
    sb.fillArcBand(cx, cy, R * 1.05f, R * 1.05f, R * 1.72f, R * 1.62f, pi, pi, 16, 0.62f, 0.26f, 0.96f, a, a)
    sb.fillArcBand(cx, cy, R * 1.05f, R * 1.05f, R * 1.36f, R * 1.32f, pi, pi, 14, 1f, 0.86f, 1f, a, a)
    // The hole, and the ring of light hugging it
    sb.fillOval(cx, cy, R, R, 0.01f, 0f, 0.02f, a, 22)
    sb.strokeOval(cx, cy, R * 1.05f, R * 1.05f, 1.6f * ds, 1f, 0.94f, 1f, a, 24)
    disk(sb, cx, cy, R, tilt, front = true, phase, ds, a)
    cubes(sb, cx, cy, R, tilt, front = true, tick, proj.id, ds, a)
  }

  // ── The Inferno ──
  // The house fire (Orbs' fireball, his flame and his wheel): ink, deep, middle, light, white-hot
  private final val IF_IR = 0.36f; private final val IF_IG = 0.06f; private final val IF_IB = 0.03f
  private final val TW_N = 9
  private val _twLX = new Array[Float](TW_N)
  private val _twRX = new Array[Float](TW_N)
  private val _twY = new Array[Float](TW_N)
  private val _twC = new Array[Float](TW_N)
  private val _twR = new Array[Float](TW_N)

  /** The funnel's outline, `k` of its width and pushed out `grow`, into _vx/_vy as a `fillRibbon` band: its
    * left side up, then its right side down. */
  private def funnel(k: Float, grow: Float): Int = {
    var i = 0
    while (i < TW_N) {
      val g = if (i == TW_N - 1) -grow else if (i == 0) grow else 0f
      _vx(i) = _twC(i) - (_twC(i) - _twLX(i)) * k - grow; _vy(i) = _twY(i) + g
      _vx(2 * TW_N - 1 - i) = _twC(i) + (_twRX(i) - _twC(i)) * k + grow; _vy(2 * TW_N - 1 - i) = _twY(i) + g
      i += 1
    }
    2 * TW_N
  }

  /** What the tornado whirls round it: two lumps of burning rock and three embers, each at its own height and
    * turn, those on the near side (`front`) or the far. */
  private def whirled(sb: ShapeBatch, front: Boolean, H: Float, tick: Int, id: Int, ds: Float, a: Float): Unit = {
    var d = 0
    while (d < 5) {
      val t = loop(tick, if (d < 2) 0.018 else 0.026, d / 5.0 + id * 0.23)
      val ang = t * 2 * Math.PI + d * 1.3
      val sn = Math.sin(ang).toFloat
      if ((sn >= 0f) == front) {
        // up the funnel as it goes round, swinging wide of it
        val h = 0.12f + 0.7f * ((t + d * 0.37f) % 1f)
        val lvl = Math.min(TW_N - 1f, h * (TW_N - 1))
        val li = lvl.toInt; val lf = lvl - li
        val lj = Math.min(TW_N - 1, li + 1)
        val c = _twC(li) + (_twC(lj) - _twC(li)) * lf
        val r = (_twR(li) + (_twR(lj) - _twR(li)) * lf) * 1.35f + 4f * ds
        val x = c + Math.cos(ang).toFloat * r; val y = _twY(li) + (_twY(lj) - _twY(li)) * lf + sn * r * 0.3f
        if (d < 2) {
          val n = lumpPts(x, y, 3.4f * ds, 3f * ds, 6, (t * 9.0 + d).toFloat, id * 5 + d, 0.16f)
          var v = 0
          while (v < n) { _vx(v) = x + (_gx(v) - x) * 1.45f; _vy(v) = y + (_gy(v) - y) * 1.45f; v += 1 }
          sb.fillFan(x, y, _vx, _vy, n, IF_IR * 0.5f, IF_IG * 0.5f, IF_IB * 0.5f, 0.95f * a)
          sb.fillFan(x, y, _gx, _gy, n, 0.46f, 0.14f, 0.06f, a)
          sb.fillOval(x - 0.6f * ds, y - 0.6f * ds, 1.5f * ds, 1.3f * ds, 1f, 0.7f, 0.2f, a, 6)
        } else {
          val er = 1.8f * ds
          sb.fillOval(x, y, er + 1.1f, er + 1.1f, IF_IR, IF_IG, IF_IB, 0.9f * a, 6)
          sb.fillOval(x, y, er, er, 1f, 0.86f, 0.3f, a, 6)
        }
      }
      d += 1
    }
  }

  /** A puff of smoke at (qx, qy), `qr` across: inked, lit from under by the fire (`fireLit`) or from the light. */
  private def smoke(sb: ShapeBatch, qx: Float, qy: Float, qr: Float, rot: Float, seed: Int, fireLit: Boolean, al: Float): Unit = {
    if (al <= 0.01f) return
    val n = lumpPts(qx, qy, qr, qr * 0.86f, if (fireLit) 8 else 7, rot, seed, 0.08f)
    var v = 0
    while (v < n) { _vx(v) = qx + (_gx(v) - qx) * (1f + 1.4f / qr); _vy(v) = qy + (_gy(v) - qy) * (1f + 1.4f / qr); v += 1 }
    sb.fillFan(qx, qy, _vx, _vy, n, 0.12f, 0.07f, 0.06f, 0.92f * al)
    if (fireLit) sb.fillFanShaded(qx, qy + qr * 0.45f, _gx, _gy, n, 0.45f, 1f, 0.56f, 0.24f, al, 0.46f, 0.34f, 0.3f, al,
      0.24f, 0.18f, 0.17f, al)
    else sb.fillFan(qx, qy, _gx, _gy, n, 0.46f, 0.42f, 0.41f, al)
  }

  /** A lick of the house fire from (x, y) along the unit (dx, dy), `r` across at its root and `len` long, bending
    * `curl` and wavering `sway`: its ink (pass 0), or its fire, yellow (`hot`) or orange. */
  private def lick(sb: ShapeBatch, pass: Int, x: Float, y: Float, dx: Float, dy: Float, r: Float, len: Float, curl: Float,
                   sway: Float, phase: Double, hot: Boolean, a: Float): Unit = {
    if (pass == 0) {
      val n = teardropPts(x, y, r + 1.3f, dx, dy, len + 1.6f, len, curl, sway, phase, fine = false)
      sb.fillRibbon(_gx, _gy, n, IF_IR, IF_IG, IF_IB, 0.95f * a)
    } else {
      val n = teardropPts(x, y, r, dx, dy, len, len, curl, sway, phase, fine = false)
      if (hot) sb.fillRibbon(_gx, _gy, n, 1f, 0.84f, 0.27f, a) else sb.fillRibbon(_gx, _gy, n, 1f, 0.56f, 0.1f, a)
    }
  }

  /**
   * The Inferno's fire vortex: a tornado of the house fire, tall and swaying, flaring up from a point on the
   * scorched ground into a churning cap of smoke lit from under by its fire, leaning back from where it goes —
   * inked as one, crimson round orange round a yellow-hot core, its sides flickering, swirls of fire rising
   * across it as it spins, bright and dark by turns; flames flung off its sides, curling up; the Inferno's own
   * face glaring out of it; a flame licking up through its cap, smoke rolling off it; lumps of burning rock and
   * embers whirling round it.
   */
  private[projectiles] def drawFireTornado(proj: Projectile, sx: Float, sy: Float, sb: ShapeBatch, tick: Int): Unit = {
    val phase = (tick + proj.id * 41) * 0.35
    computeAllDynamics(proj, 1f, 0.5f, 0.1f, phase)
    val a = dynAlpha
    val ds = Math.min(dynScale, 1.3f)
    screenDir(proj)
    val ndx = _sdx
    val H = 52f * ds

    // The ground under it scorched, its fire glowing where it touches down
    sb.fillOvalSoft(sx, sy + 1f * ds, 17f * ds, 6.5f * ds, 0.22f, 0.05f, 0.02f, 0.55f * a, 0f, 12)
    sb.fillOvalSoft(sx, sy, 8f * ds, 3.2f * ds, 1f, 0.6f, 0.14f, 0.85f * a, 0f, 10)

    // The funnel: levels from the ground up, flaring, swaying, its sides flickering, leaning back from where
    // it goes
    var i = 0
    while (i < TW_N) {
      val h = i.toFloat / (TW_N - 1)
      _twY(i) = sy - h * H
      _twR(i) = (1.8f + 17f * Math.pow(h, 1.5).toFloat) * ds
      _twC(i) = sx + Math.sin(phase * 0.9 + h * 3.6).toFloat * h * 8f * ds - ndx * h * 10f * ds
      val fl = 0.1f * h
      _twLX(i) = _twC(i) - _twR(i) * (1f + fl * Math.sin(phase * 3.2 - h * 8.0).toFloat)
      _twRX(i) = _twC(i) + _twR(i) * (1f + fl * Math.sin(phase * 3.2 - h * 8.0 + 2.2).toFloat)
      i += 1
    }
    whirled(sb, front = false, H, tick, proj.id, ds, a)
    // Its cap: smoke churning up behind its lip, lit from under by its fire
    val top = TW_N - 1
    var p = 0
    while (p < 3) {
      val u = p - 1f
      val qx = _twC(top) + u * _twR(top) * 0.85f + Math.sin(phase * 0.6 + p * 2.1).toFloat * 2f * ds
      val qy = _twY(top) - (5f - Math.abs(u) * 2.5f) * ds + Math.cos(phase * 0.5 + p).toFloat * 1.2f * ds
      smoke(sb, qx, qy, (if (p == 1) 7f else 5.6f) * ds, (phase * 0.15 + p).toFloat, proj.id * 3 + p, fireLit = true, a)
      p += 1
    }
    // Flames flung off its sides as it spins, curling up, their roots behind its edge
    var pass = 0
    while (pass < 2) {
      var f = 0
      while (f < 4) {
        val side = if ((f & 1) == 0) -1f else 1f
        val h = 0.3f + f * 0.14f
        val lvl = h * (TW_N - 1)
        val li = lvl.toInt; val lf = lvl - li
        val c = _twC(li) + (_twC(li + 1) - _twC(li)) * lf
        val r = _twR(li) + (_twR(li + 1) - _twR(li)) * lf
        val y = _twY(li) + (_twY(li + 1) - _twY(li)) * lf
        val flick = 0.7f + 0.3f * Math.sin(phase * 3.1 + f * 1.9).toFloat
        val dx0 = side * 0.95f - ndx * 0.2f; val dy0 = -0.5f
        val dl = Math.sqrt(dx0 * dx0 + dy0 * dy0).toFloat
        lick(sb, pass, c + side * (r + 1f * ds), y, dx0 / dl, dy0 / dl, (3f + 2.4f * h) * ds, (11f + 10f * h) * ds * flick,
          -side * 3f * ds, Math.sin(phase * 2.2 + f).toFloat * 1.5f * ds, phase, (f & 2) == 0, a)
        f += 1
      }
      pass += 1
    }
    var n = funnel(1f, 2.6f)
    sb.fillRibbon(_vx, _vy, n, IF_IR, IF_IG, IF_IB, 0.95f * a)
    n = funnel(1f, 0f)
    sb.fillRibbon(_vx, _vy, n, 0.9f, 0.22f, 0.05f, a)
    n = funnel(0.6f, 0f)
    sb.fillRibbon(_vx, _vy, n, 1f, 0.52f, 0.1f, a)
    n = funnel(0.27f, 0f)
    sb.fillRibbon(_vx, _vy, n, 1f, 0.84f, 0.27f, a)
    // Swirls of fire across its front, rising as it spins, bright and dark by turns, each a swoosh drawn to a
    // point at both ends
    var s = 0
    while (s < 4) {
      val hh = ((s + phase * 0.2) / 4.0 % 1.0).toFloat
      val lvl = hh * (TW_N - 1)
      val li = Math.min(TW_N - 2, lvl.toInt); val lf = lvl - li
      val c = _twC(li) + (_twC(li + 1) - _twC(li)) * lf
      val r = _twR(li) + (_twR(li + 1) - _twR(li)) * lf
      val y = _twY(li) + (_twY(li + 1) - _twY(li)) * lf
      val fade = Math.min(1f, Math.min(hh * 6f, (1f - hh) * 4f)) * a
      i = 0
      while (i < 5) {
        val u = i / 4f
        val th = Math.PI * (0.1 + 0.8 * u)
        _pvX(i) = c - Math.cos(th).toFloat * r * 0.92f
        _pvY(i) = y + Math.sin(th).toFloat * r * 0.28f - (u - 0.5f) * r * 0.36f
        _pvW(i) = (1.6f + 3.2f * hh) * ds * Math.sin(Math.PI * (0.1 + 0.8 * u)).toFloat
        _pvA(i) = fade
        i += 1
      }
      if ((s & 1) == 1) sb.strokePolylineVar(_pvX, _pvY, _pvW, _pvA, 5, 0.6f, 0.08f, 0.03f)
      else sb.strokePolylineVar(_pvX, _pvY, _pvW, _pvA, 5, 1f, 0.96f, 0.66f)
      s += 1
    }
    // His face, glaring out of it
    val fl = 5
    Surges.livingFace(sb, _twC(fl), _twY(fl) + 2f * ds, _twR(fl) * 0.84f, ndx, a, phase)
    // A flame licking up through its cap
    val tflick = 0.8f + 0.2f * Math.sin(phase * 3.4).toFloat
    pass = 0
    while (pass < 2) {
      lick(sb, pass, _twC(top), _twY(top) + 1f * ds, -ndx * 0.25f, -0.97f, 4.8f * ds, 15f * ds * tflick, 0f,
        Math.sin(phase * 2.4).toFloat * 2.5f * ds, phase, hot = true, a)
      pass += 1
    }
    // Smoke rolling off it, rising and swelling behind it
    p = 0
    while (p < 1) {
      val t = loop(tick, 0.028, proj.id * 0.19)
      val qx = _twC(top) - ndx * t * 14f * ds - 4f * ds; val qy = _twY(top) - (10f + t * 20f) * ds
      smoke(sb, qx, qy, (3.5f + 3.5f * t) * ds, (t * 2.0 + p).toFloat, proj.id * 5 + p, fireLit = false,
        Math.min(1f, t * 5f) * (1f - t) * a)
      p += 1
    }
    whirled(sb, front = true, H, tick, proj.id, ds, a)
  }

  // ── The Shadowfiend ──
  private final val SF_IR = 0.05f; private final val SF_IG = 0.01f; private final val SF_IB = 0.08f
  private final val ARM_SEGS = 7
  private final val ARM_N = 2 * (ARM_SEGS + 1)

  /** An arm of the whirlpool about (cx, cy) in the ground plane (squashed `flat`), into _vx/_vy as a `fillRibbon`
    * band: from its tail, `sweep` radians round and `reach` out, spiralling in to its head at the maw's rim
    * (radius `rim` at angle `ang`), widening to `w` across; `grow` units more all round for its ink. */
  private def arm(cx: Float, cy: Float, flat: Float, ang: Float, rim: Float, reach: Float, sweep: Float, w: Float,
                  grow: Float): Unit = {
    var i = 0
    while (i <= ARM_SEGS) {
      val t = i.toFloat / ARM_SEGS
      val th = ang + (1f - t) * sweep
      val rho = rim + (1f - t) * reach
      val h = w * Math.pow(t, 0.75).toFloat + grow * Math.min(1f, t * 3f + 0.25f)
      val c = Math.cos(th).toFloat; val sn = Math.sin(th).toFloat
      _vx(i) = cx + c * (rho + h); _vy(i) = cy + sn * (rho + h) * flat
      _vx(ARM_N - 1 - i) = cx + c * (rho - h); _vy(ARM_N - 1 - i) = cy + sn * (rho - h) * flat
      i += 1
    }
  }

  /**
   * The Shadowfiend's void pull: a whirlpool of shadow on the ground — four arms inked as one, lit violet along
   * their outer edge and deep at their inner, spiralling in as it turns — into a maw: lips of violet round the
   * void, a ring of fangs turning slowly, pink light deep in it, the fiend's third eye glaring out of the dark;
   * rubble dragged in along its arms, tumbling.
   */
  private[projectiles] def drawVoidMaw(proj: Projectile, sx: Float, sy: Float, sb: ShapeBatch, tick: Int): Unit = {
    val phase = (tick + proj.id * 43) * 0.35
    computeAllDynamics(proj, 0.75f, 0.3f, 0.85f, phase)
    val a = dynAlpha
    val ds = Math.min(dynScale, 1.3f)
    screenDir(proj)
    val ndx = _sdx
    val cx = sx; val cy = sy - 2f * ds
    val R = 13f * ds
    val flat = 0.62f
    val spin = (-phase * 0.45).toFloat

    // The arms: all their ink, then their bodies
    var pass = 0
    while (pass < 2) {
      var k = 0
      while (k < 4) {
        val ang = spin + k * (Math.PI.toFloat / 2f)
        val breathe = 1f + 0.08f * Math.sin(phase * 0.9 + k * 1.7).toFloat
        if (pass == 0) {
          arm(cx, cy, flat, ang, R * 1.08f, R * 1.4f * breathe, 1.9f, R * 0.36f, 1.4f)
          sb.fillRibbon(_vx, _vy, ARM_N, SF_IR, SF_IG, SF_IB, 0.95f * a)
        } else {
          arm(cx, cy, flat, ang, R * 1.08f, R * 1.4f * breathe, 1.9f, R * 0.36f, 0f)
          sb.fillRibbonGradient(_vx, _vy, ARM_N, 0.6f, 0.3f, 0.82f, a, 0.22f, 0.06f, 0.34f, a)
        }
        k += 1
      }
      pass += 1
    }
    // Rubble dragged in along its arms, tumbling, shrinking into it
    var d = 0
    while (d < 4) {
      val t = loop(tick, 0.03, d / 4.0 + proj.id * 0.21)
      val th = spin + d * (Math.PI.toFloat / 2f) + 0.5f + (1f - t) * 1.9f
      val rho = R * (1.15f + (1f - t) * 1.5f)
      val x = cx + Math.cos(th).toFloat * rho; val y = cy + Math.sin(th).toFloat * rho * flat - (1f - t) * 3f * ds
      val s = (2.8f * (1f - t) + 0.9f) * ds
      val al = Math.min(1f, t * 5f) * Math.min(1f, (1f - t) * 6f) * a
      val n = lumpPts(x, y, s, s * 0.85f, 6, t * 8f + d, proj.id * 7 + d, 0.18f)
      var v = 0
      while (v < n) { _vx(v) = x + (_gx(v) - x) * (1f + 1.1f / s); _vy(v) = y + (_gy(v) - y) * (1f + 1.1f / s); v += 1 }
      sb.fillFan(x, y, _vx, _vy, n, SF_IR, SF_IG, SF_IB, 0.95f * al)
      sb.fillFanShaded(x - s * 0.3f, y - s * 0.3f, _gx, _gy, n, 0.4f, 0.7f, 0.6f, 0.8f, al, 0.44f, 0.36f, 0.52f, al,
        0.26f, 0.2f, 0.32f, al)
      d += 1
    }
    // The lips, the void inside them, pink light deep in it turning
    sb.fillOval(cx, cy, R * 1.24f + 1.6f, R * 1.24f * flat + 1.6f, SF_IR, SF_IG, SF_IB, 0.97f * a, 22)
    sb.fillOval(cx, cy, R * 1.24f, R * 1.24f * flat, 0.5f, 0.2f, 0.66f, a, 22)
    sb.fillOval(cx, cy + R * 0.04f, R * 0.98f, R * 0.98f * flat, 0.03f, 0f, 0.05f, a, 20)
    sb.fillOvalSoft(cx, cy + R * 0.06f, R * 0.76f, R * 0.76f * flat, 1f, 0.32f, 0.7f, 0.55f * a, 0f, 12)
    var arm2 = 0
    while (arm2 < 2) {
      var i = 0
      while (i < 5) {
        val u = i / 4f
        val ang = phase * 0.9 + arm2 * Math.PI + u * 2.4
        _pvX(i) = cx + Math.cos(ang).toFloat * R * 0.8f * u; _pvY(i) = cy + Math.sin(ang).toFloat * R * 0.8f * u * flat
        _pvW(i) = 2.2f * ds * u + 0.4f; _pvA(i) = 0.75f * a * u
        i += 1
      }
      sb.strokePolylineVar(_pvX, _pvY, _pvW, _pvA, 5, 1f, 0.5f, 0.85f)
      arm2 += 1
    }
    // Its fangs, round its lips, pointing in, turning slowly: all their ink, then the bone
    pass = 0
    while (pass < 2) {
      var f = 0
      while (f < 10) {
        val ang = f * (Math.PI / 5) + phase * 0.12
        val ca = Math.cos(ang).toFloat; val sa = Math.sin(ang).toFloat
        val bx = cx + ca * R * 1.02f; val by = cy + sa * R * 1.02f * flat
        val len = (if ((f & 1) == 0) 0.3f else 0.22f) * R
        val hw = 2.6f * ds
        _vx(0) = bx - sa * hw; _vy(0) = by + ca * hw * flat
        _vx(1) = bx + sa * hw; _vy(1) = by - ca * hw * flat
        _vx(2) = bx - ca * len; _vy(2) = by - sa * len * flat
        if (pass == 0) Shafts.fillFat(sb, _vx, _vy, 3, 1.1f, SF_IR, SF_IG, SF_IB, 0.95f * a)
        else sb.fillPolygon(_vx, _vy, 3, 0.97f, 0.93f, 0.86f, a)
        f += 1
      }
      pass += 1
    }
    // The third eye, glaring out of the dark, upright
    val ex = cx + ndx * R * 0.06f; val ey = cy + R * 0.02f
    _vx(0) = ex - R * 0.5f; _vy(0) = ey
    _vx(1) = ex; _vy(1) = ey - R * 0.24f
    _vx(2) = ex + R * 0.5f; _vy(2) = ey
    _vx(3) = ex; _vy(3) = ey + R * 0.2f
    Shafts.fillFat(sb, _vx, _vy, 4, 1.2f, SF_IR, SF_IG, SF_IB, a)
    sb.fillPolygon(_vx, _vy, 4, 1f, 0.56f, 0.82f, a)
    sb.fillOval(ex + ndx * R * 0.08f, ey, R * 0.08f, R * 0.19f, 0.12f, 0.01f, 0.1f, a, 8)
    sb.fillOval(ex - R * 0.2f, ey - R * 0.07f, R * 0.07f, R * 0.05f, 1f, 0.95f, 1f, a, 6)
  }
}
