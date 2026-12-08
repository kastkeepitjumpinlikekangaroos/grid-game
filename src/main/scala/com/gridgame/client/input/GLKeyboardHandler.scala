package com.gridgame.client.input

import com.gridgame.common.Constants
import com.gridgame.common.model.ItemType
import com.gridgame.common.model.Movement
import com.gridgame.common.protocol.ChatScope

import org.lwjgl.glfw.GLFW._
import org.lwjgl.glfw.GLFWKeyCallback

import scala.collection.mutable
import com.gridgame.client.diagnostics.Diagnostics
import com.gridgame.client.game.{ClientState, GameClient}
import com.gridgame.client.render.{MatchMenu, QuestPanel}
import com.gridgame.common.diagnostics.Recording.InputDevice

/**
 * GLFW keyboard handler. Mirrors KeyboardHandler logic but uses GLFW key codes.
 * Installed as a GLFW key callback on the game window.
 *
 * Esc brings up the match's menu (`menu`, render/MatchMenu), and Esc again puts it away; while it is
 * up it has the keyboard (the arrow keys, Enter, Space), and nothing walks or casts. Tab held holds
 * the scoreboard up (in the MMO's world the zone's map: [[tabHeld]], which the match's window hands the
 * renderer, which says which). F8, F11 and F7 work
 * whatever is up.
 *
 * In the MMO's world F talks to whoever of its people we stand by, or opens the zone's chest of gold
 * when we stand by that (`GameClient.openChest`; design/mmo.md, *The chest*), and L brings up the quest log
 * (`quests`, render/QuestPanel; design/mmo.md, *Quests*). A card of theirs doesn't take the game
 * away as the menu does: its own keys work it (Esc closes it, F or Enter presses its main button,
 * the arrows move about it, L puts the log away), and any other key puts it away and does what it
 * does, so nobody is held in a card while a fight comes to them.
 */
