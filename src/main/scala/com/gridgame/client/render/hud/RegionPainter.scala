package com.gridgame.client.render
package hud

import com.gridgame.client.gl.DisplayFont.Face
import com.gridgame.client.i18n.Messages
import com.gridgame.common.WorldRegistry
import com.gridgame.common.model.{Region, WorldData}

/**
 * The MMO's part of the HUD (design/mmo.md), in the same glass as the rest (hud/HudStyle). Its world
 * has no clock, so where a match's clock goes is a pill naming the region we stand in (the
 * renderer's `currentRegion`), or the wilds between them; and walking into a region announces it, its
 * name lettered big where a kill is announced, in its theme's colours: gold for the hub, ember for the
 * volcano, violet for the night, sky for the sea and space, dusk for the snow, leaf for the green.
 * A region left and come back to within `QuietMs` isn't announced again: a border walked along would
 * announce it at every step. Nor is a zone's region walked into from the gate we came through: the
 * zone's name, lettered as we crossed, was its announcement.
 *
 * Through a gate into the next zone (client.zoneChange: the renderer darkens the frame as we go, and
 * lightens it as the next zone places us), the zone's name is lettered over the middle of the screen as
 * a region's is announced, in its colours, from the moment we go until a moment after we are there.
 */
private[render] final class RegionPainter(ctx: RenderContext) {
  import ctx._
  import HudStyle._

  private val style = new HudStyle(ctx)

  // How long a region's name is up as it is entered, and how long it fades over at the end
  private val ShowMs = 2600f
  private val FadeMs = 500f
  private val QuietMs = 20000L

  private var world: WorldData = _
  private var shown: Region = _                  // the region the pill names (null: the wilds)
  private var label: String = ""                 // the pill's words
  private var face: Face = Face.Leaf
  private var announced: Region = _              // the last region whose name went up, and when
  private var announcedAt = 0L
  private var title: String = ""
  private var titleFace: Face = Face.Leaf
  private var sWilds: String = _
  // Each region's name in capitals, made once a world, so a frame allocates nothing
  private val titles = new java.util.IdentityHashMap[Region, String]()
  private val pinX = new Array[Float](3)
  private val pinY = new Array[Float](3)
  // Each zone's name in capitals, and its colours, made once
  private val zoneTitles: Map[String, String] =
    WorldRegistry.MmoZones.map(z => z -> WorldRegistry.mmoZoneTitle(z).toUpperCase(java.util.Locale.ROOT)).toMap
  private var zoneTitlesWarm = false

  def draw(screenW: Int, screenH: Int): Unit = {
    drawZoneTitle(screenW, screenH)
    if (sWilds == null) sWilds = Messages.t("THE WILDS")
    val w = client.getWorld
    if (w ne world) {
      // A new world: its regions' names lettered now, not in the frame that first shows one
      world = w
      titles.clear()
      w.regions.foreach { r =>
        val t = r.name.toUpperCase(java.util.Locale.ROOT)
        titles.put(r, t)
        display.prewarm(t)
      }
      shown = null; label = sWilds; face = Face.Leaf
      announced = null; announcedAt = 0L
      // Come through a gate: the zone's name, just lettered over the frame, is its region's announcement
      // (a zone has its region and no other), so walking into it from the gate doesn't say it again
      if (client.zoneChange != null && w.regions.nonEmpty) { announced = w.regions.head; announcedAt = frameTimeMs }
    }
    // Nowhere yet until the server has put us somewhere: where we are drawn until then is a stand-in
    if (!client.isPlaced) return
    val r = currentRegion
    if (r ne shown) {
      shown = r
      label = if (r == null) sWilds else titles.getOrDefault(r, sWilds)
      face = faceOf(r)
      if (r != null && ((r ne announced) || frameTimeMs - announcedAt > QuietMs)) {
        announced = r; announcedAt = frameTimeMs
        title = label; titleFace = face
      }
    }
    drawPill(screenW)
    drawTitle(screenW, screenH)
  }

  /** The zone a gate leads into, lettered over the middle of the frame as it fades through it. */
  private def drawZoneTitle(screenW: Int, screenH: Int): Unit = {
    val zc = client.zoneChange
    if (zc == null) return
    val a = zc.titleAlpha(client.frameNanos)
    if (a <= 0f) return
    if (!zoneTitlesWarm) { zoneTitles.values.foreach(t => display.prewarm(t)); zoneTitlesWarm = true }
    val title = zoneTitles.getOrElse(zc.zone, "")
    val face = zoneFace(zc.zone)
    // A third of the way down: clear of the player in the middle as the light comes back, and of the HUD
    val cy = Math.round(screenH * 0.27f).toFloat
    beginShapes()
    shapeBatch.setAdditiveBlend(true)
    shapeBatch.fillOvalSoft(screenW / 2f, cy, 360f, 80f, face.midR, face.midG, face.midB, 0.20f * a, 0f, 40)
    shapeBatch.setAdditiveBlend(false)
    beginSprites()
    display.drawCentred(spriteBatch, title, screenW / 2f, cy, face, a, 1.05f)
  }

  /** A zone's colours, as its region's are lettered (faceOf, by its theme). */
  private def zoneFace(zone: String): Face = zone match {
    case "citadel" => Face.Gold
    case "cinderlands" => Face.Ember
    case "necropolis" => Face.Violet
    case "archipelago" | "colony" => Face.Sky
    case "tundra" => Face.Dusk
    case "dunes" => Face.Gold
    case _ => Face.Leaf
  }

  /** A region's colours, by its theme (its background), the hub's gold. */
  private def faceOf(r: Region): Face =
    if (r == null) Face.Leaf
    else if (r.hub) Face.Gold
    else r.background match {
      case "volcano" => Face.Ember
      case "night" => Face.Violet
      case "sea" | "space" => Face.Sky
      case "snow" => Face.Dusk
      case "desert" => Face.Gold
      case _ => Face.Leaf
    }

  /** Where a match's clock is: a pin in the region's colour, and its name. */
  private def drawPill(screenW: Int): Unit = {
    val textW = fontBody.measureWidth(label)
    val h = 42f
    val w = Math.round(14f + 16f + 10f + textW + 18f).toFloat
    val x = Math.round(screenW / 2f - w / 2f).toFloat
    val y = 12f
    style.glass(x, y, w, h, h / 2f)
    shapeBatch.strokeRoundedRectSmooth(x, y, w, h, h / 2f, 1.5f, face.midR, face.midG, face.midB, 0.55f, 0.3f)
    // A map pin: a drop, point down, with a hole in it
    val px = x + 14f + 8f; val py = y + h / 2f - 2f
    shapeBatch.fillOvalSmooth(px, py, 7f, 7f, face.midR, face.midG, face.midB, 1f)
    pinX(0) = px - 5.6f; pinY(0) = py + 4.2f
    pinX(1) = px + 5.6f; pinY(1) = py + 4.2f
    pinX(2) = px; pinY(2) = py + 12f
    shapeBatch.fillPolygon(pinX, pinY, 3, face.midR, face.midG, face.midB, 1f)
    shapeBatch.fillOvalSmooth(px, py, 2.6f, 2.6f, WellR, WellG, WellB, 1f)
    beginSprites()
    fontBody.drawText(spriteBatch, label, x + 14f + 16f + 10f, fontBody.digitsCentredOn(y + h / 2f), TextR, TextG, TextB, 1f)
  }

  /** The region just entered, lettered big where a kill is announced, popping in as a kill's title does. */
  private def drawTitle(screenW: Int, screenH: Int): Unit = {
    if (announced == null) return
    val since = (frameTimeMs - announcedAt).toFloat
    if (since < 0f || since > ShowMs) return
    val a = Math.min(1f, since / 80f) * Math.min(1f, (ShowMs - since) / FadeMs)
    val s = KillBannerPainter.pop(since, 1.5f) * 0.85f
    val cy = Math.round(Math.max(112f, screenH * 0.2f)).toFloat
    beginShapes()
    shapeBatch.setAdditiveBlend(true)
    shapeBatch.fillOvalSoft(screenW / 2f, cy, 300f, 70f, titleFace.midR, titleFace.midG, titleFace.midB, 0.22f * a, 0f, 40)
    shapeBatch.setAdditiveBlend(false)
    beginSprites()
    display.drawCentred(spriteBatch, title, screenW / 2f, cy, titleFace, a, s)
  }
}
