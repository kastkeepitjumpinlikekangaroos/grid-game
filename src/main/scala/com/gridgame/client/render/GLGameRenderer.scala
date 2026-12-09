package com.gridgame.client.render

import com.gridgame.client.game.{FadingProjectile, GameClient}
import com.gridgame.client.gl.{DenseBloom, DisplayFont, DrawStream, GLFontRenderer, GlyphPages, GpuProfiler, LightSystem, Matrix4, PostProcessor, RenderQuality, ShaderProgram, ShapeBatch, SpriteBatch}
import com.gridgame.client.render.blasts.GLBlastRenderers
import com.gridgame.client.render.hud._
import com.gridgame.client.render.world._
import com.gridgame.common.Constants
import com.gridgame.common.model._

/**
 * The game's frame, drawn with OpenGL into the match's GLFW window: [[render]] draws one, pass by
 * pass, in the order below. What each pass draws is a painter's (render/world for the world,
 * render/hud for the HUD); what they all share — the batches, the fonts, the camera, the frame's
 * clock and size — is the RenderContext.
 *
 *  1. The background, only where the screen runs off the map (BackgroundPainter)
 *  2. The ground: every flat tile as an opaque diamond (TerrainPainter), a soft inked edge where
 *     two kinds of it meet (GroundEdgePainter), then its animated overlays and reflections, the blood
 *     hits left on it (BloodPainter), the traps
 *     lying on it (TrapPainter), the blasts' ground layer (BlastPainter), our aim (AimArrowPainter: a
 *     charge's lane, or an attack held to aim), the blocks' shadows, the items' shadows and the light
 *     they shed (ItemPainter.drawGroundMarks), and the players' shadows and our ring
 *     (PlayerPainter.drawGroundMarks)
 *  3. The depth pass: blocks and props, and the entities standing among them, a diagonal of the
 *     map at a time, far to near, each where it is drawn (EntityCollector) — players
 *     (PlayerPainter, StatusEffectPainter), items (ItemPainter), projectiles (ProjectilePainter), the
 *     MMO's people (NpcPainter), its chest of gold (ChestPainter) and the gold lying on its ground (GoldPilePainter);
 *     and the landmarks of its wonders, each in upright strips at their own depths (LandmarkPainter)
 *  4. Over the terrain: flying projectiles, raised barriers (BarrierPainter), the opening's wall
 *     (OpeningPainter), the glowing effects deferred from the depth pass (GlowEffectPainter), items
 *     taken a moment ago going (ItemPainter.drawTaken),
 *     deaths and teleports (DeathAndTeleportPainter), the blasts' air layer, a hit's blood in the
 *     air (BloodPainter), particles (ParticleSpawner)
 *  5. The post-processing composite: bloom, the light map, the grade, the vignette
 *  6. Over the finished frame, at the display's full resolution: name plates, health bars and
 *     damage numbers (WorldOverlayPainter), then the HUD (HudPainter), then at the player's asking
 *     the scoreboard Tab holds up (ScoreboardPainter; in the MMO's world, the zone's map:
 *     ZoneMapPainter) and the menu Esc brings up (MatchMenuPainter)
 *  7. Last, in a call of its own ([[drawCursor]]): the mouse's pointer (CursorPainter)
 */
class GLGameRenderer(val client: GameClient, clock: FrameClock = FrameClock.System) {
  private val ctx = new RenderContext(client, clock)
  import ctx._

  // The painters, each below the ones it uses
  private val particles = new ParticleSpawner(ctx)
  private val backgrounds = new BackgroundPainter(ctx)
  private val terrain = new TerrainPainter(ctx)
  private val groundEdges = new GroundEdgePainter(ctx)
  private val effects = new StatusEffectPainter(ctx)
  private val glows = new GlowEffectPainter(ctx)
  private val items = new ItemPainter(ctx)
  private val projectiles = new ProjectilePainter(ctx)
  private val barriers = new BarrierPainter(ctx)
  private val opening = new OpeningPainter(ctx)
  private val traps = new TrapPainter(ctx)
  private val aimArrow = new AimArrowPainter(ctx)
  private val blasts = new BlastPainter(ctx)
  private val blood = new BloodPainter(ctx)
  private val deaths = new DeathAndTeleportPainter(ctx, particles)
  private val overlay = new WorldOverlayPainter(ctx, particles)
  // Being drunk (the MMO's taverns): everyone's drinking, hiccups and bubbles, and our view's sway and wobble
  private val drunks = new DrunkPainter(ctx)
  private val drunkView = new DrunkLook
  private var lastHiccupJolt = 0L
  private val players = new PlayerPainter(ctx, barriers, effects, glows, overlay, drunks)
  private val npcs = new NpcPainter(ctx)
  private val doors = new DoorPainter(ctx)
  private val chests = new ChestPainter(ctx)
  private val goldPiles = new GoldPilePainter(ctx)
  private val landmarks = new LandmarkPainter(ctx)
  // What makes a zone of the MMO's world a place that lives: its wildlife, and the shadows of its clouds
  private val wildlife = new WildlifePainter(ctx)
  // The MMO's pets, ours and everyone's in sight, following whoever they belong to
  private val pets = new PetPainter(ctx)
  private val cloudShadows = new CloudShadowPainter(ctx)
  private val abilityBar = new AbilityBarPainter(ctx)
  private val chat = new ChatPainter(ctx)
  private val matchInfo = new MatchInfoPainter(ctx)
  private val practice = new PracticePainter(ctx)
  private val killBanner = new KillBannerPainter(ctx)
  private val region = new RegionPainter(ctx)
  private val hud = new HudPainter(ctx, abilityBar, chat, matchInfo, practice, items, killBanner, region)
  private val deathScreens = new DeathScreenPainter(ctx)
  private val cursor = new CursorPainter(ctx)

