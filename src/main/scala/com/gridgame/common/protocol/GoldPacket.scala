package com.gridgame.common.protocol

import java.util.UUID

/** What a GOLD packet says or asks (design/mmo.md, *Gold*, *The chest*). */
object GoldAction {
  /** Server -> the player whose purse it is: how much gold they have now, how much of it they just
    * earned, from what ([[GoldSource]]) and where. */
  val PURSE: Byte = 0
  /** Server -> whoever is in sight of it: the zone's chest stands here, with so many of its guards
    * alive. Said again as that number changes. */
  val CHEST: Byte = 1
  /** Server -> whoever is in sight of it, and whoever opened it: the chest has been opened and is
    * gone. The packet's player is who opened it; its amount, what was in it. */
  val OPENED: Byte = 2
  /** Client -> its zone's server: open this chest, which the player stands by. */
  val OPEN: Byte = 3
  /** Server -> the player whose request it refused, and why ([[ChestRefusal]]). */
  val REFUSED: Byte = 4
  /** Server -> whoever is in sight of it: gold lies on the ground here (a mob dropped it as it died,
    * or a player did), so much of it, fallen so long ago. Whoever walks over it first has it. */
  val PILE: Byte = 5
  /** Server -> whoever is in sight of it, and whoever took it: that gold is off the ground. The
    * packet's player is who took it, or nobody: it lay too long. */
  val TAKEN: Byte = 6
  /** Client -> its zone's server: sell me one of this item (its id), for the price I was shown, from the
    * shopkeeper I stand by (design/mmo.md, *Shops*). Bought, the server says so with a PURSE that SPENT,
    * and the item comes as any item given back does (ITEM_UPDATE INVENTORY). */
  val BUY: Byte = 7
  /** Server -> the player whose BUY it refused, and why ([[ShopRefusal]]). */
  val BUY_REFUSED: Byte = 8
  /** Client -> its zone's server: pour me one of this drink (its id), for the price I was shown, from the
    * barkeep I stand by, and I drink it there and then (design/mmo.md, *Taverns*). Poured, the server says so
    * with a PURSE that DRANK, and everyone in sight sees it drunk (a DRANK). */
  val DRINK: Byte = 9
  /** Server -> whoever is in sight of them, the drinker too: the packet's player has just drunk the drink at
    * [39] where they stand, and is now so drunk ([22], `Tavern`'s level) for so long ([40-43]). */
  val DRANK: Byte = 10
  /** Server -> the player whose DRINK it refused, and why ([[ShopRefusal]]: HAD_ENOUGH among them). */
  val DRINK_REFUSED: Byte = 11
  /** Client -> its zone's server: hire the townsperson [44-59], whom I stand by, for the price I was shown
    * (design/mmo.md, *Hirelings*). Hired, the server says so with a PURSE that HIRED, and a HIRELING. */
  val HIRE: Byte = 12
  /** Server -> the player whose HIRE it refused, and why ([[ShopRefusal]]: PARTY_FULL and WANTED among
    * them), [44-59] the townsperson they asked for. */
  val HIRE_REFUSED: Byte = 13
  /** Server -> the hirer alone: one of their hirelings as the hire stands ([22] what changed, [[HireChange]];
    * [39] the look they wear, a character's id; [40-43] how long the hire has left, in ms; [44-59] the id they go
    * by in this zone, zero once the hire is over; [60] their place in the hirer's party, `Hireling.isPlace`). */
  val HIRELING: Byte = 14
  /** Client -> its zone's server: let the hireling in [60]'s place of my party go, wherever I am; the hire is
    * over. */
  val DISMISS: Byte = 15
  /** Client -> its zone's server: sell me the pet [39], for the price I was shown, from the shopkeeper I stand by
    * (design/mmo.md, *Pets*). Bought, the server says so with a PURSE that ADOPTED, and a PETS to whoever is in
    * sight of me, me too. */
  val ADOPT: Byte = 16
  /** Server -> the player whose ADOPT it refused, and why ([[ShopRefusal]]: PETS_FULL among them), [39] the pet. */
  val ADOPT_REFUSED: Byte = 17
  /** Server -> the packet's player and whoever is in sight of them: the pets following them ([61-63], a pet's id a
    * place, 0 for an empty one), what changed ([22], [[PetChange]]), which place ([60]) and which pet ([39]), and
    * where they stand ([35-38]). Said as it changes, to whoever they come into sight of, and again now and then
    * with who they are (design/mmo.md, *Told only what is near*). */
  val PETS: Byte = 18
  /** Client -> its zone's server: let the pet in [60]'s place of mine go, wherever I am. */
  val LET_GO: Byte = 19

