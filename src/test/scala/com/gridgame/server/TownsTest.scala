package com.gridgame.server

import com.gridgame.common.model._
import com.gridgame.common.protocol._
import com.gridgame.server.game.Townsperson
import org.junit.Assert._
import org.junit.Test

import scala.collection.mutable

/**
 * The people of a world's towns and the peace they keep (design/mmo.md, *Townsfolk*; server/game
 * `Towns`), each rule on a clock of the test's own: a town settled as its world begins, the same every
 * time, asleep while nobody is near and strolling when someone is; whoever does damage to another
 * player in a town wanted, and nobody else; every one of its people after the wanted, round whatever
 * is in the way, until they are dead, out of reach or forgiven; no blow of theirs on anyone else and
 * nobody else's on them; one killed scoring nothing and back at its home in its time. Players stand
 * where the test puts them (`at`).
 */
class TownsTest {
  private val Size = 260
  private val Cx = 130
  private val Cy = 130
  private val Radius = 60
  private val Town = Region("Testville", "sky", Cx, Cy, Radius, hub = true)
  // Further from the town than anyone is told of its people from
  private val FarX = 5
  private val FarY = 5
  // Out of the town's reach (its bounds and the leash), but near enough for it to be awake
  private val AwayX = Cx + Radius + Townsfolk.LeashCells + 20
  private val AwayY = Cy

  private def world(walls: Seq[(Int, Int)] = Nil, gates: Seq[Gate] = Nil): WorldData = {
    val tiles = Array.fill[Tile](Size, Size)(Tile.Grass)
    walls.foreach { case (x, y) => tiles(y)(x) = Tile.Wall }
    val spawns = Seq(new Position(Cx, Cy + 40), new Position(Cx + 40, Cy), new Position(Cx - 40, Cy))
    new WorldData("towns", Size, Size, tiles, spawns, "sky", Seq(Town), gates)
  }

  private def zone(clock: com.gridgame.common.GameClock.Manual, walls: Seq[(Int, Int)] = Nil, gates: Seq[Gate] = Nil): SimMatch = {
    val m = new SimMatch(clock, world(walls, gates), persistent = true)
    // A stroll and its pauses the same at every run
    m.instance.townRandom = new java.util.Random(7)
    m
  }

  private def folk(m: SimMatch): Seq[Townsperson] = m.instance.townStates.flatMap(_.folk).toSeq
  private def at(p: Player, x: Int, y: Int): Unit = p.setPosition(new Position(x, y))
  private def where(p: Player): (Int, Int) = (p.getPosition.getX, p.getPosition.getY)
  private def cells(a: Player, x: Int, y: Int): Double = Math.hypot(a.getPosition.getX - x, a.getPosition.getY - y)
  private def cells(a: Player, b: Player): Double = cells(a, b.getPosition.getX, b.getPosition.getY)
  /** Someone who can take any number of blows. */
  private def tough(p: Player): Player = { p.setMaxHealth(100000); p.setHealth(100000); p }
  private def wanted(m: SimMatch, p: Player): Boolean = m.instance.isWanted(p.getId)
  private def flagged(u: PlayerUpdatePacket): Boolean = (u.getEffectFlags2 & Townsfolk.WantedFlag) != 0

  /** A cell near (x, y) none of the town's people stands on, nor any cell beside it. */
  private def clearCellNear(m: SimMatch, x: Int, y: Int): (Int, Int) = {
    val taken = folk(m).filter(!_.player.isDead).map(t => where(t.player)).toSet
    (0 to 30).iterator.flatMap(d => Seq((x + d, y), (x, y + d), (x - d, y), (x, y - d))).find { case (cx, cy) =>
      (-1 to 1).forall(dx => (-1 to 1).forall(dy => !taken((cx + dx, cy + dy))))
    }.getOrElse((x, y))
  }

  /** A shot of `from`'s at `to`, three cells off on a line nobody else stands on, flown until it is
    * gone. Whether it took any health off them. */
  private def shoot(m: SimMatch, from: Player, to: Player): Boolean = {
    val tp = to.getPosition
    // Nobody else on the line between (they move nowhere while the clock stands): a shot strikes the
    // first it reaches, and one of the town's people is struck by a shot of the wanted's
    import scala.jdk.CollectionConverters._
    val taken = m.instance.registry.getAll.asScala.filter(p => !p.isDead && (p ne from) && (p ne to)).map(where).toSet
    val (fx, fy) = (-3 to 3).iterator.flatMap(dy => Seq((tp.getX - 3, tp.getY + dy), (tp.getX + 3, tp.getY + dy)))
      .find { case (x, y) => (0 to 3).forall(k => !taken((x + (tp.getX - x) * k / 3, y + (tp.getY - y) * k / 3))) }
      .getOrElse((tp.getX - 3, tp.getY))
    at(from, fx, fy)
    val before = to.getHealth
    val dx = (tp.getX - fx).toFloat
    val dy = (tp.getY - fy).toFloat
    val d = Math.sqrt(dx * dx + dy * dy).toFloat
    val shot = m.launch(from, ProjectileType.NORMAL, dx / d, dy / d)
    m.tickUntilGone(shot, 40)
    to.getHealth < before || to.isDead
  }

