package com.gridgame.server.cluster

import com.gridgame.common.WorldRegistry
import com.gridgame.common.model.{Player, Position}
import com.gridgame.common.protocol.{LobbyFailure, MatchAssignPacket, MatchAssignPart, Packet}
import com.gridgame.server.ServerTestKit
import com.gridgame.server.game.MatchOutcome
import com.gridgame.server.lobby.{Lobby, LobbyStatus}
import com.gridgame.server.net.{Outbox, RateLimiter, ReplayGuard, Sessions, TlsProvider}
import com.google.gson.JsonObject
import io.netty.bootstrap.Bootstrap
import io.netty.buffer.ByteBuf
import io.netty.channel.ChannelInitializer
import io.netty.channel.nio.NioEventLoopGroup
import io.netty.channel.socket.SocketChannel
import io.netty.channel.socket.nio.NioSocketChannel
import org.junit.After
import org.junit.Assert._
import org.junit.Test

import java.nio.charset.StandardCharsets
import java.nio.file.Files
import java.util.{Base64, UUID}
import java.util.concurrent.{ConcurrentHashMap, CountDownLatch, LinkedBlockingQueue, TimeUnit}
import scala.collection.mutable

/**
 * The central server's side of the MMO's zones (`ZoneDirector`, design/mmo.md, *Going in, and
 * leaving*), against zone servers scripted by the test over real control links (MatchDirector's
 * control port, which hands the director every message about a zone): which server opens the world's
 * zone (the one with the most room for zones, never one without), a player told where to go only once
 * the zone's server expects them, two arriving as the zone opens sharing it, an "expect" never
 * answered (the player told why, the server told to forget them), a server that fails to open one
 * offered none for a while, a zone server going away (whoever had been sent there out of the world,
 * whoever was on their way sent to another), a player going in again (out of where they were first,
 * and an answer about the arrival before changing nothing), and the last to leave closing the zone.
 * ZoneServerTest (e2e) has the whole of it with real zone servers and clients.
 */
class ZoneDirectorTest {
  private val secret = "a test's own cluster secret".getBytes(StandardCharsets.UTF_8)
  private val group = new NioEventLoopGroup(1)
  private val scripted = mutable.Buffer[Scripted]()
  private var director: MatchDirector = _
  private var zones: ZoneDirector = _
  private val host = new FakeHost

  @After def shutDown(): Unit = {
    scripted.foreach(s => try s.link.close() catch { case _: Throwable => })
    if (zones != null) zones.stop()
    if (director != null) director.stop()
    group.shutdownGracefully()
  }

  private def waitUntil(what: String, ms: Long = 5000)(cond: => Boolean): Unit = {
    val end = System.currentTimeMillis() + ms
    while (!cond) {
      if (System.currentTimeMillis() > end) throw new AssertionError(s"timed out waiting for $what")
      Thread.sleep(5)
    }
  }

  /** The control port and the zones' director on it, as GameServer puts them together. */
  private def startDirector(waitMs: Long = 30000L, lingerMs: Long = 0L): Int = {
    val dir = Files.createTempDirectory("zone-director-test")
    director = new MatchDirector(0, secret, TlsProvider.load(dir.resolve(TlsProvider.IdentityFileName)), host, waitMs = 30000L)
    zones = new ZoneDirector(() => director.registeredServers, host, waitMs, lingerMs)
    director.zones = zones
    director.bind()
    director.boundPort
  }

  /** What the central server needs of its players, and what the director told it. */
  private final class FakeHost extends DirectorHost with ZoneHost {
    val outbox = new Outbox(new Sessions(new RateLimiter(), new ReplayGuard()))
    val players = new ConcurrentHashMap[UUID, Player]()
    val channels = new ConcurrentHashMap[UUID, ServerTestKit.PeerChannel]()
    val failed = new LinkedBlockingQueue[(UUID, Byte)]()
    val left = new LinkedBlockingQueue[UUID]()
    def getConnectedPlayer(playerId: UUID): Player = players.get(playerId)
    def entryFailed(playerId: UUID, reason: Byte): Unit = failed.add((playerId, reason))
    def leftTheWorld(playerId: UUID): Unit = left.add(playerId)
    // The matches' side: none here
    def lobbyOfMatch(lobbyId: Short, matchId: UUID): Lobby = null
    def matchFailed(lobby: Lobby, why: String): Unit = ()
    def playerLeftMatch(lobby: Lobby, playerId: UUID): Unit = ()
    def matchEnded(lobby: Lobby, outcome: MatchOutcome, journal: String): Unit = ()
    def matchLost(lobby: Lobby): Unit = ()
  }

