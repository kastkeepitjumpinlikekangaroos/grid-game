package com.gridgame.common.model

import com.gridgame.common.Constants

/**
 * How long a player waits between steps.
 *
 * One rule, shared by the keyboard and controller handlers, the bots and the server's speed
 * check, so a character's speed can't mean one thing to the client that moves them and another
 * to the server that checks the move. The two input handlers each carried their own copy of it.
 *
 * A character's `moveSpeed` (CharacterDef) multiplies the base rate of 20 cells a second, so a
 * speed of 1.2 steps every 42ms instead of 50. Everything else is a factor on that interval:
 * charging drags it out, a phase or a speed boost shortens it, a slow lengthens it by its own
 * multiplier — a Slow(_, 0.4f) really is 40% speed, where every slow used to be a flat half.
 */
object Movement {
  /** A character of speed 1.0 steps a cell every this many ms: 20 cells a second. */
  val BASE_STEP_MS: Int = Constants.MOVE_RATE_LIMIT_MS

  /** Phased (a phase shift or a dash): twice the pace. */
  private val PHASED_FACTOR = 0.5

  /** A speed boost: 40% quicker. */
  private val BOOST_FACTOR = 0.6

  /** A full charge drags a step out to ten times its length. */
  private val CHARGE_MAX_FACTOR = 9.0

  /** How slow a slow may make a player, whatever its multiplier says. */
  private val MIN_SLOW_MULTIPLIER = 0.05

  /** The interval this character steps at with nothing acting on them. */
  def baseStepIntervalMs(moveSpeed: Float): Double =
    BASE_STEP_MS / Math.max(0.1, moveSpeed.toDouble)

  /** The interval this character steps at while phased: the quickest they can walk. */
  def phasedStepIntervalMs(moveSpeed: Float): Double =
    baseStepIntervalMs(moveSpeed) * PHASED_FACTOR

  /** The furthest this character could walk in `ms`, at the quickest they can walk (phased): how far
    * the server's copy of a player can trail them while the steps between are on their way, which
    * every reach the server judges from that copy allows for (Constants.NETWORK_TOLERANCE_MS). */
  def lagCells(ms: Long, moveSpeed: Float): Int = Math.ceil(ms / phasedStepIntervalMs(moveSpeed)).toInt

  /**
   * The interval between steps for a character of `moveSpeed` in this state. Charging wins over
   * a phase, a phase over a boost, a boost over a slow — the order the input handlers have
   * always used.
   */
  def stepIntervalMs(moveSpeed: Float, charging: Boolean, chargeLevel: Int, phased: Boolean,
                     speedBoost: Boolean, slowed: Boolean, slowMultiplier: Float): Int = {
    val base = baseStepIntervalMs(moveSpeed)
    if (charging) {
      // Truncated, as it always was: at full charge a step takes ten times as long
      val charge = Math.max(0, Math.min(100, chargeLevel)) / 100.0
      return Math.max(1, (base * (1.0 + charge * CHARGE_MAX_FACTOR)).toInt)
    }
    val factor =
      if (phased) PHASED_FACTOR
      else if (speedBoost) BOOST_FACTOR
      else if (slowed) 1.0 / Math.max(MIN_SLOW_MULTIPLIER, Math.min(1.0, slowMultiplier.toDouble))
      else 1.0
    // Rounded rather than truncated: 1/0.4 is 2.4999999 in floating point, and a truncated
    // 124ms interval for a 125ms slow is the kind of difference that only shows up as a
    // failing test years later.
    Math.max(1, Math.round(base * factor).toInt)
  }

  /**
   * Where the wait for the next step counts from, after a step that fell due at `due` was taken
   * at `now`.
   *
   * A step is only ever taken on a frame (60 a second) or a bot's tick (10 a second), so it waits
   * for the first one after it falls due. Counting the next wait from that frame, as the input
   * handlers and the bots used to, rounds every interval up to whole frames: at 60 fps a melee
   * character's 53ms step always waited for the fourth frame and walked at 67ms, a quarter slower
   * than a ranged character's 50ms rather than the few percent it is meant to be; a 50ms step lost
   * a whole frame whenever the third came a millisecond early; and a bot's 106ms step waited for
   * the second tick after its last, at half its pace. Counted from when the step fell due, each
   * keeps its own pace.
   *
   * A step taken `freshAfterMs` or more after it fell due is a fresh start (the keys were up, the
   * player was held, a frame hitched) and counts from `now`, so no steps are saved up. The input
   * handlers allow an interval: a frame, even at 30 fps, is never that late on a key held down.
   */
  def nextStepFrom(due: Long, now: Long, freshAfterMs: Long): Long =
    if (now - due < freshAfterMs) due else now

  /**
   * Does the step (dx, dy) go straight across the screen: along the world's anti-diagonal, a cell each
   * way with opposite signs? In the isometric view, whose cells are twice as wide as they are high,
   * such a step goes twice as far on the screen as one down it (forty units to twenty), and a step
   * along one of the world's axes, at a slant, a little further (twenty-two).
   */
  def acrossTheScreen(dx: Int, dy: Int): Boolean = dx != 0 && dy != 0 && dx != dy

  /**
   * How many of its intervals the step (dx, dy) takes: two straight across the screen, one any other
   * way, so that everyone walks at one pace on the screen whichever way they go. The keyboard's A or D
   * alone and a controller's stick held across take it so, and so does everything the MMO's servers walk:
   * its own bots (server/bots WorldBots), its mobs, its towns' people and its travellers (server/game
   * Mobs, Towns, Escorts), which once took every step at one interval and ran across the screen at twice
   * their pace (the town's people, rushing at a wanted player, at 2.3 times a player's). The server's speed
   * check allows a player a step an interval whichever way it goes.
   */
  def intervalsFor(dx: Int, dy: Int): Int = if (acrossTheScreen(dx, dy)) 2 else 1
}
