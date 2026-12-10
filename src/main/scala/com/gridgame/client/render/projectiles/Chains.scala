package com.gridgame.client.render.projectiles

import com.gridgame.common.model.Projectile
import com.gridgame.client.gl.ShapeBatch
import GLProjectileRenderers.Renderer
import ProjectileKit._
import Silhouettes._
import Tethers._
import Glyphs._

/** Thrown restraints (chainProj), each its thrower's: a pull on a rope or a chain back to the thrower's
  * hand — the Pirate's grappling hook, the Gladiator's lasso, the Puppeteer's strings, the Chef's meat
  * hook — and what flies free: the Warden's manacle and padlock, the Inquisitor's cross on its chain and his
  * irons, the Sentinel's lock of hexagons, the Puppeteer's puppet and her marionette's cross. */
private[render] object Chains {
  final val CHN_ROPE = 0     // a grappling hook on a rope (the Pirate's)
  final val CHN_SHACKLE = 1  // the Warden's manacle, tumbling, trailing its chain
  final val CHN_LOCK = 2     // the Warden's padlock in a ring of links
  final val CHN_HOOK = 3     // the Chef's meat hook, on a chain
  final val CHN_LASSO = 4    // the Gladiator's lasso
  final val CHN_STRING = 5   // the Puppeteer's strings
  final val CHN_CROSS = 6    // the Inquisitor's chain bolt: his gold cross on its chain, crackling
  final val CHN_IRONS = 7    // the Inquisitor's shackles: two irons on a chain, whirling
  final val CHN_HEX = 8      // the Sentinel's lockdown: hexagons of his shield's light round a lock
  final val CHN_PUPPET = 9   // the Puppeteer's wooden soldier, flung on its strings
  final val CHN_CONTROL = 10 // the Puppeteer's marionette: her control cross, strings dangling

  /**
   * Thrown restraint, drawn as the object that hits rather than a line out ahead of it.
   *
   *  - CHN_ROPE, CHN_LASSO, CHN_STRING, CHN_HOOK: pulls, tied back to the hand that threw them (see
   *    Tethers) and as solid at the end of their reach as anywhere, since what they do there is be
   *    reeled back in: a grappling hook, a lasso's open loop, three puppet strings ending in finger
   *    rings, a butcher's hook on a chain.
   *  - The rest fly free and burn out at the end of their reach as a shot does (`restraint`).
   *
   * The old tether ran out AHEAD of the hitbox to a hook and began at a round "cleat", so
   * it read as a line with a ball on one end and a hook on the other, arriving early.
   */
  private[projectiles] def chainProj(kind: Int, r: Float, g: Float, b: Float, worldLen: Float = 6f): Renderer =
    (proj, sx, sy, sb, tick) => {
      val phase = (tick + proj.id * 23) * 0.3
      computeAllDynamics(proj, r, g, b, phase)
      screenDir(proj)
      val ndx = _sdx; val ndy = _sdy
      kind match {
        case CHN_ROPE => grapple(sb, proj, sx, sy, ndx, ndy, phase, r, g, b)
        case CHN_LASSO => lasso(sb, proj, sx, sy, ndx, ndy, phase, r, g, b)
        case CHN_STRING => puppetStrings(sb, proj, sx, sy, ndx, ndy, phase, tick)
        case CHN_HOOK => meatHook(sb, proj, sx, sy, ndx, ndy, phase)
        case _ => restraint(kind, sb, proj, sx, sy, ndx, ndy, phase, tick, r, g, b)
      }
    }

  // iron: ink, shade, body, light; the Warden's gold: ink, body, light
  private final val IR_IR = 0.05f; private final val IR_IG = 0.05f; private final val IR_IB = 0.08f
  private final val GD_IR = 0.36f; private final val GD_IG = 0.2f; private final val GD_IB = 0.03f
  private final val GD_R = 0.98f; private final val GD_G = 0.76f; private final val GD_B = 0.22f
  private final val GD_LR = 1f; private final val GD_LG = 0.94f; private final val GD_LB = 0.62f

  /** What flies free: compact objects, burning out at the end of their reach as a shot does. */
  private def restraint(kind: Int, sb: ShapeBatch, proj: Projectile, sx: Float, sy: Float, ndx: Float, ndy: Float,
                        phase: Double, tick: Int, r: Float, g: Float, b: Float): Unit = {
    val p = dynAlpha
    // They carry more area than a hook
    val ds = Math.min(dynScale, 1.3f) * 1.25f
    kind match {
      case CHN_SHACKLE => manacle(sb, proj, sx, sy, ndx, ndy, phase, ds, p, r, g, b)
      case CHN_CROSS => holyChain(sb, proj, sx, sy, ndx, ndy, phase, tick, ds, p)
      case CHN_IRONS => irons(sb, sx, sy, ndx, ndy, phase, ds, p)
      case CHN_HEX => hexLock(sb, sx, sy, phase, ds, p)
      case CHN_PUPPET => puppet(sb, proj, sx, sy, ndx, ndy, phase, ds, p)
      case CHN_CONTROL => marionette(sb, proj, sx, sy, ndx, ndy, phase, ds, p)
      case _ => padlock(sb, sx, sy, ndx, ndy, phase, ds, p, r, g, b)
    }
    drawChargeCrackle(sx, sy, 14f * ds, r, g, b, p, sb, phase, proj.chargeLevel)
  }

  /**
   * A link of a chain at (x, y) along the unit (ux, uy): lying flat, a ring (its ink, its steel lit toward
   * the light, the dark through it: three fans); on edge, a bar (its ink and its steel). `half` across.
   */
  private def link(sb: ShapeBatch, x: Float, y: Float, ux: Float, uy: Float, along: Float, half: Float, flat: Boolean,
                   r: Float, g: Float, b: Float, a: Float): Unit = {
    if (a <= 0.02f) return
    if (flat) {
      var n = rotEllipsePts(x, y, ux, uy, along + 1.5f, half + 1.5f, 8)
      sb.fillFan(x, y, _gx, _gy, n, IR_IR, IR_IG, IR_IB, 0.95f * a)
      n = rotEllipsePts(x, y, ux, uy, along, half, 8)
      sb.fillFanShaded(x + KEY_LIGHT_X * half * 0.55f, y + KEY_LIGHT_Y * half * 0.55f, _gx, _gy, n, 0.4f,
        mix(r, 1f, 0.6f), mix(g, 1f, 0.6f), mix(b, 1f, 0.6f), a, r, g, b, a, r * 0.6f, g * 0.6f, b * 0.6f, a)
      n = rotEllipsePts(x, y, ux, uy, along * 0.56f, half * 0.38f, 6)
      sb.fillFan(x, y, _gx, _gy, n, IR_IR + 0.06f, IR_IG + 0.05f, IR_IB + 0.06f, a)
    } else {
      sb.strokeLine(x - ux * along, y - uy * along, x + ux * along, y + uy * along, half * 0.9f + 2.6f, IR_IR, IR_IG, IR_IB, 0.95f * a)
      sb.strokeLine(x - ux * along, y - uy * along, x + ux * along, y + uy * along, half * 0.9f, r, g, b, a)
    }
  }

  /** A ring (a manacle's, a cuff's) as an ellipse `a` along (ux, uy) and `bb` across, as one band: its ink, its
   *  iron, and its light along its upper left. */
  private def ring(sb: ShapeBatch, x: Float, y: Float, ux: Float, uy: Float, a: Float, bb: Float, w: Float,
                   r: Float, g: Float, b: Float, al: Float): Unit = {
    val n = rotEllipsePts(x, y, ux, uy, a, bb, 14)
    sb.strokePolygon(_gx, _gy, n, w + 2.8f, IR_IR, IR_IG, IR_IB, 0.95f * al)
    sb.strokePolygon(_gx, _gy, n, w, r, g, b, al)
    // its light: the run of points facing the light, pushed toward it
    var best = 0; var bd = -2f
    var i = 0
    while (i < n) {
      val d = (_gx(i) - x) * KEY_LIGHT_X + (_gy(i) - y) * KEY_LIGHT_Y
      if (d > bd) { bd = d; best = i }
      i += 1
    }
    i = 0
    while (i < 5) {
      val j = (best + i - 2 + n) % n
      _pvX(i) = _gx(j) + KEY_LIGHT_X * w * 0.18f; _pvY(i) = _gy(j) + KEY_LIGHT_Y * w * 0.18f
      i += 1
    }
    sb.strokePolylineTapered(_pvX, _pvY, 5, w * 0.36f, w * 0.2f, mix(r, 1f, 0.7f), mix(g, 1f, 0.7f), mix(b, 1f, 0.7f), 0.95f * al, 0.6f * al)
  }

  /**
   * The Warden's chain bolt: a heavy steel manacle tumbling end over end (its ring foreshortening as it
   * turns), its hinge at one end and at the other his gold lock plate with its keyhole, trailing four links
   * of its chain swinging behind. It was a grey ring in a haze.
   */
  private def manacle(sb: ShapeBatch, proj: Projectile, sx: Float, sy: Float, ndx: Float, ndy: Float, phase: Double,
                      ds: Float, p: Float, r: Float, g: Float, b: Float): Unit = {
    val px = -ndy; val py = ndx
    // Its chain swinging behind, the far end first
    var i = 4
    while (i >= 1) {
      val t = i / 4.5f
      val swing = Math.sin(phase * 1.8 + i * 0.9).toFloat * 5f * ds * t
      val lx = sx - ndx * (10f + i * 8.5f) * ds + px * swing
      val ly = sy - ndy * (10f + i * 8.5f) * ds + py * swing
      link(sb, lx, ly, ndx, ndy, 5.4f * ds, 3.2f * ds, (i & 1) == 1, mix(r, 1f, 0.1f), mix(g, 1f, 0.1f), mix(b, 1f, 0.1f),
        (1f - t * 0.45f) * p)
      i -= 1
    }
    // The manacle, tumbling: its ring foreshortens as it turns over
    val spin = phase * 1.5
    val ma = spin * 0.35
    val mx = Math.cos(ma).toFloat; val my = Math.sin(ma).toFloat * ISO_Y
    val ml = Math.max(0.001f, Math.sqrt(mx * mx + my * my).toFloat)
    val ux = mx / ml; val uy = my / ml
    val R = 11.5f * ds
    val minor = R * (0.3f + 0.7f * Math.abs(Math.cos(spin).toFloat))
    ring(sb, sx, sy, ux, uy, R, minor, 5.2f * ds, r, g, b, p)
    // Hinge at one end of the ring, the gold lock plate at the other
    val hx = sx + ux * R; val hy = sy + uy * R
    sb.fillOval(hx, hy, 4.4f * ds, 4.4f * ds, IR_IR, IR_IG, IR_IB, 0.95f * p, 9)
    sb.fillOval(hx, hy, 3.1f * ds, 3.1f * ds, DKSTEEL_R, DKSTEEL_G, DKSTEEL_B, p, 9)
    sb.fillOval(hx + KEY_LIGHT_X * ds, hy + KEY_LIGHT_Y * ds, 1.2f * ds, 1f * ds, 1f, 1f, 1f, 0.8f * p, 6)
    lockPlate(sb, sx - ux * R, sy - uy * R, 5.2f * ds, p)
  }

  /** The Warden's gold lock plate, `h` its half height, a keyhole in it: inked, lit along its top. */
  private def lockPlate(sb: ShapeBatch, lx: Float, ly: Float, h: Float, p: Float): Unit = {
    sb.fillRoundedRect(lx - h * 1.25f - 1.6f, ly - h - 1.6f, h * 2.5f + 3.2f, h * 2f + 3.2f, 2.4f, GD_IR, GD_IG, GD_IB, 0.95f * p)
    sb.fillRoundedRect(lx - h * 1.25f, ly - h, h * 2.5f, h * 2f, 1.8f, GD_R, GD_G, GD_B, p)
    sb.fillRect(lx - h * 1.25f, ly - h, h * 2.5f, h * 0.55f, GD_LR, GD_LG, GD_LB, 0.85f * p)
    sb.fillOval(lx, ly - h * 0.08f, h * 0.26f, h * 0.26f, GD_IR * 0.4f, GD_IG * 0.4f, GD_IB * 0.4f, p, 6)
    sb.strokeLine(lx, ly, lx, ly + h * 0.55f, h * 0.22f, GD_IR * 0.4f, GD_IG * 0.4f, GD_IB * 0.4f, p)
  }

  /**
   * The Warden's lockdown: his gold padlock, big, inked, its steel shackle up and its keyhole, riding a ring
   * of six links that spins round it in the ground plane, the links behind it drawn before it and those in
   * front after. It was a grey loop round a small padlock in a haze.
   */
  private def padlock(sb: ShapeBatch, sx: Float, sy: Float, ndx: Float, ndy: Float, phase: Double, ds: Float, p: Float,
                      r: Float, g: Float, b: Float): Unit = {
    val spin = phase * 0.9
    val R = 15f * ds
    var pass = 0
    while (pass < 3) {
      if (pass == 1) {
        // The padlock, bobbing
        val ly = sy - 2f * ds + Math.sin(phase * 1.4).toFloat * 1.2f * ds
        sb.strokeArc(sx, ly - 5f * ds, 4.6f * ds, 5.6f * ds, 3.14f, 3.14f, 4.4f * ds + 2.8f, IR_IR, IR_IG, IR_IB, 0.95f * p, 8)
        sb.strokeArc(sx, ly - 5f * ds, 4.6f * ds, 5.6f * ds, 3.14f, 3.14f, 4.4f * ds, STEEL_R, STEEL_G, STEEL_B, p, 8)
        lockPlate(sb, sx, ly + 2f * ds, 5.8f * ds, p)
      } else {
        var i = 0
        while (i < 8) {
          val a = spin + i * Math.PI / 4
          val s = Math.sin(a).toFloat
          if ((s < 0f) == (pass == 0)) {
            val c = Math.cos(a).toFloat
            val lx = sx + c * R; val ly = sy + s * R * ISO_Y
            val tx = -s; val ty = c * ISO_Y
            val tl = Math.max(0.001f, Math.sqrt(tx * tx + ty * ty).toFloat)
            val depth = if (s < 0f) 0.78f else 1f
            link(sb, lx, ly, tx / tl, ty / tl, 4.8f * ds, 2.8f * ds, (i & 1) == 0, r * depth, g * depth, b * depth, p)
          }
          i += 1
        }
      }
      pass += 1
    }
  }

  // the Inquisitor's gold: ink, body, light, his ruby
  private final val IQ_IR = 0.4f; private final val IQ_IG = 0.22f; private final val IQ_IB = 0.03f
  private final val IQ_R = 1f; private final val IQ_G = 0.78f; private final val IQ_B = 0.22f
  private final val IQ_LR = 1f; private final val IQ_LG = 0.94f; private final val IQ_LB = 0.6f
  // a Latin cross: its upright and its arms, in units of its frame
  private val CROSS_UP = Array(-1.1f, -6.6f, 1.1f, -6.6f, 1.1f, 6.2f, -1.1f, 6.2f)
  private val CROSS_ARM = Array(-4.6f, -3.4f, 4.6f, -3.4f, 4.6f, -1.2f, -4.6f, -1.2f)

  /**
   * The Inquisitor's chain bolt ("electrified chain that briefly freezes"): the gold cross off his rosary,
   * upright and rocking, a ruby where its arms cross, holy lightning crackling off it, on four links of its
   * chain swinging behind. It was the Warden's grey manacle.
   */
  private def holyChain(sb: ShapeBatch, proj: Projectile, sx: Float, sy: Float, ndx: Float, ndy: Float, phase: Double,
                        tick: Int, ds: Float, p: Float): Unit = {
    val px = -ndy; val py = ndx
    var i = 4
    while (i >= 1) {
      val t = i / 4.5f
      val swing = Math.sin(phase * 1.8 + i * 0.9).toFloat * 4.5f * ds * t
      val lx = sx - ndx * (9f + i * 7.5f) * ds + px * swing
      val ly = sy - ndy * (9f + i * 7.5f) * ds + py * swing - 3f * ds
      link(sb, lx, ly, ndx, ndy, 4.8f * ds, 2.8f * ds, (i & 1) == 1, 0.78f, 0.78f, 0.84f, (1f - t * 0.45f) * p)
      i -= 1
    }
    frame(sx, sy - 2f * ds, Math.sin(phase * 1.2).toFloat * 0.32f, 2.1f * ds)
    var n = pts(CROSS_UP)
    Shafts.fillFat(sb, _gx, _gy, n, 1.6f, IQ_IR, IQ_IG, IQ_IB, 0.95f * p)
    n = pts(CROSS_ARM)
    Shafts.fillFat(sb, _gx, _gy, n, 1.6f, IQ_IR, IQ_IG, IQ_IB, 0.95f * p)
    n = pts(CROSS_UP)
    sb.fillPolygon(_gx, _gy, n, IQ_R, IQ_G, IQ_B, p)
    n = pts(CROSS_ARM)
    sb.fillPolygon(_gx, _gy, n, IQ_R, IQ_G, IQ_B, p)
    // its light down its left, a ruby where its arms cross
    gLine(sb, -0.5f, -6f, -0.5f, 5.6f, 0.7f, IQ_LR, IQ_LG, IQ_LB, 0.95f * p)
    gLine(sb, -4f, -2.9f, 4f, -2.9f, 0.6f, IQ_LR, IQ_LG, IQ_LB, 0.95f * p)
    gDot(sb, 0f, -2.3f, 1.55f, 1.55f, IQ_IR * 0.5f, 0.02f, 0.04f, 0.95f * p, 8)
    gDot(sb, 0f, -2.3f, 1.1f, 1.1f, 0.88f, 0.1f, 0.18f, p, 8)
    gDot(sb, -0.35f, -2.7f, 0.4f, 0.35f, 1f, 0.8f, 0.84f, p, 5)
    // Holy lightning crackling off it, struck anew five times a second
    val strike = tick / 4
    var z = 0
    while (z < 2) {
      val h = hash01(proj.id + strike * 7, z)
      val an = h * 6.283f
      val c = Math.cos(an).toFloat; val s = Math.sin(an).toFloat
      val r0 = 9f * ds; val r1 = 17f * ds
      _pvX(0) = sx + c * r0; _pvY(0) = sy - 2f * ds + s * r0 * 0.8f
      _pvX(1) = sx + c * (r0 + r1) * 0.5f - s * 3.6f * ds; _pvY(1) = sy - 2f * ds + s * (r0 + r1) * 0.4f + c * 3.6f * ds
      _pvX(2) = sx + c * r1; _pvY(2) = sy - 2f * ds + s * r1 * 0.8f
      sb.strokePolylineTapered(_pvX, _pvY, 3, 3.4f, 1.6f, IQ_IR, IQ_IG, IQ_IB, 0.8f * p, 0.5f * p)
      sb.strokePolylineTapered(_pvX, _pvY, 3, 1.8f, 0.6f, 1f, 0.96f, 0.7f, p, 0.8f * p)
      z += 1
    }
  }

  /**
   * The Inquisitor's shackles: two irons, rimmed in his gold, on a short chain, whirling round each other in
   * the ground plane as they fly, the far one drawn first: a pair for the two they catch. They were the
   * Warden's padlock.
   */
  private def irons(sb: ShapeBatch, sx: Float, sy: Float, ndx: Float, ndy: Float, phase: Double, ds: Float, p: Float): Unit = {
    val spin = phase * 1.1
    val c = Math.cos(spin).toFloat; val s = Math.sin(spin).toFloat
    val L = 12.5f * ds
    // the near iron is the one further down the screen
    var k = 0
    while (k < 2) {
      val sg = if ((k == 0) == (s > 0f)) -1f else 1f
      val ix = sx + c * L * sg; val iy = sy + s * L * ISO_Y * sg
      if (k == 1) {
        // the chain between them, over the far iron and under the near one
        var j = -1
        while (j <= 1) {
          val tx = sx + c * L * 0.42f * j; val ty = sy + s * L * ISO_Y * 0.42f * j
          val ul = Math.max(1e-3f, Math.sqrt(c * c + s * s * ISO_Y * ISO_Y).toFloat)
          link(sb, tx, ty, c / ul, s * ISO_Y / ul, 3.4f * ds, 2.4f * ds, j == 0, 0.62f, 0.62f, 0.7f, p)
          j += 1
        }
      }
      ring(sb, ix, iy - 2f * ds, 1f, 0f, 8f * ds, 5.2f * ds, 3.8f * ds, 0.42f, 0.42f, 0.5f, p)
      // its gold rivet
      sb.fillOval(ix + 7.6f * ds, iy - 2f * ds, 2f * ds, 2f * ds, IQ_IR, IQ_IG, IQ_IB, 0.95f * p, 7)
      sb.fillOval(ix + 7.6f * ds, iy - 2f * ds, 1.3f * ds, 1.3f * ds, IQ_R, IQ_G, IQ_B, p, 7)
      k += 1
    }
  }

  // the Sentinel's shield light: ink, deep, body, core
  private final val SN_IR = 0.02f; private final val SN_IG = 0.08f; private final val SN_IB = 0.24f
  private final val SN_DR = 0.16f; private final val SN_DG = 0.36f; private final val SN_DB = 0.78f
  private final val SN_R = 0.4f; private final val SN_G = 0.86f; private final val SN_B = 1f

  /**
   * The Sentinel's lockdown (Suppress): a lock of his shield's light: a hexagon glowing cyan at its heart,
   * rimmed in his armour's blue, and six small hexagons of light orbiting it in the ground plane on a ring of
   * it, those behind first. It was the Warden's padlock.
   */
  private def hexLock(sb: ShapeBatch, sx: Float, sy: Float, phase: Double, ds: Float, p: Float): Unit = {
    val spin = phase * 1.1
    val R = 15f * ds
    var pass = 0
    while (pass < 3) {
      if (pass == 1) {
        // the ring of light they ride, then the lock
        sb.strokeOval(sx, sy, R, R * ISO_Y, 2.6f * ds, SN_R, SN_G, SN_B, 0.55f * p, 18)
        val pulse = 0.5f + 0.5f * Math.sin(phase * 2.4).toFloat
        hexagon(sb, sx, sy - 2f * ds, 8f * ds, (phase * 0.4).toFloat, p, pulse)
      } else {
        var i = 0
        while (i < 6) {
          val a = spin + i * Math.PI / 3
          val s = Math.sin(a).toFloat
          if ((s < 0f) == (pass == 0)) {
            val c = Math.cos(a).toFloat
            hexagon(sb, sx + c * R, sy + s * R * ISO_Y, 3.8f * ds, (a * 0.5).toFloat, p * (if (s < 0f) 0.85f else 1f), 0.3f)
          }
          i += 1
        }
      }
      pass += 1
    }
  }

  /** A hexagon of the Sentinel's light `r` across, turned `rot`: inked, deep blue rim to cyan, a core as bright
   *  as `hot` (0 to 1). */
  private def hexagon(sb: ShapeBatch, x: Float, y: Float, r: Float, rot: Float, a: Float, hot: Float): Unit = {
    val c = Math.cos(rot).toFloat; val s = Math.sin(rot).toFloat
    var i = 0
    while (i < 6) {
      val uc = unitC(6, i) * c - unitS(6, i) * s; val us = unitS(6, i) * c + unitC(6, i) * s
      _gx(i) = x + uc * r; _gy(i) = y + us * r * 0.86f
      i += 1
    }
    Shafts.fillFat(sb, _gx, _gy, 6, 1.6f, SN_IR, SN_IG, SN_IB, 0.95f * a)
    sb.fillFanShaded(x + KEY_LIGHT_X * r * 0.2f, y + KEY_LIGHT_Y * r * 0.2f, _gx, _gy, 6, 0.55f,
      mix(SN_R, 1f, 0.4f + 0.5f * hot), mix(SN_G, 1f, 0.4f + 0.5f * hot), 1f, a, SN_R, SN_G, SN_B, a, SN_DR, SN_DG, SN_DB, a)
  }

  // the puppet: its pale wood, its coat, the coat's light, its gold, its shako
  private final val PW_R = 0.96f; private final val PW_G = 0.84f; private final val PW_B = 0.66f
  private final val PC_R = 0.2f; private final val PC_G = 0.32f; private final val PC_B = 0.7f
  private final val PCL_R = 0.42f; private final val PCL_G = 0.56f; private final val PCL_B = 0.92f
  private final val PK_R = 0.12f; private final val PK_G = 0.08f; private final val PK_B = 0.16f
  // its parts in units of its frame (+y down the puppet): hat, coat, belt
  private val PUP_HAT = Array(-2.8f, -14.4f, 2.8f, -14.4f, 3.2f, -8.6f, -3.2f, -8.6f)
  private val PUP_COAT = Array(-3.6f, -2.4f, 3.6f, -2.4f, 4.4f, 5.6f, -4.4f, 5.6f)

  /**
   * The Puppeteer's chain bolt: her wooden soldier, flung tumbling on its strings — a blue coat with gold
   * buttons and epaulettes, its painted face under a black shako with a red plume, its wooden arms and legs
   * flailing, its strings trailing back loose. It was the Warden's grey manacle.
   */
  private def puppet(sb: ShapeBatch, proj: Projectile, sx: Float, sy: Float, ndx: Float, ndy: Float, phase: Double,
                     ds: Float, p: Float): Unit = {
    val rot = (phase * 0.55).toFloat
    val k = 1.25f * ds
    frame(sx, sy, rot, k)
    // its strings, trailing back loose from its hands and its head, behind it
    var st = 0
    while (st < 3) {
      val lx = if (st == 0) 0f else if (st == 1) -7.6f else 7.6f
      val ly = if (st == 0) -14f else 2.6f
      val x0 = fx(lx, ly); val y0 = fy(lx, ly)
      val sw = Math.sin(phase * 1.6 + st * 2.1).toFloat * 4f * ds
      _pvX(0) = x0; _pvY(0) = y0
      _pvX(1) = x0 - ndx * 10f * ds - ndy * sw; _pvY(1) = y0 - ndy * 10f * ds + ndx * sw - 4f * ds
      _pvX(2) = x0 - ndx * 20f * ds - ndy * sw * 0.4f; _pvY(2) = y0 - ndy * 20f * ds + ndx * sw * 0.4f - 6f * ds
      sb.strokePolylineTapered(_pvX, _pvY, 3, 2.6f, 1.8f, 0.2f, 0.08f, 0.3f, 0.85f * p, 0.0f)
      sb.strokePolylineTapered(_pvX, _pvY, 3, 1.1f, 0.6f, 0.96f, 0.94f, 1f, p, 0.0f)
      st += 1
    }
    // limbs flailing: wooden sticks, the ink of all first
    val swingA = Math.sin(phase * 2.2).toFloat * 0.5f
    val swingL = Math.sin(phase * 2.2 + 1.6).toFloat * 0.45f
    var pass = 0
    while (pass < 2) {
      var l = 0
      while (l < 4) {
        val arm = l < 2
        val sd = if ((l & 1) == 0) -1f else 1f
        val bx = if (arm) sd * 3.8f else sd * 1.8f
        val by = if (arm) -1.4f else 5f
        val sw = (if (arm) swingA else swingL) * sd
        val ex = bx + sd * (if (arm) 3.4f else 1f) + sw * 3f
        val ey = by + (if (arm) 4.4f else 6.4f) - Math.abs(sw) * 1.4f
        _pvX(0) = fx(bx, by); _pvY(0) = fy(bx, by); _pvX(1) = fx(ex, ey); _pvY(1) = fy(ex, ey)
        if (pass == 0) sb.strokePolylineTapered(_pvX, _pvY, 2, 2.2f * k + 2.6f, 2.2f * k + 2.6f, PK_R, PK_G, PK_B, 0.95f * p, 0.95f * p)
        else {
          sb.strokePolylineTapered(_pvX, _pvY, 2, 2.2f * k, 2.2f * k, PW_R * 0.86f, PW_G * 0.86f, PW_B * 0.86f, p, p)
          // a black boot or a white glove at its end
          if (arm) sb.fillOval(_pvX(1), _pvY(1), 1.5f * k, 1.5f * k, 1f, 1f, 1f, p, 7)
          else sb.fillOval(_pvX(1), _pvY(1), 1.8f * k, 1.5f * k, PK_R, PK_G, PK_B, p, 7)
        }
        l += 1
      }
      pass += 1
    }
    // its coat, its head and its shako: inked as one, then filled
    var n = pts(PUP_COAT)
    Shafts.fillFat(sb, _gx, _gy, n, 1.6f, PK_R, PK_G, PK_B, 0.95f * p)
    n = ovalPts(0f, -5.4f, 3.6f, 3.7f, 0f, 12)
    Shafts.fillFat(sb, _gx, _gy, n, 1.6f, PK_R, PK_G, PK_B, 0.95f * p)
    n = pts(PUP_HAT)
    Shafts.fillFat(sb, _gx, _gy, n, 1.6f, PK_R, PK_G, PK_B, 0.95f * p)
    n = pts(PUP_COAT)
    sb.fillPolygon(_gx, _gy, n, PC_R, PC_G, PC_B, p)
    gLine(sb, -2.6f, -1.8f, -3.2f, 5f, 1.4f, PCL_R, PCL_G, PCL_B, 0.95f * p)
    // gold buttons, a white belt, gold epaulettes
    gLine(sb, -4f, 3.2f, 4f, 3.2f, 1.1f, 0.98f, 0.96f, 0.9f, p)
    gDot(sb, 0f, 0f, 0.75f, 0.75f, GD_R, GD_G, GD_B, p, 6)
    gDot(sb, 0f, 1.9f, 0.75f, 0.75f, GD_R, GD_G, GD_B, p, 6)
    gDot(sb, -3.7f, -2.2f, 1.6f, 1f, GD_R, GD_G, GD_B, p, 7)
    gDot(sb, 3.7f, -2.2f, 1.6f, 1f, GD_R, GD_G, GD_B, p, 7)
    n = ovalPts(0f, -5.4f, 3.6f, 3.7f, 0f, 12)
    Venoms.gloss(sb, fx(0f, -5.4f), fy(0f, -5.4f), n, 3.6f * k, 3.7f * k, 0.55f, 1f, 0.94f, 0.82f, PW_R, PW_G, PW_B,
      0.82f, 0.66f, 0.46f, p)
    // its painted face: dots of eyes, rosy cheeks, a smile
    gDot(sb, -1.2f, -5.6f, 0.45f, 0.55f, PK_R, PK_G, PK_B, p, 5)
    gDot(sb, 1.2f, -5.6f, 0.45f, 0.55f, PK_R, PK_G, PK_B, p, 5)
    gDot(sb, -2.1f, -4.3f, 0.8f, 0.5f, 1f, 0.5f, 0.52f, 0.85f * p, 5)
    gDot(sb, 2.1f, -4.3f, 0.8f, 0.5f, 1f, 0.5f, 0.52f, 0.85f * p, 5)
    gLine(sb, -0.8f, -3.7f, 0.8f, -3.7f, 0.45f, 0.62f, 0.16f, 0.2f, p)
    n = pts(PUP_HAT)
    sb.fillPolygon(_gx, _gy, n, 0.14f, 0.12f, 0.22f, p)
    gDot(sb, 0f, -11.4f, 1f, 1.1f, GD_R, GD_G, GD_B, p, 6)
    gDot(sb, 0f, -15.6f, 1.3f, 1.8f, 0.9f, 0.16f, 0.2f, p, 7)
  }

  /**
   * The Puppeteer's marionette: her control cross of pale wood, turning over the one it snares, four strings
   * hanging off its ends swaying, each with a little gold hook, and the thread back to her hand. It was her
   * three strings again.
   */
  private def marionette(sb: ShapeBatch, proj: Projectile, sx: Float, sy: Float, ndx: Float, ndy: Float, phase: Double,
                         ds: Float, p: Float): Unit = {
    // the thread back to her
    if (layTether(proj, sx, sy - 14f * ds, phase, 12f, 6f, 6f)) {
      shapeTether(1.4f, 1.4f, 1f, p, 18f)
      strokeTether(sb, 1f, 2f, 0.9f, 0.2f, 0.08f, 0.3f, 0f)
      strokeTether(sb, 1f, 0f, 1f, 0.97f, 0.94f, 1f, 0f)
    }
    val spin = phase * 0.7
    val cy = sy - 14f * ds
    val arm = 11f * ds
    // the strings hanging off its four ends, to its hooks, swaying
    var e = 0
    while (e < 4) {
      val a = spin + e * Math.PI / 2
      val ex = sx + Math.cos(a).toFloat * arm; val ey = cy + Math.sin(a).toFloat * arm * ISO_Y
      val sw = Math.sin(phase * 1.5 + e * 1.7).toFloat * 3f * ds
      val hx = sx + Math.cos(a).toFloat * arm * 0.55f + sw; val hy = sy + 2f * ds + Math.sin(a).toFloat * arm * 0.3f
      sb.strokeLine(ex, ey, hx, hy, 2.2f, 0.2f, 0.08f, 0.3f, 0.85f * p)
      sb.strokeLine(ex, ey, hx, hy, 1f, 0.97f, 0.94f, 1f, p)
      sb.strokeArc(hx, hy + 1.6f * ds, 1.6f * ds, 1.6f * ds, 0f, 3.2f, 1.8f, GD_IR, GD_IG, GD_IB, 0.9f * p, 5)
      sb.strokeArc(hx, hy + 1.6f * ds, 1.6f * ds, 1.6f * ds, 0f, 3.2f, 0.9f, GD_R, GD_G, GD_B, p, 5)
      e += 1
    }
    // the cross: two bars of wood laid across each other, turning in the ground plane
    var pass = 0
    while (pass < 2) {
      var bar = 0
      while (bar < 2) {
        val a = spin + bar * Math.PI / 2
        val c = Math.cos(a).toFloat * arm * 1.15f; val s = Math.sin(a).toFloat * arm * 1.15f * ISO_Y
        _pvX(0) = sx - c; _pvY(0) = cy - s; _pvX(1) = sx + c; _pvY(1) = cy + s
        if (pass == 0) sb.strokePolylineTapered(_pvX, _pvY, 2, 3.6f * ds + 2.8f, 3.6f * ds + 2.8f, PK_R, PK_G, PK_B, 0.95f * p, 0.95f * p)
        else {
          sb.strokePolylineTapered(_pvX, _pvY, 2, 3.6f * ds, 3.6f * ds, 0.72f, 0.5f, 0.28f, p, p)
          sb.strokeLine(_pvX(0) + KEY_LIGHT_X, _pvY(0) + KEY_LIGHT_Y - 0.6f * ds, _pvX(1) + KEY_LIGHT_X,
            _pvY(1) + KEY_LIGHT_Y - 0.6f * ds, 1.2f * ds, 0.92f, 0.76f, 0.5f, 0.9f * p)
          sb.fillOval(_pvX(0), _pvY(0), 1.6f * ds, 1.6f * ds, GD_R, GD_G, GD_B, p, 6)
          sb.fillOval(_pvX(1), _pvY(1), 1.6f * ds, 1.6f * ds, GD_R, GD_G, GD_B, p, 6)
        }
        bar += 1
      }
      pass += 1
    }
    sb.fillOval(sx, cy, 2.2f * ds, 2f * ds, 0.86f, 0.24f, 0.3f, p, 7)
  }

  // ── Rope ──

  /** A rope from where it ties on, (startX, startY), back to the thrower: inked, lit along its near side and
    * dark along its far side, the lay of its strands slanting across it, slack and hanging a little in the
    * middle (taut once it has hold of someone), fading in from the thrower's hand. */
  private def rope(sb: ShapeBatch, proj: Projectile, sx: Float, sy: Float, startX: Float, startY: Float,
                   phase: Double, r: Float, g: Float, b: Float): Unit = {
    if (!layTether(proj, sx, sy, phase, 9f, 6f, 8f, startX = startX, startY = startY)) return
    shapeTether(5.2f, 5.8f, 1f, 1f, 16f)
    strokeTether(sb, 1f, 2.8f, 0.95f, r * 0.2f, g * 0.15f, b * 0.1f, 0f)
    shadeTether(sb, 1f, 0f, 1f, mix(r, 1f, 0.32f), mix(g, 1f, 0.32f), mix(b, 1f, 0.28f), r * 0.6f, g * 0.55f, b * 0.5f, 0f)
    // the lay of its strands: a slant across it every point
    var i = 1
    while (i < _tN - 1) {
      val w = _tW(i); val tx = _tNY(i); val ty = -_tNX(i)
      sb.strokeLine(_tX(i) + _tNX(i) * w * 0.42f - tx * w * 0.42f, _tY(i) + _tNY(i) * w * 0.42f - ty * w * 0.42f,
        _tX(i) - _tNX(i) * w * 0.42f + tx * w * 0.42f, _tY(i) - _tNY(i) * w * 0.42f + ty * w * 0.42f, 1.1f,
        r * 0.42f, g * 0.36f, b * 0.3f, 0.85f * _tA(i))
      i += 1
    }
  }

  // The grappling hook's two side tines, a circle each: its centre (in units of its frame), its radius, and the
  // turn they sweep from the crown round to the barb, which points back at the thrower
  private final val GR_TINE_PTS = 6

  /**
   * The Pirate's grapple: a grappling hook on its rope — an iron shank, the ring the rope is made fast
   * to, and three tines curving round from its crown, points toward the thrower so they bite as it is
   * hauled in, each an arc in six points (a tine bent in four folded: `[FOLDED]`). Inked as one piece, its
   * iron lit along its top.
   */
  private def grapple(sb: ShapeBatch, proj: Projectile, sx: Float, sy: Float, ndx: Float, ndy: Float,
                      phase: Double, r: Float, g: Float, b: Float): Unit = {
    val k = 17f
    headingFrame(sx - ndx * 0.5f * k, sy - ndy * 0.5f * k, ndx, ndy, k)
    rope(sb, proj, sx, sy, fx(-1.05f, 0f), fy(-1.05f, 0f), phase, r, g, b)
    var pass = 0
    while (pass < 2) {
      val ink = pass == 0
      val wAdd = if (ink) 2.8f else 0f
      val cr = if (ink) IR_IR else STEEL_R * 0.78f; val cg = if (ink) IR_IG else STEEL_G * 0.78f
      val cb = if (ink) IR_IB else STEEL_B * 0.82f
      val ca = if (ink) 0.95f else 1f
      // The ring at its back, the shank, then the tines: either side, and one toward us, foreshortened
      sb.strokeOval(fx(-1.0f, 0f), fy(-1.0f, 0f), 0.2f * k, 0.18f * k, 0.12f * k + wAdd, cr, cg, cb, ca, 12)
      sb.strokeLine(fx(-0.82f, 0f), fy(-0.82f, 0f), fx(0.42f, 0f), fy(0.42f, 0f), 0.24f * k + wAdd, cr, cg, cb, ca)
      var t = 0
      while (t < 3) {
        val side = t - 1f
        val rad = if (t == 1) 0.26f else 0.36f
        val sq = if (t == 1) 0.62f else 1f
        val tw = if (t == 1) 0.62f else 1f
        val s = if (t == 1) 1f else side
        var i = 0
        while (i < GR_TINE_PTS) {
          // from the crown (angle -90 degrees from the circle's centre) forward and round to the barb
          val an = -Math.PI / 2 + i * (Math.PI * 1.22 / (GR_TINE_PTS - 1))
          val lx = 0.36f + Math.cos(an).toFloat * rad
          val ly = s * (rad + Math.sin(an).toFloat * rad) * sq
          _pvX(i) = fx(lx, ly); _pvY(i) = fy(lx, ly)
          i += 1
        }
        sb.strokePolylineTapered(_pvX, _pvY, GR_TINE_PTS, 0.22f * k * tw + wAdd, 0.05f * k + wAdd * 0.6f, cr, cg, cb, ca, ca)
        t += 1
      }
      pass += 1
    }
    // Light along the shank, and the crown
    gLine(sb, -0.7f, -0.06f, 0.3f, -0.06f, 0.08f, 1f, 1f, 1f, 0.7f)
    sb.fillOval(fx(0.38f, 0f), fy(0.38f, 0f), 0.18f * k, 0.16f * k, DKSTEEL_R, DKSTEEL_G, DKSTEEL_B, 1f, 10)
    sb.fillOval(fx(0.34f, -0.06f), fy(0.34f, -0.06f), 0.06f * k, 0.05f * k, 1f, 1f, 1f, 0.8f, 6)
  }

  /**
   * The Gladiator's lasso: its rope ending in a running loop flung open over the ground, the lay of the rope
   * round it, the knot where it closes, and the loop drawn tight round what it caught. It was the Pirate's
   * grappling hook.
   */
  private def lasso(sb: ShapeBatch, proj: Projectile, sx: Float, sy: Float, ndx: Float, ndy: Float,
                    phase: Double, r: Float, g: Float, b: Float): Unit = {
    // Flung open, swinging a little, and cinched shut on a catch
    val cinch = if (_holding) 0.62f else 1f
    val rx = (18f + Math.sin(phase * 0.9).toFloat * 1.4f) * cinch
    val ry = rx * 0.55f
    // The knot is on the side toward the thrower
    val kn = Math.atan2(-ndy / 0.55f, -ndx)
    val kx = sx + Math.cos(kn).toFloat * rx; val ky = sy + Math.sin(kn).toFloat * ry
    rope(sb, proj, sx, sy, kx, ky, phase, r, g, b)
    sb.strokeOval(sx, sy, rx, ry, 5.6f + 2.8f, r * 0.2f, g * 0.15f, b * 0.1f, 0.95f, 22)
    sb.strokeOval(sx, sy, rx, ry, 5.6f, r, g, b, 1f, 22)
    // its light along the far rim, the lay of the rope round the loop
    sb.strokeArc(sx, sy - 0.8f, rx, ry, 3.5f, 2.2f, 1.6f, mix(r, 1f, 0.42f), mix(g, 1f, 0.42f), mix(b, 1f, 0.4f), 0.95f, 8)
    var i = 0
    while (i < 12) {
      val an = i * (2 * Math.PI / 12) + phase * 0.2
      val c = Math.cos(an).toFloat; val s = Math.sin(an).toFloat
      val x0 = sx + c * (rx - 1.8f); val y0 = sy + s * (ry - 1.5f)
      val x1 = sx + c * (rx + 1.8f) - s * 2.2f; val y1 = sy + s * (ry + 1.5f) + c * 1.3f
      sb.strokeLine(x0, y0, x1, y1, 1.2f, r * 0.42f, g * 0.36f, b * 0.3f, 0.9f)
      i += 1
    }
    // The knot (the honda) the loop runs through
    sb.fillOval(kx, ky, 5f + 1.6f, 4.2f + 1.6f, r * 0.2f, g * 0.15f, b * 0.1f, 0.95f, 10)
    sb.fillOval(kx, ky, 5f, 4.2f, r * 0.9f, g * 0.9f, b * 0.9f, 1f, 10)
    sb.fillOval(kx - 1.3f, ky - 1.3f, 1.8f, 1.2f, mix(r, 1f, 0.5f), mix(g, 1f, 0.5f), mix(b, 1f, 0.5f), 0.95f, 6)
  }

  /**
   * The Puppeteer's strings: three threads out of her hand, fanning apart as they reach, each inked and
   * ending in a little brass finger-ring that hooks on to whoever it catches, a violet glint running out
   * along each. It was the Pirate's grappling hook on the Pirate's rope; its haze of violet round each
   * thread is gone (it was most of what it shaded).
   */
  private def puppetStrings(sb: ShapeBatch, proj: Projectile, sx: Float, sy: Float, ndx: Float, ndy: Float,
                            phase: Double, tick: Int): Unit = {
    if (!layTether(proj, sx, sy, phase, 10f, 6f, 4f)) return
    shapeTether(1.4f, 1.4f, 1f, 1f, 18f)
    val px = -ndy; val py = ndx
    var s = 0
    while (s < 3) {
      // Spread across the way they fly at the head, closing to the one hand at the root
      val spread = (s - 1) * 9f + (if (s == 1) 0f else Math.sin(phase * 1.3 + s).toFloat * 1.4f)
      var i = 0
      while (i < _tN) {
        val t = _tT(i)
        val k = (1f - t) * (1f - t)
        _pvX(i) = _tX(i) + px * spread * k; _pvY(i) = _tY(i) + py * spread * k + (if (s == 1) -3f * (1f - t) else 0f)
        i += 1
      }
      i = 0
      while (i < _tN) { _pvW(i) = 3.8f; _pvA(i) = 0.95f * _tA(i); i += 1 }
      sb.strokePolylineVar(_pvX, _pvY, _pvW, _pvA, _tN, 0.2f, 0.06f, 0.3f)
      i = 0
      while (i < _tN) { _pvW(i) = 2f; _pvA(i) = _tA(i); i += 1 }
      sb.strokePolylineVar(_pvX, _pvY, _pvW, _pvA, _tN, 0.96f, 0.9f, 1f)
      // Its ring at the head
      val rx = _pvX(0); val ry = _pvY(0)
      sb.strokeOval(rx, ry, 3.8f, 3f, 2.8f + 2f, 0.24f, 0.13f, 0.03f, 0.95f, 10)
      sb.strokeOval(rx, ry, 3.8f, 3f, 2.8f, 1f, 0.8f, 0.3f, 1f, 10)
      // A glint of violet running out along it
      val mt = Glyphs.loop(tick, 0.03, s * 0.33 + proj.id * 0.17)
      val mi = Math.min(_tN - 1, ((1f - mt) * (_tN - 1)).toInt)
      Shafts.glint(sb, _pvX(mi), _pvY(mi), 5f, 0.86f, 0.6f, 1f, 0.95f * _tA(mi))
      s += 1
    }
  }

  /**
   * The Chef's meat hook: a butcher's hook — an eye, a shank, and a hook curling round to a point that
   * faces the Chef, so it bites as it is hauled in — on a steel chain of links lying flat and on edge by turns
   * back to the Chef's hand (`Tethers.chainLinks`). It was the Death Knight's sickle hook, in grey, on a rope.
   */
  private def meatHook(sb: ShapeBatch, proj: Projectile, sx: Float, sy: Float, ndx: Float, ndy: Float,
                       phase: Double): Unit = {
    val k = 16f
    headingFrame(sx - ndx * 0.34f * k, sy - ndy * 0.34f * k, ndx, ndy, k)
    if (layTether(proj, sx, sy, phase, 9f, 4f, 7f, startX = fx(-1.06f, 0f), startY = fy(-1.06f, 0f))) {
      shapeTether(1f, 1f, 1f, 1f, 16f)
      chainLinks(sb, 0, 3.4f, 2.8f, IR_IR, IR_IG, IR_IB, STEEL_R * 0.78f, STEEL_G * 0.78f, STEEL_B * 0.82f,
        1f, 1f, 1f, 0.16f, 0.17f, 0.2f)
    }
    // The hook: from its eye along the shank, then round to its point, facing back
    _pvX(0) = fx(-0.82f, 0f); _pvY(0) = fy(-0.82f, 0f)
    _pvX(1) = fx(0.02f, 0f); _pvY(1) = fy(0.02f, 0f)
    var j = 0
    while (j < 6) {
      val an = -Math.PI / 2 + j * (Math.PI * 1.15 / 5)
      val hx = 0.06f + Math.cos(an).toFloat * 0.36f; val hy = 0.36f + Math.sin(an).toFloat * 0.36f
      _pvX(2 + j) = fx(hx, hy); _pvY(2 + j) = fy(hx, hy)
      j += 1
    }
    _pvX(8) = fx(-0.42f, 0.38f); _pvY(8) = fy(-0.42f, 0.38f)
    var pass = 0
    while (pass < 2) {
      val ink = pass == 0
      val wAdd = if (ink) 3f else 0f
      val cr = if (ink) IR_IR else STEEL_R * 0.86f; val cg = if (ink) IR_IG else STEEL_G * 0.86f
      val cb = if (ink) IR_IB else STEEL_B * 0.9f
      sb.strokePolylineTapered(_pvX, _pvY, 9, 0.27f * k + wAdd, 0.04f * k + wAdd * 0.6f, cr, cg, cb, if (ink) 0.95f else 1f,
        if (ink) 0.95f else 1f)
      sb.strokeOval(fx(-0.96f, 0f), fy(-0.96f, 0f), 0.16f * k, 0.15f * k, 0.1f * k + wAdd, cr, cg, cb, if (ink) 0.95f else 1f, 12)
      pass += 1
    }
    // Light along it, and a glint on its point
    gLine(sb, -0.7f, -0.07f, -0.05f, -0.07f, 0.07f, 1f, 1f, 1f, 0.8f)
    Shafts.glint(sb, _pvX(8), _pvY(8), 0.42f * k * (0.6f + 0.4f * Math.sin(phase * 0.9).toFloat), 1f, 1f, 1f, 0.95f)
  }
}
