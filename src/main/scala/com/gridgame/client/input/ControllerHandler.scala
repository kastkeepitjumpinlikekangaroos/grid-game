package com.gridgame.client.input

import com.gridgame.client.gl.GLFWManager
import com.gridgame.common.Constants
import com.gridgame.common.model.ItemType
import com.gridgame.common.model.Movement

import org.lwjgl.BufferUtils
import org.lwjgl.glfw.GLFW._
import org.lwjgl.glfw.GLFWGamepadState

import java.io.File
import java.io.FileInputStream
import java.io.InputStream
import java.nio.ByteBuffer
import com.gridgame.client.game.GameClient
import com.gridgame.client.render.MatchMenu

/**
 * A controller in a match: the left stick walks, the right stick aims, the right trigger is the
 * mouse's left button, A and B are Q and E, Y is R, X the burst, the pad the items. Start brings up the
 * match's menu (`menu`, the one Esc brings up) and puts it away; while it is up the pad moves about
 * it, A presses what is picked and B puts it away, and nothing else is done. Back, held, holds the
 * scoreboard up, in the MMO's world the zone's map ([[backHeld]]).
 */
class ControllerHandler(client: GameClient, menu: MatchMenu = new MatchMenu(),
                        quests: com.gridgame.client.render.QuestPanel = null) {
  private val DEADZONE = 0.25f
  private val AIM_DISTANCE = 10.0

  private var initialized = false
  private var gamepadId: Int = -1
  private var state: GLFWGamepadState = _

  // Previous button states for edge detection (15 GLFW gamepad buttons)
  private val prevButtons = new Array[Byte](15)

  // Timing
  // When the last step fell due, on the frames' clock (GameClient.frameNanos), and whether one has
  private var lastStepDue: Long = 0L
  private var steppedYet = false
  private var lastBurstTime: Long = 0
  private var lastScanTime: Long = 0

  // Trigger state for edge detection (triggers are axes, not buttons)
  private var prevRightTrigger: Float = -1.0f

  // Whether the right stick aimed this frame: the aim is the stick's then, not the mouse's
  private var _stickAiming = false
  def stickAiming: Boolean = _stickAiming

  // Back, held: the scoreboard (the zone's map in the MMO's world) is up for as long as it is
  private var _backHeld = false
  def backHeld: Boolean = _backHeld

  // Whether the gamepad was auto-mapped (Y-axis needs inversion on auto-mapped controllers)
  private var autoMapped = false

  // Diagnostic: log mapped gamepad axis values for first few seconds
  private var diagFrames: Int = 0
  private var lastDiagTime: Long = 0

  def init(): Unit = {
    try {
      GLFWManager.ensureInitialized()
      state = GLFWGamepadState.create()
      loadGamepadMappings()
      initialized = true
      println("ControllerHandler: GLFW initialized successfully")
    } catch {
      case e: Throwable =>
        println(s"ControllerHandler: Failed to initialize GLFW: ${e.getClass.getName}: ${e.getMessage}")
    }
  }

  private def loadGamepadMappings(): Unit = {
    try {
      val stream = resolveResourceStream("sprites/gamecontrollerdb.txt")
      if (stream == null) {
        println("ControllerHandler: gamecontrollerdb.txt not found, using GLFW built-in mappings only")
        return
      }
      val bytes = stream.readAllBytes()
      stream.close()
      // GLFW requires a null-terminated direct ByteBuffer
      val buf = BufferUtils.createByteBuffer(bytes.length + 1)
      buf.put(bytes)
      buf.put(0.toByte)
      buf.flip()
      if (glfwUpdateGamepadMappings(buf)) {
        println(s"ControllerHandler: Loaded ${bytes.length} bytes of gamepad mappings")
      } else {
        println("ControllerHandler: glfwUpdateGamepadMappings returned false")
      }
    } catch {
      case e: Throwable =>
        println(s"ControllerHandler: Failed to load gamepad mappings: ${e.getMessage}")
    }
  }

  /** Generate and register a standard Xbox-layout mapping for an unmapped joystick. */
  private def tryAutoMap(jid: Int): Boolean = {
    val guid = glfwGetJoystickGUID(jid)
    if (guid == null) return false
    val name = glfwGetJoystickName(jid)

    val axes = glfwGetJoystickAxes(jid)
    val buttons = glfwGetJoystickButtons(jid)
    val numAxes = if (axes != null) axes.limit() else 0
    val numButtons = if (buttons != null) buttons.limit() else 0

    // Log raw resting axis values for diagnostics
    val axisVals = if (axes != null) {
      (0 until numAxes).map(i => f"a$i=${axes.get(i)}%.2f").mkString(", ")
    } else "none"
    println(s"ControllerHandler: Joystick $jid GUID=$guid name='$name' axes=$numAxes buttons=$numButtons")
    println(s"ControllerHandler: Raw axis rest values: $axisVals")

    // Need at least 4 axes (two sticks) and 1 button to be useful
    if (numAxes < 4 || numButtons < 1) return false

    val os = System.getProperty("os.name", "").toLowerCase
    val platform = if (os.contains("mac")) "Mac OS X"
                   else if (os.contains("win")) "Windows"
                   else "Linux"

    val rest = new Array[Float](numAxes)
    if (axes != null) for (i <- 0 until numAxes) rest(i) = axes.get(i)
    val mapping = ControllerHandler.autoMapping(guid, name, platform, rest, numButtons)
    println(s"ControllerHandler: Auto-mapping: $mapping")

    val mappingBytes = mapping.getBytes("UTF-8")
    val buf = BufferUtils.createByteBuffer(mappingBytes.length + 1)
    buf.put(mappingBytes)
    buf.put(0.toByte)
    buf.flip()

    if (glfwUpdateGamepadMappings(buf)) {
      println(s"ControllerHandler: Auto-mapping registered successfully")
      glfwJoystickIsGamepad(jid)
    } else {
      println(s"ControllerHandler: Auto-mapping registration failed")
      false
    }
  }

  private def resolveResourceStream(relativePath: String): InputStream = {
    val direct = new File(relativePath)
    if (direct.exists()) return new FileInputStream(direct)

    val buildWorkDir = System.getenv("BUILD_WORKING_DIRECTORY")
    if (buildWorkDir != null) {
      val fromWorkDir = new File(buildWorkDir, relativePath)
      if (fromWorkDir.exists()) return new FileInputStream(fromWorkDir)
    }

    getClass.getClassLoader.getResourceAsStream(relativePath)
  }

  def update(): Unit = {
    _stickAiming = false
    _backHeld = false
    if (!initialized) return

    // Note: glfwPollEvents() is called by the game loop — not needed here

    // Scan for connected gamepad if we don't have one (throttled to once per second)
    if (gamepadId < 0) {
      val now = System.currentTimeMillis()
      if (now - lastScanTime < 1000) return
      lastScanTime = now

      var i = GLFW_JOYSTICK_1
      while (i <= GLFW_JOYSTICK_LAST && gamepadId < 0) {
        if (glfwJoystickPresent(i)) {
          if (glfwJoystickIsGamepad(i)) {
            gamepadId = i
            println(s"ControllerHandler: Gamepad detected: ${glfwGetGamepadName(i)}")
          } else {
            // Try auto-mapping with standard Xbox layout
            if (tryAutoMap(i)) {
              gamepadId = i
              autoMapped = true
              println(s"ControllerHandler: Gamepad detected via auto-map: ${glfwGetGamepadName(i)}")
            }
          }
        }
        i += 1
      }
      if (gamepadId < 0) return
    }

    // Check gamepad is still connected
    if (!glfwJoystickIsGamepad(gamepadId)) {
      println("ControllerHandler: Gamepad disconnected")
      gamepadId = -1
      autoMapped = false
      return
    }

    if (!glfwGetGamepadState(gamepadId, state)) return

    // Log mapped axis values once per second for first 5 seconds
    if (diagFrames < 5) {
      val now = System.currentTimeMillis()
      if (now - lastDiagTime >= 1000) {
        lastDiagTime = now
        diagFrames += 1
        val lx = state.axes(GLFW_GAMEPAD_AXIS_LEFT_X)
        val ly = state.axes(GLFW_GAMEPAD_AXIS_LEFT_Y)
        val rx = state.axes(GLFW_GAMEPAD_AXIS_RIGHT_X)
        val ry = state.axes(GLFW_GAMEPAD_AXIS_RIGHT_Y)
        val lt = state.axes(GLFW_GAMEPAD_AXIS_LEFT_TRIGGER)
        val rt = state.axes(GLFW_GAMEPAD_AXIS_RIGHT_TRIGGER)
        val btns = (0 until 15).map(i => state.buttons(i).toInt).mkString(",")
        println(f"ControllerHandler DIAG: LX=$lx%.3f LY=$ly%.3f RX=$rx%.3f RY=$ry%.3f LT=$lt%.3f RT=$rt%.3f btns=[$btns]")
      }
    }

    applyPad(state)
  }

  /**
   * One frame of the pad as `pad` has it: what [[update]] reads from GLFW each frame, and what a test hands in
   * (ControllerHandlerTest), so everything the pad does in the game is the same code whether a pad or a test
   * pressed it. Edges (a button just pressed, the trigger just pulled or let go) are against the last frame's.
   */
  private[client] def applyPad(pad: GLFWGamepadState): Unit = {
    state = pad
    _stickAiming = false
    _backHeld = false
    // Start: the menu up, or away
    if (justPressed(GLFW_GAMEPAD_BUTTON_START)) {
      if (menu.isOpen) menu.close()
      else {
        menu.open()
        client.setMovementInputActive(false)
        client.cancelAims()
      }
    }
    if (menu.isOpen) { if (quests != null) quests.close(); processMenu() }
    else if (quests != null && quests.isOpen) processQuests()
    else {
      _backHeld = state.buttons(GLFW_GAMEPAD_BUTTON_BACK) == GLFW_PRESS.toByte
      if (!client.getIsDead) {
        processMovement()
        processAiming()
        processShooting()
        processAbilities()
        processItems()
        processQuestKeys()
        // The stick turns a raised barrier: send where it faces now, not on the keyboard's next frame
        client.streamBarrier()
      }
    }

    // Save button states for next frame's edge detection
    for (i <- 0 until 15) {
      prevButtons(i) = state.buttons(i)
    }
    prevRightTrigger = state.axes(GLFW_GAMEPAD_AXIS_RIGHT_TRIGGER)
  }

  private def justPressed(button: Int): Boolean = {
    state.buttons(button) == GLFW_PRESS.toByte && prevButtons(button) != GLFW_PRESS.toByte
  }

  /** The menu is up: the pad moves about it and changes what it is on, A presses the button picked,
    * B puts it away. */
  private def processMenu(): Unit = {
    if (justPressed(GLFW_GAMEPAD_BUTTON_DPAD_UP)) menu.navigate(0, -1)
    if (justPressed(GLFW_GAMEPAD_BUTTON_DPAD_DOWN)) menu.navigate(0, 1)
    if (justPressed(GLFW_GAMEPAD_BUTTON_DPAD_LEFT)) menu.navigate(-1, 0)
    if (justPressed(GLFW_GAMEPAD_BUTTON_DPAD_RIGHT)) menu.navigate(1, 0)
    if (justPressed(GLFW_GAMEPAD_BUTTON_A)) menu.activateFocused()
    if (justPressed(GLFW_GAMEPAD_BUTTON_B)) menu.close()
  }

  /** A quest card is up (the MMO's: render/QuestPanel): the pad moves about it, A presses what it is
    * on (its main button, until the pad has moved), B puts it away. The left stick still walks, and
    * walking off puts the talk away by itself; nothing fires or casts. */
  private def processQuests(): Unit = {
    if (justPressed(GLFW_GAMEPAD_BUTTON_DPAD_UP)) quests.navigate(0, -1)
    if (justPressed(GLFW_GAMEPAD_BUTTON_DPAD_DOWN)) quests.navigate(0, 1)
    if (justPressed(GLFW_GAMEPAD_BUTTON_DPAD_LEFT)) quests.navigate(-1, 0)
    if (justPressed(GLFW_GAMEPAD_BUTTON_DPAD_RIGHT)) quests.navigate(1, 0)
    if (justPressed(GLFW_GAMEPAD_BUTTON_A)) quests.activateFocused()
    if (justPressed(GLFW_GAMEPAD_BUTTON_B) || justPressed(GLFW_GAMEPAD_BUTTON_RIGHT_THUMB)) quests.close()
    if (!client.getIsDead) {
      processMovement()
      processAiming()
      client.streamBarrier()
    }
  }

  /** In the MMO's world: the left stick pressed talks to whoever we stand by, or opens the zone's
    * chest when we stand by that, or talks about a hire by one of a town's people or our hireling, and the
    * right stick pressed brings up the quest log (design/mmo.md, *Quests*, *The chest*, *Hirelings*). */
  private def processQuestKeys(): Unit = {
    if (quests == null || !client.isMmoMode || client.inNeitherZone) return
    if (justPressed(GLFW_GAMEPAD_BUTTON_LEFT_THUMB)) {
      val npc = client.npcInReach
      if (npc != null && quests.openTalk(npc)) client.cancelAims()
      // ...or opens the zone's chest, standing by it with nobody to talk to
      else if (npc == null && client.openChest()) client.cancelAims()
      // ...or, by one of a town's people or our own hireling, talks about a hire (design/mmo.md, *Hirelings*)
      else if (npc == null) {
        val folk = client.hireInReach
        if (folk != null && quests.openHire(folk.getId, folk.getCharacterId & 0xFF, client.isOurHireling(folk.getId)))
          client.cancelAims()
      }
    } else if (justPressed(GLFW_GAMEPAD_BUTTON_RIGHT_THUMB)) {
      quests.openLog()
      client.cancelAims()
    }
  }

  private def processMovement(): Unit = {
    if (client.isSwooping) {
      client.tickSwoop()
      return
    }

    // The frame's time, on the display's cadence: what the step's glide is drawn on too
    val now = client.frameNanos
    val moveRate = client.moveStepIntervalMs

    // Left stick for movement
    val rawX = state.axes(GLFW_GAMEPAD_AXIS_LEFT_X)
    val rawY = if (autoMapped) -state.axes(GLFW_GAMEPAD_AXIS_LEFT_Y) else state.axes(GLFW_GAMEPAD_AXIS_LEFT_Y)

    val magnitude = Math.sqrt(rawX * rawX + rawY * rawY).toFloat
    if (magnitude < DEADZONE) {
      client.setMovementInputActive(false)
      return
    }

    // Normalize and discretize to 8-way screen direction
    val nx = rawX / magnitude
    val ny = rawY / magnitude
    val sx = if (nx > 0.38f) 1 else if (nx < -0.38f) -1 else 0
    val sy = if (ny > 0.38f) 1 else if (ny < -0.38f) -1 else 0

    if (sx == 0 && sy == 0) {
      client.setMovementInputActive(false)
      return
    }

    // Convert screen direction to isometric world direction (same as WASD)
    var dx = sx + sy
    var dy = -sx + sy
    dx = Math.max(-1, Math.min(1, dx))
    dy = Math.max(-1, Math.min(1, dy))

    // Pure left/right (screen horizontal) moves 2x the screen distance of up/down
    // due to the 2:1 isometric tile ratio, so double the delay to equalize visual speed
    val effectiveRate = moveRate * Movement.intervalsFor(dx, dy) * 1000000L
    if (steppedYet && now - lastStepDue < effectiveRate) return

    client.setMovementInputActive(true)
    // Counted from when the step fell due, not from this frame, and glided from then, as the
    // keyboard does (Movement, LocalMovement.movePlayer)
    val due = if (steppedYet) Movement.nextStepFrom(lastStepDue + effectiveRate, now, effectiveRate) else now
    client.movePlayer(dx, dy, due, effectiveRate)
    lastStepDue = due
    steppedYet = true
  }

  private def processAiming(): Unit = {
    // Right stick for aiming
    val rawX = state.axes(GLFW_GAMEPAD_AXIS_RIGHT_X)
    val rawY = if (autoMapped) -state.axes(GLFW_GAMEPAD_AXIS_RIGHT_Y) else state.axes(GLFW_GAMEPAD_AXIS_RIGHT_Y)

    val magnitude = Math.sqrt(rawX * rawX + rawY * rawY)
    if (magnitude < DEADZONE) return

    val nx = rawX / magnitude
    val ny = rawY / magnitude

    // Convert screen-space stick direction to world-space using inverse isometric transform
    val worldDx = nx + 2.0 * ny
    val worldDy = 2.0 * ny - nx

    val worldMag = Math.sqrt(worldDx * worldDx + worldDy * worldDy)
    if (worldMag < 0.001) return

    val normDx = worldDx / worldMag
    val normDy = worldDy / worldMag

    val playerPos = client.getLocalPosition
    val aimX = playerPos.getX + normDx * AIM_DISTANCE
    val aimY = playerPos.getY + normDy * AIM_DISTANCE
    client.setMouseWorldPosition(aimX, aimY)
    _stickAiming = true
  }

  /** The right trigger is the mouse's left button: it casts the Q or E being aimed as it goes down,
    * and is otherwise the primary, held to aim (or to charge) and fired as it comes up (Attacks). */
  private def processShooting(): Unit = {
    val trigger = state.axes(GLFW_GAMEPAD_AXIS_RIGHT_TRIGGER)
    val triggerPressed = trigger > 0.5f
    val triggerWasPressed = prevRightTrigger > 0.5f

    if (triggerPressed && !triggerWasPressed) client.pressPrimary()
    if (!triggerPressed && triggerWasPressed) client.releasePrimary()
  }

  /** A and B are Q and E: taken up to be aimed and cast by the right trigger, or cast at once with
    * nothing to aim (Attacks). Y is R, both ready again. The left bumper is the mouse's right button:
    * it puts away whatever is aimed or held. */
  private def processAbilities(): Unit = {
    // A button -> Q ability (slot 0)
    if (justPressed(GLFW_GAMEPAD_BUTTON_A)) client.pressAbility(0)
    // B button -> E ability (slot 1)
    if (justPressed(GLFW_GAMEPAD_BUTTON_B)) client.pressAbility(1)
    // Y button -> R, the cooldowns reset
    if (justPressed(GLFW_GAMEPAD_BUTTON_Y)) client.pressReset()
    if (justPressed(GLFW_GAMEPAD_BUTTON_LEFT_BUMPER)) client.cancelAims()
    // X button -> burst shot
    if (justPressed(GLFW_GAMEPAD_BUTTON_X)) {
      val now = System.currentTimeMillis()
      if (now - lastBurstTime >= Constants.BURST_SHOT_COOLDOWN_MS) {
        client.shootAllDirections()
        lastBurstTime = now
      }
    }
  }

  private def processItems(): Unit = {
    // D-pad -> items: a heart, a star, a gem and a shield; with the right bumper held, a cross, an arrow,
    // a blood drop and a fence
    val second = state.buttons(GLFW_GAMEPAD_BUTTON_RIGHT_BUMPER) == GLFW_PRESS.toByte
    if (justPressed(GLFW_GAMEPAD_BUTTON_DPAD_UP)) {
      client.useItem(if (second) ItemType.Cross.id else ItemType.Heart.id)
    }
    if (justPressed(GLFW_GAMEPAD_BUTTON_DPAD_RIGHT)) {
      client.useItem(if (second) ItemType.Arrow.id else ItemType.Star.id)
    }
    if (justPressed(GLFW_GAMEPAD_BUTTON_DPAD_DOWN)) {
      client.useItem(if (second) ItemType.BloodDrop.id else ItemType.Gem.id)
    }
    if (justPressed(GLFW_GAMEPAD_BUTTON_DPAD_LEFT)) {
      client.useItem(if (second) ItemType.Fence.id else ItemType.Shield.id)
    }
  }

  def cleanup(): Unit = {
    if (initialized) {
      // Don't terminate GLFW here — GLFWManager owns the lifecycle
      initialized = false
    }
  }
}