  /** The menu Esc brings up (the match's window hands it to the input handlers), and the scoreboard
    * Tab holds up: both drawn over the HUD, the menu over the scoreboard. The menu's leave waits on the
    * frames' clock (the system's in a match, the golden frames' stopped one). */
  val menu = new MatchMenu(() => clock.nowMs())
  /** The cards of the MMO's world, the talk with one of its people, the quest log, a shop's goods and a
    * tavern's drinks (the match's window hands it to the input handlers too): drawn over the HUD, under the
    * scoreboard and the menu. What it asks, it asks the server through the client. */
  val quests: QuestPanel = {
    val panel = new QuestPanel(client.questLog, () => clock.nowMs())
    panel.onAccept = q => client.acceptQuest(q)
    panel.onTurnIn = q => client.turnInQuest(q)
    panel.onAbandon = q => client.abandonQuest(q)
    panel.onBuy = t => client.buyItem(t)
    panel.onDrink = d => client.orderDrink(d)
    panel.onHire = who => { val folk = client.getPlayers.get(who); if (folk != null) client.hireFolk(folk) }
    panel.onDismiss = who => client.dismissHireling(who)
    panel.onAdopt = pet => client.adoptPet(pet)
    panel.onLetGo = place => client.letGoPet(place)
    panel
  }
  /** The card of a tavern's pit (the MMO's: design/mmo.md, *The tavern's pit*), B in a tavern (the match's window hands
    * it to the input handlers too): drawn over the HUD where the talk stands. What it asks, it asks through the client. */
  val pit: PitPanel = {
    val panel = new PitPanel
    panel.onPost = kind => client.postChallenge(kind)
    panel.onJoin = side => client.joinChallenge(side)
    panel.onUnseat = () => client.giveUpSeat()
    panel.onCallOff = () => client.callOffChallenge()
    panel.onBegin = () => client.beginBrawl()
    panel.onOffer = (side, odds, gold) => client.offerOdds(side, odds, gold)
    panel.onBack = (offer, stake) => client.backOffer(offer, stake)
    panel.onWithdraw = offer => client.withdrawOffer(offer)
    panel.onWatch = () => client.watchBout()
    panel
  }
  /** The card of our party of players (the MMO's: design/mmo.md, *Parties*), P in the world (the match's window hands it
    * to the input handlers too): drawn over the HUD where the talk stands. What it asks, it asks through the client. */
  val party: PartyPanel = {
    val panel = new PartyPanel
    panel.onAnswer = yes => client.answerAsk(yes)
    panel.onAsk = who => { val p = client.getPlayers.get(who); if (p != null) client.askToParty(p) }
    panel.onPutOut = who => client.putOutOfParty(who)
    panel.onLeave = () => client.leaveParty()
    panel
  }
  private val pitHud = new PitPainter(ctx, pit)
  private val questHud = new QuestPainter(ctx, quests)
  private val partyHud = new PartyPainter(ctx, party)
  private val goldHud = new GoldPainter(ctx, quests)
  private val questCards = new QuestPanelPainter(ctx, quests)
  private val scoreboard = new ScoreboardPainter(ctx)
  // What Tab holds up in the MMO's world, where a match has its scoreboard: the zone's map
  private val zoneMap = new ZoneMapPainter(ctx)
  private val menuPainter = new MatchMenuPainter(ctx, menu)
  /** Whether the scoreboard is up this frame (in the MMO's world, the zone's map): Tab or a controller's
    * Back held (MatchWindow). Not under the menu, which has the screen while it is up. */
  var scoreboardShown = false

  /** The camera, which the mouse handler reads to turn the cursor into a world position. */
  def camera: GameCamera = ctx.camera

  /** Run as soon as each frame has moved the camera, before anything is drawn: MatchWindow reads the
    * mouse's pointer into the world there, for this frame's camera, and answers whether the aim is
    * the pointer's (not while a controller's stick aims). Our aim is then drawn from where we are
    * drawn toward the pointer as it is on this frame's screen, so it stays put on the screen as we
    * walk (render/CLAUDE.md, *An aim moves with us*). Read after the frame, as it was, the pointer was
    * a frame's camera travel behind where the aim was drawn. */
  var onCamera: () => Boolean = () => false

  // Rendering infrastructure (initialized lazily on first render when GL context is current)
  private var initialized = false

  // Vertical room a name plate + health bar take above a player sprite, used when deciding
  // how far past the visible tiles the entity pass has to walk.
  private val NAME_PLATE_HEADROOM_PX = 40

  /** Particles and damage numbers scatter at random; GoldenFrames seeds it to draw a scene the same way twice. */
  private[client] def seedRandom(seed: Long): Unit = rng.setSeed(seed)

  // Damage-proportional flash tracking
  private var _prevLocalHealthForFlash: Int = -1
  private var _lastDamageAmount: Int = 0

  // Match start fade-in (overlay alpha: 1.0 → 0.0 over 500ms)
  private var matchStartTime: Long = 0L
  private val MATCH_FADE_IN_MS = 500
  // How quickly the grade eases over to a region's crossed into: two thirds of the way in half a second
  private val GradeEaseS = 0.45f

  // Cached framebuffer size to skip redundant PostProcessor.resize() calls
  private var lastFbWidth = 0
  private var lastFbHeight = 0

  // Cached background name (the grade is set only when it changes: setGrade), and the world
  // it was the background of: crossing into a region of the same world eases the grade over to its
  // look, where a new world's is set at once
  private var _cachedBackground: String = _
  private var _gradedWorld: WorldData = _
  // The grade being eased toward, since a region was crossed: bloom's threshold and strength, the
  // vignette, the lights' gain and the ambient light, in that order (setGrade, easeGrade)
  private val gradeTarget = new Array[Float](5)
  private var gradeEasing = false
  // In a zone of the MMO's world the light turns toward the next zone's as its ground does, from
  // Gate.BlendCells off the border between them (blendTowardTheNextZone): each gate's zone's grade,
  // worked out when the world or the grade changes, and whether the last frame's was blended
  private var _gateGrades: Array[Array[Float]] = Array.empty
  private var _gateGradesFor: WorldData = _
  private var _gateGradesUnder: String = _
  private val ownGrade = new Array[Float](5)
  private var _blended = false
  // A new world's grade is set at once, its share of the next zone's with it
  private var _gradeSetAtOnce = false

  private def ensureInitialized(width: Int, height: Int): Unit = {
    if (initialized) return
    // One stream for both batches: a switch between shapes and sprites draws nothing by itself
    // (gl/CLAUDE.md, *One stream for shapes and sprites*), and its sprites may sample four textures
    // between them before a change of texture is a draw (*A draw samples up to four textures*)
    val stream = new DrawStream(new ShaderProgram(DrawStream.VERT, DrawStream.FRAG),
      new ShaderProgram(DrawStream.VERT, DrawStream.FRAG_UNITS))
    shapeBatch = new ShapeBatch(stream)
    spriteBatch = new SpriteBatch(stream)
    postProcessor = new PostProcessor(width, height)
    lightSystem = new LightSystem(width, height)
    backgrounds.create(width, height)
    // What is otherwise made the first time it is drawn, in a frame of the match
    projectiles.warmUp()
    blasts.warmUp()
    initialized = true
    matchStartTime = clock.nowMs()
  }

