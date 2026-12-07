package com.gridgame.client.game

import com.gridgame.client.audio.AudioManager
import com.gridgame.client.i18n.I18n
import com.gridgame.common.model.{CharacterDef, Hireling, Player, Quest, Townsfolk}
import com.gridgame.common.protocol.{GoldPacket, HireChange, ShopRefusal}

import java.util.UUID

/**
 * Our hirelings in the MMO's world (design/mmo.md, *Hirelings*): a party of up to `Hireling.MostAtOnce` of a
 * town's people, each hired for gold to walk with us and fight beside us for an hour. All of it as our
 * zone's server says (GOLD HIRELING, to us alone, naming the place in the party each is about), nothing taken
 * ahead of it.
 *
 *  - **`party`** is who walks in each place (`Hires.HiredOne`, null for nobody): the id they go by in the zone we
 *    are in (they are a player of it to us, drawn and struck as anyone is; null from a crossing's cut until the
 *    next zone says it again, a HIRELING that SYNCs), the look they wear (a character's id) and when the hire runs
 *    out (System.currentTimeMillis), which a crossing keeps. Replaced whole as it changes, on the packet thread,
 *    so a frame reads one party, never half of two.
 *  - **`hireInReach`** is whoever we could talk to about a hire now: the nearest of a town's people within
 *    `Quest.TalkCells` of us, alive, while we are alive and placed in the world; with none of them in reach, the
 *    nearest of our own hirelings. F talks to them (QuestPanel's hire card) when nobody of the zone's people and no
 *    chest is in reach. A town's people come first because our party is always round us: by the nearest alone,
 *    whoever was nearest changed as they walked, and the card asking a townsperson about a hire closed and F
 *    opened one of ours. **`inHireReach`** is whether whoever a card is up for is still one to talk to: the card
 *    stays on them while they are, whoever else walks nearer.
 *  - **`hireFolk`** asks the zone's server to hire one (GOLD HIRE, at the price the card showed); without the
 *    gold, with every place of the party taken, or wanted by the town, nothing is sent and the HUD says why, as
 *    the server would. What we have left comes back in a PURSE that HIRED (the notice: Gold), and the hireling in
 *    a HIRELING. **`dismissHireling`** lets one go (GOLD DISMISS, naming their place).
 *  - A notice for each change the player should hear of (`goldNotice`, the gold's: hired, fallen and the hire
 *    over, the hour up, let go, and a refusal the player can mend).
 *
 * A new match, or the world gone into afresh, forgets it (`forgetHire`); a gate keeps it but the ids, which the
 * next zone says (`forgetHirelingHere`, at the cut), with every place, so a hireling who didn't come across is
 * forgotten there.
 */
trait Hires { this: GameClient =>
  import Hires.HiredOne

  /** Who walks with us in each place of our party (null: nobody), as the server last said. Never changed in
    * place: a change is a new array. */
  @volatile var party: Array[HiredOne] = new Array[HiredOne](Hireling.MostAtOnce)

  /** One more every time the hire changes: what is drawn of it is made again when this moves. */
  @volatile var hireVersion: Int = 0

  /** How many walk with us for hire. Allocates nothing. */
  def hireCount: Int = {
    val all = party
    var n = 0
    var i = 0
    while (i < all.length) { if (all(i) != null) n += 1; i += 1 }
    n
  }

  /** Does anyone walk with us for hire? */
  def hasHireling: Boolean = hireCount > 0

  /** Our hireling going by `id` in the zone we are in, or null for anyone who is none. Allocates nothing. */
  def hiredOne(id: UUID): HiredOne = {
    if (id == null) return null
    val all = party
    var i = 0
    while (i < all.length) {
      val h = all(i)
      if (h != null && h.id != null && h.id.equals(id)) return h
      i += 1
    }
    null
  }

  /** Is `id` one of our hirelings, as the zone we are in calls them? Allocates nothing. */
  def isOurHireling(id: UUID): Boolean = hiredOne(id) != null

  /** How long `one`'s hire has left at `nowMs` (the system's clock: a frame's time), in ms: 0 for nobody. */
  def hireMsLeft(one: HiredOne, nowMs: Long): Long = if (one == null) 0L else Math.max(0L, one.until - nowMs)

