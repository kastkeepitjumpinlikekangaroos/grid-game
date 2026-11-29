package com.gridgame.client.render
package world

import com.gridgame.client.i18n.Messages
import com.gridgame.common.Constants

/**
 * Being drunk, as everyone sees it (design/mmo.md, *Taverns*; render/CLAUDE.md, *The MMO's taverns*): whoever
 * drank is drawn drinking it, and whoever is drunk hiccups; the drinker's own screen has beer's bubbles rising up
 * its sides. Their figure's sway and hop are `PlayerPainter`'s (from
 * `DrunkLook`), the view's sway and its wobble the renderer's and the composite's.
 *
 *  - **Drinking** ([[drawDrinking]], in the depth pass, after the drinker's figure, so in front of it): the
 *    tavern's mug comes up from their hip to their mouth, tips back, three gulps, foam flying off its rim, and
 *    down again and gone, with a puff of bubbles as it comes away: [[DrunkLook.DrinkMs]] from the DRANK.
 *  - **Hiccups** ([[note]] in the depth pass, [[drawOverlay]] over the finished frame with the name plates, so
 *    the grade never dims them and they are one size at any zoom): "hic!" popping out beside the head as they
 *    hop, rising and fading. (Bubbles rising off a drunk head were tried, and on the screen they were specks on
 *    the name plates over it.)
 *  - **Beer goggles** ([[drawScreen]], in the HUD's units, under the HUD): bubbles rising up the sides of the
 *    drinker's own screen, more the drunker.
 *
 * All of it is a function of the frame's time, when they drank and how drunk they are (DrunkLook): nothing is
 * kept from frame to frame but the notes, in arrays, and nothing is allocated.
 */