  private var fontPixelScale = 0f
  private var _preloadedPlayers = -1

  /** Fonts rasterized for the display's pixel density (GLFontRenderer's pixelScale): 2 on a HiDPI
    * screen. Made again if the window moves to a screen of another density. */
  private def ensureFonts(pixelScale: Float): Unit = {
    if (pixelScale == fontPixelScale) return
    if (fontSmall != null) disposeFonts()
    // The HUD's sizes share their pages, so its text is a draw, not one at every change of size; the
    // large one is the damage numbers' in the world's overlay, and has its own
    glyphPages = new GlyphPages()
    fontSmall = new GLFontRenderer(14, pixelScale, shared = glyphPages)
    fontMedium = new GLFontRenderer(22, pixelScale, shared = glyphPages)
    fontLarge = new GLFontRenderer(44, pixelScale)
    fontTiny = new GLFontRenderer(12, pixelScale, shared = glyphPages)
    fontBody = new GLFontRenderer(17, pixelScale, shared = glyphPages)
    fontNumber = new GLFontRenderer(26, pixelScale, GLFontRenderer.blackChain, java.awt.Font.PLAIN, glyphPages)
    display = new DisplayFont(60, pixelScale)
    // Pre-rasterize the active language's glyphs (cheap ASCII for English, the CJK
    // set for Chinese/Korean) so the first HUD frame with translated text doesn't hitch.
    val i18nGlyphs = com.gridgame.client.i18n.Messages.currentCodepoints
    fontSmall.prewarm(i18nGlyphs)
    fontMedium.prewarm(i18nGlyphs)
    fontTiny.prewarm(i18nGlyphs)
    fontBody.prewarm(i18nGlyphs)
    // And what no catalog need hold: a name's letters in each of those, and the figures of the two
    // faces that only write numbers (a blow's damage, a cooldown's seconds, gold). A glyph made the
    // frame it is first drawn is rasterized and uploaded inside that frame, into a page the frame
    // before is still being drawn from: 1 to 3 ms each, and in the MMO's world, where a first of
    // something comes every few seconds (a blow on a mob, gold, a door's plate), frames 7 to 17 ms long
    fontSmall.prewarm(GLFontRenderer.Ascii)
    fontMedium.prewarm(GLFontRenderer.Ascii)
    fontTiny.prewarm(GLFontRenderer.Ascii)
    fontBody.prewarm(GLFontRenderer.Ascii)
    fontNumber.prewarm(GLFontRenderer.Figures)
    fontLarge.prewarm(GLFontRenderer.Figures)
    // Damage numbers are drawn in the overlay over the world, in its units (see render)
    damageNumbers.setFont(fontMedium)
    damageNumbers.setFontLarge(fontLarge)
    fontPixelScale = pixelScale
  }

  private var glyphPages: GlyphPages = _

  private def disposeFonts(): Unit = {
    fontSmall.dispose(); fontMedium.dispose(); fontLarge.dispose()
    fontTiny.dispose(); fontBody.dispose(); fontNumber.dispose(); display.dispose()
    glyphPages.dispose(); glyphPages = null
    fontSmall = null; fontMedium = null; fontLarge = null
    fontTiny = null; fontBody = null; fontNumber = null; display = null
  }

