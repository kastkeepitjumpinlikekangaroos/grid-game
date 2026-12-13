package com.gridgame.client.render.projectiles

import com.gridgame.common.model.{CharacterId, Projectile, ProjectileDef, ProjectileType}
import com.gridgame.client.gl.ShapeBatch
import ProjectileKit._
import AoeRings._
import Arsenal._
import Beams._
import Bites._
import Blades._
import Booms._
import Bolts._
import Chains._
import Critters._
import Electricity._
import Elements._
import Grabs._
import Heavies._
import Lobbed._
import Missiles._
import Necromancy._
import Orbs._
import Relics._
import Shafts._
import Slashes._
import Songs._
import Spirits._
import Surges._
import Tethers._
import Undead._
import Venoms._
import Vortices._
import Winds._

/**
 * How every projectile type is drawn: the registry below maps each type to a renderer, most of them
 * made by a family's factory with a colour, a size and a kind, the rest one-offs; a type several
 * characters throw can be drawn as each one's (`only`, [[getRenderer]] with the thrower). The
 * families, a file each in this package, are Orbs, Blades, Shafts, Lobbed, AoeRings, Chains,
 * Missiles, Bolts, Beams, Tethers, Grabs, Electricity, Heavies, Undead, Bites, Slashes, Songs, Winds
 * and Surges; what they share is in ProjectileKit and Silhouettes.
 *
 * A renderer is handed the projectile's hitbox in screen space and draws the thing that hits there,
 * anything elongated trailing behind it. Standard alpha blending: the bloom supplies the glow.
 */
object GLProjectileRenderers {

  /**
   * Draws one projectile at screen position (sx, sy). A single-method trait rather than a
   * Function5: scala.Function5 isn't specialized, so calling one boxed both coordinates and
   * the tick — three allocations per projectile per frame. Factory lambdas convert to it as
   * they are; a method goes through [[asRenderer]].
   */
  trait Renderer { def apply(proj: Projectile, sx: Float, sy: Float, sb: ShapeBatch, tick: Int): Unit }

  /** A method as a [[Renderer]], without an intermediate Function5. */
  private def asRenderer(f: Renderer): Renderer = f

  /** Look up renderer by projectile type. Returns null if none registered. No Option allocation. */
  def getRenderer(pType: Byte): Renderer = _rendererLUT(pType & 0xFF)

  /** The renderer for a projectile of `pType` thrown by character `charId` (a CharacterId's id, or
    * -1 when nobody knows who threw it): the thrower's own look for the type, else the type's.
    * Null if the type has none. No Option allocation. An id past 127 is a negative byte (the mobs from
    * 128 on): only -1 means nobody knows (it asked `>= 0`, and the Kitsune's foxfire, 175, was the Wisp's). */
  def getRenderer(charId: Byte, pType: Byte): Renderer = {
    if (charId != -1) {
      val own = _byChar(pType & 0xFF)
      if (own != null) {
        val r = own(charId & 0xFF)
        if (r != null) return r
      }
    }
    _rendererLUT(pType & 0xFF)
  }

  // ── Where the thrower of a pull stands, for its tether (see Tethers) ──

  def setAnchor(wx: Float, wy: Float): Unit = Tethers.setAnchor(wx, wy)
  def clearAnchor(): Unit = Tethers.clearAnchor()
  /** Is this type drawn tied to its thrower, so the renderer should say where they stand? */
  def wantsAnchor(pType: Byte): Boolean = Tethers.wantsAnchor(pType)
  /** Where the last anchor set has the thrower, if one is set. */
  def hasAnchor: Boolean = Tethers.hasAnchor
  def anchorX: Float = Tethers.anchorX
  def anchorY: Float = Tethers.anchorY
  /** The next tether is drawn with its head at world (wx, wy) rather than where its projectile is,
    * `holding` what it caught: reeled back in to its thrower. */
  def setHead(wx: Float, wy: Float, holding: Boolean): Unit = Tethers.setHead(wx, wy, holding)
  def clearHead(): Unit = Tethers.clearHead()

  /** Draw a projectile with its thrower's renderer for its type, or the generic fallback. */
  def draw(proj: Projectile, sx: Float, sy: Float, sb: ShapeBatch, tick: Int,
           r: Float, g: Float, b: Float): Unit = {
    val rend = getRenderer(proj.ownerCharacterId, proj.projectileType)
    // As it is, where it is tied to the ground or to its thrower, or something else is already
    // scaling it (a stopped one sinking into what stopped it)
    if (rend == null || _plain(proj.projectileType & 0xFF) || sb.transformed) {
      if (rend != null) rend(proj, sx, sy, sb, tick) else drawGeneric(proj, sx, sy, sb, tick, r, g, b)
      return
    }
    // How far through its launch it is: the first couple of cells, or the first 40% of a short reach
    val d = proj.getDistanceTraveled
    val popLen = Math.max(0.4f, Math.min(LAUNCH_CELLS, ProjectileDef.get(proj.projectileType).effectiveMaxRange(proj.chargeLevel).toFloat * 0.4f))
    val u = if (proj.isReturning || d >= popLen) 1f else d / popLen
    screenDir(proj)
    val ndx = _sdx; val ndy = _sdy
    if (u < 1f) {
      // The burst it leaves where it was thrown from
      val wx = proj.getX - proj.originX; val wy = proj.getY - proj.originY
      val glow = glowOf(proj.ownerCharacterId, proj.projectileType)
      val br = if (glow < 0) r else ((glow >> 16) & 0xFF) / 255f
      val bg = if (glow < 0) g else ((glow >> 8) & 0xFF) / 255f
      val bb = if (glow < 0) b else (glow & 0xFF) / 255f
      val k = if (u < 0.2f) 0.55f + u * 2.25f else 1f - (u - 0.2f) / 0.8f
      powStar(sb, sx - (wx - wy) * 20f, sy - (wx + wy) * 10f, 21f * k, proj.id, br, bg, bb, 1f)
    }
    // Out of nothing, past its size and back to it; drawn out along its flight as it leaves, and
    // never quite still after
    val grow = if (u < 0.3f) 0.55f + 0.7f * (u / 0.3f) else 1.25f - 0.25f * ((u - 0.3f) / 0.7f)
    val kick = (1f - u) * (1f - u)
    val rel = 1f + 0.34f * kick + 0.05f * Math.sin((tick + proj.id * 7) * 0.55).toFloat
    sb.setStretchAbout(sx, sy, ndx, ndy, LIVELY_SIZE * grow * rel, LIVELY_SIZE * grow / Math.sqrt(rel).toFloat)
    rend(proj, sx, sy, sb, tick)
    sb.setScaleAbout(sx, sy, 1f)
  }

  /** How many cells of flight a launch takes (see [[draw]]). */
  private final val LAUNCH_CELLS = 2.2f
  /** Everything that flies free is drawn this much larger than it was authored. */
  private final val LIVELY_SIZE = 1.08f

  private val _powX = new Array[Float](18)
  private val _powY = new Array[Float](18)

  /**
   * A cartoon burst: a nine-pointed star of uneven points, `rad` across its longest, in (r, g, b)
   * round a pale middle, inked. Where a projectile is thrown from and where one strikes.
   */
  private[render] def powStar(sb: ShapeBatch, x: Float, y: Float, rad: Float, seed: Int,
                              r: Float, g: Float, b: Float, a: Float): Unit = {
    if (rad < 1f || a <= 0.01f) return
    var layer = 0
    while (layer < 2) {
      val k = if (layer == 0) 1f else 0.55f
      var i = 0
      while (i < 18) {
        val ang = i * (Math.PI / 9) + seed * 0.7
        val rr = (if ((i & 1) == 0) rad * (0.78f + 0.22f * hash2(seed, i)) else rad * 0.46f) * k
        _powX(i) = x + Math.cos(ang).toFloat * rr; _powY(i) = y + Math.sin(ang).toFloat * rr * 0.85f
        i += 1
      }
      if (layer == 0) {
        sb.strokePolygon(_powX, _powY, 18, Math.min(3f, rad * 0.22f), r * 0.2f, g * 0.16f, b * 0.2f, 0.95f * a)
        sb.fillFan(x, y, _powX, _powY, 18, mix(r, 1f, 0.25f), mix(g, 1f, 0.25f), mix(b, 1f, 0.25f), a)
      } else sb.fillFan(x, y, _powX, _powY, 18, 1f, 1f, mix(b, 1f, 0.7f), a)
      layer += 1
    }
  }

  /** A puff of cloud going out: four inked lobes of it drifting apart and shrinking, `t` 0 to 1. */
  private[render] def poof(sb: ShapeBatch, x: Float, y: Float, rad: Float, seed: Int, t: Float,
                           r: Float, g: Float, b: Float): Unit = {
    if (t >= 1f) return
    val k = 1f - t * t
    var pass = 0
    while (pass < 2) {
      var i = 0
      while (i < 4) {
        val ang = i * 1.5708 + seed * 0.9
        val dd = rad * (0.35f + t * 0.9f)
        val px = x + Math.cos(ang).toFloat * dd; val py = y + Math.sin(ang).toFloat * dd * 0.7f - t * rad * 0.3f
        val pr = rad * (0.5f + 0.12f * hash2(seed, i)) * k
        if (pass == 0) sb.fillOval(px, py, pr + 1.5f, pr * 0.9f + 1.5f, r * 0.25f, g * 0.25f, b * 0.28f, 0.9f * k, 12)
        else sb.fillOval(px, py, pr, pr * 0.9f, mix(r, 1f, 0.72f), mix(g, 1f, 0.72f), mix(b, 1f, 0.72f), k, 12)
        i += 1
      }
      pass += 1
    }
  }

  // ═══════════════════════════════════════════════════════════════
  //  TERRAIN: FLYING OVER IT, AND BEING STOPPED BY IT
  // ═══════════════════════════════════════════════════════════════

  /** How far above its ground point a projectile that travels over terrain
   *  (passesThroughWalls) is drawn. At ground height those were drawn in the same depth pass
   *  as the wall blocks, so each wall they crossed sliced through them. Lifted, drawn after
   *  the terrain, with a shadow below, they read as flying over it. */
  val FLY_ALT = 20f

  /** Current lift of a flier: FLY_ALT with a slow bob, so the height reads as altitude and
   *  not as a draw offset. */
  def flyLift(proj: Projectile, tick: Int): Float =
    FLY_ALT + Math.sin((tick + proj.id * 13) * 0.08).toFloat * 2.2f

  /** The shadow under a flier. `groundY` is the surface it is over — the top face of a wall
   *  block when it is crossing one — so the shadow rides up onto the wall it clears. */
  def drawFlightShadow(proj: Projectile, sx: Float, groundY: Float, sb: ShapeBatch, tick: Int, lift: Float): Unit = {
    val k = 1f - (lift - FLY_ALT) * 0.05f
    // Dark enough to read on a dark wall top: the gap between shadow and body is what
    // says "altitude", so a shadow that disappears makes the lift read as an offset.
    sb.fillOvalSoft(sx, groundY + 2f, 14f * k, 6f * k, 0f, 0f, 0f, 0.5f, 0f, 12)
    sb.fillOval(sx, groundY + 2f, 7.5f * k, 3.2f * k, 0f, 0f, 0f, 0.42f, 10)
  }

