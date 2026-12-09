package com.gridgame.client.render

import com.gridgame.common.model.{Drink, ItemType, Npc, NpcDef, Pet, PetDef, QuestDef, QuestLog, QuestState, Shop, Tavern}

import java.util.UUID

/**
 * The cards the MMO's people and quests bring up over the HUD (drawn by hud/QuestPanelPainter; design/mmo.md,
 * *Quests*, *Shops*), one at a time:
 *
 *  - **the talk**, with one of the world's people we stand by (F): who they are, their quest, what
 *    they say of it by where we are with it ([[stage]]: offered, under way, every kill made, handed
 *    in before), how many kills it has (an escort: where home is), and the one thing to do about it
 *    (take it, hand it in), or just a way to close it. **And a traveller's thanks as they come home**
 *    (an escort done: design/mmo.md, *Escorts*), with nobody to stand by ([[openArrival]]);
 *  - **the quest log** (L): every quest we hold or have handed in, each with its giver and its
 *    kills, and a way to give up one we hold, which takes two presses within three seconds as
 *    leaving a match does. More than the window has room for scroll: the mouse's wheel over the
 *    card ([[scroll]]), or the keyboard's or the pad's way down the rows, which brings each row it
 *    stops on into view;
 *  - **a shop's goods**, from its keeper we stand by (F, as a talk: [[openTalk]] opens it for a keeper):
 *    who they are and what they say, a row for each item a shop sells with what it does, its price and a
 *    Buy button, and our purse and how many items we carry under them. It stays up as we buy, one item a
 *    press, until it is closed or we walk off; and **Pets** at its head, which turns it to
 *  - **a shop's pets** (design/mmo.md, *Pets*: [[openPets]]): the keeper's, the pet their shop sells with what it
 *    is, its price and Adopt, and our three places, each pet in one with Let go (a second press within three seconds,
 *    as giving a quest up), an empty one said so; our purse, Goods back to the shop's card, and Close;
 *  - **a tavern's bar**, from its barkeep we stand by (F, the same: [[openTavern]]): the shop's card with a
 *    row for each drink the tavern pours (a beer) and a Drink button, and at its foot our purse and how drunk
 *    we are. It stays up as we drink, one a press, as the shop's does;
 *  - **a hire** (design/mmo.md, *Hirelings*), with one of a town's people we stand by (F, with nobody of the
 *    zone's people and no chest in reach: [[openHire]]): who they are, what a hire is (an hour of them
 *    walking with us and fighting beside us) and what it costs, and Hire or Not now; or, with our own hireling,
 *    how long the hire has left, and Close or Dismiss, which takes a second press within three seconds as
 *    giving a quest up does.
 *
 * Unlike the menu Esc brings up, a card here doesn't take the game away: the world goes on, any key
 * of the game closes it and does what it does (walking away closes it by itself), and only the mouse
 * is the card's while it is up, a click off it closing it and firing nothing. Its own keys: Esc
 * closes; F or Enter presses its main button; the arrows move between its buttons, or the log's rows.
 *
 * What it asks of the server it asks through [[onAccept]], [[onTurnIn]], [[onAbandon]], [[onBuy]] and
 * [[onDrink]] (the client's `acceptQuest`, `buyItem`, `orderDrink` and the rest): nothing changes here until
 * the server's word changes the log, the purse or the inventory it reads. Everything is in the window's units, laid out
 * for the window it was last drawn in. Only the render thread touches it; no GL.
 */
final class QuestPanel(log: QuestLog, clock: () => Long = () => System.currentTimeMillis()) {
  import QuestPanel._

  private var _mode = Closed
  // The talk is a traveller's thanks as they came home, with nobody to stand by, and until when it is up;
  // and whoever we stood by as it came up (the first frame's), so it is walking up to someone else that
  // puts it away
  private var _arrival = false
  private var arrivalUntil = 0L
  private var arrivalBy: Npc = _
  private var arrivalByKnown = false
  private var _npc: Npc = _
  private var _who: NpcDef = _
  private var _quest: QuestDef = _
  private var _hover = NoControl
  private var _pressed = NoControl
  private var _focus = Primary
  private var _focusVisible = false
  private var abandonArmed = -1
  private var abandonArmedUntil = 0L
  // The log's first row shown, of every row it has (`_total`): it scrolls when there are more than fit
  private var _first = 0
  private var _total = 0
  // A hire's: whom it is with (one of a town's people, or our own hireling, by the id they go by here), the look
  // they wear, whether they are ours, and until when Dismiss waits for its second press
  private var _hireOf: UUID = _
  private var _hireLook = -1
  private var _ownHire = false
  private var dismissArmedUntil = 0L
  // The pets' card: which place's Let go waits for its second press, and until when; our pets as it was laid out for
  private var letGoArmed = -1
  private var letGoArmedUntil = 0L
  private val petsShown = new Array[Byte](Pet.MostAtOnce)

