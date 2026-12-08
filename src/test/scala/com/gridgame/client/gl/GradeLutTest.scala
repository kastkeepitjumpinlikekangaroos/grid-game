package com.gridgame.client.gl

import org.junit.Assert._
import org.junit.Test

/**
 * The grade as a table (GradeLut), which the composite reads at Medium and Low where it worked the grade
 * out at every pixel: what can be said of it without a GPU. The table is made by the composite's own lines,
 * its grid's ends are on texel centres, it spans every colour the composite hands the grade there, and
 * read back with the filtering the GPU does, it is within a level of 255 of the arithmetic.
 */
class GradeLutTest {
  // The grade's arithmetic as ShaderProgram's lines do it (GRADE_STEPS), in doubles
  private def grade(r0: Double, g0: Double, b0: Double, tone: Int): Array[Double] = {
    def smooth(x: Double) = { val t = Math.min(Math.max(x, 0.0), 1.0); t * t * (3 - 2 * t) }
    val luma = 0.299 * r0 + 0.587 * g0 + 0.114 * b0
    def tint(x: Double, sh: Double, hi: Double) = (x + sh * (1 - luma)) * (1 - luma) + x * hi * luma
    var c = Array(tint(r0, 0.01, 1.03), tint(g0, 0.02, 1.01), tint(b0, 0.05, 0.96))
    val cl = 0.299 * c(0) + 0.587 * c(1) + 0.114 * c(2)
    val k = smooth(cl) / Math.max(cl, 0.001) * 0.15 + 0.85
    c = c.map(_ * k)
    c = if (tone == 1) c.map(x => Math.min(Math.max((x * (2.51 * x + 0.03)) / (x * (2.43 * x + 0.59) + 0.14), 0.0), 1.0))
        else c.map(x => Math.min(x, 0.8) + 0.2 * (1 - Math.exp(-Math.max(x - 0.8, 0.0) * 5)))
    val pl = 0.299 * c(0) + 0.587 * c(1) + 0.114 * c(2)
    c.map(x => pl + (x - pl) * 0.96)
  }

  private val N = GradeLut.Size

  // The table as the GPU holds it: each point's grade in half floats
  private def table(tone: Int): Array[Float] = {
    val t = new Array[Float](N * N * N * 3)
    for (z <- 0 until N; y <- 0 until N; x <- 0 until N) {
      val v = grade(GradeLut.Lo + x * GradeLut.Step, GradeLut.Lo + y * GradeLut.Step, GradeLut.Lo + z * GradeLut.Step, tone)
      for (ch <- 0 until 3) t(((z * N + y) * N + x) * 3 + ch) = java.lang.Float.float16ToFloat(java.lang.Float.floatToFloat16(v(ch).toFloat))
    }
    t
  }

  // Read as the composite reads it: the colour to texture coordinates, clamped to the edge texels' centres,
  // filtered between the eight round it
  private def read(t: Array[Float], r: Double, g: Double, b: Double): Array[Double] = {
    def coord(c: Double) = {
      val u = Math.min(Math.max(c * GradeLut.Scale + GradeLut.Bias, 0.5 / N), 1 - 0.5 / N)
      u * N - 0.5
    }
    val f = Array(coord(r), coord(g), coord(b))
    val i0 = f.map(x => Math.min(Math.floor(x).toInt, N - 2))
    val w = f.zip(i0).map { case (x, i) => x - i }
    val out = new Array[Double](3)
    for (dz <- 0 to 1; dy <- 0 to 1; dx <- 0 to 1) {
      val wt = (if (dx == 1) w(0) else 1 - w(0)) * (if (dy == 1) w(1) else 1 - w(1)) * (if (dz == 1) w(2) else 1 - w(2))
      val at = (((i0(2) + dz) * N + (i0(1) + dy)) * N + (i0(0) + dx)) * 3
      for (ch <- 0 until 3) out(ch) += wt * t(at + ch)
    }
    out
  }

  @Test def theGridsEndsAreOnTexelCentres(): Unit = {
    assertEquals(0.5 / N, GradeLut.Lo * GradeLut.Scale + GradeLut.Bias, 1e-6)
    assertEquals(1 - 0.5 / N, GradeLut.Hi * GradeLut.Scale + GradeLut.Bias, 1e-6)
    assertEquals(GradeLut.Hi, GradeLut.Lo + (N - 1) * GradeLut.Step, 1e-5)
  }

  @Test def itSpansWhatReachesTheGrade(): Unit = {
    // At Medium and Low: the scene (0 to 1), the bloom screened over it (still at most 1), and the light map
    // multiplying it by min(light * 1.6, 1.2); nothing under black without the sharpen
    assertTrue(GradeLut.Lo <= 0f)
    assertTrue(GradeLut.Hi >= 1.2f)
  }

  @Test def itIsMadeByTheCompositesOwnLines(): Unit = {
    def steps(src: String) = {
      val from = src.indexOf("// Warm-cool color grading")
      val to = src.indexOf("color = mix(vec3(postLuma), color, 0.96);")
      assertTrue(src, from >= 0 && to > from)
      src.substring(from, to)
    }
    val composite = ShaderProgram.compositeFrag(bloom = true, wideBloom = false, sharpen = false, grain = true,
      lightMap = true, tone = 1, distort = false, hurt = false, overlay = false)
    assertEquals(steps(composite), steps(ShaderProgram.gradeLutFrag(1)))
    assertTrue(ShaderProgram.gradeLutFrag(0).contains("#define TONE 0"))
  }

  @Test def readBackItIsWithinALevelOfTheArithmetic(): Unit = {
    val rnd = new scala.util.Random(7)
    for (tone <- 0 to 1) {
      val t = table(tone)
      var worst = 0; var sum = 0.0; var n = 0
      def check(r: Double, g: Double, b: Double): Unit = {
        val a = grade(r, g, b, tone); val l = read(t, r, g, b)
        for (ch <- 0 until 3) {
          def level(x: Double) = Math.round(Math.min(Math.max(x, 0.0), 1.0) * 255).toInt
          worst = Math.max(worst, Math.abs(level(a(ch)) - level(l(ch))))
          sum += Math.abs(a(ch) - l(ch)) * 255; n += 1
        }
      }
      for (_ <- 0 until 20000) check(rnd.nextDouble(), rnd.nextDouble(), rnd.nextDouble())
      for (_ <- 0 until 5000) check(rnd.nextDouble() * 1.2, rnd.nextDouble() * 1.2, rnd.nextDouble() * 1.2)
      for (_ <- 0 until 5000) { val v = rnd.nextDouble(); check(v, v * (0.9 + 0.2 * rnd.nextDouble()), v * (0.9 + 0.2 * rnd.nextDouble())) }
      assertTrue(s"tone $tone: $worst levels of 255 at the worst", worst <= 1)
      assertTrue(s"tone $tone: ${sum / n} of a level on average", sum / n < 0.1)
    }
  }
}
