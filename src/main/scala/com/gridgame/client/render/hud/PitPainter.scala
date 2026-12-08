package com.gridgame.client.render
package hud

import com.gridgame.client.game.{ArenaShown, Pits}
import com.gridgame.client.gl.GLFontRenderer
import com.gridgame.client.i18n.{I18n, Messages}
import com.gridgame.common.WorldRegistry
import com.gridgame.common.model.{Arena, CharacterDef}

/**
 * A tavern's pit on the HUD (design/mmo.md, *The tavern's pit*; client/game `Pits`, render `PitPanel`), in the menus'
 * dark glass:
 *
 *  - **the pane**, top and middle while we are in a tavern: THE PIT, what is on (nothing, a challenge filling, the
 *    book open, a fight, its result) with its time, and the key that brings up its card (B);
 *  - **the card** (`PitPanel` lays it out and says what each button does), where the talk stands, against the
 *    window's right side: the challenge's seats, what can be done about it now by its phase (challenge the room;
 *    join, leave a seat, call it off, begin; the book's offers with Back or Take off, our stake, odds of our own and
 *    Offer; Watch), what we have in the book, our purse and Close;
 *  - **the book's word to us**, a notice in gold (good news) or berry (a refusal, a loss) for a few seconds;
 *  - **at a bout**: watching, a pill naming whom the camera is on and the keys that change it; and as it ends,
 *    whoever won and that we go back to the tavern in a moment, over the scoreboard the renderer holds up.
 *
 * Its words are made when the pit, the notice or a second of a countdown changes, never per frame.
 */