  /** Taking a quest, handing one in, giving one up, buying at a shop, a drink at a tavern: the client's
    * requests of the server. */
  var onAccept: QuestDef => Unit = _ => ()
  var onTurnIn: QuestDef => Unit = _ => ()
  var onAbandon: QuestDef => Unit = _ => ()
  var onBuy: ItemType => Unit = _ => ()
  var onDrink: Drink => Unit = _ => ()
  /** Hiring one of a town's people (by the id they go by here), and letting our hireling go. */
  var onHire: UUID => Unit = _ => ()
  var onDismiss: UUID => Unit = _ => ()
  /** Adopting the pet a shop sells, and letting the pet in a place of ours go (design/mmo.md, *Pets*). */
  var onAdopt: PetDef => Unit = _ => ()
  var onLetGo: Int => Unit = _ => ()

  def mode: Int = _mode
  def isOpen: Boolean = _mode != Closed
  def isTalk: Boolean = _mode == Talk
  def isLog: Boolean = _mode == Log
  def isShop: Boolean = _mode == ShopCard
  def isTavern: Boolean = _mode == TavernCard
  def isHire: Boolean = _mode == HireCard
  def isPets: Boolean = _mode == PetCard
  /** The pet the shop whose pets are up sells (null for none: Pet.soldBy). */
  def petForSale: PetDef = if (_mode == PetCard) Pet.soldBy(_who) else null
  /** The hire's: whom it is with, the look they wear, and whether they are ours already. */
  def hireOf: UUID = _hireOf
  def hireLook: Int = _hireLook
  def ownHire: Boolean = _ownHire
  /** Where whoever we are talking to stands, who they are, and their quest (the talk's). */
  def npc: Npc = _npc
  def who: NpcDef = _who
  def quest: QuestDef = _quest
  def hover: Int = _hover
  def pressed: Int = _pressed
  def focus: Int = _focus
  /** Whether to show where the keyboard is: only once it has been used, never for the mouse. */
  def focusVisible: Boolean = _focusVisible

  /** Where we are with the quest of whoever we are talking to. */
  def stage: Int =
    if (_quest == null) Thanks
    else log.state(_quest.id) match {
      case QuestState.Done => Thanks
      case QuestState.Active => if (log.isReady(_quest)) Ready else Underway
      case _ => Offer
    }

  /** Is the talk a traveller's thanks as they came home (`openArrival`), with nobody to stand by? */
  def isArrival: Boolean = _mode == Talk && _arrival

  /** Talk to `npc`: whether there was anything to talk about (someone the game knows, with a quest, or a
    * shop's keeper, whose talk is their shop's goods: [[openShop]]; or a tavern's barkeep, whose talk is their
    * drinks: [[openTavern]]). */
  def openTalk(npc: Npc): Boolean = {
    val who = if (npc == null) null else npc.who
    if (who != null && who.keepsShop) return openShop(npc)
    if (who != null && who.keepsTavern) return openTavern(npc)
    val quests = QuestDef.givenBy(who)
    if (quests.isEmpty) return false
    reset()
    _npc = npc
    _who = who
    // The first of theirs we haven't handed in, or their last
    _quest = quests.find(q => !log.isDone(q.id)).getOrElse(quests.last)
    _mode = Talk
    true
  }

  /** A traveller is home (the escort `q`, done: design/mmo.md, *Escorts*): their thanks, said as they
    * arrive. Nobody stands by us to keep it up: it is up until it is closed, we walk up to someone (else
    * than whoever we stood by as it came up), or ArrivalMs is over. */
  def openArrival(q: QuestDef): Unit = {
    if (q == null || !q.isEscort) return
    reset()
    _who = q.giver
    _quest = q
    _mode = Talk
    _arrival = true
    arrivalUntil = clock() + ArrivalMs
  }

  def openLog(): Unit = {
    reset()
    _mode = Log
    _focus = NoControl
    _first = 0
  }

  /** The goods of the shop `npc` keeps (design/mmo.md, *Shops*): whether they keep one. Nothing is on the
    * keyboard until it is used, as in the log: F again, or Enter, closes it; the arrows go down its rows. */
  def openShop(npc: Npc): Boolean = {
    val who = if (npc == null) null else npc.who
    if (who == null || !who.keepsShop) return false
    reset()
    _npc = npc
    _who = who
    _mode = ShopCard
    _focus = NoControl
    true
  }

