package com.gridgame.client.render

import java.util.UUID

/**
 * How being drunk looks (design/mmo.md, *Taverns*; render/CLAUDE.md, *The MMO's taverns*): every motion of it a
 * function of how drunk someone is (0 to 1: `Drunkenness.intensity`), the frame's time and a seed of who they
 * are, so frames at any rate draw it the same, the golden frames' stopped clock draws one moment of it, and
 * nothing is carried from one frame to the next. Each motion turns on a period of whole milliseconds, its phase
 * the time over that period's remainder, so it never jumps however long the client has run. No GL:
 * `DrunkLookTest`.
 *
 *  - **Everyone's figure** sways ([[lean]]: a shear about the feet, and the body a little from side to side,
 *    [[sway]]), hops as they hiccup ([[hop]]), and hiccups now and then once drunk past tipsy ([[hiccupAge]]:
 *    in windows of [[HicWindowMs]], whether and when by a hash of the window and them, likelier the drunker).
 *  - **The drinker's own view** ([[view]], the one instance's): the world sways under the HUD (`viewX`, `viewY`,
 *    the camera's, so the mouse is read into the world where it is drawn), wobbles as if seen through a glass
 *    (`waveX`, `waveY`, the composite's), doubles (`ghostX`, `ghostY`: a second image drifting apart and back
 *    together, the composite's), and its edges close in on a slow beat (`pulse`).
 */
final class DrunkLook {
  // The view's, for the frame: written by `view`, read by the renderer (render thread only)
  var viewX = 0.0
  var viewY = 0.0
  var waveX = 0f
  var waveY = 0f
  var ghostX = 0f
  var ghostY = 0f
  var pulse = 0f

  /**
   * The drinker's own view at `nowMs`, `intensity` drunk, in a window `aspect` times as wide as it is tall: how
   * far it sways (in the widest view's units, as a shake is), the wobble's phases, where the second image is
   * (in the scene's texture's units) and the beat its edges close in on. All nothing for someone sober.
   */
  def view(intensity: Float, nowMs: Long, aspect: Float): Unit = {
    if (intensity <= 0f) {
      viewX = 0.0; viewY = 0.0; ghostX = 0f; ghostY = 0f; pulse = 0f; waveX = 0f; waveY = 0f
      return
    }
    val a = DrunkLook.ViewSway * intensity
    viewX = a * Math.sin(DrunkLook.phase(nowMs, 4100L))
    viewY = a * 0.5 * Math.sin(DrunkLook.phase(nowMs, 2900L) + 0.7)
    waveX = DrunkLook.phase(nowMs, 5300L).toFloat
    waveY = DrunkLook.phase(nowMs, 3700L).toFloat
    // Seeing double: none until past tipsy, then the two images drifting apart and back together, this way
    // and that, further the drunker
    val g = Math.max(0f, (intensity - DrunkLook.GhostFrom) / (1f - DrunkLook.GhostFrom))
    val spread = 0.5 - 0.5 * Math.cos(DrunkLook.phase(nowMs, 6100L))
    val dir = DrunkLook.phase(nowMs, 17000L)
    val r = DrunkLook.GhostApart * g * spread
    ghostX = (r * Math.cos(dir)).toFloat
    ghostY = (r * Math.sin(dir) * aspect).toFloat
    pulse = (0.5 + 0.5 * Math.sin(DrunkLook.phase(nowMs, 1300L))).toFloat
  }
}

object DrunkLook {
  private val TwoPi = Math.PI * 2.0

  /** How far the drinker's view sways at its most, in the widest view's units (a screen is about 1,200). */
  final val ViewSway = 24.0
  /** How drunk before the world doubles, and how far apart its two images get at the most (of the screen's
    * width). */
  final val GhostFrom = 0.25f
  final val GhostApart = 0.011
  /** How far a figure leans at the most, as a shear (its head this many units across for each unit up), and how
    * far it sways from side to side. */
  final val MostLean = 0.17f
  final val MostSway = 1.8f
  /** How drunk before anyone hiccups (a little short of `Drunkenness.lookOf(Drunk)`: tipsy never does), the
    * windows hiccups fall in, and how long one shows. */
  final val HicFrom = 0.55f
  final val HicWindowMs = 3200L
  final val HicMs = 900L
  /** How long a hiccup's hop lasts, and how high it goes, in units. */
  final val HopMs = 170L
  final val HopUnits = 4.5f

