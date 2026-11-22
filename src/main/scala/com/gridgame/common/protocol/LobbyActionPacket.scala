package com.gridgame.common.protocol

import com.gridgame.common.Constants

import java.util.UUID

object LobbyAction {
  val CREATE: Byte = 0
  val JOIN: Byte = 1
  val LEAVE: Byte = 2
  val START: Byte = 3
  val LIST_REQUEST: Byte = 4
  val LIST_ENTRY: Byte = 5
  val LIST_END: Byte = 6
  val JOINED: Byte = 7
  val PLAYER_JOINED: Byte = 8
  val PLAYER_LEFT: Byte = 9
  val GAME_STARTING: Byte = 10
  val LOBBY_CLOSED: Byte = 11
  val CONFIG_UPDATE: Byte = 12
  val CHARACTER_SELECT: Byte = 13
  val ADD_BOT: Byte = 14
  val REMOVE_BOT: Byte = 15
  val PRACTICE_START: Byte = 16
  // Server -> client: a CREATE / JOIN / PRACTICE_START did nothing; lobbyStatus holds a LobbyFailure code.
  val ACTION_FAILED: Byte = 17
  // Server -> joiner: one lobby member (lobbyName = name), sent for every member, the joiner
  // included, in the order teams are dealt. Unlike PLAYER_JOINED it isn't news to announce.
  val MEMBER: Byte = 18
  // Client -> server: put me in the MMO's world (characterId = the character to play), which is
  // opened if nobody is in it. The answer is a JOINED and a GAME_STARTING, then the world as a
  // rejoin is sent a match (design/mmo.md), or an ACTION_FAILED.
  val MMO_JOIN: Byte = 19
}

/** Why a lobby request failed, carried in the lobbyStatus byte of an ACTION_FAILED reply. */
object LobbyFailure {
  val RATE_LIMITED: Byte = 1
  val LOBBY_FULL: Byte = 2
  val NOT_JOINABLE: Byte = 3 // closed, or its match already started
  val SERVER_FULL: Byte = 4
  val ALREADY_IN_LOBBY: Byte = 5
  val INVALID_NAME: Byte = 6
  /** The MMO's hub is full: everyone comes into the world there, so nobody can (design/mmo.md, *A
    * zone's seats*: until a full zone has a second copy, a queue at the door). */
  val HUB_FULL: Byte = 7
}

/**
 * 64-byte lobby action packet.
 * Layout:
 * [0] type=0x09, [1-4] seq, [5-20] playerUUID,
 * [21] action, [22-23] lobbyId (short), [24] mapIndex, [25] durationMinutes,
 * [26] playerCount, [27] maxPlayers, [28] lobbyStatus,
 * [29-52] lobbyName (24 bytes UTF-8), [53-63] reserved
 */
class LobbyActionPacket(
    sequenceNumber: Int,
    playerId: UUID,
    timestamp: Int,
    val action: Byte,
    val lobbyId: Short = 0,
    val mapIndex: Byte = 0,
    val durationMinutes: Byte = 5,
    val playerCount: Byte = 0,
    val maxPlayers: Byte = Constants.MAX_LOBBY_PLAYERS.toByte,
    val lobbyStatus: Byte = 0,
    val lobbyName: String = "",
    val characterId: Byte = 0,
    val gameMode: Byte = 0,
    val teamSize: Byte = 2
) extends Packet(PacketType.LOBBY_ACTION, sequenceNumber, playerId, timestamp) {

  def this(sequenceNumber: Int, playerId: UUID, action: Byte) = {
    this(sequenceNumber, playerId, Packet.getCurrentTimestamp, action)
  }

  def this(sequenceNumber: Int, playerId: UUID, action: Byte, lobbyId: Short) = {
    this(sequenceNumber, playerId, Packet.getCurrentTimestamp, action, lobbyId)
  }

  def this(sequenceNumber: Int, playerId: UUID, action: Byte, lobbyId: Short,
           mapIndex: Byte, durationMinutes: Byte, playerCount: Byte, maxPlayers: Byte,
           lobbyStatus: Byte, lobbyName: String) = {
    this(sequenceNumber, playerId, Packet.getCurrentTimestamp, action, lobbyId,
         mapIndex, durationMinutes, playerCount, maxPlayers, lobbyStatus, lobbyName)
  }

  def getAction: Byte = action
  def getLobbyId: Short = lobbyId
  def getMapIndex: Byte = mapIndex
  def getDurationMinutes: Byte = durationMinutes
  def getPlayerCount: Byte = playerCount
  def getMaxPlayers: Byte = maxPlayers
  def getLobbyStatus: Byte = lobbyStatus
  def getLobbyName: String = lobbyName
  def getCharacterId: Byte = characterId
  def getGameMode: Byte = gameMode
  def getTeamSize: Byte = teamSize

  override def serialize(): Array[Byte] = {
    val buffer = SerializeUtil.acquireBuffer()

    // [0] Packet Type
    buffer.put(packetType.id)

    // [1-4] Sequence Number
    buffer.putInt(sequenceNumber)

    // [5-20] Player ID (UUID)
    buffer.putLong(playerId.getMostSignificantBits)
    buffer.putLong(playerId.getLeastSignificantBits)

    // [21] Action
    buffer.put(action)

    // [22-23] Lobby ID
    buffer.putShort(lobbyId)

    // [24] Map Index
    buffer.put(mapIndex)

    // [25] Duration Minutes
    buffer.put(durationMinutes)

    // [26] Player Count
    buffer.put(playerCount)

    // [27] Max Players
    buffer.put(maxPlayers)

    // [28] Lobby Status
    buffer.put(lobbyStatus)

    // [29-52] Lobby Name (24 bytes)
    SerializeUtil.putText(buffer, lobbyName, Constants.MAX_LOBBY_NAME_LEN)

    // [53] Character ID
    buffer.put(characterId)

    // [54] Game Mode
    buffer.put(gameMode)

    // [55] Team Size
    buffer.put(teamSize)

    // [56-63] Reserved (8 bytes)
    buffer.put(new Array[Byte](8))

    buffer.array().clone()
  }
}
