package com.gridgame.server

import com.gridgame.common.Constants
import com.gridgame.common.model._
import com.gridgame.common.protocol._
import com.gridgame.server.cluster.ZoneSpec
import com.gridgame.server.game.{Carried, MobState, ZoneRules}
import org.junit.Assert._
import org.junit.Test

import java.util.UUID
import scala.collection.mutable

/**
 * The MMO's escorts as a zone's server plays them (design/mmo.md, *Escorts*; server/game `Escorts`), on a
 * clock of the test's own: a traveller picked up from where they wait walks with whoever took them, a
 * player of the match nobody plays, and with one player in the world at a time (refused to anyone else
 * while someone has them, here or as the central server says; free the moment they fall, are given up or
 * their player leaves; the zone's players told whether they are out; the central server told as a take
 * begins and an escort ends, and a take it calls off undone); follows them, and is put down beside them
 * when left far behind; sets upon whatever mob sets upon either, their kills their player's; struck by a
 * mob's blow and by any player's but their own player's, and whoever strikes them in a town wanted for
 * it; killed, by a mob or by a player, the escort failed and no longer their player's, scoring nobody
 * anything, and taken afresh by whoever reaches where they waited; falls with their player and comes back with them; is home, and the escort done and
 * paid, as they are brought into their own town; goes through a gate with their player, their fight
 * keeping them both off it; and goes with a player who gives the escort up or leaves.
 */
class EscortsTest {
  private val Size = 260
  // Where the travellers wait, and the zone's first giver (whose quest is to kill the camp's rats)
  private val Nx = 20
  private val Ny = 20
  private val Bx = 40
  private val By = 20
  private val Ax = 30
  private val Ay = 40
  // A camp of rats, further than anyone is told of a mob from the travellers
  private val Cx = 160
  private val Cy = 160
  // Nessa's home, the Necropolis's town: a region of the test's own, too small for any townsfolk
  private val Hx = 60
  private val Hy = 200
  private val Hr = 8
  // The Citadel's town round where the travellers wait, big enough for a town's people to settle in and
  // keep its peace: only for a case that asks for it
  private val Tx = 45
  private val Ty = 45
  private val Tr = 40

  private def escortOf(key: String): QuestDef = QuestDef.all.find(q => q.isEscort && q.giver.key == key).get
  private val Nessa = escortOf("nessa")
  private val Brand = escortOf("brand")
  private val Rats = QuestDef.get(0)

  private def map(gates: Seq[Gate] = Nil, home: String = "The Necropolis", town: Boolean = false): WorldData = {
    val tiles = Array.fill[Tile](Size, Size)(Tile.Grass)
    new WorldData("escorts", Size, Size, tiles, Seq(new Position(8, 8)), "sky",
      Seq(Region(home, "night", Hx, Hy, Hr)) ++ (if (town) Seq(Region("The Citadel", "sky", Tx, Ty, Tr)) else Nil), gates, null,
      Seq(Camp(Cx, Cy, 6, "GiantRat", 3)), Seq(Npc("nessa", Nx, Ny), Npc("brand", Bx, By), Npc("aldric", Ax, Ay)))
  }

  private def zone(clock: com.gridgame.common.GameClock.Manual, on: WorldData = map()): SimMatch = {
    val m = new SimMatch(clock, on, persistent = true)
    m.instance.mobRandom = new java.util.Random(7)
    m.instance.townRandom = new java.util.Random(7)
    m
  }

  private var seq = 0
  private def ask(m: TestMatch, p: Player, action: Byte, q: QuestDef): Seq[QuestPacket] = {
    seq += 1
    m.instance.handler.processPacket(PacketSerializer.deserialize(new QuestPacket(seq, p.getId, action, q.id).serialize()), null, null)
    quests(m, p)
  }
  private def quests(m: TestMatch, p: Player): Seq[QuestPacket] = m.tcpSent(p).collect { case q: QuestPacket => q }
  private def log(m: TestMatch, p: Player): QuestLog = m.instance.questLogOf(p.getId)
  private def at(p: Player, x: Int, y: Int): Unit = p.setPosition(new Position(x, y))
  private def cells(a: Player, b: Player): Double =
    Math.hypot(a.getPosition.getX - b.getPosition.getX, a.getPosition.getY - b.getPosition.getY)
  private def mobs(m: SimMatch): Seq[MobState] = m.instance.mobCamps.flatMap(_.mobs).toSeq

  /** What `p` was told of `q`: its state, its kills, what changed, and whose id walks with them. */
  private def said(packets: Seq[QuestPacket], q: QuestDef): Seq[(Byte, Int, Byte)] =
    packets.collect { case s if s.getAction == QuestAction.STATE && s.getQuest == q.id => (s.getState, s.getProgress, s.getWord) }
  private def escortIds(packets: Seq[QuestPacket], q: QuestDef): Seq[UUID] =
    packets.collect { case s if s.getAction == QuestAction.STATE && s.getQuest == q.id => s.getEscortId }
  private def refusals(packets: Seq[QuestPacket]): Seq[Byte] = packets.collect { case r if r.getAction == QuestAction.REFUSED => r.getWord }

