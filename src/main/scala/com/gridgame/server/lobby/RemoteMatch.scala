package com.gridgame.server.lobby

import com.gridgame.common.model.Player

import java.util.UUID

/**
 * A lobby's match played on a match server rather than in this server (design/networking.md,
 * *Match servers*): what the lobbies can ask of it. It is under way from the moment it is handed
 * there; its end comes back as its outcome (MatchEnd.recordRemote).
 */
trait RemoteMatch {
  def matchId: UUID

  /** A player left the lobby, or lost their connection to this server: out of the match too. */
  def removePlayer(playerId: UUID): Unit

  /** End it now, scored (a practice session left). */
  def endNow(): Unit

  /** Everyone has left: stop it without a result. */
  def abandon(): Unit

  /** Have `watcher` watch it (a bout of a tavern's pit: design/mmo.md, *The tavern's pit*), told where once its match
    * server expects them. Whether they could be: not before its match server has it, nor once it is over. */
  def watch(watcher: Player): Boolean = false

  /** Let `playerId`, a watcher of it, go. */
  def unwatch(playerId: UUID): Unit = ()
}

/** Where a lobby's match is played when it isn't played here: the match servers (server/cluster). */
trait RemoteMatches {
  /** Start the lobby's match on a match server, and tell its players where to play it. Throws if
    * none can take it. */
  def launch(lobby: Lobby, withBots: Boolean): RemoteMatch
}

/**
 * Where the MMO's world is played: its zones, each on a zone server (server/cluster's ZoneDirector;
 * design/mmo.md, *Going in, and leaving*). The world's lobby (`Lobby.Mmo`) stays here, the record of
 * who is in the MMO at all.
 */
trait WorldZones {
  /**
   * Take `player`, seated in the world's lobby, into the world at its hub as `charId`: their client is
   * sent where to go (MATCH_ASSIGN) once the zone's server expects them, or the lobby told they could
   * not be taken in (LobbyHandler.worldEntryFailed). One already in it goes in again: out of the zone
   * they were in, and in at the hub.
   */
  def enter(lobby: Lobby, player: Player, charId: Byte): Unit

  /** `playerId` is out of the world: out of their zone, or no longer on their way to one. */
  def leave(playerId: UUID): Unit

  /** Is `playerId` in the world, or on their way into it? */
  def isInTheWorld(playerId: UUID): Boolean

  /** Why `playerId` can't go into the world now (a LobbyFailure: every copy of its hub full, and no
    * server with room for another), or 0. */
  def refusal(playerId: UUID): Byte

  /** How many the whole world takes at once: the world's lobby's seats, the central server's own cap
    * (each copy of each zone seats its own). */
  def worldSeats: Int

  /** Zones of the world open now (lingering ones among them): the world's lobby stays while any is, its
    * id the one every zone's players are told. */
  def zonesOpen: Int
}
