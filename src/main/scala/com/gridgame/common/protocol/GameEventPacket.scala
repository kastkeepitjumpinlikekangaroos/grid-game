package com.gridgame.common.protocol

import com.gridgame.common.Constants

import java.util.UUID

object GameEvent {
  val KILL: Byte = 0
  val TIME_SYNC: Byte = 1
  val GAME_OVER: Byte = 2
  val SCORE_ENTRY: Byte = 3
  val SCORE_END: Byte = 4
  val RESPAWN: Byte = 5
  /** How long the match's opening has left, in `openingMs` (0 — it is over), and what it does
    * while it lasts, in `openingRules` (MatchOpening: a wall down the middle of the map in Teams,
    * no ability casts in a free-for-all). Sent when a match begins, when the opening ends, and to
    * anyone joining during it. */
  val MATCH_OPENING: Byte = 6
  /** The match's own id, in `targetId`: a problem report names the match it is about by it, so the
    * server can put what it saw of that match beside it (design/diagnostics.md). Sent as the match
    * begins and to anyone rejoining it. */
  val MATCH_INFO: Byte = 7
  /** In a world told by range (the MMO's: design/mmo.md, *Told only what is near*), the sight cell
    * the server has the player in, in `spawnX`, `spawnY` (common/model `Sight`: its place along the
    * screen and down it): they are told what happens within `Sight.Reach` cells of it, and forget
    * what it no longer reaches. Sent as they arrive and whenever it changes, before what the new
    * cell brings into sight. */
  val SIGHT: Byte = 8
  /** In such a world, the packet's player has gone where this client is no longer told of them. It
    * goes with the tick's datagram, so it may be lost: a player nothing is heard of for a while is
    * out of sight all the same. */
  val OUT_OF_SIGHT: Byte = 9
  /** In the MMO's world, the packet's player (the one it is sent to) and a gate between two zones
    * (design/mmo.md, *Crossing*): what became of their step onto its pad in `rank` ([[CrossingWord]]),
    * and the zone the gate leads to in `teamId` (its place in WorldRegistry.MmoAllZones, a building's inside after the nine:
    * `mmoZoneIndex`; read unsigned, `getZoneIndex`: 0 to 255, where a signed byte had room for 127). By TCP. GOING
    * comes from the zone they leave, at once: the cut in what it says, nothing of it after this taken;
    * a refusal from that zone too; TO_THE_HUB from the server they are logged in to. */
  val CROSSING: Byte = 10
  /** In an adventure's hall of the MMO's world (design/mmo.md, *Adventures*), how its waves stand, to everyone in it:
    * what in `rank` (common/model `WaveWord`), the wave in `kills`, how many of it are left in `deaths` and the
    * seconds until the next begins in `remainingSeconds`. By TCP, as each changes and to each arrival. */
  val WAVE: Byte = 11
}

/** What became of a step onto a gate's pad (GameEvent.CROSSING's `rank`). */
object CrossingWord {
  /** Out of this zone, on the way to the next: the client's screen changes now. */
  val GOING: Byte = 0
  /** Refused: they took or dealt damage too lately (Crossing.FightMs). */
  val IN_A_FIGHT: Byte = 1
  /** Refused: the zone across is full (its seats). */
  val FULL: Byte = 2
  /** Refused: no server has room to open the zone across. */
  val NO_ROOM: Byte = 3
  /** On the way, but to the hub instead: the zone across couldn't be had after all. */
  val TO_THE_HUB: Byte = 4
  /** Out of this zone (a tavern, the packet's zone) to a bout of its pit, to fight it or watch it (design/mmo.md, *The
    * tavern's pit*): the cut, as GOING is, the bout's MATCH_ASSIGN to follow. */
  val TO_THE_ARENA: Byte = 5
  /** From the server the player is logged in to: the bout they fought or watched is over for them, and they go back
    * into the tavern (the packet's zone), its MATCH_ASSIGN to follow. */
  val FROM_THE_ARENA: Byte = 6

  def isRefusal(word: Byte): Boolean = word == IN_A_FIGHT || word == FULL || word == NO_ROOM

  /** For a log line. */
  def nameOf(word: Byte): String = word match {
    case GOING => "going"
    case IN_A_FIGHT => "in_a_fight"
    case FULL => "full"
    case NO_ROOM => "no_room"
    case TO_THE_HUB => "to_the_hub"
    case TO_THE_ARENA => "to_the_arena"
    case FROM_THE_ARENA => "from_the_arena"
    case other => s"word $other"
  }
}

