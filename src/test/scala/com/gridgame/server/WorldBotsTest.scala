package com.gridgame.server

import com.gridgame.common.{Constants, GameClock}
import com.gridgame.common.model._
import com.gridgame.common.protocol._
import com.gridgame.server.bots.{WorldBotNames, WorldBots}
import org.junit.Assert._
import org.junit.Test

import scala.collection.mutable

/**
 * The MMO's own bots (design/mmo.md, *Bots*; server/bots `WorldBots`), each rule on a clock of the
 * test's own, on a zone of the test's: open grass, a town with Captain Aldric before its middle and his
 * rats' camp outside it, Sir Edric out in the wilds with his Ogres' camp east of him, and a gate on the
 * east edge. The world's bots run on its mobs' clock, which the clockwork plays with the rest; a case
 * stands the bots it wants (`addBot`, `sendOn`) with the zone keeping no numbers of its own
 * (`populates`), but for the cases about the numbers. WorldBotsZonesTest plays the real zones.
 */
class WorldBotsTest {
  private val Size = 320
  private val TownX = 60
  private val TownY = 160
  private val Town = Region("Testville", "sky", TownX, TownY, 30, hub = true)
  private val AldricX = TownX
  private val AldricY = TownY + 12
  private val RatsX = 120
  private val RatsY = 80
  private val EdricX = 150
  private val EdricY = 160
  private val OgresX = 230
  private val OgresY = 160
  private val East = Gate("east", "wildwood", "west", Size - 1, 150, 1, 5, Size - 6, 152)
  // Out in the wilds, out of every camp's reach and the town's
  private val WildX = 180
  private val WildY = 260
  // Nessa, a traveller waiting to be taken home (design/mmo.md, *Escorts*), out in the wilds: only for a
  // case that asks for her
  private val NessaX = WildX
  private val NessaY = WildY - 40
  private val Nessa = QuestDef.all.find(q => q.isEscort && q.giver.key == "nessa").get

  private def world(trees: Seq[(Int, Int)] = Nil, rats: Int = 5, ogres: Int = 3, moreRats: Seq[(Int, Int)] = Nil,
                    wonders: Seq[Region] = Nil, traveller: Boolean = false, moreGates: Seq[Gate] = Nil): WorldData = {
    val tiles = Array.fill[Tile](Size, Size)(Tile.Grass)
    trees.foreach { case (x, y) => tiles(y)(x) = Tile.Wall }
    val spawns = Seq(new Position(TownX, TownY - 10), new Position(TownX + 10, TownY), new Position(TownX - 10, TownY))
    new WorldData("bots", Size, Size, tiles, spawns, "sky", Seq(Town), Seq(East) ++ moreGates, null,
      Seq(Camp(RatsX, RatsY, 6, "GiantRat", rats, "orchard"), Camp(OgresX, OgresY, 6, "Ogre", ogres, "heath")) ++
        moreRats.map { case (x, y) => Camp(x, y, 6, "GiantRat", 3, "orchard") },
      Seq(Npc("aldric", AldricX, AldricY), Npc("edric", EdricX, EdricY, "heath")) ++
        (if (traveller) Seq(Npc("nessa", NessaX, NessaY)) else Nil), wonders = wonders)
  }

  /** `p` picks Nessa up, standing beside where she waits, as a client asks to: who walks with them now. */
  private def pickUp(m: SimMatch, p: Player): Player = {
    p.setPosition(new Position(NessaX + 2, NessaY))
    m.instance.handler.processPacket(
      PacketSerializer.deserialize(new QuestPacket(1, p.getId, QuestAction.ACCEPT, Nessa.id).serialize()), null, null)
    val e = m.instance.escortOf(p.getId)
    assertNotNull("Nessa walks with them", e)
    e
  }

  /** Every press of `bot`'s that looses something, as it sets off from beside it, noted on the clockwork as
    * it goes: when, and what it loosed (a fan's are one press, all of one type on one millisecond; a fan, a
    * strike and a primary on one millisecond, three). */
  private def pressesOf(m: SimMatch, bot: Player): mutable.Buffer[(Long, Byte)] = {
    val seen = mutable.Set[Int]()
    val out = mutable.Buffer[(Long, Byte)]()
    val before = m.clockwork.afterEach
    m.clockwork.afterEach = { what =>
      before(what)
      m.instance.projectileManager.forEachProjectile { p =>
        if (p.ownerId == bot.getId && seen.add(p.id) &&
            Math.hypot(p.getX - bot.getPosition.getX, p.getY - bot.getPosition.getY) <= 1.5 && !out.contains((m.at, p.projectileType)))
          out += ((m.at, p.projectileType))
      }
    }
    out
  }

  /** Trees here and there, one cell in `oneIn`: none in the camps, the town or by Sir Edric. */
  private def trees(oneIn: Int, seed: Long = 3): Seq[(Int, Int)] = {
    val r = new java.util.Random(seed)
    for {
      y <- 0 until Size; x <- 0 until Size
      if r.nextInt(oneIn) == 0 && Math.hypot(x - OgresX, y - OgresY) > 7 && Math.hypot(x - RatsX, y - RatsY) > 7 &&
        Math.hypot(x - TownX, y - TownY) > Town.radius + 2 && Math.hypot(x - EdricX, y - EdricY) > 3 && x < Size - 8
    } yield (x, y)
  }

  /** The zone, begun, its bots run on its mobs' clock: none but the case's own unless `populates`. */
  private def zone(clock: GameClock.Manual, w: WorldData = world(), populates: Boolean = false,
                   byRange: Boolean = false): (SimMatch, WorldBots) = {
    val m = new SimMatch(clock, w, persistent = true, byRange = byRange)
    m.instance.mobRandom = new java.util.Random(7)
    m.instance.townRandom = new java.util.Random(7)
    val bots = new WorldBots(m.instance)
    // (Its tables of ways made as they are asked for: the zone is played on a clock of the test's own)
    bots.waysOn = WorldBots.WaysAtOnce
    // (Another seed for their choices: --test_env=GRIDGAME_BOTS_SEED=<seed>, every case played as it falls out)
    bots.random = new java.util.Random(Option(System.getenv("GRIDGAME_BOTS_SEED")).map(_.toLong).getOrElse(5L))
    bots.populates = populates
    m.instance.botController = bots
    m.advance(10)
    (m, bots)
  }

  private def cells(a: Player, x: Int, y: Int): Double = Math.hypot(a.getPosition.getX - x, a.getPosition.getY - y)
  private def cells(a: Player, b: Player): Double = cells(a, b.getPosition.getX, b.getPosition.getY)
  private def tough(p: Player): Player = { p.setMaxHealth(100000); p.setHealth(100000); p }

  /** Play on in steps of `stepMs` for `ms` at the most, until `done` says so: whether it did. */
  private def playUntil(m: SimMatch, ms: Long, stepMs: Long = 100)(done: => Boolean): Boolean = {
    var played = 0L
    while (played < ms) {
      m.advance(stepMs)
      played += stepMs
      if (done) return true
    }
    false
  }

  /** A shot of `from`'s at `to` from three cells off, flown until it is gone. */
  private def strike(m: SimMatch, from: Player, to: Player): Unit = {
    val tp = to.getPosition
    from.setPosition(new Position(tp.getX - 3, tp.getY))
    val shot = m.launch(from, ProjectileType.NORMAL, 1f, 0f)
    m.tickUntilGone(shot, 40)
  }

  @Test def aZoneHasItsBotsAboutItAsItsWorldBegins(): Unit = Sim() { clock =>
    val (m, bots) = zone(clock, populates = true)
    val gi = m.instance
    val them = bots.bots
    assertEquals("as many as a zone has with nobody else in it", WorldBots.Most, them.size)
    them.foreach { p =>
      assertTrue("told by its id", WorldBot.is(p.getId) && TeamAssignment.isBot(p.getId) && !Mob.is(p.getId))
      assertSame("in the match as a player is", p, gi.registry.get(p.getId))
      assertTrue(s"a character a player could pick: ${p.getCharacterId}", CharacterDef.isValid(p.getCharacterId))
      assertEquals("as tough as a player of it", CharacterDef.get(p.getCharacterId).maxHealth, p.getMaxHealth)
      assertTrue(s"a name an account could have: ${p.getName}", AuthRules.isValidUsername(p.getName))
      assertNull("no connection", p.getTcpChannel)
      val at = p.getPosition
      assertTrue(s"on ground anyone can stand on: $at", gi.world.isWalkable(at.getX, at.getY) && gi.world.gateAt(at.getX, at.getY) == null)
      assertTrue(s"out of every camp's reach: $at", gi.world.camps.forall(c => Math.hypot(at.getX - c.x, at.getY - c.y) > Mob.LeashCells))
    }
    assertEquals("a name each", them.size, them.map(_.getName.toLowerCase).distinct.size)
    assertTrue("about the zone, not in one spot", them.map(p => (p.getPosition.getX / 40, p.getPosition.getY / 40)).distinct.size >= 3)
    assertEquals("nobody counts them as players", 0, gi.playerCount)
    m.join(CharacterId.Spaceman, TownX, TownY)
    assertEquals(1, gi.playerCount)
    assertTrue("and they are run on the world's mobs' clock", gi.clocked.exists(_.name == "mobs"))
  }

