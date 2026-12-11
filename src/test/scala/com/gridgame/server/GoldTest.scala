package com.gridgame.server

import com.gridgame.common.model.{Gold => Coin, _}
import com.gridgame.common.protocol._
import com.gridgame.server.cluster.ZoneSpec
import com.gridgame.server.game.{Carried, ChestState, GoldPile, MobState, ZoneRules}
import org.junit.Assert._
import org.junit.Test

import java.util.UUID
import scala.collection.mutable

/**
 * Gold in the MMO's world as a zone's server keeps it (design/mmo.md, *Gold*, *The chest*;
 * server/game `Gold`, `Chests`), on a clock of the test's own: a mob's gold on the ground where it
 * fell, more for a mob that is harder to kill, for whoever walks over it first, once it has settled
 * and from no further than its reach, the nearest of two, never a mob or the dead, gone when it has
 * lain too long; whoever dies dropping all they carry the same way; a quest's pay as it is handed
 * in; a purse told to its player alone, carried through a gate, told to an arrival, forgotten with a
 * leaver. And the
 * zone's chest: one, at one of its map's spots, its guards round it; opened only by someone standing
 * by it with every guard dead, once, its gold theirs; the next somewhere else when its time is up and
 * nobody is near; told to whoever is in sight; and none of it in a match.
 */
class GoldTest {
  private val Size = 420
  // The zone's giver, its mobs' camp, and the three spots its chest may stand at: each further from
  // every other than a camp wakes from, so whoever stands at one is near none of the rest
  private val Nx = 20
  private val Ny = 20
  private val Cx = 160
  private val Cy = 160
  private val Spots = Seq(ChestSpot(330, 60), ChestSpot(60, 330), ChestSpot(340, 340))
  // Out in the middle, near nothing: more than Mob.WakeCells from every spot
  private val Away = (210, 210)

  private val Rats = QuestDef.get(0)
  private val Rat = CharacterDef.get(CharacterId.GiantRat)
  private val Yeti = CharacterDef.get(CharacterId.Yeti)

  private def map(mob: String = "GiantRat", count: Int = 3, gates: Seq[Gate] = Nil, camps: Boolean = true,
                  spots: Seq[ChestSpot] = Spots): WorldData = {
    val tiles = Array.fill[Tile](Size, Size)(Tile.Grass)
    new WorldData("gold", Size, Size, tiles, Seq(new Position(8, 8)), "sky", Nil, gates, null,
      if (camps) Seq(Camp(Cx, Cy, 6, mob, count)) else Nil, Seq(Npc("aldric", Nx, Ny)), spots)
  }

  private def zone(clock: com.gridgame.common.GameClock.Manual, on: WorldData = map(), byRange: Boolean = false): SimMatch = {
    val m = new SimMatch(clock, on, persistent = true, byRange = byRange)
    m.instance.mobRandom = new java.util.Random(7)
    m.instance.chestRandom = new java.util.Random(11)
    m
  }

  private var seq = 0
  private def send(m: TestMatch, p: Player, packet: Packet): Unit = {
    assertFalse("nothing of it is anyone else's to hear",
      m.instance.handler.processPacket(PacketSerializer.deserialize(packet.serialize()), null, null))
  }
  /** `p` asks to open chest `id`, as their client would: what they were sent of gold since. */
  private def open(m: TestMatch, p: Player, id: Int): Seq[GoldPacket] = {
    seq += 1
    send(m, p, GoldPacket.open(seq, p.getId, id))
    gold(m, p)
  }
  private def gold(m: TestMatch, p: Player): Seq[GoldPacket] = m.tcpSent(p).collect { case g: GoldPacket => g }
  private def at(p: Player, x: Int, y: Int): Unit = p.setPosition(new Position(x, y))
  private def by(p: Player, c: ChestState): Unit = at(p, c.spot.x + 1, c.spot.y + 1)
  private def campMobs(m: SimMatch): Seq[MobState] = m.instance.mobCamps.filterNot(_.guard).flatMap(_.mobs).toSeq
  private def guards(c: ChestState): Seq[MobState] = if (c.guard == null) Nil else c.guard.mobs.toSeq

  /** What `p` was told of their purse: all of it, what was earned, from what. */
  private def purses(packets: Seq[GoldPacket]): Seq[(Int, Int, Byte)] =
    packets.collect { case g if g.getAction == GoldAction.PURSE => (g.getTotal, g.getAmount, g.getWord) }
  private def refusals(packets: Seq[GoldPacket]): Seq[Byte] =
    packets.collect { case g if g.getAction == GoldAction.REFUSED => g.getWord }
  /** Each word on the chest: its number, where, how many guard it. */
  private def chests(packets: Seq[GoldPacket]): Seq[(Int, Int, Int, Int)] =
    packets.collect { case g if g.getAction == GoldAction.CHEST => (g.getChest, g.getX, g.getY, g.getWord.toInt) }
  private def opened(packets: Seq[GoldPacket]): Seq[GoldPacket] = packets.filter(_.getAction == GoldAction.OPENED)

  /** `killer` kills `mob` with a shot of theirs, standing beside it, and is put back where they were. */
  private def kill(m: SimMatch, killer: Player, mob: MobState): Position = {
    val back = killer.getPosition
    val mp = mob.player.getPosition
    at(killer, mp.getX + 2, mp.getY)
    mob.player.setHealth(1)
    m.launch(killer, ProjectileType.NORMAL, -1f, 0f)
    var ticks = 0
    while (!mob.player.isDead && ticks < 40) { m.tick(); ticks += 1 }
    assertTrue("the mob was killed", mob.player.isDead)
    killer.setPosition(back)
    killer.setHealth(killer.getMaxHealth)
    mp
  }
  private def killOne(m: SimMatch, killer: Player): Position =
    kill(m, killer, campMobs(m).find(!_.player.isDead).getOrElse(throw new AssertionError("no mob left alive")))

  /** Each word of gold on the ground: its number, where, how much. */
  private def pilesTold(packets: Seq[GoldPacket]): Seq[(Int, Int, Int, Int)] =
    packets.collect { case g if g.getAction == GoldAction.PILE => (g.getPile, g.getX, g.getY, g.getAmount) }
  /** ...and of its going: its number, who took it (null: nobody), how much. */
  private def takenTold(packets: Seq[GoldPacket]): Seq[(Int, UUID, Int)] =
    packets.collect { case g if g.getAction == GoldAction.TAKEN =>
      (g.getPile, if (g.getPlayerId == new UUID(0L, 0L)) null else g.getPlayerId, g.getAmount) }
  private def lying(m: TestMatch): Seq[GoldPile] = m.instance.goldLying

  /** The match's next tick, `ms` later: no clock of it but the projectile's runs, so no mob stirs. */
  private def tickAfter(m: SimMatch, ms: Long): Unit = { m.clock.advance(ms); m.tick() }

