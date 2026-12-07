package com.gridgame.common.protocol

import com.gridgame.common.model.Arena

import java.nio.ByteBuffer
import java.nio.charset.StandardCharsets
import java.util.UUID

/** What an ARENA packet says or asks (design/mmo.md, *The tavern's pit*). */
object ArenaAction {
  // ── A client's requests: to the zone's server, in a tavern (LEAVE: to the bout's match server) ──

  /** Challenge the room to a bout of the kind in [22] (`Arena.Duel`, `Teams`, `Brawl`). */
  final val POST: Byte = 0
  /** Take a seat in the challenge, on the side in [22] (three a side's team; a duel and a free-for-all seat anyone
    * in the first free seat). */
  final val JOIN: Byte = 1
  /** Give up my seat, while the seats aren't fixed. */
  final val UNSEAT: Byte = 2
  /** Call my challenge off, while the seats aren't fixed. */
  final val CALL_OFF: Byte = 3
  /** Fix the seats of my free-for-all and open the book (three or more seated). */
  final val BEGIN: Byte = 4
  /** Offer odds: [22] the side, [23] the odds (their place on `Arena.Ladder`), [26-29] the gold I put up. */
  final val OFFER: Byte = 5
  /** Back an offer: [22] its number, [26-29] my stake. */
  final val BACK: Byte = 6
  /** Take my offer [22] off the book: what nobody backed of it, back to me. */
  final val WITHDRAW: Byte = 7
  /** Take me to watch the bout being fought. */
  final val WATCH: Byte = 8
  /** Out of the bout I fight or watch, and back to the tavern (a fighter's is a forfeit). */
  final val LEAVE: Byte = 9

  // ── The server's word: the pit as it stands, to everyone in the tavern, and a notice to one player ──

  /** The pit's head: [22] its phase, [23] the kind, [24] who won (a side; 255 none), [25] the bout's map (a lobby
    * map's index), [26-29] ms left of the phase (0: none), [30-33] the state's number, [34-37] how many seats, offers
    * and bets follow (each a byte: seats << 16 | offers << 8 | bets), [59] 1 while the bout can be watched. Then a
    * SEAT for each taken seat, an OFFER_STATE an offer and a BET a bet, then END: the whole of it is taken at END. */
  final val STATE: Byte = 10
  /** A taken seat: the packet's player is the fighter, [22] the seat, [23] its side, [24] their character, [25]
    * flags (1 the challenger, 2 in the bout, 4 gone from it), [38-58] their name. */
  final val SEAT: Byte = 11
  /** An offer on the book: the packet's player offered it, [22] its number, [23] the side, [24] the odds, [25] 1 if
    * taken off, [26-29] the gold put up, [30-33] what nobody has backed yet, [34-37] the stakes backing it, [38-58]
    * whose name. */
  final val OFFER_STATE: Byte = 12
  /** A bet: the packet's player backed, [22] the offer, [26-29] the stake, [30-33] what it wins, [38-58] whose name. */
  final val BET: Byte = 13
  /** The state's end: [30-33] its number, the same as its STATE's. */
  final val END: Byte = 14
  /** A notice to one player (the packet's): [22] what happened (`Arena.Word`), [23] why (`Arena.Refusal`, a
    * refusal's), [24] the side it is about, [25] the odds, [26-29] gold (what came back, was put in or lost),
    * [30-33] what it comes to for them (signed), [38-58] a name it names (whoever won). */
  final val WORD: Byte = 15

  def isOne(action: Byte): Boolean = action >= POST && action <= WORD

  /** What a client may send. */
  def isRequest(action: Byte): Boolean = action >= POST && action <= LEAVE