class GLKeyboardHandler(client: GameClient, val menu: MatchMenu = new MatchMenu(), val quests: QuestPanel = null,
                        val pit: com.gridgame.client.render.PitPanel = null,
                        val party: com.gridgame.client.render.PartyPanel = null)
    extends GLFWKeyCallback {
  private val pressedKeys: mutable.Set[Int] = mutable.Set.empty
  // The keys held that a match's recording keeps (Recording.Keys), kept up as they go down and up
  private var _heldMask = 0
  // When the last step fell due, on the frames' clock (GameClient.frameNanos), and whether one has
  private var lastStepDue: Long = 0L
  private var steppedYet = false
  private var lastBurstTime: Long = 0
  private var _f11JustPressed: Boolean = false
  // Tab, down: the scoreboard (the zone's map in the MMO's world) is up for as long as it is
  private var _tabHeld = false

  // Chat input state
  var isChatMode: Boolean = false
  val chatInputBuffer = new StringBuilder(Constants.MAX_CHAT_MESSAGE_LEN)

  /** Set by the game scene: the player marks this moment for a problem report (F8). */
  var onMarkMoment: () => Unit = () => ()

  /** Whether Tab is held down: the scoreboard (the zone's map in the MMO's world) is up while it is (not while
    * the menu or the chat is). */
  def tabHeld: Boolean = _tabHeld

  override def invoke(window: Long, key: Int, scancode: Int, action: Int, mods: Int): Unit = {
    // Into the match's recording, but for what is typed into chat, which is the player's own
    val recorder = Diagnostics.recorder
    if (recorder != null) recorder.input(InputDevice.Keyboard, action, if (isChatMode) -1 else key, mods)

    // F8 marks the moment, whatever else is going on: the moment something looked wrong
    if (action == GLFW_PRESS && key == GLFW_KEY_F8) {
      onMarkMoment()
      return
    }

    // Tab holds the scoreboard up while it is down; letting it go always takes it down, whatever came
    // up in between (the chat, the menu), or it could stay up with no Tab held
    if (key == GLFW_KEY_TAB) {
      if (action == GLFW_RELEASE) _tabHeld = false
      else if (action == GLFW_PRESS && !isChatMode && !menu.isOpen) _tabHeld = true
      return
    }

    if (isChatMode && action == GLFW_PRESS) {
      handleChatKey(key, mods)
      return
    }

    // The menu has the keyboard while it is up
    if (menu.isOpen) {
      if (action == GLFW_PRESS || action == GLFW_REPEAT) menuKey(key, action == GLFW_REPEAT)
      return
    }

    // A quest card is up: its keys are its own, and anything else puts it away and goes on below
    if (quests != null && quests.isOpen && (action == GLFW_PRESS || action == GLFW_REPEAT)) {
      if (questKey(key, action == GLFW_REPEAT)) return
    }
    // ...and the same for a tavern's pit's card
    if (pit != null && pit.isOpen && (action == GLFW_PRESS || action == GLFW_REPEAT)) {
      if (pitKey(key, action == GLFW_REPEAT)) return
    }
    // ...and for our party's card
    if (party != null && party.isOpen && (action == GLFW_PRESS || action == GLFW_REPEAT)) {
      if (partyKey(key, action == GLFW_REPEAT)) return
    }

    if (action == GLFW_PRESS && key == GLFW_KEY_ESCAPE) {
      openMenu()
      return
    }

    // Watching a bout of a tavern's pit: no player of ours in it, so nothing we press is a step, a shot or a cast;
    // A and D (or the arrows, or Space) put the camera on another fighter, Esc brings up the menu (its Leave stops
    // watching), and the chat and Tab are as ever
    if (client.isWatching) {
      if (action == GLFW_PRESS) key match {
        case GLFW_KEY_A | GLFW_KEY_LEFT | GLFW_KEY_W | GLFW_KEY_UP => client.watchNext(-1)
        case GLFW_KEY_D | GLFW_KEY_RIGHT | GLFW_KEY_S | GLFW_KEY_DOWN | GLFW_KEY_SPACE => client.watchNext(1)
        case GLFW_KEY_T | GLFW_KEY_ENTER => enterChatMode()
        case GLFW_KEY_F11 => _f11JustPressed = true
        case GLFW_KEY_F7 => com.gridgame.client.gl.RenderQuality.cycleTier()
        case _ =>
      }
      return
    }

    // B in a tavern of the MMO's world brings up its pit's card, and puts it away
    if (action == GLFW_PRESS && key == GLFW_KEY_B && pit != null && client.inTavern && !client.getIsDead && !client.inNeitherZone) {
      if (quests != null) quests.close()
      if (party != null) party.close()
      pit.toggle()
      client.cancelAims()
      return
    }

    // P in the MMO's world brings up our party's card (design/mmo.md, *Parties*), and puts it away
    if (action == GLFW_PRESS && key == GLFW_KEY_P && party != null && client.isMmoMode && !client.getIsDead && !client.inNeitherZone) {
      if (quests != null) quests.close()
      if (pit != null) pit.close()
      party.toggle()
      client.cancelAims()
      return
    }

    // F talks to whoever we stand by, L brings up the quest log: in the MMO's world, alive
    if (action == GLFW_PRESS && quests != null && client.isMmoMode && !client.getIsDead && !client.inNeitherZone) {
      if (key == GLFW_KEY_F) {
        if (pit != null) pit.close()
        if (party != null) party.close()
        val npc = client.npcInReach
        if (npc != null && quests.openTalk(npc)) { client.cancelAims(); return }
        // ...or opens the zone's chest, standing by it with nobody to talk to (design/mmo.md, *The chest*)
        if (npc == null && client.openChest()) { client.cancelAims(); return }
        // ...or, by one of a town's people or our own hireling, talks about a hire (design/mmo.md, *Hirelings*)
        if (npc == null) {
          val folk = client.hireInReach
          if (folk != null && quests.openHire(folk.getId, folk.getCharacterId & 0xFF, client.isOurHireling(folk.getId))) {
            client.cancelAims()
            return
          }
        }
      } else if (key == GLFW_KEY_L) {
        quests.openLog()
        client.cancelAims()
        return
      }
    }

    if (action == GLFW_PRESS) _heldMask |= GLKeyboardHandler.maskOf(key)
    else if (action == GLFW_RELEASE) _heldMask &= ~GLKeyboardHandler.maskOf(key)

    if (action == GLFW_PRESS) {
      pressedKeys.add(key)
      if (key == GLFW_KEY_F11) _f11JustPressed = true
      // F7 cycles graphics quality, so a player on a slow machine can drop it mid-match
      // without restarting or finding a launch flag.
      if (key == GLFW_KEY_F7) com.gridgame.client.gl.RenderQuality.cycleTier()
      if (client.getIsDead) {
        if (client.clientState != ClientState.PLAYING) processRejoin()
      } else {
        // T or Enter opens chat (only when alive and not already in chat)
        if (key == GLFW_KEY_T || key == GLFW_KEY_ENTER) {
          enterChatMode()
          return
        }
        processUseItem(key)
        processBurstShot(key, mods)
        processAbilities(key)
      }
    } else if (action == GLFW_RELEASE) {
      pressedKeys.remove(key)
    }
  }

  private def enterChatMode(): Unit = {
    if (quests != null) quests.close()
    if (pit != null) pit.close()
    if (party != null) party.close()
    isChatMode = true
    client.isChatOpen = true
    pressedKeys.clear()
    _heldMask = 0
    _tabHeld = false
    // Typing isn't attacking: whatever was aimed or held is put away without going off
    client.cancelAims()
    chatInputBuffer.clear()
    client.chatInputText = ""
  }

  /**
   * A key while a quest card is up: whether it was the card's. Esc closes it; F or Enter presses its
   * main button (take the quest, hand it in, close) and Space the one the keyboard is on; the arrows
   * move between its buttons or down its rows (held, they go on); L puts the log away, or brings it
   * up over the talk. A key held to walk, or one that does nothing by itself, leaves it be; any
   * other puts it away and is the game's, as if no card had been up.
   */
  private def questKey(key: Int, repeat: Boolean): Boolean = key match {
    case GLFW_KEY_ESCAPE => if (!repeat) quests.close(); true
    case GLFW_KEY_F | GLFW_KEY_ENTER | GLFW_KEY_KP_ENTER => if (!repeat) quests.activateMain(); true
    case GLFW_KEY_SPACE => if (!repeat) quests.activateFocused(); true
    case GLFW_KEY_L => if (!repeat) quests.toggleLog(); true
    case GLFW_KEY_UP => quests.navigate(0, -1); true
    case GLFW_KEY_DOWN => quests.navigate(0, 1); true
    case GLFW_KEY_LEFT => quests.navigate(-1, 0); true
    case GLFW_KEY_RIGHT => quests.navigate(1, 0); true
    case GLFW_KEY_LEFT_SHIFT | GLFW_KEY_RIGHT_SHIFT | GLFW_KEY_LEFT_CONTROL | GLFW_KEY_RIGHT_CONTROL |
         GLFW_KEY_LEFT_ALT | GLFW_KEY_RIGHT_ALT | GLFW_KEY_LEFT_SUPER | GLFW_KEY_RIGHT_SUPER |
         GLFW_KEY_F7 | GLFW_KEY_F11 => false
    case _ =>
      if (!repeat) quests.close()
      false
  }

  /**
   * A key while the pit's card is up: whether it was the card's. Esc and B put it away; the arrows go through its
   * buttons in the order they are laid (held, they go on); Enter and Space press the one the keyboard is on. A key
   * held to walk, or one that does nothing by itself, leaves it be; any other puts it away and is the game's.
   */
  private def pitKey(key: Int, repeat: Boolean): Boolean = key match {
    case GLFW_KEY_ESCAPE | GLFW_KEY_B => if (!repeat) pit.close(); true
    case GLFW_KEY_ENTER | GLFW_KEY_KP_ENTER | GLFW_KEY_SPACE => if (!repeat) pit.activateFocused(); true
    case GLFW_KEY_UP | GLFW_KEY_LEFT => pit.navigate(-1); true
    case GLFW_KEY_DOWN | GLFW_KEY_RIGHT => pit.navigate(1); true
    case GLFW_KEY_LEFT_SHIFT | GLFW_KEY_RIGHT_SHIFT | GLFW_KEY_LEFT_CONTROL | GLFW_KEY_RIGHT_CONTROL |
         GLFW_KEY_LEFT_ALT | GLFW_KEY_RIGHT_ALT | GLFW_KEY_LEFT_SUPER | GLFW_KEY_RIGHT_SUPER |
         GLFW_KEY_F7 | GLFW_KEY_F11 => false
    case _ =>
      if (!repeat) pit.close()
      false
  }

  /**
   * A key while our party's card is up: whether it was the card's. Esc and P put it away; the arrows go through its
   * buttons in the order they are laid (held, they go on); Enter and Space press the one the keyboard is on. A key held
   * to walk, or one that does nothing by itself, leaves it be; any other puts it away and is the game's.
   */
  private def partyKey(key: Int, repeat: Boolean): Boolean = key match {
    case GLFW_KEY_ESCAPE | GLFW_KEY_P => if (!repeat) party.close(); true
    case GLFW_KEY_ENTER | GLFW_KEY_KP_ENTER | GLFW_KEY_SPACE => if (!repeat) party.activateFocused(); true
    case GLFW_KEY_UP | GLFW_KEY_LEFT => party.navigate(-1); true
    case GLFW_KEY_DOWN | GLFW_KEY_RIGHT => party.navigate(1); true
    case GLFW_KEY_LEFT_SHIFT | GLFW_KEY_RIGHT_SHIFT | GLFW_KEY_LEFT_CONTROL | GLFW_KEY_RIGHT_CONTROL |
         GLFW_KEY_LEFT_ALT | GLFW_KEY_RIGHT_ALT | GLFW_KEY_LEFT_SUPER | GLFW_KEY_RIGHT_SUPER |
         GLFW_KEY_F7 | GLFW_KEY_F11 => false
    case _ =>
      if (!repeat) party.close()
      false
  }

  /** Esc: the menu up, and everything held let go, as for the chat. What was aimed or held is put away
    * without going off: the next click is the menu's. */
  private def openMenu(): Unit = {
    if (quests != null) quests.close()
    if (pit != null) pit.close()
    if (party != null) party.close()
    menu.open()
    pressedKeys.clear()
    _heldMask = 0
    _tabHeld = false
    client.setMovementInputActive(false)
    client.cancelAims()
  }

  /** A key while the menu is up: Esc puts it away, the arrows move about it and change what they are
    * on (held down, they go on), Enter or Space presses the button picked. F11 and F7 still do theirs. */
  private def menuKey(key: Int, repeat: Boolean): Unit = key match {
    case GLFW_KEY_ESCAPE => if (!repeat) menu.close()
    case GLFW_KEY_UP => menu.navigate(0, -1)
    case GLFW_KEY_DOWN => menu.navigate(0, 1)
    case GLFW_KEY_LEFT => menu.navigate(-1, 0)
    case GLFW_KEY_RIGHT => menu.navigate(1, 0)
    case GLFW_KEY_ENTER | GLFW_KEY_KP_ENTER | GLFW_KEY_SPACE => if (!repeat) menu.activateFocused()
    case GLFW_KEY_F11 => if (!repeat) _f11JustPressed = true
    case GLFW_KEY_F7 => if (!repeat) com.gridgame.client.gl.RenderQuality.cycleTier()
    case _ =>
  }

  private def exitChatMode(): Unit = {
    isChatMode = false
    client.isChatOpen = false
    client.chatInputText = ""
  }

  private def handleChatKey(key: Int, mods: Int): Unit = {
    key match {
      case GLFW_KEY_ENTER =>
        val msg = chatInputBuffer.toString.trim
        if (msg.nonEmpty) {
          val scope = if ((mods & GLFW_MOD_SHIFT) != 0) ChatScope.TEAM else ChatScope.GAME
          client.sendChatMessage(msg, scope)
        }
        exitChatMode()

      case GLFW_KEY_ESCAPE =>
        exitChatMode()

      case GLFW_KEY_BACKSPACE =>
        if (chatInputBuffer.nonEmpty) {
          chatInputBuffer.deleteCharAt(chatInputBuffer.length - 1)
          client.chatInputText = chatInputBuffer.toString
        }

      case _ => // Character input handled by GLFW char callback
    }
  }

  def clearAllKeys(): Unit = {
    pressedKeys.clear()
    _heldMask = 0
    _tabHeld = false
    client.setMovementInputActive(false)
    // A key or button let go of in another window never comes up in this one, and the click that
    // brings this one back is no cast of what was aimed before it went
    client.cancelAims()
    if (isChatMode) exitChatMode()
    if (quests != null) quests.close()
    if (pit != null) pit.close()
    if (party != null) party.close()
  }

  /** Called each frame from the game loop. */
  def update(): Unit = {
    // Watching a bout: no player of ours to walk or hold up (Pits)
    if (client.isWatching) return
    // A barrier keeps turning, and its end is announced, while typing
    if (!client.getIsDead) client.streamBarrier()
    if (!isChatMode && !client.getIsDead) {
      if (client.isSwooping) {
        client.tickSwoop()
      } else {
        processMovement()
      }
      // Said again every 100ms while it lasts. A phase too: its cast is one datagram, and with it
      // lost, a player standing still in their phase was never phased on the server — hit through
      // it all, while their own client showed them untouchable and held their fire
      if (client.isCharging || client.hasShield || client.hasGemBoost || client.isPhased) {
        client.sendChargingUpdate()
      }
    }
    // Where we are, said again now and then whatever we are doing, typing too: last, so what this
    // frame has sent already counts (GameClient.resendPositionIfQuiet)
    if (!client.getIsDead) client.resendPositionIfQuiet()
  }

  /** The keys held that a match's recording keeps, as Recording.Keys has them. */
  def heldMask: Int = _heldMask

  /** Consume F11 press event. Returns true once per press, then resets. */
  def consumeF11Press(): Boolean = {
    if (_f11JustPressed) { _f11JustPressed = false; true } else false
  }

  private def processRejoin(): Unit = {
    if (pressedKeys.contains(GLFW_KEY_ENTER)) client.rejoin()
  }

  private def processBurstShot(key: Int, mods: Int): Unit = {
    if (key != GLFW_KEY_SPACE || (mods & GLFW_MOD_SHIFT) == 0) return
    val now = System.currentTimeMillis()
    if (now - lastBurstTime < Constants.BURST_SHOT_COOLDOWN_MS) return
    client.shootAllDirections()
    lastBurstTime = now
  }

  private def processUseItem(key: Int): Unit = {
    val itemTypeId: Byte = key match {
      case GLFW_KEY_1 => ItemType.Heart.id
      case GLFW_KEY_2 => ItemType.Star.id
      case GLFW_KEY_3 => ItemType.Gem.id
      case GLFW_KEY_4 => ItemType.Shield.id
      case GLFW_KEY_5 => ItemType.Fence.id
      case GLFW_KEY_6 => ItemType.BloodDrop.id
      case GLFW_KEY_7 => ItemType.Cross.id
      case GLFW_KEY_8 => ItemType.Arrow.id
      case _ => -1
    }
    if (itemTypeId >= 0) client.useItem(itemTypeId)
  }

  /** Q and E going down: taken up to be aimed, and cast by the next click, or cast now with nothing
    * to aim (Attacks). Their coming up does nothing. R has both ready again, once a minute. */
  private def processAbilities(key: Int): Unit = {
    key match {
      case GLFW_KEY_Q => client.pressAbility(0)
      case GLFW_KEY_E => client.pressAbility(1)
      case GLFW_KEY_R => client.pressReset()
      case _ =>
    }
  }

  private def processMovement(): Unit = {
    // The frame's time, on the display's cadence: what the step's glide is drawn on too
    val now = client.frameNanos
    if (client.isSwooping) return

    val moveRate = client.moveStepIntervalMs

    // Isometric WASD
    var dx = 0
    var dy = 0
    if (pressedKeys.contains(GLFW_KEY_W)) { dx -= 1; dy -= 1 }
    if (pressedKeys.contains(GLFW_KEY_S)) { dx += 1; dy += 1 }
    if (pressedKeys.contains(GLFW_KEY_A)) { dx -= 1; dy += 1 }
    if (pressedKeys.contains(GLFW_KEY_D)) { dx += 1; dy -= 1 }

    dx = Math.max(-1, Math.min(1, dx))
    dy = Math.max(-1, Math.min(1, dy))

    client.setMovementInputActive(dx != 0 || dy != 0)

    // Pure left/right (A or D alone) moves 2x the screen distance of up/down
    // due to the 2:1 isometric tile ratio, so double the delay to equalize visual speed
    val effectiveRate = moveRate * Movement.intervalsFor(dx, dy) * 1000000L
    if (steppedYet && now - lastStepDue < effectiveRate) return

    if (dx != 0 || dy != 0) {
      // Counted from when the step fell due, not from this frame, or at 60 fps a melee
      // character's 53ms step would wait for the fourth frame and walk at 67ms (Movement); and
      // glided from then, so the walk is drawn at its pace whichever frame took each step
      val due = if (steppedYet) Movement.nextStepFrom(lastStepDue + effectiveRate, now, effectiveRate) else now
      client.movePlayer(dx, dy, due, effectiveRate)
      lastStepDue = due
      steppedYet = true
    }
  }
}

object GLKeyboardHandler {
  import com.gridgame.common.diagnostics.Recording.Keys

  /** A key's bit in a match recording's frames (Recording.Keys), 0 for one it doesn't keep. */
  def maskOf(key: Int): Int = key match {
    case GLFW_KEY_W => Keys.W
    case GLFW_KEY_A => Keys.A
    case GLFW_KEY_S => Keys.S
    case GLFW_KEY_D => Keys.D
    case GLFW_KEY_SPACE => Keys.Space
    case GLFW_KEY_LEFT_SHIFT | GLFW_KEY_RIGHT_SHIFT => Keys.Shift
    case GLFW_KEY_Q => Keys.Q
    case GLFW_KEY_E => Keys.E
    case GLFW_KEY_R => Keys.R
    case _ => 0
  }
}
