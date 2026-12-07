package com.gridgame.e2e

import com.gridgame.client.game.{ClientState, GameClient}
import com.gridgame.common.Constants
import com.gridgame.common.model._
import com.gridgame.common.world.WorldLoader
import com.gridgame.server.GameServer
import com.gridgame.server.game.{E2EServer, GameInstance}
import org.junit.After
import org.junit.Assert._
import org.junit.Test

import java.util.UUID
import java.util.concurrent.atomic.AtomicReference
import scala.collection.mutable

/**
 * A tavern's pit end to end (design/mmo.md, *The tavern's pit*), over real sockets as `RealNetworkTest` plays the world:
 * a GameServer started alone, its zone server inside it playing the world and its bouts, and three real clients walked
 * into the Citadel's tavern. Alice challenges the room to a duel and Bob takes the other seat; Carol offers odds on Alice
 * and Alice backs herself against them; a fighter's bet on the other side, a challenge while one is on and a bet before
 * the book opens are refused, the gold taken for them given back; the book closes, what nobody backed of Carol's odds
 * comes back to her, and Alice and Bob go to the pit, a bout on the zone server's match slots; Carol watches it, told
 * everyone in it with no player of her own; Alice kills Bob and the bout ends; everyone is back in the tavern a moment
 * later, the book paid out (Alice her stake and what it won, Carol's matched gold gone to her), each purse the same on
 * both ends, and the pit showing who won.
 */
class TavernPitTest {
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

