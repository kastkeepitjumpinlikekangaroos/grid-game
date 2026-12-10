package com.gridgame.client.render.blasts

import GLBlastRenderers._
import BlastKit._
import Pieces.{gx, gy}
import Toon.{INK, SHADE, BODY, LIGHT, HOT}

/**
 * The cartoon kit's matter (the sprite quality pass, 2026-12-10): what the liquids, the water, the earth, the
 * ice and the growing things blow up into, in `Toon`'s way — bold shapes read from tables, each inked by its own
 * outline pushed out and filled behind it, lit from the upper left in one gradient fan (a third of a three-tone
 * fan's indices), nothing soft. A splat of goo with a gloss and drops round it, and its pop; drops flung on arcs that
 * fall with their weight, pointing the way they fly, and splatting where they land; a crown of water; a column;
 * cracks run out over the ground with a lit lip; dust rolling out along the ground; crystals and rock spikes thrust
 * up and shattering; leaves and petals drifting down, fluttering; bubbles; a star, a frost star, a crater's bowl, a
 * swoosh, a two-tone burst. What lies on the ground is drawn in the ground layer, so it hides nobody.
 *
 * Its own scratch arrays (`_mx`, `_my`, and `colL`/`colR`/`colY`, which the engines borrow for a shape of their
 * own), so a shape here never clobbers `BlastKit`'s or `Toon`'s. Every table's points follow the shape's size on the
 * screen (`ptsFor`), as an oval's segments do: count at Low's density as well as 4K's.
 */
