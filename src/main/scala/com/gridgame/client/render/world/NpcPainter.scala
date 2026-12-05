package com.gridgame.client.render
package world

import com.gridgame.client.i18n.I18n
import com.gridgame.common.Constants
import com.gridgame.common.model.{Direction, Npc, NpcDef, QuestDef, QuestLog, QuestState}

/**
 * The world's people (design/mmo.md, *Quests*): each of the zone's NPCs standing where its map says,
 * drawn as the character whose look they wear, in the depth pass with everyone else (EntityCollector
 * files them, and their shadow is on the ground with the players'). What tells one from a player:
 * they stand still, facing us, in a gold rim where another player's is red; a soft gold ring lies
 * under them; their plate is their own name in gold with what they are under it, and no health; and
 * over it hangs **the mark of their quest**: a gold `!` while they have one for us to take, a grey
 * `?` while we are about it, a gold `?` once every kill is made and it is theirs to take back, and
 * nothing once it is handed in; over a shop's keeper, a coin, always (design/mmo.md, *Shops*); over a tavern's
 * barkeep, a mug of beer, foaming (*Taverns*). A traveller out walking with anyone (us or someone else), or home with
 * us, isn't drawn here at all (GameClient.standsHere): they walk with whoever has them, a player of the
 * match, and their spot stands empty (design/mmo.md, *Escorts*).
 *
 * The plate and the mark are noted in the depth pass and drawn over the finished frame with the
 * players' plates ([[drawOverlay]]), so the grade never touches them and they are one size on the
 * screen at any zoom. Allocates nothing per frame: the names are made once.
 */
