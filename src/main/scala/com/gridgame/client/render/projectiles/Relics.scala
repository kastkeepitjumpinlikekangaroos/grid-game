package com.gridgame.client.render.projectiles

import com.gridgame.common.model.Projectile
import com.gridgame.client.gl.ShapeBatch
import ProjectileKit._
import Glyphs._

/**
 * Things with a shape of their own, drawn as whoever threw them: the Mummy's scarab and the gold death
 * mask of its curse; Anubis's ankh and the head of his jackal; the Yokai's foxfire and the paper
 * talismans of her curse; the Djinn's lamp pouring out its smoke and his whirlwind of it; the Runesmith's
 * runestones; the Alchemist's flasks. They were orbs (a sand one, two purple ones, two pink ones, a blue
 * one), a purple curse ball for all three curses, and the venom blob for a flask.
 *
 * Since the sprite quality pass (2026-12-09) each is inked round its whole silhouette by a fattened copy
 * filled behind it (`Shafts.fillFat` for a convex part, a ring's ribbon pushed out, a fan for a round one),
 * in flat tones lit from the upper left with a hard white shine, and nothing soft under it: what they were
 * stroked round with and the glows they sat in were most of what they cost. Gold is one palette for all of
 * them (`G_*`), lapis another (`L_*`).
 */