  def isOne(action: Byte): Boolean = action >= PURSE && action <= LET_GO

  /** What a client may send. */
  def isRequest(action: Byte): Boolean =
    action == OPEN || action == BUY || action == DRINK || action == HIRE || action == DISMISS || action == ADOPT ||
      action == LET_GO
}

/** What a PETS says changed (design/mmo.md, *Pets*). */
object PetChange {
  /** Nothing: the pets as they stand, told to whoever they come into sight of, again now and then, and to their
    * owner as they arrive through a gate or a door. */
  val SYNC: Byte = 0
  /** Bought just now, into [60]'s place: [39]. */
  val ADOPTED: Byte = 1
  /** Let go just now, from [60]'s place: [39] was there. */
  val LET_GO: Byte = 2

  def isOne(change: Byte): Boolean = change >= SYNC && change <= LET_GO

  def nameOf(change: Byte): String = change match {
    case SYNC => "sync"
    case ADOPTED => "adopted"
    case LET_GO => "let go"
    case _ => "unknown"
  }
}

/** What a HIRELING says changed (design/mmo.md, *Hirelings*). */
object HireChange {
  /** Nothing: the hire as it stands, told again to an arrival through a gate or a door. */
  val SYNC: Byte = 0
  /** Hired just now. */
  val HIRED: Byte = 1
  /** Killed: the hire is over. */
  val FELL: Byte = 2
  /** The hour is up: the hire is over, and they have gone home. */
  val EXPIRED: Byte = 3
  /** Let go by their hirer: the hire is over. */
  val DISMISSED: Byte = 4

  def isOne(change: Byte): Boolean = change >= SYNC && change <= DISMISSED

  /** Is the hire over after a HIRELING that says this? */
  def isOver(change: Byte): Boolean = change == FELL || change == EXPIRED || change == DISMISSED

  def nameOf(change: Byte): String = change match {
    case SYNC => "sync"
    case HIRED => "hired"
    case FELL => "fell"
    case EXPIRED => "expired"
    case DISMISSED => "dismissed"
    case _ => "unknown"
  }
}

/** What a PURSE is the news of: where its gold came from, or went. A client says each differently,
  * and nothing of a purse it is only being told again. */
object GoldSource {
  /** Nothing earned: the purse as it stands, told to an arrival. */
  val SYNC: Byte = 0
  /** The player picked it up off the ground: what a mob dropped as it died, or a player did. */
  val GROUND: Byte = 1
  /** A quest handed in paid it. */
  val QUEST: Byte = 2
  /** It was in the chest the player opened. */
  val CHEST: Byte = 3
  /** The player died and dropped all they had: the packet's amount is how much fell, and the purse is empty. */
  val DROPPED: Byte = 4
  /** The player bought something at a shop: the packet's amount is what it cost, its item what it was,
    * and where is the shopkeeper's cell (design/mmo.md, *Shops*). */
  val SPENT: Byte = 5
  /** The player bought a drink at a tavern and drank it: the packet's amount is what it cost, its item the
    * drink (a `Drink`'s id), where the barkeep's cell, and [40-43] how long they are drunk for now
    * (design/mmo.md, *Taverns*). */
  val DRANK: Byte = 6
  /** The player hired one of a town's people: the packet's amount is what it cost, its item the look they
    * wear (a character's id), and where the townsperson's cell (design/mmo.md, *Hirelings*). */
  val HIRED: Byte = 7
  /** The player put gold into the pit's book of a tavern: a stake, or the gold behind odds they offered
    * (design/mmo.md, *The tavern's pit*). The packet's amount is how much, and where the player stood. */
  val STAKED: Byte = 8
  /** The pit's book paid the player: their stakes back with what they won, or what was left of an offer, or
    * everything back from a bout with no winner. The packet's amount is how much, and where they stand. */
  val BOOK: Byte = 9
  /** The player bought a pet at a shop: the packet's amount is what it cost, its item the pet (a `PetDef`'s id),
    * and where the shopkeeper's cell (design/mmo.md, *Pets*). */
  val ADOPTED: Byte = 10