  /**
   * A projectile that has just been stopped, `t` running 0 (the moment it stopped) to 1
   * (gone). It sinks into the surface — shrinking toward the point of impact while it
   * fades — and, when it hit terrain rather than running out of range, throws a puff off
   * the face in the colour of what it struck: grey chips off a wall, spray off water, dust
   * off the map edge.
   */
  def drawAbsorbed(proj: Projectile, sx: Float, sy: Float, sb: ShapeBatch, tick: Int, t: Float,
                   hitTerrain: Boolean, tileColor: Int, r: Float, g: Float, b: Float): Unit = {
    val fade = (1f - t) * (1f - t)
    if (fade > 0.01f) {
      sb.setAlphaMultiplier(fade)
      sb.setScaleAbout(sx, sy, 1f - t * 0.6f)
      draw(proj, sx, sy, sb, tick, r, g, b)
      sb.resetModifiers()
    }
    if (hitTerrain) drawImpactPuff(proj, sx, sy, sb, t, tileColor, r, g, b)
    else if (!_plain(proj.projectileType & 0xFF)) poof(sb, sx, sy, 11f, proj.id, t, r, g, b)
  }

  /** What a projectile throws off the terrain it struck, `t` 0 to 1 through it: a flash flattened
    * against the face, a ring spreading across it, and chips kicked back in the tile's colour. */
  def drawImpactPuff(proj: Projectile, sx: Float, sy: Float, sb: ShapeBatch, t: Float, tileColor: Int,
                     r: Float, g: Float, b: Float): Unit = {
    if (t >= 1f) return
    val tr = if (tileColor == 0) 0.55f else ((tileColor >> 16) & 0xFF) / 255f
    val tg = if (tileColor == 0) 0.56f else ((tileColor >> 8) & 0xFF) / 255f
    val tb = if (tileColor == 0) 0.62f else (tileColor & 0xFF) / 255f
    screenDir(proj)
    val ndx = _sdx; val ndy = _sdy
    // The smack of it: a burst on the face, out and gone in the first half
    if (t < 0.5f) {
      val ft = t / 0.5f
      val k = if (ft < 0.3f) 0.6f + ft * 1.33f else 1f - (ft - 0.3f) / 0.7f
      powStar(sb, sx, sy, 24f * k, proj.id + 3, mix(r, 1f, 0.3f), mix(g, 1f, 0.3f), mix(b, 1f, 0.3f), 1f)
    }
    // A ring spreading across the face
    val rr = 5f + t * 18f
    sb.strokeOval(sx, sy, rr, rr * 0.5f, 2.6f * (1f - t), mix(tr, 1f, 0.25f), mix(tg, 1f, 0.25f),
      mix(tb, 1f, 0.25f), 0.75f * (1f - t), 16)
    // Debris kicked back off the face, against the direction of travel
    val back = Math.atan2(-ndy, -ndx)
    var i = 0
    while (i < 6) {
      val a = back + (i - 2.5) * 0.42 + ((proj.id * 7 + i * 13) % 5) * 0.06
      val d = 3f + t * (13f + (i % 3) * 5f)
      val hop = Math.sin(t * Math.PI).toFloat * (6f + (i % 2) * 4f)
      val px = sx + Math.cos(a).toFloat * d
      val py = sy + Math.sin(a).toFloat * d * 0.6f - hop
      val ps = (2.6f - (i % 3) * 0.4f) * (1f - t * 0.5f)
      sb.fillOval(px, py, ps + 0.8f, ps * 0.85f + 0.8f, tr * 0.35f, tg * 0.35f, tb * 0.35f, 0.6f * (1f - t), 6)
      sb.fillOval(px, py, ps, ps * 0.85f, tr, tg, tb, 0.9f * (1f - t), 6)
      i += 1
    }
  }

  // ═══════════════════════════════════════════════════════════════
  //  PRE-ALLOCATED ARRAY POOLS (avoid per-frame GC pressure)
  // ═══════════════════════════════════════════════════════════════

  def drawGeneric(proj: Projectile, sx: Float, sy: Float, sb: ShapeBatch, tick: Int,
                  r: Float, g: Float, b: Float): Unit = {
    val phase = (tick + proj.id * 37) * 0.35
    // Dynamics must be computed BEFORE reading _stPulseMult/dynAlpha — they live in
    // shared mutable state, so reading them first picked up the previously drawn
    // projectile's charge and dissipation values.
    computeAllDynamics(proj, r, g, b, phase)
    val p = (0.9 + 0.1 * Math.sin(phase * _stPulseMult)).toFloat * dynAlpha
    val dr = _evoR; val dg = _evoG; val db = _evoB
    val ds = dynScale
    screenDir(proj)
    val ndx = _sdx; val ndy = _sdy

    // Speed lines
    drawSpeedLines(sx, sy, ndx, ndy, dr, dg, db, 0.25f * p, sb, 4 + (_lifePct * 2).toInt, 28f * ds)
    // Soft glow halo
    sb.fillOvalSoft(sx, sy, 36f * ds * dynGlow, 28.8f * ds * dynGlow, dr, dg, db, 0.38f * p, 0f, 18)
    // Dark cartoon outline
    sb.strokeOval(sx, sy, 24f * ds, 18f * ds, outlineW(24f * ds), outline(r), outline(g), outline(b), 0.8f * p, 14)
    // Core
    sb.fillOval(sx, sy, 22f * ds, 17f * ds, dr, dg, db, 0.95f * p, 14)
    // Cartoon highlight — offset scales with the body so it stays put when charged
    sb.fillOval(sx + KEY_LIGHT_X * 7f * ds, sy + KEY_LIGHT_Y * 5f * ds, 7f * ds, 5f * ds, 1f, 1f, 1f, 0.35f * p, 8)
    // Bright center — charge whitening
    val bc = _chgBright
    sb.fillOval(sx, sy, 10f * ds, 7f * ds,
      mix(bright(r), 1f, bc), mix(bright(g), 1f, bc), mix(bright(b), 1f, bc), 0.98f * dynAlpha, 10)
    // Trail — scaled by dynTrail
    val trailLen = 45f * dynTrail
    var i = 0; while (i < 8) {
      val t = ((tick * 0.05 + i * 0.125 + proj.id * 0.13) % 1.0).toFloat
      val taper = 1f - t * 0.65f
      val s = 14f * taper * ds
      val colorFade = 1f - t * 0.3f
      sb.fillOval(sx - ndx * t * trailLen, sy - ndy * t * trailLen, s, s * 0.7f,
        r * colorFade, g * colorFade, b * colorFade, 0.45f * (1f - t) * p, 8)
    ; i += 1 }
    // Charge crackle
    drawChargeCrackle(sx, sy, 22f * ds, r, g, b, p, sb, phase, proj.chargeLevel)
    // Boomerang return ghosts
    drawReturnGhosts(sx, sy, 22f * ds, dr, dg, db, p, sb, proj)
  }

  // ═══════════════════════════════════════════════════════════════
  //  HELPERS
  // ═══════════════════════════════════════════════════════════════

  // ═══════════════════════════════════════════════════════════════
  //  DYNAMIC VISUAL HELPERS (charge, lifetime, color, state)
  // ═══════════════════════════════════════════════════════════════

  // ═══════════════════════════════════════════════════════════════
  //  WEAPON / OBJECT SILHOUETTES
  // ═══════════════════════════════════════════════════════════════
  //
  // A thrown object is authored once in a local frame — +x along the object, +y across
  // it, both roughly within [-1.3, 1.3] — and stamped through `blitPart`, which rotates
  // it, squashes y into the isometric ground plane and scales it to the projectile's
  // size.
  //
  // This exists because the old `spinner` built its outline from a polar radius per
  // vertex, which can only ever describe a star: an axe, a katana, a femur and a playing
  // card all came out as the same spinning lens. A silhouette in a local frame can carry
  // a haft at one end and a head at the other, so it still reads as an axe at every spin
  // angle — which is the whole point of giving a character a themed weapon.
  //
  // Parts must be convex: ShapeBatch.fillPolygon fan-triangulates from vertex 0. Curved
  // blades are therefore split into two convex spans rather than described in one loop.

  // ═══════════════════════════════════════════════════════════════
  //  PATTERN FACTORIES
  // ═══════════════════════════════════════════════════════════════

  // ── Shared pieces of the orbs and the electricity ──

  // ═══════════════════════════════════════════════════════════════
  //  TIER 1: NEW SPECIALIZED RENDERERS
  // ═══════════════════════════════════════════════════════════════

  // ═══════════════════════════════════════════════════════════════
  //  HEAD-AT-HITBOX RENDERERS
  // ═══════════════════════════════════════════════════════════════
  //
  // Everything in this section replaces a renderer that drew its body as a line from the
  // projectile FORWARD to a point `worldLen` world units ahead of it (beamTip) and capped
  // that point with a disc — beams, the charge shot, the tentacle, tethers, lightning, the
  // rocket, the shark jaw. Two things were wrong with that:
  //
  //  - A stroked line with a ball on the end is the silhouette of a snake, not of an
  //    ability, and the whip and vine styles wiggled along their length so they slithered.
  //  - The hitbox is at (sx, sy), the BACK of that line. The disc that read as the
  //    projectile's head arrived 100-150px before the damage did.
  //
  // So each of these puts the thing that hits at (sx, sy), and anything elongated trails
  // BEHIND it through `fadeLine`, which dissolves instead of ending in a hard edge.

  // ═══════════════════════════════════════════════════════════════
  //  TETHERS: A PULL IS TIED TO WHOEVER IS PULLING
  // ═══════════════════════════════════════════════════════════════
  //
  // A grab that flies free — a hand, a paw, a claw with nothing behind it — reads as a glove
  // somebody threw, and that is what the old ones were: a brown mitten on a box-shaped cuff for
  // the Bear, the Gorilla and the Griffin, and a round knot with three sausage fingers for the
  // Kraken, the Spaceman, the Druid, the Thornweaver, the Treant, the Death Knight and the
  // Gravedigger. Every pull is drawn tied back to its thrower instead: a tentacle out of the
  // Kraken, a vine out of the Druid, an arm out of the Bear, a chain out of the Death Knight, a
  // lasso out of the Gladiator's hand. ProjectilePainter says where the thrower is standing
  // (setAnchor); when it can't — they have died, or it is a dev tool with no players in it — the
  // tether runs back to where the projectile started (Projectile.originX/Y). The thing that hits
  // is still at (sx, sy); the tether only trails it, so it never arrives before the damage does.
  // Stopped, it is reeled back in along its tether (setHead), holding whoever it caught.

  // ═══════════════════════════════════════════════════════════════
  //  REGISTRY (every type)
  // ═══════════════════════════════════════════════════════════════

