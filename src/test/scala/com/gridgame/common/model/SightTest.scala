package com.gridgame.common.model

import com.gridgame.common.Constants
import org.junit.Assert._
import org.junit.Test

/**
 * The sight cells a world told by range is cut into (design/mmo.md, *Told only what is near*): which
 * cell a point is in, which cells a player is told of, the cell the server keeps them in as they
 * walk, and how far apart two players are certain to be told of each other.
 */
class SightTest {
  private val rng = new scala.util.Random(20261121L)

  @Test def aCellIsSquareAlongTheScreensAxes(): Unit = {
    // x - y runs along the screen, x + y down it: a cell is CellSize of each
    val here = Sight.cellOf(100, 40)
    assertEquals(Math.floorDiv(60, Sight.CellSize), Sight.alongOf(here))
    assertEquals(Math.floorDiv(140, Sight.CellSize), Sight.downOf(here))
    // Along the map's diagonal (x and y together) only the place down the screen changes
    assertEquals(Sight.alongOf(here), Sight.alongOf(Sight.cellOf(130, 70)))
    assertNotEquals(Sight.downOf(here), Sight.downOf(Sight.cellOf(130, 70)))
    // West of the diagonal, x - y is negative: cells there too, each its own
    val west = Sight.cellOf(3, 500)
    assertEquals(Math.floorDiv(-497, Sight.CellSize), Sight.alongOf(west))
    assertEquals(Math.floorDiv(503, Sight.CellSize), Sight.downOf(west))
    assertEquals(west, Sight.cell(Sight.alongOf(west), Sight.downOf(west)))
  }

  @Test def everyPointOfAWorldIsInOneCellAndACellHoldsItsSizeOfThem(): Unit = {
    val counts = scala.collection.mutable.Map[Int, Int]().withDefaultValue(0)
    for (x <- 0 until 120; y <- 0 until 120) counts(Sight.cellOf(x, y)) += 1
    assertEquals(120 * 120, counts.values.sum)
    // A cell is a diamond on the map: half its square of the screen's units, to a cell of rounding
    val whole = Sight.CellSize * Sight.CellSize / 2
    assertTrue(s"the biggest holds ${counts.values.max}", counts.values.max <= whole + 1)
    assertTrue(counts.values.exists(_ >= whole))
  }

  @Test def aPlayerIsToldOfTheCellsWithinReachEachWayAndNoOther(): Unit = {
    val here = Sight.cell(10, 20)
    for (a <- -10 to 10; d <- -10 to 10) {
      val there = Sight.cell(10 + a, 20 + d)
      assertEquals(s"$a along, $d down", Math.abs(a) <= Sight.Reach && Math.abs(d) <= Sight.Reach, Sight.sees(here, there))
      assertEquals("either way round", Sight.sees(here, there), Sight.sees(there, here))
    }
    assertFalse("nowhere sees nothing", Sight.sees(Sight.Nowhere, here))
    assertFalse("and nothing sees it", Sight.sees(here, Sight.Nowhere))
  }

  @Test def theCellHoldsUntilItsPlayerIsPastItsEdgeByTheHold(): Unit = {
    // Walking along the screen from the middle of a cell: the server has them in it until they are
    // more than Hold past its far edge, then in the cell they stand in
    val g = Sight.CellSize
    val start = Sight.cellOf(g * 20 + 4, 0) // x - y = 20 cells and 4
    var cell = start
    val edge = g * 21 - 1 // the last x of the cell (y = 0)
    for (x <- g * 20 + 4 to edge + Sight.Hold) {
      cell = Sight.settle(cell, x, 0)
      assertEquals(s"still its cell at x=$x", start, cell)
    }
    val past = edge + Sight.Hold + 1
    cell = Sight.settle(cell, past, 0)
    assertEquals("past the hold, the cell it stands in", Sight.cellOf(past, 0), cell)
    assertNotEquals(start, cell)
    // ...and back over the edge it stays in the new one, the same way
    val back = Sight.settle(cell, edge - Sight.Hold + 1, 0)
    assertEquals("held on the way back too", cell, back)
    assertEquals("someone nowhere is put in the cell they stand in", Sight.cellOf(7, 9), Sight.settle(Sight.Nowhere, 7, 9))
  }