  /** How long the hire that runs out first has left at `nowMs`, in ms: 0 with nobody. Allocates nothing. */
  def soonestHireMsLeft(nowMs: Long): Long = {
    val all = party
    var least = Long.MaxValue
    var i = 0
    while (i < all.length) { val h = all(i); if (h != null && h.until < least) least = h.until; i += 1 }
    if (least == Long.MaxValue) 0L else Math.max(0L, least - nowMs)
  }

  /** Whoever we could talk to about a hire now: the nearest of a town's people within `Quest.TalkCells` of us,
    * alive, or with none of them in reach the nearest of our own hirelings; null while we are dead, not yet placed
    * or between zones, or out of the world. */
  def hireInReach: Player = {
    if (!isMmoMode || getIsDead || !isPlaced || inNeitherZone) return null
    val at = getLocalPosition
    var folk: Player = null
    var folkLeast = Quest.TalkCells
    var ours: Player = null
    var oursLeast = Quest.TalkCells
    val it = players.values().iterator()
    while (it.hasNext) {
      val p = it.next()
      if (!p.isDead) {
        val id = p.getId
        val town = Townsfolk.is(id)
        if (town || isOurHireling(id)) {
          val pos = p.getPosition
          val d = Math.hypot(pos.getX - at.getX, pos.getY - at.getY)
          if (town) { if (d <= folkLeast) { folkLeast = d; folk = p } }
          else if (d <= oursLeast) { oursLeast = d; ours = p }
        }
      }
    }
    if (folk != null) folk else ours
  }

  /** Is the one going by `id` still one to talk to about a hire: one of a town's people or of our own hirelings,
    * alive, within `Quest.TalkCells` of us, while we are alive and placed in the world? A card up for them stays
    * while they are, whoever else comes nearer. Allocates nothing. */
  def inHireReach(id: UUID): Boolean = {
    if (id == null || !isMmoMode || getIsDead || !isPlaced || inNeitherZone) return false
    val p = players.get(id)
    if (p == null || p.isDead || !(Townsfolk.is(id) || isOurHireling(id))) return false
    val at = getLocalPosition
    val pos = p.getPosition
    Math.hypot(pos.getX - at.getX, pos.getY - at.getY) <= Quest.TalkCells
  }

  /**
   * Ask our zone's server to hire `folk`, one of a town's people we stand by, at the price the card showed:
   * whether there was anyone to ask about. With every place of our party taken, wanted by the town, or without
   * the gold, nothing is sent and the HUD says why: the server would say the same.
   */
  def hireFolk(folk: Player): Boolean = {
    if (folk == null || !Townsfolk.is(folk.getId) || localPlayerId == null || !isMmoMode) return false
    val now = System.currentTimeMillis()
    val look = lookName(folk.getCharacterId)
    if (hireCount >= Hireling.MostAtOnce) goldNotice = new Gold.Notice(Gold.PartyFull, Hireling.MostAtOnce, null, now)
    else if (wantedByTown) goldNotice = new Gold.Notice(Gold.NotForHire, 0, look, now)
    else if (gold < Hireling.Price) goldNotice = new Gold.Notice(Gold.HirePoor, Hireling.Price, look, now)
    else send(GoldPacket.hire(sequenceNumber.getAndIncrement(), localPlayerId, folk.getId, Hireling.Price))
    true
  }

  /** Let our hireling going by `id` go: their hire is over (the server says so in a HIRELING that DISMISSED).
    * Whether they were ours to let go. */
  def dismissHireling(id: UUID): Boolean = {
    val one = hiredOne(id)
    if (one == null || localPlayerId == null || !isMmoMode) return false
    send(GoldPacket.dismiss(sequenceNumber.getAndIncrement(), localPlayerId, one.place))
    true
  }

