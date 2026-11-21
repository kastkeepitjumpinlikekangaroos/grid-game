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
 */
class GameClientMmoTest {
  private val t = new TestClient()
  private val c = t.client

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
