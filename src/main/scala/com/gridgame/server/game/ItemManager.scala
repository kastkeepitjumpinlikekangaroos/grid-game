package com.gridgame.server.game

import com.gridgame.common.Constants
import com.gridgame.common.model.Item
import com.gridgame.common.model.ItemType
import com.gridgame.common.model.WorldData

import java.util.UUID
import java.util.concurrent.ConcurrentHashMap
import java.util.concurrent.atomic.AtomicInteger
import scala.jdk.CollectionConverters._
import scala.util.Random

case class ItemPickedUp(item: Item, playerId: UUID)

class ItemManager {
  private val items = new ConcurrentHashMap[Int, Item]()
  private val inventories = new ConcurrentHashMap[UUID, ConcurrentHashMap[Int, Item]]()
  private val nextId = new AtomicInteger(1)
  /** How many items lie on the ground at the most: forty, but in a zone of the MMO's world, which says
    * its own as it begins (GameInstance.mostItemsOnTheGround: by its ground). */
  @volatile private[server] var mostOnTheGround: Int = ItemManager.MostOnTheGround

  // Async gauge: number of items currently in the world
  private val itemsActiveGauge = com.gridgame.common.observability.Telemetry.meter("com.gridgame.items")
    .gaugeBuilder("gridgame.items.active")
    .setDescription("Items currently spawned in the world")
    .setUnit("{item}")
    .ofLongs()
    .buildWithCallback { obs =>
      obs.record(items.size().toLong, io.opentelemetry.api.common.Attributes.empty())
    }

  // Spatial grid for O(1) pickup checks instead of iterating all items
  private val gridCellSize = 4
  private val itemGrid = new ConcurrentHashMap[Long, java.util.ArrayList[Item]]()

  private def gridKey(x: Int, y: Int): Long = cellKey(x / gridCellSize, y / gridCellSize)

  // (Not cx in one half and cy in the other: a Long hashes to its halves xor'd, the same for a
  // whole diagonal of cells)
  private def cellKey(cx: Int, cy: Int): Long = cx * 46349L + cy

  private def addToGrid(item: Item): Unit = {
    val key = gridKey(item.getCellX, item.getCellY)
    val cell = itemGrid.computeIfAbsent(key, _ => new java.util.ArrayList[Item](4))
    cell.synchronized { cell.add(item) }
  }

  private def removeFromGrid(item: Item): Unit = {
    val key = gridKey(item.getCellX, item.getCellY)
    val cell = itemGrid.get(key)
    if (cell != null) {
      cell.synchronized { cell.remove(item) }
    }
  }

  /** Put an item on the ground where it says it is: from here on it can be picked up. */
  private[server] def place(item: Item): Unit = {
    items.put(item.id, item)
    addToGrid(item)
  }

  /**
   * A new item on a random open cell of `world`, not yet on the ground: the caller tells everyone
   * it is there (its SPAWN), and only then [[place]]s it. Placed first, a pickup made while the
   * SPAWN was still going out could send its PICKUP ahead of it, and a client that heard them in
   * that order kept the item on its ground for good, where nobody could pick it up. That was no
   * rare coincidence: the spawner runs every minute, a multiple of the bots' tick and of the
   * projectile tick, so a tick falls the same few milliseconds after every batch all match.
   * None while the world already holds `mostOnTheGround`.
   */
  def randomItem(world: WorldData): Option[Item] = {
    if (items.size() >= mostOnTheGround) return None
    // Try to find a random walkable tile
    val maxAttempts = 100
    var attempt = 0
    while (attempt < maxAttempts) {
      // Everything a match leaves to chance is drawn from scala.util.Random, the one a test can
      // seed, so a match on a clock of the test's own plays the same every time (GameClock)
      val x = Random.nextInt(world.width)
      val y = Random.nextInt(world.height)
      if (world.isWalkable(x, y)) {
        val id = nextId.getAndIncrement() & 0x7FFFFFFF
        val itemType = ItemType.spawnable(Random.nextInt(ItemType.spawnable.size))
        return Some(new Item(id, x, y, itemType))
      }
      attempt += 1
    }
    None
  }

  /** Give the player an item within ITEM_PICKUP_RADIUS of (x, y), if they have room for it. */
  def checkPickup(playerId: UUID, x: Int, y: Int): Option[ItemPickedUp] = {
    val playerInv = inventories.computeIfAbsent(playerId, _ => new ConcurrentHashMap[Int, Item]())
    // Asked from more than one thread for the same player (their steps, the projectile tick), so
    // whether there is room and taking an item are one step: two at once could take an eleventh
    playerInv.synchronized { pickUp(playerId, playerInv, x, y) }
  }

