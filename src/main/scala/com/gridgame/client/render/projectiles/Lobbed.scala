package com.gridgame.client.render.projectiles

import com.gridgame.common.model.{Projectile, ProjectileDef}
import com.gridgame.client.gl.ShapeBatch
import GLProjectileRenderers.Renderer
import ProjectileKit._
import Glyphs._

/**
 * What is thrown on an arc (`lobbed`), each its thrower's: the Soldier's frag grenade, the Bombardier's comic bomb
 * and his cluster of them, the Railgunner's EMP charge, the Pirate's cannonball, the Pilot's napalm bomb, the
 * Plague Doctor's bottle of blight, the Mudslinger's mud with a lily pad on it, the Kraken's ink, the Avalanche's
 * boulder of ice, the Gravedigger's spade, the Blacksmith's hammer hot from the forge, the Minotaur's horn (and the
 * retired spiked mine and frost crystal).
 *
 * Each rises off its thrower's hand and comes down on its shadow at the end of its reach, one arc over the whole
 * flight (a short swing a hop), tumbling the way it flies, the arc it came along swept behind it; the shadow on the
 * ground is the hitbox, smaller and fainter the higher the thing is, so where it lands is read off the ground. A
 * bomb's shadow carries a ring in its colour that closes in as it comes down. Everything is inked round its whole
 * silhouette (fattened copies filled behind, `Shafts.fillFat`, or a disc behind a ball) in flat tones lit from the
 * upper left, with a hard shine. The old one was the same grey disc bouncing over a target ring in a haze, three
 * ghosts of itself behind and sparkles round it.
 */
