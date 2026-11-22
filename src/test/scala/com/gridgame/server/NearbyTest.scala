package com.gridgame.server

import com.gridgame.common.model._
import com.gridgame.common.protocol._
import com.gridgame.server.game.{Nearby, ProjectileEffects}
import org.junit.Assert._
import org.junit.Test

import java.util.UUID
import scala.collection.mutable

/**
 * A world told by range (design/mmo.md, *Told only what is near*; server/game `Nearby`): each player
 * is told what happens within sight of them and nothing of the rest, all of it as the tick ends.
 * Who hears a step, a shot, a kill; what an arrival is sent and who is told of them; what walking
 * brings into sight and takes out of it; what lies on the ground coming with the cell that shows
 * it; everyone said again; and, over thousands of random moves, every player knowing exactly who
 * and what is in their sight after every tick, whichever of TCP and the tick's datagram they read
 * first.
 */
class NearbyTest {
  private def world = WorldData.createEmpty(600, 600)

  /** A world told by range on a clock of the test's own, which a step moves on by a step's time.
    * Nobody is said again unless the test asks (`sayAgain`): each test says what it is sent for. */
  private def ranged[T](body: RangedMatch => T): T = Sim() { clock => body(new RangedMatch(clock)) }
  private def ranged[T](on: WorldData)(body: RangedMatch => T): T = Sim() { clock => body(new RangedMatch(clock, on)) }

  /** A match told by range, with what `GameServer` does with a step it took: the rest are told. */
  private class RangedMatch(val clock: com.gridgame.common.GameClock.Manual, on: WorldData = world)
      extends TestMatch(on, byRange = true) {
    def near: Nearby = instance.nearby
    near.sayAgainEvery = Long.MaxValue

    /** A step from the player's client, relayed as the server relays one it takes. */
    def step(p: Player, x: Int, y: Int): Boolean = {
      clock.advance(50)
      val seq = nextSeq()
      val packet = new PlayerUpdatePacket(seq, p.getId, Packet.getCurrentTimestamp, new Position(x, y), p.getColorRGB,
        p.getHealth, 0, 0, p.getCharacterId, p.getTeamId, p.getServerMoves, 0, 0)
      val taken = instance.handler.processPacket(packet, null, p.getUdpAddress)
      if (taken) instance.broadcastToInstanceExcluding(instance.relayed(packet), p.getId)
      taken
    }

    /** Walk the player to (x, y) a cell at a time, a tick's end after every step. Returns
      * everything each of `watching` was sent on the way, by either transport. */
    def walk(p: Player, x: Int, y: Int, watching: Player*): Map[UUID, Seq[Packet]] = {
      val got = mutable.Map[UUID, Seq[Packet]]().withDefaultValue(Nil)
      while (at(p) != ((x, y))) {
        val (px, py) = at(p)
        assertTrue(s"a step from ($px,$py)", step(p, px + Integer.signum(x - px), py + Integer.signum(y - py)))
        for (w <- watching) got(w.getId) = got(w.getId) ++ sent(w)
      }
      got.toMap
    }

    /** Put the player down somewhere else, as a respawn or a star does: a server move, told. */
    def putDown(p: Player, x: Int, y: Int): Unit = {
      instance.moveByServer(p, new Position(x, y))
      instance.broadcastToInstance(instance.stateUpdate(p))
    }

    /** The steps told of `who`, as steps (PlayerStepPacket, which names them by the world's short
      * number for them). */
    def steps(packets: Seq[Packet], who: Player): Seq[PlayerStepPacket] =
      packets.collect { case s: PlayerStepPacket if s.getAlias == near.aliasOf(who.getId) => s }

    /** Everywhere `packets` say `who` is, in order: by a whole update or by a step. */
    def placed(packets: Seq[Packet], who: Player): Seq[(Int, Int)] = packets.collect {
      case u: PlayerUpdatePacket if u.getPlayerId == who.getId => (u.getPosition.getX, u.getPosition.getY)
      case s: PlayerStepPacket if s.getAlias == near.aliasOf(who.getId) => (s.getPosition.getX, s.getPosition.getY)
    }

    /** Everything in `packets` about `who`. */
    def about(packets: Seq[Packet], who: Player): Seq[Packet] = packets.filter {
      case e: GameEventPacket if e.getEventType == GameEvent.SIGHT => false
      case s: PlayerStepPacket => s.getAlias == near.aliasOf(who.getId)
      case p => p.getPlayerId == who.getId
    }
  }

  private def joins(packets: Seq[Packet], who: Player) = packets.collect { case j: PlayerJoinPacket if j.getPlayerId == who.getId => j }
  private def updates(packets: Seq[Packet], who: Player) = packets.collect { case u: PlayerUpdatePacket if u.getPlayerId == who.getId => u }
  private def sights(packets: Seq[Packet]) = packets.collect { case e: GameEventPacket if e.getEventType == GameEvent.SIGHT => e }
  private def gone(packets: Seq[Packet], who: Player) =
    packets.collect { case e: GameEventPacket if e.getEventType == GameEvent.OUT_OF_SIGHT && e.getPlayerId == who.getId => e }

  // ── Who hears what ───────────────────────────────────────────────────────

  @Test def aStepIsToldToWhoeverIsNearAndNobodyElse(): Unit = ranged { m =>
    val ann = m.join(CharacterId.Wizard, 300, 300)
    val bob = m.join(CharacterId.Gladiator, 320, 300)   // a screen's worth away
    val cat = m.join(CharacterId.Vampire, 500, 480)     // the other side of the world
    m.clearSent()

    assertTrue(m.step(ann, 301, 300))
    assertTrue("nothing by either transport until the tick's end", m.tcpSent(bob).isEmpty && m.datagramsSent(bob).isEmpty)
    val toBob = m.udpSent(bob)
    assertEquals("Bob hears the step", Seq((301, 300)), m.placed(toBob, ann))
    assertTrue("Cat hears nothing of it", m.sent(cat).isEmpty)
    assertTrue("nor Ann her own step back", m.placed(m.sent(ann), ann).isEmpty)
  }

  @Test def aStepIsHeardExactlyAsFarAsSightReaches(): Unit = ranged { m =>
    // Along the screen (x alone): heard from every cell within Reach of the listener's, from none past it
    val ann = m.join(CharacterId.Wizard, 300, 300)
    val runner = m.join(CharacterId.Gladiator, 300, 300)
    m.clearSent()
    val annCell = Sight.cellOf(300, 300)
    var heard = 0
    var unheard = 0
    for (x <- 301 to 420) {
      assertTrue(m.step(runner, x, 300))
      val got = m.placed(m.sent(ann), runner).nonEmpty
      val inSight = Sight.sees(annCell, Sight.cellOf(x, 300))
      assertEquals(s"at $x, ${x - 300} away", inSight, got)
      if (got) heard += 1 else unheard += 1
      if (x - 300 <= Sight.Certain) assertTrue(s"certain at ${x - 300}", got)
    }
    assertTrue(s"$heard heard, $unheard not", heard >= Sight.Certain && unheard > 20)
  }