  /** The world's lobby, as LobbyHandler keeps it. */
  private val world = {
    val l = new Lobby(9, new UUID(0L, 0L), "The Realm", 0, 0, 1000)
    l.matchType = Lobby.Mmo
    l.status = LobbyStatus.IN_GAME
    l
  }

  /** A logged-in player, sent into the world as the Wizard. */
  private def enter(name: String): UUID = {
    val id = UUID.randomUUID()
    if (!host.players.containsKey(id)) {
      val p = new Player(id, name, new Position(0, 0), 0x3366cc, 100)
      val ch = new ServerTestKit.PeerChannel()
      p.setTcpChannel(ch)
      host.players.put(id, p)
      host.channels.put(id, ch)
    }
    zones.enter(world, host.players.get(id), 3.toByte)
    id
  }

  private def again(id: UUID): Unit = zones.enter(world, host.players.get(id), 3.toByte)

  /** What a player was sent over TCP so far. */
  private def sent(playerId: UUID): Seq[Packet] = {
    val ch = host.channels.get(playerId)
    ch.runPendingTasks()
    Iterator.continually(ch.readOutbound[ByteBuf]()).takeWhile(_ != null).map(ServerTestKit.decode).toSeq
  }

  /** A zone server the test speaks for: it registers with room for `zones` zones (and `capacity` slots of
    * matches) and says what the test says. */
  private final class Scripted(controlPort: Int, val zoneRoom: Int, val capacity: Int) {
    val heard = new LinkedBlockingQueue[JsonObject]()
    @volatile var link: ControlLink = _
    private val opened = new CountDownLatch(1)
    new Bootstrap().group(group).channel(classOf[NioSocketChannel])
      .handler(new ChannelInitializer[SocketChannel] {
        override def initChannel(ch: SocketChannel): Unit =
          ControlLink.pipeline(ch, ControlLink.clientTls(ch, null), central = false, secret, l => {
            link = l
            opened.countDown()
            new ControlListener {
              def onMessage(l: ControlLink, msg: JsonObject): Unit = heard.add(msg)
              def onClosed(l: ControlLink): Unit = ()
            }
          })
      })
      .connect("127.0.0.1", controlPort).sync()
    assertTrue("the control link opened", opened.await(5, TimeUnit.SECONDS))
    scripted += this
    val port: Int = 26100 + scripted.indexOf(this)

    def register(withZones: Boolean = true): Unit = {
      val m = ControlLink.message("register")
      m.addProperty("host", "127.0.0.1")
      m.addProperty("port", port)
      val key = new Array[Byte](MatchAssignPacket.KeyHashSize)
      new java.util.Random(port).nextBytes(key)
      m.addProperty("fingerprint", MatchAssignPacket.fingerprintOf(key))
      m.addProperty("build", "test")
      m.addProperty("capacity", capacity)
      // A server too old to say has room for none
      if (withZones) m.addProperty("zones", zoneRoom)
      link.send(m)
    }

    /** The next message of `kind` it was sent (the others before it are passed over). */
    def next(kind: String, ms: Long = 5000): JsonObject = {
      val end = System.currentTimeMillis() + ms
      while (System.currentTimeMillis() < end) {
        val m = heard.poll(20, TimeUnit.MILLISECONDS)
        if (m != null && ControlLink.kindOf(m) == kind) return m
      }
      throw new AssertionError(s"no '$kind' came")
    }

    /** Nothing of `kind` comes within `ms`. */
    def nothing(kind: String, ms: Long = 300): Unit = {
      val end = System.currentTimeMillis() + ms
      while (System.currentTimeMillis() < end) {
        val m = heard.poll(20, TimeUnit.MILLISECONDS)
        if (m != null && ControlLink.kindOf(m) == kind) throw new AssertionError(s"an unexpected '$kind': $m")
      }
    }

