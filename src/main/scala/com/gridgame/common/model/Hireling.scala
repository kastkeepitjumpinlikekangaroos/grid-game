package com.gridgame.common.model

import com.gridgame.common.Constants

import java.util.UUID

/**
 * The MMO's hirelings (design/mmo.md, *Hirelings*): one of a town's people hired, for gold, to walk with
 * whoever paid them for an hour. F by any of a town's people (Townsfolk) brings up what they ask; hired,
 * they leave their streets (another of the town takes their place at once: the town is never short of anyone)
 * and walk with their hirer, a character nobody plays, as a mob is, a [[Player]] of the zone's match wearing
 * the look the townsperson wore, following them through every gate and door. **Each hirer has their own**:
 * nobody's hire takes anyone from anyone else. **A hirer may have [[MostAtOnce]] at once**, each hired and paid
 * for on their own, each in a place of their own in their hirer's party (0 to MostAtOnce - 1), which a gate
 * keeps and which both ends name each by, as the id one goes by is a zone's.
 *
 * **They fight as a player of their look does**: as tough as one, their primary as often as one's and as hard,
 * at their look's pace while they are after anyone, so a fight with one is a fight with whoever plays that
 * character (but for the Q, E and R, which they never cast). They fight beside their hirer: the mobs in a fight
 * with their hirer or any of their party, as a traveller on
 * an escort does ([[Escort]]), and the players in one: **whoever does their hirer harm, or whom their hirer
 * strikes**, and whoever strikes any of the party: a fight of one of them is all of theirs. Their blows land on
 * those and on the world's mobs, and on nobody else, so they start no fight of their own; anyone may strike
 * them. **Killed, the hire is over** (that one's): the gold is spent and gone.
 * Their hirer dying, they fall with them and come back with them, as a traveller does. The hour over,
 * they go home. **Nothing outlives a visit**: leaving the world ends the hire, as it ends a purse and a quest
 * log (design/mmo.md, *Not built yet*).
 *
 * These are the rules both ends keep (the server runs them: server/game `Hires`), and how one of them is told
 * from a player: by their id.
 */
object Hireling {
  /** What a hire costs, in gold, for its hour: two thousand (the owner's number, 2026-12-07), several quests' pay,
    * as dear as a second player at their side for an hour is worth. The world's own bots save up for one
    * (server/bots WorldBots), the one thing they spend their gold on. */
  val Price: Int = 2000

  /** How many may walk with one hirer at once: a party of them, each hired and paid for on their own. */
  val MostAtOnce: Int = 6

  /** Is `place` one of a party's places (0 to MostAtOnce - 1)? What a client says it is is held to it. */
  def isPlace(place: Int): Boolean = place >= 0 && place < MostAtOnce

  /** How long a hire lasts: an hour, from the moment it is paid. */
  val ForMs: Long = 60L * 60L * 1000L

  /** How near their hirer one keeps, how far from them one goes after anyone, how far behind before they are
    * put down beside them and how long stuck: a traveller's ([[Escort]]), whose walk they walk. */
  val FollowCells: Float = Escort.FollowCells
  val GuardCells: Int = Escort.GuardCells
  val CatchUpCells: Int = Escort.CatchUpCells
  val StuckMs: Long = Escort.StuckMs

  /** How long one waits between two blows: a player's primary's wait (Constants.SHOOT_COOLDOWN_MS), as often as
    * a player of their look strikes with it. A traveller's is slower ([[Escort.AttackEveryMs]]): they help a
    * fight and don't win it, where a hireling is someone fighting it. */
  val AttackEveryMs: Int = Constants.SHOOT_COOLDOWN_MS

  /** How many times as often as their look walks one steps: after anyone, their look's own walk, as a player of
    * it chases and gets away; following their hirer with nobody to fight, a traveller's ([[Escort.Pace]]), so
    * whoever they follow seldom waits for them. */
  val FightPace: Double = 1.0
  val FollowPace: Double = Escort.Pace

  /** A mob in a fight with one or their hirer this lately is a fight of theirs (as a traveller's). */
  val EngagedMs: Long = Escort.EngagedMs

  /** A player who struck one of a party or their hirer, or whom their hirer struck, this lately is a fight of
    * the whole party's: long enough that someone who stepped back between two blows is still after them, short
    * enough that a quarrel nobody keeps up is over. */
  val FoeMs: Long = 10000L

  /** How long one lies where they fell before they are gone. */
  val FallenMs: Long = Escort.FallenMs

  // ── Who one is ──

  // Mobs are bots from 2^40 up (Mob.id), the travellers walking with someone from 2^40 + 2^29 (Escort.id) and a
  // town's people from 2^40 + 2^30 (Townsfolk.id): the hirelings are mobs from 2^40 + 2^28, below the
  // travellers, so Mob.is holds for them and neither Escort.is nor Townsfolk.is does. No zone has 2^28 mobs
  private val IdBase: Long = (1L << 40) + (1L << 28)
  private val IdTop: Long = (1L << 40) + (1L << 29)

  /** The id of the `n`th hireling a world has had walking with someone. */
  def id(n: Long): UUID = new UUID(0L, IdBase + Math.floorMod(n, IdTop - IdBase))

  /** Is this the id of a hireling walking with someone? ([[Mob.is]] holds for it too: whatever leaves a mob off
    * a tally or out of a count leaves them out with it.) Allocates nothing. */
  def is(id: UUID): Boolean = id != null && id.getMostSignificantBits == 0L && {
    val n = id.getLeastSignificantBits
    n >= IdBase && n < IdTop
  }

  /** How much health one wearing `look` has: a player's of that look (a town's people are twice as tough, and
    * one hired is no longer one of them). Both ends ask it as they give a player their character
    * (Player.setCharacterId), so a health bar is drawn against the right whole. */
  def healthOf(look: CharacterDef): Int = look.maxHealth

  /** How long of a hire running until `until` is left at `now` (0 once it is over). */
  def leftMs(until: Long, now: Long): Long = Math.max(0L, until - now)

  /** How long a hire has left as the wire carries it: a non-negative Int (a GOLD's [40-43]; an hour fits, and
    * would twenty days). */
  def onTheWire(ms: Long): Int = Math.max(0L, Math.min(Int.MaxValue.toLong, ms)).toInt

  /** May someone hire the townsperson standing at (fx, fy) from (px, py)? Within a talk of them
    * (Quest.TalkCells), with `slack` more (the server's, for where it has a player a step or two behind their
    * client). */
  def inReach(fx: Int, fy: Int, px: Int, py: Int, slack: Double = 0.0): Boolean = {
    val dx = (fx - px).toDouble
    val dy = (fy - py).toDouble
    Math.sqrt(dx * dx + dy * dy) <= Quest.TalkCells + slack
  }
}
