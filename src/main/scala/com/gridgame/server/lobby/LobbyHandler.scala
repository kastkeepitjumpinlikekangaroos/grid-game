package com.gridgame.server.lobby

import com.gridgame.common.Constants
import com.gridgame.common.GameClock
import com.gridgame.common.WorldRegistry
import com.gridgame.common.model.Player
import com.gridgame.common.observability.Attrs
import com.gridgame.common.observability.Metrics
import com.gridgame.common.protocol._

import java.util.UUID
import java.util.concurrent.ConcurrentHashMap
import scala.jdk.CollectionConverters._
import scala.util.control.NonFatal

/** What a player does in the lobby browser and in a lobby room: make, join, leave and configure a
  * lobby, pick a character, add bots, start the match — and practice, a lobby of one with bots, and
  * the MMO's world, one lobby everybody is seated in while they are in the world, which is played on
  * zone servers (design/mmo.md). */
class LobbyHandler(host: LobbyHost, lobbyManager: LobbyManager, rankedQueue: RankedQueue, launcher: MatchLauncher) {
  private[server] val lastListRequestTime = new ConcurrentHashMap[UUID, java.lang.Long]()
  private val LIST_REQUEST_COOLDOWN_MS = 2000L
  private[server] val lastCreateTime = new ConcurrentHashMap[UUID, java.lang.Long]()
  private val CREATE_COOLDOWN_MS = 3000L
  // An arrival in the world, a second's wait for the next: the world is sent whole to each
  private[server] val lastArrivalTime = new ConcurrentHashMap[UUID, java.lang.Long]()
  private val ARRIVAL_COOLDOWN_MS = 1000L
  /** Opening the world's lobby, being seated in it, and the last player's leaving taking it down, one
    * at a time: two arriving at once each opened a world of their own, and one arriving as the last
    * left could be seated in a world being closed. Taken before the zones' director's own lock, never
    * after (the director tells the lobbies what it decided once it has let its own go). */
  private val worldLock = new Object

  def processLobbyAction(packet: LobbyActionPacket, player: Player): Unit = {
    val playerId = packet.getPlayerId
    Metrics.lobbyAction.add(1L, Attrs.lobbyAction(packet.getAction))

    packet.getAction match {
      case LobbyAction.CREATE =>
        handleCreate(playerId, player, packet)

      case LobbyAction.JOIN =>
        handleJoin(playerId, player, packet)

      case LobbyAction.LEAVE =>
        handleLeave(playerId, player)

      case LobbyAction.START =>
        handleStart(playerId, player)

      case LobbyAction.LIST_REQUEST =>
        handleListRequest(player)

      case LobbyAction.CONFIG_UPDATE =>
        handleConfigUpdate(playerId, packet)

      case LobbyAction.CHARACTER_SELECT =>
        handleCharacterSelect(playerId, packet)

      case LobbyAction.ADD_BOT =>
        handleAddBot(playerId, player)

      case LobbyAction.REMOVE_BOT =>
        handleRemoveBot(playerId, player)

      case LobbyAction.PRACTICE_START =>
        handlePracticeStart(playerId, player, packet)

      case LobbyAction.MMO_JOIN =>
        handleWorldJoin(playerId, player, packet)

      case _ =>
        println(s"LobbyHandler: Unknown action ${packet.getAction} from ${playerId.toString.substring(0, 8)}")
    }
  }

  private def sanitizeName(raw: String): String = {
    // Strip control characters, zero-width chars, RTL marks, and non-BMP characters
    raw.filter(c => !c.isControl && c >= 0x20 && c < 0xD800 &&
      c != '\u200B' && c != '\u200C' && c != '\u200D' && c != '\uFEFF' && // zero-width
      c != '\u200E' && c != '\u200F' && c != '\u202A' && c != '\u202B' && c != '\u202C' // RTL/LTR
    ).trim
  }

