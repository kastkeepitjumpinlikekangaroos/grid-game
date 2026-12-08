package com.gridgame.server

import com.gridgame.common.Constants
import com.gridgame.common.model.{Gold => Coin, _}
import com.gridgame.common.protocol._
import com.gridgame.server.cluster.ZoneSpec
import com.gridgame.server.game.{Carried, CarriedHire, MobState, Mobs, Townsperson, ZoneRules}
import org.junit.Assert._
import org.junit.Test

import java.util.UUID
import scala.collection.mutable

/**
 * The MMO's hirelings as a zone's server plays them (design/mmo.md, *Hirelings*; server/game `Hires`), on a
 * clock of the test's own: one of a town's people hired for its price by whoever stands by them (refused too
 * far off, at another price, without the gold, dead, wanted by the town, or with every place of their party
 * taken, and none of the gold taken), another of the town taking their place at their home; a party of six,
 * each in a place of their own, a seventh refused, one let go by their place and the place hired again, a
 * place no party has refused; the hireling walking with their hirer, as tough as the townsperson, and put down
 * beside them when far behind, a party of them never on one cell; setting upon the mobs in a fight with any of
 * them or their hirer, their kills their hirer's; setting upon a player who strikes any of the party or their
 * hirer or whom their hirer strikes, the whole party, and nobody else, their blows landing on nobody else,
 * until the quarrel is ten seconds old; struck by anyone but their hirer; a blow of theirs in a town their
 * hirer's breaking its peace; killed, the hire over, their place free at once and nobody scoring anything; the
 * party falling with their hirer and coming back with them; the hire over at its end and when let go; through a
 * gate with their hirer, each in their place, a fight of theirs keeping them off it; gone with a hirer who
 * leaves. A world's town of the test's own round the hub, a camp of rats out in its wilds, and the Citadel's
 * first giver, whose quest is the rats.
 */
class HiresTest {
  private val Size = 260
  // The town round the hub, and a cell out of it a long way from everything
  private val Tx = 60
  private val Ty = 60
  private val Tr = 40
  private val Town = Region("Testville", "sky", Tx, Ty, Tr, hub = true)
  private val Wx = 150
  private val Wy = 60
  // A camp of rats, out in the wilds, further than anyone is told of a mob from the town
  private val Cx = 190
  private val Cy = 190
  // Captain Aldric, whose quest is the rats, in the town
  private val Ax = 60
  private val Ay = 90
  private val Rats = QuestDef.get(0)

  // What a case gives a hirer: a hire's price and something over
  private val Purse = Hireling.Price + 700

  private def map(gates: Seq[Gate] = Nil): WorldData = {
    val tiles = Array.fill[Tile](Size, Size)(Tile.Grass)
    val spawns = Seq(new Position(Tx, Ty + 30), new Position(Tx + 30, Ty), new Position(Tx - 30, Ty))
    new WorldData("hires", Size, Size, tiles, spawns, "sky", Seq(Town), gates, null,
      Seq(Camp(Cx, Cy, 6, "GiantRat", 3)), Seq(Npc("aldric", Ax, Ay)))
  }

  private def zone(clock: com.gridgame.common.GameClock.Manual, on: WorldData = map(), persistent: Boolean = true): SimMatch = {
    val m = new SimMatch(clock, on, persistent = persistent)
    m.instance.mobRandom = new java.util.Random(7)
    m.instance.townRandom = new java.util.Random(7)
    m
  }

  private def folk(m: SimMatch): Seq[Townsperson] = m.instance.townStates.flatMap(_.folk).toSeq
  private def at(p: Player, x: Int, y: Int): Unit = p.setPosition(new Position(x, y))
  private def where(p: Player): (Int, Int) = (p.getPosition.getX, p.getPosition.getY)
  private def cells(a: Player, b: Player): Double =
    Math.hypot(a.getPosition.getX - b.getPosition.getX, a.getPosition.getY - b.getPosition.getY)
  private def tough(p: Player): Player = { p.setMaxHealth(100000); p.setHealth(100000); p }
  private def mobs(m: SimMatch): Seq[MobState] = m.instance.mobCamps.flatMap(_.mobs).toSeq

  private var seq = 0
  /** What `p` asks of a hire, as their client would send it: what they were sent since. */
  private def ask(m: TestMatch, p: Player, packet: Packet): Seq[Packet] = {
    assertFalse("nothing of it is anyone else's to hear as it comes",
      m.instance.handler.processPacket(PacketSerializer.deserialize(packet.serialize()), null, null))
    m.tcpSent(p)
  }
  private def hire(m: TestMatch, p: Player, who: UUID, price: Int = Hireling.Price): Seq[Packet] = {
    seq += 1
    ask(m, p, GoldPacket.hire(seq, p.getId, who, price))
  }
  private def dismiss(m: TestMatch, p: Player, place: Int = 0): Seq[Packet] = {
    seq += 1
    ask(m, p, GoldPacket.dismiss(seq, p.getId, place))
  }
  private def golds(sent: Seq[Packet]): Seq[GoldPacket] = sent.collect { case g: GoldPacket => g }
  private def refusals(sent: Seq[Packet]): Seq[Byte] = golds(sent).filter(_.getAction == GoldAction.HIRE_REFUSED).map(_.getWord)
  private def told(sent: Seq[Packet]): Seq[GoldPacket] = golds(sent).filter(_.getAction == GoldAction.HIRELING)

  /** `amount` of gold into `p`'s purse the way any gets there: laid where they stand, and taken once settled. */
  private def give(m: SimMatch, p: Player, amount: Int): Unit = {
    val had = m.instance.goldOf(p.getId)
    val w = p.getPosition
    m.instance.layGold(w.getX, w.getY, amount)
    m.clock.advance(Coin.SettleMs)
    m.tick()
    assertEquals(had + amount, m.instance.goldOf(p.getId))
    m.clearSent()
  }

