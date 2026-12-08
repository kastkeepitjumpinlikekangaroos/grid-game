package com.gridgame.server

import com.gridgame.common.WorldRegistry
import com.gridgame.common.model._
import com.gridgame.common.protocol._
import org.junit.Assert._
import org.junit.Test

/**
 * An adventure's waves (design/mmo.md, *Adventures*; server/game `Waves`), each rule on a clock of the test's own: a
 * hall of the test's own (a long room, its door at its near end, its waves of Jackals and then Yetis from its far end),
 * a world that doesn't end. The first wave a moment after the first player comes in, its mobs at the far end; marching
 * at whoever is nearest wherever they are in the hall, slowly until near; a wave cleared bringing the next after a
 * breather, the same mobs back for a kind's next wave; the whole party fallen clearing the hall and the waves beginning
 * again from the first; nobody left forgetting it all; a wave's mob dropping no gold; everyone told how the waves stand,
 * as they change and as they arrive; and nobody of a town in the hall.
 */
class WavesTest {
  private val W = 23
  private val H = 102
  private val Door = H - 1
  private val Spawn = WaveSpawn(Seq("Jackal", "Yeti"), 1, 1, W - 2, 6)
  private val Hall = "necropolis_wyrms_rest"

  private def hall(): WorldData = {
    val tiles = Array.tabulate[Tile](H, W)((y, x) => if (x == 0 || y == 0 || x == W - 1 || y == H - 1) Tile.Wall else Tile.Stone)
    for (x <- 10 to 12) tiles(Door)(x) = Tile.GateFloor
    val door = Gate("door", "necropolis", "wyrms_rest", 10, Door, 3, 1, 11, Door - 4, door = true)
    val name = WorldRegistry.mmoZoneTitle(Hall)
    val region = Region(name, "indoors", W / 2, H / 2, 52)
    new WorldData(name, W, H, tiles, Seq(new Position(5, H - 8), new Position(17, H - 8), new Position(11, H - 10)), "indoors",
      Seq(region), Seq(door), null, Nil, Nil, Nil, Nil, Nil, Spawn)
  }

  private def zone(clock: com.gridgame.common.GameClock.Manual): SimMatch = {
    val m = new SimMatch(clock, hall(), persistent = true)
    m.instance.mobRandom = new java.util.Random(7)
    m
  }

  /** Arrived at the door's arrival, as through the door, and made tough enough to stand among the waves. */
  private def comeIn(m: SimMatch, x: Int = 11, y: Int = Door - 4): Player = {
    val p = m.arrive(CharacterId.Wizard, new Position(x, y))
    p.setMaxHealth(100000); p.setHealth(100000)
    p
  }

  private def waves(m: SimMatch, p: Player): Seq[GameEventPacket] =
    m.tcpSent(p).collect { case e: GameEventPacket if e.getEventType == GameEvent.WAVE => e }

  private def alive(m: SimMatch): Seq[Player] = m.instance.waveMobs.filterNot(_.isDead)

  private def nearest(m: SimMatch, p: Player): Double =
    alive(m).map(o => Math.hypot(o.getPosition.getX - p.getPosition.getX, o.getPosition.getY - p.getPosition.getY)).min

  private def clear(m: SimMatch): Unit = m.instance.waveMobs.foreach(o => o.synchronized { o.setHealth(0) })

  @Test def theFirstWaveComesAMomentAfterThePartyComesInAtTheHallsFarEnd(): Unit = Sim() { clock =>
    val m = zone(clock)
    assertTrue(m.instance.world.isAdventure)
    // Nobody of a town stands in it, though its one region is named
    assertFalse(m.instance.hasTowns)
    assertEquals(0, m.instance.registry.size)
    m.advance(5000)
    assertEquals("nothing while nobody is in it", 0, m.instance.waveNumber)
    val p = comeIn(m)
    m.advance(150)
    val coming = waves(m, p)
    assertEquals(Seq(WaveWord.COMING), coming.map(_.getRank))
    assertEquals(1, coming.head.getKills.toInt)
    assertEquals((Adventure.FirstWaveMs / 1000).toInt, coming.head.getRemainingSeconds)
    m.advance(Adventure.FirstWaveMs - 400)
    assertEquals("not yet", 0, m.instance.waveNumber)
    assertTrue(m.instance.waveMobs.isEmpty)
    m.advance(400)
    assertEquals(1, m.instance.waveNumber)
    val jackal = CharacterDef.mobNamed("Jackal")
    val first = m.instance.waveMobs
    assertEquals(Adventure.sizeOf(1, jackal.maxHealth), first.size)
    assertTrue("more than a camp's", first.size > 5)
    for (o <- first) {
      assertTrue("a mob", Mob.is(o.getId))
      assertEquals(jackal.id.id, o.getCharacterId)
      assertFalse(o.isDead)
      assertSame("in the match", o, m.instance.registry.get(o.getId))
    }
    assertEquals("each on a cell of its own", first.size, first.map(o => (o.getPosition.getX, o.getPosition.getY)).distinct.size)
    // ...far up the hall, where the waves begin, and nowhere near whoever came in
    for (o <- first) assertTrue(s"${o.getPosition}", o.getPosition.getY <= 1 + Spawn.height + 2)
    val under = waves(m, p).last
    assertEquals(WaveWord.UNDER_WAY, under.getRank)
    assertEquals(1, under.getKills.toInt)
    assertEquals(first.size, under.getDeaths.toInt)
  }