  private val registry: Map[Byte, Renderer] = Map(
    // ── Original (0-30) ──
    ProjectileType.NORMAL       -> asRenderer(drawRayZap),
    ProjectileType.TENTACLE     -> tether(TETH_TENTACLE, 0.24f, 0.74f, 0.44f),
    ProjectileType.ICE_BEAM     -> asRenderer(drawFrostComet),
    ProjectileType.AXE          -> bladeSpinner(WPN_AXE, 0.78f, 0.70f, 0.55f, 30f, cut = 0xFF7A2E),
    ProjectileType.ROPE         -> chainProj(CHN_ROPE, 0.72f, 0.54f, 0.30f, 6f),
    ProjectileType.SPEAR        -> flyingShaft(SHF_SPEAR, 0.95f, 0.82f, 0.42f, 28f),
    ProjectileType.SOUL_BOLT    -> asRenderer(drawWraithHood),
    ProjectileType.HAUNT        -> energyBolt(0.5f, 0.7f, 0.95f, 24f, ORB_SPIRIT),
    ProjectileType.ARCANE_BOLT  -> energyBolt(0.65f, 0.3f, 0.95f, 22f, ORB_RUNE),
    ProjectileType.FIREBALL     -> energyBolt(1f, 0.46f, 0.08f, 28f, ORB_FIRE),
    ProjectileType.SPLASH       -> asRenderer(drawWaterTrident),
    ProjectileType.TIDAL_WAVE   -> asRenderer(drawBreakingWave),
    ProjectileType.GEYSER       -> asRenderer(drawGeyser),
    ProjectileType.BULLET       -> asRenderer(drawRifleTracer),
    ProjectileType.GRENADE      -> lobbed(LOB_FRAG, 0.62f, 0.7f, 0.36f, 17f),
    ProjectileType.ROCKET       -> rocket(RKT_SOLDIER),
    ProjectileType.TALON        -> talonKick(0.40f, 0.26f, 0.14f, 0.68f, 0.5f, 0.32f, 1f, 0.86f, 0.5f),
    ProjectileType.GUST         -> asRenderer(drawSpiritEagle),  // the Raptor's, its one thrower
    ProjectileType.SHURIKEN     -> shuriken(0.72f, 0.74f, 0.82f, 30f, cut = 0x8FC4FF),
    ProjectileType.POISON_DART  -> flyingShaft(SHF_DART, 0.4f, 0.9f, 0.35f, 26f),
    ProjectileType.CHAIN_BOLT   -> chainProj(CHN_SHACKLE, 0.62f, 0.64f, 0.72f, 5.5f),
    ProjectileType.LOCKDOWN_CHAIN -> chainProj(CHN_LOCK, 0.52f, 0.54f, 0.62f, 6f),
    ProjectileType.SNARE_MINE   -> lobbed(LOB_MINE, 0.35f, 0.7f, 1f, 17f),
    ProjectileType.KATANA       -> bladeSpinner(WPN_KATANA, 0.78f, 0.84f, 0.95f, 32f, cut = 0x4FA8FF),
    ProjectileType.SWORD_WAVE   -> asRenderer(drawSwordWave),
    ProjectileType.PLAGUE_BOLT  -> energyBolt(0.52f, 0.82f, 0.12f, 20f, ORB_TOXIC),
    ProjectileType.MIASMA       -> asRenderer(drawMiasmaSkull),
    ProjectileType.BLIGHT_BOMB  -> lobbed(LOB_FLASK, 0.45f, 0.8f, 0.2f, 17f),
    ProjectileType.BLOOD_FANG   -> jaws(JAW_VAMP, 0.85f, 0.12f, 0.1f),
    ProjectileType.BLOOD_SIPHON -> siphonVortex(SIPH_BLOOD, 0.88f, 0.12f, 0.14f, 19f),
    ProjectileType.BAT_SWARM    -> asRenderer(drawBatSwarm),

    // ── Elemental (31-52) ──
    ProjectileType.FLAME_BOLT   -> energyBolt(1f, 0.5f, 0.1f, 20f, ORB_FIRE),
    ProjectileType.FROST_SHARD  -> flyingShaft(SHF_ICE, 0.55f, 0.85f, 1f, 22f),
    ProjectileType.LIGHTNING    -> lightningBolt(1f, 0.86f, 0.16f),
    ProjectileType.CHAIN_LIGHTNING -> lightningBolt(1f, 0.86f, 0.16f, heavy = true),
    ProjectileType.THUNDER_STRIKE -> asRenderer(drawThunderStrike),
    ProjectileType.BOULDER      -> boulder(24f, ROCK_EARTH),
    ProjectileType.SEISMIC_SLAM -> asRenderer(drawRocketFist),
    ProjectileType.WIND_BLADE   -> asRenderer(drawWindPinwheel),
    ProjectileType.MAGMA_BALL   -> energyBolt(1f, 0.45f, 0.05f, 24f, ORB_MAGMA),
    ProjectileType.ERUPTION     -> aoeRing(AOE_FIRE, 1f, 0.45f, 0.05f, 46f, glow = 0xFF8A1E, dust = 0x5A4640),
    ProjectileType.FROST_TRAP   -> lobbed(LOB_ICE, 0.62f, 0.85f, 1f, 17f),
    ProjectileType.SAND_SHOT    -> asRenderer(drawSandBlade),
    ProjectileType.SAND_BLAST   -> asRenderer(drawDustCloud),
    ProjectileType.THORN        -> flyingShaft(SHF_THORN, 0.42f, 0.75f, 0.28f, 26f),
    ProjectileType.VINE_WHIP    -> tether(TETH_VINE, 0.30f, 0.62f, 0.20f),
    ProjectileType.THORN_WALL   -> aoeRing(AOE_NATURE, 0.30f, 0.62f, 0.18f, 34f, dust = 0x8C7A5A),
    ProjectileType.INFERNO_BLAST -> asRenderer(drawFireWheel),
    ProjectileType.GLACIER_SPIKE -> flyingShaft(SHF_ICE, 0.60f, 0.88f, 1f, 27f),
    ProjectileType.MUD_GLOB     -> energyBolt(0.4f, 0.3f, 0.15f, 22f, ORB_MUD),
    ProjectileType.MUD_BOMB     -> lobbed(LOB_GLOB, 0.40f, 0.30f, 0.14f, 18f),
    ProjectileType.EMBER_SHOT   -> energyBolt(1f, 0.55f, 0.15f, 18f, ORB_EMBER),
    ProjectileType.AVALANCHE_CRUSH -> lobbed(LOB_AVALANCHE, 0.72f, 0.85f, 0.98f, 40f),

    // ── Undead/Dark (53-69) ──
    ProjectileType.DEATH_BOLT   -> energyBolt(0.36f, 0.16f, 0.52f, 22f, ORB_ORBIT),
    ProjectileType.RAISE_DEAD   -> asRenderer(drawRaiseDead),
    ProjectileType.BONE_AXE     -> bladeSpinner(WPN_BONE_AXE, 0.94f, 0.92f, 0.84f, 30f, cut = 0xB8F27A),
    ProjectileType.BONE_THROW   -> bladeSpinner(WPN_BONE, 0.94f, 0.92f, 0.84f, 24f, 0.38),
    ProjectileType.WAIL         -> asRenderer(drawWail),
    ProjectileType.SOUL_DRAIN   -> asRenderer(drawPhylactery),
    ProjectileType.CLAW_SWIPE   -> clawRake(3, false, 0f, 11.5f, 0.6f, 0.78f, 1f, 1f, 1f, 1f, 0.06f, 0.1f, 0.22f, RAKE_FROST),
    ProjectileType.DEVOUR       -> asRenderer(drawDevour),
    ProjectileType.SCYTHE       -> asRenderer(drawScythe),
    ProjectileType.REAP         -> asRenderer(drawReap),
    ProjectileType.SHADOW_BOLT  -> asRenderer(drawShadeGrin),
    ProjectileType.CURSED_BLADE -> bladeSpinner(WPN_CURSED, 0.90f, 0.18f, 0.28f, 30f),
    ProjectileType.LIFE_DRAIN   -> asRenderer(drawRevenantHelm),
    ProjectileType.SHOVEL       -> lobbed(LOB_SHOVEL, 0.62f, 0.64f, 0.62f, 26f),
    ProjectileType.HEAD_THROW   -> lobbed(LOB_HORN, 0.86f, 0.80f, 0.68f, 22f),
    ProjectileType.BANDAGE_WHIP -> tether(TETH_BANDAGE, 0.93f, 0.88f, 0.74f),
    ProjectileType.CURSE        -> asRenderer(drawDeathMask),

    // ── Medieval/Fantasy (70-79) ──
    ProjectileType.HOLY_BLADE   -> bladeSpinner(WPN_SWORD, 1f, 0.92f, 0.45f, 31f),
    ProjectileType.HOLY_BOLT    -> holyBolt(HOLY_CROSS),
    ProjectileType.ARROW        -> flyingShaft(SHF_ARROW, 0.95f, 0.72f, 0.32f, 26f),
    ProjectileType.POISON_ARROW -> flyingShaft(SHF_PARROW, 0.4f, 0.9f, 0.32f, 27f),
    ProjectileType.SONIC_WAVE   -> asRenderer(drawLuteNote),
    ProjectileType.SONIC_BOOM   -> asRenderer(drawLyre),
    ProjectileType.FIST         -> fistProj(0.66f, 0.64f, 0.74f, 28f, FST_BEAST),
    ProjectileType.SMITE        -> holyBolt(HOLY_SUN),
    ProjectileType.CHARM        -> energyBolt(1f, 0.38f, 0.62f, 18f, ORB_HEART),
    ProjectileType.CARD         -> bladeSpinner(WPN_CARD, 0.92f, 0.25f, 0.32f, 26f, 0.22),

    // ── Sci-Fi/Tech (80-89) ──
    ProjectileType.DATA_BOLT    -> dataBolt(DATA_HACKER),
    ProjectileType.VIRUS        -> asRenderer(drawVirus),
    ProjectileType.LASER        -> laserBolt(BOLT_LASER, 1f, 0.25f, 0.2f, 40f, 9f),
    ProjectileType.GRAVITY_BALL -> asRenderer(drawGravityCubes),
    ProjectileType.GRAVITY_WELL -> asRenderer(drawTemporalRift),
    ProjectileType.TESLA_COIL   -> lightningBolt(0.38f, 0.82f, 1f, style = ZAP_TESLA),
    ProjectileType.NANO_BOLT    -> energyBolt(0.25f, 0.85f, 0.65f, 16f, ORB_SWARM),
    ProjectileType.VOID_BOLT    -> asRenderer(drawVoidBolt),
    ProjectileType.RAILGUN      -> railSlug(0.35f, 0.65f, 1f, 14f),
    ProjectileType.CLUSTER_BOMB -> lobbed(LOB_CLUSTER, 1f, 0.7f, 0.24f, 19f),

    // ── Nature/Beast (90-93) ──
    ProjectileType.VENOM_BOLT   -> asRenderer(drawVenomSnake),
    ProjectileType.WEB_SHOT     -> asRenderer(drawSpiderWeb),
    ProjectileType.STINGER      -> scorpionSting(0.45f, 0.95f, 0.22f),
    ProjectileType.ACID_BOMB    -> asRenderer(drawVenomBolt),

    // ── AoE Root (94-101) ──
    ProjectileType.SEISMIC_ROOT -> aoeRing(AOE_QUAKE, 0.62f, 0.48f, 0.28f, 38f, dust = 0xA88A62),
    ProjectileType.ROOT_GROWTH  -> aoeRing(AOE_NATURE, 0.56f, 0.4f, 0.22f, 36f, dust = 0x9C8460),
    ProjectileType.WEB_TRAP     -> asRenderer(drawWebTrap),
    ProjectileType.TREMOR_SLAM  -> aoeRing(AOE_QUAKE, 0.6f, 0.62f, 0.68f, 46f, glow = 0x4FE6FF, dust = 0xA4A8AE),
    ProjectileType.ENTANGLE     -> aoeRing(AOE_NATURE, 0.26f, 0.60f, 0.18f, 36f, glow = 0xDB4D8A, dust = 0x8C7A5A),
    ProjectileType.STONE_GAZE   -> gorgonEye(petrify = false),
    ProjectileType.INK_SNARE    -> lobbed(LOB_INK, 0.42f, 0.36f, 0.7f, 19f),
    ProjectileType.GRAVITY_LOCK -> asRenderer(drawGravityBall),

    // ── Character-specific (102-111) ──
    ProjectileType.KNIFE        -> bladeSpinner(WPN_KNIFE, 0.84f, 0.86f, 0.92f, 25f, 0.36, cut = 0xFFD9A0),
    ProjectileType.STING        -> asRenderer(drawBabyJelly),
    ProjectileType.HAMMER       -> lobbed(LOB_HAMMER, 0.60f, 0.62f, 0.70f, 27f),
    ProjectileType.HORN         -> goreHorn(HORN_MINOTAUR),
    ProjectileType.MYSTIC_BOLT  -> asRenderer(drawFoxfire),
    ProjectileType.PETRIFY      -> gorgonEye(petrify = true),
    ProjectileType.GRAB         -> tether(TETH_PAW, 0.98f, 0.64f, 0.26f),
    ProjectileType.JAW          -> tether(TETH_SHARK, 0.4f, 0.62f, 0.95f),
    ProjectileType.TONGUE       -> tether(TETH_TONGUE, 0.95f, 0.45f, 0.58f),
    ProjectileType.ACID_FLASK   -> asRenderer(drawAcidFlask),

    // ── Roster audit: new differentiation projectiles (112+) ──
    ProjectileType.BOOMERANG_BLADE -> bladeSpinner(WPN_CURSED, 0.90f, 0.18f, 0.28f, 30f),
    ProjectileType.VORTEX_BOMB     -> asRenderer(drawBlackHole),
    ProjectileType.CHAIN_LIGHTNING_FORK -> lightningBolt(0.38f, 0.82f, 1f, heavy = true, style = ZAP_TESLA),
    ProjectileType.SNIPER_BEAM     -> railSlug(0.40f, 0.70f, 1f, 11f, sniper = true),
    ProjectileType.MOMENTUM_STRIKE -> asRenderer(drawSpiritWolf),
    ProjectileType.LEECH_BOLT      -> asRenderer(drawLichHand),
    ProjectileType.RICOCHET_SHARD  -> flyingShaft(SHF_CHUNK, 0.62f, 0.90f, 1f, 21f),
    ProjectileType.FLAME_WAVE      -> asRenderer(drawLivingFlame),
    ProjectileType.POISON_CLOUD    -> asRenderer(drawSwampGas),
    ProjectileType.BONE_BOOMERANG  -> bladeSpinner(WPN_BONE, 0.94f, 0.92f, 0.84f, 24f, 0.34),
    ProjectileType.GRAVITY_LANCE   -> flyingShaft(SHF_LANCE, 0.55f, 0.25f, 0.85f, 26f),
    ProjectileType.SHADOW_HAUNT    -> asRenderer(drawPhantomMask),
    ProjectileType.CHARGE_FIST     -> fistProj(0.85f, 0.65f, 0.35f, 28f),
    ProjectileType.ACID_SPRAY      -> asRenderer(drawAcidSpray),
    ProjectileType.ECHO_BOLT       -> asRenderer(drawBansheeTear),
    ProjectileType.FLAME_TRAIL     -> energyBolt(1f, 0.6f, 0.15f, 22f, ORB_PHOENIX),
    ProjectileType.STAR_BOLT       -> energyBolt(1f, 0.78f, 0.22f, 22f, ORB_ASTRAL),
    ProjectileType.RUNE_BOLT       -> asRenderer(drawRunestone),
    ProjectileType.SOUL_HARVEST    -> aoeRing(AOE_SOUL, 0.34f, 0.90f, 0.40f, 42f),
    ProjectileType.OVERCLOCK_BEAM  -> aoeRing(AOE_SHOCK, 0.3f, 0.84f, 1f, 40f),
    ProjectileType.NAPALM_STRIKE   -> lobbed(LOB_NAPALM, 1f, 0.5f, 0.12f, 20f),
    ProjectileType.THROWN_BOULDER  -> boulder(28f, ROCK_SAND),
    ProjectileType.EYE_BEAM        -> laserBolt(BOLT_EYE, 1f, 0.35f, 0.15f, 42f, 11f),

    // ── DPS balance variants (the base type's look, but for the Banshee's and the Harpy's sonic
    // waves: each variant is only one character's, so it is drawn as theirs) ──
    ProjectileType.SOUL_BOLT_HEAVY   -> asRenderer(drawPhantomBlade),
    ProjectileType.FROST_SHARD_LIGHT -> flyingShaft(SHF_CHUNK, 0.55f, 0.85f, 1f, 20f),
    ProjectileType.FLAME_BOLT_HEAVY  -> energyBolt(1f, 0.5f, 0.1f, 20f, ORB_PHOENIX),
    ProjectileType.FLAME_BOLT_LIGHT  -> energyBolt(1f, 0.5f, 0.1f, 20f, ORB_FIRE),
    ProjectileType.BULLET_HEAVY      -> asRenderer(drawTwinTracers),
    ProjectileType.BULLET_LIGHT      -> asRenderer(drawSteelRound),
    ProjectileType.SONIC_WAVE_HEAVY  -> asRenderer(drawKeeningGhost),
    ProjectileType.SONIC_WAVE_MED    -> asRenderer(drawScreechFeather),
    ProjectileType.THORN_LIGHT       -> flyingShaft(SHF_STAKE, 0.62f, 0.46f, 0.26f, 24f),
    ProjectileType.LASER_HEAVY       -> laserBolt(BOLT_PRISM, 1f, 0.9f, 0.55f, 44f, 10f),
    ProjectileType.LASER_LIGHT       -> laserBolt(BOLT_HEX, 0.3f, 0.95f, 0.9f, 34f, 7.5f),
    ProjectileType.ARROW_HEAVY       -> flyingShaft(SHF_ARROW, 0.95f, 0.72f, 0.32f, 29f),
    ProjectileType.ARROW_LIGHT       -> flyingShaft(SHF_CARROW, 0.95f, 0.72f, 0.32f, 25f),
    ProjectileType.HOLY_BOLT_HEAVY   -> holyBolt(HOLY_STAR),
    ProjectileType.VENOM_BOLT_LIGHT  -> asRenderer(drawVenomBraid),

    // ── Plan 5a: melee and skirmisher kits (150-169), on existing looks ──
    ProjectileType.SHOCKWAVE       -> aoeRing(AOE_QUAKE, 1f, 0.84f, 0.42f, 44f, glow = 0xFFE68C, dust = 0xC8BCA4),
    ProjectileType.ICE_QUAKE       -> aoeRing(AOE_FROST, 0.62f, 0.85f, 1f, 46f, dust = 0xDCEBFA),
    ProjectileType.HOWL            -> aoeRing(AOE_SONIC, 0.72f, 0.8f, 0.95f, 60f),
    ProjectileType.FERAL_ROAR      -> aoeRing(AOE_SONIC, 0.95f, 0.62f, 0.25f, 44f),
    ProjectileType.EARTHSPLITTER   -> asRenderer(drawFissure),
    ProjectileType.GRASPING_DEAD   -> asRenderer(drawGraspingDead),
    ProjectileType.DEATH_GRIP      -> tether(TETH_DEATH, 0.46f, 0.2f, 0.64f),
    ProjectileType.TALON_GRAB      -> tether(TETH_TALON, 1f, 0.8f, 0.34f),
    ProjectileType.PARALYTIC_STING -> asRenderer(drawFlungBarb),
    ProjectileType.HAMMER_THROW    -> lobbed(LOB_HAMMER, 0.60f, 0.62f, 0.70f, 30f),
    ProjectileType.MEAT_HOOK       -> chainProj(CHN_HOOK, 0.80f, 0.80f, 0.84f, 6f),
    ProjectileType.FLAMBE          -> energyBolt(1f, 0.55f, 0.15f, 22f, ORB_FLAMBE),
    ProjectileType.HOLY_NOVA       -> holyBolt(HOLY_LANCE),
    ProjectileType.AXE_SPIN        -> bladeSpinner(WPN_AXE, 0.78f, 0.70f, 0.55f, 30f),
    ProjectileType.VENOM_DART      -> flyingShaft(SHF_KUNAI, 0.4f, 0.9f, 0.35f, 26f),
    ProjectileType.TOXIC_SHURIKEN  -> shuriken(0.45f, 0.78f, 0.40f, 30f, cut = 0x7CE06A, kind = STAR_TOXIC),
    ProjectileType.FLURRY          -> fistProj(0.75f, 0.6f, 0.45f, 28f),
    ProjectileType.ROOTING_BOULDER -> boulder(24f, ROCK_ROOT),
    ProjectileType.EMBER_FAN       -> energyBolt(1f, 0.55f, 0.15f, 18f, ORB_EMBER),
    // ── Plan 5a: primaries with an identity of their own (170-175): the base type's look, in its
    // thrower's colours ──
    ProjectileType.FENRIR_CLAW     -> clawRake(3, false, 0f, 12f, 0.88f, 0.14f, 0.14f, 1f, 0.78f, 0.62f, 0.1f, 0.01f, 0.02f, RAKE_BLOOD),
    ProjectileType.GHOUL_CLAW      -> clawRake(3, false, 0.06f, 11.5f, 0.55f, 0.88f, 0.3f, 0.92f, 1f, 0.72f, 0.08f, 0.16f, 0.04f, RAKE_ICHOR),
    ProjectileType.SHARK_CLAW      -> clawRake(3, false, 0f, 11.5f, 0.38f, 0.68f, 0.98f, 0.95f, 1f, 1f, 0.04f, 0.12f, 0.26f, RAKE_SPRAY),
    ProjectileType.ICE_BOULDER     -> boulder(24f, ROCK_ICE),
    ProjectileType.DRAIN_BLADE     -> bladeSpinner(WPN_RUNE, 0.3f, 0.9f, 0.95f, 30f),
    ProjectileType.CHILL_BLADE     -> bladeSpinner(WPN_RUNE, 0.66f, 0.56f, 1f, 30f),
    // Of their own for their numbers, drawn as the type they were made from
    ProjectileType.ARENA_AXE       -> bladeSpinner(WPN_ARENA, 0.78f, 0.70f, 0.55f, 30f, cut = 0xFFC23D),
    ProjectileType.THROWING_STAR   -> shuriken(0.72f, 0.74f, 0.82f, 30f, cut = 0xC79BFF, kind = STAR_ASSASSIN),
    ProjectileType.MANTIS_SCYTHE   -> clawRake(1, true, 0f, 13f, 0.5f, 0.88f, 0.32f, 0.92f, 1f, 0.8f, 0.06f, 0.18f, 0.04f, RAKE_SPARKS),
    ProjectileType.CARD_HEAVY      -> bladeSpinner(WPN_SPADE, 0.92f, 0.25f, 0.32f, 26f, 0.22),
    ProjectileType.CHAIN_BOLT_HEAVY -> chainProj(CHN_PUPPET, 0.62f, 0.64f, 0.72f, 5.5f),
    // The Gladiator's rope, a type of its own for the hold on its catch: the lasso it always was
    ProjectileType.LASSO           -> chainProj(CHN_LASSO, 0.72f, 0.54f, 0.30f),
    // The MMO's mobs' blows (design/mmo.md, *Mobs*): the type each was made from, in the colours of
    // what strikes with it (a blow is shared by the mobs that strike alike: roster/Mobs.scala)
    ProjectileType.MOB_NIP         -> jaws(JAW_NIP, 0.86f, 0.80f, 0.74f),
    ProjectileType.MOB_GORE        -> goreHorn(HORN_BEAST),
    ProjectileType.MOB_ICE_SLAM    -> boulder(19f, ROCK_ICE),
    ProjectileType.MOB_PINCH       -> jaws(JAW_PINCER, 0.98f, 0.46f, 0.22f),
    ProjectileType.MOB_MAUL        -> clawRake(3, false, 0.06f, 12f, 0.6f, 0.82f, 0.72f, 0.9f, 1f, 0.92f, 0.08f, 0.14f, 0.12f, RAKE_ICHOR),
    ProjectileType.MOB_ZAP         -> laserBolt(BOLT_LASER, 0.35f, 0.9f, 1f, 30f, 7f),
    ProjectileType.MOB_FIRE_SMASH  -> energyBolt(1f, 0.5f, 0.08f, 16f, ORB_FIRE),
    ProjectileType.MOB_BITE        -> jaws(JAW_BITE, 0.95f, 0.72f, 0.4f),
    ProjectileType.MOB_STONE_FIST  -> boulder(20f, ROCK_MARBLE),
    // A beak's jab is a beak snapping (the Raptor's kick, a foot as big as the bird that struck with it,
    // was a penguin throwing a claw); claws three bright claw marks; a sting a bee's; a bite of fire a
    // salamander's jaws with fire in its throat (Bites.jaws: render/projectiles/CLAUDE.md)
    ProjectileType.MOB_PECK        -> jaws(JAW_BEAK, 0.98f, 0.66f, 0.2f),
    ProjectileType.MOB_CLAWS       -> clawRake(3, false, 0f, 10f, 0.82f, 0.86f, 0.95f, 1f, 1f, 1f, 0.1f, 0.1f, 0.18f, RAKE_SPARKS),
    ProjectileType.MOB_STING       -> asRenderer(drawBeeSting),
    ProjectileType.MOB_SCORCH      -> jaws(JAW_SCORCH, 1f, 0.55f, 0.12f),
    // What is spat and thrown, small: a puff of spores, a gob of water, a snowball, a ghost light, a
    // sliver of crystal, a bronze feather, an ember
    ProjectileType.MOB_SPORES      -> energyBolt(0.62f, 0.42f, 0.86f, 11f, ORB_SPORE),
    ProjectileType.MOB_SPLASH      -> energyBolt(0.36f, 0.72f, 0.98f, 9.5f, ORB_WATER),
    ProjectileType.MOB_SNOWBALL    -> energyBolt(0.9f, 0.95f, 1f, 9.5f, ORB_SNOW),
    ProjectileType.MOB_WISP        -> energyBolt(0.5f, 0.98f, 0.82f, 10.5f, ORB_SPIRIT),
    ProjectileType.MOB_SHARD       -> flyingShaft(SHF_CRYSTAL, 0.86f, 0.5f, 0.98f, 18f),
    ProjectileType.MOB_QUILL       -> flyingShaft(SHF_QUILL, 0.86f, 0.6f, 0.26f, 22f),
    ProjectileType.MOB_EMBER       -> energyBolt(1f, 0.55f, 0.15f, 10.5f, ORB_EMBER),
    // The heavy ones: a club is a boulder of it, great jaws snapping, a poisoned bite the monitor's jaws dripping venom
    ProjectileType.MOB_SMASH       -> boulder(18f, ROCK_CLUB),
    ProjectileType.MOB_CHOMP       -> jaws(JAW_CHOMP, 0.98f, 0.95f, 0.86f),
    ProjectileType.MOB_VENOM_BITE  -> jaws(JAW_VENOM, 0.55f, 0.88f, 0.3f),
    // What an item looses (ItemType.Arrow): the Ranger's arrow, bigger, its fletching the item's orange
    ProjectileType.ITEM_ARROW      -> flyingShaft(SHF_IARROW, 1f, 0.5f, 0.27f, 31f),

    // ── What the volleys became (design/characters.md, *No volleys of more than three*) ──
    // The slams are a ring for the moment they are on the ground; what is seen of them is their
    // blast (render/blasts), and the three that were rings of eight thrown things are slams now
    ProjectileType.AXE_SPIN        -> aoeRing(AOE_SPIN, 1f, 0.56f, 0.2f, 44f, dust = 0xB49C7C),
    ProjectileType.MAUL            -> aoeRing(AOE_CLAW, 0.98f, 0.6f, 0.26f, 40f, dust = 0xB49A78),
    ProjectileType.BLOOD_FRENZY    -> aoeRing(AOE_CLAW, 0.92f, 0.12f, 0.16f, 40f, dust = 0x8C4444),
    ProjectileType.COMBUST         -> aoeRing(AOE_FIRE, 1f, 0.5f, 0.12f, 36f, glow = 0xFFB43C, dust = 0x5A4A44),
    ProjectileType.FROST_NOVA      -> aoeRing(AOE_FROST, 0.6f, 0.88f, 1f, 46f, dust = 0xDCEBFA),
    ProjectileType.REPULSE         -> aoeRing(AOE_SONIC, 0.65f, 0.42f, 1f, 46f),
    ProjectileType.SHOCK_BURST     -> aoeRing(AOE_SHOCK, 1f, 0.55f, 0.88f, 40f),
    ProjectileType.LUCKY_STREAK    -> aoeRing(AOE_LUCK, 1f, 0.84f, 0.3f, 34f, dust = 0xE6D2A0),
    ProjectileType.HORN_FLIP       -> aoeRing(AOE_QUAKE, 0.62f, 0.48f, 0.28f, 44f, dust = 0xA88A62),
    // The rest are variants drawn as their thrower draws the type they were made from
    ProjectileType.GALE            -> asRenderer(drawWindSwirl),
    ProjectileType.FROSTBITE       -> flyingShaft(SHF_FANG, 0.55f, 0.85f, 1f, 22f),
    ProjectileType.HAILSTORM       -> asRenderer(drawCloudPuff),
    ProjectileType.SHADOW_BIND     -> asRenderer(drawShadeBind),
    ProjectileType.LULLABY         -> asRenderer(drawLullaby),
    ProjectileType.DIVINE_JUDGMENT -> holyBolt(HOLY_WINGS),
    ProjectileType.PINNING_SPEAR   -> flyingShaft(SHF_SPEAR, 0.95f, 0.82f, 0.42f, 28f),
    ProjectileType.SHACKLES        -> chainProj(CHN_IRONS, 0.52f, 0.54f, 0.62f, 6f),
    ProjectileType.ION_SHOT        -> laserBolt(BOLT_ION, 0.35f, 0.82f, 1f, 40f, 9f),
    ProjectileType.LAG_SPIKE       -> asRenderer(drawLagSpike),
    ProjectileType.PIN_DOWN        -> talonKick(0.36f, 0.44f, 0.6f, 0.9f, 0.88f, 0.8f, 0.75f, 0.88f, 1f, barred = true),
    ProjectileType.RIDDLE          -> asRenderer(drawRiddleEye),
    ProjectileType.BINDING_TALISMAN -> asRenderer(drawOfuda),
    ProjectileType.SERPENT_STRIKE  -> asRenderer(drawFireVenomHelix),
    ProjectileType.MARIONETTE      -> chainProj(CHN_CONTROL, 0.8f, 0.6f, 1f),
    ProjectileType.WILD_CARD       -> bladeSpinner(WPN_JOKER, 0.95f, 0.78f, 0.25f, 28f, 0.22),
    ProjectileType.DEATH_COIL      -> energyBolt(0.45f, 0.85f, 0.35f, 24f, ORB_COIL),
    ProjectileType.METEOR          -> energyBolt(1f, 0.55f, 0.2f, 30f, ORB_METEOR),
    ProjectileType.FLING           -> asRenderer(drawPoltergeistThrow),
    ProjectileType.WHIRLWIND       -> asRenderer(drawDjinnWhirl)
  )

