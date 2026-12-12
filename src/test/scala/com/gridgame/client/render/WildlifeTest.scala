package com.gridgame.client.render

import com.gridgame.common.model.{Position, Region, Tile, WorldData}
import com.gridgame.common.world.WorldLoader
import org.junit.Assert._
import org.junit.Test

/**
 * The wildlife of the MMO's world as the renderer keeps it (Wildlife; design/mmo.md, *Wildlife*): where each
 * creature lives is the map's and the same every visit, only what is near is alive, each kind goes on as it
 * should (a rabbit bolts and comes back, a flock goes up together, a duck keeps to its pond), nothing ever
 * stands where nothing could, and a frame of it allocates nothing.
 */
class WildlifeTest {
  import Wildlife._

  private val Dt = 1f / 60f

  /** A meadow named as the Citadel is, so it has the Citadel's wildlife: grass, a pond, a bed of flowers, a
    * field of wheat, a wall across it. */
  private def meadow(name: String = "The Citadel", regions: Seq[Region] = Nil): WorldData = {
    val w = 120; val h = 120
    val tiles = Array.fill[Tile](h, w)(Tile.Grass)
    for (y <- 30 until 52; x <- 30 until 52) tiles(y)(x) = Tile.Water
    for (y <- 70 until 92; x <- 20 until 44) tiles(y)(x) = Tile.Flowers
    for (y <- 70 until 92; x <- 60 until 90) tiles(y)(x) = Tile.Wheat
    for (x <- 0 until w) tiles(100)(x) = Tile.Wall
    new WorldData(name, w, h, tiles, Seq(new Position(60, 60)), regions = regions)
  }

  private final class Walkers(n: Int) {
    val x = new Array[Float](n); val y = new Array[Float](n)
    var count = 0
    def at(px: Float, py: Float): Unit = { x(0) = px; y(0) = py; count = 1 }
    def gone(): Unit = count = 0
  }

  private def play(life: Wildlife, world: WorldData, seconds: Float, who: Walkers, much: Float = 1f,
                   window: (Int, Int, Int, Int) = (0, 0, 119, 119))(each: => Unit = ()): Unit = {
    var t = 0f
    while (t < seconds) {
      life.update(world, Fauna.of(world), Dt, t, window._1, window._2, window._3, window._4, who.x, who.y, who.count, much)
      each
      t += Dt
    }
  }

  private def slotsOf(life: Wildlife)(p: Int => Boolean): Seq[Int] = (0 until life.slots).filter(i => life.kindOf(i) != null && p(i))

  private def census(life: Wildlife): Seq[(String, Int, Int)] =
    slotsOf(life)(_ => true).map(i => (life.kindOf(i).name, Math.round(life.x(i) * 100), Math.round(life.y(i) * 100))).sorted

  @Test def aMapALobbyPlaysHasNone(): Unit = {
    val lobby = meadow("The Meadow")
    assertSame(Fauna.None, Fauna.of(lobby))
    val life = new Wildlife
    play(life, lobby, 1f, new Walkers(1))()
    assertEquals(0, life.alive)
  }

  @Test def aMeadowOfTheCitadelsHasWhatLivesOnEachOfItsGrounds(): Unit = {
    val world = meadow()
    val life = new Wildlife
    // (a screen's worth of it: the pond, the flowers and the wheat, and the grass between)
    play(life, world, 0.1f, new Walkers(1), window = (16, 26, 92, 94))()
    assertTrue(s"something lives there (${life.alive})", life.alive >= 20)
    assertTrue("never more than there is room for", life.alive <= Most)
    val on = slotsOf(life)(_ => true).groupBy(i => world.getTile(Math.round(life.x(i)), Math.round(life.y(i))))
    assertTrue("ducks or fish on the pond", on.getOrElse(Tile.Water, Nil).forall(i => life.kindOf(i).afloat))
    assertTrue("and nothing that walks on it", on.getOrElse(Tile.Water, Nil).nonEmpty)
    val ways = slotsOf(life)(_ => true).map(i => life.kindOf(i).way).toSet
    assertTrue(s"hoppers, flocks and things that flutter ($ways)", Set(Hopper, Flock, Flutter).subsetOf(ways))
    // butterflies keep to the flowers more than to the grass: thicker there
    def per(tile: Tile, cells: Int): Double =
      slotsOf(life)(i => life.kindOf(i).way == Flutter && (world.getTile(Math.round(life.x(i)), Math.round(life.y(i))) eq tile)).size.toDouble / cells
    assertTrue("more butterflies over the flowers than over the grass", per(Tile.Flowers, 22 * 24) > per(Tile.Grass, 76 * 68 - 22 * 24 - 22 * 22 - 22 * 30))
  }