  /** `p` picks Nessa up, standing by her: who walks with them now. */
  private def pickUp(m: SimMatch, p: Player, q: QuestDef = Nessa, x: Int = Nx + 2, y: Int = Ny): Player = {
    at(p, x, y)
    ask(m, p, QuestAction.ACCEPT, q)
    val e = m.instance.escortOf(p.getId)
    assertNotNull(s"${q.giver.name} walks with them", e)
    e
  }

  /** `victim` struck down by a rat's nip from beside them, at one health. */
  private def nipped(m: SimMatch, victim: Player): Player = {
    val rat = mobs(m).find(!_.player.isDead).get.player
    val v = victim.getPosition
    rat.setPosition(new Position(v.getX + 2, v.getY))
    victim.setHealth(1)
    m.launch(rat, ProjectileType.MOB_NIP, -1f, 0f)
    var ticks = 0
    while (!victim.isDead && ticks < 20) { m.tick(); ticks += 1 }
    assertTrue(s"${victim.getName} was struck down", victim.isDead)
    rat
  }

  @Test def aTravellerWalksWithWhoeverTakesThemFromWhereTheyWaited(): Unit = Sim() { clock =>
    val m = zone(clock)
    val p = m.join(CharacterId.Wizard, Nx + 2, Ny)
    val other = m.join(CharacterId.Spaceman, Nx + 3, Ny + 1)
    m.clearSent()
    val heard = ask(m, p, QuestAction.ACCEPT, Nessa)
    assertEquals("taken, walking with them, just now", Seq((QuestState.Active, Escort.With, QuestChange.ACCEPTED)), said(heard, Nessa))
    val nessa = m.instance.escortOf(p.getId)
    assertNotNull(nessa)
    assertEquals("their client told the id she goes by here", Seq(nessa.getId), escortIds(heard, Nessa))
    // A player of the match nobody plays: a traveller's id, saying who she is, wearing her look, three times as tough
    assertTrue(Escort.is(nessa.getId))
    assertSame(Nessa.giver, Escort.whoIs(nessa.getId))
    assertEquals(Nessa.giver.look.id, nessa.getCharacterId)
    assertEquals(CharacterDef.get(Nessa.giver.look).maxHealth * Escort.HealthTimes, nessa.getMaxHealth)
    assertEquals("whole", nessa.getMaxHealth, nessa.getHealth)
    assertSame("in the match", nessa, m.instance.registry.get(nessa.getId))
    assertEquals("where she waited", new Position(Nx, Ny), nessa.getPosition)
    // Nobody counts her as a player, and nobody else hears of the quest; but whoever is near is told she
    // is there, as of anyone
    assertEquals(2, m.instance.playerCount)
    val toOther = m.tcpSent(other)
    assertTrue(toOther.collect { case q: QuestPacket => q }.isEmpty)
    assertTrue("told who she is", toOther.exists { case j: PlayerJoinPacket => j.getPlayerId == nessa.getId; case _ => false })
    // One player in the world has her at a time: nobody else takes her while she walks with them
    at(other, Nx + 2, Ny + 1)
    assertEquals(Seq(QuestRefusal.TAKEN), refusals(ask(m, other, QuestAction.ACCEPT, Nessa)))
    assertNull(m.instance.escortOf(other.getId))
    assertEquals(QuestState.None, log(m, other).state(Nessa.id))
    assertEquals(2, m.instance.playerCount)
    // Asked again, she walks with them already
    assertEquals(Seq(QuestRefusal.ALREADY), refusals(ask(m, p, QuestAction.ACCEPT, Nessa)))
    assertSame(nessa, m.instance.escortOf(p.getId))
  }

  @Test def nobodyTakesATravellerFromFurtherOffThanATalkNorFromAnotherZoneNorDead(): Unit = Sim() { clock =>
    val m = zone(clock)
    val reach = Math.floor(Quest.TalkCells + Quest.TalkSlackCells).toInt
    val p = m.join(CharacterId.Wizard, Nx + reach + 1, Ny)
    assertEquals("a cell too far", Seq(QuestRefusal.TOO_FAR), refusals(ask(m, p, QuestAction.ACCEPT, Nessa)))
    assertNull(m.instance.escortOf(p.getId))
    // Someone of another zone's (Marina waits in the Colony)
    val marina = escortOf("marina")
    assertEquals(Seq(QuestRefusal.TOO_FAR), refusals(ask(m, p, QuestAction.ACCEPT, marina)))
    at(p, Nx + reach, Ny)
    p.setHealth(0)
    assertEquals(Seq(QuestRefusal.DEAD), refusals(ask(m, p, QuestAction.ACCEPT, Nessa)))
    p.setHealth(p.getMaxHealth)
    assertEquals("and at the last cell that isn't too far, taken", Seq((QuestState.Active, Escort.With, QuestChange.ACCEPTED)),
      said(ask(m, p, QuestAction.ACCEPT, Nessa), Nessa))
    // Never handed in: brought home
    assertEquals(Seq(QuestRefusal.UNKNOWN), refusals(ask(m, p, QuestAction.TURN_IN, Nessa)))
  }

