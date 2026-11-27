package com.gridgame.client.render

/**
 * Which character's sheet sits in which slot of the character atlas (GLSpriteGenerator), which has
 * `cols` slots a row and grows by doubling its rows, from `initialRows` to `maxRows`. No GL: the
 * atlas's texture and its uploads are GLSpriteGenerator's, and this is what it asks where a sheet
 * goes.
 *
 *  - **A slot for one more** ([[take]]) is a free one; or, with none, one of an atlas twice as tall
 *    (`rows` is then more than it was, and every sheet the smaller atlas held is waiting to be moved
 *    into the bigger: [[awaitsMove]], until [[moved]] or [[drop]]); or, the atlas as tall as it gets,
 *    the slot of the character drawn longest ago ([[touch]]), if that is long enough: [[lastEvicted]]
 *    says whose it was.
 *  - **It doesn't grow again while it is still moving** what the last growth left to move: the atlas
 *    it grew from is still being drawn from, and there is one of those at a time. A character that
 *    finds no slot meanwhile asks again.
 */
final class SheetSlots(val cols: Int, initialRows: Int, val maxRows: Int, characters: Int) {
  private var _rows = 0
  private val owner = Array.fill[Int](cols * maxRows)(-1)
  private val slot = Array.fill[Int](characters)(-1)
  private val lastUsed = new Array[Long](characters)
  private val inOld = new Array[Boolean](characters)
  private var toMove = 0

  /** How many rows the atlas has: none until the first sheet is given a slot. */
  def rows: Int = _rows

  /** The slot character `id`'s sheet sits in, or -1. */
  def slotOf(id: Int): Int = slot(id)

  /** The character whose sheet sits in `s`, or -1. */
  def ownerOf(s: Int): Int = owner(s)

  /** Character `id` was drawn on `frame`. */
  def touch(id: Int, frame: Long): Unit = lastUsed(id) = frame

  /** Whether sheets of the smaller atlas are still waiting to be moved into the bigger. */
  def isMoving: Boolean = toMove > 0

  /** Whether `id`'s sheet is one of them. */
  def awaitsMove(id: Int): Boolean = inOld(id)

  /** Whoever the last [[take]] took a slot from, or -1 if it took nobody's. */
  var lastEvicted: Int = -1

  /**
   * A slot for character `id`, who has none, at `frame`; -1 if there is none to be had: every slot's
   * character was drawn within `evictAfter` frames, or the atlas could grow but is still moving.
   */
  def take(id: Int, frame: Long, evictAfter: Int): Int = {
    lastEvicted = -1
    if (_rows == 0) _rows = initialRows
    var s = free()
    if (s < 0 && _rows < maxRows) {
      if (isMoving) return -1
      // Twice as tall: every sheet it holds is to be moved into the bigger atlas
      var i = 0
      while (i < _rows * cols) {
        if (owner(i) >= 0) { inOld(owner(i)) = true; toMove += 1 }
        i += 1
      }
      _rows = Math.min(maxRows, _rows * 2)
      s = free()
    }
    if (s < 0) {
      // As tall as it gets: whoever was drawn longest ago, if that is long enough ago
      var i = 0
      while (i < _rows * cols) {
        val o = owner(i)
        if (frame - lastUsed(o) >= evictAfter && (s < 0 || lastUsed(o) < lastUsed(owner(s)))) s = i
        i += 1
      }
      if (s < 0) return -1
      lastEvicted = owner(s)
      drop(lastEvicted)
    }
    owner(s) = id
    slot(id) = s
    lastUsed(id) = frame
    s
  }

  private def free(): Int = {
    var i = 0
    while (i < _rows * cols) {
      if (owner(i) < 0) return i
      i += 1
    }
    -1
  }

  /** `id`'s sheet is in the bigger atlas now. Whether it was waiting to be. */
  def moved(id: Int): Boolean = {
    val was = inOld(id)
    if (was) { inOld(id) = false; toMove -= 1 }
    was
  }

  /** `id`'s sheet is out of the atlas: its slot is free, and it is no longer waited for. */
  def drop(id: Int): Unit = {
    val s = slot(id)
    if (s >= 0) { owner(s) = -1; slot(id) = -1 }
    moved(id)
  }

  /** Nothing in any slot, and no rows. */
  def clear(): Unit = {
    _rows = 0
    java.util.Arrays.fill(owner, -1)
    java.util.Arrays.fill(slot, -1)
    java.util.Arrays.fill(lastUsed, 0L)
    java.util.Arrays.fill(inOld, false)
    toMove = 0
    lastEvicted = -1
  }
}
