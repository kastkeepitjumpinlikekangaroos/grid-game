package com.gridgame.client.gl

import org.junit.Assert._
import org.junit.{After, Before, Test}

/**
 * The bloom of a dense scene (DenseBloom, PostProcessor.renderDenseBloom): made from targets half the
 * size each way of the ones every other scene's is made from, for a seventh less of the GPU's frame
 * on a HiDPI display at its own resolution, and to look as it did. What can be said of that without a
 * GPU is said here: which scenes get it, and that its glow is as wide. The two chains are walked
 * along one line of the screen, as their passes sample it, from one bright texel of the half-size
 * extract: its glow's spread (the variance of what it becomes on the screen) is what the eye reads as
 * the glow's size. The golden frames say the rest (2 of 255 at most between the two chains).
 */
class DenseBloomTest {
  @Before def high(): Unit = { RenderQuality.setTier(RenderQuality.HIGH); RenderQuality.configure(Array("--resolution=native")) }
  @After def putBack(): Unit = high()

  private def sceneFor(fbW: Int, fbH: Int, windowW: Int): (Int, Int) = {
    val scale = RenderQuality.sceneScale(fbW, fbH, windowW)
    ((fbW * scale).toInt, (fbH * scale).toInt)
  }

  @Test def onlyASceneWithTwoPixelsToAUnitIsDense(): Unit = {
    // A 4.5K iMac at High, its own resolution: every pixel of the display, two to a unit
    val (w, h) = sceneFor(4480, 2404, 2240)
    assertTrue(DenseBloom.applies(w, h, 2240, 1202))
    // The same display with the world capped at 1440 lines, or at Medium (a pixel to a unit): not
    RenderQuality.configure(Array("--resolution=1440"))
    val (cw, ch) = sceneFor(4480, 2404, 2240)
    assertFalse(s"$cw x $ch", DenseBloom.applies(cw, ch, 2240, 1202))
    RenderQuality.configure(Array("--resolution=native"))
    RenderQuality.setTier(RenderQuality.MEDIUM)
    val (mw, mh) = sceneFor(4480, 2404, 2240)
    assertFalse(s"$mw x $mh", DenseBloom.applies(mw, mh, 2240, 1202))
    // A plain display at High: a pixel to a unit
    RenderQuality.setTier(RenderQuality.HIGH)
    val (pw, ph) = sceneFor(1920, 1080, 1920)
    assertFalse(DenseBloom.applies(pw, ph, 1920, 1080))
    // and no window yet is no scene to speak of
    assertFalse(DenseBloom.applies(64, 64, 0, 0))
  }

  @Test def itsTapsAreAWholeBlur(): Unit = {
    assertEquals(1.0, DenseBloom.Centre + 2.0 * DenseBloom.Side, 1e-6)
    assertTrue(DenseBloom.Offset > 1f && DenseBloom.Offset < 2f) // between the two taps it stands for
    assertTrue(DenseBloom.WideSide > 0f && DenseBloom.WideSide < 0.5f)
  }

  // ── One line of the screen, as the passes sample it ──
  private val N = 512 // scene pixels

  // A bilinear fetch at texel coordinate x (texel k's centre at k + 0.5), clamped at the edges
  private def fetch(a: Array[Double], x: Double): Double = {
    val f = x - 0.5; val i = Math.floor(f).toInt; val t = f - i
    def at(k: Int) = a(Math.max(0, Math.min(a.length - 1, k)))
    at(i) * (1 - t) + at(i + 1) * t
  }
  // A pass into `n` texels reading `src`, its taps `offsets` texels of its own from each texel's centre
  private def pass(src: Array[Double], n: Int, offsets: Seq[Double], weights: Seq[Double]): Array[Double] = {
    val ratio = src.length.toDouble / n
    Array.tabulate(n)(k => offsets.zip(weights).map { case (o, w) => w * fetch(src, (k + 0.5 + o) * ratio) }.sum)
  }
  private def stretched(src: Array[Double]): Array[Double] = pass(src, N, Seq(0.0), Seq(1.0)) // the composite's fetch
  private def spread(a: Array[Double]): Double = {
    val sum = a.sum; val mean = a.indices.map(i => i * a(i)).sum / sum
    a.indices.map(i => (i - mean) * (i - mean) * a(i)).sum / sum
  }