  @Test def whatLivesWhereIsTheMapsAndTheSameEveryVisit(): Unit = {
    val world = meadow()
    val a = new Wildlife; val b = new Wildlife
    play(a, world, 0.05f, new Walkers(1))()
    play(b, world, 0.05f, new Walkers(1))()
    assertEquals("two clients' are the same at home", census(a), census(b))
    // walked far away, everything is forgotten; walked back, it is all there again, at home
    val first = census(a)
    play(a, world, 0.05f, new Walkers(1), window = (4000, 4000, 4060, 4060))()
    assertEquals("nothing kept for what is out of sight", 0, a.alive)
    play(a, world, 0.05f, new Walkers(1))()
    assertEquals(first.map(_._1), census(a).map(_._1))
    // and a plot's home is a function of the plot alone
    val fauna = Fauna.of(world)
    for (py <- 0 until 12; px <- 0 until 12)
      assertSame(fauna.homeOf(world, px, py, 7, 1f), fauna.homeOf(world, px, py, 7, 1f))
  }

  @Test def onlyWhatIsNearIsAlive(): Unit = {
    val world = meadow()
    val life = new Wildlife
    play(life, world, 0.05f, new Walkers(1), window = (56, 56, 64, 64))()
    val reach = Margin + 2 * Plot
    for (i <- slotsOf(life)(_ => true))
      assertTrue(s"${life.kindOf(i).name} at (${life.x(i)}, ${life.y(i)}) is near the window",
        life.x(i) > 56 - reach && life.x(i) < 64 + reach && life.y(i) > 56 - reach && life.y(i) < 64 + reach)
  }

  @Test def halfOfItAtMediumAndNoneOfItAtLow(): Unit = {
    val world = meadow()
    def aliveAt(much: Float): Int = { val l = new Wildlife; play(l, world, 0.05f, new Walkers(1), much, (20, 20, 80, 95))(); l.alive }
    val all = aliveAt(1f); val half = aliveAt(0.5f)
    assertTrue(s"all of it is something ($all)", all >= 12)
    assertTrue(s"half of it is about half ($half of $all)", half >= all / 4 && half <= all * 3 / 4)
    assertEquals(0, aliveAt(0f))
    // and turned down while it is alive, it is gone
    val life = new Wildlife
    play(life, world, 0.05f, new Walkers(1))()
    play(life, world, 0.05f, new Walkers(1), much = 0f)()
    assertEquals(0, life.alive)
  }

  @Test def aRabbitBoltsFromWhoeverComesNearAndComesBackWhenTheyHaveGone(): Unit = {
    val world = meadow()
    val life = new Wildlife
    val who = new Walkers(1)
    play(life, world, 0.05f, who)()
    val rabbit = slotsOf(life)(i => life.kindOf(i) eq Fauna.Rabbit).head
    val hx = life.x(rabbit); val hy = life.y(rabbit)
    // someone a cell and a half off: it is off, and half a second on is well away
    who.at(hx + 1.5f, hy)
    play(life, world, 0.5f, who)()
    assertEquals(Fleeing, life.stateOf(rabbit))
    val far = Math.hypot(life.x(rabbit) - (hx + 1.5f), life.y(rabbit) - hy)
    assertTrue(s"it ran ($far cells off)", far > 3.0)
    assertEquals("drawn running", PoseMove, life.poseOf(rabbit))
    // left alone it stops, a little way off
    play(life, world, 3f, who)()
    assertNotEquals(Fleeing, life.stateOf(rabbit))
    assertTrue("and is still there to see", life.shown(rabbit))
    // chased, it is gone down a hole
    play(life, world, 5f, who) { who.at(life.x(rabbit) + 0.8f, life.y(rabbit)) }
    assertFalse("gone", life.shown(rabbit))
    // and it stays gone while they stand over its home...
    who.at(hx, hy)
    play(life, world, 60f, who)()
    assertFalse("not back while someone stands there", life.shown(rabbit))
    // ...and is back at home a while after they have left
    who.gone()
    play(life, world, 60f, who)()
    assertTrue("back", life.shown(rabbit))
    assertTrue("at home", Math.hypot(life.x(rabbit) - hx, life.y(rabbit) - hy) < 6.0)
  }

