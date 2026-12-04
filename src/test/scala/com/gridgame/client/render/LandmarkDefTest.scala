package com.gridgame.client.render

import com.gridgame.common.Constants
import org.junit.Assert._
import org.junit.Test

import java.io.{File, FileReader}
import javax.imageio.ImageIO

/**
 * A landmark as the renderer takes it (LandmarkDef: the very big things of the MMO's wonders, design/mmo.md,
 * *Wonders*): the upright strips its art is drawn in and how deep each is, which is what puts whoever walks
 * round one in front of the part they are in front of and behind the rest; and that the art
 * scripts/generate_landmarks.py draws is what `sprites/landmarks/landmarks.json` says of it.
 */
class LandmarkDefTest {
  private val Strip = Constants.ISO_HALF_W

  /** A landmark `w` units wide whose anchor is `ax` across it, standing on `cells` and passing over `under`. */
  private def mark(w: Int, ax: Int, cells: Seq[(Int, Int)], under: Seq[(Int, Int)] = Nil): LandmarkDef =
    new LandmarkDef("test", "test.png", w, 200, ax, 180, cells.flatMap(c => Seq(c._1, c._2)).toArray,
      under.flatMap(c => Seq(c._1, c._2)).toArray, Array(0, 0, w, 180), null, Array.empty, Array.empty)

  /** A footing `w` by `h` cells whose nearest corner is the anchor. */
  private def rect(w: Int, h: Int): Seq[(Int, Int)] = for (j <- 0 until h; i <- 0 until w) yield (-i, -j)

  /** The diagonal the strip over column `u` (cells with `x - y == u`) is drawn on, from the anchor's. */
  private def depthOver(d: LandmarkDef, u: Int): Int = d.depthAt((d.ax + u * Strip).toFloat)

  @Test def aStripIsAsDeepAsTheNearestCellOfFootingInItsColumn(): Unit = {
    val d = mark(240, 120, rect(3, 3))
    // down the middle the anchor itself; a column either side, the cell beside it, a diagonal back; then two
    assertEquals(0, depthOver(d, 0))
    assertEquals(-1, depthOver(d, 1)); assertEquals(-1, depthOver(d, -1))
    assertEquals(-2, depthOver(d, 2)); assertEquals(-2, depthOver(d, -2))
    assertEquals(0, d.nearest); assertEquals(-2, d.furthest)
  }

  @Test def whatOverhangsItsFootingIsAsDeepAsTheFootingsEnd(): Unit = {
    // a footing five columns wide under art eleven wide: the columns past it are no nearer than its ends
    val d = mark(240, 120, rect(3, 3))
    for (u <- 3 to 5) { assertEquals(-2, depthOver(d, u)); assertEquals(-2, depthOver(d, -u)) }
  }

  @Test def anOblongFootingIsNearerDownItsLongSide(): Unit = {
    // six cells along x and two along y, the anchor its nearest corner: the columns to the left are the
    // cells along its near side, each a diagonal further back
    val d = mark(400, 260, rect(6, 2))
    for (i <- 0 to 5) assertEquals(-i, depthOver(d, -i))
    assertEquals(-1, depthOver(d, 1))
    assertEquals("past its right end", -1, depthOver(d, 3))
  }

  @Test def anArchIsAsDeepAsTheGroundItPassesOver(): Unit = {
    // a foot four cells either side of a way along x, the way under it: each column of the way is as deep
    // as the way's own cell there, so the arch is one upright plane across the way
    val d = mark(240, 120, Seq((0, 4), (0, -4)), (-3 to 3).map(y => (0, y)))
    for (u <- -4 to 4) assertEquals(s"column $u", -u, depthOver(d, u))
  }

  @Test def aColumnWithNoCellTakesTheColumnBesideIt(): Unit = {
    // two feet two columns apart and nothing between: the column between is as near as the nearer of them
    val d = mark(160, 80, Seq((0, 0), (1, -1)))   // columns 0 and 2
    assertEquals(0, depthOver(d, 0)); assertEquals(0, depthOver(d, 2))
    assertEquals(0, depthOver(d, 1))
  }