  private def handleCreate(playerId: UUID, player: Player, packet: LobbyActionPacket): Unit = {
    // Prevent creating a lobby while already in one
    if (lobbyManager.getPlayerLobby(playerId) != null) { sendFailure(player, LobbyFailure.ALREADY_IN_LOBBY); return }

    // Rate limit lobby creation; only a lobby actually created spends the cooldown
    val now = GameClock.now()
    val lastCreate = lastCreateTime.get(playerId)
    if (lastCreate != null && now - lastCreate < CREATE_COOLDOWN_MS) { sendFailure(player, LobbyFailure.RATE_LIMITED); return }

    val rawName = if (packet.getLobbyName.isEmpty) s"${player.getName}'s Game" else packet.getLobbyName
    val name = sanitizeName(rawName)
    if (name.isEmpty) { sendFailure(player, LobbyFailure.INVALID_NAME); return }
    val rawMapIndex = packet.getMapIndex.toInt & 0xFF
    val mapIndex = if (rawMapIndex >= 0 && rawMapIndex < com.gridgame.common.WorldRegistry.size) rawMapIndex else 0
    val duration = Math.max(1, Math.min(30, if (packet.getDurationMinutes <= 0) Constants.DEFAULT_GAME_DURATION_MIN else packet.getDurationMinutes.toInt))
    val maxPlayers = Math.max(2, Math.min(Constants.MAX_LOBBY_PLAYERS, if (packet.getMaxPlayers <= 0) Constants.MAX_LOBBY_PLAYERS else packet.getMaxPlayers.toInt))

    val lobby = lobbyManager.createLobby(playerId, name, mapIndex, duration, maxPlayers)
    if (lobby == null) { sendFailure(player, LobbyFailure.SERVER_FULL); return }
    lastCreateTime.put(playerId, now)
    leftForALobby(playerId)
    takeCharacter(lobby, playerId, packet.getCharacterId)

    // Send JOINED response to creator
    val response = new LobbyActionPacket(
      host.outbox.nextSeq(), playerId, Packet.getCurrentTimestamp,
      LobbyAction.JOINED, lobby.id,
      lobby.mapIndex.toByte, lobby.durationMinutes.toByte,
      lobby.playerCount.toByte, lobby.maxPlayers.toByte,
      lobby.status, lobby.name, 0.toByte, lobby.gameMode, lobby.teamSize.toByte
    )
    host.outbox.send(response, player)
  }