  @Test def oneTravellerWalksWithAPlayerAtATime(): Unit = Sim() { clock =>
    val m = zone(clock)
    val p = m.join(CharacterId.Wizard, Nx + 2, Ny)
    val nessa = pickUp(m, p)
    at(p, Bx + 2, By)
    assertEquals("Brand waits while Nessa walks with them", Seq(QuestRefusal.ESCORTING), refusals(ask(m, p, QuestAction.ACCEPT, Brand)))
    assertEquals(QuestState.None, log(m, p).state(Brand.id))
    assertSame(nessa, m.instance.escortOf(p.getId))
  }

  @Test def aTravellerFollowsTheirPlayerAndIsPutDownBesideThemWhenFarBehind(): Unit = Sim() { clock =>
    val m = zone(clock)
    val p = m.join(CharacterId.Wizard, Nx + 2, Ny)
    val nessa = pickUp(m, p)
    // A walk off across open ground: she comes after them, and stops near them
    at(p, Nx + 14, Ny + 10)
    m.advance(2000)
    assertTrue(s"she follows, ${cells(p, nessa)} cells off", cells(p, nessa) <= Escort.FollowCells + 1.5)
    assertFalse("never onto them", nessa.getPosition == p.getPosition)
    // Far further than she keeps up with (a blink over water, say): put down beside them at the next look
    at(p, 120, 60)
    assertTrue(cells(p, nessa) > Escort.CatchUpCells)
    m.advance(150)
    assertTrue(s"beside them, ${cells(p, nessa)} cells off", cells(p, nessa) <= 4)
  }

  @Test def aTravellerFollowingStraightAcrossTheScreenGoesAtTheirPaceOnTheScreen(): Unit = Sim() { clock =>
    // A step straight across the screen takes two intervals, as their player's does (Movement.intervalsFor)
    val m = zone(clock)
    val p = m.join(CharacterId.Wizard, Nx + 2, Ny)
    val nessa = pickUp(m, p)
    at(nessa, 100, 120)
    at(p, 113, 107)
    m.advance(150)
    val from = nessa.getPosition
    m.advance(500)
    val (dx, dy) = (nessa.getPosition.getX - from.getX, nessa.getPosition.getY - from.getY)
    assertEquals(s"straight across the screen: ($dx, $dy)", dx, -dy)
    // A step every 50ms / Escort.Pace, two of them a step across the screen
    val every = Movement.stepIntervalMs(Math.max(1f, CharacterDef.get(nessa.getCharacterId).moveSpeed), false, 0, false, false, false, 1f) / Escort.Pace
    assertEquals(s"$dx steps across the screen in half a second", 500.0 / (2 * every), dx.toDouble, 1.5)
  }

  @Test def aTravellerSetsUponTheMobsSettingUponTheirPlayerAndTheirKillsAreTheirPlayers(): Unit = Sim() { clock =>
    val m = zone(clock)
    val p = m.join(CharacterId.Wizard, Nx + 2, Ny)
    // Rats to kill, and Nessa with them
    at(p, Ax + 1, Ay)
    ask(m, p, QuestAction.ACCEPT, Rats)
    val nessa = pickUp(m, p)
    // Both by the rats' camp, the player made tough enough to stand among them, Nessa beside them; the
    // player strikes nothing themselves
    p.setMaxHealth(100000)
    p.setHealth(100000)
    nessa.setMaxHealth(100000)
    nessa.setHealth(100000)
    at(p, Cx + 8, Cy)
    at(nessa, Cx + 9, Cy + 1)
    val fired = mutable.Set[Int]()
    var t = 0
    // (A step of the clock at a time: her shots strike within a tick or two, and are gone)
    while (log(m, p).progress(Rats.id) == 0 && t < 2000) {
      m.advance(10)
      m.instance.projectileManager.getAll.filter(_.ownerId == nessa.getId).foreach(pr => fired += pr.id)
      t += 1
    }
    assertTrue("the rats came for them", mobs(m).exists(_.target != null) || mobs(m).exists(_.player.isDead))
    assertTrue("she struck at them", fired.nonEmpty)
    assertTrue("and what she killed counted toward her player's quest", log(m, p).progress(Rats.id) > 0)
    assertTrue("nothing of a kill is hers", m.instance.questLogOf(nessa.getId).isEmpty)
  }

