package com.gridgame.client.render
package world

import com.gridgame.common.model._

import java.util.UUID
import com.gridgame.client.gl.ShapeBatch

/**
 * Raised barriers (see Barriers in the gameplay docs): noted as the entity pass meets their holders,
 * then drawn after it as walls of light along Barrier's polyline, rippling where shots struck them.
 */
private[render] final class BarrierPainter(ctx: RenderContext) {
  import ctx._
  import BarrierPainter._

  // Raised barriers met in the entity pass, drawn after it: whose, where the
  // holder is drawn (so the wall moves with the sprite, not a step ahead of it), which way it
  // faces, when it went up and comes down, and whether it is ours or an ally's
  private val MAX_BARRIERS_DRAWN = 32
  private val _barOwner = new Array[UUID](MAX_BARRIERS_DRAWN)
  private val _barWX = new Array[Double](MAX_BARRIERS_DRAWN)
  private val _barWY = new Array[Double](MAX_BARRIERS_DRAWN)
  private val _barAngle = new Array[Float](MAX_BARRIERS_DRAWN)
  private val _barRaisedAt = new Array[Long](MAX_BARRIERS_DRAWN)
  private val _barUntil = new Array[Long](MAX_BARRIERS_DRAWN)
  private val _barAlly = new Array[Boolean](MAX_BARRIERS_DRAWN)
  private var _barCount = 0

  // Screen-space scratch for one barrier: the polyline on the ground, its crest (CREST points along
  // it, each a foot on the ground and a lift above it), a quad, a ring, a ribbon, a line
  private val _barSX = new Array[Float](Barrier.POINTS)
  private val _barSY = new Array[Float](Barrier.POINTS)
  private val _footX = new Array[Float](CREST)
  private val _footY = new Array[Float](CREST)
  private val _lift = new Array[Float](CREST)
  private val _topX = new Array[Float](CREST)
  private val _topY = new Array[Float](CREST)
  private val _ribX = new Array[Float](CREST * 2)
  private val _ribY = new Array[Float](CREST * 2)
  private val _quadXs = new Array[Float](4)
  private val _quadYs = new Array[Float](4)
  private val _ringXs = new Array[Float](RING_POINTS)
  private val _ringYs = new Array[Float](RING_POINTS)
  private val _lx = new Array[Float](3)
  private val _ly = new Array[Float](3)

  // The barrier being drawn: its colour, its light, its ink, how high it stands
  private var _cr = 0f; private var _cg = 0f; private var _cb = 0f
  private var _lr = 0f; private var _lg = 0f; private var _lb = 0f
  private var _ir = 0f; private var _ig = 0f; private var _ib = 0f
  private var _h = 0f

  /** Keep a barrier to draw after the entity pass, if it is up or still fading out. */
  def note(owner: UUID, wx: Double, wy: Double, angle: Float, raisedAt: Long, until: Long,
           ally: Boolean): Unit = {
    if (raisedAt <= 0L || frameTimeMs >= until + FADE_MS.toLong || _barCount >= MAX_BARRIERS_DRAWN) return
    val i = _barCount
    _barOwner(i) = owner
    _barWX(i) = wx; _barWY(i) = wy
    _barAngle(i) = angle
    _barRaisedAt(i) = raisedAt; _barUntil(i) = until
    _barAlly(i) = ally
    _barCount += 1
  }

  /**
   * Every raised barrier, after the terrain and the entities: a wall of light standing on the ground
   * along Barrier's polyline, the line the server stops shots on, in its team's colour (ours and our
   * allies' a cool blue, everyone else's a warm red). Its sheet is deepest at its foot and fades as it
   * rises, a lattice of light shimmering across it; its crest is inked and lit, a crystal on a post
   * stands at each end, and a strip glows on the ground along its foot. It grows up out of the ground
   * as it is raised, sinks and breaks up as it drops, and where a shot strikes it flashes, cracks,
   * throws sparks and sends a ripple along its crest.
   *
   * The strip is what still shows a wall whose line runs up the screen (aimed straight left or right),
   * which this projection sees edge on; so are the posts. Every filled piece is a convex quad, a
   * ribbon or an ellipse: fillPolygon fans from vertex 0.
   */
  def draw(): Unit = {
    if (_barCount == 0) return
    beginShapes()
    var i = 0
    while (i < _barCount) {
      drawBarrier(i)
      _barOwner(i) = null
      i += 1
    }
    shapeBatch.resetModifiers()
    _barCount = 0
  }

  private def drawBarrier(i: Int): Unit = {
    val now = frameTimeMs
    val raise = clamp((now - _barRaisedAt(i)) / RAISE_MS)
    val until = _barUntil(i)
    val fade = if (now < until) 1f else clamp(1f - (now - until) / FADE_MS)
    val vis = (1f - (1f - raise) * (1f - raise)) * fade
    if (vis <= 0.01f) return
    // Up out of the ground with a little overshoot, and back down into it as it goes
    val back = raise - 1f
    val overshoot = 1f + 2.70158f * back * back * back + 1.70158f * back * back
    val h = HEIGHT * (0.15f + 0.85f * overshoot) * (0.45f + 0.55f * fade)
    _h = h

    val ally = _barAlly(i)
    _cr = if (ally) 0.22f else 1f
    _cg = if (ally) 0.60f else 0.26f
    _cb = if (ally) 1f else 0.16f
    // The same hue, lit, for the edges, where the bloom picks it up. Lit only part of the way to
    // white: bright() takes red to a pink that reads as nobody's in particular.
    _lr = if (ally) 0.66f else 1f
    _lg = if (ally) 0.9f else 0.64f
    _lb = if (ally) 1f else 0.5f
    // Its ink: the hue at its darkest, which is what carries it over snow and sand
    _ir = if (ally) 0.02f else 0.27f
    _ig = if (ally) 0.1f else 0.03f
    _ib = if (ally) 0.27f else 0.02f

    // How hard it was struck just now: the whole wall flares with the ripples; and as it goes up
    val owner = _barOwner(i)
    var flare = (1f - raise) * 0.8f
    var k = 0
    while (k < client.BARRIER_IMPACT_SLOTS) {
      if (owner.equals(client.getBarrierImpactOwner(k))) {
        val age = now - client.getBarrierImpactTime(k)
        if (age >= 0L && age < RIPPLE_MS) flare = Math.max(flare, 1f - age / RIPPLE_MS)
      }
      k += 1
    }

    // The polyline on the ground, on screen
    val hx = _barWX(i).toFloat
    val hy = _barWY(i).toFloat
    val cos = Math.cos(_barAngle(i)).toFloat
    val sin = Math.sin(_barAngle(i)).toFloat
    var p = 0
    while (p < Barrier.POINTS) {
      val px = Barrier.pointX(hx, cos, sin, p)
      val py = Barrier.pointY(hy, cos, sin, p)
      _barSX(p) = worldToScreenX(px, py).toFloat
      _barSY(p) = worldToScreenY(px, py).toFloat
      p += 1
    }
    lightSystem.addLight((_barSX(1) + _barSX(2)) * 0.5f, (_barSY(1) + _barSY(2)) * 0.5f - h * 0.5f,
      75f, _cr, _cg, _cb, (0.10f + 0.14f * flare) * vis)

    // Its crest: a point every half cell along it, on the ground, lifted by its height, a shimmer of
    // its own, and the ripples running out along it from where shots struck
    var j = 0
    while (j < CREST) {
      val s = Math.min(Barrier.SEGMENTS - 1, j / SUB)
      val u = (j - s * SUB).toFloat / SUB
      _footX(j) = _barSX(s) + (_barSX(s + 1) - _barSX(s)) * u
      _footY(j) = _barSY(s) + (_barSY(s + 1) - _barSY(s)) * u
      _lift(j) = h + SHIMMER * Math.sin(now * SHIMMER_RATE + j * 0.85).toFloat * (h / HEIGHT)
      j += 1
    }
    k = 0
    while (k < client.BARRIER_IMPACT_SLOTS) {
      if (owner.equals(client.getBarrierImpactOwner(k))) {
        val age = now - client.getBarrierImpactTime(k)
        if (age >= 0L && age < WAVE_MS) wave(client.getBarrierImpactAcross(k), age / 1000f)
      }
      k += 1
    }
    j = 0
    while (j < CREST) {
      _topX(j) = _footX(j); _topY(j) = _footY(j) - _lift(j)
      j += 1
    }

    shapeBatch.setAlphaMultiplier(vis)

    // Its footprint: a strip along the ground, each segment's own rectangle in the ground plane
    var s = 0
    while (s < Barrier.SEGMENTS) {
      val ax = Barrier.pointX(hx, cos, sin, s); val ay = Barrier.pointY(hy, cos, sin, s)
      val bx = Barrier.pointX(hx, cos, sin, s + 1); val by = Barrier.pointY(hy, cos, sin, s + 1)
      val dx = bx - ax; val dy = by - ay
      val len = Math.sqrt(dx * dx + dy * dy).toFloat
      val nx = dy / len * FOOT_CELLS; val ny = -dx / len * FOOT_CELLS
      _quadXs(0) = worldToScreenX(ax + nx, ay + ny).toFloat; _quadYs(0) = worldToScreenY(ax + nx, ay + ny).toFloat
      _quadXs(1) = worldToScreenX(bx + nx, by + ny).toFloat; _quadYs(1) = worldToScreenY(bx + nx, by + ny).toFloat
      _quadXs(2) = worldToScreenX(bx - nx, by - ny).toFloat; _quadYs(2) = worldToScreenY(bx - nx, by - ny).toFloat
      _quadXs(3) = worldToScreenX(ax - nx, ay - ny).toFloat; _quadYs(3) = worldToScreenY(ax - nx, ay - ny).toFloat
      shapeBatch.fillPolygon(_quadXs, _quadYs, 4, _cr, _cg, _cb, 0.24f + 0.15f * flare)
      s += 1
    }
    // ...and the line it stands on, inked
    shapeBatch.strokePolyline(_barSX, _barSY, Barrier.POINTS, 3.6f, _ir, _ig, _ib, 0.8f)
    shapeBatch.strokePolyline(_barSX, _barSY, Barrier.POINTS, 1.6f, _lr, _lg, _lb, 0.95f)

    // The sheet: deepest at its foot and fading as it rises, then lit again under its crest, a band
    // of light: two ribbons one over the other, never over each other (where three bands lay one
    // over another, each blended in turn)
    j = 0
    while (j < CREST) {
      _ribX(j) = _footX(j); _ribY(j) = _footY(j) - _lift(j) * BELT
      _ribX(2 * CREST - 1 - j) = _footX(j); _ribY(2 * CREST - 1 - j) = _footY(j)
      j += 1
    }
    shapeBatch.fillRibbonGradient(_ribX, _ribY, 2 * CREST,
      _cr, _cg, _cb, 0.2f + 0.12f * flare,
      _cr, _cg, _cb, 0.36f + 0.12f * flare)
    j = 0
    while (j < CREST) {
      _ribX(2 * CREST - 1 - j) = _ribX(j); _ribY(2 * CREST - 1 - j) = _ribY(j)
      _ribX(j) = _topX(j); _ribY(j) = _topY(j)
      j += 1
    }
    shapeBatch.fillRibbonGradient(_ribX, _ribY, 2 * CREST,
      _lr, _lg, _lb, 0.2f + 0.2f * flare,
      _cr, _cg, _cb, 0.18f + 0.12f * flare)

    // A lattice of light across it, a diamond's two ways, shimmering as a sheen runs along it
    val drift = ((now % LATTICE_DRIFT_MS) / LATTICE_DRIFT_MS.toFloat) * LATTICE_STEP
    val sheen = (now % SHEEN_MS) / SHEEN_MS.toFloat * (Barrier.WIDTH + 4f) - Barrier.WIDTH / 2 - 2f
    var across = -Barrier.WIDTH / 2 + drift - LATTICE_STEP
    while (across < Barrier.WIDTH / 2) {
      latticeLine(across, LATTICE_SLANT, sheen, flare)
      latticeLine(across + LATTICE_SLANT, -LATTICE_SLANT, sheen, flare)
      across += LATTICE_STEP
    }

    // A band of light climbing it now and then
    val climb = ((now % CLIMB_MS) / CLIMB_MS.toFloat)
    if (climb < 0.7f) {
      val c = climb / 0.7f
      j = 0
      while (j < CREST) { _ribX(j) = _footX(j); _ribY(j) = _footY(j) - _lift(j) * c; j += 1 }
      shapeBatch.strokePolyline(_ribX, _ribY, CREST, 1.2f, _lr, _lg, _lb, 0.45f * (1f - c))
    }

    // The crest: a glowing band, its glow soft, inked so it shows over snow, white-hot along its
    // middle, hotter as it is struck; and the same glow along its foot
    j = 0
    while (j < CREST - 1) {
      shapeBatch.strokeLineSoft(_topX(j), _topY(j), _topX(j + 1), _topY(j + 1), 5f, _cr, _cg, _cb, 0.38f + 0.3f * flare)
      j += 1
    }
    s = 0
    while (s < Barrier.SEGMENTS) {
      shapeBatch.strokeLineSoft(_barSX(s), _barSY(s), _barSX(s + 1), _barSY(s + 1), 6.5f, _cr, _cg, _cb, 0.5f)
      s += 1
    }
    shapeBatch.strokePolyline(_topX, _topY, CREST, 3.2f, _ir, _ig, _ib, 0.6f)
    shapeBatch.strokePolyline(_topX, _topY, CREST, 2.4f, _cr, _cg, _cb, 1f)
    shapeBatch.strokePolyline(_topX, _topY, CREST, 1.2f, _lr, _lg, _lb, 1f)
    shapeBatch.strokePolyline(_topX, _topY, CREST, 0.5f, 1f, 1f, 1f, 0.5f + 0.5f * flare)

    // At its ends, an edge of light from the ground to its crest and a crystal hanging over it: how
    // far it reaches, plain from any side
    edge(_footX(0), _footY(0), _lift(0), now, 0, flare)
    edge(_footX(CREST - 1), _footY(CREST - 1), _lift(CREST - 1), now, 1, flare)

    // Sparkles drifting up off its crest
    k = 0
    while (k < SPARKLES) {
      val q = ((now + k * 397L + (owner.hashCode & 0xFFFF)) % SPARKLE_MS).toFloat / SPARKLE_MS
      val c = (k * 5 + 2 + (((now + k * 397L) / SPARKLE_MS) * 3).toInt) % CREST
      val sxp = _topX(c) + (q - 0.5f) * 3f
      val syp = _topY(c) - 3f - 12f * q
      sparkle(sxp, syp, 1.6f * (1f - q * 0.5f), 1f - q)
      k += 1
    }

    // Where each recent shot struck: a flash, cracks, sparks and a ring spreading over the sheet
    k = 0
    while (k < client.BARRIER_IMPACT_SLOTS) {
      if (owner.equals(client.getBarrierImpactOwner(k))) {
        val age = now - client.getBarrierImpactTime(k)
        if (age >= 0L && age < RIPPLE_MS) drawImpact(client.getBarrierImpactAcross(k), age / RIPPLE_MS)
      }
      k += 1
    }

    // Dropping: it breaks up, shards of it flying up off its crest
    if (now >= until) {
      val q = 1f - fade
      k = 0
      while (k < SHARDS) {
        val c = SHARD_AT(k)
        val x = _topX(c) + SHARD_DX(k) * q
        val y = _topY(c) - SHARD_UP(k) * q + 8f * q * q
        shard(x, y, 1.8f, 1f - q * 0.6f)
        k += 1
      }
    }

    shapeBatch.setAlphaMultiplier(1f)
  }

  /** A ripple running out along the crest from where a shot struck it, `across` cells along it, `t`
    * seconds after: a few bumps travelling out each way, dying away with time and distance. */
  private def wave(across: Float, t: Float): Unit = {
    val front = t * WAVE_SPEED + 0.4f
    val env = 1f - t * 1000f / WAVE_MS
    var j = 0
    while (j < CREST) {
      val a = -Barrier.WIDTH / 2 + j * (Barrier.WIDTH / (CREST - 1))
      val d = Math.abs(a - across)
      if (d < front) {
        val w = WAVE_AMP * env * Math.exp(-d * 0.45).toFloat * Math.cos((front - d) * 3.2).toFloat
        _lift(j) += w * (_h / HEIGHT)
      }
      j += 1
    }
  }

  /** Where on the screen the foot of the barrier is `across` cells along it (clamped to its ends),
    * into _lx(0)/_ly(0), and how high its crest stands there into _lx(2). */
  private def footAt(across: Float): Unit = {
    val f = (Math.max(-Barrier.WIDTH / 2, Math.min(Barrier.WIDTH / 2, across)) + Barrier.WIDTH / 2) /
      Barrier.WIDTH * (CREST - 1)
    val j = Math.min(CREST - 2, f.toInt)
    val u = f - j
    _lx(0) = _footX(j) + (_footX(j + 1) - _footX(j)) * u
    _ly(0) = _footY(j) + (_footY(j + 1) - _footY(j)) * u
    _lx(2) = _lift(j) + (_lift(j + 1) - _lift(j)) * u
  }

  /** A line of the lattice up the sheet, from `across` at its foot to `across + slant` at its crest,
    * cut where it passes an end, brighter where the sheen passes. */
  private def latticeLine(across: Float, slant: Float, sheen: Float, flare: Float): Unit = {
    val half = Barrier.WIDTH / 2
    var a0 = across; var a1 = across + slant
    var f0 = 0f; var f1 = 1f
    // Cut at the ends, keeping the part on the sheet
    if (a0 < -half) { f0 = (-half - across) / slant; a0 = -half }
    if (a0 > half) { f0 = (half - across) / slant; a0 = half }
    if (a1 > half) { f1 = (half - across) / slant; a1 = half }
    if (a1 < -half) { f1 = (-half - across) / slant; a1 = -half }
    if (f1 - f0 < 0.05f || f0 >= 1f || f1 <= 0f) return
    footAt(a0); val x0 = _lx(0); val y0 = _ly(0) - _lx(2) * f0
    footAt(a1); val x1 = _lx(0); val y1 = _ly(0) - _lx(2) * f1
    val mid = (a0 + a1) * 0.5f
    val near = Math.max(0f, 1f - Math.abs(mid - sheen) * 0.7f)
    val edge = 1f - Math.abs(mid) / half
    shapeBatch.strokeLine(x0, y0, x1, y1, 1.0f, _lr, _lg, _lb,
      Math.min(1f, (0.12f + 0.14f * edge + 0.5f * near) * (1f + 0.6f * flare)))
  }

  /** An end of the barrier, from its foot (x, y) up to its crest, `lift` above the ground: an edge of
    * light, inked, and over it a crystal bobbing in the team's colour, its left face lit and a shine
    * on it, the emitter the wall hangs from. */
  private def edge(x: Float, y: Float, lift: Float, now: Long, end: Int, flare: Float): Unit = {
    val top = y - lift
    shapeBatch.strokeLine(x, y + 0.8f, x, top - 0.8f, 3.6f, _ir, _ig, _ib, 0.75f)
    shapeBatch.strokeLine(x, y, x, top, 2f, _lr, _lg, _lb, 1f)
    shapeBatch.strokeLine(x, y, x, top, 0.6f, 1f, 1f, 1f, 0.6f + 0.4f * flare)
    val bob = 1.1f * Math.sin(now * 0.004 + end * 2.1).toFloat
    val cy = top - 7.5f + bob * (lift / HEIGHT)
    gem(x, cy, 4.2f, 6.3f, _ir, _ig, _ib, 1f)
    gem(x, cy, 3f, 4.9f, _cr, _cg, _cb, 1f)
    _quadXs(0) = x; _quadYs(0) = cy - 4.9f
    _quadXs(1) = x; _quadYs(1) = cy + 4.9f
    _quadXs(2) = x - 3f; _quadYs(2) = cy
    shapeBatch.fillPolygon(_quadXs, _quadYs, 3, _lr, _lg, _lb, 1f)
    shapeBatch.fillOval(x - 1.0f, cy - 1.5f, 0.6f, 1.2f, 1f, 1f, 1f, 0.7f + 0.3f * flare, 6)
  }

  private def gem(x: Float, y: Float, rx: Float, ry: Float, r: Float, g: Float, b: Float, a: Float): Unit = {
    _quadXs(0) = x; _quadYs(0) = y - ry
    _quadXs(1) = x + rx; _quadYs(1) = y
    _quadXs(2) = x; _quadYs(2) = y + ry
    _quadXs(3) = x - rx; _quadYs(3) = y
    shapeBatch.fillPolygon(_quadXs, _quadYs, 4, r, g, b, a)
  }

  /** A sparkle: a little four-pointed star of light, `s` across, at `a`. */
  private def sparkle(x: Float, y: Float, s: Float, a: Float): Unit = {
    gem(x, y, s * 0.45f, s * 1.5f, _lr, _lg, _lb, a)
    gem(x, y, s * 1.3f, s * 0.4f, 1f, 1f, 1f, a)
  }

  /** A shard of the barrier breaking up: a sliver, inked on its underside. */
  private def shard(x: Float, y: Float, s: Float, a: Float): Unit = {
    _quadXs(0) = x - s; _quadYs(0) = y + s * 0.6f
    _quadXs(1) = x + s * 0.4f; _quadYs(1) = y - s * 1.2f
    _quadXs(2) = x + s; _quadYs(2) = y + s * 0.9f
    shapeBatch.fillPolygon(_quadXs, _quadYs, 3, _ir, _ig, _ib, 0.7f * a)
    _quadXs(0) = x - s * 0.7f; _quadYs(0) = y + s * 0.3f
    _quadXs(1) = x + s * 0.3f; _quadYs(1) = y - s * 0.9f
    _quadXs(2) = x + s * 0.6f; _quadYs(2) = y + s * 0.5f
    shapeBatch.fillPolygon(_quadXs, _quadYs, 3, _lr, _lg, _lb, a)
  }

  /** Where a shot struck the sheet, `across` cells along it, `t` of the way through: a flash shrinking
    * away, cracks running out from it in the sheet's plane, sparks thrown off its face, and a ring
    * spreading over the sheet. */
  private def drawImpact(across: Float, t: Float): Unit = {
    // The segment it struck, and the wall's direction on screen there, in px per cell along it
    var s = 0
    while (s < Barrier.SEGMENTS - 1 && across > Barrier.localA(s + 1)) s += 1
    val span = Barrier.localA(s + 1) - Barrier.localA(s)
    val tx = (_barSX(s + 1) - _barSX(s)) / span
    val ty = (_barSY(s + 1) - _barSY(s)) / span
    footAt(across)
    val cx = _lx(0)
    val cy = _ly(0) - _lx(2) * 0.5f
    val h = _h
    val fadeOut = 1f - t
    val n = RING_POINTS
    // The flash where it struck, gone in the first half of the ripple
    if (t < 0.5f) {
      val f = 1f - t * 2f
      var j = 0
      while (j < n) {
        val c = ShapeBatch.getCos(n, j) * (0.55f * f + 0.2f)
        _ringXs(j) = cx + tx * c
        _ringYs(j) = cy + ty * c - ShapeBatch.getSin(n, j) * h * (0.45f * f + 0.1f)
        j += 1
      }
      shapeBatch.fillPolygon(_ringXs, _ringYs, n, 1f, 1f, 1f, 0.85f * f)
    }
    // Cracks in the sheet, running out from it: in its plane, along it and up it
    val grow = Math.min(1f, t * 5f)
    var k = 0
    while (k < CRACKS) {
      var j = 0
      while (j < 3) {
        val a = CRACK_A(k * 3 + j) * grow
        val z = CRACK_Z(k * 3 + j) * grow * (h / HEIGHT)
        _ringXs(j) = cx + tx * a
        _ringYs(j) = cy + ty * a - z
        j += 1
      }
      shapeBatch.strokePolyline(_ringXs, _ringYs, 3, 1.1f, 1f, 1f, 1f, 0.9f * fadeOut)
      k += 1
    }
    // Sparks thrown off its face, falling
    k = 0
    while (k < IMPACT_SPARKS) {
      val d = 4f + 22f * t
      val x = cx + SPARK_DX(k) * d
      val y = cy + SPARK_DY(k) * d + 26f * t * t
      shapeBatch.strokeLine(x, y, x - SPARK_DX(k) * 3.5f, y - SPARK_DY(k) * 3.5f, 1.3f, _lr, _lg, _lb, fadeOut)
      k += 1
    }
    // The ring, inked
    val along = 0.3f + 1.3f * t
    val up = h * (0.2f + 0.32f * t)
    var j = 0
    while (j < n) {
      val c = ShapeBatch.getCos(n, j) * along
      _ringXs(j) = cx + tx * c
      _ringYs(j) = cy + ty * c - ShapeBatch.getSin(n, j) * up
      j += 1
    }
    shapeBatch.strokePolygon(_ringXs, _ringYs, n, 1.4f + 2.2f * fadeOut, _ir, _ig, _ib, 0.6f * fadeOut)
    shapeBatch.strokePolygon(_ringXs, _ringYs, n, 0.7f + 1.4f * fadeOut, _lr, _lg, _lb, 0.95f * fadeOut)
  }

  def beginFrame(): Unit = _barCount = 0
}

