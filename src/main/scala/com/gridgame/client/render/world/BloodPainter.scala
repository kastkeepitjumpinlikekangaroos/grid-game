package com.gridgame.client.render
package world

import com.gridgame.client.game.HitLog

/**
 * The blood a hit draws (render/CLAUDE.md, *A hit draws blood*). Every hit the client hears
 * ([[collect]], from its HitLog) spurts from where its target is drawn, Blood working out each drop;
 * the drops in the air are drawn over the frame with the other effects ([[drawAir]]), and the splats
 * they leave on the ground with the ground ([[drawGround]]), under the traps, the players' shadows
 * and anything standing in front of them.
 *
 * Blood is drawn opaque, deep red and inked, never added as light: the hit's own flash is a glow in
 * the colour of what struck, which on sand and snow added next to nothing, and in a firefight was one
 * glow among the shots' and the blasts'.
 */
private[render] final class BloodPainter(ctx: RenderContext) {
  import ctx._
  import Blood._
  import BloodPainter._

  val blood = new Blood
  // How many of the client's hits have been taken
  private var seen = 0L
  private val _xs = new Array[Float](Math.max(SplatPoints, BurstPoints))
  private val _ys = new Array[Float](Math.max(SplatPoints, BurstPoints))
  private val _tail = new Array[Float](2)
  private val _tailY = new Array[Float](2)

  /** Every hit heard since the last frame, spurted from where its target is drawn now. */
  def collect(): Unit = {
    val log = client.hitLog
    val heard = log.heard
    var n = Math.max(seen, log.oldest)
    while (n < heard) {
      take(log, n)
      n += 1
    }
    seen = heard
  }

  private def take(log: HitLog, n: Long): Unit = {
    val time = log.time(n)
    // Long over: heard before this renderer drew anything, or while it drew no world (the game over)
    if (frameTimeMs - time >= LifeMs) return
    val pType = log.projectileType(n)
    if (dropsFor(pType) == 0) return
    val target = log.target(n)
    if (target == null) return
    var wx = 0.0; var wy = 0.0; var lift = 0.0
    if (target == client.getLocalPlayerId) {
      wx = camera.visualX; wy = camera.visualY
      if (wx.isNaN || wy.isNaN) { val pos = client.getLocalPosition; wx = pos.getX; wy = pos.getY }
      if (client.isAirborne)
        lift = PlayerPainter.airLiftAt(frameTimeMs, client.getAirborneFrom, client.getAirborneUntil)
    } else {
      val p = client.getPlayers.get(target)
      if (p == null) return
      if (entityCollector.getRemoteVisualPos(target)) { wx = entityCollector.lastRVX; wy = entityCollector.lastRVY }
      else { val pos = p.getPosition; wx = pos.getX; wy = pos.getY }
      if (p.isAirborne) lift = PlayerPainter.airLiftAt(frameTimeMs, p.getAirborneFrom, p.getAirborneUntil)
    }
    // Nobody could see it before it is gone
    val sx = worldToScreenX(wx, wy); val sy = worldToScreenY(wx, wy)
    if (sx < -canvasW || sx > 2 * canvasW || sy < -canvasH || sy > 2 * canvasH) return
    blood.spurt(time, wx, wy, lift, log.x(n), log.y(n), log.dx(n), log.dy(n), pType, seedOf(target, time, n),
      client.getWorld)
  }

  /** Is spurt `s` near enough the screen for anything of it to show? */
  private def near(s: Int): Boolean = {
    val bx = blood.bodyX(s).toDouble; val by = blood.bodyY(s).toDouble
    val sx = worldToScreenX(bx, by); val sy = worldToScreenY(bx, by)
    sx > -Margin && sx < canvasW + Margin && sy > -Margin && sy < canvasH + Margin
  }

  /** The splats, oldest first, so a new one lies over an old. */
  def drawGround(): Unit = {
    val newest = blood.newestHit
    if (newest == NoHit || frameTimeMs - newest >= LifeMs) return
    beginShapes()
    var k = 0
    while (k < MaxSpurts) {
      val s = blood.oldestFirst(k)
      val hit = blood.hitTime(s)
      if (hit != NoHit) {
        val age = frameTimeMs - hit
        if (age >= 0 && age < LifeMs && near(s)) {
          val t = age / 1000f
          val fade = if (age < FadeFromMs) 1f else 1f - (age - FadeFromMs).toFloat / (LifeMs - FadeFromMs)
          val n = blood.drops(s)
          var d = 0
          while (d < n) {
            val i = blood.drop(s, d)
            val landed = t - blood.landsAfter(i)
            if (landed >= 0f && blood.splats(i)) drawSplat(i, landed, fade)
            d += 1
          }
        }
      }
      k += 1
    }
  }

  /** Drop `i`'s splat, `since` seconds after it landed: a puddle inked round its edge in a darker red,
    * splashing out a little past its size as it lands, wet and glossy and darkening as it dries, a
    * fleck or two thrown past a big one; faded by `fade`. */
  private def drawSplat(i: Int, since: Float, fade: Float): Unit = {
    val lx = blood.landX(i).toDouble; val ly = blood.landY(i).toDouble
    val cx = worldToScreenX(lx, ly).toFloat; val cy = worldToScreenY(lx, ly).toFloat
    if (cx < -20f || cx > canvasW + 20f || cy < -20f || cy > canvasH + 20f) return
    val grow = if (since < SplashS) splashAt(since / SplashS) else 1f
    val dry = Math.min(1f, since / DryS)
    val r = WetR + (DryR - WetR) * dry
    val g = WetG + (DryG - WetG) * dry
    val b = WetB + (DryB - WetB) * dry
    val rr = RimWetR + (RimDryR - RimWetR) * dry
    val a = SplatA * fade
    var k = 0
    while (k < SplatPoints) {
      _xs(k) = cx + blood.outlineX(i, k) * grow
      _ys(k) = cy + blood.outlineY(i, k) * grow
      k += 1
    }
    // Glossy at its heart while it is wet, up toward the light, and dark at its edge: one fan
    val wet = if (since < SheenS) 1f - since / SheenS else 0f
    val hr = r + (SheenR - r) * wet; val hg = g + (SheenG - g) * wet; val hb = b + (SheenB - b) * wet
    shapeBatch.fillFanShaded(cx - 0.8f * grow * wet, cy - 0.5f * grow * wet, _xs, _ys, SplatPoints, RimInner,
      hr, hg, hb, a, r, g, b, a, rr, rr * 0.06f, rr * 0.12f, a)
    var f = 0
    while (f < 2) {
      val fr = blood.fleckR(i, f)
      if (fr > 0f)
        shapeBatch.fillOval(cx + blood.fleckX(i, f) * grow, cy + blood.fleckY(i, f) * grow, fr, fr * 0.62f,
          (r + rr) * 0.5f, (g + rr * 0.06f) * 0.5f, (b + rr * 0.12f) * 0.5f, a, 6)
      f += 1
    }
    // and a hard shine on a big one while it is wet
    if (wet > 0f && blood.radius(i) > 1f)
      shapeBatch.fillOval(cx - 1.7f * grow, cy - 0.9f * grow, 1.0f * grow, 0.5f * grow, 1f, 0.92f, 0.92f,
        Math.min(1f, wet * 1.4f) * fade, 6)
  }

  /** The spurts still in the air: every drop not yet landed. */
  def drawAir(): Unit = {
    val newest = blood.newestHit
    if (newest == NoHit || frameTimeMs - newest >= AirMs) return
    beginShapes()
    var k = 0
    while (k < MaxSpurts) {
      val s = blood.oldestFirst(k)
      val hit = blood.hitTime(s)
      if (hit != NoHit) {
        val age = frameTimeMs - hit
        if (age >= 0 && age < AirMs && near(s)) drawSpurt(s, age)
      }
      k += 1
    }
  }

  private def drawSpurt(s: Int, age: Long): Unit = {
    val t = age / 1000f
    val n = blood.drops(s)
    if (age < BurstMs && n > 0) drawBurst(s, age / BurstMs.toFloat)
    var d = 0
    while (d < n) {
      val i = blood.drop(s, d)
      if (t < blood.landsAfter(i)) drawDrop(i, t)
      d += 1
    }
  }

  /** Drop `i` in the air `t` seconds after its hit: a glossy teardrop of red, inked, its tail drawn
    * out behind it the faster it goes (and up from it as it hangs at the top of its arc), a shine on
    * its lit side. */
  private def drawDrop(i: Int, t: Float): Unit = {
    blood.flight(i, t)
    val hx = worldToScreenX(blood.x, blood.y).toFloat
    val hy = worldToScreenY(blood.x, blood.y).toFloat - blood.z
    blood.velocity(i, t)
    val speed = Math.sqrt(blood.vsx * blood.vsx + blood.vsy * blood.vsy).toFloat
    val r = blood.radius(i) * DropScale
    val len = Math.max(r * 1.3f, Math.min(r * 6f, speed * StretchS))
    val bx = if (speed > 1f) -blood.vsx / speed else 0f
    val by = if (speed > 1f) -blood.vsy / speed else -1f
    _tail(0) = hx + bx * len; _tailY(0) = hy + by * len
    _tail(1) = hx; _tailY(1) = hy
    shapeBatch.strokePolylineTapered(_tail, _tailY, 2, 0.6f, (r + InkW) * 2f, InkR, InkG, InkB, InkA, InkA)
    shapeBatch.fillOval(hx, hy, r + InkW, r + InkW, InkR, InkG, InkB, InkA, 8)
    _tail(0) = hx + bx * (len - InkW); _tailY(0) = hy + by * (len - InkW)
    shapeBatch.strokePolylineTapered(_tail, _tailY, 2, 0.2f, r * 2f, BodyR, BodyG, BodyB, 1f, 1f)
    shapeBatch.fillOval(hx, hy, r, r, BodyR, BodyG, BodyB, 1f, 8)
    if (r > ShineFrom) shapeBatch.fillOval(hx - r * 0.38f, hy - r * 0.38f, r * 0.34f, r * 0.3f, 1f, 0.82f, 0.84f, 0.95f, 6)
  }

  /** Spurt `s`'s splash where the blow landed, `t` of the way through it: a star of red flung out from
    * the wound, inked, a pale heart in it, popping out and shrinking away. */
  private def drawBurst(s: Int, t: Float): Unit = {
    val i = blood.drop(s, 0)
    blood.flight(i, 0f)
    val cx = worldToScreenX(blood.x, blood.y).toFloat
    val cy = worldToScreenY(blood.x, blood.y).toFloat - blood.z
    val size = (if (t < 0.3f) 0.4f + 2f * t else 1f - (t - 0.3f) * 0.75f) * BurstR * (0.8f + 0.06f * blood.drops(s))
    val a = if (t < 0.65f) 1f else 1f - (t - 0.65f) / 0.35f
    val turn = (s * 7 % BurstPoints)
    var k = 0
    while (k < BurstPoints) {
      val j = (k + turn) % BurstPoints
      _xs(k) = cx + BurstX(j) * size; _ys(k) = cy + BurstY(j) * size
      k += 1
    }
    shapeBatch.fillFanShaded(cx - size * 0.12f, cy - size * 0.12f, _xs, _ys, BurstPoints, 0.7f,
      1f, 0.62f, 0.64f, a, BodyR, BodyG, BodyB, a, InkR, InkG, InkB, a)
  }

  /** A new life, or a new match: nothing drawn from before it carries on. */
  def reset(): Unit = blood.clear()
}

