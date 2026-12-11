package com.gridgame.server

import com.gridgame.common.WorldRegistry
import com.gridgame.common.model._
import com.gridgame.common.protocol._
import com.gridgame.server.game.{MobState, Mobs}
import org.junit.Assert._
import org.junit.Test

import scala.collection.mutable

/**
 * The mobs of a world whose map has camps (design/mmo.md, *Mobs*; server/game `Mobs`), each rule on
 * a clock of the test's own: a camp filled as its world begins, asleep while nobody is near, its
 * mobs strolling when someone is, setting upon whoever comes too close (or hurts one from further
 * off), the ones that lumber slow and hitting hard and the ones that run quick and hitting lightly,
 * no further than their leash, round what is in the way, never onto a gate's pad; no mob's blow
 * landing on another; a mob killed scoring nothing and back at its camp in its time; and a mob's kill
 * a death like any other. Players here stand where the test puts them (`at`).
 */
class MobsTest {
  private val Size = 300
  private val Cx = 130
  private val Cy = 130
  // Further from the camp than anyone is told of it from
  private val FarX = 10
  private val FarY = 10

  private def world(mob: String, count: Int, walls: Seq[(Int, Int)] = Nil, gates: Seq[Gate] = Nil): WorldData = {
    val tiles = Array.fill[Tile](Size, Size)(Tile.Grass)
    walls.foreach { case (x, y) => tiles(y)(x) = Tile.Wall }
    new WorldData("mobs", Size, Size, tiles, Seq(new Position(FarX, FarY)), "sky", Nil, gates, null, Seq(Camp(Cx, Cy, 6, mob, count)))
  }

  private def zone(clock: com.gridgame.common.GameClock.Manual, mob: String, count: Int = 1, walls: Seq[(Int, Int)] = Nil,
                   gates: Seq[Gate] = Nil, byRange: Boolean = false): SimMatch = {
    val m = new SimMatch(clock, world(mob, count, walls, gates), persistent = true, byRange = byRange)
    // A stroll and its pauses the same at every run
    m.instance.mobRandom = new java.util.Random(7)
    m
  }

  private def mobs(m: SimMatch): Seq[MobState] = m.instance.mobCamps.flatMap(_.mobs).toSeq
  private def at(p: Player, x: Int, y: Int): Unit = p.setPosition(new Position(x, y))
  private def where(p: Player): (Int, Int) = (p.getPosition.getX, p.getPosition.getY)
  private def cells(a: Player, x: Int, y: Int): Double = Math.hypot(a.getPosition.getX - x, a.getPosition.getY - y)
  private def cells(a: Player, b: Player): Double = cells(a, b.getPosition.getX, b.getPosition.getY)
  /** Someone who can take any number of blows. */
  private def tough(p: Player): Player = { p.setMaxHealth(100000); p.setHealth(100000); p }

  /**
   * Every blow `p` takes from here on: when, and what it took. Read off the projectile tick alone,
   * which is where a blow lands: someone that tough mends hundreds of health at every player tick,
   * and their health from one moment to the next says nothing.
   */
  private def blowsOn(m: SimMatch, p: Player, also: String => Unit = _ => ()): mutable.Buffer[(Long, Int)] = {
    val blows = mutable.Buffer[(Long, Int)]()
    var health = p.getHealth
    m.clockwork.afterEach = { what =>
      if (what == "projectiles" && p.getHealth < health) blows += ((m.at, health - p.getHealth))
      health = p.getHealth
      also(what)
    }
    blows
  }
  /** A mob made to turn on whoever is near enough to have hurt it. */
  private def provoke(mob: MobState): Unit = mob.player.damage(1)

  @Test def aWorldsCampsAreFilledAsItBegins(): Unit = Sim() { clock =>
    val m = zone(clock, "Yeti", count = 3)
    assertTrue(m.instance.hasMobs)
    val yetis = mobs(m)
    assertEquals(3, yetis.size)
    yetis.foreach { mob =>
      val p = mob.player
      assertTrue("a mob's id", Mob.is(p.getId) && TeamAssignment.isBot(p.getId))
      assertSame("in the match as a player is", p, m.instance.registry.get(p.getId))
      assertEquals(CharacterId.Yeti.id, p.getCharacterId)
      assertEquals("Yeti", p.getName)
      assertEquals(CharacterDef.get(CharacterId.Yeti).maxHealth, p.getHealth)
      assertEquals("at its home", (mob.homeX, mob.homeY), where(p))
      assertTrue("inside its camp", Camp(Cx, Cy, 6, "Yeti", 3).contains(mob.homeX, mob.homeY))
      assertNull("no connection", p.getTcpChannel)
    }
    assertEquals("each on a cell of its own", 3, yetis.map(y => (y.homeX, y.homeY)).distinct.size)
    assertEquals("ids of their own", 3, yetis.map(_.player.getId).distinct.size)
    // The same cells whenever the zone is opened
    val again = zone(clock, "Yeti", count = 3)
    assertEquals(yetis.map(y => (y.homeX, y.homeY)), mobs(again).map(y => (y.homeX, y.homeY)))
    // The mobs' clock is one of the world's own
    assertTrue(m.instance.clocked.exists(_.name == "mobs"))
  }

