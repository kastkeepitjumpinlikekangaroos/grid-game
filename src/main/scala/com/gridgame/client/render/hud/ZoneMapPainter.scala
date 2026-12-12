package com.gridgame.client.render
package hud

import com.gridgame.client.gl.{DisplayFont, GLTexture}
import com.gridgame.client.i18n.Messages
import com.gridgame.client.render.world.NpcPainter
import com.gridgame.common.WorldRegistry
import com.gridgame.common.model.{Gate, Npc, Region, WorldData}

/**
 * The map of the zone we are in, which Tab (a controller's Back) holds up in the MMO's world where a match
 * has its scoreboard (design/mmo.md, *The zone's map*): over most of the screen, between the HUD's top row
 * and its tray, which stay showing, in the menus' dark glass. Let go of, it goes; the game goes on under it.
 *
 * The zone's ground seen from above and laid as the match lays it, a diamond, so up on the map is up on the
 * screen and a way walked on the screen is the same way on the map (the picture: ZoneMaps, made by whoever
 * loaded the map, handed to the GPU with the world's first frame; where it lies: ZoneMapLayout). On it:
 *
 *  - **us**, a gold arrow the way we are going, a ring going out from it;
 *  - **the town**, ringed in gold and named over it, and in it its buildings' doors: a coin for the shop, a
 *    mug for the tavern, a chest for the bank (inside one, the way out, named);
 *  - **each gate out of the zone**, an arrow pointing through it and the name of the zone it leads into;
 *  - **the zone's people**, each where they stand, with the mark the world hangs over them (a gold `!` for a
 *    quest to take, a gold `?` for one to hand in, a grey `?` for one under way): the ones out in the wilds,
 *    whom nothing else points to, as much as the town's;
 *  - **its wonders**, a violet star and their names;
 *  - **its camps of mobs**: those round us, a screen or two, small berry dots fading out with the distance;
 *    every camp of a mob a quest of ours still wants killed, a dot over its land; and the nearest few of those,
 *    larger, a ring beating out from each (of the six to nine hundred camps a zone four times as wide has,
 *    every one drawn was a carpet over its lands and the town a thumbnail under it);
 *  - **an escort's way home** (design/mmo.md, *Escorts*): the gate the traveller walking with us goes
 *    through next, or their town, ringed in gold and beating.
 *
 * Never the chest of gold: where it hides is for finding (design/mmo.md, *The chest*). Nor anyone else: the
 * map is the zone's, not who is in it.
 *
 * Allocates nothing as it draws: a world's marks and words are found once, as the world is new, and the
 * marks' states again only when our quests change (`GameClient.questsVersion`).
 */