  def isOne(source: Byte): Boolean = source >= SYNC && source <= ADOPTED

  /** Did the purse grow by the packet's amount? */
  def isGain(source: Byte): Boolean = source == GROUND || source == QUEST || source == CHEST || source == BOOK
}

/** Why the server refused to open a chest. */
object ChestRefusal {
  /** The player isn't standing by it. */
  val TOO_FAR: Byte = 0
  /** One or more of its guards is alive. */
  val GUARDED: Byte = 1
  /** No such chest: opened already, by someone else. */
  val GONE: Byte = 2
  /** The player is dead. */
  val DEAD: Byte = 3

  def nameOf(why: Byte): String = why match {
    case TOO_FAR => "too far from it"
    case GUARDED => "guarded"
    case DEAD => "dead"
    case _ => "no such chest"
  }
}

/** Why the server refused to sell something at a shop (design/mmo.md, *Shops*), to pour a drink at a
  * tavern (*Taverns*: its barkeep is the keeper, a drink the thing sold), or to have one of a town's people
  * hired (*Hirelings*: the townsperson the keeper, their hour the thing sold). */
object ShopRefusal {
  /** The player stands by no shopkeeper of this zone (none here, or too far from them); for a drink, by no
    * barkeep. */
  val TOO_FAR: Byte = 0
  /** No shop sells that. */
  val NOT_SOLD: Byte = 1
  /** The player hasn't the gold. */
  val POOR: Byte = 2
  /** The player carries as many items as anyone may (Constants.MAX_INVENTORY_SIZE). */
  val FULL: Byte = 3
  /** The player is dead. */
  val DEAD: Byte = 4
  /** It isn't the price the player was shown (their client's prices aren't the server's): nothing is
    * charged that the player didn't agree to. */
  val PRICE: Byte = 5
  /** A drink: the player has had as many as a barkeep pours anyone at once (`Tavern.MostDrinks`), and gets
    * no more until one wears off. */
  val HAD_ENOUGH: Byte = 6
  /** A hire: as many walk with the player for hire already as walk with anyone (Hireling.MostAtOnce:
    * design/mmo.md, *Hirelings*). */
  val PARTY_FULL: Byte = 7
  /** A hire: the town wants the player, and none of its people will work for them. */
  val WANTED: Byte = 8
  /** A pet: as many follow the player already as follow anyone (Pet.MostAtOnce: design/mmo.md, *Pets*). */
  val PETS_FULL: Byte = 9

  def isOne(why: Byte): Boolean = why >= TOO_FAR && why <= PETS_FULL

  def nameOf(why: Byte): String = why match {
    case TOO_FAR => "by no shopkeeper"
    case NOT_SOLD => "not sold"
    case POOR => "not enough gold"
    case FULL => "inventory full"
    case DEAD => "dead"
    case PRICE => "not the price shown"
    case HAD_ENOUGH => "had enough"
    case PARTY_FULL => "as many hired as walk with anyone"
    case WANTED => "wanted by the town"
    case PETS_FULL => "as many pets as follow anyone"
    case _ => "unknown"
  }
}