  @Test def aMatchOnAMapWithCampsHasNoMobs(): Unit = Sim() { clock =>
    // Mobs are the world's: a lobby's match played on such a map has none, and no clock for them
    val m = new SimMatch(clock, world("Yeti", 3))
    assertFalse(m.instance.hasMobs)
    assertEquals(0, m.instance.registry.size)
    assertFalse(m.instance.clocked.exists(_.name == "mobs"))
  }

  @Test def aCampNamingNoMobThereIsStaysEmpty(): Unit = Sim() { clock =>
    val m = ServerTestKit.quietly(zone(clock, "Dragon", count = 3))
    assertFalse(m.instance.hasMobs)
    assertEquals(0, m.instance.registry.size)
  }

  @Test def aCampSleepsWhileNobodyIsNear(): Unit = Sim() { clock =>
    val m = zone(clock, "Jackal", count = 5)
    val far = m.join(CharacterId.Spaceman, FarX, FarY)
    assertTrue("further than anyone is told of it from", cells(far, Cx, Cy) > Mob.WakeCells)
    m.clearSent()
    m.advance(30000)
    assertEquals(0, m.instance.campsAwake)
    mobs(m).foreach(mob => assertEquals("at home", (mob.homeX, mob.homeY), where(mob.player)))
    // Nothing is said of a sleeping camp: this match tells everyone everything, and heard nothing
    val heard = m.sent(far)
    assertTrue(s"nothing about a mob: $heard", heard.collect { case u: PlayerUpdatePacket if Mob.is(u.getPlayerId) => u }.isEmpty)
    // A step inside the range wakes it, a step back out puts it to sleep again
    at(far, Cx + Mob.WakeCells, Cy)
    m.advance(200)
    assertEquals(1, m.instance.campsAwake)
    at(far, Cx + Mob.WakeCells + 1, Cy)
    m.advance(200)
    assertEquals(0, m.instance.campsAwake)
  }

  @Test def aCampAsleepIsOutOfWhatTheTicksWalkAndBackAsItWakes(): Unit = Sim() { clock =>
    // (ClientRegistry.sleeps: a zone four times as wide has 2,500 mobs, nearly all asleep, and what a tick
    // walks is those awake)
    val m = zone(clock, "Jackal", count = 5, byRange = true)
    val reg = m.instance.registry
    val jackals = mobs(m)
    assertTrue("asleep from the first", jackals.forall(j => reg.isAsleep(j.player.getId)))
    assertEquals("nobody for a tick to walk", 0, reg.awakeCount)
    assertEquals("and every one of them in the registry all the same", 5, reg.size)
    jackals.foreach(j => assertSame("found by its id", j.player, reg.get(j.player.getId)))
    val far = m.arrive(CharacterId.Spaceman, new Position(FarX, FarY))
    m.advance(3000)
    import scala.jdk.CollectionConverters._
    assertEquals("the player alone is walked", Seq(far), reg.getAwake.asScala.toSeq)
    assertTrue(jackals.forall(j => reg.isAsleep(j.player.getId)))
    m.clearSent()
    // Someone comes within a camp's waking: its mobs are walked again from the look that wakes it, which is
    // long before anyone could be told of them or reach them (Mob.WakeCells is past Sight.Farthest by as far
    // as a mob chases)
    at(far, Cx + Mob.WakeCells, Cy)
    m.advance(200)
    assertEquals(1, m.instance.campsAwake)
    assertTrue("awake: walked by the ticks", jackals.forall(j => !reg.isAsleep(j.player.getId)))
    assertEquals(6, reg.awakeCount)
    assertTrue("too far off to be told of any of them yet",
      m.sent(far).collect { case j: PlayerJoinPacket if Mob.is(j.getPlayerId) => j }.isEmpty)
    // ...and walking up to them they are told of each, who it is and how it stands, as of anyone come into sight
    at(far, Cx + 40, Cy)
    m.advance(200)
    val told = m.sent(far)
    jackals.foreach { j =>
      assertTrue(s"told who ${j.player.getId} is", told.exists { case w: PlayerJoinPacket => w.getPlayerId == j.player.getId; case _ => false })
    }
    // Away again: asleep, home and whole, and out of what the ticks walk
    at(far, Cx + Mob.WakeCells + 1, Cy)
    m.advance(200)
    assertEquals(0, m.instance.campsAwake)
    assertTrue(jackals.forall(j => reg.isAsleep(j.player.getId)))
    assertEquals(Seq(far), reg.getAwake.asScala.toSeq)
    jackals.foreach(j => assertEquals("at home", (j.homeX, j.homeY), where(j.player)))
  }

