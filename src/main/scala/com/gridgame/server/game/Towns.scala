package com.gridgame.server.game

import com.gridgame.common.GameClock
import com.gridgame.common.model._

import java.util.UUID
import java.util.concurrent.ConcurrentHashMap

/** One of a town's people: the player it is in the match, whose look it wears, where it lives, and
  * what it is doing. All of it but `player` and its home is the mobs' clock's own (Towns.tickTowns). */
private[server] final class Townsperson(val player: Player, val kind: CharacterDef, val homeX: Int, val homeY: Int) {
  /** What it strikes with (its look's primary), how far off that lands, and how near it comes. */
  val blow: ProjectileDef = ProjectileDef.get(kind.primaryProjectileType)
  val reach: Float = Townsfolk.reachOf(blow)
  val standOff: Float = Townsfolk.standOffCells(kind)

  /** Who it is after, or null; where they stood at the last look, to tell which way they are going. */
  var target: Player = _
  var targetSeenX = 0
  var targetSeenY = 0
  /** When its last step fell due (Movement.nextStepFrom). */
  var lastStep = 0L
  /** How many of its intervals the step it just took takes (Movement.intervalsFor: two across the screen). */
  var stepIntervals = 1
  /** Where it is strolling to (strollX is Towns.Nowhere for nowhere), and when it next sets off. */
  var strollX: Int = Towns.Nowhere
  var strollY = 0
  var strollAt = 0L
  /** When it last struck, and when it last mended. */
  var struckAt = 0L
  var mendedAt = 0L
  /** When it was found dead (0 while it lives): it is back Townsfolk.RespawnMs after. */
  var diedAt = 0L
  /** Hired away (design/mmo.md, *Hirelings*): whoever hired it has it walking with them now (Hires), and another
    * of the town takes its place at its home, at the next look. A request's thread sets it, the mobs' clock takes
    * it. */
  @volatile var hiredAway = false

  // The way it is following round whatever is between it and where it is going: the cells from its
  // next step on, each y * 65536 + x, what they were found for, and the cell the next follows from
  val route = new Array[Int](Towns.RouteCells)
  var routeLength = 0
  var routeNext = 0
  var routeGoalX = 0
  var routeGoalY = 0
  var routeFromX: Int = Towns.Nowhere
  var routeFromY = 0
  /** When a way was last looked for, and when none was found: none is looked for again for a moment. */
  var searchedAt = 0L
  var noWayAt = 0L

  def clearRoute(): Unit = { routeLength = 0; routeNext = 0; routeFromX = Towns.Nowhere }
}

/** A town of a world's map (one of its regions) with its people: awake while anyone is near enough
  * to be told of them. */
private[server] final class TownState(val region: Region, val folk: Array[Townsperson], val ways: TownWays) {
  var awake = false
  /** Is it a building's inside (design/mmo.md, *Buildings*)? A room's people are never out of what the match's
    * ticks walk (`Towns.sleep`), asleep or not: whoever comes through its door is put down among them, and is told
    * of them with everything else in the room as they arrive, not a look of the mobs' clock later. */
  val room: Boolean = Townsfolk.isInside(region.name)
  /** Its people were put among those the ticks walk ahead of the look that wakes it, someone having arrived in
    * it (Towns.stirTownsNear, any thread): the look wakes it, or with nobody near after all rests them again. */
  @volatile var stirredEarly = false
  // This look's: is anyone near enough to be told of its people, and who of the wanted is in its reach
  var someoneNear = false
  val prey = new java.util.ArrayList[Player]()

  // As far from its middle as its people go after anyone and stand themselves, and as far as
  // someone can be and it still be awake
  private val reach = region.radius + Townsfolk.LeashCells
  val reachSq: Long = reach.toLong * reach
  private val wake = region.radius + Townsfolk.WakePastEdgeCells
  val wakeSq: Long = wake.toLong * wake

  /** How far (squared) a point is from the town's middle. */
  def fromMiddleSq(x: Int, y: Int): Long = {
    val dx = (x - region.x).toLong
    val dy = (y - region.y).toLong
    dx * dx + dy * dy
  }
}

/**
 * The towns of a world that doesn't end, their people, and the peace they keep (the MMO's zones:
 * design/mmo.md, *Townsfolk*). A town is one of the map's regions (a zone has one, in its middle),
 * and its people are players of the match that nobody plays, as a mob is: each a `Player` in the
 * registry with a townsperson's id (Townsfolk.is, which is a mob's too) wearing a roster character's
 * look, so they are told to whoever is in sight of them and drawn as that character. What is their
 * own is here:
 *
 *  - **They live in the town.** `settleTowns` stands Townsfolk.ToATown of them on open ground spread
 *    over the region as the world begins, the same cells and the same looks every time, and each
 *    strolls about its own home (within Townsfolk.StrollCells of it), walking a way round whatever
 *    is between (`TownWays`).
 *  - **A town sleeps while nobody is near**, as a mob's camp does: its people home, whole, and
 *    nothing worked out or said about them.
 *  - **Whoever breaks its peace is wanted** (`blowLanded`, told of every blow that lands in the
 *    match): a player whose blow does damage to another player (or to someone else's traveller:
 *    Escorts) while either stands in the town, for
 *    Townsfolk.WantedMs from the last such blow. Striking whoever is wanted breaks nothing, so the
 *    one struck first may strike back, and so may anyone coming to help. Told to everyone in sight
 *    as a flag on the player (PlayerSync.playerFlags2: Townsfolk.WantedFlag), until they die, the
 *    time runs out, or they leave the world.
 *  - **Every one of its people goes after whoever is wanted** and within the town's reach (its
 *    bounds and Townsfolk.LeashCells more), the nearest of them: at Townsfolk.RushPace times its
 *    character's pace, by the way round what is between, striking with its look's primary every
 *    Townsfolk.AttackEveryMs once it is as near as it stands off and nothing solid is between,
 *    aimed where they will be when it lands.
 *  - **They are on everyone's side but the wanted's** (GameInstance.isTeammate): no blow of theirs
 *    lands on anyone else, and nobody else's lands on them. So nobody starts a fight with them, a
 *    crowd round whoever they are after takes none of their blows, and whoever is wanted may fight
 *    back, which keeps them wanted.
 *  - **Killed, one is back at its home Townsfolk.RespawnMs later** (Lives.respawn, which asks
 *    `folkHome`). Nothing is scored for killing one and it drops nothing (Lives.mobKilled).
 *
 * All of it runs on the mobs' clock (Mobs.tickMobs calls `tickTowns`): a step as it falls due, and
 * a look round every Mobs.ThinkMs. The list of the wanted alone is anyone's to read and write: a blow
 * lands on the projectile tick's thread, or a connection's (a trap walked onto).
 */