  /** `p` is killed where they stand, by a shot of someone three cells off (out of gold's reach), who
    * is then gone from the match. */
  private def dies(m: SimMatch, p: Player): Unit = {
    val at = p.getPosition
    val shooter = m.join(CharacterId.Spaceman, at.getX + 3, at.getY)
    p.setHealth(1)
    m.launch(shooter, ProjectileType.NORMAL, -1f, 0f)
    var ticks = 0
    while (!p.isDead && ticks < 40) { m.tick(); ticks += 1 }
    assertTrue("they died", p.isDead)
    m.instance.handler.removePlayer(shooter.getId)
  }

  /** `amount` of gold into `p`'s purse the way any comes off the ground: laid where they stand, and
    * taken once it has settled. */
  private def give(m: SimMatch, p: Player, amount: Int): Unit = {
    val had = m.instance.goldOf(p.getId)
    val at = p.getPosition
    m.instance.layGold(at.getX, at.getY, amount)
    tickAfter(m, Coin.SettleMs)
    assertEquals(had + amount, m.instance.goldOf(p.getId))
  }
  private def killGuards(m: SimMatch, killer: Player): Unit = guards(m.instance.chest).foreach(g => if (!g.player.isDead) kill(m, killer, g))

  // ── What a mob drops, and a quest pays ───────────────────────────────────

  @Test def aMobsGoldFallsWhereItDiedForWhoeverTakesIt(): Unit = Sim() { clock =>
    val m = zone(clock)
    val p = m.join(CharacterId.Wizard, Nx + 1, Ny)
    val other = m.join(CharacterId.Spaceman, Nx + 2, Ny)
    val worth = Coin.droppedBy(Rat)
    assertTrue(worth > 0)
    m.clearSent()
    val fell = killOne(m, p)
    // On the ground where it fell, and in nobody's purse: not its killer's either
    val pile = lying(m).head
    assertEquals(1, lying(m).size)
    assertEquals((fell.getX, fell.getY, worth), (pile.x, pile.y, pile.amount))
    assertEquals(0, m.instance.goldOf(p.getId))
    val told = gold(m, p)
    assertEquals("everyone who can see it is told it lies there", Seq((pile.id, pile.x, pile.y, worth)), pilesTold(told))
    assertEquals("just fallen", 0, told.find(_.getAction == GoldAction.PILE).get.getTotal)
    assertTrue("and nobody has been paid", purses(told).isEmpty)
    assertEquals(Seq((pile.id, pile.x, pile.y, worth)), pilesTold(gold(m, other)))
    // Whoever walks over it first has it: someone who never touched the rat
    at(other, pile.x + 1, pile.y)
    tickAfter(m, Coin.SettleMs)
    val theirs = gold(m, other)
    assertEquals("all they have, what they picked up, off the ground", Seq((worth, worth, GoldSource.GROUND)), purses(theirs))
    val word = theirs.find(_.getAction == GoldAction.PURSE).get
    assertEquals("where it lay", (pile.x, pile.y), (word.getX, word.getY))
    assertEquals(Seq((pile.id, other.getId, worth)), takenTold(theirs))
    assertEquals(worth, m.instance.goldOf(other.getId))
    assertTrue("off the ground", lying(m).isEmpty)
    // Its killer is told it has gone, and has none of it
    val killers = gold(m, p)
    assertEquals(Seq((pile.id, other.getId, worth)), takenTold(killers))
    assertTrue(purses(killers).isEmpty)
    assertEquals(0, m.instance.goldOf(p.getId))
    // Nothing is taken twice
    at(p, pile.x, pile.y)
    tickAfter(m, Coin.SettleMs)
    assertEquals(0, m.instance.goldOf(p.getId))
  }

  @Test def aMobThatIsHarderToKillDropsMore(): Unit = Sim() { clock =>
    val m = zone(clock, map(mob = "Yeti"))
    val p = m.join(CharacterId.Wizard, Nx + 1, Ny)
    killOne(m, p)
    assertEquals(Seq(Coin.droppedBy(Yeti)), lying(m).map(_.amount))
    assertTrue("a yeti's is several rats'", Coin.droppedBy(Yeti) >= 3 * Coin.droppedBy(Rat))
  }

  @Test def goldIsTakenOnlyOnceItHasSettledAndFromWithinItsReach(): Unit = Sim() { clock =>
    val m = zone(clock)
    val p = m.join(CharacterId.Wizard, 100, 100)
    // Standing on it as it falls: not theirs until it has lain its moment
    m.instance.layGold(100, 100, 40)
    tickAfter(m, Coin.SettleMs - 1)
    assertEquals("a millisecond early", 0, m.instance.goldOf(p.getId))
    tickAfter(m, 1)
    assertEquals(40, m.instance.goldOf(p.getId))
    // From its reach and no further: two cells along, not three; a cell each way, not two each way
    def taken(dx: Int, dy: Int): Boolean = {
      val before = m.instance.goldOf(p.getId)
      val pile = m.instance.layGold(200, 200, 10)
      at(p, 200 + dx, 200 + dy)
      tickAfter(m, Coin.SettleMs)
      val took = m.instance.goldOf(p.getId) == before + 10
      // (what wasn't taken is cleared away for the next)
      at(p, 200, 200); m.tick()
      assertFalse(lying(m).exists(_.id == pile.id))
      took
    }
    assertEquals(2, Coin.PickupCells)
    assertTrue(taken(2, 0))
    assertTrue(taken(0, -2))
    assertTrue(taken(1, 1))
    assertFalse("a cell too far", taken(3, 0))
    assertFalse(taken(2, 2))
    assertFalse(taken(0, 3))
  }

  @Test def theNearerOfTwoTakesIt(): Unit = Sim() { clock =>
    val m = zone(clock)
    // Two within reach of both piles, each nearer one of them: whichever of the two the tick looks
    // at first, each pile goes to whoever is nearer it
    val left = m.join(CharacterId.Wizard, 100, 100)
    val right = m.join(CharacterId.Spaceman, 103, 100)
    m.instance.layGold(101, 100, 55)
    m.instance.layGold(102, 100, 21)
    tickAfter(m, Coin.SettleMs)
    assertEquals(55, m.instance.goldOf(left.getId))
    assertEquals(21, m.instance.goldOf(right.getId))
    // and the same the other way round
    m.instance.layGold(102, 100, 3)
    m.instance.layGold(101, 100, 4)
    tickAfter(m, Coin.SettleMs)
    assertEquals(59, m.instance.goldOf(left.getId))
    assertEquals(24, m.instance.goldOf(right.getId))
    // One out of reach has none of it, however near the other is to its edge
    val far = m.join(CharacterId.Ranger, 200, 203)
    val near = m.join(CharacterId.Paladin, 200, 198)
    m.instance.layGold(200, 200, 9)
    tickAfter(m, Coin.SettleMs)
    assertEquals(9, m.instance.goldOf(near.getId))
    assertEquals(0, m.instance.goldOf(far.getId))
  }

