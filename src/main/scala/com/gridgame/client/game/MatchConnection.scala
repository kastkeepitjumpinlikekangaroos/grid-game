package com.gridgame.client.game

import com.gridgame.client.diagnostics.Diagnostics
import com.gridgame.client.i18n.Messages
import com.gridgame.client.net.{KnownServers, NetworkThread}
import com.gridgame.common.diagnostics.Recording.IncidentKind
import com.gridgame.common.protocol._

import java.net.InetAddress
import java.util.concurrent.atomic.{AtomicLong, AtomicReference}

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
 *
 * Crossing a gate into the next zone (design/mmo.md, *Crossing*; ZoneChange) is a second connection:
 * the zone we leave tells us we are crossing (GAME_EVENT CROSSING, by TCP: the cut, after which nothing
 * it says is taken), the server we are logged in to sends us where the next zone is (MATCH_ASSIGN, as
 * ever), and we connect there **before** closing the connection we are leaving: once the new one has let
 * us in (and the CROSSING has been heard: what the new zone says before it is held until then, so
 * nothing of it is taken before the last zone is forgotten), it is the zone's connection, and the old one
 * is closed. Neither its loss nor anything it says counts after the cut. A crossing that comes to
 * nothing (the new connection refused or lost, or nothing at all within `CrossingTimeoutMs`) goes back
 * into the world at the hub, as a lost zone server does: never left in neither zone.
 */
trait MatchConnection { this: GameClient =>
  // The connection to the match or zone we are in, and whether it has let us in. In the app a
  // NetworkThread; a test's, anything it names a connection by
  @volatile private var matchThread: NetworkThread = _
  @volatile private var matchConn: AnyRef = _
  @volatile private var matchJoined = false
  // A crossing's connection to the next zone, until it takes `matchConn`'s place, and whether it has let us in
  @volatile private var arrivingThread: NetworkThread = _
  @volatile private var arrivingConn: AnyRef = _
  @volatile private var arrivingIn = false
  // The zone we are in has said we are crossing (its CROSSING): nothing more of it is taken
  @volatile private var crossedOut = false
  // What the next zone said before the last one's CROSSING was heard, held until it is
  private val held = new java.util.ArrayList[Packet]()
  private val crossingLock = new Object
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

  /** A packet about the zone, while we are between two (the cut heard, not yet let into the next): it
    * goes nowhere. To the zone we left it would be another zone's; to the server we are logged in to,
    * nothing's. */
  private[game] def betweenZones(packet: Packet): Boolean = crossedOut && MatchConnection.goesToMatch(packet)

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

  /** Into the world already, a MATCH_ASSIGN is a crossing's: the zone we are in stays until the next has
    * let us in. Otherwise it is a match's, or the world's as we go in: whatever came before goes first. A trip to a
    * bout of a tavern's pit and back is crossings too (Pits), though the bout is a match. */
  private def crossing: Boolean = (isMmoMode || arenaTrip != null) && matchConn != null && (matchJoined || crossedOut)

  /** The connection we are on is done with, for whatever comes next (a bout left, or over: Pits): nothing more it
    * says is taken, nor its loss counted, and the next connection takes its place once it lets us in. */
  private[game] def cutTheMatch(): Unit = crossingLock.synchronized {
    if (matchConn != null) {
      crossedOut = true
      held.forEach(p => enqueuePacket(p))
      held.clear()
      if (arrivingIn) takeTheNextZone()
    }
  }

