package com.gridgame.client

import com.gridgame.common.model.CharacterId
import com.gridgame.common.protocol._
import javafx.scene.control.{Button, Label}
import javafx.stage.Stage
import org.junit.Assert._
import org.junit.Test

/**
 * The top bar's MMO button (design/mmo.md) on the real screens, never shown, clicked as a player
 * would: it asks for the world as the character picked, from any page, after the page's own leave
 * (out of the lobby the room is), and holds still; refused, the lobby browser comes up saying why.
 */
class MmoButtonTest {
  private val t = new TestClient(name = "me")

  private def page(show: (ClientMain, Stage) => Unit): Stage = Fx {
    val app = new ClientMain()
    app.client = t.client
    val stage = new Stage()
    show(app, stage)
    stage
  }

  private def mmo(stage: Stage): Button =
    Fx(Fx.all(stage.getScene.getRoot).collectFirst { case b: Button if b.getStyleClass.contains("nav-mmo") => b }.get)

  @Test def itAsksForTheWorldAsTheCharacterPickedAndHoldsStill(): Unit = {
    t.client.selectedCharacterId = CharacterId.Ranger.id
    val stage = page((app, s) => app.showLobbyBrowser(s))
    val b = mmo(stage)
    assertEquals("MMO", Fx(b.getText))
    t.clearSent()
    Fx(b.fire())
    val asked = t.sentLobbyActions
    assertEquals(Seq(LobbyAction.MMO_JOIN), asked.map(_.getAction))
    assertEquals(CharacterId.Ranger.id, asked.head.getCharacterId)
    assertTrue(t.client.isMmoMode)
    assertTrue("pressed once", Fx(b.isDisabled))
  }

  @Test def fromALobbyItLeavesTheLobbyFirst(): Unit = {
    t.lobby(LobbyAction.JOINED, lobbyId = 12)
    val stage = page((app, s) => app.showLobbyRoom(s))
    t.clearSent()
    Fx(mmo(stage).fire())
    assertEquals(Seq(LobbyAction.LEAVE, LobbyAction.MMO_JOIN), t.sentLobbyActions.map(_.getAction))
  }

  @Test def refusedTheLobbyBrowserSaysWhy(): Unit = {
    val stage = page((app, s) => app.showPracticeSetup(s))
    Fx(mmo(stage).fire())
    t.lobby(LobbyAction.ACTION_FAILED, status = LobbyFailure.LOBBY_FULL)
    // The browser comes up on the FX thread, after the refusal's listener asked for it
    val notice = Fx(Fx.all(stage.getScene.getRoot).collect { case l: Label if l.getStyleClass.contains("notice") => l })
    assertEquals(Seq("The world is full. Try again in a while."), notice.filter(l => Fx(l.isVisible)).map(l => Fx(l.getText)))
    assertTrue("as an error", Fx(notice.head.getStyleClass.contains("notice-error")))
    assertTrue(Fx(Fx.labels(stage.getScene.getRoot)).contains("Lobbies"))
    assertFalse(t.client.isMmoMode)
    assertFalse("its button ready again", Fx(mmo(stage).isDisabled))
  }
}
