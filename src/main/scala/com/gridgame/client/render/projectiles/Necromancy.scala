package com.gridgame.client.render.projectiles

import com.gridgame.common.model.Projectile
import com.gridgame.client.gl.ShapeBatch
import ProjectileKit._
import Glyphs._
import Spirits.{fire, frameDir, inkTear, litHeadingFrame, soul, tailDir, _tdx, _tdy, _ux, _uy}

/**
 * The undead and the damned, drawn as whoever cast it: the Revenant's own great helm, dented and rusting,
 * its crown of cyan soul-fire roaring back, stolen life flowing into its visor; the Necromancer's skull alight
 * with her green fire, from the head of her staff; the Lich's bony hand reaching out of its sleeve, its spike
 * of grave-ice grown in a cluster round a gold band, and its phylactery drinking the souls round it — the
 * Lich's navy, bone, gold and cyan; the Shadowfiend's third eye, flown on bat wings. Since the sprite quality
 * pass (2026-12-09) each is inked round its whole silhouette by a fattened copy filled behind it, its fire one
 * inked shape a tongue (`Spirits.fire`), with nothing soft under it.
 */
private[render] object Necromancy {

  // ═══════════════════════════════════════════════════════════════
  //  The Revenant
  // ═══════════════════════════════════════════════════════════════
  // Its great helm, rounded over its crown; its far side in shade; the ridge down its face; its visor slit
  private val HELM = Array(-8.4f, -11.6f, 8.4f, -11.6f, 10.4f, -9.4f, 10.8f, 10f, -10.8f, 10f, -10.4f, -9.4f)
  private val HELM_SHADE = Array(3.6f, -11.6f, 8.4f, -11.6f, 10.4f, -9.4f, 10.8f, 10f, 3.6f, 10f)
  private val HELM_RIDGE = Array(-1.2f, -11.6f, 1.2f, -11.6f, 1.2f, 10f, -1.2f, 10f)
  private val VISOR = Array(-9.4f, -2.6f, 9.8f, -2.6f, 9.8f, 1.1f, -9.4f, 1.1f)
  // Soul-fire: ink, deep, middle, light (its cyan)
  private final val RF_IR = 0.02f; private final val RF_IG = 0.16f; private final val RF_IB = 0.22f
  private final val RF_DR = 0.12f; private final val RF_DG = 0.6f; private final val RF_DB = 0.78f
  private final val RF_MR = 0.32f; private final val RF_MG = 0.9f; private final val RF_MB = 0.98f
  private final val RF_LR = 0.86f; private final val RF_LG = 1f; private final val RF_LB = 1f
  // Life: ink, body
  private final val LF_IR = 0.25f; private final val LF_IG = 0.02f; private final val LF_IB = 0.05f
  private final val LF_R = 0.95f; private final val LF_G = 0.18f; private final val LF_B = 0.24f

  /**
   * The life it drains, flowing in to (vx, vy): `n` drops of it spiralling in from round it, each drawn out
   * along its way in, inked red.
   */
  private def lifeIn(sb: ShapeBatch, vx: Float, vy: Float, n: Int, rad: Float, ds: Float, tick: Int, id: Int, a: Float,
                     rate: Double, size: Float): Unit = {
    var m = 0
    while (m < n) {
      val t = loop(tick, rate, m.toDouble / n + id * 0.23)
      val ang = m * (6.283 / n) + t * 2.6 + id
      val rr = (1f - t) * rad + 2f * ds
      val c = Math.cos(ang).toFloat; val s = Math.sin(ang).toFloat
      val mx = vx + c * rr; val my = vy + s * rr * 0.75f
      // its way in: toward the middle and round
      var dx = -c * 0.8f - s * 0.6f; var dy = (-s * 0.8f + c * 0.6f) * 0.75f
      val dl = Math.max(1e-3f, Math.sqrt(dx * dx + dy * dy).toFloat); dx /= dl; dy /= dl
      val ma = a * Math.min(1f, t * 4f) * (0.4f + 0.6f * (1f - t))
      val mr = (1.3f + 1.3f * (1f - t)) * ds * size
      inkTear(sb, mx, my, mr, -dx, -dy, mr * 2.6f, mr * 2.6f, 0f, 0f, 0.0, false, 1.8f, LF_IR, LF_IG, LF_IB, 0.9f * ma)
      val nn = teardropPts(mx, my, mr, -dx, -dy, mr * 2.6f, mr * 2.6f, 0f, 0f, 0.0, fine = false)
      sb.fillRibbon(_gx, _gy, nn, LF_R, LF_G, LF_B, ma)
      m += 1
    }
  }

  /**
   * The Revenant's life drain: its own great helm, rounded over its crown, dented and rusting, inked as one,
   * lit on its near side and in shade on its far side, a ridge down its face; the slit of its visor burning
   * cyan; a crown of cyan soul-fire roaring back off its top as it flies, one inked shape and two licks; and
   * the life it drains as drops of red spiralling into the slit.
   */
  private[projectiles] def drawRevenantHelm(proj: Projectile, sx: Float, sy: Float, sb: ShapeBatch, tick: Int): Unit = {
    val phase = (tick + proj.id * 37) * 0.35
    computeAllDynamics(proj, 0.35f, 0.9f, 0.95f, phase)
    val a = dynAlpha
    val ds = Math.min(dynScale, 1.3f)
    screenDir(proj)
    val ndx = _sdx; val ndy = _sdy
    val cx = sx; val cy = sy + Math.sin(phase * 0.5).toFloat * 1.2f * ds
    val k = 1.5f * ds

    faceFrame(cx, cy, ndx, ndy, k, 0.25f)
    // The soul-fire off its crown, streaming back and up: a lick either side, then its body
    tailDir(ndx, ndy, 0.95f)
    val tdx = _tdx; val tdy = _tdy
    val qx = -tdy; val qy = tdx
    val fx0 = fx(-0.5f, -13f); val fy0 = fy(-0.5f, -13f)
    var j = 0
    while (j < 2) {
      val side = if (j == 0) 1f else -1f
      val ll = 15f * k * (0.78f + 0.22f * Math.sin(phase * 3.1 + j * 2.3).toFloat)
      var ddx = tdx + qx * side * 0.5f; var ddy = tdy + qy * side * 0.5f
      val dl = Math.sqrt(ddx * ddx + ddy * ddy).toFloat; ddx /= dl; ddy /= dl
      fire(sb, fx0 + qx * side * 6f * k, fy0 + qy * side * 6f * k, 3.6f * k, ddx, ddy, ll, -side * 2.5f * k,
        1.2f * k, phase * 2.4 + j, false, 2.6f, RF_IR, RF_IG, RF_IB, RF_DR, RF_DG, RF_DB, RF_MR, RF_MG, RF_MB,
        RF_LR, RF_LG, RF_LB, a)
      j += 1
    }
    val fl = 26f * k * (0.88f + 0.12f * Math.sin(phase * 2.3).toFloat)
    fire(sb, fx0, fy0, 8.4f * k, tdx, tdy, fl, 0f, 2f * k, phase * 2.1, true, 3f, RF_IR, RF_IG, RF_IB,
      RF_DR, RF_DG, RF_DB, RF_MR, RF_MG, RF_MB, RF_LR, RF_LG, RF_LB, a)
    // The helm, inked as one: steel, its far side in shade, a ridge down its face, rust, rivets, a dent
    var n = pts(HELM)
    Shafts.fillFat(sb, _gx, _gy, n, 1.6f, 0.06f, 0.06f, 0.08f, 0.95f * a)
    sb.fillPolygon(_gx, _gy, n, 0.66f, 0.68f, 0.72f, a)
    n = pts(HELM_SHADE)
    sb.fillPolygon(_gx, _gy, n, 0.44f, 0.46f, 0.52f, a)
    n = pts(HELM_RIDGE)
    sb.fillPolygon(_gx, _gy, n, 0.84f, 0.86f, 0.9f, a)
    gLine(sb, -9.4f, -10.4f, -2.4f, -10.4f, 1f, 0.95f, 0.96f, 1f, 0.8f * a)
    gDot(sb, -6.2f, 6.4f, 1.6f, 1.1f, 0.56f, 0.28f, 0.12f, a, 7)
    gLine(sb, -6.2f, 7f, -6.4f, 9.4f, 0.8f, 0.5f, 0.26f, 0.12f, a)
    gDot(sb, 6.8f, -6.8f, 1.3f, 0.9f, 0.5f, 0.26f, 0.12f, a, 6)
    gDot(sb, -7.6f, -7.6f, 1f, 1f, 0.95f, 0.96f, 1f, a, 6)
    gDot(sb, 7.8f, 7.4f, 1f, 1f, 0.82f, 0.84f, 0.88f, a, 6)
    gLine(sb, -6.4f, -6.8f, -3.8f, -4.8f, 0.8f, 0.34f, 0.35f, 0.4f, 0.9f * a)
    // The visor slit, and the soul-fire burning in it
    n = pts(VISOR)
    sb.fillPolygon(_gx, _gy, n, 0.03f, 0.04f, 0.06f, a)
    val glow = 0.85f + 0.15f * Math.sin(phase * 1.7).toFloat
    gLine(sb, -6.6f, -0.75f, -1.4f, -0.75f, 2.4f * glow, 0.3f, 0.92f, 1f, a)
    gLine(sb, 2.4f, -0.75f, 7f, -0.75f, 2.4f * glow, 0.3f, 0.92f, 1f, a)
    gLine(sb, -5.6f, -0.85f, -2.2f, -0.85f, 0.9f, 0.9f, 1f, 1f, a)
    gLine(sb, 3.2f, -0.85f, 6.2f, -0.85f, 0.9f, 0.9f, 1f, 1f, a)
    // Life drained into it: drops of red spiralling in to the slit
    lifeIn(sb, fx(0.5f, -0.7f), fy(0.5f, -0.7f), 4, 26f * ds, ds, tick, proj.id, a, 0.03, 1f)
  }

  // ═══════════════════════════════════════════════════════════════
  //  The Necromancer
  // ═══════════════════════════════════════════════════════════════
  private val JAW = Array(-5.6f, 3.4f, 7.4f, 3.4f, 6.8f, 8.8f, 3.6f, 10.8f, -3f, 10.4f, -5.2f, 7.6f)
  // Her green fire: ink, deep, middle, light
  private final val NF_IR = 0.03f; private final val NF_IG = 0.16f; private final val NF_IB = 0.05f
  private final val NF_DR = 0.16f; private final val NF_DG = 0.58f; private final val NF_DB = 0.2f
  private final val NF_MR = 0.4f; private final val NF_MG = 0.9f; private final val NF_MB = 0.36f
  private final val NF_LR = 0.86f; private final val NF_LG = 1f; private final val NF_LB = 0.66f
  // Bone: ink, shade, body, light
  private final val BI_R = 0.1f; private final val BI_G = 0.09f; private final val BI_B = 0.05f

  /**
   * The Necromancer's death bolt: the skull off the head of her staff, alight with the same green fire — one
   * inked shape of it roaring back off its crown, a lick either side — the bone glossy, the sockets black and
   * burning green, the jaw chattering, green sparks falling away behind and a breath of her purple about it.
   */
  private[projectiles] def drawGreenFlameSkull(proj: Projectile, sx: Float, sy: Float, sb: ShapeBatch, tick: Int): Unit = {
    val phase = (tick + proj.id * 31) * 0.35
    computeAllDynamics(proj, 0.35f, 0.9f, 0.4f, phase)
    val a = dynAlpha
    val ds = Math.min(dynScale, 1.3f)
    screenDir(proj)
    val ndx = _sdx; val ndy = _sdy
    val k = 1.35f * ds

    faceFrame(sx, sy, ndx, ndy, k, 0.3f)
    // Her fire roaring back off its crown: a lick either side, then its body
    tailDir(ndx, ndy, 0.6f)
    val tdx = _tdx; val tdy = _tdy
    val qx = -tdy; val qy = tdx
    val hx = fx(-1.5f, -6.5f); val hy = fy(-1.5f, -6.5f)
    var j = 0
    while (j < 2) {
      val side = if (j == 0) 1f else -1f
      val ll = 18f * k * (0.78f + 0.22f * Math.sin(phase * 3.3 + j * 2.3).toFloat)
      var ddx = tdx + qx * side * 0.55f; var ddy = tdy + qy * side * 0.55f
      val dl = Math.sqrt(ddx * ddx + ddy * ddy).toFloat; ddx /= dl; ddy /= dl
      fire(sb, hx + qx * side * 7.4f * k, hy + qy * side * 7.4f * k, 4.2f * k, ddx, ddy, ll, -side * 2.6f * k,
        1.2f * k, phase * 2.6 + j, false, 2.6f, NF_IR, NF_IG, NF_IB, NF_DR, NF_DG, NF_DB, NF_MR, NF_MG, NF_MB,
        NF_LR, NF_LG, NF_LB, a)
      j += 1
    }
    val fl = 30f * k * (0.88f + 0.12f * Math.sin(phase * 2.1).toFloat)
    fire(sb, hx, hy, 11f * k, tdx, tdy, fl, 0f, 2.4f * k, phase * 2.2, true, 3f, NF_IR, NF_IG, NF_IB,
      NF_DR, NF_DG, NF_DB, NF_MR, NF_MG, NF_MB, NF_LR, NF_LG, NF_LB, a)
    // Sparks falling away, and a breath of her purple
    Orbs.shedMotes(sb, sx, sy, ndx, ndy, 13f * ds, 3, 0.55f, 1f, 0.5f, a, tick, proj.id)
    val pt = loop(tick, 0.03, proj.id * 0.41)
    sb.fillOval(sx - ndx * (10f + pt * 26f) * ds + qx * 7f * ds, sy - ndy * (10f + pt * 26f) * ds + qy * 7f * ds - pt * 6f * ds,
      (2.6f - pt) * ds, (2.6f - pt) * ds, 0.62f, 0.32f, 0.9f, 0.85f * (1f - pt) * a, 7)
    // The skull: cranium and jaw inked as one, the bone glossy on its crown, in shade under its brow
    val chatter = Math.abs(Math.sin(phase * 1.9).toFloat) * 1.3f
    var n = ptsAt(JAW, 0f, chatter, 1f)
    Shafts.fillFat(sb, _gx, _gy, n, 1.4f, BI_R, BI_G, BI_B, 0.95f * a)
    n = ovalPts(0f, -1.6f, 9.8f, 9f, 0f, 14)
    val scx = fx(0f, -1.6f); val scy = fy(0f, -1.6f)
    Venoms.inkFan(sb, scx, scy, n, 2.8f, BI_R, BI_G, BI_B, 0.95f * a)
    n = ptsAt(JAW, 0f, chatter, 1f)
    sb.fillPolygon(_gx, _gy, n, 0.76f, 0.74f, 0.64f, a)
    n = ovalPts(0f, -1.6f, 9.8f, 9f, 0f, 14)
    Venoms.gloss(sb, scx, scy, n, 9.8f * k, 9f * k, 0.6f, 1f, 1f, 0.95f, 0.92f, 0.9f, 0.8f, 0.68f, 0.66f, 0.56f, a)
    // Teeth
    gLine(sb, -3.6f, 5.8f + chatter * 0.5f, 6.2f, 5.8f + chatter * 0.5f, 1.1f, 0.15f, 0.12f, 0.08f, a)
    var t = 0
    while (t < 4) {
      val tx = -1.8f + t * 2.3f
      gLine(sb, tx, 4f, tx, 7.8f + chatter, 0.8f, 0.15f, 0.12f, 0.08f, 0.9f * a)
      t += 1
    }
    // Nose
    _gx(0) = fx(2.4f, 1.4f); _gy(0) = fy(2.4f, 1.4f)
    _gx(1) = fx(4.4f, 1.4f); _gy(1) = fy(4.4f, 1.4f)
    _gx(2) = fx(3.3f, 3.6f); _gy(2) = fy(3.3f, 3.6f)
    sb.fillPolygon(_gx, _gy, 3, 0.12f, 0.1f, 0.06f, a)
    // The sockets, black and burning green
    var e = 0
    while (e < 2) {
      val elx = if (e == 0) -1.6f else 5.4f
      val erx = if (e == 0) 3.2f else 2.5f
      gDot(sb, elx, -1.6f, erx, 3.4f, 0.03f, 0.06f, 0.03f, a, 10)
      gDot(sb, elx + 0.3f, -1.3f, erx * 0.6f, 2f, 0.4f, 1f, 0.42f, a, 8)
      gDot(sb, elx - 0.2f, -2f, 0.8f, 0.9f, 0.92f, 1f, 0.8f, a, 6)
      e += 1
    }
  }

  // ═══════════════════════════════════════════════════════════════
  //  The Lich
  // ═══════════════════════════════════════════════════════════════
  private val _fingerX = Array(2f, 2.4f, 2.2f, 1.6f)
  private val _fingerY = Array(-4.4f, -1.5f, 1.4f, 4.2f)
  private val _fingerA = Array(-0.22f, -0.07f, 0.08f, 0.24f)
  private val _fingerL = Array(1f, 1.12f, 1.05f, 0.82f)
  private final val LI_IR = 0.04f; private final val LI_IG = 0.05f; private final val LI_IB = 0.16f

  /** One bone from (x0, y0) to (x1, y1) in the frame: `pass` 0 is its ink, 1 the bone. */
  private def bone(sb: ShapeBatch, x0: Float, y0: Float, x1: Float, y1: Float, w: Float, pass: Int, a: Float): Unit =
    if (pass == 0) gLine(sb, x0, y0, x1, y1, w + 2.2f / _fk, LI_IR, LI_IG, LI_IB, 0.95f * a)
    else gLine(sb, x0, y0, x1, y1, w, 0.95f, 0.93f, 0.84f, a)

  /**
   * The Lich's leech bolt: its own bony hand reaching out of its navy sleeve, which streams back from a gold
   * cuff at the wrist, ragged — the bones inked, knobbed at the knuckles, the fingers clutching and opening, a
   * cyan gem on one — with the life it is leeching flowing in round it as drops of red.
   */
  private[projectiles] def drawLichHand(proj: Projectile, sx: Float, sy: Float, sb: ShapeBatch, tick: Int): Unit = {
    val phase = (tick + proj.id * 29) * 0.35
    computeAllDynamics(proj, 0.45f, 0.9f, 1f, phase)
    val a = dynAlpha
    val ds = Math.min(dynScale, 1.3f)
    screenDir(proj)
    val ndx = _sdx; val ndy = _sdy
    val k = 1.55f * ds

    // The life it leeches, flowing in round it
    lifeIn(sb, sx - ndx * 7f * k, sy - ndy * 7f * k, 3, 28f * ds, ds, tick, proj.id, a, 0.028, 1.4f)
    headingFrame(sx - ndx * 11f * k, sy - ndy * 11f * k, ndx, ndy, k)
    // The sleeve it reaches out of, streaming back from the cuff
    tailDir(ndx, ndy, 0.1f)
    val wx = fx(-8f, 0f); val wy = fy(-8f, 0f)
    val sl = 26f * ds; val sw = Math.sin(phase * 0.9).toFloat * 4f * ds
    inkTear(sb, wx, wy, 6.8f * k, _tdx, _tdy, sl, sl, sw, 6.4f * ds, phase * 1.7, true, 2.8f, LI_IR, LI_IG, LI_IB, 0.95f * a)
    val sn = teardropPts(wx, wy, 6.8f * k, _tdx, _tdy, sl, sl, sw, 6.4f * ds, phase * 1.7, fine = true)
    // lit down the side toward the light: its first run is the side (ndy, -ndx)
    if (ndy * KEY_LIGHT_X - ndx * KEY_LIGHT_Y > 0f) sb.fillRibbonGradient(_gx, _gy, sn, 0.3f, 0.36f, 0.72f, a, 0.1f, 0.12f, 0.34f, a)
    else sb.fillRibbonGradient(_gx, _gy, sn, 0.1f, 0.12f, 0.34f, a, 0.3f, 0.36f, 0.72f, a)
    gLine(sb, -7.6f, -7.4f, -7.6f, 7.4f, 3.2f, LI_IR, LI_IG, LI_IB, 0.95f * a)
    gLine(sb, -7.6f, -6.8f, -7.6f, 6.8f, 2f, 0.98f, 0.78f, 0.32f, a)
    // The palm: a pale light of the hand that was, under its bones
    _gx(0) = fx(-6f, -3.2f); _gy(0) = fy(-6f, -3.2f)
    _gx(1) = fx(2.6f, -5.6f); _gy(1) = fy(2.6f, -5.6f)
    _gx(2) = fx(2.6f, 5.4f); _gy(2) = fy(2.6f, 5.4f)
    _gx(3) = fx(-6f, 3.2f); _gy(3) = fy(-6f, 3.2f)
    sb.fillPolygon(_gx, _gy, 4, 0.5f, 0.9f, 1f, 0.5f * a)
    // The hand: bones, all the ink first, then the bone, the fingers clutching and opening
    val clutch = 0.5f + 0.5f * Math.sin(phase * 1.3).toFloat
    var pass = 0
    while (pass < 2) {
      var f = 0
      while (f < 4) {
        bone(sb, -5.5f, _fingerY(f) * 0.35f, _fingerX(f), _fingerY(f), 1.9f, pass, a)
        f += 1
      }
      f = 0
      while (f < 4) {
        var x = _fingerX(f); var y = _fingerY(f)
        var ang = _fingerA(f) * (1f - 0.6f * clutch)
        var j = 0
        while (j < 3) {
          val sl = (if (j == 0) 4.2f else if (j == 1) 3.2f else 2.6f) * _fingerL(f) * (1f - 0.28f * clutch * j)
          ang += (-_fingerY(f) * 0.06f) * clutch
          val x1 = x + Math.cos(ang).toFloat * sl; val y1 = y + Math.sin(ang).toFloat * sl
          bone(sb, x, y, x1, y1, 2.1f - j * 0.35f, pass, a)
          if (j == 2) {
            val cxx = Math.cos(ang).toFloat; val cyy = Math.sin(ang).toFloat
            _polyXs3(0) = fx(x1 - cyy * 1f, y1 + cxx * 1f); _polyYs3(0) = fy(x1 - cyy * 1f, y1 + cxx * 1f)
            _polyXs3(1) = fx(x1 + cxx * 2.8f, y1 + cyy * 2.8f); _polyYs3(1) = fy(x1 + cxx * 2.8f, y1 + cyy * 2.8f)
            _polyXs3(2) = fx(x1 + cyy * 1f, y1 - cxx * 1f); _polyYs3(2) = fy(x1 + cyy * 1f, y1 - cxx * 1f)
            if (pass == 0) Shafts.fillFat(sb, _polyXs3, _polyYs3, 3, 1.1f, LI_IR, LI_IG, LI_IB, 0.95f * a)
            else sb.fillPolygon(_polyXs3, _polyYs3, 3, 0.36f, 0.42f, 0.62f, a)
          }
          x = x1; y = y1
          j += 1
        }
        f += 1
      }
      bone(sb, -3.6f, 3.2f, -0.6f, 6.6f, 2f, pass, a)
      bone(sb, -0.6f, 6.6f, 2.6f - clutch * 1.4f, 7.6f - clutch * 1.6f, 1.7f, pass, a)
      pass += 1
    }
    // Its knuckles, knobbed and glowing cyan at their hearts, and the gem on its ring
    var f = 0
    while (f < 4) {
      gDot(sb, _fingerX(f), _fingerY(f), 1.35f, 1.35f, 1f, 0.98f, 0.92f, a, 7)
      gDot(sb, _fingerX(f), _fingerY(f), 0.6f, 0.6f, 0.4f, 0.92f, 1f, a, 5)
      f += 1
    }
    gDot(sb, _fingerX(1) + 1.6f, _fingerY(1), 1.4f + 0.9f / k, 1.8f + 0.9f / k, LI_IR, LI_IG, LI_IB, 0.95f * a, 8)
    gDot(sb, _fingerX(1) + 1.6f, _fingerY(1), 1.4f, 1.8f, 0.3f, 0.92f, 1f, a, 8)
    gDot(sb, _fingerX(1) + 1.2f, _fingerY(1) - 0.6f, 0.5f, 0.5f, 1f, 1f, 1f, a, 5)
  }

  // The spike of grave-ice, +x its point, -y the side toward the light: its outline, its two faces either
  // side of its ridge; two lesser crystals grown off its foot, leaning forward; the gold band round its foot
  private val ICE = Array(-9.5f, -3.2f, 4.6f, -4.6f, 15f, 0f, 4.6f, 4.6f, -9.5f, 3.2f)
  private val ICE_LIT = Array(-9.5f, -3.2f, 4.6f, -4.6f, 15f, 0f, -9.5f, 0f)
  private val ICE_DARK = Array(-9.5f, 0f, 15f, 0f, 4.6f, 4.6f, -9.5f, 3.2f)
  private val CRY_U = Array(-8.6f, -2.4f, -4f, -5.6f, 7.5f, -6f, -3f, -2.2f)
  private val CRY_L = Array(-8f, 2.2f, -3f, 2.4f, 3.6f, 5.2f, -4.2f, 4.8f)
  private val ICE_BAND = Array(-8f, -3.4f, -5.4f, -3.6f, -5.4f, 3.6f, -8f, 3.4f)
  private final val GI_IR = 0.02f; private final val GI_IG = 0.03f; private final val GI_IB = 0.13f

  /**
   * The Lich's frost shard: a spike of its grave-ice — navy, faceted, its lit face pale and its far face deep,
   * cold light running down its heart — with two lesser crystals grown off its foot and leaning after it, a
   * band of gold round its foot carved with its rune, inked as one, frost glittering off it as it flies.
   */
  private[projectiles] def drawGraveIce(proj: Projectile, sx: Float, sy: Float, sb: ShapeBatch, tick: Int): Unit = {
    val phase = (tick + proj.id * 23) * 0.35
    computeAllDynamics(proj, 0.35f, 0.75f, 1f, phase)
    val a = dynAlpha
    val ds = Math.min(dynScale, 1.3f)
    screenDir(proj)
    val ndx = _sdx; val ndy = _sdy
    val k = 1.85f * ds

    // The cold it parts, streaming off its foot
    var w = 0
    while (w < 2) {
      val sg = if (w == 0) 1f else -1f
      val x0 = sx - ndx * 25f * k - ndy * sg * 2.4f * k; val y0 = sy - ndy * 25f * k + ndx * sg * 2.4f * k
      _pvX(0) = x0; _pvY(0) = y0
      _pvX(1) = x0 - ndx * 16f * k - ndy * sg * 3f * k; _pvY(1) = y0 - ndy * 16f * k + ndx * sg * 3f * k
      sb.strokePolylineTapered(_pvX, _pvY, 2, 2.6f * ds, 0.3f, 0.7f, 0.9f, 1f, 0.8f * a, 0f)
      w += 1
    }
    // Frost puffing off it, inked
    var q = 0
    while (q < 2) {
      val t = loop(tick, 0.04, q * 0.5 + proj.id * 0.19)
      val lat = (if (q == 0) -1f else 1f) * (3f + 5f * t) * ds
      val back = (22f + t * 26f) * k
      val pr = (2.6f + 1.6f * t) * ds
      val px0 = sx - ndx * back - ndy * lat; val py0 = sy - ndy * back + ndx * lat - t * 5f * ds
      sb.fillOval(px0, py0, pr + 1.1f, pr * 0.85f + 1.1f, 0.1f, 0.18f, 0.36f, 0.85f * (1f - t) * a, 8)
      sb.fillOval(px0, py0, pr, pr * 0.85f, 0.86f, 0.95f, 1f, (1f - t) * a, 8)
      q += 1
    }
    // Frost glittering off it
    var p = 0
    while (p < 2) {
      val t = loop(tick, 0.045, p * 0.5 + proj.id * 0.31)
      val lat = (if (p == 0) 1f else -1f) * (4f + 6f * t) * ds
      val back = (16f + t * 30f) * k * 0.6f
      Shafts.glint(sb, sx - ndx * back - ndy * lat, sy - ndy * back + ndx * lat - t * 4f * ds,
        5f * ds * Math.sin(t * Math.PI).toFloat, 0.8f, 0.96f, 1f, 0.95f * a)
      p += 1
    }
    litHeadingFrame(sx - ndx * 15f * k, sy - ndy * 15f * k, ndx, ndy, k)
    // Ink, all of it, then the faces
    var n = pts(CRY_U); Shafts.fillFat(sb, _gx, _gy, n, 1.4f, GI_IR, GI_IG, GI_IB, 0.95f * a)
    n = pts(CRY_L); Shafts.fillFat(sb, _gx, _gy, n, 1.4f, GI_IR, GI_IG, GI_IB, 0.95f * a)
    n = pts(ICE); Shafts.fillFat(sb, _gx, _gy, n, 1.6f, GI_IR, GI_IG, GI_IB, 0.95f * a)
    n = pts(ICE_BAND); Shafts.fillFat(sb, _gx, _gy, n, 1.2f, 0.14f, 0.08f, 0.02f, 0.95f * a)
    n = pts(CRY_U); sb.fillPolygon(_gx, _gy, n, 0.44f, 0.62f, 0.95f, a)
    n = pts(CRY_L); sb.fillPolygon(_gx, _gy, n, 0.16f, 0.24f, 0.56f, a)
    n = pts(ICE_LIT); sb.fillPolygon(_gx, _gy, n, 0.5f, 0.7f, 0.98f, a)
    n = pts(ICE_DARK); sb.fillPolygon(_gx, _gy, n, 0.13f, 0.18f, 0.46f, a)
    // Cold light down its heart, beating, and a rune of it glowing on its lit face
    val pulse = 0.75f + 0.25f * Math.sin(phase * 1.4).toFloat
    gLine(sb, -5f, 0.2f, 11.5f, 0.1f, 1.9f * pulse, 0.36f, 0.95f, 1f, a)
    gLine(sb, -4f, 0.15f, 10f, 0.1f, 0.7f, 0.92f, 1f, 1f, a)
    _polyXs4(0) = fx(1.2f, -2.2f); _polyYs4(0) = fy(1.2f, -2.2f)
    _polyXs4(1) = fx(2.6f, -3.3f); _polyYs4(1) = fy(2.6f, -3.3f)
    _polyXs4(2) = fx(4f, -2.2f); _polyYs4(2) = fy(4f, -2.2f)
    _polyXs4(3) = fx(2.6f, -1.1f); _polyYs4(3) = fy(2.6f, -1.1f)
    sb.fillPolygon(_polyXs4, _polyYs4, 4, 0.5f, 1f, 1f, pulse * a)
    // The gold band and its rune
    n = pts(ICE_BAND); sb.fillPolygon(_gx, _gy, n, 0.96f, 0.76f, 0.3f, a)
    gLine(sb, -7.1f, -1.6f, -6.3f, 0f, 0.6f, 0.4f, 0.22f, 0.05f, a)
    gLine(sb, -6.3f, 0f, -7.1f, 1.6f, 0.6f, 0.4f, 0.22f, 0.05f, a)
    // A glint at its point
    Shafts.glint(sb, fx(12.4f, -0.6f), fy(12.4f, -0.6f), 6.5f * ds * pulse, 1f, 1f, 1f, 0.95f * a)
  }

  private val PHY_GEM = Array(0f, -11f, 7.4f, -5f, 7.4f, 5f, 0f, 11f, -7.4f, 5f, -7.4f, -5f)
  // its facets: the half toward the light, the far half, and the middle facet laid over both
  private val PHY_LIT = Array(0f, -11f, 0f, 11f, -7.4f, 5f, -7.4f, -5f)
  private val PHY_DARK = Array(0f, -11f, 7.4f, -5f, 7.4f, 5f, 0f, 11f)
  private val PHY_MID = Array(0f, -11f, 2.6f, -7.2f, 2.6f, 7.2f, 0f, 11f, -2.6f, 7.2f, -2.6f, -7.2f)
  private val PHY_TOP = Array(-8f, -9.6f, 8f, -9.6f, 5.6f, -13.8f, 3f, -12.2f, 0f, -17.6f, -3f, -12.2f, -5.6f, -13.8f)
  private val PHY_BOTTOM = Array(-8f, 9.6f, 8f, 9.6f, 4.4f, 13.6f, 0f, 15.6f, -4.4f, 13.6f)
  private val _ix = new Array[Float](8); private val _iy = new Array[Float](8)

  /** The cage's bars: those at the back (`front` false) before the gem, the rest after it. */
  private def cageBars(sb: ShapeBatch, turn: Double, front: Boolean, a: Float): Unit = {
    var i = 0
    while (i < 4) {
      val th = turn + i * (Math.PI / 2)
      val inFront = Math.cos(th) > 0
      if (inFront == front) {
        val bx = Math.sin(th).toFloat * 8.6f
        gLine(sb, bx, -9.6f, bx, 9.6f, 2.8f, 0.14f, 0.08f, 0.02f, 0.95f * a)
        gLine(sb, bx, -9.6f, bx, 9.6f, 1.4f, if (front) 1f else 0.66f, if (front) 0.8f else 0.52f,
          if (front) 0.36f else 0.22f, a)
      }
      i += 1
    }
  }

  /**
   * The Lich's soul drain: its phylactery — a cyan soul-gem faceted light and deep, caged in gold, a crown of
   * gold on it, a soul turning inside — and the souls it drinks as little ghosts, two eyes each, spiralling in
   * to it and fading as they go.
   */
  private[projectiles] def drawPhylactery(proj: Projectile, sx: Float, sy: Float, sb: ShapeBatch, tick: Int): Unit = {
    val phase = (tick + proj.id * 41) * 0.35
    computeAllDynamics(proj, 0.4f, 0.9f, 1f, phase)
    val a = dynAlpha
    val ds = Math.min(dynScale, 1.3f)
    screenDir(proj)
    val cx = sx; val cy = sy + Math.sin(phase * 0.5).toFloat * 1.3f * ds
    val k = 1.45f * ds

    // The souls it drinks, spiralling in
    var w = 0
    while (w < 3) {
      val t = loop(tick, 0.022, w / 3.0 + proj.id * 0.17)
      val ang = w * 2.09 + t * 3.4 + proj.id
      val rad = (1f - t) * 30f * ds + 10f * ds
      val c = Math.cos(ang).toFloat; val s = Math.sin(ang).toFloat
      var dx = -c * 0.7f - s * 0.7f; var dy = (-s * 0.7f + c * 0.7f) * 0.75f
      val dl = Math.max(1e-3f, Math.sqrt(dx * dx + dy * dy).toFloat); dx /= dl; dy /= dl
      soul(sb, cx + c * rad, cy + s * rad * 0.75f, 5.4f * ds * (1f - 0.3f * t), -dx, -dy,
        a * Math.min(1f, t * 3f) * (1f - t * t), 0.04f, 0.22f, 0.3f, 0.82f, 1f, 1f)
      w += 1
    }
    frame(cx, cy, Math.sin(phase * 0.4).toFloat * 0.08f, k)
    val turn = phase * 0.45
    cageBars(sb, turn, front = false, a)
    // Its gold and the gem, inked as one: the foot, the crown, the gem
    var n = pts(PHY_BOTTOM)
    Shafts.fillFat(sb, _gx, _gy, n, 1.5f, 0.14f, 0.08f, 0.02f, 0.95f * a)
    n = pts(PHY_TOP)
    val tcx = fx(0f, -11.5f); val tcy = fy(0f, -11.5f)
    var i = 0
    while (i < n) {
      val ox = _gx(i) - tcx; val oy = _gy(i) - tcy
      val kk = 1.5f / Math.max(1e-3f, Math.sqrt(ox * ox + oy * oy).toFloat)
      _ix(i) = _gx(i) + ox * kk; _iy(i) = _gy(i) + oy * kk
      i += 1
    }
    sb.fillFan(tcx, tcy, _ix, _iy, n, 0.14f, 0.08f, 0.02f, 0.95f * a)
    n = pts(PHY_GEM)
    Shafts.fillFat(sb, _gx, _gy, n, 1.6f, 0.02f, 0.14f, 0.2f, 0.95f * a)
    n = pts(PHY_LIT)
    sb.fillPolygon(_gx, _gy, n, 0.6f, 0.96f, 1f, a)
    n = pts(PHY_DARK)
    sb.fillPolygon(_gx, _gy, n, 0.12f, 0.5f, 0.72f, a)
    n = pts(PHY_MID)
    sb.fillPolygon(_gx, _gy, n, 0.3f, 0.82f, 0.95f, a)
    // The soul turning inside it
    val sa = phase * 1.3
    val wx = Math.cos(sa).toFloat * 1.4f; val wy = Math.sin(sa).toFloat * 3f
    gDot(sb, wx, wy, 2.6f, 3.2f, 0.92f, 1f, 1f, a, 8)
    gDot(sb, wx - 0.9f, wy - 0.4f, 0.55f, 0.7f, 0.04f, 0.22f, 0.3f, a, 5)
    gDot(sb, wx + 0.9f, wy - 0.4f, 0.55f, 0.7f, 0.04f, 0.22f, 0.3f, a, 5)
    n = pts(PHY_BOTTOM)
    sb.fillPolygon(_gx, _gy, n, 0.84f, 0.64f, 0.24f, a)
    n = pts(PHY_TOP)
    sb.fillFan(tcx, tcy, _gx, _gy, n, 0.98f, 0.8f, 0.34f, a)
    gDot(sb, 0f, -11.6f, 1.6f, 1.3f, 0.45f, 1f, 1f, a, 6)
    cageBars(sb, turn, front = true, a)
  }

  // ═══════════════════════════════════════════════════════════════
  //  The Shadowfiend
  // ═══════════════════════════════════════════════════════════════
  // A bat wing about its shoulder: the leading edge up to the wrist, its fingertips and the scallops
  // between them, back to the body; fanned from (WING_CX, WING_CY)
  private val WING_X = Array(-1f, 5f, 13f, 10f, 15f, 10f, 12f, 5f, 0f)
  private val WING_Y = Array(-3f, -9f, -8f, -4.2f, -1f, 0.6f, 5f, 2.6f, 2.4f)
  private final val WING_CX = 6.5f; private final val WING_CY = -1f
  private final val SF_IR = 0.05f; private final val SF_IG = 0.01f; private final val SF_IB = 0.08f

  /**
   * The Shadowfiend's death bolt: its third eye, torn out and flown on its own little bat wings — glossy,
   * bloodshot, its pink iris slit-pupilled and looking where it flies, two stubby horns over it, blinking now
   * and then, inked as one — with a devil's tail whipping behind it.
   */
  private[projectiles] def drawFiendEye(proj: Projectile, sx: Float, sy: Float, sb: ShapeBatch, tick: Int): Unit = {
    val phase = (tick + proj.id * 47) * 0.35
    computeAllDynamics(proj, 0.85f, 0.35f, 0.75f, phase)
    val a = dynAlpha
    val ds = Math.min(dynScale, 1.3f)
    screenDir(proj)
    val ndx = _sdx; val ndy = _sdy
    val cx = sx; val cy = sy + Math.sin(phase * 0.9).toFloat * 1.5f * ds
    val k = 1.3f * ds

    // Its tail, whipping behind, with the spade at its tip
    val n = 6
    trailPts(cx - ndx * 6f * k, cy + 4f * k, ndx, ndy, 30f * ds, n, 4f * ds, 1.2f, phase * 1.6, 3.4f * k, 1.6f * k, a, 2f * ds, aEnd = 1f)
    val tx = _pvX(n - 1); val ty = _pvY(n - 1)
    trailLayer(n, 1f, 2.4f, 0.95f)
    sb.strokePolylineVar(_pvX, _pvY, _pvW, _pvA, n, SF_IR, SF_IG, SF_IB)
    trailLayer(n, 1f, 0f, 1f)
    sb.strokePolylineVar(_pvX, _pvY, _pvW, _pvA, n, 0.42f, 0.18f, 0.58f)
    _polyXs4(0) = tx + ndy * 4f * ds; _polyYs4(0) = ty - ndx * 4f * ds
    _polyXs4(1) = tx - ndx * 6.6f * ds; _polyYs4(1) = ty - ndy * 6.6f * ds
    _polyXs4(2) = tx - ndy * 4f * ds; _polyYs4(2) = ty + ndx * 4f * ds
    _polyXs4(3) = tx + ndx * 1.6f * ds; _polyYs4(3) = ty + ndy * 1.6f * ds
    Shafts.fillFat(sb, _polyXs4, _polyYs4, 4, 1.2f, SF_IR, SF_IG, SF_IB, 0.95f * a)
    sb.fillPolygon(_polyXs4, _polyYs4, 4, 0.5f, 0.22f, 0.66f, a)

    faceFrame(cx, cy, ndx, ndy, k, 0.2f)
    // The wings, beating, inked, lit along their bones
    val flap = 0.5f + 0.5f * Math.sin(phase * 1.9).toFloat
    val wy = 0.35f + 0.65f * flap
    var side = -1f
    while (side <= 1f) {
      var i = 0
      while (i < 9) {
        val lx = side * (7.5f + WING_X(i) * (0.85f + 0.15f * flap))
        val ly = -1f + WING_Y(i) * wy - (1f - flap) * 2f
        _gx(i) = fx(lx, ly); _gy(i) = fy(lx, ly)
        i += 1
      }
      val wcx = fx(side * (7.5f + WING_CX * (0.85f + 0.15f * flap)), -1f + WING_CY * wy - (1f - flap) * 2f)
      val wcy = fy(side * (7.5f + WING_CX * (0.85f + 0.15f * flap)), -1f + WING_CY * wy - (1f - flap) * 2f)
      Venoms.inkFan(sb, wcx, wcy, 9, 2.8f, SF_IR, SF_IG, SF_IB, 0.95f * a)
      sb.fillFanShaded(fx(side * 8f, -1.5f), fy(side * 8f, -1.5f), _gx, _gy, 9, 0.55f,
        0.24f, 0.08f, 0.36f, a, 0.46f, 0.18f, 0.62f, a, 0.36f, 0.12f, 0.52f, a)
      var b = 2
      while (b <= 6) {
        sb.strokeLine(fx(side * 7.5f, -1f), fy(side * 7.5f, -1f), _gx(b), _gy(b), 1.2f * k, 0.66f, 0.38f, 0.82f, a)
        b += 2
      }
      side += 2f
    }
    // Its horns
    side = -1f
    while (side <= 1f) {
      _polyXs3(0) = fx(side * 2.6f, -7.2f); _polyYs3(0) = fy(side * 2.6f, -7.2f)
      _polyXs3(1) = fx(side * 6.6f, -5.6f); _polyYs3(1) = fy(side * 6.6f, -5.6f)
      _polyXs3(2) = fx(side * 7f, -12.6f); _polyYs3(2) = fy(side * 7f, -12.6f)
      Shafts.fillFat(sb, _polyXs3, _polyYs3, 3, 1.2f, 0.12f, 0.08f, 0.06f, 0.95f * a)
      sb.fillPolygon(_polyXs3, _polyYs3, 3, 0.94f, 0.88f, 0.76f, a)
      side += 2f
    }
    // The eye: ink, the white glossy, veins, the pink iris looking ahead, its slit, a glint
    var m = ovalPts(0f, 0f, 9.2f, 8.6f, 0f, 16)
    Venoms.inkFan(sb, cx, cy, m, 3.2f, SF_IR, SF_IG, SF_IB, 0.95f * a)
    Venoms.gloss(sb, cx, cy, m, 9.2f * k, 8.6f * k, 0.6f, 1f, 1f, 1f, 0.97f, 0.9f, 0.93f, 0.8f, 0.6f, 0.72f, a)
    var v = 0
    while (v < 3) {
      val va = 2.3 + v * 1.7
      val c = Math.cos(va).toFloat; val s = Math.sin(va).toFloat
      gLine(sb, c * 8.4f, s * 7.9f, c * 5.8f + s * 0.8f, s * 5.4f - c * 0.8f, 0.7f, 0.88f, 0.2f, 0.3f, 0.9f * a)
      v += 1
    }
    val lookX = 2.2f * (if (ndx < -0.02f) -ndx else ndx) + 0.4f; val lookY = ndy * 1.8f
    gDot(sb, lookX, lookY, 4.9f, 4.9f, 0.4f, 0.06f, 0.24f, a, 12)
    gDot(sb, lookX, lookY, 4.3f, 4.3f, 1f, 0.42f, 0.7f, a, 12)
    gDot(sb, lookX, lookY, 1.2f, 3.6f, 0.08f, 0.02f, 0.08f, a, 8)
    gDot(sb, lookX - 1.7f, lookY - 1.9f, 1.2f, 1f, 1f, 1f, 1f, 0.95f * a, 6)
    // Blinking now and then: its purple lid sweeping down over it and back
    val bt = loop(tick, 0.012, proj.id * 0.37)
    if (bt < 0.08f) {
      val shut = Math.sin(bt / 0.08f * Math.PI).toFloat
      m = ovalPts(0f, -8.6f + 8.6f * shut, 9.6f, 8.8f * shut + 0.5f, 0f, 14)
      sb.fillPolygon(_gx, _gy, m, 0.42f, 0.16f, 0.58f, a)
    }
  }
}
