package com.gridgame.client.render

import com.gridgame.common.model.{Tile, WorldData}

/**
 * The wildlife of the MMO's world (design/mmo.md, *Wildlife*; render/CLAUDE.md, *The world's wildlife*):
 * rabbits that bolt, birds pecking that take off together, butterflies over the flowers, crabs on the sand,
 * frogs that plop into a pond, ducks, a fish leaping, a great bird circling, a tumbleweed the wind rolls.
 * **Nothing to the game**: no server knows of any of it, nothing can be hit, picked up or spoken to, and each
 * client has its own. It is there so that the ground a player walks over has something alive on it, which
 * minds them.
 *
 * - **Where each lives is the map's**, worked out from it and from nothing else. The map is cut into plots
 *   [[Plot]] cells square; a hash of the plot says which of its cells is a home, and the ground there and
 *   the zone say what lives on it, if anything ([[Fauna]]: a zone's kinds, each on the grounds it keeps to,
 *   on so many plots in a hundred of such ground). So a pond always has its ducks and a meadow its
 *   rabbits, the same ones at the same place every visit, and nothing is kept for a plot out of sight.
 * - **Only what is near is alive**: the plots within the screen and a few cells round it ([[update]]'s
 *   window). One that comes into it is settled (its creatures made, at home), one that leaves it is
 *   forgotten. At most [[Most]] creatures at once, in arrays: nothing is allocated after the first.
 * - **Each kind has a way of going on** ([[Kind.way]]): see the constants. What each creature shows is a
 *   pose and a beat of it ([[poseOf]], [[beatOf]]), which the painter turns into a picture (WildlifeSprites).
 *
 * No GL: world/WildlifePainter draws it, and `WildlifeTest` holds its rules. The render thread's alone.
 */
final class Wildlife {
  import Wildlife._

  // ── The creatures alive now, a slot each (a slot whose kind is null is free) ──
  private val kind = new Array[Kind](Most)
  private val xs = new Array[Float](Most)
  private val ys = new Array[Float](Most)
  private val zs = new Array[Float](Most)       // how high over the ground, in the world's units
  private val vxs = new Array[Float](Most)      // the way it is going (cells a second, or a direction)
  private val vys = new Array[Float](Most)
  private val homeX = new Array[Float](Most)
  private val homeY = new Array[Float](Most)
  private val toX = new Array[Float](Most)      // where it is making for, or what it is running from
  private val toY = new Array[Float](Most)
  private val plotX = new Array[Int](Most)
  private val plotY = new Array[Int](Most)
  private val state = new Array[Byte](Most)
  private val timer = new Array[Float](Most)
  private val clock = new Array[Float](Most)    // its own time in its state, or how far it has gone
  private val alphas = new Array[Float](Most)
  private val seeds = new Array[Int](Most)
  private val poses = new Array[Byte](Most)
  private val beats = new Array[Int](Most)
  private var used = 0

  // ── What it is the wildlife of ──
  private var world: WorldData = _
  private var fauna: Fauna = Fauna.None
  private var share = 0f
  private var salt = 0
  // the plots settled: [wx0, wx1] x [wy0, wy1], none while wx0 > wx1
  private var wx0 = 0
  private var wx1 = -1
  private var wy0 = 0
  private var wy1 = -1
  // a flock crossing overhead: how long until the next
  private var crossIn = 12f

  // ── Splashes: where something went into the water or came out of it, and how long ago ──
  private val splashX = new Array[Float](Splashes)
  private val splashY = new Array[Float](Splashes)
  private val splashAge = new Array[Float](Splashes)
  private var splashNext = 0

  /** How many slots have ever been used: every creature alive is in a slot below this. */
  def slots: Int = used
  /** Whether slot `i` has a creature that is to be seen. */
  def shown(i: Int): Boolean = kind(i) != null && alphas(i) > 0.01f
  def kindOf(i: Int): Kind = kind(i)
  def x(i: Int): Float = xs(i)
  def y(i: Int): Float = ys(i)
  def z(i: Int): Float = zs(i)
  /** The way it is going over the map, a cell a second or a direction: which way it faces. */
  def goingX(i: Int): Float = vxs(i)
  def goingY(i: Int): Float = vys(i)
  def alpha(i: Int): Float = alphas(i)
  /** What it is doing as a picture shows it ([[PoseIdle]], [[PoseMove]], [[PoseFly]], [[PoseDip]]), and
    * which beat of that it is at: the painter takes the beat round its look's pictures of the pose. */
  def poseOf(i: Int): Int = poses(i)
  def beatOf(i: Int): Int = beats(i)
  def stateOf(i: Int): Int = state(i)
  /** Whether it is on the ground or the water now: sorted among the walls and the players, where one in the
    * air is drawn over them all. */
  def grounded(i: Int): Boolean = {
    val k = kind(i)
    k != null && !k.airborne && state(i) != Flying && state(i) != Returning && state(i) != Crossing
  }
  /** How many are alive. */
  def alive: Int = { var n = 0; var i = 0; while (i < used) { if (kind(i) != null) n += 1; i += 1 }; n }

  def splashes: Int = Splashes
  /** A splash's age in seconds, or less than nought for a slot with none. */
  def splashAgeOf(s: Int): Float = splashAge(s)
  def splashXOf(s: Int): Float = splashX(s)
  def splashYOf(s: Int): Float = splashY(s)

  /** Everything forgotten: a new world, or none of it wanted. */
  def clear(): Unit = {
    java.util.Arrays.fill(kind.asInstanceOf[Array[AnyRef]], null)
    used = 0
    wx0 = 0; wx1 = -1; wy0 = 0; wy1 = -1
    java.util.Arrays.fill(splashAge, -1f)
    crossIn = 12f
  }

  /**
   * A frame's worth of everything alive. `world` is the map and `of` its wildlife ([[Fauna.of]]); `dt` the
   * frame's seconds and `windT` the wind's time (Wind.seconds); the cells (x0, y0) to (x1, y1) are what is on
   * the screen, round which the plots are kept; `tx`, `ty` are where the `tn` walkers on it are (players, mobs,
   * whoever might tread on a rabbit); `howMuch` is how much of it there is, 1 for all, a half for every other
   * plot's, nought for none.
   */
  def update(world: WorldData, of: Fauna, dt: Float, windT: Float, x0: Int, y0: Int, x1: Int, y1: Int,
             tx: Array[Float], ty: Array[Float], tn: Int, howMuch: Float): Unit = {
    if ((world ne this.world) || (of ne fauna) || howMuch != share) {
      clear()
      this.world = world; fauna = of; share = howMuch
      salt = if (world.name == null) 0 else world.name.hashCode
    }
    if (share <= 0f || fauna.homes.length == 0) return
    val step = if (dt > 0.1f) 0.1f else if (dt < 0f) 0f else dt
    settleWindow(x0, y0, x1, y1)
    if (fauna.crossers != null) cross(step, x0, y0, x1, y1)
    var i = 0
    while (i < used) {
      val k = kind(i)
      if (k != null) (k.way: @scala.annotation.switch) match {
        case Hopper => hop(i, k, step, tx, ty, tn)
        case Flock => flock(i, k, step, tx, ty, tn, x0, y0, x1, y1)
        case Flutter => flutter(i, k, step)
        case Paddler => paddle(i, k, step, tx, ty, tn)
        case Leaper => leap(i, k, step)
        case Soarer => soar(i, k, step)
        case Roller => roll(i, k, step, windT)
        case _ => ()
      }
      i += 1
    }
    var s = 0
    while (s < Splashes) {
      if (splashAge(s) >= 0f) { splashAge(s) += step; if (splashAge(s) > SplashS) splashAge(s) = -1f }
      s += 1
    }
  }

  // ── Plots ──

  private def settleWindow(x0: Int, y0: Int, x1: Int, y1: Int): Unit = {
    val px0 = Math.floorDiv(x0 - Margin, Plot); val px1 = Math.floorDiv(x1 + Margin, Plot)
    val py0 = Math.floorDiv(y0 - Margin, Plot); val py1 = Math.floorDiv(y1 + Margin, Plot)
    if (px0 == wx0 && px1 == wx1 && py0 == wy0 && py1 == wy1) return
    // whatever is of a plot more than one out of the window is forgotten (one out is kept, so walking to and
    // fro across a plot's edge doesn't make its creatures anew each time)
    var i = 0
    while (i < used) {
      if (kind(i) != null && state(i) != Crossing &&
        (plotX(i) < px0 - 1 || plotX(i) > px1 + 1 || plotY(i) < py0 - 1 || plotY(i) > py1 + 1)) kind(i) = null
      i += 1
    }
    var py = py0
    while (py <= py1) {
      var px = px0
      while (px <= px1) {
        val was = px >= wx0 && px <= wx1 && py >= wy0 && py <= wy1
        if (!was && !settled(px, py)) settle(px, py)
        px += 1
      }
      py += 1
    }
    wx0 = px0; wx1 = px1; wy0 = py0; wy1 = py1
  }