  /** Where `nowMs` is in a motion `periodMs` long, in radians: exact, and never jumping. */
  def phase(nowMs: Long, periodMs: Long): Double = Math.floorMod(nowMs, periodMs).toDouble / periodMs * TwoPi

  /** A seed for whoever it is, so each sways and hiccups in their own time. Allocates nothing. */
  def seedOf(id: UUID): Int = if (id == null) 0 else mix(id.hashCode)

  private def mix(h0: Int): Int = {
    var h = h0 * 0x9E3779B9
    h ^= h >>> 16
    h *= 0x85EBCA6B
    h ^= h >>> 13
    h *= 0xC2B2AE35
    h ^ (h >>> 16)
  }

  /** Their own offset into a motion: a share of a period. */
  private def offset(seed: Int, periodMs: Long): Long = ((seed & 0xFFFFL) * periodMs) >>> 16

  /** How far their figure leans at `nowMs`, as a shear (+ to the right): a slow sway, each in their own time,
    * wider the drunker. */
  def lean(intensity: Float, nowMs: Long, seed: Int): Float = {
    if (intensity <= 0f) return 0f
    val p = phase(nowMs + offset(seed, 2400L), 2400L)
    (MostLean * intensity * (0.82 * Math.sin(p) + 0.18 * Math.sin(3.0 * p + 1.3))).toFloat
  }

  /** How far their body is from where it stands, side to side, in units: with the lean, a little behind it. */
  def sway(intensity: Float, nowMs: Long, seed: Int): Float = {
    if (intensity <= 0f) return 0f
    (MostSway * intensity * Math.sin(phase(nowMs + offset(seed, 2400L), 2400L) - 0.6)).toFloat
  }

  /**
   * How long ago they last hiccupped, in ms, if that was within [[HicMs]]; else -1. Only once drunk past
   * [[HicFrom]], in windows of [[HicWindowMs]], each person's windows their own (shifted by their seed, so a room
   * of drunks doesn't hiccup on one beat): in each, whether by a hash of the window and them (a quarter of windows
   * just past it, four in five smashed) and when within it by another. Allocates nothing.
   */
  def hiccupAge(intensity: Float, nowMs: Long, seed: Int): Int = {
    if (intensity < HicFrom) return -1
    val chance = 0.25f + 0.55f * Math.min(1f, (intensity - HicFrom) / (1f - HicFrom))
    val t = nowMs + offset(seed, HicWindowMs)
    // This window, and the one before: a hiccup late in one shows on into the next
    var w = Math.floorDiv(t, HicWindowMs)
    var k = 0
    while (k < 2) {
      val h = mix(seed ^ (w * 0x632BE5ABL).toInt ^ (w >>> 32).toInt)
      if (((h >>> 8) & 0xFFFF) / 65536f < chance) {
        val at = w * HicWindowMs + ((h & 0xFF).toLong * (HicWindowMs - HicMs) >> 8)
        val age = t - at
        if (age >= 0L && age < HicMs) return age.toInt
      }
      w -= 1
      k += 1
    }
    -1
  }

  /** When the hiccup `age` ms old began (to tell one hiccup from the next), given the time now. */
  def hiccupStart(nowMs: Long, age: Int): Long = nowMs - age

  /** Which side of their head a hiccup pops out of: by when it began. */
  def hiccupSide(startMs: Long, seed: Int): Int = if (((mix(seed ^ startMs.toInt) >>> 5) & 1) == 0) -1 else 1

  /** How high a hiccup `age` ms old lifts them, in units: a quick hop and down. */
  def hop(age: Int): Float =
    if (age < 0 || age >= HopMs) 0f else (Math.sin(Math.PI * age / HopMs) * HopUnits).toFloat

  // ── Drinking ───────────────────────────────────────────────────────────

  /** How long drinking a drink is drawn for: up to the mouth, the gulps, and down. */
  final val DrinkMs = 1600L
  final val RaiseMs = 260L
  final val LowerFromMs = 1150L
  final val Gulps = 3

  /** Is someone who drank at `drankAt` still drawn drinking at `nowMs`? */
  def drinking(drankAt: Long, nowMs: Long): Boolean = drankAt > 0L && nowMs >= drankAt && nowMs - drankAt < DrinkMs
}
