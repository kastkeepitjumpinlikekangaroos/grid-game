package com.gridgame.client.render

import com.gridgame.client.render.world.LandmarkPainter
import org.junit.Assert._
import org.junit.Test

import java.nio.ByteBuffer

/**
 * Where a landmark's picture is solid (LandmarkMask), and so when it fades for hiding us (LandmarkPainter.hidesUs):
 * only where its art is over us, never where we are seen through it (an arch's opening, under a belly, between
 * legs), which a box round its solid part couldn't tell apart (render/CLAUDE.md, *A landmark is drawn in upright
 * strips*).
 */
class LandmarkMaskTest {
  private val Scale = 2

  /** An arch 80 units wide and 80 tall, at two texels a unit: two pillars 16 wide and a lintel 16 deep over an
    * opening 48 wide, and (`glow`) to its right a glow, solid all over, which hides nobody. */
  private def archPixels(glow: Boolean): (ByteBuffer, Int, Int) = {
    val artW = 80 * Scale; val h = 80 * Scale
    val w = if (glow) artW * 2 else artW
    val px = ByteBuffer.allocate(w * h * 4)
    for (y <- 0 until h; x <- 0 until w) {
      val (ux, uy) = (x / Scale, y / Scale)
      val solid = x >= artW || ux < 16 || ux >= 64 || uy < 16
      px.put((y * w + x) * 4 + 3, (if (solid) 255 else 0).toByte)
    }
    (px, w, h)
  }

  private def arch(glow: Boolean = false): LandmarkMask = {
    val (px, w, h) = archPixels(glow)
    LandmarkMask.of(px, w, h, 80, 80, Scale)
  }

  @Test def aMaskIsSolidWhereThePictureIsAndClearWhereItIsnt(): Unit = {
    val m = arch()
    assertEquals((20, 20), (m.cols, m.rows))
    assertEquals("the opening", 0f, m.share(20f, 24f, 60f, 76f), 0f)
    assertEquals("a pillar", 1f, m.share(0f, 20f, 16f, 80f), 0f)
    assertEquals("the lintel", 1f, m.share(0f, 0f, 80f, 16f), 0f)
    assertEquals("half on a pillar", 0.5f, m.share(8f, 40f, 24f, 72f), 0.01f)
    assertEquals("off the picture is clear", 0f, m.share(100f, 100f, 140f, 140f), 0f)
  }

  @Test def itsGlowHidesNobody(): Unit = {
    // the right half of a picture with a glow is light, laid over the landmark: solid as it is, it is no part of it
    assertEquals(0f, arch(glow = true).share(20f, 24f, 60f, 76f), 0f)
    assertEquals(1f, arch(glow = true).share(0f, 20f, 16f, 80f), 0f)
  }

  /** The arch as a landmark: its feet on the cells either side of a way along y, the way under it. */
  private val def_ = new LandmarkDef("arch", "arch.png", 80, 80, 40, 70, Array(0, 2, 0, -2), Array(0, -1, 0, 0, 0, 1),
    Array(0, 0, 80, 70), null, Array.empty, Array.empty)

  @Test def itFadesWhereItCoversUsAndNotWhereWeAreSeenThroughIt(): Unit = {
    val m = arch()
    // A diagonal behind the arch's plane in the middle of its opening: seen through it, so no fade (a box round
    // its solid part, all the old rule had, said hidden)
    assertFalse(LandmarkPainter.hidesUs(def_, m, 40f, 68f, -1))
    // Behind a pillar: hidden
    assertTrue(LandmarkPainter.hidesUs(def_, m, 8f, 68f, -1))
    // Behind the lintel, standing far enough back that it is over our head and shoulders: hidden
    assertTrue(LandmarkPainter.hidesUs(def_, m, 40f, 30f, -3))
    // In front of it, wherever (its feet are two diagonals either side of its anchor's): never
    assertFalse(LandmarkPainter.hidesUs(def_, m, 8f, 68f, 3))
    assertFalse(LandmarkPainter.hidesUs(def_, m, 40f, 30f, 3))
    // A picture whose mask isn't known yet is taken as solid all over its body
    assertTrue(LandmarkPainter.hidesUs(def_, null, 40f, 68f, -1))
  }
}
