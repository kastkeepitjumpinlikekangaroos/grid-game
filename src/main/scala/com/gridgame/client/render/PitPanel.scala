package com.gridgame.client.render

import com.gridgame.client.game.ArenaShown
import com.gridgame.common.model.Arena

import java.util.UUID

/**
 * The card of a tavern's pit (design/mmo.md, *The tavern's pit*; drawn by hud/PitPainter), brought up by B in a
 * tavern: the challenge as it stands and what can be done about it now, by its phase.
 *
 *  - **Nothing on** (or the last bout's result up): a button for each kind of bout to challenge the room to (1v1,
 *    3v3, a free-for-all).
 *  - **Its seats being taken**: Join (three a side: Join Blue, Join Red) while we have no seat, Leave seat while we
 *    have one, Call it off for its challenger, and Begin for a free-for-all's once three are seated.
 *  - **The book open**: a row for each offer (whose, its odds, on whom, how much it still covers) with Back (ours:
 *    Take off), our stake's chooser (− and +, through `Arena.StakeSteps`), and a row to offer odds of our own: on
 *    which side, at which odds (each chosen with ‹ and ›), the stake our gold behind it, and Offer.
 *  - **The bout fought**: Watch, for anyone not fighting it.
 *
 * Close at its foot. Like the quests' cards it doesn't take the game away: the mouse is its own while it is up, a
 * click off it closing it; its keys are Esc and B (close), the arrows (between its buttons, in the order they are
 * laid), Enter and Space (press the one the keyboard is on). What it asks, it asks through its callbacks (the
 * client's `postChallenge`, `offerOdds` and the rest); nothing here changes until the zone's word changes the pit it
 * reads. Laid out each frame for the pit it is shown (`layout`), in the window's units. Only the render thread
 * touches it; no GL.
 */
final class PitPanel {
  import PitPanel._

  private var _open = false
  private var _hover = NoControl
  private var _pressed = NoControl
  private var _focus = NoControl
  private var _focusVisible = false
  // The choosers: our stake (a step of Arena.StakeSteps), the side and the odds of an offer of ours
  private var _stake = 3
  private var _side = 0
  private var _odds = Arena.Evens
  // What it was laid out for, and where everything is
  private var shown: ArenaShown = ArenaShown.Idle
  private var me: UUID = _
  private var laidOut = false
  private val cx = new Array[Float](ControlCount)
  private val cy = new Array[Float](ControlCount)
  private val cw = new Array[Float](ControlCount)
  private val ch = new Array[Float](ControlCount)
  // The offers each row shows, by row
  private val rowOffer = Array.fill(ShownOffers)(-1)
  private var _rows = 0
  private var _hiddenOffers = 0
  // The controls laid out this frame, in the order the keyboard goes through them
  private val order = new Array[Int](ControlCount)
  private var orderN = 0
  // A gathering's buttons, laid out each frame the card is up: kept here, so laying them out makes nothing
  private val gatherIds = new Array[Int](3)

  var panelX, panelY, panelW, panelH = 0f
  var headY, seatsY, actionsY, offersY, stakeY, layY, bookY, footY = 0f

  /** Asking the server, through the client. */
  var onPost: Int => Unit = _ => ()
  var onJoin: Int => Unit = _ => ()
  var onUnseat: () => Unit = () => ()
  var onCallOff: () => Unit = () => ()
  var onBegin: () => Unit = () => ()
  var onOffer: (Int, Int, Int) => Unit = (_, _, _) => ()
  var onBack: (Int, Int) => Unit = (_, _) => ()
  var onWithdraw: Int => Unit = _ => ()
  var onWatch: () => Unit = () => ()

  def isOpen: Boolean = _open
  def hover: Int = _hover
  def pressed: Int = _pressed
  def focus: Int = _focus
  def focusVisible: Boolean = _focusVisible
  def rows: Int = _rows
  def hiddenOffers: Int = _hiddenOffers
  def offerOnRow(row: Int): Int = rowOffer(row)

  /** Our stake, in gold; the side and the odds an offer of ours is on. */
  def stake: Int = Arena.StakeSteps(_stake)
  def side: Int = _side
  def odds: Int = _odds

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
  def widthIn(screenW: Float): Float = Math.max(Narrowest, Math.min(Width, Math.min(screenW * 0.42f, screenW - 32f)))

