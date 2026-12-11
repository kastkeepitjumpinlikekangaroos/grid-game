package com.gridgame.server.cluster

import com.gridgame.common.model.{Player, Position}
import com.gridgame.server.ServerTestKit
import com.gridgame.server.game.MatchOutcome
import com.gridgame.server.lobby.{Lobby, LobbyStatus}
import com.gridgame.server.net.{Outbox, RateLimiter, ReplayGuard, Sessions, TlsProvider}
import com.sun.net.httpserver.{HttpExchange, HttpServer}
import org.junit.After
import org.junit.Assert._
import org.junit.Test

import java.net.InetSocketAddress
import java.nio.charset.StandardCharsets
import java.nio.file.Files
import java.util.UUID
import java.util.concurrent.{ConcurrentHashMap, ConcurrentLinkedQueue}
import scala.jdk.CollectionConverters._

/**
 * A zone server's word with Agones (ops/kubernetes/CLAUDE.md, *The zone servers*), against a sidecar of
 * the test's own (Agones' SDK over HTTP, as `Agones` speaks to it): its `zones` counter put right to what
 * `--zones` says and kept at the zones it hosts, which the zone servers' autoscaler keeps room on;
 * Allocated while it hosts a zone, a lingering one too (a fleet scaling down leaves it be), Ready again
 * once its last has closed; and its status line naming each zone with its players and its own ticks.
 * A real central server's directors and a real zone server, one player sent in who never comes.
 */
class ZoneServerAgonesTest {
  private val secret = "a test's own cluster secret".getBytes(StandardCharsets.UTF_8)
  private var director: MatchDirector = _
  private var zones: ZoneDirector = _
  private var server: MatchServer = _
  private var sidecar: HttpServer = _

  @After def shutDown(): Unit = {
    if (server != null) server.stop()
    if (zones != null) zones.stop()
    if (director != null) director.stop()
    if (sidecar != null) sidecar.stop(0)
  }

  private def waitUntil(what: String, ms: Long = 10000)(cond: => Boolean): Unit = {
    val end = System.currentTimeMillis() + ms
    while (!cond) {
      if (System.currentTimeMillis() > end) throw new AssertionError(s"timed out waiting for $what")
      Thread.sleep(10)
    }
  }

  /** What the GameServer's sidecar was told, in order ("POST /ready", "PATCH /v1beta1/counters/zones {...}"). */
  private val told = new ConcurrentLinkedQueue[String]()

  /** A sidecar saying the GameServer has an address and port, and a `zones` counter of capacity 3.
    * Bound on the wildcard, as the control port is: macOS checks a bind to 127.0.0.1 only against
    * 127.0.0.1, so a sidecar bound there was sometimes handed the very port another suite's control
    * listener held on the wildcard, and that suite's control link reached the sidecar instead (its
    * TLS hello answered "HTTP/1.1 400"). Two wildcard binds can't share a port. */
  private def startSidecar(): Int = {
    // (Its port's number, and the control ports' below, from FreePort, not 0: the system picks a number for a
    // socket on every address, which on a Mac may be one another process holds at 127.0.0.1 alone, where the
    // zone server dials them)
    sidecar = HttpServer.create(new InetSocketAddress(com.gridgame.e2e.FreePort()), 0)
    sidecar.createContext("/", (x: HttpExchange) => {
      val body = new String(x.getRequestBody.readAllBytes(), StandardCharsets.UTF_8)
      val path = x.getRequestURI.getPath
      val answer =
        if (path == "/gameserver")
          """{"status":{"state":"Scheduled","address":"10.1.2.3","ports":[{"name":"game","port":26003}],
            |"counters":{"zones":{"count":"0","capacity":"3"}}}}""".stripMargin
        else {
          if (path != "/health") told.add(s"${x.getRequestMethod} $path ${body.replaceAll("\\s", "")}".trim)
          "{}"
        }
      val bytes = answer.getBytes(StandardCharsets.UTF_8)
      x.sendResponseHeaders(200, bytes.length)
      x.getResponseBody.write(bytes)
      x.close()
    })
    sidecar.start()
    sidecar.getAddress.getPort
  }

  private def saw(what: String): Boolean = told.asScala.exists(_.startsWith(what))

  /** The last count the zones counter was set to (-1: never). */
  private def zonesCount: Int = told.asScala.toSeq.reverse.collectFirst {
    case t if t.startsWith("PATCH /v1beta1/counters/zones") && t.contains("count") =>
      t.substring(t.indexOf(':') + 1).takeWhile(_.isDigit).toInt
  }.getOrElse(-1)