  @Test def someonePutDownBesideACampAsleepFightsItsMobsFromTheNextLook(): Unit = Sim() { clock =>
    // Nobody walks up to a camp without waking it from afar; someone the server puts down beside one (through a
    // gate, back to life) finds it awake at the mobs' next look, a tenth of a second on
    val m = zone(clock, "Jackal", count = 3)
    val p = tough(m.join(CharacterId.Spaceman, FarX, FarY))
    m.advance(1000)
    assertTrue(mobs(m).forall(j => m.instance.registry.isAsleep(j.player.getId)))
    val blows = blowsOn(m, p)
    at(p, Cx + 3, Cy)
    m.advance(Mobs.ThinkMs + 10)
    assertTrue("awake at the next look", mobs(m).forall(j => !m.instance.registry.isAsleep(j.player.getId)))
    m.advance(4000)
    assertTrue("and they set upon whoever stands among them", blows.nonEmpty)
    // ...and can be struck: the tick's own grid has them
    val jackal = mobs(m).find(!_.player.isDead).get
    jackal.player.setHealth(1)
    val jp = jackal.player.getPosition
    val pp = p.getPosition
    val d = Math.max(1.0, Math.hypot(jp.getX - pp.getX, jp.getY - pp.getY)).toFloat
    m.launch(p, ProjectileType.NORMAL, (jp.getX - pp.getX) / d, (jp.getY - pp.getY) / d)
    m.advance(600)
    assertTrue("a shot at one of them lands", mobs(m).exists(_.player.isDead))
  }

  @Test def anArrivalBesideACampAsleepIsToldOfItsMobsWithEverythingElseThere(): Unit = Sim() { clock =>
    // Through a gate, or into the world: whoever is asleep where they arrive is among those the ticks walk at
    // once (Mobs.stirNear), and the world's next pass tells the arrival of each, with no look of the mobs'
    // clock between (left to the look, a room's people came into sight a frame after the room did)
    val m = zone(clock, "Jackal", count = 4, byRange = true)
    val reg = m.instance.registry
    assertTrue(mobs(m).forall(j => reg.isAsleep(j.player.getId)))
    val p = m.arrive(CharacterId.Spaceman, new Position(Cx + 30, Cy))
    assertTrue("among those the ticks walk as the arrival is", mobs(m).forall(j => !reg.isAsleep(j.player.getId)))
    assertEquals("the camp itself not woken yet: that is its clock's", 0, m.instance.campsAwake)
    val told = m.sent(p)
    mobs(m).foreach { j =>
      assertTrue(s"told who ${j.player.getId} is in their first sight", told.exists { case w: PlayerJoinPacket => w.getPlayerId == j.player.getId; case _ => false })
    }
    // The look wakes the camp as it would have
    m.advance(Mobs.ThinkMs + 10)
    assertEquals(1, m.instance.campsAwake)
    // Someone who arrives and is gone before any look: the camp's mobs are rested again by the look
    val far = zone(clock, "Jackal", count = 4, byRange = true)
    val q = far.arrive(CharacterId.Spaceman, new Position(Cx + 30, Cy))
    assertTrue(mobs(far).forall(j => !far.instance.registry.isAsleep(j.player.getId)))
    at(q, FarX, FarY)
    far.advance(Mobs.ThinkMs + 10)
    assertEquals(0, far.instance.campsAwake)
    assertTrue("asleep again, with nobody near after all", mobs(far).forall(j => far.instance.registry.isAsleep(j.player.getId)))
    // ...and an arrival far from the camp stirs nothing
    val none = zone(clock, "Jackal", count = 4, byRange = true)
    none.arrive(CharacterId.Spaceman, new Position(FarX, FarY))
    assertTrue(mobs(none).forall(j => none.instance.registry.isAsleep(j.player.getId)))
  }

  @Test def theLookRoundWakesExactlyTheCampsSomeoneIsNear(): Unit = Sim() { clock =>
    // The look asks, for each player, only the camps of the squares of a grid near them (Mobs.bucketCamps): the
    // same camps awake, and the same players in each one's reach, as every player against every camp finds
    val size = 1500
    val tiles = Array.fill[Tile](size, size)(Tile.Grass)
    val camps = for (cy <- 20 until size by 70; cx <- 20 until size by 70) yield Camp(cx, cy, 5, "Jackal", 1)
    val w = new WorldData("many camps", size, size, tiles, Seq(new Position(8, 8)), "sky", Nil, Nil, null, camps)
    val m = new SimMatch(clock, w, persistent = true)
    m.instance.mobRandom = new java.util.Random(7)
    assertEquals(camps.size, m.instance.mobCamps.length)
    val rnd = new java.util.Random(5)
    val players = (0 until 14).map(i => tough(m.join(CharacterId.Spaceman, 8 + i, 8)))
    // (Corners, edges, the lines between two squares of the grid, and anywhere)
    val edges = Seq(0, 1, Mobs.BucketCells - 1, Mobs.BucketCells, Mobs.BucketCells + 1, 2 * Mobs.BucketCells - 1,
      2 * Mobs.BucketCells, size - 2, size - 1)
    for (round <- 1 to 60) {
      players.foreach { p =>
        val x = if (rnd.nextInt(3) == 0) edges(rnd.nextInt(edges.length)) else rnd.nextInt(size)
        val y = if (rnd.nextInt(3) == 0) edges(rnd.nextInt(edges.length)) else rnd.nextInt(size)
        at(p, x, y)
      }
      // (One of them dead, one safe: near enough to wake a camp, and nobody a mob goes after)
      players(0).setHealth(0)
      clock.advance(Mobs.ThinkMs)
      m.instance.tickMobs()
      m.instance.mobCamps.foreach { c =>
        def cellsSq(p: Player) = { val dx = p.getPosition.getX - c.camp.x; val dy = p.getPosition.getY - c.camp.y; dx * dx + dy * dy }
        val near = players.exists(p => cellsSq(p) <= Mob.WakeCells * Mob.WakeCells)
        assertEquals(s"round $round: the camp at (${c.camp.x},${c.camp.y}) awake", near, c.awake)
        import scala.jdk.CollectionConverters._
        val reach = players.filter(p => !p.isDead && cellsSq(p) <= Mob.LeashCells * Mob.LeashCells).toSet
        assertEquals(s"round $round: who the camp at (${c.camp.x},${c.camp.y}) may go after", reach, c.inReach.asScala.toSet)
        assertEquals(s"round $round: its mob walked by the ticks while it is awake and no longer",
          !near, m.instance.registry.isAsleep(c.mobs.head.player.getId))
      }
      assertEquals(m.instance.mobCamps.count(_.awake), m.instance.campsAwake)
      players(0).setHealth(players(0).getMaxHealth)
    }
  }