  /** The pets of the shop `npc` keeps (design/mmo.md, *Pets*), from its card's Pets: whether they keep one. As the shop's
    * card: nothing on the keyboard until it is used. */
  def openPets(npc: Npc): Boolean = {
    val who = if (npc == null) null else npc.who
    if (who == null || !who.keepsShop) return false
    reset()
    _npc = npc
    _who = who
    _mode = PetCard
    _focus = NoControl
    true
  }

  /** The drinks of the tavern `npc` keeps the bar of (design/mmo.md, *Taverns*): whether they keep one. As a
    * shop's card: nothing on the keyboard until it is used, F again or Enter closes it, the arrows go down it. */
  def openTavern(npc: Npc): Boolean = {
    val who = if (npc == null) null else npc.who
    if (who == null || !who.keepsTavern) return false
    reset()
    _npc = npc
    _who = who
    _mode = TavernCard
    _focus = NoControl
    true
  }

  /** A hire, with `who` (one of a town's people, or our own hireling: `own`), who wears `look` (design/mmo.md,
    * *Hirelings*): whether there was anyone to talk to. Their offer, Hire or Not now; ours, Close or Dismiss. */
  def openHire(who: UUID, look: Int, own: Boolean): Boolean = {
    if (who == null || look < 0) return false
    reset()
    _hireOf = who
    _hireLook = look
    _ownHire = own
    _mode = HireCard
    true
  }

  def toggleLog(): Unit = if (_mode == Log) close() else openLog()

  def close(): Unit = {
    _mode = Closed
    reset()
  }

  /** Each frame, before it is drawn: the talk is put away once we no longer stand by whoever it is
    * with (`inReach`: we walked off, died, went through a gate; a hire's, `hireStillInReach`, whether whoever it
    * is up for is still within a talk of us, alive, whoever else has come nearer: GameClient.inHireReach), and
    * either card once there is no world to have quests in. */
  def frame(inReach: Npc, inWorld: Boolean, hireStillInReach: Boolean = false): Unit = {
    if (_mode == Closed) return
    if (!inWorld) close()
    else if (_mode == HireCard) { if (!hireStillInReach) close() }
    else if (_mode == Talk && _arrival) {
      if (!arrivalByKnown) { arrivalBy = inReach; arrivalByKnown = true }
      if ((inReach != null && inReach != arrivalBy) || clock() >= arrivalUntil) close()
    }
    else if ((_mode == Talk || _mode == ShopCard || _mode == TavernCard || _mode == PetCard) && (inReach == null || inReach != _npc)) close()
  }

  private def reset(): Unit = {
    _npc = null; _who = null; _quest = null
    _arrival = false; arrivalUntil = 0L; arrivalBy = null; arrivalByKnown = false
    _hover = NoControl; _pressed = NoControl
    _focus = Primary; _focusVisible = false
    abandonArmed = -1; abandonArmedUntil = 0L
    _hireOf = null; _hireLook = -1; _ownHire = false; dismissArmedUntil = 0L
    letGoArmed = -1; letGoArmedUntil = 0L
    laidOut = false
  }

  // ── The layout ─────────────────────────────────────────────────────────

  private val cx = new Array[Float](ControlCount)
  private val cy = new Array[Float](ControlCount)
  private val cw = new Array[Float](ControlCount)
  private val ch = new Array[Float](ControlCount)
  private var laidOut = false

  var panelX = 0f; var panelY = 0f; var panelW = 0f; var panelH = 0f
  /** The shop: where its keeper's words begin, where its rows of goods begin, and where its foot (our
    * purse, what we carry, Close) is. */
  var goodsY = 0f; var footY = 0f
  /** How tall each of a shop's rows is as last laid out: `GoodsRowH`, or less where the window hasn't room for
    * every good at that (eight in a window 720 tall), but never under `MinGoodsRowH`. */
  var goodsRowH: Float = GoodsRowH
  /** The talk: where its head (the portrait, the name), the line under it, the quest's title, its
    * body's first line, and the well with its kills go. */
  var headY = 0f; var ruleY = 0f; var titleY = 0f; var bodyY = 0f; var objectiveY = 0f
  /** The log: every row it has, which quest each is (those shown are `_first` on), and where the
    * first shown starts. */
  private val rowQuestOf = new Array[Int](QuestDef.Count)
  private var _rows = 0
  private var _hidden = 0
  var rowsY = 0f

  def x(id: Int): Float = cx(id)
  def y(id: Int): Float = cy(id)
  def w(id: Int): Float = cw(id)
  def h(id: Int): Float = ch(id)
  /** How many rows the log shows, the quest each is of (from the top of what is shown), and how many
    * it has no room for: those scrolled past above, and those below. */
  def rows: Int = _rows
  def rowQuest(i: Int): QuestDef = QuestDef.get(rowQuestOf(_first + i))
  def hiddenRows: Int = _hidden
  def rowsAbove: Int = _first
  def rowsBelow: Int = _total - _first - _rows

