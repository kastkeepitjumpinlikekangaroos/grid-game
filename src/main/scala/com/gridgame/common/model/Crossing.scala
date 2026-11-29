package com.gridgame.common.model

/**
 * The rules of a gate between two zones of the MMO's world (design/mmo.md, *Crossing*), which both ends
 * keep: the server holds a player to them (server/game `Crossings`), the client predicts and draws by
 * them (client/game `ZoneChange`).
 *
 * A step from a cell off every pad onto a gate's pad is the crossing: the player leaves the zone there
 * and then, for the gate's pair in the zone across the line. Two rules keep a gate from being a way out
 * of a lost fight or a place to wait for whoever comes through (the owner's defaults,
 * plans/mmo-scale-0-overview.md, *Decisions*, 2): a pad is a wall to anyone who took or dealt damage in
 * the last [[FightMs]], and an arrival can't be hurt, nor hurt anyone, for [[SafeMs]] or until they act.
 */
object Crossing {
  /** Nobody crosses within this long of taking or dealing damage. */
  val FightMs = 3000L

  /** An arrival is safe this long, unless they act first (fire, cast, throw a trap, use an item, R). */
  val SafeMs = 2000L

  /** No fence goes up on a gate's pad or within this many cells of one (WorldData.nearAPad): a building's
    * door is three cells wide, and one fence across it, which in a world that doesn't end never comes
    * down, would shut whoever is inside in until the zone closed (design/mmo.md, *Shops*). */
  val FenceClearCells = 2

  /** How near a gate the client loads the zone across it, on a thread of its own, so that crossing
    * waits for nothing of the map's. */
  val LoadAheadCells = 40

  /** The gate a step from (fromX, fromY) to (toX, toY) crosses by: onto its pad from a cell on none.
    * Null for any other step, a step along a pad among them. Allocates nothing. */
  def onto(world: WorldData, fromX: Int, fromY: Int, toX: Int, toY: Int): Gate = {
    val gate = world.gateAt(toX, toY)
    if (gate != null && world.gateAt(fromX, fromY) == null) gate else null
  }

  /** Was someone who last took or dealt damage at `lastFoughtAt` (0: never) still in that fight at
    * `now`? To the millisecond: at `FightMs` after it, they may cross. */
  def inAFight(lastFoughtAt: Long, now: Long): Boolean = lastFoughtAt > 0L && now - lastFoughtAt < FightMs

  /** How far (x, y) is from the nearest cell of the gate's pad, in cells (0 on it). */
  def cellsFrom(gate: Gate, x: Double, y: Double): Double = {
    val dx = Math.max(0.0, Math.max(gate.padX - x, x - (gate.padX + gate.padWidth - 1)))
    val dy = Math.max(0.0, Math.max(gate.padY - y, y - (gate.padY + gate.padHeight - 1)))
    Math.sqrt(dx * dx + dy * dy)
  }
}
