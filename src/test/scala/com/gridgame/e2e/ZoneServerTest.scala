package com.gridgame.e2e

import com.gridgame.client.game.{ClientState, GameClient}
import com.gridgame.client.net.{KnownServers, NetworkThread, PacketTap}
import com.gridgame.common.Constants
import com.gridgame.common.model._
import com.gridgame.common.protocol._
import com.gridgame.common.world.WorldLoader
import com.gridgame.server.GameServer
import com.gridgame.server.cluster.{MatchDirector, MatchServer}
import com.gridgame.server.game.{E2EServer, GameInstance}
import org.junit.After
import org.junit.Assert._
import org.junit.Test

import java.nio.charset.StandardCharsets
import java.util.UUID
import java.util.concurrent.atomic.{AtomicInteger, AtomicReference}
import java.util.concurrent.{LinkedBlockingQueue, TimeUnit}
import scala.collection.mutable
import scala.jdk.CollectionConverters._

/**
 * The MMO's world played on zone servers (design/mmo.md, *Going in, and leaving*; design/networking.md,
 * *Match servers*), over real sockets on loopback: a central server with a control port, which keeps
 * the world's lobby and sends each player in; zone servers (match servers with room for a zone and
 * none for matches) that dial it and register; and clients as the app makes them. Going in: the zone
 * opened on a zone server, each player sent there with a ticket, which logs them in once and only
 * once, and plays it there. A ticket nobody gave refused. A zone server stopped: its players back in
 * at the hub on another, the chat saying why, never in the lobby browser; a client whose connection to
 * the zone's server alone drops, the same. The last to leave closes the zone.
 */
class ZoneServerTest {
  private val run = (System.nanoTime() % 100000).abs
  private val secret = "a test's own cluster secret".getBytes(StandardCharsets.UTF_8)
  private var server: GameServer = _
  private var director: MatchDirector = _
  private val zoneServers = mutable.Buffer[MatchServer]()
  private val clients = mutable.Buffer[GameClient]()
  private val closedLobbies = new AtomicInteger()

  @After def shutDown(): Unit = {
    clients.foreach(c => try c.disconnect() catch { case _: Throwable => })
    zoneServers.foreach(m => try m.stop() catch { case _: Throwable => })
    if (server != null) server.stop()
  }

  private def die(why: String): Nothing = throw new AssertionError(why)

  private def waitUntil(what: String, ms: Long = 15000)(cond: => Boolean): Unit = {
    val end = System.currentTimeMillis() + ms
    while (!cond) {
      if (System.currentTimeMillis() > end) die(s"timed out waiting for $what")
      Thread.sleep(10)
    }
  }

  private def freePort(): Int = {
    val tcp = new java.net.ServerSocket(0)
    val port = tcp.getLocalPort
    tcp.close()
    new java.net.DatagramSocket(port).close()
    port
  }

  /** The central server, with a control port its zone servers register on. */
  private def central(): (Int, Int) = {
    val port = freePort()
    val controlPort = freePort()
    server = new GameServer(port)
    director = server.enableMatchServers(controlPort, secret)
    val serving = new Thread(() => server.start(), "GameServer")
    serving.setDaemon(true)
    serving.start()
    (port, controlPort)
  }

  /** A zone server: a match server with room for a zone and none for matches. */
  private def zoneServer(controlPort: Int): MatchServer = {
    val m = new MatchServer(MatchServer.Config(freePort(), "127.0.0.1", controlPort, secret,
      publicHost = Some("127.0.0.1"), capacity = Some(0), zones = 1))
    zoneServers += m
    m.start()
    waitUntil("the zone server to register")(m.isRegistered)
    m
  }