  private def settled(px: Int, py: Int): Boolean = {
    var i = 0
    while (i < used) {
      if (kind(i) != null && plotX(i) == px && plotY(i) == py && state(i) != Crossing) return true
      i += 1
    }
    false
  }

  /** The creatures of plot (px, py), if anything lives there, each at home. */
  private def settle(px: Int, py: Int): Unit = {
    val home = fauna.homeOf(world, px, py, salt, share)
    if (home == null) return
    val k = home.kind
    val h = mix(px, py, salt + 3)
    val cx = Fauna.homeCellX(px, py, salt); val cy = Fauna.homeCellY(px, py, salt)
    val n = k.least + ((h >>> 4) & 0xFF) % (k.most - k.least + 1)
    var m = 0
    while (m < n) {
      val i = free()
      if (i < 0) return
      val hm = mix(h, m, 11)
      // each a little off the home, where it may stand (or swim); at the home itself if not
      var ox = ((hm & 0xFF) / 255f - 0.5f) * 2f * k.spread
      var oy = (((hm >>> 8) & 0xFF) / 255f - 0.5f) * 2f * k.spread
      if (m == 0 || !k.keeps(world, cx + ox, cy + oy)) { ox = 0f; oy = 0f }
      kind(i) = k
      xs(i) = cx + ox; ys(i) = cy + oy; zs(i) = 0f
      homeX(i) = cx; homeY(i) = cy
      toX(i) = xs(i); toY(i) = ys(i)
      plotX(i) = px; plotY(i) = py
      seeds(i) = hm | 1
      vxs(i) = if ((hm & 0x10000) != 0) 1f else -1f; vys(i) = if ((hm & 0x20000) != 0) 0.4f else -0.4f
      state(i) = Resting
      timer(i) = rnd(i) * 3f
      clock(i) = rnd(i) * 9f
      alphas(i) = 1f
      poses(i) = PoseIdle; beats(i) = 0
      (k.way: @scala.annotation.switch) match {
        case Flutter => zs(i) = k.height * (0.7f + 0.6f * rnd(i)); poses(i) = PoseFly
        case Leaper => state(i) = Hidden; alphas(i) = 0f; timer(i) = 2f + rnd(i) * 14f
        case Soarer => zs(i) = k.height; poses(i) = PoseFly; clock(i) = rnd(i) * 40f
        case Roller => timer(i) = 2f + rnd(i) * 10f
        case _ => ()
      }
      m += 1
    }
  }

  private def free(): Int = {
    var i = 0
    while (i < used) { if (kind(i) == null) return i; i += 1 }
    if (used < Most) { used += 1; used - 1 } else -1
  }

  // ── Each creature's own draw of numbers: the same every run from the same plot ──
  private def rnd(i: Int): Float = {
    val s = seeds(i) * 1664525 + 1013904223
    seeds(i) = s
    ((s >>> 9) & 0xFFFF) * (1f / 65536f)
  }

  private def nearest2(px: Float, py: Float, tx: Array[Float], ty: Array[Float], tn: Int): Float = {
    var best = Float.MaxValue
    var t = 0
    nearestAt = -1
    while (t < tn) {
      val dx = tx(t) - px; val dy = ty(t) - py
      val d = dx * dx + dy * dy
      if (d < best) { best = d; nearestAt = t }
      t += 1
    }
    best
  }
  private var nearestAt = -1

  private def splash(px: Float, py: Float): Unit = {
    splashX(splashNext) = px; splashY(splashNext) = py; splashAge(splashNext) = 0f
    splashNext = (splashNext + 1) % Splashes
  }

  // ── Hoppers: a rabbit, a crab, a lizard, a rat, a frog ──
  // At home it sits, and now and then goes a little way and sits again. Whoever comes within its `shy` it runs
  // from, as long as they keep coming; chased for long, or cornered, it is gone (down a hole, or into the water
  // if it swims and water is where it ran), and comes back to its home when nobody is by.
  private def hop(i: Int, k: Kind, dt: Float, tx: Array[Float], ty: Array[Float], tn: Int): Unit = {
    clock(i) += dt
    if (state(i) == Hidden) {
      alphas(i) = Math.max(0f, alphas(i) - dt * 5f)
      timer(i) -= dt
      if (timer(i) <= 0f && nearest2(homeX(i), homeY(i), tx, ty, tn) > k.shy * k.shy * 6f) {
        xs(i) = homeX(i); ys(i) = homeY(i); zs(i) = 0f
        state(i) = Resting; timer(i) = 1f + rnd(i) * 2f
        poses(i) = PoseIdle
      }
      return
    }
    alphas(i) = Math.min(1f, alphas(i) + dt * 2.5f)
    val d2 = nearest2(xs(i), ys(i), tx, ty, tn)
    if (d2 < k.shy * k.shy && state(i) != Fleeing) {
      state(i) = Fleeing; timer(i) = 0f
      toX(i) = tx(nearestAt); toY(i) = ty(nearestAt)
    }
    state(i) match {
      case Fleeing =>
        if (nearestAt >= 0 && d2 < k.shy * k.shy * 4f) { toX(i) = tx(nearestAt); toY(i) = ty(nearestAt) }
        var dx = xs(i) - toX(i); var dy = ys(i) - toY(i)
        val len = Math.sqrt(dx * dx + dy * dy).toFloat
        if (len < 0.01f) { dx = vxs(i); dy = vys(i) } else { dx /= len; dy /= len }
        timer(i) += dt
        if (!go(i, k, dx, dy, k.bolt * dt)) hide(i, 18f)
        else if (d2 > k.shy * k.shy * 5f) { state(i) = Resting; timer(i) = 1.5f + rnd(i) * 2f; zs(i) = 0f; poses(i) = PoseIdle }
        else if (timer(i) > ChasedS) hide(i, 22f)
      case Going =>
        val dx = toX(i) - xs(i); val dy = toY(i) - ys(i)
        val len = Math.sqrt(dx * dx + dy * dy).toFloat
        if (len < 0.08f || !go(i, k, dx / len, dy / len, Math.min(len, k.pace * dt))) {
          state(i) = Resting; timer(i) = 0.8f + rnd(i) * 3.5f; zs(i) = 0f; poses(i) = PoseIdle
        }
      case _ =>
        zs(i) = 0f
        poses(i) = PoseIdle
        // its life at rest (an ear flicked, sat up to look about...), as its look's idle pictures say, each its own
        beats(i) = (clock(i) * IdleBeats).toInt + (seeds(i) & 63)
        timer(i) -= dt
        if (timer(i) <= 0f) {
          val a = rnd(i) * 6.2831855f; val r = 0.6f + rnd(i) * k.roam
          val gx = homeX(i) + Math.cos(a).toFloat * r; val gy = homeY(i) + Math.sin(a).toFloat * r
          if (k.keeps(world, gx, gy)) { toX(i) = gx; toY(i) = gy; state(i) = Going }
          else timer(i) = 0.5f + rnd(i) * 2f
        }
    }
  }

  private def hide(i: Int, forS: Float): Unit = {
    state(i) = Hidden; timer(i) = forS + rnd(i) * forS
  }

  /** Slot `i` a step of `far` cells the way (dx, dy), or the nearest way to it that is open to its kind; false
    * if no way is. One that swims and runs into water is gone into it, with a splash. */
  private def go(i: Int, k: Kind, dx: Float, dy: Float, far: Float): Boolean = {
    var t = 0
    while (t < Turns.length) {
      val c = TurnCos(t); val s = TurnSin(t)
      val ux = dx * c - dy * s; val uy = dx * s + dy * c
      // looked for half a cell ahead, so it turns before the wall and not into it
      val ahead = Math.max(far, 0.5f)
      if (k.keeps(world, xs(i) + ux * ahead, ys(i) + uy * ahead)) {
        xs(i) += ux * far; ys(i) += uy * far
        vxs(i) = ux; vys(i) = uy
        clock(i) += far * k.strides
        poses(i) = PoseMove
        val phase = clock(i) - Math.floor(clock(i)).toFloat
        // four pictures a stride: pushing off, stretched out, gathered, landing
        beats(i) = (phase * 4f).toInt
        zs(i) = if (k.hops) Math.sin(phase * Math.PI).toFloat * k.height else 0f
        return true
      }
      if (t == 0 && k.swims && wet(world, xs(i) + dx * ahead, ys(i) + dy * ahead)) {
        splash(xs(i) + dx * ahead, ys(i) + dy * ahead)
        alphas(i) = 0f
        return false
      }
      t += 1
    }
    false
  }