  @Test def aWaveMarchesSlowlyAtWhoeverIsInTheHallWhereverTheyAreAndStrikesOnceNear(): Unit = Sim() { clock =>
    val m = zone(clock)
    val p = comeIn(m)
    m.advance(Adventure.FirstWaveMs + 150)
    assertEquals(1, m.instance.waveNumber)
    // Ninety cells off: further than a camp's mob chases anyone, and they come all the same
    val far = nearest(m, p)
    assertTrue(s"$far", far > Mob.ChaseCells + 10)
    val jackal = CharacterDef.mobNamed("Jackal")
    val own = Movement.stepIntervalMs(jackal.moveSpeed, charging = false, chargeLevel = 0, phased = false,
      speedBoost = false, slowed = false, slowMultiplier = 1f)
    m.advance(4000)
    val came = far - nearest(m, p)
    assertTrue(s"they came $came cells", came > 5)
    // ...slowly: well under what their own pace would have covered (a step straight down the hall is one of their
    // intervals, across the screen two)
    val atOwnPace = 4000.0 / own
    assertTrue(s"$came cells in 4s, at their own pace up to $atOwnPace", came < atOwnPace * 0.6)
    // They close and strike
    val before = p.getHealth
    var t = 0
    while (p.getHealth == before && t < 90000) { m.advance(500); t += 500 }
    assertTrue("struck once they were near", p.getHealth < before)
    assertTrue(s"${nearest(m, p)}", nearest(m, p) <= Adventure.MarchCells + 2)
  }

  @Test def aClearedWaveBringsTheNextAfterABreatherAndAKindsMobsComeBackForItsNextWave(): Unit = Sim() { clock =>
    val m = zone(clock)
    val p = comeIn(m)
    m.advance(Adventure.FirstWaveMs + 150)
    val first = m.instance.waveMobs
    val ids = first.map(_.getId)
    waves(m, p)
    clear(m)
    m.advance(150)
    val cleared = waves(m, p)
    assertEquals(Seq(WaveWord.CLEARED), cleared.map(_.getRank))
    assertEquals(1, cleared.head.getKills.toInt)
    assertEquals((Adventure.BreatherMs / 1000).toInt, cleared.head.getRemainingSeconds)
    assertTrue(m.instance.waveMobs.isEmpty)
    m.advance(Adventure.BreatherMs - 300)
    assertEquals(1, m.instance.waveNumber)
    m.advance(300)
    // The second wave is the map's second kind: Yetis, fewer of them, each tougher
    assertEquals(2, m.instance.waveNumber)
    val yeti = CharacterDef.mobNamed("Yeti")
    val second = m.instance.waveMobs
    assertEquals(Adventure.sizeOf(2, yeti.maxHealth), second.size)
    assertTrue(second.forall(_.getCharacterId == yeti.id.id))
    assertTrue("fewer than the jackals", second.size < first.size)
    // The third is Jackals again, more of them than the first: the first's back (alive, whole, at the far end) and more
    clear(m)
    m.advance(150 + Adventure.BreatherMs)
    assertEquals(3, m.instance.waveNumber)
    val third = m.instance.waveMobs
    assertTrue(third.size > first.size)
    assertEquals("the same mobs back", ids, third.take(ids.size).map(_.getId))
    assertTrue(third.forall(o => !o.isDead && o.getHealth == o.getMaxHealth))
    assertTrue(third.forall(_.getPosition.getY <= 1 + Spawn.height + 2))
    assertEquals("no more players in the match than mobs were ever needed at once",
      1 + third.size + second.size, m.instance.registry.size)
  }

