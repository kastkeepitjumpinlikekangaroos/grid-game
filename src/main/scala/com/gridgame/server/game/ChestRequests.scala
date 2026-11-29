package com.gridgame.server.game

import com.gridgame.common.protocol.{GoldAction, GoldPacket}

/**
 * A player asking to open the zone's chest (design/mmo.md, *The chest*), to buy something at a shop
 * (*Shops*), or to be poured a drink at a tavern (*Taverns*). The match judges it (`Chests.chestRequest`,
 * against where it has the player and whether the chest's guards are dead; `Shops.shopRequest`, against
 * where it has them, their purse and their inventory; `Taverns.drinkRequest`, against where it has them,
 * their purse and how much they have drunk) and answers; a GOLD packet is nothing else a client may send.
 */
trait ChestRequests { this: ClientHandler =>
  private[game] def handleGold(packet: GoldPacket): Boolean = {
    val player = registry.get(packet.getPlayerId)
    if (player != null) {
      if (packet.getAction == GoldAction.BUY) instance.shopRequest(player, packet)
      else if (packet.getAction == GoldAction.DRINK) instance.drinkRequest(player, packet)
      else instance.chestRequest(player, packet)
    }
    false
  }
}