  // Flat lookup table for O(1) renderer access without Option allocation.
  // Populated from registry at init time. Null entries = no renderer (use drawGeneric).
  private val _rendererLUT: Array[Renderer] = {
    val lut = new Array[Renderer](256)
    val iter = registry.iterator
    while (iter.hasNext) {
      val (pType, renderer) = iter.next()
      lut(pType & 0xFF) = renderer
    }
    lut
  }

  // ── One type, several fantasies ──
  // A type thrown by characters who have nothing in common is drawn as each one's, as its blast and
  // its sound are (GLBlastRenderers.styleOf, AbilitySounds). The registry holds a type's look for a
  // thrower nobody knows, which is always one of its throwers' own; this holds the rest, a row of
  // 256 characters for each type that has any. The Bard, the Musician and the Sphinx all fire a
  // SONIC_WAVE, and four characters a GUST: every one of them used to be the same crescent.
  private val _byChar = new Array[Array[Renderer]](256)

  // ── The colour a look lights the ground with and sheds its embers in ──
  // A projectile's light and the embers trailing it were its thrower's player colour, which is
  // random, plus a second light by its element: on a dark map a Necromancer's green skull could
  // light the ground pink and Anubis's golden ankh purple. A character's own look says its colour
  // here (0xRRGGBB); -1, for every look that doesn't, keeps the thrower's.
  private val _glowLUT: Array[Int] = Array.fill(256)(-1)
  private val _glowByChar = new Array[Array[Int]](256)