  def nameOf(action: Byte): String = action match {
    case POST => "POST"
    case JOIN => "JOIN"
    case UNSEAT => "UNSEAT"
    case CALL_OFF => "CALL_OFF"
    case BEGIN => "BEGIN"
    case OFFER => "OFFER"
    case BACK => "BACK"
    case WITHDRAW => "WITHDRAW"
    case WATCH => "WATCH"
    case LEAVE => "LEAVE"
    case STATE => "STATE"
    case SEAT => "SEAT"
    case OFFER_STATE => "OFFER_STATE"
    case BET => "BET"
    case END => "END"
    case WORD => "WORD"
    case _ => "?"
  }
}

/**
 * The pit of a town's tavern in the MMO's world (design/mmo.md, *The tavern's pit*): a client's requests (a challenge
 * posted, a seat taken or given up, odds offered, a bet, watching, leaving a bout), the pit as it stands, to everyone
 * in the tavern (a STATE, a SEAT a seat, an OFFER_STATE an offer, a BET a bet, an END), and a notice to one player
 * (WORD). By TCP, on a player's connection to the zone they are in (or, LEAVE, to the bout's match server).
 *
 * {{{
 * [21]     action (ArenaAction)
 * [22]     POST: the kind; JOIN: the side; OFFER: the side; BACK, WITHDRAW: the offer; STATE: the phase;
 *          SEAT: the seat; OFFER_STATE: the offer; BET: the offer; WORD: what happened (Arena.Word)
 * [23]     OFFER: the odds; STATE: the kind; SEAT: the side; OFFER_STATE: the side; WORD: why (Arena.Refusal)
 * [24]     STATE: who won (255: nobody); SEAT: the character; OFFER_STATE: the odds; WORD: the side
 * [25]     STATE: the bout's map; SEAT, OFFER_STATE: flags; WORD: the odds
 * [26-29]  OFFER: the gold put up; BACK: the stake; STATE: ms left of the phase; OFFER_STATE: the gold put up;
 *          BET: the stake; WORD: gold
 * [30-33]  STATE, END: the state's number; OFFER_STATE: what is left of it; BET: what it wins; WORD: the net
 * [34-37]  STATE: how many seats, offers and bets follow; OFFER_STATE: the stakes backing it
 * [38-58]  SEAT, OFFER_STATE, BET, WORD: a name (21 bytes, UTF-8)
 * [59]     STATE: 1 while the bout can be watched
 * [60-63]  zero
 * }}}
 */
