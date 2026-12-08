package com.gridgame.server.bots

import com.gridgame.common.Constants
import com.gridgame.common.GameClock
import com.gridgame.common.model._
import com.gridgame.common.protocol._

/** A bot picking items up where it walks over them, and using them: a heart or a cross when hurt, a
  * shield, a gem or a blood drop in a fight, an arrow at whoever it fights with a clear line to them, a
  * fence against whoever is chasing it. */
trait BotItems { this: BotController =>
  private[bots] def tryPickupItems(bot: Player): Unit = {
    val botPos = bot.getPosition
    val pickup = instance.itemManager.checkPickup(bot.getId, botPos.getX, botPos.getY)
    pickup.foreach { event =>
      instance.broadcastItemPickup(event.item, event.playerId)
    }
  }

  /** Its items used as they fit: a heart when hurt, a shield or gem in a fight, and a fence against
    * whoever it is after, but where `fences` is false (a world that doesn't end, whose fences never come
    * down: the world's own bots, WorldBots, leave them be). With `oneAtATime`, one item at the most, as a
    * player's hands press one key at a time (the world's own bots). An arrow only where `arrows` says
    * (the world's own bots hold one as they hold any shot past a bystander). Whether it used any. */
  private[bots] def tryUseItems(bot: Player, target: Player, fences: Boolean = true, oneAtATime: Boolean = false,
                                arrows: Boolean = true): Boolean = {
    val inventory = instance.itemManager.getInventory(bot.getId)
    if (inventory.isEmpty) return false

    val before = inventory.size
    var used = false
    inventory.foreach { item =>
      if (!(oneAtATime && used)) item.itemType match {
        case ItemType.Heart =>
          bot.synchronized {
            if (bot.getHealth.toFloat / bot.getMaxHealth.toFloat < 0.5f) {
              useItem(bot, item)
              bot.setHealth(bot.getMaxHealth)
              broadcastBotPosition(bot)
            }
          }

        case ItemType.Shield =>
          bot.synchronized {
            if (!bot.hasShield) {
              useItem(bot, item)
              bot.setShieldUntil(GameClock.now() + Constants.SHIELD_DURATION_MS)
              broadcastBotPosition(bot)
            }
          }

        case ItemType.Gem =>
          bot.synchronized {
            if (!bot.hasGemBoost) {
              useItem(bot, item)
              bot.setGemBoostUntil(GameClock.now() + Constants.GEM_DURATION_MS)
              broadcastBotPosition(bot)
            }
          }

        case ItemType.BloodDrop =>
          // In a fight, with someone near enough to strike
          if (target != null && !bot.hasLifeSteal && !bot.isDead && within(bot, target, BloodDropCells)) {
            useItem(bot, item)
            instance.startLifeSteal(bot)
          }

        case ItemType.Cross =>
          // Hurt, as a heart is drunk: it heals whoever is on its side round it too (ItemEffects)
          if (!bot.isDead && bot.getHealth.toFloat / bot.getMaxHealth.toFloat < 0.5f) {
            useItem(bot, item, tell = false) // the heal says it was used, where
            instance.crossHeal(bot)
          }

        case ItemType.Arrow =>
          if (target != null && arrows && !bot.isDead && !bot.isFrozen && !bot.isPhased &&
              within(bot, target, ArrowCells)) {
            val from = bot.getPosition
            val to = target.getPosition
            if (lineOfFire(from.getX, from.getY, to.getX, to.getY, ProjectileType.ITEM_ARROW)) {
              useItem(bot, item)
              // Refused after all (the opening's ceasefire, as many in flight as anyone may): kept for later
              if (instance.looseArrow(bot, (to.getX - from.getX).toFloat, (to.getY - from.getY).toFloat) == null)
                instance.itemManager.addToInventory(bot.getId, item)
            }
          }

        case ItemType.Fence =>
          if (target != null && fences) {
            val botPos = bot.getPosition
            val targetPos = target.getPosition
            val fdx = Integer.signum(targetPos.getX - botPos.getX)
            val fdy = Integer.signum(targetPos.getY - botPos.getY)
            val fenceX = botPos.getX + fdx * 2
            val fenceY = botPos.getY + fdy * 2
            useItem(bot, item)
            placeFence(bot, fenceX, fenceY)
          }

        case _ =>
      }
      used = instance.itemManager.getInventory(bot.getId).size < before
    }
    used
  }

  /** How near whoever it fights is for a blood drop to be worth drinking, and an arrow worth loosing. */
  private val BloodDropCells = 8
  private val ArrowCells = 18

  private def within(bot: Player, target: Player, cells: Int): Boolean = {
    val a = bot.getPosition
    val b = target.getPosition
    val dx = a.getX - b.getX
    val dy = a.getY - b.getY
    dx * dx + dy * dy <= cells * cells
  }

  /** `item` out of its inventory, and (unless `tell` is false: what is told of it otherwise) its use told
    * to everyone, where it stands. */
  private def useItem(bot: Player, item: com.gridgame.common.model.Item, tell: Boolean = true): Unit = {
    instance.itemManager.removeFromInventory(bot.getId, item.id)
    if (!tell) return
    val packet = new ItemPacket(
      instance.outbox.nextSeq(),
      bot.getId,
      bot.getPosition.getX, bot.getPosition.getY,
      item.itemType.id,
      item.id,
      ItemAction.USE
    )
    instance.broadcastToInstance(packet)
  }

  private[server] def placeFence(bot: Player, targetX: Int, targetY: Int): Unit = {
    val (perpDx, perpDy) = bot.getDirection match {
      case Direction.Up | Direction.Down    => (1, 0)
      case Direction.Left | Direction.Right => (0, 1)
    }

    val positions = Seq(
      (targetX - perpDx, targetY - perpDy),
      (targetX, targetY),
      (targetX + perpDx, targetY + perpDy)
    )

    // Only on open ground, as a player's fence (ClientHandler.placeFence): this used to turn any
    // cell into fence, walls and water included, and a fence stops the shots that fly over walls
    val w = instance.world
    positions.foreach { case (tx, ty) =>
      if (w.isWalkable(tx, ty) && w.setTile(tx, ty, com.gridgame.common.model.Tile.Fence)) {
        instance.broadcastTileUpdate(bot.getId, tx, ty, com.gridgame.common.model.Tile.Fence.id)
      }
    }
  }
}