  // ── A flock: birds pecking about a spot ──
  // Each pecks, and hops a step now and then. When anyone comes within their `shy` of one of them, they all
  // go up, one after another within a third of a second, away from whoever it was, and are gone over the
  // screen's edge; they come back the way they went when nobody is by, and land.
  private def flock(i: Int, k: Kind, dt: Float, tx: Array[Float], ty: Array[Float], tn: Int,
                    x0: Int, y0: Int, x1: Int, y1: Int): Unit = {
    clock(i) += dt
    state(i) match {
      case Hidden =>
        alphas(i) = 0f
        timer(i) -= dt
        if (timer(i) <= 0f && nearest2(homeX(i), homeY(i), tx, ty, tn) > k.shy * k.shy * 4f) {
          // back the way it went, from off the screen, coming down as it comes
          val len = Math.max(0.01f, Math.sqrt(vxs(i) * vxs(i) + vys(i) * vys(i)).toFloat)
          vxs(i) /= len; vys(i) /= len
          xs(i) = toX(i) + vxs(i) * ReturnFrom; ys(i) = toY(i) + vys(i) * ReturnFrom
          zs(i) = ReturnFrom * ReturnDrop
          vxs(i) = -vxs(i); vys(i) = -vys(i)
          state(i) = Returning; alphas(i) = 1f; poses(i) = PoseFly
        }
      case Startled =>
        timer(i) -= dt
        if (timer(i) <= 0f) {
          // up and away from what startled it, each a little its own way
          var dx = xs(i) - toX(i); var dy = ys(i) - toY(i)
          val len = Math.sqrt(dx * dx + dy * dy).toFloat
          if (len < 0.01f) { dx = 1f; dy = 0f } else { dx /= len; dy /= len }
          val a = (rnd(i) - 0.5f) * 1.2f
          val c = Math.cos(a).toFloat; val s = Math.sin(a).toFloat
          vxs(i) = dx * c - dy * s; vys(i) = dx * s + dy * c
          // where it stood, to come back to
          toX(i) = xs(i); toY(i) = ys(i)
          state(i) = Flying; timer(i) = 0f; poses(i) = PoseFly
        }
      case Flying =>
        timer(i) += dt
        val speed = Math.min(k.bolt, 2.5f + timer(i) * 9f)
        xs(i) += vxs(i) * speed * dt; ys(i) += vys(i) * speed * dt
        zs(i) = Math.min(k.height, zs(i) + Climb * dt)
        beats(i) = (clock(i) * 12f).toInt
        if (timer(i) > 7f || xs(i) < x0 - Margin || xs(i) > x1 + Margin || ys(i) < y0 - Margin || ys(i) > y1 + Margin) {
          state(i) = Hidden; timer(i) = 14f + rnd(i) * 22f; alphas(i) = 0f
        }
      case Returning =>
        val dx = toX(i) - xs(i); val dy = toY(i) - ys(i)
        val len = Math.sqrt(dx * dx + dy * dy).toFloat
        val far = k.bolt * 0.8f * dt
        beats(i) = (clock(i) * 12f).toInt
        if (len <= far) {
          xs(i) = toX(i); ys(i) = toY(i); zs(i) = 0f
          state(i) = Resting; timer(i) = 0.5f + rnd(i) * 2f; poses(i) = PoseIdle
        } else {
          xs(i) += dx / len * far; ys(i) += dy / len * far
          vxs(i) = dx / len; vys(i) = dy / len
          zs(i) = Math.min(zs(i), len * ReturnDrop)
        }
      case _ =>
        poses(i) = PoseIdle
        zs(i) = 0f
        // pecking, looking about, singing, as its look's idle pictures say, each its own
        beats(i) = (clock(i) * IdleBeats).toInt + (seeds(i) & 63)
        if (nearest2(xs(i), ys(i), tx, ty, tn) < k.shy * k.shy) startle(i, tx(nearestAt), ty(nearestAt))
        else {
          timer(i) -= dt
          if (timer(i) <= 0f) {
            timer(i) = 1.2f + rnd(i) * 3f
            // a hop to one side
            val a = rnd(i) * 6.2831855f
            val gx = xs(i) + Math.cos(a).toFloat * 0.35f; val gy = ys(i) + Math.sin(a).toFloat * 0.35f
            val hx = gx - homeX(i); val hy = gy - homeY(i)
            if (hx * hx + hy * hy < k.roam * k.roam && k.keeps(world, gx, gy)) {
              vxs(i) = gx - xs(i); vys(i) = gy - ys(i)
              xs(i) = gx; ys(i) = gy
            }
          }
        }
    }
  }

  /** Every bird of slot `i`'s flock still on the ground goes up, away from (fx, fy), one after another. */
  private def startle(i: Int, fx: Float, fy: Float): Unit = {
    var j = 0
    while (j < used) {
      if (kind(j) eq kind(i)) if (plotX(j) == plotX(i) && plotY(j) == plotY(i) && state(j) == Resting) {
        state(j) = Startled
        timer(j) = if (j == i) 0f else rnd(j) * 0.35f
        toX(j) = fx; toY(j) = fy
      }
      j += 1
    }
  }

  // ── What flutters about a place: butterflies, moths, dragonflies, bats, a wisp ──
  // It makes for a spot near its home, and as it gets there for another: a butterfly wanders, a dragonfly
  // darts and hangs.
  private def flutter(i: Int, k: Kind, dt: Float): Unit = {
    clock(i) += dt
    timer(i) -= dt
    if (timer(i) <= 0f) {
      val a = rnd(i) * 6.2831855f; val r = rnd(i) * k.roam
      toX(i) = homeX(i) + Math.cos(a).toFloat * r; toY(i) = homeY(i) + Math.sin(a).toFloat * r
      timer(i) = k.rest * (0.5f + rnd(i))
    }
    val dx = toX(i) - xs(i); val dy = toY(i) - ys(i)
    val pull = Math.min(1f, k.pace * dt)
    xs(i) += dx * pull; ys(i) += dy * pull
    if (dx * dx + dy * dy > 0.0004f) { vxs(i) = dx; vys(i) = dy }
    zs(i) = k.height * (1f + 0.3f * Wind.sin(clock(i) * 2.3f + (seeds(i) & 31)))
    poses(i) = PoseFly
    beats(i) = (clock(i) * k.strides).toInt
  }

  // ── What paddles about a pond: a duck, a swan, a koi under the surface, a fin out at sea ──
  // Slowly from one spot of its water to another; a duck's head goes under now and then, and whoever comes to
  // the bank it paddles off from.
  private def paddle(i: Int, k: Kind, dt: Float, tx: Array[Float], ty: Array[Float], tn: Int): Unit = {
    clock(i) += dt
    var speed = k.pace
    if (k.shy > 0f) {
      val d2 = nearest2(xs(i), ys(i), tx, ty, tn)
      if (d2 < k.shy * k.shy) {
        // straight away from them, if there is water that way
        val dx = xs(i) - tx(nearestAt); val dy = ys(i) - ty(nearestAt)
        val len = Math.max(0.01f, Math.sqrt(dx * dx + dy * dy).toFloat)
        val gx = xs(i) + dx / len * 1.5f; val gy = ys(i) + dy / len * 1.5f
        if (k.keeps(world, gx, gy)) { toX(i) = gx; toY(i) = gy; state(i) = Fleeing; timer(i) = 0.4f }
        speed = k.bolt
      } else if (state(i) == Fleeing) { state(i) = Going }
    }
    val dx = toX(i) - xs(i); val dy = toY(i) - ys(i)
    val len = Math.sqrt(dx * dx + dy * dy).toFloat
    poses(i) = PoseIdle
    beats(i) = (clock(i) * 1.6f).toInt
    if (len > 0.05f) {
      val far = Math.min(len, speed * dt)
      if (k.keeps(world, xs(i) + dx / len * (far + 0.3f), ys(i) + dy / len * (far + 0.3f))) {
        xs(i) += dx / len * far; ys(i) += dy / len * far
        vxs(i) = dx; vys(i) = dy
      } else { toX(i) = xs(i); toY(i) = ys(i) }
    } else {
      timer(i) -= dt
      // its head under, the last of its rest
      if (k.dips && timer(i) < 0.9f && timer(i) > 0f && (seeds(i) & 3) == 0) { poses(i) = PoseDip; beats(i) = 0 }
      if (timer(i) <= 0f) {
        val a = rnd(i) * 6.2831855f; val r = 0.5f + rnd(i) * k.roam
        val gx = homeX(i) + Math.cos(a).toFloat * r; val gy = homeY(i) + Math.sin(a).toFloat * r
        if (k.keeps(world, gx, gy)) { toX(i) = gx; toY(i) = gy; state(i) = Going }
        timer(i) = 1.5f + rnd(i) * 4f
      }
    }
  }