trait Towns { this: GameInstance =>
  /**
   * Do this world's towns have people? A world that doesn't end has, unless it is told otherwise
   * before it begins: the world bench, whose players fight at the hub and would have the town's
   * people kill them all, which is not what it measures; and a server told `GRIDGAME_TOWNSFOLK=off`,
   * for the load driver's clients, who fight there too (ops/kubernetes/CLAUDE.md).
   */
  @volatile var townsfolk: Boolean = Towns.OnByDefault

  @volatile private var towns: Array[TownState] = Towns.NoTowns
  // Each townsperson by its id, made once as the world begins and only read after
  @volatile private var folkById: Map[UUID, Townsperson] = Map.empty
  // Who is wanted, and until when
  private val wanted = new ConcurrentHashMap[UUID, java.lang.Long]()
  /** What a stroll and its pauses are drawn from: a test's own, for a world played the same twice. */
  private[server] var townRandom = new java.util.Random()
  // How many cells the ways looked for since the last look round settled: no more than Towns.LookBudget
  private var searchedThisLook = 0

  /** Does this world have a town with people in it? */
  def hasTowns: Boolean = towns.length > 0

  /** The world's towns with their people, as they stand (the tests', and the status line's). */
  private[server] def townStates: Array[TownState] = towns

  /** How many of the match's registry are a town's people. */
  private[game] def folkCount: Int = folkById.size

  /** The townsperson `id` of this world's, or null for anyone who is none (Hires: whoever is hired). */
  private[game] def townspersonOf(id: UUID): Townsperson = folkById.getOrElse(id, null)

  /** The townsperson `t` has been hired (Hires): another of the town takes their place at their home, at the
    * next look. Whoever hired them has them walking with them already. */
  private[game] def hiredAway(t: Townsperson): Unit = t.hiredAway = true

  /** Where the townsperson `id` lives, or null for anyone who is none of this world's. */
  private[server] def folkHome(id: UUID): Position = {
    val t = folkById.getOrElse(id, null)
    if (t == null) null else new Position(t.homeX, t.homeY)
  }

  // ── The peace ──────────────────────────────────────────────────────────

  /** Is `id` wanted by a town of this world now? Allocates nothing: asked of every blow that might
    * land on one of a town's people, or be one of theirs (GameInstance.isTeammate). */
  def isWanted(id: UUID): Boolean = isWanted(id, GameClock.now())

  private def isWanted(id: UUID, now: Long): Boolean = {
    if (wanted.isEmpty) return false
    val until = wanted.get(id)
    until != null && now < until.longValue()
  }

  /** How long `id` is wanted for yet, in ms: 0 for someone who isn't. */
  private[server] def wantedMsLeft(id: UUID): Long = {
    val until = wanted.get(id)
    if (until == null) 0L else Math.max(0L, until.longValue() - GameClock.now())
  }

  /**
   * A blow of `blower`'s has landed on `victim` for `damage` (ClientRegistry.struck: every place a blow
   * lands says so, on whatever thread it landed; and every bite of a burn or a poison, Vitals). Whoever does damage to another player while
   * either of them stands in a town has broken its peace, and is wanted; unless the one struck is
   * wanted already, whom anyone may strike. A traveller walking with someone is another player in this
   * (Escorts: anyone but their own player may strike them), and so is a hireling, who is wanted when their
   * hirer is (Hires); **a hireling's blow is their hirer's**: a fight they keep up in a town is their hirer's
   * breaking its peace. A blow on one of a town's people, which only someone wanted can land, keeps them
   * wanted. A mob's blow, one of a town's own people's, a blow on a mob and a shot left behind by someone who
   * has gone are no town's business.
   */
  private[game] def blowLanded(blower: UUID, victim: Player, damage: Int): Unit = {
    val ts = towns
    if (ts.length == 0 || damage <= 0 || blower == null || victim == null) return
    val by = if (Hireling.is(blower)) hireOwnerOf(blower) else blower
    if (by == null || Mob.is(by)) return
    val struck = victim.getId
    if (by.equals(struck)) return
    val folk = Townsfolk.is(struck)
    // (A traveller walking with someone, and a hireling, is struck as a player is: Escorts, Hires)
    if (!folk && Mob.is(struck) && !Escort.is(struck) && !Hireling.is(struck)) return
    val striker = registry.get(by)
    if (striker == null || striker.isDead) return
    val now = GameClock.now()
    if (folk) {
      val t = folkById.getOrElse(struck, null)
      if (t != null) outlaw(striker, townOf(ts, t), now)
      return
    }
    // (A hireling is wanted as their hirer is: whoever turns on a wanted player's hireling breaks nothing)
    val whose = if (Hireling.is(struck)) hireOwnerOf(struck) else struck
    if (whose != null && isWanted(whose, now)) return
    // (Where the blow came from: the hireling's cell, for a hireling's)
    val from = if (blower eq by) striker else registry.get(blower)
    val a = if (from != null) from.getPosition else striker.getPosition
    val b = victim.getPosition
    var i = 0
    while (i < ts.length) {
      val region = ts(i).region
      if (region.contains(a.getX, a.getY) || region.contains(b.getX, b.getY)) { outlaw(striker, ts(i), now); return }
      i += 1
    }
  }

  private def townOf(ts: Array[TownState], t: Townsperson): TownState = {
    var i = 0
    while (i < ts.length) {
      if (ts(i).folk.contains(t)) return ts(i)
      i += 1
    }
    ts(0)
  }