  @Test def aCrossHealsTheTravellerWalkingWithItsUserAndNoOneElsesNorAnotherPlayer(): Unit = Sim() { clock =>
    // A cross heals whoever is on its user's side round them (design/combat.md, *Item Types*): the traveller
    // walking with them is, someone else's traveller and someone else aren't
    val m = zone(clock)
    val p = m.join(CharacterId.Wizard, Nx + 2, Ny)
    val other = m.join(CharacterId.Spaceman, Bx + 2, By)
    val nessa = pickUp(m, p)
    val brand = pickUp(m, other, Brand, Bx + 2, By)
    at(p, 100, 100); at(nessa, 102, 100); at(other, 101, 102); at(brand, 103, 101)
    for (x <- Seq(p, nessa, other, brand)) x.setHealth(10)
    m.useItem(p, ItemType.Cross)
    def healed(x: Player): Int = Math.min(x.getMaxHealth, 10 + Math.round(x.getMaxHealth * Constants.CROSS_HEAL_SHARE))
    assertEquals("its user", healed(p), p.getHealth)
    assertEquals("the traveller walking with them", healed(nessa), nessa.getHealth)
    assertEquals("not someone else's", 10, brand.getHealth)
    assertEquals("nor someone else", 10, other.getHealth)
  }

  @Test def anyoneButTheirOwnPlayerMayStrikeATravellerAndTheyStrikeNoPlayer(): Unit = Sim() { clock =>
    val m = zone(clock)
    val p = m.join(CharacterId.Wizard, Nx + 2, Ny)
    val other = m.join(CharacterId.Spaceman, Nx + 6, Ny + 6)
    val nessa = pickUp(m, p)
    val rat = mobs(m).head.player
    val brand = Escort.id(99, Brand.giver)
    val folk = Townsfolk.id(0)
    val gi = m.instance
    // Asked as (whose blow, on whom)
    assertTrue("her player's blows spare her", gi.isTeammate(p.getId, nessa.getId))
    assertFalse("anyone else's land on her", gi.isTeammate(other.getId, nessa.getId))
    assertTrue("hers land on no player", gi.isTeammate(nessa.getId, other.getId))
    assertTrue(gi.isTeammate(nessa.getId, p.getId))
    assertTrue("nor on another traveller, nor theirs on her", gi.isTeammate(nessa.getId, brand) && gi.isTeammate(brand, nessa.getId))
    assertTrue("nor on a town's people, nor theirs on her", gi.isTeammate(nessa.getId, folk) && gi.isTeammate(folk, nessa.getId))
    assertFalse("a mob's land on her", gi.isTeammate(rat.getId, nessa.getId))
    assertFalse("and hers on a mob", gi.isTeammate(nessa.getId, rat.getId))
    // A shot of her player's at her flies through her
    val n = nessa.getPosition
    at(p, n.getX - 3, n.getY)
    val before = nessa.getHealth
    m.tickUntilGone(m.launch(p, ProjectileType.NORMAL, 1f, 0f))
    assertEquals("untouched", before, nessa.getHealth)
    // Anyone else's strikes her
    at(p, n.getX, n.getY + 6)
    at(other, n.getX + 3, n.getY)
    m.tickUntilGone(m.launch(other, ProjectileType.NORMAL, -1f, 0f))
    assertTrue(s"struck: ${nessa.getHealth} of $before", nessa.getHealth < before)
  }

  @Test def aTravellerStruckDownByAnotherPlayerGoesBackAsFromAMobsBlowAndNobodyScoresAnything(): Unit = Sim() { clock =>
    val m = zone(clock)
    val p = m.join(CharacterId.Wizard, Nx + 2, Ny)
    val other = m.join(CharacterId.Spaceman, 96, 90)
    val nessa = pickUp(m, p)
    at(p, 90, 84)
    at(nessa, 92, 90)
    nessa.setHealth(1)
    m.clearSent()
    m.tickUntilGone(m.launch(other, ProjectileType.NORMAL, -1f, 0f))
    assertTrue("struck down", nessa.isDead)
    val toHer = m.tcpSent(p)
    assertEquals("failed, and her player told", Seq((QuestState.None, 0, QuestChange.LOST)),
      said(toHer.collect { case q: QuestPacket => q }, Nessa))
    assertTrue("told she died, and by whom", toHer.exists {
      case k: GameEventPacket => k.getEventType == GameEvent.KILL && k.getTargetId == nessa.getId && k.getPlayerId == other.getId
      case _ => false
    })
    assertEquals("no kill of theirs", 0, m.instance.killTracker.getKills(other.getId))
    assertEquals("and no death of her player's", 0, m.instance.killTracker.getDeaths(p.getId))
    assertTrue("nothing falls", m.instance.goldLying.isEmpty)
    assertFalse("her player lives", p.isDead)
    m.advance(Escort.FallenMs + 200)
    assertNull("gone, back where she waited", m.instance.escortOf(p.getId))
    assertEquals("no longer theirs", QuestState.None, log(m, p).state(Nessa.id))
  }