  // ── A fish, which is nothing to see until it leaps ──
  private def leap(i: Int, k: Kind, dt: Float): Unit = {
    if (state(i) == Hidden) {
      alphas(i) = 0f
      timer(i) -= dt
      if (timer(i) <= 0f) {
        val a = rnd(i) * 6.2831855f; val r = rnd(i) * k.roam
        val gx = homeX(i) + Math.cos(a).toFloat * r; val gy = homeY(i) + Math.sin(a).toFloat * r
        val b = rnd(i) * 6.2831855f
        val ux = Math.cos(b).toFloat; val uy = Math.sin(b).toFloat
        if (k.keeps(world, gx, gy) && k.keeps(world, gx + ux * LeapCells, gy + uy * LeapCells)) {
          xs(i) = gx; ys(i) = gy; vxs(i) = ux; vys(i) = uy
          state(i) = Going; clock(i) = 0f; alphas(i) = 1f; poses(i) = PoseMove
          splash(gx, gy)
        } else timer(i) = 1f + rnd(i) * 3f
      }
    } else {
      clock(i) += dt
      val p = clock(i) / LeapS
      if (p >= 1f) {
        splash(xs(i), ys(i))
        state(i) = Hidden; timer(i) = 5f + rnd(i) * 16f; alphas(i) = 0f; zs(i) = 0f
      } else {
        xs(i) += vxs(i) * LeapCells / LeapS * dt; ys(i) += vys(i) * LeapCells / LeapS * dt
        zs(i) = 4f * k.height * p * (1f - p)
        beats(i) = if (p < 0.36f) 0 else if (p < 0.64f) 1 else 2
      }
    }
  }

  // ── A great bird going round high over a place (or a drone over its patch), its shadow under it ──
  private def soar(i: Int, k: Kind, dt: Float): Unit = {
    clock(i) += dt
    val a = clock(i) * k.pace / k.roam + (seeds(i) & 63) * 0.1f
    val turn = if ((seeds(i) & 64) != 0) 1f else -1f
    val c = Wind.sin(a * turn + 1.5707964f); val s = Wind.sin(a * turn)
    xs(i) = homeX(i) + c * k.roam; ys(i) = homeY(i) + s * k.roam
    vxs(i) = -s * turn; vys(i) = c * turn
    zs(i) = k.height * (1f + 0.06f * Wind.sin(clock(i) * 0.7f))
    poses(i) = PoseFly
    beats(i) = (clock(i) * k.strides).toInt
  }

  // ── A tumbleweed: it lies where it is until a gust comes over it, and then goes with the gust ──
  private def roll(i: Int, k: Kind, dt: Float, windT: Float): Unit = {
    if (state(i) == Hidden) {
      alphas(i) = Math.max(0f, alphas(i) - dt * 2f)
      timer(i) -= dt
      if (timer(i) <= 0f && alphas(i) <= 0f) {
        xs(i) = homeX(i); ys(i) = homeY(i); zs(i) = 0f
        state(i) = Resting; timer(i) = 1f; poses(i) = PoseIdle
      }
      return
    }
    alphas(i) = Math.min(1f, alphas(i) + dt * 1.5f)
    val g = Wind.gust(xs(i), ys(i), windT)
    if (state(i) == Going) {
      val far = (1.2f + 4.2f * g) * dt
      val hx = xs(i) - homeX(i); val hy = ys(i) - homeY(i)
      if (g < 0.3f || hx * hx + hy * hy > RollsFar * RollsFar) {
        if (hx * hx + hy * hy > RollsFar * RollsFar) hide(i, 6f) else { state(i) = Resting; timer(i) = 1f + rnd(i) * 3f }
        zs(i) = 0f
      } else if (!go(i, k, BlowX, BlowY, far)) { state(i) = Resting; timer(i) = 2f + rnd(i) * 4f; zs(i) = 0f }
      else {
        // it bounds as it rolls, and turns over as far as it has gone
        zs(i) = Math.abs(Wind.sin(clock(i) * 3.1f)) * k.height
        beats(i) = (clock(i) * 2f).toInt
      }
    } else {
      poses(i) = PoseIdle; beats(i) = 0
      timer(i) -= dt
      if (timer(i) <= 0f && g > 0.6f) state(i) = Going
    }
  }

  // ── A flock crossing overhead ──
  // Every half minute or so a few birds of the zone's cross the sky over the screen in a line or a V, high up,
  // their shadows under them, and are gone.
  private def cross(dt: Float, x0: Int, y0: Int, x1: Int, y1: Int): Unit = {
    var i = 0
    while (i < used) {
      if (kind(i) != null && state(i) == Crossing) {
        xs(i) += vxs(i) * dt; ys(i) += vys(i) * dt
        clock(i) += dt
        beats(i) = (clock(i) * kind(i).strides).toInt
        timer(i) -= dt
        if (timer(i) <= 0f) kind(i) = null
      }
      i += 1
    }
    crossIn -= dt * share
    if (crossIn > 0f) return
    crossSeed = crossSeed * 1664525 + 1013904223
    val r0 = ((crossSeed >>> 9) & 0xFFFF) / 65536f
    crossSeed = crossSeed * 1664525 + 1013904223
    val r1 = ((crossSeed >>> 9) & 0xFFFF) / 65536f
    crossSeed = crossSeed * 1664525 + 1013904223
    val r2 = ((crossSeed >>> 9) & 0xFFFF) / 65536f
    crossIn = 22f + r0 * 34f
    val k = fauna.crossers
    // across the screen: mostly with the wind, sometimes against it or over it
    val turned = if (r1 < 0.6f) 0f else if (r1 < 0.8f) 3.1415927f else 1.5707964f
    val c = Math.cos(turned).toFloat; val s = Math.sin(turned).toFloat
    val ux = BlowX * c - BlowY * s; val uy = BlowX * s + BlowY * c
    val midX = (x0 + x1) * 0.5f; val midY = (y0 + y1) * 0.5f
    val reach = 0.5f * Math.max(x1 - x0, y1 - y0) + Margin
    val aside = (r2 - 0.5f) * reach * 0.8f
    val startX = midX - ux * reach - uy * aside; val startY = midY - uy * reach + ux * aside
    val n = 3 + (r0 * 5f).toInt
    var m = 0
    while (m < n) {
      val j = free()
      if (j < 0) return
      // a V behind its leader
      val rank = (m + 1) / 2; val side = if (m % 2 == 0) 1f else -1f
      kind(j) = k
      xs(j) = startX - ux * rank * 1.3f - uy * side * rank * 1.0f
      ys(j) = startY - uy * rank * 1.3f + ux * side * rank * 1.0f
      zs(j) = k.height + CrossHigher
      vxs(j) = ux * k.bolt; vys(j) = uy * k.bolt
      homeX(j) = xs(j); homeY(j) = ys(j); toX(j) = xs(j); toY(j) = ys(j)
      plotX(j) = Int.MinValue; plotY(j) = Int.MinValue
      state(j) = Crossing
      timer(j) = (2f * reach + 12f) / k.bolt
      clock(j) = m * 0.07f
      alphas(j) = 1f
      seeds(j) = crossSeed + m | 1
      poses(j) = PoseFly; beats(j) = 0
      m += 1
    }
  }
  private var crossSeed = 0x2545F491
}

object Wildlife {
  /** The most creatures alive at once. */
  final val Most = 192
  /** A plot's side, in cells: one home at the most in each. */
  final val Plot = 7
  /** How far past the cells on the screen the plots are kept, in cells. */
  final val Margin = 4

  // ── The ways of going on ──
  /** Sits, goes a little way, bolts from whoever comes near, and is gone if they keep coming. */
  final val Hopper = 0
  /** Birds pecking about a spot, which all go up together and come back later. */
  final val Flock = 1
  /** About a place in the air: a butterfly, a moth, a dragonfly, a bat, a wisp. */
  final val Flutter = 2
  /** On the water, from spot to spot: a duck, a swan; a koi under it; a fin out at sea. */
  final val Paddler = 3
  /** A fish: nothing to see until it leaps. */
  final val Leaper = 4
  /** Round and round high over a place: a vulture, an eagle; a drone over its patch. */
  final val Soarer = 5
  /** A tumbleweed, which the wind's gusts roll. */
  final val Roller = 6

