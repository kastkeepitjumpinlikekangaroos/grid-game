package com.gridgame.client.render

import com.gridgame.common.model.{Pet, PetDef, WorldData}

import java.util.UUID

/**
 * Where each pet in sight is, and what it is doing (design/mmo.md, *Pets*; render/CLAUDE.md, *The MMO's pets*): a
 * function of where its owner has been drawn, worked out on each client, nothing of it the server's. world/PetPainter
 * tells it each frame who in sight has pets and where they are drawn ([[owner]]), and it walks their pets.
 *
 *  - **Following**: an owner leaves a trail of where they have been drawn, a point every [[TrailStep]] of a cell
 *    ([[TrailLength]] of them), and each pet walks to the point of it so far back along it: the first pet
 *    [[FirstGap]] cells behind, each after it [[Gap]] more. So a pet goes where its owner went, round the walls the
 *    owner went round, and three in a line follow as a little procession. A pet further from where it should be than
 *    [[PoofCells]] (its owner through a gate, a star, back from a death far away, or come into sight) is put there with
 *    a puff, not walked.
 *  - **Gathering**: their owner still for [[GatherMs]], they gather round them, each at its own spot beside them
 *    ([[Rest]]: one either side and one in front, as the screen sees them) if that spot is open ground, else where the
 *    trail left it. Still a while longer, [[SitMs]], one that walks sits down.
 *  - **How it goes along** is its kind's (`PetDef.gait`): a trot's quick small bounce a stride, a frog's high hops, a
 *    waddle's lean from side to side, a float's slow bob over the ground, a flutter's quick one at a head's height.
 *  - **Alive**: it blinks now and then, each in its own time; and now and then, standing or sitting by its owner, it
 *    is happy, a heart going up over it ([[heartAge]]); and as it is adopted, happy with a puff and three hearts.
 *  - **Its owner dead**, it sits where it is until they are back.
 *
 * Owners in arrays of [[MostOwners]] (more in sight than that, and the furthest go without), each with
 * `Pet.MostAtOnce` places: a pet's slot is its owner's times three and its place. Nothing allocated after the first
 * frame but a UUID's slot the first time it is seen (none: ids are kept, not made). The render thread's; no GL.
 * `PetFollowTest` holds it.
 */
final class PetFollow {
  import PetFollow._

  // Each owner: their id, the frame they were last told of, where they were last drawn, their trail (a ring of
  // TrailLength points, its newest at `head`, `count` long), when they last moved, whether they are alive
  private val ownerId = new Array[UUID](MostOwners)
  private val seenIn = new Array[Int](MostOwners)
  private val ox = new Array[Float](MostOwners)
  private val oy = new Array[Float](MostOwners)
  private val trailX = new Array[Float](MostOwners * TrailLength)
  private val trailY = new Array[Float](MostOwners * TrailLength)
  private val head = new Array[Int](MostOwners)
  private val count = new Array[Int](MostOwners)
  private val movedAt = new Array[Long](MostOwners)
  private val alive = new Array[Boolean](MostOwners)
  private var frame = 0

  // Each pet: its kind (0 for none), where it is (cells; z units up), which way it faces, how far through its stride,
  // whether it is walking, when it was put down with a puff (or adopted), its next blink, its next happy moment, a
  // seed of its own
  private val kind = new Array[Byte](Slots)
  private val px = new Array[Float](Slots)
  private val py = new Array[Float](Slots)
  private val pz = new Array[Float](Slots)
  private val right = new Array[Boolean](Slots)
  private val stride = new Array[Float](Slots)
  private val walking = new Array[Boolean](Slots)
  private val stillSince = new Array[Long](Slots)
  private val puffAt = new Array[Long](Slots)
  private val adoptedAt = new Array[Long](Slots)
  private val blinkAt = new Array[Long](Slots)
  private val happyAt = new Array[Long](Slots)
  private val seed = new Array[Int](Slots)
  private val lean = new Array[Float](Slots)
  // A pet just let go: where it stood, which it was, and when (a puff where it was, as it goes)
  private val goneAt = new Array[Long](Slots)
  private val goneX = new Array[Float](Slots)
  private val goneY = new Array[Float](Slots)

