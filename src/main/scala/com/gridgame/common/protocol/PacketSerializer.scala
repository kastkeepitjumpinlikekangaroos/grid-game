package com.gridgame.common.protocol

import com.gridgame.common.Constants
import com.gridgame.common.model.Direction
import com.gridgame.common.model.Position

import java.nio.ByteBuffer
import java.nio.ByteOrder
import java.nio.charset.StandardCharsets
import java.util.UUID

object PacketSerializer {

  def deserialize(data: Array[Byte]): Packet = {
    if (data == null || data.length != Constants.PACKET_PAYLOAD_SIZE) {
      throw new IllegalArgumentException(
        s"Invalid packet size: expected ${Constants.PACKET_PAYLOAD_SIZE} bytes, got ${if (data != null) data.length else 0}"
      )
    }

    val buffer = ByteBuffer.wrap(data)
    buffer.order(ByteOrder.BIG_ENDIAN)

    // [0] Packet Type
    val typeId = buffer.get()
    val packetType = PacketType.fromId(typeId)

    // [1-4] Sequence Number
    val sequenceNumber = buffer.getInt()

    // [5-20] Player ID (UUID)
    val mostSigBits = buffer.getLong()
    val leastSigBits = buffer.getLong()
    val playerId = new UUID(mostSigBits, leastSigBits)

    // For PROJECTILE_UPDATE, x/y are floats; for other packets, they're ints
    // We need to handle this differently based on packet type
    packetType match {
      case PacketType.AUTH_REQUEST =>
        // Buffer is at byte 21 (after standard header: type + seq + UUID)
        // [21] Action
        val action = buffer.get()
        if (AuthAction.carriesToken(action)) {
          // [22-53] Refresh token (32 bytes)
          val token = new Array[Byte](Constants.REFRESH_TOKEN_SIZE)
          buffer.get(token)
          new AuthRequestPacket(sequenceNumber, Packet.getCurrentTimestamp, action, "", "", token)
        } else {
          // [22-41] Username (20 bytes)
          val usernameBytes = new Array[Byte](20)
          buffer.get(usernameBytes)
          val username = extractString(usernameBytes)
          // [42-61] Password (20 bytes)
          val passwordBytes = new Array[Byte](20)
          buffer.get(passwordBytes)
          val password = extractString(passwordBytes)
          new AuthRequestPacket(sequenceNumber, Packet.getCurrentTimestamp, action, username, password)
        }

      case PacketType.AUTH_RESPONSE =>
        // Buffer is at byte 21 (after standard header: type + seq + UUID)
        // [21] Success
        val success = buffer.get() != 0
        // [22-37] Assigned UUID (16 bytes)
        val uuidMost = buffer.getLong()
        val uuidLeast = buffer.getLong()
        val assignedUUID = new UUID(uuidMost, uuidLeast)
        // [38-60] Message (23 bytes)
        val msgBytes = new Array[Byte](23)
        buffer.get(msgBytes)
        val message = extractString(msgBytes)
        new AuthResponsePacket(sequenceNumber, Packet.getCurrentTimestamp, success, assignedUUID, message)

      case PacketType.MATCH_HISTORY =>
        val action = buffer.get()
        action match {
          case MatchHistoryAction.ENTRY =>
            val matchId = buffer.getInt()
            val mapIndex = buffer.get()
            val duration = buffer.get()
            val playedAt = buffer.getInt()
            val kills = buffer.getShort()
            val deaths = buffer.getShort()
            val rank = buffer.get()
            val totalPlayers = buffer.get()
            val matchType = buffer.get()
            new MatchHistoryPacket(sequenceNumber, playerId, Packet.getCurrentTimestamp, action,
              matchId, mapIndex, duration, playedAt, kills, deaths, rank, totalPlayers,
              matchType = matchType)

          case MatchHistoryAction.STATS =>
            val totalKills = buffer.getInt()
            val totalDeaths = buffer.getInt()
            val matchesPlayed = buffer.getInt()
            val wins = buffer.getInt()
            val elo = buffer.getShort()
            val oldElo = buffer.getShort()
            new MatchHistoryPacket(sequenceNumber, playerId, Packet.getCurrentTimestamp, action,
              totalKills = totalKills, totalDeaths = totalDeaths,
              matchesPlayed = matchesPlayed, wins = wins, elo = elo, oldElo = oldElo)

          case _ => // QUERY or END
            new MatchHistoryPacket(sequenceNumber, playerId, action)
        }

      case PacketType.LEADERBOARD =>
        val action = buffer.get()
        action match {
          case LeaderboardAction.ENTRY =>
            val rank = buffer.get()
            val elo = buffer.getShort()
            val wins = buffer.getInt()
            val matchesPlayed = buffer.getInt()
            val nameBytes = new Array[Byte](20)
            buffer.get(nameBytes)
            val username = extractString(nameBytes)
            new LeaderboardPacket(sequenceNumber, playerId, Packet.getCurrentTimestamp, action,
              rank, elo, wins, matchesPlayed, username)

          case _ => // QUERY or END
            new LeaderboardPacket(sequenceNumber, playerId, action)
        }

      case PacketType.SESSION_TOKEN =>
        val tokenBytes = new Array[Byte](32)
        buffer.get(tokenBytes)
        new SessionTokenPacket(sequenceNumber, playerId, Packet.getCurrentTimestamp, tokenBytes)

      case PacketType.REFRESH_TOKEN =>
        // [21-52] Refresh token, [53-60] its login's expiry (epoch ms)
        val token = new Array[Byte](Constants.REFRESH_TOKEN_SIZE)
        buffer.get(token)
        val expiresAt = buffer.getLong()
        new RefreshTokenPacket(sequenceNumber, playerId, Packet.getCurrentTimestamp, token, expiresAt)

      case PacketType.SESSION_END =>
        // [21] Reason
        new SessionEndPacket(sequenceNumber, playerId, Packet.getCurrentTimestamp, buffer.get())

      case PacketType.COOLDOWN_RESET =>
        // [21] Action, [22-25] the reset's own cooldown left on the server (REJECTED)
        val action = buffer.get()
        val msLeft = buffer.getInt()
        new CooldownResetPacket(sequenceNumber, playerId, Packet.getCurrentTimestamp, action, msLeft)

      case PacketType.QUEST =>
        // [21] Action, [22] the quest, [23] its state, [24-25] its kills, [26] what changed or why
        // refused, [27-42] an escort's giver's id here (zero: none)
        val action = buffer.get()
        val quest = buffer.get() & 0xFF
        val state = buffer.get()
        val progress = buffer.getShort() & 0xFFFF
        val word = buffer.get()
        val escortMsb = buffer.getLong()
        val escortLsb = buffer.getLong()
        if (!QuestAction.isOne(action)) throw new IllegalArgumentException(s"Unknown quest action: $action")
        val escortId = if (escortMsb == 0L && escortLsb == 0L) null else new UUID(escortMsb, escortLsb)
        new QuestPacket(sequenceNumber, playerId, Packet.getCurrentTimestamp, action, quest, state, progress, word, escortId)

      case PacketType.GOLD =>
        // [21] Action, [22] its word, [23-26] the chest, [27-30] the purse (a BUY's or a DRINK's price),
        // [31-34] the amount, [35-38] where, [39] the item bought, asked for or refused (or the drink),
        // [40-43] how long a drinker is drunk for now (or a hire has left), [44-59] the townsperson asked for, or
        // the hireling, [60] the hireling's place in their hirer's party (or a pet's place), [61-63] a player's pets
        val action = buffer.get()
        val word = buffer.get()
        val chest = buffer.getInt()
        val total = buffer.getInt()
        val amount = buffer.getInt()
        val x = buffer.getShort() & 0xFFFF
        val y = buffer.getShort() & 0xFFFF
        val item = buffer.get()
        val drunkMs = buffer.getInt()
        val whoMsb = buffer.getLong()
        val whoLsb = buffer.getLong()
        val place = buffer.get()
        val pets = ((buffer.get() & 0xFF) << 16) | ((buffer.get() & 0xFF) << 8) | (buffer.get() & 0xFF)
        if (!GoldAction.isOne(action)) throw new IllegalArgumentException(s"Unknown gold action: $action")
        val who = if (whoMsb == 0L && whoLsb == 0L) null else new UUID(whoMsb, whoLsb)
        new GoldPacket(sequenceNumber, playerId, Packet.getCurrentTimestamp, action, word, chest, total, amount, x, y, item, drunkMs, who, place,
          pets)

      case PacketType.PROBLEM_REPORT =>
        // [21] Action, [22-37] the report's id, then what the action carries (ProblemReportPacket)
        val action = buffer.get()
        val reportId = ProblemReportPacket.idFrom(buffer.getLong(), buffer.getLong())
        action match {
          case ProblemReportAction.BEGIN =>
            val size = buffer.getInt()
            val crc = buffer.getInt()
            val matchId = ProblemReportPacket.idFrom(buffer.getLong(), buffer.getLong())
            val kind = buffer.get()
            new ProblemReportPacket(sequenceNumber, playerId, Packet.getCurrentTimestamp, action, reportId,
              size = size, crc = crc, matchId = matchId, kind = kind)
          case ProblemReportAction.READY =>
            val ticket = new Array[Byte](ProblemReportPacket.TicketSize)
            buffer.get(ticket)
            new ProblemReportPacket(sequenceNumber, playerId, Packet.getCurrentTimestamp, action, reportId, ticket = ticket)
          case ProblemReportAction.REFUSED =>
            val reason = buffer.get()
            val retryAfter = buffer.getInt()
            new ProblemReportPacket(sequenceNumber, playerId, Packet.getCurrentTimestamp, action, reportId,
              reason = reason, retryAfterSeconds = retryAfter)
          case ProblemReportAction.ACCEPTED =>
            val codeBytes = new Array[Byte](ProblemReportPacket.CodeSize)
            buffer.get(codeBytes)
            new ProblemReportPacket(sequenceNumber, playerId, Packet.getCurrentTimestamp, action, reportId,
              code = extractString(codeBytes))
          case ProblemReportAction.FAILED =>
            new ProblemReportPacket(sequenceNumber, playerId, Packet.getCurrentTimestamp, action, reportId, reason = buffer.get())
          case _ =>
            // An action this side doesn't know: what it carries is dropped, and its handler ignores it
            new ProblemReportPacket(sequenceNumber, playerId, Packet.getCurrentTimestamp, action, reportId)
        }

      case PacketType.MATCH_ASSIGN =>
        MatchAssignPacket.read(sequenceNumber, playerId, buffer)

      case PacketType.ARENA =>
        // [21] Action, [22-25] four small fields, [26-37] three numbers, [38-58] a name, [59] a fifth (ArenaPacket)
        ArenaPacket.read(sequenceNumber, playerId, buffer)

      case PacketType.PARTY =>
        // [21] Action, [22-37] whom, [38-58] a name, [59-62] four small fields (PartyPacket)
        PartyPacket.read(sequenceNumber, playerId, buffer)

      case PacketType.RANKED_QUEUE =>
        val action = buffer.get()
        val characterId = buffer.get()
        val queueSize = buffer.get()
        val elo = buffer.getShort()
        val waitTimeSeconds = buffer.getInt()
        val lobbyId = buffer.getShort()
        val mapIndex = buffer.get()
        val durationMinutes = buffer.get()
        val playerCount = buffer.get()
        val maxPlayers = buffer.get()
        val nameBytes = new Array[Byte](Constants.MAX_LOBBY_NAME_LEN)
        buffer.get(nameBytes)
        val lobbyName = extractString(nameBytes)
        val mode = buffer.get() // [60] mode
        buffer.get(new Array[Byte](3)) // reserved
        new RankedQueuePacket(sequenceNumber, playerId, Packet.getCurrentTimestamp, action,
          characterId, queueSize, elo, waitTimeSeconds, lobbyId, mapIndex, durationMinutes,
          playerCount, maxPlayers, lobbyName, mode)

      case PacketType.LOBBY_ACTION =>
        // Custom layout from byte 21 onward (no standard x/y/color/timestamp)
        val action = buffer.get()
        val lobbyId = buffer.getShort()
        val mapIndex = buffer.get()
        val durationMinutes = buffer.get()
        val playerCount = buffer.get()
        val maxPlayers = buffer.get()
        val lobbyStatus = buffer.get()
        val nameBytes = new Array[Byte](Constants.MAX_LOBBY_NAME_LEN)
        buffer.get(nameBytes)
        val lobbyName = extractString(nameBytes)
        val characterId = buffer.get()
        val gameMode = buffer.get()
        val teamSize = buffer.get()
        new LobbyActionPacket(sequenceNumber, playerId, Packet.getCurrentTimestamp, action, lobbyId,
          mapIndex, durationMinutes, playerCount, maxPlayers, lobbyStatus, lobbyName, characterId, gameMode, teamSize)

      case PacketType.GAME_EVENT =>
        // Custom layout from byte 21 onward (no standard x/y/color/timestamp)
        val eventType = buffer.get()
        val gameId = buffer.getShort()
        val remainingSeconds = buffer.getInt()
        val kills = buffer.getShort()
        val deaths = buffer.getShort()
        val targetMost = buffer.getLong()
        val targetLeast = buffer.getLong()
        val targetId = if (targetMost != 0L || targetLeast != 0L) {
          new UUID(targetMost, targetLeast)
        } else {
          null
        }
        val openingMs = buffer.getInt()
        val openingRules = buffer.get()
        val rank = buffer.get()
        val spawnX = buffer.getShort()
        val spawnY = buffer.getShort()
        val teamId = buffer.get()
        new GameEventPacket(sequenceNumber, playerId, Packet.getCurrentTimestamp, eventType, gameId,
          remainingSeconds, kills, deaths, targetId, rank, spawnX, spawnY, teamId, openingMs, openingRules)

      case PacketType.CHAT_MESSAGE =>
        val scope = buffer.get()
        val msgBytes = new Array[Byte](Constants.MAX_CHAT_MESSAGE_LEN)
        buffer.get(msgBytes)
        val message = extractString(msgBytes)
        new ChatMessagePacket(sequenceNumber, playerId, Packet.getCurrentTimestamp, scope, message)

      case PacketType.PROJECTILE_UPDATE =>
        // [21-24] X Position (as float)
        val x = buffer.getFloat()
        // [25-28] Y Position (as float)
        val y = buffer.getFloat()
        // [29-32] Color RGB
        val colorRGB = buffer.getInt()
        // [33-36] Timestamp
        val timestamp = buffer.getInt()
        // [37-63] Payload (27 bytes)
        val payload = new Array[Byte](27)
        buffer.get(payload)
        // Payload: [0-3] projectile ID, [4-5] dx, [6-7] dy, [8] action, [9-24] target UUID
        val payloadBuffer = ByteBuffer.wrap(payload).order(ByteOrder.BIG_ENDIAN)
        val projectileId = payloadBuffer.getInt
        val dxShort = payloadBuffer.getShort()
        val dyShort = payloadBuffer.getShort()
        val dx = dxShort / 32767.0f
        val dy = dyShort / 32767.0f
        val action = payloadBuffer.get()
        val targetMostSig = payloadBuffer.getLong
        val targetLeastSig = payloadBuffer.getLong
        val targetId = if (targetMostSig != 0L || targetLeastSig != 0L) {
          new UUID(targetMostSig, targetLeastSig)
        } else {
          null
        }
        // [25] charge level (absolute byte [62])
        val chargeLevel = payloadBuffer.get()
        // [26] projectile type (absolute byte [63])
        val projectileType = payloadBuffer.get()
        new ProjectilePacket(
          sequenceNumber, playerId, timestamp, x, y, colorRGB,
          projectileId, dx, dy, action, targetId, chargeLevel, projectileType
        )

      case _ =>
        // [21-24] X Position (as int)
        val x = buffer.getInt()
        // [25-28] Y Position (as int)
        val y = buffer.getInt()
        // [29-32] Color RGB
        val colorRGB = buffer.getInt()
        // [33-36] Timestamp
        val timestamp = buffer.getInt()
        // [37-63] Payload (27 bytes)
        val payload = new Array[Byte](27)
        buffer.get(payload)

        packetType match {
          case PacketType.PLAYER_JOIN =>
            // Name is in payload bytes 0-20 (21 bytes), teamId in byte 21, characterId in byte 22, health in bytes 23-26
            val nameBytes = payload.take(21)
            val playerName = extractString(nameBytes)
            val joinTeamId = payload(21)
            val characterId = payload(22)
            val healthBuffer = ByteBuffer.wrap(payload, 23, 4).order(ByteOrder.BIG_ENDIAN)
            val health = healthBuffer.getInt
            val joinPosition = try {
              new Position(x, y)
            } catch {
              case _: IllegalArgumentException => new Position(0, 0)
            }
            new PlayerJoinPacket(sequenceNumber, playerId, timestamp, joinPosition, colorRGB, playerName, health, characterId, joinTeamId)

          case PacketType.PLAYER_UPDATE =>
            // Health is in payload bytes 0-3, chargeLevel is payload byte 4, effectFlags is payload byte 5, characterId is payload byte 6, teamId is payload byte 7
            val healthBuffer = ByteBuffer.wrap(payload, 0, 4).order(ByteOrder.BIG_ENDIAN)
            val health = healthBuffer.getInt
            val chargeLevel = payload(4) & 0xFF
            val effectFlags = payload(5) & 0xFF
            val characterId = payload(6)
            val updateTeamId = payload(7)
            val serverMoves = ByteBuffer.wrap(payload, 8, 4).order(ByteOrder.BIG_ENDIAN).getInt
            // payload byte 12 is absolute [49], 13-14 is [50-51], 15 is [52], 16-17 is [53-54],
            // 18-21 is [55-58], 22-23 is [59-60], 24-26 is [61-63]
            val effectFlags2 = payload(12) & 0xFF
            val aimAngle = ByteBuffer.wrap(payload, 13, 2).order(ByteOrder.BIG_ENDIAN).getShort & 0xFFFF
            val slowPercent = payload(15) & 0xFF
            val barrierMs = ByteBuffer.wrap(payload, 16, 2).order(ByteOrder.BIG_ENDIAN).getShort & 0xFFFF
            val knockbacks = ByteBuffer.wrap(payload, 18, 4).order(ByteOrder.BIG_ENDIAN).getInt
            val speedBoostMs = ByteBuffer.wrap(payload, 22, 2).order(ByteOrder.BIG_ENDIAN).getShort & 0xFFFF
            val heldMs = PlayerUpdatePacket.decodeEffectMs(payload(24))
            val rootedMs = PlayerUpdatePacket.decodeEffectMs(payload(25))
            val slowedMs = PlayerUpdatePacket.decodeEffectMs(payload(26))
            val updatePosition = try {
              new Position(x, y)
            } catch {
              case _: IllegalArgumentException => new Position(0, 0)
            }
            new PlayerUpdatePacket(sequenceNumber, playerId, timestamp, updatePosition, colorRGB, health, chargeLevel, effectFlags, characterId, updateTeamId, serverMoves, effectFlags2, aimAngle, slowPercent, barrierMs, knockbacks, speedBoostMs, heldMs, rootedMs, slowedMs)

          case PacketType.PLAYER_LEAVE =>
            new PlayerLeavePacket(sequenceNumber, playerId, timestamp)

          case PacketType.PLAYER_STEP =>
            // The alias is where a colour goes ([29-32]); a place no map has reads as the corner
            val stepPosition = try new Position(x, y) catch { case _: IllegalArgumentException => new Position(0, 0) }
            new PlayerStepPacket(sequenceNumber, colorRGB, stepPosition)

          case PacketType.WORLD_INFO =>
            // The name's first 27 bytes are the payload; the rest of a longer one is in [5-32]
            val worldFile = extractString(WorldInfoPacket.nameBytes(data))
            new WorldInfoPacket(sequenceNumber, timestamp, worldFile)

          case PacketType.HEARTBEAT =>
            new HeartbeatPacket(sequenceNumber, playerId, timestamp)

          case PacketType.ITEM_UPDATE =>
            val payloadBuffer = ByteBuffer.wrap(payload).order(ByteOrder.BIG_ENDIAN)
            val itemId = payloadBuffer.getInt
            val action = payloadBuffer.get()
            val itemTypeId = payloadBuffer.get()
            // [43-50] an arrow's heading (zeros from a client before 2026-12-07, and for every other item)
            val aimDx = payloadBuffer.getFloat
            val aimDy = payloadBuffer.getFloat
            new ItemPacket(sequenceNumber, playerId, timestamp, x, y, itemTypeId, itemId, action, aimDx, aimDy)

          case PacketType.TILE_UPDATE =>
            val payloadBuffer = ByteBuffer.wrap(payload).order(ByteOrder.BIG_ENDIAN)
            val tileId = payloadBuffer.getInt
            new TileUpdatePacket(sequenceNumber, playerId, timestamp, x, y, tileId)

          case PacketType.TRAP_UPDATE =>
            val payloadBuffer = ByteBuffer.wrap(payload).order(ByteOrder.BIG_ENDIAN)
            val trapId = payloadBuffer.getInt
            val action = payloadBuffer.get()
            val trapType = payloadBuffer.get()
            val trapTeamId = payloadBuffer.get()
            val attackSlot = payloadBuffer.get() & 0xFF
            val victimMost = payloadBuffer.getLong
            val victimLeast = payloadBuffer.getLong
            val victimId = if (victimMost != 0L || victimLeast != 0L) new UUID(victimMost, victimLeast) else null
            new TrapPacket(sequenceNumber, playerId, timestamp, x, y, trapId, action, trapType,
              trapTeamId, attackSlot, victimId)

          case _ =>
            throw new IllegalArgumentException(s"Unknown packet type: $packetType")
        }
    }
  }

  private def extractString(bytes: Array[Byte]): String = {
    var length = 0
    var i = 0
    while (i < bytes.length) {
      if (bytes(i) == 0) {
        length = i
        i = bytes.length // break
      } else {
        length = i + 1
        i += 1
      }
    }

    if (length == 0) {
      ""
    } else {
      new String(bytes, 0, length, StandardCharsets.UTF_8)
    }
  }

  def validate(data: Array[Byte]): Boolean = {
    data != null && data.length == Constants.PACKET_PAYLOAD_SIZE
  }
}
