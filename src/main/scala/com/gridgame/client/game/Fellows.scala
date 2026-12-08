package com.gridgame.client.game

import com.gridgame.common.model.{Mob, Parties, Player}
import com.gridgame.common.protocol.{PartyAction, PartyPacket}

import java.util.UUID

/**
 * Our party of players in the MMO's world (design/mmo.md, *Parties*; common/model `Parties`), as our zone's server says
 * it (PARTY: a MEMBER each, then END; a WORD for each change), never ahead of it.
 *
 *  - **`fellowship`** is our party as it stands, us among it (`Parties.Shown`: each member's id, name, character, the
 *    zone they are in and whether they lead it; nobody: no party). Taken whole at an END, so a frame reads one party.
 *    `isFellow` is whether someone else is one of it: on our side, their plate a friend's, their barrier letting our
 *    shots through and their traps drawn as ours are.
 *  - **`partyAsk`** is an ask to join someone's party standing for us (who, their name and character, until when):
 *    P's card answers it (`answerAsk`), and it lapses on its own after `Parties.AskStandsMs`.
 *  - **Asking** (`askToParty`, `answerAsk`, `leaveParty`, `putOutOfParty`): a PARTY to the zone's server, which sends it
 *    on to the central server; what is plainly refused (a full party, one we don't lead, someone of it already) is said
 *    here and not sent, as the server would say it. Whoever may be asked is someone in sight within `Parties.AskCells`
 *    who plays a player (`askable`).
 *  - A notice for each word (`goldNotice`, the gold's, whose place on the HUD is under the region's name).
 *
 * A crossing keeps it (the next zone says it again as we arrive); a new match, or the world gone into afresh, forgets
 * it (`forgetParty`).
 */
trait Fellows { this: GameClient =>
  /** Our party as the zone last said it, us among it; nobody: none. */
  @volatile var fellowship: Parties.Shown = Parties.Nobody

  /** One more every time it changes (or an ask comes or goes): what is drawn of it is made again when this moves. */
  @volatile var partyVersion: Int = 0

  /** An ask to join someone's party standing for us, or null. */
  @volatile var partyAsk: Fellows.Ask = _

  // The MEMBERs since the last END (the packet thread's alone)
  private val partyComing = new scala.collection.mutable.ArrayBuffer[Parties.Member]()

  /** Are we in a party? */
  def inParty: Boolean = !fellowship.isEmpty

  /** Do we lead our party? (None: we would lead the one an ask of ours made.) */
  def leadsParty: Boolean = { val f = fellowship; f.isEmpty || (localPlayerId != null && localPlayerId.equals(f.leader)) }

  /** Is `id` someone else of our party? Allocates nothing. */
  def isFellow(id: UUID): Boolean = id != null && localPlayerId != null && !id.equals(localPlayerId) && fellowship.has(id)

  /** Are `a` and `b` two of our party (us among it)? A barrier of one stops nothing of the other's. Allocates nothing. */
  def alliedInParty(a: UUID, b: UUID): Boolean = {
    val f = fellowship
    !f.isEmpty && a != null && b != null && !a.equals(b) && f.has(a) && f.has(b)
  }

  /** The ask standing for us now (System.currentTimeMillis), or null: one past its minute has lapsed. */
  def askStanding(nowMs: Long): Fellows.Ask = { val a = partyAsk; if (a != null && nowMs < a.until) a else null }

  /** Whoever in sight we may ask to join our party, nearest first, into `out`: alive, within `Parties.AskCells` of us,
    * playing a player (no mob, a town's people, a traveller or anyone's hireling), none of ours already. How many.
    * Allocates nothing but the walk of the players in sight. */
  def askable(out: Array[Player]): Int = {
    if (!isMmoMode || !isPlaced || inNeitherZone || localPlayerId == null) return 0
    val at = getLocalPosition
    var n = 0
    val it = players.values().iterator()
    while (it.hasNext) {
      val p = it.next()
      val id = p.getId
      if (!p.isDead && !Mob.is(id) && !id.equals(localPlayerId) && !isFellow(id)) {
        val pos = p.getPosition
        if (Parties.inReach(pos.getX, pos.getY, at.getX, at.getY)) {
          // Into its place by how near, the farthest falling off the end
          val d = Fellows.distSq(pos.getX - at.getX, pos.getY - at.getY)
          if (out.length > 0 && (n < out.length || d < Fellows.distSqTo(out(n - 1), at.getX, at.getY))) {
            var i = if (n < out.length) n else n - 1
            while (i > 0 && Fellows.distSqTo(out(i - 1), at.getX, at.getY) > d) { out(i) = out(i - 1); i -= 1 }
            out(i) = p
            if (n < out.length) n += 1
          }
        }
      }
    }
    n
  }

  /** Ask `other` to join our party (one of our own, if we are in none). What is plainly refused is said here and not
    * sent. Whether it was sent. */
  def askToParty(other: Player): Boolean = {
    if (other == null || localPlayerId == null || !isMmoMode) return false
    val now = System.currentTimeMillis()
    val f = fellowship
    if (f.has(other.getId)) goldNotice = new Gold.Notice(Gold.PartyAlready, 0, other.getName, now)
    else if (!f.isEmpty && !localPlayerId.equals(f.leader)) goldNotice = new Gold.Notice(Gold.PartyNotLeader, 0, null, now)
    else if (f.size >= Parties.MostPlayers) goldNotice = new Gold.Notice(Gold.PartyIsFull, Parties.MostPlayers, null, now)
    else { send(PartyPacket.ask(sequenceNumber.getAndIncrement(), localPlayerId, other.getId)); return true }
    false
  }

