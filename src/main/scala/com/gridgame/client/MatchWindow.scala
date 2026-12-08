package com.gridgame.client

import com.gridgame.client.audio.AudioManager
import com.gridgame.client.diagnostics.{Diagnostics, PastFrame, StateSample}
import com.gridgame.client.gl.{FrameHistory, FramePacer, GLWindow, RenderQuality}
import com.gridgame.client.input.{ControllerHandler, GLKeyboardHandler, GLMouseHandler}
import com.gridgame.client.i18n.Messages
import com.gridgame.common.Constants
import com.gridgame.common.model.WorldData
import com.gridgame.common.world.WorldLoader

import javafx.animation.AnimationTimer
import javafx.application.Platform
import javafx.scene.Scene
import javafx.scene.layout.StackPane
import javafx.scene.paint.Color
import javafx.stage.Screen
import javafx.stage.Stage
import com.gridgame.client.game.ClientState
import com.gridgame.client.render.{FrameClock, GLGameRenderer, GLSpriteGenerator, TerrainTables}
import com.gridgame.client.ui.screens.{ReportAbout, ScoreboardScreen, Screens}
import com.gridgame.common.diagnostics.Recording.{FrameFlags, IncidentKind, NoticedKind}
import org.lwjgl.opengl.{GL11, GL20, GL30}
import org.lwjgl.system.MemoryUtil

import java.util.concurrent.{CompletableFuture, TimeUnit}

/**
 * The match's window. When a match starts the JavaFX stage is hidden and a GLFW window takes over:
 * the renderer draws into it from a loop on the FX thread (which on macOS is also the thread GLFW
 * and OpenGL must run on), and its keyboard, mouse and controller drive the client. When the match
 * ends it is hidden and the stage comes back, on the scoreboard or the lobby browser; the window is
 * destroyed once macOS has finished with it (GLWindow.retire).
 *
 * Every frame also goes into the match's recording for a problem report (design/diagnostics.md): how
 * long it took, where we were and aimed, what was held, and four times a second what the client thinks
 * of us. F8 marks the moment, with a picture of the frame and the last fifteen seconds of small ones
 * (FrameHistory, which keeps them as it goes). A frame that comes long after the last is noticed. A
 * frame that throws closes the match and brings the menus back with the report offered, rather than
 * closing the game.
 */
