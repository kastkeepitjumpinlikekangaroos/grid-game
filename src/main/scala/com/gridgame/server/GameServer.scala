package com.gridgame.server

import com.gridgame.common.Constants
import com.gridgame.common.GameClock
import com.gridgame.common.WorldRegistry
import com.gridgame.common.model.Player
import com.gridgame.common.observability.Attrs
import com.gridgame.common.observability.Metrics
import com.gridgame.common.observability.Telemetry
import com.gridgame.common.protocol._
import com.gridgame.server.account.{AccountQueries, AuthDatabase, AuthService}
import com.gridgame.server.cluster.{ArenaDirector, ArenaHost, DirectorHost, MatchDirector, MatchServer, PartyDirector, ZoneDirector, ZoneHost}
import com.gridgame.server.game.{GameInstance, MatchJournal, MatchJournals, MatchOutcome, ProcessStatus}
import com.gridgame.server.lobby._
import com.gridgame.server.net._
import io.netty.channel.Channel

import java.net.InetSocketAddress
import java.util.UUID
import java.util.concurrent.ConcurrentHashMap
import java.util.concurrent.Executors
import java.util.concurrent.ScheduledExecutorService
import java.util.concurrent.TimeUnit
import scala.jdk.CollectionConverters._

/**
 * The server: its parts put together, and where every packet that passes the network's checks is
 * sent on to the part that handles it.
 *
 *  - net:     sockets, sessions, replay and rate limits, and the Outbox everything is sent through
 *  - account: logins, profiles and the leaderboard, over the account database
 *  - lobby:   lobbies, ranked matchmaking, and starting a lobby's match (MatchLauncher)
 *  - game:    one running match (GameInstance), which a lobby holds; bots play in one
 *
 * What spans them lives here: the players who are connected at all, a player joining, leaving or
 * going quiet, chat (ChatRelay), the end of a match (MatchEnd) and players' problem reports
 * (ProblemReports), kept in `reportsFolder` with the journal of the match each is about.
 *
 * The MMO's world is played on zone servers (design/mmo.md, *Going in, and leaving*): its zones'
 * director (`zones`) sends each player into it there. With a control port (`enableMatchServers`) the
 * zone servers are the ones that register on it; without one, `start` starts a zone server inside
 * this process (`startOwnZoneServer`), listening for players on `zonePort` (0: a port the system
 * chooses, which players are told), so one path takes everyone into the world, the tests' included.
 */
