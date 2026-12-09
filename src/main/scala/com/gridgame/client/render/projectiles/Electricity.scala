package com.gridgame.client.render.projectiles

import com.gridgame.common.model.Projectile
import com.gridgame.client.gl.ShapeBatch
import GLProjectileRenderers.Renderer
import ProjectileKit._

/** Electricity fixed to the ground (lightningBolt): a channel whose kinks are keyed to points along
  * the flight line, so it stays where it was drawn as the head flies on, forks flashing off it; and
  * Thunder Strike's storm cloud striking its target spot. Each thrower's in its own colours: the
  * Stormcaller's yellow with a crackling burst for a head, Tesla's arc blue with a plasma globe, the
  * Chronomancer's gold with a clock face. */
private[render] object Electricity {
  final val BOLT_MAX = 16
  // Whose bolt it is: what its head is
  final val ZAP_STORM = 0 // a crackling burst of light (the Stormcaller's)
  final val ZAP_TESLA = 1 // a plasma globe, its filaments crackling inside it (Tesla's)
  final val ZAP_CLOCK = 2 // a clock face, its hands spinning (the Chronomancer's)

  private val _bnX = new Array[Float](BOLT_MAX + 1)
  private val _bnY = new Array[Float](BOLT_MAX + 1)
  private val _bnT = new Array[Float](BOLT_MAX + 1)
  private val _brX = new Array[Float](6)
  private val _brY = new Array[Float](6)
  private val _hdX = new Array[Float](16)
  private val _hdY = new Array[Float](16)

  /** The kink at an even lattice node: on alternate sides of the flight line from one to the next,
    * by an uneven amount — the lightning-bolt zigzag, never the same twice, and at most ~55° off
    * the line, so no bend is sharp enough for its mitre to fold into a needle. */
  @inline private def kink(seed: Int, k: Int): Float = {
    val side = if ((Math.floorDiv(k, 2) & 1) == 0) 1f else -1f
    side * (6f + 6.5f * Math.abs(hash2(seed, k)))
  }

  private[projectiles] def lightningBolt(r: Float, g: Float, b: Float, heavy: Boolean = false,
                                         style: Int = ZAP_STORM): Renderer =
    (proj, sx, sy, sb, tick) => drawLightning(proj, sx, sy, sb, tick, r, g, b, heavy, style)

  /** A dark ink for a bolt of (r, g, b): its own colour deep, pulled toward indigo, so a yellow bolt's
    * ink is a night's blue and not a brown. */
  @inline private def inkOf(c: Float, indigo: Float): Float = c * 0.1f + indigo

  /**
   * The channel, `n` points, 0 at the head, as three mitred bands: ink, the bolt's colour, a white-hot
   * core. Thick at the head and drawn down to a point where the bolt has been (`ts` from 0 to 1), as a
   * cartoon bolt is; solid for most of its length, fading only over its last stretch. A flash (every
   * fourth strike) widens the core.
   */
  private def strokeChannel(sb: ShapeBatch, xs: Array[Float], ys: Array[Float], ts: Array[Float], n: Int,
                            w: Float, r: Float, g: Float, b: Float, ir: Float, ig: Float, ib: Float,
                            cr: Float, cg: Float, cb: Float, a: Float, flash: Float): Unit = {
    if (n < 2) return
    var layer = 0
    while (layer < 3) {
      var i = 0
      while (i < n) {
        val t = ts(i); val k = 1f - t
        val wt = w * (1f - 0.78f * t)
        (layer: @scala.annotation.switch) match {
          case 0 => _pvW(i) = wt + 4.6f; _pvA(i) = 0.95f * a * Math.min(1f, k * 2.4f)
          case 1 => _pvW(i) = wt; _pvA(i) = a * Math.min(1f, k * 2.8f)
          case _ => _pvW(i) = wt * (0.26f + 0.16f * flash); _pvA(i) = a * Math.min(1f, k * 2.2f)
        }
        i += 1
      }
      (layer: @scala.annotation.switch) match {
        case 0 => sb.strokePolylineVar(xs, ys, _pvW, _pvA, n, ir, ig, ib)
        case 1 => sb.strokePolylineVar(xs, ys, _pvW, _pvA, n, r, g, b)
        case _ => sb.strokePolylineVar(xs, ys, _pvW, _pvA, n, cr, cg, cb)
      }
      layer += 1
    }
  }

  /** A spark spat out of a bolt: a little inked stroke bent once (a zigzag of four points that short
    * folds), from (x, y) along (ox, oy). */
  private def zigSpark(sb: ShapeBatch, x: Float, y: Float, ox: Float, oy: Float, len: Float, w: Float,
                       r: Float, g: Float, b: Float, ir: Float, ig: Float, ib: Float, a: Float): Unit = {
    if (a <= 0.02f) return
    val qx = -oy; val qy = ox
    _brX(0) = x; _brY(0) = y
    _brX(1) = x + ox * len * 0.5f + qx * len * 0.32f; _brY(1) = y + oy * len * 0.5f + qy * len * 0.32f
    _brX(2) = x + ox * len; _brY(2) = y + oy * len
    sb.strokePolylineTapered(_brX, _brY, 3, w + 2.6f, 2.2f, ir, ig, ib, 0.9f * a, 0.6f * a)
    sb.strokePolylineTapered(_brX, _brY, 3, w, 0.7f, r, g, b, a, 0.8f * a)
  }

  /** A little arc of electricity from (x0, y0) to (x1, y1), kinked once aside by `amp` (by `seed`):
    * ink, colour and a white core, thinning to its end. `sparkArc`'s four points fold at this size. */
  private def zap(sb: ShapeBatch, x0: Float, y0: Float, x1: Float, y1: Float, amp: Float, seed: Int, w: Float,
                  r: Float, g: Float, b: Float, ir: Float, ig: Float, ib: Float, cr: Float, cg: Float, cb: Float,
                  a: Float): Unit = {
    if (a <= 0.02f) return
    val dx = x1 - x0; val dy = y1 - y0
    val len = Math.sqrt(dx * dx + dy * dy).toFloat
    if (len < 1f) return
    val off = (if (hash2(seed, 1) > 0f) 1f else -1f) * amp * (0.6f + 0.4f * Math.abs(hash2(seed, 2)))
    _brX(0) = x0; _brY(0) = y0
    _brX(1) = x0 + dx * 0.45f - dy / len * off; _brY(1) = y0 + dy * 0.45f + dx / len * off
    _brX(2) = x1; _brY(2) = y1
    sb.strokePolylineTapered(_brX, _brY, 3, w + 2.6f, 2f, ir, ig, ib, 0.9f * a, 0.5f * a)
    sb.strokePolylineTapered(_brX, _brY, 3, w, 0.6f, r, g, b, a, 0.7f * a)
    sb.strokePolylineTapered(_brX, _brY, 3, w * 0.4f, 0.3f, cr, cg, cb, a, 0.5f * a)
  }

  /**
   * Lightning: a crackling head at the hitbox, and the channel it has just drawn left standing behind
   * it (see Electricity above), thick and inked as a cartoon bolt, flashing white every fourth strike,
   * with forks cracking off it and sparks spat out of it. `heavy` (chain lightning, the Tesla's fork)
   * is thicker, reaches further back, forks twice and crackles more round the head. `style` is whose:
   * what its head is.
   */
  private def drawLightning(proj: Projectile, sx: Float, sy: Float, sb: ShapeBatch, tick: Int,
                            lr: Float, lg: Float, lb: Float, heavy: Boolean, style: Int): Unit = {
    val phase = (tick + proj.id * 41) * 0.5
    computeAllDynamics(proj, lr, lg, lb, phase)
    val a = dynAlpha
    val ds = Math.min(dynScale, 1.35f)
    // Its inks and its core
    val ir = inkOf(lr, 0.08f); val ig = inkOf(lg, 0.05f); val ib = inkOf(lb, 0.2f)
    val cr = mix(lr, 1f, 0.82f); val cg = mix(lg, 1f, 0.82f); val cb = mix(lb, 1f, 0.7f)
    // Its flight line in world units, and how that lies on screen
    val wl = Math.sqrt(proj.dx * proj.dx + proj.dy * proj.dy).toFloat
    val ux = if (wl > 1e-4f) proj.dx / wl else 1f
    val uy = if (wl > 1e-4f) proj.dy / wl else 0f
    val esx = (ux - uy) * 20f; val esy = (ux + uy) * 10f
    val spp = Math.max(1f, Math.sqrt(esx * esx + esy * esy).toFloat) // screen units per world unit
    val ndx = esx / spp; val ndy = esy / spp
    val nx = -ndy; val ny = ndx
    // How far along its line it is: a coordinate fixed to the ground, which the kinks are keyed on
    val along = proj.getX * ux + proj.getY * uy
    val gap = 9f * ds
    val stepW = gap / spp
    val trail = (if (heavy) 96f else 80f) * ds
    val epoch = (tick + proj.id * 7) / 3
    val seed = proj.id * 131
    val strike = 0.9f + 0.1f * hash2(seed + 3, epoch)
    val flash = if (((epoch + proj.id) & 3) == 0) 1f else 0f

    _bnX(0) = sx; _bnY(0) = sy; _bnT(0) = 0f
    var n = 1
    var k = Math.floor(along / stepW).toInt
    var more = true
    while (more && n < BOLT_MAX) {
      val d = (along - k * stepW) * spp
      if (d > trail) more = false
      else {
        if (d > gap * 0.4f) {
          val jag =
            if ((k & 1) == 0) kink(seed, k) + hash2(seed + 31 * epoch, k) * 1.6f
            else (kink(seed, k - 1) + kink(seed, k + 1)) * 0.5f + hash2(seed + 31 * epoch, k) * 3f
          // The kinks die away into the head, which is the hitbox
          val off = jag * ds * Math.min(1f, d / (gap * 2.2f))
          _bnX(n) = sx - ndx * d + nx * off; _bnY(n) = sy - ndy * d + ny * off
          _bnT(n) = d / trail
          n += 1
        }
        k -= 1
      }
    }
    val w = (if (heavy) 12f else 10f) * ds * strike

    // Forks: off a node partway back, forward and out the way the bolt was going, and never
    // reaching past the head; each kinked once. Not on every re-strike, so they flash in and out.
    // Drawn before the channel, so its ink covers their roots.
    var f = 0
    while (f < (if (heavy) 2 else 1)) {
      val hf = hash2(seed + 97, epoch * 3 + f)
      if (n > 5 && hf > -0.35f) {
        val at = 2 + (((hash2(seed + 13, epoch * 5 + f) + 1f) * 0.5f) * (n - 4)).toInt
        val side = if (hash2(seed + 29, epoch * 7 + f) > 0f) 1f else -1f
        val ang = 0.6f + 0.3f * (hash2(seed + 41, epoch * 11 + f) + 1f) * 0.5f
        val ca = Math.cos(ang).toFloat; val sa = Math.sin(ang).toFloat * side
        val fx = ndx * ca - ndy * sa; val fy = ndx * sa + ndy * ca
        val dAt = _bnT(at) * trail
        val flen = Math.min((22f + 12f * (hf + 1f) * 0.5f) * ds, (dAt - 4f) / ca)
        if (flen > 7f) {
          val qx = -fy; val qy = fx
          val kinkAt = 3.6f * ds * side
          var i = 0
          while (i < 4) {
            val t = i / 3f
            val off = if (i == 1) kinkAt else if (i == 2) -kinkAt * 0.5f else 0f
            _brX(i) = _bnX(at) + fx * flen * t + qx * off
            _brY(i) = _bnY(at) + fy * flen * t + qy * off
            i += 1
          }
          val fa = a * Math.min(1f, (1f - _bnT(at)) * 1.6f)
          val fw = w * 0.62f * (1f - _bnT(at) * 0.4f)
          sb.strokePolylineTapered(_brX, _brY, 4, fw + 4.4f, 2.6f, ir, ig, ib, 0.95f * fa, 0.7f * fa)
          sb.strokePolylineTapered(_brX, _brY, 4, fw, 0.9f, lr, lg, lb, fa, 0.85f * fa)
          sb.strokePolylineTapered(_brX, _brY, 4, fw * 0.36f, 0.3f, cr, cg, cb, fa, 0.6f * fa)
        }
      }
      f += 1
    }

    strokeChannel(sb, _bnX, _bnY, _bnT, n, w, lr, lg, lb, ir, ig, ib, cr, cg, cb, a, flash)

    // Crackle: a barb of light jumping off a corner or two of the zigzag, out the way it bends,
    // struck anew each time
    var c = 0
    while (c < 2 && n > 4) {
      val at = 1 + (((hash2(seed + 83, epoch * 5 + c) + 1f) * 0.5f) * (n - 3)).toInt
      val bx = _bnX(at) - (_bnX(at - 1) + _bnX(at + 1)) * 0.5f
      val by = _bnY(at) - (_bnY(at - 1) + _bnY(at + 1)) * 0.5f
      val bl = Math.sqrt(bx * bx + by * by).toFloat
      if (bl > 2f) {
        val ox = bx / bl; val oy = by / bl
        val ba = a * Math.min(1f, (1f - _bnT(at)) * 2f)
        val len = (6f + 5f * Math.abs(hash2(seed + 89, epoch * 3 + c))) * ds
        val x0 = _bnX(at) + ox * w * 0.35f; val y0 = _bnY(at) + oy * w * 0.35f
        _brX(0) = x0; _brY(0) = y0; _brX(1) = x0 + (ox - oy * 0.4f) * len; _brY(1) = y0 + (oy + ox * 0.4f) * len
        sb.strokePolylineTapered(_brX, _brY, 2, 5.4f * ds, 2f, ir, ig, ib, 0.9f * ba, 0.5f * ba)
        sb.strokePolylineTapered(_brX, _brY, 2, 2.6f * ds, 0.5f, lr, lg, lb, ba, 0.7f * ba)
      }
      c += 1
    }

    // Sparks spat sideways out of the channel, little zigzags flung off and falling as they fade
    var s = 0
    while (s < 3 && n > 3) {
      val life = ((tick + proj.id * 3 + s * 3) % 9) / 9f
      val born = (tick + proj.id * 3 + s * 3) / 9
      val at = 1 + (((hash2(seed + 71, born * 3 + s) + 1f) * 0.5f) * (n - 2)).toInt
      val side = if (hash2(seed + 73, born + s) > 0f) 1f else -1f
      val ox = nx * side * 0.85f - ndx * 0.5f; val oy = ny * side * 0.85f - ndy * 0.5f
      val dist = (5f + life * 15f) * ds
      val px2 = _bnX(Math.min(at, n - 1)) + ox * dist
      val py2 = _bnY(Math.min(at, n - 1)) + oy * dist + life * life * 9f
      zigSpark(sb, px2, py2, ox, oy, 9f * ds * (1f - life * 0.4f), 2.6f * ds, lr, lg, lb, ir, ig, ib, a * (1f - life))
      s += 1
    }

    // The head, re-struck with the channel: whose it is
    val hr = (if (heavy) 8.5f else 7f) * ds
    sb.fillOvalSoft(sx, sy, hr * 2.6f * dynGlow, hr * 2.2f * dynGlow, lr, lg, lb, 0.34f * a, 0f, 9)
    (style: @scala.annotation.switch) match {
      case ZAP_TESLA => plasmaGlobe(sb, sx, sy, hr, seed, epoch, lr, lg, lb, ir, ig, ib, cr, cg, cb, a, heavy)
      case ZAP_CLOCK => clockFace(sb, sx, sy, hr, seed, epoch, tick + proj.id * 13, lr, lg, lb, ir, ig, ib, a, heavy)
      case _ => burst(sb, sx, sy, hr, seed, epoch, lr, lg, lb, ir, ig, ib, cr, cg, cb, a, heavy, flash)
    }
    drawChargeCrackle(sx, sy, hr * 2f, lr, lg, lb, a, sb, phase, proj.chargeLevel)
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

  /** A circle of `n` points (up to 16) round (x, y) into _hdX/_hdY, from the table. */
  private def disc(x: Float, y: Float, r: Float, n: Int): Unit = {
    var i = 0
    while (i < n) { _hdX(i) = x + Glyphs.unitC(n, i) * r; _hdY(i) = y + Glyphs.unitS(n, i) * r; i += 1 }
  }

  /** The Stormcaller's head: a cartoon burst of electricity, six jagged spikes struck anew with every
    * re-strike, inked, its colour round a white-hot heart, two arcs crackling off it. */
  private def burst(sb: ShapeBatch, sx: Float, sy: Float, hr: Float, seed: Int, epoch: Int,
                    lr: Float, lg: Float, lb: Float, ir: Float, ig: Float, ib: Float,
                    cr: Float, cg: Float, cb: Float, a: Float, heavy: Boolean, flash: Float): Unit = {
    val rot = hash2(seed + 5, epoch) * 3.1416f
    var layer = 0
    while (layer < 3) {
      val add = if (layer == 0) 2.8f else 0f
      val k = if (layer == 2) 0.42f + 0.12f * flash else 1f
      var i = 0
      while (i < 12) {
        val ang = rot + i * 0.5236f
        val rr = (if ((i & 1) == 0) hr * (1.5f + 0.5f * hash2(seed + 7 + epoch, i)) else hr * 0.82f) * k + add
        _hdX(i) = sx + Math.cos(ang).toFloat * rr; _hdY(i) = sy + Math.sin(ang).toFloat * rr * 0.86f
        i += 1
      }
      (layer: @scala.annotation.switch) match {
        case 0 => sb.fillFan(sx, sy, _hdX, _hdY, 12, ir, ig, ib, 0.95f * a)
        case 1 => sb.fillFan(sx, sy, _hdX, _hdY, 12, lr, lg, lb, a)
        case _ => sb.fillFan(sx, sy, _hdX, _hdY, 12, mix(lr, 1f, 0.6f), mix(lg, 1f, 0.6f), mix(lb, 1f, 0.45f), a)
      }
      layer += 1
    }
    sb.fillOval(sx, sy, hr * 0.3f, hr * 0.27f, 1f, 1f, 1f, a, 8)
    var j = 0
    while (j < (if (heavy) 3 else 2)) {
      val ang = (rot + 0.6f + j * (6.2832f / (if (heavy) 3 else 2)) + hash2(seed + 61, epoch * 13 + j) * 0.7f)
      val al = hr * (2.2f + 0.6f * hash2(seed + 67, epoch * 17 + j))
      val ca = Math.cos(ang).toFloat; val sa = Math.sin(ang).toFloat
      zap(sb, sx + ca * hr * 1.1f, sy + sa * hr * 0.95f, sx + ca * al, sy + sa * al * 0.8f, al * 0.2f,
        seed + epoch * 19 + j * 3, 2.6f, lr, lg, lb, ir, ig, ib, cr, cg, cb, a)
      j += 1
    }
    glint(sb, sx - hr * 0.2f, sy - hr * 0.25f, hr * (1.1f + 0.5f * flash), 1f, 1f, 1f, 0.9f * a)
  }

  /** Tesla's head: a plasma globe, a ball of glass, dark blue inside, its filaments of light crackling
    * out from a white-hot middle to the glass, struck anew each re-strike, a shine on the glass. */
  private def plasmaGlobe(sb: ShapeBatch, sx: Float, sy: Float, hr: Float, seed: Int, epoch: Int,
                          lr: Float, lg: Float, lb: Float, ir: Float, ig: Float, ib: Float,
                          cr: Float, cg: Float, cb: Float, a: Float, heavy: Boolean): Unit = {
    val gr = hr * 1.45f
    // The glass: its ink, then one fan glowing violet at its heart and deep indigo at the glass
    disc(sx, sy, gr + 2.4f, 14)
    sb.fillFan(sx, sy, _hdX, _hdY, 14, ir, ig, ib, 0.95f * a)
    disc(sx, sy, gr, 14)
    sb.fillFanShaded(sx, sy, _hdX, _hdY, 14, 0.5f, 0.66f, 0.42f, 0.95f, a, 0.4f, 0.24f, 0.7f, a, 0.18f, 0.12f, 0.42f, a)
    // The filaments, out from the middle to the glass
    val rot = hash2(seed + 5, epoch) * 3.1416f
    var j = 0
    val nf = if (heavy) 4 else 3
    while (j < nf) {
      val ang = rot + j * (6.2832f / nf) + hash2(seed + 9, epoch * 7 + j) * 0.5f
      val ca = Math.cos(ang).toFloat; val sa = Math.sin(ang).toFloat
      var i = 0
      while (i < 4) {
        val t = i / 3f
        val off = if (i == 0 || i == 3) 0f else hash2(seed + 11 + epoch, j * 5 + i) * gr * 0.22f
        _brX(i) = sx + ca * gr * 0.92f * t - sa * off; _brY(i) = sy + sa * gr * 0.92f * t + ca * off
        i += 1
      }
      sb.strokePolylineTapered(_brX, _brY, 4, 2.6f, 1.6f, 0.92f, 0.76f, 1f, a, 0.9f * a)
      j += 1
    }
    sb.fillOval(sx, sy, hr * 0.42f, hr * 0.42f, 1f, 1f, 1f, a, 8)
    // The glass's shine, up toward the light
    sb.fillOval(sx + KEY_LIGHT_X * gr * 0.45f, sy + KEY_LIGHT_Y * gr * 0.5f, gr * 0.3f, gr * 0.16f, 1f, 1f, 1f, 0.8f * a, 8)
    // And an arc jumping off it
    val ang = rot + 1.3f
    val ca = Math.cos(ang).toFloat; val sa = Math.sin(ang).toFloat
    zap(sb, sx + ca * gr, sy + sa * gr * 0.9f, sx + ca * gr * 2.1f, sy + sa * gr * 1.8f, gr * 0.3f,
      seed + epoch * 19, 2.4f, lr, lg, lb, ir, ig, ib, cr, cg, cb, a)
  }

  /** The Chronomancer's head: a clock face, cream in a gold rim, inked, its two hands spinning, and
    * lightning crackling off its rim. */
  private def clockFace(sb: ShapeBatch, sx: Float, sy: Float, hr: Float, seed: Int, epoch: Int, clock: Int,
                        lr: Float, lg: Float, lb: Float, ir: Float, ig: Float, ib: Float, a: Float,
                        heavy: Boolean): Unit = {
    val cr0 = hr * 1.5f
    disc(sx, sy, cr0 + 2.6f, 14)
    sb.fillFan(sx, sy, _hdX, _hdY, 14, ir, ig, ib, 0.95f * a)
    disc(sx, sy, cr0, 14)
    sb.fillFan(sx, sy, _hdX, _hdY, 14, lr, lg, lb, a)
    disc(sx, sy, cr0 * 0.74f, 14)
    sb.fillFanShaded(sx + KEY_LIGHT_X * cr0 * 0.25f, sy + KEY_LIGHT_Y * cr0 * 0.25f, _hdX, _hdY, 14, 0.6f,
      1f, 1f, 0.96f, a, 1f, 0.96f, 0.84f, a, 0.93f, 0.84f, 0.66f, a)
    // Its four hours marked
    var q = 0
    while (q < 4) {
      val c = if (q == 0) 1f else if (q == 2) -1f else 0f
      val s = if (q == 1) 1f else if (q == 3) -1f else 0f
      sb.strokeLine(sx + c * cr0 * 0.5f, sy + s * cr0 * 0.5f, sx + c * cr0 * 0.68f, sy + s * cr0 * 0.68f, 1.6f, ir, ig, ib, a)
      q += 1
    }
    // The hands, quick: the minute hand round twice a second, the hour hand a twelfth of that
    val m = clock * 0.21f; val h = clock * 0.0175f + 1f
    sb.strokeLine(sx, sy, sx + Math.cos(m).toFloat * cr0 * 0.62f, sy + Math.sin(m).toFloat * cr0 * 0.62f, 1.7f, ir, ig, ib, a)
    sb.strokeLine(sx, sy, sx + Math.cos(h).toFloat * cr0 * 0.4f, sy + Math.sin(h).toFloat * cr0 * 0.4f, 2.4f, ir, ig, ib, a)
    sb.fillOval(sx, sy, 1.6f, 1.6f, lr, lg, lb, a, 6)
    // Lightning off its rim
    val rot = hash2(seed + 5, epoch) * 3.1416f
    var j = 0
    while (j < (if (heavy) 3 else 2)) {
      val ang = rot + j * (6.2832f / (if (heavy) 3 else 2))
      val ca = Math.cos(ang).toFloat; val sa = Math.sin(ang).toFloat
      val al = cr0 * (1.9f + 0.4f * hash2(seed + 67, epoch * 17 + j))
      zap(sb, sx + ca * cr0, sy + sa * cr0, sx + ca * al, sy + sa * al * 0.85f, al * 0.2f,
        seed + epoch * 19 + j * 3, 2.6f, lr, lg, lb, ir, ig, ib, 1f, 0.96f, 0.8f, a)
      j += 1
    }
    glint(sb, sx + KEY_LIGHT_X * cr0 * 0.5f, sy + KEY_LIGHT_Y * cr0 * 0.55f, cr0 * 0.55f, 1f, 1f, 1f, 0.85f * a)
  }

  // A thunder strike: its bolt, and its cloud's outline (the union of seven puffs, seen from its middle,
  // made once) and the puffs lit on its top
  private val _tsX = new Array[Float](17)
  private val _tsY = new Array[Float](17)
  private val CLOUD_PUFFS = Array(
    -18f, 3f, 9f,   -9f, -4f, 12f,   3f, -7f, 13f,   15f, -2f, 10f,   21f, 4f, 7.5f,   0f, 4f, 11f,   -10f, 5f, 9f)
  private final val CLOUD_N = 36
  /** How far from the cloud's middle (0, 0) its edge is, the way each of CLOUD_N rays points. */
  private val CLOUD_R: Array[Float] = Array.tabulate(CLOUD_N) { i =>
    val th = i * 2 * Math.PI / CLOUD_N
    val dx = Math.cos(th); val dy = Math.sin(th)
    var best = 0.0
    var p = 0
    while (p < CLOUD_PUFFS.length) {
      val cx = CLOUD_PUFFS(p); val cy = CLOUD_PUFFS(p + 1); val rr = CLOUD_PUFFS(p + 2)
      // The far crossing of the ray (dx, dy) from the middle with the puff (rr across, 0.82 as tall)
      val ex = cx / rr; val ey = cy / (rr * 0.82); val ux = dx / rr; val uy = dy / (rr * 0.82)
      val qa = ux * ux + uy * uy; val qb = -2 * (ux * ex + uy * ey); val qc = ex * ex + ey * ey - 1
      val disc = qb * qb - 4 * qa * qc
      if (disc >= 0) best = Math.max(best, (-qb + Math.sqrt(disc)) / (2 * qa))
      p += 3
    }
    best.toFloat
  }
  private val _clX = new Array[Float](CLOUD_N)
  private val _clY = new Array[Float](CLOUD_N)

  /**
   * Thunder Strike: a storm cloud rolling over the ground with lightning striking down out of it
   * onto the spot it is over — which is the projectile, so the strike lands on the hitbox. It
   * re-strikes fifteen times a second, every fifth strike a full flash, each laying a ring on the
   * ground and a burst where it lands. The cloud is the Stormcaller's own: dark and swollen, inked as
   * one, lit on its top and from underneath by its strike, scowling, rain falling from it. The old one
   * was the same fixed zigzag on every frame, with its splash drawn 36px below the hitbox.
   */
  private[projectiles] def drawThunderStrike(proj: Projectile, sx: Float, sy: Float, sb: ShapeBatch, tick: Int): Unit = {
    val phase = (tick + proj.id * 31) * 0.5
    computeAllDynamics(proj, 1f, 0.9f, 0.35f, phase)
    val a = dynAlpha
    val ds = Math.min(dynScale, 1.3f)
    val bc = _chgBright
    val lr = 1f; val lg = 0.84f; val lb = 0.12f
    val ir = 0.12f; val ig = 0.1f; val ib = 0.24f
    val clock = tick + proj.id * 5
    val epoch = clock / 4
    val within = (clock % 4) / 4f
    val big = epoch % 5 == 0
    val flash = if (big) 1f else 0.62f + 0.2f * hash2(proj.id, epoch)
    val cx = sx + Math.sin(phase * 0.21).toFloat * 2f * ds
    val cy = sy - 84f * ds + Math.sin(phase * 0.33).toFloat * 2.5f * ds
    val cs = ds * 1.25f

    // On the ground: the cloud's shadow, the strike's light, and a ring from the last strike
    sb.fillOvalSoft(sx, sy + 2f, 36f * ds, 12f * ds, 0.05f, 0.05f, 0.1f, 0.36f * a, 0f, 9)
    sb.fillOvalSoft(sx, sy, 30f * ds * flash, 11f * ds * flash, lr, lg, lb, 0.5f * flash * a, 0f, 9)
    val rr = (6f + within * 24f) * ds
    sb.strokeOval(sx, sy, rr + 1.4f, rr * 0.38f + 1.4f, 4.4f * (1f - within) * ds, ir, ig, ib, 0.7f * (1f - within) * a, 18)
    sb.strokeOval(sx, sy, rr, rr * 0.38f, 2.6f * (1f - within) * ds, lr, lg, lb, 0.9f * (1f - within) * a, 18)

    // Rain under the cloud, slanting with its roll
    var d = 0
    while (d < 5) {
      val t = Glyphs.loop(tick, 0.09, d * 0.37 + proj.id * 0.21)
      val rx = cx + (-17f + d * 8.5f + hash2(proj.id + 3, d) * 3f) * cs
      val ry = cy + (12f + t * 34f) * cs
      sb.strokeLine(rx, ry, rx - 2.2f * cs, ry + 6.5f * cs, 1.9f, 0.7f, 0.8f, 1f, 0.85f * (1f - t) * a)
      d += 1
    }

    // The bolt, from the cloud's belly down to the ground point: the lightning-bolt zigzag, a
    // kink to alternate sides at every other point by an uneven amount, and the points between
    // knocked aside a little afresh with every strike. Midpoint displacement, tried first, came
    // out as a thin wavering thread — not what a storm's strike is drawn as.
    val n = 9
    val topX = cx + hash2(proj.id + 1, epoch) * 5f * ds; val topY = cy + 12f * cs
    var i = 0
    while (i < n) {
      val t = i.toFloat / (n - 1)
      val kinkX =
        if (i == 0 || i == n - 1) 0f
        else if ((i & 1) == 1) (if (((i >> 1) & 1) == 0) 1f else -1f) * (6.5f + 4f * Math.abs(hash2(proj.id * 7 + epoch * 131, i)))
        else hash2(proj.id * 11 + epoch * 137, i) * 3f
      _tsX(i) = topX + (sx - topX) * t + kinkX * ds
      _tsY(i) = topY + (sy - topY) * t + hash2(proj.id * 13 + epoch * 139, i) * 2f * ds
      i += 1
    }
    val w = (if (big) 15f else 12.5f) * ds
    // (No glow stroked along it: thirty wide round a zigzag's corners it folded into flat panels.)
    // Forks first, down and away from it, so its ink covers their roots
    var f = 0
    while (f < (if (big) 2 else 1)) {
      val at = 3 + ((hash2(proj.id + 17, epoch * 3 + f) + 1f) * 1.5f).toInt
      val side = if (hash2(proj.id + 19, epoch * 5 + f) > 0f) 1f else -1f
      val flen = (20f + 8f * hash2(proj.id + 23, epoch * 7 + f)) * ds
      val fx = side * 0.72f; val fy = 0.69f
      var i = 0
      while (i < 4) {
        val t = i / 3f
        val off = if (i == 1) 3.6f * ds * side else if (i == 2) -1.8f * ds * side else 0f
        _brX(i) = _tsX(at) + fx * flen * t - fy * off
        _brY(i) = _tsY(at) + fy * flen * t + fx * off
        i += 1
      }
      sb.strokePolylineTapered(_brX, _brY, 4, w * 0.45f + 4f, 2.4f, ir, ig, ib, 0.9f * a, 0.5f * a)
      sb.strokePolylineTapered(_brX, _brY, 4, w * 0.45f, 0.6f, lr, lg, lb, a, 0.6f * a)
      sb.strokePolylineTapered(_brX, _brY, 4, w * 0.18f, 0.3f, 1f, 1f, 0.9f, a, 0.4f * a)
      f += 1
    }
    sb.strokePolylineTapered(_tsX, _tsY, n, w * 0.7f + 4.4f, w + 4.4f, ir, ig, ib, 0.95f * a, 0.95f * a)
    sb.strokePolylineTapered(_tsX, _tsY, n, w * 0.7f, w, lr, lg, lb, a, a)
    sb.strokePolylineTapered(_tsX, _tsY, n, w * 0.2f, w * 0.3f, 1f, 1f, mix(0.8f, 1f, bc), a, a)

    // Where it lands: a burst on the ground, a white-hot flash, and sparks thrown up off it
    var layer = 0
    while (layer < 3) {
      val k = (if (layer == 2) 0.5f else 1f) * flash
      val add = if (layer == 0) 2.6f else 0f
      var j = 0
      while (j < 12) {
        val ang = j * 0.5236f + epoch * 0.9f
        val rad = (if ((j & 1) == 0) (16f + 6f * hash2(proj.id + 43, epoch * 12 + j)) * ds else 7.5f * ds) * k + add
        _hdX(j) = sx + Math.cos(ang).toFloat * rad; _hdY(j) = sy + Math.sin(ang).toFloat * rad * 0.5f
        j += 1
      }
      (layer: @scala.annotation.switch) match {
        case 0 => sb.fillFan(sx, sy, _hdX, _hdY, 12, ir, ig, ib, 0.85f * a)
        case 1 => sb.fillFan(sx, sy, _hdX, _hdY, 12, lr, lg, lb, a)
        case _ => sb.fillFan(sx, sy, _hdX, _hdY, 12, 1f, 1f, 0.86f, a)
      }
      layer += 1
    }
    var kk = 0
    while (kk < 4) {
      val ang = -Math.PI * (0.12 + 0.76 * ((hash2(proj.id + 31, epoch * 7 + kk) + 1f) * 0.5f))
      val ca = Math.cos(ang).toFloat; val sa = Math.sin(ang).toFloat
      val dist = (6f + within * 18f) * ds
      val px2 = sx + ca * dist; val py2 = sy + sa * dist * 0.7f + within * within * 10f * ds
      zigSpark(sb, px2, py2, ca, sa * 0.8f, 7f * ds, 2.2f * ds, lr, lg, lb, ir, ig, ib, (1f - within) * a)
      kk += 1
    }

    // The cloud, over the top of its own bolt: its outline inked as one, slate, lit toward its top
    // and darkening to its rim; its top puffs lit, its belly lit by the strike; and scowling
    val wob = 0.035f
    i = 0
    while (i < CLOUD_N) {
      val th = i * (2 * Math.PI / CLOUD_N)
      val rad = CLOUD_R(i) * cs * (1f + wob * Math.sin(phase * 0.9 + i * 1.7).toFloat)
      _clX(i) = cx + Math.cos(th).toFloat * (rad + 2.6f); _clY(i) = cy + Math.sin(th).toFloat * (rad + 2.6f)
      i += 1
    }
    sb.fillFan(cx, cy, _clX, _clY, CLOUD_N, ir * 0.7f, ig * 0.7f, ib * 0.7f, 0.96f * a)
    i = 0
    while (i < CLOUD_N) {
      val th = i * (2 * Math.PI / CLOUD_N)
      val rad = CLOUD_R(i) * cs * (1f + wob * Math.sin(phase * 0.9 + i * 1.7).toFloat)
      _clX(i) = cx + Math.cos(th).toFloat * rad; _clY(i) = cy + Math.sin(th).toFloat * rad
      i += 1
    }
    sb.fillFanShaded(cx - 3f * cs, cy - 6f * cs, _clX, _clY, CLOUD_N, 0.55f,
      0.56f, 0.59f, 0.7f, a, 0.38f, 0.4f, 0.52f, a, 0.24f, 0.25f, 0.36f, a)
    // Its top puffs lit
    var p = 3
    while (p < 12) {
      val pr = CLOUD_PUFFS(p + 2) * cs
      sb.fillOval(cx + (CLOUD_PUFFS(p) - pr * 0.12f / cs) * cs, cy + CLOUD_PUFFS(p + 1) * cs - pr * 0.3f,
        pr * 0.55f, pr * 0.36f, 0.66f, 0.69f, 0.8f, 0.9f * a, 10)
      p += 3
    }
    // Its belly, lit by its own strike
    sb.fillOvalSoft(cx, cy + 9f * cs, 20f * cs, 5.5f * cs, lr, lg, lb, 0.6f * flash * a, 0f, 9)
    // The scowl: two eyes under heavy brows, slanting down to the middle
    val eyeY = cy + 1.5f * cs
    var e = 0
    while (e < 2) {
      val side = if (e == 0) -1f else 1f
      val ex = cx + side * 6f * cs
      sb.fillOval(ex, eyeY, 2.6f * cs, 2.3f * cs, 1f, 1f, 0.94f, a, 8)
      sb.fillOval(ex - side * 0.6f * cs, eyeY + 0.5f * cs, 1.3f * cs, 1.4f * cs, ir, ig, ib, a, 6)
      sb.strokeLine(ex + side * 3.8f * cs, eyeY - 4.4f * cs, ex - side * 2.6f * cs, eyeY - 1.9f * cs, 2.2f * cs, ir, ig, ib, a)
      e += 1
    }
    if (hash2(proj.id + 37, epoch) > 0.2f)
      zap(sb, cx - 14f * cs, cy + 6f * cs + hash2(proj.id + 41, epoch) * 2f * cs, cx + 12f * cs, cy + 7f * cs, 3.4f * ds,
        proj.id * 3 + epoch, 2.2f * ds, lr, lg, lb, ir, ig, ib, 1f, 1f, 0.86f, 0.85f * a)
  }
}