  // ── What a creature is doing ──
  final val Resting: Byte = 0
  final val Going: Byte = 1
  final val Fleeing: Byte = 2
  final val Hidden: Byte = 3
  final val Startled: Byte = 4
  final val Flying: Byte = 5
  final val Returning: Byte = 6
  final val Crossing: Byte = 7

  // ── What a picture of it shows ──
  final val PoseIdle: Byte = 0
  final val PoseMove: Byte = 1
  final val PoseFly: Byte = 2
  final val PoseDip: Byte = 3

  /** How many beats a second a hopper and a flock at rest go through their look's idle pictures (the sheet's lists
    * are their life at rest in these beats: scripts/generate_wildlife.py's IDLE_BEATS). */
  final val IdleBeats = 4f
  /** How long a hopper runs from someone who keeps coming before it is gone. */
  final val ChasedS = 2.4f
  /** How fast a bird climbs as it goes up, in units a second. */
  final val Climb = 70f
  /** How far off a flock comes back from, in cells, and how many units up it is for each cell still to go. */
  final val ReturnFrom = 16f
  final val ReturnDrop = 6f
  /** A fish's leap: how long, and how far over the water. */
  final val LeapS = 0.75f
  final val LeapCells = 1.3f
  /** How far a tumbleweed rolls from where it lay before it is brought back. */
  final val RollsFar = 26f
  /** How many splashes are kept, and for how long each is drawn. */
  final val Splashes = 12
  final val SplashS = 0.9f
  /** How much higher than a flock on the ground flies one that crosses overhead goes. */
  final val CrossHigher = 60f

  // The wind's way over the map, a step long (Wind.BlowX, BlowY)
  private val blowLen = Math.sqrt(Wind.BlowX * Wind.BlowX + Wind.BlowY * Wind.BlowY).toFloat
  private[render] val BlowX = Wind.BlowX / blowLen
  private[render] val BlowY = Wind.BlowY / blowLen

  // The ways a hopper tries when the way it wants is shut: straight, then further and further to either side
  private val Turns = Array(0f, 0.9f, -0.9f, 1.75f, -1.75f)
  private val TurnCos = Turns.map(a => Math.cos(a).toFloat)
  private val TurnSin = Turns.map(a => Math.sin(a).toFloat)

  @inline private[render] def mix(a: Int, b: Int, salt: Int): Int = {
    var h = a * 374761393 + b * 668265263 + salt * 1911520717
    h = (h ^ (h >>> 13)) * 1274126177
    h ^ (h >>> 16)
  }

  private def inside(w: WorldData, cx: Int, cy: Int): Boolean = cx >= 0 && cy >= 0 && cx < w.width && cy < w.height

  /** Whether (x, y) is water to swim in or go into: the sea, a pond, the Tangle's black water. */
  def wet(w: WorldData, x: Float, y: Float): Boolean = {
    val cx = Math.round(x); val cy = Math.round(y)
    inside(w, cx, cy) && {
      val t = w.getTile(cx, cy)
      (t eq Tile.Water) || (t eq Tile.DeepWater) || (t eq Tile.Blackwater)
    }
  }

  /**
   * A kind of creature: what it looks like (`look`: a row of sprites/wildlife.png by its name; none for one
   * that is only a light), how it goes on (`way`), and its numbers. `least` to `most` of it share a home, each
   * up to `spread` cells off it; it keeps within `roam` cells of it; it goes at `pace` cells a second, and at
   * `bolt` from whoever comes within `shy` cells; `size` is how big its picture is drawn (1 is its own size);
   * `height` is how high it hops, flies or leaps, in units; `strides` how many strides it takes to a cell gone
   * (a hopper's four pictures each: push, stretch, gather, land), or for one in the air how many beats of its
   * picture there are to a second.
   */
  final class Kind(val name: String, val look: String, val way: Int, val least: Int, val most: Int,
                   val spread: Float, val roam: Float, val pace: Float, val bolt: Float, val shy: Float,
                   val size: Float, val height: Float, val strides: Float,
                   /** A hopper that goes in bounds (a rabbit, a frog), not flat along the ground (a crab). */
                   val hops: Boolean = false,
                   /** A hopper that goes into water it runs into, and is gone. */
                   val swims: Boolean = false,
                   /** One that lives on the water, not the land. */
                   val afloat: Boolean = false,
                   /** ...and only out on the deep. */
                   val deep: Boolean = false,
                   /** A paddler whose head goes under now and then. */
                   val dips: Boolean = false,
                   /** How long one that flutters hangs where it got to before it makes for somewhere else. */
                   val rest: Float = 1f,
                   /** How its picture is turned in the air: [[TurnNone]], [[TurnRight]] (drawn flying to the right, and
                     * turned the way it flies), [[TurnUp]] (drawn head up). */
                   val turns: Int = 0,
                   /** One that is a light: drawn as one, over the dark (a wisp, a glowing moth), in this colour. */
                   val glow: Int = 0,
                   /** Drawn under the water's surface, faint (a koi). */
                   val under: Boolean = false) {
    /** Always in the air: drawn over everything, never sorted among the walls. */
    val airborne: Boolean = way == Flutter || way == Soarer

    /** Whether one of this kind may be at (x, y): on ground to walk on, or for one afloat on its water. */
    def keeps(w: WorldData, x: Float, y: Float): Boolean = {
      val cx = Math.round(x); val cy = Math.round(y)
      if (!inside(w, cx, cy)) false
      else if (airborne) true
      else {
        val t = w.getTile(cx, cy)
        if (afloat) { if (deep) t eq Tile.DeepWater else (t eq Tile.Water) || (t eq Tile.DeepWater) || (t eq Tile.Blackwater) }
        else t.walkable && (t ne Tile.GateFloor) && (t ne Tile.Threshold)
      }
    }
  }
  final val TurnNone = 0
  final val TurnRight = 1
  final val TurnUp = 2

  /** A kind at home: on plots whose home cell is one of these grounds, on `share` of them. */
  final class Home(val kind: Kind, val share: Float, val grounds: Seq[Tile]) {
    private val on = new Array[Boolean](256)
    grounds.foreach(t => on(t.id & 0xFF) = true)
    def lives(tileId: Int): Boolean = on(tileId & 0xFF)
  }

  /** A zone's wildlife: what is at home where, and what crosses its sky. */
  final class Fauna(val homes: Array[Home], val crossers: Kind) {
    /**
     * What lives on plot (px, py) of `world`, or null: the plot's home cell is a hash of it, and the ground
     * there says which of the zone's kinds may be at home on it; another hash picks among them by their
     * shares, most plots going to none. `howMuch` under 1 leaves that share of the plots that have something.
     * Nothing in a town but what flies or pecks (its streets are its people's), nothing on a border's gate.
     */
    def homeOf(world: WorldData, px: Int, py: Int, salt: Int, howMuch: Float): Home = {
      val cx = Fauna.homeCellX(px, py, salt); val cy = Fauna.homeCellY(px, py, salt)
      if (cx < 1 || cy < 1 || cx >= world.width - 1 || cy >= world.height - 1) return null
      if (howMuch < 1f && ((mix(px, py, salt + 7) >>> 8) & 0xFFFF) >= howMuch * 65536f) return null
      val id = world.getTile(cx, cy).id
      val r = ((mix(px, py, salt + 5) >>> 8) & 0xFFFF) * (1f / 65536f)
      var cum = 0f
      var k = 0
      while (k < homes.length) {
        val h = homes(k)
        if (h.lives(id)) {
          cum += h.share
          if (r < cum) return if (fits(world, h.kind, cx, cy)) h else null
        }
        k += 1
      }
      null
    }

    private def fits(world: WorldData, k: Kind, cx: Int, cy: Int): Boolean = {
      if (!k.keeps(world, cx.toFloat, cy.toFloat)) return false
      val inTown = world.regionAt(cx, cy) != null
      k.way match {
        case Hopper | Roller => !inTown
        case Paddler if !k.deep && !k.under =>
          // a duck is where it can be seen from the bank: land within a few cells of it
          var near = false
          var d = 2
          while (d <= 5 && !near) {
            var a = 0
            while (a < 8 && !near) {
              val x = cx + Fauna.RingX(a) * d; val y = cy + Fauna.RingY(a) * d
              if (inside(world, x, y) && world.getTile(x, y).walkable) near = true
              a += 1
            }
            d += 1
          }
          near
        case _ => true
      }
    }
  }