  private def place(id: Int, px: Float, py: Float, pw: Float, ph: Float): Unit = {
    cx(id) = px; cy(id) = py; cw(id) = pw; ch(id) = ph
  }

  private def clearControls(): Unit = { var i = 0; while (i < ControlCount) { cw(i) = 0f; ch(i) = 0f; i += 1 } }

  /** Does the talk have a second button (the offer's "Not now", a finished quest's "Later"; a hire's "Not now",
    * or with our own hireling "Dismiss")? */
  def hasSecondary: Boolean = (_mode == Talk && { val s = stage; s == Offer || s == Ready }) || _mode == HireCard

  /** Whether a hire's Dismiss has been pressed once and waits for its second press. */
  def dismissArmed: Boolean = _mode == HireCard && _ownHire && clock() < dismissArmedUntil

  /** How wide the talk is in a window `screenW` units across: no more than leaves the middle of the
    * window, where we and whoever we talk to stand, clear of it. */
  def talkWidth(screenW: Float): Float = Math.max(TalkNarrowest, Math.min(TalkWidth, Math.min(screenW * 0.38f, screenW - 32f)))

  /** Lay the talk out for a window `screenW` x `screenH` units, its words taking `bodyLines` lines of
    * `lineH` each: against the window's right side, half way down it, clear of the HUD's tray
    * (`bottomClear` units up from the foot), so that we and whoever we talk to, in the middle of the
    * window, are still seen. Arithmetic only. */
  def layoutTalk(screenW: Float, screenH: Float, bodyLines: Int, lineH: Float, bottomClear: Float): Unit = {
    clearControls()
    panelW = talkWidth(screenW)
    val contentW = panelW - Pad * 2
    var yy = Pad
    headY = yy
    yy += HeadH + 12f
    ruleY = yy
    yy += 16f
    titleY = yy
    yy += TitleH + 8f
    bodyY = yy
    yy += Math.max(1, bodyLines) * lineH + 14f
    objectiveY = yy
    yy += ObjectiveH + 18f
    if (hasSecondary) {
      val buttonW = (contentW - 14f) / 2
      place(Secondary, Pad, yy, buttonW, ButtonH)
      place(Primary, Pad + contentW - buttonW, yy, buttonW, ButtonH)
    } else place(Primary, Pad + contentW - Math.min(contentW, 220f), yy, Math.min(contentW, 220f), ButtonH)
    yy += ButtonH + Pad
    panelH = yy
    // Against the right side, half way down; never over the tray, never off the top
    panelX = Math.max(16f, Math.round(screenW - panelW - SideGap)).toFloat
    panelY = Math.max(16f, Math.round(Math.min((screenH - panelH) / 2, screenH - bottomClear - panelH))).toFloat
    shift()
    headY += panelY; ruleY += panelY; titleY += panelY; bodyY += panelY; objectiveY += panelY
    if (_focus != Primary && !(_focus == Secondary && hasSecondary)) _focus = Primary
    laidOut = true
  }

  /** Lay a shop's card out for a window `screenW` x `screenH` units, its keeper's words taking `bodyLines`
    * lines of `lineH` each: as the talk is, against the window's right side, clear of the tray. A row for
    * each item a shop sells (`Shop.Goods`), its Buy button at its end; Close at its foot. Arithmetic only. */
  def layoutShop(screenW: Float, screenH: Float, bodyLines: Int, lineH: Float, bottomClear: Float): Unit = {
    clearControls()
    panelW = talkWidth(screenW)
    val contentW = panelW - Pad * 2
    var yy = Pad
    headY = yy
    yy += HeadH + 12f
    ruleY = yy
    yy += 14f
    bodyY = yy
    yy += Math.max(1, bodyLines) * lineH + 10f
    goodsY = yy
    // Its pets, at its head's right, beside the keeper's name
    place(Secondary, Pad + contentW - PetsW, Pad + (HeadH - BuyH) / 2f, PetsW, BuyH)
    // As many rows as the shop has goods, as tall as the room between the card's head and its foot allows
    val room = screenH - bottomClear - 16f - yy - (10f + ButtonH + Pad)
    goodsRowH = Math.max(MinGoodsRowH, Math.min(GoodsRowH, Math.floor(room / Shop.Goods.size).toFloat))
    var i = 0
    while (i < Shop.Goods.size) {
      place(BuyBase + i, Pad + contentW - BuyW, yy + (goodsRowH - BuyH) / 2f, BuyW, BuyH)
      yy += goodsRowH
      i += 1
    }
    yy += 10f
    footY = yy
    place(Primary, Pad + contentW - CloseW, yy, CloseW, ButtonH)
    yy += ButtonH + Pad
    panelH = yy
    panelX = Math.max(16f, Math.round(screenW - panelW - SideGap)).toFloat
    panelY = Math.max(16f, Math.round(Math.min((screenH - panelH) / 2, screenH - bottomClear - panelH))).toFloat
    shift()
    headY += panelY; ruleY += panelY; bodyY += panelY; goodsY += panelY; footY += panelY
    if (_focus != NoControl && _focus != Primary && _focus != Secondary && !(_focus >= BuyBase && _focus < BuyBase + Shop.Goods.size))
      _focus = NoControl
    laidOut = true
  }

