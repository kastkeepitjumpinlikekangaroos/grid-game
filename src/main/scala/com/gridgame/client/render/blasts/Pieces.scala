package com.gridgame.client.render.blasts

import GLBlastRenderers._
import BlastKit._

/** The building blocks the older engines still share: a point on the ground, cracks, debris (notes, leaves, feathers and
  * flecks), tendrils, a burnt scar, motes, swirls, glints, a splat and a pool of lava, streaks, a crown. The kits the
  * sprite quality pass drew the blasts on (`Toon`, `Matter`, `Arcana`) took the rest's place, and what no engine called
  * any more went (2026-12-10). */
private[blasts] object Pieces {
  /** A ground point: angle `th` round the footprint, `rho` of the way out. */
  @inline private[blasts] def gx(c: Float, rho: Float): Float = cx + c * rho * W

  @inline private[blasts] def gy(s: Float, rho: Float): Float = cy + s * rho * H

  /**
   * `n` jagged cracks out from the middle to `reach` of the footprint, growing over [g0, g1] and
   * fading from 60%, each with a fork. `glow` lights a thin line down their middles (lava, holy
   * light, runes), `ga` its strength.
   */
  private[blasts] def cracks(n: Int, reach: Float, g0: Float, g1: Float, width: Float,
                     r: Float, g: Float, b: Float, a: Float,
                     glowR: Float = 0f, glowG: Float = 0f, glowB: Float = 0f, ga: Float = 0f, sd: Int = 0): Unit = {
    if (layer != GROUND) return
    val grow = easeOut(seg(T, g0, g1))
    val al = a * tail(T, 0.6f)
    if (grow <= 0.01f || al <= 0.01f) return
    val s0 = seed + sd * 131
    var i = 0
    while (i < n) {
      val th = (i + 0.5f * hash(s0, i * 7 + 1)) * TWO_PI / n
      val c = cosf(th); val s = sinf(th)
      val full = reach * (0.65f + 0.35f * h01(s0, i * 7 + 2))
      val len = full * grow
      // A growing crack kinks as much for its length as the grown one does, and is no wider than its steps can carry:
      // its kinks a fixed size while it was short, it zigzagged back on itself and the stroke folded. Grown, the same.
      val kink = if (full > 0.08f) clamp01((len - 0.08f) / (full - 0.08f)) else 1f
      var j = 0
      while (j < 5) {
        val u = j / 4f
        val rho = 0.08f + (len - 0.08f) * u
        val off = if (j == 0) 0f else hash(s0 + i * 13, j) * 0.06f * kink
        _px(j) = cx + (c * rho - s * off) * W
        _py(j) = cy + (s * rho + c * off) * H
        j += 1
      }
      if (len > 0.1f) {
        val wk = Math.min(width * k, (len - 0.08f) * 0.25f * Math.min(W, H * 2f) * 1.6f)
        sb.strokePolylineTapered(_px, _py, 5, wk, 0.7f, r, g, b, al, al * 0.6f)
        if (ga > 0f) sb.strokePolylineTapered(_px, _py, 5, width * 0.34f * k, 0.3f, glowR, glowG, glowB, ga * al, 0.2f * ga * al)
        // A fork off the third point, out to one side
        val side = if (hash(s0, i * 7 + 3) > 0f) 1f else -1f
        val fa = th + side * 0.6f
        val fl = len * 0.35f
        _xs(0) = _px(2); _ys(0) = _py(2)
        _xs(1) = _px(2) + (cosf(fa) * fl * 0.5f) * W + hash(s0, i * 7 + 4) * 2f * kink
        _ys(1) = _py(2) + (sinf(fa) * fl * 0.5f) * H
        _xs(2) = _px(2) + cosf(fa + side * 0.2f) * fl * W
        _ys(2) = _py(2) + sinf(fa + side * 0.2f) * fl * H
        sb.strokePolylineTapered(_xs, _ys, 3, width * 0.6f * k, 0.5f, r, g, b, al * 0.9f, al * 0.4f)
      }
      i += 1
    }
  }

  // ── Debris ──
  // (the kinds Sonic still throws; the rest went with the engines that threw them)
  final val D_LEAF = 4      // a leaf with a midrib
  final val D_FEATHER = 5   // a feather with its quill
  final val D_NOTE = 8      // a music note
  final val D_FLECK = 13    // a tiny speck (spice, grit), no ink

  /**
   * `n` pieces flung out from the middle over [t0, t1] of the blast's life, each on its own
   * arc: out to `reach` of the footprint at most, `lift` units up at the top of the arc,
   * landing partway and fading by the end. `size` in units at the size of a 3-cell blast.
   * `shadow` lays a little shadow under the ones in the air, which is what shows their height.
   */
  private[blasts] def debris(kind: Int, n0: Int, t0: Float, t1: Float, reach: Float, lift: Float, size: Float,
                     r: Float, g: Float, b: Float, sd: Int, shadow: Boolean = false, from: Float = 0.05f): Unit = {
    if (layer != AIR) return
    val p = seg(T, t0, t1)
    if (p <= 0f || p >= 1f) return
    val n = Math.max(1, (n0 * det + 0.5f).toInt)
    val s0 = seed * 7 + sd * 977
    var i = 0
    while (i < n) {
      val hA = hash(s0, i * 5); val hB = h01(s0, i * 5 + 1); val hC = h01(s0, i * 5 + 2)
      val th = (i + 0.45f * hA) * TWO_PI / n
      val c = cosf(th); val s = sinf(th)
      val out = easeOut(Math.min(1f, p * 1.35f))
      val rho = from + (reach * (0.45f + 0.55f * hB) - from) * out
      val land = 0.5f + 0.35f * hC
      val tau = Math.min(1f, p / land)
      val z = lift * (0.5f + 0.5f * hB) * 4f * tau * (1f - tau)
      val x = gx(c, rho)
      val groundY = gy(s, rho)
      val y = groundY - z
      val a = if (p < land) 1f else 1f - (p - land) / (1f - land)
      val sz = size * k * (0.65f + 0.7f * hC)
      if (shadow && z > 3f && a > 0.05f) sb.fillOval(x, groundY, sz * 0.9f, sz * 0.36f, 0f, 0f, 0f, 0.2f * a, 8)
      piece(kind, x, y, sz, hA * 3f + p * (5f + 7f * hB) * (if ((i & 1) == 0) 1f else -1f), r, g, b, a)
      i += 1
    }
  }

  /** Rotate the unit shape in (_xs, _ys) by (c, s), scale it by `sz` and put it at (x, y). */
  @inline private[blasts] def place(n: Int, x: Float, y: Float, sz: Float, c: Float, s: Float): Unit = {
    var i = 0
    while (i < n) {
      val lx = _xs(i); val ly = _ys(i)
      _xs(i) = x + (lx * c - ly * s) * sz
      _ys(i) = y + (lx * s + ly * c) * sz
      i += 1
    }
  }

  /** One piece of debris, `sz` across, turned to `ang`. */
  private[blasts] def piece(kind: Int, x: Float, y: Float, sz: Float, ang: Float, r: Float, g: Float, b: Float, a: Float): Unit = {
    if (a <= 0.02f) return
    val c = cosf(ang); val s = sinf(ang)
    (kind: @scala.annotation.switch) match {
      case D_LEAF | D_FEATHER =>
        val len = if (kind == D_LEAF) 1.2f else 1.6f
        val wid = if (kind == D_LEAF) 0.52f else 0.36f
        // A lens: pointed at both ends, convex
        _xs(0) = len; _ys(0) = 0f; _xs(1) = len * 0.3f; _ys(1) = wid; _xs(2) = -len * 0.4f; _ys(2) = wid * 0.85f
        _xs(3) = -len; _ys(3) = 0f; _xs(4) = -len * 0.4f; _ys(4) = -wid * 0.85f; _xs(5) = len * 0.3f; _ys(5) = -wid
        place(6, x, y, sz, c, s)
        sb.strokePolygon(_xs, _ys, 6, 1.2f, ink(r), ink(g), ink(b), 0.85f * a)
        sb.fillPolygon(_xs, _ys, 6, r, g, b, a)
        val qx = c * sz * len * 1.25f; val qy = s * sz * len * 1.25f
        sb.strokeLine(x - qx, y - qy, x + qx * 0.8f, y + qy * 0.8f, 0.9f, ink(r) * 2f, ink(g) * 2f, ink(b) * 2f, 0.8f * a)
      case D_NOTE =>
        // A head, a stem and a flag
        val hx = x; val hy = y
        sb.fillOval(hx, hy, sz * 0.62f + 1.3f, sz * 0.46f + 1.3f, ink(r), ink(g), ink(b), 0.9f * a, 9)
        sb.strokeLine(hx + sz * 0.5f, hy, hx + sz * 0.5f, hy - sz * 2.1f, 2.6f, ink(r), ink(g), ink(b), 0.9f * a)
        sb.fillOval(hx, hy, sz * 0.62f, sz * 0.46f, r, g, b, a, 9)
        sb.strokeLine(hx + sz * 0.5f, hy, hx + sz * 0.5f, hy - sz * 2.1f, 1.3f, r, g, b, a)
        _xs(0) = hx + sz * 0.5f; _ys(0) = hy - sz * 2.1f
        _xs(1) = hx + sz * 1.25f; _ys(1) = hy - sz * 1.35f
        _xs(2) = hx + sz * 0.5f; _ys(2) = hy - sz * 1.45f
        sb.fillPolygon(_xs, _ys, 3, r, g, b, a)
      case _ => // D_FLECK
        sb.fillOval(x, y, sz * 0.5f, sz * 0.4f, r, g, b, a, 5)
    }
  }

  /**
   * A tendril growing out of the ground at (bx, by): heading off at screen angle `ang0`
   * (-π/2 is straight up), `len` long when `grow` is 1, curling by `curl` radians toward its tip.
   * Inked, then its colour, then a lit line along one side. Returns nothing; its points are
   * left in _px/_py for anything that hangs on it (leaves, suckers, thorns).
   */
  private[blasts] def tendril(bx: Float, by: Float, ang0: Float, len: Float, grow: Float, curl: Float, w0: Float,
                      r: Float, g: Float, b: Float, a: Float, n: Int = 9, wisp: Boolean = false,
                      hr: Float = -1f, hg: Float = 0f, hb: Float = 0f): Unit = {
    if (grow <= 0.02f || a <= 0.02f) return
    var ang = ang0
    var x = bx; var y = by
    val step = len * grow / (n - 1)
    var i = 0
    while (i < n) {
      val u = i.toFloat / (n - 1)
      _px(i) = x; _py(i) = y
      _pw(i) = w0 * (1f - 0.88f * u) + 0.6f
      _pa(i) = if (wisp) a * (1f - u * u) else a
      ang += curl * (0.25f + 1.5f * u) / (n - 1)
      x += cosf(ang) * step
      y += sinf(ang) * step
      i += 1
    }
    var j = 0
    while (j < n) { _pw(j) += 2.6f; _pa(j) *= 0.85f; j += 1 }
    sb.strokePolylineVar(_px, _py, _pw, _pa, n, ink(r), ink(g), ink(b))
    j = 0
    while (j < n) { _pw(j) -= 2.6f; _pa(j) /= 0.85f; j += 1 }
    sb.strokePolylineVar(_px, _py, _pw, _pa, n, r, g, b)
    j = 0
    while (j < n) { _pw(j) *= 0.32f; _pa(j) *= 0.8f; j += 1 }
    if (hr < 0f) sb.strokePolylineVar(_px, _py, _pw, _pa, n, lit(r), lit(g), lit(b))
    else sb.strokePolylineVar(_px, _py, _pw, _pa, n, hr, hg, hb)
  }

  /**
   * A burnt branching scar on the ground, the mark lightning leaves (a Lichtenberg figure):
   * `n` branches out to `reach`, each forking twice. Dark, with a line of the bolt's colour down
   * it that fades well before the scar does.
   */
  private[blasts] def scar(n: Int, reach: Float, r: Float, g: Float, b: Float, a: Float): Unit = {
    if (layer != GROUND) return
    val grow = easeOut(seg(T, 0f, 0.12f))
    val al = a * tail(T, 0.55f)
    val glow = a * (1f - seg(T, 0.05f, 0.45f))
    if (al <= 0.01f) return
    var i = 0
    while (i < n) {
      val s0 = seed * 11 + i * 71
      var ang = (i + 0.4f * hash(s0, 1)) * TWO_PI / n
      var x = cx; var y = cy
      val step = reach * grow / 5f
      var j = 0
      while (j < 6) {
        _px(j) = x; _py(j) = y
        ang += hash(s0, j + 2) * 0.55f
        x += cosf(ang) * step * W
        y += sinf(ang) * step * H
        j += 1
      }
      sb.strokePolylineTapered(_px, _py, 6, 4.4f * k, 0.8f, 0.08f, 0.07f, 0.06f, 0.6f * al, 0.25f * al)
      if (glow > 0.01f) sb.strokePolylineTapered(_px, _py, 6, 2f * k, 0.4f, r, g, b, glow, 0.2f * glow)
      // Two twigs off it
      var f = 0
      while (f < 2) {
        val at = 2 + f * 2
        val fa = ang + (if ((f & 1) == 0) 0.9f else -0.9f) + hash(s0, 20 + f) * 0.3f
        val fl = step * 1.3f
        val ex = _px(at) + cosf(fa) * fl * W; val ey = _py(at) + sinf(fa) * fl * H
        sb.strokeLine(_px(at), _py(at), ex, ey, 2.4f * k, 0.08f, 0.07f, 0.06f, 0.5f * al)
        if (glow > 0.01f) sb.strokeLine(_px(at), _py(at), ex, ey, 1.1f * k, r, g, b, 0.7f * glow)
        f += 1
      }
      i += 1
    }
  }

  /** Motes: `n` little lights rising `rise` units and drifting over [t0, t1], additive. */
  private[blasts] def motes(n0: Int, t0: Float, t1: Float, spread: Float, rise: Float, size: Float,
                    r: Float, g: Float, b: Float, a0: Float, sd: Int): Unit = {
    if (layer != AIR || T <= t0 || T >= t1) return
    val n = Math.max(1, (n0 * det + 0.5f).toInt)
    sb.setAdditiveBlend(true)
    var i = 0
    while (i < n) {
      val s0 = seed * 13 + sd * 97
      val start = t0 + (t1 - t0) * 0.4f * h01(s0, i * 3)
      val tau = seg(T, start, t1)
      if (tau > 0f && tau < 1f) {
        val th = (i + 0.5f * hash(s0, i * 3 + 1)) * TWO_PI / n
        val rho = spread * (0.2f + 0.8f * h01(s0, i * 3 + 2))
        val x = gx(cosf(th), rho) + sinf(tau * 5f + i) * 3f * k
        val y = gy(sinf(th), rho) - rise * k * easeOut(tau)
        val a = a0 * Math.min(1f, tau * 6f) * (1f - tau)
        val sz = size * k * (1f - 0.4f * tau)
        sb.fillOval(x, y, sz * 2.2f, sz * 2.2f, r, g, b, 0.3f * a, 8)
        sb.fillOval(x, y, sz, sz, mix(r, 1f, 0.5f), mix(g, 1f, 0.5f), mix(b, 1f, 0.5f), a, 6)
      }
      i += 1
    }
    sb.setAdditiveBlend(false)
  }

  /** `n` pieces whirled out and up round the middle over [t0, t1]: each turning `turns` times
    * round as it goes out to `reach`, rising to `lift` units and settling as it fades. Leaves,
    * feathers, nanites — what a gust or a swarm carries rather than what a blast throws. */
  private[blasts] def swirl(kind: Int, n0: Int, t0: Float, t1: Float, reach: Float, lift: Float, turns: Float, size: Float,
                    r: Float, g: Float, b: Float, sd: Int): Unit = {
    if (layer != AIR) return
    val p = seg(T, t0, t1)
    if (p <= 0f || p >= 1f) return
    val n = Math.max(1, (n0 * det + 0.5f).toInt)
    val s0 = seed * 83 + sd * 29
    var i = 0
    while (i < n) {
      val hB = h01(s0, i * 3); val hC = h01(s0, i * 3 + 1)
      val tau = seg(p, 0.12f * hC, 1f)
      if (tau > 0f && tau < 1f) {
        val dir = if ((i & 1) == 0) 1f else 0.8f
        val th = (i + 0.5f * hash(s0, i * 3 + 2)) * TWO_PI / n + turns * TWO_PI * easeOut(tau) * dir
        val rho = reach * (0.35f + 0.65f * hB) * easeOut3(Math.min(1f, tau * 1.6f))
        val z = lift * (0.6f + 0.4f * hC) * sinf(Math.min(1f, tau * 1.25f) * PI * 0.9f + 0.1f)
        val a = Math.min(1f, tau * 8f) * (1f - smooth(seg(tau, 0.6f, 1f)))
        piece(kind, gx(cosf(th), rho), gy(sinf(th), rho) - z * k, size * k * (0.75f + 0.5f * hB),
          th * 2.2f + tau * 9f, r, g, b, a)
      }
      i += 1
    }
  }

  /** A star flare twinkling somewhere on the blast for a moment in [t0, t1]. */
  private[blasts] def glints(n: Int, t0: Float, t1: Float, spread: Float, lift: Float, size: Float,
                     r: Float, g: Float, b: Float, a0: Float): Unit = {
    if (layer != AIR || T <= t0 || T >= t1) return
    var i = 0
    while (i < n) {
      val s0 = seed * 17 + i * 29
      val start = t0 + (t1 - t0) * 0.7f * h01(s0, 1)
      val p = seg(T, start, start + (t1 - t0) * 0.3f)
      if (p > 0f && p < 1f) {
        val th = h01(s0, 2) * TWO_PI
        val rho = spread * (0.2f + 0.8f * h01(s0, 3))
        val x = gx(cosf(th), rho); val y = gy(sinf(th), rho) - lift * k * h01(s0, 4)
        val a = a0 * (if (p < 0.3f) p / 0.3f else (1f - p) / 0.7f)
        sb.fillStarFlare(x, y, size * k * (0.6f + 0.4f * a), 2.2f, p * 1.5f, 0.5f, r, g, b, a)
      }
      i += 1
    }
  }

  /** A splat on the ground: a blob with a ragged edge (a fan, since its outline is a radius per
    * point), inked, with a gloss and drops round it. `size` of the footprint. */
  private[blasts] def splat(size: Float, grow: Float, r: Float, g: Float, b: Float, a: Float, sd: Int,
                    glossA: Float = 0.6f, drops: Int = 7): Unit = {
    if (layer != GROUND || a <= 0.01f || grow <= 0.01f) return
    val s0 = seed * 5 + sd * 313
    val n = 28
    // Lobes: the sum of a few waves round it, each with its own phase, and a little grain
    val p3 = hash(s0, 1) * PI; val p5 = hash(s0, 2) * PI; val p7 = hash(s0, 3) * PI
    var pass = 0
    while (pass < 2) {
      val extra = if (pass == 0) 1.8f else 0f
      var i = 0
      while (i < n) {
        val th = i * TWO_PI / n
        val wob = 0.14f * sinf(3f * th + p3) + 0.09f * sinf(5f * th + p5) + 0.05f * sinf(7f * th + p7)
        val rr = size * grow * (0.9f + wob + 0.03f * hash(s0, 10 + i))
        _xs(i) = cx + cosf(th) * (rr * W + extra)
        _ys(i) = cy + sinf(th) * (rr * H + extra * 0.6f)
        i += 1
      }
      if (pass == 0) sb.fillFan(cx, cy, _xs, _ys, n, ink(r), ink(g), ink(b), 0.85f * a)
      else sb.fillFan(cx, cy, _xs, _ys, n, r, g, b, a)
      pass += 1
    }
    // Drops flung round it
    var d = 0
    while (d < drops) {
      val th = (d + 0.5f * hash(s0, 40 + d)) * TWO_PI / drops
      val rho = size * grow * (1.1f + 0.45f * h01(s0, 50 + d))
      val x = gx(cosf(th), rho); val y = gy(sinf(th), rho)
      val ds = (2.2f + 2.6f * h01(s0, 60 + d)) * k * grow
      sb.fillOval(x, y, ds + 1.2f, ds * 0.6f + 1.2f, ink(r), ink(g), ink(b), 0.8f * a, 8)
      sb.fillOval(x, y, ds, ds * 0.6f, r, g, b, a, 8)
      d += 1
    }
    if (glossA > 0f) {
      sb.fillOval(cx - size * W * 0.25f, cy - size * H * 0.28f, size * W * 0.3f * grow, size * H * 0.16f * grow,
        lit(r), lit(g), lit(b), glossA * a, 12)
      sb.fillOval(cx + size * W * 0.2f, cy + size * H * 0.1f, size * W * 0.12f * grow, size * H * 0.07f * grow,
        lit(r), lit(g), lit(b), glossA * 0.7f * a, 8)
    }
  }

  /** A jet of liquid from (bx, by) to (tx, ty), `w` half-wide at its foot: four points, convex for
    * any lean a jet takes. */
  private def jet(bx: Float, by: Float, tx: Float, ty: Float, w: Float, r: Float, g: Float, b: Float, a: Float): Unit = {
    _xs(0) = bx - w; _ys(0) = by
    _xs(1) = tx; _ys(1) = ty
    _xs(2) = bx + w; _ys(2) = by
    _xs(3) = bx; _ys(3) = by + w * 0.32f
    sb.fillPolygon(_xs, _ys, 4, r, g, b, a)
  }

  // ── Pieces more than one engine draws ──

  /** Streaks racing out along the ground from `from` to `to` of the footprint over [t0, t1],
    * each a stroke that is thin and clear at its tail and bright at its head. */
  private[blasts] def streaks(n: Int, t0: Float, t1: Float, from: Float, to: Float, len: Float, w: Float,
                      r: Float, g: Float, b: Float, a0: Float, sd: Int): Unit = {
    if (layer != GROUND) return
    var i = 0
    while (i < n) {
      val s0 = seed * 47 + sd * 13
      val start = t0 + (t1 - t0) * 0.35f * h01(s0, i)
      val p = seg(T, start, t1)
      if (p > 0f && p < 1f) {
        val th = (i + 0.5f * hash(s0, 30 + i)) * TWO_PI / n
        val c = cosf(th); val s = sinf(th)
        val head = from + (to - from) * easeOut(p)
        val tl = Math.max(from, head - len)
        _xs(0) = gx(c, tl); _ys(0) = gy(s, tl)
        _xs(1) = gx(c, head); _ys(1) = gy(s, head)
        val a = a0 * (1f - p) * Math.min(1f, p * 6f)
        sb.strokePolylineTapered(_xs, _ys, 2, 0.6f, w * k + 2.2f, ink(r), ink(g), ink(b), 0f, 0.5f * a)
        sb.strokePolylineTapered(_xs, _ys, 2, 0.4f, w * k, r, g, b, 0f, a)
      }
      i += 1
    }
  }

  /** A pool of lava on the ground, bright when it lands and cooling to a dark crust, its cracks
    * still glowing. `hot` and `crust` are the two ends of its colour. */
  private[blasts] def lavaPool(size: Float, hr: Float, hg: Float, hb: Float, cr: Float, cg: Float, cb: Float, sd: Int): Unit = {
    if (layer != GROUND) return
    val cool = smooth(seg(T, 0.2f, 0.85f))
    val grow = easeOut3(seg(T, 0f, 0.14f))
    val a = tail(T, 0.72f)
    splat(size, grow, mix(hr, cr, cool), mix(hg, cg, cool), mix(hb, cb, cool), a, sd, glossA = 0f, drops = 6)
    // The heart of it stays hot longest
    val ha = (1f - cool) * a
    if (ha > 0.02f) sb.fillOval(cx, cy, W * size * 0.45f * grow, H * size * 0.4f * grow, 1f, 0.9f, 0.45f, 0.9f * ha, 16)
    cracks(5, size * 0.9f, 0.25f, 0.5f, 2.4f, cr * 0.5f, cg * 0.5f, cb * 0.5f, cool * 0.9f,
      1f, mix(0.55f, 0.35f, cool), 0.12f, cool * 0.95f, sd)
  }

  /**
   * A crown thrown up round a ring at `rho`: `n` jets flaring out and up to `h0` units, falling
   * back over [t0, t1], each with a drop leaving its tip. Water, or mud.
   */
  private[blasts] def crown(n0: Int, rho: Float, h0: Float, w0: Float, t0: Float, t1: Float,
                    r: Float, g: Float, b: Float, a0: Float, sd: Int): Unit = {
    val p = seg(T, t0, t1)
    if (p <= 0f || p >= 1f) return
    val n = Math.min(32, n0)
    val up = if (p < 0.35f) easeOut3(p / 0.35f) else 1f - smooth((p - 0.35f) / 0.65f)
    val a = a0 * tail(p, 0.6f)
    val s0 = seed + sd * 53
    var i = 0
    while (i < n) {
      val th = (i + 0.35f * hash(s0, i)) * TWO_PI / n
      _ux(i) = th
      _ordY(i) = gy(sinf(th), rho)
      i += 1
    }
    sortFarToNear(n)
    var j = 0
    while (j < n) {
      val i2 = _ord(j)
      val th = _ux(i2)
      val c = cosf(th); val s = sinf(th)
      val bx = gx(c, rho); val by = _ordY(i2)
      if (mine(by)) {
        val hh = h0 * k * (0.7f + 0.5f * h01(s0, 40 + i2)) * up
        if (hh > 2f) {
          val tx = bx + c * hh * 0.5f; val ty = by - hh + s * hh * 0.1f
          val w = w0 * k
          jet(bx, by + 0.8f, tx, ty - 1.8f, w + 1.4f, ink(r), ink(g), ink(b), 0.8f * a)
          jet(bx, by, tx, ty, w, r, g, b, a)
          sb.strokeLine(bx - w * 0.3f, by - 1f, tx - c * 0.5f, ty + 2f, 1.1f, lit(r), lit(g), lit(b), 0.85f * a)
          // A drop leaving the tip
          val dx = tx + c * hh * 0.2f * p; val dy = ty - 3f * k + p * p * 10f * k
          sb.fillOval(dx, dy, 2.4f * k + 1f, 2.8f * k + 1f, ink(r), ink(g), ink(b), 0.7f * a, 8)
          sb.fillOval(dx, dy, 2.4f * k, 2.8f * k, lit(r), lit(g), lit(b), a, 8)
        }
      }
      j += 1
    }
  }
}
