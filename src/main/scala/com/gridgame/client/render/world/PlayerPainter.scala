package com.gridgame.client.render
package world

import com.gridgame.client.i18n.I18n
import com.gridgame.common.Constants
import com.gridgame.common.model._

import java.util.UUID

/**
 * Players: everyone else walked along the cells they were heard on (RemoteMotion), and us, each as
 * a sprite and the effects on them, standing on a shadow drawn with the ground (drawGroundMarks),
 * and the name plate and health bar that are drawn over the finished frame (WorldOverlayPainter). A
 * raised barrier is noted for BarrierPainter; a dash leaves a trail of after-images.
 *
 * A sprite stands with its soles on the point of the ground its player is at, which is where its
 * shadow is: a frame's foot line (Constants.SPRITE_FOOT_LINE), not its bottom edge, which is some
 * way under the feet. What is drawn on a player is centred on the middle of the figure and their
 * plate hangs over their head (PLAYER_MIDDLE_ABOVE_FEET, PLAYER_PLATE_ABOVE_FEET), all measured
 * from the soles. See render/CLAUDE.md, *A player stands on the ground*.
 *
 * In the MMO's world one of a town's people is rimmed in a friend's sky blue, but in red while the
 * town wants us (we broke its peace, and they are after us), and whoever a town wants has their plate
 * lettered WANTED (WorldOverlayPainter; design/mmo.md, *Townsfolk*). Whoever is drunk sways as they stand
 * and walk, their figure leaning from side to side about their feet, and hops as they hiccup; whoever has
 * just drunk is drawn drinking it (DrunkPainter, DrunkLook; design/mmo.md, *Taverns*).
 *
 * Nobody is still (render/CLAUDE.md, *A player is never still*): which of its sheet's poses a figure
 * is drawn in is SpritePose's to say (standing idle, the walk, the pose a shot is charged in, an
 * attack's strike and recovery), it faces the way it last stepped or attacked as the screen sees it
 * (SpriteSheet.facing: ours is the client's, everyone else's is kept here from the cells they are
 * heard on), and it is thrown a little toward its aim at the instant it strikes.
 */