/**
 * Gold in the MMO's world (design/mmo.md, *Gold*, *The chest*, *Shops*, *Taverns*, *Hirelings*, *Pets*): the server's
 * word on a player's purse, to that player alone; gold lying on the ground and its taking, and where the zone's
 * chest stands and its opening, to whoever is in sight of them; a client asking to open the chest, to buy
 * something at a shop, to be poured a drink at a tavern or to hire one of a town's people (and to let them go),
 * and the server refusing; a drink drunk, to whoever is in sight of the drinker; a hireling as their hire
 * stands, to their hirer alone; a pet bought at a shop or let go; and the pets following a player, to them and
 * whoever is in sight of them. By TCP (a PETS that says who someone in sight is again, by datagram too).
 *
 * {{{
 * [21]     action (GoldAction)
 * [22]     PURSE: what the gold came from, or went to (GoldSource); CHEST: how many of its guards are
 *          alive; REFUSED: why (ChestRefusal); BUY_REFUSED, DRINK_REFUSED, HIRE_REFUSED: why (ShopRefusal);
 *          DRANK: how drunk the drinker is now (Tavern's level); HIRELING: what changed (HireChange);
 *          ADOPT_REFUSED: why (ShopRefusal); PETS: what changed (PetChange)
 * [23-26]  CHEST, OPENED, OPEN, REFUSED: the chest's number in its zone; PILE, TAKEN: the pile's
 * [27-30]  PURSE: all the player's gold now; PILE: how long ago it fell, in ms; BUY, DRINK, HIRE, ADOPT: the price
 *          the player was shown
 * [31-34]  PURSE: how much of it was just earned, dropped or spent; OPENED: how much was in the chest;
 *          PILE, TAKEN: how much lies there, or lay
 * [35-36]  PURSE: where it was earned, dropped or spent (the gold lay, the giver stands, the chest stood,
 * [37-38]  the player fell, the shopkeeper or the barkeep stands); CHEST, OPENED, PILE, TAKEN: where it
 *          stands or lies; DRANK, PETS: where the drinker or the pets' owner stands (x, then y)
 * [39]     BUY, BUY_REFUSED, a PURSE that SPENT: the item (its ItemType id); DRINK, DRINK_REFUSED, DRANK,
 *          a PURSE that DRANK: the drink (a Drink's id); HIRELING, a PURSE that HIRED: the look the hireling
 *          wears (a character's id); ADOPT, ADOPT_REFUSED, a PURSE that ADOPTED: the pet (a PetDef's id); PETS:
 *          the pet that changed
 * [40-43]  DRANK, a PURSE that DRANK: how long the drinker is drunk for now, in ms; HIRELING: how long the
 *          hire has left, in ms
 * [44-59]  HIRE, HIRE_REFUSED: the townsperson asked for; HIRELING: the id the hireling goes by in this zone
 *          (zero once the hire is over); zero otherwise
 * [60]     HIRELING, DISMISS: the hireling's place in their hirer's party (0 to Hireling.MostAtOnce - 1);
 *          PETS, LET_GO: the pet's place (0 to Pet.MostAtOnce - 1); zero otherwise
 * [61-63]  PETS: the pets following the packet's player, a place a byte (a PetDef's id, 0 for an empty place:
 *          Pet.pack); zero otherwise
 * }}}
 */
