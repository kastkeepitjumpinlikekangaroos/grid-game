package com.gridgame.server

import com.gridgame.common.{Constants, WorldRegistry}
import com.gridgame.common.model._
import com.gridgame.common.protocol._
import com.gridgame.server.cluster.MatchServer
import com.gridgame.server.game.{Arrivals, GameInstance}
import com.gridgame.server.lobby.{Lobby, LobbyStatus}
import io.netty.buffer.ByteBuf
import io.netty.channel.embedded.EmbeddedChannel
import org.junit.After
import org.junit.Assert._
import org.junit.Test

import java.util.UUID
import scala.collection.mutable

/**
 * The MMO's world (design/mmo.md) as clients drive it: through GameServer, which keeps the world's
 * lobby and sends each player to the zone server the world is played on, and through that zone server,
 * which they log in to with the ticket they were sent (the one GameServer starts inside itself when it
 * has no control port: the same zone server, control link and director as a cluster's). The first to
 * ask opens it, everyone after arrives in the same one while it runs, each at its hub and told of
 * everyone there as everyone there is told of them, and only of what is near them (told by range:
 * `NearbyTest` has the whole of that); it has no opening, no end and no clock, and R is ready at once;
 * a death brings a player back in the region they fell in; nobody is let in from a lobby or past its
 * seats, it is listed nowhere, and the last to leave closes it. The zone's match is begun, not started,
 * as the end-to-end tests' are, so nothing ticks but what the test ticks. ZoneServerTest (e2e) has the
 * zone servers themselves, over real sockets.
 */
class MmoWorldTest {
  import ServerTestKit.server
  import MmoWorldTest.{udp, zone}
  // The zone server up before anyone asks to go in (it registers with GameServer as it starts)
  require(zone != null)

  private var seq = 0
  private def nextSeq(): Int = { seq += 1; seq }
  private val clients = mutable.Buffer[Client]()
  private val datagrams = mutable.Map[java.net.InetSocketAddress, mutable.Buffer[Packet]]()

  private def waitUntil(what: String, ms: Long = 15000)(cond: => Boolean): Unit = {
    val end = System.currentTimeMillis() + ms
    while (!cond) {
      if (System.currentTimeMillis() > end) throw new AssertionError(s"timed out waiting for $what")
      Thread.sleep(5)
    }
  }

  private class Client(val name: String) {
    val id: UUID = UUID.randomUUID()
    // Its session's connection to GameServer, and its connection to the zone server once sent there
    val channel = new ServerTestKit.PeerChannel()
    @volatile var zoneChannel: ServerTestKit.PeerChannel = _
    // The connection to the zone server it crossed out of, while it is still open
    @volatile var leftChannel: ServerTestKit.PeerChannel = _
    val address = new java.net.InetSocketAddress("127.0.0.1", ServerTestKit.freshPort())
    datagrams(address) = mutable.Buffer.empty
    // What GameServer sent it, read off its channel and not yet handed to the test
    private val fromCentral = mutable.Buffer[Packet]()
    server.sessions.channelToPlayer.put(channel, id) // as a login binds it
    server.sessions.playerTcpAddresses.put(id, address.getAddress)
    send(new PlayerJoinPacket(nextSeq(), id, new Position(1, 1), 0xFF3366CC, name))
    clients += this

    def send(p: Packet): Unit = server.handleIncomingPacket(p, channel, null)

    /** By UDP to the zone server, from the client's address. */
    def sendUdp(p: Packet): Unit = zone.handleIncomingPacket(p, null, address)

    def heartbeat(): Unit = sendUdp(new HeartbeatPacket(nextSeq(), id))

    /** A step, as the client sends one. */
    def step(x: Int, y: Int): Unit = {
      Thread.sleep(55)
      val p = player
      sendUdp(new PlayerUpdatePacket(nextSeq(), id, Packet.getCurrentTimestamp, new Position(x, y), p.getColorRGB,
        p.getHealth, 0, 0, p.getCharacterId, p.getTeamId, p.getServerMoves, 0, 0))
    }

    private def readCentral(): Unit = fromCentral ++=
      Iterator.continually(channel.readOutbound[ByteBuf]()).takeWhile(_ != null).map(ServerTestKit.decode)

