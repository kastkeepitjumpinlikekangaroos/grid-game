package com.gridgame.client.render.projectiles

import GLProjectileRenderers.Renderer
import ProjectileKit._
import Silhouettes._
import Shafts.{fillFat, flipOf, glint}

/**
 * The punches (fistProj), each its thrower's: the Monk's wrapped fist in his sleeve's orange, burning with
 * golden chi; the Shapeshifter's paw, a fist of grey fur out of his purple sleeve with its claws out. Rounds
 * are Arsenal's.
 */
private[render] object Missiles {
  final val FST_MONK = 0
  final val FST_BEAST = 1

  /** A fist end on to its punch, authored as the shafts are (+x the knuckles): the sleeve, the cuff (the
    * Monk's wraps, the Shapeshifter's fur), the fist and the thumb folded across it, the first `inkN` its
    * silhouette, inked as one; then its lit top, its shaded underside, its fingers' grooves. */
  private final class Fist(val parts: Array[Part], val inkN: Int, val ir: Float, val ig: Float, val ib: Float,
                           // its knuckles' colour, and whether claws come out of them
                           val kr: Float, val kg: Float, val kb: Float, val claws: Boolean,
                           // its aura: the Monk's chi, the Shapeshifter's wild violet
                           val cr: Float, val cg: Float, val cb: Float)

  private def p(pts: Array[Float], r: Float, g: Float, b: Float): Part = part(pts, r, g, b, 0f)

  private def fistLook(sr: Float, sg: Float, sb: Float, wr: Float, wg: Float, wb: Float,
                       hr: Float, hg: Float, hb: Float, ir: Float, ig: Float, ib: Float,
                       kr: Float, kg: Float, kb: Float, claws: Boolean,
                       cr: Float, cg: Float, cb: Float): Fist = new Fist(Array(
    p(Array(-1.30f,-0.29f, -0.62f,-0.36f, -0.62f,0.36f, -1.30f,0.29f), sr, sg, sb),
    p(Array(-0.68f,-0.43f, -0.26f,-0.47f, -0.26f,0.47f, -0.68f,0.43f), wr, wg, wb),
    p(Array(-0.32f,-0.50f, 0.28f,-0.62f, 0.70f,-0.53f, 0.92f,-0.22f, 0.92f,0.24f, 0.72f,0.54f, 0.28f,0.62f, -0.32f,0.52f), hr, hg, hb),
    // the sleeve's lit top and its hem
    p(Array(-1.28f,-0.27f, -0.64f,-0.34f, -0.64f,-0.16f, -1.28f,-0.12f), sr + (1f - sr) * 0.3f, sg + (1f - sg) * 0.3f, sb + (1f - sb) * 0.3f),
    p(Array(-0.74f,-0.35f, -0.64f,-0.36f, -0.64f,0.36f, -0.74f,0.35f), sr * 0.6f, sg * 0.6f, sb * 0.6f),
    // the cuff's turns (or its fur's tufts), lit along its top
    p(Array(-0.62f,-0.44f, -0.54f,-0.44f, -0.42f,0.45f, -0.50f,0.45f), wr * 0.7f, wg * 0.7f, wb * 0.7f),
    p(Array(-0.44f,-0.46f, -0.36f,-0.46f, -0.26f,0.46f, -0.34f,0.46f), wr * 0.7f, wg * 0.7f, wb * 0.7f),
    p(Array(-0.66f,-0.42f, -0.28f,-0.46f, -0.28f,-0.30f, -0.66f,-0.27f), wr + (1f - wr) * 0.4f, wg + (1f - wg) * 0.4f, wb + (1f - wb) * 0.4f),
    // the fist's shaded underside, its lit top and shine
    p(Array(-0.30f,0.10f, 0.92f,0.06f, 0.92f,0.24f, 0.72f,0.54f, 0.28f,0.62f, -0.30f,0.52f), hr * 0.74f, hg * 0.64f, hb * 0.64f),
    p(Array(-0.30f,-0.48f, 0.28f,-0.60f, 0.68f,-0.51f, 0.76f,-0.36f, -0.30f,-0.30f), hr + (1f - hr) * 0.3f, hg + (1f - hg) * 0.3f, hb + (1f - hb) * 0.3f),
    p(Array(-0.10f,-0.50f, 0.40f,-0.57f, 0.42f,-0.50f, -0.10f,-0.44f), 1f, 1f, 1f),
    // the fingers' grooves
    p(Array(0.40f,-0.29f, 0.92f,-0.31f, 0.92f,-0.25f, 0.40f,-0.24f), ir, ig, ib),
    p(Array(0.40f,-0.04f, 0.94f,-0.05f, 0.94f,0.01f, 0.40f,0.01f), ir, ig, ib),
    p(Array(0.40f,0.22f, 0.92f,0.21f, 0.92f,0.27f, 0.40f,0.27f), ir, ig, ib),
    // the thumb folded across it (inked over the fist), its top lit, its nail
    p(Array(-0.04f,0.24f, 0.58f,0.16f, 0.76f,0.34f, 0.64f,0.54f, 0.00f,0.50f), hr * 0.94f, hg * 0.9f, hb * 0.9f),
    p(Array(-0.02f,0.26f, 0.56f,0.19f, 0.68f,0.31f, 0.00f,0.35f), hr + (1f - hr) * 0.3f, hg + (1f - hg) * 0.3f, hb + (1f - hb) * 0.3f),
    p(Array(0.54f,0.24f, 0.72f,0.32f, 0.66f,0.46f, 0.50f,0.40f), kr, kg, kb)
  ), 3, ir, ig, ib, kr, kg, kb, claws, cr, cg, cb)

  // The Monk's: bare hand bound in cream wraps, out of his orange sleeve, his chi gold
  private val MONK = fistLook(0.88f, 0.36f, 0.14f, 0.96f, 0.92f, 0.80f, 0.94f, 0.66f, 0.46f, 0.26f, 0.10f, 0.05f,
    1f, 0.84f, 0.66f, false, 1f, 0.80f, 0.26f)
  // The Shapeshifter's: a paw of grey fur out of his purple sleeve, a ruff of fur at its wrist, claws out,
  // wild violet about it
  private val BEAST = fistLook(0.48f, 0.28f, 0.70f, 0.84f, 0.84f, 0.90f, 0.58f, 0.56f, 0.68f, 0.12f, 0.08f, 0.18f,
    0.96f, 0.78f, 0.86f, true, 0.80f, 0.44f, 1f)

  // A claw, out of a knuckle: local, its root at the knuckle
  private val CLAW = Array(0.84f,-0.07f, 1.10f,0.02f, 0.84f,0.06f)

  /**
   * A punch flying knuckles first: the thrower's fist (above) under the air it shoves aside, its aura (the
   * Monk's chi a comet of gold behind it, the Shapeshifter's violet), the blow's impact lines flaring off its
   * knuckles. It was a beige block in a soft halo, with two see-through copies of itself behind it.
   */
  private[projectiles] def fistProj(r: Float, g: Float, b: Float, size: Float = 14f, kind: Int = FST_MONK): Renderer =
    (proj, sx, sy, sb, tick) => {
      val phase = (tick + proj.id * 23) * 0.4
      computeAllDynamics(proj, r, g, b, phase)
      val a = dynAlpha
      val ds = Math.min(dynScale, 1.35f)
      val sz = size * 0.92f * ds
      screenDir(proj)
      val ndx = _sdx; val ndy = _sdy
      val flip = flipOf(ndx, ndy)
      val f = if (kind == FST_BEAST) BEAST else MONK
      val w = clampF(sz * 0.07f, 1.3f, 2f)
      val id = proj.id
      @inline def at(lx: Float, ly: Float): Unit = dirPoint(lx, ly * flip, sx, sy, ndx, ndy, sz)

      // Its shadow on the ground
      val ns = Glyphs.rotEllipsePts(sx - ndx * sz * 0.2f, sy + sz * 0.62f, ndx, ndy, sz * 1.05f, sz * 0.3f, 10)
      sb.fillPolygon(Glyphs._gx, Glyphs._gy, ns, 0f, 0f, 0f, 0.2f * a)

      // Its aura streaming back off it: a comet of chi (or wild violet), and the air it shoves aside
      at(-0.2f, 0f)
      val ax = _ptX; val ay = _ptY
      val pulse = 0.85f + 0.15f * Math.sin(phase * 1.7).toFloat
      var n = Glyphs.teardropPts(ax, ay, sz * 0.62f * pulse, -ndx, -ndy, sz * 2.1f * dynTrail, sz * 2.1f, 0f,
        sz * 0.08f, phase * 1.3, false)
      sb.fillRibbon(Glyphs._gx, Glyphs._gy, n, f.cr, f.cg, f.cb, 0.5f * a)
      n = Glyphs.teardropPts(ax, ay, sz * 0.42f * pulse, -ndx, -ndy, sz * 1.5f * dynTrail, sz * 2.1f, 0f,
        sz * 0.08f, phase * 1.3, false)
      sb.fillRibbon(Glyphs._gx, Glyphs._gy, n, mix(f.cr, 1f, 0.55f), mix(f.cg, 1f, 0.55f), mix(f.cb, 1f, 0.55f), 0.6f * a)
      var k = -1
      while (k <= 1) {
        val t = Glyphs.loop(tick, 0.09, (k + 1) * 0.33 + id * 0.17)
        at(-0.9f - t * 0.8f, k * 0.62f)
        val x0 = _ptX; val y0 = _ptY
        at(-1.9f - t * 1.3f, k * 0.7f)
        _pvX(0) = x0; _pvY(0) = y0; _pvX(1) = _ptX; _pvY(1) = _ptY
        sb.strokePolylineTapered(_pvX, _pvY, 2, 2.6f, 0.4f, 1f, 1f, 1f, 0.75f * (1f - t) * a, 0f)
        k += 1
      }

      // The fist: inked as one, then filled
      var i = 0
      while (i < f.inkN) {
        val pt = f.parts(i)
        blitPartDir(pt, sx, sy, ndx, ndy, sz, flip)
        fillFat(sb, _shpXs, _shpYs, pt.n, w, f.ir, f.ig, f.ib, a)
        i += 1
      }
      if (f.claws) {
        var c = 0
        while (c < 4) {
          val y = -0.40f + c * 0.26f
          var j = 0
          while (j < 3) { at(CLAW(j * 2), CLAW(j * 2 + 1) + y); _polyXs3(j) = _ptX; _polyYs3(j) = _ptY; j += 1 }
          fillFat(sb, _polyXs3, _polyYs3, 3, w, f.ir, f.ig, f.ib, a)
          c += 1
        }
      }
      i = 0
      while (i < f.parts.length) {
        val pt = f.parts(i)
        blitPartDir(pt, sx, sy, ndx, ndy, sz, flip)
        if (i == f.parts.length - 3) fillFat(sb, _shpXs, _shpYs, pt.n, w * 0.7f, f.ir, f.ig, f.ib, a)
        sb.fillPolygon(_shpXs, _shpYs, pt.n, pt.r, pt.g, pt.b, a)
        i += 1
      }
      // Its knuckles, lit, across its leading face; the claws out of them
      var c = 0
      while (c < 4) {
        val y = -0.40f + c * 0.26f
        at(0.82f, y)
        sb.fillOval(_ptX, _ptY, sz * 0.13f + w * 0.7f, sz * 0.12f + w * 0.7f, f.ir, f.ig, f.ib, a, 7)
        sb.fillOval(_ptX, _ptY, sz * 0.13f, sz * 0.12f, f.kr, f.kg, f.kb, a, 7)
        sb.fillOval(_ptX - sz * 0.04f, _ptY - sz * 0.04f, sz * 0.05f, sz * 0.04f, 1f, 1f, 1f, 0.9f * a, 5)
        if (f.claws) {
          var j = 0
          while (j < 3) { at(CLAW(j * 2), CLAW(j * 2 + 1) + y); _polyXs3(j) = _ptX; _polyYs3(j) = _ptY; j += 1 }
          sb.fillPolygon(_polyXs3, _polyYs3, 3, 0.98f, 0.96f, 0.92f, a)
        }
        c += 1
      }

      // The blow: lines flaring off the knuckles, a beat of light on them
      val beat = Glyphs.loop(tick, 0.08, id * 0.23)
      if (beat < 0.5f) {
        val u = beat / 0.5f
        var j = -1
        while (j <= 1) {
          at(0.95f, j * 0.5f)
          val x0 = _ptX; val y0 = _ptY
          at(0.95f + 0.25f + u * 0.25f, j * (0.75f + u * 0.3f))
          _pvX(0) = x0; _pvY(0) = y0; _pvX(1) = _ptX; _pvY(1) = _ptY
          sb.strokePolylineTapered(_pvX, _pvY, 2, 2.8f, 0.6f, mix(f.cr, 1f, 0.6f), mix(f.cg, 1f, 0.6f), mix(f.cb, 1f, 0.6f), (1f - u) * a, 0.2f * a)
          j += 1
        }
        at(0.9f, -0.3f)
        glint(sb, _ptX, _ptY, sz * 0.36f * (1f - u), 1f, 1f, 1f, (1f - u) * a)
      }
      if (kind == FST_BEAST) {
        // tufts of fur torn loose behind it
        var t0 = 0
        while (t0 < 2) {
          val t = Glyphs.loop(tick, 0.05, t0 * 0.5 + id * 0.31)
          at(-0.8f - t * 1.6f, hash2(id, t0) * 0.5f)
          glint(sb, _ptX, _ptY + t * t * 6f, 3.4f * (1f - t * 0.5f), 0.86f, 0.70f, 1f, 0.8f * (1f - t) * a)
          t0 += 1
        }
      }
      drawChargeCrackle(sx, sy, sz, r, g, b, a, sb, phase, proj.chargeLevel)
      drawReturnGhosts(sx, sy, sz * 0.7f, _evoR, _evoG, _evoB, a, sb, proj)
    }
}
