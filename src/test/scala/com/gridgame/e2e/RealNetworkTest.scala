package com.gridgame.e2e

import com.gridgame.client.game.{ClientState, GameClient}
import com.gridgame.common.Constants
import com.gridgame.common.model._
import com.gridgame.common.protocol.GoldSource
import com.gridgame.common.world.WorldLoader
import com.gridgame.server.GameServer
import com.gridgame.server.game.E2EServer
import org.junit.After
import org.junit.Assert._
import org.junit.Test

import java.util.UUID
import java.util.concurrent.atomic.AtomicReference
import scala.collection.mutable
import scala.jdk.CollectionConverters._

/**
 * The game over real sockets, which is all the loopback (Loopback) leaves out: a GameServer listening
 * on loopback (TLS over TCP and signed UDP on one port, its matches and the matchmaker on clocks of
 * their own), and GameClients connecting as the app does (NetworkThread: the TLS handshake, the
 * server's identity pinned, a heartbeat every second; the packet thread). Two players sign up, meet in
 * a match, see each other move and fire, and see its standings when it ends.
 */
class RealNetworkTest {
  private val run = (System.nanoTime() % 100000).abs
  private var server: GameServer = _
  private val clients = mutable.Buffer[GameClient]()

  @After def shutDown(): Unit = {
    clients.foreach(c => try c.disconnect() catch { case _: Throwable => })
    if (server != null) server.stop()
  }

  private def die(why: String): Nothing = throw new AssertionError(why)

  private def waitUntil(what: String, ms: Long = 10000)(cond: => Boolean): Unit = {
    val end = System.currentTimeMillis() + ms
    while (!cond) {
      if (System.currentTimeMillis() > end) die(s"timed out waiting for $what")
      Thread.sleep(10)
    }
  }

  /** A client as the app makes one and wires it (ClientMain.newClient): connected, signed up, joined. */
  private def player(name: String, port: Int): (GameClient, UUID) = {
    val c = new GameClient("127.0.0.1", port, WorldData.createEmpty(Constants.GRID_SIZE, Constants.GRID_SIZE), name)
    clients += c
    c.setWorldFileListener(file => c.setWorld(WorldLoader.load("worlds/" + file)))
    val answer = new AtomicReference[Either[String, UUID]]()
    c.authResponseListener = (ok: Boolean, id: UUID, message: String) => {
      if (ok) c.completeAuthAndJoin(id, name)
      answer.set(if (ok) Right(id) else Left(message))
    }
    // The server is up once it takes the connection
    waitUntil("the server to take a connection") {
      try { c.connect(); true } catch { case _: java.io.IOException => Thread.sleep(100); false }
    }
    c.sendAuthRequest(name, "hunter22", isSignup = true)
    waitUntil(s"$name's sign-up")(answer.get != null)
    val id = answer.get.fold(m => die(s"$name's sign-up was refused: $m"), identity)
    // Its heartbeats, every second, give the server the address to send its datagrams to
    waitUntil(s"$name's UDP address") {
      val p = server.getConnectedPlayer(id)
      p != null && p.getUdpAddress != null
    }
    (c, id)
  }

  @Test def twoPlayersSignUpMeetInAMatchAndSeeEachOtherMoveAndFire(): Unit = {
    val port = FreePort()
    server = new GameServer(port)
    val serving = new Thread(() => server.start(), "GameServer")
    serving.setDaemon(true)
    serving.start()

    val (alice, aliceId) = player(s"net_a$run", port)
    val (bob, bobId) = player(s"net_b$run", port)
    alice.selectCharacter(CharacterId.Ranger.id)
    alice.createLobby("over the wire", 0, 1)
    waitUntil("alice's lobby")(alice.currentLobbyId != 0)
    val lobbyId = alice.currentLobbyId
    bob.joinLobby(lobbyId)
    waitUntil("bob in the lobby")(bob.currentLobbyId == lobbyId)
    alice.startGame()
    waitUntil("the match") {
      alice.clientState == ClientState.PLAYING && bob.clientState == ClientState.PLAYING &&
        alice.getPlayers.containsKey(bobId) && bob.getPlayers.containsKey(aliceId)
    }
    val gi = server.lobbyManager.getLobby(lobbyId).gameInstance
    // The free-for-all's half minute of ceasefire, over now: its end is heard at the next tick
    E2EServer.shortenOpening(gi, 0)
    waitUntil("the ceasefire's end")(!alice.attacksLocked && !bob.attacksLocked)

    // Alice walks: every step goes by datagram, and bob sees her where the server has her
    val start = alice.getLocalPosition
    val world = alice.getWorld
    val (dx, dy) = Seq((1, 0), (-1, 0), (0, 1), (0, -1)).find { case (x, y) =>
      (1 to 3).forall(k => world.isWalkable(start.getX + x * k, start.getY + y * k))
    }.getOrElse(die(s"nowhere to walk from $start"))
    for (_ <- 1 to 3) {
      alice.movePlayer(dx, dy)
      Thread.sleep(alice.moveStepIntervalMs + 30L)
    }
    val walked = alice.getLocalPosition
    assertNotEquals("alice walked", start, walked)
    waitUntil("the server to have her where she walked")(gi.registry.get(aliceId).getPosition == walked)
    waitUntil("bob to see her there")(bob.getPlayers.get(aliceId).getPosition == walked)

    // And fires at bob: the server spawns it, and bob sees it in flight
    val target = bob.getLocalPosition
    alice.setMouseWorldPosition(target.getX, target.getY)
    alice.pressPrimary()
    alice.releasePrimary()
    waitUntil("bob to see alice's shot") {
      bob.getProjectiles.values().asScala.exists(_.ownerId == aliceId) ||
        bob.getFadingProjectiles.values().asScala.nonEmpty
    }

    // The match ends: everyone on the scoreboard, with the server's standings
    server.endGame(lobbyId)
    waitUntil("the scoreboards")(alice.clientState == ClientState.SCOREBOARD && bob.clientState == ClientState.SCOREBOARD)
    for (c <- Seq(alice, bob))
      assertEquals(Set(aliceId, bobId), c.scoreboard.asScala.map(_.playerId).toSet)

    // Leaving: the server lets them go
    alice.disconnect()
    bob.disconnect()
    waitUntil("the server to see them go")(server.getConnectedPlayer(aliceId) == null && server.getConnectedPlayer(bobId) == null)
  }