  @Test def awakeItsMobsStrollAboutTheirHomes(): Unit = Sim() { clock =>
    val m = zone(clock, "Jackal", count = 5)
    // Near enough to see them, too far to be set upon
    val watcher = m.join(CharacterId.Spaceman, Cx + 45, Cy)
    val moved = mutable.Set[MobState]()
    val stepsAt = mutable.Map[MobState, mutable.Buffer[Long]]()
    val was = mutable.Map[MobState, (Int, Int)]()
    mobs(m).foreach(mob => was(mob) = where(mob.player))
    m.clockwork.afterEach = { what =>
      if (what == "mobs") mobs(m).foreach { mob =>
        val now = where(mob.player)
        assertTrue(s"no further than a stroll from home: $now from ${(mob.homeX, mob.homeY)}",
          Math.abs(now._1 - mob.homeX) <= Mob.StrollCells && Math.abs(now._2 - mob.homeY) <= Mob.StrollCells)
        assertNull("after nobody", mob.target)
        if (now != was(mob)) {
          assertTrue("a cell at a time", Math.abs(now._1 - was(mob)._1) <= 1 && Math.abs(now._2 - was(mob)._2) <= 1)
          moved += mob
          stepsAt.getOrElseUpdate(mob, mutable.Buffer()) += m.at
          was(mob) = now
        }
      }
    }
    m.advance(60000)
    assertEquals("every one of them walked about", 5, moved.size)
    // At a stroll: no two steps of one nearer each other than its stroll's pace
    val stroll = Math.round(Movement.stepIntervalMs(CharacterDef.get(CharacterId.Jackal).moveSpeed, false, 0, false, false, false, 1f) * Mob.StrollPace)
    stepsAt.values.foreach(times => times.toSeq.zip(times.toSeq.drop(1)).foreach { case (a, b) => assertTrue(s"${b - a}ms", b - a >= stroll - 10) })
    assertEquals("no blow thrown at nobody", 0, m.instance.projectileManager.getAll.size)
    assertEquals(watcher.getMaxHealth, watcher.getHealth)
    // No two of a camp on one cell
    assertEquals(5, mobs(m).map(mob => where(mob.player)).distinct.size)
  }

  @Test def aMobSetsUponWhoeverComesWithinItsReachAndNobodyFurtherOff(): Unit = Sim() { clock =>
    val m = zone(clock, "Yeti")
    val yeti = mobs(m).head
    val aggro = yeti.kind.mob.aggroCells.toInt
    // As near as a stroll could never bring it within reach of
    val p = tough(m.join(CharacterId.Spaceman, yeti.homeX + aggro + Mob.StrollCells + 2, yeti.homeY))
    val none = blowsOn(m, p)
    m.advance(20000)
    assertNull("left alone", yeti.target)
    assertTrue(none.isEmpty)
    // Inside its reach of where it stands now: set upon
    at(p, yeti.player.getPosition.getX + aggro, yeti.player.getPosition.getY)
    val seenAt = m.at
    val blows = blowsOn(m, p)
    m.advance(200)
    assertSame(p, yeti.target)
    m.advance(12000)
    assertTrue("it came for them", cells(yeti.player, p) <= 2.0)
    assertTrue(s"and struck, again and again: $blows", blows.size >= 4)
    assertTrue("no blow the moment it turns on someone", blows.head._1 - seenAt >= 400)
    val blow = ProjectileDef.get(yeti.kind.primaryProjectileType)
    blows.foreach { case (_, took) => assertEquals("its blow's own damage", blow.damage, took) }
    val struckAt = blows.map(_._1).toSeq
    struckAt.zip(struckAt.drop(1)).foreach { case (a, b) => assertTrue(s"${b - a}ms between two blows", b - a >= yeti.kind.mob.attackEveryMs - 40) }
  }