  /** Every blow `p` takes from here on, by the projectile tick, which is where a blow lands. */
  private def blowsOn(m: SimMatch, p: Player): mutable.Buffer[Long] = {
    val blows = mutable.Buffer[Long]()
    var health = p.getHealth
    m.clockwork.afterEach = { what =>
      if (what == "projectiles" && p.getHealth < health) blows += m.at
      health = p.getHealth
    }
    blows
  }

  @Test def aTownIsSettledAsItsWorldBegins(): Unit = Sim() { clock =>
    val m = zone(clock)
    assertTrue(m.instance.hasTowns)
    val people = folk(m)
    assertTrue(s"a town of people: ${people.size}", people.size >= 12 && people.size <= Townsfolk.ToATown)
    val looks = Townsfolk.looksIn(Town.name).map(_.id).toSet
    people.foreach { t =>
      val p = t.player
      assertTrue("told by its id", Townsfolk.is(p.getId) && Mob.is(p.getId))
      assertSame("in the match as a player is", p, m.instance.registry.get(p.getId))
      assertTrue(s"wearing one of its town's looks: ${p.getCharacterId}", looks(p.getCharacterId))
      assertEquals("tougher than its look", CharacterDef.get(p.getCharacterId).maxHealth * Townsfolk.HealthTimes, p.getMaxHealth)
      assertEquals(p.getMaxHealth, p.getHealth)
      assertEquals("at its home", (t.homeX, t.homeY), where(p))
      assertTrue("in the town", Town.contains(t.homeX, t.homeY))
      assertNull("no connection", p.getTcpChannel)
    }
    assertEquals("an id each", people.size, people.map(_.player.getId).distinct.size)
    assertEquals("more than one kind of person", true, people.map(_.kind.id).distinct.size > 3)
    val homes = people.map(t => (t.homeX, t.homeY))
    val closest = (for (a <- homes; b <- homes if a != b) yield Math.hypot(a._1 - b._1, a._2 - b._2)).min
    assertTrue(s"spread over the town: the closest two $closest apart", closest >= 6)
    // The same people on the same cells whenever the zone is opened
    val again = zone(clock)
    assertEquals(homes, folk(again).map(t => (t.homeX, t.homeY)))
    assertEquals(people.map(_.kind.id), folk(again).map(_.kind.id))
    // Nobody counts them as players, and they are run on the world's mobs' clock
    assertEquals(0, m.instance.playerCount)
    m.join(CharacterId.Spaceman, Cx, Cy + 40)
    assertEquals(1, m.instance.playerCount)
    assertTrue(m.instance.clocked.exists(_.name == "mobs"))
  }

  @Test def aMatchOnAMapWithATownHasNoTownsfolk(): Unit = Sim() { clock =>
    // The people of a town are a world's: a lobby's match on such a map has none, and no clock for them
    val m = new SimMatch(clock, world())
    assertFalse(m.instance.hasTowns)
    assertEquals(0, m.instance.registry.size)
    assertFalse(m.instance.clocked.exists(_.name == "mobs"))
  }

  @Test def aTownAsleepIsOutOfWhatTheTicksWalkButForWhoeverArrivesInIt(): Unit = Sim() { clock =>
    // (ClientRegistry.sleeps, as a camp's mobs: MobsTest. And someone arriving in a town asleep has its people
    // among those the ticks walk at once, to be told of them with the town: Towns.stirTownsNear)
    val m = zone(clock)
    val reg = m.instance.registry
    assertTrue(folk(m).nonEmpty)
    assertTrue("asleep from the first", folk(m).forall(f => reg.isAsleep(f.player.getId)))
    assertEquals(0, reg.awakeCount)
    val p = m.arrive(CharacterId.Spaceman, new Position(Cx + 4, Cy + 4))
    assertTrue("walked by the ticks as someone arrives among them", folk(m).forall(f => !reg.isAsleep(f.player.getId)))
    m.advance(200)
    assertTrue(m.instance.townStates.forall(_.awake))
    // Away: asleep, and out of it again
    p.setPosition(new Position(AwayX + Townsfolk.WakePastEdgeCells, Cy))
    m.advance(200)
    assertTrue(m.instance.townStates.forall(!_.awake))
    assertTrue(folk(m).forall(f => reg.isAsleep(f.player.getId)))
    import scala.jdk.CollectionConverters._
    assertEquals(Seq(p), reg.getAwake.asScala.toSeq)
  }