  private def handleJoin(playerId: UUID, player: Player, packet: LobbyActionPacket): Unit = {
    // Prevent joining if already in a lobby
    if (lobbyManager.getPlayerLobby(playerId) != null) { sendFailure(player, LobbyFailure.ALREADY_IN_LOBBY); return }

    val target = lobbyManager.getLobby(packet.getLobbyId)
    if (target == null || target.status != LobbyStatus.WAITING || target.isPractice || target.isRanked) {
      sendFailure(player, LobbyFailure.NOT_JOINABLE)
      return
    }
    val lobby = lobbyManager.joinLobby(playerId, packet.getLobbyId)
    if (lobby == null) {
      println(s"LobbyHandler: Player ${playerId.toString.substring(0, 8)} failed to join lobby ${packet.getLobbyId}")
      sendFailure(player, if (target.status == LobbyStatus.WAITING) LobbyFailure.LOBBY_FULL else LobbyFailure.NOT_JOINABLE)
      return
    }
    leftForALobby(playerId)
    val picked = takeCharacter(lobby, playerId, packet.getCharacterId)

    // Send JOINED to the new player
    val response = new LobbyActionPacket(
      host.outbox.nextSeq(), playerId, Packet.getCurrentTimestamp,
      LobbyAction.JOINED, lobby.id,
      lobby.mapIndex.toByte, lobby.durationMinutes.toByte,
      lobby.playerCount.toByte, lobby.maxPlayers.toByte,
      lobby.status, lobby.name, 0.toByte, lobby.gameMode, lobby.teamSize.toByte
    )
    host.outbox.send(response, player)

    // Broadcast PLAYER_JOINED to others in lobby (lobbyName field carries the member name)
    val joinerName = player.getName
    val broadcast = new LobbyActionPacket(
      host.outbox.nextSeq(), playerId, LobbyAction.PLAYER_JOINED, lobby.id,
      lobby.mapIndex.toByte, lobby.durationMinutes.toByte,
      lobby.playerCount.toByte, lobby.maxPlayers.toByte,
      lobby.status, joinerName
    )
    broadcastToLobby(lobby, broadcast, playerId)

    // Send the roster to the new joiner in server order, themselves included, so their
    // lobby room lists everyone (and previews teams) in the order the match will deal them.
    lobby.players.asScala.foreach { memberId =>
      val member = if (memberId.equals(playerId)) player else host.getConnectedPlayer(memberId)
      if (member != null) {
        val memberPacket = new LobbyActionPacket(
          host.outbox.nextSeq(), memberId, LobbyAction.MEMBER, lobby.id,
          lobby.mapIndex.toByte, lobby.durationMinutes.toByte,
          lobby.playerCount.toByte, lobby.maxPlayers.toByte,
          lobby.status, member.getName
        )
        host.outbox.send(memberPacket, player)
      }
    }
    lobby.botManager.getBots.foreach { botSlot =>
      val botPacket = new LobbyActionPacket(
        host.outbox.nextSeq(), botSlot.id, LobbyAction.MEMBER, lobby.id,
        lobby.mapIndex.toByte, lobby.durationMinutes.toByte,
        lobby.playerCount.toByte, lobby.maxPlayers.toByte,
        lobby.status, botSlot.name
      )
      host.outbox.send(botPacket, player)
    }

    // The others see the joiner's pick, as they would had it been picked in the room
    if (picked) broadcastCharacterSelect(lobby, playerId, packet.getCharacterId)
  }

  /**
   * A player who has gone into a lobby is no longer waiting for a ranked match. Queueing is refused
   * to anyone in a lobby, but a lobby could be made or joined from the queue, and the matchmaker
   * then took the player into its match's lobby and left them behind in the other as a member who
   * would never come back.
   */
  private def leftForALobby(playerId: UUID): Unit = rankedQueue.removePlayer(playerId)

  /**
   * The character a player arrives with. CREATE and JOIN carry the one the client has selected,
   * which it shows as picked in the lobby room; only a click there used to reach the server, so
   * a player who had picked before joining (in practice, ranked, or the last lobby) was entered
   * as Spaceman and every shot they fired was refused as another character's. Returns whether
   * one was taken.
   */
  private def takeCharacter(lobby: Lobby, playerId: UUID, charId: Byte): Boolean = {
    if (!com.gridgame.common.model.CharacterDef.isValid(charId)) return false
    lobby.setCharacter(playerId, charId)
    true
  }

  private def broadcastCharacterSelect(lobby: Lobby, playerId: UUID, charId: Byte): Unit = {
    val broadcast = new LobbyActionPacket(
      host.outbox.nextSeq(), playerId, Packet.getCurrentTimestamp,
      LobbyAction.CHARACTER_SELECT, lobby.id,
      0.toByte, 0.toByte, 0.toByte, 0.toByte, 0.toByte, "", charId
    )
    broadcastToLobby(lobby, broadcast, playerId)
  }

