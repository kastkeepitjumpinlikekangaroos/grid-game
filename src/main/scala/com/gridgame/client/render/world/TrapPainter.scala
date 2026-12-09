package com.gridgame.client.render
package world

import com.gridgame.common.model._

/**
 * Traps on the ground and going off, drawn flat in the ground pass so the walls in front of them cover
 * them (design/traps.md, *Drawn*; render/CLAUDE.md, *A trap reads on every ground*).
 *
 * Every kind fills most of its cell, drawn as the items are: inked round its whole silhouette in a dark
 * version of its own colour, each part in flat tones with a hard shadow away from the light (the upper
 * left) and a rim of light toward it, a hard white shine on what is hard or wet, on a dark seat of
 * ground, with something bright on it. The ink and the seat carry it over snow and sand, the bright
 * part over the dark floors. And something on it lives (a blink, a flicker, a breath, a twitch, a glint
 * now and then), because a still decal on a busy ground is the last thing the eye finds. It pops onto
 * the ground as it lands; ours and our allies' are drawn plainly and send a ring out over the ground
 * they watch as they arm and every few seconds after; everyone else's are drawn at half strength,
 * there to be found by their outline and by the glint that catches on them now and then.
 *
 * Every shape's local geometry that doesn't move (a tooth, a spring, the sigils) is worked out once, in
 * the companion; a frame only moves it to where the trap is.
 */
