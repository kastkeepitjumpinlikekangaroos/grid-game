package com.gridgame.client.render.projectiles

import com.gridgame.common.model.Projectile
import com.gridgame.client.gl.ShapeBatch
import GLProjectileRenderers.Renderer
import ProjectileKit._
import Glyphs.{_gx, _gy}

/**
 * Magic bolts with a shape of their own, each its thrower's: the Voidwalker's tear of starry void, the
 * Chronomancer's temporal rift (a clock face over a whirlpool, lying on the ground), holy light five
 * ways (the Cleric's star, sun and winged orb, the Inquisitor's cross, the Paladin's lance), the
 * Hacker's pixel arrow and grinning virus, the Glitcher's split arrow and stuttering spinner, and two
 * retired types (the gravity lock, the acid bomb). Inked round their whole silhouettes, flat tones lit
 * from the upper left, a hard shine.
 */
private[render] object Bolts {
  // ── Shared scratch and helpers ──

  private val _ix = new Array[Float](40)
  private val _iy = new Array[Float](40)
  private val _dx = new Array[Float](40)
  private val _dy = new Array[Float](40)

  /** The ink of the outline in _gx/_gy (n points, star-shaped about (cx, cy)): pushed out from its
    * middle by `w` and fanned behind it. A stroke round it is twice the vertices. */
  private def inkOut(sb: ShapeBatch, cx: Float, cy: Float, n: Int, w: Float, r: Float, g: Float, b: Float, a: Float): Unit = {
    var i = 0
    while (i < n) {
      val ox = _gx(i) - cx; val oy = _gy(i) - cy
      val k = w / Math.max(1e-3f, Math.sqrt(ox * ox + oy * oy).toFloat)
      _ix(i) = _gx(i) + ox * k; _iy(i) = _gy(i) + oy * k
      i += 1
    }
    sb.fillFan(cx, cy, _ix, _iy, n, r, g, b, a)
  }

  /** An ellipse of `n` points (up to 24) round (x, y) on screen into _gx/_gy, from the table. */
  private def ring(x: Float, y: Float, rx: Float, ry: Float, n: Int, rot: Float = 0f): Unit = {
    val c = Math.cos(rot).toFloat; val s = Math.sin(rot).toFloat
    var i = 0
    while (i < n) {
      val ux = Glyphs.unitC(n, i); val uy = Glyphs.unitS(n, i)
      _gx(i) = x + (ux * c - uy * s) * rx; _gy(i) = y + (ux * s + uy * c) * ry
      i += 1
    }
  }

  /** A teardrop (Glyphs.teardropPts) filled in one colour: its ink when fattened by half an ink's width. */
  private def tear(sb: ShapeBatch, x: Float, y: Float, r: Float, dx: Float, dy: Float, len: Float, spine: Float,
                   wave: Float, phase: Double, fine: Boolean, cr: Float, cg: Float, cb: Float, a: Float): Unit = {
    val n = Glyphs.teardropPts(x, y, r, dx, dy, len, spine, 0f, wave, phase, fine)
    sb.fillRibbon(_gx, _gy, n, cr, cg, cb, a)
  }

  /** A four-pointed glint at (x, y), `rad` long, as two crossed diamonds. */
  private def glint(sb: ShapeBatch, x: Float, y: Float, rad: Float, r: Float, g: Float, b: Float, a: Float): Unit = {
    if (rad < 0.4f || a <= 0.01f) return
    _polyXs4(0) = x + rad; _polyYs4(0) = y; _polyXs4(1) = x; _polyYs4(1) = y + rad * 0.28f
    _polyXs4(2) = x - rad; _polyYs4(2) = y; _polyXs4(3) = x; _polyYs4(3) = y - rad * 0.28f
    sb.fillPolygon(_polyXs4, _polyYs4, 4, r, g, b, a)
    _polyXs4(0) = x + rad * 0.28f; _polyYs4(0) = y; _polyXs4(1) = x; _polyYs4(1) = y + rad
    _polyXs4(2) = x - rad * 0.28f; _polyYs4(2) = y; _polyXs4(3) = x; _polyYs4(3) = y - rad
    sb.fillPolygon(_polyXs4, _polyYs4, 4, r, g, b, a)
  }

  /** A quad from four points, filled (convex). */
  @inline private def quad(sb: ShapeBatch, x0: Float, y0: Float, x1: Float, y1: Float, x2: Float, y2: Float,
                           x3: Float, y3: Float, r: Float, g: Float, b: Float, a: Float): Unit = {
    _polyXs4(0) = x0; _polyYs4(0) = y0; _polyXs4(1) = x1; _polyYs4(1) = y1
    _polyXs4(2) = x2; _polyYs4(2) = y2; _polyXs4(3) = x3; _polyYs4(3) = y3
    sb.fillPolygon(_polyXs4, _polyYs4, 4, r, g, b, a)
  }

  /** A tail that streams back off a thing flying along (ndx, ndy), lifted a little and normalised, so
    * it has somewhere to go at every heading: into _tdx/_tdy. */
  private var _tdx = 0f; private var _tdy = 0f
  private def tailDir(ndx: Float, ndy: Float, lift: Float): Unit = {
    val x = -ndx; val y = -ndy - lift
    val l = Math.max(1e-3f, Math.sqrt(x * x + y * y).toFloat)
    _tdx = x / l; _tdy = y / l
  }

  // ═══════════════════════════════════════════════════════════════
  //  THE VOIDWALKER'S VOID BOLT
  // ═══════════════════════════════════════════════════════════════

  /**
   * Void Bolt: a tear of the void the Voidwalker is made of, its round head on the hitbox and its tail
   * streaming back, wavering. Black-violet at its heart, rimmed in the magenta light of its eyes and inked
   * outside that, so it reads on the dark floors and on sand alike; stars twinkle inside it, drifting back
   * through it as it flies, and a few are left behind it going out. It was a dark disc in rings, a record
   * on the ground, beside the Graviton's black hole and the Warlock's eclipse, both purple orbs in rings.
   */
  private[projectiles] def drawVoidBolt(proj: Projectile, sx: Float, sy: Float, sb: ShapeBatch, tick: Int): Unit = {
    val phase = (tick + proj.id * 43) * 0.35
    computeAllDynamics(proj, 0.85f, 0.3f, 1f, phase)
    val a = dynAlpha
    val ds = Math.min(dynScale, 1.4f)
    screenDir(proj)
    val ndx = _sdx; val ndy = _sdy
    tailDir(ndx, ndy, 0.22f)
    val tdx = _tdx; val tdy = _tdy
    val r = 12.5f * ds
    val len = 27f * ds * dynTrail
    val wave = 2.6f * ds
    val id = proj.id

    sb.fillOvalSoft(sx, sy, r * 2.3f * dynGlow, r * 2f * dynGlow, 0.85f, 0.25f, 1f, 0.3f * a, 0f, 9)
    // Stars left behind, going out
    var i = 0
    while (i < 3) {
      val t = Glyphs.loop(tick, 0.045, i / 3.0 + id * 0.31)
      val lat = hash2(id + 11, i + (tick + id * 7) / 22) * r * 0.9f
      val back = len * (0.7f + t * 0.9f)
      glint(sb, sx + tdx * back - tdy * lat, sy + tdy * back + tdx * lat, (3.6f * (1f - t) + 0.6f) * ds,
        1f, 0.82f, 1f, (1f - t) * a)
      i += 1
    }
    // Ink, the magenta rim, the void, its heart
    tear(sb, sx, sy, r + 3.6f, tdx, tdy, len + 4.4f, len, wave, phase, true, 0.1f, 0.02f, 0.16f, 0.95f * a)
    tear(sb, sx, sy, r + 1.8f, tdx, tdy, len + 2.2f, len, wave, phase, true, 0.96f, 0.32f, 0.9f, a)
    // (the void set back a little in its rim, so the rim is a crescent of light along its front)
    val bx = sx - ndx * 1.6f * ds; val by = sy - ndy * 1.6f * ds
    tear(sb, bx, by, r - 0.6f, tdx, tdy, len, len, wave, phase, true, 0.2f, 0.06f, 0.36f, a)
    tear(sb, bx - ndx * r * 0.08f, by - ndy * r * 0.08f, r * 0.66f, tdx, tdy, len * 0.72f, len, wave, phase, false,
      0.04f, 0.01f, 0.1f, a)
    // Stars inside it, drifting back through it and twinkling
    val qx = -tdy; val qy = tdx
    i = 0
    while (i < 4) {
      val t = Glyphs.loop(tick, 0.03, i * 0.25 + id * 0.17)
      val along = -r * 0.5f + t * (len * 0.62f + r * 0.5f)
      val half = r * 0.62f * Math.max(0.15f, 1f - Math.max(0f, along) / (len * 0.9f))
      val lat = hash2(id + 5, i) * half
      val x = sx + tdx * along + qx * lat; val y = sy + tdy * along + qy * lat
      val tw = 0.55f + 0.45f * Math.sin(phase * 2.3 + i * 1.9).toFloat
      glint(sb, x, y, (2.4f + 1.6f * tw) * ds * (1f - t * 0.5f), 1f, 0.94f, 1f, a * (0.5f + 0.5f * tw))
      i += 1
    }
    drawChargeCrackle(sx, sy, 20f * ds, 0.85f, 0.3f, 1f, a, sb, phase, proj.chargeLevel)
  }

  // ═══════════════════════════════════════════════════════════════
  //  THE CHRONOMANCER'S TEMPORAL RIFT, AND THE GRAVITY LOCK
  // ═══════════════════════════════════════════════════════════════

  /**
   * Temporal Rift (the Chronomancer's gravity well): a clock face lying on the ground over a whirlpool
   * of time, its gold rim inked and marked with the hours, its hands racing backwards, sand from his
   * hourglass spiralling down into its dark heart and arms of violet light turning in toward it. It
   * stands where it is drawn (a type drawn as it is: see GLProjectileRenderers' `_plain`). It was the
   * gravity lock's dark ball in a ring of debris.
   */
  private[projectiles] def drawTemporalRift(proj: Projectile, sx: Float, sy: Float, sb: ShapeBatch, tick: Int): Unit = {
    val phase = (tick + proj.id * 37) * 0.3
    computeAllDynamics(proj, 0.62f, 0.42f, 1f, phase)
    val a = dynAlpha
    val ds = Math.min(dynScale, 1.4f)
    val q = 0.5f
    val breathe = 1f + 0.04f * Math.sin(phase * 0.9).toFloat
    val R = 25f * ds * breathe
    val id = proj.id
    val ir = 0.16f; val ig = 0.09f; val ib = 0.04f

    sb.fillOvalSoft(sx, sy + 2f, R * 1.35f, R * 1.35f * q, 0.3f, 0.18f, 0.7f, 0.34f * a, 0f, 9)
    // The whirlpool: dark at its heart, violet out to the rim
    ring(sx, sy, R, R * q, 16)
    sb.fillFanShaded(sx, sy, _gx, _gy, 16, 0.45f, 0.03f, 0.01f, 0.08f, a, 0.2f, 0.09f, 0.42f, a,
      0.46f, 0.34f, 0.9f, a)
    // Its arms of light turning in toward the heart, quicker the further in
    var k = 0
    while (k < 3) {
      val rr = R * (0.82f - k * 0.24f)
      val rot = (phase * (0.5 + k * 0.35) + k * 2.1).toFloat
      sb.strokeArc(sx, sy, rr, rr * q, rot, 1.9f, 2.4f * ds, 0.78f, 0.66f, 1f, 0.85f * a, 8)
      k += 1
    }
    // Sand spiralling down into it
    var i = 0
    while (i < 6) {
      val t = Glyphs.loop(tick, 0.035, i / 6.0 + id * 0.13)
      val ang = i * 1.047f + t * 4.2f - phase.toFloat * 0.2f
      val rr = R * 0.95f * (1f - t)
      sb.fillOval(sx + Math.cos(ang).toFloat * rr, sy + Math.sin(ang).toFloat * rr * q,
        1.7f * ds, 1.5f * ds, 1f, 0.84f, 0.4f, a * Math.min(1f, (1f - t) * 3f), 6)
      i += 1
    }
    // The clock's rim: ink, then gold, its twelve hours marked inside it
    sb.strokeOval(sx, sy, R + 0.6f, (R + 0.6f) * q, 6.4f, ir, ig, ib, 0.95f * a, 24)
    sb.strokeOval(sx, sy, R, R * q, 3.2f, 1f, 0.78f, 0.28f, a, 24)
    sb.strokeArc(sx, sy, R, R * q, 3.4f, 1.9f, 1.3f, 1f, 0.95f, 0.72f, 0.9f * a, 8)
    i = 0
    while (i < 12) {
      val c = Glyphs.unitC(12, i); val s = Glyphs.unitS(12, i)
      val inner = if (i % 3 == 0) 0.74f else 0.84f
      sb.strokeLine(sx + c * R * 0.95f, sy + s * R * 0.95f * q, sx + c * R * inner, sy + s * R * inner * q,
        if (i % 3 == 0) 2.6f else 1.6f, 1f, 0.86f, 0.42f, a)
      i += 1
    }
    // Its hands, racing backwards
    val m = -(tick + id * 11) * 0.16f; val h = m / 12f + 2f
    var pass = 0
    while (pass < 2) {
      val w0 = if (pass == 0) 4.6f else 2.4f
      val cr = if (pass == 0) ir else 1f; val cg = if (pass == 0) ig else 0.86f; val cb = if (pass == 0) ib else 0.42f
      sb.strokeLine(sx, sy, sx + Math.cos(m).toFloat * R * 0.78f, sy + Math.sin(m).toFloat * R * 0.78f * q, w0 - 0.8f, cr, cg, cb, a)
      sb.strokeLine(sx, sy, sx + Math.cos(h).toFloat * R * 0.5f, sy + Math.sin(h).toFloat * R * 0.5f * q, w0, cr, cg, cb, a)
      pass += 1
    }
    sb.fillOval(sx, sy, 2.6f, 2.6f * 0.8f, 1f, 0.86f, 0.42f, a, 8)
    // Motes of time rising off it
    i = 0
    while (i < 2) {
      val t = Glyphs.loop(tick, 0.03, i * 0.5 + id * 0.27)
      val ang = hash2(id + 3, i + (tick + id * 5) / 33) * 3.1416f
      glint(sb, sx + Math.cos(ang).toFloat * R * 0.8f, sy + Math.sin(ang).toFloat * R * 0.8f * q - t * 26f * ds,
        (3.4f * (1f - t) + 0.6f) * ds, 1f, 0.9f, 0.6f, (1f - t) * a)
      i += 1
    }
    drawChargeCrackle(sx, sy, R, 0.62f, 0.42f, 1f, a, sb, phase, proj.chargeLevel)
  }

  /** Gravity Lock (retired): a dense dark ball, lit violet at its rim, with rubble orbiting it and a
    * ring of bent light round it. */
  private[projectiles] def drawGravityBall(proj: Projectile, sx: Float, sy: Float, sb: ShapeBatch, tick: Int): Unit = {
    val phase = (tick + proj.id * 37) * 0.3
    computeAllDynamics(proj, 0.4f, 0.25f, 0.8f, phase)
    val a = dynAlpha
    val ds = Math.min(dynScale, 1.4f)
    val R = 13f * ds
    sb.fillOvalSoft(sx, sy, R * 2.2f * dynGlow, R * 1.8f * dynGlow, 0.45f, 0.25f, 0.9f, 0.28f * a, 0f, 9)
    sb.fillOval(sx, sy + R * 1.2f, R * 1.3f, R * 0.4f, 0f, 0f, 0f, 0.3f * a, 9)
    // The far half of its rubble, behind it
    var pass = 0
    while (pass < 2) {
      if (pass == 1) {
        ring(sx, sy, R, R, 14)
        inkOut(sb, sx, sy, 14, 2.6f, 0.04f, 0.01f, 0.08f, 0.95f * a)
        sb.fillFanShaded(sx + KEY_LIGHT_X * R * 0.35f, sy + KEY_LIGHT_Y * R * 0.35f, _gx, _gy, 14, 0.5f,
          0.34f, 0.2f, 0.6f, a, 0.12f, 0.05f, 0.26f, a, 0.48f, 0.3f, 0.95f, a)
        sb.fillOval(sx + KEY_LIGHT_X * R * 0.42f, sy + KEY_LIGHT_Y * R * 0.48f, R * 0.26f, R * 0.15f, 1f, 1f, 1f, 0.7f * a, 8)
      }
      var d = 0
      while (d < 6) {
        val ang = phase * 1.6 + d * 1.0472
        val sn = Math.sin(ang).toFloat
        if ((sn > 0f) == (pass == 1)) {
          val x = sx + Math.cos(ang).toFloat * R * 1.9f; val y = sy + sn * R * 0.6f
          val s = (2.6f + (d % 3) * 0.8f) * ds
          sb.fillOval(x, y, s + 1.3f, s * 0.85f + 1.3f, 0.06f, 0.03f, 0.1f, 0.9f * a, 6)
          sb.fillOval(x, y, s, s * 0.85f, 0.55f, 0.46f, 0.7f, a, 6)
        }
        d += 1
      }
      pass += 1
    }
    drawChargeCrackle(sx, sy, R * 1.7f, 0.4f, 0.25f, 0.8f, a, sb, phase, proj.chargeLevel)
  }

  // ═══════════════════════════════════════════════════════════════
  //  THE HACKER'S AND THE GLITCHER'S DATA
  // ═══════════════════════════════════════════════════════════════

  // The pixel arrow, as runs of pixels a row: (across, from along, to along), the tip at along 3
  private val ARROW_RUNS = Array(-3f, 0f, 0f, -2f, 0f, 1f, -1f, -4f, 2f, 0f, -4f, 3f, 1f, -4f, 2f, 2f, 0f, 1f, 3f, 0f, 0f)
  // Its lit pixels: the spine, from along to along, on row 0
  final val DATA_HACKER = 0
  final val DATA_GLITCH = 1

  private[projectiles] def dataBolt(kind: Int): Renderer =
    (proj, sx, sy, sb, tick) => drawDataBolt(proj, sx, sy, sb, tick, kind)

  /** Lay the arrow's run `i` out as a quad turned with (fxx, fyy) about (x, y), `step` a pixel,
    * fattened by `grow` all round, into _polyXs4/_polyYs4. */
  private def runQuad(i: Int, x: Float, y: Float, fxx: Float, fyy: Float, step: Float, grow: Float, shift: Float): Unit = {
    val ac = ARROW_RUNS(i * 3); val a0 = ARROW_RUNS(i * 3 + 1) + shift; val a1 = ARROW_RUNS(i * 3 + 2) + shift
    val l0 = (a0 - 0.5f) * step - grow; val l1 = (a1 + 0.5f) * step + grow
    val c0 = (ac - 0.5f) * step - grow; val c1 = (ac + 0.5f) * step + grow
    // local (along, across) -> screen: along (fxx, fyy), across (-fyy, fxx)
    _polyXs4(0) = x + fxx * l0 - fyy * c0; _polyYs4(0) = y + fyy * l0 + fxx * c0
    _polyXs4(1) = x + fxx * l1 - fyy * c0; _polyYs4(1) = y + fyy * l1 + fxx * c0
    _polyXs4(2) = x + fxx * l1 - fyy * c1; _polyYs4(2) = y + fyy * l1 + fxx * c1
    _polyXs4(3) = x + fxx * l0 - fyy * c1; _polyYs4(3) = y + fyy * l0 + fxx * c1
  }

  /**
   * The Hacker's data bolt: a pixel arrow pointing the way it flies, a chunky triangle of a head on a
   * shaft, its edge a staircase of pixels, inked as one in a terminal's dark green, its spine lit, a bright
   * pixel on its point; behind it a stream of bits blinking on and off as they fall behind. Its tip is on
   * the hitbox. The Glitcher's (`DATA_GLITCH`) is the same arrow coming apart: a magenta copy and a cyan
   * one pulling away either side of a pale one, a row of it torn sideways now and then, and dead pixels
   * left behind. They were a pixel cross (a five-pixel head read as a plus at the size it is seen).
   */
  private def drawDataBolt(proj: Projectile, sx: Float, sy: Float, sb: ShapeBatch, tick: Int, kind: Int): Unit = {
    val phase = (tick + proj.id * 31) * 0.4
    val glitch = kind == DATA_GLITCH
    val mainR = if (glitch) 0.96f else 0.16f
    val mainG = if (glitch) 0.9f else 0.96f
    val mainB = if (glitch) 1f else 0.38f
    computeAllDynamics(proj, mainR, mainG, mainB, phase)
    val a = dynAlpha
    val ds = Math.min(dynScale, 1.3f)
    screenDir(proj)
    val fxx = _sdx; val fyy = _sdy
    val step = 3.9f * ds
    val id = proj.id
    val inkR = if (glitch) 0.16f else 0.02f; val inkG = if (glitch) 0.02f else 0.16f; val inkB = if (glitch) 0.22f else 0.07f
    // The arrow's middle sits a pixel and a half behind its tip, which is on the hitbox
    val x = sx - fxx * step * 3f; val y = sy - fyy * step * 3f
    val nRuns = ARROW_RUNS.length / 3
    val qx = -fyy; val qy = fxx

    // Bits streaming behind it, blinking
    var t = 0
    while (t < 6) {
      val back = (5.2f + t * 1.5f) * step
      val lane = if ((t & 1) == 0) -1f else 1f
      val on = hash2(id + t * 13, (tick + id) / 4) > -0.35f
      if (on) {
        val bx = x - fxx * back + qx * lane * step * 0.9f; val by = y - fyy * back + qy * lane * step * 0.9f
        val h = step * (0.62f - t * 0.05f)
        val fa = (1f - t / 6.5f) * a
        sb.fillRect(bx - h - 1.2f, by - h - 1.2f, 2f * h + 2.4f, 2f * h + 2.4f, inkR, inkG, inkB, 0.9f * fa)
        if (glitch) {
          val c = (t + (tick + id) / 5) % 3
          sb.fillRect(bx - h, by - h, 2f * h, 2f * h, if (c == 0) 1f else if (c == 1) 0.25f else 0.96f,
            if (c == 0) 0.24f else if (c == 1) 0.95f else 0.9f, if (c == 0) 0.86f else 1f, fa)
        } else sb.fillRect(bx - h, by - h, 2f * h, 2f * h, mainR, mainG, mainB, fa)
      }
      t += 1
    }

    // A row torn sideways for a few ticks at a time
    val torn = if (glitch) ((tick / 3 + id) % 5) - 1 else ((tick / 4 + id) % 11) - 3
    @inline def shiftOf(i: Int): Float = if (Math.round(ARROW_RUNS(i * 3)) == torn) (if (glitch) 1f else 0.5f) else 0f

    // The ink, as one silhouette
    var i = 0
    while (i < nRuns) {
      runQuad(i, x, y, fxx, fyy, step, 1.5f, shiftOf(i))
      sb.fillPolygon(_polyXs4, _polyYs4, 4, inkR, inkG, inkB, 0.95f * a)
      i += 1
    }
    if (glitch) {
      // Magenta and cyan pulling apart either side of it
      val sp = (1.6f + 1.2f * Math.abs(hash2(id + 7, tick / 3))) * ds
      var c = 0
      while (c < 2) {
        val o = if (c == 0) -sp else sp
        i = 0
        while (i < nRuns) {
          runQuad(i, x + o, y - o * 0.4f, fxx, fyy, step, 0f, shiftOf(i))
          if (c == 0) sb.fillPolygon(_polyXs4, _polyYs4, 4, 1f, 0.2f, 0.82f, 0.9f * a)
          else sb.fillPolygon(_polyXs4, _polyYs4, 4, 0.2f, 0.92f, 1f, 0.9f * a)
          i += 1
        }
        c += 1
      }
    }
    // Its body (the Glitcher's a little smaller, so the two colours show at its edges)
    i = 0
    while (i < nRuns) {
      runQuad(i, x, y, fxx, fyy, step, if (glitch) -0.6f else 0f, shiftOf(i))
      sb.fillPolygon(_polyXs4, _polyYs4, 4, mainR, mainG, mainB, a)
      i += 1
    }
    // Its spine lit, and the pixel on its point bright
    val lr = mix(mainR, 1f, 0.6f); val lg = mix(mainG, 1f, 0.6f); val lb = mix(mainB, 1f, 0.6f)
    val s0 = shiftOf(3)
    val l0 = (-4f + s0 - 0.5f) * step + step * 0.25f; val l1 = (2f + s0 + 0.5f) * step
    val c0 = -0.32f * step; val c1 = -0.02f * step
    quad(sb, x + fxx * l0 - fyy * c0, y + fyy * l0 + fxx * c0, x + fxx * l1 - fyy * c0, y + fyy * l1 + fxx * c0,
      x + fxx * l1 - fyy * c1, y + fyy * l1 + fxx * c1, x + fxx * l0 - fyy * c1, y + fyy * l0 + fxx * c1, lr, lg, lb, a)
    val px = x + fxx * (3f + s0) * step; val py = y + fyy * (3f + s0) * step
    val hp = step * 0.4f
    quad(sb, px - fxx * hp + fyy * hp, py - fyy * hp - fxx * hp, px + fxx * hp + fyy * hp, py + fyy * hp - fxx * hp,
      px + fxx * hp - fyy * hp, py + fyy * hp + fxx * hp, px - fxx * hp - fyy * hp, py - fyy * hp + fxx * hp, 1f, 1f, 1f, a)
    if (glitch && ((tick / 2 + id) & 7) == 0) {
      // A dead pixel in it for a moment
      val dx = x + fxx * step * 0f + qx * step; val dy = y + fyy * step * 0f + qy * step
      sb.fillRect(dx - step * 0.5f, dy - step * 0.5f, step, step, 0.05f, 0.02f, 0.08f, a)
    }
    drawChargeCrackle(sx, sy, 14f * ds, mainR, mainG, mainB, a, sb, phase, proj.chargeLevel)
  }

  /**
   * The Hacker's virus: a germ, round and wobbling, spikes with knobs on turning round it, glossy red,
   * inked, scowling (white eyes under angry brows, a jagged grin) whichever way it flies, and shedding
   * corrupted pixels behind it. It was a pixel cluster that read as a red snowflake.
   */
  private[projectiles] def drawVirus(proj: Projectile, sx: Float, sy: Float, sb: ShapeBatch, tick: Int): Unit = {
    val phase = (tick + proj.id * 31) * 0.4
    computeAllDynamics(proj, 0.95f, 0.22f, 0.3f, phase)
    val a = dynAlpha
    val ds = Math.min(dynScale, 1.3f)
    screenDir(proj)
    val ndx = _sdx; val ndy = _sdy
    val id = proj.id
    val R = 10f * ds
    val wob = 1f + 0.07f * Math.sin(phase * 1.3).toFloat
    val rx = R * wob; val ry = R / wob
    val ir = 0.24f; val ig = 0.02f; val ib = 0.08f
    val rot = tick * 0.06f + id

    // Pixels shed behind it, flickering
    var t = 0
    while (t < 2) {
      val life = Glyphs.loop(tick, 0.06, t * 0.5 + id * 0.19)
      val lat = hash2(id + 3, t + (tick + id * 3) / 17) * R * 1.1f
      val back = R * 1.1f + life * R * 2.6f
      val bx = sx - ndx * back - ndy * lat; val by = sy - ndy * back + ndx * lat
      val h = (2.6f * (1f - life) + 1f) * ds
      sb.fillRect(bx - h, by - h, 2f * h, 2f * h, if ((t & 1) == 0) 0.7f else 0.2f, if ((t & 1) == 0) 0.08f else 0.85f,
        if ((t & 1) == 0) 0.16f else 0.4f, (1f - life) * a)
      t += 1
    }
    // Its spikes: dark stalks with knobs on their ends, under its body
    var k = 0
    while (k < 5) {
      val ang = rot + k * 1.2566f
      val c = Math.cos(ang).toFloat; val s = Math.sin(ang).toFloat
      val x1 = sx + c * (rx + 6f * ds); val y1 = sy + s * (ry + 6f * ds)
      sb.strokeLine(sx + c * rx * 0.8f, sy + s * ry * 0.8f, x1, y1, 3.4f * ds, ir, ig, ib, 0.95f * a)
      sb.fillOval(x1, y1, 3.9f * ds, 3.9f * ds, ir, ig, ib, 0.95f * a, 5)
      k += 1
    }
    // Its body, over the stalks' roots
    Glyphs.lumpPts(sx, sy, rx, ry, 10, rot * 0.3f, id, 0.05f, 0.5f, phase)
    inkOut(sb, sx, sy, 10, 2.6f, ir, ig, ib, 0.95f * a)
    sb.fillFan(sx, sy, _gx, _gy, 10, 0.8f, 0.12f, 0.24f, a)
    // Its lit side: the same outline drawn in toward the light, a tone up
    val lx = sx + KEY_LIGHT_X * rx * 0.22f; val ly = sy + KEY_LIGHT_Y * ry * 0.22f
    var i = 0
    while (i < 10) { _gx(i) = lx + (_gx(i) - sx) * 0.72f; _gy(i) = ly + (_gy(i) - sy) * 0.72f; i += 1 }
    sb.fillFan(lx, ly, _gx, _gy, 10, 0.97f, 0.3f, 0.4f, a)
    // Its face: always upright, looking where it flies
    val look = if (ndx < -0.1f) -1f else if (ndx > 0.1f) 1f else 0f
    val ex = R * 0.36f; val ey = sy - R * 0.12f
    var e = 0
    while (e < 2) {
      val side = if (e == 0) -1f else 1f
      val cx = sx + side * ex + look * R * 0.12f
      sb.fillOval(cx, ey, R * 0.27f, R * 0.29f, 1f, 1f, 0.96f, a, 5)
      sb.fillRect(cx + look * R * 0.08f - R * 0.11f, ey - R * 0.06f, R * 0.22f, R * 0.25f, 0.08f, 0.02f, 0.04f, a)
      // An angry brow, down toward the middle
      sb.strokeLine(cx + side * R * 0.3f, ey - R * 0.46f, cx - side * R * 0.2f, ey - R * 0.22f, 2.6f * ds, ir, ig, ib, a)
      e += 1
    }
    // A jagged grin
    val my = sy + R * 0.38f; val mx = sx + look * R * 0.1f
    var j = 0
    while (j < 4) {
      _dx(j) = mx + (-0.4f + j * 0.267f) * R; _dy(j) = my + (if ((j & 1) == 0) 0f else R * 0.14f)
      j += 1
    }
    sb.strokePolyline(_dx, _dy, 4, 2.2f * ds, ir, ig, ib, a)
    drawChargeCrackle(sx, sy, 16f * ds, 0.95f, 0.22f, 0.3f, a, sb, phase, proj.chargeLevel)
  }

  /**
   * The Glitcher's lag spike: a corrupted packet as the wheel a stuck screen spins, eight pixels round a
   * dark one, the lit one going round and the rest fading after it, and stuttering as lag does (it
   * hangs, then jumps on). Magenta, with a cyan ghost of itself split off it, inked.
   */
  private[projectiles] def drawLagSpike(proj: Projectile, sx: Float, sy: Float, sb: ShapeBatch, tick: Int): Unit = {
    val phase = (tick + proj.id * 31) * 0.4
    computeAllDynamics(proj, 1f, 0.3f, 0.85f, phase)
    val a = dynAlpha
    val ds = Math.min(dynScale, 1.3f)
    screenDir(proj)
    val ndx = _sdx; val ndy = _sdy
    val id = proj.id
    // It spins a pixel every two ticks, but hangs for nine ticks in every twenty-four, then jumps on
    val c = tick + id * 5
    val cyc = c % 24
    val spin = (c / 24) * 10 + (if (cyc < 9) 0 else 2 + (cyc - 9) / 2)
    val R = 13.5f * ds
    val h = 2.9f * ds
    val ir = 0.14f; val ig = 0.02f; val ib = 0.2f
    // Torn pixels it leaves behind
    var t = 0
    while (t < 3) {
      val life = Glyphs.loop(tick, 0.05, t / 3.0 + id * 0.23)
      val lat = hash2(id + 7, t + (tick + id) / 20) * R
      val back = R * 1.3f + life * R * 2.4f
      val bx = sx - ndx * back - ndy * lat; val by = sy - ndy * back + ndx * lat
      val s = (2.4f * (1f - life) + 0.9f) * ds
      sb.fillRect(bx - s - 1f, by - s * 0.5f - 1f, 2f * s + 2f, s + 2f, ir, ig, ib, 0.85f * (1f - life) * a)
      sb.fillRect(bx - s, by - s * 0.5f, 2f * s, s, if ((t & 1) == 0) 1f else 0.25f, if ((t & 1) == 0) 0.3f else 0.95f,
        if ((t & 1) == 0) 0.85f else 1f, (1f - life) * a)
      t += 1
    }
    sb.fillOvalSoft(sx, sy, R * 1.7f, R * 1.5f, 1f, 0.3f, 0.85f, 0.3f * a, 0f, 9)
    // The corrupted packet in its middle: a dark pixel with a lit one torn off it
    sb.fillRect(sx - 3f * ds, sy - 3f * ds, 6f * ds, 6f * ds, ir, ig, ib, 0.95f * a)
    sb.fillRect(sx - 1.8f * ds, sy - 1.8f * ds, 3.6f * ds, 3.6f * ds, 1f, 0.42f, 0.9f, a)
    // The wheel: a cyan ghost of it split off, its ink, then its pixels fading after the lit one
    val sp = (1.4f + 1.1f * Math.abs(hash2(id + 9, tick / 3))) * ds
    var pass = 0
    while (pass < 3) {
      var i = 0
      while (i < 8) {
        val age = ((spin - i) % 8 + 8) % 8
        val px = sx + Glyphs.unitC(8, i) * R; val py = sy + Glyphs.unitS(8, i) * R
        val k = 1f - age / 8f
        val hh = h * (0.62f + 0.38f * k)
        (pass: @scala.annotation.switch) match {
          case 0 => sb.fillRect(px + sp - hh, py + sp * 0.5f - hh, 2f * hh, 2f * hh, 0.25f, 0.95f, 1f, 0.7f * k * a)
          case 1 => sb.fillRect(px - hh - 1.3f, py - hh - 1.3f, 2f * hh + 2.6f, 2f * hh + 2.6f, ir, ig, ib, 0.95f * a)
          case _ =>
            val w = if (age == 0) 0.75f else 0f
            sb.fillRect(px - hh, py - hh, 2f * hh, 2f * hh, mix(mix(0.6f, 1f, k), 1f, w), mix(mix(0.22f, 0.3f, k), 1f, w),
              mix(mix(0.84f, 0.88f, k), 1f, w), a)
        }
        i += 1
      }
      pass += 1
    }
    drawChargeCrackle(sx, sy, 16f * ds, 1f, 0.3f, 0.85f, a, sb, phase, proj.chargeLevel)
  }

  // ═══════════════════════════════════════════════════════════════
  //  HOLY LIGHT: THE CLERIC'S, THE INQUISITOR'S, THE PALADIN'S
  // ═══════════════════════════════════════════════════════════════

  final val HOLY_STAR  = 0 // the Cleric's holy bolt: an eight-pointed star under a halo
  final val HOLY_CROSS = 1 // the Inquisitor's: a gold cross with a ruby at its heart
  final val HOLY_SUN   = 2 // the Cleric's smite: a sun, its rays turning
  final val HOLY_WINGS = 3 // the Cleric's divine judgment: an orb of light on angel's wings, haloed
  final val HOLY_LANCE = 4 // the Paladin's judgment: a lance of light on little wings

  private[projectiles] def holyBolt(kind: Int): Renderer =
    (proj, sx, sy, sb, tick) => drawHoly(proj, sx, sy, sb, tick, kind)

  // Holy light's gold: ink, deep, body, pale, white-hot
  private final val HIR = 0.4f; private final val HIG = 0.22f; private final val HIB = 0.03f

  /** A tail of holy light behind (x, y): gold round pale gold round white, inked, one teardrop each. */
  private def lightTail(sb: ShapeBatch, x: Float, y: Float, r: Float, tdx: Float, tdy: Float, len: Float,
                        phase: Double, a: Float, core: Boolean = true): Unit = {
    tear(sb, x, y, r + 1.6f, tdx, tdy, len + 2f, len, 0f, phase, false, HIR, HIG, HIB, 0.92f * a)
    tear(sb, x, y, r, tdx, tdy, len, len, 0f, phase, false, 1f, 0.8f, 0.22f, a)
    tear(sb, x, y, r * 0.6f, tdx, tdy, len * 0.66f, len, 0f, phase, false, 1f, 0.94f, 0.6f, a)
    if (core) tear(sb, x, y, r * 0.3f, tdx, tdy, len * 0.36f, len, 0f, phase, false, 1f, 1f, 0.92f, a)
  }

  /** Glints of holy light shed behind, small four-pointed stars going out. */
  private def holyGlints(sb: ShapeBatch, sx: Float, sy: Float, tdx: Float, tdy: Float, ds: Float, id: Int,
                         tick: Int, n: Int, back0: Float, a: Float): Unit = {
    var i = 0
    while (i < n) {
      val t = Glyphs.loop(tick, 0.05, i.toDouble / n + id * 0.13)
      val lat = hash2(id + 5, i) * 12f * ds
      val back = back0 + t * 40f * ds
      glint(sb, sx + tdx * back - tdy * lat, sy + tdy * back + tdx * lat - t * 6f * ds, (4.6f * (1f - t) + 0.8f) * ds,
        1f, 0.95f, 0.62f, (1f - t) * a)
      i += 1
    }
  }

  /** A halo floating over (x, y): an inked ring of gold, lit along its far side. */
  private def halo(sb: ShapeBatch, x: Float, y: Float, rx: Float, ry: Float, a: Float, lit: Boolean = true): Unit = {
    sb.strokeOval(x, y, rx, ry, 4.6f, HIR, HIG, HIB, 0.92f * a, 16)
    sb.strokeOval(x, y, rx, ry, 2.2f, 1f, 0.88f, 0.4f, a, 16)
    if (lit) sb.strokeArc(x, y, rx, ry, 3.6f, 2.2f, 1.1f, 1f, 1f, 0.86f, a, 6)
  }

  // An angel's wing as four feathers fanned from its root: (angle off straight out, length, half-width)
  private val FEATHERS = Array(-1.0f, 21f, 4.6f, -0.52f, 18f, 4.3f, -0.06f, 12.5f, 3.8f)

  /** One wing of `side` (1 right, -1 left) from its root (x, y), the feathers' angles opened by `open`,
    * `k` units a unit. Pass 0 its ink, 1 its feathers (white, cream toward the root), 2 its lit top. */
  private def wing(sb: ShapeBatch, x: Float, y: Float, side: Float, open: Float, k: Float, pass: Int, a: Float): Unit = {
    var f = 0
    while (f < 3) {
      val ang = FEATHERS(f * 3) * open
      val len = FEATHERS(f * 3 + 1) * k; val hw = FEATHERS(f * 3 + 2) * k
      val c = Math.cos(ang).toFloat * side; val s = Math.sin(ang).toFloat
      val mx = x + c * len * 0.5f; val my = y + s * len * 0.5f
      val grow = if (pass == 0) 1.5f else 0f
      // An ellipse along the feather, as seven points
      var i = 0
      while (i < 7) {
        val ux = Glyphs.unitC(7, i); val uy = Glyphs.unitS(7, i)
        val ax = ux * (len * 0.5f + grow); val ay = uy * (hw + grow)
        _gx(i) = mx + c * ax - s * ay; _gy(i) = my + s * ax + c * ay
        i += 1
      }
      (pass: @scala.annotation.switch) match {
        case 0 => sb.fillPolygon(_gx, _gy, 7, HIR, HIG, HIB, 0.92f * a)
        case _ =>
          val w = 0.12f + f * 0.14f
          sb.fillPolygon(_gx, _gy, 7, 1f, mix(1f, 0.9f, w), mix(1f, 0.66f, w), a)
      }
      f += 1
    }
  }

  /**
   * Holy light, five ways, each its thrower's (`kind`):
   *  - the Cleric's holy bolt (`HOLY_STAR`): an eight-pointed star of gold under a halo, faceted so it
   *    glints as it rocks, a white-hot heart, a tail of its light;
   *  - the Inquisitor's (`HOLY_CROSS`): a gold cross, upright and rocking, a ruby at its heart, rays of
   *    light between its arms;
   *  - the Cleric's smite (`HOLY_SUN`): a sun, a disc of white-hot gold in twelve rays turning, long and
   *    short by turns;
   *  - the Cleric's divine judgment (`HOLY_WINGS`): an orb of light carried on two angel's wings beating,
   *    a halo over it;
   *  - the Paladin's judgment (`HOLY_LANCE`): a lance of light, its point on the hitbox, little wings
   *    swept back off its guard like his helm's.
   * All five were one star with a halo, the same for three characters and five attacks.
   */
  private def drawHoly(proj: Projectile, sx: Float, sy: Float, sb: ShapeBatch, tick: Int, kind: Int): Unit = {
    val phase = (tick + proj.id * 29) * 0.3
    computeAllDynamics(proj, 1f, 0.9f, 0.45f, phase)
    val p = dynAlpha
    val ds = Math.min(dynScale, 1.3f)
    screenDir(proj)
    val ndx = _sdx; val ndy = _sdy
    val id = proj.id
    tailDir(ndx, ndy, 0.12f)
    val tdx = _tdx; val tdy = _tdy
    (kind: @scala.annotation.switch) match {
      case HOLY_CROSS => holyCross(sb, sx, sy, ndx, ndy, tdx, tdy, ds, p, phase, tick, id)
      case HOLY_SUN   => holySun(sb, sx, sy, tdx, tdy, ds, p, phase, tick, id)
      case HOLY_WINGS => holyWings(sb, sx, sy, tdx, tdy, ds, p, phase, tick, id)
      case HOLY_LANCE => holyLance(sb, sx, sy, ndx, ndy, tdx, tdy, ds, p, phase, tick, id)
      case _          => holyStar(sb, sx, sy, tdx, tdy, ds, p, phase, tick, id)
    }
    drawChargeCrackle(sx, sy, 22f * ds, 1f, 0.9f, 0.45f, p, sb, phase, proj.chargeLevel)
  }

  private def holyStar(sb: ShapeBatch, sx: Float, sy: Float, tdx: Float, tdy: Float, ds: Float, p: Float,
                       phase: Double, tick: Int, id: Int): Unit = {
    holyGlints(sb, sx, sy, tdx, tdy, ds, id, tick, 3, 20f * ds, p)
    lightTail(sb, sx, sy, 9f * ds, tdx, tdy, 48f * ds * dynTrail, phase, p)
    // The star: four long points and four short between them, rocking
    val rock = Math.sin(phase * 0.8).toFloat * 0.2f
    val beat = (1f + 0.05f * Math.sin(phase * 2.2).toFloat) * ds
    var i = 0
    while (i < 16) {
      val ang = rock + i * 0.3927f - 1.5708f
      val rad = (if ((i & 1) == 1) 8.4f else if ((i & 3) == 0) 22.5f else 15f) * beat
      _gx(i) = sx + Math.cos(ang).toFloat * rad; _gy(i) = sy + Math.sin(ang).toFloat * rad
      i += 1
    }
    inkOut(sb, sx, sy, 16, 2.8f, HIR, HIG, HIB, 0.95f * p)
    sb.fillFanShaded(sx + KEY_LIGHT_X * 3f * ds, sy + KEY_LIGHT_Y * 3f * ds, _gx, _gy, 16, 0.45f,
      1f, 1f, 0.9f, p, 1f, 0.86f, 0.36f, p, 1f, 0.66f, 0.14f, p)
    // Facets: each point's half away from the light a step deeper
    i = 0
    while (i < 16) {
      if ((i & 1) == 0) {
        val j = (i + 1) & 15
        _polyXs3(0) = sx; _polyYs3(0) = sy; _polyXs3(1) = _gx(i); _polyYs3(1) = _gy(i); _polyXs3(2) = _gx(j); _polyYs3(2) = _gy(j)
        sb.fillPolygon(_polyXs3, _polyYs3, 3, 0.9f, 0.5f, 0.06f, 0.75f * p)
      }
      i += 1
    }
    sb.fillOval(sx, sy, 6f * ds, 5.6f * ds, 1f, 1f, 0.96f, p, 10)
    glint(sb, sx - 2f * ds, sy - 2f * ds, (9f + 3.5f * Math.sin(phase * 1.7).toFloat) * ds, 1f, 1f, 1f, 0.95f * p)
    val hy = sy - 28f * ds + Math.sin(phase * 1.3).toFloat * 1.6f * ds
    halo(sb, sx, hy, 12f * ds, 4f * ds, p)
  }

  private def holyCross(sb: ShapeBatch, sx: Float, sy: Float, ndx: Float, ndy: Float, tdx: Float, tdy: Float,
                        ds: Float, p: Float, phase: Double, tick: Int, id: Int): Unit = {
    holyGlints(sb, sx, sy, tdx, tdy, ds, id, tick, 3, 22f * ds, p)
    lightTail(sb, sx, sy, 8f * ds, tdx, tdy, 44f * ds * dynTrail, phase, p)
    sb.fillOvalSoft(sx, sy, 22f * ds, 22f * ds, 1f, 0.92f, 0.55f, 0.4f * p, 0f, 9)
    // Upright, rocking a little; leaning a touch the way it flies
    val rot = Math.sin(phase * 0.9).toFloat * 0.14f + ndx * 0.12f
    val c = Math.cos(rot).toFloat; val s = Math.sin(rot).toFloat
    val k = ds
    // Its arms in its own frame (x across, y down), its middle on the hitbox: the upright, then the bar
    @inline def X(lx: Float, ly: Float): Float = sx + (lx * c - ly * s) * k
    @inline def Y(lx: Float, ly: Float): Float = sy + (lx * s + ly * c) * k
    // Rays of light between its arms, flickering
    var i = 0
    while (i < 4) {
      val ang = rot + 0.785f + i * 1.5708f
      val len = (17f + 4f * Math.sin(phase * 2.1 + i * 1.7).toFloat) * k
      val ca = Math.cos(ang).toFloat; val sa = Math.sin(ang).toFloat
      _polyXs3(0) = sx + ca * len; _polyYs3(0) = sy + sa * len
      _polyXs3(1) = sx - sa * 2.6f * k; _polyYs3(1) = sy + ca * 2.6f * k
      _polyXs3(2) = sx + sa * 2.6f * k; _polyYs3(2) = sy - ca * 2.6f * k
      sb.fillPolygon(_polyXs3, _polyYs3, 3, 1f, 0.95f, 0.66f, 0.85f * p)
      i += 1
    }
    var pass = 0
    while (pass < 3) {
      val g = if (pass == 0) 2.6f else if (pass == 2) -1.3f else 0f
      val ox = if (pass == 2) -0.8f else 0f; val oy = if (pass == 2) -0.8f else 0f
      // The upright: 7 across, from 15 up to 21 down; the bar: 23 across, 7 deep, 5 up from the middle
      val u0x = -3.5f - g + ox; val u1x = 3.5f + g + ox; val u0y = -15f - g + oy; val u1y = 21f + g + oy
      val b0x = -11.5f - g + ox; val b1x = 11.5f + g + ox; val b0y = -8.5f - g + oy; val b1y = -1.5f + g + oy
      val r = if (pass == 0) HIR else 1f
      val gg = if (pass == 0) HIG else if (pass == 1) 0.78f else 0.95f
      val b = if (pass == 0) HIB else if (pass == 1) 0.22f else 0.66f
      val aa = if (pass == 0) 0.95f * p else p
      if (pass == 2) {
        // The lit face is narrower: its upper-left half
        quad(sb, X(u0x, u0y), Y(u0x, u0y), X(0.2f, u0y), Y(0.2f, u0y), X(0.2f, u1y - 2f), Y(0.2f, u1y - 2f), X(u0x, u1y - 2f), Y(u0x, u1y - 2f), r, gg, b, aa)
        quad(sb, X(b0x, b0y), Y(b0x, b0y), X(b1x - 2f, b0y), Y(b1x - 2f, b0y), X(b1x - 2f, -5f), Y(b1x - 2f, -5f), X(b0x, -5f), Y(b0x, -5f), r, gg, b, aa)
      } else {
        quad(sb, X(u0x, u0y), Y(u0x, u0y), X(u1x, u0y), Y(u1x, u0y), X(u1x, u1y), Y(u1x, u1y), X(u0x, u1y), Y(u0x, u1y), r, gg, b, aa)
        quad(sb, X(b0x, b0y), Y(b0x, b0y), X(b1x, b0y), Y(b1x, b0y), X(b1x, b1y), Y(b1x, b1y), X(b0x, b1y), Y(b0x, b1y), r, gg, b, aa)
      }
      pass += 1
    }
    // A ruby where its arms cross
    val gx0 = X(0f, -5f); val gy0 = Y(0f, -5f)
    sb.fillOval(gx0, gy0, 4f * k, 4f * k, HIR * 0.6f, 0.02f, 0.04f, p, 8)
    sb.fillOval(gx0, gy0, 2.8f * k, 2.8f * k, 0.88f, 0.1f, 0.18f, p, 8)
    sb.fillOval(gx0 - 0.9f * k, gy0 - 1f * k, 1f * k, 0.8f * k, 1f, 0.8f, 0.82f, p, 6)
    glint(sb, X(-3f, -14f), Y(-3f, -14f), (5f + 2.5f * Math.sin(phase * 1.9).toFloat) * k, 1f, 1f, 1f, 0.9f * p)
  }

  private def holySun(sb: ShapeBatch, sx: Float, sy: Float, tdx: Float, tdy: Float, ds: Float, p: Float,
                      phase: Double, tick: Int, id: Int): Unit = {
    holyGlints(sb, sx, sy, tdx, tdy, ds, id, tick, 3, 24f * ds, p)
    lightTail(sb, sx, sy, 11f * ds, tdx, tdy, 50f * ds * dynTrail, phase, p)
    val spin = (tick + id * 7) * 0.05f
    val beat = (1f + 0.06f * Math.sin(phase * 2.4).toFloat) * ds
    var i = 0
    while (i < 24) {
      val ang = spin + i * 0.2618f
      val rad = (if ((i & 1) == 1) 11.5f else if ((i & 3) == 0) 24f else 18f) * beat
      _gx(i) = sx + Math.cos(ang).toFloat * rad; _gy(i) = sy + Math.sin(ang).toFloat * rad
      i += 1
    }
    inkOut(sb, sx, sy, 24, 2.6f, HIR, HIG, HIB, 0.95f * p)
    sb.fillFanShaded(sx, sy, _gx, _gy, 24, 0.5f, 1f, 0.96f, 0.7f, p, 1f, 0.78f, 0.22f, p, 1f, 0.56f, 0.08f, p)
    // The disc: an inked ring of deep gold round white-hot gold, lit up toward the light
    ring(sx, sy, 12.5f * beat, 12.5f * beat, 16)
    sb.fillFan(sx, sy, _gx, _gy, 16, 0.92f, 0.5f, 0.06f, p)
    ring(sx, sy, 10.5f * beat, 10.5f * beat, 16)
    sb.fillFanShaded(sx + KEY_LIGHT_X * 3.5f * ds, sy + KEY_LIGHT_Y * 3.5f * ds, _gx, _gy, 16, 0.55f,
      1f, 1f, 0.94f, p, 1f, 0.93f, 0.55f, p, 1f, 0.8f, 0.26f, p)
    glint(sb, sx - 3f * ds, sy - 3.5f * ds, (6.5f + 2.5f * Math.sin(phase * 1.6).toFloat) * ds, 1f, 1f, 1f, 0.9f * p)
  }

  private def holyWings(sb: ShapeBatch, sx: Float, sy: Float, tdx: Float, tdy: Float, ds: Float, p: Float,
                        phase: Double, tick: Int, id: Int): Unit = {
    holyGlints(sb, sx, sy, tdx, tdy, ds, id, tick, 2, 22f * ds, p)
    lightTail(sb, sx, sy, 10f * ds, tdx, tdy, 46f * ds * dynTrail, phase, p, core = false)
    // Its wings beating: open wide on the downstroke, folded up toward the top of it
    val beat = Math.sin((tick + id * 11) * 0.38).toFloat
    val open = 1f + 0.32f * beat
    val wy = sy - 2f * ds + beat * 1.5f * ds
    val R = 11.5f * ds
    var pass = 0
    while (pass < 2) {
      wing(sb, sx + R * 0.7f, wy, 1f, open, ds, pass, p)
      wing(sb, sx - R * 0.7f, wy, -1f, open, ds, pass, p)
      pass += 1
    }
    // The orb, over their roots
    ring(sx, sy, R, R, 16)
    inkOut(sb, sx, sy, 16, 2.8f, HIR, HIG, HIB, 0.95f * p)
    sb.fillFanShaded(sx + KEY_LIGHT_X * R * 0.35f, sy + KEY_LIGHT_Y * R * 0.35f, _gx, _gy, 16, 0.5f,
      1f, 1f, 0.96f, p, 1f, 0.9f, 0.5f, p, 1f, 0.68f, 0.16f, p)
    sb.fillOval(sx + KEY_LIGHT_X * R * 0.42f, sy + KEY_LIGHT_Y * R * 0.5f, R * 0.28f, R * 0.16f, 1f, 1f, 1f, 0.95f * p, 8)
    glint(sb, sx + R * 0.25f, sy + R * 0.2f, (5f + 2f * Math.sin(phase * 1.8).toFloat) * ds, 1f, 1f, 1f, 0.8f * p)
    val hy = sy - R - 9f * ds + Math.sin(phase * 1.3).toFloat * 1.2f * ds
    halo(sb, sx, hy, 10f * ds, 3.4f * ds, p, lit = false)
  }

  // The lance in its own frame (+x its point, on the hitbox): the blade, the guard, the grip
  private val LANCE = Array(1.5f, 0f, -34f, -6f, -34f, 6f)
  private val GUARD = Array(-31.5f, -8f, -35f, -10.2f, -38f, -9.4f, -38f, 9.4f, -35f, 10.2f, -31.5f, 8f)
  private val GRIP = Array(-37f, -2.5f, -49f, -2.5f, -49f, 2.5f, -37f, 2.5f)
  private val LANCE_LIT = Array(0.5f, -0.2f, -32.5f, -5.1f, -32.5f, -1.4f)

  private def holyLance(sb: ShapeBatch, sx: Float, sy: Float, ndx: Float, ndy: Float, tdx: Float, tdy: Float,
                        ds: Float, p: Float, phase: Double, tick: Int, id: Int): Unit = {
    val k = 1.12f * ds
    // Light streaming off it
    holyGlints(sb, sx, sy, tdx, tdy, ds, id, tick, 3, 44f * ds, p)
    fadeLine(sb, sx - ndx * 30f * k, sy - ndy * 30f * k, sx - ndx * 84f * k * dynTrail, sy - ndy * 84f * k * dynTrail, 16f * k,
      1f, 0.9f, 0.5f, 0.8f * p, 3)
    fadeLine(sb, sx - ndx * 30f * k, sy - ndy * 30f * k, sx - ndx * 62f * k * dynTrail, sy - ndy * 62f * k * dynTrail, 6f * k,
      1f, 1f, 0.9f, 0.9f * p, 2)
    sb.fillOvalSoft(sx - ndx * 14f * k, sy - ndy * 14f * k, 30f * k, 20f * k, 1f, 0.92f, 0.55f, 0.4f * p, 0f, 9)
    // Its wings, swept back off the guard
    val beat = Math.sin((tick + id * 11) * 0.45).toFloat * 0.12f
    Glyphs.headingFrame(sx, sy, ndx, ndy, k)
    var pass = 0
    while (pass < 2) {
      var side = -1
      while (side <= 1) {
        var f = 0
        while (f < 2) {
          val ang = (2.55f + f * 0.32f + beat) * side
          val len = if (f == 0) 17f else 12.5f; val hw = if (f == 0) 4f else 3.3f
          val c = Math.cos(ang).toFloat; val s = Math.sin(ang).toFloat
          val rx0 = -35f; val ry0 = 7f * side
          val mx = rx0 + c * len * 0.5f; val my = ry0 + s * len * 0.5f
          val grow = if (pass == 0) 1.4f else 0f
          var i = 0
          while (i < 8) {
            val ux = Glyphs.unitC(8, i) * (len * 0.5f + grow); val uy = Glyphs.unitS(8, i) * (hw + grow)
            val lx = mx + c * ux - s * uy; val ly = my + s * ux + c * uy
            _gx(i) = Glyphs.fx(lx, ly); _gy(i) = Glyphs.fy(lx, ly)
            i += 1
          }
          if (pass == 0) sb.fillPolygon(_gx, _gy, 8, HIR, HIG, HIB, 0.92f * p)
          else sb.fillPolygon(_gx, _gy, 8, 1f, if (f == 0) 1f else 0.95f, if (f == 0) 0.98f else 0.82f, p)
          f += 1
        }
        side += 2
      }
      pass += 1
    }
    // The lance, inked as one, then its gold, its lit edge
    var n = Glyphs.pts(GRIP); sb.strokePolygon(_gx, _gy, n, 3.2f * k, HIR, HIG, HIB, 0.95f * p)
    n = Glyphs.pts(LANCE); sb.strokePolygon(_gx, _gy, n, 3.2f * k, HIR, HIG, HIB, 0.95f * p)
    n = Glyphs.pts(GUARD); sb.strokePolygon(_gx, _gy, n, 3.2f * k, HIR, HIG, HIB, 0.95f * p)
    n = Glyphs.pts(GRIP); sb.fillPolygon(_gx, _gy, n, 0.86f, 0.62f, 0.2f, p)
    n = Glyphs.pts(LANCE); sb.fillPolygon(_gx, _gy, n, 1f, 0.84f, 0.3f, p)
    n = Glyphs.pts(LANCE_LIT); sb.fillPolygon(_gx, _gy, n, 1f, 0.98f, 0.82f, p)
    n = Glyphs.pts(GUARD); sb.fillPolygon(_gx, _gy, n, 1f, 0.74f, 0.2f, p)
    sb.fillOval(Glyphs.fx(-35f, -3.4f), Glyphs.fy(-35f, -3.4f), 2.4f * k, 2.4f * k, 1f, 0.95f, 0.7f, p, 6)
    // A glint running down it to its point
    val t = Glyphs.loop(tick, 0.04, id * 0.37)
    glint(sb, Glyphs.fx(-30f + t * 30f, -1.8f), Glyphs.fy(-30f + t * 30f, -1.8f),
      (3f + 4f * Math.sin(t * Math.PI).toFloat) * k, 1f, 1f, 1f, 0.95f * p)
    glint(sb, sx, sy, (5.5f + 2f * Math.sin(phase * 2.2).toFloat) * k, 1f, 1f, 0.9f, 0.85f * p)
  }

  // ═══════════════════════════════════════════════════════════════
  //  THE ACID BOMB (RETIRED)
  // ═══════════════════════════════════════════════════════════════

  /** Acid Bomb (retired): a glob of acid, inked, glossy, bubbling, dripping, a smear of it behind. */
  private[projectiles] def drawVenomBolt(proj: Projectile, sx: Float, sy: Float, sb: ShapeBatch, tick: Int): Unit = {
    val phase = (tick + proj.id * 37) * 0.35
    computeAllDynamics(proj, 0.4f, 0.9f, 0.18f, phase)
    val a = dynAlpha
    val ds = Math.min(dynScale, 1.4f)
    screenDir(proj)
    val ndx = _sdx; val ndy = _sdy
    tailDir(ndx, ndy, -0.15f)
    val tdx = _tdx; val tdy = _tdy
    val id = proj.id
    val R = 14.5f * ds
    tear(sb, sx, sy, R * 0.86f + 1.6f, tdx, tdy, 20f * ds * dynTrail + 2f, 20f * ds, 1.5f * ds, phase, false,
      0.06f, 0.2f, 0.03f, 0.8f * a)
    tear(sb, sx, sy, R * 0.86f, tdx, tdy, 20f * ds * dynTrail, 20f * ds, 1.5f * ds, phase, false, 0.4f, 0.86f, 0.18f, 0.85f * a)
    // Drips hanging off it and falling
    var i = 0
    while (i < 2) {
      val t = Glyphs.loop(tick, 0.05, i * 0.5 + id * 0.21)
      val x = sx + tdx * R * (0.4f + i * 0.5f); val y = sy + R * 0.7f + t * t * 16f * ds
      val s = (2.6f * (1f - t * 0.4f)) * ds
      sb.fillOval(x, y, s + 1.2f, s * 1.3f + 1.2f, 0.06f, 0.2f, 0.03f, 0.9f * (1f - t) * a, 6)
      sb.fillOval(x, y, s, s * 1.3f, 0.5f, 0.95f, 0.25f, (1f - t) * a, 6)
      i += 1
    }
    Glyphs.lumpPts(sx, sy, R, R * 0.88f, 14, 0f, id, 0.07f, 0.6f, phase)
    inkOut(sb, sx, sy, 14, 2.6f, 0.06f, 0.2f, 0.03f, 0.95f * a)
    sb.fillFanShaded(sx + KEY_LIGHT_X * R * 0.35f, sy + KEY_LIGHT_Y * R * 0.35f, _gx, _gy, 14, 0.5f,
      0.78f, 1f, 0.5f, a, 0.42f, 0.88f, 0.16f, a, 0.18f, 0.55f, 0.06f, a)
    // Bubbles rising in it and popping
    i = 0
    while (i < 3) {
      val t = Glyphs.loop(tick, 0.06, i / 3.0 + id * 0.17)
      val bx = sx + hash2(id + 9, i) * R * 0.5f; val by = sy + R * 0.4f - t * R * 1.1f
      val s = (1.4f + 1.4f * (i % 2)) * ds * (if (t > 0.85f) (1f - t) * 6.6f else 1f)
      if (s > 0.3f) {
        sb.fillOval(bx, by, s + 0.9f, s + 0.9f, 0.06f, 0.2f, 0.03f, 0.8f * a, 6)
        sb.fillOval(bx, by, s, s, 0.7f, 1f, 0.45f, a, 6)
      }
      i += 1
    }
    sb.fillOval(sx + KEY_LIGHT_X * R * 0.42f, sy + KEY_LIGHT_Y * R * 0.48f, R * 0.26f, R * 0.14f, 1f, 1f, 1f, 0.9f * a, 8)
    drawChargeCrackle(sx, sy, R * 1.5f, 0.4f, 0.9f, 0.18f, a, sb, phase, proj.chargeLevel)
  }
}
