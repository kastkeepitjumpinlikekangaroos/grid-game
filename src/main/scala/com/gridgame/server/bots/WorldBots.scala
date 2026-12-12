package com.gridgame.server.bots

import com.gridgame.common.GameClock
import com.gridgame.common.model._
import com.gridgame.server.game.{GameInstance, GoldPile, MatchBots, MatchJournal, MobCamp, MobState, TownWays}

import java.util.UUID
import java.util.concurrent.ConcurrentHashMap
import java.util.concurrent.atomic.AtomicLong

/** A quest of the zone's as its bots act it out: who gives it, where they stand, and its mob's camps. */
private[bots] final class Errand(val npc: Npc, val quest: QuestDef, val camps: Array[MobCamp])

/** One of a world's own bots, and what it is about. All of it but `player` is the mobs' clock's own.
  * `reactMs` is how long it takes to see something and act on it, its own as a player's is. */
private[bots] final class Wanderer(val player: Player, val aggressive: Boolean, var leavesAt: Long, val reactMs: Int) {
  var doing: Int = WorldBots.Idling

  // Its eyes and hands, as a player's (WorldBots, *As a player reacts*)
  /** When its hands are next free to press anything: an attack, a cast, R, an item. */
  var handsFreeAt = 0L
  /** Held (frozen, stunned, in the air) until a moment ago: no step before then. */
  var stillUntil = 0L
  /** Someone it means to set upon, first seen at a look: set upon once it has taken them in (`noticeAt`). */
  var noticing: Player = _
  var noticeAt = 0L
  /** Where it saw what it fights at its last looks (a ring of them), and where it aims from that. */
  var seenOf: Player = _
  val seenAt = new Array[Long](WorldBots.SeenLooks)
  val seenX = new Array[Int](WorldBots.SeenLooks)
  val seenY = new Array[Int](WorldBots.SeenLooks)
  var seenCount = 0
  var aimX = 0
  var aimY = 0
  /** Its move in a fight, held as a player holds a key down (WorldBots.MoveHold...), until `moveUntil`. */
  var move = 0
  var moveDx = 0
  var moveDy = 0
  var moveUntil = 0L
  /** The step held is backing off: held only while it gains ground. */
  var retreating = false
  /** The way its last step went. */
  var lastDx = 0
  var lastDy = 0
  /** Going out of its way by a place of its own first, on a long walk (roaming): its legs are its own. */
  var hasVia = false
  var viaX = 0
  var viaY = 0
  /** Hunting: a spot of its land it wanders by before it looks for its next camp. */
  var roaming = false
  var roamX = 0
  var roamY = 0
  /** Exploring: the places it means to see (cells y * 65536 + x), which is next, and until when it looks
    * about the one it is at. */
  val sights = new Array[Int](WorldBots.MostSights)
  var sightCount = 0
  var sightNext = 0
  var lingerUntil = 0L
  /** Standing (talking to a giver, idling, mending) until then. */
  var waitUntil = 0L
  /** Hiring (WorldBots.Hiring): the one of its town's people it is walking up to, since when it has been about a
    * hire, and when it last gave one up (none is tried again for WorldBots.HireAgainMs). */
  var hireOf: Player = _
  var hireSince = 0L
  var hireGaveUpAt = 0L
  /** The quest it is acting out, how many of its mob it has killed and means to kill, the camp it is
    * clearing or walking to, and the last it cleared. */
  var errand: Errand = _
  var lastErrand: Errand = _
  var kills = 0
  var killsWanted = 0
  /** What it is owed for kills of a quest it left for another (WorldBots.nextCamp), paid at its next hand-in. */
  var owed = 0
  var camp: MobCamp = _
  var lastCamp: MobCamp = _
  /** It has come up to its camp and found nobody else at it: the camp is its own until it moves on. */
  var campClaimed = false
  /** Camps of its land it came up to and found someone else at, until when it lets them be. */
  val campsLetBe = new java.util.HashMap[MobCamp, java.lang.Long]()
  /** Since when it has stood at its camp's middle with nothing of it to fight, or 0. */
  var campIdleSince = 0L
  /** What it goes back to once mended. */
  var restFrom: Int = WorldBots.Hunting
  /** Going out of the world: through `gate`, or (null) where it stands, logging out; and since when. */
  var leaving = false
  var gate: Gate = _
  var leftAt = 0L
  /** Going, it gave its gate up (too long about it, or no way found): it logs out where it stands. */
  var gaveUpGoing = false
  /** Hunting: it has picked no camp of its land since it took its quest (WorldBots.nextCamp: its first is
    * picked by where the zone's players are, not by where it stands). */
  var farAfield = false
  /** A pile of gold it gave up walking to (it couldn't be got to), and when it set off for the one it is
    * walking to. */
  var skipPile = -1
  var pileSince = 0L
  var pile = -1

  // Where it walks, and the way there (cells y * 65536 + x, as the towns' searches write them)
  var hasGoal = false
  var goalX = 0
  var goalY = 0
  val route = new Array[Int](WorldBots.RouteCells)
  var routeLength = 0
  var routeNext = 0
  /** The cell of its way it walks straight at (an index into `route`), kept until it is there: the next is
    * picked only then, as a player walks a stretch with a key held and then turns, not a step at a time. */
  var wayK = -1
  /** When its way last took it on a cell, and how many times since it was found again. */
  var progressAt = 0L
  var reroutes = 0
  /** It gave up on its goal: nothing found would take it there. */
  var stuck = false
  var lastStep = 0L
  /** How many of its intervals the step it just took takes (Movement.intervalsFor: two across the screen). */
  var stepIntervals = 1
  /** Strolling about its town: where to next, when. */
  var strollAt = 0L
  /** Since when it has stood somewhere its town can't be walked to from (a blink, a dash or a push over
    * water or a wall), or 0. */
  var strandedSince = 0L

  // Its fight: what it strikes at (a mob, or the player it is fighting), and that player: whoever it
  // set upon, or whoever struck it, and when they were last near enough to keep after
  var target: Player = _
  /** The mob it fights, as its camp has it (its blow, when it last struck), or null. */
  var mob: MobState = _
  /** The nearest mob after it, as the last look found (what it walks away from, mending). */
  var threat: Player = _
  /** Every mob after it within `ThreatCells` at the last look: what it backs off from, all at once, where
    * each stands at each step (backing off one mob of a camp it walked into the next). */
  val threats = new Array[Player](WorldBots.MostThreats)
  var threatCount = 0
  var foe: Player = _
  var foeSeenAt = 0L
  /** When it took up its target, and last had a shot at it (a clear line, in its reach). */
  var targetSince = 0L
  var shotAt = 0L
  /** Mobs it gave up on, by id, until when: none of its shots could reach them nor it them. */
  val unreachable = new java.util.HashMap[UUID, java.lang.Long]()
  /** Walking off a fight it is losing: toward its town. */
  var fleeing = false
  val chase = new Array[Int](WorldBots.ChaseCells)
  var chaseLength = 0
  var chaseNext = 0
  var chaseGoalX = 0
  var chaseGoalY = 0
  var chasedAt = 0L
  var strafe = 1
  var strafeUntil = 0L

  var dead = false
  /** The world's other bots it saw and let be (one that sets upon whoever it sees lets most of them
    * be: it is players it is after), until when. */
  val spared = new java.util.HashMap[UUID, java.lang.Long]()

  def clearRoute(): Unit = { routeLength = 0; routeNext = 0; wayK = -1 }
  def clearChase(): Unit = { chaseLength = 0; chaseNext = 0 }
}

/**
 * A world's own bots (design/mmo.md, *Bots*): characters nobody plays who walk a zone of the MMO's world
 * as its players do, so a zone nobody else is in doesn't feel empty. Each is a `Player` of the zone's
 * match with a character a player could pick and a name a player could have (WorldBotNames), told to
 * whoever is in sight of it, struck, killed and scored as a player is, and nothing on the client tells
 * it from one. What it does is what a player of the world does:
 *
 *  - **It acts out the zone's quests**: walks to a giver and stands by them a moment, out to the land
 *    whose mob they ask for, clears that land's camps one after another (the nearer the likelier, but
 *    seldom one another bot is at or on its way to; and a camp is the first comer's: coming up to one, as
 *    a player sees who is at it, it turns for another if someone is), now and then wandering the land
 *    between two, picks up the gold its kills drop, back to the giver, paid as a player would be, and on to
 *    the next. Now and then it stands about its town, or goes exploring (a few places, the zone's wonders
 *    among them). A long way goes by places of its own, a leg at a time (`pickVia`): by the zone's ways,
 *    every bot's way between two places far apart went round by the town, on top of each other's.
 *  - **Most leave everyone be unless struck**: whoever strikes one is fought until one of them is dead
 *    or they are out of its reach a while (a player's blow always, whatever they meant by it; another
 *    of the world's bots' only if that bot is after it, not a shot at a mob that caught it on the way).
 *    **One in `AggressiveOneIn` sets upon whoever it sees** (within `SeeCells`) out in the wilds: a
 *    player every time, another of the world's bots one time in `SetUponBotsOneIn`. **No bot starts a
 *    fight in a town**, where its people would hunt it down (Towns): it strikes nobody standing in one,
 *    nor from one, but someone the town wants already. **And none shoots past anyone in the way**, in a
 *    town or out of one: whoever its shot could strike, stray or fan out onto, but whoever it fights.
 *  - **It fights as a careful player does**: one that fights from range keeps out of reach of the
 *    mobs after it (a heavy one's blow is most of its life), looking a few steps round itself for the
 *    way out; one that fights from beside them goes into a camp of heavy mobs only nearly whole and walks
 *    off before the next blow could kill it, but never off a quick one, which would bite it all the
 *    way; a mob of a camp it has had no shot at in a while (across water, behind rock) it lets be; a mob
 *    on its own cell it steps off; on its way to a giver it walks on from a slow mob after it.
 *  - **It reacts as a player does**: held (a stun, a freeze, in the air) it does nothing, nor for its
 *    reaction after (it struck in the look after it was stunned); struck, it turns on whoever struck it once
 *    it has taken the blow in; one that sets upon whoever it sees notices them first; something new to
 *    fight, it brings its aim round first; it presses one thing at a time (`oneAtATime`), aims where it saw
 *    its target a moment ago (`see`), and holds each move in a fight as a key is held, dropping it as soon as
 *    something comes too near (`fightStep`), and walks a stretch of its way at a time (`walkStep`).
 *  - **It saves its gold for a hireling** (design/mmo.md, *Hirelings*; the owner's ask, 2026-12-07): the one thing
 *    it spends gold on. Deciding what to do next with the price of one in its purse (Hireling.Price) and fewer than
 *    `MostHired` walking with it, it goes to the nearest of its town's people, stands by them a moment as a player
 *    talks, and hires them (`hireSomeone`: GameInstance.botHires, judged as a player's hire is), someone else if
 *    they stroll off or can't be got to, giving up after `HireGiveUpMs`. Its hireling walks and fights with it as
 *    with anyone, and goes with it.
 *  - **It mends when hurt**, out of reach of the camps, and walks off a fight with a player it is
 *    losing, toward its town, where whoever follows it in and strikes it is the town's to deal with.
 *  - **It dies as anyone does**, dropping all the gold it carried where it fell (Gold), and comes back
 *    in its town to go on where it left off.
 *  - **It comes and goes**: a zone has `Most` of them while nobody is in it but them and one fewer for
 *    every player, `Fewest` at the least; as the world begins they are about it already, at its camps,
 *    on its ways and in its town, and after that each comes in through a gate (or, in the hub, where
 *    players come into the world) and, after a stay of its own, goes out through one or logs out where
 *    it stands. More players come, and some go early. **One told to go goes** (`leave`): by the gate
 *    nearest by the walk, mending first, gone if it is struck down on the way, logging out where it stands
 *    if it is still about it `LeaveGiveUpMs` on.
 *  - **It goes where the zone's players are** (`pull`; design/mmo.md, *Where players are*): with anyone in
 *    the zone, whatever it chooses (the quest it takes next, the part of that quest's land it sets out for,
 *    its next camp, a place to see, the way it comes into the zone by) it chooses leaning toward what is
 *    within `PlayerNearCells` of a player, the more the nearer; and hunting a land no part of which is near
 *    any of them, it goes on to another of its quests whose land is (`nextCamp`). It has business near them:
 *    it never walks at a player or after one, and with nobody in the zone it goes where it always went.
 *
 * Its fights are the lobbies' bots': the same primary with the same wobble, its Q and E when they fit,
 * R, items (but a fence: a world's fences never come down), through a BotController of its own that
 * never runs (`fighter`), told to press them as a player's hands do (`oneAtATime`, `aim`,
 * `seesShotsComing`: the defaults are a lobby's bots', which are as they were). Its walking is its own: by its zone's ways home (WorldWays) over a long way,
 * by the towns' A* box (TownWays) over a short one and in a fight; the lobbies' bots search scratch
 * arrays the world's size, which for a zone would be 18MB a zone.
 *
 * Run on the zone's mobs' clock (Mobs.tickMobs: `onMobsClock`), after its mobs, whose camps and targets
 * it reads, every step as it falls due and a look round every Mobs.ThinkMs; a test ticks it by ticking
 * the mobs. Told of every blow that lands in the match (`sawBlow`, on whatever thread), which is how a
 * bot knows who struck it.
 */
final class WorldBots(instance: GameInstance) extends MatchBots {
  /** The fights' half: a lobby's bots' controller, never started, whose tables are its bots' own. */
  private[bots] val fighter = new BotController(instance)

  private val wanderers = new java.util.ArrayList[Wanderer]()
  @volatile private var count = 0
  // Who last struck each bot, and when (sawBlow, on any thread)
  private val struck = new ConcurrentHashMap[UUID, WorldBots.Struck]()
  /** What its bots' choices are drawn from: a test's own, for a world played the same twice. */
  private[server] var random = new java.util.Random()
  /** Where a table of the zone's ways is made (WorldWays: a walk over all its ground, a quarter of a second
    * in a zone four times as wide): on the process's thread for it, never on the mobs' clock, which this
    * runs on. A test playing a zone on a clock of its own has each made as it is asked for
    * (`WorldBots.WaysAtOnce`), or holds them back to see the zone go on without (an executor of its own). */
  private[server] var waysOn: java.util.concurrent.Executor = WorldWays.Thread

  /** Whether it keeps the zone's numbers up: its bots about it as the world begins, more coming as they
    * fall short and some going as players come. A test that stands its own bots (`addBot`) says not. */
  private[server] var populates = true
  /** How many bots the zone has with nobody else in it, and how few at the least (WorldBots.Most,
    * WorldBots.Fewest; a bench's own to measure others by). */
  private[server] var most: Int = WorldBots.Most
  /** How near a player counts as near them, and how near as near as it gets (WorldBots.PlayerNearCells,
    * PlayerCloseCells; a bench's own to measure others by). */
  private[server] var playerNear: Double = WorldBots.PlayerNearCells
  private[server] var playerClose: Double = WorldBots.PlayerCloseCells
  private[server] var fewest: Int = WorldBots.Fewest

  @volatile private var stopped = false
  private var begun = false
  private var ready = false
  private var looks = 0L
  private var nextArrivalAt = 0L
  private var town: Region = _
  // The zone's ways from its town, once they are made (`townWays`: asked for as the world's bots are first
  // run, made off this clock, and nothing of the bots begun until they are)
  private var ways: WorldWays = _
  private var townWays: WorldWays.Pending = _
  private var errands: Array[Errand] = Array.empty
  private var exits: Array[Gate] = Array.empty
  private var townSpawns: Array[Position] = Array.empty
  private var allCamps: Array[MobCamp] = Array.empty
  // Where the zone's players are (everyone with a connection: `humans`, counted once a second), the first
  // `PlayersHeeded` of them: what its bots' choices of where to go next lean toward (`pull`)
  private val playerX = new Array[Int](WorldBots.PlayersHeeded)
  private val playerY = new Array[Int](WorldBots.PlayersHeeded)
  private var playersHeeded = 0
  // A weight for each of the zone's quests, the scratch of a draw among them (`drawErrand`)
  private var errandWeights: Array[Double] = Array.empty
  private val box = new TownWays(0, 0, 2 * WorldBots.BoxHalf + 1, 2 * WorldBots.BoxHalf + 1)
  // The ways from each of the zone's gates its bots have gone out by (asked for as the first goes, made off
  // this clock, 640KB each in a zone 800 cells a side and 9MB in one of 2,960): a way out by one is then the
  // shortest there is, where the town's went round by the town. One not made yet is no table: a bot goes by
  // those there are meanwhile
  private val gateWays = new java.util.LinkedHashMap[Gate, WorldWays.Pending]()
  // A way's cells, the scratch of a search that isn't a bot's own way
  private val scratch = new Array[Int](WorldBots.RouteCells)

  // The ground a box search is over: what anyone can step on, a gate's pad none of it but the one a
  // bot is leaving by
  private object ground extends TownWays.Ground {
    var through: Gate = _
    def open(fromX: Int, fromY: Int, dx: Int, dy: Int): Boolean = {
      val world = instance.world
      world.canStep(fromX, fromY, dx, dy) && {
        val g = world.gateAt(fromX + dx, fromY + dy)
        g == null || (g eq through)
      }
    }
  }

  override def worldBotCount: Int = count

  /** What its bots have done since the world began: quests handed in, bots come in and gone out, and goals
    * given up as nothing found would take them there (the tests' and the benches'). */
  @volatile private[server] var handedIn = 0
  @volatile private[server] var arrived = 0
  @volatile private[server] var departed = 0
  @volatile private[server] var gaveUp = 0
  @volatile private[server] var stranded = 0
  @volatile private[server] var explored = 0
  /** How many times one left its quest's land for another quest's, where the zone's players are. */
  @volatile private[server] var switched = 0
  /** How those told to go went: out by a gate, logging out in its town, struck down on the way, or logging
    * out where it stood, the way too long (`LeaveGiveUpMs`); and the longest any was about it. */
  @volatile private[server] var wentByGate = 0
  @volatile private[server] var loggedOut = 0
  @volatile private[server] var struckDownGoing = 0
  @volatile private[server] var gaveUpGoing = 0
  @volatile private[server] var longestGoingMs = 0L
  /** How many hirelings its bots have hired (the tests' and the benches'). */
  @volatile private[server] var hired = 0

  /** Its bots, as they stand (the tests'). */
  private[server] def bots: Seq[Player] = { val out = Seq.newBuilder[Player]; wanderers.forEach(w => out += w.player); out.result() }

  /** Is `id` one of its bots that sets upon whoever it sees? (The tests'.) */
  private[server] def isAggressive(id: UUID): Boolean = {
    var i = 0
    while (i < wanderers.size) { if (wanderers.get(i).player.getId.equals(id)) return wanderers.get(i).aggressive; i += 1 }
    false
  }

  /** A bot of the test's at (x, y), wearing `character`, setting upon whoever it sees or not, with
    * nothing to do but stand about its town until sent (`sendOn`). Once the world has begun (its first
    * step on the mobs' clock). */
  private[server] def addBot(x: Int, y: Int, character: CharacterId, aggressive: Boolean = false, now: Long = GameClock.now()): Player = {
    val w = make(x, y, now, 0, CharacterDef.get(character.id), java.lang.Boolean.valueOf(aggressive))
    w.doing = WorldBots.Idling
    w.waitUntil = Long.MaxValue
    // (Standing where it is put: no stroll about the town either)
    w.strollAt = Long.MaxValue
    w.player
  }