/**
 * 64-byte game event packet.
 * Layout:
 * [0] type=0x0A, [1-4] seq, [5-20] playerUUID (killer/subject),
 * [21] eventType, [22-23] gameId (short), [24-27] remainingSeconds (int),
 * [28-29] kills (short), [30-31] deaths (short),
 * [32-47] targetUUID (victim), [48-51] openingMs (int), [52] openingRules, [53] rank,
 * [54-55] spawnX (short), [56-57] spawnY (short), [58] teamId, [59-63] reserved
 *
 * spawnX, spawnY: where a RESPAWN brings the player back, where a KILL's victim fell (zeros from
 * a server before 2026-11-15, which didn't say), and a SIGHT's cell.
 *
 * rank: a SCORE_ENTRY's place; a KILL's victim's character, plus one (0: not said, from a server before
 * 2026-11-22; read it unsigned, `& 0xFF`: a mob's id runs past 127), for a client that doesn't know
 * the victim (killed in a zone the killer has left); a
 * CROSSING's word (CrossingWord), its zone in teamId.
 */
class GameEventPacket(
    sequenceNumber: Int,
    playerId: UUID,
    timestamp: Int,
    val eventType: Byte,
    val gameId: Short = 0,
    val remainingSeconds: Int = 0,
    val kills: Short = 0,
    val deaths: Short = 0,
    val targetId: UUID = null,
    val rank: Byte = 0,
    val spawnX: Short = 0,
    val spawnY: Short = 0,
    val teamId: Byte = 0,
    val openingMs: Int = 0,
    val openingRules: Byte = 0
) extends Packet(PacketType.GAME_EVENT, sequenceNumber, playerId, timestamp) {


  def this(sequenceNumber: Int, playerId: UUID, eventType: Byte, gameId: Short,
           remainingSeconds: Int, kills: Short, deaths: Short, targetId: UUID,
           rank: Byte, spawnX: Short, spawnY: Short) = {
    this(sequenceNumber, playerId, Packet.getCurrentTimestamp, eventType, gameId,
         remainingSeconds, kills, deaths, targetId, rank, spawnX, spawnY, 0.toByte)
  }

  def this(sequenceNumber: Int, playerId: UUID, eventType: Byte, gameId: Short,
           remainingSeconds: Int, kills: Short, deaths: Short, targetId: UUID,
           rank: Byte, spawnX: Short, spawnY: Short, teamId: Byte) = {
    this(sequenceNumber, playerId, Packet.getCurrentTimestamp, eventType, gameId,
         remainingSeconds, kills, deaths, targetId, rank, spawnX, spawnY, teamId)
  }

  def getEventType: Byte = eventType
  def getGameId: Short = gameId
  def getRemainingSeconds: Int = remainingSeconds
  def getKills: Short = kills
  def getDeaths: Short = deaths
  def getTargetId: UUID = targetId
  def getRank: Byte = rank
  def getSpawnX: Short = spawnX
  def getSpawnY: Short = spawnY
  def getTeamId: Byte = teamId
  /** CROSSING: the zone's place in `WorldRegistry.MmoAllZones` (its `teamId`), read unsigned: 0 to 255. 84 places are
    * taken (2026-12-12) and a zone brings six (itself, three insides, two adventures): read as a signed byte, as the
    * client did until 2026-12-12, a seventh zone more would have been read as nowhere and sent everyone to the hub. */
  def getZoneIndex: Int = teamId & 0xFF
  /** MATCH_OPENING: how long the opening has left, in milliseconds, and what it does. */
  def getOpeningMs: Int = openingMs
  def getOpeningRules: Byte = openingRules

  override def serialize(): Array[Byte] = {
    val buffer = SerializeUtil.acquireBuffer()

    // [0] Packet Type
    buffer.put(packetType.id)

    // [1-4] Sequence Number
    buffer.putInt(sequenceNumber)

    // [5-20] Player ID (UUID)
    buffer.putLong(playerId.getMostSignificantBits)
    buffer.putLong(playerId.getLeastSignificantBits)

    // [21] Event Type
    buffer.put(eventType)

    // [22-23] Game ID
    buffer.putShort(gameId)

    // [24-27] Remaining Seconds
    buffer.putInt(remainingSeconds)

    // [28-29] Kills
    buffer.putShort(kills)

    // [30-31] Deaths
    buffer.putShort(deaths)

    // [32-47] Target UUID
    if (targetId != null) {
      buffer.putLong(targetId.getMostSignificantBits)
      buffer.putLong(targetId.getLeastSignificantBits)
    } else {
      buffer.putLong(0L)
      buffer.putLong(0L)
    }

    // [48-51] Opening milliseconds left (MATCH_OPENING)
    buffer.putInt(openingMs)

    // [52] What the opening does (MatchOpening's rules)
    buffer.put(openingRules)

    // [53] Rank
    buffer.put(rank)

    // [54-55] Spawn X
    buffer.putShort(spawnX)

    // [56-57] Spawn Y
    buffer.putShort(spawnY)

    // [58] Team ID
    buffer.put(teamId)

    // [59-63] Reserved (5 bytes)
    buffer.put(new Array[Byte](5))

    buffer.array().clone()
  }
}