  @Test def noMobAndNobodyDeadTakesGold(): Unit = Sim() { clock =>
    val m = zone(clock)
    val p = m.join(CharacterId.Wizard, Nx + 1, Ny)
    // Among a camp's living rats: it lies there
    val rat = campMobs(m).head.player.getPosition
    val pile = m.instance.layGold(rat.getX, rat.getY, 25)
    tickAfter(m, Coin.SettleMs)
    tickAfter(m, 1000)
    assertEquals("still on the ground", Seq(pile.id), lying(m).map(_.id))
    // The dead lie on it and take nothing
    at(p, pile.x, pile.y)
    p.setHealth(0)
    tickAfter(m, 1000)
    assertEquals(0, m.instance.goldOf(p.getId))
    assertEquals(Seq(pile.id), lying(m).map(_.id))
    // Alive again, it is theirs
    p.setHealth(p.getMaxHealth)
    m.tick()
    assertEquals(25, m.instance.goldOf(p.getId))
    // Nor does whoever is on their way out through a gate: their purse went as they stepped onto its pad
    val more = m.instance.layGold(pile.x, pile.y, 40)
    assertTrue(p.startCrossing())
    tickAfter(m, Coin.SettleMs)
    assertEquals(Seq(more.id), lying(m).map(_.id))
    assertEquals(25, m.instance.goldOf(p.getId))
  }

  @Test def goldThatLiesTooLongIsGone(): Unit = Sim() { clock =>
    val m = zone(clock)
    val p = m.join(CharacterId.Wizard, 100, 100)
    val pile = m.instance.layGold(150, 150, 30)
    m.clearSent()
    tickAfter(m, Coin.LiesMs - 1)
    assertEquals("to its last millisecond", Seq(pile.id), lying(m).map(_.id))
    tickAfter(m, 1)
    assertTrue(lying(m).isEmpty)
    assertEquals("taken by nobody, and everyone told", Seq((pile.id, null, 30)), takenTold(gold(m, p)))
    assertEquals(0, m.instance.goldOf(p.getId))
    // Walked to after, there is nothing there
    at(p, 150, 150)
    m.tick()
    assertEquals(0, m.instance.goldOf(p.getId))
  }

  @Test def onlySoManyPilesLieAtOnceAndTheOldestGoes(): Unit = Sim() { clock =>
    val m = zone(clock)
    val p = m.join(CharacterId.Wizard, Nx, Ny)
    val first = m.instance.layGold(100, 100, 1)
    clock.advance(10)
    val made = (1 until Coin.MostPiles).map { i => m.instance.layGold(100 + i % 50 * 4, 104 + i / 50 * 4, 1) }
    assertEquals(Coin.MostPiles, lying(m).size)
    m.clearSent()
    clock.advance(10)
    val last = m.instance.layGold(60, 60, 9)
    assertEquals("no more than lie at once", Coin.MostPiles, lying(m).size)
    assertFalse("the one that lay longest made way", lying(m).exists(_.id == first.id))
    assertTrue(lying(m).exists(_.id == last.id) && made.forall(x => lying(m).exists(_.id == x.id)))
    assertEquals(Seq((first.id, null, 1)), takenTold(gold(m, p)))
  }

  @Test def goldThatFallsWhereNobodyCanStandLiesOnTheGroundBeside(): Unit = Sim() { clock =>
    val on = map()
    for (y <- 100 to 104; x <- 100 to 104) on.setTile(x, y, Tile.Water)
    val m = zone(clock, on)
    val edge = m.instance.layGold(100, 102, 12)
    assertTrue(s"beside the water: (${edge.x},${edge.y})", on.isWalkable(edge.x, edge.y) && Math.abs(edge.x - 100) <= 1 && Math.abs(edge.y - 102) <= 1)
    val middle = m.instance.layGold(102, 102, 12)
    assertTrue(s"on the bank nearest: (${middle.x},${middle.y})",
      on.isWalkable(middle.x, middle.y) && Math.max(Math.abs(middle.x - 102), Math.abs(middle.y - 102)) == 3)
    val open = m.instance.layGold(200, 200, 12)
    assertEquals("on open ground, where it fell", (200, 200), (open.x, open.y))
  }

  @Test def whoeverDiesDropsAllTheirGoldWhereTheyFell(): Unit = Sim() { clock =>
    val m = zone(clock)
    val p = m.join(CharacterId.Wizard, 200, 100)
    val killer = m.join(CharacterId.Spaceman, 240, 100)
    give(m, p, 300)
    give(m, p, 41)
    m.clearSent()
    // Killed by a shot of someone a few cells off
    at(killer, 203, 100)
    p.setHealth(1)
    m.launch(killer, ProjectileType.NORMAL, -1f, 0f)
    var ticks = 0
    while (!p.isDead && ticks < 40) { m.tick(); ticks += 1 }
    assertTrue(p.isDead)
    val fell = p.getPosition
    assertEquals("their purse is empty", 0, m.instance.goldOf(p.getId))
    val told = gold(m, p)
    assertEquals("and they are told what they dropped", Seq((0, 341, GoldSource.DROPPED)), purses(told))
    val pile = lying(m).head
    assertEquals("all of it, where they fell", (1, fell.getX, fell.getY, 341), (lying(m).size, pile.x, pile.y, pile.amount))
    assertEquals(Seq((pile.id, pile.x, pile.y, 341)), pilesTold(told))
    assertEquals(Seq((pile.id, pile.x, pile.y, 341)), pilesTold(gold(m, killer)))
    assertEquals("nothing is the killer's for the kill", 0, m.instance.goldOf(killer.getId))
    val lines = m.instance.journal.lines.mkString("\n")
    assertTrue(lines, lines.contains("dropped 341 gold"))
    // Dead beside it, they take none of it back; whoever walks over it has it all
    tickAfter(m, Coin.SettleMs)
    assertEquals(0, m.instance.goldOf(p.getId))
    at(killer, pile.x + 1, pile.y + 1)
    m.tick()
    assertEquals(341, m.instance.goldOf(killer.getId))
    assertEquals(Seq((341, 341, GoldSource.GROUND)), purses(gold(m, killer)))
    assertTrue(lying(m).isEmpty)
  }

  @Test def whoeverDiesOnTheirWayThroughAGateDropsNothingTheyCarriedThrough(): Unit = Sim() { clock =>
    // Their purse went with them as they stepped onto its pad: spilled here as well, it was gold twice over
    val m = zone(clock)
    val p = m.join(CharacterId.Wizard, 200, 100)
    give(m, p, 120)
    assertTrue(p.startCrossing())
    dies(m, p)
    assertEquals("nothing dropped", Nil, lying(m))
  }

  @Test def gettingBackToWhereYouFellFirstIsGettingItBack(): Unit = Sim() { clock =>
    val m = zone(clock)
    val p = m.join(CharacterId.Wizard, 200, 100)
    give(m, p, 120)
    dies(m, p)
    assertEquals(0, m.instance.goldOf(p.getId))
    val pile = lying(m).head
    assertEquals(120, pile.amount)
    // Back alive, away at first, then on it: theirs again
    p.setHealth(p.getMaxHealth)
    at(p, 100, 300)
    tickAfter(m, 5000)
    assertEquals(0, m.instance.goldOf(p.getId))
    at(p, pile.x, pile.y)
    m.tick()
    assertEquals(120, m.instance.goldOf(p.getId))
  }

