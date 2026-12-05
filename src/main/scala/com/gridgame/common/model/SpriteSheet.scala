package com.gridgame.common.model

/**
 * How a character's sprite sheet is laid out (scripts/sprite_base.py writes it, and has the same
 * numbers: scripts/SPRITES.md, *Poses*): a row a facing (Direction.id: down, up, left, right) and
 * eight columns across, each something the character is seen doing.
 *
 * {{{
 *   0  standing: the portrait every menu cuts, and where standing idle begins
 *   1  a stride          2  the legs passing          3  the other stride
 *   4  breathing in      5  the breath's peak
 *   6  ready: drawn back to strike (held while a shot is charged; what a strike falls back through)
 *   7  the strike itself
 * }}}
 *
 * Standing is played as [[Idle]] round and round, a walk as [[Walk]], and an attack as [[Strike]]
 * the moment it is thrown and then [[Ready]] as it recovers (client/render/CLAUDE.md, *A player
 * is never still*).
 */
object SpriteSheet {
  /** A frame is this many pixels square (Constants.SPRITE_SIZE_PX). */
  final val FramePx = 128
  final val Columns = 8
  final val Rows = 4
  final val WidthPx = FramePx * Columns   // 1024
  final val HeightPx = FramePx * Rows     // 512

  final val Stand = 0
  final val Ready = 6
  final val Strike = 7
  private val idle = Array(0, 4, 5, 4)
  private val walk = Array(1, 2, 3, 2)

  /** The column of standing idle's `step` (any number: it comes round every four). */
  def idleColumn(step: Int): Int = idle(step & 3)

  /** The column of a walk's `step` (any number: it comes round every four). */
  def walkColumn(step: Int): Int = walk(step & 3)

  /**
   * Which way a figure faces on the screen for a step of (dx, dy) cells of the world, which lies
   * as a diamond: +x runs down the screen to the right and +y down it to the left, so a step up
   * the screen is (-1, -1) and one to the right (1, -1). Straight up or down shows the back or the
   * front, straight across a profile; on a diagonal of the screen the figure keeps whichever of
   * the two it already had, and takes the profile if it had neither. Not Direction.fromMovement,
   * which is the world's own axes and what the game's rules go by.
   */
  def facing(dx: Int, dy: Int, was: Direction): Direction = {
    val sx = dx - dy
    val sy = dx + dy
    if (sx == 0 && sy == 0) return was
    val across = if (sx > 0) Direction.Right else Direction.Left
    val along = if (sy > 0) Direction.Down else Direction.Up
    if (sy == 0) across
    else if (sx == 0) along
    else if (was == across || was == along) was
    else across
  }

  /** Which way a figure faces on the screen to aim along (dx, dy) of the world: whichever of
    * across and up or down the aim is nearer on the screen, where a cell is twice as wide as tall. */
  def facingAim(dx: Float, dy: Float): Direction = {
    val sx = (dx - dy) * 2f
    val sy = dx + dy
    if (Math.abs(sx) >= Math.abs(sy)) { if (sx >= 0f) Direction.Right else Direction.Left }
    else if (sy > 0f) Direction.Down else Direction.Up
  }
}