  /**
   * The MMO's world (design/mmo.md) over the wire, on the world's own clocks, played on the zone server
   * the server starts inside itself (it has no control port) and entered there by a ticket: the first to
   * press the button opens it and is put at its hub, the next arrives in the same world while it runs,
   * each sees the other walk, and the last to leave closes it.
   */
  @Test def twoPlayersMeetInTheMmosWorldAndTheLastToLeaveClosesIt(): Unit = {
    val port = FreePort()
    // (An empty zone closing at once, as the last to leave closes it: no linger here)
    server = new GameServer(port, zoneLingerMs = 0L)
    val serving = new Thread(() => server.start(), "GameServer")
    serving.setDaemon(true)
    serving.start()

    val (alice, aliceId) = player(s"mmo_a$run", port)
    val (bob, bobId) = player(s"mmo_b$run", port)
    def inTheWorld(c: GameClient): Boolean =
      c.clientState == ClientState.PLAYING && c.isPlaced && c.getWorld.regions.nonEmpty
    alice.selectCharacter(CharacterId.Ranger.id)
    alice.joinMmo()
    waitUntil("alice in the world")(inTheWorld(alice))
    val world = alice.getWorld
    assertEquals("the hub's zone", "The Citadel", world.name)
    val at = alice.getLocalPosition
    assertTrue(s"alice at its hub: $at", world.hub.contains(at.getX, at.getY))
    assertTrue("R ready at once", alice.resetReady)
    assertTrue(alice.isMmoMode)

    bob.selectCharacter(CharacterId.Vampire.id)
    bob.joinMmo()
    waitUntil("bob in the world")(inTheWorld(bob))
    // Played on the zone server inside the server (it has no control port), entered by a ticket
    val gi = E2EServer.world(server)
    assertNotNull("the world, on the zone server inside", gi)
    assertTrue("one world, on its own clocks", gi.persistent && gi.isRunning)
    assertTrue("none of it played by the server itself", E2EServer.instances(server).isEmpty)
    assertTrue("each on its own connection to the zone server", alice.onMatchServer && bob.onMatchServer)
    waitUntil("the server to say where it has each")(alice.toldByRange && bob.toldByRange)

    // The world tells each only what is near them (design/mmo.md, *Told only what is near*). Put
    // down beside alice, bob is in her sight and she in his: each is told who the other is
    def openNear(at: Position, from: Int, to: Int): Position =
      (for (d <- from to to; (dx, dy) <- Seq((d, 0), (-d, 0), (0, d), (0, -d))) yield (at.getX + dx, at.getY + dy))
        .find { case (x, y) => world.isWalkable(x, y) }.map { case (x, y) => new Position(x, y) }
        .getOrElse(die(s"nowhere open near $at"))
    E2EServer.putDown(gi, bobId, openNear(alice.getLocalPosition, 4, 10))
    waitUntil("each to see the other") {
      alice.getPlayers.containsKey(bobId) && bob.getPlayers.containsKey(aliceId) &&
        alice.getPlayers.get(bobId).getName == s"mmo_b$run" && bob.getPlayers.get(aliceId).getName == s"mmo_a$run"
    }
    assertEquals(CharacterId.Vampire.id, alice.getPlayers.get(bobId).getCharacterId)
    waitUntil("bob to stand where the server put him")(bob.getLocalPosition == gi.registry.get(bobId).getPosition)

    // Alice walks, and bob sees her where the server has her
    val start = alice.getLocalPosition
    val (dx, dy) = Seq((1, 0), (-1, 0), (0, 1), (0, -1)).find { case (x, y) =>
      (1 to 3).forall(k => world.isWalkable(start.getX + x * k, start.getY + y * k))
    }.getOrElse(die(s"nowhere to walk from $start"))
    for (_ <- 1 to 3) {
      alice.movePlayer(dx, dy)
      Thread.sleep(alice.moveStepIntervalMs + 30L)
    }
    val walked = alice.getLocalPosition
    assertNotEquals("alice walked", start, walked)
    waitUntil("the server to have her where she walked")(gi.registry.get(aliceId).getPosition == walked)
    waitUntil("bob to see her there")(bob.getPlayers.get(aliceId).getPosition == walked)

    // Bob is put down far across the zone, by its west gate: out of each other's sight, each stops being
    // told of the other
    val west = world.gate("west")
    val far = new Position(west.arriveX, west.arriveY)
    E2EServer.putDown(gi, bobId, far)
    waitUntil("each to lose sight of the other")(!alice.getPlayers.containsKey(bobId) && !bob.getPlayers.containsKey(aliceId))
    assertNotNull("still someone she has met", alice.findPlayer(bobId))
    waitUntil("bob to stand by the west gate")(bob.getLocalPosition == far)
    // ...and alice walking on is nothing to him
    for (_ <- 1 to 3) {
      alice.movePlayer(-dx, -dy)
      Thread.sleep(alice.moveStepIntervalMs + 30L)
    }
    waitUntil("the server to have her back")(gi.registry.get(aliceId).getPosition == start)
    Thread.sleep(200)
    assertFalse("out of sight, nothing is said of her", bob.getPlayers.containsKey(aliceId))

    // Back beside her, he is in her sight again, himself and where the server has him
    val back = openNear(start, 4, 10)
    E2EServer.putDown(gi, bobId, back)
    waitUntil("each to see the other again") {
      alice.getPlayers.containsKey(bobId) && bob.getPlayers.containsKey(aliceId) &&
        alice.getPlayers.get(bobId).getPosition == back && bob.getPlayers.get(aliceId).getPosition == start
    }
    assertEquals(s"mmo_b$run", alice.getPlayers.get(bobId).getName)

    // Through the hub's north gate and back, on the zone server inside: the zone across on the same
    // server, gone into by a new connection before the old one is let go, the same life carried
    val north = world.gate("north")
    E2EServer.putDown(gi, aliceId, new Position(north.arriveX, north.arriveY))
    waitUntil("alice by the north gate")(alice.getLocalPosition == new Position(north.arriveX, north.arriveY))
    def walk(c: GameClient, dx: Int, dy: Int)(until: => Boolean): Unit = {
      var steps = 0
      while (!until && steps < 14) {
        c.movePlayer(dx, dy)
        Thread.sleep(c.moveStepIntervalMs + 30L)
        steps += 1
      }
    }
    def placedIn(c: GameClient, zone: String): Boolean = {
      val z = c.zoneChange
      z != null && z.zone == zone && z.placedNs != 0L && c.isPlaced && c.onMatchServer
    }
    walk(alice, 0, -1)(alice.zoneChange != null)
    waitUntil("alice in the Wildwood")(placedIn(alice, "wildwood") && alice.getWorld.name == "The Wildwood")
    waitUntil("bob told she went")(!bob.getPlayers.containsKey(aliceId))
    val wild = E2EServer.ownZoneServer(server).zoneInstances.find(_.registry.contains(aliceId)).get
    assertNotSame("another zone", gi, wild)
    val south = wild.world.gate("south")
    assertEquals(new Position(south.arriveX, south.arriveY), alice.getLocalPosition)
    // ...and back through its south gate, to the hub, where bob is
    val crossing = alice.zoneChange
    walk(alice, 0, 1)(alice.zoneChange ne crossing)
    waitUntil("alice back in the hub")(placedIn(alice, "citadel") && alice.getWorld.name == "The Citadel")
    assertTrue(gi.registry.contains(aliceId))
    assertEquals(new Position(north.arriveX, north.arriveY), alice.getLocalPosition)

    // Bob leaves: alice is told, and the world goes on; alice leaves, and it closes
    bob.leaveMatch()
    waitUntil("alice to see bob go")(!alice.getPlayers.containsKey(bobId))
    assertFalse(bob.isMmoMode)
    assertTrue(gi.isRunning)
    alice.leaveMatch()
    waitUntil("the world to close")(!gi.isRunning && server.lobbyManager.worldLobby == null)
  }

  /**
   * A town's building from a real client, over real sockets, on the zone server inside a server started
   * alone (design/mmo.md, *Buildings*): the Citadel's tavern, its door a gate in the town, walked into,
   * its inside a zone of its own on the same server with its people about it, and walked out of again to
   * the town, standing at its door.
   */
  @Test def aPlayerWalksIntoTheCitadelsTavernAndOutAgain(): Unit = {
    val port = FreePort()
    server = new GameServer(port, zoneLingerMs = 0L)
    val serving = new Thread(() => server.start(), "GameServer")
    serving.setDaemon(true)
    serving.start()
    val (alice, aliceId) = player(s"inn_a$run", port)
    alice.selectCharacter(CharacterId.Ranger.id)
    alice.joinMmo()
    waitUntil("alice in the world")(alice.clientState == ClientState.PLAYING && alice.isPlaced && alice.getWorld.regions.nonEmpty)
    val town = alice.getWorld
    val gi = E2EServer.world(server)
    val door = town.gate("tavern")
    assertNotNull("the Citadel's tavern has a door", door)
    assertTrue(door.door)
    assertEquals("citadel_tavern", door.to)
    // Put down where someone coming out of it stands, she walks onto its step
    E2EServer.putDown(gi, aliceId, new Position(door.arriveX, door.arriveY))
    waitUntil("alice before the tavern")(alice.getLocalPosition == new Position(door.arriveX, door.arriveY))
    def placedIn(c: GameClient, zone: String): Boolean = {
      val z = c.zoneChange
      z != null && z.zone == zone && z.placedNs != 0L && c.isPlaced && c.onMatchServer
    }
    def walkOnto(c: GameClient, g: com.gridgame.common.model.Gate): Unit = {
      val before = c.zoneChange
      var steps = 0
      while ((c.zoneChange eq before) && steps < 20) {
        val at = c.getLocalPosition
        val tx = Math.max(g.padX, Math.min(g.padX + g.padWidth - 1, at.getX))
        val ty = Math.max(g.padY, Math.min(g.padY + g.padHeight - 1, at.getY))
        c.movePlayer(Integer.signum(tx - at.getX), Integer.signum(ty - at.getY))
        Thread.sleep(c.moveStepIntervalMs + 30L)
        steps += 1
      }
    }
    walkOnto(alice, door)
    waitUntil("alice inside the tavern")(placedIn(alice, "citadel_tavern") && alice.getWorld.name == "The Crown and Tankard")
    val inside = alice.getWorld
    val out = inside.gate("door")
    assertNotNull(out)
    assertEquals(("citadel", "tavern"), (out.to, out.toGate))
    assertEquals("standing inside its door", new Position(out.arriveX, out.arriveY), alice.getLocalPosition)
    val tavern = E2EServer.ownZoneServer(server).zoneInstances.find(_.registry.contains(aliceId)).get
    assertNotSame("a zone of its own", gi, tavern)
    waitUntil("the tavern's people in her sight") {
      alice.getPlayers.values().asScala.count(p => Townsfolk.is(p.getId)) >= 4
    }
    // Back out of its door: the town again, at the tavern's door
    walkOnto(alice, out)
    waitUntil("alice back in the Citadel")(placedIn(alice, "citadel") && alice.getWorld.name == "The Citadel")
    assertEquals(new Position(door.arriveX, door.arriveY), alice.getLocalPosition)
    alice.leaveMatch()
  }

  /**
   * An adventure from a real client, over real sockets, on the zone server inside a server started alone
   * (design/mmo.md, *Adventures*): the door at the Citadel's Kingsblade walked onto, its hall a zone of its own with
   * nobody of a town in it, its first wave said coming and then under way, and back up to the wonder by its door.
   */
  @Test def aPlayerGoesDownIntoTheHallBeneathTheKingsbladeAndMeetsItsWaves(): Unit = {
    val port = FreePort()
    server = new GameServer(port, zoneLingerMs = 0L)
    val serving = new Thread(() => server.start(), "GameServer")
    serving.setDaemon(true)
    serving.start()
    val (alice, aliceId) = player(s"hall_a$run", port)
    alice.selectCharacter(CharacterId.Ranger.id)
    alice.joinMmo()
    waitUntil("alice in the world")(alice.clientState == ClientState.PLAYING && alice.isPlaced && alice.getWorld.regions.nonEmpty)
    val town = alice.getWorld
    val gi = E2EServer.world(server)
    val door = town.gate("kingsblade")
    assertNotNull("the Kingsblade has a door down", door)
    assertTrue(door.door)
    assertEquals("citadel_kingsblade", door.to)
    assertNotNull("at the wonder", town.wonders.find(o => Math.hypot(door.padX - o.x, door.padY - o.y) <= o.radius + 10).orNull)
    E2EServer.putDown(gi, aliceId, new Position(door.arriveX, door.arriveY))
    waitUntil("alice before the door")(alice.getLocalPosition == new Position(door.arriveX, door.arriveY))
    def placedIn(c: GameClient, zone: String): Boolean = {
      val z = c.zoneChange
      z != null && z.zone == zone && z.placedNs != 0L && c.isPlaced && c.onMatchServer
    }
    def walkOnto(c: GameClient, g: com.gridgame.common.model.Gate): Unit = {
      val before = c.zoneChange
      var steps = 0
      while ((c.zoneChange eq before) && steps < 20) {
        val at = c.getLocalPosition
        val tx = Math.max(g.padX, Math.min(g.padX + g.padWidth - 1, at.getX))
        val ty = Math.max(g.padY, Math.min(g.padY + g.padHeight - 1, at.getY))
        c.movePlayer(Integer.signum(tx - at.getX), Integer.signum(ty - at.getY))
        Thread.sleep(c.moveStepIntervalMs + 30L)
        steps += 1
      }
    }
    walkOnto(alice, door)
    waitUntil("alice in the hall")(placedIn(alice, "citadel_kingsblade") && alice.getWorld.name == "Beneath the Kingsblade")
    assertTrue(alice.inAnAdventure)
    val hall = alice.getWorld
    assertTrue("a hall of waves", hall.isAdventure)
    val out = hall.gate("door")
    assertEquals(("citadel", "kingsblade"), (out.to, out.toGate))
    assertEquals("standing inside its door", new Position(out.arriveX, out.arriveY), alice.getLocalPosition)
    // Its waves: the first said coming, then under way (Adventure.FirstWaveMs, on the server's own clock)
    waitUntil("the first wave said coming")(alice.waveWord == WaveWord.COMING || alice.waveWord == WaveWord.UNDER_WAY)
    assertEquals(1, alice.waveNumber)
    waitUntil("the first wave under way", Adventure.FirstWaveMs + 5000L)(alice.waveWord == WaveWord.UNDER_WAY)
    assertEquals(1, alice.waveNumber)
    assertTrue(s"${alice.waveLeft} of it", alice.waveLeft >= Adventure.LeastInAWave)
    assertFalse("nobody of a town in it", alice.getPlayers.values().asScala.exists(p => Townsfolk.is(p.getId)))
    // Back up by its door: the Citadel again, at the Kingsblade's door, the waves nothing of hers any more
    walkOnto(alice, out)
    waitUntil("alice back in the Citadel")(placedIn(alice, "citadel") && alice.getWorld.name == "The Citadel")
    assertEquals(new Position(door.arriveX, door.arriveY), alice.getLocalPosition)
    assertFalse(alice.inAnAdventure)
    assertEquals(-1, alice.waveWord)
    alice.leaveMatch()
  }