  /** The bot `id` sets off on the quest the map's `npc` gives: to them to take it, or (`hunting`) out at
    * its land already with it taken (the tests'). */
  private[server] def sendOn(id: UUID, npc: String, hunting: Boolean): Unit = {
    val w = find(id)
    val e = errands.find(_.npc.npc.equalsIgnoreCase(npc)).orNull
    require(w != null && e != null, s"no bot $id or no quest of $npc's here")
    take(w, e)
    if (hunting) w.doing = WorldBots.Hunting
  }

  /** The bot `id` sets upon `foe`, as one that sets upon whoever it sees does (the tests'). */
  private[server] def setUpon(id: UUID, foe: Player): Unit = {
    val w = find(id)
    if (w != null) setFoe(w, foe, GameClock.now())
  }

  /** The bot `id` goes: leaving the world as its stay's end has it (the tests'). */
  private[server] def sendAway(id: UUID): Unit = {
    val w = find(id)
    if (w != null) leave(w, GameClock.now())
  }

  /** What the bot `id` is about (WorldBots.Idling...), or -1 (the tests'). */
  private[server] def doingOf(id: UUID): Int = {
    val w = find(id)
    if (w == null) -1 else w.doing
  }

  /** The quest the bot `id` is acting out, or null (the tests'). */
  private[server] def questOf(id: UUID): QuestDef = {
    val w = find(id)
    if (w == null || w.errand == null) null else w.errand.quest
  }

  /** Whatever the bot `id` strikes at (a mob or a player), or null (the tests'). */
  private[server] def targetOf(id: UUID): Player = {
    val w = find(id)
    if (w == null) null else w.target
  }

  /** The player the bot `id` is fighting, or null (the tests'). */
  private[server] def fighting(id: UUID): Player = foeOf(id)

  /** Would the bot `id` hold its fire at `t` (its primary, or with `abilities` its Q and E) for someone in
    * the way (the tests')? */
  private[server] def holdsFire(id: UUID, t: Player, abilities: Boolean): Boolean = {
    val w = find(id)
    w != null && bystanderInTheWay(w.player, t, GameClock.now(), abilities)
  }

  /** Where the bot `id` aims at whatever it fights (where it saw them a moment ago), or null (the tests'). */
  private[server] def aimOf(id: UUID): Position = {
    val w = find(id)
    if (w == null || w.target == null) null else new Position(w.aimX, w.aimY)
  }

  /** How long the bot `id` takes to see something and act on it, or -1 (the tests'). */
  private[server] def reactMsOf(id: UUID): Int = {
    val w = find(id)
    if (w == null) -1 else w.reactMs
  }

  /** The bot `id` goes exploring, as one does now and then between two quests (the tests'). */
  private[server] def sendExploring(id: UUID): Boolean = {
    val w = find(id)
    w != null && explore(w, GameClock.now())
  }

  /** The bot `id` decides what to do next, as it does once a quest is handed in (the tests'). */
  private[server] def decide(id: UUID): Unit = {
    val w = find(id)
    if (w != null) takeNext(w, GameClock.now())
  }

  /** The one of its town's people the bot `id` is walking up to to hire, or null (the tests'). */
  private[server] def hiringOf(id: UUID): Player = {
    val w = find(id)
    if (w == null || w.doing != WorldBots.Hiring) null else w.hireOf
  }

  /** The places the bot `id` means to see exploring, in order (the tests'). */
  private[server] def sightsOf(id: UUID): Seq[Position] = {
    val w = find(id)
    if (w == null) Nil else (0 until w.sightCount).map(i => new Position(WorldWays.xOf(w.sights(i)), WorldWays.yOf(w.sights(i))))
  }

  /** The camp the bot `id` is hunting at or walking to, as (x, y), or null (the tests'). */
  private[server] def campOf(id: UUID): (Int, Int) = {
    val w = find(id)
    if (w == null || w.camp == null) null else (w.camp.camp.x, w.camp.camp.y)
  }

  /** What the bot `id` is about, in a line (the tests' and the benches'). */
  private[server] def describe(id: UUID): String = {
    val w = find(id)
    if (w == null) return "gone"
    val pos = w.player.getPosition
    val e = w.errand
    s"doing ${w.doing} goal ${if (w.hasGoal) s"(${w.goalX},${w.goalY})" else "none"} route ${w.routeNext}/${w.routeLength} " +
      s"target ${if (w.target != null) w.target.getName + "@" + w.target.getPosition else "none"} " +
      s"threat ${if (w.threat != null) w.threat.getName else "none"} wait ${w.waitUntil} kills ${w.kills}/${w.killsWanted} " +
      (if (e != null) s"giver ${e.npc.npc}@(${e.npc.x},${e.npc.y}) ${"%.1f".format(Math.hypot(pos.getX - e.npc.x, pos.getY - e.npc.y))} away" else "") +
      s" pile ${w.pile} stuck ${w.stuck} camp ${if (w.camp != null) s"(${w.camp.camp.x},${w.camp.camp.y})" else "none"}" +
      s"${if (instance.isWanted(w.player.getId)) " WANTED" else ""}${if (w.fleeing) " fleeing" else ""}${if (w.foe != null) " foe " + w.foe.getName else ""}" +
      s"${if (w.leaving) " leaving" else ""}${if (w.hasVia) s" via (${w.viaX},${w.viaY})" else ""}" +
      s"${if (w.roaming) s" roaming (${w.roamX},${w.roamY})" else ""}" +
      s"${if (w.doing == WorldBots.Exploring) s" sight ${w.sightNext}/${w.sightCount}" else ""}" +
      s"${if (w.doing == WorldBots.Hiring) s" hiring ${if (w.hireOf != null) w.hireOf.getName + "@" + w.hireOf.getPosition else "nobody"}" else ""}" +
      s"${if (w.moveUntil > GameClock.now()) s" move ${w.move}${if (w.retreating) " back" else ""} (${w.moveDx},${w.moveDy})" else ""}" +
      s" hp ${w.player.getHealth}/${w.player.getMaxHealth}"
  }

  private def find(id: UUID): Wanderer = {
    var i = 0
    while (i < wanderers.size) { val w = wanderers.get(i); if (w.player.getId.equals(id)) return w; i += 1 }
    null
  }

  override def sawBlow(blower: UUID, victim: Player, damage: Int): Unit = {
    if (damage <= 0 || blower == null || victim == null) return
    // A hireling's blow is their hirer's (design/mmo.md, *Hirelings*): the bot turns on whoever hired them
    val by = if (Hireling.is(blower)) instance.hirerOf(blower) else blower
    val id = victim.getId
    if (by == null || !WorldBot.is(id) || by.equals(id) || Mob.is(by)) return
    // When the first of their blows landed, which is what it reacts to: timed from the last, a striker
    // whose blows came quicker than it reacts (a burn's bites) would never be turned on
    val now = GameClock.now()
    val was = struck.get(id)
    struck.put(id, new WorldBots.Struck(by, now, if (was != null && was.by.equals(by)) was.first else now))
  }

  /** With its world (GameInstance.stop): nothing more of its bots done. Their list is left to go with
    * the world: the mobs' clock may be in its last tick as the world stops, reading it. */
  override def stop(): Unit = {
    stopped = true
    fighter.stop()
    struck.clear()
  }

  override def onMobsClock(now: Long, look: Boolean): Unit = {
    if (stopped || !instance.isRunning || instance.world == null) return
    try {
      fighter.tickNow = now
      if (!begun) begin(now)
      if (!ready) return
      if (look) lookRound(now)
      var i = 0
      while (i < wanderers.size) { takeDueSteps(wanderers.get(i), now); i += 1 }
    } catch {
      // An Error too: the mobs' clock goes on, and so does the rest of the world
      case e: Throwable =>
        System.err.println(s"WorldBots: Error: $e")
        instance.journal.note(s"error in the world's bots: ${MatchJournal.describe(e)}")
    }
  }

  // ── The zone, as its bots know it ─────────────────────────────────────

  /** The world's quests, camps, gates and ways, found as its bots are first run; and as many bots as
    * it is to have, about it already. Nothing in a world with no town, no camps or nobody to ask for
    * a quest (a building's inside, a lobby's map). **The zone's ways from its town are asked for at the
    * first of these and made off this clock** (`waysOn`): until they are, this comes back with nothing
    * begun, tick after tick, and the zone's mobs and people go on as they do; its bots are about it from
    * the tick that finds them made. */
  private def begin(now: Long): Unit = {
    val world = instance.world
    if (townWays == null) {
      town = world.regions.headOption.orNull
      if (town == null || world.camps.isEmpty) { begun = true; return }
      townWays = new WorldWays.Pending(waysOn, () => WorldWays.ofTown(world))
    }
    if (!townWays.done) return
    begun = true
    ways = townWays.get
    if (ways == null) return
    allCamps = instance.mobCamps.filter(c => !c.guard && c.mobs.nonEmpty)
    errands = world.npcs.flatMap { npc =>
      val who = npc.who
      if (who == null || !ways.reaches(npc.x, npc.y)) None
      else QuestDef.givenBy(who).find(q => !q.isEscort && q.mob != null).flatMap { q =>
        val its = allCamps.filter(c => c.kind.id == q.mob && ways.reaches(c.camp.x, c.camp.y))
        if (its.isEmpty) None else Some(new Errand(npc, q, its))
      }
    }.toArray
    exits = world.gates.filter(g => !g.door && ways.reaches(g.arriveX, g.arriveY)).toArray
    // The ways from each of its gates, asked for now and made off this clock: a bot told to go goes by the
    // gate nearest it by the walk (`nearestExit`), which is theirs to say
    exits.foreach(wantWaysFrom)
    errandWeights = new Array[Double](errands.length)
    townSpawns = world.spawnPoints.filter(p => town.contains(p.getX, p.getY) && ways.reaches(p.getX, p.getY)).toArray
    if (errands.isEmpty || townSpawns.isEmpty) return
    ready = true
    val want = if (populates) wanted(humans()) else 0
    var i = 0
    while (i < want) { settle(now); i += 1 }
    nextArrivalAt = now + arrivalWait()
    instance.journal.note(s"${wanderers.size} bots of the world's own about it (${ways.reached} cells of its ground walked to from its town)")
  }

  /** How many bots the zone is to have, with `humans` players in it. */
  private def wanted(humans: Int): Int = Math.max(fewest, most - humans)

  /** How many players are in the zone: everyone with a connection (no bot, mob or townsperson has one).
    * Where they stand is noted as they are counted (the first `PlayersHeeded` of them), for `pull`. */
  private def humans(): Int = {
    var n = 0
    val it = instance.registry.getAwake.iterator()
    while (it.hasNext) {
      val q = it.next()
      if (q.getTcpChannel != null) {
        if (n < playerX.length) { val at = q.getPosition; playerX(n) = at.getX; playerY(n) = at.getY }
        n += 1
      }
    }
    playersHeeded = Math.min(n, playerX.length)
    n
  }

  /** How far (x, y) is from the nearest of the zone's players, in cells; a very long way with none in it. */
  private def cellsFromAPlayer(x: Int, y: Int): Double = {
    var best = Long.MaxValue
    var i = 0
    while (i < playersHeeded) {
      val d = distSq(x, y, playerX(i), playerY(i))
      if (d < best) best = d
      i += 1
    }
    if (best == Long.MaxValue) Double.MaxValue else Math.sqrt(best.toDouble)
  }

  /**
   * How much likelier a bot choosing where to go next is to choose something at (x, y) for where the zone's
   * players are (design/mmo.md, *Bots*, *Where players are*): one, for anything further than
   * `PlayerNearCells` from them all (and for everything, with nobody in the zone: its bots then go where they
   * always went), and more the nearer one of them it is, as the square of how many times nearer, no more
   * than it is `PlayerCloseCells` off (within that, one place is as likely as another: a bot has business
   * near a player, never with them). A zone four times as wide has its thirty bots in sixteen times the
   * ground, and a player out in it met one a quarter as often: the bots are where the players are.
   */
  private def pull(x: Int, y: Int): Double = {
    if (playersHeeded == 0) return 1.0
    val d = cellsFromAPlayer(x, y)
    if (d >= playerNear) 1.0
    else { val times = playerNear / Math.max(d, playerClose); times * times }
  }

  /** `pull` for a quest of the zone's: that of whichever of its camps is nearest a player. */
  private def pullOf(e: Errand): Double = {
    if (playersHeeded == 0) return 1.0
    var best = 1.0
    var i = 0
    while (i < e.camps.length) {
      val c = e.camps(i).camp
      val w = pull(c.x, c.y)
      if (w > best) best = w
      i += 1
    }
    best
  }

  private def arrivalWait(): Long =
    WorldBots.ArriveEveryMs / 2 + (random.nextDouble() * WorldBots.ArriveEveryMs).toLong

  private def inTown(x: Int, y: Int): Boolean = town != null && town.contains(x, y)
  private def inTown(p: Player): Boolean = inTown(p.getPosition.getX, p.getPosition.getY)

  private def distSq(ax: Int, ay: Int, bx: Int, by: Int): Long = {
    val dx = (ax - bx).toLong
    val dy = (ay - by).toLong
    dx * dx + dy * dy
  }

  private def dist(a: Player, b: Player): Float = {
    val ap = a.getPosition
    val bp = b.getPosition
    Math.sqrt(distSq(ap.getX, ap.getY, bp.getX, bp.getY).toDouble).toFloat
  }

  /** Is (x, y) further than `cells` from every camp's middle? */
  private def clearOfCamps(x: Int, y: Int, cells: Int): Boolean = {
    val most = cells.toLong * cells
    var i = 0
    while (i < allCamps.length) {
      if (distSq(x, y, allCamps(i).camp.x, allCamps(i).camp.y) <= most) return false
      i += 1
    }
    true
  }

  /** A cell anyone can stand on that the town can be walked to from, no gate's pad: (x, y), or the
    * nearest such within `cells` of it; null if none. */
  private def openNear(x: Int, y: Int, cells: Int): Position = {
    val world = instance.world
    def good(cx: Int, cy: Int) = ways.reaches(cx, cy) && world.gateAt(cx, cy) == null
    if (good(x, y)) return new Position(x, y)
    var r = 1
    while (r <= cells) {
      var dy = -r
      while (dy <= r) {
        var dx = -r
        while (dx <= r) {
          if (Math.max(Math.abs(dx), Math.abs(dy)) == r && good(x + dx, y + dy)) return new Position(x + dx, y + dy)
          dx += 1
        }
        dy += 1
      }
      r += 1
    }
    null
  }

  // ── Coming and going ───────────────────────────────────────────────────

  /** One of the zone's bots as the world begins, as though it had been about the zone all along: in
    * its town, by a giver, out at a camp of its quest's land, or on its way back from one. A quest and a
    * place drawn afresh each try (a land's camps can all be too near others for a place out of every
    * camp's reach on their ways), and the last in its town, which always has room. */
  private def settle(now: Long): Unit = {
    var tries = 0
    while (tries < WorldBots.SettleTries) {
      tries += 1
      val e = errands(random.nextInt(errands.length))
      val roll = if (tries == WorldBots.SettleTries) 0 else random.nextInt(100)
      val placed: Wanderer =
        if (roll < WorldBots.SettleInTown) {
          val s = townSpawns(random.nextInt(townSpawns.length))
          val at = openNear(s.getX + random.nextInt(9) - 4, s.getY + random.nextInt(9) - 4, 4)
          if (at == null) null
          else {
            val w = make(at.getX, at.getY, now, 50 + random.nextInt(350))
            w.doing = WorldBots.Idling
            w.waitUntil = now + WorldBots.IdleLeastMs + random.nextInt(WorldBots.IdleMostMs - WorldBots.IdleLeastMs)
            w
          }
        } else if (roll < WorldBots.SettleAtGivers) {
          val at = talkSpot(e.npc, e.npc.x + random.nextInt(7) - 3, e.npc.y + random.nextInt(7) - 3)
          if (at == null) null
          else {
            val w = make(at.getX, at.getY, now, random.nextInt(400))
            take(w, e)
            w
          }
        } else if (roll < WorldBots.SettleHunting) {
          // Out in its quest's land, somewhere of its own between the camps, past every camp's reach (it
          // picks the camp to clear from there): on the way out from the town, they all stood on its ways
          val at = landSpot(e)
          if (at == null) null
          else {
            val w = make(at.getX, at.getY, now, random.nextInt(500))
            take(w, e)
            w.doing = WorldBots.Hunting
            w
          }
        } else {
          // On its way back from a camp of its land: out past every camp's reach
          val c = e.camps(random.nextInt(e.camps.length))
          val n = Math.min(scratch.length, ways.way(c.camp.x, c.camp.y, ways.fromX, ways.fromY, scratch))
          var k = WorldBots.SettleOutCells + random.nextInt(Math.max(1, n - WorldBots.SettleOutCells))
          var found: Position = null
          while (found == null && k < n) {
            val x = WorldWays.xOf(scratch(k))
            val y = WorldWays.yOf(scratch(k))
            if (clearOfCamps(x, y, WorldBots.ClearOfCampsCells) && !inTown(x, y)) found = new Position(x, y)
            k += 4
          }
          if (found == null) null
          else {
            val w = make(found.getX, found.getY, now, random.nextInt(500))
            take(w, e)
            w.kills = w.killsWanted
            w.doing = WorldBots.HandingIn
            w
          }
        }
      if (placed != null) return
    }
  }

  /** A bot comes into the world: through one of the zone's gates, as from the zone across, or (in the
    * hub, half the time) where players come into the world, with nothing (a player arriving at the hub
    * has nothing). Off to take a quest. */
  private def arrive(now: Long): Unit = {
    // With players in the zone: by whichever of its ways in is nearest one of them (any of them, as likely
    // as another), a gate's arrival or, in the hub, its town
    var near: Gate = null
    var nearTown = false
    if (playersHeeded > 0) {
      val k = random.nextInt(playersHeeded)
      var best = if (town.hub) distSq(playerX(k), playerY(k), town.x, town.y) else Long.MaxValue
      nearTown = town.hub
      var i = 0
      while (i < exits.length) {
        val d = distSq(playerX(k), playerY(k), exits(i).arriveX, exits(i).arriveY)
        if (d < best) { best = d; near = exits(i); nearTown = false }
        i += 1
      }
    }
    val atHub = if (playersHeeded > 0) nearTown else town.hub && (exits.isEmpty || random.nextBoolean())
    val (x, y, gold) =
      if (atHub || exits.isEmpty) {
        val s = townSpawns(random.nextInt(townSpawns.length))
        (s.getX, s.getY, 0)
      } else {
        val g = if (near != null) near else exits(random.nextInt(exits.length))
        (g.arriveX, g.arriveY, random.nextInt(400))
      }
    val w = make(x, y, now, gold)
    arrived += 1
    // Safe a moment, as every arrival is (Crossing.SafeMs)
    w.player.setSafeUntil(now + Crossing.SafeMs)
    takeNext(w, now)
  }