  @Test def whoeverStrikesSomeoneElsesTravellerInATownIsWanted(): Unit = Sim() { clock =>
    val m = zone(clock, map(town = true))
    assertTrue("a town round where the travellers wait", m.instance.hasTowns)
    val p = m.join(CharacterId.Wizard, Nx + 2, Ny)
    val other = m.join(CharacterId.Spaceman, Nx + 4, Ny + 4)
    val nessa = pickUp(m, p)
    // Out in the wilds, no town's business
    at(nessa, 120, 60)
    at(other, 123, 60)
    m.instance.registry.struck(other.getId, nessa, 5)
    assertFalse("a blow on her out in the wilds", m.instance.isWanted(other.getId))
    // In the town, a blow on her breaks its peace as a blow on her player would
    at(nessa, Nx, Ny)
    at(other, Nx + 3, Ny)
    m.instance.registry.struck(other.getId, nessa, 5)
    assertTrue("wanted for it", m.instance.isWanted(other.getId))
    assertFalse("and nobody else", m.instance.isWanted(p.getId))
  }

  @Test def aTravellerGoesAfterAMobTheirPlayerStruckThoughItIsAfterNobody(): Unit = Sim() { clock =>
    val m = zone(clock)
    val p = m.join(CharacterId.Wizard, Nx + 2, Ny)
    val nessa = pickUp(m, p)
    // Both out of every rat's reach, the camp awake for them
    at(p, Cx + 17, Cy)
    at(nessa, Cx + 18, Cy + 1)
    m.advance(300)
    assertTrue("the rats after nobody", mobs(m).forall(_.target == null))
    assertNull("and she after none of them", m.instance.escortStateOf(p.getId).target)
    // A blow of her player's lands on the rat nearest them: a fight of theirs, which she joins
    val rat = mobs(m).minBy(r => cells(p, r.player))
    assertTrue(s"within her reach of her player: ${cells(p, rat.player)}", cells(p, rat.player) <= Escort.GuardCells)
    m.instance.registry.struck(p.getId, rat.player, 0)
    m.advance(150)
    assertSame("she goes after it", rat.player, m.instance.escortStateOf(p.getId).target)
  }

  @Test def theMobsSetUponATravellerAsUponAPlayer(): Unit = Sim() { clock =>
    val m = zone(clock)
    val p = m.join(CharacterId.Wizard, Nx + 2, Ny)
    val nessa = pickUp(m, p)
    // Her player out of every rat's reach (and the camp awake for them), she in it, held where she stands
    at(p, Cx + 20, Cy)
    at(nessa, Cx + 2, Cy)
    nessa.setRootedUntil(clock.millis() + 10000L)
    var t = 0
    while (!mobs(m).exists(r => r.target eq nessa) && t < 30) { m.advance(100); t += 1 }
    assertTrue("a rat came for her", mobs(m).exists(r => r.target eq nessa))
    assertFalse("and none for her player", mobs(m).exists(r => r.target eq p))
  }

  @Test def aTravellerKilledFailsTheEscortAndIsTakenAfreshFromWhereTheyWaited(): Unit = Sim() { clock =>
    val m = zone(clock)
    val p = m.join(CharacterId.Wizard, Nx + 2, Ny)
    val nessa = pickUp(m, p)
    at(p, 90, 90)
    at(nessa, 92, 90)
    m.clearSent()
    nipped(m, nessa)
    assertEquals("failed, no longer theirs, and her player told", Seq((QuestState.None, 0, QuestChange.LOST)), said(quests(m, p), Nessa))
    assertEquals(QuestState.None, log(m, p).state(Nessa.id))
    assertEquals("nobody walks with them", -1, log(m, p).escorting)
    assertTrue("a moment where she fell", m.instance.registry.contains(nessa.getId))
    assertEquals("their player didn't die of it", false, p.isDead)
    m.advance(Escort.FallenMs + 200)
    assertFalse("then gone", m.instance.registry.contains(nessa.getId))
    assertNull(m.instance.escortOf(p.getId))
    assertTrue("whoever saw told she has gone", m.tcpSent(p).exists { case l: PlayerLeavePacket => l.getPlayerId == nessa.getId; case _ => false })
    // Nothing carried anywhere; and taken afresh where she waited, as anyone could
    assertEquals(0, m.instance.escortCarried(p.getId))
    at(p, Nx + 2, Ny)
    val again = ask(m, p, QuestAction.ACCEPT, Nessa)
    assertEquals("taken afresh", Seq((QuestState.Active, Escort.With, QuestChange.ACCEPTED)), said(again, Nessa))
    val back = m.instance.escortOf(p.getId)
    assertNotNull(back)
    assertEquals("from where she waited, whole", new Position(Nx, Ny), back.getPosition)
    assertEquals(back.getMaxHealth, back.getHealth)
    assertEquals(Seq(back.getId), escortIds(again, Nessa))
  }