  /**
   * A town's shop from a real client, over real sockets, on the zone server inside a server started alone
   * (design/mmo.md, *Shops*): the Citadel's shop walked into by its door, Flint behind its counter, and
   * gold spent there, the client asking at the price its card shows and the server taking the gold and
   * giving the item as one: her purse and her inventory, and the server's, agree; what she bought is used
   * as any item is; and what she can't pay for she isn't sold.
   */
  @Test def aPlayerWalksIntoTheCitadelsShopAndBuysWithHerGold(): Unit = {
    val port = FreePort()
    server = new GameServer(port, zoneLingerMs = 0L)
    val serving = new Thread(() => server.start(), "GameServer")
    serving.setDaemon(true)
    serving.start()
    val (alice, aliceId) = player(s"shop_a$run", port)
    alice.selectCharacter(CharacterId.Ranger.id)
    alice.joinMmo()
    waitUntil("alice in the world")(alice.clientState == ClientState.PLAYING && alice.isPlaced && alice.getWorld.regions.nonEmpty)
    val gi = E2EServer.world(server)
    val door = alice.getWorld.gate("shop")
    assertEquals("citadel_shop", door.to)
    E2EServer.putDown(gi, aliceId, new Position(door.arriveX, door.arriveY))
    waitUntil("alice before the shop")(alice.getLocalPosition == new Position(door.arriveX, door.arriveY))
    val before = alice.zoneChange
    var steps = 0
    while ((alice.zoneChange eq before) && steps < 20) {
      val at = alice.getLocalPosition
      val tx = Math.max(door.padX, Math.min(door.padX + door.padWidth - 1, at.getX))
      val ty = Math.max(door.padY, Math.min(door.padY + door.padHeight - 1, at.getY))
      alice.movePlayer(Integer.signum(tx - at.getX), Integer.signum(ty - at.getY))
      Thread.sleep(alice.moveStepIntervalMs + 30L)
      steps += 1
    }
    waitUntil("alice inside the shop") {
      val z = alice.zoneChange
      z != null && z.zone == "citadel_shop" && z.placedNs != 0L && alice.isPlaced && alice.getWorld.name == "Guildhall Provisions"
    }
    val shop = E2EServer.ownZoneServer(server).zoneInstances.find(_.registry.contains(aliceId)).get
    // Flint, behind its counter, where both ends' maps stand him
    val flint = alice.getWorld.npcs.find(n => n.who != null && n.who.keepsShop).get
    assertEquals(NpcDef.keeperOf("citadel_shop"), flint.who)
    assertEquals(alice.getWorld.npcs, shop.world.npcs)
    // Gold to spend, and before the counter
    E2EServer.earn(shop, aliceId, 300)
    waitUntil("her gold")(alice.gold == 300)
    E2EServer.putDown(shop, aliceId, new Position(flint.x, flint.y + 2))
    waitUntil("alice before the counter")(alice.getLocalPosition == new Position(flint.x, flint.y + 2))
    assertNotNull(alice.shopkeeperInReach)
    // A shield: 250 of her 300, and the shield hers, on both ends
    assertTrue(alice.buyItem(ItemType.Shield))
    waitUntil("the shield bought")(alice.gold == 50 && alice.getItemCount(ItemType.Shield.id) == 1)
    assertEquals(50, E2EServer.gold(shop, aliceId))
    assertEquals(Seq(ItemType.Shield), shop.itemManager.getInventory(aliceId).map(_.itemType).toSeq)
    assertEquals(com.gridgame.client.game.Gold.Bought, alice.goldNotice.kind)
    // Two hearts: the last of her gold
    alice.buyItem(ItemType.Heart)
    waitUntil("a heart")(alice.gold == 25 && alice.getItemCount(ItemType.Heart.id) == 1)
    alice.buyItem(ItemType.Heart)
    waitUntil("another")(alice.gold == 0 && alice.getItemCount(ItemType.Heart.id) == 2)
    // Nothing left: not asked, and the HUD says why; the server has sold her three things
    alice.buyItem(ItemType.Heart)
    assertEquals(com.gridgame.client.game.Gold.Poor, alice.goldNotice.kind)
    Thread.sleep(300)
    assertEquals(2, alice.getItemCount(ItemType.Heart.id))
    assertEquals(3, shop.itemManager.getInventory(aliceId).size)
    assertEquals(0, E2EServer.gold(shop, aliceId))
    // What she bought is used as any item is: the server takes the heart she uses
    alice.useItem(ItemType.Heart.id)
    waitUntil("the heart used, on the server")(shop.itemManager.getInventory(aliceId).count(_.itemType == ItemType.Heart) == 1)
    assertEquals(1, alice.getItemCount(ItemType.Heart.id))
    alice.leaveMatch()
  }

  /**
   * A pet from two real clients, over real sockets (design/mmo.md, *Pets*): both walk through the Citadel's shop's door,
   * Alice adopts a corgi from Flint and pays for it, followed by it on her screen, the server's and Bob's, who stands by;
   * she walks out through the door into the town still followed by it, and Bob, coming out after her, is told it with who
   * she is.
   */
  @Test def twoWalkIntoTheCitadelsShopAndOneAdoptsAPetTheOtherSees(): Unit = {
    val port = FreePort()
    server = new GameServer(port, zoneLingerMs = 0L)
    val serving = new Thread(() => server.start(), "GameServer")
    serving.setDaemon(true)
    serving.start()
    val (alice, aliceId) = player(s"pet_a$run", port)
    val (bob, bobId) = player(s"pet_b$run", port)
    for (c <- Seq(alice, bob)) { c.selectCharacter(CharacterId.Ranger.id); c.joinMmo() }
    waitUntil("both in the world")(Seq(alice, bob).forall(c =>
      c.clientState == ClientState.PLAYING && c.isPlaced && c.getWorld.regions.nonEmpty))
    val town = E2EServer.world(server)
    /** Walked from where an arrival through the gate `name` stands onto its pad, until the client is through. */
    def through(c: GameClient, id: java.util.UUID, gi: com.gridgame.server.game.GameInstance, name: String, to: String): Unit = {
      val gate = c.getWorld.gate(name)
      E2EServer.putDown(gi, id, new Position(gate.arriveX, gate.arriveY))
      waitUntil(s"by the $name")(c.getLocalPosition == new Position(gate.arriveX, gate.arriveY))
      val before = c.zoneChange
      var steps = 0
      while ((c.zoneChange eq before) && steps < 20) {
        val at = c.getLocalPosition
        val tx = Math.max(gate.padX, Math.min(gate.padX + gate.padWidth - 1, at.getX))
        val ty = Math.max(gate.padY, Math.min(gate.padY + gate.padHeight - 1, at.getY))
        c.movePlayer(Integer.signum(tx - at.getX), Integer.signum(ty - at.getY))
        Thread.sleep(c.moveStepIntervalMs + 30L)
        steps += 1
      }
      waitUntil(s"into $to") { val z = c.zoneChange; z != null && z.zone == to && z.placedNs != 0L && c.isPlaced }
    }
    through(alice, aliceId, town, "shop", "citadel_shop")
    through(bob, bobId, town, "shop", "citadel_shop")
    val shop = E2EServer.ownZoneServer(server).zoneInstances.find(_.registry.contains(aliceId)).get
    assertTrue("both in one copy of it", shop.registry.contains(bobId))
    val flint = alice.getWorld.npcs.find(n => n.who != null && n.who.keepsShop).get
    E2EServer.earn(shop, aliceId, Pet.Price + 100)
    waitUntil("her gold")(alice.gold == Pet.Price + 100)
    E2EServer.putDown(shop, aliceId, new Position(flint.x, flint.y + 2))
    E2EServer.putDown(shop, bobId, new Position(flint.x + 3, flint.y + 3))
    waitUntil("alice before the counter")(alice.getLocalPosition == new Position(flint.x, flint.y + 2))
    waitUntil("bob sees her")(bob.findPlayer(aliceId) != null)
    // The Citadel's shop's pet, a corgi: 500 of her 600, followed by it on every end
    val corgi = Pet.soldIn("citadel")
    assertSame(corgi, alice.petForSale)
    assertTrue(alice.adoptPet(corgi))
    waitUntil("adopted")(alice.gold == 100 && alice.ourPets.toSeq == Seq(corgi.id, 0.toByte, 0.toByte))
    assertEquals(Seq(corgi.id, 0.toByte, 0.toByte), E2EServer.pets(shop, aliceId))
    assertEquals(com.gridgame.client.game.Gold.Adopted, alice.goldNotice.kind)
    waitUntil("bob sees it follow her")(Option(bob.petsOf(aliceId)).exists(_.toSeq == Seq(corgi.id, 0.toByte, 0.toByte)))
    assertNull("bob has none", bob.petsOf(bobId))
    // Out through the door into the town: still hers, on both ends
    through(alice, aliceId, shop, "door", "citadel")
    val citadel = E2EServer.ownZoneServer(server).zoneInstances.find(_.registry.contains(aliceId)).get
    assertEquals(Seq(corgi.id, 0.toByte, 0.toByte), E2EServer.pets(citadel, aliceId))
    waitUntil("still followed by it on her screen")(alice.ourPets.toSeq == Seq(corgi.id, 0.toByte, 0.toByte))
    // ...and Bob, out after her, is told it with who she is
    through(bob, bobId, shop, "door", "citadel")
    E2EServer.putDown(citadel, bobId, new Position(alice.getLocalPosition.getX + 3, alice.getLocalPosition.getY))
    waitUntil("bob sees her pet in the town")(Option(bob.petsOf(aliceId)).exists(_.toSeq == Seq(corgi.id, 0.toByte, 0.toByte)))
    alice.leaveMatch()
    bob.leaveMatch()
  }

