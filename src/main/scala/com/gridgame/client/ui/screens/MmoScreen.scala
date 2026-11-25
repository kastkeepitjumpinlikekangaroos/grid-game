package com.gridgame.client.ui.screens

import com.gridgame.client.ui.{CharacterSelectionPanel, Icons}
import com.gridgame.client.i18n.Messages

import javafx.geometry.Pos
import javafx.scene.Node
import javafx.scene.layout.{HBox, Priority, Region, VBox}
import javafx.stage.Stage

import com.gridgame.client.ui.Theme._
import com.gridgame.client.ui.Widgets._

/**
 * The MMO's page (design/mmo.md, *Going in, and leaving*): what the world is, the character to go in
 * as, picked in the same panel every match's is, and the way in. The top bar's MMO tab brings it up,
 * and leaving the world comes back to it.
 */
private[client] final class MmoScreen(app: Screens) {
  import app._

  def show(stage: Stage): Unit = {
    switchScreen()

    def point(icon: Node, words: String): HBox = {
      val l = para(words, "body")
      HBox.setHgrow(l, Priority.ALWAYS)
      val r = row(12, icon, l)
      r.setAlignment(Pos.TOP_LEFT)
      r
    }
    val escKeys = row(3, keycap("Esc"))
    escKeys.setMinWidth(Region.USE_PREF_SIZE)

    val enterBtn = button(Messages.t("Enter the World"), "sun", "lg")
    enterBtn.setGraphic(Icons.node(Icons.Globe, 16, Palette.OnGold))
    enterBtn.setMaxWidth(Double.MaxValue)

    val statusLabel = text("", "status")
    statusLabel.setWrapText(true)
    statusLabel.managedProperty().bind(statusLabel.textProperty().isNotEmpty)

    val infoCard = card(
      cardHeader(Messages.t("How it works")),
      point(Icons.node(Icons.Globe, 20, Palette.Sky), Messages.t("A region for every theme of character, each in wide wilds, joined by roads.")),
      point(Icons.node(Icons.MapPin, 20, Palette.Gold), Messages.t("Everyone arrives in the Citadel. Walk through a gatehouse to cross into the next region.")),
      point(Icons.node(Icons.Sword, 20, Palette.Sky), Messages.t("Gates won't let you through within three seconds of a fight. You arrive safe for two seconds, or until you attack.")),
      point(escKeys, Messages.t("Press Esc in game and choose Leave the world to come back here and go in as someone else.")),
      enterBtn, statusLabel)
    infoCard.setMinWidth(340)
    infoCard.setPrefWidth(340)
    infoCard.setMaxWidth(340)
    infoCard.setMaxHeight(Region.USE_PREF_SIZE)

    val charPanel = new CharacterSelectionPanel(
      () => client.selectedCharacterId,
      id => { client.selectedCharacterId = id }
    )
    val charSection = charPanel.createPanel()
    HBox.setHgrow(charSection, Priority.ALWAYS)
    stopCurrentScreen = () => charPanel.stop()

    enterBtn.setOnAction(_ => {
      enterBtn.setDisable(true)
      showStatus(statusLabel, Messages.t("Entering the world..."), Tone.Info)
      // Refused (full, too soon after the last time, or no room to open it): said here, and the way in
      // open again
      enterMmo(stage, reason => {
        enterBtn.setDisable(false)
        showStatus(statusLabel, worldFailureMessage(reason), Tone.Error)
      })
    })

    val columns = new HBox(24, infoCard, charSection)
    columns.setAlignment(Pos.TOP_LEFT)
    val body = new VBox(20,
      Chrome.heading(Messages.t("The Realm"), Messages.t("One open world, shared by everyone online. Pick who you go in as.")),
      columns)

    Chrome.page(app, stage, Chrome.Tab.Mmo, body, maxWidth = 1560).show(stage)
  }
}
