package com.gridgame.server.game

import com.gridgame.common.model.{Player, Quest, QuestDef, QuestLog, QuestState}
import com.gridgame.common.observability.{Attrs, Metrics}
import com.gridgame.common.protocol.{GoldSource, QuestAction, QuestChange, QuestPacket, QuestRefusal}

import java.util.UUID
import java.util.concurrent.ConcurrentHashMap

/**
 * The quests of a world that doesn't end (the MMO's zones: design/mmo.md, *Quests*). Each player of
 * the world has a quest log here (common/model `QuestLog`, which keeps the rules of one) from their
 * arrival until they go: afresh at the hub, or what they carried through a gate (`Carried.quests`).
 *
 *  - **Taken and handed in where its giver stands.** The zone's map says where each of its people
 *    stands (`WorldData.npcs`); a request to take a quest, or to hand one in, is held to the player
 *    standing within `Quest.TalkCells` of its giver (and a little more, for where the server has
 *    them: `Quest.TalkSlackCells`), alive, in the zone its giver is in. Given up from anywhere.
 *  - **A kill counts for whoever struck the last blow** (`Lives.mobKilled`): one more for each quest
 *    of theirs that counts that mob, while it is active and short of its count. Nothing for a mob
 *    killed by a shot of someone no longer in this world, a burn that is nobody's, or another mob.
 *  - **The player is told each change** by TCP (QUEST STATE: where they are with the quest, its
 *    kills, what changed), and an arrival their whole log (LOG, then a STATE each), so a client's
 *    copy is the server's. A request refused is answered with why. Each change and its word go
 *    under the log's lock, a kill's (the tick's thread) and a request's (a connection's) alike, so
 *    a player's packets about a quest are in the order things happened.
 *  - **Handed in, it pays its gold** (`QuestDef.reward`, into the player's purse: Gold.earn).
 *  - **An escort is picked up, not taken** (design/mmo.md, *Escorts*): its giver, a traveller, walks with
 *    the player from their spot (Escorts.escortBegins), one at a time, and with one player in the whole
 *    world at a time (refused `TAKEN` while anyone has them: Escorts.escortHolderOf); failed as they
 *    fall (`escortFailed`: no longer the player's, to be taken afresh by whoever reaches them first);
 *    done, and paid, as they are brought home (`escortDelivered`), never handed in; and given up from
 *    anywhere, whoever walked with the player gone. A STATE of one whose giver walks with the player says
 *    the id they go by here.
 *
 * Nobody else is told anything, but whether the escorts' givers who wait in this zone are out with
 * someone (AWAY, to everyone: Escorts.tellTravellersOut): a quest is its player's own.
 */
trait Quests { this: GameInstance =>
  // Each player's quests, while they are in this world: made as they first take one or arrive with some
  private val questLogs = new ConcurrentHashMap[UUID, QuestLog]()

  /** The quests of `playerId` in this world (made empty if they have none yet). */
  private[server] def questLogOf(playerId: UUID): QuestLog = {
    var log = questLogs.get(playerId)
    if (log == null) {
      val made = new QuestLog
      val had = questLogs.putIfAbsent(playerId, made)
      log = if (had != null) had else made
    }
    log
  }

  /** What `playerId` takes of quests through a gate: every one taken or handed in. */
  private[game] def questsCarried(playerId: UUID): Seq[QuestLog.Entry] = {
    val log = questLogs.get(playerId)
    if (log == null) Nil else log.entries
  }

  /** `player` has arrived: their quests are what they `carried` (none, at the hub afresh), and
    * their client is told its log is exactly that. */
  private[game] def questsArrive(player: Player, carried: Seq[QuestLog.Entry]): Unit = {
    val id = player.getId
    if (carried.isEmpty) questLogs.remove(id) else questLogOf(id).restore(carried)
    sendQuestLog(player)
  }

  /** `player`'s whole log, to their client: forget yours, then each quest held (an escort's giver walking
    * with them by the id they go by here); and whether each escort's giver who waits in this zone is out
    * with someone. */
  private[game] def sendQuestLog(player: Player): Unit = {
    val id = player.getId
    tellQuest(player, QuestPacket.log(outbox.nextSeq(), id))
    questsCarried(id).foreach(e => tellQuest(player, QuestPacket.state(outbox.nextSeq(), id, e.quest, e.state, e.progress,
      QuestChange.SYNC, escortIdFor(id, QuestDef.get(e.quest)))))
    escortsWaitingHere.foreach(q => tellQuest(player, QuestPacket.away(outbox.nextSeq(), q.id, escortHolderOf(q))))
  }