  /** The item the shop's row `row` sells. */
  def goodsAt(row: Int): ItemType = Shop.Goods(row)

  /** Lay a tavern's card out, as a shop's ([[layoutShop]]) but with a row for each drink it pours
    * (`Tavern.Drinks`), each with its Drink button, and Close at its foot. Arithmetic only. */
  def layoutTavern(screenW: Float, screenH: Float, bodyLines: Int, lineH: Float, bottomClear: Float): Unit = {
    clearControls()
    panelW = talkWidth(screenW)
    val contentW = panelW - Pad * 2
    var yy = Pad
    headY = yy
    yy += HeadH + 12f
    ruleY = yy
    yy += 14f
    bodyY = yy
    yy += Math.max(1, bodyLines) * lineH + 10f
    goodsY = yy
    var i = 0
    while (i < Tavern.Drinks.size) {
      place(BuyBase + i, Pad + contentW - BuyW, yy + (DrinkRowH - BuyH) / 2f, BuyW, BuyH)
      yy += DrinkRowH
      i += 1
    }
    yy += 10f
    footY = yy
    place(Primary, Pad + contentW - CloseW, yy, CloseW, ButtonH)
    yy += ButtonH + Pad
    panelH = yy
    panelX = Math.max(16f, Math.round(screenW - panelW - SideGap)).toFloat
    panelY = Math.max(16f, Math.round(Math.min((screenH - panelH) / 2, screenH - bottomClear - panelH))).toFloat
    shift()
    headY += panelY; ruleY += panelY; bodyY += panelY; goodsY += panelY; footY += panelY
    if (_focus != NoControl && _focus != Primary && !(_focus >= BuyBase && _focus < BuyBase + Tavern.Drinks.size)) _focus = NoControl
    laidOut = true
  }

  /** Lay a shop's pets out (design/mmo.md, *Pets*), as its card is: its head (the keeper's portrait and name), the pet
    * it sells in a row of its own ([[PetHeroH]]: its picture big, its name and price, what it is in `descLines` lines
    * of `lineH`, Adopt), then our places (`ours`, a pet's id a place), a row each with Let go on one with a pet in it;
    * Goods and Close at its foot. Arithmetic only. */
  def layoutPets(screenW: Float, screenH: Float, descLines: Int, lineH: Float, bottomClear: Float, ours: Array[Byte]): Unit = {
    clearControls()
    panelW = talkWidth(screenW)
    val contentW = panelW - Pad * 2
    var yy = Pad
    headY = yy
    yy += HeadH + 12f
    ruleY = yy
    yy += 14f
    goodsY = yy
    val heroH = Math.max(PetHeroH, PetNameH + Math.max(1, descLines) * lineH + 8f)
    place(BuyBase, Pad + contentW - AdoptW, yy + heroH - BuyH - 6f, AdoptW, BuyH)
    yy += heroH + 12f
    bodyY = yy
    yy += PetsHeadH
    var i = 0
    while (i < Pet.MostAtOnce) {
      petsShown(i) = if (ours != null && i < ours.length) ours(i) else 0
      if (petsShown(i) != 0) place(BuyBase + 1 + i, Pad + contentW - LetGoW, yy + (PetRowH - AbandonH) / 2f, LetGoW, AbandonH)
      yy += PetRowH
      i += 1
    }
    yy += 10f
    footY = yy
    place(Primary, Pad + contentW - CloseW, yy, CloseW, ButtonH)
    place(Secondary, Pad + contentW - CloseW - 12f - GoodsW, yy, GoodsW, ButtonH)
    yy += ButtonH + Pad
    panelH = yy
    panelX = Math.max(16f, Math.round(screenW - panelW - SideGap)).toFloat
    panelY = Math.max(16f, Math.round(Math.min((screenH - panelH) / 2, screenH - bottomClear - panelH))).toFloat
    shift()
    headY += panelY; ruleY += panelY; bodyY += panelY; goodsY += panelY; footY += panelY
    if (_focus != NoControl && _focus != Primary && _focus != Secondary && !(_focus >= BuyBase && cw(_focus) > 0f)) _focus = NoControl
    if (letGoArmed >= 0 && (letGoArmed >= Pet.MostAtOnce || petsShown(letGoArmed) == 0)) letGoArmed = -1
    laidOut = true
  }