  /** A bot made, in the match: a character a player could pick, a player's name, a stay of its own,
    * and what it has been doing elsewhere: a few kills and deaths, and `gold`. (A test may say which
    * character, and whether it sets upon whoever it sees.) */
  private def make(x: Int, y: Int, now: Long, gold: Int, wearing: CharacterDef = null,
                   setsUpon: java.lang.Boolean = null): Wanderer = {
    val id = WorldBot.id(WorldBots.made.getAndIncrement())
    val character = if (wearing != null) wearing else pickCharacter()
    val name = WorldBotNames.next(random, nameTaken)
    val p = new Player(id, name, new Position(x, y), Player.generateColorFromUUID(id), character.maxHealth, character.maxHealth)
    p.setCharacterId(character.id.id)
    val aggressive = if (setsUpon != null) setsUpon.booleanValue else random.nextInt(WorldBots.AggressiveOneIn) == 0
    instance.killTracker.set(id, random.nextInt(if (aggressive) 9 else 3), random.nextInt(5))
    fighter.addBotId(id)
    instance.registry.add(p)
    if (gold > 0) instance.botEarns(p, gold, x, y)
    // Some come in with pets, as a player who has been about the world may (design/mmo.md, *Pets*): picked by the bot's
    // own id, not the bots' random, so no other choice of theirs moves for it; a test's own bot has none
    if (wearing == null) instance.givePets(id, WorldBots.petsOf(id))
    val stay = WorldBots.StayLeastMs + (random.nextDouble() * (WorldBots.StayMostMs - WorldBots.StayLeastMs)).toLong
    val react = WorldBots.ReactLeastMs + random.nextInt(WorldBots.ReactMostMs - WorldBots.ReactLeastMs + 1)
    val w = new Wanderer(p, aggressive, now + stay, react)
    w.lastStep = now
    w.progressAt = now
    wanderers.add(w)
    count = wanderers.size
    instance.journal.note(p, s"a bot of the world's own${if (aggressive) " that sets upon whoever it sees" else ""}, " +
      s"as ${MatchJournal.characterName(character.id.id)}, at ($x,$y)")
    w
  }

  /** A character a player could pick, none of the zone's bots' if a few tries find one. */
  private def pickCharacter(): CharacterDef = {
    val all = CharacterDef.all
    var tries = 0
    var c = all(random.nextInt(all.size))
    while (tries < 6 && wearing(c.id.id)) { c = all(random.nextInt(all.size)); tries += 1 }
    c
  }

  private def wearing(character: Byte): Boolean = {
    var i = 0
    while (i < wanderers.size) { if (wanderers.get(i).player.getCharacterId == character) return true; i += 1 }
    false
  }

  private val nameTaken: String => Boolean = name => {
    var taken = false
    val it = instance.registry.getPlayerValues.iterator()
    while (!taken && it.hasNext) { if (it.next().getName.equalsIgnoreCase(name)) taken = true }
    taken
  }

  /** One told to go has gone: how long it was about it (the tests' and the benches'). */
  private def went(w: Wanderer, now: Long): Unit = if (now - w.leftAt > longestGoingMs) longestGoingMs = now - w.leftAt

  /** It goes: out through its gate, or logging out where it stands; nothing of it kept. */
  private def gone(w: Wanderer, why: String): Unit = {
    val id = w.player.getId
    instance.handler.removePlayer(id, why)
    instance.killTracker.forget(id)
    fighter.removeBotId(id)
    struck.remove(id)
    wanderers.remove(w)
    count = wanderers.size
    departed += 1
  }

  /** It is to go: out through the nearest of the zone's gates by the walk, or (in its town, or a zone with
    * no gate) logging out where it stands, a moment after it stops. **One told to go goes**: hurt, it mends
    * first, as it would before anything (`plan`); it walks by places of its own clear of the camps, as it goes
    * anywhere far, and fights only a quick mob after it on the way (`pickFight`); struck down it is gone, and
    * not back in its town to set out again (`think`); and still here `LeaveGiveUpMs` on it logs out where it
    * stands (`plan`), as a player does who can't be bothered with the walk. (In a zone 720 cells across a gate
    * was half a minute off and none of it mattered; four times as wide, a bot that walked to the gate nearest
    * as the crow flies, died on the way and began again from its town was thirty minutes going.) */
  private def leave(w: Wanderer, now: Long): Unit = {
    w.leaving = true
    w.leftAt = now
    w.doing = WorldBots.Leaving
    w.hasGoal = false
    w.hasVia = false
    w.roaming = false
    w.clearRoute()
    val pos = w.player.getPosition
    if (exits.isEmpty || (inTown(pos.getX, pos.getY) && random.nextInt(100) < WorldBots.LogOutInTown)) {
      w.gate = null
      w.waitUntil = now + 1000 + random.nextInt(2500)
    } else {
      w.gate = nearestExit(pos.getX, pos.getY)
      wantWaysFrom(w.gate)
    }
  }

  /** The gate nearest (x, y) by the walk: by each gate's own table of ways, how long the way to it is on
    * foot (a step across the screen two, as it is walked). One whose table isn't made yet, or that can't be
    * walked to from there, by how far off it is as the crow flies, taken as a walk half as long again. */
  private def nearestExit(x: Int, y: Int): Gate = {
    var best: Gate = null
    var bestWalk = Double.MaxValue
    var i = 0
    while (i < exits.length) {
      val g = exits(i)
      val table = gateWays.get(g)
      val made = if (table == null) null else table.get
      val steps = if (made == null) -1 else made.walk(x, y)
      val walk = if (steps >= 0) steps.toDouble else 1.5 * Math.sqrt(distSq(x, y, g.arriveX, g.arriveY).toDouble)
      if (walk < bestWalk) { bestWalk = walk; best = g }
      i += 1
    }
    best
  }

  /** The ways from gate `g`'s arrival are wanted: asked for the first time a bot goes out by it, and made
    * off this clock (`waysOn`). Until they are, a bot going out by it goes by the tables there are (the
    * town's, another gate's) or its own short search, as it does where a table has no way (`findWay`). */
  private def wantWaysFrom(g: Gate): Unit = {
    if (!gateWays.containsKey(g)) {
      val world = instance.world
      gateWays.put(g, new WorldWays.Pending(waysOn, () => new WorldWays(world, g.arriveX, g.arriveY)))
    }
  }

  /** How many tables of its ways are made, the town's among them, and how many were asked for (the tests'). */
  private[server] def waysMade: Int = (if (ways != null) 1 else 0) + { var n = 0; gateWays.values().forEach(p => if (p.get != null) n += 1); n }
  private[server] def waysAskedFor: Int = (if (townWays != null) 1 else 0) + gateWays.size

  /** Once a second: one more bot while the zone has fewer than it is to (one every `ArriveEveryMs` or
    * so), one going while it has more (players have come). */
  private def population(now: Long, humans: Int): Unit = {
    val want = wanted(humans)
    var staying = 0
    var soonest: Wanderer = null
    var i = 0
    while (i < wanderers.size) {
      val w = wanderers.get(i)
      if (!w.leaving) {
        staying += 1
        // (One in a fight finishes it first: the next to go is whichever of the rest is due soonest)
        if (w.target == null && !w.player.isDead && (soonest == null || w.leavesAt < soonest.leavesAt)) soonest = w
      }
      i += 1
    }
    if (staying < want && now >= nextArrivalAt) {
      arrive(now)
      nextArrivalAt = now + arrivalWait()
    } else if (staying > want && soonest != null) {
      soonest.leavesAt = Math.min(soonest.leavesAt, now)
      leave(soonest, now)
    }
  }

  // ── Looking round ──────────────────────────────────────────────────────

  private def lookRound(now: Long): Unit = {
    looks += 1
    if (looks % WorldBots.PopulationEveryLooks == 0) {
      // (Where the players are is noted as they are counted, whether or not it keeps the zone's numbers up)
      val n = humans()
      if (populates) population(now, n)
    }
    var i = 0
    while (i < wanderers.size) {
      val w = wanderers.get(i)
      think(w, now)
      // (gone in its look: the next is at this place now)
      if (i < wanderers.size && (wanderers.get(i) eq w)) i += 1
    }
  }

  private def think(w: Wanderer, now: Long): Unit = {
    val p = w.player
    if (p.isDead) {
      if (!w.dead) {
        w.dead = true
        w.target = null
        w.foe = null
        w.noticing = null
        w.fleeing = false
        w.hasGoal = false
        w.hasVia = false
        w.roaming = false
        w.moveUntil = 0L
        w.clearRoute()
        w.clearChase()
        struck.remove(p.getId)
        // Struck down on its way out of the world: gone, as a player who was leaving anyway is, and not back
        // in its town to walk out again (`leave`)
        if (w.leaving) { struckDownGoing += 1; went(w, now); gone(w, "logged out, struck down on its way out (a bot of the world's own)") }
      }
      return
    }
    if (w.dead) {
      // Back from a death, in its town: on with what it was about
      w.dead = false
      if (w.doing == WorldBots.Resting) w.doing = w.restFrom
      w.camp = null
      w.progressAt = now
      w.lastStep = now
    }
    // Somewhere nothing walks home from (a blink over water, a push over a wall): a while, and it logs out,
    // as a player would who found no way out
    if (!ways.reaches(p.getPosition.getX, p.getPosition.getY) && instance.world.gateAt(p.getPosition.getX, p.getPosition.getY) == null) {
      if (w.strandedSince == 0L) w.strandedSince = now
      else if (now - w.strandedSince > WorldBots.StrandedMs) { stranded += 1; gone(w, "logged out, stranded (a bot of the world's own)"); return }
    } else w.strandedSince = 0L
    // Held (frozen, stunned, in the air: a stun is a freeze by another name, Player.tryStun) it does nothing,
    // as a held player can do nothing, and takes a moment once free to take in where it is before it steps
    // or presses anything: it struck in the look after it was stunned, and the moment it was free
    val holdEnds = Math.max(p.getFrozenUntil, p.getAirborneUntil)
    val held = now < holdEnds
    if (held) {
      w.stillUntil = Math.max(w.stillUntil, holdEnds + w.reactMs)
      w.handsFreeAt = Math.max(w.handsFreeAt, holdEnds + w.reactMs)
      w.moveUntil = 0L
    }
    fighter.tryPickupItems(p)
    pickFight(w, now)
    val t = w.target
    if (t != null) see(w, t, now)
    if (!held && now >= w.handsFreeAt) {
      // One thing at a time, as a player's hands press one key and then the next
      if (t != null) fight(w, t, now)
      if (now >= w.handsFreeAt && fighter.tryUseItems(p, t, fences = false, oneAtATime = true,
          arrows = t != null && !bystanderInTheWay(p, t, now, abilities = false))) pressed(w, now)
    }
    // A barrier faces whoever it fights while it is up, and its end is told as it runs out
    if (p.hasBarrier) { if (t != null && !held) fighter.faceBarrier(p, t) }
    else if (fighter.barrierShown.remove(p.getId)) fighter.broadcastBotPosition(p)
    plan(w, now)
  }

  /** It pressed something (an attack, a cast, R, an item): its hands are busy a moment. */
  private def pressed(w: Wanderer, now: Long): Unit =
    w.handsFreeAt = now + WorldBots.PressLeastMs + random.nextInt(WorldBots.PressMostMs - WorldBots.PressLeastMs + 1)

  /**
   * What it fights, seen at this look: where it aims is where it saw them `reactMs` ago and the way they
   * were going then, carried on to now. Someone walking straight on is aimed at where they are; someone who
   * turns, stops or jumps is aimed at where they would have been for a moment, as a player's aim lags their
   * eyes. Aimed at where they stood this instant, it turned on a dodge the moment it was made.
   */
  private def see(w: Wanderer, t: Player, now: Long): Unit = {
    if (w.seenOf ne t) { w.seenOf = t; w.seenCount = 0 }
    val n = WorldBots.SeenLooks
    val i = w.seenCount % n
    w.seenAt(i) = now
    w.seenX(i) = t.getPosition.getX
    w.seenY(i) = t.getPosition.getY
    w.seenCount += 1
    val have = Math.min(w.seenCount, n)
    // The newest look at least its reaction old, else the oldest it has; and one before that to say which
    // way they were going
    var k = -1
    var oldest = -1
    var j = 0
    while (j < have) {
      val at = (w.seenCount - 1 - j) % n
      if (k < 0 && now - w.seenAt(at) >= w.reactMs) k = at
      oldest = at
      j += 1
    }
    if (k < 0) k = oldest
    var before = -1
    j = 0
    while (j < have) {
      val at = (w.seenCount - 1 - j) % n
      if (before < 0 && w.seenAt(k) - w.seenAt(at) >= WorldBots.HeadingMs) before = at
      j += 1
    }
    var ax = w.seenX(k).toDouble
    var ay = w.seenY(k).toDouble
    if (before >= 0) {
      val dt = (w.seenAt(k) - w.seenAt(before)).toDouble
      val ahead = (now - w.seenAt(k)).toDouble / dt
      var lx = (w.seenX(k) - w.seenX(before)) * ahead
      var ly = (w.seenY(k) - w.seenY(before)) * ahead
      val lead = Math.hypot(lx, ly)
      if (lead > WorldBots.LeadMostCells) { lx *= WorldBots.LeadMostCells / lead; ly *= WorldBots.LeadMostCells / lead }
      ax += lx
      ay += ly
    }
    w.aimX = Math.round(ax).toInt
    w.aimY = Math.round(ay).toInt
  }

  /** Who it fights now: whoever struck it, while it holds that against them; for one that sets upon
    * whoever it sees, whoever that is; else a mob after it, or one of the camp it is clearing. */
  private def pickFight(w: Wanderer, now: Long): Unit = {
    val p = w.player
    val pos = p.getPosition
    val was = w.target
    // Its last target dead: a kill toward its quest, if it was a mob of its quest's
    if (was != null && was.isDead && Mob.is(was.getId) && w.errand != null && was.getCharacterId == w.errand.quest.mob.id) w.kills += 1
    val wanted = instance.isWanted(p.getId)
    // Whoever struck it, once it has taken the blow in (its reaction from the first of their blows)
    val s = struck.get(p.getId)
    if (s != null) {
      if (now - s.at > WorldBots.GrudgeMs) struck.remove(p.getId, s)
      else if ((w.foe == null || !w.foe.getId.equals(s.by)) && now - s.first >= w.reactMs) {
        val by = instance.registry.get(s.by)
        // A player's blow is a fight they started, whatever they meant by it; another of the world's bots'
        // only if it is after this one (a shot at a mob that caught it on the way is nothing to it)
        if (by != null && !by.isDead && !wanted && dist(p, by) <= WorldBots.GiveUpCells && (!WorldBot.is(s.by) || (foeOf(s.by) eq p)))
          setFoe(w, by, now)
      }
    }
    // Whoever it sees, for one that sets upon them: not while it mends, goes, or is wanted; and not the
    // moment they come into its sight, but once it has noticed them and made up its mind, as a player
    // glancing over a screen does (it set upon them in the look they came within its sight)
    if (w.foe == null && w.aggressive && !wanted && !w.leaving && w.doing != WorldBots.Resting &&
        p.getHealth >= p.getMaxHealth * WorldBots.PickFightAbove && !inTown(pos.getX, pos.getY)) {
      // (Whoever it has begun to notice, while they are still there to set upon, and not someone else
      // nearer by a step: it would never make up its mind between two)
      val seen = if (w.noticing != null && mayStillSetUpon(w, w.noticing, now)) w.noticing else nearestToSetUpon(w, now)
      if (seen == null) w.noticing = null
      else if (w.noticing ne seen) {
        w.noticing = seen
        w.noticeAt = now + w.reactMs + random.nextInt(WorldBots.NoticeMoreMs + 1)
      } else if (now >= w.noticeAt) {
        w.noticing = null
        setFoe(w, seen, now)
      }
    } else w.noticing = null
    // Its foe kept while there is a fight to have
    val f = w.foe
    if (f != null) {
      val keep = (instance.registry.get(f.getId) eq f) && !f.isDead && !wanted && !f.isCrossing && {
        val d = dist(p, f)
        if (d <= WorldBots.GiveUpCells) { w.foeSeenAt = now; true }
        else now - w.foeSeenAt <= WorldBots.GiveUpMs
      } && (!inTown(f) || instance.isWanted(f.getId))
      if (!keep) { w.foe = null; w.fleeing = false; w.clearChase() }
    }
    if (w.foe != null) {
      w.fleeing = p.getHealth < p.getMaxHealth * WorldBots.FleeBelow
      w.target = w.foe
      turnedTo(w, was, now)
      return
    }
    w.fleeing = false
    // The mobs after it, whatever it is about: the nearest, the nearest quick one, and where they all are
    val after = nearestMobAfter(w, quick = false)
    val quick = nearestMobAfter(w, quick = true)
    w.threat = if (after != null) after.player else null
    // Hurt in a fight with mobs, as a player would be: one that fights from beside them out of it, to
    // mend, from mobs it outwalks (a quick one on it is fought whatever: walking off is being bitten all
    // the way); one that fights from range keeps out of reach of whatever is after it until it is dead
    val ranged = fighter.roleOf(p.getCharacterId) == CombatRole.Ranged
    // (and one that fights from beside them before the next blow of the heaviest after it could kill it)
    val hurt = p.getHealth < p.getMaxHealth * WorldBots.RetreatBelow ||
      (!ranged && p.getHealth < heaviestBlowAfter(w) + WorldBots.BlowMargin)
    if ((!w.leaving || w.gate != null) && w.doing != WorldBots.Resting && hurt && (if (ranged) after == null else quick == null)) startResting(w)
    // A mob: the nearest after it, or one of the camp it is clearing; mending, only one on it that it
    // can't walk away from (from range, any after it); going, or on its way to a giver or back to one,
    // only a quick one: it walks on from the rest, as a player passing through would (one stopped to fight
    // a Snapping Turtle on its way to take a quest, and was chomped to death by it again and again)
    val m =
      if (w.leaving || w.doing == WorldBots.Taking || w.doing == WorldBots.HandingIn || w.doing == WorldBots.Hiring) quick
      else if (w.doing == WorldBots.Resting) (if (ranged) after else quick)
      else mobToFight(w, was, after)
    w.mob = m
    w.target = if (w.mob != null) w.mob.player else null
    if (w.target ne was) { w.clearChase(); w.targetSince = now }
    turnedTo(w, was, now)
    // A mob of a camp it is clearing that it has had no shot at for a while (across water, behind rock,
    // on ground it can't get to): let be, and whatever else of its camp it can get at fought. Never one
    // after it: that one comes to it (given up on, one walked up to it unwatched and struck it)
    val t = w.target
    if (t != null && (w.mob == null || (w.mob.target ne p)) && now - Math.max(w.targetSince, w.shotAt) > WorldBots.NoShotMs) {
      if (w.unreachable.size > 32) w.unreachable.clear()
      w.unreachable.put(t.getId, java.lang.Long.valueOf(now + WorldBots.UnreachableMs))
      w.mob = null
      w.target = null
      w.clearChase()
    }
  }

  /** It has turned to fight something new (its target, not `was`): it brings its aim round before it presses
    * anything (its reaction; half of it from someone it was fighting, still alive, to another), and from
    * fighting nothing it goes on with what it was doing that long before it moves as the fight has it. */
  private def turnedTo(w: Wanderer, was: Player, now: Long): Unit = {
    val t = w.target
    if (t != null && (t ne was)) {
      val fresh = was == null || was.isDead
      w.handsFreeAt = Math.max(w.handsFreeAt, now + (if (fresh) w.reactMs else w.reactMs / 2))
      if (fresh) { w.move = WorldBots.MoveCarryOn; w.moveUntil = now + w.reactMs }
      else w.moveUntil = 0L
    }
  }

  /** Is the mob `id` one it gave up on a while ago (`unreachable`), and still? */
  private def givenUp(w: Wanderer, id: UUID, now: Long): Boolean = {
    val until = w.unreachable.get(id)
    until != null && now < until.longValue
  }

