package com.gridgame.server.game

import com.gridgame.common.GameClock
import com.gridgame.common.model._

import java.util.UUID

/** Someone nobody plays walking with a player of a world that doesn't end (Companions): a traveller being
  * taken home (Escorts' EscortState) or a hireling (Hires' HireState). The player they are in the match, whose
  * they are, the look they wear, and what they are doing. The flags marked volatile are anyone's; the rest is
  * the mobs' clock's own. */
private[server] abstract class Companion(val owner: UUID, val player: Player, val kind: CharacterDef) {
  /** What they strike with (their look's primary), how far off that lands, and how near they come. */
  val blow: ProjectileDef = ProjectileDef.get(kind.primaryProjectileType)
  val reach: Float = Townsfolk.reachOf(blow)
  val standOff: Float = Townsfolk.standOffCells(kind)

  /** Out of the world: nothing more is done about them. */
  @volatile var gone = false
  /** Fallen with their player, who died: dead until they are back, the two together. */
  @volatile var down = false
  /** When they fell of their own (0: they haven't). */
  @volatile var fellAt = 0L
  /** The last mob in a fight with them or their player (striking either, or struck by either), and when:
    * told of by whatever thread the blow landed on. */
  @volatile var foe: Player = _
  @volatile var foeAt = 0L

  /** Who they are after, and where they stood at the last look (to aim where they are going). */
  var target: Player = _
  var targetSeenX = 0
  var targetSeenY = 0
  /** When their last step fell due (Movement.nextStepFrom), and when they last struck. */
  var lastStep = 0L
  var struckAt = 0L
  /** How many of their intervals the step they just took takes (Movement.intervalsFor: two across the
    * screen). */
  var stepIntervals = 1
  /** Since when they have been further from their player than they follow from without coming nearer,
    * and the nearest they came meanwhile. */
  var behindSince = 0L
  var behindBest: Float = Float.MaxValue

  // The way they are following round whatever is between them and where they are going: the cells from
  // their next step on, each y * 65536 + x, what they were found for, and the cell the next follows from
  val route = new Array[Int](Companions.RouteCells)
  var routeLength = 0
  var routeNext = 0
  var routeGoalX = 0
  var routeGoalY = 0
  var routeFromX: Int = Companions.Nowhere
  var routeFromY = 0
  /** When a way was last looked for, and when none was found: none is looked for again for a moment. */
  var searchedAt = 0L
  var noWayAt = 0L
  /** Whether the step last refused them was refused for another of their player's companions on it. */
  var fellowInTheWay = false

  def clearRoute(): Unit = { routeLength = 0; routeNext = 0; routeFromX = Companions.Nowhere }

  /** Walking with their player still: not gone, fallen or down (nor, a traveller, home). */
  def walking: Boolean = !gone && fellAt == 0L && !down

  /** How many times as often as their look walks they step now (Companions.companionStepMs): a traveller's
    * Escort.Pace, whatever they do; a hireling's own (HireState). */
  def stepPace: Double = Escort.Pace
}

/**
 * How someone nobody plays walks with a player of a world that doesn't end, and fights beside them: the
 * travellers taken home on an escort (Escorts) and the hirelings (Hires) alike, each a `Player` of the match
 * with a mob's id. What is the same for both is here; who each goes after, and what becomes of them, is
 * theirs.
 *
 *  - **They follow their player**, to within Escort.FollowCells, at Escort.Pace times their look's walk (a
 *    hireling after anyone at their look's own: `Companion.stepPace`), round whatever is between (TownWays, a box of the ground round them, moved to
 *    them for each search, its cells capped a search, a step of the clock and a look for all of a world's
 *    companions together); further than Escort.CatchUpCells from them, or no nearer in Escort.StuckMs, they are
 *    put down beside them (`catchUp`): whoever blinked across water hasn't lost them.
 *  - **One player's companions keep apart**: none steps onto, or is put down on, a cell another of that
 *    player's stands on (`fellowOn`: their traveller and their hirelings, a party of up to six), so a party
 *    walking with someone is so many people and never one drawn over another. A step a fellow stands in the
 *    way of is waited out, the way kept: within Companions.FellowWaitCells of their player, they have come as
 *    near as they need, and no way round them is looked for.
 *  - **They go after whoever their own rules pick** (`engage`): the nearest, switching to another only for
 *    one a good deal nearer (Mobs.SwitchShare), their first blow a moment after they turn on it; walking to
 *    where they strike from, striking with their look's primary every so often once near enough with nothing
 *    solid between, aimed where it is going (`companionStrike`).
 *  - **A step of theirs, or their being put down, is told under their own lock**, as their going is: a step
 *    taken on the mobs' clock as their player leaves on another thread is told before the PLAYER_LEAVE or not
 *    at all, never after it, where it would bring them back on whoever's screen it reached.
 *
 * All of it runs on the mobs' clock (Mobs.tickMobs calls `tickCompanions`, which runs the travellers' and the
 * hirelings' turns).
 */
