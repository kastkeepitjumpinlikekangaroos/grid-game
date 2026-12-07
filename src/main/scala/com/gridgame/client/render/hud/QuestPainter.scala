package com.gridgame.client.render
package hud

import com.gridgame.client.game.Quests
import com.gridgame.client.i18n.{I18n, Messages}
import com.gridgame.common.WorldRegistry
import com.gridgame.common.model.{CharacterDef, Escort, NpcDef, QuestDef, QuestState, Townsfolk}

/**
 * The quests' part of the MMO's HUD (design/mmo.md, *Quests*), in the HUD's glass (hud/HudStyle):
 *
 *  - **the tracker**, down the left under our score and our gold: each quest we are about, its name, what is to be
 *    killed and how many of how many, a thin bar of them (lit for a moment as a kill counts), or, once
 *    every kill is made, "Return to" its giver in gold; an escort, the way home of whoever walks with us
 *    (the gate out of the zone we are in toward it, or into its town) over a bar of their health
 *    (design/mmo.md, *Escorts*); the key that brings up the quest log beside its heading. Nothing while we
 *    hold no quest. (Our hirelings are a pane of their own: PartyPainter.)
 *  - **the prompt**, over the tray, while we stand by one of the world's people and no card is up: the
 *    key that talks to them, and their name; or, with none of them and no chest in reach, by one of a town's
 *    people, the key that asks about hiring them;
 *  - **the notice**, under the region's name, for a moment after a change: a quest taken, every kill
 *    made, handed in (leaf green), given up, or a request the server refused (berry).
 *
 * Its words are made when the log changes (`GameClient.questsVersion`), never per frame.
 */