  private var _now = 0L

  /** The time of the frame being walked (ms), as the last [[begin]] said. */
  def now: Long = _now

  /** A new frame at `nowMs`: owners not told of in it are let go at its [[end]]. */
  def begin(nowMs: Long): Unit = { frame += 1; _now = nowMs }

  /**
   * `id` is drawn at (x, y) this frame (cells), alive or not, with these pets (a pet's id a place, 0 for none:
   * `Pet.MostAtOnce` of them). Their pets walked `dt` seconds on `world`, the map (for open ground). Whether there was
   * room for them.
   */
  def owner(id: UUID, x: Float, y: Float, living: Boolean, pets: Array[Byte], world: WorldData, dt: Float): Boolean = {
    if (id == null || pets == null) return false
    var o = slotOf(id)
    var fresh = false
    if (o < 0) {
      o = freeSlot()
      if (o < 0) return false
      ownerId(o) = id
      fresh = true
      startTrail(o, x, y)
      movedAt(o) = _now - SitMs
    }
    seenIn(o) = frame
    alive(o) = living
    // Somewhere else at once (a gate, a star, a respawn): the trail starts again there
    val jumped = !fresh && dist(ox(o), oy(o), x, y) > JumpCells
    if (jumped) startTrail(o, x, y)
    else if (living) {
      val h = o * TrailLength + head(o)
      if (dist(trailX(h), trailY(h), x, y) >= TrailStep) {
        head(o) = (head(o) + 1) % TrailLength
        count(o) = Math.min(TrailLength, count(o) + 1)
        val n = o * TrailLength + head(o)
        trailX(n) = x; trailY(n) = y
        movedAt(o) = _now
      }
    }
    ox(o) = x; oy(o) = y

    // Each place: new pets put down by them (with a puff and joy if they have just been adopted), gone ones let go,
    // the rest walked
    var nth = 0
    var place = 0
    while (place < Pet.MostAtOnce) {
      val s = o * Pet.MostAtOnce + place
      val want: Byte = if (place < pets.length) pets(place) else 0
      if (want == 0) {
        // let go: a puff where it stood
        if (kind(s) != 0) { goneAt(s) = _now; goneX(s) = px(s); goneY(s) = py(s) - pz(s) / 20f }
        kind(s) = 0
      } else {
        if (kind(s) != want) arrive(s, o, want, nth, adopted = !fresh, world)
        else walk(s, o, nth, world, dt, jumped)
        nth += 1
      }
      place += 1
    }
    true
  }

  /** The frame's end: whoever wasn't told of in it is out of sight, and their pets with them. */
  def end(): Unit = {
    var o = 0
    while (o < MostOwners) {
      if (ownerId(o) != null && seenIn(o) != frame) forgetOwner(o)
      o += 1
    }
  }

  /** Everyone forgotten: a new world. */
  def clear(): Unit = { var o = 0; while (o < MostOwners) { if (ownerId(o) != null) forgetOwner(o); o += 1 } }

  // ── What the painter reads ─────────────────────────────────────────────

