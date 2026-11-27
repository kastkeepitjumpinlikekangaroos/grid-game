package com.gridgame.client.game

import com.gridgame.client.i18n.{I18n, Messages}
import com.gridgame.common.WorldRegistry
import com.gridgame.common.model.{Escort, Npc, NpcDef, Quest, QuestDef, QuestLog, QuestState}
import com.gridgame.common.protocol.{QuestAction, QuestChange, QuestPacket, QuestRefusal}

import java.util.UUID

/**
 * Our quests in the MMO's world (design/mmo.md, *Quests*): a copy of the log our zone's server
 * keeps for us, set by what it says and by nothing else. We ask (take this one, hand that one in,
 * give it up) and wait for its word: nothing is taken here ahead of it.
 *
 *  - **`questLog`** is where we are with each quest and how many kills each has. A zone we arrive
 *    in says the whole of it (QUEST LOG, then a STATE for each quest held), so it survives a gate
 *    as the server's does; a new match, or the world gone into afresh, starts it empty
 *    (`forgetQuests`).
 *  - **`questNotice`** is what the HUD says of the newest change for a moment: a quest taken, every
 *    kill made ("return to..."), handed in, given up, or a request refused that the player should
 *    hear of (too far from its giver, not done yet). `questKillAt` is when a kill last counted, for
 *    the tracker's flash.
 *  - **`npcInReach`** is whoever of the zone's people we stand near enough to talk to
 *    (`Quest.TalkCells`): the HUD's prompt, and what the talk key opens.
 *  - **An escort** (design/mmo.md, *Escorts*): its giver walks with us, a player of the zone's match
 *    with an id of a traveller's (`Escort.is`), which the server says with the escort's STATE
 *    (`escortId`, null while nobody walks with us). One player in the world has each at a time: while
 *    anyone has them (the zone they wait in says so, QUEST AWAY: `travellerOut`), and once we have
 *    brought them home, they no longer stand where they waited, for us (`standsHere`: nobody draws or
 *    talks to them there). Fallen, the escort has failed: it is no longer ours, and they are back
 *    there for whoever reaches them first. `escortHome` is the escort just brought home, for the
 *    renderer to put up their thanks.
 */
trait Quests { this: GameClient =>
  /** Our quests, as our zone's server last said. Read by the renderer; its methods lock. */
  val questLog = new QuestLog

  /** What the HUD says of the newest change to our quests, for a moment, or null. */
  @volatile var questNotice: Quests.Notice = _

  /** Which quest a kill last counted toward, and when (System.currentTimeMillis; 0: none yet). */
  @volatile var questKillOf: Int = -1
  @volatile var questKillAt: Long = 0L

  /** One more every time the log changes: what is drawn of it is made again when this moves. */
  @volatile var questsVersion: Int = 0

  /** The id the traveller walking with us goes by in this zone, or null (Escort). */
  @volatile var escortId: UUID = _

  /** The escort whose traveller was last brought home, and when (System.currentTimeMillis): the
    * renderer puts up their thanks once for each. */
  @volatile var escortHome: Quests.Home = _

  // Who has the traveller of each escort of the zone we are in out with them (by quest), as its server
  // last said (QUEST AWAY), or null: back where they wait. The packet thread writes, the renderer reads
  private val travellersOut = new Array[UUID](QuestDef.Count)

  /** Is the traveller of the escort `q` out walking with someone (us or anyone else), as the zone they
    * wait in last said? Allocates nothing. */
  def travellerOut(q: QuestDef): Boolean = q != null && q.isEscort && travellersOut(q.id) != null

