package com.gridgame.client.render
package hud

import com.gridgame.client.game.{Fellows, GameClient}
import com.gridgame.client.gl.GLFontRenderer
import com.gridgame.client.i18n.{I18n, Messages}
import com.gridgame.common.WorldRegistry
import com.gridgame.common.model.{CharacterDef, Hireling, Parties, Player}

/**
 * Our party in the MMO's HUD (design/mmo.md, *Hirelings*, *Parties*), a pane of the HUD's glass of its own at the top
 * right while anyone is in it with us, opaque (a town's signs and the name plates over the frame showed through it,
 * among its rows):
 *
 *  - PARTY, and how many of a party's places are taken: of our party of players (us among them) while we are in one,
 *    else of our hirelings';
 *  - a row for each of the rest of our party of players, in the order they came in: their face in a well, their name
 *    (the leader's in gold), the zone they are in while it is another, and a bar of their health while we can see them
 *    (leaf, berry under a third);
 *  - HIRED and how many while we are in a party of players too, then a row for each of our hirelings in the order of
 *    their places: their face, the look's name, how long their hire has left, and a bar of their health (whole until
 *    they are in sight, empty while they lie fallen with us);
 *  - an ask to join someone's party standing for us: who, and P.
 *
 * The kill feed, which has the right, begins under it (`PartyPainter.feedTop`). Nothing while nobody is in it with us
 * and nothing stands. And **the card P brings up** (`drawCard`; `PartyPanel` lays it out and says what each button
 * does), where the talk stands.
 *
 * Its words are made when what they say changes (a look, the party, a second of a hire's time, the count), never per
 * frame; a frame of the pane allocates nothing.
 */