  /**
   * A tavern from two real clients, over real sockets (design/mmo.md, *Taverns*): both walk through the Citadel's
   * tavern's door into its inside, Alice orders two beers from Old Garrick at the bar and pays for them, is
   * drunk on her own screen and on Bob's, who sees her drink each, and walks back out through the door into the
   * town still drunk, as both ends say.
   */
  @Test def twoWalkIntoTheCitadelsTavernAndOneDrinksAndIsSeenDrunk(): Unit = {
    val port = FreePort()
    server = new GameServer(port, zoneLingerMs = 0L)
    val serving = new Thread(() => server.start(), "GameServer")
    serving.setDaemon(true)
    serving.start()
    val (alice, aliceId) = player(s"tavern_a$run", port)
    val (bob, bobId) = player(s"tavern_b$run", port)
    for (c <- Seq(alice, bob)) { c.selectCharacter(CharacterId.Ranger.id); c.joinMmo() }
    waitUntil("both in the world")(Seq(alice, bob).forall(c =>
      c.clientState == ClientState.PLAYING && c.isPlaced && c.getWorld.regions.nonEmpty))
    val town = E2EServer.world(server)
    val door = alice.getWorld.gate("tavern")
    assertEquals("citadel_tavern", door.to)
    /** Walked from where an arrival through the door stands onto its step, until the client is through. */
    def walkIn(c: GameClient, id: java.util.UUID, to: String, title: String): Unit = {
      E2EServer.putDown(town, id, new Position(door.arriveX, door.arriveY))
      waitUntil("before the tavern")(c.getLocalPosition == new Position(door.arriveX, door.arriveY))
      val before = c.zoneChange
      var steps = 0
      while ((c.zoneChange eq before) && steps < 20) {
        val at = c.getLocalPosition
        val tx = Math.max(door.padX, Math.min(door.padX + door.padWidth - 1, at.getX))
        val ty = Math.max(door.padY, Math.min(door.padY + door.padHeight - 1, at.getY))
        c.movePlayer(Integer.signum(tx - at.getX), Integer.signum(ty - at.getY))
        Thread.sleep(c.moveStepIntervalMs + 30L)
        steps += 1
      }
      waitUntil("inside the tavern") {
        val z = c.zoneChange
        z != null && z.zone == to && z.placedNs != 0L && c.isPlaced && c.getWorld.name == title
      }
    }
    walkIn(alice, aliceId, "citadel_tavern", "The Crown and Tankard")
    walkIn(bob, bobId, "citadel_tavern", "The Crown and Tankard")
    val tavern = E2EServer.ownZoneServer(server).zoneInstances.find(_.registry.contains(aliceId)).get
    assertTrue("both in one copy of it", tavern.registry.contains(bobId))
    // Old Garrick, behind the bar, where both ends' maps stand him
    val garrick = alice.getWorld.npcs.find(n => n.who != null && n.who.keepsTavern).get
    assertEquals(NpcDef.keeperOf("citadel_tavern"), garrick.who)
    // Gold to spend, both before the bar, in each other's sight
    E2EServer.earn(tavern, aliceId, 40)
    waitUntil("her gold")(alice.gold == 40)
    E2EServer.putDown(tavern, aliceId, new Position(garrick.x, garrick.y + 2))
    E2EServer.putDown(tavern, bobId, new Position(garrick.x + 3, garrick.y + 3))
    waitUntil("alice before the bar")(alice.getLocalPosition == new Position(garrick.x, garrick.y + 2))
    waitUntil("bob sees her")(bob.findPlayer(aliceId) != null)
    assertNotNull(alice.barkeepInReach)
    // A beer: five of her forty; drunk on both ends, and Bob sees her drink it
    assertTrue(alice.orderDrink(Tavern.Beer))
    waitUntil("the first poured")(alice.gold == 35 && alice.drunkLevel == Tavern.Tipsy)
    waitUntil("bob sees her tipsy, and drinking")(bob.findPlayer(aliceId).drunk.current == Tavern.Tipsy &&
      bob.findPlayer(aliceId).drunk.drankAt > 0L)
    assertTrue(alice.drunk.drankAt > 0L)
    assertEquals(com.gridgame.client.game.Gold.Drank, alice.goldNotice.kind)
    val firstSeen = bob.findPlayer(aliceId).drunk.drankAt
    assertTrue(alice.orderDrink(Tavern.Beer))
    waitUntil("the second")(alice.gold == 30 && alice.drunkLevel == Tavern.Drunk && alice.drinksInUs(System.currentTimeMillis()) == 2)
    waitUntil("bob sees her drunk, and drinking again")(bob.findPlayer(aliceId).drunk.current == Tavern.Drunk &&
      bob.findPlayer(aliceId).drunk.drankAt > firstSeen)
    assertEquals(30, E2EServer.gold(tavern, aliceId))
    assertEquals(Tavern.Drunk, E2EServer.drunkLevel(tavern, aliceId))
    assertEquals("bob drank nothing", Tavern.Sober, bob.drunkLevel)
    // Out through the door into the town, a while after: still drunk there, as both ends say
    val out = alice.getWorld.gate("door")
    E2EServer.putDown(tavern, aliceId, new Position(out.arriveX, out.arriveY))
    waitUntil("alice by the door")(alice.getLocalPosition == new Position(out.arriveX, out.arriveY))
    val inside = alice.zoneChange
    var steps = 0
    while ((alice.zoneChange eq inside) && steps < 20) {
      val at = alice.getLocalPosition
      val tx = Math.max(out.padX, Math.min(out.padX + out.padWidth - 1, at.getX))
      val ty = Math.max(out.padY, Math.min(out.padY + out.padHeight - 1, at.getY))
      alice.movePlayer(Integer.signum(tx - at.getX), Integer.signum(ty - at.getY))
      Thread.sleep(alice.moveStepIntervalMs + 30L)
      steps += 1
    }
    waitUntil("alice back in the town") {
      val z = alice.zoneChange
      z != null && z.zone == "citadel" && z.placedNs != 0L && alice.isPlaced && alice.getWorld.name != "The Crown and Tankard"
    }
    val citadel = E2EServer.ownZoneServer(server).zoneInstances.find(_.registry.contains(aliceId)).get
    waitUntil("still drunk in the town, on the server")(E2EServer.drunkLevel(citadel, aliceId) == Tavern.Drunk)
    assertTrue(E2EServer.drunkMsLeft(citadel, aliceId) > Tavern.MsPerDrink)
    waitUntil("...and on her screen")(alice.drunkLevel == Tavern.Drunk)
    alice.leaveMatch()
    bob.leaveMatch()
  }