  /** `playerId` is out of this world (they left, or crossed out carrying their log): forgotten here. */
  private[game] def forgetQuestsOf(playerId: UUID): Unit = questLogs.remove(playerId)

  /** Everyone's, as the world stops. */
  private[game] def forgetQuests(): Unit = questLogs.clear()

  private[game] def tellQuest(player: Player, packet: QuestPacket): Unit =
    try outbox.sendRaw(packet.serialize(), true, player) catch { case _: Exception => }

  /** Where `player` is with `q` now, to their client, and what changed (an escort's giver walking with
    * them by the id they go by here). */
  private def tellQuestState(player: Player, q: QuestDef, log: QuestLog, change: Byte): Unit =
    tellQuest(player, QuestPacket.state(outbox.nextSeq(), player.getId, q.id, log.state(q.id), log.progress(q.id), change,
      if (q.isEscort && log.isWith(q)) escortIdFor(player.getId, q) else null))

  /** The giver of `owner`'s escort `q` fell (Escorts.escortFell): it has failed, and is no longer theirs
    * (the giver back where they waited, for whoever reaches them first), and `owner` told. */
  private[game] def escortFailed(owner: Player, q: QuestDef): Unit = {
    val log = questLogs.get(owner.getId)
    if (log == null) return
    log.synchronized { if (log.fail(q)) tellQuestState(owner, q, log, QuestChange.LOST) }
  }

  /** `owner`'s take of the escort `q` lost a race with someone elsewhere in the world, who has its giver
    * (Escorts.escortCalledOff): as if never taken, and `owner` told someone else has them. */
  private[game] def escortTakenFirst(owner: Player, q: QuestDef): Unit = {
    val log = questLogs.get(owner.getId)
    if (log == null) return
    log.synchronized {
      if (log.fail(q)) {
        tellQuestState(owner, q, log, QuestChange.SYNC)
        tellQuest(owner, QuestPacket.refused(outbox.nextSeq(), owner.getId, q.id, QuestRefusal.TAKEN))
      }
    }
  }

  /** The giver of `owner`'s escort `q` is home, standing at (x, y) (Escorts.escortHome): it is done, and
    * pays its gold there, said after it is said done. */
  private[game] def escortDelivered(owner: Player, q: QuestDef, x: Int, y: Int): Unit = {
    val log = questLogs.get(owner.getId)
    if (log == null) return
    log.synchronized {
      if (log.deliver(q)) {
        tellQuestState(owner, q, log, QuestChange.DELIVERED)
        earn(owner, q.reward, GoldSource.QUEST, x, y)
      }
    }
  }

  /** `killerId` struck the last blow on a mob with this character id: one more for each quest of
    * theirs that counts it, and their client told. Nothing for a killer not in this world. */
  private[game] def questKill(killerId: UUID, mobCharacter: Byte): Unit = {
    if (killerId == null) return
    val log = questLogs.get(killerId)
    if (log == null) return
    val killer = registry.get(killerId)
    if (killer == null) return
    log.killed(mobCharacter, q => tellQuestState(killer, q, log, QuestChange.PROGRESS))
  }

  /** Is `player` standing by `q`'s giver, in this zone? */
  private def byGiverOf(player: Player, q: QuestDef): Boolean = {
    val w = world
    if (w == null) return false
    val npc = w.npc(q.giver.key)
    val at = player.getPosition
    Quest.inReach(npc, at.getX, at.getY, Quest.TalkSlackCells)
  }

