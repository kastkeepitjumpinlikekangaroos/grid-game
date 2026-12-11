package com.gridgame.client.game

import com.gridgame.client.audio.AudioManager
import com.gridgame.client.i18n.{I18n, Messages}
import com.gridgame.common.model.{Chest, Drink, ItemType, Npc, Shop, Sight, Tavern}
import com.gridgame.common.protocol.{ChestRefusal, GoldAction, GoldPacket, GoldSource, ShopRefusal}

import java.util.concurrent.ConcurrentHashMap

/**
 * Our gold in the MMO's world, and the zone's chest while it is in our sight (design/mmo.md, *Gold*,
 * *The chest*): both as our zone's server says, and nothing else. We ask to open the chest, or to buy
 * at a shop (*Shops*), and wait for its word; nothing is counted here ahead of it.
 *
 *  - **`gold`** is all we have. A zone we arrive in says it (GOLD PURSE, earned nothing), so it
 *    survives a gate as the server's does; a new match, or the world gone into afresh, starts it at
 *    nothing (`forgetGold`); and dying empties it, the server saying how much we dropped. **`goldLog`**
 *    is each gain as it was heard (picked up off the ground, a quest's pay, a chest's hoard), for the
 *    renderer to show rising from where it was earned.
 *  - **`goldPiles`** is the gold lying on the ground in our sight (GOLD PILE: what a mob dropped as it
 *    died, or a player did), each gone at its TAKEN, forgotten out of sight as an item is.
 *    **`goldGone`** is each one seen to go, for the renderer's puff: taken by us, by someone else, or
 *    by nobody.
 *  - **`chest`** is the zone's chest while the server has it in our sight: where it stands and how
 *    many of its guards are alive. Out of our sight it is forgotten, as an item is (InSight); the
 *    server says it again when we walk back. **`chestOpened`** is the last we saw opened, for the
 *    renderer to burst.
 *  - **`goldNotice`** is what the HUD says for a moment: a chest opened (by us, with what it held, or
 *    by someone else), what we dropped by dying, what we bought and for how much, or a request the
 *    server refused (or that we didn't send, knowing it would) that the player should hear of.
 *  - **`chestInReach`** is the chest if we stand near enough to open it (`Chest.OpenCells`): the
 *    HUD's prompt, and what the talk key opens when nobody is there to talk to.
 *  - **`buyItem`** asks the shopkeeper we stand by for one of an item, at the price the shop's card
 *    showed (`Shop.priceOf`); what we have left comes back in a PURSE that SPENT, and the item as any
 *    item put in our inventory does (ITEM_UPDATE INVENTORY: Items).
 *  - **`orderDrink`** asks the barkeep we stand by for a drink, at the price the tavern's card showed
 *    (design/mmo.md, *Taverns*); what we have left comes back in a PURSE that DRANK (with how long we are
 *    drunk for now: `drunkUntil`), and everyone in sight, us too, is told we drank it (a DRANK: whoever's
 *    `drunk.drankAt`, which their drinking is drawn from). How drunk anyone is comes on every update about
 *    them (`LocalPlayer.heardDrunk`, `OtherPlayers`).
 */
trait Gold { this: GameClient =>
  /** All our gold, as our zone's server last said. */
  @volatile var gold: Int = 0

  /** Each gain of gold as it was heard: the renderer reads it by number, each once. */
  val goldLog = new GoldLog

  // The gold lying on the ground in our sight, by its number in the zone
  private val piles = new ConcurrentHashMap[Integer, Gold.Pile]()

  /** Each pile seen to go, as it was heard: how much, who took it ([[Gold.TakenByUs]]...), where, when. */
  val goldGone = new GoldLog

  /** The gold lying on the ground in our sight. */
  def goldPiles: ConcurrentHashMap[Integer, Gold.Pile] = piles

  // The chests standing in our sight, as the zone's server last said each (a zone has one in each of its
  // lands at a time: design/mmo.md, *The chest*): replaced whole as it changes and never changed, so a frame
  // reads one array
  @volatile private var chestsSeen: Array[Gold.ChestSeen] = Gold.NoChests
  // The numbers of the chests of this zone we last heard opened, the newest `Gold.OpenedKept` of them (the
  // packet thread's): word of one of those that comes after is older word, and it is not taken as standing
  private val openedIds = new Array[Int](Gold.OpenedKept)
  private var openedCount = 0