  /** Answer the ask standing for us: join their party (`yes`) or say no. Whether there was one to answer. */
  def answerAsk(yes: Boolean): Boolean = {
    val a = askStanding(System.currentTimeMillis())
    if (a == null || localPlayerId == null || !isMmoMode) return false
    send(PartyPacket.answer(sequenceNumber.getAndIncrement(), localPlayerId, a.from, yes))
    partyAsk = null
    partyVersion += 1
    true
  }

  /** Leave our party. Whether we were in one. */
  def leaveParty(): Boolean = {
    if (!inParty || localPlayerId == null || !isMmoMode) return false
    send(PartyPacket.leave(sequenceNumber.getAndIncrement(), localPlayerId))
    goldNotice = new Gold.Notice(Gold.PartyYouLeft, 0, null, System.currentTimeMillis())
    true
  }

  /** Put `id` out of the party we lead. Whether they were ours to put out. */
  def putOutOfParty(id: UUID): Boolean = {
    if (!isFellow(id) || localPlayerId == null || !isMmoMode) return false
    if (!leadsParty) { goldNotice = new Gold.Notice(Gold.PartyNotLeader, 0, null, System.currentTimeMillis()); return false }
    send(PartyPacket.putOut(sequenceNumber.getAndIncrement(), localPlayerId, id))
    true
  }

  /** PARTY from our zone's server: one of our party (MEMBER), its end (END: the party whole), or a WORD. */
  private[game] def handleParty(packet: PartyPacket): Unit = {
    if (!packet.getPlayerId.equals(localPlayerId)) return
    val now = System.currentTimeMillis()
    packet.getAction match {
      case PartyAction.MEMBER =>
        if (partyComing.size < Parties.MostPlayers && packet.getWho != null)
          partyComing += Parties.Member(packet.getWho, packet.getName, packet.getCharacter, packet.getZone, packet.leads)
      case PartyAction.END =>
        fellowship = if (partyComing.isEmpty) Parties.Nobody else Parties.Shown(0L, partyComing.toIndexedSeq)
        partyComing.clear()
        // In a party now, whatever stood for us is answered
        if (inParty) partyAsk = null
        partyVersion += 1
      case PartyAction.WORD =>
        val name = packet.getName
        def notice(kind: Byte, amount: Int = 0): Unit = goldNotice = new Gold.Notice(kind, amount, name, now)
        packet.getWord match {
          case Parties.Word.Asked =>
            if (packet.getWho != null) {
              partyAsk = new Fellows.Ask(packet.getWho, name, packet.getCharacter, now + Parties.AskStandsMs)
              partyVersion += 1
              notice(Gold.PartyAsked)
            }
          case Parties.Word.AskSent => notice(Gold.PartyAskSent)
          case Parties.Word.Joined => notice(Gold.PartyJoined)
          case Parties.Word.YouJoined => notice(Gold.PartyYouJoined)
          case Parties.Word.Left => notice(Gold.PartyLeft)
          case Parties.Word.PutOut => notice(if (packet.getWho == null) Gold.PartyYouPutOut else Gold.PartyPutOut)
          case Parties.Word.Declined => notice(Gold.PartyDeclined)
          case Parties.Word.Leads => notice(Gold.PartyLeads)
          case Parties.Word.Refused =>
            packet.getWhy match {
              case Parties.Refusal.TooFar => notice(Gold.PartyTooFar)
              case Parties.Refusal.InAParty => notice(Gold.PartyInAParty)
              case Parties.Refusal.Full => notice(Gold.PartyIsFull, Parties.MostPlayers)
              case Parties.Refusal.NotLeader => notice(Gold.PartyNotLeader)
              case Parties.Refusal.NoAsk => notice(Gold.PartyNoAsk)
              case Parties.Refusal.Already => notice(Gold.PartyAlready)
              case Parties.Refusal.NotHere => notice(Gold.PartyNotHere)
              case _ => notice(Gold.PartyNobody)
            }
          case _ =>
        }
    }
  }

  /** Someone `members` as our party (us among them), and an ask from `from` standing, for the dev tools' scenes and the
    * tests, as the server would say them. */
  private[client] def holdParty(members: IndexedSeq[Parties.Member], ask: Fellows.Ask = null): Unit = {
    fellowship = if (members.isEmpty) Parties.Nobody else Parties.Shown(0L, members)
    partyAsk = ask
    partyVersion += 1
  }

  /** Nothing of a party: a new match, the world gone into afresh, back in the lobby browser. */
  private[game] def forgetParty(): Unit = {
    fellowship = Parties.Nobody
    partyAsk = null
    partyComing.clear()
    partyVersion += 1
  }
}

object Fellows {
  /** An ask to join a party standing for us: whose (`from`), their name and character, until when (System.currentTimeMillis). */
  final class Ask(val from: UUID, val name: String, val character: Byte, val until: Long)

  private[game] def distSq(dx: Int, dy: Int): Long = dx.toLong * dx + dy.toLong * dy
  private[game] def distSqTo(p: Player, x: Int, y: Int): Long = {
    val pos = p.getPosition
    distSq(pos.getX - x, pos.getY - y)
  }
}