class GoldPacket(
    sequenceNumber: Int,
    playerId: UUID,
    timestamp: Int,
    val action: Byte,
    val word: Byte = 0,
    val chest: Int = 0,
    val total: Int = 0,
    val amount: Int = 0,
    val x: Int = 0,
    val y: Int = 0,
    val item: Byte = 0,
    val drunkMs: Int = 0,
    val who: UUID = null,
    val place: Byte = 0,
    val pets: Int = 0
) extends Packet(PacketType.GOLD, sequenceNumber, playerId, timestamp) {

  def getAction: Byte = action
  /** On a PURSE, what the gold was earned from (GoldSource); on a CHEST, how many of its guards are
    * alive; on a REFUSED, why (ChestRefusal). */
  def getWord: Byte = word
  /** The chest's number in its zone: a zone numbers its chests from one, so a new one is told from
    * the one that stood before it. On a PILE or a TAKEN, the pile's number, which is its own count. */
  def getChest: Int = chest
  /** On a PILE or a TAKEN, the pile's number in its zone. */
  def getPile: Int = chest
  /** On a PURSE, all the player's gold; on a PILE, how long ago it fell, in ms. */
  def getTotal: Int = total
  /** On a PURSE, how much was just earned or dropped; on an OPENED, how much the chest held; on a PILE
    * or a TAKEN, how much lies there or lay. */
  def getAmount: Int = amount
  def getX: Int = x
  def getY: Int = y
  /** On a BUY, a BUY_REFUSED or a PURSE that SPENT: the item (its ItemType id); on a DRINK, a DRINK_REFUSED,
    * a DRANK or a PURSE that DRANK, the drink (a Drink's id). */
  def getItem: Byte = item
  /** On a BUY or a DRINK, the price the player was shown. */
  def getPrice: Int = total
  /** On a DRANK or a PURSE that DRANK: how long the drinker is drunk for now, in ms. */
  def getDrunkMs: Int = drunkMs
  /** On a HIRELING: how long the hire has left, in ms. */
  def getHireMs: Int = drunkMs
  /** On a HIRELING or a PURSE that HIRED: the look the hireling wears (a character's id). */
  def getLook: Byte = item
  /** On a HIRE or a HIRE_REFUSED: the townsperson asked for; on a HIRELING, the id the hireling goes by in this
    * zone. Null for none. */
  def getWho: UUID = who
  /** On a HIRELING or a DISMISS: the hireling's place in their hirer's party (Hireling.isPlace holds for a good
    * one: a client's is held to it). */
  def getPlace: Int = place
  /** On a PETS: the pets following the packet's player, packed a place a byte (Pet.pack: Pet.unpack reads them). */
  def getPets: Int = pets
  /** On an ADOPT, an ADOPT_REFUSED, a PETS or a PURSE that ADOPTED: the pet (a PetDef's id). */
  def getPet: Byte = item

  override def serialize(): Array[Byte] = {
    val buffer = SerializeUtil.acquireBuffer()

    // [0] Packet Type
    buffer.put(packetType.id)

    // [1-4] Sequence Number
    buffer.putInt(sequenceNumber)

    // [5-20] Player ID (UUID)
    buffer.putLong(playerId.getMostSignificantBits)
    buffer.putLong(playerId.getLeastSignificantBits)

    // [21] Action, [22] its word, [23-26] the chest, [27-30] the purse, [31-34] the amount, [35-38] where
    buffer.put(action)
    buffer.put(word)
    buffer.putInt(chest)
    buffer.putInt(total)
    buffer.putInt(amount)
    buffer.putShort(Math.max(0, Math.min(0xFFFF, x)).toShort)
    buffer.putShort(Math.max(0, Math.min(0xFFFF, y)).toShort)

    // [39] the item bought, asked for or refused (or the drink)
    buffer.put(item)

    // [40-43] how long a drinker is drunk for now (or a hire has left)
    buffer.putInt(drunkMs)

    // [44-59] the townsperson asked for, or the hireling
    buffer.putLong(if (who != null) who.getMostSignificantBits else 0L)
    buffer.putLong(if (who != null) who.getLeastSignificantBits else 0L)

    // [60] the hireling's place in their hirer's party
    buffer.put(place)

    // [61-63] a player's pets, a place a byte
    buffer.put(((pets >>> 16) & 0xFF).toByte)
    buffer.put(((pets >>> 8) & 0xFF).toByte)
    buffer.put((pets & 0xFF).toByte)

    buffer.array().clone()
  }

  override def toString: String = action match {
    case GoldAction.PURSE =>
      if (word == GoldSource.SPENT) s"GoldPacket{PURSE $total (-$amount for item $item) at ($x,$y)}"
      else if (word == GoldSource.DRANK) s"GoldPacket{PURSE $total (-$amount for drink $item, drunk ${drunkMs}ms) at ($x,$y)}"
      else if (word == GoldSource.HIRED) s"GoldPacket{PURSE $total (-$amount for a hireling as $item) at ($x,$y)}"
      else if (word == GoldSource.ADOPTED) s"GoldPacket{PURSE $total (-$amount for pet $item) at ($x,$y)}"
      else s"GoldPacket{PURSE $total (+$amount) at ($x,$y)}"
    case GoldAction.CHEST => s"GoldPacket{CHEST #$chest at ($x,$y), $word guard(s)}"
    case GoldAction.OPENED => s"GoldPacket{OPENED #$chest at ($x,$y), $amount gold}"
    case GoldAction.OPEN => s"GoldPacket{OPEN #$chest}"
    case GoldAction.PILE => s"GoldPacket{PILE #$chest: $amount at ($x,$y), ${total}ms ago}"
    case GoldAction.TAKEN => s"GoldPacket{TAKEN #$chest: $amount at ($x,$y)}"
    case GoldAction.BUY => s"GoldPacket{BUY item $item for $total}"
    case GoldAction.BUY_REFUSED => s"GoldPacket{BUY_REFUSED item $item: ${ShopRefusal.nameOf(word)}}"
    case GoldAction.DRINK => s"GoldPacket{DRINK drink $item for $total}"
    case GoldAction.DRANK => s"GoldPacket{DRANK drink $item at ($x,$y): level $word for ${drunkMs}ms}"
    case GoldAction.DRINK_REFUSED => s"GoldPacket{DRINK_REFUSED drink $item: ${ShopRefusal.nameOf(word)}}"
    case GoldAction.HIRE => s"GoldPacket{HIRE $who for $total}"
    case GoldAction.HIRE_REFUSED => s"GoldPacket{HIRE_REFUSED $who: ${ShopRefusal.nameOf(word)}}"
    case GoldAction.HIRELING => s"GoldPacket{HIRELING #$place ${HireChange.nameOf(word)}: $who as $item, ${drunkMs}ms left}"
    case GoldAction.DISMISS => s"GoldPacket{DISMISS #$place}"
    case GoldAction.ADOPT => s"GoldPacket{ADOPT pet $item for $total}"
    case GoldAction.ADOPT_REFUSED => s"GoldPacket{ADOPT_REFUSED pet $item: ${ShopRefusal.nameOf(word)}}"
    case GoldAction.PETS => s"GoldPacket{PETS ${PetChange.nameOf(word)} #$place ($item) at ($x,$y): ${(pets >>> 16) & 0xFF}/${(pets >>> 8) & 0xFF}/${pets & 0xFF}}"
    case GoldAction.LET_GO => s"GoldPacket{LET_GO #$place}"
    case _ => s"GoldPacket{REFUSED #$chest: ${ChestRefusal.nameOf(word)}}"
  }
}