private[client] final class MatchWindow(app: Screens) {
  import app._

  private var renderLoop: AnimationTimer = _
  private var controllerHandler: ControllerHandler = _
  private var glWindow: GLWindow = _
  private var glRenderer: GLGameRenderer = _
  // The player pressed F8: the frame being drawn is the moment, picture and all
  private var markRequested = false
  // What the recording is told four times a second, one reused
  private val stateSample = new StateSample
  // The last seconds of what the window showed, small, for a mark made late (or a freeze, a crash)
  private var frameHistory: FrameHistory = _
  // A long frame before this (System.nanoTime) is expected, not noticed: the window opening, a full
  // screen toggling, the focus coming and going
  private var hitchesFrom = 0L

  /** Is the match's window up (between `open` and `close`)? */
  def isOpen: Boolean = renderLoop != null

  def open(stage: Stage): Unit = {
    switchScreen()

    // The renderer, placing everything it moves itself (other players) at the frame's time, as the
    // client places us and the projectiles: on the display's cadence (FramePacer, below)
    glRenderer = new GLGameRenderer(client, FrameClock.onFrames(() => client.frameNanos))
    // Its characters' sheets read and decoded on a thread of their own, never in a frame
    GLSpriteGenerator.inBackground = true
    // and nothing collected on a timer while it is up: the menus' collection every 30 seconds was
    // two pauses of 2 to 6 ms in a match that fills the heap once a minute or two (HeapTuning)
    com.gridgame.client.diagnostics.HeapTuning.matchBegins()
    client.setRejoinListener(() => glRenderer.resetVisualPosition())

    // Prevent JavaFX from shutting down when we hide the last stage
    Platform.setImplicitExit(false)

    // Hide JavaFX stage — GLFW window takes over rendering. Its screen goes with it: a hidden
    // stage still holds its scene, so the character grid's canvases, sprite sheets and the
    // textures behind them stayed allocated for the whole match. Every way out of a match
    // shows a new screen, so nothing needs this one again. The world behind the menus stays
    // (WorldBackdrop, 4MB), for the scoreboard to come up on, and the portraits it shows are cut
    // again as the match goes (ScoreboardScreen.prepare, below).
    stage.setScene(new Scene(new StackPane(), Color.BLACK))
    com.gridgame.client.ui.SpriteGenerator.clearCache()
    com.gridgame.client.ui.MapPreview.clearCache()
    stage.hide()

    // Create GLFW window
    val bounds = Screen.getPrimary.getVisualBounds
    // On Linux one app with the menus' windows, which JavaFX gives the Application's class name, so
    // the desktop (a Chromebook's shelf among them) shows them under the one launcher and icon; and
    // as many of the screen's pixels a unit as the menus are, which X11 leaves to the app (a desktop
    // at 200%: the window filled a quarter of the screen, and everything in it was half the size)
    val unitScale = if (ClientMain.isLinux) Screen.getPrimary.getOutputScaleX else 1.0
    glWindow = new GLWindow("Grid Game", bounds.getWidth.toInt, bounds.getHeight.toInt,
      windowClass = classOf[ClientMain].getName, unitScale = unitScale)
    glWindow.create()
    // On a Mac JavaFX's pulse, which this window's loop runs on, follows the display's refresh, so a
    // swap waiting for the refresh as well only costs frames: when its wait ran past the pulse's next
    // refresh, JavaFX skipped that pulse and the frame came a refresh late (gl/CLAUDE.md, *A frame
    // is timed on the display's cadence*). Wherever the pulse is a timer of JavaFX's own, the swap's
    // wait is what keeps the frames on the display's cadence, and stays.
    if (ClientMain.isMac && pulseFollowsDisplay) {
      glWindow.setVsync(false)
      Diagnostics.event("vsync: off, the display paces the frames")
    }
    // The renderer draws the pointer: the system's was lost in a fight (CursorPainter)
    glWindow.hideSystemCursor()
    noteGraphics()
    val history = new FrameHistory()
    frameHistory = history
    Diagnostics.pastFrames = () => history.frames.map(f => PastFrame(f.nanos, f.jpeg))
    hitchesFrom = System.nanoTime() + 3000000000L

    // Set up GLFW input handlers, the menu Esc brings up (the renderer draws it) shared by all three
    val menu = glRenderer.menu
    // and the quests' cards in the MMO's world (the renderer draws them too)
    val quests = glRenderer.quests
    // and a tavern's pit's card (the MMO's), the same way
    val pit = glRenderer.pit
    val glKeyHandler = new GLKeyboardHandler(client, menu, quests, pit, glRenderer.party)
    val glMouseHandler = new GLMouseHandler(client, glRenderer.camera, menu, quests, pit, glRenderer.party)
    // The menu's Leave, pressed twice. It fires inside this frame's event poll, so tearing down the
    // window it is drawing to waits for the frame to finish.
    menu.onLeave = () => Platform.runLater(() => leaveMatch(stage))
    // F8: inside this frame's event poll too, so the picture is taken once the frame is drawn
    glKeyHandler.onMarkMoment = () => markRequested = true

    org.lwjgl.glfw.GLFW.glfwSetKeyCallback(glWindow.handle, glKeyHandler)
    org.lwjgl.glfw.GLFW.glfwSetCharCallback(glWindow.handle, (_, codepoint: Int) => {
      if (glKeyHandler.isChatMode && codepoint >= 32 && codepoint < 127) {
        if (glKeyHandler.chatInputBuffer.length < Constants.MAX_CHAT_MESSAGE_LEN) {
          glKeyHandler.chatInputBuffer.append(codepoint.toChar)
          client.chatInputText = glKeyHandler.chatInputBuffer.toString
        }
      }
    })
    glWindow.onPointerMoved((x, y) => glMouseHandler.onCursorPos(x, y))
    org.lwjgl.glfw.GLFW.glfwSetMouseButtonCallback(glWindow.handle, (_, button, action, mods) => glMouseHandler.onMouseButton(button, action, mods))
    org.lwjgl.glfw.GLFW.glfwSetScrollCallback(glWindow.handle, (_, _, dy) => glMouseHandler.onScroll(dy))

    // Focus callback: clear keys when window loses focus
    var windowFocused = true
    org.lwjgl.glfw.GLFW.glfwSetWindowFocusCallback(glWindow.handle, (_, focused) => {
      windowFocused = focused
      hitchesFrom = System.nanoTime() + 2000000000L
      Diagnostics.event(if (focused) "focus: back" else "focus: lost")
      if (!focused) glKeyHandler.clearAllKeys()
    })

    controllerHandler = new ControllerHandler(client, menu, quests)
    controllerHandler.init()

    // The pointer read into the world as each frame's camera moves, before anything is drawn, so our
    // aim is drawn where the pointer is on that frame's screen (render/CLAUDE.md, *An aim moves with
    // us*); not while the controller's stick aims, which sets the aim itself
    glRenderer.onCamera = () => {
      val pointer = !controllerHandler.stickAiming
      if (pointer) glMouseHandler.refreshWorldPosition()
      pointer
    }

    glWindow.show()
    AudioManager.playBattleMusic()

    // Game loop via AnimationTimer (fires on FX/main thread — required for GLFW on macOS). Each
    // frame is timed on the display's cadence, not when the loop happened to wake (FramePacer)
    val pacer = new FramePacer(glWindow.refreshHz)
    var lastFrameTime = 0L
    var fullscreen = false
    var frameDeltaMs = 0f
    var lastStateNs = 0L
    var lastTier = RenderQuality.tier
    var lastResolution = RenderQuality.resolution
    var lastZoom = RenderQuality.zoomPercent
    var menuWasOpen = false
    var lastFbWidth = glWindow.fbWidth
    var lastFbHeight = glWindow.fbHeight
    var lastPreparedNs = 0L
    renderLoop = new AnimationTimer() {
      override def handle(now: Long): Unit = {
        val frameStartNs = System.nanoTime()
        try {
          if (glWindow == null || !glWindow.isValid) return
          val deltaNs = if (lastFrameTime == 0L) 16_666_667L else now - lastFrameTime
          lastFrameTime = now
          frameDeltaMs = deltaNs / 1e6f
          // The moment this frame is shown, which our steps, their glide, a dash, the projectiles
          // and everyone else are placed at (gl/CLAUDE.md, *A frame is timed on the display's
          // cadence*); the gap the loop really took is what the recording and a hitch are told
          client.beginFrame(pacer.next(frameStartNs))
          val deltaSec = Math.min(pacer.deltaSec, 0.05)

          org.lwjgl.glfw.GLFW.glfwPollEvents()
          glKeyHandler.update()
          controllerHandler.update()

          // The scoreboard while Tab (or a controller's Back) is held (the zone's map in the MMO's world), and
          // the system's pointer over the menu while it is up, as over the menus; ours, the crosshair, over the match
          glRenderer.scoreboardShown = glKeyHandler.tabHeld || controllerHandler.backHeld
          if (menu.isOpen != menuWasOpen) {
            menuWasOpen = menu.isOpen
            glWindow.showSystemCursor(menuWasOpen)
            Diagnostics.event(if (menuWasOpen) "menu: open" else "menu: closed")
          }

          // F11 fullscreen toggle (edge-triggered, fires once per press)
          if (glKeyHandler.consumeF11Press()) {
            fullscreen = !fullscreen
            glWindow.setFullscreen(fullscreen)
            hitchesFrom = System.nanoTime() + 2000000000L
            Diagnostics.event(if (fullscreen) "full screen: on" else "full screen: off")
          }

          // Check if GLFW window was closed
          if (glWindow.shouldClose) {
            Diagnostics.matchEnded("closed")
            renderLoop.stop()
            disposeHistory()
            glRenderer.dispose()
            glRenderer = null
            retire(glWindow)
            glWindow = null
            Platform.runLater(() => {
              Platform.setImplicitExit(true)
              AudioManager.stopMusic()
              client.disconnect()
              Platform.exit()
            })
            return
          }

          // The history's last capture read back now, before anything of this frame is drawn and with
          // nothing of ours left for the GPU to do: read as it was captured, before the swap, the swap
          // waited for the GPU to finish the frame, four times a second (gl/CLAUDE.md, *The history is
          // read back at the top of a frame*)
          if (Diagnostics.recorder != null) frameHistory.beginFrame()
          // The frame, which reads the pointer into the world once it has moved the camera (onCamera)
          glRenderer.render(deltaSec, glWindow.fbWidth, glWindow.fbHeight, glWindow.width, glWindow.height)
          // The pointer, over everything, where the mouse is now: only over this window while it has
          // the focus (elsewhere the system's shows), not while a controller's stick is aiming, when
          // where the mouse rests means nothing, and not over the menu, where the system's shows
          if (glWindow.readPointer() && !controllerHandler.stickAiming && !menu.isOpen)
            glRenderer.drawCursor(glWindow.pointerX, glWindow.pointerY, glWindow.fbWidth, glWindow.width, glWindow.height)
          // A moment marked: the frame as the player sees it, pointer and all, before it goes to the screen
          if (markRequested) { markRequested = false; markMoment() }
          // And a small one now and then for the history: blitted here, read back as the next frame
          // begins (nothing most frames)
          if (Diagnostics.recorder != null) frameHistory.capture(glWindow.fbWidth, glWindow.fbHeight, frameStartNs)
          glWindow.swapBuffers()

          // The scoreboard's portraits, cut as the match goes, so it comes up with them; a portrait
          // that can't be had is no reason to end the match, as anything thrown here would. Not in
          // the MMO's world, which ends in no scoreboard: there it was a sheet decoded and a portrait
          // kept for every character, mob and townsperson that ever walked into sight
          if (!client.isMmoMode && frameStartNs - lastPreparedNs >= 2_000_000_000L) {
            lastPreparedNs = frameStartNs
            try ScoreboardScreen.prepare(client)
            catch { case e: Exception => System.err.println(s"MatchWindow: couldn't ready the scoreboard's portraits ($e)") }
          }

          // The frame into the match's recording, and now and then what the client thinks of us
          val recorder = Diagnostics.recorder
          if (recorder != null) {
            // A frame long after the last, when nothing explains it: a stall the player saw
            if (frameDeltaMs > 300f && frameStartNs - hitchesFrom > 0L)
              Diagnostics.noticed(NoticedKind.Hitch, frameDeltaMs.toInt, msAgo = frameDeltaMs.toInt)
            val pos = client.getLocalPosition
            var flags = 0
            if (windowFocused) flags |= FrameFlags.Focused
            if (glKeyHandler.isChatMode) flags |= FrameFlags.ChatOpen
            if (client.getIsDead) flags |= FrameFlags.Dead
            if (fullscreen) flags |= FrameFlags.Fullscreen
            if (controllerHandler.stickAiming) flags |= FrameFlags.StickAiming
            if (client.isCharging) flags |= FrameFlags.Charging
            if (client.getIsMoving) flags |= FrameFlags.Moving
            if (menu.isOpen) flags |= FrameFlags.MenuOpen
            if (glRenderer.scoreboardShown && !menu.isOpen)
              flags |= (if (client.isMmoMode) FrameFlags.ZoneMap else FrameFlags.Scoreboard)
            recorder.frame(frameDeltaMs, ((System.nanoTime() - frameStartNs) / 1e6).toFloat,
              pos.getX.toFloat, pos.getY.toFloat, client.visualPosX.toFloat, client.visualPosY.toFloat,
              client.getMouseWorldX.toFloat, client.getMouseWorldY.toFloat,
              glKeyHandler.heldMask | glMouseHandler.heldMask, flags, RenderQuality.tier, client.aimedAbility)
            if (frameStartNs - lastStateNs >= 250_000_000L) {
              lastStateNs = frameStartNs
              client.sampleState(stateSample)
              recorder.state(stateSample)
            }
            if (RenderQuality.tier != lastTier) {
              lastTier = RenderQuality.tier
              Diagnostics.event(s"quality: ${RenderQuality.tierName}")
            }
            if (RenderQuality.resolution != lastResolution) {
              lastResolution = RenderQuality.resolution
              Diagnostics.event(s"resolution: ${RenderQuality.resolutionName}")
            }
            if (RenderQuality.zoomPercent != lastZoom) {
              lastZoom = RenderQuality.zoomPercent
              Diagnostics.event(s"zoom: ${RenderQuality.zoomName}")
            }
            if (glWindow.fbWidth != lastFbWidth || glWindow.fbHeight != lastFbHeight) {
              lastFbWidth = glWindow.fbWidth
              lastFbHeight = glWindow.fbHeight
              Diagnostics.event(s"window: ${lastFbWidth}x$lastFbHeight")
            }
          }
        } catch {
          case e: Exception =>
            System.err.println("=== RENDER LOOP EXCEPTION ===")
            e.printStackTrace()
            com.gridgame.common.observability.Metrics.clientErrors.add(1L,
              io.opentelemetry.api.common.Attributes.of(com.gridgame.common.observability.Attrs.Kind, "render_loop"))
            Diagnostics.incident(IncidentKind.RenderCrash, Diagnostics.stackTrace(e),
              if (frameHistory != null) frameHistory.frames.map(f => PastFrame(f.nanos, f.jpeg)) else Nil)
            renderLoop.stop()
            disposeHistory()
            if (glRenderer != null) { glRenderer.dispose(); glRenderer = null }
            if (glWindow != null) { retire(glWindow); glWindow = null }
            // Out of the match and back to the menus, where the player can tell us what they saw, rather
            // than the game vanishing: the menus don't draw with OpenGL, so they are still fine
            Platform.runLater(() => {
              close(stage, "error") {
                client.leaveMatch()
                client.returnToLobbyBrowser()
                showLobbyBrowser(stage, Messages.t("The match closed because of an error"))
              }
              showProblemReport(stage, ReportAbout.MatchError(e.toString))
            })
        } finally {
          val frameMs = (System.nanoTime() - frameStartNs) / 1e6
          com.gridgame.common.observability.Metrics.clientFrameDuration.record(
            frameMs, io.opentelemetry.api.common.Attributes.empty()
          )
        }
      }
    }
    renderLoop.start()

    // Wire game over listener
    client.gameOverListener = () => {
      Platform.runLater(() => close(stage, "finished")(showScoreboard(stage)))
    }

    // The server no longer closes a lobby mid-match, but if one closes anyway don't leave
    // the player in a match nothing is driving.
    client.lobbyClosedListener = () => {
      Platform.runLater(() => close(stage, "closed by the server") {
        client.returnToLobbyBrowser()
        showLobbyBrowser(stage, Messages.t("The match was closed"))
      })
    }

    println("Game started!")
  }

  /** Take down the in-game window and bring the JavaFX stage back, on the screen `next` puts on it.
    * The screen is built first, on the stage still hidden behind the window, so the stage comes up
    * showing it whole (Theme.showPage brings nothing in on a stage that isn't showing): ui/CLAUDE.md,
    * *Coming back from a match*. With no match showing, only `next` is run. Run it between frames
    * (from a runLater), never inside one: it destroys the window the frame is drawing to. `how` the
    * match ended, for its recording: finished, left, disconnected, error. */
  def close(stage: Stage, how: String)(next: => Unit): Unit = {
    if (renderLoop == null) { next; return }
    Diagnostics.matchEnded(how)
    renderLoop.stop()
    renderLoop = null
    com.gridgame.client.diagnostics.HeapTuning.matchEnds()
    client.gameOverListener = null
    disposeHistory()
    if (glRenderer != null) { glRenderer.dispose(); glRenderer = null }
    AudioManager.playMenuMusic()
    try next
    finally {
      if (glWindow != null) { retire(glWindow); glWindow = null }
      stage.show()
      Platform.setImplicitExit(true)
    }
  }

  /** The history let go, while the window's context is still current (its GL objects with it). */
  private def disposeHistory(): Unit = {
    Diagnostics.pastFrames = () => Nil
    if (frameHistory != null) { frameHistory.dispose(); frameHistory = null }
  }

  /** The window off the screen now, and destroyed once macOS has finished with it (GLWindow.retire),
    * which is looked at every quarter second, on the FX thread GLFW must be called from. */
  private def retire(window: GLWindow): Unit = {
    window.retire()
    destroyRetiredWhenSettled()
  }

  private def destroyRetiredWhenSettled(): Unit =
    CompletableFuture.delayedExecutor(250, TimeUnit.MILLISECONDS).execute(() =>
      Platform.runLater(() => if (!GLWindow.destroySettled()) destroyRetiredWhenSettled()))

  /** The menu's Leave (or End practice), pressed twice, in a match. */
  private def leaveMatch(stage: Stage): Unit = {
    if (renderLoop == null) return
    // A bout of a tavern's pit, fought or watched: out of it and back to the tavern, the window up all the while (the
    // central server sends us back there: client/game Pits)
    if (client.arenaTrip != null) { client.leaveMatch(); return }
    if (client.isPracticeMode) {
      // The server ends the session and sends its results like any finished match. Should
      // they never come, don't leave the player standing in a session nothing is running.
      val sessionLobby = client.currentLobbyId
      client.leaveMatch()
      val fallback = new javafx.animation.PauseTransition(javafx.util.Duration.seconds(4))
      fallback.setOnFinished(_ => {
        if (client.clientState == ClientState.PLAYING && client.currentLobbyId == sessionLobby) {
          close(stage, "left") {
            client.returnToLobbyBrowser()
            showLobbyBrowser(stage)
          }
        }
      })
      fallback.play()
    } else {
      // Out of the world, back on its page, to go in again or as someone else; out of a match, the browser
      val world = client.isMmoMode
      client.leaveMatch()
      close(stage, "left")(if (world) showMmo(stage) else showLobbyBrowser(stage))
    }
  }

  /** Whether JavaFX's pulse follows the display's refresh: on a Mac it does (QuantumToolkit's native
    * system vsync, a CVDisplayLink) whenever glass could make the link as JavaFX started, which it
    * can't with the screen locked, and pulses on a timer of its own then. Nothing public says, so it
    * is read from JavaFX's own state; false when it can't be. */
  private def pulseFollowsDisplay: Boolean =
    try {
      val toolkit = Class.forName("com.sun.javafx.tk.Toolkit").getMethod("getToolkit").invoke(null)
      val field = toolkit.getClass.getDeclaredField("nativeSystemVsync")
      field.setAccessible(true)
      field.getBoolean(toolkit)
    } catch { case _: Throwable => false }

  /** What the match window draws with, for a report: the OpenGL the driver gave it, its size and scale. */
  private def noteGraphics(): Unit =
    try {
      Diagnostics.noteGraphics(GL11.glGetString(GL11.GL_VENDOR), GL11.glGetString(GL11.GL_RENDERER),
        GL11.glGetString(GL11.GL_VERSION), GL11.glGetString(GL20.GL_SHADING_LANGUAGE_VERSION))
      Diagnostics.noteWindow(glWindow.fbWidth, glWindow.fbHeight,
        if (glWindow.width > 0) glWindow.fbWidth.toDouble / glWindow.width else 1.0, RenderQuality.tierName,
        RenderQuality.resolutionName, RenderQuality.zoomName)
      Diagnostics.event(s"window: ${glWindow.fbWidth}x${glWindow.fbHeight}")
    } catch { case e: Exception => System.err.println(s"MatchWindow: couldn't read the graphics' names ($e)") }

  /** The player marked this moment (F8): the frame read back as drawn, for its picture, and the HUD
    * says so. Read before the swap, from the back buffer the frame was drawn into. */
  private def markMoment(): Unit = {
    val w = glWindow.fbWidth
    val h = glWindow.fbHeight
    val pixels = if (Diagnostics.recorder == null || w <= 0 || h <= 0) null else {
      val buf = MemoryUtil.memAlloc(w * h * 3)
      try {
        GL30.glBindFramebuffer(GL30.GL_READ_FRAMEBUFFER, 0)
        GL11.glPixelStorei(GL11.GL_PACK_ALIGNMENT, 1)
        GL11.glReadPixels(0, 0, w, h, GL11.GL_RGB, GL11.GL_UNSIGNED_BYTE, buf)
        GL11.glPixelStorei(GL11.GL_PACK_ALIGNMENT, 4)
        buf
      } catch {
        case e: Exception =>
          MemoryUtil.memFree(buf)
          System.err.println(s"MatchWindow: couldn't read the frame back ($e)")
          null
      }
    }
    // With the seconds before it: the key is often pressed a moment after what it is about
    Diagnostics.markMoment(pixels, w, h, frameHistory.frames.map(f => PastFrame(f.nanos, f.jpeg)))
  }

  def loadWorld(worldFileName: String): Unit = {
    if (worldFileName.isEmpty) {
      println("Server did not specify a world, using default")
      return
    }
    // Sanitize: reject path traversal attempts. A zone of the MMO's world is named with its folder
    // (realm/citadel.json), the one name with a slash a server may send, and only as listed
    if (!com.gridgame.common.WorldRegistry.isMmoZoneFile(worldFileName) &&
        (worldFileName.contains("..") || worldFileName.contains("/") || worldFileName.contains("\\"))) {
      System.err.println(s"Rejected suspicious world filename from server: $worldFileName")
      client.setWorld(WorldData.createEmpty(Constants.GRID_SIZE, Constants.GRID_SIZE))
      if (glRenderer != null) glRenderer.resetVisualPosition()
      return
    }
    println(s"Server requested world: $worldFileName")
    val worldPath = "worlds/" + worldFileName
    try {
      // A zone's map loaded ahead as we neared its gate, on a thread of its own (ZoneChange)
      val ahead = client.preloadedWorld(worldFileName)
      val world = if (ahead != null) ahead else WorldLoader.load(worldPath)
      // and what its terrain's painters read of it worked out here, on the packet thread, not in the
      // render thread's first frame of it (render/TerrainTables: a zone's is 60 to 100 ms)
      TerrainTables.prepare(world)
      client.setWorld(world)
      if (glRenderer != null) glRenderer.resetVisualPosition()
      println(s"Loaded world: ${world.name} (${world.width}x${world.height})")
    } catch {
      case e: Exception =>
        println(s"Failed to load world $worldPath: ${e.getMessage}, using default")
        client.setWorld(WorldData.createEmpty(Constants.GRID_SIZE, Constants.GRID_SIZE))
        if (glRenderer != null) glRenderer.resetVisualPosition()
    }
  }

  /** The app is shutting down: whatever of a match is still up goes with it. Its window is only
    * retired: GLFWManager.terminate destroys it if macOS has finished with it, and otherwise leaves
    * it to the process's exit. */
  def dispose(): Unit = {
    Diagnostics.matchEnded("closed")
    if (renderLoop != null) renderLoop.stop()
    if (glWindow != null && glWindow.isValid) disposeHistory()
    if (glRenderer != null) glRenderer.dispose()
    if (glWindow != null) glWindow.retire()
    if (controllerHandler != null) controllerHandler.cleanup()
  }
}