  /** The heaviest blow of any mob after it within `ThreatCells`, by its damage. */
  private def heaviestBlowAfter(w: Wanderer): Int = {
    val p = w.player
    val pos = p.getPosition
    val most = (WorldBots.ThreatCells * WorldBots.ThreatCells).toLong
    var heaviest = 0
    // (The camps awake as the mobs' look just left them, here and below: this runs on their clock, after it)
    val cs = instance.awakeMobCamps
    val awake = instance.awakeCampCount
    var i = 0
    while (i < awake) {
      val c = cs(i)
      if (c.awake && !c.dismissed) {
        val blow = ProjectileDef.get(c.kind.primaryProjectileType).damage
        if (blow > heaviest) {
          var k = 0
          while (k < c.mobs.length) {
            val m = c.mobs(k)
            if ((m.target eq p) && !m.player.isDead &&
                distSq(pos.getX, pos.getY, m.player.getPosition.getX, m.player.getPosition.getY) <= most) heaviest = blow
            k += 1
          }
        }
      }
      i += 1
    }
    heaviest
  }

  /** Out of the fight to mend, and back to what it was about once it has. */
  private def startResting(w: Wanderer): Unit = {
    if (w.doing != WorldBots.Resting) w.restFrom = w.doing
    w.doing = WorldBots.Resting
    w.hasGoal = false
    w.target = null
    w.mob = null
  }

  private def setFoe(w: Wanderer, f: Player, now: Long): Unit = {
    if (w.foe ne f) w.clearChase()
    w.foe = f
    w.foeSeenAt = now
    w.mob = null
  }

  /** Whoever an aggressive bot sets upon: the nearest within `SeeCells` that is no mob, townsperson or
    * traveller, alive, out of its town (unless the town wants them), not safe and not going through a
    * gate; a player whenever it sees one, and another of the world's bots only one time in
    * `SetUponBotsOneIn` (decided as it first sees them, and kept a while): it is the players it is
    * there for, and a zone whose bots killed each other on sight would be a zone of corpses. */
  private def nearestToSetUpon(w: Wanderer, now: Long): Player = {
    val p = w.player
    val pos = p.getPosition
    var best: Player = null
    var bestSq = (WorldBots.SeeCells * WorldBots.SeeCells).toLong
    val it = instance.registry.getAwake.iterator()
    while (it.hasNext) {
      val q = it.next()
      if ((q ne p) && !Mob.is(q.getId) && !q.isDead && !q.isSafe && !q.isCrossing) {
        val qp = q.getPosition
        val d = distSq(pos.getX, pos.getY, qp.getX, qp.getY)
        if (d <= bestSq && (!inTown(qp.getX, qp.getY) || instance.isWanted(q.getId)) && !spares(w, q, now)) { bestSq = d; best = q }
      }
    }
    best
  }

  /** Is `q` still someone it would set upon, as `nearestToSetUpon` finds them (but the nearest)? */
  private def mayStillSetUpon(w: Wanderer, q: Player, now: Long): Boolean = {
    val qp = q.getPosition
    val pos = w.player.getPosition
    (instance.registry.get(q.getId) eq q) && !q.isDead && !q.isSafe && !q.isCrossing &&
      distSq(pos.getX, pos.getY, qp.getX, qp.getY) <= WorldBots.SeeCells.toLong * WorldBots.SeeCells &&
      (!inTown(qp.getX, qp.getY) || instance.isWanted(q.getId)) && !spares(w, q, now)
  }

  /** Does it let `q`, another of the world's bots it has seen, be? Rolled once as it first sees them and
    * kept for `SpareMs`. A player, never. */
  private def spares(w: Wanderer, q: Player, now: Long): Boolean = {
    if (!WorldBot.is(q.getId)) return false
    // Kept as until when: let be while it is positive, set upon while it is negative (the clock is never 0)
    val kept = w.spared.get(q.getId)
    if (kept != null) {
      val until = kept.longValue
      if (until > 0 && now < until) return true
      if (until < 0 && now < -until) return false
    }
    // A fresh look at them: one in so many it sets upon, the rest it lets be a while
    if (w.spared.size > 64) w.spared.clear()
    val until = now + WorldBots.SpareMs
    val setUpon = random.nextInt(WorldBots.SetUponBotsOneIn) == 0
    w.spared.put(q.getId, java.lang.Long.valueOf(if (setUpon) -until else until))
    !setUpon
  }

  /** A mob for it to fight, as its camp has it: the nearest after it (`after`), or, at a camp it is
    * clearing, the nearest of it; the one it fights already kept while it is near and no other after it
    * is much nearer. */
  private def mobToFight(w: Wanderer, was: Player, after: MobState): MobState = {
    val p = w.player
    val pos = p.getPosition
    val next = if (after != null) after else nearestOfCamp(w)
    val had = w.mob
    if (had != null && (had.player eq was) && !was.isDead && dist(p, was) <= WorldBots.KeepMobCells &&
        (next == null || dist(p, was) <= dist(p, next.player) * WorldBots.KeepMobShare)) had
    else next
  }

  /** The nearest mob after it within `MobAfterCells` (with `quick`, of those as quick as `QuickMobPace`
    * or more), or null. Without `quick` it also notes where each one within `ThreatCells` stands. */
  private def nearestMobAfter(w: Wanderer, quick: Boolean): MobState = {
    val p = w.player
    val pos = p.getPosition
    var best: MobState = null
    var bestSq = (WorldBots.MobAfterCells * WorldBots.MobAfterCells).toLong
    val threatSq = (WorldBots.ThreatCells * WorldBots.ThreatCells).toLong
    val reach = (Mob.ChaseCells + WorldBots.MobAfterCells + 2).toLong
    if (!quick) w.threatCount = 0
    val cs = instance.awakeMobCamps
    val awake = instance.awakeCampCount
    var i = 0
    while (i < awake) {
      val c = cs(i)
      if (c.awake && !c.dismissed && distSq(pos.getX, pos.getY, c.camp.x, c.camp.y) <= reach * reach &&
          (!quick || c.kind.moveSpeed >= WorldBots.QuickMobPace)) {
        var k = 0
        while (k < c.mobs.length) {
          val m = c.mobs(k)
          if ((m.target eq p) && !m.player.isDead) {
            val at = m.player.getPosition
            val d = distSq(pos.getX, pos.getY, at.getX, at.getY)
            if (d <= bestSq) { bestSq = d; best = m }
            if (!quick && d <= threatSq && w.threatCount < WorldBots.MostThreats) {
              w.threats(w.threatCount) = m.player
              w.threatCount += 1
            }
          }
          k += 1
        }
      }
      i += 1
    }
    best
  }

  /** The nearest living mob of the camp it is clearing within `CampFightCells`, or null; none until it has
    * come up to the camp and found nobody else at it (`campClaimed`: from further off, it set upon a mob of
    * the camp of someone it hadn't yet looked for). */
  private def nearestOfCamp(w: Wanderer): MobState = {
    val c = w.camp
    if (c == null || !c.awake || c.dismissed || !w.campClaimed) return null
    val pos = w.player.getPosition
    var best: MobState = null
    var bestSq = (WorldBots.CampFightCells * WorldBots.CampFightCells).toLong
    var k = 0
    while (k < c.mobs.length) {
      val m = c.mobs(k)
      if (!m.player.isDead && !givenUp(w, m.player.getId, GameClock.now())) {
        val at = m.player.getPosition
        val d = distSq(pos.getX, pos.getY, at.getX, at.getY)
        if (d <= bestSq) { bestSq = d; best = m }
      }
      k += 1
    }
    best
  }

  /** The player the bot `id` is fighting, or null. */
  private def foeOf(id: UUID): Player = {
    val w = find(id)
    if (w == null) null else w.foe
  }

  /** May `bot` strike `t`: a mob of the world's (none of its towns' people, travellers or hirelings); anyone
    * else only with neither of them in a town, or whoever the town wants already. Not while it is safe
    * (an arrival strikes nobody). */
  private def mayStrike(bot: Player, t: Player): Boolean =
    !bot.isSafe && (if (Mob.is(t.getId)) !Townsfolk.is(t.getId) && !Escort.is(t.getId) && !Hireling.is(t.getId)
    else (!inTown(bot) && !inTown(t)) || instance.isWanted(t.getId))

  /** Its primary, or its Q, E or R where they fit (one of them: its hands then busy a moment), at `t`, with
    * a clear line to them, aimed where it saw them a moment ago (`see`). */
  private def fight(w: Wanderer, t: Player, now: Long): Unit = {
    val p = w.player
    if (t.isDead || !mayStrike(p, t)) return
    val from = p.getPosition
    val to = t.getPosition
    val primary = CharacterDef.get(p.getCharacterId).primaryProjectileType
    if (!fighter.lineOfFire(from.getX, from.getY, to.getX, to.getY, primary)) return
    // Nobody in the way, or beside whoever it strikes (a shot that pierces flies on; a blast spreads): its
    // primary for whoever its own would reach, and its Q and E (which reach as far and further) for whoever
    // their shots and fans would. Someone in the way of even its primary is no shot from here, and none had:
    // a mob of its camp that someone else stands beside, fighting it, is let be after a while (NoShotMs, in
    // pickFight), as one across water is. Counted as a shot, a bot stood at its camp holding its fire for as
    // long as they fought there (the owner, 2026-11-29: bots stuck where a traveller and their player came)
    if (bystanderInTheWay(p, t, now, abilities = false)) return
    if (dist(p, t) <= fighter.getMaxRange(p.getCharacterId)) w.shotAt = now
    // Nothing loosed at a wall: where it aims may be behind one where they stand isn't
    if (!fighter.lineOfFire(from.getX, from.getY, w.aimX, w.aimY, primary)) return
    val aim = new Position(w.aimX, w.aimY)
    // A barrier goes up only against someone who can shoot at it from where they stand: no player's eyes
    // and hands raise one at the sight of a shot six cells off
    if (!bystanderInTheWay(p, t, now, abilities = true) &&
        fighter.tryUseAbilities(p, t, oneAtATime = true, aim = aim, seesShotsComing = false)) { pressed(w, now); return }
    if (fighter.tryShoot(p, t, now, aim)) pressed(w, now)
  }

  /** Would a shot of `p`'s at `t` (its primary, or with `abilities` its Q or E) strike someone else:
    * anyone but `t` and whoever struck it lately (a player, another of the world's bots, someone's
    * traveller; no mob), as near the line of the shot from `p` on through `t` as far as it flies as the
    * shot strikes across it and `BystanderCells` more (and, for a fan, as far again as the fan spreads
    * there; for one of a full circle, anywhere that near it), or near `t`? A careful player holds fire
    * there: out in the wilds, a stray shot is a fight with whoever it strikes (and, a zone's bots side by
    * side at its camps and on its ways, half of those that died were struck down by another's stray
    * shots); in a town (either of them standing in one), it is someone the town keeps the peace for, and
    * would make it wanted, unless the town wants them already. **The traveller walking with `t`** is no
    * bystander out in the wilds (neither of them in a town): the fight is with their player already, a step
    * or two from them wherever they go, and anyone but their player may strike a traveller down
    * (design/mmo.md, *Escorts*). Held for, a bot fighting someone on an escort never loosed a thing at them
    * and followed them about until they killed it (the owner's session, 2026-11-29). Nor is **any hireling
    * walking with `t`**, anywhere: they fight beside their hirer (design/mmo.md, *Hirelings*), and in a town a
    * blow on someone wanted, or on their hireling, breaks nothing. */
  private def bystanderInTheWay(p: Player, t: Player, now: Long, abilities: Boolean): Boolean = {
    val from = p.getPosition
    val to = t.getPosition
    val pInTown = inTown(from.getX, from.getY)
    val withT = if (Mob.is(t.getId)) null else instance.escortOf(t.getId)
    val hirer = if (Mob.is(t.getId)) null else t.getId
    val dx = (to.getX - from.getX).toDouble
    val dy = (to.getY - from.getY).toDouble
    val len = Math.max(0.5, Math.hypot(dx, dy))
    val reach = Math.max(len, fighter.getMaxRange(p.getCharacterId).toDouble)
    val spread = spreadOf(p.getCharacterId)
    val near = (if (abilities) spread.abilitiesAcross else spread.primaryAcross) + WorldBots.BystanderCells
    val fanTan = if (abilities) spread.fanTan else spread.wobbleTan
    val round = abilities && spread.round
    val s = struck.get(p.getId)
    val striker = if (s != null && now - s.at <= WorldBots.GrudgeMs) s.by else null
    val it = instance.registry.getAwake.iterator()
    while (it.hasNext) {
      val q = it.next()
      if ((q ne p) && (q ne t) && !q.isDead && (!Mob.is(q.getId) || Escort.is(q.getId) || Hireling.is(q.getId)) &&
          !(hirer != null && Hireling.is(q.getId) && hirer.equals(instance.hirerOf(q.getId))) &&
          // (Nor its own, whom its blows pass through: GameInstance.isTeammate)
          !(Hireling.is(q.getId) && p.getId.equals(instance.hirerOf(q.getId))) &&
          (striker == null || !striker.equals(q.getId))) {
        val at = q.getPosition
        val qInTown = inTown(at.getX, at.getY)
        // (In a town, whom it wants is anyone's to strike; out of one, whoever walks with its foe)
        if (!((pInTown || qInTown) && instance.isWanted(q.getId)) && !((q eq withT) && !pInTown && !qInTown)) {
          val qx = (at.getX - from.getX).toDouble
          val qy = (at.getY - from.getY).toDouble
          val along = (qx * dx + qy * dy) / len
          val across = Math.abs(qx * dy - qy * dx) / len
          // (Its hit circle reaches past the end of its flight, and round where it sets off: a shot
          // through whoever it was at struck someone a step past its range)
          if ((along >= -near && along <= reach + near && across <= near + Math.max(0.0, along) * fanTan) ||
              Math.hypot(at.getX - to.getX, at.getY - to.getY) <= near + 2 ||
              (round && Math.hypot(qx, qy) <= reach + near))
            return true
        }
      }
    }
    false
  }

  // What each character's shots strike across their flight, worked out once a character
  private val spreads = new java.util.HashMap[java.lang.Byte, WorldBots.Spread]()

  /** How wide `character`'s shots strike: its primary's hit circle, the widest of its Q's and E's, and how
    * far they stray from its aim (the tangent of the widest: its primary's wobble, `AIM_INACCURACY_RAD`,
    * which put a shot on someone a strafe had moved off its line; and with it the widest half of a fan of
    * its Q's or E's; or all round). */
  private def spreadOf(character: Byte): WorldBots.Spread = {
    var s = spreads.get(character)
    if (s == null) {
      val c = CharacterDef.get(character)
      val primary = ProjectileDef.get(c.primaryProjectileType).hitRadius.toDouble
      val wobble = fighter.AIM_INACCURACY_RAD.toDouble
      var across = primary
      var fanHalf = 0.0
      var round = false
      Seq(c.qAbility, c.eAbility).foreach { a =>
        if (a != null) {
          if (a.projectileType >= 0) across = Math.max(across, ProjectileDef.get(a.projectileType).hitRadius.toDouble)
          a.castBehavior match {
            case f: FanProjectile => if (f.isFullCircle) round = true else fanHalf = Math.max(fanHalf, f.fanAngle / 2)
            case _ =>
          }
        }
      }
      s = new WorldBots.Spread(primary, Math.tan(wobble), across, Math.tan(fanHalf + wobble), round)
      spreads.put(character, s)
    }
    s
  }

  // ── What it is about ───────────────────────────────────────────────────

  private def plan(w: Wanderer, now: Long): Unit = {
    val p = w.player
    val pos = p.getPosition
    // Told to go long ago and still here, whatever it is about (a way it can't find, a town after it, a fight
    // that never ends: a quick mob after it across water that neither can reach the other over): it logs out
    // where it stands
    if (w.leaving && now - w.leftAt > WorldBots.LeaveGiveUpMs) {
      gaveUpGoing += 1
      went(w, now)
      gone(w, "logged out where it stood, its way out too long (a bot of the world's own)")
      return
    }
    // Wanted by its town (a stray blow): out of its reach, and nothing else until it is
    if (instance.isWanted(p.getId) && town != null) {
      val at = outOfTownsReach(pos)
      if (at != null) walkTo(w, at.getX, at.getY, now)
      return
    }
    // Walking off a fight it is losing: toward the town
    if (w.fleeing) { walkTo(w, ways.fromX, ways.fromY, now); return }
    if (w.target != null) return
    // Hurt: out of the fight to mend
    if (w.doing != WorldBots.Resting && (w.doing != WorldBots.Leaving || w.gate != null) && p.getHealth < p.getMaxHealth * WorldBots.RetreatBelow) startResting(w)
    // Gold lying near it, which a player wouldn't leave: walked over
    if (w.doing != WorldBots.Resting && goldNear(w, now)) return
    w.doing match {
      case WorldBots.Taking =>
        if (atGiver(w, now)) {
          if (w.waitUntil == 0L) w.waitUntil = now + WorldBots.TalkLeastMs + random.nextInt(WorldBots.TalkMostMs - WorldBots.TalkLeastMs)
          else if (now >= w.waitUntil) {
            w.waitUntil = 0L
            w.doing = WorldBots.Hunting
            w.camp = null
          }
        }
      case WorldBots.Hunting => hunt(w, now)
      case WorldBots.HandingIn =>
        if (atGiver(w, now)) {
          if (w.waitUntil == 0L) w.waitUntil = now + WorldBots.TalkLeastMs + random.nextInt(WorldBots.TalkMostMs - WorldBots.TalkLeastMs)
          else if (now >= w.waitUntil) {
            w.waitUntil = 0L
            handIn(w)
            if (now >= w.leavesAt) leave(w, now)
            else if (inTown(w.errand.npc.x, w.errand.npc.y) && random.nextInt(100) < WorldBots.IdleAfterHandIn) {
              w.doing = WorldBots.Idling
              w.waitUntil = now + WorldBots.IdleLeastMs + random.nextInt(WorldBots.IdleMostMs - WorldBots.IdleLeastMs)
              w.hasGoal = false
            } else takeNext(w, now)
          }
        }
      case WorldBots.Idling =>
        if (now >= w.waitUntil) {
          if (now >= w.leavesAt) leave(w, now) else takeNext(w, now)
        } else stroll(w, now)
      case WorldBots.Exploring => wander(w, now)
      case WorldBots.Hiring => hireSomeone(w, now)
      case WorldBots.Resting =>
        if (p.getHealth >= p.getMaxHealth * WorldBots.RestUntil) {
          w.doing = w.restFrom
          w.hasGoal = false
          w.camp = null
        } else if (w.threatCount > 0 && walkOff(w, now)) ()
        else if (mobAfter(p) || !clearOfAwakeCamps(pos.getX, pos.getY)) walkTo(w, ways.fromX, ways.fromY, now)
        else w.hasGoal = false
      case WorldBots.Leaving =>
        val g = w.gate
        if (g == null) {
          w.hasGoal = false
          if (w.waitUntil == 0L) w.waitUntil = now + 1000
          if (now >= w.waitUntil) {
            if (w.gaveUpGoing) gaveUpGoing += 1 else loggedOut += 1
            went(w, now)
            gone(w, if (w.gaveUpGoing) "logged out where it stood, its way out too long (a bot of the world's own)" else "logged out (a bot of the world's own)")
          }
        } else if (g.onPad(pos.getX, pos.getY)) {
          wentByGate += 1
          went(w, now)
          gone(w, s"went through the ${g.name} gate to ${g.to} (a bot of the world's own)")
        } else if (Math.max(Math.abs(pos.getX - g.arriveX), Math.abs(pos.getY - g.arriveY)) > WorldBots.PadNearCells) {
          // (By places of its own clear of the camps, as it goes anywhere far: straight down its gate's
          // table of ways it walked through every camp between, and was struck down as often as not)
          walkTo(w, g.arriveX, g.arriveY, now, roam = true)
          if (w.stuck) { w.gate = null; w.waitUntil = 0L; w.gaveUpGoing = true }
        } else {
          // The pad's nearest cell: the box's search may step onto this gate's pad and no other
          val px = Math.max(g.padX, Math.min(g.padX + g.padWidth - 1, pos.getX))
          val py = Math.max(g.padY, Math.min(g.padY + g.padHeight - 1, pos.getY))
          walkTo(w, px, py, now)
          if (w.stuck) { w.gate = null; w.waitUntil = 0L; w.gaveUpGoing = true }
        }
      case _ =>
    }
  }