  @Test def aShotIsToldWhereItFlies(): Unit = ranged { m =>
    val ann = m.join(CharacterId.Wizard, 200, 300)
    val bob = m.join(CharacterId.Gladiator, 215, 300)
    val cat = m.join(CharacterId.Vampire, 320, 300) // well out of sight of where it is fired
    m.clearSent()

    val shot = m.launch(ann, ProjectileType.NORMAL, 1f, 0f)
    m.tick(ProjectileEffects.MoveToldEvery)
    val toBob = m.sent(bob)
    assertTrue("Bob sees it fired", m.projectileEvents(toBob, ProjectileAction.SPAWN).exists(_.getProjectileId == shot.id))
    assertTrue("and fly", m.projectileEvents(toBob, ProjectileAction.MOVE).nonEmpty)
    assertTrue("Ann too, who fired it", m.projectileEvents(m.sent(ann), ProjectileAction.SPAWN).nonEmpty)
    assertTrue("Cat nothing", m.sent(cat).isEmpty)
  }

  @Test def aBlowIsToldToWhoeverSeesItLand(): Unit = ranged { m =>
    val ann = m.join(CharacterId.Wizard, 300, 300)
    val bob = m.join(CharacterId.Gladiator, 304, 300)
    val cat = m.join(CharacterId.Vampire, 310, 310)
    val dan = m.join(CharacterId.Hacker, 100, 100)
    m.clearSent()
    val health = bob.getHealth
    val shot = m.launch(ann, ProjectileType.NORMAL, 1f, 0f)
    m.tickUntilGone(shot)
    assertTrue("it struck", bob.getHealth < health)
    for (who <- Seq(ann, bob, cat)) {
      val got = m.sent(who)
      assertTrue(s"${who.getName} is told of the hit", m.projectileEvents(got, ProjectileAction.HIT).exists(_.getTargetId == bob.getId))
      assertEquals(s"and ${who.getName} of Bob's health", bob.getHealth, updates(got, bob).last.getHealth)
    }
    assertTrue("Dan, far off, nothing", m.sent(dan).isEmpty)
  }

  @Test def aKillIsToldWhereTheVictimFellAndToTheKillerWhereverTheyAre(): Unit = ranged { m =>
    val victim = m.join(CharacterId.Wizard, 300, 300)
    val witness = m.join(CharacterId.Gladiator, 310, 300)
    val killer = m.join(CharacterId.Vampire, 520, 80)   // out of sight: a burn's last bite
    val stranger = m.join(CharacterId.Hacker, 80, 520)
    m.clearSent()
    def kills(ps: Seq[Packet]) = ps.collect { case e: GameEventPacket if e.getEventType == GameEvent.KILL => e }

    victim.applyBurn(victim.getHealth * 2, 100, 100, killer.getId)
    victim.setLastBurnTick(0)
    m.instance.tickPlayers()
    assertTrue(victim.isDead)
    assertTrue("told as the tick ends, not before", kills(m.tcpSent(witness)).isEmpty)
    m.tick()
    // Whoever saw them fall, with the tick's datagram; the two it concerns by TCP, the killer out of
    // sight of it; and nobody else
    val seen = kills(m.udpSent(witness))
    assertEquals("whoever saw them fall", 1, seen.size)
    assertEquals((300, 300), (seen.head.getSpawnX.toInt, seen.head.getSpawnY.toInt))
    assertTrue("by datagram alone", kills(m.tcpSent(witness)).isEmpty)
    assertEquals("the victim, by TCP", 1, kills(m.tcpSent(victim)).size)
    assertTrue("and not by datagram too", kills(m.udpSent(victim)).isEmpty)
    val toKiller = kills(m.tcpSent(killer))
    assertEquals("the killer, out of sight of it, by TCP", 1, toKiller.size)
    assertEquals("with their count", 1, toKiller.head.getKills.toInt)
    assertTrue("and nobody else", kills(m.sent(stranger)).isEmpty)
    // ...and whoever lost that datagram hears the dead said again, dead
    assertEquals(0, updates(m.udpSent(witness) ++ { m.near.sayAgainEvery = 0; m.tick(); m.udpSent(witness) }, victim).last.getHealth)
  }

  @Test def aRespawnIsToldWhereTheyComeBackAndToThemselves(): Unit = ranged { m =>
    val ann = m.join(CharacterId.Wizard, 300, 300)
    val bob = m.join(CharacterId.Gladiator, 310, 300)
    m.clearSent()
    ann.setHealth(0)
    m.instance.respawn(ann.getId)
    val back = m.at(ann)
    m.tick()
    def respawns(ps: Seq[Packet]) = ps.collect { case e: GameEventPacket if e.getEventType == GameEvent.RESPAWN => e }
    val own = m.tcpSent(ann)
    assertEquals("the one who came back is told by TCP, wherever it was", 1, respawns(own).size)
    assertEquals(back, (respawns(own).head.getSpawnX.toInt, respawns(own).head.getSpawnY.toInt))
    val seesIt = Sight.sees(m.near.cellOf(bob.getId), Sight.cellOf(back._1, back._2))
    assertEquals("and whoever is in sight of where, with the datagram", seesIt, respawns(m.udpSent(bob)).nonEmpty)
    assertTrue(respawns(m.tcpSent(bob)).isEmpty)
  }

  @Test def aTrapsEndIsToldToItsOwnerWhereverTheyAre(): Unit = ranged { m =>
    val owner = m.join(CharacterId.Wizard, 300, 300)
    val walker = m.join(CharacterId.Gladiator, 302, 305)
    m.tick()
    m.clearSent()
    val trap = m.armedTrap(owner, 300, 305, TrapType.BEAR_TRAP)
    m.instance.broadcastTrap(trap, TrapAction.SPAWN)
    m.tick()
    assertEquals("on the ground, told to whoever is near", 1, m.trapEvents(m.tcpSent(walker), TrapAction.SPAWN).size)
    m.clearSent()

    // Its owner goes to the far side of the world, and someone steps on it
    m.putDown(owner, 80, 80)
    m.tick()
    m.clearSent()
    assertFalse(Sight.sees(m.near.cellOf(owner.getId), Sight.cellOf(300, 305)))
    assertTrue(m.step(walker, 301, 305))
    m.tick()
    val sprung = m.trapEvents(m.tcpSent(owner), TrapAction.TRIGGER)
    assertEquals("its owner hears it go off, out of sight of it", 1, sprung.size)
    assertEquals(trap.id, sprung.head.getTrapId)
    assertEquals("once", 1, m.trapEvents(m.tcpSent(walker), TrapAction.TRIGGER).size)
  }