trait Companions { this: GameInstance =>
  // The search every companion finds their way by, moved round whoever is searching: the clock's own
  private lazy val companionWays = new TownWays(0, 0, 2 * Companions.SearchReach + 1, 2 * Companions.SearchReach + 1)
  // How many cells their ways looked at since the last look round, and in this step: no more than
  // Companions.LookBudget and StepBudget, so a crowd of them finding their ways is spread over the steps
  private var companionSearched = 0
  private var companionSearchedThisStep = 0
  // Scratch for a look round: whom a companion should be after, as it is found
  private var foundFoe: Player = _
  private var foundFoeSq = 0f

  /** One pass on the mobs' clock (Mobs.tickMobs): the travellers walking with someone, then the hirelings,
    * their searches for a way sharing one budget. */
  private[game] def tickCompanions(now: Long, look: Boolean): Unit = {
    if (look) companionSearched = 0
    companionSearchedThisStep = 0
    tickEscorts(now, look)
    tickHires(now, look)
    // (and an ask of a party the world's own bots answer: Fellows)
    if (look) tickFellows(now)
  }

  // ── Who they go after ──────────────────────────────────────────────────

  /** A look round begins: nobody found to go after yet. */
  private[game] def beginLooking(): Unit = { foundFoe = null; foundFoeSq = Float.MaxValue }

  /** `m` is someone `c` may go after: kept if they are the nearest yet. */
  private[game] def considerFoe(c: Companion, m: Player): Unit = {
    if (m.isDead) return
    val sq = sqBetween(c.player.getPosition, m.getPosition)
    if (sq < foundFoeSq) { foundFoeSq = sq; foundFoe = m }
  }

  /** The nearest found since `beginLooking`, or null; the look is over. */
  private[game] def nearestFound(): Player = {
    val n = foundFoe
    foundFoe = null
    n
  }

  /** Is `m` alive, in the world as it was, and within `cells` of (x, y)? */
  private[game] def foeWithin(m: Player, x: Int, y: Int, cells: Int): Boolean = {
    if (m.isDead || (registry.get(m.getId) ne m)) return false
    val at = m.getPosition
    val dx = at.getX - x
    val dy = at.getY - y
    dx * dx + dy * dy <= cells * cells
  }