  /** The townsperson nearest the town's middle, and `p` stood two cells from them. */
  private def standBy(m: SimMatch, p: Player): Townsperson = {
    val t = folk(m).minBy(t => Math.hypot(t.homeX - Tx, t.homeY - Ty))
    at(p, t.player.getPosition.getX + 2, t.player.getPosition.getY)
    t
  }

  /** `p`, with `gold` more, hires the townsperson they stand by: who walks with them now that didn't. */
  private def hired(m: SimMatch, p: Player, gold: Int = Purse): Player = {
    if (gold > 0) give(m, p, gold)
    val t = standBy(m, p)
    val had = m.instance.hirelingsOf(p.getId).toSet
    assertEquals("no refusal", Nil, refusals(hire(m, p, t.player.getId)))
    val now = m.instance.hirelingsOf(p.getId).filterNot(had)
    assertEquals("someone new walks with them for hire", 1, now.size)
    now.head
  }

  /** The cells everyone of `p`'s party stands on. */
  private def cellsOf(m: SimMatch, p: Player): Seq[(Int, Int)] = m.instance.hirelingsOf(p.getId).map(where)

  @Test def aTownspersonIsHiredForItsPriceAndWalksWithTheirHirer(): Unit = Sim() { clock =>
    val m = zone(clock)
    val p = m.join(CharacterId.Wizard, Tx, Ty + 30)
    val other = m.join(CharacterId.Spaceman, Tx + 6, Ty + 6)
    give(m, p, Purse)
    val t = standBy(m, p)
    // Moved off its home, as a stroll would have it, so the one taking its place is seen at it
    at(t.player, t.homeX + 3, t.homeY)
    at(p, t.homeX + 5, t.homeY)
    m.clearSent()
    val heard = hire(m, p, t.player.getId)
    assertEquals("no refusal", Nil, refusals(heard))
    val h = m.instance.hirelingOf(p.getId)
    assertNotNull(h)
    // The gold taken and their hirer told: what is left, what it cost, the look, where they stood
    assertEquals(Purse - Hireling.Price, m.instance.goldOf(p.getId))
    val purse = golds(heard).filter(_.getAction == GoldAction.PURSE)
    assertEquals(Seq((GoldSource.HIRED, Purse - Hireling.Price, Hireling.Price, t.kind.id.id)),
      purse.map(g => (g.getWord, g.getTotal, g.getAmount, g.getLook)))
    // ...and who walks with them: the id they go by here, the look, an hour of it
    val word = told(heard)
    assertEquals(Seq(HireChange.HIRED), word.map(_.getWord))
    assertEquals(h.getId, word.head.getWho)
    assertEquals(t.kind.id.id, word.head.getLook)
    assertEquals(Hireling.ForMs.toDouble, word.head.getHireMs.toDouble, 50.0)
    // A player of the match nobody plays: a hireling's id, wearing the townsperson's look, as tough as a player of
    // it (where the townsperson was twice that)
    assertTrue(Hireling.is(h.getId) && Mob.is(h.getId))
    assertFalse(Townsfolk.is(h.getId) || Escort.is(h.getId))
    assertEquals(t.kind.id.id, h.getCharacterId)
    assertEquals(t.kind.maxHealth, h.getMaxHealth)
    assertEquals(t.player.getMaxHealth, h.getMaxHealth * Townsfolk.HealthTimes)
    assertEquals("whole", h.getMaxHealth, h.getHealth)
    assertSame("in the match", h, m.instance.registry.get(h.getId))
    assertTrue(s"where the townsperson stood: ${where(h)}", Math.hypot(h.getPosition.getX - t.homeX - 3, h.getPosition.getY - t.homeY) <= 1.5)
    // Nobody counts them as a player; whoever is near is told they are there
    assertEquals(2, m.instance.playerCount)
    assertTrue("told who they are", m.tcpSent(other).exists { case j: PlayerJoinPacket => j.getPlayerId == h.getId; case _ => false })
    // The townsperson's place is taken by another of the town, at its home, at the next look
    m.advance(Mobs.ThinkMs + 10)
    assertEquals("home", (t.homeX, t.homeY), where(t.player))
    assertFalse("alive", t.player.isDead)
  }

  @Test def aHireIsRefusedFarOffAtAnotherPriceWithoutTheGoldDeadWantedOrWithAFullParty(): Unit = Sim() { clock =>
    val m = zone(clock)
    val p = m.join(CharacterId.Wizard, Tx, Ty + 30)
    give(m, p, Hireling.Price - 1)
    val t = standBy(m, p)
    val folkId = t.player.getId
    def refused(why: Byte, who: UUID = folkId): Unit = {
      val gold = m.instance.goldOf(p.getId)
      val had = m.instance.hirelingOf(p.getId)
      assertEquals(s"refused ${ShopRefusal.nameOf(why)}", Seq(why), refusals(hire(m, p, who)))
      assertSame("nobody new walks with them", had, m.instance.hirelingOf(p.getId))
      assertEquals("nothing taken", gold, m.instance.goldOf(p.getId))
    }
    refused(ShopRefusal.POOR)
    give(m, p, 1)
    // Further off than a talk, and the server's slack
    at(p, t.player.getPosition.getX + 8, t.player.getPosition.getY)
    refused(ShopRefusal.TOO_FAR)
    at(p, t.player.getPosition.getX + 2, t.player.getPosition.getY)
    // At another price than the one it is
    assertEquals(Seq(ShopRefusal.PRICE), refusals(hire(m, p, folkId, Hireling.Price - 1)))
    assertNull(m.instance.hirelingOf(p.getId))
    assertEquals(Hireling.Price, m.instance.goldOf(p.getId))
    // Nobody for hire: a player, a mob, nobody at all
    val other = m.join(CharacterId.Spaceman, p.getPosition.getX, p.getPosition.getY + 1)
    assertEquals(Seq(ShopRefusal.NOT_SOLD), refusals(hire(m, p, other.getId)))
    assertEquals(Seq(ShopRefusal.NOT_SOLD), refusals(hire(m, p, mobs(m).head.player.getId)))
    assertEquals(Seq(ShopRefusal.NOT_SOLD), refusals(hire(m, p, Townsfolk.id(9999))))
    // Wanted by the town: none of its people will work for them
    m.instance.registry.struck(p.getId, other, 5)
    assertTrue(m.instance.isWanted(p.getId))
    refused(ShopRefusal.WANTED)
    clock.advance(Townsfolk.WantedMs + 1)
    assertFalse(m.instance.isWanted(p.getId))
    // Dead
    p.setHealth(0)
    refused(ShopRefusal.DEAD)
    p.setHealth(p.getMaxHealth)
    // Hired, as many as walk with anyone, and once more: refused
    (0 until Hireling.MostAtOnce).foreach { i =>
      assertEquals(s"hire ${i + 1}", Nil, refusals(hire(m, p, folkId)))
      give(m, p, Hireling.Price)
    }
    assertEquals(Hireling.MostAtOnce, m.instance.hirelingsOf(p.getId).size)
    val second = folk(m).find(_.player.getId != folkId).get
    at(p, second.player.getPosition.getX + 2, second.player.getPosition.getY)
    val party = m.instance.hirelingsOf(p.getId)
    assertEquals(s"refused ${ShopRefusal.nameOf(ShopRefusal.PARTY_FULL)}", Seq(ShopRefusal.PARTY_FULL),
      refusals(hire(m, p, second.player.getId)))
    assertEquals("nobody new walks with them", party, m.instance.hirelingsOf(p.getId))
    assertEquals("nothing taken", Hireling.Price, m.instance.goldOf(p.getId))
    // A dead townsperson is nobody to hire
    dismiss(m, p, 2)
    second.player.setHealth(0)
    refused(ShopRefusal.TOO_FAR, second.player.getId)
  }