  /** `p` has broken `town`'s peace: wanted from now for Townsfolk.WantedMs, and, if they weren't
    * already, everyone in sight told so and they themselves (the flag on their state). */
  private def outlaw(p: Player, town: TownState, now: Long): Unit = {
    val was = wanted.put(p.getId, java.lang.Long.valueOf(now + Townsfolk.WantedMs))
    if (was == null || was.longValue() <= now) {
      journal.note(p, s"broke the peace of ${town.region.name}: wanted")
      tellWanted(p)
    }
  }

  /** `id` has died, which is what they were wanted for: no longer. Nothing is said: the death, and
    * the life after it, tell everyone how they are. */
  private[game] def pardon(id: UUID): Unit = if (!wanted.isEmpty) wanted.remove(id)

  /** `id` has left the match: nothing is kept about them. */
  private[server] def forgetWantedOf(id: UUID): Unit = if (!wanted.isEmpty) wanted.remove(id)

  /** Whether they are wanted has changed: everyone in sight is told how they are now, and they
    * themselves by TCP, which a datagram lost would leave them not knowing. */
  private def tellWanted(p: Player): Unit = {
    broadcastToInstance(stateUpdate(p))
    if (p.getTcpChannel != null) sendStateToPlayer(p)
  }

  /** Whoever's time has run out is wanted no longer, and everyone in sight is told. On the mobs' clock. */
  private def forgive(now: Long): Unit = {
    if (wanted.isEmpty) return
    val it = wanted.entrySet().iterator()
    while (it.hasNext) {
      val e = it.next()
      if (e.getValue.longValue() <= now && wanted.remove(e.getKey, e.getValue)) {
        val p = registry.get(e.getKey)
        if (p != null) {
          journal.note(p, "no longer wanted")
          tellWanted(p)
        }
      }
    }
  }

  // ── Settling ───────────────────────────────────────────────────────────

  /**
   * Stand each town's people at their homes, as the world begins: Townsfolk.ToATown of them (fewer
   * in a town with little open ground: one to every Towns.CellsEach of it) on open ground spread
   * over the region, each wearing one of the looks its town has (Townsfolk.looksIn). The cells and
   * the looks are picked by where the town is on the map, so they are the same every time the zone
   * is opened, on every server.
   */
  private[server] def settleTowns(): Unit = {
    // (An adventure's hall has a region, its name, and no people: Waves)
    if (!townsfolk || world == null || world.regions.isEmpty || world.isAdventure) return
    val made = Array.newBuilder[TownState]
    var states = Map.empty[UUID, Townsperson]
    var n = 0
    world.regions.foreach { region =>
      val looks = Townsfolk.looksIn(region.name).map(CharacterDef.get(_))
      val homes = homesIn(region)
      val folk = homes.zipWithIndex.map { case (home, i) =>
        val kind = looks(i % looks.length)
        val id = Townsfolk.id(n)
        n += 1
        val health = Townsfolk.healthOf(id, kind)
        val p = new Player(id, Townsfolk.Name, home, Player.generateColorFromUUID(id), health, health)
        p.setCharacterId(kind.id.id)
        registry.add(p)
        // (A town begins asleep: its people out of what the ticks walk until someone comes near, `wake`. Not a
        // room's: TownState.room)
        if (!Townsfolk.isInside(region.name)) registry.sleeps(p)
        val t = new Townsperson(p, kind, home.getX, home.getY)
        states += id -> t
        t
      }
      if (folk.nonEmpty) made += new TownState(region, folk, waysOf(region))
    }
    folkById = states
    towns = made.result()
    if (n > 0) journal.note(s"$n townsfolk in ${towns.length} town${if (towns.length == 1) "" else "s"}")
  }

  /** The search of a town's ground its people find their ways by: over the town's bounds and as far
    * past them as they go, a cell being one of theirs to stand on (`mayStand`). */
  private def waysOf(region: Region): TownWays = {
    val out = region.radius + Townsfolk.LeashCells + 1
    val x0 = Math.max(0, region.x - out)
    val y0 = Math.max(0, region.y - out)
    val x1 = Math.min(world.width - 1, region.x + out)
    val y1 = Math.min(world.height - 1, region.y + out)
    new TownWays(x0, y0, x1 - x0 + 1, y1 - y0 + 1)
  }

  /** The cells a town's people live on: open ground of the region with open ground all round it, on
    * no gate's pad and nobody of the map's standing there, as many as the town has people, spread
    * over it (each as far from every other as there is room for). */
  private def homesIn(region: Region): Array[Position] = {
    val open = Array.newBuilder[Position]
    // A building's inside is a room whose walls are its region's edge: its people live anywhere on its floor
    val inside = Townsfolk.isInside(region.name)
    val r = if (inside) region.radius else Math.max(1, region.radius - Towns.HomesInsideCells)
    var y = region.y - r
    while (y <= region.y + r) {
      var x = region.x - r
      while (x <= region.x + r) {
        val dx = x - region.x
        val dy = y - region.y
        if (dx * dx + dy * dy <= r * r && roomAt(x, y) && world.npcNear(x, y, Towns.ClearOfNpcCells) == null) open += new Position(x, y)
        x += 1
      }
      y += 1
    }
    val cells = open.result()
    val count = Math.min(Townsfolk.peopleIn(region.name), cells.length / (if (inside) Towns.CellsEachInside else Towns.CellsEach))
    if (count <= 0) return Array.empty
    // The town's own order: a shuffle seeded by where it is
    val rnd = new java.util.Random(region.x * 73856093L ^ region.y * 19349663L ^ 0x7046L)
    var i = cells.length - 1
    while (i > 0) {
      val j = rnd.nextInt(i + 1)
      val t = cells(i); cells(i) = cells(j); cells(j) = t
      i -= 1
    }
    // As far apart as that many fit, in that order; nearer if they don't
    var apart = Math.sqrt(cells.length.toDouble / count)
    var taken = Vector.empty[Position]
    while (taken.length < count && apart >= 1.0) {
      taken = Vector.empty
      val apartSq = apart * apart
      var k = 0
      while (k < cells.length && taken.length < count) {
        val c = cells(k)
        if (taken.forall { t => val dx = t.getX - c.getX; val dy = t.getY - c.getY; dx * dx + dy * dy >= apartSq }) taken :+= c
        k += 1
      }
      apart *= 0.85
    }
    taken.toArray
  }