  @Test def eachWayHoldsByItself(): Unit = {
    // Walking down the screen (x and y together) moves the place down it and leaves the other be
    var cell = Sight.cellOf(200, 100)
    val along = Sight.alongOf(cell)
    for (step <- 0 to 60) cell = Sight.settle(cell, 200 + step, 100 + step)
    assertEquals(along, Sight.alongOf(cell))
    assertTrue(Sight.downOf(cell) > Sight.downOf(Sight.cellOf(200, 100)))
  }

  @Test def twoPlayersWithinTheCertainDistanceAreAlwaysToldOfEachOther(): Unit = {
    // Whatever way each walked to where they stand (their cells held as they went), someone within
    // Certain of them along both of the screen's axes is in sight; nobody further than a cell and
    // the hold past the reach is
    var nearest = Int.MaxValue
    for (_ <- 0 until 20000) {
      // A player who walked a while: their cell held behind them
      var x = 300 + rng.nextInt(400)
      var y = 300 + rng.nextInt(400)
      var cell = Sight.cellOf(x, y)
      for (_ <- 0 until rng.nextInt(40)) {
        x += rng.nextInt(3) - 1
        y += rng.nextInt(3) - 1
        cell = Sight.settle(cell, x, y)
      }
      // Something happening at (ex, ey)
      val ex = x + rng.nextInt(201) - 100
      val ey = y + rng.nextInt(201) - 100
      val along = Math.abs((ex - ey) - (x - y))
      val down = Math.abs((ex + ey) - (x + y))
      val told = Sight.sees(cell, Sight.cellOf(ex, ey))
      if (along <= Sight.Certain && down <= Sight.Certain) assertTrue(s"($x,$y) of ($ex,$ey): $along along, $down down", told)
      val most = (Sight.Reach + 1) * Sight.CellSize - 1 + Sight.Hold
      if (along > most || down > most) assertFalse(s"($x,$y) of ($ex,$ey): $along along, $down down", told)
      if (!told) nearest = Math.min(nearest, Math.max(along, down))
    }
    assertTrue(s"nothing nearer than $nearest went untold", nearest > Sight.Certain)
  }

  @Test def aWindowShowsNothingPastWhatItsPlayerIsCertainToBeTold(): Unit = {
    // The widest view of a 1080p and a 1440p window is within it as it is: drawn as in any match
    for ((w, h) <- Seq((1920.0, 1080.0), (2560.0, 1440.0), (1512.0, 982.0))) {
      assertTrue(s"${w}x$h needs ${Sight.zoomToFit(w, h)}", Sight.zoomToFit(w, h) <= Constants.CAMERA_ZOOM)
    }
    // A bigger one is zoomed in until it is: at the zoom asked for, its corners are Certain less
    // the margin from its middle, along the screen and down it
    for ((w, h) <- Seq((3840.0, 2160.0), (3440.0, 1440.0), (5120.0, 1440.0))) {
      val zoom = Sight.zoomToFit(w, h)
      assertTrue(s"${w}x$h", zoom > Constants.CAMERA_ZOOM)
      val along = w / zoom / 2 / Constants.ISO_HALF_W
      val down = h / zoom / 2 / Constants.ISO_HALF_H
      val reach = (Sight.Certain - Sight.Margin).toDouble
      assertTrue(s"$along along, $down down", along <= reach + 1e-9 && down <= reach + 1e-9)
      assertTrue("and no further in than that", Math.abs(Math.max(along, down) - reach) < 1e-9)
    }
  }
}