  @Test def aCrossHealsItsUsersHirelingsAndNoOneElses(): Unit = Sim() { clock =>
    // A cross heals whoever is on its user's side round them (design/combat.md, *Item Types*): their own
    // hirelings are, someone else's and someone else aren't
    val m = zone(clock)
    val p = m.join(CharacterId.Wizard, Wx, Wy)
    val other = m.join(CharacterId.Spaceman, Wx, Wy + 30)
    val mine = hired(m, p)
    val theirs = hired(m, other)
    at(p, Wx, Wy); at(mine, Wx + 2, Wy); at(other, Wx + 1, Wy + 2); at(theirs, Wx + 3, Wy + 1)
    for (x <- Seq(p, mine, other, theirs)) x.setHealth(10)
    m.useItem(p, ItemType.Cross)
    def healed(x: Player): Int = Math.min(x.getMaxHealth, 10 + Math.round(x.getMaxHealth * Constants.CROSS_HEAL_SHARE))
    assertEquals("its user", healed(p), p.getHealth)
    assertEquals("their hireling", healed(mine), mine.getHealth)
    assertEquals("not someone else's", 10, theirs.getHealth)
    assertEquals("nor someone else", 10, other.getHealth)
  }

  @Test def aHirelingFollowsTheirHirerAndIsPutDownBesideThemWhenFarBehind(): Unit = Sim() { clock =>
    val m = zone(clock)
    val p = m.join(CharacterId.Wizard, Tx, Ty + 30)
    val h = hired(m, p)
    at(p, Wx, Wy)
    at(h, Wx - 12, Wy + 8)
    m.advance(2000)
    assertTrue(s"they follow, ${cells(p, h)} cells off", cells(p, h) <= Hireling.FollowCells + 1.5)
    assertFalse("never onto them", h.getPosition == p.getPosition)
    at(p, Wx + 60, Wy + 60)
    assertTrue(cells(p, h) > Hireling.CatchUpCells)
    m.advance(150)
    assertTrue(s"beside them, ${cells(p, h)} cells off", cells(p, h) <= 4)
  }

  @Test def aHirelingFightsTheMobsInAFightWithTheirHirerAndTheirKillsAreTheirHirers(): Unit = Sim() { clock =>
    val m = zone(clock)
    val p = m.join(CharacterId.Wizard, Ax + 1, Ay)
    seq += 1
    ask(m, p, new QuestPacket(seq, p.getId, QuestAction.ACCEPT, Rats.id))
    assertEquals(QuestState.Active, m.instance.questLogOf(p.getId).state(Rats.id))
    val h = hired(m, p)
    tough(p)
    tough(h)
    at(p, Cx + 8, Cy)
    at(h, Cx + 9, Cy + 1)
    val fired = mutable.Set[Int]()
    var t = 0
    // (A step of the clock at a time: their shots strike within a tick or two, and are gone)
    while (m.instance.questLogOf(p.getId).progress(Rats.id) == 0 && t < 3000) {
      m.advance(10)
      m.instance.projectileManager.getAll.filter(_.ownerId == h.getId).foreach(pr => fired += pr.id)
      t += 1
    }
    assertTrue("they struck at the rats", fired.nonEmpty)
    assertTrue("and what they killed counted toward their hirer's quest", m.instance.questLogOf(p.getId).progress(Rats.id) > 0)
    assertTrue("nothing of a kill is theirs", m.instance.questLogOf(h.getId).isEmpty)
  }