  @Test def whenTheWholePartyFallsTheHallIsClearedAndTheWavesBeginAgainFromTheFirst(): Unit = Sim() { clock =>
    val m = zone(clock)
    val a = comeIn(m, 8)
    val b = comeIn(m, 14)
    m.advance(Adventure.FirstWaveMs + 150)
    clear(m)
    m.advance(150 + Adventure.BreatherMs)
    assertEquals(2, m.instance.waveNumber)
    waves(m, a); waves(m, b)
    // One falls: the waves go on
    a.synchronized { a.setHealth(0) }
    m.advance(150)
    assertEquals(2, m.instance.waveNumber)
    assertTrue(alive(m).nonEmpty)
    // Both: the party has fallen
    b.synchronized { b.setHealth(0) }
    m.advance(120)
    assertEquals(0, m.instance.waveNumber)
    assertTrue("what was left of the wave fell where it stood", alive(m).isEmpty)
    val fallen = waves(m, b)
    assertEquals(Seq(WaveWord.FALLEN), fallen.map(_.getRank))
    assertEquals((Adventure.AgainMs / 1000).toInt, fallen.head.getRemainingSeconds)
    // They come back by the door (their region's spawn points) and wave one comes again
    a.setHealth(a.getMaxHealth); b.setHealth(b.getMaxHealth)
    m.advance(Adventure.AgainMs + 200)
    assertEquals(1, m.instance.waveNumber)
    assertTrue(m.instance.waveMobs.forall(_.getCharacterId == CharacterDef.mobNamed("Jackal").id.id))
  }

  @Test def aHallNobodyIsLeftInForgetsItsWaves(): Unit = Sim() { clock =>
    val m = zone(clock)
    val p = comeIn(m)
    m.advance(Adventure.FirstWaveMs + 150)
    assertEquals(1, m.instance.waveNumber)
    m.instance.handler.removePlayer(p.getId)
    m.advance(150)
    assertEquals(0, m.instance.waveNumber)
    assertTrue(alive(m).isEmpty)
    assertEquals(0L, m.instance.nextWaveDue)
    // Whoever comes in next begins from the first wave, a moment after they come in
    m.advance(30000)
    val q = comeIn(m)
    m.advance(150)
    assertEquals(Seq(WaveWord.COMING), waves(m, q).map(_.getRank))
    m.advance(Adventure.FirstWaveMs)
    assertEquals(1, m.instance.waveNumber)
  }

  @Test def anArrivalIsToldHowTheWavesStand(): Unit = Sim() { clock =>
    val m = zone(clock)
    comeIn(m)
    m.advance(Adventure.FirstWaveMs + 150)
    val n = alive(m).size
    val q = comeIn(m, 14)
    val told = waves(m, q)
    assertEquals(Seq(WaveWord.UNDER_WAY), told.map(_.getRank))
    assertEquals(1, told.head.getKills.toInt)
    assertEquals(n, told.head.getDeaths.toInt)
  }

  @Test def aWavesMobKilledDropsNoGold(): Unit = Sim() { clock =>
    val m = zone(clock)
    val p = comeIn(m)
    m.advance(Adventure.FirstWaveMs + 150)
    val o = alive(m).head
    // Shot from beside it at one health, as a camp's mob is killed (QuestsTest)
    p.setPosition(new Position(o.getPosition.getX + 2, o.getPosition.getY))
    o.synchronized { o.setHealth(1) }
    m.launch(p, ProjectileType.NORMAL, -1f, 0f)
    var ticks = 0
    while (!o.isDead && ticks < 40) { m.tick(); ticks += 1 }
    assertTrue("killed", o.isDead)
    assertTrue("its death told", m.tcpSent(p).exists { case e: GameEventPacket => e.getEventType == GameEvent.KILL && o.getId.equals(e.getTargetId); case _ => false })
    assertEquals("no gold where it fell", Nil, m.instance.goldLying)
    // ...nor does it come back, as a camp's does: dead until its wave is over
    m.advance(Mob.RespawnMs + 1000)
    assertTrue(o.isDead)
  }

  @Test def aZoneWithoutWavesHasNone(): Unit = Sim() { clock =>
    val tiles = Array.fill[Tile](60, 60)(Tile.Grass)
    val m = new SimMatch(clock, new WorldData("plain", 60, 60, tiles, Seq(new Position(30, 30))), persistent = true)
    val p = m.arrive(CharacterId.Wizard, new Position(30, 30))
    m.advance(Adventure.FirstWaveMs * 3)
    assertEquals(0, m.instance.waveNumber)
    assertTrue(waves(m, p).isEmpty)
  }
}