  // Every mob there is, one at a time at a camp of its own (design/mmo.md, *Mobs*: one for each land
  // of each zone, five a zone, most of which no other case here stands in front of): it sets upon
  // whoever comes within its reach, closes to where it strikes from, and lands its own blow again
  // and again, each for that blow's damage and no oftener than it may
  @Test def everyMobThereIsSetsUponWhoeverComesNearAndLandsItsOwnBlow(): Unit = Sim() { clock =>
    assertEquals(5 * WorldRegistry.MmoZones.size, CharacterDef.mobs.size)
    for (kind <- CharacterDef.mobs) {
      val name = kind.displayName
      val m = zone(clock, kind.id.name)
      val mob = mobs(m).head
      assertSame(s"the camp's $name", kind, mob.kind)
      val blow = ProjectileDef.get(kind.primaryProjectileType)
      val traits = kind.mob
      // Just inside its reach of where it stands, on open ground
      val p = tough(m.join(CharacterId.Spaceman, mob.player.getPosition.getX + traits.aggroCells.toInt - 1, mob.player.getPosition.getY))
      val blows = blowsOn(m, p)
      m.advance(300)
      assertSame(s"$name turned on whoever came within ${traits.aggroCells} cells", p, mob.target)
      m.advance(15000)
      assertTrue(s"$name struck, again and again: ${blows.size} blows in fifteen seconds", blows.size >= 4)
      blows.foreach { case (_, took) => assertEquals(s"$name's ${blow.name} does its own damage", blow.damage, took) }
      val struckAt = blows.map(_._1).toSeq
      struckAt.zip(struckAt.drop(1)).foreach { case (a, b) =>
        assertTrue(s"$name: ${b - a}ms between two blows", b - a >= traits.attackEveryMs - 40) }
      // Where it ends up: beside them, or for one that shoots a few cells off and within its throw
      val apart = cells(mob.player, p)
      if (traits.standOffCells > 2f) {
        assertTrue(s"$name stands off to shoot: $apart cells from its prey", apart >= 2.0 && apart <= blow.maxRange + 1.0)
        // and what it leaves behind it, it leaves on its prey
      } else assertTrue(s"$name came for them: $apart cells", apart <= 2.5)
      assertFalse(s"$name's blow did nothing to itself", mob.player.isDead || mob.player.getHealth < kind.maxHealth)
    }
  }

  @Test def itsFirstBlowComesAMomentAfterItTurnsOnSomeone(): Unit = Sim() { clock =>
    val m = zone(clock, "Yeti")
    val yeti = mobs(m).head
    m.join(CharacterId.Spaceman, FarX, FarY)
    val p = tough(m.join(CharacterId.Spaceman, Cx + 60, Cy))
    m.advance(300)
    // Put down beside it, already within its blow's reach: seen coming all the same
    var turnedAt = -1L
    val blows = blowsOn(m, p, _ => if (turnedAt < 0 && yeti.target != null) turnedAt = m.at)
    at(p, yeti.player.getPosition.getX + 2, yeti.player.getPosition.getY)
    val putAt = m.at
    m.advance(3000)
    assertTrue(s"turned on them within a look round: ${turnedAt - putAt}ms", turnedAt >= putAt && turnedAt - putAt <= 110)
    assertTrue(s"its first blow ${blows.head._1 - turnedAt}ms after", blows.head._1 - turnedAt >= 400 && blows.head._1 - turnedAt <= 700)
  }

  @Test def noTwoOfACampStandOnOneCellHoweverTheyCrowdTheirPrey(): Unit = Sim() { clock =>
    val m = zone(clock, "Jackal", count = 5)
    val p = tough(m.join(CharacterId.Spaceman, Cx + 10, Cy))
    var crowded = 0
    var preyStill = true
    m.clockwork.afterEach = { what =>
      if (what == "mobs") {
        val stood = mobs(m).map(mob => where(mob.player))
        assertEquals(s"each on a cell of its own: $stood", stood.size, stood.distinct.size)
        if (preyStill) assertFalse(s"none on their prey's: $stood", stood.contains(where(p)))
        if (mobs(m).count(mob => cells(mob.player, p) <= 2.0) >= 4) crowded += 1
      }
    }
    m.advance(300)
    mobs(m).foreach(provoke)
    m.advance(6000)
    assertTrue("they were all about them", crowded > 50)
    // ...and as their prey walks through the middle of them (onto their cells: that is the prey's doing)
    preyStill = false
    for (step <- 1 to 30) { at(p, Cx + 10 - step, Cy); m.advance(120) }
  }

  @Test def aStrollIsSlowerThanAChaseAndNeverSlowerThanAClientDrawsAWalk(): Unit = Sim() { clock =>
    for (kind <- CharacterDef.mobs) {
      val m = zone(clock, kind.id.name)
      val mob = mobs(m).head
      val chase = Movement.stepIntervalMs(kind.moveSpeed, false, 0, false, false, false, 1f)
      val stroll = m.instance.mobStepMs(mob)
      assertTrue(s"${kind.displayName} strolls a step every ${stroll}ms, chases one every ${chase}ms", stroll > chase * 1.5)
      // RemoteMotion walks nobody slower than three cells a second
      assertTrue(s"${kind.displayName}'s stroll, ${stroll}ms a step, is drawn as a walk", stroll <= 300)
      mob.returning = true
      assertEquals(s"${kind.displayName} walks home at its own pace", chase.toLong, m.instance.mobStepMs(mob))
    }
  }