  @Test def whoeverStandsInFrontOfAColumnIsDrawnOverItAndWhoeverStandsBehindUnder(): Unit = {
    // The depth pass draws a diagonal's blocks, then a landmark's strips filed on it, then whoever stands on
    // it (GLGameRenderer): so a strip is under whoever is on its diagonal or a nearer one, and over the rest
    val rng = new java.util.Random(11)
    for (_ <- 0 until 200) {
      val (w, h) = (1 + rng.nextInt(7), 1 + rng.nextInt(7))
      val cells = rect(w, h)
      val d = mark(40 * (w + h) + 80, 20 * w + 40, cells)
      for ((cx, cy) <- cells) {
        val u = cx - cy
        val column = cells.filter(c => c._1 - c._2 == u).map(c => c._1 + c._2)
        // a cell out on the same column of the screen, nearer than all of its footing and further than all
        val front = column.max + 2
        val behind = column.min - 2
        assertTrue(s"${w}x$h column $u: in front", depthOver(d, u) <= front)
        assertTrue(s"${w}x$h column $u: behind", depthOver(d, u) > behind)
      }
    }
  }

  @Test def itsRunsAreItsArtFromEdgeToEdgeOnceEach(): Unit = {
    for (d <- Seq(mark(240, 120, rect(3, 3)), mark(400, 260, rect(6, 2)), mark(236, 118, Seq((0, 4), (0, -4)), (-3 to 3).map(y => (0, y))),
                  mark(96, 48, rect(2, 2)), mark(50, 10, Seq((0, 0))))) {
      assertTrue(d.runCount >= 1)
      assertEquals("from its left edge", 0, d.runX0(0))
      assertEquals("to its right", d.w, d.runX1(d.runCount - 1))
      for (i <- 1 until d.runCount) {
        assertEquals("each begins where the last ended", d.runX1(i - 1), d.runX0(i))
        assertNotEquals("and is at another depth", d.runDepth(i - 1), d.runDepth(i))
      }
      for (i <- 0 until d.runCount; x <- d.runX0(i) until d.runX1(i))
        assertEquals(s"a run's depth is its strips' (x $x)", d.depthAt(x + 0.5f), d.runDepth(i))
    }
  }

  // -- the art ------------------------------------------------------------------------------------

  private lazy val all: Map[String, LandmarkDef] = {
    val r = new FileReader(LandmarkDefs.Index)
    try LandmarkDefs.read(r) finally r.close()
  }

  @Test def everyLandmarkInTheIndexHasItsPicture(): Unit = {
    assertTrue("there are landmarks", all.nonEmpty)
    val scale = LandmarkDefs.scale
    for ((kind, d) <- all) {
      assertEquals(kind, d.kind)
      val img = ImageIO.read(new File(LandmarkDefs.Dir + d.file))
      assertNotNull(s"$kind: ${d.file}", img)
      // the landmark, and beside it its glow if it has one
      assertEquals(s"$kind is as wide as the index says", d.w * scale * (if (d.glow != null) 2 else 1), img.getWidth)
      // ...and one that moves, its pictures one under the other
      assertEquals(s"$kind is as tall", d.h * scale * d.frames, img.getHeight)
      assertTrue(s"$kind: a few pictures, shown a few a second", d.frames >= 1 && d.frames <= 12 && d.fps > 0f && d.fps <= 20f)
      assertTrue(s"$kind sways a few units at the most", d.sway >= 0f && d.sway <= 8f)
      // the game reads a little past a picture's edge where it is filtered and halved: each of them keeps its
      // top and its foot clear
      if (d.frames > 1) for (f <- 0 until d.frames; x <- 0 until d.w * scale; row <- Seq(0, 1, 2, 3, d.h * scale - 4, d.h * scale - 3, d.h * scale - 2, d.h * scale - 1))
        assertTrue(s"$kind: picture $f is clear at its top and foot", (img.getRGB(x, f * d.h * scale + row) >>> 24) < 40)
      assertTrue(s"$kind has an alpha channel", img.getColorModel.hasAlpha)
      // (LandmarkSprites halves it twice)
      assertTrue(s"$kind halves twice", (d.w * scale) % 4 == 0 && (d.h * scale) % 4 == 0)
    }
  }

