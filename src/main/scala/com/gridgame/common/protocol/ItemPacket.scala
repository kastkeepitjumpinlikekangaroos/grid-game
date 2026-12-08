package com.gridgame.common.protocol

import com.gridgame.common.Constants
import com.gridgame.common.model.ItemType

import java.util.UUID

object ItemAction {
  val SPAWN: Byte = 0
  val PICKUP: Byte = 1
  val INVENTORY: Byte = 2
  val USE: Byte = 3
  // Server -> the player whose USE it refused: the item is back in their inventory, and (x, y)
  // is where the server has them, to undo what the client already did (a star's teleport)
  val USE_REJECTED: Byte = 4
  // (USE from the server, to whoever is in sight: someone used the item where (x, y) says, as a bot's use
  // always was told and a cross's heal is told, for every client to draw it there)
}

class ItemPacket(
    sequenceNumber: Int,
    playerId: UUID,
    timestamp: Int,
    val x: Int,
    val y: Int,
    val itemTypeId: Byte,
    val itemId: Int,
    val action: Byte,
    // Which way an arrow is loosed (a USE of ItemType.Arrow: the world's own axes, a unit heading from
    // where its user stands toward where they aim); nought otherwise
    val aimDx: Float,
    val aimDy: Float
) extends Packet(PacketType.ITEM_UPDATE, sequenceNumber, playerId, timestamp) {

  def this(sequenceNumber: Int, playerId: UUID, timestamp: Int, x: Int, y: Int, itemTypeId: Byte,
           itemId: Int, action: Byte) = {
    this(sequenceNumber, playerId, timestamp, x, y, itemTypeId, itemId, action, 0f, 0f)
  }

  def this(sequenceNumber: Int, playerId: UUID, x: Int, y: Int, itemTypeId: Byte,
           itemId: Int, action: Byte) = {
    this(sequenceNumber, playerId, Packet.getCurrentTimestamp, x, y, itemTypeId,
         itemId, action, 0f, 0f)
  }

  /** A USE aimed along (aimDx, aimDy): an arrow's. */
  def this(sequenceNumber: Int, playerId: UUID, x: Int, y: Int, itemTypeId: Byte,
           itemId: Int, action: Byte, aimDx: Float, aimDy: Float) = {
    this(sequenceNumber, playerId, Packet.getCurrentTimestamp, x, y, itemTypeId,
         itemId, action, aimDx, aimDy)
  }

  def getX: Int = x

  def getY: Int = y

  def getItemTypeId: Byte = itemTypeId

  def getItemType: ItemType = ItemType.fromId(itemTypeId)

  def getItemId: Int = itemId

  def getAction: Byte = action
  def getAimDx: Float = aimDx
  def getAimDy: Float = aimDy

  override def serialize(): Array[Byte] = {
    val buffer = SerializeUtil.acquireBuffer()

    // [0] Packet Type
    buffer.put(packetType.id)

    // [1-4] Sequence Number
    buffer.putInt(sequenceNumber)

    // [5-20] Player UUID
    buffer.putLong(playerId.getMostSignificantBits)
    buffer.putLong(playerId.getLeastSignificantBits)

    // [21-24] X (int)
    buffer.putInt(x)

    // [25-28] Y (int)
    buffer.putInt(y)

    // [29-32] Color RGB (derived from item type, for protocol compatibility)
    buffer.putInt(getItemType.colorRGB)

    // [33-36] Timestamp
    buffer.putInt(timestamp)

    // [37-40] Item ID
    buffer.putInt(itemId)

    // [41] Action
    buffer.put(action)

    // [42] Item Type ID
    buffer.put(itemTypeId)

    // [43-46] [47-50] Which way an arrow is loosed (a unit heading of the world's), nought for anything else
    buffer.putFloat(aimDx)
    buffer.putFloat(aimDy)

    // [51-63] Reserved (13 bytes)
    buffer.put(new Array[Byte](13))

    buffer.array().clone()
  }

  override def toString: String = {
    val actionStr = action match {
      case ItemAction.SPAWN => "SPAWN"
      case ItemAction.PICKUP => "PICKUP"
      case ItemAction.INVENTORY => "INVENTORY"
      case ItemAction.USE => "USE"
      case ItemAction.USE_REJECTED => "USE_REJECTED"
      case _ => "UNKNOWN"
    }
    s"ItemPacket{seq=$sequenceNumber, player=${playerId.toString.substring(0, 8)}, type=${getItemType.name}, pos=($x, $y), itemId=$itemId, action=$actionStr}"
  }
}
