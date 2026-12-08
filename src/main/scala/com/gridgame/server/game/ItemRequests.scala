package com.gridgame.server.game

import com.gridgame.common.Constants
import com.gridgame.common.GameClock
import com.gridgame.common.model.CharacterDef
import com.gridgame.common.model.Crossing
import com.gridgame.common.model.Direction
import com.gridgame.common.model.ItemType
import com.gridgame.common.model.Movement
import com.gridgame.common.model.Player
import com.gridgame.common.model.Position
import com.gridgame.common.model.Teleport
import com.gridgame.common.model.Tile
import com.gridgame.common.observability.Attrs
import com.gridgame.common.observability.Metrics
import com.gridgame.common.protocol._

/** A player using an item from their inventory: a heart, a shield, a gem, a star's teleport, a fence, a
  * blood drop, a cross or an arrow (the last three ItemEffects'). A star, a fence or an arrow the server
  * refuses is given back. */
trait ItemRequests { this: ClientHandler =>
  private[game] def handleItemUpdate(packet: ItemPacket): Boolean = {
    if (packet.getAction == ItemAction.USE) {
      val playerId = packet.getPlayerId
      val player = registry.get(playerId)
      // The dead can't use items. The client doesn't offer it, but a use sent just before the
      // death reached it arrived after: a heart then brought the player back where they fell,
      // with a respawn still due to move them three seconds later.
      if (player != null && player.isDead) return false
      val removedItem = itemManager.removeFromInventory(playerId, packet.getItemId)
      if (removedItem == null) {
        System.err.println(s"ClientHandler: Item USE failed — item ${packet.getItemId} not in server inventory for ${playerId.toString.substring(0, 8)}")
        if (player != null) journal.refused(player, s"item refused: item ${packet.getItemId} isn't in its inventory on the server")
        return false
      }
      Metrics.itemsUsed.add(1L, Attrs.itemTypeAttrs(removedItem.itemType.id))

      if (player != null) {
        removedItem.itemType match {
          case ItemType.Heart =>
            player.synchronized { player.setHealth(player.getMaxHealth) }
            broadcastState(player)
            println(s"ClientHandler: Player ${playerId.toString.substring(0, 8)} healed to full")

          case ItemType.Shield =>
            player.setShieldUntil(GameClock.now() + Constants.SHIELD_DURATION_MS)
            broadcastState(player)
            println(s"ClientHandler: Player ${playerId.toString.substring(0, 8)} shield activated")

          case ItemType.Gem =>
            player.setGemBoostUntil(GameClock.now() + Constants.GEM_DURATION_MS)
            broadcastState(player)
            println(s"ClientHandler: Player ${playerId.toString.substring(0, 8)} gem boost activated")

          case ItemType.Fence =>
            if (!placeFence(player, packet.getX, packet.getY)) {
              journal.refused(player, s"fence refused: at (${packet.getX},${packet.getY}) from " +
                s"(${player.getPosition.getX},${player.getPosition.getY}); given back")
              // Placement failed — restore item to inventory so player can retry
              giveBack(player, removedItem)
            }

          case ItemType.BloodDrop =>
            instance.startLifeSteal(player)

          case ItemType.Cross =>
            val reached = instance.crossHeal(player)
            println(s"ClientHandler: Player ${playerId.toString.substring(0, 8)} held up a cross, $reached healed")

          case ItemType.Arrow =>
            if (instance.looseArrow(player, packet.getAimDx, packet.getAimDy) == null) {
              journal.refused(player, s"arrow refused: heading (${packet.getAimDx},${packet.getAimDy})" +
                (if (player.isFrozen) ", held" else if (player.isPhased) ", phased" else if (instance.attacksLocked) ", in the opening's ceasefire" else "") +
                "; given back")
              giveBack(player, removedItem)
            }

          case ItemType.Star =>
            if (!teleportWithStar(player, packet.getX, packet.getY, packet.getSequenceNumber)) {
              // The client has already moved itself there, so give the star back and tell it
              // where the server has it
              itemManager.addToInventory(playerId, removedItem)
              val pos = player.getPosition
              System.err.println(s"ClientHandler: Star refused for ${playerId.toString.substring(0, 8)}: (${packet.getX},${packet.getY}) from (${pos.getX},${pos.getY})")
              journal.refused(player, s"star refused: (${pos.getX},${pos.getY}) -> (${packet.getX},${packet.getY})" +
                (if (player.isFrozen || player.isRooted) ", held where it is" else "") + "; given back")
              val rejectPacket = new ItemPacket(
                outbox.nextSeq(),
                playerId,
                pos.getX, pos.getY,
                removedItem.itemType.id,
                removedItem.id,
                ItemAction.USE_REJECTED
              )
              try {
                outbox.sendRaw(rejectPacket.serialize(), true, player)
              } catch { case _: Exception => }
              // Anything the client sent from the landing cell is stale
              instance.moveByServer(player, pos)
            }
          case _ =>
        }
      }
    }
    false
  }

