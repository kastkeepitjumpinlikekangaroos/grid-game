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
    assertEquals(Set("sky", "snow", "sea", "desert", "jungle", "clouds", "blossom", "reef"), named(Backgrounds.Bright))
    // (the city by night in the old ACES grade, which no map used, until it was the Metropolis's sky: a zone's light
    // is mixed with its neighbours' at a gate, which the tone map can't be)
    assertEquals(Set("space", "volcano", "night", "indoors", "dusk", "cityscape", "arcane", "carnival", "ironpeaks"), named(Backgrounds.Lit))
    assertEquals(Set("ocean"), named(Backgrounds.Toned))
    // The ambient light LightSystem.ambientFor gave each
    assertEquals(Map("space" -> 0.55f, "ocean" -> 0.50f, "sky" -> 0.625f, "snow" -> 0.625f, "sea" -> 0.625f,
      "desert" -> 0.625f, "volcano" -> 0.54f, "night" -> 0.52f, "indoors" -> 0.58f,
      // and each added since (the Hollow's dusk: a shade lighter than the night, its ground warm; the Tangle's
      // jungle a shade under the sky's: day, under the canopy; the Aerie's sky above the cloud, the sky's own; the
      // Shogunate's spring, the sky's own too; the Metropolis's city by night, between the night's and the volcano's)
      "dusk" -> 0.56f, "jungle" -> 0.58f, "clouds" -> 0.625f, "blossom" -> 0.625f, "cityscape" -> 0.50f,
      // and the Arcanum's violet twilight, lit by its runes and its aether, between the dusk's and the day's; the Carnival's
      // rose dusk, lit by its festoons, between the Hollow's dusk and the Arcanum's twilight; the Ironpeaks' overcast, lit by
      // its forges, a shade over the twilight and under the day; the Reef's full daylight on the sea's floor, the sky's own
      "arcane" -> 0.60f, "carnival" -> 0.58f, "ironpeaks" -> 0.62f, "reef" -> 0.625f),
      Backgrounds.all.map(b => b.name -> b.ambient).toMap)
    // The HUD's colours for a region of each (RegionPainter.faceOf)
    assertEquals(Map("volcano" -> Face.Ember, "night" -> Face.Violet, "sea" -> Face.Sky, "space" -> Face.Sky, "snow" -> Face.Dusk,
      "desert" -> Face.Gold, "indoors" -> Face.Gold, "sky" -> Face.Leaf, "ocean" -> Face.Leaf,
      "dusk" -> Face.Pumpkin, "jungle" -> Face.Jungle, "clouds" -> Face.Brass, "blossom" -> Face.Blossom, "cityscape" -> Face.Neon,
      "arcane" -> Face.Arcane, "carnival" -> Face.Carnival, "ironpeaks" -> Face.Iron, "reef" -> Face.Reef),
      Backgrounds.all.map(b => b.name -> b.face).toMap)
    // Snow falls over a snowy map, embers rise over a volcano, leaves fall in the Hollow's dusk, fireflies
    // drift under the Tangle's canopy, petals come down in the Shogunate's spring and it rains on the Metropolis, and
    // nothing else falls anywhere
    assertEquals(Map("snow" -> Backgrounds.Snowfall, "volcano" -> Backgrounds.Embers, "dusk" -> Backgrounds.Leaves,
      "jungle" -> Backgrounds.Fireflies, "blossom" -> Backgrounds.Petals, "cityscape" -> Backgrounds.Rain,
      "arcane" -> Backgrounds.Motes, "carnival" -> Backgrounds.Confetti, "ironpeaks" -> Backgrounds.Soot),
      Backgrounds.all.filter(_.weather != null).map(b => b.name -> b.weather).toMap)
    // Fireflies are the embers' kind of weather, slower: dots, glowing, rising a little and going out, fewer
    assertEquals(ParticleSystem.KIND_AUTO, Backgrounds.Fireflies.kind)
    assertTrue("they rise, slower than embers", Backgrounds.Fireflies.vy < 0f && Backgrounds.Fireflies.vy > Backgrounds.Embers.vy)
    assertTrue("glowing, and going out", Backgrounds.Fireflies.additive && Backgrounds.Fireflies.shrink)
    assertTrue("a few a second", Backgrounds.Fireflies.perSecond < Backgrounds.Embers.perSecond)
    assertTrue("snow falls, embers rise", Backgrounds.Snowfall.vy > 0f && Backgrounds.Embers.vy < 0f)
    assertTrue("leaves fall, and drift sideways as they do", Backgrounds.Leaves.vy > 0f && Backgrounds.Leaves.vxFrom > 0f)
    // Snow and embers are dots as they always were; a leaf is a leaf, turning as it falls
    assertEquals(ParticleSystem.KIND_AUTO, Backgrounds.Snowfall.kind)
    assertEquals(ParticleSystem.KIND_AUTO, Backgrounds.Embers.kind)
    assertEquals(ParticleSystem.KIND_LEAF, Backgrounds.Leaves.kind)
    // Petals are snow's weather in another colour and on a breeze: they fall, slower than snow, drifting the way
    // the breeze blows, more of them than leaves and fewer than snow, pink, each a petal turning as it falls
    assertEquals(ParticleSystem.KIND_PETAL, Backgrounds.Petals.kind)
    assertTrue("petals fall, slower than snow", Backgrounds.Petals.vy > 0f && Backgrounds.Petals.vy < Backgrounds.Snowfall.vy)
    assertTrue("on a breeze", Backgrounds.Petals.vxFrom > 0f)
    assertTrue("more than leaves and fewer than snow",
      Backgrounds.Petals.perSecond > Backgrounds.Leaves.perSecond && Backgrounds.Petals.perSecond < Backgrounds.Snowfall.perSecond)
    assertTrue("pink", Backgrounds.Petals.r > Backgrounds.Petals.g && Backgrounds.Petals.b > Backgrounds.Petals.g)
    // Rain falls over every fight in the Metropolis, so it is kept thin: streaks (each drawn along its fall), falling
    // far faster than snow on a slant, gone within a second, thinner and fainter than snow, and about as many
    val rain = Backgrounds.Rain
    assertEquals(ParticleSystem.KIND_RAIN, rain.kind)
    assertTrue("it falls, five times as fast as snow and more", rain.vy > 5 * Backgrounds.Snowfall.vy)
    assertTrue("on a slant", rain.vxFrom < 0f && rain.vxFrom + rain.vxSpan < 0f)
    assertTrue("gone within a second", rain.lifeFrom + rain.lifeSpan < 1f)
    assertTrue("thinner than snow", rain.size + rain.sizeNear < Backgrounds.Snowfall.size)
    assertTrue("and fainter", rain.alpha + rain.alphaNear < Backgrounds.Snowfall.alpha)
    assertTrue("thirty or so a second", rain.perSecond >= 25f && rain.perSecond <= 35f)
    assertFalse("never added as light", rain.additive)
    // The Arcanum's motes are the fireflies' kind of weather: dots of light rising and going out, slower than embers,
    // pale cyan to violet (their green a draw), a few a second
    val motes = Backgrounds.Motes
    assertEquals(ParticleSystem.KIND_AUTO, motes.kind)
    assertTrue("they rise, slower than embers", motes.vy < 0f && motes.vy > Backgrounds.Embers.vy)
    assertTrue("glowing, and going out", motes.additive && motes.shrink)
    assertTrue("a few a second", motes.perSecond < Backgrounds.Embers.perSecond)
    assertTrue("pale cyan going violet", motes.b >= motes.r && motes.b >= motes.g && motes.gSpan > 0f)
    // The Carnival's confetti is the petals' kind of weather: flecks turning as they fall, slower than snow, fewer than the
    // petals and smaller, red through orange to gold (their green a draw), never added as light
    val confetti = Backgrounds.Confetti
    assertEquals(ParticleSystem.KIND_PETAL, confetti.kind)
    assertTrue("it falls, slower than snow", confetti.vy > 0f && confetti.vy < Backgrounds.Snowfall.vy)
    assertTrue("fewer than the petals, and smaller", confetti.perSecond < Backgrounds.Petals.perSecond && confetti.size < Backgrounds.Petals.size)
    assertTrue("red to gold", confetti.r >= confetti.g && confetti.r > confetti.b && confetti.gSpan > 0f)
    assertFalse("never added as light", confetti.additive)
    // The Ironpeaks' soot is snow's kind of weather: dots coming down slower than snow and fewer, dark, never added as light
    // (dark flecks added would be nothing), and no clouds' shadows under an overcast
    val soot = Backgrounds.Soot
    assertEquals(ParticleSystem.KIND_AUTO, soot.kind)
    assertTrue("it falls, slower than snow", soot.vy > 0f && soot.vy < Backgrounds.Snowfall.vy)
    assertTrue("fewer than snow", soot.perSecond < Backgrounds.Snowfall.perSecond)
    assertTrue("dark", soot.r < 0.4f && soot.g < 0.4f && soot.b < 0.4f)
    assertFalse("never added as light", soot.additive)
    assertFalse("no sun for clouds' shadows", Backgrounds.Ironpeaks.cloudShadows)
    // The Reef's full daylight: nothing falls on the sea's floor (its weather none, as the Aerie's), and the clouds' shadows
    // cross it as they cross every open daylight sky's ground
    assertNull("nothing falls on the Reef", Backgrounds.Reef.weather)
    assertTrue("the open sky's clouds' shadows", Backgrounds.Reef.cloudShadows)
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
