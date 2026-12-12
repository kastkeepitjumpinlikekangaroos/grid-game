package com.gridgame.common.protocol

import java.util.UUID

/** What a QUEST packet says or asks (design/mmo.md, *Quests*). */
object QuestAction {
  /** Client -> its zone's server: take this quest from its giver, whom the player stands by. */
  val ACCEPT: Byte = 0
  /** Client -> server: hand this quest in to its giver, whom the player stands by, every kill made. */
  val TURN_IN: Byte = 1
  /** Client -> server: give this quest up, wherever the player is; its kills are lost. */
  val ABANDON: Byte = 2
  /** Server -> the quest's player: where they are with it now, how many kills it has, and what
    * changed ([[QuestChange]]). */
  val STATE: Byte = 3
  /** Server -> the player whose request it refused, and why ([[QuestRefusal]]). */
  val REFUSED: Byte = 4
  /** Server -> a player arriving in a zone: forget your quest log; every quest you hold follows, a
    * STATE each ([[QuestChange.SYNC]]). The quest's id means nothing. */
  val LOG: Byte = 5
  /** Server -> everyone in the zone an escort's giver waits in (design/mmo.md, *Escorts*): whether they
    * are out walking with someone (the word 1; the packet's player is whom with), and stand nowhere
    * there, or back where they wait (0; the packet's player zero). Said as it changes, and to an arrival
    * of each giver of the zone's. */
  val AWAY: Byte = 6

  def isOne(action: Byte): Boolean = action >= ACCEPT && action <= AWAY

  /** What a client may send. */
  def isRequest(action: Byte): Boolean = action == ACCEPT || action == TURN_IN || action == ABANDON
}

/** What a STATE is the news of: a client announces a change, and says nothing of a quest it is only
  * being told again. */
object QuestChange {
  /** Nothing changed: the log as it stands, told to an arrival. */
  val SYNC: Byte = 0
  /** The player took it. */
  val ACCEPTED: Byte = 1
  /** A kill counted toward it. */
  val PROGRESS: Byte = 2
  /** The player handed it in: it is done. */
  val TURNED_IN: Byte = 3
  /** The player gave it up. */
  val ABANDONED: Byte = 4
  /** An escort's giver fell (design/mmo.md, *Escorts*): it has failed, and is no longer theirs; the giver
    * is back where they waited, for whoever reaches them first. */
  val LOST: Byte = 5
  /** An escort's giver brought home: it is done. */
  val DELIVERED: Byte = 6

  def isOne(change: Byte): Boolean = change >= SYNC && change <= DELIVERED
}

/** Why the server refused a quest request. */
object QuestRefusal {
  /** Too far from the quest's giver, or its giver isn't in this zone. */
  val TOO_FAR: Byte = 0
  /** Taken already, or handed in. */
  val ALREADY: Byte = 1
  /** Not taken: nothing to hand in or give up. */
  val NOT_HELD: Byte = 2
  /** Handed in before every kill was made. */
  val NOT_READY: Byte = 3
  /** The player is dead. */
  val DEAD: Byte = 4
  /** No such quest, or nothing a client asks. */
  val UNKNOWN: Byte = 5
  /** An escort asked for while another escort's giver walks with the player: one at a time. */
  val ESCORTING: Byte = 6
  /** An escort's giver with nowhere to stand beside their giver's spot. */
  val NO_ROOM: Byte = 7
  /** An escort whose giver walks with someone else: one player in the world takes each at a time. */
  val TAKEN: Byte = 8

  def nameOf(why: Byte): String = why match {
    case TOO_FAR => "too far from its giver"
    case ALREADY => "taken already"
    case NOT_HELD => "not taken"
    case NOT_READY => "not done yet"
    case DEAD => "dead"
    case ESCORTING => "escorting someone already"
    case NO_ROOM => "no room for them to stand"
    case TAKEN => "out with someone else"
    case _ => "no such quest"
  }
}

