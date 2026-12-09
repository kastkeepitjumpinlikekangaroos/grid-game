package com.gridgame.client.render
package hud

import com.gridgame.client.gl.GLFontRenderer
import com.gridgame.client.i18n.{I18n, Messages}
import com.gridgame.common.{Constants, WorldRegistry}
import com.gridgame.common.model.{CharacterDef, Escort, Hireling, NpcDef, Pet, PetDef, QuestDef, QuestState, Shop, Tavern}

/**
 * The quests' cards and a shop's (QuestPanel, which lays them out and says what each button does; design/mmo.md,
 * *Quests*, *Shops*), drawn over the HUD in the window's units, in the menus' dark glass:
 *
 *  - **the talk** is against the window's right side, clear of us and whoever we talk to in the
 *    middle of it: their portrait and name, their quest's
 *    name with the gold it pays beside it (a coin and the sum: design/mmo.md, *Gold*), what they say
 *    of it, a well with what is to be killed and how many of how many (an escort's: whom to take home,
 *    and where, and how many gates away, or that they wait for us: *Escorts*), and its buttons, the
 *    main one gold with the key that presses it;
 *  - **the quest log** is in the middle of the window over a light shade: a row for each quest held
 *    (its name, its giver, their zone and what it pays, its kills or "Return to..." or "Completed") and, for one
 *    under way, the button that gives it up, red and asking for its second press;
 *  - **a shop's goods** stand where the talk does: the keeper's portrait, name and words, a row for each
 *    item a shop sells (its picture in a well, its name and its price beside a coin, what it does under them, and Buy,
 *    gold while we have the gold and the room, dimmed while we haven't, the price in berry when it is the gold
 *    we lack), and at its foot our purse and how many items we carry (gold when it is all we may, as the tray's count is);
 *    and Pets at its head, beside the keeper's name;
 *  - **a shop's pets** stand there too (design/mmo.md, *Pets*): the keeper's portrait and name, the pet their shop sells
 *    big in a well, breathing and blinking (happy as it is adopted), its name and price beside a coin, what it is, and
 *    Adopt (gold while we have the gold and a place); then YOUR PETS and how many of the three, that each town's shop
 *    has its own, and a row a place, its pet's face and name and Let go (red, asking for its second press), or an
 *    empty place said so; at its foot our purse, Goods and Close;
 *  - **a tavern's bar** stands there too, the shop's card with the barkeep's portrait, name and words, a row
 *    for each drink it pours (its mug in a well, its name and its price beside a coin, what it is under them,
 *    and Drink, gold while we have the gold and haven't had enough), and at its foot our purse and how drunk
 *    we are (sober, tipsy, drunk or smashed in the beer's amber, and a pip for each drink in us of the most a
 *    barkeep pours: design/mmo.md, *Taverns*);
 *  - **a hire** stands there too, the talk's card (design/mmo.md, *Hirelings*): one of a town's people's
 *    portrait and look, what a hire is and what it costs (a coin and the sum at the end of its title's line), a
 *    well saying whom, for how long, and why not if it can't be had (berry), and Hire (gold while it can be
 *    had) and Not now; with our own hireling, how long the hire has left over a bar of their health, and Close
 *    and Dismiss (red, asking for its second press).
 *
 * Where the keyboard is, once it has been used, is ringed in sky blue, as in the menu Esc brings up.
 * Its words are made when what it shows changes, and a giver's sentences broken into lines once
 * (TextLines).
 */