  /**
   * What `player`'s client asks about a quest (QUEST ACCEPT, TURN_IN, ABANDON), judged against the
   * server's own view: the quest there is, the player alive and by its giver (but to give one up),
   * and their log allowing it. Taken, their client is told the quest's state; refused, why.
   */
  private[game] def questRequest(player: Player, packet: QuestPacket): Unit = {
    // Quests are the world's: a match has none, and says nothing of them
    if (!persistent) return
    val id = player.getId
    val action = packet.getAction
    val q = QuestDef.get(packet.getQuest)
    def what: String = action match {
      case QuestAction.ACCEPT => "taking"
      case QuestAction.TURN_IN => "handing in"
      case QuestAction.ABANDON => "giving up"
      case other => s"action $other on"
    }
    def refuse(why: Byte): Unit = {
      Metrics.validationFailed.add(1L, Attrs.VfQuest)
      journal.refused(player, s"quest refused (${QuestRefusal.nameOf(why)}): $what ${if (q != null) s"'${q.title}'" else s"quest ${packet.getQuest}"}")
      tellQuest(player, QuestPacket.refused(outbox.nextSeq(), id, packet.getQuest, why))
    }
    if (q == null || !QuestAction.isRequest(action)) return refuse(QuestRefusal.UNKNOWN)
    val log = questLogOf(id)
    // The change and its word to the player under the log's own lock, as a kill's are (QuestLog.killed
    // calls back under it): what the player is sent about a quest goes out in the order it happened.
    // Told outside it, a kill counted on the tick's thread between a request's change and its word
    // could be said first, and the client left a kill behind until the next
    log.synchronized(action match {
      case QuestAction.ACCEPT if q.isEscort =>
        // Picked up from where they stand: one at a time for a player, and one player in the world at a
        // time for them. Who has them and the taking, under one lock: two asking at once, one has them
        if (player.isDead) refuse(QuestRefusal.DEAD)
        else if (!byGiverOf(player, q)) refuse(QuestRefusal.TOO_FAR)
        else if (log.state(q.id) == QuestState.Done || log.isWith(q)) refuse(QuestRefusal.ALREADY)
        else if (log.escorting >= 0) refuse(QuestRefusal.ESCORTING)
        else escortTakeLock.synchronized {
          val holder = escortHolderOf(q)
          if (holder != null && !holder.equals(id)) refuse(QuestRefusal.TAKEN)
          else {
            val spot = world.npc(q.giver.key)
            if (!log.pickUp(q)) refuse(QuestRefusal.ALREADY)
            else if (escortBegins(player, q, spot.x, spot.y) == null) {
              // Nowhere for them to stand: as it was
              log.set(q.id, QuestState.None, 0)
              refuse(QuestRefusal.NO_ROOM)
            } else {
              journal.note(player, s"took the escort '${q.title}' from ${q.giver.name}, home to ${q.to}")
              tellQuestState(player, q, log, QuestChange.ACCEPTED)
              escortTaken(q, id)
            }
          }
        }
      case QuestAction.TURN_IN if q.isEscort =>
        // An escort is done as its giver is brought home, never handed in
        refuse(QuestRefusal.UNKNOWN)
      case QuestAction.ACCEPT =>
        if (player.isDead) refuse(QuestRefusal.DEAD)
        else if (!byGiverOf(player, q)) refuse(QuestRefusal.TOO_FAR)
        else if (!log.accept(q)) refuse(QuestRefusal.ALREADY)
        else {
          journal.note(player, s"took the quest '${q.title}' from ${q.giver.name}: ${q.count} of ${q.target.displayName}")
          tellQuestState(player, q, log, QuestChange.ACCEPTED)
        }
      case QuestAction.TURN_IN =>
        if (player.isDead) refuse(QuestRefusal.DEAD)
        else if (!byGiverOf(player, q)) refuse(QuestRefusal.TOO_FAR)
        else if (log.state(q.id) == QuestState.Done) refuse(QuestRefusal.ALREADY)
        else if (log.state(q.id) != QuestState.Active) refuse(QuestRefusal.NOT_HELD)
        else if (!log.turnIn(q)) refuse(QuestRefusal.NOT_READY)
        else {
          journal.note(player, s"handed in the quest '${q.title}' to ${q.giver.name}, for ${q.reward} gold")
          tellQuestState(player, q, log, QuestChange.TURNED_IN)
          // What it pays (Gold), earned where its giver stands
          val at = player.getPosition
          val giver = if (world != null) world.npc(q.giver.key) else null
          earn(player, q.reward, GoldSource.QUEST, if (giver != null) giver.x else at.getX, if (giver != null) giver.y else at.getY)
        }
      case _ =>
        if (!log.abandon(q)) refuse(QuestRefusal.NOT_HELD)
        else {
          journal.note(player, s"gave up the quest '${q.title}'")
          // An escort's giver walking with them goes back to where they were picked up, for anyone to take
          if (q.isEscort) {
            val walking = escortStateOf(id)
            if (walking != null && (walking.quest eq q)) dismissEscortOf(id, "their escort was given up")
            escortOver(q, id)
          }
          tellQuestState(player, q, log, QuestChange.ABANDONED)
        }
    })
  }
}