  /**
   * Lay the card out for the pit `p` as we (`self`) see it, in a window of `screenW` by `screenH` with `bottomClear`
   * kept clear at its foot (the tray), against the window's right side as the talk is. Arithmetic only. The choosers
   * are kept to what the pit has: a side it has, the stake no more than we could have. **On a short window the book
   * shows fewer offers** (the rest counted, as past six), so the card stands clear of the tray: a full book of three a
   * side is 608 tall with its six rows, and on a window 720 tall stood over the tray's top.
   */
  def layout(p: ArenaShown, self: UUID, screenW: Float, screenH: Float, bottomClear: Float): Unit = {
    lay(p, self, screenW, screenH, bottomClear, ShownOffers)
    val over = panelY + panelH - (screenH - bottomClear)
    if (over > 0.5f && _rows > 1) {
      // Each row taken off is a row's height, less the count of the rest's line where none was hidden
      val need = over + (if (_hiddenOffers == 0) SmallH else 0f)
      lay(p, self, screenW, screenH, bottomClear, Math.max(1, _rows - Math.ceil(need / OfferRowH).toInt))
    }
  }

  private def lay(p: ArenaShown, self: UUID, screenW: Float, screenH: Float, bottomClear: Float, mostRows: Int): Unit = {
    shown = p; me = self
    var i = 0
    while (i < ControlCount) { cw(i) = 0f; ch(i) = 0f; i += 1 }
    orderN = 0
    panelW = widthIn(screenW)
    val contentW = panelW - Pad * 2
    // The side chosen for odds of our own, one of those seated (the lowest when it is none of them)
    if (p.seats.nonEmpty && !p.hasSide(_side)) _side = p.lowestSide
    var yy = Pad
    headY = yy
    yy += HeadH + 10f
    seatsY = yy
    yy += seatsHeight(p) + 12f
    actionsY = yy
    offersY = yy; stakeY = yy; layY = yy
    _rows = 0; _hiddenOffers = 0
    val seated = p.seatOf(self)
    p.phase match {
      case Arena.Idle | Arena.Settled =>
        // A result over the buttons, if there is one; then a button a kind of bout
        if (p.phase == Arena.Settled) yy += LineH
        yy += LineH
        val bw = (contentW - Gap * 2) / 3f
        i = 0
        while (i < 3) { place(KindBase + i, Pad + i * (bw + Gap), yy, bw, ButtonH); i += 1 }
        yy += ButtonH
      case Arena.Gathering =>
        yy += LineH
        var n = 0
        if (seated == null) {
          if (p.kind == Arena.Teams) {
            if (p.freeSeats(0) > 0) { gatherIds(n) = JoinBase; n += 1 }
            if (p.freeSeats(1) > 0) { gatherIds(n) = JoinBase + 1; n += 1 }
          } else if (p.freeSeats(0) > 0) { gatherIds(n) = JoinBase; n += 1 }
        } else {
          gatherIds(n) = Unseat; n += 1
          if (seated.challenger) {
            gatherIds(n) = CallOff; n += 1
            if (p.kind == Arena.Brawl && p.seats.size >= Arena.fewestToBegin(Arena.Brawl)) { gatherIds(n) = Begin; n += 1 }
          }
        }
        if (n > 0) {
          val bw = (contentW - Gap * (n - 1)) / n
          var k = 0
          while (k < n) { place(gatherIds(k), Pad + k * (bw + Gap), yy, bw, ButtonH); k += 1 }
          yy += ButtonH
        }
      case Arena.Betting =>
        yy += LineH
        // The offers, as many rows as there are (or as fit), those with something left to back first
        offersY = yy
        // (counted and taken in a loop, not filtered: the card is laid out every frame it is up)
        val offers = p.offers
        var open = 0
        i = 0
        _rows = 0
        while (i < offers.size) {
          val o = offers(i)
          if (!o.withdrawn && (o.coverable >= Arena.LeastStake || o.layer.equals(self))) {
            if (_rows < mostRows) {
              rowOffer(_rows) = o.id
              place(RowBase + _rows, Pad + contentW - RowButtonW, yy + (OfferRowH - RowButtonH) / 2f, RowButtonW, RowButtonH)
              yy += OfferRowH
              _rows += 1
            }
            open += 1
          }
          i += 1
        }
        _hiddenOffers = open - _rows
        i = _rows
        while (i < ShownOffers) { rowOffer(i) = -1; i += 1 }
        if (_rows == 0) yy += LineH
        if (_hiddenOffers > 0) yy += SmallH
        yy += 8f
        // Our stake: − the amount +
        stakeY = yy
        place(StakeDown, Pad + contentW - ChooserW * 2 - AmountW, yy, ChooserW, ChooserH)
        place(StakeUp, Pad + contentW - ChooserW, yy, ChooserW, ChooserH)
        yy += ChooserH + 8f
        // Odds of our own: ‹ side › ‹ odds › Offer
        layY = yy
        val offerW = 110f
        val pickW = (contentW - offerW - Gap * 2) / 2f
        place(SideDown, Pad, yy, ChooserW, ChooserH)
        place(SideUp, Pad + pickW - ChooserW, yy, ChooserW, ChooserH)
        place(OddsDown, Pad + pickW + Gap, yy, ChooserW, ChooserH)
        place(OddsUp, Pad + pickW * 2 + Gap - ChooserW, yy, ChooserW, ChooserH)
        place(OfferButton, Pad + contentW - offerW, yy, offerW, ChooserH)
        yy += ChooserH
      case Arena.Starting =>
        yy += LineH
      case Arena.Fighting =>
        yy += LineH
        if (seated == null && p.watchable) { place(Watch, Pad, yy, contentW, ButtonH); yy += ButtonH }
      case _ =>
    }
    yy += 12f
    // What we have in its book
    bookY = yy
    yy += LineH + 6f
    footY = yy
    place(Close, Pad + contentW - CloseW, yy, CloseW, ButtonH)
    yy += ButtonH + Pad
    panelH = yy
    panelX = Math.max(16f, Math.round(screenW - panelW - SideGap)).toFloat
    panelY = Math.max(16f, Math.round(Math.min((screenH - panelH) / 2, screenH - bottomClear - panelH))).toFloat
    // Each control from the card's corner to the window's
    i = 0
    while (i < ControlCount) {
      if (cw(i) > 0f) { cx(i) += panelX; cy(i) += panelY }
      i += 1
    }
    headY += panelY; seatsY += panelY; actionsY += panelY; offersY += panelY; stakeY += panelY; layY += panelY
    bookY += panelY; footY += panelY
    if (_focus != NoControl && !has(_focus)) _focus = NoControl
    laidOut = true
  }

