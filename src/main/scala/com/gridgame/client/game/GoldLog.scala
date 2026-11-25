package com.gridgame.client.game

/**
 * Every gain of gold as it is heard, in order, for the renderer to show rising from where it was
 * earned (render/hud/GoldPainter): how much, from what (GoldSource), where in the world, and when. A
 * ring the packet thread writes ([[add]]) and the render thread reads by number, each gain once,
 * nothing allocated on either side, as the hits are kept ([[HitLog]]).
 *
 * One writer and one reader. The count is written after the gain's slot, so a reader that sees gain
 * `n` counted sees all of it; one that falls more than [[GoldLog.Size]] behind finds the oldest gone
 * ([[oldest]]).
 */
final class GoldLog {
  import GoldLog._

  private val amounts = new Array[Int](Size)
  private val sources = new Array[Byte](Size)
  private val xs = new Array[Int](Size)
  private val ys = new Array[Int](Size)
  private val times = new Array[Long](Size)
  @volatile private var count: Long = 0L

  /** `amount` of gold was earned from `source` at (x, y), at `now`. */
  def add(amount: Int, source: Byte, x: Int, y: Int, now: Long): Unit = {
    val n = count
    val i = slot(n)
    amounts(i) = amount
    sources(i) = source
    xs(i) = x; ys(i) = y
    times(i) = now
    count = n + 1
  }

  /** How many gains have been heard: they are numbered from 0, and the next will be this. */
  def heard: Long = count

  /** The oldest gain still held. */
  def oldest: Long = Math.max(0L, count - Size)

  def amount(n: Long): Int = amounts(slot(n))
  def source(n: Long): Byte = sources(slot(n))
  def x(n: Long): Int = xs(slot(n))
  def y(n: Long): Int = ys(slot(n))
  def time(n: Long): Long = times(slot(n))
}

object GoldLog {
  /** How many gains the ring holds: a power of two, and far more than are heard between two frames. */
  val Size = 32

  @inline private def slot(n: Long): Int = (n & (Size - 1)).toInt
}