  private def roomAt(x: Int, y: Int): Boolean = {
    if (!world.isWalkable(x, y) || world.gateAt(x, y) != null) return false
    var d = 0
    while (d < 8) {
      if (!world.isWalkable(x + Mobs.StepX(d), y + Mobs.StepY(d))) return false
      d += 1
    }
    true
  }

  private[game] def forgetTowns(): Unit = {
    towns = Towns.NoTowns
    folkById = Map.empty
    wanted.clear()
  }

  // ── The clock ──────────────────────────────────────────────────────────

  /** One pass on the mobs' clock (Mobs.tickMobs): a look round if one is due, then every step that
    * has fallen due. */
  private[game] def tickTowns(now: Long, look: Boolean): Unit = {
    if (look) forgive(now)
    val ts = towns
    if (ts.length == 0) return
    if (look) lookRound(ts, now)
    var i = 0
    while (i < ts.length) {
      val town = ts(i)
      if (town.awake) {
        var k = 0
        while (k < town.folk.length) { takeDueSteps(town, town.folk(k), now); k += 1 }
      }
      i += 1
    }
  }

  // ── Looking round: who is near, who each is after, a blow, the dead back ──

  private def lookRound(ts: Array[TownState], now: Long): Unit = {
    searchedThisLook = 0
    var i = 0
    while (i < ts.length) { ts(i).someoneNear = false; ts(i).prey.clear(); i += 1 }
    val anyWanted = !wanted.isEmpty
    // (Those awake: whoever is asleep is a mob or one of a town's people, and wakes nobody)
    val it = registry.getAwake.iterator()
    while (it.hasNext) {
      val p = it.next()
      if (!Mob.is(p.getId)) {
        val pos = p.getPosition
        i = 0
        while (i < ts.length) {
          val town = ts(i)
          val d2 = town.fromMiddleSq(pos.getX, pos.getY)
          if (d2 <= town.wakeSq) {
            town.someoneNear = true
            if (anyWanted && d2 <= town.reachSq && isWanted(p.getId, now) && worthChasing(p)) town.prey.add(p)
          }
          i += 1
        }
      }
    }
    i = 0
    while (i < ts.length) {
      val town = ts(i)
      if (!town.someoneNear) {
        if (town.awake) sleep(town, now)
        else if (town.stirredEarly) {
          town.stirredEarly = false
          if (!town.room) { var k = 0; while (k < town.folk.length) { registry.sleeps(town.folk(k).player); k += 1 } }
        }
      } else {
        if (!town.awake) wake(town, now)
        town.stirredEarly = false
        var k = 0
        while (k < town.folk.length) { thinkOf(town, town.folk(k), now); k += 1 }
      }
      i += 1
    }
  }

  /** Someone has arrived at (x, y) (Mobs.stirNear): the people of a town asleep that the arrival is within
    * the waking of are among those the ticks walk at once, for the world's next pass to tell the arrival of.
    * Any thread: the town itself is woken by its next look, or its people rested again by it. */
  private[game] def stirTownsNear(x: Int, y: Int): Unit = {
    val ts = towns
    var i = 0
    while (i < ts.length) {
      val town = ts(i)
      if (!town.awake && town.fromMiddleSq(x, y) <= town.wakeSq) {
        town.stirredEarly = true
        var k = 0
        while (k < town.folk.length) { registry.wakes(town.folk(k).player); k += 1 }
      }
      i += 1
    }
  }

  /** Someone a town's people go after: alive, not on their way out through a gate, and not an
    * arrival still safe (nothing strikes them, so nothing comes at them either). */
  private def worthChasing(p: Player): Boolean = !p.isDead && !p.isCrossing && !p.isSafe

  /** Nobody is near: every living one of the town's people home and whole, and nothing more done
    * about it (one killed since the last look is counted dead from now, to be back in its time). */
  private def sleep(town: TownState, now: Long): Unit = {
    town.awake = false
    var k = 0
    while (k < town.folk.length) {
      val t = town.folk(k)
      val p = t.player
      t.target = null
      t.strollX = Towns.Nowhere
      t.clearRoute()
      if (!p.isDead) {
        val pos = p.getPosition
        val away = pos.getX != t.homeX || pos.getY != t.homeY
        val hurt = p.getHealth < p.getMaxHealth
        if (away) placeByServer(p, new Position(t.homeX, t.homeY))
        if (hurt) p.synchronized { if (!p.isDead) p.setHealth(p.getMaxHealth) }
        // Nobody should be in sight to hear it; said all the same, for whoever is after all
        if (away || hurt) broadcastToInstance(stateUpdate(p))
      } else if (t.diedAt == 0L) t.diedAt = now
      // ...and out of what the ticks walk (ClientRegistry.sleeps): home and whole (or dead), with nobody
      // within the town's waking, which is past anyone's sight of it and anyone's reach. (A room's people
      // stay among it: whoever comes in by its door arrives beside them, and they are a dozen)
      if (!town.room) registry.sleeps(p)
      k += 1
    }
  }

  private def wake(town: TownState, now: Long): Unit = {
    town.awake = true
    var k = 0
    while (k < town.folk.length) {
      val t = town.folk(k)
      registry.wakes(t.player)
      t.lastStep = now
      t.strollAt = now + townRandom.nextInt(Townsfolk.StrollPauseMs)
      k += 1
    }
  }

