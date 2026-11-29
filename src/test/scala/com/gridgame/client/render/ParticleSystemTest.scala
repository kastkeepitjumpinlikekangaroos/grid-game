package com.gridgame.client.render

import org.junit.Assert._
import org.junit.Test

/**
 * A particle is where it was put on the screen, and knows nothing of the camera; but one anchored to the
 * world (what a landmark of the MMO's wonders throws into the air: world/LandmarkPainter) is moved with the
 * world as the camera moves it, so a wisp rising from a well stays over the well as we walk past.
 */
class ParticleSystemTest {
  @Test def onlyWhatIsAnchoredToTheWorldMovesWithIt(): Unit = {
    val ps = new ParticleSystem(16)
    ps.emit(100f, 200f, 0f, 0f, plife = 5f, pr = 1f, pg = 1f, pb = 1f, palpha = 1f, psize = 2f)
    ps.emit(300f, 400f, 0f, 0f, plife = 5f, pr = 1f, pg = 1f, pb = 1f, palpha = 1f, psize = 2f, anchored = true)
    // the camera moved the world 12 to the left and 5 down the screen
    ps.shiftAnchored(-12f, 5f)
    assertEquals("a particle of the screen's stays", (100f, 200f), (ps.xOf(0), ps.yOf(0)))
    assertEquals("one of the world's goes with it", (288f, 405f), (ps.xOf(1), ps.yOf(1)))
    // and again, for as long as it lives
    ps.update(0f)
    ps.shiftAnchored(1f, 1f)
    assertEquals((289f, 406f), (ps.xOf(1), ps.yOf(1)))
  }

  @Test def anAnchoredParticleKeptAfterAnotherDiesIsStillAnchored(): Unit = {
    val ps = new ParticleSystem(16)
    ps.emit(0f, 0f, 0f, 0f, plife = 0.1f, pr = 1f, pg = 1f, pb = 1f, palpha = 1f, psize = 2f)
    ps.emit(50f, 60f, 0f, 0f, plife = 5f, pr = 1f, pg = 1f, pb = 1f, palpha = 1f, psize = 2f, anchored = true)
    ps.update(0.2f)   // the first is gone: the pool puts the last alive in its place
    assertEquals(1, ps.activeCount)
    ps.shiftAnchored(10f, -10f)
    assertEquals((60f, 50f), (ps.xOf(0), ps.yOf(0)))
  }
}