private[render] final class QuestPainter(ctx: RenderContext, panel: QuestPanel) {
  import ctx._
  import HudStyle._

  private val style = new HudStyle(ctx)

  // The tracker: under the score's pane and the purse of gold under that (GoldPainter), as wide as it
  // needs for a quest's name, a row a quest, and no more of them than leave the chat its room
  private final val TrackerTop = GoldPainter.PurseTop + GoldPainter.PurseH + 8f
  private final val TrackerW = 250f
  private final val TrackerRowH = 48f
  private final val TrackerMost = 5

  // Each quest's words, made once, and its count as last made
  private val titles = new Array[String](QuestDef.Count)
  private val targets = new Array[String](QuestDef.Count)
  private val returns = new Array[String](QuestDef.Count)
  private val counts = new Array[String](QuestDef.Count)
  private val countOf = Array.fill(QuestDef.Count)(-1)
  // An escort's way home, as last made (which gate, or its town: `wayOf`)
  private val ways = new Array[String](QuestDef.Count)
  private val wayFor = Array.fill(QuestDef.Count)(-1)
  private var sQuests: String = _
  private var sMore: String = _
  private var moreFor = -1
  // The prompt's words, for whoever we last stood by (one of a town's people: the look they wear)
  private var promptFor: NpcDef = _
  private var sPrompt = ""
  private var hirePromptFor = -1
  private var sHirePrompt = ""
  // The notice whose words were made last
  private var noticeFor: Quests.Notice = _
  private var sNotice = ""

  private def words(id: Int): Unit = if (titles(id) == null) {
    val q = QuestDef.get(id)
    titles(id) = I18n.questTitle(q)
    targets(id) = if (q.isEscort) I18n.npcName(q.giver) else I18n.characterName(q.target)
    returns(id) = Messages.t("Return to {0}", I18n.npcName(q.giver))
  }

  // Which way home an escort's line says: through which gate (0-3, Gates), into its town (4), or home
  // to its zone from a zone that is none of the nine (5): made again only when that changes
  private val Gates = Array("north", "east", "south", "west")

  private def wayOf(q: QuestDef): Int = {
    val gate = Escort.nextGate(client.zoneHere, q.to)
    if (gate != null) Gates.indexOf(gate) else if (q.to == client.zoneHere) 4 else 5
  }

  private def wayWords(q: QuestDef, way: Int): String = {
    val home = WorldRegistry.mmoZoneTitle(q.to)
    way match {
      case 0 => Messages.t("Home to {0}: the north gate", home)
      case 1 => Messages.t("Home to {0}: the east gate", home)
      case 2 => Messages.t("Home to {0}: the south gate", home)
      case 3 => Messages.t("Home to {0}: the west gate", home)
      case 4 => Messages.t("Home to {0}: into the town", home)
      case _ => Messages.t("Home to {0}", home)
    }
  }

  def draw(screenW: Int, screenH: Int): Unit = {
    if (sQuests == null) sQuests = Messages.t("QUESTS")
    drawTracker(screenH)
    drawPrompt(screenW, screenH)
    drawNotice(screenW)
  }

  // ── The tracker ────────────────────────────────────────────────────────

  private def drawTracker(screenH: Int): Unit = {
    val log = client.questLog
    val active = log.active
    if (active == 0) return
    // As many as fit between the score and the chat
    val room = Math.max(1, ((screenH - TrackerTop - 300f) / TrackerRowH).toInt)
    val shown = Math.min(active, Math.min(TrackerMost, room))
    val more = active - shown
    val x = 16f; val w = TrackerW
    val h = 34f + shown * TrackerRowH + (if (more > 0) 22f else 0f) + 6f
    val y = TrackerTop
    style.glass(x, y, w, h, 14f)
    style.eyebrow(sQuests, x + 14f, fontTiny.digitsCentredOn(y + 18f))
    style.keycap(x + w - 14f - style.keycapWidth("L", fontTiny), y + 8f, "L", fontTiny, 0.9f)
    val now = frameTimeMs
    var row = 0
    var id = 0
    var ry = y + 34f
    while (id < QuestDef.Count && row < shown) {
      if (log.state(id) == QuestState.Active) {
        words(id)
        val q = QuestDef.get(id)
        if (q.isEscort) drawEscortRow(q, x, w, ry) else drawKillRow(q, x, w, ry, now)
        ry += TrackerRowH
        row += 1
      }
      id += 1
    }
    if (more > 0) {
      if (moreFor != more) { moreFor = more; sMore = Messages.t("+{0} more", more.toString) }
      beginSprites()
      fontTiny.drawText(spriteBatch, sMore, x + 14f, fontTiny.digitsCentredOn(ry + 8f), MutedR, MutedG, MutedB, 1f)
    }
  }

  /** A quest to kill's row: its name, what is to be killed and how many of how many over a bar of them
    * (lit for a moment as a kill counts), or once every kill is made, "Return to" its giver in gold. */
  private def drawKillRow(q: QuestDef, x: Float, w: Float, ry: Float, now: Long): Unit = {
    val id = q.id
    val have = client.questLog.progress(id)
    val ready = have >= q.count
    if (countOf(id) != have) { countOf(id) = have; counts(id) = have + " / " + q.count }
    // A kill just counted: the row lit for a moment
    val flash = if (client.questKillOf == id) Math.max(0f, 1f - (now - client.questKillAt) / Quests.KillFlashMs.toFloat) else 0f
    beginShapes()
    if (flash > 0f) shapeBatch.fillRoundedRectSmooth(x + 6f, ry - 2f, w - 12f, TrackerRowH - 4f, 8f,
      GoldR, GoldG, GoldB, 0.22f * flash, GoldR, GoldG, GoldB, 0.10f * flash)
    // The bar of its kills
    val bx = x + 14f; val bw = w - 28f; val by = ry + TrackerRowH - 14f
    shapeBatch.fillRoundedRectSmooth(bx, by, bw, 4f, 2f, WellR, WellG, WellB, 0.9f, WellR, WellG, WellB, 0.9f)
    val share = Math.max(0f, Math.min(1f, have.toFloat / q.count))
    if (share > 0f) {
      val fw = Math.max(4f, bw * share)
      if (ready) shapeBatch.fillRoundedRectSmooth(bx, by, fw, 4f, 2f, GoldR, GoldG, GoldB, 1f, GoldR, GoldG, GoldB, 1f)
      else shapeBatch.fillRoundedRectSmooth(bx, by, fw, 4f, 2f, LeafR, LeafG, LeafB, 1f, LeafR, LeafG, LeafB, 1f)
    }
    beginSprites()
    fontSmall.drawText(spriteBatch, titles(id), x + 14f, fontSmall.digitsCentredOn(ry + 9f), TextR, TextG, TextB, 1f)
    val line2 = fontTiny.digitsCentredOn(ry + 27f)
    if (ready) fontTiny.drawText(spriteBatch, returns(id), x + 14f, line2, GoldTextR, GoldTextG, GoldTextB, 1f)
    else {
      fontTiny.drawText(spriteBatch, targets(id), x + 14f, line2, BodyR, BodyG, BodyB, 1f)
      val c = counts(id)
      fontTiny.drawText(spriteBatch, c, x + w - 14f - fontTiny.measureWidth(c), line2, TextR, TextG, TextB, 1f)
    }
  }

  /** An escort's row: its name, and the way home of whoever walks with us over a bar of their health
    * (the gate out of here toward it, or into its town). */
  private def drawEscortRow(q: QuestDef, x: Float, w: Float, ry: Float): Unit = {
    val id = q.id
    val bx = x + 14f; val bw = w - 28f; val by = ry + TrackerRowH - 14f
    beginShapes()
    shapeBatch.fillRoundedRectSmooth(bx, by, bw, 4f, 2f, WellR, WellG, WellB, 0.9f, WellR, WellG, WellB, 0.9f)
    // Their health, as we see it: whole until they are in sight
    val id2 = client.escortId
    val p = if (id2 != null) client.getPlayers.get(id2) else null
    val share = if (p == null || p.getMaxHealth <= 0) 1f else Math.max(0f, Math.min(1f, p.getHealth.toFloat / p.getMaxHealth))
    if (share > 0f) shapeBatch.fillRoundedRectSmooth(bx, by, Math.max(4f, bw * share), 4f, 2f,
      LeafR, LeafG, LeafB, 1f, LeafR, LeafG, LeafB, 1f)
    val way = wayOf(q)
    if (wayFor(id) != way) { wayFor(id) = way; ways(id) = wayWords(q, way) }
    beginSprites()
    fontSmall.drawText(spriteBatch, titles(id), x + 14f, fontSmall.digitsCentredOn(ry + 9f), TextR, TextG, TextB, 1f)
    fontTiny.drawText(spriteBatch, ways(id), x + 14f, fontTiny.digitsCentredOn(ry + 27f), GoldTextR, GoldTextG, GoldTextB, 1f)
  }

  // ── The prompt ─────────────────────────────────────────────────────────

  private def drawPrompt(screenW: Int, screenH: Int): Unit = {
    if (panel.isOpen) return
    val npc = client.npcInReach
    val who = if (npc == null) null else npc.who
    val words =
      if (who != null) {
        if (who ne promptFor) {
          promptFor = who
          // A shopkeeper's talk is their shop's goods (design/mmo.md, *Shops*), a barkeep's their drinks (*Taverns*)
          sPrompt =
            if (who.keepsShop) Messages.t("Buy from {0}", I18n.npcName(who))
            else if (who.keepsTavern) Messages.t("Order a drink from {0}", I18n.npcName(who))
            else Messages.t("Talk to {0}", I18n.npcName(who))
        }
        sPrompt
      } else {
        // One of a town's people, with nobody else and no chest in reach: a hire (design/mmo.md, *Hirelings*). Our
        // own hireling, always beside us, is talked to by the same key, but asks for no prompt. A town's people live
        // in its region: out of every one, nobody is looked for (a walk through the players in sight a frame)
        if (client.chestInReach != null) return
        val w = client.getWorld
        val at = client.getLocalPosition
        if (w == null || at == null || w.regionAt(at.getX, at.getY) == null) return
        val folk = client.hireInReach
        if (folk == null || !Townsfolk.is(folk.getId)) return
        val look = folk.getCharacterId & 0xFF
        if (look != hirePromptFor) {
          hirePromptFor = look
          sHirePrompt = Messages.t("Hire the {0}", I18n.characterName(CharacterDef.get(folk.getCharacterId)))
        }
        sHirePrompt
      }
    val textW = fontBody.measureWidth(words)
    val capW = style.keycapWidth("F", fontSmall)
    val h = 38f
    val w = Math.round(16f + capW + 10f + textW + 18f).toFloat
    val x = Math.round(screenW / 2f - w / 2f).toFloat
    val trayY = screenH - TrayBottom - (SlotSize + TrayPadY * 2)
    val y = Math.round(trayY - 150f).toFloat
    style.tintedGlass(x, y, w, h, h / 2f, GoldR, GoldG, GoldB, 0.9f)
    style.keycap(x + 14f, y + (h - KeycapH) / 2f, "F", fontSmall)
    beginSprites()
    fontBody.drawText(spriteBatch, words, x + 14f + capW + 10f, fontBody.digitsCentredOn(y + h / 2f), TextR, TextG, TextB, 1f)
  }

  // ── The notice ─────────────────────────────────────────────────────────

  private def drawNotice(screenW: Int): Unit = {
    val n = client.questNotice
    if (n == null) return
    val age = frameTimeMs - n.atMs
    if (age < 0 || age >= Quests.NoticeMs) return
    if (n ne noticeFor) { noticeFor = n; sNotice = n.text }
    val a = Math.min(1f, age / 120f) * Math.min(1f, (Quests.NoticeMs - age) / 400f)
    val textW = fontBody.measureWidth(sNotice)
    val h = 38f
    val w = Math.round(textW + 54f).toFloat
    val x = Math.round(screenW / 2f - w / 2f).toFloat
    val y = 62f
    var r = GoldR; var g = GoldG; var b = GoldB
    if (n.badNews) { r = BerryR; g = BerryG; b = BerryB }
    else if (n.kind == Quests.Completed || n.kind == Quests.EscortHome) { r = LeafR; g = LeafG; b = LeafB }
    else if (n.kind == Quests.Abandoned) { r = MutedR; g = MutedG; b = MutedB }
    style.tintedGlass(x, y, w, h, h / 2f, r, g, b, 0.9f * a)
    shapeBatch.fillOvalSmooth(x + 22f, y + h / 2f, 5f, 5f, r, g, b, a)
    beginSprites()
    fontBody.drawText(spriteBatch, sNotice, x + 36f, fontBody.digitsCentredOn(y + h / 2f), TextR, TextG, TextB, a)
  }
}

