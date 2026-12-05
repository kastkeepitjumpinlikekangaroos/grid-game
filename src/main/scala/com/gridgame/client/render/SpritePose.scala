package com.gridgame.client.render

import com.gridgame.common.model.{Direction, SpriteSheet}

/**
 * Which of a sheet's poses someone is drawn in at a moment (SpriteSheet's columns), so that nobody
 * is ever still (CLAUDE.md, *A player is never still*): standing, they breathe, the sheet's idle
 * frames round and round, each in their own time; walking, they stride; charging a shot, they hold
 * the pose they strike from; and an attack is the strike the instant it is thrown, then that ready
 * pose as it recovers, in the facing it was aimed. All of it a function of the time, with nothing
 * kept from frame to frame. No GL: `SpritePoseTest`.
 */
object SpritePose {
  /** How long the strike's own frame is up, from the instant of the attack. */
  final val StrikeMs = 120L
  /** How long an attack is drawn in all: the strike, then the ready pose it falls back through. */
  final val AttackMs = 270L
  /** A frame of standing idle: four make a breath, a little over a second. */
  final val IdleStepMs = 300L
  /** A frame of the walk: four make two strides. */
  final val WalkStepMs = 85L
  /** How far a figure is thrown toward its aim at the instant it strikes, in world units. */
  final val LungeUnits = 3.2f

  /** Whether an attack made at `attackAt` is still being drawn at `now`. */
  def attacking(now: Long, attackAt: Long): Boolean = {
    val since = now - attackAt
    attackAt > 0L && since >= 0L && since < AttackMs
  }

  /**
   * The column of the sheet for someone at `now`: who last attacked at `attackAt` (0 for never),
   * is charging a shot or not, is walking or not, and whose own time is `seed` (any number: it
   * sets where in a breath they are, so a crowd doesn't breathe as one).
   */
  def column(now: Long, attackAt: Long, charging: Boolean, moving: Boolean, seed: Int): Int = {
    val since = now - attackAt
    if (attackAt > 0L && since >= 0L && since < StrikeMs) SpriteSheet.Strike
    else if (attackAt > 0L && since >= 0L && since < AttackMs) SpriteSheet.Ready
    else if (charging) SpriteSheet.Ready
    else if (moving) SpriteSheet.walkColumn((now / WalkStepMs).toInt)
    else SpriteSheet.idleColumn(((now + (seed & 0xFFF) * 7L) / IdleStepMs).toInt)
  }

  /** The walk's column at `now`, for something drawn walking whatever else it does (a dash's
    * after-images, a reflection). */
  def walking(now: Long): Int = SpriteSheet.walkColumn((now / WalkStepMs).toInt)

  /**
   * How far through its lunge a figure is at `now`, having struck at `attackAt`: 1 at the instant,
   * falling away to nothing by the end of the strike's frame, quickest at first.
   */
  def lunge(now: Long, attackAt: Long): Float = {
    val since = now - attackAt
    if (attackAt <= 0L || since < 0L || since >= StrikeMs) 0f
    else { val t = 1f - since.toFloat / StrikeMs; t * t }
  }

  /** The facing someone is drawn in: the way their attack was aimed while it is being drawn (if it
    * was aimed anywhere), and the way they last stepped or attacked otherwise. */
  def facing(now: Long, attackAt: Long, aimDx: Float, aimDy: Float, otherwise: Direction): Direction =
    if (attacking(now, attackAt) && (aimDx != 0f || aimDy != 0f)) SpriteSheet.facingAim(aimDx, aimDy)
    else otherwise
}
