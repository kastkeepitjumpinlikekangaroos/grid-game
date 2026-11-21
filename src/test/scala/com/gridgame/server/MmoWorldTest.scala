package com.gridgame.server

import com.gridgame.common.WorldRegistry
import com.gridgame.common.model._
import com.gridgame.common.protocol._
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
 * The MMO's world (design/mmo.md) through GameServer as clients drive it: the first to ask opens it,
 * everyone after arrives in the same one while it runs, each at its hub and told of everyone there
 * as everyone there is told of them; it has no opening, no end and no clock, and R is ready at once;
 * a death brings a player back in the region they fell in; nobody is let in from a lobby or past its
 * seats, it is listed nowhere, and the last to leave closes it. Its match is begun, not started, as
 * the end-to-end tests' are, so nothing ticks but what the test ticks.
 */
class MmoWorldTest {
  import ServerTestKit.server

  server.launcher.startMatch = _.begin()

  private var seq = 0
  private def nextSeq(): Int = { seq += 1; seq }
  private val clients = mutable.Buffer[Client]()

  private class Client(val name: String) {
    val id: UUID = UUID.randomUUID()
    val channel = new EmbeddedChannel()
    server.sessions.channelToPlayer.put(channel, id) // as a login binds it
    send(new PlayerJoinPacket(nextSeq(), id, new Position(1, 1), 0xFF3366CC, name))
    clients += this

    def send(p: Packet): Unit = server.handleIncomingPacket(p, channel, null)

    def enter(charId: Byte = CharacterId.Wizard.id): Unit =
      send(new LobbyActionPacket(nextSeq(), id, Packet.getCurrentTimestamp, LobbyAction.MMO_JOIN, 0.toShort,
        0.toByte, 0.toByte, 0.toByte, 0.toByte, 0.toByte, "", charId))

    def leave(): Unit = send(new LobbyActionPacket(nextSeq(), id, LobbyAction.LEAVE))

    def received(): Seq[Packet] =
      Iterator.continually(channel.readOutbound[ByteBuf]()).takeWhile(_ != null).map(ServerTestKit.decode).toSeq

    def lobby: Lobby = server.lobbyManager.getPlayerLobby(id)
    def world: GameInstance = { val l = lobby; if (l == null) null else l.gameInstance }
    def player: Player = world.registry.get(id)
  }

  private def failure(packets: Seq[Packet]): Option[Byte] =
    packets.collectFirst { case l: LobbyActionPacket if l.getAction == LobbyAction.ACTION_FAILED => l.getLobbyStatus }

  private def joinsOf(packets: Seq[Packet]): Seq[PlayerJoinPacket] = packets.collect { case j: PlayerJoinPacket => j }

  // Whoever is still in the world leaves it, so the next test opens a world of its own
  @After def leaveTheWorld(): Unit = clients.foreach(c => if (c.lobby != null) c.leave())

  @Test def theFirstToArriveOpensTheWorldAndIsPutInItsHub(): Unit = {
    val ann = new Client("ann")
    ann.enter(CharacterId.Gladiator.id)
    val lobby = ann.lobby
    assertNotNull("in the world's lobby", lobby)
    assertTrue(lobby.isMmo)
    assertEquals(LobbyStatus.IN_GAME, lobby.status)
    val gi = ann.world
    assertTrue("a world that doesn't end", gi.persistent)
    assertTrue(gi.isRunning)
    assertTrue(gi.worldFile.endsWith(WorldRegistry.MmoWorld))
    val p = ann.player
    assertEquals("as the character asked for", CharacterId.Gladiator.id, p.getCharacterId)
    assertTrue(s"at the hub: ${p.getPosition}", gi.world.hub.contains(p.getPosition.getX, p.getPosition.getY))
    assertTrue("on one of its spawn points", gi.world.spawnPoints.exists(s => s.getX == p.getPosition.getX && s.getY == p.getPosition.getY))

    // Told, in this order: the lobby, the match starting (which takes the client into its window),
    // which match, the map, and where they were put
    val got = ann.received()
    def at(what: String)(f: PartialFunction[Packet, Boolean]): Int = {
      val i = got.indexWhere(p => f.applyOrElse(p, (_: Packet) => false))
      assertTrue(s"$what in ${got.map(_.getType)}", i >= 0)
      i
    }
    val joined = at("JOINED") { case l: LobbyActionPacket => l.getAction == LobbyAction.JOINED }
    val starting = at("GAME_STARTING") { case l: LobbyActionPacket => l.getAction == LobbyAction.GAME_STARTING }
    val info = at("MATCH_INFO") { case e: GameEventPacket => e.getEventType == GameEvent.MATCH_INFO }
    val map = at("WORLD_INFO") { case w: WorldInfoPacket => w.getWorldFile == WorldRegistry.MmoWorld }
    val own = at("their own join") { case j: PlayerJoinPacket => j.getPlayerId == ann.id }
    assertTrue(s"in order: $joined $starting $info $map $own", joined < starting && starting < info && info < map && map < own)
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
    ann.received()
    gi.syncTimer()
    assertFalse("no clock told", ann.received().exists {
      case e: GameEventPacket => e.getEventType == GameEvent.TIME_SYNC
      case _ => false
    })
  }