  @Test def whatHasNoPlaceIsStillEveryones(): Unit = ranged { m =>
    // The clock has no place in the world: everyone is told, at once, as in a match
    val ann = m.join(CharacterId.Wizard, 100, 100)
    val bob = m.join(CharacterId.Gladiator, 500, 500)
    m.clearSent()
    m.instance.syncTimer()
    for (who <- Seq(ann, bob))
      assertTrue(m.tcpSent(who).exists { case e: GameEventPacket => e.getEventType == GameEvent.TIME_SYNC; case _ => false })
  }

  @Test def everythingSaidIsSentInTheOrderItWasSaid(): Unit = ranged { m =>
    val ann = m.join(CharacterId.Wizard, 300, 300)
    val bob = m.join(CharacterId.Gladiator, 305, 300)
    m.clearSent()
    // (His health different each time: each is his whole state, not a step)
    for (i <- 1 to 30) { bob.setHealth(i); m.instance.broadcastToInstance(m.instance.stateUpdate(bob)) }
    val got = updates(m.udpSent(ann), bob)
    assertEquals(30, got.size)
    assertEquals("in the order said", (1 to 30).toList, got.map(_.getHealth).toList)
    // ...and a tick with more than a datagram carries goes as few as carry it
    for (i <- 1 to 40) { bob.setHealth(40 + i); m.instance.broadcastToInstance(m.instance.stateUpdate(bob)) }
    m.instance.sendDatagrams()
    val datagrams = m.datagramsSent(ann)
    assertEquals(Seq(18, 18, 4), datagrams.map(_.size))
  }

  // ── Arriving ─────────────────────────────────────────────────────────────

  @Test def anArrivalIsToldTheirCellThenWhoAndWhatIsInSightOfIt(): Unit = ranged { m =>
    val bob = m.join(CharacterId.Gladiator, 310, 300)
    val cat = m.join(CharacterId.Vampire, 100, 500)
    val nearItem = new Item(9001, 305, 305, ItemType.Heart)
    val farItem = new Item(9002, 100, 100, ItemType.Heart)
    m.instance.itemManager.place(nearItem)
    m.instance.itemManager.place(farItem)
    val nearTrap = m.armedTrap(bob, 306, 300, TrapType.BEAR_TRAP)
    val farTrap = m.armedTrap(cat, 100, 495, TrapType.BEAR_TRAP)
    m.instance.world.setTile(302, 302, Tile.Fence)
    m.instance.broadcastTileUpdate(bob.getId, 302, 302, Tile.Fence.id)
    m.instance.world.setTile(110, 500, Tile.Fence)
    m.instance.broadcastTileUpdate(cat.getId, 110, 500, Tile.Fence.id)
    m.instance.killTracker.recordKill(bob.getId, cat.getId)
    m.instance.killTracker.recordKill(bob.getId, cat.getId)
    m.instance.killTracker.recordKill(cat.getId, bob.getId)
    m.tick()
    m.clearSent()

    val ann = m.join(CharacterId.Wizard, 300, 300)
    assertTrue("nothing until the tick's end", m.tcpSent(ann).isEmpty)
    m.instance.sendDatagrams()
    val tcp = m.tcpSent(ann)
    // Their cell first, then what it shows, all by TCP: a datagram lost here would hide a crowd
    val sight = sights(tcp)
    assertEquals(1, sight.size)
    assertSame("first of all", tcp.head, sight.head)
    val cell = Sight.cell(sight.head.getSpawnX, sight.head.getSpawnY)
    assertEquals(Sight.cellOf(300, 300), cell)
    assertEquals(cell, m.near.cellOf(ann.getId))

    val whoBob = joins(tcp, bob)
    assertEquals("who is near: a join", 1, whoBob.size)
    assertEquals((310, 300), (whoBob.head.getPosition.getX, whoBob.head.getPosition.getY))
    assertEquals(bob.getName, whoBob.head.getPlayerName)
    assertEquals(CharacterId.Gladiator.id, whoBob.head.getCharacterId)
    assertEquals("with their kills", 2, whoBob.head.getKills)
    assertEquals("and deaths so far", 1, whoBob.head.getDeaths)
    val howBob = updates(tcp, bob)
    assertEquals("and how they are: their state", 1, howBob.size)
    assertTrue("after the join", tcp.indexOf(howBob.head) > tcp.indexOf(whoBob.head))
    assertTrue("numbered after it", GameClientOrder.isNewer(howBob.head.getSequenceNumber, whoBob.head.getSequenceNumber))
    assertTrue("nobody out of sight", m.about(tcp, cat).isEmpty)

    val items = tcp.collect { case i: ItemPacket if i.getAction == ItemAction.SPAWN => i.getItemId }
    assertEquals("the item in sight, not the other", Seq(nearItem.id), items)
    assertEquals(Seq(nearTrap.id), m.trapEvents(tcp, TrapAction.SPAWN).map(_.getTrapId))
    val tiles = tcp.collect { case t: TileUpdatePacket => (t.getTileX, t.getTileY, t.getTileId) }
    assertEquals(Seq((302, 302, Tile.Fence.id)), tiles)
    assertTrue("and nothing of it by datagram", m.udpSent(ann).isEmpty)

    // Whoever is in sight of where they arrived is told who they are and how, with the tick's datagram
    val toBob = m.udpSent(bob)
    assertEquals(1, joins(toBob, ann).size)
    assertEquals((300, 300), (joins(toBob, ann).head.getPosition.getX, joins(toBob, ann).head.getPosition.getY))
    assertEquals(1, updates(toBob, ann).size)
    assertTrue("and nobody else", m.sent(cat).isEmpty)
    assertTrue("nobody is told of themselves", joins(tcp, ann).isEmpty && updates(tcp, ann).isEmpty)
  }

  @Test def aBotIsSeenAndToldNothing(): Unit = ranged { m =>
    val bot = m.join(CharacterId.Gladiator, 305, 300, id = new UUID(0L, 77L), connected = false)
    m.tick()
    val ann = m.join(CharacterId.Wizard, 300, 300)
    m.instance.sendDatagrams()
    assertEquals("Ann is told of the bot", 1, joins(m.tcpSent(ann), bot).size)
    assertEquals("the server has it in no cell: it hears nothing", Sight.Nowhere, m.near.cellOf(bot.getId))
  }

  // ── Coming into sight and going out of it ────────────────────────────────

