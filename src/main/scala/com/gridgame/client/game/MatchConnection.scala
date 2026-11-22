package com.gridgame.client.game

import com.gridgame.client.diagnostics.Diagnostics
import com.gridgame.client.i18n.Messages
import com.gridgame.client.net.{KnownServers, NetworkThread}
import com.gridgame.common.diagnostics.Recording.IncidentKind
import com.gridgame.common.protocol._

import java.net.InetAddress
import java.util.concurrent.atomic.AtomicLong

/**
 * The connection to a match server, while a match is played on one (design/networking.md, *Match
 * servers*). The server we are logged in to says where (MATCH_ASSIGN: the address with our ticket,
 * then the key the server there will show); we connect, holding it to that key and no other, log in
 * with the ticket (AUTH_REQUEST MATCH_JOIN), and from then on what the match server sends us goes to
 * `processPacket` like anything else, and what we send about the match goes to it ([[goesToMatch]]).
 * The session we are logged in on stays open beside it, for the lobby, chat and the rest.
 *
 * It ends when the match does: we leave it, the match server lets us go after the scoreboard, or the
 * connection drops. Dropped while we are still playing, we are out of the match, as we would be on
 * one server: the lobby is told we left and we are back in the browser (`lobbyClosedListener`).
 *
 * The MMO's world is played on a zone server the same way (design/mmo.md, *Going in, and leaving*):
 * the server we are logged in to sends us there when we ask to go in. Its connection dropping while we
 * play in it (its server went away, or our way to it broke) doesn't send us to the browser: we ask to
 * go in again (`goBackIntoTheWorld`), the match's window stays up, and we arrive at the hub on whichever
 * server has the world now, the chat saying why (`worldNotice`). Not more than once every
 * `ReentryEveryMs`: dropped again as soon, we are out, to the browser.
 */
trait MatchConnection { this: GameClient =>
  @volatile private var matchThread: NetworkThread = _
  // Logged in to it: from then on, the match's packets go to it
  @volatile private var matchJoined = false
  // The ADDRESS part of a MATCH_ASSIGN, waiting for its IDENTITY
  @volatile private var assignedAddress: MatchAssignPacket = _
  private val matchHeartbeatSentAtNs = new AtomicLong(0L)
  // Asking to go back into the world, its zone's server lost: the line the chat says once we are in
  // again, and when we last asked (System.nanoTime; 0: never)
  @volatile private[game] var reenteringWorld = false
  @volatile private[game] var worldNotice: String = _
  @volatile private var lastReentryNs = 0L

  /** Whether we are playing on a match server. */
  def onMatchServer: Boolean = matchJoined

  /** What a packet of ours is about: a match's, which goes to its match server when there is one. */
  private[game] def matchPacketSender(packet: Packet): NetworkThread = {
    val t = matchThread
    if (t != null && matchJoined && MatchConnection.goesToMatch(packet)) t else null
  }

  private[game] def handleMatchAssign(packet: MatchAssignPacket): Unit = packet.getPart match {
    case MatchAssignPart.ADDRESS => assignedAddress = packet
    case MatchAssignPart.IDENTITY =>
      val at = assignedAddress
      assignedAddress = null
      if (at != null) {
        // Connecting waits for the handshake: not on the packet thread
        val t = new Thread(() => connectToMatch(at.getAddress, at.getPort, at.getTicket, packet.fingerprint), "MatchConnect")
        t.setDaemon(true)
        t.start()
      }
    case _ =>
  }

  private def connectToMatch(address: InetAddress, port: Int, ticket: Array[Byte], fingerprint: String): Unit = {
    closeMatchConnection()
    val host = MatchConnection.hostFor(address, serverHost)
    // Held to the key the server we trust said it has: no first meeting taken on trust
    val known = KnownServers.inMemory()
    known.trust(host, port, fingerprint)
    val thread = new NetworkThread(host, port, p => matchPacket(p), () => sendMatchHeartbeat(), knownServers = known)
    thread.tap = packetTap
    thread.disconnectCallback = () => matchConnectionLost(thread)
    try {
      thread.start()
      thread.waitForReady()
    } catch {
      case e: Exception =>
        System.err.println(s"GameClient: Couldn't reach the match server at $host:$port: ${e.getMessage}")
        Diagnostics.incident(IncidentKind.Disconnect, s"couldn't reach the match server at $host:$port: ${e.getMessage}")
        thread.shutdown()
        outOfTheMatch()
        return
    }
    matchThread = thread
    println(s"GameClient: Connected to the match server at $host:$port")
    val token = java.util.Arrays.copyOf(ticket, com.gridgame.common.Constants.REFRESH_TOKEN_SIZE)
    thread.send(new AuthRequestPacket(sequenceNumber.getAndIncrement(), AuthAction.MATCH_JOIN, token))
  }