private[render] final class QuestPanelPainter(ctx: RenderContext, panel: QuestPanel) {
  import ctx._
  import HudStyle._
  import QuestPanel._

  private val style = new HudStyle(ctx)
  private val lines = new TextLines
  private val LineH = 23f
  private val RewardCoin = 20f
  // A shop's rows: the well an item's picture sits in, and the coin before its price
  private val GoodsIcon = 44f
  private val PriceCoin = 18f
  // A tavern's: the well a drink's mug sits in, and the pips that count the drinks in us
  private val DrinkIcon = 52f
  private val PipR = 5f
  // The beer's amber, what being drunk is said in
  private val AmberR = 1f; private val AmberG = 0.70f; private val AmberB = 0.20f

  private val OnGoldR = 0.10f; private val OnGoldG = 0.07f; private val OnGoldB = 0.02f

  // The words every card has, made once
  private var wordsMade = false
  private var sClose, sAccept, sNotNow, sComplete, sLater, sSlay, sCompleted, sAbandon, sAbandonAgain, sLog, sEmpty: String = _
  private var sEscort, sWithYou: String = _
  private var sBuy: String = _
  private var sDrink: String = _
  // A shop's pets': the card's words, made once; the pet it was made for and its words; our pets' names, for the
  // pets they were made for; how many we have, for the number it was made for
  private var sPets, sAdopt, sLetGo, sLetGoAgain, sGoods, sEmptyPlace, sEachTown, sPetPrice: String = _
  private var petFor: PetDef = _
  private var sPetName, sPetDesc = ""
  private val ourNames = new Array[String](Pet.MostAtOnce)
  private val ourNamesFor = new Array[Byte](Pet.MostAtOnce)
  private var petsCountFor = -1; private var sYourPets = ""
  // A hire's: the card's words, made once; whose look and whether ours they were made for; how long is left,
  // made again as the second changes; and why a hire can't be had, as last made
  private var sHireTitle, sHireBody, sHireRole, sHireButton, sWithYouTitle, sOwnBody, sOwnRole, sDismiss, sDismissAgain,
    sHireEyebrow, sHiredEyebrow, sHireTerm, sHirePrice: String = _
  private var hireLookFor = -2; private var hireOwnFor = false
  private var sHireName = ""; private var sHireTarget = ""
  private var hireSecondFor = -1L; private var sHireLeft = ""
  private var hireWhyFor = -1; private var sHireWhy = ""
  // A tavern's: each row's drink's name, what it is and its price, made once; the barkeep's words, for the
  // barkeep they were made for; our purse and how drunk we are, for the numbers they were made for
  private val drinkNames = new Array[String](Tavern.Drinks.size)
  private val drinkDescs = new Array[String](Tavern.Drinks.size)
  private val drinkPrices = new Array[String](Tavern.Drinks.size)
  private var tavernFor: NpcDef = _
  private var sBarkeepName, sBarkeepRole, sBarkeepWords = ""
  private var tavernPurseFor = -1; private var sTavernPurse = ""
  private var drunkFor = -1; private var sDrunk = ""
  // A shop's: each row's item's name, what it does and its price, made once; the keeper's words, for the
  // keeper they were made for; our purse and what we carry, for the numbers they were made for
  private val goodsNames = new Array[String](Shop.Goods.size)
  private val goodsDescs = new Array[String](Shop.Goods.size)
  private val goodsPrices = new Array[String](Shop.Goods.size)
  private var shopFor: NpcDef = _
  private var sKeeperName, sKeeperRole, sGreeting = ""
  private var shopPurseFor = -1; private var sShopPurse = ""
  private var shopCarryFor = -1; private var sShopCarry = ""
  // The talk's, for the quest and stage they were made for
  private var talkFor: QuestDef = _
  private var talkStage = -1
  private var sName, sRole, sTitle, sBody, sTarget, sPrimary, sSecondary, sReward = ""
  private var sCount = ""; private var countFor = -1
  // The log's rows' words, by quest
  private val titles = new Array[String](QuestDef.Count)
  private val givers = new Array[String](QuestDef.Count)
  private val returns = new Array[String](QuestDef.Count)
  private val counts = new Array[String](QuestDef.Count)
  // An escort's row: where its traveller is taken
  private val homes = new Array[String](QuestDef.Count)
  private val countOf = Array.fill(QuestDef.Count)(-1)
  private var sMore = ""; private var moreFor = -1
  private val measureBody: String => Float = s => fontBody.measureWidth(s)

  private def makeWords(): Unit = {
    if (wordsMade) return
    sClose = Messages.t("Close")
    sAccept = Messages.t("Accept")
    sNotNow = Messages.t("Not now")
    sComplete = Messages.t("Complete quest")
    sLater = Messages.t("Later")
    sSlay = Messages.t("SLAY")
    sCompleted = Messages.t("Completed")
    sAbandon = Messages.t("Abandon")
    sAbandonAgain = Messages.t("Press again")
    sLog = Messages.t("Quest log")
    sEmpty = Messages.t("No quests yet. Look for someone with a ! over their head.")
    sEscort = Messages.t("ESCORT")
    sWithYou = Messages.t("With you")
    sBuy = Messages.t("Buy")
    sDrink = Messages.t("Drink")
    sHireTitle = Messages.t("Hire for an hour")
    sHireBody = Messages.t("I’ll walk with you for an hour and fight beside you: the mobs that come for you, and " +
      "anyone who does you harm or whom you strike. Paid now; if I fall, the hire is over.")
    sHireRole = Messages.t("One of the town’s people")
    sHireButton = Messages.t("Hire")
    sWithYouTitle = Messages.t("With you")
    sOwnBody = Messages.t("I’ll stay at your side until the hour is up. Let me go whenever you like: the gold " +
      "isn’t given back.")
    sOwnRole = Messages.t("Your hireling")
    sDismiss = Messages.t("Dismiss")
    sDismissAgain = Messages.t("Press again")
    sHireEyebrow = Messages.t("HIRE")
    sHiredEyebrow = Messages.t("HIRED")
    sHireTerm = Messages.t("Gone if you leave the world")
    sHirePrice = GoldPainter.grouped(Hireling.Price)
    sPets = Messages.t("Pets")
    sAdopt = Messages.t("Adopt")
    sLetGo = Messages.t("Let go")
    sLetGoAgain = Messages.t("Press again")
    sGoods = Messages.t("Goods")
    sEmptyPlace = Messages.t("An empty place")
    sEachTown = Messages.t("Each town’s shop has its own")
    sPetPrice = GoldPainter.grouped(Pet.Price)
    var d = 0
    while (d < Tavern.Drinks.size) {
      val t = Tavern.Drinks(d)
      drinkNames(d) = I18n.drinkName(t)
      drinkDescs(d) = I18n.drinkDesc(t)
      drinkPrices(d) = GoldPainter.grouped(t.price)
      d += 1
    }
    var i = 0
    while (i < Shop.Goods.size) {
      val t = Shop.Goods(i)
      goodsNames(i) = I18n.itemName(t)
      goodsDescs(i) = I18n.itemDesc(t)
      goodsPrices(i) = GoldPainter.grouped(Shop.priceOf(t))
      i += 1
    }
    wordsMade = true
  }

  // The escort last brought home whose thanks were put up (Quests.Home): each once
  private var homeShown: com.gridgame.client.game.Quests.Home = _

  def draw(screenW: Int, screenH: Int): Unit = {
    // A traveller just brought home: their thanks, as they arrive (design/mmo.md, *Escorts*), unless a
    // card is up already or it was heard long enough ago that they are gone. One heard after the frame's
    // time (the packet thread stamps as a frame is drawn) waits for the next frame, as a gain of gold does
    val home = client.escortHome
    if (home != null && (home ne homeShown)) {
      val age = frameTimeMs - home.atMs
      if (age >= 0) {
        homeShown = home
        if (!panel.isOpen && age < com.gridgame.common.model.Escort.HomeMs) panel.openArrival(home.quest)
      }
    }
    panel.frame(client.npcInReach, client.isMmoMode && !client.getIsDead && !client.inNeitherZone,
      panel.isHire && client.inHireReach(panel.hireOf))
    if (!panel.isOpen) return
    makeWords()
    if (panel.isTalk) drawTalk(screenW, screenH)
    else if (panel.isHire) drawHire(screenW, screenH)
    else if (panel.isShop) drawShop(screenW, screenH)
    else if (panel.isTavern) drawTavern(screenW, screenH)
    else if (panel.isPets) drawPets(screenW, screenH)
    else drawLog(screenW, screenH)
  }

  // ── The talk ───────────────────────────────────────────────────────────

  private def talkWords(): Unit = {
    val q = panel.quest
    val stage = panel.stage
    if ((q eq talkFor) && stage == talkStage) return
    talkFor = q; talkStage = stage
    val who = panel.who
    sName = I18n.npcName(who)
    sRole = I18n.npcRole(who)
    sTitle = I18n.questTitle(q)
    sTarget = if (q.isEscort) Messages.t("{0}, home to {1}", sName, WorldRegistry.mmoZoneTitle(q.to)) else I18n.characterName(q.target)
    sReward = GoldPainter.grouped(q.reward)
    countFor = -1
    stage match {
      case Offer => sBody = I18n.questOffer(q); sPrimary = sAccept; sSecondary = sNotNow
      case Underway => sBody = I18n.questUnderway(q); sPrimary = sClose; sSecondary = ""
      case Ready => sBody = I18n.questReady(q); sPrimary = sComplete; sSecondary = sLater
      // An escort's traveller home: what they say as they come home
      case _ => sBody = if (q.isEscort) I18n.questReady(q) else I18n.questThanks(q); sPrimary = sClose; sSecondary = ""
    }
    // An escort's: how many gates away home is, or that they are with us
    if (q.isEscort) sCount = stage match {
      case Underway => sWithYou
      case _ =>
        val gates = Escort.gatesBetween(q.zone, q.to)
        if (gates == 1) Messages.t("1 gate away") else Messages.t("{0} gates away", gates.toString)
    }
  }

  private def drawTalk(screenW: Int, screenH: Int): Unit = {
    talkWords()
    val q = panel.quest
    val stage = panel.stage
    val contentW = panel.talkWidth(screenW.toFloat) - Pad * 2
    val body = lines.wrap(sBody, contentW, fontBody, measureBody)
    val trayTop = TrayBottom + SlotSize + TrayPadY * 2
    panel.layoutTalk(screenW.toFloat, screenH.toFloat, body.length, LineH, trayTop + 18f)
    val px = panel.panelX; val py = panel.panelY; val pw = panel.panelW; val ph = panel.panelH
    val left = px + Pad

    style.glass(px, py, pw, ph, 16f, 1f, solid = true)
    shapeBatch.strokeRoundedRectSmooth(px, py, pw, ph, 16f, 1.5f, GoldR, GoldG, GoldB, 0.55f, 0.25f)
    // Who we talk to: their portrait in a well, their name and what they are
    style.well(left, panel.headY, HeadH, HeadH, 12f)
    style.bust(panel.who.look.id, left + 4f, panel.headY + 4f, HeadH - 8f)
    beginShapes()
    shapeBatch.strokeLine(left, panel.ruleY, px + pw - Pad, panel.ruleY, 1f, 1f, 1f, 1f, 0.08f)
    // What is to be killed, and how many of how many; an escort's traveller, where home is, and how far
    val oy = panel.objectiveY
    style.well(left, oy, contentW, ObjectiveH, 10f)
    style.bust(if (q.isEscort) q.giver.look.id else q.mob.id, left + 8f, oy + 6f, ObjectiveH - 12f)
    val have = if (stage == Offer) 0 else if (stage == Thanks) q.count else client.questLog.progress(q.id)
    if (!q.isEscort && have != countFor) { countFor = have; sCount = have + " / " + q.count }
    val barX = left + ObjectiveH + 4f; val barW = contentW - ObjectiveH - 18f; val barY = oy + ObjectiveH - 12f
    beginShapes()
    if (!q.isEscort) {
      shapeBatch.fillRoundedRectSmooth(barX, barY, barW, 4f, 2f, 1f, 1f, 1f, 0.10f, 1f, 1f, 1f, 0.10f)
      val share = Math.max(0f, Math.min(1f, have.toFloat / q.count))
      if (share > 0f) {
        val full = have >= q.count
        val r = if (full) GoldR else LeafR; val g = if (full) GoldG else LeafG; val b = if (full) GoldB else LeafB
        shapeBatch.fillRoundedRectSmooth(barX, barY, Math.max(4f, barW * share), 4f, 2f, r, g, b, 1f, r, g, b, 1f)
      }
    }
    button(Primary, gold = true)
    if (panel.hasSecondary) button(Secondary, gold = false)

    beginSprites()
    val nameX = left + HeadH + 14f
    fontMedium.drawText(spriteBatch, sName, nameX, fontMedium.digitsCentredOn(panel.headY + 19f), GoldTextR, GoldTextG, GoldTextB, 1f)
    fontSmall.drawText(spriteBatch, sRole, nameX, fontSmall.digitsCentredOn(panel.headY + 42f), MutedR, MutedG, MutedB, 1f)
    fontMedium.drawText(spriteBatch, sTitle, left, fontMedium.digitsCentredOn(panel.titleY + TitleH / 2f), TextR, TextG, TextB, 1f)
    // What it pays, at the end of its name's line: a coin and the sum, dimmed once it has been paid
    if (q.reward > 0) {
      val paid = stage == Thanks
      val a = if (paid) 0.45f else 1f
      val rw = fontMedium.measureWidth(sReward)
      val rx = left + contentW - rw
      val coin = ItemSprites.coin
      if (coin != null) spriteBatch.draw(coin, rx - RewardCoin - 5f, panel.titleY + (TitleH - RewardCoin) / 2f, RewardCoin, RewardCoin, 1f, 1f, 1f, a)
      fontMedium.drawText(spriteBatch, sReward, rx, fontMedium.digitsCentredOn(panel.titleY + TitleH / 2f), GoldTextR, GoldTextG, GoldTextB, a)
    }
    var i = 0
    while (i < body.length) {
      fontBody.drawText(spriteBatch, body(i), left, fontBody.digitsCentredOn(panel.bodyY + i * LineH + LineH / 2f), BodyR, BodyG, BodyB, 1f)
      i += 1
    }
    val verb = if (q.isEscort) sEscort else sSlay
    fontTiny.drawText(spriteBatch, verb, barX, fontTiny.digitsCentredOn(oy + 13f), MutedR, MutedG, MutedB, 1f)
    fontSmall.drawText(spriteBatch, sTarget, barX + fontTiny.measureWidth(verb) + 8f, fontSmall.digitsCentredOn(oy + 13f), TextR, TextG, TextB, 1f)
    if (q.isEscort && stage != Thanks) {
      // Below what is to be done: how far home is
      fontSmall.drawText(spriteBatch, sCount, barX, fontSmall.digitsCentredOn(oy + 33f), MutedR, MutedG, MutedB, 1f)
    } else if (stage == Thanks)
      fontSmall.drawText(spriteBatch, sCompleted, left + contentW - 14f - fontSmall.measureWidth(sCompleted),
        fontSmall.digitsCentredOn(oy + 13f), LeafR, LeafG, LeafB, 1f)
    else
      fontSmall.drawText(spriteBatch, sCount, left + contentW - 14f - fontSmall.measureWidth(sCount),
        fontSmall.digitsCentredOn(oy + 13f), if (have >= q.count) GoldTextR else TextR, if (have >= q.count) GoldTextG else TextG,
        if (have >= q.count) GoldTextB else TextB, 1f)
    label(Primary, sPrimary, OnGoldR, OnGoldG, OnGoldB, key = "F")
    if (panel.hasSecondary) label(Secondary, sSecondary, TextR, TextG, TextB, key = "Esc")
    else escHint(px + pw - Pad, panel.headY + 14f)
  }

  // ── A hire ─────────────────────────────────────────────────────────────

  /** Why a hire of this townsperson can't be had now (0: it can), as the server would say: every place of our
    * party taken (1), the town after us (2), not the gold (3). */
  private def hireBar: Int =
    if (client.hireCount >= Hireling.MostAtOnce) 1 else if (client.wantedByTown) 2 else if (client.gold < Hireling.Price) 3 else 0

  private def drawHire(screenW: Int, screenH: Int): Unit = {
    val own = panel.ownHire
    val look = panel.hireLook
    if (look != hireLookFor || own != hireOwnFor) {
      hireLookFor = look; hireOwnFor = own
      sHireName = I18n.characterName(CharacterDef.get(look.toByte))
      sHireTarget = Messages.t("{0}, for an hour", sHireName)
      hireWhyFor = -1
    }
    val why = if (own) 0 else hireBar
    if (why != hireWhyFor) {
      hireWhyFor = why
      sHireWhy = why match {
        case 1 => Messages.t("{0} hirelings at most", Integer.valueOf(Hireling.MostAtOnce))
        case 2 => Messages.t("The town wants you")
        case 3 => Messages.t("Not enough gold")
        case _ => sHireTerm
      }
    }
    val now = frameTimeMs
    // Ours: which of our party, by the id they go by here (null the moment they fall, until the card closes)
    val ours = if (own) client.hiredOne(panel.hireOf) else null
    if (own) {
      val second = client.hireMsLeft(ours, now) / 1000L
      if (second != hireSecondFor) { hireSecondFor = second; sHireLeft = Messages.t("{0} left", QuestPanelPainter.clock(second)) }
    }
    val contentW = panel.talkWidth(screenW.toFloat) - Pad * 2
    val body = lines.wrap(if (own) sOwnBody else sHireBody, contentW, fontBody, measureBody)
    val trayTop = TrayBottom + SlotSize + TrayPadY * 2
    panel.layoutTalk(screenW.toFloat, screenH.toFloat, body.length, LineH, trayTop + 18f)
    val px = panel.panelX; val py = panel.panelY; val pw = panel.panelW; val ph = panel.panelH
    val left = px + Pad

    style.glass(px, py, pw, ph, 16f, 1f, solid = true)
    shapeBatch.strokeRoundedRectSmooth(px, py, pw, ph, 16f, 1.5f, if (own) LeafR else GoldR, if (own) LeafG else GoldG,
      if (own) LeafB else GoldB, 0.55f, 0.25f)
    // Who: their portrait in a well, the look's name and what they are
    style.well(left, panel.headY, HeadH, HeadH, 12f)
    style.bust(look.toByte, left + 4f, panel.headY + 4f, HeadH - 8f)
    beginShapes()
    shapeBatch.strokeLine(left, panel.ruleY, px + pw - Pad, panel.ruleY, 1f, 1f, 1f, 1f, 0.08f)
    // The well: whom, and for how long (or why not); ours, how long is left over a bar of their health
    val oy = panel.objectiveY
    style.well(left, oy, contentW, ObjectiveH, 10f)
    style.bust(look.toByte, left + 8f, oy + 6f, ObjectiveH - 12f)
    val barX = left + ObjectiveH + 4f; val barW = contentW - ObjectiveH - 18f; val barY = oy + ObjectiveH - 12f
    if (own) {
      val p = if (ours != null && ours.id != null) client.getPlayers.get(ours.id) else null
      val share = if (p == null || p.getMaxHealth <= 0) 1f else Math.max(0f, Math.min(1f, p.getHealth.toFloat / p.getMaxHealth))
      beginShapes()
      shapeBatch.fillRoundedRectSmooth(barX, barY, barW, 4f, 2f, 1f, 1f, 1f, 0.10f, 1f, 1f, 1f, 0.10f)
      if (share > 0f) shapeBatch.fillRoundedRectSmooth(barX, barY, Math.max(4f, barW * share), 4f, 2f,
        LeafR, LeafG, LeafB, 1f, LeafR, LeafG, LeafB, 1f)
      button(Primary, gold = false)
      abandonButton(Secondary, panel.dismissArmed)
    } else {
      button(Primary, gold = why == 0)
      button(Secondary, gold = false)
    }

    beginSprites()
    val nameX = left + HeadH + 14f
    fontMedium.drawText(spriteBatch, sHireName, nameX, fontMedium.digitsCentredOn(panel.headY + 19f),
      if (own) LeafR else SkyR, if (own) LeafG else SkyG, if (own) LeafB else SkyB, 1f)
    fontSmall.drawText(spriteBatch, if (own) sOwnRole else sHireRole, nameX, fontSmall.digitsCentredOn(panel.headY + 42f),
      MutedR, MutedG, MutedB, 1f)
    fontMedium.drawText(spriteBatch, if (own) sWithYouTitle else sHireTitle, left, fontMedium.digitsCentredOn(panel.titleY + TitleH / 2f),
      TextR, TextG, TextB, 1f)
    // What it costs, at the end of its title's line: a coin and the sum, in berry while we haven't it
    if (!own) {
      val poor = why == 3
      val rw = fontMedium.measureWidth(sHirePrice)
      val rx = left + contentW - rw
      val coin = ItemSprites.coin
      if (coin != null) spriteBatch.draw(coin, rx - RewardCoin - 5f, panel.titleY + (TitleH - RewardCoin) / 2f, RewardCoin, RewardCoin,
        1f, 1f, 1f, if (poor) 0.5f else 1f)
      fontMedium.drawText(spriteBatch, sHirePrice, rx, fontMedium.digitsCentredOn(panel.titleY + TitleH / 2f),
        if (poor) BerryR else GoldTextR, if (poor) BerryG else GoldTextG, if (poor) BerryB else GoldTextB, 1f)
    }
    var i = 0
    while (i < body.length) {
      fontBody.drawText(spriteBatch, body(i), left, fontBody.digitsCentredOn(panel.bodyY + i * LineH + LineH / 2f), BodyR, BodyG, BodyB, 1f)
      i += 1
    }
    val eyebrow = if (own) sHiredEyebrow else sHireEyebrow
    fontTiny.drawText(spriteBatch, eyebrow, barX, fontTiny.digitsCentredOn(oy + 13f), MutedR, MutedG, MutedB, 1f)
    fontSmall.drawText(spriteBatch, if (own) sHireName else sHireTarget, barX + fontTiny.measureWidth(eyebrow) + 8f,
      fontSmall.digitsCentredOn(oy + 13f), TextR, TextG, TextB, 1f)
    if (own) fontSmall.drawText(spriteBatch, sHireLeft, left + contentW - 14f - fontSmall.measureWidth(sHireLeft),
      fontSmall.digitsCentredOn(oy + 13f), LeafR, LeafG, LeafB, 1f)
    else fontSmall.drawText(spriteBatch, sHireWhy, barX, fontSmall.digitsCentredOn(oy + 33f),
      if (why != 0) BerryR else MutedR, if (why != 0) BerryG else MutedG, if (why != 0) BerryB else MutedB, 1f)
    if (own) {
      label(Primary, sClose, TextR, TextG, TextB, key = "F")
      label(Secondary, if (panel.dismissArmed) sDismissAgain else sDismiss, TextR, TextG, TextB, key = null)
    } else {
      label(Primary, sHireButton, if (why == 0) OnGoldR else MutedR, if (why == 0) OnGoldG else MutedG, if (why == 0) OnGoldB else MutedB, key = "F")
      label(Secondary, sNotNow, TextR, TextG, TextB, key = "Esc")
    }
  }

  // ── A shop ─────────────────────────────────────────────────────────────

  private def drawShop(screenW: Int, screenH: Int): Unit = {
    val who = panel.who
    if (who ne shopFor) {
      shopFor = who
      sKeeperName = I18n.npcName(who)
      sKeeperRole = I18n.npcRole(who)
      sGreeting = I18n.npcGreeting(who)
    }
    val gold = client.gold
    if (gold != shopPurseFor) { shopPurseFor = gold; sShopPurse = GoldPainter.grouped(gold) }
    // (What we carry, kind by kind: the inventory's own count walks it with an iterator, which a frame mustn't make)
    var carried = 0
    var k = 0
    while (k < Shop.Goods.size) { carried += client.getItemCount(Shop.Goods(k).id); k += 1 }
    if (carried != shopCarryFor) {
      shopCarryFor = carried
      sShopCarry = Messages.t("{0}/{1} items", carried.toString, Constants.MAX_INVENTORY_SIZE.toString)
    }
    val full = carried >= Constants.MAX_INVENTORY_SIZE
    val contentW = panel.talkWidth(screenW.toFloat) - Pad * 2
    val body = lines.wrap(sGreeting, contentW, fontBody, measureBody)
    val trayTop = TrayBottom + SlotSize + TrayPadY * 2
    panel.layoutShop(screenW.toFloat, screenH.toFloat, body.length, LineH, trayTop + 18f)
    val px = panel.panelX; val py = panel.panelY; val pw = panel.panelW; val ph = panel.panelH
    val left = px + Pad

    style.glass(px, py, pw, ph, 16f, 1f, solid = true)
    shapeBatch.strokeRoundedRectSmooth(px, py, pw, ph, 16f, 1.5f, GoldR, GoldG, GoldB, 0.55f, 0.25f)
    // Who sells: their portrait in a well, their name and what they are
    style.well(left, panel.headY, HeadH, HeadH, 12f)
    style.bust(who.look.id, left + 4f, panel.headY + 4f, HeadH - 8f)
    beginShapes()
    shapeBatch.strokeLine(left, panel.ruleY, px + pw - Pad, panel.ruleY, 1f, 1f, 1f, 1f, 0.08f)
    // The goods: a well for each one's picture, a hairline between rows, each Buy gold while it can be had.
    // A row is as tall as the window has room for (QuestPanel.goodsRowH), what is in it placed by its height
    val rowH = panel.goodsRowH
    val icon = Math.min(GoodsIcon, rowH - 6f)
    val nameY = rowH * (19f / GoodsRowH)
    val descY = rowH * (40f / GoodsRowH)
    var i = 0
    while (i < Shop.Goods.size) {
      val ry = panel.goodsY + i * rowH
      if (i > 0) { beginShapes(); shapeBatch.strokeLine(left, ry, px + pw - Pad, ry, 1f, 1f, 1f, 1f, 0.05f) }
      style.well(left, ry + (rowH - icon) / 2f, icon, icon, 10f)
      val region = ItemSprites.region(Shop.Goods(i), 0)
      if (region != null) {
        beginSprites()
        val size = icon * 1.04f
        spriteBatch.draw(region, left + (icon - size) / 2f, ry + (rowH - size) / 2f, size, size)
      }
      button(BuyBase + i, gold = !full && gold >= Shop.priceOf(Shop.Goods(i)))
      i += 1
    }
    beginShapes()
    shapeBatch.strokeLine(left, panel.footY - 6f, px + pw - Pad, panel.footY - 6f, 1f, 1f, 1f, 1f, 0.08f)
    button(Primary, gold = false)
    // ...and its pets, at its head
    button(Secondary, gold = false)
    pawPrint(panel.x(Secondary) + 18f, panel.y(Secondary) + panel.h(Secondary) / 2f, 1f)

    beginSprites()
    val nameX = left + HeadH + 14f
    val nameRoom = panel.x(Secondary) - 10f - nameX
    fitted(fontMedium, sKeeperName, nameX, panel.headY + 19f, nameRoom, GoldTextR, GoldTextG, GoldTextB)
    fitted(fontSmall, sKeeperRole, nameX, panel.headY + 42f, nameRoom, MutedR, MutedG, MutedB)
    label(Secondary, sPets, TextR, TextG, TextB, key = null, font = fontSmall, inset = 12f)
    i = 0
    while (i < body.length) {
      fontBody.drawText(spriteBatch, body(i), left, fontBody.digitsCentredOn(panel.bodyY + i * LineH + LineH / 2f), BodyR, BodyG, BodyB, 1f)
      i += 1
    }
    val coin = ItemSprites.coin
    i = 0
    while (i < Shop.Goods.size) {
      val ry = panel.goodsY + i * rowH
      val price = Shop.priceOf(Shop.Goods(i))
      val poor = gold < price
      val textX = left + icon + 12f
      // Its price on its name's line, a coin before it, ending short of its Buy: berry when it is the gold we lack
      val priceRight = panel.x(BuyBase + i) - 14f
      val pw2 = fontBody.measureWidth(goodsPrices(i))
      val priceX = priceRight - pw2
      if (coin != null) spriteBatch.draw(coin, priceX - PriceCoin - 4f, ry + nameY - PriceCoin / 2f, PriceCoin, PriceCoin, 1f, 1f, 1f,
        if (poor) 0.55f else 1f)
      fontBody.drawText(spriteBatch, goodsPrices(i), priceX, fontBody.digitsCentredOn(ry + nameY),
        if (poor) BerryR else GoldTextR, if (poor) BerryG else GoldTextG, if (poor) BerryB else GoldTextB, 1f)
      // Its name, short of the price, over what it does, which runs on under the price to its Buy; either
      // made smaller if a translation runs past its room
      fitted(fontBody, goodsNames(i), textX, ry + nameY, priceX - PriceCoin - 14f - textX, TextR, TextG, TextB)
      fitted(fontTiny, goodsDescs(i), textX, ry + descY, priceRight - textX, MutedR, MutedG, MutedB)
      val can = !full && !poor
      label(BuyBase + i, sBuy, if (can) OnGoldR else MutedR, if (can) OnGoldG else MutedG, if (can) OnGoldB else MutedB,
        key = null, font = fontSmall)
      i += 1
    }
    // The foot: our purse, and how many items we carry
    val fy = panel.footY + ButtonH / 2f
    if (coin != null) spriteBatch.draw(coin, left, fy - RewardCoin / 2f, RewardCoin, RewardCoin)
    fontMedium.drawText(spriteBatch, sShopPurse, left + RewardCoin + 7f, fontMedium.digitsCentredOn(fy), GoldTextR, GoldTextG, GoldTextB, 1f)
    val carryX = left + RewardCoin + 7f + fontMedium.measureWidth(sShopPurse) + 22f
    fontSmall.drawText(spriteBatch, sShopCarry, carryX, fontSmall.digitsCentredOn(fy),
      if (full) GoldTextR else MutedR, if (full) GoldTextG else MutedG, if (full) GoldTextB else MutedB, 1f)
    label(Primary, sClose, TextR, TextG, TextB, key = "Esc")
  }

  // ── A shop's pets ──────────────────────────────────────────────────────

  private def drawPets(screenW: Int, screenH: Int): Unit = {
    val who = panel.who
    if (who ne shopFor) {
      shopFor = who
      sKeeperName = I18n.npcName(who)
      sKeeperRole = I18n.npcRole(who)
      sGreeting = I18n.npcGreeting(who)
    }
    val pet = panel.petForSale
    if (pet ne petFor) {
      petFor = pet
      sPetName = if (pet != null) I18n.petName(pet) else ""
      sPetDesc = if (pet != null) I18n.petDesc(pet) else ""
    }
    val gold = client.gold
    if (gold != shopPurseFor) { shopPurseFor = gold; sShopPurse = GoldPainter.grouped(gold) }
    val ours = client.ourPets
    val have = Pet.count(ours)
    if (have != petsCountFor) {
      petsCountFor = have
      sYourPets = Messages.t("YOUR PETS {0}/{1}", have.toString, Pet.MostAtOnce.toString)
    }
    var i = 0
    while (i < Pet.MostAtOnce) {
      if (ours(i) != ourNamesFor(i) || ourNames(i) == null) {
        ourNamesFor(i) = ours(i)
        val p = Pet.get(ours(i))
        ourNames(i) = if (p != null) I18n.petName(p) else ""
      }
      i += 1
    }
    val full = have >= Pet.MostAtOnce
    val poor = gold < Pet.Price
    val contentW = panel.talkWidth(screenW.toFloat) - Pad * 2
    val heroWell = PetHeroH - 8f
    val textX0 = Pad + heroWell + 14f
    val desc = lines.wrap(sPetDesc, contentW - (textX0 - Pad), fontBody, measureBody)
    val trayTop = TrayBottom + SlotSize + TrayPadY * 2
    panel.layoutPets(screenW.toFloat, screenH.toFloat, desc.length, LineH, trayTop + 18f, ours)
    val px = panel.panelX; val py = panel.panelY; val pw = panel.panelW; val ph = panel.panelH
    val left = px + Pad

    style.glass(px, py, pw, ph, 16f, 1f, solid = true)
    shapeBatch.strokeRoundedRectSmooth(px, py, pw, ph, 16f, 1.5f, GoldR, GoldG, GoldB, 0.55f, 0.25f)
    style.well(left, panel.headY, HeadH, HeadH, 12f)
    style.bust(who.look.id, left + 4f, panel.headY + 4f, HeadH - 8f)
    beginShapes()
    shapeBatch.strokeLine(left, panel.ruleY, px + pw - Pad, panel.ruleY, 1f, 1f, 1f, 1f, 0.08f)
    // The pet for sale: big in its well, breathing, blinking now and then, happy as we adopt one
    val heroH = panel.petHeroH
    val wy = panel.goodsY + (heroH - heroWell) / 2f
    style.well(left, wy, heroWell, heroWell, 14f)
    if (pet != null) {
      val adoption = client.petAdopted
      val happy = adoption != null && adoption.owner == client.getLocalPlayerId && frameTimeMs - adoption.atMs < 2200L &&
        frameTimeMs >= adoption.atMs
      val pose = if (happy) PetSprites.Happy
        else if (frameTimeMs % 3400L < 140L) PetSprites.Blink
        else if (frameTimeMs % 9000L > 6000L) PetSprites.Sit
        else PetSprites.Stand
      portrait(pet, pose, left, wy, heroWell, (frameTimeMs % 1800L) / 1800f)
    }
    button(BuyBase, gold = !full && !poor && pet != null)
    // Our places: a hairline over each, Let go on each with a pet in it
    beginShapes()
    shapeBatch.strokeLine(left, panel.bodyY - 6f, px + pw - Pad, panel.bodyY - 6f, 1f, 1f, 1f, 1f, 0.08f)
    i = 0
    while (i < Pet.MostAtOnce) {
      val ry = panel.bodyY + PetsHeadH + i * PetRowH
      val icon = PetRowH - 10f
      style.well(left, ry + 5f, icon, icon, 10f)
      val p = Pet.get(ours(i))
      if (p != null) {
        portrait(p, if (frameTimeMs % 4100L < 140L + i * 30L && frameTimeMs % 4100L > i * 30L) PetSprites.Blink else PetSprites.Stand,
          left, ry + 5f, icon, 0f)
        if (panel.letGoArmedOn(i)) armedButton(BuyBase + 1 + i) else abandonButton(BuyBase + 1 + i, armed = false)
      } else {
        beginShapes()
        pawPrint(left + icon / 2f, ry + 5f + icon / 2f, 0.35f)
      }
      i += 1
    }
    beginShapes()
    shapeBatch.strokeLine(left, panel.footY - 6f, px + pw - Pad, panel.footY - 6f, 1f, 1f, 1f, 1f, 0.08f)
    button(Primary, gold = false)
    button(Secondary, gold = false)

    beginSprites()
    val nameX = left + HeadH + 14f
    fitted(fontMedium, sKeeperName, nameX, panel.headY + 19f, px + pw - Pad - nameX, GoldTextR, GoldTextG, GoldTextB)
    fontSmall.drawText(spriteBatch, sKeeperRole, nameX, fontSmall.digitsCentredOn(panel.headY + 42f), MutedR, MutedG, MutedB, 1f)
    // the pet's name, and its price on its line beside a coin (berry when it is the gold we lack); what it is under them
    val coin = ItemSprites.coin
    val textX = left + heroWell + 14f
    val priceRight = px + pw - Pad
    val pw2 = fontBody.measureWidth(sPetPrice)
    val priceX = priceRight - pw2
    val nameY = panel.goodsY + PetNameH / 2f + 4f
    if (coin != null) spriteBatch.draw(coin, priceX - PriceCoin - 4f, nameY - PriceCoin / 2f, PriceCoin, PriceCoin, 1f, 1f, 1f,
      if (poor) 0.55f else 1f)
    fontBody.drawText(spriteBatch, sPetPrice, priceX, fontBody.digitsCentredOn(nameY),
      if (poor) BerryR else GoldTextR, if (poor) BerryG else GoldTextG, if (poor) BerryB else GoldTextB, 1f)
    fitted(fontMedium, sPetName, textX, nameY, priceX - PriceCoin - 14f - textX, TextR, TextG, TextB)
    i = 0
    while (i < desc.length) {
      fontBody.drawText(spriteBatch, desc(i), textX, fontBody.digitsCentredOn(panel.goodsY + PetNameH + 4f + i * LineH + LineH / 2f),
        MutedR, MutedG, MutedB, 1f)
      i += 1
    }
    val can = !full && !poor && pet != null
    label(BuyBase, sAdopt, if (can) OnGoldR else MutedR, if (can) OnGoldG else MutedG, if (can) OnGoldB else MutedB, key = null,
      font = fontSmall)
    // YOUR PETS n/3, and that each town has its own
    val headCy = panel.bodyY + PetsHeadH / 2f - 2f
    fontTiny.drawText(spriteBatch, sYourPets, left, fontTiny.digitsCentredOn(headCy),
      if (full) GoldTextR else MutedR, if (full) GoldTextG else MutedG, if (full) GoldTextB else MutedB, 1f)
    val eachW = fontTiny.measureWidth(sEachTown)
    fontTiny.drawText(spriteBatch, sEachTown, px + pw - Pad - eachW, fontTiny.digitsCentredOn(headCy), MutedR, MutedG, MutedB, 0.8f)
    i = 0
    while (i < Pet.MostAtOnce) {
      val ry = panel.bodyY + PetsHeadH + i * PetRowH
      val icon = PetRowH - 10f
      val tx = left + icon + 12f
      if (ours(i) != 0) {
        fitted(fontBody, ourNames(i), tx, ry + PetRowH / 2f, panel.x(BuyBase + 1 + i) - 12f - tx, TextR, TextG, TextB)
        val armed = panel.letGoArmedOn(i)
        label(BuyBase + 1 + i, if (armed) sLetGoAgain else sLetGo, if (armed) 1f else BerryR, if (armed) 1f else BerryG,
          if (armed) 1f else BerryB, key = null, font = fontSmall)
      } else fontBody.drawText(spriteBatch, sEmptyPlace, tx, fontBody.digitsCentredOn(ry + PetRowH / 2f), MutedR, MutedG, MutedB, 0.7f)
      i += 1
    }
    // The foot: our purse, Goods and Close
    val fy = panel.footY + ButtonH / 2f
    if (coin != null) spriteBatch.draw(coin, left, fy - RewardCoin / 2f, RewardCoin, RewardCoin)
    fontMedium.drawText(spriteBatch, sShopPurse, left + RewardCoin + 7f, fontMedium.digitsCentredOn(fy), GoldTextR, GoldTextG, GoldTextB, 1f)
    label(Secondary, sGoods, TextR, TextG, TextB, key = null)
    label(Primary, sClose, TextR, TextG, TextB, key = "Esc")
  }

  /** `pet` in pose `column` filling a well `size` square at (x, y), standing on its floor, bobbing by `beat` (0 to 1
    * round). */
  private def portrait(pet: PetDef, column: Int, x: Float, y: Float, size: Float, beat: Float): Unit = {
    val region = PetSprites.region(pet, column)
    if (region == null) return
    beginSprites()
    val l = PetSprites.layout
    // the cell drawn so the pet fills most of the well, its feet a little over the well's floor
    val k = size / l.cell * 1.08f
    val w = l.cell * k
    val bob = if (beat > 0f) Math.abs(Math.sin(beat * Math.PI * 2).toFloat) * size * 0.012f else 0f
    val feetY = y + size * 0.9f - bob
    spriteBatch.draw(region, x + (size - w) / 2f + size * 0.04f, feetY - l.foot * k, w, w)
  }

  /** A paw print at (x, y), `a` strong: four toes over a pad, the pets' mark. */
  private def pawPrint(x: Float, y: Float, a: Float): Unit = {
    beginShapes()
    val r = 0.95f
    shapeBatch.fillOval(x, y + 2.2f, 4.2f * r, 3.4f * r, 1f, 0.66f, 0.74f, 0.95f * a, 14)
    shapeBatch.fillOval(x - 4.4f * r, y - 1.4f, 1.6f * r, 1.9f * r, 1f, 0.66f, 0.74f, 0.95f * a, 10)
    shapeBatch.fillOval(x - 1.6f * r, y - 3.9f, 1.6f * r, 1.9f * r, 1f, 0.66f, 0.74f, 0.95f * a, 10)
    shapeBatch.fillOval(x + 1.6f * r, y - 3.9f, 1.6f * r, 1.9f * r, 1f, 0.66f, 0.74f, 0.95f * a, 10)
    shapeBatch.fillOval(x + 4.4f * r, y - 1.4f, 1.6f * r, 1.9f * r, 1f, 0.66f, 0.74f, 0.95f * a, 10)
  }

  /** A Let go pressed once and waiting for its second: solid red. */
  private def armedButton(id: Int): Unit = abandonButton(id, armed = true)

  // ── A tavern ───────────────────────────────────────────────────────────

  private def drawTavern(screenW: Int, screenH: Int): Unit = {
    val who = panel.who
    if (who ne tavernFor) {
      tavernFor = who
      sBarkeepName = I18n.npcName(who)
      sBarkeepRole = I18n.npcRole(who)
      sBarkeepWords = I18n.npcGreeting(who)
    }
    val gold = client.gold
    if (gold != tavernPurseFor) { tavernPurseFor = gold; sTavernPurse = GoldPainter.grouped(gold) }
    val level = client.drunkLevel
    if (level != drunkFor) { drunkFor = level; sDrunk = QuestPanelPainter.drunkWord(level) }
    val drinks = client.drinksInUs(frameTimeMs)
    val enough = drinks >= Tavern.MostDrinks
    val contentW = panel.talkWidth(screenW.toFloat) - Pad * 2
    val body = lines.wrap(sBarkeepWords, contentW, fontBody, measureBody)
    val trayTop = TrayBottom + SlotSize + TrayPadY * 2
    panel.layoutTavern(screenW.toFloat, screenH.toFloat, body.length, LineH, trayTop + 18f)
    val px = panel.panelX; val py = panel.panelY; val pw = panel.panelW; val ph = panel.panelH
    val left = px + Pad

    style.glass(px, py, pw, ph, 16f, 1f, solid = true)
    shapeBatch.strokeRoundedRectSmooth(px, py, pw, ph, 16f, 1.5f, GoldR, GoldG, GoldB, 0.55f, 0.25f)
    // Who pours: their portrait in a well, their name and what they are
    style.well(left, panel.headY, HeadH, HeadH, 12f)
    style.bust(who.look.id, left + 4f, panel.headY + 4f, HeadH - 8f)
    beginShapes()
    shapeBatch.strokeLine(left, panel.ruleY, px + pw - Pad, panel.ruleY, 1f, 1f, 1f, 1f, 0.08f)
    // The drinks: a well for each one's mug, a hairline between rows, each Drink gold while it can be had
    val mug = ItemSprites.mug
    var i = 0
    while (i < Tavern.Drinks.size) {
      val ry = panel.goodsY + i * DrinkRowH
      if (i > 0) { beginShapes(); shapeBatch.strokeLine(left, ry, px + pw - Pad, ry, 1f, 1f, 1f, 1f, 0.05f) }
      style.well(left, ry + (DrinkRowH - DrinkIcon) / 2f, DrinkIcon, DrinkIcon, 12f)
      if (mug != null) {
        beginSprites()
        val size = DrinkIcon * 1.08f
        spriteBatch.draw(mug, left + (DrinkIcon - size) / 2f, ry + (DrinkRowH - size) / 2f, size, size)
      }
      button(BuyBase + i, gold = !enough && gold >= Tavern.Drinks(i).price)
      i += 1
    }
    beginShapes()
    shapeBatch.strokeLine(left, panel.footY - 6f, px + pw - Pad, panel.footY - 6f, 1f, 1f, 1f, 1f, 0.08f)
    button(Primary, gold = false)
    // How drunk we are, at the foot: a pip for each drink in us, of the most a barkeep pours
    val fy = panel.footY + ButtonH / 2f
    val levelX = left + RewardCoin + 7f + fontMedium.measureWidth(sTavernPurse) + 22f
    val pipsX = levelX + fontSmall.measureWidth(sDrunk) + 12f
    var p = 0
    while (p < Tavern.MostDrinks) {
      val cx = pipsX + p * (PipR * 2f + 4f) + PipR
      if (p < drinks) shapeBatch.fillOvalSmooth(cx, fy, PipR, PipR, AmberR, AmberG, AmberB, 1f)
      else shapeBatch.strokeOvalSmooth(cx, fy, PipR - 0.75f, PipR - 0.75f, 1.5f, MutedR, MutedG, MutedB, 0.6f)
      p += 1
    }

    beginSprites()
    val nameX = left + HeadH + 14f
    fontMedium.drawText(spriteBatch, sBarkeepName, nameX, fontMedium.digitsCentredOn(panel.headY + 19f), GoldTextR, GoldTextG, GoldTextB, 1f)
    fontSmall.drawText(spriteBatch, sBarkeepRole, nameX, fontSmall.digitsCentredOn(panel.headY + 42f), MutedR, MutedG, MutedB, 1f)
    i = 0
    while (i < body.length) {
      fontBody.drawText(spriteBatch, body(i), left, fontBody.digitsCentredOn(panel.bodyY + i * LineH + LineH / 2f), BodyR, BodyG, BodyB, 1f)
      i += 1
    }
    val coin = ItemSprites.coin
    i = 0
    while (i < Tavern.Drinks.size) {
      val ry = panel.goodsY + i * DrinkRowH
      val price = Tavern.Drinks(i).price
      val poor = gold < price
      val textX = left + DrinkIcon + 12f
      // Its price on its name's line, a coin before it, ending short of its Drink: berry when it is the gold we lack
      val priceRight = panel.x(BuyBase + i) - 14f
      val pw2 = fontBody.measureWidth(drinkPrices(i))
      val priceX = priceRight - pw2
      if (coin != null) spriteBatch.draw(coin, priceX - PriceCoin - 4f, ry + 22f - PriceCoin / 2f, PriceCoin, PriceCoin, 1f, 1f, 1f,
        if (poor) 0.55f else 1f)
      fontBody.drawText(spriteBatch, drinkPrices(i), priceX, fontBody.digitsCentredOn(ry + 22f),
        if (poor) BerryR else GoldTextR, if (poor) BerryG else GoldTextG, if (poor) BerryB else GoldTextB, 1f)
      fitted(fontBody, drinkNames(i), textX, ry + 22f, priceX - PriceCoin - 14f - textX, TextR, TextG, TextB)
      fitted(fontTiny, drinkDescs(i), textX, ry + 45f, priceRight - textX, MutedR, MutedG, MutedB)
      val can = !enough && !poor
      label(BuyBase + i, sDrink, if (can) OnGoldR else MutedR, if (can) OnGoldG else MutedG, if (can) OnGoldB else MutedB,
        key = null, font = fontSmall)
      i += 1
    }
    // The foot: our purse, and how drunk we are
    if (coin != null) spriteBatch.draw(coin, left, fy - RewardCoin / 2f, RewardCoin, RewardCoin)
    fontMedium.drawText(spriteBatch, sTavernPurse, left + RewardCoin + 7f, fontMedium.digitsCentredOn(fy), GoldTextR, GoldTextG, GoldTextB, 1f)
    fontSmall.drawText(spriteBatch, sDrunk, levelX, fontSmall.digitsCentredOn(fy),
      if (level > Tavern.Sober) AmberR else MutedR, if (level > Tavern.Sober) AmberG else MutedG, if (level > Tavern.Sober) AmberB else MutedB, 1f)
    label(Primary, sClose, TextR, TextG, TextB, key = "Esc")
  }

  /** One line of words at (x, centred on cy), drawn smaller if it would run past `room`. */
  private def fitted(f: GLFontRenderer, words: String, x: Float, cy: Float, room: Float, r: Float, g: Float, b: Float): Unit = {
    val width = f.measureWidth(words)
    if (width <= room || room <= 0f) f.drawText(spriteBatch, words, x, f.digitsCentredOn(cy), r, g, b, 1f)
    else {
      val scale = room / width
      f.drawText(spriteBatch, words, x, cy + scale * f.digitsCentredOn(0f), r, g, b, 1f, scale)
    }
  }

  // ── The log ────────────────────────────────────────────────────────────

  private def rowWords(id: Int): Unit = if (titles(id) == null) {
    val q = QuestDef.get(id)
    titles(id) = I18n.questTitle(q)
    givers(id) = I18n.npcName(q.giver) + "  ·  " + WorldRegistry.mmoZoneTitle(q.zone) + "  ·  " +
      Messages.t("{0} gold", GoldPainter.grouped(q.reward))
    returns(id) = Messages.t("Return to {0}", I18n.npcName(q.giver))
    if (q.isEscort) homes(id) = Messages.t("Home to {0}", WorldRegistry.mmoZoneTitle(q.to))
  }

  private def drawLog(screenW: Int, screenH: Int): Unit = {
    panel.layoutLog(screenW.toFloat, screenH.toFloat)
    val px = panel.panelX; val py = panel.panelY; val pw = panel.panelW; val ph = panel.panelH
    val left = px + Pad
    val contentW = pw - Pad * 2
    val log = client.questLog

    beginShapes()
    shapeBatch.fillRect(0f, 0f, screenW.toFloat, screenH.toFloat, 0.01f, 0.015f, 0.04f, 0.36f)
    style.glass(px, py, pw, ph, 16f, 1f, solid = true)
    shapeBatch.strokeLine(left, panel.ruleY, px + pw - Pad, panel.ruleY, 1f, 1f, 1f, 1f, 0.08f)
    val barW = contentW - AbandonW - 24f
    var i = 0
    while (i < panel.rows) {
      val q = panel.rowQuest(i)
      val ry = panel.rowsY + i * RowH
      rowWords(q.id)
      if (i > 0) shapeBatch.strokeLine(left, ry - 5f, px + pw - Pad, ry - 5f, 1f, 1f, 1f, 1f, 0.05f)
      if (log.state(q.id) == QuestState.Active) {
        // An escort has no kills to count: its row says where its traveller is taken
        if (!q.isEscort) {
          val have = log.progress(q.id)
          if (countOf(q.id) != have) { countOf(q.id) = have; counts(q.id) = have + " / " + q.count }
          val by = ry + RowH - 20f
          shapeBatch.fillRoundedRectSmooth(left, by, barW, 4f, 2f, 1f, 1f, 1f, 0.10f, 1f, 1f, 1f, 0.10f)
          val share = Math.max(0f, Math.min(1f, have.toFloat / q.count))
          if (share > 0f) {
            val full = have >= q.count
            val r = if (full) GoldR else LeafR; val g = if (full) GoldG else LeafG; val b = if (full) GoldB else LeafB
            shapeBatch.fillRoundedRectSmooth(left, by, Math.max(4f, barW * share), 4f, 2f, r, g, b, 1f, r, g, b, 1f)
          }
        }
        abandonButton(AbandonBase + i, panel.abandonArmedOn(i))
      }
      i += 1
    }
    // More than fit: a scroll bar in the margin beside the rows, its thumb where in the log they are
    if (panel.hiddenRows > 0) {
      val total = panel.rows + panel.hiddenRows
      val tx = px + pw - Pad / 2f - 2f
      val ty = panel.rowsY
      val th = panel.rows * RowH - 10f
      val thumbH = Math.max(18f, th * panel.rows / total)
      val thumbY = ty + (th - thumbH) * panel.rowsAbove / Math.max(1, total - panel.rows)
      shapeBatch.fillRoundedRectSmooth(tx, ty, 4f, th, 2f, 1f, 1f, 1f, 0.07f, 1f, 1f, 1f, 0.07f)
      shapeBatch.fillRoundedRectSmooth(tx, thumbY, 4f, thumbH, 2f, 1f, 1f, 1f, 0.38f, 1f, 1f, 1f, 0.38f)
    }
    button(Primary, gold = true)

    beginSprites()
    fontMedium.drawText(spriteBatch, sLog, left, fontMedium.digitsCentredOn(panel.headY + HeadH / 2f), TextR, TextG, TextB, 1f)
    escHint(px + pw - Pad, panel.headY + HeadH / 2f)
    i = 0
    while (i < panel.rows) {
      val q = panel.rowQuest(i)
      val ry = panel.rowsY + i * RowH
      val done = log.state(q.id) == QuestState.Done
      fontBody.drawText(spriteBatch, titles(q.id), left, fontBody.digitsCentredOn(ry + 10f),
        if (done) MutedR else TextR, if (done) MutedG else TextG, if (done) MutedB else TextB, 1f)
      fontTiny.drawText(spriteBatch, givers(q.id), left, fontTiny.digitsCentredOn(ry + 31f), MutedR, MutedG, MutedB, 1f)
      if (done) {
        fontSmall.drawText(spriteBatch, sCompleted, left + contentW - fontSmall.measureWidth(sCompleted),
          fontSmall.digitsCentredOn(ry + 20f), LeafR, LeafG, LeafB, 1f)
      } else {
        val ready = log.isReady(q)
        val words = if (ready) returns(q.id) else if (q.isEscort) homes(q.id) else counts(q.id)
        val r = if (ready) GoldTextR else TextR
        val g = if (ready) GoldTextG else TextG
        val b = if (ready) GoldTextB else TextB
        fontTiny.drawText(spriteBatch, words, left + barW - fontTiny.measureWidth(words), fontTiny.digitsCentredOn(ry + 31f), r, g, b, 1f)
        val armed = panel.abandonArmedOn(i)
        label(AbandonBase + i, if (armed) sAbandonAgain else sAbandon, if (armed) 1f else BerryR, if (armed) 1f else 0.78f,
          if (armed) 1f else 0.80f, key = null, font = fontSmall)
      }
      i += 1
    }
    var below = panel.rowsY + panel.rows * RowH
    if (panel.rows == 0) {
      fontBody.drawText(spriteBatch, sEmpty, px + (pw - fontBody.measureWidth(sEmpty)) / 2f,
        fontBody.digitsCentredOn(panel.rowsY + EmptyH / 2f - 4f), MutedR, MutedG, MutedB, 1f)
      below += EmptyH
    }
    if (panel.hiddenRows > 0) {
      if (moreFor != panel.hiddenRows) { moreFor = panel.hiddenRows; sMore = Messages.t("+{0} more", moreFor.toString) }
      fontTiny.drawText(spriteBatch, sMore, left, fontTiny.digitsCentredOn(below + HintH / 2f), MutedR, MutedG, MutedB, 1f)
    }
    label(Primary, sClose, OnGoldR, OnGoldG, OnGoldB, key = "L")
  }

  // ── Buttons ────────────────────────────────────────────────────────────

  /** A button's shape: the HUD's gold, lit from above, with a darker lip a press closes; or glass. */
  private def button(id: Int, gold: Boolean): Unit = {
    val x = panel.x(id); val w = panel.w(id); val h = panel.h(id)
    val down = panel.pressed == id
    val hot = panel.hover == id && !down
    beginShapes()
    if (gold) {
      val y = panel.y(id) + (if (down) 2f else 0f)
      if (!down) shapeBatch.fillRoundedRectSmooth(x, y + 3f, w, h - 1f, 12f, 0.62f, 0.38f, 0.06f, 1f, 0.62f, 0.38f, 0.06f, 1f)
      val lift = if (hot) 0.04f else 0f
      shapeBatch.fillRoundedRectSmooth(x, y, w, h - (if (down) 2f else 3f), 12f,
        1.0f, 0.88f + lift, 0.48f + lift, 1f,
        0.98f, 0.72f + lift, 0.22f + lift, 1f)
    } else {
      val fill = if (down) 0.16f else if (hot) 0.11f else 0.07f
      shapeBatch.fillRoundedRectSmooth(x, panel.y(id), w, h, 12f, 1f, 1f, 1f, fill, 1f, 1f, 1f, fill)
      shapeBatch.strokeRoundedRectSmooth(x, panel.y(id), w, h, 12f, 1f, 1f, 1f, 1f, 0.16f, 0.10f)
    }
    if (panel.focusVisible && panel.focus == id) focusRing(x, panel.y(id), w, h)
  }

  /** Giving a quest up: red glass, solid red once pressed and waiting for its second press. */
  private def abandonButton(id: Int, armed: Boolean): Unit = {
    val x = panel.x(id); val y = panel.y(id); val w = panel.w(id); val h = panel.h(id)
    beginShapes()
    if (armed) {
      shapeBatch.fillRoundedRectSmooth(x, y, w, h, 10f, 0.86f, 0.20f, 0.27f, 1f, 0.68f, 0.10f, 0.17f, 1f)
      shapeBatch.strokeRoundedRectSmooth(x, y, w, h, 10f, 1f, 1f, 0.55f, 0.6f, 0.9f, 0.6f)
    } else {
      val lift = if (panel.pressed == id) 0.10f else if (panel.hover == id) 0.06f else 0f
      shapeBatch.fillRoundedRectSmooth(x, y, w, h, 10f, 0.26f + lift, 0.05f + lift * 0.4f, 0.09f + lift * 0.4f, 0.85f,
        0.26f + lift, 0.05f + lift * 0.4f, 0.09f + lift * 0.4f, 0.85f)
      shapeBatch.strokeRoundedRectSmooth(x, y, w, h, 10f, 1f, BerryR, BerryG, BerryB, if (panel.hover == id) 0.75f else 0.5f, 0.35f)
    }
    if (panel.focusVisible && panel.focus == id) focusRing(x, y, w, h)
  }

  /** Where the keyboard or a controller is: sky blue, just outside. */
  private def focusRing(x: Float, y: Float, w: Float, h: Float): Unit =
    shapeBatch.strokeRoundedRectSmooth(x - 3f, y - 3f, w + 6f, h + 6f, 13f, 2f, SkyR, SkyG, SkyB, 0.95f, 0.95f)

  /** A button's words in its middle, the key that presses it before them if it has one; made
    * smaller if they would run past its sides (a long translation). */
  private def label(id: Int, words: String, r: Float, g: Float, b: Float, key: String, font: GLFontRenderer = null,
                    inset: Float = 0f): Unit = {
    val f = if (font != null) font else fontBody
    val down = if (id == Primary && panel.pressed == id) 2f else 0f
    val cy = panel.y(id) + panel.h(id) / 2f + down - (if (id == Primary) 1.5f else 0f)
    val capW = if (key != null) style.keycapWidth(key, fontTiny) + 8f else 0f
    val room = panel.w(id) - 20f - capW - inset
    val width = f.measureWidth(words)
    val scale = if (width <= room) 1f else room / width
    val x0 = panel.x(id) + inset + (panel.w(id) - inset - capW - width * scale) / 2f
    if (key != null) style.keycap(x0, cy - KeycapH / 2f, key, fontTiny, 0.95f)
    beginSprites()
    if (scale == 1f) f.drawText(spriteBatch, words, x0 + capW, f.digitsCentredOn(cy), r, g, b, 1f)
    else f.drawText(spriteBatch, words, x0 + capW, cy + scale * f.digitsCentredOn(0f), r, g, b, 1f, scale)
  }

  /** "Close" and the key that does it, ending at `right`, on the line through `cy`. */
  private def escHint(right: Float, cy: Float): Unit = {
    val textW = fontSmall.measureWidth(sClose)
    val capW = style.keycapWidth("Esc", fontTiny)
    style.keycap(right - textW - 8f - capW, cy - KeycapH / 2f, "Esc", fontTiny, 0.9f)
    beginSprites()
    fontSmall.drawText(spriteBatch, sClose, right - textW, fontSmall.digitsCentredOn(cy), MutedR, MutedG, MutedB, 1f)
  }
}

private[render] object QuestPanelPainter {
  /** A count of seconds as a clock says it: hours, minutes and seconds ("11:42:05"), or minutes and seconds under
    * an hour ("42:05"). */
  def clock(seconds: Long): String = {
    val s = Math.max(0L, seconds)
    val h = s / 3600L; val m = (s / 60L) % 60L; val sec = s % 60L
    def two(n: Long): String = if (n < 10L) "0" + n else n.toString
    if (h > 0L) h + ":" + two(m) + ":" + two(sec) else m + ":" + two(sec)
  }

  /** How drunk we are, in a word (design/mmo.md, *Taverns*): what the tavern's card and the HUD say. */
  def drunkWord(level: Int): String = level match {
    case Tavern.Tipsy => Messages.t("Tipsy")
    case Tavern.Drunk => Messages.t("Drunk")
    case Tavern.Smashed => Messages.t("Smashed")
    case _ => Messages.t("Sober")
  }
}
