package com.gridgame.client.render
package world

import com.gridgame.common.model._

import com.gridgame.client.game.{FadingProjectile, TerrainImpact}
import com.gridgame.client.render.projectiles.GLProjectileRenderers

/**
 * Projectiles in the frame: each drawn by its type's renderer (GLProjectileRenderers) where the client
 * flies it, with the light it carries; a wall-passer's shadow in the depth pass and its body lifted
 * over everything after it; a stopped one sinking into what it struck.
 */
private[render] final class ProjectilePainter(ctx: RenderContext) {
  import ctx._

  /** Every projectile's look made now (GLProjectileRenderers builds them all the first time anything
    * asks it for one: 15 to 20 ms), as the window opens, not in the frame of the match's first shot. */
  def warmUp(): Unit = GLProjectileRenderers.getRenderer(0.toByte)

  def draw(proj: Projectile): Unit = {
    val px = proj.getX.toDouble
    val py = proj.getY.toDouble
    val sx = worldToScreenX(px, py).toFloat
    val sy = worldToScreenY(px, py).toFloat

    // Dynamic projectile lighting — charge-reactive, distance-boosted — in its look's own colour
    // where it has one (GLProjectileRenderers.glowOf), else its thrower's
    val glow = GLProjectileRenderers.glowOf(proj.ownerCharacterId, proj.projectileType)
    intToRGB(if (glow >= 0) glow else proj.colorRGB)
    val plr = _rgb_r; val plg = _rgb_g; val plb = _rgb_b
    if (projectileLights) addProjectileLights(proj, sx, sy, plr, plg, plb, glow >= 0)

    beginShapes()
    if (ProjectileDef.get(proj.projectileType).passesThroughWalls) {
      // Travels over terrain: its shadow goes down here, in depth order, so a wall in front
      // still covers it; the projectile itself is drawn lifted after all the terrain
      // (drawFlying), so no wall block can slice through it on the way over.
      val lift = GLProjectileRenderers.flyLift(proj, animationTick)
      GLProjectileRenderers.drawFlightShadow(proj, sx, sy - surfaceLift(px, py), shapeBatch, animationTick, lift)
      if (_flyingCount < _flying.length) { _flying(_flyingCount) = proj; _flyingCount += 1 }
    } else {
      // Reuse plr/plg/plb from intToRGB call above (same proj.colorRGB)
      anchorToThrower(proj)
      GLProjectileRenderers.draw(proj, sx, sy, shapeBatch, animationTick, plr, plg, plb)
    }
  }

  /** A pull is drawn tied back to whoever threw it (GLProjectileRenderers' TETHERS): tell it where
    * they are standing, as they are drawn — the camera's position for us, the smoothed one for
    * anyone else. Looked up only for the types that are tethered. */
  private def anchorToThrower(proj: Projectile): Unit = {
    if (!GLProjectileRenderers.wantsAnchor(proj.projectileType)) { GLProjectileRenderers.clearAnchor(); return }
    val owner = proj.ownerId
    if (owner != null && owner.equals(client.getLocalPlayerId)) {
      if (client.getIsDead) GLProjectileRenderers.clearAnchor()
      else GLProjectileRenderers.setAnchor(camera.visualX.toFloat, camera.visualY.toFloat)
    } else if (owner != null && entityCollector.getRemoteVisualPos(owner)) {
      GLProjectileRenderers.setAnchor(entityCollector.lastRVX.toFloat, entityCollector.lastRVY.toFloat)
    } else GLProjectileRenderers.clearAnchor()
  }

  /** A projectile's light: its own colour, charge-reactive and distance-boosted, and a second one
    * in the colour of its element — or, for a look with a colour of its own (`own`), in that. */
  private def addProjectileLights(proj: Projectile, sx: Float, sy: Float, plr: Float, plg: Float, plb: Float,
                                  own: Boolean): Unit = {
    val chargeT = proj.chargeLevel / 100f
    // Charge whitening for light color
    val lr = Math.min(1f, plr + chargeT * (1f - plr) * 0.35f)
    val lg = Math.min(1f, plg + chargeT * (1f - plg) * 0.35f)
    val lb = Math.min(1f, plb + chargeT * (1f - plb) * 0.35f)
    // Distance boost
    val pDef = ProjectileDef.get(proj.projectileType)
    val maxR = pDef.effectiveMaxRange(proj.chargeLevel).toFloat
    val lifePct = if (maxR > 0f) Math.min(1f, proj.getDistanceTraveled / maxR) else 0f
    val distBoost = 1f + lifePct * 0.3f
    // Charge-reactive radius (55→125) and intensity (0.15→0.35)
    val lightRadius = (55f + chargeT * 70f) * distBoost
    var lightIntensity = 0.15f + chargeT * 0.2f
    // Boomerang return pulse
    if (proj.isReturning) {
      lightIntensity *= 0.8f + 0.2f * Math.sin(animationTick * 0.5).toFloat
    }
    lightSystem.addLight(sx, sy, lightRadius, lr, lg, lb, lightIntensity)

    // A look with its own colour is lit in it: a Necromancer's green skull doesn't cast the dark
    // types' purple
    if (own) { lightSystem.addLight(sx, sy, 70f, plr, plg, plb, 0.18f); return }

    // Element-type-specific secondary lighting overlay
    proj.projectileType match {
      // Fire types: warm orange-red glow
      case ProjectileType.FIREBALL | ProjectileType.FLAME_BOLT | ProjectileType.FLAME_BOLT_HEAVY |
           ProjectileType.FLAME_BOLT_LIGHT | ProjectileType.MAGMA_BALL | ProjectileType.ERUPTION |
           ProjectileType.INFERNO_BLAST | ProjectileType.EMBER_SHOT | ProjectileType.NAPALM_STRIKE |
           ProjectileType.FLAME_WAVE | ProjectileType.FLAME_TRAIL | ProjectileType.FLAMBE |
           ProjectileType.EMBER_FAN =>
        lightSystem.addLight(sx, sy, 80f, 1.0f, 0.4f, 0.05f, 0.25f)

      // Ice types: cool blue-white glow
      case ProjectileType.ICE_BEAM | ProjectileType.FROST_SHARD | ProjectileType.FROST_SHARD_LIGHT |
           ProjectileType.FROST_TRAP | ProjectileType.GLACIER_SPIKE | ProjectileType.AVALANCHE_CRUSH |
           ProjectileType.ICE_QUAKE | ProjectileType.ICE_BOULDER =>
        lightSystem.addLight(sx, sy, 60f, 0.4f, 0.7f, 1.0f, 0.18f)

      // Lightning types: bright white-blue with flicker
      case ProjectileType.LIGHTNING | ProjectileType.CHAIN_LIGHTNING | ProjectileType.CHAIN_LIGHTNING_FORK |
           ProjectileType.THUNDER_STRIKE | ProjectileType.TESLA_COIL =>
        val flicker = 0.5f + 0.5f * Math.sin(animationTick * 0.8).toFloat
        lightSystem.addLight(sx, sy, 100f, 0.8f, 0.85f, 1.0f, 0.3f * flicker)

      // Shadow/dark types: deep purple glow
      case ProjectileType.SHADOW_BOLT | ProjectileType.SHADOW_HAUNT | ProjectileType.DEATH_BOLT |
           ProjectileType.CURSE | ProjectileType.SOUL_BOLT | ProjectileType.SOUL_BOLT_HEAVY |
           ProjectileType.HAUNT | ProjectileType.SOUL_DRAIN | ProjectileType.SOUL_HARVEST |
           ProjectileType.DEATH_GRIP | ProjectileType.DRAIN_BLADE | ProjectileType.CHILL_BLADE =>
        lightSystem.addLight(sx, sy, 65f, 0.4f, 0.1f, 0.6f, 0.15f)

      // Holy/light types: warm golden glow
      case ProjectileType.HOLY_BOLT | ProjectileType.HOLY_BOLT_HEAVY | ProjectileType.HOLY_BLADE |
           ProjectileType.SMITE | ProjectileType.STAR_BOLT | ProjectileType.HOLY_NOVA |
           ProjectileType.SHOCKWAVE =>
        lightSystem.addLight(sx, sy, 75f, 1.0f, 0.9f, 0.5f, 0.22f)

      // Poison/venom: sickly green glow
      case ProjectileType.VENOM_BOLT | ProjectileType.VENOM_BOLT_LIGHT | ProjectileType.POISON_DART |
           ProjectileType.POISON_ARROW | ProjectileType.PLAGUE_BOLT | ProjectileType.MIASMA |
           ProjectileType.BLIGHT_BOMB | ProjectileType.ACID_BOMB | ProjectileType.ACID_FLASK |
           ProjectileType.ACID_SPRAY | ProjectileType.POISON_CLOUD | ProjectileType.VENOM_DART |
           ProjectileType.TOXIC_SHURIKEN | ProjectileType.PARALYTIC_STING =>
        lightSystem.addLight(sx, sy, 55f, 0.3f, 0.8f, 0.15f, 0.15f)

      // Water types: ocean blue glow
      case ProjectileType.SPLASH | ProjectileType.TIDAL_WAVE | ProjectileType.GEYSER |
           ProjectileType.SNARE_MINE =>
        lightSystem.addLight(sx, sy, 60f, 0.2f, 0.5f, 0.9f, 0.15f)

      // Void/gravity: dark indigo glow
      case ProjectileType.VOID_BOLT | ProjectileType.GRAVITY_BALL | ProjectileType.GRAVITY_WELL |
           ProjectileType.GRAVITY_LOCK | ProjectileType.GRAVITY_LANCE | ProjectileType.VORTEX_BOMB =>
        lightSystem.addLight(sx, sy, 70f, 0.2f, 0.05f, 0.4f, 0.18f)

      // Explosive: bright orange flash
      case ProjectileType.ROCKET | ProjectileType.GRENADE | ProjectileType.CLUSTER_BOMB |
           ProjectileType.MUD_BOMB =>
        lightSystem.addLight(sx, sy, 90f, 1.0f, 0.7f, 0.3f, 0.25f)

      // Tech/data: neon cyan glow
      case ProjectileType.DATA_BOLT | ProjectileType.VIRUS | ProjectileType.NANO_BOLT |
           ProjectileType.LASER | ProjectileType.LASER_HEAVY | ProjectileType.LASER_LIGHT |
           ProjectileType.RAILGUN | ProjectileType.OVERCLOCK_BEAM =>
        lightSystem.addLight(sx, sy, 55f, 0.1f, 0.9f, 0.6f, 0.15f)

      case _ => // No additional element light for uncategorized projectiles
    }
  }

  /** Its look's own colour into _rgb_r/g/b, else its thrower's: what a stopped one flashes in. */
  private def glowOrThrowers(proj: Projectile): Unit = {
    val glow = GLProjectileRenderers.glowOf(proj.ownerCharacterId, proj.projectileType)
    intToRGB(if (glow >= 0) glow else proj.colorRGB)
  }

  // Wall-passing projectiles gathered during the depth pass; their bodies are drawn after it
  private val _flying = new Array[Projectile](256)
  private var _flyingCount = 0

  /** Height of the surface at a world point in virtual px: the top face of an elevated tile
   *  (wall, tree, mountain), 0 on flat ground and pools and off the map. Lets a flier's shadow
   *  ride up onto the wall it is crossing. */
  private def surfaceLift(wx: Double, wy: Double): Float = {
    val world = client.getWorld
    val cx = Math.floor(wx + 0.5).toInt; val cy = Math.floor(wy + 0.5).toInt
    if (cx < 0 || cy < 0 || cx >= world.width || cy >= world.height) return 0f
    val tile = world.getTile(cx, cy)
    if (tile.walkable || (tile.form eq TileForm.Pool)) 0f
    else Math.max(0f, tileCellH - 2f * HH - GLTileRenderer.getTrimTopPx(tile.id, 0))
  }

  /** Bodies of the wall-passing projectiles, lifted, drawn after every wall and entity in
   *  the frame. Their shadows were laid down in the depth pass. */
  def drawFlying(): Unit = {
    if (_flyingCount == 0) return
    beginShapes()
    var i = 0
    while (i < _flyingCount) {
      val proj = _flying(i)
      _flying(i) = null
      val px = proj.getX.toDouble; val py = proj.getY.toDouble
      val sx = worldToScreenX(px, py).toFloat
      val sy = worldToScreenY(px, py).toFloat - GLProjectileRenderers.flyLift(proj, animationTick)
      glowOrThrowers(proj)
      anchorToThrower(proj)
      GLProjectileRenderers.draw(proj, sx, sy, shapeBatch, animationTick, _rgb_r, _rgb_g, _rgb_b)
      i += 1
    }
    _flyingCount = 0
  }

  /** A projectile that has just been stopped: drawn where it stopped, sinking into the
   *  surface and fading, with a puff off whatever it struck (TerrainImpact.FADE_MS long). A pull
   *  tied to its thrower is reeled back in to them instead (`drawReeled`). */
  def drawFading(fp: FadingProjectile): Unit = {
    val proj = fp.proj
    if (GLProjectileRenderers.wantsAnchor(proj.projectileType)) { drawReeled(fp); return }
    // A hit is gone where it struck, as any is: a pull that flies free of its thrower too
    if (fp.caught != null) return
    val t = (frameTimeMs - fp.startMs).toFloat / TerrainImpact.FADE_MS
    if (t >= 1f) return
    val px = proj.getX.toDouble; val py = proj.getY.toDouble
    val lift = if (ProjectileDef.get(proj.projectileType).passesThroughWalls)
      GLProjectileRenderers.flyLift(proj, animationTick) else 0f
    val sx = worldToScreenX(px, py).toFloat
    val sy = worldToScreenY(px, py).toFloat - lift
    glowOrThrowers(proj)
    beginShapes()
    anchorToThrower(proj)
    GLProjectileRenderers.drawAbsorbed(proj, sx, sy, shapeBatch, animationTick, Math.max(0f, t),
      fp.hitTerrain, fp.tileColor, _rgb_r, _rgb_g, _rgb_b)
  }

  /**
   * A pull tied to its thrower, stopped: reeled back in to them. One that missed — at the end of its
   * reach, on a wall or a barrier — comes straight back, picking up speed, into their hands (a wall
   * it struck still throws off its puff). One that caught someone holds on to them while they are
   * slid in (KnockbackSlide), its head on them all the way, then is reeled in from wherever they are,
   * which is nowhere once they are in the thrower's hands. It used to shrink toward where it stopped
   * and fade, so its rope or limb came loose from the thrower and slid off after it, and a catch let
   * go of at once, the catch jumping to the thrower with a teleport's flash.
   */
  private def drawReeled(fp: FadingProjectile): Unit = {
    val proj = fp.proj
    val ms = (frameTimeMs - fp.startMs).toFloat
    glowOrThrowers(proj)
    anchorToThrower(proj)
    val ax = if (GLProjectileRenderers.hasAnchor) GLProjectileRenderers.anchorX else proj.originX
    val ay = if (GLProjectileRenderers.hasAnchor) GLProjectileRenderers.anchorY else proj.originY
    var hx = proj.getX; var hy = proj.getY
    var hold = 0f
    if (fp.caught != null) {
      hold = FadingProjectile.HOLD_MS.toFloat
      if (drawnAt(fp.caught)) { hx = _heldX; hy = _heldY }
    }
    val back = Math.max(0f, Math.min(1f, (ms - hold) / FadingProjectile.RETRACT_MS))
    val e = back * back
    hx += (ax - hx) * e; hy += (ay - hy) * e
    val dx = ax - hx; val dy = ay - hy
    if (dx * dx + dy * dy > 0.36f) {
      beginShapes()
      GLProjectileRenderers.setHead(hx, hy, fp.caught != null)
      GLProjectileRenderers.draw(proj, worldToScreenX(hx, hy).toFloat, worldToScreenY(hx, hy).toFloat, shapeBatch,
        animationTick, _rgb_r, _rgb_g, _rgb_b)
      GLProjectileRenderers.clearHead()
    }
    if (fp.hitTerrain) {
      val px = proj.getX.toDouble; val py = proj.getY.toDouble
      beginShapes()
      GLProjectileRenderers.drawImpactPuff(proj, worldToScreenX(px, py).toFloat, worldToScreenY(px, py).toFloat,
        shapeBatch, ms / TerrainImpact.FADE_MS, fp.tileColor, _rgb_r, _rgb_g, _rgb_b)
    }
  }

  // Where the player a pull caught is drawn, from drawnAt
  private var _heldX = 0f
  private var _heldY = 0f

  /** Where player `id` is drawn this frame, into (_heldX, _heldY): us where the camera has us,
    * anyone else where RemoteMotion has walked or slid them. False if they aren't drawn. */
  private def drawnAt(id: java.util.UUID): Boolean = {
    if (id.equals(client.getLocalPlayerId)) {
      if (client.getIsDead) return false
      _heldX = camera.visualX.toFloat; _heldY = camera.visualY.toFloat
      true
    } else if (entityCollector.getRemoteVisualPos(id)) {
      _heldX = entityCollector.lastRVX.toFloat; _heldY = entityCollector.lastRVY.toFloat
      true
    } else false
  }
}