  @Test def aHirelingSetsUponAPlayerWhoStrikesTheirHirerAndNobodyElse(): Unit = Sim() { clock =>
    val m = zone(clock)
    val p = m.join(CharacterId.Wizard, Tx, Ty + 30)
    val h = hired(m, p)
    val striker = m.join(CharacterId.Spaceman, Wx + 6, Wy)
    val bystander = m.join(CharacterId.Monk, Wx - 6, Wy)
    Seq(striker, bystander).foreach(tough)
    at(p, Wx, Wy)
    at(h, Wx + 1, Wy + 1)
    val gi = m.instance
    m.advance(300)
    assertNull("after nobody", gi.hireStateOf(p.getId).target)
    assertTrue("their blows land on nobody they aren't fighting",
      gi.isTeammate(h.getId, bystander.getId) && gi.isTeammate(h.getId, striker.getId))
    // A blow on their hirer: the striker is a fight of theirs
    gi.registry.struck(striker.getId, p, 5)
    m.advance(150)
    assertSame("they go after the striker", striker, gi.hireStateOf(p.getId).target)
    assertFalse("and their blows land on them", gi.isTeammate(h.getId, striker.getId))
    assertTrue("and still on nobody else", gi.isTeammate(h.getId, bystander.getId))
    // They strike them
    val before = striker.getHealth
    var t = 0
    while (striker.getHealth == before && t < 500) { m.advance(10); t += 1 }
    assertTrue("struck", striker.getHealth < before)
    assertEquals("the bystander never", bystander.getMaxHealth, bystander.getHealth)
  }

  @Test def aHirelingFightsAsAPlayerOfTheirLookDoes(): Unit = Sim() { clock =>
    // The owner (2026-12-07): "they should have the same attributes so fighting them feels the same as a player
    // playing the same character". As tough as one, a blow as often as a player's primary, and after anyone at the
    // look's own walk
    val m = zone(clock)
    val p = tough(m.join(CharacterId.Wizard, Tx, Ty + 30))
    val h = hired(m, p)
    val gi = m.instance
    val st = gi.hireStateOf(p.getId)
    val asAPlayer = new Player(UUID.randomUUID(), "them", new Position(1, 1), 0)
    asAPlayer.setCharacterId(st.kind.id.id)
    assertEquals("as tough as a player of the look", asAPlayer.getMaxHealth, h.getMaxHealth)
    // Following their hirer, a traveller's pace; after anyone, the look's own walk, as a player of it walks
    val walk = Movement.stepIntervalMs(Math.max(1f, st.kind.moveSpeed), charging = false, chargeLevel = 0,
      phased = false, speedBoost = false, slowed = false, slowMultiplier = 1f).toLong
    assertNull(st.target)
    assertEquals("following", Math.round(walk / Hireling.FollowPace), gi.companionStepMs(st))
    val striker = tough(m.join(CharacterId.Spaceman, Wx + 4, Wy))
    at(p, Wx, Wy)
    at(h, Wx + 1, Wy + 1)
    m.advance(300)
    gi.registry.struck(striker.getId, p, 5)
    m.advance(150)
    assertSame(striker, st.target)
    assertEquals("after them, the look's own walk", walk, gi.companionStepMs(st))
    // Their blows, for four seconds of it, the quarrel kept up: never sooner than a player's primary may strike
    // again, and as soon as the looks round let them
    val blows = mutable.Buffer[Long]()
    var last = st.struckAt
    var t = 0
    while (t < 400) {
      if (t % 100 == 0) gi.registry.struck(striker.getId, p, 1)
      m.advance(10)
      if (st.struckAt != last) { last = st.struckAt; blows += last }
      t += 1
    }
    val gaps = blows.zip(blows.drop(1)).map { case (a, b) => b - a }
    assertTrue(s"they struck, again and again: $blows", gaps.size >= 4)
    assertTrue(s"never sooner than a player's primary: $gaps", gaps.forall(_ >= Constants.SHOOT_COOLDOWN_MS))
    assertTrue(s"and no later than the next look round: $gaps", gaps.forall(_ <= Constants.SHOOT_COOLDOWN_MS + Mobs.ThinkMs))
  }

  @Test def aHirelingSetsUponAPlayerTheirHirerStrikesOrWhoStrikesThem(): Unit = Sim() { clock =>
    val m = zone(clock)
    val p = m.join(CharacterId.Wizard, Tx, Ty + 30)
    val h = hired(m, p)
    val struck = tough(m.join(CharacterId.Ranger, Wx + 5, Wy))
    val striker = tough(m.join(CharacterId.Spaceman, Wx - 5, Wy + 5))
    at(p, Wx, Wy)
    at(h, Wx + 1, Wy + 1)
    val gi = m.instance
    m.advance(300)
    gi.registry.struck(p.getId, struck, 5)
    m.advance(150)
    assertSame("whom their hirer strikes is a fight of theirs", struck, gi.hireStateOf(p.getId).target)
    assertFalse(gi.isTeammate(h.getId, struck.getId))
    // Whoever strikes the hireling themselves is one too
    assertTrue(gi.isTeammate(h.getId, striker.getId))
    gi.registry.struck(striker.getId, h, 1)
    assertFalse(gi.isTeammate(h.getId, striker.getId))
  }

  @Test def aQuarrelNobodyKeepsUpIsOverAfterItsTime(): Unit = Sim() { clock =>
    val m = zone(clock)
    val p = m.join(CharacterId.Wizard, Tx, Ty + 30)
    val h = hired(m, p)
    val striker = tough(m.join(CharacterId.Spaceman, Wx + 6, Wy))
    at(p, Wx, Wy)
    at(h, Wx + 1, Wy + 1)
    val gi = m.instance
    gi.registry.struck(striker.getId, p, 5)
    m.advance(150)
    assertSame(striker, gi.hireStateOf(p.getId).target)
    // Their own blows keep nothing going: once the last between the striker and the two of them is
    // Hireling.FoeMs old, the hireling lets them be
    m.advance(Hireling.FoeMs - 300)
    assertSame("not yet", striker, gi.hireStateOf(p.getId).target)
    m.advance(500)
    assertNull("over", gi.hireStateOf(p.getId).target)
    assertTrue("and none of theirs lands on them", gi.isTeammate(h.getId, striker.getId))
  }

