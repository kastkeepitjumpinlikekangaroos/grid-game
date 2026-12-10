package com.gridgame.client.render.blasts

import GLBlastRenderers._
import BlastKit._
import Pieces.{gx, gy}
import Toon.{pal, flashStar, burstP, shock, ring, ringArc, shapedRing, soot, smoke, sparks, chunks, popBack, K_CHIP,
  INK, SHADE, BODY, LIGHT, HOT}
import Arcana.{popFlat, sigil, ghost, eye, bone}

/**
 * The dark, each its thrower's: the Necromancer's harvest (souls, little inked ghosts with eyes, rising out of the
 * ground round a green sigil and streaming in to her, green fire flaring where they arrive) and her raised dead (hands
 * clawing up out of their graves, agent 12's, round a burst of grave-light, clods and bones flung); the Skeleton King's
 * bones bursting out of a pop, his skull bouncing; the Banshee's echo (her tear splashing, rings of sound echoing out
 * fainter each time, a little wailing ghost) and her wail (her own face screaming over waving rings, ghosts flung
 * out); the Shadowfiend's burst (a pool of void, eyes opening in it, tendrils of shadow lashing out, smoke rising); and
 * Fenrir's frenzy (claw slashes torn all round, blood flung and drawn up to him).
 */
private[blasts] object Dark {
  // ink, shade, body, light, hot
  private val GREEN = pal(0x0A2A10, 0x1E8A3A, 0x57E66A, 0xB8FFC0, 0xF0FFF2)          // her green fire, 0.34/0.9/0.4
  private val SOUL = pal(0x0A2A14, 0x5CB874, 0xC8F5D0, 0xEFFFF2, 0xFFFFFF)
  private val EARTH = pal(0x1C1208, 0x4A3220, 0x6B4A2E, 0x9A7652, 0xC8A880)
  private val BONE = pal(0x1A160C, 0xB8B09A, 0xEEE8D2, 0xFFFDF2, 0xFFFFFF)           // 0.93/0.91/0.82, ink 0.1/0.09/0.05
  private val CORPSE = pal(0x14240C, 0x4E8A2E, 0x9ED86A, 0xD8F5B8, 0xF6FFEA)         // the boomerang's glow 0x9ED86A
  private val BONE_DUST = pal(0x3A3628, 0x8E8874, 0xB8B29C, 0xDCD8C8, 0xFFFFFF)
  private val TEAR = pal(0x24194F, 0x7A70DB, 0xA8A3F2, 0xDBDBFF, 0xFFFFFF)          // agent 13's Banshee: 0.66/0.64/0.95
  private val WAIL = pal(0x24194F, 0x8A84E0, 0xD1CCFF, 0xF2F0FF, 0xFFFFFF)          // her wail's silver-lilac 0.82/0.8/1
  private val HAIR = pal(0x24194F, 0xA8A2E6, 0xF2F0FF, 0xFFFFFF, 0xFFFFFF)          // her white hair (agent 14's)
  private val VOID = pal(0x0D0214, 0x38104F, 0x994DD1, 0xF05CC7, 0xFFC2EB)          // the Shadowfiend's, agent 10's
  private val POOL = pal(0x0D0214, 0x0C0314, 0x1E0830, 0x6A2A8A, 0xF05CC7)
  private val FIEND_EYE = pal(0x0D0214, 0x7A1A5A, 0xF25CB4, 0xFF9CD6, 0xFFE8F6)
  private val VOID_SMOKE = pal(0x0A0210, 0x220A30, 0x341046, 0x5A2470, 0x8A3AA0)
  private val VOID_SPARK = pal(0x1F0829, 0, 0, 0xF05CC7, 0xFFE0F4)
  private val BLOOD = pal(0x40050C, 0x8A0A14, 0xEB1F29, 0xFF6A6E, 0xFFE0DC)          // Fenrir's red 0.92/0.12/0.16
  private val BLOOD_DROP = pal(0x40050C, 0x8A0A14, 0xD8141E, 0xFF5A5E, 0xFFD0D0)

  // ── Bones ──────────────────────────────────────────────────────────
  /** Bones flung out over [t0, t1] on arcs that fall with their weight, `len` long, spinning, bouncing once and lying
    * there: `Toon.chunks`' flight, each an inked bone. */
  private def bones(n0: Int, t0: Float, t1: Float, reach: Float, lift: Float, len: Float, sd: Int): Unit = {
    if (layer != AIR) return
    val u = seg(T, t0, t1)
    if (u <= 0f || u >= 1f) return
    val n = Math.max(1, (n0 * det + 0.5f).toInt)
    val s0 = seed * 7 + sd * 977
    var i = 0
    while (i < n) {
      val hA = hash(s0, i * 5); val hB = h01(s0, i * 5 + 1); val hC = h01(s0, i * 5 + 2)
      val th = (i + 0.45f * hA) * TWO_PI / n
      val land = 0.38f + 0.2f * hC; val bounce = land + 0.2f
      val d = reach * (0.45f + 0.55f * hB)
      val rho = 0.06f + (d - 0.06f) * (if (u < land) easeOut(u / land) * 0.85f
                                       else 0.85f + 0.15f * easeOut(Math.min(1f, (u - land) / (bounce - land))))
      val zMax = lift * k * (0.55f + 0.45f * hB)
      val z = if (u < land) { val v = u / land; zMax * 4f * v * (1f - v) }
              else if (u < bounce) { val v = (u - land) / (bounce - land); zMax * 0.22f * 4f * v * (1f - v) } else 0f
      val x = gx(cosf(th), rho); val gyy = gy(sinf(th), rho)
      val a = 1f - smooth(seg(u, 0.8f, 1f))
      val l = len * k * (0.75f + 0.5f * hC)
      if (z > 2f) sb.fillOval(x, gyy, l * 0.5f, l * 0.16f, 0f, 0f, 0f, 0.2f * a, 8)
      val spin = Math.min(u, bounce) * (7f + 6f * hB) * (if ((i & 1) == 0) 1f else -1f)
      bone(x, gyy - z - l * 0.15f, l, l * 0.24f, hA * 3f + spin, BONE, a)
      i += 1
    }
  }

  /** The Skeleton King's little skull at (x, y), `s` its half-width, turned `turn` (its width, as a coin turns): a
    * cranium and a jaw inked as one, sockets burning corpse-green, a nose, teeth. */
  private def skull(x: Float, y: Float, s: Float, turn: Float, a: Float): Unit = {
    if (a <= 0.02f || s < 1.5f) return
    val w = s * (0.55f + 0.45f * turn)
    var pass = 0
    while (pass < 2) {
      val e = if (pass == 0) 1.5f * k else 0f
      val r = if (pass == 0) BONE(INK) else BONE(BODY); val g = if (pass == 0) BONE(INK + 1) else BONE(BODY + 1)
      val b = if (pass == 0) BONE(INK + 2) else BONE(BODY + 2)
      val al = if (pass == 0) 0.95f * a else a
      sb.fillOval(x, y - s * 0.15f, w + e, s * 0.92f + e, r, g, b, al, 14)
      sb.fillRect(x - w * 0.58f - e, y + s * 0.3f - e, w * 1.16f + 2f * e, s * 0.62f + 2f * e, r, g, b, al)
      pass += 1
    }
    // the dome lit toward the upper left
    sb.fillOval(x - w * 0.28f, y - s * 0.5f, w * 0.42f, s * 0.3f, BONE(LIGHT), BONE(LIGHT + 1), BONE(LIGHT + 2), a, 8)
    // the sockets, burning green, and the nose
    val ex = w * 0.42f
    sb.fillOval(x - ex, y + s * 0.02f, w * 0.3f, s * 0.3f, BONE(INK), BONE(INK + 1), BONE(INK + 2), a, 8)
    sb.fillOval(x + ex, y + s * 0.02f, w * 0.3f, s * 0.3f, BONE(INK), BONE(INK + 1), BONE(INK + 2), a, 8)
    sb.fillOval(x - ex, y + s * 0.04f, w * 0.12f, s * 0.12f, CORPSE(LIGHT), CORPSE(LIGHT + 1), CORPSE(LIGHT + 2), a, 6)
    sb.fillOval(x + ex, y + s * 0.04f, w * 0.12f, s * 0.12f, CORPSE(LIGHT), CORPSE(LIGHT + 1), CORPSE(LIGHT + 2), a, 6)
    sb.fillOval(x, y + s * 0.36f, w * 0.1f, s * 0.12f, BONE(INK), BONE(INK + 1), BONE(INK + 2), a, 6)
    // teeth: a line across the jaw and two gaps
    sb.strokeLine(x - w * 0.5f, y + s * 0.66f, x + w * 0.5f, y + s * 0.66f, Math.max(0.8f, s * 0.08f), BONE(INK), BONE(INK + 1),
      BONE(INK + 2), a)
    sb.strokeLine(x - w * 0.18f, y + s * 0.52f, x - w * 0.18f, y + s * 0.88f, Math.max(0.7f, s * 0.06f), BONE(INK), BONE(INK + 1),
      BONE(INK + 2), a)
    sb.strokeLine(x + w * 0.18f, y + s * 0.52f, x + w * 0.18f, y + s * 0.88f, Math.max(0.7f, s * 0.06f), BONE(INK), BONE(INK + 1),
      BONE(INK + 2), a)
  }

  // ── The raised dead ───────────────────────────────────────────────
  private val _hx = new Array[Float](12)
  private val _hy = new Array[Float](12)

  /**
   * One of the dead clawing up out of its grave at (x, y): a lumpy mound of earth lit on its top, the grave in it glowing
   * her green, and a forearm of bone `rise` of the way up out of it leaning `lean` (screen x a unit of height), a palm,
   * four fingers and a thumb spread by `open` and curling in as it closes on what is there; inked as one, every ink
   * before any bone. `s` its size.
   */
  private def deadHand(x: Float, y: Float, rise: Float, lean: Float, open: Float, a: Float, s: Float, sd: Int): Unit = {
    if (a <= 0.02f) return
    var pass = 0
    while (pass < 2) {
      val e = if (pass == 0) 1.4f * k else 0f
      var i = 0
      while (i < 8) {
        val th = i * TWO_PI / 8
        val r = 1f + 0.12f * hash(sd, i)
        _hx(i) = x + cosf(th) * (9f * s * r + e); _hy(i) = y + 1.2f * s + sinf(th) * (3.8f * s * r + e * 0.7f)
        i += 1
      }
      if (pass == 0) sb.fillFan(x, y + 1.2f * s, _hx, _hy, 8, EARTH(INK), EARTH(INK + 1), EARTH(INK + 2), 0.92f * a)
      else sb.fillFanGradient(x - 2f * s, y - 0.4f * s, _hx, _hy, 8, EARTH(LIGHT), EARTH(LIGHT + 1), EARTH(LIGHT + 2), a,
        EARTH(SHADE), EARTH(SHADE + 1), EARTH(SHADE + 2), a)
      pass += 1
    }
    sb.fillOval(x, y + 0.8f * s, 5.2f * s, 1.9f * s, EARTH(INK), EARTH(INK + 1), EARTH(INK + 2), a, 10)
    sb.fillOval(x, y + 1.1f * s, 3.4f * s, 0.9f * s, GREEN(BODY), GREEN(BODY + 1), GREEN(BODY + 2), 0.75f * a, 8)
    if (rise < 0.05f) return
    val h = 15f * s * rise
    val wx = x + lean * h; val wy = y - h
    pass = 0
    while (pass < 2) {
      val ink = pass == 0
      val r = if (ink) BONE(INK) else BONE(BODY); val g = if (ink) BONE(INK + 1) else BONE(BODY + 1)
      val b = if (ink) BONE(INK + 2) else BONE(BODY + 2)
      val e = if (ink) 2.6f * k else 0f
      val al = if (ink) 0.92f * a else a
      sb.strokeLine(x, y + 0.6f * s, wx, wy, 3f * s + e, r, g, b, al)
      sb.fillOval(wx, wy - 0.6f * s, 3.2f * s + e * 0.5f, 2.6f * s + e * 0.5f, r, g, b, al, 7)
      // three fingers and a thumb: at this size a hand of three is a claw, and a fourth stroke was a sixth of the blast
      var f = 0
      while (f < 4) {
        val thumb = f == 3
        val base = if (thumb) -PI * 0.5f - 1.1f else -PI * 0.5f + (f - 1f) * 0.5f * (0.5f + 0.5f * open)
        val l1 = (if (thumb) 4f else 5.8f - Math.abs(f - 1f) * 0.6f) * s * rise
        val l2 = (if (thumb) 3f else 4.8f) * s * rise
        val curl = (0.3f + 0.9f * (1f - open)) * (if (f < 1 || thumb) 1f else if (f == 1) 0.2f else -1f)
        val bx = wx + cosf(base) * 2f * s; val by = wy - 0.6f * s + sinf(base) * 1.6f * s
        _px(0) = bx; _py(0) = by
        _px(1) = bx + cosf(base) * l1; _py(1) = by + sinf(base) * l1
        _px(2) = _px(1) + cosf(base + curl) * l2; _py(2) = _py(1) + sinf(base + curl) * l2
        sb.strokePolylineTapered(_px, _py, 3, 1.7f * s + e * 0.75f, 1.2f * s + e * 0.75f, r, g, b, al, al)
        f += 1
      }
      pass += 1
    }
  }

  // ── The Banshee ────────────────────────────────────────────────────
  /** The Banshee screaming at (x, y), `s` across her face: her white hair falling round it and blowing out behind it (a
    * ghost's shape, bigger than her face), her face an inked egg lit toward the upper left, hollow eyes under brows drawn
    * down, her mouth opening `open` wide, and the scream ringing off either side of her in arcs. */
  private def bansheeFace(x: Float, y: Float, s: Float, open: Float, a: Float): Unit = {
    if (a <= 0.02f || s < 2f) return
    ghost(x, y - s * 0.1f, s * 1.3f, sinf(MS * 0.006f) * 0.45f, HAIR, a, eyes = false)
    // strands drawn down her hair either side of her face
    var j = 0
    while (j < 2) {
      val side = if (j == 0) -1f else 1f
      _px(0) = x + side * s * 0.85f; _py(0) = y - s * 0.55f
      _px(1) = x + side * s * 1.02f; _py(1) = y + s * 0.3f
      _px(2) = x + side * s * 0.92f + sinf(MS * 0.006f) * s * 0.35f; _py(2) = y + s * 1.15f
      sb.strokePolylineTapered(_px, _py, 3, Math.max(1f, s * 0.1f), 0.5f, HAIR(SHADE), HAIR(SHADE + 1), HAIR(SHADE + 2), 0.9f * a, 0.3f * a)
      j += 1
    }
    // her face
    sb.fillOval(x, y + s * 0.08f, s * 0.8f + 1.6f * k, s + 1.6f * k, WAIL(INK), WAIL(INK + 1), WAIL(INK + 2), 0.95f * a, 16)
    sb.fillOval(x, y + s * 0.08f, s * 0.8f, s, WAIL(BODY), WAIL(BODY + 1), WAIL(BODY + 2), a, 16)
    sb.fillOval(x - s * 0.24f, y - s * 0.4f, s * 0.36f, s * 0.26f, WAIL(LIGHT), WAIL(LIGHT + 1), WAIL(LIGHT + 2), a, 8)
    // hollow eyes under brows drawn down toward the middle, her scream
    sb.fillOval(x - s * 0.32f, y + s * 0.02f, s * 0.17f, s * 0.27f, WAIL(INK), WAIL(INK + 1), WAIL(INK + 2), a, 8)
    sb.fillOval(x + s * 0.32f, y + s * 0.02f, s * 0.17f, s * 0.27f, WAIL(INK), WAIL(INK + 1), WAIL(INK + 2), a, 8)
    sb.strokeLine(x - s * 0.56f, y - s * 0.36f, x - s * 0.12f, y - s * 0.24f, s * 0.11f, WAIL(INK), WAIL(INK + 1), WAIL(INK + 2), a)
    sb.strokeLine(x + s * 0.56f, y - s * 0.36f, x + s * 0.12f, y - s * 0.24f, s * 0.11f, WAIL(INK), WAIL(INK + 1), WAIL(INK + 2), a)
    val mh = s * (0.12f + 0.4f * open); val mw = s * (0.15f + 0.1f * open)
    sb.fillOval(x, y + s * 0.44f + mh * 0.5f, mw, mh, WAIL(INK), WAIL(INK + 1), WAIL(INK + 2), a, 12)
    if (open > 0.3f) sb.fillOval(x, y + s * 0.44f + mh * 0.78f, mw * 0.55f, mh * 0.32f, WAIL(SHADE), WAIL(SHADE + 1),
      WAIL(SHADE + 2), a, 8)
    // the scream ringing off her either side: an inked arc a side, going out and fading as it goes
    if (open > 0.2f) {
      val ph = (MS * 0.004f) % 1f
      j = 0
      while (j < 2) {
        val side = if (j == 0) -1f else 1f
        val ox = x + side * s * (1.5f + 0.4f * ph); val oy = y + s * 0.1f
        val rr = s * (0.5f + 0.2f * ph)
        _px(0) = ox - side * rr * 0.3f; _py(0) = oy - rr
        _px(1) = ox; _py(1) = oy
        _px(2) = ox - side * rr * 0.3f; _py(2) = oy + rr
        val aa = a * (1f - ph)
        sb.strokePolylineTapered(_px, _py, 3, s * 0.2f + 2.4f * k, s * 0.2f + 2.4f * k, WAIL(INK), WAIL(INK + 1), WAIL(INK + 2), 0.9f * aa, 0.9f * aa)
        sb.strokePolylineTapered(_px, _py, 3, s * 0.2f, s * 0.2f, WAIL(LIGHT), WAIL(LIGHT + 1), WAIL(LIGHT + 2), aa, aa)
        j += 1
      }
    }
  }

  // ── Shadow ─────────────────────────────────────────────────────────
  /** A tendril of shadow lashing out over the ground from (x0, y0) along screen angle `ang`, `len` long when `grow` is
    * 1, its tip whipping `curl` radians: inked, violet, its edge lit magenta, drawn to a point. */
  private def lash(x0: Float, y0: Float, ang0: Float, len: Float, grow: Float, curl: Float, w0: Float, a: Float): Unit = {
    if (grow <= 0.02f || a <= 0.02f) return
    val n = 7
    var ang = ang0
    var x = x0; var y = y0
    val step = len * grow / (n - 1)
    var i = 0
    while (i < n) {
      val u = i.toFloat / (n - 1)
      _px(i) = x; _py(i) = y
      _pw(i) = w0 * (1f - 0.9f * u) + 2.6f * k
      _pa(i) = 0.95f * a
      ang += curl * (0.3f + 1.4f * u) / (n - 1)
      x += cosf(ang) * step; y += sinf(ang) * step * (H / W) * 1.4f
      i += 1
    }
    sb.strokePolylineVar(_px, _py, _pw, _pa, n, VOID(INK), VOID(INK + 1), VOID(INK + 2))
    i = 0
    while (i < n) { _pw(i) -= 2.6f * k; _pa(i) = a; i += 1 }
    sb.strokePolylineVarShaded(_px, _py, _pw, _pa, n, VOID(SHADE), VOID(SHADE + 1), VOID(SHADE + 2),
      VOID(BODY), VOID(BODY + 1), VOID(BODY + 2))
    i = 0
    while (i < n) { _pw(i) *= 0.26f; i += 1 }
    sb.strokePolylineVar(_px, _py, _pw, _pa, n, VOID(LIGHT), VOID(LIGHT + 1), VOID(LIGHT + 2))
  }

  // ── Fenrir ─────────────────────────────────────────────────────────
  private val _sx = new Array[Float](12)
  private val _sy = new Array[Float](12)
  // A slash's bow and half-width at its five stations: sin(πu), and that to the 0.7
  private val SL_BOW = Array(0f, Math.sin(Math.PI / 4).toFloat, 1f, Math.sin(Math.PI / 4).toFloat, 0f)
  private val SL_W = Array(0f, Math.pow(Math.sin(Math.PI / 4), 0.7).toFloat, 1f, Math.pow(Math.sin(Math.PI / 4), 0.7).toFloat, 0f)

  /** A slash torn across the ground from (x0, y0) to (x1, y1), bowed `bow` of its length aside, `w` units across at its
    * middle and drawn to a point at both ends: inked, `p`'s BODY along its leading edge going to its SHADE (white-hot
    * or pink along it, on sand it was a rasher of bacon). */
  private def slash(x0: Float, y0: Float, x1: Float, y1: Float, w: Float, bow: Float, p: Array[Float], a: Float): Unit = {
    if (a <= 0.02f) return
    val dx = x1 - x0; val dy = y1 - y0
    val l = Math.max(0.01f, Math.sqrt(dx * dx + dy * dy).toFloat)
    val nx = -dy / l; val ny = dx / l
    val m = 4
    val n = 2 * (m + 1)
    var pass = 0
    while (pass < 2) {
      val e = if (pass == 0) 1.4f * k else 0f
      var i = 0
      while (i <= m) {
        val u = i.toFloat / m
        val sw = SL_BOW(i)
        val bx = x0 + dx * u + nx * bow * l * sw; val by = y0 + dy * u + ny * bow * l * sw
        val hw = w * 0.5f * SL_W(i) + e
        val ex = if (pass == 0 && (i == 0 || i == m)) dx / l * e * (if (i == 0) -1f else 1f) else 0f
        val ey = if (pass == 0 && (i == 0 || i == m)) dy / l * e * (if (i == 0) -1f else 1f) else 0f
        _sx(i) = bx + nx * hw + ex; _sy(i) = by + ny * hw + ey
        _sx(n - 1 - i) = bx - nx * hw * 0.7f + ex; _sy(n - 1 - i) = by - ny * hw * 0.7f + ey
        i += 1
      }
      if (pass == 0) sb.fillRibbon(_sx, _sy, n, p(INK), p(INK + 1), p(INK + 2), 0.92f * a)
      else sb.fillRibbonGradient(_sx, _sy, n, p(BODY), p(BODY + 1), p(BODY + 2), a, p(SHADE), p(SHADE + 1), p(SHADE + 2), a)
      pass += 1
    }
  }

  private[blasts] def dark(st: Int): Unit = {
    (st: @scala.annotation.switch) match {
      case S_SOUL_HARVEST =>
        // The Necromancer's harvest: a green sigil round all it caught, souls rising out of the ground inside it and
        // streaming in to her, her green fire flaring up as they come
        soot(0.5f, 10, 0.03f, 0.08f, 0.05f, 0.5f, out = 0.75f, sd = 1400)
        val ga = life(T, 0.06f, 0.72f)
        sigil(0.93f * popBack(seg(T, 0f, 0.1f)), -T * 0.5f + hash(seed, 1401) * 0.5f, 6f * k, 12, GREEN, ga)
        val cl = seg(T, 0.28f, 0.86f)
        if (cl > 0f && cl < 1f) ring(0.93f - 0.8f * cl * cl, 4.2f * k * (1f - 0.4f * cl), 1.5f * k, GREEN, 0.9f * (1f - smooth(seg(cl, 0.7f, 1f))))
        val n = Math.max(5, (8 * det + 0.5f).toInt)
        val tx = cx; val ty = cy - 22f * k
        var i = 0
        while (i < n) {
          val th = (i + 0.5f * hash(seed, 1410 + i)) * TWO_PI / n
          val rr = 0.32f + 0.58f * h01(seed, 1420 + i)
          val bx = gx(cosf(th), rr); val by = gy(sinf(th), rr)
          val s1 = 0.03f + 0.12f * h01(seed, 1430 + i)
          val up = easeOut3(seg(T, s1, s1 + 0.16f))
          val s2 = 0.34f + 0.14f * h01(seed, 1440 + i)
          val in = seg(T, s2, s2 + 0.32f)
          // where it rises: a pop of grave-light lying on the ground
          if (layer == GROUND) {
            val pu = seg(T, s1, s1 + 0.12f)
            if (pu > 0f && pu < 1f) Matter.burstG(bx, by, 9f * k * popBack(Math.min(1f, pu * 3f)), H / W, 7, 0.45f, i * 0.7f,
              seed + 1450 + i, 1.6f * k, GREEN, 1f - smooth(seg(pu, 0.5f, 1f)))
          } else if (up > 0f && in < 1f) {
            val q = in * in
            // up out of the ground and over the heads round it, then in to her
            val sx0 = bx; val sy0 = by - 40f * k * up + sinf(MS * 0.01f + i) * 2f * k * (1f - in)
            val sw = sinf(in * PI) * 0.3f
            val x = mix(sx0, tx, q) + (ty - sy0) * sw * 0.3f
            val y = mix(sy0, ty, q) - (tx - sx0) * sw * 0.15f
            // its hem trailing back from where it is drawn in to
            val sway = if (in > 0.01f) Math.max(-1f, Math.min(1f, (x - tx) / (W * 0.3f))) * Math.min(1f, in * 4f) else 0f
            ghost(x, y, 4.8f * k * (1f - 0.45f * q), sway, SOUL, Math.min(1f, up * 2f) * (1f - smooth(seg(in, 0.8f, 1f))))
          }
          i += 1
        }
        popFlat(0f, 0.14f, 0.3f, 9, GREEN, 1402)
        if (layer != AIR) return
        // her green fire flaring up where they come to her, beating as each arrives
        val fp = seg(T, 0.44f, 0.96f)
        if (fp > 0f && fp < 1f) {
          val beat = 0.82f + 0.18f * Math.abs(sinf(fp * PI * 4f))
          Matter.burstG(tx, ty, 15f * k * popBack(Math.min(1f, fp * 5f)) * beat * (1f - 0.4f * smooth(seg(fp, 0.6f, 1f))), 1f, 9, 0.5f,
            fp * 2f, seed + 1460, 2f * k, GREEN, 1f - smooth(seg(fp, 0.7f, 1f)))
        }

      case S_RAISE_DEAD =>
        // The Necromancer's raised dead: grave-light bursting out of the ground, hands clawing up out of their graves and
        // closing on whatever is there, clods and bones flung, the souls of the dead rising out of them
        soot(0.55f, 9, 0.06f, 0.05f, 0.03f, 0.55f, out = 0.7f, sd = 1500)
        popFlat(0f, 0.2f, 0.45f, 10, GREEN, 1501)
        shock(0f, 0.42f, 6f, GREEN)
        val n = 5
        var i = 0
        while (i < n) {
          // where they stand: the old blast's spots, by its own hashes
          val th = (i + 0.4f * hash(seed, 1500 + i)) * TWO_PI / n
          val rr = 0.32f + 0.45f * h01(seed, 1510 + i)
          _ux(i) = gx(cosf(th), rr); _ordY(i) = gy(sinf(th), rr)
          i += 1
        }
        sortFarToNear(n)
        var j = 0
        while (j < n) {
          val i2 = _ord(j)
          val y = _ordY(i2)
          if (mine(y)) {
            val start = 0.03f + 0.08f * h01(seed, 1520 + i2)
            val rise = easeOut3(seg(T, start, start + 0.14f)) * (1f - smooth(seg(T, 0.72f, 0.95f)))
            val open = 1f - 0.85f * smooth(seg(T, 0.3f, 0.5f))
            deadHand(_ux(i2), y, rise, hash(seed, 1530 + i2) * 0.25f, open, Math.min(1f, rise * 4f + 0.001f) *
              (1f - smooth(seg(T, 0.85f, 1f))), 1.05f * k, seed + 1540 + i2)
          }
          j += 1
        }
        // the souls of the dead it raised rising up out of the two graves furthest back (the ground layer's: whoever stands
        // in front of them is drawn over them)
        i = 0
        while (i < 2) {
          val u = seg(T, 0.12f + 0.14f * i, 0.62f + 0.14f * i)
          val i2 = _ord(i)
          if (u > 0f && u < 1f && layer == GROUND && behind(_ordY(i2)))
            ghost(_ux(i2) + sinf(u * 8f + i) * 2.5f * k, _ordY(i2) - (16f + 34f * easeOut(u)) * k,
              4.2f * k * popBack(Math.min(1f, u * 5f)), sinf(u * 8f + i) * 0.4f, SOUL, 1f - smooth(seg(u, 0.55f, 1f)))
          i += 1
        }
        if (layer != AIR) return
        chunks(K_CHIP, 5, 0f, 0.62f, 0.8f, 30f, 2.4f, EARTH, 1550, shadow = false)
        bones(2, 0f, 0.72f, 0.75f, 44f, 7f, 1560)

      case S_BONES =>
        // The Skeleton King's bone bursting: a pop of bone and corpse-light, bones flung out and bouncing, his skull
        // hopping out of it, dust rolling
        popFlat(0f, 0.16f, 0.42f, 9, CORPSE, 1600)
        shock(0f, 0.4f, 6f, CORPSE)
        Matter.dust(3, 0.03f, 0.85f, 0.2f, 0.9f, 10f, BONE_DUST, 0.8f, 1610)
        if (layer != AIR) return
        flashStar(0.1f, 0.34f, 9, CORPSE, lift = 0.2f)
        bones(6, 0f, 0.85f, 0.92f, 40f, 9.5f, 1620)
        // the skull: up out of it, turning, down, a hop, and still
        val u = seg(T, 0.02f, 0.92f)
        if (u > 0f && u < 1f) {
          val th = 4.2f + hash(seed, 1630) * 0.8f
          val land = 0.42f; val hop = 0.62f
          val rho = 0.05f + 0.4f * (if (u < land) easeOut(u / land) * 0.8f else 0.8f + 0.2f * easeOut(Math.min(1f, (u - land) / (hop - land))))
          val z = (if (u < land) { val v = u / land; 4f * v * (1f - v) * 40f } else if (u < hop) { val v = (u - land) / (hop - land); 4f * v * (1f - v) * 9f } else 0f) * k
          val x = gx(cosf(th), rho); val y = gy(sinf(th), rho)
          val a = 1f - smooth(seg(u, 0.8f, 1f))
          if (z > 2f) sb.fillOval(x, y, 6f * k, 2.2f * k, 0f, 0f, 0f, 0.22f * a, 10)
          skull(x, y - z - 7f * k, 6.2f * k * popBack(Math.min(1f, u * 6f)), Math.abs(cosf(Math.min(u, hop) * 10f)), a)
        }

      case S_ECHO =>
        // The Banshee's echo: her tear splashing, rings of sound echoing out one after another, fainter each time, her
        // tears flung, and a little ghost wailing up out of it
        Matter.splatPop(0.16f, 0.38f, 6, TEAR)
        shock(0f, 0.4f, 5f, TEAR)
        var e = 0
        while (e < 3) {
          val t0 = 0.18f * e
          val u = seg(T, t0, t0 + 0.48f)
          if (u > 0f && u < 1f) {
            val q = 0.15f + 0.85f * easeOut(u)
            val a = (1f - 0.3f * e) * Math.min(1f, u * 8f) * (1f - smooth(seg(u, 0.55f, 1f)))
            val rot = hash(seed, 1640 + e) * PI + u * 0.5f
            var j = 0
            while (j < 3) {
              ringArc(q, 6.5f * k * (1f - 0.45f * u) * (1f - 0.2f * e), 1.6f * k, rot + j * TWO_PI / 3, TWO_PI / 3 * 0.68f, 6, TEAR, a)
              j += 1
            }
          }
          e += 1
        }
        Matter.drops(5, 0f, 0.62f, 0.8f, 20f, 1.8f, TEAR, 1650, tailK = 0.9f)
        if (layer != AIR) return
        val gp = seg(T, 0.04f, 0.75f)
        if (gp > 0f && gp < 1f)
          ghost(cx + sinf(gp * 7f) * 3f * k, cy - (18f + 40f * easeOut(gp)) * k, 6.4f * k * popBack(Math.min(1f, gp * 5f)),
            sinf(gp * 7f + 1f) * 0.5f, TEAR, 1f - smooth(seg(gp, 0.6f, 1f)), mouth = 0.4f + 0.6f * smooth(seg(gp, 0.1f, 0.4f)))

      case S_WAIL =>
        // The Banshee's wail: her own face screaming up over waving rings of sound, ghosts flung out on them
        var i = 0
        while (i < 4) {
          val start = 0.15f * i
          val u = seg(T, start, start + 0.55f)
          if (u > 0f && u < 1f)
            shapedRing(0.08f + 0.92f * easeOut(u), 6.4f * k * (1f - 0.45f * u), 1.6f * k, 0.03f, 5, MS * 0.012f + i * 1.3f,
              zig = false, WAIL, 1f - smooth(seg(u, 0.5f, 1f)))
          i += 1
        }
        popFlat(0f, 0.2f, 0.32f, 10, WAIL, 1700)
        if (layer != AIR) return
        val fp = seg(T, 0f, 0.82f)
        if (fp < 1f)
          bansheeFace(cx, cy - (66f + 14f * easeOut(fp)) * k, 13f * k * popBack(Math.min(1f, fp * 5f)), smooth(seg(fp, 0.04f, 0.3f)),
            1f - smooth(seg(fp, 0.65f, 1f)))
        i = 0
        while (i < 6) {
          val th = (i + 0.5f * hash(seed, 1710 + i)) * TWO_PI / 6
          val p = seg(T, 0.06f + 0.03f * (i & 3), 0.8f)
          if (p > 0f && p < 1f) {
            val rr = 0.12f + 0.8f * easeOut(p)
            ghost(gx(cosf(th), rr), gy(sinf(th), rr) - (12f + 16f * p) * k, 4.2f * k, -cosf(th) * 0.8f, WAIL,
              Math.min(1f, p * 6f) * (1f - smooth(seg(p, 0.6f, 1f))), mouth = 0.8f)
          }
          i += 1
        }

      case S_FRENZY =>
        // Fenrir savaging everything round him: slashes torn across the ground all round, three at a time, blood flung
        // off them and drawn up to him
        shock(0f, 0.42f, 7f, BLOOD)
        soot(0.45f, 8, 0.25f, 0.02f, 0.04f, 0.45f, out = 0.6f, sd = 1800)
        if (layer == GROUND) {
          var i = 0
          while (i < 5) {
            val th = (i + 0.4f * hash(seed, 1810 + i)) * TWO_PI / 5
            val t0 = 0.01f + 0.03f * i
            val grow = easeOut3(seg(T, t0, t0 + 0.07f))
            val a = 1f - smooth(seg(T, 0.6f, 0.95f))
            if (grow > 0.02f && a > 0.01f) {
              val c = cosf(th); val s = sinf(th)
              // the slash runs across its ray, three claws side by side along it
              val sa = th + 1.15f
              val ux = cosf(sa) * W; val uy = sinf(sa) * H
              val ul = Math.max(0.01f, Math.sqrt(ux * ux + uy * uy).toFloat)
              val dx = ux / ul; val dy = uy / ul
              val l = 40f * k * grow
              var j = -1
              while (j <= 1) {
                val px = gx(c, 0.56f + 0.1f * j); val py = gy(s, 0.56f + 0.1f * j)
                val lj = l * (if (j == 0) 1f else 0.82f)
                slash(px - dx * lj * 0.5f, py - dy * lj * 0.5f, px + dx * lj * 0.5f, py + dy * lj * 0.5f, 6.4f * k, 0.12f, BLOOD, a)
                j += 1
              }
            }
            i += 1
          }
        }
        Matter.drops(8, 0f, 0.7f, 0.95f, 46f, 2f, BLOOD_DROP, 1820, tailK = 0.7f)
        if (layer != AIR) return
        val bp = seg(T, 0f, 0.18f)
        if (bp < 1f) burstP(cx, cy - H * 0.3f, W * 0.12f * popBack(Math.min(1f, bp * 3.5f)), 0.86f, 9, 0.5f, hash(seed, 1830) * 0.5f,
          seed + 1830, 2.2f * k, BLOOD, 1f - smooth(seg(bp, 0.6f, 1f)))
        // the life drained, drawn up to him in drops
        var i = 0
        while (i < 7) {
          val u = seg(T, 0.3f + 0.05f * (i % 4), 0.72f + 0.05f * (i % 4))
          if (u > 0f && u < 1f) {
            val th = (i + 0.5f) * TWO_PI / 7 + hash(seed, 1840) * 0.5f
            val sx0 = gx(cosf(th), 0.8f); val sy0 = gy(sinf(th), 0.8f)
            val tx = cx; val ty = cy - 26f * k
            val q = u * u
            val x = mix(sx0, tx, q); val y = mix(sy0, ty, q) - sinf(u * PI) * 40f * k
            val dx = tx - sx0; val dy = ty - sy0
            val dl = Math.max(0.01f, Math.sqrt(dx * dx + dy * dy).toFloat)
            Matter.teardrop(x, y, dx / dl, dy / dl, 2.2f * k * (1f - 0.4f * q), 1.8f, BLOOD_DROP, 1f - smooth(seg(u, 0.75f, 1f)))
          }
          i += 1
        }

      case _ => // S_SHADOW_BURST
        // The Shadowfiend's burst: a pool of void opening, eyes opening in it, tendrils of shadow lashing out over the
        // ground, a magenta ring racing out, its smoke rising
        val grow = popBack(seg(T, 0f, 0.12f))
        Matter.splat(0.42f, grow, 1900, POOL, 1f - smooth(seg(T, 0.6f, 0.92f)), drops = 5)
        shock(0f, 0.45f, 9f, VOID)
        if (layer == GROUND) {
          var i = 0
          while (i < 8) {
            val th = (i + 0.4f * hash(seed, 1910 + i)) * TWO_PI / 8
            val c = cosf(th); val s = sinf(th)
            val ang = Math.atan2(s * H, c * W).toFloat
            val len = Math.sqrt(c * W * c * W + s * H * s * H).toFloat * (0.62f + 0.22f * h01(seed, 1920 + i))
            val gr = easeOut3(seg(T, 0.02f + 0.015f * i, 0.16f + 0.015f * i)) * (1f - smooth(seg(T, 0.5f + 0.1f * h01(seed, 1930 + i), 0.9f)))
            lash(gx(c, 0.3f * grow), gy(s, 0.3f * grow), ang, len * 0.84f, gr, sinf(MS * 0.011f + i * 1.7f) * 1.2f, 7f * k, 1f)
            i += 1
          }
          // eyes opening in the pool, blinking, shutting as it goes
          var e = 0
          while (e < 3) {
            val ex = cx + (e - 1) * W * 0.16f + hash(seed, 1940 + e) * W * 0.04f
            val ey = cy + (if (e == 1) -H * 0.08f else H * 0.06f)
            val op = smooth(seg(T, 0.08f + 0.05f * e, 0.2f + 0.05f * e)) * (1f - smooth(seg(T, 0.55f + 0.04f * e, 0.68f + 0.04f * e)))
            val blink = { val b = (MS * 0.004f + e * 1.7f) % 3.2f; if (b < 0.18f) 1f - sinf(b / 0.18f * PI) else 1f }
            eye(ex, ey, (if (e == 1) 7.5f else 5.6f) * k, op * blink, sinf(MS * 0.003f + e) * 0.6f, FIEND_EYE,
              Math.min(1f, op * 4f + 0.001f) * grow)
            e += 1
          }
        }
        if (layer != AIR) return
        flashStar(0.07f, 0.3f, 8, VOID, lift = 0.1f)
        sparks(10, 0f, 0.42f, 0.9f, 22f, 10f, 2.4f, VOID_SPARK, 1950)
        smoke(5, 0.1f, 0.95f, 0.32f, 56f, 8f, 14f, VOID_SMOKE, 0.9f, 1960, out = 0.08f, lift = 10f)
    }
  }
}
