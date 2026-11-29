package com.gridgame.server.bots

import com.gridgame.common.Constants
import com.gridgame.common.GameClock
import com.gridgame.common.model._
import com.gridgame.common.observability.Attrs
import com.gridgame.common.observability.Metrics
import com.gridgame.common.protocol._
import java.util.UUID

/** A bot fighting: its primary at its target (with a little aim wobble), its Q and E when they fit —
  * a slam in reach, a closer from further off, a trap for someone coming in, a barrier against
  * shots it would stop — R to have both again once both are spent in a fight, and its barrier, once
  * up, faced at the target for its whole time while it goes on attacking through it. */
trait BotCombat { this: BotController =>
  /** Turn the bot's raised barrier to face the target. */
  private[bots] def faceBarrier(bot: Player, target: Player): Unit = {
    val bp = bot.getPosition
    val tp = target.getPosition
    val dx = tp.getX - bp.getX
    val dy = tp.getY - bp.getY
    if (dx != 0 || dy != 0) bot.setBarrierAngle(Math.atan2(dy, dx).toFloat)
  }

  /**
   * Would a shot of `pType` fired from (fromX, fromY) fly straight to (toX, toY) — nothing on the
   * way that stops a projectile, walked in the half-cell steps a projectile flies in and measured by
   * the cells it would be in? A type that passes through walls needs no clear line.
   */
  private[bots] def lineOfFire(fromX: Int, fromY: Int, toX: Int, toY: Int, pType: Byte): Boolean = {
    if (ProjectileDef.get(pType).passesThroughWalls) return true
    val world = instance.world
    val dx = (toX - fromX).toDouble
    val dy = (toY - fromY).toDouble
    val steps = Math.ceil(Math.sqrt(dx * dx + dy * dy) * 2).toInt
    var i = 1
    while (i < steps) {
      val t = i.toDouble / steps
      if (world.stopsProjectile(Math.floor(fromX + dx * t + 0.5).toInt, Math.floor(fromY + dy * t + 0.5).toInt)) return false
      i += 1
    }
    true
  }

  /** Can `shooter` hit the bot from where they stand with shots a barrier stops: someone who shoots
    * from further off than a blade (a skirmisher's boulders as well as a ranged character's shots),
    * in reach, with nothing solid between them? One whose shots fly through walls flies through a
    * barrier too, so it is no reason to raise one. */
  private def firesStoppableShotsAt(shooter: Player, bot: Player, dist: Float): Boolean = {
    val primary = CharacterDef.get(shooter.getCharacterId).primaryProjectileType
    val sp = shooter.getPosition
    val bp = bot.getPosition
    roleOf(shooter.getCharacterId) != CombatRole.Melee && !ProjectileDef.get(primary).passesThroughWalls &&
      dist <= getMaxRange(shooter.getCharacterId) && lineOfFire(sp.getX, sp.getY, bp.getX, bp.getY, primary)
  }

  /**
   * Is an enemy's shot on its way that a barrier raised facing (cos, sin) would stop: close by,
   * heading this way near enough to hit, with nothing solid in its way, and still out in front of
   * where the barrier would stand? One already inside that line would be past it, and one coming
   * from the side would go round it.
   */
  private def incomingShot(bot: Player, cos: Float, sin: Float): Boolean = {
    val bp = bot.getPosition
    val bx = bp.getX.toFloat
    val by = bp.getY.toFloat
    var found = false
    instance.projectileManager.forEachProjectile { p =>
      if (!found && !p.ownerId.equals(bot.getId) && !instance.isTeammate(bot.getId, p.ownerId) &&
          !ProjectileDef.get(p.projectileType).passesThroughWalls) {
        val rx = bx - p.getX
        val ry = by - p.getY
        val dist = Math.sqrt(rx * rx + ry * ry).toFloat
        val speed = Math.sqrt(p.dx * p.dx + p.dy * p.dy).toFloat
        if (dist <= INCOMING_SHOT_CELLS && speed > 0.01f) {
          val along = (rx * p.dx + ry * p.dy) / speed
          // Heading this way, and would pass close enough to hit...
          if (along > 0f && Math.abs(rx * p.dy - ry * p.dx) / speed <= INCOMING_SHOT_MISS_CELLS) {
            // ...into the front of the barrier, before anything else stops it
            val ex = p.getX + p.dx / speed * along
            val ey = p.getY + p.dy / speed * along
            if (Barrier.crossing(bx, by, cos, sin, p.getX, p.getY, ex, ey) >= 0f &&
                lineOfFire(Math.round(p.getX), Math.round(p.getY), bp.getX, bp.getY, p.projectileType)) found = true
          }
        }
      }
    }
    found
  }

