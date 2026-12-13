package com.gridgame.client.render

import com.gridgame.common.model.Tile
import org.junit.Assert._
import org.junit.Test

/** The wind over the MMO's world (Wind; render/CLAUDE.md, *The wind*): how far a thing leans is a function of
  * where it stands and when, between upright and all the way over; its gusts travel downwind; and it moves
  * what grows and nothing else. */
class WindTest {
  @Test def aThingLeansBetweenUprightAndAllTheWayOver(): Unit = {
    var least = 1f; var most = 0f
    for (x <- 0 until 200 by 7; y <- 0 until 200 by 11; t <- 0 until 600) {
      val l = Wind.lean(x.toFloat, y.toFloat, t * 0.1f)
      assertTrue(s"lean $l", l >= -0.001f && l <= 1.001f)
      least = Math.min(least, l); most = Math.max(most, l)
      val g = Wind.gust(x.toFloat, y.toFloat, t * 0.1f)
      assertTrue(s"gust $g", g >= 0f && g <= 1f)
    }
    assertTrue(s"it stands nearly upright in a lull ($least)", least < 0.1f)
    assertTrue(s"and goes right over in a gust ($most)", most > 0.9f)
  }

  @Test def itIsTheSameWindForEveryoneAndStandsStillOnAStoppedClock(): Unit = {
    assertEquals(Wind.lean(40f, 70f, 12.5f), Wind.lean(40f, 70f, 12.5f), 0f)
    assertEquals(Wind.seconds(1700000000000L), Wind.seconds(1700000000000L), 0f)
    // the clock's hour comes round to the same wind
    assertEquals(Wind.seconds(1234L), Wind.seconds(1234L + 3600000L), 0f)
    assertTrue(Wind.seconds(-5L) >= 0f)
  }

  @Test def aGustTravelsDownwind(): Unit = {
    // along a line the way the wind blows, where the gust is strongest moves on downwind as time passes
    val len = Math.sqrt(Wind.BlowX * Wind.BlowX + Wind.BlowY * Wind.BlowY).toFloat
    val ux = Wind.BlowX / len; val uy = Wind.BlowY / len
    def crest(t: Float): Float = (0 until 400).map(_ * 0.1f).maxBy(s => Wind.gust(300f + ux * s, 300f + uy * s, t))
    var moved = 0
    for (k <- 0 until 20) {
      val t = 3f + k * 7f
      val a = crest(t); val b = crest(t + 0.5f)
      // (a crest leaving the line's far end and the next coming in at its near end is the one step back)
      if (b > a && b - a < 8f) moved += 1
    }
    assertTrue(s"downwind $moved times of 20", moved >= 15)
  }

  @Test def neighboursDoNotSwayInStep(): Unit = {
    // two trees side by side shake each in its own time: at no moment in a minute are they a line of dancers
    var apart = 0
    for (t <- 0 until 600) if (Math.abs(Wind.lean(50f, 50f, t * 0.1f) - Wind.lean(51f, 50f, t * 0.1f)) > 0.05f) apart += 1
    assertTrue(s"out of step $apart tenths of a second in 600", apart > 200)
  }

  @Test def itMovesWhatGrowsAndNothingElse(): Unit = {
    for (t <- Seq(Tile.Tree, Tile.Palm, Tile.Pine, Tile.Bamboo, Tile.Reeds, Tile.Bush, Tile.Sakura, Tile.Maple, Tile.JungleTree,
      Tile.Kelp))
      assertTrue(s"${t.name} sways", Wind.swayOf(t.id) > 0f)
    for (t <- Seq(Tile.Rock, Tile.Wall, Tile.Grass, Tile.Water, Tile.Tombstone, Tile.Lantern, Tile.Statue, Tile.Footing, Tile.House,
      Tile.Mountain, Tile.Cactus, Tile.Snowman, Tile.Column, Tile.CoralTree, Tile.Wreck))
      assertEquals(s"${t.name} stands still", 0f, Wind.swayOf(t.id), 0f)
    for (t <- Tile.all) {
      val s = Wind.swayOf(t.id)
      assertTrue(s"${t.name}: a few units at the most ($s)", s >= 0f && s <= 4f)
      if (s > 0f) assertTrue(s"${t.name} stands up off the ground", t.form eq com.gridgame.common.model.TileForm.Prop)
    }
  }

  @Test def itsSinesAreSines(): Unit = {
    for (k <- -2000 to 2000) {
      val a = k * 0.013f
      assertEquals(Math.sin(a), Wind.sin(a), 0.008)
    }
  }
}