object GoldPacket {
  private val Nobody = new UUID(0L, 0L)

  /** Gold lying on the ground: the pile's number, where, how much, and how long ago it fell. */
  def pile(sequenceNumber: Int, pile: Int, x: Int, y: Int, amount: Int, agoMs: Long): GoldPacket =
    new GoldPacket(sequenceNumber, Nobody, Packet.getCurrentTimestamp, GoldAction.PILE, 0, pile,
      Math.max(0L, Math.min(Int.MaxValue.toLong, agoMs)).toInt, amount, x, y)

  /** That gold taken off the ground by `playerId`, or by nobody (null): it lay too long. */
  def taken(sequenceNumber: Int, playerId: UUID, pile: Int, x: Int, y: Int, amount: Int): GoldPacket =
    new GoldPacket(sequenceNumber, if (playerId != null) playerId else Nobody, Packet.getCurrentTimestamp, GoldAction.TAKEN,
      0, pile, 0, amount, x, y)

  /** The server's word on `playerId`'s purse: all of it, what was just earned, from what and where. */
  def purse(sequenceNumber: Int, playerId: UUID, total: Int, earned: Int, source: Byte, x: Int, y: Int): GoldPacket =
    new GoldPacket(sequenceNumber, playerId, Packet.getCurrentTimestamp, GoldAction.PURSE, source, 0, total, earned, x, y)

  /** The zone's chest, where it stands, and how many of its guards are alive. */
  def chest(sequenceNumber: Int, chest: Int, x: Int, y: Int, guards: Int): GoldPacket =
    new GoldPacket(sequenceNumber, Nobody, Packet.getCurrentTimestamp, GoldAction.CHEST,
      Math.max(0, Math.min(127, guards)).toByte, chest, 0, 0, x, y)

  /** The chest opened by `playerId`, and what was in it. */
  def opened(sequenceNumber: Int, playerId: UUID, chest: Int, x: Int, y: Int, gold: Int): GoldPacket =
    new GoldPacket(sequenceNumber, playerId, Packet.getCurrentTimestamp, GoldAction.OPENED, 0, chest, 0, gold, x, y)

