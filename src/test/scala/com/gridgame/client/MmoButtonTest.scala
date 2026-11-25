package com.gridgame.client

import com.gridgame.common.model.CharacterId
import com.gridgame.common.protocol._
import javafx.scene.Node
import javafx.scene.control.{Button, Label}
import javafx.scene.layout.StackPane
import javafx.stage.Stage
import org.junit.Assert._
import org.junit.Test

/**
 * The way into the MMO's world (design/mmo.md, *Going in, and leaving*) on the real screens, never shown,
 * clicked as a player would: the top bar's MMO tab brings up the world's page from any page, after the
 * page's own leave (out of the lobby the room is), and asks for nothing; the page's character panel
 * picks who to go in as, and Enter the World asks for the world as them, once; refused, the page says
 * why and its way in is open again.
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

  private def root(stage: Stage): Node = Fx(stage.getScene.getRoot)

  private def mmo(stage: Stage): Button =
    Fx(Fx.all(root(stage)).collectFirst { case b: Button if b.getStyleClass.contains("nav-mmo") => b }.get)

  private def enter(stage: Stage): Button =
    Fx(Fx.all(root(stage)).collectFirst { case b: Button if b.getText == "Enter the World" => b }.get)

  /** The character panel's cell for `name`: a clickable pane holding its portrait and name. */
  private def cell(stage: Stage, name: String): StackPane = Fx(Fx.all(root(stage)).collectFirst {
    case l: Label if l.getText == name && l.getParent != null && l.getParent.getParent.isInstanceOf[StackPane] &&
      l.getParent.getParent.getOnMouseClicked != null => l.getParent.getParent.asInstanceOf[StackPane]
  }.get)

  private def onTheWorldsPage(stage: Stage): Boolean = Fx(Fx.labels(root(stage))).contains("The Realm")

  @Test def theTabBringsUpTheWorldsPageAndAsksForNothing(): Unit = {
    val stage = page((app, s) => app.showLobbyBrowser(s))
    val b = mmo(stage)
    assertEquals("MMO", Fx(b.getText))
    t.clearSent()
    Fx(b.fire())
    assertTrue("the world's page", onTheWorldsPage(stage))
    assertTrue("its tab lit", Fx(mmo(stage).getStyleClass.contains("nav-tab-active")))
    assertTrue("a character to pick", Fx(Fx.labels(root(stage))).contains("Wizard"))
    assertTrue(s"nothing asked: ${t.sentLobbyActions.map(_.getAction)}", t.sentLobbyActions.isEmpty)
    assertFalse(t.client.isMmoMode)
  }

  @Test def itGoesInAsTheCharacterPickedOnItsPageAndHoldsStill(): Unit = {
    t.client.selectedCharacterId = CharacterId.Ranger.id
    val stage = page((app, s) => app.showMmo(s))
    Fx(Fx.click(cell(stage, "Wizard")))
    assertEquals(CharacterId.Wizard.id, t.client.selectedCharacterId)
    t.clearSent()
    val b = enter(stage)
    Fx(b.fire())
    val asked = t.sentLobbyActions
    assertEquals(Seq(LobbyAction.MMO_JOIN), asked.map(_.getAction))
    assertEquals("as the character picked", CharacterId.Wizard.id, asked.head.getCharacterId)
    assertTrue(t.client.isMmoMode)
    assertTrue("pressed once", Fx(b.isDisabled))
    Fx(b.fire())
    assertEquals(1, t.sentLobbyActions.size)
  }

  @Test def itStartsOnTheCharacterLastPicked(): Unit = {
    t.client.selectedCharacterId = CharacterId.Ranger.id
    val stage = page((app, s) => app.showMmo(s))
    t.clearSent()
    Fx(enter(stage).fire())
    assertEquals(CharacterId.Ranger.id, t.sentLobbyActions.head.getCharacterId)
  }

  @Test def fromALobbyItLeavesTheLobbyFirst(): Unit = {
    t.lobby(LobbyAction.JOINED, lobbyId = 12)
    val stage = page((app, s) => app.showLobbyRoom(s))
    t.clearSent()
    Fx(mmo(stage).fire())
    assertEquals(Seq(LobbyAction.LEAVE), t.sentLobbyActions.map(_.getAction))
    assertTrue(onTheWorldsPage(stage))
    Fx(enter(stage).fire())
    assertEquals(Seq(LobbyAction.LEAVE, LobbyAction.MMO_JOIN), t.sentLobbyActions.map(_.getAction))
  }

  @Test def refusedThePageSaysWhyAndItsWayInIsOpenAgain(): Unit = {
    val stage = page((app, s) => app.showPracticeSetup(s))
    Fx(mmo(stage).fire())
    Fx(enter(stage).fire())
    t.lobby(LobbyAction.ACTION_FAILED, status = LobbyFailure.LOBBY_FULL)
    // Said on the FX thread, after the refusal's listener asked for it
    val status = Fx(Fx.all(root(stage)).collect { case l: Label if l.getStyleClass.contains("status") => l })
    assertEquals(Seq("The world is full. Try again in a while."), status.filter(l => Fx(l.isVisible) && Fx(l.getText).nonEmpty).map(l => Fx(l.getText)))
    assertTrue("still on the world's page", onTheWorldsPage(stage))
    assertFalse(t.client.isMmoMode)
    assertFalse("its way in open again", Fx(enter(stage).isDisabled))
    // And in again, refused or not
    t.clearSent()
    Fx(enter(stage).fire())
    assertEquals(Seq(LobbyAction.MMO_JOIN), t.sentLobbyActions.map(_.getAction))
  }
}