private[render] object Relics {
  // Gold: ink, shade, body, lit; and lapis: deep, body, lit
  private final val G_IR = 0.24f; private final val G_IG = 0.12f; private final val G_IB = 0.02f
  private final val G_SR = 0.8f; private final val G_SG = 0.52f; private final val G_SB = 0.12f
  private final val G_R = 0.97f; private final val G_G = 0.77f; private final val G_B = 0.26f
  private final val G_LR = 1f; private final val G_LG = 0.93f; private final val G_LB = 0.58f
  private final val L_DR = 0.06f; private final val L_DG = 0.13f; private final val L_DB = 0.42f
  private final val L_R = 0.13f; private final val L_G = 0.3f; private final val L_B = 0.76f

  /** Ink the convex polygon in _gx/_gy (n points) by a copy pushed out `w`, filled behind what goes over it. */
  @inline private def fat(sb: ShapeBatch, n: Int, w: Float, r: Float, g: Float, b: Float, a: Float): Unit =
    Shafts.fillFat(sb, _gx, _gy, n, w, r, g, b, a)

  /**
   * A ring in the frame: an elliptical band `rx` by `ry` out, `tx` by `ty` thick, round (cx, cy), as a ribbon
   * of m + 1 stations (the first repeated) into _gx/_gy for `fillRibbon`. `m` up to 24.
   */
  private def ringPts(cx: Float, cy: Float, rx: Float, ry: Float, tx: Float, ty: Float, m: Int): Int = {
    val n = 2 * (m + 1)
    var i = 0
    while (i <= m) {
      val j = if (i == m) 0 else i
      val c = unitC(m, j); val s = unitS(m, j)
      val ox = cx + c * rx; val oy = cy + s * ry
      val ix = cx + c * (rx - tx); val iy = cy + s * (ry - ty)
      _gx(i) = fx(ox, oy); _gy(i) = fy(ox, oy)
      _gx(n - 1 - i) = fx(ix, iy); _gy(n - 1 - i) = fy(ix, iy)
      i += 1
    }
    n
  }

  /** A mote, inked: a dot of (r, g, b) `rad` across in a ring of ink. */
  @inline private def mote(sb: ShapeBatch, x: Float, y: Float, rad: Float, ir: Float, ig: Float, ib: Float,
                           r: Float, g: Float, b: Float, a: Float): Unit = {
    sb.fillOval(x, y, rad + 1f, rad + 1f, ir, ig, ib, 0.9f * a, 6)
    sb.fillOval(x, y, rad, rad, r, g, b, a, 6)
  }

  /** A puff of smoke (or fume) `rad` across on (x, y), inked: a lump of ten corners in its shade, and a smaller
    * one in its light laid over it toward the light, a cel's two flat tones. */
  private def puff(sb: ShapeBatch, x: Float, y: Float, rad: Float, seed: Int, ir: Float, ig: Float, ib: Float,
                   lr: Float, lg: Float, lb: Float, dr: Float, dg: Float, db: Float, a: Float): Unit = {
    if (a <= 0.02f || rad < 0.5f) return
    var n = lumpPts(x, y, rad + 1.3f, rad + 1.3f, 10, 0f, seed, 0.12f)
    sb.fillFan(x, y, _gx, _gy, n, ir, ig, ib, 0.92f * a)
    n = lumpPts(x, y, rad, rad, 10, 0f, seed, 0.12f)
    sb.fillFan(x, y, _gx, _gy, n, dr, dg, db, a)
    val lx = x + KEY_LIGHT_X * rad * 0.22f; val ly = y + KEY_LIGHT_Y * rad * 0.22f
    n = lumpPts(lx, ly, rad * 0.7f, rad * 0.7f, 8, 0f, seed + 1, 0.1f)
    sb.fillFan(lx, ly, _gx, _gy, n, lr, lg, lb, a)
  }

  // ═══════════════════════════════════════════════════════════════
  //  The Mummy
  // ═══════════════════════════════════════════════════════════════
  // Its scarab, from above, head along +x: the head with its rake of teeth, the thorax shield, a wing case
  // either side lifted off the abdomen, and the wings beating out from under them
  private val SCARAB_HEAD = Array(6.6f, -2.8f, 8.8f, -3.4f, 10.6f, -1.8f, 11.2f, 0f, 10.6f, 1.8f, 8.8f, 3.4f, 6.6f, 2.8f)
  private final val ELY_N = 8

  /** A wing case (`side` ±1), lifted `spread` off the seam: half an ellipse from its shoulder to its tip, made once. */
  private def elytron(side: Float, spread: Float): Array[Float] = {
    val e = new Array[Float](ELY_N * 2)
    var i = 0
    while (i < ELY_N) {
      val t = (Math.PI * i / (ELY_N - 1)).toFloat
      val c = Math.cos(t).toFloat; val s = Math.sin(t).toFloat
      // lifted: turned out about the shoulder, the tip furthest from the seam
      val x = -4.6f + 7.6f * c
      val y = side * (6.8f * s + spread * (3f - x) * 0.16f + 0.3f)
      e(i * 2) = x; e(i * 2 + 1) = y
      i += 1
    }
    e
  }
  private val ELYTRON_L = elytron(-1f, 1f)
  private val ELYTRON_R = elytron(1f, 1f)

  // Mummy's scarab palette: shell ink, deep, body, lit; wings
  private final val SC_IR = 0.02f; private final val SC_IG = 0.06f; private final val SC_IB = 0.1f

  /**
   * The Mummy's sand shot: a sacred scarab flying head first — its wing cases lifted, glossy lapis and teal
   * rimmed in gold, its wings beating out from under them, its legs tucked, the rake of its head gold — with
   * tomb sand streaming off it.
   */
  private[projectiles] def drawScarab(proj: Projectile, sx: Float, sy: Float, sb: ShapeBatch, tick: Int): Unit = {
    val phase = (tick + proj.id * 37) * 0.35
    computeAllDynamics(proj, 0.2f, 0.55f, 0.6f, phase)
    val a = dynAlpha
    val ds = Math.min(dynScale, 1.3f)
    screenDir(proj)
    val ndx = _sdx; val ndy = _sdy
    val px = -ndy; val py = ndx
    val k = 1.6f * ds

    // Tomb sand streaming off it
    var g = 0
    while (g < 5) {
      val t = loop(tick, 0.05, g / 5.0 + proj.id * 0.31)
      val lat = hash2(proj.id, g) * (4f + 9f * t) * ds
      val gx = sx - ndx * (12f + t * 40f) * ds + px * lat; val gy = sy - ndy * (12f + t * 40f) * ds + py * lat + t * t * 6f * ds
      val gs = (1.8f - t) * ds + 0.5f
      sb.fillRect(gx - gs - 0.8f, gy - gs - 0.8f, gs * 2f + 1.6f, gs * 2f + 1.6f, 0.3f, 0.2f, 0.08f, 0.85f * (1f - t) * a)
      sb.fillRect(gx - gs, gy - gs, gs * 2f, gs * 2f, 0.93f, 0.78f, 0.45f, (1f - t) * a)
      g += 1
    }
    Spirits.litHeadingFrame(sx - ndx * 11f * k, sy - ndy * 11f * k, ndx, ndy, k)
    // Its wings, beating out from under its wing cases: down, then swept back
    val beat = ((tick + proj.id) & 1) == 0
    var side = -1f
    while (side <= 1f) {
      val tilt = side * (if (beat) 0.62f else 0.28f)
      var n = ovalPts(-3.5f, side * 8.4f, 8.6f, 3.4f, tilt, 10)
      fat(sb, n, 1.2f, SC_IR, SC_IG, SC_IB, 0.85f * a)
      sb.fillPolygon(_gx, _gy, n, 0.84f, 0.9f, 0.94f, 0.92f * a)
      n = ovalPts(-3.5f, side * 8.4f, 6.4f, 1.6f, tilt, 8)
      sb.fillPolygon(_gx, _gy, n, 0.97f, 0.99f, 1f, 0.9f * a)
      side += 2f
    }
    // Legs, tucked under it: a front and a back pair
    side = -1f
    while (side <= 1f) {
      _pvX(0) = fx(3f, side * 3f); _pvY(0) = fy(3f, side * 3f)
      _pvX(1) = fx(5.6f, side * 6.4f); _pvY(1) = fy(5.6f, side * 6.4f)
      _pvX(2) = fx(8.4f, side * 6.8f); _pvY(2) = fy(8.4f, side * 6.8f)
      sb.strokePolylineTapered(_pvX, _pvY, 3, 1.9f * k, 1.1f * k, SC_IR, SC_IG, SC_IB, a, a)
      _pvX(0) = fx(-6f, side * 3.6f); _pvY(0) = fy(-6f, side * 3.6f)
      _pvX(1) = fx(-9.4f, side * 6.6f); _pvY(1) = fy(-9.4f, side * 6.6f)
      _pvX(2) = fx(-13f, side * 6f); _pvY(2) = fy(-13f, side * 6f)
      sb.strokePolylineTapered(_pvX, _pvY, 3, 1.9f * k, 1.1f * k, SC_IR, SC_IG, SC_IB, a, a)
      side += 2f
    }
    // The abdomen, dark in the gap between its lifted wing cases (only that much of it: their ink frames it)
    var n = ovalPts(-5f, 0f, 6.8f, 2.6f, 0f, 10)
    sb.fillPolygon(_gx, _gy, n, 0.06f, 0.1f, 0.16f, a)
    // The head, its rake gold
    n = pts(SCARAB_HEAD)
    fat(sb, n, 1.7f, SC_IR, SC_IG, SC_IB, a)
    sb.fillPolygon(_gx, _gy, n, G_SR, G_SG, G_SB, a)
    gLine(sb, 8.6f, -2.2f, 10.6f, -0.6f, 1.2f, G_LR, G_LG, G_LB, a)
    // The thorax shield, lapis rimmed in gold
    n = ovalPts(3.6f, 0f, 4f, 5f, 0f, 12)
    fat(sb, n, 1.8f, SC_IR, SC_IG, SC_IB, a)
    fat(sb, n, 0.5f, G_R, G_G, G_B, a)
    sb.fillFanShaded(fx(2.8f, -2f), fy(2.8f, -2f), _gx, _gy, n, 0.5f, 0.5f, 0.66f, 1f, a, L_R, L_G, L_B, a,
      L_DR, L_DG, L_DB, a)
    // The wing cases: inked, rimmed in gold, glossy teal deepening to lapis, a hard shine on each
    side = -1f
    while (side <= 1f) {
      n = pts(if (side < 0f) ELYTRON_L else ELYTRON_R)
      fat(sb, n, 1.8f, SC_IR, SC_IG, SC_IB, a)
      fat(sb, n, 0.55f, G_R, G_G, G_B, a)
      val lit = side < 0f
      sb.fillFanShaded(fx(-2.4f, side * 2.6f), fy(-2.4f, side * 2.6f), _gx, _gy, n, 0.55f,
        if (lit) 0.52f else 0.3f, if (lit) 0.96f else 0.74f, if (lit) 0.9f else 0.78f, a,
        if (lit) 0.12f else 0.08f, if (lit) 0.56f else 0.38f, if (lit) 0.66f else 0.56f, a,
        0.05f, 0.18f, 0.42f, a)
      gDot(sb, -1.8f, side * 3.4f, 2.2f, 1f, 1f, 1f, 1f, (if (lit) 0.9f else 0.55f) * a, 7)
      side += 2f
    }
  }

  private val NEMES_TOP = Array(-10.6f, -8.4f, -9f, -15.2f, -4.2f, -18f, 4.2f, -18f, 9f, -15.2f, 10.6f, -8.4f)
  private val LAPPET_L = Array(-10.8f, -9f, -7f, -4f, -7.6f, 13.6f, -16.2f, 13.6f)
  private val LAPPET_R = Array(10.8f, -9f, 16.2f, 13.6f, 7.6f, 13.6f, 7f, -4f)
  private val BEARD = Array(-1.9f, 7.4f, 1.9f, 7.4f, 1.5f, 15.6f, -1.5f, 15.6f)
  private val _band = new Array[Float](8)

  /** A lapis band across a lappet (`side` ±1) from y0 to y1, its ends on the lappet's edges. */
  private def lappetBand(side: Float, y0: Float, y1: Float): Unit = {
    // Outer edge from (-10.8, -9) to (-16.2, 13.6); inner from (-7, -4) to (-7.6, 13.6)
    @inline def outer(y: Float): Float = side * (10.8f + 5.4f * (y + 9f) / 22.6f)
    @inline def inner(y: Float): Float = side * (7f + 0.6f * Math.max(0f, y + 4f) / 17.6f)
    _band(0) = outer(y0); _band(1) = y0
    _band(2) = inner(y0); _band(3) = y0
    _band(4) = inner(y1); _band(5) = y1
    _band(6) = outer(y1); _band(7) = y1
  }

  // The Mummy's curse-fire: jade, so it is not the Necromancer's green
  private final val CU_IR = 0.01f; private final val CU_IG = 0.14f; private final val CU_IB = 0.1f
  private final val CU_DR = 0.08f; private final val CU_DG = 0.66f; private final val CU_DB = 0.44f
  private final val CU_R = 0.5f; private final val CU_G = 1f; private final val CU_B = 0.7f
  private final val CU_LR = 0.82f; private final val CU_LG = 1f; private final val CU_LB = 0.86f

  /**
   * The Mummy's curse: a pharaoh's death mask, gold and lapis — the striped nemes falling either side of
   * the face, kohl-lined eyes burning with the curse's jade fire, the cobra on the brow, the plaited beard
   * — inked as one, its gold lit across the face, the curse's fire licking up either side of it.
   */
  private[projectiles] def drawDeathMask(proj: Projectile, sx: Float, sy: Float, sb: ShapeBatch, tick: Int): Unit = {
    val phase = (tick + proj.id * 41) * 0.35
    computeAllDynamics(proj, 0.3f, 0.95f, 0.62f, phase)
    val a = dynAlpha
    val ds = Math.min(dynScale, 1.3f)
    screenDir(proj)
    val ndx = _sdx; val ndy = _sdy
    val cx = sx; val cy = sy - 3f * ds + Math.sin(phase * 0.45).toFloat * 1.5f * ds
    val k = 1.34f * ds

    // The curse's fire, licking up either side of it from under its lappets and swept back
    Spirits.tailDir(ndx, ndy, 2.2f)
    var f = -1
    while (f <= 1) {
      Spirits.fire(sb, cx + f * (16f * k + 2f * ds), cy + 8f * k, 7.5f * ds, Spirits._tdx, Spirits._tdy, 34f * ds,
        -f * 7f * ds, 5.5f * ds, phase * 1.5 + f * 1.7, false, 2.6f, CU_IR, CU_IG, CU_IB, CU_DR, CU_DG, CU_DB,
        CU_R, CU_G, CU_B, CU_LR, CU_LG, CU_LB, a)
      f += 2
    }
    frame(cx, cy, Math.sin(phase * 0.3).toFloat * 0.07f, k)
    // Ink: the nemes, the beard and the face, fattened behind
    val w = 1.9f
    var n = pts(NEMES_TOP); fat(sb, n, w, G_IR, G_IG, G_IB, a)
    n = pts(LAPPET_L); fat(sb, n, w, G_IR, G_IG, G_IB, a)
    n = pts(LAPPET_R); fat(sb, n, w, G_IR, G_IG, G_IB, a)
    n = pts(BEARD); fat(sb, n, 1.6f, G_IR, G_IG, G_IB, a)
    // The nemes: gold, its far lappet in shade, banded in lapis
    n = pts(NEMES_TOP); sb.fillPolygon(_gx, _gy, n, G_R, G_G, G_B, a)
    n = pts(LAPPET_L); sb.fillPolygon(_gx, _gy, n, G_R, G_G, G_B, a)
    n = pts(LAPPET_R); sb.fillPolygon(_gx, _gy, n, G_SR, G_SG, G_SB, a)
    var b = 0
    while (b < 3) {
      val y0 = -1.6f + b * 4.8f
      var side = -1f
      while (side <= 1f) {
        lappetBand(side, y0, y0 + 2.4f)
        val m = pts(_band)
        sb.fillPolygon(_gx, _gy, m, if (side < 0f) L_R else L_DR, if (side < 0f) L_G else L_DG, if (side < 0f) L_B else L_DB, a)
        side += 2f
      }
      b += 1
    }
    gLine(sb, -7.4f, -15.4f, 7.4f, -15.4f, 1.9f, L_R, L_G, L_B, a)
    gLine(sb, -9.8f, -11.8f, 9.8f, -11.8f, 1.9f, L_R, L_G, L_B, a)
    gDot(sb, -5f, -16.4f, 2.4f, 0.9f, 1f, 1f, 0.94f, 0.9f * a, 7)
    // The beard, lapis banded in gold
    n = pts(BEARD)
    sb.fillPolygon(_gx, _gy, n, L_R, L_G, L_B, a)
    gLine(sb, -1.6f, 10.4f, 1.6f, 10.4f, 1f, G_R, G_G, G_B, a)
    gLine(sb, -1.5f, 13.2f, 1.5f, 13.2f, 1f, G_R, G_G, G_B, a)
    // The face: gold, lit high on its near cheek and deepening to its far edge
    n = ovalPts(0f, -1f, 7.6f, 9.2f, 0f, 12)
    fat(sb, n, w, G_IR, G_IG, G_IB, a)
    sb.fillFanShaded(fx(-2.6f, -3f), fy(-2.6f, -3f), _gx, _gy, n, 0.58f, G_LR, G_LG, G_LB, a, G_R, G_G, G_B, a,
      G_SR, G_SG, G_SB, a)
    // The cobra on its brow
    n = ovalPts(0f, -9.8f, 1.8f, 2.8f, 0f, 8)
    fat(sb, n, 1.2f, G_IR, G_IG, G_IB, a)
    sb.fillPolygon(_gx, _gy, n, G_R, G_G, G_B, a)
    // Brows, and kohl-lined eyes burning with the curse
    val flick = 0.85f + 0.15f * Math.sin(phase * 2.3).toFloat
    var e = -1
    while (e <= 1) {
      gLine(sb, e * 1.4f, -5.6f, e * 6f, -5.1f, 1.4f, L_DR, L_DG, L_DB, a)
      n = ovalPts(e * 3.4f, -2.4f, 2.8f, 1.5f, 0f, 8)
      sb.fillPolygon(_gx, _gy, n, 0.04f, 0.03f, 0.02f, a)
      gLine(sb, e * 5.8f, -2.4f, e * 8f, -1.2f, 1.1f, 0.04f, 0.03f, 0.02f, a)
      e += 2
    }
    e = -1
    while (e <= 1) {
      gDot(sb, e * 3.4f, -2.4f, 1.8f * flick, 1.25f * flick, 0.16f, 0.96f, 0.5f, a, 7)
      gDot(sb, e * 3.4f, -2.6f, 0.8f, 0.6f, CU_LR, CU_LG, CU_LB, a, 6)
      e += 2
    }
    // Nose and mouth
    gLine(sb, 0f, -1.2f, 0.7f, 2.6f, 1f, G_SR, G_SG, G_SB, a)
    gLine(sb, -2.4f, 5f, 2.4f, 5f, 1.1f, 0.5f, 0.28f, 0.06f, a)
  }

  // ═══════════════════════════════════════════════════════════════
  //  Anubis
  // ═══════════════════════════════════════════════════════════════
  private val _bar = new Array[Float](8)
  private val _barR = new Array[Float](8)
  private val _shaft = new Array[Float](8)
  private val _half = new Array[Float](8)

  /**
   * Anubis's death bolt: a golden ankh, chunky and inked, inlaid with lapis, turning about its upright as it
   * flies so its gold catches the light (its near half lit, its far half in shade, the back of it darker),
   * a hard shine on its loop and a glint now and then, gold dust falling behind it.
   */
  private[projectiles] def drawAnkh(proj: Projectile, sx: Float, sy: Float, sb: ShapeBatch, tick: Int): Unit = {
    val phase = (tick + proj.id * 29) * 0.35
    computeAllDynamics(proj, 0.95f, 0.77f, 0.3f, phase)
    val a = dynAlpha
    val ds = Math.min(dynScale, 1.3f)
    screenDir(proj)
    val ndx = _sdx; val ndy = _sdy
    val px = -ndy; val py = ndx
    val k = 1.5f * ds
    // Turning about its own upright: its width the cosine of the turn, its back a darker gold
    val turn = phase * 0.55
    val ct = Math.cos(turn).toFloat
    val wx = 0.32f + 0.68f * Math.abs(ct)
    val back = ct < 0f
    val br = if (back) G_SR else G_R; val bg = if (back) G_SG else G_G; val bb = if (back) G_SB else G_B
    val sr = if (back) 0.6f else G_SR; val sg = if (back) 0.36f else G_SG; val sbb = if (back) 0.08f else G_SB

    // Gold dust falling behind it
    var g = 0
    while (g < 4) {
      val t = loop(tick, 0.045, g / 4.0 + proj.id * 0.23)
      val lat = hash2(proj.id + 4, g) * (3f + 8f * t) * ds
      mote(sb, sx - ndx * (10f + t * 36f) * ds + px * lat, sy - ndy * (10f + t * 36f) * ds + py * lat + t * t * 8f * ds,
        (1.8f - t) * ds + 0.3f, G_IR, G_IG, G_IB, G_LR, 0.86f, 0.42f, (1f - t) * a)
      g += 1
    }
    frame(sx, sy - 2f * ds, Math.sin(phase * 0.5).toFloat * 0.16f, k)
    // Its parts: the loop's ring, the crossbar's halves flaring to their ends, the shaft flaring to its foot
    _bar(0) = -9.6f * wx; _bar(1) = -3f; _bar(2) = 0f; _bar(3) = -1.7f; _bar(4) = 0f; _bar(5) = 1.7f; _bar(6) = -9.6f * wx; _bar(7) = 3f
    _barR(0) = 9.6f * wx; _barR(1) = -3f; _barR(2) = 9.6f * wx; _barR(3) = 3f; _barR(4) = 0f; _barR(5) = 1.7f; _barR(6) = 0f; _barR(7) = -1.7f
    _shaft(0) = -1.9f * wx; _shaft(1) = 0.2f; _shaft(2) = 1.9f * wx; _shaft(3) = 0.2f
    _shaft(4) = 4.2f * wx; _shaft(5) = 14.6f; _shaft(6) = -4.2f * wx; _shaft(7) = 14.6f
    val iw = 1.9f / k
    var n = ringPts(0f, -7.6f, 5.6f * wx + iw, 6.8f + iw, 3f * wx + 2f * iw, 3.2f + 2f * iw, 12)
    sb.fillRibbon(_gx, _gy, n, G_IR, G_IG, G_IB, a)
    n = pts(_bar); fat(sb, n, 1.9f, G_IR, G_IG, G_IB, a)
    n = pts(_barR); fat(sb, n, 1.9f, G_IR, G_IG, G_IB, a)
    n = pts(_shaft); fat(sb, n, 1.9f, G_IR, G_IG, G_IB, a)
    // Gold: the loop, the near half of each arm and of the shaft lit, the far half in shade
    n = ringPts(0f, -7.6f, 5.6f * wx, 6.8f, 3f * wx, 3.2f, 12)
    sb.fillRibbon(_gx, _gy, n, br, bg, bb, a)
    n = pts(_bar); sb.fillPolygon(_gx, _gy, n, br, bg, bb, a)
    n = pts(_barR); sb.fillPolygon(_gx, _gy, n, sr, sg, sbb, a)
    _half(0) = 0f; _half(1) = 0.2f; _half(2) = 1.9f * wx; _half(3) = 0.2f
    _half(4) = 4.2f * wx; _half(5) = 14.6f; _half(6) = 0f; _half(7) = 14.6f
    n = pts(_half); sb.fillPolygon(_gx, _gy, n, sr, sg, sbb, a)
    _half(0) = -1.9f * wx; _half(2) = 0f; _half(4) = 0f; _half(6) = -4.2f * wx
    n = pts(_half); sb.fillPolygon(_gx, _gy, n, br, bg, bb, a)
    if (!back) {
      // Lapis inlaid down its shaft and along its arms, a lit edge along the top of the bar
      gLine(sb, -7.4f * wx, 0f, 7.4f * wx, 0f, 1.3f, L_R, L_G, L_B, a)
      gLine(sb, 0f, 2.4f, 0f, 12.4f, 1.5f, L_R, L_G, L_B, a)
      gLine(sb, -9f * wx, -2.3f, -1f * wx, -1.3f, 0.9f, G_LR, G_LG, G_LB, a)
      gDot(sb, -2.6f * wx, -11.6f, 1.6f, 1f, 1f, 1f, 1f, 0.95f * a, 7)
    }
    val gl = loop(tick, 0.02, proj.id * 0.41)
    if (gl < 0.25f) Shafts.glint(sb, fx(-5.4f * wx, -1.8f), fy(-5.4f * wx, -1.8f),
      9f * ds * Math.sin(gl / 0.25f * Math.PI).toFloat, 1f, 1f, 0.92f, a)
  }

  private val JACKAL_SNOUT = Array(1.4f, -3.6f, 12.8f, -1.8f, 14.6f, -0.4f, 13.6f, 0.8f, 1.4f, 1.6f)
  private val JACKAL_JAW = Array(1.6f, 1.4f, 11.8f, 1.6f, 12f, 2.8f, 2.6f, 5f)
  private val JACKAL_EAR = Array(-5.4f, -3.6f, -1f, -5.8f, -6.4f, -18.4f)
  private val JACKAL_EAR_IN = Array(-4.6f, -5.4f, -2.4f, -6.2f, -5.8f, -14.6f)
  private val JACKAL_EAR_FAR = Array(-8.4f, -3.4f, -4.8f, -5f, -10.8f, -16.4f)
  private val JACKAL_NECK = Array(-8f, -0.6f, 0.6f, 2.4f, -1.2f, 10f, -9.4f, 9f)
  private val _jaw = new Array[Float](8)
  private val _crX = new Array[Float](12); private val _crY = new Array[Float](12)

  // His smoke, a violet black
  private final val JS_IR = 0.04f; private final val JS_IG = 0.02f; private final val JS_IB = 0.08f

  /**
   * Anubis's curse: the head of his jackal snarling, black and rimmed in gold, its ears pricked, its jaws
   * snapping open on white fangs, a gold eye burning, his collar of gold and lapis at its throat — lunging
   * the way it flies with violet-black smoke and gold sparks streaming from it.
   */
  private[projectiles] def drawJackalSpirit(proj: Projectile, sx: Float, sy: Float, sb: ShapeBatch, tick: Int): Unit = {
    val phase = (tick + proj.id * 43) * 0.35
    computeAllDynamics(proj, 0.95f, 0.75f, 0.3f, phase)
    val a = dynAlpha
    val ds = Math.min(dynScale, 1.3f)
    screenDir(proj)
    val ndx = _sdx; val ndy = _sdy
    val px = -ndy; val py = ndx
    val k = 1.5f * ds

    // Its smoke, streaming back off the back of its head and wavering, and gold sparks off it
    Spirits.tailDir(ndx, ndy, 0.2f)
    Spirits.ghost(sb, sx - ndx * 14f * ds, sy - ndy * 14f * ds + 2f * ds, 9f * ds, Spirits._tdx, Spirits._tdy, 34f * ds,
      0f, 4f * ds, phase * 1.5, false, 2.6f, JS_IR, JS_IG, JS_IB, 0.2f, 0.12f, 0.34f, 0.44f, 0.32f, 0.62f, a)
    var s = 0
    while (s < 2) {
      val t = loop(tick, 0.05, s * 0.5 + proj.id * 0.13)
      val lat = hash2(proj.id + 2, s) * (5f + 8f * t) * ds
      mote(sb, sx - ndx * (14f + t * 30f) * ds + px * lat, sy - ndy * (14f + t * 30f) * ds + py * lat - t * 6f * ds,
        (1.7f - t) * ds + 0.3f, G_IR, G_IG, G_IB, G_LR, 0.84f, 0.38f, (1f - t) * a)
      s += 1
    }
    faceFrame(sx - ndx * 7f * k, sy - ndy * 7f * k, ndx, ndy, k, 0.4f)
    // Its jaw snapping open and shut about the hinge
    val open = 0.2f + 0.16f * Math.sin(phase * 1.3).toFloat
    val oc = Math.cos(open).toFloat; val os = Math.sin(open).toFloat
    var i = 0
    while (i < 4) {
      val lx = JACKAL_JAW(i * 2) - 2f; val ly = JACKAL_JAW(i * 2 + 1) - 1.6f
      _jaw(i * 2) = 2f + lx * oc - ly * os; _jaw(i * 2 + 1) = 1.6f + lx * os + ly * oc
      i += 1
    }
    val gr = 0.95f; val gg = 0.76f; val gb = 0.28f
    val hr = 0.08f; val hg = 0.08f; val hb = 0.14f
    // Ink, then the gold rim, then its black: the far ear, the neck, the head, the snout and jaw, the ear
    var n = pts(JACKAL_EAR_FAR); fat(sb, n, 2.2f, JS_IR, JS_IG, JS_IB, a); fat(sb, n, 1f, gr * 0.8f, gg * 0.8f, gb * 0.8f, a)
    sb.fillPolygon(_gx, _gy, n, 0.04f, 0.04f, 0.07f, a)
    n = pts(JACKAL_NECK); fat(sb, n, 2.2f, JS_IR, JS_IG, JS_IB, a)
    n = pts(_jaw); fat(sb, n, 2.2f, JS_IR, JS_IG, JS_IB, a)
    n = pts(JACKAL_SNOUT); fat(sb, n, 2.2f, JS_IR, JS_IG, JS_IB, a)
    n = ovalPts(-2f, -1f, 7f, 6f, 0f, 12); System.arraycopy(_gx, 0, _crX, 0, 12); System.arraycopy(_gy, 0, _crY, 0, 12)
    fat(sb, n, 2.2f, JS_IR, JS_IG, JS_IB, a)
    n = pts(JACKAL_EAR); fat(sb, n, 2.2f, JS_IR, JS_IG, JS_IB, a)
    n = pts(JACKAL_NECK); fat(sb, n, 1f, gr, gg, gb, a)
    n = pts(_jaw); fat(sb, n, 1f, gr, gg, gb, a)
    n = pts(JACKAL_SNOUT); fat(sb, n, 1f, gr, gg, gb, a)
    Shafts.fillFat(sb, _crX, _crY, 12, 1f, gr, gg, gb, a)
    n = pts(JACKAL_EAR); fat(sb, n, 1f, gr, gg, gb, a)
    // The mouth: dark red between the jaws, white fangs
    _polyXs4(0) = fx(2f, 1.2f); _polyYs4(0) = fy(2f, 1.2f)
    _polyXs4(1) = fx(12.6f, 0.6f); _polyYs4(1) = fy(12.6f, 0.6f)
    _polyXs4(2) = fx(_jaw(4), _jaw(5) - 1f); _polyYs4(2) = fy(_jaw(4), _jaw(5) - 1f)
    _polyXs4(3) = fx(_jaw(6), _jaw(7) - 1f); _polyYs4(3) = fy(_jaw(6), _jaw(7) - 1f)
    sb.fillPolygon(_polyXs4, _polyYs4, 4, 0.5f, 0.06f, 0.1f, a)
    n = pts(JACKAL_NECK); sb.fillPolygon(_gx, _gy, n, hr, hg, hb, a)
    n = pts(_jaw); sb.fillPolygon(_gx, _gy, n, hr, hg, hb, a)
    n = pts(JACKAL_SNOUT); sb.fillPolygon(_gx, _gy, n, hr, hg, hb, a)
    sb.fillPolygon(_crX, _crY, 12, hr, hg, hb, a)
    n = pts(JACKAL_EAR); sb.fillPolygon(_gx, _gy, n, hr, hg, hb, a)
    n = pts(JACKAL_EAR_IN); sb.fillPolygon(_gx, _gy, n, 0.72f, 0.5f, 0.18f, a)
    var t = 0
    while (t < 2) {
      val tx = 10.6f - t * 4.2f
      _polyXs4(0) = fx(tx, 0.8f); _polyYs4(0) = fy(tx, 0.8f)
      _polyXs4(1) = fx(tx - 1.6f, 0.8f); _polyYs4(1) = fy(tx - 1.6f, 0.8f)
      _polyXs4(2) = fx(tx - 0.9f, 3.2f); _polyYs4(2) = fy(tx - 0.9f, 3.2f)
      sb.fillPolygon(_polyXs4, _polyYs4, 3, 1f, 0.98f, 0.9f, a)
      t += 1
    }
    // A blue sheen along the top of the head and snout
    gLine(sb, -6.4f, -5.2f, 0.6f, -5.6f, 1.7f, 0.28f, 0.32f, 0.56f, a)
    gLine(sb, 2.4f, -3.1f, 12.4f, -1.4f, 1.3f, 0.28f, 0.32f, 0.56f, a)
    // His collar: bands of gold and lapis round the neck
    var c = 0
    while (c < 3) {
      val y = 4.6f + c * 2f
      gLine(sb, -8.8f + c * 0.25f, y, -0.6f - c * 0.4f, y + 0.8f, 1.7f, if ((c & 1) == 0) gr else L_R,
        if ((c & 1) == 0) gg else L_G, if ((c & 1) == 0) gb else L_B, a)
      c += 1
    }
    // The eye, burning gold under a scowling brow, its kohl line running back; the nose
    n = ovalPts(3.6f, -1.9f, 2.4f, 1.3f, -0.15f, 8)
    sb.fillPolygon(_gx, _gy, n, 1f, 0.86f, 0.3f, a)
    gDot(sb, 4.3f, -1.9f, 0.6f, 1f, 0.7f, 0.08f, 0.04f, a, 6)
    gLine(sb, 0.6f, -4.2f, 6.2f, -2.8f, 1.2f, gr, gg, gb, a)
    gLine(sb, 1.4f, -1.5f, -3.2f, -0.8f, 1f, gr, gg, gb, a)
    gDot(sb, 14f, -0.4f, 1.2f, 1f, 0.02f, 0.02f, 0.03f, a, 6)
  }

  // ═══════════════════════════════════════════════════════════════
  //  The Yokai
  // ═══════════════════════════════════════════════════════════════
  // Foxfire: ink, deep blue, middle, white-hot
  private final val FX_IR = 0.03f; private final val FX_IG = 0.06f; private final val FX_IB = 0.3f
  private final val FX_DR = 0.16f; private final val FX_DG = 0.34f; private final val FX_DB = 0.98f
  private final val FX_R = 0.4f; private final val FX_G = 0.78f; private final val FX_B = 1f
  private final val FX_LR = 0.9f; private final val FX_LG = 1f; private final val FX_LB = 1f

  /** The foxfire's two ears, pricked up off the top of its head (`R` across on (x, y)), leaning back from the
    * way it goes: inked, deep blue, white-hot inside. */
  private def foxEars(sb: ShapeBatch, x: Float, y: Float, R: Float, ndx: Float, ds: Float, a: Float): Unit = {
    val lean = clampF(-ndx * 2.4f, -2.4f, 2.4f) * ds
    var e = -1
    while (e <= 1) {
      val bx = x + e * R * 0.5f; val by = y - R * 0.58f
      _polyXs4(0) = bx - R * 0.42f; _polyYs4(0) = by + R * 0.12f
      _polyXs4(1) = bx + R * 0.42f; _polyYs4(1) = by + R * 0.12f
      _polyXs4(2) = bx + e * R * 0.16f + lean; _polyYs4(2) = by - R * 0.86f
      Shafts.fillFat(sb, _polyXs4, _polyYs4, 3, 2f, FX_IR, FX_IG, FX_IB, a)
      sb.fillPolygon(_polyXs4, _polyYs4, 3, FX_DR, FX_DG, FX_DB, a)
      _polyXs4(0) = bx - R * 0.18f; _polyYs4(0) = by + R * 0.02f
      _polyXs4(1) = bx + R * 0.18f; _polyYs4(1) = by + R * 0.02f
      _polyXs4(2) = bx + e * R * 0.1f + lean * 0.7f; _polyYs4(2) = by - R * 0.52f
      sb.fillPolygon(_polyXs4, _polyYs4, 3, FX_LR, FX_LG, FX_LB, a)
      e += 2
    }
  }

  /**
   * The Yokai's mystic bolt: kitsune-bi, the foxfire she carries — a fox spirit of blue flame, its round
   * head on the hitbox with two fox's ears pricked up off it and two sly slits of eyes, its body a tongue of
   * flame streaming back and up, curling as it burns, and two lesser flames following in its wake. The tail
   * is what is behind it less a little, lifted: at no heading has it nowhere to go.
   */
  private[projectiles] def drawFoxfire(proj: Projectile, sx: Float, sy: Float, sb: ShapeBatch, tick: Int): Unit = {
    val phase = (tick + proj.id * 31) * 0.35
    computeAllDynamics(proj, 0.3f, 0.55f, 1f, phase)
    val a = dynAlpha
    val ds = Math.min(dynScale, 1.3f)
    screenDir(proj)
    val ndx = _sdx; val ndy = _sdy
    Spirits.tailDir(ndx, ndy, 0.5f)
    val tdx = Spirits._tdx; val tdy = Spirits._tdy
    // Which way the tail curls: always up the screen, or over to one side where it stands upright
    val curlSign = if (tdx > 0.05f) -1f else 1f
    val R = 9.4f * ds

    // The lesser flames, following either side of its wake and bobbing
    var w = 0
    while (w < 2) {
      val side = if (w == 0) 1f else -1f
      val back = (19f + 6f * w) * ds
      val bob = Math.sin(phase * 1.1 + w * 2.4).toFloat * 2.2f * ds
      val wx = sx - ndx * back - ndy * side * 8f * ds
      val wy = sy - ndy * back + ndx * side * 8f * ds * 0.7f + bob - 3f * ds
      Spirits.fire(sb, wx, wy, (4f - 0.6f * w) * ds, tdx, tdy, (12f - 2f * w) * ds, curlSign * 2.6f * ds, 0f,
        phase * 1.6 + 1.7 + w * 2.0, false, 2.2f, FX_IR, FX_IG, FX_IB, FX_DR, FX_DG, FX_DB, FX_R, FX_G, FX_B,
        FX_LR, FX_LG, FX_LB, a)
      w += 1
    }
    // Its ears pricked up off the top of its head (behind it, unless its tail rises across where they are)
    val earsOver = tdy < -0.55f
    if (!earsOver) foxEars(sb, sx, sy, R, ndx, ds, a)
    // Its body of flame, then its face: two sly slits of eyes looking the way it goes, a red kitsune mark
    Spirits.fire(sb, sx, sy, R, tdx, tdy, 32f * ds, curlSign * 7f * ds, 2.6f * ds, phase * 1.3, true, 2.8f,
      FX_IR, FX_IG, FX_IB, FX_DR, FX_DG, FX_DB, FX_R, FX_G, FX_B, FX_LR, FX_LG, FX_LB, a)
    if (earsOver) foxEars(sb, sx, sy, R, ndx, ds, a)
    val look = clampF(ndx, -1f, 1f) * R * 0.18f
    var e = -1
    while (e <= 1) {
      val ex = sx + e * R * 0.36f + look; val ey = sy - R * 0.08f
      sb.strokeLine(ex - R * 0.2f, ey - e * R * 0.06f, ex + R * 0.2f, ey + e * R * 0.06f, 1.9f * ds, FX_IR, FX_IG, FX_IB, a)
      sb.strokeLine(ex + e * R * 0.1f, ey + R * 0.2f, ex + e * R * 0.28f, ey + R * 0.32f, 1.2f * ds, 0.95f, 0.2f, 0.3f, a)
      e += 2
    }
  }

  private final val OFUDA_ROWS = 6
  private final val OF_HALF = 5.2f
  private final val OF_TOP = 12f
  private var _ofPhase = 0.0

  /** The talisman's flutter: how far across a point `y` down it has been blown. */
  @inline private def flutter(y: Float): Float =
    Math.sin(_ofPhase * 2.2 + y * 0.32).toFloat * 1.9f * ((y + OF_TOP) / (2f * OF_TOP))

  private var _ofS = 0f; private var _ofC = 1f
  /** As [[flutter]], for a `y` whose (cos, sin) of `y` 0.32 are (cy, sy): no sine of its own. */
  @inline private def flutterAt(y: Float, cy: Float, sy: Float): Float =
    (_ofS * cy + _ofC * sy) * 1.9f * ((y + OF_TOP) / (2f * OF_TOP))
  // (cos, sin) of 0.32 y at the rows of the whole talisman and of its band, worked out once
  private def rowTrig(y0: Float, y1: Float, cos: Boolean): Array[Float] = Array.tabulate(OFUDA_ROWS) { i =>
    val y = (y0 + (y1 - y0) * i / (OFUDA_ROWS - 1)) * 0.32
    (if (cos) Math.cos(y) else Math.sin(y)).toFloat
  }
  private val ROW_C = rowTrig(-OF_TOP, OF_TOP, true); private val ROW_S = rowTrig(-OF_TOP, OF_TOP, false)
  private val BAND_C = rowTrig(-OF_TOP, -7.6f, true); private val BAND_S = rowTrig(-OF_TOP, -7.6f, false)

  /** The talisman's outline `e` out from its edges into _gx/_gy, as a ribbon (its left edge down, its right
    * edge up), the rows from `y0` to `y1` (whose cos and sin of 0.32 y are `rc`, `rs`). */
  private def ofudaPts(e: Float, y0: Float, y1: Float, rc: Array[Float], rs: Array[Float]): Int = {
    val n = 2 * OFUDA_ROWS
    var i = 0
    while (i < OFUDA_ROWS) {
      val y = y0 + (y1 - y0) * i / (OFUDA_ROWS - 1)
      val f = flutterAt(y, rc(i), rs(i))
      _gx(i) = fx(-OF_HALF - e + f, y); _gy(i) = fy(-OF_HALF - e + f, y)
      _gx(n - 1 - i) = fx(OF_HALF + e + f, y); _gy(n - 1 - i) = fy(OF_HALF + e + f, y)
      i += 1
    }
    n
  }

  /** A brush stroke on the talisman, from (x0, y0) to (x1, y1), following its flutter. */
  private def brush(sb: ShapeBatch, x0: Float, y0: Float, x1: Float, y1: Float, w: Float,
                    r: Float, g: Float, b: Float, a: Float): Unit = {
    val ax = x0 + flutter(y0); val bx = x1 + flutter(y1)
    sb.strokeLine(fx(ax, y0), fy(ax, y0), fx(bx, y1), fy(bx, y1), w * _fk, r, g, b, a)
  }

  /**
   * The Yokai's Binding Talisman: an ofuda, a paper talisman, inked round, its top a band of vermilion, brushed with a
   * charm in bold black and stamped with a red seal, fluttering as it flies (lit down its near edge, in shade
   * down its far one), with blue foxfire sparks in its wake.
   */
  private[projectiles] def drawOfuda(proj: Projectile, sx: Float, sy: Float, sb: ShapeBatch, tick: Int): Unit = {
    val phase = (tick + proj.id * 37) * 0.35
    computeAllDynamics(proj, 0.95f, 0.3f, 0.3f, phase)
    val a = dynAlpha
    val ds = Math.min(dynScale, 1.3f)
    screenDir(proj)
    val ndx = _sdx; val ndy = _sdy
    val k = 1.45f * ds
    _ofPhase = phase

    // Foxfire sparks in its wake
    var s = 0
    while (s < 3) {
      val t = loop(tick, 0.045, s / 3.0 + proj.id * 0.21)
      val lat = hash2(proj.id + 6, s) * (4f + 8f * t) * ds
      mote(sb, sx - ndx * (12f + t * 32f) * ds - ndy * lat, sy - ndy * (12f + t * 32f) * ds + ndx * lat - t * 5f * ds,
        (2.2f - 1.3f * t) * ds, FX_IR, FX_IG, FX_IB, 0.5f, 0.82f, 1f, (1f - t) * a)
      s += 1
    }
    // Leaning into its flight and turning slowly as it flutters
    frame(sx, sy, clampF(ndx, -1f, 1f) * 0.35f + Math.sin(phase * 0.4).toFloat * 0.15f, k)
    // Its ink, the paper lit down its near edge, the vermilion band across its top
    _ofS = Math.sin(phase * 2.2).toFloat; _ofC = Math.cos(phase * 2.2).toFloat
    var n = ofudaPts(1.9f / k, -OF_TOP - 1.9f / k, OF_TOP + 1.9f / k, ROW_C, ROW_S)
    sb.fillRibbon(_gx, _gy, n, 0.16f, 0.05f, 0.04f, a)
    n = ofudaPts(0f, -OF_TOP, OF_TOP, ROW_C, ROW_S)
    sb.fillRibbonGradient(_gx, _gy, n, 1f, 0.98f, 0.9f, a, 0.84f, 0.76f, 0.6f, a)
    n = ofudaPts(0f, -OF_TOP, -7.6f, BAND_C, BAND_S)
    sb.fillRibbon(_gx, _gy, n, 0.88f, 0.16f, 0.12f, a)
    brush(sb, -3.2f, -6.2f, 3.2f, -6.2f, 0.7f, 0.88f, 0.16f, 0.12f, a)
    // The charm: a stroke down it with strokes across
    brush(sb, 0f, -5.4f, 0.3f, 5.6f, 2f, 0.06f, 0.05f, 0.05f, a)
    brush(sb, -2.6f, -3.4f, 2.6f, -3.8f, 1.6f, 0.06f, 0.05f, 0.05f, a)
    brush(sb, -2.3f, -0.4f, 2.3f, 0.2f, 1.5f, 0.06f, 0.05f, 0.05f, a)
    brush(sb, -2.2f, 2.6f, -0.2f, 4.4f, 1.3f, 0.06f, 0.05f, 0.05f, a)
    brush(sb, 2.3f, 2.4f, 0.6f, 4.6f, 1.3f, 0.06f, 0.05f, 0.05f, a)
    // The red seal stamped under it, a square with a pale mark in it
    val sy0 = 8.6f; val sx0 = flutter(sy0)
    _polyXs4(0) = fx(sx0 - 2.2f, sy0 - 2.1f); _polyYs4(0) = fy(sx0 - 2.2f, sy0 - 2.1f)
    _polyXs4(1) = fx(sx0 + 2.2f, sy0 - 2.1f); _polyYs4(1) = fy(sx0 + 2.2f, sy0 - 2.1f)
    _polyXs4(2) = fx(sx0 + 2.2f, sy0 + 2.1f); _polyYs4(2) = fy(sx0 + 2.2f, sy0 + 2.1f)
    _polyXs4(3) = fx(sx0 - 2.2f, sy0 + 2.1f); _polyYs4(3) = fy(sx0 - 2.2f, sy0 + 2.1f)
    sb.fillPolygon(_polyXs4, _polyYs4, 4, 0.86f, 0.12f, 0.12f, a)
    gLine(sb, sx0 - 1f, sy0 - 0.8f, sx0 + 1f, sy0 + 0.8f, 0.8f, 1f, 0.86f, 0.78f, a)
  }

  // ═══════════════════════════════════════════════════════════════
  //  The Djinn
  // ═══════════════════════════════════════════════════════════════
  private val LAMP_SPOUT = Array(-5f, -1.8f, -14.8f, -6f, -15.6f, -4.2f, -6f, 2.6f)
  private val LAMP_FOOT = Array(-2.8f, 3.6f, 2.8f, 3.6f, 3.9f, 6.4f, -3.9f, 6.4f)
  private val LAMP_LID = Array(-3.6f, -3.4f, 3.6f, -3.4f, 2.4f, -6f, 0f, -6.8f, -2.4f, -6f)
  private val LAMP_PARTS = Array(LAMP_SPOUT, LAMP_FOOT, LAMP_LID)
  // The three puffs of the cloud the lamp's smoke billows into: across the plume, along it, up, and how big
  private val CLOUD_Q = Array(0.55f, -0.6f, 0f)
  private val CLOUD_U = Array(0f, -0.2f, -0.7f)
  private val CLOUD_UP = Array(0f, 0f, -0.2f)
  private val CLOUD_R = Array(0.8f, 0.7f, 0.66f)
  // The Djinn's smoke: ink, deep, lit
  private final val DJ_IR = 0.12f; private final val DJ_IG = 0.06f; private final val DJ_IB = 0.32f
  private final val DJ_DR = 0.44f; private final val DJ_DG = 0.32f; private final val DJ_DB = 0.9f
  private final val DJ_LR = 0.8f; private final val DJ_LG = 0.74f; private final val DJ_LB = 1f

  /**
   * The Djinn's mystic bolt: the lamp itself, gold and glossy, its ruby on its lid, its handle to the front,
   * pouring out of its spout the Djinn's own violet smoke: an inked plume narrowing to the spout and
   * billowing into a cloud of three puffs behind it (flat tones, the one toward the light lit), gold sparkles in it.
   */
  private[projectiles] def drawGenieLamp(proj: Projectile, sx: Float, sy: Float, sb: ShapeBatch, tick: Int): Unit = {
    val phase = (tick + proj.id * 41) * 0.35
    computeAllDynamics(proj, 0.45f, 0.45f, 1f, phase)
    val a = dynAlpha
    val ds = Math.min(dynScale, 1.3f)
    screenDir(proj)
    val ndx = _sdx; val ndy = _sdy
    val k = 1.55f * ds
    val cx = sx; val cy = sy + Math.sin(phase * 0.6).toFloat * 1.2f * ds

    faceFrame(cx, cy, ndx, ndy, k, 0.3f)
    // The smoke: a plume from the spout to a puff behind and above it, billowing
    val tipX = fx(-15.4f, -5.2f); val tipY = fy(-15.4f, -5.2f)
    Spirits.tailDir(ndx, ndy, 0.55f)
    val R = 9f * ds * (1f + 0.08f * Math.sin(phase * 0.9).toFloat)
    val pX = tipX + Spirits._tdx * 30f * ds; val pY = tipY + Spirits._tdy * 30f * ds
    val dx0 = tipX - pX; val dy0 = tipY - pY
    val L = Math.max(1f, Math.sqrt(dx0 * dx0 + dy0 * dy0).toFloat)
    val ux = dx0 / L; val uy = dy0 / L
    val qx = -uy; val qy = ux
    // inked as one: the plume's ink and the cloud's, then the plume, then the cloud's puffs
    Spirits.inkTear(sb, pX, pY, R * 0.7f, ux, uy, L, L, R * 0.5f, R * 0.4f, phase * 1.2, false, 2.6f, DJ_IR, DJ_IG, DJ_IB, 0.95f * a)
    var c = 0
    while (c < 3) {
      val ox = (qx * CLOUD_Q(c) + ux * CLOUD_U(c)) * R; val oy = (qy * CLOUD_Q(c) + uy * CLOUD_U(c) + CLOUD_UP(c)) * R
      val rr = CLOUD_R(c) * R
      val m = lumpPts(pX + ox, pY + oy, rr + 1.3f, rr + 1.3f, 10, 0f, proj.id + c, 0.1f)
      sb.fillFan(pX + ox, pY + oy, _gx, _gy, m, DJ_IR, DJ_IG, DJ_IB, 0.95f * a)
      c += 1
    }
    var m = teardropPts(pX, pY, R * 0.7f, ux, uy, L, L, R * 0.5f, R * 0.4f, phase * 1.2, fine = false)
    sb.fillRibbon(_gx, _gy, m, DJ_DR, DJ_DG, DJ_DB, 0.95f * a)
    // the puffs in flat tones, the furthest back the deepest, the one toward the light lit
    c = 2
    while (c >= 0) {
      val ox = (qx * CLOUD_Q(c) + ux * CLOUD_U(c)) * R; val oy = (qy * CLOUD_Q(c) + uy * CLOUD_U(c) + CLOUD_UP(c)) * R
      val rr = CLOUD_R(c) * R
      m = lumpPts(pX + ox, pY + oy, rr, rr, 10, 0f, proj.id + c, 0.1f)
      val t = c * 0.5f
      sb.fillFan(pX + ox, pY + oy, _gx, _gy, m, mix(DJ_LR, DJ_DR, t), mix(DJ_LG, DJ_DG, t), mix(DJ_LB, DJ_DB, t), 0.95f * a)
      c -= 1
    }
    var g = 0
    while (g < 3) {
      val t = loop(tick, 0.035, g / 3.0 + proj.id * 0.19)
      val gx = mix(tipX, pX, t) + hash2(proj.id, g) * 5f * ds; val gy = mix(tipY, pY, t) + hash2(proj.id + 1, g) * 4f * ds
      Shafts.glint(sb, gx, gy, 5f * ds * Math.sin(t * Math.PI).toFloat, 1f, 0.9f, 0.5f, a)
      g += 1
    }
    // The lamp: spout, foot and lid inked as one with its body and its handle, then gold
    val iw = 1.9f
    var p = 0
    while (p < LAMP_PARTS.length) { val n = pts(LAMP_PARTS(p)); fat(sb, n, iw, G_IR, G_IG, G_IB, a); p += 1 }
    var n = ovalPts(0f, 0f, 8.4f, 4.8f, 0f, 14)
    fat(sb, n, iw, G_IR, G_IG, G_IB, a)
    val iwl = iw / k
    n = ringPts(10f, -0.6f, 3.6f + iwl, 3.6f + iwl, 1.8f + 2f * iwl, 1.8f + 2f * iwl, 10)
    sb.fillRibbon(_gx, _gy, n, G_IR, G_IG, G_IB, a)
    n = ringPts(10f, -0.6f, 3.6f, 3.6f, 1.8f, 1.8f, 10)
    sb.fillRibbon(_gx, _gy, n, G_SR, G_SG, G_SB, a)
    n = pts(LAMP_SPOUT); sb.fillPolygon(_gx, _gy, n, G_SR, G_SG, G_SB, a)
    n = pts(LAMP_FOOT); sb.fillPolygon(_gx, _gy, n, G_SR, G_SG, G_SB, a)
    n = pts(LAMP_LID); sb.fillPolygon(_gx, _gy, n, G_R, G_G, G_B, a)
    gLine(sb, -6f, -2.8f, -14.4f, -5.6f, 0.9f, G_LR, G_LG, G_LB, a)
    // Its body glossy: lit up toward the light, gold, deepening to its foot
    // (toward the light on screen, whichever way it faces)
    n = ovalPts(0f, 0f, 8.4f, 4.8f, 0f, 14)
    val ox = fx(0f, 0f); val oy = fy(0f, 0f)
    sb.fillFanShaded(ox + KEY_LIGHT_X * 3f * k, oy + KEY_LIGHT_Y * 2f * k, _gx, _gy, n, 0.55f, G_LR, G_LG, G_LB, a,
      G_R, G_G, G_B, a, G_SR, G_SG, G_SB, a)
    gLine(sb, -7f, 1.4f, 7f, 1.4f, 0.9f, 0.64f, 0.4f, 0.08f, a)
    sb.fillOval(ox + KEY_LIGHT_X * 3.4f * k, oy + KEY_LIGHT_Y * 3f * k, 2.8f * k, 0.9f * k, 1f, 1f, 0.95f, 0.95f * a, 7)
    // A ruby on its lid
    gDot(sb, 0f, -7f, 1.8f, 1.7f, G_IR, G_IG, G_IB, a, 8)
    gDot(sb, 0f, -7f, 1.3f, 1.2f, 0.88f, 0.12f, 0.22f, a, 8)
    gDot(sb, -0.4f, -7.4f, 0.5f, 0.45f, 1f, 0.9f, 0.9f, a, 6)
  }

  private final val TW_N = 8
  private val _twX = new Array[Float](TW_N); private val _twY = new Array[Float](TW_N)
  private val _twH = new Array[Float](TW_N)
  // Up its stations: the sway's phase (cos, sin of t 3.6) and the width (0.1 + 0.9 t^1.5), worked out once
  private val TW_C = Array.tabulate(TW_N)(i => Math.cos(i / (TW_N - 1f) * 3.6).toFloat)
  private val TW_S = Array.tabulate(TW_N)(i => Math.sin(i / (TW_N - 1f) * 3.6).toFloat)
  private val TW_W = Array.tabulate(TW_N) { i => val t = i / (TW_N - 1f); (0.1 + 0.9 * t * Math.sqrt(t)).toFloat }

  /** The twister's outline `e` out from its sides into _gx/_gy as a ribbon (its left side up, its right side
    * down), from its stations in _twX/_twY/_twH across the unit (qx, qy); `shift` moves it across. */
  private def twisterPts(e: Float, wk: Float, shift: Float, qx: Float, qy: Float): Int = {
    val n = 2 * TW_N
    var i = 0
    while (i < TW_N) {
      val h = _twH(i) * wk + e
      val cx = _twX(i) + qx * shift * _twH(i); val cy = _twY(i) + qy * shift * _twH(i)
      _gx(i) = cx - qx * h; _gy(i) = cy - qy * h
      _gx(n - 1 - i) = cx + qx * h; _gy(n - 1 - i) = cy + qy * h
      i += 1
    }
    n
  }

  /**
   * The Djinn's whirlwind: a twister of his own violet smoke, its foot on the hitbox, swaying in an S as it
   * spins, wide at its top under a cloud of three puffs, swirls of light wound round it travelling up it,
   * and gold sparkles going round it, those behind it first — the pull of it, for what it drags in toward
   * whoever it strikes.
   */
  private[projectiles] def drawDjinnWhirl(proj: Projectile, sx: Float, sy: Float, sb: ShapeBatch, tick: Int): Unit = {
    val phase = (tick + proj.id * 41) * 0.35
    computeAllDynamics(proj, 0.55f, 0.45f, 1f, phase)
    val a = dynAlpha
    val ds = Math.min(dynScale, 1.3f)
    screenDir(proj)
    val ndx = _sdx; val ndy = _sdy
    // Tall, its top leaning back the way it came
    val H = 36f * ds
    val R = 14f * ds
    val footX = sx; val footY = sy + 3f * ds
    val topX = sx - ndx * 8f * ds; val topY = sy - H
    val ax0 = topX - footX; val ay0 = topY - footY
    val al = Math.sqrt(ax0 * ax0 + ay0 * ay0).toFloat
    val ax = ax0 / al; val ay = ay0 / al
    val qx = -ay; val qy = ax
    val spin = (phase * 0.9).toFloat
    val pc = Math.cos(phase * 1.1).toFloat; val ps = Math.sin(phase * 1.1).toFloat
    var i = 0
    while (i < TW_N) {
      val t = i / (TW_N - 1f)
      val sw = (ps * TW_C(i) + pc * TW_S(i)) * 3.2f * ds * t
      _twX(i) = footX + ax0 * t + qx * sw; _twY(i) = footY + ay0 * t + qy * sw
      _twH(i) = R * TW_W(i)
      i += 1
    }

    // The sparkles going round it, those behind it first
    var s = 0
    while (s < 3) {
      val th = spin * 1.3f + s * 2.094f
      if (Math.sin(th) < 0) {
        val j = 2 + s * 2
        val rr = _twH(j) * 1.35f
        Shafts.glint(sb, _twX(j) + Math.cos(th).toFloat * rr, _twY(j) + Math.sin(th).toFloat * rr * 0.34f, 4.4f * ds,
          1f, 0.86f, 0.42f, 0.8f * a)
      }
      s += 1
    }
    // The funnel: inked, lit down its near side, a stripe of light down it
    val iw = 1.4f
    var n = twisterPts(iw, 1f, 0f, qx, qy)
    sb.fillRibbon(_gx, _gy, n, DJ_IR, DJ_IG, DJ_IB, 0.95f * a)
    val mx = _twX(TW_N - 1); val my = _twY(TW_N - 1); val mr = _twH(TW_N - 1)
    sb.fillOval(mx, my, mr + iw, mr * 0.34f + iw, DJ_IR, DJ_IG, DJ_IB, 0.95f * a, 14)
    n = twisterPts(0f, 1f, 0f, qx, qy)
    // its first run is the side -(qx, qy): the left of it, toward the light
    sb.fillRibbonGradient(_gx, _gy, n, 0.7f, 0.62f, 1f, a, DJ_DR, DJ_DG, DJ_DB, a)
    n = twisterPts(0f, 0.3f, -0.45f, qx, qy)
    sb.fillRibbon(_gx, _gy, n, DJ_LR, DJ_LG, DJ_LB, 0.9f * a)
    // Its mouth at the top, the dark of the whirl down inside it
    sb.fillOval(mx, my, mr, mr * 0.34f, 0.8f, 0.74f, 1f, a, 14)
    sb.fillOval(mx + mr * 0.08f, my + mr * 0.04f, mr * 0.78f, mr * 0.24f, 0.28f, 0.16f, 0.62f, a, 12)
    // Swirls wound round it, travelling up it as it spins
    var w = 0
    while (w < 3) {
      val h = (spin * 0.12f + w / 3f) % 1f
      val at = h * (TW_N - 1.001f)
      val j = at.toInt; val f = at - j
      val cxw = mix(_twX(j), _twX(j + 1), f); val cyw = mix(_twY(j), _twY(j + 1), f)
      val rw = mix(_twH(j), _twH(j + 1), f)
      val fade = Math.min(1f, Math.min(h * 6f, (1f - h) * 4f))
      sb.strokeArc(cxw, cyw, rw * 0.96f, rw * 0.32f, 0.35f, 2.45f, (1.4f + 2f * h) * ds, 0.26f, 0.14f, 0.62f, fade * a, 6)
      w += 1
    }
    // Wind whipping round it
    var c = 0
    while (c < 2) {
      val j = if (c == 0) 3 else 6
      val rr = _twH(j) * 1.5f + 3f * ds
      sb.strokeArc(_twX(j), _twY(j), rr, rr * 0.34f, spin * 1.4f + c * 2.6f, 1.9f, 2f * ds, 0.94f, 0.92f, 1f, 0.9f * a, 7)
      c += 1
    }
    // and the sparkles in front of it
    s = 0
    while (s < 3) {
      val th = spin * 1.3f + s * 2.094f
      if (Math.sin(th) >= 0) {
        val j = 2 + s * 2
        val rr = _twH(j) * 1.35f
        Shafts.glint(sb, _twX(j) + Math.cos(th).toFloat * rr, _twY(j) + Math.sin(th).toFloat * rr * 0.34f, 5.8f * ds,
          1f, 0.9f, 0.46f, a)
      }
      s += 1
    }
  }

  // ═══════════════════════════════════════════════════════════════
  //  The Runesmith
  // ═══════════════════════════════════════════════════════════════
  private val STONE = Array(-6.8f, -6.6f, -4.6f, -8.8f, 4.8f, -8.8f, 6.8f, -6.8f, 6.8f, 6.6f, 4.6f, 8.8f, -4.8f, 8.8f, -6.8f, 6.8f)
  // Its bevels: the near ones (top and left) and the far ones (right and bottom), in convex pieces
  private val BEVEL_NEAR = Array(
    Array(-4.6f, -8.8f, 4.8f, -8.8f, 4.1f, -7.2f, -3.9f, -7.2f),
    Array(-6.8f, -6.6f, -4.6f, -8.8f, -3.9f, -7.2f, -5.2f, -5.9f),
    Array(-6.8f, -6.6f, -5.2f, -5.9f, -5.2f, 6.2f, -6.8f, 6.8f))
  private val BEVEL_FAR = Array(
    Array(5.2f, -6.2f, 6.8f, -6.8f, 6.8f, 6.6f, 5.2f, 5.9f),
    Array(-4.1f, 7.2f, 3.9f, 7.2f, 4.6f, 8.8f, -4.8f, 8.8f),
    Array(3.9f, 7.2f, 5.2f, 5.9f, 6.8f, 6.6f, 4.6f, 8.8f))
  // Five runes of the elder futhark, as strokes (x0, y0, x1, y1, ...): fehu, algiz, wunjo, tiwaz, sowilo
  private val RUNES: Array[Array[Float]] = Array(
    Array(-1.6f, -5.4f, -1.6f, 5.6f, -1.6f, -2.6f, 2.8f, -5.6f, -1.6f, 0.8f, 2.8f, -2.4f),
    Array(0f, -5.6f, 0f, 5.6f, 0f, -0.4f, -3.6f, -5f, 0f, -0.4f, 3.6f, -5f),
    Array(-1.8f, -5.6f, -1.8f, 5.6f, -1.8f, -5.6f, 2.6f, -2.8f, 2.6f, -2.8f, -1.8f, 0f),
    Array(0f, -5.6f, 0f, 5.6f, -3.8f, -1.8f, 0f, -5.6f, 0f, -5.6f, 3.8f, -1.8f),
    Array(2.6f, -5.6f, -2.4f, -0.8f, -2.4f, -0.8f, 2.4f, 0.8f, 2.4f, 0.8f, -2.6f, 5.6f)
  )

  /**
   * The Runesmith's rune bolt: one of his runestones, a tablet of dark blue slate inked round, bevelled (its
   * edges toward the light lit, the others in shade, whichever way up it has tumbled), chipped, a rune of the
   * elder futhark cut into it and blazing cyan, tumbling as it flies with chips of slate and cyan sparks off
   * it. Each stone has its own rune.
   */
  private[projectiles] def drawRunestone(proj: Projectile, sx: Float, sy: Float, sb: ShapeBatch, tick: Int): Unit = {
    val phase = (tick + proj.id * 23) * 0.35
    computeAllDynamics(proj, 0.35f, 0.9f, 1f, phase)
    val a = dynAlpha
    val ds = Math.min(dynScale, 1.3f)
    screenDir(proj)
    val ndx = _sdx; val ndy = _sdy
    val px = -ndy; val py = ndx
    val k = 1.55f * ds
    val dir = if (ndx < 0f) -1f else 1f

    // Chips of slate and sparks of the rune falling behind
    var c = 0
    while (c < 4) {
      val t = loop(tick, 0.05, c / 4.0 + proj.id * 0.29)
      val lat = hash2(proj.id + 8, c) * (4f + 9f * t) * ds
      val gx = sx - ndx * (12f + t * 34f) * ds + px * lat; val gy = sy - ndy * (12f + t * 34f) * ds + py * lat + t * t * 7f * ds
      if ((c & 1) == 0) {
        val gs = (2.1f - t) * ds + 0.5f
        sb.fillRect(gx - gs - 0.9f, gy - gs - 0.9f, gs * 2f + 1.8f, gs * 2f + 1.8f, 0.04f, 0.05f, 0.1f, 0.85f * (1f - t) * a)
        sb.fillRect(gx - gs, gy - gs, gs * 2f, gs * 2f, 0.4f, 0.46f, 0.58f, (1f - t) * a)
      } else Shafts.glint(sb, gx, gy, 5.6f * ds * (1f - t), 0.6f, 0.96f, 1f, (1f - t) * a)
      c += 1
    }
    val rot = (phase * 0.32).toFloat * dir
    frame(sx, sy, rot, k)
    // Which bevels face the light, as it has tumbled
    val cr = Math.cos(rot).toFloat
    val nearLit = cr > -0.2f
    // The stone: ink, slate, its bevels
    var n = pts(STONE)
    fat(sb, n, 2f, 0.03f, 0.04f, 0.09f, a)
    sb.fillPolygon(_gx, _gy, n, 0.3f, 0.36f, 0.48f, a)
    val lr = 0.56f; val lg = 0.64f; val lb = 0.78f
    val dr = 0.16f; val dg = 0.2f; val db = 0.3f
    fillAll(sb, BEVEL_NEAR, if (nearLit) lr else dr, if (nearLit) lg else dg, if (nearLit) lb else db, a)
    fillAll(sb, BEVEL_FAR, if (nearLit) dr else lr, if (nearLit) dg else lg, if (nearLit) db else lb, a)
    // A crack across a corner
    gLine(sb, 6.6f, -3.6f, 3.6f, -2f, 0.9f, 0.08f, 0.1f, 0.16f, a)
    gLine(sb, 3.6f, -2f, 3.4f, 0.4f, 0.8f, 0.08f, 0.1f, 0.16f, a)
    // The rune cut into it, blazing: a halo of its light, then its white-hot heart
    val rune = RUNES((proj.id & 0x7fffffff) % RUNES.length)
    val glow = 0.82f + 0.18f * Math.sin(phase * 1.5).toFloat
    var i = 0
    while (i < rune.length) {
      gLine(sb, rune(i), rune(i + 1), rune(i + 2), rune(i + 3), 3.4f, 0.12f, 0.62f * glow, 1f, 0.9f * a)
      i += 4
    }
    i = 0
    while (i < rune.length) {
      gLine(sb, rune(i), rune(i + 1), rune(i + 2), rune(i + 3), 1.5f, 0.78f, 1f, 1f, a)
      i += 4
    }
  }

  // ═══════════════════════════════════════════════════════════════
  //  The Alchemist
  // ═══════════════════════════════════════════════════════════════
  private val NECK = Array(-3f, -9.6f, 3f, -9.6f, 3.4f, -4.8f, -3.4f, -4.8f)
  private val CORK = Array(-3.8f, -13.2f, 3.8f, -13.2f, 3.3f, -9f, -3.3f, -9f)
  private val CONE = Array(-2.6f, -3.6f, 2.6f, -3.6f, 9.2f, 8.8f, -9.2f, 8.8f)
  private val CONE_ACID = Array(-3.7f, -1.2f, 3.7f, -1.2f, 7.9f, 7.6f, -7.9f, 7.6f)
  private val CONE_NECK = Array(-2.4f, -10.6f, 2.4f, -10.6f, 2.4f, -3.2f, -2.4f, -3.2f)
  private val STOPPER = Array(-3.2f, -14f, 3.2f, -14f, 2.8f, -10.2f, -2.8f, -10.2f)
  // Glass and its ink
  private final val GL_IR = 0.08f; private final val GL_IG = 0.06f; private final val GL_IB = 0.14f
  private final val GL_R = 0.8f; private final val GL_G = 0.92f; private final val GL_B = 0.98f

  /**
   * The Alchemist's explosive potion: a round-bottomed flask brimming with glowing orange, corked, its fuse
   * fizzing out of the cork, tumbling end over end — bubbles boiling up in it, a hard shine on its glass, a
   * puff or two of smoke left behind.
   */
  private[projectiles] def drawExplosivePotion(proj: Projectile, sx: Float, sy: Float, sb: ShapeBatch, tick: Int): Unit = {
    val phase = (tick + proj.id * 37) * 0.35
    computeAllDynamics(proj, 1f, 0.5f, 0.15f, phase)
    val a = dynAlpha
    val ds = Math.min(dynScale, 1.3f)
    screenDir(proj)
    val ndx = _sdx; val ndy = _sdy
    val k = 1.5f * ds
    val dir = if (ndx < 0f) -1f else 1f

    // Smoke left behind it
    var p = 0
    while (p < 2) {
      val t = loop(tick, 0.04, p / 2.0 + proj.id * 0.31)
      puff(sb, sx - ndx * (16f + t * 26f) * ds, sy - ndy * (16f + t * 26f) * ds - t * 10f * ds, (3f + 4f * t) * ds,
        proj.id + p, 0.16f, 0.14f, 0.16f, 0.82f, 0.8f, 0.78f, 0.46f, 0.44f, 0.46f, (1f - t) * 0.9f * a)
      p += 1
    }
    val rot = (phase * 0.36).toFloat * dir
    frame(sx, sy, rot, k)
    val bx = fx(0f, 2.6f); val by = fy(0f, 2.6f)
    val br = 8.2f * k
    // Ink: the neck, the cork, the bulb
    var n = pts(NECK); fat(sb, n, 2f, GL_IR, GL_IG, GL_IB, a)
    n = pts(CORK); fat(sb, n, 2f, GL_IR, GL_IG, GL_IB, a)
    sb.fillOval(bx, by, br + 2f, br + 2f, GL_IR, GL_IG, GL_IB, a, 16)
    // The fuse, out of the cork
    val f0x = fx(0.6f, -13.2f); val f0y = fy(0.6f, -13.2f)
    val f1x = fx(1.8f, -15.8f); val f1y = fy(1.8f, -15.8f)
    val f2x = fx(4.2f, -17f); val f2y = fy(4.2f, -17f)
    _pvX(0) = f0x; _pvY(0) = f0y; _pvX(1) = f1x; _pvY(1) = f1y; _pvX(2) = f2x; _pvY(2) = f2y
    sb.strokePolylineTapered(_pvX, _pvY, 3, 3.6f * ds, 3f * ds, GL_IR, GL_IG, GL_IB, a, a)
    sb.strokePolylineTapered(_pvX, _pvY, 3, 1.6f * ds, 1.2f * ds, 0.86f, 0.74f, 0.5f, a, a)
    // The glass, the cork
    n = pts(NECK); sb.fillPolygon(_gx, _gy, n, GL_R, GL_G, GL_B, a)
    n = pts(CORK); sb.fillPolygon(_gx, _gy, n, 0.7f, 0.48f, 0.26f, a)
    gLine(sb, -3.5f, -11.6f, 3.5f, -11.6f, 1.1f, 0.46f, 0.28f, 0.12f, a)
    sb.fillOval(bx, by, br, br, GL_R, GL_G, GL_B, a, 16)
    // The potion brimming in it, white-hot at its heart toward the light, red at its rim
    val pr = br * 0.86f
    val slosh = 1f + 0.03f * Math.sin(phase * 1.4).toFloat
    n = lumpPts(bx, by + br * 0.06f, pr * slosh, pr / slosh, 14, 0f, proj.id, 0.035f)
    val hot = 0.92f + 0.08f * Math.sin(phase * 2.1).toFloat
    sb.fillFanShaded(bx + KEY_LIGHT_X * pr * 0.28f, by + KEY_LIGHT_Y * pr * 0.2f, _gx, _gy, n, 0.55f,
      1f, 0.96f * hot, 0.6f * hot, a, 1f, 0.56f, 0.12f, a, 0.8f, 0.16f, 0.06f, a)
    // Bubbles boiling up in it
    var b = 0
    while (b < 3) {
      val t = loop(tick, 0.06, b / 3.0 + proj.id * 0.13)
      val ox = hash2(proj.id + 5, b) * pr * 0.5f
      val oy = pr * (0.6f - 1.1f * t)
      sb.fillOval(bx + ox, by + oy, (0.9f + 0.6f * t) * ds, (0.9f + 0.6f * t) * ds, 1f, 0.95f, 0.72f, 0.9f * a, 6)
      b += 1
    }
    // The shine on the glass, up toward the light whichever way it has turned
    sb.strokeArc(bx, by, br * 0.74f, br * 0.74f, 3.55f, 0.95f, 1.9f * ds, 1f, 1f, 1f, 0.95f * a, 4)
    sb.fillOval(bx + KEY_LIGHT_X * br * 0.2f, by + KEY_LIGHT_Y * br * 0.66f, 1.1f * ds, 1.1f * ds, 1f, 1f, 1f, 0.9f * a, 6)
    // The fuse fizzing
    val fz = 0.7f + 0.3f * Math.abs(Math.sin(phase * 3.1)).toFloat
    Shafts.glint(sb, f2x, f2y, 7.5f * ds * fz, 1f, 0.84f, 0.3f, a)
    sb.fillOval(f2x, f2y, 1.6f * ds, 1.6f * ds, 1f, 1f, 0.86f, a, 6)
    var s = 0
    while (s < 2) {
      val t = loop(tick, 0.09, s * 0.5 + proj.id * 0.37)
      val ang = -1.3f + hash2(proj.id + 9, s + (tick / 11)) * 1.2f
      Shafts.glint(sb, f2x + Math.cos(ang).toFloat * t * 9f * ds, f2y + Math.sin(ang).toFloat * t * 9f * ds,
        3.4f * ds * (1f - t), 1f, 0.7f, 0.2f, (1f - t) * a)
      s += 1
    }
  }

  /**
   * The Alchemist's acid flask: a conical flask of glowing green acid, stoppered, a skull and crossbones on it
   * for what it is, tumbling, bubbling, fuming green from round its stopper and dripping acid behind it.
   */
  private[projectiles] def drawAcidFlask(proj: Projectile, sx: Float, sy: Float, sb: ShapeBatch, tick: Int): Unit = {
    val phase = (tick + proj.id * 41) * 0.35
    computeAllDynamics(proj, 0.5f, 1f, 0.25f, phase)
    val a = dynAlpha
    val ds = Math.min(dynScale, 1.3f)
    screenDir(proj)
    val ndx = _sdx; val ndy = _sdy
    val px = -ndy; val py = ndx
    val k = 1.5f * ds
    val dir = if (ndx < 0f) -1f else 1f

    // Fumes rising off it and drips of acid falling behind
    var f = 0
    while (f < 2) {
      val t = loop(tick, 0.035, f / 2.0 + proj.id * 0.19)
      puff(sb, sx - ndx * (10f + t * 22f) * ds + hash2(proj.id, f) * 6f * ds, sy - ndy * (10f + t * 22f) * ds - (8f + t * 14f) * ds,
        (3f + 3.6f * t) * ds, proj.id + f, 0.06f, 0.2f, 0.04f, 0.8f, 1f, 0.5f, 0.32f, 0.7f, 0.14f, (1f - t) * 0.9f * a)
      f += 1
    }
    var d = 0
    while (d < 2) {
      val t = loop(tick, 0.045, d / 2.0 + proj.id * 0.23)
      val lat = hash2(proj.id + 3, d) * 6f * ds
      Venoms.drop(sb, sx - ndx * (12f + t * 30f) * ds + px * lat, sy - ndy * (12f + t * 30f) * ds + py * lat + t * t * 12f * ds,
        (2.6f - t) * ds, 0.06f, 0.22f, 0.03f, 0.6f, 1f, 0.25f, (1f - t) * a)
      d += 1
    }
    frame(sx, sy, (phase * 0.45).toFloat * dir + 0.4f * dir, k)
    var n = pts(CONE_NECK); fat(sb, n, 2f, GL_IR, GL_IG, GL_IB, a)
    n = pts(CONE); fat(sb, n, 2f, GL_IR, GL_IG, GL_IB, a)
    n = pts(STOPPER); fat(sb, n, 2f, GL_IR, GL_IG, GL_IB, a)
    sb.fillPolygon(_gx, _gy, n, 0.34f, 0.34f, 0.4f, a)
    gLine(sb, -3f, -12.8f, 3f, -12.8f, 1f, 0.56f, 0.58f, 0.64f, a)
    n = pts(CONE_NECK); sb.fillPolygon(_gx, _gy, n, GL_R, GL_G, GL_B, a)
    n = pts(CONE); sb.fillPolygon(_gx, _gy, n, GL_R, GL_G, GL_B, a)
    // The acid in it, glowing, its surface lit
    n = pts(CONE_ACID)
    sb.fillPolygon(_gx, _gy, n, 0.42f, 0.92f, 0.16f, a)
    _polyXs4(0) = fx(-5.8f, 3.2f); _polyYs4(0) = fy(-5.8f, 3.2f)
    _polyXs4(1) = fx(-3.7f, -1.2f); _polyYs4(1) = fy(-3.7f, -1.2f)
    _polyXs4(2) = fx(3.7f, -1.2f); _polyYs4(2) = fy(3.7f, -1.2f)
    _polyXs4(3) = fx(4.4f, 0.2f); _polyYs4(3) = fy(4.4f, 0.2f)
    sb.fillPolygon(_polyXs4, _polyYs4, 4, 0.74f, 1f, 0.46f, a)
    gLine(sb, -3.7f, -1.2f, 3.7f, -1.2f, 1.2f, 0.9f, 1f, 0.7f, a)
    // Bubbles rising in it
    var b = 0
    while (b < 2) {
      val t = loop(tick, 0.06, b * 0.5 + proj.id * 0.17)
      gDot(sb, -2.6f + 5f * b, 6.6f - t * 5.4f, 0.8f + 0.4f * t, 0.8f + 0.4f * t, 0.9f, 1f, 0.72f, 0.9f * a, 6)
      b += 1
    }
    // The skull and crossbones
    gLine(sb, -2.6f, 4.8f, 2.6f, 7.4f, 1f, 0.06f, 0.2f, 0.04f, a)
    gLine(sb, 2.6f, 4.8f, -2.6f, 7.4f, 1f, 0.06f, 0.2f, 0.04f, a)
    gDot(sb, 0f, 4.2f, 2f, 1.8f, 0.06f, 0.2f, 0.04f, a, 8)
    gDot(sb, 0f, 4.2f, 1.5f, 1.3f, 0.97f, 0.97f, 0.92f, a, 8)
    gDot(sb, -0.6f, 4f, 0.4f, 0.4f, 0.06f, 0.2f, 0.04f, a, 5)
    gDot(sb, 0.6f, 4f, 0.4f, 0.4f, 0.06f, 0.2f, 0.04f, a, 5)
    // The shine on the glass
    gLine(sb, -6.8f, 7f, -2.6f, -2.2f, 1.5f, 1f, 1f, 1f, 0.9f * a)
    gLine(sb, -1.1f, -9.8f, -1.1f, -5f, 0.9f, 1f, 1f, 1f, 0.8f * a)
  }
}