  @Test def aTableOfTheZonesWaysIsNeverMadeOnTheMobsClock(): Unit = Sim() { clock =>
    // A table is one walk over all the zone's ground: a quarter of a second in a zone four times as wide, on a
    // clock that is due every 10ms and runs everything in the zone that walks. It is asked of whoever makes
    // them (`waysOn`: a thread of the process's own on a server), and the zone goes on without until it is made
    val m = new SimMatch(clock, world(), persistent = true)
    m.instance.mobRandom = new java.util.Random(7)
    m.instance.townRandom = new java.util.Random(7)
    val bots = new WorldBots(m.instance)
    // Whoever makes them here: this test, when it says so, on a thread that is not the one the clocks are played on
    val asked = new java.util.concurrent.ConcurrentLinkedQueue[Runnable]()
    bots.waysOn = (r: Runnable) => asked.add(r)
    def make(): Unit = {
      val maker = new Thread(() => { var r = asked.poll(); while (r != null) { r.run(); r = asked.poll() } }, "a test's maker of ways")
      maker.start()
      maker.join()
    }
    bots.random = new java.util.Random(5L)
    bots.populates = true
    m.instance.botController = bots
    val watcher = tough(m.join(CharacterId.Spaceman, RatsX + 45, RatsY))
    val stderr = ServerTestKit.captureStderr { m.advance(3000) }
    assertEquals("nothing went wrong meanwhile", "", stderr)
    assertEquals("the town's table asked for, once", (1, 1), (bots.waysAskedFor, asked.size))
    assertEquals("and not made by the clock itself", 0, bots.waysMade)
    assertEquals("no bot about the zone before its ways are known", 0, bots.worldBotCount)
    assertTrue("its mobs went on all the while: the camp someone stands by is awake", m.instance.campsAwake >= 1)
    // Made: its bots are about it from the next tick
    make()
    assertEquals("still none until the clock next looks", 0, bots.worldBotCount)
    m.advance(10)
    assertEquals(1, bots.waysMade)
    assertEquals(WorldBots.Most - 1, bots.worldBotCount)
    // A gate's, asked for as the first bot goes out by it: the bot goes on its way by the tables there are
    // (the town's, or its own short search) and is out through the gate with its own never made
    val bot = bots.bots.minBy(b => cells(b, Size - 4, 152))
    bot.setMaxHealth(100000); bot.setHealth(100000)
    bot.setPosition(new Position(Size - 40, 152))
    bots.sendAway(bot.getId)
    assertEquals("the gate's table asked for", (2, 1), (bots.waysAskedFor, asked.size))
    assertEquals(1, bots.waysMade)
    val left = bots.departed
    assertTrue(s"out by the gate all the same: ${bots.describe(bot.getId)}", playUntil(m, 60000)(bots.departed > left && m.instance.registry.get(bot.getId) == null))
    assertEquals("its table still not made, and nobody waited for it", 1, bots.waysMade)
    make()
    assertEquals(2, bots.waysMade)
    assertEquals("asked for once", 2, bots.waysAskedFor)
  }

  @Test def aWorldWithNoCampsHasNone(): Unit = Sim() { clock =>
    val tiles = Array.fill[Tile](120, 120)(Tile.Grass)
    val inside = new WorldData("room", 120, 120, tiles, Seq(new Position(60, 60)), "sky", Seq(Region("Room", "sky", 60, 60, 40, hub = true)))
    val (m, bots) = zone(clock, inside, populates = true)
    m.advance(60000)
    assertEquals(0, bots.bots.size)
    assertFalse("and none is on until a server's main turns them on", WorldBots.enabled)
  }

  @Test def aBotWalksAtAPlayersPace(): Unit = Sim() { clock =>
    val (m, bots) = zone(clock)
    // A Spaceman walks at a player's own pace: twenty cells a second; a lobby's bot of him, at half that
    val bot = bots.addBot(TownX + 20, TownY, CharacterId.Spaceman)
    bots.sendOn(bot.getId, "edric", hunting = false)
    m.advance(200)
    val from = bot.getPosition.getX
    m.advance(1000)
    val went = bot.getPosition.getX - from
    val pace = 1000.0 / Movement.stepIntervalMs(CharacterDef.get(bot.getCharacterId).moveSpeed, false, 0, false, false, false, 1f)
    assertTrue(s"a player's pace: $went cells in a second, a player's $pace", went >= pace * 0.85)
  }

  @Test def aBotWalksAcrossTheScreenAtAPlayersPaceOnIt(): Unit = Sim() { clock =>
    // A step across the screen (the world's anti-diagonal) goes twice as far on it as a step down it, so
    // a player takes it at twice the interval (Movement.intervalsFor: A or D alone), and everyone walks at
    // one pace on the screen; the world's bots took every step at the interval, and ran across the screen
    // at twice anyone's pace. Sir Edric is straight across the screen from here, up and to the right
    val (m, bots) = zone(clock)
    val bot = bots.addBot(EdricX - 60, EdricY + 60, CharacterId.Spaceman)
    bots.sendOn(bot.getId, "edric", hunting = false)
    m.advance(200)
    val (fromX, fromY) = (bot.getPosition.getX, bot.getPosition.getY)
    m.advance(2000)
    val (dx, dy) = (bot.getPosition.getX - fromX, bot.getPosition.getY - fromY)
    assertEquals(s"straight across the screen: ($dx, $dy)", dx, -dy)
    val pace = 1000.0 / Movement.stepIntervalMs(CharacterDef.get(bot.getCharacterId).moveSpeed, false, 0, false, false, false, 1f)
    // Half the cells a second of a walk down the screen: the same distance on it
    assertTrue(s"half a player's pace in cells: $dx cells in two seconds, a player's ${pace * 2} down the screen",
      dx >= pace * 0.85 && dx <= pace * 1.1)
  }

  @Test def aBotTakesAQuestFromItsGiverHuntsItsLandAndHandsItIn(): Unit = Sim() { clock =>
    val (m, bots) = zone(clock)
    val gi = m.instance
    val bot = tough(bots.addBot(TownX - 10, TownY - 10, CharacterId.Ranger))
    bots.sendOn(bot.getId, "aldric", hunting = false)
    assertEquals("Rats in the Orchards", bots.questOf(bot.getId).title)
    // To him first, to take it, standing by him a moment as a player talking to him does
    var stoodBy = 0
    assertTrue("by its giver", playUntil(m, 20000) {
      if (cells(bot, AldricX, AldricY) <= Quest.TalkCells) stoodBy += 1
      stoodBy >= 10
    })
    assertTrue("off to hunt", playUntil(m, 10000)(bots.doingOf(bot.getId) == WorldBots.Hunting))
    // Out to its land, its rats fought
    val rats = gi.mobCamps.find(_.kind.id == CharacterId.GiantRat).get.mobs.map(_.player)
    assertTrue("at their camp", playUntil(m, 30000)(cells(bot, RatsX, RatsY) < 20))
    assertTrue("rats killed", playUntil(m, 60000)(rats.count(_.isDead) >= 3))
    // Their gold walked over, and back to its giver, paid
    assertTrue(s"the rats' gold picked up: ${gi.goldOf(bot.getId)}", playUntil(m, 30000)(gi.goldOf(bot.getId) > 0))
    val before = gi.goldOf(bot.getId)
    assertTrue("handed in", playUntil(m, 90000)(bots.handedIn == 1))
    assertTrue(s"by its giver: ${cells(bot, AldricX, AldricY)}", cells(bot, AldricX, AldricY) <= Quest.TalkCells + 1)
    assertTrue(s"paid as a player handing it in is: ${gi.goldOf(bot.getId)} from $before", gi.goldOf(bot.getId) > before)
    // and on to the next
    assertTrue(playUntil(m, 60000)(bots.doingOf(bot.getId) != WorldBots.HandingIn))
  }

  @Test def aBotLeavesAPlayerBeUntilTheyStrikeIt(): Unit = Sim() { clock =>
    val (m, bots) = zone(clock)
    val bot = bots.addBot(WildX, WildY, CharacterId.Ranger)
    val alice = tough(m.join(CharacterId.Spaceman, WildX + 6, WildY))
    m.advance(20000)
    assertEquals("left be", alice.getMaxHealth, alice.getHealth)
    assertNull(bots.fighting(bot.getId))
    // Struck, it fights back
    strike(m, alice, bot)
    assertTrue("struck", bot.getHealth < bot.getMaxHealth)
    assertTrue("turned on her", playUntil(m, 2000)(bots.fighting(bot.getId) eq alice))
    assertTrue("striking her", playUntil(m, 10000)(alice.getHealth < alice.getMaxHealth))
  }

  @Test def aBotThatSetsUponWhoeverItSeesSetsUponThemOutInTheWilds(): Unit = Sim() { clock =>
    val (m, bots) = zone(clock)
    val bot = bots.addBot(WildX, WildY, CharacterId.Ranger, aggressive = true)
    // Further off than it sees: left be
    val alice = tough(m.join(CharacterId.Spaceman, WildX + WorldBots.SeeCells + 8, WildY))
    m.advance(10000)
    assertEquals(alice.getMaxHealth, alice.getHealth)
    assertNull(bots.fighting(bot.getId))
    // Within sight: set upon once it has noticed her and made up its mind, as a player glancing over the
    // screen does; it was the look she came into its sight
    alice.setPosition(new Position(WildX + WorldBots.SeeCells - 4, WildY))
    assertFalse("not at once", playUntil(m, WorldBots.ReactLeastMs - 10, 10)(bots.fighting(bot.getId) != null))
    assertTrue("set upon", playUntil(m, WorldBots.ReactMostMs + WorldBots.NoticeMoreMs + 200, 10)(bots.fighting(bot.getId) eq alice))
    assertTrue("struck", playUntil(m, 10000)(alice.getHealth < alice.getMaxHealth))
  }

  @Test def noBotStartsAFightInATown(): Unit = Sim() { clock =>
    val (m, bots) = zone(clock)
    val gi = m.instance
    // In the town, beside someone: nothing
    val bot = bots.addBot(TownX + 8, TownY + 8, CharacterId.Ranger, aggressive = true)
    val alice = tough(m.join(CharacterId.Spaceman, TownX + 12, TownY + 8))
    m.advance(15000)
    assertEquals(alice.getMaxHealth, alice.getHealth)
    assertNull(bots.fighting(bot.getId))
    // In it, someone in sight outside it: nothing (a blow from the town breaks its peace)
    bot.setPosition(new Position(TownX + Town.radius - 4, TownY))
    alice.setPosition(new Position(TownX + Town.radius + 6, TownY))
    m.advance(10000)
    assertEquals(alice.getMaxHealth, alice.getHealth)
    assertNull(bots.fighting(bot.getId))
    // Outside it, someone in sight inside it: nothing either
    bot.setPosition(new Position(TownX + Town.radius + 6, TownY))
    alice.setPosition(new Position(TownX + Town.radius - 4, TownY))
    m.advance(10000)
    assertEquals(alice.getMaxHealth, alice.getHealth)
    assertNull(bots.fighting(bot.getId))
    assertFalse("and it breaks no peace", gi.isWanted(bot.getId))
    // Someone the town wants already is anyone's (its people go after her too, and their blows are theirs:
    // what is watched from here on is the bot's own shots, every one, not her health at the end, which her
    // mending puts back within a fifth of a second)
    val bob = m.join(CharacterId.Spaceman, TownX + Town.radius - 4, TownY + 3)
    gi.registry.struck(alice.getId, bob, 5)
    assertTrue(gi.isWanted(alice.getId))
    val shots = pressesOf(m, bot)
    assertTrue("set upon", playUntil(m, 2000)(bots.fighting(bot.getId) eq alice))
    // ...but not with Bob, whom nobody wants, in the way of a shot that would fly on through her
    m.advance(5000)
    assertTrue(s"holding its fire: $shots", shots.isEmpty)
    bob.setPosition(new Position(TownX - 10, TownY - 10))
    assertTrue("loosed at her once he is out of the way", playUntil(m, 10000)(shots.nonEmpty))
    assertFalse("breaking nothing", gi.isWanted(bot.getId))
    assertEquals(bob.getMaxHealth, bob.getHealth)
  }