class ArenaPacket(
    sequenceNumber: Int,
    playerId: UUID,
    timestamp: Int,
    val action: Byte,
    val b1: Byte = 0,
    val b2: Byte = 0,
    val b3: Byte = 0,
    val b4: Byte = 0,
    val n1: Int = 0,
    val n2: Int = 0,
    val n3: Int = 0,
    val name: String = "",
    val b5: Byte = 0
) extends Packet(PacketType.ARENA, sequenceNumber, playerId, timestamp) {

  def getAction: Byte = action

  // A client's requests
  /** POST: the kind of bout. */
  def getKind: Int = if (action == ArenaAction.STATE) b2 & 0xFF else b1 & 0xFF
  /** JOIN, OFFER: the side. */
  def getSide: Int = if (action == ArenaAction.SEAT || action == ArenaAction.OFFER_STATE) b2 & 0xFF
                     else if (action == ArenaAction.WORD) b3 & 0xFF else b1 & 0xFF
  /** OFFER: the odds' place on the ladder; OFFER_STATE: the same; WORD: the odds it is about. */
  def getOdds: Int = action match {
    case ArenaAction.OFFER => b2 & 0xFF
    case ArenaAction.OFFER_STATE => b3 & 0xFF
    case ArenaAction.WORD => b4 & 0xFF
    case _ => 0
  }
  /** BACK, WITHDRAW, OFFER_STATE, BET: the offer's number. */
  def getOffer: Int = b1 & 0xFF
  /** OFFER: the gold put up; BACK: the stake; OFFER_STATE: the gold put up; BET: the stake; WORD: gold. */
  def getGold: Int = n1

  // The state
  def getPhase: Int = b1 & 0xFF
  /** Who won, a side; -1 for nobody. */
  def getWinner: Int = { val w = b3 & 0xFF; if (w == 0xFF) -1 else w }
  def getMap: Int = b4 & 0xFF
  def getMsLeft: Int = n1
  def getVersion: Int = n2
  def getSeatCount: Int = (n3 >>> 16) & 0xFF
  def getOfferCount: Int = (n3 >>> 8) & 0xFF
  def getBetCount: Int = n3 & 0xFF
  def isWatchable: Boolean = (b5 & 1) != 0

  // A seat
  def getSeat: Int = b1 & 0xFF
  def getCharacter: Byte = b3
  def getFlags: Int = b4 & 0xFF

  // An offer
  def getPosted: Int = n1
  def getLeft: Int = n2
  def getMatched: Int = n3

  // A bet
  def getStake: Int = n1
  def getProfit: Int = n2

  // A notice
  def getWord: Int = b1 & 0xFF
  def getWhy: Int = b2 & 0xFF
  def getNet: Int = n2

  def getName: String = name

  override def serialize(): Array[Byte] = {
    val buffer = SerializeUtil.acquireBuffer()
    buffer.put(packetType.id)
    buffer.putInt(sequenceNumber)
    buffer.putLong(playerId.getMostSignificantBits)
    buffer.putLong(playerId.getLeastSignificantBits)
    // [21] the action, [22-25] its four small fields
    buffer.put(action)
    buffer.put(b1)
    buffer.put(b2)
    buffer.put(b3)
    buffer.put(b4)
    // [26-37] its three numbers
    buffer.putInt(n1)
    buffer.putInt(n2)
    buffer.putInt(n3)
    // [38-58] a name
    SerializeUtil.putText(buffer, if (name != null) name else "", ArenaPacket.NameBytes)
    // [59] a fifth small field, [60-63] reserved
    buffer.put(b5)
    buffer.put(new Array[Byte](4))
    buffer.array().clone()
  }

  override def toString: String = s"ArenaPacket{${ArenaAction.nameOf(action)} $b1 $b2 $b3 $b4 $n1 $n2 $n3" +
    s"${if (name != null && name.nonEmpty) s" '$name'" else ""}${if (b5 != 0) s" [$b5]" else ""}}"
}

object ArenaPacket {
  /** A name's field: as long as a player's name anywhere on the wire. */
  final val NameBytes = 21
  private val Nobody = new UUID(0L, 0L)

  // Seat flags
  final val Challenger = 1
  final val InTheBout = 2
  final val GoneFromIt = 4

  /** Read one from `buffer`, which stands at [21]. */
  private[protocol] def read(sequenceNumber: Int, playerId: UUID, buffer: ByteBuffer): ArenaPacket = {
    val action = buffer.get()
    val b1 = buffer.get()
    val b2 = buffer.get()
    val b3 = buffer.get()
    val b4 = buffer.get()
    val n1 = buffer.getInt()
    val n2 = buffer.getInt()
    val n3 = buffer.getInt()
    val nameBytes = new Array[Byte](NameBytes)
    buffer.get(nameBytes)
    var length = 0
    while (length < nameBytes.length && nameBytes(length) != 0) length += 1
    val name = new String(nameBytes, 0, length, StandardCharsets.UTF_8)
    val b5 = buffer.get()
    if (!ArenaAction.isOne(action)) throw new IllegalArgumentException(s"Unknown arena action: $action")
    new ArenaPacket(sequenceNumber, playerId, Packet.getCurrentTimestamp, action, b1, b2, b3, b4, n1, n2, n3, name, b5)
  }

  private def ts: Int = Packet.getCurrentTimestamp

  // ── A client's requests ────────────────────────────────────────────────────

