package com.gridgame.client.render.projectiles

import com.gridgame.common.model.Projectile
import com.gridgame.client.gl.ShapeBatch
import ProjectileKit._
import Glyphs._

/**
 * Ghosts, drawn as whoever sent them: the Wraith's soul as a little wraith — a pointed hood with nothing
 * in it but two eyes, its cloak streaming back to a hem torn into tatters; the Phantom's ghost-blade burning
 * with ghost-fire, the afterimages of its blink behind it, and her half-mask gliding ahead of the shadow she
 * steps out of, her white plume over it; the Poltergeist itself, a little sheet ghost with its tongue out,
 * flinging its crockery; the Banshee's tear, ringing with the echoes it carries; the Shade's grin on a shadow
 * of itself, and its binding bolt dragging a chain of shadow. Since the sprite quality pass (2026-12-09) each
 * is inked round its whole silhouette by a fattened copy filled behind it, in flat tones lit from the upper
 * left, with nothing soft under it.
 *
 * It also holds what the undead's looks (`Undead`, `Necromancy`) draw their ghosts and fire with: [[tailDir]],
 * [[inkTear]], [[ghost]], [[soul]], [[soundArc]] and [[fire]].
 */
private[render] object Spirits {

  // ═══════════════════════════════════════════════════════════════
  //  Shared with Undead and Necromancy
  // ═══════════════════════════════════════════════════════════════

  private[projectiles] var _tdx = -1f; private[projectiles] var _tdy = 0f

  /** Which way a tail streams: behind the heading, lifted `lift` up the screen, normalised, so it has
    * somewhere to go at every heading (a tail that only rises collapses flying down). Into _tdx/_tdy. */
  private[projectiles] def tailDir(ndx: Float, ndy: Float, lift: Float): Unit = {
    val x = -ndx; val y = -ndy - lift
    val l = Math.max(1e-3f, Math.sqrt(x * x + y * y).toFloat)
    _tdx = x / l; _tdy = y / l
  }

  private[projectiles] var _ux = 1f; private[projectiles] var _uy = 0f

  /** The local direction (lx, ly) of the frame on screen, normalised, into _ux/_uy. */
  private[projectiles] def frameDir(lx: Float, ly: Float): Unit = {
    val x = fx(lx, ly) - _fx; val y = fy(lx, ly) - _fy
    val l = Math.max(1e-3f, Math.sqrt(x * x + y * y).toFloat)
    _ux = x / l; _uy = y / l
  }

  /** The frame for a thing pointing along (ndx, ndy), its local +x the heading and its local -y the side
    * toward the light, mirrored across the heading as it must be (`Shafts.flipOf`). */
  private[projectiles] def litHeadingFrame(cx: Float, cy: Float, ndx: Float, ndy: Float, k: Float): Unit = {
    if (Shafts.flipOf(ndx, ndy) > 0f) headingFrame(cx, cy, ndx, ndy, k)
    else { _fx = cx; _fy = cy; _fc = -ndx; _fs = -ndy; _fk = k; _fm = -1f; _fq = 1f }
  }

  /** The ink of a teardrop (as [[Glyphs.teardropPts]] takes it): a copy fattened by half the ink's width all
    * round, filled behind it. A stroke round its outline is twice the vertices for the same line. */
  private[projectiles] def inkTear(sb: ShapeBatch, x: Float, y: Float, r: Float, dx: Float, dy: Float, len: Float,
                                   spine: Float, curl: Float, wave: Float, phase: Double, fine: Boolean, w: Float,
                                   ir: Float, ig: Float, ib: Float, a: Float): Unit = {
    val n = teardropPts(x, y, r + w * 0.5f, dx, dy, len + w * 0.6f, spine, curl, wave, phase, fine)
    sb.fillRibbon(_gx, _gy, n, ir, ig, ib, a)
  }

  /**
   * A ghost's body: one teardrop, its round head `r` across on (x, y), its tail `len` along (dx, dy) wavering
   * `wave`, inked (`w`), filled in its shade, and its light laid over it a little toward the key light and
   * shorter, so it is lit on its upper left and shaded down its far side. `fine` for a body, coarse for a wisp.
   */
  private[projectiles] def ghost(sb: ShapeBatch, x: Float, y: Float, r: Float, dx: Float, dy: Float, len: Float,
                                 curl: Float, wave: Float, phase: Double, fine: Boolean, w: Float,
                                 ir: Float, ig: Float, ib: Float, sr: Float, sg: Float, sbl: Float,
                                 lr: Float, lg: Float, lb: Float, a: Float): Unit = {
    inkTear(sb, x, y, r, dx, dy, len, len, curl, wave, phase, fine, w, ir, ig, ib, 0.95f * a)
    var n = teardropPts(x, y, r, dx, dy, len, len, curl, wave, phase, fine)
    sb.fillRibbon(_gx, _gy, n, sr, sg, sbl, a)
    n = teardropPts(x + KEY_LIGHT_X * r * 0.18f, y + KEY_LIGHT_Y * r * 0.18f, r * 0.76f, dx, dy, len * 0.68f, len,
      curl, wave, phase, fine = false)
    sb.fillRibbon(_gx, _gy, n, lr, lg, lb, a)
  }

  /**
   * A soul being drunk: a little ghost of it, `r` across, its tail along (dx, dy), inked, pale, two dark eyes
   * looking the way it goes. For what drains souls and life (the Lich's phylactery, the Necromancer's dead).
   */
  private[projectiles] def soul(sb: ShapeBatch, x: Float, y: Float, r: Float, dx: Float, dy: Float, a: Float,
                                ir: Float, ig: Float, ib: Float, br: Float, bg: Float, bb: Float): Unit = {
    if (a <= 0.02f) return
    inkTear(sb, x, y, r, dx, dy, r * 2.4f, r * 2.4f, 0f, 0f, 0.0, false, 1.6f, ir, ig, ib, 0.95f * a)
    val n = teardropPts(x, y, r, dx, dy, r * 2.4f, r * 2.4f, 0f, 0f, 0.0, fine = false)
    sb.fillRibbon(_gx, _gy, n, br, bg, bb, a)
    val ex = -dy * r * 0.38f; val ey = dx * r * 0.38f
    val lx = -dx * r * 0.18f; val ly = -dy * r * 0.18f - r * 0.12f
    sb.fillOval(x + lx + ex, y + ly + ey, r * 0.2f + 0.3f, r * 0.28f + 0.3f, ir, ig, ib, a, 6)
    sb.fillOval(x + lx - ex, y + ly - ey, r * 0.2f + 0.3f, r * 0.28f + 0.3f, ir, ig, ib, a, 6)
  }

  /**
   * An arc of sound `)` across the way it goes: its middle on (cx, cy), bowed toward (ux, uy), `rad` the
   * radius of its bend and `half` radians either side, thickest in its middle and drawn to a point at each
   * end, inked (`w` its width; ink `iw` wider). Two tapered strokes, ten vertices each.
   */
  private[projectiles] def soundArc(sb: ShapeBatch, cx: Float, cy: Float, ux: Float, uy: Float, rad: Float,
                                    half: Float, w: Float, iw: Float, ir: Float, ig: Float, ib: Float,
                                    r: Float, g: Float, b: Float, a: Float): Unit = {
    if (a <= 0.02f) return
    val ox = cx - ux * rad; val oy = cy - uy * rad
    val qx = -uy; val qy = ux
    var i = 0
    while (i < 5) {
      val th = (i - 2) * 0.5f * half
      val c = Math.cos(th).toFloat; val s = Math.sin(th).toFloat
      _pvX(i) = ox + ux * rad * c + qx * rad * s; _pvY(i) = oy + uy * rad * c + qy * rad * s
      i += 1
    }
    i = 0
    while (i < 5) { _pvW(i) = (if (i == 2) 1f else if (i == 0 || i == 4) 0.25f else 0.75f) * w + iw; _pvA(i) = 0.92f * a; i += 1 }
    sb.strokePolylineVar(_pvX, _pvY, _pvW, _pvA, 5, ir, ig, ib)
    i = 0
    while (i < 5) { _pvW(i) = (if (i == 2) 1f else if (i == 0 || i == 4) 0.25f else 0.75f) * w; _pvA(i) = a; i += 1 }
    sb.strokePolylineVar(_pvX, _pvY, _pvW, _pvA, 5, r, g, b)
  }

  /**
   * A tongue of fire as one inked shape, the house fire's way (`Orbs`' fireball) in any colour: a teardrop
   * with its round head `r` across on (x, y) and its tail `len` along (dx, dy), wavering, inked, filled in its
   * deep tone, its middle and its light each inside the last on the one spine. `fine` for a body of fire,
   * coarse for a lick (three ribbons then, not four).
   */
  private[projectiles] def fire(sb: ShapeBatch, x: Float, y: Float, r: Float, dx: Float, dy: Float, len: Float,
                                curl: Float, wave: Float, phase: Double, fine: Boolean, w: Float,
                                ir: Float, ig: Float, ib: Float, dr: Float, dg: Float, db: Float,
                                mr: Float, mg: Float, mb: Float, lr: Float, lg: Float, lb: Float, a: Float): Unit = {
    inkTear(sb, x, y, r, dx, dy, len, len, curl, wave, phase, fine, w, ir, ig, ib, 0.95f * a)
    var n = teardropPts(x, y, r, dx, dy, len, len, curl, wave, phase, fine)
    sb.fillRibbon(_gx, _gy, n, dr, dg, db, a)
    n = teardropPts(x, y, r * 0.72f, dx, dy, len * 0.66f, len, curl, wave, phase, fine)
    sb.fillRibbon(_gx, _gy, n, mr, mg, mb, a)
    if (fine) {
      n = teardropPts(x, y, r * 0.44f, dx, dy, len * 0.36f, len, curl, wave, phase, fine = false)
      sb.fillRibbon(_gx, _gy, n, lr, lg, lb, a)
    }
  }

  // ═══════════════════════════════════════════════════════════════
  //  The Wraith
  // ═══════════════════════════════════════════════════════════════
  // ink, deep, body, lit, its eyes' fire
  private final val WR_IR = 0.02f; private final val WR_IG = 0.1f; private final val WR_IB = 0.12f
  private final val WR_DR = 0.1f; private final val WR_DG = 0.34f; private final val WR_DB = 0.36f
  private final val WR_R = 0.16f; private final val WR_G = 0.5f; private final val WR_B = 0.5f
  private final val WR_LR = 0.34f; private final val WR_LG = 0.74f; private final val WR_LB = 0.7f

  /**
   * The Wraith's soul bolt: a little wraith of its own — a teal hood drawn up to a point that flops back,
   * nothing in it but the dark and two cold slits of eyes, its cloak streaming back from under it in one
   * inked shape to a hem torn into three tatters, the light of its teal fire along them — and a soul mote or
   * two falling away behind.
   */
  private[projectiles] def drawWraithHood(proj: Projectile, sx: Float, sy: Float, sb: ShapeBatch, tick: Int): Unit = {
    val phase = (tick + proj.id * 41) * 0.35
    computeAllDynamics(proj, 0.25f, 0.62f, 0.6f, phase)
    val a = dynAlpha
    val ds = Math.min(dynScale, 1.3f)
    screenDir(proj)
    val ndx = _sdx; val ndy = _sdy
    val cx = sx; val cy = sy + Math.sin(phase * 0.45).toFloat * 1.3f * ds
    tailDir(ndx, ndy, 0.3f)
    val tdx = _tdx; val tdy = _tdy
    val qx = -tdy; val qy = tdx
    val R = 12.5f * ds
    val L = 44f * ds
    val wave = R * 0.5f; val ph = phase * 1.3
    val hx = cx + tdx * R * 0.3f; val hy = cy + R * 0.3f

    // Two tatters of its hem curling off the cloak's sides (first, so the cloak covers their roots), its fire
    // lighting the side of each toward the light
    var t = 0
    while (t < 2) {
      val side = if (t == 0) 1f else -1f
      val bx = hx + tdx * L * 0.5f + qx * side * R * 0.3f
      val by = hy + tdy * L * 0.5f + qy * side * R * 0.3f
      var ddx = tdx + qx * side * 0.7f; var ddy = tdy + qy * side * 0.7f
      val dl = Math.sqrt(ddx * ddx + ddy * ddy).toFloat; ddx /= dl; ddy /= dl
      val len = R * 1.15f * (0.82f + 0.18f * Math.sin(phase * 1.9 + t * 2.1).toFloat)
      val curl = -side * R * 0.42f + Math.sin(phase * 1.4 + t).toFloat * R * 0.14f
      inkTear(sb, bx, by, R * 0.3f, ddx, ddy, len, len, curl, 0f, 0.0, false, 2.6f, WR_IR, WR_IG, WR_IB, 0.95f * a)
      val n = teardropPts(bx, by, R * 0.3f, ddx, ddy, len, len, curl, 0f, 0.0, fine = false)
      sb.fillRibbonGradient(_gx, _gy, n, 0.5f, 0.95f, 0.86f, a, WR_DR, WR_DG, WR_DB, a)
      t += 1
    }
    // The cloak, one shape streaming back from under the hood
    ghost(sb, hx, hy, R, tdx, tdy, L, 0f, wave, ph, fine = true, 2.8f, WR_IR, WR_IG, WR_IB,
      WR_DR, WR_DG, WR_DB, WR_R, WR_G, WR_B, a)

    // The hood: one shape, round over the face and drawn up behind it to a point that flops back, inked,
    // lit across its crown
    faceFrame(cx, cy, ndx, ndy, 1.15f * ds, 0.22f)
    val flop = Math.sin(phase * 0.9).toFloat * 0.22f
    frameDir(-0.62f - flop, -0.78f + flop * 0.6f)
    val hr = 10.8f * _fk; val hl = 21f * _fk
    val curl = (-3.4f + flop * 6f) * _fk * _fm
    ghost(sb, cx, cy, hr, _ux, _uy, hl, curl, 0f, 0.0, fine = true, 3f, WR_IR, WR_IG, WR_IB,
      WR_R, WR_G, WR_B, WR_LR, WR_LG, WR_LB, a)
    // The dark inside it
    var n = ovalPts(2.8f, 2.2f, 7.2f, 7.8f, 0f, 12)
    sb.fillPolygon(_gx, _gy, n, 0.01f, 0.03f, 0.05f, a)
    // Its eyes: two cold slits, slanted, white-hot in their fire
    var e = 0
    while (e < 2) {
      val elx = if (e == 0) 0.2f else 5.6f
      val ely = if (e == 0) 1.8f else 1.4f
      val tilt = if (e == 0) 0.38f else -0.38f
      n = ovalPts(elx, ely, if (e == 0) 2.8f else 2.4f, 1.25f, tilt, 8)
      sb.fillPolygon(_gx, _gy, n, 0.35f, 1f, 0.88f, a)
      gDot(sb, elx, ely, 1.1f, 0.5f, 0.92f, 1f, 1f, a, 6)
      e += 1
    }
    Orbs.shedMotes(sb, cx, cy + 3f * ds, ndx, ndy, 11f * ds, 2, 0.6f, 1f, 0.92f, a, tick, proj.id)
  }

  // ═══════════════════════════════════════════════════════════════
  //  The Phantom
  // ═══════════════════════════════════════════════════════════════
  // The dagger in its own frame, +x its point on the hitbox, -y the side toward the light: its blade's two
  // faces either side of its ridge, its guard, grip and pommel
  private val PH_BLADE = Array(-3f, -2.9f, 10f, -1.9f, 18f, 0f, 10f, 1.9f, -3f, 2.9f)  // its outline
  private val PH_FACE_LIT = Array(-3f, -2.9f, 10f, -1.9f, 18f, 0f, -3f, 0f)
  private val PH_FACE_DARK = Array(-3f, 0f, 18f, 0f, 10f, 1.9f, -3f, 2.9f)
  private val PH_GUARD = Array(-5.8f, -7f, -2.8f, -6f, -2.8f, 6f, -5.8f, 7f)
  private val PH_GRIP = Array(-12.6f, -1.7f, -5.8f, -2f, -5.8f, 2f, -12.6f, 1.7f)

  /**
   * The Phantom's ghost-blade: her dagger, point first, burning with pale blue ghost-fire that streams back
   * and up off it in two inked licks; inked as one, its blade in two faces either side of its ridge (the one
   * toward the light bright), a navy guard and grip, a pale gem for its pommel, a glint running down its edge.
   * The afterimages of its blink it trailed were pale blocks behind it at the size a player sees it.
   */
  private[projectiles] def drawPhantomBlade(proj: Projectile, sx: Float, sy: Float, sb: ShapeBatch, tick: Int): Unit = {
    val phase = (tick + proj.id * 29) * 0.35
    computeAllDynamics(proj, 0.62f, 0.75f, 1f, phase)
    val a = dynAlpha
    val ds = Math.min(dynScale, 1.3f)
    screenDir(proj)
    val ndx = _sdx; val ndy = _sdy
    val k = 1.85f * ds

    // Its point on the hitbox, the rest of it behind
    val bx = sx - ndx * 18f * k; val by = sy - ndy * 18f * k
    // The ghost-fire it burns in, one inked shape round its blade streaming back past its hilt
    tailDir(ndx, ndy, 0.18f)
    val fl = 34f * k * (0.88f + 0.12f * Math.sin(phase * 2.3).toFloat)
    fire(sb, bx + ndx * 7f * k, by + ndy * 7f * k, 5.6f * k, _tdx, _tdy, fl, 0f, 1.6f * k, phase * 2.4, true, 2.6f,
      0.06f, 0.1f, 0.32f, 0.3f, 0.46f, 0.92f, 0.56f, 0.76f, 1f, 0.88f, 0.96f, 1f, a)
    litHeadingFrame(bx, by, ndx, ndy, k)
    // The dagger, inked as one
    val iw = 2.2f
    var n = pts(PH_BLADE)
    Shafts.fillFat(sb, _gx, _gy, n, iw, 0.06f, 0.08f, 0.24f, 0.95f * a)
    n = pts(PH_GUARD)
    Shafts.fillFat(sb, _gx, _gy, n, iw, 0.06f, 0.08f, 0.24f, 0.95f * a)
    n = pts(PH_GRIP)
    Shafts.fillFat(sb, _gx, _gy, n, iw, 0.06f, 0.08f, 0.24f, 0.95f * a)
    sb.fillOval(fx(-13.8f, 0f), fy(-13.8f, 0f), 2.7f * k + iw, 2.7f * k + iw, 0.06f, 0.08f, 0.24f, 0.95f * a, 10)
    n = pts(PH_FACE_LIT)
    sb.fillPolygon(_gx, _gy, n, 0.95f, 0.98f, 1f, a)
    n = pts(PH_FACE_DARK)
    sb.fillPolygon(_gx, _gy, n, 0.56f, 0.66f, 0.94f, a)
    gLine(sb, -2.4f, -0.9f, 9f, -0.6f, 0.7f, 0.4f, 0.52f, 0.86f, 0.9f * a)
    n = pts(PH_GUARD)
    sb.fillPolygon(_gx, _gy, n, 0.24f, 0.3f, 0.62f, a)
    gLine(sb, -4.3f, -6f, -4.3f, 6f, 0.9f, 0.5f, 0.6f, 0.95f, 0.8f * a)
    n = pts(PH_GRIP)
    sb.fillPolygon(_gx, _gy, n, 0.13f, 0.14f, 0.32f, a)
    gLine(sb, -10.5f, -1.6f, -9f, 1.7f, 0.7f, 0.36f, 0.4f, 0.7f, a)
    gLine(sb, -8f, -1.8f, -6.6f, 1.9f, 0.7f, 0.36f, 0.4f, 0.7f, a)
    // Its pommel, a pale gem
    sb.fillOval(fx(-13.8f, 0f), fy(-13.8f, 0f), 2.7f * k, 2.7f * k, 0.6f, 0.82f, 1f, a, 10)
    gDot(sb, -14.6f, -0.9f, 0.9f, 0.9f, 1f, 1f, 1f, a, 6)
    // A glint running down its edge
    val gt = loop(tick, 0.035, proj.id * 0.13)
    Shafts.glint(sb, fx(-1f + gt * 17f, -1.2f + gt * 1.2f), fy(-1f + gt * 17f, -1.2f + gt * 1.2f),
      7f * ds * Math.sin(gt * Math.PI).toFloat, 1f, 1f, 1f, 0.95f * a)
  }

  private val MASK = Array(-0.6f, -13f, 4.5f, -12.2f, 8.6f, -8.8f, 10.6f, -3f, 10.2f, 3.6f, 7.8f, 9.4f,
    3.6f, 12.6f, -0.6f, 13.4f)
  // The far side of its face, in shade
  private val MASK_SHADE = Array(7.4f, -9.6f, 8.6f, -8.8f, 10.6f, -3f, 10.2f, 3.6f, 7.8f, 9.4f, 6.4f, 10.6f)
  private val MASK_NOSE = Array(-0.6f, -2.5f, -3.4f, 4.6f, -0.6f, 5.8f)
  private val FRINGE = Array(-12.2f, -3f, -7.5f, -13.6f, 0.8f, -14.6f, -1.6f, -3.5f)

  /**
   * The Phantom's shadow haunt: her white half-mask gliding ahead of the shadow she will step out of — the
   * dark of her head behind it with its fringe swept over the other eye and her white plume over it, a pale
   * eye glowing in the mask, the ribbon it is tied on fluttering, and a cape of shadow billowing back from
   * it, inked as one.
   */
  private[projectiles] def drawPhantomMask(proj: Projectile, sx: Float, sy: Float, sb: ShapeBatch, tick: Int): Unit = {
    val phase = (tick + proj.id * 37) * 0.35
    computeAllDynamics(proj, 0.75f, 0.82f, 1f, phase)
    val a = dynAlpha
    val ds = Math.min(dynScale, 1.3f)
    screenDir(proj)
    val ndx = _sdx; val ndy = _sdy
    val cx = sx; val cy = sy + Math.sin(phase * 0.5).toFloat * 1.2f * ds

    // The cape of shadow, billowing back
    tailDir(ndx, ndy, 0.15f)
    val R = 13f * ds; val L = 42f * ds
    ghost(sb, cx - ndx * 5f * ds, cy + 1f * ds, R, _tdx, _tdy, L, 0f, R * 0.5f, phase * 1.1, fine = true, 2.8f,
      0.02f, 0.03f, 0.1f, 0.1f, 0.12f, 0.3f, 0.22f, 0.26f, 0.54f, a)

    faceFrame(cx, cy, ndx, ndy, 1.25f * ds, 0.15f)
    // Her white plume, swept back off her crown
    frameDir(-0.9f, -0.42f + Math.sin(phase * 0.8).toFloat * 0.12f)
    val plx = fx(-6f, -11f); val ply = fy(-6f, -11f)
    val pl = 14f * _fk
    inkTear(sb, plx, ply, 3.4f * _fk, _ux, _uy, pl, pl, -2.5f * _fk, 1.2f * _fk, phase * 1.6, false, 2.4f,
      0.05f, 0.05f, 0.14f, 0.95f * a)
    var nn = teardropPts(plx, ply, 3.4f * _fk, _ux, _uy, pl, pl, -2.5f * _fk, 1.2f * _fk, phase * 1.6, fine = false)
    sb.fillRibbonGradient(_gx, _gy, nn, 1f, 1f, 1f, a, 0.72f, 0.76f, 0.9f, a)
    // Her fringe swept across the shadow she is made of
    nn = pts(FRINGE)
    Shafts.fillFat(sb, _gx, _gy, nn, 1.3f, 0.02f, 0.02f, 0.08f, 0.95f * a)
    sb.fillPolygon(_gx, _gy, nn, 0.17f, 0.19f, 0.46f, a)
    gLine(sb, -9f, -9.5f, -2.5f, -12.8f, 1.2f, 0.36f, 0.4f, 0.72f, 0.85f * a)
    // The ribbon it is tied on, fluttering back from its edge
    val rb = 5
    trailPts(fx(9.6f, -4f), fy(9.6f, -4f), ndx, ndy, 24f * ds, rb, 3f * ds, 1.4f, phase * 2.2, 2.8f * ds, 1.4f * ds, a, 2f * ds, aEnd = 0.4f)
    trailLayer(rb, 1f, 1.8f, 0.9f)
    sb.strokePolylineVar(_pvX, _pvY, _pvW, _pvA, rb, 0.03f, 0.03f, 0.1f)
    trailLayer(rb, 1f, 0f, 1f)
    sb.strokePolylineVar(_pvX, _pvY, _pvW, _pvA, rb, 0.3f, 0.34f, 0.7f)
    // The mask: porcelain, inked as one with its nose, its far side in shade, a shine on its brow
    nn = pts(MASK)
    Shafts.fillFat(sb, _gx, _gy, nn, 1.5f, 0.05f, 0.05f, 0.14f, 0.95f * a)
    nn = pts(MASK_NOSE)
    Shafts.fillFat(sb, _gx, _gy, nn, 1.3f, 0.05f, 0.05f, 0.14f, 0.95f * a)
    nn = pts(MASK)
    sb.fillPolygon(_gx, _gy, nn, 0.97f, 0.97f, 0.99f, a)
    nn = pts(MASK_SHADE)
    sb.fillPolygon(_gx, _gy, nn, 0.7f, 0.74f, 0.88f, a)
    nn = pts(MASK_NOSE)
    sb.fillPolygon(_gx, _gy, nn, 0.84f, 0.86f, 0.95f, a)
    gDot(sb, 2.8f, -9.2f, 2.6f, 1.1f, 1f, 1f, 1f, a, 7)
    // Its brow arched over the eye, its cheekbone under it
    gLine(sb, 1.2f, -6.4f, 4.6f, -7.4f, 1.1f, 0.3f, 0.32f, 0.5f, a)
    gLine(sb, 4.6f, -7.4f, 8.2f, -5.8f, 1.1f, 0.3f, 0.32f, 0.5f, a)
    gLine(sb, 3f, 3.4f, 8.6f, 2.2f, 0.9f, 0.6f, 0.62f, 0.76f, 0.85f * a)
    // The eye-hole, and her eye glowing in it
    nn = ovalPts(4.4f, -2.6f, 3.6f, 2.3f, -0.12f, 10)
    sb.fillPolygon(_gx, _gy, nn, 0.03f, 0.04f, 0.13f, a)
    gDot(sb, 4.7f, -2.6f, 2.2f, 1.6f, 0.45f, 0.75f, 1f, a, 8)
    gDot(sb, 4.4f, -3f, 0.8f, 0.7f, 1f, 1f, 1f, a, 6)
  }

  // ═══════════════════════════════════════════════════════════════
  //  The Poltergeist
  // ═══════════════════════════════════════════════════════════════
  private val CUP = Array(-7.5f, -5f, 7.5f, -5f, 6.2f, 2f, 3.6f, 5.6f, -3.6f, 5.6f, -6.2f, 2f)
  private val CUP_BAND = Array(-7f, -2.6f, 7f, -2.6f, 6.6f, -0.8f, -6.6f, -0.8f)
  private val CUP_SHADE = Array(2.6f, -5f, 7.5f, -5f, 6.2f, 2f, 3.6f, 5.6f, 1.6f, 5.6f)
  private val FORK_HANDLE = Array(-15f, -1.5f, -3f, -1f, -3f, 1f, -15f, 1.5f)
  private val FORK_NECK = Array(-3f, -1f, 1.4f, -3.1f, 1.4f, 3.1f, -3f, 1f)
  private def tine(y: Float): Array[Float] = Array(1.4f, y - 0.62f, 9.8f, y - 0.45f, 9.8f, y + 0.45f, 1.4f, y + 0.62f)
  private val FORK_PARTS = Array(FORK_HANDLE, FORK_NECK, tine(-2.45f), tine(-0.82f), tine(0.82f), tine(2.45f))
  private val _cover = new Array[Float](8)

  /** The book's cover and page on one side (`side` ±1), opened by `w` and lifted by `lift`, into
    * _cover; `inset` takes the page in from the cover. */
  private def leaf(side: Float, w: Float, lift: Float, inset: Float): Unit = {
    _cover(0) = 0f; _cover(1) = -7.6f + inset
    _cover(2) = side * (w - inset); _cover(3) = -7.2f + lift + inset
    _cover(4) = side * (w - inset); _cover(5) = 7.2f + lift - inset
    _cover(6) = 0f; _cover(7) = 7.6f - inset
  }

  // Its ink, a lilac navy
  private final val PG_IR = 0.12f; private final val PG_IG = 0.1f; private final val PG_IB = 0.3f

  /**
   * The Poltergeist's soul bolt and its Fling: whatever it had to hand — a teacup, a plate, a book flapping
   * its covers, a fork — flung tumbling, each inked as one, and the Poltergeist itself riding behind it, a
   * little sheet ghost with its tongue out and its blush, streaming back. Which one is the projectile's own
   * (by its id), so a volley is a cupboard emptied.
   */
  private[projectiles] def drawPoltergeistThrow(proj: Projectile, sx: Float, sy: Float, sb: ShapeBatch, tick: Int): Unit = {
    val phase = (tick + proj.id * 43) * 0.35
    computeAllDynamics(proj, 0.75f, 0.75f, 1f, phase)
    val a = dynAlpha
    val ds = Math.min(dynScale, 1.3f)
    screenDir(proj)
    val ndx = _sdx; val ndy = _sdy
    val kind = (proj.id & 0x7fffffff) % 4
    val dir = if (ndx < 0f) -1f else 1f
    val spin = (phase * (if (kind == 3) 0.6 else 0.3)).toFloat * dir

    // The Poltergeist, riding behind it: a little sheet ghost, its face upright and looking where it goes
    tailDir(ndx, ndy, 0.35f)
    val gr = 8.4f * ds
    val gx = sx - ndx * 23f * ds; val gy = sy - ndy * 23f * ds - 2f * ds + Math.sin(phase * 0.9).toFloat * 1.2f * ds
    inkTear(sb, gx, gy, gr, _tdx, _tdy, gr * 2.6f, gr * 2.6f, 0f, gr * 0.5f, phase * 1.6, false, 2.4f,
      PG_IR, PG_IG, PG_IB, 0.95f * a)
    val gn = teardropPts(gx, gy, gr, _tdx, _tdy, gr * 2.6f, gr * 2.6f, 0f, gr * 0.5f, phase * 1.6, fine = false)
    sb.fillRibbonGradient(_gx, _gy, gn, 1f, 1f, 1f, a, 0.8f, 0.8f, 0.94f, a)
    val lk = ndx * gr * 0.2f
    sb.fillOval(gx + lk - gr * 0.34f, gy - gr * 0.14f, gr * 0.15f + 0.4f, gr * 0.22f + 0.4f, 0.05f, 0.04f, 0.1f, a, 7)
    sb.fillOval(gx + lk + gr * 0.34f, gy - gr * 0.14f, gr * 0.15f + 0.4f, gr * 0.22f + 0.4f, 0.05f, 0.04f, 0.1f, a, 7)
    sb.fillOval(gx + lk - gr * 0.6f, gy + gr * 0.16f, gr * 0.16f, gr * 0.1f, 1f, 0.55f, 0.68f, 0.9f * a, 6)
    sb.fillOval(gx + lk + gr * 0.6f, gy + gr * 0.16f, gr * 0.16f, gr * 0.1f, 1f, 0.55f, 0.68f, 0.9f * a, 6)
    sb.fillOval(gx + lk, gy + gr * 0.34f, gr * 0.19f, gr * 0.24f, 0.98f, 0.36f, 0.5f, a, 6)

    (kind: @scala.annotation.switch) match {
      case 0 =>
        // A teacup, its tea slopping out behind it
        var d = 0
        while (d < 2) {
          val t = loop(tick, 0.05, d / 2.0 + proj.id * 0.29)
          val dx0 = sx - ndx * (9f + t * 22f) * ds + hash2(proj.id, d) * 5f * ds
          val dy0 = sy - ndy * (9f + t * 22f) * ds + t * t * 10f * ds - 3f * ds
          Venoms.drop(sb, dx0, dy0, (2.4f - t) * ds, 0.16f, 0.08f, 0.03f, 0.62f, 0.38f, 0.17f, (1f - t) * a)
          d += 1
        }
        frame(sx, sy, spin, 1.7f * ds)
        val hx = fx(9.4f, -0.6f); val hy = fy(9.4f, -0.6f); val hr = 3.4f * _fk
        sb.fillOval(hx, hy, hr + 1.6f * _fk + 1.4f, hr + 1.6f * _fk + 1.4f, PG_IR, PG_IG, PG_IB, 0.95f * a, 10)
        var nn = pts(CUP)
        Shafts.fillFat(sb, _gx, _gy, nn, 1.7f, PG_IR, PG_IG, PG_IB, 0.95f * a)
        sb.fillOval(hx, hy, hr + 1.6f * _fk, hr + 1.6f * _fk, 0.3f, 0.5f, 0.92f, a, 10)
        sb.fillOval(hx, hy, hr - 0.6f * _fk, hr - 0.6f * _fk, PG_IR, PG_IG, PG_IB, a, 8)
        sb.fillPolygon(_gx, _gy, nn, 0.4f, 0.62f, 1f, a)
        nn = pts(CUP_SHADE)
        sb.fillPolygon(_gx, _gy, nn, 0.24f, 0.42f, 0.84f, a)
        nn = pts(CUP_BAND)
        sb.fillPolygon(_gx, _gy, nn, 1f, 0.84f, 0.3f, a)
        nn = ovalPts(0f, -5f, 7.5f, 2f, 0f, 12)
        sb.fillPolygon(_gx, _gy, nn, 0.88f, 0.93f, 1f, a)
        nn = ovalPts(0f, -4.8f, 6.1f, 1.3f, 0f, 10)
        sb.fillPolygon(_gx, _gy, nn, 0.58f, 0.34f, 0.14f, a)
      case 1 =>
        // A plate, spinning flat like a thrown dish, its blue rim catching the light
        frame(sx, sy, 0f, 1.62f * ds)
        val sq = 0.44f + 0.2f * Math.sin(phase * 0.9).toFloat
        val turn = spin * 0.25f
        var nn = ovalPts(0f, 0f, 11f, 11f * sq, turn, 16)
        Venoms.inkFan(sb, _fx, _fy, nn, 3.2f, PG_IR, PG_IG, PG_IB, 0.95f * a)
        sb.fillFan(_fx, _fy, _gx, _gy, nn, 0.3f, 0.5f, 0.92f, a)
        nn = ovalPts(0f, 0f, 8.8f, 8.8f * sq, turn, 16)
        sb.fillFanShaded(fx(-2.4f, -2.4f * sq), fy(-2.4f, -2.4f * sq), _gx, _gy, nn, 0.6f,
          1f, 1f, 1f, a, 0.95f, 0.95f, 0.98f, a, 0.78f, 0.8f, 0.9f, a)
        nn = ovalPts(0f, 0.6f * sq, 4.8f, 4.8f * sq, turn, 10)
        sb.fillPolygon(_gx, _gy, nn, 0.86f, 0.88f, 0.95f, a)
        val gl = spin * 2.2f
        val glx = Math.cos(gl).toFloat * 9.8f; val gly = Math.sin(gl).toFloat * 9.8f * sq
        Shafts.glint(sb, fx(glx, gly), fy(glx, gly), 6.5f * ds, 1f, 1f, 1f, 0.95f * a)
      case 2 =>
        // A book, flapping its covers like wings
        frame(sx, sy, spin * 0.35f, 1.6f * ds)
        val flap = 0.5f + 0.5f * Math.sin(phase * 1.6).toFloat
        val w = 11f * (0.35f + 0.65f * flap)
        val lift = -3.5f * (1f - flap)
        var side = -1f
        while (side <= 1f) {
          leaf(side, w, lift, 0f)
          val nn = pts(_cover)
          Shafts.fillFat(sb, _gx, _gy, nn, 1.6f, PG_IR, PG_IG, PG_IB, 0.95f * a)
          side += 2f
        }
        side = -1f
        while (side <= 1f) {
          leaf(side, w, lift, 0f)
          var nn = pts(_cover)
          sb.fillPolygon(_gx, _gy, nn, if (side < 0f) 0.7f else 0.52f, 0.14f, 0.18f, a)
          leaf(side, w, lift, 1.4f)
          nn = pts(_cover)
          sb.fillPolygon(_gx, _gy, nn, 0.99f, 0.95f, 0.84f, a)
          var l = 0
          while (l < 2) {
            val ly = -2.6f + l * 4f + lift * 0.4f
            gLine(sb, side * 2f, ly, side * (w - 3f), ly + lift * 0.3f, 0.8f, 0.55f, 0.48f, 0.42f, 0.85f * a)
            l += 1
          }
          side += 2f
        }
        gLine(sb, 0f, -7.6f, 0f, 7.6f, 1.6f, 1f, 0.8f, 0.3f, a)
      case _ =>
        // A fork, end over end
        frame(sx, sy, spin, 1.55f * ds)
        var p = 0
        while (p < FORK_PARTS.length) {
          val nn = pts(FORK_PARTS(p))
          Shafts.fillFat(sb, _gx, _gy, nn, 1.6f, PG_IR, PG_IG, PG_IB, 0.95f * a)
          p += 1
        }
        fillAll(sb, FORK_PARTS, 0.76f, 0.8f, 0.9f, a)
        gLine(sb, -14.4f, -0.5f, -3.5f, -0.35f, 0.75f, 1f, 1f, 1f, 0.9f * a)
        gLine(sb, -14.4f, 0.75f, -3.5f, 0.55f, 0.6f, 0.44f, 0.48f, 0.62f, 0.9f * a)
    }
    // A spooky glint, twinkling about it
    val t = loop(tick, 0.03, proj.id * 0.11)
    val ang = proj.id + t * 1.6
    Shafts.glint(sb, sx + Math.cos(ang).toFloat * 15f * ds, sy + Math.sin(ang).toFloat * 11f * ds,
      6.5f * ds * Math.sin(t * Math.PI).toFloat, 0.88f, 0.86f, 1f, 0.95f * a)
  }

  // ═══════════════════════════════════════════════════════════════
  //  The Banshee
  // ═══════════════════════════════════════════════════════════════
  private final val BN_IR = 0.14f; private final val BN_IG = 0.1f; private final val BN_IB = 0.38f

  /**
   * The Banshee's echo bolt: one of her tears, big and glassy, silver-lilac, round at its head and drawn to
   * a point behind, inked, lit down the side toward the light, a hard shine on it; the echoes of her cry
   * ringing out behind it as arcs of sound, inked, and a drop or two shaken off it.
   */
  private[projectiles] def drawBansheeTear(proj: Projectile, sx: Float, sy: Float, sb: ShapeBatch, tick: Int): Unit = {
    val phase = (tick + proj.id * 31) * 0.35
    computeAllDynamics(proj, 0.78f, 0.8f, 1f, phase)
    val a = dynAlpha
    val ds = Math.min(dynScale, 1.3f)
    screenDir(proj)
    val ndx = _sdx; val ndy = _sdy
    val qx = -ndy; val qy = ndx
    val R = 12f * ds

    // Its echoes, ringing out behind it
    var e = 0
    while (e < 3) {
      val t = loop(tick, 0.024, e / 3.0 + proj.id * 0.17)
      val d = R * 3f + t * 40f * ds
      val rad = (10f + 14f * t) * ds
      soundArc(sb, sx - ndx * d, sy - ndy * d, ndx, ndy, rad, 0.95f, (5.6f - 2.4f * t) * ds, 2.8f,
        BN_IR, BN_IG, BN_IB, 0.76f, 0.7f, 1f, (1f - t * t) * Math.min(1f, t * 6f) * a)
      e += 1
    }
    // Drops shaken off it
    var s = 0
    while (s < 2) {
      val t = loop(tick, 0.045, s * 0.5 + proj.id * 0.21)
      val lat = (if (s == 0) 1f else -1f) * R * (0.6f + 0.7f * t)
      val back = R * 1.2f + t * 22f * ds
      Venoms.drop(sb, sx - ndx * back + qx * lat, sy - ndy * back + qy * lat + t * t * 6f * ds, (2.2f - 1.2f * t) * ds,
        BN_IR, BN_IG, BN_IB, 0.8f, 0.78f, 1f, (1f - t) * a)
      s += 1
    }
    // The tear: one teardrop inked, lit down the side toward the light and deep down the other, a pale heart,
    // a hard shine
    val wob = Math.sin(phase * 0.9).toFloat * R * 0.14f
    val L = R * 2.5f
    inkTear(sb, sx, sy, R, -ndx, -ndy, L, L, wob, 0f, 0.0, true, 3f, BN_IR, BN_IG, BN_IB, 0.95f * a)
    var n = teardropPts(sx, sy, R, -ndx, -ndy, L, L, wob, 0f, 0.0, fine = true)
    val lit = qx * KEY_LIGHT_X + qy * KEY_LIGHT_Y > 0f
    // its first run is the side (ndy, -ndx), the second the side (qx, qy)
    if (lit) sb.fillRibbonGradient(_gx, _gy, n, 0.48f, 0.44f, 0.86f, a, 0.86f, 0.86f, 1f, a)
    else sb.fillRibbonGradient(_gx, _gy, n, 0.86f, 0.86f, 1f, a, 0.48f, 0.44f, 0.86f, a)
    n = teardropPts(sx + KEY_LIGHT_X * R * 0.12f, sy + KEY_LIGHT_Y * R * 0.12f, R * 0.56f, -ndx, -ndy, L * 0.5f, L,
      wob, 0f, 0.0, fine = false)
    sb.fillRibbon(_gx, _gy, n, 0.95f, 0.95f, 1f, 0.75f * a)
    Venoms.shine(sb, sx, sy, R, R, a)
  }

  // ═══════════════════════════════════════════════════════════════
  //  The Shade
  // ═══════════════════════════════════════════════════════════════
  private final val GRIN_N = 7
  private val _grin = new Array[Float](GRIN_N * 4)
  private val _tooth = new Array[Float](6)
  private final val SH_IR = 0.03f; private final val SH_IG = 0f; private final val SH_IB = 0.07f

  @inline private def lipUp(u: Float): Float = 1f - 5.2f * u * u
  @inline private def lipLow(u: Float, open: Float): Float = (1f + 6.5f * open) - (5.2f + 6.5f * open) * u * u

  /** The grin into _grin, `grow` units bigger all round than the mouth itself. */
  private def grinAt(open: Float, grow: Float): Unit = {
    var i = 0
    while (i < GRIN_N) {
      val u = -1f + 2f * i / (GRIN_N - 1)
      _grin(i * 2) = u * (13f + grow); _grin(i * 2 + 1) = lipUp(u) - grow
      _grin((GRIN_N + i) * 2) = -u * (13f + grow); _grin((GRIN_N + i) * 2 + 1) = lipLow(-u, open) + grow
      i += 1
    }
  }

  /**
   * The Shade's shadow bolt: a shadow of itself streaming back, inked, lit violet on its upper left, the two
   * tufts of its crown swept back; on it its grin — a wide crescent of a mouth full of teeth, its lips glowing
   * lilac — and two round lilac eyes looking the way it flies. It bounces round corners grinning. Its Shadow
   * Bind (`bind`) drags a chain of shadow behind it, three links of it rattling: what it roots with.
   */
  private def shadeGrin(proj: Projectile, sx: Float, sy: Float, sb: ShapeBatch, tick: Int, bind: Boolean): Unit = {
    val phase = (tick + proj.id * 47) * 0.35
    computeAllDynamics(proj, 0.45f, 0.2f, 0.7f, phase)
    val a = dynAlpha
    val ds = Math.min(dynScale, 1.3f)
    screenDir(proj)
    val ndx = _sdx; val ndy = _sdy
    val cx = sx; val cy = sy + Math.sin(phase * 0.55).toFloat * 1.4f * ds
    tailDir(ndx, ndy, 0.2f)
    val tdx = _tdx; val tdy = _tdy
    val qx = -tdy; val qy = tdx
    val R = 17f * ds; val L = 36f * ds

    // Its chain of shadow, rattling behind it
    if (bind) {
      var l = 2
      while (l >= 0) {
        val back = R * 1.5f + l * 10f * ds
        val sway = Math.sin(phase * 1.3 - l * 0.9).toFloat * 3.5f * ds
        val lx = cx + tdx * back + qx * sway; val ly = cy + tdy * back + qy * sway
        // links lie alternately flat and edge on along the chain
        val ma = 6.6f * ds
        val mb = if ((l & 1) == 0) 4.4f * ds else 1.8f * ds
        // each a ring: its ink, its lilac, the dark through it (fans, a third cheaper than two strokes round it)
        var n = rotEllipsePts(lx, ly, tdx, tdy, ma + 2.8f * ds, mb + 2.8f * ds, 8)
        sb.fillFan(lx, ly, _gx, _gy, n, SH_IR, SH_IG, SH_IB, 0.95f * a)
        n = rotEllipsePts(lx, ly, tdx, tdy, ma + 1.5f * ds, mb + 1.5f * ds, 8)
        sb.fillFan(lx, ly, _gx, _gy, n, 0.72f, 0.52f, 1f, a)
        n = rotEllipsePts(lx, ly, tdx, tdy, ma - 1.5f * ds, Math.max(0.4f, mb - 1.5f * ds), 8)
        sb.fillFan(lx, ly, _gx, _gy, n, 0.1f, 0.02f, 0.16f, a)
        l -= 1
      }
    }
    // A wisp of it trailing (the chain trails in its place), then the shadow itself, one inked shape
    var n = 0
    if (!bind) {
      val ww = Math.sin(phase * 1.5).toFloat
      inkTear(sb, cx + qx * R * 0.5f, cy + qy * R * 0.5f, R * 0.36f, tdx * 0.9f + qx * 0.44f, tdy * 0.9f + qy * 0.44f,
        L * 0.7f, L * 0.7f, ww * R * 0.3f, 0f, 0.0, false, 2.6f, SH_IR, SH_IG, SH_IB, 0.95f * a)
      n = teardropPts(cx + qx * R * 0.5f, cy + qy * R * 0.5f, R * 0.36f, tdx * 0.9f + qx * 0.44f, tdy * 0.9f + qy * 0.44f,
        L * 0.7f, L * 0.7f, ww * R * 0.3f, 0f, 0.0, fine = false)
      sb.fillRibbon(_gx, _gy, n, 0.2f, 0.07f, 0.32f, a)
    }
    ghost(sb, cx, cy - 1f * ds, R, tdx, tdy, L, 0f, R * 0.32f, phase * 1.3, fine = true, 3f, SH_IR, SH_IG, SH_IB,
      0.17f, 0.05f, 0.28f, 0.36f, 0.18f, 0.58f, a)

    frame(cx, cy, Math.sin(phase * 0.6).toFloat * 0.08f + clampF(ndx, -1f, 1f) * 0.08f, 1.2f * ds)
    // The tufts of its crown, swept back off it, inked
    var side = -1f
    while (side <= 1f) {
      val sw = -ndx * 2.2f
      _polyXs3(0) = fx(side * 3.6f, -9.4f); _polyYs3(0) = fy(side * 3.6f, -9.4f)
      _polyXs3(1) = fx(side * 9.4f, -8f); _polyYs3(1) = fy(side * 9.4f, -8f)
      _polyXs3(2) = fx(side * 8.6f + sw, -18.6f); _polyYs3(2) = fy(side * 8.6f + sw, -18.6f)
      Shafts.fillFat(sb, _polyXs3, _polyYs3, 3, 1.5f, SH_IR, SH_IG, SH_IB, 0.95f * a)
      sb.fillPolygon(_polyXs3, _polyYs3, 3, 0.32f, 0.13f, 0.48f, a)
      side += 2f
    }
    // The grin: ink round it, its glowing lips, the dark of its mouth, then its teeth
    val open = 1f + 0.2f * Math.sin(phase * 0.9).toFloat
    grinAt(open, 2.2f)
    n = pts(_grin)
    sb.fillRibbon(_gx, _gy, n, SH_IR, SH_IG, SH_IB, 0.95f * a)
    grinAt(open, 1.1f)
    n = pts(_grin)
    sb.fillRibbon(_gx, _gy, n, 0.86f, 0.68f, 1f, a)
    grinAt(open, 0f)
    n = pts(_grin)
    sb.fillRibbon(_gx, _gy, n, 0.12f, 0.02f, 0.18f, a)
    var t = 0
    while (t < 6) {
      val x = -8.75f + t * 3.5f; val y = lipUp(x / 13f)
      _tooth(0) = x - 1.6f; _tooth(1) = y - 0.1f
      _tooth(2) = x + 1.6f; _tooth(3) = y - 0.1f
      _tooth(4) = x; _tooth(5) = y + 2.7f
      val m = pts(_tooth)
      sb.fillPolygon(_gx, _gy, m, 1f, 0.97f, 1f, a)
      t += 1
    }
    t = 0
    while (t < 5) {
      val x = -7f + t * 3.5f; val y = lipLow(x / 13f, open)
      _tooth(0) = x - 1.5f; _tooth(1) = y + 0.1f
      _tooth(2) = x + 1.5f; _tooth(3) = y + 0.1f
      _tooth(4) = x; _tooth(5) = y - 2.5f
      val m = pts(_tooth)
      sb.fillPolygon(_gx, _gy, m, 0.9f, 0.86f, 0.98f, a)
      t += 1
    }
    // Its eyes, looking the way it flies
    var e = -1
    while (e <= 1) {
      val elx = e * 6f; val ely = -9.8f
      gDot(sb, elx, ely, 4.3f + 1.3f / _fk, 4.7f + 1.3f / _fk, SH_IR, SH_IG, SH_IB, 0.95f * a, 10)
      gDot(sb, elx, ely, 4.3f, 4.7f, 0.86f, 0.7f, 1f, a, 10)
      gDot(sb, elx + ndx * 1.3f, ely + ndy * 1.2f, 2f, 2.4f, 0.14f, 0.02f, 0.24f, a, 8)
      gDot(sb, elx - 1.4f, ely - 1.7f, 1.05f, 0.85f, 1f, 1f, 1f, 0.95f * a, 6)
      e += 2
    }
  }

  private[projectiles] def drawShadeGrin(proj: Projectile, sx: Float, sy: Float, sb: ShapeBatch, tick: Int): Unit =
    shadeGrin(proj, sx, sy, sb, tick, bind = false)

  private[projectiles] def drawShadeBind(proj: Projectile, sx: Float, sy: Float, sb: ShapeBatch, tick: Int): Unit =
    shadeGrin(proj, sx, sy, sb, tick, bind = true)
}