  /** How many slots there are to look through. */
  def slots: Int = Slots
  /** Whether slot `s` has a pet. */
  def shown(s: Int): Boolean = kind(s) != 0
  /** The pet in slot `s`, or null. */
  def petOf(s: Int): PetDef = Pet.get(kind(s))
  def x(s: Int): Float = px(s)
  def y(s: Int): Float = py(s)
  /** How high it is off the ground, in units (a hop, a float). */
  def z(s: Int): Float = pz(s)
  /** Whether it faces right (as drawn) or left (turned over). */
  def facesRight(s: Int): Boolean = right(s)
  /** How far it leans over, a waddle's (units its top is over by, + to the right). */
  def leanOf(s: Int): Float = lean(s)
  /** The pose to draw it in: a column of PetSprites'. */
  def pose(s: Int): Int = {
    val t = _now
    val p = petOf(s)
    val gait = if (p != null) p.gait else Pet.Trot
    if (t - adoptedAt(s) < AdoptedJoyMs || (!walking(s) && happyAt(s) <= t && t - happyAt(s) < HappyMs)) PetSprites.Happy
    // a flutterer's wings beat all the time, quicker on the move
    else if (gait == Pet.Flutter) { if (((t + seed(s)) / (if (walking(s)) 90L else 170L)) % 2L == 0L) PetSprites.StepA else PetSprites.StepB }
    else if (walking(s)) {
      if (gait == Pet.Hop) { if (pz(s) > 1.2f) PetSprites.StepA else PetSprites.StepB }
      else if ((stride(s) % 1f) < 0.5f) PetSprites.StepA else PetSprites.StepB
    }
    else if (sits(s)) PetSprites.Sit
    else if (blinkAt(s) <= t && t - blinkAt(s) < BlinkMs) PetSprites.Blink
    else PetSprites.Stand
  }
  /** How far it is grown as it appears with a puff: 0 to 1 over [[PopMs]]. */
  def grown(s: Int): Float = {
    val age = _now - puffAt(s)
    if (age >= PopMs || age < 0) 1f else { val k = age / PopMs.toFloat; 1f - (1f - k) * (1f - k) * (1f - k) }
  }
  /** How long ago it was put down with a puff (ms), for the puff's ring and sparks; very long for none. */
  def puffAge(s: Int): Long = _now - puffAt(s)
  /** How long ago it was adopted (ms); very long for one that wasn't, here. */
  def adoptedAge(s: Int): Long = _now - adoptedAt(s)
  /** How long ago its heart went up (ms), or -1 for none going up: the painter draws it rising and fading. */
  def heartAge(s: Int): Long = {
    val age = _now - happyAt(s)
    if (happyAt(s) > 0L && age >= 0L && age < HeartMs) age else -1L
  }
  /** How long ago the pet in slot `s` was let go (ms), or -1 for none going: the painter puffs where it stood. */
  def goneAge(s: Int): Long = { val age = _now - goneAt(s); if (goneAt(s) > 0L && age >= 0L && age < PopMs * 3) age else -1L }
  def goneXOf(s: Int): Float = goneX(s)
  def goneYOf(s: Int): Float = goneY(s)

  /** Slot `s`'s pet has just been adopted (its owner's word heard: Pets.petAdopted): a puff, joy, a heart. */
  def celebrate(s: Int): Unit = if (s >= 0 && s < Slots && kind(s) != 0 && _now - adoptedAt(s) > AdoptedJoyMs) {
    puffAt(s) = _now; adoptedAt(s) = _now; happyAt(s) = _now
  }

  /** The slot's owner's id, or null. */
  def ownerOf(s: Int): UUID = ownerId(s / Pet.MostAtOnce)
  /** The slot of `id`'s pet in `place`, or -1 for an owner it doesn't know. */
  def slotFor(id: UUID, place: Int): Int = { val o = slotOf(id); if (o < 0 || !Pet.isPlace(place)) -1 else o * Pet.MostAtOnce + place }

  // ── Walking ────────────────────────────────────────────────────────────

  private def arrive(s: Int, o: Int, want: Byte, nth: Int, adopted: Boolean, world: WorldData): Unit = {
    kind(s) = want
    seed(s) = (ownerId(o).hashCode * 31 + s * 7919) & 0x7FFFFFFF
    val t = _now
    stride(s) = 0f; walking(s) = false; pz(s) = 0f; lean(s) = 0f
    stillSince(s) = t
    // where it belongs now: beside them if that is open, else at their feet
    if (!restAt(s, o, nth, world)) { tx = ox(o); ty = oy(o) }
    px(s) = tx; py(s) = ty
    right(s) = ((seed(s) >> 3) & 1) == 0
    puffAt(s) = if (adopted) t else t - PopMs * 4
    adoptedAt(s) = if (adopted) t else t - AdoptedJoyMs * 4
    blinkAt(s) = t + 800L + jitter(s, 1L, 3000)
    happyAt(s) = if (adopted) t else t + HappyFirstMs + jitter(s, 2L, HappyEveryMs)
  }

