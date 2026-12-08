package com.gridgame.client

import com.gridgame.common.protocol._
import javafx.scene.control.Button
import javafx.stage.Stage
import org.junit.Assert._
import org.junit.Test

/**
 * The ranked queue's page (client/ui/screens `RankedQueueScreen`), built from a GameClient and clicked as a player would,
 * never shown: a mode picked (free-for-all first) and Find Match asking the queue for it as the character selected, the
 * other modes no longer to be picked while it searches; what the queue says of itself shown (how many wait, for how
 * long, our rating); Leave Queue leaving it and the page as it was; and the match history asked for as it opens, for the
 * rating it shows.
 */
class RankedQueueScreenTest {
  private val t = new TestClient(name = "me")
  private val c = t.client

  private def page(): Stage = Fx {
    val app = new ClientMain()
    app.client = c
    val stage = new Stage()
    app.showRankedQueue(stage)
    stage
  }

  private def buttons(stage: Stage): Seq[Button] = Fx(Fx.all(stage.getScene.getRoot).collect { case b: Button => b })
  private def button(stage: Stage, text: String): Button = buttons(stage).find(_.getText == text).get
  /** A mode's card, by its name (the words on it). */
  private def mode(stage: Stage, name: String): Button =
    Fx(buttons(stage).find(b => b.getStyleClass.contains("option") && Fx.labels(b.getGraphic).contains(name)).get)
  private def queued: Seq[RankedQueuePacket] = t.sent.collect { case q: RankedQueuePacket => q }
  private def labels(stage: Stage): Seq[String] = Fx(Fx.labels(stage.getScene.getRoot))

  @Test def aModeIsPickedAndFindMatchQueuesForItAsTheCharacterSelected(): Unit = {
    c.selectedCharacterId = com.gridgame.common.model.CharacterId.Samurai.id
    val stage = page()
    assertTrue("its rating is asked for as it opens", t.sent.exists {
      case h: MatchHistoryPacket => h.getAction == MatchHistoryAction.QUERY; case _ => false })
    assertTrue("free-for-all picked to begin with", Fx(mode(stage, "FFA (8 Players)").getStyleClass.contains("option-selected")))
    Fx(mode(stage, "1v1 Duel").fire())
    assertTrue(Fx(mode(stage, "1v1 Duel").getStyleClass.contains("option-selected")))
    assertFalse(Fx(mode(stage, "FFA (8 Players)").getStyleClass.contains("option-selected")))
    Fx(button(stage, "Find Match").fire())
    assertTrue(c.isInRankedQueue)
    assertEquals((RankedQueueAction.QUEUE_JOIN, RankedQueueMode.DUEL, com.gridgame.common.model.CharacterId.Samurai.id),
      (queued.last.getAction, queued.last.getMode, queued.last.getCharacterId))
    // Searching: the others can't be picked, and Find Match has made way for Leave Queue
    assertTrue(Fx(mode(stage, "Teams (3v3)").isDisabled))
    assertFalse(Fx(mode(stage, "1v1 Duel").isDisabled))
    assertFalse(Fx(button(stage, "Find Match").isVisible))
    assertTrue(Fx(button(stage, "Leave Queue").isVisible))
  }

  @Test def whatTheQueueSaysIsShownAndLeaveQueueLeavesIt(): Unit = {
    val stage = page()
    Fx(button(stage, "Find Match").fire())
    t.receive(new RankedQueuePacket(1, t.id, Packet.getCurrentTimestamp, RankedQueueAction.QUEUE_STATUS, 0.toByte,
      queueSize = 5.toByte, elo = 1234.toShort, waitTimeSeconds = 42))
    Fx(()) // what the listener handed the FX thread runs first
    val shown = labels(stage)
    assertTrue(shown.toString, shown.contains("Players in queue: 5"))
    assertTrue(shown.contains("Wait time: 42s"))
    assertTrue(shown.contains("1234"))
    Fx(button(stage, "Leave Queue").fire())
    assertFalse(c.isInRankedQueue)
    assertEquals(RankedQueueAction.QUEUE_LEAVE, queued.last.getAction)
    assertTrue("the page as it was", Fx(button(stage, "Find Match").isVisible))
  }
}
