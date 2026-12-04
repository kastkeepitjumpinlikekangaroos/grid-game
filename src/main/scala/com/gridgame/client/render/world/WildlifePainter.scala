package com.gridgame.client.render
package world

import com.gridgame.client.gl.RenderQuality
import com.gridgame.common.model.WorldData

/**
 * The world's wildlife, drawn (Wildlife, which says where each creature is and what it is doing;
 * WildlifeSprites, its pictures; design/mmo.md, *Wildlife*): only in the MMO's world, and not at Low.
 *
 * - [[beginFrame]] tells the wildlife who is walking about on the screen (us, and everyone the frame draws:
 *   players, mobs, a town's people), lets a frame of it pass, and files every creature that is on the ground
 *   among the walls and the players, where the depth pass draws it ([[drawOne]]): a rabbit behind a tree is
 *   behind it.
 * - [[drawGround]], with the players' shadows: each creature's shadow (one in the air has it under it, fainter
 *   the higher it is), the rings where something went into the water, a duck's ripple, and what swims under
 *   the surface.
 * - [[drawAir]], over the depth pass: what is in the air, turned the way it flies, and the lights of those
 *   that are lights (a wisp over a fen, a moth by a lava field).
 *
 * Allocates nothing per frame. A frame with no wildlife (a lobby's map, a building's inside, Low) costs a
 * comparison.
 */
