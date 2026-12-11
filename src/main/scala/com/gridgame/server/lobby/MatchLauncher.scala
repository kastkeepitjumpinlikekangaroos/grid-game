package com.gridgame.server.lobby

import com.gridgame.common.model.CharacterDef
import com.gridgame.common.model.Player
import com.gridgame.common.model.TeamAssignment
import com.gridgame.common.protocol._
import com.gridgame.server.bots.BotController
import com.gridgame.server.bots.WorldBots
import com.gridgame.server.game.GameInstance

import java.io.File
import scala.jdk.CollectionConverters._

/**
 * Starts a lobby's match, the same way for a casual lobby, practice and every ranked queue: the
 * world loaded, the teams dealt (Teams only), everyone placed — each team in its own half — with
 * the bots seated after the humans, every client told (the start, the world, then where everyone
 * is), and the match's clocks and the bots started.
 *
 * The caller has the lobby ready first: its players and their characters, its bots, its mode, and
 * its status set to IN_GAME.
 */
final class MatchLauncher(host: LobbyHost) {

  /**
   * How a launched match, and its bots, are set going: on clocks of their own (`GameInstance.start`,
   * `BotController.start`). The end-to-end tests launch real lobbies' matches and tick them on the
   * test's own schedule instead: they replace these with ones that only begin the match
   * (`GameInstance.begin`) and leave its bots be (src/test/CLAUDE.md, *End to end*).
   */
  @volatile private[server] var startMatch: GameInstance => Unit = _.start()
  @volatile private[server] var startBots: BotController => Unit = _.start()

  /** Where matches are played when not here: null plays every match in this server. */
  @volatile var remote: RemoteMatches = null

  /** Where the MMO's world is played: its zones, on zone servers (a server started alone hosts it on
    * one inside itself: GameServer). Null where there is none (a test's server never started): the
    * world can't be gone into there. */
  @volatile var zones: WorldZones = null

  /**
   * Start a lobby's match: on a match server if there are any (`remote`), or here. Throws if it
   * couldn't be started, with nothing of it left running.
   */
  def start(lobby: Lobby, withBots: Boolean = true): Unit = {
    val elsewhere = remote
    if (elsewhere != null) lobby.remoteMatch = elsewhere.launch(lobby, withBots)
    else launch(lobby, withBots)
  }

