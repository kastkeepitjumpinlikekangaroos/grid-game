package com.gridgame.common.model

/**
 * Somewhere a zone's chest of gold may stand (worlds/realm/<zone>.json, `chests`; design/mmo.md,
 * *The chest*): a cell out in the zone's wilds, far from every road, trail and camp, with open
 * ground round it for whatever guards the chest. The map says where the spots are; which of them
 * has the chest now is the zone's server's to say, and only to whoever is in sight of it.
 */
final case class ChestSpot(x: Int, y: Int) {
  /** How far (px, py) is from the spot, in cells. Allocates nothing. */
  def cellsFrom(px: Double, py: Double): Double = Math.hypot(px - x, py - y)
}

/** The rules of a zone's chest that both ends keep (design/mmo.md, *The chest*): the server holds a
  * player to them (server/game `Chests`), the client offers only what they allow (client/game `Gold`). */
object Chest {
  /** How near a chest a player stands to open it, in cells. */
  val OpenCells: Double = 3.0

  /** How much further off the server still takes it: where it has a player is a step or two behind
    * where their client has walked them (design/networking.md, *Bad networks*). */
  val OpenSlackCells: Double = 2.5

  /** What a chest holds: as much as a quest pays, or more. Drawn evenly between the two as it is put down. */
  val GoldLeast: Int = 500
  val GoldMost: Int = 1000

  /** How long a zone is without a chest after one is opened, before the next stands somewhere else. */
  val AwayMs: Long = 5 * 60 * 1000L

  /** A chest's guards live within this many cells of it: the disc of open ground a spot has. */
  val GuardCells: Int = 5

  /** ...but none of them on the chest, or beside it. */
  val GuardsClearCells: Int = 2

  /** How many guard a chest: as many of the zone's mob as one of its camps has, and one more. */
  def guards(toACamp: Int): Int = if (toACamp <= 0) 0 else toACamp + 1

  /** Is (px, py) near enough to a chest at (x, y) to open it, with `slack` cells to spare? */
  def inReach(x: Int, y: Int, px: Double, py: Double, slack: Double = 0.0): Boolean =
    Math.hypot(px - x, py - y) <= OpenCells + slack
}