  @Test def whoseBlowsLandOnAHirelingAndWhoseOfTheirsLand(): Unit = Sim() { clock =>
    val m = zone(clock)
    val p = m.join(CharacterId.Wizard, Tx, Ty + 30)
    val other = m.join(CharacterId.Spaceman, Wx + 6, Wy)
    val h = hired(m, p)
    val rat = mobs(m).head.player
    val traveller = Escort.id(3, NpcDef.all.find(_.key == "nessa").get)
    val townsperson = folk(m).head.player.getId
    val gi = m.instance
    // Asked as (whose blow, on whom)
    assertTrue("their hirer's blows spare them", gi.isTeammate(p.getId, h.getId))
    assertTrue("and theirs their hirer", gi.isTeammate(h.getId, p.getId))
    assertFalse("anyone else's land on them", gi.isTeammate(other.getId, h.getId))
    assertFalse("a mob's land on them", gi.isTeammate(rat.getId, h.getId))
    assertFalse("and theirs on a mob", gi.isTeammate(h.getId, rat.getId))
    assertTrue("nothing of a town's people's either way", gi.isTeammate(townsperson, h.getId) && gi.isTeammate(h.getId, townsperson))
    assertTrue("nor a traveller's either way", gi.isTeammate(traveller, h.getId) && gi.isTeammate(h.getId, traveller))
    // Another's hireling: only in a fight with them
    val q = m.join(CharacterId.Ranger, Tx, Ty + 30)
    val h2 = hired(m, q)
    assertTrue(gi.isTeammate(h.getId, h2.getId) && gi.isTeammate(h2.getId, h.getId))
    gi.registry.struck(h2.getId, p, 5)
    assertFalse("struck by them: theirs land on them", gi.isTeammate(h.getId, h2.getId))
    assertTrue("and theirs on them only once they are in a fight with them", gi.isTeammate(h2.getId, h.getId))
    // A shot of their hirer's flies through them; anyone else's strikes them
    at(p, Wx - 3, Wy)
    at(h, Wx, Wy)
    val before = h.getHealth
    m.tickUntilGone(m.launch(p, ProjectileType.NORMAL, 1f, 0f))
    assertEquals("untouched", before, h.getHealth)
    at(p, Wx, Wy + 6)
    at(other, Wx + 3, Wy)
    m.tickUntilGone(m.launch(other, ProjectileType.NORMAL, -1f, 0f))
    assertTrue(s"struck: ${h.getHealth} of $before", h.getHealth < before)
  }

  @Test def aBlowOfAHirelingsInATownIsTheirHirersAndABlowOnOneBreaksItsPeace(): Unit = Sim() { clock =>
    val m = zone(clock)
    val p = m.join(CharacterId.Wizard, Tx, Ty + 30)
    val other = m.join(CharacterId.Spaceman, Tx + 6, Ty + 6)
    val third = m.join(CharacterId.Ranger, Tx - 6, Ty - 6)
    val h = hired(m, p)
    val gi = m.instance
    // Out in the wilds, no town's business
    at(p, Wx - 10, Wy); at(h, Wx, Wy); at(other, Wx + 3, Wy); at(third, Wx - 3, Wy)
    gi.registry.struck(h.getId, other, 5)
    gi.registry.struck(third.getId, h, 5)
    assertFalse(gi.isWanted(p.getId) || gi.isWanted(third.getId))
    // In the town: a blow of theirs on someone the town doesn't want is their hirer's breaking its peace,
    // wherever their hirer stands
    at(h, Tx, Ty); at(other, Tx + 3, Ty)
    gi.registry.struck(h.getId, other, 5)
    assertTrue("their hirer wanted for it", gi.isWanted(p.getId))
    assertFalse(gi.isWanted(other.getId))
    assertFalse(gi.isWanted(third.getId))
    // A blow on them there breaks it too, unless their hirer is wanted already, whom anyone may strike, and
    // their hireling with them
    gi.registry.struck(third.getId, h, 5)
    assertFalse("striking a wanted player's hireling breaks nothing", gi.isWanted(third.getId))
    clock.advance(Townsfolk.WantedMs + 1)
    assertFalse(gi.isWanted(p.getId))
    gi.registry.struck(third.getId, h, 5)
    assertTrue("whoever strikes a hireling in a town is wanted", gi.isWanted(third.getId))
  }

  @Test def aHirelingKilledEndsTheHireAndNobodyScoresAnything(): Unit = Sim() { clock =>
    val m = zone(clock)
    val p = m.join(CharacterId.Wizard, Tx, Ty + 30)
    val other = m.join(CharacterId.Spaceman, Wx + 6, Wy)
    val h = hired(m, p, Purse)
    at(p, Wx - 6, Wy + 6)
    at(h, Wx + 2, Wy)
    h.setHealth(1)
    m.clearSent()
    m.tickUntilGone(m.launch(other, ProjectileType.NORMAL, -1f, 0f))
    assertTrue("struck down", h.isDead)
    val toThem = m.tcpSent(p)
    assertEquals("the hire over, and their hirer told", Seq((HireChange.FELL, null)), told(toThem).map(g => (g.getWord, g.getWho)))
    assertTrue("told they died, and by whom", toThem.exists {
      case k: GameEventPacket => k.getEventType == GameEvent.KILL && k.getTargetId == h.getId && k.getPlayerId == other.getId
      case _ => false
    })
    assertEquals("no kill of theirs", 0, m.instance.killTracker.getKills(other.getId))
    assertEquals("and no death of the hirer's", 0, m.instance.killTracker.getDeaths(p.getId))
    assertTrue("nothing falls", m.instance.goldLying.isEmpty)
    assertEquals("the gold is spent", Purse - Hireling.Price, m.instance.goldOf(p.getId))
    m.advance(Hireling.FallenMs + 200)
    assertFalse("gone", m.instance.registry.contains(h.getId))
    assertNull(m.instance.hirelingOf(p.getId))
    // Someone new may be hired, for the price again
    give(m, p, Hireling.Price)
    val t = standBy(m, p)
    assertEquals(Nil, refusals(hire(m, p, t.player.getId)))
    assertNotNull(m.instance.hirelingOf(p.getId))
  }