  @Test def aTownSleepsWhileNobodyIsNear(): Unit = Sim() { clock =>
    val m = zone(clock)
    val far = m.join(CharacterId.Spaceman, FarX, FarY)
    assertTrue("further than anyone is told of them from", cells(far, Cx, Cy) > Radius + Townsfolk.WakePastEdgeCells)
    m.clearSent()
    m.advance(20000)
    assertFalse(m.instance.townStates.head.awake)
    folk(m).foreach(t => assertEquals("at home", (t.homeX, t.homeY), where(t.player)))
    val heard = m.sent(far)
    assertTrue("nothing said of a sleeping town", heard.collect { case u: PlayerUpdatePacket if Townsfolk.is(u.getPlayerId) => u }.isEmpty)
    // Near enough to be told of one of them at the end of its leash, and it wakes
    at(far, Cx + Radius + Townsfolk.WakePastEdgeCells, Cy)
    m.advance(200)
    assertTrue(m.instance.townStates.head.awake)
    at(far, FarX, FarY)
    m.advance(200)
    assertFalse(m.instance.townStates.head.awake)
  }

  @Test def awakeTheyStrollAboutTheirHomesInTheTown(): Unit = Sim() { clock =>
    val m = zone(clock)
    m.join(CharacterId.Spaceman, AwayX, AwayY)
    val moved = mutable.Set[Townsperson]()
    m.clockwork.afterEach = { what =>
      if (what == "mobs") folk(m).foreach { t =>
        val now = where(t.player)
        assertTrue(s"in the town: $now", Town.contains(now._1, now._2))
        assertTrue(s"no further than a stroll from home: $now from ${(t.homeX, t.homeY)}",
          Math.abs(now._1 - t.homeX) <= Townsfolk.StrollCells && Math.abs(now._2 - t.homeY) <= Townsfolk.StrollCells)
        assertNull("after nobody", t.target)
        if (now != ((t.homeX, t.homeY))) moved += t
      }
    }
    m.advance(40000)
    assertTrue(s"most of them walked about: ${moved.size} of ${folk(m).size}", moved.size >= folk(m).size * 3 / 4)
    // At a walk a client draws as one
    folk(m).foreach(t => assertEquals(Townsfolk.StrollStepMs, Math.max(Townsfolk.StrollStepMs, m.instance.folkStepMs(t))))
  }

  @Test def strikingAnotherPlayerInTownBreaksItsPeace(): Unit = Sim() { clock =>
    val m = zone(clock)
    val (ax, ay) = clearCellNear(m, Cx + 10, Cy + 10)
    val a = m.join(CharacterId.Spaceman, ax, ay)
    val b = m.join(CharacterId.Spaceman, ax + 3, ay)
    m.clearSent()
    assertTrue(shoot(m, a, b))
    assertTrue("the striker is wanted", wanted(m, a))
    assertFalse("the one struck isn't", wanted(m, b))
    assertTrue(m.instance.wantedMsLeft(a.getId) > Townsfolk.WantedMs - 100)
    // Told: the striker by TCP, which a datagram lost would leave them not knowing, and everyone in sight
    assertTrue("the striker hears it", m.updatesAbout(m.tcpSent(a), a).exists(flagged))
    assertTrue("the one struck sees it", m.updatesAbout(m.sent(b), a).exists(flagged))
    // Striking the wanted breaks nothing: the one struck first may strike back, and anyone may join in
    val c = m.join(CharacterId.Spaceman, ax, ay + 6)
    assertTrue(shoot(m, b, a))
    assertTrue(shoot(m, c, a))
    assertFalse(wanted(m, b))
    assertFalse(wanted(m, c))
    assertTrue(wanted(m, a))
  }

