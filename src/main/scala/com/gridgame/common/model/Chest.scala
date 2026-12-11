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

  /** How much ground that can be walked on a zone has for each of its lands' chests before it has a chest in
    * each land at once: with less (every zone 720 cells across: 260,000 to 324,000 cells of it for five lands)
    * it has one chest, at any of its spots, as zones always had; a zone four times as wide (over four million
    * cells) has one a land. One chest in sixteen times the ground was a chest nobody found; five in today's
    * was a chest's guards wherever anyone went. */
  val GroundAChest: Int = 600000

  /** How many guard a chest: as many as a camp of their kind has, and one more. */
  def guards(toACamp: Int): Int = if (toACamp <= 0) 0 else toACamp + 1

  /**
   * The camp a chest at (x, y) takes its guards after: the nearest of the map's camps (the first of
   * two as near), or null with none. A zone's lands each have a mob of their own (design/mmo.md,
   * *Mobs*), and a chest is guarded by what lives where it stands: that camp's kind, one more of
   * them than it has. The maps' audit asks the same of the same camps (scripts/map_audit.py,
   * `chest_guard_camp`), which is how it knows there is room for them.
   */
  def guardedLike(camps: Iterable[Camp], x: Int, y: Int): Camp = {
    var best: Camp = null
    var bestD = Long.MaxValue
    val it = camps.iterator
    while (it.hasNext) {
      val c = it.next()
      val dx = (c.x - x).toLong
      val dy = (c.y - y).toLong
      val d = dx * dx + dy * dy
      if (d < bestD) { best = c; bestD = d }
    }
    best
  }

  /**
   * The land a spot at (x, y) lies in: the land of the map's camp nearest it (`Camp.area`), which is the
   * camp its chest's guards are like, so a land's chest is guarded by its land's mob. A zone has a chest
   * standing in each of its lands at once (the server's `Chests`), each at one of the land's own spots.
   * "" where the nearest camp says no land, or the map has no camps: all of such a map is one land.
   */
  def landOf(camps: Iterable[Camp], x: Int, y: Int): String = {
    val like = guardedLike(camps, x, y)
    if (like == null || like.area == null) "" else like.area
  }

  /** Is (px, py) near enough to a chest at (x, y) to open it, with `slack` cells to spare? */
  def inReach(x: Int, y: Int, px: Double, py: Double, slack: Double = 0.0): Boolean =
    Math.hypot(px - x, py - y) <= OpenCells + slack
}
