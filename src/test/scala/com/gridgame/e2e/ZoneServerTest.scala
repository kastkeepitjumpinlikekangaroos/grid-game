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
 * the zone's server alone drops, the same. A zone server drained: its zone moved to another, everyone in
 * it carrying what they had, standing where they stood. The last to leave closes the zone.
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

  /** The central server, with a control port its zone servers register on: an empty zone closing at
    * once unless a linger is asked for, every zone seating what it does unless told. */
  private def central(lingerMs: Long = 0L, seats: String => Int = com.gridgame.server.cluster.ZoneDirector.seatsOf): (Int, Int) = {
    val port = FreePort()
    server = new GameServer(port, zoneLingerMs = lingerMs, zoneSeats = seats)
    // (its control port a number nothing else holds at loopback, where its zone servers dial it: FreePort)
    director = server.enableMatchServers(FreePort(), secret)
    val serving = new Thread(() => server.start(), "GameServer")
    serving.setDaemon(true)
    serving.start()
    (port, director.boundPort)
  }

  /** A zone server: a match server with room for a zone and none for matches. */
  private def zoneServer(controlPort: Int): MatchServer = {
    val m = new MatchServer(MatchServer.Config(FreePort(), "127.0.0.1", controlPort, secret,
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
    // As the app does: a zone's map loaded ahead, near its gate, if it was
    c.setWorldFileListener { file =>
      val ahead = c.preloadedWorld(file)
      c.setWorld(if (ahead != null) ahead else WorldLoader.load("worlds/" + file))
    }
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

  /** Somewhere in the hub's zone that is not the hub: its wilderness, by the west gate. */
  private def outOfTheHub(gi: GameInstance): Position = {
    val g = gi.world.gate("west")
    new Position(g.arriveX, g.arriveY)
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
    assertEquals(1, gi.playerCount)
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
    E2EServer.putDown(gi, aliceId, outOfTheHub(gi))
    waitUntil("alice out of the hub")(!atTheHub(alice))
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
    E2EServer.putDown(gi, aliceId, outOfTheHub(gi))
    waitUntil("alice out of the hub")(alice.getLocalPosition == gi.registry.get(aliceId).getPosition)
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
    assertEquals(2, gi.playerCount)
    assertTrue("in the world's lobby", E2EServer.lobbyOf(server, aliceId).isMmo)
  }


  // ── Crossing (design/mmo.md, *Crossing*) ───────────────────────────────────

  private val Steps = Map("north" -> (0, -1), "south" -> (0, 1), "east" -> (1, 0), "west" -> (-1, 0))

  /** `c` (player `id`) put at `gi`'s gate `name`'s arrival point, and walked onto its pad, a step at a
    * time as a player walks: until its client hears the crossing begin, or a refusal, or has walked past. */
  private def walkThrough(c: GameClient, gi: GameInstance, id: UUID, name: String): Unit = {
    val g = gi.world.gate(name)
    val at = new Position(g.arriveX, g.arriveY)
    val notice = c.crossingNotice
    if (gi.registry.get(id).getPosition != at) {
      E2EServer.putDown(gi, id, at)
      waitUntil(s"put by the $name gate")(c.getLocalPosition == at)
    }
    var steps = 0
    val crossingBefore = c.zoneChange
    while ((c.zoneChange eq crossingBefore) && (c.crossingNotice eq notice) && steps < 12) {
      // A gate's way is the side it is on; a building's door, wherever its step is from here
      val (dx, dy) = Steps.getOrElse(name, {
        val here = c.getLocalPosition
        (Integer.signum(Math.max(g.padX, Math.min(g.padX + g.padWidth - 1, here.getX)) - here.getX),
          Integer.signum(Math.max(g.padY, Math.min(g.padY + g.padHeight - 1, here.getY)) - here.getY))
      })
      c.movePlayer(dx, dy)
      Thread.sleep(c.moveStepIntervalMs + 25L)
      steps += 1
    }
  }

  /** In the zone across, placed: the crossing over. */
  private def crossedInto(c: GameClient, zone: String): Boolean = {
    val z = c.zoneChange
    z != null && z.placedNs != 0L && z.zone == zone && inTheWorld(c) &&
      c.getWorld.regions.exists(_.name == com.gridgame.common.WorldRegistry.mmoZoneTitle(zone))
  }

  private def zoneOn(ms: MatchServer, name: String): GameInstance = E2EServer.zoneNamed(ms, name)

  @Test def aCrossingCarriesHealthEffectsInventoryCooldownsAndTheTallyToTheGatesPair(): Unit = {
    val (port, controlPort) = central()
    val hubServer = zoneServer(controlPort)
    val (alice, aliceId) = player(s"zs_h$run", port)
    val (bob, bobId) = player(s"zs_i$run", port)
    goIn(alice, CharacterId.Ranger.id)
    goIn(bob, CharacterId.Vampire.id)
    // The zone across opens on the server with room for it
    val acrossServer = zoneServer(controlPort)
    val hub = zoneOn(hubServer, "citadel")
    E2EServer.putDown(hub, bobId, openNear(hub.world, new Position(hub.world.gate("north").arriveX, hub.world.gate("north").arriveY), 3, 8))
    // What she has as she goes: 41 health (it was less: no fall her client takes for a fight, and the
    // regeneration of the walk at most), a slow, two items, her Q cast just now, three kills and two deaths
    E2EServer.setHealth(hub, aliceId, 20)
    Thread.sleep(com.gridgame.common.model.Crossing.FightMs + 200L)
    E2EServer.setHealth(hub, aliceId, 41)
    E2EServer.slow(hub, aliceId, 6000L, 0.6f)
    E2EServer.give(hub, aliceId, ItemType.Gem)
    E2EServer.give(hub, aliceId, ItemType.Heart)
    val q = CharacterDef.get(CharacterId.Ranger.id).qAbility
    assertTrue(E2EServer.castNow(hub, aliceId, AttackSlot.Q, q.cooldownMs))
    E2EServer.setTally(hub, aliceId, 3, 2)
    // and her quests: one seventeen kills in, one handed in
    val carriedQuests = Seq(QuestLog.Entry(0, QuestState.Active, 17), QuestLog.Entry(4, QuestState.Done, QuestDef.get(4).count))
    carriedQuests.foreach(e => E2EServer.setQuest(hub, aliceId, e.quest, e.state, e.progress))
    // and the gold in her purse
    E2EServer.earn(hub, aliceId, 321)
    waitUntil(s"her client told her gold (${alice.gold})")(alice.gold == 321)
    // Her client told the health the server holds: the 41, or what the zone's regeneration (every 200ms, a
    // point or so a tick) has made of it since, which can come before her client hears the 41 itself. What
    // she carries is held to that, not to the 41
    waitUntil(s"her client told her health (${alice.getLocalHealth}, the server's ${hub.registry.get(aliceId).getHealth})") {
      val held = hub.registry.get(aliceId).getHealth
      held >= 41 && alice.getLocalHealth == held
    }
    val toldHealth = alice.getLocalHealth
    waitUntil(s"her client told her items (${alice.getItemCount(ItemType.Gem.id)}, ${alice.getItemCount(ItemType.Heart.id)})")(
      alice.getItemCount(ItemType.Gem.id) == 1 && alice.getItemCount(ItemType.Heart.id) == 1)
    val crossings = new LinkedBlockingQueue[(String, Double)]()
    alice.crossedListener = (zone, ms) => crossings.add((zone, ms))

    walkThrough(alice, hub, aliceId, "north")
    waitUntil("alice through the north gate, into the Wildwood")(crossedInto(alice, "wildwood"))
    val (zone, ms) = crossings.poll(5, TimeUnit.SECONDS)
    assertEquals("wildwood", zone)
    assertTrue(s"in neither zone ${ms}ms", ms > 0 && ms < 10000)

    // On the Wildwood's server, at its south gate, as she was
    val wild = zoneOn(acrossServer, "wildwood")
    assertNotNull("the zone across, opened on the other server", wild)
    assertNull("not on the hub's", zoneOn(hubServer, "wildwood"))
    val p = wild.registry.get(aliceId)
    assertNotNull("in it", p)
    val south = wild.world.gate("south")
    assertEquals(new Position(south.arriveX, south.arriveY), p.getPosition)
    assertEquals(CharacterId.Ranger.id, p.getCharacterId)
    assertTrue(s"her health (${p.getHealth}) as her client was told it ($toldHealth), but for what she regenerated on her way to the gate",
      p.getHealth >= toldHealth && p.getHealth <= toldHealth + 2)
    assertTrue("still slowed", p.isSlowed)
    assertEquals(0.6f, p.getSlowMultiplier, 0.001f)
    assertEquals("her items", Seq(ItemType.Heart.id, ItemType.Gem.id).sorted, E2EServer.inventory(wild, aliceId))
    val qAgo = E2EServer.castAgo(wild, aliceId)(AttackSlot.Q)
    assertTrue(s"her Q as far through its cooldown as it was (${qAgo}ms ago)", qAgo >= 0 && qAgo < 10000)
    assertEquals("her primary never cast", -1L, E2EServer.castAgo(wild, aliceId)(AttackSlot.PRIMARY))
    assertEquals("her tally", (3, 2), E2EServer.tally(wild, aliceId))
    assertEquals("her quests", carriedQuests, E2EServer.quests(wild, aliceId))
    assertEquals("and the zone she left keeps none of them", Nil, E2EServer.quests(hub, aliceId))
    assertEquals("her gold", 321, E2EServer.gold(wild, aliceId))
    assertEquals("which the zone she left no longer has", 0, E2EServer.gold(hub, aliceId))
    assertEquals("and her client's count is still hers", 321, alice.gold)
    // Her client: in the Wildwood, where she stands, as she was; her quest log as the Wildwood says it
    waitUntil(s"her client told her quests (${alice.questLog})")(alice.questLog.entries == carriedQuests)
    assertEquals(new Position(south.arriveX, south.arriveY), alice.getLocalPosition)
    waitUntil("her client as the server has her")(alice.getLocalHealth == p.getHealth)
    assertEquals(1, alice.getItemCount(ItemType.Gem.id))
    assertEquals(1, alice.getItemCount(ItemType.Heart.id))
    assertTrue(alice.isSlowed)
    // Out of the hub, whose server lets her old connection go; Bob, left there, is told she went
    assertNull(hub.registry.get(aliceId))
    waitUntil("bob told she went")(!bob.getPlayers.containsKey(aliceId))
    assertEquals(Some("wildwood"), E2EServer.zoneNameOf(server, aliceId))
    assertTrue("still in the world's lobby", E2EServer.lobbyOf(server, aliceId).isMmo)
    assertEquals("never in the browser", 0, closedLobbies.get())
    // And she plays there: a step taken
    val before = alice.getLocalPosition
    alice.movePlayer(0, -1)
    waitUntil("her step taken there")(wild.registry.get(aliceId).getPosition != before)
  }

  @Test def aCrossingIsRefusedInAFightAndLetThroughThreeSecondsAfter(): Unit = {
    val (port, controlPort) = central()
    val hubServer = zoneServer(controlPort)
    val (alice, aliceId) = player(s"zs_j$run", port)
    goIn(alice, CharacterId.Ranger.id)
    zoneServer(controlPort)
    val hub = zoneOn(hubServer, "citadel")
    // A fight her client knows nothing of: the server's word alone
    E2EServer.fought(hub, aliceId)
    val foughtAt = System.currentTimeMillis()
    walkThrough(alice, hub, aliceId, "north")
    waitUntil("told why")(alice.crossingNotice != null)
    assertEquals(com.gridgame.common.protocol.CrossingWord.IN_A_FIGHT, alice.crossingNotice.word)
    assertNull("never crossing", alice.zoneChange)
    assertNotNull("still in the hub", hub.registry.get(aliceId))
    val pad = hub.world.gate("north")
    waitUntil("put back off the pad")(!pad.onPad(alice.getLocalPosition.getX, alice.getLocalPosition.getY) &&
      !pad.onPad(hub.registry.get(aliceId).getPosition.getX, hub.registry.get(aliceId).getPosition.getY))
    assertTrue("well inside the three seconds", System.currentTimeMillis() - foughtAt < com.gridgame.common.model.Crossing.FightMs)

    // Three seconds on, the gate lets her through
    Thread.sleep(Math.max(0L, foughtAt + com.gridgame.common.model.Crossing.FightMs + 1200L - System.currentTimeMillis()))
    walkThrough(alice, hub, aliceId, "north")
    waitUntil("through, three seconds on")(crossedInto(alice, "wildwood"))
  }

  @Test def anArrivalIsSafeForTwoSecondsAndNoLongerOrUntilTheyAct(): Unit = {
    val (port, controlPort) = central()
    val hubServer = zoneServer(controlPort)
    val (alice, aliceId) = player(s"zs_k$run", port)
    val (carol, carolId) = player(s"zs_l$run", port)
    goIn(alice, CharacterId.Ranger.id)
    goIn(carol, CharacterId.Ranger.id)
    val acrossServer = zoneServer(controlPort)
    val hub = zoneOn(hubServer, "citadel")
    // Carol through first, then waiting beside the gate Alice will come through
    walkThrough(carol, hub, carolId, "north")
    waitUntil("carol in the Wildwood")(crossedInto(carol, "wildwood"))
    val wild = zoneOn(acrossServer, "wildwood")
    val gate = wild.world.gate("south")
    val shooterAt = openNear(wild.world, new Position(gate.arriveX, gate.arriveY - 4), 0, 4)
    E2EServer.putDown(wild, carolId, shooterAt)
    walkThrough(alice, hub, aliceId, "north")
    waitUntil("alice in the Wildwood")(crossedInto(alice, "wildwood"))
    val arrivedAt = System.currentTimeMillis()
    val p = wild.registry.get(aliceId)
    val full = p.getHealth
    assertTrue("safe as she arrives", E2EServer.isSafe(wild, aliceId))
    assertTrue("drawn as shielded to everyone", p.hasShield)
    val arrow = CharacterDef.get(CharacterId.Ranger.id).primaryProjectileType
    def shootAtAlice(): Unit = {
      val at = p.getPosition
      val dx = (at.getX - shooterAt.getX).toFloat; val dy = (at.getY - shooterAt.getY).toFloat
      val d = Math.max(0.01f, Math.sqrt(dx * dx + dy * dy).toFloat)
      E2EServer.shoot(wild, carolId, shooterAt.getX, shooterAt.getY, dx / d, dy / d, arrow)
    }
    // Shot within her two seconds: nothing
    shootAtAlice()
    Thread.sleep(600)
    assertTrue("still within them", System.currentTimeMillis() - arrivedAt < com.gridgame.common.model.Crossing.SafeMs)
    assertEquals("unhurt", full, p.getHealth)
    // Past them: hurt
    Thread.sleep(Math.max(0L, arrivedAt + com.gridgame.common.model.Crossing.SafeMs + 300L - System.currentTimeMillis()))
    assertFalse("no longer safe", E2EServer.isSafe(wild, aliceId))
    shootAtAlice()
    waitUntil("hurt, two seconds on")(p.getHealth < full)

    // Back through the gate, once the fight is three seconds behind her: safe again, until she acts (a
    // shot of her own)
    Thread.sleep(com.gridgame.common.model.Crossing.FightMs + 300L)
    walkThrough(alice, wild, aliceId, "south")
    waitUntil("alice back in the hub")(crossedInto(alice, "citadel"))
    // (The hub she left empty closed, and opened again as she came back)
    val back = zoneOn(hubServer, "citadel")
    assertTrue(E2EServer.isSafe(back, aliceId))
    val firedAt = System.currentTimeMillis()
    alice.setMouseWorldPosition(alice.getLocalPosition.getX + 3.5, alice.getLocalPosition.getY + 0.5)
    alice.pressPrimary()
    alice.releasePrimary()
    waitUntil("her safety over as she fires")(!E2EServer.isSafe(back, aliceId))
    // By her shot, not by running out: well inside the two seconds however late her arrival was seen here
    assertTrue("over as she fired", System.currentTimeMillis() - firedAt < com.gridgame.common.model.Crossing.SafeMs / 2)
  }

  @Test def aShotLeftBehindKillsAndTheKillIsTheCrossersWhereSheIsNow(): Unit = {
    val (port, controlPort) = central()
    val hubServer = zoneServer(controlPort)
    val (alice, aliceId) = player(s"zs_m$run", port)
    val (bob, bobId) = player(s"zs_n$run", port)
    goIn(alice, CharacterId.Ranger.id)
    goIn(bob, CharacterId.Vampire.id)
    val acrossServer = zoneServer(controlPort)
    val hub = zoneOn(hubServer, "citadel")
    walkThrough(alice, hub, aliceId, "north")
    waitUntil("alice in the Wildwood")(crossedInto(alice, "wildwood"))
    val wild = zoneOn(acrossServer, "wildwood")
    assertEquals((0, 0), E2EServer.tally(wild, aliceId))
    // A shot of hers still flying in the hub she left, into Bob, at his last breath
    Thread.sleep(2100) // past the safety Bob had as he arrived
    val b = hub.registry.get(bobId)
    E2EServer.setHealth(hub, bobId, 1)
    val at = b.getPosition
    val from = openNear(hub.world, at, 3, 5)
    val dx = (at.getX - from.getX).toFloat; val dy = (at.getY - from.getY).toFloat
    val d = Math.sqrt(dx * dx + dy * dy).toFloat
    E2EServer.shoot(hub, aliceId, from.getX, from.getY, dx / d, dy / d, CharacterDef.get(CharacterId.Ranger.id).primaryProjectileType)
    waitUntil("bob killed, his death the hub's")(b.isDead && E2EServer.tally(hub, bobId)._2 == 1)
    // Hers, in the Wildwood: counted there, and her client told
    waitUntil("the kill hers, where she is now")(E2EServer.tally(wild, aliceId) == ((1, 0)))
    waitUntil("her client told")(alice.killCount == 1 && !alice.killFeed.isEmpty)
    val feed = alice.killFeed.asScala.last
    assertTrue("hers", feed.byUs)
    assertEquals("named by whom he played", com.gridgame.client.i18n.I18n.characterName(CharacterDef.get(CharacterId.Vampire.id)), feed.victimName)
  }

  /** Every zone seats what it does but `zone`, which seats `n`. */
  private def seating(zone: String, n: Int): String => Int =
    z => if (z == zone) n else com.gridgame.server.cluster.ZoneDirector.seatsOf(z)

  @Test def aFullZoneRefusesAtItsGateWhileNoServerHasRoomForAnotherCopyOfIt(): Unit = {
    // The Wildwood seats one, and two zone servers have room for a zone each: the hub's, and the Wildwood's
    val (port, controlPort) = central(seats = seating("wildwood", 1))
    val hubServer = zoneServer(controlPort)
    zoneServer(controlPort)
    val (alice, aliceId) = player(s"zs_o$run", port)
    val (bob, bobId) = player(s"zs_p$run", port)
    goIn(alice, CharacterId.Ranger.id)
    goIn(bob, CharacterId.Vampire.id)
    val hub = zoneOn(hubServer, "citadel")
    // Alice into the Wildwood: full now, and no server has room for a second copy of it
    walkThrough(alice, hub, aliceId, "north")
    waitUntil("alice in the Wildwood")(crossedInto(alice, "wildwood"))
    // Its gate refuses Bob: the Wildwood is full
    walkThrough(bob, hub, bobId, "north")
    waitUntil("told it is full")(bob.crossingNotice != null)
    assertEquals(com.gridgame.common.protocol.CrossingWord.FULL, bob.crossingNotice.word)
    assertEquals("wildwood", bob.crossingNotice.zone)
    assertNull(bob.zoneChange)
    assertNotNull("still in the hub", hub.registry.get(bobId))
  }

  @Test def aBuildingsInsideIsPlayedBesideItsTownOnAZoneServerWithNoRoomLeft(): Unit = {
    // design/mmo.md, *Buildings*: one zone server with room for one zone, the hub's; the Citadel's tavern
    // opened there beside it all the same, taking none of its room
    val (port, controlPort) = central(lingerMs = 60000L)
    val zs = zoneServer(controlPort)
    val (alice, aliceId) = player(s"zs_inn$run", port)
    goIn(alice, CharacterId.Ranger.id)
    val hub = zoneOn(zs, "citadel")
    assertEquals(1, zs.zonesTakingRoom)
    walkThrough(alice, hub, aliceId, "tavern")
    waitUntil("alice inside the tavern")(crossedInto(alice, "citadel_tavern"))
    val tavern = zoneOn(zs, "citadel_tavern")
    assertNotNull("on the hub's own server", tavern)
    assertNotNull(tavern.registry.get(aliceId))
    assertEquals("both hosted", 2, zs.zonesHosted)
    assertEquals("and only the town taking room", 1, zs.zonesTakingRoom)
    // Out of its door, back in the hub at the tavern's door
    walkThrough(alice, tavern, aliceId, "door")
    waitUntil("alice back in the Citadel")(crossedInto(alice, "citadel"))
    val door = hub.world.gate("tavern")
    assertEquals(new Position(door.arriveX, door.arriveY), alice.getLocalPosition)
  }

  // ── Copies of a zone (design/mmo.md, *Copies of a zone*) ────────────────────

  @Test def aFullHubRefusesAtTheDoorOnlyUntilAServerHasRoomForAnotherCopyOfIt(): Unit = {
    // The hub seats one
    val (port, controlPort) = central(seats = seating("citadel", 1))
    val first = zoneServer(controlPort)
    val (alice, aliceId) = player(s"zs_z$run", port)
    val (bob, bobId) = player(s"zs_aa$run", port)
    goIn(alice, CharacterId.Ranger.id)
    // The hub full, and no zone server with room for a second copy of it: Bob can't go in, and is told why
    val refused = new LinkedBlockingQueue[java.lang.Byte]()
    bob.lobbyActionFailedListener = r => refused.add(r)
    bob.selectCharacter(CharacterId.Vampire.id)
    bob.joinMmo()
    assertEquals(LobbyFailure.HUB_FULL, refused.poll(10, TimeUnit.SECONDS).byteValue)
    assertNull("not in the world", E2EServer.lobbyOf(server, bobId))
    // A zone server with room registers: a second copy of the hub opens there at once, and he goes into it
    val second = zoneServer(controlPort)
    waitUntil("a second copy of the hub open on it")(zoneOn(second, "citadel") != null)
    Thread.sleep(1100) // past the second between arrivals
    goIn(bob, CharacterId.Vampire.id)
    val two = zoneOn(second, "citadel")
    assertTrue("bob in copy two", two.registry.contains(bobId))
    val one = zoneOn(first, "citadel")
    assertTrue("alice in copy one, alone", one.registry.contains(aliceId) && one.playerCount == 1)
    assertTrue(s"bob at the hub: ${bob.getLocalPosition}", atTheHub(bob))
    assertSame("one world's lobby for both", E2EServer.lobbyOf(server, aliceId), E2EServer.lobbyOf(server, bobId))
    assertEquals(0, closedLobbies.get())
  }

  @Test def aFullZoneHasACopyOnAnotherServerAWorldOfItsOwnWhereADeathComesBackAndWhichClosesEmpty(): Unit = {
    // The hub seats two, and two zone servers have room for a zone each
    val (port, controlPort) = central(seats = seating("citadel", 2))
    val first = zoneServer(controlPort)
    val second = zoneServer(controlPort)
    val (alice, aliceId) = player(s"zs_ab$run", port)
    val (bob, bobId) = player(s"zs_ac$run", port)
    val (carol, carolId) = player(s"zs_ad$run", port)
    val (dan, danId) = player(s"zs_ae$run", port)
    goIn(alice, CharacterId.Ranger.id)
    goIn(bob, CharacterId.Vampire.id)
    // The hub at its seats: a second copy opened on the other server, ahead of whoever comes next
    waitUntil("a second copy of the hub open on the other server")(zoneOn(second, "citadel") != null)
    val one = zoneOn(first, "citadel")
    assertTrue(one.registry.contains(aliceId) && one.registry.contains(bobId))
    goIn(carol, CharacterId.Ranger.id)
    goIn(dan, CharacterId.Vampire.id)
    val two = zoneOn(second, "citadel")
    assertNotSame(one, two)
    assertTrue("the next two in copy two", two.registry.contains(carolId) && two.registry.contains(danId))
    assertEquals(2, one.playerCount)
    assertEquals(Some(two.matchId), E2EServer.zoneOf(server, carolId))
    assertSame("one world's lobby for all", E2EServer.lobbyOf(server, aliceId), E2EServer.lobbyOf(server, carolId))

    // Each a world of its own: Bob put beside Alice sees her; Carol, put on the same cell of hers, never does
    val at = alice.getLocalPosition
    E2EServer.putDown(one, bobId, openNear(alice.getWorld, at, 4, 10))
    E2EServer.putDown(two, carolId, openNear(carol.getWorld, at, 0, 3))
    waitUntil("bob and alice in each other's sight")(alice.getPlayers.containsKey(bobId) && bob.getPlayers.containsKey(aliceId))
    waitUntil("carol where she was put")(carol.getLocalPosition == two.registry.get(carolId).getPosition)
    Thread.sleep(500)
    assertFalse("nothing of copy two in copy one", alice.getPlayers.containsKey(carolId) || bob.getPlayers.containsKey(carolId))
    assertFalse("nor of copy one in copy two", carol.getPlayers.containsKey(aliceId) || carol.getPlayers.containsKey(bobId))

    // A death in copy two comes back in copy two: no new arrival, nobody else's copy
    E2EServer.kill(two, carolId, by = danId)
    waitUntil("carol dead")(two.registry.get(carolId).isDead)
    waitUntil("carol back")(!two.registry.get(carolId).isDead && !carol.getIsDead)
    assertSame("in copy two still", two, zoneOn(second, "citadel"))
    assertFalse(one.registry.contains(carolId))
    assertEquals(Some(two.matchId), E2EServer.zoneOf(server, carolId))
    assertNull("never through a gate or moved", carol.zoneChange)
    assertTrue(inTheWorld(carol))

    // Bob leaves copy one (no longer past nine tenths of its seats), then Carol and Dan copy two: copy two,
    // empty and wanted ahead of nobody, closes; copy one plays on
    bob.leaveMatch()
    waitUntil("bob out of copy one")(!one.registry.contains(bobId))
    carol.leaveMatch()
    dan.leaveMatch()
    waitUntil("copy two closed")(!two.isRunning && second.zonesHosted == 0)
    assertTrue("copy one plays on", one.isRunning && one.registry.contains(aliceId))
    assertEquals(0, closedLobbies.get())
  }

  @Test def aZoneIsOpenedByItsFirstArrivalAndClosedALingerAfterItsLast(): Unit = {
    val (port, controlPort) = central(lingerMs = 1500L)
    val hubServer = zoneServer(controlPort)
    val (alice, aliceId) = player(s"zs_q$run", port)
    goIn(alice, CharacterId.Ranger.id)
    val acrossServer = zoneServer(controlPort)
    val hub = zoneOn(hubServer, "citadel")
    assertEquals("nothing on the other server yet", 0, acrossServer.zonesHosted)
    walkThrough(alice, hub, aliceId, "north")
    waitUntil("alice in the Wildwood")(crossedInto(alice, "wildwood"))
    val wild = zoneOn(acrossServer, "wildwood")
    assertNotNull("opened by her arrival", wild)
    // The hub, left empty, lingers: back through the gate within it, she is in it as it was
    walkThrough(alice, wild, aliceId, "south")
    waitUntil("alice back in the hub")(crossedInto(alice, "citadel"))
    assertSame("the same hub", hub, zoneOn(hubServer, "citadel"))
    assertTrue(hub.isRunning)
    // The Wildwood, left empty, lingers, then closes
    Thread.sleep(500)
    assertTrue("lingering", wild.isRunning && acrossServer.zonesHosted == 1)
    waitUntil("closed a linger after its last")(!wild.isRunning && acrossServer.zonesHosted == 0)
    // And the world's lobby stays while the hub, with her in it, is open
    val world = E2EServer.lobbyOf(server, aliceId)
    assertTrue(world.isMmo)
    alice.leaveMatch()
    // Nobody in the world now, but the hub lingers, and the world's lobby with it: its id is the zone's,
    // which anyone going in before it closes is told, and mustn't be another lobby's meanwhile
    waitUntil("out of the world's lobby")(E2EServer.lobbyOf(server, aliceId) == null)
    assertTrue("the hub lingering", hub.isRunning)
    assertSame("the world's lobby kept while a zone lingers", world, server.lobbyManager.worldLobby)
    waitUntil("the hub closed a linger after she left")(!hub.isRunning)
    waitUntil("the world's lobby gone with the last zone")(server.lobbyManager.worldLobby == null)
  }

  // ── A zone server drained (design/mmo.md, *A zone server drained*) ──────────

  @Test def aZoneServerDrainedMovesItsZoneToAnotherEveryoneInItCarryingWhatTheyHadWhereTheyStood(): Unit = {
    val (port, controlPort) = central()
    val first = zoneServer(controlPort)
    val (alice, aliceId) = player(s"zs_r$run", port)
    val (bob, bobId) = player(s"zs_s$run", port)
    goIn(alice, CharacterId.Ranger.id)
    goIn(bob, CharacterId.Vampire.id)
    val hub = zoneOn(first, "citadel")
    val second = zoneServer(controlPort)
    // Alice somewhere out of the hub's middle, as she is: hurt, two items, three kills and two deaths
    val spot = outOfTheHub(hub)
    E2EServer.putDown(hub, aliceId, spot)
    E2EServer.setHealth(hub, aliceId, 20)
    Thread.sleep(com.gridgame.common.model.Crossing.FightMs + 200L)
    E2EServer.setHealth(hub, aliceId, 41)
    val healthSetAt = System.currentTimeMillis()
    E2EServer.give(hub, aliceId, ItemType.Gem)
    E2EServer.give(hub, aliceId, ItemType.Heart)
    E2EServer.setTally(hub, aliceId, 3, 2)
    E2EServer.setQuest(hub, aliceId, 0, QuestState.Active, 33)
    E2EServer.earn(hub, aliceId, 77)
    // (her health as the server holds it: the 41, or what regeneration has made of it before her client heard the 41)
    waitUntil(s"her client told it all (health ${alice.getLocalHealth}, the server's ${hub.registry.get(aliceId).getHealth})") {
      val held = hub.registry.get(aliceId).getHealth
      alice.getLocalPosition == spot && held >= 41 && alice.getLocalHealth == held &&
        alice.getItemCount(ItemType.Gem.id) == 1 && alice.getItemCount(ItemType.Heart.id) == 1
    }
    val moves = new LinkedBlockingQueue[(String, Double)]()
    alice.crossedListener = (zone, ms) => moves.add((zone, ms))
    // Bob dead as it begins, by her hand (her fourth kill): he goes once he is back (moved dead, he would
    // arrive with no life to come)
    E2EServer.kill(hub, bobId, by = aliceId)
    assertTrue(hub.registry.get(bobId).isDead)

    // The first is drained (its pod deleted): its zone opens again on the second, and everyone in it
    // is moved there, carrying what they had, standing where they stood; then the first stops
    val drained = new Thread(() => first.drainThenStop(20000L), "drain")
    drained.start()
    waitUntil("both moved to the hub's copy on the other server", 20000) {
      val now = zoneOn(second, "citadel")
      now != null && now.registry.contains(aliceId) && now.registry.contains(bobId) && crossedInto(alice, "citadel") &&
        crossedInto(bob, "citadel")
    }
    drained.join(10000)
    assertFalse("the drained server stopped once its zone had gone", drained.isAlive)
    assertEquals("nothing left on it", 0, first.zonesHosted)
    val (zone, ms) = moves.poll(5, TimeUnit.SECONDS)
    assertEquals("a fade through the zone's own name", "citadel", zone)
    assertTrue(s"in neither zone ${ms}ms", ms > 0 && ms < 10000)

    val copy = zoneOn(second, "citadel")
    assertNotSame("a copy of the zone, not the zone", hub, copy)
    val p = copy.registry.get(aliceId)
    assertEquals("where she stood", spot, p.getPosition)
    assertEquals(CharacterId.Ranger.id, p.getCharacterId)
    // As she was, and what she regenerated since (2% of her most a second: the move waited for Bob's life)
    val regenerated = Math.ceil(CharacterDef.get(CharacterId.Ranger.id).maxHealth * 0.02 *
      (System.currentTimeMillis() - healthSetAt) / 1000.0).toInt + 1
    assertTrue(s"her health (${p.getHealth}), but for what she regenerated (up to $regenerated)",
      p.getHealth >= 41 && p.getHealth <= 41 + regenerated)
    assertEquals("her items", Seq(ItemType.Heart.id, ItemType.Gem.id).sorted, E2EServer.inventory(copy, aliceId))
    assertEquals("her tally", (4, 2), E2EServer.tally(copy, aliceId))
    val bobThere = copy.registry.get(bobId)
    assertFalse("bob moved alive, once he was back", bobThere.isDead)
    assertEquals(CharacterId.Vampire.id, bobThere.getCharacterId)
    assertEquals("his death counted", (0, 1), E2EServer.tally(copy, bobId))
    // Her client: there, as she was, never out of the world nor back at the hub's spawn points
    assertEquals(spot, alice.getLocalPosition)
    waitUntil("her client as the server has her")(alice.getLocalHealth == p.getHealth)
    assertEquals(1, alice.getItemCount(ItemType.Gem.id))
    assertEquals(1, alice.getItemCount(ItemType.Heart.id))
    // Her quest moved with her, and her client's log is the copy's
    assertEquals(Seq(QuestLog.Entry(0, QuestState.Active, 33)), E2EServer.quests(copy, aliceId))
    waitUntil(s"her client told her quest (${alice.questLog})")(alice.questLog.progress(0) == 33 && alice.questLog.isActive(0))
    // and her gold
    assertEquals(77, E2EServer.gold(copy, aliceId))
    assertEquals(77, alice.gold)
    assertEquals("never in the lobby browser", 0, closedLobbies.get())
    for (c <- Seq(alice, bob)) {
      val lines = c.chatMessages.asScala.map(_(2).asInstanceOf[String]).toSeq
      assertFalse(s"no connection lost to say: $lines", lines.contains("Lost the connection to the world: back at the hub"))
    }
    assertTrue("still in the world's lobby", E2EServer.lobbyOf(server, aliceId).isMmo)
    // And it plays: bob, put beside her, sees her; a step of hers is taken there
    E2EServer.putDown(copy, bobId, openNear(alice.getWorld, alice.getLocalPosition, 4, 10))
    waitUntil("bob to see alice")(bob.getPlayers.containsKey(aliceId))
    val before = alice.getLocalPosition
    alice.movePlayer(1, 0)
    waitUntil("her step taken there")(copy.registry.get(aliceId).getPosition != before)
  }
}

