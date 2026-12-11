package com.gridgame.server.game

import com.gridgame.common.GameClock
import com.gridgame.common.model._

import java.util.UUID

/** One mob of a world: the player it is in the match, where it lives, and what it is doing. All of
  * it but `player` and its home is the mobs' clock's own (Mobs.tickMobs). `marching`: one of an adventure's
  * waves (Waves), which drops nothing and counts toward no quest. */
private[server] final class MobState(val player: Player, val kind: CharacterDef, val homeX: Int, val homeY: Int,
                                     val marching: Boolean = false) {
  /** Who it is after, or null. */
  var target: Player = _
  /** With nobody to go after and away from home: walking back. */
  var returning = false
  /** When its last step fell due (Movement.nextStepFrom). */
  var lastStep = 0L
  /** How many of its intervals the step it just took takes (Movement.intervalsFor: two across the screen). */
  var stepIntervals = 1
  /** Where it is strolling to (strollX is Mobs.Nowhere for nowhere), and when it next sets off. */
  var strollX: Int = Mobs.Nowhere
  var strollY = 0
  var strollAt = 0L
  /** When it last struck, and when it last mended. */
  var struckAt = 0L
  var mendedAt = 0L
  /** Its health as the last look found it: lower now, and it has been hurt since. */
  var healthSeen: Int = kind.maxHealth
  /** When it was found dead (0 while it lives): it is back Mob.RespawnMs after. */
  var diedAt = 0L

  // The way it is following round whatever is between it and where it is going: the cells from its
  // next step on, each y * 65536 + x, what they were found for, and the cell the next follows from
  val route = new Array[Int](Mobs.RouteCells)
  var routeLength = 0
  var routeNext = 0
  var routeGoalX = 0
  var routeGoalY = 0
  var routeFromX: Int = Mobs.Nowhere
  var routeFromY = 0
  /** No way was found at this time: none is looked for again for a moment. */
  var noWayAt = 0L

  def clearRoute(): Unit = { routeLength = 0; routeNext = 0; routeFromX = Mobs.Nowhere }
}

/** A camp of a world's map with its mobs: awake while anyone is near enough to be told of them.
  * `guard` is the camp round the zone's chest (Chests), made as the chest is put down and
  * `dismissed` as it is opened: nothing more is thought of a dismissed camp, and its dead stay dead.
  * `marching` is a wave of an adventure's (Waves): it has no leash and no reach, goes after the nearest of
  * everyone in the world wherever they are, slowly until it is near them, and its dead stay dead. */
private[server] final class MobCamp(val camp: Camp, val kind: CharacterDef, val mobs: Array[MobState],
                                    val guard: Boolean = false, val marching: Boolean = false) {
  @volatile var dismissed = false
  var awake = false
  /** Its mobs were put among those the ticks walk ahead of the look that wakes it, someone having arrived
    * near it (Mobs.stirNear, any thread): the look wakes it, or with nobody near after all rests them again. */
  @volatile var stirredEarly = false
  // This look's: is anyone within Mob.WakeCells of its middle, and who is near enough to go after
  var someoneNear = false
  val inReach = new java.util.ArrayList[Player]()
}

/**
 * The mobs of a world whose map has camps (the MMO's zones: design/mmo.md, *Mobs*). A mob is a
 * player of the match that nobody plays, as a bot is: a `Player` in the registry with a mob's
 * character (CharacterDef.mobs), so it is told to whoever is in sight of it, struck, slowed, burnt,
 * pushed and killed by everything that does those to a player, and its blows are projectiles like
 * anyone's. What is its own is here:
 *
 *  - **It lives at its camp.** `spawnMobs` stands each camp's mobs on open ground inside it as the
 *    world begins, the same cells every time (its homes), and that is where a mob comes back to.
 *  - **A camp sleeps while nobody is near** (further than Mob.WakeCells from everyone: nobody could
 *    be told of a mob of it). Asleep, its mobs stand at home, whole, and nothing is worked out or
 *    said about them; the dead of it are still counted back to life as their time comes.
 *  - **Awake, a mob strolls** a few cells about its home, and **sets upon a player who comes within
 *    its `aggroCells`**, or, hurt, upon the nearest within Mob.ProvokedCells: it walks at them at its
 *    character's pace, round whatever is in the way (a search of the ground near it), and strikes with
 *    its primary every `attackEveryMs` once it is as near as it stands off. It sets upon nobody who
 *    is further than Mob.LeashCells from its camp's middle, but follows whoever it is after out to
 *    Mob.ChaseCells, and no further than that itself: with nobody left to go after it walks home,
 *    mending as it goes.
 *  - **Mobs are on one side**: no mob's blow lands on another (GameInstance.isTeammate), and none
 *    stands where another of its camp stands.
 *  - **Killed, it is back at its home Mob.RespawnMs later** (Lives.respawn, which asks `mobHome`).
 *    Nothing is scored for killing one (Lives.recordKill); it drops its gold (Gold.dropGold).
 *  - **Each of the zone's chests has a camp of its own** (`standGuard`, from Chests, which keeps one
 *    chest standing in each land): what lives where the chest is put down (the kind of the map's nearest
 *    camp, a land's guards the same mobs every time), stood round it, a camp like the map's while the
 *    chest stands and dismissed, its dead left dead, once it is opened.
 *  - **Asleep, a camp's mobs are out of what the match's ticks walk** (`rest`, `stir`:
 *    ClientRegistry.sleeps), and the look round asks each player only the camps near them
 *    (`bucketCamps`): a zone four times as wide has 640 camps and 2,500 mobs, nearly all asleep.
 *
 * All of it runs on one clock of the match's (`clocked`: "mobs", every Mobs.StepMs): a step as it
 * falls due, and a look round every Mobs.ThinkMs. A test ticks it by hand (`tickMobs(now)`).
 */
trait Mobs { this: GameInstance =>
  @volatile private var camps: Array[MobCamp] = Mobs.NoCamps
  // Each mob by its id, made once as the world begins and only read after
  @volatile private var byId: Map[UUID, MobState] = Map.empty
  private var thoughtAt = 0L
  // How many mobs the world has made: the next one's number (Mob.id)
  private var mobsMade = 0
  // The chests' guards (standGuard), by the land they guard in and their kind's character id: made the
  // first time a chest of that land is guarded by that kind, the same ones every time after
  private var guards: Map[(String, Byte), Array[Player]] = Map.empty
  // An adventure's waves' mobs (standWave), by their kind's character id: made as a wave first needs more of
  // its kind than have been made, the same ones every wave after
  private var marchers: Map[Byte, Array[Player]] = Map.empty
  /** What a mob's stroll and its pauses are drawn from: a test's own, for a world played the same twice. */
  private[server] var mobRandom = new java.util.Random()

