package com.gridgame.client

import com.gridgame.client.game.ClientState
import com.gridgame.common.model._
import com.gridgame.common.protocol._
import org.junit.Assert._
import org.junit.Test

/**
 * Asking for the MMO's world (design/mmo.md) as the client does it: one MMO_JOIN carrying the
 * character selected; MMO mode on from the asking (so the match that starts is the world's: no clock,
 * R ready) and off with the lobby browser, a lobby or practice; and the world's JOINED and
 * GAME_STARTING taking the client into the match as any match's do, wherever the server puts it.
 * Played on a zone server: one inside the server we are logged in to is reached as that server is;
 * its connection lost while we play, we ask to go in again (once in a while at most), stay in the
 * match's window, and the chat says why once we are in again; refused, we are out, to the browser.
 */
class GameClientMmoTest {
  private val t = new TestClient()
  private val c = t.client
  private var closed = 0
  c.lobbyClosedListener = () => closed += 1

  /** In the world, at (21, 17). */
  private def inTheWorld(): Unit = {
    c.joinMmo()
    t.lobby(LobbyAction.JOINED, lobbyId = 40, status = 1)
    t.startMatch(spawn = (21, 17))
    t.clearSent()
  }

  @Test def askingForTheWorldSendsOneJoinAsTheCharacterSelected(): Unit = {
    c.selectedCharacterId = CharacterId.Vampire.id
    c.joinMmo()
    val asked = t.sentLobbyActions
    assertEquals(Seq(LobbyAction.MMO_JOIN), asked.map(_.getAction))
    assertEquals(CharacterId.Vampire.id, asked.head.getCharacterId)
    assertEquals(t.id, asked.head.getPlayerId)
    assertTrue(c.isMmoMode)
    assertFalse(c.isPracticeMode)
  }

  @Test def theWorldStartsAsAMatchDoesWhereverTheServerPutsUs(): Unit = {
    c.joinMmo()
    t.lobby(LobbyAction.JOINED, lobbyId = 40, status = 1)
    t.startMatch(spawn = (21, 17))
    assertEquals(ClientState.PLAYING, c.clientState)
    assertTrue(c.isMmoMode)
    assertTrue(c.isPlaced)
    assertEquals((21, 17), t.at)
  }

  @Test def aZoneServerInsideTheServerWeAreLoggedInToIsReachedAsThatServerIs(): Unit = {
    // 0.0.0.0: the zone server inside the one we logged in to (MatchServer.SameHostAsCentral), by
    // whatever name or address we reached that one
    val any = java.net.InetAddress.getByName("0.0.0.0")
    assertEquals("game.example.org", com.gridgame.client.game.MatchConnection.hostFor(any, "game.example.org"))
    assertEquals("192.168.1.20", com.gridgame.client.game.MatchConnection.hostFor(any, "192.168.1.20"))
    // Any other address is where to go
    val there = java.net.InetAddress.getByName("10.1.2.3")
    assertEquals("10.1.2.3", com.gridgame.client.game.MatchConnection.hostFor(there, "game.example.org"))
  }

  @Test def losingTheWorldsServerAsksToGoInAgainAndTheChatSaysWhyOnceIn(): Unit = {
    inTheWorld()
    t.join(java.util.UUID.randomUUID(), 22, 17)
    assertEquals(1, c.getPlayers.size)
    c.lostTheMatchServer(true)
    assertEquals("asked to go in again, as the character selected", Seq(LobbyAction.MMO_JOIN), t.sentLobbyActions.map(_.getAction))
    assertEquals("the window stays up: not out of the match", ClientState.PLAYING, c.clientState)
    assertEquals("nor told the lobby closed", 0, closed)
    assertTrue(c.isMmoMode)
    assertTrue("nothing kept of where we were", c.getPlayers.isEmpty)
    assertFalse("nowhere until the world places us again", c.isPlaced)

    // In again, at the hub: the world starts afresh, and the chat says why
    t.startMatch(spawn = (40, 41))
    assertEquals(ClientState.PLAYING, c.clientState)
    assertEquals((40, 41), t.at)
    val lines = c.chatMessages.toArray.toSeq.map(_.asInstanceOf[Array[AnyRef]](2).asInstanceOf[String])
    assertEquals(Seq("Lost the connection to the world: back at the hub"), lines)

    // ...once: the next match says nothing of it
    t.startMatch(spawn = (40, 41))
    assertTrue(c.chatMessages.isEmpty)
  }

  @Test def refusedGoingBackInIsOutOfTheWorldToTheBrowser(): Unit = {
    inTheWorld()
    c.lostTheMatchServer(true)
    t.lobby(LobbyAction.ACTION_FAILED, status = LobbyFailure.SERVER_FULL)
    assertEquals(ClientState.LOBBY_BROWSER, c.clientState)
    assertFalse(c.isMmoMode)
    assertEquals("the window told to come down", 1, closed)
  }

  @Test def lostAgainAsSoonIsOutOfTheWorldAndAMatchsServerLostIsAsEver(): Unit = {
    inTheWorld()
    c.lostTheMatchServer(true)
    t.startMatch(spawn = (40, 41))
    t.clearSent()
    // Dropped again within moments: not round and round, out
    c.lostTheMatchServer(true)
    assertEquals("the lobby told we left", Seq(LobbyAction.LEAVE), t.sentLobbyActions.map(_.getAction))
    assertEquals(ClientState.LOBBY_BROWSER, c.clientState)
    assertEquals(1, closed)

    // A match's server lost (not the world's): out, as it always was
    val m = new TestClient()
    var mClosed = 0
    m.client.lobbyClosedListener = () => mClosed += 1
    m.lobby(LobbyAction.JOINED)
    m.startMatch(spawn = (5, 5))
    m.clearSent()
    m.client.lostTheMatchServer(true)
    assertEquals(Seq(LobbyAction.LEAVE), m.sentLobbyActions.map(_.getAction))
    assertEquals(ClientState.LOBBY_BROWSER, m.client.clientState)
    assertEquals(1, mClosed)
  }

  @Test def itIsForgottenWithTheLobbyBrowserALobbyOrPractice(): Unit = {
    c.joinMmo(); c.returnToLobbyBrowser()
    assertFalse(c.isMmoMode)
    c.joinMmo(); c.createLobby("mine", 0, 5)
    assertFalse(c.isMmoMode)
    c.joinMmo(); c.joinLobby(3)
    assertFalse(c.isMmoMode)
    c.joinMmo(); c.startPractice()
    assertFalse(c.isMmoMode)
    assertTrue(c.isPracticeMode)
  }
}