  /** The colour (0xRRGGBB) a projectile of `pType` thrown by `charId` lights the ground with and sheds
    * its embers in: its look's own, or -1 where the look has none of its own (the thrower's colour).
    * It follows [[getRenderer]]: the thrower's look for the type where they have one, else the type's. */
  def glowOf(charId: Byte, pType: Byte): Int = {
    if (charId != -1) {
      val own = _byChar(pType & 0xFF)
      if (own != null && own(charId & 0xFF) != null) {
        val g = _glowByChar(pType & 0xFF)
        return if (g == null) -1 else g(charId & 0xFF)
      }
    }
    _glowLUT(pType & 0xFF)
  }

  private def only(who: CharacterId, t: Byte, r: Renderer, glow: Int = -1): Unit = {
    var row = _byChar(t & 0xFF)
    if (row == null) { row = new Array[Renderer](256); _byChar(t & 0xFF) = row }
    row(who.id & 0xFF) = r
    var g = _glowByChar(t & 0xFF)
    if (g == null) { g = Array.fill(256)(-1); _glowByChar(t & 0xFF) = g }
    g(who.id & 0xFF) = glow
  }

  /** The colour of a type's own look (the registry's), for a look that has one. */
  private def glow(t: Byte, rgb: Int): Unit = _glowLUT(t & 0xFF) = rgb

