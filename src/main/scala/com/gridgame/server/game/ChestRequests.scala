package com.gridgame.server.game

import com.gridgame.common.protocol.GoldPacket

/**
 * A player asking to open the zone's chest (design/mmo.md, *The chest*). The match judges it
 * (`Chests.chestRequest`, against where it has the player and whether the chest's guards are dead)
 * and answers; a GOLD packet is nothing else a client may send.
 */
trait ChestRequests { this: ClientHandler =>
  private[game] def handleGold(packet: GoldPacket): Boolean = {
    val player = registry.get(packet.getPlayerId)
    if (player != null) instance.chestRequest(player, packet)
    false
  }
}