  @Test def everyoneAfterArrivesInTheSameWorldAndEachIsToldOfTheOther(): Unit = {
    val ann = new Client("ann")
    ann.enter()
    ann.received()
    val bob = new Client("bob")
    bob.enter(CharacterId.Vampire.id)
    assertSame("the one world", ann.world, bob.world)
    assertSame(ann.lobby, bob.lobby)
    assertEquals(2, ann.world.registry.getAll.size)

    // Bob is sent Ann where she stands, and Ann told where Bob was put, and as whom
    val a = ann.player
    val annToBob = joinsOf(bob.received()).find(_.getPlayerId == ann.id)
    assertTrue("Bob is told of Ann", annToBob.isDefined)
    assertEquals((a.getPosition.getX, a.getPosition.getY), (annToBob.get.getPosition.getX, annToBob.get.getPosition.getY))
    val b = bob.player
    val bobToAnn = joinsOf(ann.received()).find(_.getPlayerId == bob.id)
    assertTrue("Ann is told of Bob", bobToAnn.isDefined)
    assertEquals((b.getPosition.getX, b.getPosition.getY), (bobToAnn.get.getPosition.getX, bobToAnn.get.getPosition.getY))
    assertEquals(CharacterId.Vampire.id, bobToAnn.get.getCharacterId)

    // Both at the hub, and not on top of each other: it has spawn points enough to keep them apart
    val hub = ann.world.world.hub
    assertTrue(hub.contains(b.getPosition.getX, b.getPosition.getY))
    assertTrue(s"${a.getPosition} and ${b.getPosition}",
      Math.hypot(a.getPosition.getX - b.getPosition.getX, a.getPosition.getY - b.getPosition.getY) >= Arrivals.ApartCells)
  }

  @Test def aDeathBringsThePlayerBackInTheRegionTheyFellIn(): Unit = {
    val ann = new Client("ann")
    ann.enter()
    val gi = ann.world
    val w = gi.world
    val p = ann.player
    def region(name: String): Region = w.regions.find(_.name == name).get
    def dieAt(x: Int, y: Int): Position = {
      p.setPosition(new Position(x, y))
      p.setHealth(0)
      assertTrue(p.isDead)
      gi.respawn(ann.id)
      assertFalse("alive again", p.isDead)
      p.getPosition
    }
    val tundra = region("The Tundra")
    val back = dieAt(tundra.x + 20, tundra.y - 10)
    assertTrue(s"in the Tundra again: $back", tundra.contains(back.getX, back.getY))
    // In the wilderness, the region nearest where they fell: south of the Citadel, nearer the Dunes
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
    assertEquals(1, ann.world.registry.getAll.size)
  }

  @Test def leavingTellsTheRestAndTheLastToLeaveClosesIt(): Unit = {
    val ann = new Client("ann")
    ann.enter()
    val bob = new Client("bob")
    bob.enter()
    val lobby = ann.lobby
    val gi = ann.world
    ann.received()

    bob.leave()
    assertNull(bob.lobby)
    assertNull("out of the world", gi.registry.get(bob.id))
    assertTrue("Ann is told", ann.received().exists { case l: PlayerLeavePacket => l.getPlayerId == bob.id; case _ => false })
    assertTrue("the world goes on for Ann", gi.isRunning)

    ann.leave()
    assertFalse("the last to leave closes it", gi.isRunning)
    assertNull(server.lobbyManager.getLobby(lobby.id))
    assertNull(server.lobbyManager.worldLobby)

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

  @Test def aSeatIsHeldOnlyByThoseInTheWorld(): Unit = {
    // A disconnect is a leave: the seat goes with the player, and with the last the world
    val ann = new Client("ann")
    ann.enter()
    val gi = ann.world
    server.handleDisconnect(ann.channel)
    assertNull(gi.registry.get(ann.id))
    assertFalse(gi.isRunning)
  }
}