  @Test def aBotStepsOutOfTheTownToStrikeSomeoneOutsideIt(): Unit = Sim() { clock =>
    val (m, bots) = zone(clock)
    val gi = m.instance
    // In the town, fighting someone outside it (one that sets upon whoever it sees, set upon her)
    val bot = bots.addBot(TownX + Town.radius - 3, TownY, CharacterId.Ranger)
    val alice = tough(m.join(CharacterId.Spaceman, TownX + Town.radius + 10, TownY))
    bots.setUpon(bot.getId, alice)
    var wanted = false
    var shotFromTown = false
    m.clockwork.afterEach = _ => {
      if (gi.isWanted(bot.getId)) wanted = true
      // (A shot it loosed in the town lands after it has stepped out, and breaks nothing: so a shot of its
      // in the air while it stands in the town is the rule's breach)
      if (Town.contains(bot.getPosition.getX, bot.getPosition.getY))
        gi.projectileManager.forEachProjectile(p => if (p.ownerId == bot.getId) shotFromTown = true)
    }
    // Nothing struck from inside the town; out of it, and then struck
    assertTrue("struck", playUntil(m, 10000)(alice.getHealth < alice.getMaxHealth))
    assertFalse("from outside the town", wanted || shotFromTown)
    assertFalse(Town.contains(bot.getPosition.getX, bot.getPosition.getY))
  }

  @Test def aBotFromRangeBacksOffEveryMobAfterItNotOnlyTheOneItShoots(): Unit = Sim() { clock =>
    val (m, bots) = zone(clock)
    val ogres = m.instance.mobCamps.find(_.kind.id == CharacterId.Ogre).get.mobs
    val ranger = bots.addBot(OgresX - 30, OgresY, CharacterId.Ranger)
    val (a, b) = (ogres(0), ogres(1))
    // One after it, which it fights...
    a.player.setPosition(new Position(OgresX - 22, OgresY))
    a.target = ranger
    m.advance(300)
    assertTrue(bots.targetOf(ranger.getId) eq a.player)
    // ...and another coming up on its other side: it keeps to the first (whose blow is as near), and keeps out
    // of both
    val at = ranger.getPosition
    a.player.setPosition(new Position(at.getX + 7, at.getY))
    b.player.setPosition(new Position(at.getX - 9, at.getY))
    b.target = ranger
    var hits = 0
    var health = ranger.getHealth
    m.clockwork.afterEach = { what =>
      if (what == "projectiles" && ranger.getHealth < health) hits += 1
      health = ranger.getHealth
    }
    m.advance(6000)
    assertEquals("no blow of either landed", 0, hits)
  }

  @Test def aBotGoesOnForGoldItSetOffForThoughTheWayRoundTakesItFurtherOff(): Unit = Sim() { clock =>
    // Gold behind a wall: the way to it round the wall's end goes further from it than the bot looks for
    // gold, and judged by how near it was each look, it set off for it and gave it up by turns
    val wall = (WildY - 14 to WildY + 14).map(y => (WildX + 5, y))
    val (m, bots) = zone(clock, world(wall))
    val gi = m.instance
    val bot = bots.addBot(WildX, WildY, CharacterId.Ranger)
    bots.sendOn(bot.getId, "aldric", hunting = false)
    gi.layGold(WildX + 10, WildY, 70)
    assertTrue("taken", playUntil(m, WorldBots.GreedGiveUpMs)(gi.goldOf(bot.getId) == 70))
  }

  @Test def aBotNeverGivesUpOnAMobAfterIt(): Unit = Sim() { clock =>
    // A wall from edge to edge between it and the Ogres: none of its shots gets through, and the Ogre
    // after it can't get round
    val wall = (0 until Size).map(y => (OgresX - 12, y))
    val (m, bots) = zone(clock, world(wall))
    val ogre = m.instance.mobCamps.find(_.kind.id == CharacterId.Ogre).get.mobs.minBy(o => o.homeX)
    val ranger = tough(bots.addBot(OgresX - 16, ogre.homeY, CharacterId.Ranger))
    ogre.target = ranger
    var lost = false
    playUntil(m, 15000) {
      if (ogre.target eq ranger) { if (bots.targetOf(ranger.getId) ne ogre.player) lost = true }
      false
    }
    assertFalse("kept after: it comes to the bot, whatever the bot's shots can do", lost)
  }

  @Test def aBotGoingOutWalksOffASlowMobAfterIt(): Unit = Sim() { clock =>
    val (m, bots) = zone(clock)
    val ogres = m.instance.mobCamps.find(_.kind.id == CharacterId.Ogre).get.mobs
    val bot = tough(bots.addBot(OgresX + 6, OgresY, CharacterId.Ranger))
    m.advance(500)
    assertTrue("an Ogre after it", ogres.exists(_.target eq bot))
    bots.sendAway(bot.getId)
    var fought = false
    assertTrue("gone through the gate", playUntil(m, 20000) {
      if (ogres.exists(o => bots.targetOf(bot.getId) eq o.player)) fought = true
      m.instance.registry.get(bot.getId) == null
    })
    assertFalse("never stopping to fight it", fought)
  }

  @Test def aBotOnItsWayToAGiverWalksOnFromASlowMobAfterIt(): Unit = Sim() { clock =>
    // One walked through a Snapping Turtle's lake to take a quest, stopped to fight the Turtle, and was
    // chomped to death by it, again and again: a slow mob is walked on from, as a player passing does
    val (m, bots) = zone(clock)
    val ogres = m.instance.mobCamps.find(_.kind.id == CharacterId.Ogre).get.mobs
    val bot = tough(bots.addBot(OgresX - 8, OgresY, CharacterId.Gladiator))
    m.advance(500)
    assertTrue("an Ogre after it", ogres.exists(_.target eq bot))
    bots.sendOn(bot.getId, "aldric", hunting = false)
    var fought = false
    assertTrue("at its giver", playUntil(m, 30000) {
      if (ogres.exists(o => bots.targetOf(bot.getId) eq o.player)) fought = true
      cells(bot, AldricX, AldricY) <= Quest.TalkCells
    })
    assertFalse("never stopping to fight it", fought)
  }

  @Test def aBotStepsOffTheCellOfWhatItFights(): Unit = Sim() { clock =>
    // An Ogre walked onto its cell: from there it has no way to strike it, and stood striking nowhere
    val (m, bots) = zone(clock)
    val ogre = m.instance.mobCamps.find(_.kind.id == CharacterId.Ogre).get.mobs(0)
    val bot = tough(bots.addBot(ogre.player.getPosition.getX, ogre.player.getPosition.getY, CharacterId.Gladiator))
    bots.sendOn(bot.getId, "edric", hunting = true)
    ogre.target = bot
    assertTrue("off its cell", playUntil(m, 500, 10) {
      val (a, b) = (bot.getPosition, ogre.player.getPosition)
      a.getX != b.getX || a.getY != b.getY
    })
    assertTrue("and striking it", playUntil(m, 10000)(ogre.player.getHealth < ogre.player.getMaxHealth))
  }

  @Test def aBotMendingWalksAwayFromAMobOnItsCell(): Unit = Sim() { clock =>
    // Hurt, it walks off from the middle of what is after it: with an Ogre on its own cell, that middle
    // was where it stood, and it stood there until the Ogre killed it (a camp of one Ogre: with more after
    // it, their middle is somewhere else)
    val (m, bots) = zone(clock, world(ogres = 1))
    val ogre = m.instance.mobCamps.find(_.kind.id == CharacterId.Ogre).get.mobs(0)
    // Mending already (hurt past where it walks off any fight), out of the camp's reach while the camp wakes,
    // so it never fights the Ogre and steps off its cell that way; tough, so no blow of the Ogre's ends it
    val bot = tough(bots.addBot(OgresX - 60, OgresY, CharacterId.Gladiator))
    bots.sendOn(bot.getId, "edric", hunting = true)
    bot.setHealth(bot.getMaxHealth * 3 / 10)
    m.advance(1000)
    assertEquals("mending", WorldBots.Resting, bots.doingOf(bot.getId))
    // The Ogre on its cell, after it
    bot.setPosition(new Position(ogre.player.getPosition.getX, ogre.player.getPosition.getY))
    ogre.target = bot
    m.advance(4000)
    assertTrue(s"walked off: ${cells(bot, ogre.player)} cells from it", cells(bot, ogre.player) > 10)
  }

  @Test def aBotHoldsItsFireForWhoeverItsShotsCouldStrayOnto(): Unit = Sim() { clock =>
    // Its primary strays a little from its aim (BotController.AIM_INACCURACY_RAD), and a fan of its Q's or
    // E's further: someone a few cells off the line, far down it, is in the way of either (a Ranger's Multi
    // Shot is three arrows in a fan of twenty degrees)
    val (m, bots) = zone(clock)
    val bot = bots.addBot(WildX, WildY, CharacterId.Ranger)
    val alice = m.join(CharacterId.Spaceman, WildX + 30, WildY)
    val bob = m.join(CharacterId.Spaceman, WildX + 18, WildY + 3)
    assertTrue("its primary held for him three cells off its line", bots.holdsFire(bot.getId, alice, abilities = false))
    bob.setPosition(new Position(WildX + 18, WildY + 6))
    assertFalse("not six off", bots.holdsFire(bot.getId, alice, abilities = false))
    assertTrue("but its fan held for him there", bots.holdsFire(bot.getId, alice, abilities = true))
    bob.setPosition(new Position(WildX + 18, WildY + 12))
    assertFalse("and not twelve off", bots.holdsFire(bot.getId, alice, abilities = true))
  }

