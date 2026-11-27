package com.gridgame.common.protocol

import java.nio.ByteBuffer
import java.util.UUID

/**
 * The map the match is played on, as a file under worlds/ (a zone of the MMO's world with its folder:
 * realm/cinderlands_tavern.json). The name's first 27 bytes are where they always were, [37-63], all
 * an older client reads of it; the rest of a longer one is in [5-32], the player's id, the position
 * and the colour, which a world's info never used and every server before 2026-11-27 sent as zeros.
 * A name of 27 bytes or fewer is written exactly as it always was. With room for 27 alone, the
 * taverns of the Archipelago, the Necropolis and the Cinderlands were cut short
 * ("realm/cinderlands_tavern.js"), and the client, rightly refusing a name it didn't know, was put
 * in an empty world.
 */
class WorldInfoPacket(
    sequenceNumber: Int,
    timestamp: Int,
    val worldFile: String
) extends Packet(PacketType.WORLD_INFO, sequenceNumber, new UUID(0, 0), timestamp) {

  private val _worldFile: String = if (worldFile != null) worldFile else ""

  def this(sequenceNumber: Int, worldFile: String) = {
    this(sequenceNumber, Packet.getCurrentTimestamp, worldFile)
  }

  def getWorldFile: String = _worldFile

  override def serialize(): Array[Byte] = {
    // The name as far as its last whole character within the 55 bytes, then zeros
    val name = ByteBuffer.allocate(WorldInfoPacket.NameBytes)
    SerializeUtil.putText(name, _worldFile, WorldInfoPacket.NameBytes)

    val buffer = SerializeUtil.acquireBuffer()

    // [0] Packet Type
    buffer.put(packetType.id)

    // [1-4] Sequence Number
    buffer.putInt(sequenceNumber)

    // [5-32] The rest of a name longer than 27 bytes (zeros for one that isn't)
    buffer.put(name.array(), WorldInfoPacket.HeadBytes, WorldInfoPacket.TailBytes)

    // [33-36] Timestamp
    buffer.putInt(timestamp)

    // [37-63] The name's first 27 bytes
    buffer.put(name.array(), 0, WorldInfoPacket.HeadBytes)

    buffer.array().clone()
  }

  override def toString: String = {
    s"WorldInfoPacket{seq=$sequenceNumber, worldFile='${_worldFile}'}"
  }
}

object WorldInfoPacket {
  /** The name's first bytes, in [37-63]: where they always were. */
  val HeadBytes = 27

  /** The rest of a longer name, in [5-32]. */
  val TailBytes = 28

  /** The longest name it carries, in bytes of UTF-8. */
  val NameBytes: Int = HeadBytes + TailBytes

  /** The name's 55 bytes out of a WORLD_INFO's 64, its head and then its tail (read up to the first zero). */
  private[protocol] def nameBytes(data: Array[Byte]): Array[Byte] = {
    val name = new Array[Byte](NameBytes)
    System.arraycopy(data, 37, name, 0, HeadBytes)
    System.arraycopy(data, 5, name, HeadBytes, TailBytes)
    name
  }
}
