package com.gridgame.common.protocol

import com.gridgame.common.model.Position

import java.util.UUID

/**
 * A player's step, as a world told by range tells of one (server -> client, in a tick's datagram
 * only; design/mmo.md, *A step is eleven bytes*): where the player is now, and nothing else about
 * them, which is all a step changes. Who it is about is their `alias`, the short number the world
 * has for them while they are in it, which every full update about them carries (PLAYER_UPDATE's
 * bytes [33-36]): a client that hasn't had one yet can't place the step and drops it, and the
 * state that names them comes again within moments.
 *
 * It has two forms. In a datagram it is [[PlayerStepPacket.ShortSize]] bytes
 * ([[PlayerStepPacket.short]]), a sixth of an update; everywhere else — a recording, a test — it is
 * a packet like any other, laid out as the position-carrying ones are:
 *
 * {{{
 * as a packet (64 bytes)                in a datagram (11 bytes)
 * [0]     0x18                          [0]     0x18
 * [1-4]   sequence number               [1-4]   sequence number
 * [5-20]  zeros (no player id)          [5-6]   alias
 * [21-24] x                             [7-8]   x
 * [25-28] y                             [9-10]  y
 * [29-32] alias
 * }}}
 */
class PlayerStepPacket(sequenceNumber: Int, val alias: Int, val position: Position)
    extends Packet(PacketType.PLAYER_STEP, sequenceNumber, PlayerStepPacket.Nobody, 0) {

  def getAlias: Int = alias
  def getPosition: Position = position

  override def serialize(): Array[Byte] = {
    val buffer = SerializeUtil.acquireBuffer()
    buffer.put(packetType.id)
    buffer.putInt(sequenceNumber)
    buffer.putLong(0L)
    buffer.putLong(0L)
    buffer.putInt(position.getX)
    buffer.putInt(position.getY)
    buffer.putInt(alias)
    buffer.put(new Array[Byte](31))
    buffer.array().clone()
  }

  override def toString: String = s"PlayerStepPacket{seq=$sequenceNumber, alias=$alias, position=$position}"
}

object PlayerStepPacket {
  /** A step's bytes in a datagram. */
  val ShortSize = 11
  /** The most an alias, or a place along either axis, can be: two bytes of each. */
  val MaxAlias = 0xFFFF
  val MaxPlace = 0xFFFF

  private val Nobody = new UUID(0L, 0L)
  private val Type: Byte = PacketType.PLAYER_STEP.id

  /** A step as it goes in a datagram: packet `sequenceNumber`, the player the world calls `alias`
    * now at (x, y). */
  def short(sequenceNumber: Int, alias: Int, x: Int, y: Int): Array[Byte] = {
    val b = new Array[Byte](ShortSize)
    b(0) = Type
    b(1) = (sequenceNumber >>> 24).toByte
    b(2) = (sequenceNumber >>> 16).toByte
    b(3) = (sequenceNumber >>> 8).toByte
    b(4) = sequenceNumber.toByte
    b(5) = (alias >>> 8).toByte
    b(6) = alias.toByte
    b(7) = (x >>> 8).toByte
    b(8) = x.toByte
    b(9) = (y >>> 8).toByte
    b(10) = y.toByte
    b
  }

  /** How many bytes the datagram entry starting with `first` is: a step's eleven, or a packet's 64. */
  def entrySize(first: Byte): Int = if (first == Type) ShortSize else com.gridgame.common.Constants.PACKET_PAYLOAD_SIZE

  /**
   * The 64 bytes of the packet a datagram's short step is, as [[PlayerStepPacket.serialize]] writes
   * one: from there on it is read, recorded and handled as any packet is. `data(from)` is its first
   * byte.
   */
  def expand(data: Array[Byte], from: Int): Array[Byte] = {
    val out = new Array[Byte](com.gridgame.common.Constants.PACKET_PAYLOAD_SIZE)
    System.arraycopy(data, from, out, 0, 5)          // type, sequence number
    out(23) = data(from + 7); out(24) = data(from + 8)   // x, the low half of an int
    out(27) = data(from + 9); out(28) = data(from + 10)  // y
    out(31) = data(from + 5); out(32) = data(from + 6)   // alias
    out
  }
}