private[render] final class ZoneMapPainter(ctx: RenderContext) {
  import ctx._
  import HudStyle._
  import ZoneMapPainter._

  private val style = new HudStyle(ctx)
  private val layout = new ZoneMapLayout

  // ── The world it is for ──────────────────────────────────────────────────
  private var forWorld: WorldData = _
  private var texture: GLTexture = _
  // Its picture on its way to the GPU, a band a frame; and the last world's, given back the frame after its last
  private var upload: ZoneMapUpload = _
  private var retired: GLTexture = _
  // The map in cells, and how far across and down its picture's texture it reaches (ZoneMapPicture.u1, v1)
  private var mapW = 0; private var mapH = 0; private var mapU = 1f; private var mapV = 1f
  private var interior = false
  private var title = ""
  private var face: DisplayFont.Face = DisplayFont.Face.Gold
  private var towns: Array[Region] = Array.empty
  private var townNames: Array[String] = Array.empty
  private var wonders: Array[Region] = Array.empty
  private var gates: Array[Gate] = Array.empty
  private var gateIndex: Array[Int] = Array.empty // each one's place in the world's gates
  private var gateSide: Array[Int] = Array.empty
  private var gateNames: Array[String] = Array.empty
  private var doors: Array[Gate] = Array.empty
  private var doorKind: Array[Int] = Array.empty
  private var doorNames: Array[String] = Array.empty
  private var npcs: Array[Npc] = Array.empty
  private var campX: Array[Int] = Array.empty
  private var campY: Array[Int] = Array.empty
  private var campMob: Array[Byte] = Array.empty
  // ...and what our quests make of it, as they last were
  private var marksAt = Int.MinValue
  private var npcMark: Array[Byte] = Array.empty
  private var npcHere: Array[Boolean] = Array.empty
  private var campWanted: Array[Boolean] = Array.empty
  private var escortWay = ZoneMapLayout.NoWay

  private var sEyebrow: String = _

  // Our heading on the map, a unit across the screen: the way we were last seen going
  private var headX = 0f; private var headY = -1f
  private var lastX = 0.0; private var lastY = 0.0
  // whether we were drawn the frame before, so where we were then says which way we are going
  private var tracked = false

  // The names placed this frame, each one's middle and size (so none is laid over another)
  private val labelX = new Array[Float](MostLabels)
  private val labelY = new Array[Float](MostLabels)
  private val labelW = new Array[Float](MostLabels)
  private val labelH = new Array[Float](MostLabels)
  private var labels = 0

  // The camps a quest of ours wants that are nearest us this frame, nearest first, and how far each is (squared)
  private val nearCamp = new Array[Int](ZoneMapLayout.BeatNearest)
  private val nearDist = new Array[Double](ZoneMapLayout.BeatNearest)
  private var nearCount = 0

  // Scratch for the arrows
  private val polyX = new Array[Float](4)
  private val polyY = new Array[Float](4)

  /** The world drawn is `world`. The render thread's, every frame in the MMO's world: nothing but a look
    * unless the world is new, or its picture is on its way to the GPU.
    *
    * **A world's first frame hands the GPU nothing of its map** (render/CLAUDE.md, *A world's first frame*): its
    * marks and their words are the map's, found by whoever loaded it ([[ZoneMapMarks]]), and its picture goes to
    * the GPU a band a frame in the frames after ([[ZoneMapUpload]]), with the last world's picture given back,
    * or the rest of it at once if the card is held up first. Handed over whole with the world's first frame, as
    * it was until 2026-12-12, a zone four times as wide's picture was 2 to 3 ms of that frame. */
  def setWorld(world: WorldData): Unit = {
    if (world ne forWorld) { newWorld(world); return }
    // The frames after its first: the last world's picture given back, and this one's a band nearer the GPU
    if (retired != null) { retired.dispose(); retired = null }
    if (upload != null) {
      upload.step()
      if (upload.done) { texture = upload.texture; upload = null }
    }
  }

  private def newWorld(world: WorldData): Unit = {
    forWorld = world
    // (given back in the next frame: this one hands the GPU nothing, nor takes anything back)
    if (texture != null) { if (retired != null) retired.dispose(); retired = texture; texture = null }
    if (upload != null) { upload.dispose(); upload = null }
    marksAt = Int.MinValue
    if (!ZoneMaps.wanted(world)) {
      towns = Array.empty; wonders = Array.empty; gates = Array.empty; doors = Array.empty; npcs = Array.empty
      campX = Array.empty; campY = Array.empty; campMob = Array.empty
      return
    }
    val zone = client.zoneHere
    // (a building's inside, or an adventure's hall: a room, no town on it to name)
    interior = zone != null && WorldRegistry.isMmoBeyondADoor(zone)
    // Made by whoever loaded the map (made now for a map nobody did: a dev tool's)
    val picture = ZoneMaps.of(world)
    // A building's inside is drawn many times its size: crisp, cell by cell, not a blur
    upload = new ZoneMapUpload(picture, crisp = picture.w + picture.h < CrispUnder)
    mapW = picture.w; mapH = picture.h; mapU = picture.u1; mapV = picture.v1

    title = if (zone != null) WorldRegistry.mmoZoneTitle(zone).toUpperCase(java.util.Locale.ROOT)
            else world.name.toUpperCase(java.util.Locale.ROOT)
    face = if (zone != null) RegionPainter.zoneFace(zone) else DisplayFont.Face.Gold
    // (letters the crossing's fade has lettered already: a look)
    display.prewarm(title)
    if (sEyebrow == null) sEyebrow = Messages.t("Map").toUpperCase(Messages.currentLocale)

    val marks = ZoneMaps.marksOf(world)
    towns = if (interior) Array.empty else marks.towns
    townNames = if (interior) Array.empty else marks.townNames
    wonders = marks.wonders
    gates = marks.gates
    gateIndex = marks.gateIndex
    gateSide = marks.gateSide
    gateNames = marks.gateNames
    doors = marks.doors
    doorKind = marks.doorKind
    doorNames = marks.doorNames
    // The tavern's mug is an atlas of its own, loaded the first time it is drawn: as the first world with a
    // tavern comes (the session's first, the hub's town), not as the map comes up
    if (doorKind.contains(Tavern)) ItemSprites.mug
    npcs = marks.npcs
    npcMark = new Array[Byte](npcs.length)
    npcHere = new Array[Boolean](npcs.length)
    campX = marks.campX; campY = marks.campY; campMob = marks.campMob
    campWanted = new Array[Boolean](campX.length)
  }

  /** What our quests make of the marks: each person's mark and whether they stand where the map has them,
    * which camps a quest still wants, and an escort's way home. Again only when our quests change. */
  private def markQuests(): Unit = {
    val version = client.questsVersion
    if (version == marksAt) return
    marksAt = version
    val log = client.questLog
    var i = 0
    while (i < npcs.length) {
      npcMark(i) = NpcPainter.markOf(npcs(i).who, log)
      npcHere(i) = client.standsHere(npcs(i).who)
      i += 1
    }
    i = 0
    while (i < campMob.length) { campWanted(i) = campMob(i) != 0 && ZoneMapLayout.wanted(campMob(i), log); i += 1 }
    escortWay = ZoneMapLayout.escortWay(forWorld, client.zoneHere, log)
  }

  /** Hold the map up this frame, or not. */
  def draw(shown: Boolean, screenW: Int, screenH: Int): Unit = {
    // Held up before its picture is all on the GPU (in the moment after a crossing): the rest of it now
    if (shown && texture == null && upload != null) { upload.finish(); texture = upload.texture; upload = null }
    if (!shown || texture == null) { tracked = false; return }
    markQuests()
    val sw = screenW.toFloat; val sh = screenH.toFloat
    // The card: the scoreboard's, clear of the HUD's top row (our score, where we are) and its tray
    val px = Math.max(20f, Math.round(sw * 0.06f).toFloat)
    val py = Math.max(ScoreboardPainter.TopClear, Math.round(sh * 0.07f).toFloat)
    val pw = sw - px * 2
    val ph = sh - py - Math.max(ScoreboardPainter.BottomClear, Math.round(sh * 0.07f).toFloat)
    layout.fit(mapW, mapH, px + 16f, py + 16f, pw - 32f, ph - 32f)
    val k = layout.k
    val beat = ((frameTimeMs % BeatMs).toFloat / BeatMs)

    // ── The card ──
    beginShapes()
    val shadeA = 0.38f
    shapeBatch.fillRect(0f, 0f, sw, py, 0.01f, 0.015f, 0.04f, shadeA)
    shapeBatch.fillRect(0f, py + ph, sw, sh - py - ph, 0.01f, 0.015f, 0.04f, shadeA)
    shapeBatch.fillRect(0f, py, px, ph, 0.01f, 0.015f, 0.04f, shadeA)
    shapeBatch.fillRect(px + pw, py, sw - px - pw, ph, 0.01f, 0.015f, 0.04f, shadeA)
    val corner = 18f
    shapeBatch.fillRect(px, py, corner, corner, 0.01f, 0.015f, 0.04f, shadeA)
    shapeBatch.fillRect(px + pw - corner, py, corner, corner, 0.01f, 0.015f, 0.04f, shadeA)
    shapeBatch.fillRect(px, py + ph - corner, corner, corner, 0.01f, 0.015f, 0.04f, shadeA)
    shapeBatch.fillRect(px + pw - corner, py + ph - corner, corner, corner, 0.01f, 0.015f, 0.04f, shadeA)
    // Glass nothing reads through (the name plates under it are white text too), as the scoreboard's
    shapeBatch.fillRoundedRectGradient(px, py, pw, ph, 18f, 0.05f, 0.07f, 0.15f, 0.995f, 0.03f, 0.04f, 0.09f, 1f)
    shapeBatch.strokeRoundedRect(px, py, pw, ph, 18f, 1f, 1f, 1f, 1f, 0.10f)
    shapeBatch.strokeLine(px + 20f, py + 0.5f, px + pw - 20f, py + 0.5f, 1f, 1f, 1f, 1f, 0.15f)

    // ── The ground ──
    beginSprites()
    // (the picture's texels are a cell each, or a square of several on a big zone: the map's corners are
    // where they are in it either way)
    val u1 = mapU; val v1 = mapV
    spriteBatch.drawQuad(texture,
      layout.cornerX(0, 0), layout.cornerY(0, 0), 0f, 0f,
      layout.cornerX(mapW, 0), layout.cornerY(mapW, 0), u1, 0f,
      layout.cornerX(mapW, mapH), layout.cornerY(mapW, mapH), u1, v1,
      layout.cornerX(0, mapH), layout.cornerY(0, mapH), 0f, v1)

    // ── The marks ──
    beginShapes()
    // The zone's own ground's edge, a hairline: past it is the zone across, never stood on
    val w = forWorld
    if (w.playWidth < mapW || w.playHeight < mapH) {
      val x0 = w.playX; val y0 = w.playY; val x1 = x0 + w.playWidth; val y1 = y0 + w.playHeight
      polyX(0) = layout.cornerX(x0, y0); polyY(0) = layout.cornerY(x0, y0)
      polyX(1) = layout.cornerX(x1, y0); polyY(1) = layout.cornerY(x1, y0)
      polyX(2) = layout.cornerX(x1, y1); polyY(2) = layout.cornerY(x1, y1)
      polyX(3) = layout.cornerX(x0, y1); polyY(3) = layout.cornerY(x0, y1)
      shapeBatch.strokePathSmooth(polyX, polyY, null, 4, true, 1.2f, 0f, 1f, 1f, 1f, 0.22f)
    }
    // The town, ringed (a disc of cells is an oval twice as wide as it is tall on the screen)
    var i = 0
    while (i < towns.length) {
      val t = towns(i)
      val cx = layout.sx(t.x, t.y); val cy = layout.sy(t.x, t.y)
      val rx = (t.radius * k * Sqrt2).toFloat; val ry = rx * 0.5f
      shapeBatch.fillOvalSmooth(cx, cy, rx, ry, GoldR, GoldG, GoldB, 0.07f)
      shapeBatch.strokeOvalSmooth(cx, cy, rx, ry, 1.5f, GoldR, GoldG, GoldB, 0.55f)
      if (escortWay == ZoneMapLayout.IntoTown) beating(cx, cy, rx, ry, beat, GoldR, GoldG, GoldB)
      i += 1
    }
    // The camps (design/mmo.md, *The zone's map*): of the six to nine hundred a zone has, drawn every one they
    // were a carpet over its lands. Those round us, a screen or two, fading out with the distance (what is about
    // to be met); every camp of a mob a quest of ours still wants, a dot over its land (where to hunt); and the
    // nearest of those to us, beating (the way to go)
    val placed = client.isPlaced && !client.inNeitherZone
    val ux = client.visualPosX; val uy = client.visualPosY
    nearCount = ZoneMapLayout.nearestWanted(campX, campY, campWanted, placed, ux, uy, nearCamp, nearDist)
    i = 0
    while (i < campX.length) {
      if (!campWanted(i) && placed) {
        val a = ZoneMapLayout.nearAlpha(campX(i) - ux, campY(i) - uy)
        if (a > 0f) {
          val cx = layout.sx(campX(i), campY(i)); val cy = layout.sy(campX(i), campY(i))
          shapeBatch.fillOvalSmooth(cx, cy, 3.4f, 3.4f, 0.10f, 0.02f, 0.05f, 0.55f * a)
          shapeBatch.fillOvalSmooth(cx, cy, 2.4f, 2.4f, BerryR, BerryG, BerryB, 0.8f * a)
        }
      }
      i += 1
    }
    i = 0
    while (i < campX.length) {
      if (campWanted(i) && !beats(i)) {
        val cx = layout.sx(campX(i), campY(i)); val cy = layout.sy(campX(i), campY(i))
        shapeBatch.fillOvalSmooth(cx, cy, 3.6f, 3.6f, 0.12f, 0.02f, 0.05f, 0.6f)
        shapeBatch.fillOvalSmooth(cx, cy, 2.6f, 2.6f, BerryR, BerryG, BerryB, 0.95f)
      }
      i += 1
    }
    var n = 0
    while (n < nearCount) {
      val c = nearCamp(n)
      val cx = layout.sx(campX(c), campY(c)); val cy = layout.sy(campX(c), campY(c))
      val r = 5f + 9f * beat
      shapeBatch.strokeOvalSmooth(cx, cy, r, r, 1.5f, BerryR, BerryG, BerryB, 0.9f * (1f - beat))
      shapeBatch.fillOvalSmooth(cx, cy, 5f, 5f, 0.12f, 0.02f, 0.05f, 0.8f)
      shapeBatch.fillOvalSmooth(cx, cy, 3.8f, 3.8f, BerryR, BerryG, BerryB, 1f)
      n += 1
    }
    // The wonders: a violet star
    i = 0
    while (i < wonders.length) {
      val r = wonders(i)
      val cx = layout.sx(r.x, r.y); val cy = layout.sy(r.x, r.y)
      shapeBatch.fillOvalSmooth(cx, cy, 8f, 8f, 0.06f, 0.03f, 0.14f, 0.6f)
      shapeBatch.fillStarFlare(cx, cy, 10f, 3.2f, 0f, 1f, VioletR, VioletG, VioletB, 1f)
      shapeBatch.fillOvalSmooth(cx, cy, 2.2f, 2.2f, 1f, 1f, 1f, 1f)
      i += 1
    }
    // The gates: a well on each, rimmed in sky (an escort's next in gold, beating), an arrow in it pointing
    // out through it
    i = 0
    while (i < gates.length) {
      val g = gates(i)
      val gx = g.padX + (g.padWidth - 1) / 2.0; val gy = g.padY + (g.padHeight - 1) / 2.0
      val cx = layout.sx(gx, gy); val cy = layout.sy(gx, gy)
      val ox = ZoneMapLayout.OutX(gateSide(i)); val oy = ZoneMapLayout.OutY(gateSide(i))
      val ours = escortWay == gateIndex(i)
      val r = if (ours) GoldR else SkyR; val gr = if (ours) GoldG else SkyG; val b = if (ours) GoldB else SkyB
      if (ours) beating(cx, cy, GateR, GateR, beat, GoldR, GoldG, GoldB)
      shapeBatch.fillOvalSmooth(cx, cy, GateR, GateR, WellR, WellG, WellB, 0.95f)
      shapeBatch.strokeOvalSmooth(cx, cy, GateR, GateR, 1.5f, r, gr, b, 0.95f)
      arrow(cx - ox * 5.5f, cy - oy * 5.5f, ox, oy, 11f, 10f, r, gr, b)
      i += 1
    }
    // The doors' wells, under their pictures
    i = 0
    while (i < doors.length) {
      if (doorKind(i) < WayOut) {
        val cx = doorX(i); val cy = doorY(i)
        shapeBatch.fillOvalSmooth(cx, cy, 9.5f, 9.5f, WellR, WellG, WellB, 0.9f)
        shapeBatch.strokeOvalSmooth(cx, cy, 9.5f, 9.5f, 1.2f, GoldR, GoldG, GoldB, 0.7f)
      }
      i += 1
    }
    // The people: a well each, gold-rimmed, their mark to go in it
    i = 0
    while (i < npcs.length) {
      if (npcHere(i)) {
        val n = npcs(i)
        val cx = layout.sx(n.x, n.y); val cy = layout.sy(n.x, n.y)
        val m = npcMark(i)
        val lit = m == NpcPainter.Offering || m == NpcPainter.Returning
        val r = if (m == NpcPainter.NoMark) 3.5f else 8f
        if (lit) shapeBatch.fillOvalSoft(cx, cy, r + 6f, r + 6f, GoldR, GoldG, GoldB, 0.35f, 0f, 16)
        shapeBatch.fillOvalSmooth(cx, cy, r, r, WellR, WellG, WellB, 0.95f)
        shapeBatch.strokeOvalSmooth(cx, cy, r, r, 1.2f, if (lit) GoldR else MutedR, if (lit) GoldG else MutedG,
          if (lit) GoldB else MutedB, 0.9f)
        if (m == NpcPainter.NoMark) shapeBatch.fillOvalSmooth(cx, cy, 1.8f, 1.8f, GoldR, GoldG, GoldB, 1f)
      }
      i += 1
    }

    // ── The pictures and the words ──
    // Each door's picture
    beginSprites()
    i = 0
    while (i < doors.length) {
      val region = doorKind(i) match {
        case Shop => ItemSprites.coin
        case Tavern => ItemSprites.mug
        case Bank => ItemSprites.chest(open = false)
        case _ => null
      }
      if (region != null) spriteBatch.draw(region, doorX(i) - 9f, doorY(i) - 9f, 18f, 18f, 1f, 1f, 1f, 1f)
      i += 1
    }
    // The people's marks, as the world hangs them over them
    i = 0
    while (i < npcs.length) {
      if (npcHere(i)) {
        val n = npcs(i)
        val cx = layout.sx(n.x, n.y); val cy = layout.sy(n.x, n.y)
        npcMark(i) match {
          case NpcPainter.Offering => centred(fontBody, "!", cx, cy, GoldTextR, GoldTextG, GoldTextB)
          case NpcPainter.Returning => centred(fontBody, "?", cx, cy, GoldTextR, GoldTextG, GoldTextB)
          case NpcPainter.Waiting => centred(fontBody, "?", cx, cy, MutedR, MutedG, MutedB)
          case NpcPainter.Selling =>
            val coin = ItemSprites.coin
            if (coin != null) spriteBatch.draw(coin, cx - 7f, cy - 7f, 14f, 14f, 1f, 1f, 1f, 1f)
          case NpcPainter.Pouring =>
            val mug = ItemSprites.mug
            if (mug != null) spriteBatch.draw(mug, cx - 8f, cy - 8f, 16f, 16f, 1f, 1f, 1f, 1f)
          case _ =>
        }
      }
      i += 1
    }
    // The names, none over another, each the first of its places clear of the names placed before it (the
    // first of them if none is): the zones the gates lead into first, inside the map from them (further in),
    // since a gate's name means nothing away from it; the town's over its ring, or under it, or further off;
    // the wonders' under their stars, over them, or beside; the way out of a building under its door, or
    // over it
    labels = 0
    i = 0
    while (i < gates.length) {
      val g = gates(i)
      val gx = g.padX + (g.padWidth - 1) / 2.0; val gy = g.padY + (g.padHeight - 1) / 2.0
      val ox = ZoneMapLayout.OutX(gateSide(i)); val oy = ZoneMapLayout.OutY(gateSide(i))
      val name = gateNames(i)
      val w = labelWidth(fontTiny, name); val h = LabelH
      // Inside the map from the gate: as far in as keeps the whole label clear of its well, or further
      val d0 = GateR + 6f + Math.abs(ox) * w / 2f + Math.abs(oy) * h / 2f
      val gsx = layout.sx(gx, gy); val gsy = layout.sy(gx, gy)
      var d = d0
      var tries = 0
      while (tries < 4 && !clear(gsx - ox * d, gsy - oy * d, w, h)) { d += h + 6f; tries += 1 }
      if (tries == 4) d = d0
      put(gsx - ox * d, gsy - oy * d, w, h)
      val ours = escortWay == gateIndex(i)
      label(fontTiny, name, gsx - ox * d, gsy - oy * d,
        if (ours) GoldTextR else TextR, if (ours) GoldTextG else TextG, if (ours) GoldTextB else TextB,
        if (ours) GoldR else SkyR, if (ours) GoldG else SkyG, if (ours) GoldB else SkyB)
      i += 1
    }
    i = 0
    while (i < towns.length) {
      val t = towns(i)
      val cx = layout.sx(t.x, t.y); val cy = layout.sy(t.x, t.y)
      val ry = (t.radius * k * Sqrt2 * 0.5).toFloat
      val w = labelWidth(fontBody, townNames(i)); val h = LabelH + 6f
      // over its ring, under it, then a step further from it each way, and again
      var y = cy - ry - 16f
      var step = 0
      var placed = false
      while (step < 6 && !placed) {
        val off = 16f + (step / 2) * (h + LabelGap)
        val ty = if (step % 2 == 0) cy - ry - off else cy + ry + off
        if (clear(cx, ty, w, h)) { y = ty; placed = true }
        step += 1
      }
      put(cx, y, w, h)
      label(fontBody, townNames(i), cx, y, TextR, TextG, TextB, GoldR, GoldG, GoldB)
      i += 1
    }
    i = 0
    while (i < wonders.length) {
      val r = wonders(i)
      val cx = layout.sx(r.x, r.y); val cy = layout.sy(r.x, r.y)
      val w = labelWidth(fontTiny, r.name); val h = LabelH
      placeNear(cx, cy, w, h, 20f, w / 2f + 16f)
      val lx = placedX; val ly = placedY
      put(lx, ly, w, h)
      label(fontTiny, r.name, lx, ly, TextR, TextG, TextB, VioletR, VioletG, VioletB)
      i += 1
    }
    i = 0
    while (i < doors.length) {
      if (doorKind(i) >= WayOut) {
        val w = labelWidth(fontTiny, doorNames(i)); val h = LabelH
        placeNear(doorX(i), doorY(i), w, h, 16f, w / 2f + 14f)
        val x = placedX; val y = placedY
        put(x, y, w, h)
        // (a way down into an adventure in its wonder's violet)
        if (doorKind(i) == Below) label(fontTiny, doorNames(i), x, y, TextR, TextG, TextB, VioletR, VioletG, VioletB)
        else label(fontTiny, doorNames(i), x, y, TextR, TextG, TextB, GoldR, GoldG, GoldB)
      }
      i += 1
    }
    // The heading: the map's eyebrow, and the zone's name in its colours
    beginSprites()
    style.eyebrow(sEyebrow, px + 26f, fontTiny.digitsCentredOn(py + 26f))
    val titleScale = 0.42f
    display.draw(spriteBatch, title, px + 24f, py + 40f + display.capHeight * titleScale, face, 1f, titleScale)

    // ── Us, over everything ──
    drawUs()
  }

  /** Where we are, a gold arrow pointing the way we are going (the way we were last seen going, standing
    * still), a ring going out from it. Nothing until the server has placed us, nor while a gate has us in
    * neither zone. */
  private def drawUs(): Unit = {
    if (!client.isPlaced || client.inNeitherZone) { tracked = false; return }
    val x = client.visualPosX; val y = client.visualPosY
    if (tracked) {
      val dx = x - lastX; val dy = y - lastY
      if (dx * dx + dy * dy > 1e-4) {
        // A step across the grid, across the screen
        val ex = (dx - dy).toFloat; val ey = ((dx + dy) * 0.5).toFloat
        val len = Math.sqrt(ex * ex + ey * ey).toFloat
        // eased, so a diagonal step's two halves don't flick it
        headX += (ex / len - headX) * 0.35f; headY += (ey / len - headY) * 0.35f
        val hl = Math.sqrt(headX * headX + headY * headY).toFloat
        if (hl > 1e-3f) { headX /= hl; headY /= hl }
      }
    }
    lastX = x; lastY = y
    tracked = true
    val cx = layout.sx(x, y); val cy = layout.sy(x, y)
    val beat = ((frameTimeMs % BeatMs).toFloat / BeatMs)
    beginShapes()
    val r = 7f + 14f * beat
    shapeBatch.strokeOvalSmooth(cx, cy, r, r, 2f, GoldR, GoldG, GoldB, 0.8f * (1f - beat))
    shapeBatch.fillOvalSoft(cx, cy, 16f, 16f, GoldR, GoldG, GoldB, 0.35f, 0f, 20)
    // Inked, then gold
    arrow(cx - headX * 6f, cy - headY * 6f, headX, headY, 18f, 15f, 0.08f, 0.05f, 0.01f, grow = 2.2f)
    arrow(cx - headX * 6f, cy - headY * 6f, headX, headY, 18f, 15f, GoldR, GoldG, GoldB)
  }

  /** Whether camp `i` is one of the nearest wanted, which beat. */
  private def beats(i: Int): Boolean = {
    var n = 0
    while (n < nearCount) { if (nearCamp(n) == i) return true; n += 1 }
    false
  }

  /** A ring beating out from (cx, cy), an oval `rx` x `ry` at its smallest. */
  private def beating(cx: Float, cy: Float, rx: Float, ry: Float, beat: Float, r: Float, g: Float, b: Float): Unit = {
    val grow = 1f + 0.6f * beat
    shapeBatch.strokeOvalSmooth(cx, cy, rx * grow + 3f, ry * grow + 3f, 2f, r, g, b, 0.85f * (1f - beat))
  }

  /** An arrowhead from its base's middle (bx, by) toward (dx, dy), `len` long and `wide` across its base, its
    * base notched: grown by `grow` all round for its ink. */
  private def arrow(bx: Float, by: Float, dx: Float, dy: Float, len: Float, wide: Float,
                    r: Float, g: Float, b: Float, grow: Float = 0f): Unit = {
    val nx = -dy; val ny = dx
    val l = len + grow * 2f; val hw = wide / 2f + grow
    val x0 = bx - dx * grow; val y0 = by - dy * grow
    // tip, right wing, notch, left wing: two convex halves
    polyX(0) = x0 + dx * l; polyY(0) = y0 + dy * l
    polyX(1) = x0 + nx * hw; polyY(1) = y0 + ny * hw
    polyX(2) = x0 + dx * l * 0.3f; polyY(2) = y0 + dy * l * 0.3f
    shapeBatch.fillPolygon(polyX, polyY, 3, r, g, b, 1f)
    polyX(1) = x0 - nx * hw; polyY(1) = y0 - ny * hw
    shapeBatch.fillPolygon(polyX, polyY, 3, r, g, b, 1f)
  }

  /** How wide [[label]] draws `text` in `font`. */
  private def labelWidth(font: com.gridgame.client.gl.GLFontRenderer, text: String): Float =
    if (text == null || text.isEmpty) 0f else font.measureWidth(text) + 16f

  /** Whether a name `w` x `h` centred on (cx, cy) would lie clear of every name placed this frame. */
  private def clear(cx: Float, cy: Float, w: Float, h: Float): Boolean = {
    var j = 0
    while (j < labels) {
      if (Math.abs(cx - labelX(j)) * 2f < w + labelW(j) + LabelGap && Math.abs(cy - labelY(j)) * 2f < h + labelH(j) + LabelGap)
        return false
      j += 1
    }
    true
  }

  // Where placeNear put a name
  private var placedX = 0f
  private var placedY = 0f

  /** A name `w` x `h` beside what is at (cx, cy): under it (`below` down), over it, to its right or left (`side`
    * across), or a step further under or over it, the first of those clear of the names placed before it, and
    * under it if none is (2026-12-12: a wonder's door down in the Shogunate, three hundred cells from another
    * wonder in a zone four times as wide, had its name laid over that wonder's when under and over it were
    * taken). Into `placedX`, `placedY`. */
  private def placeNear(cx: Float, cy: Float, w: Float, h: Float, below: Float, side: Float): Unit = {
    var k = 0
    while (k < 6) {
      val x = k match { case 2 => cx + side; case 3 => cx - side; case _ => cx }
      val y = k match {
        case 0 => cy + below; case 1 => cy - below; case 4 => cy + below + h + LabelGap; case 5 => cy - below - h - LabelGap
        case _ => cy
      }
      if (clear(x, y, w, h)) { placedX = x; placedY = y; return }
      k += 1
    }
    placedX = cx; placedY = cy + below
  }

  /** A name placed there. */
  private def put(cx: Float, cy: Float, w: Float, h: Float): Unit = if (labels < labelX.length) {
    labelX(labels) = cx; labelY(labels) = cy; labelW(labels) = w; labelH(labels) = h
    labels += 1
  }

  /** A name on a pill of glass rimmed in its colour, centred on (cx, cy). */
  private def label(font: com.gridgame.client.gl.GLFontRenderer, text: String, cx: Float, cy: Float,
                    r: Float, g: Float, b: Float, rimR: Float, rimG: Float, rimB: Float): Unit = {
    if (text == null || text.isEmpty) return
    val tw = font.measureWidth(text)
    val h = if (font eq fontTiny) LabelH else LabelH + 6f
    val w = tw + 16f
    val x = Math.round(cx - w / 2f).toFloat; val y = Math.round(cy - h / 2f).toFloat
    beginShapes()
    shapeBatch.fillRoundedRectSmooth(x, y, w, h, h / 2f, GlassTopR, GlassTopG, GlassTopB, 0.92f, GlassR, GlassG, GlassB, 0.95f)
    shapeBatch.strokeRoundedRectSmooth(x, y, w, h, h / 2f, 1f, rimR, rimG, rimB, 0.7f, 0.45f)
    beginSprites()
    font.drawText(spriteBatch, text, x + 8f, font.digitsCentredOn(y + h / 2f), r, g, b, 1f)
  }

  /** A mark centred on (cx, cy), inked heavily so it reads on any ground. */
  private def centred(font: com.gridgame.client.gl.GLFontRenderer, text: String, cx: Float, cy: Float,
                      r: Float, g: Float, b: Float): Unit = {
    val tw = font.measureWidth(text)
    font.drawText(spriteBatch, text, Math.round((cx - tw / 2f) * 2f) / 2f, font.digitsCentredOn(cy), r, g, b, 1f)
  }

  private def doorX(i: Int): Float = { val g = doors(i); layout.sx(g.padX + (g.padWidth - 1) / 2.0, g.padY + (g.padHeight - 1) / 2.0) }
  private def doorY(i: Int): Float = { val g = doors(i); layout.sy(g.padX + (g.padWidth - 1) / 2.0, g.padY + (g.padHeight - 1) / 2.0) }

  /** Its texture given back: the render thread's, as the renderer goes. */
  def dispose(): Unit = {
    if (texture != null) { texture.dispose(); texture = null }
    if (retired != null) { retired.dispose(); retired = null }
    if (upload != null) { upload.dispose(); upload = null }
    forWorld = null
  }
}

private[render] object ZoneMapPainter {
  // A door's kind: what its picture is (ZoneMapMarks finds it)
  final val Shop = ZoneMapMarks.Shop
  final val Tavern = ZoneMapMarks.Tavern
  final val Bank = ZoneMapMarks.Bank
  final val WayOut = ZoneMapMarks.WayOut
  final val Below = ZoneMapMarks.Below

  /** How long a beat of the rings going out from us and from what a quest wants is. */
  final val BeatMs = 1600L
  /** A small label's pill, how tall. */
  final val LabelH = 20f
  /** How many names a map places at most (a zone has a town, two wonders and three to five gates), and how
    * far apart any two are kept. */
  final val MostLabels = 32
  final val LabelGap = 6f
  /** A gate's well, how far across from its middle. */
  final val GateR = 11f
  /** A map whose width and height come to fewer cells than this is magnified texel for texel (a building's
    * inside: ZoneMaps.upload). A zone's are 1,580 and more, an inside's 40 to 52. */
  final val CrispUnder = 200
  private final val Sqrt2 = Math.sqrt(2.0)
}