/**
 * A quest of the MMO's world (design/mmo.md, *Quests*): a client asking its zone's server to take
 * one, hand one in or give one up, and the server's word on each quest a player holds. By TCP, to and
 * from the one player it concerns; but AWAY, to everyone in a zone, of its escort's giver.
 *
 * {{{
 * [21]     action (QuestAction)
 * [22]     the quest's id (QuestDef.id), read unsigned: 0 to 255 (QuestDef.MostIds; a signed byte until 2026-12-12)
 * [23]     STATE: where the player is with it (QuestState: none, active, done)
 * [24-25]  STATE: how many kills it has (an escort's: Escort.With while its giver walks with them)
 * [26]     STATE: what changed (QuestChange); REFUSED: why (QuestRefusal); AWAY: 1 out with the
 *          packet's player, 0 back where they wait
 * [27-42]  STATE of an escort whose giver walks with the player: the id their giver goes by in this
 *          zone (a player of its match, Escort.is); zero otherwise
 * [43-63]  zero
 * }}}
 */
class QuestPacket(
    sequenceNumber: Int,
    playerId: UUID,
    timestamp: Int,
    val action: Byte,
    val quest: Int,
    val state: Byte = 0,
    val progress: Int = 0,
    val word: Byte = 0,
    val escortId: UUID = null
) extends Packet(PacketType.QUEST, sequenceNumber, playerId, timestamp) {

  def this(sequenceNumber: Int, playerId: UUID, action: Byte, quest: Int) =
    this(sequenceNumber, playerId, Packet.getCurrentTimestamp, action, quest)

  def getAction: Byte = action
  /** The quest's id, 0 to 255. */
  def getQuest: Int = quest & 0xFF
  /** On a STATE, where the player is with the quest (QuestState). */
  def getState: Byte = state
  /** On a STATE, how many kills the quest has. */
  def getProgress: Int = progress
  /** On a STATE, what changed (QuestChange); on a REFUSED, why (QuestRefusal). */
  def getWord: Byte = word
  /** On a STATE of an escort whose giver walks with the player, the id their giver goes by in this
    * zone; else null. */
  def getEscortId: UUID = escortId

  override def serialize(): Array[Byte] = {
    val buffer = SerializeUtil.acquireBuffer()

    // [0] Packet Type
    buffer.put(packetType.id)

    // [1-4] Sequence Number
    buffer.putInt(sequenceNumber)

    // [5-20] Player ID (UUID)
    buffer.putLong(playerId.getMostSignificantBits)
    buffer.putLong(playerId.getLeastSignificantBits)

    // [21] Action, [22] the quest, [23] its state, [24-25] its kills, [26] what changed or why refused
    buffer.put(action)
    buffer.put(quest.toByte)
    buffer.put(state)
    buffer.putShort(Math.max(0, Math.min(0xFFFF, progress)).toShort)
    buffer.put(word)

    // [27-42] An escort's giver's id here, or zero
    buffer.putLong(if (escortId != null) escortId.getMostSignificantBits else 0L)
    buffer.putLong(if (escortId != null) escortId.getLeastSignificantBits else 0L)

    // [43-63] Reserved
    buffer.put(new Array[Byte](21))

    buffer.array().clone()
  }
}

object QuestPacket {
  /** The server's word on a quest: where `playerId` is with it, how many kills it has, what changed,
    * and for an escort whose giver walks with them, the id their giver goes by here. */
  def state(sequenceNumber: Int, playerId: UUID, quest: Int, state: Byte, progress: Int, change: Byte,
            escortId: UUID = null): QuestPacket =
    new QuestPacket(sequenceNumber, playerId, Packet.getCurrentTimestamp, QuestAction.STATE, quest, state, progress, change, escortId)

  /** The server refusing a request about a quest, and why. */
  def refused(sequenceNumber: Int, playerId: UUID, quest: Int, why: Byte): QuestPacket =
    new QuestPacket(sequenceNumber, playerId, Packet.getCurrentTimestamp, QuestAction.REFUSED, quest, 0, 0, why)

  /** The server telling an arrival to forget its log: what they hold follows. */
  def log(sequenceNumber: Int, playerId: UUID): QuestPacket =
    new QuestPacket(sequenceNumber, playerId, Packet.getCurrentTimestamp, QuestAction.LOG, 0)

  /** The server telling a zone's players whether the giver of the escort `quest` is out walking with
    * `holder`, or (null) back where they wait. */
  def away(sequenceNumber: Int, quest: Int, holder: UUID): QuestPacket =
    new QuestPacket(sequenceNumber, if (holder != null) holder else Nobody, Packet.getCurrentTimestamp, QuestAction.AWAY,
      quest, 0, 0, if (holder != null) 1.toByte else 0.toByte)

  /** The player of an AWAY saying nobody: the giver is back. */
  val Nobody: UUID = new UUID(0L, 0L)
}
