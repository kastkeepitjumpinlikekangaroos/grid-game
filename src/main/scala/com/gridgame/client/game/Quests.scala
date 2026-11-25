package com.gridgame.client.game

import com.gridgame.client.i18n.{I18n, Messages}
import com.gridgame.common.model.{Npc, Quest, QuestDef, QuestLog, QuestState}
import com.gridgame.common.protocol.{QuestAction, QuestChange, QuestPacket, QuestRefusal}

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

  /** QUEST from our zone's server: our log to forget, a quest's state, or a request refused. */
  private[game] def handleQuest(packet: QuestPacket): Unit = {
    if (!packet.getPlayerId.equals(localPlayerId)) return
    val now = System.currentTimeMillis()
    packet.getAction match {
      case QuestAction.LOG =>
        questLog.clear()
        questsVersion += 1
      case QuestAction.STATE =>
        val q = QuestDef.get(packet.getQuest)
        if (q == null || !QuestState.isOne(packet.getState)) return
        questLog.set(q.id, packet.getState, packet.getProgress)
        questsVersion += 1
        packet.getWord match {
          case QuestChange.ACCEPTED => questNotice = new Quests.Notice(Quests.Accepted, q, now)
          case QuestChange.PROGRESS =>
            questKillOf = q.id
            questKillAt = now
            if (questLog.isReady(q)) questNotice = new Quests.Notice(Quests.Ready, q, now)
          case QuestChange.TURNED_IN => questNotice = new Quests.Notice(Quests.Completed, q, now)
          case QuestChange.ABANDONED => questNotice = new Quests.Notice(Quests.Abandoned, q, now)
          case _ => // told again as we arrive: nothing new
        }
      case QuestAction.REFUSED =>
        val q = QuestDef.get(packet.getQuest)
        // Only what the player can do something about: the rest are two requests crossing
        if (q != null) packet.getWord match {
          case QuestRefusal.TOO_FAR => questNotice = new Quests.Notice(Quests.TooFar, q, now)
          case QuestRefusal.NOT_READY => questNotice = new Quests.Notice(Quests.NotReady, q, now)
          case _ =>
        }
      case _ => // what a client asks: nothing a server says
    }
  }

  /** Whoever of the zone's people we could talk to now: the nearest within `Quest.TalkCells` of
    * where we stand, while we are alive and placed in the world; else null. Allocates nothing. */
  def npcInReach: Npc = {
    if (!isMmoMode || getIsDead || !isPlaced || inNeitherZone) return null
    val w = getWorld
    if (w == null || w.npcCount == 0) return null
    val at = getLocalPosition
    w.npcNear(at.getX, at.getY, Quest.TalkCells)
  }

  /** Ask our zone's server for `q`, from its giver, whom we stand by. */
  def acceptQuest(q: QuestDef): Unit = askQuest(QuestAction.ACCEPT, q)

  /** Ask to hand `q` in to its giver, whom we stand by. */
  def turnInQuest(q: QuestDef): Unit = askQuest(QuestAction.TURN_IN, q)

  /** Ask to give `q` up, wherever we are. */
  def abandonQuest(q: QuestDef): Unit = askQuest(QuestAction.ABANDON, q)

  private def askQuest(action: Byte, q: QuestDef): Unit =
    if (q != null && isMmoMode && localPlayerId != null)
      send(new QuestPacket(sequenceNumber.getAndIncrement(), localPlayerId, action, q.id))

  /** Nothing of our quests: a new match, the world gone into afresh, back in the lobby browser. A
    * gate keeps them (the next zone says them again). */
  private[game] def forgetQuests(): Unit = {
    questLog.clear()
    questNotice = null
    questKillOf = -1
    questKillAt = 0L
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

  /** How long the HUD says a notice. */
  val NoticeMs = 4000L
  /** How long the tracker flashes a quest a kill counted toward. */
  val KillFlashMs = 600L

  /** What the HUD says of a change to our quests: what happened, to which quest, when. */
  final class Notice(val kind: Byte, val quest: QuestDef, val atMs: Long) {
    /** A refusal, said in the berry of one; anything else is good news. */
    def refusal: Boolean = kind == TooFar || kind == NotReady

    def text: String = {
      val title = I18n.questTitle(quest)
      kind match {
        case Accepted => Messages.t("Quest accepted: {0}", title)
        case Ready => Messages.t("{0}: return to {1}", title, I18n.npcName(quest.giver))
        case Completed => Messages.t("Quest complete: {0} (+{1} gold)", title, Integer.valueOf(quest.reward))
        case Abandoned => Messages.t("Quest abandoned: {0}", title)
        case TooFar => Messages.t("Too far from {0}", I18n.npcName(quest.giver))
        case NotReady => Messages.t("{0} is not done yet", title)
        case _ => ""
      }
    }
  }
}