    /**
     * Go in (the MMO page's Enter the World): GameServer answers at once if it refuses, and otherwise sends where to go
     * once the zone's server expects us (MATCH_ASSIGN: its address and a ticket, then its key), where
     * we log in with the ticket, as the client does, and say where our datagrams come from.
     */
    def enter(charId: Byte = CharacterId.Wizard.id): Unit = {
      send(new LobbyActionPacket(nextSeq(), id, Packet.getCurrentTimestamp, LobbyAction.MMO_JOIN, 0.toShort,
        0.toByte, 0.toByte, 0.toByte, 0.toByte, 0.toByte, "", charId))
      def answered: Option[Packet] = {
        readCentral()
        fromCentral.find {
          case l: LobbyActionPacket => l.getAction == LobbyAction.ACTION_FAILED
          case m: MatchAssignPacket => m.getPart == MatchAssignPart.IDENTITY
          case _ => false
        }
      }
      waitUntil(s"$name to be refused or sent where to go")(answered.isDefined)
      if (answered.exists(_.isInstanceOf[MatchAssignPacket])) {
        val ticket = fromCentral.collect { case m: MatchAssignPacket if m.getPart == MatchAssignPart.ADDRESS => m.getTicket }.last
        zoneChannel = new ServerTestKit.PeerChannel()
        zone.handleIncomingPacket(new AuthRequestPacket(nextSeq(), AuthAction.MATCH_JOIN,
          java.util.Arrays.copyOf(ticket, Constants.REFRESH_TOKEN_SIZE)), zoneChannel, null)
        heartbeat() // where its datagrams go, as a client's first heartbeat on the zone server says
      }
    }

    def leave(): Unit = send(new LobbyActionPacket(nextSeq(), id, LobbyAction.LEAVE))

    /** Through a gate: sent where the zone across is (MATCH_ASSIGN), it logs in there on a new
      * connection, the one it crossed out of still open, as the client does. */
    def crossOver(): Unit = {
      def assignment: Option[Array[Byte]] = {
        readCentral()
        val i = fromCentral.indexWhere { case m: MatchAssignPacket => m.getPart == MatchAssignPart.IDENTITY; case _ => false }
        if (i < 0) None
        else fromCentral.take(i).collect { case m: MatchAssignPacket if m.getPart == MatchAssignPart.ADDRESS => m.getTicket }.lastOption
      }
      waitUntil(s"$name sent where the zone across is")(assignment.isDefined)
      val ticket = assignment.get
      fromCentral.clear()
      leftChannel = zoneChannel
      zoneChannel = new ServerTestKit.PeerChannel()
      zone.handleIncomingPacket(new AuthRequestPacket(nextSeq(), AuthAction.MATCH_JOIN,
        java.util.Arrays.copyOf(ticket, Constants.REFRESH_TOKEN_SIZE)), zoneChannel, null)
      heartbeat()
    }

    /** What the zone server sent it on the connection it crossed out of. */
    def fromLeft(): Seq[Packet] = {
      val ch = leftChannel
      if (ch == null) Nil
      else Iterator.continually(ch.readOutbound[ByteBuf]()).takeWhile(_ != null).map(ServerTestKit.decode).toSeq
    }

    /** What GameServer sent it since the last call. */
    def received(): Seq[Packet] = {
      readCentral()
      val got = fromCentral.toList
      fromCentral.clear()
      got
    }

    /** What the zone server sent it by TCP since the last call. */
    def fromZone(): Seq[Packet] = {
      val ch = zoneChannel
      if (ch == null) Nil
      else Iterator.continually(ch.readOutbound[ByteBuf]()).takeWhile(_ != null).map(ServerTestKit.decode).toSeq
    }

    /** Everything the world sent it since the last call, by TCP and then by datagram, with the world's
      * tick ended first: the world tells of what happens in it as its tick ends (Nearby). */
    def heard(): Seq[Packet] = {
      val w = world
      if (w != null) w.sendDatagrams()
      udp.runPendingTasks()
      Iterator.continually(udp.readOutbound[io.netty.channel.socket.DatagramPacket]()).takeWhile(_ != null).foreach { d =>
        datagrams.get(d.recipient()) match {
          case Some(inbox) => inbox ++= ServerTestKit.decodeDatagram(d.content())
          case None => d.release()
        }
      }
      val byUdp = datagrams(address).toList
      datagrams(address).clear()
      fromZone() ++ byUdp
    }

