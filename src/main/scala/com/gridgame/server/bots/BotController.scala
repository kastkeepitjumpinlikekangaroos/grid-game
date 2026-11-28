package com.gridgame.server.bots

import com.gridgame.common.Constants
import com.gridgame.common.GameClock
import com.gridgame.common.model._
import com.gridgame.common.observability.Attrs
import com.gridgame.common.observability.Metrics
import com.gridgame.common.protocol._
import com.gridgame.server.game.{GameInstance, MatchBots}

import java.util.UUID
import java.util.concurrent.ConcurrentHashMap
import java.util.concurrent.Executors
import java.util.concurrent.ScheduledExecutorService
import java.util.concurrent.TimeUnit
import scala.jdk.CollectionConverters._

object BotController {
  /** How often a started match's bots are run (start). A test's clockwork runs them as often
    * (MatchClockwork in the tests' SimKit). */
  private[server] val TickIntervalMs: Long = 100L

  /** How often, between those, a started match's bots take the steps that have fallen due
    * (stepTick): a step goes out within this of when it falls due, not at the next tick. */
  private[server] val StepIntervalMs: Long = 10L
}

/**
 * The bots of one match, on a tick of their own (every 100ms): each picks a target, steps, uses
 * items and fights as the character it is playing, through the same match a player's client talks
 * to. Its parts, a file each: BotTargeting, BotNavigation (and BotPaths, the searches it steps by),
 * BotItems, BotCombat. Practice bots only wander.
 *
 * A bot steps when its step falls due (stepTick, every StepIntervalMs between the ticks), toward the
 * target the last tick picked. Taken only on the ticks, as they were until 2026-11-12, a step that
 * fell due just after one waited for the next: a bot's 104 or 106ms step (a melee character's, a
 * skirmisher's) came 100ms after the last and every so often 200ms, a slowed one's 100 and 200 by
 * turns, and every client drew the bot stopping dead and catching up. Measured in a match against
 * five bots, a fifth of their steps came 200ms after the one before; now one in forty (a bot that
 * stopped to shoot, or turned), and the frames a walking bot was drawn standing still went from 5.8%
 * to 1-2%.
 */