  @Test def aBotSavesItsGoldForAHirelingAndHiresOneOfItsTown(): Unit = Sim() { clock =>
    // The owner (2026-12-07): "bots should aim to spend their gold on hiring a hirling"
    val (m, bots) = zone(clock)
    val gi = m.instance
    assertTrue("its town has people to hire", gi.townStates.exists(_.folk.nonEmpty))
    val bot = bots.addBot(WildX, WildY, CharacterId.Ranger)
    // Short of the price: on with its quests
    gi.botEarns(bot, Hireling.Price - 1, WildX, WildY)
    bots.decide(bot.getId)
    assertNotEquals("short of a hire", WorldBots.Hiring, bots.doingOf(bot.getId))
    // The price of one in its purse: off to its town, by one of its people a moment, and one walks with it
    gi.botEarns(bot, 1, WildX, WildY)
    bots.decide(bot.getId)
    assertEquals(WorldBots.Hiring, bots.doingOf(bot.getId))
    m.advance(200)
    val folk = bots.hiringOf(bot.getId)
    assertNotNull("the nearest of its town's people", folk)
    assertTrue(Townsfolk.is(folk.getId))
    assertTrue(s"hired: ${bots.describe(bot.getId)}", playUntil(m, 90000)(gi.partySize(bot.getId) == 1))
    assertEquals("once", 1, bots.hired)
    assertEquals("the gold spent", 0, gi.goldOf(bot.getId))
    val h = gi.hirelingsOf(bot.getId).head
    assertTrue(Hireling.is(h.getId))
    assertNotEquals("and on with its quests", WorldBots.Hiring, bots.doingOf(bot.getId))
    // Its hireling walks with it
    m.advance(10000)
    assertTrue(s"with it: ${cells(h, bot)} cells off", !h.isDead && cells(h, bot) <= Hireling.CatchUpCells)
    // The price again: another, as a player may have (the owner, 2026-12-07: "bots should be allowed to hire up to
    // the same 6 limit as players")
    gi.botEarns(bot, Hireling.Price, WildX, WildY)
    bots.decide(bot.getId)
    assertEquals("a second", WorldBots.Hiring, bots.doingOf(bot.getId))
    assertTrue(s"hired again: ${bots.describe(bot.getId)}", playUntil(m, 90000)(gi.partySize(bot.getId) == 2))
    assertEquals(2, bots.hired)
    // Six of them, as many as a player may have: the price again, and it takes a quest
    val folk2 = gi.townStates.flatMap(_.folk).head.player
    while (gi.partySize(bot.getId) < Hireling.MostAtOnce) {
      bot.setPosition(new Position(folk2.getPosition.getX + 2, folk2.getPosition.getY))
      gi.botEarns(bot, Hireling.Price, WildX, WildY)
      assertTrue(gi.botHires(bot, folk2.getId))
    }
    gi.botEarns(bot, Hireling.Price, WildX, WildY)
    bots.decide(bot.getId)
    assertNotEquals("six at the most", WorldBots.Hiring, bots.doingOf(bot.getId))
    assertEquals(Hireling.MostAtOnce, gi.partySize(bot.getId))
    // (and whatever it picked up on its walks besides)
    assertTrue(s"its gold kept: ${gi.goldOf(bot.getId)}", gi.goldOf(bot.getId) >= Hireling.Price)
  }

  @Test def aBotWhoseTownIsAfterItOrWithNobodyToHireGoesOnWithItsQuests(): Unit = Sim() { clock =>
    val (m, bots) = zone(clock)
    val gi = m.instance
    val bot = bots.addBot(WildX, WildY, CharacterId.Ranger)
    gi.botEarns(bot, Hireling.Price, WildX, WildY)
    // Wanted by its town: its people won't work for it
    gi.townStates.foreach(_.folk.foreach(t => gi.registry.struck(bot.getId, t.player, 1)))
    assertTrue(gi.isWanted(bot.getId))
    bots.decide(bot.getId)
    assertNotEquals("wanted", WorldBots.Hiring, bots.doingOf(bot.getId))
    m.advance(Townsfolk.WantedMs + 1000)
    assertFalse(gi.isWanted(bot.getId))
    // Its town's people all dead: nobody to hire, given up and on with its quests, not tried again a while
    gi.townStates.foreach(_.folk.foreach(t => t.player.setHealth(0)))
    bots.decide(bot.getId)
    m.advance(500)
    assertNotEquals("nobody to hire", WorldBots.Hiring, bots.doingOf(bot.getId))
    assertEquals(0, gi.partySize(bot.getId))
    assertEquals("its gold kept", Hireling.Price, gi.goldOf(bot.getId))
  }

  @Test def aBotHoldsNoFireForItsOwnHirelingWhomItsBlowsPassThrough(): Unit = Sim() { clock =>
    val (m, bots) = zone(clock)
    val gi = m.instance
    val folk = gi.townStates.flatMap(_.folk).head.player
    val fp = folk.getPosition
    val bot = bots.addBot(fp.getX + 2, fp.getY, CharacterId.Ranger)
    gi.botEarns(bot, Hireling.Price, fp.getX, fp.getY)
    // (A bot's way to a hire is a bot's: a player standing there with the gold asks as their client does)
    val carol = m.join(CharacterId.Monk, fp.getX - 2, fp.getY)
    gi.layGold(fp.getX - 2, fp.getY, Hireling.Price)
    clock.advance(com.gridgame.common.model.Gold.SettleMs)
    m.tick()
    assertEquals("the gold for it", Hireling.Price, gi.goldOf(carol.getId))
    assertFalse("no player's", gi.botHires(carol, folk.getId))
    assertEquals(0, gi.partySize(carol.getId))
    assertTrue("hired, standing by them", gi.botHires(bot, folk.getId))
    val h = gi.hirelingsOf(bot.getId).head
    assertTrue("its blows pass through them", gi.isTeammate(bot.getId, h.getId))
    // Out in the wilds: someone it fights down the line, its hireling on the line between
    bot.setPosition(new Position(WildX, WildY))
    val alice = m.join(CharacterId.Spaceman, WildX + 20, WildY)
    h.setPosition(new Position(WildX + 10, WildY))
    assertFalse("its own hireling in the way: it fires", bots.holdsFire(bot.getId, alice, abilities = false))
    // Anyone else's there, it holds
    val bob = m.join(CharacterId.Monk, WildX + 10, WildY + 1)
    assertTrue("a bystander in the way: it holds", bots.holdsFire(bot.getId, alice, abilities = false))
  }

  @Test def aBotComesUpToACampSomeoneElseIsAtAndLeavesItThem(): Unit = Sim() { clock =>
    // A camp is the first comer's, as players leave it them; but a player sees whether anyone is at a
    // camp only as they come up to it, and so does a bot (it used to know from across the zone, and
    // never came near anyone hunting: a player at a camp met nobody)
    val (m, bots) = zone(clock)
    val gi = m.instance
    val alice = tough(m.join(CharacterId.Spaceman, RatsX, RatsY))
    val rats = gi.mobCamps.find(_.kind.id == CharacterId.GiantRat).get.mobs.map(_.player)
    assertTrue(playUntil(m, 3000)(rats.forall(r => cells(r, alice) < 10)))
    val bot = bots.addBot(RatsX - 50, RatsY + 50, CharacterId.Ranger)
    bots.sendOn(bot.getId, "aldric", hunting = true)
    var nearest = Double.MaxValue
    var struck = false
    def watch(): Unit = {
      nearest = Math.min(nearest, cells(bot, alice))
      if (rats.exists(r => r.isDead || r.getHealth < r.getMaxHealth)) struck = true
    }
    assertTrue("comes up to it, on her screen", playUntil(m, 15000) { watch(); nearest <= WorldBots.CampLookCells + 4 })
    assertTrue("and goes off to something else", playUntil(m, 15000) { watch(); cells(bot, RatsX, RatsY) > WorldBots.BusyCells + 20 })
    assertFalse("leaving her rats hers", struck)
    assertTrue(s"never into the camp: $nearest", nearest > 8)
  }

  @Test def aBotHoldsItsFireWhileSomeoneElseStandsInTheWayOutInTheWilds(): Unit = Sim() { clock =>
    // As in a town: a careful player doesn't shoot through someone who has nothing to do with the fight
    // (out in the wilds, half the bots that died in a busy zone were struck down by another's stray shots)
    val (m, bots) = zone(clock)
    val bot = bots.addBot(WildX, WildY, CharacterId.Ranger)
    val alice = tough(m.join(CharacterId.Spaceman, WildX + 14, WildY))
    val bob = m.join(CharacterId.Spaceman, WildX + 7, WildY)
    bots.setUpon(bot.getId, alice)
    // (It strafes round her as it fights, behind her too: an arrow that pierces flies on through her)
    var struck = false
    playUntil(m, 5000, 10) { if (bob.isDead || bob.getHealth < bob.getMaxHealth) struck = true; false }
    assertFalse("holding its fire", struck)
    bob.setPosition(new Position(WildX - 30, WildY + 30))
    assertTrue("struck once he is out of the way", playUntil(m, 10000, 10) {
      if (bob.isDead || bob.getHealth < bob.getMaxHealth) struck = true
      alice.getHealth < alice.getMaxHealth
    })
    assertFalse("and never him", struck)
  }

  @Test def aBotFightsSomeoneTakingATravellerHomeThoughTheyWalkBesideThem(): Unit = Sim() { clock =>
    // Someone's traveller walks within a step or two of them wherever they go, so held for as anyone in the
    // way, a bot that set upon them (or that they struck) never loosed a thing at them: it followed them
    // about until they killed it (the owner's session, 2026-11-29: a Serpent at their heels for seventeen
    // seconds and again after it came back, a Rogue, a Cryomancer standing still, none of them with a shot).
    // Out in the wilds the fight is with their player, and anyone but them may strike a traveller down
    val (m, bots) = zone(clock, world(traveller = true))
    val alice = tough(m.join(CharacterId.Spaceman, NessaX, NessaY))
    val nessa = pickUp(m, alice)
    m.advance(1000)
    assertTrue(s"she is at alice's side: ${cells(alice, nessa)} cells", cells(alice, nessa) <= Escort.FollowCells + 1.5)
    val bot = bots.addBot(alice.getPosition.getX - 12, alice.getPosition.getY + 4, CharacterId.Ranger)
    val presses = pressesOf(m, bot)
    bots.setUpon(bot.getId, alice)
    assertTrue("it strikes at alice", playUntil(m, 6000, 10)(presses.nonEmpty))
    // Lined up with them: no bystander out in the wilds, but in a town (striking her there would make it
    // wanted, Towns.blowLanded, as anyone else would) she is
    bot.setPosition(new Position(WildX, WildY))
    alice.setPosition(new Position(WildX + 14, WildY))
    nessa.setPosition(new Position(WildX + 7, WildY))
    assertFalse("in the wilds, never held for her", bots.holdsFire(bot.getId, alice, abilities = true))
    bot.setPosition(new Position(TownX - 10, TownY))
    alice.setPosition(new Position(TownX + 4, TownY))
    nessa.setPosition(new Position(TownX - 3, TownY))
    assertTrue("in a town, held for her", bots.holdsFire(bot.getId, alice, abilities = false))
    // And anyone else's traveller is someone in the way, wherever (no fight with their player)
    val bob = m.join(CharacterId.Spaceman, WildX + 30, WildY)
    bot.setPosition(new Position(WildX, WildY))
    nessa.setPosition(new Position(WildX + 7, WildY))
    assertTrue("held for someone else's", bots.holdsFire(bot.getId, bob, abilities = false))
  }

