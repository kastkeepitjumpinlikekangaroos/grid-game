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
 */
final case class Gate(name: String, to: String, toGate: String, padX: Int, padY: Int, padWidth: Int, padHeight: Int,
                      arriveX: Int, arriveY: Int, sky: String = null) {
  /** Whether (x, y) is on the pad. Allocates nothing. */
  def onPad(x: Int, y: Int): Boolean = x >= padX && x < padX + padWidth && y >= padY && y < padY + padHeight
}

object Gate {
  /** How far from a border its zone's wilds, and the light over them, begin to turn into the next
    * zone's: `BLEND` in scripts/generate_realm.py, which lays the ground. */
  val BlendCells: Int = 110
}