  def render(deltaSec: Double, fbWidth: Int, fbHeight: Int, windowWidth: Int, windowHeight: Int): Unit = {
    // The world is rendered into off-screen targets whose size the quality tier controls;
    // the composite still upscales to the real framebuffer and the HUD is drawn on top of
    // it at full resolution, so lowering the scale costs sharpness in the world only.
    val scale = RenderQuality.sceneScale(fbWidth, fbHeight, windowWidth)
    val sceneW = Math.max(64, (fbWidth * scale).toInt)
    val sceneH = Math.max(64, (fbHeight * scale).toInt)
    ensureInitialized(sceneW, sceneH)
    ensureFonts(Math.max(1f, Math.min(4f, fbWidth.toFloat / Math.max(1, windowWidth))))
    // Safe point to free a character atlas that a grow replaced, and to put the sheets decoded
    // since the last frame into theirs: no batch has queued work.
    GLSpriteGenerator.beginFrame()
    // Every character in the match loaded now, not when it first walks into view: looked over when
    // someone joins or leaves, and twice a second in case one changes character
    if (client.getPlayers.size != _preloadedPlayers || animationTick % 30 == 0) {
      _preloadedPlayers = client.getPlayers.size
      GLSpriteGenerator.preload(client.selectedCharacterId)
      val it = client.getPlayers.values().iterator()
      while (it.hasNext) GLSpriteGenerator.preload(it.next().getCharacterId)
      // and the looks of the zone's people (the MMO's), whose sheets are characters'
      val w = client.getWorld
      var n = 0
      while (n < w.npcCount) {
        val who = w.npcAt(n).who
        if (who != null) GLSpriteGenerator.preload(who.look.id)
        n += 1
      }
    }
    animationTick += 1
    frameTimeMs = clock.nowMs()
    animTickF = animationTick.toFloat
    val dt = deltaSec.toFloat

    // Update particle systems
    weatherParticles.update(dt)
    combatParticles.update(dt)

    // The player's zoom (the settings' camera zoom): the widest view, or up to twice as close. In
    // a world told by range (the MMO's) no further out than shows only what we are certain to be
    // told of: a window bigger than that is drawn closer in, or its edges would show ground where
    // someone stands and nobody is drawn (design/mmo.md, *Told only what is near*)
    val zoom =
      if (client.toldByRange) Math.max(GameCamera.playersZoom, Sight.zoomToFit(windowWidth, windowHeight))
      else GameCamera.playersZoom
    canvasW = windowWidth / zoom
    canvasH = windowHeight / zoom

    val localDeathTime = client.getLocalDeathTime
    val localDeathAnimActive = client.getIsDead && localDeathTime > 0 &&
      (frameTimeMs - localDeathTime) < DEATH_ANIMATION_MS

    // In non-lobby mode, show full game over screen when dead (after death anim)
    if (client.getIsDead && !localDeathAnimActive && !client.isRespawning) {
      deathScreens.drawGameOver(fbWidth, fbHeight)
      drawOverHud(fbWidth, fbHeight, windowWidth, windowHeight)
      return
    }

    GpuProfiler.beginFrame()
    val world = client.getWorld
    // In the MMO's world, the picture of the zone's map handed to the GPU with the zone's first frame, behind
    // its fade, and not as Tab first holds it up
    if (client.isMmoMode) zoneMap.setWorld(world)

    // Where we are drawn, between two cells as a step glides us, and every projectile flown to where
    // it is, between the server's ticks, before anything this frame reads where one is: both at the
    // frame's time (GameClient.frameNanos, on the display's cadence in a match)
    client.updateVisualPosition()
    client.flyProjectiles(client.frameNanos, deltaSec)
    val visualPosX = client.visualPosX
    val visualPosY = client.visualPosY

    // Placed in the next zone through a gate: the view there at once. Eased, it swept across the zone
    // from the spawn point its world was first drawn round (WorldState.setWorld) until the join echo said
    // where we stand, in the dark if the crossing was quick and in the light coming back if it wasn't
    val crossing = client.zoneChange
    if (crossing != null && crossing.placedNs != 0L && (crossing ne viewPlacedFor)) {
      viewPlacedFor = crossing
      camera.resetVisualPosition()
    }

    // Drunk (the MMO's taverns: design/mmo.md, *Taverns*): our view sways under the HUD, wobbles and doubles,
    // and jolts as we hiccup. The sway is the camera's own, so the mouse is read into the world where it is drawn
    val drunk = if (client.getIsDead) 0f else client.drunk.intensity(frameTimeMs)
    drunkView.view(drunk, frameTimeMs, windowWidth.toFloat / Math.max(1, windowHeight))
    if (drunk > 0f) {
      val hic = DrunkLook.hiccupAge(drunk, frameTimeMs, DrunkLook.seedOf(client.getLocalPlayerId))
      if (hic >= 0 && hic < 60) {
        val start = DrunkLook.hiccupStart(frameTimeMs, hic)
        if (start != lastHiccupJolt) { lastHiccupJolt = start; camera.addShake(2.5 + 2.5 * drunk) }
      }
    }

    // Update camera with smooth interpolation: on us, or, watching a bout of a tavern's pit, on whom we watch
    val watchedNow = if (client.isWatching) client.watchedPlayer else null
    val camX = if (watchedNow != null) watchedNow.getPosition.getX.toDouble else visualPosX
    val camY = if (watchedNow != null) watchedNow.getPosition.getY.toDouble else visualPosY
    camera.update(camX, camY, deltaSec, canvasW, canvasH, sceneW / canvasW, zoom,
      drunkView.viewX, drunkView.viewY)
    camOffX = camera.camOffX
    camOffY = camera.camOffY
    aimAtPointer = onCamera()

    // Post-processing: render to FBO (only resize when dimensions actually change)
    if (sceneW != lastFbWidth || sceneH != lastFbHeight) {
      postProcessor.resize(sceneW, sceneH)
      lightSystem.resize(sceneW, sceneH)
      backgrounds.resize(sceneW, sceneH)
      lastFbWidth = sceneW
      lastFbHeight = sceneH
    }
    // A HiDPI display at its own resolution, two scene pixels or more to a unit of the window: its
    // bloom is made from targets half the size again (gl/CLAUDE.md, *The bloom of a dense scene*)
    postProcessor.setDense(DenseBloom.applies(sceneW, sceneH, windowWidth, windowHeight))

    // Dynamic lighting: clear lights and set ambient for current background (only recompute on change).
    // In a world made of regions (the MMO's) the background is the region's we stand in: its light,
    // its weather and what shows past the world's edge follow us from one to the next
    lightSystem.clear()
    val region = world.regionAt(visualPosX, visualPosY)
    currentRegion = region
    currentWonder = world.wonderAt(visualPosX, visualPosY)
    val bg = if (region != null) region.background else world.background
    if (bg ne _cachedBackground) {
      val ease = world eq _gradedWorld
      _cachedBackground = bg
      _gradedWorld = world
      setGrade(bg, ease)
    }
    if (world.gateCount > 0) blendTowardTheNextZone(world, bg, visualPosX, visualPosY)
    if (gradeEasing) easeGrade(deltaSec.toFloat)
    // A zone of the MMO's world under the open sky lives: the wind moves what grows in it, its clouds' shadows
    // cross its ground and it has wildlife. A match's map, and a building's inside, are drawn as they always were
    living = client.isMmoMode && (background ne Backgrounds.Indoors)

    // Update damage numbers
    damageNumbers.update(deltaSec.toFloat)

    // Set up projection for zoomed world-space rendering
    projection = Matrix4.orthographic(0f, canvasW.toFloat, canvasH.toFloat, 0f)
    shapeBatch.pixelsPerUnit = sceneW / canvasW.toFloat

    // The background only shows past the edge of the world: every cell in it is covered by its
    // ground diamond or its block (a prop has its ground drawn under it). Mid-map, which is most
    // of a match, drawing it was a full-screen redraw every few frames and a full-screen blit
    // every frame — a fifth of the frame's pixels — all of it painted over by the ground.
    val bgVisible = !IsometricTransform.viewInsideWorld(camOffX, camOffY, canvasW, canvasH, world.width, world.height)
    backgrounds.refresh(bgVisible)
    gpuMark("bg render")

    postProcessor.beginScene()

    // Blit cached background
    if (bgVisible) backgrounds.blit()
    gpuMark("bg blit")

    beginShapes()

    // === Visible tile bounds ===
    // The screen rect maps to a *diamond* in world space, so its axis-aligned bounding
    // box holds nearly three times as many cells as are actually on screen. Culling per
    // row against the diamond instead of the box is exact and costs two comparisons.
    //
    // Work in the projection's own axes: u = wx - wy (screen x) and v = wx + wy (screen y),
    // where sx = u*HW + camOffX and sy = v*HH + camOffY. A cell's sprite covers
    // [sx-HW, sx+HW] x [sy-(cellH-HH), sy+HH], so it is on screen exactly when its u and v
    // fall in the ranges below.
    val cellH = Constants.TILE_CELL_HEIGHT
    val invHW = 1.0 / HW; val invHH = 1.0 / HH
    val uMin = (-camOffX - HW) * invHW
    val uMax = (canvasW - camOffX + HW) * invHW
    val vMin = (-camOffY - HH) * invHH
    // ...or by the tallest rock there is, a mass of which rises well above a cell's own art
    // (Cliffs): a cell below the screen's foot whose rock reaches up into it is drawn
    // and whatever stands on it higher still
    val vMax = (canvasH - camOffY + (cellH - HH) + Cliffs.Tallest) * invHH
    // Entities hang above their own cell — a player sprite is drawn upward from it, with a
    // name plate and health bar above that — so the pass that interleaves them walks
    // further than the tiles need, or a player just off the bottom edge would pop in.
    val entPad = ((Constants.PLAYER_DISPLAY_SIZE_PX + NAME_PLATE_HEADROOM_PX) * invHH).toInt + 2

    val startY = Math.max(0, ((vMin - uMax) * 0.5).floor.toInt - entPad)
    val endY = Math.min(world.height - 1, ((vMax - uMin) * 0.5).ceil.toInt + entPad)
    val startX = Math.max(0, ((uMin + vMin) * 0.5).floor.toInt - entPad)
    val endX = Math.min(world.width - 1, ((uMax + vMax) * 0.5).ceil.toInt + entPad)
    setView(startX, endX, startY, endY, uMin, uMax, vMin, vMax)

    terrain.beginFrame()

    // === Collect entities by the diagonal they are drawn on ===
    overlay.beginFrame()
    npcs.beginFrame()
    drunks.beginFrame()
    goldPiles.beginFrame()
    glows.beginFrame()
    barriers.beginFrame()
    val localVX = camera.visualX
    val localVY = camera.visualY
    entityCollector.collect(
      client, deltaSec,
      localVX, localVY, localDeathAnimActive,
      startX, endX, startY, endY
    )
    // Every hit heard since the last frame spurts blood from where its target is drawn now
    blood.collect()
    // The landmarks in sight (the MMO's wonders): their lights, and their strips in the depth pass's order
    landmarks.beginFrame(world, dt, localVX, localVY)
    // The world's wildlife: a frame of it, and those on the ground filed among the walls and the players
    wildlife.beginFrame(world, dt)
    // ...and the pets in sight, each walked after its owner and filed among the walls and the players
    pets.beginFrame(world, dt)
    // ...and the shade of the clouds going over
    cloudShadows.cast()

    // === Phase 1: Ground tiles, and one soft edge where two kinds of ground meet ===
    terrain.drawGround(world)
    groundEdges.draw(world)
    gpuMark("ground")

    // === Animated tile overlays ===
    terrain.drawOverlays()

    // === Water reflections ===
    terrain.drawReflections()

    // === Blood on the ground, where a hit's drops landed: under the traps, which still read there ===
    blood.drawGround()

    // === Traps: flat decals on the ground, so walls in front of them cover them in phase 2 ===
    traps.draw()

    // === Blasts: what they leave on the ground, under the players standing in them ===
    blasts.collect()
    blasts.draw(GLBlastRenderers.GROUND)

    // === Aim arrow ===
    aimArrow.draw()

    gpuMark("overlays")

    // === Elevated tile edge shadows (batched in one shapes pass — more efficient than per-tile) ===
    terrain.drawBlockShadows(world)

    gpuMark("block shadows")

    // === The items' shadows and the light they shed, then the players' shadows and our ring: on the
    // ground, so a wall in front covers them ===
    items.drawGroundMarks()
    npcs.drawGroundMarks()
    chests.drawGroundMarks()
    goldPiles.drawGroundMarks()
    wildlife.drawGround()
    pets.drawGround()
    players.drawGroundMarks()

    gpuMark("ground marks")

    // === Phase 2: Elevated tiles + entities interleaved by depth ===
    // A diagonal of the map at a time (v = wx + wy, how far down the screen), far to near: its
    // blocks and props, then everything standing on it, back to front (render/CLAUDE.md,
    // *Everything is sorted where it is drawn*). A block on a later diagonal is nearer than
    // anything on an earlier one wherever the two overlap, so one drawn between two cells comes
    // after the blocks behind its feet and before those in front of them. Walked by rows, there
    // was no such place for one between two rows with a wall on either side. Tiles stop at the
    // visible diamond; the diagonals run on over the entities' wider window, so a sprite standing
    // just off the bottom edge still draws, in order.
    var v = startX + startY
    val lastV = endX + endY
    while (v <= lastV) {
      var wx = diagLo(v)
      val hiX = diagHi(v)
      while (wx <= hiX) {
        terrain.drawBlock(world, wx, v - wx)
        wx += 1
      }
      // the strips of a landmark whose footing is on this diagonal, as a block on it would be
      landmarks.drawThrough(v)
      val standing = entityCollector.takeDiagonal(v)
      if (standing != null) dispatchEntries(standing, localVX, localVY)
      v += 1
    }
    // Any entities outside visible range
    var leftover = entityCollector.takeRemaining()
    while (leftover != null) {
      dispatchEntries(leftover, localVX, localVY)
      leftover = entityCollector.takeRemaining()
    }
    // ...and of a landmark standing below the screen's foot that reaches up into it
    landmarks.drawRest()
    // ...and what of the wildlife is in the air, over all that stands
    wildlife.drawAir()
    // ...and the pets' puffs, and the hearts over the happy ones
    pets.drawOver()

    gpuMark("depth pass")

    // === Projectiles flying over terrain: bodies after every wall and entity ===
    projectiles.drawFlying()

    // === Raised barriers: walls of light standing on the ground in front of their holders ===
    barriers.draw()

    // === The wall between the two teams while a team match opens ===
    opening.drawWall(uMin, uMax, vMin, vMax)

    gpuMark("fliers+walls")

    // === Deferred additive effects (single blend toggle for all the players' effects) ===
    if (glows.hasDeferred) {
      beginShapes()
      shapeBatch.setAdditiveBlend(true)
      glows.drawDeferred()
      shapeBatch.setAdditiveBlend(false)
    }

    // === Items taken a moment ago, each shown going ===
    items.drawTaken()
    chests.drawOpened()
    goldPiles.drawGone()

    // === Overlay animations ===
    deaths.drawDeaths()
    deaths.drawTeleports()
    deaths.drawHealBursts()
    blasts.draw(GLBlastRenderers.AIR)
    // A hit's blood in the air, over its flash
    blood.drawAir()

    gpuMark("effects")

    // === Gameplay particles (trails, footsteps, impacts) ===
    particles.spawnGameplay(dt)
    beginShapes()
    combatParticles.render(shapeBatch)

    // === The background's weather, in front of everything: snow falling over a snowy map, embers
    // rising over a volcano (Backgrounds.Weather) ===
    if (background.weather != null) {
      particles.spawnWeather(dt)
      weatherParticles.render(shapeBatch)
    }

    gpuMark("particles")

    // === Damage number detection (they are drawn over the finished frame, below) ===
    overlay.detectDamageNumbers()

    // === Lights: every player's warm glow, and the blasts' ===
    players.addLights()
    blasts.addLights()

    // === End scene, render light map, apply post-processing ===
    // Damage-proportional vignette — scales with damage amount
    val localHitTime = client.getPlayerHitTime(client.getLocalPlayerId)
    postProcessor.overlayA = 0f
    postProcessor.damageVignette = 0f
    postProcessor.chromaticAberration = 0f
    // Track health changes for damage scaling
    val curHealth = client.getLocalHealth
    if (_prevLocalHealthForFlash >= 0 && curHealth < _prevLocalHealthForFlash) {
      _lastDamageAmount = _prevLocalHealthForFlash - curHealth
    }
    _prevLocalHealthForFlash = curHealth
    if (localHitTime > 0) {
      val elapsed = frameTimeMs - localHitTime
      if (elapsed < HIT_ANIMATION_MS) {
        val progress = elapsed.toDouble / HIT_ANIMATION_MS
        val damageScale = Math.min(1f, _lastDamageAmount / 30f)
        val intensity = (1f - progress.toFloat) * (0.4f + 0.6f * damageScale)
        postProcessor.damageVignette = intensity
        postProcessor.chromaticAberration = 0.004f * intensity * (0.5f + 0.5f * damageScale)
      }
    }

    // Screen distortion from nearby explosions
    blasts.updateDistortion()
    // ...and the room wobbling and doubling for us, drunk (the composite's distortion carries both)
    postProcessor.drunk = drunk
    postProcessor.drunkWaveX = drunkView.waveX
    postProcessor.drunkWaveY = drunkView.waveY
    postProcessor.drunkGhostX = drunkView.ghostX
    postProcessor.drunkGhostY = drunkView.ghostY
    postProcessor.drunkPulse = drunkView.pulse

    endAll()

    // Render light map (an extra half-res target; the lowest tier drops it entirely)
    if (RenderQuality.lighting) {
      lightSystem.renderLightMap(shapeBatch, canvasW.toFloat, canvasH.toFloat)
      postProcessor.lightMapTexture = lightSystem.getLightMapTexture
      postProcessor.useLightMap = true
    } else {
      postProcessor.useLightMap = false
    }

    postProcessor.animationTime = animTickF

    // Match start fade-in from black
    if (matchStartTime > 0) {
      val fadeElapsed = frameTimeMs - matchStartTime
      if (fadeElapsed < MATCH_FADE_IN_MS) {
        val fadeAlpha = 1f - (fadeElapsed.toFloat / MATCH_FADE_IN_MS)
        postProcessor.overlayR = 0f; postProcessor.overlayG = 0f; postProcessor.overlayB = 0f
        postProcessor.overlayA = fadeAlpha
      } else if (fadeElapsed < MATCH_FADE_IN_MS + 100) {
        postProcessor.overlayA = 0f
        matchStartTime = 0
      }
    }
    // Through a gate into the next zone of the MMO's world: dark as we go, held while we are in neither,
    // light again as the next zone places us; its name is lettered over it (hud/RegionPainter)
    val zoneChange = client.zoneChange
    if (zoneChange != null) {
      val dark = zoneChange.darkness(client.frameNanos)
      if (dark > postProcessor.overlayA) {
        postProcessor.overlayR = 0f; postProcessor.overlayG = 0f; postProcessor.overlayB = 0f
        postProcessor.overlayA = dark
      }
    }

    gpuMark("light map")
    postProcessor.endScene(fbWidth, fbHeight)
    gpuMark("post")

    // === Over the finished world: name plates, health bars and damage numbers ===
    // Drawn into the display's own framebuffer, at its full resolution, after the grade. In the
    // scene they came out as soft as the scene's scale (a third of the display's pixels at Low),
    // dimmed by the light map and tinted by the grade: a white damage number on a dark map was
    // a muddy grey. In the widest view's units whatever the camera's zoom, each where its player is
    // drawn (overlayScale): zoomed in, they stay the size they are on the screen, where drawn with the
    // world they grew with it and buried the fight (render/CLAUDE.md, *The camera's zoom*).
    overlayScale = zoom / Constants.CAMERA_ZOOM
    val overlayW = canvasW * overlayScale
    projection = Matrix4.orthographic(0f, overlayW.toFloat, (canvasH * overlayScale).toFloat, 0f)
    shapeBatch.pixelsPerUnit = fbWidth / overlayW.toFloat
    overlayAlpha = 1f - postProcessor.overlayA // fade in with the match, as the world does
    overlay.draw()
    npcs.drawOverlay()
    // The hiccups and bubbles of whoever is drunk (the MMO's taverns)
    drunks.drawOverlay()
    // What each of a town's marked buildings is, over its door, and inside one the way out (the MMO's)
    doors.drawOverlay()
    // The sums over the big piles of gold on the ground, and gold just earned rising from where it
    // was (the MMO's)
    goldPiles.drawOverlay()
    if (client.isMmoMode) goldHud.drawGains()
    endAll()
    gpuMark("world overlay")

    // === HUD (rendered at screen-pixel scale, not zoomed) ===
    projection = Matrix4.orthographic(0f, windowWidth.toFloat, windowHeight.toFloat, 0f)
    shapeBatch.pixelsPerUnit = fbWidth.toFloat / Math.max(1, windowWidth)
    // Beer's bubbles rising up the sides of our screen, under the HUD, while we are drunk
    drunks.drawScreen(windowWidth, windowHeight, drunk)
    hud.draw(windowWidth, windowHeight)
    // The MMO's gold (the purse, the chest's prompt and notice), our party (our party of players, whoever walks with
    // us for hire, an ask standing for us) and
    // its quests: the tracker, the prompt and the notice, and whichever card is up
    if (client.isMmoMode) {
      goldHud.draw(windowWidth, windowHeight)
      partyHud.draw(windowWidth)
      questHud.draw(windowWidth, windowHeight)
      // A tavern's pit: its pane, and its card while it is up, where the talk stands (a quests' card up puts it away)
      pitHud.drawPane(windowWidth, windowHeight)
      if (quests.isOpen && pit.isOpen) pit.close()
      pitHud.drawCard(windowWidth, windowHeight)
      // Our party's card (P), where the talk stands too: a quests' or the pit's card up puts it away
      if ((quests.isOpen || pit.isOpen) && party.isOpen) party.close()
      partyHud.drawCard(windowWidth, windowHeight)
      questCards.draw(windowWidth, windowHeight)
    } else {
      if (quests.isOpen) quests.close()
      if (pit.isOpen) pit.close()
      if (party.isOpen) party.close()
    }
    // At a bout of a tavern's pit: whom we watch (its end's word is drawn over the scoreboard, below)
    if (client.inBout) pitHud.drawBout(windowWidth, windowHeight, over = false)

    // === Respawn countdown ===
    if (client.getIsDead && client.isRespawning && !localDeathAnimActive) {
      deathScreens.drawRespawnCountdown(windowWidth, windowHeight)
    }
    endAll()
    // === Over the HUD, at the player's asking: the scoreboard Tab holds up (the zone's map in the MMO's
    // world), the menu Esc brings up ===
    drawOverHud(fbWidth, fbHeight, windowWidth, windowHeight)
    // A bout of a tavern's pit over: who won and that we go back, over the scoreboard it holds up
    if (client.inBout) {
      pitHud.drawBout(windowWidth, windowHeight, over = true)
      endAll()
    }
    gpuMark("hud")
    GpuProfiler.endFrame()
  }