  @Test def oneInTheWorldWalksWithATravellerAtATime(): Unit = Sim() { clock =>
    val m = zone(clock)
    val p = m.join(CharacterId.Wizard, Nx + 2, Ny)
    val other = m.join(CharacterId.Spaceman, Nx + 2, Ny + 1)
    pickUp(m, p)
    assertEquals("out with someone", Seq(QuestRefusal.TAKEN), refusals(ask(m, other, QuestAction.ACCEPT, Nessa)))
    assertNull(m.instance.escortOf(other.getId))
    // Given up: free, and whoever asks first has her
    ask(m, p, QuestAction.ABANDON, Nessa)
    assertEquals(Seq((QuestState.Active, Escort.With, QuestChange.ACCEPTED)), said(ask(m, other, QuestAction.ACCEPT, Nessa), Nessa))
    assertEquals(Seq(QuestRefusal.TAKEN), refusals(ask(m, p, QuestAction.ACCEPT, Nessa)))
    // Struck down: free the moment she falls, while she still lies where she fell
    val hers = m.instance.escortOf(other.getId)
    at(other, 90, 90)
    at(hers, 92, 90)
    nipped(m, hers)
    assertTrue(m.instance.registry.contains(hers.getId))
    at(p, Nx + 2, Ny)
    assertEquals(Seq((QuestState.Active, Escort.With, QuestChange.ACCEPTED)), said(ask(m, p, QuestAction.ACCEPT, Nessa), Nessa))
    // Brand, another, is anyone's still
    at(other, Bx + 2, By)
    assertEquals(Seq((QuestState.Active, Escort.With, QuestChange.ACCEPTED)), said(ask(m, other, QuestAction.ACCEPT, Brand), Brand))
    ask(m, other, QuestAction.ABANDON, Brand)
    // Her player leaving the world: free
    m.instance.handler.removePlayer(p.getId)
    at(other, Nx + 2, Ny + 1)
    assertEquals(Seq((QuestState.Active, Escort.With, QuestChange.ACCEPTED)), said(ask(m, other, QuestAction.ACCEPT, Nessa), Nessa))
  }

  @Test def everyoneInTheZoneIsToldWhetherItsTravellerIsOut(): Unit = Sim() { clock =>
    val m = zone(clock)
    val p = m.join(CharacterId.Wizard, Nx + 2, Ny)
    val bystander = m.join(CharacterId.Spaceman, 120, 120)
    // What `to` was told of Nessa: whom she is out with, or nobody
    def told(to: Player): Seq[UUID] = m.tcpSent(to).collect {
      case q: QuestPacket if q.getAction == QuestAction.AWAY && q.getQuest == Nessa.id => if (q.getWord != 0) q.getPlayerId else null
    }
    m.advance(150)
    assertEquals("nothing while she waits", Nil, told(bystander))
    val nessa = pickUp(m, p)
    m.advance(150)
    assertEquals("out with them, to everyone, at the next look", Seq(p.getId), told(bystander))
    assertEquals(Seq(p.getId), told(p))
    m.advance(500)
    assertEquals("once", Nil, told(bystander))
    // An arrival is told as they come
    val newcomer = m.arrive(CharacterId.Ranger)
    assertEquals(Seq(p.getId), told(newcomer))
    // Back where she waited the moment she falls
    at(p, 90, 90)
    at(nessa, 92, 90)
    nipped(m, nessa)
    m.advance(150)
    assertEquals("back", Seq(null), told(bystander))
    val late = m.arrive(CharacterId.Ranger)
    assertEquals("and so an arrival is told", Seq(null), told(late))
  }

  @Test def aTakeIsHeldToWhoTheCentralServerSaysHasThemAndItIsToldOfEach(): Unit = Sim() { clock =>
    val m = zone(clock)
    val someone = UUID.randomUUID()
    var out: Map[String, UUID] = Map("nessa" -> someone)
    val told = mutable.Buffer[String]()
    m.instance.zone = new ZoneRules {
      def shut(zone: String): Byte = 0
      def crossed(player: Player, g: Gate, carried: Carried): Unit = ()
      def moved(player: Player, carried: Carried): Unit = ()
      def killedFromAfar(killerId: UUID, victimId: UUID, victimCharacter: Byte): Unit = ()
      override def travellerOutWith(npc: String): UUID = out.getOrElse(npc, null)
      override def escortTaken(npc: String, player: UUID): Unit = told += s"taken $npc"
      override def escortEnded(npc: String, player: UUID): Unit = told += s"ended $npc"
    }
    val p = m.join(CharacterId.Wizard, Nx + 2, Ny)
    assertEquals("out with someone elsewhere in the world", Seq(QuestRefusal.TAKEN), refusals(ask(m, p, QuestAction.ACCEPT, Nessa)))
    m.advance(150)
    assertTrue("her spot told empty", m.tcpSent(p).exists {
      case q: QuestPacket => q.getAction == QuestAction.AWAY && q.getQuest == Nessa.id && q.getPlayerId == someone
      case _ => false
    })
    // Back, as the central server says: taken, and it told
    out = Map.empty
    val nessa = pickUp(m, p)
    assertEquals(Seq("taken nessa"), told.toSeq)
    // Struck down: over, and it told
    at(p, 90, 90)
    at(nessa, 92, 90)
    nipped(m, nessa)
    assertEquals(Seq("taken nessa", "ended nessa"), told.toSeq)
    // Taken again and given up: over
    told.clear()
    at(p, Nx + 2, Ny)
    pickUp(m, p)
    ask(m, p, QuestAction.ABANDON, Nessa)
    assertEquals(Seq("taken nessa", "ended nessa"), told.toSeq)
    // A take that lost a race with one elsewhere: called off, as if never taken, and told
    told.clear()
    val third = pickUp(m, p)
    m.clearSent()
    m.instance.escortCalledOff(p.getId, "nessa")
    assertFalse("gone", m.instance.registry.contains(third.getId))
    assertNull(m.instance.escortOf(p.getId))
    assertEquals(QuestState.None, log(m, p).state(Nessa.id))
    val heard = quests(m, p)
    assertEquals(Seq((QuestState.None, 0, QuestChange.SYNC)), said(heard, Nessa))
    assertEquals(Seq(QuestRefusal.TAKEN), refusals(heard))
    assertEquals(Seq("taken nessa", "ended nessa"), told.toSeq)
    // Brought home: over, and it told
    told.clear()
    val fourth = pickUp(m, p)
    at(p, Hx, Hy)
    at(fourth, Hx + 1, Hy)
    m.advance(300)
    assertTrue("home", log(m, p).isDone(Nessa.id))
    assertEquals(Seq("taken nessa", "ended nessa"), told.toSeq)
  }

