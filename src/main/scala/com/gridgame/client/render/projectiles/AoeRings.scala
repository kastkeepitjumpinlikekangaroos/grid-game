package com.gridgame.client.render.projectiles

import com.gridgame.common.model.Projectile
import com.gridgame.client.gl.ShapeBatch
import GLProjectileRenderers.Renderer
import ProjectileKit._
import Glyphs._

/**
 * Ground slams (`aoeRing`), each its thrower's, drawn as a cartoon shockwave: the ground cracked open in a star
 * round the epicentre, a burst of the moment at its heart, and a bold inked ring racing out over the ground, white
 * hot along its front, dust thrown up off it; and what the slam is made of thrown off it (`kind`): rubble, tongues of
 * fire, rings of sound, the dark falling in, roots, spikes of ice, claw marks, lightning, cards and coins, the cuts of
 * an axe whirled round, souls drawn in, nanites, sand. A slam goes off as it is cast, so in a match its ring is seen
 * for a frame or two before its blast (render/blasts) takes over; it is drawn so that any moment of it is that
 * moment. It was the same pale ring over a soft scorch for twenty-one slams.
 */
private[render] object AoeRings {
  // ── What a slam throws off ──
  final val AOE_QUAKE = 0    // rubble flung up, cracks
  final val AOE_FIRE = 3     // tongues of fire round its front, the cracks glowing
  final val AOE_SONIC = 4    // rings of sound racing out, arcs of it
  final val AOE_VOID = 5     // the ring falling in, a hole at its heart, motes drawn in
  final val AOE_NATURE = 6   // roots bursting up, thorns, leaves (and roses)
  final val AOE_FROST = 7    // spikes of ice standing up round it
  final val AOE_CLAW = 8     // claw marks raked round it
  final val AOE_SHOCK = 9    // lightning out to its front, sparks
  final val AOE_LUCK = 10    // cards and coins flung up
  final val AOE_SPIN = 11    // an axe's cuts whirling round
  final val AOE_SOUL = 12    // souls drawn in to its heart, green fire
  final val AOE_SWARM = 13   // nanites spiralling out
  final val AOE_SAND = 14    // sand flung up, gold glowing in its cracks

  private final val FLAT = 0.5f    // the ground's ellipse, as the tiles lie
  private final val RING_N = 24

  private val _rx = new Array[Float](2 * (RING_N + 1))
  private val _ry = new Array[Float](2 * (RING_N + 1))

  /** A band round (cx, cy) in the ground plane, `rOut` to `rIn` across, as a ribbon in _rx/_ry; returns its length. */
  private def ringPts(cx: Float, cy: Float, rOut: Float, rIn: Float, flat: Float): Int = {
    val m = RING_N
    val n = 2 * (m + 1)
    var i = 0
    while (i <= m) {
      val j = if (i == m) 0 else i
      val c = unitC(m, j); val s = unitS(m, j)
      _rx(i) = cx + c * rOut; _ry(i) = cy + s * rOut * flat
      _rx(n - 1 - i) = cx + c * rIn; _ry(n - 1 - i) = cy + s * rIn * flat
      i += 1
    }
    n
  }

  /**
   * A slam: `kind` what it throws off, (r, g, b) its colour, `maxR` how far its ring reaches (units), `glow`
   * (0xRRGGBB) what shines out of its cracks, or none (-1); `dust` (0xRRGGBB) what it throws up, or its colour's.
   */
  private[projectiles] def aoeRing(kind: Int, r: Float, g: Float, b: Float, maxR: Float = 50f, glow: Int = -1,
                                   dust: Int = -1): Renderer = {
    val gr = if (glow < 0) -1f else ((glow >> 16) & 0xFF) / 255f
    val gg = if (glow < 0) 0f else ((glow >> 8) & 0xFF) / 255f
    val gb = if (glow < 0) 0f else (glow & 0xFF) / 255f
    val dr = if (dust < 0) mix(r, 0.8f, 0.55f) else ((dust >> 16) & 0xFF) / 255f
    val dg = if (dust < 0) mix(g, 0.74f, 0.55f) else ((dust >> 8) & 0xFF) / 255f
    val db = if (dust < 0) mix(b, 0.64f, 0.55f) else (dust & 0xFF) / 255f
    (proj, sx, sy, sb, tick) => drawSlam(kind, r, g, b, maxR, gr, gg, gb, dr, dg, db, proj, sx, sy, sb, tick)
  }

  private def drawSlam(kind: Int, r: Float, g: Float, b: Float, maxR: Float, gr: Float, gg: Float, gb: Float,
                       dr: Float, dg: Float, db: Float, proj: Projectile, sx: Float, sy: Float, sb: ShapeBatch,
                       tick: Int): Unit = {
    val id = proj.id
    val phase = (tick + id * 23) * 0.4
    computeAllDynamics(proj, r, g, b, phase)
    val a = dynAlpha
    val mR = maxR * 1.3f * Math.min(dynScale, 1.3f)
    // Its tones: ink, deep, its colour, its light
    val ir = r * 0.16f + 0.02f; val ig = g * 0.16f + 0.02f; val ib = b * 0.16f + 0.05f
    val er = r * 0.58f; val eg = g * 0.58f; val eb = b * 0.58f
    val lr = mix(r, 1f, 0.62f); val lg = mix(g, 1f, 0.62f); val lb = mix(b, 1f, 0.62f)
    // How far through its wave it is: out and again (the dark falls in instead)
    val t = loop(tick, 0.034, id * 0.37)
    val inward = kind == AOE_VOID || kind == AOE_SOUL
    val tw = if (inward) 1f - t else t
    val rr = mR * (0.28f + 0.72f * tw)
    // (it stays solid over most of its wave: a match sees one moment of it, any moment)
    val fade = if (inward) Math.min(1f, 0.4f + t * 3f) else 1f - 0.6f * t * t * t

    // The ground cracked open in a star round it (glowing where something shines out of it)
    var c = 0
    while (c < 7) {
      val ang = c * 0.8976f + hash2(id, c) * 0.35f
      val ca = Math.cos(ang).toFloat; val saa = Math.sin(ang).toFloat
      val len = mR * (0.5f + 0.28f * hash01(id + 1, c))
      val kink = hash2(id + 2, c) * 0.22f
      _pvX(0) = sx + ca * mR * 0.1f; _pvY(0) = sy + saa * mR * 0.1f * FLAT
      _pvX(1) = sx + (ca * 0.55f - saa * kink) * len; _pvY(1) = sy + (saa * 0.55f + ca * kink) * len * FLAT
      _pvX(2) = sx + ca * len; _pvY(2) = sy + saa * len * FLAT
      sb.strokePolylineTapered(_pvX, _pvY, 3, 3.6f, 0.5f, ir, ig, ib, 0.85f * a, 0.5f * a)
      if (gr >= 0f) sb.strokePolylineTapered(_pvX, _pvY, 3, 1.6f, 0.3f, gr, gg, gb, a, 0.4f * a)
      c += 1
    }
    // A dark pit at the epicentre
    var n = lumpPts(sx, sy, mR * 0.2f, mR * 0.2f * FLAT, 9, 0f, id, 0.16f)
    sb.fillFan(sx, sy, _gx, _gy, n, ir, ig, ib, 0.62f * a)

    // What it throws off, behind the ring
    kind match {
      case AOE_NATURE => roots(sb, sx, sy, mR, t, id, tick, r, g, b, ir, ig, ib, gr, gg, gb, a, false)
      case AOE_FROST => iceSpikes(sb, sx, sy, mR, t, id, tick, r, g, b, ir, ig, ib, a, false)
      case AOE_SPIN => spin(sb, sx, sy, mR, tick, id, r, g, b, ir, ig, ib, a)
      case _ => ()
    }

    // The ring: inked, its colour deepening from a white-hot front edge
    val w = mR * (0.16f - 0.08f * tw) + 2.5f
    n = ringPts(sx, sy, rr + w * 0.5f + 2.2f, Math.max(1f, rr - w * 0.5f - 2.2f), FLAT)
    sb.fillRibbon(_rx, _ry, n, ir, ig, ib, 0.94f * fade * a)
    n = ringPts(sx, sy, rr + w * 0.5f, Math.max(1f, rr - w * 0.5f), FLAT)
    if (inward) sb.fillRibbonGradient(_rx, _ry, n, er, eg, eb, fade * a, lr, lg, lb, fade * a)
    else sb.fillRibbonGradient(_rx, _ry, n, lr, lg, lb, fade * a, r, g, b, fade * a)
    if (kind == AOE_SONIC) {
      // The wave before it, thinner, further out
      val t2 = (t + 0.5f) % 1f
      val r2 = mR * (0.28f + 0.72f * t2)
      val w2 = w * 0.45f
      n = ringPts(sx, sy, r2 + w2 * 0.5f + 1.6f, Math.max(1f, r2 - w2 * 0.5f - 1.6f), FLAT)
      sb.fillRibbon(_rx, _ry, n, ir, ig, ib, 0.8f * (1f - t2 * t2) * a)
      n = ringPts(sx, sy, r2 + w2 * 0.5f, Math.max(1f, r2 - w2 * 0.5f), FLAT)
      sb.fillRibbon(_rx, _ry, n, lr, lg, lb, (1f - t2 * t2) * a)
    }

    // Dust thrown up off its front
    if (kind != AOE_SONIC && kind != AOE_VOID && kind != AOE_SOUL && kind != AOE_SHOCK && kind != AOE_SWARM) {
      var p = 0
      while (p < 5) {
        val ang = p * 1.2566f + id * 0.7f + hash2(id + 4, p) * 0.4f
        val px = sx + Math.cos(ang).toFloat * rr * 0.96f
        val py = sy + Math.sin(ang).toFloat * rr * 0.96f * FLAT - t * mR * 0.16f
        val pr = mR * (0.06f + 0.08f * t) + 2f
        val pa = (1f - t * t) * a
        // (round, and inked soft in a deep tone of itself: lumpy with a dark rim, a puff is a stone)
        n = lumpPts(px, py, pr + 1.2f, pr * 0.8f + 1.2f, 7, t * 2f + p, id + p, 0.07f)
        sb.fillFan(px, py, _gx, _gy, n, dr * 0.55f, dg * 0.55f, db * 0.55f, 0.6f * pa)
        n = lumpPts(px, py, pr, pr * 0.8f, 7, t * 2f + p, id + p, 0.07f)
        sb.fillFanShaded(px + KEY_LIGHT_X * pr * 0.3f, py + KEY_LIGHT_Y * pr * 0.3f, _gx, _gy, n, 0.5f,
          mix(dr, 1f, 0.4f), mix(dg, 1f, 0.4f), mix(db, 1f, 0.4f), pa, dr, dg, db, pa, dr * 0.78f, dg * 0.78f, db * 0.78f, pa)
        p += 1
      }
    }

    // And what it throws off in front of it
    kind match {
      case AOE_QUAKE => rubble(sb, sx, sy, mR, rr, t, id, r, g, b, ir, ig, ib, dr, dg, db, a)
      case AOE_SAND => rubble(sb, sx, sy, mR, rr, t, id, r, g, b, ir, ig, ib, dr, dg, db, a)
      case AOE_FIRE => flames(sb, sx, sy, mR, rr, t, id, tick, phase, a)
      case AOE_SONIC => soundArcs(sb, sx, sy, mR, t, id, r, g, b, ir, ig, ib, a)
      case AOE_VOID => fallIn(sb, sx, sy, mR, t, id, tick, r, g, b, ir, ig, ib, a, false)
      case AOE_SOUL => fallIn(sb, sx, sy, mR, t, id, tick, r, g, b, ir, ig, ib, a, true)
      case AOE_NATURE => roots(sb, sx, sy, mR, t, id, tick, r, g, b, ir, ig, ib, gr, gg, gb, a, true)
      case AOE_FROST => iceSpikes(sb, sx, sy, mR, t, id, tick, r, g, b, ir, ig, ib, a, true)
      case AOE_CLAW => claws(sb, sx, sy, mR, rr, t, id, r, g, b, ir, ig, ib, a)
      case AOE_SHOCK => lightning(sb, sx, sy, mR, rr, tick, id, r, g, b, ir, ig, ib, a)
      case AOE_LUCK => luck(sb, sx, sy, mR, t, id, tick, a)
      case AOE_SWARM => swarm(sb, sx, sy, mR, t, id, tick, r, g, b, ir, ig, ib, a)
      case _ => ()
    }

    // The burst of the moment at its heart, beating
    val beat = 1f - 0.35f * t
    if (inward) {
      // A hole the dark falls into, its rim lit
      sb.fillOval(sx, sy, mR * 0.18f + 2f, mR * 0.18f * FLAT + 2f, lr, lg, lb, a, 14)
      sb.fillOval(sx, sy, mR * 0.18f, mR * 0.18f * FLAT, 0.02f, 0.01f, 0.04f, a, 14)
    } else
      Bites.burst(sb, sx, sy - 3f, mR * 0.24f * beat + 4f, 8, (phase * 0.08).toFloat, id, ir, ig, ib,
        mix(r, 1f, 0.3f), mix(g, 1f, 0.3f), mix(b, 1f, 0.3f), a)
  }

  // ═══════════════════════════════════════════════════════════════
  //  WHAT EACH THROWS OFF
  // ═══════════════════════════════════════════════════════════════

  /** Rubble flung up off its front, inked chips tumbling up and falling back. */
  private def rubble(sb: ShapeBatch, sx: Float, sy: Float, mR: Float, rr: Float, t: Float, id: Int, r: Float, g: Float,
                     b: Float, ir: Float, ig: Float, ib: Float, dr: Float, dg: Float, db: Float, a: Float): Unit = {
    var k = 0
    while (k < 5) {
      val ang = k * 1.2566f + 0.6f + id * 0.7f
      val x0 = sx + Math.cos(ang).toFloat * rr; val y0 = sy + Math.sin(ang).toFloat * rr * FLAT
      val up = 4f * t * (1f - t) * mR * (0.26f + 0.12f * hash01(id, k))
      val cx = x0 + Math.cos(ang).toFloat * t * mR * 0.12f; val cy = y0 - up
      val s = mR * 0.055f + 2.2f
      val sp = t * 7f + k
      val c0 = Math.cos(sp).toFloat * s; val s0 = Math.sin(sp).toFloat * s
      _polyXs4(0) = cx + c0; _polyYs4(0) = cy + s0
      _polyXs4(1) = cx - s0 * 0.8f; _polyYs4(1) = cy + c0 * 0.8f
      _polyXs4(2) = cx - c0 * 0.9f; _polyYs4(2) = cy - s0 * 0.9f
      _polyXs4(3) = cx + s0 * 0.7f; _polyYs4(3) = cy - c0 * 0.7f
      val ca = (1f - t * t) * a
      Shafts.fillFat(sb, _polyXs4, _polyYs4, 4, 1.4f, ir, ig, ib, 0.95f * ca)
      sb.fillPolygon(_polyXs4, _polyYs4, 4, mix(dr, r, 0.4f), mix(dg, g, 0.4f), mix(db, b, 0.4f), ca)
      // its lit top corner
      _polyXs3(0) = cx; _polyYs3(0) = cy
      _polyXs3(1) = _polyXs4(if (s0 < 0f) 0 else 2); _polyYs3(1) = _polyYs4(if (s0 < 0f) 0 else 2)
      _polyXs3(2) = _polyXs4(if (c0 > 0f) 3 else 1); _polyYs3(2) = _polyYs4(if (c0 > 0f) 3 else 1)
      sb.fillPolygon(_polyXs3, _polyYs3, 3, mix(dr, 1f, 0.45f), mix(dg, 1f, 0.45f), mix(db, 1f, 0.45f), ca)
      k += 1
    }
  }

  /** Tongues of the house fire licking up round its front. */
  private def flames(sb: ShapeBatch, sx: Float, sy: Float, mR: Float, rr: Float, t: Float, id: Int, tick: Int,
                     phase: Double, a: Float): Unit = {
    val fa = (1f - t * t) * a
    var f = 0
    while (f < 4) {
      val ang = f * 1.5708f + 0.3f + id * 0.5f
      val x0 = sx + Math.cos(ang).toFloat * rr * 0.9f; val y0 = sy + Math.sin(ang).toFloat * rr * 0.9f * FLAT
      val lick = 0.75f + 0.25f * Math.sin(phase * 1.7 + f * 2.1).toFloat
      val fr = mR * 0.11f + 2.4f
      val len = (mR * 0.36f + 7f) * lick
      val lean = Math.cos(ang).toFloat * 0.35f
      val ll = Math.sqrt(1f + lean * lean).toFloat
      Spirits.fire(sb, x0, y0 - fr * 0.6f, fr, lean / ll, -1f / ll, len, 0.2f, 1.2f, phase + f, true, 2.4f,
        FI_IR, FI_IG, FI_IB, 0.94f, 0.24f, 0.05f, 1f, 0.56f, 0.1f, 1f, 0.88f, 0.4f, fa)
      f += 1
    }
    // Embers rising
    var e = 0
    while (e < 3) {
      val te = loop(tick, 0.05, e / 3.0 + id * 0.17)
      val ang = e * 2.1f + id
      Shafts.glint(sb, sx + Math.cos(ang).toFloat * mR * 0.4f, sy + Math.sin(ang).toFloat * mR * 0.2f - te * mR * 0.5f,
        3f * (1f - te) + 1f, 1f, 0.7f, 0.2f, (1f - te) * a)
      e += 1
    }
  }
  private final val FI_IR = 0.36f; private final val FI_IG = 0.06f; private final val FI_IB = 0.03f

  /** Arcs of sound `)` racing out four ways. */
  private def soundArcs(sb: ShapeBatch, sx: Float, sy: Float, mR: Float, t: Float, id: Int, r: Float, g: Float, b: Float,
                        ir: Float, ig: Float, ib: Float, a: Float): Unit = {
    var k = 0
    while (k < 4) {
      val ang = k * 1.5708f + 0.785f + id * 0.3f
      val ux = Math.cos(ang).toFloat; val uy = Math.sin(ang).toFloat * FLAT
      val ul = Math.sqrt(ux * ux + uy * uy).toFloat
      val d = mR * (0.5f + 0.55f * t)
      Spirits.soundArc(sb, sx + ux * d, sy + uy * d - 6f, ux / ul, uy / ul, mR * 0.2f + 4f, 0.7f, mR * 0.04f + 2f, 2.2f,
        ir, ig, ib, mix(r, 1f, 0.5f), mix(g, 1f, 0.5f), mix(b, 1f, 0.5f), (1f - t) * a)
      k += 1
    }
  }

  /** The dark falling in: motes spiralling in to the hole; or, `souls`, souls drawn in to it in green fire. */
  private def fallIn(sb: ShapeBatch, sx: Float, sy: Float, mR: Float, t: Float, id: Int, tick: Int, r: Float, g: Float,
                     b: Float, ir: Float, ig: Float, ib: Float, a: Float, souls: Boolean): Unit = {
    var k = 0
    val nK = if (souls) 3 else 5
    while (k < nK) {
      val tk = loop(tick, 0.03, k.toDouble / nK + id * 0.13)
      val ti = 1f - tk
      val ang = k * (6.2832f / nK) + ti * 2.2f + id * 0.4f
      val d = mR * (0.2f + 0.85f * ti)
      val px = sx + Math.cos(ang).toFloat * d; val py = sy + Math.sin(ang).toFloat * d * FLAT - 6f * ti
      // The way in: toward the heart, swirling
      val ix = sx - px; val iy = sy - py
      val il = Math.max(1e-3f, Math.sqrt(ix * ix + iy * iy).toFloat)
      val ma = Math.min(1f, tk * 4f) * Math.min(1f, (1f - tk) * 5f) * a
      if (souls)
        Spirits.soul(sb, px, py, mR * 0.07f + 2.6f, -ix / il, -iy / il, ma, 0.03f, 0.16f, 0.05f, 0.7f, 1f, 0.64f)
      else {
        _pvX(0) = px; _pvY(0) = py
        _pvX(1) = px + ix / il * mR * 0.16f; _pvY(1) = py + iy / il * mR * 0.16f
        sb.strokePolylineTapered(_pvX, _pvY, 2, 1.4f, 4.4f, ir, ig, ib, 0.9f * ma, 0.9f * ma)
        sb.strokePolylineTapered(_pvX, _pvY, 2, 0.4f, 2.6f, mix(r, 1f, 0.5f), mix(g, 1f, 0.5f), mix(b, 1f, 0.5f), ma, ma)
      }
      k += 1
    }
  }

  /** Roots bursting up out of the ground: behind the ring (`front` false) and in front of it, thorned, a leaf
    * (or, where something blooms (`gr` set), a rose) on each. */
  private def roots(sb: ShapeBatch, sx: Float, sy: Float, mR: Float, t: Float, id: Int, tick: Int, r: Float, g: Float,
                    b: Float, ir: Float, ig: Float, ib: Float, gr: Float, gg: Float, gb: Float, a: Float,
                    front: Boolean): Unit = {
    val grow = Math.min(1f, 0.35f + t * 1.6f)
    var v = 0
    while (v < 6) {
      val ang = v * 1.0472f + id * 0.4f
      val sa = Math.sin(ang).toFloat
      if ((sa > 0f) == front) {
        val ca = Math.cos(ang).toFloat
        val bx = sx + ca * mR * 0.62f; val by = sy + sa * mR * 0.62f * FLAT
        val h = (mR * 0.36f + 6f) * grow * (0.8f + 0.3f * hash01(id, v))
        val sway = Math.sin(tick * 0.2 + v).toFloat * 2f
        _pvX(0) = bx - ca * 3f; _pvY(0) = by + 2f
        _pvX(1) = bx + ca * h * 0.25f + sway; _pvY(1) = by - h * 0.55f
        _pvX(2) = bx + ca * h * 0.55f + sway * 2f; _pvY(2) = by - h
        sb.strokePolylineTapered(_pvX, _pvY, 3, mR * 0.1f + 5f, 2.4f, ir, ig, ib, a, a)
        sb.strokePolylineTapered(_pvX, _pvY, 3, mR * 0.1f + 1.4f, 0.8f, r * 0.8f, g * 0.8f, b * 0.8f, a, a)
        // A thorn off its side
        val tx = mix(_pvX(0), _pvX(1), 0.6f); val ty = mix(_pvY(0), _pvY(1), 0.6f)
        _polyXs3(0) = tx - 1.6f; _polyYs3(0) = ty - 1f; _polyXs3(1) = tx + 1.6f; _polyYs3(1) = ty + 1f
        _polyXs3(2) = tx - ca * 5f - 2f; _polyYs3(2) = ty - 3f
        Shafts.fillFat(sb, _polyXs3, _polyYs3, 3, 1f, ir, ig, ib, a)
        sb.fillPolygon(_polyXs3, _polyYs3, 3, mix(r, 1f, 0.3f), mix(g, 1f, 0.3f), mix(b, 1f, 0.3f), a)
        val hx = _pvX(2); val hy = _pvY(2)
        if (gr >= 0f) {
          // A rose at its head
          val rad = mR * 0.06f + 2.6f
          sb.fillOval(hx, hy, rad + 1.4f, rad * 0.9f + 1.4f, ir, ig, ib, a, 9)
          sb.fillOval(hx, hy, rad, rad * 0.9f, gr, gg, gb, a, 9)
          sb.fillOval(hx - rad * 0.2f, hy - rad * 0.25f, rad * 0.5f, rad * 0.42f, mix(gr, 1f, 0.45f), mix(gg, 1f, 0.45f),
            mix(gb, 1f, 0.45f), a, 7)
        } else {
          // A leaf
          val lx = hx + ca * 3f; val ly = hy - 2f
          sb.fillOval(lx, ly, 4.4f, 2.4f, ir, ig, ib, a, 8)
          sb.fillOval(lx, ly, 3.4f, 1.5f, 0.46f, 0.82f, 0.3f, a, 8)
        }
      }
      v += 1
    }
  }

  /** Spikes of ice standing up round it, two-faced, behind the ring (`front` false) and in front of it. */
  private def iceSpikes(sb: ShapeBatch, sx: Float, sy: Float, mR: Float, t: Float, id: Int, tick: Int, r: Float, g: Float,
                        b: Float, ir: Float, ig: Float, ib: Float, a: Float, front: Boolean): Unit = {
    val grow = Math.min(1f, 0.3f + t * 2f)
    var k = 0
    while (k < 7) {
      val ang = k * 0.8976f + id * 0.6f
      val sa = Math.sin(ang).toFloat
      if ((sa > 0f) == front) {
        val ca = Math.cos(ang).toFloat
        val d = mR * (0.5f + 0.2f * hash01(id, k))
        val bx = sx + ca * d; val by = sy + sa * d * FLAT
        val h = (mR * 0.28f + 6f) * grow * (0.7f + 0.5f * hash01(id + 3, k))
        val wv = mR * 0.06f + 2.6f
        val tip = ca * h * 0.25f
        _polyXs3(0) = bx - wv; _polyYs3(0) = by; _polyXs3(1) = bx + wv; _polyYs3(1) = by + 1f
        _polyXs3(2) = bx + tip; _polyYs3(2) = by - h
        Shafts.fillFat(sb, _polyXs3, _polyYs3, 3, 1.8f, 0.05f, 0.14f, 0.36f, a)
        sb.fillPolygon(_polyXs3, _polyYs3, 3, 0.48f, 0.74f, 0.98f, a)
        // its lit face
        _polyXs3(1) = bx + wv * 0.1f; _polyYs3(1) = by + 0.6f
        sb.fillPolygon(_polyXs3, _polyYs3, 3, 0.88f, 0.97f, 1f, a)
        if (k == 1 || k == 4) Shafts.glint(sb, bx + tip * 0.8f, by - h * 0.8f, 3.6f + 1.4f * Math.sin(tick * 0.4 + k).toFloat,
          1f, 1f, 1f, 0.9f * a)
      }
      k += 1
    }
  }

  /** Claw marks raked across the ground round it, in threes. */
  private def claws(sb: ShapeBatch, sx: Float, sy: Float, mR: Float, rr: Float, t: Float, id: Int, r: Float, g: Float,
                    b: Float, ir: Float, ig: Float, ib: Float, a: Float): Unit = {
    val ca0 = Math.min(1f, (1f - t) * 2.5f) * a
    var s = 0
    while (s < 3) {
      val ang = s * 2.094f + id * 0.5f
      val ca = Math.cos(ang).toFloat; val saa = Math.sin(ang).toFloat
      val cx = sx + ca * mR * 0.62f; val cy = sy + saa * mR * 0.62f * FLAT
      // Three slashes across the way out, slanting
      var k = 0
      while (k < 3) {
        val off = (k - 1) * (mR * 0.08f + 3f)
        val ox = -saa * off; val oy = ca * off * FLAT
        val half = mR * 0.2f + 5f
        _pvX(0) = cx + ox - ca * half - saa * half * 0.4f; _pvY(0) = cy + oy - saa * half * FLAT - 3f
        _pvX(1) = cx + ox + ca * half * 0.1f; _pvY(1) = cy + oy - 6f
        _pvX(2) = cx + ox + ca * half + saa * half * 0.4f; _pvY(2) = cy + oy + saa * half * FLAT - 3f
        sb.strokePolylineTapered(_pvX, _pvY, 3, 2.4f, 8f, ir, ig, ib, ca0, ca0)
        sb.strokePolylineTapered(_pvX, _pvY, 3, 1f, 5f, r, g, b, ca0, ca0)
        sb.strokePolylineTapered(_pvX, _pvY, 3, 0.3f, 1.8f, mix(r, 1f, 0.75f), mix(g, 1f, 0.75f), mix(b, 1f, 0.75f), ca0, ca0)
        k += 1
      }
      s += 1
    }
  }

  /** Lightning out to its front, struck anew every few ticks, inked, white-hot down its core. */
  private def lightning(sb: ShapeBatch, sx: Float, sy: Float, mR: Float, rr: Float, tick: Int, id: Int, r: Float,
                        g: Float, b: Float, ir: Float, ig: Float, ib: Float, a: Float): Unit = {
    var z = 0
    while (z < 4) {
      val seed = (tick + id) / 3 + z * 31
      val ang = z * 1.5708f + hash2(seed, 1) * 0.5f + id * 0.3f
      val ca = Math.cos(ang).toFloat; val saa = Math.sin(ang).toFloat
      var i = 0
      while (i < 4) {
        val f = 0.15f + i * 0.3f
        val jit = if (i == 0 || i == 3) 0f else hash2(seed, i + 2) * mR * 0.1f
        _pvX(i) = sx + ca * rr * f - saa * jit; _pvY(i) = sy + (saa * rr * f + ca * jit) * FLAT - 4f
        i += 1
      }
      sb.strokePolyline(_pvX, _pvY, 4, 4.2f, ir, ig, ib, 0.9f * a)
      sb.strokePolyline(_pvX, _pvY, 4, 2.6f, r, g, b, a)
      sb.strokePolyline(_pvX, _pvY, 4, 1f, 1f, 1f, mix(b, 1f, 0.8f), a)
      Shafts.glint(sb, _pvX(3), _pvY(3), 5f, mix(r, 1f, 0.5f), mix(g, 1f, 0.5f), mix(b, 1f, 0.5f), a)
      z += 1
    }
  }

  /** The Gambler's luck: cards and coins flung up off its front, turning over as they go. */
  private def luck(sb: ShapeBatch, sx: Float, sy: Float, mR: Float, t: Float, id: Int, tick: Int, a: Float): Unit = {
    var k = 0
    while (k < 5) {
      val tk = loop(tick, 0.04, k / 5.0 + id * 0.19)
      val ang = k * 1.2566f + id * 0.7f
      val d = mR * (0.3f + 0.6f * tk)
      val px = sx + Math.cos(ang).toFloat * d
      val py = sy + Math.sin(ang).toFloat * d * FLAT - 4f * tk * (1f - tk) * mR * 0.5f
      val flip = Math.cos(tk * 9f + k).toFloat
      val ka = Math.min(1f, (1f - tk) * 3f) * a
      if ((k & 1) == 0) {
        // A coin
        val cr = mR * 0.07f + 3f
        sb.fillOval(px, py, cr * Math.abs(flip) + 1.6f, cr + 1.6f, 0.4f, 0.24f, 0.04f, ka, 10)
        sb.fillOval(px, py, cr * Math.abs(flip) + 0.2f, cr, 1f, 0.8f, 0.24f, ka, 10)
        sb.fillOval(px - cr * 0.25f * Math.abs(flip), py - cr * 0.3f, cr * 0.32f * Math.abs(flip) + 0.2f, cr * 0.26f, 1f, 0.96f,
          0.7f, ka, 6)
      } else {
        // A card, its pip red
        val cw = (mR * 0.06f + 2.8f) * Math.max(0.18f, Math.abs(flip)); val ch = mR * 0.09f + 4f
        sb.fillRect(px - cw - 1.4f, py - ch - 1.4f, cw * 2f + 2.8f, ch * 2f + 2.8f, 0.1f, 0.06f, 0.1f, ka)
        sb.fillRect(px - cw, py - ch, cw * 2f, ch * 2f, if (flip > 0f) 1f else 0.6f, if (flip > 0f) 0.98f else 0.1f,
          if (flip > 0f) 0.94f else 0.16f, ka)
        if (flip > 0f) sb.fillOval(px, py, cw * 0.5f, ch * 0.32f, 0.86f, 0.12f, 0.16f, ka, 6)
      }
      k += 1
    }
  }

  /** The Berserker's axe whirled round: two cuts sweeping round it in the ground plane, orange, inked. */
  private def spin(sb: ShapeBatch, sx: Float, sy: Float, mR: Float, tick: Int, id: Int, r: Float, g: Float, b: Float,
                   ir: Float, ig: Float, ib: Float, a: Float): Unit = {
    val sp = (tick + id * 7) * 0.45f
    var k = 0
    while (k < 2) {
      Slashes.swoosh(sb, sx, sy - 6f, sp + k * 3.1416f, 2.4f, mR * 0.74f, mR * 0.22f, FLAT, 14, 2.4f, ir, ig, ib,
        r * 0.6f, g * 0.6f, b * 0.6f, r, g, b, a, 0.34f)
      k += 1
    }
  }

  /** The Nanoswarm's: nanites spiralling out of it, inked cubes, threads of light to the near ones. */
  private def swarm(sb: ShapeBatch, sx: Float, sy: Float, mR: Float, t: Float, id: Int, tick: Int, r: Float, g: Float,
                    b: Float, ir: Float, ig: Float, ib: Float, a: Float): Unit = {
    var k = 0
    while (k < 8) {
      val tk = loop(tick, 0.035, k / 8.0 + id * 0.11)
      val ang = k * 0.785f + tk * 2.6f + id * 0.3f
      val d = mR * (0.15f + 0.85f * tk)
      val px = sx + Math.cos(ang).toFloat * d; val py = sy + Math.sin(ang).toFloat * d * FLAT - 5f - 6f * tk
      val s = mR * 0.035f + 2f
      val ka = Math.min(1f, (1f - tk) * 3f) * a
      val sp = tk * 6f + k
      val c0 = Math.cos(sp).toFloat * s; val s0 = Math.sin(sp).toFloat * s
      _polyXs4(0) = px + c0; _polyYs4(0) = py + s0 * 0.8f; _polyXs4(1) = px - s0; _polyYs4(1) = py + c0 * 0.8f
      _polyXs4(2) = px - c0; _polyYs4(2) = py - s0 * 0.8f; _polyXs4(3) = px + s0; _polyYs4(3) = py - c0 * 0.8f
      Shafts.fillFat(sb, _polyXs4, _polyYs4, 4, 1.3f, ir, ig, ib, ka)
      sb.fillPolygon(_polyXs4, _polyYs4, 4, if ((k & 1) == 0) r else mix(r, 1f, 0.5f), if ((k & 1) == 0) g else mix(g, 1f, 0.5f),
        if ((k & 1) == 0) b else mix(b, 1f, 0.5f), ka)
      if (k < 4) sb.strokeLine(sx, sy - 4f, px, py, 1f, mix(r, 1f, 0.6f), mix(g, 1f, 0.6f), mix(b, 1f, 0.6f), 0.5f * ka)
      k += 1
    }
  }
}