  /** The scoreboard (while it is held up and the menu isn't; in the MMO's world the zone's map, which has
    * no scoreboard) and the menu (while it is up), over
    * everything but the pointer, in the window's units as the HUD is. */
  private def drawOverHud(fbWidth: Int, fbHeight: Int, windowWidth: Int, windowHeight: Int): Unit = {
    // A bout of a tavern's pit over: its scoreboard up by itself until we are back in the tavern (design/mmo.md, *The
    // tavern's pit*), where a match's end has the menus' own
    val boutOver = { val t = client.arenaTrip; t != null && t.inBout && t.over }
    val held = (scoreboardShown || boutOver) && !menu.isOpen
    val board = held && !client.isMmoMode
    val map = held && client.isMmoMode
    if (!held && !menu.isOpen) {
      scoreboard.draw(shown = false, windowWidth, windowHeight)
      zoneMap.draw(shown = false, windowWidth, windowHeight)
      return
    }
    projection = Matrix4.orthographic(0f, windowWidth.toFloat, windowHeight.toFloat, 0f)
    shapeBatch.pixelsPerUnit = fbWidth.toFloat / Math.max(1, windowWidth)
    scoreboard.draw(board, windowWidth, windowHeight)
    zoneMap.draw(map, windowWidth, windowHeight)
    menuPainter.draw(windowWidth, windowHeight, fbHeight)
    endAll()
  }

