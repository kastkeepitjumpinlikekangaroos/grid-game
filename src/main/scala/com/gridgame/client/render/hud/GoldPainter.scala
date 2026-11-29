package com.gridgame.client.render
package hud

import com.gridgame.client.game.{Gold, GoldLog, Quests}
import com.gridgame.client.i18n.Messages

/**
 * Gold on the MMO's HUD (design/mmo.md, *Gold*, *The chest*), in the HUD's glass (hud/HudStyle):
 *
 *  - **the purse**, under our score: a coin and how much gold we have, lit for a moment as more
 *    comes in;
 *  - **each gain**, rising from where in the world it was earned (where the gold lay, the quest's
 *    giver, the chest) and fading: a coin and `+7`, bigger for a hundred and more (a quest's pay, a
 *    chest's hoard, what someone dropped by dying) ([[drawGains]], drawn with the name plates, over
 *    the finished frame);
 *  - **the prompt**, over the tray, while we stand by the zone's chest with nobody to talk to and no
 *    card up: the key that opens it, or, while a guard of it lives, that it is guarded and by how many;
 *  - **the notice**, under the region's name (under the quests' own, if that is up): a chest opened,
 *    by us with what it held or by someone else, what we dropped by dying, or a request the server
 *    refused.
 *
 * Its words are made when what they say changes, never per frame.
 */