private[render] object Lobbed {
  // ── Kinds ──
  final val LOB_BOMB = 0       // the Bombardier's comic bomb: black, glaring, its fuse fizzing and burning down
  final val LOB_FLASK = 1      // the Plague Doctor's bottle of blight, flies round it
  final val LOB_SHOVEL = 2     // the Gravedigger's spade, clods of grave-earth falling off it
  final val LOB_HAMMER = 3     // the Blacksmith's hammer, one face glowing from the forge
  final val LOB_HORN = 4       // the Minotaur's horn, his gold band round its root
  final val LOB_MINE = 5       // the retired spiked mine
  final val LOB_ICE = 6        // the retired frost trap's crystal
  final val LOB_GLOB = 7       // the Mudslinger's mud, a lily pad on it
  final val LOB_FRAG = 8       // the Soldier's frag grenade
  final val LOB_EMP = 9        // the Railgunner's EMP charge, crackling
  final val LOB_CANNON = 10    // the Pirate's cannonball in powder smoke
  final val LOB_CLUSTER = 11   // the Bombardier's cluster: his bomb and two bomblets
  final val LOB_NAPALM = 12    // the Pilot's finned napalm bomb, its nose down as it falls
  final val LOB_INK = 13       // the Kraken's ink, a tentacle curling out of it
  final val LOB_AVALANCHE = 14 // the Avalanche's boulder of ice under its snow

  // ── Inks and tones ──
  // The comic bomb's iron (and the cluster's)
  private final val BK_IR = 0.04f; private final val BK_IG = 0.04f; private final val BK_IB = 0.07f
  // Gun-black ink of the steel things
  private final val ST_IR = 0.06f; private final val ST_IG = 0.06f; private final val ST_IB = 0.09f
  // The house fire (Orbs' fireball): ink, deep, middle, light
  private final val FI_IR = 0.36f; private final val FI_IG = 0.06f; private final val FI_IB = 0.03f

  private val _ax = new Array[Float](24)
  private val _ay = new Array[Float](24)

  /** The outline in _gx/_gy (convex), fattened by `w` and filled behind what is filled over it. */
  @inline private def fat(sb: ShapeBatch, n: Int, w: Float, r: Float, g: Float, b: Float, a: Float): Unit =
    Shafts.fillFat(sb, _gx, _gy, n, w, r, g, b, a)

  /** A puff of smoke `rad` across on (x, y): inked, its body, and a smaller light laid toward the light. */
  private def puff(sb: ShapeBatch, x: Float, y: Float, rad: Float, seed: Int, ir: Float, ig: Float, ib: Float,
                   lr: Float, lg: Float, lb: Float, dr: Float, dg: Float, db: Float, a: Float): Unit = {
    if (a <= 0.02f || rad < 0.6f) return
    var n = lumpPts(x, y, rad + 1.2f, rad + 1.1f, 8, 0f, seed, 0.12f)
    sb.fillFan(x, y, _gx, _gy, n, ir, ig, ib, 0.9f * a)
    n = lumpPts(x, y, rad, rad * 0.92f, 8, 0f, seed, 0.12f)
    sb.fillFan(x, y, _gx, _gy, n, dr, dg, db, a)
    val lx = x + KEY_LIGHT_X * rad * 0.24f; val ly = y + KEY_LIGHT_Y * rad * 0.24f
    n = lumpPts(lx, ly, rad * 0.62f, rad * 0.58f, 7, 0f, seed + 1, 0.1f)
    sb.fillFan(lx, ly, _gx, _gy, n, lr, lg, lb, a)
  }

  /** A round thing `R` across on (x, y), inked `w` round and glossy in one fan: lit toward the light, its body,
    * darkening to its rim; `n` corners (a lump of `amp` if it isn't round). */
  private def ball(sb: ShapeBatch, x: Float, y: Float, R: Float, n0: Int, seed: Int, amp: Float, w: Float,
                   ir: Float, ig: Float, ib: Float, lr: Float, lg: Float, lb: Float,
                   br: Float, bg: Float, bb: Float, rr: Float, rg: Float, rb: Float, a: Float): Unit = {
    if (amp <= 0f) sb.fillOval(x, y, R + w, R + w, ir, ig, ib, 0.96f * a, n0)
    else {
      val n = lumpPts(x, y, R, R, n0, 0f, seed, amp)
      Venoms.inkFan(sb, x, y, n, w * 2f, ir, ig, ib, 0.96f * a)
    }
    val n = lumpPts(x, y, R, R, n0, 0f, seed, amp)
    sb.fillFanShaded(x + KEY_LIGHT_X * R * 0.36f, y + KEY_LIGHT_Y * R * 0.36f, _gx, _gy, n, 0.52f,
      lr, lg, lb, a, br, bg, bb, a, rr, rg, rb, a)
  }

  /** A fuse's spark at (x, y): a star of light fizzing, its white heart, sparks spitting off it. */
  private def fizz(sb: ShapeBatch, x: Float, y: Float, rad: Float, tick: Int, id: Int, r: Float, g: Float, b: Float,
                   a: Float): Unit = {
    val f = 0.75f + 0.25f * Math.abs(Math.sin((tick + id * 5) * 0.9)).toFloat
    Shafts.glint(sb, x, y, rad * 1.25f * f, r, g, b, 0.95f * a)
    Shafts.glint(sb, x, y, rad * 0.7f * f, 1f, 1f, 0.82f, a)
    sb.fillOval(x, y, rad * 0.24f, rad * 0.24f, 1f, 1f, 0.95f, a, 6)
    var s = 0
    while (s < 3) {
      val t = loop(tick, 0.11, s / 3.0 + id * 0.37)
      val ang = -1.57f + hash2(id + 9 + s, tick / 7) * 1.9f
      val d = rad * (0.4f + 1.5f * t)
      Shafts.glint(sb, x + Math.cos(ang).toFloat * d, y + Math.sin(ang).toFloat * d, rad * 0.42f * (1f - t), 1f, 0.72f, 0.2f,
        (1f - t) * a)
      s += 1
    }
  }

  // ═══════════════════════════════════════════════════════════════
  //  THE ARC: shared by every kind
  // ═══════════════════════════════════════════════════════════════

  /**
   * An object on an arc: `kind` picks it (its thrower's), (r, g, b) the light it is lit by and its ring's colour,
   * `size` how big. It rises off the hand and comes down on its shadow at the end of its reach.
   */
  private[projectiles] def lobbed(kind: Int, r: Float, g: Float, b: Float, size: Float = 18f): Renderer =
    (proj, sx, sy, sb, tick) => drawLob(kind, r, g, b, size, proj, sx, sy, sb, tick)

  private def drawLob(kind: Int, r: Float, g: Float, b: Float, size: Float, proj: Projectile, sx: Float, sy: Float,
                      sb: ShapeBatch, tick: Int): Unit = {
    val phase = (tick + proj.id * 13) * 0.3
    computeAllDynamics(proj, r, g, b, phase)
    val range = Math.max(1f, ProjectileDef.get(proj.projectileType).effectiveMaxRange(proj.chargeLevel).toFloat)
    val u = _lifePct
    // A swing of a couple of cells is a hop; anything further, one arc over its reach
    val short = range <= 4f
    val explosive = kind != LOB_SHOVEL && kind != LOB_HAMMER && kind != LOB_HORN
    // A bomb comes down whole on its shadow and goes off; a weapon burns out as a shot does
    val a = if (explosive) Math.max(0.8f, dynAlpha) else dynAlpha
    val sz = size * 1.15f
    screenDir(proj)
    val ndx = _sdx; val ndy = _sdy; val cell = Math.max(8f, _sdLen)
    val peak = (if (short) 6f else clampF(range * 1.7f, 14f, 28f)) * (if (sz > 30f) 0.55f else 1f)
    val h = heightAt(u, short, peak)
    // Its slope, height a cell flown, for the way it is going on the screen
    val dh = if (short) peak * 3.1416f * Math.cos(Math.PI * u).toFloat / range else (-HAND + peak * 4f * (1f - 2f * u)) / range
    val vx = ndx * cell; val vy = ndy * cell - dh
    val vl = Math.max(1e-3f, Math.sqrt(vx * vx + vy * vy).toFloat)
    // Where it rests on the ground, and where its middle is now
    val gy = sy + sz * 0.22f
    val rad = sz * 0.95f
    val bx = sx; val by = gy - rad * 0.88f - h
    val lift = clampF(h / 44f, 0f, 1f)

    // Its shadow on the ground under it: the hitbox, and where it lands
    val shw = rad * (1.08f - 0.42f * lift)
    sb.fillOval(sx, gy, shw, shw * 0.34f, 0f, 0f, 0f, (0.44f - 0.2f * lift) * a, 14)
    if (explosive && !short) {
      // A bomb's drop zone: a ring in its colour closing in on the shadow as it comes down
      val rk = 1f + 0.55f * lift
      sb.strokeOval(sx, gy, shw * rk + 2f, (shw * 0.34f + 1f) * rk, 1.8f, r * 0.3f, g * 0.3f, b * 0.3f, (0.75f - 0.4f * lift) * a, 14)
      sb.strokeOval(sx, gy, shw * rk + 2f, (shw * 0.34f + 1f) * rk, 0.9f, mix(r, 1f, 0.35f), mix(g, 1f, 0.35f),
        mix(b, 1f, 0.35f), (0.8f - 0.4f * lift) * a, 14)
    }
    // The arc it came along, swept behind it and fading
    val flown = u * range
    if (flown > 0.25f) {
      var i = 0
      while (i < 5) {
        val back = Math.min(flown, i * (if (short) 0.32f else 0.6f))
        val u2 = Math.max(0f, u - back / range)
        _pvX(i) = sx - ndx * cell * back; _pvY(i) = gy - ndy * cell * back - rad * 0.88f - heightAt(u2, short, peak)
        i += 1
      }
      sb.strokePolylineTapered(_pvX, _pvY, 5, rad * 0.7f, 0.4f, mix(r, 1f, 0.66f), mix(g, 1f, 0.66f), mix(b, 1f, 0.66f),
        0.62f * a, 0f)
    }

    // Tumbling the way it flies, a heavy thing slower
    val dir = if (ndx < -0.02f) -1f else 1f
    val k = sz * 0.095f
    val iw = clampF(sz * 0.11f, 1.8f, 3.4f)
    val id = proj.id
    kind match {
      case LOB_BOMB => comicBomb(sb, bx, by, k, (0.42 * Math.sin(phase * 0.55)).toFloat * dir, u, tick, id, iw, ndx, ndy, a, true)
      case LOB_CLUSTER => cluster(sb, bx, by, k, (0.38 * Math.sin(phase * 0.5)).toFloat * dir, u, tick, id, iw, ndx, ndy, a)
      case LOB_FRAG => frag(sb, bx, by, k, (tick * 0.17f + id) * dir, tick, id, iw, ndx, ndy, a)
      case LOB_EMP => emp(sb, bx, by, k, (tick * 0.15f + id) * dir, tick, id, iw, a)
      case LOB_CANNON => cannonball(sb, bx, by, k, (tick * 0.12f + id) * dir, tick, id, iw, ndx, ndy, a)
      case LOB_NAPALM => napalm(sb, bx, by, k, vx / vl, vy / vl, tick, id, iw, a)
      case LOB_FLASK => flask(sb, bx, by, k, (tick * 0.13f + id) * dir, tick, id, iw, a)
      case LOB_MINE => mine(sb, bx, by, k, (tick * 0.1f + id) * dir, tick, id, iw, a)
      case LOB_ICE => crystal(sb, bx, by, k, (tick * 0.12f + id) * dir, tick, id, iw, a)
      case LOB_AVALANCHE => avalanche(sb, bx, by, k, (tick * 0.07f + id) * dir, tick, id, ndx, ndy, a)
      case LOB_GLOB => glob(sb, bx, by, k, phase, tick, id, iw, ndx, ndy, a, false)
      case LOB_INK => glob(sb, bx, by, k, phase, tick, id, iw, ndx, ndy, a, true)
      case LOB_SHOVEL => shovel(sb, bx, by, k, (tick * 0.26f + id) * dir, dir, tick, id, iw, ndx, ndy, a)
      case LOB_HAMMER => hammer(sb, bx, by, k, (tick * 0.24f + id) * dir, dir, tick, id, iw, ndx, ndy, a, short)
      case _ => horn(sb, bx, by, k, (tick * 0.22f + id) * dir, dir, tick, id, iw, ndx, ndy, a)
    }
  }

  /** How high (units) its middle is `u` of the way through its reach. */
  private final val HAND = 10f
  @inline private def heightAt(u: Float, short: Boolean, peak: Float): Float =
    if (short) 9f + peak * Math.sin(Math.PI * u).toFloat else HAND * (1f - u) + peak * 4f * u * (1f - u)

  // ═══════════════════════════════════════════════════════════════
  //  BOMBS
  // ═══════════════════════════════════════════════════════════════
  // A bomb's collar, on its crown (the body a disc of radius 10)
  private val COLLAR = Array(-3.4f, -8.2f, 3.4f, -8.2f, 3.8f, -11.6f, -3.8f, -11.6f)

  /**
   * The Bombardier's comic bomb: round, black and glossy, a collar on its crown and a fuse curling out of it,
   * fizzing and burning down as it flies; glaring the way it goes out of two white eyes under a scowl. Rocking
   * as it flies, heavy.
   */
  private def comicBomb(sb: ShapeBatch, x: Float, y: Float, k: Float, rot: Float, u: Float, tick: Int, id: Int, iw: Float,
                        ndx: Float, ndy: Float, a: Float, face: Boolean): Unit = {
    frame(x, y, rot, k)
    val R = 10f * k
    // Ink: the ball, its collar
    sb.fillOval(x, y, R + iw, R + iw, BK_IR, BK_IG, BK_IB, 0.96f * a, 16)
    var n = pts(COLLAR)
    fat(sb, n, iw, BK_IR, BK_IG, BK_IB, 0.96f * a)
    // The fuse, burning down as it goes: a curl out of the collar
    val burn = 1f - 0.45f * u
    val wig = Math.sin((tick + id * 3) * 0.5).toFloat * 0.7f
    _pvX(0) = fx(0.4f, -11.2f); _pvY(0) = fy(0.4f, -11.2f)
    _pvX(1) = fx(1.8f + wig * 0.4f, -11.2f - 3.4f * burn); _pvY(1) = fy(1.8f + wig * 0.4f, -11.2f - 3.4f * burn)
    _pvX(2) = fx(1.8f + 3.4f * burn + wig, -11.2f - 5f * burn); _pvY(2) = fy(1.8f + 3.4f * burn + wig, -11.2f - 5f * burn)
    sb.strokePolylineTapered(_pvX, _pvY, 3, 2.1f * k + iw, 1.6f * k + iw, BK_IR, BK_IG, BK_IB, a, a)
    sb.strokePolylineTapered(_pvX, _pvY, 3, 2.1f * k, 1.6f * k, 0.88f, 0.76f, 0.5f, a, a)
    // The ball, glossy: lit toward the light, near black at its rim
    n = lumpPts(x, y, R, R, 16, 0f, 0, 0f)
    sb.fillFanShaded(x + KEY_LIGHT_X * R * 0.38f, y + KEY_LIGHT_Y * R * 0.38f, _gx, _gy, n, 0.5f,
      0.46f, 0.48f, 0.58f, a, 0.17f, 0.17f, 0.22f, a, 0.07f, 0.07f, 0.1f, a)
    // The collar, lit along its top
    n = pts(COLLAR)
    sb.fillPolygon(_gx, _gy, n, 0.42f, 0.44f, 0.52f, a)
    gLine(sb, -3.2f, -10.8f, 3.2f, -10.8f, 1.1f, 0.74f, 0.76f, 0.84f, a)
    // The hard shine
    sb.fillOval(x + KEY_LIGHT_X * R * 0.45f, y + KEY_LIGHT_Y * R * 0.46f, R * 0.3f, R * 0.17f, 1f, 1f, 1f, 0.9f * a, 8)
    sb.fillOval(x + KEY_LIGHT_X * R * 0.02f, y + KEY_LIGHT_Y * R * 0.78f, R * 0.08f, R * 0.07f, 1f, 1f, 1f, 0.8f * a, 5)
    if (face) {
      // Two white eyes glaring the way it flies, a scowl cutting their tops
      val lx = clampF(ndx, -1f, 1f) * 0.9f; val ly = clampF(ndy, -1f, 1f) * 0.6f
      var e = 0
      while (e < 2) {
        val ex = if (e == 0) -3.1f else 3.1f
        gDot(sb, ex, 1.2f, 2.3f, 2.9f, 1f, 1f, 1f, a, 8)
        gDot(sb, ex + lx, 1.6f + ly, 1.15f, 1.45f, BK_IR, BK_IG, BK_IB, a, 6)
        // The brow: low toward the middle
        val inX = if (e == 0) -0.6f else 0.6f; val outX = if (e == 0) -5.8f else 5.8f
        gLine(sb, outX, -2.4f, inX, -0.5f, 1.5f, BK_IR, BK_IG, BK_IB, a)
        e += 1
      }
    }
    // The fuse fizzing at its end
    fizz(sb, _pvX(2), _pvY(2), 6f * k, tick, id, 1f, 0.78f, 0.22f, a)
  }

  /** The Bombardier's cluster bomb: his comic bomb with two bomblets strapped to it, each with a fuse of its own. */
  private def cluster(sb: ShapeBatch, x: Float, y: Float, k: Float, rot: Float, u: Float, tick: Int, id: Int, iw: Float,
                      ndx: Float, ndy: Float, a: Float): Unit = {
    frame(x, y, rot, k)
    var c = 0
    while (c < 2) {
      val ox = if (c == 0) -8.4f else 8.4f
      val cx = fx(ox, 4.2f); val cy = fy(ox, 4.2f)
      val r = 5.2f * k
      sb.fillOval(cx, cy, r + iw, r + iw, BK_IR, BK_IG, BK_IB, 0.96f * a, 10)
      val n = lumpPts(cx, cy, r, r, 10, 0f, 0, 0f)
      sb.fillFanShaded(cx + KEY_LIGHT_X * r * 0.38f, cy + KEY_LIGHT_Y * r * 0.38f, _gx, _gy, n, 0.5f,
        0.5f, 0.52f, 0.6f, a, 0.2f, 0.2f, 0.25f, a, 0.08f, 0.08f, 0.11f, a)
      sb.fillOval(cx + KEY_LIGHT_X * r * 0.45f, cy + KEY_LIGHT_Y * r * 0.46f, r * 0.3f, r * 0.17f, 1f, 1f, 1f, 0.85f * a, 6)
      // Its own little fuse, fizzing
      val tx = fx(ox * 1.32f, 0.4f); val ty = fy(ox * 1.32f, 0.4f)
      sb.strokeLine(fx(ox * 1.1f, 1.8f), fy(ox * 1.1f, 1.8f), tx, ty, 1.4f * k + 1.2f, 0.88f, 0.76f, 0.5f, a)
      // its spark: one star of light, flickering (a bomblet's fuse is a twinkle beside the bomb's)
      Shafts.glint(sb, tx, ty, 3.6f * k * (0.8f + 0.2f * Math.abs(Math.sin((tick + id + c * 5) * 0.9)).toFloat), 1f, 0.86f, 0.3f, a)
      c += 1
    }
    comicBomb(sb, x, y, k * 0.9f, rot, u, tick, id, iw, ndx, ndy, a, true)
    // The red strap round the three
    frame(x, y, rot, k)
    gLine(sb, -12f, 5.6f, 12f, 5.6f, 2.6f + iw / k, BK_IR, BK_IG, BK_IB, a)
    gLine(sb, -12f, 5.6f, 12f, 5.6f, 2.6f, 0.86f, 0.16f, 0.14f, a)
    gLine(sb, -11f, 4.9f, 11f, 4.9f, 0.7f, 1f, 0.56f, 0.5f, a)
  }

  // The frag grenade, its long axis local y (the fuse up): a ribbed egg of olive drab
  private val FR_CAP = Array(-2.8f, -9.4f, 2.8f, -9.4f, 3f, -12.6f, -3f, -12.6f)
  private val FR_SPOON = Array(2.4f, -12.2f, 4.6f, -12.6f, 8.6f, -2.4f, 7f, -1.6f)
  private val FR_SPOON_A = Array(2.4f, -12.2f, 4.6f, -12.6f, 6.2f, -8.4f, 4.4f, -8f)

  /**
   * The Soldier's frag grenade: a ribbed egg of olive drab, its grooves cut in a grid, a steel fuse on its crown
   * with the spoon down its side and the pull ring off it, tumbling end over end; a wisp of the fuse's smoke.
   */
  private def frag(sb: ShapeBatch, x: Float, y: Float, k: Float, rot: Float, tick: Int, id: Int, iw: Float,
                   ndx: Float, ndy: Float, a: Float): Unit = {
    // The fuse's smoke, left behind
    val t = loop(tick, 0.06, id * 0.29)
    puff(sb, x - ndx * (12f + 16f * t) * k, y - ndy * (12f + 16f * t) * k - (6f + 10f * t) * k, (1.6f + 2.4f * t) * k,
      id, 0.2f, 0.2f, 0.2f, 0.88f, 0.88f, 0.84f, 0.6f, 0.6f, 0.58f, (1f - t) * 0.85f * a)
    frame(x, y, rot, k)
    // Ink: the egg, the cap, the spoon
    var n = ovalPts(0f, 0f, 8.2f, 10f, 0f, 16)
    fat(sb, n, iw, 0.08f, 0.1f, 0.04f, 0.96f * a)
    n = pts(FR_CAP); fat(sb, n, iw, ST_IR, ST_IG, ST_IB, 0.96f * a)
    n = pts(FR_SPOON); fat(sb, n, iw, ST_IR, ST_IG, ST_IB, 0.96f * a)
    // The pull ring, swinging off the cap
    val sw = Math.sin((tick + id * 7) * 0.45).toFloat * 0.5f
    val rx = fx(-4.6f + sw, -13.4f); val ry = fy(-4.6f + sw, -13.4f)
    sb.strokeOval(rx, ry, 2.4f * k, 2.4f * k, 1.6f * k + 1.6f, ST_IR, ST_IG, ST_IB, a, 10)
    sb.strokeOval(rx, ry, 2.4f * k, 2.4f * k, 1.3f * k, 0.8f, 0.82f, 0.86f, a, 10)
    // The egg, lit toward the light
    val ex = fx(0f, 0f); val ey = fy(0f, 0f)
    n = ovalPts(0f, 0f, 8.2f, 10f, 0f, 16)
    sb.fillFanShaded(ex + KEY_LIGHT_X * 8f * k * 0.4f, ey + KEY_LIGHT_Y * 8f * k * 0.4f, _gx, _gy, n, 0.5f,
      0.64f, 0.7f, 0.4f, a, 0.42f, 0.47f, 0.24f, a, 0.24f, 0.28f, 0.12f, a)
    // Its grooves in a grid
    var gI = 0
    while (gI < 2) {
      val yy = if (gI == 0) -3.6f else 3.4f
      val half = 8.2f * Math.sqrt(1f - (yy / 10f) * (yy / 10f)).toFloat
      gLine(sb, -half * 0.96f, yy, half * 0.96f, yy, 1.3f, 0.14f, 0.17f, 0.06f, a)
      gI += 1
    }
    gLine(sb, -3.4f, -9f, -3.4f, 9f, 1.2f, 0.14f, 0.17f, 0.06f, a)
    gLine(sb, 3.4f, -9f, 3.4f, 9f, 1.2f, 0.14f, 0.17f, 0.06f, a)
    // The steel cap and the spoon, lit along their tops
    n = pts(FR_CAP); sb.fillPolygon(_gx, _gy, n, 0.58f, 0.6f, 0.66f, a)
    gLine(sb, -2.6f, -11.8f, 2.6f, -11.8f, 1f, 0.9f, 0.92f, 0.96f, a)
    n = pts(FR_SPOON); sb.fillPolygon(_gx, _gy, n, 0.56f, 0.58f, 0.64f, a)
    n = pts(FR_SPOON_A); sb.fillPolygon(_gx, _gy, n, 0.84f, 0.86f, 0.92f, a)
    // The hard shine, up toward the light
    sb.fillOval(ex + KEY_LIGHT_X * 8f * k * 0.48f, ey + KEY_LIGHT_Y * 10f * k * 0.42f, 2.3f * k, 1.3f * k, 1f, 1f, 0.94f,
      0.85f * a, 7)
  }

  // The EMP charge: a squat drum, its long axis local x
  private val EMP_BODY = Array(-9.4f, -4.6f, -8.2f, -6.4f, 8.2f, -6.4f, 9.4f, -4.6f, 9.4f, 4.6f, 8.2f, 6.4f, -8.2f, 6.4f, -9.4f, 4.6f)
  private val EMP_TOP = Array(-8.6f, -5.2f, -7.6f, -5.8f, 7.6f, -5.8f, 8.6f, -5.2f, 8.6f, -2.8f, -8.6f, -2.8f)
  private val EMP_WIN = Array(-3.2f, -6.8f, 3.2f, -6.8f, 3.2f, 6.8f, -3.2f, 6.8f)
  private val EMP_CORE = Array(-1.6f, -5.6f, 1.6f, -5.6f, 1.6f, 5.6f, -1.6f, 5.6f)

  /**
   * The Railgunner's EMP charge: a squat gunmetal drum, a window of his blue light round its middle, copper coils
   * either side of it, arcs of it crackling off, tumbling.
   */
  private def emp(sb: ShapeBatch, x: Float, y: Float, k: Float, rot: Float, tick: Int, id: Int, iw: Float, a: Float): Unit = {
    frame(x, y, rot, k)
    var n = pts(EMP_BODY); fat(sb, n, iw, ST_IR, ST_IG, ST_IB, 0.96f * a)
    n = pts(EMP_WIN); fat(sb, n, iw * 0.8f, 0.02f, 0.1f, 0.26f, 0.96f * a)
    n = pts(EMP_BODY); sb.fillPolygon(_gx, _gy, n, 0.24f, 0.26f, 0.32f, a)
    // Lit along the side toward the light: local -y when it faces up, else +y
    val upNeg = (Math.sin(rot) * KEY_LIGHT_X - Math.cos(rot) * KEY_LIGHT_Y) > 0
    n = pts(EMP_TOP)
    if (!upNeg) { var i = 0; while (i < n) { val lx = EMP_TOP(i * 2); val ly = -EMP_TOP(i * 2 + 1); _gx(i) = fx(lx, ly); _gy(i) = fy(lx, ly); i += 1 } }
    sb.fillPolygon(_gx, _gy, n, 0.46f, 0.5f, 0.58f, a)
    // The coils
    var c = 0
    while (c < 2) {
      val cx0 = if (c == 0) -6.2f else 4.4f
      var w = 0
      while (w < 2) {
        val xx = cx0 + w * 1.8f
        gLine(sb, xx, -6.6f, xx, 6.6f, 1.5f, 0.92f, 0.58f, 0.26f, a)
        w += 1
      }
      c += 1
    }
    // Its window of light, beating
    val beat = 0.75f + 0.25f * Math.sin((tick + id * 3) * 0.6).toFloat
    n = pts(EMP_WIN); sb.fillPolygon(_gx, _gy, n, 0.3f * beat, 0.6f * beat, 1f, a)
    n = pts(EMP_CORE); sb.fillPolygon(_gx, _gy, n, mix(0.6f, 1f, beat - 0.5f), mix(0.85f, 1f, beat - 0.5f), 1f, a)
    // Arcs crackling off it, struck anew every few ticks
    var z = 0
    while (z < 2) {
      val seed = (tick + id) / 3 + z * 17
      val ang = (hash2(seed, 1) * 3.1416f) + (if (z == 0) 0f else 3.1416f)
      val ca = Math.cos(ang).toFloat; val saa = Math.sin(ang).toFloat
      val r0 = 6.8f * k; val r1 = (12f + 3f * hash2(seed, 2)) * k
      _pvX(0) = x + ca * r0; _pvY(0) = y + saa * r0
      _pvX(1) = x + ca * (r0 + r1) * 0.5f - saa * 2.6f * k * hash2(seed, 3); _pvY(1) = y + saa * (r0 + r1) * 0.5f + ca * 2.6f * k * hash2(seed, 3)
      _pvX(2) = x + ca * r1; _pvY(2) = y + saa * r1
      sb.strokePolyline(_pvX, _pvY, 3, 1.6f * k + 1.4f, 0.04f, 0.1f, 0.3f, 0.9f * a)
      sb.strokePolyline(_pvX, _pvY, 3, 1.2f * k, 0.45f, 0.78f, 1f, a)
      sb.strokePolyline(_pvX, _pvY, 3, 0.45f * k, 1f, 1f, 1f, a)
      z += 1
    }
  }

  /**
   * The Pirate's cannonball: black iron, pitted, rolling, trailing the powder smoke it was fired in and sparks of
   * burning powder.
   */
  private def cannonball(sb: ShapeBatch, x: Float, y: Float, k: Float, rot: Float, tick: Int, id: Int, iw: Float,
                         ndx: Float, ndy: Float, a: Float): Unit = {
    // Powder smoke rolling off behind it
    var p = 1
    while (p >= 0) {
      val t = loop(tick, 0.05, p * 0.5 + id * 0.21)
      val d = (9f + t * 20f) * k
      puff(sb, x - ndx * d + hash2(id, p) * 2f * k, y - ndy * d - t * 6f * k, (3.2f + 4f * t) * k, id + p,
        0.22f, 0.21f, 0.2f, 0.92f, 0.91f, 0.88f, 0.66f, 0.65f, 0.62f, (1f - t * t) * 0.9f * a)
      p -= 1
    }
    // Burning powder spitting off it
    var s = 0
    while (s < 2) {
      val t = loop(tick, 0.09, s * 0.5 + id * 0.37)
      Shafts.glint(sb, x - ndx * (10f + t * 12f) * k + hash2(id + 3, s) * 5f * k, y - ndy * (10f + t * 12f) * k - t * 4f * k,
        2.6f * k * (1f - t), 1f, 0.66f, 0.2f, (1f - t) * a)
      s += 1
    }
    val R = 9.4f * k
    ball(sb, x, y, R, 16, 0, 0f, iw, BK_IR, BK_IG, BK_IB, 0.56f, 0.56f, 0.6f, 0.24f, 0.24f, 0.27f, 0.1f, 0.1f, 0.12f, a)
    // Pitted, the pits rolling round with it
    val cr = Math.cos(rot).toFloat; val sr = Math.sin(rot).toFloat
    var i = 0
    while (i < 3) {
      val px = PITS(i * 2); val py = PITS(i * 2 + 1)
      val qx = (px * cr - py * sr) * R; val qy = (px * sr + py * cr) * R
      val pr = (0.16f - i * 0.03f) * R
      sb.fillOval(x + qx, y + qy, pr, pr * 0.8f, 0.07f, 0.07f, 0.09f, 0.9f * a, 7)
      sb.fillOval(x + qx + pr * 0.3f, y + qy + pr * 0.3f, pr * 0.5f, pr * 0.36f, 0.5f, 0.5f, 0.54f, 0.7f * a, 5)
      i += 1
    }
    sb.fillOval(x + KEY_LIGHT_X * R * 0.45f, y + KEY_LIGHT_Y * R * 0.46f, R * 0.3f, R * 0.16f, 1f, 1f, 1f, 0.85f * a, 8)
  }
  private val PITS = Array(0.42f, 0.18f, -0.3f, 0.44f, 0.1f, -0.52f)

  // The napalm bomb, nose along local +x: a fat teardrop, a band, a tail ring of fins
  private val NP_BODY = Array(9.6f, 0f, 9.2f, -2.8f, 7.6f, -5f, 4.4f, -6.2f, -1f, -6f, -6.6f, -4f, -9.8f, -2.2f,
    -9.8f, 2.2f, -6.6f, 4f, -1f, 6f, 4.4f, 6.2f, 7.6f, 5f, 9.2f, 2.8f)
  private val NP_FIN_A = Array(-6.8f, -3.6f, -9.8f, -2.2f, -13.8f, -8.4f, -10.6f, -8.8f)
  private val NP_FIN_B = Array(-6.8f, 3.6f, -10.6f, 8.8f, -13.8f, 8.4f, -9.8f, 2.2f)
  private val NP_NOSE = Array(9.6f, 0f, 9.2f, -2.8f, 7.6f, -5f, 6f, -5.7f, 6f, 5.7f, 7.6f, 5f, 9.2f, 2.8f)
  private val NP_FLAME = Array(4.6f, -1.6f, 2.6f, -3.8f, -0.8f, -4.4f, -6.4f, -2.6f, -2.6f, -1.2f, -7.2f, 0.4f, -2.2f, 1.6f, 0.4f, 0.8f)

  /**
   * The Pilot's napalm bomb: a fat finned bomb of olive drab, a red nose and hot-rod flames painted down its side,
   * its arming vane spinning on its nose; it noses over to point the way it falls.
   */
  private def napalm(sb: ShapeBatch, x: Float, y: Float, k: Float, ux: Float, uy: Float, tick: Int, id: Int, iw: Float,
                     a: Float): Unit = {
    val rot = Math.atan2(uy, ux).toFloat
    // Its painted side toward us, lit along the top whichever way it points
    val fl = Shafts.flipOf(ux, uy)
    frame(x, y, rot, k, 1f, 1f)
    // (the frame mirrored across the flight by fl: local y * fl)
    var n = ptsFl(NP_FIN_A, fl); fat(sb, n, iw, 0.08f, 0.1f, 0.04f, 0.96f * a)
    n = ptsFl(NP_FIN_B, fl); fat(sb, n, iw, 0.08f, 0.1f, 0.04f, 0.96f * a)
    n = ptsFl(NP_BODY, fl); fat(sb, n, iw, 0.08f, 0.1f, 0.04f, 0.96f * a)
    n = ptsFl(NP_FIN_A, fl); sb.fillPolygon(_gx, _gy, n, 0.6f, 0.66f, 0.42f, a)
    n = ptsFl(NP_FIN_B, fl); sb.fillPolygon(_gx, _gy, n, 0.3f, 0.35f, 0.2f, a)
    n = ptsFl(NP_BODY, fl)
    val cx = fx(0f, 0f); val cy = fy(0f, 0f)
    sb.fillFanShaded(fx(1f, -2.6f * fl), fy(1f, -2.6f * fl), _gx, _gy, n, 0.55f, 0.64f, 0.7f, 0.44f, a, 0.42f, 0.48f, 0.27f, a,
      0.26f, 0.3f, 0.15f, a)
    n = ptsFl(NP_NOSE, fl); sb.fillPolygon(_gx, _gy, n, 0.86f, 0.18f, 0.12f, a)
    gLine(sb, 6f, -5.6f * fl, 6f, 5.6f * fl, 1.2f, 1f, 0.86f, 0.24f, a)
    // The flames painted down its side
    n = ptsFl(NP_FLAME, fl)
    sb.fillFan(fx(-1.8f, -0.6f * fl), fy(-1.8f, -0.6f * fl), _gx, _gy, n, 1f, 0.6f, 0.12f, a)
    var i = 0
    while (i < n) { _gx(i) = mix(_gx(i), fx(-0.4f, -0.8f * fl), 0.45f); _gy(i) = mix(_gy(i), fy(-0.4f, -0.8f * fl), 0.45f); i += 1 }
    sb.fillFan(fx(-0.4f, -0.8f * fl), fy(-0.4f, -0.8f * fl), _gx, _gy, n, 1f, 0.92f, 0.4f, a)
    // The shine along its top
    gLine(sb, -4f, -4.6f * fl, 5.2f, -4.8f * fl, 1.2f, 1f, 1f, 0.92f, 0.8f * a)
    // The arming vane spinning on its nose: two blades flicking round
    val sp = Math.cos((tick + id) * 1.3).toFloat
    val px = fx(11f, 0f); val py = fy(11f, 0f)
    val bx = -uy * 5f * k * sp; val by = ux * 5f * k * sp
    sb.strokeLine(px - bx, py - by, px + bx, py + by, 2.4f * k + 1.6f, 0.08f, 0.1f, 0.04f, a)
    sb.strokeLine(px - bx, py - by, px + bx, py + by, 2.2f * k, 0.78f, 0.8f, 0.84f, a)
    sb.fillOval(px, py, 1.4f * k + 0.8f, 1.4f * k + 0.8f, 0.08f, 0.1f, 0.04f, a, 6)
    sb.fillOval(px, py, 1.4f * k, 1.4f * k, 0.86f, 0.18f, 0.12f, a, 6)
    // Its tail in the air
    var s = 0
    while (s < 2) {
      val t = loop(tick, 0.08, s * 0.5 + id * 0.17)
      val tx = fx(-12f - t * 10f, (s * 2 - 1) * 4f * fl); val ty = fy(-12f - t * 10f, (s * 2 - 1) * 4f * fl)
      sb.fillOval(tx, ty, (1.6f + t) * k, (1.6f + t) * k, 1f, 1f, 1f, 0.6f * (1f - t) * a, 6)
      s += 1
    }
  }

  /** Local points mirrored across the frame's x axis by `fl`, through the frame. */
  private def ptsFl(local: Array[Float], fl: Float): Int = {
    val n = local.length / 2
    var i = 0
    while (i < n) { val lx = local(i * 2); val ly = local(i * 2 + 1) * fl; _gx(i) = fx(lx, ly); _gy(i) = fy(lx, ly); i += 1 }
    // A mirrored outline runs the other way round; fillFat and fillPolygon take either
    n
  }

  // ═══════════════════════════════════════════════════════════════
  //  THE PLAGUE DOCTOR'S FLASK
  // ═══════════════════════════════════════════════════════════════
  private val FK_NECK = Array(-3f, -4.6f, 3f, -4.6f, 3f, -11.4f, -3f, -11.4f)
  private val FK_CORK = Array(-3.5f, -11f, 3.5f, -11f, 3.9f, -15.2f, -3.9f, -15.2f)
  private val FK_RAG = Array(-3.7f, -6.8f, 3.7f, -6.8f, 3.7f, -9.4f, -3.7f, -9.4f)
  private val FK_TAIL = Array(3.2f, -8f, 7.2f, -9f, 8.2f, -6.6f, 3.7f, -7f)

  /**
   * The Plague Doctor's blight bomb: a stoppered bottle of yellow-green pus, a dirty rag tied round its neck,
   * bubbles rising through it, tumbling, flies buzzing round it and a wisp of blight off its cork.
   */
  private def flask(sb: ShapeBatch, x: Float, y: Float, k: Float, rot: Float, tick: Int, id: Int, iw: Float, a: Float): Unit = {
    frame(x, y, rot, k)
    val bx = fx(0f, 2.2f); val by = fy(0f, 2.2f)
    val R = 8.4f * k
    // Ink: the neck, the cork, the bulb
    var n = pts(FK_NECK); fat(sb, n, iw, 0.13f, 0.14f, 0.02f, 0.96f * a)
    n = pts(FK_CORK); fat(sb, n, iw, 0.13f, 0.14f, 0.02f, 0.96f * a)
    n = pts(FK_TAIL); fat(sb, n, iw, 0.13f, 0.14f, 0.02f, 0.96f * a)
    sb.fillOval(bx, by, R + iw, R + iw, 0.13f, 0.14f, 0.02f, 0.96f * a, 16)
    // The glass, the cork, the rag and its tail
    n = pts(FK_NECK); sb.fillPolygon(_gx, _gy, n, 0.74f, 0.82f, 0.7f, a)
    n = pts(FK_CORK); sb.fillPolygon(_gx, _gy, n, 0.66f, 0.44f, 0.24f, a)
    gLine(sb, -3.4f, -14.2f, 3.4f, -14.2f, 1f, 0.86f, 0.66f, 0.4f, a)
    // The pus brimming in it, lit toward the light, its blight deep at its rim
    val slosh = 1f + 0.04f * Math.sin((tick + id * 3) * 0.4).toFloat
    n = lumpPts(bx, by, R * slosh, R / slosh, 14, 0f, id, 0.03f)
    sb.fillFanShaded(bx + KEY_LIGHT_X * R * 0.34f, by + KEY_LIGHT_Y * R * 0.3f, _gx, _gy, n, 0.55f,
      0.94f, 0.96f, 0.56f, a, 0.74f, 0.78f, 0.2f, a, 0.46f, 0.5f, 0.08f, a)
    n = pts(FK_TAIL); sb.fillPolygon(_gx, _gy, n, 0.7f, 0.64f, 0.48f, a)
    n = pts(FK_RAG); sb.fillPolygon(_gx, _gy, n, 0.84f, 0.78f, 0.6f, a)
    gLine(sb, -3.6f, -8.1f, 3.6f, -8.1f, 0.8f, 0.52f, 0.46f, 0.3f, a)
    // The plague's red cross daubed on it, as on a plague house's door
    gLine(sb, -2.8f, -0.4f, 2.8f, 5.2f, 2.6f, 0.13f, 0.14f, 0.02f, a)
    gLine(sb, 2.8f, -0.4f, -2.8f, 5.2f, 2.6f, 0.13f, 0.14f, 0.02f, a)
    gLine(sb, -2.6f, -0.2f, 2.6f, 5f, 1.5f, 0.82f, 0.12f, 0.1f, a)
    gLine(sb, 2.6f, -0.2f, -2.6f, 5f, 1.5f, 0.82f, 0.12f, 0.1f, a)
    // Bubbles rising in it
    var bI = 0
    while (bI < 2) {
      val t = loop(tick, 0.07, bI * 0.5 + id * 0.13)
      val ox = hash2(id + 5, bI) * R * 0.5f
      sb.fillOval(bx + ox, by + R * (0.55f - 1f * t), (0.9f + 0.6f * t) * k, (0.9f + 0.6f * t) * k, 1f, 1f, 0.78f, 0.9f * a, 6)
      bI += 1
    }
    // The shine on its glass
    sb.strokeArc(bx, by, R * 0.72f, R * 0.72f, 3.55f, 0.95f, 1.8f * k, 1f, 1f, 1f, 0.92f * a, 4)
    // A wisp of blight off its cork
    val wt = loop(tick, 0.05, id * 0.23)
    val wx = fx(0f, -15.6f); val wy = fy(0f, -15.6f)
    sb.fillOval(wx + (wt - 0.3f) * 4f * k, wy - wt * 9f * k, (1.8f + 2.4f * wt) * k + 1f, (1.6f + 2f * wt) * k + 1f, 0.13f, 0.14f,
      0.02f, 0.7f * (1f - wt) * a, 8)
    sb.fillOval(wx + (wt - 0.3f) * 4f * k, wy - wt * 9f * k, (1.8f + 2.4f * wt) * k, (1.6f + 2f * wt) * k, 0.66f, 0.74f, 0.24f,
      0.85f * (1f - wt) * a, 8)
    // Flies buzzing round it, in figure eights
    var f = 0
    while (f < 2) {
      val ph = (tick + id * 7) * 0.33 + f * 3.1
      val fxp = x + Math.sin(ph).toFloat * 14f * k
      val fyp = y - 4f * k + Math.sin(ph * 2).toFloat * 5f * k
      val flap = if (((tick + f) & 1) == 0) 1f else 0.55f
      sb.fillOval(fxp - 1f * k, fyp - 1.3f * k, 1.4f * k * flap, 0.9f * k, 0.92f, 0.96f, 1f, 0.85f * a, 5)
      sb.fillOval(fxp + 1f * k, fyp - 1.3f * k, 1.4f * k * flap, 0.9f * k, 0.92f, 0.96f, 1f, 0.85f * a, 5)
      sb.fillOval(fxp, fyp, 1.3f * k, 1f * k, 0.06f, 0.06f, 0.04f, a, 6)
      f += 1
    }
  }

  // ═══════════════════════════════════════════════════════════════
  //  THE RETIRED MINE AND CRYSTAL
  // ═══════════════════════════════════════════════════════════════

  /** The retired spiked mine: a steel ball, six spikes turning round it, a red light blinking. */
  private def mine(sb: ShapeBatch, x: Float, y: Float, k: Float, rot: Float, tick: Int, id: Int, iw: Float, a: Float): Unit = {
    frame(x, y, rot, k)
    var pass = 0
    while (pass < 2) {
      var i = 0
      while (i < 6) {
        val c = unitC(6, i); val s = unitS(6, i)
        _gx(0) = fx(c * 6.2f - s * 2f, s * 6.2f + c * 2f); _gy(0) = fy(c * 6.2f - s * 2f, s * 6.2f + c * 2f)
        _gx(1) = fx(c * 6.2f + s * 2f, s * 6.2f - c * 2f); _gy(1) = fy(c * 6.2f + s * 2f, s * 6.2f - c * 2f)
        _gx(2) = fx(c * 11.4f, s * 11.4f); _gy(2) = fy(c * 11.4f, s * 11.4f)
        if (pass == 0) fat(sb, 3, iw, ST_IR, ST_IG, ST_IB, 0.96f * a)
        else sb.fillPolygon(_gx, _gy, 3, 0.66f, 0.7f, 0.78f, a)
        i += 1
      }
      if (pass == 0) sb.fillOval(x, y, 7.4f * k + iw, 7.4f * k + iw, ST_IR, ST_IG, ST_IB, 0.96f * a, 14)
      pass += 1
    }
    val R = 7.4f * k
    val n = lumpPts(x, y, R, R, 14, 0f, 0, 0f)
    sb.fillFanShaded(x + KEY_LIGHT_X * R * 0.38f, y + KEY_LIGHT_Y * R * 0.38f, _gx, _gy, n, 0.5f, 0.7f, 0.74f, 0.82f, a,
      0.36f, 0.4f, 0.48f, a, 0.18f, 0.2f, 0.26f, a)
    val blink = if (((tick + id * 3) / 6) % 2 == 0) 1f else 0.25f
    sb.fillOval(x, y, 2.4f * k + 1f, 2.4f * k + 1f, ST_IR, ST_IG, ST_IB, a, 8)
    sb.fillOval(x, y, 2.4f * k, 2.4f * k, mix(0.4f, 1f, blink), 0.12f * blink + 0.05f, 0.1f, a, 8)
    if (blink > 0.5f) sb.fillOval(x - 0.6f * k, y - 0.7f * k, 0.8f * k, 0.6f * k, 1f, 0.8f, 0.76f, a, 5)
  }

  // A crystal of ice: its outline, then three facets fanned from its heart (the Glacier's ice)
  private val CRY = Array(0f, -11f, 6.4f, -5.6f, 7.4f, 3.2f, 2.2f, 10.6f, -4.8f, 8f, -7.6f, -1.8f)

  /** The retired frost trap: a crystal of ice tumbling, its faces each a tone, a glint at its tip. */
  private def crystal(sb: ShapeBatch, x: Float, y: Float, k: Float, rot: Float, tick: Int, id: Int, iw: Float, a: Float): Unit = {
    frame(x, y, rot, k)
    var n = pts(CRY)
    fat(sb, n, iw, 0.04f, 0.12f, 0.32f, 0.96f * a)
    sb.fillPolygon(_gx, _gy, n, 0.56f, 0.8f, 0.98f, a)
    val cx = fx(-0.6f, 0.4f); val cy = fy(-0.6f, 0.4f)
    // The lit face (toward the light whichever way it has turned), the shaded one opposite
    var i = 0
    var best = 0; var bestD = -9f; var worst = 0; var worstD = 9f
    while (i < 6) {
      val d = (_gx(i) - cx) * KEY_LIGHT_X + (_gy(i) - cy) * KEY_LIGHT_Y
      if (d > bestD) { bestD = d; best = i }
      if (d < worstD) { worstD = d; worst = i }
      i += 1
    }
    var f = 0
    while (f < 2) {
      val v = if (f == 0) best else worst
      val v2 = if (v == 5) 0 else v + 1
      val v0 = if (v == 0) 5 else v - 1
      _polyXs4(0) = cx; _polyYs4(0) = cy; _polyXs4(1) = _gx(v0); _polyYs4(1) = _gy(v0)
      _polyXs4(2) = _gx(v); _polyYs4(2) = _gy(v); _polyXs4(3) = _gx(v2); _polyYs4(3) = _gy(v2)
      if (f == 0) sb.fillPolygon(_polyXs4, _polyYs4, 4, 0.84f, 0.94f, 1f, a)
      else sb.fillPolygon(_polyXs4, _polyYs4, 4, 0.26f, 0.5f, 0.84f, a)
      f += 1
    }
    Shafts.glint(sb, _gx(best), _gy(best), (4f + 1.6f * Math.sin((tick + id) * 0.4).toFloat) * k, 1f, 1f, 1f, 0.9f * a)
  }

  // ═══════════════════════════════════════════════════════════════
  //  THE AVALANCHE'S BOULDER
  // ═══════════════════════════════════════════════════════════════
  private val _rkX = new Array[Float](16)
  private val _rkY = new Array[Float](16)

  /**
   * The Avalanche's crush: a great boulder of blue ice rolling over and over, in planes laid side by side (its
   * ink a ring, its shade a ring left on its far side, its body, its lit top plane), a heavy cap of snow on its
   * crown whichever way it has rolled, icicles under it, snow shaken off behind it in puffs and chips of ice.
   */
  private def avalanche(sb: ShapeBatch, x: Float, y: Float, k: Float, rot: Float, tick: Int, id: Int, ndx: Float, ndy: Float,
                        a: Float): Unit = {
    val rr = 9.6f * k
    // Snow shaken off behind it
    var p = 1
    while (p >= 0) {
      val t = loop(tick, 0.045, p * 0.5 + id * 0.11)
      val qx = x - ndx * (rr * 0.8f + t * rr * 1.4f) + hash2(id, p) * rr * 0.3f
      val qy = y + rr * 0.3f - ndy * (rr * 0.8f + t * rr * 1.4f) - t * rr * 0.4f
      puff(sb, qx, qy, rr * (0.2f + 0.22f * t), id + p, 0.18f, 0.26f, 0.44f, 1f, 1f, 1f, 0.78f, 0.86f, 0.96f, (1f - t) * 0.9f * a)
      p -= 1
    }
    // Chips of ice falling off it
    var c = 0
    while (c < 2) {
      val t = loop(tick, 0.07, c * 0.5 + id * 0.31)
      val cx = x - ndx * rr * (0.5f + t) + (c * 2 - 1) * rr * 0.5f; val cy = y + rr * 0.2f - ndy * rr * (0.5f + t) + t * t * rr * 0.9f
      _polyXs3(0) = cx - 2.2f * k; _polyYs3(0) = cy + 1.4f * k; _polyXs3(1) = cx; _polyYs3(1) = cy - 2.6f * k
      _polyXs3(2) = cx + 2.4f * k; _polyYs3(2) = cy + 1f * k
      Shafts.fillFat(sb, _polyXs3, _polyYs3, 3, 1.4f, 0.05f, 0.14f, 0.36f, (1f - t) * a)
      sb.fillPolygon(_polyXs3, _polyYs3, 3, 0.78f, 0.92f, 1f, (1f - t) * a)
      c += 1
    }
    val n = lumpPts(x, y, rr, rr * 0.92f, 10, rot, id * 7 + 11, 0.14f)
    var i = 0
    while (i < n) { _rkX(i) = _gx(i); _rkY(i) = _gy(i); i += 1 }
    // Icicles hanging under it, from its lowest corners
    var lo = 0; var lo2 = 1
    i = 0
    while (i < n) { if (_rkY(i) > _rkY(lo)) { lo2 = lo; lo = i } else if (i != lo && _rkY(i) > _rkY(lo2)) lo2 = i; i += 1 }
    var ic = 0
    while (ic < 2) {
      val v = if (ic == 0) lo else lo2
      val ix = mix(_rkX(v), x, 0.18f); val iy = mix(_rkY(v), y, 0.18f)
      _polyXs3(0) = ix - 2.4f * k; _polyYs3(0) = iy; _polyXs3(1) = ix + 2.4f * k; _polyYs3(1) = iy
      _polyXs3(2) = ix + 0.4f * k; _polyYs3(2) = iy + (5.4f - ic * 1.6f) * k
      Shafts.fillFat(sb, _polyXs3, _polyYs3, 3, 1.6f, 0.05f, 0.14f, 0.36f, a)
      sb.fillPolygon(_polyXs3, _polyYs3, 3, 0.72f, 0.9f, 1f, a)
      ic += 1
    }
    // Ink: a ring round it
    val hw = 2.4f
    i = 0
    while (i < n) {
      val dx0 = _rkX(i) - x; val dy0 = _rkY(i) - y
      val kk = hw / Math.max(1e-3f, Math.sqrt(dx0 * dx0 + dy0 * dy0).toFloat)
      _ax(i) = _rkX(i) + dx0 * kk; _ay(i) = _rkY(i) + dy0 * kk
      i += 1
    }
    ringBand(sb, _ax, _ay, _rkX, _rkY, n, 0.05f, 0.14f, 0.36f, 0.96f * a)
    // Planes: its shade a ring on its far side, its body, its lit top plane
    i = 0
    while (i < n) { _ax(i) = x + (_rkX(i) - x) * 0.82f - 0.09f * rr; _ay(i) = y + (_rkY(i) - y) * 0.82f - 0.1f * rr; i += 1 }
    ringBand(sb, _rkX, _rkY, _ax, _ay, n, 0.3f, 0.52f, 0.84f, a)
    sb.fillFan(x - 0.09f * rr, y - 0.1f * rr, _ax, _ay, n, 0.6f, 0.82f, 0.98f, a)
    i = 0
    while (i < n) { _gx(i) = x + (_rkX(i) - x) * 0.46f - 0.24f * rr; _gy(i) = y + (_rkY(i) - y) * 0.46f - 0.28f * rr; i += 1 }
    sb.fillFan(x - 0.24f * rr, y - 0.28f * rr, _gx, _gy, n, 0.86f, 0.96f, 1f, a)
    // A crack across it, turned with it
    val cr = Math.cos(rot).toFloat; val sr = Math.sin(rot).toFloat
    _pvX(0) = x + (0.7f * cr - 0.1f * sr) * rr; _pvY(0) = y + (0.7f * sr + 0.1f * cr) * rr
    _pvX(1) = x + (0.3f * cr + 0.16f * sr) * rr; _pvY(1) = y + (0.3f * sr - 0.16f * cr) * rr
    _pvX(2) = x + (0.02f * cr - 0.04f * sr) * rr; _pvY(2) = y + (0.02f * sr + 0.04f * cr) * rr
    sb.strokePolylineTapered(_pvX, _pvY, 3, 2.6f, 0.6f, 0.08f, 0.22f, 0.5f, 0.85f * a, 0.4f * a)
    // The cap of snow on its crown, whichever way it has rolled
    val capX = x - 0.06f * rr; val capY = y - 0.62f * rr
    var m = lumpPts(capX, capY, rr * 0.78f + 1.6f, rr * 0.36f + 1.6f, 10, 0.2f, id + 3, 0.12f)
    sb.fillFan(capX, capY, _gx, _gy, m, 0.05f, 0.14f, 0.36f, 0.9f * a)
    m = lumpPts(capX, capY, rr * 0.78f, rr * 0.36f, 10, 0.2f, id + 3, 0.12f)
    sb.fillFanShaded(capX - rr * 0.2f, capY - rr * 0.12f, _gx, _gy, m, 0.5f, 1f, 1f, 1f, a, 0.94f, 0.97f, 1f, a,
      0.72f, 0.82f, 0.95f, a)
    Shafts.glint(sb, x + 0.34f * rr, y + 0.04f * rr, rr * (0.3f + 0.14f * Math.sin((tick + id) * 0.5).toFloat), 1f, 1f, 1f, 0.9f * a)
  }

  private val _ringX = new Array[Float](40)
  private val _ringY = new Array[Float](40)

  /** The band between the closed outline (ox, oy) and the one (ix, iy) inside it, point for point, as one ribbon. */
  private def ringBand(sb: ShapeBatch, ox: Array[Float], oy: Array[Float], ix: Array[Float], iy: Array[Float], n: Int,
                       r: Float, g: Float, b: Float, a: Float): Unit = {
    val m = n + 1
    val nn = 2 * m
    var i = 0
    while (i < m) {
      val j = if (i == n) 0 else i
      _ringX(i) = ox(j); _ringY(i) = oy(j); _ringX(nn - 1 - i) = ix(j); _ringY(nn - 1 - i) = iy(j)
      i += 1
    }
    sb.fillRibbon(_ringX, _ringY, nn, r, g, b, a)
  }

  // ═══════════════════════════════════════════════════════════════
  //  GLOBS: the Mudslinger's mud, the Kraken's ink
  // ═══════════════════════════════════════════════════════════════

  /**
   * A glob in flight, wobbling: the Mudslinger's wet mud with a lily pad on its crown and duckweed on it, or the
   * Kraken's glossy ink with one of his white-spotted tentacles curling out of it; drops flung off behind, a drip
   * hanging off its foot.
   */
  private def glob(sb: ShapeBatch, x: Float, y: Float, k: Float, phase: Double, tick: Int, id: Int, iw: Float,
                   ndx: Float, ndy: Float, a: Float, ink: Boolean): Unit = {
    val ir = if (ink) 0.02f else 0.12f; val ig = if (ink) 0.01f else 0.07f; val ib = if (ink) 0.05f else 0.02f
    val lr = if (ink) 0.42f else 0.7f; val lg = if (ink) 0.38f else 0.52f; val lb = if (ink) 0.66f else 0.3f
    val br = if (ink) 0.12f else 0.44f; val bg = if (ink) 0.1f else 0.3f; val bb = if (ink) 0.22f else 0.14f
    val rr = if (ink) 0.05f else 0.24f; val rg = if (ink) 0.03f else 0.15f; val rb = if (ink) 0.1f else 0.06f
    // Drops flung off behind it
    var d = 0
    while (d < 2) {
      val t = loop(tick, 0.07, d * 0.5 + id * 0.19)
      val dd = (11f + t * 12f) * k
      val px = x - ndx * dd + (d * 2 - 1) * 4f * k; val py = y - ndy * dd + t * t * 6f * k
      val dr = (2f - t) * k
      sb.fillOval(px, py, dr + 1.1f, dr * 1.2f + 1.1f, ir, ig, ib, 0.9f * (1f - t) * a, 7)
      sb.fillOval(px, py, dr, dr * 1.2f, br, bg, bb, (1f - t) * a, 7)
      d += 1
    }
    val R = 9.6f * k
    // The glob, wobbling: inked as one, glossy
    val n = lumpPts(x, y, R, R * 0.94f, 14, 0f, id, 0.06f, 1.4f, phase * 1.6)
    Venoms.inkFan(sb, x, y, n, iw * 2f, ir, ig, ib, 0.96f * a)
    val n2 = lumpPts(x, y, R, R * 0.94f, 14, 0f, id, 0.06f, 1.4f, phase * 1.6)
    sb.fillFanShaded(x + KEY_LIGHT_X * R * 0.36f, y + KEY_LIGHT_Y * R * 0.36f, _gx, _gy, n2, 0.52f,
      lr, lg, lb, a, br, bg, bb, a, rr, rg, rb, a)
    // Its wet shine
    sb.fillOval(x + KEY_LIGHT_X * R * 0.44f, y + KEY_LIGHT_Y * R * 0.48f, R * 0.28f, R * 0.15f, 1f, 1f, 1f, 0.9f * a, 7)
    sb.fillOval(x + KEY_LIGHT_X * R * 0.02f, y + KEY_LIGHT_Y * R * 0.74f, R * 0.08f, R * 0.07f, 1f, 1f, 1f, 0.8f * a, 5)
    // The Kraken's tentacle rising out of his ink and curling over behind it
    if (ink) tentacle(sb, x, y, k, phase, iw, if (ndx < -0.02f) -1f else 1f, a)
    if (!ink) {
      // Duckweed on it
      var w = 0
      while (w < 3) {
        val wx = x + DUCK(w * 2) * R; val wy = y + DUCK(w * 2 + 1) * R
        sb.fillOval(wx, wy, 1.4f * k + 0.8f, 1f * k + 0.8f, 0.06f, 0.16f, 0.04f, a, 6)
        sb.fillOval(wx, wy, 1.4f * k, 1f * k, 0.5f, 0.82f, 0.28f, a, 6)
        w += 1
      }
      // A lily pad on its crown, a notch cut in it, a pink bud on it
      val px = x + 0.5f * k; val py = y - R * 0.86f
      val nP = 9
      var i = 0
      while (i < nP) {
        val ang = 0.42f + i * (5.6f / (nP - 1))
        _ax(i) = px + Math.cos(ang).toFloat * 5.6f * k; _ay(i) = py + Math.sin(ang).toFloat * 2.6f * k
        i += 1
      }
      // (its middle the last point, so the fan doesn't close over the notch) Its ink an oval under it, which
      // shows through the notch as the notch's line
      _ax(nP) = px; _ay(nP) = py
      sb.fillOval(px, py, 5.6f * k + 1.4f, 2.6f * k + 1.4f, 0.06f, 0.16f, 0.04f, a, 12)
      sb.fillFan(px, py, _ax, _ay, nP + 1, 0.42f, 0.74f, 0.26f, a)
      sb.strokeLine(px, py, px - 3.6f * k, py - 1.2f * k, 0.8f * k, 0.66f, 0.9f, 0.44f, a)
      sb.fillOval(px - 1.8f * k, py - 1.6f * k, 1.7f * k + 0.9f, 1.5f * k + 0.9f, 0.3f, 0.06f, 0.14f, a, 7)
      sb.fillOval(px - 1.8f * k, py - 1.6f * k, 1.7f * k, 1.5f * k, 1f, 0.56f, 0.74f, a, 7)
    }
  }
  private val DUCK = Array(0.36f, 0.12f, -0.18f, 0.42f, 0.56f, -0.3f)

  // The tentacle's path, rising out of the ink and curling back over it (local, +x the way it flies)
  private val TN = Array(2.4f, -5f, 3.6f, -11f, 1.8f, -16f, -2.2f, -17.6f, -5.2f, -15.4f, -4.6f, -12.4f)

  /** The Kraken's tentacle rising out of his ink and curling over behind it, swaying: navy, lit along its back,
    * spotted white. */
  private def tentacle(sb: ShapeBatch, x: Float, y: Float, k: Float, phase: Double, iw: Float, dir: Float, a: Float): Unit = {
    val sw = Math.sin(phase * 0.9).toFloat
    var i = 0
    while (i < 6) {
      val t = i / 5f
      _pvX(i) = x + (TN(i * 2) + sw * 1.6f * t) * k * dir; _pvY(i) = y + (TN(i * 2 + 1) + sw * 0.6f * t) * k
      _pvW(i) = (6.4f - 5f * t) * k + iw * 2f; _pvA(i) = 0.96f * a
      i += 1
    }
    sb.strokePolylineVar(_pvX, _pvY, _pvW, _pvA, 6, 0.02f, 0.01f, 0.05f)
    i = 0
    while (i < 6) { _pvW(i) -= iw * 2f; _pvA(i) = a; i += 1 }
    if (dir > 0f) sb.strokePolylineVarShaded(_pvX, _pvY, _pvW, _pvA, 6, 0.2f, 0.3f, 0.62f, 0.5f, 0.62f, 0.94f)
    else sb.strokePolylineVarShaded(_pvX, _pvY, _pvW, _pvA, 6, 0.5f, 0.62f, 0.94f, 0.2f, 0.3f, 0.62f)
    var s = 1
    while (s < 5) {
      sb.fillOval(_pvX(s), _pvY(s), _pvW(s) * 0.24f, _pvW(s) * 0.2f, 0.95f, 0.96f, 1f, a, 6)
      s += 2
    }
  }

  // ═══════════════════════════════════════════════════════════════
  //  WEAPONS: the spade, the hammer, the horn
  // ═══════════════════════════════════════════════════════════════
  // The Gravedigger's spade, its blade along local +x
  private val SP_HAFT = Array(-11.4f, -1.1f, 2.4f, -1.1f, 2.4f, 1.1f, -11.4f, 1.1f)
  private val SP_GRIP = Array(-15.6f, -3.6f, -11f, -2.2f, -11f, 2.2f, -15.6f, 3.6f)
  private val SP_HOLE = Array(-14.6f, -2.2f, -12.2f, -1.4f, -12.2f, 1.4f, -14.6f, 2.2f)
  private val SP_COLLAR = Array(1.6f, -2.2f, 4.2f, -2.6f, 4.2f, 2.6f, 1.6f, 2.2f)
  private val SP_BLADE = Array(4f, -5.6f, 9.4f, -5.8f, 12.6f, -4f, 14.4f, 0f, 12.6f, 4f, 9.4f, 5.8f, 4f, 5.6f)
  private val SP_LIT = Array(4.6f, -5f, 9.2f, -5.2f, 12f, -3.6f, 13.4f, -0.4f, 4.6f, -0.4f)
  private val SP_CLOD = Array(6f, 1.4f, 8.6f, 0.6f, 10.6f, 2.2f, 9.6f, 4.4f, 6.6f, 4.6f)

  /**
   * The Gravedigger's spade, swung: a wooden haft with a D grip, an iron blade lit along one face with a clod of
   * grave-earth stuck to it, tumbling in a swoosh of his grave-light green, clods falling off behind.
   */
  private def shovel(sb: ShapeBatch, x: Float, y: Float, k: Float, rot: Float, dir: Float, tick: Int, id: Int, iw: Float,
                     ndx: Float, ndy: Float, a: Float): Unit = {
    // Clods of earth falling off behind it
    var c = 0
    while (c < 2) {
      val t = loop(tick, 0.08, c * 0.5 + id * 0.27)
      val cx = x - ndx * (8f + t * 10f) * k + (c * 2 - 1) * 3f * k; val cy = y - ndy * (8f + t * 10f) * k + t * t * 12f * k
      val cr = (2.4f - t) * k
      val nn = lumpPts(cx, cy, cr + 1.1f, cr * 0.8f + 1.1f, 6, t * 3f, id + c, 0.14f)
      sb.fillFan(cx, cy, _gx, _gy, nn, 0.12f, 0.08f, 0.05f, (1f - t) * a)
      val n2 = lumpPts(cx, cy, cr, cr * 0.8f, 6, t * 3f, id + c, 0.14f)
      sb.fillFan(cx, cy, _gx, _gy, n2, 0.5f, 0.36f, 0.22f, (1f - t) * a)
      c += 1
    }
    // The swoosh of the swing, behind the blade, in his grave-light
    Slashes.swoosh(sb, x, y, rot, 2.4f * dir, 15f * k, 6f * k, 1f, 12, 1.8f, 0.04f, 0.16f, 0.08f, 0.16f, 0.5f, 0.24f,
      0.42f, 0.95f, 0.5f, 0.85f * a, 0.3f)
    frame(x, y, rot, k)
    // Ink: haft, grip, collar, blade
    var n = pts(SP_HAFT); fat(sb, n, iw, 0.11f, 0.08f, 0.05f, 0.96f * a)
    n = pts(SP_GRIP); fat(sb, n, iw, 0.11f, 0.08f, 0.05f, 0.96f * a)
    n = pts(SP_COLLAR); fat(sb, n, iw, 0.11f, 0.08f, 0.05f, 0.96f * a)
    n = pts(SP_BLADE); fat(sb, n, iw, 0.08f, 0.08f, 0.1f, 0.96f * a)
    // Wood, iron
    n = pts(SP_HAFT); sb.fillPolygon(_gx, _gy, n, 0.66f, 0.46f, 0.26f, a)
    n = pts(SP_GRIP); sb.fillPolygon(_gx, _gy, n, 0.5f, 0.34f, 0.18f, a)
    n = pts(SP_HOLE); sb.fillPolygon(_gx, _gy, n, 0.11f, 0.08f, 0.05f, a)
    n = pts(SP_COLLAR); sb.fillPolygon(_gx, _gy, n, 0.44f, 0.46f, 0.52f, a)
    n = pts(SP_BLADE); sb.fillPolygon(_gx, _gy, n, 0.38f, 0.4f, 0.46f, a)
    // Its lit face: whichever half has turned toward the light
    val litNeg = (Math.sin(rot) * KEY_LIGHT_X - Math.cos(rot) * KEY_LIGHT_Y) > 0
    val ys = if (litNeg) 1f else -1f
    var i = 0
    while (i < 5) { val lx = SP_LIT(i * 2); val ly = SP_LIT(i * 2 + 1) * ys; _gx(i) = fx(lx, ly); _gy(i) = fy(lx, ly); i += 1 }
    sb.fillPolygon(_gx, _gy, 5, 0.68f, 0.72f, 0.8f, a)
    gLine(sb, 4.8f, -5.2f * ys, 11f, -4.8f * ys, 0.9f, 0.96f, 0.98f, 1f, 0.9f * a)
    // The clod of grave-earth stuck to it
    n = pts(SP_CLOD); fat(sb, n, 1.2f, 0.12f, 0.08f, 0.05f, a)
    sb.fillPolygon(_gx, _gy, n, 0.5f, 0.36f, 0.22f, a)
    gDot(sb, 7.6f, 2f, 1.2f, 0.8f, 0.68f, 0.54f, 0.36f, a, 5)
    // A glint off its edge
    Shafts.glint(sb, fx(14f, 0f), fy(14f, 0f), (3.4f + 1.6f * Math.sin((tick + id) * 0.7).toFloat) * k, 1f, 1f, 1f, 0.9f * a)
  }

  // The Blacksmith's hammer, its head at local +x, the haft along -x
  private val HM_HAFT = Array(-14f, -1.3f, 3.6f, -1.3f, 3.6f, 1.3f, -14f, 1.3f)
  private val HM_GRIP = Array(-14f, -1.7f, -7.4f, -1.7f, -7.4f, 1.7f, -14f, 1.7f)
  private val HM_POMMEL = Array(-15.8f, -2.2f, -13.6f, -2.2f, -13.6f, 2.2f, -15.8f, 2.2f)
  private val HM_HEAD = Array(1.4f, -8.4f, 3f, -9.4f, 9.4f, -9.4f, 11f, -8.4f, 11f, 8.4f, 9.4f, 9.4f, 3f, 9.4f, 1.4f, 8.4f)
  private val HM_SIDE = Array(1.4f, -8.4f, 3f, -9.4f, 9.4f, -9.4f, 11f, -8.4f, 11f, -4.6f, 1.4f, -4.6f)
  private val HM_HOT = Array(1.8f, 6.4f, 10.6f, 6.4f, 10.6f, 8.4f, 9.2f, 9.2f, 3.2f, 9.2f, 1.8f, 8.4f)

  /**
   * The Blacksmith's hammer: a forge hammer, its iron head lit along the face toward the light and its striking face
   * still glowing from the forge, a wooden haft wrapped in leather, tumbling end over end; sparks flying off the hot
   * face. A swing of it (his primary) sweeps a hot swoosh and a star where it lands.
   */
  private def hammer(sb: ShapeBatch, x: Float, y: Float, k: Float, rot: Float, dir: Float, tick: Int, id: Int, iw: Float,
                     ndx: Float, ndy: Float, a: Float, swing: Boolean): Unit = {
    // The swoosh behind its head, forge-orange
    Slashes.swoosh(sb, x, y, rot, 2.6f * dir, 13f * k, 6.4f * k, 1f, 12, 1.8f, FI_IR, FI_IG, FI_IB, 0.86f, 0.3f, 0.06f,
      1f, 0.62f, 0.18f, 0.85f * a, 0.34f)
    frame(x, y, rot, k)
    var n = pts(HM_HAFT); fat(sb, n, iw, 0.1f, 0.07f, 0.06f, 0.96f * a)
    n = pts(HM_POMMEL); fat(sb, n, iw, 0.1f, 0.07f, 0.06f, 0.96f * a)
    n = pts(HM_HEAD); fat(sb, n, iw, ST_IR, ST_IG, ST_IB, 0.96f * a)
    n = pts(HM_HAFT); sb.fillPolygon(_gx, _gy, n, 0.66f, 0.46f, 0.28f, a)
    n = pts(HM_GRIP); sb.fillPolygon(_gx, _gy, n, 0.34f, 0.2f, 0.14f, a)
    var w = 0
    while (w < 3) { val wx = -12.6f + w * 2.2f; gLine(sb, wx, -1.7f, wx + 1.2f, 1.7f, 0.7f, 0.56f, 0.38f, 0.26f, a); w += 1 }
    n = pts(HM_POMMEL); sb.fillPolygon(_gx, _gy, n, 0.86f, 0.66f, 0.26f, a)
    n = pts(HM_HEAD); sb.fillPolygon(_gx, _gy, n, 0.3f, 0.32f, 0.38f, a)
    // The side of its head toward the light, lit
    val litNeg = (Math.sin(rot) * KEY_LIGHT_X - Math.cos(rot) * KEY_LIGHT_Y) > 0
    val ys = if (litNeg) 1f else -1f
    var i = 0
    while (i < 6) { val lx = HM_SIDE(i * 2); val ly = HM_SIDE(i * 2 + 1) * ys; _gx(i) = fx(lx, ly); _gy(i) = fy(lx, ly); i += 1 }
    sb.fillPolygon(_gx, _gy, 6, 0.58f, 0.62f, 0.7f, a)
    gLine(sb, 3f, -8.6f * ys, 9.4f, -8.6f * ys, 1f, 0.92f, 0.94f, 1f, 0.9f * a)
    // Its striking face still hot from the forge
    val hot = 0.85f + 0.15f * Math.sin((tick + id * 3) * 0.5).toFloat
    n = pts(HM_HOT); sb.fillPolygon(_gx, _gy, n, 1f, 0.42f * hot + 0.1f, 0.08f, a)
    gLine(sb, 3f, 7.8f, 9.6f, 7.8f, 1.3f, 1f, 0.86f * hot, 0.4f, a)
    // The band round its head
    gLine(sb, 6.2f, -9.4f, 6.2f, 9.4f, 1.4f, 0.16f, 0.17f, 0.2f, a)
    // Sparks off the hot face
    val hx = fx(6f, 9.6f); val hy = fy(6f, 9.6f)
    var s = 0
    while (s < 3) {
      val t = loop(tick, 0.1, s / 3.0 + id * 0.43)
      val ang = Math.atan2(hy - y, hx - x).toFloat + hash2(id + s, tick / 9) * 0.9f
      val d = (1f + t * 9f) * k
      Shafts.glint(sb, hx + Math.cos(ang).toFloat * d, hy + Math.sin(ang).toFloat * d + t * t * 4f * k, 2.6f * k * (1f - t),
        1f, 0.74f, 0.22f, (1f - t) * a)
      s += 1
    }
    if (swing) {
      // A swing's clang where it lands, over the end of its reach
      val pk = _lifePct
      if (pk > 0.45f && pk < 0.95f) {
        val kk = Math.sin((pk - 0.45f) / 0.5f * Math.PI).toFloat
        Bites.burst(sb, x + ndx * 9f * k, y + ndy * 9f * k + 4f * k, (6f + 6f * kk) * k, 7, (tick * 0.1f).toFloat, id,
          FI_IR, FI_IG, FI_IB, 1f, 0.8f, 0.36f, 0.9f * kk * a)
      }
    }
  }

  // The Minotaur's horn: a curved band from its root (local -x) to its point, bowing toward local -y
  private final val HN_M = 7
  private val HN_W: Array[Float] = Array.tabulate(HN_M)(i => 4.4f * Math.pow(1f - i / (HN_M - 1f), 0.8).toFloat + 0.15f)
  private val HN_X: Array[Float] = Array.tabulate(HN_M)(i => -11f + 22f * i / (HN_M - 1f))
  private val HN_Y: Array[Float] = Array.tabulate(HN_M)(i => { val t = i / (HN_M - 1f); 5f - 11f * t * t })
  private val _hx = new Array[Float](2 * HN_M)
  private val _hy = new Array[Float](2 * HN_M)

  /**
   * The Minotaur's Horn Toss: his horn flung end over end, ivory darkening to its point, his gold band round its
   * root, growth rings across it, a glint at its point; dust shaken off behind it.
   */
  private def horn(sb: ShapeBatch, x: Float, y: Float, k: Float, rot: Float, dir: Float, tick: Int, id: Int, iw: Float,
                   ndx: Float, ndy: Float, a: Float): Unit = {
    // The whirl of it, faint and uninked
    Slashes.swoosh(sb, x, y, rot + 0.3f * dir, 2.2f * dir, 12f * k, 4.4f * k, 1f, 12, 0f, 0f, 0f, 0f, 0.8f, 0.68f, 0.5f,
      1f, 0.95f, 0.84f, 0.6f * a, 0.3f)
    frame(x, y, rot, k)
    val m = HN_M
    var i = 0
    while (i < m) {
      // The way it runs at this station, and across it
      val j0 = Math.max(0, i - 1); val j1 = Math.min(m - 1, i + 1)
      val dx = HN_X(j1) - HN_X(j0); val dy = HN_Y(j1) - HN_Y(j0)
      val dl = Math.sqrt(dx * dx + dy * dy).toFloat
      val nx = dy / dl; val ny = -dx / dl
      val hw = HN_W(i); val hi = hw + iw / k * 0.9f
      val ex = if (i == m - 1) 1.2f else if (i == 0) -0.6f else 0f
      _gx(i) = fx(HN_X(i) + nx * hw, HN_Y(i) + ny * hw); _gy(i) = fy(HN_X(i) + nx * hw, HN_Y(i) + ny * hw)
      _gx(2 * m - 1 - i) = fx(HN_X(i) - nx * hw, HN_Y(i) - ny * hw); _gy(2 * m - 1 - i) = fy(HN_X(i) - nx * hw, HN_Y(i) - ny * hw)
      _hx(i) = fx(HN_X(i) + nx * hi + ex, HN_Y(i) + ny * hi); _hy(i) = fy(HN_X(i) + nx * hi + ex, HN_Y(i) + ny * hi)
      _hx(2 * m - 1 - i) = fx(HN_X(i) - nx * hi + ex, HN_Y(i) - ny * hi); _hy(2 * m - 1 - i) = fy(HN_X(i) - nx * hi + ex, HN_Y(i) - ny * hi)
      i += 1
    }
    val n = 2 * m
    sb.fillRibbon(_hx, _hy, n, 0.24f, 0.16f, 0.08f, 0.96f * a)
    // Its root a round end in the ink
    val rx = fx(-11f, 5f); val ry = fy(-11f, 5f)
    sb.fillOval(rx, ry, 4.5f * k + iw, 4.5f * k + iw, 0.24f, 0.16f, 0.08f, 0.96f * a, 12)
    sb.fillOval(rx, ry, 4.5f * k, 4.5f * k, 0.8f, 0.68f, 0.5f, a, 12)
    // Lit along whichever edge has turned to the light
    val litTop = (Math.sin(rot) * KEY_LIGHT_X - Math.cos(rot) * KEY_LIGHT_Y) > 0
    if (litTop) sb.fillRibbonGradient(_gx, _gy, n, 1f, 0.97f, 0.88f, a, 0.8f, 0.68f, 0.5f, a)
    else sb.fillRibbonGradient(_gx, _gy, n, 0.8f, 0.68f, 0.5f, a, 1f, 0.97f, 0.88f, a)
    // Darker toward its point: its last stations over it
    var j = 0
    while (j < 3) {
      val src = m - 3 + j
      _ax(j) = _gx(src); _ay(j) = _gy(src)
      _ax(5 - j) = _gx(2 * m - 1 - src); _ay(5 - j) = _gy(2 * m - 1 - src)
      j += 1
    }
    sb.fillRibbonGradient(_ax, _ay, 6, 0.66f, 0.56f, 0.42f, 0.9f * a, 0.42f, 0.33f, 0.24f, 0.9f * a)
    // Growth rings near its root
    var g = 0
    while (g < 2) {
      val src = 2 + g
      sb.strokeLine(_gx(src), _gy(src), _gx(2 * m - 1 - src), _gy(2 * m - 1 - src), 0.8f * k, 0.6f, 0.5f, 0.36f, 0.9f * a)
      g += 1
    }
    // His gold band round its root
    _polyXs4(0) = _gx(0); _polyYs4(0) = _gy(0); _polyXs4(1) = mix(_gx(0), _gx(1), 0.7f); _polyYs4(1) = mix(_gy(0), _gy(1), 0.7f)
    _polyXs4(2) = mix(_gx(n - 1), _gx(n - 2), 0.7f); _polyYs4(2) = mix(_gy(n - 1), _gy(n - 2), 0.7f)
    _polyXs4(3) = _gx(n - 1); _polyYs4(3) = _gy(n - 1)
    Shafts.fillFat(sb, _polyXs4, _polyYs4, 4, iw * 0.5f, 0.24f, 0.16f, 0.08f, 0.96f * a)
    sb.fillPolygon(_polyXs4, _polyYs4, 4, 1f, 0.76f, 0.22f, a)
    sb.strokeLine(mix(_polyXs4(0), _polyXs4(1), 0.5f), mix(_polyYs4(0), _polyYs4(1), 0.5f),
      mix(_polyXs4(3), _polyXs4(2), 0.5f), mix(_polyYs4(3), _polyYs4(2), 0.5f), 0.9f * k, 1f, 0.96f, 0.66f, 0.9f * a)
    // A glint at its point
    Shafts.glint(sb, fx(9.6f, -5.2f), fy(9.6f, -5.2f), (3f + 1.2f * Math.sin((tick + id) * 0.6).toFloat) * k, 1f, 1f, 0.94f, 0.85f * a)
    // Dust shaken off behind
    val t = loop(tick, 0.06, id * 0.31)
    val dx0 = x - ndx * (10f + t * 10f) * k; val dy0 = y - ndy * (10f + t * 10f) * k + t * 4f * k
    puff(sb, dx0, dy0, (1.8f + 2.4f * t) * k, id, 0.3f, 0.24f, 0.16f, 0.94f, 0.88f, 0.76f, 0.8f, 0.72f, 0.58f, (1f - t) * 0.85f * a)
  }
}
