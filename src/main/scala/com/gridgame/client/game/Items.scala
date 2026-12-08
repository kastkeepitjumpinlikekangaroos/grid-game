package com.gridgame.client.game

import com.gridgame.client.diagnostics.Diagnostics
import com.gridgame.common.diagnostics.Recording.NoticedKind
import com.gridgame.common.Constants
import com.gridgame.common.model._
import com.gridgame.common.protocol._

import java.util.concurrent.ConcurrentHashMap
import java.util.concurrent.ConcurrentLinkedDeque
import java.util.concurrent.atomic.AtomicLong

/**
 * Items: those lying on the ground, the ones we carry (a queue per kind), and using one — a star's
 * jump, a gem's doubled fire, a shield, a heart, a fence, a blood drop's life steal, a cross's heal, an
 * arrow loosed where we aim. The server says what we picked up, and
 * gives an item back when it refuses its use (ItemAction.USE_REJECTED). It hands us whatever lies
 * within our reach while we carry fewer than Constants.MAX_INVENTORY_SIZE; full, it leaves it on
 * the ground, and the HUD says so ([[isInventoryFull]], [[itemWithinReach]]).
 */
trait Items { this: GameClient =>
  private val items: ConcurrentHashMap[Int, Item] = new ConcurrentHashMap()
  // Every item picked up this match. The server sends an item's appearance and its pickup from
  // different threads, and a pickup can overtake the SPAWN it follows: its spawner sends the SPAWN
  // before anyone can pick the item up now, but a joiner's catch-up can still be overtaken. A
  // SPAWN arriving after its PICKUP put the item on our ground for good, where nobody could pick
  // it up (design/combat.md, *Item Types*). A match never numbers two items alike.
  private val pickedUp: java.util.Set[Integer] = ConcurrentHashMap.newKeySet[Integer]()
  private val inventory: ConcurrentHashMap[Byte, ConcurrentLinkedDeque[Item]] = new ConcurrentHashMap()
  // What a gem and a shield do for us, until
  private val fastProjectilesUntil: AtomicLong = new AtomicLong(0)
  private val shieldUntil: AtomicLong = new AtomicLong(0)
  // A blood drop's life steal (the server heals us by the damage we deal: ItemEffects), drawn on us until
  private val lifeStealUntil: AtomicLong = new AtomicLong(0)

  def hasGemBoost: Boolean = System.currentTimeMillis() < fastProjectilesUntil.get()

  def hasShield: Boolean = System.currentTimeMillis() < shieldUntil.get()

  def hasLifeSteal: Boolean = System.currentTimeMillis() < lifeStealUntil.get()

  /** The dev tools' and the tests': a blood drop's life steal drawn on us until `untilMs` (the system's clock). */
  private[client] def holdLifeSteal(untilMs: Long): Unit = lifeStealUntil.set(untilMs)

  /** No match: nothing on the ground, nothing carried. */
  private[game] def forgetItems(): Unit = {
    items.clear()
    pickedUp.clear()
    inventory.clear()
  }

  /** In a world told by range, the server has us in another sight cell: the items it no longer
    * reaches are forgotten, as the server will say them again when it does (InSight). */
  private[game] def forgetItemsOutOfSight(cell: Int): Unit = {
    val it = items.values().iterator()
    while (it.hasNext) {
      val item = it.next()
      if (!Sight.sees(cell, Sight.cellOf(item.getCellX, item.getCellY))) it.remove()
    }
  }

  /** Out of a zone of the MMO's world through a gate (ZoneChange): what lies on its ground, forgotten
    * with it; what we carry, kept for the next zone to say again. */
  private[game] def forgetItemsOnTheGround(): Unit = {
    items.clear()
    pickedUp.clear()
  }

  /** In the next zone (its join echo): what we carry is what it says we carry, under its numbers, which
    * it sends next; ours goes, but for what a gem or a shield is still doing for us. */
  private[game] def loseInventoryForTheNextZone(): Unit = inventory.clear()

