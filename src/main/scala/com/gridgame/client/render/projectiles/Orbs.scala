package com.gridgame.client.render.projectiles

import com.gridgame.client.gl.ShapeBatch
import GLProjectileRenderers.Renderer
import ProjectileKit._
import Glyphs.{_gx, _gy, teardropPts, lumpPts, unitC, unitS, hash01, loop}

/**
 * The orbs (energyBolt): what a mage, a beast or a mob throws that is a ball of something. They were all
 * one lit sphere under a comet tail, told apart by what stood outside it; at the size a player sees them
 * eleven fire attacks of seven characters were one orange disc with spikes behind it (a pumpkin), and the
 * mobs' splash and snowball one pale dot. Each style is now drawn as what it is, inked round its whole
 * silhouette, in flat tones lit from the upper left with a hard shine, and moving as it does:
 *
 *  - fire is a flame, one shape, its head on the hitbox and its tail streaming back and up, licks of
 *    flame peeling off its sides and embers rising off it ([[flame]]); the Phoenix's has wings and three
 *    tail plumes, the Chef's flambé burns blue at its heart, the Magma Knight's is a lump of rock in it,
 *    cracked and glowing, dripping lava and trailing smoke, Ember's a live coal tumbling in a spray of
 *    sparks, and the Astronomer's meteor a cratered stone in a sheath of gold fire with stars in its wake;
 *  - a soul is a little ghost, its tail fluttering, its arms out, wailing; the Warlock's death coil a
 *    dark orb wound in a coil of its green fire, and his death bolt an eclipse, dark at its heart and lit
 *    at its rim, inside its orbit;
 *  - the Wizard's arcane bolt sits in a magic circle turning in the ground plane, a star in its heart and
 *    sparkles left behind; the charm is a glossy heart beating, little hearts floating off it; the star
 *    bolt a faceted star whose faces catch the light as it turns;
 *  - goo, mud, spores, water and snow are lumps of themselves (Glyphs.lumpPts), wobbling or rolling.
 *
 * Every shape is made from tables (Glyphs.teardropPts, lumpPts): an orb is drawn by the hundred.
 */