private[render] object BarrierPainter {
  /** How tall the sheet stands, in units, and how long it takes to go up and to come down. */
  private val HEIGHT = 22f
  private val RAISE_MS = 140f
  private val FADE_MS = 200f
  /** How long a shot's mark on it lasts: its flash, cracks, sparks and ring; and its ripple. */
  private val RIPPLE_MS = 320f
  private val WAVE_MS = 520L

  // Half the width of the strip it glows in along the ground, in cells
  private val FOOT_CELLS = 0.2f

  // Its crest: a point every half cell along it (SUB to a piece), a shimmer up and down it of this
  // many units at this rate, and a ripple from a shot of this height running out at this pace
  private val SUB = 4
  val CREST: Int = Barrier.SEGMENTS * SUB + 1
  // How far up the sheet it is deepest at its foot fading to, before it lights again under its crest
  private val BELT = 0.55f
  private val SHIMMER = 0.7f
  private val SHIMMER_RATE = 0.006
  private val WAVE_AMP = 3.6f
  private val WAVE_SPEED = 9f

  // Its lattice: a line every LATTICE_STEP cells along it each way, leaning LATTICE_SLANT cells from
  // foot to crest, drifting along it; and the sheen running along it, and the band climbing it
  private val LATTICE_STEP = 0.75f
  private val LATTICE_SLANT = 0.75f
  private val LATTICE_DRIFT_MS = 2400L
  private val SHEEN_MS = 1700L
  private val CLIMB_MS = 1400L

  private val SPARKLES = 3
  private val SPARKLE_MS = 900L

  // A shot's mark: its ring, its cracks (three points each, along it in cells and up it in units),
  // and its sparks (which way each flies on the screen)
  private val RING_POINTS = 14
  private val CRACKS = 5
  private val CRACK_A: Array[Float] = Array(0f, 0.55f, 0.8f, 0f, -0.5f, -0.95f, 0f, 0.25f, 0.6f, 0f, -0.3f, -0.4f,
    0f, 0.6f, 1.1f)
  private val CRACK_Z: Array[Float] = Array(0f, 3.5f, 4.5f, 0f, 2.5f, 6f, 0f, -4.5f, -6.5f, 0f, -3f, -7.5f, 0f, -1f, 1.5f)
  private val IMPACT_SPARKS = 6
  private val SPARK_DX: Array[Float] = Array.tabulate(IMPACT_SPARKS)(k => Math.cos(0.4 + k * 1.05).toFloat)
  private val SPARK_DY: Array[Float] = Array.tabulate(IMPACT_SPARKS)(k => Math.sin(0.4 + k * 1.05).toFloat * 0.8f - 0.3f)

  // Breaking up: which crest point each shard flies from, how far across and up
  private val SHARDS = 8
  private val SHARD_AT: Array[Int] = Array.tabulate(SHARDS)(k => (k * (CREST - 1)) / (SHARDS - 1))
  private val SHARD_DX: Array[Float] = Array.tabulate(SHARDS)(k => (k - (SHARDS - 1) / 2f) * 2.5f)
  private val SHARD_UP: Array[Float] = Array.tabulate(SHARDS)(k => 14f + (k * 7 % 5) * 3f)
}