  @Test def someoneWithNoGoldDropsNothing(): Unit = Sim() { clock =>
    val m = zone(clock)
    val p = m.join(CharacterId.Wizard, 200, 100)
    m.clearSent()
    dies(m, p)
    assertTrue(lying(m).isEmpty)
    assertTrue("and is told nothing of it", gold(m, p).isEmpty)
  }

  @Test def goldOnTheGroundIsToldOnlyToWhoeverIsInSightOfIt(): Unit = Sim() { clock =>
    val m = zone(clock, byRange = true)
    val p = m.arrive(CharacterId.Wizard, new Position(Away._1, Away._2))
    val far = m.arrive(CharacterId.Spaceman, new Position(Nx + 2, Ny + 2))
    val never = m.arrive(CharacterId.Ranger, new Position(Nx + 4, Ny + 2))
    clock.advance(Crossing.SafeMs + 100)
    m.tick(3)
    gold(m, p); gold(m, far); gold(m, never)
    // It falls in sight of one of them
    val pile = m.instance.layGold(Away._1 + 6, Away._2, 34)
    m.tick()
    assertEquals(Seq((pile.id, pile.x, pile.y, 34)), pilesTold(gold(m, p)))
    assertTrue("nothing of it from across the zone", gold(m, far).isEmpty)
    // Someone walking into sight of it later is told it lies there, and for how long it has
    clock.advance(7000)
    at(far, Away._1 - 8, Away._2)
    m.tick(3)
    val late = gold(m, far).filter(_.getAction == GoldAction.PILE)
    assertEquals(Seq((pile.id, pile.x, pile.y, 34)), pilesTold(late))
    assertTrue(s"fallen ${late.head.getTotal}ms ago", late.head.getTotal >= 7000 && late.head.getTotal < 7400)
    assertTrue("and whoever saw it fall isn't told again", pilesTold(gold(m, p)).isEmpty)
    // Taken: both see it go, and only the taker is paid
    at(far, pile.x, pile.y)
    m.tick(2)
    assertEquals(Seq((pile.id, far.getId, 34)), takenTold(gold(m, p)))
    val theirs = gold(m, far)
    assertEquals(Seq((pile.id, far.getId, 34)), takenTold(theirs))
    assertEquals(Seq((34, 34, GoldSource.GROUND)), purses(theirs))
    assertTrue("and whoever was never in sight of it heard none of it", gold(m, never).isEmpty)
  }

  @Test def aQuestPaysItsGoldAsItIsHandedInAndNotBefore(): Unit = Sim() { clock =>
    val m = zone(clock)
    val p = m.join(CharacterId.Wizard, Nx + 1, Ny)
    def ask(action: Byte): Seq[Packet] = {
      seq += 1
      send(m, p, new QuestPacket(seq, p.getId, action, Rats.id))
      m.tcpSent(p)
    }
    ask(QuestAction.ACCEPT)
    m.instance.questLogOf(p.getId).set(Rats.id, QuestState.Active, Rats.count - 1)
    val short = ask(QuestAction.TURN_IN)
    assertTrue("a kill short: refused, and nothing paid", short.collect { case g: GoldPacket => g }.isEmpty)
    assertEquals(0, m.instance.goldOf(p.getId))
    m.instance.questLogOf(p.getId).set(Rats.id, QuestState.Active, Rats.count)
    val heard = ask(QuestAction.TURN_IN)
    assertTrue(Rats.reward > 0)
    val paid = heard.collect { case g: GoldPacket => g }
    assertEquals("its reward, from a quest", Seq((Rats.reward, Rats.reward, GoldSource.QUEST)), purses(paid))
    assertEquals("earned where its giver stands", (Nx, Ny), (paid.head.getX, paid.head.getY))
    assertTrue("said after the quest is said done", heard.indexWhere(_.isInstanceOf[QuestPacket]) < heard.indexWhere(_.isInstanceOf[GoldPacket]))
    assertEquals(Rats.reward, m.instance.goldOf(p.getId))
    // Handed in once: asked again, nothing more
    assertTrue(ask(QuestAction.TURN_IN).collect { case g: GoldPacket => g }.isEmpty)
    assertEquals(Rats.reward, m.instance.goldOf(p.getId))
  }

  @Test def aPurseIsCarriedThroughAGateAndToldToAnArrival(): Unit = Sim() { clock =>
    val gate = Gate("east", "wildwood", "west", Size - 6, 100, 6, 7, Size - 12, 103)
    val m = zone(clock, map(gates = Seq(gate)))
    val went = mutable.Buffer[Carried]()
    m.instance.zone = new ZoneRules {
      def shut(zone: String): Byte = 0
      def crossed(player: Player, g: Gate, carried: Carried): Unit = went += carried
      def moved(player: Player, carried: Carried): Unit = went += carried
      def killedFromAfar(killerId: UUID, victimId: UUID, victimCharacter: Byte): Unit = ()
    }
    // Arriving at the hub afresh: told they have nothing, quietly
    val p = m.arrive(CharacterId.Wizard)
    assertEquals(Seq((0, 0, GoldSource.SYNC)), purses(gold(m, p)))
    clock.advance(Crossing.SafeMs + 100)
    val had = 77
    give(m, p, 50)
    give(m, p, 27)
    assertEquals(had, m.instance.goldOf(p.getId))
    // Out through the gate, a while after the fight
    at(p, gate.padX - 1, gate.padY + 3)
    clock.advance(5000)
    assertTrue("the step onto the pad is taken", m.move(p, gate.padX, gate.padY + 3, gapMs = 100) || went.nonEmpty)
    assertEquals("gone through, once", 1, went.size)
    assertEquals("carrying their gold", had, went.head.gold)
    assertEquals("which this zone no longer keeps", 0, m.instance.goldOf(p.getId))
    // As the control link carries it, and back
    assertEquals(had, ZoneSpec.carriedFrom(ZoneSpec.carriedJson(went.head)).gold)
    assertFalse("an empty purse says nothing", ZoneSpec.carriedJson(went.head.copy(gold = 0)).has("gold"))
    assertEquals(0, ZoneSpec.carriedFrom(ZoneSpec.carriedJson(went.head.copy(gold = 0))).gold)
    // The zone across puts it back, and says so quietly
    val across = zone(clock)
    val q = across.arrive(CharacterId.Wizard, new Position(40, 40), went.head, p.getId)
    assertEquals(had, across.instance.goldOf(q.getId))
    assertEquals(Seq((had, 0, GoldSource.SYNC)), purses(gold(across, q)))
    // and it goes on from there
    clock.advance(Crossing.SafeMs + 100)
    give(across, q, 5)
    assertEquals(had + 5, across.instance.goldOf(q.getId))
  }

  @Test def aLeaversGoldIsForgotten(): Unit = Sim() { clock =>
    val m = zone(clock)
    val p = m.arrive(CharacterId.Wizard)
    clock.advance(Crossing.SafeMs + 100)
    give(m, p, 19)
    assertTrue(m.instance.goldOf(p.getId) > 0)
    m.instance.handler.removePlayer(p.getId)
    assertEquals(0, m.instance.goldOf(p.getId))
    // Back in at the hub afresh: nothing of the last visit
    val again = m.arrive(CharacterId.Wizard, id = p.getId)
    assertEquals(Seq((0, 0, GoldSource.SYNC)), purses(gold(m, again)))
  }

