package com.gridgame.common.model

import com.gridgame.common.Constants

/**
 * What a player of a world too big to tell everyone everything (the MMO's: design/mmo.md, *Told
 * only what is near*) is told of: the world is cut into sight cells, and a player is told what
 * happens in the cells within [[Reach]] of the one the server has them in. Both ends keep to this:
 * the server sends by it (server/game `Nearby`), and the client forgets by it what its cell no
 * longer reaches, so the two agree on what the client knows without a word about each thing.
 *
 * The cells lie along the screen's axes, not the map's. The view is isometric: screen x runs along
 * `x - y` and screen y along `x + y`, so what a window shows is a rectangle in those two, and a
 * diamond on the map. Cells square to the map would have to cover that diamond's corners, half
 * again as much ground as anyone sees, and every packet about it.
 *
 * A cell is an Int, both its coordinates in it (which may be negative: `x - y` is).
 */
object Sight {
  /** How many units of `x - y` (or of `x + y`) a cell is across. */
  val CellSize = 9
  /** How many cells each way from their own a player is told of. */
  val Reach = 6
  /** How far past the edge of their cell a player is before the server has them in the next: one
    * walking up and down a cell's edge isn't sent a strip of the world at every turn. */
  val Hold = 2

  /**
   * How far apart two players can be, along either of the screen's axes, and each still be told
   * everything about the other wherever in their cells they stand: `Reach` cells, less what the
   * hold lets one be outside theirs.
   */
  val Certain: Int = Reach * CellSize - Hold

  /**
   * How far apart two can be, along either of the screen's axes, and one still be told of the other:
   * someone at the far edge of the last cell a player is told of, the player held as far out of their
   * own as the hold lets them be. On the map that is no further than this either (the two axes are
   * `x - y` and `x + y`): whoever is further from everyone than this is told to nobody.
   */
  val Farthest: Int = (Reach + 1) * CellSize - 1 + Hold

  /** Nobody in a world. */
  val Nowhere: Int = Int.MinValue

  /** How often the server says everyone again to whoever is in sight of them: how they are, and
    * every other time who they are. Who and how someone is come with the tick's datagram, and one
    * lost is mended by the next saying. */
  val SayAgainMs = 2500
  /** How long a client hears nothing of a player before it takes them to be out of sight: two
    * sayings lost, and a second. Their going is said in a datagram too. */
  val SilentMs: Int = 2 * SayAgainMs + 1000

  private def along(x: Int, y: Int): Int = x - y
  private def down(x: Int, y: Int): Int = x + y

  private def pack(a: Int, d: Int): Int = (a << 16) | (d & 0xFFFF)
  /** A cell's place along the screen (`x - y`, in cells). */
  def alongOf(cell: Int): Int = cell >> 16
  /** A cell's place down the screen (`x + y`, in cells). */
  def downOf(cell: Int): Int = cell.toShort.toInt

  /** The cell with these two coordinates (as a packet carries one). */
  def cell(along: Int, down: Int): Int = pack(along, down)

  /** The cell (x, y) lies in. */
  def cellOf(x: Int, y: Int): Int =
    pack(Math.floorDiv(along(x, y), CellSize), Math.floorDiv(down(x, y), CellSize))

  /** Is what happens in cell `there` told to a player the server has in cell `here`? */
  def sees(here: Int, there: Int): Boolean =
    here != Nowhere && there != Nowhere &&
      Math.abs(alongOf(here) - alongOf(there)) <= Reach && Math.abs(downOf(here) - downOf(there)) <= Reach

  /**
   * The cell the server has a player in who stands at (x, y) and was in `cell`: the same one until
   * they are more than [[Hold]] past its edge, each way taken by itself.
   */
  def settle(cell: Int, x: Int, y: Int): Int = {
    if (cell == Nowhere) return cellOf(x, y)
    pack(settleOne(alongOf(cell), along(x, y)), settleOne(downOf(cell), down(x, y)))
  }

  private def settleOne(cell: Int, at: Int): Int = {
    val from = cell * CellSize
    if (at >= from - Hold && at <= from + CellSize - 1 + Hold) cell else Math.floorDiv(at, CellSize)
  }

  /**
   * How far in a window may show, in the window's units a unit of the world, for nothing it shows
   * to lie past what its player is certain to be told of: a window bigger than that is drawn
   * zoomed in until it fits (the renderer's, in the MMO's world only). [[Margin]] is kept clear
   * past the window's edge, for the figure of someone standing just off it.
   */
  def zoomToFit(windowWidth: Double, windowHeight: Double): Double = {
    val reach = (Certain - Margin).toDouble
    Math.max(windowWidth / (2 * reach * Constants.ISO_HALF_W), windowHeight / (2 * reach * Constants.ISO_HALF_H))
  }

  /** What is kept clear past a window's edge, along either axis: a figure is under five across. */
  val Margin = 6
}