  object Fauna {
    private[Wildlife] val RingX = Array(1, 1, 0, -1, -1, -1, 0, 1)
    private[Wildlife] val RingY = Array(0, 1, 1, 1, 0, -1, -1, -1)

    /** The cell of plot (px, py) that is its home. */
    def homeCellX(px: Int, py: Int, salt: Int): Int = px * Plot + ((mix(px, py, salt) >>> 3) & 0x7FFF) % Plot
    def homeCellY(px: Int, py: Int, salt: Int): Int = py * Plot + ((mix(px, py, salt) >>> 17) & 0x7FFF) % Plot

    /** A world with no wildlife: any map a lobby plays, a building's inside. */
    val None = new Fauna(Array.empty, null)

    import Tile._

    // ── The kinds ──
    private def hopper(name: String, look: String, most: Int, pace: Float, bolt: Float, shy: Float, hops: Boolean,
                       swims: Boolean = false, size: Float = 1.2f) =
      new Kind(name, look, Hopper, 1, most, spread = 1.3f, roam = 2.4f, pace = pace, bolt = bolt, shy = shy, size = size,
        height = if (hops) 3.5f else 0f, strides = 1.6f, hops = hops, swims = swims)
    private def birds(name: String, look: String, least: Int, most: Int, size: Float = 1.2f) =
      new Kind(name, look, Flock, least, most, spread = 1.5f, roam = 1.8f, pace = 0f, bolt = 7.5f, shy = 4.2f, size = size,
        height = 95f, strides = 12f, turns = TurnRight)
    private def flutters(name: String, look: String, most: Int, roam: Float, pace: Float, rest: Float, height: Float,
                         flaps: Float, turns: Int, glow: Int = 0, size: Float = 1.05f) =
      new Kind(name, look, Flutter, 1, most, spread = 0.8f, roam = roam, pace = pace, bolt = 0f, shy = 0f, size = size,
        height = height, strides = flaps, rest = rest, turns = turns, glow = glow)
    private def paddler(name: String, look: String, most: Int, size: Float = 1.2f) =
      new Kind(name, look, Paddler, 1, most, spread = 1.2f, roam = 2.6f, pace = 0.55f, bolt = 1.7f, shy = 4f, size = size,
        height = 0f, strides = 1.6f, afloat = true, dips = true)
    private def soarer(name: String, look: String, roam: Float, pace: Float, height: Float, turns: Int = TurnRight,
                       glow: Int = 0, size: Float = 1.4f) =
      new Kind(name, look, Soarer, 1, 1, spread = 0f, roam = roam, pace = pace, bolt = 5.5f, shy = 0f, size = size,
        height = height, strides = 1.3f, turns = turns, glow = glow)

    val Rabbit = hopper("rabbit", "rabbit", 2, 1.6f, 6.6f, 4.6f, hops = true)
    val SnowHare = hopper("snow hare", "hare_snow", 2, 1.6f, 6.6f, 4.6f, hops = true)
    val SandHare = hopper("sand hare", "hare_sand", 1, 1.7f, 7f, 5f, hops = true)
    val DuskRabbit = hopper("dusk rabbit", "rabbit_dusk", 2, 1.6f, 6.6f, 4.6f, hops = true)
    val Crab = hopper("crab", "crab", 3, 1.1f, 4.4f, 3.4f, hops = false, swims = true)
    val BlueCrab = hopper("blue crab", "crab_blue", 2, 1.1f, 4.4f, 3.4f, hops = false, swims = true)
    val SandLizard = hopper("sand lizard", "lizard_sand", 1, 2.4f, 7.5f, 3.6f, hops = false)
    val Gecko = hopper("gecko", "lizard_green", 1, 2.4f, 7.5f, 3.6f, hops = false)
    val Salamander = hopper("salamander", "salamander", 1, 2f, 7f, 3.6f, hops = false)
    val Skitter = hopper("skitter", "skitter", 2, 2.2f, 7.5f, 3.8f, hops = false)
    val Rat = hopper("rat", "rat", 2, 1.9f, 6.4f, 3.6f, hops = false)
    val DarkRat = hopper("dark rat", "rat_dark", 2, 1.9f, 6.4f, 3.6f, hops = false)
    val Frog = hopper("frog", "frog", 2, 1f, 5.2f, 3.1f, hops = true, swims = true, size = 1.1f)
    val BlueFrog = hopper("blue frog", "frog_blue", 1, 1f, 5.2f, 3.1f, hops = true, swims = true, size = 1.1f)
    val RedFrog = hopper("red frog", "frog_red", 1, 1f, 5.2f, 3.1f, hops = true, swims = true, size = 1.1f)

    val Sparrows = birds("sparrows", "sparrow", 3, 5, 1.1f)
    val Crows = birds("crows", "crow", 2, 4, 1.3f)
    val Gulls = birds("gulls", "gull", 2, 4, 1.3f)
    val Doves = birds("doves", "dove", 3, 5)
    val Pigeons = birds("pigeons", "pigeon", 3, 6)
    val Parrots = birds("parrots", "parrot", 2, 3, 1.3f)
    val SnowFinches = birds("snow finches", "finch_snow", 3, 5, 1.1f)
    val Ashbirds = birds("ashbirds", "ashbird", 2, 4)
    val Bluebirds = birds("bluebirds", "bluebird", 2, 4, 1.1f)

    private def butterfly(name: String, look: String, glow: Int = 0) =
      flutters(name, look, 3, roam = 1.8f, pace = 1.6f, rest = 0.9f, height = 12f, flaps = 13.5f, turns = TurnUp, glow = glow)
    val YellowButterflies = butterfly("yellow butterflies", "butterfly_yellow")
    val WhiteButterflies = butterfly("white butterflies", "butterfly_white")
    val OrangeButterflies = butterfly("orange butterflies", "butterfly_orange")
    val BlueButterflies = butterfly("blue butterflies", "butterfly_blue")
    val PinkButterflies = butterfly("pink butterflies", "butterfly_pink")
    val PaleMoths = butterfly("pale moths", "moth_pale", 0xC8D8B0)
    val EmberMoths = butterfly("ember moths", "moth_ember", 0xFF9A3C)
    val NeonMoths = butterfly("neon moths", "moth_neon", 0x78FAF0)
    val BlueDragonflies = flutters("blue dragonflies", "dragonfly_blue", 2, roam = 2.6f, pace = 7f, rest = 1.6f, height = 10f,
      flaps = 20f, turns = TurnRight)
    val RedDragonflies = flutters("red dragonflies", "dragonfly_red", 2, roam = 2.6f, pace = 7f, rest = 1.6f, height = 10f,
      flaps = 20f, turns = TurnRight)
    val Bats = flutters("bats", "bat", 3, roam = 4.5f, pace = 2.6f, rest = 0.7f, height = 34f, flaps = 11f, turns = TurnNone, size = 1.15f)
    val GreenWisps = flutters("green wisps", null, 2, roam = 2.2f, pace = 0.7f, rest = 2.4f, height = 14f, flaps = 1f,
      turns = TurnNone, glow = 0x9CFF8A)
    val BlueWisps = flutters("blue wisps", null, 2, roam = 2.2f, pace = 0.7f, rest = 2.4f, height = 14f, flaps = 1f,
      turns = TurnNone, glow = 0x8AD8FF)

    val Ducks = paddler("ducks", "duck", 3)
    val Swans = paddler("swans", "swan", 2, 1.3f)
    val Mandarins = paddler("mandarin ducks", "duck_mandarin", 2)
    val Koi = new Kind("koi", "koi", Paddler, 1, 3, spread = 1.2f, roam = 2.2f, pace = 0.5f, bolt = 0f, shy = 0f, size = 1.15f,
      height = 0f, strides = 2f, afloat = true, under = true)
    val WhiteKoi = new Kind("white koi", "koi_white", Paddler, 1, 2, spread = 1.2f, roam = 2.2f, pace = 0.5f, bolt = 0f, shy = 0f,
      size = 1.15f, height = 0f, strides = 2f, afloat = true, under = true)
    val Fins = new Kind("a fin", "fin", Paddler, 1, 1, spread = 0f, roam = 5f, pace = 1.1f, bolt = 0f, shy = 0f, size = 1.3f,
      height = 0f, strides = 1.2f, afloat = true, deep = true)
    val Fish = new Kind("fish", "fish", Leaper, 1, 1, spread = 0f, roam = 2.2f, pace = 0f, bolt = 0f, shy = 0f, size = 1.1f,
      height = 15f, strides = 1f, afloat = true)
    val GoldFish = new Kind("gold fish", "fish_gold", Leaper, 1, 1, spread = 0f, roam = 2.2f, pace = 0f, bolt = 0f, shy = 0f,
      size = 1.1f, height = 15f, strides = 1f, afloat = true)