private[render] final class DrunkPainter(ctx: RenderContext) {
  import ctx._
  import DrunkPainter._

  // The heads noted this frame: where (the zoomed world's units), whose seed, how drunk
  private val noteX = new Array[Double](MaxNotes)
  private val noteY = new Array[Double](MaxNotes)
  private val noteSeed = new Array[Int](MaxNotes)
  private val noteDrunk = new Array[Float](MaxNotes)
  private var notes = 0

  // "hic!", in the player's language: made once
  private var sHic: String = _

  def beginFrame(): Unit = notes = 0

  /** Someone `drunk` (0 to 1) with the seed `seed` stands with their feet at (screenX, screenY) this frame: their
    * hiccups are drawn over the finished frame. */
  def note(screenX: Double, screenY: Double, seed: Int, drunk: Float): Unit = {
    if (drunk <= 0.01f || notes >= MaxNotes) return
    noteX(notes) = screenX
    noteY(notes) = screenY
    noteSeed(notes) = seed
    noteDrunk(notes) = drunk
    notes += 1
  }

  // ── Drinking ───────────────────────────────────────────────────────────

  /**
   * Whoever stands with their feet at (screenX, screenY), facing left or not, drinking the drink they drank at
   * `drankAt`: the mug in their hand, as far through drinking it as the frame is. Nothing once it is done.
   */
  def drawDrinking(screenX: Double, screenY: Double, drankAt: Long, faceLeft: Boolean): Unit = {
    val now = frameTimeMs
    if (!DrunkLook.drinking(drankAt, now)) return
    val mug = ItemSprites.mug
    if (mug == null) return
    val t = now - drankAt
    val side = if (faceLeft) -1f else 1f
    val mid = (screenY - Constants.PLAYER_MIDDLE_ABOVE_FEET).toFloat
    val sx = screenX.toFloat
    // At the hip, and at the mouth
    val restX = sx + side * 13f; val restY = mid + 5f
    val mouthX = sx + side * 8.5f; val mouthY = mid - 9f
    val tipped = -side * 1.05f
    var x = 0f; var y = 0f; var angle = 0f; var scale = 1f; var alpha = 1f
    if (t < DrunkLook.RaiseMs) {
      val k = easeOut(t.toFloat / DrunkLook.RaiseMs)
      x = restX + (mouthX - restX) * k; y = restY + (mouthY - restY) * k
      angle = tipped * k
      scale = 0.55f + 0.45f * k
      alpha = Math.min(1f, t / 80f)
    } else if (t < DrunkLook.LowerFromMs) {
      // Three gulps: tipped a little further back and up with each
      val g = (t - DrunkLook.RaiseMs).toFloat / (DrunkLook.LowerFromMs - DrunkLook.RaiseMs) * DrunkLook.Gulps
      val gulp = Math.abs(Math.sin(Math.PI * g)).toFloat
      x = mouthX; y = mouthY - 1.3f * gulp
      angle = tipped * (1f + 0.16f * gulp)
    } else {
      val k = easeIn((t - DrunkLook.LowerFromMs).toFloat / (DrunkLook.DrinkMs - DrunkLook.LowerFromMs))
      x = mouthX + (restX - mouthX) * k; y = mouthY + (restY - mouthY) * k
      angle = tipped * (1f - k)
      alpha = 1f - k * k
    }
    val size = MugUnits * scale
    beginSprites()
    spriteBatch.drawRotated(mug, x - size / 2f, y - size / 2f, size, size, angle, 1f, 1f, 1f, alpha)

    // Foam flying off its rim while it is tipped, and a puff of bubbles as it comes away from the mouth
    beginShapes()
    var i = 0
    while (i < Flecks) {
      val launch = DrunkLook.RaiseMs + 60L + i * 115L
      val age = t - launch
      if (age >= 0L && age < FleckMs) {
        val h = hash(drankAt, i)
        // From the rim: the mug's top, turned as the mug was as it flew
        val rimX = x + Math.sin(angle).toFloat * size * 0.34f
        val rimY = y - Math.cos(angle).toFloat * size * 0.34f
        val dir = (-Math.PI / 2 + (((h & 0xFF) / 255f) - 0.5f) * 2.2f + side * 0.35f).toFloat
        val speed = 28f + ((h >>> 8) & 0xFF) / 255f * 30f
        val s = age / 1000f
        val fx = rimX + Math.cos(dir).toFloat * speed * s
        val fy = rimY + Math.sin(dir).toFloat * speed * s + 0.5f * FleckGravity * s * s
        val r = 1.3f + ((h >>> 16) & 0xFF) / 255f * 1.0f
        val a = alpha * (1f - age.toFloat / FleckMs)
        shapeBatch.fillOvalSmooth(fx, fy, r, r, FoamR, FoamG, FoamB, a)
      }
      i += 1
    }
    val puff = t - (DrunkLook.LowerFromMs - 60L)
    if (puff >= 0L && puff < PuffMs) {
      val p = puff.toFloat / PuffMs
      var b = 0
      while (b < PuffBubbles) {
        val ang = (b * (2 * Math.PI / PuffBubbles) + 0.4).toFloat
        val rr = 3f + 13f * easeOut(p)
        val bx = mouthX + Math.cos(ang).toFloat * rr
        val by = mouthY - 2f + Math.sin(ang).toFloat * rr * 0.7f - 6f * p
        val br = 1.1f + 0.9f * p
        shapeBatch.strokeOvalSmooth(bx, by, br, br, 0.7f, FoamR, FoamG, FoamB, 0.85f * (1f - p))
        b += 1
      }
    }
  }

  // ── Over the finished frame ────────────────────────────────────────────

  /** Each noted head's hiccups, in the overlay's units (WorldOverlayPainter). */
  def drawOverlay(): Unit = {
    if (notes == 0) return
    if (sHic == null) sHic = Messages.t("hic!")
    val k = overlayScale
    val now = frameTimeMs
    // "hic!", popping out beside the head as they hop
    beginSprites()
    var i = 0
    while (i < notes) {
      val age = DrunkLook.hiccupAge(noteDrunk(i), now, noteSeed(i))
      if (age >= 0) {
        val start = DrunkLook.hiccupStart(now, age)
        val side = DrunkLook.hiccupSide(start, noteSeed(i))
        val pop = if (age < 120) 1.35f - 0.35f * (age / 120f) else 1f
        val scale = HicUnits / fontMedium.fontSize * pop
        val a = (if (age < 550) 1f else 1f - (age - 550) / 350f) * overlayAlpha
        val w = fontMedium.measureWidth(sHic, scale)
        val cx = (noteX(i) * k).toFloat + side * 17f
        val cy = ((noteY(i) - 34.0) * k).toFloat - age * 0.02f
        val tx = if (side < 0) cx - w else cx
        fontMedium.drawTextOutlinedHeavy(spriteBatch, sHic, tx, cy - fontMedium.charHeight * scale / 2f,
          HicR, HicG, HicB, a, scale)
      }
      i += 1
    }
  }

  // ── The drinker's own screen ───────────────────────────────────────────

  /**
   * Beer goggles: bubbles rising up the sides of a window `screenW` x `screenH` units, as many as `drunk` (0 to 1)
   * calls for, each a rim of light with a glint, swaying as it rises and bursting short of the top. In the HUD's
   * units, under the HUD.
   */
  def drawScreen(screenW: Int, screenH: Int, drunk: Float): Unit = {
    if (drunk <= 0.02f) return
    val n = Math.round(ScreenBubbles * drunk)
    if (n <= 0) return
    val now = frameTimeMs
    val w = screenW.toFloat; val h = screenH.toFloat
    beginShapes()
    var i = 0
    while (i < n) {
      val s = hash(0x5EEDL, i)
      val u = (s & 0xFFFF) / 65535f
      // Up the sides, and fewer toward the middle
      val x = if (u < 0.5f) u * 0.36f * w else w - (1f - u) * 0.36f * w
      val speed = 40f + ((s >>> 16) & 0xFF) / 255f * 55f
      val r = 3f + ((s >>> 24) & 0xFF) / 255f * 6.5f
      val travel = h + 60f
      val periodMs = Math.max(1L, (travel / speed * 1000f).toLong)
      val p = DrunkLook.phase(now + (s & 0x7FFF), periodMs).toFloat / (2f * Math.PI.toFloat)
      val y = h + 30f - p * travel
      val wobble = Math.sin(p * 11.0 + i).toFloat * (3f + r * 0.6f)
      // Faint as it comes up from the foot, gone short of the top
      val a = Math.min(1f, p / 0.12f) * Math.min(1f, (0.85f - p) / 0.25f) * Math.min(1f, drunk * 1.6f)
      if (a > 0f) {
        val bx = x + wobble
        shapeBatch.fillOvalSmooth(bx, y, r, r, BubbleR, BubbleG, BubbleB, 0.07f * a)
        shapeBatch.strokeOvalSmooth(bx, y, r, r, 1.1f, BubbleR, BubbleG, BubbleB, 0.42f * a)
        shapeBatch.fillOvalSmooth(bx - r * 0.38f, y - r * 0.38f, r * 0.24f, r * 0.24f, 1f, 1f, 1f, 0.75f * a)
      }
      i += 1
    }
  }

  private def easeOut(t: Float): Float = { val c = Math.max(0f, Math.min(1f, t)); 1f - (1f - c) * (1f - c) }
  private def easeIn(t: Float): Float = { val c = Math.max(0f, Math.min(1f, t)); c * c }

  /** A hash of a seed and a number, for each fleck's and bubble's own way. */
  private def hash(seed: Long, i: Int): Int = {
    var h = (seed ^ (seed >>> 32)).toInt * 0x9E3779B9 + i * 0x7F4A7C15
    h ^= h >>> 15
    h *= 0x85EBCA6B
    h ^= h >>> 13
    h
  }
}

private[render] object DrunkPainter {
  /** The most heads drawn hiccupping in a frame: a tavern's worth. */
  final val MaxNotes = 32
  /** How big the mug is drawn in a hand, its cell, in world units (its art about two thirds of that). */
  final val MugUnits = 24f
  // The foam flying off it: how many flecks, how long each flies, and how hard it falls
  final val Flecks = 8
  final val FleckMs = 430L
  final val FleckGravity = 170f
  // The puff as the mug comes away
  final val PuffMs = 360L
  final val PuffBubbles = 6
  // The bubbles up the drinker's screen, at the drunkest
  final val ScreenBubbles = 28
  // "hic!": how tall, in the overlay's units
  final val HicUnits = 13f
  // The foam's white, the bubbles' pale gold, the hiccup's warm white
  final val FoamR = 1f; final val FoamG = 0.98f; final val FoamB = 0.92f
  final val BubbleR = 1f; final val BubbleG = 0.93f; final val BubbleB = 0.72f
  final val HicR = 1f; final val HicG = 0.95f; final val HicB = 0.80f
}