  @Test def aHirelingsKillOfAPlayerIsTheirHirers(): Unit = Sim() { clock =>
    val m = zone(clock)
    val p = m.join(CharacterId.Wizard, Tx, Ty + 30)
    val other = m.join(CharacterId.Spaceman, Wx + 5, Wy)
    val h = hired(m, p)
    tough(p)
    at(p, Wx, Wy + 3)
    at(h, Wx, Wy)
    // They strike at whoever struck their hirer, and strike them down
    m.instance.registry.struck(other.getId, p, 5)
    other.setHealth(1)
    var t = 0
    while (!other.isDead && t < 500) { m.advance(10); t += 1 }
    assertTrue("struck down", other.isDead)
    assertEquals("their hirer's kill", 1, m.instance.killTracker.getKills(p.getId))
    assertEquals(1, m.instance.killTracker.getDeaths(other.getId))
  }

  @Test def theMobsSetUponAHirelingAsUponAPlayer(): Unit = Sim() { clock =>
    val m = zone(clock)
    val p = m.join(CharacterId.Wizard, Tx, Ty + 30)
    val h = hired(m, p)
    at(p, Cx + 20, Cy)
    at(h, Cx + 2, Cy)
    h.setRootedUntil(clock.millis() + 10000L)
    var t = 0
    while (!mobs(m).exists(r => r.target eq h) && t < 30) { m.advance(100); t += 1 }
    assertTrue("a rat came for them", mobs(m).exists(r => r.target eq h))
  }

  @Test def aHirerWhoDiesFallsWithTheirPartyAndTheyComeBackTogether(): Unit = Sim() { clock =>
    val m = zone(clock)
    val p = m.join(CharacterId.Wizard, Tx, Ty + 30)
    val other = m.join(CharacterId.Spaceman, Wx + 5, Wy)
    give(m, p, Hireling.Price * 3)
    val party = (0 until 3).map(_ => hired(m, p, gold = 0))
    at(p, Wx + 2, Wy)
    party.zipWithIndex.foreach { case (h, i) => at(h, Wx - 3 - i, Wy + 4) }
    p.setHealth(1)
    m.clearSent()
    m.tickUntilGone(m.launch(other, ProjectileType.NORMAL, -1f, 0f))
    assertTrue(p.isDead)
    assertTrue("they fall with them, every one", party.forall(_.isDead))
    assertTrue("nothing of the hire lost", told(m.tcpSent(p)).isEmpty)
    assertEquals(party, m.instance.hirelingsOf(p.getId))
    m.advance(m.instance.respawnDelayMs + 50)
    assertFalse(p.isDead)
    assertTrue("back with them", party.forall(!_.isDead))
    assertTrue("whole", party.forall(h => h.getHealth == h.getMaxHealth))
    assertTrue(s"beside them: ${party.map(cells(p, _))}", party.forall(cells(p, _) <= 4))
    val spots = party.map(where)
    assertEquals(s"each on a cell of their own: $spots", spots.size, spots.distinct.size)
  }

  @Test def theHireIsOverAtItsEndAndWhenLetGo(): Unit = Sim() { clock =>
    val m = zone(clock)
    // Arriving through a gate with a second of the hire left
    val look = CharacterDef.get(CharacterId.Monk)
    val p = m.arrive(CharacterId.Wizard, new Position(Wx, Wy),
      Carried(CharacterId.Wizard.id, 100, hires = Seq(CarriedHire(3, look.id.id, 1000L, 40))))
    val h = m.instance.hirelingOf(p.getId, 3)
    assertNotNull("they came too, in their place", h)
    assertEquals(look.id.id, h.getCharacterId)
    assertEquals("as hurt as they went", 40, h.getHealth)
    assertTrue(s"beside them, ${cells(p, h)} cells off", cells(p, h) <= 3)
    assertTrue("safe as their hirer is", h.isSafe)
    val first = told(m.tcpSent(p))
    assertEquals("their hirer told the id they go by here, and every other place empty",
      (0 until Hireling.MostAtOnce).map(i => (i, HireChange.SYNC, if (i == 3) h.getId else null)),
      first.map(g => (g.getPlace, g.getWord, g.getWho)))
    assertEquals(1000.0, first(3).getHireMs.toDouble, 20.0)
    m.advance(1200)
    assertEquals("the hire is up", Seq((3, HireChange.EXPIRED)), told(m.tcpSent(p)).map(g => (g.getPlace, g.getWord)))
    assertFalse("and they have gone home", m.instance.registry.contains(h.getId))
    assertTrue(m.instance.hirelingsOf(p.getId).isEmpty)
    // Hired again (an arrival takes nothing off the ground until it is safe no longer) and let go
    m.advance(Crossing.SafeMs)
    val h2 = hired(m, p)
    m.clearSent()
    assertEquals(Seq((0, HireChange.DISMISSED, null)), told(dismiss(m, p, 0)).map(g => (g.getPlace, g.getWord, g.getWho)))
    assertFalse(m.instance.registry.contains(h2.getId))
    assertTrue(m.instance.hirelingsOf(p.getId).isEmpty)
    // Let go with nobody in the place: told so all the same
    assertEquals(Seq((4, HireChange.DISMISSED)), told(dismiss(m, p, 4)).map(g => (g.getPlace, g.getWord)))
    // A hire carried in is never longer than a hire is
    val q = m.arrive(CharacterId.Wizard, new Position(Wx, Wy + 20),
      Carried(CharacterId.Wizard.id, 100, hires = Seq(CarriedHire(0, look.id.id, Hireling.ForMs * 5, 40))))
    assertTrue(told(m.tcpSent(q)).head.getHireMs <= Hireling.ForMs)
  }