    def say(kind: String, zone: UUID, playerId: UUID = null, arrival: Long = -1L): Unit =
      link.send(ZoneSpec.about(kind, zone, playerId, arrival))

    /** "open" came: the zone it was asked to open. */
    def open(): ZoneSpec = ZoneSpec.fromJson(next("open"))
    def expect(): ZoneArrival = ZoneSpec.arrivalFromJson(next("expect"))
  }

  private def registered(controlPort: Int, zoneRoom: Int, capacity: Int = 0, withZones: Boolean = true): Scripted = {
    val before = director.registered
    val s = new Scripted(controlPort, zoneRoom, capacity)
    s.register(withZones)
    waitUntil("it to register")(director.registered == before + 1)
    s
  }

  /** The MATCH_ASSIGN a player was sent: the address's part (port, ticket) and the key's. */
  private def assigned(id: UUID): (MatchAssignPacket, MatchAssignPacket) = {
    val got = mutable.Buffer[Packet]()
    waitUntil("the player told where to go") { got ++= sent(id); got.size >= 2 }
    got.toSeq match {
      case Seq(address: MatchAssignPacket, identity: MatchAssignPacket) =>
        assertEquals(MatchAssignPart.ADDRESS, address.part)
        assertEquals(MatchAssignPart.IDENTITY, identity.part)
        (address, identity)
      case other => fail(s"not a zone server's address and key: $other"); null
    }
  }

  @Test def everyZoneOfTheWorldAsCutHasSeatsOfItsOwnAndTheWholeRealmTheWorlds(): Unit = {
    // What a zone server was measured to hold of each (design/mmo.md, *A zone's seats*), read as a zone
    // is opened; the whole Realm, the one world played until crossing lands, seats the world's lobby's
    assertEquals(WorldRegistry.MmoZones.toSet, ZoneDirector.Seats.keySet)
    for (z <- WorldRegistry.MmoZones) {
      assertEquals(z, ZoneDirector.Seats(z), ZoneDirector.seatsOf(z, 1000))
      assertTrue(s"$z seats a crowd's worth and less than a zone server held of it", ZoneDirector.seatsOf(z, 1000) >= 300 &&
        ZoneDirector.seatsOf(z, 1000) < 1000)
    }
    assertEquals(777, ZoneDirector.seatsOf(ZoneDirector.HubZone, 777))
  }

  @Test def theWorldsZoneOpensOnTheServerWithTheMostRoomForZonesAndNeverOneWithout(): Unit = {
    val port = startDirector()
    val matchesOnly = registered(port, zoneRoom = 0, capacity = 16)
    val old = registered(port, zoneRoom = 0, capacity = 16, withZones = false)
    val one = registered(port, zoneRoom = 1)
    val two = registered(port, zoneRoom = 2)
    val ann = enter("ann")
    val spec = two.open()
    assertEquals("the hub's zone: the whole Realm", ZoneDirector.HubZone, spec.name)
    assertEquals(WorldRegistry.MmoWorld, spec.map)
    assertEquals("its players told the world's lobby", world.id, spec.lobbyId)
    assertEquals(1000, spec.seats)
    Seq(matchesOnly, old, one).foreach(_.nothing("open", 200))
    assertEquals(1, zones.zonesOpen)
    assertEquals(Some(spec.zone), zones.zoneOf(ann))

    // A server of no slots takes no match, though it has room for zones
    assertEquals("only the match servers' slots are free", 32, director.free)
  }

  @Test def aPlayerIsToldWhereToGoOnlyOnceTheZonesServerExpectsThem(): Unit = {
    val port = startDirector()
    val s = registered(port, zoneRoom = 1)
    val ann = enter("ann")
    val spec = s.open()
    s.nothing("expect", 200)
    assertTrue("nothing before the zone is open", sent(ann).isEmpty)
    s.say("opened", spec.zone)
    val e = s.expect()
    assertEquals(ann, e.playerId)
    assertEquals(spec.zone, e.zone)
    assertEquals(ZoneSpec.AtHub, e.at)
    assertEquals(3.toByte, e.characterId)
    assertEquals("ann", e.name)
    Thread.sleep(150)
    assertTrue("nothing before it says it expects them", sent(ann).isEmpty)
    s.say("expecting", spec.zone, ann, e.arrival)
    val (address, identity) = assigned(ann)
    assertEquals(s.port, address.port)
    assertArrayEquals("the ticket it expects them with", e.ticket, address.ticket)
    assertEquals(MatchAssignPacket.fingerprintOf({ val k = new Array[Byte](32); new java.util.Random(s.port).nextBytes(k); k }),
      identity.fingerprint)
    s.say("arrived", spec.zone, ann, e.arrival)
    assertTrue(host.failed.isEmpty && host.left.isEmpty)
  }

