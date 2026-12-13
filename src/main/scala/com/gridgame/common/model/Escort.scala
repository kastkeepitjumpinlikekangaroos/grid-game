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
  def whoIs(id: UUID): NpcDef = if (!is(id)) null else NpcDef.get(npcIdOf(id))

  /** The NpcDef id of the traveller this id is (its low byte, 0 to 255), or -1 for an id that is none's. (Read
    * unsigned: a traveller of an NpcDef id past 127 was read as a negative byte until 2026-12-12, and nobody.) */
  def npcIdOf(id: UUID): Int = if (!is(id)) -1 else ((id.getLeastSignificantBits - IdBase) & 0xFF).toInt

  /** How much health one wearing `look` has ([[HealthTimes]] the look's). Both ends ask it as they give
    * a player their character (Player.setCharacterId), so a health bar is drawn against the right whole. */
  def healthOf(look: CharacterDef): Int = look.maxHealth * HealthTimes

  // ── Who may have no traveller yet ──

  /** The zones that wait in no traveller yet, nor take one in: the zones of a ring of travellers that
    * isn't whole (design/mmo.md, *Escorts*: each zone's traveller is taken home a gate or two away, and
    * a zone added before the zone its traveller is taken to has none until that zone is built, nor
    * anyone coming home to it). Empty while every zone has its traveller. The west column's ring closed with
    * the Aerie, its last zone, which wrote all three of its travellers (the Hollow's Hue home to the Tangle, the
    * Tangle's Skye home to the Aerie, the Aerie's Lady Vesper home to the Hollow). The east column's closed with the
    * Metropolis (2026-11-28), which wrote both of its travellers (the Shogunate's Meridian home to the Metropolis, the
    * Metropolis's Kodama home to the Shogunate): the Shogunate waited here from its building until then. The Arcanum's
    * ring is the Reef's (plans/mmo-bigger-world-8-zones.md): the Arcanum's traveller goes home from the Reef's town and
    * the Reef's from the Arcanum's, so the Arcanum waited here from its building (2026-12-12) until the Reef wrote both
    * (2026-12-13: Magister Proteus, the Arcanum's transmuter, waits in Low Water to go home to the Arcanum, and Wobble,
    * the Reef's jellyfish, in the Collegium to go home to the Reef). The Carnival's ring is the Ironpeaks' the same way:
    * it waited here from its building (2026-12-12) until the Ironpeaks wrote both of theirs (2026-12-13: Rosin, the
    * Carnival's fiddler, waits in Anvilgate to go home to the Carnival, and Old Ingot, the Ironpeaks' miner, in the
    * Ringside to go home to the Ironpeaks). **Empty since the Reef, the last zone of the run that made the world
    * eighteen: every zone sends a traveller and takes one in.** */
  val ringless: Set[String] = Set.empty

  // ── The way home ──

  /** The ways between every two zones of a world's grid, worked out once: how many gates the shortest
    * way has, and the gate to leave each zone by on it. A step is a gate between two zones side by
    * side (`neighbour`, a zone and a side: the zone past that side, or null for none), so a way goes
    * round an empty cell of the grid and never into it. Where two ways are as short, the first gate
    * on it is east or west before north or south (across the world, the way along a row first). */
  private[model] final class Ways(zones: Seq[String], neighbour: (String, String) => String) {
    private val Sides = Array("east", "west", "south", "north")
    private val n = zones.size
    private val index: Map[String, Int] = zones.zipWithIndex.toMap
    // the zone past each side of each zone, by its place in `zones` (-1: none)
    private val next: Array[Array[Int]] = Array.tabulate(n, Sides.length) { (i, s) =>
      val there = neighbour(zones(i), Sides(s))
      if (there == null) -1 else index.getOrElse(there, -1)
    }
    // gates(a)(b): the fewest gates from a to b, by a walk out from b a ring at a time (-1: no way)
    private val gates: Array[Array[Int]] = Array.tabulate(n) { b =>
      val d = Array.fill(n)(-1)
      d(b) = 0
      var ring = List(b)
      while (ring.nonEmpty) {
        ring = for (z <- ring; s <- Sides.indices.toList; o = next(z)(s) if o >= 0 && d(o) < 0) yield { d(o) = d(z) + 1; o }
      }
      d
    }.transpose
    // first(a)(b): the side of a to leave by, toward b
    private val first: Array[Array[String]] = Array.tabulate(n, n) { (a, b) =>
      if (a == b || gates(a)(b) < 0) null
      else Sides.indices.find(s => next(a)(s) >= 0 && gates(next(a)(s))(b) == gates(a)(b) - 1).map(Sides(_)).orNull
    }

    def gatesBetween(from: String, to: String): Int = {
      val a = index.getOrElse(from, -1)
      val b = index.getOrElse(to, -1)
      if (a < 0 || b < 0) -1 else gates(a)(b)
    }

    def nextGate(from: String, to: String): String = {
      val a = index.getOrElse(from, -1)
      val b = index.getOrElse(to, -1)
      if (a < 0 || b < 0) null else first(a)(b)
    }
  }

  // The world's, on its own grid (WorldRegistry.mmoZoneCell, mmoNeighbour: design/mmo.md, *The world*)
  private lazy val world = new Ways(WorldRegistry.MmoZones, WorldRegistry.mmoNeighbour)

  /** How many gates lie between the zones `from` and `to` by the shortest way through the world's
    * gates: 0 for one zone, -1 if either is no zone of the world's grid (a building's inside, or none).
    * Allocates nothing. */
  def gatesBetween(from: String, to: String): Int = world.gatesBetween(from, to)

  /** The gate to leave the zone `from` by, on the shortest way to the zone `to` (the name of its side:
    * "north", "east", "south", "west"; where two ways are as short, east or west first), or null in
    * `to` itself, or for a zone that is none of the grid's (a building's inside: its way out is its
    * door). Allocates nothing. */
  def nextGate(from: String, to: String): String = world.nextGate(from, to)
}