  private def thinkOf(town: TownState, t: Townsperson, now: Long): Unit = {
    val p = t.player
    // Hired away (Hires): another of the town takes its place, standing at its home, whole
    if (t.hiredAway) {
      t.hiredAway = false
      if (!p.isDead) {
        t.target = null
        t.strollX = Towns.Nowhere
        t.clearRoute()
        t.lastStep = now
        t.strollAt = now + townRandom.nextInt(Townsfolk.StrollPauseMs)
        p.synchronized { if (!p.isDead) p.setHealth(p.getMaxHealth) }
        placeByServer(p, new Position(t.homeX, t.homeY))
        broadcastToInstance(stateUpdate(p))
        return
      }
    }
    if (p.isDead) {
      if (t.diedAt == 0L) {
        t.diedAt = now
        t.target = null
        t.strollX = Towns.Nowhere
        t.clearRoute()
      } else if (now - t.diedAt >= Townsfolk.RespawnMs) {
        respawn(p.getId)
        t.diedAt = 0L
        t.lastStep = now
        t.strollAt = now + townRandom.nextInt(Townsfolk.StrollPauseMs)
      }
      return
    }
    t.diedAt = 0L

    // Who it is after: the nearest of the wanted in the town's reach. One much nearer than whoever
    // it is after takes their place
    val pos = p.getPosition
    val had = t.target
    if (had != null && !town.prey.contains(had)) t.target = null
    val near = nearest(town.prey, pos)
    if (near != null && (near ne t.target) &&
        (t.target == null || distSq(pos, near.getPosition) < Mobs.SwitchShare * distSq(pos, t.target.getPosition))) {
      if (t.target == null) {
        // Its first blow no sooner than a moment after it turns on someone: seen coming
        t.struckAt = Math.max(t.struckAt, now - Townsfolk.AttackEveryMs + Mobs.FirstBlowMs)
      }
      t.target = near
      val at = near.getPosition
      t.targetSeenX = at.getX
      t.targetSeenY = at.getY
      t.strollX = Towns.Nowhere
      t.clearRoute()
    }
    if (t.target != null) {
      strike(t, now)
      val at = t.target.getPosition
      t.targetSeenX = at.getX
      t.targetSeenY = at.getY
    } else {
      if (had != null) {
        // Nobody to go after any more: back to its own streets, after a moment standing
        t.clearRoute()
        t.strollAt = now + Towns.StandDownMs + townRandom.nextInt(Towns.StandDownMs)
      }
      mend(t, now)
    }
  }

  private def distSq(a: Position, b: Position): Float = {
    val dx = (a.getX - b.getX).toFloat
    val dy = (a.getY - b.getY).toFloat
    dx * dx + dy * dy
  }

  private def nearest(prey: java.util.ArrayList[Player], from: Position): Player = {
    var best: Player = null
    var bestSq = Float.MaxValue
    var i = 0
    while (i < prey.size()) {
      val p = prey.get(i)
      val d = distSq(from, p.getPosition)
      if (d < bestSq) { bestSq = d; best = p }
      i += 1
    }
    best
  }

  /** With nobody to go after, one mends: a twentieth of its health every half second, as a mob does. */
  private def mend(t: Townsperson, now: Long): Unit = {
    val p = t.player
    if (p.getHealth >= p.getMaxHealth) { t.mendedAt = now; return }
    if (now - t.mendedAt < Mobs.MendEveryMs) return
    t.mendedAt = now
    val by = Math.max(1, Math.round(p.getMaxHealth * Mobs.MendShare))
    val mended = p.synchronized {
      if (p.isDead) false else { p.setHealth(Math.min(p.getMaxHealth, p.getHealth + by)); true }
    }
    if (mended) broadcastToInstance(stateUpdate(p))
  }

  /**
   * Its blow at whoever it is after, if they are in reach of it, nothing solid is between them, its
   * wait since the last is over, and nothing holds it. Aimed where they will be when it lands, by
   * the way they went since the last look: at a run they are several cells from where they were by
   * the time a shot from across the street arrives.
   */
  private def strike(t: Townsperson, now: Long): Unit = {
    val p = t.player
    if (now - t.struckAt < Townsfolk.AttackEveryMs) return
    if (p.isFrozen || p.isStunned || p.isAirborne) return
    val from = p.getPosition
    val to = t.target.getPosition
    val dx = (to.getX - from.getX).toFloat
    val dy = (to.getY - from.getY).toFloat
    val dist = Math.sqrt(dx * dx + dy * dy).toFloat
    if (dist > t.reach || !clearShot(from.getX, from.getY, to.getX, to.getY, t.blow)) return
    t.struckAt = now
    // Where they will be: the cells they went since the last look, over as many looks as the blow flies
    var ax = dx
    var ay = dy
    val perTick = t.blow.effectiveSpeed(0)
    if (perTick > 0f && dist > 2f) {
      val looks = (dist / perTick) * com.gridgame.common.Constants.PROJECTILE_SPEED_MS / Mobs.ThinkMs.toFloat
      val lead = Math.min(looks, Towns.LeadLooks)
      ax += (to.getX - t.targetSeenX) * lead
      ay += (to.getY - t.targetSeenY) * lead
    }
    val aim = Math.sqrt(ax * ax + ay * ay).toFloat
    // Standing on them (thrown there): any way at all
    val (ndx, ndy) = if (aim < 0.01f) (1f, 0f) else (ax / aim, ay / aim)
    if (aim >= 0.01f) p.setDirection(Direction.fromMovement(Math.round(ndx), Math.round(ndy)))
    val projectile = projectileManager.spawnProjectile(p.getId, from.getX, from.getY, ndx, ndy, p.getColorRGB, 0,
      t.kind.primaryProjectileType)
    if (projectile != null) broadcastProjectileSpawn(projectile)
  }

  /** Would this blow fly from one cell to the other with nothing in its way that stops a shot? Walked
    * in the half-cell steps a projectile flies in, as the mobs and the bots judge theirs. */
  private def clearShot(fromX: Int, fromY: Int, toX: Int, toY: Int, blow: ProjectileDef): Boolean = {
    if (blow.passesThroughWalls) return true
    val dx = (toX - fromX).toDouble
    val dy = (toY - fromY).toDouble
    val steps = Math.ceil(Math.sqrt(dx * dx + dy * dy) * 2).toInt
    var i = 1
    while (i < steps) {
      val s = i.toDouble / steps
      if (world.stopsProjectile(Math.floor(fromX + dx * s + 0.5).toInt, Math.floor(fromY + dy * s + 0.5).toInt)) return false
      i += 1
    }
    true
  }

  // ── Walking ────────────────────────────────────────────────────────────

