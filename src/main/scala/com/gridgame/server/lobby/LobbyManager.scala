package com.gridgame.server.lobby

import com.gridgame.common.Constants
import com.gridgame.common.observability.Attrs
import com.gridgame.common.observability.Metrics
import java.util.UUID
import java.util.concurrent.ConcurrentHashMap
import java.util.concurrent.atomic.AtomicInteger
import scala.jdk.CollectionConverters._

class LobbyManager {
  private val lobbies = new ConcurrentHashMap[Short, Lobby]()
  private val playerLobby = new ConcurrentHashMap[UUID, Short]()
  private[server] val nextId = new AtomicInteger(1)

  def createLobby(hostId: UUID, name: String, mapIndex: Int, durationMinutes: Int, maxPlayers: Int): Lobby = {
    if (lobbies.size() >= Constants.MAX_LOBBIES) return null
    var id: Short = 0
    var attempts = 0
    // Never 0, which the wire and the client take for no lobby at all: numbers wrap at 32768, and
    // the players of a lobby numbered 0 had their character picks go nowhere
    do {
      id = (nextId.getAndIncrement() & 0x7FFF).toShort
      attempts += 1
      if (attempts > 32768) return null
    } while (id == 0 || lobbies.containsKey(id))
    val lobby = new Lobby(id, hostId, name, mapIndex, durationMinutes, maxPlayers)
    lobby.addPlayer(hostId)
    lobbies.put(id, lobby)
    playerLobby.put(hostId, id)
    Metrics.lobbiesCreated.add(1L, io.opentelemetry.api.common.Attributes.empty())
    println(s"LobbyManager: Created lobby $id '$name' by ${hostId.toString.substring(0, 8)}")
    lobby
  }

  /**
   * A lobby for a bout of a tavern's pit (design/mmo.md, *The tavern's pit*; `Lobby.Arena`): numbered and kept as any
   * lobby is, so a match server's word about its match finds it (`getLobby`), but nobody's lobby: its fighters stay
   * the world's lobby's players while they fight it, and nothing here says otherwise. Its players are put in it by its
   * maker. Null if the server has as many lobbies as it keeps.
   */
  def createArenaLobby(hostId: UUID, name: String, mapIndex: Int, durationMinutes: Int, maxPlayers: Int): Lobby = {
    if (lobbies.size() >= Constants.MAX_LOBBIES) return null
    var id: Short = 0
    var attempts = 0
    do {
      id = (nextId.getAndIncrement() & 0x7FFF).toShort
      attempts += 1
      if (attempts > 32768) return null
    } while (id == 0 || lobbies.containsKey(id))
    val lobby = new Lobby(id, hostId, name, mapIndex, durationMinutes, maxPlayers)
    lobby.matchType = Lobby.Arena
    lobby.status = LobbyStatus.IN_GAME
    if (lobbies.putIfAbsent(id, lobby) != null) return null
    Metrics.lobbiesCreated.add(1L, io.opentelemetry.api.common.Attributes.empty())
    println(s"LobbyManager: Created lobby $id '$name' for a bout of a tavern's pit")
    lobby
  }

  def joinLobby(playerId: UUID, lobbyId: Short): Lobby = {
    val lobby = lobbies.get(lobbyId)
    if (lobby == null) return null
    if (!lobby.addPlayer(playerId)) return null // full, or its match has started
    playerLobby.put(playerId, lobbyId)
    println(s"LobbyManager: Player ${playerId.toString.substring(0, 8)} joined lobby $lobbyId")
    lobby
  }

  /** A player arriving in the MMO's world, which is in play (Lobby.addToWorld). */
  def joinWorld(playerId: UUID, lobby: Lobby): Boolean = {
    if (lobbies.get(lobby.id) ne lobby) return false
    if (!lobby.addToWorld(playerId)) return false
    playerLobby.put(playerId, lobby.id)
    println(s"LobbyManager: Player ${playerId.toString.substring(0, 8)} arrived in the world (lobby ${lobby.id})")
    true
  }

  /** The MMO's world, if it is open: its lobby, in play. */
  def worldLobby: Lobby = lobbies.values().asScala.find(l => l.isMmo && l.status == LobbyStatus.IN_GAME).orNull

  def leaveLobby(playerId: UUID): Lobby = {
    val lobbyId: java.lang.Short = playerLobby.remove(playerId)
    if (lobbyId == null) return null
    val lobby = lobbies.get(lobbyId.shortValue())
    if (lobby != null) {
      lobby.removePlayer(playerId)
      println(s"LobbyManager: Player ${playerId.toString.substring(0, 8)} left lobby $lobbyId")
    }
    lobby
  }

  def getLobby(lobbyId: Short): Lobby = lobbies.get(lobbyId)

  def getPlayerLobby(playerId: UUID): Lobby = {
    val lobbyId: java.lang.Short = playerLobby.get(playerId)
    if (lobbyId != null) lobbies.get(lobbyId.shortValue()) else null
  }

  def getActiveLobbies: Seq[Lobby] = {
    lobbies.values().asScala.filter(_.status != LobbyStatus.FINISHED).toSeq
  }

  def removeLobby(lobbyId: Short): Unit = {
    val lobby = lobbies.remove(lobbyId)
    if (lobby != null) {
      import scala.jdk.CollectionConverters._
      // Each player's lobby only if it is this one: a bout of a tavern's pit has the world's lobby's players in it
      // (createArenaLobby), whose lobby is still the world's
      lobby.players.asScala.foreach(pid => playerLobby.remove(pid, java.lang.Short.valueOf(lobbyId)))
      Metrics.lobbiesClosed.add(1L, io.opentelemetry.api.common.Attributes.empty())
      println(s"LobbyManager: Removed lobby $lobbyId")
    }
  }

  def setPlayerLobby(playerId: UUID, lobbyId: Short): Unit = {
    playerLobby.put(playerId, lobbyId)
  }
}