  /** Play a lobby's match here.
    * @param withBots whether the match gets a BotController (a duel has no seats for bots) */
  def launch(lobby: Lobby, withBots: Boolean = true): GameInstance = {
    // Resolve world file path
    val worldFileName = lobby.worldFileName
    val worldPath = MatchLauncher.resolveWorldPath("worlds/" + worldFileName)

    // Create GameInstance and load world (needed for spawn points)
    val instance =
      if (lobby.matchId != null) new GameInstance(lobby.id, worldPath, lobby.durationMinutes, host, lobby.matchId)
      else new GameInstance(lobby.id, worldPath, lobby.durationMinutes, host)
    instance.gameMode = lobby.gameMode
    instance.isPractice = lobby.isPractice
    instance.loadWorld()
    lobby.gameInstance = instance
    host.registerGameInstance(lobby.id, instance)
    try {
      // Assign teams if in Teams mode, in the order the lobby room previewed them; or as its players chose them (a
      // bout of a tavern's pit, whose seats are its teams)
      if (lobby.gameMode == 1) {
        val humans = lobby.players.asScala.toSeq.filter(pid => host.getConnectedPlayer(pid) != null)
        if (!lobby.fixedTeams.isEmpty)
          humans.foreach { pid =>
            val team = lobby.fixedTeams.get(pid)
            if (team != null) instance.teamAssignments.put(pid, team.byteValue)
          }
        else TeamAssignment.assign(humans, lobby.botManager.getBots.map(_.id)).foreach { case (pid, teamId) =>
          instance.teamAssignments.put(pid, teamId)
        }
      }

      // Register all lobby players in the instance's registry and kill tracker
      // (must happen before instance.start() so initial item spawns reach players)
      var occupiedSpawns = Set.empty[(Int, Int)]
      lobby.players.asScala.foreach { pid =>
        val p = host.getConnectedPlayer(pid)
        if (p != null) {
          // In Teams, each team starts in its own half of the map (TeamDivider)
          val playerTeamId = instance.teamAssignments.getOrDefault(pid, 0.toByte)
          val spawnPoint = instance.spawnFor(playerTeamId, occupiedSpawns)
          occupiedSpawns += ((spawnPoint.getX, spawnPoint.getY))
          val charId = lobby.getCharacter(pid)
          val charDef = CharacterDef.get(charId)
          val instancePlayer = new Player(pid, p.getName, spawnPoint, p.getColorRGB, charDef.maxHealth, charDef.maxHealth)
          instancePlayer.setCharacterId(charId)
          instancePlayer.setTcpChannel(p.getTcpChannel)
          if (p.getUdpAddress != null) {
            instancePlayer.setUdpAddress(p.getUdpAddress)
          }
          instancePlayer.setTeamId(playerTeamId)
          instance.registry.add(instancePlayer)
          instance.killTracker.registerPlayer(pid)
        }
      }

      // Register bots from the lobby's BotManager
      require(withBots || lobby.botManager.botCount == 0, "a match without a BotController can't seat bots")
      val botController = if (withBots) new BotController(instance, lobby.isPractice) else null
      instance.botController = botController
      lobby.botManager.getBots.foreach { botSlot =>
        val botTeamId = instance.teamAssignments.getOrDefault(botSlot.id, 0.toByte)
        val spawnPoint = instance.spawnFor(botTeamId, occupiedSpawns)
        occupiedSpawns += ((spawnPoint.getX, spawnPoint.getY))
        val charDef = CharacterDef.get(botSlot.characterId)
        val colorRGB = Player.generateColorFromUUID(botSlot.id)
        val botPlayer = new Player(botSlot.id, botSlot.name, spawnPoint, colorRGB, charDef.maxHealth, charDef.maxHealth)
        botPlayer.setCharacterId(botSlot.characterId)
        botPlayer.setTeamId(botTeamId)
        instance.registry.add(botPlayer)
        instance.killTracker.registerPlayer(botSlot.id)
        botController.addBotId(botSlot.id)
      }

      // Send GAME_STARTING to all lobby members
      val startingPacket = new LobbyActionPacket(
        host.outbox.nextSeq(), lobby.hostId, LobbyAction.GAME_STARTING, lobby.id,
        lobby.mapIndex.toByte, lobby.durationMinutes.toByte,
        lobby.playerCount.toByte, lobby.maxPlayers.toByte,
        lobby.status, lobby.name
      )
      lobby.players.asScala.foreach { pid =>
        val p = host.getConnectedPlayer(pid)
        if (p != null) host.outbox.send(startingPacket, p)
      }

      // Which match this is, for a problem report a player sends about it (MATCH_INFO): a match is
      // told by it, as the lobby's id is used again
      lobby.players.asScala.foreach { pid =>
        val p = host.getConnectedPlayer(pid)
        if (p != null) host.outbox.send(instance.matchInfoPacket(), p)
      }

      // Send WorldInfo to each player
      lobby.players.asScala.foreach { pid =>
        val p = host.getConnectedPlayer(pid)
        if (p != null) {
          val worldInfoPacket = new WorldInfoPacket(host.outbox.nextSeq(), worldFileName)
          host.outbox.send(worldInfoPacket, p)
        }
      }

      // Start the instance (spawns initial items, begins projectile/timer ticks)
      // Done after players are registered and notified so item spawns reach everyone
      startMatch(instance)
      // The opening (a free-for-all's ceasefire, the Teams wall) is announced with the start, before
      // anyone is placed: it used to wait for the first tick, 30ms on, and until it came a client
      // took its attacks for free, so a shot or a cast in that moment was refused and its cooldown
      // spent on nothing (found by MatchLifecycleTest)
      instance.syncOpening()

      // Broadcast join packets for all players (human + bot) so each client
      // knows every player's server-assigned spawn position
      lobby.players.asScala.foreach { pid =>
        val instancePlayer = instance.registry.get(pid)
        if (instancePlayer != null) {
          val joinPacket = new PlayerJoinPacket(
            host.outbox.nextSeq(),
            pid,
            instancePlayer.getPosition,
            instancePlayer.getColorRGB,
            instancePlayer.getName,
            instancePlayer.getHealth,
            instancePlayer.getCharacterId,
            instancePlayer.getTeamId
          )
          instance.broadcastToInstance(joinPacket)
        }
      }
      lobby.botManager.getBots.foreach { botSlot =>
        val botPlayer = instance.registry.get(botSlot.id)
        if (botPlayer != null) {
          val joinPacket = new PlayerJoinPacket(
            host.outbox.nextSeq(),
            botSlot.id,
            botPlayer.getPosition,
            botPlayer.getColorRGB,
            botSlot.name,
            botPlayer.getHealth,
            botSlot.characterId,
            botPlayer.getTeamId
          )
          instance.broadcastToInstance(joinPacket)
        }
      }

      // Start bot controller if there are bots
      if (lobby.botManager.botCount > 0) {
        startBots(botController)
      }
    } catch {
      case e: Throwable =>
        // Nothing of a match that failed to start is left behind: its ticks and bots, if they had
        // begun, are stopped and the server forgets it. The caller takes the lobby down.
        instance.journal.note(s"the match failed to start: ${com.gridgame.server.game.MatchJournal.describe(e)}")
        instance.stop()
        host.unregisterGameInstance(lobby.id)
        lobby.gameInstance = null
        throw e
    }
    instance
  }