  private def handleLeave(playerId: UUID, player: Player): Unit = {
    val lobby = lobbyManager.leaveLobby(playerId)
    if (lobby == null) return

    // The MMO's world: out of their zone, and the last to leave takes its lobby down (the zone closes
    // as its last player goes: ZoneDirector), under the lock an arrival seats players in it under
    if (lobby.isMmo) {
      val zones = launcher.zones
      if (zones != null) zones.leave(playerId)
      worldLock.synchronized(closeTheWorldIfEmpty(lobby))
      return
    }

    val elsewhere = lobby.remoteMatch
    if (lobby.status == LobbyStatus.IN_GAME && elsewhere != null) {
      // The same, for a match a match server plays: it is told, and comes back with the outcome
      if (lobby.isPractice) elsewhere.endNow()
      else {
        elsewhere.removePlayer(playerId)
        if (lobby.players.isEmpty) {
          elsewhere.abandon()
          lobbyManager.removeLobby(lobby.id)
        }
      }
      return
    }
    val instance = lobby.gameInstance
    if (lobby.status == LobbyStatus.IN_GAME && instance != null) {
      if (lobby.isPractice) {
        // Leaving practice ends the session, and the player still gets its results screen.
        host.endGame(lobby.id)
      } else {
        // Leaving takes you out of the match but it carries on for everyone else, host or
        // not. Closing the lobby here used to strand the rest in a frozen match with no
        // scoreboard, and let a losing host void a ranked match by quitting.
        instance.handler.removePlayer(playerId)
        closeIfEmpty(lobby, instance)
      }
      return
    }
    // Finished: endGame is already tearing the lobby down.
    if (lobby.status != LobbyStatus.WAITING) return

    if (lobby.isHost(playerId)) {
      val closePacket = new LobbyActionPacket(
        host.outbox.nextSeq(), playerId, LobbyAction.LOBBY_CLOSED, lobby.id
      )
      broadcastToLobby(lobby, closePacket, null)
      lobbyManager.removeLobby(lobby.id)
    } else {
      // Notify remaining players (lobbyName field carries the leaver's name)
      val leftPacket = new LobbyActionPacket(
        host.outbox.nextSeq(), playerId, LobbyAction.PLAYER_LEFT, lobby.id,
        lobby.mapIndex.toByte, lobby.durationMinutes.toByte,
        lobby.playerCount.toByte, lobby.maxPlayers.toByte,
        lobby.status, player.getName
      )
      broadcastToLobby(lobby, leftPacket, null)
    }
  }

  /** A match nobody is left in comes down. */
  private def closeIfEmpty(lobby: Lobby, instance: com.gridgame.server.game.GameInstance): Unit =
    if (lobby.players.isEmpty) {
      // No humans left to finish it. Stop it, or its executors and OTel gauge callbacks
      // keep running and reporting forever.
      instance.journal.note("everyone has left: the match is stopped without a result")
      instance.stop()
      host.unregisterGameInstance(lobby.id)
      lobbyManager.removeLobby(lobby.id)
    }

  private def handleStart(playerId: UUID, player: Player): Unit = {
    val lobby = lobbyManager.getPlayerLobby(playerId)
    if (lobby == null || !lobby.isHost(playerId)) {
      println(s"LobbyHandler: Non-host ${playerId.toString.substring(0, 8)} tried to start game")
      return
    }

    // Verify at least 1 connected human player before starting
    val connectedCount = lobby.players.asScala.count(pid => host.getConnectedPlayer(pid) != null)
    if (connectedCount == 0) {
      println(s"LobbyHandler: Cannot start game with 0 connected players")
      return
    }

    // Atomic check-and-set to prevent double start from rapid packets
    lobby.synchronized {
      if (lobby.status != LobbyStatus.WAITING) return
      // Set match type for casual games: 0=Casual FFA, 1=Casual Teams
      // Preserve practice matchType (5) if already set
      if (lobby.matchType != 5) lobby.matchType = lobby.gameMode
      lobby.status = LobbyStatus.IN_GAME
    }

    try launcher.start(lobby) catch {
      case NonFatal(e) =>
        // The match never got going (the launcher has stopped what it started). Left as it was, the
        // lobby stayed "in game" with no match for good, its players stuck in it and its slot gone.
        System.err.println(s"LobbyHandler: Game for lobby ${lobby.id} failed to start: $e")
        broadcastToLobby(lobby, new LobbyActionPacket(host.outbox.nextSeq(), playerId, LobbyAction.LOBBY_CLOSED, lobby.id), null)
        lobbyManager.removeLobby(lobby.id)
        return
    }

    println(s"LobbyHandler: Game started for lobby ${lobby.id} on map ${WorldRegistry.getFilename(lobby.mapIndex)}" +
      (if (lobby.remoteMatch != null) " (on a match server)" else ""))
  }

