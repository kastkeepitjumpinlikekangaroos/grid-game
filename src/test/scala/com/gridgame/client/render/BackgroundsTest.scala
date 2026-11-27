package com.gridgame.client.render

import com.gridgame.client.gl.DisplayFont.Face
import com.gridgame.common.WorldRegistry
import com.gridgame.common.model.Background
import com.gridgame.common.world.WorldLoader
import org.junit.Assert._
import org.junit.Test

/**
 * The backgrounds as one table (Backgrounds; client/render/CLAUDE.md, *Grading*): a row for every name a
 * map may give one and no other, each read by its name where a background used to be known in six
 * places that had to agree; and every sky of the MMO's world one whose light can be mixed with the next
 * zone's at a gate.
 */
class BackgroundsTest {
  @Test def everyNameAMapMayGiveHasARowAndEveryRowAName(): Unit = {
    assertEquals(Background.Names.toSet, Backgrounds.all.map(_.name).toSet)
    assertEquals("no name twice", Backgrounds.all.size, Backgrounds.all.map(_.name).distinct.size)
    for ((b, i) <- Backgrounds.all.zipWithIndex) {
      assertEquals(s"${b.name}'s id is its place", i, b.id.toInt)
      assertSame(b, Backgrounds.of(b.name))
    }
    // A name no row has, or none, is drawn and graded as the sky
    assertSame(Backgrounds.Sky, Backgrounds.of("nowhere"))
    assertSame(Backgrounds.Sky, Backgrounds.of(null))
  }

  @Test def eachIsGradedLitAndLetteredAsItAlwaysWas(): Unit = {
    // The grades as setGrade and gradeOf sorted them by name, before the table
    def named(g: Backgrounds.Grade): Set[String] = Backgrounds.all.filter(_.grade == g).map(_.name).toSet
    assertEquals(Set("sky", "snow", "sea", "desert"), named(Backgrounds.Bright))
    assertEquals(Set("space", "volcano", "night", "indoors"), named(Backgrounds.Lit))
    assertEquals(Set("cityscape", "ocean"), named(Backgrounds.Toned))
    // The ambient light LightSystem.ambientFor gave each
    assertEquals(Map("space" -> 0.55f, "cityscape" -> 0.45f, "ocean" -> 0.50f, "sky" -> 0.625f, "snow" -> 0.625f, "sea" -> 0.625f,
      "desert" -> 0.625f, "volcano" -> 0.54f, "night" -> 0.52f, "indoors" -> 0.58f), Backgrounds.all.map(b => b.name -> b.ambient).toMap)
    // The HUD's colours for a region of each (RegionPainter.faceOf)
    assertEquals(Map("volcano" -> Face.Ember, "night" -> Face.Violet, "sea" -> Face.Sky, "space" -> Face.Sky, "snow" -> Face.Dusk,
      "desert" -> Face.Gold, "indoors" -> Face.Gold, "sky" -> Face.Leaf, "cityscape" -> Face.Leaf, "ocean" -> Face.Leaf),
      Backgrounds.all.map(b => b.name -> b.face).toMap)
    // Snow falls over a snowy map and embers rise over a volcano, and nothing else falls anywhere
    assertEquals(Map("snow" -> Backgrounds.Snowfall, "volcano" -> Backgrounds.Embers),
      Backgrounds.all.filter(_.weather != null).map(b => b.name -> b.weather).toMap)
    assertTrue("snow falls, embers rise", Backgrounds.Snowfall.vy > 0f && Backgrounds.Embers.vy < 0f)
  }

  @Test def everySkyOfTheMmosWorldIsDrawnWithoutTheToneMap(): Unit = {
    // A zone's light is turned toward the next zone's by the share of the ground that is already its
    // (GLGameRenderer.blendTowardTheNextZone), which mixes the two grades' numbers: the tone map can't
    // be mixed so, so no zone's sky, and no sky a gate names, may be graded with it
    for (zone <- WorldRegistry.MmoAllZones) {
      val w = WorldLoader.load("worlds/" + WorldRegistry.mmoZoneFile(zone))
      val skies = w.background +: (w.regions.map(_.background) ++ w.gates.flatMap(g => Option(g.sky)))
      for (sky <- skies) {
        assertTrue(s"$zone's $sky is a background there is", Background.Names.contains(sky))
        assertNotEquals(s"$zone's $sky is graded without the tone map", Backgrounds.Toned, Backgrounds.of(sky).grade)
      }
    }
  }
}
