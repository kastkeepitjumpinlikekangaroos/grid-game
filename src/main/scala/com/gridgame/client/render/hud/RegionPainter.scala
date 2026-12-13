package com.gridgame.client.render
package hud

import com.gridgame.client.gl.DisplayFont.Face
import com.gridgame.client.i18n.Messages
import com.gridgame.common.WorldRegistry
import com.gridgame.common.model.{Region, WaveWord}

/**
 * The MMO's part of the HUD (design/mmo.md), in the same glass as the rest (hud/HudStyle). Its world
 * has no clock, so where a match's clock goes is a pill naming the region we stand in (the
 * renderer's `currentRegion`), or the wilds between them; and walking into a region announces it, its
 * name lettered big where a kill is announced, in its theme's colours: gold for the hub, ember for the
 * volcano, violet for the night, sky for the sea and space, dusk for the snow, leaf for the green.
 * A region left and come back to within `RegionTitles.QuietMs` isn't announced again: a border walked along would
 * announce it at every step. Nor is a zone's region walked into from the gate we came through: the
 * zone's name, lettered as we crossed, was its announcement. Which region is named and which lettered,
 * and when, is `RegionTitles`' to say; this draws it.
 *
 * Through a gate into the next zone (client.zoneChange: the renderer darkens the frame as we go, and
 * lightens it as the next zone places us), the zone's name is lettered over the middle of the screen as
 * a region's is announced, in its colours, from the moment we go until a moment after we are there.
 *
 * **A wonder is named as a region is** (design/mmo.md, *Wonders*: a place out in a zone's wilds made to be found,
 * the renderer's `currentWonder`): the pill says its name while we stand in it, where it said THE WILDS, and
 * walking into it letters its name big in its zone's colours under a line of small capitals, DISCOVERED, which is
 * what tells a find from a town walked into.
 *
 * While a town wants us (we broke its peace: design/mmo.md, *Townsfolk*), a pill in a notice's berry
 * hangs under the region's, saying whose people are after us, its dot beating, for as long as the
 * server says so (client.wantedByTown).
 *
 * In an adventure's hall (design/mmo.md, *Adventures*) a pill under the region's says how its waves stand
 * (client.waveWord: AdventureWaves): the wave under way and how many of it are left, in gold; the next coming and
 * its seconds; a wave cleared; and, in berry, the party fallen and when the waves begin again. Its words are made
 * when what they say changes (a second of a countdown among it), never per frame.
 */