  /** The mouse's pointer, over the frame [[render]] has just drawn — HUD, death screen and all — with
    * its hotspot at (x, y) in the window's units, as GLFW gives the cursor's position (CursorPainter).
    * Its own call, after the frame, so that it can be drawn where the mouse is as late as possible,
    * and not at all when the mouse is somewhere else. */
  def drawCursor(x: Double, y: Double, fbWidth: Int, windowWidth: Int, windowHeight: Int): Unit = {
    if (!initialized || fbWidth <= 0 || windowWidth <= 0 || windowHeight <= 0) return
    projection = Matrix4.orthographic(0f, windowWidth.toFloat, windowHeight.toFloat, 0f)
    cursor.draw(x.toFloat, y.toFloat, fbWidth.toFloat / windowWidth)
    endAll()
  }

  /** The grade for a map's background, set whenever the background changes: at once for a new world,
    * and eased toward over a second or so (easeGrade) when the player crosses into another region of
    * the same one, so walking into the graveyard is dusk falling rather than a switch thrown. */
  private def setGrade(bg: String, ease: Boolean = false): Unit = {
    val sky = Backgrounds.of(bg)
    background = sky
    bgType = sky.id
    if (!ease) lightSystem.ambientLevel = sky.ambient
    // The bright maps show their art's own colours. ACES lifts mid-tones and pulls highlights
    // down, which a dark map wants and a meadow doesn't (it came out pastel), and at the dark
    // maps' threshold sunlit sand and snow bloomed into a haze over everything; here only
    // what really glows blooms.
    val bright = sky.grade == Backgrounds.Bright
    // Space is a station's deck floating in the dark, drawn as the bright maps are: its own colours,
    // only a little dimmed, where shots and players still light it. Under the dark maps' grade (ACES,
    // the art at 60%) the deck and everyone on it came out murky. The volcano and the graveyard by
    // night are the same kind of dark: their tiles are painted as dark as they should look, and the
    // lava, the lanterns, shots and players light them. A building's inside (`indoors`: design/mmo.md,
    // *Buildings*) is a lamplit room in the dark, graded the same way: its hearth, its doorway's glow,
    // shots and players light it
    val space = sky.grade == Backgrounds.Lit
    postProcessor.toneMap = if (bright || space) 0f else 1f
    gradeOf(bg, gradeTarget)
    // and a shot carries no light at all: on sand or snow its pool only brightened the ground
    // round it toward white, washing out the pale ones (render_audit measured it)
    projectileLights = !bright
    if (ease) gradeEasing = true
    else {
      postProcessor.bloomThreshold = gradeTarget(0)
      postProcessor.bloomStrength = gradeTarget(1)
      postProcessor.vignetteStrength = gradeTarget(2)
      lightSystem.gain = gradeTarget(3)
      gradeEasing = false
      _gradeSetAtOnce = true
      weatherParticles.clear()
    }
  }

