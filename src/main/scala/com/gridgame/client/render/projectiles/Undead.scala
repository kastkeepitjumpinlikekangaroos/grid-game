package com.gridgame.client.render.projectiles

import com.gridgame.common.model.Projectile
import com.gridgame.client.gl.ShapeBatch
import ProjectileKit._
import Silhouettes._

/** The dead and the dark: the Vampire's bats, the Necromancer's dead raised, the banshee's wail, the Ghoul's
  * head, the Reaper's scythe. Since the sprite quality pass (2026-12-09) each is inked round its whole
  * silhouette by a fattened copy filled behind it, in flat tones lit from the upper left, with nothing soft
  * under it. */
private[render] object Undead {
  // Ink for the dead and the dark
  private final val INK_R = 0.06f; private final val INK_G = 0.03f; private final val INK_B = 0.08f
  // Bone: its ink, shade, body and light
  private final val BI_R = 0.1f; private final val BI_G = 0.09f; private final val BI_B = 0.05f
  private final val BS_R = 0.7f; private final val BS_G = 0.68f; private final val BS_B = 0.58f
  private final val BN_R = 0.93f; private final val BN_G = 0.91f; private final val BN_B = 0.82f
  private final val BL_R = 1f; private final val BL_G = 1f; private final val BL_B = 0.94f

  // ═══════════════════════════════════════════════════════════════
  //  The Vampire's bats
  // ═══════════════════════════════════════════════════════════════
  // A bat's right wing about its shoulder, in units of its body's radius: its leading edge up to the wrist,
  // three fingertips with the membrane scalloped between them, back in to its flank. Star-shaped about
  // (BW_CX, BW_CY), which it is fanned from.
  private val BW_X = Array(0.7f, 2.8f, 5f, 3.9f, 5.2f, 3.6f, 3.6f, 2.1f, 0.7f)
  private val BW_Y = Array(-0.5f, -2f, -1.3f, 0.1f, 1.4f, 1.3f, 2.8f, 1.6f, 1f)
  private final val BW_CX = 2.5f; private final val BW_CY = 0.3f
  private val _wx = new Array[Float](9); private val _wy = new Array[Float](9)
  private val _wix = new Array[Float](9); private val _wiy = new Array[Float](9)

  // A bat's: ink, the membrane near its body, in the middle, at its rim, its bones, its body lit/body/rim
  private final val BAT_IR = 0.07f; private final val BAT_IG = 0.01f; private final val BAT_IB = 0.05f

  /**
   * The Vampire's bat swarm: each of its three a big bat on the hitbox and two little ones flitting behind it,
   * each beating its wings in its own time. A bat faces us whichever way the swarm flies (from above, wings
   * across its heading, a bat is a moth): a glossy round body with its ears up, red eyes, two white fangs,
   * crimson wings scalloped between their fingers, the bones down them lit, all of it inked; a drop of blood
   * on the big one's fangs. They were five flat bats a projectile on wings of two triangles each.
   */
  private[projectiles] def drawBatSwarm(proj: Projectile, sx: Float, sy: Float, sb: ShapeBatch, tick: Int): Unit = {
    val phase = (tick + proj.id * 31) * 0.4
    computeAllDynamics(proj, 0.75f, 0.12f, 0.22f, phase)
    val a = dynAlpha
    val ds = Math.min(dynScale, 1.3f)
    screenDir(proj)
    val ndx = _sdx; val ndy = _sdy
    val px = -ndy; val py = ndx
    var i = 2
    while (i >= 0) {
      val side = if (i == 0) 0f else if (i == 1) 1f else -1f
      val back = (if (i == 0) 0f else 15f + hash2(proj.id, i) * 3f) * ds
      val bob = Math.sin(phase * 0.5 + i * 1.9).toFloat
      val lat = (side * 11f + bob * 1.5f) * ds
      val s = (if (i == 0) 5.2f else 3.4f) * ds
      bat(sb, sx - ndx * back + px * lat, sy - ndy * back + py * lat - bob * 2f * ds - 4f * ds, s,
        Math.sin(phase * 0.85 + i * 2.1).toFloat, ndx, a, i == 0, tick, proj.id)
      i -= 1
    }
    drawChargeCrackle(sx, sy, 20f * ds, 0.75f, 0.12f, 0.22f, a, sb, phase, proj.chargeLevel)
  }

  /** One bat facing us, its body `r` across on (bx, by), its wings beating (`flap`, -1 to 1, up as it rises),
    * looking a little the way it flies (`ndx`). `big` has the details a small one can do without. */
  private def bat(sb: ShapeBatch, bx: Float, by: Float, r: Float, flap: Float, ndx: Float, a: Float, big: Boolean,
                  tick: Int, id: Int): Unit = {
    val inkW = if (big) 2.6f else 2.1f
    // The wings
    var w = 0
    while (w < 2) {
      val sg = if (w == 0) 1f else -1f
      var j = 0
      while (j < 9) {
        val lx = BW_X(j) * (0.9f + 0.1f * flap * flap)
        val ly = BW_Y(j) * (0.8f + 0.2f * flap) - BW_X(j) * 0.42f * flap
        _wx(j) = bx + sg * lx * r; _wy(j) = by + ly * r
        j += 1
      }
      val ccx = bx + sg * BW_CX * r; val ccy = by + (BW_CY - BW_CX * 0.42f * flap) * r
      j = 0
      while (j < 9) {
        val ox = _wx(j) - ccx; val oy = _wy(j) - ccy
        val k = inkW * 0.5f / Math.max(1e-3f, Math.sqrt(ox * ox + oy * oy).toFloat)
        _wix(j) = _wx(j) + ox * k; _wiy(j) = _wy(j) + oy * k
        j += 1
      }
      sb.fillFan(ccx, ccy, _wix, _wiy, 9, BAT_IR, BAT_IG, BAT_IB, 0.95f * a)
      if (big) sb.fillFanShaded(bx + sg * 0.9f * r, by, _wx, _wy, 9, 0.5f, 0.24f, 0.03f, 0.12f, a,
        0.66f, 0.08f, 0.2f, a, 0.46f, 0.04f, 0.15f, a)
      else sb.fillFan(ccx, ccy, _wx, _wy, 9, 0.58f, 0.07f, 0.19f, a)
      // Its bones: the leading edge out to the wrist, and the fingers from it
      val bw = if (big) 0.26f * r else 0.22f * r
      sb.strokeLine(_wx(0), _wy(0), _wx(1), _wy(1), bw + 0.5f, 0.95f, 0.36f, 0.42f, a)
      sb.strokeLine(_wx(1), _wy(1), _wx(2), _wy(2), bw, 0.95f, 0.36f, 0.42f, a)
      if (big) sb.strokeLine(_wx(1), _wy(1), _wx(4), _wy(4), bw, 0.95f, 0.36f, 0.42f, 0.9f * a)
      w += 1
    }
    // Its ears up off its head, inked, pink inside
    var e = 0
    while (e < 2) {
      val sg = if (e == 0) -1f else 1f
      _polyXs3(0) = bx + sg * 0.15f * r; _polyYs3(0) = by - 0.7f * r
      _polyXs3(1) = bx + sg * 0.95f * r; _polyYs3(1) = by - 0.45f * r
      _polyXs3(2) = bx + sg * 0.72f * r; _polyYs3(2) = by - 1.75f * r
      Shafts.fillFat(sb, _polyXs3, _polyYs3, 3, inkW * 0.5f, BAT_IR, BAT_IG, BAT_IB, 0.95f * a)
      sb.fillPolygon(_polyXs3, _polyYs3, 3, 0.34f, 0.12f, 0.3f, a)
      if (big) {
        _polyXs3(0) = bx + sg * 0.38f * r; _polyYs3(0) = by - 0.7f * r
        _polyXs3(1) = bx + sg * 0.78f * r; _polyYs3(1) = by - 0.62f * r
        _polyXs3(2) = bx + sg * 0.7f * r; _polyYs3(2) = by - 1.35f * r
        sb.fillPolygon(_polyXs3, _polyYs3, 3, 0.95f, 0.48f, 0.6f, a)
      }
      e += 1
    }
    // Its body, round and glossy
    val n = Glyphs.lumpPts(bx, by, r, r * 0.96f, 10, 0f, 0, 0f)
    Venoms.inkFan(sb, bx, by, n, inkW, BAT_IR, BAT_IG, BAT_IB, 0.95f * a)
    Venoms.gloss(sb, bx, by, n, r, r, 0.5f, 0.6f, 0.3f, 0.56f, 0.32f, 0.1f, 0.28f, 0.16f, 0.03f, 0.13f, a)
    // Its face: red eyes looking where it flies, white fangs
    val lk = ndx * r * 0.12f
    val er = r * 0.24f
    sb.fillOval(bx + lk - r * 0.36f, by - r * 0.16f, er, er * 1.15f, 1f, 0.2f, 0.16f, a, 7)
    sb.fillOval(bx + lk + r * 0.36f, by - r * 0.16f, er, er * 1.15f, 1f, 0.2f, 0.16f, a, 7)
    if (big) {
      sb.fillOval(bx + lk - r * 0.42f, by - r * 0.24f, er * 0.4f, er * 0.4f, 1f, 1f, 1f, a, 5)
      sb.fillOval(bx + lk + r * 0.3f, by - r * 0.24f, er * 0.4f, er * 0.4f, 1f, 1f, 1f, a, 5)
      var f = 0
      while (f < 2) {
        val fx0 = bx + lk + (if (f == 0) -0.2f else 0.2f) * r
        _polyXs3(0) = fx0 - 0.11f * r; _polyYs3(0) = by + 0.3f * r
        _polyXs3(1) = fx0 + 0.11f * r; _polyYs3(1) = by + 0.3f * r
        _polyXs3(2) = fx0; _polyYs3(2) = by + 0.62f * r
        sb.fillPolygon(_polyXs3, _polyYs3, 3, 1f, 1f, 1f, a)
        f += 1
      }
      // a drop of blood falling off its fangs
      val t = Glyphs.loop(tick, 0.05, id * 0.37)
      Venoms.drop(sb, bx + lk + 0.2f * r, by + 0.7f * r + t * t * 2.2f * r, (0.2f - 0.08f * t) * r + 0.4f,
        0.2f, 0.01f, 0.03f, 0.88f, 0.08f, 0.14f, (1f - t) * a)
    }
  }

  // ═══════════════════════════════════════════════════════════════
  //  The Necromancer's dead raised
  // ═══════════════════════════════════════════════════════════════
  // Her green fire: ink, deep, middle, light
  private final val NF_IR = 0.03f; private final val NF_IG = 0.16f; private final val NF_IB = 0.05f
  private final val NF_DR = 0.16f; private final val NF_DG = 0.58f; private final val NF_DB = 0.2f
  private final val NF_MR = 0.4f; private final val NF_MG = 0.9f; private final val NF_MB = 0.36f
  private final val NF_LR = 0.86f; private final val NF_LG = 1f; private final val NF_LB = 0.66f
  // Earth: ink, deep, body, lit
  private final val EI_R = 0.11f; private final val EI_G = 0.08f; private final val EI_B = 0.05f
  private final val ED_R = 0.28f; private final val ED_G = 0.19f; private final val ED_B = 0.11f
  private final val EB_R = 0.44f; private final val EB_G = 0.31f; private final val EB_B = 0.19f
  private final val EL_R = 0.62f; private final val EL_G = 0.48f; private final val EL_B = 0.31f
  private val RD_JAW = Array(3f, -15.6f, 10.8f, -16.8f, 10.4f, -13.2f, 7.4f, -11.6f, 3.6f, -12.4f)

  /** A bone from (x0, y0) to (x1, y1) in the frame: `pass` 0 its ink, 1 the bone (`shade` the far side's). */
  private def bone(sb: ShapeBatch, x0: Float, y0: Float, x1: Float, y1: Float, w: Float, pass: Int, shade: Boolean,
                   a: Float): Unit =
    if (pass == 0) Glyphs.gLine(sb, x0, y0, x1, y1, w + 1.8f / Glyphs._fk, BI_R, BI_G, BI_B, 0.95f * a)
    else if (shade) Glyphs.gLine(sb, x0, y0, x1, y1, w, BS_R, BS_G, BS_B, a)
    else Glyphs.gLine(sb, x0, y0, x1, y1, w, BN_R, BN_G, BN_B, a)

  /**
   * The Necromancer's Raise Dead: one of her dead clawing its way along through the earth at the target — a
   * skeleton side on and the right way up whichever way it goes, risen to its ribs out of a mound of churned
   * earth over a grave glowing with her green fire, its skull's sockets burning green and its jaw chattering,
   * one bony arm reaching ahead and clawing, the other flung up behind; her fire licking up round it, clods of
   * earth flung back off the mound. It was a haze over a ground ring with five sticks of bone in it.
   */
  private[projectiles] def drawRaiseDead(proj: Projectile, sx: Float, sy: Float, sb: ShapeBatch, tick: Int): Unit = {
    val phase = (tick + proj.id * 29) * 0.35
    computeAllDynamics(proj, 0.3f, 0.85f, 0.2f, phase)
    val a = dynAlpha
    val ds = Math.min(dynScale, 1.3f)
    screenDir(proj)
    val ndx = _sdx; val ndy = _sdy
    val m = if (ndx < -0.02f) -1f else 1f
    val k = 1.75f * ds
    val ox = sx - ndx * 9f * ds; val oy = sy - ndy * 4f * ds
    Glyphs.frame(ox, oy, 0f, k, m)
    import Glyphs.{fx, fy}
    // It lurches up out of the earth and back as it comes
    val lurch = Math.sin(phase * 0.9).toFloat * 1.4f
    val reach = 0.5f + 0.5f * Math.sin(phase * 1.3).toFloat

    // The grave it is coming out of, glowing with her fire
    sb.fillOval(fx(-1f, 1.2f), fy(-1f, 1.2f), 15.5f * k, 5.4f * k, 0.04f, 0.08f, 0.03f, 0.9f * a, 14)
    sb.fillOval(fx(-1f, 1f), fy(-1f, 1f), 12f * k, 3.6f * k, 0.22f, 0.62f, 0.2f, a, 12)
    // Her fire licking up behind it, leaning back from the way it goes
    var dx = -m * 0.3f; var dy = -1f
    val dl = Math.sqrt(dx * dx + dy * dy).toFloat; dx /= dl; dy /= dl
    var f = 0
    while (f < 2) {
      val fl = (if (f == 0) 15f else 11f) * k * (0.8f + 0.2f * Math.sin(phase * 2.7 + f * 2.3).toFloat)
      val lx = if (f == 0) -9.5f else -3f
      Spirits.fire(sb, fx(lx, 0.5f), fy(lx, 0.5f), (if (f == 0) 5f else 4f) * k, dx, dy, fl,
        Math.sin(phase * 1.9 + f).toFloat * 3f * k, 2.6f * k, phase * 3.4 + f * 2.1, true, 2.4f,
        NF_IR, NF_IG, NF_IB, NF_DR, NF_DG, NF_DB, NF_MR, NF_MG, NF_MB, NF_LR, NF_LG, NF_LB, a)
      f += 1
    }
    // The skeleton: the far arm flung up behind, inked under the rest
    val ly = lurch
    var pass = 0
    while (pass < 2) {
      bone(sb, -0.5f, -14.5f + ly, -6f, -19.5f + ly, 1.7f, pass, shade = true, a)
      bone(sb, -6f, -19.5f + ly, -4.8f, -25f + ly, 1.5f, pass, shade = true, a)
      var g = 0
      while (g < 3) {
        val ga = -1.9f + g * 0.38f + reach * 0.3f
        bone(sb, -4.8f, -25f + ly, -4.8f + Math.cos(ga).toFloat * 3.4f, -25f + ly + Math.sin(ga).toFloat * 3.4f,
          0.95f, pass, shade = true, a)
        g += 1
      }
      // its spine down into the earth
      bone(sb, -2.4f, -1f, -0.6f, -14f + ly, 2.2f, pass, shade = false, a)
      pass += 1
    }
    // Its ribs: the dark of its chest, three ribs curving round it
    var n = Glyphs.ovalPts(1.6f, -9.4f + ly, 6.4f, 5.4f, 0.25f, 10)
    Venoms.inkFan(sb, fx(1.6f, -9.4f + ly), fy(1.6f, -9.4f + ly), n, 2.2f, BI_R, BI_G, BI_B, 0.95f * a)
    sb.fillPolygon(Glyphs._gx, Glyphs._gy, n, 0.16f, 0.2f, 0.1f, a)
    var r = 0
    while (r < 3) {
      val ry = -13.2f + r * 2.7f + ly
      _pvX(0) = fx(-1.6f, ry); _pvY(0) = fy(-1.6f, ry)
      _pvX(1) = fx(3.2f, ry - 0.9f); _pvY(1) = fy(3.2f, ry - 0.9f)
      _pvX(2) = fx(6.6f, ry + 1.6f - r * 0.4f); _pvY(2) = fy(6.6f, ry + 1.6f - r * 0.4f)
      sb.strokePolylineTapered(_pvX, _pvY, 3, 1.7f * k, 0.9f * k, BN_R, BN_G, BN_B, a, a)
      r += 1
    }
    // The mound of churned earth it rises out of, lit on its top
    n = Glyphs.lumpPts(fx(0.5f, 1f), fy(0.5f, 1f), 14f * k, 6.4f * k, 12, 0f, proj.id, 0.18f)
    val mcx = fx(0.5f, 1f); val mcy = fy(0.5f, 1f)
    Venoms.inkFan(sb, mcx, mcy, n, 2.6f, EI_R, EI_G, EI_B, 0.95f * a)
    sb.fillFanShaded(mcx - 2f * k, mcy - 4f * k, Glyphs._gx, Glyphs._gy, n, 0.55f,
      EL_R, EL_G, EL_B, a, EB_R, EB_G, EB_B, a, ED_R, ED_G, ED_B, a)
    // The skull: jaw and cranium inked as one, the bone lit on its crown
    val chatter = Math.abs(Math.sin(phase * 1.9).toFloat) * 1.4f
    n = Glyphs.ptsAt(RD_JAW, 0f, ly + chatter, 1f)
    Shafts.fillFat(sb, Glyphs._gx, Glyphs._gy, n, 1.2f, BI_R, BI_G, BI_B, 0.95f * a)
    n = Glyphs.ovalPts(5.4f, -19.6f + ly, 6.6f, 5.8f, -0.15f, 12)
    val scx = fx(5.4f, -19.6f + ly); val scy = fy(5.4f, -19.6f + ly)
    Venoms.inkFan(sb, scx, scy, n, 2.6f, BI_R, BI_G, BI_B, 0.95f * a)
    sb.fillFanShaded(scx - 2.6f * k, scy - 2.6f * k, Glyphs._gx, Glyphs._gy, n, 0.6f,
      BL_R, BL_G, BL_B, a, BN_R, BN_G, BN_B, a, BS_R, BS_G, BS_B, a)
    n = Glyphs.ptsAt(RD_JAW, 0f, ly + chatter, 1f)
    sb.fillPolygon(Glyphs._gx, Glyphs._gy, n, BS_R, BS_G, BS_B, a)
    Glyphs.gLine(sb, 4.6f, -12.8f + ly + chatter, 9.8f, -13.6f + ly + chatter, 0.7f, BI_R, BI_G, BI_B, 0.9f * a)
    // Its sockets burning green, its nose
    var e = 0
    while (e < 2) {
      val elx = if (e == 0) 5.2f else 9.2f
      val erx = if (e == 0) 2.1f else 1.5f
      Glyphs.gDot(sb, elx, -20f + ly, erx, 2.3f, 0.04f, 0.06f, 0.03f, a, 8)
      Glyphs.gDot(sb, elx + 0.3f, -19.8f + ly, erx * 0.55f, 1.2f, 0.5f, 1f, 0.42f, a, 6)
      e += 1
    }
    _polyXs3(0) = fx(9.8f, -17.6f + ly); _polyYs3(0) = fy(9.8f, -17.6f + ly)
    _polyXs3(1) = fx(11.2f, -16.2f + ly); _polyYs3(1) = fy(11.2f, -16.2f + ly)
    _polyXs3(2) = fx(9.4f, -15.8f + ly); _polyYs3(2) = fy(9.4f, -15.8f + ly)
    sb.fillPolygon(_polyXs3, _polyYs3, 3, 0.1f, 0.08f, 0.05f, a)
    // The near arm reaching ahead, clawing
    val ex = 8.4f + reach * 2f; val ey = -9.5f + ly
    val hx = 13f + reach * 3.4f; val hy = -13f + ly + reach * 1.2f
    pass = 0
    while (pass < 2) {
      bone(sb, 2.4f, -13.4f + ly, ex, ey, 1.9f, pass, shade = false, a)
      bone(sb, ex, ey, hx, hy, 1.7f, pass, shade = false, a)
      var g = 0
      while (g < 3) {
        val ga = -0.5f + g * 0.48f + reach * 0.5f
        val mx = hx + Math.cos(ga).toFloat * 2.6f; val my = hy + Math.sin(ga).toFloat * 2.6f
        val gb = ga + 0.4f + (1f - reach) * 0.7f
        bone(sb, hx, hy, mx, my, 1.15f, pass, shade = false, a)
        bone(sb, mx, my, mx + Math.cos(gb).toFloat * 2.2f, my + Math.sin(gb).toFloat * 2.2f, 0.9f, pass, shade = false, a)
        g += 1
      }
      pass += 1
    }
    // Her fire licking up in front of it, and the clods of earth it throws back
    Spirits.fire(sb, fx(6f, 2.6f), fy(6f, 2.6f), 3.2f * k, dx, dy, 10f * k * (0.8f + 0.2f * Math.sin(phase * 3.1).toFloat),
      Math.sin(phase * 2.2).toFloat * 1.6f * k, 0.9f * k, phase * 2.9, false, 2.2f,
      NF_IR, NF_IG, NF_IB, NF_DR, NF_DG, NF_DB, NF_MR, NF_MG, NF_MB, NF_LR, NF_LG, NF_LB, a)
    var c = 0
    while (c < 3) {
      val t = Glyphs.loop(tick, 0.05, c / 3.0 + proj.id * 0.29)
      val back = (8f + t * 22f) * ds
      val cx = sx - ndx * back + hash2(proj.id, c) * 6f * ds
      val cy = sy - ndy * back * 0.6f - (Math.sin(t * Math.PI).toFloat * 13f + 2f) * ds
      val cr = (2.4f - t) * ds
      sb.fillOval(cx, cy, cr + 1.2f, cr * 0.9f + 1.2f, EI_R, EI_G, EI_B, 0.9f * (1f - t) * a, 6)
      sb.fillOval(cx, cy, cr, cr * 0.9f, EB_R, EB_G, EB_B, (1f - t) * a, 6)
      c += 1
    }
    drawChargeCrackle(sx, sy - 12f * ds, 22f * ds, 0.3f, 0.85f, 0.2f, a, sb, phase, proj.chargeLevel)
  }

  /**
   * The Wail (no one throws it now): a ghost wailing, its mouth wide open and its eyes hollow, one inked
   * teardrop of pale blue streaming back, the cry ringing out either side of it in arcs of sound. It was a
   * face in a haze of rings and drips.
   */
  private[projectiles] def drawWail(proj: Projectile, sx: Float, sy: Float, sb: ShapeBatch, tick: Int): Unit = {
    val phase = (tick + proj.id * 41) * 0.4
    computeAllDynamics(proj, 0.72f, 0.82f, 0.94f, phase)
    val a = dynAlpha
    val ds = Math.min(dynScale, 1.3f)
    screenDir(proj)
    val ndx = _sdx; val ndy = _sdy
    val qx = -ndy; val qy = ndx
    Spirits.tailDir(ndx, ndy, 0.25f)
    val R = 15f * ds
    // Its cry, ringing out either side
    var e = 0
    while (e < 2) {
      val t = Glyphs.loop(tick, 0.03, e * 0.5 + proj.id * 0.17)
      val sg = if (e == 0) 1f else -1f
      val d = R * (1.1f + 0.9f * t)
      Spirits.soundArc(sb, sx + qx * sg * d, sy + qy * sg * d, qx * sg, qy * sg, R * (0.9f + 0.8f * t), 0.8f,
        (3.2f - 1.4f * t) * ds, 2.2f, 0.1f, 0.14f, 0.26f, 0.8f, 0.88f, 1f, (1f - t) * Math.min(1f, t * 5f) * a)
      e += 1
    }
    Spirits.ghost(sb, sx, sy, R, Spirits._tdx, Spirits._tdy, R * 2.2f, 0f, R * 0.4f, phase * 1.4, fine = true, 3f,
      0.1f, 0.14f, 0.26f, 0.6f, 0.7f, 0.9f, 0.9f, 0.95f, 1f, a)
    val lk = ndx * R * 0.14f
    sb.fillOval(sx + lk - R * 0.34f, sy - R * 0.2f, R * 0.18f, R * 0.26f, 0.06f, 0.07f, 0.16f, a, 8)
    sb.fillOval(sx + lk + R * 0.34f, sy - R * 0.2f, R * 0.18f, R * 0.26f, 0.06f, 0.07f, 0.16f, a, 8)
    val open = 0.75f + 0.25f * Math.abs(Math.sin(phase * 2)).toFloat
    sb.fillOval(sx + lk, sy + R * 0.34f, R * 0.24f + 1.2f, R * 0.36f * open + 1.2f, 0.1f, 0.14f, 0.26f, a, 10)
    sb.fillOval(sx + lk, sy + R * 0.34f, R * 0.24f, R * 0.36f * open, 0.05f, 0.05f, 0.12f, a, 10)
  }

  // ═══════════════════════════════════════════════════════════════
  //  The Ghoul's head (Devour)
  // ═══════════════════════════════════════════════════════════════
  // The Ghoul's head in two pieces, side on, each hinged at (-1, 0) with its teeth along y = 0
  private val DEV_UP = Array(-1.05f,0f, -1f,-0.55f, -0.55f,-0.95f, 0.15f,-0.98f, 0.75f,-0.62f, 0.98f,-0.12f, 0.9f,0f)
  private val DEV_LO = Array(-1.05f,0f, 0.85f,0f, 0.92f,0.14f, 0.6f,0.5f, -0.1f,0.62f, -0.8f,0.42f)
  private var _swc = 1f; private var _sws = 0f
  private var _swx = 0f; private var _swy = 0f
  // The Ghoul's: ink, its skin lit/body/rim, its lower jaw
  private final val GH_IR = 0.05f; private final val GH_IG = 0.13f; private final val GH_IB = 0.06f

  /** A point of a jaw swung about its hinge (by _swc/_sws), through the frame, into (_swx, _swy). */
  @inline private def swung(lx: Float, ly: Float): Unit = {
    val hx = lx + 1f
    val wx = hx * _swc - ly * _sws - 1f; val wy = hx * _sws + ly * _swc
    _swx = Glyphs.fx(wx, wy); _swy = Glyphs.fy(wx, wy)
  }

  private def swungPts(local: Array[Float]): Int = {
    val n = local.length / 2
    var i = 0
    while (i < n) { swung(local(i * 2), local(i * 2 + 1)); Glyphs._gx(i) = _swx; Glyphs._gy(i) = _swy; i += 1 }
    n
  }

  private def swungTri(x0: Float, y0: Float, x1: Float, y1: Float, x2: Float, y2: Float): Unit = {
    swung(x0, y0); _polyXs3(0) = _swx; _polyYs3(0) = _swy
    swung(x1, y1); _polyXs3(1) = _swx; _polyYs3(1) = _swy
    swung(x2, y2); _polyXs3(2) = _swx; _polyYs3(2) = _swy
  }

  /**
   * The Ghoul's Devour: its own head flying jaws first, side on, the top of it up whichever way it flies —
   * green skin glossy on its crown, its ragged black hair and torn ear, the yellow eye with its red pupil
   * glaring under a brow, crooked yellow teeth round a dark mouth with its tongue out — inked as one, chewing
   * as it comes and snapping shut on the hitbox, ichor slobbered off behind it.
   */
  private[projectiles] def drawDevour(proj: Projectile, sx: Float, sy: Float, sb: ShapeBatch, tick: Int): Unit = {
    val phase = (tick + proj.id * 23) * 0.45
    computeAllDynamics(proj, 0.5f, 0.8f, 0.4f, phase)
    val a = dynAlpha
    val ds = Math.min(dynScale, 1.3f)
    screenDir(proj)
    val ndx = _sdx; val ndy = _sdy
    val px = -ndy; val py = ndx
    val s = 18.5f * ds
    // Chewing as it comes, shut over the last of its reach
    val shut = clampF((_lifePct - 0.7f) / 0.25f, 0f, 1f)
    val open = (0.14f + 0.4f * (0.5f + 0.5f * Math.sin(phase * 0.7).toFloat)) * (1f - shut * shut)
    val m = if (ndx < -0.05f) -1f else 1f
    Glyphs.frame(sx - ndx * 0.8f * s, sy - ndy * 0.8f * s, Math.atan2(m * ndy, m * ndx).toFloat, s, m)
    val iw = 0.075f * s + 0.9f

    // Ichor slobbered off behind it
    var i = 0
    while (i < 4) {
      val t = Glyphs.loop(tick, 0.045, i / 4.0 + proj.id * 0.13)
      val lat = hash2(proj.id + 5, i) * 0.7f * s
      val bx = sx - ndx * (1.7f * s + t * 2.6f * s) + px * lat
      val by = sy - ndy * (1.7f * s + t * 2.6f * s) + py * lat + t * t * 0.8f * s
      val dr = (0.12f + (1f - t) * 0.1f) * s
      sb.fillOval(bx, by, dr + 1f, dr * 1.25f + 1f, 0.08f, 0.2f, 0.05f, 0.9f * (1f - t) * a, 8)
      sb.fillOval(bx, by, dr, dr * 1.25f, 0.62f, 0.9f, 0.3f, (1f - t) * a, 8)
      i += 1
    }
    val uc = Math.cos(-open).toFloat; val us = Math.sin(-open).toFloat
    val lc = Math.cos(open * 0.8f).toFloat; val ls = Math.sin(open * 0.8f).toFloat
    // Its hair, ragged off the back of its head, and its torn ear: inked under the head
    _swc = uc; _sws = us
    var h = 0
    while (h < 3) {
      val hx = -0.7f + h * 0.42f
      swungTri(hx - 0.3f, -0.72f + h * 0.12f, hx + 0.22f, -0.92f + h * 0.02f, hx - 0.62f - h * 0.08f, -1.42f + h * 0.18f)
      Shafts.fillFat(sb, _polyXs3, _polyYs3, 3, iw * 0.5f, GH_IR, GH_IG, GH_IB, 0.95f * a)
      sb.fillPolygon(_polyXs3, _polyYs3, 3, 0.16f, 0.18f, 0.14f, a)
      h += 1
    }
    swungTri(-0.92f, -0.45f, -0.55f, -0.88f, -1.25f, -1.38f)
    Shafts.fillFat(sb, _polyXs3, _polyYs3, 3, iw * 0.5f, GH_IR, GH_IG, GH_IB, 0.95f * a)
    sb.fillPolygon(_polyXs3, _polyYs3, 3, 0.4f, 0.6f, 0.38f, a)
    // The dark of the mouth, and the tongue in it
    _swc = uc; _sws = us; swung(0.9f, 0f); _polyXs3(1) = _swx; _polyYs3(1) = _swy
    _swc = lc; _sws = ls; swung(0.85f, 0f); _polyXs3(2) = _swx; _polyYs3(2) = _swy
    _polyXs3(0) = Glyphs.fx(-1f, 0f); _polyYs3(0) = Glyphs.fy(-1f, 0f)
    sb.fillPolygon(_polyXs3, _polyYs3, 3, 0.2f, 0.03f, 0.1f, 0.96f * a)
    if (open > 0.12f) {
      swungTri(-0.5f, -0.02f, 0.55f, -0.03f, 0.3f, -0.2f * open / 0.54f - 0.04f)
      sb.fillPolygon(_polyXs3, _polyYs3, 3, 0.95f, 0.5f, 0.6f, a)
    }
    // Each jaw: its teeth, then itself over their roots, inked as one
    var jaw = 0
    while (jaw < 2) {
      val upper = jaw == 1
      if (upper) { _swc = uc; _sws = us } else { _swc = lc; _sws = ls }
      val sg = if (upper) 1f else -1f
      var k = 0
      while (k < 5) {
        val x = (if (upper) -0.22f else -0.1f) + k * 0.24f
        val len = (0.22f + 0.17f * Glyphs.hash01(k * 7 + jaw, 3)) * sg
        swungTri(x - 0.115f, 0f, x + 0.115f, 0f, x + 0.04f * sg, len)
        Shafts.fillFat(sb, _polyXs3, _polyYs3, 3, 0.8f, 0.1f, 0.12f, 0.04f, 0.95f * a)
        sb.fillPolygon(_polyXs3, _polyYs3, 3, 1f, 0.95f, 0.66f, a)
        k += 1
      }
      val n = swungPts(if (upper) DEV_UP else DEV_LO)
      Shafts.fillFat(sb, Glyphs._gx, Glyphs._gy, n, iw, GH_IR, GH_IG, GH_IB, 0.95f * a)
      if (upper) {
        swung(-0.15f, -0.5f)
        sb.fillFanShaded(_swx + KEY_LIGHT_X * 0.25f * s, _swy + KEY_LIGHT_Y * 0.25f * s, Glyphs._gx, Glyphs._gy, n, 0.55f,
          0.64f, 0.88f, 0.46f, a, 0.44f, 0.7f, 0.34f, a, 0.28f, 0.48f, 0.22f, a)
      } else sb.fillPolygon(Glyphs._gx, Glyphs._gy, n, 0.34f, 0.54f, 0.28f, a)
      jaw += 1
    }
    // On the head: the eye glaring under its brow, a nostril, the seam of its cheek
    _swc = uc; _sws = us
    swung(0.26f, -0.5f)
    sb.fillOval(_swx, _swy, 0.3f * s + 1.1f, 0.3f * s + 1.1f, GH_IR, GH_IG, GH_IB, 0.95f * a, 12)
    sb.fillOval(_swx, _swy, 0.3f * s, 0.3f * s, 1f, 0.92f, 0.3f, a, 12)
    sb.fillOval(_swx + ndx * 0.07f * s, _swy + ndy * 0.07f * s, 0.13f * s, 0.13f * s, 0.88f, 0.1f, 0.08f, a, 8)
    sb.fillOval(_swx - 0.1f * s, _swy - 0.12f * s, 0.06f * s, 0.06f * s, 1f, 1f, 1f, a, 5)
    swung(-0.06f, -0.86f); val bx0 = _swx; val by0 = _swy
    swung(0.6f, -0.62f)
    sb.strokeLine(bx0, by0, _swx, _swy, 0.12f * s, GH_IR, GH_IG, GH_IB, 0.95f * a)
    swung(0.8f, -0.3f)
    sb.fillOval(_swx, _swy, 0.06f * s, 0.06f * s, 0.1f, 0.2f, 0.1f, 0.9f * a, 6)
    drawChargeCrackle(sx, sy, 1.4f * s, 0.5f, 0.8f, 0.4f, a, sb, phase, proj.chargeLevel)
  }

  // ═══════════════════════════════════════════════════════════════
  //  The Reaper's scythe
  // ═══════════════════════════════════════════════════════════════
  // The scythe's blade in its own frame (the snath along x, its head at +x): a band from its heel on
  // the snath's end round to its point, its spine the outer run and its cutting edge, on the inside
  // of the curve, the inner run reversed (fillRibbon's layout); and the same band pushed out by its ink
  private final val SCY_N = 9
  private def scyBlade(grow: Float): Array[Float] = {
    val out = new Array[Float](SCY_N * 4)
    var i = 0
    while (i < SCY_N) {
      val t = i.toFloat / (SCY_N - 1); val m = 1f - t
      val bx = m * m * 1.02f + 2 * t * m * 1.3f + t * t * -0.3f
      val by = m * m * -0.02f + 2 * t * m * -1.2f + t * t * -1.5f
      val dx = 2 * m * (1.3f - 1.02f) + 2 * t * (-0.3f - 1.3f)
      val dy = 2 * m * (-1.2f + 0.02f) + 2 * t * (-1.5f + 1.2f)
      val len = Math.sqrt(dx * dx + dy * dy).toFloat
      var nx = -dy / len; var ny = dx / len
      if (nx * (0.2f - bx) + ny * (-0.4f - by) < 0f) { nx = -nx; ny = -ny }
      val w = 0.36f * Math.pow(m, 0.85).toFloat + 0.02f
      // past its point the ink runs on a little, drawn to a point
      val ext = if (i == SCY_N - 1) grow * 1.6f else 0f
      out(i * 2) = bx - nx * grow + dx / len * ext; out(i * 2 + 1) = by - ny * grow + dy / len * ext
      val j = 2 * SCY_N - 1 - i
      out(j * 2) = bx + nx * (w + grow) + dx / len * ext; out(j * 2 + 1) = by + ny * (w + grow) + dy / len * ext
      i += 1
    }
    out
  }
  private val SCY_BLADE = scyBlade(0f)
  private val SCY_INK = scyBlade(0.075f)
  private val SCY_SNATH = Array(-1.5f,-0.09f, 1.1f,-0.09f, 1.1f,0.09f, -1.5f,0.09f)
  private val SCY_COLLAR = Array(0.82f,-0.14f, 1.16f,-0.14f, 1.16f,0.14f, 0.82f,0.14f)

  /**
   * The Reaper's scythe, thrown: the scythe off its shoulder tumbling end over end over the ground — the long
   * dark snath with its two grips, the little skull it wears at its head grinning red-eyed, the dark steel
   * blade curving off its head to a point, deepening from its pale cutting edge to its spine, inked as one —
   * with the violet of the Reaper's swing swept round behind the blade.
   */
  private[projectiles] def drawScythe(proj: Projectile, sx: Float, sy: Float, sb: ShapeBatch, tick: Int): Unit = {
    val spin = tick * 0.3 + proj.id * 2.3
    computeAllDynamics(proj, 0.62f, 0.45f, 0.95f, spin)
    val a = dynAlpha
    val ds = Math.min(dynScale, 1.3f)
    val k = 26f * ds
    import Glyphs.{fx, fy}

    sb.fillOval(sx + 3f, sy + 15f * ds, 30f * ds, 9f * ds, 0f, 0f, 0f, 0.2f * a, 12)
    // The swing, swept round behind the blade's point (which lies 1.77 radians back of the snath)
    Slashes.swoosh(sb, sx, sy, spin.toFloat - 1.77f, 3f, k * 1.6f, k * 0.62f, ISO_Y, 12, 0f,
      0f, 0f, 0f, 0.3f, 0.1f, 0.62f, 0.66f, 0.42f, 1f, 0.8f * a, 0.3f)
    Glyphs.frame(sx, sy, spin.toFloat, k, 1f, ISO_Y)
    // Ink first, all of it: the snath, the collar, the blade
    var n = Glyphs.pts(SCY_SNATH)
    Shafts.fillFat(sb, Glyphs._gx, Glyphs._gy, n, 1.3f, INK_R, INK_G, INK_B, 0.95f * a)
    n = Glyphs.pts(SCY_COLLAR)
    Shafts.fillFat(sb, Glyphs._gx, Glyphs._gy, n, 1.3f, INK_R, INK_G, INK_B, 0.95f * a)
    n = Glyphs.pts(SCY_INK)
    sb.fillRibbon(Glyphs._gx, Glyphs._gy, n, INK_R, INK_G, INK_B, 0.95f * a)
    // The snath, its grain lit, its two grips
    n = Glyphs.pts(SCY_SNATH)
    sb.fillPolygon(Glyphs._gx, Glyphs._gy, n, 0.32f, 0.21f, 0.14f, a)
    Glyphs.gLine(sb, -1.4f, -0.035f, 0.8f, -0.035f, 0.045f, 0.6f, 0.44f, 0.3f, 0.85f * a)
    var g = 0
    while (g < 2) {
      val gx = if (g == 0) -0.75f else 0.05f
      Glyphs.gLine(sb, gx, 0.05f, gx, 0.34f, 0.18f, INK_R, INK_G, INK_B, 0.95f * a)
      Glyphs.gLine(sb, gx, 0.06f, gx, 0.3f, 0.09f, 0.4f, 0.28f, 0.18f, a)
      g += 1
    }
    // The blade: dark steel deepening from its pale edge to its spine, the edge lit white
    n = Glyphs.pts(SCY_BLADE)
    sb.fillRibbonGradient(Glyphs._gx, Glyphs._gy, n, 0.3f, 0.3f, 0.42f, a, 0.86f, 0.86f, 1f, a)
    var i = 0
    while (i < SCY_N) {
      val j = n - 1 - i
      _pvX(i) = Glyphs._gx(j) * 0.88f + Glyphs._gx(i) * 0.12f; _pvY(i) = Glyphs._gy(j) * 0.88f + Glyphs._gy(i) * 0.12f
      i += 1
    }
    sb.strokePolylineTapered(_pvX, _pvY, SCY_N, 0.1f * k, 0.03f * k, 1f, 1f, 1f, a, a)
    n = Glyphs.pts(SCY_COLLAR)
    sb.fillPolygon(Glyphs._gx, Glyphs._gy, n, 0.5f, 0.52f, 0.62f, a)
    // The little skull it wears at its head, grinning red-eyed
    val skx = fx(0.98f, 0.2f); val sky = fy(0.98f, 0.2f)
    val sr = 0.17f * k
    sb.fillOval(skx, sky, sr + 1.4f, sr * 0.92f + 1.4f, INK_R, INK_G, INK_B, 0.95f * a, 9)
    sb.fillOval(skx, sky, sr, sr * 0.92f, BN_R, BN_G, BN_B, a, 9)
    sb.fillOval(skx - sr * 0.36f, sky - sr * 0.05f, sr * 0.26f, sr * 0.3f, 0.95f, 0.15f, 0.12f, a, 5)
    sb.fillOval(skx + sr * 0.36f, sky - sr * 0.05f, sr * 0.26f, sr * 0.3f, 0.95f, 0.15f, 0.12f, a, 5)
    // A glint as the edge comes round to the light
    val glint = Math.sin(spin * 2 + proj.id).toFloat
    if (glint > 0.72f)
      Shafts.glint(sb, fx(0.75f, -1.25f), fy(0.75f, -1.25f), k * 0.55f * (glint - 0.72f) / 0.28f, 1f, 0.96f, 1f, 0.95f * a)
    drawChargeCrackle(sx, sy, k, 0.62f, 0.45f, 0.95f, a, sb, spin, proj.chargeLevel)
    drawReturnGhosts(sx, sy, k, 0.62f, 0.45f, 0.95f, a, sb, proj)
  }
}