  /** A client asking to open the chest it stands by. */
  def open(sequenceNumber: Int, playerId: UUID, chest: Int): GoldPacket =
    new GoldPacket(sequenceNumber, playerId, Packet.getCurrentTimestamp, GoldAction.OPEN, 0, chest)

  /** The server refusing to open a chest, and why. */
  def refused(sequenceNumber: Int, playerId: UUID, chest: Int, why: Byte): GoldPacket =
    new GoldPacket(sequenceNumber, playerId, Packet.getCurrentTimestamp, GoldAction.REFUSED, why, chest)

  /** A client asking to buy one of `item` from the shopkeeper it stands by, at the `price` it was shown. */
  def buy(sequenceNumber: Int, playerId: UUID, item: Byte, price: Int): GoldPacket =
    new GoldPacket(sequenceNumber, playerId, Packet.getCurrentTimestamp, GoldAction.BUY, 0, 0, price, 0, 0, 0, item)

  /** The server refusing to sell `item`, and why (ShopRefusal). */
  def buyRefused(sequenceNumber: Int, playerId: UUID, item: Byte, why: Byte): GoldPacket =
    new GoldPacket(sequenceNumber, playerId, Packet.getCurrentTimestamp, GoldAction.BUY_REFUSED, why, 0, 0, 0, 0, 0, item)

  /** The server's word on `playerId`'s purse as they buy `item` for `spent` at the shopkeeper standing
    * at (x, y): all they have left. */
  def spent(sequenceNumber: Int, playerId: UUID, total: Int, spent: Int, item: Byte, x: Int, y: Int): GoldPacket =
    new GoldPacket(sequenceNumber, playerId, Packet.getCurrentTimestamp, GoldAction.PURSE, GoldSource.SPENT, 0, total, spent, x, y, item)

  /** A client asking the barkeep it stands by for one of `drink`, at the `price` it was shown (design/mmo.md,
    * *Taverns*). */
  def drink(sequenceNumber: Int, playerId: UUID, drink: Byte, price: Int): GoldPacket =
    new GoldPacket(sequenceNumber, playerId, Packet.getCurrentTimestamp, GoldAction.DRINK, 0, 0, price, 0, 0, 0, drink)

  /** The server refusing to pour `drink`, and why (ShopRefusal). */
  def drinkRefused(sequenceNumber: Int, playerId: UUID, drink: Byte, why: Byte): GoldPacket =
    new GoldPacket(sequenceNumber, playerId, Packet.getCurrentTimestamp, GoldAction.DRINK_REFUSED, why, 0, 0, 0, 0, 0, drink)

  /** The server's word on `playerId`'s purse as they drink `drink`, poured for `spent` by the barkeep standing
    * at (x, y): all they have left, and how long they are drunk for now. */
  def drankPurse(sequenceNumber: Int, playerId: UUID, total: Int, spent: Int, drink: Byte, x: Int, y: Int, drunkMs: Int): GoldPacket =
    new GoldPacket(sequenceNumber, playerId, Packet.getCurrentTimestamp, GoldAction.PURSE, GoldSource.DRANK, 0, total, spent, x, y,
      drink, drunkMs)

  /** A client asking to hire the townsperson `folk`, whom it stands by, at the `price` it was shown
    * (design/mmo.md, *Hirelings*). */
  def hire(sequenceNumber: Int, playerId: UUID, folk: UUID, price: Int): GoldPacket =
    new GoldPacket(sequenceNumber, playerId, Packet.getCurrentTimestamp, GoldAction.HIRE, 0, 0, price, 0, 0, 0, 0, 0, folk)

  /** The server refusing to have `folk` hired, and why (ShopRefusal). */
  def hireRefused(sequenceNumber: Int, playerId: UUID, folk: UUID, why: Byte): GoldPacket =
    new GoldPacket(sequenceNumber, playerId, Packet.getCurrentTimestamp, GoldAction.HIRE_REFUSED, why, 0, 0, 0, 0, 0, 0, 0, folk)

