package com.gridgame.common.model

/**
 * A way out of a zone of the MMO's world into the next (worlds/realm/<zone>.json; design/mmo.md, *The
 * world*): where a road crosses the border between two zones, through a gatehouse. Its pad is the
 * zone's half of the way through, a rectangle of open ground lying against the edge of the zone's own
 * ground (its map goes on past it, the apron it shows of the zone across: [[WorldData.play]]), and its
 * pair's pad meets it across the line: stepping onto it from inside is the crossing, into the zone
 * `to` by its gate `toGate` (plans/mmo-scale-3-regions.md, phase 3: not played yet). Someone
 * arriving through this gate stands at (arriveX, arriveY), on the road a few cells in from the
 * border, clear of every pad: nobody arrives and crosses back by standing still. Nothing in it is a
 * rule of movement or combat yet: a pad is ground as its tile is.
 *
 * `sky` is the background of the zone across (null in a map that doesn't say). A zone's wilds turn
 * into the next zone's as they near the border between them, patches of its ground growing until
 * the two are half and half at the line (scripts/generate_realm.py, `BLEND`), and the light turns
 * with them: [[WorldData.skyShare]], [[Gate.BlendCells]].
 *
 * A `door` is a gate that is a building's door (design/mmo.md, *Buildings*): in a town, the step before
 * a marked building's door, leading into its inside (a zone of its own, WorldRegistry.MmoInteriors); in
 * that inside, the doorway back out to the town. It is crossed as any gate is, by the same rules, but
 * its pad lies wherever the door is, against no border, and no light turns toward what is across it
 * (its `sky` is null, and [[WorldData.skyShare]] has nothing to say of it).
 */
final case class Gate(name: String, to: String, toGate: String, padX: Int, padY: Int, padWidth: Int, padHeight: Int,
                      arriveX: Int, arriveY: Int, sky: String = null, door: Boolean = false) {
  /** Whether (x, y) is on the pad. Allocates nothing. */
  def onPad(x: Int, y: Int): Boolean = x >= padX && x < padX + padWidth && y >= padY && y < padY + padHeight

  /** How many cells (x, y) is from the nearest cell of the pad, along whichever axis is further: 0 on it,
    * 1 beside it or diagonally off a corner. Allocates nothing. */
  def cellsFromPad(x: Int, y: Int): Int = {
    val dx = if (x < padX) padX - x else if (x >= padX + padWidth) x - (padX + padWidth - 1) else 0
    val dy = if (y < padY) padY - y else if (y >= padY + padHeight) y - (padY + padHeight - 1) else 0
    Math.max(dx, dy)
  }
}

object Gate {
  /** How far from a border its zone's wilds, and the light over them, begin to turn into the next
    * zone's: `BLEND` in scripts/generate_realm.py, which lays the ground (110 cells while a zone's block
    * was 720 across; 220, the scale's square root as far again, since the world was made four times as
    * wide, 2026-12-11). */
  val BlendCells: Int = 220
}