  /** Somewhere past the town's reach (its bounds and its people's leash) to walk to: straight out from
    * its middle past where `pos` is, or the way round the town nearest that with open ground there (a
    * town on a cliff or a shore has none on some sides), or the nearest gate's arrival. */
  private def outOfTownsReach(pos: Position): Position = {
    val out = town.radius + Townsfolk.LeashCells + 12
    val away = Math.atan2(pos.getY - town.y, pos.getX - town.x)
    var k = 0
    while (k < 16) {
      // Straight out first, then a sixteenth of the way round each side by turns
      val turn = (if (k % 2 == 0) 1 else -1) * ((k + 1) / 2) * Math.PI / 8
      val at = openNear((town.x + Math.cos(away + turn) * out).toInt, (town.y + Math.sin(away + turn) * out).toInt, 12)
      // (Past the reach itself: open ground found back toward the town, at the map's edge, is no way out)
      if (at != null && Math.hypot(at.getX - town.x, at.getY - town.y) > town.radius + Townsfolk.LeashCells) return at
      k += 1
    }
    if (exits.isEmpty) null
    else {
      val g = exits.minBy(g => distSq(pos.getX, pos.getY, g.arriveX, g.arriveY))
      new Position(g.arriveX, g.arriveY)
    }
  }

  /** Walking off the mobs closing on it, mending: to open ground `WalkOffCells` further from the middle
    * of them than it stands, which it can walk to and home from; whether it found any. A step at a
    * time away from each, by turns with a step home, had it standing between the two. */
  private def walkOff(w: Wanderer, now: Long): Boolean = {
    val pos = w.player.getPosition
    var sx = 0.0
    var sy = 0.0
    var i = 0
    while (i < w.threatCount) { sx += w.threats(i).getPosition.getX; sy += w.threats(i).getPosition.getY; i += 1 }
    var dx = pos.getX - sx / w.threatCount
    var dy = pos.getY - sy / w.threatCount
    if (Math.hypot(dx, dy) < 1.0) {
      // On top of them (a mob walked onto its cell): away from the nearest one's home, which is where it
      // goes back to, else anywhere (from where it stands, "away" was where it stood)
      val home = homeOf(w.threats(0))
      if (home != null) { dx = pos.getX - home.getX; dy = pos.getY - home.getY }
      if (Math.hypot(dx, dy) < 1.0) {
        val a = random.nextDouble() * 2 * Math.PI
        dx = Math.cos(a); dy = Math.sin(a)
      }
    }
    val d = Math.max(0.5, Math.hypot(dx, dy))
    val at = openNear((pos.getX + dx / d * WorldBots.WalkOffCells).toInt, (pos.getY + dy / d * WorldBots.WalkOffCells).toInt, 6)
    if (at == null) return false
    walkTo(w, at.getX, at.getY, now)
    true
  }

  /** Where the mob `mob` lives (its home in its camp), or null if it is none of the camps'. */
  private def homeOf(mob: Player): Position = {
    val cs = instance.mobCamps
    var i = 0
    while (i < cs.length) {
      val ms = cs(i).mobs
      var k = 0
      while (k < ms.length) { if (ms(k).player eq mob) return new Position(ms(k).homeX, ms(k).homeY); k += 1 }
      i += 1
    }
    null
  }

  /** Paid for the quest it acted out, as a player handing it in is (its share of the quest's pay, for
    * the kills it made), into its purse, for whoever kills it to find on the ground. */
  private def handIn(w: Wanderer): Unit = {
    val e = w.errand
    if (e == null) return
    instance.botEarns(w.player, payFor(w) + w.owed, e.npc.x, e.npc.y)
    w.owed = 0
    w.lastErrand = e
    handedIn += 1
  }

  /** What the quest it is acting out pays it for the kills it has made: its share of the quest's pay. */
  private def payFor(w: Wanderer): Int = {
    val q = w.errand.quest
    val share = Math.min(1.0, w.kills.toDouble / Math.max(1, q.count))
    Math.max(10, Math.round(q.reward * share / 10.0).toInt * 10)
  }

  /** What it does next: `ExploreShare` times in a hundred it goes exploring first (but not twice running),
    * else a quest of the zone's to act out (not the last one), off to take it from its giver: of two drawn,
    * the one fewer of the zone's bots are on, so they spread over its lands rather than crowd one. */
  private def takeNext(w: Wanderer, now: Long): Unit = {
    // The price of a hireling in its purse, what it saves for: off to hire one first
    if (wantsToHire(w, now)) { startHiring(w, now); return }
    if (w.doing != WorldBots.Exploring && random.nextInt(100) < WorldBots.ExploreShare && explore(w, now)) return
    val a = drawErrand(w)
    val b = drawErrand(w)
    take(w, if (onErrand(b, w) < onErrand(a, w)) b else a)
  }

  private def drawErrand(w: Wanderer): Errand = {
    if (playersHeeded > 0) {
      // With players in the zone, a quest whose land is near one of them well before one whose isn't (the
      // square of its `pull`; not the last one, as ever)
      var total = 0.0
      var i = 0
      while (i < errands.length) {
        val p = if (w != null && (errands(i) eq w.lastErrand) && errands.length > 1) 0.0 else pullOf(errands(i))
        errandWeights(i) = p * p
        total += p * p
        i += 1
      }
      var r = random.nextDouble() * total
      i = 0
      while (i < errands.length - 1 && r >= errandWeights(i)) { r -= errandWeights(i); i += 1 }
      return errands(i)
    }
    var e = errands(random.nextInt(errands.length))
    if ((e eq w.lastErrand) && errands.length > 1) e = errands(random.nextInt(errands.length))
    e
  }

  /** One of the zone's wonders, to go and see: any of them as likely as another with nobody in the zone, and
    * with players in it one near a player well before one that isn't (the square of its `pull`). */
  private def drawWonder(world: WorldData): Region = {
    val all = world.wonders
    if (playersHeeded == 0) return all(random.nextInt(all.size))
    var total = 0.0
    var i = 0
    while (i < all.size) { val p = pull(all(i).x, all(i).y); total += p * p; i += 1 }
    var r = random.nextDouble() * total
    i = 0
    while (i < all.size - 1) {
      val p = pull(all(i).x, all(i).y)
      if (r < p * p) return all(i)
      r -= p * p
      i += 1
    }
    all(i)
  }

  /** One of the camps of `e`'s land, to go out to: any of them as likely as another with nobody in the zone,
    * and with players in it one near a player well before one that isn't (the square of its `pull`). */
  private def drawCamp(e: Errand): MobCamp = {
    if (playersHeeded == 0) return e.camps(random.nextInt(e.camps.length))
    var total = 0.0
    var i = 0
    while (i < e.camps.length) { val p = pull(e.camps(i).camp.x, e.camps(i).camp.y); total += p * p; i += 1 }
    var r = random.nextDouble() * total
    i = 0
    while (i < e.camps.length - 1) {
      val p = pull(e.camps(i).camp.x, e.camps(i).camp.y)
      if (r < p * p) return e.camps(i)
      r -= p * p
      i += 1
    }
    e.camps(i)
  }

  /** How many of the zone's bots but `self` are acting out `e`. */
  private def onErrand(e: Errand, self: Wanderer): Int = {
    var n = 0
    var i = 0
    while (i < wanderers.size) {
      val o = wanderers.get(i)
      if ((o ne self) && (o.errand eq e) && o.doing != WorldBots.Exploring && o.doing != WorldBots.Hiring && !o.leaving) n += 1
      i += 1
    }
    n
  }

  /**
   * Off exploring, as players do between quests: two to four places to see, one after another, each looked
   * about a while (`LingerLeastMs` to `LingerMostMs`): one of the zone's wonders more often than not (what
   * they are made for), and spots out in its lands, anywhere past every camp's reach, by ways of its own.
   * It fights whatever comes after it on the way, as anyone does, and takes a quest once it has seen them.
   * Whether it found anywhere to go.
   */
  private def explore(w: Wanderer, now: Long): Boolean = {
    val world = instance.world
    val want = WorldBots.SightsLeast + random.nextInt(WorldBots.MostSights - WorldBots.SightsLeast + 1)
    w.sightCount = 0
    var tries = 0
    while (w.sightCount < want && tries < want * 3) {
      tries += 1
      val at: Position =
        if (world.wonders.nonEmpty && random.nextInt(100) < WorldBots.WonderShare) {
          // (With players in the zone, a wonder near one of them well before one that isn't, by the square
          // of its `pull`, as a quest's land is drawn; and a land's spot the same)
          val r = drawWonder(world)
          val a = random.nextDouble() * 2 * Math.PI
          val d = random.nextDouble() * r.radius * 0.6
          openNear((r.x + Math.cos(a) * d).toInt, (r.y + Math.sin(a) * d).toInt, 6)
        } else if (playersHeeded > 0) landSpot(drawErrand(null)) else landSpot(errands(random.nextInt(errands.length)))
      if (at != null) {
        w.sights(w.sightCount) = WorldWays.pack(at.getX, at.getY)
        w.sightCount += 1
      }
    }
    if (w.sightCount == 0) return false
    w.sightNext = 0
    w.lingerUntil = 0L
    w.doing = WorldBots.Exploring
    explored += 1
    w.camp = null
    w.roaming = false
    w.waitUntil = 0L
    w.hasGoal = false
    true
  }

  /** Exploring: on to the next place to see, looked about a while once there; a quest once it has seen
    * them all, or it goes, if its stay is over. */
  private def wander(w: Wanderer, now: Long): Unit = {
    if (w.sightNext >= w.sightCount) {
      w.hasGoal = false
      if (now >= w.leavesAt) leave(w, now) else takeNext(w, now)
      return
    }
    if (w.lingerUntil > 0L) {
      if (now >= w.lingerUntil) { w.lingerUntil = 0L; w.sightNext += 1 }
      return
    }
    val pos = w.player.getPosition
    val x = WorldWays.xOf(w.sights(w.sightNext))
    val y = WorldWays.yOf(w.sights(w.sightNext))
    if (Math.max(Math.abs(pos.getX - x), Math.abs(pos.getY - y)) <= WorldBots.ArrivedCells || w.stuck) {
      w.stuck = false
      w.hasGoal = false
      w.lingerUntil = now + WorldBots.LingerLeastMs + random.nextInt(WorldBots.LingerMostMs - WorldBots.LingerLeastMs + 1)
    } else walkTo(w, x, y, now, roam = true)
  }

  /** Does it mean to hire someone of its town now: the price of one in its purse (Hireling.Price, what it saves its
    * gold for), fewer than `MostHired` walking with it, not going, its town not after it (whose people won't work for
    * it), and no hire given up on in the last `HireAgainMs`? */
  private def wantsToHire(w: Wanderer, now: Long): Boolean = {
    val id = w.player.getId
    town != null && !w.leaving && instance.goldOf(id) >= Hireling.Price && instance.partySize(id) < WorldBots.MostHired &&
      (w.hireGaveUpAt == 0L || now - w.hireGaveUpAt >= WorldBots.HireAgainMs) && !instance.isWanted(id)
  }

  /** Off to hire one of its town's people. */
  private def startHiring(w: Wanderer, now: Long): Unit = {
    w.doing = WorldBots.Hiring
    w.hireOf = null
    w.hireSince = now
    w.waitUntil = 0L
    w.hasGoal = false
    w.camp = null
    w.roaming = false
  }

  /**
   * Hiring: up to the nearest of its town's people (alive, in the town), stood by them a moment as a player talks
   * (`TalkLeastMs` to `TalkMostMs`), and hired (GameInstance.botHires, held to a player's rules); someone else if
   * they stroll off, can't be got to or the hire isn't had. Given up after `HireGiveUpMs`, or as soon as it no
   * longer means to hire (its gold dropped at a death, its town after it), and on with what it does next.
   */
  private def hireSomeone(w: Wanderer, now: Long): Unit = {
    val p = w.player
    if (now - w.hireSince > WorldBots.HireGiveUpMs) w.hireGaveUpAt = now
    if (!wantsToHire(w, now)) { doneHiring(w, now); return }
    val was = w.hireOf
    if (was == null || was.isDead || (instance.registry.get(was.getId) ne was) || !inTown(was)) {
      w.hireOf = nearestOfTown(p)
      w.waitUntil = 0L
      w.hasGoal = false
      if (w.hireOf == null) { w.hireGaveUpAt = now; doneHiring(w, now); return }
    }
    val folk = w.hireOf
    val at = folk.getPosition
    if (dist(p, folk) <= Quest.TalkCells - 1f) {
      w.hasGoal = false
      if (w.waitUntil == 0L) w.waitUntil = now + WorldBots.TalkLeastMs + random.nextInt(WorldBots.TalkMostMs - WorldBots.TalkLeastMs)
      else if (now >= w.waitUntil) {
        w.waitUntil = 0L
        if (instance.botHires(p, folk.getId)) { hired += 1; doneHiring(w, now) }
        else w.hireOf = null
      }
    } else {
      w.waitUntil = 0L
      if (!w.hasGoal || distSq(w.goalX, w.goalY, at.getX, at.getY) > 4L) walkTo(w, at.getX, at.getY, now, roam = true)
      if (w.stuck) { w.stuck = false; w.hasGoal = false; w.hireOf = null }
    }
  }

  /** Done hiring (hired, or given up): on with what it does next, or going if its stay is over. */
  private def doneHiring(w: Wanderer, now: Long): Unit = {
    w.hireOf = null
    w.hasGoal = false
    w.waitUntil = 0L
    if (now >= w.leavesAt) leave(w, now) else takeNext(w, now)
  }

  /** The nearest to `p` of its town's people, alive and in the town, or null. */
  private def nearestOfTown(p: Player): Player = {
    val ts = instance.townStates
    val pos = p.getPosition
    var best: Player = null
    var bestSq = Long.MaxValue
    var i = 0
    while (i < ts.length) {
      if (ts(i).region.name == town.name) {
        val folk = ts(i).folk
        var k = 0
        while (k < folk.length) {
          val f = folk(k).player
          if (!f.isDead && !folk(k).hiredAway && (instance.registry.get(f.getId) eq f) && inTown(f)) {
            val d = distSq(pos.getX, pos.getY, f.getPosition.getX, f.getPosition.getY)
            if (d < bestSq) { bestSq = d; best = f }
          }
          k += 1
        }
      }
      i += 1
    }
    best
  }

  private def take(w: Wanderer, e: Errand): Unit = {
    w.errand = e
    w.kills = 0
    // Between a third and two thirds of what its giver asks for: a few of the land's camps
    val q = e.quest
    w.killsWanted = Math.max(Math.min(q.count, WorldBots.FewestKills), Math.round(q.count * (0.3 + 0.35 * random.nextDouble())).toInt)
    w.camp = null
    w.farAfield = true
    w.doing = WorldBots.Taking
    w.waitUntil = 0L
    w.hasGoal = false
  }

  /** Is it standing by its quest's giver (within Quest.TalkCells), walking there if not? */
  private def atGiver(w: Wanderer, now: Long): Boolean = {
    val npc = w.errand.npc
    val pos = w.player.getPosition
    val d = Math.hypot(pos.getX - npc.x, pos.getY - npc.y)
    if (d <= Quest.TalkCells - 0.5 && d >= 1.5 && !w.hasGoal) true
    else if (w.hasGoal && Math.max(Math.abs(pos.getX - w.goalX), Math.abs(pos.getY - w.goalY)) <= 1 && d <= Quest.TalkCells) {
      w.hasGoal = false
      true
    } else {
      if (!w.hasGoal || Math.hypot(w.goalX - npc.x, w.goalY - npc.y) > Quest.TalkCells) {
        val at = talkSpot(npc, pos.getX, pos.getY)
        if (at != null) walkTo(w, at.getX, at.getY, now, roam = true)
      }
      if (w.stuck) {
        // Nowhere by them to stand that it can get to: on with the quest from where it is
        w.stuck = false
        w.hasGoal = false
        true
      } else false
    }
  }

  /** Somewhere to stand to talk to `npc`: open ground two to three cells from them, the nearest to
    * (x, y). */
  private def talkSpot(npc: Npc, x: Int, y: Int): Position = {
    val world = instance.world
    var best: Position = null
    var bestSq = Long.MaxValue
    var dy = -3
    while (dy <= 3) {
      var dx = -3
      while (dx <= 3) {
        val r = dx * dx + dy * dy
        val cx = npc.x + dx
        val cy = npc.y + dy
        if (r >= 4 && r <= 10 && ways.reaches(cx, cy) && world.gateAt(cx, cy) == null) {
          val d = distSq(cx, cy, x, y)
          if (d < bestSq) { bestSq = d; best = new Position(cx, cy) }
        }
        dx += 1
      }
      dy += 1
    }
    best
  }