  // The camps by place, for the look round (`think`): a grid of squares Mobs.BucketCells across, each with
  // the camps whose middle lies in it, made again whenever the world's camps change (a chest's guards come
  // and go: `bucketsOf` is the array they were made of); and the camps that march (an adventure's waves),
  // which are after everyone wherever they are. The mobs' clock's own
  private var bucketsOf: Array[MobCamp] = _
  private var buckets: Array[Array[MobCamp]] = Array.empty
  private var bucketsAcross = 0
  private var bucketsDown = 0
  private var marchingCamps: Array[MobCamp] = Mobs.NoCamps
  // The camps awake as the last look left them, whose mobs' steps are taken between looks: the first
  // `awakeCount` of it. A zone four times as wide has 640 camps, nearly all asleep
  private var awakeCamps: Array[MobCamp] = new Array[MobCamp](16)
  private var awakeCount = 0

  /** Does this world have mobs? */
  def hasMobs: Boolean = camps.length > 0

  /** How many players are in the match: everyone in it (its registry) but its mobs, its towns'
    * people (Towns), the travellers walking with someone (Escorts) and the world's own bots
    * (server.bots WorldBots). */
  def playerCount: Int = {
    val bots = botController
    registry.size - byId.size - folkCount - escortCount - hireCount - (if (bots != null) bots.worldBotCount else 0)
  }

  /** The world's camps with their mobs, as they stand (the tests', and the status line's). */
  private[server] def mobCamps: Array[MobCamp] = camps

  /** The camps the last look left awake: the first `awakeCampCount` of this array. The mobs' clock's own, and
    * whoever runs on it after the mobs' look (the world's bots: server.bots WorldBots), for whom a zone four
    * times as wide has 640 camps to look through and a dozen awake. */
  private[server] def awakeMobCamps: Array[MobCamp] = awakeCamps
  private[server] def awakeCampCount: Int = awakeCount

  /** How many of the world's mobs are alive, and how many of its camps are awake. */
  private[server] def mobsAlive: Int = { var n = 0; camps.foreach(_.mobs.foreach(m => if (!m.player.isDead) n += 1)); n }
  private[server] def campsAwake: Int = camps.count(_.awake)

  /** Is `id` one of an adventure's waves' mobs (Waves)? Any thread: a death asks it (Lives.mobKilled). */
  private[game] def isMarcher(id: UUID): Boolean = { val m = byId.getOrElse(id, null); m != null && m.marching }

  /** Where the mob `id` lives, or null for anyone who is no mob of this world. */
  private[server] def mobHome(id: UUID): Position = {
    val m = byId.getOrElse(id, null)
    if (m == null) null else new Position(m.homeX, m.homeY)
  }

  /**
   * Stand every camp's mobs at their homes, as the world begins: `count` of its kind on open ground
   * inside the camp's disc, picked by the camp's own place on the map, so the same cells every time
   * the zone is opened, on every server. A camp naming no mob there is, or with no open ground, is
   * left empty and said.
   */
  private[server] def spawnMobs(): Unit = {
    if (world == null || world.camps.isEmpty) return
    val made = Array.newBuilder[MobCamp]
    var states = Map.empty[UUID, MobState]
    var n = 0
    world.camps.foreach { camp =>
      val kind = CharacterDef.mobNamed(camp.mob)
      if (kind == null) println(s"GameInstance[$gameId]: a camp at (${camp.x},${camp.y}) names no mob there is ('${camp.mob}')")
      else {
        val homes = homesOf(camp)
        if (homes.length < camp.count)
          println(s"GameInstance[$gameId]: the camp at (${camp.x},${camp.y}) has room for ${homes.length} of its ${camp.count} ${kind.displayName}")
        val mobs = homes.take(camp.count).map { home =>
          val id = Mob.id(n)
          n += 1
          val p = new Player(id, kind.displayName, home, Player.generateColorFromUUID(id), kind.maxHealth, kind.maxHealth)
          p.setCharacterId(kind.id.id)
          registry.add(p)
          // (Its camp begins asleep: out of what the ticks walk until someone comes near, `stir`)
          registry.sleeps(p)
          val m = new MobState(p, kind, home.getX, home.getY)
          states += id -> m
          m
        }
        if (mobs.nonEmpty) made += new MobCamp(camp, kind, mobs)
      }
    }
    byId = states
    camps = made.result()
    // (Never back below a number a chest's guard was given: a world begun twice keeps its guards)
    mobsMade = Math.max(mobsMade, n)
    if (n > 0) journal.note(s"$n mobs at ${camps.length} camps")
  }

  /**
   * A chest of the zone's stands at `spot` (Chests): its guards round it, a camp of what lives there (the
   * kind of the map's nearest camp: Chest.guardedLike) with one more to it than that camp has
   * (Chest.guards), within Chest.GuardCells of the chest and none on it. A land's guards of a kind are the
   * same mobs every time: made as the first chest they guard is put down, and brought back at their
   * new homes for each one after (they were all dead when the last was opened), lying dead where they
   * fell meanwhile. Returns the camp, or null for a
   * zone whose map has no mobs or a spot with no room.
   *
   * A zone has a chest in each of its lands at once (Chests), so several camps of guards at once, a land's
   * own each: this one, in `land`, takes the place of `last`, the camp that guarded the chest before it
   * there (null for the land's first); every other land's stands as it stood, and has its own guards.
   *
   * Called as the world begins, and after that only from the mobs' own clock: the camps are its.
   */
  private[game] def standGuard(spot: ChestSpot, land: String = "", last: MobCamp = null): MobCamp = {
    if (world == null) return null
    val like = Chest.guardedLike(world.camps.filter(c => CharacterDef.mobNamed(c.mob) != null), spot.x, spot.y)
    if (like == null) return null
    val kind = CharacterDef.mobNamed(like.mob)
    val camp = Camp(spot.x, spot.y, Chest.GuardCells, kind.id.name, Chest.guards(like.count), like.area)
    val homes = homesOf(camp, Chest.GuardsClearCells).take(camp.count)
    if (homes.length < camp.count)
      println(s"GameInstance[$gameId]: the chest at (${spot.x},${spot.y}) has room for ${homes.length} of its ${camp.count} guards")
    if (homes.isEmpty) return null
    var states = byId
    var ofKind = guards.getOrElse((land, kind.id.id), Array.empty[Player])
    val before = ofKind.length
    val back = Array.newBuilder[Player]
    val mobs = homes.zipWithIndex.map { case (home, i) =>
      val p =
        if (i < before) ofKind(i)
        else {
          val id = Mob.id(mobsMade)
          mobsMade += 1
          val made = new Player(id, kind.displayName, home, Player.generateColorFromUUID(id), kind.maxHealth, kind.maxHealth)
          made.setCharacterId(kind.id.id)
          registry.add(made)
          ofKind :+= made
          made
        }
      val m = new MobState(p, kind, home.getX, home.getY)
      states += p.getId -> m
      // One that guarded an earlier chest: back at its new home (below, once its home is known)
      if (i < before && (p.isDead || p.getPosition.getX != home.getX || p.getPosition.getY != home.getY)) back += p
      m
    }
    // The camps that go on standing: every one but the one this takes the place of (another land's chest
    // is guarded as it was)
    val kept = if (last == null) camps else camps.filterNot(_ eq last)
    // A guard left alive with no chest to guard (its chest was never opened: a test's, or a world begun
    // twice) has no camp any more: it falls where it stands, as the rest of its kind did
    val stood = (mobs.iterator ++ kept.iterator.filter(c => c.guard && !c.dismissed).flatMap(_.mobs.iterator)).map(_.player.getId).toSet
    guards.valuesIterator.flatten.foreach { p =>
      if (!stood(p.getId) && !p.isDead) {
        p.synchronized { p.setHealth(0) }
        broadcastToInstance(stateUpdate(p))
      }
    }
    guards += (land, kind.id.id) -> ofKind
    val made = new MobCamp(camp, kind, mobs, guard = true)
    byId = states
    camps = kept :+ made
    back.result().foreach { p =>
      if (p.isDead) respawn(p.getId)
      else {
        // Alive still (no chest was opened: a test's, or a world begun twice): moved, and whole
        placeByServer(p, mobHome(p.getId))
        p.synchronized { if (!p.isDead) p.setHealth(p.getMaxHealth) }
        broadcastToInstance(stateUpdate(p))
      }
    }
    // A camp is made asleep (nobody is near where a chest is put down: Chests.quietSpot), and woken by the
    // next look if someone is after all
    rest(made)
    made
  }

