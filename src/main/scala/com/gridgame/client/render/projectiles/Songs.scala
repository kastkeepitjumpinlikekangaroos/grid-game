package com.gridgame.client.render.projectiles

import com.gridgame.common.model.Projectile
import com.gridgame.client.gl.ShapeBatch
import ProjectileKit._
import Glyphs._

/**
 * Sound, drawn as whoever made it: the Bard's golden quaver dancing down a ribbon of stave and his lullaby
 * drifting under a crescent moon, snoring; the Musician's hot-pink chord thumping over the waveform it
 * leaves, and his snare drum with a hypnotic spiral for a head (his Hypnotic Melody); the Sphinx's riddle
 * as the Eye of Horus, and its charm as a golden question mark banded like its headdress; the Harpy's
 * screech as a razor feather torn out of a shriek; the Banshee's keening as her own face screaming, her
 * hair streaming behind it. The sonic ones were once all the same lilac crescent, with ripples behind it,
 * and the two charms the Enchantress's heart.
 *
 * Notes, the eye, the mark and the face are glyphs: they stand up facing the camera (they fly, over walls,
 * with a shadow beneath) rather than lying in the ground plane, and are drawn in a frame of their own
 * (`Glyphs.frame`) so they can dance and turn. Since the sprite quality pass (2026-12-09) each is inked by a
 * fattened copy of itself filled behind it, its colour in flat tones lit from the upper left with a hard
 * shine, its sound the cartoon way (bold inked arcs, a sleeper's Zs), and nothing soft under it.
 */