  /** A death takes everything we carry, and what a gem, a shield or a blood drop was doing for us. */
  private[game] def loseItems(): Unit = {
    inventory.clear()
    fastProjectilesUntil.set(0)
    shieldUntil.set(0)
    lifeStealUntil.set(0)
  }

  private[game] def handleItemUpdate(packet: ItemPacket): Unit = {
    packet.getAction match {
      case ItemAction.SPAWN =>
        if (!pickedUp.contains(packet.getItemId)) {
          items.put(packet.getItemId, new Item(packet.getItemId, packet.getX, packet.getY, packet.getItemType))
        }

      case ItemAction.PICKUP =>
        pickedUp.add(packet.getItemId)
        items.remove(packet.getItemId)
        if (packet.getPlayerId.equals(localPlayerId)) {
          val item = new Item(packet.getItemId, packet.getX, packet.getY, packet.getItemType)
          addToInventory(item)
        }

      case ItemAction.INVENTORY =>
        if (packet.getPlayerId.equals(localPlayerId)) {
          val item = new Item(packet.getItemId, packet.getX, packet.getY, packet.getItemType)
          addToInventory(item)
        }

      case ItemAction.USE =>
        // Someone used an item where the server says (a bot's every item, anyone's cross): a cross's heal is
        // drawn there, round them, ours as much as anyone's (EventAnimations.recordHealBurst)
        if (packet.getItemType == ItemType.Cross)
          recordHealBurst(packet.getPlayerId, packet.getX, packet.getY, System.currentTimeMillis())

      case ItemAction.USE_REJECTED =>
        if (packet.getPlayerId.equals(localPlayerId)) {
          Diagnostics.noticed(NoticedKind.Refused, 2)
          addToInventory(new Item(packet.getItemId, packet.getX, packet.getY, packet.getItemType))
          if (packet.getItemType == ItemType.Star) {
            // The server didn't take the teleport: back to where it has us
            localPosition.set(new Position(packet.getX, packet.getY))
            println(s"GameClient: Teleport refused by server, back at (${packet.getX}, ${packet.getY})")
          }
        }

      case _ =>
        // Unknown action
    }
  }

  private def addToInventory(item: Item): Boolean = {
    val deque = inventory.computeIfAbsent(item.itemType.id, _ => new ConcurrentLinkedDeque[Item]())
    deque.add(item)
    true
  }

  def useItem(itemTypeId: Byte): Unit = {
    // Between two zones of the MMO's world, nothing is used (ZoneChange)
    if (inNeitherZone) return
    val deque = inventory.get(itemTypeId)
    if (deque == null || deque.isEmpty) {
      return
    }

    // A star lands on the cell the server will check it against (Teleport), so it can't show a
    // teleport the server then undoes. Nowhere to go keeps the star, and so does being held: a
    // freeze or a root keeps us where we are, a star's jump as much as a step.
    var starTarget: Position = null
    // An arrow is loosed from where we stand toward where we aim, and held as a shot is: frozen, phased or in
    // the opening's ceasefire we keep it (the server would only give it back)
    var arrowDx = 0f
    var arrowDy = 0f
    if (itemTypeId == ItemType.Arrow.id) {
      if (isFrozen || isPhased || attacksLocked) return
      val pos = localPosition.get()
      val ax = (mouseWorldX - pos.getX).toFloat
      val ay = (mouseWorldY - pos.getY).toFloat
      val len = Math.sqrt(ax * ax + ay * ay).toFloat
      if (len > 0.01f) { arrowDx = ax / len; arrowDy = ay / len }
      else {
        // The pointer on us: the way we face
        localDirection.get() match {
          case Direction.Up => arrowDy = -1f
          case Direction.Down => arrowDy = 1f
          case Direction.Left => arrowDx = -1f
          case Direction.Right => arrowDx = 1f
        }
      }
    }
    if (itemTypeId == ItemType.Star.id) {
      if (isFrozen || isRooted) return
      val pos = localPosition.get()
      starTarget = Teleport.starTarget(currentWorld.get(), pos.getX, pos.getY, mouseWorldX, mouseWorldY).orNull
      if (starTarget == null) {
        println("GameClient: Nowhere to teleport to!")
        return
      }
    }

    val item = deque.poll()
    if (item == null) return

    // Notify server that item was used
    // For fence and star, send the target cell as coordinates
    val (packetX, packetY) = if (item.itemType == ItemType.Star) {
      (starTarget.getX, starTarget.getY)
    } else if (item.itemType == ItemType.Fence) {
      (Math.round(mouseWorldX).toInt, Math.round(mouseWorldY).toInt)
    } else {
      (item.getCellX, item.getCellY)
    }
    val packet = new ItemPacket(
      sequenceNumber.getAndIncrement(),
      localPlayerId,
      packetX, packetY,
      item.itemType.id,
      item.id,
      ItemAction.USE,
      arrowDx, arrowDy
    )
    send(packet)

    println(s"GameClient: Used item '${item.itemType.name}' (${deque.size()} remaining)")

    val now = System.currentTimeMillis()
    item.itemType match {
      case ItemType.Star =>
        teleportTo(starTarget)
      case ItemType.Gem =>
        fastProjectilesUntil.set(now + Constants.GEM_DURATION_MS)
      case ItemType.Shield =>
        shieldUntil.set(now + Constants.SHIELD_DURATION_MS)
      case ItemType.Heart =>
        // Server heals
      case ItemType.Fence =>
        // Server handles
      case ItemType.BloodDrop =>
        // The server heals us by what we deal; we draw it on us meanwhile
        lifeStealUntil.set(now + Constants.LIFESTEAL_DURATION_MS)
      case ItemType.Cross =>
        // The server heals, and says where it was held up (a USE), which is where its light is drawn
      case ItemType.Arrow =>
        // The server looses it, and we hear of it as any shot of ours (its SPAWN): we draw ourselves loosing it
        attacked(arrowDx, arrowDy)
      case _ =>
    }
  }