  /** How long one waits between two steps: Townsfolk.RushPace times as often as its character walks
    * (Movement: a slow lengthens it as it does a player's) when it is after someone, and a stroll's
    * step otherwise, or its own pace if that is slower (slowed). */
  private[server] def folkStepMs(t: Townsperson): Long = {
    val p = t.player
    val pace = Movement.stepIntervalMs(t.kind.moveSpeed, charging = false, chargeLevel = 0, phased = p.isPhased,
      speedBoost = p.hasSpeedBoost, slowed = p.isSlowed, slowMultiplier = p.getSlowMultiplier)
    if (t.target != null) Math.max(1L, Math.round(pace / Townsfolk.RushPace))
    else Math.max(pace.toLong, Townsfolk.StrollStepMs)
  }

  /** The steps of one's that have fallen due by `now`, counted from when the last fell due, as a
    * mob's are: two at once at the most. Held (frozen, rooted, stunned, in the air) or dead, it takes
    * none and saves none up. A step straight across the screen takes two intervals, as anyone's does
    * (Movement.intervalsFor): every step at one, one rushing at a wanted player across the screen ran at
    * twice its rush, a player's pace and more than twice again. */
  private def takeDueSteps(town: TownState, t: Townsperson, now: Long): Unit = {
    val p = t.player
    if (p.isDead || p.isFrozen || p.isRooted || p.isStunned || p.isAirborne) { t.lastStep = now; return }
    val every = folkStepMs(t)
    var due = t.lastStep
    var steps = 0
    while (steps < 2 && now - due >= every) {
      t.stepIntervals = 1
      step(town, t, now)
      due = Movement.nextStepFrom(due + every * t.stepIntervals, now, Mobs.ThinkMs)
      steps += 1
    }
    t.lastStep = due
  }

  /** One step: at whoever it is after, until it is as near as it strikes from with nothing solid
    * between; or along its stroll. */
  private def step(town: TownState, t: Townsperson, now: Long): Unit = {
    val pos = t.player.getPosition
    val x = pos.getX
    val y = pos.getY
    if (t.target != null) {
      val tp = t.target.getPosition
      val dx = (tp.getX - x).toFloat
      val dy = (tp.getY - y).toFloat
      val near = dx * dx + dy * dy <= t.standOff * t.standOff
      if (!(near && clearShot(x, y, tp.getX, tp.getY, t.blow))) walkToward(town, t, tp.getX, tp.getY, now)
    } else if (t.strollX == Towns.Nowhere) {
      if (now >= t.strollAt) pickStroll(town, t)
    } else if ((x == t.strollX && y == t.strollY) || !walkToward(town, t, t.strollX, t.strollY, now)) {
      // There, or something in the way: a pause, and somewhere else next time
      t.strollX = Towns.Nowhere
      t.clearRoute()
      t.strollAt = now + Townsfolk.StrollPauseMs / 6 + townRandom.nextInt(Townsfolk.StrollPauseMs)
    }
  }

  /** Somewhere to stroll to: open ground of the town within Townsfolk.StrollCells of its home, a
    * few tries. So each keeps to its own streets, and a town's people stay spread over it. */
  private def pickStroll(town: TownState, t: Townsperson): Unit = {
    var tries = 0
    while (tries < 6) {
      val x = t.homeX + townRandom.nextInt(2 * Townsfolk.StrollCells + 1) - Townsfolk.StrollCells
      val y = t.homeY + townRandom.nextInt(2 * Townsfolk.StrollCells + 1) - Townsfolk.StrollCells
      if (town.region.contains(x, y) && world.isWalkable(x, y) && world.gateAt(x, y) == null) {
        t.strollX = x
        t.strollY = y
        return
      }
      tries += 1
    }
  }

  /**
   * A step toward (gx, gy): straight at it while the straight way is open, else along a way round
   * what is in it (`TownWays`), kept until the goal has moved too far from where it led (further
   * the further off it is: someone a street away who takes a step is still down that street), the
   * walker is moved off it, or something new stands in it. Returns whether it stepped.
   */
  private def walkToward(town: TownState, t: Townsperson, gx: Int, gy: Int, now: Long): Boolean = {
    val pos = t.player.getPosition
    val x = pos.getX
    val y = pos.getY
    if (x == gx && y == gy) return false
    if (straightOpen(x, y, gx, gy)) {
      t.clearRoute()
      if (stepStraight(town, t, pos, gx - x, gy - y)) return true
      // One of the town's own in the way: round them, below
    }
    val drift = Math.max(Towns.GoalDrift, (Math.abs(gx - x) + Math.abs(gy - y)) / 4)
    val onRoute = t.routeNext < t.routeLength && t.routeFromX == x && t.routeFromY == y &&
      Math.abs(t.routeGoalX - gx) <= drift && Math.abs(t.routeGoalY - gy) <= drift
    if (!onRoute) {
      if (now - t.noWayAt < Towns.NoWayMs || now - t.searchedAt < Towns.SearchEveryMs || searchedThisLook >= Towns.LookBudget) return false
      t.searchedAt = now
      if (!findWay(town, t, x, y, gx, gy)) { t.noWayAt = now; return false }
    }
    val next = t.route(t.routeNext)
    val nx = next & 0xFFFF
    val ny = next >>> 16
    if (tryStep(town, t, pos, nx - x, ny - y)) {
      t.routeNext += 1
      t.routeFromX = nx
      t.routeFromY = ny
      true
    } else {
      // Something new in the way: found again at the next step
      t.clearRoute()
      false
    }
  }

  /** Is the straight way from (x, y) toward (gx, gy) open, for Mobs.StraightCells of it or as far as
    * the goal: every cell of it one to stand on, no wall's corner cut, the diagonal steps first as
    * `stepStraight` takes them? */
  private def straightOpen(x: Int, y: Int, gx: Int, gy: Int): Boolean = {
    var cx = x
    var cy = y
    var n = 0
    while ((cx != gx || cy != gy) && n < Mobs.StraightCells) {
      val sx = Integer.signum(gx - cx)
      val sy = Integer.signum(gy - cy)
      if (!world.canStep(cx, cy, sx, sy)) return false
      cx += sx
      cy += sy
      n += 1
    }
    true
  }

