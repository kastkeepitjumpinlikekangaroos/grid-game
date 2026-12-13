package com.gridgame.server.cluster

import com.gridgame.common.WorldRegistry
import com.gridgame.common.model.{CharacterId, ItemType, Player, Position, QuestLog, QuestState}
import com.gridgame.common.protocol.{CrossingWord, GameEvent, GameEventPacket, LobbyFailure, MatchAssignPacket, MatchAssignPart, Packet}
import com.gridgame.server.ServerTestKit
import com.gridgame.server.game.{Carried, MatchOutcome}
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
import scala.jdk.CollectionConverters._

/**
 * The central server's side of the MMO's zones (`ZoneDirector`, design/mmo.md, *Going in, and
 * leaving*), against zone servers scripted by the test over real control links (MatchDirector's
 * control port, which hands the director every message about a zone): which server opens the world's
 * zone (the one with the most room for zones, never one without), a player told where to go only once
 * the zone's server expects them, two arriving as the zone opens sharing it, an "expect" never
 * answered (the player told why, the server told to forget them), a server that fails to open one
 * offered none for a while, a zone server going away (whoever had been sent there out of the world,
 * whoever was on their way sent to another), a player going in again (out of where they were first,
 * and an answer about the arrival before changing nothing), the last to leave closing the zone, and a
 * zone server draining (its zones moved to copies elsewhere, everyone in them with what they carry, where
 * they stood; waiting for a server with room; an empty one closed and one not yet open opened elsewhere).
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
  private def startDirector(waitMs: Long = 30000L, lingerMs: Long = 0L, seats: String => Int = ZoneDirector.seatsOf,
                            entry: String = ZoneDirector.HubZone): Int = {
    val dir = Files.createTempDirectory("zone-director-test")
    // (Its control port's number from FreePort, not 0: the system picks a number for a socket on every address,
    // which on a Mac may be one another process holds at 127.0.0.1 alone, where this suite's servers dial it)
    director = new MatchDirector(com.gridgame.e2e.FreePort(), secret, TlsProvider.load(dir.resolve(TlsProvider.IdentityFileName)), host, waitMs = 30000L)
    zones = new ZoneDirector(() => director.registeredServers, host, waitMs, lingerMs, seats, entryZone = entry)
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
    val allClosed = new java.util.concurrent.atomic.AtomicInteger()
    def getConnectedPlayer(playerId: UUID): Player = players.get(playerId)
    def entryFailed(playerId: UUID, reason: Byte): Unit = failed.add((playerId, reason))
    def leftTheWorld(playerId: UUID): Unit = left.add(playerId)
    override def zonesAllClosed(): Unit = allClosed.incrementAndGet()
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

    // What it was sent and the test hasn't taken yet, in order: taking one kind leaves the others
    private val unread = mutable.Buffer[JsonObject]()

    private def take(kind: String): Option[JsonObject] = {
      val i = unread.indexWhere(m => ControlLink.kindOf(m) == kind)
      if (i < 0) None else Some(unread.remove(i))
    }

    /** The first message of `kind` it was sent that the test hasn't taken (those of other kinds stay). */
    def next(kind: String, ms: Long = 5000): JsonObject = {
      val end = System.currentTimeMillis() + ms
      while (System.currentTimeMillis() < end) {
        val got = take(kind)
        if (got.isDefined) return got.get
        val m = heard.poll(20, TimeUnit.MILLISECONDS)
        if (m != null) unread += m
      }
      take(kind).getOrElse(throw new AssertionError(s"no '$kind' came"))
    }

    /** Nothing of `kind` comes within `ms` (nor is waiting untaken). */
    def nothing(kind: String, ms: Long = 300): Unit = {
      val end = System.currentTimeMillis() + ms
      while (System.currentTimeMillis() < end) {
        val m = heard.poll(20, TimeUnit.MILLISECONDS)
        if (m != null) unread += m
      }
      take(kind).foreach(m => throw new AssertionError(s"an unexpected '$kind': $m"))
    }

    def say(kind: String, zone: UUID, playerId: UUID = null, arrival: Long = -1L): Unit =
      link.send(ZoneSpec.about(kind, zone, playerId, arrival))

    /** "open" came: the zone it was asked to open. */
    def open(ms: Long = 5000): ZoneSpec = ZoneSpec.fromJson(next("open", ms))

    /** Has a message of `kind` come (waiting a moment for one), untaken? */
    def has(kind: String, ms: Long = 2000): Boolean = {
      val end = System.currentTimeMillis() + ms
      while (System.currentTimeMillis() < end && !unread.exists(m => ControlLink.kindOf(m) == kind)) {
        val m = heard.poll(20, TimeUnit.MILLISECONDS)
        if (m != null) unread += m
      }
      unread.exists(m => ControlLink.kindOf(m) == kind)
    }

    /** The arrival the newest "expect" for `pid` named (taken or not). */
    def unreadArrivalOf(pid: UUID): Long = expectedArrivals.getOrElse(pid, -1L)
    val expectedArrivals = mutable.Map[UUID, Long]()
    def expect(): ZoneArrival = {
      val e = ZoneSpec.arrivalFromJson(next("expect"))
      expectedArrivals(e.playerId) = e.arrival
      e
    }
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

  @Test def everyZoneOfTheWorldHasSeatsOfItsOwnAndTheWorldACapOfTheCentralServers(): Unit = {
    // What a zone server was measured to hold of each (design/mmo.md, *A zone's seats*), read as a copy
    // of a zone is opened; the world's lobby seats what the central server takes, not the zones' sum (a
    // zone has as many copies as there are servers with room for them)
    assertEquals(WorldRegistry.MmoAllZones.toSet, ZoneDirector.Seats.keySet)
    for (z <- WorldRegistry.MmoZones) {
      assertEquals(z, ZoneDirector.Seats(z), ZoneDirector.seatsOf(z))
      assertTrue(s"$z seats a crowd's worth and less than a zone server held of it", ZoneDirector.seatsOf(z) >= 300 &&
        ZoneDirector.seatsOf(z) < 1000)
    }
    // A building's inside seats a room's worth: a crowd in a tavern, a thousand cells or so of floor
    for (z <- WorldRegistry.MmoInteriors) {
      assertEquals(z, ZoneDirector.BuildingSeats, ZoneDirector.seatsOf(z))
      assertTrue(s"$z seats a room's worth", ZoneDirector.seatsOf(z) >= 40 && ZoneDirector.seatsOf(z) <= 200)
    }
    assertEquals("the hub is the Citadel's zone", WorldRegistry.MmoHubZone, ZoneDirector.HubZone)
    startDirector()
    assertEquals(ZoneDirector.WorldSeats, zones.worldSeats)
    // More than the world's zones as they were when the cap was set seat once each (the fourteen's 8,400: design/mmo.md,
    // *The central server*). Since the Ironpeaks, the seventeenth (2026-12-13), every zone full once is 10,200, past the
    // cap: the central server is what binds the world first, as it was already of its copies; raising it is its pod's
    val fourteen = WorldRegistry.MmoZones.filterNot(Set("arcanum", "carnival", "ironpeaks", "reef"))
    assertEquals(14, fourteen.size)
    assertTrue("more than the fourteen zones seat once each", ZoneDirector.WorldSeats > fourteen.map(ZoneDirector.seatsOf).sum)
  }

  @Test def aSettingOfSeatsNamesEveryZoneOrOneAndRefusesAnythingElse(): Unit = {
    // GRIDGAME_ZONE_SEATS, --zone-seats: a number for every zone, a zone's own, or both
    val every = ZoneDirector.seatsFrom("800")
    assertEquals(WorldRegistry.MmoZones.map(_ => 800), WorldRegistry.MmoZones.map(every))
    // ...every zone of the nine: a building's inside keeps its room's worth unless it is named itself
    assertEquals(ZoneDirector.BuildingSeats, every("citadel_tavern"))
    val tavern = ZoneDirector.seatsFrom("2,citadel_tavern=3")
    assertEquals(3, tavern("citadel_tavern"))
    assertEquals(2, tavern("citadel"))
    assertEquals(ZoneDirector.BuildingSeats, tavern("dunes_bank"))
    val one = ZoneDirector.seatsFrom("citadel=900")
    assertEquals(900, one("citadel"))
    assertEquals("the rest as they are", ZoneDirector.seatsOf("tundra"), one("tundra"))
    val both = ZoneDirector.seatsFrom(" 700 , citadel = 900 ")
    assertEquals(900, both("citadel"))
    assertEquals(700, both("wildwood"))
    for (bad <- Seq("none", "0", "-5", "citadle=900", "citadel=", "citadel=lots", "citadel_inn=40"))
      try { ZoneDirector.seatsFrom(bad); fail(s"'$bad' taken") }
      catch { case e: IllegalArgumentException => assertNotNull(e.getMessage) }
  }

  @Test def theWorldsZoneOpensOnTheServerWithTheMostRoomForZonesAndNeverOneWithout(): Unit = {
    val port = startDirector()
    val matchesOnly = registered(port, zoneRoom = 0, capacity = 16)
    val old = registered(port, zoneRoom = 0, capacity = 16, withZones = false)
    val one = registered(port, zoneRoom = 1)
    val two = registered(port, zoneRoom = 2)
    val ann = enter("ann")
    val spec = two.open()
    assertEquals("the hub's zone: the Citadel's", ZoneDirector.HubZone, spec.name)
    assertEquals(WorldRegistry.mmoZoneFile(ZoneDirector.HubZone), spec.map)
    assertEquals("its players told the world's lobby", world.id, spec.lobbyId)
    assertEquals(ZoneDirector.seatsOf(ZoneDirector.HubZone), spec.seats)
    Seq(matchesOnly, old, one).foreach(_.nothing("open", 200))
    assertEquals(1, zones.zonesOpen)
    assertEquals(Some(spec.zone), zones.zoneOf(ann))

    // A server of no slots takes no match, though it has room for zones
    assertEquals("only the match servers' slots are free", 32, director.free)
  }

  @Test def aDevToolMayHaveTheWorldGoneIntoAtAnotherZonesTown(): Unit = {
    // GRIDGAME_ENTRY_ZONE (the live bench played in each zone from its own town): a zone of the world, or the hub
    assertEquals("none: the hub", ZoneDirector.HubZone, ZoneDirector.entryFrom(null))
    assertEquals(ZoneDirector.HubZone, ZoneDirector.entryFrom(" "))
    assertEquals("dunes", ZoneDirector.entryFrom(" Dunes "))
    assertEquals("no zone of the world: the hub", ZoneDirector.HubZone, ZoneDirector.entryFrom("atlantis"))
    assertEquals("a building's inside is no way in", ZoneDirector.HubZone, ZoneDirector.entryFrom("citadel_tavern"))
    assertEquals("nor an adventure's hall", ZoneDirector.HubZone,
      ZoneDirector.entryFrom(WorldRegistry.MmoAllZones.find(WorldRegistry.isMmoAdventure).get))
    // Started with one, going in opens that zone and comes into it at its town, as into the hub's
    val port = startDirector(entry = "dunes")
    val s = registered(port, zoneRoom = 1)
    val ann = enter("ann")
    val spec = s.open()
    assertEquals("dunes", spec.name)
    assertEquals(WorldRegistry.mmoZoneFile("dunes"), spec.map)
    s.say("opened", spec.zone)
    val e = s.expect()
    assertEquals(ann, e.playerId)
    assertEquals("at its town", ZoneSpec.AtHub, e.at)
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

  // ── Crossing (design/mmo.md, *Crossing*) ───────────────────────────────────

  /** `name` (a new player) gone in and arrived at the hub on `s`: their id, the hub's spec, their arrival. */
  private def inTheHub(s: Scripted, name: String, open: Boolean = true): (UUID, ZoneSpec, ZoneArrival) = {
    val id = enter(name)
    val spec = if (open) { val sp = s.open(); s.say("opened", sp.zone); sp } else null
    val e = s.expect()
    val zone = if (spec != null) spec else ZoneSpec(e.zone, ZoneDirector.HubZone, "", 0, 0)
    s.say("expecting", zone.zone, id, e.arrival)
    assigned(id)
    s.say("arrived", zone.zone, id, e.arrival)
    (id, zone, e)
  }

  private val carried = Carried(character = CharacterId.Wizard.id, health = 77, kills = 2, deaths = 1,
    items = Seq(ItemType.Gem.id, ItemType.Heart.id), slowedMs = 1200L, slowMultiplier = 0.5f, foughtAgoMs = 3500L,
    // A quest under way and one handed in (design/mmo.md, *Quests*), and gold in the purse (*Gold*)
    quests = Seq(QuestLog.Entry(0, QuestState.Active, 17), QuestLog.Entry(3, QuestState.Done, 25)), gold = 321)

  /** `s` says `id` (by arrival `e`) went through the hub's north gate, into the Wildwood by its south. */
  private def crossNorth(s: Scripted, zone: UUID, id: UUID, arrival: Long, what: Carried = carried): Unit = {
    val m = ZoneSpec.about("crossing", zone, id, arrival)
    m.addProperty("gate", "north")
    m.addProperty("to", "wildwood")
    m.addProperty("toGate", "south")
    m.add("carried", ZoneSpec.carriedJson(what))
    s.link.send(m)
  }

  @Test def aCrossingIsExpectedAcrossTheGateCarryingWhatTheyCarriedAndSentThereOnlyOnceExpected(): Unit = {
    val port = startDirector()
    val s = registered(port, zoneRoom = 2)
    val (ann, hub, first) = inTheHub(s, "ann")
    crossNorth(s, hub.zone, ann, first.arrival)
    // The zone across opened (on the server with room), and she is expected there by its south gate
    val wild = s.open()
    assertEquals("wildwood", wild.name)
    assertEquals(WorldRegistry.mmoZoneFile("wildwood"), wild.map)
    assertEquals(ZoneDirector.seatsOf("wildwood"), wild.seats)
    s.say("opened", wild.zone)
    val e = s.expect()
    assertEquals(ann, e.playerId)
    assertEquals(wild.zone, e.zone)
    assertEquals("by the gate across", "south", e.at)
    assertTrue("a new arrival", e.arrival > first.arrival)
    assertFalse("a new ticket", java.util.Arrays.equals(first.ticket, e.ticket))
    assertEquals("carrying what she carried", carried, ZoneSpec.carriedFrom(e.carried))
    assertEquals(CharacterId.Wizard.id, e.characterId)
    assertEquals(Some("wildwood"), zones.zoneNameOf(ann))
    // The hub she left: empty, it closes (no linger in this test); nothing sent to it about her
    assertEquals(hub.zone, ZoneSpec.zoneOf(s.next("close")))
    Thread.sleep(150)
    assertTrue("nowhere to go until the zone across expects her", sent(ann).isEmpty)
    s.say("expecting", wild.zone, ann, e.arrival)
    val (address, _) = assigned(ann)
    assertArrayEquals("its ticket", e.ticket, address.ticket)
    s.say("arrived", wild.zone, ann, e.arrival)
    assertTrue("never out of the world", host.left.isEmpty && host.failed.isEmpty)
    // A word about the arrival before, from the hub's server, changes nothing
    s.say("left", hub.zone, ann, first.arrival)
    Thread.sleep(100)
    assertTrue(host.left.isEmpty)
    assertEquals(Some(wild.zone), zones.zoneOf(ann))
  }

  @Test def aBuildingsInsideIsPlayedOnTheServerOfTheTownItIsEnteredFromTakingNoneOfItsRoom(): Unit = {
    // design/mmo.md, *Buildings*: the Citadel's tavern is a zone of its own, gone into by its door, and
    // played beside the copy of the town whose door it was: whoever goes in has left the town
    val port = startDirector()
    val s = registered(port, zoneRoom = 1)
    val (ann, hub, first) = inTheHub(s, "ann")
    // Its one zone's room taken by the hub; another server with room for one comes
    val other = registered(port, zoneRoom = 1)
    def through(zone: UUID, arrival: Long, gate: String, to: String, toGate: String): Unit = {
      val m = ZoneSpec.about("crossing", zone, ann, arrival)
      m.addProperty("gate", gate)
      m.addProperty("to", to)
      m.addProperty("toGate", toGate)
      m.add("carried", ZoneSpec.carriedJson(carried))
      s.link.send(m)
    }
    // Through the tavern's door: opened on the hub's own server, for all its room is the hub's
    through(hub.zone, first.arrival, "tavern", "citadel_tavern", "door")
    val inside = s.open()
    assertEquals("citadel_tavern", inside.name)
    assertEquals(WorldRegistry.mmoZoneFile("citadel_tavern"), inside.map)
    assertEquals("a room's seats", ZoneDirector.BuildingSeats, inside.seats)
    other.nothing("open")
    s.say("opened", inside.zone)
    val e = s.expect()
    assertEquals(inside.zone, e.zone)
    assertEquals("by its door", "door", e.at)
    assertEquals("carrying what she carried", carried, ZoneSpec.carriedFrom(e.carried))
    assertEquals(Some("citadel_tavern"), zones.zoneNameOf(ann))
    s.say("expecting", inside.zone, ann, e.arrival)
    assigned(ann)
    s.say("arrived", inside.zone, ann, e.arrival)
    // The hub she left closes (no linger in this test); out of the tavern's door, back into a copy of the
    // town at the tavern's door, opened on the server with the most room for a zone, the first registered
    // of equals: hers again, since the tavern on it took none of its room
    assertEquals(hub.zone, ZoneSpec.zoneOf(s.next("close")))
    through(inside.zone, e.arrival, "door", "citadel", "tavern")
    val town = s.open()
    assertEquals("citadel", town.name)
    other.nothing("open")
    s.say("opened", town.zone)
    val back = s.expect()
    assertEquals("at the tavern's door", "tavern", back.at)
    assertEquals(Some("citadel"), zones.zoneNameOf(ann))
    assertTrue("never out of the world", host.left.isEmpty && host.failed.isEmpty)
  }

  @Test def nobodyIsAwayAtABoutPastAQuarterOfAnHourWhateverBecameOfIt(): Unit = {
    // design/mmo.md, *The tavern's pit*: nobody is away past Arena.MostAwayMs whatever becomes of a bout. On a clock
    // of the test's (ZoneDirector.clock), moved on rather than waited
    val skew = new java.util.concurrent.atomic.AtomicLong(0L)
    val port = startDirector()
    zones.clock = () => System.currentTimeMillis() + skew.get
    val s = registered(port, zoneRoom = 1)
    val (ann, hub, first) = inTheHub(s, "ann")
    val m = ZoneSpec.about("crossing", hub.zone, ann, first.arrival)
    m.addProperty("gate", "tavern"); m.addProperty("to", "citadel_tavern"); m.addProperty("toGate", "door")
    m.add("carried", ZoneSpec.carriedJson(carried))
    s.link.send(m)
    val inside = s.open()
    s.say("opened", inside.zone)
    val e = s.expect()
    s.say("expecting", inside.zone, ann, e.arrival)
    assigned(ann)
    s.say("arrived", inside.zone, ann, e.arrival)
    // Out to a bout, as the tavern's server says ("arena-gone", what she carries with it)
    val gone = ZoneSpec.about("arena-gone", inside.zone, ann, e.arrival)
    gone.add("carried", ZoneSpec.carriedJson(carried))
    gone.addProperty("role", 0)
    assertEquals(ann, zones.wentToArena(director.registeredServers.head, gone))
    def backWord: Boolean = sent(ann).exists {
      case g: GameEventPacket => g.getEventType == GameEvent.CROSSING && g.getRank == CrossingWord.FROM_THE_ARENA; case _ => false }
    // A minute short of the quarter hour: away still, a few of the director's looks on
    skew.set(com.gridgame.common.model.Arena.MostAwayMs - 60000L)
    Thread.sleep(700)
    assertFalse("away still", backWord)
    s.nothing("expect", 100)
    // Past it: back into the tavern, carrying what she had
    skew.set(com.gridgame.common.model.Arena.MostAwayMs + 1000L)
    waitUntil("her word that she is back")(backWord)
    val again = if (s.has("open", 500)) { val sp = s.open(); s.say("opened", sp.zone); sp.zone } else inside.zone
    val back = s.expect()
    assertEquals(ann, back.playerId)
    assertEquals(again, back.zone)
    assertEquals("carrying what she carried", carried, ZoneSpec.carriedFrom(back.carried))
    assertEquals(Some("citadel_tavern"), zones.zoneNameOf(ann))
    assertTrue("never out of the world", host.left.isEmpty)
  }

  @Test def aBuildingsInsideOpensBesideTheCopyOfTheTownItIsEnteredFrom(): Unit = {
    // Two copies of the hub on two servers, each with its one zone's room taken by its copy; the tavern
    // seating one, so one in it is past nine tenths of its seats: no copy of a building is kept ahead
    val port = startDirector(seats = z => if (z == "citadel_tavern") 1 else hubSeats(1)(z))
    val a = registered(port, zoneRoom = 1)
    val b = registered(port, zoneRoom = 1)
    val ann = enter("ann")
    val one = a.open()
    a.say("opened", one.zone)
    val annIn = a.expect()
    val two = b.open()
    assertEquals(2, two.copy)
    b.say("opened", two.zone)
    val bob = enter("bob")
    val bobIn = b.expect()
    assertEquals(two.zone, bobIn.zone)
    // Bob through the tavern's door in copy two: the tavern opened on copy two's server, not on the server
    // of the busier copy one
    cross(b, two.zone, bob, bobIn.arrival, "tavern", "citadel_tavern", "door")
    val bobs = b.open()
    assertEquals("citadel_tavern", bobs.name)
    a.nothing("open")
    b.say("opened", bobs.zone)
    assertEquals(bob, b.expect().playerId)
    // Ann through it in copy one: a copy of the tavern of its own on copy one's server, though Bob's has seats
    cross(a, one.zone, ann, annIn.arrival, "tavern", "citadel_tavern", "door")
    val anns = a.open()
    assertEquals("citadel_tavern", anns.name)
    assertEquals("the tavern's second copy", 2, anns.copy)
    b.nothing("open")
    a.say("opened", anns.zone)
    assertEquals(ann, a.expect().playerId)
    assertEquals(2, zones.copiesOf("citadel_tavern"))
  }

  @Test def anAdventureIsAPartysCopyNeverAStrangersOpenedBesideTheZoneItIsEnteredFromTakingNoneOfItsRoom(): Unit = {
    // design/mmo.md, *Adventures*: the hall beneath the Kingsblade is a zone of its own, gone into by a door at the
    // wonder, a copy a party; Ann and Bob are a party (Parties: the parties' keeper says so), Cat is nobody's
    val port = startDirector(lingerMs = 600000L)
    val s = registered(port, zoneRoom = 1)
    val (ann, hub, a1) = inTheHub(s, "ann")
    val (bob, _, b1) = inTheHub(s, "bob", open = false)
    val (cat, _, c1) = inTheHub(s, "cat", open = false)
    zones.fellowsOf = id => if (id == ann) Seq(bob) else if (id == bob) Seq(ann) else Nil
    // A server with room for a zone comes: no copy of the hall goes on it, the hub's own server playing them all
    val other = registered(port, zoneRoom = 1)
    val hall = WorldRegistry.mmoAdventure("citadel", "kingsblade")
    // Ann down: a copy of the hall opened on the hub's server, for all its room is the hub's, seating a party
    cross(s, hub.zone, ann, a1.arrival, "kingsblade", hall, "door")
    val hers = s.open()
    assertEquals(hall, hers.name)
    assertEquals(WorldRegistry.mmoZoneFile(hall), hers.map)
    assertEquals("a party's seats", ZoneDirector.AdventureSeats, hers.seats)
    other.nothing("open")
    s.say("opened", hers.zone)
    val ae = s.expect()
    assertEquals((hers.zone, "door"), (ae.zone, ae.at))
    s.say("expecting", hers.zone, ann, ae.arrival)
    assigned(ann)
    s.say("arrived", hers.zone, ann, ae.arrival)
    // Cat down, a stranger: a copy of her own, though Ann's has seats
    cross(s, hub.zone, cat, c1.arrival, "kingsblade", hall, "door")
    val cats = s.open()
    assertEquals(hall, cats.name)
    assertEquals("the hall's second copy", 2, cats.copy)
    other.nothing("open")
    s.say("opened", cats.zone)
    val ce = s.expect()
    assertEquals(cats.zone, ce.zone)
    s.say("expecting", cats.zone, cat, ce.arrival)
    assigned(cat)
    s.say("arrived", cats.zone, cat, ce.arrival)
    // Bob down, Ann's fellow: into Ann's
    cross(s, hub.zone, bob, b1.arrival, "kingsblade", hall, "door")
    val be = s.expect()
    assertEquals("with his party", hers.zone, be.zone)
    s.nothing("open")
    s.say("expecting", hers.zone, bob, be.arrival)
    assigned(bob)
    s.say("arrived", hers.zone, bob, be.arrival)
    assertEquals(2, zones.copiesOf(hall))
    // Cat back up: her copy left lingering with nobody in it; Dan, a stranger, down into it, not a third
    cross(s, cats.zone, cat, ce.arrival, "door", "citadel", "kingsblade")
    val up = s.expect()
    assertEquals("back up at the wonder's door", (hub.zone, "kingsblade"), (up.zone, up.at))
    s.say("expecting", hub.zone, cat, up.arrival)
    assigned(cat)
    s.say("arrived", hub.zone, cat, up.arrival)
    val (dan, _, d1) = inTheHub(s, "dan", open = false)
    cross(s, hub.zone, dan, d1.arrival, "kingsblade", hall, "door")
    val de = s.expect()
    assertEquals("the empty copy, its waves begun again for him", cats.zone, de.zone)
    s.nothing("open")
    assertEquals(2, zones.copiesOf(hall))
    assertTrue("never out of the world", host.left.isEmpty && host.failed.isEmpty)
  }

  @Test def twoCrossingIntoAZoneAsItOpensShareIt(): Unit = {
    val port = startDirector()
    val s = registered(port, zoneRoom = 2)
    val (ann, hub, a1) = inTheHub(s, "ann")
    val (bob, _, b1) = inTheHub(s, "bob", open = false)
    crossNorth(s, hub.zone, ann, a1.arrival)
    crossNorth(s, hub.zone, bob, b1.arrival)
    val wild = s.open()
    s.nothing("open", 300)
    s.say("opened", wild.zone)
    val both = Set(s.expect(), s.expect())
    assertEquals(Set(ann, bob), both.map(_.playerId))
    assertTrue("both in the one zone", both.forall(_.zone == wild.zone))
  }

  @Test def aCrossingIntoAZoneNoServerHasRoomForGoesToTheHubCarryingWhatTheyHadAndIsToldSo(): Unit = {
    val port = startDirector()
    // Room for one zone: the hub's
    val s = registered(port, zoneRoom = 1)
    val (ann, hub, first) = inTheHub(s, "ann")
    val (bob, _, _) = inTheHub(s, "bob", open = false)
    crossNorth(s, hub.zone, ann, first.arrival)
    s.nothing("open", 300)
    // Told by the central server, on her session, that she goes on to the hub instead...
    val told = mutable.Buffer[Packet]()
    waitUntil("told she goes to the hub") { told ++= sent(ann); told.nonEmpty }
    val word = told.collectFirst { case g: com.gridgame.common.protocol.GameEventPacket => g }.get
    assertEquals(com.gridgame.common.protocol.GameEvent.CROSSING, word.getEventType)
    assertEquals(com.gridgame.common.protocol.CrossingWord.TO_THE_HUB, word.getRank)
    assertEquals(WorldRegistry.MmoZones.indexOf(ZoneDirector.HubZone), word.getTeamId.toInt)
    // ...where she is expected at its spawn points, carrying what she had
    val e = s.expect()
    assertEquals(ann, e.playerId)
    assertEquals(hub.zone, e.zone)
    assertEquals(ZoneSpec.AtHub, e.at)
    assertEquals(carried, ZoneSpec.carriedFrom(e.carried))
    assertEquals(Some(ZoneDirector.HubZone), zones.zoneNameOf(ann))
    assertTrue(host.failed.isEmpty && host.left.isEmpty)
    assertTrue(zones.isInTheWorld(bob))
  }

  @Test def aCrossingAsTheZoneAcrossLosesItsServerGoesToItElsewhereOrToTheHubCarryingWhatTheyHad(): Unit = {
    val port = startDirector()
    val a = registered(port, zoneRoom = 1)
    val (ann, hub, first) = inTheHub(a, "ann")
    val (bob, _, _) = inTheHub(a, "bob", open = false)
    // The zone across opens on the other server, which goes away before it expects her
    val b = registered(port, zoneRoom = 1)
    crossNorth(a, hub.zone, ann, first.arrival)
    val wild = b.open()
    assertEquals("wildwood", wild.name)
    b.link.close()
    // No server has room for it now (the hub, with Bob in it, takes the other's one): on to the hub,
    // carrying what she had
    val e = a.expect()
    assertEquals(ann, e.playerId)
    assertEquals(hub.zone, e.zone)
    assertEquals(ZoneSpec.AtHub, e.at)
    assertEquals(carried, ZoneSpec.carriedFrom(e.carried))
    assertTrue("never out of the world", host.failed.isEmpty && host.left.isEmpty)

    // Bob the same way, with a server of room for the zone across registered: it opens there, and he
    // is expected at its gate
    val c = registered(port, zoneRoom = 1)
    crossNorth(a, hub.zone, bob, a.unreadArrivalOf(bob))
    val wild2 = c.open()
    assertEquals("wildwood", wild2.name)
    c.say("opened", wild2.zone)
    val e2 = c.expect()
    assertEquals(bob, e2.playerId)
    assertEquals("south", e2.at)
    assertEquals(carried, ZoneSpec.carriedFrom(e2.carried))
  }

  @Test def aKillByAShotLeftBehindIsTheirsWhereverTheyAreNow(): Unit = {
    val port = startDirector()
    val s = registered(port, zoneRoom = 2)
    val (ann, hub, first) = inTheHub(s, "ann")
    val (bob, _, _) = inTheHub(s, "bob", open = false)
    val victim = UUID.randomUUID()
    def credit(): Unit = {
      val m = ZoneSpec.about("credit", hub.zone, ann)
      m.addProperty("victim", victim.toString)
      m.addProperty("character", CharacterId.Vampire.id)
      s.link.send(m)
    }
    crossNorth(s, hub.zone, ann, first.arrival)
    val wild = s.open()
    // A kill while the zone across is still opening: in what she carries there
    credit()
    Thread.sleep(150)
    s.say("opened", wild.zone)
    val e = s.expect()
    assertEquals("one more kill carried", carried.kills + 1, ZoneSpec.carriedFrom(e.carried).kills)
    s.say("expecting", wild.zone, ann, e.arrival)
    assigned(ann)
    s.say("arrived", wild.zone, ann, e.arrival)
    // Another, once she is there: on to her zone's server, by her arrival there
    credit()
    val c = s.next("credit")
    assertEquals(wild.zone, ZoneSpec.zoneOf(c))
    assertEquals(ann, ZoneSpec.playerOf(c))
    assertEquals(e.arrival, ZoneSpec.arrivalOf(c))
    assertEquals(victim.toString, c.get("victim").getAsString)
    assertEquals(CharacterId.Vampire.id, c.get("character").getAsByte)
    // A kill by someone no longer in the world: nobody's
    zones.leave(ann)
    credit()
    s.nothing("credit", 300)
    assertTrue(zones.isInTheWorld(bob))
  }

  @Test def oneInTheWorldHasEachTravellerAndEveryZoneServerIsToldWhoHasWhom(): Unit = {
    val port = startDirector()
    val s = registered(port, zoneRoom = 2)
    def outOf(m: JsonObject): Map[String, String] =
      m.getAsJsonObject("out").entrySet().asScala.map(e => e.getKey -> e.getValue.getAsString).toMap
    def escort(zone: UUID, pid: UUID, npc: String, taken: Boolean): Unit = {
      val m = ZoneSpec.about("escort", zone, pid)
      m.addProperty("npc", npc)
      m.addProperty("taken", taken)
      s.link.send(m)
    }
    assertEquals("registered: nobody out", Map.empty, outOf(s.next("travellers")))
    val (ann, hub, annIn) = inTheHub(s, "ann")
    val (bob, _, bobIn) = inTheHub(s, "bob", open = false)
    // Ann takes Nessa: every zone server told
    escort(hub.zone, ann, "nessa", taken = true)
    assertEquals(Map("nessa" -> ann.toString), outOf(s.next("travellers")))
    assertEquals(Some(ann), zones.travellerOutWith("nessa"))
    // Bob takes her too (in another copy, told a moment late): called off where he is, and she stays Ann's
    escort(hub.zone, bob, "nessa", taken = true)
    val off = s.next("untaken")
    assertEquals(hub.zone, ZoneSpec.zoneOf(off))
    assertEquals(bob, ZoneSpec.playerOf(off))
    assertEquals(bobIn.arrival, ZoneSpec.arrivalOf(off))
    assertEquals("nessa", off.get("npc").getAsString)
    assertEquals(Some(ann), zones.travellerOutWith("nessa"))
    // ...and his word that his is over changes nothing of hers
    escort(hub.zone, bob, "nessa", taken = false)
    s.nothing("travellers")
    assertEquals(Some(ann), zones.travellerOutWith("nessa"))
    // Brand is anyone's still
    escort(hub.zone, bob, "brand", taken = true)
    assertEquals(Map("nessa" -> ann.toString, "brand" -> bob.toString), outOf(s.next("travellers")))
    // Through a gate, she still has Nessa: nothing changes
    crossNorth(s, hub.zone, ann, annIn.arrival)
    s.nothing("travellers")
    assertEquals(Some(ann), zones.travellerOutWith("nessa"))
    // Her escort over: free, and told
    escort(hub.zone, ann, "nessa", taken = false)
    assertEquals(Map("brand" -> bob.toString), outOf(s.next("travellers")))
    assertEquals(None, zones.travellerOutWith("nessa"))
    // A server registering is told who has whom
    val t = registered(port, zoneRoom = 2)
    assertEquals(Map("brand" -> bob.toString), outOf(t.next("travellers")))
    // Bob going in again afresh carries nothing: Brand free, and every server told
    again(bob)
    assertEquals(Map.empty, outOf(s.next("travellers")))
    assertEquals(Map.empty, outOf(t.next("travellers")))
    // Ann takes Nessa again, then is out of the world: free
    escort(hub.zone, ann, "nessa", taken = true)
    assertEquals(Map("nessa" -> ann.toString), outOf(s.next("travellers")))
    zones.leave(ann)
    assertEquals(Map.empty, outOf(s.next("travellers")))
    // A take by someone not in the world is nobody's
    escort(hub.zone, ann, "nessa", taken = true)
    s.nothing("travellers")
    assertEquals(None, zones.travellerOutWith("nessa"))
  }

  @Test def aFullHubRefusesGoingInButNotSomeoneInTheWorldAlready(): Unit = {
    // Room for the one copy of the hub, and no server with room for another
    val port = startDirector(seats = _ => 1)
    val s = registered(port, zoneRoom = 1)
    assertEquals(0, zones.refusal(UUID.randomUUID()))
    val (ann, _, _) = inTheHub(s, "ann")
    assertEquals("every copy of the hub at its seats, and no room for another", LobbyFailure.HUB_FULL,
      zones.refusal(UUID.randomUUID()))
    assertEquals("going in again, she had a seat", 0, zones.refusal(ann))
  }

  @Test def everyZoneServerIsToldWhichWaysAreShutAsThatChanges(): Unit = {
    val port = startDirector(seats = _ => 1)
    val s = registered(port, zoneRoom = 1)
    def waysOf(m: JsonObject): Map[String, Byte] =
      m.getAsJsonObject("shut").entrySet().asScala.map(e => e.getKey -> e.getValue.getAsByte).toMap
    def ways(): Map[String, Byte] = waysOf(s.next("ways"))
    val noRoom = com.gridgame.common.protocol.CrossingWord.NO_ROOM
    // Registered: nothing shut yet, a zone of any name could be opened there
    assertEquals(Map.empty, ways())
    val (ann, _, _) = inTheHub(s, "ann")
    // The hub at its seat with no server for another copy, and every other zone with no server to open it on
    val shut = ways()
    assertEquals(com.gridgame.common.protocol.CrossingWord.FULL, shut(ZoneDirector.HubZone))
    for (z <- WorldRegistry.MmoZones if z != ZoneDirector.HubZone) assertEquals(z, noRoom, shut(z))
    // A building's door is never shut: its inside is opened beside the town it is entered from, whatever
    // the server's room (design/mmo.md, *Buildings*)
    for (z <- WorldRegistry.MmoInteriors) assertFalse(z, shut.contains(z))
    // A server with room registers: a second copy of the full hub is opened there at once, ahead of need,
    // so the way into the hub is open, and its room is taken: every other zone still has none. Both told
    val more = registered(port, zoneRoom = 1)
    assertEquals(2, more.open().copy)
    val others = WorldRegistry.MmoZones.filter(_ != ZoneDirector.HubZone).map(_ -> noRoom).toMap
    assertEquals(others, ways())
    assertEquals(others, waysOf(more.next("ways")))
    // She leaves: neither copy is anyone's, both close, and nothing is shut
    zones.leave(ann)
    assertEquals(Map.empty, ways())
  }

  @Test def anEmptyZoneLingersAndTheLastToCloseLetsTheWorldsLobbyGo(): Unit = {
    val port = startDirector(lingerMs = 500L)
    val s = registered(port, zoneRoom = 2)
    val (ann, hub, first) = inTheHub(s, "ann")
    crossNorth(s, hub.zone, ann, first.arrival)
    val wild = s.open()
    s.say("opened", wild.zone)
    val e = s.expect()
    // The hub, left, lingers; she comes back through the gate within it, into it as it was
    s.nothing("close", 300)
    val m = ZoneSpec.about("crossing", wild.zone, ann, e.arrival)
    m.addProperty("gate", "south"); m.addProperty("to", ZoneDirector.HubZone); m.addProperty("toGate", "north")
    m.add("carried", ZoneSpec.carriedJson(carried))
    s.say("expecting", wild.zone, ann, e.arrival)
    assigned(ann)
    s.say("arrived", wild.zone, ann, e.arrival)
    s.link.send(m)
    val back = s.expect()
    assertEquals("the hub, still open", hub.zone, back.zone)
    assertEquals("north", back.at)
    s.nothing("open", 200)
    assertEquals(0, host.allClosed.get())
    // Out of the world: both close, a linger on, and the world's lobby may go
    zones.leave(ann)
    val closed = Set(ZoneSpec.zoneOf(s.next("close", 3000)), ZoneSpec.zoneOf(s.next("close", 3000)))
    assertEquals(Set(hub.zone, wild.zone), closed)
    waitUntil("the world's lobby let go")(host.allClosed.get() == 1)
  }

  // ── A zone server draining (design/mmo.md, *A zone server drained*) ─────────

  /** `s` says it is draining (its pod deleted), as MatchServer.drain does. */
  private def drains(s: Scripted): Unit = s.link.send(ControlLink.message("draining"))

  /** `s` says it moved `id` (by `arrival`) out of `zone`, standing on (x, y), carrying `what`. */
  private def moving(s: Scripted, zone: UUID, id: UUID, arrival: Long, x: Int, y: Int, what: Carried = carried): Unit = {
    val m = ZoneSpec.about("moving", zone, id, arrival)
    m.addProperty("x", x)
    m.addProperty("y", y)
    m.add("carried", ZoneSpec.carriedJson(what))
    s.link.send(m)
  }

  @Test def aDrainingServersZoneIsMovedToACopyElsewhereEveryoneInItCarryingWhatTheyHadWhereTheyStood(): Unit = {
    // A linger: the zone left behind closes at once all the same, its copy being the zone now
    val port = startDirector(lingerMs = 60000L)
    val a = registered(port, zoneRoom = 1)
    val (ann, hub, annIn) = inTheHub(a, "ann")
    val (bob, _, bobIn) = inTheHub(a, "bob", open = false)
    val b = registered(port, zoneRoom = 1)
    drains(a)
    // The hub opened again on the server with room; nothing moved until that copy is open
    val copy = b.open()
    assertEquals(ZoneDirector.HubZone, copy.name)
    assertNotEquals(hub.zone, copy.zone)
    assertEquals(world.id, copy.lobbyId)
    a.nothing("move", 300)
    // Carol, going in meanwhile, is for the copy, never the zone being moved
    val carol = enter("carol")
    b.say("opened", copy.zone)
    assertEquals("the draining server told to send everyone to the copy", hub.zone, ZoneSpec.zoneOf(a.next("move")))
    val carolIn = b.expect()
    assertEquals(carol, carolIn.playerId)
    assertEquals(ZoneSpec.AtHub, carolIn.at)
    a.nothing("expect", 200)

    // Each moved out: a new arrival in the copy, on the cell they stood on, with what they carried
    moving(a, hub.zone, ann, annIn.arrival, 140, 152)
    val e = b.expect()
    assertEquals(ann, e.playerId)
    assertEquals(copy.zone, e.zone)
    assertEquals(ZoneSpec.atCell(140, 152), e.at)
    assertEquals((140, 152), ZoneSpec.cellOf(e.at))
    assertTrue("a new arrival", e.arrival > annIn.arrival)
    assertFalse("a new ticket", java.util.Arrays.equals(annIn.ticket, e.ticket))
    assertEquals("carrying what she carried", carried, ZoneSpec.carriedFrom(e.carried))
    assertEquals(CharacterId.Wizard.id, e.characterId)
    b.say("expecting", copy.zone, ann, e.arrival)
    assertEquals("sent to the copy's server", b.port, assigned(ann)._1.port)
    // Bob still in the zone left: it stays
    a.nothing("close", 300)
    moving(a, hub.zone, bob, bobIn.arrival, 150, 150, carried.copy(health = 12, kills = 0, deaths = 4))
    val f = b.expect()
    assertEquals(bob, f.playerId)
    assertEquals(12, ZoneSpec.carriedFrom(f.carried).health)
    // Nobody left in it: closed at once, not a linger on
    assertEquals(hub.zone, ZoneSpec.zoneOf(a.next("close", 1000)))
    assertEquals(Some(copy.zone), zones.zoneOf(ann))
    assertEquals(Some(copy.zone), zones.zoneOf(bob))
    assertEquals(2L, zones.moves)
    assertEquals("a move is no crossing", 0L, zones.crossings)
    assertTrue("never out of the world", host.left.isEmpty && host.failed.isEmpty)
    // A word about an arrival before, from the server that drained, changes nothing
    a.say("left", hub.zone, ann, annIn.arrival)
    Thread.sleep(100)
    assertTrue(host.left.isEmpty)
    assertEquals(1, zones.zonesOpen)
  }

  @Test def aDrainingServersZoneWaitsForAServerWithRoomToBeMovedTo(): Unit = {
    val port = startDirector()
    val a = registered(port, zoneRoom = 1)
    val (ann, hub, annIn) = inTheHub(a, "ann")
    drains(a)
    // Nowhere to move it: it stays where it is, played on, and no gate leads into it meanwhile
    a.nothing("move", 400)
    a.nothing("close", 1)
    assertEquals(Some(hub.zone), zones.zoneOf(ann))
    var ways = a.next("ways")
    while (a.has("ways", 300)) ways = a.next("ways")
    assertEquals("no way into a zone being moved that has nowhere to go",
      com.gridgame.common.protocol.CrossingWord.NO_ROOM, ways.getAsJsonObject("shut").get(ZoneDirector.HubZone).getAsByte)
    // A server with room registers (the autoscaler's next): the copy opens there, then the move
    val b = registered(port, zoneRoom = 1)
    val copy = b.open(3000)
    assertEquals(ZoneDirector.HubZone, copy.name)
    b.say("opened", copy.zone)
    assertEquals(hub.zone, ZoneSpec.zoneOf(a.next("move")))
    moving(a, hub.zone, ann, annIn.arrival, 140, 152)
    assertEquals(ann, b.expect().playerId)
    assertEquals(hub.zone, ZoneSpec.zoneOf(a.next("close", 1000)))
    assertTrue(host.left.isEmpty && host.failed.isEmpty)
  }

  @Test def aCopyNobodyIsMovedToClosesAsAnEmptyZoneDoes(): Unit = {
    val port = startDirector()
    val a = registered(port, zoneRoom = 1)
    val (ann, hub, _) = inTheHub(a, "ann")
    val b = registered(port, zoneRoom = 1)
    drains(a)
    val copy = b.open()
    // She leaves the world before the copy is open: the zone she left closes, and the copy, with nobody
    // to come to it, closes as any empty zone does (no linger in this test), its server's room free again
    zones.leave(ann)
    assertEquals(hub.zone, ZoneSpec.zoneOf(a.next("close", 1000)))
    assertEquals(copy.zone, ZoneSpec.zoneOf(b.next("close", 1000)))
    a.nothing("move", 200)
    assertEquals(0, zones.zonesOpen)
  }

  // ── Copies of a zone (design/mmo.md, *Copies of a zone*) ────────────────────

  /** Every zone seats what it does but the hub, which seats `hub`. */
  private def hubSeats(hub: Int): String => Int = z => if (z == ZoneDirector.HubZone) hub else ZoneDirector.seatsOf(z)

  /** `n` new players gone into the world, `prefix`1 to `prefix`n: placed in a copy of the hub, not yet told
    * where to go. */
  private def enterMany(prefix: String, n: Int): Seq[UUID] = (1 to n).map(i => enter(s"$prefix$i"))

  /** The next `n` "expect"s `s` was sent, by player. */
  private def expects(s: Scripted, n: Int): Map[UUID, ZoneArrival] = (1 to n).map { _ => val e = s.expect(); e.playerId -> e }.toMap

  /** `s` says `id` (by `arrival`) went out of `zone` through its gate `gate`, into `to` by its `toGate`. */
  private def cross(s: Scripted, zone: UUID, id: UUID, arrival: Long, gate: String, to: String, toGate: String): Unit = {
    val m = ZoneSpec.about("crossing", zone, id, arrival)
    m.addProperty("gate", gate)
    m.addProperty("to", to)
    m.addProperty("toGate", toGate)
    m.add("carried", ZoneSpec.carriedJson(carried))
    s.link.send(m)
  }

  @Test def copyTwoOfAZoneOpensOnAnotherServerAsCopyOnePassesNineTenthsOfItsSeats(): Unit = {
    val port = startDirector(seats = hubSeats(20))
    val a = registered(port, zoneRoom = 1)
    val b = registered(port, zoneRoom = 1)
    val first = enterMany("p", 18)
    val one = a.open()
    assertEquals(1, one.copy)
    a.say("opened", one.zone)
    // Eighteen of twenty is nine tenths, not past it: one copy
    b.nothing("open", 300)
    assertTrue(first.forall(id => zones.zoneOf(id).contains(one.zone)))
    assertEquals(1, zones.copiesOf(ZoneDirector.HubZone))
    // The nineteenth passes it: copy two opened on the server with room, nobody in it yet
    val p19 = enter("p19")
    assertEquals(Some(one.zone), zones.zoneOf(p19))
    val two = b.open()
    assertEquals(ZoneDirector.HubZone, two.name)
    assertEquals(WorldRegistry.mmoZoneFile(ZoneDirector.HubZone), two.map)
    assertEquals("copy two", 2, two.copy)
    assertEquals("seats of its own", 20, two.seats)
    assertEquals(world.id, two.lobbyId)
    assertEquals(2, zones.copiesOf(ZoneDirector.HubZone))
    b.say("opened", two.zone)
    b.nothing("expect", 200)
    // Copy one fills to its seats before anyone is sent to copy two
    val p20 = enter("p20")
    assertEquals("the fullest with a seat", Some(one.zone), zones.zoneOf(p20))
    val p21 = enter("p21")
    assertEquals("copy one at its seats: to copy two", Some(two.zone), zones.zoneOf(p21))
    assertEquals(p21, b.expect().playerId)
    assertEquals(20, expects(a, 20).size)
    assertTrue("nobody refused", host.failed.isEmpty)
    assertEquals(0, zones.refusal(UUID.randomUUID()))
    assertEquals(21, zones.membersOf(ZoneDirector.HubZone))
  }

  @Test def aGateAndGoingInPickTheFullestCopyWithASeatSoCopiesFillOneAtATime(): Unit = {
    val port = startDirector(seats = hubSeats(20))
    val a = registered(port, zoneRoom = 1)
    val b = registered(port, zoneRoom = 1)
    val c = registered(port, zoneRoom = 1)
    // Copy one (a) at its seats, copy two (b) with three
    val ones = enterMany("p", 20)
    val one = a.open(); a.say("opened", one.zone)
    val two = b.open(); b.say("opened", two.zone)
    val inOne = expects(a, 20)
    enterMany("q", 3)
    assertEquals(3, expects(b, 3).size)
    // One of copy one's through its north gate: the Wildwood opened (on c) for her
    val ann = ones.head
    cross(a, one.zone, ann, inOne(ann).arrival, "north", "wildwood", "south")
    val wild = c.open()
    assertEquals("wildwood", wild.name)
    c.say("opened", wild.zone)
    val inWild = c.expect()
    // Five more leave copy one: fourteen in it, three in copy two
    ones.slice(1, 6).foreach(zones.leave)
    // Back through the gate: into the fullest copy with a seat, copy one, by its north gate
    cross(c, wild.zone, ann, inWild.arrival, "south", ZoneDirector.HubZone, "north")
    val back = a.expect()
    assertEquals(ann, back.playerId)
    assertEquals(one.zone, back.zone)
    assertEquals("north", back.at)
    assertEquals(Some(one.zone), zones.zoneOf(ann))
    b.nothing("expect", 200)
    // Going in the same: five more fill copy one, and the next goes to copy two
    val more = enterMany("r", 5)
    assertTrue(more.forall(id => zones.zoneOf(id).contains(one.zone)))
    val last = enter("s")
    assertEquals(Some(two.zone), zones.zoneOf(last))
  }

  @Test def goingIntoAZoneOpenTwiceGoesToTheCopyOnesPartyIsInWhileItHasASeat(): Unit = {
    // design/mmo.md, *Parties*: whoever goes into a zone open more than once goes to the copy most of their party is
    // in, if it has a seat, before the fullest
    val port = startDirector(seats = hubSeats(20))
    val a = registered(port, zoneRoom = 1)
    val b = registered(port, zoneRoom = 1)
    val ones = enterMany("p", 20)
    val one = a.open(); a.say("opened", one.zone)
    val two = b.open(); b.say("opened", two.zone)
    expects(a, 20)
    val twos = enterMany("q", 3)
    expects(b, 3)
    // Copy one fifteen strong, copy two three
    ones.take(5).foreach(zones.leave)
    // Ann's party: two in copy two and one in copy one; she goes to copy two, the emptier
    val ann = UUID.randomUUID()
    val party = Seq(twos(0), twos(1), ones(10))
    zones.fellowsOf = id => if (id == ann) party else Nil
    val annIn = { host.players.put(ann, new Player(ann, "ann", new Position(0, 0), 0, 100)); val ch = new ServerTestKit.PeerChannel()
      host.players.get(ann).setTcpChannel(ch); host.channels.put(ann, ch); again(ann); zones.zoneOf(ann) }
    assertEquals("with most of her party", Some(two.zone), annIn)
    // Dan, nobody's fellow: the fullest copy with a seat, as ever
    assertEquals(Some(one.zone), zones.zoneOf(enter("dan")))
    // A party all in a copy with no seat left goes to the fullest that has one
    val more = enterMany("r", 4)
    assertTrue("copy one full again", more.forall(id => zones.zoneOf(id).contains(one.zone)))
    val eve = UUID.randomUUID()
    zones.fellowsOf = id => if (id == eve) ones.drop(5).take(3) else Nil
    host.players.put(eve, new Player(eve, "eve", new Position(0, 0), 0, 100))
    val ch = new ServerTestKit.PeerChannel(); host.players.get(eve).setTcpChannel(ch); host.channels.put(eve, ch)
    again(eve)
    assertEquals("no seat beside them: the copy with one", Some(two.zone), zones.zoneOf(eve))
  }

  @Test def anEmptyCopyClosesALingerAfterButNeverWhileItIsTheOneKeptAhead(): Unit = {
    val port = startDirector(lingerMs = 500L, seats = hubSeats(20))
    val a = registered(port, zoneRoom = 1)
    val b = registered(port, zoneRoom = 1)
    val ones = enterMany("p", 19)
    val one = a.open(); a.say("opened", one.zone)
    val two = b.open(); b.say("opened", two.zone)
    // Nobody in copy two, and copy one past nine tenths: it stays, well past its linger
    b.nothing("close", 1500)
    assertEquals(2, zones.copiesOf(ZoneDirector.HubZone))
    // Two leave copy one (seventeen: no longer past): copy two isn't wanted ahead, and closes a linger on
    zones.leave(ones(0))
    zones.leave(ones(1))
    b.nothing("close", 300)
    assertEquals(two.zone, ZoneSpec.zoneOf(b.next("close", 2000)))
    assertEquals(1, zones.copiesOf(ZoneDirector.HubZone))

    // Past nine tenths again: another copy two, and two players in it once copy one is at its seats
    enterMany("q", 2)
    val again = b.open()
    assertEquals(2, again.copy)
    assertNotEquals(two.zone, again.zone)
    b.say("opened", again.zone)
    enter("r")
    val inTwo = enterMany("s", 2)
    assertTrue(inTwo.forall(id => zones.zoneOf(id).contains(again.zone)))
    // Three leave copy one, and the two leave copy two: empty, not wanted ahead, it closes a linger on
    ones.slice(2, 5).foreach(zones.leave)
    inTwo.foreach(zones.leave)
    b.nothing("close", 300)
    assertEquals(again.zone, ZoneSpec.zoneOf(b.next("close", 2000)))
    a.nothing("close", 200)
    assertEquals(1, zones.zonesOpen)
  }

  @Test def goingInToAFullHubOpensACopyOfItAndOnlyNoRoomForOneRefusesAtTheDoor(): Unit = {
    val port = startDirector(seats = hubSeats(1))
    val a = registered(port, zoneRoom = 1)
    val (ann, _, _) = inTheHub(a, "ann")
    // At its seats, and no server with room for another copy: the door refuses
    assertEquals(LobbyFailure.HUB_FULL, zones.refusal(UUID.randomUUID()))
    // A server with room registers: a second copy of the hub opened there at once, and the door opens
    val b = registered(port, zoneRoom = 1)
    val two = b.open()
    assertEquals(ZoneDirector.HubZone, two.name)
    assertEquals(2, two.copy)
    assertEquals(0, zones.refusal(UUID.randomUUID()))
    b.say("opened", two.zone)
    val bob = enter("bob")
    val e = b.expect()
    assertEquals(bob, e.playerId)
    assertEquals(two.zone, e.zone)
    assertEquals(ZoneSpec.AtHub, e.at)
    b.say("expecting", two.zone, bob, e.arrival)
    assertEquals("sent to copy two's server", b.port, assigned(bob)._1.port)
    // Both copies full and no room for a third: refused again, but not someone in the world already
    assertEquals(LobbyFailure.HUB_FULL, zones.refusal(UUID.randomUUID()))
    assertEquals(0, zones.refusal(ann))
    assertTrue(host.failed.isEmpty)
  }

  @Test def backInAfterTheirServerWentAwayPlayersGoToTheFullestCopyWithASeat(): Unit = {
    val port = startDirector(seats = hubSeats(4))
    val a = registered(port, zoneRoom = 1)
    val b = registered(port, zoneRoom = 1)
    val c = registered(port, zoneRoom = 1)
    // Copies one (a) and two (b) filled, each the next one opened ahead; two in copy three (c), told where to go
    val ones = enterMany("p", 4)
    val one = a.open(); a.say("opened", one.zone)
    val two = b.open(); b.say("opened", two.zone)
    val twos = enterMany("q", 4)
    val three = c.open(); c.say("opened", three.zone)
    assertEquals(3, three.copy)
    val threes = enterMany("r", 2)
    expects(c, 2).values.foreach { e => c.say("expecting", three.zone, e.playerId, e.arrival); assigned(e.playerId) }
    // One leaves copy one (three in it), three leave copy two (one in it)
    zones.leave(ones.head)
    twos.take(3).foreach(zones.leave)
    // Copy three's server goes away: its two are out of the world, and their clients ask to go in again
    c.link.close()
    assertEquals(threes.toSet, (1 to 2).map(_ => host.left.poll(5, TimeUnit.SECONDS)).toSet)
    threes.foreach(again)
    // The first to the fullest copy with a seat, copy one, which that fills; the second to copy two
    assertEquals(Some(one.zone), zones.zoneOf(threes(0)))
    assertEquals(Some(two.zone), zones.zoneOf(threes(1)))
    assertTrue("nobody refused", host.failed.isEmpty)
  }

  @Test def aDrainingServersCopyIsMovedIntoTheFullestOtherCopyWithRoomForEveryoneInIt(): Unit = {
    val port = startDirector(seats = hubSeats(20))
    val a = registered(port, zoneRoom = 1)
    val b = registered(port, zoneRoom = 1)
    val c = registered(port, zoneRoom = 1)
    // Copy one (a) at its seats then five gone from it; copy two (b) with three
    val ones = enterMany("p", 20)
    val one = a.open(); a.say("opened", one.zone)
    val two = b.open(); b.say("opened", two.zone)
    expects(a, 20)
    val twos = enterMany("q", 3)
    val inTwo = expects(b, 3)
    ones.take(5).foreach(zones.leave)
    // Copy two's server drains: copy one has room for all three, so they go there, and nothing is opened
    drains(b)
    assertEquals("told at once: copy one is open", two.zone, ZoneSpec.zoneOf(b.next("move")))
    c.nothing("open", 300)
    // Their seats there are theirs: of five going in before they come, two have the last seats of copy
    // one, and three a copy opened for them (on c)
    val meanwhile = enterMany("r", 5)
    assertEquals(2, meanwhile.count(id => zones.zoneOf(id).contains(one.zone)))
    val three = c.open()
    assertTrue(meanwhile.drop(2).forall(id => zones.zoneOf(id).contains(three.zone)))
    // Each a new arrival in copy one, on the cell they stood on, carrying what they carried
    twos.zipWithIndex.foreach { case (id, i) => moving(b, two.zone, id, inTwo(id).arrival, 140 + i, 152) }
    val moved = expects(a, 5).filter { case (id, _) => twos.contains(id) }
    assertEquals(twos.toSet, moved.keySet)
    twos.zipWithIndex.foreach { case (id, i) =>
      assertEquals(one.zone, moved(id).zone)
      assertEquals(ZoneSpec.atCell(140 + i, 152), moved(id).at)
      assertEquals(carried, ZoneSpec.carriedFrom(moved(id).carried))
    }
    // Copy two, left empty, closes at once; copy one at its seats
    assertEquals(two.zone, ZoneSpec.zoneOf(b.next("close", 1000)))
    assertEquals(2, zones.copiesOf(ZoneDirector.HubZone))
    assertEquals(20 + 3, zones.membersOf(ZoneDirector.HubZone))
    assertEquals(3L, zones.moves)
    assertTrue(host.left.isEmpty && host.failed.isEmpty)
  }

  @Test def aDrainingServersCopyIsMovedToACopyOpenedForItWhenNoOtherHasRoomForEveryoneInIt(): Unit = {
    val port = startDirector(seats = hubSeats(20))
    val a = registered(port, zoneRoom = 1)
    val b = registered(port, zoneRoom = 1)
    val c = registered(port, zoneRoom = 1)
    // Copy one (a) at its seats then one gone from it; copy two (b) with three
    val ones = enterMany("p", 20)
    val one = a.open(); a.say("opened", one.zone)
    val two = b.open(); b.say("opened", two.zone)
    val twos = enterMany("q", 3)
    val inTwo = expects(b, 3)
    zones.leave(ones.head)
    // Copy two's server drains: copy one has a seat, but not three, so a copy is opened for them (on c),
    // and they are moved only once it is open
    drains(b)
    val three = c.open()
    assertEquals(ZoneDirector.HubZone, three.name)
    assertEquals("numbered the first none of the zone's others has", 3, three.copy)
    b.nothing("move", 300)
    // Going in meanwhile: copy one's last seat first, then the copy opened for them
    val dan = enter("dan")
    assertEquals(Some(one.zone), zones.zoneOf(dan))
    val eve = enter("eve")
    assertEquals(Some(three.zone), zones.zoneOf(eve))
    c.say("opened", three.zone)
    assertEquals(two.zone, ZoneSpec.zoneOf(b.next("move")))
    assertEquals(eve, c.expect().playerId)
    twos.foreach(id => moving(b, two.zone, id, inTwo(id).arrival, 150, 150))
    assertEquals(twos.toSet, expects(c, 3).keySet)
    assertEquals(two.zone, ZoneSpec.zoneOf(b.next("close", 1000)))
    assertTrue(twos.forall(id => zones.zoneOf(id).contains(three.zone)))
    assertEquals(2, zones.copiesOf(ZoneDirector.HubZone))
  }

  @Test def aDrainingServersEmptyZoneClosesAndOneNotYetOpenOpensElsewhere(): Unit = {
    val port = startDirector(lingerMs = 60000L)
    val a = registered(port, zoneRoom = 2)
    val (ann, hub, _) = inTheHub(a, "ann")
    zones.leave(ann)
    a.nothing("close", 200)
    // Lingering with nobody in it: nothing to move, it closes as its server drains
    drains(a)
    assertEquals(hub.zone, ZoneSpec.zoneOf(a.next("close", 1000)))
    a.nothing("open", 200)

    // A zone asked of a server that drains before it is open: whoever waits for it goes to another's
    val c = registered(port, zoneRoom = 1)
    val dan = enter("dan")
    val asked = c.open()
    val d = registered(port, zoneRoom = 1)
    drains(c)
    assertEquals(asked.zone, ZoneSpec.zoneOf(c.next("close", 1000)))
    val there = d.open()
    assertEquals(ZoneDirector.HubZone, there.name)
    d.say("opened", there.zone)
    val e = d.expect()
    assertEquals(dan, e.playerId)
    assertEquals(ZoneSpec.AtHub, e.at)
    c.nothing("expect", 200)
  }
}