    /** The world's lobby on GameServer, while in it. */
    def lobby: Lobby = server.lobbyManager.getPlayerLobby(id)
    /** The zone's match on the zone server, once arrived in it. */
    def world: GameInstance = zone.instanceOf(id)
    def player: Player = world.registry.get(id)
  }

  /** Put `who` down a few cells from `beside`, in sight of them wherever in the hub each arrived
    * (it is wider than anyone sees: two arrivals may not be told of each other at all). */
  private def bring(who: Client, beside: Client): Unit = {
    val gi = beside.world
    val at = beside.player.getPosition
    val spot = (for (d <- 2 to 6; dx <- Seq(-d, d); dy <- Seq(-d, d)) yield new Position(at.getX + dx, at.getY + dy))
      .find(p => gi.world.isWalkable(p)).get
    gi.moveByServer(who.player, spot)
  }

  private def failure(packets: Seq[Packet]): Option[Byte] =
    packets.collectFirst { case l: LobbyActionPacket if l.getAction == LobbyAction.ACTION_FAILED => l.getLobbyStatus }

  private def joinsOf(packets: Seq[Packet]): Seq[PlayerJoinPacket] = packets.collect { case j: PlayerJoinPacket => j }

  // Whoever is still in the world leaves it, so the next test opens a world of its own
  @After def leaveTheWorld(): Unit = clients.foreach(c => if (c.lobby != null) c.leave())

  @Test def theFirstToArriveOpensTheWorldOnTheZoneServerAndIsPutInItsHub(): Unit = {
    val ann = new Client("ann")
    ann.enter(CharacterId.Gladiator.id)
    val lobby = ann.lobby
    assertNotNull("in the world's lobby", lobby)
    assertTrue(lobby.isMmo)
    assertEquals(LobbyStatus.IN_GAME, lobby.status)
    val gi = ann.world
    assertNotNull("in the zone's world", gi)
    assertTrue("played on the zone server", zone.zoneInstances.exists(_ eq gi))
    assertFalse("not on GameServer", server.gameInstances.values().contains(gi))
    assertNull("whose lobby has no match of its own here", lobby.gameInstance)
    assertTrue("a world that doesn't end", gi.persistent)
    assertTrue(gi.isRunning)
    assertTrue("the hub's zone", gi.worldFile.endsWith(WorldRegistry.mmoZoneFile(WorldRegistry.MmoHubZone)))
    assertEquals("its match the world's lobby's", lobby.id, gi.gameId)
    val p = ann.player
    assertEquals("as the character asked for", CharacterId.Gladiator.id, p.getCharacterId)
    assertTrue(s"at the hub: ${p.getPosition}", gi.world.hub.contains(p.getPosition.getX, p.getPosition.getY))
    assertTrue("on one of its spawn points", gi.world.spawnPoints.exists(s => s.getX == p.getPosition.getX && s.getY == p.getPosition.getY))

    // Told by GameServer: the lobby, then where to go; by the zone server, in this order: a session of
    // its own, the match starting (which takes the client into its window), which match, the map, and
    // where they were put
    val central = ann.received()
    val joined = central.indexWhere { case l: LobbyActionPacket => l.getAction == LobbyAction.JOINED; case _ => false }
    val assigned = central.indexWhere { case m: MatchAssignPacket => m.getPart == MatchAssignPart.ADDRESS; case _ => false }
    assertTrue(s"JOINED, then MATCH_ASSIGN: ${central.map(_.getType)}", joined >= 0 && assigned > joined)
    val got = ann.fromZone()
    def at(what: String)(f: PartialFunction[Packet, Boolean]): Int = {
      val i = got.indexWhere(p => f.applyOrElse(p, (_: Packet) => false))
      assertTrue(s"$what in ${got.map(_.getType)}", i >= 0)
      i
    }
    val token = at("SESSION_TOKEN") { case _: SessionTokenPacket => true }
    val in = at("AUTH_RESPONSE") { case a: AuthResponsePacket => a.getSuccess }
    val starting = at("GAME_STARTING") { case l: LobbyActionPacket => l.getAction == LobbyAction.GAME_STARTING }
    val info = at("MATCH_INFO") { case e: GameEventPacket => e.getEventType == GameEvent.MATCH_INFO }
    val map = at("WORLD_INFO") { case w: WorldInfoPacket => w.getWorldFile == WorldRegistry.mmoZoneFile(WorldRegistry.MmoHubZone) }
    val own = at("their own join") { case j: PlayerJoinPacket => j.getPlayerId == ann.id }
    assertTrue(s"in order: $token $in $starting $info $map $own",
      token < in && in < starting && starting < info && info < map && map < own)
    val echo = joinsOf(got).find(_.getPlayerId == ann.id).get
    assertEquals(p.getPosition.getX, echo.getPosition.getX)
    assertEquals(p.getPosition.getY, echo.getPosition.getY)
    assertEquals(CharacterId.Gladiator.id, echo.getCharacterId)
  }

