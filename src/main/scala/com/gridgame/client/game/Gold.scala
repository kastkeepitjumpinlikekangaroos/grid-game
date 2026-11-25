package com.gridgame.client.game

import com.gridgame.client.audio.AudioManager
import com.gridgame.client.i18n.Messages
import com.gridgame.common.model.{Chest, Sight}
import com.gridgame.common.protocol.{ChestRefusal, GoldAction, GoldPacket, GoldSource}

import java.util.concurrent.ConcurrentHashMap

/**
 * Our gold in the MMO's world, and the zone's chest while it is in our sight (design/mmo.md, *Gold*,
 * *The chest*): both as our zone's server says, and nothing else. We ask to open the chest and wait
 * for its word; nothing is counted here ahead of it.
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
 *    by someone else), what we dropped by dying, or a request the server refused that the player
 *    should hear of.
 *  - **`chestInReach`** is the chest if we stand near enough to open it (`Chest.OpenCells`): the
 *    HUD's prompt, and what the talk key opens when nobody is there to talk to.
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

  @volatile private var chestSeen: Gold.ChestSeen = _
  // The number of the last chest of this zone we heard opened: nothing older is taken as standing
  @volatile private var lastOpened = 0

  /** The last chest we saw opened, or null. */
  @volatile var chestOpened: Gold.Opened = _

  /** What the HUD says of the chest for a moment, or null. */
  @volatile var goldNotice: Gold.Notice = _

  /** The zone's chest, while it stands in our sight, or null. */
  def chest: Gold.ChestSeen = chestSeen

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
        // (A chest's number only goes up in a zone: one told after its opening was said is older word)
        if (packet.getChest > lastOpened)
          chestSeen = new Gold.ChestSeen(packet.getChest, packet.getX, packet.getY, Math.max(0, packet.getWord.toInt))
      case GoldAction.OPENED =>
        lastOpened = Math.max(lastOpened, packet.getChest)
        val c = chestSeen
        if (c != null && c.id <= packet.getChest) chestSeen = null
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
            val c = chestSeen
            if (c != null && c.id == packet.getChest) chestSeen = null
          case _ =>
        }
      case _ => // what a client asks: nothing a server says
    }
  }

  /** The chest, if we could open it now: it stands within `Chest.OpenCells` of us, and we are alive
    * and placed in the world; else null. Allocates nothing. */
  def chestInReach: Gold.ChestSeen = {
    val c = chestSeen
    if (c == null || !isMmoMode || getIsDead || !isPlaced || inNeitherZone) return null
    val at = getLocalPosition
    if (Chest.inReach(c.x, c.y, at.getX, at.getY)) c else null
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
    val c = chestSeen
    if (c != null && !Sight.sees(cell, Sight.cellOf(c.x, c.y))) chestSeen = null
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
    chestSeen = null
    chestOpened = null
    lastOpened = 0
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

  /** The zone's chest as we were last told of it: its number in the zone, the cell it stands on, and
    * how many of its guards are alive. */
  final class ChestSeen(val id: Int, val x: Int, val y: Int, val guards: Int)

  /** A chest seen opened: which, where, when (System.currentTimeMillis), and whether by us. */
  final class Opened(val id: Int, val x: Int, val y: Int, val atMs: Long, val ours: Boolean)

  /** What the HUD says of the chest: what happened, how much gold or how many guards, who (or null), when. */
  final class Notice(val kind: Byte, val amount: Int, val who: String, val atMs: Long) {
    /** A refusal or a loss, said in the berry of one; anything else is news. */
    def refusal: Boolean = kind == Guarded || kind == TooFar || kind == Dropped

    def text: String = kind match {
      case Opened => Messages.t("Chest opened: +{0} gold", Integer.valueOf(amount))
      case OpenedByOther =>
        if (who != null) Messages.t("{0} opened the chest", who) else Messages.t("The chest has been opened")
      case Guarded => Messages.t("The chest is guarded: defeat its guards first")
      case TooFar => Messages.t("Too far from the chest")
      case Dropped => Messages.t("You dropped {0} gold", Integer.valueOf(amount))
      case _ => ""
    }
  }
}