private[render] final class PitPainter(ctx: RenderContext, panel: PitPanel) {
  import ctx._
  import HudStyle._
  import PitPanel._

  private val style = new HudStyle(ctx)
  private val Coin = 18f

  // Made once
  private var wordsMade = false
  private var sPit, sClose, sJoin, sJoinBlue, sJoinRed, sLeaveSeat, sCallOff, sBegin, sOffer, sBack, sTakeOff, sWatch,
    sChallenge, sStake, sNoOffers, sKey, sVs: String = _
  private val kindWords = new Array[String](3)

  // Made as the pit or a second of its countdown changes
  private var paneFor = -1; private var paneSecond = -1L
  private var sPaneHead = ""; private var sPaneLine = ""
  private var cardFor = -1; private var cardSecond = -1L
  private var sCardLine = ""; private var sResult = ""; private var sBook = ""; private var sPurse = ""; private var purseFor = -1
  private var sStakeAmount = ""; private var stakeFor = -1
  private var sSide = ""; private var sideFor = -1; private var sideVersion = -1
  private var sOdds = ""; private var oddsFor = -1
  private val seatWords = new Array[String](Arena.seatsOf(Arena.Brawl))
  private val rowWords = new Array[String](ShownOffers)
  private val rowCovers = new Array[String](ShownOffers)
  private var sMoreOffers = ""
  // The status line drawn by itself (a bout fighting, and the phases without buttons), made as the pit or the
  // second its clock shows changes, not every frame the card is up
  private var statusOf: ArenaShown = _
  private var statusVersion = -1; private var statusSecond = -1L; private var statusArena = -1
  private var sStatus = ""
  // The notice's
  private var noticeFor: Pits.Notice = _
  private var sNotice = ""
  // A bout's
  private var watchingFor: java.util.UUID = _
  private var sWatching = ""
  private var sWatchKeys = ""
  private var sBackSoon = ""

  private def makeWords(): Unit = if (!wordsMade) {
    wordsMade = true
    sPit = Messages.t("THE PIT")
    sClose = Messages.t("Close")
    sJoin = Messages.t("Join")
    sJoinBlue = Messages.t("Join Blue")
    sJoinRed = Messages.t("Join Red")
    sLeaveSeat = Messages.t("Leave seat")
    sCallOff = Messages.t("Call it off")
    sBegin = Messages.t("Begin")
    sOffer = Messages.t("Offer")
    sBack = Messages.t("Bet")
    sTakeOff = Messages.t("Take off")
    sWatch = Messages.t("Watch the fight")
    sChallenge = Messages.t("Challenge the room:")
    sStake = Messages.t("Your stake")
    sNoOffers = Messages.t("No odds offered yet")
    sKey = Messages.t("The pit")
    sVs = Messages.t("vs")
    kindWords(0) = Pits.kindText(Arena.Duel)
    kindWords(1) = Pits.kindText(Arena.Teams)
    kindWords(2) = Pits.kindText(Arena.Brawl)
    sWatchKeys = Messages.t("A / D: another fighter   Esc: leave")
    sBackSoon = Messages.t("Back to the tavern in a moment")
  }

  private def clockOf(ms: Long): String = QuestPanelPainter.clock((ms + 999) / 1000)

  /** What the pit's state comes to, in a line: who is fighting, how long is left of its phase. */
  private def statusLine(p: ArenaShown, nowMs: Long): String = {
    val left = clockOf(p.msLeft(nowMs))
    p.phase match {
      case Arena.Idle => Messages.t("No fight on: challenge the room")
      case Arena.Gathering =>
        val c = p.challenger
        Messages.t("{0} challenges the room: {1} seated, {2} to fill", if (c != null) c.name else "?", p.seats.size.toString, left)
      case Arena.Betting => Messages.t("Bets close in {0}", left)
      case Arena.Starting => Messages.t("The fighters go to the pit")
      case Arena.Fighting => Messages.t("Fighting: {0} left", left)
      case Arena.Settled => if (p.winner >= 0) Messages.t("{0} won!", p.sideName(p.winner)) else Messages.t("No winner: every bet back")
      case _ => ""
    }
  }

  /** [[statusLine]] now, made again only when what it says can change (its clock counts whole seconds up:
    * clockOf), so that the card makes nothing in a frame that changes none of it. */
  private def statusNow(p: ArenaShown): String = {
    val second = (p.msLeft(frameTimeMs) + 999) / 1000
    if ((p ne statusOf) || p.version != statusVersion || second != statusSecond || client.arenaVersion != statusArena) {
      statusOf = p; statusVersion = p.version; statusSecond = second; statusArena = client.arenaVersion
      sStatus = statusLine(p, frameTimeMs)
    }
    sStatus
  }

  // ── The pane ───────────────────────────────────────────────────────────

  /** The pane at the top of the window, in a tavern; and the book's word to us under it. */
  def drawPane(screenW: Int, screenH: Int): Unit = {
    if (!client.inTavern) return
    makeWords()
    val p = client.arena
    val second = p.msLeft(frameTimeMs) / 1000
    if (p.version != paneFor || second != paneSecond || client.arenaVersion != paneVersion) {
      paneFor = p.version; paneSecond = second; paneVersion = client.arenaVersion
      sPaneHead = if (p.isIdle) sPit else s"$sPit  ·  ${kindWords(Math.max(0, Math.min(2, p.kind)))}"
      sPaneLine = statusLine(p, frameTimeMs)
    }
    val y = 62f + (if (client.wantedByTown) 44f else 0f)
    val headW = fontSmall.measureWidth(sPaneHead)
    val lineW = fontBody.measureWidth(sPaneLine)
    val capW = style.keycapWidth("B", fontTiny)
    val keyW = capW + 8f + fontSmall.measureWidth(sKey)
    val w = Math.round(Math.max(headW + 30f + keyW, lineW) + 40f).toFloat
    val h = 56f
    val x = Math.round(screenW / 2f - w / 2f).toFloat
    style.glass(x, y, w, h, 14f, 0.95f)
    beginShapes()
    shapeBatch.strokeRoundedRectSmooth(x, y, w, h, 14f, 1.2f, GoldR, GoldG, GoldB, 0.45f, 0.2f)
    style.keycap(x + w - 20f - keyW, y + 17f - KeycapH / 2f, "B", fontTiny, 0.95f)
    beginSprites()
    fontSmall.drawText(spriteBatch, sPaneHead, x + 20f, fontSmall.digitsCentredOn(y + 17f), GoldTextR, GoldTextG, GoldTextB, 1f)
    fontSmall.drawText(spriteBatch, sKey, x + w - 20f - keyW + capW + 8f, fontSmall.digitsCentredOn(y + 17f), MutedR, MutedG, MutedB, 1f)
    fontBody.drawText(spriteBatch, sPaneLine, x + 20f, fontBody.digitsCentredOn(y + 39f), TextR, TextG, TextB, 1f)
    drawNotice(screenW, y + h + 8f)
  }
  private var paneVersion = -1

  /** The book's last word to us, for a few seconds, at `y`. */
  def drawNotice(screenW: Int, y: Float): Unit = {
    val n = client.arenaNotice
    if (n == null || frameTimeMs - n.atMs > Pits.NoticeMs || frameTimeMs < n.atMs) return
    makeWords()
    if (n ne noticeFor) { noticeFor = n; sNotice = n.text(client.arena) }
    if (sNotice.isEmpty) return
    val textW = fontBody.measureWidth(sNotice)
    val h = 36f
    val w = Math.round(textW + 54f).toFloat
    val x = Math.round(screenW / 2f - w / 2f).toFloat
    val (r, g, b) = if (n.bad) (BerryR, BerryG, BerryB) else (GoldR, GoldG, GoldB)
    style.tintedGlass(x, y, w, h, h / 2f, r, g, b, 0.9f)
    shapeBatch.fillOvalSmooth(x + 22f, y + h / 2f, 5f, 5f, r, g, b, 1f)
    beginSprites()
    fontBody.drawText(spriteBatch, sNotice, x + 36f, fontBody.digitsCentredOn(y + h / 2f), TextR, TextG, TextB, 1f)
  }

  // ── The card ───────────────────────────────────────────────────────────

  /** The card, while it is up and we are in a tavern (it is put away otherwise). */
  def drawCard(screenW: Int, screenH: Int): Unit = {
    if (!panel.isOpen) return
    if (!client.inTavern || client.getIsDead) { panel.close(); return }
    makeWords()
    val p = client.arena
    val me = client.getLocalPlayerId
    val trayTop = TrayBottom + SlotSize + TrayPadY * 2
    panel.layout(p, me, screenW.toFloat, screenH.toFloat, trayTop + 18f)
    cardWords(p)
    val px = panel.panelX; val py = panel.panelY; val pw = panel.panelW; val ph = panel.panelH
    val left = px + Pad
    val right = px + pw - Pad
    style.glass(px, py, pw, ph, 16f, 1f, solid = true)
    beginShapes()
    shapeBatch.strokeRoundedRectSmooth(px, py, pw, ph, 16f, 1.5f, GoldR, GoldG, GoldB, 0.55f, 0.25f)
    shapeBatch.strokeLine(left, panel.seatsY - 6f, right, panel.seatsY - 6f, 1f, 1f, 1f, 1f, 0.08f)
    if (!p.isIdle) shapeBatch.strokeLine(left, panel.actionsY - 6f, right, panel.actionsY - 6f, 1f, 1f, 1f, 1f, 0.06f)
    shapeBatch.strokeLine(left, panel.footY - 6f, right, panel.footY - 6f, 1f, 1f, 1f, 1f, 0.08f)

    // The buttons, gold where they are the thing to do
    var id = 0
    while (id < ControlCount) { if (panel.has(id)) button(id, gold = isGold(id, p)); id += 1 }

    beginSprites()
    // Its head: THE PIT and the tavern, and how it stands
    val tavern = if (client.zoneHere != null) WorldRegistry.mmoZoneTitle(client.zoneHere) else ""
    fontMedium.drawText(spriteBatch, sPit, left, fontMedium.digitsCentredOn(panel.headY + 14f), GoldTextR, GoldTextG, GoldTextB, 1f)
    fitted(fontSmall, tavern, left + fontMedium.measureWidth(sPit) + 12f, panel.headY + 14f,
      right - left - fontMedium.measureWidth(sPit) - 12f, MutedR, MutedG, MutedB)
    fitted(fontBody, sCardLine, left, panel.headY + 38f, right - left, TextR, TextG, TextB)

    // The seats
    drawSeats(p, left, right)

    // What can be done now
    p.phase match {
      case Arena.Idle | Arena.Settled =>
        var y = panel.actionsY
        if (p.phase == Arena.Settled) {
          fitted(fontBody, sResult, left, y + LineH / 2f, right - left, GoldTextR, GoldTextG, GoldTextB)
          y += LineH
        }
        fontSmall.drawText(spriteBatch, sChallenge, left, fontSmall.digitsCentredOn(y + LineH / 2f), MutedR, MutedG, MutedB, 1f)
        var k = 0
        while (k < 3) { label(KindBase + k, kindWords(k), OnGoldR, OnGoldG, OnGoldB); k += 1 }
      case Arena.Gathering =>
        fontSmall.drawText(spriteBatch, Messages.t("Take a seat:"), left, fontSmall.digitsCentredOn(panel.actionsY + LineH / 2f),
          MutedR, MutedG, MutedB, 1f)
        if (panel.has(JoinBase)) label(JoinBase, if (p.kind == Arena.Teams) sJoinBlue else sJoin, OnGoldR, OnGoldG, OnGoldB)
        if (panel.has(JoinBase + 1)) label(JoinBase + 1, sJoinRed, OnGoldR, OnGoldG, OnGoldB)
        if (panel.has(Unseat)) label(Unseat, sLeaveSeat, TextR, TextG, TextB)
        if (panel.has(CallOff)) label(CallOff, sCallOff, BerryR, BerryG, BerryB)
        if (panel.has(Begin)) label(Begin, sBegin, OnGoldR, OnGoldG, OnGoldB)
      case Arena.Betting => drawBook(p, left, right)
      case Arena.Fighting =>
        fitted(fontBody, statusNow(p), left, panel.actionsY + LineH / 2f, right - left, BodyR, BodyG, BodyB)
        if (panel.has(Watch)) label(Watch, sWatch, OnGoldR, OnGoldG, OnGoldB)
      case _ =>
        fitted(fontBody, statusNow(p), left, panel.actionsY + LineH / 2f, right - left, BodyR, BodyG, BodyB)
    }

    // What we have in the book, our purse, and Close
    fitted(fontSmall, sBook, left, panel.bookY + LineH / 2f, right - left, BodyR, BodyG, BodyB)
    val fy = panel.footY + ButtonH / 2f
    val coin = ItemSprites.coin
    if (coin != null) spriteBatch.draw(coin, left, fy - 10f, 20f, 20f)
    fontMedium.drawText(spriteBatch, sPurse, left + 27f, fontMedium.digitsCentredOn(fy), GoldTextR, GoldTextG, GoldTextB, 1f)
    label(Close, sClose, TextR, TextG, TextB, key = "Esc")
  }

  private def isGold(id: Int, p: ArenaShown): Boolean =
    (id >= KindBase && id < KindBase + 3) || (id >= JoinBase && id < JoinBase + 2) || id == Begin || id == OfferButton ||
      id == Watch || (id >= RowBase && id < RowBase + ShownOffers && {
        val o = p.offerOf(panel.offerOnRow(id - RowBase))
        o != null && !o.layer.equals(client.getLocalPlayerId)
      })

  /** The card's words, made as the pit, our purse, the choosers or a second of its countdown change. */
  private def cardWords(p: ArenaShown): Unit = {
    val second = p.msLeft(frameTimeMs) / 1000
    if (p.version != cardFor || second != cardSecond || client.arenaVersion != cardVersion || panel.rows != cardRows ||
        panel.hiddenOffers != cardHidden) {
      cardFor = p.version; cardSecond = second; cardVersion = client.arenaVersion
      cardRows = panel.rows; cardHidden = panel.hiddenOffers
      sCardLine = if (p.isIdle) statusLine(p, frameTimeMs) else s"${kindWords(Math.max(0, Math.min(2, p.kind)))}  ·  ${statusLine(p, frameTimeMs)}"
      sResult = if (p.phase == Arena.Settled) statusLine(p, frameTimeMs) else ""
      // The seats' names, with each one's character
      var i = 0
      while (i < seatWords.length) { seatWords(i) = null; i += 1 }
      p.seats.foreach { s =>
        if (s.seat >= 0 && s.seat < seatWords.length) {
          val look = if (CharacterDef.isKnown(s.character)) s" (${I18n.characterName(CharacterDef.get(s.character))})" else ""
          val mark = if (s.goneFromIt) Messages.t(" (gone)") else ""
          seatWords(s.seat) = s.name + look + mark
        }
      }
      // What we have in the book
      val me = client.getLocalPlayerId
      val staked = p.betsOf(me).map(_.stake.toLong).sum
      val toWin = p.betsOf(me).map(_.profit.toLong).sum
      val laid = p.offersOf(me).map(o => o.posted.toLong).sum
      sBook =
        if (staked == 0 && laid == 0) Messages.t("Nothing of yours in the book")
        else Messages.t("In the book: {0} staked to win {1}; {2} behind your odds", GoldPainter.grouped(staked.toInt),
          GoldPainter.grouped(toWin.toInt), GoldPainter.grouped(laid.toInt))
      // Each offer's row: whose, what odds on whom, and how much it still covers
      i = 0
      while (i < ShownOffers) {
        val o = if (i < panel.rows) p.offerOf(panel.offerOnRow(i)) else null
        if (o != null) {
          rowWords(i) = Messages.t("{0}: {1} on {2}", if (o.layer.equals(me)) Messages.t("You") else o.name,
            Pits.oddsText(o.odds), p.sideName(o.side))
          rowCovers(i) = Messages.t("covers {0}", GoldPainter.grouped(o.coverable))
        } else { rowWords(i) = ""; rowCovers(i) = "" }
        i += 1
      }
      sMoreOffers = if (panel.hiddenOffers > 0) Messages.t("+{0} more", panel.hiddenOffers.toString) else ""
      sideVersion = -1
    }
    val gold = client.gold
    if (gold != purseFor) { purseFor = gold; sPurse = GoldPainter.grouped(gold) }
    if (panel.stake != stakeFor) { stakeFor = panel.stake; sStakeAmount = GoldPainter.grouped(panel.stake) }
    if (panel.side != sideFor || sideVersion != p.version) { sideFor = panel.side; sideVersion = p.version; sSide = p.sideName(panel.side) }
    if (panel.odds != oddsFor) { oddsFor = panel.odds; sOdds = Pits.oddsText(panel.odds) }
  }
  private var cardVersion = -1
  private var cardRows = -1; private var cardHidden = -1

  private def drawSeats(p: ArenaShown, left: Float, right: Float): Unit = {
    if (p.isIdle) return
    val y0 = panel.seatsY
    if (p.kind == Arena.Duel) {
      val a = if (seatWords(0) != null) seatWords(0) else Messages.t("(open)")
      val b = if (seatWords(1) != null) seatWords(1) else Messages.t("(open)")
      val half = (right - left) / 2f
      fitted(fontBody, a, left, y0 + LineH / 2f, half - 20f, TextR, TextG, TextB)
      fontSmall.drawText(spriteBatch, sVs, left + half - fontSmall.measureWidth(sVs) / 2f, fontSmall.digitsCentredOn(y0 + LineH / 2f),
        GoldTextR, GoldTextG, GoldTextB, 1f)
      fitted(fontBody, b, left + half + 20f, y0 + LineH / 2f, half - 20f, TextR, TextG, TextB)
    } else {
      val half = (right - left) / 2f
      var i = 0
      while (i < 6) {
        val col = if (p.kind == Arena.Teams) i / 3 else i % 2
        val row = if (p.kind == Arena.Teams) i % 3 else i / 2
        val words = if (seatWords(i) != null) seatWords(i) else Messages.t("(open)")
        val (r, g, b) =
          if (seatWords(i) == null) (FaintR, FaintG, FaintB)
          else if (p.kind == Arena.Teams) (if (col == 0) (SkyR, SkyG, SkyB) else (BerryR, BerryG, BerryB))
          else (TextR, TextG, TextB)
        fitted(fontSmall, words, left + col * half, y0 + row * LineH + LineH / 2f, half - 10f, r, g, b)
        i += 1
      }
    }
  }

  /** The book open: its offers, our stake, odds of our own. */
  private def drawBook(p: ArenaShown, left: Float, right: Float): Unit = {
    fontSmall.drawText(spriteBatch, Messages.t("Odds on offer:"), left, fontSmall.digitsCentredOn(panel.actionsY + LineH / 2f),
      MutedR, MutedG, MutedB, 1f)
    val me = client.getLocalPlayerId
    var i = 0
    while (i < panel.rows) {
      val o = p.offerOf(panel.offerOnRow(i))
      if (o != null && rowWords(i) != null) {
        val ry = panel.offersY + i * OfferRowH
        val textRight = panel.x(RowBase + i) - 12f
        val coversW = fontTiny.measureWidth(rowCovers(i))
        fitted(fontSmall, rowWords(i), left, ry + OfferRowH / 2f, textRight - left - coversW - 10f,
          if (o.layer.equals(me)) GoldTextR else TextR, if (o.layer.equals(me)) GoldTextG else TextG, if (o.layer.equals(me)) GoldTextB else TextB)
        fontTiny.drawText(spriteBatch, rowCovers(i), textRight - coversW, fontTiny.digitsCentredOn(ry + OfferRowH / 2f), MutedR, MutedG, MutedB, 1f)
        val mine = o.layer.equals(me)
        label(RowBase + i, if (mine) sTakeOff else sBack, if (mine) TextR else OnGoldR, if (mine) TextG else OnGoldG,
          if (mine) TextB else OnGoldB, font = fontSmall)
      }
      i += 1
    }
    if (panel.rows == 0)
      fontSmall.drawText(spriteBatch, sNoOffers, left, fontSmall.digitsCentredOn(panel.offersY + LineH / 2f), FaintR, FaintG, FaintB, 1f)
    if (panel.hiddenOffers > 0) {
      fontTiny.drawText(spriteBatch, sMoreOffers, left, fontTiny.digitsCentredOn(panel.offersY + panel.rows * OfferRowH + SmallH / 2f),
        MutedR, MutedG, MutedB, 1f)
    }
    // Our stake: − amount +
    val sy = panel.stakeY + ChooserH / 2f
    fontSmall.drawText(spriteBatch, sStake, left, fontSmall.digitsCentredOn(sy), MutedR, MutedG, MutedB, 1f)
    val amountX = panel.x(StakeDown) + ChooserW
    val aw = fontMedium.measureWidth(sStakeAmount)
    fontMedium.drawText(spriteBatch, sStakeAmount, amountX + (AmountW - aw) / 2f, fontMedium.digitsCentredOn(sy),
      if (panel.stake > client.gold) BerryR else GoldTextR, if (panel.stake > client.gold) BerryG else GoldTextG,
      if (panel.stake > client.gold) BerryB else GoldTextB, 1f)
    label(StakeDown, "−", TextR, TextG, TextB)
    label(StakeUp, "+", TextR, TextG, TextB)
    // Odds of our own: ‹ side › ‹ odds › Offer
    val ly = panel.layY + ChooserH / 2f
    val sideMid = (panel.x(SideDown) + panel.x(SideUp) + ChooserW) / 2f
    val oddsMid = (panel.x(OddsDown) + panel.x(OddsUp) + ChooserW) / 2f
    val room = panel.x(SideUp) - panel.x(SideDown) - ChooserW - 6f
    centredText(fontSmall, sSide, sideMid, ly, room, TextR, TextG, TextB)
    centredText(fontSmall, sOdds, oddsMid, ly, room, GoldTextR, GoldTextG, GoldTextB)
    label(SideDown, "‹", TextR, TextG, TextB)
    label(SideUp, "›", TextR, TextG, TextB)
    label(OddsDown, "‹", TextR, TextG, TextB)
    label(OddsUp, "›", TextR, TextG, TextB)
    label(OfferButton, sOffer, OnGoldR, OnGoldG, OnGoldB, font = fontSmall)
  }

  // ── At a bout ──────────────────────────────────────────────────────────

  /** At a bout: watching, whom the camera is on and the keys (`over` false: under the scoreboard); as it ends, who won
    * and that we go back soon (`over` true: over the scoreboard it holds up, at its foot). */
  def drawBout(screenW: Int, screenH: Int, over: Boolean): Unit = {
    val trip = client.arenaTrip
    if (trip == null || !trip.inBout) return
    makeWords()
    if (over) {
      if (trip.over) {
        // Who won, by the bout's final standings as its end told them (made once a trip: GameClient.boutWinnerWords)
        projection = com.gridgame.client.gl.Matrix4.orthographic(0f, screenW.toFloat, screenH.toFloat, 0f)
        pill(screenW, screenH - ScoreboardPainter.BottomClear - 76f, client.boutWinnerWords, sBackSoon, GoldR, GoldG, GoldB)
      }
      return
    }
    val y = 62f
    if (trip.watching && !trip.over) {
      val w = client.watchedPlayer
      val id = if (w != null) w.getId else null
      if (id != watchingFor) {
        watchingFor = id
        sWatching = if (w != null) Messages.t("WATCHING  {0} ({1})", w.getName, I18n.characterName(CharacterDef.get(w.getCharacterId)))
          else Messages.t("WATCHING")
      }
      pill(screenW, y, sWatching, sWatchKeys, SkyR, SkyG, SkyB)
    }
  }

  /** A pill in the middle of the window's top at `y`: a line, and a smaller one under it, tinted. */
  private def pill(screenW: Int, y: Float, head: String, line: String, r: Float, g: Float, b: Float): Unit = {
    val w = Math.round(Math.max(fontMedium.measureWidth(head), fontSmall.measureWidth(line)) + 44f).toFloat
    val h = 52f
    val x = Math.round(screenW / 2f - w / 2f).toFloat
    style.tintedGlass(x, y, w, h, 14f, r, g, b, 0.95f)
    beginSprites()
    fontMedium.drawText(spriteBatch, head, x + (w - fontMedium.measureWidth(head)) / 2f, fontMedium.digitsCentredOn(y + 17f), TextR, TextG, TextB, 1f)
    fontSmall.drawText(spriteBatch, line, x + (w - fontSmall.measureWidth(line)) / 2f, fontSmall.digitsCentredOn(y + 38f), BodyR, BodyG, BodyB, 1f)
  }

  // ── Buttons and words ──────────────────────────────────────────────────

  private val OnGoldR = 0.10f; private val OnGoldG = 0.07f; private val OnGoldB = 0.02f

  private def button(id: Int, gold: Boolean): Unit = {
    val x = panel.x(id); val y0 = panel.y(id); val w = panel.w(id); val h = panel.h(id)
    val down = panel.pressed == id
    val hot = panel.hover == id && !down
    beginShapes()
    if (gold) {
      val y = y0 + (if (down) 2f else 0f)
      if (!down) shapeBatch.fillRoundedRectSmooth(x, y + 3f, w, h - 1f, 10f, 0.62f, 0.38f, 0.06f, 1f, 0.62f, 0.38f, 0.06f, 1f)
      val lift = if (hot) 0.04f else 0f
      shapeBatch.fillRoundedRectSmooth(x, y, w, h - (if (down) 2f else 3f), 10f,
        1.0f, 0.88f + lift, 0.48f + lift, 1f, 0.98f, 0.72f + lift, 0.22f + lift, 1f)
    } else {
      val fill = if (down) 0.16f else if (hot) 0.11f else 0.07f
      shapeBatch.fillRoundedRectSmooth(x, y0, w, h, 10f, 1f, 1f, 1f, fill, 1f, 1f, 1f, fill)
      shapeBatch.strokeRoundedRectSmooth(x, y0, w, h, 10f, 1f, 1f, 1f, 1f, 0.16f, 0.10f)
    }
    if (panel.focusVisible && panel.focus == id) {
      shapeBatch.strokeRoundedRectSmooth(x - 3f, y0 - 3f, w + 6f, h + 6f, 13f, 2f, SkyR, SkyG, SkyB, 0.95f, 0.95f)
    }
  }

  private def label(id: Int, words: String, r: Float, g: Float, b: Float, key: String = null, font: GLFontRenderer = null): Unit = {
    val f = if (font != null) font else fontBody
    val cy = panel.y(id) + panel.h(id) / 2f - 1f
    val capW = if (key != null) style.keycapWidth(key, fontTiny) + 8f else 0f
    val room = panel.w(id) - 14f - capW
    val width = f.measureWidth(words)
    val scale = if (width <= room) 1f else room / width
    val x0 = panel.x(id) + (panel.w(id) - capW - width * scale) / 2f
    if (key != null) style.keycap(x0, cy - KeycapH / 2f, key, fontTiny, 0.95f)
    beginSprites()
    if (scale == 1f) f.drawText(spriteBatch, words, x0 + capW, f.digitsCentredOn(cy), r, g, b, 1f)
    else f.drawText(spriteBatch, words, x0 + capW, cy + scale * f.digitsCentredOn(0f), r, g, b, 1f, scale)
  }

  private def fitted(f: GLFontRenderer, words: String, x: Float, cy: Float, room: Float, r: Float, g: Float, b: Float): Unit = {
    if (words == null || words.isEmpty) return
    val width = f.measureWidth(words)
    if (width <= room || room <= 0f) f.drawText(spriteBatch, words, x, f.digitsCentredOn(cy), r, g, b, 1f)
    else {
      val scale = room / width
      f.drawText(spriteBatch, words, x, cy + scale * f.digitsCentredOn(0f), r, g, b, 1f, scale)
    }
  }

  private def centredText(f: GLFontRenderer, words: String, mid: Float, cy: Float, room: Float, r: Float, g: Float, b: Float): Unit = {
    val width = f.measureWidth(words)
    val scale = if (width <= room || room <= 0f) 1f else room / width
    val x = mid - width * scale / 2f
    if (scale == 1f) f.drawText(spriteBatch, words, x, f.digitsCentredOn(cy), r, g, b, 1f)
    else f.drawText(spriteBatch, words, x, cy + scale * f.digitsCentredOn(0f), r, g, b, 1f, scale)
  }
}
