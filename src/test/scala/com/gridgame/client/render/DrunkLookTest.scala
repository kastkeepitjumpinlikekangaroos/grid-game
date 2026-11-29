package com.gridgame.client.render

import org.junit.Assert._
import org.junit.Test

import java.lang.management.ManagementFactory
import java.util.UUID

/**
 * How being drunk looks (design/mmo.md, *Taverns*; render/DrunkLook), with no window: every motion nothing for
 * someone sober, within its bounds, never jumping from one millisecond to the next however long the client has run,
 * each person in their own time; hiccups only once drunk past tipsy, about as often as they are meant to be, a
 * room of drunks not hiccupping on one beat, and the same hiccups for anyone drawing them; the drinker's view
 * swaying and doubling within bounds and not at all sober; and none of it allocating anything.
 */
class DrunkLookTest {
  private val Seeds = (0 until 40).map(i => DrunkLook.seedOf(new UUID(0L, 1000L + i)))
  // A moment long after the epoch, as a client's clock is, and one where a period's count turns over
  private val Now = 1900000000000L

  @Test def soberIsNoneOfIt(): Unit = {
    for (seed <- Seeds; t <- Seq(Now, Now + 777L)) {
      assertEquals(0f, DrunkLook.lean(0f, t, seed), 0f)
      assertEquals(0f, DrunkLook.sway(0f, t, seed), 0f)
      assertEquals(-1, DrunkLook.hiccupAge(0f, t, seed))
    }
    val view = new DrunkLook
    view.view(0f, Now, 16f / 9f)
    assertEquals((0.0, 0.0, 0f, 0f, 0f), (view.viewX, view.viewY, view.ghostX, view.ghostY, view.pulse))
  }

  @Test def aFigureLeansAndSwaysWithinBoundsNeverJumpingEachInTheirOwnTime(): Unit = {
    for (drunk <- Seq(0.38f, 0.7f, 1f); seed <- Seeds) {
      var last = DrunkLook.lean(drunk, Now - 1, seed)
      var lastSway = DrunkLook.sway(drunk, Now - 1, seed)
      var most = 0f
      var t = Now
      while (t < Now + 5000L) {
        val lean = DrunkLook.lean(drunk, t, seed)
        val sway = DrunkLook.sway(drunk, t, seed)
        assertTrue(s"lean $lean at $drunk", Math.abs(lean) <= DrunkLook.MostLean * drunk + 1e-6f)
        assertTrue(s"sway $sway at $drunk", Math.abs(sway) <= DrunkLook.MostSway * drunk + 1e-6f)
        assertTrue(s"no jump in the lean at $t", Math.abs(lean - last) < 0.002f)
        assertTrue(s"no jump in the sway at $t", Math.abs(sway - lastSway) < 0.02f)
        most = Math.max(most, Math.abs(lean))
        last = lean; lastSway = sway
        t += 1
      }
      assertTrue(s"it sways, at $drunk", most > DrunkLook.MostLean * drunk * 0.6f)
    }
    // Each their own: forty people's leans at one moment are not one lean
    assertTrue(Seeds.map(s => DrunkLook.lean(1f, Now, s)).distinct.size > 30)
  }

  @Test def aPhaseNeverJumpsAsItsPeriodComesRound(): Unit = {
    for (period <- Seq(1300L, 2400L, 4100L, 17000L)) {
      val turn = (Now / period + 1) * period
      val before = Math.sin(DrunkLook.phase(turn - 1, period))
      val at = Math.sin(DrunkLook.phase(turn, period))
      assertTrue(s"$period: $before to $at", Math.abs(at - before) < 2 * Math.PI / period * 1.01)
      assertEquals(0.0, DrunkLook.phase(turn, period), 0.0)
    }
  }

  @Test def hiccupsOnlyPastTipsyAndAboutAsOftenAsTheyShouldBe(): Unit = {
    def starts(drunk: Float, seed: Int, minutes: Int): Int = {
      var n = 0
      var t = Now
      val end = Now + minutes * 60000L
      while (t < end) {
        if (DrunkLook.hiccupAge(drunk, t, seed) == 0) n += 1
        t += 1
      }
      n
    }
    for (seed <- Seeds.take(4)) {
      assertEquals("tipsy: never", 0, starts(0.38f, seed, 2))
      // Drunk: about one window in three (0.43 of them), smashed four in five: a window is 3.2 seconds
      val drunk = starts(0.7f, seed, 4)
      val smashed = starts(1f, seed, 4)
      val windows = 4 * 60000 / DrunkLook.HicWindowMs.toInt
      assertTrue(s"drunk: $drunk of $windows windows", drunk >= windows * 0.25 && drunk <= windows * 0.62)
      assertTrue(s"smashed: $smashed of $windows windows", smashed >= windows * 0.65 && smashed <= windows * 0.92)
    }
  }

  @Test def aHiccupIsTheSameForAnyoneDrawingItAndShowsForItsWhileUnbroken(): Unit = {
    val seed = Seeds(3)
    var t = Now
    // The first hiccup from Now on: its age then counts up a millisecond at a time to its end
    while (DrunkLook.hiccupAge(1f, t, seed) != 0) t += 1
    for (k <- 0 until DrunkLook.HicMs.toInt) assertEquals(k, DrunkLook.hiccupAge(1f, t + k, seed))
    assertEquals(-1, DrunkLook.hiccupAge(1f, t + DrunkLook.HicMs, seed))
    assertEquals("the same asked again", 123, DrunkLook.hiccupAge(1f, t + 123, seed))
    assertEquals(t, DrunkLook.hiccupStart(t + 123, 123))
    // A hop is quick and off the ground no higher than its height
    assertEquals(0f, DrunkLook.hop(-1), 0f)
    assertEquals(0f, DrunkLook.hop(DrunkLook.HopMs.toInt), 0f)
    assertEquals(DrunkLook.HopUnits, DrunkLook.hop((DrunkLook.HopMs / 2).toInt), 0.01f)
    assertTrue((0 until DrunkLook.HopMs.toInt).forall(a => DrunkLook.hop(a) >= 0f && DrunkLook.hop(a) <= DrunkLook.HopUnits))
  }