  @Test def twoArrivingAsTheZoneOpensShareIt(): Unit = {
    val port = startDirector()
    val s = registered(port, zoneRoom = 2)
    val ann = enter("ann")
    val bob = enter("bob")
    val spec = s.open()
    s.nothing("open", 300)
    assertEquals("one zone, not one each", 1, zones.zonesOpen)
    s.say("opened", spec.zone)
    val first = s.expect()
    val second = s.expect()
    assertEquals(Set(ann, bob), Set(first.playerId, second.playerId))
    assertTrue("both in the one zone", first.zone == spec.zone && second.zone == spec.zone)
    assertFalse("a ticket each", java.util.Arrays.equals(first.ticket, second.ticket))
    Seq(first, second).foreach(e => s.say("expecting", spec.zone, e.playerId, e.arrival))
    assertArrayEquals(first.ticket, assigned(first.playerId)._1.ticket)
    assertArrayEquals(second.ticket, assigned(second.playerId)._1.ticket)
  }

  @Test def anExpectNeverAnsweredRefusesThePlayerAndTellsTheServerToForgetThem(): Unit = {
    val port = startDirector(waitMs = 800L)
    val s = registered(port, zoneRoom = 1)
    val ann = enter("ann")
    val spec = s.open()
    s.say("opened", spec.zone)
    val e = s.expect()
    // ...and nothing more from it
    val (who, why) = host.failed.poll(5, TimeUnit.SECONDS)
    assertEquals(ann, who)
    assertEquals(LobbyFailure.SERVER_FULL, why)
    val removed = s.next("remove")
    assertEquals(ann, ZoneSpec.playerOf(removed))
    assertEquals("the arrival it was expecting", e.arrival, ZoneSpec.arrivalOf(removed))
    assertEquals("nobody on their way: it closes", spec.zone, ZoneSpec.zoneOf(s.next("close")))
    // Its "expecting" too late: nobody is told where to go
    s.say("expecting", spec.zone, ann, e.arrival)
    Thread.sleep(200)
    assertTrue(sent(ann).isEmpty)
    assertEquals(None, zones.zoneOf(ann))
  }

  @Test def aServerThatFailsToOpenTheZoneIsOfferedNoneForAWhileAndAnotherTakesIt(): Unit = {
    val port = startDirector()
    val a = registered(port, zoneRoom = 2)
    val b = registered(port, zoneRoom = 1)
    val ann = enter("ann")
    val spec = a.open()
    val failed = ZoneSpec.about("failed", spec.zone)
    failed.addProperty("why", "the map wouldn't load")
    a.link.send(failed)
    val other = b.open()
    assertNotEquals(spec.zone, other.zone)
    b.say("opened", other.zone)
    assertEquals(ann, b.expect().playerId)
    assertTrue("still on their way", host.failed.isEmpty)
  }

  @Test def aZoneServerGoingAwayPutsWhoeverWasThereOutAndWhoeverWasOnTheirWayOnAnother(): Unit = {
    val port = startDirector()
    val a = registered(port, zoneRoom = 1)
    val ann = enter("ann")
    val spec = a.open()
    a.say("opened", spec.zone)
    val e = a.expect()
    a.say("expecting", spec.zone, ann, e.arrival)
    assigned(ann)
    a.say("arrived", spec.zone, ann, e.arrival)
    // Bob on his way, not yet told where
    val bob = enter("bob")
    assertEquals(bob, a.expect().playerId)

    val b = registered(port, zoneRoom = 1)
    a.link.close()
    // Ann, sent there, is out of the world (her client asks to go in again); bob is sent to the other
    assertEquals(ann, host.left.poll(5, TimeUnit.SECONDS))
    val again = b.open()
    b.say("opened", again.zone)
    val bobs = b.expect()
    assertEquals(bob, bobs.playerId)
    b.say("expecting", again.zone, bob, bobs.arrival)
    assertEquals(b.port, assigned(bob)._1.port)
    assertTrue("never refused", host.failed.isEmpty)
    assertEquals(None, zones.zoneOf(ann))
  }