  @Test def aPurseHoldsNoMoreThanAPurseHolds(): Unit = {
    assertEquals(Coin.Most, Coin.plus(Coin.Most - 3, 10))
    assertEquals(Coin.Most, Coin.plus(Coin.Most, Int.MaxValue))
    assertEquals("nothing is taken by earning less than nothing", 40, Coin.plus(40, -5))
    assertEquals(47, Coin.plus(40, 7))
  }

  // ── The chest ────────────────────────────────────────────────────────────

  @Test def aWorldBeginsWithOneChestAtOneOfItsSpotsWithItsGuardsRoundIt(): Unit = Sim() { clock =>
    val m = zone(clock)
    val c = m.instance.chest
    assertNotNull("a chest stands from the first moment", c)
    assertTrue("at one of the map's spots", Spots.contains(c.spot))
    assertTrue(s"holding ${c.gold}", c.gold >= Chest.GoldLeast && c.gold <= Chest.GoldMost)
    assertEquals(1, c.id)
    // One more of the zone's mob than a camp of it has, alive, round the chest and not on it
    val gs = guards(c)
    assertEquals(Chest.guards(3), gs.size)
    assertEquals(4, gs.size)
    assertEquals(gs.size, c.guardsAlive)
    gs.foreach { g =>
      assertEquals(Rat.id.id, g.player.getCharacterId)
      assertTrue("a mob, by its id", Mob.is(g.player.getId))
      val pos = g.player.getPosition
      assertTrue(s"within ${Chest.GuardCells} of it: $pos", c.spot.cellsFrom(pos.getX, pos.getY) <= Chest.GuardCells)
      assertTrue(s"and not on it or beside it: $pos",
        Math.max(Math.abs(pos.getX - c.spot.x), Math.abs(pos.getY - c.spot.y)) > Chest.GuardsClearCells)
    }
    assertEquals("each on a cell of its own", gs.size, gs.map(g => (g.player.getPosition.getX, g.player.getPosition.getY)).distinct.size)
    assertEquals("the camp's mobs and the chest's, and nobody else", 3 + gs.size, m.instance.registry.size)
    assertEquals("none of them a player", 0, m.instance.playerCount)
    assertTrue(m.instance.journal.lines.mkString("\n"), m.instance.journal.lines.exists(_.contains(s"a chest of ${c.gold} gold stands at (${c.spot.x},${c.spot.y})")))
  }

  @Test def theChestIsOpenedOnlyByWhoeverStandsByItWithEveryGuardDead(): Unit = Sim() { clock =>
    val m = zone(clock)
    val c = m.instance.chest
    val p = m.join(CharacterId.Wizard, Away._1, Away._2)
    val other = m.join(CharacterId.Spaceman, Away._1 + 2, Away._2)
    m.clearSent()
    assertEquals("across the zone", Seq(ChestRefusal.TOO_FAR), refusals(open(m, p, c.id)))
    by(p, c)
    assertEquals("its guards alive", Seq(ChestRefusal.GUARDED), refusals(open(m, p, c.id)))
    assertEquals("a chest there isn't", Seq(ChestRefusal.GONE), refusals(open(m, p, c.id + 1)))
    // Every guard but one dead: still guarded
    guards(c).tail.foreach(g => kill(m, p, g))
    assertEquals(1, c.guardsAlive)
    m.clearSent()
    assertEquals(Seq(ChestRefusal.GUARDED), refusals(open(m, p, c.id)))
    kill(m, p, guards(c).head)
    assertEquals(0, c.guardsAlive)
    val before = m.instance.goldOf(p.getId)
    assertEquals("its guards' gold lies where each fell, for whoever takes it", guards(c).size, lying(m).size)
    assertTrue(lying(m).forall(_.amount == Coin.droppedBy(Rat)))
    assertEquals(0, before)
    // Dead, they open nothing; nor from a cell past the server's slack
    p.setHealth(0)
    m.clearSent()
    assertEquals(Seq(ChestRefusal.DEAD), refusals(open(m, p, c.id)))
    p.setHealth(p.getMaxHealth)
    val reach = Math.floor(Chest.OpenCells + Chest.OpenSlackCells).toInt
    at(p, c.spot.x + reach + 1, c.spot.y)
    assertEquals("a cell too far", Seq(ChestRefusal.TOO_FAR), refusals(open(m, p, c.id)))
    assertSame("still standing", c, m.instance.chest)
    at(p, c.spot.x + reach, c.spot.y)
    val heard = open(m, p, c.id)
    assertTrue(refusals(heard).isEmpty)
    assertEquals("all of it theirs, from the chest", Seq((before + c.gold, c.gold, GoldSource.CHEST)), purses(heard))
    assertEquals(before + c.gold, m.instance.goldOf(p.getId))
    val word = opened(heard)
    assertEquals(1, word.size)
    assertEquals("who opened it, which, where and what it held", (p.getId, c.id, c.spot.x, c.spot.y, c.gold),
      (word.head.getPlayerId, word.head.getChest, word.head.getX, word.head.getY, word.head.getAmount))
    assertNull("and it is gone", m.instance.chest)
    // Everyone else hears it opened, and is paid nothing
    val theirs = gold(m, other)
    assertEquals(Seq(p.getId), opened(theirs).map(_.getPlayerId))
    assertTrue(purses(theirs).isEmpty)
    assertEquals(0, m.instance.goldOf(other.getId))
    // Opened once
    assertEquals(Seq(ChestRefusal.GONE), refusals(open(m, p, c.id)))
    assertEquals(Seq(ChestRefusal.GONE), refusals(open(m, other, c.id)))
    assertEquals(before + c.gold, m.instance.goldOf(p.getId))
    val lines = m.instance.journal.lines.mkString("\n")
    assertTrue(lines, lines.contains("chest refused (guarded)"))
    assertTrue(lines, lines.contains(s"opened the chest at (${c.spot.x},${c.spot.y}): ${c.gold} gold"))
  }

  @Test def whoeverSeesTheChestIsToldHowManyGuardItAsTheyFallAndComeBack(): Unit = Sim() { clock =>
    val m = zone(clock)
    val c = m.instance.chest
    // Near enough that its camp is awake, further off than any of its guards looks or is led
    val p = m.join(CharacterId.Wizard, c.spot.x - 50, c.spot.y + 50 * (if (c.spot.y > Size / 2) -1 else 1))
    val n = guards(c).size
    m.advance(300)
    assertTrue("its guards' camp is awake", c.guard.awake)
    m.clearSent()
    kill(m, p, guards(c).head)
    assertEquals("one fewer", Seq((c.id, c.spot.x, c.spot.y, n - 1)), chests(gold(m, p)))
    kill(m, p, guards(c)(1))
    assertEquals(Seq((c.id, c.spot.x, c.spot.y, n - 2)), chests(gold(m, p)))
    // Its time dead over, a guard is back as any mob is, and the chest is guarded by one more
    m.advance(Mob.RespawnMs - 2000)
    assertEquals(n - 2, c.guardsAlive)
    assertTrue(chests(gold(m, p)).isEmpty)
    m.advance(2500)
    assertEquals("both back", n, c.guardsAlive)
    assertEquals(Seq(n - 1, n), chests(gold(m, p)).map(_._4))
  }