  private def connectToMatch(address: InetAddress, port: Int, ticket: Array[Byte], fingerprint: String): Unit = {
    val crossingNow = crossing
    if (crossingNow) closeArriving() else closeMatchConnection()
    val host = MatchConnection.hostFor(address, serverHost)
    // Held to the key the server we trust said it has: no first meeting taken on trust
    val known = KnownServers.inMemory()
    known.trust(host, port, fingerprint)
    val self = new AtomicReference[NetworkThread]()
    val thread = new NetworkThread(host, port, p => heardFromServer(self.get, p), () => heartbeatOn(self.get), knownServers = known)
    self.set(thread)
    thread.tap = packetTap
    thread.disconnectCallback = () => connectionDropped(thread)
    if (crossingNow) crossingLock.synchronized { arrivingThread = thread; arrivingConn = thread; arrivingIn = false }
    try {
      thread.start()
      thread.waitForReady()
    } catch {
      case e: Exception =>
        System.err.println(s"GameClient: Couldn't reach the match server at $host:$port: ${e.getMessage}")
        Diagnostics.incident(IncidentKind.Disconnect, s"couldn't reach the match server at $host:$port: ${e.getMessage}")
        thread.shutdown()
        if (crossingNow) arrivalFailed(thread)
        // Back from a bout to a tavern whose server we couldn't reach: into the world again, as a lost zone server
        else if (arenaTrip != null) lostTheMatchServer(wasIn = true)
        else outOfTheMatch()
        return
    }
    if (!crossingNow) { matchThread = thread; matchConn = thread }
    println(s"GameClient: Connected to ${if (crossingNow) "the next zone's server" else "the match server"} at $host:$port")
    val token = java.util.Arrays.copyOf(ticket, com.gridgame.common.Constants.REFRESH_TOKEN_SIZE)
    thread.send(new AuthRequestPacket(sequenceNumber.getAndIncrement(), AuthAction.MATCH_JOIN, token))
  }

  /**
   * A packet from a match or zone server, on its connection's thread (`conn`: the NetworkThread, or
   * whatever a test names a connection by). From the one we are in: everything goes to the packet
   * thread, but after its CROSSING, the cut (nothing of the zone we are leaving is taken after it). From
   * a crossing's new connection: once it has let us in and the cut has been heard, everything; before the
   * cut, held for it. From any other, nothing: a connection we have finished with.
   */
  private[client] def heardFromServer(conn: AnyRef, packet: Packet): Unit = {
    if (conn == null) return
    if (conn eq arrivingConn) return heardFromNextZone(conn, packet)
    if (!(conn eq matchConn)) return
    packet.getType match {
      case PacketType.AUTH_RESPONSE =>
        val answer = packet.asInstanceOf[AuthResponsePacket]
        if (answer.getSuccess) {
          matchJoined = true
          // At once, not a second on: the match server learns where to send our datagrams from it, and
          // until it has, everything the match says of everyone else by datagram is lost
          heartbeatOn(matchThread)
        } else {
          System.err.println(s"GameClient: The match server refused us: ${answer.getMessage}")
          Diagnostics.incident(IncidentKind.Disconnect, s"the match server refused us: ${answer.getMessage}")
          closeMatchConnection()
          if (arenaTrip != null) lostTheMatchServer(wasIn = true) else outOfTheMatch()
        }
      case PacketType.SESSION_TOKEN => // taken up by the network thread as it arrived
      case PacketType.HEARTBEAT =>
        val sentNs = matchHeartbeatSentAtNs.getAndSet(0L)
        if (sentNs > 0) noteRoundTrip((System.nanoTime() - sentNs) / 1e6)
      case _ if crossedOut => // the zone we are leaving: past the cut
      case PacketType.GAME_EVENT if MatchConnection.isCrossingOut(packet) =>
        // The cut: everything after it of this zone is passed over, and whatever the next zone has said
        // already follows it to the packet thread
        crossingLock.synchronized {
          crossedOut = true
          enqueuePacket(packet)
          held.forEach(p => enqueuePacket(p))
          held.clear()
          if (arrivingIn) takeTheNextZone()
        }
      case _ => enqueuePacket(packet)
    }
  }

  /** From a crossing's new connection: its login's answer; the rest the next zone's, held until the cut. */
  private def heardFromNextZone(conn: AnyRef, packet: Packet): Unit = packet.getType match {
    case PacketType.AUTH_RESPONSE =>
      val answer = packet.asInstanceOf[AuthResponsePacket]
      if (answer.getSuccess) {
        heartbeatOn(arrivingThread)
        crossingLock.synchronized {
          arrivingIn = true
          if (crossedOut) takeTheNextZone()
        }
      } else {
        System.err.println(s"GameClient: The next zone's server refused us: ${answer.getMessage}")
        Diagnostics.incident(IncidentKind.Disconnect, s"the next zone's server refused us: ${answer.getMessage}")
        arrivalFailed(conn)
      }
    case PacketType.SESSION_TOKEN =>
    case PacketType.HEARTBEAT =>
    case _ => crossingLock.synchronized(if (crossedOut) enqueuePacket(packet) else held.add(packet))
  }

  /** The next zone's connection has let us in, and the last zone's cut has been heard: it is the zone's
    * connection now, and the one we crossed out of is closed. Under `crossingLock`. */
  private def takeTheNextZone(): Unit = {
    val old = matchThread
    matchThread = arrivingThread
    matchConn = arrivingConn
    matchJoined = true
    arrivingThread = null
    arrivingConn = null
    arrivingIn = false
    crossedOut = false
    if (old != null) {
      old.sessionToken = null
      old.shutdown()
    }
  }

  /** A crossing's new connection came to nothing (it couldn't be reached, refused our ticket, or dropped
    * before letting us in): if we have left the last zone, back into the world at the hub. */
  private def arrivalFailed(conn: AnyRef): Unit = {
    val leftTheLast = crossingLock.synchronized {
      if (!(conn eq arrivingConn)) false
      else {
        closeArriving()
        crossedOut
      }
    }
    if (leftTheLast) lostOnTheWay()
  }

  /** In neither zone, and nothing will put us in one: into the world again, at the hub, the chat saying
    * why (as a lost zone server does: once every ReentryEveryMs at most, else out to the browser). */
  private[game] def lostOnTheWay(): Unit = {
    Diagnostics.incident(IncidentKind.Disconnect, "a crossing into the next zone came to nothing: going in again at the hub")
    closeMatchConnection()
    lostTheMatchServer(wasIn = true, notice = Messages.t("The way through the gate failed: back at the hub"))
  }

  private def heartbeatOn(t: NetworkThread): Unit = {
    if (t == null) return
    if ((t eq matchThread) && matchJoined) {
      matchHeartbeatSentAtNs.set(System.nanoTime())
      t.send(new HeartbeatPacket(sequenceNumber.getAndIncrement(), localPlayerId))
    } else if ((t eq arrivingThread) && arrivingIn) {
      t.send(new HeartbeatPacket(sequenceNumber.getAndIncrement(), localPlayerId))
    }
  }

  private def connectionDropped(thread: NetworkThread): Unit = {
    if (thread eq arrivingThread) { arrivalFailed(thread); return }
    if (!(matchThread eq thread)) return
    // The zone we are crossing out of, gone as we go: what we wait for is the next
    if (crossedOut) return
    val wasIn = matchJoined
    matchThread = null
    matchConn = null
    matchJoined = false
    if (clientState == ClientState.PLAYING) lostTheMatchServer(wasIn)
  }

  /**
   * The connection to the server our match or world is played on dropped while we played (`wasIn`:
   * after it had let us in). In the MMO's world we go in again, at the hub, once in a while at most;
   * anywhere else we are out of the match, back in the browser.
   */
  private[client] def lostTheMatchServer(wasIn: Boolean,
                                         notice: String = Messages.t("Lost the connection to the world: back at the hub")): Unit = {
    val now = System.nanoTime()
    // A bout's server letting us go (after its scores, or gone): the central server sends us back to the tavern,
    // and the trip's watchdog has us go in again at the hub should it never
    val trip = arenaTrip
    if (trip != null && trip.inBout && !trip.returning) return
    if (trip != null && (trip.returning || !trip.inBout)) {
      // On the way back, or never there: into the world again at the hub
      Diagnostics.incident(IncidentKind.Disconnect, "a trip to or from a bout of a tavern's pit came to nothing: going in again")
      arenaTrip = null
      isMmoMode = true
      lastReentryNs = now
      goBackIntoTheWorld(notice)
      return
    }
    if (isMmoMode && wasIn && (lastReentryNs == 0L || now - lastReentryNs > MatchConnection.ReentryEveryMs * 1000000L)) {
      Diagnostics.incident(IncidentKind.Disconnect, "the connection to the world's server dropped: going in again")
      lastReentryNs = now
      goBackIntoTheWorld(notice)
    } else {
      Diagnostics.incident(IncidentKind.Disconnect, "the connection to the match server dropped in a match")
      outOfTheMatch()
    }
  }

  /** Into the world again, at the hub: nothing of where we were is kept (it went with its server), the
    * match's window stays up meanwhile, and the chat says why once we are in. */
  private def goBackIntoTheWorld(notice: String): Unit = {
    reenteringWorld = true
    worldNotice = notice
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

  /** A crossing's new connection, if there is one, let go of, and what it had said with it. */
  private def closeArriving(): Unit = crossingLock.synchronized {
    val t = arrivingThread
    arrivingThread = null
    arrivingConn = null
    arrivingIn = false
    held.clear()
    if (t != null) {
      t.sessionToken = null
      t.shutdown()
    }
  }

  /** Done with the match server: the match is over for us, we left it, or our session ended. */
  def closeMatchConnection(): Unit = {
    closeArriving()
    val t = matchThread
    matchThread = null
    matchConn = null
    matchJoined = false
    crossedOut = false
    assignedAddress = null
    if (t != null) {
      t.sessionToken = null
      t.shutdown()
    }
  }

  // ── A test's own connections (no sockets) ──────────────────────────────────

  /** The connection to the zone we are in is `conn` (a test's name for one), which has let us in. */
  private[client] def inZoneOn(conn: AnyRef): Unit = { matchConn = conn; matchJoined = true; crossedOut = false }

  /** A crossing's new connection is `conn` (a test's), logging in. */
  private[client] def arrivingOn(conn: AnyRef): Unit = crossingLock.synchronized { arrivingConn = conn; arrivingIn = false }

  /** Is `conn` the connection to the zone we are in now? */
  private[client] def isZoneConnection(conn: AnyRef): Boolean = (conn ne null) && (conn eq matchConn)
}

object MatchConnection {
  /** How often at most we go back into the world by ourselves when its server is lost. */
  val ReentryEveryMs = 5000L

  /** How long a crossing may take, from the cut to the next zone letting us in, before we give up on it
    * and go in again at the hub. Far past what one takes (half a second is the aim). */
  val CrossingTimeoutMs = 15000L

  /** Where to connect for a MATCH_ASSIGN's address: that one, or, given 0.0.0.0 (a zone server inside
    * the server we are logged in to: `MatchServer.SameHostAsCentral`), the host we logged in to, by
    * whatever name or address we reached it. */
  def hostFor(address: InetAddress, loggedInTo: String): String =
    if (address.isAnyLocalAddress) loggedInTo else address.getHostAddress

  /** Packets about the match we are playing: to its match server, while there is one. */
  def goesToMatch(packet: Packet): Boolean = packet.getType match {
    case PacketType.PLAYER_UPDATE | PacketType.PROJECTILE_UPDATE | PacketType.ITEM_UPDATE | PacketType.TRAP_UPDATE |
         PacketType.TILE_UPDATE | PacketType.COOLDOWN_RESET | PacketType.QUEST | PacketType.GOLD | PacketType.ARENA |
         PacketType.PARTY => true
    case PacketType.CHAT_MESSAGE => packet.asInstanceOf[ChatMessagePacket].getScope != ChatScope.LOBBY
    case _ => false
  }

  /** Is this the zone we are in saying we are going through a gate (the cut), or out to a bout of its pit? */
  def isCrossingOut(packet: Packet): Boolean = packet match {
    case e: GameEventPacket => e.getEventType == GameEvent.CROSSING &&
      (e.getRank == CrossingWord.GOING || e.getRank == CrossingWord.TO_THE_ARENA)
    case _ => false
  }
}
