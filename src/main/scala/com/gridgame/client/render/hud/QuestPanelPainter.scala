package com.gridgame.client.render
package hud

import com.gridgame.client.gl.GLFontRenderer
import com.gridgame.client.i18n.{I18n, Messages}
import com.gridgame.common.WorldRegistry
import com.gridgame.common.model.{Escort, QuestDef, QuestState}

/**
 * The quests' two cards (QuestPanel, which lays them out and says what each button does; design/mmo.md,
 * *Quests*), drawn over the HUD in the window's units, in the menus' dark glass:
 *
 *  - **the talk** is against the window's right side, clear of us and whoever we talk to in the
 *    middle of it: their portrait and name, their quest's
 *    name with the gold it pays beside it (a coin and the sum: design/mmo.md, *Gold*), what they say
 *    of it, a well with what is to be killed and how many of how many (an escort's: whom to take home,
 *    and where, and how many gates away, or that they wait for us: *Escorts*), and its buttons, the
 *    main one gold with the key that presses it;
 *  - **the quest log** is in the middle of the window over a light shade: a row for each quest held
 *    (its name, its giver, their zone and what it pays, its kills or "Return to..." or "Completed") and, for one
 *    under way, the button that gives it up, red and asking for its second press.
 *
 * Where the keyboard is, once it has been used, is ringed in sky blue, as in the menu Esc brings up.
 * Its words are made when what it shows changes, and a giver's sentences broken into lines once
 * (TextLines).
 */