  @Test def aBotLetsBeACampsMobItHoldsItsFireAtForSomeoneBesideIt(): Unit = Sim() { clock =>
    // Its fire held for whoever stands beside the mob it fights is no shot at it: a while (NoShotMs) and it
    // lets the mob be, as it does one across water. Counted as a shot, it stood at its camp holding its fire
    // for as long as they fought there, as the owner met bots doing where a traveller and their player came
    // to fight (2026-11-29). The camp's one rat, so it has no other of the camp to turn to
    val (m, bots) = zone(clock, world(rats = 1))
    val rat = m.instance.mobCamps.find(_.kind.id == CharacterId.GiantRat).get.mobs(0)
    val bot = tough(bots.addBot(RatsX - 30, RatsY, CharacterId.Ranger))
    bots.sendOn(bot.getId, "aldric", hunting = true)
    assertTrue("it comes up to the camp and turns on the rat", playUntil(m, 15000)(bots.targetOf(bot.getId) eq rat.player))
    // Bob beside it, the rat after him, and the bot's fire held for him
    val r = rat.player.getPosition
    val bob = tough(m.join(CharacterId.Spaceman, r.getX + 1, r.getY))
    rat.target = bob
    rat.player.setHealth(rat.player.getMaxHealth)
    m.advance(100)
    assertTrue("held for him", bots.holdsFire(bot.getId, rat.player, abilities = false))
    var struck = false
    assertTrue("it lets the rat be", playUntil(m, WorldBots.NoShotMs + 3000, 10) {
      if (rat.player.getHealth < rat.player.getMaxHealth - 5) struck = true
      bots.targetOf(bot.getId) ne rat.player
    })
    assertFalse("never shooting past him", struck)
    assertFalse("and leaves him the camp", playUntil(m, 5000)(bots.targetOf(bot.getId) eq rat.player))
  }

  @Test def aBotMovesOnFromACampWhoseMobsAreOffAfterSomeoneElse(): Unit = Sim() { clock =>
    val (m, bots) = zone(clock)
    // Someone who led the rats off: further from their camp than the bot looks from its middle, within
    // what they chase
    val rats = m.instance.mobCamps.find(_.kind.id == CharacterId.GiantRat).get.mobs
    val decoy = tough(m.join(CharacterId.Spaceman, RatsX, RatsY))
    assertTrue(playUntil(m, 3000)(rats.forall(_.target eq decoy)))
    decoy.setPosition(new Position(RatsX + 45, RatsY))
    m.advance(3000)
    val bot = bots.addBot(RatsX - 30, RatsY, CharacterId.Ranger)
    bots.sendOn(bot.getId, "aldric", hunting = true)
    assertTrue("at the camp's middle", playUntil(m, 10000)(cells(bot, RatsX, RatsY) <= 3))
    assertTrue("and on with something else soon", playUntil(m, WorldBots.CampIdleMs + 2000)(cells(bot, RatsX, RatsY) > 6))
  }

  @Test def aBotTheTownWantsWalksOutOfItsReachAnyWayOpen(): Unit = Sim() { clock =>
    val (m, bots) = zone(clock)
    val gi = m.instance
    // West of the town's middle, where straight out is off the map's west edge
    // (Tough: every one of the town's people is after it)
    val bot = tough(bots.addBot(TownX - 10, TownY, CharacterId.Ranger))
    val bob = m.join(CharacterId.Spaceman, TownX - 14, TownY)
    gi.registry.struck(bot.getId, bob, 5)
    assertTrue(gi.isWanted(bot.getId))
    val reach = Town.radius + Townsfolk.LeashCells
    assertTrue(s"out of the town's reach: ${bot.getPosition}", playUntil(m, 6000)(cells(bot, TownX, TownY) > reach))
  }

  @Test def aBotStrikesBackOnlyAtAnotherBotThatMeantIt(): Unit = Sim() { clock =>
    val (m, bots) = zone(clock)
    val a = bots.addBot(WildX, WildY, CharacterId.Ranger)
    val b = bots.addBot(WildX + 8, WildY, CharacterId.Ranger)
    // A stray blow of a bot after someone else (a shot at a mob that caught it): nothing to it
    m.instance.registry.struck(a.getId, b, 5)
    m.advance(1000)
    assertNull(bots.fighting(b.getId))
    // One of a bot setting upon it: fought back
    bots.setUpon(a.getId, b)
    m.instance.registry.struck(a.getId, b, 5)
    assertTrue(playUntil(m, 1000)(bots.fighting(b.getId) eq a))
  }

  @Test def aBotPicksUpGoldAndDropsAllItCarriesAsItDies(): Unit = Sim() { clock =>
    val (m, bots) = zone(clock)
    val gi = m.instance
    val bot = bots.addBot(WildX, WildY, CharacterId.Ranger)
    gi.layGold(WildX + 6, WildY + 3, 70)
    assertTrue("walked over and taken", playUntil(m, 10000)(gi.goldOf(bot.getId) == 70))
    assertTrue(gi.goldLying.isEmpty)
    // Killed, all of it on the ground where it fell, for whoever takes it
    bot.setHealth(1)
    val alice = m.join(CharacterId.Spaceman, WildX + 30, WildY)
    strike(m, alice, bot)
    assertTrue(bot.isDead)
    assertEquals(0, gi.goldOf(bot.getId))
    val fell = bot.getPosition
    assertEquals(Seq(70), gi.goldLying.filter(p => Math.abs(p.x - fell.getX) <= 1 && Math.abs(p.y - fell.getY) <= 1).map(_.amount))
  }

  @Test def aBotThatFightsFromRangeKeepsOutOfAHeavyMobsReach(): Unit = Seq(3L, 4L, 5L).foreach { layout => Sim() { clock =>
    // Among trees, one cell in six: backing off a cell at a time had it cornered, another of the camp's
    // Ogres than the one it was shooting at walked up and struck it, and so did one it had given up on
    // for want of a shot through the trees
    val (m, bots) = zone(clock, world(trees(6, layout)))
    val ranger = bots.addBot(OgresX - 40, OgresY, CharacterId.Ranger)
    bots.sendOn(ranger.getId, "edric", hunting = true)
    val ogres = m.instance.mobCamps.find(_.kind.id == CharacterId.Ogre).get.mobs.map(_.player)
    var hits = 0
    var health = ranger.getHealth
    // (Watched throughout: by the end it may have finished the quest and gone, and the Ogres come back whole)
    var fought = false
    m.clockwork.afterEach = { what =>
      if (what == "projectiles" && ranger.getHealth < health) hits += 1
      health = ranger.getHealth
      if (ogres.exists(o => o.isDead || o.getHealth < o.getMaxHealth)) fought = true
    }
    m.advance(90000)
    assertEquals(s"no blow of theirs landed (trees $layout)", 0, hits)
    assertTrue(s"and it fought them (trees $layout)", fought)
  }}

  @Test def aBotMendsOutOfReachBeforeItGoesBackIn(): Unit = Sim() { clock =>
    val (m, bots) = zone(clock)
    val bot = bots.addBot(OgresX - 50, OgresY, CharacterId.Ranger)
    bots.sendOn(bot.getId, "edric", hunting = true)
    // Hurt enough to stay out of a camp of mobs that lumber, not enough to walk off a fight
    bot.setHealth(bot.getMaxHealth * 6 / 10)
    m.advance(500)
    assertEquals("not into a camp of Ogres so hurt", WorldBots.Resting, bots.doingOf(bot.getId))
    val ogres = m.instance.mobCamps.find(_.kind.id == CharacterId.Ogre).get.mobs.map(_.player)
    assertTrue("mended", playUntil(m, 60000)(bot.getHealth >= bot.getMaxHealth * 0.9))
    assertTrue("and back to its hunt", playUntil(m, 2000)(bots.doingOf(bot.getId) == WorldBots.Hunting))
    assertTrue("into the camp", playUntil(m, 20000)(ogres.exists(o => cells(bot, o) < 20)))
  }

  @Test def aBotGoesOutThroughAGate(): Unit = Sim() { clock =>
    val (m, bots) = zone(clock)
    val gi = m.instance
    val bot = bots.addBot(East.arriveX - 30, East.arriveY + 10, CharacterId.Ranger)
    val id = bot.getId
    val alice = m.join(CharacterId.Spaceman, East.arriveX - 20, East.arriveY)
    m.clearSent()
    bots.sendAway(id)
    assertTrue("gone", playUntil(m, 20000)(gi.registry.get(id) == null))
    assertTrue("from the gate's pad", East.onPad(bot.getPosition.getX, bot.getPosition.getY))
    assertTrue(gi.journal.lines.exists(l => l.contains(bot.getName) && l.contains("went through the east gate")))
    assertTrue("seen to go", m.sent(alice).exists { case l: PlayerLeavePacket => l.getPlayerId == id; case _ => false })
    assertEquals(0, bots.bots.size)
  }

  @Test def aBotGoesOutByTheShortestWayToItsGate(): Unit = Sim() { clock =>
    // Further from the gate than a search of its own goes: by the town's ways, both its way and the
    // gate's run toward the town and meet there, three hundred and more cells; by the gate's own, the
    // way straight there
    val (m, bots) = zone(clock)
    val bot = bots.addBot(WildX, WildY, CharacterId.Spaceman)
    val (dx, dy) = (East.arriveX - WildX, East.arriveY - WildY)
    val straight = Math.max(Math.abs(dx), Math.abs(dy))
    assertTrue(straight > WorldBots.NearCells)
    bots.sendAway(bot.getId)
    // The straight way's steps, a diagonal one across the screen two intervals (Movement.intervalsFor)
    val diagonal = Math.min(Math.abs(dx), Math.abs(dy))
    val intervals = diagonal * Movement.intervalsFor(Integer.signum(dx), Integer.signum(dy)) + (straight - diagonal)
    val every = Movement.stepIntervalMs(CharacterDef.get(bot.getCharacterId).moveSpeed, false, 0, false, false, false, 1f)
    assertTrue("gone, by the way straight there", playUntil(m, (intervals + 20).toLong * every)(m.instance.registry.get(bot.getId) == null))
  }


  // ── As a player reacts ─────────────────────────────────────────────────