  /**
   * A party of players over real sockets (design/mmo.md, *Parties*): an ask from one client through her zone server to
   * the central server and on to the other's, his answer back the same way, the party told to both by their zone, the
   * zone's server holding them one side (and a third player not), and his leaving told to both.
   */
  @Test def twoMakeAPartyAndAreOneSideUntilOneLeaves(): Unit = {
    val port = FreePort()
    server = new GameServer(port, zoneLingerMs = 0L)
    val serving = new Thread(() => server.start(), "GameServer")
    serving.setDaemon(true)
    serving.start()
    val (alice, aliceId) = player(s"party_a$run", port)
    val (bob, bobId) = player(s"party_b$run", port)
    val (carol, carolId) = player(s"party_c$run", port)
    for (c <- Seq(alice, bob, carol)) { c.selectCharacter(CharacterId.Ranger.id); c.joinMmo() }
    waitUntil("all in the world")(Seq(alice, bob, carol).forall(c =>
      c.clientState == ClientState.PLAYING && c.isPlaced && c.getWorld.regions.nonEmpty))
    val town = E2EServer.world(server)
    // Side by side on open ground before the tavern's door, a few cells apart
    val door = alice.getWorld.gate("tavern")
    val open = (for (dx <- -6 to 6; dy <- -6 to 6) yield (door.arriveX + dx, door.arriveY + dy))
      .filter { case (x, y) => alice.getWorld.isTileWalkable(x, y) && alice.getWorld.gateAt(x, y) == null }
      .sortBy { case (x, y) => Math.abs(x - door.arriveX) + Math.abs(y - door.arriveY) }
    val Seq(a, b, c) = Seq(open.head, open.find(o => Math.abs(o._1 - open.head._1) + Math.abs(o._2 - open.head._2) >= 3).get,
      open.find(o => Math.abs(o._1 - open.head._1) + Math.abs(o._2 - open.head._2) >= 5).get)
    E2EServer.putDown(town, aliceId, new Position(a._1, a._2))
    E2EServer.putDown(town, bobId, new Position(b._1, b._2))
    E2EServer.putDown(town, carolId, new Position(c._1, c._2))
    waitUntil("alice sees bob")(alice.getLocalPosition == new Position(a._1, a._2) && alice.findPlayer(bobId) != null &&
      alice.findPlayer(bobId).getPosition == new Position(b._1, b._2))
    assertFalse("strangers to begin with", town.isTeammate(aliceId, bobId))
    // Alice asks Bob: through her zone, the central server and his zone, to him
    assertTrue(alice.askToParty(alice.findPlayer(bobId)))
    waitUntil("bob is asked, by alice")(bob.askStanding(System.currentTimeMillis()) != null)
    assertEquals(aliceId, bob.askStanding(System.currentTimeMillis()).from)
    waitUntil("alice told it went")(alice.goldNotice != null && alice.goldNotice.kind == com.gridgame.client.game.Gold.PartyAskSent)
    // He says yes: a party of the two, Alice leading it, told to both
    assertTrue(bob.answerAsk(yes = true))
    waitUntil("both in it")(alice.isFellow(bobId) && bob.isFellow(aliceId))
    assertEquals(Seq(aliceId, bobId), alice.fellowship.members.map(_.id))
    assertTrue(alice.leadsParty)
    assertFalse(bob.leadsParty)
    assertEquals("each where they are", Seq.fill(2)(com.gridgame.common.WorldRegistry.mmoZoneIndex("citadel")),
      bob.fellowship.members.map(_.zone))
    // One side on the server, whichever way round; Carol is nobody's
    waitUntil("one side on the server")(town.isTeammate(aliceId, bobId) && town.isTeammate(bobId, aliceId))
    assertFalse(town.isTeammate(aliceId, carolId))
    assertFalse(carol.inParty)
    // Bob leaves: a party of one is none, both told
    assertTrue(bob.leaveParty())
    waitUntil("neither in one")(!alice.inParty && !bob.inParty)
    waitUntil("alice told")(alice.goldNotice.kind == com.gridgame.client.game.Gold.PartyLeft)
    waitUntil("strangers again on the server")(!town.isTeammate(aliceId, bobId))
    for (c <- Seq(alice, bob, carol)) c.leaveMatch()
  }