class BotController(private[bots] val instance: GameInstance, isPractice: Boolean = false)
    extends MatchBots with BotTargeting with BotNavigation with BotPaths with BotItems with BotCombat {
  private val botIds = new java.util.concurrent.CopyOnWriteArrayList[UUID]()
  private[bots] val lastShotTime = new ConcurrentHashMap[UUID, Long]()
  private[bots] val lastQAbilityTime = new ConcurrentHashMap[UUID, Long]()
  private[bots] val lastEAbilityTime = new ConcurrentHashMap[UUID, Long]()
  // When each bot last pressed R (BotCombat.tryResetCooldowns); its first minute runs from the match's start
  private[bots] val lastCooldownReset = new ConcurrentHashMap[UUID, Long]()
  private val lastMoveTime = new ConcurrentHashMap[UUID, Long]()
  private[bots] val botShootCooldown = new ConcurrentHashMap[UUID, Long]()
  private[bots] val currentTarget = new ConcurrentHashMap[UUID, UUID]()
  private[bots] val targetSwitchTime = new ConcurrentHashMap[UUID, Long]()
  private[bots] val strafeDirection = new ConcurrentHashMap[UUID, Int]() // 1 = clockwise, -1 = counter
  // Bots whose raised barrier the clients have been told about, so its end can be announced too
  private[bots] val barrierShown = ConcurrentHashMap.newKeySet[UUID]()
  // How far each bot's target was on the tick before, so a trap is laid for someone coming in
  private[bots] val lastTargetDist = new ConcurrentHashMap[UUID, java.lang.Float]()
  // The way each bot is following round whatever is between it and its target (BotNavigation)
  private[bots] val routes = new ConcurrentHashMap[UUID, BotRoute]()
  private var executor: ScheduledExecutorService = _

  private val TICK_INTERVAL_MS = BotController.TickIntervalMs
  // Bots take a step every other one a player of the same character would (Movement), so their
  // 100ms at speed 1.0 is the player's 50ms doubled, and a melee bot's 106ms its 53ms.
  private val BOT_MOVE_INTERVAL_MS = 100L
  private[bots] val SHOOT_COOLDOWN_MIN_MS = 700L
  private[bots] val SHOOT_COOLDOWN_MAX_MS = 1100L
  // A simulation's settings, not the game's (scripts/balance; design/characters.md, *What bots
  // can't tell*): the wait between a bot's primaries, as short and as long as it gets, and whether
  // a melee bot swings at everyone its swing will strike ahead of it, as a player does, where the
  // game's bots swing only at someone within the range the swing flies. Set on a match's bots once
  // they are seated; nothing in the game sets either.
  private[server] var shootCooldownMs: (Long, Long) = (SHOOT_COOLDOWN_MIN_MS, SHOOT_COOLDOWN_MAX_MS)
  private[server] var swingsAtFullReach: Boolean = false
  private[bots] val TARGET_HYSTERESIS_MS = 2000L // stick to a target for at least 2s
  private[bots] val AIM_INACCURACY_RAD = 0.12f // ~7 degrees max aim wobble
  // A trap is laid for a target no further off than this, and only while they are closing in
  private[bots] val TRAP_TARGET_CELLS = 8f
  // A barrier goes up against a shot coming at the bot from this close
  private[bots] val INCOMING_SHOT_CELLS = 6f
  // ...that would pass within this of it
  private[bots] val INCOMING_SHOT_MISS_CELLS = 2f
  // A ranged bot gets away (a blink, a dash, a haste, as a phase) from a target this close
  private[bots] val GET_AWAY_CELLS = 5f
  // ...and a getaway that would carry it less far than this isn't worth its cooldown
  private[bots] val GET_AWAY_MIN_CELLS = 3
  // A fighter hastes after a target no further off than this
  private[bots] val HASTE_CHASE_CELLS = 16f
  // R is pressed only with at least this long still to go on each ability: the reset is worth a minute
  private[bots] val RESET_MIN_LEFT_MS = 3000L

  // 8 cardinal + diagonal directions for obstacle avoidance
  private[bots] val ALL_DIRS = Array(
    (1, 0), (-1, 0), (0, 1), (0, -1),
    (1, 1), (1, -1), (-1, 1), (-1, -1)
  )

  def addBotId(id: UUID): Unit = {
    botIds.add(id)
    lastShotTime.put(id, 0L)
    lastQAbilityTime.put(id, 0L)
    lastEAbilityTime.put(id, 0L)
    // When its last step fell due, staggered so bots don't all step on the same ticks
    lastMoveTime.put(id, GameClock.now() - scala.util.Random.nextInt(BOT_MOVE_INTERVAL_MS.toInt))
    lastTargetDist.put(id, java.lang.Float.valueOf(Float.MaxValue))
    botShootCooldown.put(id, SHOOT_COOLDOWN_MIN_MS + scala.util.Random.nextLong(SHOOT_COOLDOWN_MAX_MS - SHOOT_COOLDOWN_MIN_MS))
    strafeDirection.put(id, if (scala.util.Random.nextBoolean()) 1 else -1)
    routes.put(id, new BotRoute)
  }

  /** A bot gone from the match (one of the world's own leaving it: WorldBots): nothing of it kept. */
  private[bots] def removeBotId(id: UUID): Unit = {
    botIds.remove(id)
    lastShotTime.remove(id)
    lastQAbilityTime.remove(id)
    lastEAbilityTime.remove(id)
    lastCooldownReset.remove(id)
    lastMoveTime.remove(id)
    botShootCooldown.remove(id)
    currentTarget.remove(id)
    targetSwitchTime.remove(id)
    strafeDirection.remove(id)
    barrierShown.remove(id)
    lastTargetDist.remove(id)
    routes.remove(id)
    lastSaid.remove(id)
  }

  // Async gauge for active bots
  private val botsActiveGauge = com.gridgame.common.observability.Telemetry.meter("com.gridgame.bots")
    .gaugeBuilder("gridgame.bots.active")
    .setDescription("Bots active in this instance")
    .setUnit("{bot}")
    .ofLongs()
    .buildWithCallback { obs =>
      obs.record(botIds.size().toLong, io.opentelemetry.api.common.Attributes.empty())
    }

  private val botTickAttrs = Attrs.tickPhase("bot")

  def start(): Unit = {
    executor = Executors.newSingleThreadScheduledExecutor()
    executor.scheduleAtFixedRate(
      new Runnable { def run(): Unit = tick() },
      TICK_INTERVAL_MS,
      TICK_INTERVAL_MS,
      TimeUnit.MILLISECONDS
    )
    // The steps that fall due between the ticks, on the same thread as the ticks
    executor.scheduleAtFixedRate(
      new Runnable { def run(): Unit = stepTick() },
      BotController.StepIntervalMs,
      BotController.StepIntervalMs,
      TimeUnit.MILLISECONDS
    )
    println(s"BotController: Started with ${botIds.size()} bots")
  }

  override def stop(): Unit = {
    if (executor != null) {
      executor.shutdown()
      executor.shutdownNow()
      // A tick under way finishes first: it reads the tables and the scratch arrays let go below
      try executor.awaitTermination(1, TimeUnit.SECONDS)
      catch { case _: InterruptedException => Thread.currentThread().interrupt() }
    }
    // Unregister the gauge callback and drop per-bot tables; otherwise the gauge keeps
    // reporting the final bot count after the match ends, and across matches the
    // callbacks accumulate. The lobby keeps its last match until the next, so the search
    // arrays (BotPaths) go too.
    try botsActiveGauge.close() catch { case _: Throwable => () }
    botIds.clear()
    lastShotTime.clear()
    lastQAbilityTime.clear()
    lastEAbilityTime.clear()
    lastCooldownReset.clear()
    lastMoveTime.clear()
    botShootCooldown.clear()
    currentTarget.clear()
    targetSwitchTime.clear()
    strafeDirection.clear()
    barrierShown.clear()
    lastTargetDist.clear()
    routes.clear()
    releaseGrid()
    println("BotController: Stopped")
  }

  /** One pass over every bot. Runs every TICK_INTERVAL_MS once started; tests call it themselves. */
  private[server] def tick(): Unit = tick(GameClock.now())

  /** One pass on the caller's clock, which is what the bots step by: a test can walk them at
    * their pace a tick at a time without waiting for it. */
  private[server] def tick(now: Long): Unit = {
    val tickStart = System.nanoTime()
    try {
      if (!instance.isRunning || instance.world == null) return

      // Where everyone stands, once a tick (each bot's step keeps it up to date after)
      gridFor(instance.world)
      markStanding()

      tickNow = now
      botIds.asScala.foreach { botId =>
        val bot = instance.registry.get(botId)
        if (bot != null && !bot.isDead) {
          bot.updateHeartbeat()
          if (!bot.isFrozen) {
            tickBot(bot, now)
          }
          // Said again now and then, as a player's client says where it is (POSITION_RESEND_MS): a
          // bot is told of only as it steps, and an update about one standing still, lost on the
          // way, left it somewhere else on that screen until it next moved
          if (now - lastSaid.getOrElse(botId, 0L) >= Constants.POSITION_RESEND_MS) broadcastBotPosition(bot)
        }
      }
    } catch {
      // An Error too: one escaping the periodic task cancels it, and the bots stood still
      case e: Throwable =>
        System.err.println(s"BotController: Error in tick: $e")
        instance.journal.note(s"error in the bots' tick: ${com.gridgame.server.game.MatchJournal.describe(e)}")
    } finally {
      Metrics.tickDuration.record((System.nanoTime() - tickStart) / 1e6, botTickAttrs)
    }
  }

  /** The steps that have fallen due since the last pass. Runs every StepIntervalMs once started;
    * tests call it themselves. */
  private[server] def stepTick(): Unit = stepTick(GameClock.now())

  /** Each bot's step taken as it falls due rather than at the next tick, toward the target the last
    * tick picked (or a wander with none). Nothing else a tick does: the targets, items, casts and
    * shots stay the tick's. */
  private[server] def stepTick(now: Long): Unit = {
    if (isPractice) return
    try {
      if (!instance.isRunning || instance.world == null) return
      var looked = false
      botIds.asScala.foreach { botId =>
        val bot = instance.registry.get(botId)
        if (bot != null && !bot.isDead && !bot.isFrozen && !bot.isRooted &&
            now - lastMoveTime.getOrDefault(botId, 0L) >= moveIntervalOf(bot)) {
          // Where everyone stands now, as a tick looks first, once for all the bots stepping
          if (!looked) {
            gridFor(instance.world)
            markStanding()
            tickNow = now
            looked = true
          }
          takeDueSteps(bot, targetOf(bot), now)
        }
      }
    } catch {
      case e: Throwable =>
        System.err.println(s"BotController: Error in a step: $e")
        instance.journal.note(s"error in the bots' steps: ${com.gridgame.server.game.MatchJournal.describe(e)}")
    }
  }

  /** The target the last tick picked for `bot`, while it is still one; null for none. */
  private def targetOf(bot: Player): Player = {
    val id = currentTarget.get(bot.getId)
    if (id == null) null
    else {
      val p = instance.registry.get(id)
      if (p != null && !p.isDead && !instance.isTeammate(bot.getId, p.getId)) p else null
    }
  }

  /** Twice a player's interval for the same character and state. Bots never charge; a phase
    * doubles their pace as it does a player's, which is what makes a melee bot's phase a way in. */
  private def moveIntervalOf(bot: Player): Long =
    2L * Movement.stepIntervalMs(
      CharacterDef.get(bot.getCharacterId).moveSpeed,
      charging = false, chargeLevel = 0, phased = bot.isPhased,
      speedBoost = bot.hasSpeedBoost, slowed = bot.isSlowed, slowMultiplier = bot.getSlowMultiplier)

  /** The steps of `bot`'s that have fallen due by `now`, toward `target`. Counted from when the last
    * fell due rather than from this pass: counted from the tick, as it was, a 104ms or 106ms step
    * waited for the second tick after the last and walked at half its pace. Up to two at once, for
    * the steps a speed boost brings under the tick's 100ms. */
  private def takeDueSteps(bot: Player, target: Player, now: Long): Unit = {
    val moveInterval = moveIntervalOf(bot)
    var due = lastMoveTime.getOrDefault(bot.getId, 0L)
    var steps = 0
    while (steps < 2 && now - due >= moveInterval) {
      stepBot(bot, target)
      due = Movement.nextStepFrom(due + moveInterval, now, TICK_INTERVAL_MS)
      steps += 1
    }
    lastMoveTime.put(bot.getId, due)
  }

  private def tickBot(bot: Player, now: Long): Unit = {
    if (isPractice) {
      // Passive practice bots: wander randomly ~15% of ticks, no shooting/abilities
      if (scala.util.Random.nextFloat() < 0.15f) {
        moveRandom(bot)
      }
      return
    }

    val target = pickTarget(bot, now)

    tryPickupItems(bot)
    tryUseItems(bot, target)

    // A barrier faces the target every tick it is up, and its end is announced when it runs out
    if (bot.hasBarrier) {
      if (target != null) faceBarrier(bot, target)
    } else if (barrierShown.remove(bot.getId)) {
      broadcastBotPosition(bot)
    }

    val posBefore = bot.getPosition
    // Any step due by now (between the ticks stepTick takes them as they fall due)
    if (!bot.isRooted) takeDueSteps(bot, target, now)
    // A step tells the clients where the barrier faces. Standing still it has to be said anyway:
    // so they see it turn, and because their copy of it lapses when updates stop coming
    if (bot.hasBarrier && (bot.getPosition eq posBefore)) broadcastBotPosition(bot)

    // A bot holds its fire through a free-for-all's opening ceasefire as a player does
    // (MatchOpening): it walks and it looks for a target, and it shoots at nothing.
    if (target != null && !instance.attacksLocked) {
      tryUseAbilities(bot, target)
      tryShoot(bot, target, now)
    }
  }

  /** One step: after the target, or a wander with nobody to chase. */
  private def stepBot(bot: Player, target: Player): Unit = {
    // The cell the target stands on: a trap under them is no reason to break off the chase
    if (target != null) {
      val tp = target.getPosition
      chaseX = tp.getX; chaseY = tp.getY
    } else {
      chaseX = Int.MinValue; chaseY = Int.MinValue
    }
    // Behind a barrier, a bot closes in whatever its range: that is what the barrier is for
    if (target != null && bot.hasBarrier) {
      moveToward(bot, target)
    } else if (target != null) {
      moveSmart(bot, target)
    } else {
      wander(bot)
    }
  }

  // --- Target selection with hysteresis ---

  // --- Range-based movement ---

  // --- Item pickup and usage ---

  // --- Targeting ---

  // --- Collision checks ---

  // The cell the bot currently being moved is chasing. A trap under the target is not a reason to
  // stand off — the whole point of one laid there is that the target is standing on it.
  private[bots] var chaseX = Int.MinValue
  private[bots] var chaseY = Int.MinValue
  // This tick's clock, so the hundreds of cells a BFS looks at don't each read it
  private[bots] var tickNow = 0L

  // --- Barriers ---

  // --- Abilities ---

  // --- Shooting ---

  // --- Broadcasting ---

  // When each bot's state was last broadcast, on the tick's clock; the bots' tick is one thread's
  private val lastSaid = scala.collection.mutable.Map[java.util.UUID, Long]()

  private[bots] def broadcastBotPosition(bot: Player): Unit = {
    instance.broadcastToInstance(instance.stateUpdate(bot))
    lastSaid(bot.getId) = tickNow
  }
}