  @Test def aBotStrikesNothingWhileItIsHeldNorTheMomentItIsFree(): Unit = Sim() { clock =>
    // One stunned in a fight let fly in the look after the stun as though nothing held it, and again the moment
    // it was free (the owner, 2026-11-29: "they can attack right as they are stunned"; in their session a Pilot
    // killed them with three bullets, a napalm strike and a heavy bullet in one instant, 120ms into its stun).
    // Held, a player's keys do nothing, and they take a moment to come to
    val (m, bots) = zone(clock)
    val bot = bots.addBot(WildX, WildY, CharacterId.Pilot)
    val alice = tough(m.join(CharacterId.Spaceman, WildX + 8, WildY))
    bots.setUpon(bot.getId, alice)
    val presses = pressesOf(m, bot)
    assertTrue("fighting her", playUntil(m, 5000)(presses.size >= 2))
    // Stunned, with R's minute run and its abilities cooled down meanwhile: everything ready the moment it looks
    m.advance(60000)
    val stunAt = m.at
    assertTrue(bot.tryStun(1500))
    val at = (bot.getPosition.getX, bot.getPosition.getY)
    var moved = false
    var phased = false
    val from = presses.size
    playUntil(m, 1500 + WorldBots.ReactLeastMs - 10, 10) {
      if (bot.getPosition.getX != at._1 || bot.getPosition.getY != at._2) moved = true
      if (bot.isPhased || bot.hasBarrier) phased = true
      false
    }
    assertEquals(s"nothing loosed while held nor in the moment after: ${presses.drop(from).map(_._1 - stunAt)}", from, presses.size)
    assertFalse("no step, dash or blink", moved)
    assertFalse("no phase or barrier", phased)
    assertTrue("and back at it once it has come to", playUntil(m, 3000, 10)(presses.size > from))
  }

  @Test def aBotTurnsOnWhoeverStrikesItOnceItHasTakenTheBlowIn(): Unit = Sim() { clock =>
    val (m, bots) = zone(clock)
    val bot = bots.addBot(WildX, WildY, CharacterId.Pilot)
    val alice = tough(m.join(CharacterId.Spaceman, WildX + 8, WildY))
    val react = bots.reactMsOf(bot.getId)
    assertTrue(s"a player's reaction: $react", react >= WorldBots.ReactLeastMs && react <= WorldBots.ReactMostMs)
    val presses = pressesOf(m, bot)
    m.instance.registry.struck(alice.getId, bot, 5)
    val struckAt = m.at
    assertFalse("not in the look after the blow", playUntil(m, react - 10, 10)(bots.fighting(bot.getId) != null))
    assertTrue("turned on her once it has taken it in", playUntil(m, 200, 10)(bots.fighting(bot.getId) eq alice))
    assertTrue("and loosing at her", playUntil(m, 3000, 10)(presses.nonEmpty))
    // (its aim brought round on her first: a reaction for the blow, another to turn and aim)
    assertTrue(s"no sooner than a player could: ${presses.head._1 - struckAt}ms", presses.head._1 - struckAt >= 2 * react)
  }

  @Test def aBotPressesOneThingAtATime(): Unit = Sim() { clock =>
    // Its Q, its E, R and its primary all fit, and a lobby's bot presses them all in one tick: a player's hands
    // press a key and then the next
    val (m, bots) = zone(clock)
    val bot = bots.addBot(WildX, WildY, CharacterId.Pilot)
    val alice = tough(m.join(CharacterId.Spaceman, WildX + 7, WildY))
    bots.setUpon(bot.getId, alice)
    val presses = pressesOf(m, bot)
    m.advance(70000)
    assertTrue(s"fighting: ${presses.size} presses", presses.size >= 30)
    val gaps = presses.map(_._1).sliding(2).map(p => p(1) - p(0)).toSeq
    assertTrue(s"a moment between any two: shortest ${gaps.min}ms", gaps.min >= WorldBots.PressLeastMs)
  }

  @Test def aBotAimsWhereItSawItsTargetAMomentAgo(): Unit = Sim() { clock =>
    // As a player's aim lags their eyes: someone walking straight on is aimed at where they are now (where it saw
    // them, carried on the way they were going); someone who turns is aimed where they would have been, until it
    // has seen the turn. Aimed at where they stood that instant, it turned on a dodge the moment it was made
    val (m, bots) = zone(clock)
    val bot = bots.addBot(WildX, WildY, CharacterId.Pilot)
    val alice = tough(m.join(CharacterId.Spaceman, WildX + 10, WildY - 12))
    bots.setUpon(bot.getId, alice)
    val react = bots.reactMsOf(bot.getId)
    def walk(dy: Int, ms: Int): Unit = (0 until ms / 50).foreach { _ =>
      alice.setPosition(new Position(alice.getPosition.getX, alice.getPosition.getY + dy))
      m.advance(50)
    }
    def aimOff: Double = { val a = bots.aimOf(bot.getId); Math.hypot(a.getX - alice.getPosition.getX, a.getY - alice.getPosition.getY) }
    walk(1, 1200)
    assertTrue(s"walking straight on: aimed at her, ${aimOff} cells off", aimOff <= 2.5)
    // She turns back
    walk(-1, react - 100)
    val off = bots.aimOf(bot.getId).getY - alice.getPosition.getY
    assertTrue(s"just after she turned, aimed on down her old way: $off cells", off >= 4)
    walk(-1, 600)
    assertTrue(s"once it has seen her turn, at her again: ${aimOff} cells off", aimOff <= 2.5)
  }

  @Test def aBotHoldsItsMovesInAFightAsAPlayerHoldsAKey(): Unit = Sim() { clock =>
    // Chosen afresh at every step, a bot in a fight turned twice a second and went two steps one way, in and
    // out at the edge of where it wanted whoever it fought and back and forth round them; a player at a
    // keyboard (the owner's own session, 2026-11-29) turned a quarter as often and went six steps
    val (m, bots) = zone(clock)
    val bot = tough(bots.addBot(WildX, WildY, CharacterId.Pilot))
    val alice = tough(m.join(CharacterId.Spaceman, WildX + 9, WildY))
    bots.setUpon(bot.getId, alice)
    m.advance(1000)
    // She sidesteps as a player does: a few steps one way, then another, round where she began
    val r = new java.util.Random(3)
    var (lx, ly, dx, dy, steps, runs, turns, at) = (bot.getPosition.getX, bot.getPosition.getY, 0, 0, 0, 0, 0, 0L)
    (0 until 30000 / 50).foreach { i =>
      if (i % 8 == 0) {
        val (cx, cy) = (WildX + 9 - alice.getPosition.getX, WildY - alice.getPosition.getY)
        val (sx, sy) = (r.nextInt(3) - 1, r.nextInt(3) - 1)
        dx = if (Math.abs(cx) > 6) Integer.signum(cx) else sx
        dy = if (Math.abs(cy) > 6) Integer.signum(cy) else sy
      }
      alice.setPosition(new Position(alice.getPosition.getX + dx, alice.getPosition.getY + dy))
      (0 until 5).foreach { _ =>
        m.advance(10)
        val (x, y) = (bot.getPosition.getX, bot.getPosition.getY)
        if (x != lx || y != ly) {
          val (sx, sy) = (x - lx, y - ly)
          if (steps > 0 && (sx != lastX || sy != lastY)) {
            runs += 1
            if (m.at - at <= 200 && sx * lastX + sy * lastY <= 0) turns += 1
          }
          steps += 1; lastX = sx; lastY = sy; at = m.at; lx = x; ly = y
        }
      }
    }
    val perSecond = turns / 30.0
    val run = steps.toDouble / Math.max(1, runs + 1)
    val line = f"$perSecond%.2f sharp turns a second, $run%.1f steps a run"
    println(s"In a fight with someone sidestepping: $line")
    assertTrue(s"moving: $steps steps", steps >= 100)
    // (Every move chosen afresh at each step, over the bots' seeds 1 to 7: 2.03 to 2.10 a second and 2.8 to 2.9
    // steps; held, 0.90 to 1.30 and 3.8 to 4.5; and 0.7 a second in the real zones' fights, WorldBotsRoamTest)
    assertTrue(s"turning as a player does: $line", perSecond <= 1.6)
    assertTrue(s"a few steps one way: $line", run >= 3.4)
  }
  private var lastX = 0
  private var lastY = 0

  // ── Its ways about the zone ────────────────────────────────────────────

  @Test def botsHuntingOneLandSpreadOverItsCamps(): Unit = Sim() { clock =>
    // Each took the nearest of its land's camps, give or take a fifth, and so a land's bots walked one round of
    // it on top of each other (the owner: "going to and from camps where they often overlap with each other");
    // each is likelier the nearer, and seldom one another bot is at or on its way to
    val (m, bots) = zone(clock, world(moreRats = Seq((WildX, WildY - 50), (WildX - 80, WildY), (WildX + 110, WildY), (WildX, WildY - 140))))
    val them = (0 until 4).map { _ =>
      val b = tough(bots.addBot(WildX, WildY, CharacterId.Ranger))
      bots.sendOn(b.getId, "aldric", hunting = true)
      m.advance(100)
      b
    }
    val camps = them.map(b => bots.campOf(b.getId))
    assertTrue(s"camps of their own: $camps", camps.distinct.size >= 3)
  }

  @Test def aLongWayGoesByPlacesOfItsOwn(): Unit = Sim() { clock =>
    // Bots setting off from one place for one giver far off all went one way, by the zone's ways toward the
    // town, and so did every bot going that way: each now goes by places of its own off the straight line, a
    // leg at a time, and gets there all the same
    val (m, bots) = zone(clock)
    val (fromX, fromY) = (TownX - 20, TownY + 75)
    val them = (0 until 6).map(_ => tough(bots.addBot(fromX, fromY, CharacterId.Spaceman)))
    them.foreach(b => bots.sendOn(b.getId, "edric", hunting = false))
    val ways = them.map(_ => mutable.Set[(Int, Int)]())
    assertTrue("all by him", playUntil(m, 30000, 50) {
      them.zip(ways).foreach { case (p, w) => w += ((p.getPosition.getX, p.getPosition.getY)) }
      them.forall(b => cells(b, EdricX, EdricY) <= Quest.TalkCells)
    })
    // One way walked six times is as many cells as one of them; six ways of their own, several times as many
    val longest = ways.map(_.size).max
    val all = ways.reduce(_ ++ _).size
    assertTrue(s"ways of their own: $all cells walked, the longest way $longest", all >= 3 * longest)
  }

