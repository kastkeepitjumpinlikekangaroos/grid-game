package com.gridgame.client.render

import com.gridgame.common.model.{Escort, Gate, QuestDef, QuestLog, QuestState, WorldData}

/**
 * Where the zone's map (hud/ZoneMapPainter: what Tab holds up in the MMO's world) lies in its card, and
 * where on it a cell is: the map laid as the match lays it, a diamond with cell (0, 0) at its top, so up on
 * the map is up on the screen, as large as the card has room for and never more than [[MostPerCell]] units
 * a cell (a building's inside, a few dozen cells, would fill the card a cell the size of a hand). No GL:
 * `ZoneMapLayoutTest`.
 */
private[render] final class ZoneMapLayout {
  /** Half a cell's diamond across, in the window's units: a cell's diamond is `2k` across and `k` down. */
  var k = 1f
  /** Where the map's top corner (the outer corner of cell (0, 0)) lies. */
  var ox = 0f
  var oy = 0f

  /** Lay a map `mapW` x `mapH` cells into the box (x, y, w, h), centred in it. */
  def fit(mapW: Int, mapH: Int, x: Float, y: Float, w: Float, h: Float): Unit = {
    val span = Math.max(1, mapW + mapH).toFloat
    k = Math.min(ZoneMapLayout.MostPerCell, Math.min(w / span, 2f * h / span))
    ox = x + w / 2f - (mapW - mapH) * k / 2f
    oy = y + h / 2f - span * k / 4f
  }

  /** Where the middle of cell (cx, cy) is: a position as the game keeps one (a cell's x is its middle). */
  def sx(cx: Double, cy: Double): Float = (ox + (cx - cy) * k).toFloat
  def sy(cx: Double, cy: Double): Float = (oy + (cx + cy + 1.0) * k * 0.5).toFloat

  /** Where a corner of the cells is, (u, v) along the cells' edges: (0, 0) the map's top corner. */
  def cornerX(u: Double, v: Double): Float = (ox + (u - v) * k).toFloat
  def cornerY(u: Double, v: Double): Float = (oy + (u + v) * k * 0.5).toFloat
}

private[render] object ZoneMapLayout {
  final val MostPerCell = 12f

  /** The way across the screen out of a zone through a gate on each side of it, a unit long (0 west,
    * 1 east, 2 north, 3 south: a cell to the west is up the screen and to its left). */
  val OutX: Array[Float] = { val d = (1.0 / Math.sqrt(1.25)).toFloat; Array(-d, d, d, -d) }
  val OutY: Array[Float] = { val d = (0.5 / Math.sqrt(1.25)).toFloat; Array(-d, d, -d, d) }

  /** Which side of the zone's own ground a gate's pad lies against: 0 west, 1 east, 2 north, 3 south, -1
    * none (a building's door, or a pad against no edge). */
  def sideOf(world: WorldData, g: Gate): Int =
    if (g.door) -1
    else if (g.padX == world.playX) 0
    else if (g.padX + g.padWidth == world.playX + world.playWidth) 1
    else if (g.padY == world.playY) 2
    else if (g.padY + g.padHeight == world.playY + world.playHeight) 3
    else -1

  /** Does a quest of ours still want the mob with this character id killed: taken, and not every kill made. */
  def wanted(mob: Byte, log: QuestLog): Boolean = {
    val quests = QuestDef.countingKillsOf(mob)
    var i = 0
    while (i < quests.length) {
      val q = quests(i)
      if (log.state(q.id) == QuestState.Active && !log.isReady(q)) return true
      i += 1
    }
    false
  }

  /** The camps no quest of ours wants are drawn within this many cells of us (a screen or two: what is about to be
    * met), wholly within [[NearFullCells]] and fading out from there to nothing (design/mmo.md, *The zone's map*). */
  final val NearCells = 100.0
  final val NearFullCells = 60.0
  /** How many of the camps a quest of ours wants beat on the map: the nearest to us. */
  final val BeatNearest = 3

  /** How strongly a camp no quest of ours wants is drawn, (dx, dy) cells from us: wholly near us, fading out, and
    * not at all past [[NearCells]]. */
  def nearAlpha(dx: Double, dy: Double): Float = {
    val d = Math.sqrt(dx * dx + dy * dy)
    if (d <= NearFullCells) 1f else if (d >= NearCells) 0f else (1f - (d - NearFullCells) / (NearCells - NearFullCells)).toFloat
  }

  /** The camps a quest of ours wants (`wanted`) nearest (ux, uy), nearest first, into `into` (as many as it holds),
    * how far each is (squared) into `dist`: how many. Not placed (in neither zone, or before the server has put us
    * anywhere), the first of them. Allocates nothing. */
  def nearestWanted(campX: Array[Int], campY: Array[Int], wanted: Array[Boolean], placed: Boolean, ux: Double, uy: Double,
                    into: Array[Int], dist: Array[Double]): Int = {
    val most = Math.min(into.length, dist.length)
    var count = 0
    var i = 0
    while (i < campX.length) {
      if (wanted(i)) {
        val dx = campX(i) - ux; val dy = campY(i) - uy
        val d = if (placed) dx * dx + dy * dy else i.toDouble
        var at = count
        while (at > 0 && dist(at - 1) > d) at -= 1
        if (at < most) {
          var j = Math.min(count, most - 1)
          while (j > at) { into(j) = into(j - 1); dist(j) = dist(j - 1); j -= 1 }
          into(at) = i; dist(at) = d
          if (count < most) count += 1
        }
      }
      i += 1
    }
    count
  }

  /** No way to mark for an escort: nobody walks with us, or we are somewhere the way home isn't known from. */
  final val NoWay = -1
  /** The traveller walking with us is home in this zone: into its town. */
  final val IntoTown = -2

  /** Where the traveller walking with us goes next on their way home (design/mmo.md, *Escorts*), from the
    * zone `zoneHere` whose map is `world`: the gate of it they go through (its place in `world.gates`),
    * [[IntoTown]], or [[NoWay]]. What the quests' tracker says in words. */
  def escortWay(world: WorldData, zoneHere: String, log: QuestLog): Int = {
    val id = log.escorting
    if (id < 0 || zoneHere == null) return NoWay
    val q = QuestDef.get(id)
    if (q == null || !q.isEscort) return NoWay
    if (q.to == zoneHere) return IntoTown
    val name = Escort.nextGate(zoneHere, q.to)
    if (name == null) return NoWay
    val gates = world.gates
    var i = 0
    while (i < gates.size) {
      if (!gates(i).door && gates(i).name == name) return i
      i += 1
    }
    NoWay
  }
}