  /** A background's grade in numbers, into `out`: bloom's threshold and strength, the vignette, the
    * lights' gain and the ambient light (what setGrade eases toward, and what two zones' grades are
    * mixed by). */
  private def gradeOf(bg: String, out: Array[Float]): Unit = {
    // as setGrade sorts them, by the background's row (a name no row has is the sky's)
    val sky = Backgrounds.of(bg)
    val space = sky.grade == Backgrounds.Lit
    val bright = sky.grade == Backgrounds.Bright
    out(0) = if (bright) 0.97f else if (space) 0.9f else 0.80f      // bloom's threshold
    out(1) = if (bright) 0.16f else if (space) 0.2f else 0.22f      // bloom's strength
    // and a lighter vignette, which greys a snowfield's edges
    out(2) = if (bright) 0.12f else if (space) 0.16f else 0.25f
    // In daylight a warm pool of light round every player reads as a spotlight on the grass;
    // explosions still flash
    out(3) = if (bright) 0.35f else if (space) 0.6f else 1f
    out(4) = sky.ambient
  }

  /** In a zone of the MMO's world, the grade where we stand: the zone's own, turned toward the zone's
    * across each border by the share of the ground there that is already that zone's
    * (WorldData.skyShare: none Gate.BlendCells from the border, a half on it, where the zone across
    * takes over at a half of its own). So dusk falls on the road from the Citadel to the Necropolis
    * before its gate, and the gate is no switch between two lights. The numbers only: the weather
    * that falls and the sky past the border stay the zone's own. Eased as a region's is, since the
    * share moves with every step; set at once with a new world's grade. Allocates nothing. */
  private def blendTowardTheNextZone(world: WorldData, bg: String, x: Double, y: Double): Unit = {
    if ((world ne _gateGradesFor) || (bg ne _gateGradesUnder)) {
      _gateGradesFor = world
      _gateGradesUnder = bg
      _gateGrades = Array.tabulate(world.gateCount) { i =>
        val g = new Array[Float](5)
        val sky = world.skyOf(i)
        gradeOf(if (sky == null) bg else sky, g)
        g
      }
    }
    gradeOf(bg, ownGrade)
    var blended = false
    var k = 0
    while (k < 5) { gradeTarget(k) = ownGrade(k); k += 1 }
    var i = 0
    while (i < _gateGrades.length) {
      val share = world.skyShare(i, x, y)
      if (share > 0f) {
        val theirs = _gateGrades(i)
        k = 0
        while (k < 5) { gradeTarget(k) += (theirs(k) - ownGrade(k)) * share; k += 1 }
        blended = true
      }
      i += 1
    }
    if (_gradeSetAtOnce) {
      postProcessor.bloomThreshold = gradeTarget(0)
      postProcessor.bloomStrength = gradeTarget(1)
      postProcessor.vignetteStrength = gradeTarget(2)
      lightSystem.gain = gradeTarget(3)
      lightSystem.ambientLevel = gradeTarget(4)
    } else if (blended || _blended) gradeEasing = true
    _gradeSetAtOnce = false
    _blended = blended
  }