  @Test def itHasNoOpeningNoEndAndNoClockAndRIsReadyAtOnce(): Unit = {
    val ann = new Client("ann")
    ann.enter()
    val gi = ann.world
    assertFalse("no ceasefire", gi.inOpening)
    assertFalse(gi.attacksLocked)
    assertNull("no wall", gi.divider)
    assertFalse("never time up", gi.isTimeUp)
    assertEquals("no countdown", 0, gi.getRemainingSeconds)
    assertEquals("R ready from the first moment, as in practice", 0L, gi.firstResetFrom)
    ann.fromZone()
    gi.syncTimer()
    assertFalse("no clock told", ann.fromZone().exists {
      case e: GameEventPacket => e.getEventType == GameEvent.TIME_SYNC
      case _ => false
    })
  }

  @Test def everyoneAfterArrivesInTheSameWorldAndEachIsToldOfTheOther(): Unit = {
    val ann = new Client("ann")
    ann.enter()
    ann.fromZone()
    val bob = new Client("bob")
    bob.enter(CharacterId.Vampire.id)
    assertSame("the one world", ann.world, bob.world)
    assertSame(ann.lobby, bob.lobby)
    assertEquals(2, ann.world.playerCount)

    // Both at the hub, and not on top of each other: it has spawn points enough to keep them apart
    val hub = ann.world.world.hub
    assertTrue(hub.contains(bob.player.getPosition.getX, bob.player.getPosition.getY))
    assertTrue(s"${ann.player.getPosition} and ${bob.player.getPosition}",
      Math.hypot(ann.player.getPosition.getX - bob.player.getPosition.getX,
        ann.player.getPosition.getY - bob.player.getPosition.getY) >= Arrivals.ApartCells)

    // In sight of each other, Bob is sent Ann where she stands, and Ann told where Bob is, and as
    // whom, as the world's tick ends
    bring(bob, ann)
    val a = ann.player
    val toBob = bob.heard()
    val annToBob = joinsOf(toBob).find(_.getPlayerId == ann.id)
    assertTrue("Bob is told of Ann", annToBob.isDefined)
    assertEquals((a.getPosition.getX, a.getPosition.getY), (annToBob.get.getPosition.getX, annToBob.get.getPosition.getY))
    assertTrue("after the cell the server has him in", toBob.indexWhere {
      case e: GameEventPacket => e.getEventType == GameEvent.SIGHT
      case _ => false
    } < toBob.indexOf(annToBob.get))
    val b = bob.player
    val bobToAnn = joinsOf(ann.heard()).find(_.getPlayerId == bob.id)
    assertTrue("Ann is told of Bob", bobToAnn.isDefined)
    assertEquals((b.getPosition.getX, b.getPosition.getY), (bobToAnn.get.getPosition.getX, bobToAnn.get.getPosition.getY))
    assertEquals(CharacterId.Vampire.id, bobToAnn.get.getCharacterId)
  }