  /** Straight at (dx, dy) away: the diagonal, else the longer axis, else the shorter. */
  private def stepStraight(town: TownState, t: Townsperson, pos: Position, dx: Int, dy: Int): Boolean = {
    val sx = Integer.signum(dx)
    val sy = Integer.signum(dy)
    if (sx != 0 && sy != 0 && tryStep(town, t, pos, sx, sy)) return true
    if (Math.abs(dx) >= Math.abs(dy)) (sx != 0 && tryStep(town, t, pos, sx, 0)) || (sy != 0 && tryStep(town, t, pos, 0, sy))
    else (sy != 0 && tryStep(town, t, pos, 0, sy)) || (sx != 0 && tryStep(town, t, pos, sx, 0))
  }

  /** May one of this town's people stand on (x, y): no further from the town's middle than they go
    * (its bounds and Townsfolk.LeashCells more), and on no gate's pad (they never leave their zone)? */
  private def mayStand(town: TownState, x: Int, y: Int): Boolean =
    town.fromMiddleSq(x, y) <= town.reachSq && world.gateAt(x, y) == null

  /** Does another living one of the town's people stand on (x, y)? */
  private def taken(town: TownState, t: Townsperson, x: Int, y: Int): Boolean = {
    var k = 0
    while (k < town.folk.length) {
      val other = town.folk(k)
      if ((other ne t) && !other.player.isDead) {
        val op = other.player.getPosition
        if (op.getX == x && op.getY == y) return true
      }
      k += 1
    }
    false
  }

  /** The step (dx, dy) from `pos`, if it may be taken, nobody of the town stands there, it is not
    * onto whoever it is after, and the walker is still where it was found (a push or a pull from the
    * projectile tick's thread moves it under its own lock: PlayerSync). */
  private def tryStep(town: TownState, t: Townsperson, pos: Position, dx: Int, dy: Int): Boolean = {
    val nx = pos.getX + dx
    val ny = pos.getY + dy
    if (!world.canStep(pos.getX, pos.getY, dx, dy) || !mayStand(town, nx, ny) || taken(town, t, nx, ny)) return false
    if (t.target != null) {
      val tp = t.target.getPosition
      if (tp.getX == nx && tp.getY == ny) return false
    }
    val p = t.player
    val stepped = p.synchronized {
      if ((p.getPosition ne pos) || p.isDead) false
      else {
        p.setPosition(new Position(nx, ny))
        p.setDirection(Direction.fromMovement(dx, dy))
        true
      }
    }
    if (stepped) {
      t.stepIntervals = Movement.intervalsFor(dx, dy)
      broadcastToInstance(stateUpdate(p))
    }
    stepped
  }

  /** The way from (x, y) to (gx, gy) round whatever is between, over the town's ground (`TownWays`):
    * to the goal, or to the cell nearest it the search reached. Kept as the walker's route. False if
    * there is nowhere nearer the goal to go than where it stands. */
  private def findWay(town: TownState, t: Townsperson, x: Int, y: Int, gx: Int, gy: Int): Boolean = {
    val ways = town.ways
    val most = if (t.target != null) Towns.ChaseSearchCells else Towns.StrollSearchCells
    val length = ways.find(x, y, gx, gy, most, t.route, new TownWays.Ground {
      def open(fromX: Int, fromY: Int, dx: Int, dy: Int): Boolean = {
        val nx = fromX + dx
        val ny = fromY + dy
        // Round whoever of the town stands beside it; further off they will have moved by then
        world.canStep(fromX, fromY, dx, dy) && mayStand(town, nx, ny) &&
          !(Math.abs(nx - x) <= 2 && Math.abs(ny - y) <= 2 && taken(town, t, nx, ny))
      }
    })
    searchedThisLook += ways.searched
    if (length == 0) { t.clearRoute(); return false }
    t.routeLength = length
    t.routeNext = 0
    t.routeGoalX = gx
    t.routeGoalY = gy
    t.routeFromX = x
    t.routeFromY = y
    true
  }
}

object Towns {
  /** Whether a world's towns have people unless it is told otherwise: yes, but on a server told
    * `GRIDGAME_TOWNSFOLK=off`. */
  private[server] val OnByDefault: Boolean = !"off".equalsIgnoreCase(System.getenv("GRIDGAME_TOWNSFOLK"))
  /** A town has one of its people to every this many cells of its open ground, up to Townsfolk.ToATown. */
  private[server] val CellsEach: Int = 400

  /** ...and a building's inside one to every this many cells of its floor with open floor all round it, up
    * to Townsfolk.InABuilding: a room is a thousand cells or so, and its people are its peace. */
  private[server] val CellsEachInside: Int = 12
  /** Nobody lives within this of the town's edge, or of where one of the map's people stands. */
  private[server] val HomesInsideCells: Int = 6
  private[server] val ClearOfNpcCells: Double = 3.0
  /** How much of a way is kept: a town is some two hundred cells across. */
  private[server] val RouteCells: Int = 512
  /** A route is kept while its goal has moved no further than this (and a quarter of how far off it is). */
  private[server] val GoalDrift: Int = 2
  /** After a search that found nowhere to go, how long before another; and how long between any two of one walker's. */
  private[server] val NoWayMs: Long = 1000L
  private[server] val SearchEveryMs: Long = 150L
  /** How many cells a search for a way looks at, at the most: after someone, and on a stroll. */
  private[server] val ChaseSearchCells: Int = 10000
  private[server] val StrollSearchCells: Int = 3000
  /** How many cells all the town's searches look at between two looks round, at the most: a chase
    * through streets nothing is found a way through stops costing more than this. */
  private[server] val LookBudget: Int = 20000
  /** With nobody left to go after, how long one stands before it walks home (and as long again, at the most). */
  private[server] val StandDownMs: Int = 1500
  /** A blow is aimed no further ahead of whoever it is at than they go in this many looks. */
  private[server] val LeadLooks: Float = 6f

  private[game] val Nowhere: Int = Int.MinValue
  private[game] val NoTowns: Array[TownState] = Array.empty
}