class GameServer(port: Int, reportsFolder: java.nio.file.Path = ProblemReports.defaultFolder(),
                 reportLimits: ProblemReports.Limits = ProblemReports.Limits(),
                 zonePort: Int = GameServer.zonePortWanted(),
                 zoneLingerMs: Long = ZoneDirector.LingerMs,
                 zoneSeats: String => Int = ZoneDirector.seatsOf,
                 worldSeats: Int = ZoneDirector.WorldSeats)
    extends PacketRouter with LobbyHost with DirectorHost with ZoneHost with ArenaHost {
  // Global state: all connected players regardless of lobby/game
  private val connectedPlayers = new ConcurrentHashMap[UUID, Player]()

  val rateLimiter = new RateLimiter()
  val replayGuard = new ReplayGuard()
  val sessions = new Sessions(rateLimiter, replayGuard)
  val outbox = new Outbox(sessions)

  val authDatabase = new AuthDatabase()
  private val auth = new AuthService(authDatabase, sessions, rateLimiter, outbox)
  private val accountQueries = new AccountQueries(authDatabase, outbox, id => connectedPlayers.containsKey(id))

  val lobbyManager = new LobbyManager()
  private[server] val launcher = new MatchLauncher(this)
  val rankedQueue = new RankedQueue(this, lobbyManager, launcher)
  val lobbyHandler = new LobbyHandler(this, lobbyManager, rankedQueue, launcher)
  private[server] val gameInstances = new ConcurrentHashMap[Short, GameInstance]()
  private val chat = new ChatRelay(lobbyManager, rateLimiter, outbox, getConnectedPlayer)
  private val matchEnd = new MatchEnd(lobbyManager, authDatabase, outbox, getConnectedPlayer, unregisterGameInstance)

  // The journals of matches that ended lately, for a report about one to be kept with it
  private[server] val finishedJournals = new MatchJournals()
  private[server] val reports = new ProblemReports(reportsFolder, outbox, sessions, rateLimiter, journalOf,
    playerId => {
      val name = sessions.accountNames.get(playerId)
      if (name != null) name else Option(connectedPlayers.get(playerId)).map(_.getName).getOrElse("?")
    }, reportLimits)

  private val cleanupExecutor: ScheduledExecutorService = Executors.newSingleThreadScheduledExecutor()

  // Who this server is to its players' clients, from one start to the next: they pin its key
  val identity: TlsProvider.Identity = TlsProvider.load()
  private val network = new ServerNetwork(port, identity.context, () => tcpHandler(), () => udpHandler(), outbox)

  // The control port: the match servers, if matches are played on them (enableMatchServers) rather
  // than here, and the zone servers the MMO's world is played on
  @volatile private var director: MatchDirector = _
  /** The MMO's zones' director (design/mmo.md): which zone server has the world, and who is on their
    * way into it. Null until there is a control port to hear zone servers on. */
  @volatile private[server] var zones: ZoneDirector = _
  /** The zone server inside this process, when it has no control port of its own (`start`). */
  @volatile private[server] var ownZoneServer: MatchServer = _
  /** The taverns' pits' director (design/mmo.md, *The tavern's pit*): their challenges, books and bouts, which are
    * played on the match servers registered on the control port (in a server started alone, on its zone server's
    * slots for them: `OwnArenaSlots`). Null until there is a control port. */
  @volatile private[server] var arenas: ArenaDirector = _
  /** The parties of players in the MMO's world (design/mmo.md, *Parties*), kept here as their members cross from zone
    * server to zone server. Null until there is a control port. */
  @volatile private[server] var parties: PartyDirector = _

  /**
   * Play every match on match servers rather than here (design/networking.md, *Match servers*):
   * listen for them on `controlPort`, where they prove they hold `secret`. A match waits `waitMs` at
   * most for one to have room for it. The MMO's world is played on those of them with room for a
   * zone. Before `start`.
   */
  def enableMatchServers(controlPort: Int, secret: Array[Byte], waitMs: Long = MatchDirector.WaitMs): MatchDirector = {
    val d = new MatchDirector(controlPort, secret, identity, this, waitMs)
    playZonesOn(d)
    d.bind()
    director = d
    launcher.remote = d
    d
  }

  /** The MMO's zones directed among the servers registered on `d`. */
  private def playZonesOn(d: MatchDirector): Unit = {
    val z = new ZoneDirector(() => d.registeredServers, this, lingerMs = zoneLingerMs, seatsOf = zoneSeats,
      worldSeats = worldSeats)
    d.zones = z
    zones = z
    launcher.zones = z
    // The taverns' pits, whose bouts the same director hands to match servers
    val a = new ArenaDirector(z, d, lobbyManager, this)
    d.arenas = a
    arenas = a
    // The parties of players, whose members cross from zone server to zone server
    val p = new PartyDirector(z, m => d.registeredServers.foreach(s => if (s.zones > 0 && s.link.isOpen) s.link.send(m)))
    z.fellowsOf = p.fellowsOf
    z.onOutOfTheWorld = p.outOfTheWorld
    d.parties = p
    parties = p
  }

  /**
   * The zone server a server with no control port plays the MMO's world on: a match server of no
   * matches and room for every zone of the world at once and a second copy of each (`OwnZoneRoom`),
   * inside this process, on `gamePort` (0: one the system chooses), which dials a control port of this
   * server's own on loopback, proved by a secret made now and never kept. Its players are told this
   * server's own address (`MatchServer.SameHostAsCentral`: whatever address they reached this one by) and
   * its port. Once only; `start` does it.
   */
  private[server] def startOwnZoneServer(gamePort: Int = zonePort): MatchServer = synchronized {
    if (ownZoneServer == null) {
      val secret = new Array[Byte](32)
      new java.security.SecureRandom().nextBytes(secret)
      val d = new MatchDirector(0, secret, identity, this, bindHost = "127.0.0.1")
      playZonesOn(d)
      d.bind()
      director = d
      val ms = new MatchServer(MatchServer.Config(gamePort, "127.0.0.1", d.boundPort, secret,
        publicHost = Some(MatchServer.SameHostAsCentral), capacity = Some(GameServer.OwnArenaSlots), zones = GameServer.OwnZoneRoom,
        centralIdentity = Some(identity.fingerprint), statusEveryMs = 0L))
      ms.start()
      ownZoneServer = ms
      println(s"The MMO's world: played on a zone server inside this one, on port ${ms.gamePort}")
    }
    ownZoneServer
  }

  // ── The MMO's zones' director (ZoneHost) ───────────────────────────────────

  def entryFailed(playerId: UUID, reason: Byte): Unit = lobbyHandler.worldEntryFailed(playerId, reason)

  def leftTheWorld(playerId: UUID): Unit = { lobbyHandler.outOfTheWorld(playerId); () }

  override def zonesAllClosed(): Unit = lobbyHandler.worldZonesClosed()

  override def zoneOpened(name: String, zone: UUID): Unit = { val a = arenas; if (a != null) a.zoneOpened(name) }

  override def arrivedInZone(playerId: UUID, name: String): Unit = {
    val a = arenas
    if (a != null) a.arrived(playerId)
    // Their party told where they are now
    val p = parties
    if (p != null) p.arrived(playerId)
  }

  // A login that replaces a session the server still holds open ends that session as leaving would
  sessions.onSessionReplaced = playerId => leaveEverything(playerId, connectedPlayers.get(playerId))
  // A session the server ends on purpose is told why, signed with its own token, before it is closed
  sessions.tellSessionEnded = (channel, playerId, reason) =>
    outbox.sendVia(new SessionEndPacket(outbox.nextSeq(), playerId, reason), channel)
  // A refresh token's exchange is confirmed once its client is heard on the session it started
  sessions.onExchangeConfirmed = family =>
    try authDatabase.confirmRefreshExchange(family)
    catch { case e: Exception => System.err.println(s"Auth: Could not confirm a refresh token's exchange: ${e.getMessage}") }

  // When expired refresh tokens were last cleared out of the database (the cleanup loop, hourly)
  @volatile private var refreshTokensPurgedAt = 0L

  // Its status line, if one was asked for (logStatusEvery)
  private val processStatus = new ProcessStatus
  @volatile private var saidIdle = true

  /**
   * A status line every `everyMs` while any match is played here (the MMO's world among them), and
   * once as the last ends: the matches and their players, how late their ticks ran, the CPU, GC and
   * heap, as a match server's says (ServerMain's `--status-seconds`; ops/kubernetes/CLAUDE.md, *The
   * MMO's world, from real clients*). None unless asked for. Before `start`.
   */
  def logStatusEvery(everyMs: Long): Unit = {
    processStatus.take()
    cleanupExecutor.scheduleAtFixedRate(() =>
      try logStatus() catch { case e: Throwable => System.err.println(s"Status line error: $e") },
      everyMs, everyMs, TimeUnit.MILLISECONDS)
  }

  private def logStatus(): Unit = {
    val since = processStatus.take()
    val played = gameInstances.values().asScala.toSeq
    // The zone server inside it, if it has one, is in this process and says nothing of its own: its
    // world's ticks are among the ones counted here. Zones played elsewhere: how many are in the world,
    // and how many crossings went through it (what each costs it: ops/kubernetes/loadtest.sh --cross)
    val own = ownZoneServer
    val z = zones
    val (zonesOpen, inZones) =
      if (own != null) (own.zonesHosted, own.zonePlayers)
      else if (z != null) (z.zonesOpen, z.inTheWorld)
      else (0, 0)
    val crossed = if (z != null) z.crossings else 0L
    val idle = played.isEmpty && zonesOpen == 0
    if (idle && saidIdle) return
    saidIdle = idle
    // Each zone of the zone server inside, by name: its players and its own ticks
    val eachZone = if (own != null) own.zonesStatus.map("; " + _).mkString else ""
    println(s"Server: status: ${played.size} match(es) playing, $zonesOpen zone(s), " +
      s"${played.iterator.map(_.registry.size).sum + inZones} players; $since; ${crossed - crossingsSaid} crossing(s)$eachZone")
    crossingsSaid = crossed
  }
  // Crossings the director had seen at the last status line
  private var crossingsSaid = 0L

  /** The handler each TCP connection's pipeline ends in. */
  private[server] def tcpHandler(): TcpHandler = new TcpHandler(sessions, rateLimiter, replayGuard, this)

  /** The handler of the UDP socket. */
  private[server] def udpHandler(): UdpHandler = new UdpHandler(sessions, rateLimiter, replayGuard, this)

  // Async gauges — read these atomically on each metric scrape
  private val meter = Telemetry.meter("com.gridgame.server")
  private val connectedPlayersGauge = meter.gaugeBuilder("gridgame.connections.active")
    .setDescription("Currently connected players")
    .setUnit("{player}")
    .ofLongs()
    .buildWithCallback { obs =>
      obs.record(connectedPlayers.size().toLong, io.opentelemetry.api.common.Attributes.empty())
    }
  private val activeLobbiesGauge = meter.gaugeBuilder("gridgame.lobbies.active")
    .setDescription("Active lobbies")
    .setUnit("{lobby}")
    .ofLongs()
    .buildWithCallback { obs =>
      obs.record(lobbyManager.getActiveLobbies.size.toLong, io.opentelemetry.api.common.Attributes.empty())
    }
  private val activeInstancesGauge = meter.gaugeBuilder("gridgame.instances.active")
    .setDescription("Active game instances")
    .setUnit("{instance}")
    .ofLongs()
    .buildWithCallback { obs =>
      obs.record(gameInstances.size().toLong, io.opentelemetry.api.common.Attributes.empty())
    }
  private val activeSessionsGauge = meter.gaugeBuilder("gridgame.sessions.active")
    .setDescription("Active session tokens")
    .setUnit("{session}")
    .ofLongs()
    .buildWithCallback { obs =>
      obs.record(sessions.sessionTokens.size().toLong, io.opentelemetry.api.common.Attributes.empty())
    }

  def start(): Unit = {
    println(s"Game server ${com.gridgame.common.BuildInfo.describe} starting on port $port (lobby mode)")
    // Players' clients check this the second time they connect, and every time after: publish it,
    // so a player can tell it from an impostor's the first time too
    println(s"Server identity: ${identity.fingerprint} (${identity.file})")
    network.bind()
    // No control port, no zone servers registering on it: the MMO's world on one inside this process
    if (director == null) startOwnZoneServer()

    // Schedule cleanup. Anything thrown is caught, an Error too: one escaping a periodic task
    // cancels it for good, and with it every timeout, session renewal and rate-limit sweep.
    cleanupExecutor.scheduleAtFixedRate(
      new Runnable { def run(): Unit = {
        try { cleanup() } catch {
          case e: Throwable =>
            System.err.println(s"Cleanup loop error (will retry): $e")
        }
      }},
      5, 5, TimeUnit.SECONDS
    )

    // Start ranked queue matchmaking
    rankedQueue.start()

    println(s"Game server started on port $port")

    // Block until TCP server channel closes
    network.awaitClose()
  }

  def getConnectedPlayer(playerId: UUID): Player = connectedPlayers.get(playerId)

  def unregisterGameInstance(lobbyId: Short): Unit = {
    val instance = gameInstances.remove(lobbyId)
    // Kept a while after: a player's report about the match they just played comes from its scoreboard
    if (instance != null) finishedJournals.keep(instance.journal)
  }

  /** The journal of the match with this id: a running one's, or one that ended lately. */
  private[server] def journalOf(matchId: UUID): Option[MatchJournal] =
    gameInstances.values().asScala.find(_.matchId == matchId).map(_.journal).orElse(finishedJournals.get(matchId))

  def registerGameInstance(lobbyId: Short, instance: GameInstance): Unit = {
    gameInstances.put(lobbyId, instance)
  }

  /** Handle an incoming packet from a TCP or UDP handler. */
  def handleIncomingPacket(packet: Packet, tcpCh: Channel, udpSender: InetSocketAddress): Unit = {
    val pktAttrs = Attrs.packet(packet.getType)
    Metrics.packetsReceived.add(1L, pktAttrs)
    val startNs = System.nanoTime()
    try {
      // Block TCP-only packet types arriving via UDP
      if (udpSender != null && packet.getType.tcp) {
        Metrics.packetsDropped.add(1L, Attrs.ReasonTcpOnlyOverUdp)
        return // TCP-only packets must not arrive over UDP
      }

      // For non-auth TCP packets, verify the packet's UUID matches the authenticated channel identity
      if (packet.getType != PacketType.AUTH_REQUEST && tcpCh != null) {
        val authenticatedId = sessions.channelToPlayer.get(tcpCh)
        if (authenticatedId == null) {
          // channelToPlayer is set during generateSessionToken — if missing, channel hasn't authenticated
          System.err.println(s"TCP: Packet from unauthenticated channel (no channelToPlayer binding)")
          Metrics.packetsDropped.add(1L, Attrs.ReasonUnauthenticated)
          return
        }
        if (packet.getPlayerId != null && !authenticatedId.equals(packet.getPlayerId)) {
          System.err.println(s"TCP: UUID mismatch — channel authenticated as ${authenticatedId.toString.substring(0, 8)} but packet claims ${packet.getPlayerId.toString.substring(0, 8)}")
          Metrics.packetsDropped.add(1L, Attrs.ReasonUuidMismatch)
          return
        }
      }

      // Anything a player's client sends, signed with their session, says it is still there. Only
      // its heartbeat used to, and that is a datagram: lose enough of them in a row and the cleanup
      // loop took the player for gone — out of their match, their session ended — while every step
      // and shot of theirs was still coming in.
      if (packet.getType != PacketType.AUTH_REQUEST) {
        val sender = connectedPlayers.get(packet.getPlayerId)
        if (sender != null) sender.updateHeartbeat()
      }

      packet.getType match {
        case PacketType.AUTH_REQUEST =>
          val request = packet.asInstanceOf[AuthRequestPacket]
          // An upload's connection logs in with its report's ticket, and is never a session
          if (request.getAction == AuthAction.UPLOAD) reports.handleUploadLogin(request, tcpCh)
          // A match server's login: never this server's
          else if (request.getAction == AuthAction.MATCH_JOIN) {
            if (tcpCh != null) outbox.sendVia(new AuthResponsePacket(outbox.nextSeq(), false, null, "Not a match server"), tcpCh)
          }
          else auth.handle(request, tcpCh)

        case PacketType.PROBLEM_REPORT =>
          if (tcpCh != null) reports.handleBegin(packet.asInstanceOf[ProblemReportPacket], tcpCh)

        case PacketType.MATCH_HISTORY =>
          accountQueries.handleMatchHistoryRequest(packet.asInstanceOf[MatchHistoryPacket], tcpCh)

        case PacketType.LEADERBOARD =>
          accountQueries.handleLeaderboardRequest(packet.asInstanceOf[LeaderboardPacket], tcpCh)

        case PacketType.RANKED_QUEUE =>
          handleRankedQueue(packet.asInstanceOf[RankedQueuePacket])

        case PacketType.CHAT_MESSAGE =>
          chat.handle(packet.asInstanceOf[ChatMessagePacket])

        case PacketType.LOBBY_ACTION =>
          val lobbyPacket = packet.asInstanceOf[LobbyActionPacket]
          val player = connectedPlayers.get(lobbyPacket.getPlayerId)
          if (player != null) {
            lobbyHandler.processLobbyAction(lobbyPacket, player)
          }

        case PacketType.PLAYER_JOIN =>
          handleGlobalConnect(packet.asInstanceOf[PlayerJoinPacket], tcpCh)

        case PacketType.HEARTBEAT =>
          handleGlobalHeartbeat(packet, udpSender)

        case _ =>
          // Route game packets to the player's active GameInstance
          val playerId = packet.getPlayerId
          val lobby = lobbyManager.getPlayerLobby(playerId)
          if (lobby != null && lobby.gameInstance != null && lobby.status == LobbyStatus.IN_GAME) {
            val instance = lobby.gameInstance
            val shouldBroadcast = instance.handler.processPacket(packet, tcpCh, udpSender)

            if (shouldBroadcast) {
              instance.broadcastToInstanceExcluding(relayed(instance, packet), packet.getPlayerId)
            }
          }
      }
    } catch {
      case e: IllegalArgumentException =>
        System.err.println(s"Invalid packet received: ${e.getMessage}")
        Metrics.packetsDropped.add(1L, Attrs.ReasonMalformed)
    } finally {
      val elapsedMs = (System.nanoTime() - startNs) / 1e6
      Metrics.packetProcessDuration.record(elapsedMs, pktAttrs)
    }
  }

  /** What the rest of the match is told about a packet the instance accepted from a player
    * (GameInstance.relayed). */
  private[server] def relayed(instance: GameInstance, packet: Packet): Packet = instance.relayed(packet)

  private def handleGlobalConnect(packet: PlayerJoinPacket, tcpCh: Channel): Unit = {
    val playerId = packet.getPlayerId
    val existingPlayer = connectedPlayers.get(playerId)
    // A player goes by the name they logged in with, not whatever their join says: taken from the
    // join, anyone could appear in a lobby, on a name plate or in chat as anyone else
    val loggedInAs = sessions.accountNames.get(playerId)
    val name = if (loggedInAs != null) loggedInAs else packet.getPlayerName

    if (existingPlayer != null) {
      existingPlayer.setTcpChannel(tcpCh)
      existingPlayer.setName(name)
      existingPlayer.setColorRGB(packet.getColorRGB)
      existingPlayer.updateHeartbeat()
    } else {
      val player = new Player(playerId, name, packet.getPosition, packet.getColorRGB, Constants.MAX_HEALTH)
      player.setTcpChannel(tcpCh)
      connectedPlayers.put(playerId, player)
    }

    if (tcpCh != null) {
      sessions.channelToPlayer.put(tcpCh, playerId)
    }

    Metrics.connectionsOpened.add(1L, Attrs.ConnTcpOpen)
    println(s"Global connect: ${playerId.toString.substring(0, 8)} ('$name')")

    // A client coming back to a match it is still in is sent the match (a rejoin). A join never
    // puts anyone into one: everyone in a match was registered when it started, and a player who
    // had left it (PLAYER_LEAVE) and joined again came back as a fresh player — full health,
    // wherever the join said, as whichever character it named.
    val lobby = lobbyManager.getPlayerLobby(playerId)
    if (lobby != null && lobby.gameInstance != null && lobby.status == LobbyStatus.IN_GAME &&
        lobby.gameInstance.registry.contains(playerId)) {
      lobby.gameInstance.handler.processPacket(packet, tcpCh, null)
    }
  }

  /** Take a player out of everything they were in: the ranked queue, their lobby and its match (a
    * lobby LEAVE does both), as their leaving would. */
  private def leaveEverything(playerId: UUID, player: Player): Unit = {
    rankedQueue.removePlayer(playerId)
    if (player != null && lobbyManager.getPlayerLobby(playerId) != null) {
      lobbyHandler.processLobbyAction(
        new LobbyActionPacket(outbox.nextSeq(), playerId, LobbyAction.LEAVE),
        player
      )
    }
  }

  private def handleRankedQueue(packet: RankedQueuePacket): Unit = {
    val playerId = packet.getPlayerId
    val player = connectedPlayers.get(playerId)
    if (player == null) return

    packet.getAction match {
      case RankedQueueAction.QUEUE_JOIN =>
        // Block queuing while in a casual lobby/game
        val currentLobby = lobbyManager.getPlayerLobby(playerId)
        if (currentLobby != null && currentLobby.status != LobbyStatus.FINISHED) return
        val elo = authDatabase.getEloByUUID(playerId)
        rankedQueue.addPlayer(playerId, packet.getCharacterId, elo, packet.getMode)

      case RankedQueueAction.QUEUE_LEAVE =>
        rankedQueue.removePlayer(playerId)

      case RankedQueueAction.CHARACTER_CHANGE =>
        rankedQueue.updateCharacter(playerId, packet.getCharacterId)

      case _ =>
    }
  }

  private def handleGlobalHeartbeat(packet: Packet, udpSender: InetSocketAddress): Unit = {
    val playerId = packet.getPlayerId
    val player = connectedPlayers.get(playerId)
    if (player != null) {
      player.updateHeartbeat()
      if (udpSender != null) {
        // Only update UDP address if sender IP matches the TCP connection IP
        val expectedAddr = sessions.playerTcpAddresses.get(playerId)
        if (expectedAddr != null && udpSender.getAddress.equals(expectedAddr)) {
          player.setUdpAddress(udpSender)
        }
      }
      // Echo heartbeat back over TCP to keep client's TCP read timeout alive
      outbox.sendOverTcp(player)(new HeartbeatPacket(outbox.nextSeq(), playerId))
      // Also update in the game instance if they're in one
      val lobby = lobbyManager.getPlayerLobby(playerId)
      if (lobby != null && lobby.gameInstance != null) {
        val instancePlayer = lobby.gameInstance.registry.get(playerId)
        if (instancePlayer != null) {
          instancePlayer.updateHeartbeat()
          if (udpSender != null) {
            val instanceExpectedAddr = sessions.playerTcpAddresses.get(playerId)
            if (instanceExpectedAddr != null && udpSender.getAddress.equals(instanceExpectedAddr)) {
              instancePlayer.setUdpAddress(udpSender)
            }
          }
        }
      }
    }
  }

  def handleDisconnect(channel: Channel): Unit = {
    Metrics.connectionsClosed.add(1L, Attrs.ConnTcpClose)
    val playerId = sessions.channelClosed(channel)
    if (playerId != null) {
      sessions.endSession(playerId)
      accountQueries.forget(playerId)
      lobbyHandler.cleanupPlayer(playerId)
      val player = connectedPlayers.remove(playerId)
      if (player != null) {
        println(s"Global disconnect: ${playerId.toString.substring(0, 8)} ('${player.getName}')")

        // Remove from ranked queue
        rankedQueue.removePlayer(playerId)

        // Remove from lobby
        val lobby = lobbyManager.getPlayerLobby(playerId)
        if (lobby != null) {
          val gi = lobby.gameInstance // snapshot to avoid NPE from concurrent game start
          if (gi != null) {
            gi.handler.handleDisconnect(channel)
          }
          lobbyHandler.processLobbyAction(
            new LobbyActionPacket(outbox.nextSeq(), playerId, LobbyAction.LEAVE),
            player
          )
        }
      }
    }
  }

  // ── The match servers' matches (DirectorHost) ──────────────────────────────

  def lobbyOfMatch(lobbyId: Short, matchId: UUID): Lobby = {
    val lobby = lobbyManager.getLobby(lobbyId)
    if (lobby != null && lobby.remoteMatch != null && lobby.remoteMatch.matchId == matchId) lobby else null
  }

  def matchFailed(lobby: Lobby, why: String): Unit = {
    System.err.println(s"Lobby ${lobby.id}'s match failed to start on its match server: $why")
    // A bout of a tavern's pit: its fighters are the world's, told nothing of a lobby; its pit calls it off
    if (lobby.isArena) {
      val a = arenas
      if (a != null) a.boutLost(lobby, s"it failed to start: $why")
      lobbyManager.removeLobby(lobby.id)
      return
    }
    val closed = new LobbyActionPacket(outbox.nextSeq(), lobby.hostId, LobbyAction.LOBBY_CLOSED, lobby.id)
    lobby.players.asScala.foreach(pid => Option(connectedPlayer(pid)).foreach(p => outbox.send(closed, p)))
    lobbyManager.removeLobby(lobby.id)
  }

  def playerLeftMatch(lobby: Lobby, playerId: UUID): Unit = {
    if (lobby.isArena) {
      val a = arenas
      if (a != null) a.leftBout(lobby, playerId)
      return
    }
    if (lobbyManager.getPlayerLobby(playerId) ne lobby) return
    val player = connectedPlayer(playerId)
    if (player != null) lobbyHandler.processLobbyAction(new LobbyActionPacket(outbox.nextSeq(), playerId, LobbyAction.LEAVE), player)
    else lobbyManager.leaveLobby(playerId)
  }

  def matchEnded(lobby: Lobby, outcome: MatchOutcome, journal: String): Unit = {
    if (journal != null) finishedJournals.keep(MatchJournal.received(outcome.matchId, journal))
    // A bout of a tavern's pit is kept as any match is, and its book settled on it
    val a = arenas
    if (lobby.isArena && a != null) a.boutEnded(lobby, outcome)
    matchEnd.recordRemote(lobby, outcome)
  }

  override def matchStarted(lobby: Lobby): Unit =
    if (lobby.isArena) { val a = arenas; if (a != null) a.boutStarted(lobby) }

  def matchLost(lobby: Lobby): Unit = {
    System.err.println(s"Lobby ${lobby.id}'s match server went away with its match unfinished")
    if (lobby.isArena) { val a = arenas; if (a != null) a.boutLost(lobby, "its match server went away") }
    lobby.status = LobbyStatus.FINISHED
    lobbyManager.removeLobby(lobby.id)
  }

  private def connectedPlayer(playerId: UUID): Player = connectedPlayers.get(playerId)

  /** A lobby's match is over (its time is up, or its practice was left): see MatchEnd. */
  def endGame(lobbyId: Short): Unit = matchEnd.endGame(lobbyId)

  /** One pass of the cleanup loop, every five seconds: players gone quiet, sessions past their
    * token's lifetime, stale rate-limit and replay state, and (hourly) refresh tokens run out. */
  private[server] def cleanup(now: Long = GameClock.now()): Unit = {
    val timeout = Constants.CLIENT_TIMEOUT_MS

    connectedPlayers.values().asScala.foreach { player =>
      if (now - player.getLastUpdateTime > timeout) {
        val playerId = player.getId
        connectedPlayers.remove(playerId)

        // Clean up session state (fixes leak). Everything a disconnect forgets, as the channel's
        // own disconnect won't find the player once its binding goes below.
        sessions.endSession(playerId)
        accountQueries.forget(playerId)
        lobbyHandler.cleanupPlayer(playerId)

        // Close TCP channel to force re-auth. Its disconnect forgets the rest of what the channel had.
        val raw = player.getTcpChannel
        if (raw != null) {
          val ch = raw.asInstanceOf[Channel]
          sessions.channelToToken.remove(ch)
          sessions.channelAuthFailures.remove(ch)
          sessions.channelToPlayer.remove(ch)
          if (ch.isOpen) ch.close()
        }

        // Leave the queue and the lobby the same way a disconnect does, so the other members are
        // told and a host who timed out closes their lobby instead of orphaning it.
        leaveEverything(playerId, player)

        println(s"Player timed out: ${playerId.toString.substring(0, 8)}")
      }
    }

    renewSessions(now)

    if (now - refreshTokensPurgedAt >= GameServer.RefreshPurgeIntervalMs) {
      refreshTokensPurgedAt = now
      // Caught here, or a database error would skip the rest of the pass
      try {
        val purged = authDatabase.purgeExpiredRefreshTokens(now)
        if (purged > 0) println(s"Auth: Deleted $purged refresh tokens of logins that ran out")
      } catch {
        case e: Exception => System.err.println(s"Auth: Could not delete expired refresh tokens: ${e.getMessage}")
      }
    }

    rateLimiter.cleanup()
    replayGuard.cleanupStale(connectedPlayers.keySet())
    reports.expire(now)
    finishedJournals.evict(now)

    if (connectedPlayers.size() > 0) {
      println(s"Server stats: ${connectedPlayers.size()} players connected, ${lobbyManager.getActiveLobbies.size} active lobbies")
    }
  }

  /** Sessions past their token's lifetime: one whose player is still connected is sent a new token
    * (signed with the old, which goes on signing until the client is heard using the new one), any
    * other ends (Sessions.renewTokens). */
  private[server] def renewSessions(now: Long): Unit =
    sessions.renewTokens(now,
      playerId => {
        val player = connectedPlayers.get(playerId)
        if (player == null || player.getTcpChannel == null) null else player.getTcpChannel.asInstanceOf[Channel]
      },
      (playerId, channel, token) => outbox.sendVia(new SessionTokenPacket(outbox.nextSeq(), playerId, token), channel))

  def stop(): Unit = {
    println("Stopping server...")

    cleanupExecutor.shutdown()
    rankedQueue.stop()

    // Stop all game instances
    gameInstances.values().asScala.foreach(_.stop())
    if (ownZoneServer != null) ownZoneServer.stop()
    if (arenas != null) arenas.stop()
    if (zones != null) zones.stop()
    if (director != null) director.stop()

    try {
      if (!cleanupExecutor.awaitTermination(5, TimeUnit.SECONDS)) {
        cleanupExecutor.shutdownNow()
      }
    } catch {
      case _: InterruptedException =>
        cleanupExecutor.shutdownNow()
        Thread.currentThread().interrupt()
    }

    authDatabase.close()
    reports.shutdown()
    network.stop()

    println("Server stopped.")
  }
}