  @Test def goingInAgainIsOutOfWhereTheyWereAndAnAnswerAboutTheArrivalBeforeChangesNothing(): Unit = {
    val port = startDirector()
    val s = registered(port, zoneRoom = 1)
    val ann = enter("ann")
    val spec = s.open()
    s.say("opened", spec.zone)
    val first = s.expect()
    s.say("expecting", spec.zone, ann, first.arrival)
    assigned(ann)
    s.say("arrived", spec.zone, ann, first.arrival)

    // Her client lost the zone's server and asks again: out of the arrival before ("remove"), then
    // expected anew, in the same zone (which stays open: she is the only one in it)
    again(ann)
    val removed = s.next("remove")
    assertEquals(first.arrival, ZoneSpec.arrivalOf(removed))
    val second = s.expect()
    assertTrue(second.arrival > first.arrival)
    assertEquals(spec.zone, second.zone)
    assertFalse(java.util.Arrays.equals(first.ticket, second.ticket))
    s.nothing("close", 200)

    // The server's word that she left, by the arrival before (its connection closing late): nothing
    s.say("left", spec.zone, ann, first.arrival)
    s.say("expecting", spec.zone, ann, second.arrival)
    assertArrayEquals(second.ticket, assigned(ann)._1.ticket)
    assertTrue("still in the world", host.left.isEmpty)
    assertEquals(Some(spec.zone), zones.zoneOf(ann))

    // By this arrival: out of the world, and the zone, empty, closes
    s.say("left", spec.zone, ann, second.arrival)
    assertEquals(ann, host.left.poll(5, TimeUnit.SECONDS))
    assertEquals(spec.zone, ZoneSpec.zoneOf(s.next("close")))
  }

  @Test def theLastToLeaveClosesTheZoneAndAnEmptyOneLingersOnlyAsLongAsItIsTold(): Unit = {
    val port = startDirector(lingerMs = 600L)
    val s = registered(port, zoneRoom = 1)
    val ann = enter("ann")
    val spec = s.open()
    s.say("opened", spec.zone)
    val e = s.expect()
    s.say("expecting", spec.zone, ann, e.arrival)
    assigned(ann)

    // Out of the world: the server is told to forget her, and the empty zone stays its linger...
    zones.leave(ann)
    assertEquals(e.arrival, ZoneSpec.arrivalOf(s.next("remove")))
    s.nothing("close", 300)
    // ...one arriving within it has it as it is
    val bob = enter("bob")
    assertEquals(bob, s.expect().playerId)
    s.nothing("open", 200)
    zones.leave(bob)
    assertEquals(spec.zone, ZoneSpec.zoneOf(s.next("close", 3000)))
    assertEquals(0, zones.zonesOpen)
    // The next to go in opens a new one
    enter("cat")
    assertNotEquals(spec.zone, s.open().zone)
  }

  @Test def withNoServerWithRoomTheyWaitForOneAndAreRefusedPastTheWait(): Unit = {
    val port = startDirector(waitMs = 1000L)
    // Nobody registered at all: refused once the wait is over
    val bob = enter("bob")
    Thread.sleep(300)
    assertEquals("waiting for a server with room", 1, zones.queued)
    assertTrue(host.failed.isEmpty)
    val (who, why) = host.failed.poll(5, TimeUnit.SECONDS)
    assertEquals(bob, who)
    assertEquals(LobbyFailure.SERVER_FULL, why)
    assertEquals(0, zones.queued)

    // One with room registering within the wait (an autoscaler's, or the one inside the server as it
    // starts): the zone opens there, for whoever was waiting
    val ann = enter("ann")
    Thread.sleep(200)
    val s = registered(port, zoneRoom = 1)
    val spec = s.open()
    assertEquals(0, zones.queued)
    s.say("opened", spec.zone)
    val e = s.expect()
    assertEquals(ann, e.playerId)
    s.say("expecting", spec.zone, ann, e.arrival)
    assertArrayEquals(e.ticket, assigned(ann)._1.ticket)
  }
}