  @Test def anOpenedChestsGuardsStayDeadAndTheNextStandsSomewhereElse(): Unit = Sim() { clock =>
    val m = zone(clock)
    m.instance.chestAwayMs = 10000L
    val p = m.join(CharacterId.Wizard, Away._1, Away._2)
    var last = m.instance.chest
    val first = guards(last).map(_.player)
    for (round <- 1 to 6) {
      val c = m.instance.chest
      by(p, c)
      killGuards(m, p)
      assertTrue(refusals(open(m, p, c.id)).isEmpty)
      assertNull(m.instance.chest)
      at(p, Away._1, Away._2)
      // Well past the time any mob is dead for: its guards are done with
      m.advance(9000)
      assertNull(s"round $round: none until its time is up", m.instance.chest)
      assertTrue("no camp of the world's is its guards'", m.instance.mobCamps.forall(!_.guard))
      m.clearSent()
      m.advance(2000)
      val next = m.instance.chest
      assertNotNull(s"round $round: the next stands", next)
      assertEquals("numbered after the last", c.id + 1, next.id)
      assertNotEquals(s"round $round: somewhere else", c.spot, next.spot)
      assertTrue(Spots.contains(next.spot))
      // The same guards, alive again at homes round where it stands now
      assertEquals(first.map(_.getId).toSet, guards(next).map(_.player.getId).toSet)
      assertEquals(guards(next).size, next.guardsAlive)
      guards(next).foreach { g =>
        val pos = g.player.getPosition
        assertTrue(s"round $round: $pos is by the chest at ${next.spot}", next.spot.cellsFrom(pos.getX, pos.getY) <= Chest.GuardCells)
        assertEquals("whole", g.player.getMaxHealth, g.player.getHealth)
      }
      assertEquals("told as it is put down", Seq((next.id, next.spot.x, next.spot.y, guards(next).size)), chests(gold(m, p)).take(1))
      last = next
    }
    assertEquals("nobody but the camp's mobs, the chest's and the player", 3 + first.size + 1, m.instance.registry.size)
  }

  // Two lands: rats, three to a camp, and far off in a corner yetis, two to a camp. Two of the three
  // spots are nearer the rats and one the yetis (design/mmo.md, *The chest*)
  private val RatCamp = Camp(Cx, Cy, 6, "GiantRat", 3, "orchards")
  private val YetiCamp = Camp(380, 300, 6, "Yeti", 2, "taiga")
  // (Wide enough to have a chest in each: Chest.GroundAChest of ground a land. `twoLandsSmall` is the same two
  // lands in a zone as wide as the rest here, which is one chest's)
  private val Wide = 1100
  private def twoLands: WorldData =
    new WorldData("gold", Wide, Wide, Array.fill[Tile](Wide, Wide)(Tile.Grass), Seq(new Position(8, 8)), "sky", Nil, Nil, null,
      Seq(RatCamp, YetiCamp), Seq(Npc("aldric", Nx, Ny)), Spots)
  private def twoLandsSmall: WorldData =
    new WorldData("gold", Size, Size, Array.fill[Tile](Size, Size)(Tile.Grass), Seq(new Position(8, 8)), "sky", Nil, Nil, null,
      Seq(RatCamp, YetiCamp), Seq(Npc("aldric", Nx, Ny)), Spots)
  // The same two kinds where the camps say no land: all of the map is one land, with one chest in it at a
  // time, guarded by whichever kind lives nearest where it stands
  private def twoKinds: WorldData =
    new WorldData("gold", Size, Size, Array.fill[Tile](Size, Size)(Tile.Grass), Seq(new Position(8, 8)), "sky", Nil, Nil, null,
      Seq(RatCamp.copy(area = null), YetiCamp.copy(area = null)), Seq(Npc("aldric", Nx, Ny)), Spots)

  @Test def aZoneHasAChestInEachOfItsLandsAtOnce(): Unit = Sim() { clock =>
    val two = twoLands
    assertEquals("a spot's land is its nearest camp's", Seq("orchards", "orchards", "taiga"), Spots.map(s => Chest.landOf(two.camps, s.x, s.y)))
    assertEquals("no camps, or camps that say no land: one land", Seq("", ""), Seq(Chest.landOf(Nil, 10, 10), Chest.landOf(map().camps, 10, 10)))
    // A zone without the ground for a chest a land has the one, at any of its spots, as zones always had
    assertTrue(two.walkableCells >= 2L * Chest.GroundAChest && twoLandsSmall.walkableCells < 2L * Chest.GroundAChest)
    val small = zone(clock, twoLandsSmall)
    assertEquals("one chest in a zone as wide as today's", 1, small.instance.chests.size)
    assertEquals(Seq(Spots), small.instance.chestLands.map(_.spots.toSeq))
    val m = zone(clock, two)
    assertEquals(Seq("orchards", "taiga"), m.instance.chestLands.map(_.name))
    assertEquals(Seq(Spots.take(2), Spots.drop(2)), m.instance.chestLands.map(_.spots.toSeq))
    val Seq(orchards, taiga) = m.instance.chestLands.map(_.standing)
    assertEquals("one in each land, as the world begins", Seq(orchards, taiga), m.instance.chests)
    assertTrue("the orchards' at a spot of the orchards", Spots.take(2).contains(orchards.spot))
    assertEquals("the taiga's at the taiga's one spot", Spots(2), taiga.spot)
    assertEquals("numbered apart", Set(1, 2), Set(orchards.id, taiga.id))
    // Each guarded by its own land's mob, one more than a camp of it has, all of them up
    assertEquals(Seq.fill(4)(Rat), guards(orchards).map(_.kind))
    assertEquals(Seq.fill(3)(Yeti), guards(taiga).map(_.kind))
    assertTrue((guards(orchards) ++ guards(taiga)).forall(!_.player.isDead))
    assertEquals("both packs camps of the world's", 2, m.instance.mobCamps.count(_.guard))
    // A guard of one falls: that chest is told again with one fewer, and nothing is said of the other
    val p = m.join(CharacterId.Wizard, Away._1, Away._2)
    gold(m, p)
    kill(m, p, guards(taiga).head)
    assertEquals(Seq((taiga.id, taiga.spot.x, taiga.spot.y, 2)), chests(gold(m, p)))
    // Each is told to whoever comes into sight of it, as the one was (a world told by range)
    val r = zone(clock, two, byRange = true)
    val Seq(o, t) = r.instance.chestLands.map(_.standing)
    val q = r.arrive(CharacterId.Wizard, new Position(Away._1, Away._2))
    r.tick(3)
    assertTrue("neither from the middle of the zone", chests(gold(r, q)).isEmpty)
    at(q, o.spot.x - 6, o.spot.y + 6)
    r.tick(3)
    assertEquals(Seq((o.id, o.spot.x, o.spot.y, 4)), chests(gold(r, q)))
    at(q, t.spot.x - 6, t.spot.y + 6)
    r.tick(3)
    assertEquals(Seq((t.id, t.spot.x, t.spot.y, 3)), chests(gold(r, q)))
  }

