package com.gridgame.client.render
package world

import com.gridgame.client.game.Gold

/**
 * The zone's chest of gold (design/mmo.md, *The chest*), while it stands in our sight: a sprite in
 * the items' own hand (ItemSprites, scripts/generate_items.py), sitting on its cell in the depth
 * pass among the walls and whoever stands by it, its shadow and the light it sheds on the ground
 * with the ground ([[drawGroundMarks]]), so a wall in front covers them.
 *
 * It says by itself whether it can be opened. **Guarded**, it sits still in a dull red light.
 * **Unguarded**, it swells a little as if breathing, gold light pulses round it and glints come and
 * go on it: what is seen from across the screen is the glint. **Opened** in front of us it is shown
 * for a moment with its lid up, gold light and a burst of coins rising out of it ([[drawOpened]]).
 *
 * Everything that moves is placed by the frame's clock. Allocates nothing per frame.
 */
private[render] final class ChestPainter(ctx: RenderContext) {
  import ctx._
  import ChestPainter._

  // The chest opened that the burst was last thrown for
  private var burstFor: Gold.Opened = _

  @inline private def onScreen(sx: Float, sy: Float): Boolean =
    sx > -80f && sx < canvasW + 80f && sy > -80f && sy < canvasH + 120f

  /** Its shadow, and the light it sheds on the ground: gold while it can be opened, a dull red while
    * a guard of it lives. Drawn with the ground, before the depth pass. */
  def drawGroundMarks(): Unit = {
    val c = client.chest
    if (c == null) return
    val sx = worldToScreenX(c.x, c.y).toFloat
    val sy = worldToScreenY(c.x, c.y).toFloat
    if (!onScreen(sx, sy)) return
    beginShapes()
    shapeBatch.fillOvalSoft(sx, sy + 1f, 24f, 10f, 0.02f, 0.01f, 0.05f, 0.30f, 0f, 16)
    shapeBatch.fillOvalSoft(sx, sy + 1f, 17f, 7f, 0.01f, 0.005f, 0.03f, 0.5f, 0f, 14)
    val pulse = 0.8f + 0.2f * Math.sin(frameTimeMs % PulseMs * (2 * Math.PI / PulseMs)).toFloat
    if (c.guards > 0) shapeBatch.fillOvalSoft(sx, sy, 34f, 15f, GuardR, GuardG, GuardB, 0.16f, 0f, 16)
    else {
      // Light on the ground only where the maps' own lights show (the dark ones): in daylight a
      // ring of the gold's colour does the same work, where added light is lost on sand and snow
      if (projectileLights) {
        shapeBatch.setAdditiveBlend(true)
        shapeBatch.fillOvalSoft(sx, sy, 46f, 21f, GoldR, GoldG, GoldB, 0.30f * pulse, 0f, 18)
        shapeBatch.setAdditiveBlend(false)
      }
      shapeBatch.fillOvalSoft(sx, sy, 36f, 16f, GoldR, GoldG, GoldB, 0.20f * pulse, 0f, 16)
      shapeBatch.strokeOval(sx, sy, 30f, 13f, 1.4f, GoldR, GoldG, GoldB, 0.5f * pulse, 18)
    }
  }

  /** The chest in the depth pass: a soft light behind it, the chest, and its glints. */
  def draw(c: Gold.ChestSeen): Unit = {
    val now = frameTimeMs
    val gx = worldToScreenX(c.x, c.y).toFloat
    val gy = worldToScreenY(c.x, c.y).toFloat
    val free = c.guards == 0
    val pulse = 0.8f + 0.2f * Math.sin(now % PulseMs * (2 * Math.PI / PulseMs)).toFloat
    val cy = gy - Lift
    if (free) lightSystem.addLight(gx, cy, 110f, GoldR, GoldG, GoldB, 0.34f * pulse)
    else lightSystem.addLight(gx, cy, 80f, GuardR, GuardG, GuardB, 0.16f)

    beginShapes()
    if (free) {
      val aura = (if (projectileLights) 0.34f else 0.16f) * pulse
      shapeBatch.fillOvalSoft(gx, cy, 30f, 30f, GoldR, GoldG, GoldB, aura, 0f, 20)
    }
    val region = ItemSprites.chest(open = false)
    if (region == null) {
      // No art to draw it with: a block of its colour, so it can still be found
      shapeBatch.fillRoundedRectSmooth(gx - 13f, cy - 10f, 26f, 20f, 4f, 0.62f, 0.36f, 0.14f, 1f, 0.45f, 0.24f, 0.09f, 1f)
      return
    }
    beginSprites()
    // Breathing while it can be opened, about its foot, so it never lifts off the ground
    val swell = if (free) 1f + 0.03f * Math.sin(now % BreathMs * (2 * Math.PI / BreathMs)).toFloat else 1f
    val size = Size * swell
    val top = gy - Foot * size
    if (free) spriteBatch.draw(region, gx - size * 0.5f, top, size, size)
    else spriteBatch.draw(region, gx - size * 0.5f, top, size, size, 0.80f, 0.74f, 0.78f, 1f)

    // Its glints, while it can be opened: a twinkle that comes and goes at one of three places on it
    if (free) {
      val phase = now % GlintPeriodMs
      if (phase < GlintMs) {
        val u = phase.toFloat / GlintMs
        val s = Math.sin(Math.PI * u).toFloat
        val at = ((now / GlintPeriodMs) % 3).toInt * 2
        val gs = GlintSize * (0.35f + 0.65f * s)
        val twinkle = ItemSprites.twinkle
        if (twinkle != null) spriteBatch.drawRotated(twinkle, gx + GlintAt(at) - gs * 0.5f, cy + GlintAt(at + 1) - gs * 0.5f,
          gs, gs, (u - 0.5f) * 1.1f, 1f, 1f, 1f, Math.min(1f, s * 1.8f))
      }
    }
  }

  /** A chest opened in front of us a moment ago: its lid up, fading, gold light over it and a burst
    * of coins out of it. Over the terrain, after the depth pass, for the second it lasts. */
  def drawOpened(): Unit = {
    val o = client.chestOpened
    if (o == null) return
    val age = frameTimeMs - o.atMs
    if (age < 0L || age >= OpenedMs) return
    val gx = worldToScreenX(o.x, o.y).toFloat
    val gy = worldToScreenY(o.x, o.y).toFloat
    if (!onScreen(gx, gy)) return
    if (o ne burstFor) {
      burstFor = o
      if (age < 250L) burst(gx, gy - Lift)
    }
    val u = age.toFloat / OpenedMs
    val fade = if (u < 0.6f) 1f else 1f - (u - 0.6f) / 0.4f
    beginShapes()
    shapeBatch.setAdditiveBlend(true)
    shapeBatch.fillOvalSoft(gx, gy - Lift - 14f * u, 40f + 30f * u, 40f + 30f * u, GoldR, GoldG, GoldB, 0.45f * (1f - u), 0f, 20)
    shapeBatch.setAdditiveBlend(false)
    val region = ItemSprites.chest(open = true)
    if (region != null) {
      beginSprites()
      val size = Size * (1f + 0.08f * Math.sin(Math.PI * Math.min(1f, u * 4f)).toFloat)
      spriteBatch.draw(region, gx - size * 0.5f, gy - Foot * size, size, size, 1f, 1f, 1f, fade)
    }
  }

  /** Coins and sparks thrown up out of the chest. */
  private def burst(sx: Float, sy: Float): Unit = {
    var k = 0
    while (k < Coins) {
      val angle = (-Math.PI / 2 + (rng.nextFloat() - 0.5f) * 2.2f).toFloat
      val speed = 60f + rng.nextFloat() * 90f
      combatParticles.emit(sx + (rng.nextFloat() - 0.5f) * 10f, sy, Math.cos(angle).toFloat * speed, Math.sin(angle).toFloat * speed,
        plife = 0.6f + rng.nextFloat() * 0.5f,
        pr = GoldR, pg = GoldG * (0.85f + 0.15f * rng.nextFloat()), pb = GoldB,
        palpha = 1f, psize = 2.2f + rng.nextFloat() * 1.6f,
        pgravity = 220f, pdrag = 0.8f, additive = projectileLights, pkind = ParticleSystem.KIND_SPARK)
      k += 1
    }
  }
}

private[render] object ChestPainter {
  /** How big a cell of the items' atlas is drawn for the chest, in world units: its art is about
    * seven tenths of its cell, so the chest is about a cell of the map across. */
  val Size = 58f
  /** How far down its cell the chest's foot is (generate_items.py's chest sits on this line). */
  val Foot = 0.80f
  /** How far over the ground the middle of it is. */
  val Lift = 15f
  /** How long a chest opened in front of us is shown going. */
  val OpenedMs = 1100L
  /** The coins it goes in. */
  val Coins = 26

  private val PulseMs = 1700L
  private val BreathMs = 2400L
  private val GlintPeriodMs = 1300L
  private val GlintMs = 520L
  private val GlintSize = 20f
  private val GlintAt: Array[Float] = Array(-13f, -11f, 14f, -5f, -4f, -17f)

  // The HUD's gold, and the dull red of a chest a guard still watches
  final val GoldR = 1f; final val GoldG = 0.80f; final val GoldB = 0.26f
  final val GuardR = 0.85f; final val GuardG = 0.22f; final val GuardB = 0.20f
}