private[render] final class GoldPainter(ctx: RenderContext, panel: QuestPanel) {
  import ctx._
  import HudStyle._
  import GoldPainter._

  private val style = new HudStyle(ctx)

  // The purse's number as last made, and when it last rose
  private var purseFor = -1
  private var sPurse = ""
  // How drunk we are, in a word, for the level it was made for (design/mmo.md, *Taverns*)
  private var drunkFor = -1
  private var sDrunk = ""
  private var roseAt = 0L
  // The prompt's words, for how many guards
  private var promptFor = -2
  private var sPrompt = ""
  private var sOpen: String = _
  // The notice whose words were made last
  private var noticeFor: Gold.Notice = _
  private var sNotice = ""

  // The gains being shown: where in the world, when, what they say, how wide, and whether a big one
  private val gainX = new Array[Int](Gains)
  private val gainY = new Array[Int](Gains)
  private val gainAt = new Array[Long](Gains)
  private val gainText = new Array[String](Gains)
  private val gainBig = new Array[Boolean](Gains)
  private val gainDrift = new Array[Float](Gains)
  private var gainNext = 0
  // The next gain of the client's log to take
  private var read = 0L

  /** Whatever was earned since the last frame, taken off the client's log: shown rising from where
    * it was earned, and the purse lit. One too old to have been seen earned (a frame not drawn for a
    * while) only counts. */
  private def takeGains(): Unit = {
    val log = client.goldLog
    val heard = log.heard
    if (read > heard) read = heard
    if (read < log.oldest) read = log.oldest
    val now = frameTimeMs
    while (read < heard) {
      val at = log.time(read)
      // (One from after this frame's time, which the packet thread stamped as the frame was being
      // drawn, or a scene set for a later frame: next frame's)
      if (at > now + 50L) return
      if (now - at < StaleMs) {
        val i = gainNext
        gainNext = (gainNext + 1) % Gains
        gainX(i) = log.x(read); gainY(i) = log.y(read)
        gainAt(i) = Math.min(at, now)
        gainText(i) = "+" + GoldPainter.grouped(log.amount(read))
        gainBig(i) = log.amount(read) >= BigFrom
        gainDrift(i) = ((read * 37L) % 23L - 11L).toFloat
        roseAt = gainAt(i)
      }
      read += 1
    }
  }

  /**
   * The gains, in the overlay's units over the finished frame (WorldOverlayPainter's, where the
   * name plates and the damage numbers are): each a coin and its number, rising from where it was
   * earned for a second and a half, fading over the last of it.
   */
  def drawGains(): Unit = {
    takeGains()
    val now = frameTimeMs
    val k = overlayScale.toFloat
    val coin = ItemSprites.coin
    var i = 0
    while (i < Gains) {
      val at = gainAt(i)
      if (at != 0L) {
        val age = now - at
        if (age < 0L || age >= GainMs) gainAt(i) = 0L
        else {
          val u = age.toFloat / GainMs
          val big = gainBig(i)
          val font = if (big) fontLarge else fontMedium
          val units = if (big) 24f else 15f
          // A pop as it appears, then steady
          val pop = if (age < 160L) 1.35f - 0.35f * (age / 160f) else 1f
          val scale = pop * units / font.fontSize
          val a = (if (u > 0.7f) 1f - (u - 0.7f) / 0.3f else 1f) * overlayAlpha
          val sx = worldToScreenX(gainX(i), gainY(i)).toFloat * k + gainDrift(i)
          val sy = worldToScreenY(gainX(i), gainY(i)).toFloat * k - 34f - (if (big) 64f else 46f) * (1f - (1f - u) * (1f - u))
          val text = gainText(i)
          val tw = font.measureWidth(text, scale)
          val icon = units * 1.25f * pop
          val x = sx - (tw + icon + 2f) / 2f
          beginSprites()
          if (coin != null) spriteBatch.draw(coin, x, sy + (font.charHeight * scale - icon) / 2f, icon, icon, 1f, 1f, 1f, a)
          font.drawTextOutlinedHeavy(spriteBatch, text, x + icon + 2f, sy, GoldTextR, GoldTextG, GoldTextB, a, scale)
        }
      }
      i += 1
    }
  }

  /** The purse, the prompt and the notice, in the window's units with the rest of the HUD. */
  def draw(screenW: Int, screenH: Int): Unit = {
    drawPurse()
    drawPrompt(screenW, screenH)
    drawNotice(screenW)
  }

  // ── The purse ──────────────────────────────────────────────────────────

  private def drawPurse(): Unit = {
    val gold = client.gold
    if (gold != purseFor) { purseFor = gold; sPurse = GoldPainter.grouped(gold) }
    val lit = Math.max(0f, 1f - (frameTimeMs - roseAt) / LitMs.toFloat)
    val textW = fontBody.measureWidth(sPurse)
    val h = PurseH
    val w = Math.round(12f + CoinSize + 7f + textW + 16f).toFloat
    val x = 16f; val y = PurseTop
    if (lit > 0f) style.tintedGlass(x, y, w, h, h / 2f, GoldR, GoldG, GoldB, 1f)
    else style.glass(x, y, w, h, h / 2f)
    val coin = ItemSprites.coin
    val size = CoinSize * (1f + 0.25f * lit)
    beginSprites()
    if (coin != null) spriteBatch.draw(coin, x + 12f + (CoinSize - size) / 2f, y + (h - size) / 2f, size, size)
    fontBody.drawText(spriteBatch, sPurse, x + 12f + CoinSize + 7f, fontBody.digitsCentredOn(y + h / 2f),
      GoldTextR, GoldTextG, GoldTextB, 1f)
    drawDrunk(x + w + 8f, y)
  }

  /**
   * While we are drunk (design/mmo.md, *Taverns*), a pill beside the purse in the beer's amber: the tavern's mug,
   * rocking, how drunk in a word (tipsy, drunk, smashed) and a pip for each drink still in us, of the most a
   * barkeep pours (filled as the server last said, emptying as each wears off).
   */
  private def drawDrunk(x: Float, y: Float): Unit = {
    val level = client.drunkLevel
    if (level <= com.gridgame.common.model.Tavern.Sober || client.getIsDead) return
    if (level != drunkFor) { drunkFor = level; sDrunk = QuestPanelPainter.drunkWord(level) }
    val drinks = client.drinksInUs(frameTimeMs)
    val most = com.gridgame.common.model.Tavern.MostDrinks
    val h = PurseH
    val textW = fontSmall.measureWidth(sDrunk)
    val pipsW = if (drinks > 0) most * (PipR * 2f + 3f) - 3f + 10f else 0f
    val w = Math.round(10f + MugSize + 6f + textW + pipsW + 14f).toFloat
    style.tintedGlass(x, y, w, h, h / 2f, AmberR, AmberG, AmberB, 0.9f)
    if (drinks > 0) {
      val px = x + 10f + MugSize + 6f + textW + 10f
      var p = 0
      while (p < most) {
        val cx = px + p * (PipR * 2f + 3f) + PipR
        if (p < drinks) shapeBatch.fillOvalSmooth(cx, y + h / 2f, PipR, PipR, AmberR, AmberG, AmberB, 1f)
        else shapeBatch.strokeOvalSmooth(cx, y + h / 2f, PipR - 0.6f, PipR - 0.6f, 1.2f, MutedR, MutedG, MutedB, 0.55f)
        p += 1
      }
    }
    val mug = ItemSprites.mug
    beginSprites()
    if (mug != null) {
      val tilt = Math.sin(frameTimeMs % 2400L / 2400.0 * Math.PI * 2).toFloat * 0.16f
      spriteBatch.drawRotated(mug, x + 10f, y + (h - MugSize) / 2f, MugSize, MugSize, tilt)
    }
    fontSmall.drawText(spriteBatch, sDrunk, x + 10f + MugSize + 6f, fontSmall.digitsCentredOn(y + h / 2f),
      AmberR, AmberG, AmberB, 1f)
  }

  // ── The prompt ─────────────────────────────────────────────────────────

  private def drawPrompt(screenW: Int, screenH: Int): Unit = {
    if (panel.isOpen || client.npcInReach != null) return
    val c = client.chestInReach
    if (c == null) return
    val guarded = c.guards > 0
    if (c.guards != promptFor) {
      promptFor = c.guards
      sPrompt =
        if (c.guards == 1) Messages.t("Guarded: defeat its last guard")
        else if (guarded) Messages.t("Guarded: defeat its {0} guards", Integer.valueOf(c.guards))
        else { if (sOpen == null) sOpen = Messages.t("Open the chest"); sOpen }
    }
    val textW = fontBody.measureWidth(sPrompt)
    val capW = if (guarded) 0f else style.keycapWidth("F", fontSmall) + 10f
    val h = 38f
    val w = Math.round(16f + capW + textW + 18f).toFloat
    val x = Math.round(screenW / 2f - w / 2f).toFloat
    val trayY = screenH - TrayBottom - (SlotSize + TrayPadY * 2)
    val y = Math.round(trayY - 150f).toFloat
    if (guarded) style.tintedGlass(x, y, w, h, h / 2f, BerryR, BerryG, BerryB, 0.9f)
    else {
      style.tintedGlass(x, y, w, h, h / 2f, GoldR, GoldG, GoldB, 0.9f)
      style.keycap(x + 14f, y + (h - KeycapH) / 2f, "F", fontSmall)
    }
    beginSprites()
    fontBody.drawText(spriteBatch, sPrompt, x + 16f + capW, fontBody.digitsCentredOn(y + h / 2f), TextR, TextG, TextB, 1f)
  }

  // ── The notice ─────────────────────────────────────────────────────────

  private def drawNotice(screenW: Int): Unit = {
    val n = client.goldNotice
    if (n == null) return
    val age = frameTimeMs - n.atMs
    if (age < 0 || age >= Gold.NoticeMs) return
    if (n ne noticeFor) { noticeFor = n; sNotice = n.text }
    val a = Math.min(1f, age / 120f) * Math.min(1f, (Gold.NoticeMs - age) / 400f)
    val textW = fontBody.measureWidth(sNotice)
    val h = 38f
    val w = Math.round(textW + 54f).toFloat
    val x = Math.round(screenW / 2f - w / 2f).toFloat
    // Under the quests' notice while that is up: both come at once when a chest is opened on the
    // way back to a quest's giver
    val q = client.questNotice
    val under = q != null && frameTimeMs - q.atMs >= 0 && frameTimeMs - q.atMs < Quests.NoticeMs
    val y = if (under) 62f + h + 6f else 62f
    var r = GoldR; var g = GoldG; var b = GoldB
    if (n.refusal) { r = BerryR; g = BerryG; b = BerryB }
    else if (n.kind == Gold.OpenedByOther) { r = MutedR; g = MutedG; b = MutedB }
    style.tintedGlass(x, y, w, h, h / 2f, r, g, b, 0.9f * a)
    shapeBatch.fillOvalSmooth(x + 22f, y + h / 2f, 5f, 5f, r, g, b, a)
    beginSprites()
    fontBody.drawText(spriteBatch, sNotice, x + 36f, fontBody.digitsCentredOn(y + h / 2f), TextR, TextG, TextB, a)
  }
}

private[render] object GoldPainter {
  /** Where the purse is, under the score's pane (which ends 74 units down), and how tall: the quests'
    * tracker begins under it (QuestPainter.TrackerTop). */
  final val PurseTop = 82f
  final val PurseH = 30f
  final val CoinSize = 20f
  /** The drunk pill's mug, its pips' radius, and the beer's amber it is in (design/mmo.md, *Taverns*). */
  final val MugSize = 26f
  final val PipR = 3.5f
  final val AmberR = 1f; final val AmberG = 0.70f; final val AmberB = 0.20f
  /** How long the purse is lit after gold comes in. */
  final val LitMs = 500L
  /** How many gains are shown at once, how long each rises, and how old one may be and still be shown. */
  final val Gains = 12
  final val GainMs = 1500L
  final val StaleMs = 1200L
  /** A gain from this much up is shown big: a quest's pay, a chest's hoard, what someone dropped by dying. */
  final val BigFrom = 100

  /** A count of gold as it is written: its thousands apart (12,450). */
  def grouped(n: Int): String = Gold.grouped(n)
}