  /** How far a mob of this kind gets in a second after someone 20 cells off, and what its blow takes. */
  private def paceAndBlow(mob: String): (Double, Int) = Sim() { clock =>
    val m = zone(clock, mob)
    val it = mobs(m).head
    val p = tough(m.join(CharacterId.Spaceman, it.homeX + 20, it.homeY))
    m.advance(150)
    provoke(it)
    m.advance(150)
    assertSame("hurt, it turns on whoever is near enough to have done it", p, it.target)
    val from = it.player.getPosition
    m.advance(1000)
    val went = cells(it.player, from.getX, from.getY)
    val blows = blowsOn(m, p)
    m.advance(6000)
    val blow = ProjectileDef.get(it.kind.primaryProjectileType).damage
    assertTrue(s"it struck: $blows", blows.nonEmpty)
    blows.foreach { case (_, took) => assertEquals("each blow its own damage", blow, took) }
    (went, blow)
  }

  @Test def aMobChasingStraightAcrossTheScreenGoesAtItsPaceOnTheScreen(): Unit = Sim() { clock =>
    // A step straight across the screen goes twice as far on it as one down it, and takes two intervals, as
    // a player's does (Movement.intervalsFor): every step at one, a mob ran across the screen at twice its
    // pace, and a Jackal's at nearly twice a player's
    val m = zone(clock, "Jackal")
    val it = mobs(m).head
    val p = tough(m.join(CharacterId.Spaceman, it.homeX + 16, it.homeY - 16))
    m.advance(150)
    provoke(it)
    m.advance(150)
    assertSame("after her", p, it.target)
    val from = it.player.getPosition
    m.advance(1000)
    val (dx, dy) = (it.player.getPosition.getX - from.getX, it.player.getPosition.getY - from.getY)
    assertEquals(s"straight across the screen: ($dx, $dy)", dx, -dy)
    // A Jackal's 57ms a step: 17.5 steps a second down the screen, half as many across it
    assertEquals(s"$dx steps across the screen in a second", 8.75, dx.toDouble, 1.0)
  }

  @Test def theOnesThatLumberAreSlowAndHitHardTheOnesThatRunAreQuickAndHitLightly(): Unit = {
    val (yetiWent, yetiBlow) = paceAndBlow("Yeti")
    val (jackalWent, jackalBlow) = paceAndBlow("Jackal")
    // A player walks 19 to 20 cells in a second
    assertEquals("a Yeti's 125ms a step", 8.0, yetiWent, 1.0)
    assertEquals("a Jackal's 57ms a step", 17.5, jackalWent, 1.0)
    assertTrue(s"a Yeti's blow is most of a life ($yetiBlow), a Jackal's a nip ($jackalBlow)", yetiBlow >= 40 && jackalBlow <= 15)
  }

  @Test def aMobChasesNoFurtherThanItsChaseThenWalksHomeAndMends(): Unit = Sim() { clock =>
    val m = zone(clock, "Jackal")
    val jackal = mobs(m).head
    val p = tough(m.join(CharacterId.Spaceman, jackal.homeX + 8, jackal.homeY))
    m.advance(300)
    assertSame(p, jackal.target)
    jackal.player.setHealth(20)
    var furthest = 0.0
    var gaveUpAt = -1.0
    m.clockwork.afterEach = { _ =>
      furthest = Math.max(furthest, cells(jackal.player, Cx, Cy))
      if (gaveUpAt < 0 && jackal.target == null) gaveUpAt = cells(p, Cx, Cy)
    }
    // Walked away from at a player's pace, straight out of the camp
    var x = p.getPosition.getX
    while (x < Cx + Mob.ChaseCells + 30) { x += 1; at(p, x, jackal.homeY); m.advance(50) }
    assertTrue(s"it followed them well past where it sets upon anyone: $furthest cells from its camp's middle",
      furthest > Mob.LeashCells + 10)
    assertTrue(s"no further than it chases and a step: $furthest", furthest <= Mob.ChaseCells + 2)
    assertEquals("and gave them up as they left its chase", Mob.ChaseCells + 1.0, gaveUpAt, 3.0)
    assertNull(jackal.target)
    m.advance(20000)
    assertTrue("home again", Math.abs(jackal.player.getPosition.getX - jackal.homeX) <= Mob.StrollCells &&
      Math.abs(jackal.player.getPosition.getY - jackal.homeY) <= Mob.StrollCells)
    assertEquals("and whole", jackal.player.getMaxHealth, jackal.player.getHealth)
  }

  @Test def someoneOutsideTheLeashIsNotGoneAfterEvenByAMobTheyHurt(): Unit = Sim() { clock =>
    val m = zone(clock, "Jackal")
    val jackal = mobs(m).head
    // Within its sight, a step past its leash of the camp's middle
    m.join(CharacterId.Spaceman, Cx + Mob.LeashCells + 1, Cy)
    m.advance(300)
    provoke(jackal)
    m.advance(2000)
    assertNull(jackal.target)
    assertTrue("it stays about its home", cells(jackal.player, jackal.homeX, jackal.homeY) <= Mob.StrollCells * 1.5)
  }

  @Test def noMobsBlowLandsOnAnother(): Unit = Sim() { clock =>
    val m = zone(clock, "Yeti", count = 2)
    val Seq(a, b) = mobs(m)
    val p = m.join(CharacterId.Spaceman, FarX, FarY)
    assertTrue(m.instance.isTeammate(a.player.getId, b.player.getId))
    assertFalse(m.instance.isTeammate(a.player.getId, p.getId))
    assertFalse(m.instance.isTeammate(p.getId, b.player.getId))
    at(a.player, 60, 60)
    at(b.player, 62, 60)
    val blow = a.kind.primaryProjectileType
    m.tickUntilGone(m.launch(a.player, blow, 1f, 0f))
    assertEquals("a mob's blow passes another by", b.player.getMaxHealth, b.player.getHealth)
    // The very blow, from a player standing there, lands
    at(p, 60, 60)
    at(a.player, 100, 100)
    m.tickUntilGone(m.launch(p, blow, 1f, 0f))
    assertEquals(b.player.getMaxHealth - ProjectileDef.get(blow).damage, b.player.getHealth)
  }