private[render] final class RegionPainter(ctx: RenderContext) {
  import RegionPainter.zoneFace
  import ctx._
  import HudStyle._

  private val style = new HudStyle(ctx)

  // How long a region's name is up as it is entered (RegionTitles), and how long it fades over at the end
  private val ShowMs = RegionTitles.ShowMs.toFloat
  private val FadeMs = 500f

  private val said = new RegionTitles
  private var shown: Region = _                  // the region the pill's words are of (null: the wilds)
  private var label: String = ""                 // the pill's words
  private var face: Face = Face.Leaf
  private var sWilds: String = _
  private var sDiscovered: String = _
  // Each region's name in capitals, made once a world, so a frame allocates nothing
  private val titles = new java.util.IdentityHashMap[Region, String]()
  private val pinX = new Array[Float](3)
  private val pinY = new Array[Float](3)
  // Each zone's name in capitals, and its colours, made once
  private val zoneTitles: Map[String, String] =
    WorldRegistry.MmoAllZones.map(z => z -> WorldRegistry.mmoZoneTitle(z).toUpperCase(java.util.Locale.ROOT)).toMap
  private var zoneTitlesWarm = false
  // What the wanted pill says, made again only when the town it names changes
  private var wantedFor: Region = _
  private var wantedLabel: String = _
  // What the waves' pill says, and what it was made for (word, wave, left, seconds)
  private var waveLabel: String = _
  private var waveFor: Long = Long.MinValue

  def draw(screenW: Int, screenH: Int): Unit = {
    drawZoneTitle(screenW, screenH)
    if (sWilds == null) { sWilds = Messages.t("THE WILDS"); sDiscovered = Messages.t("DISCOVERED") }
    val w = client.getWorld
    val placed = client.isPlaced
    // Come through a gate (a crossing's, under way or just over): the zone's name, lettered over the
    // frame, is its region's announcement (a zone has its region and no other). Where we are, by name, is
    // a wonder if we stand in one (they lie out in the wilds, in no region), else our region
    if (said.frame(w, currentRegion, currentWonder, placed, client.zoneChange != null, frameTimeMs)) {
      // A new world: its regions' names lettered now, not in the frame that first shows one, and its wonders'
      titles.clear()
      (w.regions ++ w.wonders).foreach { r =>
        val t = r.name.toUpperCase(java.util.Locale.ROOT)
        titles.put(r, t)
        display.prewarm(t)
      }
      // and, in a world with gates, the names of the zones they lead to, which a crossing letters
      // over its fade: made the frame the first crossing began, they held it 10 ms as the dark came
      if (!zoneTitlesWarm && w.gateCount > 0) { zoneTitles.values.foreach(t => display.prewarm(t)); zoneTitlesWarm = true }
      shown = null; label = sWilds; face = Face.Leaf
    }
    // Nowhere yet until the server has put us somewhere: where we are drawn until then is a stand-in
    if (!placed) return
    val r = said.shown
    if (r ne shown) {
      shown = r
      label = if (r == null) sWilds else titles.getOrDefault(r, sWilds)
      face = faceOf(r)
    }
    drawPill(screenW)
    if (client.wantedByTown && !client.getIsDead) drawWanted(screenW)
    else if (client.waveWord >= 0 && client.inAnAdventure) drawWaves(screenW)
    drawTitle(screenW, screenH)
  }

  /** Under the region's pill in an adventure's hall: how its waves stand. */
  private def drawWaves(screenW: Int): Unit = {
    val word = client.waveWord
    val n = client.waveNumber
    val left = client.waveLeft
    val secs = client.waveSecondsLeft(System.currentTimeMillis())
    val key = (((word.toLong * 4096L + n) * 4096L + left) * 4096L) + secs
    if (key != waveFor) {
      waveFor = key
      waveLabel = RegionPainter.waveText(word, n, left, secs)
    }
    val fallen = word == 3
    val textW = fontBody.measureWidth(waveLabel)
    val h = 38f
    val w = Math.round(textW + 54f).toFloat
    val x = Math.round(screenW / 2f - w / 2f).toFloat
    val y = 12f + 42f + 8f
    if (fallen) style.tintedGlass(x, y, w, h, h / 2f, BerryR, BerryG, BerryB, 0.85f)
    else style.tintedGlass(x, y, w, h, h / 2f, GoldR, GoldG, GoldB, 0.55f)
    // A dot in its colour, whole while a wave is in the hall, a ring while the hall waits for the next
    val r = if (fallen) BerryR else GoldR
    val g = if (fallen) BerryG else GoldG
    val b = if (fallen) BerryB else GoldB
    if (word == 1) shapeBatch.fillOvalSmooth(x + 22f, y + h / 2f, 5.5f, 5.5f, r, g, b, 1f)
    else shapeBatch.strokeOvalSmooth(x + 22f, y + h / 2f, 5f, 5f, 1.6f, r, g, b, 1f)
    beginSprites()
    fontBody.drawText(spriteBatch, waveLabel, x + 36f, fontBody.digitsCentredOn(y + h / 2f), TextR, TextG, TextB, 1f)
  }

  /** Under the region's pill while a town wants us: whose people are after us, in a notice's berry. */
  private def drawWanted(screenW: Int): Unit = {
    val town = client.wantedBy
    if (wantedLabel == null || (town ne wantedFor)) {
      wantedFor = town
      wantedLabel =
        if (town != null) Messages.t("Wanted: the people of {0} are after you", town.name)
        else Messages.t("Wanted: the townsfolk are after you")
    }
    val textW = fontBody.measureWidth(wantedLabel)
    val h = 38f
    val w = Math.round(textW + 54f).toFloat
    val x = Math.round(screenW / 2f - w / 2f).toFloat
    val y = 12f + 42f + 8f
    style.tintedGlass(x, y, w, h, h / 2f, BerryR, BerryG, BerryB, 0.85f)
    // Its dot beats, twice a second, from when the town first wanted us
    val since = Math.max(0L, frameTimeMs - client.wantedSince)
    val beat = 0.5f + 0.5f * Math.cos(since * (Math.PI * 2 / 500.0)).toFloat
    shapeBatch.fillOvalSmooth(x + 22f, y + h / 2f, 4.5f + 1.5f * beat, 4.5f + 1.5f * beat, BerryR, BerryG, BerryB, 0.7f + 0.3f * beat)
    beginSprites()
    fontBody.drawText(spriteBatch, wantedLabel, x + 36f, fontBody.digitsCentredOn(y + h / 2f), TextR, TextG, TextB, 1f)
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

  /** A region's colours, by its theme (its background's: Backgrounds), the hub's gold. */
  private def faceOf(r: Region): Face =
    if (r == null) Face.Leaf
    else if (r.hub) Face.Gold
    else Backgrounds.of(r.background).face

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
    val region = said.title
    if (region == null) return
    val since = (frameTimeMs - said.titleAt).toFloat
    if (since < 0f || since > ShowMs) return
    val title = titles.getOrDefault(region, "")
    val titleFace = faceOf(region)
    val a = Math.min(1f, since / 80f) * Math.min(1f, (ShowMs - since) / FadeMs)
    val s = KillBannerPainter.pop(since, 1.5f) * 0.85f
    val cy = Math.round(Math.max(112f, screenH * 0.2f)).toFloat
    beginShapes()
    shapeBatch.setAdditiveBlend(true)
    shapeBatch.fillOvalSoft(screenW / 2f, cy, 300f, 70f, titleFace.midR, titleFace.midG, titleFace.midB, 0.22f * a, 0f, 40)
    shapeBatch.setAdditiveBlend(false)
    beginSprites()
    display.drawCentred(spriteBatch, title, screenW / 2f, cy, titleFace, a, s)
    // A wonder's, under a line that says it was found
    if (said.discovered) {
      val line = sDiscovered
      val lx = Math.round(screenW / 2f - fontBody.measureWidth(line) / 2f).toFloat
      val ly = cy - 58f
      // in its zone's colour over its own shade, so it reads on snow and on a night's ground alike
      fontBody.drawText(spriteBatch, line, lx + 1.5f, ly + 1.5f, 0.04f, 0.03f, 0.08f, 0.75f * a)
      fontBody.drawText(spriteBatch, line, lx, ly, Math.min(1f, titleFace.midR * 0.5f + 0.5f),
        Math.min(1f, titleFace.midG * 0.5f + 0.5f), Math.min(1f, titleFace.midB * 0.5f + 0.5f), a)
    }
  }
}

