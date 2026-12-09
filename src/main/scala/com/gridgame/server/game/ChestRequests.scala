package com.gridgame.server.game

import com.gridgame.common.protocol.{GoldAction, GoldPacket}

/**
 * A player asking to open the zone's chest (design/mmo.md, *The chest*), to buy something at a shop
 * (*Shops*), to be poured a drink at a tavern (*Taverns*), to hire one of a town's people or let them go
 * (*Hirelings*), or to adopt a pet at a shop or let one go (*Pets*). The match judges it (`Chests.chestRequest`, against where it has the player and whether the
 * chest's guards are dead; `Shops.shopRequest`, against where it has them, their purse and their inventory;
 * `Taverns.drinkRequest`, against where it has them, their purse and how much they have drunk;
 * `Hires.hireRequest`, against where it has them and the townsperson, their purse, the town's word on them and
 * whether anyone walks with them for hire already; `Pets.petRequest`, against where it has them, their purse and
 * how many pets follow them) and answers; a GOLD packet is nothing else a client may send.
 */
trait ChestRequests { this: ClientHandler =>
  private[game] def handleGold(packet: GoldPacket): Boolean = {
    val player = registry.get(packet.getPlayerId)
    if (player != null) {
      if (packet.getAction == GoldAction.BUY) instance.shopRequest(player, packet)
      else if (packet.getAction == GoldAction.DRINK) instance.drinkRequest(player, packet)
      else if (packet.getAction == GoldAction.HIRE || packet.getAction == GoldAction.DISMISS) instance.hireRequest(player, packet)
      else if (packet.getAction == GoldAction.ADOPT || packet.getAction == GoldAction.LET_GO) instance.petRequest(player, packet)
      else instance.chestRequest(player, packet)
    }
    false
  }
}
