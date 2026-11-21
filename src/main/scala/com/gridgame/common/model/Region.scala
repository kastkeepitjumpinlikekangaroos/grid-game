package com.gridgame.common.model

/**
 * A named part of a world made of several, the MMO's (worlds/the_realm.json, design/mmo.md): a disc
 * of cells round (x, y), the ground of one theme. Its `background` is the one the client draws and
 * grades its ground by while the player stands in it (the volcano's dark, the tundra's snowfall),
 * as a whole map's is by its own, and its `name` is on the HUD. One region is the `hub`, where a
 * player arriving in the world is put. Nothing in it is a rule of movement or combat: a cell is
 * walkable or not as its tile is.
 */
final case class Region(name: String, background: String, x: Int, y: Int, radius: Int, hub: Boolean = false) {
  private val radiusSq = radius.toDouble * radius

  /** Whether (px, py) is in the disc. Allocates nothing: the renderer asks every frame. */
  def contains(px: Double, py: Double): Boolean = {
    val dx = px - x
    val dy = py - y
    dx * dx + dy * dy <= radiusSq
  }

  /** How far (px, py) is outside the disc's edge, in cells; negative inside it. */
  def distanceFromEdge(px: Double, py: Double): Double = Math.hypot(px - x, py - y) - radius
}