  @Test def walkingBringsAStripIntoSightAndTheOtherIsToldOfTheWalker(): Unit = ranged { m =>
    val ann = m.join(CharacterId.Wizard, 200, 300)
    val bob = m.join(CharacterId.Gladiator, 300, 300) // out of Ann's sight, standing still
    m.tick()
    m.clearSent()
    assertFalse(Sight.sees(m.near.cellOf(ann.getId), Sight.cellOf(300, 300)))

    // Ann walks toward Bob. He hears of her once she steps into a cell his reaches: who she is, how
    // she is, then the step that brought her. She hears of him once the server has her in a cell
    // that reaches his, which holds a little behind her: her new cell by TCP, and who stands in the
    // strip it showed with the datagram
    var x = 200
    var bobKnows = false
    var annKnows = false
    while (!bobKnows || !annKnows) {
      x += 1
      assertTrue(m.step(ann, x, 300))
      val toBob = m.sent(bob)
      val toAnn = m.sent(ann)
      if (!bobKnows && Sight.sees(m.near.cellOf(bob.getId), Sight.cellOf(x, 300))) {
        bobKnows = true
        assertEquals(1, joins(toBob, ann).size)
        val hers = updates(toBob, ann)
        assertEquals("her state", 1, hers.size)
        assertEquals("then the step that brought her", Seq((x, 300)), m.steps(toBob, ann).map(s => (s.getPosition.getX, s.getPosition.getY)))
        assertTrue("the join first", toBob.indexOf(joins(toBob, ann).head) < toBob.indexOf(hers.head))
        assertTrue("the step last", toBob.indexOf(m.steps(toBob, ann).head) > toBob.indexOf(hers.head))
      } else if (!bobKnows) assertTrue(s"nothing of Ann at $x", m.about(toBob, ann).isEmpty)
      if (!annKnows && Sight.sees(m.near.cellOf(ann.getId), Sight.cellOf(300, 300))) {
        annKnows = true
        assertEquals("her new cell", 1, sights(toAnn).size)
        assertEquals(m.near.cellOf(ann.getId), Sight.cell(sights(toAnn).head.getSpawnX, sights(toAnn).head.getSpawnY))
        assertEquals("who Bob is", 1, joins(toAnn, bob).size)
        assertEquals("and how", 1, updates(toAnn, bob).size)
        assertEquals((300, 300), (updates(toAnn, bob).head.getPosition.getX, updates(toAnn, bob).head.getPosition.getY))
      } else if (!annKnows) assertTrue(s"nothing of Bob at $x", m.about(toAnn, bob).isEmpty)
    }

    // ...and from there every step, with nothing more said of who she is
    assertTrue(m.step(ann, x + 1, 300))
    val next = m.sent(bob)
    assertEquals(Seq((x + 1, 300)), m.placed(next, ann))
    assertTrue(joins(next, ann).isEmpty)
  }

  @Test def steppingOutOfSomeonesSightTellsThemSo(): Unit = ranged { m =>
    val bob = m.join(CharacterId.Gladiator, 300, 300)
    val ann = m.join(CharacterId.Wizard, 310, 300)
    m.tick()
    m.clearSent()
    val bobCell = m.near.cellOf(bob.getId)
    var x = 310
    var toBob = Seq.empty[Packet]
    while (Sight.sees(bobCell, Sight.cellOf(x, 300))) {
      assertTrue(gone(toBob, ann).isEmpty)
      x += 1
      assertTrue(m.step(ann, x, 300))
      toBob = m.sent(bob)
    }
    assertEquals("out of sight, said once", 1, gone(toBob, ann).size)
    assertTrue("and not the step that took her there", m.placed(toBob, ann).isEmpty)
    assertTrue(m.step(ann, x + 1, 300))
    assertTrue("nor anything after", m.sent(bob).isEmpty)
  }

  @Test def putDownFarAwayThePlayerIsSentTheirNewSurroundingsWholeAndTheOldAreToldTheyWent(): Unit = ranged { m =>
    val ann = m.join(CharacterId.Wizard, 100, 300)
    val bob = m.join(CharacterId.Gladiator, 110, 300)   // where she was
    val cat = m.join(CharacterId.Vampire, 505, 300)     // where she lands
    m.tick()
    m.clearSent()
    m.putDown(ann, 500, 300)
    m.instance.sendDatagrams()
    val tcp = m.tcpSent(ann)
    assertEquals(Sight.cellOf(500, 300), Sight.cell(sights(tcp).head.getSpawnX, sights(tcp).head.getSpawnY))
    val udp = m.udpSent(ann)
    assertEquals("who is there, all of it at once, with the datagram", 1, joins(udp, cat).size)
    assertEquals(1, updates(udp, cat).size)
    assertTrue("only an arrival's is by TCP", joins(tcp, cat).isEmpty)
    assertEquals("Bob is told she has gone from his sight", 1, gone(m.udpSent(bob), ann).size)
    val toCat = m.udpSent(cat)
    assertEquals("and Cat who has arrived in hers", 1, joins(toCat, ann).size)
    assertEquals(500, updates(toCat, ann).last.getPosition.getX)
  }

  @Test def whatLiesOnTheGroundComesWithTheCellThatShowsIt(): Unit = ranged { m =>
    val ann = m.join(CharacterId.Wizard, 200, 300)
    m.tick()
    m.clearSent()
    val item = new Item(9001, 300, 300, ItemType.Shield)
    m.instance.itemManager.place(item)
    def spawns(ps: Seq[Packet]) = ps.collect { case i: ItemPacket if i.getAction == ItemAction.SPAWN => i.getItemId }

    // Told of once, as her cell first reaches it, however long she then walks about in sight of it
    val there = m.walk(ann, 280, 300, ann)(ann.getId)
    assertEquals(Seq(item.id), spawns(there))
    val about = m.walk(ann, 270, 300, ann)(ann.getId) ++ m.walk(ann, 285, 300, ann)(ann.getId)
    assertTrue(spawns(about).isEmpty)
    // Gone out of sight of it and back: told again, since her client forgot it as it went
    val away = m.walk(ann, 200, 300, ann)(ann.getId)
    assertTrue(spawns(away).isEmpty)
    assertFalse(Sight.sees(m.near.cellOf(ann.getId), Sight.cellOf(300, 300)))
    val back = m.walk(ann, 280, 300, ann)(ann.getId)
    assertEquals(Seq(item.id), spawns(back))
  }

  @Test def aLeaverIsToldToWhoeverWasNear(): Unit = ranged { m =>
    val ann = m.join(CharacterId.Wizard, 300, 300)
    val bob = m.join(CharacterId.Gladiator, 310, 300)
    val cat = m.join(CharacterId.Vampire, 80, 80)
    m.tick()
    m.clearSent()
    m.instance.handler.removePlayer(ann.getId)
    m.tick()
    def left(ps: Seq[Packet]) = ps.collect { case l: PlayerLeavePacket => l.getPlayerId }
    assertEquals(Seq(ann.getId), left(m.tcpSent(bob)))
    assertTrue(left(m.tcpSent(cat)).isEmpty)
    // ...and a step of Bob's is told to nobody now
    assertTrue(m.step(bob, 311, 300))
    m.tick()
    assertTrue(m.sent(cat).isEmpty)
  }