  /**
   * After a look round: `c` goes after `near` (the nearest their rules found, or null) if they are after
   * nobody, or `near` is a good deal nearer than whoever they are after; and strikes at whoever they are after.
   * With nobody to go after, they follow `owner` (`far` cells off), put down beside them if they have been
   * behind and no nearer for Escort.StuckMs. `had` is whoever they were after as the look began.
   */
  private[game] def engage(c: Companion, owner: Player, had: Player, near: Player, far: Float, everyMs: Int, now: Long): Unit = {
    val pos = c.player.getPosition
    if (near != null && (near ne c.target) &&
        (c.target == null || sqBetween(pos, near.getPosition) < Mobs.SwitchShare * sqBetween(pos, c.target.getPosition))) {
      // Their first blow no sooner than a moment after they turn on it
      if (c.target == null) c.struckAt = Math.max(c.struckAt, now - everyMs + Mobs.FirstBlowMs)
      c.target = near
      val ta = near.getPosition
      c.targetSeenX = ta.getX
      c.targetSeenY = ta.getY
      c.clearRoute()
    }
    if (c.target != null) {
      c.behindSince = 0L
      companionStrike(c, everyMs, now)
      val ta = c.target.getPosition
      c.targetSeenX = ta.getX
      c.targetSeenY = ta.getY
      return
    }
    if (had != null) c.clearRoute()

    // Following: further than they follow from and no nearer in a while, stuck behind something
    if (far > Escort.FollowCells + 1.5f) {
      if (c.behindSince == 0L || far < c.behindBest - 1f) { c.behindSince = now; c.behindBest = far }
      else if (now - c.behindSince >= Escort.StuckMs) catchUp(c, owner)
    } else {
      c.behindSince = 0L
      c.behindBest = Float.MaxValue
    }
  }

  /** Nothing to do this look (down, dead, their player dead or on their way through a gate): after nobody,
    * no way kept. */
  private[game] def standDown(c: Companion): Unit = {
    c.target = null
    c.clearRoute()
    c.behindSince = 0L
  }

  private def sqBetween(a: Position, b: Position): Float = {
    val dx = (a.getX - b.getX).toFloat
    val dy = (a.getY - b.getY).toFloat
    dx * dx + dy * dy
  }

  /** How far `c` stands from their player `owner`, in cells. */
  private[game] def cellsFromOwner(c: Companion, owner: Player): Float = {
    val pos = c.player.getPosition
    val at = owner.getPosition
    val dx = (at.getX - pos.getX).toFloat
    val dy = (at.getY - pos.getY).toFloat
    Math.sqrt(dx * dx + dy * dy).toFloat
  }

  // ── Where they stand ───────────────────────────────────────────────────

  /** The open cell nearest (x, y), within Companions.SpotCells, that a companion may stand on: none of a
    * gate's pads, and neither `avoid`'s (their player's) nor one that another of `owner`'s companions stands on
    * unless there is nowhere else. Null for none at all. */
  private[game] def companionSpotNear(x: Int, y: Int, avoid: Position, owner: java.util.UUID = null): Position = {
    def free(cx: Int, cy: Int): Boolean = world.isWalkable(cx, cy) && world.gateAt(cx, cy) == null
    def notAvoided(cx: Int, cy: Int): Boolean =
      (avoid == null || cx != avoid.getX || cy != avoid.getY) && (owner == null || !fellowOn(owner, null, cx, cy))
    if (free(x, y) && notAvoided(x, y)) return new Position(x, y)
    var r = 1
    while (r <= Companions.SpotCells) {
      var best: Position = null
      var bestSq = Int.MaxValue
      var dy = -r
      while (dy <= r) {
        var dx = -r
        while (dx <= r) {
          if (Math.max(Math.abs(dx), Math.abs(dy)) == r) {
            val cx = x + dx
            val cy = y + dy
            val sq = dx * dx + dy * dy
            if (sq < bestSq && free(cx, cy) && notAvoided(cx, cy)) { best = new Position(cx, cy); bestSq = sq }
          }
          dx += 1
        }
        dy += 1
      }
      if (best != null) return best
      r += 1
    }
    if (free(x, y)) new Position(x, y) else null
  }

  /** Where `c`, fallen with their player, comes back (Lives.respawn): beside their player. */
  private[game] def companionHome(c: Companion): Position = {
    val owner = registry.get(c.owner)
    val at = if (owner != null) owner.getPosition else c.player.getPosition
    val spot = companionSpotNear(at.getX, at.getY, avoid = at, owner = c.owner)
    if (spot != null) spot else at
  }

  /** Does another of `owner`'s companions than `except` (their traveller, their hirelings) stand alive on
    * (x, y)? Allocates nothing. */
  private[game] def fellowOn(owner: java.util.UUID, except: Companion, x: Int, y: Int): Boolean =
    hireStandsOn(owner, except, x, y) || escortStandsOn(owner, except, x, y)

