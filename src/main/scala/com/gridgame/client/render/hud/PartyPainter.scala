package com.gridgame.client.render
package hud

import com.gridgame.client.i18n.{I18n, Messages}
import com.gridgame.common.model.{CharacterDef, Hireling}

/**
 * Our party in the MMO's HUD (design/mmo.md, *Hirelings*), a pane of the HUD's glass of its own at the top
 * right while anyone walks with us for hire, opaque (a town's signs and the name plates over the frame showed
 * through it, among its rows): PARTY and how many of the six places are taken, then a row for each
 * of them in the order of their places, their face in a well, the name of the look they wear, how long their hire
 * has left, and a bar of their health under them (leaf, berry under a third; whole until they are in sight,
 * empty while they lie fallen with us). The kill feed, which has the right, begins under it
 * (`PartyPainter.feedTop`). Nothing while nobody walks with us.
 *
 * Its words are made when what they say changes (a look, a second of a hire's time, the count), never per frame.
 */
private[render] final class PartyPainter(ctx: RenderContext) {
  import ctx._
  import HudStyle._
  import PartyPainter._

  private val style = new HudStyle(ctx)

  private var sParty: String = _
  // How many of the places are taken, as "4/6", made once each
  private val counts = new Array[String](Hireling.MostAtOnce + 1)
  // Each place's words: the look's name, and how long is left as last made (a second's)
  private val nameLook = Array.fill(Hireling.MostAtOnce)(-1)
  private val names = new Array[String](Hireling.MostAtOnce)
  private val leftSecond = Array.fill(Hireling.MostAtOnce)(-1L)
  private val lefts = new Array[String](Hireling.MostAtOnce)
  // The rows this frame: which place each is, and its health's share (-1: theirs is no body we know of yet)
  private val rowPlace = new Array[Int](Hireling.MostAtOnce)
  private val rowShare = new Array[Float](Hireling.MostAtOnce)

  def draw(screenW: Int): Unit = {
    val party = client.party
    val n = client.hireCount
    if (n == 0) return
    if (sParty == null) sParty = Messages.t("PARTY")
    if (counts(n) == null) counts(n) = n + "/" + Hireling.MostAtOnce
    val now = frameTimeMs
    val x = screenW - Right - W
    val y = Top
    val h = heightFor(n)
    // Opaque: a building's sign or a name plate behind it, showing through, read as one of its rows
    style.glass(x, y, W, h, 14f, solid = true)

    // Who is in which row, and their words if they have changed
    var rows = 0
    var i = 0
    while (i < party.length && rows < n) {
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

    // The wells and the bars, every row's, then the faces, then every word: a texture at a time
    val tx = x + Pad + Bust + 10f
    val bw = x + W - Pad - tx
    var r = 0
    while (r < rows) {
      val ry = y + HeadH + r * RowH
      style.well(x + Pad, ry + (RowH - Bust) / 2f, Bust, Bust, 8f)
      val by = ry + BarY
      shapeBatch.fillRoundedRectSmooth(tx, by, bw, BarH, BarH / 2f, WellR, WellG, WellB, 0.9f, WellR, WellG, WellB, 0.9f)
      val share = rowShare(r)
      if (share > 0f) {
        val low = share < LowShare
        val cr = if (low) BerryR else LeafR; val cg = if (low) BerryG else LeafG; val cb = if (low) BerryB else LeafB
        shapeBatch.fillRoundedRectSmooth(tx, by, Math.max(BarH, bw * share), BarH, BarH / 2f, cr, cg, cb, 1f, cr, cg, cb, 1f)
      }
      r += 1
    }
    r = 0
    while (r < rows) {
      val ry = y + HeadH + r * RowH
      style.bust(nameLook(rowPlace(r)).toByte, x + Pad, ry + (RowH - Bust) / 2f, Bust)
      r += 1
    }
    style.eyebrow(sParty, x + Pad, fontTiny.digitsCentredOn(y + 17f))
    val count = counts(n)
    fontTiny.drawText(spriteBatch, count, x + W - Pad - fontTiny.measureWidth(count), fontTiny.digitsCentredOn(y + 17f),
      MutedR, MutedG, MutedB, 1f)
    r = 0
    while (r < rows) {
      val place = rowPlace(r)
      val ry = y + HeadH + r * RowH
      val ty = fontSmall.digitsCentredOn(ry + NameY)
      val down = rowShare(r) <= 0f
      if (down) fontSmall.drawText(spriteBatch, names(place), tx, ty, FaintR, FaintG, FaintB, 1f)
      else fontSmall.drawText(spriteBatch, names(place), tx, ty, TextR, TextG, TextB, 1f)
      val left = lefts(place)
      fontTiny.drawText(spriteBatch, left, x + W - Pad - fontTiny.measureWidth(left), fontTiny.digitsCentredOn(ry + NameY),
        MutedR, MutedG, MutedB, 1f)
      r += 1
    }
  }
}

private[render] object PartyPainter {
  // In the window's units: the pane's width, how far in from the right and down from the top, its heading's
  // height, a row's (a kill feed row's, its face as big), the margin inside it, where in a row the name and the
  // bar are, and how thick the bar
  final val W = 236f
  final val Right = 16f
  final val Top = 12f
  final val HeadH = 30f
  final val RowH = 38f
  final val Bust = 28f
  final val Pad = 12f
  final val NameY = 13f
  final val BarY = 24f
  final val BarH = 5f
  final val Foot = 6f
  /** A bar under this share of its whole is in berry. */
  final val LowShare = 1f / 3f

  /** How tall the pane is with `n` in it (none: nothing). */
  def heightFor(n: Int): Float = if (n <= 0) 0f else HeadH + n * RowH + Foot

  /** Where the kill feed begins down the right in the MMO's world with `n` walking with us for hire: under the
    * pane, or at the top with nobody. */
  def feedTop(n: Int): Float = if (n <= 0) Top else Top + heightFor(n) + 8f
}
