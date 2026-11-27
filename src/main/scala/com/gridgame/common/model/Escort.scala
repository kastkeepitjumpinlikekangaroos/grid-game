package com.gridgame.common.model

import com.gridgame.common.WorldRegistry

import java.util.UUID

/**
 * The MMO's escorts (design/mmo.md, *Escorts*): quests to see someone home. In each zone's town stands
 * a traveller a long way from where they belong, a roster character of another zone's ground (a
 * Pyromancer in the Necropolis, a Treant washed up in the Archipelago), who asks whoever comes by to
 * take them home: to the zone whose ground is theirs ([[QuestDef.to]]), into its town.
 *
 * Taken, they walk with whoever took them: a character nobody plays, as a mob is, a [[Player]] of the
 * zone's match, following them, setting upon whatever mob sets upon either of them, and going through
 * every gate and door with them. **One player in the whole world walks with each at a time**: while
 * someone has them, nobody else can take them, and their spot stands empty. Brought into their own town
 * alive, they are home: the quest is done, and pays. **Killed, by a mob or by any other player, the
 * escort has failed**: it is no longer their player's, and they are back where they waited, for whoever
 * reaches them first. Whoever is taking them dying, they fall with them, and the two come back together.
 *
 * These are the rules both ends keep (the server runs them: server/game `Escorts`), and how one of them
 * is told from a player: by their id, which says which traveller they are, so any client can name them.
 */
object Escort {
  // ── Where a player is with an escort they hold (QuestLog's progress for it) ──

  /** Taken, and walking with their player: an escort's progress while it is under way. */
  val With: Int = 1

  // ── How one behaves ──

  /** One is this many times as tough as the character whose look they wear: the mobs set upon them as
    * they do upon a player, and a traveller dead to the first blow of something that lumbers would be
    * a long walk back for nothing. */
  val HealthTimes: Int = 3

  /** How near their player one keeps: they walk once further off than this. */
  val FollowCells: Float = 2.5f

  /** How far from their player one goes after a mob: a fight further off is no business of theirs. */
  val GuardCells: Int = 14

  /** Further from their player than this, one is put down beside them: whoever blinked over water, or
    * ran on while they were held, has not lost them. */
  val CatchUpCells: Int = 20

  /** ...and no nearer to them in this long, though further than they follow from: stuck behind something
    * no way round was found. */
  val StuckMs: Long = 3000L

  /** How long one waits between two blows: slower than a player's primary (Constants.SHOOT_COOLDOWN_MS),
    * so they help a fight and don't win it. */
  val AttackEveryMs: Int = 800

  /** One steps this many times as often as their character walks, or as a player's walk at the least
    * (whichever is the quicker): whoever they follow never has to wait for them. */
  val Pace: Double = 1.15

  /** A mob that struck one, or their player, or was struck by either, this lately is a fight of theirs. */
  val EngagedMs: Long = 4000L

  /** How long one lies where they fell before they are gone. (They are back where they waited, free for
    * anyone to take, the moment they fall.) */
  val FallenMs: Long = 1500L

  /** How long one stands in their own town, home, before they are gone. */
  val HomeMs: Long = 4000L

  // ── Who one is ──

  // Mobs are bots from 2^40 up (Mob.id), a town's people from 2^40 + 2^30 (Townsfolk.id): the
  // travellers walking with someone are mobs from 2^40 + 2^29, below a town's people, so Mob.is holds
  // for them and Townsfolk.is doesn't. The low byte is which traveller (NpcDef.id), the rest a number
  // of the world's own
  private val IdBase: Long = (1L << 40) + (1L << 29)
  private val IdTop: Long = (1L << 40) + (1L << 30)
  private val Numbers: Long = (IdTop - IdBase) >> 8

  /** The id of the `n`th traveller a world has had walking with someone, who is `who`. */
  def id(n: Long, who: NpcDef): UUID = new UUID(0L, IdBase + (Math.floorMod(n, Numbers) << 8) + (who.id & 0xFF))

  /** Is this the id of a traveller walking with someone? ([[Mob.is]] holds for it too: whatever leaves
    * a mob off a tally or out of a count leaves them out with it.) Allocates nothing. */
  def is(id: UUID): Boolean = id != null && id.getMostSignificantBits == 0L && {
    val n = id.getLeastSignificantBits
    n >= IdBase && n < IdTop
  }

  /** Which traveller this id is, or null for an id that is none's. Allocates nothing. */
  def whoIs(id: UUID): NpcDef = if (!is(id)) null else NpcDef.get(((id.getLeastSignificantBits - IdBase) & 0xFF).toByte)

  /** How much health one wearing `look` has ([[HealthTimes]] the look's). Both ends ask it as they give
    * a player their character (Player.setCharacterId), so a health bar is drawn against the right whole. */
  def healthOf(look: CharacterDef): Int = look.maxHealth * HealthTimes

  // ── The way home ──

  // Where each of the nine zones lies on the world's three by three grid (WorldRegistry.MmoZones is in
  // rows from the north-west), and a gate between every two side by side (design/mmo.md, *The world*)
  private def place(zone: String): (Int, Int) = {
    val i = WorldRegistry.MmoZones.indexOf(zone)
    if (i < 0) null else (i % 3, i / 3)
  }

  /** How many gates lie between the zones `from` and `to` by the shortest way: 0 for one zone, -1 if
    * either is no zone of the nine. */
  def gatesBetween(from: String, to: String): Int = {
    val a = place(from)
    val b = place(to)
    if (a == null || b == null) -1 else Math.abs(a._1 - b._1) + Math.abs(a._2 - b._2)
  }

  /** The gate to leave the zone `from` by, on the shortest way to the zone `to` (the name of its side:
    * "north", "east", "south", "west"; across the world east or west first), or null in `to` itself,
    * or for a zone that is none of the nine (a building's inside: its way out is its door). */
  def nextGate(from: String, to: String): String = {
    val a = place(from)
    val b = place(to)
    if (a == null || b == null || a == b) null
    else if (b._1 > a._1) "east"
    else if (b._1 < a._1) "west"
    else if (b._2 > a._2) "south"
    else "north"
  }
}
