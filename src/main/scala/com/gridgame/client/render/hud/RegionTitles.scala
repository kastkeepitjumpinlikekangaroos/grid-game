package com.gridgame.client.render
package hud

import com.gridgame.common.model.{Region, WorldData}

/**
 * What the MMO's HUD says of where we are, frame by frame (design/mmo.md, *How it looks*;
 * RegionPainter draws it): the region the pill names (`shown`, null for the wilds), and the region
 * whose name is lettered big as it is walked into (`title`) and when it went up (`titleAt`), for
 * `ShowMs`.
 *
 * - A region walked into is announced, but not one left and come back to within `QuietMs`: a border
 *   walked along would announce it at every step.
 * - Nothing is said before the server has placed us: where we are drawn until then is a stand-in (a
 *   spawn point of the new world).
 * - A new world takes down whatever was lettered in the last. Come into it through a gate, its region
 *   counts as announced as we arrive (a zone has its region and no other): the zone's name, lettered
 *   over the frame as we crossed, was its announcement.
 *
 * Until 2026-11-23 the painter kept the region it had last announced and the title it had last
 * lettered apart, and a gate set only the first: what went up as we arrived in the next zone was
 * whatever region had last been walked into, a zone or more behind (the Citadel's name under the
 * Wildwood's as we came into it, and again coming on into the Archipelago). `RegionTitlesTest`.
 */
private[render] final class RegionTitles {
  import RegionTitles._

  private var world: WorldData = _
  // The last region announced, or counted as announced, and when
  private var announced: Region = _
  private var announcedAt = 0L

  /** The region we are in, as the pill names it: null for the wilds (or before the server places us). */
  var shown: Region = _
  /** The region lettered big, and when it went up: null while none has in this world. */
  var title: Region = _
  var titleAt = 0L

  /** This frame: the world (`throughGate`: it is the next zone of a crossing, client.zoneChange), the
    * region we are drawn in, whether the server has placed us, the time. True if the world is new. */
  def frame(w: WorldData, region: Region, placed: Boolean, throughGate: Boolean, nowMs: Long): Boolean = {
    val fresh = w ne world
    if (fresh) {
      world = w
      shown = null
      title = null
      titleAt = 0L
      announced = if (throughGate && w.regions.nonEmpty) w.regions.head else null
      announcedAt = nowMs
    }
    if (placed && (region ne shown)) {
      shown = region
      if (region != null && ((region ne announced) || nowMs - announcedAt > QuietMs)) {
        announced = region; announcedAt = nowMs
        title = region; titleAt = nowMs
      }
    }
    fresh
  }

  /** The region whose name is lettered at `nowMs`, or null. */
  def lettered(nowMs: Long): Region =
    if (title != null && nowMs >= titleAt && nowMs - titleAt <= ShowMs) title else null
}

private[render] object RegionTitles {
  /** How long a region's name is up as it is walked into. */
  val ShowMs = 2600L
  /** A region left and come back to within this isn't announced again. */
  val QuietMs = 20000L
}