  @Test def aHirelingGoesThroughAGateWithTheirHirerAndTheirFightKeepsThemOffIt(): Unit = Sim() { clock =>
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
    val h = hired(m, p)
    h.setHealth(70)
    // Their fight is their hirer's: refused
    h.fought()
    at(p, gate.padX - 1, gate.padY + 3)
    m.clearSent()
    assertFalse("refused", m.move(p, gate.padX, gate.padY + 3, gapMs = 100))
    assertTrue(went.isEmpty)
    // Over, through
    clock.advance(Crossing.FightMs)
    at(p, gate.padX - 1, gate.padY + 3)
    m.move(p, gate.padX, gate.padY + 3, gapMs = 300)
    assertEquals("gone through, once", 1, went.size)
    val c = went.head
    assertEquals("carrying them, in their place", 1, c.hires.size)
    val ch = c.hires.head
    assertEquals(0, ch.place)
    assertEquals("the look", h.getCharacterId.toInt & 0xFF, ch.look)
    assertEquals("their health", h.getHealth, ch.health)
    assertTrue(s"hurt as they went: ${ch.health}", ch.health < h.getMaxHealth)
    assertTrue(s"what is left of the hire: ${ch.ms}", ch.ms > Hireling.ForMs - 60000L && ch.ms <= Hireling.ForMs)
    assertFalse("out of this world with them", m.instance.registry.contains(h.getId))
    // As the control link carries it, and back
    val there = ZoneSpec.carriedFrom(ZoneSpec.carriedJson(c))
    assertEquals(c.hires, there.hires)
    assertFalse("nobody walking with them for hire says nothing", ZoneSpec.carriedJson(c.copy(hires = Nil)).has("hires"))
    // The zone across: they come out beside their hirer, as hurt as they went
    val across = zone(clock)
    val q = across.arrive(CharacterId.Wizard, new Position(120, 120), there, p.getId)
    val them = across.instance.hirelingOf(q.getId)
    assertNotNull(them)
    assertEquals("as hurt as they went", ch.health, them.getHealth)
    assertEquals(Seq((0, them.getId)), told(across.tcpSent(q)).filter(_.getWho != null).map(g => (g.getPlace, g.getWho)))
  }

  @Test def aPartyOfSixGoesThroughAGateEachInTheirPlace(): Unit = Sim() { clock =>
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
    val party = (0 until Hireling.MostAtOnce).map(_ => hired(m, p))
    // One let go: their place empty as they cross
    dismiss(m, p, 4)
    party.zipWithIndex.foreach { case (h, i) => h.setHealth(40 + i) }
    clock.advance(Crossing.FightMs)
    at(p, gate.padX - 1, gate.padY + 3)
    m.move(p, gate.padX, gate.padY + 3, gapMs = 300)
    assertEquals("gone through, once", 1, went.size)
    val c = went.head
    // (Each a health of their own, mended a little alike while the fight wore off)
    assertEquals("each in their place, with their health", Seq(0, 1, 2, 3, 5).map(i => (i, party(i).getHealth)),
      c.hires.map(h => (h.place, h.health)))
    assertEquals(5, c.hires.map(_.health).distinct.size)
    assertTrue("none of them left behind", party.forall(h => !m.instance.registry.contains(h.getId)))
    val there = ZoneSpec.carriedFrom(ZoneSpec.carriedJson(c))
    assertEquals(c.hires, there.hires)
    val across = zone(clock)
    val q = across.arrive(CharacterId.Wizard, new Position(120, 120), there, p.getId)
    val them = (0 until Hireling.MostAtOnce).map(i => across.instance.hirelingOf(q.getId, i))
    assertEquals("in the places they had", Seq(true, true, true, true, false, true), them.map(_ != null))
    assertEquals(c.hires.map(_.health), them.flatMap(Option(_)).map(_.getHealth))
    val spots = them.flatMap(Option(_)).map(where)
    assertEquals(s"each on a cell of their own: $spots", spots.size, spots.distinct.size)
    assertFalse("none on their hirer's", spots.contains(where(q)))
    assertEquals("their hirer told each place as it stands here",
      (0 until Hireling.MostAtOnce).map(i => (i, if (them(i) != null) them(i).getId else null)),
      told(across.tcpSent(q)).map(g => (g.getPlace, g.getWho)))
    // A party carried in that says a place twice, or one no party has, is held to what one may be
    val odd = Carried(CharacterId.Wizard.id, 100, hires = Seq(CarriedHire(1, CharacterId.Monk.id, 60000L, 40),
      CarriedHire(1, CharacterId.Monk.id, 60000L, 40), CarriedHire(9, CharacterId.Monk.id, 60000L, 40)))
    assertEquals(Seq(1), ZoneSpec.carriedFrom(ZoneSpec.carriedJson(odd)).hires.map(_.place))
  }

