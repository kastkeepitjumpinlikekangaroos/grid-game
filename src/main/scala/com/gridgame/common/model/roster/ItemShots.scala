package com.gridgame.common.model.roster

import com.gridgame.common.model.{ProjectileDef, ProjectileType}

/**
 * What an item throws (design/combat.md, *Item Types*): no character's, so in nobody's kit. The server
 * looses it for whoever used the item, from where it has them, whatever they play.
 */
private[model] object ItemShots {
  import ProjectileType._

  def variants(base: Byte => ProjectileDef): Seq[ProjectileDef] = Seq(
    // The arrow: the Ranger's arrow's flight and look, heavier, quicker and further, through the first it
    // strikes and on to the next, in the straight line it was loosed along
    base(ARROW).copy(id = ITEM_ARROW, name = "Item Arrow", damage = 40, maxRange = 26, speedMultiplier = 1.15f,
      pierceCount = 1, ricochetCount = 0, onHitEffect = None)
  )
}