  // ── A step is a step ─────────────────────────────────────────────────────

  @Test def aPlainStepIsToldInElevenBytesAndAnythingElseWhole(): Unit = ranged { m =>
    val ann = m.join(CharacterId.Wizard, 300, 300)
    val bob = m.join(CharacterId.Gladiator, 310, 300)
    m.tick()
    m.clearSent()

    // Walking, nothing else about her changing: each step a step, naming her by the world's number
    assertTrue(m.step(ann, 301, 300))
    val first = m.udpSent(bob)
    assertEquals("a step, not her state", Seq((301, 300)), m.steps(first, ann).map(s => (s.getPosition.getX, s.getPosition.getY)))
    assertTrue(updates(first, ann).isEmpty)
    val alias = m.near.aliasOf(ann.getId)
    assertTrue(s"her number: $alias", alias > 0 && alias != m.near.aliasOf(bob.getId))

    // Hurt, her next update is her whole state, and says so; then steps again
    ann.setHealth(ann.getHealth - 10)
    assertTrue(m.step(ann, 302, 300))
    val hurt = m.udpSent(bob)
    assertEquals("whole: her health changed", Seq(ann.getHealth), updates(hurt, ann).map(_.getHealth))
    assertEquals("carrying her number", alias, updates(hurt, ann).head.getAlias)
    assertTrue(m.steps(hurt, ann).isEmpty)
    assertTrue(m.step(ann, 303, 300))
    assertEquals(1, m.steps(m.udpSent(bob), ann).size)

    // With anything on her — a burn, a shield, a phase — every update is whole: a flag is a lease
    // each renews, or comes with how long it has left
    ann.applyBurn(5, 60000, 60000, bob.getId)
    for (x <- 304 to 306) {
      assertTrue(m.step(ann, x, 300))
      val got = m.udpSent(bob)
      assertEquals(s"whole while she burns, at $x", 1, updates(got, ann).size)
      assertTrue(m.steps(got, ann).isEmpty)
    }
    ann.clearBurn()
    assertTrue(m.step(ann, 307, 300))
    assertEquals("whole once more: the burn is off, which a step can't say", 1, updates(m.udpSent(bob), ann).size)
    assertTrue(m.step(ann, 308, 300))
    assertEquals(1, m.steps(m.udpSent(bob), ann).size)
  }

  @Test def everyFewStepsOneGoesWholeSoALostStateIsSoonMended(): Unit = ranged { m =>
    val ann = m.join(CharacterId.Wizard, 300, 300)
    val bob = m.join(CharacterId.Gladiator, 310, 300)
    m.tick()
    m.clearSent()
    val kinds = for (i <- 1 to 3 * Nearby.WholeEvery) yield {
      assertTrue(m.step(ann, 300, 300 + i))
      val got = m.udpSent(bob)
      assertEquals(1, m.placed(got, ann).size)
      updates(got, ann).nonEmpty
    }
    assertEquals(s"one whole in every ${Nearby.WholeEvery}: $kinds", 3, kinds.count(identity))
    assertTrue("never more than that many steps apart", kinds.sliding(Nearby.WholeEvery).forall(_.exists(identity)))
  }

  @Test def stepsFitACrowdsTickIntoOneDatagram(): Unit = ranged { m =>
    // Sixty walkers in sight of one watcher, each a step in the same tick: a datagram, where their
    // states would be four
    val watcher = m.join(CharacterId.Wizard, 300, 300)
    val crowd = for (i <- 0 until 60) yield m.join(CharacterId.Gladiator, 280 + (i % 10) * 2, 290 + (i / 10) * 2)
    m.tick()
    m.clearSent()
    for (p <- crowd) { val (x, y) = m.at(p); assertTrue(m.step(p, x + 1, y)) }
    m.instance.sendDatagrams()
    val datagrams = m.datagramsSent(watcher)
    assertEquals("one datagram", 1, datagrams.size)
    assertEquals("with every one of their steps", 60, datagrams.head.count(_.isInstanceOf[PlayerStepPacket]))
  }

  @Test def aProjectileFlyingStraightIsToldEveryThirdTick(): Unit = ranged { m =>
    val ann = m.join(CharacterId.Wizard, 200, 300)
    val bob = m.join(CharacterId.Gladiator, 215, 290)
    m.tick()
    m.clearSent()
    val shot = m.launch(ann, ProjectileType.NORMAL, 1f, 0f)
    val told = for (tick <- 1 to 9) yield {
      m.tick()
      m.projectileEvents(m.sent(bob), ProjectileAction.MOVE).filter(_.getProjectileId == shot.id)
    }
    assertEquals(s"a MOVE every ${ProjectileEffects.MoveToldEvery} ticks: ${told.map(_.size)}",
      Seq(0, 0, 1, 0, 0, 1, 0, 0, 1), told.map(_.size))
    // Each says where it is at the end of its tick, and which tick: a client flies it on from there
    val moves = told.flatten
    assertEquals(Seq(3, 3), moves.sliding(2).map(p => p(1).getTick - p(0).getTick).toSeq)
    assertTrue("further along each time", moves.map(_.getX).sliding(2).forall(p => p(1) > p(0)))
    // ...and its end is told the tick it comes, whenever that is
    m.tickUntilGone(shot)
    assertTrue(m.projectileEvents(m.sent(bob), ProjectileAction.DESPAWN).exists(_.getProjectileId == shot.id))
  }

  @Test def aBounceIsToldTheTickItTurns(): Unit = Sim() { clock =>
    // A shot that bounces down a corridor a cell wide: every turn is told the tick it comes, third
    // tick or not, since no client could fly it round a corner it wasn't told of
    val bouncing = RosterAttack.all.find(_.defn.ricochetCount > 0).get
    val w = WorldData.createEmpty(600, 600)
    for (x <- 195 to 280) { w.setTile(x, 299, Tile.Wall); w.setTile(x, 301, Tile.Wall) }
    val m = new SimMatch(clock, w, respawns = false, byRange = true)
    m.instance.nearby.sayAgainEvery = Long.MaxValue
    val shooter = m.join(bouncing.character.id, 200, 300)
    val watcher = m.join(CharacterId.Gladiator, 210, 310)
    m.tick()
    m.clearSent()
    val h = Math.sqrt(0.5).toFloat
    val shot = m.launch(shooter, bouncing.projectileType, h, h)
    var heading = Math.signum(shot.dy)
    var turns = 0
    var toldAtOnce = 0
    var ticks = 0
    var silent = 0
    while (m.instance.projectileManager.getProjectile(shot.id) != null && ticks < 200) {
      m.tick()
      ticks += 1
      val moves = m.projectileEvents(m.sent(watcher), ProjectileAction.MOVE).filter(_.getProjectileId == shot.id)
      if (m.instance.projectileManager.getProjectile(shot.id) != null) {
        if (Math.signum(shot.dy) != heading) {
          heading = Math.signum(shot.dy)
          turns += 1
          if (moves.nonEmpty && Math.signum(moves.last.getDy) == heading) toldAtOnce += 1
        }
        if (moves.isEmpty) silent += 1
        assertTrue(s"never more than ${ProjectileEffects.MoveToldEvery} ticks without word", moves.nonEmpty || silent < ProjectileEffects.MoveToldEvery)
        if (moves.nonEmpty) silent = 0
      }
    }
    assertTrue(s"it bounced ($turns turns)", turns >= 1)
    assertEquals("every turn told the tick it came", turns, toldAtOnce)
  }