  @Test def aLandsNextChestStandsInItsOwnLandAndTheOtherLandsStandsAllAlong(): Unit = Sim() { clock =>
    val m = zone(clock, twoLands)
    m.instance.chestAwayMs = 10000L
    val p = m.join(CharacterId.Wizard, Away._1, Away._2)
    val Seq(orchardsLand, taigaLand) = m.instance.chestLands
    val taiga = taigaLand.standing
    val yetis = guards(taiga).map(_.player.getId).toSet
    var rats = Set.empty[java.util.UUID]
    var seen = Set.empty[ChestSpot]
    var last: ChestState = null
    for (round <- 1 to 6) {
      val c = orchardsLand.standing
      assertNotNull(s"round $round: the orchards have their chest", c)
      if (last != null) {
        assertNotEquals(s"round $round: at the orchards' other spot", last.spot, c.spot)
        assertTrue(s"round $round: numbered on", c.id > last.id)
      }
      assertTrue(s"round $round: at a spot of the orchards", Spots.take(2).contains(c.spot))
      seen += c.spot
      // The same rats every time, whole, round where it stands now
      val ids = guards(c).map(_.player.getId).toSet
      if (rats.nonEmpty) assertEquals(s"round $round: the same rats as before", rats, ids)
      rats = ids
      guards(c).foreach { g =>
        assertEquals("whole", Rat.maxHealth, g.player.getHealth)
        assertTrue(c.spot.cellsFrom(g.player.getPosition.getX, g.player.getPosition.getY) <= Chest.GuardCells)
      }
      // The taiga's has stood all along, its yetis its own and every one of them up
      assertSame(s"round $round: the taiga's chest still stands", taiga, taigaLand.standing)
      assertTrue(s"round $round: its guards are a camp of the world's still", m.instance.mobCamps.contains(taiga.guard))
      assertEquals(yetis, guards(taiga).map(_.player.getId).toSet)
      assertTrue(s"round $round: no yeti fell for the orchards' chest", guards(taiga).forall(!_.player.isDead))
      by(p, c)
      guards(c).foreach(g => if (!g.player.isDead) kill(m, p, g))
      assertTrue(refusals(open(m, p, c.id)).isEmpty)
      assertNull("opened: the orchards have none", orchardsLand.standing)
      assertSame("and what the zone has standing is the taiga's", taiga, m.instance.chest)
      at(p, Away._1, Away._2)
      m.advance(9000)
      assertNull(s"round $round: none in the orchards until their time is up", orchardsLand.standing)
      m.advance(3000)
      last = c
    }
    assertEquals("the orchards' chest stood at both their spots", Spots.take(2).toSet, seen)
    // The taiga's opened in its turn: back at its one spot when its own time is up, the same yetis round it
    by(p, taiga)
    guards(taiga).foreach(g => if (!g.player.isDead) kill(m, p, g))
    val orchardsNow = orchardsLand.standing
    assertTrue(refusals(open(m, p, taiga.id)).isEmpty)
    assertNull(taigaLand.standing)
    assertSame("the orchards' stands as it stood", orchardsNow, orchardsLand.standing)
    assertTrue(guards(orchardsNow).forall(!_.player.isDead))
    at(p, Away._1, Away._2)
    m.advance(12000)
    val back = taigaLand.standing
    assertNotNull("the taiga has its chest again", back)
    assertEquals("at its one spot", Spots(2), back.spot)
    assertEquals(yetis, guards(back).map(_.player.getId).toSet)
    assertTrue(guards(back).forall(!_.player.isDead))
    assertEquals("nobody but the camps' mobs, a pack of guards for each land and the player",
      3 + 2 + (3 + 1) + (2 + 1) + 1, m.instance.registry.size)
  }

  @Test def aChestIsGuardedByWhatLivesWhereItStands(): Unit = Sim() { clock =>
    val two = twoKinds
    assertEquals(Seq("GiantRat", "GiantRat", "Yeti"), Spots.map(s => Chest.guardedLike(two.camps, s.x, s.y).mob))
    assertNull(Chest.guardedLike(Nil, 10, 10))
    val m = zone(clock, two)
    m.instance.chestAwayMs = 10000L
    val p = m.join(CharacterId.Wizard, Away._1, Away._2)
    var ofKind = Map.empty[CharacterDef, Set[java.util.UUID]]
    var seen = Set.empty[ChestSpot]
    for (round <- 1 to 12) {
      val c = m.instance.chest
      seen += c.spot
      val like = Chest.guardedLike(two.camps, c.spot.x, c.spot.y)
      val kind = CharacterDef.mobNamed(like.mob)
      val gs = guards(c)
      assertEquals(s"round $round: one more than a camp of ${like.mob} has, at ${c.spot}", like.count + 1, gs.size)
      gs.foreach { g =>
        assertSame(s"round $round: the chest at ${c.spot} is guarded by ${like.mob}", kind, g.kind)
        assertEquals(kind.id.id, g.player.getCharacterId)
        assertEquals("whole", kind.maxHealth, g.player.getHealth)
        assertTrue(c.spot.cellsFrom(g.player.getPosition.getX, g.player.getPosition.getY) <= Chest.GuardCells)
      }
      // A kind's guards are the same mobs every time it guards
      val ids = gs.map(_.player.getId).toSet
      assertEquals(s"round $round: the same ${like.mob} as before", ofKind.getOrElse(kind, ids), ids)
      ofKind += kind -> ids
      // ...and the other kind's, if they have guarded, lie dead meanwhile
      for ((other, theirs) <- ofKind if other ne kind; id <- theirs)
        assertTrue(s"round $round: a ${other.displayName} that guarded the last chest is up with none to guard", m.instance.registry.get(id).isDead)
      by(p, c)
      killGuards(m, p)
      assertTrue(refusals(open(m, p, c.id)).isEmpty)
      at(p, Away._1, Away._2)
      m.advance(12000)
    }
    assertEquals("the chest stood at every spot", Spots.toSet, seen)
    assertEquals("both kinds guarded it", Set(Rat, Yeti), ofKind.keySet)
    assertEquals("nobody but the camps' mobs, a pack of guards of each kind and the player",
      3 + 2 + (3 + 1) + (2 + 1) + 1, m.instance.registry.size)
  }