  /**
   * The world's mobs from a real client, over real sockets, on the zone's own clocks (design/mmo.md,
   * *Mobs*): a camp of the Citadel's rats seen from a way off, strolling; one killed from out of their
   * reach, which is a death on her screen and no kill of hers; and, walked in among them, bitten to
   * death, which is a death on her tally under the rat's name.
   */
  @Test def aPlayerMeetsTheWorldsMobs(): Unit = {
    val port = FreePort()
    server = new GameServer(port, zoneLingerMs = 0L)
    val serving = new Thread(() => server.start(), "GameServer")
    serving.setDaemon(true)
    serving.start()

    val (alice, aliceId) = player(s"mob_a$run", port)
    alice.selectCharacter(CharacterId.Ranger.id)
    alice.joinMmo()
    waitUntil("alice in the world")(alice.clientState == ClientState.PLAYING && alice.isPlaced && alice.getWorld.regions.nonEmpty)
    waitUntil("the server to say where it has her")(alice.toldByRange)
    val gi = E2EServer.world(server)
    val world = alice.getWorld
    assertTrue("the zone's map says where its mobs live, to both ends", world.camps.nonEmpty && world.camps == gi.world.camps)
    // Each of the Citadel's five lands has a mob of its own: its rats live in the orchards
    assertEquals("five kinds of mob in the Citadel's camps", 5, world.camps.map(_.mob).distinct.size)
    val ratCamps = world.camps.filter(c => CharacterDef.mobNamed(c.mob).id == CharacterId.GiantRat)
    assertTrue(ratCamps.nonEmpty)
    val rat = CharacterDef.get(CharacterId.GiantRat)
    // At the hub she is out of sight of every camp, and is told of no mob (a camp may be awake all
    // the same: it wakes a little before anyone could be told of it)
    assertFalse(alice.getPlayers.values().asScala.exists(p => CharacterDef.isMob(p.getCharacterId)))

    val camp = ratCamps.head
    val rats = E2EServer.mobsNear(gi, camp.x, camp.y)
    val ids = rats.map(_.getId).toSet
    assertEquals(camp.count, rats.size)
    def openAt(cells: Int): Position =
      (for (r <- 0 to 6; (dx, dy) <- Seq((cells + r, 0), (-cells - r, 0), (0, cells + r), (0, -cells - r))) yield (camp.x + dx, camp.y + dy))
        .find { case (x, y) => world.isWalkable(x, y) && (-1 to 1).forall(a => world.isWalkable(x + a, y) && world.isWalkable(x, y + a)) }
        .map { case (x, y) => new Position(x, y) }.getOrElse(die(s"nowhere open $cells cells from the camp at (${camp.x},${camp.y})"))
    def seen: Seq[Player] = alice.getPlayers.values().asScala.filter(p => ids(p.getId)).toSeq

    // Twenty-four cells off: in sight of the camp, further than a rat that has strolled as far as it goes sets upon anyone
    E2EServer.putDown(gi, aliceId, openAt(24))
    waitUntil("the camp to be awake")(E2EServer.campsAwake(gi) >= 1)
    waitUntil("alice to be told of every rat of the camp, as what it is") {
      seen.size == camp.count && seen.forall(p => p.getCharacterId == rat.id.id && p.getName == rat.displayName && p.getHealth == rat.maxHealth)
    }
    val stood = seen.map(p => p.getId -> p.getPosition).toMap
    waitUntil("a rat to stroll, on her screen", 20000)(seen.exists(p => p.getPosition != stood(p.getId)))
    assertEquals("left alone at that distance", alice.getSelectedCharacterMaxHealth, alice.getLocalHealth)

    // One of them, a blow from dead, shot from out of their reach: it dies on her screen, and that is all.
    // (Her arrow flies twenty-two cells and the wilds have cover in them, an orchard's rows, a hedge, a
    // rock: she is put down for each shot where nothing stands between her and the rat, thirteen cells
    // and more from every rat of the camp, which is further than any of them sets upon anyone.)
    val prey = rats.head
    def shotAt: Option[Position] = {
      val there = prey.getPosition
      val spots = for (d <- 13 to 19; (dx, dy) <- Seq((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1), (1, -1), (-1, 1))) yield {
        val k = if (dx != 0 && dy != 0) d * 0.7071 else d.toDouble
        (there.getX + Math.round(dx * k).toInt, there.getY + Math.round(dy * k).toInt)
      }
      def clear(x: Int, y: Int): Boolean = (0 to 40).forall { i =>
        world.isWalkable(Math.round(x + (there.getX - x) * i / 40.0).toInt, Math.round(y + (there.getY - y) * i / 40.0).toInt)
      }
      def leftAlone(x: Int, y: Int): Boolean = rats.forall(r => r.isDead || Math.hypot(r.getPosition.getX - x, r.getPosition.getY - y) >= 12.5)
      spots.find { case (x, y) => world.inPlay(x, y) && world.isWalkable(x, y) && clear(x, y) && leftAlone(x, y) }
        .map { case (x, y) => new Position(x, y) }
    }
    waitUntil("the rat to fall to an arrow", 30000) {
      if (!prey.isDead) shotAt match {
        case Some(from) =>
          E2EServer.putDown(gi, aliceId, from)
          waitUntil("alice put down for the shot")(alice.getLocalPosition == from)
          prey.setHealth(1)
          val there = prey.getPosition
          val d = Math.max(1.0, Math.hypot(there.getX - from.getX, there.getY - from.getY))
          alice.shootToward(((there.getX - from.getX) / d).toFloat, ((there.getY - from.getY) / d).toFloat)
          Thread.sleep(700)
        case None => Thread.sleep(300)      // (until it has strolled to where there is a clear shot at it)
      }
      prey.isDead
    }
    waitUntil("alice to see it dead")(Option(alice.getPlayers.get(prey.getId)).exists(_.isDead))
    assertEquals("no kill for a mob", (0, 0), (alice.killCount, gi.killTracker.getKills(aliceId)))
    assertEquals("nothing announced, nothing in the feed", (0, 0), (alice.killStreak, alice.killFeed.size))
    assertNull(alice.lastKill)

    // In among them: set upon, bitten, dead, and it is a death like any other
    E2EServer.putDown(gi, aliceId, openAt(3))
    waitUntil("the rats to bite", 15000)(alice.getLocalHealth < alice.getSelectedCharacterMaxHealth)
    waitUntil("alice to die of it", 30000)(alice.getIsDead || alice.deathCount == 1)
    waitUntil("the death on her tally")(alice.deathCount == 1 && gi.killTracker.getDeaths(aliceId) == 1)
    // (Her client counts the death, then names its killer and writes the feed's line: a moment apart)
    waitUntil(s"the death under the rat's name (${alice.lastKillerCharacterName})")(alice.lastKillerCharacterName == rat.displayName)
    waitUntil("the feed's line")(alice.killFeed.size > 0 && alice.killFeed.get(alice.killFeed.size - 1).victimName == "You")
    val line = alice.killFeed.get(alice.killFeed.size - 1)
    assertEquals((rat.displayName, "You"), (line.killerName, line.victimName))
    // Back in the Citadel, where the world puts its dead, out of every camp's reach
    waitUntil("alice back from it", 15000)(!alice.getIsDead && world.hub.contains(alice.getLocalPosition.getX, alice.getLocalPosition.getY))
    alice.leaveMatch()
    waitUntil("the world to close")(!gi.isRunning && server.lobbyManager.worldLobby == null)
  }
  /**
   * A quest, start to finish, by a real client over real sockets (design/mmo.md, *Quests*): the
   * Citadel's giver standing where both ends' maps say; his quest refused from across the plaza and
   * taken from beside him; a rat of hers counted, on the server and on her screen; the last of them
   * making it ready; not handed in from out in the fields, handed in beside him; and done on both ends.
   */
  @Test def aPlayerTakesAQuestKillsForItAndHandsItIn(): Unit = {
    val port = FreePort()
    server = new GameServer(port, zoneLingerMs = 0L)
    val serving = new Thread(() => server.start(), "GameServer")
    serving.setDaemon(true)
    serving.start()

    val (alice, aliceId) = player(s"quest_a$run", port)
    alice.selectCharacter(CharacterId.Ranger.id)
    alice.joinMmo()
    waitUntil("alice in the world")(alice.clientState == ClientState.PLAYING && alice.isPlaced && alice.getWorld.regions.nonEmpty)
    waitUntil("the server to say where it has her")(alice.toldByRange)
    val gi = E2EServer.world(server)
    val world = alice.getWorld
    assertTrue("the zone's map says where its givers stand, to both ends", world.npcs.size == NpcDef.in("citadel").size && world.npcs == gi.world.npcs)
    val npc = world.npcs.head
    val quest = QuestDef.givenBy(npc.who).head
    assertEquals("the Citadel's, for its rats", (CharacterId.GiantRat, "citadel"), (quest.mob, quest.zone))
    assertTrue("she arrives with no quests", alice.questLog.isEmpty && E2EServer.quests(gi, aliceId).isEmpty)
    def beside(cells: Int): Position = new Position(npc.x + cells, npc.y)

    // From across the plaza: nobody to talk to, and asked all the same, refused
    E2EServer.putDown(gi, aliceId, beside(-14))
    waitUntil("alice put down across the plaza")(alice.getLocalPosition == beside(-14))
    assertNull(alice.npcInReach)
    alice.acceptQuest(quest)
    waitUntil("the refusal said")(alice.questNotice != null && alice.questNotice.kind == com.gridgame.client.game.Quests.TooFar)
    assertTrue(alice.questLog.isEmpty && E2EServer.quests(gi, aliceId).isEmpty)

    // Beside him: taken
    E2EServer.putDown(gi, aliceId, beside(-2))
    waitUntil("alice by the giver")(alice.npcInReach == npc)
    alice.acceptQuest(quest)
    waitUntil("the quest hers, on her screen")(alice.questLog.isActive(quest.id))
    assertEquals(Seq(QuestLog.Entry(quest.id, QuestState.Active, 0)), E2EServer.quests(gi, aliceId))
    waitUntil("the HUD saying so")(alice.questNotice.kind == com.gridgame.client.game.Quests.Accepted)

    // Out at a camp: a rat, a blow from dead, shot from a dozen cells off with nothing between
    // them, counts. (Her arrow flies twenty-two cells, and a rat left alone mends: she is put down
    // again for each shot, near where it has strolled to, and made tough for the rats that come.)
    E2EServer.tough(gi, aliceId)
    def shotAt(prey: Player): Position = {
      val there = prey.getPosition
      val spots = for (d <- 11 to 16; (dx, dy) <- Seq((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1), (1, -1), (-1, 1))) yield {
        val k = if (dx != 0 && dy != 0) d * 0.7071 else d.toDouble
        (there.getX + Math.round(dx * k).toInt, there.getY + Math.round(dy * k).toInt)
      }
      def clear(x: Int, y: Int): Boolean = (0 to 40).forall { i =>
        world.isWalkable(Math.round(x + (there.getX - x) * i / 40.0).toInt, Math.round(y + (there.getY - y) * i / 40.0).toInt)
      }
      spots.find { case (x, y) => world.inPlay(x, y) && world.isWalkable(x, y) && clear(x, y) }
        .map { case (x, y) => new Position(x, y) }.getOrElse(die(s"no clear shot at the rat at $there"))
    }
    def kill(camp: Camp): Unit = {
      // First where the camp is in sight and she is out of its reach, so its rats are awake and told
      val wake = (for (r <- 0 to 6; (dx, dy) <- Seq((24 + r, 0), (-24 - r, 0), (0, 24 + r), (0, -24 - r))) yield (camp.x + dx, camp.y + dy))
        .find { case (x, y) => world.isWalkable(x, y) }.map { case (x, y) => new Position(x, y) }
        .getOrElse(die(s"nowhere open 24 cells from the camp at (${camp.x},${camp.y})"))
      E2EServer.putDown(gi, aliceId, wake)
      val prey = E2EServer.mobsNear(gi, camp.x, camp.y).head
      waitUntil("alice told of the rat")(alice.getPlayers.containsKey(prey.getId))
      waitUntil("the rat to fall to an arrow", 30000) {
        if (!prey.isDead) {
          val from = shotAt(prey)
          E2EServer.putDown(gi, aliceId, from)
          waitUntil("alice put down for the shot")(alice.getLocalPosition == from)
          prey.setHealth(1)
          val there = prey.getPosition
          val d = Math.max(1.0, Math.hypot(there.getX - from.getX, there.getY - from.getY))
          alice.shootToward(((there.getX - from.getX) / d).toFloat, ((there.getY - from.getY) / d).toFloat)
          Thread.sleep(700)
        }
        prey.isDead
      }
    }
    // (The quest's rats live in the orchards: a kill of the pastures' geese would count nothing)
    val ratCamps = world.camps.filter(c => CharacterDef.mobNamed(c.mob).id == quest.mob)
    assertTrue("the Citadel's rats have camps enough for the quest", ratCamps.map(_.count).sum >= quest.count)
    kill(ratCamps.head)
    // (One at least: an arrow goes on through the rat it strikes, and three of them kill one that was whole)
    def counted: Int = E2EServer.quests(gi, aliceId).head.progress
    waitUntil("the kill counted, on the server and on her screen")(counted >= 1 && alice.questLog.progress(quest.id) == counted)
    assertTrue(s"no more than the camp has: $counted", counted <= ratCamps.head.count)
    assertTrue(alice.questLog.isActive(quest.id) && !alice.questLog.isReady(quest))
    assertEquals("no kill on her tally for a mob, as before", 0, alice.killCount)
    assertNull("nobody to hand it in to out here", alice.npcInReach)

    // All but the last of them made (on the server: sixty rats is a while), then the last, at another camp
    E2EServer.setQuest(gi, aliceId, quest.id, QuestState.Active, quest.count - 1)
    kill(ratCamps(1))
    waitUntil("every kill made, on her screen")(alice.questLog.isReady(quest))
    waitUntil("and the HUD sending her back")(alice.questNotice.kind == com.gridgame.client.game.Quests.Ready)
    // Not handed in from out here
    alice.turnInQuest(quest)
    waitUntil("the refusal said")(alice.questNotice.kind == com.gridgame.client.game.Quests.TooFar)
    assertTrue(alice.questLog.isActive(quest.id))

    // Back beside him: handed in, and done on both ends
    E2EServer.putDown(gi, aliceId, beside(2))
    waitUntil("alice by the giver again")(alice.npcInReach == npc)
    alice.turnInQuest(quest)
    waitUntil("the quest done, on her screen")(alice.questLog.isDone(quest.id))
    assertEquals(Seq(QuestLog.Entry(quest.id, QuestState.Done, quest.count)), E2EServer.quests(gi, aliceId))
    waitUntil("the HUD saying so")(alice.questNotice.kind == com.gridgame.client.game.Quests.Completed)
    // He has no more for her: asked again, nothing changes
    alice.acceptQuest(quest)
    Thread.sleep(300)
    assertTrue(alice.questLog.isDone(quest.id) && E2EServer.quests(gi, aliceId).head.state == QuestState.Done)
    alice.leaveMatch()
    waitUntil("the world to close")(!gi.isRunning && server.lobbyManager.worldLobby == null)
  }