private[render] final class TrapPainter(ctx: RenderContext) {
  import ctx._
  import TrapPainter._

  // Scratch for one trap's polygons and polylines: a tooth, a flame, a leg, the web's spiral
  private val _xs = new Array[Float](SPIRAL_POINTS)
  private val _ys = new Array[Float](SPIRAL_POINTS)

  // What the traps add to the additive pass after them all — a rune's glow, a diode lit, a glint —
  // so the blend is switched once a frame rather than once a trap
  private val _gStar = new Array[Boolean](MAX_GLOWS)
  private val _gX = new Array[Float](MAX_GLOWS)
  private val _gY = new Array[Float](MAX_GLOWS)
  private val _gRx = new Array[Float](MAX_GLOWS)
  private val _gRy = new Array[Float](MAX_GLOWS)
  private val _gR = new Array[Float](MAX_GLOWS)
  private val _gG = new Array[Float](MAX_GLOWS)
  private val _gB = new Array[Float](MAX_GLOWS)
  private val _gA = new Array[Float](MAX_GLOWS)
  private var _glows = 0

  // The trap being drawn: its colour, its ink, how plainly it is drawn, and its glint (how far
  // through it is, 0 to 1, and how bright: 0 while there is none)
  private var _r = 0f; private var _g = 0f; private var _b = 0f
  private var _ir = 0f; private var _ig = 0f; private var _ib = 0f
  private var _alpha = 1f
  private var _glintT = 0f
  private var _glintA = 0f
  // How much it has popped onto the ground (1 once it has settled), which a kind that squashes
  // and stretches of its own (the pod) folds into its own
  private var _pop = 1f

  @inline private def onScreen(sx: Float, sy: Float): Boolean =
    sx > -60f && sx < canvasW + 60f && sy > -60f && sy < canvasH + 60f

  /**
   * Traps on the ground and traps going off, drawn flat in the ground pass: a wall in front of
   * one covers it when the depth pass draws that wall, with nothing asked of EntityCollector.
   */
  def draw(): Unit = {
    val traps = client.getTraps
    val effects = client.getTrapEffects
    if (traps.isEmpty && effects.isEmpty) return
    val now = frameTimeMs
    beginShapes()

    if (!traps.isEmpty) {
      _glows = 0
      val iter = traps.values().iterator()
      while (iter.hasNext) {
        val trap = iter.next()
        val sx = worldToScreenX(trap.x, trap.y).toFloat
        val sy = worldToScreenY(trap.x, trap.y).toFloat
        if (onScreen(sx, sy)) drawTrap(trap, sx, sy, now)
      }
      shapeBatch.setAlphaMultiplier(1f)
      if (_glows > 0) drawGlows()
    }

    if (!effects.isEmpty) {
      _glows = 0
      val iter = effects.entrySet().iterator()
      while (iter.hasNext) {
        val entry = iter.next()
        val data = entry.getValue
        val elapsed = now - data(0)
        if (elapsed > TRAP_EFFECT_MS) iter.remove()
        else {
          val wx = data(1) / 1000.0
          val wy = data(2) / 1000.0
          val sx = worldToScreenX(wx, wy).toFloat
          val sy = worldToScreenY(wx, wy).toFloat
          if (onScreen(sx, sy)) drawTrapEffect(data(3).toByte, sx, sy, Math.max(0f, elapsed / TRAP_EFFECT_MS))
        }
      }
      shapeBatch.setAlphaMultiplier(1f)
      if (_glows > 0) drawGlows()
    }
  }

  private def drawTrap(trap: Trap, sx0: Float, sy: Float, now: Long): Unit = {
    val tDef = trap.defn
    if (tDef == null) return
    val friendly = client.isFriendlyTrap(trap)
    val arming = !trap.isArmed(now)
    var a = if (friendly) 1f else ENEMY_TRAP_ALPHA
    // Dimmer while it is still arming, and fading out as its time runs out
    if (arming) a *= ARMING_ALPHA
    val left = trap.expiresAt - now
    val fade = if (left < TRAP_FADE_MS) Math.max(0f, left / TRAP_FADE_MS) else 1f
    a *= fade
    if (a <= 0.01f) return
    _alpha = a

    intToRGB(tDef.colorRGB)
    _r = _rgb_r; _g = _rgb_g; _b = _rgb_b
    // Its ink: a dark version of its own colour, as a character's outline is
    _ir = _r * INK + 0.02f; _ig = _g * INK + 0.02f; _ib = _b * INK + 0.03f

    // The glint that catches on it now and then: on an armed trap only, and on an enemy's brighter
    // than the trap itself, since it is how one is found
    _glintA = 0f
    if (!arming) {
      val gp = (now + offset(trap.id, GLINT_PERIOD_MS)) % GLINT_PERIOD_MS
      if (gp < GLINT_MS) {
        _glintT = gp.toFloat / GLINT_MS
        _glintA = Math.sin(Math.PI * _glintT).toFloat * fade * (if (friendly) 1f else ENEMY_GLINT_ALPHA)
      }
    }

    // Landing: it pops onto the ground, a little past its size and back, kicking up a puff of dust
    val landed = (now - (trap.armedAt - tDef.armDelayMs)).toFloat
    _pop = if (landed >= POP_MS || landed < 0f) 1f else popAt(landed / POP_MS)
    // A bear trap's jaws give a shiver now and then, a spring under tension
    val sx = if (tDef.kind == TrapKind.JAWS && !arming) sx0 + shiver(now, trap.id) else sx0

    shapeBatch.setAlphaMultiplier(a)
    // Its seat: a patch of darker ground under it, which is what lifts it off snow and sand
    shapeBatch.fillOvalSoft(sx0, sy + 1.6f, 20.5f * _pop, 10f * _pop, _ir * 0.45f, _ig * 0.45f, _ib * 0.45f,
      0.5f, 0f, 16)

    // The ground it watches, sent out as a ring as it arms and every few seconds after: ours only
    if (friendly && !arming) {
      val since = now - trap.armedAt
      val p = (since % PING_PERIOD_MS).toFloat / PING_MS
      if (p < 1f) ping(sx0, sy, tDef.triggerRadius, p)
      // and the click of it arming: a star of light as the ring sets out the first time
      if (since < CLICK_MS) defer(star = true, sx0, sy - 4f, CLICK_LEN, 0f, lit(_r), lit(_g), lit(_b),
        (1f - since.toFloat / CLICK_MS) * a)
    }
    if (landed >= 0f && landed < DUST_MS) dust(sx0, sy, landed / DUST_MS)

    if (_pop != 1f && tDef.kind != TrapKind.POD) shapeBatch.setScaleAbout(sx, sy, _pop)
    tDef.kind match {
      case TrapKind.JAWS => drawJawTrap(sx, sy)
      case TrapKind.MINE => drawMineTrap(sx, sy, now, trap.id)
      case TrapKind.POD  => drawPodTrap(sx, sy, now, trap.id)
      case TrapKind.RUNE => drawRuneTrap(sx, sy, now, trap.id, tDef.id == TrapType.FIRE_RUNE)
      case _             => drawWebTrap(sx, sy, now, trap.id)
    }
    if (shapeBatch.transformed) shapeBatch.setScaleAbout(sx, sy, 1f)

    // Arming: a ring closing on it. Nothing is going to happen until it has finished.
    if (arming) {
      val armT = 1f - (trap.armedAt - now).toFloat / Math.max(1, tDef.armDelayMs)
      val rx = ARM_RING_FROM - (ARM_RING_FROM - ARM_RING_TO) * armT
      val ra = 0.35f + 0.65f * armT
      shapeBatch.strokeOval(sx0, sy, rx, rx * 0.5f, 3.4f, _ir, _ig, _ib, 0.55f * ra, 32)
      shapeBatch.strokeOval(sx0, sy, rx, rx * 0.5f, 1.5f, lit(_r), lit(_g), lit(_b), 0.95f * ra, 32)
    }
  }

  /** A ring running out from the trap to the edge of the ground it watches (`radius` cells), over
    * the fraction `p` of its run: a circle on the ground is an ellipse twice as wide as it is tall. */
  private def ping(sx: Float, sy: Float, radius: Float, p: Float): Unit = {
    val to = radius * HW * SQRT2
    val rx = PING_FROM + (to - PING_FROM) * (1f - (1f - p) * (1f - p))
    val fa = (1f - p) * (1f - p * 0.5f)
    shapeBatch.strokeOval(sx, sy, rx, rx * 0.5f, 3.4f, _ir, _ig, _ib, 0.32f * fa, 40)
    shapeBatch.strokeOval(sx, sy, rx, rx * 0.5f, 1.6f, lit(_r), lit(_g), lit(_b), 0.9f * fa, 40)
  }

  /** The dust it kicks up landing, `t` of the way through: four puffs going out and up, fading. */
  private def dust(sx: Float, sy: Float, t: Float): Unit = {
    val f = 1f - t
    var k = 0
    while (k < 4) {
      val d = 9f + 12f * t
      val px = sx + DUST_COS(k) * d
      val py = sy + DUST_SIN(k) * d * 0.5f - 5f * t
      val rr = 2.6f + 3.2f * t
      shapeBatch.fillOval(px, py, rr + 0.9f, rr * 0.72f + 0.9f, _ir, _ig, _ib, 0.3f * f, 10)
      shapeBatch.fillOval(px - 0.4f, py - 0.4f, rr, rr * 0.72f, 0.9f, 0.86f, 0.78f, 0.55f * f, 10)
      k += 1
    }
  }

  /** A bear trap: an iron ring of jaws standing open round the plate, lit along its far side and
    * thick enough to cast its own edge, big white teeth all round pointing in at whatever steps on
    * the plate, a coiled spring at either side and the hinges where the jaws meet. */
  private def drawJawTrap(sx: Float, sy: Float): Unit = {
    val r = _r; val g = _g; val b = _b
    // Its chain, off its right hinge to a stake driven into the ground, a link over the next
    var c = 0
    while (c < CHAIN_LINKS) {
      val lx = sx + CHAIN_X(c); val ly = sy + CHAIN_Y(c)
      shapeBatch.fillOval(lx, ly, 2.2f, 1.6f, _ir, _ig, _ib, 1f, 8)
      shapeBatch.fillOval(lx - 0.2f, ly - 0.2f, 1.4f, 0.9f, r * 0.75f, g * 0.75f, b * 0.75f, 1f, 6)
      shapeBatch.fillOval(lx, ly, 0.7f, 0.4f, _ir, _ig, _ib, 1f, 6)
      c += 1
    }
    // the stake's head, driven in flush with the ground
    shapeBatch.fillOval(sx + STAKE_X, sy + STAKE_Y, 2.4f, 1.6f, _ir, _ig, _ib, 1f, 8)
    shapeBatch.fillOval(sx + STAKE_X - 0.3f, sy + STAKE_Y - 0.3f, 1.4f, 0.8f, lit(r), lit(g), lit(b), 1f, 6)
    // The springs, under the ends of the jaws: a coil, inked, its turns lit
    var side = -1f
    while (side <= 1f) {
      val x0 = sx + side * 12.6f; val x1 = sx + side * 19f
      shapeBatch.strokeLine(x0, sy + 0.5f, x1, sy + 0.5f, 4.6f, _ir, _ig, _ib, 1f)
      shapeBatch.strokeLine(x0, sy + 0.5f, x1, sy + 0.5f, 2.2f, r * 0.55f, g * 0.55f, b * 0.55f, 1f)
      var j = 0
      while (j < SPRING_COILS) {
        val cx = sx + side * SPRING_X(j)
        shapeBatch.strokeLine(cx - side * 0.5f, sy - 1.9f, cx + side * 0.5f, sy + 2.9f, 1.9f, _ir, _ig, _ib, 1f)
        shapeBatch.strokeLine(cx - side * 0.5f, sy - 1.4f, cx + side * 0.4f, sy + 2.3f, 0.8f, lit(r), lit(g), lit(b), 1f)
        j += 1
      }
      side += 2f
    }
    // Its silhouette, inked, and the ring's own edge below its top, in shade
    shapeBatch.fillOval(sx, sy + 0.9f, JAW_OUT_X + 1.4f, JAW_OUT_Y + 2.1f, _ir, _ig, _ib, 1f, 24)
    shapeBatch.fillOval(sx, sy + 1.6f, JAW_OUT_X, JAW_OUT_Y, r * 0.4f, g * 0.38f, b * 0.38f, 1f, 24)
    // The top of the ring: the far jaw in the light, the near one a step darker, a dark seam where they
    // meet, and the pit between them dark
    shapeBatch.fillArcBand(sx, sy, JAW_IN_X, JAW_IN_Y, JAW_OUT_X, JAW_OUT_Y, PI, PI, 14, r, g, b, 1f, 1f)
    shapeBatch.fillArcBand(sx, sy, JAW_IN_X, JAW_IN_Y, JAW_OUT_X, JAW_OUT_Y, 0f, PI, 14,
      r * 0.62f, g * 0.6f, b * 0.6f, 1f, 1f)
    // where the two jaws meet, a dark seam either side
    shapeBatch.strokeLine(sx - JAW_OUT_X, sy, sx - JAW_IN_X, sy, 1.2f, _ir, _ig, _ib, 1f)
    shapeBatch.strokeLine(sx + JAW_IN_X, sy, sx + JAW_OUT_X, sy, 1.2f, _ir, _ig, _ib, 1f)
    shapeBatch.fillOval(sx, sy, JAW_IN_X, JAW_IN_Y, _ir * 1.3f, _ig * 1.3f, _ib * 1.3f, 1f, 20)
    // The light along the far jaw's back, and a hard shine on it
    shapeBatch.strokeArc(sx, sy, JAW_OUT_X - 1.1f, JAW_OUT_Y - 0.6f, PI * 1.06f, PI * 0.74f, 1.3f,
      lit(r), lit(g), lit(b), 1f, 8)
    shapeBatch.strokeArc(sx, sy, JAW_OUT_X - 1.2f, JAW_OUT_Y - 0.7f, PI * 1.22f, PI * 0.16f, 1.4f,
      1f, 1f, 1f, 1f, 2)
    // The plate, in rust red: a colour no ground has; dark below, lit above, a shine
    shapeBatch.fillOval(sx, sy + 0.3f, 5.6f, 3.0f, _ir, _ig, _ib, 1f, 16)
    shapeBatch.fillOval(sx, sy + 0.3f, 4.5f, 2.2f, 0.62f, 0.2f, 0.12f, 1f, 16)
    shapeBatch.fillOval(sx - 0.5f, sy - 0.1f, 3.6f, 1.6f, 0.86f, 0.33f, 0.2f, 1f, 8)
    shapeBatch.fillOval(sx - 1.5f, sy - 0.7f, 1.3f, 0.55f, 1f, 0.86f, 0.78f, 1f, 6)
    // Fangs along both jaws, big and small by turns, pointing in: white over their ink, so they read
    // on the dark floors and the ink on snow
    var i = 0
    while (i < TEETH) {
      tri(sx, sy, TOOTH_INK, i, _ir, _ig, _ib, 1f)
      i += 1
    }
    i = 0
    while (i < TEETH) {
      tri(sx, sy, TOOTH, i, 0.98f, 0.97f, 0.94f, 1f)
      i += 1
    }
    // The hinges where the jaws meet: a bolt each
    shapeBatch.fillOval(sx - JAW_OUT_X + 0.2f, sy, 2.7f, 2.1f, _ir, _ig, _ib, 1f, 8)
    shapeBatch.fillOval(sx + JAW_OUT_X - 0.2f, sy, 2.7f, 2.1f, _ir, _ig, _ib, 1f, 8)
    shapeBatch.fillOval(sx - JAW_OUT_X - 0.1f, sy - 0.3f, 1.5f, 1.05f, lit(r), lit(g), lit(b), 1f, 6)
    shapeBatch.fillOval(sx + JAW_OUT_X - 0.5f, sy - 0.3f, 1.5f, 1.05f, lit(r), lit(g), lit(b), 1f, 6)
    // The glint runs along the far jaw's back
    if (_glintA > 0f) {
      val ang = PI * (1.18f + 0.64f * _glintT)
      glint(sx + (JAW_OUT_X - 0.9f) * Math.cos(ang).toFloat, sy + (JAW_OUT_Y - 0.5f) * Math.sin(ang).toFloat, 1f, 1f, 0.95f)
    }
  }

  /** Triangle `i` of a table of triangles (x, y three times each), at (sx, sy). */
  private def tri(sx: Float, sy: Float, table: Array[Float], i: Int, r: Float, g: Float, b: Float, a: Float): Unit = {
    val o = i * 6
    _xs(0) = sx + table(o); _ys(0) = sy + table(o + 1)
    _xs(1) = sx + table(o + 2); _ys(1) = sy + table(o + 3)
    _xs(2) = sx + table(o + 4); _ys(2) = sy + table(o + 5)
    shapeBatch.fillPolygon(_xs, _ys, 3, r, g, b, a)
  }

  /** A mine: a squat cased charge, inked, its side in shade and its top in the light, a hazard band
    * round its top, rivets round its rim, and a domed fuse in the middle whose red diode blinks. */
  private def drawMineTrap(sx: Float, sy: Float, now: Long, id: Int): Unit = {
    val r = _r; val g = _g; val b = _b
    val top = sy - MINE_LIFT
    val foot = sy + 2f
    // The casing's outline: its foot, its sides and its top, all inked as one
    shapeBatch.fillOval(sx, foot, MINE_RX + 1.4f, MINE_RY + 1.4f, _ir, _ig, _ib, 1f, 22)
    shapeBatch.fillRect(sx - MINE_RX - 1.4f, top, (MINE_RX + 1.4f) * 2f, foot - top, _ir, _ig, _ib, 1f)
    shapeBatch.fillOval(sx, top, MINE_RX + 1.4f, MINE_RY + 1.4f, _ir, _ig, _ib, 1f, 22)
    // Its side: in shade, the light thrown back along its foot on the left, darkest on the right
    shapeBatch.fillOval(sx, foot, MINE_RX, MINE_RY, r * 0.45f, g * 0.4f, b * 0.42f, 1f, 22)
    shapeBatch.fillRect(sx - MINE_RX, top, MINE_RX * 2f, foot - top, r * 0.45f, g * 0.4f, b * 0.42f, 1f)
    shapeBatch.fillArcBand(sx, foot, MINE_RX - 3.2f, MINE_RY - 1.6f, MINE_RX, MINE_RY, PI * 0.56f, PI * 0.36f, 4,
      r * 0.72f, g * 0.6f, b * 0.6f, 1f, 0.2f)
    shapeBatch.fillArcBand(sx, foot, MINE_RX - 4f, MINE_RY - 2f, MINE_RX, MINE_RY, PI * 0.02f, PI * 0.36f, 4,
      r * 0.26f, g * 0.22f, b * 0.24f, 0.3f, 1f)
    shapeBatch.fillRect(sx + MINE_RX - 3.2f, top, 3.2f, foot - top, r * 0.3f, g * 0.25f, b * 0.27f, 1f)
    // Its top, in the light, with a lit rim to the upper left
    shapeBatch.fillOval(sx, top, MINE_RX, MINE_RY, r * 0.92f, g * 0.88f, b * 0.86f, 1f, 24)
    shapeBatch.strokeArc(sx, top, MINE_RX - 0.9f, MINE_RY - 0.55f, PI * 1.02f, PI * 0.62f, 1.3f,
      lit(r), lit(g), lit(b), 1f, 7)
    // The hazard band: yellow and black, the colours every ground was chosen not to be
    shapeBatch.fillArcBand(sx, top, HAZ_IN_X, HAZ_IN_Y, HAZ_OUT_X, HAZ_OUT_Y, 0f, PI * 2f, 16,
      0.1f, 0.08f, 0.07f, 1f, 1f)
    var k = 0
    while (k < HAZARD_STRIPES) {
      shapeBatch.fillArcBand(sx, top, HAZ_IN_X + 0.4f, HAZ_IN_Y + 0.2f, HAZ_OUT_X - 0.4f, HAZ_OUT_Y - 0.2f,
        (k + 0.25f) * PI * 2f / HAZARD_STRIPES, PI / HAZARD_STRIPES, 2, 1f, 0.82f, 0.14f, 1f, 1f)
      k += 1
    }
    // Rivets round its rim
    k = 0
    while (k < RIVETS) {
      val rx = sx + RIVET_X(k); val ry = top + RIVET_Y(k)
      shapeBatch.fillOval(rx, ry, 0.9f, 0.65f, _ir, _ig, _ib, 1f, 6)
      k += 1
    }
    // The fuse in the middle: a steel dome, lit at its top left
    shapeBatch.fillOval(sx, top - 0.6f, 5.6f, 3.2f, _ir, _ig, _ib, 1f, 12)
    shapeBatch.fillOval(sx, top - 0.6f, 4.5f, 2.4f, 0.4f, 0.41f, 0.46f, 1f, 12)
    shapeBatch.fillOval(sx - 0.6f, top - 1.1f, 3.5f, 1.7f, 0.62f, 0.64f, 0.7f, 1f, 8)
    shapeBatch.fillOval(sx - 1.6f, top - 1.7f, 1.2f, 0.5f, 0.95f, 0.96f, 1f, 1f, 6)
    // The diode on it: lit for a fifth of every beat, which is what reads as blinking rather than
    // pulsing. The blink is a mine's glint
    val on = (now + offset(id, BLINK_PERIOD_MS)) % BLINK_PERIOD_MS < BLINK_ON_MS
    val dy = top - 2.4f
    shapeBatch.fillOval(sx + 0.8f, dy, 2.3f, 1.8f, _ir, _ig, _ib, 1f, 8)
    if (on) {
      shapeBatch.fillOval(sx + 0.8f, dy, 1.6f, 1.15f, 1f, 0.36f, 0.24f, 1f, 8)
      shapeBatch.fillOval(sx + 0.4f, dy - 0.35f, 0.7f, 0.45f, 1f, 0.95f, 0.9f, 1f, 6)
      glow(sx + 0.8f, dy, 11f, 6.5f, 1f, 0.25f, 0.15f, 0.7f)
      if (projectileLights) lightSystem.addLight(sx, dy, 60f, 1f, 0.3f, 0.2f, 0.35f * _alpha)
    } else {
      shapeBatch.fillOval(sx + 0.8f, dy, 1.6f, 1.15f, 0.42f, 0.07f, 0.06f, 1f, 8)
      shapeBatch.fillOval(sx + 0.4f, dy - 0.35f, 0.6f, 0.4f, 0.85f, 0.45f, 0.42f, 1f, 6)
    }
  }

  /** A spore pod: a swollen, glossy sac of three lobes breathing on a slick of its own slime, warts
    * on its skin, puffing spores from the glowing split at its top and now and then a burst of them. */
  private def drawPodTrap(sx: Float, sy: Float, now: Long, id: Int): Unit = {
    val r = _r; val g = _g; val b = _b
    // The slick it sits in, wet along its far edge
    shapeBatch.fillOval(sx, sy + 1.4f, 17f * _pop, 8.2f * _pop, _ir, _ig, _ib, 0.6f, 22)
    shapeBatch.strokeArc(sx, sy + 1.4f, 15.6f * _pop, 7.4f * _pop, PI * 1.1f, PI * 0.7f, 1.2f,
      lit(r), lit(g), lit(b), 0.75f, 10)
    // It breathes: swelling up and settling about its foot, squashing as it settles
    val breath = Math.sin(2 * Math.PI * cycle(now, id, BREATH_MS)).toFloat
    shapeBatch.setStretchAbout(sx, sy + 2f, 0f, 1f, (1f + 0.07f * breath) * _pop, (1f - 0.03f * breath) * _pop)
    // Three lobes, inked round as one, each in shade with its lit side up and to the left
    shapeBatch.fillOval(sx - 6.4f, sy + 0.5f, 8.8f, 6.7f, _ir, _ig, _ib, 1f, 16)
    shapeBatch.fillOval(sx + 6.6f, sy + 0.9f, 8.6f, 6.5f, _ir, _ig, _ib, 1f, 16)
    shapeBatch.fillOval(sx, sy - 2.6f, 13.2f, 9.7f, _ir, _ig, _ib, 1f, 22)
    lobe(sx - 6.4f, sy + 0.5f, 7.4f, 5.4f, r * 0.84f, g * 0.84f, b * 0.7f)
    lobe(sx + 6.6f, sy + 0.9f, 7.2f, 5.2f, r * 0.8f, g * 0.8f, b * 0.68f)
    shapeBatch.fillOval(sx, sy - 2.6f, 11.8f + 0.2f, 8.3f + 0.2f, _ir, _ig, _ib, 1f, 22)
    lobe(sx, sy - 2.6f, 11.8f, 8.3f, r, g, b)
    // Warts on its skin, pale, each with a dark pore
    var k = 0
    while (k < WARTS) {
      val wx = sx + WART_X(k); val wy = sy + WART_Y(k)
      shapeBatch.fillOval(wx, wy, WART_R(k) + 0.5f, WART_R(k) * 0.75f + 0.5f, _ir, _ig, _ib, 0.9f, 6)
      shapeBatch.fillOval(wx - 0.15f, wy - 0.1f, WART_R(k), WART_R(k) * 0.75f, 0.86f, 0.96f, 0.55f, 1f, 6)
      k += 1
    }
    // The big lobe's shine: wet, hard and white
    shapeBatch.fillOval(sx - 4.6f, sy - 7.0f, 2.8f, 1.3f, 1f, 1f, 0.94f, 0.95f, 8)
    shapeBatch.fillOval(sx - 1.4f, sy - 8.3f, 0.8f, 0.5f, 1f, 1f, 1f, 0.95f, 6)
    // The split at the top, glowing
    shapeBatch.fillOval(sx + 1.4f, sy - 9.6f, 4.6f, 2.3f, _ir, _ig, _ib, 1f, 8)
    shapeBatch.fillOval(sx + 1.4f, sy - 9.6f, 3.4f, 1.35f, 0.86f, 1f, 0.38f, 1f, 8)
    shapeBatch.fillOval(sx + 1.2f, sy - 9.8f, 1.6f, 0.5f, 1f, 1f, 0.85f, 1f, 6)
    shapeBatch.setScaleAbout(sx, sy, 1f)
    glow(sx + 1.4f, sy - 9.6f, 9f, 5.5f, 0.6f, 1f, 0.3f, 0.45f)
    if (projectileLights) lightSystem.addLight(sx, sy - 4f, 50f, r, g, b, 0.22f * _alpha)
    // Spores drifting up off it, inked so they show against the snow
    k = 0
    while (k < 3) {
      val q = cycle(now, id + k * 31, SPORE_MS).toFloat
      spore(sx + 1.4f + (k - 1) * 2.6f + 2.4f * Math.sin(q * 7f + k * 2.1f).toFloat, sy - 11f - 14f * q, 1.1f, 1f - q)
      k += 1
    }
    // ...and every few seconds a puff of them out of the split
    val pq = cycle(now, id, PUFF_MS).toFloat * (PUFF_MS.toFloat / PUFF_RUN_MS)
    if (pq < 1f) {
      k = 0
      while (k < 4) {
        val d = 3f + 10f * pq
        spore(sx + 1.4f + PUFF_COS(k) * d, sy - 10f + PUFF_SIN(k) * d * 0.6f - 9f * pq, 1.5f - 0.5f * pq, 1f - pq * pq)
        k += 1
      }
    }
    if (_glintA > 0f) glint(sx - 4.4f, sy - 6.8f, 0.92f, 1f, 0.85f)
  }

  /** A lobe of the pod, (rx, ry) about (cx, cy), in colour (r, g, b): a step darker round its foot
    * and its right, the light on its upper left. */
  private def lobe(cx: Float, cy: Float, rx: Float, ry: Float, r: Float, g: Float, b: Float): Unit = {
    shapeBatch.fillOval(cx, cy, rx, ry, r * 0.58f, g * 0.6f, b * 0.5f, 1f, 16)
    shapeBatch.fillOval(cx - rx * 0.12f, cy - ry * 0.14f, rx * 0.84f, ry * 0.8f, r * 0.82f, g * 0.84f, b * 0.7f, 1f, 16)
    shapeBatch.fillOval(cx - rx * 0.26f, cy - ry * 0.3f, rx * 0.56f, ry * 0.5f, lit(r) * 0.92f, lit(g), lit(b) * 0.85f, 1f, 8)
  }

  /** A spore, inked, `s` across, at `a` of the trap's strength. */
  private def spore(x: Float, y: Float, s: Float, a: Float): Unit = {
    shapeBatch.fillOval(x, y, s + 0.7f, s * 0.9f + 0.7f, _ir, _ig, _ib, 0.65f * a, 6)
    shapeBatch.fillOval(x, y, s, s * 0.9f, 0.88f, 1f, 0.5f, a, 6)
  }

  /**
   * A rune: a magic circle burnt into the ground, a band of fire or light between two inked rings,
   * its marks turning, a sigil at its heart. A fire rune smoulders, flames licking up round its rim
   * and embers rising; any other rune (the Runesmith's Binding Rune) burns in its own colour, two
   * locked squares at its heart and motes circling up off it, and turns the other way.
   */
  private def drawRuneTrap(sx: Float, sy: Float, now: Long, id: Int, fire: Boolean): Unit = {
    val r = _r; val g = _g; val b = _b
    val flicker = 0.8f + 0.2f * Math.sin(2 * Math.PI * cycle(now, id, FLICKER_MS)).toFloat
    // The light colour of its lines: white-hot for fire, a pale tint of its own colour otherwise
    val hr = if (fire) 1f else lit(r); val hg = if (fire) 0.92f else lit(g); val hb = if (fire) 0.6f else lit(b)
    // Burnt ground under it
    shapeBatch.fillOvalSoft(sx, sy + 0.5f, 19f, 9.5f, _ir * 0.4f, _ig * 0.4f, _ib * 0.4f, 0.75f, 0.12f, 18)
    // The outer band: inked either side, in its own colour, a white-hot line along its middle
    shapeBatch.strokeOval(sx, sy, RUNE_OUT_X, RUNE_OUT_X * 0.5f, 4.8f, _ir, _ig, _ib, 1f, 36)
    shapeBatch.strokeOval(sx, sy, RUNE_OUT_X, RUNE_OUT_X * 0.5f, 2.8f, r, g, b, flicker, 36)
    shapeBatch.strokeOval(sx, sy, RUNE_OUT_X, RUNE_OUT_X * 0.5f, 0.9f, hr, hg, hb, flicker, 36)
    // The marks between the rings, turning: a fire rune's one way, any other the other; long and
    // short by turns
    val turn = (if (fire) 1f else -1f) * PI * 2f * ((now % RUNE_TURN_MS).toFloat / RUNE_TURN_MS)
    var k = 0
    while (k < RUNE_MARKS) {
      val a0 = turn + k * PI * 2f / RUNE_MARKS
      val len = if ((k & 1) == 0) 0.42f else 0.2f
      shapeBatch.fillArcBand(sx, sy, 8.0f, 4.0f, 11.8f, 5.9f, a0 - 0.06f, len + 0.12f, 2, _ir, _ig, _ib, 1f, 1f)
      shapeBatch.fillArcBand(sx, sy, 8.8f, 4.4f, 11.0f, 5.5f, a0, len, 2, hr, hg, hb, flicker, flicker)
      k += 1
    }
    // The inner ring
    shapeBatch.strokeOval(sx, sy, 7.2f, 3.6f, 3.2f, _ir, _ig, _ib, 1f, 24)
    shapeBatch.strokeOval(sx, sy, 7.2f, 3.6f, 1.5f, r, g, b, flicker, 24)
    // The sigil at its heart, bright enough that the bloom picks it up on a dark map
    if (fire) {
      // A flame: a teardrop standing on the ground, a hotter one in it
      poly(sx, sy, FLAME_SIGIL, 1.25f, 0f, _ir, _ig, _ib, 1f)
      poly(sx, sy, FLAME_SIGIL, 1f, 0f, r, g * 0.9f, b, flicker)
      poly(sx, sy + 0.6f, FLAME_SIGIL, 0.55f, 0f, hr, hg, hb, flicker)
    } else {
      // Two squares locked together, a star of eight points, and a bright eye in the middle
      polyStroke(sx, sy, SQUARE_A, 2.8f, _ir, _ig, _ib, 1f)
      polyStroke(sx, sy, SQUARE_B, 2.8f, _ir, _ig, _ib, 1f)
      polyStroke(sx, sy, SQUARE_A, 1.2f, hr, hg, hb, flicker)
      polyStroke(sx, sy, SQUARE_B, 1.2f, hr, hg, hb, flicker)
      shapeBatch.fillOval(sx, sy, 1.9f, 1.25f, _ir, _ig, _ib, 1f, 6)
      shapeBatch.fillOval(sx, sy, 1.2f, 0.75f, 1f, 1f, 1f, flicker, 6)
    }
    if (fire) {
      // Flames licking up round the rim, each to its own height and leaning its own way: fire's
      // colours, deep to white-hot, and no ink, or they read as a crown of spikes
      k = 0
      while (k < RUNE_FLAMES) {
        val ang = turn * 0.5f + k * PI * 2f / RUNE_FLAMES + 0.3f
        val bx = sx + RUNE_OUT_X * Math.cos(ang).toFloat
        val by = sy + RUNE_OUT_X * 0.5f * Math.sin(ang).toFloat
        val ph = 2 * Math.PI * cycle(now + k * 977L, id, FLAME_MS)
        val h = 4f + 3.2f * (0.5f + 0.5f * Math.sin(ph * 9.0 + k * 1.9).toFloat)
        val lean = 1.2f * Math.sin(ph * 5.0 + k * 2.6).toFloat
        lick(bx, by, 2.5f, h, lean, 0.86f, 0.22f, 0.04f, 1f)
        lick(bx, by + 0.1f, 1.75f, h * 0.74f, lean * 0.7f, 1f, 0.58f, 0.1f, 1f)
        lick(bx, by + 0.2f, 0.95f, h * 0.44f, lean * 0.4f, 1f, 0.95f, 0.62f, 1f)
        k += 1
      }
      // Embers lifting off it
      k = 0
      while (k < 2) {
        val q = cycle(now + k * 611L, id, EMBER_MS).toFloat
        val ex = sx + (if (k == 0) 3.5f else -5f) + 1.5f * Math.sin(q * 9f + k).toFloat
        shapeBatch.fillOval(ex, sy - 5f - 12f * q, 1.2f, 1.2f, 0.5f, 0.1f, 0.02f, 0.7f * (1f - q), 6)
        shapeBatch.fillOval(ex, sy - 5f - 12f * q, 0.75f, 0.75f, 1f, 0.82f, 0.4f, 1f - q, 6)
        k += 1
      }
    } else {
      // Motes circling up off it, in its colour, inked
      k = 0
      while (k < 3) {
        val q = cycle(now, id + k * 53, MOTE_MS).toFloat
        val ang = k * PI * 2f / 3f + 0.6f - q * 2.2f
        val mx = sx + 10f * (1f - 0.3f * q) * Math.cos(ang).toFloat
        val my = sy + 5f * (1f - 0.3f * q) * Math.sin(ang).toFloat - 14f * q
        val s = 1.7f * (1f - q * 0.5f)
        diamond(mx, my, s + 0.8f, _ir, _ig, _ib, 0.75f * (1f - q))
        diamond(mx, my, s, hr, hg, hb, 1f - q)
        k += 1
      }
    }
    glow(sx, sy, 17f, 8.5f, r, g, b, 0.34f * flicker)
    if (projectileLights) lightSystem.addLight(sx, sy, 56f, r, g, b, 0.3f * flicker * _alpha)
    if (_glintA > 0f) glint(sx, sy - 0.5f, hr, hg, hb)
  }

  /** A polygon from a table of (x, y) points, scaled by `s` about (sx, sy) and lifted `lift`. Convex. */
  private def poly(sx: Float, sy: Float, table: Array[Float], s: Float, lift: Float, r: Float, g: Float, b: Float, a: Float): Unit = {
    val n = table.length / 2
    var j = 0
    while (j < n) {
      _xs(j) = sx + table(2 * j) * s; _ys(j) = sy + table(2 * j + 1) * s - lift
      j += 1
    }
    shapeBatch.fillPolygon(_xs, _ys, n, r, g, b, a)
  }

  /** The closed outline of a table of (x, y) points at (sx, sy), stroked `w` wide. */
  private def polyStroke(sx: Float, sy: Float, table: Array[Float], w: Float, r: Float, g: Float, b: Float, a: Float): Unit = {
    val n = table.length / 2
    var j = 0
    while (j < n) {
      _xs(j) = sx + table(2 * j); _ys(j) = sy + table(2 * j + 1)
      j += 1
    }
    shapeBatch.strokePolygon(_xs, _ys, n, w, r, g, b, a)
  }

  /** A lick of flame standing up from (bx, by), `half` either side of it at its round foot, `h` tall,
    * its tip leaning `lean` across. Convex while the lean stays within its width. */
  private def lick(bx: Float, by: Float, half: Float, h: Float, lean: Float, r: Float, g: Float, b: Float, a: Float): Unit = {
    _xs(0) = bx - half; _ys(0) = by - 0.2f * h
    _xs(1) = bx - 0.55f * half; _ys(1) = by + 0.45f * half
    _xs(2) = bx + 0.55f * half; _ys(2) = by + 0.45f * half
    _xs(3) = bx + half; _ys(3) = by - 0.2f * h
    _xs(4) = bx + Math.max(-half, Math.min(half, lean)); _ys(4) = by - h
    shapeBatch.fillPolygon(_xs, _ys, 5, r, g, b, a)
  }

  private def diamond(x: Float, y: Float, s: Float, r: Float, g: Float, b: Float, a: Float): Unit = {
    _xs(0) = x; _ys(0) = y - s * 1.4f
    _xs(1) = x + s; _ys(1) = y
    _xs(2) = x; _ys(2) = y + s * 1.4f
    _xs(3) = x - s; _ys(3) = y
    shapeBatch.fillPolygon(_xs, _ys, 4, r, g, b, a)
  }

  /** A snare: a web spun flat across the cell, silk over its own shadow, dew on it catching the
    * light, its strands trembling, and its spider sitting at the hub, legs twitching. */
  private def drawWebTrap(sx: Float, sy: Float, now: Long, id: Int): Unit = {
    // Silk: its own colour lit, nearly white; its shadow a dark blue-grey
    val r = lit(_r); val g = lit(_g); val b = lit(_b)
    val dr = 0.07f; val dg = 0.07f; val db = 0.11f
    val tremble = 0.6f * Math.sin(2 * Math.PI * cycle(now, id, TREMBLE_MS)).toFloat
    var k = 0
    while (k < SPOKES) {
      val ex = sx + WEB_RX * SPOKE_COS(k) + tremble * SPOKE_SIN(k); val ey = sy + WEB_RY * SPOKE_SIN(k)
      shapeBatch.strokeLine(sx, sy + 0.9f, ex, ey + 0.9f, 2.6f, dr, dg, db, 0.6f)
      k += 1
    }
    var j = 0
    while (j < SPIRAL_POINTS) {
      _xs(j) = sx + WEB_RX * SPIRAL_U(j); _ys(j) = sy + WEB_RY * SPIRAL_V(j) + 0.9f
      j += 1
    }
    shapeBatch.strokePolyline(_xs, _ys, SPIRAL_POINTS, 2.4f, dr, dg, db, 0.55f)
    k = 0
    while (k < SPOKES) {
      val ex = sx + WEB_RX * SPOKE_COS(k) + tremble * SPOKE_SIN(k); val ey = sy + WEB_RY * SPOKE_SIN(k)
      shapeBatch.strokeLine(sx, sy, ex, ey, 1.3f, r, g, b, 1f)
      // Where it is tied down
      shapeBatch.fillOval(ex, ey, 1.5f, 1.1f, dr, dg, db, 0.85f, 6)
      k += 1
    }
    j = 0
    while (j < SPIRAL_POINTS) { _ys(j) -= 0.9f; j += 1 }
    shapeBatch.strokePolyline(_xs, _ys, SPIRAL_POINTS, 1.15f, r, g, b, 0.95f)
    // Dew on the silk, each drop dark-rimmed, with the light in it
    k = 0
    while (k < DEW.length) {
      val dx = sx + WEB_RX * SPIRAL_U(DEW(k)); val dy = sy + WEB_RY * SPIRAL_V(DEW(k))
      shapeBatch.fillOval(dx, dy, 2.0f, 1.55f, dr, dg, db, 0.85f, 8)
      shapeBatch.fillOval(dx, dy, 1.4f, 1.05f, 0.62f, 0.84f, 1f, 1f, 8)
      shapeBatch.fillOval(dx - 0.45f, dy - 0.35f, 0.55f, 0.4f, 1f, 1f, 1f, 1f, 6)
      k += 1
    }
    spider(sx, sy, now, id)
    // The glint moves from drop to drop
    if (_glintA > 0f) {
      val which = (((now + offset(id, GLINT_PERIOD_MS)) / GLINT_PERIOD_MS) % DEW.length).toInt
      glint(sx + WEB_RX * SPIRAL_U(DEW(which)), sy + WEB_RY * SPIRAL_V(DEW(which)), 0.85f, 0.95f, 1f)
    }
  }

  /** The web's spider at its hub: a round dark body with a red mark, eight inked legs (each pair
    * twitching in its own time), and two big white eyes looking out. */
  private def spider(sx: Float, sy: Float, now: Long, id: Int): Unit = {
    val bob = 0.5f * Math.sin(2 * Math.PI * cycle(now, id, SPIDER_BOB_MS)).toFloat
    val cy = sy - 1.2f + bob
    var leg = 0
    while (leg < 8) {
      val side = if (leg < 4) -1f else 1f
      val k = leg & 3
      val twitch = 0.7f * Math.sin(2 * Math.PI * cycle(now + k * 233L, id, SPIDER_TWITCH_MS)).toFloat
      _xs(0) = sx + side * LEG_HIP_X(k); _ys(0) = cy + LEG_HIP_Y(k)
      _xs(1) = sx + side * LEG_KNEE_X(k); _ys(1) = cy + LEG_KNEE_Y(k) + twitch
      _xs(2) = sx + side * LEG_FOOT_X(k); _ys(2) = sy + LEG_FOOT_Y(k)
      shapeBatch.strokePolyline(_xs, _ys, 3, 1.7f, 0.04f, 0.03f, 0.06f, 1f)
      leg += 1
    }
    // Body and head, inked as one, the body lit at its top left, a red mark on its back
    shapeBatch.fillOval(sx, cy + 0.9f, 4.4f, 3.7f, 0.04f, 0.03f, 0.06f, 1f, 8)
    shapeBatch.fillOval(sx, cy - 2.1f, 3.0f, 2.5f, 0.04f, 0.03f, 0.06f, 1f, 8)
    shapeBatch.fillOval(sx, cy + 0.9f, 3.5f, 2.9f, 0.2f, 0.15f, 0.26f, 1f, 8)
    shapeBatch.fillOval(sx - 0.9f, cy + 0.1f, 1.7f, 1.2f, 0.42f, 0.36f, 0.5f, 1f, 6)
    shapeBatch.fillOval(sx, cy + 1.7f, 1.1f, 0.8f, 0.92f, 0.16f, 0.14f, 1f, 6)
    shapeBatch.fillOval(sx, cy - 2.1f, 2.2f, 1.75f, 0.16f, 0.12f, 0.22f, 1f, 8)
    // Eyes
    shapeBatch.fillOval(sx - 0.95f, cy - 2.5f, 1.0f, 1.0f, 1f, 1f, 1f, 1f, 6)
    shapeBatch.fillOval(sx + 0.95f, cy - 2.5f, 1.0f, 1.0f, 1f, 1f, 1f, 1f, 6)
    shapeBatch.fillOval(sx - 0.85f, cy - 2.3f, 0.5f, 0.55f, 0.02f, 0.02f, 0.04f, 1f, 6)
    shapeBatch.fillOval(sx + 1.05f, cy - 2.3f, 0.5f, 0.55f, 0.02f, 0.02f, 0.04f, 1f, 6)
  }

  // ── The additive pass ──

  /** A soft glow in the additive pass after every trap, at `a` of the trap's own opacity. */
  private def glow(x: Float, y: Float, rx: Float, ry: Float, r: Float, g: Float, b: Float, a: Float): Unit =
    defer(star = false, x, y, rx, ry, r, g, b, a * _alpha)

  /** The trap's glint, a star of light, where it catches. */
  private def glint(x: Float, y: Float, r: Float, g: Float, b: Float): Unit =
    defer(star = true, x, y, GLINT_LEN, 0f, r, g, b, _glintA)

  private def defer(star: Boolean, x: Float, y: Float, rx: Float, ry: Float, r: Float, g: Float, b: Float, a: Float): Unit = {
    if (_glows >= MAX_GLOWS || a <= 0.01f) return
    val i = _glows
    _gStar(i) = star; _gX(i) = x; _gY(i) = y; _gRx(i) = rx; _gRy(i) = ry
    _gR(i) = r; _gG(i) = g; _gB(i) = b; _gA(i) = a
    _glows += 1
  }

  private def drawGlows(): Unit = {
    shapeBatch.setAdditiveBlend(true)
    var i = 0
    while (i < _glows) {
      if (_gStar(i)) {
        val len = _gRx(i) * (0.55f + 0.45f * _gA(i))
        shapeBatch.fillStarFlare(_gX(i), _gY(i), len, 1.8f, 0.35f, 0.55f, _gR(i), _gG(i), _gB(i), _gA(i))
        shapeBatch.fillStarFlare(_gX(i), _gY(i), len * 0.55f, 1.2f, 0.35f + PI * 0.25f, 1f, _gR(i), _gG(i), _gB(i), _gA(i) * 0.7f)
      } else {
        shapeBatch.fillOvalSoft(_gX(i), _gY(i), _gRx(i), _gRy(i), _gR(i), _gG(i), _gB(i), _gA(i), 0f, 16)
      }
      i += 1
    }
    shapeBatch.setAdditiveBlend(false)
  }

  /**
   * A trap going off, over the fraction `t` of its short life. A mine is never here: its blast is
   * the explosion a grenade's is, keyed into the same animations past every projectile id.
   */
  private def drawTrapEffect(trapType: Byte, sx: Float, sy: Float, t: Float): Unit = {
    val tDef = TrapDef.get(trapType)
    if (tDef == null) return
    intToRGB(tDef.colorRGB)
    val r = _rgb_r; val g = _rgb_g; val b = _rgb_b
    val ir = r * INK + 0.02f; val ig = g * INK + 0.02f; val ib = b * INK + 0.03f
    _ir = ir; _ig = ig; _ib = ib; _r = r; _g = g; _b = b; _alpha = 1f
    val fade = 1f - t

    // The flash of it springing, and the ring that runs out from it over the ground it watched
    if (t < 0.3f) {
      val f = 1f - t / 0.3f
      defer(star = false, sx, sy, 22f * (0.4f + 0.6f * (1f - f)), 11f * (0.4f + 0.6f * (1f - f)), 1f, 1f, 0.92f, 0.65f * f)
    }
    val ring = 10f + (tDef.triggerRadius * HW * SQRT2 + 4f - 10f) * (1f - (1f - t) * (1f - t))
    shapeBatch.strokeOval(sx, sy, ring, ring * 0.5f, 3.6f, ir, ig, ib, 0.4f * fade, 40)
    shapeBatch.strokeOval(sx, sy, ring, ring * 0.5f, 1.7f, lit(r), lit(g), lit(b), 0.85f * fade, 40)
    // A burst of the moment, inked, white at its heart: what a cartoon draws where something snaps
    if (t < BURST_T) burst(sx, sy - 6f, t / BURST_T, lit(r), lit(g), lit(b))

    tDef.kind match {
      case TrapKind.JAWS =>
        // The jaws snapping shut: the two halves fold in over the plate, faster as they go, until
        // they meet tooth to tooth in a bar across it, jumping as they bite; and chips of steel
        // thrown off it
        val close = Math.min(1f, t * 4f)
        val e = close * close
        val jump = if (close >= 1f) 3.2f * Math.max(0f, 1f - (t - 0.25f) * 5f) else 0f
        val jy = sy - jump
        val oy = JAW_OUT_Y + (2.2f - JAW_OUT_Y) * e
        val iy = JAW_IN_Y + (0.3f - JAW_IN_Y) * e
        shapeBatch.fillOval(sx, jy + 1.2f, JAW_OUT_X + 1.4f, oy + 2.2f, ir, ig, ib, fade, 24)
        shapeBatch.fillArcBand(sx, jy, JAW_IN_X, iy, JAW_OUT_X, oy, PI, PI, 14, r, g, b, fade, fade)
        shapeBatch.fillArcBand(sx, jy, JAW_IN_X, iy, JAW_OUT_X, oy, 0f, PI, 14,
          r * 0.72f, g * 0.7f, b * 0.7f, fade, fade)
        shapeBatch.strokeArc(sx, jy, JAW_OUT_X - 1.1f, oy - 0.5f, PI * 1.08f, PI * 0.7f, 1.2f,
          lit(r), lit(g), lit(b), fade, 10)
        var i = 0
        while (i < TEETH) {
          // Each tooth from its base on the inner edge to its point, the jaws' halves squeezing them
          val bx = JAW_IN_X; val tx = 4.8f
          val e0 = i * 4 + 2
          _xs(0) = sx + tx * TOOTH_COS(i); _ys(0) = jy + iy * 0.6f * TOOTH_SIN(i)
          _xs(1) = sx + bx * TOOTH_EDGE_COS(e0); _ys(1) = jy + iy * TOOTH_EDGE_SIN(e0)
          _xs(2) = sx + bx * TOOTH_EDGE_COS(e0 + 1); _ys(2) = jy + iy * TOOTH_EDGE_SIN(e0 + 1)
          shapeBatch.fillPolygon(_xs, _ys, 3, 0.97f, 0.96f, 0.94f, fade)
          i += 1
        }
        i = 0
        while (i < 7) {
          val d = 7f + 24f * t
          val cx = sx + CHIP_COS(i) * d
          val cy = sy + CHIP_SIN(i) * d * 0.5f - 16f * t + 22f * t * t
          shapeBatch.fillOval(cx, cy, 2.0f, 1.6f, ir, ig, ib, 0.8f * fade, 6)
          shapeBatch.fillOval(cx, cy, 1.3f, 1.0f, 0.94f, 0.94f, 0.96f, fade, 6)
          i += 1
        }

      case TrapKind.POD =>
        // A cartoon puff of spores, rising and spreading, each cloud inked and lit on its top; and
        // spores flung out through it
        var i = 0
        while (i < 5) {
          val d = 3f + 15f * t
          val cx = sx + PUFF5_COS(i) * d
          val cy = sy + PUFF5_SIN(i) * d * 0.5f - 6f - 10f * t
          val rr = (5f + 6f * t) * (0.85f + 0.15f * (i & 1))
          shapeBatch.fillOval(cx, cy, rr + 1.1f, rr * 0.8f + 1.1f, ir, ig, ib, 0.55f * fade, 14)
          shapeBatch.fillOval(cx, cy, rr, rr * 0.8f, r * 0.85f, g * 0.9f, b * 0.7f, 0.8f * fade, 14)
          shapeBatch.fillOval(cx - rr * 0.25f, cy - rr * 0.3f, rr * 0.6f, rr * 0.42f, lit(r), lit(g), lit(b) * 0.9f,
            0.85f * fade, 12)
          i += 1
        }
        i = 0
        while (i < 6) {
          val d = 6f + 22f * t
          spore(sx + CHIP_COS(i) * d, sy + CHIP_SIN(i) * d * 0.5f - 8f - 14f * t, 1.3f, fade)
          i += 1
        }

      case TrapKind.RUNE =>
        val fire = trapType == TrapType.FIRE_RUNE
        if (fire) {
          // The rune going up: licks of flame standing up out of its ring and spreading, the far
          // ones first so the near ones stand in front of them, and embers flung up out of it
          defer(star = false, sx, sy - 4f, 17f, 11f, 1f, 0.45f, 0.15f, 0.4f * fade)
          var j = 0
          while (j < BURST_FLAMES) {
            val i = BURST_ORDER(j)
            val rad = 5f + 8f * t
            val bx = sx + BURST_COS(i) * rad
            val by = sy + BURST_SIN(i) * rad * 0.5f
            val h = (22f * (1f - t) + 6f) * (0.82f + 0.18f * Math.sin(i * 2.3).toFloat)
            val lean = 1.8f * Math.sin(t * 9f + i * 1.7f).toFloat
            lick(bx, by, 3.5f, h, lean, 0.86f, 0.22f, 0.04f, 0.95f * fade)
            lick(bx, by + 0.15f, 2.45f, h * 0.72f, lean * 0.7f, 1f, 0.6f, 0.12f, 0.95f * fade)
            lick(bx, by + 0.3f, 1.3f, h * 0.42f, lean * 0.4f, 1f, 0.94f, 0.62f, 0.95f * fade)
            j += 1
          }
          var i = 0
          while (i < 6) {
            val d = 5f + 16f * t
            val ex = sx + CHIP_COS(i) * d
            val ey = sy + CHIP_SIN(i) * d * 0.5f - 10f - 26f * t + 18f * t * t
            shapeBatch.fillOval(ex, ey, 1.3f, 1.3f, 1f, 0.75f, 0.3f, fade, 6)
            i += 1
          }
        } else {
          // A binding: rings of its light rising up out of the rune and closing in, the way a
          // binding takes whoever stood in it, and the locked squares flaring at its heart
          defer(star = false, sx, sy - 6f, 17f, 13f, r, g, b, 0.4f * fade)
          var i = 0
          while (i < 3) {
            val q = Math.min(1f, Math.max(0f, t * 1.6f - i * 0.18f))
            if (q > 0f) {
              val rx = RUNE_OUT_X * (1f - 0.45f * q)
              val ry = rx * 0.5f
              val y = sy - 26f * q
              val ra = (1f - q) * fade
              shapeBatch.strokeOval(sx, y, rx, ry, 3.6f, ir, ig, ib, 0.6f * ra, 28)
              shapeBatch.strokeOval(sx, y, rx, ry, 1.8f, lit(r), lit(g), lit(b), ra, 28)
            }
            i += 1
          }
          val f = 1f + 0.6f * fade
          shapeBatch.setScaleAbout(sx, sy, f)
          polyStroke(sx, sy, SQUARE_A, 2.8f, ir, ig, ib, fade)
          polyStroke(sx, sy, SQUARE_B, 2.8f, ir, ig, ib, fade)
          polyStroke(sx, sy, SQUARE_A, 1.3f, 1f, 1f, 1f, fade)
          polyStroke(sx, sy, SQUARE_B, 1.3f, 1f, 1f, 1f, fade)
          shapeBatch.setScaleAbout(sx, sy, 1f)
        }

      case _ =>
        // A web pulling taut: the strands whip back in and silk shoots up round whoever it caught
        var i = 0
        while (i < SPOKES) {
          val d = 1f - t
          val ex = sx + WEB_RX * SPOKE_COS(i) * d; val ey = sy + WEB_RY * SPOKE_SIN(i) * d
          shapeBatch.strokeLine(sx, sy, ex, ey, 2.6f, 0.07f, 0.07f, 0.11f, 0.55f * fade)
          shapeBatch.strokeLine(sx, sy, ex, ey, 1.3f, lit(r), lit(g), lit(b), 0.95f * fade)
          i += 1
        }
        // and silk wound round whoever it caught: loops going up one over another as it wraps
        i = 0
        while (i < 3) {
          val q = Math.min(1f, Math.max(0f, t * 2.4f - i * 0.25f))
          if (q > 0f) {
            val y = sy - 4f - i * 6.5f
            val rx = 7.5f - i * 1.2f + 3f * (1f - q)
            shapeBatch.strokeArc(sx, y, rx, rx * 0.42f, PI * (1f - q), PI * 2f * q, 2.6f, 0.07f, 0.07f, 0.11f, 0.6f * fade, 14)
            shapeBatch.strokeArc(sx, y, rx, rx * 0.42f, PI * (1f - q), PI * 2f * q, 1.2f, lit(r), lit(g), lit(b), fade, 14)
          }
          i += 1
        }
    }
  }

  /** A cartoon burst where something went off, `t` of the way through it: a star of eight points
    * flung out and shrinking back, inked, white with its colour round its edge. */
  private def burst(sx: Float, sy: Float, t: Float, r: Float, g: Float, b: Float): Unit = {
    val grow = if (t < 0.3f) t / 0.3f else 1f - (t - 0.3f) / 0.7f * 0.6f
    val a = if (t < 0.6f) 1f else 1f - (t - 0.6f) / 0.4f
    var j = 0
    while (j < BURST_POINTS) {
      _xs(j) = sx + BURST_X(j) * grow * 1.3f; _ys(j) = sy + BURST_Y(j) * grow * 1.3f
      j += 1
    }
    shapeBatch.fillFan(sx, sy, _xs, _ys, BURST_POINTS, _ir, _ig, _ib, 0.9f * a)
    j = 0
    while (j < BURST_POINTS) {
      _xs(j) = sx + BURST_X(j) * grow; _ys(j) = sy + BURST_Y(j) * grow
      j += 1
    }
    shapeBatch.fillFan(sx, sy, _xs, _ys, BURST_POINTS, r, g, b, a)
    j = 0
    while (j < BURST_POINTS) {
      _xs(j) = sx + BURST_X(j) * grow * 0.6f; _ys(j) = sy + BURST_Y(j) * grow * 0.6f
      j += 1
    }
    shapeBatch.fillFan(sx, sy, _xs, _ys, BURST_POINTS, 1f, 1f, 0.97f, a)
  }
}