  @Test def aMatchIsToldEveryStepWholeAndEveryTickOfAShot(): Unit = {
    // None of this is a match's: everyone hears everything, each update whole, a MOVE every tick
    val m = new TestMatch(WorldData.createEmpty(200, 200))
    val ann = m.join(CharacterId.Wizard, 20, 20)
    val bob = m.join(CharacterId.Gladiator, 150, 150)
    m.clearSent()
    assertFalse(m.instance.toldByRange)
    m.instance.broadcastToInstance(m.instance.stateUpdate(ann))
    m.instance.broadcastToInstance(m.instance.stateUpdate(ann))
    val got = m.udpSent(bob)
    assertEquals("across the map, and whole each time", 2, updates(got, ann).size)
    assertFalse(got.exists(_.isInstanceOf[PlayerStepPacket]))
    val shot = m.launch(ann, ProjectileType.NORMAL, 1f, 0f)
    m.tick(4)
    assertEquals(4, m.projectileEvents(m.udpSent(bob), ProjectileAction.MOVE).count(_.getProjectileId == shot.id))
  }

  // ── Said again ───────────────────────────────────────────────────────────

  @Test def everyoneIsSaidAgainToWhoeverIsInSight(): Unit = ranged { m =>
    val clock = m.clock
    m.near.sayAgainEvery = Nearby.SayAgainMs
    val ann = m.join(CharacterId.Wizard, 300, 300)
    // Bob's id is the test's: his first saying comes SayAgainMs less floorMod(id.hashCode, SayAgainMs)
    // after he is first placed (Nearby: who arrive together aren't all said on one tick), 1,250ms with
    // this one. A random id put it later than 2,430ms in one run in 36 (a phase under 70), and then his
    // fourth (they come every 2,520ms, the first tick 2,500 on) fell past the ten seconds: three
    // sayings, and the test failed
    val bob = m.join(CharacterId.Gladiator, 310, 300, id = UUID.fromString("b0b0b0b0-0000-4000-8000-0000000006f6"))
    val cat = m.join(CharacterId.Vampire, 80, 80)
    m.tick()
    m.clearSent()
    // Nobody moves or does anything for ten seconds: each is still said, every SayAgainMs
    var toAnn = Seq.empty[Packet]
    var toCat = Seq.empty[Packet]
    for (_ <- 0 until 10000 / 30) {
      clock.advance(30)
      m.tick()
      toAnn ++= m.sent(ann)
      toCat ++= m.sent(cat)
    }
    val states = updates(toAnn, bob)
    assertEquals(s"how Bob is, every ${Nearby.SayAgainMs}ms", 10000 / Nearby.SayAgainMs, states.size)
    assertEquals("and who he is every other time", states.size / 2, joins(toAnn, bob).size)
    assertTrue("nothing of herself", m.about(toAnn, ann).isEmpty)
    assertTrue("and nothing to anyone out of sight", toCat.isEmpty)
    // The dead are said too: their client says nothing for them
    bob.setHealth(0)
    clock.advance(Nearby.SayAgainMs)
    m.tick()
    assertEquals(0, updates(m.sent(ann), bob).last.getHealth)
  }

  // ── Everyone knows exactly what is in their sight ────────────────────────

  /**
   * What a client makes of what it is sent, by the rules the real one keeps (client/game
   * `InSight`): told its cell, it forgets whoever and whatever that no longer reaches; a join or
   * an update newer than the last word on a player shows them; an OUT_OF_SIGHT or a leave takes
   * them away.
   */
  private class ModelClient(me: UUID) {
    var cell: Int = Sight.Nowhere
    val players = mutable.Map[UUID, (Int, Int)]()
    private val newest = mutable.Map[UUID, Int]()
    private val aliases = mutable.Map[Int, UUID]()
    val items = mutable.Map[Int, (Int, Int)]()
    val traps = mutable.Map[Int, (Int, Int, UUID)]()
    val tiles = mutable.Map[(Int, Int), Int]()

    private def newer(id: UUID, seq: Int): Boolean =
      if (newest.get(id).exists(last => !GameClientOrder.isNewer(seq, last))) false
      else { newest(id) = seq; true }

    def take(p: Packet): Unit = p match {
      case e: GameEventPacket if e.getEventType == GameEvent.SIGHT =>
        cell = Sight.cell(e.getSpawnX, e.getSpawnY)
        players.filterInPlace { case (_, (x, y)) => Sight.sees(cell, Sight.cellOf(x, y)) }
        items.filterInPlace { case (_, (x, y)) => Sight.sees(cell, Sight.cellOf(x, y)) }
        traps.filterInPlace { case (_, (x, y, owner)) => owner == me || Sight.sees(cell, Sight.cellOf(x, y)) }
        tiles.filterInPlace { case ((x, y), _) => Sight.sees(cell, Sight.cellOf(x, y)) }
      case e: GameEventPacket if e.getEventType == GameEvent.OUT_OF_SIGHT =>
        if (newer(e.getPlayerId, e.getSequenceNumber)) players.remove(e.getPlayerId)
      case e: GameEventPacket if e.getEventType == GameEvent.RESPAWN =>
        if (e.getPlayerId != me && newer(e.getPlayerId, e.getSequenceNumber) && players.contains(e.getPlayerId))
          players(e.getPlayerId) = (e.getSpawnX.toInt, e.getSpawnY.toInt)
      case j: PlayerJoinPacket if j.getPlayerId != me =>
        if (newer(j.getPlayerId, j.getSequenceNumber)) players(j.getPlayerId) = (j.getPosition.getX, j.getPosition.getY)
      case u: PlayerUpdatePacket if u.getPlayerId != me =>
        aliases(u.getAlias) = u.getPlayerId
        if (newer(u.getPlayerId, u.getSequenceNumber)) players(u.getPlayerId) = (u.getPosition.getX, u.getPosition.getY)
      // A step moves someone in sight, named by the number their last whole update gave
      case s: PlayerStepPacket =>
        for (id <- aliases.get(s.getAlias) if players.contains(id) && newer(id, s.getSequenceNumber))
          players(id) = (s.getPosition.getX, s.getPosition.getY)
      case l: PlayerLeavePacket => if (newer(l.getPlayerId, l.getSequenceNumber)) players.remove(l.getPlayerId)
      case i: ItemPacket if i.getAction == ItemAction.SPAWN => items(i.getItemId) = (i.getX, i.getY)
      case i: ItemPacket if i.getAction == ItemAction.PICKUP => items.remove(i.getItemId)
      case t: TrapPacket if t.getAction == TrapAction.SPAWN => traps(t.getTrapId) = (t.getX, t.getY, t.getPlayerId)
      case t: TrapPacket if t.getAction == TrapAction.TRIGGER || t.getAction == TrapAction.REMOVE => traps.remove(t.getTrapId)
      case t: TileUpdatePacket => tiles((t.getTileX, t.getTileY)) = t.getTileId
      case _ =>
    }
  }