  /** The guards of a chest that has been opened are done with: their camp is no camp of the
    * world's any more. On the mobs' clock (Chests.chestLook). */
  private[game] def dismissGuards(): Unit = {
    val cs = camps
    if (cs.exists(c => c.guard && c.dismissed)) camps = cs.filterNot(c => c.guard && c.dismissed)
  }

  /**
   * A wave of an adventure's (Waves): `homes.length` of `kind` standing at `homes`, in the hall's far end, a camp of
   * their own (`camp`, round them) that marches (`MobCamp.marching`), in place of the wave before (every one of which
   * is dead by now: Waves stands a wave only once the last is cleared, or has had it fall: `dismissWave`). A kind's
   * mobs are the same every wave: made as a wave first needs more of them than have been made, the rest brought back
   * at their new homes, whole, as a respawn brings back the dead. Returns the camp. On the mobs' clock.
   */
  private[game] def standWave(kind: CharacterDef, camp: Camp, homes: Array[Position]): MobCamp = {
    var states = byId
    var ofKind = marchers.getOrElse(kind.id.id, Array.empty[Player])
    val before = ofKind.length
    val mobs = homes.zipWithIndex.map { case (home, i) =>
      val p =
        if (i < before) ofKind(i)
        else {
          val id = Mob.id(mobsMade)
          mobsMade += 1
          val made = new Player(id, kind.displayName, home, Player.generateColorFromUUID(id), kind.maxHealth, kind.maxHealth)
          made.setCharacterId(kind.id.id)
          registry.add(made)
          ofKind :+= made
          made
        }
      val m = new MobState(p, kind, home.getX, home.getY, marching = true)
      states += p.getId -> m
      m
    }
    marchers += kind.id.id -> ofKind
    val made = new MobCamp(camp, kind, mobs, marching = true)
    byId = states
    camps = camps.filterNot(_.marching) :+ made
    // (A wave stands in front of whoever is in the hall: among those the ticks walk from the first, one of
    // an earlier wave's put to sleep with an empty hall too)
    stir(made)
    var i = 0
    while (i < Math.min(before, mobs.length)) {
      val p = mobs(i).player
      if (p.isDead) respawn(p.getId)
      else {
        // Alive still (a wave stood over one not cleared: a test's): moved, and whole
        placeByServer(p, mobHome(p.getId))
        p.synchronized { if (!p.isDead) p.setHealth(p.getMaxHealth) }
        broadcastToInstance(stateUpdate(p))
      }
      i += 1
    }
    i = 0
    while (i < mobs.length) { mobs(i).lastStep = GameClock.now(); mobs(i).healthSeen = mobs(i).player.getHealth; i += 1 }
    made
  }

  /** The wave in the hall is done with (its party fell, or left: Waves): every one of it still standing falls where it
    * stands, and it is no camp of the world's any more. On the mobs' clock. */
  private[game] def dismissWave(): Unit = {
    val cs = camps
    cs.foreach { c =>
      if (c.marching) c.mobs.foreach { m =>
        val p = m.player
        if (!p.isDead) {
          p.synchronized { p.setHealth(0) }
          broadcastToInstance(stateUpdate(p))
        }
      }
    }
    if (cs.exists(_.marching)) camps = cs.filterNot(_.marching)
  }