private[blasts] object Matter {
  /** The unit circle in n points, n up to 32. */
  private val UC = new Array[Array[Float]](33)
  private val US = new Array[Array[Float]](33)
  locally {
    var n = 3
    while (n <= 32) {
      val c = new Array[Float](n); val s = new Array[Float](n)
      var j = 0
      while (j < n) {
        val a = j * 2 * Math.PI / n
        c(j) = Math.cos(a).toFloat; s(j) = Math.sin(a).toFloat
        j += 1
      }
      UC(n) = c; US(n) = s
      n += 1
    }
  }

  private val _mx = new Array[Float](40)
  private val _my = new Array[Float](40)
  private val _mr = new Array[Float](40)
  private val _mw = new Array[Float](12)
  private val _ma = new Array[Float](12)

  /** How many points a round thing `rPx` pixels across gets: 24 for a big one, 16, or 12 for a small one. */
  @inline private def ptsFor(rPx: Float): Int = if (rPx >= 60f) 24 else if (rPx >= 24f) 16 else 12

  // ── A splat ────────────────────────────────────────────────────────
  /**
   * A splat lying on the ground, `size` of the footprint across when `grow` is 1: its outline a sum of waves round
   * it (lobes, not a jagged polygon), inked, shaded from a gloss toward the upper left to its shade at its rim in one
   * gradient fan, a glint on it, and `drops` drops lying round it. In the ground layer.
   */
  def splat(size: Float, grow: Float, sd: Int, p: Array[Float], a: Float, drops: Int = 4,
            glint: Boolean = true, inkA: Float = 0.92f, maxPts: Int = 24): Unit = {
    if (layer != GROUND || a <= 0.01f || grow <= 0.01f) return
    val rx = W * size * grow; val ry = H * size * grow
    val n = Math.min(maxPts, ptsFor(rx * sb.pixelsPerUnit))
    val c0 = UC(n); val s0 = US(n)
    val s1 = seed * 5 + sd * 313
    val p3 = hash(s1, 1) * PI; val p5 = hash(s1, 2) * PI; val p7 = hash(s1, 3) * PI
    var i = 0
    while (i < n) {
      val th = i * TWO_PI / n
      _mr(i) = 0.9f + 0.14f * sinf(3f * th + p3) + 0.09f * sinf(5f * th + p5) + 0.05f * sinf(7f * th + p7)
      i += 1
    }
    val e = 1.9f * k
    i = 0
    while (i < n) {
      _mx(i) = cx + c0(i) * (rx * _mr(i) + e); _my(i) = cy + s0(i) * (ry * _mr(i) + e * 0.7f)
      i += 1
    }
    sb.fillFan(cx, cy, _mx, _my, n, p(INK), p(INK + 1), p(INK + 2), inkA * a)
    i = 0
    while (i < n) {
      _mx(i) = cx + c0(i) * rx * _mr(i); _my(i) = cy + s0(i) * ry * _mr(i)
      i += 1
    }
    sb.fillFanGradient(cx - rx * 0.22f, cy - ry * 0.26f, _mx, _my, n, p(LIGHT), p(LIGHT + 1), p(LIGHT + 2), a,
      mix(p(BODY), p(SHADE), 0.6f), mix(p(BODY + 1), p(SHADE + 1), 0.6f), mix(p(BODY + 2), p(SHADE + 2), 0.6f), a)
    if (glint) sb.fillOval(cx - rx * 0.36f, cy - ry * 0.4f, rx * 0.17f, ry * 0.1f, p(HOT), p(HOT + 1), p(HOT + 2), 0.9f * a, 8)
    var d = 0
    while (d < drops) {
      val th = (d + 0.5f * hash(s1, 40 + d)) * TWO_PI / drops
      val rho = size * grow * (1.12f + 0.38f * h01(s1, 50 + d))
      val x = gx(cosf(th), rho); val y = gy(sinf(th), rho)
      val ds = (1.6f + 2f * h01(s1, 60 + d)) * k * grow
      sb.fillOval(x, y, ds + 1.3f, ds * 0.62f + 1.1f, p(INK), p(INK + 1), p(INK + 2), inkA * a, 6)
      sb.fillOval(x, y, ds, ds * 0.62f, p(BODY), p(BODY + 1), p(BODY + 2), a, 6)
      d += 1
    }
  }

  // ── A splat's pop ──────────────────────────────────────────────────
  /**
   * The pop where something wet struck, over the first `len` of the blast: a flower of `p` with `lobes` round lobes
   * (up to 8), `size` of the footprint across, bursting out past its size and slumping into its splat, its heart HOT
   * going to BODY at its lobes, inked. What says "splat" before the splat itself lies there. In the ground layer,
   * over the splat (draw it after): a burst that stood up in the air hid whoever it struck.
   */
  def splatPop(len: Float, size: Float, lobes: Int, p: Array[Float], lift: Float = 0.02f): Unit = {
    if (layer != GROUND || T >= len) return
    val u = T / len
    val sc = Toon.popBack(Math.min(1f, u * 2.2f)) * (1f - 0.3f * smooth(seg(u, 0.5f, 1f)))
    val a = 1f - smooth(seg(u, 0.55f, 1f))
    val r = W * size * sc
    if (r < 1.5f || a <= 0.02f) return
    val lb = Math.max(3, Math.min(8, lobes))
    val n = lb * 4
    val x = cx; val y = cy - H * lift
    val rot = hash(seed, 51) * PI
    var pass = 0
    while (pass < 2) {
      val e = if (pass == 0) 2.2f * k else 0f
      var i = 0
      while (i < n) {
        val th = rot + i * TWO_PI / n
        val q = i & 3
        val lobe = 0.85f + 0.3f * h01(seed + 51, i >> 2)
        val rr = r * (if (q == 0) 0.5f else if (q == 2) lobe else 0.93f * lobe) + e
        _mx(i) = x + cosf(th) * rr; _my(i) = y + sinf(th) * rr * 0.62f
        i += 1
      }
      if (pass == 0) sb.fillFan(x, y, _mx, _my, n, p(INK), p(INK + 1), p(INK + 2), 0.95f * a)
      else sb.fillFanGradient(x - r * 0.1f, y - r * 0.1f, _mx, _my, n, p(HOT), p(HOT + 1), p(HOT + 2), a,
        p(BODY), p(BODY + 1), p(BODY + 2), a)
      pass += 1
    }
  }

  // ── Drops ──────────────────────────────────────────────────────────
  // A drop's outline: a round head and a tail back along its flight (the tail's length is the drop's own)
  private val TDU = Array(0f, -0.42f, 0.54f, 1f, 0.54f, -0.42f)
  private val TDV = Array(0f, 0.91f, 0.84f, 0f, -0.84f, -0.91f)

  /** A drop at (x, y) flying along (dx, dy) (a unit vector), its head `s` across and its tail `tail` heads behind it:
    * inked, its body, a glint on its head. Two fills of six points and a small oval. */
  def teardrop(x: Float, y: Float, dx: Float, dy: Float, s: Float, tail: Float, p: Array[Float], a: Float,
               body: Int = BODY): Unit = {
    if (a <= 0.02f || s < 0.5f) return
    var pass = 0
    while (pass < 2) {
      val r = if (pass == 0) s + 1.3f else s
      var i = 0
      while (i < 6) {
        val u = if (i == 0) -(tail * s + (if (pass == 0) 1.8f else 0f)) else TDU(i) * r
        val v = TDV(i) * r
        _mx(i) = x + dx * u - dy * v; _my(i) = y + dy * u + dx * v
        i += 1
      }
      if (pass == 0) sb.fillPolygon(_mx, _my, 6, p(INK), p(INK + 1), p(INK + 2), 0.92f * a)
      else sb.fillPolygon(_mx, _my, 6, p(body), p(body + 1), p(body + 2), a)
      pass += 1
    }
    if (s > 2.8f) sb.fillOval(x - s * 0.3f, y - s * 0.34f, s * 0.3f, s * 0.24f, p(HOT), p(HOT + 1), p(HOT + 2), 0.9f * a, 6)
  }

  /**
   * Drops flung out over [t0, t1] on arcs that fall with their weight: up to `lift` units at their top, out to
   * `reach` of the footprint, each pointing the way it flies (its tail stretched by its speed), and, where it lands,
   * a small splat lying on the ground (the ground layer's) that fades by t1. Out from `from` of the footprint, and
   * from `z0` units up (a geyser's top), falling to the ground.
   */
  def drops(n0: Int, t0: Float, t1: Float, reach: Float, lift: Float, size: Float, p: Array[Float], sd: Int,
            from: Float = 0.1f, land: Boolean = true, z0: Float = 0f, tailK: Float = 1f): Unit = {
    val u = seg(T, t0, t1)
    if (u <= 0f || u >= 1f) return
    val n = Math.max(1, (n0 * det + 0.5f).toInt)
    val s0 = seed * 13 + sd * 733
    var i = 0
    while (i < n) {
      val hA = hash(s0, i * 4); val hB = h01(s0, i * 4 + 1); val hC = h01(s0, i * 4 + 2)
      val fly = 0.42f + 0.3f * hC
      val v = u / fly
      val th = (i + 0.5f * hA) * TWO_PI / n
      val c = cosf(th); val s = sinf(th)
      val d = reach * (0.5f + 0.5f * hB)
      val sz = size * k * (0.7f + 0.55f * hC)
      if (v < 1f) {
        if (layer == AIR) {
          val rho = from + (d - from) * v
          val zM = lift * k * (0.55f + 0.45f * hB)
          val zz = z0 * k * (0.8f + 0.4f * hC)
          val z = zz * (1f - v) + zM * 4f * v * (1f - v)
          val x = gx(c, rho); val y = gy(s, rho) - z
          val vx = c * (d - from) * W; val vy = s * (d - from) * H - (zM * 4f * (1f - 2f * v) - zz)
          val vl = Math.max(0.01f, Math.sqrt(vx * vx + vy * vy).toFloat)
          val tl = (1.2f + Math.min(1.6f, vl / (zM * 4f + W * reach) * 2.2f)) * tailK
          teardrop(x, y, vx / vl, vy / vl, sz, tl, p, 1f)
        }
      } else if (land && layer == GROUND) {
        // where it landed: a little splat, spreading and fading
        val w = (u - fly) / (1f - fly)
        val a = 1f - smooth(seg(w, 0.35f, 1f))
        if (a > 0.02f) {
          val x = gx(c, d); val y = gy(s, d)
          val ss = sz * (1f + 0.45f * easeOut(Math.min(1f, w * 4f)))
          sb.fillOval(x, y, ss + 1.2f, ss * 0.5f + 1f, p(INK), p(INK + 1), p(INK + 2), 0.85f * a, 6)
          sb.fillOval(x, y, ss, ss * 0.5f, p(BODY), p(BODY + 1), p(BODY + 2), a, 6)
        }
      }
      i += 1
    }
  }

  // ── A crown of water ───────────────────────────────────────────────
  /**
   * A crown thrown up round a ring `rho` of the footprint out over [t0, t1]: a wall of `p` popping up to `h0` units,
   * flaring out as it rises, its rim scalloped into `tips` points (even, up to 12) with a ball of it on each that leaves
   * it and falls as the wall sinks back. Its far half is the ground layer's (seen from inside, under whoever stands in
   * it), its near half the air's, lit at its rim and see-through toward its foot. Two bands and a ball a point.
   */
  def crown(tips0: Int, rho: Float, h0: Float, t0: Float, t1: Float, p: Array[Float], sd: Int, a0: Float = 1f,
            flare: Float = 0.35f, ball: Float = 2.6f, inner: Int = HOT): Unit = {
    val q = seg(T, t0, t1)
    if (q <= 0f || q >= 1f) return
    val up = if (q < 0.28f) Toon.popBack(q / 0.28f) else 1f - smooth((q - 0.28f) / 0.72f)
    val a = a0 * tail(q, 0.7f)
    if (a <= 0.02f || up <= 0.02f) return
    val tips = Math.max(4, Math.min(12, tips0 & ~1))
    val half = tips / 2
    val m = tips                       // stations a half: a tip at every odd one
    val front = layer == AIR
    val th0 = if (front) 0f else PI
    val s0 = seed + sd * 53
    val rot = hash(s0, 9) * 0.4f
    val rb = rho                       // the foot
    val rt = rho * (1f + flare * Math.min(1f, up))
    val hh = h0 * k * up
    var pass = 0
    while (pass < 2) {
      val e = if (pass == 0) 1.6f else 0f
      val n = 2 * (m + 1)
      var i = 0
      while (i <= m) {
        val th = th0 + rot + PI * i / m
        val c = cosf(th); val s = sinf(th)
        val tip = (i & 1) == 1
        val hi = hh * (if (tip) 0.85f + 0.3f * h01(s0, i + (if (front) 0 else 40)) else 0.52f)
        val ex = if (i == 0) -e * c else if (i == m) e * -c else 0f
        _mx(i) = gx(c, rt) + c * e * 0.4f - ex; _my(i) = gy(s, rt) - hi - e
        _mx(n - 1 - i) = gx(c, rb) - ex; _my(n - 1 - i) = gy(s, rb) + e * 0.5f
        i += 1
      }
      if (pass == 0) sb.fillRibbon(_mx, _my, n, p(INK), p(INK + 1), p(INK + 2), 0.85f * a)
      else if (front) sb.fillRibbonGradient(_mx, _my, n, p(LIGHT), p(LIGHT + 1), p(LIGHT + 2), a,
        p(SHADE), p(SHADE + 1), p(SHADE + 2), 0.3f * a)
      else sb.fillRibbonGradient(_mx, _my, n, p(inner), p(inner + 1), p(inner + 2), a,
        p(BODY), p(BODY + 1), p(BODY + 2), 0.8f * a)
      pass += 1
    }
    // its lit rim on the near half
    if (front) sb.strokePolyline(_mx, _my, m + 1, Math.max(1f, 1.3f * k), p(HOT), p(HOT + 1), p(HOT + 2), 0.9f * a)
    // a ball on each tip, sitting on it as it rises, then leaving it and falling as the wall sinks
    val f = seg(q, 0.28f, 1f)
    val bs0 = Math.min(ball * k, PI * rt * W / m * 0.36f)
    var t = 0
    while (t < half) {
      val i = t * 2 + 1
      val th = th0 + rot + PI * i / m
      val c = cosf(th); val s = sinf(th)
      val hi = hh * (0.85f + 0.3f * h01(s0, i + (if (front) 0 else 40)))
      val ro = rt + 0.3f * f
      val gyy = gy(s, ro)
      val by = gy(s, rt) - hi - bs0 * 0.55f - h0 * k * (1.4f * f - 2.6f * f * f)
      val bs = bs0 * (1f - 0.3f * f)
      if (by < gyy - bs) {
        val bx = gx(c, ro)
        sb.fillOval(bx, by, bs + 1.3f, bs * 1.1f + 1.3f, p(INK), p(INK + 1), p(INK + 2), 0.9f * a, 10)
        sb.fillOval(bx, by, bs, bs * 1.1f, p(LIGHT), p(LIGHT + 1), p(LIGHT + 2), a, 10)
      }
      t += 1
    }
  }

  // ── A column ───────────────────────────────────────────────────────
  /** A column's stations, from its foot up: its left and right edges and how high each is on the screen. */
  private[blasts] val colL = new Array[Float](16)
  private[blasts] val colR = new Array[Float](16)
  private[blasts] val colY = new Array[Float](16)

  /** A column standing up through `m` stations (`colL`, `colR`, `colY`, foot first): with `ink`, filled in `p`'s INK
    * (its edges pushed out by the caller), else lit across from its left edge (LIGHT) to its right (SHADE): a geyser's
    * water, a spout of sand. One band. */
  def column(m: Int, ink: Boolean, p: Array[Float], a: Float): Unit = {
    if (a <= 0.01f || m < 2) return
    val n = 2 * m
    var i = 0
    while (i < m) {
      _mx(i) = colL(i); _my(i) = colY(i)
      _mx(n - 1 - i) = colR(i); _my(n - 1 - i) = colY(i)
      i += 1
    }
    if (ink) sb.fillRibbon(_mx, _my, n, p(INK), p(INK + 1), p(INK + 2), 0.92f * a)
    else sb.fillRibbonGradient(_mx, _my, n, p(LIGHT), p(LIGHT + 1), p(LIGHT + 2), a, p(SHADE), p(SHADE + 1), p(SHADE + 2), a)
  }

  /** A streak of HOT up a column `at` of the way across it, from its second station to its last but one. */
  def streak(m: Int, at: Float, w: Float, p: Array[Float], a: Float): Unit = {
    if (a <= 0.01f || m < 4) return
    var i = 1
    while (i < m - 1) {
      _mx(i - 1) = colL(i) + (colR(i) - colL(i)) * at; _my(i - 1) = colY(i)
      i += 1
    }
    sb.strokePolylineTapered(_mx, _my, m - 2, w, w * 0.4f, p(HOT), p(HOT + 1), p(HOT + 2), a, 0.6f * a)
  }

  // ── Cracks ─────────────────────────────────────────────────────────
  /**
   * `n` cracks run out over the ground from the middle to `reach` of the footprint over [g0, g1], each a jagged
   * tapered line of `p`'s INK with a lit lip along its far side (LIGHT), a fork off it, a glow down its middle where
   * `ga` is above nought (lava, a rune, gold), fading from `out`. A crack is straight while it is short and kinks as
   * it runs, and it is never wider than its kinks can carry, so it never folds. The lip only where it is three pixels
   * wide (at Low it was a line nobody saw, at the cost of the crack again).
   */
  def cracks(n: Int, reach: Float, g0: Float, g1: Float, width: Float, p: Array[Float], a0: Float,
             gr: Float = 0f, gg: Float = 0f, gb: Float = 0f, ga: Float = 0f, out: Float = 0.6f, sd: Int = 0,
             lip: Boolean = true): Unit = {
    if (layer != GROUND) return
    val grow = easeOut(seg(T, g0, g1))
    val al = a0 * tail(T, out)
    if (grow <= 0.02f || al <= 0.01f) return
    val s0 = seed * 3 + sd * 137
    var i = 0
    while (i < n) {
      val th = (i + 0.5f * hash(s0, i * 7 + 1)) * TWO_PI / n
      val c = cosf(th); val s = sinf(th)
      val len = reach * (0.62f + 0.38f * h01(s0, i * 7 + 2)) * grow
      if (len > 0.1f) {
        val segLen = (len - 0.07f) / 4f
        // the kinks: a share of each step's length, so the bend is the same for a short crack as a long one
        var j = 0
        while (j < 5) {
          val rho = 0.07f + segLen * j
          val off = if (j == 0 || j == 4) 0f else hash(s0 + i * 13, j) * segLen * 0.45f
          _mx(j) = cx + (c * rho - s * off) * W
          _my(j) = cy + (s * rho + c * off) * H
          j += 1
        }
        val stepPx = Math.max(1f, segLen * Math.min(W, H * 2f))
        val w = Math.min(width * k, stepPx * 1.6f)
        if (lip && w * sb.pixelsPerUnit >= 3f) {
          // the lip: the same line a little lower, lit (its far wall catching the light)
          var m = 0
          while (m < 5) { _my(m) += w * 0.45f; m += 1 }
          sb.strokePolylineTapered(_mx, _my, 5, w * 0.9f + 1f, 0.6f, p(LIGHT), p(LIGHT + 1), p(LIGHT + 2), 0.8f * al, 0.3f * al)
          m = 0
          while (m < 5) { _my(m) -= w * 0.45f; m += 1 }
        }
        sb.strokePolylineTapered(_mx, _my, 5, w + 1.2f, 0.7f, p(INK), p(INK + 1), p(INK + 2), 0.95f * al, 0.5f * al)
        if (ga > 0f) sb.strokePolylineTapered(_mx, _my, 5, w * 0.42f, 0.3f, gr, gg, gb, ga * al, 0.25f * ga * al)
        // a fork off its middle, out to one side
        val side = if (hash(s0, i * 7 + 3) > 0f) 1f else -1f
        val fa = th + side * 0.62f
        val fl = len * 0.34f
        _mx(5) = _mx(2); _my(5) = _my(2)
        _mx(6) = _mx(2) + cosf(fa) * fl * 0.5f * W; _my(6) = _my(2) + sinf(fa) * fl * 0.5f * H
        _mx(7) = _mx(2) + cosf(fa + side * 0.22f) * fl * W; _my(7) = _my(2) + sinf(fa + side * 0.22f) * fl * H
        val fw = Math.min(w * 0.62f, fl * 0.5f * Math.min(W, H * 2f))
        drawFork(fw, p, al, gr, gg, gb, ga)
      }
      i += 1
    }
  }

  private def drawFork(fw: Float, p: Array[Float], al: Float, gr: Float, gg: Float, gb: Float, ga: Float): Unit = {
    var m = 0
    while (m < 3) { _mx(m) = _mx(5 + m); _my(m) = _my(5 + m); m += 1 }
    sb.strokePolylineTapered(_mx, _my, 3, fw + 1f, 0.5f, p(INK), p(INK + 1), p(INK + 2), 0.9f * al, 0.4f * al)
    if (ga > 0f) sb.strokePolylineTapered(_mx, _my, 3, fw * 0.4f, 0.3f, gr, gg, gb, ga * al, 0.2f * ga * al)
  }

  // ── Dust on the ground ─────────────────────────────────────────────
  /**
   * Dust rolling out along the ground over [t0, t1]: `n` flat clouds (up to 12) from `from` of the footprint out to
   * `to`, swelling to `size` units, turning over as they roll, then shrinking away and thinning. Barely inked, and
   * in the ground layer, under whoever stands in it: dust at their feet that hides nobody.
   */
  def dust(n0: Int, t0: Float, t1: Float, from: Float, to: Float, size: Float, p: Array[Float], a0: Float, sd: Int,
           flat: Float = 0.5f, inkA: Float = 0.4f): Unit = {
    if (layer != GROUND || T <= t0 || T >= t1) return
    val n = Math.min(12, Math.max(1, (n0 * (0.5f + 0.5f * det) + 0.5f).toInt))
    val s00 = seed * 17 + sd * 211
    var m = 0
    var i = 0
    while (i < n) {
      val hA = hash(s00, i * 3); val hB = h01(s00, i * 3 + 1); val hC = h01(s00, i * 3 + 2)
      val start = t0 + (t1 - t0) * 0.18f * hC
      val u = seg(T, start, t1)
      if (u > 0f && u < 1f) {
        val th = (i + 0.5f * hA) * TWO_PI / n
        val e = easeOut3(u)
        val rho = from + (to - from) * e * (0.8f + 0.2f * hB)
        val r = size * k * (0.75f + 0.45f * hC) * (0.55f + 0.45f * easeOut(Math.min(1f, u * 2.5f))) *
          (1f - 0.5f * smooth(seg(u, 0.55f, 1f)))
        _mx(m) = gx(cosf(th), rho); _my(m) = gy(sinf(th), rho) - r * flat * 0.4f
        _mr(m) = r
        _ma(m) = a0 * Math.min(1f, u * 10f) * (1f - smooth(seg(u, 0.5f, 1f)))
        // it rolls: turned by how far it has gone over how big it is, the way it goes
        _mw(m) = hA * 3f + (rho - from) * W / Math.max(4f, r) * (if (cosf(th) >= 0f) 1f else -1f)
        m += 1
      }
      i += 1
    }
    i = 0
    while (i < m) { puff(_mx(i), _my(i), _mr(i), _mr(i) * flat, _mw(i), s00 + i, 1.5f * k, p, inkA * _ma(i), true); i += 1 }
    i = 0
    while (i < m) { puff(_mx(i), _my(i), _mr(i), _mr(i) * flat, _mw(i), s00 + i, 0f, p, _ma(i), false); i += 1 }
  }

  // A puff of dust: four round bumps of four points, or of three under 30 pixels across (dust lying flat is plain; Toon's
  // clouds of six bumps are for what rises)
  private val _pfx = new Array[Float](16)
  private val _pfy = new Array[Float](16)

  /** A puff of dust at (x, y), (rx, ry) its size, turned `rot`: its ink pushed out `inkW` (`ink`), or its body lit toward
    * the upper left to its shade at its edge. */
  def puff(x: Float, y: Float, rx: Float, ry: Float, rot: Float, sd: Int, inkW: Float, p: Array[Float], a: Float,
           ink: Boolean): Unit = {
    if (a <= 0.02f || rx < 1f) return
    val pn = if (rx * sb.pixelsPerUnit >= 30f) 16 else 12
    val c0 = UC(pn); val s0 = US(pn)
    val cr = cosf(rot); val sr = sinf(rot)
    var i = 0
    while (i < pn) {
      val c = c0(i) * cr - s0(i) * sr; val s = s0(i) * cr + c0(i) * sr
      // four round bumps: a cusp, then the bump's shoulder, top and shoulder (three a bump at twelve points)
      val q = if (pn == 16) i & 3 else i % 3
      val prof = if (pn == 16) (if (q == 0) 0.84f else if (q == 2) 1f else 0.96f) else (if (q == 0) 0.86f else 0.99f)
      val rr = prof * (1f + 0.12f * hash(sd, if (pn == 16) i >> 2 else i / 3))
      _pfx(i) = x + c * (rx * rr + inkW); _pfy(i) = y + s * (ry * rr + inkW)
      i += 1
    }
    if (ink) sb.fillFan(x, y, _pfx, _pfy, pn, p(INK), p(INK + 1), p(INK + 2), a)
    else sb.fillFanGradient(x - rx * 0.3f, y - ry * 0.34f, _pfx, _pfy, pn, p(LIGHT), p(LIGHT + 1), p(LIGHT + 2), a,
      mix(p(BODY), p(SHADE), 0.55f), mix(p(BODY + 1), p(SHADE + 1), 0.55f), mix(p(BODY + 2), p(SHADE + 2), 0.55f), a)
  }

  // ── Crystals and rock spikes ───────────────────────────────────────
  /**
   * A crystal (or a spike of rock) standing at (bx, by) on the ground, `h` tall and `w` half-wide at its foot, its tip
   * `lean` aside: its silhouette inked, its face toward the light in LIGHT and its far face in SHADE meeting along a
   * ridge, a glint of HOT up its lit edge.
   */
  def crystal(bx: Float, by: Float, w: Float, h: Float, lean: Float, p: Array[Float], a: Float, glint: Boolean = true): Unit = {
    if (h < 1.5f || a <= 0.02f) return
    val tx = bx + lean; val ty = by - h
    val fx = bx + w * 0.12f; val fy = by + w * 0.42f
    val e = 1.6f
    _mx(0) = bx - w - e; _my(0) = by + e * 0.3f
    _mx(1) = tx; _my(1) = ty - e * 1.4f
    _mx(2) = bx + w + e; _my(2) = by + e * 0.3f
    _mx(3) = fx; _my(3) = fy + e
    sb.fillPolygon(_mx, _my, 4, p(INK), p(INK + 1), p(INK + 2), 0.95f * a)
    _mx(0) = bx - w; _my(0) = by
    _mx(1) = tx; _my(1) = ty
    _mx(2) = fx; _my(2) = fy
    sb.fillPolygon(_mx, _my, 3, p(LIGHT), p(LIGHT + 1), p(LIGHT + 2), a)
    _mx(0) = fx; _my(0) = fy
    _mx(1) = tx; _my(1) = ty
    _mx(2) = bx + w; _my(2) = by
    sb.fillPolygon(_mx, _my, 3, p(SHADE), p(SHADE + 1), p(SHADE + 2), a)
    // a band of its body up the middle of its lit face, so it is faceted and not flat
    _mx(0) = bx - w * 0.35f; _my(0) = by + w * 0.18f
    _mx(1) = tx; _my(1) = ty
    _mx(2) = fx; _my(2) = fy
    sb.fillPolygon(_mx, _my, 3, p(BODY), p(BODY + 1), p(BODY + 2), a)
    if (glint && h > 14f) sb.strokeLine(bx - w * 0.62f, by - h * 0.06f, tx - w * 0.08f, ty + h * 0.16f, Math.max(1f, w * 0.18f),
      p(HOT), p(HOT + 1), p(HOT + 2), 0.9f * a)
  }

  /**
   * Crystals (or spikes of rock) thrust up on a ring at `rho` (± `jitter`), `n` of them (up to 24): each pops up
   * over [t0, t0 + 0.07] past its height, holds, and from `end` either sinks back or, with `shatter`, is gone at
   * once (its shards are the engine's to throw). `tilt` leans them out from the middle. This layer's, far to near.
   */
  def crystalRing(n0: Int, rho: Float, jitter: Float, h0: Float, t0: Float, end: Float, p: Array[Float], sd: Int,
                  tilt: Float = 0.2f, shatter: Boolean = false, wK: Float = 0.3f, spread: Float = 0.05f): Unit = {
    val n = Math.min(24, n0)
    val s0 = seed * 37 + sd * 101
    var i = 0
    while (i < n) {
      val th = (i + 0.4f * hash(s0, i)) * TWO_PI / n
      val rr = rho + jitter * hash(s0, 20 + i)
      _ux(i) = th; _us(i) = rr; _ordY(i) = gy(sinf(th), rr)
      i += 1
    }
    sortFarToNear(n)
    var j = 0
    while (j < n) {
      val i2 = _ord(j)
      val y = _ordY(i2)
      if (mine(y)) {
        val th = _ux(i2)
        val start = t0 + spread * h01(s0, 40 + i2) + 0.04f * _us(i2)
        val up = Toon.popBack(seg(T, start, start + 0.07f))
        val e0 = end + 0.06f * h01(s0, 50 + i2)
        val down = if (shatter) (if (T >= e0) 1f else 0f) else smooth(seg(T, e0, Math.min(1f, e0 + 0.25f)))
        if (up > 0.01f && down < 1f) {
          val hh = h0 * k * (0.7f + 0.5f * h01(s0, 60 + i2)) * up * (1f - down)
          val w = h0 * k * wK * (0.8f + 0.35f * h01(s0, 70 + i2)) * (0.7f + 0.3f * Math.min(1f, up))
          val lean = (cosf(th) * tilt + 0.12f * hash(s0, 80 + i2)) * hh
          crystal(gx(cosf(th), _us(i2)), y, w, hh, lean, p, 1f)
        }
      }
      j += 1
    }
  }

  // ── A crater's bowl ────────────────────────────────────────────────
  /** A bowl sunk in the ground where something came down, `size` of the footprint across: lobed as a splat is, inked,
    * its floor `p`'s BODY toward the near side going to SHADE at its far wall (the wall that faces away from the
    * light). In the ground layer. */
  def bowl(size: Float, grow: Float, sd: Int, p: Array[Float], a: Float): Unit = {
    if (layer != GROUND || a <= 0.01f || grow <= 0.01f) return
    val rx = W * size * grow; val ry = H * size * grow
    val n = ptsFor(rx * sb.pixelsPerUnit)
    val c0 = UC(n); val s0 = US(n)
    val s1 = seed * 7 + sd * 211
    val p3 = hash(s1, 1) * PI; val p5 = hash(s1, 2) * PI
    var pass = 0
    while (pass < 2) {
      val e = if (pass == 0) 1.8f * k else 0f
      var i = 0
      while (i < n) {
        val th = i * TWO_PI / n
        val r = 0.94f + 0.08f * sinf(3f * th + p3) + 0.05f * sinf(5f * th + p5)
        _mx(i) = cx + c0(i) * (rx * r + e); _my(i) = cy + s0(i) * (ry * r + e * 0.7f)
        i += 1
      }
      if (pass == 0) sb.fillFan(cx, cy, _mx, _my, n, p(INK), p(INK + 1), p(INK + 2), 0.92f * a)
      else sb.fillFanGradient(cx + rx * 0.2f, cy + ry * 0.32f, _mx, _my, n, p(BODY), p(BODY + 1), p(BODY + 2), a,
        p(SHADE), p(SHADE + 1), p(SHADE + 2), a)
      pass += 1
    }
  }

  // ── A swoosh ───────────────────────────────────────────────────────
  /**
   * A cut swept round over the ground: a crescent `q` of the footprint out from screen angle `a0` through `sweep`,
   * `w` units across at its middle and drawn to a point at both ends, fuller on its outside; inked, white-hot (HOT)
   * along its outer edge going to BODY inside. An axe's cut. In the ground layer.
   */
  def swoosh(q: Float, w: Float, a0: Float, sweep: Float, segs: Int, p: Array[Float], a: Float): Unit = {
    if (layer != GROUND || a <= 0.01f || q <= 0.01f) return
    val rx = W * q; val f = H / W
    val m = Math.max(4, Math.min(18, segs))
    val n = 2 * (m + 1)
    var pass = 0
    while (pass < 2) {
      val e = if (pass == 0) 1.6f * k else 0f
      val ext = if (pass == 0) e * 1.5f / Math.max(4f, rx) else 0f
      var i = 0
      while (i <= m) {
        val u = i.toFloat / m
        val th = a0 - ext + (sweep + 2f * ext) * u
        val c = cosf(th); val s = sinf(th)
        val hw = w * 0.5f * Math.pow(sinf(PI * u).toDouble, 0.7).toFloat
        val ro = rx + hw + e; val ri = Math.max(0.5f, rx - hw * 0.55f - e)
        _mx(i) = cx + c * ro; _my(i) = cy + s * ro * f
        _mx(n - 1 - i) = cx + c * ri; _my(n - 1 - i) = cy + s * ri * f
        i += 1
      }
      if (pass == 0) sb.fillRibbon(_mx, _my, n, p(INK), p(INK + 1), p(INK + 2), 0.92f * a)
      else sb.fillRibbonGradient(_mx, _my, n, p(HOT), p(HOT + 1), p(HOT + 2), a, p(BODY), p(BODY + 1), p(BODY + 2), a)
      pass += 1
    }
  }

  // ── Shards from a ring ─────────────────────────────────────────────
  /**
   * `n` shards (`Toon.chunk`s of `kind`) burst off a ring `from` of the footprint out over [t0, t1], each on an arc
   * that falls out to `reach`, up to `lift` units, spinning, landing, and fading: what a ring of crystals or spikes
   * shatters into. In the air.
   */
  def shatter(kind: Int, n0: Int, t0: Float, t1: Float, from: Float, reach: Float, lift: Float, size: Float,
              p: Array[Float], sd: Int): Unit = {
    if (layer != AIR) return
    val u = seg(T, t0, t1)
    if (u <= 0f || u >= 1f) return
    val n = Math.max(1, (n0 * det + 0.5f).toInt)
    val s0 = seed * 19 + sd * 661
    var i = 0
    while (i < n) {
      val hA = hash(s0, i * 3); val hB = h01(s0, i * 3 + 1); val hC = h01(s0, i * 3 + 2)
      val th = (i + 0.5f * hA) * TWO_PI / n
      val c = cosf(th); val s = sinf(th)
      val land = 0.55f + 0.2f * hC
      val v = Math.min(1f, u / land)
      val r0 = from * (0.9f + 0.2f * hB)
      val rho = r0 + (reach - r0) * (0.4f + 0.6f * hB) * easeOut(v)
      val z = lift * k * (0.5f + 0.5f * hB) * 4f * v * (1f - v) + 8f * k * (1f - v) * (1f - v)
      val a = 1f - smooth(seg(u, 0.75f, 1f))
      val sz = size * k * (0.7f + 0.6f * hC)
      Toon.chunk(kind, gx(c, rho), gy(s, rho) - z - sz * 0.4f, sz, hA * 3f + v * (5f + 6f * hB) * (if ((i & 1) == 0) 1f else -1f), p, a)
      i += 1
    }
  }

  // ── Leaves and petals ──────────────────────────────────────────────
  /** A leaf (or a petal, `petal`) at (x, y), `s` long, turned `ang`, `flip` its width as it tumbles (1 flat, 0 edge
    * on): inked, its body, a vein down it (a lighter heart on a petal). */
  def leaf(x: Float, y: Float, s: Float, ang: Float, flip: Float, p: Array[Float], a: Float, petal: Boolean = false): Unit = {
    if (a <= 0.02f || s < 0.6f) return
    val c = cosf(ang); val sn = sinf(ang)
    val wd = (if (petal) 0.62f else 0.46f) * (0.25f + 0.75f * flip)
    var pass = 0
    while (pass < 2) {
      val e = if (pass == 0) 1.3f else 0f
      // a lens, pointed at its tip; a petal rounder at its outer end
      val l0 = s + e; val w0 = wd * s + e
      _mx(0) = l0; _my(0) = 0f
      _mx(1) = l0 * (if (petal) 0.62f else 0.35f); _my(1) = w0
      _mx(2) = -l0 * 0.45f; _my(2) = w0 * (if (petal) 0.62f else 0.8f)
      _mx(3) = -l0; _my(3) = 0f
      _mx(4) = -l0 * 0.45f; _my(4) = -w0 * (if (petal) 0.62f else 0.8f)
      _mx(5) = l0 * (if (petal) 0.62f else 0.35f); _my(5) = -w0
      var i = 0
      while (i < 6) {
        val lx = _mx(i); val ly = _my(i)
        _mx(i) = x + lx * c - ly * sn; _my(i) = y + lx * sn + ly * c
        i += 1
      }
      if (pass == 0) sb.fillPolygon(_mx, _my, 6, p(INK), p(INK + 1), p(INK + 2), 0.92f * a)
      else sb.fillPolygon(_mx, _my, 6, p(BODY), p(BODY + 1), p(BODY + 2), a)
      pass += 1
    }
    if (petal) sb.fillOval(x - c * s * 0.2f, y - sn * s * 0.2f, s * 0.42f, s * 0.42f * wd * 1.4f + 0.3f,
      p(LIGHT), p(LIGHT + 1), p(LIGHT + 2), a, 6)
    else sb.strokeLine(x - c * s * 0.95f, y - sn * s * 0.95f, x + c * s * 0.75f, y + sn * s * 0.75f, Math.max(0.8f, s * 0.16f),
      p(LIGHT), p(LIGHT + 1), p(LIGHT + 2), 0.9f * a)
  }

  /**
   * Leaves (or petals) burst out over [t0, t1]: thrown out to `reach` of the footprint and up to `lift` units fast,
   * then drifting down slowly, swaying side to side and tumbling as a leaf does, landing and lying there as they
   * fade. In the air layer while they fly, and the ground's once they lie.
   */
  def leaves(n0: Int, t0: Float, t1: Float, reach: Float, lift: Float, size: Float, p: Array[Float], sd: Int,
             petal: Boolean = false, from: Float = 0.08f): Unit = {
    val u = seg(T, t0, t1)
    if (u <= 0f || u >= 1f) return
    val n = Math.max(1, (n0 * det + 0.5f).toInt)
    val s0 = seed * 29 + sd * 419
    var i = 0
    while (i < n) {
      val hA = hash(s0, i * 4); val hB = h01(s0, i * 4 + 1); val hC = h01(s0, i * 4 + 2)
      val th = (i + 0.5f * hA) * TWO_PI / n
      val c = cosf(th); val s = sinf(th)
      val d = reach * (0.45f + 0.55f * hB)
      // up fast over its first fifth, then down slowly, landing at 0.7-0.9 of the span
      val landAt = 0.7f + 0.2f * hC
      val v = Math.min(1f, u / landAt)
      val zMax = lift * k * (0.6f + 0.4f * hB)
      val z = if (v < 0.2f) zMax * easeOut(v / 0.2f) else zMax * (1f - smooth((v - 0.2f) / 0.8f))
      val rho = from + (d - from) * (if (v < 0.2f) easeOut(v / 0.2f) * 0.75f else 0.75f + 0.25f * (v - 0.2f) / 0.8f)
      val inAir = v < 1f
      if ((layer == AIR) == inAir) {
        val sway = if (inAir) sinf(v * 9f + hA * 5f) * 5f * k * Math.min(1f, v * 3f) else 0f
        val x = gx(c, rho) + sway
        val y = gy(s, rho) - z
        val ang = th + hA * 2f + (if (inAir) sinf(v * 7f + hB * 4f) * 0.9f else 0f)
        val flip = if (inAir) Math.abs(cosf(v * 6f + hC * 3f)) else 1f
        val a = 1f - smooth(seg(u, 0.82f, 1f))
        leaf(x, y, size * k * (0.75f + 0.5f * hC), ang, flip, p, a, petal)
      }
      i += 1
    }
  }

  // ── Bubbles ────────────────────────────────────────────────────────
  /**
   * Bubbles over [t0, t1]: `n` rising from somewhere `spread` of the footprint out, up to `rise` units, swelling to
   * `size` units, wobbling as they go, and popping at their end into a little ring. An inked circle, a pale body you
   * see through, a glint. In the air layer.
   */
  def bubbles(n0: Int, t0: Float, t1: Float, spread: Float, rise: Float, size: Float, p: Array[Float], sd: Int,
              a0: Float = 1f): Unit = {
    if (layer != AIR || T <= t0 || T >= t1) return
    val n = Math.max(1, (n0 * det + 0.5f).toInt)
    val s0 = seed * 31 + sd * 97
    var i = 0
    while (i < n) {
      val start = t0 + (t1 - t0) * 0.5f * h01(s0, i * 3)
      val tau = seg(T, start, Math.min(t1, start + (t1 - t0) * 0.55f))
      if (tau > 0f && tau < 1f) {
        val th = h01(s0, i * 3 + 1) * TWO_PI
        val rho = spread * Math.sqrt(h01(s0, i * 3 + 2)).toFloat
        val x = gx(cosf(th), rho) + sinf(tau * 8f + i) * 2.2f * k
        val y = gy(sinf(th), rho) - rise * k * easeOut(tau)
        val bs = size * k * (0.65f + 0.5f * h01(s0, i * 3 + 4)) * (0.5f + 0.5f * easeOut(Math.min(1f, tau * 3f)))
        if (tau < 0.86f) {
          val a = a0 * Math.min(1f, tau * 8f)
          sb.fillOval(x, y, bs + 1.3f, bs + 1.3f, p(INK), p(INK + 1), p(INK + 2), 0.85f * a, 10)
          sb.fillOval(x, y, bs, bs, p(LIGHT), p(LIGHT + 1), p(LIGHT + 2), 0.72f * a, 10)
          sb.fillOval(x - bs * 0.34f, y - bs * 0.36f, bs * 0.3f, bs * 0.24f, p(HOT), p(HOT + 1), p(HOT + 2), a, 6)
        } else {
          // pop: a ring flung wide and gone
          val q = (tau - 0.86f) / 0.14f
          sb.strokeOval(x, y, bs * (1f + q * 0.9f), bs * (1f + q * 0.9f), 1.4f * (1f - q) + 0.4f,
            p(LIGHT), p(LIGHT + 1), p(LIGHT + 2), a0 * (1f - q), 10)
        }
      }
      i += 1
    }
  }

  // ── A star ─────────────────────────────────────────────────────────
  /** A five-pointed star at (x, y), `r` out at its points, turned `rot`: inked, HOT at its heart going to BODY at its
    * points. */
  def star(x: Float, y: Float, r: Float, rot: Float, p: Array[Float], a: Float, inner: Float = 0.45f): Unit = {
    if (a <= 0.02f || r < 1f) return
    val c0 = UC(10); val s0 = US(10)
    val cr = cosf(rot); val sr = sinf(rot)
    var pass = 0
    while (pass < 2) {
      val push = if (pass == 0) 1.5f else 0f
      var i = 0
      while (i < 10) {
        val c = c0(i) * cr - s0(i) * sr; val s = s0(i) * cr + c0(i) * sr
        val rr = (if ((i & 1) == 0) r else r * inner) + push
        _mx(i) = x + c * rr; _my(i) = y + s * rr
        i += 1
      }
      if (pass == 0) sb.fillFan(x, y, _mx, _my, 10, p(INK), p(INK + 1), p(INK + 2), 0.95f * a)
      else sb.fillFanGradient(x, y, _mx, _my, 10, p(HOT), p(HOT + 1), p(HOT + 2), a, p(BODY), p(BODY + 1), p(BODY + 2), a)
      pass += 1
    }
  }

  // ── A burst in two tones ───────────────────────────────────────────
  /** A comic burst as `Toon.burst` draws one, `spikes` points (up to 16) round (x, y), `r` out at the longest and
    * `inner` of that between them, squashed `sq`, turned `rot`, inked `inkW`; but shaded in one gradient from `p`'s HOT
    * at its heart to BODY at its points (a third of the indices of Toon's three-tone fan): a flare of light behind
    * something, where a KA-BOOM's yellow middle isn't wanted. */
  def burstG(x: Float, y: Float, r: Float, sq: Float, spikes: Int, inner: Float, rot: Float, sd: Int, inkW: Float,
             p: Array[Float], a: Float): Unit = {
    if (r < 1.5f || a <= 0.02f) return
    val n = Math.min(32, spikes * 2)
    val c0 = UC(n); val s0 = US(n)
    val cr = cosf(rot); val sr = sinf(rot)
    var pass = 0
    while (pass < 2) {
      val push = if (pass == 0) inkW else 0f
      var i = 0
      while (i < n) {
        val c = c0(i) * cr - s0(i) * sr; val s = s0(i) * cr + c0(i) * sr
        val rr = (if ((i & 1) == 0) r * (0.8f + 0.2f * h01(sd, i)) else r * inner) + push
        _mx(i) = x + c * rr; _my(i) = y + s * rr * sq
        i += 1
      }
      if (pass == 0) sb.fillFan(x, y, _mx, _my, n, p(INK), p(INK + 1), p(INK + 2), 0.95f * a)
      else sb.fillFanGradient(x, y, _mx, _my, n, p(HOT), p(HOT + 1), p(HOT + 2), a, p(BODY), p(BODY + 1), p(BODY + 2), a)
      pass += 1
    }
  }

  // ── A frost star on the ground ─────────────────────────────────────
  private val BC = Math.cos(2.3).toFloat
  private val BS = Math.sin(2.3).toFloat

  /**
   * A star of frost lying on the ground, `size` of the footprint out to its six points when `grow` is 1: six long
   * points and six short between, inked, HOT at its heart going to BODY at its points, and a chevron of frost across
   * each arm two thirds out. In the ground layer.
   */
  def frostStar(size: Float, grow: Float, rot: Float, p: Array[Float], a: Float): Unit = {
    if (layer != GROUND || a <= 0.01f || grow <= 0.01f) return
    val c0 = UC(12); val s0 = US(12)
    val cr = cosf(rot); val sr = sinf(rot)
    var pass = 0
    while (pass < 2) {
      val e = if (pass == 0) 2f * k else 0f
      var i = 0
      while (i < 12) {
        val c = c0(i) * cr - s0(i) * sr; val s = s0(i) * cr + c0(i) * sr
        val rr = size * grow * (if ((i & 1) == 0) 1f else 0.2f)
        _mx(i) = cx + c * (rr * W + e); _my(i) = cy + s * (rr * H + e * 0.6f)
        i += 1
      }
      if (pass == 0) sb.fillFan(cx, cy, _mx, _my, 12, p(INK), p(INK + 1), p(INK + 2), 0.85f * a)
      else sb.fillFanGradient(cx, cy, _mx, _my, 12, p(HOT), p(HOT + 1), p(HOT + 2), a, p(BODY), p(BODY + 1), p(BODY + 2), 0.85f * a)
      pass += 1
    }
    // a chevron across each arm, pointing out
    val bw = Math.max(1.2f, 2.2f * k * grow)
    var arm = 0
    while (arm < 6) {
      val c = c0(arm * 2) * cr - s0(arm * 2) * sr; val s = s0(arm * 2) * cr + c0(arm * 2) * sr
      val at = size * grow * 0.62f; val bl = size * grow * 0.24f
      val tx = cx + c * at * W; val ty = cy + s * at * H
      // two barbs back toward the middle either side: the arm turned by ±2.3 radians
      _mx(0) = tx + (c * BC - s * BS) * bl * W; _my(0) = ty + (s * BC + c * BS) * bl * H
      _mx(1) = tx; _my(1) = ty
      _mx(2) = tx + (c * BC + s * BS) * bl * W; _my(2) = ty + (s * BC - c * BS) * bl * H
      sb.strokePolyline(_mx, _my, 3, bw + 2.2f, p(INK), p(INK + 1), p(INK + 2), 0.8f * a)
      sb.strokePolyline(_mx, _my, 3, bw, p(LIGHT), p(LIGHT + 1), p(LIGHT + 2), a)
      arm += 1
    }
  }
}
