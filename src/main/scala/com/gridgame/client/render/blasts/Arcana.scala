package com.gridgame.client.render.blasts

import GLBlastRenderers._
import BlastKit._
import Pieces.{gx, gy}
import Toon.{INK, SHADE, BODY, LIGHT, HOT}

/**
 * The cartoon kit's arcana (the sprite quality pass, 2026-12-10): what holy light, the dark, the pull inward and luck
 * are drawn with, in `Toon`'s and `Matter`'s way (tables made once, ink pushed out and filled behind, one gradient fan
 * or ribbon lit from the upper left, nothing soft): a beam of light driven down from the sky; a sigil lying on the
 * ground (a band, a hairline ring inside it, runes cut into it); a ghost (a little inked sheet ghost with eyes); an eye that
 * opens and blinks; an arm of a whirlpool turning in over the ground, built in the ground's own polar frame so it
 * never folds however tight it winds; a burst lying flat on the ground (a pop that hides nobody); a twinkle; a bone.
 *
 * Its own scratch arrays (`_qx`, `_qy`), so a shape here never clobbers `BlastKit`'s, `Toon`'s or `Matter`'s.
 */
private[blasts] object Arcana {
  /** The unit circle in n points, n up to 32. */
  private val UC = new Array[Array[Float]](33)
  private val US = new Array[Array[Float]](33)
  // An eye's outline: an almond, pointed at both ends, round above and below
  private final val EN = 12
  private val EX = new Array[Float](EN)
  private val EY = new Array[Float](EN)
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
    var i = 0
    while (i < EN) {
      val a = i * 2 * Math.PI / EN
      EX(i) = Math.cos(a).toFloat
      EY(i) = (Math.sin(a) * Math.sqrt(Math.abs(Math.sin(a)))).toFloat
      i += 1
    }
  }

  private val _qx = new Array[Float](64)
  private val _qy = new Array[Float](64)

  // A whirlpool arm's half-width along it, drawn to a point at both ends: sin(πu)^0.6 at u = i/m, for m from 4 to 30
  private val ARM_W = new Array[Array[Float]](31)
  locally {
    var m = 4
    while (m <= 30) {
      val t = new Array[Float](m + 1)
      var i = 0
      while (i <= m) { t(i) = Math.pow(Math.sin(Math.PI * i / m), 0.6).toFloat; i += 1 }
      ARM_W(m) = t
      m += 1
    }
  }
  // An arm's stations, worked out once for both its passes
  private val _ac = new Array[Float](31)
  private val _as = new Array[Float](31)
  private val _ar = new Array[Float](31)
  private val _ah = new Array[Float](31)

  // ── Light from the sky ─────────────────────────────────────────────
  /**
   * A beam of light driven down onto (x, y): `bw` half-wide, `h` tall, solid over its lower three fifths and fading out
   * above them; inked down both sides, `p`'s LIGHT at its edges going to HOT down its middle. Eight quads.
   */
  def beam(x: Float, y: Float, bw: Float, h: Float, p: Array[Float], a: Float, inkW: Float): Unit = {
    if (a <= 0.02f || bw < 0.6f || h < 2f) return
    val top = y - h; val mid = y - h * 0.6f
    val ia = 0.92f * a
    val ir = p(INK); val ig = p(INK + 1); val ib = p(INK + 2)
    val lr = p(LIGHT); val lg = p(LIGHT + 1); val lb = p(LIGHT + 2)
    val hr = p(HOT); val hg = p(HOT + 1); val hb = p(HOT + 2)
    // its ink down both sides
    sb.fillRectGradient(x - bw - inkW, top, inkW, mid - top, ir, ig, ib, 0f, ir, ig, ib, 0f, ir, ig, ib, ia, ir, ig, ib, ia)
    sb.fillRect(x - bw - inkW, mid, inkW, y - mid, ir, ig, ib, ia)
    sb.fillRectGradient(x + bw, top, inkW, mid - top, ir, ig, ib, 0f, ir, ig, ib, 0f, ir, ig, ib, ia, ir, ig, ib, ia)
    sb.fillRect(x + bw, mid, inkW, y - mid, ir, ig, ib, ia)
    // the light, its two halves each edge to middle, faded out toward the sky
    sb.fillRectGradient(x - bw, top, bw, mid - top, lr, lg, lb, 0f, hr, hg, hb, 0f, hr, hg, hb, a, lr, lg, lb, a)
    sb.fillRectGradient(x - bw, mid, bw, y - mid, lr, lg, lb, a, hr, hg, hb, a, hr, hg, hb, a, lr, lg, lb, a)
    sb.fillRectGradient(x, top, bw, mid - top, hr, hg, hb, 0f, lr, lg, lb, 0f, lr, lg, lb, a, hr, hg, hb, a)
    sb.fillRectGradient(x, mid, bw, y - mid, hr, hg, hb, a, lr, lg, lb, a, lr, lg, lb, a, hr, hg, hb, a)
  }

  // ── On the ground ──────────────────────────────────────────────────
  /**
   * A burst lying flat on the ground, the pop where something struck that hides nobody: `spikes` points (up to 16)
   * `size` of the footprint out, bursting out past its size over the first third of `len` and gone by `len`; inked, `p`'s
   * HOT at its heart going to BODY at its points. In the ground layer.
   */
  def popFlat(t0: Float, len: Float, size: Float, spikes: Int, p: Array[Float], sd: Int, inner: Float = 0.46f): Unit = {
    if (layer != GROUND || T < t0 || T >= t0 + len) return
    val u = (T - t0) / len
    val r = W * size * Toon.popBack(Math.min(1f, u * 3f))
    val a = 1f - smooth(seg(u, 0.45f, 1f))
    Matter.burstG(cx, cy, r, H / W, spikes, inner, hash(seed, sd) * 0.5f, seed + sd, 2.2f * k, p, a)
  }

  /**
   * A sigil lying on the ground, `rho` of the footprint out: a band `w` units across inked as `Toon.ring` draws one, a
   * hairline ring inside it, and `marks` runes cut into the band (small inked wedges, long and short by turns), the
   * whole turned `rot`. In the ground layer.
   */
  def sigil(rho: Float, rot: Float, w: Float, marks: Int, p: Array[Float], a: Float): Unit = {
    if (layer != GROUND || a <= 0.01f) return
    Toon.ring(rho, w, 1.6f * k, p, a)
    Toon.ring(rho * 0.8f, Math.max(1.2f, w * 0.28f), 1.2f * k, p, 0.8f * a, front = BODY, back = BODY)
    val f = H / W
    val rx = W * rho
    val cr = cosf(rot); val sr = sinf(rot)
    val mc = UC(Math.max(3, Math.min(32, marks))); val ms = US(Math.max(3, Math.min(32, marks)))
    var i = 0
    while (i < marks) {
      val c = mc(i) * cr - ms(i) * sr; val s = ms(i) * cr + mc(i) * sr
      val long = (i & 1) == 0
      val r0 = rx - w * 0.38f; val r1 = rx + w * (if (long) 0.38f else 0.05f)
      val hw = (if (long) 0.7f else 1.1f) * k
      // a wedge across the band, its foot on the inside: a rune's stroke
      _qx(0) = cx + c * r0 - s * hw; _qy(0) = cy + (s * r0 + c * hw) * f
      _qx(1) = cx + c * r0 + s * hw; _qy(1) = cy + (s * r0 - c * hw) * f
      _qx(2) = cx + c * r1; _qy(2) = cy + s * r1 * f
      sb.fillPolygon(_qx, _qy, 3, p(INK), p(INK + 1), p(INK + 2), 0.85f * a)
      i += 1
    }
  }

  /**
   * An arm of a whirlpool lying on the ground, from `rho0` of the footprint out at screen angle `th0` round through
   * `twist` radians to `rho1`: a crescent drawn to a point at both ends, `w` units across at its widest, inked, its
   * outer edge `p`'s `front` going to `back` along its inside. Built in the ground's own polar frame (each station's two
   * edges on one ray from the middle), so it never folds however tight it winds, and never wider than its radius.
   */
  def spiralArm(rho0: Float, rho1: Float, th0: Float, twist: Float, w: Float, m0: Int, p: Array[Float], a: Float,
                front: Int = LIGHT, back: Int = BODY, inkA: Float = 0.92f): Unit = {
    if (layer != GROUND || a <= 0.01f) return
    val m = Math.max(4, Math.min(30, m0))
    val n = 2 * (m + 1)
    val f = H / W
    // its stations: one sine and cosine where it starts and one for its step, turned on from there
    val prof = ARM_W(m)
    val cst = cosf(twist / m); val sst = sinf(twist / m)
    var c = cosf(th0); var s = sinf(th0)
    var i = 0
    while (i <= m) {
      val r = W * mix(rho0, rho1, i.toFloat / m)
      _ac(i) = c; _as(i) = s; _ar(i) = r; _ah(i) = Math.min(r * 0.7f, w * 0.5f * prof(i))
      val cn = c * cst - s * sst; s = s * cst + c * sst; c = cn
      i += 1
    }
    var pass = 0
    while (pass < 2) {
      val e = if (pass == 0) 1.5f * k else 0f
      i = 0
      while (i <= m) {
        val hw = _ah(i) + e
        val ro = _ar(i) + hw; val ri = Math.max(0.3f, _ar(i) - hw)
        _qx(i) = cx + _ac(i) * ro; _qy(i) = cy + _as(i) * ro * f
        _qx(n - 1 - i) = cx + _ac(i) * ri; _qy(n - 1 - i) = cy + _as(i) * ri * f
        i += 1
      }
      if (pass == 0) sb.fillRibbon(_qx, _qy, n, p(INK), p(INK + 1), p(INK + 2), inkA * a)
      else sb.fillRibbonGradient(_qx, _qy, n, p(front), p(front + 1), p(front + 2), a, p(back), p(back + 1), p(back + 2), a)
      pass += 1
    }
  }

  /**
   * A disc lying on the ground, `size` of the footprint across: its rim `p`'s `rim`, its heart `heart`, inked (a hole, a
   * whirlpool's floor, a pool of light). One gradient fan and its ink, `pts` points round.
   */
  def disc(size: Float, p: Array[Float], a: Float, heart: Int, rim: Int, ox: Float = 0f, oy: Float = 0f,
           inkA: Float = 0.92f, maxPts: Int = 24): Unit = {
    if (layer != GROUND || a <= 0.01f || size <= 0.005f) return
    val rx = W * size; val ry = H * size
    val px = rx * sb.pixelsPerUnit
    val n = Math.min(maxPts, if (px >= 60f) 24 else if (px >= 24f) 16 else 12)
    val c0 = UC(n); val s0 = US(n)
    var pass = 0
    while (pass < 2) {
      val e = if (pass == 0) 1.6f * k else 0f
      var i = 0
      while (i < n) {
        _qx(i) = cx + c0(i) * (rx + e); _qy(i) = cy + s0(i) * (ry + e * 0.7f)
        i += 1
      }
      if (pass == 0) sb.fillFan(cx, cy, _qx, _qy, n, p(INK), p(INK + 1), p(INK + 2), inkA * a)
      else sb.fillFanGradient(cx + ox * rx, cy + oy * ry, _qx, _qy, n, p(heart), p(heart + 1), p(heart + 2), a,
        p(rim), p(rim + 1), p(rim + 2), a)
      pass += 1
    }
  }

  // ── In the air ─────────────────────────────────────────────────────
  /** A twinkle at (x, y): a four-pointed star `r` out at its points, turned `rot`, inked, `p`'s HOT going to LIGHT. */
  def twinkle(x: Float, y: Float, r: Float, rot: Float, p: Array[Float], a: Float): Unit = {
    if (a <= 0.02f || r < 1.2f) return
    val c0 = UC(8); val s0 = US(8)
    val cr = cosf(rot); val sr = sinf(rot)
    var pass = 0
    while (pass < 2) {
      val push = if (pass == 0) 1.3f else 0f
      var i = 0
      while (i < 8) {
        val c = c0(i) * cr - s0(i) * sr; val s = s0(i) * cr + c0(i) * sr
        val rr = (if ((i & 1) == 0) r else r * 0.28f) + push
        _qx(i) = x + c * rr; _qy(i) = y + s * rr
        i += 1
      }
      if (pass == 0) sb.fillFan(x, y, _qx, _qy, 8, p(INK), p(INK + 1), p(INK + 2), 0.9f * a)
      else sb.fillFanGradient(x, y, _qx, _qy, 8, p(HOT), p(HOT + 1), p(HOT + 2), a, p(LIGHT), p(LIGHT + 1), p(LIGHT + 2), a)
      pass += 1
    }
  }

  /** Twinkles: `n` coming and going over [t0, t1] somewhere `spread` of the footprint out, up to `lift` units up, each
    * popping out and shrinking away while it turns. */
  def twinkles(n: Int, t0: Float, t1: Float, spread: Float, lift: Float, size: Float, p: Array[Float], sd: Int): Unit = {
    if (layer != AIR || T <= t0 || T >= t1) return
    var i = 0
    while (i < n) {
      val s0 = seed * 17 + sd * 59 + i * 29
      val start = t0 + (t1 - t0) * 0.7f * h01(s0, 1)
      val u = seg(T, start, start + (t1 - t0) * 0.3f)
      if (u > 0f && u < 1f) {
        val th = h01(s0, 2) * TWO_PI
        val rho = spread * (0.2f + 0.8f * h01(s0, 3))
        val r = size * k * (if (u < 0.3f) Toon.popBack(u / 0.3f) else 1f - smooth((u - 0.3f) / 0.7f))
        twinkle(gx(cosf(th), rho), gy(sinf(th), rho) - lift * k * h01(s0, 4), r, u * 1.6f, p, 1f)
      }
      i += 1
    }
  }

  // A sheet ghost, its head's middle at (0, 0) and its head a unit out: round over its top, its sides falling, its hem in
  // scallops. (A teardrop with its point down was a map pin.)
  private val GX = Array(-1f, -0.71f, 0f, 0.71f, 1f, 1f, 0.92f, 0.6f, 0.3f, 0f, -0.3f, -0.6f, -0.92f, -1f)
  private val GY = Array(0f, -0.71f, -1f, -0.71f, 0f, 0.62f, 1.3f, 1.02f, 1.32f, 1.06f, 1.32f, 1.02f, 1.3f, 0.62f)
  private final val GN = 14

  /**
   * A ghost at (x, y), its head `s` out: a sheet ghost, its hem trailing `sway` heads aside (the way it has come from), inked
   * as one, lit toward the upper left (`p`'s LIGHT to BODY), two eyes and, with `mouth` above nought, a mouth open that
   * much: a soul, a wail.
   */
  def ghost(x: Float, y: Float, s: Float, sway: Float, p: Array[Float], a: Float, mouth: Float = 0f,
            eyes: Boolean = true): Unit = {
    if (a <= 0.02f || s < 1f) return
    val fx = x; val fy = y + s * 0.3f
    var pass = 0
    while (pass < 2) {
      val e = if (pass == 0) 1.5f * k else 0f
      var i = 0
      while (i < GN) {
        val gyv = GY(i)
        val px = x + (GX(i) + (if (gyv > 0f) sway * gyv * 0.7f else 0f)) * s
        val py = y + gyv * s
        if (e > 0f) {
          val dx = px - fx; val dy = py - fy
          val d = Math.max(0.01f, Math.sqrt(dx * dx + dy * dy).toFloat)
          _qx(i) = px + dx / d * e; _qy(i) = py + dy / d * e
        } else { _qx(i) = px; _qy(i) = py }
        i += 1
      }
      if (pass == 0) sb.fillFan(fx, fy, _qx, _qy, GN, p(INK), p(INK + 1), p(INK + 2), 0.95f * a)
      else sb.fillFanGradient(fx, fy, _qx, _qy, GN, p(LIGHT), p(LIGHT + 1), p(LIGHT + 2), a, p(BODY), p(BODY + 1), p(BODY + 2), a)
      pass += 1
    }
    if (s < 2.2f || !eyes) return
    val ew = s * 0.17f; val eh = s * 0.27f
    sb.fillOval(x - s * 0.36f, y - s * 0.02f, ew, eh, p(INK), p(INK + 1), p(INK + 2), a, 6)
    sb.fillOval(x + s * 0.36f, y - s * 0.02f, ew, eh, p(INK), p(INK + 1), p(INK + 2), a, 6)
    if (mouth > 0.05f) sb.fillOval(x, y + s * (0.42f + 0.12f * mouth), s * (0.14f + 0.1f * mouth), s * (0.1f + 0.26f * mouth),
      p(INK), p(INK + 1), p(INK + 2), a, 8)
  }

  /**
   * An eye at (x, y), `r` across from corner to corner and open by `open` (0 shut, a lid's line; 1 wide), looking
   * `look` of the way to its corner: lids inked round an almond, its white `p`'s HOT, a ringed iris in LIGHT going to BODY,
   * a slit of a pupil, a glint. Upright on the screen.
   */
  def eye(x: Float, y: Float, r: Float, open: Float, look: Float, p: Array[Float], a: Float): Unit = {
    if (a <= 0.02f || r < 1f) return
    val ir = p(INK); val ig = p(INK + 1); val ib = p(INK + 2)
    if (open < 0.12f) {
      // shut: a lid's line, curved down at its ends
      _qx(0) = x - r; _qy(0) = y + r * 0.08f
      _qx(1) = x; _qy(1) = y - r * 0.1f
      _qx(2) = x + r; _qy(2) = y + r * 0.08f
      sb.strokePolylineTapered(_qx, _qy, 3, 2.2f * k, 2.2f * k, ir, ig, ib, a, a)
      return
    }
    val h = r * 0.62f * open
    var pass = 0
    while (pass < 2) {
      val e = if (pass == 0) 1.6f * k else 0f
      var i = 0
      while (i < EN) { _qx(i) = x + EX(i) * (r + e * 1.2f); _qy(i) = y + EY(i) * (h + e); i += 1 }
      if (pass == 0) sb.fillFan(x, y, _qx, _qy, EN, ir, ig, ib, 0.95f * a)
      else sb.fillFan(x, y, _qx, _qy, EN, p(HOT), p(HOT + 1), p(HOT + 2), a)
      pass += 1
    }
    // the iris, no taller than the eye is open
    val irx = r * 0.42f; val iry = Math.min(r * 0.42f, h * 0.92f)
    val lx = x + look * r * 0.32f
    sb.fillOval(lx, y, irx + 0.8f, iry + 0.8f, ir, ig, ib, a, 12)
    sb.fillOval(lx, y, irx, iry, p(BODY), p(BODY + 1), p(BODY + 2), a, 12)
    sb.fillOval(lx, y - iry * 0.2f, irx * 0.62f, iry * 0.55f, p(LIGHT), p(LIGHT + 1), p(LIGHT + 2), a, 10)
    sb.fillOval(lx, y, irx * 0.2f, iry * 0.8f, ir, ig, ib, a, 8)
    sb.fillOval(lx - irx * 0.4f, y - iry * 0.42f, irx * 0.2f, irx * 0.2f, 1f, 1f, 1f, a, 6)
  }

  /**
   * A bone at (x, y): `len` units long and `w` thick, turned `ang`, a pair of knobs at each end: inked as one (its ink
   * all drawn before its body), `p`'s BODY, a lit line along its upper side.
   */
  def bone(x: Float, y: Float, len: Float, w: Float, ang: Float, p: Array[Float], a: Float): Unit = {
    if (a <= 0.02f || len < 1.5f) return
    val c = cosf(ang); val s = sinf(ang)
    val hx = c * len * 0.5f; val hy = s * len * 0.5f
    val nx = -s * w * 0.42f; val ny = c * w * 0.42f
    val kr = w * 0.62f
    // a knob under a few pixels across is as round in five segments as in seven
    val ks = if (kr * sb.pixelsPerUnit < 2.5f) 5 else 7
    var pass = 0
    while (pass < 2) {
      val e = if (pass == 0) 1.3f else 0f
      val r = if (pass == 0) p(INK) else p(BODY); val g = if (pass == 0) p(INK + 1) else p(BODY + 1)
      val b = if (pass == 0) p(INK + 2) else p(BODY + 2)
      val al = if (pass == 0) 0.92f * a else a
      sb.strokeLine(x - hx, y - hy, x + hx, y + hy, w + 2f * e, r, g, b, al)
      sb.fillOval(x - hx + nx, y - hy + ny, kr + e, kr + e, r, g, b, al, ks)
      sb.fillOval(x - hx - nx, y - hy - ny, kr + e, kr + e, r, g, b, al, ks)
      sb.fillOval(x + hx + nx, y + hy + ny, kr + e, kr + e, r, g, b, al, ks)
      sb.fillOval(x + hx - nx, y + hy - ny, kr + e, kr + e, r, g, b, al, ks)
      pass += 1
    }
    // the side toward the light lit
    val up = if (ny < 0f) 1f else -1f
    sb.strokeLine(x - hx * 0.7f + nx * 0.45f * up, y - hy * 0.7f + ny * 0.45f * up, x + hx * 0.7f + nx * 0.45f * up,
      y + hy * 0.7f + ny * 0.45f * up, Math.max(0.8f, w * 0.28f), p(LIGHT), p(LIGHT + 1), p(LIGHT + 2), a)
  }
}