  /** The cells of a camp its mobs may live on, in the order they are taken: open ground of the
    * zone's own with open ground all round it, on no gate's pad, the first `camp.count` of them as
    * far apart as there is room for (Mobs.HomesApart cells from one another, or failing that fewer,
    * down to two: a camp spread over its disc, not huddled at one spot of it), then the rest; and
    * none within `clear` cells of its middle (a chest's guards stand round it, not on it). */
  private def homesOf(camp: Camp, clear: Int = -1): Array[Position] = {
    val open = Array.newBuilder[Position]
    var y = camp.y - camp.radius
    while (y <= camp.y + camp.radius) {
      var x = camp.x - camp.radius
      while (x <= camp.x + camp.radius) {
        if (camp.contains(x, y) && roomAt(x, y) && Math.max(Math.abs(x - camp.x), Math.abs(y - camp.y)) > clear)
          open += new Position(x, y)
        x += 1
      }
      y += 1
    }
    val cells = open.result()
    // The camp's own order: a shuffle seeded by where it is
    val rnd = new java.util.Random(camp.x * 73856093L ^ camp.y * 19349663L)
    var i = cells.length - 1
    while (i > 0) {
      val j = rnd.nextInt(i + 1)
      val t = cells(i); cells(i) = cells(j); cells(j) = t
      i -= 1
    }
    def spaced(gap: Int): Vector[Position] = cells.foldLeft(Vector.empty[Position]) { (taken, c) =>
      if (taken.forall(t => Math.max(Math.abs(t.getX - c.getX), Math.abs(t.getY - c.getY)) >= gap)) taken :+ c else taken
    }
    var gap = Mobs.HomesApart
    var apart = spaced(gap)
    while (apart.length < camp.count && gap > 2) { gap -= 1; apart = spaced(gap) }
    (apart ++ cells.filterNot(apart.contains)).toArray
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

  private[game] def forgetMobs(): Unit = {
    camps = Mobs.NoCamps
    byId = Map.empty
    guards = Map.empty
    marchers = Map.empty
    mobsMade = 0
    awakeCount = 0
    bucketsOf = null
  }

  /** A camp's mobs out of what the ticks walk, and back among it (ClientRegistry.sleeps): asleep, each is
    * home and whole (or dead) with nobody within Mob.WakeCells of the camp's middle, which is further than
    * anyone is told of them (Sight.Farthest and as far as a mob chases) or strikes. */
  private def rest(c: MobCamp): Unit = { var k = 0; while (k < c.mobs.length) { registry.sleeps(c.mobs(k).player); k += 1 } }
  private def stir(c: MobCamp): Unit = { var k = 0; while (k < c.mobs.length) { registry.wakes(c.mobs(k).player); k += 1 } }

  /**
   * Someone has arrived at (x, y) by no walk of theirs (into the world, through a gate or a door, back to
   * life): the mobs of every camp asleep within Mob.WakeCells of there, and the people of a town asleep
   * there (Towns.stirTownsNear), are among those the ticks walk from this moment, so the world's next pass
   * finds them standing in the arrival's sight and tells them of each with everything else there. Left to
   * the mobs' next look, up to a tenth of a second on, a room's people came into sight a frame or more
   * after the room did. Any thread: it reads the world's camps as they are and changes nothing of a camp
   * but the mark the look mends by (`stirredEarly`): waking it (its mobs' clocks, their strolls) is still
   * the look's.
   */
  private[game] def stirNear(x: Int, y: Int): Unit = {
    val cs = camps
    var i = 0
    while (i < cs.length) {
      val c = cs(i)
      if (!c.awake && !c.dismissed) {
        val dx = x - c.camp.x
        val dy = y - c.camp.y
        if (c.marching || dx * dx + dy * dy <= Mobs.WakeSq) { c.stirredEarly = true; stir(c) }
      }
      i += 1
    }
    stirTownsNear(x, y)
  }

  /** The camps by place, made again if the world's camps are not the ones they were made of. */
  private def bucketCamps(cs: Array[MobCamp]): Unit = {
    if (bucketsOf eq cs) return
    bucketsOf = cs
    val size = Mobs.BucketCells
    bucketsAcross = Math.max(1, (world.width + size - 1) / size)
    bucketsDown = Math.max(1, (world.height + size - 1) / size)
    val lists = Array.fill(bucketsAcross * bucketsDown)(Array.newBuilder[MobCamp])
    val marching = Array.newBuilder[MobCamp]
    var i = 0
    while (i < cs.length) {
      val c = cs(i)
      if (c.marching) marching += c
      else lists(bucketOf(c.camp.y, bucketsDown) * bucketsAcross + bucketOf(c.camp.x, bucketsAcross)) += c
      i += 1
    }
    buckets = lists.map(_.result())
    marchingCamps = marching.result()
  }

  /** The square of the grid a cell `at` along one side falls in, of `count` that way: one off the map in the
    * nearest (a camp is on the map; someone looking from near its edge looks a little past it). */
  private def bucketOf(at: Int, count: Int): Int = Math.max(0, Math.min(count - 1, Math.floorDiv(at, Mobs.BucketCells)))

  // ── The clock ──────────────────────────────────────────────────────────

  private[server] def tickMobs(): Unit = tickMobs(GameClock.now())

  /** One pass on the caller's clock: a look round if one is due, then every step that has fallen due. */
  private[server] def tickMobs(now: Long): Unit = {
    if (!running || world == null) return
    val look = now - thoughtAt >= Mobs.ThinkMs || now < thoughtAt
    // The zone's chest, which is put down from this clock since its guards are a camp of it (Chests)
    if (look) chestLook(now)
    // ...and an adventure's waves, each a camp of it (Waves)
    if (look) waveLook(now)
    val cs = camps
    if (look) {
      thoughtAt = now
      if (cs.length > 0) think(cs, now) else awakeCount = 0
    }
    // The steps of the camps the last look left awake (a camp wakes, sleeps and is made only at a look)
    var i = 0
    while (i < awakeCount) {
      val c = awakeCamps(i)
      if (c.awake) {
        var k = 0
        while (k < c.mobs.length) { takeDueSteps(c, c.mobs(k), now); k += 1 }
      }
      i += 1
    }
    // The towns' people, who are run as the mobs are: their look round, and their steps (Towns)
    tickTowns(now, look)
    // ...and the travellers and the hirelings walking with someone, after the mobs, whose fights they join
    // (Companions: Escorts, Hires)
    tickCompanions(now, look)
    // ...and the world's own bots, who walk it as its players do (server.bots WorldBots): after the mobs,
    // whose camps and targets they read, on this thread
    val bots = botController
    if (bots != null) bots.onMobsClock(now, look)
  }

  // ── Looking round: who is near, who each mob is after, a blow, the dead back ──

  private def think(cs: Array[MobCamp], now: Long): Unit = {
    var i = 0
    while (i < cs.length) { cs(i).someoneNear = false; cs(i).inReach.clear(); i += 1 }
    // Everyone in the world against the camps near them, once: the camps of the squares of the grid within
    // Mob.WakeCells of where they stand (`bucketCamps`: four squares at the most), which are every camp they
    // could wake. Against every camp, as it was, 600 players in a zone four times as wide with its 640 camps
    // was 384,000 measurings a look. (Those asleep are mobs and a town's people, who wake nothing.) A
    // traveller walking with someone is set upon as a player is (Escorts), and so is a hireling (Hires)
    bucketCamps(cs)
    val reach = Mob.WakeCells
    val it = registry.getAwake.iterator()
    while (it.hasNext) {
      val p = it.next()
      if (!Mob.is(p.getId) || Escort.is(p.getId) || Hireling.is(p.getId)) {
        val pos = p.getPosition
        val bx1 = bucketOf(pos.getX + reach, bucketsAcross)
        val by1 = bucketOf(pos.getY + reach, bucketsDown)
        var by = bucketOf(pos.getY - reach, bucketsDown)
        while (by <= by1) {
          var bx = bucketOf(pos.getX - reach, bucketsAcross)
          while (bx <= bx1) {
            val near = buckets(by * bucketsAcross + bx)
            i = 0
            while (i < near.length) {
              val c = near(i)
              val dx = pos.getX - c.camp.x
              val dy = pos.getY - c.camp.y
              val d2 = dx * dx + dy * dy
              if (d2 <= Mobs.WakeSq) {
                c.someoneNear = true
                if (d2 <= Mobs.LeashSq && worthChasing(p)) c.inReach.add(p)
              }
              i += 1
            }
            bx += 1
          }
          by += 1
        }
        // (A wave of an adventure's is after everyone in the world, wherever they are)
        i = 0
        while (i < marchingCamps.length) {
          val c = marchingCamps(i)
          c.someoneNear = true
          if (worthChasing(p)) c.inReach.add(p)
          i += 1
        }
      }
    }
    awakeCount = 0
    i = 0
    while (i < cs.length) {
      val c = cs(i)
      // A chest's guards once it is opened: nothing more is thought of them
      if (c.dismissed) c.awake = false
      else if (!c.someoneNear) {
        if (c.awake) sleep(c, now)
        // (Stirred for an arrival who is not near after all: gone again, or not yet in the look's sight)
        else if (c.stirredEarly) { c.stirredEarly = false; rest(c) }
      } else {
        if (!c.awake) wake(c, now)
        c.stirredEarly = false
        var k = 0
        while (k < c.mobs.length) { thinkOf(c, c.mobs(k), now); k += 1 }
        if (awakeCount == awakeCamps.length) awakeCamps = java.util.Arrays.copyOf(awakeCamps, awakeCount * 2)
        awakeCamps(awakeCount) = c
        awakeCount += 1
      }
      i += 1
    }
  }

  /** Someone a mob goes after: alive, not on their way out through a gate, and not an arrival still
    * safe (Crossing.SafeMs: nothing strikes them, so nothing comes at them either). */
  private def worthChasing(p: Player): Boolean = !p.isDead && !p.isCrossing && !p.isSafe

  /** Is the mob `mob` after `a` or `b` now? (A traveller walking with someone goes after whatever goes
    * after either of them: Escorts.) On the mobs' clock. */
  private[game] def mobAfter(mob: Player, a: Player, b: Player): Boolean = {
    val m = byId.getOrElse(mob.getId, null)
    m != null && m.target != null && ((m.target eq a) || (m.target eq b))
  }

  /** Every living mob of an awake camp that is after `a` or `b`, standing within `cells` of (x, y), to
    * `fn`. Only the camps whose mobs could be there are looked through: a mob goes no further than
    * Mob.ChaseCells from its camp's middle. On the mobs' clock. */
  private[game] def forEachMobAfter(a: Player, b: Player, x: Int, y: Int, cells: Int, fn: Player => Unit): Unit = {
    // (The camps the look just left awake: this is asked on the mobs' clock, after it)
    val cs = awakeCamps
    val most = cells * cells
    val reach = (Mob.ChaseCells + 2 + cells).toLong
    val reachSq = reach * reach
    var i = 0
    while (i < awakeCount) {
      val c = cs(i)
      val cx = (c.camp.x - x).toLong
      val cy = (c.camp.y - y).toLong
      if (c.awake && !c.dismissed && (c.marching || cx * cx + cy * cy <= reachSq)) {
        var k = 0
        while (k < c.mobs.length) {
          val m = c.mobs(k)
          val t = m.target
          if (t != null && ((t eq a) || (t eq b)) && !m.player.isDead) {
            val at = m.player.getPosition
            val dx = at.getX - x
            val dy = at.getY - y
            if (dx * dx + dy * dy <= most) fn(m.player)
          }
          k += 1
        }
      }
      i += 1
    }
  }

  /** Nobody is near: every living mob of the camp home and whole, and nothing more done about it
    * (one killed since the last look is counted dead from now, to be back in its time). */
  private def sleep(c: MobCamp, now: Long): Unit = {
    c.awake = false
    var k = 0
    while (k < c.mobs.length) {
      val m = c.mobs(k)
      val p = m.player
      m.target = null
      m.returning = false
      m.strollX = Mobs.Nowhere
      m.clearRoute()
      if (!p.isDead) {
        val pos = p.getPosition
        val away = pos.getX != m.homeX || pos.getY != m.homeY
        val hurt = p.getHealth < p.getMaxHealth
        if (away) placeByServer(p, new Position(m.homeX, m.homeY))
        if (hurt) p.synchronized { if (!p.isDead) p.setHealth(p.getMaxHealth) }
        m.healthSeen = p.getHealth
        // Nobody should be in sight to hear it; said all the same, for whoever is after all
        if (away || hurt) broadcastToInstance(stateUpdate(p))
      } else if (m.diedAt == 0L) m.diedAt = now
      k += 1
    }
    // ...and out of what the ticks walk, until someone comes near again
    rest(c)
  }

  private def wake(c: MobCamp, now: Long): Unit = {
    c.awake = true
    stir(c)
    var k = 0
    while (k < c.mobs.length) {
      val m = c.mobs(k)
      m.lastStep = now
      m.strollAt = now + mobRandom.nextInt(Mobs.StrollPauseMs)
      m.healthSeen = m.player.getHealth
      k += 1
    }
  }

  private def thinkOf(c: MobCamp, m: MobState, now: Long): Unit = {
    val p = m.player
    if (p.isDead) {
      if (m.diedAt == 0L) {
        m.diedAt = now
        m.target = null
        m.returning = false
        m.strollX = Mobs.Nowhere
        m.clearRoute()
      } else if (!c.marching && now - m.diedAt >= Mob.RespawnMs) {
        // A chest's guard comes back only while its chest stands, and whoever is in sight of the
        // chest is told it is guarded again (Chests)
        val back = if (c.guard) guardComesBack(c, p) else { respawn(p.getId); true }
        if (back) {
          m.diedAt = 0L
          m.healthSeen = p.getHealth
          m.lastStep = now
          m.strollAt = now + mobRandom.nextInt(Mobs.StrollPauseMs)
        }
      }
      return
    }
    m.diedAt = 0L
    val health = p.getHealth
    val hurt = health < m.healthSeen
    m.healthSeen = health

    val pos = p.getPosition
    val hadTarget = m.target != null
    if (hadTarget && !stillAfter(c, m.target)) m.target = null
    val cx = pos.getX - c.camp.x
    val cy = pos.getY - c.camp.y
    if (!c.marching && cx * cx + cy * cy > Mobs.ChaseSq) {
      // As far out as it chases anyone (led there, thrown or dragged): it gives up whoever it was after,
      // and goes home
      m.target = null
      if (!m.returning) { m.returning = true; m.clearRoute() }
    } else {
      // The nearest it would set upon: anyone within its own reach, or, hurt, whoever is near enough
      // to have done it. One much nearer than whoever it is after takes their place
      val reach =
        if (c.marching) Mobs.Anywhere
        else if (hurt) Math.max(Mob.ProvokedCells.toFloat, m.kind.mob.aggroCells) else m.kind.mob.aggroCells
      val near = nearestInReach(c, pos, reach)
      if (near != null && (near ne m.target) &&
          (m.target == null || distSq(pos, near.getPosition) < Mobs.SwitchShare * distSq(pos, m.target.getPosition))) {
        if (m.target == null) {
          // Its first blow no sooner than a moment after it turns on someone: seen coming
          m.struckAt = Math.max(m.struckAt, now - m.kind.mob.attackEveryMs + Mobs.FirstBlowMs)
        }
        m.target = near
      }
    }
    if (m.target != null) {
      m.returning = false
      m.strollX = Mobs.Nowhere
      strike(m, now)
    } else if (!c.marching) {
      if (hadTarget) { m.returning = true; m.clearRoute() }
      mend(m, now)
    } else if (hadTarget) m.clearRoute()
  }

  /** Is `t` still someone this camp's mobs go after: in the world as they were, alive, and within
    * as far as its mobs chase anyone from the camp's middle (Mob.ChaseCells)? */
  private def stillAfter(c: MobCamp, t: Player): Boolean = {
    if ((registry.get(t.getId) ne t) || !worthChasing(t)) return false
    if (c.marching) return true
    val pos = t.getPosition
    val dx = pos.getX - c.camp.x
    val dy = pos.getY - c.camp.y
    dx * dx + dy * dy <= Mobs.ChaseSq
  }

  private def distSq(a: Position, b: Position): Float = {
    val dx = (a.getX - b.getX).toFloat
    val dy = (a.getY - b.getY).toFloat
    dx * dx + dy * dy
  }

  private def nearestInReach(c: MobCamp, from: Position, cells: Float): Player = {
    var best: Player = null
    var bestSq = cells * cells
    var i = 0
    while (i < c.inReach.size()) {
      val p = c.inReach.get(i)
      val d = distSq(from, p.getPosition)
      if (d <= bestSq) { bestSq = d; best = p }
      i += 1
    }
    best
  }

  /** With nobody to go after, a mob mends: a twentieth of its health every half second, so one led
    * to the end of its leash and left is whole again by the time it is home. */
  private def mend(m: MobState, now: Long): Unit = {
    val p = m.player
    if (p.getHealth >= p.getMaxHealth) { m.mendedAt = now; return }
    if (now - m.mendedAt < Mobs.MendEveryMs) return
    m.mendedAt = now
    val by = Math.max(1, Math.round(p.getMaxHealth * Mobs.MendShare))
    val mended = p.synchronized {
      if (p.isDead) false else { p.setHealth(Math.min(p.getMaxHealth, p.getHealth + by)); true }
    }
    if (mended) {
      m.healthSeen = p.getHealth
      broadcastToInstance(stateUpdate(p))
    }
  }

  /** How far off a mob's blow lands: as far as it flies, and for a swing, whose hit is a wide circle
    * hung back from it, a little of that circle past it. */
  private def reachOf(blow: ProjectileDef): Float =
    blow.maxRange + Math.max(0f, blow.hitRadius - blow.hitCentreBehind - 1.2f)

  /** Its blow at whoever it is after, if they are in reach of it, nothing solid is between them, its
    * wait since the last is over, and nothing holds it. */
  private def strike(m: MobState, now: Long): Unit = {
    val p = m.player
    if (now - m.struckAt < m.kind.mob.attackEveryMs) return
    if (p.isFrozen || p.isStunned || p.isAirborne) return
    val blow = ProjectileDef.get(m.kind.primaryProjectileType)
    val from = p.getPosition
    val to = m.target.getPosition
    val dx = (to.getX - from.getX).toFloat
    val dy = (to.getY - from.getY).toFloat
    val dist = Math.sqrt(dx * dx + dy * dy).toFloat
    if (dist > reachOf(blow) || !clearLine(from.getX, from.getY, to.getX, to.getY, blow)) return
    m.struckAt = now
    // Standing on them (thrown there): any way at all
    val (ndx, ndy) = if (dist < 0.01f) (1f, 0f) else (dx / dist, dy / dist)
    if (dist >= 0.01f) p.setDirection(Direction.fromMovement(Math.round(ndx), Math.round(ndy)))
    val projectile = projectileManager.spawnProjectile(p.getId, from.getX, from.getY, ndx, ndy, p.getColorRGB, 0,
      m.kind.primaryProjectileType)
    if (projectile != null) broadcastProjectileSpawn(projectile)
  }

  /** Would this blow fly from one cell to the other with nothing in its way that stops a shot? Walked
    * in the half-cell steps a projectile flies in, as the bots judge theirs. */
  private def clearLine(fromX: Int, fromY: Int, toX: Int, toY: Int, blow: ProjectileDef): Boolean = {
    if (blow.passesThroughWalls) return true
    val dx = (toX - fromX).toDouble
    val dy = (toY - fromY).toDouble
    val steps = Math.ceil(Math.sqrt(dx * dx + dy * dy) * 2).toInt
    var i = 1
    while (i < steps) {
      val t = i.toDouble / steps
      if (world.stopsProjectile(Math.floor(fromX + dx * t + 0.5).toInt, Math.floor(fromY + dy * t + 0.5).toInt)) return false
      i += 1
    }
    true
  }

  // ── Walking ────────────────────────────────────────────────────────────

  /** How long a mob waits between two steps: its character's interval (Movement: a slow lengthens it
    * as it does a player's) when it is after someone or walking home, Mob.StrollPace times that at a
    * stroll, and no longer at a stroll than Mob.StrollSlowestMs. */
  private[server] def mobStepMs(m: MobState): Long = {
    val p = m.player
    val pace = Movement.stepIntervalMs(m.kind.moveSpeed, charging = false, chargeLevel = 0, phased = p.isPhased,
      speedBoost = p.hasSpeedBoost, slowed = p.isSlowed, slowMultiplier = p.getSlowMultiplier)
    if (m.target != null && m.marching) {
      // One of a wave marches at whoever it is after, until it is near them (Adventure.MarchCells)
      val at = p.getPosition
      val to = m.target.getPosition
      val dx = (to.getX - at.getX).toLong
      val dy = (to.getY - at.getY).toLong
      if (dx * dx + dy * dy > Mobs.MarchSq) Math.round(pace * Adventure.MarchPace) else pace.toLong
    } else if (m.target != null || m.returning) pace.toLong
    else Math.max(pace.toLong, Math.min(Math.round(pace * Mob.StrollPace), Mob.StrollSlowestMs))
  }

  /** The steps of a mob's that have fallen due by `now`, counted from when the last fell due, as a
    * bot's are (Movement.nextStepFrom): two at once at the most. Held (frozen, rooted, stunned, in
    * the air) or dead, it takes none and saves none up. A step straight across the screen takes two
    * intervals, as anyone's does (Movement.intervalsFor): every step at one, a mob ran across the
    * screen at twice its pace. */
  private def takeDueSteps(c: MobCamp, m: MobState, now: Long): Unit = {
    val p = m.player
    if (p.isDead || p.isFrozen || p.isRooted || p.isStunned || p.isAirborne) { m.lastStep = now; return }
    val every = mobStepMs(m)
    var due = m.lastStep
    var steps = 0
    while (steps < 2 && now - due >= every) {
      m.stepIntervals = 1
      step(c, m, now)
      due = Movement.nextStepFrom(due + every * m.stepIntervals, now, Mobs.ThinkMs)
      steps += 1
    }
    m.lastStep = due
  }

  /** One step: at whoever it is after, until it is as near as it strikes from; home, with nobody to
    * go after; or along its stroll. */
  private def step(c: MobCamp, m: MobState, now: Long): Unit = {
    val pos = m.player.getPosition
    val x = pos.getX
    val y = pos.getY
    if (m.target != null) {
      val tp = m.target.getPosition
      val dx = (tp.getX - x).toFloat
      val dy = (tp.getY - y).toFloat
      val blow = ProjectileDef.get(m.kind.primaryProjectileType)
      val near = dx * dx + dy * dy <= m.kind.mob.standOffCells * m.kind.mob.standOffCells
      if (!(near && clearLine(x, y, tp.getX, tp.getY, blow))) walkToward(c, m, tp.getX, tp.getY, now)
    } else if (m.returning) {
      if (Math.abs(x - m.homeX) <= 1 && Math.abs(y - m.homeY) <= 1) { m.returning = false; m.strollAt = now + mobRandom.nextInt(Mobs.StrollPauseMs) }
      else if (!walkToward(c, m, m.homeX, m.homeY, now) && now == m.noWayAt) {
        // No way home from here (fenced off since it left): it stays where it is, and strolls there
        m.returning = false
      }
    } else if (m.strollX == Mobs.Nowhere) {
      if (now >= m.strollAt) pickStroll(m)
    } else if ((x == m.strollX && y == m.strollY) || !walkToward(c, m, m.strollX, m.strollY, now)) {
      // There, or something in the way: a pause, and another way next time
      m.strollX = Mobs.Nowhere
      m.strollAt = now + Mobs.StrollPauseMs / 3 + mobRandom.nextInt(Mobs.StrollPauseMs)
    }
  }

  /** Somewhere to stroll to: open ground within Mob.StrollCells of its home, a few tries. */
  private def pickStroll(m: MobState): Unit = {
    var tries = 0
    while (tries < 4) {
      val x = m.homeX + mobRandom.nextInt(2 * Mob.StrollCells + 1) - Mob.StrollCells
      val y = m.homeY + mobRandom.nextInt(2 * Mob.StrollCells + 1) - Mob.StrollCells
      if (world.isWalkable(x, y) && world.gateAt(x, y) == null) { m.strollX = x; m.strollY = y; return }
      tries += 1
    }
  }

  /**
   * A step toward (gx, gy): straight at it while the straight way is open, else along a way round
   * what is in it, found by a search of the ground near the mob and kept until the goal moves, the
   * mob is moved off it, or something new stands in it. Returns whether it stepped.
   */
  private def walkToward(c: MobCamp, m: MobState, gx: Int, gy: Int, now: Long): Boolean = {
    val pos = m.player.getPosition
    val x = pos.getX
    val y = pos.getY
    if (x == gx && y == gy) return false
    if (straightWayOpen(x, y, gx, gy)) {
      m.clearRoute()
      if (stepStraight(c, m, pos, gx - x, gy - y)) return true
      // Someone of its camp in the way: round them, below
    }
    val onRoute = m.routeNext < m.routeLength && m.routeFromX == x && m.routeFromY == y &&
      Math.abs(m.routeGoalX - gx) <= Mobs.GoalDrift && Math.abs(m.routeGoalY - gy) <= Mobs.GoalDrift
    if (!onRoute) {
      if (now - m.noWayAt < Mobs.NoWayMs) return false
      if (!findWay(c, m, x, y, gx, gy)) { m.noWayAt = now; return false }
    }
    val next = m.route(m.routeNext)
    val nx = next & 0xFFFF
    val ny = next >>> 16
    if (tryStep(c, m, pos, nx - x, ny - y)) {
      m.routeNext += 1
      m.routeFromX = nx
      m.routeFromY = ny
      true
    } else {
      // Something new in the way: found again at the next step
      m.clearRoute()
      false
    }
  }

  /** Is the straight way from (x, y) toward (gx, gy) open, for Mobs.StraightCells of it or as far as
    * the goal: every cell of it one to stand on, no wall's corner cut, the diagonal steps first as
    * `stepStraight` takes them? */
  private def straightWayOpen(x: Int, y: Int, gx: Int, gy: Int): Boolean = {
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
  private def stepStraight(c: MobCamp, m: MobState, pos: Position, dx: Int, dy: Int): Boolean = {
    val sx = Integer.signum(dx)
    val sy = Integer.signum(dy)
    if (sx != 0 && sy != 0 && tryStep(c, m, pos, sx, sy)) return true
    if (Math.abs(dx) >= Math.abs(dy)) (sx != 0 && tryStep(c, m, pos, sx, 0)) || (sy != 0 && tryStep(c, m, pos, 0, sy))
    else (sy != 0 && tryStep(c, m, pos, 0, sy)) || (sx != 0 && tryStep(c, m, pos, sx, 0))
  }

  /** How far from its camp's middle (squared) a mob standing at (x, y) may step: a step past where
    * it gives up a chase, or, thrown or dragged further out than that, no further than it is. */
  private def roamSq(c: MobCamp, x: Int, y: Int): Int = {
    // (A wave of an adventure's goes anywhere in its hall)
    if (c.marching) return Int.MaxValue
    val dx = x - c.camp.x
    val dy = y - c.camp.y
    Math.max(Mobs.RoamSq, dx * dx + dy * dy)
  }

  /** May a mob of this camp stand on (x, y): no further from the camp's middle than `limitSq`
    * (`roamSq`), on no gate's pad (a mob never leaves its zone), where no other living mob of its
    * camp stands, and not on whoever it is after? */
  private def mayStand(c: MobCamp, m: MobState, x: Int, y: Int, limitSq: Int): Boolean = {
    val dx = x - c.camp.x
    val dy = y - c.camp.y
    if (dx * dx + dy * dy > limitSq || world.gateAt(x, y) != null) return false
    var k = 0
    while (k < c.mobs.length) {
      val other = c.mobs(k)
      if ((other ne m) && !other.player.isDead) {
        val op = other.player.getPosition
        if (op.getX == x && op.getY == y) return false
      }
      k += 1
    }
    if (m.target != null) {
      val tp = m.target.getPosition
      if (tp.getX == x && tp.getY == y) return false
    }
    true
  }

  /** The step (dx, dy) from `pos`, if it may be taken and the mob is still where it was found (a
    * push or a pull from the projectile tick's thread moves it under its own lock: PlayerSync). */
  private def tryStep(c: MobCamp, m: MobState, pos: Position, dx: Int, dy: Int): Boolean = {
    val nx = pos.getX + dx
    val ny = pos.getY + dy
    if (!world.canStep(pos.getX, pos.getY, dx, dy) || !mayStand(c, m, nx, ny, roamSq(c, pos.getX, pos.getY))) return false
    val p = m.player
    val stepped = p.synchronized {
      if ((p.getPosition ne pos) || p.isDead) false
      else {
        p.setPosition(new Position(nx, ny))
        p.setDirection(Direction.fromMovement(dx, dy))
        true
      }
    }
    if (stepped) {
      m.stepIntervals = Movement.intervalsFor(dx, dy)
      broadcastToInstance(stateUpdate(p))
    }
    stepped
  }

  // The search's scratch: a window of the ground Mobs.SearchCells each way from the mob, the mobs'
  // clock's alone. A cell is seen by a search when it carries that search's number.
  private val window = 2 * Mobs.SearchCells + 1
  private val seenIn = new Array[Int](window * window)
  private val cameBy = new Array[Byte](window * window)
  private val queue = new Array[Int](window * window)
  private var search = 0

  /**
   * The way from (x, y) to (gx, gy) round whatever is between, breadth first over the cells within
   * Mobs.SearchCells of the mob that it may stand on (a step to any of the eight round a cell, a
   * diagonal one only between open cells, the straight ones looked at first): to the goal, or to
   * the cell nearest it the search reached. Its first Mobs.RouteCells cells are kept as the mob's
   * route. False if there is nowhere nearer the goal to go than where it stands.
   */
  private def findWay(c: MobCamp, m: MobState, x: Int, y: Int, gx: Int, gy: Int): Boolean = {
    search += 1
    if (search == Int.MaxValue) { java.util.Arrays.fill(seenIn, 0); search = 1 }
    val r = Mobs.SearchCells
    val x0 = x - r
    val y0 = y - r
    val start = r * window + r
    val limitSq = roamSq(c, x, y)
    seenIn(start) = search
    queue(0) = start
    var head = 0
    var tail = 1
    var best = start
    var bestSq = (gx - x).toLong * (gx - x) + (gy - y).toLong * (gy - y)
    var found = false
    while (head < tail && !found) {
      val cell = queue(head)
      head += 1
      val cx = x0 + cell % window
      val cy = y0 + cell / window
      var d = 0
      while (d < 8 && !found) {
        val nx = cx + Mobs.StepX(d)
        val ny = cy + Mobs.StepY(d)
        val wx = nx - x0
        val wy = ny - y0
        if (wx >= 0 && wy >= 0 && wx < window && wy < window) {
          val n = wy * window + wx
          if (seenIn(n) != search && world.canStep(cx, cy, Mobs.StepX(d), Mobs.StepY(d)) && mayStand(c, m, nx, ny, limitSq)) {
            seenIn(n) = search
            cameBy(n) = d.toByte
            queue(tail) = n
            tail += 1
            val sq = (gx - nx).toLong * (gx - nx) + (gy - ny).toLong * (gy - ny)
            if (sq < bestSq) { bestSq = sq; best = n }
            if (nx == gx && ny == gy) found = true
          }
        }
        d += 1
      }
    }
    if (best == start) { m.clearRoute(); return false }
    // Back from the best cell to the mob's own, then the first of them forward
    var length = 0
    var cell = best
    while (cell != start) {
      length += 1
      val d = cameBy(cell)
      cell -= Mobs.StepY(d) * window + Mobs.StepX(d)
    }
    cell = best
    var i = length - 1
    while (cell != start) {
      if (i < Mobs.RouteCells) m.route(i) = ((y0 + cell / window) << 16) | (x0 + cell % window)
      val d = cameBy(cell)
      cell -= Mobs.StepY(d) * window + Mobs.StepX(d)
      i -= 1
    }
    m.routeLength = Math.min(length, Mobs.RouteCells)
    m.routeNext = 0
    m.routeGoalX = gx
    m.routeGoalY = gy
    m.routeFromX = x
    m.routeFromY = y
    true
  }
}

object Mobs {
  /** How far apart a camp's mobs live, cell from cell along the longer way, where its disc has room
    * (Mobs.homesOf; down to two where it hasn't, as round a chest). Two had a camp of five huddled. */
  private[server] val HomesApart: Int = 4
  /** How often a started world's mobs are run (the "mobs" clock): a step goes out within this of
    * when it falls due. */
  private[server] val StepMs: Long = 10L
  /** How often they look round: who is near each camp, who each is after, a blow, the dead back. */
  private[server] val ThinkMs: Long = 100L
  /** A mob turning on someone strikes no sooner than this after. */
  private[server] val FirstBlowMs: Int = 400
  /** With nobody to go after, a mob mends this share of its health every MendEveryMs. */
  private[server] val MendShare: Float = 0.05f
  private[server] val MendEveryMs: Long = 500L
  /** A stroll's pauses: up to this long, and a third of it at the least after one. */
  private[server] val StrollPauseMs: Int = 4500
  /** Someone this much nearer (their distance squared against the target's) takes a target's place. */
  private[server] val SwitchShare: Float = 0.36f
  /** How far ahead the straight way to a goal is looked along. */
  private[server] val StraightCells: Int = 12
  /** How far each way round a mob a way is searched for, and how much of one is kept. */
  private[server] val SearchCells: Int = 14
  private[server] val RouteCells: Int = 20
  /** A route is kept while its goal has moved no further than this. */
  private[server] val GoalDrift: Int = 2
  /** After a search that found nowhere to go, how long before another. */
  private[server] val NoWayMs: Long = 400L

  /** How far across a square of the grid the camps are kept by for the look round is: a looker's reach
    * (Mob.WakeCells each way) is no more than two of them across, so four squares at the most. */
  private[server] val BucketCells: Int = 2 * Mob.WakeCells + 1

  private[game] val Nowhere: Int = Int.MinValue
  /** How far a wave of an adventure's looks for whoever to go after: anywhere (its hall). */
  private[game] val Anywhere: Float = 100000f
  private[game] val MarchSq: Long = Adventure.MarchCells.toLong * Adventure.MarchCells
  private[game] val NoCamps: Array[MobCamp] = Array.empty
  private[game] val WakeSq: Int = Mob.WakeCells * Mob.WakeCells
  private[game] val LeashSq: Int = Mob.LeashCells * Mob.LeashCells
  private[game] val ChaseSq: Int = Mob.ChaseCells * Mob.ChaseCells
  // A mob stands no further from its camp's middle than a step past where it gives up a chase
  private[game] val RoamSq: Int = (Mob.ChaseCells + 2) * (Mob.ChaseCells + 2)

  // The eight steps, the four straight ones first
  private[game] val StepX: Array[Int] = Array(1, -1, 0, 0, 1, 1, -1, -1)
  private[game] val StepY: Array[Int] = Array(0, 0, 1, -1, 1, -1, 1, -1)
}