  /** QUEST from our zone's server: our log to forget, a quest's state, a request refused, or whether a
    * traveller of the zone is out with someone. */
  private[game] def handleQuest(packet: QuestPacket): Unit = {
    // Of the zone's travellers, said to everyone in it: its player is whoever has them, not us
    if (packet.getAction == QuestAction.AWAY) {
      val q = QuestDef.get(packet.getQuest)
      if (q != null && q.isEscort) {
        travellersOut(q.id) = if (packet.getWord != 0 && !QuestPacket.Nobody.equals(packet.getPlayerId)) packet.getPlayerId else null
        questsVersion += 1
      }
      return
    }
    if (!packet.getPlayerId.equals(localPlayerId)) return
    val now = System.currentTimeMillis()
    packet.getAction match {
      case QuestAction.LOG =>
        questLog.clear()
        escortId = null
        questsVersion += 1
      case QuestAction.STATE =>
        val q = QuestDef.get(packet.getQuest)
        if (q == null || !QuestState.isOne(packet.getState)) return
        questLog.set(q.id, packet.getState, packet.getProgress)
        // Whoever walks with us on an escort, by the id they go by here; nobody, once it says otherwise
        if (q.isEscort) {
          if (questLog.isWith(q)) { if (packet.getEscortId != null) escortId = packet.getEscortId }
          else if (escortId != null && (Escort.whoIs(escortId) eq q.giver)) escortId = null
        }
        questsVersion += 1
        packet.getWord match {
          case QuestChange.ACCEPTED =>
            questNotice = new Quests.Notice(if (q.isEscort) Quests.EscortWith else Quests.Accepted, q, now)
          case QuestChange.PROGRESS =>
            questKillOf = q.id
            questKillAt = now
            if (questLog.isReady(q)) questNotice = new Quests.Notice(Quests.Ready, q, now)
          case QuestChange.TURNED_IN => questNotice = new Quests.Notice(Quests.Completed, q, now)
          case QuestChange.ABANDONED => questNotice = new Quests.Notice(Quests.Abandoned, q, now)
          case QuestChange.LOST => questNotice = new Quests.Notice(Quests.EscortLost, q, now)
          case QuestChange.DELIVERED =>
            questNotice = new Quests.Notice(Quests.EscortHome, q, now)
            escortHome = new Quests.Home(q, now)
          case _ => // told again as we arrive: nothing new
        }
      case QuestAction.REFUSED =>
        val q = QuestDef.get(packet.getQuest)
        // Only what the player can do something about: the rest are two requests crossing
        if (q != null) packet.getWord match {
          case QuestRefusal.TOO_FAR => questNotice = new Quests.Notice(Quests.TooFar, q, now)
          case QuestRefusal.NOT_READY => questNotice = new Quests.Notice(Quests.NotReady, q, now)
          case QuestRefusal.ESCORTING =>
            // Who walks with us already: the one we would have to give up first
            val walking = QuestDef.get(questLog.escorting)
            questNotice = new Quests.Notice(Quests.Escorting, if (walking != null) walking else q, now)
          // Someone else has them: whoever wants them has to take them from whoever that is
          case QuestRefusal.TAKEN => questNotice = new Quests.Notice(Quests.Taken, q, now)
          case _ =>
        }
      case _ => // what a client asks: nothing a server says
    }
  }

  /**
   * Does `who` stand where the map has them, for us? Everyone does, but a traveller (the giver of an
   * escort) out with anyone, us or someone else (they walk with whoever has them, not wait here too),
   * or home with us. Fallen, they are back. Allocates nothing: the renderer asks every frame.
   */
  def standsHere(who: NpcDef): Boolean = {
    if (who == null) return true
    val quests = QuestDef.givenBy(who)
    var i = 0
    while (i < quests.size) {
      val q = quests(i)
      if (q.isEscort && (questLog.isWith(q) || questLog.isDone(q.id) || travellersOut(q.id) != null)) return false
      i += 1
    }
    true
  }

  /** Whoever of the zone's people we could talk to now: the nearest within `Quest.TalkCells` of
    * where we stand who stands there for us (`standsHere`), while we are alive and placed in the
    * world; else null. Allocates nothing. */
  def npcInReach: Npc = {
    if (!isMmoMode || getIsDead || !isPlaced || inNeitherZone) return null
    val w = getWorld
    if (w == null || w.npcCount == 0) return null
    val at = getLocalPosition
    var nearest: Npc = null
    var least = Quest.TalkCells
    var i = 0
    while (i < w.npcCount) {
      val n = w.npcAt(i)
      val d = n.cellsFrom(at.getX, at.getY)
      if (d <= least && standsHere(n.who)) { least = d; nearest = n }
      i += 1
    }
    nearest
  }

  /** The way home of the traveller walking with us, from the zone we are in: the gate to leave by (its
    * side, "north"...), or null at home, inside a building, or with nobody walking with us. */
  def escortNextGate: String = {
    val q = QuestDef.get(questLog.escorting)
    if (q == null) null else Escort.nextGate(zoneHere, q.to)
  }

