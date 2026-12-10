package com.gridgame.client.render.projectiles

import com.gridgame.common.model.Projectile
import com.gridgame.client.gl.ShapeBatch
import ProjectileKit._
import Shafts.fillFat

/** Grabs that aren't tethered: the Grasping Dead's hands clawing up out of their graves along its path
  * (graveHand; deadHand is the blasts', untouched). The Mummy's bandage and the Chameleon's tongue pull, so they are
  * tethers now (Tethers). */
private[render] object Grabs {
  // The hands of the grasping dead, sorted far to near before they are drawn
  private val _ghX = new Array[Float](6)
  private val _ghY = new Array[Float](6)
  private val _ghR = new Array[Float](6)
  private val _ghA = new Array[Float](6)

  /**
   * Gravedigger's Grasping Dead: the dead clawing up out of the ground along the path — a skeletal hand
   * bursting out of a fresh grave at the hitbox, its fingers grasping, its ragged sleeve round its wrist,
   * grave-light wisping up round it, and behind it the ones it has passed sinking back into theirs. The
   * hands stand on points fixed to the ground along the flight line, as the lightning's kinks do, so each
   * stays where it came up. It was the Kraken's tentacle in bone white, then a white stick and a glove on
   * an oval.
   */
  private[projectiles] def drawGraspingDead(proj: Projectile, sx: Float, sy: Float, sb: ShapeBatch, tick: Int): Unit = {
    val phase = (tick + proj.id * 29) * 0.35
    computeAllDynamics(proj, 0.8f, 0.76f, 0.64f, phase)
    val p = dynAlpha
    // A size up from the other grabs: a hand out of the ground is small beside a character
    val ds = Math.min(dynScale, 1.3f) * 1.3f
    val wl = Math.sqrt(proj.dx * proj.dx + proj.dy * proj.dy).toFloat
    val ux = if (wl > 1e-4f) proj.dx / wl else 1f
    val uy = if (wl > 1e-4f) proj.dy / wl else 0f
    val esx = (ux - uy) * 20f; val esy = (ux + uy) * 10f
    val spp = Math.max(1f, Math.sqrt(esx * esx + esy * esy).toFloat)
    val ndx = esx / spp; val ndy = esy / spp
    val nx = -ndy; val ny = ndx
    val along = proj.getX * ux + proj.getY * uy
    val gap = 15f * ds
    val stepW = gap / spp
    val grip = 0.5f + 0.5f * Math.sin(phase * 1.6).toFloat

    // The furrow it tears along the ground behind it, inked
    _pvX(0) = sx; _pvY(0) = sy + 1f; _pvX(1) = sx - ndx * gap * 4.4f; _pvY(1) = sy - ndy * gap * 4.4f + 1f
    sb.strokePolylineTapered(_pvX, _pvY, 2, 8.5f * ds, 2f, 0.12f, 0.08f, 0.04f, 0.6f * p, 0f)
    sb.strokePolylineTapered(_pvX, _pvY, 2, 5.5f * ds, 1f, 0.3f, 0.21f, 0.12f, 0.7f * p, 0f)

    // The hand at the head, fully up, and the four behind it sinking
    _ghX(0) = sx; _ghY(0) = sy; _ghR(0) = 1f; _ghA(0) = p
    var n = 1
    val k0 = Math.floor(along / stepW).toInt
    var j = 0
    while (j < 5) {
      val k = k0 - j
      val d = (along - k * stepW) * spp
      val age = d / (gap * 4.4f)
      if (d > gap * 0.55f && age < 1f) {
        val lat = hash2(proj.id * 17, k) * 5f * ds
        _ghX(n) = sx - ndx * d + nx * lat; _ghY(n) = sy - ndy * d + ny * lat
        _ghR(n) = 0.75f * (1f - age * 0.7f); _ghA(n) = p * (1f - age * 0.6f)
        n += 1
      }
      j += 1
    }
    // Far to near, so a nearer grave covers a further one
    var i = 1
    while (i < n) {
      var m = i
      while (m > 0 && _ghY(m - 1) > _ghY(m)) {
        var tmp = _ghX(m); _ghX(m) = _ghX(m - 1); _ghX(m - 1) = tmp
        tmp = _ghY(m); _ghY(m) = _ghY(m - 1); _ghY(m - 1) = tmp
        tmp = _ghR(m); _ghR(m) = _ghR(m - 1); _ghR(m - 1) = tmp
        tmp = _ghA(m); _ghA(m) = _ghA(m - 1); _ghA(m - 1) = tmp
        m -= 1
      }
      i += 1
    }
    i = 0
    while (i < n) {
      val head = _ghR(i) >= 1f
      graveHand(sb, _ghX(i), _ghY(i), _ghR(i), ndx * (if (head) 0.35f else 0.15f), if (head) 0.45f + 0.55f * grip else 0.3f,
        _ghA(i), ds * (if (head) 1.25f else 0.95f), head, phase, tick)
      i += 1
    }
    // Clods of earth thrown up off the one at the head
    var c = 0
    while (c < 4) {
      val t = ((tick * 0.06 + c * 0.25 + proj.id * 0.13) % 1.0).toFloat
      val side = if ((c & 1) == 0) 1f else -1f
      val cx = sx + nx * side * (5f + t * 10f) * ds - ndx * t * 6f * ds
      val cy = sy + ny * side * (5f + t * 10f) * ds - (Math.sin(t * Math.PI) * 14f * ds).toFloat
      val cs = (2.6f - t * 1.2f) * ds
      sb.fillOval(cx, cy, cs + 0.9f, cs * 0.8f + 0.9f, 0.1f, 0.07f, 0.04f, 0.8f * (1f - t) * p, 6)
      sb.fillOval(cx, cy, cs, cs * 0.8f, 0.46f, 0.33f, 0.19f, (1f - t) * p, 6)
      c += 1
    }
    drawChargeCrackle(sx, sy - 12f * ds, 16f * ds, 0.8f, 0.76f, 0.64f, p, sb, phase, proj.chargeLevel)
  }

  // Bone, the ink round it, and the grave's earth (lit, body, rim)
  private final val BONE_R = 0.95f; private final val BONE_G = 0.92f; private final val BONE_B = 0.8f
  private final val INK_R = 0.11f; private final val INK_G = 0.09f; private final val INK_B = 0.07f
  // A finger's root on the palm (x across, from its middle) and how far round from straight up it points
  private val FINGER_X = Array(-1.95f, -0.66f, 0.66f, 1.95f)
  private val FINGER_A = Array(-0.42f, -0.14f, 0.14f, 0.42f)
  private val FINGER_L = Array(4.3f, 5.2f, 5.2f, 4.3f)

  /**
   * One of the dead clawing up out of its grave (Grasping Dead), on the ground at (x, y), `s` virtual units
   * to a unit: a mound of fresh earth, inked, lit on its top, its dark hole and the grave-light in it, and,
   * `rise` of the way up, a skeletal forearm in a ragged sleeve and its hand, the fingers spread by `open`
   * and curling in as it grasps, leaning `lean` (screen x per unit up). Sinking (`rise` under 0.8), only
   * the fingertips are still out of the ground, curled like a claw. Every bone's ink drawn under it.
   */
  private def graveHand(sb: ShapeBatch, x: Float, y: Float, rise: Float, lean: Float, open: Float, a: Float, s: Float,
                        head: Boolean, phase: Double, tick: Int): Unit = {
    if (a <= 0.01f) return
    val ink = 0.35f * s + 1.2f
    // The mound, lumpy, inked, lit up toward the light
    val seed = (x * 7.3f + y * 3.1f).toInt
    val n = Glyphs.lumpPts(x, y + 1.2f * s, 9.5f * s, 4.2f * s, 10, 0.2f, seed, 0.1f)
    Venoms.inkFan(sb, x, y + 1.2f * s, n, ink * 2f, INK_R, INK_G, INK_B, 0.92f * a)
    sb.fillFan(x, y + 1.2f * s, Glyphs._gx, Glyphs._gy, n, 0.42f, 0.3f, 0.18f, a)
    sb.fillOval(x - 2.2f * s, y - 0.4f * s, 5.2f * s, 1.9f * s, 0.6f, 0.46f, 0.3f, a, 8)
    // Its hole, and the grave-light in it
    sb.fillOval(x, y + 0.7f * s, 5.4f * s, 1.9f * s, 0.06f, 0.04f, 0.03f, a, 12)
    sb.fillOval(x, y + 1.1f * s, 3.4f * s, 0.9f * s, 0.38f, 0.92f, 0.46f, 0.55f * a, 8)
    if (rise < 0.06f) return
    if (rise < 0.8f) {
      // Sinking back: only the fingers still out of the ground, curled like a claw
      var pass = 0
      while (pass < 2) {
        var f = 0
        while (f < 4) {
          val fx = x + (f - 1.5f) * 2.5f * s
          val up = (5f + 3f * (1 - Math.abs(f - 1.5f) / 1.5f)) * s * (0.4f + 0.6f * rise)
          val bend = (if (f < 2) 1f else -1f) * 2.6f * s * rise
          // Two bones a finger, each a stroke of its own: bent back over, one stroke folds at the knuckle
          val kx = fx + bend * 0.3f; val ky = y - up
          if (pass == 0) {
            sb.strokeLine(fx, y + 0.4f * s, kx, ky, 1.8f * s + ink, INK_R, INK_G, INK_B, 0.92f * a)
            sb.strokeLine(kx, ky, fx + bend, y - up * 0.7f, 1.4f * s + ink, INK_R, INK_G, INK_B, 0.92f * a)
          } else {
            sb.strokeLine(fx, y + 0.4f * s, kx, ky, 1.8f * s, BONE_R, BONE_G, BONE_B, a)
            sb.strokeLine(kx, ky, fx + bend, y - up * 0.7f, 1.4f * s, BONE_R, BONE_G, BONE_B, a)
          }
          f += 1
        }
        pass += 1
      }
      return
    }
    val h = 10.5f * s * rise
    val wx = x + lean * h; val wy = y - h
    val ux = (wx - x) / h; val uy = (wy - y) / h
    // Grave-light wisping up round it
    if (head) {
      var w = 0
      while (w < 2) {
        val t = Glyphs.loop(tick, 0.03, w * 0.5 + seed * 0.07)
        val side = if (w == 0) -1f else 1f
        val bx = x + side * (4.2f + 1.6f * t) * s; val by = y - t * 14f * s
        val sw = Math.sin(phase * 1.2 + w * 2.0 + t * 6.0).toFloat * 1.6f * s
        _pvX(0) = bx; _pvY(0) = by
        _pvX(1) = bx + sw; _pvY(1) = by - 3.4f * s
        _pvX(2) = bx - sw * 0.4f; _pvY(2) = by - 6.8f * s
        val wa = Math.sin(t * Math.PI).toFloat * 0.75f * a
        sb.strokePolylineTapered(_pvX, _pvY, 3, 1.5f * s, 0.3f, 0.45f, 1f, 0.55f, wa, 0f)
        w += 1
      }
    }
    // The forearm's ink, the palm's, and every finger's
    _pvX(0) = x; _pvY(0) = y; _pvX(1) = wx; _pvY(1) = wy
    sb.strokePolylineTapered(_pvX, _pvY, 2, 2.8f * s + ink, 2.2f * s + ink, INK_R, INK_G, INK_B, 0.92f * a, 0.92f * a)
    palmPts(wx, wy, ux, uy, s)
    fillFat(sb, _hx, _hy, 5, ink * 0.5f, INK_R, INK_G, INK_B, 0.92f * a)
    var f = 0
    while (f < 5) {
      fingerPts(f, wx, wy, ux, uy, s, open)
      sb.strokePolylineTapered(_pvX, _pvY, 3, 2.2f * s + ink, 1.4f * s + ink, INK_R, INK_G, INK_B, 0.92f * a, 0.92f * a)
      f += 1
    }
    // The bones: the forearm, the fingers, the palm over their roots
    _pvX(0) = x; _pvY(0) = y; _pvX(1) = wx; _pvY(1) = wy
    sb.strokePolylineTapered(_pvX, _pvY, 2, 2.8f * s, 2.2f * s, BONE_R * 0.86f, BONE_G * 0.84f, BONE_B * 0.8f, a, a)
    sb.strokeLine(x - 0.5f * s, y, wx - 0.5f * s, wy, 0.7f * s, 1f, 1f, 0.95f, 0.8f * a)
    f = 0
    while (f < 5) {
      fingerPts(f, wx, wy, ux, uy, s, open)
      sb.strokePolylineTapered(_pvX, _pvY, 3, 2.2f * s, 1.4f * s, BONE_R, BONE_G, BONE_B, a, a)
      // Its knuckle
      sb.fillOval(_pvX(1), _pvY(1), 1.15f * s, 1.0f * s, BONE_R * 0.8f, BONE_G * 0.76f, BONE_B * 0.66f, a, 6)
      f += 1
    }
    palmPts(wx, wy, ux, uy, s)
    sb.fillPolygon(_hx, _hy, 5, BONE_R, BONE_G, BONE_B, a)
    // A shadow between its bones, and its light
    sb.strokeLine(mix(_hx(0), _hx(3), 0.5f), mix(_hy(0), _hy(3), 0.5f), mix(_hx(0), _hx(3), 0.9f), mix(_hy(0), _hy(3), 0.9f),
      0.45f * s, 0.62f, 0.56f, 0.44f, 0.8f * a)
    sb.strokeLine(mix(_hx(1), _hx(3), 0.5f), mix(_hy(1), _hy(3), 0.5f), mix(_hx(1), _hx(3), 0.9f), mix(_hy(1), _hy(3), 0.9f),
      0.45f * s, 0.62f, 0.56f, 0.44f, 0.8f * a)
    // Its ragged sleeve round the forearm, just out of the ground
    val c0 = 1.8f * s; val c1 = 6.2f * s
    _hx(0) = x + ux * c0 - uy * 3.2f * s; _hy(0) = y + uy * c0 + ux * 3.2f * s
    _hx(1) = x + ux * c0 + uy * 3.2f * s; _hy(1) = y + uy * c0 - ux * 3.2f * s
    _hx(2) = x + ux * c1 + uy * 2.5f * s; _hy(2) = y + uy * c1 - ux * 2.5f * s
    _hx(3) = x + ux * c1 - uy * 2.5f * s; _hy(3) = y + uy * c1 + ux * 2.5f * s
    fillFat(sb, _hx, _hy, 4, ink * 0.5f, INK_R, INK_G, INK_B, 0.92f * a)
    sb.fillPolygon(_hx, _hy, 4, 0.34f, 0.36f, 0.3f, a)
    // Its torn edge: tatters hanging off it
    var r = 0
    while (r < 3) {
      val t = 0.2f + r * 0.3f
      val bx = mix(_hx(3), _hx(2), t); val by = mix(_hy(3), _hy(2), t)
      _polyXs3(0) = bx - uy * 0.9f * s; _polyYs3(0) = by + ux * 0.9f * s
      _polyXs3(1) = bx + uy * 0.9f * s; _polyYs3(1) = by - ux * 0.9f * s
      _polyXs3(2) = bx + ux * (1.4f + 0.6f * (r & 1)) * s; _polyYs3(2) = by + uy * (1.4f + 0.6f * (r & 1)) * s
      sb.fillPolygon(_polyXs3, _polyYs3, 3, 0.34f, 0.36f, 0.3f, a)
      r += 1
    }
    sb.strokeLine(mix(_hx(0), _hx(3), 0.25f), mix(_hy(0), _hy(3), 0.25f), mix(_hx(1), _hx(2), 0.25f), mix(_hy(1), _hy(2), 0.25f),
      0.5f * s, 0.5f, 0.52f, 0.44f, 0.8f * a)
  }

  // The hand a size up from the arm: what is seen of one of the dead is its grasping hand
  private final val HAND_K = 1.3f
  private val _hx = new Array[Float](6)
  private val _hy = new Array[Float](6)

  /** The palm, a pentagon from the wrist (wx, wy) up along (ux, uy), into _hx/_hy (convex). */
  private def palmPts(wx: Float, wy: Float, ux: Float, uy: Float, s0: Float): Unit = {
    val s = s0 * HAND_K
    // Across it: (-uy, ux) is to the right of up
    val ax = -uy; val ay = ux
    _hx(0) = wx - ax * 1.8f * s; _hy(0) = wy - ay * 1.8f * s
    _hx(1) = wx + ax * 1.8f * s; _hy(1) = wy + ay * 1.8f * s
    _hx(2) = wx + ax * 2.6f * s + ux * 3.4f * s; _hy(2) = wy + ay * 2.6f * s + uy * 3.4f * s
    _hx(3) = wx + ux * 4.0f * s; _hy(3) = wy + uy * 4.0f * s
    _hx(4) = wx - ax * 2.6f * s + ux * 3.4f * s; _hy(4) = wy - ay * 2.6f * s + uy * 3.4f * s
  }

  /** Finger `f` (4 the thumb) of a hand at the wrist (wx, wy) pointing up (ux, uy), open by `open`: its root,
    * knuckle and tip into _pvX/_pvY(0..2), the tip curling in as it closes. */
  private def fingerPts(f: Int, wx: Float, wy: Float, ux: Float, uy: Float, s0: Float, open: Float): Unit = {
    val s = s0 * HAND_K
    val ax = -uy; val ay = ux
    val thumb = f == 4
    val rx = if (thumb) -2.2f else FINGER_X(f); val ry = if (thumb) 1.6f else 3.6f
    val bx = wx + ax * rx * s + ux * ry * s; val by = wy + ay * rx * s + uy * ry * s
    // Its way out: up, spread by how open, the thumb out to the side
    val ang = if (thumb) -0.75f - 0.3f * open else FINGER_A(f) * (0.6f + 0.6f * open)
    val c = Math.cos(ang).toFloat; val sn = Math.sin(ang).toFloat
    val dx = ux * c + ax * sn; val dy = uy * c + ay * sn
    val l1 = (if (thumb) 2.3f else FINGER_L(f) * 0.55f) * s
    val l2 = (if (thumb) 1.8f else FINGER_L(f) * 0.48f) * s
    // The tip curls in toward the palm as it grasps
    val curl = (0.3f + 0.9f * (1f - open)) * (if (thumb) 1f else if (f < 2) 1f else -1f)
    val cc = Math.cos(curl).toFloat; val cs = Math.sin(curl).toFloat
    val ex = dx * cc - dy * cs; val ey = dy * cc + dx * cs
    _pvX(0) = bx; _pvY(0) = by
    _pvX(1) = bx + dx * l1; _pvY(1) = by + dy * l1
    _pvX(2) = _pvX(1) + ex * l2; _pvY(2) = _pvY(1) + ey * l2
  }

  /** One of the dead: a mound of turned earth with a skeletal hand and forearm `rise` of the way
   *  up out of it, leaning `lean` (screen x per unit of height), fingers open by `open`. */
  private[render] def deadHand(sb: ShapeBatch, x: Float, y: Float, rise: Float, lean: Float, open: Float,
                       a: Float, s: Float): Unit = {
    if (a <= 0.01f) return
    sb.fillOval(x, y + 1f, 9f * s + 1.6f, 3.8f * s + 1.6f, 0.1f, 0.07f, 0.04f, 0.85f * a, 12)
    sb.fillOval(x, y + 1f, 9f * s, 3.8f * s, 0.36f, 0.26f, 0.15f, a, 12)
    sb.fillOval(x - 1.6f * s, y, 6f * s, 2.2f * s, 0.5f, 0.38f, 0.23f, a, 10)
    sb.fillOval(x, y + 0.6f * s, 4.6f * s, 1.7f * s, 0.07f, 0.05f, 0.03f, 0.9f * a, 10)
    if (rise < 0.06f) return
    if (rise < 0.8f) {
      // Sinking back: only the fingers still out of the ground, curled like a claw
      var f = 0
      while (f < 4) {
        val fx = x + (f - 1.5f) * 2.4f * s
        val up = (5f + 3f * (1 - Math.abs(f - 1.5f) / 1.5f)) * s * (0.4f + 0.6f * rise)
        val bend = (if (f < 2) 1f else -1f) * 2.6f * s * rise
        sb.strokeLine(fx, y, fx + bend * 0.3f, y - up, 2.6f * s, 0.12f, 0.1f, 0.08f, 0.9f * a)
        sb.strokeLine(fx + bend * 0.3f, y - up, fx + bend, y - up * 0.72f, 2.3f * s, 0.12f, 0.1f, 0.08f, 0.9f * a)
        sb.strokeLine(fx, y, fx + bend * 0.3f, y - up, 1.4f * s, 0.93f, 0.9f, 0.8f, a)
        sb.strokeLine(fx + bend * 0.3f, y - up, fx + bend, y - up * 0.72f, 1.2f * s, 0.93f, 0.9f, 0.8f, a)
        f += 1
      }
      return
    }
    val h = 16f * s * rise
    val wx = x + lean * h; val wy = y - h
    val br = 0.93f; val bg = 0.9f; val bb = 0.8f
    val ir = 0.12f; val ig = 0.1f; val ib = 0.08f
    sb.strokeLine(x, y, wx, wy, 4.8f * s, ir, ig, ib, 0.9f * a)
    sb.strokeLine(x, y, wx, wy, 3f * s, br, bg, bb, a)
    // Fingers: four spread up and out, each in two joints, the tips curling in as it closes
    var pass = 0
    while (pass < 2) {
      var f = 0
      while (f < 5) {
        val thumb = f == 4
        val base = if (thumb) -Math.PI / 2 - 1.05 else -Math.PI / 2 + (f - 1.5) * 0.38 * (0.55 + 0.45 * open)
        val seg1 = (if (thumb) 4f else 6f) * s * rise
        val seg2 = (if (thumb) 3f else 5f) * s * rise
        val curl = (0.35 + 0.8 * (1 - open)) * (if (f < 2 || thumb) 1.0 else -1.0)
        val kx = wx + Math.cos(base).toFloat * seg1; val ky = wy + Math.sin(base).toFloat * seg1
        val tx = kx + Math.cos(base + curl).toFloat * seg2; val ty = ky + Math.sin(base + curl).toFloat * seg2
        if (pass == 0) {
          sb.strokeLine(wx, wy, kx, ky, 2.9f * s, ir, ig, ib, 0.9f * a)
          sb.strokeLine(kx, ky, tx, ty, 2.5f * s, ir, ig, ib, 0.9f * a)
        } else {
          sb.strokeLine(wx, wy, kx, ky, 1.6f * s, br, bg, bb, a)
          sb.strokeLine(kx, ky, tx, ty, 1.3f * s, br, bg, bb, a)
        }
        f += 1
      }
      if (pass == 0) sb.fillOval(wx, wy, 3.2f * s + 1.3f, 2.6f * s + 1.3f, ir, ig, ib, 0.9f * a, 10)
      else sb.fillOval(wx, wy, 3.2f * s, 2.6f * s, br, bg, bb, a, 10)
      pass += 1
    }
  }
}