  private final class FakeHost extends DirectorHost with ZoneHost {
    val outbox = new Outbox(new Sessions(new RateLimiter(), new ReplayGuard()))
    val players = new ConcurrentHashMap[UUID, Player]()
    def getConnectedPlayer(playerId: UUID): Player = players.get(playerId)
    def entryFailed(playerId: UUID, reason: Byte): Unit = ()
    def leftTheWorld(playerId: UUID): Unit = ()
    def lobbyOfMatch(lobbyId: Short, matchId: UUID): Lobby = null
    def matchFailed(lobby: Lobby, why: String): Unit = ()
    def playerLeftMatch(lobby: Lobby, playerId: UUID): Unit = ()
    def matchEnded(lobby: Lobby, outcome: MatchOutcome, journal: String): Unit = ()
    def matchLost(lobby: Lobby): Unit = ()
  }

  @Test def aZoneServerKeepsItsZonesCounterAndIsAllocatedWhileAZoneIsOpenLingeringToo(): Unit = {
    val host = new FakeHost
    val dir = Files.createTempDirectory("zone-agones-test")
    director = new MatchDirector(com.gridgame.e2e.FreePort(), secret, TlsProvider.load(dir.resolve(TlsProvider.IdentityFileName)), host)
    zones = new ZoneDirector(() => director.registeredServers, host, lingerMs = 800L)
    director.zones = zones
    director.bind()
    val sdk = startSidecar()
    // Room for two zones (`--zones=2`), where its GameServer's counter says three
    server = new MatchServer(MatchServer.Config(0, "127.0.0.1", director.boundPort, secret, capacity = Some(0), zones = 2,
      agones = Some(new Agones(sdk)), statusEveryMs = 0L))
    server.start()
    waitUntil("registered, and Ready")(server.isRegistered && saw("POST /ready"))
    assertTrue("its counter put right to what --zones says", saw("""PATCH /v1beta1/counters/zones {"capacity":2}"""))
    assertFalse("no matches counter on a zone server's GameServer", saw("PATCH /v1beta1/counters/matches"))
    assertEquals("players told the address and port Agones gave", 1, director.registeredServers.size)
    assertEquals(26003, director.registeredServers.head.port)

    // A player on the way in: the hub's zone opens there, the counter counts it, and it is Allocated
    val world = new Lobby(9, new UUID(0L, 0L), "The Realm", 0, 0, 5400)
    world.matchType = Lobby.Mmo
    world.status = LobbyStatus.IN_GAME
    val ann = new Player(UUID.randomUUID(), "ann", new Position(0, 0), 0x3366cc, 100)
    ann.setTcpChannel(new ServerTestKit.PeerChannel())
    host.players.put(ann.getId, ann)
    told.clear()
    zones.enter(world, ann, 3.toByte)
    waitUntil("the zone counted, and Allocated")(server.zonesHosted == 1 && zonesCount == 1 && saw("POST /allocate"))
    assertFalse(saw("POST /ready"))

    // Its status line names the zone, its players and how its own ticks went
    Thread.sleep(300)
    val line = server.zonesStatus
    assertEquals(1, line.size)
    assertTrue(line.head, line.head.matches("""in citadel 0 players, its tick [\d.]+ms, p99 <=\d+ms late, worst [\d.]+ms"""))

    // She goes: the zone lingers, still counted and Allocated; closed a linger on, Ready again, counted 0
    told.clear()
    zones.leave(ann.getId)
    Thread.sleep(400)
    assertEquals("lingering, still hosted", 1, server.zonesHosted)
    assertFalse("not Ready while a zone lingers", saw("POST /ready"))
    waitUntil("closed a linger after, Ready, counted none")(server.zonesHosted == 0 && saw("POST /ready") && zonesCount == 0)
  }

  @Test def toldNothingOfZonesItTakesItsRoomForThemFromItsCounter(): Unit = {
    val host = new FakeHost
    val dir = Files.createTempDirectory("zone-agones-test")
    director = new MatchDirector(com.gridgame.e2e.FreePort(), secret, TlsProvider.load(dir.resolve(TlsProvider.IdentityFileName)), host)
    zones = new ZoneDirector(() => director.registeredServers, host)
    director.zones = zones
    director.bind()
    val sdk = startSidecar()
    // `--matches=0` alone, as the zone servers' fleet runs it: its room for zones is its counter's, three
    server = new MatchServer(MatchServer.Config(0, "127.0.0.1", director.boundPort, secret, capacity = Some(0),
      zones = MatchServer.ZonesFromAgones, agones = Some(new Agones(sdk)), statusEveryMs = 0L))
    server.start()
    waitUntil("registered, and Ready")(server.isRegistered && saw("POST /ready"))
    assertEquals("registered with the room its counter gives", 3, director.registeredServers.head.zones)
    assertFalse("its counter left as it is", saw("PATCH /v1beta1/counters/zones {\"capacity\""))
  }
}