  @Test def aDeathBringsThePlayerBackInTheRegionTheyFellIn(): Unit = {
    // In a zone, its one region: from the wilderness by its west gate, back in the Citadel
    val ann = new Client("ann")
    ann.enter()
    val zone = ann.world
    val hubRegion = zone.world.regions.find(_.name == "The Citadel").get
    val gate = zone.world.gate("west")
    val me = ann.player
    me.setPosition(new Position(gate.arriveX, gate.arriveY))
    assertNull("the wilderness", zone.world.regionAt(gate.arriveX, gate.arriveY))
    me.setHealth(0)
    zone.respawn(ann.id)
    assertTrue(s"in the Citadel again: ${me.getPosition}", hubRegion.contains(me.getPosition.getX, me.getPosition.getY))

    // The rule, on a world of several regions: a map of the test's own, three of the world's regions on open
    // grass with spawn points in each (no zone has more than its one, and the world's whole map, which had
    // them all, went 2026-12-11: the world is played a zone at a time)
    val three = Seq(Region("The Tundra", "snow", 60, 60, 40), Region("The Citadel", "sky", 170, 60, 40, hub = true),
      Region("The Dunes", "desert", 260, 150, 40))
    val several = new WorldData("several", 320, 220, Array.fill[Tile](220, 320)(Tile.Grass),
      for (r <- three; (dx, dy) <- Seq((-12, 0), (12, 0), (0, -12), (0, 12), (-20, 20), (20, -20))) yield new Position(r.x + dx, r.y + dy),
      "sky", three)
    val realm = new TestMatch(several)
    realm.instance.persistent = true
    val gi = realm.instance
    val w = gi.world
    val p = realm.join(CharacterId.Wizard, w.hub.x, w.hub.y)
    def region(name: String): Region = w.regions.find(_.name == name).get
    def dieAt(x: Int, y: Int): Position = {
      p.setPosition(new Position(x, y))
      p.setHealth(0)
      assertTrue(p.isDead)
      gi.respawn(p.getId)
      assertFalse("alive again", p.isDead)
      p.getPosition
    }
    val tundra = region("The Tundra")
    val back = dieAt(tundra.x + 20, tundra.y - 10)
    assertTrue(s"in the Tundra again: $back", tundra.contains(back.getX, back.getY))
    // In the wilderness, the region nearest where they fell: past the Citadel, nearer the Dunes
    val dunes = region("The Dunes")
    val citadel = region("The Citadel")
    val fell = (dunes.x, dunes.y - dunes.radius - 10)
    assertNull("the wilderness", w.regionAt(fell._1, fell._2))
    assertTrue(dunes.distanceFromEdge(fell._1, fell._2) < citadel.distanceFromEdge(fell._1, fell._2))
    val back2 = dieAt(fell._1, fell._2)
    assertTrue(s"in the Dunes: $back2", dunes.contains(back2.getX, back2.getY))
  }

  @Test def itIsListedNowhereAndJoinedOnlyByItsOwnWay(): Unit = {
    val ann = new Client("ann")
    ann.enter()
    val worldLobby = ann.lobby.id
    val cat = new Client("cat")
    server.lobbyHandler.lastListRequestTime.remove(cat.id)
    cat.send(new LobbyActionPacket(nextSeq(), cat.id, LobbyAction.LIST_REQUEST))
    val listed = cat.received().collect { case l: LobbyActionPacket if l.getAction == LobbyAction.LIST_ENTRY => l.getLobbyId }
    assertFalse("not a lobby to browse", listed.contains(worldLobby))
    cat.send(new LobbyActionPacket(nextSeq(), cat.id, Packet.getCurrentTimestamp, LobbyAction.JOIN, worldLobby))
    assertEquals(Some(LobbyFailure.NOT_JOINABLE), failure(cat.received()))
    assertNull(cat.lobby)
  }

  @Test def nobodyArrivesFromALobbyOrPastItsSeats(): Unit = {
    val host = new Client("host")
    host.send(new LobbyActionPacket(nextSeq(), host.id, Packet.getCurrentTimestamp, LobbyAction.CREATE, 0.toShort,
      0.toByte, 5.toByte, 0.toByte, 8.toByte, 0.toByte, "host's lobby", 0.toByte))
    host.received()
    host.enter()
    assertEquals("leave the lobby first", Some(LobbyFailure.ALREADY_IN_LOBBY), failure(host.received()))
    assertFalse(host.lobby.isMmo)
    host.leave()

    val ann = new Client("ann")
    ann.enter()
    ann.lobby.maxPlayers = 1
    val bob = new Client("bob")
    bob.enter()
    assertEquals("a full world", Some(LobbyFailure.LOBBY_FULL), failure(bob.received()))
    assertNull(bob.lobby)
    assertEquals(1, ann.world.playerCount)
  }