  /** The last chest we saw opened, or null. */
  @volatile var chestOpened: Gold.Opened = _

  /** What the HUD says of the chest for a moment, or null. */
  @volatile var goldNotice: Gold.Notice = _

  /** The chest standing in our sight, or null: the nearest to us where more than one is (a land's each: two
    * lands' chests can both be in sight, never both on a screen, the map keeping their spots eighty cells
    * apart). Allocates nothing. */
  def chest: Gold.ChestSeen = {
    val cs = chestsSeen
    if (cs.length == 0) return null
    if (cs.length == 1) return cs(0)
    val at = getLocalPosition
    var best = cs(0)
    var bestSq = Long.MaxValue
    var i = 0
    while (i < cs.length) {
      val dx = (cs(i).x - at.getX).toLong
      val dy = (cs(i).y - at.getY).toLong
      val d = dx * dx + dy * dy
      if (d < bestSq) { bestSq = d; best = cs(i) }
      i += 1
    }
    best
  }

  /** Every chest standing in our sight (no copy: never changed once made). */
  def chests: Array[Gold.ChestSeen] = chestsSeen

  // The chest numbered `id` out of those in our sight, if it is among them (the packet thread's)
  private def dropChest(id: Int): Unit = {
    val cs = chestsSeen
    if (cs.exists(_.id == id)) chestsSeen = cs.filter(_.id != id)
  }

  private def heardOpened(id: Int): Boolean = {
    var i = 0
    val n = Math.min(openedCount, openedIds.length)
    while (i < n) { if (openedIds(i) == id) return true; i += 1 }
    false
  }