object GameServer {
  /** How often the cleanup loop deletes the refresh tokens of logins that have run out. */
  val RefreshPurgeIntervalMs: Long = 3600000L

  /** The zones the zone server inside a server with no control port may host at once: every zone of the
    * world and a second copy of each (design/mmo.md, *Copies of a zone*); the insides of the towns'
    * buildings take none of it (*Buildings*). One process holds about one zone's crowd (*How many it
    * holds*): the room is for zones of a few players each, and for a copy of one whose seats were set low
    * (`--zone-seats`), not for the world at its seats. */
  val OwnZoneRoom: Int = WorldRegistry.MmoZones.size * 2

  /** The slots of matches the zone server inside a server with no control port has, for the bouts of the taverns' pits
    * alone (design/mmo.md, *The tavern's pit*: a lobby's match is played in the server itself there, as it always was):
    * a pit a tavern, fourteen taverns, a bout at most a slot (`MatchSpec.slotsFor`: six humans, no bots). */
  val OwnArenaSlots: Int = WorldRegistry.MmoInteriors.count(_.endsWith("_tavern"))

  /** The port the zone server inside a server with no control port listens on for players:
    * GRIDGAME_ZONE_PORT (ServerMain's `--zone-port`), or 0, a port the system chooses (its players are
    * told it), so any number of servers run side by side on one machine. A server players reach from
    * outside a firewall or a router names one, and opens it as it opens its own. */
  def zonePortWanted(env: String => String = System.getenv): Int =
    Option(env("GRIDGAME_ZONE_PORT")).map(_.trim).filter(_.nonEmpty).flatMap(_.toIntOption).filter(p => p >= 0 && p <= 65535).getOrElse(0)
}