  /**
   * Its Q and E at `target` where they fit, and R first when it is worth it: whether it pressed anything.
   * A lobby's bot presses all three in one tick if they fit. The MMO's own bots (WorldBots) press them as
   * a player's hands do: `oneAtATime` (R, or Q, or E, and the rest at a later call), at `aim` (where they
   * saw their target a moment ago, not where it stands this instant; null for where it stands), and, with
   * `seesShotsComing` false, raising a barrier only against someone who can shoot at them from where they
   * stand, never at the sight of a shot already on its way (a lobby's bot sees one six cells off and has
   * its barrier up within the tick, which no player's eyes and hands do).
   */
  private[bots] def tryUseAbilities(bot: Player, target: Player, oneAtATime: Boolean = false, aim: Position = null,
                                    seesShotsComing: Boolean = true): Boolean = {
    if (bot.isPhased) return false

    val charDef = CharacterDef.get(bot.getCharacterId)
    val targetPos = if (aim != null) aim else target.getPosition
    val dist = distanceBetween(bot.getPosition, targetPos)
    val now = GameClock.now()
    // Read and rolled forward once a tick, so both abilities see the same answer
    val closing = isClosing(bot.getId, dist)

    var pressed = tryResetCooldowns(bot, charDef, dist, now)
    if (pressed && oneAtATime) return true

    val lastQ = lastQAbilityTime.getOrDefault(bot.getId, 0L)
    if (now - lastQ >= charDef.qAbility.cooldownMs) {
      if (tryFireAbility(bot, target, targetPos, charDef.qAbility, dist, closing, seesShotsComing)) {
        lastQAbilityTime.put(bot.getId, now)
        pressed = true
        if (oneAtATime) return true
      }
    }

    val lastE = lastEAbilityTime.getOrDefault(bot.getId, 0L)
    if (now - lastE >= charDef.eAbility.cooldownMs) {
      if (tryFireAbility(bot, target, targetPos, charDef.eAbility, dist, closing, seesShotsComing)) {
        lastEAbilityTime.put(bot.getId, now)
        pressed = true
      }
    }
    pressed
  }

  /**
   * R, as a player has it (design/characters.md, *R resets the cooldowns*): once its own minute has
   * run (for the first, from the match's start: GameInstance.firstResetFrom), a bot with both
   * abilities spent, each with a few seconds still to go, and its target within reach of its
   * primary has both ready again, to use this tick if they fit. A death doesn't give it back.
   */
  private def tryResetCooldowns(bot: Player, charDef: CharacterDef, dist: Float, now: Long): Boolean = {
    if (dist > getMaxRange(bot.getCharacterId)) return false
    val id = bot.getId
    if (lastQAbilityTime.getOrDefault(id, 0L) + charDef.qAbility.cooldownMs - now < RESET_MIN_LEFT_MS) return false
    if (lastEAbilityTime.getOrDefault(id, 0L) + charDef.eAbility.cooldownMs - now < RESET_MIN_LEFT_MS) return false
    if (now - Math.max(instance.firstResetFrom, lastCooldownReset.getOrDefault(id, 0L)) < Constants.COOLDOWN_RESET_MS) return false
    lastCooldownReset.put(id, now)
    lastQAbilityTime.put(id, 0L)
    lastEAbilityTime.put(id, 0L)
    true
  }

  /** Is this bot's target nearer than it was, and does it stay noted for next time? */
  private def isClosing(botId: UUID, dist: Float): Boolean = {
    val before = lastTargetDist.put(botId, java.lang.Float.valueOf(dist))
    before != null && dist < before.floatValue()
  }