  /** GOLD from our zone's server: our purse, the chest in our sight, its opening, or a refusal. */
  private[game] def handleGold(packet: GoldPacket): Unit = {
    val now = System.currentTimeMillis()
    packet.getAction match {
      case GoldAction.PURSE =>
        if (!packet.getPlayerId.equals(localPlayerId)) return
        gold = Math.max(0, packet.getTotal)
        val amount = packet.getAmount
        if (amount > 0 && GoldSource.isGain(packet.getWord)) {
          goldLog.add(amount, packet.getWord, packet.getX, packet.getY, now)
          if (packet.getWord == GoldSource.GROUND) AudioManager.playCoins() else AudioManager.playTreasure()
          if (packet.getWord == GoldSource.CHEST) goldNotice = new Gold.Notice(Gold.Opened, amount, null, now)
        } else if (amount > 0 && packet.getWord == GoldSource.DROPPED) {
          // We died, and all we carried lies where we fell
          goldNotice = new Gold.Notice(Gold.Dropped, amount, null, now)
        } else if (packet.getWord == GoldSource.SPENT) {
          // Bought at a shop: what, and for how much (the item itself comes as an INVENTORY)
          goldNotice = new Gold.Notice(Gold.Bought, amount, null, now, ItemType.all.find(_.id == packet.getItem).orNull)
          AudioManager.playCoins()
        } else if (packet.getWord == GoldSource.HIRED) {
          // One of a town's people hired (Hires): what for, and who (the hireling comes in a HIRELING)
          heardHired(amount, packet.getLook, now)
        } else if (packet.getWord == GoldSource.ADOPTED) {
          // A pet bought at a shop (Pets): what for, and which (the pet itself comes in a PETS)
          heardAdopted(amount, packet.getPet, now)
        } else if (packet.getWord == GoldSource.STAKED) {
          // Gold into a tavern's pit's book (Pits): the book's word says what for
          AudioManager.playCoins()
        } else if (packet.getWord == GoldSource.DRANK) {
          // Poured at a tavern, and drunk: cheers. How long it leaves us drunk for, for the HUD's count (the
          // drinking itself is drawn from the DRANK everyone in sight is told, us too)
          val drink = Tavern.drinkOf(packet.getItem)
          goldNotice = new Gold.Notice(Gold.Drank, amount, null, now, drink = drink)
          if (packet.getDrunkMs > 0) drunkUntil = now + packet.getDrunkMs
          AudioManager.playCoins()
        }
      case GoldAction.PILE =>
        if (packet.getAmount > 0)
          piles.put(Integer.valueOf(packet.getPile),
            new Gold.Pile(packet.getPile, packet.getX, packet.getY, packet.getAmount, now - Math.max(0, packet.getTotal)))
      case GoldAction.TAKEN =>
        val pile = piles.remove(Integer.valueOf(packet.getPile))
        // Seen to go only if we had it in sight: where it lay, and who has it now
        if (pile != null) {
          val by = packet.getPlayerId
          val who: Byte =
            if (by.equals(localPlayerId)) Gold.TakenByUs
            else if (by.getMostSignificantBits == 0L && by.getLeastSignificantBits == 0L) Gold.TakenByNobody
            else Gold.TakenByAnother
          goldGone.add(pile.amount, who, pile.x, pile.y, now)
        }
      case GoldAction.CHEST =>
        // (A chest is numbered once in its zone: word of one told after its opening was said is older word)
        if (!heardOpened(packet.getChest)) {
          val seen = new Gold.ChestSeen(packet.getChest, packet.getX, packet.getY, Math.max(0, packet.getWord.toInt))
          chestsSeen = chestsSeen.filter(_.id != seen.id) :+ seen
        }
      case GoldAction.OPENED =>
        if (!heardOpened(packet.getChest)) {
          openedIds(openedCount % openedIds.length) = packet.getChest
          openedCount += 1
        }
        dropChest(packet.getChest)
        val ours = packet.getPlayerId.equals(localPlayerId)
        chestOpened = new Gold.Opened(packet.getChest, packet.getX, packet.getY, now, ours)
        if (!ours) {
          // Someone else's: said, with their name if we know them
          val who = players.get(packet.getPlayerId)
          goldNotice = new Gold.Notice(Gold.OpenedByOther, packet.getAmount, if (who != null) who.getName else null, now)
        }
      case GoldAction.REFUSED =>
        if (!packet.getPlayerId.equals(localPlayerId)) return
        packet.getWord match {
          case ChestRefusal.GUARDED => goldNotice = new Gold.Notice(Gold.Guarded, 0, null, now)
          case ChestRefusal.TOO_FAR => goldNotice = new Gold.Notice(Gold.TooFar, 0, null, now)
          case ChestRefusal.GONE =>
            // Opened by someone else as we asked: it is gone
            dropChest(packet.getChest)
          case _ =>
        }
      case GoldAction.BUY_REFUSED =>
        if (!packet.getPlayerId.equals(localPlayerId)) return
        val item = ItemType.all.find(_.id == packet.getItem).orNull
        packet.getWord match {
          case ShopRefusal.POOR => goldNotice = new Gold.Notice(Gold.Poor, Shop.priceOf(item), null, now, item)
          case ShopRefusal.FULL => goldNotice = new Gold.Notice(Gold.Full, 0, null, now, item)
          case ShopRefusal.TOO_FAR => goldNotice = new Gold.Notice(Gold.NotByAKeeper, 0, null, now, item)
          case ShopRefusal.PRICE => goldNotice = new Gold.Notice(Gold.PriceChanged, 0, null, now, item)
          case _ => // dead, or an item no shop sells: nothing the player could mend
        }
      case GoldAction.DRANK =>
        // Someone in sight (or we) just drank, standing where they are: drawn drinking from now (Taverns)
        if (packet.getPlayerId.equals(localPlayerId)) drunk.drankAt = now
        else {
          val who = players.get(packet.getPlayerId)
          if (who != null) who.drunk.drankAt = now
        }
      case GoldAction.DRINK_REFUSED =>
        if (!packet.getPlayerId.equals(localPlayerId)) return
        val drink = Tavern.drinkOf(packet.getItem)
        val barkeep = barkeepInReach
        val who = if (barkeep != null && barkeep.who != null) I18n.npcName(barkeep.who) else null
        packet.getWord match {
          case ShopRefusal.POOR =>
            goldNotice = new Gold.Notice(Gold.Poor, if (drink != null) drink.price else 0, null, now, drink = drink)
          case ShopRefusal.HAD_ENOUGH => goldNotice = new Gold.Notice(Gold.HadEnough, 0, who, now, drink = drink)
          case ShopRefusal.TOO_FAR => goldNotice = new Gold.Notice(Gold.NotByABarkeep, 0, null, now, drink = drink)
          case ShopRefusal.PRICE => goldNotice = new Gold.Notice(Gold.PriceChanged, 0, null, now, drink = drink)
          case _ => // dead, or a drink no tavern pours: nothing the player could mend
        }
      case GoldAction.HIRELING | GoldAction.HIRE_REFUSED => handleHire(packet)
      case GoldAction.PETS | GoldAction.ADOPT_REFUSED => handlePets(packet)
      case _ => // what a client asks: nothing a server says
    }
  }