private[render] final class PlayerPainter(ctx: RenderContext, barriers: BarrierPainter, effects: StatusEffectPainter,
                                          glows: GlowEffectPainter, overlay: WorldOverlayPainter, drunks: DrunkPainter) {
  import ctx._
  import GlowEffectPainter._

  // What is kept of everyone else from frame to frame: the cell they were last heard on (a new one
  // has them walking, and turns them), which way they face on the screen, and the attack last seen
  private final class Look(var x: Int, var y: Int, var facing: Direction) {
    var movingUntil = 0L
    var attackAt = 0L
  }
  private val looks = new java.util.HashMap[UUID, Look]()
  // Each traveller's name in the player's language (design/mmo.md, *Escorts*), made as first drawn
  private val travellerNames = new Array[String](NpcDef.all.size)

  private def travellerName(who: NpcDef): String = {
    var s = travellerNames(who.id)
    if (s == null) { s = I18n.npcName(who); travellerNames(who.id) = s }
    s
  }

  // How far the figure being drawn is thrown toward its aim by a blow (SpritePose.lunge), on the screen
  private var lungeX = 0f
  private var lungeY = 0f

  private def lungeToward(amount: Float, aimDx: Float, aimDy: Float): Unit = {
    if (amount <= 0f || (aimDx == 0f && aimDy == 0f)) { lungeX = 0f; lungeY = 0f; return }
    // the world lies as a diamond: +x down the screen to the right, +y down it to the left, half as tall
    val sx = aimDx - aimDy
    val sy = (aimDx + aimDy) * 0.5f
    val len = Math.sqrt(sx * sx + sy * sy).toFloat
    val k = if (len > 1e-4f) amount * SpritePose.LungeUnits / len else 0f
    lungeX = sx * k
    lungeY = sy * k
  }

  private def drawShadow(screenX: Double, screenY: Double): Unit = {
    beginShapes()
    val sx = screenX.toFloat + 2f
    val sy = screenY.toFloat + 1f
    // 3-layer composite shadow for depth
    // Outer soft blur (large, very transparent)
    shapeBatch.fillOvalSoft(sx, sy, 28f, 11f, 0.02f, 0.01f, 0.05f, 0.18f, 0f, 16)
    // Mid contact shadow (medium, darker)
    shapeBatch.fillOvalSoft(sx, sy, 22f, 9f, 0.02f, 0.01f, 0.05f, 0.32f, 0f, 14)
    // Inner hard contact (small, darkest)
    shapeBatch.fillOvalSoft(sx, sy, 14f, 6f, 0.01f, 0.005f, 0.03f, 0.45f, 0.12f, 12)
    // Subtle bright ring for visibility on dark terrain
    shapeBatch.strokeOval(sx, sy, 24f, 10f, 1f, 0.7f, 0.7f, 0.8f, 0.12f, 14)
  }

  /**
   * How high a player knocked up by a Launch is drawn above their shadow, in world units: up fast,
   * hanging at the top, and down as the stun under it ends, over however long it lasts. Their
   * shadow stays on the ground (drawGroundMarks), which is what reads as height.
   */
  private def airLift(from: Long, until: Long): Double = PlayerPainter.airLiftAt(frameTimeMs, from, until)

  @inline private def onScreen(sx: Double, sy: Double): Boolean =
    sx > -60 && sx < canvasW + 60 && sy > -60 && sy < canvasH + 60

  /**
   * What lies on the ground under the players, drawn with the ground before the depth pass:
   * everyone's shadow where they are drawn, and our gold ring. Both are wider than a tile (the
   * shadow 56 units across, the ring 68 to a tile's 40). Drawn with the sprite, in its place among
   * the walls, they lay over the foot of a wall beside or behind the player; on the ground, a wall
   * in front covers its part of them, as it covers a trap.
   */
  def drawGroundMarks(): Unit = {
    beginShapes()
    // Everyone else the depth pass will draw, where RemoteMotion has them (EntityCollector)
    var i = 0
    while (i < entityCollector.standing) {
      val wx = entityCollector.standingX(i); val wy = entityCollector.standingY(i)
      val sx = worldToScreenX(wx, wy)
      val sy = worldToScreenY(wx, wy)
      if (onScreen(sx, sy)) drawShadow(sx, sy)
      i += 1
    }
    // Us, where the camera draws us, under a pulsing gold ring and its soft glow (none watching a bout of a tavern's
    // pit: the camera is on whom we watch, and nobody of ours is in it)
    if (!client.getIsDead && !client.isWatching) {
      val screenX = worldToScreenX(camera.visualX, camera.visualY)
      val screenY = worldToScreenY(camera.visualX, camera.visualY)
      val sx = screenX.toFloat + 2f
      val sy = screenY.toFloat + 1f
      val pulse = (0.45f + 0.20f * Math.sin(animTickF * 0.08).toFloat)
      // Soft glow under feet
      shapeBatch.fillOvalSoft(sx, sy, 34f, 14f, 1f, 0.85f, 0.3f, (0.08f + 0.06f * pulse), 0f, 16)
      // Outer bright ring
      shapeBatch.strokeOval(sx, sy, 30f, 12f, 1.5f, 1f, 0.85f, 0.3f, pulse, 16)
      // Inner tighter ring
      shapeBatch.strokeOval(sx, sy, 26f, 10f, 0.8f, 1f, 0.85f, 0.3f, pulse * 0.6f, 14)
      drawShadow(screenX, screenY)
    }
  }

  // The figure being drawn, drunk (DrunkLook): how far it leans (a shear about its feet), sways from side to
  // side and is off the ground with a hiccup, and its seed. All nothing for someone sober
  private var drunkLean = 0f
  private var drunkSway = 0f
  private var drunkHop = 0f
  private var drunkSeed = 0

  private def figureDrunk(drunk: Float, seed: Int): Unit = {
    drunkSeed = seed
    if (drunk <= 0f) { drunkLean = 0f; drunkSway = 0f; drunkHop = 0f; return }
    val now = frameTimeMs
    drunkLean = DrunkLook.lean(drunk, now, seed)
    drunkSway = DrunkLook.sway(drunk, now, seed)
    drunkHop = DrunkLook.hop(DrunkLook.hiccupAge(drunk, now, seed))
  }

  /**
   * A copy of the figure (its rim or itself) at (x, y), w x h: as it always was, or leaning by the figure's lean,
   * its soles staying where they are and its head out to the side (DrunkLook.lean, a shear about the foot line).
   */
  private def figure(region: com.gridgame.client.gl.TextureRegion, x: Float, y: Float, w: Float, h: Float,
                     r: Float, g: Float, b: Float, a: Float): Unit = {
    val lean = drunkLean
    if (lean == 0f) { spriteBatch.draw(region, x, y, w, h, r, g, b, a); return }
    val feet = y + h * Constants.SPRITE_FOOT_LINE.toFloat
    val top = lean * (feet - y)
    val bottom = lean * (feet - y - h)
    spriteBatch.drawQuad(region.texture,
      x + top, y, region.u, region.v,
      x + w + top, y, region.u2, region.v,
      x + w + bottom, y + h, region.u2, region.v2,
      x + bottom, y + h, region.u, region.v2,
      r, g, b, a)
  }

  def drawPlayer(player: Player, wx: Double, wy: Double): Unit = {
    val screenX = worldToScreenX(wx, wy)
    // Lifted off their shadow while knocked up (a Launch)
    val screenY = worldToScreenY(wx, wy) -
      (if (player.isAirborne) airLift(player.getAirborneFrom, player.getAirborneUntil) else 0.0)
    // Drunk (the MMO's taverns): how much, and so how far they lean and sway, and whether they hop with a hiccup
    val drunk = player.drunk.intensity(frameTimeMs)
    figureDrunk(drunk, DrunkLook.seedOf(player.getId))
    val displaySz = Constants.PLAYER_DISPLAY_SIZE_PX
    val spriteCenter = screenY - Constants.PLAYER_MIDDLE_ABOVE_FEET

    // Movement detection: a new cell has them walking, and turns them the way they stepped
    val now = frameTimeMs
    val playerId = player.getId
    val pos = player.getPosition
    // A knockback sliding them is a shove, not a walk: no stride, dust or afterimage, and no turn
    val motion = entityCollector.remoteVisualPositions.get(playerId)
    val shoved = motion != null && motion.isSliding
    var look = looks.get(playerId)
    if (look == null) {
      look = new Look(pos.getX, pos.getY, player.getDirection)
      look.movingUntil = now + 200
      looks.put(playerId, look)
    } else if (look.x != pos.getX || look.y != pos.getY) {
      look.movingUntil = now + 200
      if (!shoved) look.facing = SpriteSheet.facing(Integer.signum(pos.getX - look.x), Integer.signum(pos.getY - look.y), look.facing)
      look.x = pos.getX
      look.y = pos.getY
    }
    val isMoving = !shoved && now < look.movingUntil

    // The pose: an attack seen (which also turns them to face it, and they go on facing it), a
    // charge held, the walk, or standing idle in their own time
    val attack = client.attackSeen(playerId)
    val attackAt = if (attack != null) attack.at else 0L
    val aimDx = if (attack != null) attack.dx else 0f
    val aimDy = if (attack != null) attack.dy else 0f
    if (attackAt != look.attackAt) {
      look.attackAt = attackAt
      if (aimDx != 0f || aimDy != 0f) look.facing = SpriteSheet.facingAim(aimDx, aimDy)
    }
    val frame = SpritePose.column(now, attackAt, player.getChargeLevel > 0, isMoving, playerId.hashCode())
    val facing = SpritePose.facing(now, attackAt, aimDx, aimDy, look.facing)
    lungeToward(SpritePose.lunge(now, attackAt), aimDx, aimDy)

    val playerIsPhased = player.isPhased

    // Player light — color-matched to character, charge-reactive
    intToRGB(player.getColorRGB)
    val playerLR = _rgb_r; val playerLG = _rgb_g; val playerLB = _rgb_b
    val chargeIntensity = if (player.getChargeLevel > 0) 0.2f + (player.getChargeLevel / 100f) * 0.4f else 0.2f
    val playerLightRadius = 50f + (player.getChargeLevel / 100f) * 40f
    lightSystem.addLight(screenX.toFloat, spriteCenter.toFloat, playerLightRadius, playerLR, playerLG, playerLB, chargeIntensity)
    // Shield blue glow
    if (player.hasShield) lightSystem.addLight(screenX.toFloat, spriteCenter.toFloat, 60f, 0.3f, 0.5f, 1f, 0.15f)
    // Burn orange glow
    if (player.isBurning) lightSystem.addLight(screenX.toFloat, spriteCenter.toFloat, 50f, 1f, 0.45f, 0.05f, 0.15f)
    // Frozen blue glow, or a warm one for the stun that wears the same freeze
    if (player.isFrozen && !player.isStunned) lightSystem.addLight(screenX.toFloat, spriteCenter.toFloat, 45f, 0.5f, 0.8f, 1f, 0.12f)
    if (player.isStunned) lightSystem.addLight(screenX.toFloat, spriteCenter.toFloat, 45f, 1f, 0.85f, 0.3f, 0.12f)
    // Poison green glow
    if (player.isPoisoned) lightSystem.addLight(screenX.toFloat, spriteCenter.toFloat, 45f, 0.3f, 0.9f, 0.25f, 0.13f)

    // Pre-player non-additive effects
    if (!playerIsPhased) {
      if (player.hasShield) effects.drawShieldBubble(screenX, spriteCenter, client.getPlayerHitTime(playerId))
    }
    // A barrier stands in front of them; it is drawn after the entity pass (drawBarriers)
    barriers.note(playerId, wx, wy, player.getBarrierAngle, player.getBarrierRaisedAt, player.getBarrierUntil,
      (client.localTeamId != 0 && player.getTeamId == client.localTeamId) || client.isFellow(playerId))

    // Their shadow is on the ground already (drawGroundMarks)

    // Remote player footstep dust (sparse, distance-culled)
    val dustDx = wx - camera.visualX; val dustDy = wy - camera.visualY
    if (isMoving && dustDx * dustDx + dustDy * dustDy < 64 && rng.nextFloat() < 0.03f) {
      val sx = screenX.toFloat; val sy = screenY.toFloat
      combatParticles.emit(
        sx + rng.nextFloat() * 6f - 3f, sy + rng.nextFloat() * 2f,
        rng.nextFloat() * 6f - 3f, -(2f + rng.nextFloat() * 3f),
        plife = 0.35f + rng.nextFloat() * 0.2f,
        pr = 0.55f, pg = 0.50f, pb = 0.42f, palpha = 0.18f,
        psize = 1.5f + rng.nextFloat() * 1.5f,
        pgravity = 5f, shrink = false, soft = true, pkind = ParticleSystem.KIND_SMOKE
      )
    }

    // Sprite — flash red/white on hit
    val hitTime = client.getPlayerHitTime(playerId)
    val hitFlash = if (hitTime > 0) {
      val el = frameTimeMs - hitTime
      if (el < HIT_ANIMATION_MS) (1.0 - el.toDouble / HIT_ANIMATION_MS).toFloat else 0f
    } else 0f
    val region = GLSpriteGenerator.getSpriteRegion(facing, frame, player.getCharacterId)
    if (region != null) {
      val alpha = if (playerIsPhased) 0.4f else 1f
      val g = 1f - hitFlash * 0.7f
      val b = 1f - hitFlash * 0.7f
      // Hit scale pulse — sprites grow 18% on impact then shrink back (standing, the sheet's own
      // idle frames breathe: nothing is scaled for that)
      val hitScale = 1f + hitFlash * 0.18f
      val spriteW = displaySz.toFloat * hitScale
      val spriteH = displaySz.toFloat * hitScale
      val drawX = (screenX - spriteW / 2.0).toFloat + drunkSway + lungeX
      // The soles on the ground, whatever size it has swollen to (Constants.SPRITE_FOOT_LINE), or a hiccup's hop off it
      val drawY = (screenY - spriteH * Constants.SPRITE_FOOT_LINE).toFloat - drunkHop + lungeY
      beginSprites()
      // Movement afterimage — ghost sprite trailing behind nearby moving players
      val aimDx = wx - camera.visualX; val aimDy = wy - camera.visualY
      if (isMoving && hitFlash < 0.1f && aimDx * aimDx + aimDy * aimDy < 36) {
        spriteBatch.draw(region, drawX + 1.5f, drawY + 0.8f, spriteW, spriteH, 0.6f, 0.6f, 0.8f, 0.12f)
      }
      // Player outline: glow brighter on hit. One of a town's people is a friend's sky blue, until
      // the town wants us; a traveller walking with someone is the gold of the world's people, whom
      // they are (design/mmo.md, *Escorts*); our hireling is ours, in the leaf of a friend at our side
      // (*Hirelings*), and anyone else's is red, as the player whose side they are on
      val isLocal = playerId == client.getLocalPlayerId
      val traveller = !isLocal && Escort.is(playerId)
      // (one of our party of players, too: a friend at our side, *Parties*)
      val ours = !isLocal && (client.isOurHireling(playerId) || client.isFellow(playerId))
      val friendly = !isLocal && !traveller && Townsfolk.is(playerId) && !client.wantedByTown
      val outR = if (isLocal) 1f else if (traveller) 1f else if (ours) 0.29f + hitFlash * 0.2f else if (friendly) 0.30f + hitFlash * 0.2f else 0.8f + hitFlash * 0.2f
      val outG = if (isLocal) 1f else if (traveller) 0.788f else if (ours) 0.847f else if (friendly) 0.72f else 0.2f
      val outB = if (isLocal) 1f else if (traveller) 0.247f else if (ours) 0.51f else if (friendly) 1f else 0.2f
      val outA = (if (traveller || ours) 0.65f else 0.5f) + hitFlash * 0.3f
      val outOff = 1f + hitFlash * 0.5f
      figure(region, drawX - outOff, drawY, spriteW, spriteH, outR, outG, outB, outA)
      figure(region, drawX + outOff, drawY, spriteW, spriteH, outR, outG, outB, outA)
      figure(region, drawX, drawY - outOff, spriteW, spriteH, outR, outG, outB, outA)
      figure(region, drawX, drawY + outOff, spriteW, spriteH, outR, outG, outB, outA)
      figure(region, drawX, drawY, spriteW, spriteH, 1f, g, b, alpha)
    }
    // A drink just drunk, in their hand in front of them; their hiccups and bubbles over the finished frame
    drunks.drawDrinking(screenX + drunkSway, screenY - drunkHop, player.drunk.drankAt, facing == Direction.Left)
    if (!player.isDead) drunks.note(screenX + drunkSway, screenY - drunkHop, drunkSeed, drunk)

    // Post-player non-additive effects. A stun is a freeze underneath (Player.tryStun), so the
    // two flags come together and the stars stand in for the ice.
    if (player.isStunned) effects.drawStunnedEffect(screenX, spriteCenter)
    else if (player.isFrozen) effects.drawFrozenEffect(screenX, spriteCenter)
    if (player.isPoisoned) effects.drawPoisonEffect(screenX, spriteCenter)
    if (player.isRooted) effects.drawRootedEffect(screenX, spriteCenter)
    if (player.isSlowed) effects.drawSlowedEffect(screenX, spriteCenter)
    if (player.hasSpeedBoost) effects.drawSpeedBoostEffect(screenX, spriteCenter, facing.id)
    if (player.hasLifeSteal && !playerIsPhased) effects.drawLifeStealEffect(screenX, spriteCenter)

    // Defer additive effects to batch pass
    var fxFlags = 0
    if (player.hasGemBoost && !playerIsPhased) fxFlags |= FX_GEM
    if (player.getChargeLevel > 0 && !playerIsPhased) fxFlags |= FX_CHARGE
    if (playerIsPhased) fxFlags |= FX_PHASED
    if (player.isBurning) fxFlags |= FX_BURN
    fxFlags |= FX_HIT // hitTime checked inside Inner method
    if (fxFlags != 0) glows.deferAdditive(screenX, spriteCenter, fxFlags, player.getChargeLevel, hitTime, playerId, player.getColorRGB)

    // Health bar + name (deferred to batch pass): what they are to a town, in the MMO's world; a
    // traveller walking with someone by their own name, in the gold of the world's people
    val traveller = Escort.whoIs(playerId)
    // One of our party of players by their own name (design/mmo.md, *Parties*)
    val fellow = client.isFellow(playerId)
    val charName = if (traveller != null) travellerName(traveller) else if (fellow) player.getName
                   else I18n.characterName(CharacterDef.get(player.getCharacterId))
    val kind =
      if (traveller != null) WorldOverlayPainter.Traveller
      else if (fellow) WorldOverlayPainter.Fellow
      else if (Townsfolk.is(playerId)) WorldOverlayPainter.Townsperson
      // A hireling (design/mmo.md, *Hirelings*): ours in leaf (one of a party of them, their health alone),
      // anyone else's on a steel-rimmed plate, someone's
      else if (Hireling.is(playerId)) {
        if (!client.isOurHireling(playerId)) WorldOverlayPainter.HiredByAnother
        else if (client.hireCount > 1) WorldOverlayPainter.HiredInAParty
        else WorldOverlayPainter.Hired
      }
      else if (player.isWantedByTown && !player.isDead) WorldOverlayPainter.Wanted
      else WorldOverlayPainter.Plain
    overlay.deferHealthBar(screenX, screenY - Constants.PLAYER_PLATE_ABOVE_FEET, player.getHealth, player.getMaxHealth, player.getTeamId, player.getId, charName, kind)
  }

  def drawLocal(wx: Double, wy: Double): Unit = {
    val screenX = worldToScreenX(wx, wy)
    val screenY = worldToScreenY(wx, wy) -
      (if (client.isAirborne) airLift(client.getAirborneFrom, client.getAirborneUntil) else 0.0)
    // Drunk (the MMO's taverns): we sway as everyone else sees us sway
    val drunk = client.drunk.intensity(frameTimeMs)
    figureDrunk(drunk, DrunkLook.seedOf(client.getLocalPlayerId))
    val displaySz = Constants.PLAYER_DISPLAY_SIZE_PX
    val spriteCenter = screenY - Constants.PLAYER_MIDDLE_ABOVE_FEET
    val localIsPhased = client.isPhased

    // Local player light — color-matched, charge-reactive
    intToRGB(client.getLocalColorRGB)
    val lpLR = _rgb_r; val lpLG = _rgb_g; val lpLB = _rgb_b
    val localChargeLevel = client.getChargeLevel
    val localChargeIntensity = if (localChargeLevel > 0) 0.2f + (localChargeLevel / 100f) * 0.4f else 0.2f
    val localLightRadius = 50f + (localChargeLevel / 100f) * 40f
    lightSystem.addLight(screenX.toFloat, spriteCenter.toFloat, localLightRadius, lpLR, lpLG, lpLB, localChargeIntensity)
    if (client.hasShield) lightSystem.addLight(screenX.toFloat, spriteCenter.toFloat, 60f, 0.3f, 0.5f, 1f, 0.15f)
    if (client.isBurning) lightSystem.addLight(screenX.toFloat, spriteCenter.toFloat, 50f, 1f, 0.45f, 0.05f, 0.15f)
    if (client.isFrozen && !client.isStunned) lightSystem.addLight(screenX.toFloat, spriteCenter.toFloat, 45f, 0.5f, 0.8f, 1f, 0.12f)
    if (client.isStunned) lightSystem.addLight(screenX.toFloat, spriteCenter.toFloat, 45f, 1f, 0.85f, 0.3f, 0.12f)
    if (client.isPoisoned) lightSystem.addLight(screenX.toFloat, spriteCenter.toFloat, 45f, 0.3f, 0.9f, 0.25f, 0.13f)

    if (!localIsPhased) {
      if (client.hasShield) effects.drawShieldBubble(screenX, spriteCenter, client.getPlayerHitTime(client.getLocalPlayerId))
    }
    // Ours turns with the cursor from frame to frame, ahead of what the server has been told
    barriers.note(client.getLocalPlayerId, wx, wy, client.getAimAngle, client.getBarrierRaisedAt, client.getBarrierUntil,
      ally = true)

    // Dash afterimage
    if (client.isSwooping) drawSwoopTrail(wx, wy, displaySz)

    // Our ring and shadow are on the ground already (drawGroundMarks)

    // The pose: our attack as we make it (which turns us to face it), a charge held, the walk, or
    // standing idle
    val now = frameTimeMs
    val attack = client.attackSeen(client.getLocalPlayerId)
    val attackAt = if (attack != null) attack.at else 0L
    val aimDx = if (attack != null) attack.dx else 0f
    val aimDy = if (attack != null) attack.dy else 0f
    val frame = SpritePose.column(now, attackAt, client.isCharging, client.getIsMoving, 0)
    val facing = SpritePose.facing(now, attackAt, aimDx, aimDy, client.getLocalFacing)
    lungeToward(SpritePose.lunge(now, attackAt), aimDx, aimDy)
    // Sprite — flash red/white on hit
    val localHitTime = client.getPlayerHitTime(client.getLocalPlayerId)
    val localHitFlash = if (localHitTime > 0) {
      val el = frameTimeMs - localHitTime
      if (el < HIT_ANIMATION_MS) (1.0 - el.toDouble / HIT_ANIMATION_MS).toFloat else 0f
    } else 0f
    val region = GLSpriteGenerator.getSpriteRegion(facing, frame, client.selectedCharacterId)
    if (region != null) {
      val alpha = if (localIsPhased) 0.4f else 1f
      val g = 1f - localHitFlash * 0.7f
      val b = 1f - localHitFlash * 0.7f
      // Hit scale pulse — sprites grow 18% on impact then shrink back (standing, the sheet's own
      // idle frames breathe: nothing is scaled for that)
      val hitScale = 1f + localHitFlash * 0.18f
      val spriteW = displaySz.toFloat * hitScale
      val spriteH = displaySz.toFloat * hitScale
      val drawX = (screenX - spriteW / 2.0).toFloat + drunkSway + lungeX
      // The soles on the ground, whatever size it has swollen to (Constants.SPRITE_FOOT_LINE), or a hiccup's hop off it
      val drawY = (screenY - spriteH * Constants.SPRITE_FOOT_LINE).toFloat - drunkHop + lungeY
      beginSprites()
      // Movement afterimage — ghost sprite trailing behind moving player
      if (client.getIsMoving && localHitFlash < 0.1f) {
        spriteBatch.draw(region, drawX + 1.5f, drawY + 0.8f, spriteW, spriteH, 0.6f, 0.6f, 0.8f, 0.12f)
      }
      // Player outline: glow brighter on hit (local player = white)
      val outR = 1f; val outG = 1f; val outB = 1f
      val outA = 0.5f + localHitFlash * 0.3f
      val outOff = 1f + localHitFlash * 0.5f
      figure(region, drawX - outOff, drawY, spriteW, spriteH, outR, outG, outB, outA)
      figure(region, drawX + outOff, drawY, spriteW, spriteH, outR, outG, outB, outA)
      figure(region, drawX, drawY - outOff, spriteW, spriteH, outR, outG, outB, outA)
      figure(region, drawX, drawY + outOff, spriteW, spriteH, outR, outG, outB, outA)
      figure(region, drawX, drawY, spriteW, spriteH, 1f, g, b, alpha)
    }
    // A drink just drunk, in our hand; our hiccups and bubbles over the finished frame
    drunks.drawDrinking(screenX + drunkSway, screenY - drunkHop, client.drunk.drankAt, facing == Direction.Left)
    if (!client.getIsDead) drunks.note(screenX + drunkSway, screenY - drunkHop, drunkSeed, drunk)

    // Small downward-pointing chevron above name area
    {
      val chevPulse = (0.50f + 0.25f * Math.sin(animTickF * 0.08).toFloat)
      val cx = screenX.toFloat
      val cy = (screenY - Constants.PLAYER_PLATE_ABOVE_FEET - 14).toFloat
      val chevW = 8f
      val chevH = 5f
      beginShapes()
      shapeBatch.strokeLine(cx - chevW, cy, cx, cy + chevH, 1.8f, 1f, 0.85f, 0.3f, chevPulse)
      shapeBatch.strokeLine(cx + chevW, cy, cx, cy + chevH, 1.8f, 1f, 0.85f, 0.3f, chevPulse)
    }

    // Non-additive post-player effects
    if (client.isStunned) effects.drawStunnedEffect(screenX, spriteCenter)
    else if (client.isFrozen) effects.drawFrozenEffect(screenX, spriteCenter)
    if (client.isPoisoned) effects.drawPoisonEffect(screenX, spriteCenter)
    if (client.isRooted) effects.drawRootedEffect(screenX, spriteCenter)
    if (client.isSlowed) effects.drawSlowedEffect(screenX, spriteCenter)
    if (client.hasSpeedBoost) effects.drawSpeedBoostEffect(screenX, spriteCenter, facing.id)
    if (client.hasLifeSteal && !localIsPhased) effects.drawLifeStealEffect(screenX, spriteCenter)

    // Defer additive effects to batch pass
    var fxFlags = 0
    if (client.hasGemBoost && !localIsPhased) fxFlags |= FX_GEM
    if (client.getChargeLevel > 0 && !localIsPhased) fxFlags |= FX_CHARGE
    if (localIsPhased) fxFlags |= FX_PHASED
    if (client.isBurning) fxFlags |= FX_BURN
    fxFlags |= FX_HIT | FX_CAST
    if (fxFlags != 0) glows.deferAdditive(screenX, spriteCenter, fxFlags, client.getChargeLevel, localHitTime,
      client.getLocalPlayerId, client.getLocalColorRGB)

    // Health bar + name (deferred to batch pass)
    val charName = I18n.characterName(client.getSelectedCharacterDef)
    overlay.deferHealthBar(screenX, screenY - Constants.PLAYER_PLATE_ABOVE_FEET, client.getLocalHealth, client.getSelectedCharacterMaxHealth, client.localTeamId, client.getLocalPlayerId, charName,
      if (client.wantedByTown && !client.getIsDead) WorldOverlayPainter.Wanted else WorldOverlayPainter.Plain)
  }

  private def drawSwoopTrail(wx: Double, wy: Double, displaySz: Int): Unit = {
    val swoopProg = client.getSwoopProgress
    val sx0 = client.getSwoopStartX.toDouble
    val sy0 = client.getSwoopStartY.toDouble
    val sx1 = client.getSwoopTargetX.toDouble
    val sy1 = client.getSwoopTargetY.toDouble
    val ghostRegion = GLSpriteGenerator.getSpriteRegion(client.getLocalFacing,
      SpritePose.walking(frameTimeMs), client.selectedCharacterId)
    if (ghostRegion == null) return

    beginSprites()
    var i = 0
    while (i < 5) {
      val ghostT = swoopProg - (i + 1) * 0.12
      if (ghostT > 0 && ghostT < 1.0) {
        val gx = sx0 + (sx1 - sx0) * ghostT
        val gy = sy0 + (sy1 - sy0) * ghostT
        val gsx = worldToScreenX(gx, gy)
        val gsy = worldToScreenY(gx, gy)
        val alpha = Math.max(0.03f, (0.25 - i * 0.04).toFloat)
        val scale = (1.0 - i * 0.04).toFloat
        val gSize = displaySz * scale
        spriteBatch.draw(ghostRegion,
          (gsx - gSize / 2).toFloat, (gsy - gSize * Constants.SPRITE_FOOT_LINE).toFloat,
          gSize, gSize, 1f, 1f, 1f, alpha)
      }
      i += 1
    }
  }

  /** Every player's warm glow in the light map: ours, and everyone else's where they are drawn. */
  def addLights(): Unit = {
    // Local player light (use cached visual position — already updated this frame)
    val lvx = client.visualPosX; val lvy = client.visualPosY
    val lpsx = worldToScreenX(lvx, lvy).toFloat
    val lpsy = worldToScreenY(lvx, lvy).toFloat
    lightSystem.addLight(lpsx, lpsy, 80f, 1f, 0.9f, 0.7f, 0.15f)

    // Remote players — use getRemoteVisualPos to avoid tuple allocation
    val players = client.getPlayers
    val iter = players.values().iterator()
    while (iter.hasNext) {
      val player = iter.next()
      val hasVisPos = entityCollector.getRemoteVisualPos(player.getId)
      val pvx = if (hasVisPos) entityCollector.lastRVX else player.getPosition.getX.toDouble
      val pvy = if (hasVisPos) entityCollector.lastRVY else player.getPosition.getY.toDouble
      val psx = worldToScreenX(pvx, pvy).toFloat
      val psy = worldToScreenY(pvx, pvy).toFloat
      lightSystem.addLight(psx, psy, 65f, 1f, 0.85f, 0.65f, 0.10f)
    }
  }

  def reset(): Unit = {
    looks.clear()
  }
}

private[render] object PlayerPainter {
  /** How high a knocked-up player rises at the top of their arc, in world units (a sprite is 48). */
  val AirLiftPx: Double = 30.0

  /** How high a player knocked up from `from` to `until` is drawn at `now` (see airLift). */
  def airLiftAt(now: Long, from: Long, until: Long): Double =
    if (until <= from || now >= until || now < from) 0.0
    else AirLiftPx * Math.pow(Math.sin(Math.PI * (now - from).toDouble / (until - from)), 0.6)
}