  /** Ask our zone's server for `q`, from its giver, whom we stand by (an escort: to have them walk with
    * us). */
  def acceptQuest(q: QuestDef): Unit = askQuest(QuestAction.ACCEPT, q)

  /** Ask to hand `q` in to its giver, whom we stand by. */
  def turnInQuest(q: QuestDef): Unit = askQuest(QuestAction.TURN_IN, q)

  /** Ask to give `q` up, wherever we are. */
  def abandonQuest(q: QuestDef): Unit = askQuest(QuestAction.ABANDON, q)

  private def askQuest(action: Byte, q: QuestDef): Unit =
    if (q != null && isMmoMode && localPlayerId != null)
      send(new QuestPacket(sequenceNumber.getAndIncrement(), localPlayerId, action, q.id))

  /** Nothing of our quests: a new match, the world gone into afresh, back in the lobby browser. A
    * gate keeps them (the next zone says them again, and who walks with us there). */
  private[game] def forgetQuests(): Unit = {
    questLog.clear()
    questNotice = null
    questKillOf = -1
    questKillAt = 0L
    escortId = null
    escortHome = null
    forgetTravellersOut()
  }

  /** Nothing of which of a zone's travellers are out: the zone's, and the next says its own as we arrive
    * (a crossing's cut, besides `forgetQuests`). */
  private[game] def forgetTravellersOut(): Unit = {
    java.util.Arrays.fill(travellersOut.asInstanceOf[Array[AnyRef]], null)
    questsVersion += 1
  }
}

object Quests {
  // What a notice is of
  final val Accepted: Byte = 0
  final val Ready: Byte = 1
  final val Completed: Byte = 2
  final val Abandoned: Byte = 3
  final val TooFar: Byte = 4
  final val NotReady: Byte = 5
  // An escort's (design/mmo.md, *Escorts*): its traveller walking with us, fallen (the escort failed),
  // home; and refused, another already walking with us, or them out with someone else
  final val EscortWith: Byte = 6
  final val EscortLost: Byte = 7
  final val EscortHome: Byte = 8
  final val Escorting: Byte = 9
  final val Taken: Byte = 10

  /** How long the HUD says a notice. */
  val NoticeMs = 4000L
  /** How long the tracker flashes a quest a kill counted toward. */
  val KillFlashMs = 600L

  /** An escort's traveller brought home, and when (System.currentTimeMillis). */
  final class Home(val quest: QuestDef, val atMs: Long)

  /** What the HUD says of a change to our quests: what happened, to which quest, when. */
  final class Notice(val kind: Byte, val quest: QuestDef, val atMs: Long) {
    /** A refusal, said in the berry of one; anything else is good news. */
    def refusal: Boolean = kind == TooFar || kind == NotReady || kind == Escorting || kind == Taken

    /** Bad news, said in the berry of a refusal too: a traveller fallen, the escort failed. */
    def badNews: Boolean = refusal || kind == EscortLost

    def text: String = {
      val title = I18n.questTitle(quest)
      kind match {
        case Accepted => Messages.t("Quest accepted: {0}", title)
        case Ready => Messages.t("{0}: return to {1}", title, I18n.npcName(quest.giver))
        case Completed => Messages.t("Quest complete: {0} (+{1} gold)", title, Integer.valueOf(quest.reward))
        case Abandoned => Messages.t("Quest abandoned: {0}", title)
        case TooFar => Messages.t("Too far from {0}", I18n.npcName(quest.giver))
        case NotReady => Messages.t("{0} is not done yet", title)
        case EscortWith => Messages.t("{0} walks with you: take them home to {1}", I18n.npcName(quest.giver),
          WorldRegistry.mmoZoneTitle(quest.to))
        case EscortLost => Messages.t("{0} fell: escort failed. They went back to {1}", I18n.npcName(quest.giver),
          WorldRegistry.mmoZoneTitle(quest.zone))
        case EscortHome => Messages.t("{0} is home: {1} complete (+{2} gold)", I18n.npcName(quest.giver), title,
          Integer.valueOf(quest.reward))
        case Escorting => Messages.t("{0} is walking with you already", I18n.npcName(quest.giver))
        case Taken => Messages.t("Someone else is taking {0} home", I18n.npcName(quest.giver))
        case _ => ""
      }
    }
  }
}