  /** Out in its quest's land: now and then a spot of the land of its own first, then a camp, its mobs fought
    * (the fight picks them), its gold walked over, and on; once it has its kills, back to the giver. */
  private def hunt(w: Wanderer, now: Long): Unit = {
    if (w.kills >= w.killsWanted) { w.doing = WorldBots.HandingIn; w.hasGoal = false; w.camp = null; w.roaming = false; return }
    val p = w.player
    val pos = p.getPosition
    // Into a camp only well enough to come out of it: nearly whole for one whose mobs hit hard
    val heavy = w.errand != null && w.errand.camps.nonEmpty && w.errand.camps(0).kind.mob.attackEveryMs >= WorldBots.HeavyEveryMs
    if (p.getHealth < p.getMaxHealth * (if (heavy) WorldBots.EngageHeavyAbove else WorldBots.EngageAbove)) { startResting(w); return }
    // Wandering the land a while, as a player looking for somewhere to hunt does: the next camp is picked from
    // where that leaves it, which is nobody else's way to theirs
    if (w.roaming) {
      if (Math.max(Math.abs(pos.getX - w.roamX), Math.abs(pos.getY - w.roamY)) <= WorldBots.ArrivedCells || w.stuck) {
        w.roaming = false
        w.stuck = false
        w.hasGoal = false
      } else { walkTo(w, w.roamX, w.roamY, now, roam = true); return }
    }
    if (w.camp == null || w.camp.dismissed) {
      if (w.camp != null) w.lastCamp = w.camp
      w.stuck = false
      w.camp = nextCamp(w, now)
      w.campClaimed = false
      w.hasGoal = false
      if (w.camp == null) {
        // Every camp of its land cleared or someone else's: back with what it has, or (with nothing yet)
        // another quest, as a player finding a land hunted bare would
        if (w.kills > 0) { w.doing = WorldBots.HandingIn; w.hasGoal = false }
        else takeNext(w, now)
        return
      }
    }
    val c = w.camp
    // Coming up to it, as a player does who sees only as far as a screen shows: someone else at it, and
    // it is theirs (a camp is the first comer's): another of the land's, and this one let be a while
    if (!w.campClaimed && distSq(pos.getX, pos.getY, c.camp.x, c.camp.y) <= WorldBots.CampLookCells.toLong * WorldBots.CampLookCells) {
      if (someoneAt(c, p)) {
        if (w.campsLetBe.size > 16) w.campsLetBe.clear()
        w.campsLetBe.put(c, java.lang.Long.valueOf(now + WorldBots.LetCampBeMs))
        // (Straight on to another, not wandering about the land round the one it leaves them)
        moveOn(w, c, roam = false)
        w.campIdleSince = 0L
        return
      }
      w.campClaimed = true
    }
    var alive = false
    var k = 0
    while (k < c.mobs.length && !alive) {
      val mp = c.mobs(k).player
      if (!mp.isDead && !givenUp(w, mp.getId, now)) alive = true
      k += 1
    }
    if (!alive) {
      // Cleared (its gold walked over by now: goldNear goes first): the next
      moveOn(w, c)
    } else {
      // Into the camp: its mobs are fought as they come within reach (pickFight), and one strolling
      // about its home is in reach by the time it stands at the middle. Standing there with none of them
      // to fight (off after someone else, further than it looks), it moves on, as a player would
      val at = openNear(c.camp.x, c.camp.y, c.camp.radius)
      if (at != null) walkTo(w, at.getX, at.getY, now, roam = true)
      val there = at != null && Math.max(Math.abs(pos.getX - at.getX), Math.abs(pos.getY - at.getY)) <= 2
      if (!there) w.campIdleSince = 0L
      else if (w.campIdleSince == 0L) w.campIdleSince = now
      if (at == null || w.stuck || (there && now - w.campIdleSince > WorldBots.CampIdleMs)) {
        w.stuck = false
        moveOn(w, c)
        w.campIdleSince = 0L
      }
    }
  }

  /** Done with camp `c` (cleared, nothing of it to fight; or someone else's, and then not `roam`): on to
    * another, by a spot of the land of its own `RoamShare` times in a hundred. */
  private def moveOn(w: Wanderer, c: MobCamp, roam: Boolean = true): Unit = {
    w.lastCamp = c
    w.camp = null
    w.hasGoal = false
    if (roam && w.errand != null && random.nextInt(100) < WorldBots.RoamShare) {
      val at = landSpot(w.errand, w.player.getPosition, c)
      if (at != null) { w.roaming = true; w.roamX = at.getX; w.roamY = at.getY }
    }
  }

  /** Somewhere of the land of `e`'s mob to wander to: open ground off one of its camps, any of them, past
    * every camp's reach and out of the town, and (from `from`, if given) none of the straight way there
    * through the reach of a camp but `leaving` (the one it stands at): wandering, a bot walked through the
    * camp of someone it had just left it to, where a player looking for somewhere to hunt goes round; null
    * if a few tries find none. */
  private def landSpot(e: Errand, from: Position = null, leaving: MobCamp = null): Position = {
    var tries = 0
    while (tries < WorldBots.LandSpotTries) {
      tries += 1
      // (Wandering on from a camp, any camp of the land; setting out for the land, one near a player likelier)
      val c = if (from == null) drawCamp(e) else e.camps(random.nextInt(e.camps.length))
      val a = random.nextDouble() * 2 * Math.PI
      val r = WorldBots.ClearOfCampsCells + 2 + random.nextInt(WorldBots.LandSpotSpreadCells)
      val at = openNear((c.camp.x + Math.cos(a) * r).toInt, (c.camp.y + Math.sin(a) * r).toInt, 5)
      if (at != null && !inTown(at.getX, at.getY) && clearOfCamps(at.getX, at.getY, WorldBots.ClearOfCampsCells) &&
          (from == null || wayClearOfCamps(from.getX, from.getY, at.getX, at.getY, leaving))) return at
    }
    null
  }

  /** Does the straight way from (ax, ay) to (bx, by) keep further than a camp's leash from the middle of every
    * camp but `but`? */
  private def wayClearOfCamps(ax: Int, ay: Int, bx: Int, by: Int, but: MobCamp): Boolean = {
    val dx = (bx - ax).toDouble
    val dy = (by - ay).toDouble
    val len2 = Math.max(1.0, dx * dx + dy * dy)
    val most = Mob.LeashCells.toDouble * Mob.LeashCells
    var i = 0
    while (i < allCamps.length) {
      if (allCamps(i) ne but) {
        val c = allCamps(i).camp
        val t = Math.max(0.0, Math.min(1.0, ((c.x - ax) * dx + (c.y - ay) * dy) / len2))
        val ex = ax + t * dx - c.x
        val ey = ay + t * dy - c.y
        if (ex * ex + ey * ey <= most) return false
      }
      i += 1
    }
    true
  }

  /** The camp of its quest's land to clear next: one with a mob alive that it hasn't given up on, not the
    * one it cleared last nor one it found someone else at lately, nor one it can see someone at (within
    * `CampLookCells` of it: further off, it walks up to it to see, as a player does); null for none. The
    * nearer the likelier, but far from always the nearest, and seldom one another of the zone's bots is
    * at or on its way to: with all of them taking the nearest, the land's bots walked one round of it on
    * top of each other. */
  private def nextCamp(w: Wanderer, now: Long, byPlayers: Boolean = true): MobCamp = {
    val e = w.errand
    if (e == null) return null
    val pos = w.player.getPosition
    val look = WorldBots.CampLookCells.toLong * WorldBots.CampLookCells
    val pulled = playersHeeded > 0
    // With players in the zone and none of them near it (fresh from its giver, or they have moved on), it
    // sets out for a part of its land near one of them, if its land has one: a camp there, the nearer them
    // the likelier, and from then on the nearest to itself as ever, leaning their way
    val afar = pulled && byPlayers && (w.farAfield || cellsFromAPlayer(pos.getX, pos.getY) > playerNear)
    w.farAfield = false
    var best: MobCamp = null
    var bestScore = Double.MaxValue
    var i = 0
    while (i < e.camps.length) {
      val c = e.camps(i)
      val by = if (pulled) pull(c.camp.x, c.camp.y) else 1.0
      if ((!afar || by > 1.0) &&
          !c.dismissed && (c ne w.lastCamp) && c.mobs.exists(m => !m.player.isDead && !givenUp(w, m.player.getId, now)) &&
          !letBe(w, c, now) && !(distSq(pos.getX, pos.getY, c.camp.x, c.camp.y) <= look && someoneAt(c, w.player))) {
        val taken = if (anotherBotsCamp(w, c)) WorldBots.CampTakenFactor else 1.0
        val score =
          // (Afar: the least of -log(u) / weight is a draw by weight, the weight what its `pull` is over one)
          if (afar) -Math.log(1.0 - random.nextDouble()) * taken / (by - 1.0)
          else Math.sqrt(distSq(pos.getX, pos.getY, c.camp.x, c.camp.y).toDouble) *
            (WorldBots.CampPickLeast + (WorldBots.CampPickMost - WorldBots.CampPickLeast) * random.nextDouble()) * taken / by
        if (score < bestScore) { bestScore = score; best = c }
      }
      i += 1
    }
    if (best != null || !afar) return best
    // No part of its land near any of them. Another of its quests, then, whose land has: a player has several
    // in their log and hunts where the hunting is. It sets out for that land at once (what it killed for this
    // one is paid when it next hands a quest in: `owed`); with no such quest, the nearest camp to itself, as
    // with nobody in the zone
    if (pullOf(e) <= 1.0) {
      val other = drawErrand(w)
      if ((other ne e) && pullOf(other) > 1.0) {
        w.owed += payFor(w)
        take(w, other)
        w.doing = WorldBots.Hunting
        switched += 1
        return nextCamp(w, now)
      }
    }
    nextCamp(w, now, byPlayers = false)
  }

  /** Is another of the zone's bots at camp `c` or on its way to it? */
  private def anotherBotsCamp(w: Wanderer, c: MobCamp): Boolean = {
    var i = 0
    while (i < wanderers.size) {
      val o = wanderers.get(i)
      if ((o ne w) && (o.camp eq c) && !o.player.isDead) return true
      i += 1
    }
    false
  }

  /** Is `c` a camp it came up to and found someone else at, a while ago (`LetCampBeMs`)? */
  private def letBe(w: Wanderer, c: MobCamp, now: Long): Boolean = {
    val until = w.campsLetBe.get(c)
    until != null && now < until.longValue
  }

  /** Is anyone but `self` (a player, or another of the world's bots) at the camp: within `BusyCells` of
    * its middle, alive? Its mobs are theirs to fight. */
  private def someoneAt(c: MobCamp, self: Player): Boolean = {
    val most = (WorldBots.BusyCells * WorldBots.BusyCells).toLong
    val it = instance.registry.getAwake.iterator()
    while (it.hasNext) {
      val q = it.next()
      if ((q ne self) && !Mob.is(q.getId) && !q.isDead && distSq(q.getPosition.getX, q.getPosition.getY, c.camp.x, c.camp.y) <= most)
        return true
    }
    false
  }

  /** Is any mob after `p`? */
  private def mobAfter(p: Player): Boolean = {
    val cs = instance.awakeMobCamps
    val awake = instance.awakeCampCount
    var i = 0
    while (i < awake) {
      val c = cs(i)
      if (c.awake) {
        var k = 0
        while (k < c.mobs.length) { if ((c.mobs(k).target eq p) && !c.mobs(k).player.isDead) return true; k += 1 }
      }
      i += 1
    }
    false
  }

  /** Is (x, y) further than `ClearOfCampsCells` from the middle of every camp awake? */
  private def clearOfAwakeCamps(x: Int, y: Int): Boolean = {
    val most = (WorldBots.ClearOfCampsCells * WorldBots.ClearOfCampsCells).toLong
    val cs = instance.awakeMobCamps
    val awake = instance.awakeCampCount
    var i = 0
    while (i < awake) {
      if (cs(i).awake && !cs(i).dismissed && distSq(x, y, cs(i).camp.x, cs(i).camp.y) <= most) return false
      i += 1
    }
    true
  }

  /** Gold lying on the ground near it: the pile it set off for, until it is taken or it has tried for it
    * `GreedGiveUpMs` (wherever the way there takes it: one judged by how near it is at each look was set
    * off for and given up by turns, the way round a wall taking the bot out of reach of it and back); else
    * the nearest within `GreedCells`. Walked to; whether there was one. */
  private def goldNear(w: Wanderer, now: Long): Boolean = {
    val pos = w.player.getPosition
    var best: GoldPile = null
    var bestSq = (WorldBots.GreedCells * WorldBots.GreedCells).toLong
    var going: GoldPile = null
    instance.forEachGoldPile { pile =>
      if (pile.id == w.pile) going = pile
      else if (pile.id != w.skipPile) {
        val d = distSq(pos.getX, pos.getY, pile.x, pile.y)
        if (d <= bestSq && now - pile.fellAt < Gold.LiesMs - 1000) { bestSq = d; best = pile }
      }
    }
    if (going != null && now - w.pileSince > WorldBots.GreedGiveUpMs) {
      w.skipPile = going.id
      going = null
    }
    val pile = if (going != null) going else best
    if (pile == null) { w.pile = -1; return false }
    if (pile.id != w.pile) { w.pile = pile.id; w.pileSince = now }
    walkTo(w, pile.x, pile.y, now)
    true
  }

  /** Walking about its town between two stands. */
  private def stroll(w: Wanderer, now: Long): Unit = {
    val pos = w.player.getPosition
    if (w.hasGoal) {
      if (Math.max(Math.abs(pos.getX - w.goalX), Math.abs(pos.getY - w.goalY)) <= 1 || w.stuck) {
        w.hasGoal = false
        w.stuck = false
        w.strollAt = now + WorldBots.StrollPauseLeastMs + random.nextInt(WorldBots.StrollPauseMostMs)
      }
    } else if (now >= w.strollAt) {
      val r = WorldBots.StrollCells
      val x = pos.getX + random.nextInt(2 * r + 1) - r
      val y = pos.getY + random.nextInt(2 * r + 1) - r
      if (inTown(x, y)) {
        val at = openNear(x, y, 3)
        if (at != null && inTown(at.getX, at.getY)) walkTo(w, at.getX, at.getY, now)
      }
      if (!w.hasGoal) w.strollAt = now + 500
    }
  }

  /** Off to (x, y): a way is found as it next steps, unless it is going there already. With `roam`, a long
    * way (to a giver, a camp, a spot of a land, a place to see) goes by places of its own off the straight
    * line (`pickVia`), a leg at a time: by the zone's ways, every bot's way between two places far apart
    * went round by the ways toward the town, and they walked the same few tracks on top of each other. */
  private def walkTo(w: Wanderer, x: Int, y: Int, now: Long, roam: Boolean = false): Unit = {
    if (w.hasGoal && w.goalX == x && w.goalY == y) return
    // A goal that moved only a little (a mob it walks at, strolling) keeps its way while it ends near it
    val drift = Math.max(Math.abs(w.goalX - x), Math.abs(w.goalY - y))
    val keep = w.hasGoal && drift <= WorldBots.GoalDrift && (w.routeLength > 0 || w.hasVia)
    // ...and a long way the legs it set out on, while the place it goes to is near the same
    val keepVia = w.hasGoal && w.hasVia && roam && drift <= WorldBots.ViaKeepCells
    w.hasGoal = true
    w.goalX = x
    w.goalY = y
    if (!keep) {
      w.clearRoute()
      w.progressAt = now
      w.reroutes = 0
      w.stuck = false
      if (!keepVia) { w.hasVia = false; if (roam) pickVia(w) }
    }
  }

  /** A place of its own on the way to its goal, if that is further than `RoamFarCells`: `RoamLegLeast` to
    * `RoamLegMost` cells toward it, as far to one side as `RoamSideShare` of that, on open ground past every
    * camp's reach; none if a few tries find nowhere. */
  private def pickVia(w: Wanderer): Unit = {
    w.hasVia = false
    val pos = w.player.getPosition
    val dx = (w.goalX - pos.getX).toDouble
    val dy = (w.goalY - pos.getY).toDouble
    val d = Math.hypot(dx, dy)
    if (d <= WorldBots.RoamFarCells) return
    val ux = dx / d
    val uy = dy / d
    var tries = 0
    while (tries < WorldBots.ViaTries) {
      tries += 1
      val along = Math.min(d - WorldBots.RoamLegLeast, WorldBots.RoamLegLeast + random.nextDouble() * (WorldBots.RoamLegMost - WorldBots.RoamLegLeast))
      val side = (random.nextDouble() * 2 - 1) * along * WorldBots.RoamSideShare
      val at = openNear((pos.getX + ux * along - uy * side).toInt, (pos.getY + uy * along + ux * side).toInt, 6)
      if (at != null && Math.max(Math.abs(at.getX - pos.getX), Math.abs(at.getY - pos.getY)) < WorldBots.NearCells &&
          clearOfCamps(at.getX, at.getY, WorldBots.ClearOfCampsCells)) {
        w.hasVia = true
        w.viaX = at.getX
        w.viaY = at.getY
        return
      }
    }
  }

  // ── Walking ────────────────────────────────────────────────────────────

  /** How long it waits between two steps: its character's pace as a player of it walks (Movement), a
    * slow, a boost or a phase as they change a player's. */
  private def stepMs(p: Player): Long =
    Movement.stepIntervalMs(CharacterDef.get(p.getCharacterId).moveSpeed, charging = false, chargeLevel = 0,
      phased = p.isPhased, speedBoost = p.hasSpeedBoost, slowed = p.isSlowed, slowMultiplier = p.getSlowMultiplier).toLong

  /** Its steps that have fallen due by `now`, counted from when the last fell due: two at the most. Held
    * (frozen, rooted, stunned, in the air) or dead, it takes none and saves none up. A step straight across
    * the screen goes twice as far on it as one down it, and takes two intervals, as a player's does
    * (Movement.intervalsFor): the next waits an interval more. Every step at one interval, it walked
    * across the screen at twice anyone's pace. */
  private def takeDueSteps(w: Wanderer, now: Long): Unit = {
    val p = w.player
    // (and a moment after a hold, taking in where it is: WorldBots.think)
    if (p.isDead || p.isFrozen || p.isRooted || p.isStunned || p.isAirborne || now < w.stillUntil) { w.lastStep = now; return }
    val every = stepMs(p)
    var due = w.lastStep
    var steps = 0
    while (steps < 2 && now - due >= every) {
      w.stepIntervals = 1
      step(w, now)
      due = Movement.nextStepFrom(due + every * w.stepIntervals, now, WorldBots.FreshStepMs)
      steps += 1
    }
    w.lastStep = due
  }

  private def step(w: Wanderer, now: Long): Unit = {
    val t = w.target
    if (w.leaving && w.gate == null && !w.hasGoal) return
    if (t != null && !t.isDead && !w.fleeing) fightStep(w, t, now)
    else if (w.hasGoal) walkStep(w, now)
  }