private[render] final class QuestPanelPainter(ctx: RenderContext, panel: QuestPanel) {
  import ctx._
  import HudStyle._
  import QuestPanel._

  private val style = new HudStyle(ctx)
  private val lines = new TextLines
  private val LineH = 23f
  private val RewardCoin = 20f
  private val OnGoldR = 0.10f; private val OnGoldG = 0.07f; private val OnGoldB = 0.02f

  // The words every card has, made once
  private var wordsMade = false
  private var sClose, sAccept, sNotNow, sComplete, sLater, sSlay, sCompleted, sAbandon, sAbandonAgain, sLog, sEmpty: String = _
  private var sEscort, sWithYou: String = _
  // The talk's, for the quest and stage they were made for
  private var talkFor: QuestDef = _
  private var talkStage = -1
  private var sName, sRole, sTitle, sBody, sTarget, sPrimary, sSecondary, sReward = ""
  private var sCount = ""; private var countFor = -1
  // The log's rows' words, by quest
  private val titles = new Array[String](QuestDef.Count)
  private val givers = new Array[String](QuestDef.Count)
  private val returns = new Array[String](QuestDef.Count)
  private val counts = new Array[String](QuestDef.Count)
  // An escort's row: where its traveller is taken
  private val homes = new Array[String](QuestDef.Count)
  private val countOf = Array.fill(QuestDef.Count)(-1)
  private var sMore = ""; private var moreFor = -1
  private val measureBody: String => Float = s => fontBody.measureWidth(s)

  private def makeWords(): Unit = {
    if (wordsMade) return
    sClose = Messages.t("Close")
    sAccept = Messages.t("Accept")
    sNotNow = Messages.t("Not now")
    sComplete = Messages.t("Complete quest")
    sLater = Messages.t("Later")
    sSlay = Messages.t("SLAY")
    sCompleted = Messages.t("Completed")
    sAbandon = Messages.t("Abandon")
    sAbandonAgain = Messages.t("Press again")
    sLog = Messages.t("Quest log")
    sEmpty = Messages.t("No quests yet. Look for someone with a ! over their head.")
    sEscort = Messages.t("ESCORT")
    sWithYou = Messages.t("With you")
    wordsMade = true
  }

  // The escort last brought home whose thanks were put up (Quests.Home): each once
  private var homeShown: com.gridgame.client.game.Quests.Home = _

  def draw(screenW: Int, screenH: Int): Unit = {
    // A traveller just brought home: their thanks, as they arrive (design/mmo.md, *Escorts*), unless a
    // card is up already or it was heard long enough ago that they are gone. One heard after the frame's
    // time (the packet thread stamps as a frame is drawn) waits for the next frame, as a gain of gold does
    val home = client.escortHome
    if (home != null && (home ne homeShown)) {
      val age = frameTimeMs - home.atMs
      if (age >= 0) {
        homeShown = home
        if (!panel.isOpen && age < com.gridgame.common.model.Escort.HomeMs) panel.openArrival(home.quest)
      }
    }
    panel.frame(client.npcInReach, client.isMmoMode && !client.getIsDead && !client.inNeitherZone)
    if (!panel.isOpen) return
    makeWords()
    if (panel.isTalk) drawTalk(screenW, screenH) else drawLog(screenW, screenH)
  }

  // ── The talk ───────────────────────────────────────────────────────────

  private def talkWords(): Unit = {
    val q = panel.quest
    val stage = panel.stage
    if ((q eq talkFor) && stage == talkStage) return
    talkFor = q; talkStage = stage
    val who = panel.who
    sName = I18n.npcName(who)
    sRole = I18n.npcRole(who)
    sTitle = I18n.questTitle(q)
    sTarget = if (q.isEscort) Messages.t("{0}, home to {1}", sName, WorldRegistry.mmoZoneTitle(q.to)) else I18n.characterName(q.target)
    sReward = GoldPainter.grouped(q.reward)
    countFor = -1
    stage match {
      case Offer => sBody = I18n.questOffer(q); sPrimary = sAccept; sSecondary = sNotNow
      case Underway => sBody = I18n.questUnderway(q); sPrimary = sClose; sSecondary = ""
      case Ready => sBody = I18n.questReady(q); sPrimary = sComplete; sSecondary = sLater
      // An escort's traveller home: what they say as they come home
      case _ => sBody = if (q.isEscort) I18n.questReady(q) else I18n.questThanks(q); sPrimary = sClose; sSecondary = ""
    }
    // An escort's: how many gates away home is, or that they are with us
    if (q.isEscort) sCount = stage match {
      case Underway => sWithYou
      case _ =>
        val gates = Escort.gatesBetween(q.zone, q.to)
        if (gates == 1) Messages.t("1 gate away") else Messages.t("{0} gates away", gates.toString)
    }
  }

  private def drawTalk(screenW: Int, screenH: Int): Unit = {
    talkWords()
    val q = panel.quest
    val stage = panel.stage
    val contentW = panel.talkWidth(screenW.toFloat) - Pad * 2
    val body = lines.wrap(sBody, contentW, fontBody, measureBody)
    val trayTop = TrayBottom + SlotSize + TrayPadY * 2
    panel.layoutTalk(screenW.toFloat, screenH.toFloat, body.length, LineH, trayTop + 18f)
    val px = panel.panelX; val py = panel.panelY; val pw = panel.panelW; val ph = panel.panelH
    val left = px + Pad

    style.glass(px, py, pw, ph, 16f, 1f, solid = true)
    shapeBatch.strokeRoundedRectSmooth(px, py, pw, ph, 16f, 1.5f, GoldR, GoldG, GoldB, 0.55f, 0.25f)
    // Who we talk to: their portrait in a well, their name and what they are
    style.well(left, panel.headY, HeadH, HeadH, 12f)
    style.bust(panel.who.look.id, left + 4f, panel.headY + 4f, HeadH - 8f)
    beginShapes()
    shapeBatch.strokeLine(left, panel.ruleY, px + pw - Pad, panel.ruleY, 1f, 1f, 1f, 1f, 0.08f)
    // What is to be killed, and how many of how many; an escort's traveller, where home is, and how far
    val oy = panel.objectiveY
    style.well(left, oy, contentW, ObjectiveH, 10f)
    style.bust(if (q.isEscort) q.giver.look.id else q.mob.id, left + 8f, oy + 6f, ObjectiveH - 12f)
    val have = if (stage == Offer) 0 else if (stage == Thanks) q.count else client.questLog.progress(q.id)
    if (!q.isEscort && have != countFor) { countFor = have; sCount = have + " / " + q.count }
    val barX = left + ObjectiveH + 4f; val barW = contentW - ObjectiveH - 18f; val barY = oy + ObjectiveH - 12f
    beginShapes()
    if (!q.isEscort) {
      shapeBatch.fillRoundedRectSmooth(barX, barY, barW, 4f, 2f, 1f, 1f, 1f, 0.10f, 1f, 1f, 1f, 0.10f)
      val share = Math.max(0f, Math.min(1f, have.toFloat / q.count))
      if (share > 0f) {
        val full = have >= q.count
        val r = if (full) GoldR else LeafR; val g = if (full) GoldG else LeafG; val b = if (full) GoldB else LeafB
        shapeBatch.fillRoundedRectSmooth(barX, barY, Math.max(4f, barW * share), 4f, 2f, r, g, b, 1f, r, g, b, 1f)
      }
    }
    button(Primary, gold = true)
    if (panel.hasSecondary) button(Secondary, gold = false)

    beginSprites()
    val nameX = left + HeadH + 14f
    fontMedium.drawText(spriteBatch, sName, nameX, fontMedium.digitsCentredOn(panel.headY + 19f), GoldTextR, GoldTextG, GoldTextB, 1f)
    fontSmall.drawText(spriteBatch, sRole, nameX, fontSmall.digitsCentredOn(panel.headY + 42f), MutedR, MutedG, MutedB, 1f)
    fontMedium.drawText(spriteBatch, sTitle, left, fontMedium.digitsCentredOn(panel.titleY + TitleH / 2f), TextR, TextG, TextB, 1f)
    // What it pays, at the end of its name's line: a coin and the sum, dimmed once it has been paid
    if (q.reward > 0) {
      val paid = stage == Thanks
      val a = if (paid) 0.45f else 1f
      val rw = fontMedium.measureWidth(sReward)
      val rx = left + contentW - rw
      val coin = ItemSprites.coin
      if (coin != null) spriteBatch.draw(coin, rx - RewardCoin - 5f, panel.titleY + (TitleH - RewardCoin) / 2f, RewardCoin, RewardCoin, 1f, 1f, 1f, a)
      fontMedium.drawText(spriteBatch, sReward, rx, fontMedium.digitsCentredOn(panel.titleY + TitleH / 2f), GoldTextR, GoldTextG, GoldTextB, a)
    }
    var i = 0
    while (i < body.length) {
      fontBody.drawText(spriteBatch, body(i), left, fontBody.digitsCentredOn(panel.bodyY + i * LineH + LineH / 2f), BodyR, BodyG, BodyB, 1f)
      i += 1
    }
    val verb = if (q.isEscort) sEscort else sSlay
    fontTiny.drawText(spriteBatch, verb, barX, fontTiny.digitsCentredOn(oy + 13f), MutedR, MutedG, MutedB, 1f)
    fontSmall.drawText(spriteBatch, sTarget, barX + fontTiny.measureWidth(verb) + 8f, fontSmall.digitsCentredOn(oy + 13f), TextR, TextG, TextB, 1f)
    if (q.isEscort && stage != Thanks) {
      // Below what is to be done: how far home is
      fontSmall.drawText(spriteBatch, sCount, barX, fontSmall.digitsCentredOn(oy + 33f), MutedR, MutedG, MutedB, 1f)
    } else if (stage == Thanks)
      fontSmall.drawText(spriteBatch, sCompleted, left + contentW - 14f - fontSmall.measureWidth(sCompleted),
        fontSmall.digitsCentredOn(oy + 13f), LeafR, LeafG, LeafB, 1f)
    else
      fontSmall.drawText(spriteBatch, sCount, left + contentW - 14f - fontSmall.measureWidth(sCount),
        fontSmall.digitsCentredOn(oy + 13f), if (have >= q.count) GoldTextR else TextR, if (have >= q.count) GoldTextG else TextG,
        if (have >= q.count) GoldTextB else TextB, 1f)
    label(Primary, sPrimary, OnGoldR, OnGoldG, OnGoldB, key = "F")
    if (panel.hasSecondary) label(Secondary, sSecondary, TextR, TextG, TextB, key = "Esc")
    else escHint(px + pw - Pad, panel.headY + 14f)
  }

  // ── The log ────────────────────────────────────────────────────────────

  private def rowWords(id: Int): Unit = if (titles(id) == null) {
    val q = QuestDef.get(id)
    titles(id) = I18n.questTitle(q)
    givers(id) = I18n.npcName(q.giver) + "  ·  " + WorldRegistry.mmoZoneTitle(q.zone) + "  ·  " +
      Messages.t("{0} gold", GoldPainter.grouped(q.reward))
    returns(id) = Messages.t("Return to {0}", I18n.npcName(q.giver))
    if (q.isEscort) homes(id) = Messages.t("Home to {0}", WorldRegistry.mmoZoneTitle(q.to))
  }

  private def drawLog(screenW: Int, screenH: Int): Unit = {
    panel.layoutLog(screenW.toFloat, screenH.toFloat)
    val px = panel.panelX; val py = panel.panelY; val pw = panel.panelW; val ph = panel.panelH
    val left = px + Pad
    val contentW = pw - Pad * 2
    val log = client.questLog

    beginShapes()
    shapeBatch.fillRect(0f, 0f, screenW.toFloat, screenH.toFloat, 0.01f, 0.015f, 0.04f, 0.36f)
    style.glass(px, py, pw, ph, 16f, 1f, solid = true)
    shapeBatch.strokeLine(left, panel.ruleY, px + pw - Pad, panel.ruleY, 1f, 1f, 1f, 1f, 0.08f)
    val barW = contentW - AbandonW - 24f
    var i = 0
    while (i < panel.rows) {
      val q = panel.rowQuest(i)
      val ry = panel.rowsY + i * RowH
      rowWords(q.id)
      if (i > 0) shapeBatch.strokeLine(left, ry - 5f, px + pw - Pad, ry - 5f, 1f, 1f, 1f, 1f, 0.05f)
      if (log.state(q.id) == QuestState.Active) {
        // An escort has no kills to count: its row says where its traveller is taken
        if (!q.isEscort) {
          val have = log.progress(q.id)
          if (countOf(q.id) != have) { countOf(q.id) = have; counts(q.id) = have + " / " + q.count }
          val by = ry + RowH - 20f
          shapeBatch.fillRoundedRectSmooth(left, by, barW, 4f, 2f, 1f, 1f, 1f, 0.10f, 1f, 1f, 1f, 0.10f)
          val share = Math.max(0f, Math.min(1f, have.toFloat / q.count))
          if (share > 0f) {
            val full = have >= q.count
            val r = if (full) GoldR else LeafR; val g = if (full) GoldG else LeafG; val b = if (full) GoldB else LeafB
            shapeBatch.fillRoundedRectSmooth(left, by, Math.max(4f, barW * share), 4f, 2f, r, g, b, 1f, r, g, b, 1f)
          }
        }
        abandonButton(AbandonBase + i, panel.abandonArmedOn(i))
      }
      i += 1
    }
    // More than fit: a scroll bar in the margin beside the rows, its thumb where in the log they are
    if (panel.hiddenRows > 0) {
      val total = panel.rows + panel.hiddenRows
      val tx = px + pw - Pad / 2f - 2f
      val ty = panel.rowsY
      val th = panel.rows * RowH - 10f
      val thumbH = Math.max(18f, th * panel.rows / total)
      val thumbY = ty + (th - thumbH) * panel.rowsAbove / Math.max(1, total - panel.rows)
      shapeBatch.fillRoundedRectSmooth(tx, ty, 4f, th, 2f, 1f, 1f, 1f, 0.07f, 1f, 1f, 1f, 0.07f)
      shapeBatch.fillRoundedRectSmooth(tx, thumbY, 4f, thumbH, 2f, 1f, 1f, 1f, 0.38f, 1f, 1f, 1f, 0.38f)
    }
    button(Primary, gold = true)

    beginSprites()
    fontMedium.drawText(spriteBatch, sLog, left, fontMedium.digitsCentredOn(panel.headY + HeadH / 2f), TextR, TextG, TextB, 1f)
    escHint(px + pw - Pad, panel.headY + HeadH / 2f)
    i = 0
    while (i < panel.rows) {
      val q = panel.rowQuest(i)
      val ry = panel.rowsY + i * RowH
      val done = log.state(q.id) == QuestState.Done
      fontBody.drawText(spriteBatch, titles(q.id), left, fontBody.digitsCentredOn(ry + 10f),
        if (done) MutedR else TextR, if (done) MutedG else TextG, if (done) MutedB else TextB, 1f)
      fontTiny.drawText(spriteBatch, givers(q.id), left, fontTiny.digitsCentredOn(ry + 31f), MutedR, MutedG, MutedB, 1f)
      if (done) {
        fontSmall.drawText(spriteBatch, sCompleted, left + contentW - fontSmall.measureWidth(sCompleted),
          fontSmall.digitsCentredOn(ry + 20f), LeafR, LeafG, LeafB, 1f)
      } else {
        val ready = log.isReady(q)
        val words = if (ready) returns(q.id) else if (q.isEscort) homes(q.id) else counts(q.id)
        val r = if (ready) GoldTextR else TextR
        val g = if (ready) GoldTextG else TextG
        val b = if (ready) GoldTextB else TextB
        fontTiny.drawText(spriteBatch, words, left + barW - fontTiny.measureWidth(words), fontTiny.digitsCentredOn(ry + 31f), r, g, b, 1f)
        val armed = panel.abandonArmedOn(i)
        label(AbandonBase + i, if (armed) sAbandonAgain else sAbandon, if (armed) 1f else BerryR, if (armed) 1f else 0.78f,
          if (armed) 1f else 0.80f, key = null, font = fontSmall)
      }
      i += 1
    }
    var below = panel.rowsY + panel.rows * RowH
    if (panel.rows == 0) {
      fontBody.drawText(spriteBatch, sEmpty, px + (pw - fontBody.measureWidth(sEmpty)) / 2f,
        fontBody.digitsCentredOn(panel.rowsY + EmptyH / 2f - 4f), MutedR, MutedG, MutedB, 1f)
      below += EmptyH
    }
    if (panel.hiddenRows > 0) {
      if (moreFor != panel.hiddenRows) { moreFor = panel.hiddenRows; sMore = Messages.t("+{0} more", moreFor.toString) }
      fontTiny.drawText(spriteBatch, sMore, left, fontTiny.digitsCentredOn(below + HintH / 2f), MutedR, MutedG, MutedB, 1f)
    }
    label(Primary, sClose, OnGoldR, OnGoldG, OnGoldB, key = "L")
  }

  // ── Buttons ────────────────────────────────────────────────────────────

  /** A button's shape: the HUD's gold, lit from above, with a darker lip a press closes; or glass. */
  private def button(id: Int, gold: Boolean): Unit = {
    val x = panel.x(id); val w = panel.w(id); val h = panel.h(id)
    val down = panel.pressed == id
    val hot = panel.hover == id && !down
    beginShapes()
    if (gold) {
      val y = panel.y(id) + (if (down) 2f else 0f)
      if (!down) shapeBatch.fillRoundedRectSmooth(x, y + 3f, w, h - 1f, 12f, 0.62f, 0.38f, 0.06f, 1f, 0.62f, 0.38f, 0.06f, 1f)
      val lift = if (hot) 0.04f else 0f
      shapeBatch.fillRoundedRectSmooth(x, y, w, h - (if (down) 2f else 3f), 12f,
        1.0f, 0.88f + lift, 0.48f + lift, 1f,
        0.98f, 0.72f + lift, 0.22f + lift, 1f)
    } else {
      val fill = if (down) 0.16f else if (hot) 0.11f else 0.07f
      shapeBatch.fillRoundedRectSmooth(x, panel.y(id), w, h, 12f, 1f, 1f, 1f, fill, 1f, 1f, 1f, fill)
      shapeBatch.strokeRoundedRectSmooth(x, panel.y(id), w, h, 12f, 1f, 1f, 1f, 1f, 0.16f, 0.10f)
    }
    if (panel.focusVisible && panel.focus == id) focusRing(x, panel.y(id), w, h)
  }

  /** Giving a quest up: red glass, solid red once pressed and waiting for its second press. */
  private def abandonButton(id: Int, armed: Boolean): Unit = {
    val x = panel.x(id); val y = panel.y(id); val w = panel.w(id); val h = panel.h(id)
    beginShapes()
    if (armed) {
      shapeBatch.fillRoundedRectSmooth(x, y, w, h, 10f, 0.86f, 0.20f, 0.27f, 1f, 0.68f, 0.10f, 0.17f, 1f)
      shapeBatch.strokeRoundedRectSmooth(x, y, w, h, 10f, 1f, 1f, 0.55f, 0.6f, 0.9f, 0.6f)
    } else {
      val lift = if (panel.pressed == id) 0.10f else if (panel.hover == id) 0.06f else 0f
      shapeBatch.fillRoundedRectSmooth(x, y, w, h, 10f, 0.26f + lift, 0.05f + lift * 0.4f, 0.09f + lift * 0.4f, 0.85f,
        0.26f + lift, 0.05f + lift * 0.4f, 0.09f + lift * 0.4f, 0.85f)
      shapeBatch.strokeRoundedRectSmooth(x, y, w, h, 10f, 1f, BerryR, BerryG, BerryB, if (panel.hover == id) 0.75f else 0.5f, 0.35f)
    }
    if (panel.focusVisible && panel.focus == id) focusRing(x, y, w, h)
  }

  /** Where the keyboard or a controller is: sky blue, just outside. */
  private def focusRing(x: Float, y: Float, w: Float, h: Float): Unit =
    shapeBatch.strokeRoundedRectSmooth(x - 3f, y - 3f, w + 6f, h + 6f, 13f, 2f, SkyR, SkyG, SkyB, 0.95f, 0.95f)

  /** A button's words in its middle, the key that presses it before them if it has one; made
    * smaller if they would run past its sides (a long translation). */
  private def label(id: Int, words: String, r: Float, g: Float, b: Float, key: String, font: GLFontRenderer = null): Unit = {
    val f = if (font != null) font else fontBody
    val down = if (id == Primary && panel.pressed == id) 2f else 0f
    val cy = panel.y(id) + panel.h(id) / 2f + down - (if (id == Primary) 1.5f else 0f)
    val capW = if (key != null) style.keycapWidth(key, fontTiny) + 8f else 0f
    val room = panel.w(id) - 20f - capW
    val width = f.measureWidth(words)
    val scale = if (width <= room) 1f else room / width
    val x0 = panel.x(id) + (panel.w(id) - capW - width * scale) / 2f
    if (key != null) style.keycap(x0, cy - KeycapH / 2f, key, fontTiny, 0.95f)
    beginSprites()
    if (scale == 1f) f.drawText(spriteBatch, words, x0 + capW, f.digitsCentredOn(cy), r, g, b, 1f)
    else f.drawText(spriteBatch, words, x0 + capW, cy + scale * f.digitsCentredOn(0f), r, g, b, 1f, scale)
  }

  /** "Close" and the key that does it, ending at `right`, on the line through `cy`. */
  private def escHint(right: Float, cy: Float): Unit = {
    val textW = fontSmall.measureWidth(sClose)
    val capW = style.keycapWidth("Esc", fontTiny)
    style.keycap(right - textW - 8f - capW, cy - KeycapH / 2f, "Esc", fontTiny, 0.9f)
    beginSprites()
    fontSmall.drawText(spriteBatch, sClose, right - textW, fontSmall.digitsCentredOn(cy), MutedR, MutedG, MutedB, 1f)
  }
}