  /** The shopkeeper we stand near enough to buy from (whoever of the zone's people we would talk to, if
    * they keep a shop: design/mmo.md, *Shops*), or null. Allocates nothing. */
  def shopkeeperInReach: Npc = {
    val n = npcInReach
    if (n != null && n.who != null && n.who.keepsShop) n else null
  }

  /**
   * Ask the shopkeeper we stand by for one of `item`, at the price its card shows (Shop.priceOf):
   * whether there was a shopkeeper to ask. Without the gold, or with no room for it, nothing is sent and
   * the HUD says why: the server would say the same.
   */
  def buyItem(item: ItemType): Boolean = {
    if (item == null || !Shop.sells(item) || localPlayerId == null || shopkeeperInReach == null) return false
    val price = Shop.priceOf(item)
    val now = System.currentTimeMillis()
    if (gold < price) goldNotice = new Gold.Notice(Gold.Poor, price, null, now, item)
    else if (isInventoryFull) goldNotice = new Gold.Notice(Gold.Full, 0, null, now, item)
    else send(GoldPacket.buy(sequenceNumber.getAndIncrement(), localPlayerId, item.id, price))
    true
  }

  /** The barkeep we stand near enough to order from (whoever of the zone's people we would talk to, if they
    * keep a tavern: design/mmo.md, *Taverns*), or null. Allocates nothing. */
  def barkeepInReach: Npc = {
    val n = npcInReach
    if (n != null && n.who != null && n.who.keepsTavern) n else null
  }

  /** How many drinks are in us at `nowMs` (the system's clock: a frame's time), as far as we know (the time the
    * server said, over `Tavern.MsPerDrink`, up): 0 sober or not known. */
  def drinksInUs(nowMs: Long): Int = {
    val until = drunkUntil
    if (until <= 0L || drunkLevel == Tavern.Sober) 0 else Tavern.drinksIn(until - nowMs)
  }

  /** Have we had all a barkeep pours anyone (`Tavern.MostDrinks`) at `nowMs`, as far as we know? */
  def hadEnough(nowMs: Long): Boolean = drinksInUs(nowMs) >= Tavern.MostDrinks

  /**
   * Ask the barkeep we stand by for one of `drink`, at the price its card shows: whether there was a barkeep
   * to ask. Without the gold nothing is sent and the HUD says why, and nor once we know we have had enough:
   * the server would say the same.
   */
  def orderDrink(drink: Drink): Boolean = {
    if (drink == null || Tavern.drinkOf(drink.id) == null || localPlayerId == null) return false
    val barkeep = barkeepInReach
    if (barkeep == null) return false
    val now = System.currentTimeMillis()
    if (gold < drink.price) goldNotice = new Gold.Notice(Gold.Poor, drink.price, null, now, drink = drink)
    else if (hadEnough(now)) goldNotice = new Gold.Notice(Gold.HadEnough, 0, if (barkeep.who != null) I18n.npcName(barkeep.who) else null,
      now, drink = drink)
    else send(GoldPacket.drink(sequenceNumber.getAndIncrement(), localPlayerId, drink.id, drink.price))
    true
  }

