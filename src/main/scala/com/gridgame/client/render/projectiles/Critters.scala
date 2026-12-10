package com.gridgame.client.render.projectiles

import com.gridgame.common.model.Projectile
import com.gridgame.client.gl.ShapeBatch
import ProjectileKit._
import Glyphs._
import Venoms.{gloss, inkFan}

/**
 * The beasts' own, drawn as theirs: the Jellyfish's sting as a little jellyfish of itself, its face the
 * Jellyfish's, crackling; the Spider's web, spun and flung with the spider riding it; the Mantis's strike,
 * the mantis itself lunging side on with its raptorial arms snapping; the Gorilla's ground pound, slabs of
 * turf heaved up in a wave with its knuckles printed in the ground behind. They were an orb with sparks,
 * a white ball of strands, a void orb, and a brown ring on the ground; since the sprite quality pass
 * (2026-12-09) each is inked as one silhouette, with a face where it has one and no soft glow under it:
 * render/projectiles/CLAUDE.md, *Venom and the beasts*.
 */
private[render] object Critters {

  // ── The Jellyfish ──
  private final val BELL_N = 14
  private val _tentX = new Array[Float](24)
  private val _tentY = new Array[Float](24)
  // Its own: ink, its bell's pink lit to deep, its spots' yellow, its tentacles' lilac (its sprite's)
  private final val JF_IR = 0.36f; private final val JF_IG = 0.07f; private final val JF_IB = 0.32f

  /** Its bell in the frame: the dome toward +x, `rx` along and `ry` across, its rim at its back scalloped. */
  private def bellPts(rx: Float, ry: Float): Int = {
    var i = 0
    while (i < 9) {
      val th = -Math.PI / 2 + i * (Math.PI / 8)
      val lx = Math.cos(th).toFloat * rx; val ly = Math.sin(th).toFloat * ry
      _gx(i) = fx(lx, ly); _gy(i) = fy(lx, ly)
      i += 1
    }
    // The rim, from the dome's foot round to its other: three scallops, two notches
    var s = 0
    while (s < 5) {
      val ly = ry * (0.7f - s * 0.35f)
      val lx = if ((s & 1) == 0) -0.34f * rx else -0.08f * rx
      _gx(9 + s) = fx(lx, ly); _gy(9 + s) = fy(lx, ly)
      s += 1
    }
    BELL_N
  }

  /**
   * The Jellyfish's sting: a little jellyfish of itself, swimming bell first — its glossy pink bell squeezing
   * and opening as it swims, the yellow spots round its rim and the gem on its crown that the Jellyfish has,
   * its face (big glossy eyes, a blush, a smile) upright whichever way it swims — its tentacles and frilled
   * arms trailing, inked, and electricity jumping between them.
   */
  private[projectiles] def drawBabyJelly(proj: Projectile, sx: Float, sy: Float, sb: ShapeBatch, tick: Int): Unit = {
    val phase = (tick + proj.id * 37) * 0.35
    computeAllDynamics(proj, 0.95f, 0.55f, 0.85f, phase)
    val a = dynAlpha
    val ds = Math.min(dynScale, 1.3f)
    screenDir(proj)
    val ndx = _sdx; val ndy = _sdy
    val k = 1.45f * ds
    val pulse = 0.5f + 0.5f * Math.sin(phase * 1.6).toFloat
    val rx = 8.2f + 1.8f * pulse; val ry = 10.8f - 1.8f * pulse
    val bx = sx - ndx * rx * k; val by = sy - ndy * rx * k
    headingFrame(bx, by, ndx, ndy, k)

    // Its tentacles, trailing and waving, inked: four from its rim
    var tt = 0
    while (tt < 4) {
      val lat = (if (tt < 2) -1f else 1f) * (if ((tt & 1) == 0) 0.64f else 0.22f) * ry
      var pass = 0
      while (pass < 2) {
        var i = 0
        while (i < 6) {
          val u = i / 5f
          val lx = -0.2f * rx - u * 27f
          val ly = lat * (1f - 0.3f * u) + Math.sin(phase * 2.0 - u * 6.0 + tt * 1.3).toFloat * 2.6f * u
          _pvX(i) = fx(lx, ly); _pvY(i) = fy(lx, ly)
          _pvW(i) = (2f * (1f - u) + 0.5f) * k + (if (pass == 0) 1.8f else 0f)
          _pvA(i) = a * (1f - u * 0.75f)
          if (pass == 0) { _tentX(tt * 6 + i) = _pvX(i); _tentY(tt * 6 + i) = _pvY(i) }
          i += 1
        }
        if (pass == 0) sb.strokePolylineVar(_pvX, _pvY, _pvW, _pvA, 6, JF_IR, JF_IG, JF_IB)
        else sb.strokePolylineVar(_pvX, _pvY, _pvW, _pvA, 6, 0.84f, 0.6f, 0.94f)
        pass += 1
      }
      tt += 1
    }
    // Its frilled arms, down the middle, paler
    var arm = -1f
    while (arm <= 1f) {
      var pass = 0
      while (pass < 2) {
        var i = 0
        while (i < 6) {
          val u = i / 5f
          val lx = -0.15f * rx - u * 20f
          val ly = arm * 2.2f + Math.sin(phase * 2.6 - u * 8.0 + arm).toFloat * 1.8f
          _pvX(i) = fx(lx, ly); _pvY(i) = fy(lx, ly)
          _pvW(i) = (3.4f * (1f - u) + 0.9f) * (1f + 0.28f * Math.sin(u * 14.0 + phase * 3).toFloat) * k +
            (if (pass == 0) 1.8f else 0f)
          _pvA(i) = a * (1f - u * 0.65f)
          i += 1
        }
        if (pass == 0) sb.strokePolylineVar(_pvX, _pvY, _pvW, _pvA, 6, JF_IR, JF_IG, JF_IB)
        else sb.strokePolylineVar(_pvX, _pvY, _pvW, _pvA, 6, 1f, 0.8f, 0.95f)
        pass += 1
      }
      arm += 2f
    }
    // Electricity jumping across its tentacles, struck again twenty times a second: a jagged bolt, kinked twice
    val epoch = (tick + proj.id * 5) / 3
    if (hash01(proj.id * 41, epoch) < 0.8f) {
      val u0 = 1 + (hash01(proj.id * 37, epoch) * 3f).toInt
      val x0 = _tentX(u0); val y0 = _tentY(u0)
      val x1 = _tentX(18 + u0); val y1 = _tentY(18 + u0)
      val dx = x1 - x0; val dy = y1 - y0
      val kink = (2.2f + 1.4f * hash01(proj.id + 7, epoch)) * ds * (if ((epoch & 1) == 0) 1f else -1f)
      _pvX(0) = x0; _pvY(0) = y0
      _pvX(1) = x0 + dx * 0.36f + ndx * kink; _pvY(1) = y0 + dy * 0.36f + ndy * kink
      _pvX(2) = x0 + dx * 0.64f - ndx * kink; _pvY(2) = y0 + dy * 0.64f - ndy * kink
      _pvX(3) = x1; _pvY(3) = y1
      sb.strokePolyline(_pvX, _pvY, 4, 2.6f * ds, 0.3f, 0.16f, 0.04f, 0.9f * a)
      sb.strokePolyline(_pvX, _pvY, 4, 1.2f * ds, 1f, 0.95f, 0.45f, a)
    }
    // The bell: inked as one and glossy, a dome toward where it swims
    var n = bellPts(rx, ry)
    val gcx = fx(0.2f * rx, 0f); val gcy = fy(0.2f * rx, 0f)
    inkFan(sb, gcx, gcy, n, 2.6f, JF_IR, JF_IG, JF_IB, 0.95f * a)
    gloss(sb, gcx, gcy, n, rx * k, ry * k, 0.5f, 1f, 0.9f, 0.98f, 0.97f, 0.6f, 0.88f, 0.78f, 0.34f, 0.7f, a)
    // The yellow spots round its rim, and the gem on its crown
    var d = 0
    while (d < 4) {
      val ly = ry * (if (d < 2) -1f else 1f) * (if ((d & 1) == 0) 0.62f else 0.22f)
      gDot(sb, -0.02f * rx, ly, 1.15f, 1.15f, 1f, 0.86f, 0.34f, a, 6)
      d += 1
    }
    val gx0 = fx(0.86f * rx, 0f); val gy0 = fy(0.86f * rx, 0f)
    val gs = 1.7f * k
    _polyXs4(0) = gx0; _polyYs4(0) = gy0 - gs
    _polyXs4(1) = gx0 + gs * 0.7f; _polyYs4(1) = gy0
    _polyXs4(2) = gx0; _polyYs4(2) = gy0 + gs
    _polyXs4(3) = gx0 - gs * 0.7f; _polyYs4(3) = gy0
    Shafts.fillFat(sb, _polyXs4, _polyYs4, 4, 1f, JF_IR, JF_IG, JF_IB, 0.95f * a)
    sb.fillPolygon(_polyXs4, _polyYs4, 4, 0.66f, 0.92f, 1f, a)
    sb.fillOval(gx0 - gs * 0.2f, gy0 - gs * 0.35f, gs * 0.22f, gs * 0.22f, 1f, 1f, 1f, a, 5)
    // Its face, upright on screen in the middle of the bell, blinking now and then
    val fcx = fx(0.28f * rx, 0f); val fcy = fy(0.28f * rx, 0f) + 0.6f * k
    val blink = if (Math.floorMod(tick + proj.id * 13, 97) < 3) 0.2f else 1f
    var e = -1f
    while (e <= 1f) {
      val ex = fcx + e * 3.2f * k; val ey = fcy - 0.4f * k
      sb.fillOval(ex, ey, 1.7f * k, 2.15f * k * blink, 0.18f, 0.04f, 0.16f, a, 8)
      if (blink > 0.5f) {
        sb.fillOval(ex - 0.5f * k, ey - 0.8f * k, 0.72f * k, 0.72f * k, 1f, 1f, 1f, a, 6)
        sb.fillOval(ex + 0.5f * k, ey + 0.6f * k, 0.3f * k, 0.3f * k, 1f, 1f, 1f, 0.9f * a, 5)
      }
      sb.fillOval(fcx + e * 4.6f * k, fcy + 1.6f * k, 1.4f * k, 0.8f * k, 1f, 0.42f, 0.66f, 0.85f * a, 6)
      e += 2f
    }
    _pvX(0) = fcx - 1f * k; _pvY(0) = fcy + 1.5f * k
    _pvX(1) = fcx; _pvY(1) = fcy + 2.2f * k
    _pvX(2) = fcx + 1f * k; _pvY(2) = fcy + 1.5f * k
    sb.strokePolyline(_pvX, _pvY, 3, 0.65f * k, 0.18f, 0.04f, 0.16f, a)
  }

  // ── The Spider ──
  private final val WEB_SPOKES = 8
  private val _web = new Array[Float](WEB_SPOKES * 4)
  private val WEB_C = Math.cos(0.2).toFloat; private val WEB_S = Math.sin(0.2).toFloat

  /** A ring of the web at radius `r`: a point on each spoke and one sagging in between, through the frame
    * (turned 0.2 in it) into _gx/_gy. */
  private def webRing(r: Float, sag: Float): Int = {
    var s = 0
    while (s < WEB_SPOKES) {
      val th = s * (2 * Math.PI / WEB_SPOKES)
      val th2 = th + Math.PI / WEB_SPOKES
      _web(s * 4) = Math.cos(th).toFloat * r; _web(s * 4 + 1) = Math.sin(th).toFloat * r
      _web(s * 4 + 2) = Math.cos(th2).toFloat * r * sag; _web(s * 4 + 3) = Math.sin(th2).toFloat * r * sag
      s += 1
    }
    val m = WEB_SPOKES * 2
    var q = 0
    while (q < m) {
      val lx = _web(q * 2); val ly = _web(q * 2 + 1)
      val tx = lx * WEB_C - ly * WEB_S; val ty = lx * WEB_S + ly * WEB_C
      _gx(q) = fx(tx, ty); _gy(q) = fy(tx, ty)
      q += 1
    }
    m
  }

  /** The web in the frame: its spokes (four threads through the hub) and `rings` rings from `r0`, `dr` apart,
    * in two passes, its ink then its silk, so it reads on snow and on the dark floors. */
  private def web(sb: ShapeBatch, spoke: Float, r0: Float, dr: Float, rings: Int, inkW: Float, silkW: Float, a: Float): Unit = {
    var pass = 0
    while (pass < 2) {
      val w = if (pass == 0) inkW else silkW
      val r = if (pass == 0) 0.16f else 0.98f; val g = if (pass == 0) 0.12f else 0.98f; val b = if (pass == 0) 0.22f else 0.96f
      val al = if (pass == 0) 0.75f * a else a
      var sp = 0
      while (sp < WEB_SPOKES / 2) {
        val th = sp * (2 * Math.PI / WEB_SPOKES) + 0.2
        val c = Math.cos(th).toFloat * spoke; val s = Math.sin(th).toFloat * spoke
        gLine(sb, -c, -s, c, s, w * 0.85f, r, g, b, al)
        sp += 1
      }
      var ring = 0
      while (ring < rings) {
        val m = webRing(r0 + ring * dr, 0.84f)
        sb.strokePolygon(_gx, _gy, m, w * _fk, r, g, b, al)
        ring += 1
      }
      pass += 1
    }
  }

  /** A glossy bead of glue or dew on the web at (lx, ly) in the frame. */
  @inline private def bead(sb: ShapeBatch, lx: Float, ly: Float, r: Float, cr: Float, cg: Float, cb: Float, a: Float): Unit = {
    gDot(sb, lx, ly, r, r, cr, cg, cb, a, 6)
    gDot(sb, lx - r * 0.35f, ly - r * 0.4f, r * 0.38f, r * 0.38f, 1f, 1f, 1f, a, 4)
  }

  /**
   * The Spider's web trap (retired: nobody throws it now): a sticky net flung open, lying over the ground
   * and spreading as it flies to where it will settle, inked so it reads on snow, beaded with glossy glue,
   * two threads trailing back to the Spider.
   */
  private[projectiles] def drawWebTrap(proj: Projectile, sx: Float, sy: Float, sb: ShapeBatch, tick: Int): Unit = {
    val phase = (tick + proj.id * 29) * 0.3
    computeAllDynamics(proj, 0.95f, 0.95f, 0.92f, phase)
    val a = dynAlpha
    screenDir(proj)
    val ndx = _sdx; val ndy = _sdy
    // Bunched as it leaves, spread wide as it reaches where it lands
    val open = 0.55f + 0.45f * Math.min(1f, _lifePct * 1.6f)
    val k = 2f * open
    val cy = sy - 3f

    var t = 0
    while (t < 2) {
      val off = (t * 2 - 1) * 6f
      _pvX(0) = sx - ndy * off; _pvY(0) = cy + ndx * off * 0.5f
      _pvX(1) = _pvX(0) - ndx * 42f; _pvY(1) = _pvY(0) - ndy * 42f
      sb.strokePolylineTapered(_pvX, _pvY, 2, 2.8f, 0.8f, 0.16f, 0.12f, 0.22f, 0.6f * a, 0f)
      sb.strokePolylineTapered(_pvX, _pvY, 2, 1.3f, 0.4f, 0.98f, 0.98f, 0.96f, 0.95f * a, 0f)
      t += 1
    }
    sb.fillOval(sx, sy + 4f, 17f * k, 8f * k, 0f, 0f, 0f, 0.18f * a, 12)
    frame(sx, cy, (phase * 0.12).toFloat, k, 1f, 0.55f)
    web(sb, 17.5f, 4.6f, 5f, 3, 1.5f, 0.7f, a)
    var d = 0
    while (d < 5) {
      val sp = (hash01(proj.id + 11, d) * 7.99f).toInt
      val rr = 4.6f + (d % 3) * 5f
      val th = sp * (2 * Math.PI / WEB_SPOKES) + 0.2
      bead(sb, Math.cos(th).toFloat * rr, Math.sin(th).toFloat * rr, 1.1f, 0.98f, 0.92f, 0.56f, a)
      d += 1
    }
    gDot(sb, 0f, 0f, 1.9f, 1.9f, 0.2f, 0.16f, 0.26f, 0.8f * a, 8)
    gDot(sb, 0f, 0f, 1.3f, 1.3f, 0.98f, 0.98f, 0.96f, a, 8)
  }

  // The spider: its legs from its head, a side's four, knee and foot (x, y), top to bottom
  private val LEG_KNEE = Array(5.4f, -4.6f, 6.6f, -1.8f, 6.8f, 1.6f, 6f, 4.8f)
  private val LEG_FOOT = Array(8.4f, -1.6f, 9.2f, 1.4f, 8.8f, 4.4f, 7.2f, 7.6f)
  // Its colours, its sprite's: ink, purple lit to deep, the red of its eyes and its hourglass
  private final val SP_IR = 0.06f; private final val SP_IG = 0.02f; private final val SP_IB = 0.08f

  /**
   * The Spider's web shot: a web, spun and flung — spokes and rings of silk inked so they read on snow,
   * dew on it, turning slowly as it flies, a dragline paying out behind it — with the spider riding at its
   * hub, facing us as its sprite does: a glossy purple body with the red hourglass on it, its four red eyes
   * shining, its legs out round it, stepping.
   */
  private[projectiles] def drawSpiderWeb(proj: Projectile, sx: Float, sy: Float, sb: ShapeBatch, tick: Int): Unit = {
    val phase = (tick + proj.id * 29) * 0.35
    computeAllDynamics(proj, 0.95f, 0.95f, 0.92f, phase)
    val a = dynAlpha
    val ds = Math.min(dynScale, 1.3f)
    screenDir(proj)
    val ndx = _sdx; val ndy = _sdy
    val k = 1.4f * ds
    val dir = if (ndx < 0f) -1f else 1f
    val cx = sx; val cy = sy - 2f * ds

    // The dragline paying out behind it
    _pvX(0) = cx; _pvY(0) = cy; _pvX(1) = cx - ndx * 50f * ds; _pvY(1) = cy - ndy * 50f * ds
    sb.strokePolylineTapered(_pvX, _pvY, 2, 3.2f * ds, 0.8f, 0.16f, 0.12f, 0.22f, 0.6f * a, 0f)
    sb.strokePolylineTapered(_pvX, _pvY, 2, 1.5f * ds, 0.4f, 0.98f, 0.98f, 0.96f, 0.95f * a, 0f)
    frame(cx, cy, (phase * 0.25).toFloat * dir, k, 1f, 0.9f)
    web(sb, 16.5f, 5f, 4.8f, 3, 1.7f, 0.8f, a)
    var d = 0
    while (d < 3) {
      val s = (hash01(proj.id + 3, d) * 7.99f).toInt
      val rr = 9.8f + (d % 2) * 4.8f
      val th = s * (2 * Math.PI / WEB_SPOKES) + 0.2
      bead(sb, Math.cos(th).toFloat * rr, Math.sin(th).toFloat * rr, 0.95f, 0.8f, 0.94f, 1f, a)
      d += 1
    }
    // The spider riding it, upright, facing us
    frame(cx, cy, 0f, k)
    val step = Math.sin(phase * 2.4).toFloat * 0.6f
    var side = -1f
    while (side <= 1f) {
      var l = 0
      while (l < 4) {
        val st = if (((l + (if (side > 0f) 1 else 0)) & 1) == 0) step else -step
        val hy = 1f + l * 0.8f
        _pvX(0) = fx(side * 2f, hy); _pvY(0) = fy(side * 2f, hy)
        _pvX(1) = fx(side * LEG_KNEE(l * 2), LEG_KNEE(l * 2 + 1) + st); _pvY(1) = fy(side * LEG_KNEE(l * 2), LEG_KNEE(l * 2 + 1) + st)
        _pvX(2) = fx(side * LEG_FOOT(l * 2), LEG_FOOT(l * 2 + 1)); _pvY(2) = fy(side * LEG_FOOT(l * 2), LEG_FOOT(l * 2 + 1))
        sb.strokePolyline(_pvX, _pvY, 3, 1.35f * k, 0.13f, 0.06f, 0.17f, a)
        l += 1
      }
      side += 2f
    }
    // Its body, round and glossy, the hourglass on it; its head under it
    var n = ovalPts(0f, -2.4f, 4.6f, 4.2f, 0f, 12)
    val ax = fx(0f, -2.4f); val ay = fy(0f, -2.4f)
    inkFan(sb, ax, ay, n, 2.4f, SP_IR, SP_IG, SP_IB, 0.95f * a)
    gloss(sb, ax, ay, n, 4.6f * k, 4.2f * k, 0.55f, 0.66f, 0.48f, 0.78f, 0.34f, 0.19f, 0.44f, 0.15f, 0.06f, 0.21f, a)
    _gx(0) = fx(-1.2f, -4.4f); _gy(0) = fy(-1.2f, -4.4f)
    _gx(1) = fx(1.2f, -4.4f); _gy(1) = fy(1.2f, -4.4f)
    _gx(2) = fx(0f, -2.8f); _gy(2) = fy(0f, -2.8f)
    sb.fillPolygon(_gx, _gy, 3, 0.94f, 0.16f, 0.2f, a)
    _gx(0) = fx(-1.2f, -1.2f); _gy(0) = fy(-1.2f, -1.2f)
    _gx(1) = fx(1.2f, -1.2f); _gy(1) = fy(1.2f, -1.2f)
    _gx(2) = fx(0f, -2.8f); _gy(2) = fy(0f, -2.8f)
    sb.fillPolygon(_gx, _gy, 3, 0.94f, 0.16f, 0.2f, a)
    n = ovalPts(0f, 2.5f, 3.3f, 2.7f, 0f, 10)
    val hx = fx(0f, 2.5f); val hy = fy(0f, 2.5f)
    inkFan(sb, hx, hy, n, 2.2f, SP_IR, SP_IG, SP_IB, 0.95f * a)
    gloss(sb, hx, hy, n, 3.3f * k, 2.7f * k, 0.55f, 0.56f, 0.38f, 0.66f, 0.3f, 0.16f, 0.38f, 0.14f, 0.06f, 0.2f, a)
    // Its eyes: two big, two small, red and shining
    var e = -1f
    while (e <= 1f) {
      gDot(sb, e * 1.15f, 2.1f, 0.95f, 1.05f, 0.98f, 0.2f, 0.26f, a, 8)
      gDot(sb, e * 2.35f, 1.4f, 0.55f, 0.6f, 0.98f, 0.2f, 0.26f, a, 6)
      gDot(sb, e * 1.15f - 0.3f, 1.75f, 0.36f, 0.36f, 1f, 1f, 1f, a, 5)
      // its fangs
      _gx(0) = fx(e * 0.4f, 4.4f); _gy(0) = fy(e * 0.4f, 4.4f)
      _gx(1) = fx(e * 1.3f, 4.4f); _gy(1) = fy(e * 1.3f, 4.4f)
      _gx(2) = fx(e * 0.75f, 5.9f); _gy(2) = fy(e * 0.75f, 5.9f)
      sb.fillPolygon(_gx, _gy, 3, 0.95f, 0.92f, 0.86f, a)
      e += 2f
    }
  }

  // ── The Mantis ──
  // Its head side on (convex), its big eye at its top
  private val MANTIS_HEAD = Array(-2.8f, -14.2f, 2.2f, -15.6f, 4.8f, -12.6f, 2.8f, -8.8f, -1.6f, -10.4f)
  private val _leaf = new Array[Float](8)
  // Its greens (its sprite's): ink, deep, body, lit; its eye's red
  private final val MT_IR = 0.05f; private final val MT_IG = 0.16f; private final val MT_IB = 0.04f
  private final val MT_DR = 0.26f; private final val MT_DG = 0.52f; private final val MT_DB = 0.14f
  private final val MT_R = 0.5f; private final val MT_G = 0.82f; private final val MT_B = 0.28f
  private final val MT_LR = 0.76f; private final val MT_LG = 0.95f; private final val MT_LB = 0.44f

  /** Where the Mantis's raptorial arm is, struck out by `s` (0 folded, 1 struck), `side` ±1 (the near one 1):
    * shoulder, knee and claw tip into _pvX/_pvY(0..2). */
  private def mantisArmPts(s: Float, side: Float): Unit = {
    val ox = side * 0.6f; val oy = side * 0.8f
    val kx = mix(2.4f, 6.8f, s) + ox; val ky = mix(-2.4f, -11.6f, s) + oy
    val tx = mix(0.8f, 12f, s) + ox * 0.5f; val ty = mix(-8.6f, -1f, s) + oy * 0.5f
    _pvX(0) = fx(-2.2f + ox, -8f + oy); _pvY(0) = fy(-2.2f + ox, -8f + oy)
    _pvX(1) = fx(kx, ky); _pvY(1) = fy(kx, ky)
    _pvX(2) = fx(tx, ty); _pvY(2) = fy(tx, ty)
  }

  /** The Mantis's raptorial arm: the spined femur and the tibia with its hooked claw, each a tapered stroke
    * (one stroke round the knee folds as the arm folds), inked; `near` lit. */
  private def mantisArm(sb: ShapeBatch, s: Float, side: Float, near: Boolean, a: Float): Unit = {
    mantisArmPts(s, side)
    val k = _fk
    sb.strokePolylineTapered(_pvX, _pvY, 2, 3.8f * k + 2.4f, 3f * k + 2.4f, MT_IR, MT_IG, MT_IB, a, a)
    sb.strokePolylineTapered(_pvX, _pvY, 2, 3.8f * k, 3f * k, if (near) MT_R else MT_DR, if (near) MT_G else MT_DG,
      if (near) MT_B else MT_DB, a, a)
    // Spines down the femur's inside (the side the tibia folds toward)
    val ex = _pvX(1) - _pvX(0); val ey = _pvY(1) - _pvY(0)
    val el = Math.max(1e-3f, Math.sqrt(ex * ex + ey * ey).toFloat)
    val tx = _pvX(2) - _pvX(0); val ty = _pvY(2) - _pvY(0)
    var nx = -ey / el; var ny = ex / el
    if (nx * tx + ny * ty < 0f) { nx = -nx; ny = -ny }
    var sp = 0
    while (sp < 3) {
      val u = 0.32f + sp * 0.22f
      val bx = _pvX(0) + ex * u + nx * 1.5f * k; val by = _pvY(0) + ey * u + ny * 1.5f * k
      _polyXs3(0) = bx - ex / el * 0.9f * k; _polyYs3(0) = by - ey / el * 0.9f * k
      _polyXs3(1) = bx + ex / el * 0.9f * k; _polyYs3(1) = by + ey / el * 0.9f * k
      _polyXs3(2) = bx + nx * 2.2f * k - ex / el * 0.6f * k; _polyYs3(2) = by + ny * 2.2f * k - ey / el * 0.6f * k
      sb.fillPolygon(_polyXs3, _polyYs3, 3, MT_IR, MT_IG, MT_IB, a)
      sp += 1
    }
    // The tibia, and its claw hooked back off its tip
    val kx = _pvX(1); val ky = _pvY(1)
    _pvX(0) = kx; _pvY(0) = ky; _pvX(1) = _pvX(2); _pvY(1) = _pvY(2)
    sb.strokePolylineTapered(_pvX, _pvY, 2, 2.6f * k + 2.4f, 1.3f * k + 2.4f, MT_IR, MT_IG, MT_IB, a, a)
    sb.strokePolylineTapered(_pvX, _pvY, 2, 2.6f * k, 1.3f * k, if (near) MT_LR else MT_R, if (near) MT_LG else MT_G,
      if (near) MT_LB else MT_B, a, a)
    val cx = _pvX(1) - kx; val cy = _pvY(1) - ky
    val cl = Math.max(1e-3f, Math.sqrt(cx * cx + cy * cy).toFloat)
    _polyXs3(0) = _pvX(1) + cx / cl * 0.6f * k; _polyYs3(0) = _pvY(1) + cy / cl * 0.6f * k
    _polyXs3(1) = _pvX(1) - cx / cl * 3f * k + nx * 2f * k; _polyYs3(1) = _pvY(1) - cy / cl * 3f * k + ny * 2f * k
    _polyXs3(2) = _pvX(1) - cx / cl * 2f * k; _polyYs3(2) = _pvY(1) - cy / cl * 2f * k
    sb.fillPolygon(_polyXs3, _polyYs3, 3, MT_IR, MT_IG, MT_IB, a)
  }

  /** One of the Mantis's wings, raised `up` radians off its back from its root: into _gx/_gy, 10 points. */
  private def mantisWing(up: Float, len: Float): Int = {
    val c = Math.cos(up).toFloat; val s = Math.sin(up).toFloat
    ovalPts(-6.6f - c * len, -3.4f - s * len, len, 2.4f, up, 10)
  }

  /**
   * The Mantis's strike: the mantis itself, side on and the right way up whichever way it lunges, mirrored
   * flying left — its long abdomen and its wings buzzing up off it, its thorax reared, its triangle of a
   * head with a big red eye glaring under its brow and its feelers swept back, its spined raptorial arms
   * snapping out to the hitbox and folding back; streaks behind it where it lunged from, and leaves
   * fluttering in its wake.
   */
  private[projectiles] def drawMantisStrike(proj: Projectile, sx: Float, sy: Float, sb: ShapeBatch, tick: Int): Unit = {
    val phase = (tick + proj.id * 41) * 0.35
    computeAllDynamics(proj, 0.45f, 0.82f, 0.3f, phase)
    val a = dynAlpha
    val ds = Math.min(dynScale, 1.3f)
    screenDir(proj)
    val ndx = _sdx; val ndy = _sdy
    val px = -ndy; val py = ndx
    val k = 1.25f * ds
    val bob = Math.sin(phase * 0.6).toFloat * 1.2f * ds

    // Leaves fluttering in its wake
    var l = 0
    while (l < 3) {
      val t = loop(tick, 0.035, l / 3.0 + proj.id * 0.17)
      val lat = hash2(proj.id + 5, l) * (6f + 8f * t) * ds
      val lx = sx - ndx * (22f + t * 32f) * ds + px * lat; val ly = sy - ndy * (22f + t * 32f) * ds + py * lat + t * 8f * ds
      val rot = phase * 0.8 + l * 1.7
      val c = Math.cos(rot).toFloat * 4.2f * ds; val s = Math.sin(rot).toFloat * 4.2f * ds
      _leaf(0) = lx + c; _leaf(1) = ly + s
      _leaf(2) = lx - s * 0.42f; _leaf(3) = ly + c * 0.42f
      _leaf(4) = lx - c; _leaf(5) = ly - s
      _leaf(6) = lx + s * 0.42f; _leaf(7) = ly - c * 0.42f
      var q = 0
      while (q < 4) { _polyXs4(q) = _leaf(q * 2); _polyYs4(q) = _leaf(q * 2 + 1); q += 1 }
      Shafts.fillFat(sb, _polyXs4, _polyYs4, 4, 0.9f, MT_IR, MT_IG, MT_IB, 0.85f * (1f - t) * a)
      sb.fillPolygon(_polyXs4, _polyYs4, 4, MT_LR, MT_LG, MT_LB, (1f - t) * a)
      sb.strokeLine(lx - c * 0.8f, ly - s * 0.8f, lx + c * 0.8f, ly + s * 0.8f, 0.8f, MT_DR, MT_DG, MT_DB, (1f - t) * a)
      l += 1
    }
    // The frame: side on, its claw's reach (12, -1) on the hitbox
    faceFrame(sx, sy, ndx, ndy, k, 0.4f)
    val ox = fx(12f, -1f) - sx; val oy = fy(12f, -1f) - sy
    faceFrame(sx - ox, sy - oy + bob, ndx, ndy, k, 0.4f)
    // Streaks where it lunged from, off its back
    var st = 0
    while (st < 3) {
      val ly = -6f + st * 5f
      _pvX(0) = fx(-14f - st * 2f, ly); _pvY(0) = fy(-14f - st * 2f, ly)
      _pvX(1) = fx(-36f - st * 4f, ly + 1f); _pvY(1) = fy(-36f - st * 4f, ly + 1f)
      sb.strokePolylineTapered(_pvX, _pvY, 2, 2.6f * ds, 0.4f, MT_LR, MT_LG, MT_LB, 0.55f * a, 0f)
      st += 1
    }
    val strike0 = 0.5f + 0.5f * Math.sin(phase * 1.5).toFloat
    val strike = strike0 * strike0 * (3f - 2f * strike0)
    val buzz = 0.32f + 0.3f * Math.abs(Math.sin(phase * 2.3).toFloat)
    // Behind: the far wing, the far arm, its mid and hind legs trailing as it leaps
    var n = mantisWing(buzz + 0.22f, 9.4f)
    sb.fillPolygon(_gx, _gy, n, MT_DR, MT_DG, MT_DB, 0.85f * a)
    mantisArm(sb, Math.max(0f, strike - 0.15f), -1f, near = false, a)
    var leg = 0
    while (leg < 2) {
      val kick = Math.sin(phase * 1.2 + leg).toFloat * 0.8f
      if (leg == 0) {
        _pvX(0) = fx(-6.6f, 0.2f); _pvY(0) = fy(-6.6f, 0.2f)
        _pvX(1) = fx(-3.4f, 4f + kick); _pvY(1) = fy(-3.4f, 4f + kick)
        _pvX(2) = fx(-8.6f, 7.4f); _pvY(2) = fy(-8.6f, 7.4f)
      } else {
        _pvX(0) = fx(-9.6f, 0.8f); _pvY(0) = fy(-9.6f, 0.8f)
        _pvX(1) = fx(-14.6f, 4.6f + kick); _pvY(1) = fy(-14.6f, 4.6f + kick)
        _pvX(2) = fx(-19.6f, 8.2f); _pvY(2) = fy(-19.6f, 8.2f)
      }
      sb.strokePolyline(_pvX, _pvY, 3, 1.3f * k, MT_IR, MT_IG, MT_IB, a)
      leg += 1
    }
    // Its body inked as one: abdomen, thorax, head
    val adx = fx(-1f, 0.14f) - fx(0f, 0f); val ady = fy(-1f, 0.14f) - fy(0f, 0f)
    val adl = Math.max(1e-3f, Math.sqrt(adx * adx + ady * ady).toFloat)
    val abx = fx(-8.6f, 0.4f); val aby = fy(-8.6f, 0.4f)
    val abR = 4.4f * k; val abL = 20f * k
    n = teardropPts(abx, aby, abR + 1.3f, adx / adl, ady / adl, abL + 1.6f, abL, 0f, 0f, 0.0, true)
    sb.fillRibbon(_gx, _gy, n, MT_IR, MT_IG, MT_IB, 0.95f * a)
    _pvX(0) = fx(-8f, 0f); _pvY(0) = fy(-8f, 0f)
    _pvX(1) = fx(-4.4f, -5.6f); _pvY(1) = fy(-4.4f, -5.6f)
    _pvX(2) = fx(-1.2f, -10.4f); _pvY(2) = fy(-1.2f, -10.4f)
    _pvW(0) = 4.6f * k + 2.6f; _pvW(1) = 3.2f * k + 2.6f; _pvW(2) = 2.8f * k + 2.6f
    _pvA(0) = 0.95f * a; _pvA(1) = 0.95f * a; _pvA(2) = 0.95f * a
    sb.strokePolylineVar(_pvX, _pvY, _pvW, _pvA, 3, MT_IR, MT_IG, MT_IB)
    n = pts(MANTIS_HEAD)
    Shafts.fillFat(sb, _gx, _gy, n, 1.3f, MT_IR, MT_IG, MT_IB, 0.95f * a)
    // Then filled: the abdomen lit along its back, the thorax, the head
    n = teardropPts(abx, aby, abR, adx / adl, ady / adl, abL, abL, 0f, 0f, 0.0, true)
    sb.fillRibbonGradient(_gx, _gy, n, MT_DR, MT_DG, MT_DB, a, MT_LR, MT_LG, MT_LB, a)
    var sg = 0
    while (sg < 3) {
      val u = 0.25f + sg * 0.2f
      val cx0 = abx + adx / adl * abL * u; val cy0 = aby + ady / adl * abL * u
      val w = abR * (1f - u * 0.9f)
      sb.strokeLine(cx0 - ady / adl * w, cy0 + adx / adl * w, cx0 + ady / adl * w * 0.4f, cy0 - adx / adl * w * 0.4f,
        0.9f * ds, MT_DR, MT_DG, MT_DB, 0.9f * a)
      sg += 1
    }
    _pvW(0) = 4.6f * k; _pvW(1) = 3.2f * k; _pvW(2) = 2.8f * k
    _pvA(0) = a; _pvA(1) = a; _pvA(2) = a
    sb.strokePolylineVar(_pvX, _pvY, _pvW, _pvA, 3, MT_R, MT_G, MT_B)
    n = pts(MANTIS_HEAD)
    gloss(sb, fx(1.4f, -12.2f), fy(1.4f, -12.2f), n, 4f * k, 4f * k, 0.5f, MT_LR, MT_LG, MT_LB, MT_R, MT_G, MT_B,
      MT_DR, MT_DG, MT_DB, a)
    // The near wing, buzzing up off its back over the abdomen
    n = mantisWing(buzz, 10.4f)
    val wcx = fx(-6.6f - Math.cos(buzz).toFloat * 10.4f, -3.4f - Math.sin(buzz).toFloat * 10.4f)
    val wcy = fy(-6.6f - Math.cos(buzz).toFloat * 10.4f, -3.4f - Math.sin(buzz).toFloat * 10.4f)
    inkFan(sb, wcx, wcy, n, 2f, MT_IR, MT_IG, MT_IB, 0.85f * a)
    sb.fillFan(wcx, wcy, _gx, _gy, n, 0.8f, 0.94f, 0.58f, 0.82f * a)
    gLine(sb, -6.6f, -3.4f, -6.6f - Math.cos(buzz).toFloat * 17f, -3.4f - Math.sin(buzz).toFloat * 17f, 0.6f,
      MT_DR, MT_DG, MT_DB, 0.8f * a)
    // The near arm, struck out over the body
    mantisArm(sb, strike, 1f, near = true, a)
    // Its feelers, swept back
    var side = -1f
    while (side <= 1f) {
      val sw = Math.sin(phase * 1.1 + side).toFloat * 1.2f
      _pvX(0) = fx(1.6f, -15.2f); _pvY(0) = fy(1.6f, -15.2f)
      _pvX(1) = fx(-2.4f + side * 1.2f, -20.4f + sw); _pvY(1) = fy(-2.4f + side * 1.2f, -20.4f + sw)
      _pvX(2) = fx(-8.4f + side * 1.6f, -22.6f + sw * 1.5f); _pvY(2) = fy(-8.4f + side * 1.6f, -22.6f + sw * 1.5f)
      sb.strokePolyline(_pvX, _pvY, 3, 0.75f * k, MT_IR, MT_IG, MT_IB, a)
      side += 2f
    }
    // Its eye, big and red, glaring under a brow cut low at its front
    n = ovalPts(1.4f, -13.3f, 2.6f, 2.4f, 0f, 10)
    sb.fillPolygon(_gx, _gy, n, 0.96f, 0.36f, 0.18f, a)
    gDot(sb, 2f, -13f, 0.95f, 1.05f, 0.12f, 0.02f, 0.02f, a, 6)
    gDot(sb, 0.9f, -14f, 0.6f, 0.5f, 1f, 1f, 0.9f, a, 5)
    _gx(0) = fx(-0.8f, -15.7f); _gy(0) = fy(-0.8f, -15.7f)
    _gx(1) = fx(3.6f, -14.3f); _gy(1) = fy(3.6f, -14.3f)
    _gx(2) = fx(4.3f, -12.6f); _gy(2) = fy(4.3f, -12.6f)
    _gx(3) = fx(-0.4f, -14.5f); _gy(3) = fy(-0.4f, -14.5f)
    sb.fillPolygon(_gx, _gy, 4, MT_IR, MT_IG, MT_IB, a)
  }

  // ── The Gorilla ──
  private final val TURF_N = 7
  private val _turfX = new Array[Float](TURF_N)
  private val _turfY = new Array[Float](TURF_N)
  private val _turfH = new Array[Float](TURF_N)
  private val _order = new Array[Int](TURF_N)
  private val _bowX = new Array[Float](TURF_N * 2)
  private val _bowY = new Array[Float](TURF_N * 2)
  // Earth: ink, its lit face, its shaded face, the turf on its top
  private final val GP_IR = 0.15f; private final val GP_IG = 0.08f; private final val GP_IB = 0.04f

  /**
   * The Gorilla's ground pound: the shock of it running through the ground — a bow of turf slabs heaved up
   * across its path, chunky and inked, lit on the face toward the light, their grass on their tops, a wave of
   * dust thrown up along their foot, clods flying off them and puffs of dust behind, a crack along its front —
   * and the Gorilla's fists printed in the ground behind it, four knuckles each, left, right, where the shock
   * went.
   */
  private[projectiles] def drawGroundPound(proj: Projectile, sx: Float, sy: Float, sb: ShapeBatch, tick: Int): Unit = {
    val phase = (tick + proj.id * 31) * 0.35
    computeAllDynamics(proj, 0.55f, 0.42f, 0.25f, phase)
    val a = dynAlpha
    val ds = Math.min(dynScale, 1.3f)
    val wl = Math.sqrt(proj.dx * proj.dx + proj.dy * proj.dy).toFloat
    val ux = if (wl > 1e-4f) proj.dx / wl else 1f
    val uy = if (wl > 1e-4f) proj.dy / wl else 0f
    // One world unit along the path and across it, on screen
    val ex = (ux - uy) * 20f; val ey = (ux + uy) * 10f
    val qx = (-uy - ux) * 20f; val qy = (-uy + ux) * 10f
    val rise = Math.min(1f, 0.35f + _lifePct * 6f)

    // The fists printed behind it, keyed to the ground so they stay where they were struck
    val along = proj.getX * ux + proj.getY * uy
    val gap = 1.5f
    val k0 = Math.floor(along / gap).toInt
    var j = 0
    while (j < 4) {
      val kk = k0 - j
      val d = along - kk * gap
      if (d > 0.7f && d < 5.5f && d <= proj.getDistanceTraveled) {
        val fade = 1f - d / 5.5f
        val side = if ((kk & 1) == 0) 1f else -1f
        val px0 = sx - ex * d + qx * side * 0.42f; val py0 = sy - ey * d + qy * side * 0.42f
        var m = 0
        while (m < 4) {
          val o = (m - 1.5f) * 0.29f
          val back = if (m == 0 || m == 3) -0.08f else 0f
          val kx = px0 + qx * o + ex * back; val ky = py0 + qy * o + ey * back
          sb.fillOval(kx, ky + 0.9f * ds, 3.6f * ds, 2.3f * ds, 0.82f, 0.72f, 0.52f, 0.7f * fade * a, 7)
          sb.fillOval(kx, ky, 3.3f * ds, 2.05f * ds, 0.16f, 0.1f, 0.05f, 0.94f * fade * a, 7)
          m += 1
        }
        // a crack run out from the print
        sb.strokeLine(px0 + qx * side * 0.3f, py0 + qy * side * 0.3f, px0 + qx * side * 0.62f - ex * 0.25f,
          py0 + qy * side * 0.62f - ey * 0.25f, 1.6f * ds, GP_IR, GP_IG, GP_IB, 0.85f * fade * a)
      }
      j += 1
    }
    // Where each slab stands and how high it is thrown: a bow across the path
    var i = 0
    while (i < TURF_N) {
      val u = -1f + 2f * i / (TURF_N - 1)
      _turfX(i) = sx + qx * u * 1.25f - ex * u * u * 0.45f
      _turfY(i) = sy + qy * u * 1.25f - ey * u * u * 0.45f
      _turfH(i) = (11f + 8f * hash01(proj.id + 1, i)) * ds * rise * (1f - 0.4f * u * u) *
        (0.82f + 0.18f * Math.sin(phase * 1.5 + i).toFloat)
      _order(i) = i
      i += 1
    }
    // A wave of dust thrown up along their foot, ahead of them and fading back
    i = 0
    while (i < TURF_N) {
      _bowX(i) = _turfX(i) + ex * 0.32f; _bowY(i) = _turfY(i) + ey * 0.32f + 1.5f * ds
      _bowX(TURF_N * 2 - 1 - i) = _turfX(i) - ex * 0.12f; _bowY(TURF_N * 2 - 1 - i) = _turfY(i) - ey * 0.12f - 5f * ds * rise
      i += 1
    }
    sb.fillRibbonGradient(_bowX, _bowY, TURF_N * 2, 0.92f, 0.84f, 0.64f, 0.85f * a * rise, 0.86f, 0.76f, 0.56f, 0f)
    // The crack along its front
    i = 0
    while (i < TURF_N) {
      val u = -1f + 2f * i / (TURF_N - 1)
      _pvX(i) = sx + qx * u * 1.3f - ex * (u * u * 0.5f - 0.15f) + hash2(proj.id, i) * 1.5f * ds
      _pvY(i) = sy + qy * u * 1.3f - ey * (u * u * 0.5f - 0.15f)
      _pvW(i) = 2.8f * ds * (1f - 0.5f * u * u); _pvA(i) = 0.92f * a * rise
      i += 1
    }
    sb.strokePolylineVar(_pvX, _pvY, _pvW, _pvA, TURF_N, GP_IR, GP_IG, GP_IB)
    // Dust puffing up behind the slabs, inked
    var p = 0
    while (p < 3) {
      val t = loop(tick, 0.04, p / 3.0 + proj.id * 0.19)
      val u = -0.6f + p * 0.6f
      val px0 = sx + qx * u * 1.05f - ex * (0.45f + t * 0.8f); val py0 = sy + qy * u * 1.05f - ey * (0.45f + t * 0.8f) - (6f + t * 10f) * ds
      val pr = (6f + 5f * t) * ds
      val n = lumpPts(px0, py0, pr, pr * 0.78f, 9, (t * 2f + p).toFloat, proj.id + p, 0.14f)
      val pa = (1f - t) * a
      inkFan(sb, px0, py0, n, 2f, 0.32f, 0.22f, 0.12f, 0.8f * pa)
      gloss(sb, px0, py0, n, pr, pr * 0.78f, 0.5f, 0.96f, 0.9f, 0.74f, 0.82f, 0.7f, 0.52f, 0.6f, 0.47f, 0.32f, pa)
      p += 1
    }
    // The slabs, the far ones first: each a chunk of earth, inked, its face toward the light lit, turf on top
    i = 1
    while (i < TURF_N) {
      val v = _order(i); var m = i - 1
      while (m >= 0 && _turfY(_order(m)) > _turfY(v)) { _order(m + 1) = _order(m); m -= 1 }
      _order(m + 1) = v
      i += 1
    }
    i = 0
    while (i < TURF_N) {
      val o = _order(i)
      val gx = _turfX(o); val gy = _turfY(o); val h = _turfH(o)
      val s = (6.2f + 2.8f * hash01(proj.id + 2, o)) * ds
      val pk = hash2(proj.id + 3, o) * 0.45f
      // leaning forward, the way the shock runs
      val lx = ex * 0.3f * h / 22f; val ly = ey * 0.3f * h / 22f
      val apX = gx + pk * s + lx * 1.1f; val apY = gy - h + ly * 1.1f
      val tlX = gx - s * 0.74f + lx; val tlY = gy - h * (0.84f - 0.12f * pk) + ly
      val trX = gx + s * 0.8f + lx; val trY = gy - h * (0.7f + 0.12f * pk) + ly
      val bmX = gx + pk * s * 0.5f
      _gx(0) = gx - s; _gy(0) = gy + 1f * ds
      _gx(1) = gx + s * 0.95f; _gy(1) = gy + 1f * ds
      _gx(2) = trX; _gy(2) = trY
      _gx(3) = apX; _gy(3) = apY
      _gx(4) = tlX; _gy(4) = tlY
      Shafts.fillFat(sb, _gx, _gy, 5, 1.3f, GP_IR, GP_IG, GP_IB, 0.95f * a)
      // the face toward the light, and the one away from it, side by side
      _polyXs4(0) = gx - s; _polyYs4(0) = gy + 1f * ds
      _polyXs4(1) = bmX; _polyYs4(1) = gy + 1f * ds
      _polyXs4(2) = apX; _polyYs4(2) = apY
      _polyXs4(3) = tlX; _polyYs4(3) = tlY
      sb.fillPolygon(_polyXs4, _polyYs4, 4, 0.66f, 0.5f, 0.32f, a)
      _polyXs4(0) = bmX; _polyYs4(0) = gy + 1f * ds
      _polyXs4(1) = gx + s * 0.95f; _polyYs4(1) = gy + 1f * ds
      _polyXs4(2) = trX; _polyYs4(2) = trY
      _polyXs4(3) = apX; _polyYs4(3) = apY
      sb.fillPolygon(_polyXs4, _polyYs4, 4, 0.42f, 0.29f, 0.17f, a)
      // a crack down its lit face; turf on every other one's top
      sb.strokeLine((tlX + apX) * 0.5f, (tlY + apY) * 0.5f + 1f * ds, gx - s * 0.35f, gy - h * 0.25f, 1f * ds, GP_IR, GP_IG, GP_IB, 0.8f * a)
      if ((o & 1) == 0) {
        _pvX(0) = tlX; _pvY(0) = tlY + 0.9f * ds; _pvX(1) = apX; _pvY(1) = apY + 1f * ds
        sb.strokePolyline(_pvX, _pvY, 2, 3f * ds, 0.38f, 0.66f, 0.22f, a)
        _pvY(0) -= 0.7f * ds; _pvY(1) -= 0.7f * ds
        sb.strokePolyline(_pvX, _pvY, 2, 1.1f * ds, 0.7f, 0.9f, 0.42f, a)
      }
      i += 1
    }
    // Clods and stones flying up off them
    var c = 0
    while (c < 5) {
      val t = loop(tick, 0.055, c / 5.0 + proj.id * 0.41)
      val u = hash2(proj.id + 8, c)
      val bx = sx + qx * u * 1.1f - ex * t * 0.9f; val by = sy + qy * u * 1.1f - ey * t * 0.9f - Math.sin(t * Math.PI).toFloat * 26f * ds * rise
      val cs = (2.6f - t) * ds + 0.6f
      val ca = (1f - t * 0.5f) * a
      sb.fillOval(bx, by, cs + 1f, cs * 0.85f + 1f, GP_IR, GP_IG, GP_IB, 0.9f * ca, 6)
      if ((c & 1) == 0) sb.fillOval(bx, by, cs, cs * 0.85f, 0.6f, 0.45f, 0.28f, ca, 6)
      else sb.fillOval(bx, by, cs, cs * 0.85f, 0.42f, 0.66f, 0.24f, ca, 6)
      c += 1
    }
  }
}