    val Vultures = soarer("a vulture", "vulture", roam = 6.5f, pace = 2.6f, height = 150f)
    val Eagles = soarer("an eagle", "eagle", roam = 7.5f, pace = 3.2f, height = 160f)
    val Albatrosses = soarer("an albatross", "albatross", roam = 8f, pace = 3.4f, height = 150f)
    val Cranes = soarer("a crane", "crane", roam = 7f, pace = 3f, height = 140f)
    val Drones = soarer("a drone", "drone", roam = 4.5f, pace = 1.7f, height = 52f, turns = TurnNone, glow = 0x6EF0FA, size = 1.15f)
    val CityDrones = soarer("a city drone", "drone_city", roam = 4.5f, pace = 1.9f, height = 52f, turns = TurnNone,
      glow = 0xFF5ABE, size = 1.15f)

    private def tumble(name: String, look: String) =
      new Kind(name, look, Roller, 1, 1, spread = 0f, roam = 0f, pace = 0f, bolt = 0f, shy = 0f, size = 1.15f, height = 3f,
        strides = 1.6f)
    val Tumbleweeds = tumble("tumbleweed", "tumbleweed")
    val RustTumbleweeds = tumble("rust tumbleweed", "tumbleweed_rust")

    /** Every kind there is: the sprites' test asks each for its look. */
    val kinds: Seq[Kind] = Seq(Rabbit, SnowHare, SandHare, DuskRabbit, Crab, BlueCrab, SandLizard, Gecko, Salamander, Skitter,
      Rat, DarkRat, Frog, BlueFrog, RedFrog, Sparrows, Crows, Gulls, Doves, Pigeons, Parrots, SnowFinches, Ashbirds, Bluebirds,
      YellowButterflies, WhiteButterflies, OrangeButterflies, BlueButterflies, PinkButterflies, PaleMoths, EmberMoths, NeonMoths,
      BlueDragonflies, RedDragonflies, Bats, GreenWisps, BlueWisps, Ducks, Swans, Mandarins, Koi, WhiteKoi, Fins, Fish, GoldFish,
      Vultures, Eagles, Albatrosses, Cranes, Drones, CityDrones, Tumbleweeds, RustTumbleweeds)

    // ── The grounds, by what lives on them: a zone's wilds turn into the next zone's toward a border, so its
    // table is written by kinds of ground and not by its own tiles alone ──
    private val Green = Seq[Tile](Grass, TallGrass, Moss, LeafLitter, AutumnGrass, RedLeaves, Heather, DeadGrass, Gloam, Glimmer, Turf)
    private val Bloom = Seq[Tile](Flowers, Petals)
    private val Crop = Seq[Tile](Wheat, Furrows, Pumpkins)
    private val Sandy = Seq[Tile](Sand, Shells, Dune, Ripples, Seabed, CoralSand, Wrack)
    private val Bare = Seq[Tile](Dirt, CrackedEarth, Gravel, Rubble, Path, Ash, Cinder, Scoria, Sawdust, Slag, Needles)
    private val Paved = Seq[Tile](Stone, Cobblestone, Slate, StarPaving, Planks, RedPlanks, Asphalt, Metal, Circuit, Pages, Boards,
      Hexstone, Mosaic)
    private val Snowy = Seq[Tile](Snow, SnowDrift, Ice, CrackedIce)
    private val Wet = Seq[Tile](Marsh, Paddy)
    private val Pond = Seq[Tile](Water, Blackwater)
    private val Deep = Seq[Tile](DeepWater)

    private def at(kind: Kind, share: Float, grounds: Seq[Tile]*): Home = new Home(kind, share, grounds.flatten)

    // What lives on a ground a zone's own table says nothing of (another zone's, come in toward a border)
    private val anywhere: Seq[Home] = Seq(
      at(Rabbit, 0.05f, Green), at(Sparrows, 0.06f, Green, Bare, Paved), at(WhiteButterflies, 0.15f, Bloom),
      at(Sparrows, 0.1f, Crop), at(SandLizard, 0.06f, Sandy), at(SnowFinches, 0.07f, Snowy), at(Frog, 0.12f, Wet),
      at(Fish, 0.1f, Pond), at(Ducks, 0.06f, Pond), at(Fish, 0.05f, Deep))

    private def fauna(crossers: Kind, homes: Home*): Fauna = {
      val said = homes.flatMap(_.grounds).toSet
      val rest = anywhere.flatMap { h =>
        val left = h.grounds.filterNot(said)
        if (left.isEmpty) Nil else List(new Home(h.kind, h.share, left))     // (`None` here is the fauna of nowhere)
      }
      new Fauna((homes ++ rest).toArray, crossers)
    }

