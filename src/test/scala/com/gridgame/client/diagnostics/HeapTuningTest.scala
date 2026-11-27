package com.gridgame.client.diagnostics

import org.junit.Assert._
import org.junit.Assume.assumeTrue
import org.junit.Test

/**
 * The collector's timer: on in the menus, where it is what gives a match's heap back, and off for as
 * long as a match's window is up, where it was the only thing collecting and stopped the world twice
 * every 30 seconds for it (HeapTuning).
 */
class HeapTuningTest {
  @Test def theTimerRunsInTheMenusAndNeverInAMatch(): Unit = {
    // Only where there is a G1 to ask, and nobody set the timer on the command line
    assumeTrue(HeapTuning.periodicMs == 0L)
    HeapTuning.install()
    assertEquals("the menus' timer", 30000L, HeapTuning.periodicMs)
    HeapTuning.matchBegins()
    assertEquals("no timer in a match", 0L, HeapTuning.periodicMs)
    HeapTuning.matchEnds()
    assertEquals("the menus' timer again", 30000L, HeapTuning.periodicMs)
    // and a second match, after a second look at the flags as the app starts
    HeapTuning.install()
    HeapTuning.matchBegins()
    assertEquals(0L, HeapTuning.periodicMs)
    HeapTuning.matchEnds()
    assertEquals(30000L, HeapTuning.periodicMs)
  }
}