  // ── Sound (Songs): each lit and trailing in its own colour ──
  only(CharacterId.Musician, ProjectileType.SONIC_WAVE, asRenderer(drawPowerChord), 0xFF4FB4)
  glow(ProjectileType.SONIC_WAVE, 0xFFC94A)       // the Bard's gold
  glow(ProjectileType.LULLABY, 0xA6C4FF)          // his lullaby's moon blue
  glow(ProjectileType.RIDDLE, 0xFFD24F)           // the Sphinx's gold
  glow(ProjectileType.SONIC_WAVE_MED, 0xE066FF)   // the Harpy's magenta
  glow(ProjectileType.SONIC_WAVE_HEAVY, 0xC8C4FF) // the Banshee's silver lilac
  // The Musician's and the Sphinx's charms were the Enchantress's heart
  only(CharacterId.Musician, ProjectileType.CHARM, asRenderer(drawHypnoDrum), 0xFF4FB4)
  only(CharacterId.Sphinx, ProjectileType.CHARM, asRenderer(drawRiddleMark), 0xF5CC45)
  // ── Wind (Winds): each lit and trailing in its own wind's colour ──
  glow(ProjectileType.WIND_BLADE, 0x7FEBD0)       // the Windwalker's mint
  glow(ProjectileType.GALE, 0x8CF2D2)
  glow(ProjectileType.GUST, 0xFFE6A6)             // the Raptor's golden wind
  glow(ProjectileType.HAILSTORM, 0xB3DBFF)        // the Cloudrunner's ice
  only(CharacterId.Cloudrunner, ProjectileType.WIND_BLADE, asRenderer(drawCloudlet), 0xD6EBFF)

  // ── Birds of prey: each one's kick in its own feathers (Bites) ──
  glow(ProjectileType.TALON, 0xFFDB8C)            // the Raptor's
  only(CharacterId.Hawk, ProjectileType.TALON, talonKick(0.36f, 0.44f, 0.6f, 0.9f, 0.88f, 0.8f, 0.75f, 0.88f, 1f, barred = true), 0xBFE0FF)
  only(CharacterId.Griffin, ProjectileType.TALON, talonKick(0.92f, 0.7f, 0.26f, 1f, 0.9f, 0.6f, 1f, 0.8f, 0.35f), 0xFFCC59)

  // ── Pulls, each tied to its own thrower (Tethers) ──
  only(CharacterId.Kraken, ProjectileType.TENTACLE, tether(TETH_KRAKEN, 0.2f, 0.27f, 0.62f), 0x6B8CFF)
  only(CharacterId.Gorilla, ProjectileType.GRAB, tether(TETH_HAND, 0.3f, 0.3f, 0.34f), 0xB8B8C8)
  only(CharacterId.Thornweaver, ProjectileType.VINE_WHIP, tether(TETH_BLOSSOM, 0.30f, 0.62f, 0.20f), 0xFF9ECC)
  // the Treant's Root Pull is a root of its own bark, where it was the Druid's vine
  only(CharacterId.Treant, ProjectileType.VINE_WHIP, tether(TETH_ROOT, 0.5f, 0.34f, 0.18f), 0xC79A5C)

  // ── Beams and restraints, each its thrower's (Beams, Chains) ──
  glow(ProjectileType.LASER, 0xFF4433)            // the Android's red
  only(CharacterId.Photon, ProjectileType.LASER, laserBolt(BOLT_SPECTRUM, 1f, 0.9f, 0.55f, 40f, 9f), 0xFFF0C0) // his Prism, a colour each
  glow(ProjectileType.LASER_HEAVY, 0xFFE8A6)       // the Photon's white gold
  glow(ProjectileType.LASER_LIGHT, 0x4DF2E6)       // the Sentinel's
  glow(ProjectileType.EYE_BEAM, 0xFF7A26)          // the Cyclops's searing beam
  glow(ProjectileType.RAILGUN, 0x66B3FF)
  glow(ProjectileType.SNIPER_BEAM, 0x7AC2FF)
  glow(ProjectileType.ICE_BEAM, 0xB8E6FF)          // the Cryomancer's frost
  only(CharacterId.Spaceman, ProjectileType.ICE_BEAM, asRenderer(drawFreezeRay), 0x66E6FF) // his ray gun's freeze ray
  glow(ProjectileType.STONE_GAZE, 0xFFD133)        // Medusa's golden eye
  glow(ProjectileType.PETRIFY, 0xCCFF66)
  glow(ProjectileType.CHAIN_BOLT, 0xD6DAE6)        // the Warden's steel
  only(CharacterId.Inquisitor, ProjectileType.CHAIN_BOLT, chainProj(CHN_CROSS, 1f, 0.78f, 0.22f), 0xFFC94A) // his cross
  glow(ProjectileType.LOCKDOWN_CHAIN, 0xFAC238)    // the Warden's gold padlock
  only(CharacterId.Sentinel, ProjectileType.LOCKDOWN_CHAIN, chainProj(CHN_HEX, 0.4f, 0.86f, 1f), 0x66DBFF) // his shield's light
  glow(ProjectileType.SHACKLES, 0xFFC94A)          // the Inquisitor's gold
  glow(ProjectileType.CHAIN_BOLT_HEAVY, 0x6B8CF0)  // the Puppeteer's soldier's blue coat
  glow(ProjectileType.MEAT_HOOK, 0xDDE3EE)
  glow(ProjectileType.ROPE, 0xD9B880)              // the Pirate's
  glow(ProjectileType.TENTACLE, 0x5CE0A0)          // the Spaceman's
  glow(ProjectileType.VINE_WHIP, 0x8CE05C)         // the Druid's
  glow(ProjectileType.DEATH_GRIP, 0xB38CFF)
  glow(ProjectileType.LASSO, 0xD9B880)            // the Gladiator's
  only(CharacterId.Puppeteer, ProjectileType.ROPE, chainProj(CHN_STRING, 0.8f, 0.6f, 1f), 0xB880FF)
  glow(ProjectileType.GRAB, 0xD9A066)             // the Bear's
  glow(ProjectileType.TALON_GRAB, 0xFFCC59)
  glow(ProjectileType.JAW, 0x66A8FF)

  // ── Claw marks, each in its own colour (Bites) ──
  glow(ProjectileType.CLAW_SWIPE, 0x9CC8FF)       // the Wolf's ice
  only(CharacterId.Bear, ProjectileType.CLAW_SWIPE,
    clawRake(3, false, 0f, 12f, 0.95f, 0.62f, 0.3f, 1f, 0.95f, 0.82f, 0.22f, 0.1f, 0.03f, RAKE_DUST), 0xF29E4C)
  glow(ProjectileType.MAUL, 0xFA8038)
  glow(ProjectileType.FENRIR_CLAW, 0xE0242A)
  glow(ProjectileType.BLOOD_FRENZY, 0xEB1F29)
  glow(ProjectileType.GHOUL_CLAW, 0x8CE04C)
  glow(ProjectileType.SHARK_CLAW, 0x61AEFA)
  glow(ProjectileType.MANTIS_SCYTHE, 0x80E052)
  // The mobs' blows
  glow(ProjectileType.MOB_NIP, 0xE6CDB8)
  glow(ProjectileType.MOB_PINCH, 0xFA7538)
  glow(ProjectileType.MOB_MAUL, 0x99D1B8)
  glow(ProjectileType.MOB_BITE, 0xF2B866)
  glow(ProjectileType.MOB_ICE_SLAM, 0x9EBDEB)
  glow(ProjectileType.MOB_FIRE_SMASH, 0xFF8529)
  // the Arcanum's Arcane Sentry bursts the Magma Brute's fist of fire as arcane fire, violet
  only(CharacterId.ArcaneSentry, ProjectileType.MOB_FIRE_SMASH, energyBolt(0.70f, 0.42f, 1f, 16f, ORB_FIRE), 0xB46BFF)
  glow(ProjectileType.MOB_STONE_FIST, 0xEBE6D6)
  glow(ProjectileType.MOB_ZAP, 0x59E6FF)
  glow(ProjectileType.MOB_PECK, 0xF5A742)
  glow(ProjectileType.MOB_CLAWS, 0xD1DBF2)
  glow(ProjectileType.MOB_STING, 0xFAD133)
  glow(ProjectileType.MOB_SCORCH, 0xFF8C1F)
  glow(ProjectileType.MOB_SPORES, 0x9E6BDB)
  glow(ProjectileType.MOB_SPLASH, 0x5CB8FA)
  glow(ProjectileType.MOB_SNOWBALL, 0xE6F2FF)
  // the Carnival's Fluff throws the snowball as a ball of spun sugar, in its own pink (it slows as the snowball does)
  only(CharacterId.Fluff, ProjectileType.MOB_SNOWBALL, energyBolt(1f, 0.62f, 0.82f, 9.5f, ORB_SNOW), 0xFF9CCF)
  glow(ProjectileType.MOB_WISP, 0x80FAD1)
  // the Shogunate's Kitsune throws the fen's ghost light as foxfire, in its tails' blue
  only(CharacterId.Kitsune, ProjectileType.MOB_WISP, energyBolt(0.42f, 0.70f, 1f, 10.5f, ORB_SPIRIT), 0x6BAEFF)
  // ...and the Arcanum's Familiar spits it as witchfire, in a cat-spirit's violet
  only(CharacterId.Familiar, ProjectileType.MOB_WISP, energyBolt(0.74f, 0.46f, 1f, 10.5f, ORB_SPIRIT), 0xBB78FF)
  glow(ProjectileType.MOB_SHARD, 0xDB80FA)
  // the Metropolis's Adbot throws the crystal flats' shard in its screen's amber, so it reads as a pop-up
  only(CharacterId.Adbot, ProjectileType.MOB_SHARD, flyingShaft(SHF_AMBER, 1f, 0.70f, 0.28f, 18f), 0xFFB347)
  glow(ProjectileType.MOB_QUILL, 0xDB9942)
  glow(ProjectileType.MOB_EMBER, 0xFF8C26)
  glow(ProjectileType.MOB_SMASH, 0xC7B299)
  glow(ProjectileType.MOB_CHOMP, 0xFAF2DB)
  glow(ProjectileType.MOB_VENOM_BITE, 0x8CE04C)
  glow(ProjectileType.ITEM_ARROW, 0xFF7A45)
  // The two primaries made from the Dullahan's cursed blade, each in its own thrower's colour
  glow(ProjectileType.DRAIN_BLADE, 0x4FE6F2)      // the Revenant's soul-fire
  glow(ProjectileType.CHILL_BLADE, 0xA88FFF)      // the Death Knight's violet

