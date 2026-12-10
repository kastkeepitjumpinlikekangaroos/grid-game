package com.gridgame.client.render.blasts

import GLBlastRenderers._
import BlastKit._
import Pieces.{gx, gy}

/**
 * The cartoon kit the explosions, fire, electricity, sound and nanites are drawn with (the sprite quality
 * pass, 2026-12-10): a blast's anatomy in bold inked shapes, as the projectiles are drawn. Every shape is
 * read from a table made once and turned by one sine and cosine a shape, inked by its own outline pushed
 * out and filled behind it, and shaded in one `fillFanShaded` where it was a stack of ovals: a cloud of
 * fire or smoke, a comic burst, a ring on the ground (two ribbons), a flame, a spark, a chunk of what blew
 * up, a scorch. Nothing here is soft but the scorch's edge: a soft fill shades its whole area for what
 * barely shows.
 *
 * Its own scratch arrays (`_ax`, `_ay`), so a shape here never clobbers `BlastKit`'s.
 */
private[blasts] object Toon {
  // ── Tables ─────────────────────────────────────────────────────────
  /** A ring's stations round the unit circle (the last is the first again, exactly): twenty-eight, or twenty for a
    * ring under `SMALL_RING` units across, where eight more stations add nothing that shows. */
  final val RN = 28
  private val RC = new Array[Float](RN + 1)
  private val RS = new Array[Float](RN + 1)
  final val RN2 = 20
  private val RC2 = new Array[Float](RN2 + 1)
  private val RS2 = new Array[Float](RN2 + 1)
  private final val SMALL_RING = 150f

  /** A cloud: six bumps of four points, each bump round and the cusps between them sharp; or of three points, for
    * one under `SMALL_CLOUD` pixels across on the screen, where the fourth shows nothing. */
  final val CB = 6
  final val CN = CB * 4
  private val CC = new Array[Float](CN)
  private val CS = new Array[Float](CN)
  private val CP = new Array[Float](CN)
  final val CN2 = CB * 3
  private val CC2 = new Array[Float](CN2)
  private val CS2 = new Array[Float](CN2)
  private val CP2 = new Array[Float](CN2)
  private final val SMALL_CLOUD = 34f
  /** And of two (a cusp and a top) for one under `TINY_CLOUD` pixels across: at Low, most of them. */
  final val CN3 = CB * 2
  private val CC3 = new Array[Float](CN3)
  private val CS3 = new Array[Float](CN3)
  private val CP3 = new Array[Float](CN3)
  private final val TINY_CLOUD = 20f

  /** The unit circle in n points, for n up to 32 (a star of up to 16 spikes). */
  private val UC = new Array[Array[Float]](33)
  private val US = new Array[Array[Float]](33)

  locally {
    var i = 0
    while (i <= RN) {
      val a = if (i == RN) 0.0 else i * 2 * Math.PI / RN
      RC(i) = Math.cos(a).toFloat; RS(i) = Math.sin(a).toFloat
      i += 1
    }
    i = 0
    while (i <= RN2) {
      val a = if (i == RN2) 0.0 else i * 2 * Math.PI / RN2
      RC2(i) = Math.cos(a).toFloat; RS2(i) = Math.sin(a).toFloat
      i += 1
    }
    i = 0
    while (i < CN) {
      val a = i * 2 * Math.PI / CN
      CC(i) = Math.cos(a).toFloat; CS(i) = Math.sin(a).toFloat
      // 0 at a cusp, 1 at the top of a bump: a scallop, round on top and pinched where two meet
      val u = (i % 4) / 4.0
      CP(i) = (1.0 - 0.2 * (1.0 - Math.pow(Math.sin(Math.PI * u), 0.6))).toFloat
      i += 1
    }
    i = 0
    while (i < CN2) {
      val a = i * 2 * Math.PI / CN2
      CC2(i) = Math.cos(a).toFloat; CS2(i) = Math.sin(a).toFloat
      val u = (i % 3) / 3.0
      CP2(i) = (1.0 - 0.2 * (1.0 - Math.pow(Math.sin(Math.PI * u), 0.6))).toFloat
      i += 1
    }
    i = 0
    while (i < CN3) {
      val a = (i + 0.0) * 2 * Math.PI / CN3
      CC3(i) = Math.cos(a).toFloat; CS3(i) = Math.sin(a).toFloat
      CP3(i) = if ((i & 1) == 0) 0.9f else 1f
      i += 1
    }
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

  private val _ax = new Array[Float](2 * (RN + 1) + 4)
  private val _ay = new Array[Float](2 * (RN + 1) + 4)
  private val _bump = new Array[Float](CB)

  // ── Palettes ───────────────────────────────────────────────────────
  /** A material's five tones, darkest first: ink, shade, body, light, hot (its glint or white heat). */
  final val INK = 0; final val SHADE = 3; final val BODY = 6; final val LIGHT = 9; final val HOT = 12

  def pal(ink: Int, shade: Int, body: Int, light: Int, hot: Int): Array[Float] = {
    val p = new Array[Float](15)
    var j = 0
    val cs = Array(ink, shade, body, light, hot)
    while (j < 5) {
      p(j * 3) = ((cs(j) >> 16) & 0xFF) / 255f; p(j * 3 + 1) = ((cs(j) >> 8) & 0xFF) / 255f; p(j * 3 + 2) = (cs(j) & 0xFF) / 255f
      j += 1
    }
    p
  }

  // ── Timing ─────────────────────────────────────────────────────────
  /** A pop: out to a tenth past its size and back, 0 to 1 over [0, 1] of `u`. */
  @inline def popBack(u: Float): Float = {
    if (u <= 0f) 0f else if (u >= 1f) 1f
    else { val v = u - 1f; 1f + v * v * (2.7f * v + 1.7f) }
  }

  // ── Rings on the ground ────────────────────────────────────────────
  /** A band round the blast in the ground's plane, `rOut` to `rIn` units across (x), as a ribbon in _ax/_ay; `m`
    * stations. */
  private def ribbon(rOut: Float, rIn: Float, m: Int): Int = {
    val n = 2 * (m + 1)
    val f = H / W
    val tc = if (m == RN) RC else RC2; val ts = if (m == RN) RS else RS2
    var i = 0
    while (i <= m) {
      val c = tc(i); val s = ts(i)
      _ax(i) = cx + c * rOut; _ay(i) = cy + s * rOut * f
      _ax(n - 1 - i) = cx + c * rIn; _ay(n - 1 - i) = cy + s * rIn * f
      i += 1
    }
    n
  }

  /**
   * A ring lying on the ground, its middle `q` of the footprint out and `w` units across (foreshortened as
   * the ground is), inked `inkW` either side, its outer edge `p` LIGHT going to BODY on its inside: two
   * ribbons. The cheapest bold ring there is.
   */
  def ring(q: Float, w: Float, inkW: Float, p: Array[Float], a: Float, inkA: Float = 0.92f,
           front: Int = LIGHT, back: Int = BODY): Unit = {
    if (layer != GROUND || a <= 0.01f || q <= 0.001f) return
    val rx = W * q
    // stations by its size on the screen, as an oval's segments are
    val m = if ((rx + w * 0.5f + inkW) * sb.pixelsPerUnit < SMALL_RING) RN2 else RN
    var n = ribbon(rx + w * 0.5f + inkW, Math.max(0.5f, rx - w * 0.5f - inkW), m)
    sb.fillRibbon(_ax, _ay, n, p(INK), p(INK + 1), p(INK + 2), inkA * a)
    n = ribbon(rx + w * 0.5f, Math.max(0.5f, rx - w * 0.5f), m)
    sb.fillRibbonGradient(_ax, _ay, n, p(front), p(front + 1), p(front + 2), a, p(back), p(back + 1), p(back + 2), a)
  }

  /**
   * The ring a blast sends out over the ground, over [t0, t1] of its life: racing out from the middle to the
   * edge of the footprint by `hit` of the way through (the ground it hit, exactly), white-hot along its
   * front, landing there and thinning as it goes out by t1.
   */
  def shock(t0: Float, t1: Float, w0: Float, p: Array[Float], a0: Float = 1f, hit: Float = 0.42f): Unit = {
    if (layer != GROUND) return
    val u = seg(T, t0, t1)
    if (u <= 0f || u >= 1f) return
    val out = easeOut3(Math.min(1f, u / hit))
    val q = 0.12f + 0.88f * out
    val w = w0 * k * (1f - 0.62f * smooth(u))
    val a = a0 * Math.min(1f, u * 14f) * (1f - smooth(seg(u, hit, 1f)))
    ring(q - w * 0.5f / W, w, 1.6f * k, p, a, front = HOT, back = BODY)
  }

  /** An arc of ring from screen angle `a0` through `sweep`, as `ring` draws a whole one: sound, a coil. */
  def ringArc(q: Float, w: Float, inkW: Float, a0: Float, sweep: Float, segs: Int, p: Array[Float], a: Float,
              front: Int = LIGHT, back: Int = BODY): Unit = {
    if (layer != GROUND || a <= 0.01f || q <= 0.001f) return
    val rx = W * q
    val f = H / W
    val m = Math.min(RN, Math.max(2, segs))
    val n = 2 * (m + 1)
    val step = sweep / m
    val cs = cosf(step); val ss = sinf(step)
    var pass = 0
    while (pass < 2) {
      val rOut = if (pass == 0) rx + w * 0.5f + inkW else rx + w * 0.5f
      val rIn = Math.max(0.5f, if (pass == 0) rx - w * 0.5f - inkW else rx - w * 0.5f)
      // a sliver longer for the ink, so it caps the ends too
      val ext = if (pass == 0) inkW / Math.max(1f, rx) else 0f
      var c = cosf(a0 - ext); var s = sinf(a0 - ext)
      val st = if (pass == 0) (sweep + 2f * ext) / m else step
      val c1 = if (pass == 0) cosf(st) else cs; val s1 = if (pass == 0) sinf(st) else ss
      var i = 0
      while (i <= m) {
        _ax(i) = cx + c * rOut; _ay(i) = cy + s * rOut * f
        _ax(n - 1 - i) = cx + c * rIn; _ay(n - 1 - i) = cy + s * rIn * f
        val cn = c * c1 - s * s1; s = s * c1 + c * s1; c = cn
        i += 1
      }
      if (pass == 0) sb.fillRibbon(_ax, _ay, n, p(INK), p(INK + 1), p(INK + 2), 0.9f * a)
      else sb.fillRibbonGradient(_ax, _ay, n, p(front), p(front + 1), p(front + 2), a, p(back), p(back + 1), p(back + 2), a)
      pass += 1
    }
  }

  /**
   * A ring whose radius waves round it: `waves` times round by `amp` of itself (a wail, a howl) when `zig` is false,
   * or zigzagging in `waves` teeth when it is true (a roar, a shriek); otherwise as `ring`.
   */
  def shapedRing(q: Float, w: Float, inkW: Float, amp: Float, waves: Int, phase: Float, zig: Boolean,
                 p: Array[Float], a: Float, front: Int = LIGHT, back: Int = BODY): Unit = {
    if (layer != GROUND || a <= 0.01f || q <= 0.001f) return
    val n = 2 * (RN + 1)
    val f = H / W
    var pass = 0
    while (pass < 2) {
      val hw = w * 0.5f + (if (pass == 0) inkW else 0f)
      var i = 0
      while (i <= RN) {
        val j = if (i == RN) 0 else i
        val m = if (zig) 1f + amp * (if ((j & 1) == 0) 1f else -1f) else 1f + amp * sinf(waves * j * TWO_PI / RN + phase)
        val r = W * q * m
        val c = RC(i); val s = RS(i)
        _ax(i) = cx + c * (r + hw); _ay(i) = cy + s * (r + hw) * f
        _ax(n - 1 - i) = cx + c * Math.max(0.5f, r - hw); _ay(n - 1 - i) = cy + s * Math.max(0.5f, r - hw) * f
        i += 1
      }
      if (pass == 0) sb.fillRibbon(_ax, _ay, n, p(INK), p(INK + 1), p(INK + 2), 0.92f * a)
      else sb.fillRibbonGradient(_ax, _ay, n, p(front), p(front + 1), p(front + 2), a, p(back), p(back + 1), p(back + 2), a)
      pass += 1
    }
  }

  /** A hexagon lying on the ground round (cx + ox, cy + oy), `rho` of the footprint out, turned `rot`, `w` units across:
    * an ink band and a band lit along its outside, as `ring` is. */
  def hexBand(rho: Float, rot: Float, w: Float, inkW: Float, p: Array[Float], a: Float, ox: Float = 0f, oy: Float = 0f): Unit = {
    if (a <= 0.01f) return
    val n = 14
    val f = H / W
    var pass = 0
    while (pass < 2) {
      val hw = w * 0.5f + (if (pass == 0) inkW else 0f)
      var i = 0
      while (i <= 6) {
        val j = if (i == 6) 0 else i
        val th = rot + j * TWO_PI / 6
        val c = cosf(th); val s = sinf(th)
        // a corner's mitre: the band keeps its width along each side
        val ro = W * rho + hw * 1.155f; val ri = Math.max(0.5f, W * rho - hw * 1.155f)
        _ax(i) = cx + ox + c * ro; _ay(i) = cy + oy + s * ro * f
        _ax(n - 1 - i) = cx + ox + c * ri; _ay(n - 1 - i) = cy + oy + s * ri * f
        i += 1
      }
      if (pass == 0) sb.fillRibbon(_ax, _ay, n, p(INK), p(INK + 1), p(INK + 2), 0.9f * a)
      else sb.fillRibbonGradient(_ax, _ay, n, p(LIGHT), p(LIGHT + 1), p(LIGHT + 2), a, p(BODY), p(BODY + 1), p(BODY + 2), a)
      pass += 1
    }
  }

  /**
   * A cube standing at (x, y), `s` across, seen from above at the ground's slant: its top lit, its left side in its
   * body and its right in shade, inked round as one. Four fills, nineteen vertices: a nanite.
   */
  def cube(x: Float, y: Float, s: Float, p: Array[Float], a: Float): Unit = {
    if (a <= 0.02f || s < 0.6f) return
    val hw = s * 0.5f; val hh = s * 0.25f; val ht = s * 0.55f
    // the silhouette: a hexagon
    val e = 1.3f
    _ax(0) = x; _ay(0) = y - ht - hh * 2f - e
    _ax(1) = x + hw + e; _ay(1) = y - ht - hh - e * 0.5f
    _ax(2) = x + hw + e; _ay(2) = y - hh + e * 0.5f
    _ax(3) = x; _ay(3) = y + e
    _ax(4) = x - hw - e; _ay(4) = y - hh + e * 0.5f
    _ax(5) = x - hw - e; _ay(5) = y - ht - hh - e * 0.5f
    sb.fillPolygon(_ax, _ay, 6, p(INK), p(INK + 1), p(INK + 2), 0.95f * a)
    // top
    _ax(0) = x; _ay(0) = y - ht - hh * 2f
    _ax(1) = x + hw; _ay(1) = y - ht - hh
    _ax(2) = x; _ay(2) = y - ht
    _ax(3) = x - hw; _ay(3) = y - ht - hh
    sb.fillPolygon(_ax, _ay, 4, p(LIGHT), p(LIGHT + 1), p(LIGHT + 2), a)
    // left
    _ax(0) = x - hw; _ay(0) = y - ht - hh
    _ax(1) = x; _ay(1) = y - ht
    _ax(2) = x; _ay(2) = y
    _ax(3) = x - hw; _ay(3) = y - hh
    sb.fillPolygon(_ax, _ay, 4, p(BODY), p(BODY + 1), p(BODY + 2), a)
    // right
    _ax(0) = x; _ay(0) = y - ht
    _ax(1) = x + hw; _ay(1) = y - ht - hh
    _ax(2) = x + hw; _ay(2) = y - hh
    _ax(3) = x; _ay(3) = y
    sb.fillPolygon(_ax, _ay, 4, p(SHADE), p(SHADE + 1), p(SHADE + 2), a)
  }

  /**
   * A ring of `n` puffs (up to 12) lying on the ground `q` of the footprint out, each `size` units, flattened as dust
   * rolling along the ground is: the smoke ring a rocket leaves rolling out. Inked as one mass, in the ground layer.
   */
  def puffRing(n0: Int, q: Float, size: Float, rot: Float, sd: Int, p: Array[Float], a: Float, flat: Float = 0.6f): Unit = {
    if (layer != GROUND || a <= 0.02f) return
    val n = Math.min(12, Math.max(3, (n0 * (0.6f + 0.4f * det) + 0.5f).toInt))
    var i = 0
    while (i < n) {
      val th = (i + 0.3f * hash(seed + sd, i)) * TWO_PI / n
      _sx(i) = gx(cosf(th), q); _sy(i) = gy(sinf(th), q) - size * k * 0.35f
      _sr(i) = size * k * (0.8f + 0.4f * h01(seed + sd, 20 + i))
      i += 1
    }
    i = 0
    while (i < n) {
      cloudInk(_sx(i), _sy(i), _sr(i), _sr(i) * flat, rot + i, seed + sd + i, 1.7f * k, p(INK), p(INK + 1), p(INK + 2), 0.7f * a)
      i += 1
    }
    i = 0
    while (i < n) {
      cloudBody(_sx(i), _sy(i), _sr(i), _sr(i) * flat, rot + i, seed + sd + i, p(LIGHT), p(LIGHT + 1), p(LIGHT + 2),
        p(BODY), p(BODY + 1), p(BODY + 2), p(SHADE), p(SHADE + 1), p(SHADE + 2), a)
      i += 1
    }
  }

  // ── A scorch ───────────────────────────────────────────────────────
  /**
   * A burn on the ground, `size` of the footprint: a ragged star of soot (`rays` long rays and short ones
   * between), darkest at its heart and fading out to its tips, in one shaded fan. In over the first 4% of the
   * blast's life and out from `out`.
   */
  def soot(size: Float, rays: Int, r: Float, g: Float, b: Float, a0: Float, out: Float = 0.6f, sd: Int = 0): Unit = {
    if (layer != GROUND) return
    val a = a0 * Math.min(1f, T * 25f) * tail(T, out)
    if (a <= 0.01f) return
    val n = Math.min(32, rays * 2)
    val c0 = UC(n); val s0 = US(n)
    val rot = hash(seed, 31 + sd) * PI
    val cr = cosf(rot); val sr = sinf(rot)
    val grow = 0.7f + 0.3f * easeOut3(seg(T, 0f, 0.12f))
    var i = 0
    while (i < n) {
      val c = c0(i) * cr - s0(i) * sr; val s = s0(i) * cr + c0(i) * sr
      val rr = size * grow * (if ((i & 1) == 0) 0.95f + 0.3f * h01(seed + sd, i) else 0.62f + 0.1f * h01(seed + sd, i))
      _ax(i) = cx + c * rr * W; _ay(i) = cy + s * rr * H
      i += 1
    }
    sb.fillFanGradient(cx, cy, _ax, _ay, n, r, g, b, a, r, g, b, 0.1f * a)
  }

  // ── A comic burst ──────────────────────────────────────────────────
  /**
   * A comic burst, the KA-BOOM star: `spikes` points (up to 16) round (x, y), `r` out at the longest and `inner` of
   * that between them, squashed `sq` up the screen, turned `rot`; inked `inkW`, then shaded from `c0` (its heart)
   * through `c1` at half way to `c2` at its points, in two fans.
   */
  def burst(x: Float, y: Float, r: Float, sq: Float, spikes: Int, inner: Float, rot: Float, sd: Int, inkW: Float,
            ir: Float, ig: Float, ib: Float,
            r0: Float, g0: Float, b0: Float, r1: Float, g1: Float, b1: Float, r2: Float, g2: Float, b2: Float,
            a: Float): Unit = {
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
        _ax(i) = x + c * rr; _ay(i) = y + s * rr * sq
        i += 1
      }
      if (pass == 0) sb.fillFan(x, y, _ax, _ay, n, ir, ig, ib, 0.95f * a)
      else sb.fillFanShaded(x, y, _ax, _ay, n, 0.5f, r0, g0, b0, a, r1, g1, b1, a, r2, g2, b2, a)
      pass += 1
    }
  }

  /** `burst` in a palette: HOT at its heart, LIGHT half way, BODY at its points, inked INK. */
  def burstP(x: Float, y: Float, r: Float, sq: Float, spikes: Int, inner: Float, rot: Float, sd: Int, inkW: Float,
             p: Array[Float], a: Float): Unit =
    burst(x, y, r, sq, spikes, inner, rot, sd, inkW, p(INK), p(INK + 1), p(INK + 2),
      p(HOT), p(HOT + 1), p(HOT + 2), p(LIGHT), p(LIGHT + 1), p(LIGHT + 2), p(BODY), p(BODY + 1), p(BODY + 2), a)

  /**
   * The flash: the blast's first frames, a white-hot burst `size` of the footprint across standing over where it
   * went off, its points in `p`'s LIGHT, inked, gone by `len`. What says "it went off" before anything else does.
   */
  def flashStar(len: Float, size: Float, spikes: Int, p: Array[Float], lift: Float = 0.2f): Unit = {
    if (layer != AIR || T >= len) return
    val u = T / len
    val r = W * size * (0.74f + 0.3f * easeOut(u))
    val a = if (u < 0.55f) 1f else 1f - (u - 0.55f) / 0.45f
    burst(cx, cy - H * lift, r, 0.72f, spikes, 0.5f, hash(seed, 41) * 0.6f, seed + 41, 2.6f * k,
      p(INK), p(INK + 1), p(INK + 2), 1f, 1f, 1f, 1f, 0.99f, 0.86f, p(LIGHT), p(LIGHT + 1), p(LIGHT + 2), a)
  }

  // ── Clouds: fire and smoke ─────────────────────────────────────────
  /** A cloud's outline into _ax/_ay: its middle (x, y), its size (rx, ry), turned `rot` (it rolls), each bump
    * swollen by its own share of `sd`, pushed out `push` units. Returns its points. */
  private def cloudPts(x: Float, y: Float, rx: Float, ry: Float, rot: Float, sd: Int, push: Float): Int = {
    var j = 0
    while (j < CB) { _bump(j) = 1f + 0.14f * hash(sd, j); j += 1 }
    val cr = cosf(rot); val sr = sinf(rot)
    val px = rx * sb.pixelsPerUnit
    val per = if (px < TINY_CLOUD) 2 else if (px < SMALL_CLOUD) 3 else 4
    val n = CB * per
    val tc = if (per == 2) CC3 else if (per == 3) CC2 else CC
    val ts = if (per == 2) CS3 else if (per == 3) CS2 else CS
    val tp = if (per == 2) CP3 else if (per == 3) CP2 else CP
    var i = 0
    while (i < n) {
      val c = tc(i) * cr - ts(i) * sr; val s = ts(i) * cr + tc(i) * sr
      val rr = tp(i) * _bump(i / per)
      _ax(i) = x + c * (rx * rr + push); _ay(i) = y + s * (ry * rr + push)
      i += 1
    }
    n
  }

  /** A cloud's ink: its outline pushed out `inkW` and filled behind it. Draw every cloud's of a mass before any
    * body, so the line runs round the mass and not across its seams. */
  def cloudInk(x: Float, y: Float, rx: Float, ry: Float, rot: Float, sd: Int, inkW: Float,
               r: Float, g: Float, b: Float, a: Float): Unit = {
    if (a <= 0.02f || rx < 1f) return
    val n = cloudPts(x, y, rx, ry, rot, sd, inkW)
    sb.fillFan(x, y, _ax, _ay, n, r, g, b, a)
  }

  /** A cloud's body, lit toward the upper left: (lr, lg, lb) there going to its body (br, bg, bb) and its shade
    * (sr, sg, sb) at its edge, in one gradient fan (a third of the indices of a band through the body). */
  def cloudBody(x: Float, y: Float, rx: Float, ry: Float, rot: Float, sd: Int,
                lr: Float, lg: Float, lb: Float, br: Float, bg: Float, bb: Float, sr0: Float, sg0: Float, sb0: Float,
                a: Float): Unit = {
    if (a <= 0.02f || rx < 1f) return
    val n = cloudPts(x, y, rx, ry, rot, sd, 0f)
    sb.fillFanGradient(x - rx * 0.3f, y - ry * 0.34f, _ax, _ay, n, lr, lg, lb, a,
      mix(br, sr0, 0.55f), mix(bg, sg0, 0.55f), mix(bb, sb0, 0.55f), a)
  }

  /** A cloud in a palette, ink and body at once (a cloud alone, not one of a mass). */
  def cloudP(x: Float, y: Float, rx: Float, ry: Float, rot: Float, sd: Int, inkW: Float, p: Array[Float], a: Float,
             inkA: Float = 0.85f): Unit = {
    cloudInk(x, y, rx, ry, rot, sd, inkW, p(INK), p(INK + 1), p(INK + 2), inkA * a)
    cloudBody(x, y, rx, ry, rot, sd, p(LIGHT), p(LIGHT + 1), p(LIGHT + 2), p(BODY), p(BODY + 1), p(BODY + 2),
      p(SHADE), p(SHADE + 1), p(SHADE + 2), a)
  }

  // Smoke's clouds, worked out once and drawn in two passes
  private val _sx = new Array[Float](12)
  private val _sy = new Array[Float](12)
  private val _sr = new Array[Float](12)
  private val _sa = new Array[Float](12)
  private val _so = new Array[Float](12)

  /**
   * Smoke: `n` clouds (up to 12) over [t0, t1], each from somewhere `spread` of the footprint out, rising `rise`
   * units and drifting `out` further, swelling from `s0` to `s1` units and rolling as it goes, then shrinking away
   * and thinning over its last third: the clean fade, where an alpha fade alone leaves a grey ghost. Inked as one
   * mass, in `p`'s tones.
   */
  def smoke(n0: Int, t0: Float, t1: Float, spread: Float, rise: Float, s0: Float, s1: Float, p: Array[Float],
            a0: Float, sd: Int, out: Float = 0.15f, lift: Float = 0f, flat: Float = 0.82f, inkA: Float = 0.8f): Unit = {
    if (layer != AIR || T <= t0 || T >= t1) return
    val n = Math.min(12, Math.max(1, (n0 * (0.5f + 0.5f * det) + 0.5f).toInt))
    val s00 = seed * 3 + sd * 541
    var m = 0
    var i = 0
    while (i < n) {
      val hA = hash(s00, i * 3); val hB = h01(s00, i * 3 + 1); val hC = h01(s00, i * 3 + 2)
      val start = t0 + (t1 - t0) * 0.25f * hC
      val u = seg(T, start, t1)
      if (u > 0f && u < 1f) {
        val th = (i + 0.5f * hA) * TWO_PI / n
        val e = easeOut(u)
        val rho = spread * (0.3f + 0.7f * hB) + out * e
        _sx(m) = cx + cosf(th) * rho * W
        _sy(m) = cy + sinf(th) * rho * H - lift * k - rise * k * e * (0.7f + 0.3f * hB)
        val swell = s0 + (s1 - s0) * easeOut3(Math.min(1f, u * 1.6f))
        _sr(m) = swell * k * (0.8f + 0.4f * hC) * (1f - 0.55f * smooth(seg(u, 0.5f, 1f)))
        _sa(m) = a0 * Math.min(1f, u * 9f) * (1f - 0.35f * u) * (1f - smooth(seg(u, 0.66f, 1f)))
        _so(m) = hA * 3f + u * 1.4f * (if ((i & 1) == 0) 1f else -1f)
        m += 1
      }
      i += 1
    }
    i = 0
    while (i < m) {
      cloudInk(_sx(i), _sy(i), _sr(i), _sr(i) * flat, _so(i), s00 + i, 1.9f * k, p(INK), p(INK + 1), p(INK + 2), inkA * _sa(i))
      i += 1
    }
    i = 0
    while (i < m) {
      cloudBody(_sx(i), _sy(i), _sr(i), _sr(i) * flat, _so(i), s00 + i, p(LIGHT), p(LIGHT + 1), p(LIGHT + 2),
        p(BODY), p(BODY + 1), p(BODY + 2), p(SHADE), p(SHADE + 1), p(SHADE + 2), _sa(i))
      i += 1
    }
  }

  // ── Flames ─────────────────────────────────────────────────────────
  // A flame's outline in ten points round a point a third of the way up it: its tip, down its right past a notch to
  // a lick of flame curling up off its side, round its foot, and up its left. How far out each is (of its half-width),
  // how far up (of its height), and how far its round foot dips (of its half-width).
  private val FX = Array(0f, 0.34f, 0.4f, 0.94f, 1f, 0.72f, 0f, -0.72f, -0.98f, -0.5f)
  private val FH = Array(1f, 0.7f, 0.48f, 0.64f, 0.24f, 0f, 0f, 0f, 0.24f, 0.62f)
  private val FD = Array(0f, 0f, 0f, 0f, 0f, 0.12f, -0.2f, 0.12f, 0f, 0f)
  private final val FN = 10
  private val _fx = new Array[Float](FN)
  private val _fy = new Array[Float](FN)

  private def flamePts(bx: Float, by: Float, w: Float, h: Float, lean: Float, wob: Float, side: Float, push: Float,
                       ox: Float, oy: Float): Unit = {
    var i = 0
    while (i < FN) {
      val v = FH(i)
      // the tip leans furthest, the lick flickers in and out
      val lick = if (i == 3) wob * 1.6f else if (i == 9) -wob else 0f
      val x = bx + side * FX(i) * w * (1f + lick) + lean * v * v
      val y = by - v * h - FD(i) * w - (if (i == 3) wob * h * 0.18f else 0f)
      if (push > 0f) {
        val dx = x - ox; val dy = y - oy
        val d = Math.max(0.01f, Math.sqrt(dx * dx + dy * dy).toFloat)
        _fx(i) = x + dx / d * push; _fy(i) = y + dy / d * push
      } else { _fx(i) = x; _fy(i) = y }
      i += 1
    }
  }

  /**
   * A tongue of flame standing at (bx, by), `h` tall and `w` half-wide at its widest, its tip `lean` aside and a lick
   * of flame curling up off one side (the right for a `wob` above nought, the left below, flickering by its size):
   * inked, its body in `p`'s BODY, and a hotter tongue inside it in LIGHT: two fans of eleven vertices and a six. Round at its
   * foot, which reads as fire where a cone read as a spike, and licked, where a plain teardrop read as a drop.
   */
  def flame(bx: Float, by: Float, w: Float, h: Float, lean: Float, wob: Float, p: Array[Float], a: Float,
            heart: Int = LIGHT): Unit = {
    if (h < 2f || a <= 0.02f) return
    val side = if (wob >= 0f) 1f else -1f
    val wb = Math.abs(wob)
    val ox = bx + lean * 0.1f; val oy = by - h * 0.3f
    flamePts(bx, by, w, h, lean, wb, side, 1.8f, ox, oy)
    sb.fillFan(ox, oy, _fx, _fy, FN, p(INK), p(INK + 1), p(INK + 2), 0.92f * a)
    flamePts(bx, by, w, h, lean, wb, side, 0f, ox, oy)
    sb.fillFan(ox, oy, _fx, _fy, FN, p(BODY), p(BODY + 1), p(BODY + 2), a)
    // its heart: a plain teardrop in six points, convex
    val hw = w * 0.5f; val hh = h * 0.56f; val hl = lean * 0.6f
    val hy = by - w * 0.06f
    _fx(0) = bx + hl; _fy(0) = hy - hh
    _fx(1) = bx + hw * 0.62f + hl * 0.36f; _fy(1) = hy - hh * 0.5f
    _fx(2) = bx + hw; _fy(2) = hy - hh * 0.16f
    _fx(3) = bx; _fy(3) = hy + hw * 0.2f
    _fx(4) = bx - hw; _fy(4) = hy - hh * 0.16f
    _fx(5) = bx - hw * 0.62f + hl * 0.36f; _fy(5) = hy - hh * 0.5f
    sb.fillPolygon(_fx, _fy, 6, p(heart), p(heart + 1), p(heart + 2), a)
  }

  /** Flames standing on `n` points scattered over `rho` of the footprint, or on a ring there (`ringOf`), each rising
    * over [t0 + spread·its distance, +0.1], licking, and dying back from `die`. Far to near, this layer's only. */
  def flameField(n0: Int, rho: Float, ringOf: Boolean, h0: Float, w0: Float, t0: Float, spreadT: Float,
                        die: Float, p: Array[Float], sd: Int): Unit = {
    val n = Math.min(32, Math.max(1, (n0 * (0.6f + 0.4f * det) + 0.5f).toInt))
    val s0 = seed * 23 + sd * 61
    var i = 0
    while (i < n) {
      val th = (i + 0.5f * hash(s0, i)) * TWO_PI / n
      val rr = if (ringOf) rho * (0.94f + 0.08f * hash(s0, 60 + i)) else 0.15f + (rho - 0.15f) * Math.sqrt(h01(s0, 30 + i)).toFloat
      _ordY(i) = gy(sinf(th), rr)
      _ux(i) = gx(cosf(th), rr)
      _us(i) = rr
      i += 1
    }
    sortFarToNear(n)
    var j = 0
    while (j < n) {
      val i2 = _ord(j)
      val y = _ordY(i2)
      if (mine(y)) {
        val start = t0 + spreadT * _us(i2)
        val up = popBack(seg(T, start, start + 0.1f))
        val down = 1f - smooth(seg(T, die + 0.1f * h01(s0, 90 + i2), 1f))
        val lick = 0.85f + 0.15f * sinf(MS * 0.017f + i2 * 1.7f)
        val h = h0 * k * (0.7f + 0.5f * h01(s0, 120 + i2)) * up * down * lick
        val lean = sinf(MS * 0.011f + i2 * 2.3f) * 0.35f * w0 * k
        flame(_ux(i2), y, w0 * k * (0.8f + 0.3f * up), h, lean,
          (if ((i2 & 1) == 0) 1f else -1f) * (0.09f + 0.08f * sinf(MS * 0.023f + i2)), p, Math.min(1f, down * 1.4f))
      }
      j += 1
    }
  }

  // ── Sparks and chunks ──────────────────────────────────────────────
  /**
   * Sparks: `n` hot streaks flung out over [t0, t1] on arcs that fall, each a solid tapered stroke along its flight,
   * white at its head going to `p`'s LIGHT, with a thin ink under it. No blending switched: they read on sand and snow
   * by their ink, and the bloom lights them on the dark floors.
   */
  def sparks(n0: Int, t0: Float, t1: Float, reach: Float, lift: Float, len: Float, w: Float, p: Array[Float],
             sd: Int, from: Float = 0.08f): Unit = {
    if (layer != AIR) return
    val u = seg(T, t0, t1)
    if (u <= 0f || u >= 1f) return
    val n = Math.max(1, (n0 * det + 0.5f).toInt)
    val s0 = seed * 11 + sd * 389
    var i = 0
    while (i < n) {
      val hA = hash(s0, i * 4); val hB = h01(s0, i * 4 + 1); val hC = h01(s0, i * 4 + 2)
      val life = 0.55f + 0.45f * hC
      val v = u / life
      if (v < 1f) {
        val th = (i + 0.5f * hA) * TWO_PI / n
        val c = cosf(th); val s = sinf(th)
        val d = reach * (0.55f + 0.45f * hB)
        val e = easeOut(v); val e2 = easeOut(Math.max(0f, v - 0.12f))
        val z = lift * k * (0.5f + 0.5f * hB) * (v * 1.6f - v * v * 1.9f)
        val z2 = lift * k * (0.5f + 0.5f * hB) * ((v - 0.12f) * 1.6f - (v - 0.12f) * (v - 0.12f) * 1.9f)
        val rho = from + (d - from) * e; val rho2 = from + (d - from) * e2
        val hx = cx + c * rho * W; val hy = cy + s * rho * H - Math.max(0f, z) - H * 0.15f
        var tx = cx + c * rho2 * W; var ty = cy + s * rho2 * H - Math.max(0f, z2) - H * 0.15f
        // never longer than `len`
        val dx = tx - hx; val dy = ty - hy
        val dl = Math.sqrt(dx * dx + dy * dy).toFloat
        val ml = len * k * (1f - 0.5f * v)
        if (dl > ml) { tx = hx + dx / dl * ml; ty = hy + dy / dl * ml }
        val a = 1f - smooth(seg(v, 0.6f, 1f))
        val ww = w * k * (1f - 0.4f * v)
        _ax(0) = hx; _ay(0) = hy; _ax(1) = tx; _ay(1) = ty
        sb.strokePolylineTapered(_ax, _ay, 2, ww + 2f, 1.2f, p(INK), p(INK + 1), p(INK + 2), 0.75f * a, 0.2f * a)
        sb.strokePolylineTapered(_ax, _ay, 2, ww, 0.4f, p(HOT), p(HOT + 1), p(HOT + 2), a, 0.6f * a)
      }
      i += 1
    }
  }

  // What a chunk is: an outline in unit coordinates, +x along it, and where its lit edge runs
  final val K_CHIP = 0      // a triangle of rock or metal
  final val K_SHARD = 1     // a curved shard of a casing
  final val K_BLOCK = 2     // a chunky block
  final val K_SLIVER = 3    // a splinter of wood or a strip of steel
  final val K_GLOB = 4      // a blob of something molten or wet
  final val K_PLATE = 5     // a plate with a stripe across it (a mine's hazard band, a strap)
  private val KX = Array(
    Array(1f, -0.6f, -0.5f),
    Array(1.1f, 0.4f, -0.9f, -0.2f),
    Array(-0.9f, 0.8f, 0.95f, -0.75f),
    Array(1.4f, 0.1f, -1.2f, -1f),
    Array(0f),
    Array(-0.95f, 0.9f, 0.95f, -0.9f))
  private val KY = Array(
    Array(0f, 0.78f, -0.72f),
    Array(0.05f, 0.62f, 0.3f, -0.42f),
    Array(-0.6f, -0.75f, 0.6f, 0.7f),
    Array(0f, -0.26f, -0.1f, 0.24f),
    Array(0f),
    Array(-0.55f, -0.6f, 0.55f, 0.6f))

  /** One chunk, `sz` across, turned `ang`, in `p` (BODY, its lit edge LIGHT, inked INK); `stripe` lays a band of
    * `p`'s HOT across a plate. */
  def chunk(kind: Int, x: Float, y: Float, sz: Float, ang: Float, p: Array[Float], a: Float): Unit = {
    if (a <= 0.02f || sz < 0.4f) return
    if (kind == K_GLOB) {
      val c = cosf(ang)
      val rx = sz * (0.9f + 0.15f * Math.abs(c)); val ry = sz * (0.8f + 0.1f * Math.abs(c))
      sb.fillOval(x, y, rx + 1.4f, ry + 1.4f, p(INK), p(INK + 1), p(INK + 2), 0.92f * a, 10)
      sb.fillOval(x, y, rx, ry, p(BODY), p(BODY + 1), p(BODY + 2), a, 10)
      sb.fillOval(x - rx * 0.32f, y - ry * 0.36f, rx * 0.34f, ry * 0.26f, p(HOT), p(HOT + 1), p(HOT + 2), a, 6)
      return
    }
    val xs = KX(kind); val ys = KY(kind)
    val m = xs.length
    val c = cosf(ang); val s = sinf(ang)
    var pass = 0
    while (pass < 2) {
      val g = if (pass == 0) sz + 1.5f else sz
      var i = 0
      while (i < m) {
        _ax(i) = x + (xs(i) * c - ys(i) * s) * g; _ay(i) = y + (xs(i) * s + ys(i) * c) * g
        i += 1
      }
      if (pass == 0) sb.fillPolygon(_ax, _ay, m, p(INK), p(INK + 1), p(INK + 2), 0.92f * a)
      else sb.fillPolygon(_ax, _ay, m, p(BODY), p(BODY + 1), p(BODY + 2), a)
      pass += 1
    }
    // the edge facing the light (up and to the left) lit, the rest left in its body
    var area = 0f
    var i = 0
    while (i < m) { val j = if (i == m - 1) 0 else i + 1; area += _ax(i) * _ay(j) - _ax(j) * _ay(i); i += 1 }
    val sgn = if (area > 0f) 1f else -1f
    var best = 0; var bestD = -9f
    i = 0
    while (i < m) {
      val j = if (i == m - 1) 0 else i + 1
      val ex = _ax(j) - _ax(i); val ey = _ay(j) - _ay(i)
      // outward normal (ey, -ex) for a clockwise outline on screen, the other way for the other
      val d = (ey * -0.6f + -ex * -0.8f) * sgn / Math.max(0.01f, Math.abs(ex) + Math.abs(ey))
      if (d > bestD) { bestD = d; best = i }
      i += 1
    }
    val nx = if (best == m - 1) 0 else best + 1
    sb.strokeLine(_ax(best), _ay(best), _ax(nx), _ay(nx), Math.max(1f, sz * 0.3f), p(LIGHT), p(LIGHT + 1), p(LIGHT + 2), a)
    if (kind == K_PLATE) {
      // a band across its middle
      val bx = (_ax(0) + _ax(3)) * 0.5f; val by = (_ay(0) + _ay(3)) * 0.5f
      val ex = (_ax(1) + _ax(2)) * 0.5f; val ey = (_ay(1) + _ay(2)) * 0.5f
      sb.strokeLine(bx, by, ex, ey, sz * 0.6f, p(HOT), p(HOT + 1), p(HOT + 2), a)
    }
  }

  /**
   * Chunks: `n` pieces of what blew up flung out over [t0, t1], each on an arc that falls with its weight: up to
   * `lift` units, landing partway (a shadow under it while it flies), bouncing once lower, and lying there till it
   * fades. Out to `reach` of the footprint at most, `size` units at a 3-cell blast's size.
   */
  def chunks(kind: Int, n0: Int, t0: Float, t1: Float, reach: Float, lift: Float, size: Float, p: Array[Float],
             sd: Int, shadow: Boolean = true): Unit = {
    if (layer != AIR) return
    val u = seg(T, t0, t1)
    if (u <= 0f || u >= 1f) return
    val n = Math.max(1, (n0 * det + 0.5f).toInt)
    val s0 = seed * 7 + sd * 977
    var i = 0
    while (i < n) {
      val hA = hash(s0, i * 5); val hB = h01(s0, i * 5 + 1); val hC = h01(s0, i * 5 + 2)
      val th = (i + 0.45f * hA) * TWO_PI / n
      val c = cosf(th); val s = sinf(th)
      val land = 0.38f + 0.2f * hC
      val bounce = land + 0.2f
      val d = reach * (0.45f + 0.55f * hB)
      // out fast, slowing, a little further on the bounce, then lying where it stopped
      val rho = 0.06f + (d - 0.06f) * (if (u < land) easeOut(u / land) * 0.85f
                                       else 0.85f + 0.15f * easeOut(Math.min(1f, (u - land) / (bounce - land))))
      val zMax = lift * k * (0.55f + 0.45f * hB)
      val z = if (u < land) { val v = u / land; zMax * 4f * v * (1f - v) }
              else if (u < bounce) { val v = (u - land) / (bounce - land); zMax * 0.22f * 4f * v * (1f - v) }
              else 0f
      val x = cx + c * rho * W
      val gyy = cy + s * rho * H
      val a = 1f - smooth(seg(u, 0.8f, 1f))
      val sz = size * k * (0.7f + 0.6f * hC)
      if (shadow && z > 2f) sb.fillOval(x, gyy, sz * 0.95f, sz * 0.38f, 0f, 0f, 0f, 0.22f * a, 8)
      val spin = if (u < bounce) u * (6f + 6f * hB) * (if ((i & 1) == 0) 1f else -1f) else bounce * (6f + 6f * hB) * (if ((i & 1) == 0) 1f else -1f)
      chunk(kind, x, gyy - z - sz * 0.4f, sz, hA * 3f + spin, p, a)
      i += 1
    }
  }

  // ── Lightning ──────────────────────────────────────────────────────
  private val _zw = new Array[Float](8)
  private val _za = new Array[Float](8)

  /**
   * A cartoon bolt from (x0, y0) to (x1, y1): `kinks` kinks (up to 5) alternating sides by `amp` (the same for the
   * same seed), `w` thick at its root and drawn down to a point, as three mitred bands: ink, `p`'s BODY, a HOT core.
   * Few kinks, so its corners are wide enough not to fold at a cartoon's thickness.
   */
  def zap(x0: Float, y0: Float, x1: Float, y1: Float, kinks: Int, amp: Float, sd: Int, w: Float, p: Array[Float],
          a: Float, tipW: Float = 0.22f): Unit = {
    if (a <= 0.02f) return
    val dx = x1 - x0; val dy = y1 - y0
    val len = Math.sqrt(dx * dx + dy * dy).toFloat
    if (len < 2f) return
    val nx = -dy / len; val ny = dx / len
    val n = Math.min(5, kinks) + 2
    var i = 0
    while (i < n) {
      val t = i.toFloat / (n - 1)
      val side = if ((i & 1) == 0) 1f else -1f
      val off = if (i == 0 || i == n - 1) 0f else side * (0.45f + 0.55f * h01(sd, i)) * amp
      _ax(i) = x0 + dx * t + nx * off; _ay(i) = y0 + dy * t + ny * off
      i += 1
    }
    var pass = 0
    while (pass < 3) {
      i = 0
      while (i < n) {
        val t = i.toFloat / (n - 1)
        val wt = w * (1f - (1f - tipW) * t)
        (pass: @scala.annotation.switch) match {
          case 0 => _zw(i) = wt + 3.4f; _za(i) = 0.92f * a
          case 1 => _zw(i) = wt; _za(i) = a
          case _ => _zw(i) = wt * 0.3f; _za(i) = a
        }
        i += 1
      }
      (pass: @scala.annotation.switch) match {
        case 0 => sb.strokePolylineVar(_ax, _ay, _zw, _za, n, p(INK), p(INK + 1), p(INK + 2))
        case 1 => sb.strokePolylineVar(_ax, _ay, _zw, _za, n, p(BODY), p(BODY + 1), p(BODY + 2))
        case _ => sb.strokePolylineVar(_ax, _ay, _zw, _za, n, p(HOT), p(HOT + 1), p(HOT + 2))
      }
      pass += 1
    }
  }
}