  private def player(name: String, port: Int, tap: PacketTap = PacketTap.None): (GameClient, UUID) = {
    val c = new GameClient("127.0.0.1", port, WorldData.createEmpty(Constants.GRID_SIZE, Constants.GRID_SIZE), name)
    clients += c
    c.packetTap = tap
    c.setWorldFileListener(file => c.setWorld(WorldLoader.load("worlds/" + file)))
    c.lobbyClosedListener = () => closedLobbies.incrementAndGet()
    val answer = new AtomicReference[Either[String, UUID]]()
    c.authResponseListener = (ok: Boolean, id: UUID, message: String) => {
      if (ok) c.completeAuthAndJoin(id, name)
      answer.set(if (ok) Right(id) else Left(message))
    }
    waitUntil("the server to take a connection") {
      try { c.connect(); true } catch { case _: java.io.IOException => Thread.sleep(100); false }
    }
    c.sendAuthRequest(name, "hunter22", isSignup = true)
    waitUntil(s"$name's sign-up")(answer.get != null)
    val id = answer.get.fold(m => die(s"$name's sign-up was refused: $m"), identity)
    waitUntil(s"$name's UDP address") {
      val p = server.getConnectedPlayer(id)
      p != null && p.getUdpAddress != null
    }
    (c, id)
  }

  private def inTheWorld(c: GameClient): Boolean =
    c.clientState == ClientState.PLAYING && c.isMmoMode && c.isPlaced && c.onMatchServer && c.getWorld.regions.nonEmpty

  /** Into the world, as the character selected, and placed there. */
  private def goIn(c: GameClient, charId: Byte): Unit = {
    c.selectCharacter(charId)
    c.joinMmo()
    waitUntil("in the world")(inTheWorld(c))
  }

  private def zoneOf(ms: MatchServer): GameInstance = ms.zoneInstances.headOption.orNull

  private def openNear(world: WorldData, at: Position, from: Int, to: Int): Position =
    (for (d <- from to to; (dx, dy) <- Seq((d, 0), (-d, 0), (0, d), (0, -d))) yield (at.getX + dx, at.getY + dy))
      .find { case (x, y) => world.isWalkable(x, y) }.map { case (x, y) => new Position(x, y) }
      .getOrElse(die(s"nowhere open near $at"))

  private def atTheHub(c: GameClient): Boolean = {
    val at = c.getLocalPosition
    c.getWorld.hub.contains(at.getX, at.getY)
  }

  /** A connection to the zone server logging in with `ticket`: its answer. */
  private def logInWith(ms: MatchServer, ticket: Array[Byte]): AuthResponsePacket = {
    val known = KnownServers.inMemory()
    known.trust("127.0.0.1", ms.gamePort, ms.identity.fingerprint)
    val answers = new LinkedBlockingQueue[Packet]()
    val t = new NetworkThread("127.0.0.1", ms.gamePort, p => answers.add(p), () => (), knownServers = known)
    t.start()
    t.waitForReady()
    t.send(new AuthRequestPacket(1, AuthAction.MATCH_JOIN, java.util.Arrays.copyOf(ticket, Constants.REFRESH_TOKEN_SIZE)))
    val answer = Iterator.continually(answers.poll(5, TimeUnit.SECONDS)).find {
      case null => true
      case _: AuthResponsePacket => true
      case _ => false
    }.orNull
    t.shutdown()
    assertNotNull("an answer", answer)
    answer.asInstanceOf[AuthResponsePacket]
  }