  /**
   * A step in a fight with `t`: in at them while it has no clear shot or they are past its range; back off
   * one who is too close for one that fights from range; round them now and then; else it stands and
   * strikes. **Each move held a while, as a player holds a key** (`HoldLeastMs` to `HoldMostMs`, standing
   * `StandLeastMs` to `StandMostMs`), and only then chosen afresh, or as soon as it is blocked: chosen afresh
   * at every step, it turned twice a second and went two steps one way, in and out at the edge of where it
   * wants them and back and forth round them, where a player (the owner's own session, 2026-11-29) turned a
   * quarter of that and went six. Just in from fighting nothing it goes on as it was a moment (`turnedTo`).
   */
  private def fightStep(w: Wanderer, t: Player, now: Long): Unit = {
    val p = w.player
    val pos = p.getPosition
    val tp = t.getPosition
    val dx = (tp.getX - pos.getX).toFloat
    val dy = (tp.getY - pos.getY).toFloat
    val d = Math.sqrt(dx * dx + dy * dy).toFloat
    // Standing on the cell it is on (a mob walked onto it): off it first, or it has no way to strike them
    // and none to walk away from them (one stood there, striking nowhere, until it was dead)
    if (d < 1f) { w.moveUntil = 0L; if (!backOff(w, tp)) strafeStep(w, tp, now); return }
    val character = p.getCharacterId
    val role = fighter.roleOf(character)
    val range = fighter.getPreferredRange(character)
    // How near it lets them come: one that strikes from range keeps out of a mob's blow (a heavy one's
    // is most of its life), and a ranged one a good way off anyone; measured against whoever is nearest
    // of them and every mob after it, not only the one it shoots at (another of the camp walked up
    // behind it and struck)
    val m = w.mob
    val keepOut =
      if (role == CombatRole.Melee) 0f
      else Math.max(if (role == CombatRole.Ranged) range * 0.55f else 0f,
        if (m != null && (m.player eq t)) Townsfolk.reachOf(ProjectileDef.get(m.kind.primaryProjectileType)) +
          (if (m.kind.mob.attackEveryMs >= WorldBots.HeavyEveryMs) WorldBots.ClearOfHeavyBlowCells else WorldBots.ClearOfBlowCells)
        else 0f)
    val nearestSq = if (keepOut > 0f) nearestThreatSq(w, tp, pos.getX, pos.getY) else 0L
    val nearest = if (keepOut > 0f) Math.sqrt(nearestSq.toDouble).toFloat else d
    // Further than it fights from, which a sidestep or a stand held a moment may leave it (they walked off, or
    // it did): chosen afresh
    val outOfBand = range * 1.15f + 1.5f
    // A move held while nothing comes nearer than it keeps them, as a player holds a key while nothing
    // urgent happens: something in too close (a mob walking up as it stood, or as it came in), and it is
    // chosen afresh at once; backing off is held only while each step still gains ground. (Every move held
    // whatever came, the world's bots were struck down by mobs three times as often)
    if (now < w.moveUntil) {
      val danger = nearest < keepOut
      w.move match {
        case WorldBots.MoveHold =>
          val keepOn =
            if (w.retreating) awayFrom(w, tp, nearestSq) && nearest < keepOut + WorldBots.RetreatPastCells
            else !danger && d <= outOfBand
          if (keepOn && slide(w)) return
        case WorldBots.MoveStand => if (!danger && d <= outOfBand) return
        case WorldBots.MoveApproach => if (!danger && approach(w, tp.getX, tp.getY, now) != WorldBots.Stood) return
        case _ => if (!danger) { if (w.hasGoal) walkStep(w, now); return }
      }
      w.moveUntil = 0L
    }
    val primary = CharacterDef.get(character).primaryProjectileType
    val clear = fighter.lineOfFire(pos.getX, pos.getY, tp.getX, tp.getY, primary)
    // Coming in, a key held no longer than takes it to where it would stop
    val inFor = Math.max(1f, d - range)
    if (!mayStrike(p, t) && !Mob.is(t.getId)) {
      // Someone it may not strike where they stand (in a town nobody wants them in): it keeps its
      // distance; out of the town itself to strike someone outside it
      if (inTown(t) && !instance.isWanted(t.getId)) { if (d < range) { if (backOff(w, tp)) hold(w, now) } else stand(w, now) }
      else holdApproach(w, approach(w, tp.getX, tp.getY, now), inFor, now)
    } else if (nearest < keepOut) {
      if (backOff(w, tp)) { hold(w, now); w.retreating = true }
      else if (strafeStep(w, tp, now)) hold(w, now)
    }
    else if (!clear) {
      // No shot from here: round them for one where coming nearer would bring it into their reach
      if (d > keepOut + 2f) holdApproach(w, approach(w, tp.getX, tp.getY, now), inFor, now)
      else if (strafeStep(w, tp, now)) hold(w, now)
    } else if (d > range * 1.15f + 0.5f && !(comingAt(w, t, d) && d <= fighter.getMaxRange(character) + 2))
      holdApproach(w, approach(w, tp.getX, tp.getY, now), inFor, now)
    else if (role != CombatRole.Melee && (now < w.strafeUntil || random.nextInt(100) < WorldBots.StrafeShare)) {
      if (strafeStep(w, tp, now)) hold(w, now)
    } else stand(w, now)
  }

  /** Is `t` (`d` away) coming at it: a mob after it, or someone nearer by a cell than it saw them a moment ago?
    * Then it lets them come into its reach rather than walk in at them: walking in at a mob coming at it, a
    * bot from range had it too near, backed off past where it wanted it, walked in again, in and out by turns,
    * where a player lets it come and strikes. */
  private def comingAt(w: Wanderer, t: Player, d: Float): Boolean = {
    val m = w.mob
    if (m != null && (m.player eq t)) return m.target eq w.player
    if (w.seenOf ne t) return false
    val now = GameClock.now()
    val pos = w.player.getPosition
    val n = WorldBots.SeenLooks
    val have = Math.min(w.seenCount, n)
    var j = 0
    while (j < have) {
      val at = (w.seenCount - 1 - j) % n
      if (now - w.seenAt(at) >= WorldBots.HeadingMs)
        return Math.hypot(w.seenX(at) - pos.getX, w.seenY(at) - pos.getY) >= d + 1
      j += 1
    }
    false
  }

  /** Would its held step take it no nearer the nearest of (tp) and the mobs closing on it than it is
    * (`nearestSq` away)? */
  private def awayFrom(w: Wanderer, tp: Position, nearestSq: Long): Boolean = {
    val pos = w.player.getPosition
    nearestThreatSq(w, tp, pos.getX + w.moveDx, pos.getY + w.moveDy) >= nearestSq
  }

  /** Its held step, or (blocked: a tree, a wall's corner) one of the two an eighth of a turn either side of
    * it, as a player holding a key slides along what they walk into: turned back at once, a bot circling
    * someone among trees went back and forth. Whether it stepped. */
  private def slide(w: Wanderer): Boolean = {
    val (dx, dy) = (w.moveDx, w.moveDy)
    if (tryStep(w, dx, dy)) return true
    // The eight ways in turn round the compass; the held one's place among them, and its two neighbours
    var k = 0
    while (k < 8 && (WorldBots.Compass(2 * k) != dx || WorldBots.Compass(2 * k + 1) != dy)) k += 1
    if (k == 8) return false
    val side = if (random.nextBoolean()) 1 else -1
    var i = 0
    while (i < 2) {
      val j = (k + (if (i == 0) side else -side) + 8) % 8
      if (tryStep(w, WorldBots.Compass(2 * j), WorldBots.Compass(2 * j + 1))) return true
      i += 1
    }
    false
  }

  /** The step it just took held a while, as a key held down. */
  private def hold(w: Wanderer, now: Long): Unit = {
    w.retreating = false
    w.move = WorldBots.MoveHold
    w.moveDx = w.lastDx
    w.moveDy = w.lastDy
    w.moveUntil = now + WorldBots.HoldLeastMs + random.nextInt(WorldBots.HoldMostMs - WorldBots.HoldLeastMs + 1)
  }

  /** Standing where it is a while (it strikes from here). */
  private def stand(w: Wanderer, now: Long): Unit = {
    w.retreating = false
    w.move = WorldBots.MoveStand
    w.moveUntil = now + WorldBots.StandLeastMs + random.nextInt(WorldBots.StandMostMs - WorldBots.StandLeastMs + 1)
  }

  /** Coming in at them, `how` it stepped (`approach`): straight, its step held, but no longer than takes it
    * `cells` (to where it would stop); along a way round what is between them, that way held as long. */
  private def holdApproach(w: Wanderer, how: Int, cells: Float, now: Long): Unit = {
    if (how == WorldBots.Stood) return
    if (how == WorldBots.Straight) hold(w, now) else {
      w.retreating = false
      w.move = WorldBots.MoveApproach
      w.moveUntil = now + WorldBots.HoldLeastMs + random.nextInt(WorldBots.HoldMostMs - WorldBots.HoldLeastMs + 1)
    }
    w.moveUntil = Math.min(w.moveUntil, now + (cells * stepMs(w.player)).toLong)
  }

  /** A step at (gx, gy): straight while the straight way is open, else along a way round what is in it
    * (the box's search, kept until the goal moves or it is moved off it). How it stepped: `Straight`,
    * `AlongAWay`, or not at all (`Stood`). */
  private def approach(w: Wanderer, gx: Int, gy: Int, now: Long): Int = {
    val pos = w.player.getPosition
    val x = pos.getX
    val y = pos.getY
    if (Math.max(Math.abs(gx - x), Math.abs(gy - y)) <= 1) return WorldBots.Stood
    if (straightWayOpen(w, x, y, gx, gy, WorldBots.StraightCells))
      return if (stepStraight(w, gx - x, gy - y)) WorldBots.Straight else WorldBots.Stood
    val stale = w.chaseLength == 0 || w.chaseNext >= w.chaseLength ||
      Math.max(Math.abs(w.chaseGoalX - gx), Math.abs(w.chaseGoalY - gy)) > WorldBots.GoalDrift ||
      now - w.chasedAt > WorldBots.ChaseAgainMs
    if (stale) {
      ground.through = null
      box.moveTo(x - WorldBots.BoxHalf, y - WorldBots.BoxHalf)
      w.chaseLength = box.find(x, y, gx, gy, WorldBots.ChaseMost, w.chase, ground)
      w.chaseNext = 0
      w.chaseGoalX = gx
      w.chaseGoalY = gy
      w.chasedAt = now
    }
    if (w.chaseNext < w.chaseLength) {
      val c = w.chase(w.chaseNext)
      val cx = WorldWays.xOf(c)
      val cy = WorldWays.yOf(c)
      if (Math.max(Math.abs(cx - x), Math.abs(cy - y)) == 1 && tryStep(w, cx - x, cy - y)) { w.chaseNext += 1; return WorldBots.AlongAWay }
      w.clearChase()
    }
    WorldBots.Stood
  }

  // A look round a bot a few steps out (backOff), its scratch the mobs' clock's own: whether a cell was
  // reached by this look, which of the eight first steps it was reached by, in how many intervals, the queue
  private val lookWidth = 2 * WorldBots.BackOffSteps + 1
  private val lookSeen = new Array[Int](lookWidth * lookWidth)
  private val lookFirst = new Array[Byte](lookWidth * lookWidth)
  private val lookDepth = new Array[Byte](lookWidth * lookWidth)
  private val lookQueue = new Array[Int](lookWidth * lookWidth)
  private var looked = 0

  /**
   * A step away from (tp) and every mob closing on it (`threats`): toward whichever cell it can walk to
   * within `BackOffSteps` of its intervals leaves the nearest of them furthest off, if that is further
   * than where it stands (of two as good, the sooner reached). Its eight neighbours alone, as it was, had
   * it cornered among trees with a way out two cells off. Each cell by the time it takes to reach, a step
   * straight across the screen two intervals (Movement.intervalsFor): counted in steps, it backed off
   * across the screen, where a mob, which takes every step at one interval, gains on it. Whether it stepped.
   */
  private def backOff(w: Wanderer, tp: Position): Boolean = {
    val pos = w.player.getPosition
    val r = WorldBots.BackOffSteps
    val x0 = pos.getX - r
    val y0 = pos.getY - r
    looked += 1
    if (looked == Int.MaxValue) { java.util.Arrays.fill(lookSeen, 0); looked = 1 }
    val start = r * lookWidth + r
    lookSeen(start) = looked
    lookDepth(start) = 0
    lookQueue(0) = start
    var tail = 1
    // The cells an interval away, then two, and on: a cell is set out from once, at the soonest it is reached
    var depth = 0
    while (depth < r) {
      var i = 0
      while (i < tail) {
        val c = lookQueue(i)
        i += 1
        if (lookDepth(c) == depth) {
          val cx = x0 + c % lookWidth
          val cy = y0 + c / lookWidth
          var k = 0
          while (k < 8) {
            val dx = WorldWays.StepX(k)
            val dy = WorldWays.StepY(k)
            val reached = depth + Movement.intervalsFor(dx, dy)
            val n = (cy + dy - y0) * lookWidth + (cx + dx - x0)
            if (reached <= r && n >= 0 && n < lookSeen.length && Math.abs(cx + dx - pos.getX) <= r &&
                (lookSeen(n) != looked || reached < lookDepth(n)) && mayStepTo(w, cx, cy, dx, dy)) {
              if (lookSeen(n) != looked) { lookSeen(n) = looked; lookQueue(tail) = n; tail += 1 }
              lookDepth(n) = reached.toByte
              lookFirst(n) = (if (c == start) k else lookFirst(c)).toByte
            }
            k += 1
          }
        }
      }
      depth += 1
    }
    var bestSq = nearestThreatSq(w, tp, pos.getX, pos.getY)
    var bestDepth = 0
    var bestFirst = -1
    var i = 1
    while (i < tail) {
      val c = lookQueue(i)
      val d = nearestThreatSq(w, tp, x0 + c % lookWidth, y0 + c / lookWidth)
      if (d > bestSq || (d == bestSq && bestFirst >= 0 && lookDepth(c) < bestDepth)) {
        bestSq = d
        bestDepth = lookDepth(c)
        bestFirst = lookFirst(c)
      }
      i += 1
    }
    bestFirst >= 0 && tryStep(w, WorldWays.StepX(bestFirst), WorldWays.StepY(bestFirst))
  }

  /** How far (squared) (x, y) is from the nearest of (tp) and the mobs closing on it (the living), where
    * each stands now. */
  private def nearestThreatSq(w: Wanderer, tp: Position, x: Int, y: Int): Long = {
    var least = distSq(x, y, tp.getX, tp.getY)
    var i = 0
    while (i < w.threatCount) {
      val t = w.threats(i)
      if (!t.isDead) {
        val at = t.getPosition
        val d = distSq(x, y, at.getX, at.getY)
        if (d < least) least = d
      }
      i += 1
    }
    least
  }

  /** A step round (tp), across the way to them, one way a while and then the other: whether it stepped. */
  private def strafeStep(w: Wanderer, tp: Position, now: Long): Boolean = {
    val pos = w.player.getPosition
    if (now >= w.strafeUntil) {
      // Round them the same way more often than not, as a player circling someone does
      if (random.nextInt(100) < WorldBots.StrafeTurnShare) w.strafe = -w.strafe
      w.strafeUntil = now + WorldBots.StrafeLeastMs + random.nextInt(WorldBots.StrafeMostMs)
    }
    val dx = tp.getX - pos.getX
    val dy = tp.getY - pos.getY
    if (dx == 0 && dy == 0) return false
    // Of the eight ways, the nearest to straight across the way to them: each axis's sign alone was an eighth
    // of a turn off it as often as not, toward them or away, and held a moment it walked a bot out of its reach
    val k = Math.floorMod(Math.round(Math.atan2(dx * w.strafe, -dy * w.strafe) / (Math.PI / 4)).toInt, 8)
    val sx = WorldBots.Compass(2 * k)
    val sy = WorldBots.Compass(2 * k + 1)
    tryStep(w, sx, sy) || { w.strafe = -w.strafe; tryStep(w, -sx, -sy) }
  }

  /** A step along its way to its goal: found if it has none, or none from where it stands; walking
    * straight to the furthest of the next few cells of it the straight way to which is open. */
  private def walkStep(w: Wanderer, now: Long): Unit = {
    val pos = w.player.getPosition
    val x = pos.getX
    val y = pos.getY
    // By a place of its own on a long way (roaming): at it, the next leg, if the goal is still far
    if (w.hasVia && Math.max(Math.abs(x - w.viaX), Math.abs(y - w.viaY)) <= WorldBots.ArrivedCells) {
      w.clearRoute()
      w.progressAt = now
      w.reroutes = 0
      pickVia(w)
    }
    val gx = if (w.hasVia) w.viaX else w.goalX
    val gy = if (w.hasVia) w.viaY else w.goalY
    if (x == gx && y == gy) return
    if (now - w.progressAt > WorldBots.StuckMs) {
      w.reroutes += 1
      w.progressAt = now
      w.clearRoute()
      if (w.reroutes > WorldBots.ReroutesBeforeStuck) {
        // A place of its own it gets no nearer: on to the goal itself
        if (w.hasVia) { w.hasVia = false; w.reroutes = 0; return }
        w.stuck = true; w.hasGoal = false; gaveUp += 1; return
      }
    }
    if (w.routeNext >= w.routeLength) {
      findWay(w, x, y)
      if (w.routeLength == 0) {
        // No way found: straight at it while that gets it anywhere
        if (!stepStraight(w, w.goalX - x, w.goalY - y)) w.progressAt = Math.min(w.progressAt, now - WorldBots.StuckMs / 2)
        return
      }
    }
    // The cell of its way it walks straight at, held until it is there (or the straight way to it shuts),
    // then the furthest of the next few the straight way to is open: picked afresh at every step, it went
    // a step this way and a step that, as no key held down does
    var k = w.wayK
    if (k < w.routeNext || k >= w.routeLength ||
        !straightWayOpen(w, x, y, WorldWays.xOf(w.route(k)), WorldWays.yOf(w.route(k)), WorldBots.LookAhead + 4)) {
      k = Math.min(w.routeLength - 1, w.routeNext + WorldBots.LookAhead)
      while (k > w.routeNext && !straightWayOpen(w, x, y, WorldWays.xOf(w.route(k)), WorldWays.yOf(w.route(k)), WorldBots.LookAhead + 4)) k -= 1
      w.wayK = k
    }
    val cx = WorldWays.xOf(w.route(k))
    val cy = WorldWays.yOf(w.route(k))
    if (Math.max(Math.abs(cx - x), Math.abs(cy - y)) > 1 && !straightWayOpen(w, x, y, cx, cy, WorldBots.LookAhead + 4)) {
      // Off its way (pushed, pulled, a fight): found again from here
      w.clearRoute()
      return
    }
    if (stepStraight(w, cx - x, cy - y)) {
      val at = w.player.getPosition
      // Its place on the way: past the furthest of the next few cells it stands on
      var m = Math.min(w.routeLength - 1, k + 2)
      while (m >= w.routeNext) {
        val c = w.route(m)
        if (WorldWays.xOf(c) == at.getX && WorldWays.yOf(c) == at.getY) {
          w.routeNext = m + 1
          w.progressAt = now
          m = -1
        } else m -= 1
      }
    }
  }

  /** Its way to its goal from (x, y) (to the place of its own it goes by first, if it has one, which the
    * box reaches or it is given up): over a short way the box's search round both ends; over a long one,
    * or one the box has no way for, the shortest of the zone's tables' (its town's, and its gates' that
    * bots have gone out by); from somewhere none of them reaches, the box's search round it, as near the
    * goal as that gets, to get back onto them. */
  private def findWay(w: Wanderer, x: Int, y: Int): Unit = {
    val gx = if (w.hasVia) w.viaX else w.goalX
    val gy = if (w.hasVia) w.viaY else w.goalY
    w.routeNext = 0
    w.wayK = -1
    ground.through = if (w.leaving) w.gate else null
    if (Math.max(Math.abs(gx - x), Math.abs(gy - y)) <= WorldBots.NearCells) {
      box.moveTo((x + gx) / 2 - WorldBots.BoxHalf, (y + gy) / 2 - WorldBots.BoxHalf)
      val n = box.find(x, y, gx, gy, WorldBots.SearchMost, w.route, ground)
      w.routeLength = n
      if (n > 0 && n < w.route.length && w.route(n - 1) == WorldWays.pack(gx, gy)) return
    }
    // A place of its own the box has no way to (across water, round a ridge): never by the ways home, which
    // go round by the town: on to the goal itself
    if (w.hasVia) {
      w.hasVia = false
      w.routeLength = 0
      findWay(w, x, y)
      return
    }
    var best: WorldWays = null
    var bestLength = Int.MaxValue
    def consider(f: WorldWays): Unit = if (f.reaches(x, y) && f.reaches(gx, gy)) {
      val n = f.way(x, y, gx, gy, scratch)
      if (n > 0 && n < bestLength) { bestLength = n; best = f }
    }
    consider(ways)
    val it = gateWays.values().iterator()
    // (One not made yet is no table: null until its making, off this clock, is over)
    while (it.hasNext) { val f = it.next().get; if (f != null) consider(f) }
    if (best != null) {
      w.routeLength = Math.min(w.route.length, best.way(x, y, gx, gy, w.route))
    } else if (w.routeLength == 0) {
      box.moveTo(x - WorldBots.BoxHalf, y - WorldBots.BoxHalf)
      w.routeLength = box.find(x, y, gx, gy, WorldBots.SearchMost, w.route, ground)
    }
  }

