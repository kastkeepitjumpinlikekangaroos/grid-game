package com.gridgame.client.render
package world

import com.gridgame.client.game.Gold

/**
 * Gold lying on the ground in the MMO's world (design/mmo.md, *Gold*): what a mob dropped as it
 * died, or a player did, there for whoever walks over it first. Each pile is a few of the items'
 * coins (ItemSprites) lying flat on its cell, more of them the more it is worth, drawn in the depth
 * pass among the walls and whoever stands by it; its shadow and the light it sheds lie on the ground
 * with the ground ([[drawGroundMarks]]). A pile from `Gold.SumFrom` up has its sum written over it,
 * with the name plates ([[drawOverlay]]): that is what is worth crossing a fight for.
 *
 * It is tossed up as it falls, a glint comes and goes on it while it lies, and it goes in a few
 * sparks when someone takes it ([[drawGone]]). Everything that moves is placed by the frame's clock,
 * each pile in its own time. Allocates nothing per frame.
 */
private[render] final class GoldPilePainter(ctx: RenderContext) {
  import ctx._
  import GoldPilePainter._

  // The next of the client's piles seen to go that hasn't been shown going
  private var goneRead = 0L

  // The sums to write over the big piles drawn this frame: where (the zoomed world's units), and what
  private val sumX = new Array[Double](MaxSums)
  private val sumY = new Array[Double](MaxSums)
  private val sumText = new Array[String](MaxSums)
  private var sums = 0

  def beginFrame(): Unit = sums = 0

  @inline private def onScreen(sx: Float, sy: Float): Boolean =
    sx > -60f && sx < canvasW + 60f && sy > -60f && sy < canvasH + 80f

  /** How far a pile first seen `age` ms ago has come into being: tossed up and landing over PopMs. */
  @inline private def popOf(age: Long): Float =
    if (age >= PopMs) 1f else if (age <= 0L) 0f else age.toFloat / PopMs

  /** Each pile's shadow, and the light it sheds on the ground: drawn with the ground, so a wall in
    * front of it covers them. */
  def drawGroundMarks(): Unit = {
    val piles = client.goldPiles
    if (piles.isEmpty) return
    val now = frameTimeMs
    beginShapes()
    val it = piles.values().iterator()
    while (it.hasNext) {
      val p = it.next()
      val sx = worldToScreenX(p.x, p.y).toFloat
      val sy = worldToScreenY(p.x, p.y).toFloat
      if (onScreen(sx, sy)) {
        val n = coinsOf(p.amount)
        val k = Math.min(1f, popOf(now - p.fellAtMs) * 1.4f)
        shapeBatch.fillOvalSoft(sx, sy + 1f, (9f + 2.2f * n) * k, (4f + 0.8f * n) * k, 0.02f, 0.01f, 0.05f, 0.34f * k, 0f, 14)
      }
    }
    // Light only where the maps' own lights show: in daylight it washed sand and snow toward white
    if (!projectileLights) return
    shapeBatch.setAdditiveBlend(true)
    val lit = piles.values().iterator()
    while (lit.hasNext) {
      val p = lit.next()
      val sx = worldToScreenX(p.x, p.y).toFloat
      val sy = worldToScreenY(p.x, p.y).toFloat
      if (onScreen(sx, sy)) {
        val n = coinsOf(p.amount)
        shapeBatch.fillOvalSoft(sx, sy, 20f + 3f * n, 9f + 1.4f * n, GoldR, GoldG, GoldB, 0.20f, 0f, 16)
      }
    }
    shapeBatch.setAdditiveBlend(false)
  }

  /** A pile in the depth pass: its coins, back to front, and a glint now and then. */
  def draw(p: Gold.Pile): Unit = {
    val coin = ItemSprites.coin
    val now = frameTimeMs
    val gx = worldToScreenX(p.x, p.y).toFloat
    val gy = worldToScreenY(p.x, p.y).toFloat
    val n = coinsOf(p.amount)
    val u = popOf(now - p.fellAtMs)
    // Tossed up as it falls: an arc, landing as it comes to its size
    val toss = if (u < 1f) TossUnits * Math.sin(Math.PI * u).toFloat else 0f
    val scale = 0.45f + 0.55f * u
    // (No light of its own in the light map: a dozen piles in view were a dozen lights, a millisecond
    // of the GPU's frame on the render bench, for a glow the ground marks already give the dark maps)
    if (coin == null) {
      beginShapes()
      shapeBatch.fillOvalSoft(gx, gy - 3f - toss, 7f * scale, 4.5f * scale, GoldR, GoldG, GoldB, 0.95f, 0.5f, 12)
    } else {
      beginSprites()
      val at = OffsetsFor(n)
      var i = 0
      while (i < n) {
        // Each a coin lying flat: its cell drawn wider than tall, so the disc is an oval on the ground
        val w = CoinW * scale
        val h = CoinH * scale
        val cx = gx + at(i * 2) * scale
        val cy = gy - 3f + at(i * 2 + 1) * scale - toss * (1f - 0.12f * i)
        spriteBatch.draw(coin, cx - w * 0.5f, cy - h * 0.5f, w, h)
        i += 1
      }
      // Its glint: a twinkle that comes and goes on it, each pile in its own time
      if (u >= 1f) {
        val t = now + ((p.id * 0x9E3779B1) >>> 1) % GlintPeriodMs
        val phase = t % GlintPeriodMs
        if (phase < GlintMs) {
          val g = phase.toFloat / GlintMs
          val s = Math.sin(Math.PI * g).toFloat
          val gs = GlintSize * (0.35f + 0.65f * s)
          val twinkle = ItemSprites.twinkle
          if (twinkle != null) spriteBatch.drawRotated(twinkle, gx + at(0) - 3f - gs * 0.5f, gy - 7f + at(1) - gs * 0.5f, gs, gs,
            (g - 0.5f) * 1.1f, 1f, 1f, 1f, Math.min(1f, s * 1.8f))
        }
      }
    }
    if (p.label != null && sums < MaxSums) {
      sumX(sums) = gx
      sumY(sums) = gy - SumAbove - toss
      sumText(sums) = p.label
      sums += 1
    }
  }

  /**
   * The piles seen to go since the last frame (the client's `goldGone`), each in a few sparks where
   * it lay: bright for one someone took, a few dim ones for one that lay too long. Over the terrain,
   * after the depth pass. One heard too long ago to have been seen going is only counted.
   */
  def drawGone(): Unit = {
    val log = client.goldGone
    val heard = log.heard
    if (goneRead > heard) goneRead = heard
    if (goneRead < log.oldest) goneRead = log.oldest
    val now = frameTimeMs
    while (goneRead < heard) {
      val at = log.time(goneRead)
      if (at > now + 50L) return
      if (now - at < GoneStaleMs) {
        val sx = worldToScreenX(log.x(goneRead), log.y(goneRead)).toFloat
        val sy = worldToScreenY(log.x(goneRead), log.y(goneRead)).toFloat - 4f
        if (onScreen(sx, sy)) {
          val taken = log.source(goneRead) != Gold.TakenByNobody
          val count = if (taken) 5 + coinsOf(log.amount(goneRead)) else 3
          var k = 0
          while (k < count) {
            val angle = (k + rng.nextFloat()) * (Math.PI.toFloat * 2f / count)
            val speed = if (taken) 30f + rng.nextFloat() * 36f else 10f + rng.nextFloat() * 10f
            combatParticles.emit(sx + Math.cos(angle).toFloat * 4f, sy + Math.sin(angle).toFloat * 2.5f,
              Math.cos(angle).toFloat * speed, Math.sin(angle).toFloat * speed * 0.6f - (if (taken) 26f else 8f),
              plife = 0.3f + rng.nextFloat() * 0.25f,
              pr = GoldR, pg = GoldG, pb = GoldB,
              palpha = if (taken) 0.95f else 0.5f, psize = 1.4f + rng.nextFloat() * 1.2f,
              pgravity = 40f, pdrag = 1.6f, additive = projectileLights, pkind = ParticleSystem.KIND_SPARK)
            k += 1
          }
        }
      }
      goneRead += 1
    }
  }

  /** Over the finished frame, in the overlay's units (with the name plates): the sum over each big
    * pile, in gold with the damage numbers' outline, one size on the screen at any zoom. */
  def drawOverlay(): Unit = {
    if (sums == 0) return
    val k = overlayScale
    val scale = SumUnits / fontMedium.fontSize
    beginSprites()
    var i = 0
    while (i < sums) {
      val text = sumText(i)
      val w = fontMedium.measureWidth(text, scale)
      fontMedium.drawTextOutlinedHeavy(spriteBatch, text, (sumX(i) * k).toFloat - w / 2f,
        (sumY(i) * k).toFloat - fontMedium.charHeight * scale, GoldTextR, GoldTextG, GoldTextB, overlayAlpha, scale)
      i += 1
    }
  }
}