  // ── Thrown weapons, each its thrower's, lit in the colour of the cut it turns in (Blades) ──
  glow(ProjectileType.AXE, 0xFF7A2E)              // the Berserker's rage
  only(CharacterId.Barbarian, ProjectileType.AXE, bladeSpinner(WPN_LABRYS, 0.72f, 0.72f, 0.76f, 30f, cut = 0xE8402A), 0xE8402A)
  glow(ProjectileType.ARENA_AXE, 0xFFC23D)
  glow(ProjectileType.BONE_AXE, 0xB8F27A)         // the Skeleton King's corpse-light
  glow(ProjectileType.BONE_THROW, 0x9ED86A)
  glow(ProjectileType.BONE_BOOMERANG, 0x9ED86A)
  glow(ProjectileType.KATANA, 0x4FA8FF)
  glow(ProjectileType.HOLY_BLADE, 0xFFDB66)       // the Paladin's gold
  only(CharacterId.Crusader, ProjectileType.HOLY_BLADE, bladeSpinner(WPN_CRUSADER, 0.9f, 0.2f, 0.2f, 31f, cut = 0xFF4A3A), 0xFF4A3A)
  glow(ProjectileType.KNIFE, 0xFFD9A0)
  glow(ProjectileType.CURSED_BLADE, 0xE52E47)
  glow(ProjectileType.BOOMERANG_BLADE, 0xE52E47)
  glow(ProjectileType.CARD, 0xEB4052)
  glow(ProjectileType.CARD_HEAVY, 0xEB4052)
  glow(ProjectileType.SHURIKEN, 0x8FC4FF)
  glow(ProjectileType.TOXIC_SHURIKEN, 0x7CE06A)
  glow(ProjectileType.THROWING_STAR, 0xC79BFF)

  // ── Heavy things, each its thrower's (Heavies) ──
  glow(ProjectileType.ROCKET, 0xFF9C3F)           // the Soldier's, its flame
  only(CharacterId.Cyborg, ProjectileType.ROCKET, rocket(RKT_CYBORG), 0x59E6FF)
  only(CharacterId.Bombardier, ProjectileType.ROCKET, rocket(RKT_BOMB), 0xFFB03F)
  glow(ProjectileType.BOULDER, 0xC79A66)          // the Earthshaker's clod of earth
  only(CharacterId.Gorilla, ProjectileType.BOULDER, boulder(24f, ROCK_GRANITE), 0xC0C0CC)
  only(CharacterId.Beetle, ProjectileType.BOULDER, boulder(24f, ROCK_DUNG), 0xA67C4C)
  only(CharacterId.Golem, ProjectileType.BOULDER, boulder(24f, ROCK_RUNE), 0x66E6F2)
  glow(ProjectileType.THROWN_BOULDER, 0xE6BF8C)   // the Cyclops's sandstone
  glow(ProjectileType.ROOTING_BOULDER, 0xA6CC66)
  glow(ProjectileType.ICE_BOULDER, 0xB8E0FF)
  glow(ProjectileType.GEYSER, 0x6BB8FF)

  // ── Ghosts (Spirits) ──
  glow(ProjectileType.SOUL_BOLT, 0x3FC9BC)        // the Wraith's teal
  glow(ProjectileType.SOUL_BOLT_HEAVY, 0x8FB4FF)  // the Phantom's pale blue
  glow(ProjectileType.SHADOW_HAUNT, 0x8FB4FF)
  glow(ProjectileType.ECHO_BOLT, 0xC8C4FF)        // the Banshee's silver-lilac
  glow(ProjectileType.SHADOW_BOLT, 0x9A5CFF)      // the Shade's lilac
  only(CharacterId.Poltergeist, ProjectileType.SOUL_BOLT_HEAVY, asRenderer(drawPoltergeistThrow), 0xB4B0FF)

  // ── The undead and the damned (Necromancy) ──
  glow(ProjectileType.LIFE_DRAIN, 0x4FE6F2)       // the Revenant's soul-fire
  glow(ProjectileType.LEECH_BOLT, 0x63D9FF)       // the Lich's cyan, all three
  glow(ProjectileType.SOUL_DRAIN, 0x63D9FF)
  only(CharacterId.Lich, ProjectileType.FROST_SHARD, asRenderer(drawGraveIce), 0x63D9FF)
  only(CharacterId.Necromancer, ProjectileType.DEATH_BOLT, asRenderer(drawGreenFlameSkull), 0x5CF26B)
  only(CharacterId.Shadowfiend, ProjectileType.DEATH_BOLT, asRenderer(drawFiendEye), 0xF25CB4)

  // ── Relics ──
  glow(ProjectileType.CURSE, 0x4FE6A6)            // the Mummy's curse, jade fire off a mask of gold
  glow(ProjectileType.WHIRLWIND, 0x9C80FF)        // the Djinn's violet smoke
  glow(ProjectileType.MYSTIC_BOLT, 0x4F8CFF)      // the Yokai's foxfire
  glow(ProjectileType.ACID_FLASK, 0x7CF240)
  glow(ProjectileType.RUNE_BOLT, 0x4FD9FF)        // the Runesmith's runes
  only(CharacterId.Mummy, ProjectileType.SAND_SHOT, asRenderer(drawScarab), 0xE6C25A)
  only(CharacterId.Anubis, ProjectileType.DEATH_BOLT, asRenderer(drawAnkh), 0xF2C24F)
  only(CharacterId.Anubis, ProjectileType.CURSE, asRenderer(drawJackalSpirit), 0xF2B84F)
  only(CharacterId.Djinn, ProjectileType.MYSTIC_BOLT, asRenderer(drawGenieLamp), 0x8C80FF)
  only(CharacterId.Alchemist, ProjectileType.FIREBALL, asRenderer(drawExplosivePotion), 0xFF8C2E)

  // ── Poison (Venoms) ──
  glow(ProjectileType.MIASMA, 0x9CC23F)           // the Plague Doctor's sickly fog
  glow(ProjectileType.VENOM_BOLT, 0x5CD94F)       // the Serpent's green
  glow(ProjectileType.VENOM_BOLT_LIGHT, 0x8CF24F) // the Hydra's, all three
  glow(ProjectileType.POISON_CLOUD, 0x5CC28C)
  only(CharacterId.PlagueDoctor, ProjectileType.PLAGUE_BOLT, asRenderer(drawFlyBlownGlob), 0xB4C23F)
  only(CharacterId.Hydra, ProjectileType.VENOM_BOLT, asRenderer(drawHydraHead), 0x8CF24F)
  only(CharacterId.Medusa, ProjectileType.VENOM_BOLT, asRenderer(drawOuroboros), 0x6FD96B)

  // ── Guns and machines (Arsenal) ──
  glow(ProjectileType.NORMAL, 0x4FE6FF)           // the Spaceman's plasma, not the player's colour
  glow(ProjectileType.BULLET, 0xFF4F2E)           // the Soldier's red tracer
  glow(ProjectileType.BULLET_HEAVY, 0xFFD23F)     // the Pilot's yellow ones
  glow(ProjectileType.SEISMIC_SLAM, 0xFF9C3F)     // the rocket under the Mech Pilot's fist
  glow(ProjectileType.GRAVITY_BALL, 0xA56BFF)     // the Graviton's violet
  only(CharacterId.Pirate, ProjectileType.BULLET, asRenderer(drawMusketBall), 0xFFA54F)
  only(CharacterId.Pilot, ProjectileType.BULLET, asRenderer(drawBiplane), 0xFF6B4F)

  // ── Shafts: each lit in its own colour; the Centaur's javelin, the Serpent's spit, the Thornweaver's rose ──
  glow(ProjectileType.ARROW, 0xE8503A)            // the Ranger's red feathers
  glow(ProjectileType.ARROW_HEAVY, 0xE8503A)
  glow(ProjectileType.POISON_ARROW, 0x7CE04F)
  glow(ProjectileType.ARROW_LIGHT, 0xE8A04F)      // the Centaur's bronze
  glow(ProjectileType.SPEAR, 0xF2D27A)            // the Valkyrie's gold and steel
  glow(ProjectileType.PINNING_SPEAR, 0xF2D27A)
  glow(ProjectileType.POISON_DART, 0x8CE04C)      // the Chameleon's poison
  glow(ProjectileType.VENOM_DART, 0x7CE04F)
  glow(ProjectileType.THORN, 0x9CC85A)
  glow(ProjectileType.THORN_LIGHT, 0xB48C54)      // the Treant's wood
  glow(ProjectileType.FROST_SHARD, 0x8CD8FF)
  glow(ProjectileType.FROST_SHARD_LIGHT, 0x8CD8FF)
  glow(ProjectileType.RICOCHET_SHARD, 0x8CD8FF)
  glow(ProjectileType.FROSTBITE, 0x7CC8FF)
  glow(ProjectileType.GLACIER_SPIKE, 0x8CD8FF)
  glow(ProjectileType.GRAVITY_LANCE, 0xE05CF0)    // the Voidwalker's magenta rim
  glow(ProjectileType.FIST, 0xCC70FF)             // the Shapeshifter's wild violet
  glow(ProjectileType.CHARGE_FIST, 0xFFD24F)      // the Monk's chi
  glow(ProjectileType.FLURRY, 0xFFD24F)
  only(CharacterId.Centaur, ProjectileType.SPEAR, flyingShaft(SHF_JAVELIN, 0.95f, 0.66f, 0.30f, 28f), 0xE89A4A)
  only(CharacterId.Serpent, ProjectileType.POISON_DART, asRenderer(drawVenomSpit), 0x5CD94F)
  only(CharacterId.Thornweaver, ProjectileType.THORN, flyingShaft(SHF_ROSE, 0.92f, 0.45f, 0.60f, 26f), 0xFF8EC0)

  // ── Lightning (Electricity): the Stormcaller's yellow, Tesla's arc blue, the Chronomancer's gold ──
  glow(ProjectileType.LIGHTNING, 0xFFDB29)
  glow(ProjectileType.CHAIN_LIGHTNING, 0xFFDB29)
  glow(ProjectileType.THUNDER_STRIKE, 0xFFDB29)
  glow(ProjectileType.CHAIN_LIGHTNING_FORK, 0x61D1FF)
  glow(ProjectileType.TESLA_COIL, 0x61D1FF)
  only(CharacterId.Tesla, ProjectileType.LIGHTNING, lightningBolt(0.38f, 0.82f, 1f, style = ZAP_TESLA), 0x61D1FF)
  only(CharacterId.Tesla, ProjectileType.CHAIN_LIGHTNING, lightningBolt(0.38f, 0.82f, 1f, heavy = true, style = ZAP_TESLA), 0x61D1FF)
  only(CharacterId.Chronomancer, ProjectileType.LIGHTNING, lightningBolt(1f, 0.64f, 0.2f, style = ZAP_CLOCK), 0xFFA333)

  // ── Magic bolts of their own (Bolts): the void, time, data, holy light ──
  glow(ProjectileType.VOID_BOLT, 0xE052FF)        // the Voidwalker's magenta
  glow(ProjectileType.GRAVITY_WELL, 0x9C7AFF)     // the Chronomancer's rift
  glow(ProjectileType.GRAVITY_LOCK, 0x8C5CFF)
  glow(ProjectileType.DATA_BOLT, 0x38FF75)        // the Hacker's terminal green
  glow(ProjectileType.VIRUS, 0xFF3850)
  glow(ProjectileType.LAG_SPIKE, 0xFF4FD9)        // the Glitcher's magenta
  only(CharacterId.Glitcher, ProjectileType.DATA_BOLT, dataBolt(DATA_GLITCH), 0xFF4FD9)
  glow(ProjectileType.HOLY_BOLT, 0xFFD45C)
  glow(ProjectileType.HOLY_BOLT_HEAVY, 0xFFD45C)
  glow(ProjectileType.SMITE, 0xFFC23D)
  glow(ProjectileType.DIVINE_JUDGMENT, 0xFFE58C)
  glow(ProjectileType.HOLY_NOVA, 0xFFE070)
  glow(ProjectileType.ACID_BOMB, 0x7FE62E)