  /** Is the straight way from (x, y) to (gx, gy) open to it, the diagonal steps first as it takes them,
    * no further than `most` steps? */
  private def straightWayOpen(w: Wanderer, x: Int, y: Int, gx: Int, gy: Int, most: Int): Boolean = {
    var cx = x
    var cy = y
    var n = 0
    while ((cx != gx || cy != gy) && n < most) {
      val sx = Integer.signum(gx - cx)
      val sy = Integer.signum(gy - cy)
      if (!mayStepTo(w, cx, cy, sx, sy)) return false
      cx += sx
      cy += sy
      n += 1
    }
    cx == gx && cy == gy
  }

  /** Straight at (dx, dy) away: the diagonal, else the longer axis, else the shorter. */
  private def stepStraight(w: Wanderer, dx: Int, dy: Int): Boolean = {
    val sx = Integer.signum(dx)
    val sy = Integer.signum(dy)
    if (sx != 0 && sy != 0 && tryStep(w, sx, sy)) return true
    if (Math.abs(dx) >= Math.abs(dy)) (sx != 0 && tryStep(w, sx, 0)) || (sy != 0 && tryStep(w, 0, sy))
    else (sy != 0 && tryStep(w, 0, sy)) || (sx != 0 && tryStep(w, sx, 0))
  }

  /** May it step from (x, y) by (dx, dy): onto ground anyone can step on (a diagonal between open cells),
    * onto no gate's pad but the one it is leaving by, and not onto whoever it fights. */
  private def mayStepTo(w: Wanderer, x: Int, y: Int, dx: Int, dy: Int): Boolean = {
    val world = instance.world
    if (!world.canStep(x, y, dx, dy)) return false
    val nx = x + dx
    val ny = y + dy
    val g = world.gateAt(nx, ny)
    if (g != null && !(w.leaving && (g eq w.gate))) return false
    val t = w.target
    t == null || t.getPosition.getX != nx || t.getPosition.getY != ny
  }

  /** The step (dx, dy), if it may be taken and the bot is where it was (a push or a pull moves it from
    * the projectile tick's thread, under its own lock), told to whoever is in sight. */
  private def tryStep(w: Wanderer, dx: Int, dy: Int): Boolean = {
    val p = w.player
    val pos = p.getPosition
    if (!mayStepTo(w, pos.getX, pos.getY, dx, dy)) return false
    val stepped = p.synchronized {
      if ((p.getPosition ne pos) || p.isDead) false
      else {
        p.setPosition(new Position(pos.getX + dx, pos.getY + dy))
        p.setDirection(Direction.fromMovement(dx, dy))
        true
      }
    }
    if (stepped) {
      w.stepIntervals = Movement.intervalsFor(dx, dy)
      w.lastDx = dx
      w.lastDy = dy
      fighter.broadcastBotPosition(p)
    }
    stepped
  }
}

object WorldBots {
  /**
   * Whether a zone opened from now on has bots of its own (MatchLauncher.openWorld). The servers'
   * mains turn it on unless told `GRIDGAME_WORLD_BOTS=off` (`fromEnvironment`), as the load test's are;
   * a server a test makes has none unless the test says so, so no other suite meets them.
   */
  @volatile var enabled: Boolean = false

  /** A zone's tables of ways made by whoever asks, there and then (`WorldBots.waysOn`): a test's, whose zone
    * is played on a clock of its own and has its bots about it at the first tick. */
  private[server] val WaysAtOnce: java.util.concurrent.Executor = WorldWays.Caller

  /** On, unless the environment says `GRIDGAME_WORLD_BOTS=off`. */
  def fromEnvironment: Boolean = !"off".equalsIgnoreCase(System.getenv("GRIDGAME_WORLD_BOTS"))

  /** How many bots a zone has while nobody but them is in it, one fewer for every player in it, and
    * how few at the least, however many players are in it. Thirty were what a player out questing in a
    * zone some five hundred cells across met someone in regularly but not constantly; in a zone 2,880
    * across, with its bots going where its players are (`PlayerNearCells`), sixty-six are: someone on the
    * screen an eighth of the time and someone new every quarter minute, and in each of three zones of
    * different shapes between a tenth and a sixth (WorldBotsMeetTest, measured from a player's place, not
    * a bot's: design/mmo.md, *Bots*, *How many*; thirty there were a twelfth of the time going where
    * players are and a twenty-fifth going where they always went, and sixty a tenth to a seventh, the zone
    * closed in by ranges a point under the tenth). */
  val Most: Int = 66
  val Fewest: Int = 3

  /** **Where players are** (design/mmo.md, *Bots*): with anyone in the zone, a bot choosing a quest, a part
    * of its land, its next camp, a place to see or the way it comes in by weighs what is within
    * `PlayerNearCells` of a player above what is not, the more the nearer, by the square of how many times
    * nearer than that it is, down to `PlayerCloseCells`, within which one place is as likely as another (so
    * what is that near a player is `(PlayerNearCells / PlayerCloseCells)` squared times as likely as what is
    * far from them all); where the first `PlayersHeeded` of the zone's players stand is what it goes by. */
  val PlayerNearCells: Double = 600.0
  val PlayerCloseCells: Double = 150.0
  val PlayersHeeded: Int = 64

  /** One told to go that is still in the zone this long after logs out where it stands. */
  val LeaveGiveUpMs: Long = 4 * 60000L

  /** One in this many sets upon whoever it sees; the rest leave everyone be but whoever strikes them. */
  val AggressiveOneIn: Int = 5

  /** One in this many comes into the world followed by pets (one to three, of any town's), as someone who has been
    * about it may be (design/mmo.md, *Pets*): so a player sees pets about the world they could have. */
  val PetsOneIn: Int = 3

  /** The pets the bot `id` is followed by (a pet's id a place, none for most), picked by its id alone. */
  def petsOf(id: UUID): Seq[Byte] = {
    var h = id.getLeastSignificantBits * 0x9E3779B97F4A7C15L
    h ^= h >>> 29
    def next(n: Int): Int = { h *= 0xBF58476D1CE4E5B9L; h ^= h >>> 31; Math.floorMod(h, n.toLong).toInt }
    if (next(PetsOneIn) != 0) Nil
    else Seq.fill(1 + next(Pet.MostAtOnce))(Pet.all(next(Pet.all.size)).id)
  }

  /** How near one that sets upon whoever it sees sees them: about what a screen shows each way. */
  val SeeCells: Int = 16
  /** ...and not while hurt past this share of its health. */
  val PickFightAbove: Float = 0.6f

  /** A player it fights is given up once they are further than this for `GiveUpMs`, or out of reach
    * for good (dead, gone, in a town nobody wants them in). */
  val GiveUpCells: Float = 30f
  val GiveUpMs: Long = 3000L

  /** One that sets upon whoever it sees sets upon another of the world's bots one time in this many,
    * rolled as it first sees them and kept this long. It sees others as often as there are bots about,
    * so this went with `Most`: six for every ten, which kept a bot's fights with others as few as they
    * were with ten a zone (with six at thirty, most bots that died were killed by other bots). It stays
    * eighteen at sixty-six a zone four times as wide: they are as thick round a player as thirty were in a
    * zone 720 across, and thinner everywhere else. */
  val SetUponBotsOneIn: Int = 18
  val SpareMs: Long = 90000L

  /** How long it holds a blow against whoever struck it, from the last. */
  val GrudgeMs: Long = 15000L

  /** Hurt past this share of its health, it walks off a fight with a player toward its town. */
  val FleeBelow: Float = 0.2f
  /** Hurt past this in a fight with mobs, it walks out of every camp's reach to mend, until this whole;
    * and it goes into a camp no less whole than the third. */
  val RetreatBelow: Float = 0.4f
  val RestUntil: Float = 0.9f
  val EngageAbove: Float = 0.7f
  /** ...and into a camp of mobs that lumber (a blow every `HeavyEveryMs` or slower: 44 to 54 a blow) no
    * less whole than this; one that fights from beside them walks off before the next blow of the
    * heaviest after it could kill it, with this to spare. */
  val EngageHeavyAbove: Float = 0.9f
  val HeavyEveryMs: Int = 1400
  val BlowMargin: Int = 15
  /** Standing at its camp's middle this long with nothing of it to fight, it moves on. */
  val CampIdleMs: Long = 6000L
  /** A mob it has had no shot at for this long is let be for the second. */
  val NoShotMs: Long = 6000L
  val UnreachableMs: Long = 30000L
  /** One that strikes from range keeps this much further from a mob than the mob's blow reaches, and this
    * from one that lumbers (a blow every `HeavyEveryMs` or slower, most of its life): its move held a moment,
    * as a player's is, it was cornered among trees by an Ogre two cells further in. */
  val ClearOfBlowCells: Float = 2f
  val ClearOfHeavyBlowCells: Float = 3f

  /** A mob after it within this is fought; a mob it fights is kept while it is within the second; of a
    * camp it is clearing, the nearest within the third. */
  val MobAfterCells: Int = 14
  val KeepMobCells: Float = 18f
  val CampFightCells: Int = 22
  /** A mob this quick or quicker (its pace, against a player's 0.94 to 1) is fought whatever: walking off
    * one is being bitten all the way. Slower ones are walked off to mend. */
  val QuickMobPace: Float = 0.7f
  /** The mobs after it within this are backed off from all at once; so many of them at the most. */
  val ThreatCells: Int = 10
  val MostThreats: Int = 8
  /** ...kept while it is no further than this share of the distance to the nearest after it. */
  val KeepMobShare: Float = 1.4f
  /** Mending with mobs after it, it walks this far off from the middle of them before it walks home. */
  val WalkOffCells: Int = 20

  /** Someone else this near a camp's middle is at it: its mobs are theirs. One coming up to a camp sees
    * whether anyone is at it this near its middle (a screen's reach of whoever fights there), and lets a
    * camp it found someone at be this long. */
  val BusyCells: Int = 24
  val CampLookCells: Int = 20
  val LetCampBeMs: Long = 60000L

  /** Gold lying this near is walked over, unless it can't be got to in this long. */
  val GreedCells: Int = 12
  val GreedGiveUpMs: Long = 6000L

  /** How long a bot stays in a zone before it goes, at the least and the most. */
  val StayLeastMs: Long = 10 * 60000L
  val StayMostMs: Long = 30 * 60000L

  /** About how often one more comes while the zone has fewer than it is to (half this to one and a half):
    * well ahead of `Most` going at the end of stays of `StayLeastMs` to `StayMostMs` (thirty a zone, one
    * going every forty seconds or so). */
  val ArriveEveryMs: Long = 10000L

  /** In its town, how many in a hundred going log out there rather than walk to a gate. */
  val LogOutInTown: Int = 40

  /** Of a hundred as the world begins: in its town (below the first), by a giver, at a camp, on its way back. */
  val SettleInTown: Int = 15
  val SettleAtGivers: Int = 25
  val SettleHunting: Int = 80
  /** ...out at a camp this many steps along its way toward the town, and out of every camp's reach. */
  val SettleOutCells: Int = 40
  val ClearOfCampsCells: Int = Mob.LeashCells + 6
  /** How many tries it has at a place for each as the world begins, the last in its town. */
  val SettleTries: Int = 8

  /** How long it stands by a giver, and about its town between two quests. */
  val TalkLeastMs: Int = 1500
  val TalkMostMs: Int = 4500
  val IdleLeastMs: Int = 8000
  val IdleMostMs: Int = 45000
  /** Of a hundred handing a quest in to someone in the town, how many stand about it a while. */
  val IdleAfterHandIn: Int = 35
  val StrollCells: Int = 10
  val StrollPauseLeastMs: Int = 1500
  val StrollPauseMostMs: Int = 6000

  /** At least this many kills to a quest it acts out. */
  val FewestKills: Int = 3

  /** How long it stands somewhere its town can't be walked to from before it logs out. */
  val StrandedMs: Long = 15000L

  /** How many steps round itself a bot backing off looks for where to back off to. */
  val BackOffSteps: Int = 8

  /** Someone this much nearer the line of a shot than the shot strikes across it (or this and two nearer
    * whoever it is at) stays its hand: two and a half cells, for a shot of the usual hit circle. */
  val BystanderCells: Double = 0.7

  /** How near a gate's arrival before it walks onto the gate's pad. */
  val PadNearCells: Int = 4

  // The ways: a way's cells kept; how near a goal a search of the box finds the way (else the ways
  // home); the box; how many cells a search settles, in a fight and walking
  val RouteCells: Int = 1024
  val ChaseCells: Int = 64
  val NearCells: Int = 100
  val BoxHalf: Int = 64
  val SearchMost: Int = 20000
  val ChaseMost: Int = 2000
  /** How far along its way it looks for the furthest cell the straight way to is open. */
  val LookAhead: Int = 10
  /** In a fight, how far the straight way to whoever it is after is looked along. */
  val StraightCells: Int = 12
  /** A way is kept while its goal moves no further than this. */
  val GoalDrift: Int = 2
  /** A chase's way is found again this often. */
  val ChaseAgainMs: Long = 700L
  /** No nearer along its way in this long, it finds it again; so many times, and it gives the goal up. */
  val StuckMs: Long = 3000L
  val ReroutesBeforeStuck: Int = 3
  /** A step that fell due longer ago than this is taken from now (Movement.nextStepFrom). */
  val FreshStepMs: Long = 100L
  /** Of a hundred choices of a move in reach of whoever it fights from range (one every `HoldLeastMs` to
    * `StandMostMs` or so: it was every step, at four in a hundred), how many set off round them (for
    * `StrafeLeastMs` to that and `StrafeMostMs` more): about half its time in a fight. */
  val StrafeShare: Int = 10
  val StrafeLeastMs: Int = 600
  val StrafeMostMs: Int = 1800
  /** Of a hundred times it sets off round whoever it fights, how many the other way round from the last. */
  val StrafeTurnShare: Int = 35
  /** The eight ways round the compass, in turn: (dx, dy) pairs. */
  private[bots] val Compass: Array[Int] = Array(1, 0, 1, 1, 0, 1, -1, 1, -1, 0, -1, -1, 0, -1, 1, -1)

  /** How often (in looks, Mobs.ThinkMs apart) it counts the zone's players and its own. */
  val PopulationEveryLooks: Int = 10

  // ── As a player reacts (the owner, 2026-11-29: "the bots play too non-human like in that they react
  // and move around way faster than a human would react") ──

  /** How long a bot takes to see something and act on it, its own between these (a player's is a quarter
    * to two fifths of a second): to turn on whoever struck it, to start moving and bring its aim round on
    * something new, to come to after a hold; and how far behind its eyes its aim is. */
  val ReactLeastMs: Int = 200
  val ReactMostMs: Int = 380
  /** One that sets upon whoever it sees takes its reaction and up to this more to notice someone come into
    * its sight and make up its mind. */
  val NoticeMoreMs: Int = 500
  /** Its hands busy after each press (an attack, a cast, R, an item), as a player's are between two keys:
    * a lobby's bot let fly its Q, its E, its R and its primary in one tick, and one of the world's killed
    * the owner that way, stunned. */
  val PressLeastMs: Int = 160
  val PressMostMs: Int = 320
  /** Where it saw what it fights, kept a look at a time for this many looks (a second at Mobs.ThinkMs); the
    * way they were going read over this long; where it aims carried on from that no further than this. */
  val SeenLooks: Int = 10
  val HeadingMs: Long = 200L
  val LeadMostCells: Double = 6.0
  /** A move in a fight held this long, as a key is held down (four to nine steps at a player's pace), and
    * standing to strike this long, before either is chosen afresh. */
  val HoldLeastMs: Int = 300
  val HoldMostMs: Int = 650
  val StandLeastMs: Int = 200
  val StandMostMs: Int = 500
  /** Backing off, held no further than this past where it keeps whatever comes at it: on past it, it backed
    * off out of its own reach and walked in again. */
  val RetreatPastCells: Float = 3f

  // ── Its ways about the zone (the owner, 2026-11-29: "They should also explore the world more randomly
  // when questing instead of going to and from camps where they often overlap with each other") ──

  /** A way further than this goes by places of its own, each `RoamLegLeast` to `RoamLegMost` cells on and up
    * to `RoamSideShare` of that to one side (each leg the towns' box's search's, under `NearCells`); a few
    * tries for one, and its legs kept while its goal moves no further than `ViaKeepCells` (the nearest cell
    * by a giver to it). */
  val RoamFarCells: Double = 100.0
  val RoamLegLeast: Double = 45.0
  val RoamLegMost: Double = 85.0
  val RoamSideShare: Double = 0.45
  val ViaTries: Int = 4
  val ViaKeepCells: Int = 8
  /** This near a place it walks to, it is there. */
  val ArrivedCells: Int = 3
  /** Of a hundred times it is done with a camp, how many it wanders off to a spot of its land of its own
    * before it picks the next camp from there; such a spot is open ground this far past a camp's reach off
    * one of the land's camps, a few tries for one. */
  val RoamShare: Int = 40
  val LandSpotSpreadCells: Int = 26
  val LandSpotTries: Int = 6
  /** The next camp is the nearest of its land's, each's distance taken as between these shares of itself
    * at random, and this many times over for one another bot is at or on its way to. */
  val CampPickLeast: Double = 0.6
  val CampPickMost: Double = 1.4
  val CampTakenFactor: Double = 3.0
  /** Of a hundred times it is done with a quest (or comes into the world), how many it goes exploring:
    * `SightsLeast` to `MostSights` places to see, a wonder of the zone's `WonderShare` times in a hundred and
    * otherwise a spot of one of its lands, each looked about `LingerLeastMs` to `LingerMostMs`. */
  val ExploreShare: Int = 20
  val SightsLeast: Int = 2
  val MostSights: Int = 4
  val WonderShare: Int = 60
  val LingerLeastMs: Int = 3000
  val LingerMostMs: Int = 9000

  /** How many hirelings a bot keeps walking with it: as many as a player may (Hireling.MostAtOnce, the owner's
    * call, 2026-12-07), each saved up for and hired on its own; how long it tries to get to someone of its town to
    * hire before it gives up, and how long before it tries again. */
  val MostHired: Int = Hireling.MostAtOnce
  val HireGiveUpMs: Long = 60000L
  val HireAgainMs: Long = 120000L

  // What it is about
  final val Taking = 0
  final val Hunting = 1
  final val HandingIn = 2
  final val Idling = 3
  final val Resting = 4
  final val Leaving = 5
  final val Exploring = 6
  final val Hiring = 7

  // Its move in a fight, held (Wanderer.move): a step one way, standing, along its way to them, or going on
  // with what it was doing (just in from fighting nothing)
  final val MoveHold = 1
  final val MoveStand = 2
  final val MoveApproach = 3
  final val MoveCarryOn = 4

  // How it came in at someone (approach)
  final val Stood = 0
  final val Straight = 1
  final val AlongAWay = 2

  /** Who last struck a bot, when, and when the first of their blows in a row landed (what it reacts to). */
  private[bots] final class Struck(val by: UUID, val at: Long, val first: Long)

  /** How wide a character's shots strike across their flight: its primary's hit circle and how far it
    * strays from the aim (a tangent), the widest of its Q's and E's and how far they stray (a fan's half
    * and the wobble), and whether one goes all round. */
  private[bots] final class Spread(val primaryAcross: Double, val wobbleTan: Double, val abilitiesAcross: Double,
                                   val fanTan: Double, val round: Boolean)

  private[bots] val made = new AtomicLong()
}
