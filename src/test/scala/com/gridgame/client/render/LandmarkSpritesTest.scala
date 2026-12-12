package com.gridgame.client.render

import com.gridgame.common.model.{Landmark, Position, WorldData}
import org.junit.Assert._
import org.junit.{After, Test}

/**
 * When the landmarks' pictures are read and let go of (LandmarkSprites: render/CLAUDE.md, *A landmark is
 * drawn in upright strips*). Nothing here goes to the GPU: what is tested is which pictures are decoded and
 * waiting, which the loader's thread and the render thread both change.
 */
class LandmarkSpritesTest {
  /** A map with these kinds of landmark standing in it. */
  private def world(kinds: String*): WorldData = {
    val base = WorldData.createEmpty(20, 20)
    new WorldData("test", 20, 20, base.tiles, Seq(new Position(10, 10)),
      landmarks = kinds.zipWithIndex.map { case (k, i) => Landmark(k, 5 + i, 5) })
  }

  // Two kinds the index has, a zone's each as far as this test is concerned
  private val A = "wyrm_rib"
  private val B = "soul_well"

  @After def letGo(): Unit = LandmarkSprites.dispose()

  @Test def aMapsPicturesAreReadByWhoeverLoadsIt(): Unit = {
    assertNotNull("the index has them", LandmarkDefs.of(A))
    assertNotNull(LandmarkDefs.of(B))
    assertFalse(LandmarkSprites.ready(A))
    LandmarkSprites.prepare(world(A))
    assertTrue("read and decoded, waiting for the GPU", LandmarkSprites.ready(A))
    assertFalse("and nothing it doesn't have", LandmarkSprites.ready(B))
  }

  @Test def whatWasMadeReadyForAZoneNobodyWentIntoIsLetGoByTheNext(): Unit = {
    LandmarkSprites.prepare(world(A))
    LandmarkSprites.prepare(world(B))
    assertFalse("the first zone's, never drawn, let go of", LandmarkSprites.ready(A))
    assertTrue(LandmarkSprites.ready(B))
  }

  @Test def theWorldBeingDrawnIsNeverLetGoOfByTheLoader(): Unit = {
    // Through a gate into the zone made ready ahead of it, B: the render thread takes it as the world drawn
    // (keepOnly), and the loader, meanwhile, makes ready the zone just left, whose gate is a few cells behind
    // whoever came through. B's pictures, not yet on the GPU, must still be there to hand it
    LandmarkSprites.prepare(world(B))
    LandmarkSprites.keepOnly(world(B))
    LandmarkSprites.prepare(world(A))
    assertTrue("the world drawn kept", LandmarkSprites.ready(B))
    assertTrue("and the one behind made ready", LandmarkSprites.ready(A))
  }

  @Test def whichKindEachLandmarkIsIsFoundWithTheMapByWhoeverLoadsIt(): Unit = {
    val w = world(A, B, A, "no_such_landmark")
    assertFalse(LandmarkSprites.planReady(w))
    LandmarkSprites.prepare(w)
    assertTrue("with the map, so a world's first frame finds each landmark's kind made", LandmarkSprites.planReady(w))
    val plan = LandmarkSprites.planOf(w)
    assertSame(plan, LandmarkSprites.planOf(w))
    assertEquals(Seq(A, B), plan.kinds.map(_.kind).toSeq)
    assertEquals(Seq(0, 1, 0, -1), plan.kindAt.toSeq)
    assertNull("no art known for it", plan.defs(3))
  }

  @Test def aKindsPictureIsReadiedWithoutTheGpu(): Unit = {
    // A dev tool's map, which nobody made ready: its first frame reads the picture and where it is solid, and
    // hands the GPU nothing (the frames after do)
    val d = LandmarkDefs.of(A)
    assertFalse(LandmarkSprites.ready(A))
    assertTrue(LandmarkSprites.readied(d))
    assertTrue("decoded, waiting for the GPU", LandmarkSprites.ready(A))
    assertNotNull("where it is solid", LandmarkSprites.mask(d))
    assertFalse("and not on it", LandmarkSprites.onGpu(d))
  }

  @Test def aNewWorldGivesBackEveryOtherKind(): Unit = {
    LandmarkSprites.prepare(world(A, B))
    LandmarkSprites.keepOnly(world(B))
    assertFalse(LandmarkSprites.ready(A))
    assertTrue(LandmarkSprites.ready(B))
    // and a world with none (a building's inside) gives back everything
    LandmarkSprites.keepOnly(world())
    assertFalse(LandmarkSprites.ready(B))
  }
}