  private def player(name: String, port: Int): (GameClient, UUID) = {
    val c = new GameClient("127.0.0.1", port, WorldData.createEmpty(Constants.GRID_SIZE, Constants.GRID_SIZE), name)
    clients += c
    c.setWorldFileListener(file => c.setWorld(WorldLoader.load("worlds/" + file)))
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

  /** The copy of the Citadel's tavern `id` is in now (a copy closes as its last goes, and opens afresh). */
  private def tavernOf(id: UUID): GameInstance =
    E2EServer.ownZoneServer(server).zoneInstances.find(gi => gi.registry.contains(id) && gi.mapName == "realm/citadel_tavern.json").orNull

  private def refusedFor(c: GameClient, why: Byte, after: Long): Boolean = {
    val n = c.arenaNotice
    n != null && n.atMs >= after && n.word == Arena.Word.Refused && n.why == why
  }

  private def told(c: GameClient, word: Byte, after: Long): Boolean = {
    val n = c.arenaNotice
    n != null && n.atMs >= after && n.word == word
  }

  @Test def aDuelIsChallengedBetOnFoughtWatchedAndPaidOut(): Unit = {
    val port = FreePort()
    server = new GameServer(port, zoneLingerMs = 0L)
    val serving = new Thread(() => server.start(), "GameServer")
    serving.setDaemon(true)
    serving.start()
    val (alice, aliceId) = player(s"pit_a$run", port)
    val (bob, bobId) = player(s"pit_b$run", port)
    val (carol, carolId) = player(s"pit_c$run", port)
    val all = Seq(alice, bob, carol)
    for (c <- all) { c.selectCharacter(CharacterId.Ranger.id); c.joinMmo() }
    waitUntil("all three in the world")(all.forall(c => c.clientState == ClientState.PLAYING && c.isPlaced && c.getWorld.regions.nonEmpty))
    val town = E2EServer.world(server)
    val door = alice.getWorld.gate("tavern")
    def walkIn(c: GameClient, id: UUID): Unit = {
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
      waitUntil("inside the tavern")(c.inTavern && c.isPlaced && c.zoneChange != null && c.zoneChange.placedNs != 0L)
    }
    for ((c, id) <- Seq(alice -> aliceId, bob -> bobId, carol -> carolId)) walkIn(c, id)
    val arenas = E2EServer.arenas(server, bettingMs = 4000L, resultMs = 1500L)
    val tavern = tavernOf(aliceId)
    assertNotNull(tavern)
    assertTrue("all three in one copy of it", tavern.registry.contains(bobId) && tavern.registry.contains(carolId))
    E2EServer.earn(tavern, aliceId, 500)
    E2EServer.earn(tavern, bobId, 500)
    E2EServer.earn(tavern, carolId, 1000)
    waitUntil("their gold")(alice.gold == 500 && bob.gold == 500 && carol.gold == 1000)
    assertTrue("nothing on", alice.arena.isIdle)

    // Alice challenges the room to a duel: everyone in the tavern sees it, her in its first seat
    var t0 = System.currentTimeMillis()
    assertTrue(alice.postChallenge(Arena.Duel))
    waitUntil("the challenge, seen by all")(all.forall { c =>
      val p = c.arena
      p.phase == Arena.Gathering && p.kind == Arena.Duel && p.seats.size == 1 && p.challenger != null &&
        p.challenger.player == aliceId
    })
    // One at a time a tavern: Bob's own refused
    t0 = System.currentTimeMillis()
    assertTrue(bob.postChallenge(Arena.Brawl))
    waitUntil("bob's challenge refused")(refusedFor(bob, Arena.Refusal.Busy, t0))
    // No betting before the seats are taken: Carol's gold is taken for her odds, and given back with the refusal
    t0 = System.currentTimeMillis()
    assertTrue(carol.offerOdds(0, Arena.Evens, 100))
    waitUntil("carol's early odds refused")(refusedFor(carol, Arena.Refusal.Closed, t0))
    waitUntil("carol's gold back")(carol.gold == 1000)

    // Bob takes the other seat: the book opens
    assertTrue(bob.joinChallenge(1))
    waitUntil("the book open")(all.forall(c => c.arena.phase == Arena.Betting && c.arena.seats.size == 2))
    assertEquals(0, alice.arena.sideOf(aliceId))
    assertEquals(1, alice.arena.sideOf(bobId))
    // A fighter bets only on his own side winning: Bob's odds on himself are refused, his gold back
    t0 = System.currentTimeMillis()
    assertTrue(bob.offerOdds(1, Arena.Evens, 100))
    waitUntil("bob's odds on himself refused")(refusedFor(bob, Arena.Refusal.Fighter, t0))
    waitUntil("bob's gold back")(bob.gold == 500)
    // Carol offers evens on Alice, 200 behind it
    t0 = System.currentTimeMillis()
    assertTrue(carol.offerOdds(0, Arena.Evens, 200))
    waitUntil("carol's odds on the book")(told(carol, Arena.Word.Offered, t0) && all.forall(_.arena.offers.size == 1))
    assertEquals(800, carol.gold)
    val offer = alice.arena.offers.head
    assertEquals(carolId, offer.layer)
    assertEquals(200, offer.coverable)
    // Bob can't back Alice; Alice backs herself, 100 to win 100
    t0 = System.currentTimeMillis()
    assertTrue(bob.backOffer(offer.id, 50))
    waitUntil("bob's bet on alice refused")(refusedFor(bob, Arena.Refusal.Fighter, t0))
    t0 = System.currentTimeMillis()
    assertTrue(alice.backOffer(offer.id, 100))
    waitUntil("alice's bet on")(told(alice, Arena.Word.Backed, t0) && all.forall(_.arena.bets.size == 1))
    assertEquals(400, alice.gold)
    waitUntil("bob's gold back again")(bob.gold == 500)
    assertEquals(100, carol.arena.offers.head.coverable)

    // The book closes: what nobody backed of Carol's odds is hers again, and the fighters go to the pit
    waitUntil("the fighters at the bout", 30000)(alice.inBout && bob.inBout && !alice.isWatching && !bob.isWatching)
    waitUntil("carol's unbacked hundred back")(carol.gold == 900)
    waitUntil("the bout under way, and watchable", 30000)(carol.arena.phase == Arena.Fighting && carol.arena.watchable)
    waitUntil("each fighter sees the other in it")(alice.getPlayers.containsKey(bobId) && bob.getPlayers.containsKey(aliceId))
    assertFalse("a bout is no world", alice.isMmoMode)
    val lobby = arenas.boutLobbyOf("citadel_tavern")
    assertNotNull(lobby)
    assertTrue(lobby.isArena)

    // Carol watches it: out of the tavern, told everyone in the bout, no player of her own in it
    assertTrue(carol.watchBout())
    waitUntil("carol watching", 30000)(carol.isWatching && carol.getPlayers.containsKey(aliceId) && carol.getPlayers.containsKey(bobId))
    val zs = E2EServer.ownZoneServer(server)
    val bout = E2EServer.matchOf(zs, aliceId)
    assertNotNull(bout)
    assertTrue(bout.isWatcher(carolId))
    assertFalse("nobody in it", bout.registry.contains(carolId))
    assertNotNull("whom her camera is on", carol.watchedPlayer)

    // Alice kills Bob, seen by Carol, and the bout ends
    E2EServer.kill(bout, bobId, aliceId)
    waitUntil("carol sees alice's kill")(carol.killsOf(aliceId) == 1)
    E2EServer.endMatch(zs, lobby.id)
    waitUntil("the bout's end, shown")(alice.arenaTrip != null && alice.arenaTrip.over)

    // Everyone back in the tavern, in the world again, the book paid out
    waitUntil("all three back in the tavern", 30000)(all.forall(c => c.inTavern && c.isPlaced && c.isMmoMode && c.arenaTrip == null))
    waitUntil("alice paid her stake and what it won")(alice.gold == 600)
    assertEquals("bob had nothing in the book", 500, bob.gold)
    assertEquals("carol's matched hundred is alice's", 900, carol.gold)
    val back = tavernOf(aliceId)
    assertNotNull(back)
    assertEquals(600, E2EServer.gold(back, aliceId))
    assertEquals(500, E2EServer.gold(back, bobId))
    assertEquals(900, E2EServer.gold(back, carolId))
    waitUntil("the pit says who won")(all.forall(c => c.arena.phase == Arena.Settled && c.arena.winner == 0))
    waitUntil("alice told she won, carol that she lost")(
      alice.arenaNotice != null && alice.arenaNotice.word == Arena.Word.Won && alice.arenaNotice.net == 100 &&
        carol.arenaNotice != null && carol.arenaNotice.word == Arena.Word.Lost)
    // A new challenge may be posted at once
    assertTrue(bob.postChallenge(Arena.Duel))
    waitUntil("bob's challenge")(all.forall(c => c.arena.phase == Arena.Gathering && c.arena.challenger != null &&
      c.arena.challenger.player == bobId))
  }
}
