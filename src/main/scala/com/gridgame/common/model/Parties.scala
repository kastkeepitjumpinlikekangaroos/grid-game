package com.gridgame.common.model

import java.util.UUID

/**
 * Parties of players in the MMO's world (design/mmo.md, *Parties*): a player asks another to join their party, and
 * whoever accepts is **on their side**: no blow, splash, burn or trap of one lands on another, nor on another's
 * hirelings or traveller, and a party's hirelings fight for all of it. Each still has their own hirelings, up to
 * [[Hireling.MostAtOnce]] apiece, so a party of [[MostPlayers]] walks with six times that many at the most.
 *
 * The central server keeps every party (server/cluster `PartyDirector`), since its players cross from zone to zone,
 * from server to server: whoever asks first leads it, and only its leader asks anyone in or puts anyone out; anyone
 * leaves it; leaving the world leaves it. These are the rules both ends keep, and a party as both ends see it
 * ([[Parties.Shown]]).
 */
object Parties {
  /** How many players a party holds (my call, 2026-12-08: a party of six, each with six hirelings, is forty-two). */
  val MostPlayers: Int = 6

  /** How long an ask to join stands, unanswered: a minute. */
  val AskStandsMs: Long = 60000L

  /** How near another player must be to be asked to join, in cells (the server allows its slack,
    * [[AskSlackCells]]): within a few steps of us, near enough to talk to across a camp. */
  val AskCells: Double = 12.0

  /** What the server allows past [[AskCells]] (the two moved since the client looked). */
  val AskSlackCells: Double = 3.0

  /** Is (px, py) within `cells` of (x, y)? */
  def within(x: Int, y: Int, px: Int, py: Int, cells: Double): Boolean = {
    val dx = (px - x).toDouble
    val dy = (py - y).toDouble
    dx * dx + dy * dy <= cells * cells
  }

  /** May whoever stands at (px, py) ask whoever stands at (x, y), with `slack` more cells allowed? */
  def inReach(x: Int, y: Int, px: Int, py: Int, slack: Double = 0.0): Boolean = within(x, y, px, py, AskCells + slack)

  /** One of a party as both ends show them: who they are, their name, the character they play, the zone of the world
    * they are in (its place in `WorldRegistry.MmoAllZones`; -1 on their way), and whether they lead it. */
  final case class Member(id: UUID, name: String, character: Byte, zone: Int, leads: Boolean)

  /** A party as it stands: its number (the central server's, never used again), its members in the order they came
    * into it (the leader among them). Nobody in it: no party. */
  final case class Shown(number: Long, members: IndexedSeq[Member]) {
    def size: Int = members.size
    def isEmpty: Boolean = members.isEmpty
    def leader: UUID = members.find(_.leads).map(_.id).orNull

    /** Is `id` one of it? Allocates nothing. */
    def has(id: UUID): Boolean = {
      if (id == null) return false
      var i = 0
      while (i < members.length) { if (members(i).id.equals(id)) return true; i += 1 }
      false
    }
  }

  /** No party. */
  val Nobody: Shown = Shown(0L, IndexedSeq.empty)

  /** What a word to a player is about (a PARTY WORD's [22]). */
  object Word {
    /** Someone asks us to join their party (the packet's player): their name, their character. */
    final val Asked: Int = 0
    /** Our ask went to them: their name. */
    final val AskSent: Int = 1
    /** Someone came into our party: their name. */
    final val Joined: Int = 2
    /** Someone left our party: their name. */
    final val Left: Int = 3
    /** Someone was put out of our party by its leader: their name. We were: nobody's name. */
    final val PutOut: Int = 4
    /** Whoever we asked said no: their name. */
    final val Declined: Int = 5
    /** We lead our party now: the last leader left it. */
    final val Leads: Int = 6
    /** A request of ours wasn't taken: [23] why ([[Refusal]]), a name it is about. */
    final val Refused: Int = 7
    /** We came into someone's party: its leader's name. */
    final val YouJoined: Int = 8

    def isOne(w: Int): Boolean = w >= Asked && w <= YouJoined
  }

  /** Why a request was refused (a PARTY WORD REFUSED's [23]). */
  object Refusal {
    /** Nobody we may ask: not a player in this zone, or ourselves. */
    final val Nobody: Int = 0
    /** Too far from them to ask ([[AskCells]]). */
    final val TooFar: Int = 1
    /** They are in a party already. */
    final val InAParty: Int = 2
    /** Our party (or the one we would join) holds [[MostPlayers]] already. */
    final val Full: Int = 3
    /** Only the party's leader asks anyone in or puts anyone out. */
    final val NotLeader: Int = 4
    /** No ask of theirs stands for us to answer (it ran out, or was never made). */
    final val NoAsk: Int = 5
    /** They are one of our party already. */
    final val Already: Int = 6
    /** Nowhere to ask it of (no central server keeps parties: a world on its own). */
    final val NotHere: Int = 7

    def nameOf(r: Int): String = r match {
      case Nobody => "NOBODY"
      case TooFar => "TOO_FAR"
      case InAParty => "IN_A_PARTY"
      case Full => "FULL"
      case NotLeader => "NOT_LEADER"
      case NoAsk => "NO_ASK"
      case Already => "ALREADY"
      case NotHere => "NOT_HERE"
      case _ => s"?$r"
    }
  }

  /** How long a world's bot takes to say no to an ask, at the least and the most: a moment to read it, as a player
    * would (the world's bots join nobody's party: design/mmo.md, *Parties*). */
  val BotAnswersLeastMs: Long = 2000L
  val BotAnswersMostMs: Long = 6000L
}
