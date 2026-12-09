package com.gridgame.client.render
package world

import com.gridgame.common.model.WorldData

/**
 * The MMO's pets, drawn (design/mmo.md, *Pets*; render/CLAUDE.md, *The MMO's pets*): ours and everyone else's in our
 * sight, each walked by [[PetFollow]] after where its owner is drawn (us where the camera draws us, anyone else where
 * RemoteMotion does), its pictures [[PetSprites]]'. At every tier: a pet is something its owner paid for, not the
 * world's look.
 *
 * - [[beginFrame]] tells the follow who has pets and where they are drawn, lets a frame of it pass, and files every pet
 *   among the walls and the players, where the depth pass draws it ([[drawOne]]): a corgi behind a tree is behind it.
 * - [[drawGround]], with the players' shadows: each pet's shadow, smaller and fainter the higher it floats.
 * - [[drawOver]], over the depth pass: a pet's puff as it is put down or let go (a ring and sparks), and the hearts
 *   that go up over a happy one (three as it is adopted).
 *
 * Allocates nothing per frame but the iterator over whoever else has pets (none in a world nobody has any). A frame
 * with no pets (a lobby's map, nobody with one) costs a comparison.
 */
private[render] final class PetPainter(ctx: RenderContext) {
  import ctx._

  private val follow = new PetFollow
  private var on = false
  private var cell = 32f
  private var foot = 29f
  // The adoption last celebrated (the client's word on it), so each is once
  private var celebrated: com.gridgame.client.game.Pets.Adoption = _

  /** How many pets are shown: for the benches and the tests. */
  def shownCount: Int = {
    if (!on) return 0
    var n = 0; var s = 0
    while (s < follow.slots) { if (follow.shown(s)) n += 1; s += 1 }
    n
  }

  /** A frame of every pet in sight, and each filed for the depth pass. After the frame's entities are collected (it
    * asks where they are drawn), before anything is drawn. */
  def beginFrame(world: WorldData, dt: Float): Unit = {
    val ours = client.ourPets
    val others = client.othersWithPets
    on = client.isMmoMode && (com.gridgame.common.model.Pet.count(ours) > 0 || !others.isEmpty)
    if (!on) { follow.clear(); return }
    PetSprites.warm()
    cell = PetSprites.layout.cell.toFloat
    foot = PetSprites.layout.foot
    follow.begin(frameTimeMs)
    // us, where the camera draws us
    val us = client.getLocalPlayerId
    if (us != null && com.gridgame.common.model.Pet.count(ours) > 0) {
      val vx = camera.visualX; val vy = camera.visualY
      val x = if (vx.isNaN) client.getLocalPosition.getX.toFloat else vx.toFloat
      val y = if (vy.isNaN) client.getLocalPosition.getY.toFloat else vy.toFloat
      follow.owner(us, x, y, !client.getIsDead, ours, world, dt)
    }
    // ...and everyone else with pets in our sight, where they are drawn (where they stand, while they lie dead)
    if (!others.isEmpty) {
      val it = others.entrySet().iterator()
      while (it.hasNext) {
        val e = it.next()
        val p = client.getPlayers.get(e.getKey)
        if (p != null) {
          val motion = entityCollector.remoteVisualPositions.get(e.getKey)
          if (motion != null && !p.isDead) follow.owner(e.getKey, motion.x.toFloat, motion.y.toFloat, true, e.getValue, world, dt)
          else follow.owner(e.getKey, p.getPosition.getX.toFloat, p.getPosition.getY.toFloat, !p.isDead, e.getValue, world, dt)
        }
      }
    }
    follow.end()
    // A pet just adopted, ours or anyone's: its puff and joy, once
    val adoption = client.petAdopted
    if (adoption != null && (adoption ne celebrated)) {
      // (one heard a moment ahead of the frame's time waits for it; one long past is never celebrated)
      val age = frameTimeMs - adoption.atMs
      if (age > 1500L) celebrated = adoption
      else if (age >= -1000L) { celebrated = adoption; follow.celebrate(follow.slotFor(adoption.owner, adoption.place)) }
    }
    var s = 0
    while (s < follow.slots) {
      if (follow.shown(s)) entityCollector.filePet(follow.x(s), follow.y(s), s)
      s += 1
    }
  }

  @inline private def onScreen(sx: Float, sy: Float, pad: Float): Boolean =
    sx > -pad && sx < canvasW + pad && sy > -pad && sy < canvasH + pad

  /** On the ground, under everything that stands: each pet's shadow. */
  def drawGround(): Unit = {
    if (!on) return
    beginShapes()
    var s = 0
    while (s < follow.slots) {
      if (follow.shown(s)) {
        val sx = worldToScreenX(follow.x(s), follow.y(s)).toFloat
        val sy = worldToScreenY(follow.x(s), follow.y(s)).toFloat
        if (onScreen(sx, sy, 40f)) {
          val high = Math.min(1f, follow.z(s) / 24f)
          val w = 9.5f * (1f - 0.3f * high) * follow.grown(s)
          shapeBatch.fillOvalSoft(sx + 0.5f, sy + 0.5f, w, w * 0.42f, 0f, 0f, 0.05f, 0.3f * (1f - 0.5f * high), 0f, 14)
        }
      }
      s += 1
    }
  }

  /** The pet in slot `s`, in its place among the walls and the players (the depth pass). */
  def drawOne(s: Int): Unit = {
    if (!on || !follow.shown(s)) return
    val pet = follow.petOf(s)
    val region = PetSprites.region(pet, follow.pose(s))
    if (region == null) return
    val sx = worldToScreenX(follow.x(s), follow.y(s)).toFloat
    val sy = worldToScreenY(follow.x(s), follow.y(s)).toFloat - follow.z(s)
    val size = cell * PetScale * follow.grown(s)
    if (!onScreen(sx, sy, size)) return
    beginSprites()
    // its feet on the ground (or over it, floating), turned over to go left, its top leaning on a waddle
    val left = sx - size * 0.5f
    val top = sy - size * foot / cell
    val bottom = top + size
    val lean = follow.leanOf(s) * follow.grown(s)
    val u0 = if (follow.facesRight(s)) region.u else region.u2
    val u1 = if (follow.facesRight(s)) region.u2 else region.u
    spriteBatch.drawQuad(region.texture,
      left + lean, top, u0, region.v,
      left + size + lean, top, u1, region.v,
      left + size, bottom, u1, region.v2,
      left, bottom, u0, region.v2,
      1f, 1f, 1f, 1f)
  }

  /** Over the depth pass: the puffs, and the hearts over happy pets. */
  def drawOver(): Unit = {
    if (!on) return
    var any = false
    var s = 0
    while (s < follow.slots && !any) {
      if ((follow.shown(s) && (follow.puffAge(s) < PuffMs || follow.heartAge(s) >= 0L)) || follow.goneAge(s) >= 0L) any = true
      s += 1
    }
    if (!any) return
    beginShapes()
    s = 0
    while (s < follow.slots) {
      val gone = follow.goneAge(s)
      if (gone >= 0L) puff(worldToScreenX(follow.goneXOf(s), follow.goneYOf(s)).toFloat,
        worldToScreenY(follow.goneXOf(s), follow.goneYOf(s)).toFloat - 8f, gone / (PuffMs * 0.8f), s)
      if (follow.shown(s)) {
        val sx = worldToScreenX(follow.x(s), follow.y(s)).toFloat
        val sy = worldToScreenY(follow.x(s), follow.y(s)).toFloat - follow.z(s)
        if (onScreen(sx, sy, 60f)) {
          val pa = follow.puffAge(s)
          if (pa < PuffMs) puff(sx, sy - 8f, pa / PuffMs.toFloat, s)
          val ha = follow.heartAge(s)
          if (ha >= 0L) {
            // one heart going up, swaying; three as it is adopted
            val many = if (follow.adoptedAge(s) < 2500L) 3 else 1
            var k = 0
            while (k < many) {
              val age = (ha - k * 260L).toFloat / PetFollow.HeartMs
              if (age >= 0f && age < 1f) {
                val hx = sx + (k - (many - 1) * 0.5f) * 7f + Math.sin(age * 9f + s).toFloat * 2.2f
                val hy = sy - cell * PetScale * 0.78f - age * 18f
                val r = 2.6f * (0.6f + 0.4f * Math.min(1f, age * 5f))
                heart(hx, hy, r, if (age > 0.6f) (1f - age) / 0.4f else 1f)
              }
              k += 1
            }
          }
        }
      }
      s += 1
    }
  }

  /** A puff at (x, y) on the screen, `k` of the way through (0 to 1): a soft ring going out and white sparks. */
  private def puff(x: Float, y: Float, k: Float, seed: Int): Unit = {
    if (k < 0f || k >= 1f) return
    val a = 1f - k
    val r = 6f + k * 14f
    shapeBatch.fillOvalSoft(x, y, r, r * 0.8f, 1f, 1f, 1f, 0.35f * a, 0f, 16)
    var i = 0
    while (i < 6) {
      val ang = i * 1.0472f + seed * 0.7f
      val d = 5f + k * 16f
      shapeBatch.fillOval(x + Math.cos(ang).toFloat * d, y + Math.sin(ang).toFloat * d * 0.8f, 1.4f * a + 0.3f, 1.4f * a + 0.3f,
        1f, 0.92f, 0.96f, 0.9f * a, 6)
      i += 1
    }
  }

  /** A heart at (x, y) on the screen, `r` across a lobe, fading by `a`: two round lobes over a point, a pink with a
    * lighter shine and a dark rim, as the HUD's own marks are drawn. */
  private def heart(x: Float, y: Float, r: Float, a: Float): Unit = {
    hx(0) = x - r * 1.96f; hy(0) = y + r * 0.2f
    hx(1) = x + r * 1.96f; hy(1) = y + r * 0.2f
    hx(2) = x; hy(2) = y + r * 2.5f
    // a dark rim, then the heart
    shapeBatch.fillOval(x - r * 0.95f, y - r * 0.15f, r * 1.25f, r * 1.25f, 0.45f, 0.08f, 0.2f, 0.85f * a, 12)
    shapeBatch.fillOval(x + r * 0.95f, y - r * 0.15f, r * 1.25f, r * 1.25f, 0.45f, 0.08f, 0.2f, 0.85f * a, 12)
    rim(0) = x - r * 2.25f; rimY(0) = y + r * 0.05f
    rim(1) = x + r * 2.25f; rimY(1) = y + r * 0.05f
    rim(2) = x; rimY(2) = y + r * 2.95f
    shapeBatch.fillPolygon(rim, rimY, 3, 0.45f, 0.08f, 0.2f, 0.85f * a)
    shapeBatch.fillOval(x - r * 0.95f, y - r * 0.15f, r, r, 1f, 0.38f, 0.55f, a, 12)
    shapeBatch.fillOval(x + r * 0.95f, y - r * 0.15f, r, r, 1f, 0.38f, 0.55f, a, 12)
    shapeBatch.fillPolygon(hx, hy, 3, 1f, 0.38f, 0.55f, a)
    shapeBatch.fillOval(x - r * 1.25f, y - r * 0.5f, r * 0.36f, r * 0.3f, 1f, 0.9f, 0.94f, 0.9f * a, 8)
  }
  private val hx = new Array[Float](3)
  private val hy = new Array[Float](3)
  private val rim = new Array[Float](3)
  private val rimY = new Array[Float](3)

  /** How big a pet is drawn, its sheet's cell to the world's units. */
  private val PetScale = 1.2f
  /** How long a puff lasts. */
  private val PuffMs = 520L
}