  /**
   * An escort from a real client, over real sockets, on the zone server inside a server started alone
   * (design/mmo.md, *Escorts*): Nessa taken up in the Citadel, a player of the world on Alice's screen
   * walking with her and no longer waiting at her spot; Bob, arriving in the Citadel, told she is out, her
   * spot empty for him too, and refused her; through the Citadel's west gate into the Necropolis on the
   * same server, Nessa coming out beside her there, and still out for Bob (the central server's word,
   * through its director); and into the Necropolis's town, home: the escort done on both ends, and paid,
   * and Nessa back at her spot in the Citadel for Bob, who takes her.
   */
  @Test def aPlayerTakesATravellerHomeThroughAGate(): Unit = {
    val port = FreePort()
    server = new GameServer(port, zoneLingerMs = 0L)
    val serving = new Thread(() => server.start(), "GameServer")
    serving.setDaemon(true)
    serving.start()

    val (alice, aliceId) = player(s"escort_a$run", port)
    alice.selectCharacter(CharacterId.Ranger.id)
    alice.joinMmo()
    waitUntil("alice in the world")(alice.clientState == ClientState.PLAYING && alice.isPlaced && alice.getWorld.regions.nonEmpty)
    waitUntil("the server to say where it has her")(alice.toldByRange)
    val gi = E2EServer.world(server)
    val world = alice.getWorld
    val nessa = QuestDef.all.find(q => q.isEscort && q.giver.key == "nessa").get
    val spot = world.npc("nessa")
    assertNotNull("Nessa waits in the Citadel, where both ends' maps have her", spot)
    assertEquals(spot, gi.world.npc("nessa"))

    // Taken up beside her spot: walking with her, a player of the world on her screen
    E2EServer.putDown(gi, aliceId, new Position(spot.x + 2, spot.y))
    waitUntil("alice by Nessa")(alice.npcInReach == spot)
    alice.acceptQuest(nessa)
    waitUntil("Nessa walks with her, on her screen")(alice.questLog.isWith(nessa) && alice.escortId != null)
    val walking = E2EServer.escortOf(gi, aliceId)
    assertNotNull(walking)
    assertEquals("the id the server says she goes by", walking.getId, alice.escortId)
    waitUntil("Nessa in her sight")(alice.getPlayers.containsKey(walking.getId))
    assertSame(nessa.giver, Escort.whoIs(alice.escortId))
    assertFalse("no longer waiting where she was, for alice", alice.standsHere(nessa.giver))
    assertNull(alice.npcInReach)

    // Bob comes into the Citadel: told she is out, her spot empty for him too, and refused her
    val (bob, bobId) = player(s"escort_b$run", port)
    bob.selectCharacter(CharacterId.Wizard.id)
    bob.joinMmo()
    waitUntil("bob in the world")(bob.clientState == ClientState.PLAYING && bob.isPlaced && bob.getWorld.regions.nonEmpty)
    E2EServer.putDown(gi, bobId, new Position(spot.x - 2, spot.y))
    waitUntil("bob by her spot")(bob.getLocalPosition == new Position(spot.x - 2, spot.y))
    waitUntil("bob told she is out")(bob.travellerOut(nessa))
    assertFalse(bob.standsHere(nessa.giver))
    assertNull("nobody to talk to there", bob.npcInReach)
    bob.acceptQuest(nessa)
    waitUntil("bob refused her")(bob.questNotice != null && bob.questNotice.kind == com.gridgame.client.game.Quests.Taken)
    assertEquals(QuestState.None, bob.questLog.state(nessa.id))

    // Through the west gate into the Necropolis: she comes too
    val west = world.gate("west")
    assertEquals("necropolis", west.to)
    E2EServer.putDown(gi, aliceId, new Position(west.arriveX, west.arriveY))
    waitUntil("alice by the west gate")(alice.getLocalPosition == new Position(west.arriveX, west.arriveY))
    // (Nessa's fight is hers too at a gate: she has none; she catches up with her by the next look)
    Thread.sleep(300)
    var steps = 0
    while (alice.zoneChange == null && steps < 14) {
      alice.movePlayer(-1, 0)
      Thread.sleep(alice.moveStepIntervalMs + 30L)
      steps += 1
    }
    def placedIn(zone: String): Boolean = {
      val z = alice.zoneChange
      z != null && z.zone == zone && z.placedNs != 0L && alice.isPlaced && alice.onMatchServer
    }
    waitUntil("alice in the Necropolis")(placedIn("necropolis") && alice.getWorld.name == "The Necropolis")
    assertFalse("Nessa gone from the Citadel with her", gi.registry.contains(walking.getId))
    val necro = E2EServer.ownZoneServer(server).zoneInstances.find(_.registry.contains(aliceId)).get
    assertNotSame(gi, necro)
    val there = E2EServer.escortOf(necro, aliceId)
    assertNotNull("Nessa came too", there)
    val at = alice.getLocalPosition
    assertTrue("beside her", Math.hypot(there.getPosition.getX - at.getX, there.getPosition.getY - at.getY) <= 4)
    waitUntil("Nessa beside her on her screen")(alice.escortId == there.getId && alice.getPlayers.containsKey(there.getId))
    assertTrue(alice.questLog.isWith(nessa))
    assertEquals("this zone is the one the client says", "necropolis", alice.zoneHere)
    // Out of the Citadel with her, she is still Alice's there: the central server's word
    Thread.sleep(300)
    assertTrue("still out, for bob", bob.travellerOut(nessa))
    assertFalse(bob.standsHere(nessa.giver))

    // Into the Necropolis's town: Nessa is home, the escort done on both ends, and paid
    val town = alice.getWorld.regions.head
    val middle = (for (r <- 0 to 12; dx <- -r to r; dy <- -r to r) yield new Position(town.x + dx, town.y + dy))
      .find(p => alice.getWorld.isWalkable(p.getX, p.getY)).get
    E2EServer.putDown(necro, aliceId, middle)
    waitUntil("Nessa home, on her screen", 15000)(alice.questLog.isDone(nessa.id))
    assertEquals(QuestState.Done, E2EServer.quests(necro, aliceId).find(_.quest == nessa.id).get.state)
    waitUntil("and paid")(alice.gold == nessa.reward && E2EServer.gold(necro, aliceId) == nessa.reward)
    assertNotNull("her thanks to put up", alice.escortHome)
    // Home, she is nobody's: back at her spot in the Citadel, for Bob, who takes her
    waitUntil("Nessa back at her spot, for bob")(!bob.travellerOut(nessa) && bob.standsHere(nessa.giver) && bob.npcInReach == spot)
    bob.acceptQuest(nessa)
    waitUntil("Nessa walks with bob")(bob.questLog.isWith(nessa) && bob.escortId != null)
    alice.leaveMatch()
    bob.leaveMatch()
    waitUntil("the world to close")(!necro.isRunning && !gi.isRunning && server.lobbyManager.worldLobby == null)
  }