  private def handleListRequest(player: Player): Unit = {
    val now = GameClock.now()
    val last = lastListRequestTime.get(player.getId)
    if (last != null && now - last < LIST_REQUEST_COOLDOWN_MS) return
    lastListRequestTime.put(player.getId, now)

    // Practice sessions are private; listing them only clutters the browser with games no one can join.
    // Nor is the MMO's world a lobby to list: it has a button of its own.
    // Nor a bout of a tavern's pit, which is the world's.
    val lobbies = lobbyManager.getActiveLobbies.filterNot(l => l.isPractice || l.isMmo || l.isArena)

    lobbies.foreach { lobby =>
      val entry = new LobbyActionPacket(
        host.outbox.nextSeq(), player.getId, Packet.getCurrentTimestamp,
        LobbyAction.LIST_ENTRY, lobby.id,
        lobby.mapIndex.toByte, lobby.durationMinutes.toByte,
        lobby.playerCount.toByte, lobby.maxPlayers.toByte,
        lobby.status, lobby.name, 0.toByte, lobby.gameMode, lobby.teamSize.toByte
      )
      host.outbox.send(entry, player)
    }

    val end = new LobbyActionPacket(
      host.outbox.nextSeq(), player.getId, LobbyAction.LIST_END
    )
    host.outbox.send(end, player)
  }

  private def handleCharacterSelect(playerId: UUID, packet: LobbyActionPacket): Unit = {
    val lobby = lobbyManager.getPlayerLobby(playerId)
    if (lobby == null) return
    if (lobby.status != LobbyStatus.WAITING) return

    // Validate character ID (CharacterDef.get never returns null: it falls back to Spaceman)
    if (!takeCharacter(lobby, playerId, packet.getCharacterId)) return

    // Broadcast CHARACTER_SELECT to other lobby members
    broadcastCharacterSelect(lobby, playerId, packet.getCharacterId)
  }

  private def handleConfigUpdate(playerId: UUID, packet: LobbyActionPacket): Unit = {
    val lobby = lobbyManager.getPlayerLobby(playerId)
    if (lobby == null || !lobby.isHost(playerId)) return
    if (lobby.status != LobbyStatus.WAITING) return

    val rawMapIndex = packet.getMapIndex.toInt & 0xFF
    lobby.mapIndex = if (rawMapIndex >= 0 && rawMapIndex < com.gridgame.common.WorldRegistry.size) rawMapIndex else 0
    lobby.durationMinutes = Math.max(1, Math.min(30, if (packet.getDurationMinutes <= 0) Constants.DEFAULT_GAME_DURATION_MIN else packet.getDurationMinutes.toInt))
    // Teams go up to 4v4, fitted to the humans here, with no seats past both teams': the bots
    // that no longer fit are dropped, and everyone told
    lobby.configure(packet.getGameMode, packet.getTeamSize.toInt).foreach { botSlot =>
      val leftPacket = new LobbyActionPacket(
        host.outbox.nextSeq(), botSlot.id, LobbyAction.PLAYER_LEFT, lobby.id,
        lobby.mapIndex.toByte, lobby.durationMinutes.toByte,
        lobby.playerCount.toByte, lobby.maxPlayers.toByte,
        lobby.status, botSlot.name
      )
      broadcastToLobby(lobby, leftPacket, null)
    }

    // Broadcast config update to all lobby members
    val update = new LobbyActionPacket(
      host.outbox.nextSeq(), playerId, Packet.getCurrentTimestamp,
      LobbyAction.CONFIG_UPDATE, lobby.id,
      lobby.mapIndex.toByte, lobby.durationMinutes.toByte,
      lobby.playerCount.toByte, lobby.maxPlayers.toByte,
      lobby.status, lobby.name, 0.toByte, lobby.gameMode, lobby.teamSize.toByte
    )
    broadcastToLobby(lobby, update, null)
  }