  /** An item whose use was refused, back in the player's inventory, and their client told so (it takes it
    * out of its own as it sends the use). */
  private def giveBack(player: Player, item: com.gridgame.common.model.Item): Unit = {
    itemManager.addToInventory(player.getId, item)
    val restorePacket = new ItemPacket(
      outbox.nextSeq(),
      player.getId,
      item.x, item.y,
      item.itemType.id,
      item.id,
      ItemAction.INVENTORY
    )
    try {
      outbox.sendRaw(restorePacket.serialize(), true, player)
    } catch { case _: Exception => }
  }

  /**
   * Star: move the player to the cell they aimed at. This item packet is the teleport; the
   * client picked the cell with the same Teleport rule, so the server refuses only when its world
   * or its copy of the position has moved on since. Returns false if refused.
   */
  private def teleportWithStar(player: Player, targetX: Int, targetY: Int, seqNum: Int): Boolean = {
    val w = instance.world
    if (w == null) return false
    val moved = player.synchronized {
      val pos = player.getPosition
      if (player.isFrozen || player.isRooted) {
        // A freeze or a root holds the player where the server has them — a step, a blink and a
        // dash are all held by it, and a star was the one way out
        false
      } else if (validator.isStaleMovement(player.getId, seqNum)) {
        // An update the client sent after using the star is already applied, so it's past here
        true
      } else if (!Teleport.isValidStarTarget(w, pos.getX, pos.getY, targetX, targetY, lagCells(player))) {
        false
      } else {
        player.setPosition(new Position(targetX, targetY))
        // Updates the client sent before using the star still describe where it was
        validator.movementApplied(player.getId, seqNum)
        true
      }
    }
    // Everyone else sees the teleport now rather than on the player's next step
    if (moved) broadcastState(player)
    moved
  }

  /** Try to place a fence. Returns true if at least one tile was placed. */
  private def placeFence(player: Player, targetX: Int, targetY: Int): Boolean = {
    val w = instance.world
    if (w == null) return false

    // Bounds check
    if (targetX < 0 || targetX >= w.width || targetY < 0 || targetY >= w.height) {
      System.err.println(s"ClientHandler: Fence out of bounds ($targetX,$targetY)")
      return false
    }

    // Center tile must be walkable
    if (!w.isWalkable(targetX, targetY)) {
      System.err.println(s"ClientHandler: Fence center tile not walkable ($targetX,$targetY)")
      return false
    }

    // Distance check: fence must be placed near the player, as far again as the server's copy of
    // them can trail them (lagCells)
    val from = player.getPosition
    val fdx = Math.abs(targetX - from.getX)
    val fdy = Math.abs(targetY - from.getY)
    if (fdx + fdy > Constants.FENCE_MAX_DISTANCE + lagCells(player)) return false

    // Nor over the opening divider: for those thirty seconds nothing of yours reaches the other
    // half, a fence included — and this one would still be standing there when the wall drops
    val divider = w.divider
    if (divider != null && divider.stops(from.getX, from.getY, targetX, targetY)) return false

    // Determine the perpendicular offsets based on player facing direction
    val (perpDx, perpDy) = player.getDirection match {
      case Direction.Up | Direction.Down    => (1, 0)
      case Direction.Left | Direction.Right => (0, 1)
    }

    // Place 3 tiles centered on the target position: center and ±1 perpendicular
    val positions = Seq(
      (targetX - perpDx, targetY - perpDy),
      (targetX, targetY),
      (targetX + perpDx, targetY + perpDy)
    )

    var placed = 0
    positions.foreach { case (tx, ty) =>
      // Never on or beside a gate's pad or a building's door (Crossing.FenceClearCells): a fence there
      // could shut a way for good
      if (tx >= 0 && tx < w.width && ty >= 0 && ty < w.height && w.isWalkable(tx, ty) &&
          !w.nearAPad(tx, ty, Crossing.FenceClearCells)) {
        if (w.setTile(tx, ty, Tile.Fence)) {
          instance.broadcastTileUpdate(player.getId, tx, ty, Tile.Fence.id)
          placed += 1
        }
      }
    }

    if (placed > 0) {
      println(s"ClientHandler: Player ${player.getId.toString.substring(0, 8)} placed $placed fence tiles at ($targetX, $targetY)")
    } else {
      System.err.println(s"ClientHandler: Fence placement failed at ($targetX,$targetY) — no walkable tiles")
    }
    placed > 0
  }

  /** How far the server's copy of the player can trail them while their steps are on their way
    * (Movement.lagCells): every reach judged from it allows for that much. */
  private def lagCells(player: Player): Int = {
    val charDef = CharacterDef.get(player.getCharacterId)
    Movement.lagCells(Constants.NETWORK_TOLERANCE_MS, if (charDef != null) charDef.moveSpeed else 1.0f)
  }
}