  @Test def aPlayerWhoDiesFallsWithTheirTravellerAndTheyComeBackTogether(): Unit = Sim() { clock =>
    val m = zone(clock)
    val p = m.join(CharacterId.Wizard, Nx + 2, Ny)
    val nessa = pickUp(m, p)
    at(p, 90, 90)
    at(nessa, 93, 92)
    m.clearSent()
    nipped(m, p)
    assertTrue("she falls with them", nessa.isDead)
    assertTrue("and nothing of the escort is lost", log(m, p).isWith(Nessa))
    assertTrue("nothing said of it", said(quests(m, p), Nessa).isEmpty)
    assertSame("still theirs", nessa, m.instance.escortOf(p.getId))
    // Their next life: she is back beside them, whole
    m.advance(m.instance.respawnDelayMs + 50)
    assertFalse("they are back", p.isDead)
    assertFalse("and so is she", nessa.isDead)
    assertSame(nessa, m.instance.escortOf(p.getId))
    assertEquals(nessa.getMaxHealth, nessa.getHealth)
    assertTrue(s"beside them, ${cells(p, nessa)} cells off", cells(p, nessa) <= 4)
    assertTrue(log(m, p).isWith(Nessa))
  }

  @Test def aTravellerBroughtIntoTheirOwnTownIsHomeAndTheEscortPays(): Unit = Sim() { clock =>
    val m = zone(clock)
    val p = m.join(CharacterId.Wizard, Nx + 2, Ny)
    val nessa = pickUp(m, p)
    m.clearSent()
    // Into the Necropolis's town: she is home
    at(p, Hx, Hy)
    m.advance(400)
    assertEquals("done, and her player told", Seq((QuestState.Done, Escort.With, QuestChange.DELIVERED)), said(quests(m, p), Nessa))
    assertTrue(log(m, p).isDone(Nessa.id))
    assertEquals("paid", Nessa.reward, m.instance.goldOf(p.getId))
    // She stands there a moment, home, and is gone
    assertTrue(m.instance.registry.contains(nessa.getId))
    m.advance(Escort.HomeMs + 200)
    assertFalse(m.instance.registry.contains(nessa.getId))
    assertNull(m.instance.escortOf(p.getId))
    assertEquals("done is done", Seq(QuestRefusal.ALREADY), { at(p, Nx + 2, Ny); refusals(ask(m, p, QuestAction.ACCEPT, Nessa)) })
  }

  @Test def anotherZonesTownIsNoHomeOfHers(): Unit = Sim() { clock =>
    val m = zone(clock, map(home = "The Colony"))
    val p = m.join(CharacterId.Wizard, Nx + 2, Ny)
    pickUp(m, p)
    at(p, Hx, Hy)
    m.advance(2000)
    assertTrue("still walking with them", log(m, p).isWith(Nessa))
    assertEquals(0, m.instance.goldOf(p.getId))
  }