  /** The chest, if we could open it now: it stands within `Chest.OpenCells` of us, and we are alive
    * and placed in the world; else null. Allocates nothing. */
  def chestInReach: Gold.ChestSeen = {
    val cs = chestsSeen
    if (cs.length == 0 || !isMmoMode || getIsDead || !isPlaced || inNeitherZone) return null
    val at = getLocalPosition
    var i = 0
    while (i < cs.length) {
      if (Chest.inReach(cs(i).x, cs(i).y, at.getX, at.getY)) return cs(i)
      i += 1
    }
    null
  }

  /**
   * Ask our zone's server to open the chest we stand by: whether there was one to ask about. With a
   * guard of it alive nothing is sent, the HUD says why: the server would say the same.
   */
  def openChest(): Boolean = {
    val c = chestInReach
    if (c == null || localPlayerId == null) return false
    if (c.guards > 0) goldNotice = new Gold.Notice(Gold.Guarded, c.guards, null, System.currentTimeMillis())
    else send(GoldPacket.open(sequenceNumber.getAndIncrement(), localPlayerId, c.id))
    true
  }

  /** In a world told by range, the server has us in another sight cell: a chest it no longer reaches
    * is forgotten, and the gold lying where it no longer reaches, as the server will say them again
    * when it does (InSight). */
  private[game] def forgetChestOutOfSight(cell: Int): Unit = {
    val cs = chestsSeen
    if (cs.exists(c => !Sight.sees(cell, Sight.cellOf(c.x, c.y)))) chestsSeen = cs.filter(c => Sight.sees(cell, Sight.cellOf(c.x, c.y)))
    if (!piles.isEmpty) {
      val it = piles.values().iterator()
      while (it.hasNext) {
        val p = it.next()
        if (!Sight.sees(cell, Sight.cellOf(p.x, p.y))) it.remove()
      }
    }
  }

  /** Out of a zone of the MMO's world through a gate (ZoneChange): its chest and the gold on its
    * ground are forgotten with it, and the next zone numbers its own. Our gold is kept, for the next
    * zone to say again. */
  private[game] def forgetChest(): Unit = {
    chestsSeen = Gold.NoChests
    chestOpened = null
    openedCount = 0
    piles.clear()
  }

  /** Nothing of gold: a new match, the world gone into afresh, back in the lobby browser. */
  private[game] def forgetGold(): Unit = {
    gold = 0
    goldNotice = null
    forgetChest()
  }
}

object Gold {
  // What a notice is of
  final val Opened: Byte = 0
  final val OpenedByOther: Byte = 1
  final val Guarded: Byte = 2
  final val TooFar: Byte = 3
  final val Dropped: Byte = 4
  // A shop's (design/mmo.md, *Shops*): bought, and why not
  final val Bought: Byte = 5
  final val Poor: Byte = 6
  final val Full: Byte = 7
  final val NotByAKeeper: Byte = 8
  final val PriceChanged: Byte = 9
  // A tavern's (design/mmo.md, *Taverns*): poured and drunk, and why not
  final val Drank: Byte = 10
  final val HadEnough: Byte = 11
  final val NotByABarkeep: Byte = 12
  // A hire's (design/mmo.md, *Hirelings*): hired, the hire over, and why not. `who` is the look's name
  final val Hired: Byte = 13
  final val HireFell: Byte = 14
  final val HireOver: Byte = 15
  final val Dismissed: Byte = 16
  final val PartyFull: Byte = 17
  final val NotForHire: Byte = 18
  final val NotByTownsperson: Byte = 19
  final val HirePoor: Byte = 20
  // A party of players (Fellows: design/mmo.md, *Parties*), `who` the name it is about
  final val PartyAsked: Byte = 21
  final val PartyAskSent: Byte = 22
  final val PartyJoined: Byte = 23
  final val PartyYouJoined: Byte = 24
  final val PartyLeft: Byte = 25
  final val PartyPutOut: Byte = 26
  final val PartyYouPutOut: Byte = 27
  final val PartyDeclined: Byte = 28
  final val PartyLeads: Byte = 29
  final val PartyTooFar: Byte = 30
  final val PartyInAParty: Byte = 31
  final val PartyIsFull: Byte = 32
  final val PartyNotLeader: Byte = 33
  final val PartyNoAsk: Byte = 34
  final val PartyAlready: Byte = 35
  final val PartyNobody: Byte = 36
  final val PartyNotHere: Byte = 37
  final val PartyYouLeft: Byte = 38
  // A pet's (Pets: design/mmo.md, *Pets*), `who` the pet's name: adopted, let go, and why not
  final val Adopted: Byte = 39
  final val PetPoor: Byte = 40
  final val PetsFull: Byte = 41
  final val PetNotSoldHere: Byte = 42
  final val PetLetGo: Byte = 43