  @Test def aBotGoesExploringToTheZonesWondersAndThenTakesAQuest(): Unit = Sim() { clock =>
    // Now and then between two quests, as players do: a few places to see (a wonder of the zone's more often
    // than not, a spot out in one of its lands), each looked about a while, and then a quest
    val wonder = Region("The Standing Stones", "sky", 90, 270, 12)
    val (m, bots) = zone(clock, world(wonders = Seq(wonder)))
    val gi = m.instance
    val them = (0 until 8).map(i => tough(bots.addBot(TownX + 5, TownY + i, CharacterId.Ranger)))
    them.foreach(b => assertTrue(bots.sendExploring(b.getId)))
    them.foreach { b =>
      assertEquals(WorldBots.Exploring, bots.doingOf(b.getId))
      val sights = bots.sightsOf(b.getId)
      assertTrue(s"a few places: $sights", sights.size >= WorldBots.SightsLeast && sights.size <= WorldBots.MostSights)
      sights.foreach { s =>
        assertTrue(s"on open ground anyone can walk to: $s", gi.world.isWalkable(s.getX, s.getY))
        assertTrue(s"out of every camp's reach: $s", gi.world.camps.forall(c => Math.hypot(s.getX - c.x, s.getY - c.y) > Mob.LeashCells))
      }
    }
    assertTrue("the wonder among most of theirs",
      them.count(b => bots.sightsOf(b.getId).exists(s => wonder.contains(s.getX, s.getY))) >= them.size / 2)
    // One walked through its places: to each in turn, looked about a while, then a quest
    val bot = them.head
    bots.sightsOf(bot.getId).foreach { s =>
      // (There is a square's reach of it, as it walks by)
      def there(slack: Int) = Math.max(Math.abs(bot.getPosition.getX - s.getX), Math.abs(bot.getPosition.getY - s.getY)) <= WorldBots.ArrivedCells + slack
      assertTrue(s"at $s", playUntil(m, 60000)(there(0)))
      var stayed = true
      playUntil(m, WorldBots.LingerLeastMs - 200) { if (!there(1)) stayed = false; false }
      assertTrue(s"looked about it a while: $s", stayed)
    }
    assertTrue("then off to take a quest", playUntil(m, 20000)(bots.doingOf(bot.getId) == WorldBots.Taking))
  }

  // ── Where players are (design/mmo.md, *Bots*: a zone four times as wide has its bots in sixteen times the
  // ground, and they go where its players are; with nobody in it, where they always went). The zone here is
  // 320 cells across, so each case says how near a player counts as near ──

  /** The zone with what counts as near a player cut to its size: `near` cells, and `close` within that. */
  private def nearZone(clock: GameClock.Manual, w: WorldData = world(), near: Double = 80, close: Double = 30): (SimMatch, WorldBots) = {
    val (m, bots) = zone(clock, w)
    bots.playerNear = near
    bots.playerClose = close
    (m, bots)
  }

  /** How many of `n` bots deciding what to do next in the town take Sir Edric's quest (the Ogres') and how many
    * Captain Aldric's (the rats'): the rest went exploring. */
  private def questsTaken(m: SimMatch, bots: WorldBots, n: Int): (Int, Int) = {
    val them = (0 until n).map { i =>
      val b = bots.addBot(TownX - 12 + i % 6 * 4, TownY - 16 + i / 6 * 3, CharacterId.Ranger)
      bots.decide(b.getId)
      b
    }
    val titles = them.flatMap(b => Option(bots.questOf(b.getId)).filter(_ => bots.doingOf(b.getId) == WorldBots.Taking).map(_.mob))
    (titles.count(_ == CharacterId.Ogre), titles.count(_ == CharacterId.GiantRat))
  }

  @Test def withAPlayerInTheZoneABotTakesAQuestWhoseLandIsNearThem(): Unit = {
    // Nobody in the zone: its two quests about evenly (of two drawn, the one fewer are on)
    Sim() { clock =>
      val (m, bots) = nearZone(clock)
      m.advance(1100)
      val (ogres, rats) = questsTaken(m, bots, 30)
      assertTrue(s"about evenly with nobody in it: $ogres the Ogres', $rats the rats'", Math.abs(ogres - rats) <= 2 && ogres >= 8)
    }
    // A player out by the Ogres' camp, far from the rats': the Ogres' quest well before the rats'
    Sim() { clock =>
      val (m, bots) = nearZone(clock)
      m.join(CharacterId.Spaceman, OgresX + 30, OgresY + 20).setSafeUntil(Long.MaxValue)
      // (Where the players are is looked at once a second)
      m.advance(1100)
      val (ogres, rats) = questsTaken(m, bots, 30)
      assertTrue(s"the quest whose land the player is in: $ogres the Ogres', $rats the rats'", ogres >= 4 * Math.max(1, rats) && ogres >= 16)
    }
  }

  @Test def aBotSetsOutForThePartOfItsLandNearAPlayer(): Unit = {
    // The rats have a second camp far across the zone, too far for anyone setting out from the town to pick it
    // over the first by chance (each camp's distance is taken as 0.6 to 1.4 of itself), or by how the next
    // camp leans toward a player (here hardly at all: what is close to one is a tenth likelier than what is
    // only near): it is where it sets out for because it is the part of its land a player is in
    val far = (290, 300)
    def huntFrom(clock: GameClock.Manual, player: Boolean): (Int, Int) = {
      val (m, bots) = nearZone(clock, world(moreRats = Seq(far)), near = 80, close = 76)
      if (player) m.join(CharacterId.Spaceman, far._1 - 12, far._2 - 10).setSafeUntil(Long.MaxValue)
      m.advance(1100)
      val b = bots.addBot(TownX + 14, TownY - 20, CharacterId.Ranger)
      bots.sendOn(b.getId, "aldric", hunting = true)
      m.advance(200)
      bots.campOf(b.getId)
    }
    Sim() { clock => assertEquals("with nobody in the zone, the nearest of its land's camps", (RatsX, RatsY), huntFrom(clock, player = false)) }
    Sim() { clock => assertEquals("with a player out by the far one, that one", far, huntFrom(clock, player = true)) }
  }

  @Test def aBotsNextCampLeansTowardWhereAPlayerIs(): Unit = {
    // Three camps of rats: the one a bot is sent to, by a player, and two as far from that one as each other,
    // one out past the player and one the other way, further from them than counts as near. The first cleared,
    // the next is the one near the player every time (with nobody in the zone it is either, as it falls out:
    // each camp's distance taken as 0.6 to 1.4 of itself)
    val first = (180, 100)
    val past = (236, 130)
    def nextFrom(seed: Long, player: Boolean): (Int, Int) = {
      var next: (Int, Int) = null
      Sim() { clock =>
        val (m, bots) = nearZone(clock, world(moreRats = Seq(first, past)))
        bots.random = new java.util.Random(seed)
        if (player) m.join(CharacterId.Spaceman, 200, 112).setSafeUntil(Long.MaxValue)
        m.advance(1100)
        val b = tough(bots.addBot(first._1 - 4, first._2 + 26, CharacterId.Ranger))
        bots.sendOn(b.getId, "aldric", hunting = true)
        // Its first camp cleared under it (whichever it was), and the one it then takes, until it is one of the
        // two (four times in ten it wanders the land a while before it picks)
        var tries = 0
        while (next == null && tries < 200) {
          tries += 1
          m.advance(200)
          val c = bots.campOf(b.getId)
          if (c != null && c != first) next = c
          else if (c == first) m.instance.mobCamps.find(k => (k.camp.x, k.camp.y) == first).get.mobs.foreach(o => o.player.synchronized { o.player.setHealth(0) })
        }
      }
      next
    }
    val nobody = (1L to 12L).map(nextFrom(_, player = false))
    assertTrue(s"with nobody in the zone, either: $nobody", nobody.contains((RatsX, RatsY)) && nobody.contains(past))
    val leaning = (1L to 12L).map(nextFrom(_, player = true))
    assertEquals("with a player out that way, the one near them", Seq.fill(12)(past), leaning)
  }

  @Test def aBotGoesToSeeWhatIsNearAPlayer(): Unit = {
    // Two wonders, one out by the Ogres and one in the zone's far corner: exploring, a bot goes to see either
    // with nobody in the zone, and with a player out by the Ogres the one near them, and the spots of the lands
    // it looks at besides are the Ogres' heath's, not the rats' orchard's
    val byOgres = Region("The Ogres' Table", "sky", OgresX + 20, OgresY + 48, 10)
    val farOff = Region("The Standing Stones", "sky", 60, 270, 10)
    def sights(clock: GameClock.Manual, player: Boolean): Seq[Position] = {
      val (m, bots) = nearZone(clock, world(wonders = Seq(farOff, byOgres)))
      if (player) m.join(CharacterId.Spaceman, OgresX + 30, OgresY + 20).setSafeUntil(Long.MaxValue)
      m.advance(1100)
      (0 until 12).flatMap { i =>
        val b = bots.addBot(TownX + 5, TownY + i, CharacterId.Ranger)
        assertTrue(bots.sendExploring(b.getId))
        bots.sightsOf(b.getId)
      }
    }
    def at(r: Region)(s: Position) = r.contains(s.getX, s.getY)
    def near(x: Int, y: Int)(s: Position) = Math.hypot(s.getX - x, s.getY - y) <= 80
    Sim() { clock =>
      val seen = sights(clock, player = false)
      assertTrue(s"with nobody in the zone, both wonders: $seen", seen.count(at(farOff)) >= 4 && seen.count(at(byOgres)) >= 4)
      assertTrue(s"and both lands: $seen", seen.exists(s => !at(farOff)(s) && near(RatsX, RatsY)(s)))
    }
    Sim() { clock =>
      val seen = sights(clock, player = true)
      // (The far one is one draw in fifty: a sight or two of some three dozen, on some seeds)
      assertTrue(s"with a player by the Ogres, the wonder by them: $seen",
        seen.count(at(byOgres)) >= 10 && seen.count(at(farOff)) * 5 <= seen.count(at(byOgres)))
      val spots = seen.filterNot(s => at(byOgres)(s) || at(farOff)(s))
      assertTrue(s"and the spots of the land they are in: $spots",
        spots.nonEmpty && spots.count(near(OgresX, OgresY)) >= spots.size * 9 / 10)
    }
  }