  /** A step of the grade toward the one set (setGrade), two thirds of the way every half second, and
    * onto it once nothing is visibly off it. The weather a region had falls out as the next one's begins. */
  private def easeGrade(dt: Float): Unit = {
    val k = 1f - Math.exp(-Math.max(0f, dt) / GradeEaseS).toFloat
    postProcessor.bloomThreshold += (gradeTarget(0) - postProcessor.bloomThreshold) * k
    postProcessor.bloomStrength += (gradeTarget(1) - postProcessor.bloomStrength) * k
    postProcessor.vignetteStrength += (gradeTarget(2) - postProcessor.vignetteStrength) * k
    lightSystem.gain += (gradeTarget(3) - lightSystem.gain) * k
    lightSystem.ambientLevel += (gradeTarget(4) - lightSystem.ambientLevel) * k
    if (Math.abs(gradeTarget(4) - lightSystem.ambientLevel) < 0.002f && Math.abs(gradeTarget(3) - lightSystem.gain) < 0.004f) {
      postProcessor.bloomThreshold = gradeTarget(0)
      postProcessor.bloomStrength = gradeTarget(1)
      postProcessor.vignetteStrength = gradeTarget(2)
      lightSystem.gain = gradeTarget(3)
      lightSystem.ambientLevel = gradeTarget(4)
      gradeEasing = false
    }
  }

  /** Draw one diagonal's entities, back to front: `head` is the furthest, the rest follow through
    * `next`. In that order rather than shapes first and players after, as the entities of one cell
    * were: a diagonal runs right across the screen, and a shot just in front of someone would go
    * under them. */
  private def dispatchEntries(head: EntityCollector.Entry, localVX: Double, localVY: Double): Unit = {
    var entry = head
    while (entry != null) {
      entry.entryType match {
        case EntityCollector.TYPE_ITEM => items.draw(entry.ref.asInstanceOf[Item])
        case EntityCollector.TYPE_PROJECTILE => projectiles.draw(entry.ref.asInstanceOf[Projectile])
        case EntityCollector.TYPE_FADING_PROJECTILE => projectiles.drawFading(entry.ref.asInstanceOf[FadingProjectile])
        case EntityCollector.TYPE_PLAYER => players.drawPlayer(entry.ref.asInstanceOf[Player], entry.vx, entry.vy)
        case EntityCollector.TYPE_LOCAL_PLAYER => players.drawLocal(localVX, localVY)
        case EntityCollector.TYPE_NPC => npcs.draw(entry.ref.asInstanceOf[Npc])
        case EntityCollector.TYPE_CHEST => chests.draw(entry.ref.asInstanceOf[com.gridgame.client.game.Gold.ChestSeen])
        case EntityCollector.TYPE_GOLD => goldPiles.draw(entry.ref.asInstanceOf[com.gridgame.client.game.Gold.Pile])
        case EntityCollector.TYPE_WILDLIFE => wildlife.drawOne(entry.vx.toInt)
        case EntityCollector.TYPE_PET => pets.drawOne(entry.vx.toInt)
        case EntityCollector.TYPE_LOCAL_DEATH => // handled by drawDeaths
        case _ =>
      }
      entry = entry.next
    }
  }

  // The crossing whose arrival the view was last put on at once (render(); ZoneChange)
  private var viewPlacedFor: com.gridgame.client.game.ZoneChangeState = _

  /** A new life, or the match starting over: nothing drawn from before it carries on. */
  def resetVisualPosition(): Unit = {
    camera.resetVisualPosition()
    entityCollector.remoteVisualPositions.clear()
    players.reset()
    overlay.reset()
    items.reset()
    abilityBar.reset()
    weatherParticles.clear()
    combatParticles.clear()
    deaths.reset()
    particles.reset()
    blood.reset()
  }

  def dispose(): Unit = {
    if (initialized) {
      shapeBatch.dispose()
      spriteBatch.dispose()
      if (fontSmall != null) disposeFonts()
      fontPixelScale = 0f
      postProcessor.dispose()
      lightSystem.dispose()
      backgrounds.dispose()
      cursor.dispose()
      groundEdges.dispose()
      GLTileRenderer.dispose()
      ItemSprites.dispose()
      LandmarkSprites.dispose()
      WildlifeSprites.dispose()
      PetSprites.dispose()
      zoneMap.dispose()
      GLSpriteGenerator.clearCache()
      initialized = false
    }
  }
}