  /** Put down beside their player: whoever went where they couldn't follow hasn't lost them. */
  private[game] def catchUp(c: Companion, owner: Player): Unit = {
    val at = owner.getPosition
    val spot = companionSpotNear(at.getX, at.getY, avoid = at, owner = c.owner)
    c.target = null
    c.clearRoute()
    c.behindSince = 0L
    c.behindBest = Float.MaxValue
    if (spot == null) return
    val p = c.player
    p.synchronized {
      if (!c.gone && !p.isDead) {
        placeByServer(p, spot)
        broadcastToInstance(stateUpdate(p))
      }
    }
  }

  /** Has `c` taken or dealt damage so lately that a gate won't let their player through (Crossing.FightMs)?
    * A fight of theirs is their player's. */
  private[game] def companionInAFight(c: Companion, now: Long): Boolean =
    c != null && c.walking && !c.player.isDead && Crossing.inAFight(c.player.getLastFoughtAt, now)

  /** `c` falls with their player, who died (dead, and nothing of what they are about lost), to come back
    * beside them as they come back. */
  private[game] def fallWith(c: Companion): Unit = {
    if (c == null || !c.walking) return
    c.down = true
    val p = c.player
    p.synchronized {
      if (!c.gone && !p.isDead) {
        p.setHealth(0)
        broadcastToInstance(stateUpdate(p))
      }
    }
  }

  /** `c`'s player is back (Lives.respawn): whoever fell with them is back beside them, whole. */
  private[game] def backWith(c: Companion): Unit = {
    if (c == null || c.gone || !c.down) return
    respawn(c.player.getId)
    c.down = false
  }

  // ── Striking ───────────────────────────────────────────────────────────

  /**
   * Their blow at whoever they are after, if they are in reach, nothing solid is between them, their wait
   * since the last (`everyMs`) is over and nothing holds them. Aimed where they will be when the blow lands, as
   * a town's people aim theirs (Towns.strike). Striking ends an arrival's safety, as a player's act does.
   */
  private[game] def companionStrike(c: Companion, everyMs: Int, now: Long): Unit = {
    val p = c.player
    if (now - c.struckAt < everyMs) return
    if (p.isFrozen || p.isStunned || p.isAirborne) return
    val from = p.getPosition
    val to = c.target.getPosition
    val dx = (to.getX - from.getX).toFloat
    val dy = (to.getY - from.getY).toFloat
    val dist = Math.sqrt(dx * dx + dy * dy).toFloat
    if (dist > c.reach || !clearShotFor(from.getX, from.getY, to.getX, to.getY, c.blow)) return
    c.struckAt = now
    var ax = dx
    var ay = dy
    val perTick = c.blow.effectiveSpeed(0)
    if (perTick > 0f && dist > 2f) {
      val looks = (dist / perTick) * com.gridgame.common.Constants.PROJECTILE_SPEED_MS / Mobs.ThinkMs.toFloat
      val lead = Math.min(looks, Towns.LeadLooks)
      ax += (to.getX - c.targetSeenX) * lead
      ay += (to.getY - c.targetSeenY) * lead
    }
    val aim = Math.sqrt(ax * ax + ay * ay).toFloat
    val (ndx, ndy) = if (aim < 0.01f) (1f, 0f) else (ax / aim, ay / aim)
    if (aim >= 0.01f) p.setDirection(Direction.fromMovement(Math.round(ndx), Math.round(ndy)))
    p.endSafety()
    val projectile = projectileManager.spawnProjectile(p.getId, from.getX, from.getY, ndx, ndy, p.getColorRGB, 0,
      c.kind.primaryProjectileType)
    if (projectile != null) broadcastProjectileSpawn(projectile)
  }