private[render] object RegionPainter {
  /** What the waves' pill says in an adventure's hall (design/mmo.md, *Adventures*): the wave under way and how many of
    * it are left (`word` UNDER_WAY), the next coming and its seconds (COMING), a wave cleared and the seconds to the
    * next (CLEARED), and the party fallen and when the waves begin again (FALLEN). */
  def waveText(word: Int, n: Int, left: Int, secs: Int): String = word match {
    case WaveWord.COMING => Messages.t("Wave {0} in {1}s", Integer.valueOf(n), Integer.valueOf(secs))
    case WaveWord.UNDER_WAY => Messages.t("Wave {0}: {1} left", Integer.valueOf(n), Integer.valueOf(left))
    case WaveWord.CLEARED => Messages.t("Wave {0} cleared: the next in {1}s", Integer.valueOf(n), Integer.valueOf(secs))
    case _ => Messages.t("Your party fell: the waves begin again in {0}s", Integer.valueOf(secs))
  }

  /** A zone's colours, as its region's are lettered (faceOf, by its theme): its name over the fade through a
    * gate, and on its map (ZoneMapPainter). */
  def zoneFace(zone: String): Face = zone match {
    case "citadel" => Face.Gold
    case "cinderlands" => Face.Ember
    case "necropolis" => Face.Violet
    case "archipelago" | "colony" => Face.Sky
    case "tundra" => Face.Dusk
    case "dunes" => Face.Gold
    case "hollow" => Face.Pumpkin
    case "tangle" => Face.Jungle
    case "aerie" => Face.Brass
    case "shogunate" => Face.Blossom
    case "metropolis" => Face.Neon
    case "arcanum" => Face.Arcane
    case "carnival" => Face.Carnival
    case "ironpeaks" => Face.Iron
    case "reef" => Face.Reef
    // A building's inside: lamplight's gold, whichever town it is in
    case z if WorldRegistry.isMmoInterior(z) => Face.Gold
    // An adventure: its zone's
    case z if WorldRegistry.isMmoAdventure(z) => zoneFace(WorldRegistry.mmoAdventureZoneOf(z))
    case _ => Face.Leaf
  }
}
