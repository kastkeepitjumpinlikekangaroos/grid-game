package com.gridgame.client.render

import com.gridgame.client.game.Fellows
import com.gridgame.common.model.{Parties, Player}

import java.util.UUID

/**
 * The card of our party of players in the MMO's world (design/mmo.md, *Parties*; drawn by hud/PartyPainter), brought up
 * by P: the party as it stands and what can be done about it now.
 *
 *  - **An ask standing for us**: who asks, with Join and Not now.
 *  - **Our party**: a row each (us among them), its leader marked, where each is; Put out on each of the others' rows
 *    while we lead it.
 *  - **Whoever is near enough to ask** (the nearest few in sight within `Parties.AskCells`, who play players): a row
 *    each with Ask, while we may ask anyone (in no party, or leading one with room).
 *
 * Leave party and Close at its foot. Like the pit's card it doesn't take the game away: the mouse is its own while it is
 * up, a click off it closing it; its keys are Esc and P (close), the arrows (between its buttons, in the order they are
 * laid), Enter and Space (press the one the keyboard is on). What it asks, it asks through its callbacks (the client's
 * `askToParty` and the rest); nothing here changes until the zone's word changes the party it reads. Laid out each frame
 * (`layout`), in the window's units. Only the render thread touches it; no GL.
 */
final class PartyPanel {
  import PartyPanel._

  private var _open = false
  private var _hover = NoControl
  private var _pressed = NoControl
  private var _focus = NoControl
  private var _focusVisible = false
  private var laidOut = false
  private val cx = new Array[Float](ControlCount)
  private val cy = new Array[Float](ControlCount)
  private val cw = new Array[Float](ControlCount)
  private val ch = new Array[Float](ControlCount)
  private val order = new Array[Int](ControlCount)
  private var orderN = 0
  // Who each row is: our party's (its members in order), and whoever is near enough to ask
  private val memberRow = new Array[UUID](Parties.MostPlayers)
  private var _members = 0
  private val nearRow = new Array[UUID](ShownNear)
  private var _near = 0
  private var askFrom: UUID = _

  var panelX, panelY, panelW, panelH = 0f
  var headY, askY, membersY, nearY, footY = 0f

  /** Asking the server, through the client. */
  var onAnswer: Boolean => Unit = _ => ()
  var onAsk: UUID => Unit = _ => ()
  var onPutOut: UUID => Unit = _ => ()
  var onLeave: () => Unit = () => ()

  def isOpen: Boolean = _open
  def hover: Int = _hover
  def pressed: Int = _pressed
  def focus: Int = _focus
  def focusVisible: Boolean = _focusVisible
  def members: Int = _members
  def near: Int = _near
  def memberOnRow(row: Int): UUID = memberRow(row)
  def nearOnRow(row: Int): UUID = nearRow(row)

  def open(): Unit = if (!_open) {
    _open = true
    _hover = NoControl; _pressed = NoControl; _focus = NoControl; _focusVisible = false
    laidOut = false
  }

  def close(): Unit = {
    _open = false
    _pressed = NoControl
    laidOut = false
  }

  def toggle(): Unit = if (_open) close() else open()

  def x(id: Int): Float = cx(id)
  def y(id: Int): Float = cy(id)
  def w(id: Int): Float = cw(id)
  def h(id: Int): Float = ch(id)
  /** Is the control laid out (shown) this frame? */
  def has(id: Int): Boolean = id >= 0 && id < ControlCount && cw(id) > 0f

  private def place(id: Int, px: Float, py: Float, pw: Float, ph: Float): Unit = {
    cx(id) = px; cy(id) = py; cw(id) = pw; ch(id) = ph
    order(orderN) = id
    orderN += 1
  }

  /** The card's width in a window `screenW` wide. */
  def widthIn(screenW: Float): Float = Math.max(Narrowest, Math.min(Width, Math.min(screenW * 0.38f, screenW - 32f)))

