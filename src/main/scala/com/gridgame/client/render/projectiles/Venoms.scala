package com.gridgame.client.render.projectiles

import com.gridgame.common.model.Projectile
import com.gridgame.client.gl.ShapeBatch
import ProjectileKit._
import Glyphs._

/**
 * Poison, drawn as whoever spat or brewed it: the Plague Doctor's glob of pus in a cloud of flies, and
 * his miasma rolling along as a skull of fog; the Serpent's venom striking as a cobra of itself, its
 * hood spread; the Hydra's three heads' spit braided together, one of its heads lunging, and the swamp
 * gas it breathes out; the Chimera's venom with the lion's fire coiled round it; Medusa's ouroboros,
 * turning to stone at its tail. They were one green blob five times over, a toxic orb, and two green
 * rings; since the sprite quality pass (2026-12-09) each is inked as one silhouette and glossy (a fan
 * shaded from the light, a hard shine), with no soft glow under it: render/projectiles/CLAUDE.md,
 * *Venom and the beasts*.
 */
private[render] object Venoms {

  // ── What they are drawn with: inks and glosses filled, not stroked ──
  private val _ix = new Array[Float](48)
  private val _iy = new Array[Float](48)

  /** The ink of the outline in _gx/_gy (n points, star-shaped about (cx, cy)): pushed out from (cx, cy) by
    * half of `w` and fanned behind what is filled over it (n + 1 vertices, where a stroke round it is 2n). */
  private[projectiles] def inkFan(sb: ShapeBatch, cx: Float, cy: Float, n: Int, w: Float,
                                  ir: Float, ig: Float, ib: Float, a: Float): Unit = {
    val hw = w * 0.5f
    var i = 0
    while (i < n) {
      val ox = _gx(i) - cx; val oy = _gy(i) - cy
      val k = hw / Math.max(1e-3f, Math.sqrt(ox * ox + oy * oy).toFloat)
      _ix(i) = _gx(i) + ox * k; _iy(i) = _gy(i) + oy * k
      i += 1
    }
    sb.fillFan(cx, cy, _ix, _iy, n, ir, ig, ib, a)
  }

  /** The outline in _gx/_gy (star-shaped about (cx, cy), about `rx` by `ry`) filled glossy in one layer: `lit`
    * toward the light, `body` `inner` of the way out, `rim` at its edge. */
  private[projectiles] def gloss(sb: ShapeBatch, cx: Float, cy: Float, n: Int, rx: Float, ry: Float, inner: Float,
                                 lr: Float, lg: Float, lb: Float, br: Float, bg: Float, bb: Float,
                                 rr: Float, rg: Float, rb: Float, a: Float): Unit =
    sb.fillFanShaded(cx + KEY_LIGHT_X * rx * 0.34f, cy + KEY_LIGHT_Y * ry * 0.34f, _gx, _gy, n, inner,
      lr, lg, lb, a, br, bg, bb, a, rr, rg, rb, a)

  /** A hard white shine on something glossy about (cx, cy), up toward the light: a bean and a dot. */
  private[projectiles] def shine(sb: ShapeBatch, cx: Float, cy: Float, rx: Float, ry: Float, a: Float): Unit = {
    sb.fillOval(cx + KEY_LIGHT_X * rx * 0.42f, cy + KEY_LIGHT_Y * ry * 0.48f, rx * 0.27f, ry * 0.16f, 1f, 1f, 1f, 0.92f * a, 7)
    sb.fillOval(cx + KEY_LIGHT_X * rx * 0.02f, cy + KEY_LIGHT_Y * ry * 0.74f, rx * 0.08f, ry * 0.07f, 1f, 1f, 1f, 0.8f * a, 5)
  }

  /** A drop of it, inked, a little taller than wide. */
  @inline private[projectiles] def drop(sb: ShapeBatch, x: Float, y: Float, r: Float, ir: Float, ig: Float, ib: Float,
                                        cr: Float, cg: Float, cb: Float, a: Float): Unit = {
    sb.fillOval(x, y, r + 0.9f, r * 1.25f + 0.9f, ir, ig, ib, 0.9f * a, 6)
    sb.fillOval(x, y, r, r * 1.25f, cr, cg, cb, a, 6)
  }

  /** A drip hanging off (x, y), stretched `len` down, its bead at its foot: inked. */
  private def drip(sb: ShapeBatch, x: Float, y: Float, len: Float, w: Float, ir: Float, ig: Float, ib: Float,
                   cr: Float, cg: Float, cb: Float, a: Float): Unit = {
    _pvX(0) = x; _pvY(0) = y; _pvX(1) = x; _pvY(1) = y + len
    sb.strokePolylineTapered(_pvX, _pvY, 2, w + 1.8f, w * 0.45f + 1.8f, ir, ig, ib, a, a)
    sb.fillOval(x, y + len, w * 0.78f + 0.9f, w * 0.92f + 0.9f, ir, ig, ib, a, 7)
    sb.strokePolylineTapered(_pvX, _pvY, 2, w, w * 0.45f, cr, cg, cb, a, a)
    sb.fillOval(x, y + len, w * 0.78f, w * 0.92f, cr, cg, cb, a, 7)
  }

  /**
   * A glossy gob of it as one teardrop, its round head (`r` across) on (x, y) and its tail `len` back along
   * (-ndx, -ndy), wobbling: inked (`inkW`), shaded across from the side toward the light (`lit`) to the side
   * away (`deep`), a lit lump in it toward the light, and a hard shine.
   */
  private def gob(sb: ShapeBatch, x: Float, y: Float, r: Float, ndx: Float, ndy: Float, len: Float, wave: Float,
                  phase: Double, inkW: Float, ir: Float, ig: Float, ib: Float, dr: Float, dg: Float, db: Float,
                  br: Float, bg: Float, bb: Float, lr: Float, lg: Float, lb: Float, a: Float, fine: Boolean = true): Unit = {
    var n = teardropPts(x, y, r + inkW * 0.5f, -ndx, -ndy, len + inkW * 0.7f, len, 0f, wave, phase, fine)
    sb.fillRibbon(_gx, _gy, n, ir, ig, ib, a)
    n = teardropPts(x, y, r, -ndx, -ndy, len, len, 0f, wave, phase, fine)
    // The first run is the side across (ndy, -ndx) from the tail: lit if that faces the light
    if (ndy * KEY_LIGHT_X - ndx * KEY_LIGHT_Y > 0f) sb.fillRibbonGradient(_gx, _gy, n, br, bg, bb, a, dr, dg, db, a)
    else sb.fillRibbonGradient(_gx, _gy, n, dr, dg, db, a, br, bg, bb, a)
    if (fine) {
      n = teardropPts(x + KEY_LIGHT_X * r * 0.26f, y + KEY_LIGHT_Y * r * 0.26f, r * 0.56f, -ndx, -ndy, len * 0.45f, len,
        0f, wave * 0.5f, phase, false)
      sb.fillRibbon(_gx, _gy, n, lr, lg, lb, 0.9f * a)
    }
    shine(sb, x, y, r, r, a)
  }

  // ── The Plague Doctor ──
  // His pus: ink, deep, body, lit
  private final val PL_IR = 0.13f; private final val PL_IG = 0.14f; private final val PL_IB = 0.02f
  private final val PL_DR = 0.46f; private final val PL_DG = 0.5f; private final val PL_DB = 0.08f
  private final val PL_BR = 0.74f; private final val PL_BG = 0.78f; private final val PL_BB = 0.2f
  private final val PL_LR = 0.94f; private final val PL_LG = 0.96f; private final val PL_LB = 0.56f

  /** A fly at (x, y): two pale wings up off a black body, beating with the frame. */
  private def fly(sb: ShapeBatch, x: Float, y: Float, s: Float, beat: Boolean, a: Float): Unit = {
    val wy = if (beat) -1.4f * s else -0.55f * s
    val wx = if (beat) 1f * s else 1.2f * s
    sb.fillOval(x - wx, y + wy, 1.05f * s, 0.7f * s, 0.86f, 0.94f, 1f, 0.78f * a, 5)
    sb.fillOval(x + wx, y + wy, 1.05f * s, 0.7f * s, 0.86f, 0.94f, 1f, 0.78f * a, 5)
    sb.fillOval(x, y, 1.15f * s, 0.95f * s, 0.06f, 0.06f, 0.05f, a, 6)
  }

  /** Where fly `f` of a glob is this frame, into (_flyX, _flyY), and whether it is in front of the glob. */
  private var _flyX = 0f; private var _flyY = 0f
  private def flyAt(f: Int, id: Int, tick: Int, phase: Double, sx: Float, sy: Float, ndx: Float, ndy: Float,
                    ds: Float): Boolean = {
    val behind = f >= 4
    val orbit = phase * (0.9 + 0.35 * hash01(id + 21, f)) * (if ((f & 1) == 0) 1 else -1) + f * 2.1
    val rr = (if (behind) 9f else 17f + 6f * hash01(id + 13, f)) * ds
    val back = if (behind) (16f + 12f * hash01(id + 17, f)) * ds else 0f
    val jx = hash2(id + f * 7, tick / 2) * 1.6f * ds; val jy = hash2(id + f * 7 + 3, tick / 2) * 1.2f * ds
    _flyX = sx - ndx * back + Math.cos(orbit).toFloat * rr + jx
    _flyY = sy - ndy * back + Math.sin(orbit).toFloat * rr * 0.6f + jy - 3f * ds
    !behind && Math.sin(orbit) > 0
  }

  /**
   * The Plague Doctor's plague bolt: a glob of pus, glossy and wobbling, drawn out behind as it flies,
   * blotched, a bubble swelling and bursting on it, drips stretching off its belly and falling, flies
   * buzzing round it and after it, and the stink rising off it in inked wavy lines.
   */
  private[projectiles] def drawFlyBlownGlob(proj: Projectile, sx: Float, sy: Float, sb: ShapeBatch, tick: Int): Unit = {
    val phase = (tick + proj.id * 37) * 0.35
    computeAllDynamics(proj, 0.7f, 0.78f, 0.25f, phase)
    val a = dynAlpha
    val ds = Math.min(dynScale, 1.3f)
    screenDir(proj)
    val ndx = _sdx; val ndy = _sdy
    val px = -ndy; val py = ndx
    val id = proj.id
    val R = 12.5f * ds

    // The stink rising off it: three wavy lines, inked
    var l = 0
    while (l < 3) {
      val t = loop(tick, 0.03, l / 3.0 + id * 0.11)
      val bx = sx - ndx * (R * 0.5f + t * 16f * ds) + px * (l - 1) * 7f * ds
      val by = sy - ndy * (R * 0.5f + t * 16f * ds) - R * 0.75f - t * 12f * ds
      var pass = 0
      while (pass < 2) {
        var i = 0
        while (i < 5) {
          val u = i / 4f
          _pvX(i) = bx + Math.sin(phase * 1.4 + u * 6.0 + l).toFloat * 2.6f * ds
          _pvY(i) = by - u * 12f * ds
          _pvW(i) = (2.6f * (1f - u) + 0.9f) * ds + (if (pass == 0) 1.8f else 0f)
          _pvA(i) = (1f - u * 0.55f) * (1f - t) * a
          i += 1
        }
        if (pass == 0) sb.strokePolylineVar(_pvX, _pvY, _pvW, _pvA, 5, 0.2f, 0.24f, 0.04f)
        else sb.strokePolylineVar(_pvX, _pvY, _pvW, _pvA, 5, 0.72f, 0.82f, 0.24f)
        pass += 1
      }
      l += 1
    }
    // Flies behind it, then the glob, then the flies in front of it
    val ap = (tick + id) & 1
    val fs = 1.75f * ds
    var f = 0
    while (f < 6) {
      if (!flyAt(f, id, tick, phase, sx, sy, ndx, ndy, ds)) fly(sb, _flyX, _flyY, fs, ((ap + f) & 1) == 0, a)
      f += 1
    }
    // Drips stretching off its belly and falling behind it
    var d = 0
    while (d < 2) {
      val t = loop(tick, 0.032, d * 0.5 + id * 0.31)
      val ox = sx - ndx * R * (0.25f + 0.45f * d) + px * (d * 2 - 1) * R * 0.22f
      val oy = sy + R * 0.72f - ndy * R * 0.3f * d
      if (t < 0.72f) drip(sb, ox, oy, (2f + t / 0.72f * 6f) * ds, 3f * ds, PL_IR, PL_IG, PL_IB, PL_DR, PL_DG, PL_DB, a)
      else {
        val u = (t - 0.72f) / 0.28f
        drop(sb, ox - ndx * u * 14f * ds, oy + (8f + u * u * 16f) * ds, 2.2f * ds, PL_IR, PL_IG, PL_IB, PL_DR, PL_DG, PL_DB,
          (1f - u) * a)
      }
      d += 1
    }
    // The glob: one lumpy shape drawn out behind, wobbling, inked and glossy
    val wob = Math.sin(phase * 1.5).toFloat
    val gx0 = sx - ndx * R * 0.3f; val gy0 = sy - ndy * R * 0.3f
    val n = lumpPts(gx0, gy0, R * (1.3f + 0.06f * wob), R * (0.98f - 0.05f * wob), 16, Math.atan2(ndy, ndx).toFloat,
      id + 3, 0.09f, 0.9f, phase * 1.7)
    inkFan(sb, gx0, gy0, n, 2.8f, PL_IR, PL_IG, PL_IB, 0.95f * a)
    gloss(sb, gx0, gy0, n, R * 1.2f, R, 0.5f, PL_LR, PL_LG, PL_LB, PL_BR, PL_BG, PL_BB, PL_DR, PL_DG, PL_DB, a)
    shine(sb, gx0, gy0, R * 1.05f, R, a)
    // Blotches on its far side
    sb.fillOval(sx - ndx * R * 0.55f + px * R * 0.3f, sy - ndy * R * 0.55f + py * R * 0.3f + R * 0.15f, R * 0.2f, R * 0.15f,
      0.44f, 0.5f, 0.1f, 0.9f * a, 6)
    sb.fillOval(sx + R * 0.38f, sy + R * 0.34f, R * 0.17f, R * 0.13f, 0.44f, 0.5f, 0.1f, 0.85f * a, 6)
    // A bubble swelling on it and bursting
    val bt = loop(tick, 0.03, id * 0.19)
    val bx = sx + R * 0.42f; val by = sy - R * 0.36f
    if (bt < 0.85f) {
      val bs = R * 0.27f * Math.min(1f, bt * 2.2f)
      sb.fillOval(bx, by, bs + 1.2f, bs + 1.2f, PL_IR, PL_IG, PL_IB, 0.85f * a, 8)
      sb.fillOval(bx, by, bs, bs, 0.9f, 0.94f, 0.46f, a, 8)
      sb.fillOval(bx - bs * 0.32f, by - bs * 0.35f, bs * 0.3f, bs * 0.24f, 1f, 1f, 1f, 0.95f * a, 5)
    } else {
      val pt = (bt - 0.85f) / 0.15f
      sb.strokeOval(bx, by, R * (0.27f + pt * 0.3f), R * (0.27f + pt * 0.3f), 1.6f * (1f - pt), 0.86f, 0.92f, 0.4f, (1f - pt) * a, 8)
    }
    f = 0
    while (f < 6) {
      if (flyAt(f, id, tick, phase, sx, sy, ndx, ndy, ds)) fly(sb, _flyX, _flyY, fs, ((ap + f) & 1) == 0, a)
      f += 1
    }
  }

  // The skull of fog: the union of its cranium, its cheeks and the puffs of fog on its crown, about (0, -1),
  // worked out once as a radius on each of 24 rays; its belly cut flat where its teeth are
  private final val SKULL_N = 24
  private val SKULL_R: Array[Float] = puffRadii(Array(0f, -1.6f, 9.4f, -5.8f, 2.4f, 5.6f, 5.8f, 2.4f, 5.6f,
    -6.4f, -7.2f, 4.6f, 6.6f, -7.0f, 4.4f, 0.4f, -10.4f, 4.8f, 0f, 3.6f, 6.4f), SKULL_N, 7.6f, 0f, -1f)

  /**
   * A radius on each of `n` rays from (ox, oy) out to the far edge of the union of the circles in `puffs`
   * (x, y, r triples), cut off below at y = `belly` (the ray's own y): made once, for a cloud or a skull of
   * fog drawn as one inked shape.
   */
  private[projectiles] def puffRadii(puffs: Array[Float], n: Int, belly: Float, ox: Float, oy: Float): Array[Float] =
    Array.tabulate(n) { i =>
      val th = i * 2 * Math.PI / n
      val dx = Math.cos(th); val dy = Math.sin(th)
      var best = 0.0
      var p = 0
      while (p < puffs.length) {
        val cx = puffs(p) - ox; val cy = puffs(p + 1) - oy; val rr = puffs(p + 2)
        val b = dx * cx + dy * cy; val c = cx * cx + cy * cy - rr * rr
        val disc = b * b - c
        if (disc >= 0) best = Math.max(best, b + Math.sqrt(disc))
        p += 3
      }
      val lim = belly - oy
      if (dy > 1e-3 && best * dy > lim) best = lim / dy
      best.toFloat
    }

  // The miasma's fog: ink, rim, body, lit
  private final val MI_IR = 0.1f; private final val MI_IG = 0.15f; private final val MI_IB = 0.03f

  /**
   * The Plague Doctor's miasma: a skull of sickly fog rolling along, one inked shape churning at its edge,
   * lit on its crown, its sockets dark and glowing green, its jaw working under its teeth, and fog curling
   * off it behind.
   */
  private[projectiles] def drawMiasmaSkull(proj: Projectile, sx: Float, sy: Float, sb: ShapeBatch, tick: Int): Unit = {
    val phase = (tick + proj.id * 41) * 0.35
    computeAllDynamics(proj, 0.55f, 0.7f, 0.25f, phase)
    val a = dynAlpha
    val ds = Math.min(dynScale, 1.3f)
    screenDir(proj)
    val ndx = _sdx; val ndy = _sdy
    val px = -ndy; val py = ndx
    val k = 1.3f * ds
    val cx = sx; val cy = sy - 6f * ds + Math.sin(phase * 0.5).toFloat * 1.5f * ds

    // Fog curling off it behind, a wisp each side and one down the middle
    var w = 0
    while (w < 3) {
      val n = 6
      trailPts(cx - ndx * 6f * k + px * (w - 1) * 7f * ds, cy - ndy * 6f * k + py * (w - 1) * 7f * ds + 3f * ds, ndx, ndy,
        (30f + 8f * hash01(proj.id, w)) * ds, n, 4.5f * ds, 1.1f, phase * 1.2 + w * 1.9, 9f * ds, 2.4f * ds, 0.9f * a,
        -5f * ds)
      trailLayer(n, 1f, 2.4f, 0.85f)
      sb.strokePolylineVar(_pvX, _pvY, _pvW, _pvA, n, MI_IR, MI_IG, MI_IB)
      trailLayer(n, 1f, 0f, 1f)
      sb.strokePolylineVar(_pvX, _pvY, _pvW, _pvA, n, 0.5f, 0.62f, 0.2f)
      w += 1
    }
    frame(cx, cy, Math.sin(phase * 0.35).toFloat * 0.08f, k)
    val jaw = Math.abs(Math.sin(phase * 0.7).toFloat) * 2.2f
    // The jaw, under the skull and working
    var n = lumpPts(fx(0f, 9.4f + jaw), fy(0f, 9.4f + jaw), 6.4f * k, 3.4f * k, 12, 0f, proj.id + 7, 0.08f, 0.6f, phase * 1.3)
    val jx = fx(0f, 9.4f + jaw); val jy = fy(0f, 9.4f + jaw)
    inkFan(sb, jx, jy, n, 2.6f, MI_IR, MI_IG, MI_IB, 0.95f * a)
    gloss(sb, jx, jy, n, 6.4f * k, 3.4f * k, 0.55f, 0.8f, 0.88f, 0.44f, 0.56f, 0.68f, 0.22f, 0.36f, 0.46f, 0.12f, a)
    // The skull: one shape, churning at its edge
    val ocx = fx(0f, -1f); val ocy = fy(0f, -1f)
    var i = 0
    while (i < SKULL_N) {
      val r = SKULL_R(i) * (1f + 0.055f * Math.sin(phase * 1.2 + i * 1.9).toFloat)
      val lx = unitC(SKULL_N, i) * r; val ly = -1f + unitS(SKULL_N, i) * r
      _gx(i) = fx(lx, ly); _gy(i) = fy(lx, ly)
      i += 1
    }
    inkFan(sb, ocx, ocy, SKULL_N, 2.8f, MI_IR, MI_IG, MI_IB, 0.95f * a)
    gloss(sb, ocx, ocy, SKULL_N, 11f * k, 11f * k, 0.5f, 0.86f, 0.94f, 0.5f, 0.58f, 0.72f, 0.24f, 0.34f, 0.46f, 0.12f, a)
    // The mouth: dark between the two, upper teeth hanging into it and lower ones standing up
    n = ovalPts(0f, 7.4f + jaw * 0.5f, 6.2f, 1f + jaw * 0.55f, 0f, 10)
    sb.fillPolygon(_gx, _gy, n, 0.08f, 0.1f, 0.02f, 0.95f * a)
    var t = 0
    while (t < 4) {
      val tx = -3.6f + t * 2.4f
      gLine(sb, tx, 6.4f, tx, 7.8f, 1.5f, 0.92f, 0.95f, 0.7f, a)
      t += 1
    }
    t = 0
    while (t < 3) {
      val tx = -2.4f + t * 2.4f
      gLine(sb, tx, 8.4f + jaw, tx, 7.4f + jaw * 0.8f, 1.4f, 0.84f, 0.9f, 0.6f, a)
      t += 1
    }
    // Its sockets, dark and uneven, glowing green; its nose
    var e = -1
    while (e <= 1) {
      val big = if (e < 0) 1.1f else 0.95f
      n = ovalPts(e * 4.7f, -1.4f, 3.3f * big, 3.9f * big, e * 0.22f, 12)
      sb.fillPolygon(_gx, _gy, n, 0.07f, 0.09f, 0.02f, a)
      sb.fillOvalSoft(fx(e * 4.7f, -1f), fy(e * 4.7f, -1f), 3.2f * k * big, 3.2f * k * big, 0.55f, 1f, 0.3f, 0.8f * a, 0f, 10)
      gDot(sb, e * 4.7f, -1f, 1.25f, 1.45f, 0.86f, 1f, 0.6f, a, 7)
      e += 2
    }
    _gx(0) = fx(-1.5f, 2.6f); _gy(0) = fy(-1.5f, 2.6f)
    _gx(1) = fx(1.5f, 2.6f); _gy(1) = fy(1.5f, 2.6f)
    _gx(2) = fx(0f, 4.8f); _gy(2) = fy(0f, 4.8f)
    sb.fillPolygon(_gx, _gy, 3, 0.07f, 0.09f, 0.02f, a)
  }

  // ── The Serpent ──
  private final val SNAKE_N = 9
  private val _snX = new Array[Float](SNAKE_N)
  private val _snY = new Array[Float](SNAKE_N)
  private val _snW = new Array[Float](SNAKE_N)
  private val SNAKE_HEAD = Array(-3.4f, -3.4f, 1.6f, -4.4f, 6f, -2.8f, 7.6f, 0f, 6f, 2.8f, 1.6f, 4.4f, -3.4f, 3.4f)
  // The Serpent's greens and his yellow belly (his sprite's)
  private final val SN_IR = 0.03f; private final val SN_IG = 0.15f; private final val SN_IB = 0.04f
  private final val SN_R = 0.27f; private final val SN_G = 0.64f; private final val SN_B = 0.2f

  /**
   * The Serpent's venom bolt: a cobra of his own venom, striking — its hood spread behind its head with
   * a dark band bent round its back, its body glossy and swimming back in an S, banded, its yellow belly down one
   * side, its eyes yellow and glaring, its red tongue flicking, venom dripping off its fangs behind it.
   */
  private[projectiles] def drawVenomSnake(proj: Projectile, sx: Float, sy: Float, sb: ShapeBatch, tick: Int): Unit = {
    val phase = (tick + proj.id * 29) * 0.35
    computeAllDynamics(proj, 0.35f, 0.85f, 0.3f, phase)
    val a = dynAlpha
    val ds = Math.min(dynScale, 1.3f)
    screenDir(proj)
    val ndx = _sdx; val ndy = _sdy
    val px = -ndy; val py = ndx
    val k = 1.3f * ds
    val hx = sx - ndx * 7f * k; val hy = sy - ndy * 7f * k
    val L = 50f * ds

    // Venom dripping off its fangs, falling behind
    var d = 0
    while (d < 2) {
      val t = loop(tick, 0.05, d / 2.0 + proj.id * 0.27)
      val dx0 = sx - ndx * (4f + t * 22f) * ds + px * (d * 2 - 1) * 2.4f * ds
      val dy0 = sy - ndy * (4f + t * 22f) * ds + t * t * 12f * ds + 3f * ds
      drop(sb, dx0, dy0, (2.3f - t) * ds, SN_IR, SN_IG, SN_IB, 0.62f, 1f, 0.34f, (1f - t) * a)
      d += 1
    }
    // Its body, swimming back from the hood in an S
    var i = 0
    while (i < SNAKE_N) {
      val t = i.toFloat / (SNAKE_N - 1)
      val sw = Math.sin(phase * 1.6 - t * 7.5).toFloat * 6.5f * ds * Math.min(1f, t * 2.2f)
      _snX(i) = hx - ndx * (6.4f * k + L * t) + px * sw
      _snY(i) = hy - ndy * (6.4f * k + L * t) + py * sw
      _snW(i) = (6.6f + 2.6f * Math.sin(Math.PI * Math.min(1f, t * 1.4f)).toFloat) * ds * (1f - t * t * 0.86f)
      i += 1
    }
    i = 0
    while (i < SNAKE_N) { _pvW(i) = _snW(i) + 2.8f; _pvA(i) = 0.95f * a; i += 1 }
    sb.strokePolylineVar(_snX, _snY, _pvW, _pvA, SNAKE_N, SN_IR, SN_IG, SN_IB)
    i = 0
    while (i < SNAKE_N) { _pvW(i) = _snW(i); _pvA(i) = a; i += 1 }
    sb.strokePolylineVar(_snX, _snY, _pvW, _pvA, SNAKE_N, SN_R, SN_G, SN_B)
    // Its yellow belly down the side away from the light, a lit ridge down its back toward it
    var pass = 0
    while (pass < 2) {
      i = 0
      while (i < SNAKE_N) {
        val j = Math.max(0, i - 1); val m = Math.min(SNAKE_N - 1, i + 1)
        val ex = _snX(m) - _snX(j); val ey = _snY(m) - _snY(j)
        val el = Math.max(1e-3f, Math.sqrt(ex * ex + ey * ey).toFloat)
        val nx = -ey / el; val ny = ex / el
        val toLight = if (nx * KEY_LIGHT_X + ny * KEY_LIGHT_Y >= 0f) 1f else -1f
        val off = if (pass == 0) -0.27f else 0.22f
        _pvX(i) = _snX(i) + nx * toLight * _snW(i) * off; _pvY(i) = _snY(i) + ny * toLight * _snW(i) * off
        _pvW(i) = _snW(i) * (if (pass == 0) 0.4f else 0.26f); _pvA(i) = a
        i += 1
      }
      if (pass == 0) sb.strokePolylineVar(_pvX, _pvY, _pvW, _pvA, SNAKE_N, 0.98f, 0.88f, 0.38f)
      else sb.strokePolylineVar(_pvX, _pvY, _pvW, _pvA, SNAKE_N, 0.58f, 0.9f, 0.42f)
      pass += 1
    }
    // Dark chevrons across its back
    i = 2
    while (i < SNAKE_N - 1) {
      val ex = _snX(i + 1) - _snX(i - 1); val ey = _snY(i + 1) - _snY(i - 1)
      val el = Math.max(1e-3f, Math.sqrt(ex * ex + ey * ey).toFloat)
      val ux = ex / el; val uy = ey / el
      val w = _snW(i) * 0.4f
      sb.strokeLine(_snX(i) - uy * w + ux * w * 0.5f, _snY(i) + ux * w + uy * w * 0.5f, _snX(i), _snY(i), 1.6f * ds, 0.1f, 0.34f, 0.08f, 0.9f * a)
      sb.strokeLine(_snX(i), _snY(i), _snX(i) + uy * w + ux * w * 0.5f, _snY(i) - ux * w + uy * w * 0.5f, 1.6f * ds, 0.1f, 0.34f, 0.08f, 0.9f * a)
      i += 2
    }
    // The hood
    headingFrame(hx, hy, ndx, ndy, k)
    val hood = 1f + 0.05f * Math.sin(phase * 1.1).toFloat
    // spread wide behind its head, a round shield
    var n = ovalPts(-5.6f, 0f, 5.2f, 10f * hood, 0f, 10)
    val hcx = fx(-5.6f, 0f); val hcy = fy(-5.6f, 0f)
    inkFan(sb, hcx, hcy, n, 2.6f, SN_IR, SN_IG, SN_IB, 0.95f * a)
    gloss(sb, hcx, hcy, n, 9f * k, 9f * k, 0.6f, 0.56f, 0.9f, 0.4f, SN_R, SN_G, SN_B, 0.14f, 0.4f, 0.1f, a)
    // the mark on its back: a dark band bent round the hood, pale yellow inside it
    _pvX(0) = fx(-4.4f, -6.6f); _pvY(0) = fy(-4.4f, -6.6f)
    _pvX(1) = fx(-8.2f, 0f); _pvY(1) = fy(-8.2f, 0f)
    _pvX(2) = fx(-4.4f, 6.6f); _pvY(2) = fy(-4.4f, 6.6f)
    sb.strokePolyline(_pvX, _pvY, 3, 1.8f * k, 0.1f, 0.3f, 0.07f, a)
    // Its red tongue flicking out of its head
    val flick = loop(tick, 0.06, proj.id * 0.13)
    if (flick < 0.4f) {
      val tl = 3.4f * Math.sin(flick / 0.4f * Math.PI).toFloat
      gLine(sb, 7.2f, 0f, 7.8f + tl, 0f, 0.9f, 0.9f, 0.12f, 0.18f, a)
      _pvX(0) = fx(9f + tl, -1.1f); _pvY(0) = fy(9f + tl, -1.1f)
      _pvX(1) = fx(7.8f + tl, 0f); _pvY(1) = fy(7.8f + tl, 0f)
      _pvX(2) = fx(9f + tl, 1.1f); _pvY(2) = fy(9f + tl, 1.1f)
      sb.strokePolyline(_pvX, _pvY, 3, 0.7f * k, 0.9f, 0.12f, 0.18f, a)
    }
    // Its head: inked behind, glossy, fangs, eyes glaring under their brows
    n = pts(SNAKE_HEAD)
    Shafts.fillFat(sb, _gx, _gy, n, 1.3f, SN_IR, SN_IG, SN_IB, 0.95f * a)
    gloss(sb, fx(1.6f, 0f), fy(1.6f, 0f), n, 5f * k, 5f * k, 0.55f, 0.6f, 0.92f, 0.44f, 0.32f, 0.7f, 0.24f, 0.18f, 0.48f, 0.12f, a)
    var side = -1f
    while (side <= 1f) {
      _gx(0) = fx(5.6f, side * 1.5f); _gy(0) = fy(5.6f, side * 1.5f)
      _gx(1) = fx(7.8f, side * 1.9f); _gy(1) = fy(7.8f, side * 1.9f)
      _gx(2) = fx(5.8f, side * 2.5f); _gy(2) = fy(5.8f, side * 2.5f)
      sb.fillPolygon(_gx, _gy, 3, 0.98f, 0.98f, 0.92f, a)
      gDot(sb, 2.2f, side * 2.9f, 1.55f, 1.55f, 1f, 0.84f, 0.18f, a, 7)
      gLine(sb, 2.4f, side * 2.9f - 1f, 2.4f, side * 2.9f + 1f, 0.6f, 0.05f, 0.05f, 0.02f, a)
      gLine(sb, 0.6f, side * 4.4f, 4.2f, side * 2.2f, 1.1f, SN_IR, SN_IG, SN_IB, a)
      side += 2f
    }
  }

  // ── The Hydra ──
  private final val BRAID_N = 7
  // Its venom: ink, deep, body, lit
  private final val HV_IR = 0.04f; private final val HV_IG = 0.2f; private final val HV_IB = 0.12f
  private final val HV_DR = 0.2f; private final val HV_DG = 0.56f; private final val HV_DB = 0.26f
  private final val HV_BR = 0.52f; private final val HV_BG = 0.9f; private final val HV_BB = 0.34f
  private final val HV_LR = 0.84f; private final val HV_LG = 1f; private final val HV_LB = 0.58f

  /**
   * The Hydra's venom bolt: its three heads' spit flying as one — three glossy drops of venom wheeling round
   * each other, the paths they have flown braided behind them, the far ones darker.
   */
  private[projectiles] def drawVenomBraid(proj: Projectile, sx: Float, sy: Float, sb: ShapeBatch, tick: Int): Unit = {
    val phase = (tick + proj.id * 31) * 0.35
    computeAllDynamics(proj, 0.65f, 0.95f, 0.3f, phase)
    val a = dynAlpha
    val ds = Math.min(dynScale, 1.3f)
    screenDir(proj)
    val ndx = _sdx; val ndy = _sdy
    val px = -ndy; val py = ndx
    val rad = 8.4f * ds
    val spin = phase * 1.5

    // Each drop's braid: where it has been, wheeling back along the path, inked
    var j = 0
    while (j < 3) {
      var pass = 0
      while (pass < 2) {
        var i = 0
        while (i < BRAID_N) {
          val t = i.toFloat / (BRAID_N - 1)
          val ang = spin + j * (2 * Math.PI / 3) - t * 3.4
          val s = Math.sin(ang).toFloat
          val c = Math.cos(ang).toFloat * rad * (1f - 0.3f * t)
          _pvX(i) = sx - ndx * (5f * ds + t * 44f * ds) + px * c
          _pvY(i) = sy - ndy * (5f * ds + t * 44f * ds) + py * c + s * rad * 0.35f
          _pvW(i) = 4.4f * ds * (1f - 0.75f * t) + (if (pass == 0) 2.2f else 0f)
          _pvA(i) = (0.55f + 0.45f * Math.max(0f, s)) * a * (1f - t)
          i += 1
        }
        if (pass == 0) sb.strokePolylineVar(_pvX, _pvY, _pvW, _pvA, BRAID_N, HV_IR, HV_IG, HV_IB)
        else sb.strokePolylineVar(_pvX, _pvY, _pvW, _pvA, BRAID_N, HV_BR, HV_BG, HV_BB)
        pass += 1
      }
      j += 1
    }
    // The three drops, the far ones first and darker
    var order = 0
    while (order < 2) {
      j = 0
      while (j < 3) {
        val ang = spin + j * (2 * Math.PI / 3)
        val s = Math.sin(ang).toFloat
        if ((s >= 0f) == (order == 1)) {
          val gx = sx + px * Math.cos(ang).toFloat * rad; val gy = sy + py * Math.cos(ang).toFloat * rad + s * rad * 0.35f
          val gr = (5.6f + 0.9f * s) * ds
          val dk = 0.78f + 0.22f * Math.max(0f, s)
          gob(sb, gx, gy, gr, ndx, ndy, gr * 0.85f, 0.4f * ds, phase + j * 2.0, 2.2f, HV_IR, HV_IG, HV_IB,
            HV_DR * dk, HV_DG * dk, HV_DB * dk, HV_BR * dk, HV_BG * dk, HV_BB * dk, HV_LR, HV_LG, HV_LB, a, fine = false)
          // two slit eyes near its front: a head of the Hydra's, of venom
          var e = -1f
          while (e <= 1f) {
            val ex = gx + ndx * gr * 0.3f + px * e * gr * 0.42f; val ey = gy + ndy * gr * 0.3f + py * e * gr * 0.42f
            sb.fillOval(ex, ey, gr * 0.21f, gr * 0.25f, 0.98f, 0.84f, 0.2f, a, 5)
            sb.strokeLine(ex, ey - gr * 0.19f, ex, ey + gr * 0.19f, gr * 0.12f, 0.04f, 0.1f, 0.04f, a)
            e += 2f
          }
        }
        j += 1
      }
      order += 1
    }
  }

  private val HY_SKULL_X = -1.6f; private val HY_SKULL_Y = -1.4f
  private val _upJaw = new Array[Float](10)
  private val _loJaw = new Array[Float](10)
  private val _gape = new Array[Float](8)
  private val HY_HORN1 = Array(-4.8f, -4.6f, -1.6f, -5.8f, -11.6f, -10.8f)
  private val HY_HORN2 = Array(-6.4f, -2.2f, -3.6f, -3.8f, -13f, -5.4f)
  // The Hydra's own: ink, teal, its cream belly, its purple horns (its sprite's)
  private final val HY_IR = 0.03f; private final val HY_IG = 0.13f; private final val HY_IB = 0.12f
  private final val HY_R = 0.2f; private final val HY_G = 0.56f; private final val HY_B = 0.52f

  /**
   * One of the Hydra's heads, lunging out with its venom: teal and glossy, its purple horns swept back and
   * purple spines down its neck, jaws snapping open and shut on dripping fangs, a yellow eye glaring under
   * its brow — its neck trailing back to the Hydra, inked, its cream belly down it.
   */
  private[projectiles] def drawHydraHead(proj: Projectile, sx: Float, sy: Float, sb: ShapeBatch, tick: Int): Unit = {
    val phase = (tick + proj.id * 43) * 0.35
    computeAllDynamics(proj, 0.25f, 0.6f, 0.55f, phase)
    val a = dynAlpha
    val ds = Math.min(dynScale, 1.3f)
    screenDir(proj)
    val ndx = _sdx; val ndy = _sdy
    val k = 1.35f * ds
    val hx = sx - ndx * 8f * k; val hy = sy - ndy * 8f * k

    // Its neck, trailing back: ink, teal, its cream belly underneath, fading at its far end
    val n = 7
    trailPts(hx - ndx * 4f * k, hy - ndy * 4f * k + 2f * k, ndx, ndy, 44f * ds, n, 5f * ds, 0.8f, phase * 1.2,
      12f * k, 6f * k, a, 6f * ds, aEnd = 0.15f)
    trailLayer(n, 1f, 2.8f, 0.95f)
    sb.strokePolylineVar(_pvX, _pvY, _pvW, _pvA, n, HY_IR, HY_IG, HY_IB)
    trailLayer(n, 1f, 0f, 1f)
    sb.strokePolylineVar(_pvX, _pvY, _pvW, _pvA, n, HY_R, HY_G, HY_B)
    // Purple spines along its back (the side up the screen), before the belly is shifted across
    var s = 1
    while (s < 4) {
      val ex = _pvX(s + 1) - _pvX(s - 1); val ey = _pvY(s + 1) - _pvY(s - 1)
      val el = Math.max(1e-3f, Math.sqrt(ex * ex + ey * ey).toFloat)
      var nx = -ey / el; var ny = ex / el
      if (ny > 0f) { nx = -nx; ny = -ny }
      val hw = _pvW(s) * 0.5f; val h = 4.2f * k * (1f - s * 0.18f)
      _polyXs3(0) = _pvX(s) + nx * hw - ex / el * 2.4f * k; _polyYs3(0) = _pvY(s) + ny * hw - ey / el * 2.4f * k
      _polyXs3(1) = _pvX(s) + nx * hw + ex / el * 2.4f * k; _polyYs3(1) = _pvY(s) + ny * hw + ey / el * 2.4f * k
      _polyXs3(2) = _pvX(s) + nx * (hw + h) + ex / el * 2.4f * k; _polyYs3(2) = _pvY(s) + ny * (hw + h) + ey / el * 2.4f * k
      Shafts.fillFat(sb, _polyXs3, _polyYs3, 3, 1.1f, HY_IR, HY_IG, HY_IB, 0.9f * _pvA(s))
      sb.fillPolygon(_polyXs3, _polyYs3, 3, 0.62f, 0.36f, 0.8f, _pvA(s))
      s += 1
    }
    trailLayer(n, 0.4f, 0f, 1f)
    trailShift(n, if (ndx < -0.02f) -0.26f else 0.26f, ndx, ndy)
    sb.strokePolylineVar(_pvX, _pvY, _pvW, _pvA, n, 0.94f, 0.9f, 0.66f)
    faceFrame(hx, hy, ndx, ndy, k, 0.45f)
    // Jaws snapping: the upper one lifts and the lower drops as they open
    val gape = 0.5f + 0.5f * Math.sin(phase * 1.7).toFloat
    val up = -1.4f * gape; val dn = 2f * gape
    _upJaw(0) = -1.2f; _upJaw(1) = -4.6f; _upJaw(2) = 11.6f; _upJaw(3) = -3f + up
    _upJaw(4) = 12.8f; _upJaw(5) = -1.3f + up; _upJaw(6) = 10.8f; _upJaw(7) = -0.3f + up
    _upJaw(8) = -1.2f; _upJaw(9) = 0.4f
    _loJaw(0) = -0.4f; _loJaw(1) = 1.2f; _loJaw(2) = 9.6f; _loJaw(3) = 1.8f + dn
    _loJaw(4) = 10.6f; _loJaw(5) = 3.2f + dn; _loJaw(6) = 9f; _loJaw(7) = 4.4f + dn
    _loJaw(8) = -0.4f; _loJaw(9) = 4.4f
    _gape(0) = 0f; _gape(1) = 0f; _gape(2) = 10.6f; _gape(3) = -0.4f + up
    _gape(4) = 9.4f; _gape(5) = 2.2f + dn; _gape(6) = 0f; _gape(7) = 1.8f
    // Its purple horns, the far one darker
    var m = pts(HY_HORN2)
    Shafts.fillFat(sb, _gx, _gy, m, 1.2f, HY_IR, HY_IG, HY_IB, 0.92f * a)
    sb.fillPolygon(_gx, _gy, m, 0.44f, 0.24f, 0.62f, a)
    m = pts(HY_HORN1)
    Shafts.fillFat(sb, _gx, _gy, m, 1.2f, HY_IR, HY_IG, HY_IB, 0.92f * a)
    sb.fillPolygon(_gx, _gy, m, 0.7f, 0.46f, 0.9f, a)
    m = pts(_gape)
    sb.fillPolygon(_gx, _gy, m, 0.42f, 0.06f, 0.1f, a)
    // Head and jaws inked as one, the lower jaw's underside cream, the head teal and glossy
    m = ovalPts(HY_SKULL_X, HY_SKULL_Y, 6.4f, 5.2f, 0f, 14)
    val skx = fx(HY_SKULL_X, HY_SKULL_Y); val sky = fy(HY_SKULL_X, HY_SKULL_Y)
    inkFan(sb, skx, sky, m, 2.6f, HY_IR, HY_IG, HY_IB, 0.95f * a)
    m = pts(_upJaw); Shafts.fillFat(sb, _gx, _gy, m, 1.3f, HY_IR, HY_IG, HY_IB, 0.95f * a)
    m = pts(_loJaw); Shafts.fillFat(sb, _gx, _gy, m, 1.3f, HY_IR, HY_IG, HY_IB, 0.95f * a)
    sb.fillPolygon(_gx, _gy, m, 0.9f, 0.86f, 0.62f, a)
    m = pts(_upJaw); sb.fillPolygon(_gx, _gy, m, 0.26f, 0.62f, 0.57f, a)
    m = ovalPts(HY_SKULL_X, HY_SKULL_Y, 6.4f, 5.2f, 0f, 14)
    gloss(sb, skx, sky, m, 6.4f * k, 5.2f * k, 0.55f, 0.5f, 0.86f, 0.78f, 0.26f, 0.62f, 0.57f, 0.13f, 0.38f, 0.36f, a)
    gLine(sb, -4.6f, -4.8f, 9f, -3.4f + up * 0.8f, 1.2f, 0.56f, 0.9f, 0.82f, 0.85f * a)
    // Fangs
    var f = 0
    while (f < 2) {
      val fxp = 8.4f + f * 2.4f
      _gx(0) = fx(fxp - 0.7f, -0.6f + up); _gy(0) = fy(fxp - 0.7f, -0.6f + up)
      _gx(1) = fx(fxp + 0.7f, -0.6f + up); _gy(1) = fy(fxp + 0.7f, -0.6f + up)
      _gx(2) = fx(fxp, 1.6f + up); _gy(2) = fy(fxp, 1.6f + up)
      sb.fillPolygon(_gx, _gy, 3, 1f, 1f, 0.95f, a)
      _gx(0) = fx(fxp - 1.4f, 2.4f + dn); _gy(0) = fy(fxp - 1.4f, 2.4f + dn)
      _gx(1) = fx(fxp - 0.2f, 2.4f + dn); _gy(1) = fy(fxp - 0.2f, 2.4f + dn)
      _gx(2) = fx(fxp - 0.8f, 0.6f + dn); _gy(2) = fy(fxp - 0.8f, 0.6f + dn)
      sb.fillPolygon(_gx, _gy, 3, 1f, 1f, 0.95f, a)
      f += 1
    }
    // Its eye, yellow and slitted, glaring under a brow cut low at its front
    gDot(sb, 3f, -2.9f, 2.2f, 1.6f, HY_IR, HY_IG, HY_IB, a, 8)
    gDot(sb, 3f, -2.9f, 1.75f, 1.2f, 1f, 0.86f, 0.2f, a, 8)
    gLine(sb, 3.2f, -3.9f, 3.2f, -1.9f, 0.6f, 0.05f, 0.05f, 0.02f, a)
    _gx(0) = fx(0.6f, -5.4f); _gy(0) = fy(0.6f, -5.4f)
    _gx(1) = fx(5.8f, -3.4f); _gy(1) = fy(5.8f, -3.4f)
    _gx(2) = fx(5.4f, -2.6f); _gy(2) = fy(5.4f, -2.6f)
    _gx(3) = fx(0.8f, -4.2f); _gy(3) = fy(0.8f, -4.2f)
    sb.fillPolygon(_gx, _gy, 4, HY_IR, HY_IG, HY_IB, a)
    gDot(sb, 11.4f, -2.4f + up, 0.5f, 0.45f, HY_IR, HY_IG, HY_IB, a, 5)
    // Venom drooling from its jaws
    var d = 0
    while (d < 2) {
      val t = loop(tick, 0.05, d / 2.0 + proj.id * 0.31)
      val ox = fx(8.6f, 3.6f + dn); val oy = fy(8.6f, 3.6f + dn)
      drop(sb, ox - ndx * t * 18f * ds + hash2(proj.id, d) * 2f * ds, oy - ndy * t * 18f * ds + t * t * 14f * ds, (2.1f - t) * ds,
        HV_IR, HV_IG, HV_IB, 0.66f, 1f, 0.32f, (1f - t) * a)
      d += 1
    }
  }

  // The swamp gas: one cloud, the union of six puffs about its middle, worked out once as a radius on 24 rays
  private final val GAS_N = 24
  private val GAS_R: Array[Float] = puffRadii(Array(0f, -0.16f, 0.56f, -0.56f, 0.08f, 0.42f, 0.58f, 0.06f, 0.44f,
    -0.28f, -0.46f, 0.4f, 0.32f, -0.44f, 0.42f, 0f, 0.2f, 0.52f), GAS_N, 0.44f, 0f, 0f)
  // Its gas: ink (its body lit lime to deep green, its swirls violet: in the calls)
  private final val GS_IR = 0.05f; private final val GS_IG = 0.13f; private final val GS_IB = 0.12f

  /**
   * The Hydra's poison cloud: swamp gas breathed out of the fen it lives in — one inked cloud of it,
   * churning, lit lime on its crown and going deep green at its edge, violet swirls of the thicker gas turning in it,
   * glossy bubbles swelling on it and bursting, small ones rising off its top, its shadow on the ground.
   */
  private[projectiles] def drawSwampGas(proj: Projectile, sx: Float, sy: Float, sb: ShapeBatch, tick: Int): Unit = {
    val phase = (tick + proj.id * 47) * 0.35
    computeAllDynamics(proj, 0.4f, 0.75f, 0.45f, phase)
    val a = dynAlpha
    val ds = Math.min(dynScale, 1.3f) * 1.35f
    screenDir(proj)
    val ndx = _sdx
    val id = proj.id
    val RX = 17f * ds; val RY = 12.5f * ds
    val cx = sx + Math.sin(phase * 0.4).toFloat * 1.2f * ds; val cy = sy - 6f * ds

    sb.fillOval(sx, sy + 8f * ds, 17f * ds, 5f * ds, 0.03f, 0.12f, 0.08f, 0.26f * a, 12)
    // The cloud: churning at its edge, rolling the way it goes
    val roll = (if (ndx < 0f) -1.0 else 1.0) * phase * 0.9
    var i = 0
    while (i < GAS_N) {
      val r = GAS_R(i) * (1f + 0.06f * Math.sin(roll + i * 1.7).toFloat)
      _gx(i) = cx + unitC(GAS_N, i) * r * RX; _gy(i) = cy + unitS(GAS_N, i) * r * RY
      i += 1
    }
    inkFan(sb, cx, cy, GAS_N, 2.8f, GS_IR, GS_IG, GS_IB, 0.95f * a)
    gloss(sb, cx, cy, GAS_N, RX, RY, 0.55f, 0.8f, 0.98f, 0.5f, 0.46f, 0.8f, 0.36f, 0.24f, 0.5f, 0.32f, a)
    // Swirls of the thicker gas turning in it
    var w = 0
    while (w < 2) {
      val ox = cx + (if (w == 0) -0.3f else 0.3f) * RX; val oy = cy + (if (w == 0) 0.12f else -0.1f) * RY
      val rot = phase * 0.5 * (if (w == 0) 1 else -1) + w * 2.0
      var q = 0
      while (q < 7) {
        val u = q / 6f
        val th = rot + u * 4.2
        val rr = (0.32f - 0.22f * u) * RX
        _pvX(q) = ox + Math.cos(th).toFloat * rr; _pvY(q) = oy + Math.sin(th).toFloat * rr * 0.7f
        _pvW(q) = (3f * (1f - u) + 0.7f) * ds; _pvA(q) = 0.85f * a * (0.4f + 0.6f * (1f - u))
        q += 1
      }
      sb.strokePolylineVar(_pvX, _pvY, _pvW, _pvA, 7, 0.52f, 0.3f, 0.62f)
      w += 1
    }
    // Bubbles swelling on its crown and bursting, each in its own time
    var b = 0
    while (b < 4) {
      val ang = -2.6 + b * 0.75 + hash2(id + 4, b) * 0.2
      val bx = cx + Math.cos(ang).toFloat * RX * 0.66f; val by = cy + Math.sin(ang).toFloat * RY * 0.6f
      val t = loop(tick, 0.014 + 0.004 * (b % 3), b / 4.0 + id * 0.13)
      val full = (3.2f + 1.6f * hash01(id + 6, b)) * ds
      if (t < 0.86f) {
        val r = full * Math.min(1f, 0.2f + t * 1.5f)
        sb.fillOval(bx, by, r + 1.3f, r + 1.3f, GS_IR, GS_IG, GS_IB, 0.92f * a, 10)
        sb.fillOval(bx, by, r, r, 0.58f, 0.9f, 0.44f, a, 10)
        sb.fillOval(bx - r * 0.34f, by - r * 0.38f, r * 0.34f, r * 0.26f, 1f, 1f, 1f, 0.95f * a, 5)
      } else {
        val pt = (t - 0.86f) / 0.14f
        sb.strokeOval(bx, by, full * (1f + pt * 0.8f), full * (1f + pt * 0.8f), 1.6f * ds * (1f - pt) + 0.4f, 0.62f, 0.94f, 0.5f,
          (1f - pt) * a, 8)
      }
      b += 1
    }
    // Little ones rising off its top
    var r = 0
    while (r < 3) {
      val t = loop(tick, 0.04, r / 3.0 + id * 0.27)
      val bx = cx + hash2(id + 9, r) * RX * 0.6f - ndx * t * 8f * ds; val by = cy - RY * 0.75f - t * 18f * ds
      val rs = (1.2f + 1.3f * (1f - t)) * ds
      sb.fillOval(bx, by, rs + 1.1f, rs + 1.1f, GS_IR, GS_IG, GS_IB, 0.85f * (1f - t) * a, 6)
      sb.fillOval(bx, by, rs, rs, 0.62f, 0.92f, 0.5f, (1f - t) * a, 6)
      r += 1
    }
  }

  // ── The Chimera ──
  // The house fire's (Orbs): ink
  private final val FI_IR = 0.36f; private final val FI_IG = 0.06f; private final val FI_IB = 0.03f
  // The serpent's venom: ink
  private final val CV_IR = 0.05f; private final val CV_IG = 0.2f; private final val CV_IB = 0.04f
  // The coil: a turn and three fifths round the gob from just short of its nose, and back along where it has been
  private final val COIL_ST = 5
  private val COIL_SPAN = 3.2 * Math.PI
  private val COIL_EDGE = Array.tabulate(COIL_ST)(i => (0.3 + 0.7 * Math.sin(Math.PI * i / (COIL_ST - 1))).toFloat)
  private var _cX = 0f; private var _cY = 0f; private var _cDx = 0f; private var _cDy = 0f
  private var _cR = 0f; private var _cDs = 0f; private var _cTh0 = 0.0; private var _cPh = 0.0

  /** Station `i` of the coil at its angle `th`: into _pvX/_pvY/_pvW(i), its alpha (times `a`) into _pvA(i). */
  private def coilAt(i: Int, th: Double, a: Float): Unit = {
    val t = ((th - _cTh0) / COIL_SPAN).toFloat
    // slower at first, so most of a turn is wound round the drop before it streams back
    val along = _cR * 0.6f - t * Math.sqrt(t).toFloat * (_cR * 1.8f + 16f * _cDs)
    val rad = (_cR + 2.4f * _cDs) * (1f - 0.45f * t * t)
    val c = Math.cos(th).toFloat; val s = Math.sin(th).toFloat
    _pvX(i) = _cX + _cDx * along - _cDy * c * rad
    _pvY(i) = _cY + _cDy * along + _cDx * c * rad + s * rad * 0.42f
    _pvW(i) = (5.4f * (1f - 0.45f * t) * (0.88f + 0.12f * Math.sin(_cPh * 3 + th * 1.7).toFloat) + 1.8f) * _cDs
    _pvA(i) = a * (1f - 0.7f * t)
  }

  /**
   * One pass of the half turns of the Chimera's coil of fire in front of the gob (`front`) or behind it, `pass`
   * 0 its ink, 1 its flame, 2 its yellow core: each half turn a stroke of its own, ending where it turns back
   * across the gob, so no stroke folds (a helix stroked as one folds at every turn).
   */
  private def coilPass(sb: ShapeBatch, front: Boolean, pass: Int, a: Float): Unit = {
    val th1 = _cTh0 + COIL_SPAN
    // Where it turns back across the flight on the screen: its depth lifts it up the screen, so a little past
    // each half turn (tan = 0.42 times how much of up the screen lies across the flight)
    val off = Math.atan(0.42 * _cDx)
    var m = Math.floor((_cTh0 - off) / Math.PI).toLong
    while (m * Math.PI + off < th1) {
      // a little short of each turn: there it is edge on, and the turn too tight for a stroke of any width
      val lo = Math.max(_cTh0, m * Math.PI + off + 0.12); val hi = Math.min(th1, (m + 1) * Math.PI + off - 0.12)
      if (hi - lo > 0.05 && (((m % 2) + 2) % 2 == 0) == front) {
        var i = 0
        while (i < COIL_ST) {
          coilAt(i, lo + (hi - lo) * i / (COIL_ST - 1), a)
          // thinner where it turns away round the drop, as a band does seen edge on
          _pvW(i) *= COIL_EDGE(i)
          if (pass == 0) _pvW(i) += 2.4f * COIL_EDGE(i) else if (pass == 2) _pvW(i) *= 0.38f
          i += 1
        }
        (pass: @scala.annotation.switch) match {
          case 0 => sb.strokePolylineVar(_pvX, _pvY, _pvW, _pvA, COIL_ST, FI_IR, FI_IG, FI_IB)
          case 1 => sb.strokePolylineVar(_pvX, _pvY, _pvW, _pvA, COIL_ST, 1f, 0.5f, 0.1f)
          case _ => sb.strokePolylineVar(_pvX, _pvY, _pvW, _pvA, COIL_ST, 1f, 0.88f, 0.36f)
        }
      }
      m += 1
    }
  }

  /**
   * The Chimera's Serpent Strike: its serpent's venom with its lion's fire wound round it — a glossy drop of
   * venom, a coil of fire turning round it (its half behind the drop drawn first, the half in front over it)
   * and streaming back off it into a flame; embers thrown off the fire and drops off the venom.
   */
  private[projectiles] def drawFireVenomHelix(proj: Projectile, sx: Float, sy: Float, sb: ShapeBatch, tick: Int): Unit = {
    val phase = (tick + proj.id * 37) * 0.35
    computeAllDynamics(proj, 0.8f, 0.7f, 0.2f, phase)
    val a = dynAlpha
    val ds = Math.min(dynScale, 1.3f)
    screenDir(proj)
    val ndx = _sdx; val ndy = _sdy
    val px = -ndy; val py = ndx
    val id = proj.id
    val R = 9.6f * ds
    _cX = sx; _cY = sy; _cDx = ndx; _cDy = ndy; _cR = R; _cDs = ds; _cTh0 = phase * 1.4; _cPh = phase

    // Embers off the fire, drops off the venom, behind
    var e = 0
    while (e < 4) {
      val t = loop(tick, 0.05, e / 4.0 + id * 0.23)
      val lat = hash2(id + 2, e) * (4f + 8f * t) * ds
      val ex = sx - ndx * (R + t * 30f * ds) + px * lat
      val ey = sy - ndy * (R + t * 30f * ds) + py * lat + (if ((e & 1) == 0) -t * 10f else t * t * 12f) * ds
      val es = (2.1f - t) * ds + 0.4f
      if ((e & 1) == 0) {
        sb.fillOval(ex, ey, es + 1f, es + 1f, FI_IR, FI_IG, FI_IB, 0.8f * (1f - t) * a, 6)
        sb.fillOval(ex, ey, es, es, 1f, mix(0.9f, 0.45f, t), 0.2f, (1f - t) * a, 6)
      } else drop(sb, ex, ey, es, CV_IR, CV_IG, CV_IB, 0.55f, 1f, 0.3f, (1f - t) * a)
      e += 1
    }
    // The flame its coil streams back into, behind it all
    coilAt(0, _cTh0 + COIL_SPAN, a)
    val tx = _pvX(0); val ty = _pvY(0)
    val fl = 15f * ds * (0.9f + 0.1f * Math.sin(phase * 2.3).toFloat)
    val fw = Math.sin(phase * 1.9).toFloat * 2f * ds
    val fr = _pvW(0) * 0.55f
    var n = teardropPts(tx, ty, fr + 1.2f, -ndx, -ndy, fl + 1.6f, fl, 0f, fw, phase, false)
    sb.fillRibbon(_gx, _gy, n, FI_IR, FI_IG, FI_IB, 0.9f * a)
    n = teardropPts(tx, ty, fr, -ndx, -ndy, fl, fl, 0f, fw, phase, false)
    sb.fillRibbon(_gx, _gy, n, 0.96f, 0.42f, 0.08f, a)
    n = teardropPts(tx, ty, fr * 0.5f, -ndx, -ndy, fl * 0.55f, fl, 0f, fw, phase, false)
    sb.fillRibbon(_gx, _gy, n, 1f, 0.84f, 0.3f, a)
    // The coil's back half, the drop, then the coil's front half over it
    coilPass(sb, front = false, 0, a); coilPass(sb, front = false, 1, a)
    val wob = Math.sin(phase * 1.6).toFloat
    gob(sb, sx, sy, R * (1f + 0.04f * wob), ndx, ndy, R * (1.1f - 0.1f * wob), 0.8f * ds, phase, 2.6f,
      CV_IR, CV_IG, CV_IB, 0.2f, 0.52f, 0.1f, 0.44f, 0.86f, 0.22f, 0.82f, 1f, 0.52f, a)
    coilPass(sb, front = true, 0, a); coilPass(sb, front = true, 1, a); coilPass(sb, front = true, 2, a)
  }

  // ── Medusa ──
  private final val OURO_N = 14
  private val _ouX = new Array[Float](OURO_N)
  private val _ouY = new Array[Float](OURO_N)
  private val _ouW = new Array[Float](OURO_N)
  // Medusa's snakes' green, its pale belly; the stone it turns to
  private final val MD_IR = 0.04f; private final val MD_IG = 0.14f; private final val MD_IB = 0.06f
  private final val MD_R = 0.3f; private final val MD_G = 0.62f; private final val MD_B = 0.32f

  /**
   * Medusa's venom bolt: one of the snakes of her hair curled into a ring with its tail in its mouth — the
   * ouroboros — rolling as it flies, glossy green with a pale belly and dark scales down its back, its tail
   * turned to stone where her gaze has caught it, cracking and shedding flakes behind it, its gold eyes
   * glaring.
   */
  private[projectiles] def drawOuroboros(proj: Projectile, sx: Float, sy: Float, sb: ShapeBatch, tick: Int): Unit = {
    val phase = (tick + proj.id * 41) * 0.35
    computeAllDynamics(proj, 0.4f, 0.75f, 0.35f, phase)
    val a = dynAlpha
    val ds = Math.min(dynScale, 1.3f)
    screenDir(proj)
    val ndx = _sdx; val ndy = _sdy
    val px = -ndy; val py = ndx
    val R = 13.6f * ds
    val dir = if (ndx < 0f) -1f else 1f
    // It rolls the way it flies (clockwise on screen to the right), its head leading round the ring
    val head = (phase * 0.9 * dir).toFloat
    val cx = sx; val cy = sy

    // Flakes of stone shed behind it
    var f = 0
    while (f < 3) {
      val t = loop(tick, 0.045, f / 3.0 + proj.id * 0.21)
      val lat = hash2(proj.id + 1, f) * (5f + 8f * t) * ds
      val gx = cx - ndx * (R + t * 30f * ds) + px * lat; val gy = cy - ndy * (R + t * 30f * ds) + py * lat + t * t * 10f * ds
      val gs = (2.6f - t) * ds + 0.6f
      _polyXs4(0) = gx; _polyYs4(0) = gy - gs
      _polyXs4(1) = gx + gs; _polyYs4(1) = gy
      _polyXs4(2) = gx; _polyYs4(2) = gy + gs * 0.8f
      _polyXs4(3) = gx - gs * 0.9f; _polyYs4(3) = gy
      Shafts.fillFat(sb, _polyXs4, _polyYs4, 4, 0.9f, 0.16f, 0.16f, 0.18f, 0.85f * (1f - t) * a)
      sb.fillPolygon(_polyXs4, _polyYs4, 4, 0.66f, 0.66f, 0.64f, (1f - t) * a)
      f += 1
    }
    // The ring: from just behind its head round to its tail tip, which is in its mouth
    var i = 0
    while (i < OURO_N) {
      val t = i.toFloat / (OURO_N - 1)
      val th = head - dir * (0.42f + t * 5.6f)
      _ouX(i) = cx + Math.cos(th).toFloat * R; _ouY(i) = cy + Math.sin(th).toFloat * R * 0.9f
      _ouW(i) = 8.4f * (1f - t * t * 0.68f) * ds
      i += 1
    }
    i = 0
    while (i < OURO_N) { _pvW(i) = _ouW(i) + 2.8f; _pvA(i) = 0.95f * a; i += 1 }
    sb.strokePolylineVar(_ouX, _ouY, _pvW, _pvA, OURO_N, MD_IR, MD_IG, MD_IB)
    i = 0
    while (i < OURO_N) { _pvW(i) = _ouW(i); _pvA(i) = a; i += 1 }
    sb.strokePolylineVar(_ouX, _ouY, _pvW, _pvA, OURO_N, MD_R, MD_G, MD_B)
    // Its pale belly round the inside of the ring, a lit stripe toward the light
    var pass = 0
    while (pass < 2) {
      i = 0
      while (i < OURO_N) {
        val dx = _ouX(i) - cx; val dy = _ouY(i) - cy
        val dl = Math.max(1e-3f, Math.sqrt(dx * dx + dy * dy).toFloat)
        if (pass == 0) {
          _pvX(i) = _ouX(i) - dx / dl * _ouW(i) * 0.28f; _pvY(i) = _ouY(i) - dy / dl * _ouW(i) * 0.28f
          _pvW(i) = _ouW(i) * 0.36f
        } else {
          _pvX(i) = _ouX(i) + KEY_LIGHT_X * _ouW(i) * 0.24f; _pvY(i) = _ouY(i) + KEY_LIGHT_Y * _ouW(i) * 0.24f
          _pvW(i) = _ouW(i) * 0.24f
        }
        _pvA(i) = (if (pass == 0) 1f else 0.85f) * a
        i += 1
      }
      if (pass == 0) sb.strokePolylineVar(_pvX, _pvY, _pvW, _pvA, OURO_N, 0.94f, 0.9f, 0.6f)
      else sb.strokePolylineVar(_pvX, _pvY, _pvW, _pvA, OURO_N, 0.62f, 0.9f, 0.52f)
      pass += 1
    }
    // Dark scales down its back, up to where it has turned to stone
    val stone = 0.6f + 0.06f * Math.sin(phase * 0.3).toFloat
    val s0 = Math.ceil(stone * (OURO_N - 1)).toInt
    i = 1
    while (i < s0 - 1) {
      val ex = _ouX(i + 1) - _ouX(i - 1); val ey = _ouY(i + 1) - _ouY(i - 1)
      val el = Math.max(1e-3f, Math.sqrt(ex * ex + ey * ey).toFloat)
      val ux = ex / el * _ouW(i) * 0.3f; val uy = ey / el * _ouW(i) * 0.3f
      _polyXs4(0) = _ouX(i) + ux; _polyYs4(0) = _ouY(i) + uy
      _polyXs4(1) = _ouX(i) - uy * 0.7f; _polyYs4(1) = _ouY(i) + ux * 0.7f
      _polyXs4(2) = _ouX(i) - ux; _polyYs4(2) = _ouY(i) - uy
      _polyXs4(3) = _ouX(i) + uy * 0.7f; _polyYs4(3) = _ouY(i) - ux * 0.7f
      sb.fillPolygon(_polyXs4, _polyYs4, 4, 0.12f, 0.34f, 0.14f, 0.9f * a)
      i += 2
    }
    // Its tail turned to stone: grey, lit, cracked across
    val sn = OURO_N - s0 + 1
    i = 0
    while (i < sn) {
      val q = s0 - 1 + i
      _pvX(i) = _ouX(q); _pvY(i) = _ouY(q); _pvW(i) = _ouW(q); _pvA(i) = a
      i += 1
    }
    sb.strokePolylineVar(_pvX, _pvY, _pvW, _pvA, sn, 0.56f, 0.56f, 0.55f)
    i = 0
    while (i < sn) {
      _pvX(i) += KEY_LIGHT_X * _pvW(i) * 0.2f; _pvY(i) += KEY_LIGHT_Y * _pvW(i) * 0.2f; _pvW(i) *= 0.36f
      i += 1
    }
    sb.strokePolylineVar(_pvX, _pvY, _pvW, _pvA, sn, 0.8f, 0.8f, 0.78f)
    i = s0
    while (i < OURO_N - 1) {
      val dx = _ouX(i) - cx; val dy = _ouY(i) - cy
      val dl = Math.max(1e-3f, Math.sqrt(dx * dx + dy * dy).toFloat)
      val w = _ouW(i) * 0.5f
      sb.strokeLine(_ouX(i) - dx / dl * w, _ouY(i) - dy / dl * w, _ouX(i) + dx / dl * w * 0.4f, _ouY(i) + dy / dl * w * 0.4f,
        1.1f * ds, 0.2f, 0.2f, 0.22f, 0.9f * a)
      i += 2
    }
    // The head, biting its tail: along the ring, turned the way it goes round
    val hcx = cx + Math.cos(head).toFloat * R; val hcy = cy + Math.sin(head).toFloat * R * 0.9f
    val tx = -Math.sin(head).toFloat * dir; val ty = Math.cos(head).toFloat * 0.9f * dir
    val tl = Math.max(1e-3f, Math.sqrt(tx * tx + ty * ty).toFloat)
    headingFrame(hcx, hcy, tx / tl, ty / tl, 1.4f * ds)
    var side = -1f
    while (side <= 1f) {
      _gx(0) = fx(3.8f, side * 1.6f); _gy(0) = fy(3.8f, side * 1.6f)
      _gx(1) = fx(5.8f, side * 1.2f); _gy(1) = fy(5.8f, side * 1.2f)
      _gx(2) = fx(4.4f, side * 0.2f); _gy(2) = fy(4.4f, side * 0.2f)
      sb.fillPolygon(_gx, _gy, 3, 0.98f, 0.98f, 0.92f, a)
      side += 2f
    }
    var m = ovalPts(-0.8f, 0f, 5.6f, 4.2f, 0f, 12)
    val hx = fx(-0.8f, 0f); val hy = fy(-0.8f, 0f)
    inkFan(sb, hx, hy, m, 2.6f, MD_IR, MD_IG, MD_IB, 0.95f * a)
    gloss(sb, hx, hy, m, 5.6f * 1.4f * ds, 4.2f * 1.4f * ds, 0.55f, 0.66f, 0.92f, 0.56f, 0.34f, 0.68f, 0.34f, 0.16f, 0.42f, 0.16f, a)
    side = -1f
    while (side <= 1f) {
      gDot(sb, 0.6f, side * 2.3f, 1.55f, 1.55f, MD_IR, MD_IG, MD_IB, a, 7)
      gDot(sb, 0.6f, side * 2.3f, 1.15f, 1.15f, 1f, 0.82f, 0.22f, a, 7)
      gLine(sb, 0.8f, side * 2.3f - 0.8f, 0.8f, side * 2.3f + 0.8f, 0.5f, 0.05f, 0.05f, 0.02f, a)
      gLine(sb, -0.8f, side * 3.6f, 2.6f, side * 1.6f, 0.9f, MD_IR, MD_IG, MD_IB, a)
      side += 2f
    }
  }
}
