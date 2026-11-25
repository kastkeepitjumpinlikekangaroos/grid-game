package com.gridgame.server.game

import com.gridgame.common.protocol.QuestPacket

/**
 * A player asking about a quest (design/mmo.md, *Quests*): taking one from its giver, handing one
 * in, giving one up. The match judges it (`Quests.questRequest`, against where it has the player
 * and what their log allows) and answers the player alone; nothing of it is anyone else's to hear.
 */
trait QuestRequests { this: ClientHandler =>
  private[game] def handleQuest(packet: QuestPacket): Boolean = {
    val player = registry.get(packet.getPlayerId)
    if (player != null) instance.questRequest(player, packet)
    false
  }
}