  /** How tall the pet a shop sells has its row, as last laid out (goodsY to it, and Adopt in its foot). */
  def petHeroH: Float = bodyY - 12f - goodsY

  /** Whether the Let go of our place `place` has been pressed once and waits for its second press. */
  def letGoArmedOn(place: Int): Boolean = _mode == PetCard && letGoArmed == place && clock() < letGoArmedUntil

  /** The drink the tavern's row `row` pours. */
  def drinkAt(row: Int): Drink = Tavern.Drinks(row)

  /** Lay the log out: a row for every quest held (those under way first, then those handed in), as
    * many as the window has room for, from the first scrolled to. */
  def layoutLog(screenW: Float, screenH: Float): Unit = {
    clearControls()
    panelW = Math.min(LogWidth, screenW - 32f)
    val contentW = panelW - Pad * 2
    // Which quests, in what order
    var n = 0
    var pass = 0
    while (pass < 2) {
      var id = 0
      while (id < QuestDef.Count) {
        val s = log.state(id)
        if ((pass == 0 && s == QuestState.Active) || (pass == 1 && s == QuestState.Done)) { rowQuestOf(n) = id; n += 1 }
        id += 1
      }
      pass += 1
    }
    // What the card is besides its rows: its head, the line under it, the count of what didn't fit,
    // its button, its padding; and sixteen units clear of the window above and below
    val fixed = Pad * 2 + HeadH + 28f + (HintH + 6f) + 6f + ButtonH
    val room = Math.max(1, ((screenH - 32f - fixed) / RowH).toInt)
    _rows = Math.min(n, room)
    _hidden = n - _rows
    _total = n
    _first = Math.max(0, Math.min(_first, n - _rows))
    var yy = Pad
    headY = yy
    yy += HeadH + 12f
    ruleY = yy
    yy += 16f
    rowsY = yy
    var i = 0
    while (i < _rows) {
      if (log.state(rowQuestOf(_first + i)) == QuestState.Active)
        place(AbandonBase + i, Pad + contentW - AbandonW, yy + (RowH - 10f - AbandonH) / 2, AbandonW, AbandonH)
      yy += RowH
      i += 1
    }
    if (_rows == 0) yy += EmptyH
    if (_hidden > 0) yy += HintH + 6f
    yy += 6f
    place(Primary, Pad + contentW - 160f, yy, 160f, ButtonH)
    yy += ButtonH + Pad
    panelH = yy
    panelX = Math.round((screenW - panelW) / 2).toFloat
    panelY = Math.max(16f, Math.round((screenH - panelH) / 2).toFloat)
    shift()
    headY += panelY; ruleY += panelY; rowsY += panelY
    if (_focus != Primary && (_focus < AbandonBase || cw(_focus) <= 0f)) _focus = NoControl
    laidOut = true
  }

  // Each control from the card's own corner to the window's
  private def shift(): Unit = {
    var id = 0
    while (id < ControlCount) {
      if (cw(id) > 0f) { cx(id) += panelX; cy(id) += panelY }
      id += 1
    }
  }

  /** The control at (px, py), or NoControl: nothing before the card is first laid out. */
  def controlAt(px: Float, py: Float): Int = {
    if (!laidOut) return NoControl
    var id = 0
    while (id < ControlCount) {
      if (cw(id) > 0f && px >= cx(id) && px < cx(id) + cw(id) && py >= cy(id) && py < cy(id) + ch(id)) return id
      id += 1
    }
    NoControl
  }

  /** Whether (px, py) is over the card at all. */
  def overPanel(px: Float, py: Float): Boolean =
    laidOut && px >= panelX && px < panelX + panelW && py >= panelY && py < panelY + panelH

  // ── The mouse ──────────────────────────────────────────────────────────

  def pointerMoved(px: Float, py: Float): Unit = _hover = controlAt(px, py)