  @Test def aFlockGoesUpTogetherAndComesBackToWhereItWas(): Unit = {
    val world = meadow()
    val life = new Wildlife
    val who = new Walkers(1)
    play(life, world, 0.05f, who)()
    val one = slotsOf(life)(i => life.kindOf(i).way == Flock).head
    val flock = slotsOf(life)(i => (life.kindOf(i) eq life.kindOf(one)) && Math.hypot(life.x(i) - life.x(one), life.y(i) - life.y(one)) < 4.0)
    assertTrue(s"a flock is a few birds (${flock.size})", flock.size >= 2)
    val stood = flock.map(i => (i, (life.x(i), life.y(i)))).toMap
    assertTrue("pecking on the ground", flock.forall(life.grounded))
    // nobody within their shy of them: they stay down
    who.at(life.x(one) + 9f, life.y(one))
    play(life, world, 2f, who)()
    assertTrue("left alone, they stay", flock.forall(life.grounded))
    // someone comes within their shy of one of them and of no other: within half a second every one of them
    // is in the air all the same
    val shy = life.kindOf(one).shy
    val spots = for (i <- flock; deg <- 0 until 360 by 5; a = Math.toRadians(deg)) yield
      (life.x(i) + (shy * 0.95 * Math.cos(a)).toFloat, life.y(i) + (shy * 0.95 * Math.sin(a)).toFloat)
    val spot = spots.find { case (sx, sy) =>
      val far = flock.map(i => Math.hypot(life.x(i) - sx, life.y(i) - sy)).sorted
      far.head < shy && far(1) > shy * 1.08
    }
    assertTrue("somewhere to stand within reach of one bird alone", spot.isDefined)
    who.at(spot.get._1, spot.get._2)
    play(life, world, 0.5f, who)()
    assertTrue("all up", flock.forall(i => !life.grounded(i)))
    assertTrue("and climbing", flock.forall(i => life.z(i) > 5f))
    assertTrue("away from whoever it was", flock.forall(i => Math.hypot(life.x(i) - who.x(0), life.y(i) - who.y(0)) > shy * 0.9))
    // gone over the edge of the screen
    play(life, world, 10f, who)()
    assertTrue("gone", flock.forall(i => !life.shown(i)))
    // and back where they stood, on the ground, once nobody is by
    who.gone()
    play(life, world, 70f, who)()
    assertTrue("back", flock.forall(life.shown))
    assertTrue("down", flock.forall(life.grounded))
    for (i <- flock) assertTrue("where it stood", Math.hypot(life.x(i) - stood(i)._1, life.y(i) - stood(i)._2) < 2.5)
  }

  @Test def nothingEverStandsWhereNothingCould(): Unit = {
    val world = meadow()
    val life = new Wildlife
    val who = new Walkers(8)
    val rng = new java.util.Random(11)
    val px = Array.fill(8)(20f + rng.nextFloat() * 80f); val py = Array.fill(8)(20f + rng.nextFloat() * 75f)
    var looked = 0
    play(life, world, 90f, who) {
      // eight people wandering about the meadow, fast
      for (k <- 0 until 8) {
        px(k) = Math.max(2f, Math.min(117f, px(k) + (rng.nextFloat() - 0.5f) * 0.5f))
        py(k) = Math.max(2f, Math.min(97f, py(k) + (rng.nextFloat() - 0.5f) * 0.5f))
        who.x(k) = px(k); who.y(k) = py(k)
      }
      who.count = 8
      for (i <- slotsOf(life)(life.shown)) {
        val k = life.kindOf(i)
        val t = world.getTile(Math.round(life.x(i)), Math.round(life.y(i)))
        looked += 1
        if (k.afloat) assertTrue(s"${k.name} is on water (${t.name})", (t eq Tile.Water) || (t eq Tile.DeepWater))
        else if (life.grounded(i)) assertTrue(s"${k.name} is on ground to stand on (${t.name} at ${life.x(i)}, ${life.y(i)})", t.walkable)
        assertTrue("never under the ground", life.z(i) >= -0.01f)
        assertTrue(s"${k.name}'s alpha", life.alpha(i) >= 0f && life.alpha(i) <= 1f)
      }
    }
    assertTrue("it was looked at", looked > 10000)
  }