  @Test def aKilledMobScoresNothingAndIsBackAtItsHomeInItsTime(): Unit = Sim() { clock =>
    val m = zone(clock, "Jackal")
    val jackal = mobs(m).head
    val p = tough(m.join(CharacterId.Spaceman, jackal.homeX + 3, jackal.homeY))
    m.advance(100)
    jackal.player.setHealth(1)
    m.clearSent()
    // (Wherever it has got to by now, a shot straight at it)
    val jp = jackal.player.getPosition
    val d = Math.max(1.0, cells(p, jackal.player))
    m.launch(p, ProjectileType.NORMAL, ((jp.getX - p.getPosition.getX) / d).toFloat, ((jp.getY - p.getPosition.getY) / d).toFloat)
    m.advance(600)
    assertTrue("killed", jackal.player.isDead)
    val diedAt = m.at
    assertEquals("no kill for it", 0, m.instance.killTracker.getKills(p.getId))
    assertEquals("and nobody's death", 0, m.instance.killTracker.getDeaths(jackal.player.getId))
    val kills = m.sent(p).collect { case e: GameEventPacket if e.getEventType == GameEvent.KILL => e }
    assertEquals("its death is told, once", 1, kills.size)
    assertEquals(jackal.player.getId, kills.head.getTargetId)
    assertEquals("naming what it was", CharacterId.Jackal.id + 1, kills.head.getRank.toInt)
    assertEquals("with its killer's tally as it stood", 0, kills.head.getKills.toInt)
    // Not back as a player is, three seconds on; back in its own time, at home and whole
    m.advance(Mob.RespawnMs - 1500)
    assertTrue(s"still dead ${m.at - diedAt}ms on", jackal.player.isDead)
    m.clearSent()
    m.advance(2000)
    assertFalse("back", jackal.player.isDead)
    assertEquals(jackal.player.getMaxHealth, jackal.player.getHealth)
    assertTrue("about its home", cells(jackal.player, jackal.homeX, jackal.homeY) <= 3)
    assertTrue("and said to be", m.sent(p).exists { case e: GameEventPacket => e.getEventType == GameEvent.RESPAWN && e.getPlayerId == jackal.player.getId; case _ => false })
  }

  @Test def aMobsDeadAreCountedBackWhileItsCampSleeps(): Unit = Sim() { clock =>
    val m = zone(clock, "Jackal")
    val jackal = mobs(m).head
    val p = tough(m.join(CharacterId.Spaceman, jackal.homeX + 3, jackal.homeY))
    m.advance(200)
    jackal.player.damage(100000)
    // Gone before the camp has looked round again, and away for longer than a mob stays dead
    at(p, FarX, FarY)
    m.advance(Mob.RespawnMs + 1000)
    assertEquals(0, m.instance.campsAwake)
    assertTrue("nothing is done about a sleeping camp", jackal.player.isDead)
    at(p, Cx + 50, Cy)
    m.advance(250)
    assertFalse("back as the camp wakes", jackal.player.isDead)
    assertEquals((jackal.homeX, jackal.homeY), where(jackal.player))
  }

  @Test def aCampGoingToSleepHasItsMobsHomeAndWhole(): Unit = Sim() { clock =>
    val m = zone(clock, "Yeti")
    val yeti = mobs(m).head
    val p = tough(m.join(CharacterId.Spaceman, yeti.homeX + 6, yeti.homeY + 12))
    m.advance(200)
    provoke(yeti)
    m.advance(1500)
    yeti.player.setHealth(40)
    assertNotEquals("out after them", (yeti.homeX, yeti.homeY), where(yeti.player))
    at(p, FarX, FarY)
    m.advance(150)
    assertEquals(0, m.instance.campsAwake)
    assertEquals((yeti.homeX, yeti.homeY), where(yeti.player))
    assertEquals(yeti.player.getMaxHealth, yeti.player.getHealth)
    assertNull(yeti.target)
  }

  @Test def aMobsKillIsADeathLikeAnyOther(): Unit = Sim() { clock =>
    val m = zone(clock, "Yeti")
    val yeti = mobs(m).head
    val p = m.join(CharacterId.Spaceman, yeti.homeX + 2, yeti.homeY)
    p.setHealth(30)
    m.clearSent()
    m.advance(2500)
    assertTrue("one blow of a Yeti's", p.isDead || m.instance.killTracker.getDeaths(p.getId) == 1)
    assertEquals("a death on their tally", 1, m.instance.killTracker.getDeaths(p.getId))
    val kill = m.sent(p).collectFirst { case e: GameEventPacket if e.getEventType == GameEvent.KILL => e }.get
    assertEquals("the mob's kill", yeti.player.getId, kill.getPlayerId)
    assertEquals(p.getId, kill.getTargetId)
    // They come back as anyone does, where the world puts them (here, its one spawn point)
    m.advance(4000)
    assertFalse(p.isDead)
    assertEquals((FarX, FarY), where(p))
    // And with nobody left, the mob goes home
    m.advance(300)
    assertNull(yeti.target)
  }