  /** The left button going down at (px, py): the card's if it is over the card, else the card is put
    * away. Either way the click is nothing to the game (the input handlers ask [[isOpen]] first). */
  def pointerPressed(px: Float, py: Float): Unit = {
    _focusVisible = false
    // Not laid out yet (opened this frame): nothing to press, and nothing to close by missing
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

  // ── The keyboard and a controller ──────────────────────────────────────

  /** F, Enter or a pad's A: the main button of the talk (take it, hand it in, close) and of a hire (hire them,
    * or close); in the log, a shop and a tavern, whatever the keyboard is on (a shop's row: buy one; a tavern's:
    * drink one), or close. */
  def activateMain(): Unit = {
    if (_mode == Talk || _mode == HireCard) activate(Primary)
    else if (_mode == Log || _mode == ShopCard || _mode == TavernCard || _mode == PetCard)
      activate(if (_focusVisible && _focus != NoControl) _focus else Primary)
  }

  /** Enter or Space: the button the keyboard is on. */
  def activateFocused(): Unit = {
    if (!isOpen) return
    if (_focusVisible && _focus != NoControl) activate(_focus) else activateMain()
  }

  /** An arrow key or the pad: between the talk's two buttons, or down and up the log's rows that can
    * be given up and its close button. */
  def navigate(dx: Int, dy: Int): Unit = {
    if (!isOpen) return
    _focusVisible = true
    if (_mode == Talk || _mode == HireCard) {
      if (dx != 0 && hasSecondary) _focus = if (dx > 0) Primary else Secondary
      else if (_focus == NoControl) _focus = Primary
    } else if (_mode == ShopCard || _mode == TavernCard || _mode == PetCard) {
      // Down the card's buttons and back up: the stops, top to bottom (a shop's Pets first, its rows' Buy, Close; a
      // tavern's rows' Drink, Close; the pets' Adopt, each Let go there is, Goods, Close)
      val step = if (dy != 0) Integer.signum(dy) else Integer.signum(dx)
      if (step == 0) return
      var n = 0
      if (_mode == ShopCard) { stops(n) = Secondary; n += 1 }
      if (_mode == PetCard) {
        var i = 0
        while (i <= Pet.MostAtOnce) { if (cw(BuyBase + i) > 0f || !laidOut && i == 0) { stops(n) = BuyBase + i; n += 1 }; i += 1 }
        stops(n) = Secondary; n += 1
      } else {
        val rows = if (_mode == ShopCard) Shop.Goods.size else Tavern.Drinks.size
        var i = 0
        while (i < rows) { stops(n) = BuyBase + i; n += 1; i += 1 }
      }
      stops(n) = Primary; n += 1
      var at = -1
      var i = 0
      while (i < n) { if (stops(i) == _focus) at = i; i += 1 }
      // (down from nothing is a shop's first Buy, as it always was: its Pets, over the rows, is up from there)
      val first = if (_mode == ShopCard) 1 else 0
      val next = if (at < 0) (if (step > 0) first else n - 1) else Math.max(0, Math.min(n - 1, at + step))
      _focus = stops(next)
    } else {
      val step = if (dy != 0) Integer.signum(dy) else Integer.signum(dx)
      if (step == 0) return
      // The stops, top to bottom: each row that can be given up, of all the log has (shown or
      // scrolled out of view), then Close
      val n = _total
      var at = if (_focus == Primary) n else if (_focus >= AbandonBase) _first + _focus - AbandonBase else if (step > 0) -1 else n + 1
      do at += step while (at >= 0 && at < n && log.state(rowQuestOf(at)) != QuestState.Active)
      if (at >= n) _focus = Primary
      else if (at >= 0) {
        // into view, the fewest rows scrolled
        if (at < _first) _first = at
        else if (at >= _first + _rows) _first = at - _rows + 1
        _focus = AbandonBase + at - _first
        laidOut = false
      } else if (_focus == NoControl) _focus = Primary
    }
  }

  // The keyboard's stops down a card, as navigate last listed them
  private val stops = new Array[Int](ControlCount)

  /** The mouse's wheel over the log: `rows` further down it (up, if less than none), no further than
    * its first row or its last in view. Nothing for the talk, or for a log whose rows all fit. A row
    * the keyboard was on is let go of, the rows under it having moved. */
  def scroll(rows: Int): Unit = {
    if (_mode != Log || rows == 0) return
    val was = _first
    _first = Math.max(0, Math.min(_first + rows, _total - _rows))
    if (_first != was) {
      if (_focus >= AbandonBase) _focus = NoControl
      laidOut = false
    }
  }

  // ── What each control does ─────────────────────────────────────────────

  /** Whether the row's Abandon has been pressed once and waits for its second press. */
  def abandonArmedOn(row: Int): Boolean =
    row >= 0 && row < _rows && abandonArmed == rowQuestOf(_first + row) && clock() < abandonArmedUntil

  /** Press `id`: what a click on it, or Enter on it, does. */
  def activate(id: Int): Unit = {
    if (id == Primary) {
      if (_mode == Talk && _quest != null) stage match {
        case Offer => onAccept(_quest)
        case Ready => onTurnIn(_quest)
        case _ =>
      }
      // A hire: hire them (ours: close)
      if (_mode == HireCard && !_ownHire && _hireOf != null) onHire(_hireOf)
      close()
    } else if (id == Secondary && _mode == HireCard && _ownHire) {
      // Letting our hireling go: a second press within AbandonConfirmMs, as giving a quest up
      if (dismissArmed) { onDismiss(_hireOf); close() }
      else dismissArmedUntil = clock() + AbandonConfirmMs
    } else if (id == Secondary && _mode == ShopCard) {
      // the shop's pets
      val npc = _npc
      openPets(npc)
      _focusVisible = false
    } else if (id == Secondary && _mode == PetCard) {
      // back to its goods
      val npc = _npc
      openShop(npc)
    } else if (id == Secondary) close()
    else if (_mode == PetCard) {
      if (id == BuyBase) { val pet = petForSale; if (pet != null) onAdopt(pet) }
      else if (id > BuyBase && id <= BuyBase + Pet.MostAtOnce) {
        // Letting one go: a second press within AbandonConfirmMs, as giving a quest up
        val place = id - BuyBase - 1
        if (letGoArmedOn(place)) { letGoArmed = -1; onLetGo(place) }
        else { letGoArmed = place; letGoArmedUntil = clock() + AbandonConfirmMs }
      }
    }
    else if (_mode == ShopCard) {
      // One of the item a row sells, asked of the server; the card stays up for more
      if (id >= BuyBase && id < BuyBase + Shop.Goods.size) onBuy(Shop.Goods(id - BuyBase))
    }
    else if (_mode == TavernCard) {
      // One of the drink a row pours, asked of the barkeep; the card stays up for another
      if (id >= BuyBase && id < BuyBase + Tavern.Drinks.size) onDrink(Tavern.Drinks(id - BuyBase))
    }
    else if (id >= AbandonBase && id < AbandonBase + _rows && _mode == Log) {
      val row = id - AbandonBase
      val q = rowQuestOf(_first + row)
      if (log.state(q) != QuestState.Active) return
      if (abandonArmedOn(row)) {
        abandonArmed = -1
        onAbandon(QuestDef.get(q))
      } else {
        abandonArmed = q
        abandonArmedUntil = clock() + AbandonConfirmMs
      }
    }
  }
}

object QuestPanel {
  // What is up
  final val Closed = 0
  final val Talk = 1
  final val Log = 2
  final val ShopCard = 3
  final val TavernCard = 4
  final val HireCard = 5
  final val PetCard = 6

