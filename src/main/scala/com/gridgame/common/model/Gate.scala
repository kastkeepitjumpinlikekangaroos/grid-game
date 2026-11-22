package com.gridgame.common.model

/**
 * A way out of a zone of the MMO's world into the next (worlds/realm/<zone>.json; design/mmo.md, *The
 * world*): where a road crosses the border between two zones, through a gatehouse. Its pad is the
 * zone's half of the way through, a rectangle of open ground lying against the map's edge, and its
 * pair's pad meets it across the line: stepping onto it from inside is the crossing, into the zone
 * `to` by its gate `toGate` (plans/mmo-scale-3-regions.md, phase 3: not played yet). Someone
 * arriving through this gate stands at (arriveX, arriveY), on the road a few cells in from the
 * border, clear of every pad: nobody arrives and crosses back by standing still. Nothing in it is a
 * rule of movement or combat yet: a pad is ground as its tile is.
 */
final case class Gate(name: String, to: String, toGate: String, padX: Int, padY: Int, padWidth: Int, padHeight: Int,
                      arriveX: Int, arriveY: Int) {
  /** Whether (x, y) is on the pad. Allocates nothing. */
  def onPad(x: Int, y: Int): Boolean = x >= padX && x < padX + padWidth && y >= padY && y < padY + padHeight
}