  // Where a pet is headed this frame, worked out into these rather than a pair made
  private var tx = 0f
  private var ty = 0f

  private def walk(s: Int, o: Int, nth: Int, world: WorldData, dt: Float, jumped: Boolean): Unit = {
    val t = _now
    val p = petOf(s)
    val still = t - movedAt(o)
    if (!alive(o)) {
      // their owner down: it waits where it is
      walking(s) = false
      settle(s, dt, p, 0f)
      return
    }
    // where it is headed: back along the trail, or, its owner still a while, its spot beside them
    if (!(still >= GatherMs && restAt(s, o, nth, world))) trailPoint(o, FirstGap + nth * Gap)
    val dx = tx - px(s); val dy = ty - py(s)
    val d = Math.sqrt(dx * dx + dy * dy).toFloat
    if (jumped || d > PoofCells) {
      // too far to walk: there with a puff
      px(s) = tx; py(s) = ty
      puffAt(s) = t
      walking(s) = false
      stillSince(s) = t
      settle(s, dt, p, 0f)
      return
    }
    val speed = Math.min(MostCellsASecond, Math.max(d * Catch, 0f))
    val step = Math.min(d, speed * dt)
    if (d > 0.0001f && step > 0f) {
      px(s) += dx / d * step
      py(s) += dy / d * step
      // which way across the screen: right is +x and -y
      val across = dx - dy
      if (Math.abs(across) > 0.05f * d) right(s) = across > 0f
    }
    val moving = step > MovingCellsASecond * dt && d > ArrivedCells
    if (moving) {
      walking(s) = true
      stride(s) += step / StrideCells
      stillSince(s) = t
    } else {
      if (walking(s)) stillSince(s) = t
      walking(s) = false
      // standing by: faces its owner
      val across = (ox(o) - px(s)) - (oy(o) - py(s))
      if (Math.abs(across) > 0.3f) right(s) = across > 0f
    }
    settle(s, dt, p, if (moving) step / Math.max(dt, 1e-4f) else 0f)
    // blinks, each in its own time
    if (t - blinkAt(s) >= BlinkMs && blinkAt(s) <= t) blinkAt(s) = t + 2200L + jitter(s, t / 1000L, 3200)
    // happy now and then while it stands or sits by its owner: a heart going up
    if (happyAt(s) + HeartMs < t) {
      if (!walking(s) && t - stillSince(s) > HappyStillMs) happyAt(s) = t + HappyFirstMs + jitter(s, t / 997L, HappyEveryMs)
    }
  }

  /** Its height and lean for its gait: off the ground on a hop or a float, rocking on a waddle. */
  private def settle(s: Int, dt: Float, p: PetDef, speed: Float): Unit = {
    val gait = if (p != null) p.gait else Pet.Trot
    val ph = stride(s) * Math.PI.toFloat * 2f
    val time = (_now % 100000L) / 1000f + (seed(s) % 1000) / 160f
    gait match {
      case Pet.Float => pz(s) = FloatHeight + Math.sin(time * 2.2f).toFloat * 1.6f; lean(s) = Math.sin(time * 1.3f).toFloat * 0.8f
      case Pet.Flutter => pz(s) = FlutterHeight + Math.sin(time * 4.4f).toFloat * 1.4f; lean(s) = 0f
      case Pet.Hop =>
        // a hop a stride, landing between them
        pz(s) = if (walking(s)) Math.max(0f, Math.sin(ph * 0.5f).toFloat) * HopHeight else 0f
        lean(s) = 0f
      case Pet.Waddle =>
        pz(s) = if (walking(s)) Math.abs(Math.sin(ph).toFloat) * 0.8f else 0f
        lean(s) = if (walking(s)) Math.sin(ph).toFloat * WaddleLean else 0f
      case _ =>
        pz(s) = if (walking(s)) Math.abs(Math.sin(ph).toFloat) * TrotHeight else 0f
        lean(s) = 0f
    }
  }