  // Who took a pile seen to go (`goldGone`'s source)
  final val TakenByUs: Byte = 0
  final val TakenByAnother: Byte = 1
  final val TakenByNobody: Byte = 2

  /** A pile from this much up is worth saying the sum of, over where it lies. */
  final val SumFrom = 50

  /** Gold lying on the ground in our sight: its number in the zone, its cell, how much, and when it
    * fell (System.currentTimeMillis, worked back from how long ago the server said). `label` is its
    * sum as it is written over a big one, made here so the renderer makes nothing. */
  final class Pile(val id: Int, val x: Int, val y: Int, val amount: Int, val fellAtMs: Long) {
    val label: String = if (amount >= SumFrom) grouped(amount) else null
  }

  /** A count of gold as it is written: its thousands apart (12,450). */
  def grouped(n: Int): String = {
    val digits = Math.max(0, n).toString
    if (digits.length <= 3) return digits
    val sb = new java.lang.StringBuilder(digits.length + digits.length / 3)
    val first = digits.length % 3
    if (first > 0) sb.append(digits, 0, first)
    var i = first
    while (i < digits.length) {
      if (sb.length > 0) sb.append(',')
      sb.append(digits, i, i + 3)
      i += 3
    }
    sb.toString
  }

  /** How long the HUD says a notice. */
  val NoticeMs = 4000L

  private val NoChests: Array[ChestSeen] = Array.empty
  /** How many of a zone's chests' openings are remembered, so that older word of one is not taken as it
    * standing: a zone has five standing at the most, and one opened is five minutes gone. */
  val OpenedKept = 16

  /** A chest of the zone's as we were last told of it: its number in the zone, the cell it stands on, and
    * how many of its guards are alive. */
  final class ChestSeen(val id: Int, val x: Int, val y: Int, val guards: Int)

  /** A chest seen opened: which, where, when (System.currentTimeMillis), and whether by us. */
  final class Opened(val id: Int, val x: Int, val y: Int, val atMs: Long, val ours: Boolean)