  /** We used this item `agoMs` ago, as a recording says (the USE we sent): a replay's (devtools
    * ReplaySession), never the game's. The server says nothing of a use it takes, so without this a
    * replay's inventory only ever grew. Gone already (a copy of the same USE) is nothing. */
  private[client] def replayItemUsed(itemTypeId: Byte, itemId: Int, agoMs: Long): Unit = {
    val deque = inventory.get(itemTypeId)
    if (deque == null || !deque.removeIf(_.id == itemId)) return
    val at = System.currentTimeMillis() - agoMs
    if (itemTypeId == ItemType.Gem.id) fastProjectilesUntil.set(at + Constants.GEM_DURATION_MS)
    else if (itemTypeId == ItemType.Shield.id) shieldUntil.set(at + Constants.SHIELD_DURATION_MS)
    else if (itemTypeId == ItemType.BloodDrop.id) lifeStealUntil.set(at + Constants.LIFESTEAL_DURATION_MS)
  }

  def getItems: ConcurrentHashMap[Int, Item] = items

  def getItemCount(itemTypeId: Byte): Int = {
    val deque = inventory.get(itemTypeId)
    if (deque == null) 0 else deque.size()
  }

  def getInventoryCount: Int = {
    var sum = 0
    val iter = inventory.values().iterator()
    while (iter.hasNext) sum += iter.next().size()
    sum
  }

  /** Do we carry as many items as the server lets anyone (Constants.MAX_INVENTORY_SIZE)? Then it
    * gives us nothing more until we use one. */
  def isInventoryFull: Boolean = getInventoryCount >= Constants.MAX_INVENTORY_SIZE

  /** Does an item lie within our reach, measured as the server measures it (ItemManager: within
    * Constants.ITEM_PICKUP_RADIUS of our cell)? With room for it, it is on its way to us. */
  def itemWithinReach: Boolean = {
    val pos = localPosition.get()
    val reach = Constants.ITEM_PICKUP_RADIUS * Constants.ITEM_PICKUP_RADIUS
    val iter = items.values().iterator()
    while (iter.hasNext) {
      val item = iter.next()
      val dx = item.getCellX - pos.getX
      val dy = item.getCellY - pos.getY
      if (dx * dx + dy * dy <= reach) return true
    }
    false
  }

}
