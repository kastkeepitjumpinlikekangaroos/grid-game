package com.gridgame.server.cluster

import com.gridgame.common.WorldRegistry
import com.gridgame.common.model.{CharacterId, ItemType, Player, Position}
import com.gridgame.common.protocol.{LobbyFailure, MatchAssignPacket, MatchAssignPart, Packet}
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
  private def startDirector(waitMs: Long = 30000L, lingerMs: Long = 0L, seats: String => Int = ZoneDirector.seatsOf): Int = {
    val dir = Files.createTempDirectory("zone-director-test")
    director = new MatchDirector(0, secret, TlsProvider.load(dir.resolve(TlsProvider.IdentityFileName)), host, waitMs = 30000L)
    zones = new ZoneDirector(() => director.registeredServers, host, waitMs, lingerMs, seats)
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

  @Test def everyZoneOfTheWorldHasSeatsOfItsOwnAndTheWorldTheirSum(): Unit = {
    // What a zone server was measured to hold of each (design/mmo.md, *A zone's seats*), read as a zone
    // is opened; the world's lobby seats them all
    assertEquals(WorldRegistry.MmoZones.toSet, ZoneDirector.Seats.keySet)
    for (z <- WorldRegistry.MmoZones) {
      assertEquals(z, ZoneDirector.Seats(z), ZoneDirector.seatsOf(z))
      assertTrue(s"$z seats a crowd's worth and less than a zone server held of it", ZoneDirector.seatsOf(z) >= 300 &&
        ZoneDirector.seatsOf(z) < 1000)
    }
    assertEquals("the hub is the Citadel's zone", WorldRegistry.MmoHubZone, ZoneDirector.HubZone)
    startDirector()
    assertEquals(WorldRegistry.MmoZones.map(ZoneDirector.seatsOf).sum, zones.worldSeats)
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
    items = Seq(ItemType.Gem.id, ItemType.Heart.id), slowedMs = 1200L, slowMultiplier = 0.5f, foughtAgoMs = 3500L)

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

  @Test def aFullHubRefusesGoingInButNotSomeoneInTheWorldAlready(): Unit = {
    val port = startDirector(seats = _ => 1)
    val s = registered(port, zoneRoom = 2)
    assertEquals(0, zones.refusal(UUID.randomUUID()))
    val (ann, _, _) = inTheHub(s, "ann")
    assertEquals("the hub at its seats", LobbyFailure.HUB_FULL, zones.refusal(UUID.randomUUID()))
    assertEquals("going in again, she had a seat", 0, zones.refusal(ann))
  }

  @Test def everyZoneServerIsToldWhichWaysAreShutAsThatChanges(): Unit = {
    val port = startDirector(seats = _ => 1)
    val s = registered(port, zoneRoom = 1)
    def ways(): Map[String, Byte] = {
      val m = s.next("ways")
      m.getAsJsonObject("shut").entrySet().asScala.map(e => e.getKey -> e.getValue.getAsByte).toMap
    }
    // Registered: nothing shut yet, a zone of any name could be opened there
    assertEquals(Map.empty, ways())
    val (ann, _, _) = inTheHub(s, "ann")
    // The hub at its seat, and every other zone with no server to open it on
    val shut = ways()
    assertEquals(com.gridgame.common.protocol.CrossingWord.FULL, shut(ZoneDirector.HubZone))
    for (z <- WorldRegistry.MmoZones if z != ZoneDirector.HubZone)
      assertEquals(z, com.gridgame.common.protocol.CrossingWord.NO_ROOM, shut(z))
    // A server with room registers: only the full hub is shut, and both servers are told
    val more = registered(port, zoneRoom = 1)
    assertEquals(Map(ZoneDirector.HubZone -> com.gridgame.common.protocol.CrossingWord.FULL), ways())
    val toMore = more.next("ways")
    assertEquals(1, toMore.getAsJsonObject("shut").size())
    // She leaves: nothing shut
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