  // The half-size chain's nine taps in five fetches, read out of its shader
  private val plain: (Seq[Double], Seq[Double]) = {
    val numbers = """\d+\.\d+""".r.findAllIn(ShaderProgram.BLUR_FRAG.linesIterator.filterNot(_.contains("#version")).mkString("\n"))
      .map(_.toDouble).toSeq
    // the two offsets as they are declared, then the centre's weight and the two pairs'
    val Seq(o1, o2, w0, w1, w2) = numbers.take(5)
    (Seq(0.0, o1, -o1, o2, -o2), Seq(w0, w1, w1, w2, w2))
  }
  private val dense: (Seq[Double], Seq[Double]) =
    (Seq(0.0, DenseBloom.Offset.toDouble, -DenseBloom.Offset.toDouble),
      Seq(DenseBloom.Centre.toDouble, DenseBloom.Side.toDouble, DenseBloom.Side.toDouble))
  private val wideAcross: (Seq[Double], Seq[Double]) =
    (Seq(0.0, 1.0, -1.0), Seq(1.0 - 2.0 * DenseBloom.WideSide, DenseBloom.WideSide.toDouble, DenseBloom.WideSide.toDouble))
  private val one: (Seq[Double], Seq[Double]) = (Seq(0.0), Seq(1.0))

  /** The glows of one bright texel of the half-size extract at each place it can lie on the dense
    * chain's coarser grid, by `chain`, and their mean spread in scene pixels. */
  private def glow(chain: Array[Double] => Array[Double]): (Double, Seq[Array[Double]]) = {
    val glows = (0 until 4).map { phase =>
      val extract = new Array[Double](N / 2)
      extract(N / 4 + phase) = 1.0
      chain(extract)
    }
    (glows.map(spread).sum / glows.size, glows)
  }

  private def assertAsWide(what: String, was: Array[Double] => Array[Double], is: Array[Double] => Array[Double], within: Double): Unit = {
    val (wasSpread, wasGlows) = glow(was)
    val (isSpread, isGlows) = glow(is)
    assertEquals(s"$what: its spread, in scene pixels squared", wasSpread, isSpread, wasSpread * within)
    // and as much light in it, wherever the texel lay
    wasGlows.zip(isGlows).foreach { case (a, b) => assertEquals(s"$what: its light", a.sum, b.sum, a.sum * 1e-6) }
  }

  @Test def theGlowIsAsWideAsTheHalfSizeChainMadeIt(): Unit = {
    // Half size, nine taps; against the mean of two (the dense extract) at a quarter, and the dense blur
    assertAsWide("the glow",
      e => stretched(pass(e, N / 2, plain._1, plain._2)),
      e => stretched(pass(pass(e, N / 4, one._1, one._2), N / 4, dense._1, dense._2)), within = 0.03)
  }

  @Test def theWideGlowIsAsWideEachWay(): Unit = {
    // Across: a quarter-size pass's nine taps of the half-size extract; against an eighth-size pass's
    // three of the quarter-size one
    assertAsWide("the wide glow across",
      e => stretched(pass(e, N / 4, plain._1, plain._2)),
      e => stretched(pass(pass(e, N / 4, one._1, one._2), N / 8, wideAcross._1, wideAcross._2)), within = 0.05)
    // Down: the pass across leaves its texel's own row (two of the source's under it), then the blur
    assertAsWide("the wide glow down",
      e => stretched(pass(pass(e, N / 4, one._1, one._2), N / 4, plain._1, plain._2)),
      e => stretched(pass(pass(pass(e, N / 4, one._1, one._2), N / 8, one._1, one._2), N / 8, dense._1, dense._2)), within = 0.03)
  }
}