  @Test def guardsLeftAliveWithNoChestToGuardFallWhereTheyStand(): Unit = Sim() { clock =>
    // No server begins a world twice, but a chest put down again with the last never opened leaves
    // its guards alive, and where the next is guarded by another kind they have no camp any more
    val m = zone(clock, twoKinds)
    val first = guards(m.instance.chest)
    val kind = first.head.kind
    assertTrue(first.forall(!_.player.isDead))
    var again = 0
    while (guards(m.instance.chest).head.kind eq kind) {
      again += 1
      assertTrue("a chest in the other land, in fifty goes", again < 50)
      m.instance.begin()
      // The same kind again: the same mobs, moved and whole
      if (guards(m.instance.chest).head.kind eq kind) {
        assertEquals(first.map(_.player.getId).toSet, guards(m.instance.chest).map(_.player.getId).toSet)
        assertTrue(guards(m.instance.chest).forall(!_.player.isDead))
      }
    }
    val now = guards(m.instance.chest)
    assertTrue("the other kind's, and all of them up", now.nonEmpty && now.forall(g => (g.kind ne kind) && !g.player.isDead))
    assertEquals("nobody is two mobs", Set.empty, now.map(_.player.getId).toSet & first.map(_.player.getId).toSet)
    first.foreach(g => assertTrue(s"a ${kind.displayName} with no chest to guard still stands", m.instance.registry.get(g.player.getId).isDead))
    assertEquals("the camps' mobs, a pack of guards of each kind, and nobody else", 3 + 2 + first.size + now.size, m.instance.registry.size)
  }

  @Test def guardsOfAnOpenedChestNeverComeBackWithoutOne(): Unit = Sim() { clock =>
    val m = zone(clock)
    val p = m.join(CharacterId.Wizard, Away._1, Away._2)
    val c = m.instance.chest
    val gs = guards(c)
    by(p, c)
    killGuards(m, p)
    open(m, p, c.id)
    // Standing where it stood for well over a mob's time dead, and under a chest's time away
    m.advance(Mob.RespawnMs * 3)
    assertTrue("dead still", gs.forall(_.player.isDead))
    assertNull(m.instance.chest)
    assertEquals(Seq(ChestRefusal.GONE), refusals(open(m, p, c.id)))
  }

  @Test def noChestIsPutDownWhereSomeoneWouldSeeItAppear(): Unit = Sim() { clock =>
    val m = zone(clock)
    m.instance.chestAwayMs = 5000L
    val p = m.join(CharacterId.Wizard, Away._1, Away._2)
    val c = m.instance.chest
    by(p, c)
    killGuards(m, p)
    open(m, p, c.id)
    // Someone within a camp's waking of each of the other two spots
    val others = Spots.filterNot(_ == c.spot)
    at(p, others(0).x - 60, others(0).y)
    val q = m.join(CharacterId.Spaceman, others(1).x, others(1).y + (if (others(1).y > Size / 2) -1 else 1) * (Mob.WakeCells - 2))
    m.advance(20000)
    assertNull("nowhere it wouldn't be seen to appear: it waits", m.instance.chest)
    // The one by the first walks off: that spot is quiet now, and the other still isn't
    at(p, Away._1, Away._2)
    m.advance(1500)
    val next = m.instance.chest
    assertNotNull(next)
    assertEquals(others(0), next.spot)
    assertTrue(q.getId != null)
  }

  @Test def aZoneWithoutMobsHasAChestNobodyGuards(): Unit = Sim() { clock =>
    val m = zone(clock, map(camps = false))
    m.instance.chestAwayMs = 3000L
    val c = m.instance.chest
    assertNotNull(c)
    assertNull(c.guard)
    assertEquals(0, c.guardsAlive)
    val p = m.join(CharacterId.Wizard, c.spot.x + 2, c.spot.y)
    m.clearSent()
    val heard = open(m, p, c.id)
    assertEquals(Seq((c.gold, c.gold, GoldSource.CHEST)), purses(heard))
    // and the next is put down by the same clock, mobs or none
    at(p, Away._1, Away._2)
    m.advance(5000)
    assertNotNull(m.instance.chest)
    assertNotEquals(c.spot, m.instance.chest.spot)
  }

  @Test def aZoneWithOneSpotHasItsChestThereEveryTime(): Unit = Sim() { clock =>
    val m = zone(clock, map(spots = Spots.take(1)))
    m.instance.chestAwayMs = 3000L
    val p = m.join(CharacterId.Wizard, Away._1, Away._2)
    val c = m.instance.chest
    by(p, c)
    killGuards(m, p)
    open(m, p, c.id)
    at(p, Away._1, Away._2)
    m.advance(5000)
    assertEquals(Spots.head, m.instance.chest.spot)
    assertEquals(2, m.instance.chest.id)
  }

  @Test def theChestIsToldOnlyToWhoeverIsInSightOfIt(): Unit = Sim() { clock =>
    val m = zone(clock, byRange = true)
    val c = m.instance.chest
    val p = m.arrive(CharacterId.Wizard, new Position(Away._1, Away._2))
    val far = m.arrive(CharacterId.Spaceman, new Position(Nx + 2, Ny + 2))
    m.tick(3)
    assertTrue("nothing of it from across the zone", chests(gold(m, p)).isEmpty)
    assertTrue(chests(gold(m, far)).isEmpty)
    // Walked into sight of it: told it is there, once, with its guards
    at(p, c.spot.x - 6, c.spot.y + 6)
    m.tick(3)
    assertEquals(Seq((c.id, c.spot.x, c.spot.y, guards(c).size)), chests(gold(m, p)))
    m.tick(5)
    assertTrue("and not again while it stays in sight", chests(gold(m, p)).isEmpty)
    // Away and back: told again, as anything lying there is
    at(p, Away._1, Away._2)
    m.tick(3)
    gold(m, p)
    at(p, c.spot.x - 6, c.spot.y + 6)
    m.tick(3)
    assertEquals(1, chests(gold(m, p)).size)
    // Its guards fall: whoever is in sight is told each time how many are left, and nobody across the zone
    gold(m, p); gold(m, far)
    guards(c).foreach(g => kill(m, p, g))
    by(p, c)
    m.tick()
    assertEquals((guards(c).size - 1 to 0 by -1).toList, chests(gold(m, p)).map(_._4).toList)
    assertTrue("nothing of its guards to someone who never saw it", gold(m, far).isEmpty)
    // Opened: whoever is in sight hears, and nobody across the zone
    seq += 1
    send(m, p, GoldPacket.open(seq, p.getId, c.id))
    m.tick()
    val heard = gold(m, p)
    assertEquals(Seq(p.getId), opened(heard).map(_.getPlayerId))
    assertEquals(Seq(c.gold), purses(heard).map(_._2))
    assertTrue("nothing to someone who never saw it", gold(m, far).isEmpty)
  }

  @Test def aMatchHasNoGoldAndNoChest(): Unit = Sim() { clock =>
    // A lobby's match played on a zone's map: no chest stands, and nothing is said of one
    val m = new SimMatch(clock, map())
    assertNull(m.instance.chest)
    val p = m.join(CharacterId.Wizard, Spots.head.x + 1, Spots.head.y)
    assertTrue(open(m, p, 1).isEmpty)
    m.advance(3000)
    assertNull(m.instance.chest)
    assertEquals(0, m.instance.goldOf(p.getId))
    // and a death in it drops nothing, whatever anyone was given
    m.instance.layGold(10, 10, 5)
    assertEquals(1, lying(m).size)
    dies(m, p)
    assertEquals("only what the test laid itself", 1, lying(m).size)
    assertTrue(purses(gold(m, p)).isEmpty)
  }
}