  @Test def nothingButWhatFliesOrPecksLivesInATown(): Unit = {
    val world = meadow(regions = Seq(Region("The Citadel", "sky", 60, 60, 200, hub = true)))
    val life = new Wildlife
    play(life, world, 0.05f, new Walkers(1))()
    val ways = slotsOf(life)(_ => true).map(i => life.kindOf(i).way).toSet
    assertFalse("no rabbit in the streets", ways.contains(Hopper))
    assertTrue("its sparrows and butterflies", ways.contains(Flock) && ways.contains(Flutter))
  }

  @Test def aFrameOfItAllocatesNothing(): Unit = {
    val world = meadow()
    val life = new Wildlife
    val who = new Walkers(4)
    who.x(0) = 60f; who.y(0) = 60f; who.x(1) = 30f; who.y(1) = 80f; who.count = 2
    val fauna = Fauna.of(world)
    val bean = java.lang.management.ManagementFactory.getThreadMXBean.asInstanceOf[com.sun.management.ThreadMXBean]
    val me = Thread.currentThread().getId
    def frames(n: Int, from: Float): Unit = {
      var f = 0
      while (f < n) {
        // the window walking across the meadow and back, so plots come and go
        val at = 30 + ((f / 4) % 60)
        who.x(0) = at.toFloat + 10f
        life.update(world, fauna, Dt, from + f * Dt, at, 30, at + 40, 90, who.x, who.y, who.count, 1f)
        f += 1
      }
    }
    frames(4000, 0f)
    val before = bean.getThreadAllocatedBytes(me)
    frames(4000, 70f)
    val after = bean.getThreadAllocatedBytes(me)
    assertTrue(s"allocated ${after - before} bytes in 4000 frames", after - before < 4096)
  }

  @Test def everyZoneOfTheWorldHasWildlifeOnItsOwnGround(): Unit = {
    val zones = new java.io.File("worlds/realm").listFiles().filter(f => f.getName.endsWith(".json")).sortBy(_.getName)
    var withAny = 0
    for (f <- zones) {
      val world = WorldLoader.loadFromFile(f.getPath)
      val fauna = Fauna.of(world)
      if (world.gates.exists(!_.door) && world.camps.nonEmpty) {
        // a zone's map: its fauna is by its name, and lives on the ground the zone is really made of
        assertTrue(s"${world.name} has wildlife", fauna.homes.nonEmpty)
        val salt = world.name.hashCode
        val homes = (for (py <- 0 until world.height / Plot; px <- 0 until world.width / Plot;
                          h = fauna.homeOf(world, px, py, salt, 1f) if h != null) yield h.kind)
        val plots = (world.width / Plot) * (world.height / Plot)
        assertTrue(s"${world.name}: something lives on ${homes.size} of its $plots plots", homes.size >= plots / 25)
        assertTrue(s"${world.name}: not on every plot (${homes.size} of $plots)", homes.size <= plots / 3)
        // ...and on every kind of ground it has much of: no stretch of it with nothing on it
        val grounds = (for (py <- 0 until world.height / Plot; px <- 0 until world.width / Plot) yield {
          val t = world.getTile(Fauna.homeCellX(px, py, salt), Fauna.homeCellY(px, py, salt))
          (t, fauna.homeOf(world, px, py, salt, 1f) != null)
        }).filter(_._1.walkable).groupBy(_._1)
        // (much of: a ninetieth of its plots and more, which is the 150 plots it was when a zone's map was 800
        // cells a side and is two thousand now it is 2,950; at 150 the old snow the Shogunate's hot springs lay
        // over the Metropolis's border, 151 plots of 177,000, was held to wildlife of the Metropolis's own)
        for ((tile, of) <- grounds if of.size >= Math.max(150, plots / 90))
          assertTrue(s"${world.name}: something lives on its ${tile.name} (${of.count(_._2)} of ${of.size} plots)", of.count(_._2) >= of.size / 20)
        assertTrue(s"${world.name}: ${homes.map(_.name).distinct.sorted.mkString(", ")}", homes.map(_.way).distinct.size >= 3)
        withAny += 1
      } else assertSame(s"${world.name} (a building's inside) has none", Fauna.None, fauna)
    }
    // (every zone of the world's, however many there are: a table of its own each, as a zone is added)
    assertEquals("every zone of the world", com.gridgame.common.WorldRegistry.MmoZones.size, withAny)
    assertEquals(com.gridgame.common.WorldRegistry.MmoZones.map(z => com.gridgame.common.WorldRegistry.mmoZoneTitle(z).toLowerCase).toSet,
      Fauna.zones.toSet)
  }
}