private[render] final class NpcPainter(ctx: RenderContext) {
  import ctx._
  import NpcPainter._

  // Each one's name and what they are, in the player's language, made as first drawn
  private val names = new Array[String](NpcDef.all.size)
  private val roles = new Array[String](NpcDef.all.size)

  // The plates noted this frame: where (the zoomed world's units), who, which mark
  private val Max = 8
  private val plateX = new Array[Double](Max)
  private val plateY = new Array[Double](Max)
  private val plateWho = new Array[NpcDef](Max)
  private val plateMark = new Array[Byte](Max)
  private var plates = 0

  def beginFrame(): Unit = plates = 0

  /** Which mark hangs over `who` (NpcPainter.markOf). */
  private def markOf(who: NpcDef): Byte = NpcPainter.markOf(who, client.questLog)

  /** A soft gold ring on the ground under each of the zone's people on screen: drawn with the ground,
    * so a wall in front covers its part of it. */
  def drawGroundMarks(): Unit = {
    val world = client.getWorld
    if (world == null || world.npcCount == 0) return
    beginShapes()
    var i = 0
    while (i < world.npcCount) {
      val n = world.npcAt(i)
      // (Not a traveller walking with us, or home: they no longer stand there for us)
      if (client.standsHere(n.who)) drawGroundMark(n)
      i += 1
    }
  }

  private def drawGroundMark(n: Npc): Unit = {
    val sx = worldToScreenX(n.x, n.y).toFloat + 2f
    val sy = worldToScreenY(n.x, n.y).toFloat + 1f
    if (sx > -60 && sx < canvasW + 60 && sy > -60 && sy < canvasH + 60) {
      shapeBatch.fillOvalSoft(sx, sy, 34f, 14f, GoldR, GoldG, GoldB, 0.16f, 0f, 16)
      shapeBatch.strokeOval(sx, sy, 28f, 11f, 1.4f, GoldR, GoldG, GoldB, 0.55f, 16)
    }
  }

  /** One of the zone's people, in the depth pass: their sprite, standing, and their light; their
    * plate and mark noted for [[drawOverlay]]. */
  def draw(npc: Npc): Unit = {
    val who = npc.who
    if (who == null) return
    val screenX = worldToScreenX(npc.x, npc.y)
    val screenY = worldToScreenY(npc.x, npc.y)
    val middle = screenY - Constants.PLAYER_MIDDLE_ABOVE_FEET
    lightSystem.addLight(screenX.toFloat, middle.toFloat, 70f, 1f, 0.86f, 0.5f, 0.22f)
    // Standing idle, as anyone standing still does (SpritePose), each on a beat of their own
    val region = GLSpriteGenerator.getSpriteRegion(Direction.Down,
      SpritePose.column(frameTimeMs, 0L, charging = false, moving = false, who.id * 197), who.look.id)
    if (region != null) {
      val size = Constants.PLAYER_DISPLAY_SIZE_PX.toFloat
      val x = (screenX - size / 2.0).toFloat
      val y = (screenY - size * Constants.SPRITE_FOOT_LINE).toFloat
      beginSprites()
      spriteBatch.draw(region, x - 1f, y, size, size, GoldR, GoldG, GoldB, 0.75f)
      spriteBatch.draw(region, x + 1f, y, size, size, GoldR, GoldG, GoldB, 0.75f)
      spriteBatch.draw(region, x, y - 1f, size, size, GoldR, GoldG, GoldB, 0.75f)
      spriteBatch.draw(region, x, y + 1f, size, size, GoldR, GoldG, GoldB, 0.75f)
      spriteBatch.draw(region, x, y, size, size, 1f, 1f, 1f, 1f)
    }
    if (plates < Max) {
      plateX(plates) = screenX
      plateY(plates) = screenY - Constants.PLAYER_PLATE_ABOVE_FEET
      plateWho(plates) = who
      plateMark(plates) = markOf(who)
      plates += 1
    }
  }

  private def nameOf(who: NpcDef): String = {
    var s = names(who.id)
    if (s == null) { s = I18n.npcName(who); names(who.id) = s; roles(who.id) = I18n.npcRole(who) }
    s
  }

  /** Over the finished frame, in the overlay's units (WorldOverlayPainter): each one's plate, their
    * name in gold over what they are, and the mark of their quest over that. */
  def drawOverlay(): Unit = {
    if (plates == 0) return
    val k = overlayScale
    val nameScale = NameUnits / fontMedium.fontSize
    val roleScale = RoleUnits / fontMedium.fontSize
    val nameH = fontMedium.charHeight * nameScale
    val roleH = fontMedium.charHeight * roleScale
    val markScale = MarkUnits / fontLarge.fontSize
    val markH = fontLarge.charHeight * markScale
    val bob = Math.sin(animTickF * 0.07).toFloat * 2.2f

    // The plates' glass, and the glow behind each mark
    beginShapes()
    shapeBatch.setAlphaMultiplier(overlayAlpha)
    var i = 0
    while (i < plates) {
      val who = plateWho(i)
      val name = nameOf(who)
      val cx = (plateX(i) * k).toFloat
      val top = (plateY(i) * k).toFloat
      val w = Math.max(fontMedium.measureWidth(name, nameScale), fontMedium.measureWidth(roles(who.id), roleScale)) + 12f
      val h = nameH + roleH + 5f
      val y = top - Constants.HEALTH_BAR_OFFSET_Y - h
      shapeBatch.fillRoundedRectGradient(cx - w / 2, y, w, h, 5f,
        0.07f, 0.06f, 0.12f, 0.78f,
        0.03f, 0.02f, 0.05f, 0.86f)
      shapeBatch.strokeRoundedRect(cx - w / 2, y, w, h, 5f, 1f, GoldR, GoldG, GoldB, 0.45f)
      if (plateMark(i) != NoMark && plateMark(i) != Waiting) {
        shapeBatch.setAdditiveBlend(true)
        shapeBatch.fillOvalSoft(cx, y - 6f - markH / 2 + bob, 20f, 20f, GoldR, GoldG, GoldB, 0.30f, 0f, 16)
        shapeBatch.setAdditiveBlend(false)
      }
      i += 1
    }
    shapeBatch.resetModifiers()

    // Their words, and the marks
    beginSprites()
    i = 0
    while (i < plates) {
      val who = plateWho(i)
      val name = nameOf(who)
      val role = roles(who.id)
      val cx = (plateX(i) * k).toFloat
      val top = (plateY(i) * k).toFloat
      val h = nameH + roleH + 5f
      val y = top - Constants.HEALTH_BAR_OFFSET_Y - h
      fontMedium.drawText(spriteBatch, name, cx - fontMedium.measureWidth(name, nameScale) / 2, y + 1f,
        GoldTextR, GoldTextG, GoldTextB, overlayAlpha, nameScale)
      fontMedium.drawText(spriteBatch, role, cx - fontMedium.measureWidth(role, roleScale) / 2, y + nameH + 2f,
        0.78f, 0.80f, 0.90f, overlayAlpha, roleScale)
      val mark = plateMark(i)
      if (mark == Selling) {
        // A coin, the items' own, as the purse has it: what is done here is spent
        val coin = ItemSprites.coin
        val size = markH * 1.15f
        if (coin != null) spriteBatch.draw(coin, cx - size / 2, y - 6f - markH / 2 + bob - size / 2, size, size, 1f, 1f, 1f, overlayAlpha)
      } else if (mark == Pouring) {
        // A mug of beer, foaming, rocking a little as it bobs: what is done here is drunk
        val mug = ItemSprites.mug
        val size = markH * 1.3f
        if (mug != null) {
          val tilt = Math.sin(animTickF * 0.05 + who.id).toFloat * 0.12f
          spriteBatch.drawRotated(mug, cx - size / 2, y - 6f - markH / 2 + bob - size / 2, size, size, tilt, 1f, 1f, 1f, overlayAlpha)
        }
      } else if (mark != NoMark) {
        val glyph = if (mark == Offering) "!" else "?"
        val mw = fontLarge.measureWidth(glyph, markScale)
        val my = y - 4f - markH + bob
        if (mark == Waiting)
          fontLarge.drawTextOutlinedHeavy(spriteBatch, glyph, cx - mw / 2, my, 0.72f, 0.75f, 0.84f, overlayAlpha, markScale)
        else
          fontLarge.drawTextOutlinedHeavy(spriteBatch, glyph, cx - mw / 2, my, GoldR, GoldG, GoldB, overlayAlpha, markScale)
      }
      i += 1
    }
  }
}