private[render] object TrapPainter {
  private val PI = Math.PI.toFloat
  private val SQRT2 = Math.sqrt(2.0).toFloat

  // How plainly an enemy's trap is drawn (ours and our allies' are drawn in full), and its glint
  private val ENEMY_TRAP_ALPHA = 0.5f
  private val ENEMY_GLINT_ALPHA = 0.85f
  // While it arms it is dimmer, a ring closing on it, this wide at the start and the end
  private val ARMING_ALPHA = 0.55f
  private val ARM_RING_FROM = 30f
  private val ARM_RING_TO = 17f
  // How long it takes to pop onto the ground, and its dust to settle
  private val POP_MS = 260f
  private val DUST_MS = 360f
  // How long before it runs out it starts to fade, and how long its going off is shown for
  private val TRAP_FADE_MS = 800f
  private val TRAP_EFFECT_MS = 620f
  // How dark its ink is, of its own colour
  private val INK = 0.16f

  // Ours: a ring sent out over the ground it watches, this long, this often, from about its own edge,
  // and the click of it arming
  private val PING_PERIOD_MS = 3000L
  private val PING_MS = 900f
  private val PING_FROM = 17f
  private val CLICK_MS = 220L
  private val CLICK_LEN = 14f
  // The glint that catches on it: this long, this often, this long a star
  private val GLINT_PERIOD_MS = 3400L
  private val GLINT_MS = 340L
  private val GLINT_LEN = 11f

  /** How big it is `t` of the way through popping onto the ground: from a little over half, past
    * its size and back. */
  private def popAt(t: Float): Float = {
    val u = t - 1f
    0.55f + 0.45f * (1f + 2.70158f * u * u * u + 1.70158f * u * u)
  }

  // The dust kicked up landing: four puffs, out each way
  private val DUST_COS: Array[Float] = Array.tabulate(4)(k => Math.cos(0.5 + k * Math.PI / 2).toFloat)
  private val DUST_SIN: Array[Float] = Array.tabulate(4)(k => Math.sin(0.5 + k * Math.PI / 2).toFloat)

  // A bear trap's jaws: the inner and outer ellipses of their ring, and its teeth, seven on each jaw
  private val JAW_IN_X = 8.4f; private val JAW_IN_Y = 4.2f
  private val JAW_OUT_X = 13.0f; private val JAW_OUT_Y = 6.5f
  private val TEETH = 12
  /** How far now and then a bear trap shivers, at `now`: a few quick shakes every few seconds. */
  private def shiver(now: Long, id: Int): Float = {
    val p = (now + offset(id, SHIVER_PERIOD_MS)) % SHIVER_PERIOD_MS
    if (p >= SHIVER_MS) 0f
    else 0.7f * (1f - p.toFloat / SHIVER_MS) * Math.sin(p * 0.11).toFloat
  }
  private val SHIVER_PERIOD_MS = 4100L
  private val SHIVER_MS = 200L
  // Each tooth's heading round the jaws, seven along each, and where its base meets the jaw either
  // side of it: (heading - wide, heading + wide, heading - narrow, heading + narrow)
  private val TOOTH_HEADING: Array[Double] = Array.tabulate(TEETH) { i =>
    (if (i < TEETH / 2) Math.PI else 0.0) + Math.PI * ((i % (TEETH / 2)) + 0.5) / (TEETH / 2)
  }
  private val TOOTH_COS: Array[Float] = TOOTH_HEADING.map(a => Math.cos(a).toFloat)
  private val TOOTH_SIN: Array[Float] = TOOTH_HEADING.map(a => Math.sin(a).toFloat)
  private val TOOTH_EDGES: Array[Double] = TOOTH_HEADING.flatMap(a => Array(a - 0.27, a + 0.27, a - 0.2, a + 0.2))
  private val TOOTH_EDGE_COS: Array[Float] = TOOTH_EDGES.map(a => Math.cos(a).toFloat)
  private val TOOTH_EDGE_SIN: Array[Float] = TOOTH_EDGES.map(a => Math.sin(a).toFloat)
  /** A table of triangles, one a tooth: its point at (px, py) on the ellipse its points lie on (a
    * small fang's a little further out, so it stops short of the plate), its base from heading - w to
    * heading + w on the ellipse (bx, by). */
  private def teeth(px: Float, py: Float, bx: Float, by: Float, w: Double): Array[Float] =
    Array.tabulate(TEETH * 6) { k =>
      val i = k / 6; val c = k % 6
      val a = TOOTH_HEADING(i)
      val f = if (i % 2 == 0) 1.0 else 1.28
      val (x, y) = c / 2 match {
        case 0 => (px * f * Math.cos(a), py * f * Math.sin(a))
        case 1 => (bx * Math.cos(a - w), by * Math.sin(a - w))
        case _ => (bx * Math.cos(a + w), by * Math.sin(a + w))
      }
      (if (c % 2 == 0) x else y).toFloat
    }
  private val TOOTH: Array[Float] = teeth(4.9f, 2.45f, JAW_IN_X + 0.4f, JAW_IN_Y + 0.2f, 0.2)
  private val TOOTH_INK: Array[Float] = teeth(4.0f, 2.0f, JAW_IN_X + 1.2f, JAW_IN_Y + 0.6f, 0.27)
    // A bear trap's springs: the coils across each, how far out from the trap's middle
  private val SPRING_COILS = 3
  // Its chain: links off its right hinge down to a stake
  private val CHAIN_LINKS = 3
  private val CHAIN_X = Array(14.8f, 16.8f, 18.4f)
  private val CHAIN_Y = Array(3.6f, 5.5f, 7.5f)
  private val STAKE_X = 19.6f
  private val STAKE_Y = 9.0f
  private val SPRING_X: Array[Float] = Array(14.4f, 16.2f, 18f)
  // The chips of steel a snap throws, and the spores and embers flung out of the others
  private val CHIP_COS: Array[Float] = Array.tabulate(7)(i => Math.cos(i * 1.07 + 0.3).toFloat)
  private val CHIP_SIN: Array[Float] = Array.tabulate(7)(i => Math.sin(i * 1.07 + 0.3).toFloat)
  // A burst: a star of eight points, long and short by turns
  private val BURST_T = 0.32f
  private val BURST_POINTS = 16
  private val BURST_X: Array[Float] = Array.tabulate(BURST_POINTS)(j =>
    ((if (j % 2 == 0) 11.0 else 4.6) * Math.cos(j * Math.PI * 2 / BURST_POINTS + 0.2)).toFloat)
  private val BURST_Y: Array[Float] = Array.tabulate(BURST_POINTS)(j =>
    ((if (j % 2 == 0) 8.0 else 3.4) * Math.sin(j * Math.PI * 2 / BURST_POINTS + 0.2)).toFloat)

  // A mine: its casing, its blink, the stripes of its hazard band and its rivets
  private val MINE_RX = 12.4f
  private val MINE_RY = 6.2f
  private val MINE_LIFT = 3.2f
  private val HAZ_IN_X = 6.6f; private val HAZ_IN_Y = 3.3f
  private val HAZ_OUT_X = 10.2f; private val HAZ_OUT_Y = 5.1f
  private val BLINK_PERIOD_MS = 900L
  private val BLINK_ON_MS = 170L
  private val HAZARD_STRIPES = 8
  private val RIVETS = 6
  private val RIVET_X: Array[Float] = Array.tabulate(RIVETS)(k => (11.2 * Math.cos(k * Math.PI * 2 / RIVETS + Math.PI / RIVETS)).toFloat)
  private val RIVET_Y: Array[Float] = Array.tabulate(RIVETS)(k => (5.6 * Math.sin(k * Math.PI * 2 / RIVETS + Math.PI / RIVETS)).toFloat)
  // A pod's breath, its spores' rise, its puffs, and the warts on its skin
  private val BREATH_MS = 1700L
  private val SPORE_MS = 1600L
  private val PUFF_MS = 2900L
  private val PUFF_RUN_MS = 520L
  private val PUFF_COS: Array[Float] = Array.tabulate(4)(k => Math.cos(-Math.PI / 2 + (k - 1.5) * 0.7).toFloat)
  private val PUFF_SIN: Array[Float] = Array.tabulate(4)(k => Math.sin(-Math.PI / 2 + (k - 1.5) * 0.7).toFloat)
  private val PUFF5_COS: Array[Float] = Array.tabulate(5)(k => Math.cos(k * 1.26 + 0.4).toFloat)
  private val PUFF5_SIN: Array[Float] = Array.tabulate(5)(k => Math.sin(k * 1.26 + 0.4).toFloat)
  private val WARTS = 4
  private val WART_X = Array(-7.4f, 5.6f, -2.2f, 8.6f)
  private val WART_Y = Array(1.6f, -1.2f, 2.2f, 2.6f)
  private val WART_R = Array(1.3f, 1.1f, 0.9f, 0.8f)
  // A rune: its outer ring, how long its marks take to turn once, how many, its flames, and how
  // fast it flickers and they dance (a flame's height runs nine times round its cycle, its lean five)
  private val RUNE_OUT_X = 14f
  private val RUNE_TURN_MS = 12000L
  private val RUNE_MARKS = 8
  private val RUNE_FLAMES = 8
  private val FLICKER_MS = 571L
  private val FLAME_MS = 6283L
  private val EMBER_MS = 1300L
  private val MOTE_MS = 1900L
  // A fire rune's sigil: a flame standing on the ground, a teardrop pointing up (convex)
  private val FLAME_SIGIL: Array[Float] = Array(0f, -4.6f, 2.0f, -1.6f, 2.9f, 0.6f, 2.0f, 2.2f, 0f, 2.8f,
    -2.0f, 2.2f, -2.9f, 0.6f, -2.0f, -1.6f)
  // A binding rune's: two squares locked together, one on its corner, laid flat on the ground
  private val SQUARE_A: Array[Float] = Array(0f, -3.4f, 5.4f, 0f, 0f, 3.4f, -5.4f, 0f)
  private val SQUARE_B: Array[Float] = Array(-3.8f, -2.4f, 3.8f, -2.4f, 3.8f, 2.4f, -3.8f, 2.4f)
  // A rune going up: its flames round the ring, and the order to draw them in, far side first
  private val BURST_FLAMES = 7
  private val BURST_COS: Array[Float] = Array.tabulate(BURST_FLAMES)(i => Math.cos(0.2 + i * Math.PI * 2 / BURST_FLAMES).toFloat)
  private val BURST_SIN: Array[Float] = Array.tabulate(BURST_FLAMES)(i => Math.sin(0.2 + i * Math.PI * 2 / BURST_FLAMES).toFloat)
  private val BURST_ORDER: Array[Int] = (0 until BURST_FLAMES).sortBy(i => BURST_SIN(i)).toArray

  // A web: its reach, its eight spokes (turned a little, so none lies flat), and its spiral, three
  // and a quarter turns out from the hub with a point on each spoke, as fractions of its reach
  private val WEB_RX = 16.5f
  private val WEB_RY = 8.25f
  private val SPOKES = 8
  private val SPOKE_TURN = 0.2f
  private val SPOKE_COS: Array[Float] = Array.tabulate(SPOKES)(k => Math.cos(SPOKE_TURN + k * Math.PI * 2 / SPOKES).toFloat)
  private val SPOKE_SIN: Array[Float] = Array.tabulate(SPOKES)(k => Math.sin(SPOKE_TURN + k * Math.PI * 2 / SPOKES).toFloat)
  val SPIRAL_POINTS: Int = 27
  private val SPIRAL_U: Array[Float] = Array.tabulate(SPIRAL_POINTS) { j =>
    val f = 0.28f + 0.62f * j / (SPIRAL_POINTS - 1)
    (f * Math.cos(SPOKE_TURN + j * Math.PI * 2 / SPOKES)).toFloat
  }
  private val SPIRAL_V: Array[Float] = Array.tabulate(SPIRAL_POINTS) { j =>
    val f = 0.28f + 0.62f * j / (SPIRAL_POINTS - 1)
    (f * Math.sin(SPOKE_TURN + j * Math.PI * 2 / SPOKES)).toFloat
  }
  // The spiral's points that hold a drop of dew
  private val DEW: Array[Int] = Array(9, 15, 22)
  private val TREMBLE_MS = 2300L
  // Its spider: a leg's hip, knee and foot, four on its left (the right mirrors them), and how it
  // bobs and twitches
  private val LEG_HIP_X = Array(1.6f, 2.2f, 2.2f, 1.6f)
  private val LEG_HIP_Y = Array(-1.4f, -0.2f, 0.9f, 2.0f)
  private val LEG_KNEE_X = Array(4.6f, 6.0f, 6.0f, 4.8f)
  private val LEG_KNEE_Y = Array(-4.6f, -3.0f, -1.4f, 0.6f)
  private val LEG_FOOT_X = Array(6.4f, 8.4f, 8.2f, 6.2f)
  private val LEG_FOOT_Y = Array(-3.0f, -1.0f, 1.0f, 3.2f)
  private val SPIDER_BOB_MS = 1500L
  private val SPIDER_TWITCH_MS = 1100L

  // Room in the additive pass: a glow and a glint for every trap a full match can have on screen
  private val MAX_GLOWS = 128

  /** The light colour of a part: its own colour most of the way to white. */
  @inline private def lit(c: Float): Float = c + (1f - c) * 0.55f

  /** Where trap `id` is in a cycle `period` long, so the traps on the ground don't all keep time. */
  @inline private def offset(id: Int, period: Long): Long = ((id * 0x9E3779B1) >>> 1) % period

  /** How far through a cycle `period` long trap `id` is at `now`, 0 to 1. */
  @inline private def cycle(now: Long, id: Int, period: Long): Double =
    ((now + offset(id, period)) % period).toDouble / period
}