  /** A packet from the match server, on its network thread: our login's answer and the heartbeat's echo
    * are the connection's own; everything else is the match's. */
  private def matchPacket(packet: Packet): Unit = packet.getType match {
    case PacketType.AUTH_RESPONSE =>
      val answer = packet.asInstanceOf[AuthResponsePacket]
      if (answer.getSuccess) {
        matchJoined = true
        // At once, not a second on: the match server learns where to send our datagrams from it, and
        // until it has, everything the match says of everyone else by datagram is lost
        sendMatchHeartbeat()
      } else {
        System.err.println(s"GameClient: The match server refused us: ${answer.getMessage}")
        Diagnostics.incident(IncidentKind.Disconnect, s"the match server refused us: ${answer.getMessage}")
        closeMatchConnection()
        outOfTheMatch()
      }
    case PacketType.SESSION_TOKEN => // taken up by the network thread as it arrived
    case PacketType.HEARTBEAT =>
      val sentNs = matchHeartbeatSentAtNs.getAndSet(0L)
      if (sentNs > 0) noteRoundTrip((System.nanoTime() - sentNs) / 1e6)
    case _ => enqueuePacket(packet)
  }

  private def sendMatchHeartbeat(): Unit = {
    val t = matchThread
    if (t != null && matchJoined) {
      matchHeartbeatSentAtNs.set(System.nanoTime())
      t.send(new HeartbeatPacket(sequenceNumber.getAndIncrement(), localPlayerId))
    }
  }

  private def matchConnectionLost(thread: NetworkThread): Unit = {
    if (!(matchThread eq thread)) return
    val wasIn = matchJoined
    matchThread = null
    matchJoined = false
    if (clientState == ClientState.PLAYING) lostTheMatchServer(wasIn)
  }

  /**
   * The connection to the server our match or world is played on dropped while we played (`wasIn`:
   * after it had let us in). In the MMO's world we go in again, at the hub, once in a while at most;
   * anywhere else we are out of the match, back in the browser.
   */
  private[client] def lostTheMatchServer(wasIn: Boolean): Unit = {
    val now = System.nanoTime()
    if (isMmoMode && wasIn && (lastReentryNs == 0L || now - lastReentryNs > MatchConnection.ReentryEveryMs * 1000000L)) {
      Diagnostics.incident(IncidentKind.Disconnect, "the connection to the world's server dropped: going in again")
      lastReentryNs = now
      goBackIntoTheWorld()
    } else {
      Diagnostics.incident(IncidentKind.Disconnect, "the connection to the match server dropped in a match")
      outOfTheMatch()
    }
  }

  /** Into the world again, at the hub: nothing of where we were is kept (it went with its server), the
    * match's window stays up meanwhile, and the chat says why once we are in. */
  private def goBackIntoTheWorld(): Unit = {
    reenteringWorld = true
    worldNotice = Messages.t("Lost the connection to the world: back at the hub")
    forgetMatch()
    joinMmo()
  }

  /** The server we are logged in to couldn't take us back into the world: out, to the browser. */
  private[game] def reentryRefused(): Unit = {
    forgetReentry()
    returnToLobbyBrowser()
    val listener = lobbyClosedListener
    if (listener != null) listener()
  }

  /** In the world again (its GAME_STARTING): the line saying why, now the chat has been cleared for it. */
  private[game] def backInTheWorld(): Unit = {
    val notice = worldNotice
    forgetReentry()
    if (notice != null) addLobbySystemMessage(notice)
  }

  private[game] def forgetReentry(): Unit = {
    reenteringWorld = false
    worldNotice = null
  }

  /** We can't play the match: the lobby is told we left it, and we are back in the browser. */
  private def outOfTheMatch(): Unit = {
    send(new LobbyActionPacket(sequenceNumber.getAndIncrement(), localPlayerId, LobbyAction.LEAVE))
    returnToLobbyBrowser()
    val listener = lobbyClosedListener
    if (listener != null) listener()
  }

  /** Done with the match server: the match is over for us, we left it, or our session ended. */
  def closeMatchConnection(): Unit = {
    val t = matchThread
    matchThread = null
    matchJoined = false
    assignedAddress = null
    if (t != null) {
      t.sessionToken = null
      t.shutdown()
    }
  }
}

object MatchConnection {
  /** How often at most we go back into the world by ourselves when its server is lost. */
  val ReentryEveryMs = 5000L

  /** Where to connect for a MATCH_ASSIGN's address: that one, or, given 0.0.0.0 (a zone server inside
    * the server we are logged in to: `MatchServer.SameHostAsCentral`), the host we logged in to, by
    * whatever name or address we reached it. */
  def hostFor(address: InetAddress, loggedInTo: String): String =
    if (address.isAnyLocalAddress) loggedInTo else address.getHostAddress

  /** Packets about the match we are playing: to its match server, while there is one. */
  def goesToMatch(packet: Packet): Boolean = packet.getType match {
    case PacketType.PLAYER_UPDATE | PacketType.PROJECTILE_UPDATE | PacketType.ITEM_UPDATE | PacketType.TRAP_UPDATE |
         PacketType.TILE_UPDATE | PacketType.COOLDOWN_RESET => true
    case PacketType.CHAT_MESSAGE => packet.asInstanceOf[ChatMessagePacket].getScope != ChatScope.LOBBY
    case _ => false
  }
}
