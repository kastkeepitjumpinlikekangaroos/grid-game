package com.gridgame.common.protocol

import java.nio.ByteBuffer
import java.nio.charset.StandardCharsets
import java.util.UUID

/** What a PARTY packet says or asks (design/mmo.md, *Parties*; common/model `Parties`). */
object PartyAction {
  // ── A client's requests: to the zone's server, which sends them on to the central server ──

  /** Ask whoever [22-37] names to join my party (a party of my own, if I am in none). */
  final val ASK: Byte = 0
  /** Answer the ask of whoever [22-37] names: [59] 1 to join their party, 0 to say no. */
  final val ANSWER: Byte = 1
  /** Leave my party. */
  final val LEAVE: Byte = 2
  /** Put whoever [22-37] names out of the party I lead. */
  final val PUT_OUT: Byte = 3

  // ── The server's word, to one player ──

  /** One of our party: [22-37] who, [38-58] their name, [59] their character, [60] the zone they are in (its place in
    * `WorldRegistry.MmoAllZones`; 255 on their way), [61] flags (1 they lead it). The party as it stands is every
    * MEMBER since the last END, taken at the next END. */
  final val MEMBER: Byte = 4
  /** The party's end: [62] how many MEMBERs came before it (none: we are in no party). */
  final val END: Byte = 5
  /** A notice: [22-37] who it is about, [38-58] their name, [59] what happened (`Parties.Word`), [60] why
    * (`Parties.Refusal`, a refusal's), [61] their character (an ask's). */
  final val WORD: Byte = 6

  def isOne(action: Byte): Boolean = action >= ASK && action <= WORD

  /** What a client may send. */
  def isRequest(action: Byte): Boolean = action >= ASK && action <= PUT_OUT

  def nameOf(action: Byte): String = action match {
    case ASK => "ASK"
    case ANSWER => "ANSWER"
    case LEAVE => "LEAVE"
    case PUT_OUT => "PUT_OUT"
    case MEMBER => "MEMBER"
    case END => "END"
    case WORD => "WORD"
    case _ => "?"
  }
}

/**
 * A party of players in the MMO's world (design/mmo.md, *Parties*): a client's requests (ask someone to join, answer an
 * ask, leave, put someone out), the party as it stands (a MEMBER each, then END), and a notice (WORD), to the one
 * player they concern. By TCP, on a player's connection to the zone they are in; the zone's server sends a request on
 * to the central server, which keeps every party.
 *
 * {{{
 * [21]     action (PartyAction)
 * [22-37]  ASK, PUT_OUT: whom; ANSWER: who asked; MEMBER: who; WORD: who it is about (zero: nobody)
 * [38-58]  MEMBER, WORD: their name (21 bytes, UTF-8)
 * [59]     ANSWER: 1 yes, 0 no; MEMBER: their character; WORD: what happened (Parties.Word)
 * [60]     MEMBER: the zone they are in (255: on their way); WORD: why (Parties.Refusal)
 * [61]     MEMBER: flags (1 leads); WORD: their character
 * [62]     END: how many MEMBERs came before it
 * [63]     zero
 * }}}
 */
class PartyPacket(
    sequenceNumber: Int,
    playerId: UUID,
    timestamp: Int,
    val action: Byte,
    val who: UUID = null,
    val name: String = "",
    val b1: Byte = 0,
    val b2: Byte = 0,
    val b3: Byte = 0,
    val b4: Byte = 0
) extends Packet(PacketType.PARTY, sequenceNumber, playerId, timestamp) {

  def getAction: Byte = action
  /** Whom it asks or names; null for nobody. */
  def getWho: UUID = who
  def getName: String = if (name != null) name else ""

  /** ANSWER: yes or no. */
  def isYes: Boolean = b1 != 0
  /** MEMBER: their character; WORD: an ask's asker's. */
  def getCharacter: Byte = if (action == PartyAction.WORD) b3 else b1
  /** MEMBER: the zone they are in, its place in `WorldRegistry.MmoAllZones`, or -1 on their way. */
  def getZone: Int = { val z = b2 & 0xFF; if (z == 0xFF) -1 else z }
  /** MEMBER: do they lead the party? */
  def leads: Boolean = (b3 & PartyPacket.Leads) != 0
  /** END: how many MEMBERs came before it. */
  def getCount: Int = b4 & 0xFF
  /** WORD: what happened (`Parties.Word`). */
  def getWord: Int = b1 & 0xFF
  /** WORD: why (`Parties.Refusal`). */
  def getWhy: Int = b2 & 0xFF

  override def serialize(): Array[Byte] = {
    val buffer = SerializeUtil.acquireBuffer()
    buffer.put(packetType.id)
    buffer.putInt(sequenceNumber)
    buffer.putLong(playerId.getMostSignificantBits)
    buffer.putLong(playerId.getLeastSignificantBits)
    // [21] the action, [22-37] whom
    buffer.put(action)
    val w = if (who != null) who else PartyPacket.Nobody
    buffer.putLong(w.getMostSignificantBits)
    buffer.putLong(w.getLeastSignificantBits)
    // [38-58] a name
    SerializeUtil.putText(buffer, getName, PartyPacket.NameBytes)
    // [59-62] four small fields, [63] reserved
    buffer.put(b1)
    buffer.put(b2)
    buffer.put(b3)
    buffer.put(b4)
    buffer.put(0.toByte)
    buffer.array().clone()
  }

  override def toString: String = s"PartyPacket{${PartyAction.nameOf(action)}${if (who != null) s" ${who.toString.take(8)}" else ""}" +
    s"${if (name != null && name.nonEmpty) s" '$name'" else ""} $b1 $b2 $b3 $b4}"
}