  def post(seq: Int, playerId: UUID, kind: Int): ArenaPacket =
    new ArenaPacket(seq, playerId, ts, ArenaAction.POST, kind.toByte)
  def join(seq: Int, playerId: UUID, side: Int): ArenaPacket =
    new ArenaPacket(seq, playerId, ts, ArenaAction.JOIN, side.toByte)
  def unseat(seq: Int, playerId: UUID): ArenaPacket = new ArenaPacket(seq, playerId, ts, ArenaAction.UNSEAT)
  def callOff(seq: Int, playerId: UUID): ArenaPacket = new ArenaPacket(seq, playerId, ts, ArenaAction.CALL_OFF)
  def begin(seq: Int, playerId: UUID): ArenaPacket = new ArenaPacket(seq, playerId, ts, ArenaAction.BEGIN)
  def offer(seq: Int, playerId: UUID, side: Int, odds: Int, gold: Int): ArenaPacket =
    new ArenaPacket(seq, playerId, ts, ArenaAction.OFFER, side.toByte, odds.toByte, n1 = gold)
  def back(seq: Int, playerId: UUID, offer: Int, stake: Int): ArenaPacket =
    new ArenaPacket(seq, playerId, ts, ArenaAction.BACK, offer.toByte, n1 = stake)
  def withdraw(seq: Int, playerId: UUID, offer: Int): ArenaPacket =
    new ArenaPacket(seq, playerId, ts, ArenaAction.WITHDRAW, offer.toByte)
  def watch(seq: Int, playerId: UUID): ArenaPacket = new ArenaPacket(seq, playerId, ts, ArenaAction.WATCH)
  def leave(seq: Int, playerId: UUID): ArenaPacket = new ArenaPacket(seq, playerId, ts, ArenaAction.LEAVE)

  // ── The server's word ──────────────────────────────────────────────────────

  def state(seq: Int, phase: Int, kind: Int, winner: Int, map: Int, msLeft: Int, version: Int, seats: Int, offers: Int,
            bets: Int, watchable: Boolean): ArenaPacket =
    new ArenaPacket(seq, Nobody, ts, ArenaAction.STATE, phase.toByte, kind.toByte, (if (winner < 0) 0xFF else winner).toByte,
      map.toByte, math.max(0, msLeft), version, ((seats & 0xFF) << 16) | ((offers & 0xFF) << 8) | (bets & 0xFF), "",
      (if (watchable) 1 else 0).toByte)

  def seat(seq: Int, fighter: UUID, seat: Int, side: Int, character: Byte, flags: Int, name: String): ArenaPacket =
    new ArenaPacket(seq, fighter, ts, ArenaAction.SEAT, seat.toByte, side.toByte, character, flags.toByte, name = name)

  def offerState(seq: Int, layer: UUID, offer: Int, side: Int, odds: Int, withdrawn: Boolean, posted: Int, left: Int,
                 matched: Int, name: String): ArenaPacket =
    new ArenaPacket(seq, layer, ts, ArenaAction.OFFER_STATE, offer.toByte, side.toByte, odds.toByte,
      (if (withdrawn) 1 else 0).toByte, posted, left, matched, name)

  def bet(seq: Int, backer: UUID, offer: Int, stake: Int, profit: Int, name: String): ArenaPacket =
    new ArenaPacket(seq, backer, ts, ArenaAction.BET, offer.toByte, n1 = stake, n2 = profit, name = name)

  def end(seq: Int, version: Int): ArenaPacket = new ArenaPacket(seq, Nobody, ts, ArenaAction.END, n2 = version)

  def word(seq: Int, to: UUID, word: Int, why: Int = 0, side: Int = 0, odds: Int = 0, gold: Int = 0, net: Int = 0,
           name: String = ""): ArenaPacket =
    new ArenaPacket(seq, to, ts, ArenaAction.WORD, word.toByte, why.toByte, side.toByte, odds.toByte, gold, net, 0, name)

  /** A refusal of a request, and why (`Arena.Refusal`). */
  def refused(seq: Int, to: UUID, why: Byte): ArenaPacket = word(seq, to, Arena.Word.Refused, why = why)
}