  // ── The elementalists (Elements), what surges along the ground (Surges) and the vortex bomb's three (Vortices) ──
  glow(ProjectileType.SPLASH, 0x4FA0FF)           // the Tidecaller's water
  glow(ProjectileType.TIDAL_WAVE, 0x5CAEFF)
  glow(ProjectileType.SAND_SHOT, 0xE6C27A)        // the Sandstorm's sand
  glow(ProjectileType.SAND_BLAST, 0xEBC47F)
  glow(ProjectileType.INFERNO_BLAST, 0xFF7A1F)    // the Inferno's house fire
  glow(ProjectileType.FLAME_WAVE, 0xFF8526)
  glow(ProjectileType.ACID_SPRAY, 0xA8F03A)       // the Scorpion's acid
  glow(ProjectileType.EARTHSPLITTER, 0xF0602E)    // the Barbarian's fury glowing in the split
  glow(ProjectileType.VORTEX_BOMB, 0xC77AFF)      // the Graviton's black hole
  only(CharacterId.Inferno, ProjectileType.VORTEX_BOMB, asRenderer(drawFireTornado), 0xFF7A1F)
  only(CharacterId.Shadowfiend, ProjectileType.VORTEX_BOMB, asRenderer(drawVoidMaw), 0xF25CB4)

  // ── The beasts (Critters), the sonic boom (Booms) and the two pulls that are now tied (Tethers) ──
  glow(ProjectileType.STING, 0xFF8CE0)            // the Jellyfish's pink
  glow(ProjectileType.WEB_SHOT, 0xF2F2EB)
  glow(ProjectileType.SONIC_BOOM, 0xFFD966)       // the Bard's gold
  glow(ProjectileType.TONGUE, 0xFF7396)
  glow(ProjectileType.BANDAGE_WHIP, 0xEDE0BD)
  only(CharacterId.Mantis, ProjectileType.SHADOW_HAUNT, asRenderer(drawMantisStrike), 0x7AE64F)
  only(CharacterId.Gorilla, ProjectileType.SEISMIC_SLAM, asRenderer(drawGroundPound), 0xC29C5C)
  only(CharacterId.Musician, ProjectileType.SONIC_BOOM, asRenderer(drawGuitarPick), 0xFF5CB4)

  // ── What is lobbed (Lobbed): the grenade four ways, each a light of its own ──
  glow(ProjectileType.GRENADE, 0xE0A040)          // the Soldier's frag: its fuse's spark
  glow(ProjectileType.CLUSTER_BOMB, 0xFFB43C)     // the Bombardier's fuses
  glow(ProjectileType.NAPALM_STRIKE, 0xFF8A2E)    // the Pilot's napalm
  glow(ProjectileType.BLIGHT_BOMB, 0xC8D84A)      // the Plague Doctor's pus
  glow(ProjectileType.MUD_BOMB, 0x8C6A3A)         // the Mudslinger's mud
  glow(ProjectileType.INK_SNARE, 0x6A5CB4)        // the Kraken's ink
  glow(ProjectileType.AVALANCHE_CRUSH, 0x9CD2FF)  // the Avalanche's ice
  glow(ProjectileType.SHOVEL, 0x62F07A)           // the Gravedigger's grave-light
  glow(ProjectileType.HAMMER, 0xFF9C30)           // the Blacksmith's forge
  glow(ProjectileType.HAMMER_THROW, 0xFF9C30)
  glow(ProjectileType.HEAD_THROW, 0xFFE6B4)       // the Minotaur's ivory
  only(CharacterId.Bombardier, ProjectileType.GRENADE, lobbed(LOB_BOMB, 1f, 0.7f, 0.24f, 17f), 0xFFB43C)
  only(CharacterId.Railgunner, ProjectileType.GRENADE, lobbed(LOB_EMP, 0.35f, 0.65f, 1f, 17f), 0x5AA8FF)
  only(CharacterId.Pirate, ProjectileType.GRENADE, lobbed(LOB_CANNON, 0.9f, 0.6f, 0.3f, 17f), 0xFFA040)

  // ── The slams (AoeRings), each its thrower's: TREMOR_SLAM five ways, SEISMIC_ROOT two ──
  glow(ProjectileType.ERUPTION, 0xFF7A1E)
  glow(ProjectileType.THORN_WALL, 0x6CC24A)
  glow(ProjectileType.SEISMIC_ROOT, 0xB48C5A)
  glow(ProjectileType.ROOT_GROWTH, 0x8CC85A)
  glow(ProjectileType.TREMOR_SLAM, 0x4FE6FF)
  glow(ProjectileType.ENTANGLE, 0xFF7AB4)
  glow(ProjectileType.SOUL_HARVEST, 0x62F07A)
  glow(ProjectileType.OVERCLOCK_BEAM, 0x4CD6FF)
  glow(ProjectileType.SHOCKWAVE, 0xFFDC70)
  glow(ProjectileType.ICE_QUAKE, 0x9CD8FF)
  glow(ProjectileType.HOWL, 0xC0D4FF)
  glow(ProjectileType.FERAL_ROAR, 0xFFA040)
  glow(ProjectileType.AXE_SPIN, 0xFF8C34)
  glow(ProjectileType.MAUL, 0xFFA040)
  glow(ProjectileType.BLOOD_FRENZY, 0xFF2E3A)
  glow(ProjectileType.COMBUST, 0xFF8A26)
  glow(ProjectileType.FROST_NOVA, 0x9CE0FF)
  glow(ProjectileType.REPULSE, 0xB07AFF)
  glow(ProjectileType.SHOCK_BURST, 0xFF8CE0)
  glow(ProjectileType.LUCKY_STREAK, 0xFFD24C)
  glow(ProjectileType.HORN_FLIP, 0xB48C5A)
  only(CharacterId.Banshee, ProjectileType.TREMOR_SLAM, aoeRing(AOE_SONIC, 0.82f, 0.8f, 1f, 46f), 0xD2CCFF)
  only(CharacterId.Shadowfiend, ProjectileType.TREMOR_SLAM, aoeRing(AOE_VOID, 0.94f, 0.36f, 0.78f, 46f), 0xF25CB4)
  only(CharacterId.Nanoswarm, ProjectileType.TREMOR_SLAM, aoeRing(AOE_SWARM, 0.25f, 0.85f, 0.65f, 46f), 0x40D8A6)
  only(CharacterId.Harpy, ProjectileType.TREMOR_SLAM, aoeRing(AOE_SONIC, 1f, 0.46f, 0.92f, 46f), 0xFF76EB)
  only(CharacterId.Anubis, ProjectileType.SEISMIC_ROOT, aoeRing(AOE_SAND, 0.97f, 0.77f, 0.26f, 38f, glow = 0xFFD24A, dust = 0xE6C27A), 0xF7C442)

  // ── What the volleys became: each in the colour of the look it was made from ──
  glow(ProjectileType.SHADOW_BIND, 0x9A5CFF)      // the Shade's lilac
  glow(ProjectileType.PIN_DOWN, 0xBFE0FF)         // the Hawk's kick
  glow(ProjectileType.BINDING_TALISMAN, 0xFF5A4F) // the Yokai's ofuda
  glow(ProjectileType.SERPENT_STRIKE, 0xE6A53F)   // the Chimera's fire and venom
  glow(ProjectileType.MARIONETTE, 0xB880FF)       // the Puppeteer's strings
  glow(ProjectileType.FLING, 0xB4B0FF)            // the Poltergeist's crockery
  glow(ProjectileType.WHIRLWIND, 0x8C80FF)        // the Djinn's lamp
  glow(ProjectileType.ION_SHOT, 0x59D1FF)
  glow(ProjectileType.DEATH_COIL, 0x73D959)
  glow(ProjectileType.METEOR, 0xFF8C33)
  glow(ProjectileType.WILD_CARD, 0xF2C740)

  // ═══════════════════════════════════════════════════════════════
  //  SPECIALIZED RENDERERS
  // ═══════════════════════════════════════════════════════════════

  // ── Electricity ──
  //
  // A bolt is a channel through the air, and the air doesn't move: its kinks are fixed to the
  // ground along the flight line, so as the head flies on it draws the channel and leaves it
  // standing behind, fading. It is straight runs between sharp kinks — a smooth meander, tried
  // first, is a worm — laid out as two levels of midpoint displacement: a kink of its own every
  // other node, and each node between knocked aside from the middle of its neighbours by a
  // crackle re-struck twenty times a second. The big kinks hold while the small ones flicker.
  //
  // The bolt this replaced was a zigzag built relative to the head and re-rolled whole every
  // three frames, with kinks up to 23px either side of segments 7px long: a sawtooth stick
  // carried along by the head, jumping to a new shape twenty times a second, every hairpin
  // corner mitred into a needle. That, and three prongs striking out ahead of the head like
  // the legs of a bug, was the glitch.

  // ═══════════════════════════════════════════════════════════════
  //  CHARACTER-SPECIFIC SPECIALIZED RENDERERS
  // ═══════════════════════════════════════════════════════════════


  // ── Drawn as they are (see draw): fixed to the ground, tied to their thrower, or on an arc of
  // their own, which a stretch about the hitbox would drag across the ground ──
  private val _plain: Array[Boolean] = {
    import ProjectileType._
    val a = new Array[Boolean](256)
    for (t <- Seq(
      // slams round the caster
      ERUPTION, THORN_WALL, SEISMIC_ROOT, ROOT_GROWTH, TREMOR_SLAM, ENTANGLE, SOUL_HARVEST, OVERCLOCK_BEAM, SHOCKWAVE,
      ICE_QUAKE, HOWL, FERAL_ROAR, AXE_SPIN, MAUL, BLOOD_FRENZY, COMBUST, FROST_NOVA, REPULSE, SHOCK_BURST,
      LUCKY_STREAK, HORN_FLIP,
      // channels and things standing on the ground
      LIGHTNING, CHAIN_LIGHTNING, TESLA_COIL, CHAIN_LIGHTNING_FORK, THUNDER_STRIKE, EARTHSPLITTER, GEYSER,
      GRASPING_DEAD, RAISE_DEAD, TIDAL_WAVE, VORTEX_BOMB, WEB_TRAP, GRAVITY_WELL,
      // tied to the thrower
      TENTACLE, VINE_WHIP, BANDAGE_WHIP, GRAB, JAW, TONGUE, DEATH_GRIP, TALON_GRAB,
      ROPE, LASSO, CHAIN_BOLT, LOCKDOWN_CHAIN, MEAT_HOOK, CHAIN_BOLT_HEAVY, SHACKLES, MARIONETTE,
      // lobbed, on arcs of their own over a shadow on the ground
      GRENADE, SNARE_MINE, BLIGHT_BOMB, FROST_TRAP, MUD_BOMB, AVALANCHE_CRUSH, SHOVEL, HEAD_THROW, CLUSTER_BOMB,
      INK_SNARE, HAMMER, NAPALM_STRIKE, HAMMER_THROW)) a(t & 0xFF) = true
    a
  }
}
