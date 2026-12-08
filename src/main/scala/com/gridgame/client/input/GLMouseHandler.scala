package com.gridgame.client.input

import com.gridgame.client.render.{GameCamera, IsometricTransform, MatchMenu, QuestPanel}

import org.lwjgl.glfw.GLFW._
import com.gridgame.client.diagnostics.Diagnostics
import com.gridgame.client.game.GameClient
import com.gridgame.common.diagnostics.Recording.{InputDevice, Keys}

/**
 * GLFW mouse handler. Mirrors MouseHandler logic but uses GLFW callbacks.
 * Tracks cursor position and mouse button state for aiming and shooting: the left button casts the
 * Q or E being aimed as it goes down, and is otherwise the primary, held to aim (or to charge) and
 * fired as it comes up; the right button puts away whatever is aimed or held without it going off
 * (Attacks).
 *
 * While the match's menu is up (`menu`, which Esc brings up) the mouse is the menu's: its clicks
 * work it and nothing else, and the aim stays where it was. A click the menu took fires nothing let
 * go of after the menu has gone: the match never saw it go down, and the primary only goes off as
 * a button it saw go down comes up (Attacks.releasePrimary).
 *
 * While a quest card is up (`quests`, the MMO's: render/QuestPanel) the left button is the card's: a
 * click on it works it, a click off it puts it away, and neither is a shot. The aim still follows the
 * pointer, since the game goes on under a card. The wheel scrolls the quest log, over it, and is
 * nothing to the game otherwise.
 */
class GLMouseHandler(client: GameClient, camera: GameCamera, menu: MatchMenu = new MatchMenu(),
                     quests: QuestPanel = null, pit: com.gridgame.client.render.PitPanel = null,
                     party: com.gridgame.client.render.PartyPanel = null) {
  private var _cursorX: Double = 0
  private var _cursorY: Double = 0
  // The buttons held, as a match recording's frames keep them (Recording.Keys)
  private var _heldMask = 0

  def heldMask: Int = _heldMask

  def cursorX: Double = _cursorX
  def cursorY: Double = _cursorY

  /** Called from GLFW cursor position callback. */
  def onCursorPos(x: Double, y: Double): Unit = {
    _cursorX = x
    _cursorY = y
    if (menu.isOpen) {
      menu.pointerMoved(x.toFloat, y.toFloat)
      return
    }
    if (quests != null && quests.isOpen) quests.pointerMoved(x.toFloat, y.toFloat)
    if (pit != null && pit.isOpen) pit.pointerMoved(x.toFloat, y.toFloat)
    if (party != null && party.isOpen) party.pointerMoved(x.toFloat, y.toFloat)
    camera.screenToWorldInto(x, y)
    client.setMouseWorldPosition(IsometricTransform.lastWorldX, IsometricTransform.lastWorldY)
  }

  /** Recompute mouse world position from current cursor and camera state.
    * Call each frame after camera.update() so the world position stays accurate
    * even when the mouse is stationary but the camera is moving. Not while the menu is up: the
    * pointer is on the menu, not aiming. */
  def refreshWorldPosition(): Unit = {
    if (menu.isOpen) return
    camera.screenToWorldInto(_cursorX, _cursorY)
    client.setMouseWorldPosition(IsometricTransform.lastWorldX, IsometricTransform.lastWorldY)
  }

  /** Called from GLFW mouse button callback. */
  def onMouseButton(button: Int, action: Int, mods: Int): Unit = {
    // Into the match's recording (a problem report's), with where it aimed in the frames around it
    val recorder = Diagnostics.recorder
    if (recorder != null) recorder.input(InputDevice.Mouse, action, button, mods)
    val bit = if (button == GLFW_MOUSE_BUTTON_LEFT) Keys.MouseLeft else if (button == GLFW_MOUSE_BUTTON_RIGHT) Keys.MouseRight else 0
    if (action == GLFW_PRESS) _heldMask |= bit else if (action == GLFW_RELEASE) _heldMask &= ~bit
    // The menu's while it is up: its clicks work it and nothing else
    if (menu.isOpen) {
      if (button == GLFW_MOUSE_BUTTON_LEFT) {
        if (action == GLFW_PRESS) menu.pointerPressed(_cursorX.toFloat, _cursorY.toFloat)
        else if (action == GLFW_RELEASE) menu.pointerReleased(_cursorX.toFloat, _cursorY.toFloat)
      }
      return
    }
    // A quest card's while one is up: a click on it works it, a click off it (or the right button)
    // puts it away, and nothing is fired
    if (quests != null && quests.isOpen) {
      if (button == GLFW_MOUSE_BUTTON_LEFT) {
        if (action == GLFW_PRESS) quests.pointerPressed(_cursorX.toFloat, _cursorY.toFloat)
        else if (action == GLFW_RELEASE) quests.pointerReleased(_cursorX.toFloat, _cursorY.toFloat)
      } else if (button == GLFW_MOUSE_BUTTON_RIGHT && action == GLFW_PRESS) quests.close()
      return
    }
    // The pit's card the same way (a tavern's, the MMO's)
    if (pit != null && pit.isOpen) {
      if (button == GLFW_MOUSE_BUTTON_LEFT) {
        if (action == GLFW_PRESS) pit.pointerPressed(_cursorX.toFloat, _cursorY.toFloat)
        else if (action == GLFW_RELEASE) pit.pointerReleased(_cursorX.toFloat, _cursorY.toFloat)
      } else if (button == GLFW_MOUSE_BUTTON_RIGHT && action == GLFW_PRESS) pit.close()
      return
    }
    // ...and our party's card (P, the MMO's)
    if (party != null && party.isOpen) {
      if (button == GLFW_MOUSE_BUTTON_LEFT) {
        if (action == GLFW_PRESS) party.pointerPressed(_cursorX.toFloat, _cursorY.toFloat)
        else if (action == GLFW_RELEASE) party.pointerReleased(_cursorX.toFloat, _cursorY.toFloat)
      } else if (button == GLFW_MOUSE_BUTTON_RIGHT && action == GLFW_PRESS) party.close()
      return
    }
    // Watching a bout: a click puts the camera on the next fighter, and fires nothing (we have nothing to fire)
    if (client.isWatching) {
      if (action == GLFW_PRESS) client.watchNext(if (button == GLFW_MOUSE_BUTTON_RIGHT) -1 else 1)
      return
    }
    if (button == GLFW_MOUSE_BUTTON_RIGHT) {
      if (action == GLFW_PRESS) client.cancelAims()
      return
    }
    if (button != GLFW_MOUSE_BUTTON_LEFT) return

    // Aimed where the cursor is now, as the button goes down and as it comes up
    refreshWorldPosition()
    if (action == GLFW_PRESS) client.pressPrimary()
    else if (action == GLFW_RELEASE) client.releasePrimary()
  }

  /** Called from GLFW scroll callback (`dy` notches, up the positive way): the quest log scrolled, a row
    * a notch, while it is up and the pointer is over it. A trackpad's fractions are added up until they
    * come to a notch. */
  def onScroll(dy: Double): Unit = {
    if (menu.isOpen || quests == null || !quests.isLog || !quests.overPanel(_cursorX.toFloat, _cursorY.toFloat)) {
      wheel = 0.0
      return
    }
    wheel -= dy
    val rows = wheel.toInt
    if (rows != 0) {
      wheel -= rows
      quests.scroll(rows)
    }
  }

  // What the wheel has turned that doesn't yet come to a row
  private var wheel = 0.0
}