  @Test def aTravellerGoesThroughAGateWithTheirPlayerAndComesOutBesideThem(): Unit = Sim() { clock =>
    val gate = Gate("east", "wildwood", "west", Size - 6, 100, 6, 7, Size - 12, 103)
    val m = zone(clock, map(gates = Seq(gate)))
    val went = mutable.Buffer[Carried]()
    m.instance.zone = new ZoneRules {
      def shut(zone: String): Byte = 0
      def crossed(player: Player, g: Gate, carried: Carried): Unit = went += carried
      def moved(player: Player, carried: Carried): Unit = went += carried
      def killedFromAfar(killerId: UUID, victimId: UUID, victimCharacter: Byte): Unit = ()
    }
    val p = m.arrive(CharacterId.Wizard)
    clock.advance(Crossing.SafeMs + 100)
    val nessa = pickUp(m, p)
    nessa.setHealth(100)
    at(p, gate.padX - 1, gate.padY + 3)
    m.clearSent()
    assertTrue(m.move(p, gate.padX, gate.padY + 3, gapMs = 100) || went.nonEmpty)
    assertEquals("gone through, once", 1, went.size)
    assertTrue("hurt as she went", nessa.getHealth < nessa.getMaxHealth)
    assertEquals("carrying her, by her health", nessa.getHealth, went.head.escort)
    assertTrue("and the escort, walking with them", went.head.quests.contains(QuestLog.Entry(Nessa.id, QuestState.Active, Escort.With)))
    assertFalse("she is out of this world with them", m.instance.registry.contains(nessa.getId))
    assertNull(m.instance.escortOf(p.getId))
    // As the control link carries it, and back
    val there = ZoneSpec.carriedFrom(ZoneSpec.carriedJson(went.head))
    assertEquals(went.head.escort, there.escort)
    assertFalse("nobody walking with them says nothing", ZoneSpec.carriedJson(went.head.copy(escort = 0)).has("escort"))
    // The zone across: she comes out beside them, as hurt as she went in, safe as long as they are
    val across = zone(clock)
    val q = across.arrive(CharacterId.Wizard, new Position(120, 120), there, p.getId)
    val her = across.instance.escortOf(q.getId)
    assertNotNull("she came too", her)
    assertSame("a player of this match", her, across.instance.registry.get(her.getId))
    assertSame(Nessa.giver, Escort.whoIs(her.getId))
    assertEquals("as hurt as she went", went.head.escort, her.getHealth)
    assertTrue(s"beside them, ${cells(q, her)} cells off", cells(q, her) <= 3)
    assertTrue("safe as they are", her.isSafe)
    // Their client told the log, and who walks with them here
    val told = quests(across, q)
    assertEquals(QuestAction.LOG, told.head.getAction)
    assertEquals(Seq((QuestState.Active, Escort.With, QuestChange.SYNC)), said(told, Nessa))
    assertEquals(Seq(her.getId), escortIds(told, Nessa))
  }

  @Test def aFightOfTheirTravellersKeepsAPlayerOffAGate(): Unit = Sim() { clock =>
    val gate = Gate("east", "wildwood", "west", Size - 6, 100, 6, 7, Size - 12, 103)
    val m = zone(clock, map(gates = Seq(gate)))
    val went = mutable.Buffer[Carried]()
    m.instance.zone = new ZoneRules {
      def shut(zone: String): Byte = 0
      def crossed(player: Player, g: Gate, carried: Carried): Unit = went += carried
      def moved(player: Player, carried: Carried): Unit = went += carried
      def killedFromAfar(killerId: UUID, victimId: UUID, victimCharacter: Byte): Unit = ()
    }
    val p = m.join(CharacterId.Wizard, Nx + 2, Ny)
    val nessa = pickUp(m, p)
    nessa.fought()
    at(p, gate.padX - 1, gate.padY + 3)
    m.clearSent()
    assertFalse("refused", m.move(p, gate.padX, gate.padY + 3, gapMs = 100))
    assertTrue("nobody went", went.isEmpty)
    assertTrue("and told why", m.tcpSent(p).exists {
      case e: GameEventPacket => e.getEventType == GameEvent.CROSSING && e.getRank == CrossingWord.IN_A_FIGHT
      case _ => false
    })
    // Her fight over, through
    clock.advance(Crossing.FightMs)
    at(p, gate.padX - 1, gate.padY + 3)
    m.move(p, gate.padX, gate.padY + 3, gapMs = 300)
    assertEquals(1, went.size)
  }

  @Test def aTravellerGoesBackWhenTheEscortIsGivenUpOrTheirPlayerLeaves(): Unit = Sim() { clock =>
    val m = zone(clock)
    val p = m.join(CharacterId.Wizard, Nx + 2, Ny)
    val nessa = pickUp(m, p)
    m.clearSent()
    val heard = ask(m, p, QuestAction.ABANDON, Nessa)
    assertEquals(Seq((QuestState.None, 0, QuestChange.ABANDONED)), said(heard, Nessa))
    assertFalse("gone", m.instance.registry.contains(nessa.getId))
    assertNull(m.instance.escortOf(p.getId))
    // Taken again, and their player leaves the world: she goes with them
    val again = pickUp(m, p)
    m.instance.handler.removePlayer(p.getId)
    assertFalse(m.instance.registry.contains(again.getId))
    assertEquals(0, m.instance.playerCount)
  }

  @Test def aMatchHasNoEscorts(): Unit = Sim() { clock =>
    // A lobby's match on a map with a traveller in it: nothing is taken, and nobody walks with anyone
    val m = new SimMatch(clock, map())
    val p = m.join(CharacterId.Wizard, Nx + 2, Ny)
    assertTrue(ask(m, p, QuestAction.ACCEPT, Nessa).isEmpty)
    assertNull(m.instance.escortOf(p.getId))
  }
}