  /** How tall the seats' part of the card is: a duel's one line, three a side's and a free-for-all's three. */
  def seatsHeight(p: ArenaShown): Float = if (p.isIdle) 0f else if (p.kind == Arena.Duel) LineH else LineH * 3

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
    val at = order.indexOf(_focus) match { case -1 => if (step > 0) -1 else orderN; case n => n }
    val next = Math.max(0, Math.min(orderN - 1, at + step))
    _focus = order(next)
  }

  /** Enter or Space: the control the keyboard is on, or nothing. */
  def activateFocused(): Unit = if (_open && _focusVisible && has(_focus)) activate(_focus)

  // ── What each control does ─────────────────────────────────────────────

  def activate(id: Int): Unit = {
    if (!has(id)) return
    val p = shown
    if (id == Close) close()
    else if (id >= KindBase && id < KindBase + 3) onPost(id - KindBase)
    else if (id >= JoinBase && id < JoinBase + 2) onJoin(id - JoinBase)
    else if (id == Unseat) onUnseat()
    else if (id == CallOff) onCallOff()
    else if (id == Begin) onBegin()
    else if (id == StakeDown) _stake = Math.max(0, _stake - 1)
    else if (id == StakeUp) _stake = Math.min(Arena.StakeSteps.size - 1, _stake + 1)
    else if (id == SideDown || id == SideUp) {
      val sides = p.sides
      if (sides.nonEmpty) {
        val at = Math.max(0, sides.indexOf(_side))
        _side = sides(Math.floorMod(at + (if (id == SideUp) 1 else -1), sides.size))
      }
    }
    else if (id == OddsDown) _odds = Math.max(0, _odds - 1)
    else if (id == OddsUp) _odds = Math.min(Arena.Ladder.size - 1, _odds + 1)
    else if (id == OfferButton) onOffer(_side, _odds, stake)
    else if (id == Watch) { onWatch(); close() }
    else if (id >= RowBase && id < RowBase + _rows) {
      val o = p.offerOf(rowOffer(id - RowBase))
      if (o != null) {
        if (o.layer.equals(me)) onWithdraw(o.id)
        // Backed with our stake, or with what the offer still covers if that is less
        else onBack(o.id, Math.min(stake, o.coverable))
      }
    }
  }
}

object PitPanel {
  final val NoControl = -1
  final val Close = 0
  final val KindBase = 1      // + Arena.Duel, Teams, Brawl
  final val JoinBase = 4      // + a side
  final val Unseat = 6
  final val CallOff = 7
  final val Begin = 8
  final val StakeDown = 9
  final val StakeUp = 10
  final val SideDown = 11
  final val SideUp = 12
  final val OddsDown = 13
  final val OddsUp = 14
  final val OfferButton = 15
  final val Watch = 16
  final val RowBase = 17      // + an offer's row
  /** How many offers the card shows at once (the rest counted under them). */
  final val ShownOffers = 6
  final val ControlCount: Int = RowBase + ShownOffers

  final val Width = 560f
  final val Narrowest = 420f
  final val SideGap = 24f
  final val Pad = 22f
  final val HeadH = 50f
  final val LineH = 24f
  final val SmallH = 18f
  final val Gap = 10f
  final val ButtonH = 40f
  final val CloseW = 140f
  final val OfferRowH = 36f
  final val RowButtonW = 96f
  final val RowButtonH = 28f
  final val ChooserW = 30f
  final val ChooserH = 32f
  final val AmountW = 92f
}