private[render] object Songs {
  // Scratch for the lines behind a glyph
  private val _lx = new Array[Float](24)
  private val _ly = new Array[Float](24)

  // ── Notes ──
  // A glyph unit is a note head's half-width. The quaver's head sits low left, its stem rises
  // from the head's right edge and its flag curls off the top; the beamed pair is two of them a
  // little apart, the second a step higher, stems joined by a beam.
  private final val HEAD_TILT = -0.38f
  private val FLAG_X = Array(0.30f, 0.95f, 1.25f, 0.95f)
  private val FLAG_Y = Array(-2.1f, -1.55f, -0.85f, -0.2f)

  // The head's tilt, worked out once: a head is ten points of the unit circle turned by it
  private final val HEAD_C = Math.cos(HEAD_TILT).toFloat
  private final val HEAD_S = Math.sin(HEAD_TILT).toFloat

  /** A note head `rx` by `ry` round (hx, hy) of the frame, tilted, as ten points in _gx/_gy (convex). */
  private def headPts(hx: Float, hy: Float, rx: Float, ry: Float): Int = {
    var i = 0
    while (i < 10) {
      val ex = unitC(10, i) * rx; val ey = unitS(10, i) * ry
      val lx = hx + ex * HEAD_C - ey * HEAD_S; val ly = hy + ex * HEAD_S + ey * HEAD_C
      _gx(i) = fx(lx, ly); _gy(i) = fy(lx, ly)
      i += 1
    }
    10
  }

  @inline private def headX(beamed: Boolean, h: Int): Float = if (!beamed) -0.55f else if (h == 0) -1.3f else 1.1f
  @inline private def headY(beamed: Boolean, h: Int): Float = if (!beamed) 1.35f else if (h == 0) 1.45f else 1.05f
  @inline private def stemTop(beamed: Boolean, h: Int): Float = if (!beamed) -2.1f else if (h == 0) -1.9f else -2.3f

  /**
   * A note in the current frame: a quaver, or with `beamed` two of them joined by a beam. `pass` 0 is its
   * ink (every part fattened by `e` glyph units), 1 its body (the heads glossy: `lit` toward the light,
   * (r, g, b), `deep` at their rims), 2 the shine on its heads.
   */
  private def noteGlyph(sb: ShapeBatch, beamed: Boolean, pass: Int, e: Float, r: Float, g: Float, b: Float,
                        lr: Float, lg: Float, lb: Float, dr: Float, dg: Float, db: Float, a: Float): Unit = {
    if (a <= 0.01f) return
    val heads = if (beamed) 2 else 1
    var h = 0
    while (h < heads) {
      val hx = headX(beamed, h); val hy = headY(beamed, h)
      val stemX = hx + 0.84f
      (pass: @scala.annotation.switch) match {
        case 0 =>
          val n = headPts(hx, hy, 1f + e, 0.72f + e)
          sb.fillPolygon(_gx, _gy, n, r, g, b, a)
          gLine(sb, stemX, hy - 0.1f + e, stemX, stemTop(beamed, h) - e, 0.34f + e * 2f, r, g, b, a)
        case 1 =>
          val n = headPts(hx, hy, 1f, 0.72f)
          sb.fillFanShaded(fx(hx - 0.3f, hy - 0.24f), fy(hx - 0.3f, hy - 0.24f), _gx, _gy, n, 0.5f, lr, lg, lb, a,
            r, g, b, a, dr, dg, db, a)
          gLine(sb, stemX, hy - 0.1f, stemX, stemTop(beamed, h), 0.34f, r, g, b, a)
        case _ =>
          gDot(sb, hx - 0.4f, hy - 0.3f, 0.34f, 0.18f, 1f, 1f, 1f, 0.92f * a, 6)
      }
      h += 1
    }
    if (pass == 2) return
    if (beamed) {
      // The beam, a parallelogram across the tops of the stems
      val f = if (pass == 0) e else 0f
      _lx(0) = -0.63f - f; _ly(0) = -2.06f - f
      _lx(1) = 2.11f + f; _ly(1) = -2.5f - f
      _lx(2) = 2.11f + f; _ly(2) = -1.76f + f
      _lx(3) = -0.63f - f; _ly(3) = -1.32f + f
      var i = 0
      while (i < 4) { _gx(i) = fx(_lx(i), _ly(i)); _gy(i) = fy(_lx(i), _ly(i)); i += 1 }
      sb.fillPolygon(_gx, _gy, 4, r, g, b, a)
    } else {
      var i = 0
      while (i < 4) { _pvX(i) = fx(FLAG_X(i), FLAG_Y(i)); _pvY(i) = fy(FLAG_X(i), FLAG_Y(i)); i += 1 }
      val f = if (pass == 0) e * 2f else 0f
      sb.strokePolylineTapered(_pvX, _pvY, 4, (0.66f + f) * _fk, (0.22f + f) * _fk, r, g, b, a, a)
    }
  }

  /** A whole note — ink, glossy body, shine — at (cx, cy), `k` virtual units to a glyph unit, inked `inkPx`. */
  private def note(sb: ShapeBatch, cx: Float, cy: Float, rot: Float, k: Float, beamed: Boolean,
                   r: Float, g: Float, b: Float, ir: Float, ig: Float, ib: Float, inkPx: Float, shine: Boolean, a: Float): Unit = {
    frame(cx, cy, rot, k)
    noteGlyph(sb, beamed, 0, inkPx / k, ir, ig, ib, 0f, 0f, 0f, 0f, 0f, 0f, 0.95f * a)
    noteGlyph(sb, beamed, 1, 0f, r, g, b, mix(r, 1f, 0.55f), mix(g, 1f, 0.55f), mix(b, 1f, 0.55f),
      r * 0.7f, g * 0.7f, b * 0.7f, a)
    if (shine) noteGlyph(sb, beamed, 2, 0f, 1f, 1f, 1f, 0f, 0f, 0f, 0f, 0f, 0f, a)
  }

  /** The stave streaming back from (sx, sy) into _lx/_ly: `n` stations, `len` long, rippling `amp` as `phase`
    * runs, more the further from the note. */
  private def stave(sx: Float, sy: Float, ndx: Float, ndy: Float, n: Int, len: Float, amp: Float, phase: Double,
                    waves: Float): Unit = {
    val px = -ndy; val py = ndx
    var i = 0
    while (i < n) {
      val t = i / (n - 1f)
      val c = Math.sin(phase - t * waves).toFloat * amp * t * (2f - t)
      _lx(i) = sx - ndx * len * t + px * c
      _ly(i) = sy - ndy * len * t + py * c
      i += 1
    }
  }

  /** Lines along the stave in _lx/_ly, `gap` apart and closing up as they go: `lines` of them. */
  private def staveLines(sb: ShapeBatch, n: Int, ndx: Float, ndy: Float, lines: Int, gap: Float, w: Float,
                         r: Float, g: Float, b: Float, a: Float): Unit = {
    val px = -ndy; val py = ndx
    var line = 0
    while (line < lines) {
      val o = line - (lines - 1) * 0.5f
      var i = 0
      while (i < n) {
        val t = i / (n - 1f)
        val off = o * gap * (1f - 0.4f * t)
        _gx(i) = _lx(i) + px * off; _gy(i) = _ly(i) + py * off
        i += 1
      }
      sb.strokePolylineTapered(_gx, _gy, n, w, w * 0.5f, r, g, b, a, 0.08f * a)
      line += 1
    }
  }

  // The Bard's: gold, inked in his tunic's purple
  private final val BD_IR = 0.22f; private final val BD_IG = 0.06f; private final val BD_IB = 0.32f

  /**
   * The Bard's song: a golden quaver, glossy and inked, dancing along a ribbon of stave — the five lines
   * streaming back from the note on a lilac band, rippling as the tune runs down them, a note or two riding
   * them and falling behind — and a pair of glints twinkling round it.
   */
  private[projectiles] def drawLuteNote(proj: Projectile, sx: Float, sy: Float, sb: ShapeBatch, tick: Int): Unit = {
    val phase = (tick + proj.id * 37) * 0.35
    computeAllDynamics(proj, 0.78f, 0.58f, 0.97f, phase)
    val a = dynAlpha
    val ds = Math.min(dynScale, 1.3f)
    screenDir(proj)
    val ndx = _sdx; val ndy = _sdy
    val px = -ndy; val py = ndx

    // The stave: a lilac band with its five lines
    val n = 9
    stave(sx, sy + 3f * ds, ndx, ndy, n, 76f * ds, 6.5f * ds, phase * 1.15, 6.2f)
    var i = 0
    while (i < n) {
      val t = i / (n - 1f)
      _pvW(i) = (15f - 5f * t) * ds; _pvA(i) = 0.66f * a * (1f - t)
      i += 1
    }
    sb.strokePolylineVar(_lx, _ly, _pvW, _pvA, n, 0.76f, 0.58f, 1f)
    staveLines(sb, n, ndx, ndy, 5, 2.9f * ds, 1.8f * ds, 0.3f, 0.08f, 0.46f, 0.95f * a)

    // Notes riding the stave, falling behind as the tune runs on
    var k = 0
    while (k < 2) {
      val t = 0.2f + 0.7f * ((tick * 0.011 + k * 0.5 + proj.id * 0.31) % 1.0).toFloat
      val at = t * (n - 1)
      val j = Math.min(n - 2, at.toInt); val f = at - j
      val lx = mix(_lx(j), _lx(j + 1), f); val ly = mix(_ly(j), _ly(j + 1), f)
      val off = (if (k == 0) 1.3f else -1.3f) * 2.6f * ds
      val fade = Math.min(1f, (1f - t) * 3f) * Math.min(1f, (t - 0.2f) * 12f)
      note(sb, lx + px * off, ly + py * off - 5f * ds, 0.1f * Math.sin(phase + k).toFloat, 3f * ds,
        beamed = false, 1f, 0.84f, 0.36f, BD_IR, BD_IG, BD_IB, 1.4f, shine = false, 0.95f * a * fade)
      k += 1
    }

    // The note itself, rocking to the tune
    val bob = Math.sin(phase * 0.9).toFloat * 1.6f * ds
    note(sb, sx + 1f * ds, sy - 1f * ds + bob, 0.22f * Math.sin(phase * 0.55).toFloat, 8.4f * ds,
      beamed = false, 1f, 0.78f, 0.2f, BD_IR, BD_IG, BD_IB, 2.2f, shine = true, a)
    var s = 0
    while (s < 2) {
      val t = ((tick * 0.03 + s * 0.5 + proj.id * 0.17) % 1.0).toFloat
      val ang = s * Math.PI + phase * 0.3
      Shafts.glint(sb, sx + Math.cos(ang).toFloat * 17f * ds, sy - 7f * ds + Math.sin(ang).toFloat * 12f * ds,
        7f * ds * Math.sin(t * Math.PI).toFloat, 1f, 0.95f, 0.72f, 0.95f * a)
      s += 1
    }
  }

  // The lullaby's: a pale moon blue inked navy; the moon's gold
  private final val LU_IR = 0.08f; private final val LU_IG = 0.08f; private final val LU_IB = 0.32f
  private final val LU_R = 0.62f; private final val LU_G = 0.76f; private final val LU_B = 1f

  // The moon: a crescent of ten stations either side of its back (which faces the light), from horn to horn, as
  // unit directions and how much of its thickness each has (Glyphs.crescentPts' shape), worked out once
  private final val MOON_N = 10
  private val MOON_C = new Array[Float](MOON_N); private val MOON_S = new Array[Float](MOON_N)
  private val MOON_W = new Array[Float](MOON_N)
  locally {
    val back = Math.atan2(KEY_LIGHT_Y, KEY_LIGHT_X)
    var i = 0
    while (i < MOON_N) {
      val u = -1f + 2f * i / (MOON_N - 1)
      MOON_C(i) = Math.cos(back + u * 1.95).toFloat; MOON_S(i) = Math.sin(back + u * 1.95).toFloat
      MOON_W(i) = Math.max(0.06f, Math.cos(Math.abs(u) * (Math.PI / 2)).toFloat)
      i += 1
    }
  }

  /** The moon `r` across round (cx, cy), `thick` at its back, turned by (rc, rs), into _gx/_gy as a ribbon. */
  private def moonPts(cx: Float, cy: Float, rc: Float, rs: Float, r: Float, thick: Float): Int = {
    val n = 2 * MOON_N
    var i = 0
    while (i < MOON_N) {
      val c = MOON_C(i) * rc - MOON_S(i) * rs; val sn = MOON_S(i) * rc + MOON_C(i) * rs
      val ri = r - thick * MOON_W(i)
      _gx(i) = cx + c * r; _gy(i) = cy + sn * r
      _gx(n - 1 - i) = cx + c * ri; _gy(n - 1 - i) = cy + sn * ri
      i += 1
    }
    n
  }

  /** A sleeper's Z at (x, y), `s` across, leaning `tilt`: three inked strokes. */
  private def zee(sb: ShapeBatch, x: Float, y: Float, s: Float, tilt: Float, a: Float): Unit = {
    if (a <= 0.02f) return
    val c = Math.cos(tilt).toFloat * s; val sn = Math.sin(tilt).toFloat * s
    // corners (-1, -1), (1, -1), (-1, 1), (1, 1) turned by tilt
    val x0 = x - c + sn; val y0 = y - sn - c
    val x1 = x + c + sn; val y1 = y + sn - c
    val x2 = x - c - sn; val y2 = y - sn + c
    val x3 = x + c - sn; val y3 = y + sn + c
    val w = s * 0.62f
    sb.strokeLine(x0, y0, x1, y1, w + 2.2f, LU_IR, LU_IG, LU_IB, 0.95f * a)
    sb.strokeLine(x1, y1, x2, y2, w + 2.2f, LU_IR, LU_IG, LU_IB, 0.95f * a)
    sb.strokeLine(x2, y2, x3, y3, w + 2.2f, LU_IR, LU_IG, LU_IB, 0.95f * a)
    sb.strokeLine(x0, y0, x1, y1, w, 0.9f, 0.95f, 1f, a)
    sb.strokeLine(x1, y1, x2, y2, w, 0.9f, 0.95f, 1f, a)
    sb.strokeLine(x2, y2, x3, y3, w, 0.9f, 0.95f, 1f, a)
  }

  /**
   * The Bard's lullaby: a slow, drowsy tune — a pale blue quaver drifting and nodding on three wavering lines
   * of stave, a gold crescent moon rocking behind it, Zs rising off it as it snores, a star or two
   * twinkling. Slower in all it does than his song.
   */
  private[projectiles] def drawLullaby(proj: Projectile, sx: Float, sy: Float, sb: ShapeBatch, tick: Int): Unit = {
    val phase = (tick + proj.id * 37) * 0.22
    computeAllDynamics(proj, 0.62f, 0.7f, 1f, phase)
    val a = dynAlpha
    val ds = Math.min(dynScale, 1.3f)
    screenDir(proj)
    val ndx = _sdx; val ndy = _sdy

    // The stave: three lines on a soft band, wavering slowly
    val n = 8
    stave(sx, sy + 3f * ds, ndx, ndy, n, 64f * ds, 7.5f * ds, phase * 1.1, 5f)
    var i = 0
    while (i < n) {
      val t = i / (n - 1f)
      _pvW(i) = (11f - 4f * t) * ds; _pvA(i) = 0.55f * a * (1f - t)
      i += 1
    }
    sb.strokePolylineVar(_lx, _ly, _pvW, _pvA, n, 0.6f, 0.68f, 1f)
    staveLines(sb, n, ndx, ndy, 3, 3.2f * ds, 1.7f * ds, 0.14f, 0.16f, 0.44f, 0.92f * a)

    // The moon, rocking behind it, its back to the light
    Spirits.tailDir(ndx, ndy, 0.9f)
    val mx = sx + Spirits._tdx * 17f * ds; val my = sy + Spirits._tdy * 17f * ds - 2f * ds
    val rock = Math.sin(phase * 0.5).toFloat * 0.22f
    val rc = Math.cos(rock).toFloat; val rs = Math.sin(rock).toFloat
    val mr = 11f * ds
    var m = moonPts(mx, my, rc, rs, mr + 2f, 7f * ds + 4f)
    sb.fillRibbon(_gx, _gy, m, 0.3f, 0.2f, 0.05f, 0.95f * a)
    m = moonPts(mx, my, rc, rs, mr, 7f * ds)
    sb.fillRibbonGradient(_gx, _gy, m, 1f, 0.95f, 0.66f, a, 0.96f, 0.76f, 0.24f, a)

    // Zs rising off it, growing and fading
    var z = 0
    while (z < 3) {
      val t = loop(tick, 0.012, z / 3.0 + proj.id * 0.29)
      val zx = sx + (6f + t * 10f + Math.sin(phase * 0.6 + z).toFloat * 2f) * ds
      val zy = sy - (12f + t * 26f) * ds
      zee(sb, zx, zy, (2.2f + 3f * t) * ds, -0.2f + 0.3f * t, Math.min(1f, t * 6f) * (1f - t * t) * a)
      z += 1
    }

    // The note, nodding as it drifts
    val nod = Math.sin(phase * 0.6).toFloat
    note(sb, sx + 1f * ds, sy - 1f * ds + nod * 1.6f * ds, 0.28f * nod, 8f * ds, beamed = false,
      LU_R, LU_G, LU_B, LU_IR, LU_IG, LU_IB, 2.2f, shine = true, a)
    var s = 0
    while (s < 2) {
      val t = ((tick * 0.02 + s * 0.5 + proj.id * 0.17) % 1.0).toFloat
      Shafts.glint(sb, sx + (if (s == 0) -14f else 12f) * ds, sy - (if (s == 0) 16f else 4f) * ds,
        6f * ds * Math.sin(t * Math.PI).toFloat, 1f, 0.97f, 0.8f, a)
      s += 1
    }
  }

  // The Musician's: hot pink inked black, cyan for its ghost
  private final val MU_IR = 0.08f; private final val MU_IG = 0.02f; private final val MU_IB = 0.08f
  private final val MU_R = 1f; private final val MU_G = 0.28f; private final val MU_B = 0.7f

  /**
   * The Musician's power chord: a hot-pink pair of beamed quavers, glossy and inked black, thumping to the
   * beat (squashing as it lands, two arcs of the thump popping off it), a cyan ghost of them a step behind,
   * and the waveform they have played left hanging in the air behind — a zigzag of uneven peaks, inked,
   * keyed to points fixed along the flight line (as a bolt's channel is), so it stays where it was drawn as
   * the notes fly on.
   */
  private[projectiles] def drawPowerChord(proj: Projectile, sx: Float, sy: Float, sb: ShapeBatch, tick: Int): Unit = {
    val phase = (tick + proj.id * 29) * 0.35
    computeAllDynamics(proj, 1f, 0.3f, 0.72f, phase)
    val a = dynAlpha
    val ds = Math.min(dynScale, 1.3f)
    // The flight line in world units, how it lies on screen, and how far along it the notes are
    val wl = Math.sqrt(proj.dx * proj.dx + proj.dy * proj.dy).toFloat
    val ux = if (wl > 1e-4f) proj.dx / wl else 1f
    val uy = if (wl > 1e-4f) proj.dy / wl else 0f
    val esx = (ux - uy) * 20f; val esy = (ux + uy) * 10f
    val spp = Math.max(1f, Math.sqrt(esx * esx + esy * esy).toFloat)
    val ndx = esx / spp; val ndy = esy / spp
    val nx = -ndy; val ny = ndx
    val along = proj.getX * ux + proj.getY * uy
    val gap = 5.5f * ds
    val stepW = gap / spp
    val trail = 78f * ds
    val seed = proj.id * 173

    // The waveform: one peak a node, alternating sides, each as tall as its hash says, dying away
    // into the notes
    _lx(0) = sx; _ly(0) = sy; _pvA(0) = 0f
    var n = 1
    var k = Math.floor(along / stepW).toInt
    var more = true
    while (more && n < 20) {
      val d = (along - k * stepW) * spp
      if (d > trail) more = false
      else {
        if (d > gap * 0.5f) {
          val side = if ((k & 1) == 0) 1f else -1f
          val amp = (2f + 8f * Math.abs(hash2(seed, k >> 1))) * ds * Math.min(1f, d / (gap * 2.6f))
          _lx(n) = sx - ndx * d + nx * side * amp; _ly(n) = sy - ndy * d + ny * side * amp
          _pvA(n) = d / trail
          n += 1
        }
        k -= 1
      }
    }
    if (n >= 2) {
      val far = _pvA(n - 1)
      sb.strokePolylineTapered(_lx, _ly, n, 6.6f * ds, 2.8f * ds, MU_IR, MU_IG, MU_IB, 0.95f * a, 0.3f * a * (1f - far))
      var i = 0
      while (i < n) { _gx(i) = _lx(i) + 1.8f * ds; _gy(i) = _ly(i) + 1.3f * ds; i += 1 }
      sb.strokePolylineTapered(_gx, _gy, n, 3f * ds, 1.3f * ds, 0.22f, 0.95f, 1f, 0.9f * a, 0.1f * a * (1f - far))
      sb.strokePolylineTapered(_lx, _ly, n, 3.6f * ds, 1.5f * ds, MU_R, MU_G, MU_B, a, 0.15f * a * (1f - far))
      sb.strokePolylineTapered(_lx, _ly, n, 1.2f * ds, 0.5f * ds, 1f, 0.9f, 0.98f, 0.9f * a, 0f)
    }

    // The chord, thumping on the beat: squashed as it lands, and the thump popping off it
    val beat = Math.max(0f, Math.sin(phase * 0.9).toFloat)
    val b3 = beat * beat * beat
    val kk = 7.2f * ds * (1f + 0.1f * b3)
    val rot = 0.14f * Math.sin(phase * 0.45).toFloat
    val bt = ((phase * 0.9 / (2 * Math.PI)) % 1.0).toFloat
    if (bt < 0.5f) {
      val t = bt * 2f
      var side = -1f
      while (side <= 1f) {
        Spirits.soundArc(sb, sx + side * (13f + 9f * t) * ds, sy - 4f * ds, side * 0.993f, -0.12f, (8f + 4f * t) * ds, 0.8f,
          (3.6f - 1.6f * t) * ds, 2.4f, MU_IR, MU_IG, MU_IB, MU_R, 0.62f, 0.88f, (1f - t) * a)
        side += 2f
      }
    }
    frame(sx - 2f * ds, sy + 1.4f * ds, rot, kk)
    noteGlyph(sb, beamed = true, 1, 0f, 0.2f, 0.9f, 1f, 0.6f, 1f, 1f, 0.1f, 0.6f, 0.8f, 0.6f * a)
    note(sb, sx, sy, rot, kk, beamed = true, MU_R, MU_G, MU_B, MU_IR, MU_IG, MU_IB, 2.2f, shine = true, a)
  }

  // The spiral's turns, a step of 0.78 radians a point, worked out once
  private val SPIRAL_C = Array.tabulate(11)(i => Math.cos(i * 0.78).toFloat)
  private val SPIRAL_S = Array.tabulate(11)(i => Math.sin(i * 0.78).toFloat)

  /** The drum's outline into _gx/_gy, 18 points: the near half of its foot's ellipse (`rx` by `ry`, at `botY`),
    * up its side, the far half of its head's (at `topY`) and down the other side. Convex. */
  private def drumPts(cx: Float, topY: Float, botY: Float, rx: Float, ry: Float): Unit = {
    var k = 0
    while (k <= 8) {
      _gx(k) = cx + unitC(16, k) * rx; _gy(k) = botY + unitS(16, k) * ry
      val j = (8 + k) & 15
      _gx(9 + k) = cx + unitC(16, j) * rx; _gy(9 + k) = topY + unitS(16, j) * ry
      k += 1
    }
  }

  /**
   * The Musician's Hypnotic Melody: his marching snare flying, its shell red with his white zigzag between
   * silver rims, its head a hot-pink spiral turning, mesmerising, its two sticks drumming on it by turns.
   */
  private[projectiles] def drawHypnoDrum(proj: Projectile, sx: Float, sy: Float, sb: ShapeBatch, tick: Int): Unit = {
    val phase = (tick + proj.id * 29) * 0.35
    computeAllDynamics(proj, 1f, 0.3f, 0.72f, phase)
    val a = dynAlpha
    val ds = Math.min(dynScale, 1.3f)
    val beat = Math.abs(Math.sin(phase * 0.6)).toFloat
    val R = 15f * ds; val ry = R * 0.4f; val H = 11.5f * ds
    val cx = sx; val cy = sy - 2f * ds - beat * 1.2f * ds
    val topY = cy - H * 0.5f; val botY = cy + H * 0.5f
    val iw = 2f

    // Ink: its silhouette (the shell's near foot, its sides, the head's far half), one fan pushed out
    drumPts(cx, topY, botY, R + iw, ry + iw)
    sb.fillFan(cx, cy, _gx, _gy, 18, MU_IR, MU_IG, MU_IB, 0.95f * a)
    // The shell: red, its silhouette, lit down its near side, his white zigzag round it, a silver rim at its foot
    drumPts(cx, topY, botY, R, ry)
    sb.fillFan(cx, cy, _gx, _gy, 18, 0.78f, 0.1f, 0.16f, a)
    _polyXs4(0) = cx - R; _polyYs4(0) = topY
    _polyXs4(1) = cx - R * 0.45f; _polyYs4(1) = topY
    _polyXs4(2) = cx - R * 0.45f; _polyYs4(2) = botY + ry * 0.88f
    _polyXs4(3) = cx - R; _polyYs4(3) = botY
    sb.fillPolygon(_polyXs4, _polyYs4, 4, 1f, 0.36f, 0.36f, a)
    var z = 0
    while (z < 7) {
      val u = -0.86f + 1.72f * z / 6f
      val x = cx + u * R
      val y = (if ((z & 1) == 0) topY + H * 0.3f else botY - H * 0.16f) + ry * Math.sqrt(1f - u * u).toFloat
      _pvX(z) = x; _pvY(z) = y
      z += 1
    }
    var i = 0
    sb.strokePolyline(_pvX, _pvY, 7, 1.8f * ds, 1f, 0.97f, 0.92f, a)
    sb.strokeArc(cx, botY, R - 0.8f * ds, ry - 0.4f * ds, 0.1f, 2.94f, 2.2f * ds, 0.86f, 0.88f, 0.94f, a, 6)
    // The head in its silver rim, a hypnotic spiral turning on it
    sb.fillOval(cx, topY, R, ry, 0.84f, 0.87f, 0.94f, a, 12)
    sb.fillOval(cx, topY, R * 0.86f, ry * 0.8f, 1f, 0.97f, 0.92f, a, 12)
    val spin = (phase * 0.8).toFloat
    val spc = Math.cos(spin).toFloat; val sps = Math.sin(spin).toFloat
    i = 0
    while (i < 11) {
      val t = (i + 1) / 11f
      val c = SPIRAL_C(i) * spc - SPIRAL_S(i) * sps; val sn = SPIRAL_S(i) * spc + SPIRAL_C(i) * sps
      val r = R * 0.78f * t
      _pvX(i) = cx + c * r; _pvY(i) = topY + sn * r * 0.38f
      _pvW(i) = (0.5f + 2.3f * t) * ds; _pvA(i) = a
      i += 1
    }
    sb.strokePolylineVar(_pvX, _pvY, _pvW, _pvA, 11, MU_R, MU_G, MU_B)
    sb.fillOval(cx - R * 0.42f, topY - ry * 0.32f, R * 0.18f, ry * 0.16f, 1f, 1f, 1f, 0.9f * a, 6)
    // The sticks, drumming by turns
    var side = -1f
    while (side <= 1f) {
      val lift = (if (side < 0f) beat else 1f - beat) * 6f * ds
      val tx = cx + side * R * 0.32f; val ty = topY - ry * 0.25f - lift
      val bx = cx + side * R * 1.05f; val by = topY - R * 0.95f - lift * 0.4f
      sb.strokeLine(bx, by, tx, ty, 3.6f * ds, MU_IR, MU_IG, MU_IB, 0.95f * a)
      sb.strokeLine(bx, by, tx, ty, 1.8f * ds, 0.92f, 0.72f, 0.44f, a)
      sb.fillOval(tx, ty, 2.2f * ds, 2.2f * ds, MU_IR, MU_IG, MU_IB, 0.95f * a, 7)
      sb.fillOval(tx, ty, 1.3f * ds, 1.3f * ds, 1f, 0.98f, 0.94f, a, 6)
      side += 2f
    }
  }

  // ── The Eye of Horus ──
  // In virtual units, the eye looking along +x: the kohl line, the spiral and the brow's tail run
  // back behind it.
  private val BROW_X = Array(-12f, -3f, 6f, 11f)
  private val BROW_Y = Array(-10f, -12.4f, -12f, -9.5f)
  private val CURL_X = Array(-4f, -7.4f, -11.6f, -16f, -19.4f, -20.4f, -18.8f, -16.2f)
  private val CURL_Y = Array(5f, 9f, 12f, 12.8f, 10.8f, 7.6f, 5.4f, 6.2f)
  private final val EYE_N = 14
  // Its gold, lapis and their ink
  private final val EH_IR = 0.06f; private final val EH_IG = 0.06f; private final val EH_IB = 0.24f

  // sin(t π) at the almond's stations, made once
  private val ALMOND_S = Array.tabulate(EYE_N / 2)(i => Math.sin(i / (EYE_N / 2 - 1f) * Math.PI).toFloat)

  /** The almond of the eye into _gx/_gy, fattened by `e`: a lens, which is convex. */
  private def almond(e: Float): Unit = {
    val half = EYE_N / 2
    var i = 0
    while (i < half) {
      val t = i / (half - 1f)
      val x = mix(-10f - e, 9f + e, t)
      val top = -6f * ALMOND_S(i) - t * 1.2f - e
      _gx(i) = fx(x, top); _gy(i) = fy(x, top)
      val bx = mix(9f + e, -10f - e, t)
      val bot = 4.6f * ALMOND_S(i) - (1f - t) * 1.2f + e
      _gx(half + i) = fx(bx, bot); _gy(half + i) = fy(bx, bot)
      i += 1
    }
  }

  /** A stroke of the eye's paint through the frame's points in (xs, ys), from `w0` wide to `w1`: ink, gold,
    * then lapis, each the last less `step` glyph units. */
  private def paint(sb: ShapeBatch, xs: Array[Float], ys: Array[Float], n: Int, w0: Float, w1: Float, a: Float): Unit = {
    var i = 0
    while (i < n) { _pvX(i) = fx(xs(i), ys(i)); _pvY(i) = fy(xs(i), ys(i)); i += 1 }
    sb.strokePolylineTapered(_pvX, _pvY, n, (w0 + 3.4f) * _fk, (w1 + 2.2f) * _fk, EH_IR, EH_IG, EH_IB, a, a)
    sb.strokePolylineTapered(_pvX, _pvY, n, (w0 + 1.8f) * _fk, (w1 + 1.1f) * _fk, 1f, 0.82f, 0.3f, a, a)
    sb.strokePolylineTapered(_pvX, _pvY, n, w0 * _fk, w1 * _fk, 0.12f, 0.24f, 0.7f, a, a)
  }

  /**
   * The Sphinx's riddle: the Eye of Horus in lapis outlined in gold and inked, looking the way it flies —
   * the brow over it, the kohl line running back from its corner, the drop and the spiral hanging under it —
   * the riddle it asks ringing out behind it in bold arcs of gold, gold dust streaming behind.
   */
  private[projectiles] def drawRiddleEye(proj: Projectile, sx: Float, sy: Float, sb: ShapeBatch, tick: Int): Unit = {
    val phase = (tick + proj.id * 43) * 0.35
    computeAllDynamics(proj, 1f, 0.8f, 0.3f, phase)
    val a = dynAlpha
    val ds = Math.min(dynScale, 1.3f)
    screenDir(proj)
    val ndx = _sdx; val ndy = _sdy
    val px = -ndy; val py = ndx
    val bob = Math.sin(phase * 0.7).toFloat * 1.5f * ds
    val cy = sy + bob

    // Gold dust streaming back
    var d = 0
    while (d < 4) {
      val t = ((tick * 0.04 + d / 4.0 + proj.id * 0.23) % 1.0).toFloat
      val side = hash2(proj.id + 5, d) * 9f * ds
      val gx = sx - ndx * (14f + t * 44f) * ds + px * side * (0.5f + t)
      val gy = cy - ndy * (14f + t * 44f) * ds + py * side * (0.5f + t) + t * 5f * ds
      val gs = (1.9f - t) * ds + 0.3f
      sb.fillOval(gx, gy, gs + 1f, gs + 1f, 0.35f, 0.2f, 0.04f, 0.9f * (1f - t) * a, 6)
      sb.fillOval(gx, gy, gs, gs, 1f, 0.86f, 0.4f, (1f - t) * a, 6)
      d += 1
    }
    // The riddle it asks: arcs of gold ringing out behind it
    var r = 0
    while (r < 2) {
      val t = ((phase * 0.07 + r * 0.5) % 1.0).toFloat
      val back = (16f + 26f * t) * ds
      Spirits.soundArc(sb, sx - ndx * back, cy - ndy * back - 2f * ds, ndx, ndy, (13f + 10f * t) * ds, 0.9f,
        (4.4f - 2f * t) * ds, 2.6f, EH_IR, EH_IG, EH_IB, 1f, 0.84f, 0.34f, (1f - t * t) * Math.min(1f, t * 8f) * a)
      r += 1
    }

    // The eye, mirrored to look the way it flies
    frame(sx + 2f * ds, cy - 1f * ds, 0f, 1.2f * ds, if (ndx < -0.15f) -1f else 1f)
    paint(sb, BROW_X, BROW_Y, 4, 3.4f, 2.4f, a)
    _lx(0) = -10f; _ly(0) = 0.2f; _lx(1) = -20f; _ly(1) = 0.6f
    paint(sb, _lx, _ly, 2, 2.8f, 2f, a)
    _lx(0) = 1f; _ly(0) = 4.6f; _lx(1) = 0.2f; _ly(1) = 13.5f
    paint(sb, _lx, _ly, 2, 2.8f, 2.4f, a)
    paint(sb, CURL_X, CURL_Y, 8, 2.8f, 1f, a)
    almond(3.2f)
    sb.fillPolygon(_gx, _gy, EYE_N, EH_IR, EH_IG, EH_IB, a)
    almond(2f)
    sb.fillPolygon(_gx, _gy, EYE_N, 1f, 0.82f, 0.3f, a)
    almond(0.9f)
    sb.fillPolygon(_gx, _gy, EYE_N, 0.12f, 0.24f, 0.7f, a)
    almond(0f)
    sb.fillPolygon(_gx, _gy, EYE_N, 1f, 0.97f, 0.9f, a)
    // The iris looks ahead, a little further as it goes
    val look = 2.4f + 0.5f * Math.sin(phase * 0.4).toFloat
    sb.fillOval(fx(look, -0.8f), fy(look, -0.8f), 4.4f * _fk, 4.4f * _fk, 0.12f, 0.3f, 0.8f, a, 12)
    sb.fillOval(fx(look + 0.5f, -0.8f), fy(look + 0.5f, -0.8f), 2.1f * _fk, 2.1f * _fk, 0.03f, 0.03f, 0.08f, a, 10)
    sb.fillOval(fx(look - 1.2f, -2.3f), fy(look - 1.2f, -2.3f), 1.2f * _fk, 1f * _fk, 1f, 1f, 1f, a, 6)
  }

  // The Sphinx's question mark: a hook, its stem and its dot, in glyph units
  private val Q_X = Array(-4.4f, -4f, -2.4f, 0.4f, 3.2f, 4.6f, 4f, 1.8f, 0.5f, 0.3f)
  private val Q_Y = Array(-3.4f, -6.4f, -8.6f, -9.2f, -8.2f, -5.6f, -2.6f, -0.8f, 1.2f, 3.6f)
  // Where the lapis bands cross it, and which way across
  private val QB_I = Array(2, 5, 8)

  /**
   * The Sphinx's charm: a riddle-master's question mark, gold banded in lapis like the Sphinx's headdress,
   * inked, lit along its upper side, rocking and bobbing as it puzzles whoever it reaches, a glint now and
   * then and gold dust behind.
   */
  private[projectiles] def drawRiddleMark(proj: Projectile, sx: Float, sy: Float, sb: ShapeBatch, tick: Int): Unit = {
    val phase = (tick + proj.id * 43) * 0.35
    computeAllDynamics(proj, 1f, 0.8f, 0.3f, phase)
    val a = dynAlpha
    val ds = Math.min(dynScale, 1.3f)
    screenDir(proj)
    val ndx = _sdx; val ndy = _sdy
    val px = -ndy; val py = ndx
    val cy = sy + Math.sin(phase * 0.8).toFloat * 1.6f * ds

    // Gold dust streaming back
    var d = 0
    while (d < 3) {
      val t = loop(tick, 0.04, d / 3.0 + proj.id * 0.23)
      val side = hash2(proj.id + 5, d) * 8f * ds
      val gx = sx - ndx * (12f + t * 36f) * ds + px * side * (0.5f + t)
      val gy = cy - ndy * (12f + t * 36f) * ds + py * side * (0.5f + t) + t * 5f * ds
      val gs = (1.8f - t) * ds + 0.3f
      sb.fillOval(gx, gy, gs + 1f, gs + 1f, EH_IR, EH_IG, EH_IB, 0.9f * (1f - t) * a, 6)
      sb.fillOval(gx, gy, gs, gs, 1f, 0.86f, 0.4f, (1f - t) * a, 6)
      d += 1
    }
    val k = 1.95f * ds
    frame(sx, cy - 1f * ds, Math.sin(phase * 0.55).toFloat * 0.26f, k)
    var i = 0
    while (i < 10) { _pvX(i) = fx(Q_X(i), Q_Y(i)); _pvY(i) = fy(Q_X(i), Q_Y(i)); i += 1 }
    // Ink, gold, its lit upper side
    sb.strokePolylineTapered(_pvX, _pvY, 10, 2.6f * k + 3.6f, 3.4f * k + 3.6f, EH_IR, EH_IG, EH_IB, a, a)
    sb.fillOval(fx(0.3f, 7.6f), fy(0.3f, 7.6f), 2.2f * k + 1.8f, 2.2f * k + 1.8f, EH_IR, EH_IG, EH_IB, a, 12)
    sb.strokePolylineTapered(_pvX, _pvY, 10, 2.6f * k, 3.4f * k, 0.96f, 0.72f, 0.2f, a, a)
    i = 0
    while (i < 6) { _gx(i) = _pvX(i) + KEY_LIGHT_X * 0.7f * k; _gy(i) = _pvY(i) + KEY_LIGHT_Y * 0.7f * k; i += 1 }
    sb.strokePolylineTapered(_gx, _gy, 6, 0.9f * k, 1.2f * k, 1f, 0.93f, 0.6f, a, a)
    // Lapis bands across it
    var b = 0
    while (b < QB_I.length) {
      val j = QB_I(b)
      val tx = Q_X(j + 1) - Q_X(j - 1); val ty = Q_Y(j + 1) - Q_Y(j - 1)
      val tl = Math.sqrt(tx * tx + ty * ty).toFloat
      val nx = -ty / tl * 1.9f; val ny = tx / tl * 1.9f
      gLine(sb, Q_X(j) - nx, Q_Y(j) - ny, Q_X(j) + nx, Q_Y(j) + ny, 1.1f, 0.14f, 0.3f, 0.78f, a)
      b += 1
    }
    // The dot, gold, a shine on it
    sb.fillOval(fx(0.3f, 7.6f), fy(0.3f, 7.6f), 2.2f * k, 2.2f * k, 0.96f, 0.72f, 0.2f, a, 12)
    sb.fillOval(fx(0.3f, 7.6f) - 0.7f * k, fy(0.3f, 7.6f) - 0.8f * k, 0.9f * k, 0.7f * k, 1f, 0.97f, 0.8f, a, 6)
    val gl = loop(tick, 0.022, proj.id * 0.37)
    if (gl < 0.3f) Shafts.glint(sb, fx(-2.4f, -8.2f), fy(-2.4f, -8.2f), 8f * ds * Math.sin(gl / 0.3f * Math.PI).toFloat,
      1f, 1f, 0.9f, a)
  }

  // ── Feathers ──
  // A feather flying point-first, +x its tip, in units of its half-length: two convex halves of
  // vane either side of the quill, a lighter band at the tip, and a notch cut in its upper half.
  private val VANE_X = Array(1.3f, 1.05f, 0.5f, -0.3f, -0.85f, -0.95f)
  private val VANE_TOP_Y = Array(0f, -0.3f, -0.5f, -0.52f, -0.3f, 0f)
  private val VANE_BOT_Y = Array(0f, 0.16f, 0.24f, 0.24f, 0.14f, 0f)
  private val TIP_X = Array(1.3f, 1.05f, 0.62f, 0.62f, 0.95f)
  private val TIP_Y = Array(0f, -0.3f, -0.46f, 0.22f, 0.18f)

  // The feather's frame: where it is, the way its tip points (fx, fy), and across it (qx, qy)
  private var _ex = 0f; private var _ey = 0f
  private var _efx = 1f; private var _efy = 0f; private var _eqx = 0f; private var _eqy = 1f

  private def featherFrame(cx: Float, cy: Float, dirX: Float, dirY: Float, len: Float, width: Float): Unit = {
    _ex = cx; _ey = cy
    _efx = dirX * len; _efy = dirY * len
    _eqx = -dirY * width; _eqy = dirX * width
  }

  private def featherPts(xs: Array[Float], ys: Array[Float], n: Int): Unit = {
    var i = 0
    while (i < n) {
      _gx(i) = _ex + xs(i) * _efx + ys(i) * _eqx; _gy(i) = _ey + xs(i) * _efy + ys(i) * _eqy
      i += 1
    }
  }

  // The Harpy's ink
  private final val HP_IR = 0.12f; private final val HP_IG = 0.03f; private final val HP_IB = 0.16f

  /** A split in a feather's vane at (x, y) of its frame (y the edge, past ±0.3 of its width), cut `d` deep
    * toward the quill and back toward its root: a sliver of ink. */
  private def notch(sb: ShapeBatch, x: Float, y: Float, d: Float, a: Float): Unit = {
    val y1 = y * (1f - d / Math.abs(y))
    _polyXs4(0) = _ex + (x - 0.1f) * _efx + y * _eqx; _polyYs4(0) = _ey + (x - 0.1f) * _efy + y * _eqy
    _polyXs4(1) = _ex + (x + 0.14f) * _efx + y * _eqx; _polyYs4(1) = _ey + (x + 0.14f) * _efy + y * _eqy
    _polyXs4(2) = _ex + (x - 0.2f) * _efx + y1 * _eqx; _polyYs4(2) = _ey + (x - 0.2f) * _efy + y1 * _eqy
    sb.fillPolygon(_polyXs4, _polyYs4, 3, HP_IR, HP_IG, HP_IB, a)
  }

  /**
   * A feather centred on (cx, cy), its tip along (dirX, dirY), `len` of its half-length units along it and
   * `width` across (narrower as it rolls): its two halves inked as one by copies pushed out behind, then each
   * half (the upper lit), the lighter tip, a notch in its upper vane and the quill. (r, g, b) is the vane,
   * (tr, tg, tb) its tip.
   */
  private[projectiles] def feather(sb: ShapeBatch, cx: Float, cy: Float, dirX: Float, dirY: Float,
                                   len: Float, width: Float, r: Float, g: Float, b: Float,
                                   tr: Float, tg: Float, tb: Float, a: Float): Unit = {
    if (a <= 0.01f) return
    featherFrame(cx, cy, dirX, dirY, len, width)
    val inkW = Math.max(1.2f, len * 0.1f)
    featherPts(VANE_X, VANE_TOP_Y, 6)
    Shafts.fillFat(sb, _gx, _gy, 6, inkW, HP_IR, HP_IG, HP_IB, 0.95f * a)
    featherPts(VANE_X, VANE_BOT_Y, 6)
    Shafts.fillFat(sb, _gx, _gy, 6, inkW, HP_IR, HP_IG, HP_IB, 0.95f * a)
    featherPts(VANE_X, VANE_TOP_Y, 6)
    sb.fillPolygon(_gx, _gy, 6, r, g, b, a)
    featherPts(VANE_X, VANE_BOT_Y, 6)
    sb.fillPolygon(_gx, _gy, 6, r * 0.72f, g * 0.72f, b * 0.78f, a)
    featherPts(TIP_X, TIP_Y, 5)
    sb.fillPolygon(_gx, _gy, 5, tr, tg, tb, a)
    // Splits in its vanes, cut back toward its root, and the quill
    notch(sb, -0.42f, -0.5f, 0.3f, a)
    notch(sb, 0.3f, -0.46f, 0.26f, a)
    notch(sb, -0.1f, 0.24f, 0.14f, a)
    val lw = Math.max(0.9f, len * 0.06f)
    sb.strokeLine(_ex - 1.6f * _efx, _ey - 1.6f * _efy, _ex - 0.8f * _efx, _ey - 0.8f * _efy, lw + 1.6f,
      HP_IR, HP_IG, HP_IB, 0.95f * a)
    sb.strokeLine(_ex - 1.55f * _efx, _ey - 1.55f * _efy, _ex + 1.1f * _efx, _ey + 1.1f * _efy, lw,
      mix(r, 1f, 0.75f), mix(g, 1f, 0.75f), mix(b, 1f, 0.75f), 0.95f * a)
  }

  /**
   * The Harpy's screech: one of her razor feathers, point first, rolling as it flutters — a broad vane and a
   * narrow one, split, its bare quill behind — two more shaken loose and tumbling about it, and the shriek it
   * was torn out of ringing out behind them in bold magenta arcs. Three feathers splayed out from one point
   * were a rocket's fins, side by side a trident of darts; jagged lines run alongside them were the legs of an
   * insect; and an arc of the shriek laid across the feather's back pokes out either side of it as fins.
   */
  private[projectiles] def drawScreechFeather(proj: Projectile, sx: Float, sy: Float, sb: ShapeBatch, tick: Int): Unit = {
    val phase = (tick + proj.id * 31) * 0.4
    computeAllDynamics(proj, 0.62f, 0.32f, 0.85f, phase)
    val a = dynAlpha
    val ds = Math.min(dynScale, 1.3f)
    screenDir(proj)
    val ndx = _sdx; val ndy = _sdy
    val px = -ndy; val py = ndx

    // The shriek, ringing out behind them
    var r = 0
    while (r < 2) {
      val t = loop(tick, 0.06, r * 0.5 + proj.id * 0.31)
      val back = (60f + t * 30f) * ds
      Spirits.soundArc(sb, sx - ndx * back, sy - ndy * back, ndx, ndy, (13f + 9f * t) * ds, 0.95f, (5f - 2.2f * t) * ds, 2.6f,
        HP_IR, HP_IG, HP_IB, 1f, 0.46f, 0.92f, (1f - t * t) * Math.min(1f, t * 6f) * a)
      r += 1
    }
    // Two feathers shaken loose, tumbling about it
    var f = 0
    while (f < 2) {
      val t = ((tick * 0.022 + f * 0.5 + proj.id * 0.19) % 1.0).toFloat
      val sd = if (f == 0) 1f else -1f
      val back = (14f + t * 40f) * ds
      val spin = phase * 0.9 + f * 2.2
      feather(sb, sx - ndx * back + px * sd * (14f + t * 8f) * ds, sy - ndy * back + py * sd * (14f + t * 8f) * ds + t * t * 8f * ds,
        Math.cos(spin).toFloat, Math.sin(spin).toFloat * 0.7f, 9.5f * ds * (1f - 0.3f * t), 7f * ds * (1f - 0.3f * t),
        0.6f, 0.34f, 0.88f, 1f, 0.56f, 0.88f, (1f - t * t) * a)
      f += 1
    }
    // The feather, its tip on the hitbox, rolling as it flutters, the shriek streaking off its back
    val len = 19.5f * ds
    val wob = 0.08f * Math.sin(phase * 1.3).toFloat
    val dxw = ndx * Math.cos(wob).toFloat - ndy * Math.sin(wob).toFloat
    val dyw = ndx * Math.sin(wob).toFloat + ndy * Math.cos(wob).toFloat
    val roll = 0.78f + 0.22f * Math.abs(Math.sin(phase * 0.8).toFloat)
    feather(sb, sx - dxw * len * 1.3f, sy - dyw * len * 1.3f, dxw, dyw, len, len * 0.8f * roll,
      0.64f, 0.36f, 0.94f, 1f, 0.56f, 0.88f, a)
  }

  // ── The Banshee ──
  // Her silver lilac (the tear's): ink, deep, body, lit
  private final val BN_IR = 0.14f; private final val BN_IG = 0.1f; private final val BN_IB = 0.38f

  /** Her face, egg-shaped (narrowing to the chin), fattened by `e`, as a convex polygon of 16 in _gx/_gy. */
  private def facePts(cx: Float, cy: Float, rx: Float, ry: Float, e: Float): Int = {
    var i = 0
    while (i < 16) {
      val c = unitC(16, i); val st = unitS(16, i)
      _gx(i) = cx + c * (rx * (1f - 0.22f * Math.max(0f, st)) + e)
      _gy(i) = cy + st * (ry + e)
      i += 1
    }
    16
  }

  /**
   * The Banshee's keening: her own face screaming, pale and anguished — hollow eyes weeping blue tears, her
   * mouth wide open in the cry — her white hair streaming back off it in one inked mass with two wild locks
   * flung out of it, and the scream ringing off her either side in bold arcs.
   */
  private[projectiles] def drawKeeningGhost(proj: Projectile, sx: Float, sy: Float, sb: ShapeBatch, tick: Int): Unit = {
    val phase = (tick + proj.id * 41) * 0.35
    computeAllDynamics(proj, 0.8f, 0.86f, 1f, phase)
    val a = dynAlpha
    val ds = Math.min(dynScale, 1.3f)
    screenDir(proj)
    val ndx = _sdx; val ndy = _sdy
    val rx = 10.5f * ds; val ry = 12.5f * ds
    val cx = sx; val cy = sy

    // Her hair: one mass streaming back off her head, wavering, strands drawn down it
    Spirits.tailDir(ndx, ndy, 0.25f)
    val tdx = Spirits._tdx; val tdy = Spirits._tdy
    val qx = -tdy; val qy = tdx
    val hx = cx + tdx * 2f * ds; val hy = cy + tdy * 2f * ds - 2f * ds
    val hr = rx * 1.5f; val hl = 52f * ds; val hw = 7f * ds
    Spirits.ghost(sb, hx, hy, hr, tdx, tdy, hl, 0f, hw, phase * 1.2, true, 2.8f,
      BN_IR, BN_IG, BN_IB, 0.68f, 0.66f, 0.96f, 0.95f, 0.95f, 1f, a)
    var i = 0
    while (i < 5) {
      val u = 0.2f + 0.7f * i / 4f
      // the mass's own spine (Glyphs.teardropPts' sway)
      _lx(i) = hw * Math.sin(phase * 1.2 - u * 3.2).toFloat * u
      i += 1
    }
    var l = -1
    while (l <= 1) {
      i = 0
      while (i < 5) {
        val u = 0.2f + 0.7f * i / 4f
        // and across it a strand's place
        val sw = _lx(i) + l * hr * 0.42f * (1f - u)
        _pvX(i) = hx + tdx * hl * u + qx * sw; _pvY(i) = hy + tdy * hl * u + qy * sw
        i += 1
      }
      sb.strokePolylineTapered(_pvX, _pvY, 5, 1.6f * ds, 0.5f * ds, 0.5f, 0.46f, 0.86f, 0.9f * a, 0.2f * a)
      l += 1
    }
    // The scream, ringing off her either side
    val t0 = loop(tick, 0.05, proj.id * 0.21)
    var r = 0
    while (r < 2) {
      val t = (t0 + r * 0.5f) % 1f
      val fade = (1f - t * t) * Math.min(1f, t * 6f)
      var side = -1f
      while (side <= 1f) {
        Spirits.soundArc(sb, cx + side * (rx + (5f + 14f * t) * ds), cy + 3f * ds, side, 0f, (9f + 8f * t) * ds, 0.85f,
          (4.4f - 2f * t) * ds, 2.6f, BN_IR, BN_IG, BN_IB, 0.82f, 0.8f, 1f, fade * a)
        side += 2f
      }
      r += 1
    }
    // Her face: ink, pale skin lit high on its near cheek and cold blue at the chin
    var n = facePts(cx, cy, rx, ry, 2.4f)
    sb.fillPolygon(_gx, _gy, n, BN_IR, BN_IG, BN_IB, 0.95f * a)
    n = facePts(cx, cy, rx, ry, 0f)
    sb.fillFanShaded(cx - rx * 0.3f, cy - ry * 0.32f, _gx, _gy, n, 0.6f, 0.97f, 0.97f, 1f, a, 0.84f, 0.84f, 1f, a,
      0.58f, 0.56f, 0.9f, a)
    // Eyes: hollow, drooping at their outer corners, weeping blue
    frame(cx, cy, 0f, ds)
    var e = -1
    while (e <= 1) {
      gLine(sb, e * 4.4f, -1f, e * 4.8f, 6.4f, 1.5f, 0.34f, 0.66f, 1f, 0.9f * a)
      val m = ovalPts(e * 4.3f, -2.4f, 3.2f, 2.1f, e * 0.42f, 8)
      sb.fillPolygon(_gx, _gy, m, 0.05f, 0.04f, 0.16f, a)
      gDot(sb, e * 4.1f, -2.2f, 1f, 1f, 0.66f, 0.96f, 1f, a, 6)
      e += 2
    }
    // The mouth, open in the cry, opening wider and closing a little as it goes on
    val open = (3.8f + 1.3f * Math.sin(phase * 0.8).toFloat) * ds
    sb.fillOval(cx, cy + 5.6f * ds, 3.2f * ds + 1.6f, open + 1.6f, BN_IR, BN_IG, BN_IB, a, 12)
    sb.fillOval(cx, cy + 5.6f * ds, 3.2f * ds, open, 0.05f, 0.03f, 0.14f, a, 12)
    sb.fillOval(cx, cy + 5.6f * ds + open * 0.45f, 2f * ds, open * 0.4f, 0.56f, 0.2f, 0.46f, a, 8)
  }
}