  @Test def aBotWhoseLandIsFarFromEveryPlayerGoesOnToAQuestWhoseLandIsNot(): Unit = Sim() { clock =>
    val (m, bots) = nearZone(clock)
    // A player out by the Ogres; the rats' camp is nowhere near them
    m.join(CharacterId.Spaceman, OgresX + 30, OgresY + 20).setSafeUntil(Long.MaxValue)
    m.advance(1100)
    val them = (0 until 8).map { i =>
      val b = bots.addBot(TownX + 14 + i * 3, TownY - 24, CharacterId.Ranger)
      bots.sendOn(b.getId, "aldric", hunting = true)
      b
    }
    m.advance(200)
    val onOgres = them.count(b => bots.questOf(b.getId).mob == CharacterId.Ogre && bots.doingOf(b.getId) == WorldBots.Hunting)
    // (One draw in twenty-five is the rats' again, and then it hunts where it is)
    assertTrue(s"on to the Ogres' quest, hunting, with no walk to its giver first: $onOgres of 8", onOgres >= 6)
    assertEquals("counted", onOgres, bots.switched)
    assertTrue("and out to the Ogres' camp", them.exists(b => bots.campOf(b.getId) == ((OgresX, OgresY))))
  }

  @Test def aBotComesIntoTheZoneByTheWayInNearestAPlayer(): Unit = Sim() { clock =>
    val m = new SimMatch(clock, world(), persistent = true)
    m.instance.mobRandom = new java.util.Random(7)
    m.instance.townRandom = new java.util.Random(7)
    val bots = new WorldBots(m.instance)
    bots.waysOn = WorldBots.WaysAtOnce
    bots.random = new java.util.Random(Option(System.getenv("GRIDGAME_BOTS_SEED")).map(_.toLong).getOrElse(5L))
    bots.most = 2
    bots.fewest = 0
    m.instance.botController = bots
    // A player by the east gate, there before the zone's bots: it keeps one
    val alice = m.join(CharacterId.Spaceman, East.arriveX - 24, East.arriveY + 3)
    alice.setSafeUntil(Long.MaxValue)
    m.advance(1100)
    assertEquals(1, bots.bots.size)
    // More are to come: each by the gate, which is nearer her than the town is (this zone's town is where
    // players come into the world, and half of them came in there)
    def arrivals(n: Int): Seq[(Int, Int)] = {
      val out = mutable.Buffer[(Int, Int)]()
      var known = bots.bots.map(_.getId).toSet
      bots.most = bots.bots.size + 1 + n
      assertTrue(s"$n more came: ${out.size}", playUntil(m, WorldBots.ArriveEveryMs * 2 * n, 10) {
        bots.bots.filterNot(b => known(b.getId)).foreach { b => out += ((b.getPosition.getX, b.getPosition.getY)); known += b.getId }
        out.size >= n
      })
      out.toSeq
    }
    assertEquals("by the gate she is near", Seq.fill(6)((East.arriveX, East.arriveY)), arrivals(6))
    // She walks to the town: where players come into the world, then
    alice.setPosition(new Position(TownX + 4, TownY + 4))
    m.advance(1100)
    val spawns = m.instance.world.spawnPoints.map(s => (s.getX, s.getY)).toSet
    val later = arrivals(6)
    assertTrue(s"in the town she is in: $later", later.forall(spawns))
  }

  @Test def aBotStruckDownOnItsWayOutIsGoneAndNotBackInItsTown(): Unit = Sim() { clock =>
    val (m, bots) = zone(clock)
    val gi = m.instance
    val bot = bots.addBot(WildX, WildY, CharacterId.Ranger)
    val alice = m.join(CharacterId.Spaceman, WildX - 30, WildY)
    bots.sendAway(bot.getId)
    m.advance(1000)
    assertSame("on its way", bot, gi.registry.get(bot.getId))
    bot.setHealth(1)
    strike(m, alice, bot)
    assertTrue("struck down", bot.isDead)
    // Its time dead over and more: no life of it begins in its town
    assertTrue("gone", playUntil(m, 2000)(gi.registry.get(bot.getId) == null))
    m.advance(Constants.RESPAWN_DELAY_MS + 3000L)
    assertNull("and not back", gi.registry.get(bot.getId))
    assertEquals(0, bots.bots.size)
    assertEquals(1, bots.struckDownGoing)
    assertTrue(gi.journal.lines.exists(l => l.contains(bot.getName) && l.contains("struck down on its way out")))
    val errors = gi.journal.lines.filter(_.contains("error"))
    assertTrue(errors.mkString("; "), errors.isEmpty)
  }

  @Test def aBotGoesOutByTheGateNearestByTheWalkNotAsTheCrowFlies(): Unit = Sim() { clock =>
    // A gate in the south edge, nearer the bot than the east one as the crow flies, behind a wall that runs
    // nearly the zone's width: the walk round its end is twice the walk to the east gate
    val south = Gate("south", "colony", "north", 150, Size - 1, 5, 1, 152, Size - 6)
    val wall = (16 until Size - 16).map(x => (x, 286))
    val (m, bots) = zone(clock, world(trees = wall, moreGates = Seq(south)))
    val bot = tough(bots.addBot(170, 262, CharacterId.Spaceman))
    assertTrue("the south gate is nearer as the crow flies",
      cells(bot, south.arriveX, south.arriveY) < cells(bot, East.arriveX, East.arriveY) / 2)
    bots.sendAway(bot.getId)
    assertTrue("gone", playUntil(m, 60000)(m.instance.registry.get(bot.getId) == null))
    assertTrue(m.instance.journal.lines.filter(_.contains(bot.getName)).mkString("; "),
      m.instance.journal.lines.exists(l => l.contains(bot.getName) && l.contains("went through the east gate")))
  }

  @Test def aBotToldToGoMendsFirstAndOneTooLongAboutItLogsOutWhereItStands(): Unit = Sim() { clock =>
    val (m, bots) = zone(clock)
    val gi = m.instance
    // Hurt, out of every camp's reach: told to go, it stands and mends before it sets out
    val hurt = bots.addBot(WildX, WildY, CharacterId.Ranger)
    hurt.setHealth(hurt.getMaxHealth * 3 / 10)
    bots.sendAway(hurt.getId)
    m.advance(5000)
    assertEquals("mending", WorldBots.Resting, bots.doingOf(hurt.getId))
    assertTrue(s"where it stood: ${hurt.getPosition}", cells(hurt, WildX, WildY) <= 2)
    assertTrue("and then out by the gate", playUntil(m, 90000)(gi.registry.get(hurt.getId) == null))
    assertTrue(gi.journal.lines.exists(l => l.contains(hurt.getName) && l.contains("went through the east gate")))
    assertEquals(1, bots.wentByGate)
    // Held where it stands, over and over, for longer than anyone is about leaving: it logs out there
    val held = bots.addBot(WildX, WildY, CharacterId.Ranger)
    bots.sendAway(held.getId)
    val since = m.at
    assertTrue("gone", playUntil(m, WorldBots.LeaveGiveUpMs + 10000, 100) {
      held.setRootedUntil(GameClock.now() + 1000)
      gi.registry.get(held.getId) == null
    })
    assertTrue(s"no sooner than it gives the way up: ${m.at - since}ms", m.at - since >= WorldBots.LeaveGiveUpMs)
    assertEquals(1, bots.gaveUpGoing)
    assertTrue(gi.journal.lines.exists(l => l.contains(held.getName) && l.contains("its way out too long")))
  }

  @Test def aZoneHasOneFewerBotForEveryPlayerAndNeverFewerThanTheLeast(): Unit = Sim() { clock =>
    val (m, bots) = zone(clock, populates = true)
    assertEquals(WorldBots.Most, bots.bots.size)
    // Players come: one bot fewer for each, going out through the gate or logging out
    val players = (0 until 4).map(i => m.join(CharacterId.Spaceman, TownX + i, TownY - 5))
    assertTrue(s"fewer: ${bots.bots.size}", playUntil(m, 90000, 1000)(bots.bots.size == WorldBots.Most - 4))
    val more = (0 until WorldBots.Most).map(i => m.join(CharacterId.Spaceman, TownX + i % 20, TownY + 5 + i / 20))
    assertTrue(s"the least: ${bots.bots.size}", playUntil(m, 180000, 1000)(bots.bots.size == WorldBots.Fewest))
    assertEquals(WorldBots.Most - WorldBots.Fewest, bots.departed)
    m.advance(30000)
    assertEquals("and never fewer", WorldBots.Fewest, bots.bots.size)
    // They go: bots come back, about one every ArriveEveryMs, through the gate or where players come in
    (players ++ more).foreach(p => m.instance.handler.removePlayer(p.getId))
    val before = bots.bots.toSet
    assertTrue(playUntil(m, WorldBots.ArriveEveryMs * 2, 10)(bots.bots.size > WorldBots.Fewest))
    val fresh = bots.bots.filterNot(before).head
    val at = fresh.getPosition
    assertTrue(s"come in through the gate or where players come in: $at",
      (at.getX == East.arriveX && at.getY == East.arriveY) || m.instance.world.spawnPoints.exists(s => s.getX == at.getX && s.getY == at.getY))
    assertTrue("safe a moment, as every arrival is", fresh.isSafe)
    // (One every half to one and a half ArriveEveryMs)
    assertTrue(s"back to as many as it has: ${bots.bots.size}",
      playUntil(m, WorldBots.ArriveEveryMs * 3 / 2 * (WorldBots.Most - WorldBots.Fewest), 1000)(bots.bots.size == WorldBots.Most))
  }

  @Test def aBotIsToldToWhoeverIsInSightAsAPlayerIs(): Unit = Sim() { clock =>
    val (m, bots) = zone(clock, byRange = true)
    val alice = m.join(CharacterId.Spaceman, WildX, WildY)
    m.advance(100)
    m.clearSent()
    val bot = bots.addBot(WildX + 10, WildY, CharacterId.Ranger)
    m.advance(200)
    val joins = m.sent(alice).collect { case j: PlayerJoinPacket if j.getPlayerId == bot.getId => j }
    assertEquals("told who it is, once", 1, joins.size)
    assertEquals(bot.getName, joins.head.getPlayerName)
    assertEquals(bot.getCharacterId, joins.head.getCharacterId)
  }

  @Test def botsHaveTheNamesPlayersGiveThemselves(): Unit = {
    val r = new java.util.Random(1)
    val taken = mutable.Set[String]()
    val names = (0 until 2000).map { _ =>
      val n = WorldBotNames.next(r, s => taken(s.toLowerCase))
      taken += n.toLowerCase
      n
    }
    names.foreach(n => assertTrue(s"an account's name: $n", AuthRules.isValidUsername(n)))
    assertEquals("none twice", names.size, names.map(_.toLowerCase).distinct.size)
    assertTrue("mostly words, not numbers", names.count(_.exists(_.isDigit)) < names.size / 2)
  }
}