  private def handleAddBot(playerId: UUID, player: Player): Unit = {
    val lobby = lobbyManager.getPlayerLobby(playerId)
    if (lobby == null || !lobby.isHost(playerId)) return
    if (lobby.status != LobbyStatus.WAITING) return

    val added = lobby.addBot()
    if (added.isEmpty) return // the lobby is full

    val botSlot = added.get
    Metrics.botsAdded.add(1L, io.opentelemetry.api.common.Attributes.empty())
    println(s"LobbyHandler: Bot '${botSlot.name}' added to lobby ${lobby.id}")

    // Broadcast PLAYER_JOINED with updated player count (lobbyName carries bot name)
    val broadcast = new LobbyActionPacket(
      host.outbox.nextSeq(), botSlot.id, LobbyAction.PLAYER_JOINED, lobby.id,
      lobby.mapIndex.toByte, lobby.durationMinutes.toByte,
      lobby.playerCount.toByte, lobby.maxPlayers.toByte,
      lobby.status, botSlot.name
    )
    broadcastToLobby(lobby, broadcast, null)
  }

  private def handleRemoveBot(playerId: UUID, player: Player): Unit = {
    val lobby = lobbyManager.getPlayerLobby(playerId)
    if (lobby == null || !lobby.isHost(playerId)) return
    if (lobby.status != LobbyStatus.WAITING) return

    val removed = lobby.botManager.removeLastBot()
    if (removed.isEmpty) return

    val botSlot = removed.get
    Metrics.botsRemoved.add(1L, io.opentelemetry.api.common.Attributes.empty())
    println(s"LobbyHandler: Bot '${botSlot.name}' removed from lobby ${lobby.id}")

    // Broadcast PLAYER_LEFT with updated player count (lobbyName carries bot name)
    val broadcast = new LobbyActionPacket(
      host.outbox.nextSeq(), botSlot.id, LobbyAction.PLAYER_LEFT, lobby.id,
      lobby.mapIndex.toByte, lobby.durationMinutes.toByte,
      lobby.playerCount.toByte, lobby.maxPlayers.toByte,
      lobby.status, botSlot.name
    )
    broadcastToLobby(lobby, broadcast, null)
  }

  private def handlePracticeStart(playerId: UUID, player: Player, packet: LobbyActionPacket): Unit = {
    // Prevent starting practice while already in a lobby
    if (lobbyManager.getPlayerLobby(playerId) != null) { sendFailure(player, LobbyFailure.ALREADY_IN_LOBBY); return }

    // Rate limit (reuse create cooldown)
    val now = GameClock.now()
    val lastCreate = lastCreateTime.get(playerId)
    if (lastCreate != null && now - lastCreate < CREATE_COOLDOWN_MS) { sendFailure(player, LobbyFailure.RATE_LIMITED); return }

    // Create a practice lobby with a random map
    val mapIndex = scala.util.Random.nextInt(com.gridgame.common.WorldRegistry.size)
    val lobby = lobbyManager.createLobby(playerId, "Practice", mapIndex, 30, 32)
    if (lobby == null) { sendFailure(player, LobbyFailure.SERVER_FULL); return }
    lastCreateTime.put(playerId, now)
    leftForALobby(playerId)
    lobby.matchType = 5

    // Set the player's selected character
    takeCharacter(lobby, playerId, packet.getCharacterId)

    // Add 5 bots
    for (_ <- 1 to 5) lobby.botManager.addBot()

    // Send JOINED response
    val response = new LobbyActionPacket(
      host.outbox.nextSeq(), playerId, Packet.getCurrentTimestamp,
      LobbyAction.JOINED, lobby.id,
      lobby.mapIndex.toByte, lobby.durationMinutes.toByte,
      lobby.playerCount.toByte, lobby.maxPlayers.toByte,
      lobby.status, lobby.name, 0.toByte, lobby.gameMode, lobby.teamSize.toByte
    )
    host.outbox.send(response, player)

    // Auto-start the game immediately
    handleStart(playerId, player)
  }