  private def pickUp(playerId: UUID, playerInv: ConcurrentHashMap[Int, Item], x: Int, y: Int): Option[ItemPickedUp] = {
    // Enforce inventory size limit
    if (playerInv.size() >= Constants.MAX_INVENTORY_SIZE) return None

    val radius = Constants.ITEM_PICKUP_RADIUS
    val radiusSq = radius * radius

    // Search 3x3 grid neighborhood
    val cx = x / gridCellSize
    val cy = y / gridCellSize
    var dy = -1
    while (dy <= 1) {
      var dx = -1
      while (dx <= 1) {
        val key = cellKey(cx + dx, cy + dy)
        val cell = itemGrid.get(key)
        if (cell != null) {
          cell.synchronized {
            var i = 0
            while (i < cell.size()) {
              val item = cell.get(i)
              val idx = item.getCellX - x
              val idy = item.getCellY - y
              if (idx * idx + idy * idy <= radiusSq) {
                // Use remove-and-check to avoid double pickup race
                if (items.remove(item.id, item)) {
                  cell.remove(i)
                  playerInv.put(item.id, item)
                  return Some(ItemPickedUp(item, playerId))
                }
              }
              i += 1
            }
          }
        }
        dx += 1
      }
      dy += 1
    }
    None
  }

  /** Remove an item from a player's inventory. Returns the removed Item, or null if not found. */
  def removeFromInventory(playerId: UUID, itemId: Int): Item = {
    val inv = inventories.get(playerId)
    if (inv == null) return null
    inv.remove(itemId)
  }

  /** An item of this kind a player carried in through a gate: theirs here, under a number of this
    * match's (design/mmo.md, *Crossing*). */
  def carriedIn(playerId: UUID, itemType: ItemType): Item = {
    val item = new Item(nextId.getAndIncrement() & 0x7FFFFFFF, 0, 0, itemType)
    addToInventory(playerId, item)
    item
  }

  /**
   * A new item of this kind into `playerId`'s inventory if they have room for it (fewer than
   * MAX_INVENTORY_SIZE), else null: bought at a shop (design/mmo.md, *Shops*). Whether there is room and
   * the putting in are one step under the inventory's lock, as a pickup's are, so a pickup on the tick's
   * thread at the same moment can't make it an eleventh.
   */
  def giveIfRoom(playerId: UUID, itemType: ItemType): Item = {
    val inv = inventories.computeIfAbsent(playerId, _ => new ConcurrentHashMap[Int, Item]())
    inv.synchronized {
      if (inv.size() >= Constants.MAX_INVENTORY_SIZE) null
      else {
        val item = new Item(nextId.getAndIncrement() & 0x7FFFFFFF, 0, 0, itemType)
        inv.put(item.id, item)
        item
      }
    }
  }

  /** How many items `playerId` carries. */
  def inventorySize(playerId: UUID): Int = {
    val inv = inventories.get(playerId)
    if (inv == null) 0 else inv.size()
  }

  /** Add an item back to a player's inventory (e.g. when fence placement fails). */
  def addToInventory(playerId: UUID, item: Item): Unit = {
    val inv = inventories.computeIfAbsent(playerId, _ => new ConcurrentHashMap[Int, Item]())
    inv.put(item.id, item)
  }

  def getInventory(playerId: UUID): Iterable[Item] = {
    val inv = inventories.get(playerId)
    if (inv != null) inv.values().asScala else Iterable.empty
  }

  def clearInventory(playerId: UUID): Seq[Item] = {
    val inv = inventories.remove(playerId)
    if (inv != null) inv.values().asScala.toSeq else Seq.empty
  }

  def getAll: Seq[Item] = items.values().asScala.toSeq

  /** Visit every item on the ground without building a collection. */
  def forEachItem(fn: Item => Unit): Unit = {
    val it = items.values().iterator()
    while (it.hasNext) fn(it.next())
  }

  def size: Int = items.size()

  /** Release all state and unregister the active-items gauge callback. */
  def close(): Unit = {
    try itemsActiveGauge.close() catch { case _: Throwable => () }
    items.clear()
    inventories.clear()
    itemGrid.clear()
  }
}

object ItemManager {
  /** How many items lie on a map's ground at the most. */
  val MostOnTheGround: Int = 40
  /** In a zone of the MMO's world, how much of its ground that can be walked on there is to each item of a
    * batch, where that is more than a batch's twenty (GameInstance.itemsPerBatch): the zones 720 cells
    * across have 260,000 to 324,000 cells of it, so 16 to 19 by this and twenty as ever; a zone four times
    * as wide, sixteen times the ground, about three hundred. */
  val ZoneGroundAnItem: Int = 16384
}