private[render] object Orbs {
  // ── energyBolt styles ──
  // Constants, not literals, because `registry` is a val built in textual order: a style
  // id declared below it reads 0 and silently renders the wrong shape.
  final val ORB_PLAIN   = 0   // the bare orb: a lit sphere and its comet tail
  final val ORB_FIRE    = 1   // a fireball: a flame, licks peeling off it
  final val ORB_RUNE    = 2   // the Wizard's: in a magic circle turning in the ground plane
  final val ORB_ORBIT   = 3   // the Warlock's death bolt: an eclipse inside a tilted orbit
  final val ORB_HEART   = 4   // a heart beating (charms)
  final val ORB_ASTRAL  = 5   // the Astronomer's star bolt: a faceted star
  final val ORB_SPIRIT  = 6   // a soul: a little ghost wailing
  final val ORB_TOXIC   = 7   // a glob of bubbling poison
  final val ORB_SWARM   = 8   // a cloud of nanites round a chip
  final val ORB_MUD     = 10  // a wet glob of mud flinging drops, with no glow at all
  final val ORB_MAGMA   = 11  // the Magma Knight's and Cerberus's: molten rock wreathed in fire
  final val ORB_PHOENIX = 12  // the Phoenix's: a bird of flame
  final val ORB_EMBER   = 13  // Ember's: a live coal in a spray of sparks
  final val ORB_FLAMBE  = 14  // the Chef's: brandy alight, blue at its heart
  final val ORB_COIL    = 15  // the Warlock's death coil: a dark orb wound in a coil of green fire
  final val ORB_METEOR  = 16  // the Astronomer's falling star: a stone in gold fire
  final val ORB_SPORE   = 17  // a puff of spores
  final val ORB_WATER   = 18  // a gout of water
  final val ORB_SNOW    = 19  // a snowball

  /**
   * Half of a ring orbiting an orb, plus the motes riding that half. `front` picks the half
   * nearer the camera, which the caller draws *over* the body while the other half goes
   * behind it — the orb passing through the ring is the whole reason this reads as an orbit
   * and not as a halo painted around the outside.
   *
   * The ring's major axis is screen-horizontal at every heading. Turning it onto the travel
   * vector would make "front" swing to whichever side of the ellipse currently has the
   * larger screen y, and the ring would flip through the orb every time the shot changed
   * direction.
   */
  private def orbitHalf(sb: ShapeBatch, sx: Float, sy: Float, a: Float, b: Float,
                        spin: Double, front: Boolean, motes: Int,
                        r: Float, g: Float, bl: Float, alpha: Float): Unit = {
    if (alpha <= 0.01f) return
    val base = if (front) 0f else Math.PI.toFloat
    val br = bright(r); val bg = bright(g); val bb = bright(bl)
    // An ink line, then the lit edge on top. The ink is what keeps the ring visible where it crosses
    // the orb, and on sand and snow.
    sb.strokeArc(sx, sy, a, b, base, Math.PI.toFloat, 4.2f, outline(r), outline(g), outline(bl), 0.85f * alpha, 10)
    sb.strokeArc(sx, sy, a, b, base, Math.PI.toFloat, 2.2f, br, bg, bb, 0.95f * alpha, 10)
    var i = 0
    while (i < motes) {
      val t = spin + i * (Math.PI * 2 / motes)
      val st = Math.sin(t).toFloat
      if ((st >= 0f) == front) {
        val ct = Math.cos(t).toFloat
        val mx = sx + a * ct; val my = sy + b * st
        sb.fillOval(mx, my, 4.4f, 4f, outline(r), outline(g), outline(bl), 0.9f * alpha, 8)
        sb.fillOval(mx, my, 3.2f, 2.8f, br, bg, bb, alpha, 8)
        sb.fillOval(mx - 0.8f, my - 0.9f, 1.3f, 1.1f, 1f, 1f, 1f, 0.9f * alpha, 6)
      }
      i += 1
    }
  }

  // A comet tail's four points, as fractions of its length, and its width and alpha at each.
  // Widths are per point, so where the points sit shapes the taper: nearly the orb's own width
  // where it leaves the orb (a teardrop, not a stalk), then a long thin wisp.
  private val TAIL_T = Array(0f, 0.36f, 0.66f, 1f)
  private val TAIL_W = Array(1f, 0.84f, 0.42f, 0.02f)
  private val TAIL_A = Array(1f, 0.78f, 0.36f, 0f)

  /**
   * A comet tail `len` long streaming back along (-ndx, -ndy) from (sx, sy), `w0` wide at its
   * root. Straight, and made of light: a tail swung from side to side behind a round head is a
   * tadpole swimming, and a narrow opaque one is a stalk. (Bolts, Vortices and Arsenal draw with it.)
   */
  private[projectiles] def cometTail(sb: ShapeBatch, sx: Float, sy: Float, ndx: Float, ndy: Float,
                        len: Float, w0: Float, r: Float, g: Float, b: Float, a0: Float): Unit = {
    if (a0 <= 0.01f || len < 2f) return
    var i = 0
    while (i < 4) {
      val t = TAIL_T(i)
      _pvX(i) = sx - ndx * len * t; _pvY(i) = sy - ndy * len * t
      _pvW(i) = w0 * TAIL_W(i); _pvA(i) = a0 * TAIL_A(i)
      i += 1
    }
    sb.strokePolylineVar(_pvX, _pvY, _pvW, _pvA, 4, r, g, b)
  }

  /** Bright specks shed off the back of an orb and left behind, fading. (Spirits, Relics and Necromancy
    * draw with it.) */
  private[projectiles] def shedMotes(sb: ShapeBatch, sx: Float, sy: Float, ndx: Float, ndy: Float, rad: Float,
                        n: Int, r: Float, g: Float, b: Float, p: Float, tick: Int, id: Int): Unit = {
    val px = -ndy; val py = ndx
    var i = 0
    while (i < n) {
      val t = ((tick * 0.045 + i.toFloat / n + id * 0.37) % 1.0).toFloat
      val side = if ((i & 1) == 0) 1f else -1f
      val back = rad * (0.8f + t * 2.6f)
      val lat = side * rad * (0.3f + 0.45f * t) * (0.7f + 0.3f * Math.sin(i * 2.3 + id).toFloat)
      val ms = (1f - t) * rad * 0.085f + 0.7f
      sb.fillOval(sx - ndx * back + px * lat, sy - ndy * back + py * lat, ms, ms, r, g, b, 0.85f * (1f - t) * p, 6)
      i += 1
    }
  }

  // ── Shared pieces ──

  // The way a flame's tail goes: behind it, lifted a little (written by tailDir). A tail that rises
  // must have somewhere to go at every heading, so it is what is behind plus a lift, normalised.
  private var _tdx = -1f; private var _tdy = 0f
  private def tailDir(ndx: Float, ndy: Float, lift: Float): Unit = {
    val x = -ndx; val y = -ndy - lift
    val l = Math.max(1e-3f, Math.sqrt(x * x + y * y).toFloat)
    _tdx = x / l; _tdy = y / l
  }

  // A fire's tones, set by whoever draws one: ink, the deep outer flame, the middle, the light inner
  // and the white-hot core
  private var fiR = 0f; private var fiG = 0f; private var fiB = 0f
  private var f1R = 0f; private var f1G = 0f; private var f1B = 0f
  private var f2R = 0f; private var f2G = 0f; private var f2B = 0f
  private var f3R = 0f; private var f3G = 0f; private var f3B = 0f
  private var fcR = 1f; private var fcG = 1f; private var fcB = 0.9f

  private def firePalette(ir: Float, ig: Float, ib: Float, r1: Float, g1: Float, b1: Float,
                          r2: Float, g2: Float, b2: Float, r3: Float, g3: Float, b3: Float,
                          cr: Float, cg: Float, cb: Float): Unit = {
    fiR = ir; fiG = ig; fiB = ib; f1R = r1; f1G = g1; f1B = b1; f2R = r2; f2G = g2; f2B = b2
    f3R = r3; f3G = g3; f3B = b3; fcR = cr; fcG = cg; fcB = cb
  }

  /**
   * A flame as one shape: its round head `R` across on (x, y), its tail `L` along (tdx, tdy), wavering,
   * inked round ([[inkTeardrop]]), then three tones each inside the last on the one spine (as the
   * foxfire) and a white-hot heart toward its front; and `licks` tongues of flame peeling back off its
   * sides, each one layer shaded across from the middle tone to the deep and tucked under the body's ink,
   * flickering longer and shorter. In the palette [[firePalette]] last set.
   *
   * The fire it replaced was a disc with eighteen tapering strokes stood round its back, three layers of
   * six: at a player's size an orange egg yolk with a ruff of spikes, the same for eleven attacks.
   */
  private def flame(sb: ShapeBatch, x: Float, y: Float, R: Float, tdx: Float, tdy: Float, L: Float,
                    licks: Int, phase: Double, p: Float, seed: Int): Unit = {
    val qx = -tdy; val qy = tdx
    val inkW = clampF(R * 0.12f, 1.6f, 3.2f)
    val wave = R * 0.22f
    val ph = phase * 2.1
    var j = 0
    while (j < licks) {
      val side = if ((j & 1) == 0) 1f else -1f
      val k = j >> 1
      val flick = 0.66f + 0.34f * Math.sin(phase * 3.3 + j * 2.3 + seed).toFloat
      val back = R * (0.12f + 0.6f * k)
      val out = R * (0.74f - 0.16f * k)
      val rx0 = x + tdx * back + qx * side * out; val ry0 = y + tdy * back + qy * side * out
      val ddx = tdx * 0.8f + qx * side * 0.6f; val ddy = tdy * 0.8f + qy * side * 0.6f
      val lr = R * (0.34f - 0.07f * k)
      val ll = R * (1.2f - 0.32f * k) * flick
      val curl = -side * lr * 0.8f
      inkTeardrop(sb, rx0, ry0, lr, ddx, ddy, ll, ll, curl, 0f, 0.0, fine = false, inkW, fiR, fiG, fiB, 0.95f * p)
      val n = teardropPts(rx0, ry0, lr, ddx, ddy, ll, ll, curl, 0f, 0.0, fine = false)
      sb.fillRibbonGradient(_gx, _gy, n, f2R, f2G, f2B, p, f1R, f1G, f1B, p)
      j += 1
    }
    inkTeardrop(sb, x, y, R, tdx, tdy, L, L, 0f, wave, ph, fine = true, inkW, fiR, fiG, fiB, 0.95f * p)
    var n = teardropPts(x, y, R, tdx, tdy, L, L, 0f, wave, ph)
    sb.fillRibbon(_gx, _gy, n, f1R, f1G, f1B, p)
    n = teardropPts(x, y, R * 0.76f, tdx, tdy, L * 0.7f, L, 0f, wave, ph)
    sb.fillRibbon(_gx, _gy, n, f2R, f2G, f2B, p)
    n = teardropPts(x, y, R * 0.5f, tdx, tdy, L * 0.4f, L, 0f, wave, ph, fine = false)
    sb.fillRibbon(_gx, _gy, n, f3R, f3G, f3B, p)
    val hot = 0.9f + 0.1f * Math.sin(phase * 1.9).toFloat
    sb.fillOvalSoft(x - tdx * R * 0.14f, y - tdy * R * 0.14f, R * 0.36f * hot, R * 0.33f * hot,
      fcR, fcG, fcB, p, 0.55f * p, 9)
  }

  /**
   * The ink of a teardrop: a copy of it fattened by half the ink's width all round (as [[teardropPts]]
   * takes its arguments), filled behind it, its ink thinning toward the tail's tip as a brush's does. A
   * stroke round its outline is twice the vertices and indices for the same line.
   */
  private def inkTeardrop(sb: ShapeBatch, x: Float, y: Float, r: Float, dx: Float, dy: Float, len: Float,
                          spine: Float, curl: Float, wave: Float, phase: Double, fine: Boolean, w: Float,
                          ir: Float, ig: Float, ib: Float, a: Float): Unit = {
    val n = teardropPts(x, y, r + w * 0.5f, dx, dy, len + w * 0.6f, spine, curl, wave, phase, fine)
    sb.fillRibbon(_gx, _gy, n, ir, ig, ib, a)
  }

  /** Embers rising off the back of a fire and going out, inked, in the light tone fading to the deep. */
  private def embers(sb: ShapeBatch, x: Float, y: Float, tdx: Float, tdy: Float, R: Float, L: Float, n: Int,
                     tick: Int, id: Int, p: Float): Unit = {
    val qx = -tdy; val qy = tdx
    var e = 0
    while (e < n) {
      val t = loop(tick, 0.05, e.toDouble / n + id * 0.29)
      val side = if ((e & 1) == 0) 1f else -1f
      val back = R * 0.7f + t * L * 1.1f
      val lat = side * R * (0.4f + 0.55f * t) * (0.6f + 0.4f * hash01(id, e))
      val ex = x + tdx * back + qx * lat; val ey = y + tdy * back + qy * lat - t * t * R * 0.6f
      val es = (1f - t) * R * 0.1f + 0.9f
      sb.fillOval(ex, ey, es + 1.1f, es + 1.1f, fiR, fiG, fiB, 0.8f * (1f - t) * p, 6)
      sb.fillOval(ex, ey, es, es, mix(f3R, f1R, t), mix(f3G, f1G, t), mix(f3B, f1B, t), (1f - t) * p, 6)
      e += 1
    }
  }

  /** A ball's outline in _gx/_gy (n points, star-shaped about (cx, cy)) inked, then fanned from a point
    * toward the light in three tones: lit at the heart, the body, a rim at the edge. One layer for what
    * was an ink oval, a body oval, a soft lit oval and a glint. */
  private def ball(sb: ShapeBatch, cx: Float, cy: Float, rx: Float, ry: Float, n: Int, inkW: Float,
                   ir: Float, ig: Float, ib: Float, lr: Float, lg: Float, lb: Float,
                   br: Float, bg: Float, bb: Float, rr: Float, rg: Float, rb: Float, p: Float,
                   inner: Float = 0.55f): Unit = {
    inkFan(sb, cx, cy, n, inkW, ir, ig, ib, 0.95f * p)
    sb.fillFanShaded(cx + KEY_LIGHT_X * rx * 0.34f, cy + KEY_LIGHT_Y * ry * 0.34f, _gx, _gy, n, inner,
      lr, lg, lb, p, br, bg, bb, p, rr, rg, rb, p)
  }

  private val _inkX = new Array[Float](32)
  private val _inkY = new Array[Float](32)

  /** The ink of the outline in _gx/_gy (n points, star-shaped about (cx, cy)): the outline pushed out from
    * its middle by half the ink's width and fanned behind it. A stroke round it is twice the vertices. */
  private def inkFan(sb: ShapeBatch, cx: Float, cy: Float, n: Int, w: Float, ir: Float, ig: Float, ib: Float, a: Float): Unit = {
    val hw = w * 0.5f
    var i = 0
    while (i < n) {
      val ox = _gx(i) - cx; val oy = _gy(i) - cy
      val k = hw / Math.max(1e-3f, Math.sqrt(ox * ox + oy * oy).toFloat)
      _inkX(i) = _gx(i) + ox * k; _inkY(i) = _gy(i) + oy * k
      i += 1
    }
    sb.fillFan(cx, cy, _inkX, _inkY, n, ir, ig, ib, a)
  }

  /** A hard white shine on a ball, up toward the light: a bean and a dot. */
  private def shine(sb: ShapeBatch, cx: Float, cy: Float, rx: Float, ry: Float, a: Float): Unit = {
    sb.fillOval(cx + KEY_LIGHT_X * rx * 0.42f, cy + KEY_LIGHT_Y * ry * 0.5f, rx * 0.24f, ry * 0.14f, 1f, 1f, 1f, 0.92f * a, 8)
    sb.fillOval(cx + KEY_LIGHT_X * rx * 0.05f, cy + KEY_LIGHT_Y * ry * 0.72f, rx * 0.07f, ry * 0.06f, 1f, 1f, 1f, 0.8f * a, 6)
  }

  /** A four-pointed glint at (x, y), `rad` long, as two crossed diamonds. */
  private def glint(sb: ShapeBatch, x: Float, y: Float, rad: Float, r: Float, g: Float, b: Float, a: Float): Unit = {
    if (rad < 0.4f || a <= 0.01f) return
    _polyXs4(0) = x + rad; _polyYs4(0) = y; _polyXs4(1) = x; _polyYs4(1) = y + rad * 0.3f
    _polyXs4(2) = x - rad; _polyYs4(2) = y; _polyXs4(3) = x; _polyYs4(3) = y - rad * 0.3f
    sb.fillPolygon(_polyXs4, _polyYs4, 4, r, g, b, a)
    _polyXs4(0) = x + rad * 0.3f; _polyYs4(0) = y; _polyXs4(1) = x; _polyYs4(1) = y + rad
    _polyXs4(2) = x - rad * 0.3f; _polyYs4(2) = y; _polyXs4(3) = x; _polyYs4(3) = y - rad
    sb.fillPolygon(_polyXs4, _polyYs4, 4, r, g, b, a)
  }

  /** An inked drop at (x, y), `rad` across, drawn out `stretch` down the screen. */
  private def drop(sb: ShapeBatch, x: Float, y: Float, rad: Float, stretch: Float, ir: Float, ig: Float, ib: Float,
                   r: Float, g: Float, b: Float, a: Float): Unit = {
    if (a <= 0.01f) return
    sb.fillOval(x, y, rad + 1.1f, rad * stretch + 1.1f, ir, ig, ib, 0.9f * a, 8)
    sb.fillOval(x, y, rad, rad * stretch, r, g, b, a, 8)
  }

  /**
   * Energy orb, and everything thrown that is a ball of something: a style is drawn as what it is (see
   * the object's doc). The head is on (sx, sy) and as big as the orb it replaced; whatever streams off it
   * goes behind.
   */
  private[projectiles] def energyBolt(r: Float, g: Float, b: Float, size: Float = 20f, style: Int = ORB_PLAIN): Renderer =
    (proj, sx, sy, sb, tick) => {
      val phase = (tick + proj.id * 37) * 0.35
      computeAllDynamics(proj, r, g, b, phase)
      // Steady: the body holds its strength; only what is inside it breathes
      val p = dynAlpha
      val dr = _evoR; val dg = _evoG; val db = _evoB
      val breath = 0.97f + 0.03f * Math.sin(phase * 0.8).toFloat
      val sz = size * 1.4f * dynScale * breath
      screenDir(proj)
      val ndx = _sdx; val ndy = _sdy
      val tailLen = sz * 2.5f * dynTrail * (0.93f + 0.07f * Math.sin(phase * 2.3).toFloat)
      val id = proj.id
      style match {
        case ORB_FIRE    => drawFireball(sb, sx, sy, ndx, ndy, sz, tailLen, dr, dg, db, p, phase, tick, id, flambe = false)
        case ORB_FLAMBE  => drawFireball(sb, sx, sy, ndx, ndy, sz, tailLen, dr, dg, db, p, phase, tick, id, flambe = true)
        case ORB_PHOENIX => drawPhoenix(sb, sx, sy, ndx, ndy, sz, tailLen, p, phase, tick, id)
        case ORB_MAGMA   => drawMagma(sb, sx, sy, ndx, ndy, sz, tailLen, p, phase, tick, id)
        case ORB_EMBER   => drawEmber(sb, sx, sy, ndx, ndy, sz, tailLen, p, phase, tick, id)
        case ORB_METEOR  => drawMeteor(sb, sx, sy, ndx, ndy, sz, tailLen, p, phase, tick, id)
        case ORB_SPIRIT  => drawGhost(sb, sx, sy, ndx, ndy, sz, tailLen, dr, dg, db, p, phase, tick, id)
        case ORB_COIL    => drawCoil(sb, sx, sy, ndx, ndy, sz, tailLen, dr, dg, db, p, phase, tick, id)
        case ORB_RUNE    => drawArcane(sb, sx, sy, ndx, ndy, sz, tailLen, dr, dg, db, p, phase, tick, id)
        case ORB_ORBIT   => drawEclipse(sb, sx, sy, ndx, ndy, sz, tailLen, dr, dg, db, p, phase, tick, id)
        case ORB_HEART   => drawHeart(sb, sx, sy, ndx, ndy, sz, tailLen, dr, dg, db, p, phase, tick, id)
        case ORB_ASTRAL  => drawStar(sb, sx, sy, ndx, ndy, sz, tailLen, dr, dg, db, p, phase, tick, id)
        case ORB_TOXIC   => drawGoo(sb, sx, sy, ndx, ndy, sz, tailLen, dr, dg, db, p, phase, tick, id)
        case ORB_SPORE   => drawSpores(sb, sx, sy, ndx, ndy, sz, tailLen, dr, dg, db, p, phase, tick, id)
        case ORB_MUD     => drawMud(sb, sx, sy, ndx, ndy, sz, p, phase, tick, id)
        case ORB_SWARM   => drawSwarm(sb, sx, sy, ndx, ndy, sz, tailLen, dr, dg, db, p, phase, tick, id)
        case ORB_WATER   => drawWater(sb, sx, sy, ndx, ndy, sz, tailLen, dr, dg, db, p, phase, tick, id)
        case ORB_SNOW    => drawSnowball(sb, sx, sy, ndx, ndy, sz, tailLen, p, phase, tick, id)
        case _           => drawPlain(sb, sx, sy, ndx, ndy, sz, tailLen, dr, dg, db, p, phase, tick, id)
      }
      drawChargeCrackle(sx, sy, sz, r, g, b, p, sb, phase, proj.chargeLevel)
      drawReturnGhosts(sx, sy, sz * 0.9f, dr, dg, db, p, sb, proj)
    }

  // ── Fire ──

  /** A fireball (the Wizard's, the Pyromancer's, Cerberus's bolts, the Chimera's lion, the mobs'): a
    * flame in the type's own orange, a faint trail of its light, warmth round it, embers. The Chef's
    * flambé is the same flame burning blue at its heart, as brandy does, with sugar glinting round it. */
  private def drawFireball(sb: ShapeBatch, sx: Float, sy: Float, ndx: Float, ndy: Float, sz: Float, tailLen: Float,
                           r: Float, g: Float, b: Float, p: Float, phase: Double, tick: Int, id: Int,
                           flambe: Boolean): Unit = {
    tailDir(ndx, ndy, 0.32f)
    val tdx = _tdx; val tdy = _tdy
    val R = sz * 0.8f
    val L = tailLen * 0.72f
    if (flambe)
      firePalette(0.2f, 0.07f, 0.16f, r, g * 0.62f, b * 0.5f, 1f, mix(g, 1f, 0.5f), mix(b, 0.4f, 0.5f), 0.26f, 0.5f, 1f, 0.8f, 0.94f, 1f)
    else
      firePalette(0.36f * r, 0.06f, 0.03f, r * 0.96f, g * 0.4f, b * 0.3f, r, Math.min(1f, g * 1.08f), b * 1.2f,
        1f, mix(g, 1f, 0.72f), mix(b, 0.5f, 0.45f), 1f, 1f, 0.88f)
    cometTail(sb, sx, sy, ndx, ndy, tailLen * 1.05f, R * 1.5f, f2R, f2G, f2B, 0.2f * p)
    sb.fillOvalSoft(sx, sy, R * 1.45f * dynGlow, R * 1.35f * dynGlow, f2R, f2G, f2B, 0.22f * p, 0f, 9)
    flame(sb, sx, sy, R, tdx, tdy, L, 4, phase, p, id)
    embers(sb, sx, sy, tdx, tdy, R, L, 3, tick, id, p)
    if (flambe) {
      var k = 0
      while (k < 2) {
        val t = loop(tick, 0.035, k * 0.5 + id * 0.23)
        val a = k * Math.PI + id + t * 1.6
        glint(sb, sx + Math.cos(a).toFloat * R * 1.15f, sy + Math.sin(a).toFloat * R * 0.9f - R * 0.2f,
          R * 0.32f * Math.sin(t * Math.PI).toFloat, 1f, 1f, 0.95f, 0.95f * p)
        k += 1
      }
    }
  }

  // The Phoenix's bird from above, flying along +x, in units of its size: head, a wing swept back to its
  // tip with feathers along its trailing edge, a fan of tail, then the other side mirrored. Star-shaped
  // about (-0.2, 0), which it is fanned from. Points 2 to 8 are the wing, which beats.
  private val BIRD_HALF = Array(
    0.9f, 0f, 0.55f, -0.42f, 0.35f, -1.05f, 0.05f, -1.75f, -0.45f, -2.25f, -0.5f, -1.7f, -0.8f, -1.65f,
    -0.75f, -1.15f, -1.0f, -1.0f, -0.75f, -0.55f, -1.6f, -0.6f, -1.3f, -0.2f, -1.9f, 0f)
  private final val BIRD_N = 24
  private val _bird = new Array[Float](BIRD_N * 2)

  /** The bird's outline, its wings at `spread` (1 as authored), into _bird. */
  private def birdLocal(spread: Float): Unit = {
    val m = BIRD_HALF.length / 2 // 13 points down one side, the head first and the tail's tip last
    var i = 0
    while (i < m) {
      val wing = i >= 2 && i <= 8
      _bird(i * 2) = BIRD_HALF(i * 2); _bird(i * 2 + 1) = BIRD_HALF(i * 2 + 1) * (if (wing) spread else 1f)
      i += 1
    }
    // The other side, back up from the tail to the neck
    var j = m - 2
    while (j >= 1) {
      _bird(i * 2) = BIRD_HALF(j * 2); _bird(i * 2 + 1) = -BIRD_HALF(j * 2 + 1) * (if (j >= 2 && j <= 8) spread else 1f)
      i += 1; j -= 1
    }
  }

  /**
   * The Phoenix's: a bird of flame seen from above, its wings swept back and beating — crimson round orange round gold, inked as one — its head a
   * flame on the hitbox with a glowing eye, plumes of flame streaming off its tail.
   * (Tries with flames for its wings were a squid, a fish and a beetle: only a bird's outline is a bird.)
   */
  private def drawPhoenix(sb: ShapeBatch, sx: Float, sy: Float, ndx: Float, ndy: Float, sz: Float, tailLen: Float,
                          p: Float, phase: Double, tick: Int, id: Int): Unit = {
    tailDir(ndx, ndy, 0.2f)
    val tdx = _tdx; val tdy = _tdy
    val qx = -ndy; val qy = ndx
    val R = sz * 0.58f
    firePalette(0.32f, 0.03f, 0.05f, 0.9f, 0.12f, 0.1f, 1f, 0.52f, 0.1f, 1f, 0.86f, 0.32f, 1f, 1f, 0.86f)
    val inkW = clampF(R * 0.13f, 1.6f, 3f)
    sb.fillOvalSoft(sx, sy, R * 2.4f * dynGlow, R * 2f * dynGlow, 1f, 0.45f, 0.1f, 0.22f * p, 0f, 9)
    // Plumes of flame streaming off its tail
    var k = -1
    while (k <= 1) {
      val sp = k * 0.3f
      val dx0 = -ndx + qx * sp; val dy0 = -ndy + qy * sp
      val dl = Math.sqrt(dx0 * dx0 + dy0 * dy0).toFloat
      val dx = dx0 / dl; val dy = dy0 / dl
      val len = tailLen * (if (k == 0) 0.46f else 0.34f)
      val rx0 = sx - ndx * R * 1.3f; val ry0 = sy - ndy * R * 1.3f
      val pr = R * (if (k == 0) 0.34f else 0.27f)
      inkTeardrop(sb, rx0, ry0, pr, dx, dy, len, len, k * pr * 1.2f, pr * 0.9f, phase * 1.5 + k * 1.1, fine = false,
        inkW, fiR, fiG, fiB, 0.95f * p)
      val n = teardropPts(rx0, ry0, pr, dx, dy, len, len, k * pr * 1.2f, pr * 0.9f, phase * 1.5 + k * 1.1, fine = false)
      sb.fillRibbon(_gx, _gy, n, f1R, f1G, f1B, p)
      k += 1
    }
    // The bird, turned on screen to fly along the heading: the same bird at every heading (lying in the
    // ground plane, squashed up the screen, its wings were fins flying across it)
    Glyphs.headingFrame(sx, sy, ndx, ndy, R)
    birdLocal(0.86f + 0.2f * Math.sin(phase * 1.5).toFloat)
    var n = Glyphs.pts(_bird)
    val fcx = Glyphs.fx(-0.2f, 0f); val fcy = Glyphs.fy(-0.2f, 0f)
    inkFan(sb, fcx, fcy, n, inkW * 1.3f, fiR, fiG, fiB, 0.95f * p)
    sb.fillFan(fcx, fcy, _gx, _gy, n, f1R, f1G, f1B, p)
    n = Glyphs.ptsAt(_bird, -0.2f * 0.36f, 0f, 0.64f)
    sb.fillFan(fcx, fcy, _gx, _gy, n, f2R, f2G, f2B, p)
    flame(sb, sx, sy, R * 0.82f, tdx, tdy, R * 1.1f, 0, phase, p, id)
    // Its eye, on its head, looking where it flies
    val ex = sx + ndx * R * 0.32f; val ey = sy + ndy * R * 0.25f - R * 0.16f
    sb.fillOval(ex, ey, R * 0.2f, R * 0.17f, fiR, fiG, fiB, p, 10)
    sb.fillOval(ex + ndx * R * 0.04f, ey, R * 0.1f, R * 0.12f, 1f, 1f, 0.9f, p, 8)
    embers(sb, sx, sy, tdx, tdy, R, tailLen * 0.6f, 2, tick, id, p)
  }

  // The cracks across a lump of magma, in its own frame (unit radius): three runs, -1 ends one
  private val MAGMA_CRACK = Array(
    -0.62f, -0.3f, -0.18f, -0.06f, 0.08f, 0.36f, 0.46f, 0.52f, Float.NaN, Float.NaN,
    -0.18f, -0.06f, 0.24f, -0.4f, 0.56f, -0.3f, Float.NaN, Float.NaN,
    0.3f, 0.1f, 0.64f, 0.06f, Float.NaN, Float.NaN)

  /** The Magma Knight's and Cerberus's magma ball: a lump of dark rock rolling in a wreath of fire, cracked
    * across and glowing through the cracks and round its rim, dripping lava, trailing smoke. */
  private def drawMagma(sb: ShapeBatch, sx: Float, sy: Float, ndx: Float, ndy: Float, sz: Float, tailLen: Float,
                        p: Float, phase: Double, tick: Int, id: Int): Unit = {
    tailDir(ndx, ndy, 0.36f)
    val tdx = _tdx; val tdy = _tdy
    val qx = -tdy; val qy = tdx
    val R = sz * 0.7f
    // Smoke, rising behind it
    var k = 0
    while (k < 3) {
      val t = loop(tick, 0.03, k / 3.0 + id * 0.21)
      val side = if ((k & 1) == 0) 0.5f else -0.5f
      val back = R * 0.9f + t * tailLen * 0.95f
      val cx = sx + tdx * back + qx * side * R * t; val cy = sy + tdy * back + qy * side * R * t - t * R * 0.9f
      val cr = R * (0.32f + 0.42f * t)
      val a = 0.8f * (1f - t) * Math.min(1f, t * 6f) * p
      sb.fillOval(cx, cy, cr + 1.4f, cr * 0.85f + 1.4f, 0.13f, 0.1f, 0.1f, 0.8f * a, 9)
      sb.fillOvalSoft(cx - cr * 0.1f, cy - cr * 0.12f, cr, cr * 0.85f, 0.52f, 0.48f, 0.47f, a, a, 9)
      k += 1
    }
    firePalette(0.3f, 0.05f, 0.02f, 0.86f, 0.16f, 0.03f, 1f, 0.46f, 0.06f, 1f, 0.8f, 0.22f, 1f, 0.95f, 0.75f)
    sb.fillOvalSoft(sx, sy, R * 1.6f * dynGlow, R * 1.5f * dynGlow, 1f, 0.38f, 0.05f, 0.22f * p, 0f, 9)
    flame(sb, sx, sy, R * 1.14f, tdx, tdy, tailLen * 0.52f, 2, phase, p, id)
    // The rock, rolling
    val roll = (phase * 0.22 + id).toFloat
    val n = lumpPts(sx, sy, R, R * 0.9f, 9, roll, id * 7 + 3, 0.12f)
    ball(sb, sx, sy, R, R * 0.9f, n, clampF(R * 0.12f, 1.6f, 3f), 0.1f, 0.04f, 0.03f,
      0.48f, 0.32f, 0.26f, 0.25f, 0.14f, 0.11f, 0.86f, 0.26f, 0.05f, p, 0.5f)
    // Its cracks, glowing, turning with it
    val cr = Math.cos(roll).toFloat; val sr = Math.sin(roll).toFloat
    var pass = 0
    while (pass < 2) {
      var i = 0; var m = 0
      while (i < MAGMA_CRACK.length) {
        val lx = MAGMA_CRACK(i)
        if (java.lang.Float.isNaN(lx)) {
          if (m >= 2) {
            if (pass == 0) sb.strokePolyline(_pvX, _pvY, m, R * 0.15f, 1f, 0.48f, 0.06f, p)
            else sb.strokePolyline(_pvX, _pvY, m, R * 0.06f, 1f, 0.93f, 0.55f, p)
          }
          m = 0
        } else {
          val ly = MAGMA_CRACK(i + 1)
          _pvX(m) = sx + (lx * cr - ly * sr) * R; _pvY(m) = sy + (lx * sr + ly * cr) * R * 0.9f
          m += 1
        }
        i += 2
      }
      pass += 1
    }
    // Lava dripping off its back
    var d = 0
    while (d < 2) {
      val t = loop(tick, 0.045, d * 0.5 + id * 0.17)
      val side = if (d == 0) 0.35f else -0.25f
      val dx = sx + tdx * R * (0.5f + t * 1.1f) + qx * side * R
      val dy = sy + tdy * R * (0.5f + t * 1.1f) + qy * side * R + t * t * R * 1.4f
      drop(sb, dx, dy, R * 0.13f * (1f - t * 0.4f), 1.4f, 0.3f, 0.05f, 0.02f, 1f, 0.55f, 0.08f, (1f - t) * p)
      d += 1
    }
  }

  /** Ember's: a live coal, tumbling, yellow-hot at its heart and red at its edge, a little flame licking
    * up off it and sparks fanned out behind — a fire sprite flicking embers. */
  private def drawEmber(sb: ShapeBatch, sx: Float, sy: Float, ndx: Float, ndy: Float, sz: Float, tailLen: Float,
                        p: Float, phase: Double, tick: Int, id: Int): Unit = {
    tailDir(ndx, ndy, 0.55f)
    val tdx = _tdx; val tdy = _tdy
    val R = sz * 0.86f
    firePalette(0.3f, 0.05f, 0.02f, 0.95f, 0.22f, 0.04f, 1f, 0.55f, 0.1f, 1f, 0.9f, 0.4f, 1f, 1f, 0.85f)
    sb.fillOvalSoft(sx, sy, R * 1.7f * dynGlow, R * 1.55f * dynGlow, 1f, 0.5f, 0.1f, 0.24f * p, 0f, 9)
    // Sparks fanned out behind it, each a streak with a bright head
    val bx = -ndx; val by = -ndy; val qx = -by; val qy = bx
    var s = 0
    while (s < 5) {
      val t = loop(tick, 0.06, s / 5.0 + id * 0.31)
      val spread = hash2(id + 11, s) * 0.9f
      val dx0 = bx + qx * spread; val dy0 = by + qy * spread
      val dl = Math.sqrt(dx0 * dx0 + dy0 * dy0).toFloat
      val dx = dx0 / dl; val dy = dy0 / dl
      val dist = R * (0.8f + t * 2.8f)
      val hx = sx + dx * dist; val hy = sy + dy * dist + t * t * R * 0.8f
      val sl = R * 0.55f * (1f - t)
      val a = (1f - t) * p
      sb.strokeLine(hx, hy, hx - dx * sl, hy - dy * sl, 1.7f, 1f, 0.62f, 0.12f, 0.85f * a)
      sb.fillOval(hx, hy, 1.6f, 1.6f, 1f, 0.95f, 0.6f, a, 6)
      s += 1
    }
    // A flame licking up off the coal
    flame(sb, sx, sy, R * 0.82f, tdx, tdy, R * 1.5f, 2, phase, p, id)
    // The coal, tumbling
    val spin = (phase * 0.55 + id).toFloat
    val n = lumpPts(sx, sy, R * 0.72f, R * 0.64f, 7, spin, id * 5 + 1, 0.16f)
    ball(sb, sx, sy, R * 0.72f, R * 0.64f, n, clampF(R * 0.12f, 1.4f, 2.6f), 0.28f, 0.04f, 0.02f,
      1f, 0.97f, 0.7f, 1f, 0.58f, 0.1f, 0.62f, 0.1f, 0.03f, p, 0.45f)
    // A white-hot split across it
    val c = Math.cos(spin).toFloat; val sn = Math.sin(spin).toFloat
    sb.strokeLine(sx - c * R * 0.4f, sy - sn * R * 0.36f, sx + c * R * 0.3f, sy + sn * R * 0.27f, R * 0.12f,
      1f, 1f, 0.85f, 0.9f * p)
  }

  /** The Astronomer's meteor, a falling star: a cratered stone in a sheath of gold fire, stars twinkling
    * in its wake. Its stone is pale and violet where the magma's is black. */
  private def drawMeteor(sb: ShapeBatch, sx: Float, sy: Float, ndx: Float, ndy: Float, sz: Float, tailLen: Float,
                         p: Float, phase: Double, tick: Int, id: Int): Unit = {
    tailDir(ndx, ndy, 0.18f)
    val tdx = _tdx; val tdy = _tdy
    val qx = -tdy; val qy = tdx
    val R = sz * 0.5f
    firePalette(0.36f, 0.14f, 0.05f, 1f, 0.46f, 0.12f, 1f, 0.76f, 0.2f, 1f, 0.95f, 0.66f, 1f, 1f, 0.92f)
    cometTail(sb, sx, sy, ndx, ndy, tailLen * 1.1f, R * 2.6f, 1f, 0.7f, 0.25f, 0.2f * p)
    sb.fillOvalSoft(sx, sy, R * 2.3f * dynGlow, R * 2.1f * dynGlow, 1f, 0.7f, 0.25f, 0.22f * p, 0f, 9)
    flame(sb, sx, sy, R * 1.5f, tdx, tdy, tailLen * 0.62f, 4, phase, p, id)
    // Stars in its wake
    var k = 0
    while (k < 3) {
      val t = loop(tick, 0.04, k / 3.0 + id * 0.19)
      val lat = hash2(id + 3, k) * R * 1.3f
      val x = sx + tdx * (R * 1.6f + t * tailLen * 0.9f) + qx * lat
      val y = sy + tdy * (R * 1.6f + t * tailLen * 0.9f) + qy * lat
      val s = R * 0.5f * Math.sin(t * Math.PI).toFloat
      glint(sb, x, y, s + 1f, 0.3f, 0.2f, 0.45f, 0.7f * p)
      glint(sb, x, y, s, 1f, 1f, 0.85f, p)
      k += 1
    }
    // The stone, turning, its craters turning with it
    val roll = (phase * 0.15 + id).toFloat
    val n = lumpPts(sx, sy, R, R * 0.92f, 10, roll, id * 3 + 5, 0.1f)
    ball(sb, sx, sy, R, R * 0.92f, n, clampF(R * 0.13f, 1.6f, 3f), 0.18f, 0.12f, 0.24f,
      0.86f, 0.8f, 0.86f, 0.58f, 0.5f, 0.64f, 0.34f, 0.27f, 0.42f, p)
    val c = Math.cos(roll).toFloat; val s = Math.sin(roll).toFloat
    var cz = 0
    while (cz < 2) {
      val lx = if (cz == 0) 0.32f else -0.28f; val ly = if (cz == 0) 0.22f else -0.12f
      val cx = sx + (lx * c - ly * s) * R; val cy = sy + (lx * s + ly * c) * R * 0.92f
      val crr = R * (if (cz == 0) 0.26f else 0.18f)
      sb.fillOval(cx, cy, crr, crr * 0.8f, 0.3f, 0.24f, 0.38f, 0.9f * p, 10)
      sb.fillOval(cx + crr * 0.2f, cy + crr * 0.22f, crr * 0.7f, crr * 0.5f, 0.7f, 0.64f, 0.74f, 0.8f * p, 8)
      cz += 1
    }
    shine(sb, sx, sy, R, R * 0.92f, p)
  }

  // ── Souls ──

  /**
   * A soul (the Wraith's haunt, the fen's ghost light, the Kitsune's foxfire): a little ghost, its round
   * head on the hitbox and its tail fluttering behind, two stubby arms reaching out ahead of it, big
   * hollow eyes looking where it flies and its mouth open in a wail. Pale in its own colour, shaded on its
   * far side, inked; a wisp or two shed off its tail.
   *
   * It was an orb with sockets in it and two thin strokes off its sides: at a player's size a ball with a
   * face, nothing of a ghost about it.
   */
  private def drawGhost(sb: ShapeBatch, sx: Float, sy: Float, ndx: Float, ndy: Float, sz: Float, tailLen: Float,
                        r: Float, g: Float, b: Float, p: Float, phase: Double, tick: Int, id: Int): Unit = {
    tailDir(ndx, ndy, 0.22f)
    val tdx = _tdx; val tdy = _tdy
    val qx = -tdy; val qy = tdx
    val R = sz * 0.66f
    val L = R * 2.1f * Math.min(1.4f, dynTrail)
    val ir = outline(r) * 0.7f; val ig = outline(g) * 0.7f; val ib = outline(b) * 0.8f + 0.04f
    val pr = mix(r, 1f, 0.6f); val pg = mix(g, 1f, 0.6f); val pb = mix(b, 1f, 0.6f)
    val shr = r * 0.92f; val shg = g * 0.92f; val shb = b * 0.95f
    val inkW = clampF(R * 0.13f, 1.3f, 2.8f)
    sb.fillOvalSoft(sx, sy, R * 1.7f * dynGlow, R * 1.55f * dynGlow, r, g, b, 0.28f * p, 0f, 9)
    // Wisps shed off its tail, drifting and going
    var w = 0
    while (w < 2) {
      val t = loop(tick, 0.04, w * 0.5 + id * 0.27)
      val side = if (w == 0) 1f else -1f
      val back = L * (0.5f + 0.7f * t)
      val wx = sx + tdx * back + qx * side * R * (0.35f + 0.5f * t); val wy = sy + tdy * back + qy * side * R * (0.35f + 0.5f * t)
      val a = (1f - t) * Math.min(1f, t * 5f) * 0.85f * p
      val n = teardropPts(wx, wy, R * 0.22f * (1f - 0.4f * t), tdx, tdy, R * 0.9f, R * 0.9f, side * R * 0.3f, 0f, 0.0, fine = false)
      sb.fillRibbon(_gx, _gy, n, shr, shg, shb, a)
      w += 1
    }
    // The body: ink, its shade, its light laid over toward the key light
    val wave = R * 0.42f
    val ph = phase * 1.4
    inkTeardrop(sb, sx, sy, R, tdx, tdy, L, L, 0f, wave, ph, fine = true, inkW, ir, ig, ib, 0.95f * p)
    var n = teardropPts(sx, sy, R, tdx, tdy, L, L, 0f, wave, ph)
    sb.fillRibbon(_gx, _gy, n, shr, shg, shb, p)
    n = teardropPts(sx + KEY_LIGHT_X * R * 0.14f, sy + KEY_LIGHT_Y * R * 0.14f, R * 0.82f, tdx, tdy, L * 0.78f, L, 0f, wave, ph)
    sb.fillRibbon(_gx, _gy, n, pr, pg, pb, p)
    // The face: hollow eyes looking the way it flies, a mouth wailing
    val lkx = ndx * R * 0.2f; val lky = ndy * R * 0.12f
    val wail = 0.8f + 0.2f * Math.sin(phase * 1.7).toFloat
    val er = 0.06f; val eg = 0.05f; val eb = 0.12f
    val ex = R * 0.34f; val ey = sy - R * 0.12f + lky
    sb.fillOval(sx + lkx - ex, ey, R * 0.2f, R * 0.3f, er, eg, eb, p, 10)
    sb.fillOval(sx + lkx + ex, ey, R * 0.2f, R * 0.3f, er, eg, eb, p, 10)
    sb.fillOval(sx + lkx - ex - R * 0.05f, ey - R * 0.09f, R * 0.06f, R * 0.07f, 1f, 1f, 1f, 0.9f * p, 6)
    sb.fillOval(sx + lkx + ex - R * 0.05f, ey - R * 0.09f, R * 0.06f, R * 0.07f, 1f, 1f, 1f, 0.9f * p, 6)
    sb.fillOval(sx + lkx * 1.1f, sy + R * 0.36f + lky, R * 0.13f, R * 0.19f * wail, er, eg, eb, p, 10)
  }

  /**
   * The Warlock's death coil: a dark orb, black at its heart and lit green at its rim, a swirl of its fire
   * turning on its face, and two strands of the green fire twisted round each other behind it, the half
   * turns nearer us over it and the far ones under. Each half turn is a stroke of its own, ending where
   * the strand turns back across the line: one stroke round a turn that tight folds.
   */
  private def drawCoil(sb: ShapeBatch, sx: Float, sy: Float, ndx: Float, ndy: Float, sz: Float, tailLen: Float,
                       r: Float, g: Float, b: Float, p: Float, phase: Double, tick: Int, id: Int): Unit = {
    val qx = -ndy; val qy = ndx
    val R = sz * 0.52f
    val L = tailLen * 0.85f
    sb.fillOvalSoft(sx, sy, R * 2f * dynGlow, R * 1.8f * dynGlow, r, g, b, 0.24f * p, 0f, 9)
    coilRuns(sb, sx, sy, ndx, ndy, qx, qy, R, L, r, g, b, p, phase, front = false)
    val n = lumpPts(sx, sy, R, R, 10, 0f, 0, 0f)
    ball(sb, sx, sy, R, R, n, clampF(R * 0.14f, 1.6f, 3f), outline(r) * 0.6f, outline(g) * 0.6f, outline(b) * 0.6f,
      0.04f, 0.12f, 0.06f, r * 0.2f, g * 0.3f, b * 0.2f, mix(r, 1f, 0.2f), mix(g, 1f, 0.2f), mix(b, 1f, 0.2f), p, 0.62f)
    // The swirl on its face, turning
    val turn = phase * 0.6
    var i = 0
    while (i < 6) {
      val t = i / 5f
      val a = turn + t * 8.4
      val rad = R * (0.1f + 0.62f * t)
      _pvX(i) = sx + Math.cos(a).toFloat * rad; _pvY(i) = sy + Math.sin(a).toFloat * rad * 0.94f
      _pvW(i) = R * (0.06f + 0.13f * t); _pvA(i) = p * (0.5f + 0.5f * t)
      i += 1
    }
    sb.strokePolylineVar(_pvX, _pvY, _pvW, _pvA, 6, mix(r, 1f, 0.35f), mix(g, 1f, 0.35f), mix(b, 1f, 0.35f))
    val hot = 0.8f + 0.2f * Math.sin(phase * 1.9).toFloat
    sb.fillOvalSoft(sx, sy, R * 0.24f * hot, R * 0.24f * hot, mix(r, 1f, 0.6f), mix(g, 1f, 0.6f), mix(b, 1f, 0.6f), p, 0.3f * p, 8)
    coilRuns(sb, sx, sy, ndx, ndy, qx, qy, R, L, r, g, b, p, phase, front = true)
  }

  private final val COIL_HALVES = 3
  private final val COIL_STEPS = 5

  /** The coil's half turns nearer us (`front`) or further, both strands: each as ink, its green, and a
    * light core. A strand crosses the line it flies on the middle of a half turn and is furthest out at
    * its ends, where the next begins. */
  private def coilRuns(sb: ShapeBatch, sx: Float, sy: Float, ndx: Float, ndy: Float, qx: Float, qy: Float,
                       R: Float, L: Float, r: Float, g: Float, b: Float, p: Float, phase: Double, front: Boolean): Unit = {
    val breathe = 1f + 0.08f * Math.sin(phase * 1.3).toFloat
    var strand = 0
    while (strand < 2) {
      var h = 0
      while (h < COIL_HALVES) {
        // Half turn h of a strand runs from one side to the other; the near ones alternate
        if ((((h + strand) & 1) == 0) == front) {
          var i = 0
          while (i < COIL_STEPS) {
            val th = (h + i.toFloat / (COIL_STEPS - 1)) * Math.PI.toFloat
            val s = th / (COIL_HALVES * Math.PI.toFloat)
            val A = R * (1.2f - 0.6f * s) * breathe
            val lat = A * Math.cos(th + strand * Math.PI).toFloat
            val along = R * 0.15f + s * L
            _pvX(i) = sx - ndx * along + qx * lat; _pvY(i) = sy - ndy * along + qy * lat
            _pvW(i) = R * 0.36f * (1f - 0.65f * s) + 1.4f
            _pvA(i) = p * (1f - s * s)
            i += 1
          }
          sb.strokePolylineVar(_pvX, _pvY, _pvW, _pvA, COIL_STEPS, outline(r) * 0.6f, outline(g) * 0.6f, outline(b) * 0.6f)
          i = 0
          while (i < COIL_STEPS) { _pvW(i) = (_pvW(i) - 1.4f) * 0.66f; i += 1 }
          sb.strokePolylineVar(_pvX, _pvY, _pvW, _pvA, COIL_STEPS, r, g, b)
          if (front && h < COIL_HALVES - 1) {
            i = 0
            while (i < COIL_STEPS) { _pvW(i) = _pvW(i) * 0.36f; i += 1 }
            sb.strokePolylineVar(_pvX, _pvY, _pvW, _pvA, COIL_STEPS, mix(r, 1f, 0.45f), mix(g, 1f, 0.45f), mix(b, 1f, 0.45f))
          }
        }
        h += 1
      }
      strand += 1
    }
  }

  // ── Magic ──

  /**
   * The Wizard's arcane bolt: a violet orb with a star twinkling in its heart, in a magic circle lying
   * in the ground plane and turning (inked rings, runes round it, a triangle inscribed), sparkles left
   * glittering behind it as a wand leaves them. The circle is drawn in halves, the far one before the
   * orb and the near one after, so the orb sits inside it.
   */
  private def drawArcane(sb: ShapeBatch, sx: Float, sy: Float, ndx: Float, ndy: Float, sz: Float, tailLen: Float,
                         r: Float, g: Float, b: Float, p: Float, phase: Double, tick: Int, id: Int): Unit = {
    val lr = bright(r); val lg = bright(g); val lb = bright(b)
    val R = sz * 0.66f
    cometTail(sb, sx, sy, ndx, ndy, tailLen * 1.05f, R * 2f, r, g, b, 0.3f * p)
    cometTail(sb, sx, sy, ndx, ndy, tailLen * 0.8f, R * 0.9f, mix(lr, 1f, 0.4f), mix(lg, 1f, 0.4f), mix(lb, 1f, 0.4f), 0.65f * p)
    // Sparkles left behind, twinkling out
    val qx = -ndy; val qy = ndx
    var k = 0
    while (k < 3) {
      val t = loop(tick, 0.05, k / 3.0 + id * 0.13)
      val lat = hash2(id + 5, k) * R * 1.1f
      val x = sx - ndx * (R * 1.1f + t * tailLen * 0.9f) + qx * lat; val y = sy - ndy * (R * 1.1f + t * tailLen * 0.9f) + qy * lat
      val s = (R * 0.42f * (1f - t) + 0.8f)
      glint(sb, x, y, s + 1.2f, outline(r), outline(g), outline(b), 0.7f * (1f - t) * p)
      glint(sb, x, y, s, mix(lr, 1f, 0.6f), mix(lg, 1f, 0.6f), mix(lb, 1f, 0.6f), (1f - t) * p)
      k += 1
    }
    sb.fillOvalSoft(sx, sy, R * 1.6f * dynGlow, R * 1.5f * dynGlow, r, g, b, 0.26f * p, 0f, 9)
    runeCircle(sb, sx, sy, sz, front = false, r, g, b, p, phase)
    val n = lumpPts(sx, sy, R, R * 0.94f, 13, 0f, 0, 0f)
    ball(sb, sx, sy, R, R * 0.94f, n, clampF(R * 0.13f, 1.6f, 3f), outline(r), outline(g), outline(b),
      mix(lr, 1f, 0.55f), mix(lg, 1f, 0.55f), mix(lb, 1f, 0.55f), r, g, b, r * 0.55f, g * 0.45f, b * 0.7f, p)
    // The star in its heart, turning
    val tw = 0.8f + 0.2f * Math.sin(phase * 2.1).toFloat
    sb.fillStarFlare(sx, sy, R * 1.15f * tw, R * 0.2f, (phase * 0.12).toFloat, 0.62f, 1f, 1f, 1f, 0.95f * p)
    shine(sb, sx, sy, R, R * 0.94f, p)
    runeCircle(sb, sx, sy, sz, front = true, r, g, b, p, phase)
  }

  /** A magic circle lying in the ground plane round the orb: an inked double ring with runes on it and a
    * triangle inscribed in it, turning slowly. The far half (`front` false) carries the triangle, which
    * the orb hides the middle of. */
  private def runeCircle(sb: ShapeBatch, sx: Float, sy: Float, sz: Float, front: Boolean,
                         r: Float, g: Float, b: Float, p: Float, phase: Double): Unit = {
    val cy = sy + sz * 0.12f
    val a0 = sz * 1.42f; val b0 = a0 * 0.42f
    val a1 = a0 * 0.78f; val b1 = b0 * 0.78f
    val start = if (front) 0f else Math.PI.toFloat
    val lr = mix(r, 1f, 0.42f); val lg = mix(g, 1f, 0.42f); val lb = mix(b, 1f, 0.42f)
    val ir = outline(r); val ig = outline(g); val ib = outline(b)
    val turn = phase * 0.3
    if (!front) {
      // The triangle, its corners on the inner ring
      var i = 0
      while (i < 3) {
        val t0 = turn + i * (2 * Math.PI / 3); val t1 = turn + (i + 1) * (2 * Math.PI / 3)
        val x0 = sx + Math.cos(t0).toFloat * a1; val y0 = cy + Math.sin(t0).toFloat * b1
        val x1 = sx + Math.cos(t1).toFloat * a1; val y1 = cy + Math.sin(t1).toFloat * b1
        sb.strokeLine(x0, y0, x1, y1, 3f, ir, ig, ib, 0.6f * p)
        sb.strokeLine(x0, y0, x1, y1, 1.4f, lr, lg, lb, 0.85f * p)
        i += 1
      }
    }
    sb.strokeArc(sx, cy, a0, b0, start, Math.PI.toFloat, 4.4f, ir, ig, ib, 0.8f * p, 11)
    sb.strokeArc(sx, cy, a0, b0, start, Math.PI.toFloat, 2.4f, lr, lg, lb, p, 11)
    sb.strokeArc(sx, cy, a1, b1, start, Math.PI.toFloat, 1.6f, lr, lg, lb, 0.85f * p, 9)
    // Runes between the rings: each a diamond lying along the circle with a tick across it
    var k = 0
    while (k < 6) {
      val a = -turn * 1.5 + k * Math.PI / 3
      val sa = Math.sin(a).toFloat
      if ((sa >= 0f) == front) {
        val ca = Math.cos(a).toFloat
        val gx = sx + ca * a0 * 0.89f; val gy = cy + sa * b0 * 0.89f
        val tx0 = -sa * a0; val ty0 = ca * b0
        val tl = Math.max(1e-3f, Math.sqrt(tx0 * tx0 + ty0 * ty0).toFloat)
        val tx = tx0 / tl; val ty = ty0 / tl
        val gl = sz * 0.22f; val gw = sz * 0.1f
        _polyXs4(0) = gx - tx * gl; _polyYs4(0) = gy - ty * gl
        _polyXs4(1) = gx - ty * gw; _polyYs4(1) = gy + tx * gw
        _polyXs4(2) = gx + tx * gl; _polyYs4(2) = gy + ty * gl
        _polyXs4(3) = gx + ty * gw; _polyYs4(3) = gy - tx * gw
        sb.strokePolygon(_polyXs4, _polyYs4, 4, 2.2f, ir, ig, ib, 0.85f * p)
        sb.fillPolygon(_polyXs4, _polyYs4, 4, lr, lg, lb, p)
      }
      k += 1
    }
  }

  /**
   * The Warlock's death bolt: an eclipse — black at its heart, lit violet at its rim, a thin crescent of
   * light up on its edge — inside a tilted orbit with motes riding it, trailing a smoke of its dark.
   * Where the Wizard's orb glows from inside, his swallows the light.
   */
  private def drawEclipse(sb: ShapeBatch, sx: Float, sy: Float, ndx: Float, ndy: Float, sz: Float, tailLen: Float,
                          r: Float, g: Float, b: Float, p: Float, phase: Double, tick: Int, id: Int): Unit = {
    val R = sz * 0.68f
    val lr = mix(bright(r), 1f, 0.15f); val lg = bright(g) * 0.85f; val lb = mix(bright(b), 1f, 0.3f)
    // Its smoke: a dark tail edged in violet, and puffs of it going
    cometTail(sb, sx, sy, ndx, ndy, tailLen * 1.05f, R * 2.1f, lr, lg, lb, 0.3f * p)
    cometTail(sb, sx, sy, ndx, ndy, tailLen * 0.9f, R * 1.5f, r * 0.35f, g * 0.25f, b * 0.45f, 0.75f * p)
    val qx = -ndy; val qy = ndx
    var k = 0
    while (k < 3) {
      val t = loop(tick, 0.04, k / 3.0 + id * 0.23)
      val lat = hash2(id + 9, k) * R * 0.7f
      val x = sx - ndx * (R * 0.9f + t * tailLen * 0.8f) + qx * lat; val y = sy - ndy * (R * 0.9f + t * tailLen * 0.8f) + qy * lat - t * R * 0.4f
      val pr = R * (0.3f - 0.14f * t)
      val a = (1f - t) * p
      sb.fillOval(x, y, pr + 1.3f, pr + 1.3f, lr, lg, lb, 0.4f * a, 10)
      sb.fillOval(x, y, pr, pr, r * 0.45f, g * 0.32f, b * 0.6f, 0.6f * a, 10)
      k += 1
    }
    sb.fillOvalSoft(sx, sy, R * 1.75f * dynGlow, R * 1.6f * dynGlow, lr, lg, lb, 0.24f * p, 0f, 9)
    val ringA = R * 1.75f
    val ringB = ringA * (0.17f + 0.33f * (0.5f + 0.5f * Math.sin(phase * 0.55).toFloat))
    val ringSpin = phase * 1.15
    orbitHalf(sb, sx, sy, ringA, ringB, ringSpin, front = false, 3, r, g, b, 0.95f * p)
    val n = lumpPts(sx, sy, R, R * 0.94f, 16, 0f, 0, 0f)
    ball(sb, sx, sy, R, R * 0.94f, n, clampF(R * 0.13f, 1.6f, 3f), 0.03f, 0.01f, 0.05f,
      0.02f, 0.01f, 0.04f, r * 0.28f, g * 0.18f, b * 0.4f, lr, lg, lb, p, 0.6f)
    // The crescent of light on its rim, up toward the light
    sb.strokeArc(sx, sy, R * 0.86f, R * 0.8f, (Math.PI * 1.05).toFloat, (Math.PI * 0.55).toFloat, R * 0.12f,
      mix(lr, 1f, 0.6f), mix(lg, 1f, 0.6f), mix(lb, 1f, 0.6f), 0.9f * p, 10)
    orbitHalf(sb, sx, sy, ringA, ringB, ringSpin, front = true, 3, r, g, b, p)
  }

  // A heart's outline (x = 16 sin^3 t, y = 13 cos t - 5 cos 2t - 2 cos 3t - cos 4t, over 17), y down the
  // screen, about a middle it is star-shaped from; made once
  private final val HEART_N = 20
  private val HEART_X = Array.tabulate(HEART_N) { i =>
    val t = 2 * Math.PI * i / HEART_N; (16 * Math.pow(Math.sin(t), 3) / 17).toFloat }
  private val HEART_Y = Array.tabulate(HEART_N) { i =>
    val t = 2 * Math.PI * i / HEART_N
    (-(13 * Math.cos(t) - 5 * Math.cos(2 * t) - 2 * Math.cos(3 * t) - Math.cos(4 * t)) / 17 - 0.2).toFloat }

  // A small heart's, fewer points
  private final val HEART_SN = 12
  private val HEART_SX = Array.tabulate(HEART_SN) { i =>
    val t = 2 * Math.PI * i / HEART_SN; (16 * Math.pow(Math.sin(t), 3) / 17).toFloat }
  private val HEART_SY = Array.tabulate(HEART_SN) { i =>
    val t = 2 * Math.PI * i / HEART_SN
    (-(13 * Math.cos(t) - 5 * Math.cos(2 * t) - 2 * Math.cos(3 * t) - Math.cos(4 * t)) / 17 - 0.2).toFloat }

  private def heartPts(x: Float, y: Float, s: Float, tilt: Float, small: Boolean = false): Int = {
    val hxs = if (small) HEART_SX else HEART_X; val hys = if (small) HEART_SY else HEART_Y
    val m = hxs.length
    val c = Math.cos(tilt).toFloat; val sn = Math.sin(tilt).toFloat
    var i = 0
    while (i < m) {
      val hx = hxs(i) * s; val hy = hys(i) * s
      _gx(i) = x + hx * c - hy * sn; _gy(i) = y + hx * sn + hy * c
      i += 1
    }
    m
  }

  /**
   * A charm (the Enchantress's, the Musician's, the Sphinx's): a glossy heart, upright whatever the
   * heading, beating lub-dub — lit pink at its heart, deep rose at its edge, inked, a hard shine on its
   * left lobe — little hearts floating up off it as it goes and a pair of glints twinkling round it.
   */
  private def drawHeart(sb: ShapeBatch, sx: Float, sy: Float, ndx: Float, ndy: Float, sz: Float, tailLen: Float,
                        r: Float, g: Float, b: Float, p: Float, phase: Double, tick: Int, id: Int): Unit = {
    val bt = ((phase * 0.08) % 1.0).toFloat
    val beat = if (bt < 0.12f) Math.sin(bt / 0.12f * Math.PI).toFloat
      else if (bt > 0.2f && bt < 0.32f) 0.6f * Math.sin((bt - 0.2f) / 0.12f * Math.PI).toFloat else 0f
    val h = sz * 0.98f * (1f + 0.12f * beat)
    val ir = outline(r) * 0.9f; val ig = outline(g) * 0.6f; val ib = outline(b) * 0.8f
    val lr = mix(r, 1f, 0.6f); val lg = mix(g, 1f, 0.55f); val lb = mix(b, 1f, 0.55f)
    cometTail(sb, sx, sy, ndx, ndy, tailLen * 0.9f, h * 1.3f, mix(r, 1f, 0.3f), mix(g, 1f, 0.3f), mix(b, 1f, 0.3f), 0.32f * p)
    sb.fillOvalSoft(sx, sy, h * 1.5f * dynGlow, h * 1.35f * dynGlow, r, g, b, 0.22f * p, 0f, 9)
    // Little hearts floating off behind, rising and swaying
    val qx = -ndy; val qy = ndx
    var k = 0
    while (k < 3) {
      val t = loop(tick, 0.035, k / 3.0 + id * 0.17)
      val lat = hash2(id + 2, k) * h * 0.6f + Math.sin(t * 6 + k).toFloat * h * 0.15f
      val x = sx - ndx * (h * 0.9f + t * tailLen * 0.8f) + qx * lat
      val y = sy - ndy * (h * 0.9f + t * tailLen * 0.8f) + qy * lat - t * h * 0.7f
      val s = h * 0.32f * (1f - 0.5f * t)
      val a = (1f - t) * Math.min(1f, t * 6f) * p
      val tilt = Math.sin(t * 5 + k).toFloat * 0.3f
      var n = heartPts(x, y, s + 1.4f, tilt, small = true)
      sb.fillFan(x, y, _gx, _gy, n, ir, ig, ib, 0.9f * a)
      n = heartPts(x, y, s, tilt, small = true)
      sb.fillFan(x, y, _gx, _gy, n, mix(r, 1f, 0.2f), mix(g, 1f, 0.2f), mix(b, 1f, 0.2f), a)
      k += 1
    }
    // The heart
    var n = heartPts(sx, sy, h + clampF(h * 0.06f, 0.8f, 1.6f), 0f)
    sb.fillFan(sx, sy, _gx, _gy, n, ir, ig, ib, 0.95f * p)
    n = heartPts(sx, sy, h, 0f)
    sb.fillFanShaded(sx - h * 0.3f, sy - h * 0.2f, _gx, _gy, n, 0.5f, lr, lg, lb, p, r, g, b, p,
      r * 0.66f, g * 0.4f, b * 0.55f, p)
    // Its shine, on the left lobe, and a second on the right
    sb.fillOval(sx - h * 0.5f, sy - h * 0.42f, h * 0.2f, h * 0.12f, 1f, 1f, 1f, 0.95f * p, 10)
    sb.fillOval(sx + h * 0.42f, sy - h * 0.38f, h * 0.07f, h * 0.06f, 1f, 1f, 1f, 0.8f * p, 6)
    // A pair of glints twinkling round it
    k = 0
    while (k < 2) {
      val t = loop(tick, 0.03, k * 0.5 + id * 0.23)
      val a = k * Math.PI + id + t * 1.4
      glint(sb, sx + Math.cos(a).toFloat * h * 1.15f, sy + Math.sin(a).toFloat * h * 0.85f - h * 0.1f,
        h * 0.4f * Math.sin(t * Math.PI).toFloat, 1f, 0.95f, 0.97f, 0.95f * p)
      k += 1
    }
  }

  /**
   * The Astronomer's star bolt: a five-pointed star, plump, struck in ten facets — each point's lit side
   * near white gold and its other side amber, swapping as it turns so it glints — inked, over a comet tail
   * of its gold with little stars left glittering in it. (It sat in an orbit ring: at a player's size a
   * star in a tyre.)
   */
  private def drawStar(sb: ShapeBatch, sx: Float, sy: Float, ndx: Float, ndy: Float, sz: Float, tailLen: Float,
                       r: Float, g: Float, b: Float, p: Float, phase: Double, tick: Int, id: Int): Unit = {
    val lr = bright(r); val lg = bright(g); val lb = bright(b)
    cometTail(sb, sx, sy, ndx, ndy, tailLen * 1.1f, sz * 1.5f, r, g, b, 0.28f * p)
    cometTail(sb, sx, sy, ndx, ndy, tailLen * 0.85f, sz * 0.7f, mix(lr, 1f, 0.5f), mix(lg, 1f, 0.5f), mix(lb, 1f, 0.4f), 0.7f * p)
    val qx = -ndy; val qy = ndx
    var k = 0
    while (k < 3) {
      val t = loop(tick, 0.045, k / 3.0 + id * 0.11)
      val lat = hash2(id + 7, k) * sz * 0.7f
      val x = sx - ndx * (sz * 0.9f + t * tailLen * 0.9f) + qx * lat; val y = sy - ndy * (sz * 0.9f + t * tailLen * 0.9f) + qy * lat
      val s = sz * 0.36f * Math.sin(t * Math.PI).toFloat
      glint(sb, x, y, s + 1.4f, outline(r), outline(g), outline(b), 0.7f * p)
      glint(sb, x, y, s, 1f, mix(lg, 1f, 0.6f), mix(lb, 1f, 0.4f), p)
      k += 1
    }
    sb.fillOvalSoft(sx, sy, sz * 1.25f * dynGlow, sz * 1.15f * dynGlow, r, g, b, 0.26f * p, 0f, 9)
    val spin = phase * 0.22 - Math.PI / 2
    val ro = sz * 1.0f; val ri = ro * 0.52f
    // The ink: a larger star filled behind it (a stroke's mitre at the points folds)
    var i = 0
    while (i < 10) {
      val a = spin + i * (Math.PI / 5)
      val rad = (if ((i & 1) == 0) ro else ri) + 2.4f
      _gx(i) = sx + Math.cos(a).toFloat * rad; _gy(i) = sy + Math.sin(a).toFloat * rad * 0.92f
      i += 1
    }
    sb.fillFan(sx, sy, _gx, _gy, 10, outline(r) * 1.2f, outline(g) * 0.9f, outline(b), 0.95f * p)
    i = 0
    while (i < 10) {
      val a = spin + i * (Math.PI / 5)
      val rad = if ((i & 1) == 0) ro else ri
      _gx(i) = sx + Math.cos(a).toFloat * rad; _gy(i) = sy + Math.sin(a).toFloat * rad * 0.92f
      i += 1
    }
    // Ten facets, each a flat tone by how it faces the light
    i = 0
    while (i < 10) {
      val j = if (i == 9) 0 else i + 1
      val mxp = (_gx(i) + _gx(j)) * 0.5f - sx; val myp = (_gy(i) + _gy(j)) * 0.5f - sy
      val ml = Math.max(1e-3f, Math.sqrt(mxp * mxp + myp * myp).toFloat)
      val lit = clampF(0.5f + 0.5f * (mxp * KEY_LIGHT_X + myp * KEY_LIGHT_Y) / ml * 1.15f + (if ((i & 1) == 0) 0.12f else -0.12f), 0f, 1f)
      _polyXs3(0) = sx; _polyYs3(0) = sy; _polyXs3(1) = _gx(i); _polyYs3(1) = _gy(i); _polyXs3(2) = _gx(j); _polyYs3(2) = _gy(j)
      sb.fillPolygon(_polyXs3, _polyYs3, 3, mix(r * 0.92f, 1f, lit), mix(g * 0.6f, mix(g, 1f, 0.62f), lit),
        mix(b * 0.2f, mix(b, 1f, 0.3f), lit), p)
      i += 1
    }
    val flare = 0.85f + 0.15f * Math.sin(phase * 1.3).toFloat
    sb.fillStarFlare(sx, sy, sz * 0.95f * flare, sz * 0.16f, Math.sin(phase * 0.2).toFloat * 0.16f, 0.7f,
      1f, mix(lg, 1f, 0.75f), mix(lb, 1f, 0.6f), 0.9f * p)
  }

  // ── Stuff: goo, spores, mud, machines, water, snow ──

  /**
   * The Alchemist's plague bolt: a glob of bubbling poison, drawn out behind as it flies and wobbling,
   * glossy, its bubbles swelling and popping on its skin, drops of it falling away, a sickly vapour
   * trailing.
   */
  private def drawGoo(sb: ShapeBatch, sx: Float, sy: Float, ndx: Float, ndy: Float, sz: Float, tailLen: Float,
                      r: Float, g: Float, b: Float, p: Float, phase: Double, tick: Int, id: Int): Unit = {
    val R = sz * 0.74f
    val ir = outline(r) * 0.8f; val ig = outline(g) * 0.8f; val ib = outline(b) * 0.8f
    cometTail(sb, sx, sy, ndx, ndy, tailLen * 0.95f, R * 1.7f, r, g, b, 0.26f * p)
    // Drops falling away behind
    val qx = -ndy; val qy = ndx
    var d = 0
    while (d < 3) {
      val t = loop(tick, 0.04, d / 3.0 + id * 0.17)
      val side = hash2(id + 3, d) * R * 0.6f
      val x = sx - ndx * (R * 0.7f + t * tailLen * 0.55f) + qx * side
      val y = sy - ndy * (R * 0.7f + t * tailLen * 0.55f) + qy * side + t * t * R * 1.3f
      drop(sb, x, y, R * 0.15f * (1f - t * 0.4f), 1.35f, ir, ig, ib, r, g, b, (1f - t) * p)
      d += 1
    }
    // Drips hanging off its foot, stretching and letting go
    var h = 0
    while (h < 2) {
      val t = loop(tick, 0.03, h * 0.5 + id * 0.13)
      val hx = sx + (if (h == 0) -0.3f else 0.22f) * R - ndx * R * 0.2f
      val hy = sy + R * 0.7f
      val hl = R * (0.25f + 0.55f * t)
      inkTeardrop(sb, hx, hy + hl, R * (0.17f - 0.04f * h), 0f, -1f, hl + R * 0.2f, hl + R * 0.2f, 0f, 0f, 0.0, fine = false,
        clampF(R * 0.11f, 1.3f, 2.4f), ir, ig, ib, 0.95f * p)
      val n2 = teardropPts(hx, hy + hl, R * (0.17f - 0.04f * h), 0f, -1f, hl + R * 0.2f, hl + R * 0.2f, 0f, 0f, 0.0, fine = false)
      sb.fillRibbon(_gx, _gy, n2, r * 0.78f, g * 0.82f, b * 0.7f, p)
      h += 1
    }
    sb.fillOvalSoft(sx, sy, R * 1.55f * dynGlow, R * 1.45f * dynGlow, r, g, b, 0.22f * p, 0f, 9)
    gooPts(sx, sy, ndx, ndy, R, R * 0.88f, 16, id, 0.05f, 0.7f, phase * 1.3)
    ball(sb, sx, sy, R, R * 0.88f, 16, clampF(R * 0.13f, 1.6f, 3f), ir, ig, ib,
      mix(r, 1f, 0.55f), mix(g, 1f, 0.5f), mix(b, 1f, 0.45f), r, g, b, r * 0.4f, g * 0.48f, b * 0.3f, p)
    // Bubbles swelling on its skin and bursting
    var k = 0
    while (k < 3) {
      val t = loop(tick, 0.024, k * 0.33 + id * 0.19)
      val a = k * 2.1 + id * 0.7 - 0.9
      val bx = sx + Math.cos(a).toFloat * R * 0.62f; val by = sy + Math.sin(a).toFloat * R * 0.55f
      if (t < 0.84f) {
        val bs = R * 0.24f * Math.min(1f, t * 2.4f)
        sb.fillOval(bx, by, bs + 1.4f, bs + 1.4f, ir, ig, ib, 0.85f * p, 10)
        sb.fillOval(bx, by, bs, bs, mix(r, 1f, 0.35f), mix(g, 1f, 0.35f), mix(b, 1f, 0.25f), p, 10)
        sb.fillOval(bx - bs * 0.32f, by - bs * 0.36f, bs * 0.34f, bs * 0.28f, 1f, 1f, 1f, 0.85f * p, 6)
      } else {
        val pt = (t - 0.84f) / 0.16f
        sb.strokeOval(bx, by, R * (0.24f + pt * 0.3f), R * (0.24f + pt * 0.3f) * 0.8f, 1.8f * (1f - pt),
          mix(r, 1f, 0.4f), mix(g, 1f, 0.4f), mix(b, 1f, 0.3f), 0.85f * (1f - pt) * p, 10)
      }
      k += 1
    }
    shine(sb, sx, sy, R, R * 0.88f, p)
  }

  /** A glob's outline into _gx/_gy: a lump drawn out behind it along (-ndx, -ndy) by `drag` of its size,
    * its corners wobbling `wob`. Star-shaped about (cx, cy). */
  private def gooPts(cx: Float, cy: Float, ndx: Float, ndy: Float, rx: Float, ry: Float, n: Int, seed: Int,
                     amp: Float, drag: Float, phase: Double): Unit = {
    var i = 0
    while (i < n) {
      val c = unitC(n, i); val s = unitS(n, i)
      val behind = Math.max(0f, -(c * ndx + s * ndy))
      val k = 1f + amp * hash2(seed, i) * (1f + 0.7f * Math.sin(phase + i * 2.1).toFloat) + drag * behind * behind
      _gx(i) = cx + c * rx * k; _gy(i) = cy + s * ry * k
      i += 1
    }
  }

  /** A puffball's spores: a puff of four lobes, inked as one, lit on top and shaded under, turning slowly,
    * spores drifting off behind it. */
  private def drawSpores(sb: ShapeBatch, sx: Float, sy: Float, ndx: Float, ndy: Float, sz: Float, tailLen: Float,
                         r: Float, g: Float, b: Float, p: Float, phase: Double, tick: Int, id: Int): Unit = {
    val R = sz * 0.7f
    val ir = outline(r); val ig = outline(g); val ib = outline(b)
    val qx = -ndy; val qy = ndx
    var k = 0
    while (k < 4) {
      val t = loop(tick, 0.04, k * 0.25 + id * 0.29)
      val lat = hash2(id + 4, k) * R * 0.9f
      val x = sx - ndx * (R * 0.8f + t * tailLen * 0.9f) + qx * lat; val y = sy - ndy * (R * 0.8f + t * tailLen * 0.9f) + qy * lat - t * R * 0.5f
      drop(sb, x, y, R * 0.13f * (1f - 0.4f * t) + 0.6f, 1f, ir, ig, ib, mix(r, 1f, 0.45f), mix(g, 1f, 0.45f), mix(b, 1f, 0.45f), (1f - t) * p)
      k += 1
    }
    sb.fillOvalSoft(sx, sy, R * 1.6f * dynGlow, R * 1.5f * dynGlow, r, g, b, 0.22f * p, 0f, 9)
    val turn = phase * 0.12
    var pass = 0
    while (pass < 3) {
      var l = 0
      while (l < 4) {
        val a = turn + l * (Math.PI / 2)
        val lx = sx + Math.cos(a).toFloat * R * 0.42f; val ly = sy + Math.sin(a).toFloat * R * 0.34f
        val lr0 = R * (0.58f + 0.06f * hash2(id, l))
        if (pass == 0) sb.fillOval(lx, ly, lr0 + 1.6f, lr0 * 0.9f + 1.6f, ir, ig, ib, 0.95f * p, 12)
        else if (pass == 1) sb.fillOval(lx, ly, lr0, lr0 * 0.9f, r * 0.78f, g * 0.7f, b * 0.82f, p, 12)
        else sb.fillOval(lx - lr0 * 0.16f, ly - lr0 * 0.2f, lr0 * 0.72f, lr0 * 0.6f, mix(r, 1f, 0.42f), mix(g, 1f, 0.42f), mix(b, 1f, 0.42f), p, 10)
        l += 1
      }
      pass += 1
    }
    // Pale warts on its top
    sb.fillOval(sx - R * 0.3f, sy - R * 0.32f, R * 0.12f, R * 0.1f, 1f, 0.95f, 1f, 0.9f * p, 6)
    sb.fillOval(sx + R * 0.22f, sy - R * 0.4f, R * 0.08f, R * 0.07f, 1f, 0.95f, 1f, 0.8f * p, 6)
  }

  /**
   * The Mudslinger's mud glob: wet mud, lumpy and dark, drawn out behind and wobbling, two hard glints
   * on it and a fleck of duckweed from his swamp, drops flung off its back and a smear behind. Mud
   * doesn't glow, so none of the orbs' light is on it.
   */
  private def drawMud(sb: ShapeBatch, sx: Float, sy: Float, ndx: Float, ndy: Float, sz: Float,
                      p: Float, phase: Double, tick: Int, id: Int): Unit = {
    val qx = -ndy; val qy = ndx
    val R = sz * 0.78f
    var i = 0
    while (i < 3) {
      val t = i / 2f
      _pvX(i) = sx - ndx * sz * (0.3f + t * 1.6f); _pvY(i) = sy - ndy * sz * (0.3f + t * 1.6f) + t * t * 3f
      _pvW(i) = sz * 1f * (1f - t * 0.95f); _pvA(i) = 0.55f * p * (1f - t)
      i += 1
    }
    sb.strokePolylineVar(_pvX, _pvY, _pvW, _pvA, 3, 0.22f, 0.15f, 0.08f)
    i = 0
    while (i < 4) {
      val t = loop(tick, 0.05, i * 0.25 + id * 0.41)
      val lat = (if ((i & 1) == 0) 1f else -1f) * sz * (0.25f + 0.5f * t)
      val mx = sx - ndx * (sz * 0.7f + t * sz * 2.2f) + qx * lat
      val my = sy - ndy * (sz * 0.7f + t * sz * 2.2f) + qy * lat + t * t * sz * 0.8f
      val ms = sz * (0.2f - t * 0.1f) * (0.8f + 0.2f * (i % 3))
      drop(sb, mx, my, ms, 0.85f, 0.1f, 0.07f, 0.03f, 0.4f, 0.29f, 0.15f, 0.95f * (1f - t) * p)
      i += 1
    }
    gooPts(sx, sy, ndx, ndy, R, R * 0.86f, 16, id + 31, 0.07f, 0.6f, phase * 1.7)
    ball(sb, sx, sy, R, R * 0.86f, 16, clampF(R * 0.13f, 1.6f, 3f), 0.09f, 0.06f, 0.03f,
      0.58f, 0.44f, 0.26f, 0.37f, 0.26f, 0.13f, 0.2f, 0.13f, 0.06f, p, 0.5f)
    // Duckweed, stuck on it
    sb.fillOval(sx + R * 0.32f, sy + R * 0.18f, R * 0.17f, R * 0.11f, 0.12f, 0.22f, 0.05f, p, 8)
    sb.fillOval(sx + R * 0.32f, sy + R * 0.16f, R * 0.12f, R * 0.07f, 0.42f, 0.7f, 0.2f, p, 8)
    sb.fillOval(sx - R * 0.1f, sy + R * 0.42f, R * 0.09f, R * 0.06f, 0.42f, 0.7f, 0.2f, 0.95f * p, 6)
    // Wet: two hard glints
    sb.fillOval(sx + KEY_LIGHT_X * R * 0.4f, sy + KEY_LIGHT_Y * R * 0.44f, R * 0.3f, R * 0.15f, 1f, 0.97f, 0.9f, 0.9f * p, 10)
    sb.fillOval(sx + KEY_LIGHT_X * R * 0.02f, sy + KEY_LIGHT_Y * R * 0.66f, R * 0.08f, R * 0.06f, 1f, 0.97f, 0.9f, 0.75f * p, 6)
  }

  /**
   * The Nanoswarm's nano bolt: a hexagonal chip with a glowing eye in it, a swarm of nanites, each a
   * little inked cube, on tilted orbits of their own round it (the far ones behind it, the near over),
   * and nanites falling out of formation behind. Its specks were diamonds three units across: at a
   * player's size, glitter.
   */
  private def drawSwarm(sb: ShapeBatch, sx: Float, sy: Float, ndx: Float, ndy: Float, sz: Float, tailLen: Float,
                        r: Float, g: Float, b: Float, p: Float, phase: Double, tick: Int, id: Int): Unit = {
    val qx = -ndy; val qy = ndx
    val lr = mix(r, bright(r), 0.6f); val lg = mix(g, bright(g), 0.6f); val lb = mix(b, bright(b), 0.6f)
    val ir = outline(r) * 0.8f; val ig = outline(g) * 0.8f; val ib = outline(b) * 0.8f
    cometTail(sb, sx, sy, ndx, ndy, tailLen * 0.95f, sz * 1.3f, r, g, b, 0.24f * p)
    // The stream behind
    var i = 0
    while (i < 6) {
      val t = loop(tick, 0.055, i / 6.0 + id * 0.27)
      val lat = hash2(id + 5, i) * sz * (0.4f + 0.45f * t)
      val nx = sx - ndx * (sz * 0.6f + t * tailLen) + qx * lat
      val ny = sy - ndy * (sz * 0.6f + t * tailLen) + qy * lat
      cube(sb, nx, ny, 3.8f * (1f - t * 0.5f), ir, ig, ib, lr, lg, lb, r, g, b, (1f - t) * p, lit = false)
      i += 1
    }
    sb.fillOvalSoft(sx, sy, sz * 1.3f * dynGlow, sz * 1.2f * dynGlow, r, g, b, 0.24f * p, 0f, 9)
    nanites(sb, sx, sy, sz, front = false, ir, ig, ib, lr, lg, lb, r, g, b, p, phase)
    // The chip
    val R = sz * 0.6f
    val turn = (phase * 0.18).toFloat
    var k = 0
    while (k < 6) {
      val a = turn + k * (Math.PI / 3).toFloat
      _gx(k) = sx + Math.cos(a).toFloat * R; _gy(k) = sy + Math.sin(a).toFloat * R * 0.86f
      k += 1
    }
    ball(sb, sx, sy, R, R * 0.86f, 6, clampF(R * 0.2f, 1.6f, 2.6f), ir, ig, ib,
      mix(lr, 1f, 0.4f), mix(lg, 1f, 0.4f), mix(lb, 1f, 0.4f), r * 0.8f, g * 0.8f, b * 0.8f, r * 0.35f, g * 0.4f, b * 0.4f, p)
    k = 0
    while (k < 6) {
      val a = turn + k * (Math.PI / 3).toFloat
      _gx(k) = sx + Math.cos(a).toFloat * R * 0.5f; _gy(k) = sy + Math.sin(a).toFloat * R * 0.43f
      k += 1
    }
    sb.strokePolygon(_gx, _gy, 6, 1.2f, ir, ig, ib, 0.8f * p)
    // Its lens: a dark ring round a light that breathes
    val eye = 0.75f + 0.25f * Math.sin(phase * 2.3).toFloat
    sb.fillOval(sx, sy, R * 0.36f, R * 0.33f, ir, ig, ib, p, 10)
    sb.fillOvalSoft(sx, sy, R * 0.24f * eye, R * 0.22f * eye, 1f, 1f, 1f, p, 0.5f * p, 10)
    nanites(sb, sx, sy, sz, front = true, ir, ig, ib, lr, lg, lb, r, g, b, p, phase)
  }

  /** A nanite: a little cube seen corner on, inked, its top lit (`lit`). */
  private def cube(sb: ShapeBatch, x: Float, y: Float, e: Float, ir: Float, ig: Float, ib: Float,
                   lr: Float, lg: Float, lb: Float, r: Float, g: Float, b: Float, a: Float, lit: Boolean = true): Unit = {
    if (a <= 0.01f) return
    _polyXs4(0) = x; _polyYs4(0) = y - e - 1.2f; _polyXs4(1) = x + e + 1.2f; _polyYs4(1) = y
    _polyXs4(2) = x; _polyYs4(2) = y + e + 1.2f; _polyXs4(3) = x - e - 1.2f; _polyYs4(3) = y
    sb.fillPolygon(_polyXs4, _polyYs4, 4, ir, ig, ib, 0.9f * a)
    _polyXs4(0) = x; _polyYs4(0) = y - e; _polyXs4(1) = x + e; _polyYs4(1) = y
    _polyXs4(2) = x; _polyYs4(2) = y + e; _polyXs4(3) = x - e; _polyYs4(3) = y
    sb.fillPolygon(_polyXs4, _polyYs4, 4, r * 0.7f, g * 0.7f, b * 0.7f, a)
    if (lit) {
      _polyXs3(0) = x; _polyYs3(0) = y - e; _polyXs3(1) = x + e; _polyYs3(1) = y; _polyXs3(2) = x - e; _polyYs3(2) = y
      sb.fillPolygon(_polyXs3, _polyYs3, 3, lr, lg, lb, a)
    }
  }

  private final val NANITES = 10

  /** The swarm's nanites on tilted orbits round the chip, drawn in two halves so it has depth. */
  private def nanites(sb: ShapeBatch, sx: Float, sy: Float, sz: Float, front: Boolean, ir: Float, ig: Float, ib: Float,
                      lr: Float, lg: Float, lb: Float, r: Float, g: Float, b: Float, p: Float, phase: Double): Unit = {
    var i = 0
    while (i < NANITES) {
      val th = phase * (0.9 + 0.12 * (i % 4)) + i * (Math.PI * 2 / NANITES)
      val st = Math.sin(th).toFloat
      if ((st >= 0f) == front) {
        val ct = Math.cos(th).toFloat
        val oa = sz * (0.92f + 0.14f * (i % 3)); val ob = oa * (0.34f + 0.16f * (i % 2))
        val tilt = i * 0.9f
        val c = Math.cos(tilt).toFloat; val s = Math.sin(tilt).toFloat
        val ox = oa * ct; val oy = ob * st
        val nx = sx + ox * c - oy * s; val ny = sy + (ox * s + oy * c) * 0.8f
        if (front) sb.strokeLine(sx, sy, nx, ny, 1.2f, mix(lr, 1f, 0.5f), mix(lg, 1f, 0.5f), mix(lb, 1f, 0.5f), 0.45f * p)
        cube(sb, nx, ny, if (front) 4.4f else 3.5f, ir, ig, ib, lr, lg, lb, r, g, b, (if (front) 1f else 0.85f) * p, lit = front)
      }
      i += 1
    }
  }

  /** The mobs' splash: a gout of water, a drop drawn out behind it, glossy, droplets flung off it and a
    * streak of foam. */
  private def drawWater(sb: ShapeBatch, sx: Float, sy: Float, ndx: Float, ndy: Float, sz: Float, tailLen: Float,
                        r: Float, g: Float, b: Float, p: Float, phase: Double, tick: Int, id: Int): Unit = {
    val R = sz * 0.72f
    val ir = 0.04f; val ig = 0.14f; val ib = 0.34f
    val qx = -ndy; val qy = ndx
    cometTail(sb, sx, sy, ndx, ndy, tailLen * 0.95f, R * 1.4f, mix(r, 1f, 0.5f), mix(g, 1f, 0.5f), 1f, 0.35f * p)
    var k = 0
    while (k < 3) {
      val t = loop(tick, 0.05, k / 3.0 + id * 0.21)
      val lat = hash2(id + 6, k) * R * 1.1f
      val x = sx - ndx * (R * 0.9f + t * tailLen * 0.7f) + qx * lat; val y = sy - ndy * (R * 0.9f + t * tailLen * 0.7f) + qy * lat + t * t * R
      drop(sb, x, y, R * 0.2f * (1f - 0.4f * t) + 0.5f, 1.15f, ir, ig, ib, mix(r, 1f, 0.3f), mix(g, 1f, 0.3f), b, (1f - t) * p)
      k += 1
    }
    inkTeardrop(sb, sx, sy, R, -ndx, -ndy, R * 1.6f, R * 1.6f, 0f, R * 0.12f, phase * 2.0, fine = false,
      clampF(R * 0.16f, 1.3f, 2.4f), ir, ig, ib, 0.95f * p)
    val n = teardropPts(sx, sy, R, -ndx, -ndy, R * 1.6f, R * 1.6f, 0f, R * 0.12f, phase * 2.0, fine = false)
    sb.fillRibbon(_gx, _gy, n, r * 0.7f, g * 0.75f, b * 0.9f, p)
    val n2 = teardropPts(sx + KEY_LIGHT_X * R * 0.14f, sy + KEY_LIGHT_Y * R * 0.14f, R * 0.76f, -ndx, -ndy, R * 1.1f, R * 1.6f,
      0f, R * 0.12f, phase * 2.0, fine = false)
    sb.fillRibbon(_gx, _gy, n2, mix(r, 1f, 0.4f), mix(g, 1f, 0.4f), mix(b, 1f, 0.3f), p)
    shine(sb, sx, sy, R, R, p)
  }

  /** The mobs' snowball: packed snow, lumpy, white lit to blue in its shade, rolling, powder puffing off
    * it and chunks of it breaking away. */
  private def drawSnowball(sb: ShapeBatch, sx: Float, sy: Float, ndx: Float, ndy: Float, sz: Float, tailLen: Float,
                           p: Float, phase: Double, tick: Int, id: Int): Unit = {
    val R = sz * 0.72f
    val qx = -ndy; val qy = ndx
    var k = 0
    while (k < 3) {
      val t = loop(tick, 0.045, k / 3.0 + id * 0.19)
      val lat = hash2(id + 8, k) * R * 0.8f
      val x = sx - ndx * (R * 0.8f + t * tailLen * 0.8f) + qx * lat; val y = sy - ndy * (R * 0.8f + t * tailLen * 0.8f) + qy * lat
      val pr = R * (0.3f + 0.35f * t)
      val a = (1f - t) * p
      sb.fillOval(x, y, pr + 1.2f, pr * 0.85f + 1.2f, 0.4f, 0.5f, 0.66f, 0.7f * a, 8)
      sb.fillOval(x, y, pr, pr * 0.85f, 0.94f, 0.97f, 1f, a, 8)
      k += 1
    }
    val roll = (phase * 0.35 + id).toFloat
    var n = lumpPts(sx, sy, R, R * 0.94f, 9, roll, id * 9 + 2, 0.09f)
    ball(sb, sx, sy, R, R * 0.94f, n, clampF(R * 0.18f, 1.6f, 2.8f), 0.14f, 0.22f, 0.42f,
      1f, 1f, 1f, 0.86f, 0.92f, 1f, 0.5f, 0.63f, 0.88f, p, 0.42f)
    shine(sb, sx, sy, R, R * 0.94f, p)
    // A chunk breaking off
    val t = loop(tick, 0.05, id * 0.33)
    val cx = sx - ndx * (R * 0.9f + t * R * 1.6f) + qx * R * 0.4f; val cy = sy - ndy * (R * 0.9f + t * R * 1.6f) + qy * R * 0.4f + t * t * R
    n = lumpPts(cx, cy, R * 0.26f, R * 0.24f, 6, roll * 2f, id, 0.15f)
    inkFan(sb, cx, cy, n, 1.2f, 0.2f, 0.3f, 0.48f, 0.95f * (1f - t) * p)
    sb.fillFan(cx, cy, _gx, _gy, n, 0.92f, 0.96f, 1f, (1f - t) * p)
  }

  /** The bare orb: a lit sphere and its comet tail (no registered type draws it now; a style nobody
    * names falls back to it). */
  private def drawPlain(sb: ShapeBatch, sx: Float, sy: Float, ndx: Float, ndy: Float, sz: Float, tailLen: Float,
                        r: Float, g: Float, b: Float, p: Float, phase: Double, tick: Int, id: Int): Unit = {
    val lr = bright(r); val lg = bright(g); val lb = bright(b)
    val R = sz * 0.72f
    cometTail(sb, sx, sy, ndx, ndy, tailLen * 1.1f, R * 2f, r, g, b, 0.26f * p)
    cometTail(sb, sx, sy, ndx, ndy, tailLen * 0.8f, R * 0.8f, mix(lr, 1f, 0.55f), mix(lg, 1f, 0.55f), mix(lb, 1f, 0.55f), 0.8f * p)
    sb.fillOvalSoft(sx, sy, R * 1.6f * dynGlow, R * 1.5f * dynGlow, r, g, b, 0.26f * p, 0f, 9)
    val n = lumpPts(sx, sy, R, R * 0.92f, 14, 0f, 0, 0f)
    ball(sb, sx, sy, R, R * 0.92f, n, clampF(R * 0.13f, 1.3f, 3f), outline(r), outline(g), outline(b),
      mix(lr, 1f, 0.6f), mix(lg, 1f, 0.6f), mix(lb, 1f, 0.6f), r, g, b, r * 0.6f, g * 0.6f, b * 0.7f, p)
    shine(sb, sx, sy, R, R * 0.92f, p)
    shedMotes(sb, sx, sy, ndx, ndy, R, 3, lr, lg, lb, p, tick, id)
  }
}