  /**
   * The MMO's gold, over real sockets (design/mmo.md, *Gold*, *The chest*): a mob's lying where it
   * fell until she walks onto it, then hers on both ends; the zone's chest, which she is told nothing
   * of until she is in sight of it, guarded, opened only once its guards are dead, all of it hers; all
   * she carries dropped where she dies, and hers again when she is back to it first; and a quest's pay.
   */
  @Test def aPlayerPicksUpGoldOpensTheZonesChestDiesAndComesBackForIt(): Unit = {
    val port = FreePort()
    server = new GameServer(port, zoneLingerMs = 0L)
    val serving = new Thread(() => server.start(), "GameServer")
    serving.setDaemon(true)
    serving.start()

    val (alice, aliceId) = player(s"gold_a$run", port)
    alice.selectCharacter(CharacterId.Ranger.id)
    alice.joinMmo()
    waitUntil("alice in the world")(alice.clientState == ClientState.PLAYING && alice.isPlaced && alice.getWorld.regions.nonEmpty)
    waitUntil("the server to say where it has her")(alice.toldByRange)
    val gi = E2EServer.world(server)
    val world = alice.getWorld
    assertEquals("she arrives with no gold, on either end", (0, 0), (alice.gold, E2EServer.gold(gi, aliceId)))
    assertEquals("both ends' maps have the same spots for the chest", gi.world.chestSpots, world.chestSpots)
    val (chestId, at, hoard) = E2EServer.chest(gi).getOrElse(die("the Citadel has no chest"))
    assertTrue(s"at one of its map's spots: $at", world.chestSpots.exists(s => s.x == at.getX && s.y == at.getY))
    assertTrue(s"holding $hoard", hoard >= Chest.GoldLeast && hoard <= Chest.GoldMost)
    assertNull("at the hub she is told nothing of it", alice.chest)
    E2EServer.tough(gi, aliceId)
    /** Open ground about `cells` from `from`, along one of the grid's ways. */
    def openBy(from: Position, cells: Int): Position =
      (for (r <- 0 to 6; (dx, dy) <- Seq((cells + r, 0), (-cells - r, 0), (0, cells + r), (0, -cells - r))) yield (from.getX + dx, from.getY + dy))
        .find { case (x, y) => world.isWalkable(x, y) }.map { case (x, y) => new Position(x, y) }
        .getOrElse(die(s"nowhere open $cells cells from $from"))
    def lyingAt(where: Position): Option[Int] = E2EServer.goldLying(gi).collectFirst { case (p, n) if p == where => n }
    def seesGoldAt(where: Position, amount: Int): Boolean =
      alice.goldPiles.values().asScala.exists(p => p.x == where.getX && p.y == where.getY && p.amount == amount)

    // A mob of a camp dies (whatever lives in the map's first camp): its gold lies where it fell, in
    // nobody's purse, and she is told nothing of it from the hub
    val rat = E2EServer.mobsNear(gi, world.camps.head.x, world.camps.head.y).head
    val drop = Gold.droppedBy(rat.getCharacterId)
    assertTrue(drop > 0)
    val fell = rat.getPosition
    E2EServer.kill(gi, rat.getId, aliceId)
    waitUntil("the rat's gold on the ground")(lyingAt(fell).contains(drop))
    Thread.sleep(300)
    assertEquals("nobody's yet: not its killer's", (0, 0), (alice.gold, E2EServer.gold(gi, aliceId)))
    assertTrue(alice.goldPiles.isEmpty)
    // In sight of it: told it lies there
    E2EServer.putDown(gi, aliceId, openBy(fell, 8))
    waitUntil("alice told of the gold")(seesGoldAt(fell, drop))
    assertEquals(0, alice.gold)
    // Walked onto: hers on both ends, and off the ground on both
    E2EServer.putDown(gi, aliceId, fell)
    waitUntil(s"the gold hers (${alice.gold})")(alice.gold == drop)
    assertEquals(drop, E2EServer.gold(gi, aliceId))
    waitUntil("off the ground on her screen")(!seesGoldAt(fell, drop))
    assertTrue("and on the server", lyingAt(fell).isEmpty)
    assertEquals("kept for her renderer: the gain, and the pile seen to go", (1L, 1L), (alice.goldLog.heard, alice.goldGone.heard))
    assertEquals((drop, GoldSource.GROUND), (alice.goldLog.amount(0), alice.goldLog.source(0)))
    assertEquals(com.gridgame.client.game.Gold.TakenByUs, alice.goldGone.source(0))

    // In sight of the chest, out of its guards' reach: told it is there, and how many guard it
    val guards = E2EServer.chestGuards(gi)
    // What lives where the chest stands: the nearest camp's kind, and one more of them than it has
    val like = Chest.guardedLike(world.camps, at.getX, at.getY)
    assertEquals("one more than the nearest camp has", like.count + 1, guards.size)
    assertTrue(s"and of its kind, ${like.mob}", guards.forall(g => CharacterDef.get(g.getCharacterId) eq CharacterDef.mobNamed(like.mob)))
    E2EServer.putDown(gi, aliceId, openBy(at, 24))
    // (the Citadel has a chest in each of its lands at once, and she may have walked through sight of another's
    // on her way: the one she is told of here, and shown, is the one she stands by)
    waitUntil("alice told of the chest")(alice.chest != null && alice.chest.id == chestId)
    assertEquals((chestId, at.getX, at.getY), (alice.chest.id, alice.chest.x, alice.chest.y))
    waitUntil(s"and of its guards (${alice.chest.guards})")(alice.chest.guards == guards.size)
    assertNull("too far to open", alice.chestInReach)
    waitUntil("its guards in her sight")(guards.forall(g => alice.getPlayers.containsKey(g.getId)))

    // Beside it, its guards alive: nothing is asked, the HUD says why, and it stays shut
    val beside = (for (dx <- Seq(1, -1, 2, -2); dy <- Seq(0, 1, -1)) yield (at.getX + dx, at.getY + dy))
      .find { case (x, y) => world.isWalkable(x, y) }.map { case (x, y) => new Position(x, y) }.get
    E2EServer.putDown(gi, aliceId, beside)
    waitUntil("alice by the chest")(alice.chestInReach != null)
    assertTrue(alice.openChest())
    assertEquals(com.gridgame.client.game.Gold.Guarded, alice.goldNotice.kind)
    assertTrue(E2EServer.chestStands(gi, chestId))

    // Its guards dead: she is told there are fewer, then none; what each dropped lies where it fell,
    // and whatever of it fell within her reach is hers a moment later
    guards.foreach(g => E2EServer.kill(gi, g.getId, aliceId))
    waitUntil(s"the chest unguarded on her screen (${alice.chest.guards})")(alice.chest.guards == 0)
    def inHerReach(p: Position): Boolean = Math.hypot(p.getX - beside.getX, p.getY - beside.getY) <= Gold.PickupCells
    waitUntil("the gold in her reach taken")(E2EServer.goldLying(gi).forall { case (p, _) => !inHerReach(p) })
    val had = E2EServer.gold(gi, aliceId)
    // (Its guards are their own kind, the land's the chest stands in, and drop what that kind is worth)
    val each = Gold.droppedBy(guards.head.getCharacterId)
    assertTrue(s"some of the guards' gold, or none, and the first mob's: $had", had >= drop && had <= drop + each * guards.size && (had - drop) % each == 0)
    assertEquals("what she didn't reach still lies there", drop + each * guards.size - had, E2EServer.goldLying(gi).map(_._2).sum)
    waitUntil(s"her count the server's (${alice.gold})")(alice.gold == had)

    // Opened: all of it hers, on both ends, and the chest gone from both
    assertTrue(alice.openChest())
    waitUntil(s"the hoard hers (${alice.gold})")(alice.gold == had + hoard)
    assertEquals(had + hoard, E2EServer.gold(gi, aliceId))
    waitUntil("the chest gone from her screen")(alice.chest == null || alice.chest.id != chestId)
    assertFalse("and from the zone (its other lands' chests stand where they stood)", E2EServer.chestStands(gi, chestId))
    assertTrue("opened in front of her, by her", alice.chestOpened != null && alice.chestOpened.ours && alice.chestOpened.id == chestId)
    waitUntil("the HUD saying so")(alice.goldNotice.kind == com.gridgame.client.game.Gold.Opened)
    assertFalse("nothing to open twice", alice.openChest())

    // She dies there: everything she carried lies where she fell, her purse is empty on both ends,
    // and the HUD says what she dropped
    val rich = had + hoard
    E2EServer.kill(gi, aliceId, guards.head.getId)
    waitUntil(s"her purse empty on her screen (${alice.gold})")(alice.gold == 0)
    assertEquals(0, E2EServer.gold(gi, aliceId))
    assertEquals(Some(rich), lyingAt(beside))
    waitUntil("the HUD saying what she dropped")(alice.goldNotice.kind == com.gridgame.client.game.Gold.Dropped)
    assertEquals(rich, alice.goldNotice.amount)
    waitUntil("and her own gold on the ground in front of her")(seesGoldAt(beside, rich))
    // Back alive at the Citadel, far from it; back to where she fell before anyone else, and it is hers again
    waitUntil("alice alive again", 10000)(!alice.getIsDead && alice.getLocalPosition != beside)
    assertEquals("nothing of it came back with her", 0, alice.gold)
    assertEquals(Some(rich), lyingAt(beside))
    E2EServer.putDown(gi, aliceId, beside)
    waitUntil(s"all of it hers again (${alice.gold})")(alice.gold == rich)
    assertEquals(rich, E2EServer.gold(gi, aliceId))
    assertTrue(lyingAt(beside).isEmpty)

    // And a quest's pay: taken beside its giver, every kill made (on the server), handed in
    val npc = world.npcs.head
    val quest = QuestDef.givenBy(npc.who).head
    E2EServer.putDown(gi, aliceId, new Position(npc.x + 2, npc.y))
    waitUntil("alice by the giver")(alice.npcInReach == npc)
    alice.acceptQuest(quest)
    waitUntil("the quest hers")(alice.questLog.isActive(quest.id))
    E2EServer.setQuest(gi, aliceId, quest.id, QuestState.Active, quest.count)
    alice.turnInQuest(quest)
    waitUntil("the quest done")(alice.questLog.isDone(quest.id))
    waitUntil(s"and paid (${alice.gold})")(alice.gold == rich + quest.reward)
    assertEquals(rich + quest.reward, E2EServer.gold(gi, aliceId))
    alice.leaveMatch()
    waitUntil("the world to close")(!gi.isRunning && server.lobbyManager.worldLobby == null)
  }


  @Test def aPlayerHiresOneOfTheTownsPeopleWhoWalksWithHerSeenByAnotherAndLetsThemGo(): Unit = {
    // design/mmo.md, *Hirelings*: over real sockets, one of the Citadel's people hired for her gold, walking with
    // her as both ends say, seen by Bob as someone's hireling, and let go
    val port = FreePort()
    server = new GameServer(port, zoneLingerMs = 0L)
    val serving = new Thread(() => server.start(), "GameServer")
    serving.setDaemon(true)
    serving.start()
    val (alice, aliceId) = player(s"hire_a$run", port)
    val (bob, bobId) = player(s"hire_b$run", port)
    for (c <- Seq(alice, bob)) { c.selectCharacter(CharacterId.Ranger.id); c.joinMmo() }
    waitUntil("both in the world")(Seq(alice, bob).forall(c =>
      c.clientState == ClientState.PLAYING && c.isPlaced && c.getWorld.regions.nonEmpty))
    val town = E2EServer.world(server)
    E2EServer.earn(town, aliceId, com.gridgame.common.model.Hireling.Price + 100)
    waitUntil("her gold")(alice.gold == com.gridgame.common.model.Hireling.Price + 100)
    // One of the town's people, and Alice put down beside them, where she sees them
    val folk = E2EServer.townsfolk(town).minBy(f => Math.hypot(f.getPosition.getX - town.world.hub.x, f.getPosition.getY - town.world.hub.y))
    def besideThem(): Unit = {
      val at = folk.getPosition
      val spot = (1 to 3).iterator.flatMap(d => Seq((at.getX + d, at.getY), (at.getX - d, at.getY), (at.getX, at.getY + d)))
        .find { case (x, y) => town.world.isWalkable(x, y) }.get
      E2EServer.putDown(town, aliceId, new Position(spot._1, spot._2))
      waitUntil("alice beside them")(alice.getLocalPosition == new Position(spot._1, spot._2) && alice.findPlayer(folk.getId) != null)
    }
    besideThem()
    // Asked as F would: the nearest of the town's people within a talk, hired for its price
    var hired = false
    var tries = 0
    while (!hired && tries < 5) {
      besideThem()
      val near = alice.hireInReach
      if (near != null && Townsfolk.is(near.getId)) {
        assertTrue(alice.hireFolk(near))
        try { waitUntil("hired", 3000)(alice.hasHireling); hired = true } catch { case _: AssertionError => }
      }
      tries += 1
    }
    assertTrue("hired", hired)
    waitUntil("her purse and her hireling, by the server's word")(alice.gold == 100 && alice.party(0) != null && alice.party(0).id != null)
    val them = E2EServer.hirelingOf(town, aliceId)
    assertNotNull(them)
    assertEquals("the id both ends know them by, in the first place of her party", them.getId, alice.party(0).id)
    assertEquals(1, alice.hireCount)
    assertEquals(100, E2EServer.gold(town, aliceId))
    assertTrue(Hireling.is(them.getId))
    assertEquals(com.gridgame.client.game.Gold.Hired, alice.goldNotice.kind)
    waitUntil("alice sees them, wearing the look")(alice.findPlayer(them.getId) != null &&
      alice.findPlayer(them.getId).getCharacterId == them.getCharacterId)
    // Bob, put down near her, sees them as someone's hireling, not his
    E2EServer.putDown(town, bobId, new Position(alice.getLocalPosition.getX + 4, alice.getLocalPosition.getY + 2))
    waitUntil("bob sees them")(bob.findPlayer(them.getId) != null)
    assertFalse(bob.isOurHireling(them.getId))
    assertFalse(bob.hasHireling)
    // Let go: gone on both ends, and from Bob's sight
    assertTrue(alice.dismissHireling(them.getId))
    waitUntil("the hire over for her")(!alice.hasHireling)
    assertEquals(com.gridgame.client.game.Gold.Dismissed, alice.goldNotice.kind)
    waitUntil("gone on the server")(E2EServer.hirelingOf(town, aliceId) == null)
    waitUntil("and from bob's sight")(bob.findPlayer(them.getId) == null)
    assertEquals("the gold spent", 100, alice.gold)
  }
}