  private def tryFireAbility(bot: Player, target: Player, targetPos: Position, ability: AbilityDef, dist: Float,
                             closing: Boolean, seesShotsComing: Boolean): Boolean = {
    val botPos = bot.getPosition
    val dx = (targetPos.getX - botPos.getX).toFloat
    val dy = (targetPos.getY - botPos.getY).toFloat
    val len = Math.sqrt(dx * dx + dy * dy).toFloat

    val (ndx, ndy) = if (len < 0.01f) {
      val angle = scala.util.Random.nextFloat() * 2f * Math.PI.toFloat
      (Math.cos(angle).toFloat, Math.sin(angle).toFloat)
    } else {
      (dx / len, dy / len)
    }

    ability.castBehavior match {
      case StandardProjectile =>
        if (dist > ability.maxRange) return false
        val projectile = instance.projectileManager.spawnProjectile(
          bot.getId, botPos.getX, botPos.getY,
          ndx, ndy, bot.getColorRGB, 0, ability.projectileType
        )
        if (projectile != null) instance.broadcastProjectileSpawn(projectile)
        true

      case fan @ FanProjectile(count, _) =>
        if (dist > ability.maxRange) return false
        // One cast, as a player's fan is: it pushes whoever it reaches once
        val cast = new Cast(botPos.getX.toFloat, botPos.getY.toFloat)
        for (i <- 0 until count) {
          val theta = fan.angleOf(i)
          val cos = Math.cos(theta).toFloat
          val sin = Math.sin(theta).toFloat
          val rdx = ndx * cos - ndy * sin
          val rdy = ndx * sin + ndy * cos
          val projectile = instance.projectileManager.spawnProjectile(
            bot.getId, botPos.getX, botPos.getY,
            rdx, rdy, bot.getColorRGB, 0, ability.projectileType, cast
          )
          if (projectile != null) instance.broadcastProjectileSpawn(projectile)
        }
        true

      case PhaseShiftBuff(durationMs) =>
        // A ranged bot's phase gets it away from someone who has closed in. A melee or skirmisher
        // bot's is its way in: twice the pace and untouchable, toward a target out of its reach.
        val wayIn = roleOf(bot.getCharacterId) != CombatRole.Ranged
        if (wayIn && (dist <= getMaxRange(bot.getCharacterId) || dist > 14)) return false
        if (!wayIn && dist > 5) return false
        bot.setPhasedUntil(GameClock.now() + durationMs)
        broadcastBotPosition(bot)
        true

      case DashBuff(maxDistance, durationMs, _) =>
        // A root holds a bot where it is, as it holds a player against a step, a dash and a blink.
        // A fighter's dash is its way in, toward a target out of reach; a ranged bot's is a way
        // out, as its phase is, away from one who has closed in
        if (bot.isRooted) return false
        val away = roleOf(bot.getCharacterId) == CombatRole.Ranged
        if (away && dist > GET_AWAY_CELLS) return false
        if (!away && (dist < 3 || dist > maxDistance + 5)) return false
        val (hx, hy) = if (away) (-ndx, -ndy) else (ndx, ndy)
        val clampedDist = if (away) maxDistance.toFloat else Math.min(dist, maxDistance.toFloat)
        val world = instance.world
        var bestX = botPos.getX
        var bestY = botPos.getY
        for (step <- 1 to clampedDist.toInt) {
          val testX = Math.max(0, Math.min(world.width - 1, (botPos.getX + hx * step).toInt))
          val testY = Math.max(0, Math.min(world.height - 1, (botPos.getY + hy * step).toInt))
          if (world.isWalkable(testX, testY)) {
            bestX = testX
            bestY = testY
          }
        }
        if (away && Math.abs(bestX - botPos.getX) + Math.abs(bestY - botPos.getY) < GET_AWAY_MIN_CELLS) return false
        bot.setPosition(new Position(bestX, bestY))
        bot.setPhasedUntil(GameClock.now() + durationMs)
        broadcastBotPosition(bot)
        true

      case GroundSlam(radius) =>
        // A slam is cast with the target inside it. One that only speeds the bot up (a haste) has
        // nobody to catch: a ranged bot runs on it from someone who has closed in, and a fighter
        // runs a target down on it
        val slam = ProjectileDef.get(ability.projectileType)
        val wanted =
          if (!slam.onlyHastesCaster) dist <= radius
          else if (roleOf(bot.getCharacterId) == CombatRole.Ranged) dist <= GET_AWAY_CELLS
          else dist > getMaxRange(bot.getCharacterId) && dist <= HASTE_CHASE_CELLS
        if (!wanted) return false
        val projectile = instance.projectileManager.spawnProjectile(
          bot.getId, botPos.getX, botPos.getY,
          0.0f, 0.0f, bot.getColorRGB, 0, ability.projectileType
        )
        if (projectile != null) instance.broadcastProjectileSpawn(projectile)
        true

      case TeleportCast(maxDistance) =>
        // Toward a target out of reach for a fighter; for a ranged bot, away from one who has
        // closed in, as with a dash
        if (bot.isRooted) return false
        val away = roleOf(bot.getCharacterId) == CombatRole.Ranged
        if (away && dist > GET_AWAY_CELLS) return false
        if (!away && (dist < 4 || dist > maxDistance + 8)) return false
        // A player's blink, stopping before the first wall rather than coming out beyond it
        val landing =
          if (away) Teleport.blinkTarget(instance.world, botPos.getX, botPos.getY, -ndx, -ndy, maxDistance)
          else Teleport.blinkTarget(instance.world, botPos.getX, botPos.getY, ndx, ndy,
            Math.min(dist, maxDistance.toFloat).toInt)
        if (away && Math.abs(landing.getX - botPos.getX) + Math.abs(landing.getY - botPos.getY) < GET_AWAY_MIN_CELLS)
          return false
        bot.setPosition(landing)
        broadcastBotPosition(bot)
        true

      case TrapCast(trapType, maxRange) =>
        // Laid in the path of someone coming in: further off than this they will have wandered
        // away before it arms, and stepping away from it they will never meet it
        if (dist > TRAP_TARGET_CELLS || !closing) return false
        val botPos2 = bot.getPosition
        val cell = TrapPlacement.target(instance.world, botPos2.getX, botPos2.getY,
          targetPos.getX.toDouble, targetPos.getY.toDouble, maxRange,
          (x, y) => instance.barrierAcross(bot.getId, botPos2.getX.toFloat, botPos2.getY.toFloat, x.toFloat, y.toFloat))
        cell match {
          case Some(at) if instance.trapManager.trapAt(at.getX, at.getY) == null =>
            val placed = instance.trapManager.place(bot.getId, bot.getTeamId, at.getX, at.getY,
              trapType, GameClock.now())
            if (placed == null) false
            else {
              placed.removed.foreach(instance.broadcastTrap(_, TrapAction.REMOVE))
              instance.broadcastTrap(placed.trap, TrapAction.SPAWN)
              Metrics.trapsPlaced.add(1L, Attrs.trapType(trapType))
              true
            }
          case _ => false
        }

      case BarrierCast(durationMs) =>
        // Only against what it will stop: a target who can shoot the bot from where they stand
        // with shots that don't fly through walls, or such a shot coming at its front. It stays
        // up for its whole time while the bot goes on attacking, so in reach or not, it goes up.
        if (bot.hasBarrier) return false
        val facing = Math.atan2(ndy, ndx).toFloat
        val underFire = firesStoppableShotsAt(target, bot, dist) ||
          (seesShotsComing && incomingShot(bot, Math.cos(facing).toFloat, Math.sin(facing).toFloat))
        if (!underFire) return false
        bot.raiseBarrier(GameClock.now(), durationMs, facing)
        barrierShown.add(bot.getId)
        broadcastBotPosition(bot)
        true
    }
  }