  @Test def leavingTellsTheRestAndTheLastToLeaveClosesIt(): Unit = {
    val ann = new Client("ann")
    ann.enter()
    val bob = new Client("bob")
    bob.enter()
    val lobby = ann.lobby
    val gi = ann.world
    ann.fromZone()

    bring(bob, ann)
    ann.heard()
    bob.leave()
    assertNull(bob.lobby)
    waitUntil("bob out of the world")(gi.registry.get(bob.id) == null)
    assertTrue("Ann is told", ann.heard().exists { case l: PlayerLeavePacket => l.getPlayerId == bob.id; case _ => false })
    assertTrue("the world goes on for Ann", gi.isRunning)

    ann.leave()
    waitUntil("the last to leave to close it")(!gi.isRunning)
    assertNull(server.lobbyManager.getLobby(lobby.id))
    assertNull(server.lobbyManager.worldLobby)
    waitUntil("the zone server to let it go")(zone.zonesHosted == 0)

    // ...and the next to ask opens a new one; a second within the last time is too soon
    ann.enter()
    assertEquals(Some(LobbyFailure.RATE_LIMITED), failure(ann.received()))
    server.lobbyHandler.lastArrivalTime.remove(ann.id)
    ann.enter()
    val again = ann.world
    assertNotNull(again)
    assertNotSame(gi, again)
    assertNotEquals(gi.matchId, again.matchId)
    assertTrue(again.isRunning)
  }

  @Test def eachIsToldOnlyWhatIsNearThem(): Unit = {
    // The world is told by range (design/mmo.md, *Told only what is near*): Ann and Bob at the hub
    // hear each other's steps, and Cat, a region away, nothing of either, nor they of her
    val ann = new Client("ann")
    ann.enter()
    val bob = new Client("bob")
    bob.enter()
    val cat = new Client("cat")
    cat.enter()
    val gi = ann.world
    assertTrue("told by range", gi.toldByRange)
    // Far out in the hub's zone, by its west gate: out of anyone's sight at the hub
    val west = gi.world.gate("west")
    gi.moveByServer(cat.player, new Position(west.arriveX, west.arriveY))
    bring(bob, ann)
    // Past their arrivals' safety (Crossing.SafeMs: a shield every client is told of, which a step can't carry)
    Seq(ann, bob, cat).foreach(_.player.endSafety())
    Seq(ann, bob, cat).foreach(_.heard())

    // A step is told as a step, naming its walker by the short number the world has for them
    def stepsOf(ps: Seq[Packet], who: Client) = ps.collect { case s: PlayerStepPacket if s.getAlias == gi.nearby.aliasOf(who.id) => s }
    def openBeside(c: Client): Position = {
      val at = c.player.getPosition
      (for (dx <- -1 to 1; dy <- -1 to 1 if dx != 0 || dy != 0) yield new Position(at.getX + dx, at.getY + dy))
        .find(p => gi.world.isWalkable(p) && gi.world.cornersOpen(at.getX, at.getY, p.getX - at.getX, p.getY - at.getY)).get
    }
    val annTo = openBeside(ann)
    ann.step(annTo.getX, annTo.getY)
    assertEquals("the step was taken", annTo, ann.player.getPosition)
    val toBob = stepsOf(bob.heard(), ann)
    assertEquals("Bob hears Ann's step", 1, toBob.size)
    assertEquals(annTo, toBob.head.getPosition)
    assertTrue("Cat nothing of it", cat.heard().isEmpty)

    val catTo = openBeside(cat)
    cat.step(catTo.getX, catTo.getY)
    assertEquals(catTo, cat.player.getPosition)
    // (Nothing of Cat: what the hub hears of itself meanwhile — Ann said again to Bob every
    // Sight.SayAgainMs, from a moment her id picks — is no part of it)
    val ofCat = (ann.heard() ++ bob.heard()).filter {
      case s: PlayerStepPacket => s.getAlias == gi.nearby.aliasOf(cat.id)
      case p => p.getPlayerId == cat.id
    }
    assertTrue(s"nor the hub of Cat's: $ofCat", ofCat.isEmpty)
  }

  @Test def aSessionOnTheZoneServerIsRenewedPastItsTokensHourAsTheCentralServersAre(): Unit = {
    // A world is played for hours, where a match is shorter than a token's hour: the zone server
    // renews its sessions as the central server does (design/networking.md, layer 8), or every player
    // in it would be dropped back to the hub as their token ran out (its handlers drop a session past it)
    val ann = new Client("ann")
    ann.enter()
    ann.fromZone()
    val now = System.currentTimeMillis()
    zone.sessions.tokenCreationTime.put(ann.id, now - Constants.SESSION_TOKEN_LIFETIME_MS - 1000L)
    zone.cleanup()
    val renewed = ann.fromZone().collect { case t: SessionTokenPacket => t }
    assertEquals("a new token, on her connection to the zone server", 1, renewed.size)
    assertFalse("and she is still in it", zone.sessions.isExpired(ann.id, System.currentTimeMillis()))
    assertNotNull(ann.world.registry.get(ann.id))
  }

