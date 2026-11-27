package com.gridgame.client.gl

/**
 * The numbers of the bloom a dense scene gets: when a scene is one, and the blur that keeps its glow
 * as wide on the screen from targets half the size each way (PostProcessor.renderDenseBloom;
 * gl/CLAUDE.md, *The bloom of a dense scene*). No GL: DenseBloomTest.
 */
object DenseBloom {
  /** Whether a scene of `sceneW` x `sceneH` pixels, drawn for a window of `windowW` x `windowH` units,
    * has two pixels or more to a unit each way: a HiDPI display at its own resolution, at the tier
    * that draws every pixel of it. */
  def applies(sceneW: Int, sceneH: Int, windowW: Int, windowH: Int): Boolean =
    windowW > 0 && windowH > 0 && sceneW >= 2 * windowW && sceneH >= 2 * windowH

  /** The blur's spread, in texels of its target squared: a Gaussian of this variance, five taps of it.
    * The half-size chain's nine taps spread 2.85 of its texels; here a texel is twice the size, the
    * extract has already taken a 2x2 mean of the half-size one, and the composite stretches the
    * result over four pixels a texel rather than two, which between them leave this much to add for
    * the glow to come out as wide (12.3 scene pixels of variance against 12.2). */
  val Variance = 0.6

  // Five taps in three fetches: the outer pair on each side taken as one, between them in proportion
  // to their weights, which bilinear filtering blends for nothing
  private val w1 = Math.exp(-1.0 / (2 * Variance))
  private val w2 = Math.exp(-4.0 / (2 * Variance))
  private val total = 1.0 + 2 * w1 + 2 * w2

  /** The centre tap's weight. */
  val Centre: Float = (1.0 / total).toFloat
  /** The weight of the tap on each side. */
  val Side: Float = ((w1 + w2) / total).toFloat
  /** How far out the side taps are, in texels of the target. */
  val Offset: Float = ((w1 + 2 * w2) / (w1 + w2)).toFloat

  /** The wide glow's pass across reads the extract, whose texels are half the size of its own: three
    * taps a texel of its own apart (each the two of the extract under it), this much on each side,
    * which spreads it as far across as the nine taps a quarter-size target took of the half-size
    * extract (36 scene pixels of variance against 37). Down, it is the blur above. */
  val WideSide = 0.2f
}