object PartyPacket {
  /** A name's field: as long as a player's name anywhere on the wire. */
  final val NameBytes = 21
  /** MEMBER's flag: they lead the party. */
  final val Leads = 1
  private val Nobody = new UUID(0L, 0L)

  /** Read one from `buffer`, which stands at [21]. */
  private[protocol] def read(sequenceNumber: Int, playerId: UUID, buffer: ByteBuffer): PartyPacket = {
    val action = buffer.get()
    val most = buffer.getLong()
    val least = buffer.getLong()
    val who = if (most == 0L && least == 0L) null else new UUID(most, least)
    val nameBytes = new Array[Byte](NameBytes)
    buffer.get(nameBytes)
    var length = 0
    while (length < nameBytes.length && nameBytes(length) != 0) length += 1
    val name = new String(nameBytes, 0, length, StandardCharsets.UTF_8)
    val b1 = buffer.get()
    val b2 = buffer.get()
    val b3 = buffer.get()
    val b4 = buffer.get()
    if (!PartyAction.isOne(action)) throw new IllegalArgumentException(s"Unknown party action: $action")
    new PartyPacket(sequenceNumber, playerId, Packet.getCurrentTimestamp, action, who, name, b1, b2, b3, b4)
  }

  private def ts: Int = Packet.getCurrentTimestamp

  // ── A client's requests ────────────────────────────────────────────────────

  def ask(seq: Int, playerId: UUID, whom: UUID): PartyPacket = new PartyPacket(seq, playerId, ts, PartyAction.ASK, whom)
  def answer(seq: Int, playerId: UUID, asker: UUID, yes: Boolean): PartyPacket =
    new PartyPacket(seq, playerId, ts, PartyAction.ANSWER, asker, b1 = (if (yes) 1 else 0).toByte)
  def leave(seq: Int, playerId: UUID): PartyPacket = new PartyPacket(seq, playerId, ts, PartyAction.LEAVE)
  def putOut(seq: Int, playerId: UUID, whom: UUID): PartyPacket = new PartyPacket(seq, playerId, ts, PartyAction.PUT_OUT, whom)

  // ── The server's word ──────────────────────────────────────────────────────

  /** One of `to`'s party: `member`, their name and character, the zone they are in (-1: on their way), and whether
    * they lead it. */
  def member(seq: Int, to: UUID, member: UUID, name: String, character: Byte, zone: Int, leads: Boolean): PartyPacket =
    new PartyPacket(seq, to, ts, PartyAction.MEMBER, member, name, character, (if (zone < 0 || zone > 254) 0xFF else zone).toByte,
      (if (leads) Leads else 0).toByte)

  /** The end of `to`'s party: `count` MEMBERs came before it. */
  def end(seq: Int, to: UUID, count: Int): PartyPacket =
    new PartyPacket(seq, to, ts, PartyAction.END, b4 = count.toByte)

  /** A notice to `to` (`Parties.Word`), about `about` (null: nobody), named `name`, with why (a refusal's) and their
    * character (an ask's). */
  def word(seq: Int, to: UUID, word: Int, about: UUID = null, name: String = "", why: Int = 0, character: Byte = 0): PartyPacket =
    new PartyPacket(seq, to, ts, PartyAction.WORD, about, name, word.toByte, why.toByte, character)
}