  @Test def eitherOfThemInTownIsEnough(): Unit = Sim() { clock =>
    val m = zone(clock)
    // Both out of the town: nothing of its business
    val a = m.join(CharacterId.Spaceman, Cx + Radius + 10, Cy)
    val b = m.join(CharacterId.Spaceman, Cx + Radius + 13, Cy)
    assertTrue(shoot(m, a, b))
    assertFalse(wanted(m, a))
    // From outside it at someone in it (a shot of someone nobody wants flies through the town's people)
    at(a, FarX, FarY)
    at(b, Cx + Radius - 3, Cy)
    val c = m.join(CharacterId.Spaceman, Cx + Radius + 3, Cy)
    assertTrue(Town.contains(b.getPosition.getX, Cy) && !Town.contains(c.getPosition.getX, Cy))
    val before = b.getHealth
    val shot = m.launch(c, ProjectileType.NORMAL, -1f, 0f)
    m.tickUntilGone(shot, 40)
    assertTrue(b.getHealth < before)
    assertTrue("struck from outside the town, at someone in it", wanted(m, c))
    // From inside it at someone outside
    val d = m.join(CharacterId.Spaceman, Cx, Cy)
    val e = m.join(CharacterId.Spaceman, Cx + Radius + 20, Cy - 30)
    at(d, Cx + 50, Cy - 30)
    at(e, Cx + 54, Cy - 30)
    assertTrue(Town.contains(Cx + 50, Cy - 30) && !Town.contains(Cx + 54, Cy - 30))
    val hit = m.launch(d, ProjectileType.NORMAL, 1f, 0f)
    m.tickUntilGone(hit, 40)
    assertTrue(e.getHealth < e.getMaxHealth)
    assertTrue("struck from inside the town, at someone out of it", wanted(m, d))
  }

  @Test def aMobsBlowsAndBlowsOnMobsAreNoTownsBusiness(): Unit = Sim() { clock =>
    val m = zone(clock)
    val a = m.join(CharacterId.Spaceman, Cx + 10, Cy + 12)
    val b = m.join(CharacterId.Spaceman, Cx + 13, Cy + 12)
    // A mob strayed into the town, as a player of the match is
    val rat = m.join(CharacterId.GiantRat, Cx + 11, Cy + 15, id = Mob.id(9000), connected = false)
    assertTrue(Town.contains(Cx + 11, Cy + 15))
    // A blow said to have landed by a mob, on a mob, on oneself, by nobody, or of no damage, makes nobody wanted
    m.instance.registry.struck(rat.getId, a, 30)
    assertFalse("a mob's blow", wanted(m, rat))
    m.instance.registry.struck(a.getId, rat, 30)
    assertFalse("a blow on a mob", wanted(m, a))
    m.instance.registry.struck(a.getId, a, 30)
    m.instance.registry.struck(null, a, 30)
    m.instance.registry.struck(a.getId, b, 0)
    assertFalse(wanted(m, a))
    // Nor one of a town's own blows, on whoever it is
    val one = folk(m).head.player.getId
    m.instance.registry.struck(one, b, 10)
    assertFalse("a townsperson's blow on someone nobody wants", m.instance.isWanted(one))
    m.instance.registry.struck(a.getId, b, 10)
    assertTrue(wanted(m, a))
    m.instance.registry.struck(one, a, 10)
    assertFalse(m.instance.isWanted(one))
  }

  @Test def theTownsPeopleKillWhoeverBrokeItsPeace(): Unit = Sim() { clock =>
    val m = zone(clock)
    val (ax, ay) = clearCellNear(m, Cx, Cy)
    val a = m.join(CharacterId.Spaceman, ax, ay)
    val b = m.join(CharacterId.Spaceman, ax + 3, ay)
    assertTrue(shoot(m, a, b))
    assertTrue(wanted(m, a))
    // b keeps out of it, but stands by: nothing of theirs lands on b
    at(b, a.getPosition.getX + 2, a.getPosition.getY + 1)
    val onB = blowsOn(m, b)
    var diedAt = -1L
    val start = m.at
    while (diedAt < 0 && m.at - start < 30000) {
      m.advance(100)
      if (a.isDead && diedAt < 0) diedAt = m.at
    }
    assertTrue("killed", diedAt >= 0)
    assertTrue(s"within a few seconds: ${diedAt - start}ms", diedAt - start < 10000)
    assertTrue(s"nothing landed on the bystander: $onB", onB.isEmpty)
    // A death like any other, under one of the town's people, and they want them no longer
    assertEquals(1, m.instance.killTracker.getDeaths(a.getId))
    assertFalse("paid for it", wanted(m, a))
    m.advance(200)
    assertTrue("nobody after anyone", folk(m).forall(_.target == null))
    // Back in its next life with nobody after them
    m.advance(5000)
    assertFalse(a.isDead)
    assertFalse(wanted(m, a))
    assertFalse("told so", m.updatesAbout(m.tcpSent(a), a).lastOption.exists(flagged))
  }