  /** What the HUD says of the chest, a shop or a tavern: what happened, how much gold or how many guards, who
    * (or null), when, and the item bought or asked for, or the drink (or null). */
  final class Notice(val kind: Byte, val amount: Int, val who: String, val atMs: Long, val item: ItemType = null,
                     val drink: Drink = null) {
    /** A refusal or a loss, said in the berry of one; anything else is news. */
    def refusal: Boolean = kind == Guarded || kind == TooFar || kind == Dropped || kind == Poor || kind == Full ||
      kind == NotByAKeeper || kind == PriceChanged || kind == HadEnough || kind == NotByABarkeep ||
      kind == HireFell || kind == PartyFull || kind == NotForHire || kind == NotByTownsperson || kind == HirePoor ||
      kind == PartyYouPutOut || kind == PartyDeclined || (kind >= PartyTooFar && kind <= PartyNotHere) ||
      kind == PetPoor || kind == PetsFull || kind == PetNotSoldHere

    // A player's name, or "someone" (a word that names nobody)
    private def name: String = if (who != null && who.nonEmpty) who else Messages.t("Someone")

    private def itemName: String =
      if (item != null) I18n.itemName(item) else if (drink != null) I18n.drinkName(drink) else ""

    def text: String = kind match {
      case Opened => Messages.t("Chest opened: +{0} gold", Integer.valueOf(amount))
      case OpenedByOther =>
        if (who != null) Messages.t("{0} opened the chest", who) else Messages.t("The chest has been opened")
      case Guarded => Messages.t("The chest is guarded: defeat its guards first")
      case TooFar => Messages.t("Too far from the chest")
      case Dropped => Messages.t("You dropped {0} gold", Integer.valueOf(amount))
      case Bought => Messages.t("Bought a {0} for {1} gold", itemName, Integer.valueOf(amount))
      case Poor => Messages.t("Not enough gold: a {0} costs {1}", itemName, Integer.valueOf(amount))
      case Full => Messages.t("Inventory full: use an item to make room")
      case NotByAKeeper => Messages.t("Too far from the shopkeeper")
      case PriceChanged => Messages.t("The prices have changed: have another look")
      case Drank => Messages.t("Cheers! A {0} for {1} gold", itemName, Integer.valueOf(amount))
      case HadEnough =>
        // (A typographic apostrophe: MessageFormat takes a plain one for a quote)
        if (who != null) Messages.t("{0} won’t pour you another: you’ve had enough", who)
        else Messages.t("You’ve had enough for now")
      case NotByABarkeep => Messages.t("Too far from the barkeep")
      case Hired =>
        if (who != null) Messages.t("Hired the {0} for {1} gold: with you for an hour", who, Integer.valueOf(amount))
        else Messages.t("Hired for {0} gold: with you for an hour", Integer.valueOf(amount))
      case HireFell => if (who != null) Messages.t("Your {0} fell: the hire is over", who) else Messages.t("Your hireling fell: the hire is over")
      case HireOver => if (who != null) Messages.t("Your {0}’s hour is up", who) else Messages.t("Your hireling’s hour is up")
      case Dismissed => if (who != null) Messages.t("You let your {0} go", who) else Messages.t("You let your hireling go")
      // (`amount` is how many may walk with anyone)
      case PartyFull => Messages.t("{0} hirelings walk with you already: let one go first", Integer.valueOf(amount))
      case NotForHire => Messages.t("The town wants you: nobody here will work for you")
      case NotByTownsperson => Messages.t("Too far from them to hire")
      case HirePoor => Messages.t("Not enough gold: a hire costs {0}", Integer.valueOf(amount))
      // A party of players: `who` is the player it is about, `amount` how many a party holds
      case PartyAsked => Messages.t("{0} asks you to join their party: P to answer", name)
      case PartyAskSent => Messages.t("Asked {0} to join your party", name)
      case PartyJoined => Messages.t("{0} joined your party", name)
      case PartyYouJoined => Messages.t("You joined {0}’s party", name)
      case PartyLeft => Messages.t("{0} left your party", name)
      case PartyPutOut => Messages.t("{0} was put out of the party", name)
      case PartyYouPutOut => Messages.t("You were put out of the party")
      case PartyDeclined => Messages.t("{0} said no to your party", name)
      case PartyLeads => Messages.t("You lead the party now")
      case PartyTooFar => Messages.t("Too far from {0} to ask them", name)
      case PartyInAParty => Messages.t("{0} is in a party already", name)
      case PartyIsFull => Messages.t("A party holds {0} at most", Integer.valueOf(amount))
      case PartyNotLeader => Messages.t("Only the party’s leader can do that")
      case PartyNoAsk => Messages.t("That ask has run out")
      case PartyAlready => Messages.t("{0} is in your party already", name)
      case PartyNobody => Messages.t("There is nobody there to ask")
      case PartyNotHere => Messages.t("Parties can’t be made here")
      case PartyYouLeft => Messages.t("You left the party")
      // A pet: `who` is its name, `amount` what it cost or how many may follow anyone
      case Adopted =>
        if (who != null) Messages.t("Adopted a {0} for {1} gold!", who, Integer.valueOf(amount))
        else Messages.t("Adopted a pet for {0} gold!", Integer.valueOf(amount))
      case PetPoor => Messages.t("Not enough gold: a pet costs {0}", Integer.valueOf(amount))
      case PetsFull => Messages.t("{0} pets follow you already: let one go first", Integer.valueOf(amount))
      case PetNotSoldHere => Messages.t("That pet is sold in another town")
      case PetLetGo => if (who != null) Messages.t("Said goodbye to your {0}", who) else Messages.t("Said goodbye to your pet")
      case _ => ""
    }
  }
}