    // ── The zones: each kind on the grounds it keeps to, on so many plots in a hundred of that ground. About
    // three plots in ten of a zone's own ground have something on them ──
    private val byZone: Map[String, Fauna] = Map(
      "the citadel" -> fauna(Doves,
        at(Rabbit, 0.09f, Green), at(Sparrows, 0.08f, Green), at(YellowButterflies, 0.07f, Green),
        at(WhiteButterflies, 0.04f, Green), at(Bluebirds, 0.03f, Green),
        at(YellowButterflies, 0.22f, Bloom), at(WhiteButterflies, 0.12f, Bloom), at(Rabbit, 0.05f, Bloom),
        at(Sparrows, 0.16f, Crop), at(Crows, 0.08f, Crop), at(Sparrows, 0.1f, Bare, Paved, Sandy),
        at(Ducks, 0.16f, Pond), at(Fish, 0.14f, Pond), at(Fish, 0.07f, Deep)),
      "the wildwood" -> fauna(Bluebirds,
        at(Rabbit, 0.09f, Green), at(Bluebirds, 0.07f, Green), at(OrangeButterflies, 0.07f, Green), at(Frog, 0.04f, Green),
        at(OrangeButterflies, 0.2f, Bloom), at(BlueButterflies, 0.12f, Bloom), at(Rabbit, 0.04f, Bloom),
        at(Bluebirds, 0.08f, Sandy, Bare, Paved), at(Frog, 0.04f, Sandy),
        at(Frog, 0.2f, Wet), at(BlueDragonflies, 0.16f, Wet),
        at(Ducks, 0.12f, Pond), at(Swans, 0.05f, Pond), at(Fish, 0.13f, Pond), at(BlueDragonflies, 0.08f, Pond),
        at(Fish, 0.07f, Deep)),
      "the acropolis" -> fauna(Doves,
        at(Rabbit, 0.06f, Green), at(Doves, 0.09f, Green), at(WhiteButterflies, 0.08f, Green), at(Eagles, 0.012f, Green),
        at(WhiteButterflies, 0.2f, Bloom), at(BlueButterflies, 0.12f, Bloom),
        at(Doves, 0.12f, Paved, Bare), at(SandLizard, 0.09f, Paved, Bare, Sandy), at(Eagles, 0.01f, Paved, Bare),
        at(Fish, 0.12f, Pond), at(Swans, 0.09f, Pond), at(Fish, 0.06f, Deep), at(Fins, 0.008f, Deep)),
      "the aerie" -> fauna(Cranes,
        at(SnowHare, 0.06f, Green), at(Doves, 0.08f, Green), at(WhiteButterflies, 0.08f, Green), at(Bluebirds, 0.05f, Green),
        at(Eagles, 0.02f, Green, Paved, Bare),
        at(WhiteButterflies, 0.22f, Bloom), at(BlueButterflies, 0.1f, Bloom),
        at(Doves, 0.1f, Paved, Bare), at(WhiteButterflies, 0.03f, Paved, Bare), at(SnowFinches, 0.08f, Snowy),
        at(Albatrosses, 0.006f, Seq(Cloud))),
      // the Arcanum's twilight: dusk rabbits and pale moths in its violet grass, bats, the aether's wisps over its turf and
      // its marsh, pigeons on the library's paving (plans/mmo-bigger-world-zone-arcanum.md)
      "the arcanum" -> fauna(Doves,
        at(DuskRabbit, 0.07f, Green), at(PaleMoths, 0.08f, Green), at(BlueButterflies, 0.05f, Green), at(Bats, 0.04f, Green),
        at(BlueWisps, 0.04f, Green), at(Pigeons, 0.1f, Paved, Bare), at(PaleMoths, 0.04f, Paved, Bare),
        at(Frog, 0.12f, Wet), at(BlueWisps, 0.14f, Wet), at(BlueDragonflies, 0.08f, Wet),
        at(Fish, 0.08f, Pond), at(Ducks, 0.06f, Pond), at(Fish, 0.05f, Deep)),
      // the Carnival's seaside downs at dusk: rabbits and butterflies on its turf, sparrows and pigeons picking at the
      // midway's sawdust and the pier's boards, gulls over its beaches and its bay, ducks on its ponds (plans/
      // mmo-bigger-world-zone-carnival.md)
      // the Ironpeaks' worked mountains under the overcast: rabbits and moths on its thin grass, crows and pigeons picking
      // over the slag, the quarry's earth and the steeps' needles, an eagle now and then over all of it, bats about the
      // slag heaps, ducks and fish on its pools (plans/mmo-bigger-world-zone-ironpeaks.md)
      "the ironpeaks" -> fauna(Crows,
        at(Rabbit, 0.05f, Green), at(Sparrows, 0.06f, Green), at(PaleMoths, 0.04f, Green), at(Eagles, 0.015f, Green, Paved, Bare),
        at(Crows, 0.10f, Bare), at(Pigeons, 0.10f, Paved, Bare), at(Bats, 0.03f, Bare),
        at(Frog, 0.06f, Wet), at(Ducks, 0.10f, Pond), at(Fish, 0.1f, Pond), at(Fish, 0.05f, Deep)),
      // the Reef's sea floor in full daylight: crabs everywhere on its seabed, the coral's grit and the stranded weed, blue
      // crabs in its tide flats' mud, gulls over all of it and picking over the drowned city's mosaics and the wrecks'
      // silt, fish left in its pools, and out in the trenches fins and an albatross (plans/mmo-bigger-world-zone-reef.md)
      "the reef" -> fauna(Gulls,
        at(Crab, 0.12f, Sandy), at(Gulls, 0.10f, Sandy), at(SandLizard, 0.03f, Sandy),
        at(Gulls, 0.10f, Paved, Bare), at(Crab, 0.05f, Paved, Bare),
        at(BlueCrab, 0.16f, Wet), at(Gulls, 0.04f, Wet),
        at(Fish, 0.18f, Pond), at(GoldFish, 0.04f, Pond), at(Fish, 0.06f, Deep), at(Fins, 0.02f, Deep), at(Albatrosses, 0.006f, Deep)),
      "the carnival" -> fauna(Gulls,
        at(Rabbit, 0.06f, Green), at(WhiteButterflies, 0.06f, Green), at(Sparrows, 0.06f, Green), at(PaleMoths, 0.03f, Green),
        at(Sparrows, 0.12f, Bare), at(Pigeons, 0.12f, Paved, Bare), at(Gulls, 0.1f, Paved, Sandy), at(Crab, 0.06f, Sandy),
        at(Frog, 0.06f, Wet), at(Ducks, 0.12f, Pond), at(Fish, 0.1f, Pond), at(Gulls, 0.04f, Deep), at(Fish, 0.05f, Deep)),
      "the archipelago" -> fauna(Gulls,
        at(Crab, 0.15f, Sandy), at(Gulls, 0.1f, Sandy), at(Gulls, 0.12f, Paved), at(Crab, 0.05f, Paved),
        at(YellowButterflies, 0.08f, Green), at(Gecko, 0.06f, Green, Bare), at(Parrots, 0.08f, Green), at(Gulls, 0.06f, Bare),
        at(BlueCrab, 0.14f, Wet), at(Frog, 0.08f, Wet),
        at(Fish, 0.14f, Pond), at(Fish, 0.06f, Deep), at(Fins, 0.02f, Deep), at(Albatrosses, 0.006f, Deep)),
      "the cinderlands" -> fauna(Ashbirds,
        at(Salamander, 0.09f, Bare, Paved), at(Ashbirds, 0.07f, Bare, Green), at(EmberMoths, 0.09f, Bare, Paved, Green)),
      "the colony" -> fauna(null,
        at(Skitter, 0.08f, Bare, Green), at(RustTumbleweeds, 0.06f, Bare), at(NeonMoths, 0.06f, Bare, Green, Paved),
        at(Drones, 0.016f, Bare), at(Drones, 0.03f, Paved), at(Skitter, 0.05f, Paved)),
      "the dunes" -> fauna(Sparrows,
        at(SandLizard, 0.08f, Sandy), at(Tumbleweeds, 0.06f, Sandy, Bare), at(SandHare, 0.04f, Sandy), at(Vultures, 0.014f, Sandy, Bare, Paved),
        at(SandLizard, 0.1f, Bare, Paved),
        at(SandHare, 0.09f, Green), at(YellowButterflies, 0.09f, Green), at(Sparrows, 0.1f, Green),
        at(Fish, 0.12f, Pond), at(Ducks, 0.1f, Pond)),
      "the hollow" -> fauna(Crows,
        at(DuskRabbit, 0.08f, Green), at(Crows, 0.09f, Green), at(PaleMoths, 0.07f, Green), at(Bats, 0.05f, Green),
        at(Frog, 0.12f, Wet), at(GreenWisps, 0.14f, Wet),
        at(Crows, 0.09f, Bare, Paved), at(DarkRat, 0.07f, Bare, Paved), at(PaleMoths, 0.04f, Bare, Paved),
        at(Crows, 0.16f, Crop), at(DarkRat, 0.05f, Crop), at(Fish, 0.1f, Pond)),
      "the metropolis" -> fauna(Pigeons,
        at(DarkRat, 0.08f, Paved, Bare), at(Pigeons, 0.09f, Paved, Bare), at(NeonMoths, 0.05f, Paved),
        at(CityDrones, 0.018f, Paved), at(Pigeons, 0.1f, Green, Bloom), at(NeonMoths, 0.07f, Green, Bloom),
        at(Fish, 0.05f, Pond)),
      "the necropolis" -> fauna(Crows,
        at(Rat, 0.06f, Green), at(Crows, 0.09f, Green), at(PaleMoths, 0.07f, Green), at(Bats, 0.06f, Green),
        at(Rat, 0.08f, Bare, Paved), at(Crows, 0.08f, Bare, Paved), at(Bats, 0.04f, Bare, Paved), at(PaleMoths, 0.04f, Bare, Paved),
        at(BlueWisps, 0.18f, Wet), at(Frog, 0.08f, Wet), at(Fish, 0.08f, Pond)),
      "the shogunate" -> fauna(Cranes,
        at(Rabbit, 0.06f, Green), at(Sparrows, 0.08f, Green), at(PinkButterflies, 0.08f, Green), at(WhiteButterflies, 0.04f, Green),
        at(PinkButterflies, 0.2f, Bloom), at(Sparrows, 0.08f, Bloom),
        at(Frog, 0.16f, Wet), at(RedDragonflies, 0.14f, Wet), at(Cranes, 0.015f, Wet),
        at(Sparrows, 0.1f, Paved, Bare), at(SnowFinches, 0.06f, Snowy),
        at(Koi, 0.16f, Pond), at(Mandarins, 0.1f, Pond), at(GoldFish, 0.08f, Pond), at(WhiteKoi, 0.06f, Pond),
        at(Fish, 0.06f, Deep)),
      "the tangle" -> fauna(Parrots,
        at(BlueFrog, 0.06f, Green), at(RedFrog, 0.05f, Green), at(BlueButterflies, 0.1f, Green), at(Parrots, 0.07f, Green),
        at(Gecko, 0.06f, Green),
        at(Frog, 0.12f, Wet), at(RedDragonflies, 0.12f, Wet), at(BlueFrog, 0.06f, Wet),
        at(BlueButterflies, 0.28f, Bloom), at(Gecko, 0.09f, Paved, Bare), at(Parrots, 0.05f, Paved, Bare),
        at(BlueDragonflies, 0.12f, Pond), at(Fish, 0.08f, Pond), at(Fish, 0.05f, Deep)),
      "the tundra" -> fauna(Gulls,
        at(SnowHare, 0.08f, Snowy), at(SnowFinches, 0.1f, Snowy), at(Albatrosses, 0.007f, Snowy),
        at(SnowFinches, 0.1f, Green, Bare, Paved), at(SnowHare, 0.05f, Green, Bare, Paved),
        at(Fish, 0.12f, Pond), at(Fish, 0.06f, Deep), at(Fins, 0.014f, Deep)))

    /** The wildlife of `world`: its zone's by its name (a zone of the MMO's world), or none. */
    def of(world: WorldData): Fauna =
      if (world == null || world.name == null) None else byZone.getOrElse(world.name.toLowerCase, None)

    /** The zones that have any, by their names in lower case: for the tests. */
    def zones: Iterable[String] = byZone.keys
  }
}