  /**
   * Open a zone of the MMO's world (design/mmo.md): its match made on `worldFile` (the hub's zone's,
   * unless told), one that doesn't end (`GameInstance.persistent`), and started with nobody in it;
   * players then arrive in it one at a time (`arrive`). A zone server does it (cluster/ZoneHosting),
   * told to by the central server, which plays no zone itself: its match has the zone's id
   * (`lobby.matchId`). Throws if it couldn't be started, with nothing of it left running.
   */
  def openWorld(lobby: Lobby, worldFile: String = null): GameInstance = {
    val worldPath = MatchLauncher.resolveWorldPath("worlds/" + (if (worldFile != null) worldFile else lobby.worldFileName))
    val instance =
      if (lobby.matchId != null) new GameInstance(lobby.id, worldPath, 0, host, lobby.matchId)
      else new GameInstance(lobby.id, worldPath, 0, host)
    // Its players are told the map as it was named, a zone's with its folder (realm/citadel.json)
    if (worldFile != null) instance.mapName = worldFile
    instance.persistent = true
    // Too big, and too full, to tell everyone everything: each player is told what is near them
    instance.tellOnlyWhoIsNear()
    instance.loadWorld()
    // A zone with camps has bots of its own, walking it as its players do, on its mobs' clock (WorldBots;
    // design/mmo.md, *Bots*): on a server that says so, which a test's doesn't unless it asks
    if (WorldBots.enabled && instance.world != null && instance.world.camps.nonEmpty)
      instance.botController = new WorldBots(instance)
    lobby.gameInstance = instance
    host.registerGameInstance(lobby.id, instance)
    try startMatch(instance) catch {
      case e: Throwable =>
        instance.journal.note(s"the world failed to open: ${com.gridgame.server.game.MatchJournal.describe(e)}")
        instance.stop()
        host.unregisterGameInstance(lobby.id)
        lobby.gameInstance = null
        throw e
    }
    instance
  }

  /**
   * `player`, seated in the world's lobby, arrives in it: told a match is starting, as a lobby's
   * players are as theirs starts (the client goes into its match's window and starts afresh), then
   * put at the hub and sent the world as it stands (GameInstance.arrive). Or, crossing in through a
   * gate (design/mmo.md, *Crossing*), with no GAME_STARTING (it is the same life, which their client
   * keeps), standing `at` the gate's arrival point with what they `carried`.
   */
  def arrive(lobby: Lobby, player: Player, at: com.gridgame.common.model.Position = null,
             carried: com.gridgame.server.game.Carried = null, starting: Boolean = false): Unit = {
    val instance = lobby.gameInstance
    // (A crossing is the same life: no GAME_STARTING, `starting` is false. Back from a bout of a tavern's pit is a
    // world the client starts afresh, carrying what they had)
    if (carried == null || starting) host.outbox.send(new LobbyActionPacket(
      host.outbox.nextSeq(), lobby.hostId, LobbyAction.GAME_STARTING, lobby.id,
      0.toByte, 0.toByte, Math.min(127, lobby.playerCount).toByte, Math.min(127, lobby.maxPlayers).toByte,
      lobby.status, lobby.name
    ), player)
    instance.arrive(player, lobby.getCharacter(player.getId), at, carried)
  }
}

object MatchLauncher {
  /** A world file, relative to the server's working directory or, under `bazel run`, the directory
    * it was run from. */
  def resolveWorldPath(worldFile: String): String = {
    val direct = new File(worldFile)
    if (direct.exists()) return direct.getAbsolutePath

    val buildWorkDir = System.getenv("BUILD_WORKING_DIRECTORY")
    if (buildWorkDir != null) {
      val fromWorkDir = new File(buildWorkDir, worldFile)
      if (fromWorkDir.exists()) return fromWorkDir.getAbsolutePath
    }

    worldFile
  }
}