  @Test def goingInTheWorldIsPlayedOnAZoneServerEnteredByATicket(): Unit = {
    val (port, controlPort) = central()
    val zs = zoneServer(controlPort)
    val (alice, aliceId) = player(s"zs_a$run", port)
    val (bob, bobId) = player(s"zs_b$run", port)
    goIn(alice, CharacterId.Ranger.id)
    goIn(bob, CharacterId.Vampire.id)

    // Played there, not here: the central server keeps only the world's lobby
    val gi = zoneOf(zs)
    assertNotNull("the world, on the zone server", gi)
    assertTrue(gi.persistent && gi.toldByRange && gi.isRunning)
    assertTrue(gi.registry.contains(aliceId) && gi.registry.contains(bobId))
    assertTrue("none of it played by the central server", E2EServer.instances(server).isEmpty)
    val lobby = E2EServer.lobbyOf(server, aliceId)
    assertTrue("the world's lobby, on the central server", lobby != null && lobby.isMmo)
    assertSame(lobby, E2EServer.lobbyOf(server, bobId))
    assertEquals("its match the world's lobby's", lobby.id, gi.gameId)
    assertTrue(s"alice at the hub: ${alice.getLocalPosition}", atTheHub(alice))
    assertEquals(CharacterId.Vampire.id, gi.registry.get(bobId).getCharacterId)

    // Put down beside alice, bob is in her sight and she in his, and he sees her walk
    E2EServer.putDown(gi, bobId, openNear(alice.getWorld, alice.getLocalPosition, 4, 10))
    waitUntil("each to see the other")(alice.getPlayers.containsKey(bobId) && bob.getPlayers.containsKey(aliceId))
    waitUntil("bob to stand where the server put him")(bob.getLocalPosition == gi.registry.get(bobId).getPosition)
    val start = alice.getLocalPosition
    val (dx, dy) = Seq((1, 0), (-1, 0), (0, 1), (0, -1)).find { case (x, y) =>
      (1 to 3).forall(k => alice.getWorld.isWalkable(start.getX + x * k, start.getY + y * k))
    }.getOrElse(die(s"nowhere to walk from $start"))
    for (_ <- 1 to 3) {
      alice.movePlayer(dx, dy)
      Thread.sleep(alice.moveStepIntervalMs + 30L)
    }
    val walked = alice.getLocalPosition
    assertNotEquals("alice walked", start, walked)
    waitUntil("the zone server to have her where she walked")(gi.registry.get(aliceId).getPosition == walked)
    waitUntil("bob to see her there")(bob.getPlayers.get(aliceId).getPosition == walked)

    // Bob leaves: out of the zone and the world's lobby, alice told; alice leaves, and the zone closes
    bob.leaveMatch()
    waitUntil("the zone server to take him out")(!gi.registry.contains(bobId))
    waitUntil("alice to see him go")(!alice.getPlayers.containsKey(bobId))
    waitUntil("the central server to let him go")(E2EServer.lobbyOf(server, bobId) == null)
    assertTrue(gi.isRunning)
    alice.leaveMatch()
    waitUntil("the zone to close")(!gi.isRunning && zs.zonesHosted == 0)
    waitUntil("the world's lobby gone")(server.lobbyManager.worldLobby == null)
    assertEquals("never sent to the browser by the server", 0, closedLobbies.get())
  }

  @Test def aTicketNobodyGaveIsRefusedAndAGoodOneIsGoodOnce(): Unit = {
    val (port, controlPort) = central()
    val zs = zoneServer(controlPort)
    // Alice's ticket, as it reached her client (MATCH_ASSIGN's first part)
    val ticket = new AtomicReference[Array[Byte]]()
    val tap = new PacketTap {
      def received(payload: Array[Byte], tcp: Boolean): Unit =
        if (tcp && payload(0) == PacketType.MATCH_ASSIGN.id) PacketSerializer.deserialize(payload) match {
          case m: MatchAssignPacket if m.getPart == MatchAssignPart.ADDRESS => ticket.set(m.getTicket)
          case _ =>
        }
      def sent(payload: Array[Byte], tcp: Boolean): Unit = ()
      def dropped(what: String, typeId: Byte): Unit = ()
    }
    val (alice, aliceId) = player(s"zs_c$run", port, tap)
    goIn(alice, CharacterId.Ranger.id)
    val gi = zoneOf(zs)
    assertNotNull("her ticket", ticket.get)

    // Made up: refused, and the zone never hears of it
    val madeUp = new Array[Byte](MatchAssignPacket.TicketSize)
    new java.util.Random(run).nextBytes(madeUp)
    assertFalse("a ticket nobody gave", logInWith(zs, madeUp).getSuccess)
    // Hers, again: used up, refused, and she plays on
    val again = logInWith(zs, ticket.get)
    assertFalse("her ticket a second time", again.getSuccess)
    assertEquals(1, gi.registry.getAll.size)
    Thread.sleep(300)
    assertTrue("she plays on", inTheWorld(alice) && gi.registry.contains(aliceId))
    assertSame(gi, zs.instanceOf(aliceId))
  }