  @Test def aSeatIsHeldOnlyByThoseInTheWorld(): Unit = {
    // A disconnect from GameServer is a leave: the seat goes with the player, and with the last the world
    val ann = new Client("ann")
    ann.enter()
    val gi = ann.world
    server.handleDisconnect(ann.channel)
    waitUntil("ann out of the world")(gi.registry.get(ann.id) == null)
    waitUntil("the world closed")(!gi.isRunning)
  }

  @Test def aCrossingOnTheZoneServerInsideTakesThePlayerToTheZoneAcrossCarryingTheirLife(): Unit = {
    // The zone server inside a server started alone hosts every zone at once: through the hub's north
    // gate, into the Wildwood on the same server, by a new connection and the same life
    val ann = new Client("ann")
    ann.enter(CharacterId.Gladiator.id)
    ann.received()
    val hub = ann.world
    val gate = hub.world.gate("north")
    hub.moveByServer(ann.player, new Position(gate.arriveX, gate.arriveY))
    ann.player.setHealth(ann.player.getMaxHealth - 9)
    hub.killTracker.set(ann.id, 4, 1)
    ann.fromZone()
    Thread.sleep(60)
    // Step by step onto the pad, as a client steps
    var y = gate.arriveY
    while (y > gate.padY + gate.padHeight - 1) {
      y -= 1
      ann.step(gate.arriveX, y)
    }
    assertNull("out of the hub", hub.registry.get(ann.id))
    val cut = ann.fromZone().collect { case e: GameEventPacket if e.getEventType == GameEvent.CROSSING => e }
    assertEquals("told she is crossing, by the zone she left", 1, cut.size)
    assertEquals(CrossingWord.GOING, cut.head.getRank)
    assertEquals(WorldRegistry.MmoZones.indexOf("wildwood"), cut.head.getTeamId.toInt)

    ann.crossOver()
    val wild = ann.world
    assertNotNull("in the Wildwood", wild)
    assertNotSame(hub, wild)
    assertTrue(wild.worldFile.endsWith(WorldRegistry.mmoZoneFile("wildwood")))
    assertTrue("on the same zone server", zone.zoneInstances.exists(_ eq wild))
    val south = wild.world.gate("south")
    assertEquals(new Position(south.arriveX, south.arriveY), ann.player.getPosition)
    assertEquals(CharacterId.Gladiator.id, ann.player.getCharacterId)
    assertEquals(ann.player.getMaxHealth - 9, ann.player.getHealth)
    assertEquals((4, 1), (wild.killTracker.getKills(ann.id), wild.killTracker.getDeaths(ann.id)))
    // The same life: no GAME_STARTING, the zone's map with its folder, and where she stands
    val got = ann.fromZone()
    assertFalse(s"no new match: ${got.map(_.getType)}", got.exists { case l: LobbyActionPacket => l.getAction == LobbyAction.GAME_STARTING; case _ => false })
    assertTrue(got.exists { case w: WorldInfoPacket => w.getWorldFile == WorldRegistry.mmoZoneFile("wildwood"); case _ => false })
    assertTrue(got.exists { case j: PlayerJoinPacket => j.getPlayerId == ann.id && j.getPosition == new Position(south.arriveX, south.arriveY); case _ => false })
    // The connection she crossed out of: its session replaced by the one she logged in with here
    assertTrue("told so on it", ann.fromLeft().exists { case _: SessionEndPacket => true; case _ => false })
    assertTrue("in the world's lobby still", ann.lobby.isMmo)
  }
}

object MmoWorldTest {
  /** The zone server the shared GameServer plays the world on, inside itself (as one with no control
    * port does), once a JVM: its worlds begun, not started, and its datagrams kept on a channel of the
    * test's own, which the world's halves are made on at its first tick. */
  lazy val (zone: MatchServer, udp: EmbeddedChannel) = {
    val z = ServerTestKit.server.startOwnZoneServer()
    z.launcher.startMatch = _.begin()
    val u = new EmbeddedChannel()
    z.outbox.attachUdpChannel(u)
    (z, u)
  }
}