  // Where we are with the quest of whoever we talk to
  final val Offer = 0
  final val Underway = 1
  final val Ready = 2
  final val Thanks = 3

  /** How long a traveller's thanks stay up as they come home, at the most (`openArrival`). */
  final val ArrivalMs = 12000L

  // The controls, by id
  final val NoControl = -1
  final val Primary = 0
  final val Secondary = 1
  final val AbandonBase = 2     // + the log's row
  final val BuyBase = 2         // + a shop's or a tavern's row: the log's rows' ids, one card being up at a time
  final val ControlCount: Int = AbandonBase + Math.max(QuestDef.Count, Math.max(Shop.Goods.size, Tavern.Drinks.size))

  /** How long a row's Abandon waits for its second press. */
  final val AbandonConfirmMs = 3000L

  // Its measures, in the window's units
  final val TalkWidth = 540f
  final val TalkNarrowest = 380f
  final val SideGap = 24f
  final val LogWidth = 600f
  final val Pad = 24f
  final val HeadH = 56f
  final val TitleH = 26f
  final val ObjectiveH = 48f
  final val ButtonH = 44f
  final val RowH = 70f
  final val AbandonW = 150f
  final val AbandonH = 34f
  final val EmptyH = 56f
  final val HintH = 18f
  // A shop's: a row of goods, its Buy button, and Close at its foot
  final val GoodsRowH = 58f
  final val MinGoodsRowH = 44f
  final val BuyW = 104f
  final val BuyH = 34f
  final val CloseW = 150f
  // A tavern's: a row a drink, taller than a shop's for its mug
  final val DrinkRowH = 66f
  // A shop's pets: its Pets at the card's head; the pet it sells, big, its name's line, Adopt; the head over our places,
  // a row each, Let go; Goods at the foot
  final val PetsW = 112f
  final val PetHeroH = 104f
  final val PetNameH = 30f
  final val AdoptW = 120f
  final val PetsHeadH = 28f
  final val PetRowH = 52f
  final val LetGoW = 120f
  final val GoodsW = 130f
}
