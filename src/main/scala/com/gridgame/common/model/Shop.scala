package com.gridgame.common.model

/**
 * A town's shop in the MMO's world (design/mmo.md, *Shops*): its keeper stands behind its counter and
 * sells, for gold, the items that lie on the ground of a match and of the world. The rules both ends
 * keep: what a shop sells, for how much, and who keeps it. The server holds a player to them
 * (server/game `Shops`), the client offers only what they allow (client/game `Gold`, render
 * `QuestPanel`).
 *
 * **What it costs** is the owner's ask (2026-11-29: "Hearts should be cheap, and the rest should be
 * reasonably expensive so players are mindful that items are valuable"), the numbers my calls, set
 * against what gold comes in (design/mmo.md, *Gold*): a heart is about what a camp of the mobs that run
 * drops (four or five of them at 5 to 10 each, or one that lumbers), so it is had after any fight; each
 * of the rest is about what a quest pays (80 to 870, most of them 150 to 500), so it is had for an errand,
 * and dearer the more it can turn a fight: a fence and a gem, then a star (a way out, with a purse that is
 * all dropped at a death), then a shield (five seconds nothing can hurt). Every shop sells the same
 * goods at the same prices.
 */
object Shop {
  /** The building a shopkeeper keeps (WorldRegistry.MmoBuildings' first). A constant, so NpcDef's list,
    * which names it, never waits on this object. */
  final val Building = "shop"

  /** What a shop sells, in the order its card lists them: every item that lies on the ground
    * (ItemType.spawnable), in the order the HUD's tray holds them and the keys 1 to 8 use them. */
  val Goods: IndexedSeq[ItemType] = IndexedSeq(ItemType.Heart, ItemType.Star, ItemType.Gem, ItemType.Shield, ItemType.Fence,
    ItemType.BloodDrop, ItemType.Cross, ItemType.Arrow)

  /** A heart: cheap, the ask. About what a camp of the mobs that run drops. */
  final val HeartPrice = 25
  /** A star: a jump away, out of a fight or into one. */
  final val StarPrice = 200
  /** A gem: five seconds of three shots at a time, flying twice as fast. */
  final val GemPrice = 150
  /** A shield: five seconds nothing can hurt. The dearest. */
  final val ShieldPrice = 250
  /** A fence: three cells of fence where it is aimed, which in a world that doesn't end never comes down. */
  final val FencePrice = 150
  /** A blood drop: five seconds of every blow healing its striker, which can turn a fight as a shield can. */
  final val BloodDropPrice = 200
  /** A cross: half of everyone's health on our side round us, a heart for a party. */
  final val CrossPrice = 150
  /** An arrow: one heavy shot, the cheapest of the rest. */
  final val ArrowPrice = 100

  /** What `item` costs at a shop, in gold; nothing for what no shop sells. */
  def priceOf(item: ItemType): Int = item match {
    case ItemType.Heart => HeartPrice
    case ItemType.Star => StarPrice
    case ItemType.Gem => GemPrice
    case ItemType.Shield => ShieldPrice
    case ItemType.Fence => FencePrice
    case ItemType.BloodDrop => BloodDropPrice
    case ItemType.Cross => CrossPrice
    case ItemType.Arrow => ArrowPrice
    case _ => 0
  }

  /** Does a shop sell `item`? */
  def sells(item: ItemType): Boolean = item != null && Goods.contains(item)

  /** The item with this id, if a shop sells it; else null (an id a client made up). */
  def goodsOf(itemId: Byte): ItemType = {
    var i = 0
    while (i < Goods.size) {
      if (Goods(i).id == itemId) return Goods(i)
      i += 1
    }
    null
  }

  /**
   * Whoever of `world`'s people keeps a shop and stands near enough (px, py) to buy from (as near as a
   * talk: `Quest.TalkCells`, and `slack` more), the nearest of them; else null. Allocates nothing.
   */
  def keeperNear(world: WorldData, px: Double, py: Double, slack: Double = 0.0): Npc = {
    if (world == null) return null
    var best: Npc = null
    var least = Quest.TalkCells + slack
    var i = 0
    while (i < world.npcCount) {
      val n = world.npcAt(i)
      val who = n.who
      if (who != null && who.keepsShop) {
        val d = n.cellsFrom(px, py)
        if (d <= least) { least = d; best = n }
      }
      i += 1
    }
    best
  }
}