  @Test def oneRushingStraightAcrossTheScreenGoesAtItsRushOnTheScreen(): Unit = Sim() { clock =>
    // A step straight across the screen goes twice as far on it as one down it, and takes two intervals, as
    // a player's does (Movement.intervalsFor): every step at one, the town's people rushing at someone across
    // the screen ran at more than twice a player's pace there, and read as bots outrunning anyone
    val m = zone(clock)
    val (ax, ay) = clearCellNear(m, Cx, Cy)
    val a = tough(m.join(CharacterId.Spaceman, ax, ay))
    val b = m.join(CharacterId.Spaceman, ax + 3, ay)
    assertTrue(shoot(m, a, b))
    at(b, AwayX, AwayY)
    // One of them, and the wanted straight across the screen from it, up and to the right (far enough off that
    // half a second of its rush doesn't bring it to where it stands off from them)
    val t = folk(m).filter(!_.player.isDead).minBy(t => cells(t.player, a))
    val tp = t.player.getPosition
    at(a, tp.getX + 28, tp.getY - 28)
    m.advance(150)
    assertSame("after them", a, t.target)
    val from = t.player.getPosition
    m.advance(500)
    val (dx, dy) = (t.player.getPosition.getX - from.getX, t.player.getPosition.getY - from.getY)
    assertEquals(s"straight across the screen: ($dx, $dy)", dx, -dy)
    val rush = m.instance.folkStepMs(t)
    assertEquals(s"$dx steps across the screen in half a second, rushing a step every ${rush}ms", 500.0 / (2 * rush), dx.toDouble, 1.5)
  }

  @Test def theyAllComeRoundWhateverIsInTheWay(): Unit = Sim() { clock =>
    // A wall across the town, the wanted behind it: everyone from the far side goes round its ends
    val wall = (Cy - 40 to Cy + 40).flatMap(y => Seq((Cx + 8, y), (Cx + 9, y)))
    val m = zone(clock, wall)
    val a = tough(m.join(CharacterId.Spaceman, Cx + 20, Cy))
    val b = m.join(CharacterId.Spaceman, Cx + 23, Cy)
    assertTrue(shoot(m, a, b))
    at(a, Cx + 20, Cy)
    at(b, AwayX, AwayY)
    val farSide = folk(m).filter(_.homeX < Cx + 8)
    assertTrue(s"some live beyond the wall: ${farSide.size}", farSide.size >= 5)
    val onA = blowsOn(m, a)
    m.advance(15000)
    // Shot after shot keeps them wanted: put right back where they were, and still struck
    folk(m).filter(!_.player.isDead).foreach { t =>
      assertTrue(s"${t.kind.displayName} from (${t.homeX},${t.homeY}) came round: ${where(t.player)}, ${cells(t.player, a)} off",
        cells(t.player, a) <= 14)
    }
    assertTrue(s"and struck them: ${onA.size} blows", onA.size >= 20)
    assertTrue("still wanted: nothing has killed them", wanted(m, a))
  }

  @Test def theyStrikeNobodyThroughAWall(): Unit = Sim() { clock =>
    // The wanted behind a wall, within reach of some of them: rooted where they are, they wait for a clear shot
    val wall = (Cy - 40 to Cy + 40).flatMap(y => Seq((Cx + 8, y), (Cx + 9, y)))
    val m = zone(clock, wall)
    val a = tough(m.join(CharacterId.Spaceman, Cx + 20, Cy))
    val b = m.join(CharacterId.Spaceman, Cx + 23, Cy)
    assertTrue(shoot(m, a, b))
    at(a, Cx + 11, Cy)
    at(b, AwayX, AwayY)
    folk(m).foreach(t => t.player.setRootedUntil(clock.millis() + 60000))
    // Two who strike from afar, stood beyond the wall within their reach of them
    val behind = folk(m).filter(t => !t.blow.passesThroughWalls && t.reach >= 12).take(2)
    assertEquals(2, behind.size)
    at(behind(0).player, Cx + 2, Cy)
    at(behind(1).player, Cx + 2, Cy + 4)
    behind.foreach(t => assertTrue(s"${t.kind.displayName} in reach: ${cells(t.player, a)} of ${t.reach}", cells(t.player, a) <= t.reach))
    val fired = mutable.Set[String]()
    m.clockwork.afterEach = { what =>
      if (what == "mobs") m.instance.projectileManager.forEachProjectile { p =>
        behind.find(_.player.getId == p.ownerId).foreach(t => fired += t.kind.displayName)
      }
    }
    m.advance(3000)
    assertTrue(s"nobody fired into the wall: $fired", fired.isEmpty)
  }