private[render] object GoldPilePainter {
  /** How long a pile takes to land as it falls, and how high it is tossed. */
  val PopMs = 340L
  val TossUnits = 13f
  /** A coin lying flat: the items' coin, its cell drawn this wide and this tall (the disc is about
    * two thirds of its cell: about fifteen units by nine on the ground). */
  val CoinW = 23f
  val CoinH = 14f
  /** How far over the ground a big pile's sum is written, and how tall, in the overlay's units. */
  val SumAbove = 20f
  val SumUnits = 11.5f
  private val MaxSums = 24
  // A pile heard to go longer ago than this wasn't seen going
  private val GoneStaleMs = 400L
  private val GlintPeriodMs = 2300L
  private val GlintMs = 480L
  private val GlintSize = 13f

  final val GoldR = 1f; final val GoldG = 0.80f; final val GoldB = 0.26f
  final val GoldTextR = 1f; final val GoldTextG = 0.831f; final val GoldTextB = 0.4f

  /** How many coins a pile of so much is drawn as: one for what a rat drops, three for what a yeti
    * does, five for a quest's worth, seven for a fortune. */
  def coinsOf(amount: Int): Int = if (amount < 15) 1 else if (amount < 50) 3 else if (amount < 250) 5 else 7

  // Where each coin of a pile lies about its cell's middle (x, y pairs, back to front), by how many
  private val One: Array[Float] = Array(0f, 0f)
  private val Three: Array[Float] = Array(-6f, -2f, 6f, -1f, 0f, 3f)
  private val Five: Array[Float] = Array(0f, -6f, -9f, -2f, 8f, -2f, -4f, 3f, 5f, 3f)
  private val Seven: Array[Float] = Array(-5f, -8f, 6f, -8f, -11f, -2f, 0f, -3f, 11f, -2f, -5f, 4f, 6f, 4f)
  private def OffsetsFor(n: Int): Array[Float] = if (n <= 1) One else if (n <= 3) Three else if (n <= 5) Five else Seven
}
