package com.gridgame.server.game

import com.gridgame.common.model.Player

import scala.collection.mutable.ArrayBuffer

/**
 * The players a projectile can hit this tick — alive, not shielded, not phased — in a flat array
 * ([[hittable]]) and in a grid of 4-cell squares for finding those near a point. Rebuilt in place
 * once a tick; it belongs to the projectile tick's thread.
 *
 * **It keeps a square only while someone stands in it.** It used to keep one for every square anyone had
 * ever stood in, which a match's map and its few minutes never made much of; a zone of the MMO's world
 * doesn't end, and one four times as wide is half a million squares for its players, bots and mobs to
 * wander over (plans/mmo-bigger-world-1-maps.md). A square nobody is in after a rebuild is taken out of
 * the table and kept to be some other square ([[squares]]; PlayerGridTest).
 *
 * What a rebuild makes: a boxed key for each player's look in the table (a `java.util.HashMap` by a `Long`),
 * and a node of it for each square newly stood in. Measured 2026-12-11 with 3,000 wandering a zone 2,960
 * cells a side, a quarter of them stepping a tick: 0.19 ms and 79 KB a rebuild (it was 0.22 ms and 149 KB
 * keeping every square, which boxed each square's key twice more a tick); with 200, 12 us and 5 KB (13 and 10).
 */
private[game] final class PlayerGrid {
  /** Pre-filtered snapshot of alive, hittable players rebuilt once per tick.
   *  Uses a pre-allocated array to avoid per-tick allocation. */
  private var hittablePlayers: Array[Player] = new Array[Player](64)
  private var hittableCount: Int = 0
  /** Spatial grid for efficient nearby-player lookups during collision detection: a square of
   *  `gridCellSize` cells each way by its key, the players standing in it. */
  private val gridCellSize = 4
  private val gridCells = new java.util.HashMap[java.lang.Long, PlayerGrid.Square]()
  /** The squares someone stands in this tick, and (between rebuilds, empty) the ones of the tick before. */
  private var active = new ArrayBuffer[PlayerGrid.Square]()
  private var before = new ArrayBuffer[PlayerGrid.Square]()
  /** The squares nobody stands in any more, to be the next new one. */
  private val spare = new ArrayBuffer[PlayerGrid.Square]()

  // A key whose hash (a Long's: its two halves xor'd) differs from cell to cell. With cx in one
  // half and cy in the other it was cx ^ cy, the same for a whole diagonal of cells: nothing on a
  // match's map, but on a world's 240 squares a side the table's bins filled into trees
  private def gridKey(cx: Int, cy: Int): Long = cx * 46349L + cy

  /** The hittable players, in `hittable(0)` to `hittable(hittableSize - 1)`. */
  def hittable: Array[Player] = hittablePlayers
  def hittableSize: Int = hittableCount

  /** How many squares the grid holds: after a rebuild, the ones someone hittable stands in and no other. */
  def squares: Int = gridCells.size

  def rebuild(allPlayers: java.util.Collection[Player]): Unit = {
    // Empty the previous tick's squares without reallocating them: they stay in the table until it is
    // known which of them someone still stands in
    var i = 0
    while (i < active.length) {
      active(i).players.clear()
      i += 1
    }
    val was = active
    active = before
    before = was
    active.clear()

    // Also build the flat hittable array (reuse pre-allocated buffer)
    var count = 0
    val iter = allPlayers.iterator()
    while (iter.hasNext) {
      val player = iter.next()
      if (!player.isDead && !player.hasShield && !player.isPhased) {
        // Grow array if needed
        if (count >= hittablePlayers.length) {
          val newArr = new Array[Player](hittablePlayers.length * 2)
          System.arraycopy(hittablePlayers, 0, newArr, 0, count)
          hittablePlayers = newArr
        }
        hittablePlayers(count) = player
        count += 1
        val pos = player.getPosition
        val cx = pos.getX / gridCellSize
        val cy = pos.getY / gridCellSize
        val k: java.lang.Long = gridKey(cx, cy)
        var cell = gridCells.get(k)
        if (cell == null) {
          cell = if (spare.isEmpty) new PlayerGrid.Square else spare.remove(spare.length - 1)
          cell.key = k
          gridCells.put(k, cell)
        }
        if (cell.players.isEmpty) active += cell
        cell.players += player
      }
    }
    hittableCount = count
    // Forget the squares of the tick before that nobody stands in now
    i = 0
    while (i < was.length) {
      val cell = was(i)
      if (cell.players.isEmpty) {
        gridCells.remove(cell.key)
        spare += cell
      }
      i += 1
    }
    was.clear()
  }

  /** Iterate players in the 3x3 neighborhood of the given world position.
   *  Calls `fn` for each nearby player. No allocation per call. */
  @inline def forEachNearby(x: Float, y: Float)(fn: Player => Unit): Unit = {
    val cx = (x / gridCellSize).toInt
    val cy = (y / gridCellSize).toInt
    var dy = -1
    while (dy <= 1) {
      var dx = -1
      while (dx <= 1) {
        val square = gridCells.get(gridKey(cx + dx, cy + dy))
        if (square != null) {
          val cell = square.players
          var i = 0
          while (i < cell.length) {
            fn(cell(i))
            i += 1
          }
        }
        dx += 1
      }
      dy += 1
    }
  }

  /** Iterate players within a configurable radius using the spatial grid.
   *  Expands the grid cell search to cover the given radius. */
  def forEachNearbyPlayer(x: Float, y: Float, radius: Float)(fn: Player => Unit): Unit = {
    val cellRadius = (radius / gridCellSize).toInt + 1
    val cx = (x / gridCellSize).toInt
    val cy = (y / gridCellSize).toInt
    var dy = -cellRadius
    while (dy <= cellRadius) {
      var dx = -cellRadius
      while (dx <= cellRadius) {
        val square = gridCells.get(gridKey(cx + dx, cy + dy))
        if (square != null) {
          val cell = square.players
          var i = 0
          while (i < cell.length) {
            fn(cell(i))
            i += 1
          }
        }
        dx += 1
      }
      dy += 1
    }
  }

  def clear(): Unit = {
    gridCells.clear()
    active.clear()
    before.clear()
    spare.clear()
    hittableCount = 0
    java.util.Arrays.fill(hittablePlayers.asInstanceOf[Array[AnyRef]], null)
  }
}

private[game] object PlayerGrid {
  /** A square of the grid: the players standing in it, and the key it is in the table by (boxed once, as it
    * is put there, and used again to take it out). */
  private final class Square {
    var key: java.lang.Long = _
    val players = new ArrayBuffer[Player](4)
  }
}