  /** The fuzz's world: open ground, and in the middle of it a zone's gate (design/mmo.md, *Crossing*),
    * a step onto whose pad from off it takes the player out of this world, and through which some arrive. */
  private val gate = Gate("north", "wildwood", "south", padX = 295, padY = 295, padWidth = 10, padHeight = 10,
    arriveX = 312, arriveY = 300)
  private def gatedWorld: WorldData = {
    val base = WorldData.createEmpty(600, 600)
    new WorldData("A zone", 600, 600, base.tiles, base.spawnPoints, "sky", Nil, Seq(gate))
  }

  @Test def afterEveryTickEveryoneKnowsExactlyWhoAndWhatIsInTheirSight(): Unit = {
    var crossings = 0
    var crossedIn = 0
    var moves = 0
    for (seed <- 1L to 6L) {
      val rng = new scala.util.Random(seed)
      ranged(gatedWorld) { m =>
      m.near.sayAgainEvery = Nearby.SayAgainMs
      // Crossing out is leaving this world as a leaver does (the zone's rules note who, as its server
      // would); crossing in is an arrival at the gate, carrying what they had. Moved out with the zone (its
      // server draining) is the same, by no gate
      val crossedOut = mutable.Buffer[UUID]()
      val movedOut = mutable.Buffer[UUID]()
      m.instance.zone = new com.gridgame.server.game.ZoneRules {
        def shut(zone: String): Byte = 0
        def crossed(player: Player, g: Gate, carried: com.gridgame.server.game.Carried): Unit = crossedOut.synchronized(crossedOut += player.getId)
        def moved(player: Player, carried: com.gridgame.server.game.Carried): Unit = movedOut.synchronized(movedOut += player.getId)
        def killedFromAfar(killerId: UUID, victimId: UUID, victimCharacter: Byte): Unit = ()
      }
      val everyone = mutable.Buffer[Player]()
      // Two clients a player: one reads TCP before the tick's datagram, the other after
      val tcpFirst = mutable.Map[UUID, ModelClient]()
      val udpFirst = mutable.Map[UUID, ModelClient]()
      var nextItem = 20000
      def somewhere(): (Int, Int) = (200 + rng.nextInt(200), 200 + rng.nextInt(200))
      def arrive(): Unit = {
        val p =
          if (rng.nextInt(3) == 0) {
            // Through the gate, standing where its arrivals do, carrying what they had
            crossedIn += 1
            m.arrive(CharacterId.Gladiator, new Position(gate.arriveX, gate.arriveY),
              com.gridgame.server.game.Carried(CharacterId.Gladiator.id, health = 40 + rng.nextInt(40), kills = rng.nextInt(5)))
          } else {
            val (x, y) = somewhere()
            m.join(CharacterId.Gladiator, x, y)
          }
        everyone += p
        tcpFirst(p.getId) = new ModelClient(p.getId)
        udpFirst(p.getId) = new ModelClient(p.getId)
      }
      for (_ <- 0 until 12) arrive()

      val log = mutable.Buffer[String]()
      /** A step of `p` to (tx, ty): taken or not, and if it went onto the gate's pad from off it, through:
        * out of this world, the cut said to them alone, gone from everyone's models as a leaver is. */
      def stepTo(p: Player, tx: Int, ty: Int): Unit = {
        val (x, y) = m.at(p)
        val ok = m.step(p, tx, ty)
        log += s"step ${p.getId.toString.take(4)} ($x,$y)->($tx,$ty) $ok"
        if (!m.instance.registry.contains(p.getId)) {
          assertTrue(s"seed $seed: ${p.getId} gone only through the gate", gate.onPad(tx, ty) && !gate.onPad(x, y))
          assertTrue(crossedOut.synchronized(crossedOut.contains(p.getId)))
          val cut = m.tcpSent(p).collect { case e: GameEventPacket if e.getEventType == GameEvent.CROSSING => e.getRank }
          assertEquals(s"seed $seed: the cut, once", Seq(CrossingWord.GOING), cut)
          everyone -= p
          tcpFirst.remove(p.getId)
          udpFirst.remove(p.getId)
          crossings += 1
          log += s"crossed ${p.getId.toString.take(4)}"
        }
      }
      for (step <- 0 until 700) {
        log += s"TICK $step"
        // Between two ticks: steps, the odd jump across the world, arrivals and leavers, things
        // put down and picked up
        // (Never so few, crossers gone, that there is nobody to move)
        if (everyone.size < 4) arrive()
        for (_ <- 0 until 1 + rng.nextInt(6)) rng.nextInt(100) match {
          case r if r < 70 =>
            val p = everyone(rng.nextInt(everyone.size))
            val (x, y) = m.at(p)
            // Mostly on the way they were going: far enough to cross cells
            val dx = if (rng.nextInt(4) == 0) rng.nextInt(3) - 1 else Integer.signum(p.getId.hashCode % 3)
            val dy = if (rng.nextInt(4) == 0) rng.nextInt(3) - 1 else Integer.signum((p.getId.hashCode >> 4) % 3)
            val (tx, ty) = (Math.max(1, Math.min(598, x + dx)), Math.max(1, Math.min(598, y + dy)))
            if (m.instance.world.isWalkable(tx, ty)) stepTo(p, tx, ty)
          case r if r < 76 =>
            val p = everyone(rng.nextInt(everyone.size))
            if (rng.nextInt(16) == 0) {
              // Up to the gate and a step onto its pad, as a player walking out of the zone goes (the
              // players' own drifts, which their ids pick, take few of them through it)
              val y = gate.padY + rng.nextInt(gate.padHeight)
              log += s"to the gate ${p.getId.toString.take(4)} ${m.at(p)}->(${gate.padX - 1},$y)"
              m.putDown(p, gate.padX - 1, y)
              stepTo(p, gate.padX, y)
            } else {
              val (x, y) = somewhere()
              if (m.instance.world.isWalkable(x, y)) { log += s"put ${p.getId.toString.take(4)} ${m.at(p)}->($x,$y)"; m.putDown(p, x, y) }
            }
          case r if r < 79 => if (everyone.size < 20) arrive()
          case r if r < 81 =>
            if (everyone.size > 6) {
              val p = everyone.remove(rng.nextInt(everyone.size))
              if (rng.nextBoolean()) {
                log += s"leave ${p.getId.toString.take(4)} ${m.at(p)}"
                m.instance.handler.removePlayer(p.getId)
              } else {
                // Moved out with the zone, its server draining: as a leaver to everyone else, the cut said
                // to them alone and once
                log += s"moved ${p.getId.toString.take(4)} ${m.at(p)}"
                assertTrue(s"seed $seed: moved", m.instance.moveOut(p, "citadel"))
                assertFalse(s"seed $seed: moved once", m.instance.moveOut(p, "citadel"))
                assertFalse(m.instance.registry.contains(p.getId))
                assertTrue(movedOut.synchronized(movedOut.contains(p.getId)))
                val cut = m.tcpSent(p).collect { case e: GameEventPacket if e.getEventType == GameEvent.CROSSING => e.getRank }
                assertEquals(s"seed $seed: the cut, once", Seq(CrossingWord.GOING), cut)
                moves += 1
              }
              tcpFirst.remove(p.getId)
              udpFirst.remove(p.getId)
            }
          case r if r < 88 =>
            // An item, said before it is on the ground, as the spawner says it
            val (x, y) = somewhere()
            nextItem += 1
            val item = new Item(nextItem, x, y, ItemType.Heart)
            m.instance.broadcastToInstance(new ItemPacket(m.server.outbox.nextSeq(), new UUID(0L, 0L), x, y, item.itemType.id, item.id, ItemAction.SPAWN))
            m.instance.itemManager.place(item)
          case r if r < 94 =>
            val p = everyone(rng.nextInt(everyone.size))
            val (x, y) = m.at(p)
            val (tx, ty) = (x + rng.nextInt(5) - 2, y + rng.nextInt(5) - 2)
            if (m.instance.trapManager.trapAt(tx, ty) == null) {
              val placed = m.instance.trapManager.place(p.getId, 0, tx, ty, TrapType.BEAR_TRAP, com.gridgame.common.GameClock.now())
              if (placed != null) {
                placed.removed.foreach(m.instance.broadcastTrap(_, TrapAction.REMOVE))
                m.instance.broadcastTrap(placed.trap, TrapAction.SPAWN)
              }
            }
          case _ =>
            val p = everyone(rng.nextInt(everyone.size))
            val (x, y) = m.at(p)
            val (tx, ty) = (x + rng.nextInt(7) - 3, y + rng.nextInt(7) - 3)
            if (m.instance.world.isWalkable(tx, ty) && !everyone.exists(o => m.at(o) == ((tx, ty))) &&
                m.instance.world.setTile(tx, ty, Tile.Fence))
              m.instance.broadcastTileUpdate(p.getId, tx, ty, Tile.Fence.id)
        }
        m.tick()

        for (p <- everyone) {
          val tcp = m.tcpSent(p)
          val udp = m.datagramsSent(p).flatten
          tcp.foreach(tcpFirst(p.getId).take); udp.foreach(tcpFirst(p.getId).take)
          udp.foreach(udpFirst(p.getId).take); tcp.foreach(udpFirst(p.getId).take)
        }
        for (p <- everyone; (order, client) <- Seq("TCP first" -> tcpFirst(p.getId), "the datagram first" -> udpFirst(p.getId))) {
          def where = s"seed $seed, tick $step, ${p.getId.toString.take(4)} at ${m.at(p)} reading $order, after ${log.takeRight(14).mkString(" | ")}"
          val cell = m.near.cellOf(p.getId)
          assertEquals(s"$where: the cell the server has them in", cell, client.cell)
          def inSight(x: Int, y: Int) = Sight.sees(cell, Sight.cellOf(x, y))
          val shouldSee = everyone.filter(o => (o ne p) && inSight(o.getPosition.getX, o.getPosition.getY)).map(o => o.getId -> m.at(o)).toMap
          assertEquals(s"$where: who is in sight, and where", shouldSee, client.players.toMap)
          val items = m.instance.itemManager.getAll.filter(i => inSight(i.x, i.y)).map(i => i.id -> ((i.x, i.y))).toMap
          assertEquals(s"$where: the items", items, client.items.toMap)
          val traps = m.instance.trapManager.getAll.filter(t => t.ownerId == p.getId || inSight(t.x, t.y)).map(_.id).toSet
          assertEquals(s"$where: the traps", traps, client.traps.keySet.toSet)
          val tiles = mutable.Map[(Int, Int), Int]()
          m.instance.modifiedTiles.forEach((at, id) => if (inSight(at._1, at._2)) tiles(at) = id)
          assertEquals(s"$where: the fences", tiles.toMap, client.tiles.toMap)
        }
      }
      }
    }
    println(s"Crossings out $crossings, in $crossedIn; moved out with the zone $moves")
    assertTrue(s"crossings out ($crossings) and in ($crossedIn) among the moves", crossings >= 6 && crossedIn >= 6)
    assertTrue(s"players moved out with the zone ($moves) among the leavers", moves >= 6)
  }