  @Test def theirBlowsLandOnNobodyElseAndNobodyElsesOnThem(): Unit = Sim() { clock =>
    val m = zone(clock)
    val t = folk(m).head
    val one = t.player.getId
    val (x, y) = clearCellNear(m, Cx + 5, Cy + 5)
    val a = m.join(CharacterId.Spaceman, x, y)
    val b = m.join(CharacterId.Spaceman, x + 3, y)
    val gi = m.instance
    assertTrue("on everyone's side", gi.isTeammate(one, a.getId) && gi.isTeammate(a.getId, one))
    assertTrue("and each other's", gi.isTeammate(one, folk(m)(1).player.getId))
    assertTrue("and a mob's", gi.isTeammate(one, Mob.id(3)))
    // Nobody can start a fight with one: a shot flies through
    assertFalse(shoot(m, a, t.player))
    assertFalse("and breaks no peace", wanted(m, a))
    assertEquals(t.player.getMaxHealth, t.player.getHealth)
    // Whoever is wanted is theirs, and theirs alone
    assertTrue(shoot(m, a, b))
    assertFalse(gi.isTeammate(one, a.getId))
    assertFalse(gi.isTeammate(a.getId, one))
    assertTrue(gi.isTeammate(one, b.getId))
    // ...and may fight back, which keeps them wanted
    tough(a)
    m.advance(1000)
    val left = m.instance.wantedMsLeft(a.getId)
    assertTrue(left < Townsfolk.WantedMs - 900)
    assertTrue(shoot(m, a, t.player))
    assertTrue(s"wanted for longer: $left, then ${m.instance.wantedMsLeft(a.getId)}", m.instance.wantedMsLeft(a.getId) >= left)
  }

  @Test def outOfTheTownsReachTheyGiveUpAndGoHome(): Unit = Sim() { clock =>
    val m = zone(clock)
    val (ax, ay) = clearCellNear(m, Cx + 20, Cy)
    val a = tough(m.join(CharacterId.Spaceman, ax, ay))
    val b = m.join(CharacterId.Spaceman, ax + 3, ay)
    assertTrue(shoot(m, a, b))
    at(a, ax, ay)
    at(b, AwayX, AwayY + 20)
    m.advance(1500)
    assertTrue("after them", folk(m).exists(_.target eq a))
    // Out past the town's bounds and its leash: nobody goes after them there
    at(a, AwayX, AwayY)
    m.advance(500)
    assertTrue("given up", folk(m).forall(_.target == null))
    assertTrue("still wanted", wanted(m, a))
    m.advance(40000)
    folk(m).filter(!_.player.isDead).foreach { t =>
      val now = where(t.player)
      assertTrue(s"back about its home: $now from ${(t.homeX, t.homeY)}",
        Math.abs(now._1 - t.homeX) <= Townsfolk.StrollCells + 2 && Math.abs(now._2 - t.homeY) <= Townsfolk.StrollCells + 2)
    }
  }

  @Test def wantedForItsTimeThenForgiven(): Unit = Sim() { clock =>
    val m = zone(clock)
    val (ax, ay) = clearCellNear(m, Cx - 20, Cy + 20)
    val a = m.join(CharacterId.Spaceman, ax, ay)
    val b = m.join(CharacterId.Spaceman, ax + 3, ay)
    assertTrue(shoot(m, a, b))
    val from = m.at
    // Out of reach, where nobody comes for them, and the town still awake
    at(a, AwayX, AwayY)
    m.advance(Townsfolk.WantedMs - 100)
    assertTrue(wanted(m, a))
    // A blow struck again keeps them wanted for its time from then
    at(b, AwayX + 3, AwayY + 6)
    at(a, AwayX, AwayY + 6)
    m.instance.registry.struck(a.getId, b, 5)
    assertFalse("out of every town, nothing", m.at - from >= Townsfolk.WantedMs + 1000)
    at(b, Cx, Cy)
    m.instance.registry.struck(a.getId, b, 5)
    val renewed = m.at
    m.tcpSent(a)
    m.advance(renewed + Townsfolk.WantedMs - 100 - m.at)
    assertTrue(wanted(m, a))
    // To the millisecond, on the clock alone (no look round to forgive them meanwhile)
    clock.advance(99)
    assertTrue("wanted its last millisecond", wanted(m, a))
    clock.advance(1)
    assertFalse("and no longer", wanted(m, a))
    m.advance(200)
    assertFalse("forgiven", wanted(m, a))
    val told = m.updatesAbout(m.tcpSent(a), a)
    assertTrue("and told so", told.nonEmpty && !flagged(told.last))
  }