private[render] final class PartyPainter(ctx: RenderContext, panel: PartyPanel = new PartyPanel) {
  import ctx._
  import HudStyle._
  import PartyPainter._

  private val style = new HudStyle(ctx)

  private var sParty, sHired, sAskedKey, sJoin, sNotNow, sPutOut, sAsk, sLeave, sClose, sLeader, sYou, sNear, sNobodyNear,
    sNoParty, sNoRoom, sNotLeader: String = _
  // How many of the places are taken, as "4/6", made once each
  private val counts = new Array[String](Math.max(Hireling.MostAtOnce, Parties.MostPlayers) + 1)
  // Each hireling place's words: the look's name, and how long is left as last made (a second's)
  private val nameLook = Array.fill(Hireling.MostAtOnce)(-1)
  private val names = new Array[String](Hireling.MostAtOnce)
  private val leftSecond = Array.fill(Hireling.MostAtOnce)(-1L)
  private val lefts = new Array[String](Hireling.MostAtOnce)
  // The hireling rows this frame: which place each is, and its health's share (-1: theirs is no body we know of yet)
  private val rowPlace = new Array[Int](Hireling.MostAtOnce)
  private val rowShare = new Array[Float](Hireling.MostAtOnce)
  // The rest of our party of players: who, their words (made as the party or the zone we are in changes), their health
  private val fellows = new Array[Parties.Member](Parties.MostPlayers)
  private val fellowZone = new Array[String](Parties.MostPlayers)
  private val fellowShare = new Array[Float](Parties.MostPlayers)
  private var fellowsFor = -1
  private var fellowsZone: String = _
  private var fellowN = 0
  // The ask standing for us
  private var askFor: Fellows.Ask = _
  private var sAskLine = ""
  // The card's: whoever is near enough to ask, and words made as its party or rows change
  private val near = new Array[Player](PartyPanel.ShownNear)
  private val nearWords = new Array[String](PartyPanel.ShownNear)
  private val nearFor = new Array[java.util.UUID](PartyPanel.ShownNear)
  private var cardAskFor: Fellows.Ask = _
  private var sCardAsk = ""

  private def makeWords(): Unit = if (sParty == null) {
    sParty = Messages.t("PARTY")
    sHired = Messages.t("HIRED")
    sAskedKey = "P"
    sJoin = Messages.t("Join")
    sNotNow = Messages.t("Not now")
    sPutOut = Messages.t("Put out")
    sAsk = Messages.t("Ask")
    sLeave = Messages.t("Leave party")
    sClose = Messages.t("Close")
    sLeader = Messages.t("Leader")
    sYou = Messages.t("(you)")
    sNear = Messages.t("Ask someone near to join:")
    sNobodyNear = Messages.t("Nobody near enough to ask")
    sNoParty = Messages.t("You are in no party")
    sNoRoom = Messages.t("Your party is full")
    sNotLeader = Messages.t("Only the leader asks anyone in")
  }

  private def countOf(n: Int, of: Int): String = {
    if (counts(n) == null || !counts(n).endsWith("/" + of)) counts(n) = n + "/" + of
    counts(n)
  }

  // ── The pane ───────────────────────────────────────────────────────────

  def draw(screenW: Int): Unit = {
    makeWords()
    val party = client.party
    val hired = client.hireCount
    val now = frameTimeMs
    val ask = client.askStanding(now)
    takeFellows()
    if (hired == 0 && fellowN == 0 && ask == null) return
    val inParty = client.inParty
    val x = screenW - Right - W
    val y = Top
    val h = heightFor(fellowN, hired, ask != null, inParty)
    // Opaque: a building's sign or a name plate behind it, showing through, read as one of its rows
    style.glass(x, y, W, h, 14f, solid = true)

    // Who is in which hireling row, and their words if they have changed
    var rows = 0
    var i = 0
    while (i < party.length && rows < hired) {
      val one = party(i)
      if (one != null) {
        if (nameLook(i) != one.look) {
          nameLook(i) = one.look
          val d = CharacterDef.get(one.look.toByte)
          names(i) = if (d != null) I18n.characterName(d) else "?"
        }
        val second = client.hireMsLeft(one, now) / 1000L
        if (second != leftSecond(i)) { leftSecond(i) = second; lefts(i) = QuestPanelPainter.clock(second) }
        val p = if (one.id != null) client.getPlayers.get(one.id) else null
        rowPlace(rows) = i
        rowShare(rows) =
          if (p == null || p.getMaxHealth <= 0) 1f
          else if (p.isDead) 0f
          else Math.max(0f, Math.min(1f, p.getHealth.toFloat / p.getMaxHealth))
        rows += 1
      }
      i += 1
    }
    // ...and the fellows' health, those in sight
    i = 0
    while (i < fellowN) {
      val p = client.getPlayers.get(fellows(i).id)
      fellowShare(i) =
        if (p == null || p.getMaxHealth <= 0) -1f
        else if (p.isDead) 0f
        else Math.max(0f, Math.min(1f, p.getHealth.toFloat / p.getMaxHealth))
      i += 1
    }
    if (ask != null && (ask ne askFor)) { askFor = ask; sAskLine = Messages.t("{0} asks you to join", ask.name) }

    val fellowsTop = y + HeadH
    val hiredHead = fellowsTop + fellowN * RowH
    val hiredTop = hiredHead + (if (fellowN > 0 && hired > 0) SubH else 0f)
    val askTop = hiredTop + hired * RowH

    // The wells and the bars, every row's, then the faces, then every word: a texture at a time
    val tx = x + Pad + Bust + 10f
    val bw = x + W - Pad - tx
    var r = 0
    while (r < fellowN) {
      val ry = fellowsTop + r * RowH
      style.well(x + Pad, ry + (RowH - Bust) / 2f, Bust, Bust, 8f)
      if (fellowShare(r) >= 0f) bar(tx, ry + BarY, bw, fellowShare(r))
      r += 1
    }
    r = 0
    while (r < rows) {
      val ry = hiredTop + r * RowH
      style.well(x + Pad, ry + (RowH - Bust) / 2f, Bust, Bust, 8f)
      bar(tx, ry + BarY, bw, rowShare(r))
      r += 1
    }
    if (ask != null) style.well(x + Pad, askTop + (RowH - Bust) / 2f, Bust, Bust, 8f)
    r = 0
    while (r < fellowN) { style.bust(fellows(r).character, x + Pad, fellowsTop + r * RowH + (RowH - Bust) / 2f, Bust); r += 1 }
    r = 0
    while (r < rows) { style.bust(nameLook(rowPlace(r)).toByte, x + Pad, hiredTop + r * RowH + (RowH - Bust) / 2f, Bust); r += 1 }
    if (ask != null) {
      style.bust(ask.character, x + Pad, askTop + (RowH - Bust) / 2f, Bust)
      val capW = style.keycapWidth(sAskedKey, fontTiny)
      style.keycap(x + W - Pad - capW, askTop + RowH / 2f - KeycapH / 2f, sAskedKey, fontTiny, 0.95f)
    }
    beginSprites()
    style.eyebrow(sParty, x + Pad, fontTiny.digitsCentredOn(y + 17f))
    // (nothing counted, with only an ask standing for us: no count)
    if (inParty || hired > 0) {
      val count = if (inParty) countOf(client.fellowship.size, Parties.MostPlayers) else countOf(hired, Hireling.MostAtOnce)
      fontTiny.drawText(spriteBatch, count, x + W - Pad - fontTiny.measureWidth(count), fontTiny.digitsCentredOn(y + 17f),
        MutedR, MutedG, MutedB, 1f)
    }
    r = 0
    while (r < fellowN) {
      val m = fellows(r)
      val ry = fellowsTop + r * RowH
      val cy = if (fellowShare(r) >= 0f) ry + NameY else ry + RowH / 2f
      val zone = fellowZone(r)
      val zoneW = if (zone != null) fontTiny.measureWidth(zone) + 6f else 0f
      if (m.leads) fitted(fontSmall, m.name, tx, cy, x + W - Pad - tx - zoneW, GoldTextR, GoldTextG, GoldTextB)
      else fitted(fontSmall, m.name, tx, cy, x + W - Pad - tx - zoneW, TextR, TextG, TextB)
      if (zone != null) fontTiny.drawText(spriteBatch, zone, x + W - Pad - fontTiny.measureWidth(zone), fontTiny.digitsCentredOn(cy),
        MutedR, MutedG, MutedB, 1f)
      r += 1
    }
    if (fellowN > 0 && hired > 0) {
      style.eyebrow(sHired, x + Pad, fontTiny.digitsCentredOn(hiredHead + SubH / 2f))
      val c = countOf(hired, Hireling.MostAtOnce)
      fontTiny.drawText(spriteBatch, c, x + W - Pad - fontTiny.measureWidth(c), fontTiny.digitsCentredOn(hiredHead + SubH / 2f),
        MutedR, MutedG, MutedB, 1f)
    }
    r = 0
    while (r < rows) {
      val place = rowPlace(r)
      val ry = hiredTop + r * RowH
      val ty = fontSmall.digitsCentredOn(ry + NameY)
      val down = rowShare(r) <= 0f
      if (down) fontSmall.drawText(spriteBatch, names(place), tx, ty, FaintR, FaintG, FaintB, 1f)
      else fontSmall.drawText(spriteBatch, names(place), tx, ty, TextR, TextG, TextB, 1f)
      val left = lefts(place)
      fontTiny.drawText(spriteBatch, left, x + W - Pad - fontTiny.measureWidth(left), fontTiny.digitsCentredOn(ry + NameY),
        MutedR, MutedG, MutedB, 1f)
      r += 1
    }
    if (ask != null) {
      val capW = style.keycapWidth(sAskedKey, fontTiny) + 8f
      fitted(fontSmall, sAskLine, tx, askTop + RowH / 2f, x + W - Pad - capW - tx, LeafR, LeafG, LeafB)
    }
  }

  /** A bar of health at (x, y), `share` of it full: leaf, berry under a third. */
  private def bar(x: Float, y: Float, w: Float, share: Float): Unit = {
    shapeBatch.fillRoundedRectSmooth(x, y, w, BarH, BarH / 2f, WellR, WellG, WellB, 0.9f, WellR, WellG, WellB, 0.9f)
    if (share > 0f) {
      val low = share < LowShare
      val cr = if (low) BerryR else LeafR; val cg = if (low) BerryG else LeafG; val cb = if (low) BerryB else LeafB
      shapeBatch.fillRoundedRectSmooth(x, y, Math.max(BarH, w * share), BarH, BarH / 2f, cr, cg, cb, 1f, cr, cg, cb, 1f)
    }
  }

  /** The rest of our party (all but us), and where each is if not here, made again as the party or our zone changes. */
  private def takeFellows(): Unit = {
    val version = client.partyVersion
    val here = client.zoneHere
    if (version == fellowsFor && (here eq fellowsZone)) return
    fellowsFor = version
    fellowsZone = here
    val f = client.fellowship
    val me = client.getLocalPlayerId
    val ourZone = if (here == null) -1 else WorldRegistry.mmoZoneIndex(here)
    fellowN = 0
    var i = 0
    while (i < f.size && fellowN < fellows.length) {
      val m = f.members(i)
      if (me == null || !m.id.equals(me)) {
        fellows(fellowN) = m
        fellowZone(fellowN) = if (m.zone < 0 || m.zone == ourZone) null else WorldRegistry.mmoZoneTitle(WorldRegistry.mmoZoneAt(m.zone))
        fellowN += 1
      }
      i += 1
    }
  }

  // ── The card ───────────────────────────────────────────────────────────

  /** The card P brings up, while it is up and we are in the world, alive (it is put away otherwise). */
  def drawCard(screenW: Int, screenH: Int): Unit = {
    if (!panel.isOpen) return
    if (!client.isMmoMode || client.getIsDead || client.inNeitherZone) { panel.close(); return }
    makeWords()
    import PartyPanel._
    val now = frameTimeMs
    val party = client.fellowship
    val ask = client.askStanding(now)
    val nearN = client.askable(near)
    val me = client.getLocalPlayerId
    val trayTop = TrayBottom + SlotSize + TrayPadY * 2
    panel.layout(party, ask, near, nearN, me, screenW.toFloat, screenH.toFloat, trayTop + 18f)
    val px = panel.panelX; val py = panel.panelY; val pw = panel.panelW; val ph = panel.panelH
    val left = px + PartyPanel.Pad
    val right = px + pw - PartyPanel.Pad
    style.glass(px, py, pw, ph, 16f, 1f, solid = true)
    beginShapes()
    shapeBatch.strokeRoundedRectSmooth(px, py, pw, ph, 16f, 1.5f, LeafR, LeafG, LeafB, 0.55f, 0.25f)
    shapeBatch.strokeLine(left, panel.nearY - 6f, right, panel.nearY - 6f, 1f, 1f, 1f, 1f, 0.06f)
    shapeBatch.strokeLine(left, panel.footY - 6f, right, panel.footY - 6f, 1f, 1f, 1f, 1f, 0.08f)
    // The rows' wells
    var i = 0
    while (i < panel.members) { style.well(left, panel.membersY + i * PartyPanel.RowH + (PartyPanel.RowH - Bust) / 2f, Bust, Bust, 8f); i += 1 }
    val nearTop = panel.nearY + PartyPanel.LineH
    i = 0
    while (i < panel.near) { style.well(left, nearTop + i * PartyPanel.RowH + (PartyPanel.RowH - Bust) / 2f, Bust, Bust, 8f); i += 1 }
    // The buttons, gold where they are the thing to do
    i = 0
    while (i < ControlCount) {
      if (panel.has(i)) button(i, gold = i == Join || (i >= AskBase && i < AskBase + ShownNear))
      i += 1
    }
    // The faces
    i = 0
    while (i < panel.members) {
      style.bust(party.members(i).character, left, panel.membersY + i * PartyPanel.RowH + (PartyPanel.RowH - Bust) / 2f, Bust)
      i += 1
    }
    i = 0
    while (i < panel.near) {
      style.bust(near(i).getCharacterId, left, nearTop + i * PartyPanel.RowH + (PartyPanel.RowH - Bust) / 2f, Bust)
      i += 1
    }
    beginSprites()
    // Its head: PARTY and how many, or that we are in none
    fontMedium.drawText(spriteBatch, sParty, left, fontMedium.digitsCentredOn(panel.headY + 14f), LeafR, LeafG, LeafB, 1f)
    val headLine = if (party.isEmpty) sNoParty else countOf(party.size, Parties.MostPlayers)
    fitted(fontSmall, headLine, left + fontMedium.measureWidth(sParty) + 14f, panel.headY + 14f,
      right - left - fontMedium.measureWidth(sParty) - 14f, MutedR, MutedG, MutedB)
    // An ask standing for us
    if (ask != null) {
      if (ask ne cardAskFor) { cardAskFor = ask; sCardAsk = Messages.t("{0} asks you to join their party", ask.name) }
      fitted(fontBody, sCardAsk, left, panel.askY + PartyPanel.LineH / 2f, right - left, LeafR, LeafG, LeafB)
      label(Join, sJoin, OnGoldR, OnGoldG, OnGoldB)
      label(Decline, sNotNow, TextR, TextG, TextB)
    }
    // Our party
    val tx = left + Bust + 10f
    i = 0
    while (i < panel.members) {
      val m = party.members(i)
      val cy = panel.membersY + i * PartyPanel.RowH + PartyPanel.RowH / 2f
      val buttonW = if (panel.has(PutOutBase + i)) PartyPanel.RowButtonW + 8f else 0f
      val ours = me != null && m.id.equals(me)
      val nameW = Math.min(fontBody.measureWidth(m.name), (right - tx - buttonW) * 0.6f)
      if (m.leads) fitted(fontBody, m.name, tx, cy, nameW, GoldTextR, GoldTextG, GoldTextB)
      else fitted(fontBody, m.name, tx, cy, nameW, TextR, TextG, TextB)
      val tag = if (ours) sYou else if (m.leads) sLeader else null
      if (tag != null) fitted(fontTiny, tag, tx + nameW + 8f, cy, right - tx - nameW - 8f - buttonW, MutedR, MutedG, MutedB)
      if (panel.has(PutOutBase + i)) label(PutOutBase + i, sPutOut, BerryR, BerryG, BerryB, fontSmall)
      i += 1
    }
    // Whoever is near enough to ask
    val nearLine = if (!client.leadsParty) sNotLeader else if (party.size >= Parties.MostPlayers) sNoRoom else sNear
    fitted(fontSmall, nearLine, left, panel.nearY + PartyPanel.LineH / 2f, right - left, MutedR, MutedG, MutedB)
    i = 0
    while (i < panel.near) {
      val p = near(i)
      if (p.getId != nearFor(i)) {
        nearFor(i) = p.getId
        val d = CharacterDef.get(p.getCharacterId)
        nearWords(i) = if (d != null) s"${p.getName}  ·  ${I18n.characterName(d)}" else p.getName
      }
      val cy = nearTop + i * PartyPanel.RowH + PartyPanel.RowH / 2f
      fitted(fontBody, nearWords(i), tx, cy, right - tx - PartyPanel.RowButtonW - 8f, TextR, TextG, TextB)
      label(AskBase + i, sAsk, OnGoldR, OnGoldG, OnGoldB, fontSmall)
      i += 1
    }
    if (panel.near == 0 && client.leadsParty && party.size < Parties.MostPlayers)
      fitted(fontBody, sNobodyNear, left, nearTop + PartyPanel.LineH / 2f, right - left, FaintR, FaintG, FaintB)
    // Leave party, and Close
    if (panel.has(Leave)) label(Leave, sLeave, BerryR, BerryG, BerryB)
    label(Close, sClose, TextR, TextG, TextB, key = "Esc")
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

  private def label(id: Int, words: String, r: Float, g: Float, b: Float, font: GLFontRenderer = null, key: String = null): Unit = {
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
}

private[render] object PartyPainter {
  // In the window's units: the pane's width, how far in from the right and down from the top, its heading's
  // height, a sub-heading's, a row's (a kill feed row's, its face as big), the margin inside it, where in a row the name
  // and the bar are, and how thick the bar
  final val W = 236f
  final val Right = 16f
  final val Top = 12f
  final val HeadH = 30f
  final val SubH = 24f
  final val RowH = 38f
  final val Bust = 28f
  final val Pad = 12f
  final val NameY = 13f
  final val BarY = 24f
  final val BarH = 5f
  final val Foot = 6f
  /** A bar under this share of its whole is in berry. */
  final val LowShare = 1f / 3f

  /** How tall the pane is with `fellows` others of our party of players, `hired` hirelings and an ask standing or not
    * (none of them: nothing). */
  def heightFor(fellows: Int, hired: Int, ask: Boolean, inParty: Boolean): Float =
    if (fellows <= 0 && hired <= 0 && !ask) 0f
    else HeadH + fellows * RowH + (if (fellows > 0 && hired > 0) SubH else 0f) + hired * RowH + (if (ask) RowH else 0f) + Foot

  /** How tall the pane is with `n` hirelings and nobody else (the tests', and the scenes' of a party of hirelings). */
  def heightFor(n: Int): Float = heightFor(0, n, ask = false, inParty = false)

  /** Where the kill feed begins down the right in the MMO's world: under the pane, or at the top with nothing in it. */
  def feedTop(client: GameClient, nowMs: Long): Float = {
    val f = client.fellowship
    val fellows = if (f.isEmpty) 0 else f.size - (if (f.has(client.getLocalPlayerId)) 1 else 0)
    val h = heightFor(fellows, client.hireCount, client.askStanding(nowMs) != null, !f.isEmpty)
    if (h <= 0f) Top else Top + h + 8f
  }

  /** Where the kill feed begins with `n` walking with us for hire and nobody else (the tests'). */
  def feedTop(n: Int): Float = if (n <= 0) Top else Top + heightFor(n) + 8f
}