  /**
   * Lay the card out for our party `party` (us among it, `self`), the ask standing for us (or null), and whoever is near
   * enough to ask (`near`'s first `nearN`), in a window of `screenW` by `screenH` with `bottomClear` kept clear at its
   * foot (the tray), against the window's right side as the talk is. Arithmetic only.
   */
  def layout(party: Parties.Shown, ask: Fellows.Ask, near: Array[Player], nearN: Int, self: UUID,
             screenW: Float, screenH: Float, bottomClear: Float): Unit = {
    var i = 0
    while (i < ControlCount) { cw(i) = 0f; ch(i) = 0f; i += 1 }
    orderN = 0
    panelW = widthIn(screenW)
    val contentW = panelW - Pad * 2
    val leads = party.isEmpty || (self != null && self.equals(party.leader))
    val room = party.size < Parties.MostPlayers
    var yy = Pad
    headY = yy
    yy += HeadH
    // An ask standing for us: who, then Join and Not now
    askY = yy
    askFrom = if (ask != null) ask.from else null
    if (ask != null) {
      yy += LineH
      val bw = (contentW - Gap) / 2f
      place(Join, Pad, yy, bw, ButtonH)
      place(Decline, Pad + bw + Gap, yy, bw, ButtonH)
      yy += ButtonH + 12f
    }
    // Our party, a row each
    membersY = yy
    _members = Math.min(party.size, Parties.MostPlayers)
    i = 0
    while (i < _members) {
      val id = party.members(i).id
      memberRow(i) = id
      if (leads && self != null && !id.equals(self))
        place(PutOutBase + i, Pad + contentW - RowButtonW, yy + (RowH - RowButtonH) / 2f, RowButtonW, RowButtonH)
      yy += RowH
      i += 1
    }
    while (i < Parties.MostPlayers) { memberRow(i) = null; i += 1 }
    if (_members > 0) yy += 10f
    // Whoever is near enough to ask, while we may ask anyone
    nearY = yy
    yy += LineH
    _near = if (leads && room) Math.min(nearN, ShownNear) else 0
    i = 0
    while (i < _near) {
      nearRow(i) = near(i).getId
      place(AskBase + i, Pad + contentW - RowButtonW, yy + (RowH - RowButtonH) / 2f, RowButtonW, RowButtonH)
      yy += RowH
      i += 1
    }
    while (i < ShownNear) { nearRow(i) = null; i += 1 }
    if (_near == 0) yy += LineH
    yy += 12f
    // Leave party and Close
    footY = yy
    if (!party.isEmpty) place(Leave, Pad, yy, LeaveW, ButtonH)
    place(Close, Pad + contentW - CloseW, yy, CloseW, ButtonH)
    yy += ButtonH + Pad
    panelH = yy
    panelX = Math.max(16f, Math.round(screenW - panelW - SideGap)).toFloat
    panelY = Math.max(16f, Math.round(Math.min((screenH - panelH) / 2, screenH - bottomClear - panelH))).toFloat
    i = 0
    while (i < ControlCount) {
      if (cw(i) > 0f) { cx(i) += panelX; cy(i) += panelY }
      i += 1
    }
    headY += panelY; askY += panelY; membersY += panelY; nearY += panelY; footY += panelY
    if (_focus != NoControl && !has(_focus)) _focus = NoControl
    laidOut = true
  }

  // ── The mouse ──────────────────────────────────────────────────────────

  def controlAt(px: Float, py: Float): Int = {
    if (!laidOut) return NoControl
    var i = 0
    while (i < orderN) {
      val id = order(i)
      if (px >= cx(id) && px < cx(id) + cw(id) && py >= cy(id) && py < cy(id) + ch(id)) return id
      i += 1
    }
    NoControl
  }

  def overPanel(px: Float, py: Float): Boolean =
    laidOut && px >= panelX && px < panelX + panelW && py >= panelY && py < panelY + panelH

  def pointerMoved(px: Float, py: Float): Unit = _hover = controlAt(px, py)

  def pointerPressed(px: Float, py: Float): Unit = {
    _focusVisible = false
    if (!laidOut) return
    if (!overPanel(px, py)) { close(); return }
    _pressed = controlAt(px, py)
  }

  def pointerReleased(px: Float, py: Float): Unit = {
    val over = controlAt(px, py)
    val was = _pressed
    _pressed = NoControl
    if (was != NoControl && over == was) activate(was)
  }

  // ── The keyboard ───────────────────────────────────────────────────────

  /** The arrows: the next control laid out (down or right), or the one before. */
  def navigate(step: Int): Unit = {
    if (!_open || orderN == 0) return
    _focusVisible = true
    var at = -1
    var i = 0
    while (i < orderN) { if (order(i) == _focus) at = i; i += 1 }
    if (at < 0) at = if (step > 0) -1 else orderN
    _focus = order(Math.max(0, Math.min(orderN - 1, at + step)))
  }

  /** Enter or Space: the control the keyboard is on, or nothing. */
  def activateFocused(): Unit = if (_open && _focusVisible && has(_focus)) activate(_focus)

  // ── What each control does ─────────────────────────────────────────────

  def activate(id: Int): Unit = {
    if (!has(id)) return
    if (id == Close) close()
    else if (id == Join) { if (askFrom != null) onAnswer(true) }
    else if (id == Decline) { if (askFrom != null) onAnswer(false) }
    else if (id == Leave) { onLeave(); close() }
    else if (id >= AskBase && id < AskBase + _near) { val who = nearRow(id - AskBase); if (who != null) onAsk(who) }
    else if (id >= PutOutBase && id < PutOutBase + _members) { val who = memberRow(id - PutOutBase); if (who != null) onPutOut(who) }
  }
}

object PartyPanel {
  final val NoControl = -1
  final val Close = 0
  final val Join = 1
  final val Decline = 2
  final val Leave = 3
  /** How many of those near enough to ask the card shows at once (the nearest). */
  final val ShownNear = 4
  final val AskBase = 4                     // + a row of those near enough to ask
  final val PutOutBase: Int = AskBase + ShownNear // + a row of our party
  final val ControlCount: Int = PutOutBase + Parties.MostPlayers

  final val Width = 460f
  final val Narrowest = 360f
  final val SideGap = 24f
  final val Pad = 22f
  final val HeadH = 40f
  final val LineH = 24f
  final val Gap = 10f
  final val ButtonH = 40f
  final val CloseW = 140f
  final val LeaveW = 170f
  final val RowH = 40f
  final val RowButtonW = 96f
  final val RowButtonH = 28f
  final val Bust = 30f
}