  @Test def oneThatMovesShowsItsPicturesInTurnRoundAndRound(): Unit = {
    def moving(frames: Int, fps: Float) = new LandmarkDef("mill", "mill.png", 80, 120, 40, 100, Array(0, 0), Array.empty,
      Array(0, 0, 80, 100), null, Array.empty, Array.empty, frames, fps)
    val still = moving(1, 8f)
    for (ms <- Seq(0L, 999L, 123456789L)) assertEquals("one that stands still has the one", 0, still.frameAt(ms, 0L))
    val mill = moving(6, 5f)
    // five a second: each for a fifth of a second, in order, and round again
    assertEquals(Seq(0, 0, 1, 1, 2, 2, 3, 3, 4, 4, 5, 5, 0, 0, 1), (0 until 15).map(k => mill.frameAt(k * 100L, 0L)))
    // each landmark in its own time
    assertEquals(mill.frameAt(0L, 400L), mill.frameAt(400L, 0L))
    assertNotEquals(mill.frameAt(0L, 0L), mill.frameAt(0L, 400L))
    // a clock at any time, before 1970 too, and over the hour it is taken round: never off its pictures
    for (ms <- Seq(-1L, -3600001L, 3599999L, 3600000L, Long.MaxValue / 2, 1700000000123L); own <- Seq(0L, 977L, 31L * 977L)) {
      val f = mill.frameAt(ms, own)
      assertTrue(s"picture $f at $ms", f >= 0 && f < 6)
    }
    // the hour comes round with no picture skipped: the last of it, then the first
    assertEquals(5, mill.frameAt(3599999L, 0L))
    assertEquals(0, mill.frameAt(3600000L, 0L))
  }

  @Test def theIndexSaysWhichMoveAndWhichSway(): Unit = {
    val text = """{"scale": 2, "landmarks": {
      "mill": {"file": "mill.png", "w": 80, "h": 120, "ax": 40, "ay": 100, "cells": [[0, 0]], "frames": 6, "fps": 5.0,
               "curio": {"lands": ["pasture"], "many": 5, "on": "land"}},
      "kite": {"file": "kite.png", "w": 80, "h": 120, "ax": 40, "ay": 100, "cells": [[0, 0]], "sway": 6.0},
      "rock": {"file": "rock.png", "w": 80, "h": 120, "ax": 40, "ay": 100, "cells": [[0, 0]]}}}"""
    val read = LandmarkDefs.read(new java.io.StringReader(text))
    assertEquals((6, 5f, 0f), (read("mill").frames, read("mill").fps, read("mill").sway))
    assertEquals((1, 6f), (read("kite").frames, read("kite").sway))
    assertEquals((1, 0f), (read("rock").frames, read("rock").sway))
  }

  @Test def everyLandmarkStandsOnSomethingUnderItsOwnArt(): Unit = {
    for ((kind, d) <- all) {
      assertTrue(s"$kind stands on cells", d.cells.length >= 2)
      assertTrue(s"$kind's anchor is in its picture", d.ax >= 0 && d.ax <= d.w && d.ay >= 0 && d.ay <= d.h)
      val cells = d.cells.grouped(2).map(c => (c(0), c(1))).toSeq
      assertEquals(s"$kind: no cell twice", cells.size, cells.distinct.size)
      val under = d.under.grouped(2).map(c => (c(0), c(1))).toSeq
      assertTrue(s"$kind passes over no cell it stands on", under.forall(c => !cells.contains(c)))
      // every cell it stands on is under its picture: the middle of the cell's diamond is inside it
      for ((cx, cy) <- cells) {
        val x = d.ax + (cx - cy) * Constants.ISO_HALF_W
        val y = d.ay + (cx + cy) * Constants.ISO_HALF_H
        assertTrue(s"$kind: its cell ($cx, $cy) is under its art", x >= 0 && x <= d.w && y >= 0 && y <= d.h)
      }
      assertTrue(s"$kind: what hides us is inside its picture", d.body(0) >= 0 && d.body(1) >= 0 && d.body(2) <= d.w && d.body(3) <= d.h &&
        d.body(0) < d.body(2) && d.body(1) < d.body(3))
      for (l <- d.lights) assertTrue(s"$kind: a light's strength and width", l.strength > 0f && l.strength <= 1f && l.width > 0f)
      for (e <- d.emitters) assertTrue(s"$kind: an emitter throws a few a second", e.rate > 0f && e.rate <= 40f)
      if (d.glow != null) assertTrue(s"$kind: its glow rises and falls", d.glow.periodMs >= 200 && d.glow.lo >= 0f && d.glow.hi <= 1f && d.glow.lo <= d.glow.hi)
    }
  }
}
