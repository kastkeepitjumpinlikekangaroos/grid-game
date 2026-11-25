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

  def isOne(action: Byte): Boolean = action >= ACCEPT && action <= LOG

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

  def nameOf(why: Byte): String = why match {
    case TOO_FAR => "too far from its giver"
    case ALREADY => "taken already"
    case NOT_HELD => "not taken"
    case NOT_READY => "not done yet"
    case DEAD => "dead"
    case _ => "no such quest"
  }
}

/**
 * A quest of the MMO's world (design/mmo.md, *Quests*): a client asking its zone's server to take
 * one, hand one in or give one up, and the server's word on each quest a player holds. By TCP, to and
 * from the one player it concerns.
 *
 * {{{
 * [21]     action (QuestAction)
 * [22]     the quest's id (QuestDef.id)
 * [23]     STATE: where the player is with it (QuestState: none, active, done)
 * [24-25]  STATE: how many kills it has
 * [26]     STATE: what changed (QuestChange); REFUSED: why (QuestRefusal)
 * [27-63]  zero
 * }}}
 */
class QuestPacket(
    sequenceNumber: Int,
    playerId: UUID,
    timestamp: Int,
    val action: Byte,
    val quest: Byte,
    val state: Byte = 0,
    val progress: Int = 0,
    val word: Byte = 0
) extends Packet(PacketType.QUEST, sequenceNumber, playerId, timestamp) {

  def this(sequenceNumber: Int, playerId: UUID, action: Byte, quest: Byte) =
    this(sequenceNumber, playerId, Packet.getCurrentTimestamp, action, quest)

  def getAction: Byte = action
  def getQuest: Byte = quest
  /** On a STATE, where the player is with the quest (QuestState). */
  def getState: Byte = state
  /** On a STATE, how many kills the quest has. */
  def getProgress: Int = progress
  /** On a STATE, what changed (QuestChange); on a REFUSED, why (QuestRefusal). */
  def getWord: Byte = word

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
    buffer.put(quest)
    buffer.put(state)
    buffer.putShort(Math.max(0, Math.min(0xFFFF, progress)).toShort)
    buffer.put(word)

    // [27-63] Reserved
    buffer.put(new Array[Byte](37))

    buffer.array().clone()
  }
}

object QuestPacket {
  /** The server's word on a quest: where `playerId` is with it, how many kills it has, what changed. */
  def state(sequenceNumber: Int, playerId: UUID, quest: Byte, state: Byte, progress: Int, change: Byte): QuestPacket =
    new QuestPacket(sequenceNumber, playerId, Packet.getCurrentTimestamp, QuestAction.STATE, quest, state, progress, change)

  /** The server refusing a request about a quest, and why. */
  def refused(sequenceNumber: Int, playerId: UUID, quest: Byte, why: Byte): QuestPacket =
    new QuestPacket(sequenceNumber, playerId, Packet.getCurrentTimestamp, QuestAction.REFUSED, quest, 0, 0, why)

  /** The server telling an arrival to forget its log: what they hold follows. */
  def log(sequenceNumber: Int, playerId: UUID): QuestPacket =
    new QuestPacket(sequenceNumber, playerId, Packet.getCurrentTimestamp, QuestAction.LOG, 0)
}
