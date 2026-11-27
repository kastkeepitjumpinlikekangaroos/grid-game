package com.gridgame.common.model

/**
 * Where mobs live in a zone of the MMO's world (worlds/realm/<zone>.json, `camps`; design/mmo.md,
 * *Mobs*): a disc of open ground round (x, y) out in the zone's wilds, `count` mobs of one kind in
 * it. `mob` is the kind as the map names it, a mob's [[CharacterId]] name ("Yeti":
 * [[CharacterDef.mobNamed]]). The camps are fixed: the map says where each is, and the same mobs
 * come back to the same camp. Nothing in it is a rule of movement or combat: a cell is walkable or
 * not as its tile is.
 *
 * `area` is which of the zone's sub-areas the camp stands in, by the name the map's generator knows
 * that land by ("taiga", "icefield": scripts/generate_realm.py, `LANDS`; design/mmo.md, *The world*),
 * or null in a map that doesn't say. Each of a zone's lands has a mob of its own, so every camp of a
 * land names the same one (the generator's `MOBS`; `WorldMapsTest` holds the maps to it): the game
 * reads `mob`, and `area` is what says why.
 */
final case class Camp(x: Int, y: Int, radius: Int, mob: String, count: Int, area: String = null) {
  /** Whether (px, py) is in the camp's disc. Allocates nothing. */
  def contains(px: Int, py: Int): Boolean = {
    val dx = px - x
    val dy = py - y
    dx * dx + dy * dy <= radius * radius
  }
}