  /** The server's word on `playerId`'s purse as they hire one of a town's people wearing `look`, standing at
    * (x, y), for `spent`: all they have left. */
  def hiredPurse(sequenceNumber: Int, playerId: UUID, total: Int, spent: Int, look: Byte, x: Int, y: Int): GoldPacket =
    new GoldPacket(sequenceNumber, playerId, Packet.getCurrentTimestamp, GoldAction.PURSE, GoldSource.HIRED, 0, total, spent, x, y, look)

  /** One of `playerId`'s hirelings as their hire stands, to them alone: their `place` in the party, what changed
    * (HireChange), the id they go by in this zone (null once the hire is over), the look they wear and how long
    * the hire has left. */
  def hireling(sequenceNumber: Int, playerId: UUID, place: Int, change: Byte, hireling: UUID, look: Byte, msLeft: Int): GoldPacket =
    new GoldPacket(sequenceNumber, playerId, Packet.getCurrentTimestamp, GoldAction.HIRELING, change, 0, 0, 0, 0, 0, look,
      Math.max(0, msLeft), hireling, place.toByte)

  /** A client letting the hireling in `place` of its party go. */
  def dismiss(sequenceNumber: Int, playerId: UUID, place: Int): GoldPacket =
    new GoldPacket(sequenceNumber, playerId, Packet.getCurrentTimestamp, GoldAction.DISMISS, place = place.toByte)

  /** A client asking the shopkeeper it stands by for `pet` (a PetDef's id), at the `price` it was shown
    * (design/mmo.md, *Pets*). */
  def adopt(sequenceNumber: Int, playerId: UUID, pet: Byte, price: Int): GoldPacket =
    new GoldPacket(sequenceNumber, playerId, Packet.getCurrentTimestamp, GoldAction.ADOPT, 0, 0, price, 0, 0, 0, pet)

  /** The server refusing to sell `pet`, and why (ShopRefusal). */
  def adoptRefused(sequenceNumber: Int, playerId: UUID, pet: Byte, why: Byte): GoldPacket =
    new GoldPacket(sequenceNumber, playerId, Packet.getCurrentTimestamp, GoldAction.ADOPT_REFUSED, why, 0, 0, 0, 0, 0, pet)

  /** The server's word on `playerId`'s purse as they buy `pet` for `spent` from the shopkeeper standing at (x, y):
    * all they have left. */
  def adoptedPurse(sequenceNumber: Int, playerId: UUID, total: Int, spent: Int, pet: Byte, x: Int, y: Int): GoldPacket =
    new GoldPacket(sequenceNumber, playerId, Packet.getCurrentTimestamp, GoldAction.PURSE, GoldSource.ADOPTED, 0, total, spent, x, y, pet)

  /** The pets following `playerId`, standing at (x, y) (`places` packed by Pet.pack), and what changed: `change`
    * (PetChange) of `pet` in `place`. To them and whoever is in sight of them. */
  def pets(sequenceNumber: Int, playerId: UUID, places: Int, change: Byte, place: Int, pet: Byte, x: Int, y: Int): GoldPacket =
    new GoldPacket(sequenceNumber, playerId, Packet.getCurrentTimestamp, GoldAction.PETS, change, 0, 0, 0, x, y, pet,
      place = place.toByte, pets = places)

  /** A client letting the pet in `place` go. */
  def letGo(sequenceNumber: Int, playerId: UUID, place: Int): GoldPacket =
    new GoldPacket(sequenceNumber, playerId, Packet.getCurrentTimestamp, GoldAction.LET_GO, place = place.toByte)

  /** `playerId` has just drunk `drink` standing at (x, y), and is now `level` drunk (Tavern's) for `drunkMs`:
    * to whoever is in sight of them. */
  def drank(sequenceNumber: Int, playerId: UUID, drink: Byte, x: Int, y: Int, level: Int, drunkMs: Int): GoldPacket =
    new GoldPacket(sequenceNumber, playerId, Packet.getCurrentTimestamp, GoldAction.DRANK,
      Math.max(0, Math.min(127, level)).toByte, 0, 0, 0, x, y, drink, drunkMs)
}