  /** Would this blow fly from one cell to the other with nothing in its way that stops a shot? Walked in
    * the half-cell steps a projectile flies in, as the mobs and a town's people judge theirs. */
  private[game] def clearShotFor(fromX: Int, fromY: Int, toX: Int, toY: Int, blow: ProjectileDef): Boolean = {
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

  /** How long one waits between two steps: `stepPace` times as often as their character walks (Escort.Pace, or
    * a hireling after anyone their look's own walk; Movement: a slow lengthens it as it does a player's). */
  private[server] def companionStepMs(c: Companion): Long = {
    val p = c.player
    val pace = Movement.stepIntervalMs(Math.max(1f, c.kind.moveSpeed), charging = false, chargeLevel = 0,
      phased = p.isPhased, speedBoost = p.hasSpeedBoost, slowed = p.isSlowed, slowMultiplier = p.getSlowMultiplier)
    Math.max(1L, Math.round(pace / c.stepPace))
  }

  /** The steps of one's that have fallen due by `now`, counted from when the last fell due, as a mob's
    * are: two at once at the most. Held, dead, fallen, down or home, they take none and save none up. A
    * step straight across the screen takes two intervals, as their player's does (Movement.intervalsFor). */
  private[game] def takeCompanionSteps(c: Companion, now: Long): Unit = {
    val p = c.player
    if (!c.walking || p.isDead || p.isFrozen || p.isRooted || p.isStunned || p.isAirborne) { c.lastStep = now; return }
    val every = companionStepMs(c)
    var due = c.lastStep
    var steps = 0
    while (steps < 2 && now - due >= every) {
      c.stepIntervals = 1
      companionStep(c, now)
      due = Movement.nextStepFrom(due + every * c.stepIntervals, now, Mobs.ThinkMs)
      steps += 1
    }
    c.lastStep = due
  }

  /** One step: at whoever they are after, until as near as they strike from with nothing solid between;
    * or after their player, until within Escort.FollowCells of them (or within Companions.FellowWaitCells,
    * another of theirs in the way). */
  private def companionStep(c: Companion, now: Long): Unit = {
    val owner = registry.get(c.owner)
    if (owner == null || owner.isDead) return
    val pos = c.player.getPosition
    val x = pos.getX
    val y = pos.getY
    if (c.target != null) {
      val tp = c.target.getPosition
      val dx = (tp.getX - x).toFloat
      val dy = (tp.getY - y).toFloat
      val near = dx * dx + dy * dy <= c.standOff * c.standOff
      if (!(near && clearShotFor(x, y, tp.getX, tp.getY, c.blow))) walkToward(c, tp.getX, tp.getY, now, waitNear = false)
    } else {
      val at = owner.getPosition
      val dx = (at.getX - x).toFloat
      val dy = (at.getY - y).toFloat
      val sq = dx * dx + dy * dy
      if (sq > Escort.FollowCells * Escort.FollowCells)
        walkToward(c, at.getX, at.getY, now, waitNear = sq <= Companions.FellowWaitCells * Companions.FellowWaitCells)
    }
  }

  /**
   * A step toward (gx, gy): straight at it while the straight way is open, else along a way round what is
   * in it (TownWays, a box round them), kept until the goal has moved too far from where it led, they are
   * moved off it, or something new stands in it; another of their player's companions in the way is waited
   * out, the way kept. `waitNear`: near enough their player that, with the straight way open and only another
   * of theirs in it, they wait where they are and look for no way round. Returns whether they stepped.
   */
  private def walkToward(c: Companion, gx: Int, gy: Int, now: Long, waitNear: Boolean): Boolean = {
    val pos = c.player.getPosition
    val x = pos.getX
    val y = pos.getY
    if (x == gx && y == gy) return false
    c.fellowInTheWay = false
    if (straightOpenFor(x, y, gx, gy)) {
      c.clearRoute()
      if (stepStraightFor(c, pos, gx - x, gy - y)) return true
      if (waitNear && c.fellowInTheWay) return false
    }
    val drift = Math.max(Companions.GoalDrift, (Math.abs(gx - x) + Math.abs(gy - y)) / 4)
    val onRoute = c.routeNext < c.routeLength && c.routeFromX == x && c.routeFromY == y &&
      Math.abs(c.routeGoalX - gx) <= drift && Math.abs(c.routeGoalY - gy) <= drift
    if (!onRoute) {
      if (now - c.noWayAt < Companions.NoWayMs || now - c.searchedAt < Companions.SearchEveryMs ||
          companionSearched >= Companions.LookBudget || companionSearchedThisStep >= Companions.StepBudget) return false
      c.searchedAt = now
      if (!findWay(c, x, y, gx, gy)) { c.noWayAt = now; return false }
    }
    val next = c.route(c.routeNext)
    val nx = next & 0xFFFF
    val ny = next >>> 16
    c.fellowInTheWay = false
    if (tryCompanionStep(c, pos, nx - x, ny - y)) {
      c.routeNext += 1
      c.routeFromX = nx
      c.routeFromY = ny
      true
    } else {
      // (Another of theirs on the next cell: waited out, the way kept, as they will move or the goal will)
      if (!c.fellowInTheWay) c.clearRoute()
      false
    }
  }

  /** Is the straight way from (x, y) toward (gx, gy) open, for Mobs.StraightCells of it or as far as the
    * goal: every cell of it one to stand on, no wall's corner cut, no gate's pad on it? */
  private def straightOpenFor(x: Int, y: Int, gx: Int, gy: Int): Boolean = {
    var cx = x
    var cy = y
    var n = 0
    while ((cx != gx || cy != gy) && n < Mobs.StraightCells) {
      val sx = Integer.signum(gx - cx)
      val sy = Integer.signum(gy - cy)
      if (!world.canStep(cx, cy, sx, sy) || world.gateAt(cx + sx, cy + sy) != null) return false
      cx += sx
      cy += sy
      n += 1
    }
    true
  }

  /** Straight at (dx, dy) away: the diagonal, else the longer axis, else the shorter. */
  private def stepStraightFor(c: Companion, pos: Position, dx: Int, dy: Int): Boolean = {
    val sx = Integer.signum(dx)
    val sy = Integer.signum(dy)
    if (sx != 0 && sy != 0 && tryCompanionStep(c, pos, sx, sy)) return true
    if (Math.abs(dx) >= Math.abs(dy)) (sx != 0 && tryCompanionStep(c, pos, sx, 0)) || (sy != 0 && tryCompanionStep(c, pos, 0, sy))
    else (sy != 0 && tryCompanionStep(c, pos, 0, sy)) || (sx != 0 && tryCompanionStep(c, pos, sx, 0))
  }

  /** The step (dx, dy) from `pos`, if it may be taken (no wall's corner cut, onto no gate's pad: a
    * companion crosses only with their player, carried), it is onto neither their player, whoever they are
    * after nor another of their player's companions (`fellowInTheWay` says it was that), and they are still
    * where they were found (a push or a pull from the projectile tick's thread moves them under their own
    * lock: PlayerSync). */
  private def tryCompanionStep(c: Companion, pos: Position, dx: Int, dy: Int): Boolean = {
    val nx = pos.getX + dx
    val ny = pos.getY + dy
    if (!world.canStep(pos.getX, pos.getY, dx, dy) || world.gateAt(nx, ny) != null) return false
    val owner = registry.get(c.owner)
    if (owner != null) {
      val op = owner.getPosition
      if (op.getX == nx && op.getY == ny) return false
    }
    if (c.target != null) {
      val tp = c.target.getPosition
      if (tp.getX == nx && tp.getY == ny) return false
    }
    if (fellowOn(c.owner, c, nx, ny)) { c.fellowInTheWay = true; return false }
    val p = c.player
    // Told under their lock, as their going is: never after it
    p.synchronized {
      if ((p.getPosition ne pos) || p.isDead || c.gone) false
      else {
        p.setPosition(new Position(nx, ny))
        p.setDirection(Direction.fromMovement(dx, dy))
        c.stepIntervals = Movement.intervalsFor(dx, dy)
        broadcastToInstance(stateUpdate(p))
        true
      }
    }
  }

  /** The way from (x, y) to (gx, gy) round whatever is between, over a box of the ground round them
    * (TownWays): to the goal, or to the cell nearest it the search reached. Kept as their route. False
    * if there is nowhere nearer the goal to go than where they stand. */
  private def findWay(c: Companion, x: Int, y: Int, gx: Int, gy: Int): Boolean = {
    val ways = companionWays
    ways.moveTo(x - Companions.SearchReach, y - Companions.SearchReach)
    val length = ways.find(x, y, gx, gy, Companions.SearchCells, c.route, new TownWays.Ground {
      def open(fromX: Int, fromY: Int, dx: Int, dy: Int): Boolean =
        world.canStep(fromX, fromY, dx, dy) && world.gateAt(fromX + dx, fromY + dy) == null
    })
    companionSearched += ways.searched
    companionSearchedThisStep += ways.searched
    if (length == 0) { c.clearRoute(); return false }
    c.routeLength = length
    c.routeNext = 0
    c.routeGoalX = gx
    c.routeGoalY = gy
    c.routeFromX = x
    c.routeFromY = y
    true
  }

  /**
   * Out of the world: out of the registry, and whoever saw them told they have gone. Once (`forget`, which
   * takes them out of their keeper's tables, only the first time). Under their own lock, as a step of theirs
   * is told: a step taken on the mobs' clock as their player leaves on another thread is told before their
   * going or not at all, never after it, where it would bring them back on whoever's screen it reached.
   * Whether this was the first time.
   */
  private[game] def companionGone(c: Companion)(forget: => Unit): Boolean = {
    val p = c.player
    p.synchronized {
      if (c.gone) false
      else {
        c.gone = true
        forget
        registry.remove(p.getId)
        broadcastToInstance(new com.gridgame.common.protocol.PlayerLeavePacket(outbox.nextSeq(), p.getId))
        true
      }
    }
  }

  /** A new companion, stood at `spot`, told to whoever is in sight: the registry's from now. */
  private[game] def companionAppears(p: Player): Unit = {
    registry.add(p)
    val spot = p.getPosition
    broadcastToInstance(new com.gridgame.common.protocol.PlayerJoinPacket(outbox.nextSeq(), p.getId, spot, p.getColorRGB,
      p.getName, p.getHealth, p.getCharacterId, p.getTeamId))
  }

  /** `c` starts walking now. */
  private[game] def startsWalking(c: Companion): Unit = c.lastStep = GameClock.now()
}

object Companions {
  /** How far each way round a companion their way is searched for (a box twice this and one across),
    * and how many of its cells one search looks at, at the most: they follow someone within
    * Escort.CatchUpCells, so a way round what is between is a short one. */
  private[server] val SearchReach: Int = 40
  private[server] val SearchCells: Int = 4000
  /** How many cells all of a world's companions' searches look at between two looks round, at the most,
    * and in one step of the clock: a crowd of them finding their ways is spread over the steps. */
  private[server] val LookBudget: Int = 20000
  private[server] val StepBudget: Int = 4000
  /** How much of a way is kept. */
  private[server] val RouteCells: Int = 160
  /** A route is kept while its goal has moved no further than this (and a quarter of how far off it is). */
  private[server] val GoalDrift: Int = 2
  /** After a search that found nowhere to go, how long before another; and how long between any two of one's. */
  private[server] val NoWayMs: Long = 600L
  private[server] val SearchEveryMs: Long = 150L
  /** How far from where they are to stand a companion is looked for a cell they may stand on. */
  private[server] val SpotCells: Int = 4
  /** Following, this near their player with only another of theirs in the straight way, they have come near
    * enough: they wait, and look for no way round (a party of six stands about its hirer, not in a queue
    * searching). Short of where Companions.engage counts them behind (Escort.FollowCells and a cell and a
    * half), so a party gathered round someone never has one put down beside them for standing back. */
  private[server] val FellowWaitCells: Float = Escort.FollowCells + 1.5f

  private[game] val Nowhere: Int = Int.MinValue
}