  @Test def aBiteOfABurnInTownIsABlowOfWhoeverPutItThere(): Unit = Sim() { clock =>
    val m = zone(clock)
    val a = m.join(CharacterId.Spaceman, AwayX, AwayY)
    val b = m.join(CharacterId.Spaceman, Cx, Cy + 30)
    b.applyBurn(40, 2000, 500, a.getId)
    m.advance(600)
    assertTrue(b.getHealth < b.getMaxHealth)
    assertTrue(wanted(m, a))
  }

  @Test def oneKilledScoresNothingAndIsBackAtItsHomeInItsTime(): Unit = Sim() { clock =>
    val m = zone(clock)
    val (ax, ay) = clearCellNear(m, Cx + 10, Cy - 10)
    val a = tough(m.join(CharacterId.Spaceman, ax, ay))
    val b = m.join(CharacterId.Spaceman, ax + 3, ay)
    assertTrue(shoot(m, a, b))
    val t = folk(m).minBy(f => cells(f.player, a))
    t.player.setHealth(1)
    assertTrue(shoot(m, a, t.player))
    assertTrue("killed", t.player.isDead)
    assertEquals("nothing scored", 0, m.instance.killTracker.getKills(a.getId))
    // Out of reach, the town awake, and the time it takes
    at(a, AwayX, AwayY)
    at(b, AwayX, AwayY + 5)
    var backAt = -1L
    var backOn: (Int, Int) = null
    val killedAt = m.at
    m.clockwork.afterEach = { what =>
      if (what == "mobs" && backAt < 0 && !t.player.isDead) { backAt = m.at; backOn = where(t.player) }
    }
    m.advance(Townsfolk.RespawnMs + 500)
    assertTrue("back", backAt >= 0)
    assertTrue(s"in its time: ${backAt - killedAt}ms", backAt - killedAt >= Townsfolk.RespawnMs && backAt - killedAt <= Townsfolk.RespawnMs + 200)
    assertEquals("at its home", (t.homeX, t.homeY), backOn)
    assertEquals("whole", t.player.getMaxHealth, t.player.getHealth)
  }

  /** A building's inside (design/mmo.md, *Buildings*): a room of floor in a ring of wall, its one region
    * the building's, named as the inside of the Citadel's tavern is, as big as a tavern is (42 by 30 of floor). */
  private def tavern(clock: com.gridgame.common.GameClock.Manual): (SimMatch, Region) = {
    val (w, h) = (44, 32)
    val tiles = Array.tabulate[Tile](h, w)((y, x) => if (x == 0 || y == 0 || x == w - 1 || y == h - 1) Tile.Wall else Tile.Grass)
    val room = Region(com.gridgame.common.WorldRegistry.mmoZoneTitle("citadel_tavern"), "indoors", w / 2, h / 2, 26)
    val spawns = Seq(new Position(4, 4), new Position(w - 5, 4), new Position(4, h - 5))
    val m = new SimMatch(clock, new WorldData("tavern", w, h, tiles, spawns, "indoors", Seq(room)), persistent = true)
    m.instance.townRandom = new java.util.Random(7)
    (m, room)
  }

  @Test def aBuildingsInsideHasItsKindsPeopleAndTheyKeepItsPeace(): Unit = Sim() { clock =>
    val (m, room) = tavern(clock)
    val people = folk(m)
    // Its kind's few, on its floor, as many as a tavern has: a town's 24 would want eight times the room
    assertEquals(Townsfolk.InABuilding("tavern"), people.size)
    val looks = Townsfolk.buildings("tavern").map(_.id.toInt).toSet
    people.foreach { t =>
      assertTrue(s"a tavern's look: ${t.player.getCharacterId}", looks(t.player.getCharacterId))
      assertTrue("on the floor", m.instance.world.isWalkable(t.homeX, t.homeY) && room.contains(t.homeX, t.homeY))
    }
    assertEquals("more than one kind of person", true, people.map(_.kind.id).distinct.size > 3)
    assertEquals("the same people on the same cells every time",
      people.map(t => (t.homeX, t.homeY)), folk(tavern(clock)._1).map(t => (t.homeX, t.homeY)))
    // A fight inside is a fight in town: its striker is wanted, and killed, and nothing lands on whoever stands by
    val (ax, ay) = clearCellNear(m, 10, 10)
    val a = m.join(CharacterId.Spaceman, ax, ay)
    val b = m.join(CharacterId.Spaceman, ax + 3, ay)
    assertTrue(shoot(m, a, b))
    assertTrue(wanted(m, a))
    assertFalse(wanted(m, b))
    at(b, a.getPosition.getX + 2, a.getPosition.getY + 1)
    val onB = blowsOn(m, b)
    val start = m.at
    while (!a.isDead && m.at - start < 30000) m.advance(100)
    assertTrue(s"killed, and soon: ${m.at - start}ms", a.isDead && m.at - start < 10000)
    assertTrue(s"nothing landed on the bystander: $onB", onB.isEmpty)
    assertFalse(wanted(m, a))
  }