private[render] object NpcPainter {
  // The marks: none, a quest to take, one under way, one to hand in, a shop's keeper, a tavern's barkeep
  final val NoMark: Byte = 0
  final val Offering: Byte = 1
  final val Waiting: Byte = 2
  final val Returning: Byte = 3
  final val Selling: Byte = 4
  final val Pouring: Byte = 5

  /** Which mark hangs over `who`: a shop's keeper's coin, a tavern's barkeep's mug, or by where we are with
    * the first of their quests not handed in (`log`, ours). The zone's map marks them the same way
    * (hud/ZoneMapPainter). Allocates nothing. */
  def markOf(who: NpcDef, log: QuestLog): Byte = {
    if (who.keepsShop) return Selling
    if (who.keepsTavern) return Pouring
    val quests = QuestDef.givenBy(who)
    var i = 0
    while (i < quests.size) {
      val q = quests(i)
      log.state(q.id) match {
        case QuestState.None => return Offering
        case QuestState.Active => return if (log.isReady(q)) Returning else Waiting
        case _ =>
      }
      i += 1
    }
    NoMark
  }

  // The HUD's gold (hud/HudStyle), and its text's
  final val GoldR = 1f; final val GoldG = 0.788f; final val GoldB = 0.247f
  final val GoldTextR = 1f; final val GoldTextG = 0.831f; final val GoldTextB = 0.4f

  // How tall a plate's two lines and the mark stand, in the overlay's units
  final val NameUnits = 12.5f
  final val RoleUnits = 9.5f
  final val MarkUnits = 30f
}