  @Test def aPartyOfSixWalksWithTheirHirerEachInAPlaceOfTheirOwnAndASeventhIsRefused(): Unit = Sim() { clock =>
    val m = zone(clock)
    val p = m.join(CharacterId.Wizard, Tx, Ty + 30)
    give(m, p, Hireling.Price * (Hireling.MostAtOnce + 1))
    val party = (0 until Hireling.MostAtOnce).map(_ => hired(m, p, gold = 0))
    assertEquals("each in a place of their own, in the order hired", party,
      (0 until Hireling.MostAtOnce).map(m.instance.hirelingOf(p.getId, _)))
    assertEquals("each paid for", Hireling.Price, m.instance.goldOf(p.getId))
    assertEquals("nobody counts them as players", 1, m.instance.playerCount)
    // A seventh: refused, nothing taken
    val t = standBy(m, p)
    m.clearSent()
    assertEquals(Seq(ShopRefusal.PARTY_FULL), refusals(hire(m, p, t.player.getId)))
    assertEquals(Hireling.Price, m.instance.goldOf(p.getId))
    assertEquals(party, m.instance.hirelingsOf(p.getId))
    // They follow, none of them on another's cell or their hirer's
    at(p, Wx, Wy)
    party.zipWithIndex.foreach { case (h, i) => at(h, Wx - 10 - i % 3, Wy + 6 + i / 3) }
    m.advance(4000)
    val spots = cellsOf(m, p)
    assertEquals(s"each on a cell of their own: $spots", spots.size, spots.distinct.size)
    assertFalse("none on their hirer's", spots.contains(where(p)))
    assertTrue(s"all of them near: ${party.map(cells(p, _))}", party.forall(cells(p, _) <= Hireling.FollowCells + 2.5))
    // Moving on and stopping again, the same
    at(p, Wx + 8, Wy - 8)
    m.advance(4000)
    val again = cellsOf(m, p)
    assertEquals(s"each on a cell of their own: $again", again.size, again.distinct.size)
    // Put down beside them, far behind: each on a cell of their own
    at(p, Wx + 60, Wy + 60)
    m.advance(150)
    val down = cellsOf(m, p)
    assertEquals(s"each on a cell of their own: $down", down.size, down.distinct.size)
    assertTrue(s"beside them: ${party.map(cells(p, _))}", party.forall(cells(p, _) <= 5))
    // One let go by their place: that place free, and hired again
    m.clearSent()
    assertEquals(Seq((2, HireChange.DISMISSED)), told(dismiss(m, p, 2)).map(g => (g.getPlace, g.getWord)))
    assertNull(m.instance.hirelingOf(p.getId, 2))
    assertFalse(m.instance.registry.contains(party(2).getId))
    assertEquals(Hireling.MostAtOnce - 1, m.instance.hirelingsOf(p.getId).size)
    at(p, Tx, Ty + 30)
    val again2 = hired(m, p, gold = 0)
    assertSame("in the place let go", again2, m.instance.hirelingOf(p.getId, 2))
    // A place no party has: refused, nothing said, nobody let go
    m.clearSent()
    assertTrue(told(dismiss(m, p, Hireling.MostAtOnce)).isEmpty)
    assertTrue(told(dismiss(m, p, -1)).isEmpty)
    assertEquals(Hireling.MostAtOnce, m.instance.hirelingsOf(p.getId).size)
  }

  @Test def aFightOfOneOfThePartyIsAllOfTheirs(): Unit = Sim() { clock =>
    val m = zone(clock)
    val p = m.join(CharacterId.Wizard, Tx, Ty + 30)
    give(m, p, Hireling.Price * 3)
    val party = (0 until 3).map(_ => hired(m, p, gold = 0))
    val striker = tough(m.join(CharacterId.Spaceman, Wx + 6, Wy))
    val bystander = tough(m.join(CharacterId.Monk, Wx - 6, Wy))
    at(p, Wx, Wy)
    party.zipWithIndex.foreach { case (h, i) => at(h, Wx + 1 - i, Wy + 2) }
    val gi = m.instance
    m.advance(300)
    // A blow on one of them: the striker is a fight of every one of theirs, and theirs land on them
    gi.registry.struck(striker.getId, party(2), 5)
    m.advance(150)
    assertEquals("all of them go after the striker", Seq(0, 1, 2).map(_ => striker), (0 until 3).map(gi.hireStateOf(p.getId, _).target))
    assertTrue("all of theirs land on them", party.forall(h => !gi.isTeammate(h.getId, striker.getId)))
    assertTrue("and still on nobody else", party.forall(h => gi.isTeammate(h.getId, bystander.getId)))
    assertTrue("nor on one another", party.forall(a => party.forall(b => (a eq b) || gi.isTeammate(a.getId, b.getId))))
    // A rat striking one of them: every one of them is after it
    val rat = mobs(m).head.player
    at(rat, Wx + 2, Wy + 4)
    gi.registry.struck(rat.getId, party(1), 5)
    assertTrue("a rat in a fight with one is a fight of all of theirs", (0 until 3).forall(i => gi.hireStateOf(p.getId, i).foe eq rat))
  }

  @Test def aKilledHirelingsPlaceIsFreeAtOnce(): Unit = Sim() { clock =>
    val m = zone(clock)
    val p = m.join(CharacterId.Wizard, Tx, Ty + 30)
    val other = m.join(CharacterId.Spaceman, Wx + 6, Wy)
    give(m, p, Hireling.Price * Hireling.MostAtOnce)
    val party = (0 until Hireling.MostAtOnce).map(_ => hired(m, p, gold = 0))
    val h = party(4)
    at(p, Wx - 6, Wy + 6)
    at(h, Wx + 2, Wy)
    h.setHealth(1)
    m.clearSent()
    m.tickUntilGone(m.launch(other, ProjectileType.NORMAL, -1f, 0f))
    assertTrue("struck down", h.isDead)
    assertEquals("their hirer told which", Seq((4, HireChange.FELL, null)),
      told(m.tcpSent(p)).map(g => (g.getPlace, g.getWord, g.getWho)))
    assertTrue("lying where they fell a moment", m.instance.registry.contains(h.getId))
    assertNull("their place free at once", m.instance.hirelingOf(p.getId, 4))
    give(m, p, Hireling.Price)
    at(p, Tx, Ty + 30)
    val next = hired(m, p, gold = 0)
    assertSame("hired into it", next, m.instance.hirelingOf(p.getId, 4))
    m.advance(Hireling.FallenMs + 200)
    assertFalse("the fallen gone", m.instance.registry.contains(h.getId))
    assertSame("and their place still the new one's", next, m.instance.hirelingOf(p.getId, 4))
  }

  @Test def aHirelingGoesWithAHirerWhoLeaves(): Unit = Sim() { clock =>
    val m = zone(clock)
    val p = m.join(CharacterId.Wizard, Tx, Ty + 30)
    val h = hired(m, p)
    m.instance.handler.removePlayer(p.getId)
    assertFalse(m.instance.registry.contains(h.getId))
    assertEquals(0, m.instance.playerCount)
  }

  @Test def aMatchHasNoHirelings(): Unit = Sim() { clock =>
    // A lobby's match on a map with a town: no townsfolk, nothing hired, nothing said
    val m = zone(clock, persistent = false)
    val p = m.join(CharacterId.Wizard, Tx, Ty)
    assertTrue(hire(m, p, Townsfolk.id(0)).isEmpty)
    assertNull(m.instance.hirelingOf(p.getId))
  }
}
