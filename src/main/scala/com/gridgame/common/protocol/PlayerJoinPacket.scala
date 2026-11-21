package com.gridgame.common.protocol

import com.gridgame.common.Constants
import com.gridgame.common.model.Position

import java.util.UUID

class PlayerJoinPacket(
    sequenceNumber: Int,
    playerId: UUID,
    timestamp: Int,
    val position: Position,
    val colorRGB: Int,
    val playerName: String,
    val health: Int = 100,
    val characterId: Byte = 0,
    val teamId: Byte = 0
) extends Packet(PacketType.PLAYER_JOIN, sequenceNumber, playerId, timestamp) {

  private val _playerName: String = if (playerName != null) playerName else "Player"

  def this(sequenceNumber: Int, playerId: UUID, position: Position, colorRGB: Int, playerName: String) = {
    this(sequenceNumber, playerId, Packet.getCurrentTimestamp, position, colorRGB, playerName, 100, 0.toByte, 0.toByte)
  }

  def this(sequenceNumber: Int, playerId: UUID, position: Position, colorRGB: Int, playerName: String, health: Int) = {
    this(sequenceNumber, playerId, Packet.getCurrentTimestamp, position, colorRGB, playerName, health, 0.toByte, 0.toByte)
  }

  def this(sequenceNumber: Int, playerId: UUID, position: Position, colorRGB: Int, playerName: String, health: Int, characterId: Byte) = {
    this(sequenceNumber, playerId, Packet.getCurrentTimestamp, position, colorRGB, playerName, health, characterId, 0.toByte)
  }

  def this(sequenceNumber: Int, playerId: UUID, position: Position, colorRGB: Int, playerName: String, health: Int, characterId: Byte, teamId: Byte) = {
    this(sequenceNumber, playerId, Packet.getCurrentTimestamp, position, colorRGB, playerName, health, characterId, teamId)
  }

  def getPosition: Position = position

  def getColorRGB: Int = colorRGB

  def getPlayerName: String = _playerName

  def getHealth: Int = health

  def getCharacterId: Byte = characterId

  def getTeamId: Byte = teamId

  /** In a world told by range (PlayerJoinPacket.inWorld), the player's kills and deaths there so
    * far: read only of a join such a world sent. Any other join's timestamp is the time. */
  def getKills: Int = (timestamp >>> 16) & 0xFFFF
  def getDeaths: Int = timestamp & 0xFFFF

  override def serialize(): Array[Byte] = {
    val buffer = SerializeUtil.acquireBuffer()

    // [0] Packet Type
    buffer.put(packetType.id)

    // [1-4] Sequence Number
    buffer.putInt(sequenceNumber)

    // [5-20] Player ID (UUID = 2 longs)
    buffer.putLong(playerId.getMostSignificantBits)
    buffer.putLong(playerId.getLeastSignificantBits)

    // [21-24] X Position
    buffer.putInt(position.getX)

    // [25-28] Y Position
    buffer.putInt(position.getY)

    // [29-32] Color RGB
    buffer.putInt(colorRGB)

    // [33-36] Timestamp
    buffer.putInt(timestamp)

    // [37-57] Player name (max 21 bytes)
    SerializeUtil.putText(buffer, _playerName, 21)

    // [58] Team ID
    buffer.put(teamId)

    // [59] Character ID
    buffer.put(characterId)

    // [60-63] Health
    buffer.putInt(health)

    buffer.array().clone()
  }

  override def toString: String = {
    s"PlayerJoinPacket{seq=$sequenceNumber, playerId=${playerId.toString.substring(0, 8)}, name='${_playerName}', position=$position, color=0x${colorRGB.toHexString.toUpperCase}, health=$health}"
  }
}

object PlayerJoinPacket {
  /**
   * Who a player of a world told by range is (the MMO's: design/mmo.md, *Told only what is near*),
   * as everyone they come into sight of is told, again and again: a join with their kills and deaths
   * so far where its timestamp goes ([33-36], which nothing reads: the high half the kills, the low
   * the deaths, 65,535 at most each). Nobody there hears every kill, so nobody could count them.
   */
  def inWorld(sequenceNumber: Int, playerId: UUID, position: Position, colorRGB: Int, playerName: String,
              health: Int, characterId: Byte, teamId: Byte, kills: Int, deaths: Int): PlayerJoinPacket =
    new PlayerJoinPacket(sequenceNumber, playerId,
      (Math.max(0, Math.min(0xFFFF, kills)) << 16) | Math.max(0, Math.min(0xFFFF, deaths)),
      position, colorRGB, playerName, health, characterId, teamId)
}