  /** Whether slot `s` sits: still by its owner (or its owner down) a while, and not one that floats or flutters. */
  private def sits(s: Int): Boolean = {
    val p = petOf(s)
    if (p == null || p.gait == Pet.Float || p.gait == Pet.Flutter) return false
    val o = s / Pet.MostAtOnce
    !alive(o) || (_now - stillSince(s) > SitMs && _now - movedAt(o) > SitMs)
  }

  /** The spot beside its owner pet number `nth` gathers at, into (tx, ty): the `nth` of [[Rest]]'s spots that is open
    * ground, reached from its owner over open ground in a straight line, and seen (nothing that stands up in front of
    * it, down the screen, where a stall, a tree or a wall drawn over it would hide it); a spot that isn't is passed over
    * and the next taken. Whether there was one. */
  private def restAt(s: Int, o: Int, nth: Int, world: WorldData): Boolean = {
    var seen = 0
    var k = 0
    while (k < Rest.length) {
      val x = ox(o) + Rest(k); val y = oy(o) + Rest(k + 1)
      if (world == null || (openBetween(world, ox(o), oy(o), x, y) && unhidden(world, x, y))) {
        if (seen == nth) { tx = x; ty = y; return true }
        seen += 1
      }
      k += 2
    }
    false
  }

  /** Whether whoever stands at (x, y) is seen: the three cells in front of theirs down the screen (+x, +y, and both)
    * open, so nothing standing there is drawn over them. */
  private def unhidden(world: WorldData, x: Float, y: Float): Boolean = {
    val cx = Math.floor(x).toInt; val cy = Math.floor(y).toInt
    world.isTileWalkable(cx + 1, cy) && world.isTileWalkable(cx, cy + 1) && world.isTileWalkable(cx + 1, cy + 1)
  }

  /** Whether every point of the straight line from (x0, y0) to (x1, y1), a quarter of a cell apart, is on open ground. */
  private def openBetween(world: WorldData, x0: Float, y0: Float, x1: Float, y1: Float): Boolean = {
    val n = Math.max(1, Math.ceil(dist(x0, y0, x1, y1) * 4f).toInt)
    var i = 1
    while (i <= n) {
      val k = i.toFloat / n
      if (!world.isTileWalkable(Math.floor(x0 + (x1 - x0) * k).toInt, Math.floor(y0 + (y1 - y0) * k).toInt)) return false
      i += 1
    }
    true
  }

  /** The point `back` cells back along owner `o`'s path from where they are drawn, into (tx, ty); its oldest point if
    * it is shorter than that. */
  private def trailPoint(o: Int, back: Float): Unit = {
    var left = back
    var ax = ox(o); var ay = oy(o)
    var i = 0
    var idx = head(o)
    while (i < count(o)) {
      val n = o * TrailLength + idx
      val bx = trailX(n); val by = trailY(n)
      val seg = dist(ax, ay, bx, by)
      if (seg >= left && seg > 0f) {
        val k = left / seg
        tx = ax + (bx - ax) * k; ty = ay + (by - ay) * k
        return
      }
      left -= seg
      ax = bx; ay = by
      idx = (idx - 1 + TrailLength) % TrailLength
      i += 1
    }
    tx = ax; ty = ay
  }

  private def startTrail(o: Int, x: Float, y: Float): Unit = {
    head(o) = 0; count(o) = 1
    trailX(o * TrailLength) = x; trailY(o * TrailLength) = y
    ox(o) = x; oy(o) = y
  }