  /** Its primary at `target` (at `aim`, where it saw them a moment ago, if given), if its wait since the
    * last is over and they are in its reach: whether it fired. */
  private[bots] def tryShoot(bot: Player, target: Player, now: Long, aim: Position = null): Boolean = {
    if (bot.isPhased) return false
    val targetPos = if (aim != null) aim else target.getPosition
    val dist = distanceBetween(bot.getPosition, targetPos)
    val maxRange: Float =
      if (swingsAtFullReach && roleOf(bot.getCharacterId) == CombatRole.Melee) {
        // All a swing strikes ahead of itself: as far as it flies, and its circle past that
        val swing = ProjectileDef.get(CharacterDef.get(bot.getCharacterId).primaryProjectileType)
        swing.maxRange + swing.hitRadius - swing.hitCentreBehind
      } else getMaxRange(bot.getCharacterId).toFloat
    if (dist > maxRange) return false

    val lastShot = lastShotTime.getOrDefault(bot.getId, 0L)
    val cooldown = botShootCooldown.getOrDefault(bot.getId, SHOOT_COOLDOWN_MIN_MS)
    if (now - lastShot < cooldown) return false

    lastShotTime.put(bot.getId, now)
    // Randomize next cooldown slightly
    botShootCooldown.put(bot.getId, shootCooldownMs._1 + scala.util.Random.nextLong(shootCooldownMs._2 - shootCooldownMs._1))

    val botPos = bot.getPosition
    val dx = (targetPos.getX - botPos.getX).toFloat
    val dy = (targetPos.getY - botPos.getY).toFloat
    val len = Math.sqrt(dx * dx + dy * dy).toFloat

    val (baseDx, baseDy) = if (len < 0.01f) {
      val angle = scala.util.Random.nextFloat() * 2f * Math.PI.toFloat
      (Math.cos(angle).toFloat, Math.sin(angle).toFloat)
    } else {
      (dx / len, dy / len)
    }

    // Add slight aim inaccuracy for more natural feel
    val aimOffset = (scala.util.Random.nextFloat() - 0.5f) * 2f * AIM_INACCURACY_RAD
    val cos = Math.cos(aimOffset).toFloat
    val sin = Math.sin(aimOffset).toFloat
    val ndx = baseDx * cos - baseDy * sin
    val ndy = baseDx * sin + baseDy * cos

    val charDef = CharacterDef.get(bot.getCharacterId)
    val projectile = instance.projectileManager.spawnProjectile(
      bot.getId,
      botPos.getX, botPos.getY,
      ndx, ndy,
      bot.getColorRGB,
      0,
      charDef.primaryProjectileType
    )
    if (projectile != null) instance.broadcastProjectileSpawn(projectile)
    true
  }
}