  @Test def aDoorInTownIsCrossedAsAGateIsButNotByWhoeverIsInAFight(): Unit = Sim() { clock =>
    // design/mmo.md, *Buildings*: a tavern's door in the middle of the town, a step three wide and two
    // deep, leading into its inside, and what the zone's server hears as someone goes through it
    val door = Gate("tavern", "citadel_tavern", "door", Cx + 20, Cy + 20, 3, 2, Cx + 21, Cy + 26, door = true)
    val m = zone(clock, gates = Seq(door))
    val went = mutable.Buffer[(Player, Gate)]()
    m.instance.zone = new com.gridgame.server.game.ZoneRules {
      def shut(zone: String): Byte = 0
      def crossed(player: Player, g: Gate, carried: com.gridgame.server.game.Carried): Unit = went += player -> g
      def moved(player: Player, carried: com.gridgame.server.game.Carried): Unit = ()
      def killedFromAfar(killerId: java.util.UUID, victimId: java.util.UUID, victimCharacter: Byte): Unit = ()
    }
    clock.advance(5000)
    // Someone who has struck another in town is wanted, and in a fight: the step is a wall to them, and
    // the town's people have them still (nobody gets out of a brawl by walking into the tavern)
    val (bx, by) = clearCellNear(m, door.padX + 1, door.padY + 6)
    val b = m.join(CharacterId.Spaceman, bx, by)
    val a = tough(m.join(CharacterId.Spaceman, bx + 3, by))
    assertTrue(shoot(m, a, b))
    assertTrue(wanted(m, a))
    at(a, door.padX + 1, door.padY + 2)
    m.clearSent()
    m.move(a, door.padX + 1, door.padY + 1, gapMs = 100)
    assertTrue("not through the door", went.isEmpty)
    assertEquals(door.padX + 1, a.getPosition.getX)
    assertEquals("put back off the step", door.padY + 2, a.getPosition.getY)
    assertTrue("told why", m.tcpSent(a).exists {
      case e: GameEventPacket => e.getEventType == GameEvent.CROSSING && e.getRank == CrossingWord.IN_A_FIGHT
      case _ => false
    })
    // Someone at peace steps onto it and goes in: told they are crossing into the tavern, by its number
    val (cx, cy) = clearCellNear(m, door.padX - 8, door.padY + 3)
    val c = m.join(CharacterId.Spaceman, cx, cy)
    at(c, door.padX + 2, door.padY + 2)
    m.clearSent()
    m.move(c, door.padX + 2, door.padY + 1, gapMs = 100)
    assertEquals("through the door, once", Seq(c -> door), went.toSeq)
    assertNull("out of the town", m.instance.registry.get(c.getId))
    val cut = m.tcpSent(c).collect { case e: GameEventPacket if e.getEventType == GameEvent.CROSSING => e }
    assertEquals(Seq(CrossingWord.GOING), cut.map(_.getRank))
    assertEquals(com.gridgame.common.WorldRegistry.mmoZoneIndex("citadel_tavern"), cut.head.getTeamId.toInt)
  }

  @Test def leavingTheWorldForgetsIt(): Unit = Sim() { clock =>
    val m = zone(clock)
    val (ax, ay) = clearCellNear(m, Cx + 10, Cy + 10)
    val a = m.join(CharacterId.Spaceman, ax, ay)
    val b = m.join(CharacterId.Spaceman, ax + 3, ay)
    assertTrue(shoot(m, a, b))
    assertTrue(wanted(m, a))
    m.instance.handler.removePlayer(a.getId)
    assertFalse(wanted(m, a))
    assertEquals(0L, m.instance.wantedMsLeft(a.getId))
  }
}