  @Test def anArrivalStillSafeIsLeftAlone(): Unit = Sim() { clock =>
    val m = zone(clock, "Jackal")
    val jackal = mobs(m).head
    val p = tough(m.join(CharacterId.Spaceman, jackal.homeX + 4, jackal.homeY))
    p.setSafeUntil(com.gridgame.common.GameClock.now() + Crossing.SafeMs)
    val blows = blowsOn(m, p)
    m.advance(Crossing.SafeMs - 200)
    assertNull("nothing comes at whoever nothing can strike", jackal.target)
    assertTrue(blows.isEmpty)
    at(p, jackal.player.getPosition.getX + 4, jackal.player.getPosition.getY)
    m.advance(400)
    assertSame("until it is over", p, jackal.target)
  }

  @Test def aHeldMobNeitherWalksNorStrikes(): Unit = Sim() { clock =>
    val m = zone(clock, "Jackal")
    val jackal = mobs(m).head
    val p = tough(m.join(CharacterId.Spaceman, jackal.homeX + 6, jackal.homeY))
    m.advance(150)
    val stood = where(jackal.player)
    jackal.player.setRootedUntil(com.gridgame.common.GameClock.now() + 2000)
    m.advance(1900)
    assertEquals("rooted, it stays where it stands", stood, where(jackal.player))
    m.advance(1500)
    assertTrue("then it comes on", cells(jackal.player, p) <= 2.0)
    val blows = blowsOn(m, p)
    jackal.player.setStunnedUntil(com.gridgame.common.GameClock.now() + 3000)
    m.advance(2900)
    assertTrue("stunned, it strikes nobody", blows.isEmpty)
    m.advance(2000)
    assertTrue("and then does", blows.nonEmpty)
  }

  @Test def aMobWalksRoundWhatIsInItsWay(): Unit = Sim() { clock =>
    // A wall across the way, nine cells long, between where the mob lives and where its prey stands
    val wall = for (y <- Cy - 12 to Cy + 12) yield (Cx + 8, y)
    val m = zone(clock, "Jackal", walls = wall)
    val jackal = mobs(m).head
    val p = tough(m.join(CharacterId.Spaceman, Cx + 11, jackal.homeY))
    val blows = blowsOn(m, p, _ => {
      val (x, y) = where(jackal.player)
      assertTrue(s"never in the wall: ($x,$y)", m.world.isWalkable(x, y))
    })
    m.advance(300)
    provoke(jackal)
    m.advance(8000)
    assertTrue(s"round the end of it, and on them: ${cells(jackal.player, p)} cells off", cells(jackal.player, p) <= 2.0)
    assertTrue("with a blow or two", blows.nonEmpty)
  }

  @Test def noMobStepsOntoAGatesPad(): Unit = Sim() { clock =>
    // A pad a few cells from the camp, someone standing in the middle of it
    val gate = Gate("east", "wildwood", "west", Cx + 10, Cy - 6, 6, 13, Cx + 4, Cy)
    val m = zone(clock, "Jackal", gates = Seq(gate))
    val jackal = mobs(m).head
    val p = tough(m.join(CharacterId.Spaceman, Cx + 13, Cy))
    m.clockwork.afterEach = { _ =>
      val (x, y) = where(jackal.player)
      assertNull(s"never on the pad: ($x,$y)", m.world.gateAt(x, y))
    }
    m.advance(300)
    provoke(jackal)
    m.advance(6000)
    assertSame(p, jackal.target)
    assertTrue("as near as the pad lets it", cells(jackal.player, p) <= 4.5)
  }

  @Test def whoeverIsInSightIsToldOfAMobAsOfAPlayer(): Unit = Sim() { clock =>
    val m = zone(clock, "Jackal", count = 4, byRange = true)
    val near = m.arrive(CharacterId.Spaceman, new Position(Cx + 40, Cy))
    val far = m.arrive(CharacterId.Spaceman, new Position(FarX, FarY))
    m.advance(90)
    val ids = mobs(m).map(_.player.getId).toSet
    val told = m.sent(near)
    val joins = told.collect { case j: PlayerJoinPacket if ids(j.getPlayerId) => j }
    assertEquals("each of the camp, by who it is", ids, joins.map(_.getPlayerId).toSet)
    joins.foreach { j =>
      assertEquals(CharacterId.Jackal.id, j.getCharacterId)
      assertEquals("Jackal", j.getPlayerName)
    }
    assertTrue("and how it is", told.exists { case u: PlayerUpdatePacket => ids(u.getPlayerId) && u.getHealth == 60; case _ => false })
    m.advance(20000)
    assertTrue("their strolling told as steps are", m.sent(near).exists(_.isInstanceOf[PlayerStepPacket]))
    val farHeard = m.sent(far)
    assertTrue("out of sight, nothing of them", !farHeard.exists { case j: PlayerJoinPacket => ids(j.getPlayerId); case _ => false } &&
      !farHeard.exists(_.isInstanceOf[PlayerStepPacket]))
  }
}