  @Test def aRoomOfDrunksDoesNotHiccupOnOneBeat(): Unit = {
    // Each one's windows their own: across forty, hiccups start at many moments of a window, not a few
    val startsInWindow = Seeds.flatMap { seed =>
      (0 until 20000 by 1).iterator.map(Now + _).filter(t => DrunkLook.hiccupAge(1f, t, seed) == 0)
        .map(t => Math.floorMod(t, DrunkLook.HicWindowMs) / 100).toSeq
    }.distinct
    assertTrue(s"starts fall in ${startsInWindow.size} tenths of a window", startsInWindow.size > 20)
  }

  @Test def theDrinkersViewSwaysAndDoublesWithinBounds(): Unit = {
    val view = new DrunkLook
    var mostX = 0.0
    var mostGhost = 0.0
    for (drunk <- Seq(0.38f, 0.7f, 1f)) {
      var t = Now
      while (t < Now + 20000L) {
        view.view(drunk, t, 16f / 9f)
        assertTrue(Math.abs(view.viewX) <= DrunkLook.ViewSway * drunk + 1e-9)
        assertTrue(Math.abs(view.viewY) <= DrunkLook.ViewSway * drunk * 0.5 + 1e-9)
        assertTrue(view.pulse >= 0f && view.pulse <= 1f)
        assertTrue(view.waveX >= 0f && view.waveX < 2 * Math.PI + 1e-6 && view.waveY >= 0f && view.waveY < 2 * Math.PI + 1e-6)
        // The second image no further off than the most, a screen's width over its height taken into account
        val gx = view.ghostX.toDouble
        val gy = view.ghostY / (16.0 / 9.0)
        assertTrue(Math.hypot(gx, gy) <= DrunkLook.GhostApart + 1e-6)
        if (drunk == 1f) { mostX = Math.max(mostX, Math.abs(view.viewX)); mostGhost = Math.max(mostGhost, Math.hypot(gx, gy)) }
        t += 7
      }
    }
    assertTrue("smashed, it sways", mostX > DrunkLook.ViewSway * 0.8)
    assertTrue("...and doubles", mostGhost > DrunkLook.GhostApart * 0.8)
    // Never a jump from one millisecond to the next, the sway or the second image
    view.view(1f, Now - 1, 1.6f)
    var lastX = view.viewX; var lastGhost = view.ghostX
    var t = Now
    while (t < Now + 20000L) {
      view.view(1f, t, 1.6f)
      assertTrue(s"the sway at $t", Math.abs(view.viewX - lastX) < 0.04)
      assertTrue(s"the second image at $t", Math.abs(view.ghostX - lastGhost) < 0.0002f)
      lastX = view.viewX; lastGhost = view.ghostX
      t += 1
    }
    // Tipsy, the world doesn't double
    view.view(DrunkLook.GhostFrom, Now + 3000L, 1.6f)
    assertEquals((0f, 0f), (view.ghostX, view.ghostY))
  }

  @Test def drinkingIsDrawnForItsTimeAndNoLonger(): Unit = {
    assertFalse(DrunkLook.drinking(0L, Now))
    assertFalse("not before it was drunk", DrunkLook.drinking(Now + 1, Now))
    assertTrue(DrunkLook.drinking(Now, Now))
    assertTrue(DrunkLook.drinking(Now - DrunkLook.DrinkMs + 1, Now))
    assertFalse(DrunkLook.drinking(Now - DrunkLook.DrinkMs, Now))
    assertTrue(DrunkLook.RaiseMs < DrunkLook.LowerFromMs && DrunkLook.LowerFromMs < DrunkLook.DrinkMs)
  }

  @Test def noneOfItAllocatesAnything(): Unit = {
    val view = new DrunkLook
    val id = new UUID(5L, 7L)
    var sink = 0.0
    def work(n: Int): Unit = {
      val t = Now + n * 3L
      val seed = DrunkLook.seedOf(id)
      sink += DrunkLook.lean(0.9f, t, seed) + DrunkLook.sway(0.9f, t, seed) + DrunkLook.hop(DrunkLook.hiccupAge(0.9f, t, seed))
      view.view(0.9f, t, 1.6f)
      sink += view.viewX
    }
    val mx = ManagementFactory.getThreadMXBean.asInstanceOf[com.sun.management.ThreadMXBean]
    val thread = Thread.currentThread().getId
    for (n <- 0 until 20000) work(n)
    for (_ <- 0 until 2000) mx.getThreadAllocatedBytes(thread)
    def measure(body: => Unit): Long = { val b = mx.getThreadAllocatedBytes(thread); body; mx.getThreadAllocatedBytes(thread) - b }
    val control = measure { for (n <- 0 until 20000) sink += n }
    val bytes = measure { for (n <- 0 until 20000) work(n) }
    assertTrue(s"20000 frames' looks allocated $bytes bytes (an empty loop $control)", bytes - control < 2048)
  }
}