  /**
   * The MMO's world (design/mmo.md, *Going in, and leaving*): the player seated in its lobby
   * (`Lobby.Mmo`, made by the first to ask: the record here of who is in the world at all) and told
   * JOINED, then taken in at its hub as the character they asked for by the zones' director
   * (`launcher.zones`): sent where (MATCH_ASSIGN) once the zone's server expects them, where they log
   * in with their ticket and are sent the world as it stands. One in it already who asks again (their
   * client lost its zone's server) goes in again, at the hub. Refused, with why, to a player in another
   * lobby or the ranked queue's match, a second within their last arrival, when every copy of the hub is
   * full and no zone server has room for another (HUB_FULL), when the world's lobby is at its seats (the
   * central server's own cap: LOBBY_FULL), and where there is no zone server at all; the director says
   * later if no zone server takes them.
   */
  private def handleWorldJoin(playerId: UUID, player: Player, packet: LobbyActionPacket): Unit = {
    val current = lobbyManager.getPlayerLobby(playerId)
    if (current != null && !current.isMmo) { sendFailure(player, LobbyFailure.ALREADY_IN_LOBBY); return }
    val now = GameClock.now()
    val last = lastArrivalTime.get(playerId)
    if (last != null && now - last < ARRIVAL_COOLDOWN_MS) { sendFailure(player, LobbyFailure.RATE_LIMITED); return }
    val zones = launcher.zones
    if (zones == null) { sendFailure(player, LobbyFailure.SERVER_FULL); return }
    val charId = if (com.gridgame.common.model.CharacterDef.isValid(packet.getCharacterId)) packet.getCharacterId else 0.toByte

    // Seated and sent in under the world's lock, so the director's word that an arrival of theirs
    // before is over (outOfTheWorld) comes wholly before or wholly after: it never takes out of the
    // lobby a player it has just sent in again
    worldLock.synchronized {
      // Everyone comes into the world at the hub: while every copy of it is full and no zone server has
      // room for another, nobody can (but someone in the world already, going in again, who had a seat):
      // a queue at the door, which the client says so plainly
      val refused = zones.refusal(playerId)
      if (refused != 0) {
        val was = lobbyManager.getPlayerLobby(playerId)
        if (was != null && was.isMmo) {
          lobbyManager.leaveLobby(playerId)
          closeTheWorldIfEmpty(was)
        }
        sendFailure(player, refused)
        return
      }
      val in = lobbyManager.getPlayerLobby(playerId)
      val (lobby, fresh) =
        if (in != null && in.isMmo) (in, false)
        else if (in != null) { sendFailure(player, LobbyFailure.ALREADY_IN_LOBBY); return }
        else {
          val open = lobbyManager.worldLobby
          if (open != null) {
            if (!lobbyManager.joinWorld(playerId, open)) { sendFailure(player, LobbyFailure.LOBBY_FULL); return }
            (open, true)
          } else {
            // Nobody is in it: its lobby is made, with this player in it (its host, which means nothing
            // in a lobby nobody configures), and the director opens its zone on a zone server
            val made = lobbyManager.createLobby(playerId, "The Realm", 0, 0, zones.worldSeats)
            if (made == null) { sendFailure(player, LobbyFailure.SERVER_FULL); return }
            made.matchType = Lobby.Mmo
            made.status = LobbyStatus.IN_GAME
            println(s"LobbyHandler: The world's lobby opened (lobby ${made.id}, ${made.worldFileName})")
            (made, true)
          }
        }
      lastArrivalTime.put(playerId, now)
      leftForALobby(playerId)
      lobby.setCharacter(playerId, charId)

      if (fresh) host.outbox.send(new LobbyActionPacket(
        host.outbox.nextSeq(), playerId, Packet.getCurrentTimestamp,
        LobbyAction.JOINED, lobby.id,
        // (A world's counts are past what a byte says: nothing shows them)
        0.toByte, 0.toByte, Math.min(127, lobby.playerCount).toByte, Math.min(127, lobby.maxPlayers).toByte,
        lobby.status, lobby.name, charId, lobby.gameMode, lobby.teamSize.toByte
      ), player)
      zones.enter(lobby, player, charId)
      // Gone again in the moment between their seat and their going in (a disconnect's LEAVE, which
      // takes them out of the lobby before the lock, found them on no way in yet): no longer on their way
      if (!lobby.players.contains(playerId)) zones.leave(playerId)
    }
  }