object ControllerHandler {
  /**
   * The SDL mapping a joystick GLFW knows no mapping for is given (an Xbox's layout): each axis taken by where it
   * rests (`rest`), a trigger resting near an end (-1) and a stick near the middle, the sticks then the left stick's
   * X and Y and the right's, the triggers the left's and the right's, in the joystick's order; and the buttons an
   * Xbox pad's in its order, as many as it has (A, B, X, Y, the bumpers, Back, Start, the sticks, the guide, the pad).
   */
  def autoMapping(guid: String, name: String, platform: String, rest: Array[Float], numButtons: Int): String = {
    val stickAxes = new java.util.ArrayList[Int]()
    val triggerAxes = new java.util.ArrayList[Int]()
    for (i <- rest.indices) {
      if (Math.abs(rest(i)) > 0.5) triggerAxes.add(i)
      else stickAxes.add(i)
    }
    val sb = new StringBuilder()
    sb.append(s"$guid,$name,platform:$platform")
    if (stickAxes.size() >= 1) sb.append(s",leftx:a${stickAxes.get(0)}")
    if (stickAxes.size() >= 2) sb.append(s",lefty:a${stickAxes.get(1)}")
    if (stickAxes.size() >= 3) sb.append(s",rightx:a${stickAxes.get(2)}")
    if (stickAxes.size() >= 4) sb.append(s",righty:a${stickAxes.get(3)}")
    if (triggerAxes.size() >= 1) sb.append(s",lefttrigger:a${triggerAxes.get(0)}")
    if (triggerAxes.size() >= 2) sb.append(s",righttrigger:a${triggerAxes.get(1)}")
    if (numButtons >= 1)  sb.append(",a:b0")
    if (numButtons >= 2)  sb.append(",b:b1")
    if (numButtons >= 3)  sb.append(",x:b2")
    if (numButtons >= 4)  sb.append(",y:b3")
    if (numButtons >= 5)  sb.append(",leftshoulder:b4")
    if (numButtons >= 6)  sb.append(",rightshoulder:b5")
    if (numButtons >= 7)  sb.append(",back:b6")
    if (numButtons >= 8)  sb.append(",start:b7")
    if (numButtons >= 9)  sb.append(",leftstick:b8")
    if (numButtons >= 10) sb.append(",rightstick:b9")
    if (numButtons >= 11) sb.append(",guide:b10")
    if (numButtons >= 12) sb.append(",dpup:b11")
    if (numButtons >= 13) sb.append(",dpdown:b12")
    if (numButtons >= 14) sb.append(",dpleft:b13")
    if (numButtons >= 15) sb.append(",dpright:b14")
    sb.append(",")
    sb.toString()
  }
}