  @Test def aZoneServerStoppedPutsItsPlayersBackInAtTheHubOnAnother(): Unit = {
    val (port, controlPort) = central()
    val first = zoneServer(controlPort)
    val (alice, aliceId) = player(s"zs_d$run", port)
    val (bob, bobId) = player(s"zs_e$run", port)
    goIn(alice, CharacterId.Ranger.id)
    goIn(bob, CharacterId.Vampire.id)
    val gi = zoneOf(first)
    assertTrue(gi.registry.contains(aliceId) && gi.registry.contains(bobId))
    // Alice out of the hub: where she arrives next says she was put back
    E2EServer.putDown(gi, aliceId, gi.world.spawnPoints.find(s => gi.world.regions.find(_.name == "The Tundra").get.contains(s.getX, s.getY)).get)
    waitUntil("alice in the Tundra")(!atTheHub(alice))
    val second = zoneServer(controlPort)
    Thread.sleep(1100) // past the second between arrivals

    // The first goes away (its pod deleted, its process gone): both go back in, on the second
    first.stop()
    waitUntil("both back in the world, on the other zone server") {
      val now = zoneOf(second)
      now != null && now.registry.contains(aliceId) && now.registry.contains(bobId) && inTheWorld(alice) && inTheWorld(bob)
    }
    assertTrue(s"alice at the hub again: ${alice.getLocalPosition}", atTheHub(alice))
    assertTrue(atTheHub(bob))
    assertEquals("never in the lobby browser", 0, closedLobbies.get())
    for (c <- Seq(alice, bob)) {
      val lines = c.chatMessages.asScala.map(_(2).asInstanceOf[String]).toSeq
      assertTrue(s"the chat says why: $lines", lines.contains("Lost the connection to the world: back at the hub"))
    }
    assertTrue("still logged in", server.getConnectedPlayer(aliceId) != null && server.getConnectedPlayer(bobId) != null)
    assertTrue("in the world's lobby", E2EServer.lobbyOf(server, aliceId).isMmo)
    // And it plays: bob, put beside her, sees her
    val now = zoneOf(second)
    E2EServer.putDown(now, bobId, openNear(alice.getWorld, alice.getLocalPosition, 4, 10))
    waitUntil("bob to see alice again")(bob.getPlayers.containsKey(aliceId))
  }

  @Test def aConnectionToTheZoneServerDroppingAloneGoesBackInAtTheHub(): Unit = {
    val (port, controlPort) = central()
    val zs = zoneServer(controlPort)
    val (alice, aliceId) = player(s"zs_f$run", port)
    val (bob, bobId) = player(s"zs_g$run", port)
    goIn(alice, CharacterId.Ranger.id)
    goIn(bob, CharacterId.Vampire.id)
    val gi = zoneOf(zs)
    // Out of the hub: where she arrives next says she was put back there
    val tundra = gi.world.regions.find(_.name == "The Tundra").get
    E2EServer.putDown(gi, aliceId, gi.world.spawnPoints.find(s => tundra.contains(s.getX, s.getY)).get)
    waitUntil("alice in the Tundra")(alice.getLocalPosition == gi.registry.get(aliceId).getPosition)
    assertFalse(atTheHub(alice))
    Thread.sleep(1100) // past the second between arrivals

    // The zone server's side of her connection closes (the network between them broken): she goes in
    // again, into the world bob is still in
    E2EServer.dropConnection(zs, aliceId)
    waitUntil("alice back in, at the hub") {
      inTheWorld(alice) && gi.registry.contains(aliceId) && atTheHub(alice) &&
        alice.chatMessages.asScala.exists(_(2) == "Lost the connection to the world: back at the hub")
    }
    assertSame("the same world: its server is still there, and bob in it", gi, zoneOf(zs))
    assertTrue(inTheWorld(bob) && gi.registry.contains(bobId))
    assertEquals(0, closedLobbies.get())
    assertEquals(2, gi.registry.getAll.size)
    assertTrue("in the world's lobby", E2EServer.lobbyOf(server, aliceId).isMmo)
  }
}
