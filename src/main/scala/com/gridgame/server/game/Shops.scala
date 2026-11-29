package com.gridgame.server.game

import com.gridgame.common.model.{Item, Player, Quest, Shop}
import com.gridgame.common.observability.{Attrs, Metrics}
import com.gridgame.common.protocol.{GoldPacket, ItemAction, ItemPacket, ShopRefusal}

/**
 * The shops of a world that doesn't end (the MMO's: design/mmo.md, *Shops*). A town's shop is the inside
 * of its building, and its keeper stands behind its counter: one of the inside's map's people who keeps
 * the shop (`NpcDef.keepsShop`), who sells for gold the items that lie on the ground (common/model
 * `Shop`: what, and for how much).
 *
 *  - **A request to buy** (GOLD BUY, from `ChestRequests`) is judged against the server's own view, never
 *    the client's: an item a shop sells, the player alive and standing by a keeper in this zone (as near
 *    as a talk, `Quest.TalkCells`, and the server's slack for where it has them), the price the one they
 *    were shown (nothing is charged that the player didn't agree to), the gold in their purse and room in
 *    their inventory.
 *  - **Bought**: the gold taken and the item given as one step, under the purse's lock (`Gold.pay`) and
 *    inside it the inventory's (`ItemManager.giveIfRoom`), so two requests at once with the gold for one
 *    buy one, and a pickup at the same moment never makes an eleventh item. The player is told by TCP: their
 *    purse (GOLD PURSE, SPENT: what it cost, what it was, where the keeper stands), then the item, as any
 *    item put into an inventory is (ITEM_UPDATE INVENTORY). The journal says what was bought, and
 *    `gridgame.items.bought` counts it by item.
 *  - **Refused**, the player is told why (GOLD BUY_REFUSED, `ShopRefusal`), and so are the journal and
 *    `gridgame.validation.failed` (kind `shop`).
 *
 * No clock and nothing per tick: a look through the zone's people and a purse's lock a request. A match
 * that is no world takes no request and says nothing.
 */
trait Shops { this: GameInstance =>
  private[game] def shopRequest(player: Player, packet: GoldPacket): Unit = {
    // Shops are the world's: a match has none, and says nothing of them
    if (!persistent) return
    val id = player.getId
    val item = Shop.goodsOf(packet.getItem)
    def what: String = s"${if (item != null) item.name else s"item ${packet.getItem}"} for ${packet.getPrice}"
    def refuse(why: Byte): Unit = {
      Metrics.validationFailed.add(1L, Attrs.VfShop)
      journal.refused(player, s"purchase refused (${ShopRefusal.nameOf(why)}): $what")
      try outbox.sendRaw(GoldPacket.buyRefused(outbox.nextSeq(), id, packet.getItem, why).serialize(), true, player)
      catch { case _: Exception => }
    }
    if (item == null) return refuse(ShopRefusal.NOT_SOLD)
    if (player.isDead) return refuse(ShopRefusal.DEAD)
    val at = player.getPosition
    val keeper = Shop.keeperNear(world, at.getX, at.getY, Quest.TalkSlackCells)
    if (keeper == null) return refuse(ShopRefusal.TOO_FAR)
    val price = Shop.priceOf(item)
    if (packet.getPrice != price) return refuse(ShopRefusal.PRICE)
    var given: Item = null
    val paid = pay(player, price, item.id, keeper.x, keeper.y) {
      given = itemManager.giveIfRoom(id, item)
      given != null
    }
    if (paid == Gold.Paid) {
      try outbox.sendRaw(new ItemPacket(outbox.nextSeq(), id, at.getX, at.getY, item.id, given.id, ItemAction.INVENTORY).serialize(),
        true, player)
      catch { case _: Exception => }
      journal.note(player, s"bought a ${item.name} for $price gold from ${keeper.who.name}")
      Metrics.itemsBought.add(1L, Attrs.itemTypeAttrs(item.id))
    } else refuse(if (paid == Gold.Poor) ShopRefusal.POOR else ShopRefusal.FULL)
  }
}