private[render] object BloodPainter {
  /** The longest a drop is in the air: thrown up hardest from a figure knocked up highest (BloodTest). */
  val AirMs = 900L
  /** How far off the screen a spurt's figure may be with some of it still showing, in units. */
  private val Margin = 80.0

  // A drop: a teardrop of red with an ink rim, drawn DropScale its radius in units, out behind it by how
  // far it goes in StretchS (the blood drop item's crimson, and its wine for the ink)
  private val InkR = 0.26f; private val InkG = 0.01f; private val InkB = 0.04f; private val InkA = 0.95f
  private val InkW = 0.55f
  private val BodyR = 0.86f; private val BodyG = 0.09f; private val BodyB = 0.15f
  private val DropScale = 1.4f
  // A drop this big or bigger (a spurt's first, which is its biggest) has a shine on it
  private val ShineFrom = 1.25f * 1.4f
  private val StretchS = 0.03f
  // The splash at the wound: a star of this many points, this far out in units, for this long
  private val BurstMs = 120L
  private val BurstR = 6.5f
  private val BurstPoints = 10
  private val BurstX: Array[Float] = Array.tabulate(BurstPoints)(k => ((if (k % 2 == 0) 1.0 else 0.42) * Math.cos(k * Math.PI * 2 / BurstPoints)).toFloat)
  private val BurstY: Array[Float] = Array.tabulate(BurstPoints)(k => ((if (k % 2 == 0) 0.8 else 0.34) * Math.sin(k * Math.PI * 2 / BurstPoints)).toFloat)
  // A splat: splashing out past its size and back for SplashS as it lands, darkening as it dries over
  // DryS, its rim the outer fifth of it, a gloss on it while wet
  private val WetR = 0.8f; private val WetG = 0.07f; private val WetB = 0.12f
  private val DryR = 0.44f; private val DryG = 0.03f; private val DryB = 0.06f
  private val RimWetR = 0.36f; private val RimDryR = 0.24f
  private val RimInner = 0.74f
  private val SplatA = 0.95f
  private val SplashS = 0.12f
  private val DryS = 1.8f
  private val SheenR = 1f; private val SheenG = 0.4f; private val SheenB = 0.42f
  private val SheenS = 1.2f

  /** How big a splat is `t` of the way through its landing: from a little under half, past its size
    * and back. */
  private def splashAt(t: Float): Float = {
    val u = t - 1f
    0.45f + 0.55f * (1f + 2.4f * u * u * u + 1.4f * u * u)
  }
}