  /**
   * `playerId` couldn't be taken into the world (the zones' director: no zone server had room, or
   * none answered in time): out of its lobby, and told why.
   */
  def worldEntryFailed(playerId: UUID, reason: Byte): Unit =
    if (outOfTheWorld(playerId)) {
      val player = host.getConnectedPlayer(playerId)
      if (player != null) sendFailure(player, reason)
    }

  /**
   * `playerId` is out of the MMO's world (the zones' director: out of their zone, or its server went
   * away): out of its lobby, and the last out takes the lobby down. Not if they have gone in again
   * since (their client lost its zone's server and asked: design/mmo.md, *Going in, and leaving*), which
   * the director knows. Whether they were taken out.
   */
  def outOfTheWorld(playerId: UUID): Boolean = worldLock.synchronized {
    val lobby = lobbyManager.getPlayerLobby(playerId)
    val zones = launcher.zones
    if (lobby != null && lobby.isMmo && (zones == null || !zones.isInTheWorld(playerId))) {
      lobbyManager.leaveLobby(playerId)
      closeTheWorldIfEmpty(lobby)
      true
    } else false
  }

  /** The zones' director closed the last zone open (its linger over): the world's lobby goes, if nobody
    * has come into it meanwhile. */
  def worldZonesClosed(): Unit = worldLock.synchronized {
    val lobby = lobbyManager.worldLobby
    if (lobby != null) closeTheWorldIfEmpty(lobby)
  }

  /** The world's lobby comes down once nobody is in it and no zone of it is open, lingering or not: a
    * lingering zone's players are told its id, which mustn't be another lobby's meanwhile. Under
    * `worldLock`. */
  private def closeTheWorldIfEmpty(lobby: Lobby): Unit = {
    val zones = launcher.zones
    if (lobby.players.isEmpty && (zones == null || zones.zonesOpen == 0)) lobbyManager.removeLobby(lobby.id)
  }

  /** Tell a player why their create / join / practice request did nothing, rather than
    * leaving their button looking broken. */
  private def sendFailure(player: Player, reason: Byte): Unit = {
    val packet = new LobbyActionPacket(
      host.outbox.nextSeq(), player.getId, Packet.getCurrentTimestamp,
      LobbyAction.ACTION_FAILED, 0.toShort, 0.toByte, 0.toByte, 0.toByte, 0.toByte, reason, ""
    )
    host.outbox.send(packet, player)
  }

  /** Clean up per-player rate-limit state on disconnect. */
  def cleanupPlayer(playerId: UUID): Unit = {
    lastListRequestTime.remove(playerId)
    lastCreateTime.remove(playerId)
    lastArrivalTime.remove(playerId)
  }

  private def broadcastToLobby(lobby: Lobby, packet: Packet, excludePlayerId: UUID): Unit = {
    lobby.players.asScala.foreach { pid =>
      if (excludePlayerId == null || !pid.equals(excludePlayerId)) {
        val p = host.getConnectedPlayer(pid)
        if (p != null) {
          host.outbox.send(packet, p)
        }
      }
    }
  }

}