  private def slotOf(id: UUID): Int = {
    var o = 0
    while (o < MostOwners) { if (ownerId(o) != null && ownerId(o).equals(id)) return o; o += 1 }
    -1
  }

  private def freeSlot(): Int = {
    var o = 0
    while (o < MostOwners) { if (ownerId(o) == null) return o; o += 1 }
    -1
  }

  private def forgetOwner(o: Int): Unit = {
    ownerId(o) = null
    var p = 0
    while (p < Pet.MostAtOnce) { kind(o * Pet.MostAtOnce + p) = 0; p += 1 }
  }

  /** A number from 0 to `range` - 1 of slot `s`'s own, different for each `salt`. */
  private def jitter(s: Int, salt: Long, range: Int): Long = {
    var h = seed(s).toLong * 0x9E3779B97F4A7C15L + salt * 0xBF58476D1CE4E5B9L
    h ^= h >>> 31
    h *= 0x94D049BB133111EBL
    h ^= h >>> 29
    Math.floorMod(h, range.toLong)
  }

  @inline private def dist(ax: Float, ay: Float, bx: Float, by: Float): Float = {
    val dx = bx - ax; val dy = by - ay
    Math.sqrt(dx * dx + dy * dy).toFloat
  }
}

object PetFollow {
  /** How many owners in sight are walked at once. */
  final val MostOwners = 48
  final val Slots: Int = MostOwners * Pet.MostAtOnce

  /** A point of an owner's trail every this much of a cell, and how many are kept (a trail of six cells and more). */
  final val TrailStep = 0.25f
  final val TrailLength = 32
  /** How far back along the trail the first pet walks, and each after it further. */
  final val FirstGap = 1.2f
  final val Gap = 1.05f
  /** An owner further than this from where they were last drawn has gone somewhere else at once. */
  final val JumpCells = 4f
  /** A pet further than this from where it should be is put there with a puff. */
  final val PoofCells = 7f
  /** How quickly a pet closes on where it should be (cells a second for each cell off), and how quick at the most. */
  final val Catch = 11f
  final val MostCellsASecond = 32f
  /** Under this a pet is standing, not walking; this near where it should be it has arrived. */
  final val MovingCellsASecond = 0.6f
  final val ArrivedCells = 0.08f
  /** How far a stride takes it (a trot's bounce, a hop, a waddle's step). */
  final val StrideCells = 0.62f

  /** Their owner still this long, pets gather beside them; this long, those that walk sit. */
  final val GatherMs = 900L
  final val SitMs = 4500L
  /** The spots pets gather at by their owner, in cells from them, as (x, y) pairs, in the order they are taken: one to
    * the left of them on the screen and a little down it, one to the right, one in front (down the screen); and, where
    * any of those isn't open, reached or seen ([[restAt]]), the next of the rest: further left and right, behind, the
    * corners. */
  val Rest: Array[Float] = Array(
    -0.72f, 1.36f, 1.36f, -0.72f, 1.02f, 1.02f,
    -1.42f, 1.42f, 1.42f, -1.42f, -1.0f, 0.4f, 0.4f, -1.0f, -1.02f, -1.02f, 0f, 1.5f, 1.5f, 0f, -1.5f, 0f, 0f, -1.5f)

  // How each gait goes, in units
  final val TrotHeight = 1.8f
  final val HopHeight = 5.5f
  final val WaddleLean = 1.6f
  final val FloatHeight = 6f
  final val FlutterHeight = 11f

  /** A blink, and a happy moment, and how long its heart takes to go up. */
  final val BlinkMs = 140L
  final val HappyMs = 1100L
  final val HeartMs = 1600L
  /** How long it has stood by its owner before it may be happy, the first happy moment's least wait, and how far apart
    * they are at the most. */
  final val HappyStillMs = 1500L
  final val HappyFirstMs = 3000L
  final val HappyEveryMs = 11000
  /** Adopted: happy this long. Put down with a puff: grown to its size over this long. */
  final val AdoptedJoyMs = 2200L
  final val PopMs = 260L
}