  @Test def itCostsWhatIsNearNotTheWorld(): Unit = ranged { m =>
    // Forty players in four camps out of sight of each other, everyone stepping: each step goes to
    // their own camp, a quarter of what telling everyone would send
    val camps = Seq((100, 100), (100, 500), (500, 100), (500, 500))
    val players = for ((cx, cy) <- camps; i <- 0 until 10) yield m.join(CharacterId.Gladiator, cx + i, cy)
    m.tick()
    m.clearSent()
    val said0 = m.near.saidCount
    val told0 = m.near.toldCount
    for (round <- 1 to 5; p <- players) {
      val (x, y) = m.at(p)
      assertTrue(m.step(p, x, y + (if (round % 2 == 1) 1 else -1)))
    }
    m.tick()
    val said = m.near.saidCount - said0
    val told = m.near.toldCount - told0
    assertEquals("a packet a step", 200L, said)
    assertEquals("each to the nine others of its camp", 200L * 9, told)
  }
}

/** The client's rule for which of two of the server's packets is the newer (GameClient.isNewer),
  * for a model of it here, where the client's classes are not. */
private object GameClientOrder {
  def isNewer(seq: Int, last: Int): Boolean = seq != last && ((seq - last) & 0x7FFFFFFF) < 0x40000000
}