  /** GOLD from our zone's server about a hire: one of our hirelings as they stand (HIRELING), or a refusal. */
  private[game] def handleHire(packet: GoldPacket): Unit = {
    if (!packet.getPlayerId.equals(localPlayerId)) return
    val now = System.currentTimeMillis()
    packet.getAction match {
      case com.gridgame.common.protocol.GoldAction.HIRELING =>
        val place = packet.getPlace
        if (!Hireling.isPlace(place)) return
        val change = packet.getWord
        val had = party(place)
        if (HireChange.isOver(change) || packet.getWho == null) {
          // Over, or nobody in that place (an arrival's SYNC says so of every place nobody came across in)
          holdIn(place, null)
          if (had != null && HireChange.isOver(change)) {
            val look = lookName(had.look.toByte)
            change match {
              case HireChange.FELL => goldNotice = new Gold.Notice(Gold.HireFell, 0, look, now)
              case HireChange.EXPIRED => goldNotice = new Gold.Notice(Gold.HireOver, 0, look, now)
              case HireChange.DISMISSED => goldNotice = new Gold.Notice(Gold.Dismissed, 0, look, now)
              case _ =>
            }
          }
        } else holdIn(place, new HiredOne(place, packet.getWho, packet.getLook & 0xFF, now + Math.max(0, packet.getHireMs)))
      case _ =>
        // HIRE_REFUSED: a notice when it is one the player can mend
        val folk = if (packet.getWho != null) players.get(packet.getWho) else null
        val look = if (folk != null) lookName(folk.getCharacterId) else null
        packet.getWord match {
          case ShopRefusal.POOR => goldNotice = new Gold.Notice(Gold.HirePoor, Hireling.Price, look, now)
          case ShopRefusal.PARTY_FULL => goldNotice = new Gold.Notice(Gold.PartyFull, Hireling.MostAtOnce, null, now)
          case ShopRefusal.WANTED => goldNotice = new Gold.Notice(Gold.NotForHire, 0, look, now)
          case ShopRefusal.TOO_FAR => goldNotice = new Gold.Notice(Gold.NotByTownsperson, 0, look, now)
          case ShopRefusal.PRICE => goldNotice = new Gold.Notice(Gold.PriceChanged, 0, null, now)
          case _ => // dead, or nobody for hire: nothing the player could mend
        }
    }
  }

  /** `one` walks in `place` of our party now (null: nobody): a new party, whole. */
  private def holdIn(place: Int, one: HiredOne): Unit = {
    val next = party.clone()
    next(place) = one
    party = next
    hireVersion += 1
  }

  /** Someone wearing `look` walks with us in `place`, going by `id` here, their hire running until `until` (the
    * system's clock): as the server would say it, for the dev tools' scenes and the tests, on a clock of their
    * own. */
  private[client] def holdHire(place: Int, id: UUID, look: Int, until: Long): Unit =
    if (Hireling.isPlace(place)) holdIn(place, new HiredOne(place, id, look, until))

  /** A PURSE that HIRED: our gold spent on the hire of someone wearing `look` (the notice, and the coins). */
  private[game] def heardHired(spent: Int, look: Byte, now: Long): Unit = {
    goldNotice = new Gold.Notice(Gold.Hired, spent, lookName(look), now)
    AudioManager.playCoins()
  }

  /** The name of the look a character's id wears, as the client says it ("Crusader"), or null for none. */
  private def lookName(look: Byte): String = {
    val d = CharacterDef.get(look)
    if (d == null) null else I18n.characterName(d)
  }

  /** A crossing's cut (ZoneChange): the ids our hirelings went by are the zone left's; the next says theirs
    * there. The hires themselves are kept. */
  private[game] def forgetHirelingHere(): Unit = {
    val next = party.map(h => if (h == null) null else new HiredOne(h.place, null, h.look, h.until))
    party = next
    hireVersion += 1
  }

  /** Nothing of a hire: a new match, the world gone into afresh, back in the lobby browser. */
  private[game] def forgetHire(): Unit = {
    party = new Array[HiredOne](Hireling.MostAtOnce)
    hireVersion += 1
  }
}

object Hires {
  /** One of our hirelings: their `place` in our party, the `id` they go by in the zone we are in (null from a
    * crossing's cut until the next zone says it), the `look` they wear (a character's id) and when their hire runs
    * out (`until`, System.currentTimeMillis). */
  final class HiredOne(val place: Int, val id: UUID, val look: Int, val until: Long)
}