/**
 * The ways a town's people find round its buildings: A* over a box of the map (the town's bounds and
 * as far past them as its people go), a step to any of the eight cells round one, straight ones
 * costing 10 and diagonal ones 14, toward the goal by the fewest such steps there could be. Its
 * scratch is the box's size and is the mobs' clock's alone; a cell belongs to a search while it
 * carries that search's number, so nothing is cleared between two. The box can be moved between two
 * searches (`moveTo`), which is how the travellers walking with someone find their ways (Escorts), and
 * the world's own bots theirs over a short way and in a fight (server.bots WorldBots): one box the size
 * of a search, put round whoever is searching.
 */
private[server] final class TownWays(private var x0: Int, private var y0: Int, w: Int, h: Int) {
  /** The box's corner from the next search on. */
  def moveTo(x: Int, y: Int): Unit = { x0 = x; y0 = y }

  private val seenIn = new Array[Int](w * h)
  private val doneIn = new Array[Int](w * h)
  private val cost = new Array[Int](w * h)
  private val cameBy = new Array[Byte](w * h)
  // The cells to look at next, the nearest to done first: a heap of them by what they have cost and
  // have yet to (a cell reached again more cheaply is put in again; the dearer copy is passed over)
  private var heapCell = new Array[Int](1024)
  private var heapKey = new Array[Int](1024)
  private var heapSize = 0
  private var search = 0

  /** How many cells the last search settled. */
  var searched = 0

  private def left(x: Int, y: Int, gx: Int, gy: Int): Int = {
    val dx = Math.abs(gx - x)
    val dy = Math.abs(gy - y)
    14 * Math.min(dx, dy) + 10 * Math.abs(dx - dy)
  }

  private def push(cell: Int, key: Int): Unit = {
    if (heapSize == heapCell.length) {
      heapCell = java.util.Arrays.copyOf(heapCell, heapSize * 2)
      heapKey = java.util.Arrays.copyOf(heapKey, heapSize * 2)
    }
    var i = heapSize
    heapSize += 1
    while (i > 0 && heapKey((i - 1) / 2) > key) {
      val up = (i - 1) / 2
      heapCell(i) = heapCell(up)
      heapKey(i) = heapKey(up)
      i = up
    }
    heapCell(i) = cell
    heapKey(i) = key
  }

  private def pop(): Int = {
    val top = heapCell(0)
    heapSize -= 1
    if (heapSize > 0) {
      val cell = heapCell(heapSize)
      val key = heapKey(heapSize)
      var i = 0
      var going = true
      while (going) {
        var child = 2 * i + 1
        if (child >= heapSize) going = false
        else {
          if (child + 1 < heapSize && heapKey(child + 1) < heapKey(child)) child += 1
          if (heapKey(child) < key) {
            heapCell(i) = heapCell(child)
            heapKey(i) = heapKey(child)
            i = child
          } else going = false
        }
      }
      heapCell(i) = cell
      heapKey(i) = key
    }
    top
  }

  /**
   * The way from (sx, sy) to (gx, gy) over ground a step may be taken on (`ground`), settling
   * `most` cells at the most: to the goal, or to the cell nearest it that was reached. Written into
   * `route` from its first step on (each cell y * 65536 + x), as much of it as fits; returns how many
   * cells were written, 0 if nothing nearer the goal than the start was reached (or the start is
   * outside the box).
   */
  def find(sx: Int, sy: Int, gx: Int, gy: Int, most: Int, route: Array[Int], ground: TownWays.Ground): Int = {
    searched = 0
    if (sx < x0 || sy < y0 || sx >= x0 + w || sy >= y0 + h) return 0
    search += 1
    if (search == Int.MaxValue) {
      java.util.Arrays.fill(seenIn, 0)
      java.util.Arrays.fill(doneIn, 0)
      search = 1
    }
    heapSize = 0
    val start = (sy - y0) * w + (sx - x0)
    seenIn(start) = search
    cost(start) = 0
    var best = start
    var bestLeft = left(sx, sy, gx, gy)
    push(start, bestLeft)
    var found = false
    while (heapSize > 0 && !found && searched < most) {
      val cell = pop()
      if (doneIn(cell) != search) {
        doneIn(cell) = search
        searched += 1
        val cx = x0 + cell % w
        val cy = y0 + cell / w
        val toGo = left(cx, cy, gx, gy)
        if (toGo < bestLeft) { bestLeft = toGo; best = cell }
        if (toGo == 0) found = true
        else {
          val soFar = cost(cell)
          var d = 0
          while (d < 8) {
            val dx = Mobs.StepX(d)
            val dy = Mobs.StepY(d)
            val nx = cx + dx
            val ny = cy + dy
            if (nx >= x0 && ny >= y0 && nx < x0 + w && ny < y0 + h) {
              val n = (ny - y0) * w + (nx - x0)
              if (doneIn(n) != search) {
                val c = soFar + (if (d < 4) 10 else 14)
                if ((seenIn(n) != search || c < cost(n)) && ground.open(cx, cy, dx, dy)) {
                  seenIn(n) = search
                  cost(n) = c
                  cameBy(n) = d.toByte
                  push(n, c + left(nx, ny, gx, gy))
                }
              }
            }
            d += 1
          }
        }
      }
    }
    if (best == start) return 0
    // Back from the best cell to the start to count the way, then again to write it forward
    var length = 0
    var cell = best
    while (cell != start) {
      length += 1
      val d = cameBy(cell)
      cell -= Mobs.StepY(d) * w + Mobs.StepX(d)
    }
    cell = best
    var i = length - 1
    while (cell != start) {
      if (i < route.length) route(i) = ((y0 + cell / w) << 16) | (x0 + cell % w)
      val d = cameBy(cell)
      cell -= Mobs.StepY(d) * w + Mobs.StepX(d)
      i -= 1
    }
    Math.min(length, route.length)
  }
}

private[server] object TownWays {
  /** The ground a search is over: may a step be taken from (fromX, fromY) to the cell (dx, dy) away? */
  trait Ground {
    def open(fromX: Int, fromY: Int, dx: Int, dy: Int): Boolean
  }
}