private[render] final class WildlifePainter(ctx: RenderContext) {
  import ctx._

  private val life = new Wildlife
  // Who is walking about on the screen this frame, in cells
  private val walkerX = new Array[Float](96)
  private val walkerY = new Array[Float](96)
  private var on = false
  private var cell = 24f
  private var foot = 19f

  /** How many creatures are alive: for the benches. */
  def alive: Int = if (on) life.alive else 0

  /** A frame of the wildlife of `world`, and those of it on the ground filed for the depth pass. After the
    * frame's entities are collected (it asks where they stand), before anything is drawn. */
  def beginFrame(world: WorldData, dt: Float): Unit = {
    val much = if (living) RenderQuality.wildlife else 0f
    val fauna = if (much > 0f) Wildlife.Fauna.of(world) else Wildlife.Fauna.None
    on = fauna.homes.length > 0
    if (!on) { if (life.slots > 0) life.clear(); return }
    // its pictures on the GPU with the world's first frame, not with the first rabbit
    WildlifeSprites.warm()
    cell = WildlifeSprites.layout.cell.toFloat
    foot = WildlifeSprites.layout.foot
    var n = 0
    if (!client.getIsDead) { walkerX(0) = camera.visualX.toFloat; walkerY(0) = camera.visualY.toFloat; n = 1 }
    var i = 0
    while (i < entityCollector.standing && n < walkerX.length) {
      walkerX(n) = entityCollector.standingX(i).toFloat; walkerY(n) = entityCollector.standingY(i).toFloat
      n += 1; i += 1
    }
    life.update(world, fauna, dt, Wind.seconds(frameTimeMs), viewStartX, viewStartY, viewEndX, viewEndY, walkerX, walkerY, n, much)
    i = 0
    while (i < life.slots) {
      if (life.shown(i) && life.grounded(i) && !life.kindOf(i).under) entityCollector.fileWildlife(life.x(i), life.y(i), i)
      i += 1
    }
  }

  @inline private def onScreen(sx: Float, sy: Float, pad: Float): Boolean =
    sx > -pad && sx < canvasW + pad && sy > -pad && sy < canvasH + pad

  /** On the ground, under everything that stands: shadows, rings on the water, and what swims under it. */
  def drawGround(): Unit = {
    if (!on) return
    beginShapes()
    var i = 0
    while (i < life.slots) {
      if (life.shown(i)) {
        val k = life.kindOf(i)
        val sx = worldToScreenX(life.x(i), life.y(i)).toFloat
        val sy = worldToScreenY(life.x(i), life.y(i)).toFloat
        if (onScreen(sx, sy, 40f)) {
          val a = life.alpha(i)
          if (k.afloat) {
            // what paddles parts the water: a ring round it, wider and fainter as it bobs
            if (k.way == Wildlife.Paddler && !k.under) {
              val beat = (frameTimeMs % 1800L) / 1800f
              val r = 6f * k.size + beat * 4f
              shapeBatch.fillArcBand(sx, sy + 1f, r, r * 0.45f, r + 1.2f, (r + 1.2f) * 0.45f, 0f, 6.2831853f, 12,
                0.92f, 0.97f, 1f, 0.3f * (1f - beat) * a, 0.3f * (1f - beat) * a)
            }
          } else if (k.glow == 0 || k.look != null) {
            // its shadow where it stands, or under it: smaller and fainter the higher it is
            val high = Math.min(1f, life.z(i) / 240f)
            val w = (if (k.way == Wildlife.Soarer && k.look != null && k.turns != Wildlife.TurnNone) 8.5f else 4.4f) * k.size * (1f - 0.35f * high)
            shapeBatch.fillOvalSoft(sx + 1f, sy + 1f, w, w * 0.45f, 0f, 0f, 0.04f, 0.24f * (1f - 0.6f * high) * a, 0f, 10)
          }
        }
      }
      i += 1
    }
    // Rings spreading where something went in or came out
    var s = 0
    while (s < life.splashes) {
      val age = life.splashAgeOf(s)
      if (age >= 0f) {
        val sx = worldToScreenX(life.splashXOf(s), life.splashYOf(s)).toFloat
        val sy = worldToScreenY(life.splashXOf(s), life.splashYOf(s)).toFloat
        if (onScreen(sx, sy, 30f)) {
          val p = age / Wildlife.SplashS
          var ring = 0
          while (ring < 2) {
            val q = p - ring * 0.22f
            if (q > 0f) {
              val r = 2f + q * 13f
              val al = 0.42f * (1f - q)
              shapeBatch.fillArcBand(sx, sy, r, r * 0.45f, r + 1.5f, (r + 1.5f) * 0.45f, 0f, 6.2831853f, 12,
                0.92f, 0.97f, 1f, al, al)
            }
            ring += 1
          }
        }
      }
      s += 1
    }
    // What swims under the surface, faint
    i = 0
    while (i < life.slots) {
      if (life.shown(i) && life.kindOf(i).under) sprite(i, UnderAlpha)
      i += 1
    }
  }

  /** The creature in slot `i`, in its place among the walls and the players (the depth pass). */
  def drawOne(i: Int): Unit = if (on && life.shown(i)) sprite(i, 1f)

  /** Over the depth pass: what is in the air, and the lights of those that are lights. */
  def drawAir(): Unit = {
    if (!on) return
    var lit = false
    var i = 0
    while (i < life.slots) {
      if (life.shown(i) && !life.grounded(i)) {
        val k = life.kindOf(i)
        if (k.look != null) sprite(i, 1f)
        if (k.glow != 0) lit = true
      }
      i += 1
    }
    if (!lit) return
    // Those that are lights: a wisp is nothing else; a glowing moth, a drone's lamp have theirs over them. As
    // light where the scene is dark, and faint by day
    beginShapes()
    shapeBatch.setAdditiveBlend(true)
    val dark = projectileLights
    i = 0
    while (i < life.slots) {
      if (life.shown(i) && !life.grounded(i)) {
        val k = life.kindOf(i)
        if (k.glow != 0) {
          val sx = worldToScreenX(life.x(i), life.y(i)).toFloat
          val sy = worldToScreenY(life.x(i), life.y(i)).toFloat - life.z(i)
          if (onScreen(sx, sy, 40f)) {
            intToRGB(k.glow)
            val a = life.alpha(i)
            // each breathing in its own time
            val breath = 0.75f + 0.25f * Wind.sin(frameTimeMs % 100000L * 0.004f + i * 1.7f)
            if (k.look == null) {
              shapeBatch.fillOvalSoft(sx, sy, 9f, 9f, _rgb_r, _rgb_g, _rgb_b, (if (dark) 0.5f else 0.3f) * breath * a, 0f, 12)
              shapeBatch.fillOvalSoft(sx, sy, 3.2f, 3.2f, 1f, 1f, 1f, 0.7f * breath * a, 0f, 8)
            } else shapeBatch.fillOvalSoft(sx, sy, 7f, 7f, _rgb_r, _rgb_g, _rgb_b, (if (dark) 0.3f else 0.12f) * breath * a, 0f, 10)
            if (dark) lightSystem.addLight(sx, sy + life.z(i), if (k.look == null) 56f else 34f, _rgb_r, _rgb_g, _rgb_b,
              (if (k.look == null) 0.22f else 0.1f) * breath * a)
          }
        }
      }
      i += 1
    }
    shapeBatch.setAdditiveBlend(false)
  }

  /** The creature in slot `i`'s picture: standing on its feet where it is, turned to the side it is going, or,
    * in the air, about its middle and turned the way it flies. */
  private def sprite(i: Int, alpha: Float): Unit = {
    val k = life.kindOf(i)
    val look = WildlifeSprites.lookOf(k)
    if (look == null) return
    val region = WildlifeSprites.region(look, look.column(life.poseOf(i), life.beatOf(i)))
    if (region == null) return
    val sx = worldToScreenX(life.x(i), life.y(i)).toFloat
    val sy = worldToScreenY(life.x(i), life.y(i)).toFloat - life.z(i)
    val size = cell * k.size
    if (!onScreen(sx, sy, size)) return
    val a = life.alpha(i) * alpha
    // the way it goes across the screen and down it
    val across = life.goingX(i) - life.goingY(i)
    val down = (life.goingX(i) + life.goingY(i)) * 0.5f
    beginSprites()
    val centred = !life.grounded(i) || k.under || k.way == Wildlife.Leaper
    if (centred && k.turns != Wildlife.TurnNone && k.way != Wildlife.Leaper) {
      val turn = Math.atan2(down, across).toFloat + (if (k.turns == Wildlife.TurnUp) 1.5707964f else 0f)
      spriteBatch.drawRotated(region, sx - size * 0.5f, sy - size * 0.5f, size, size, turn, 1f, 1f, 1f, a)
    } else {
      val left = sx - size * 0.5f
      val top = if (centred) sy - size * 0.5f else sy - size * foot / cell
      // drawn facing right: turned over for one going left
      val u0 = if (across < 0f) region.u2 else region.u
      val u1 = if (across < 0f) region.u else region.u2
      spriteBatch.drawQuad(region.texture,
        left, top, u0, region.v,
        left + size, top, u1, region.v,
        left + size, top + size, u1, region.v2,
        left, top + size, u0, region.v2,
        1f, 1f, 1f, a)
    }
  }

  private val UnderAlpha = 0.5f
}
