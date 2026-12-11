package com.gridgame.server

import com.gridgame.common.model.{Gold => Coin, _}
import com.gridgame.common.protocol._
import com.gridgame.server.cluster.ZoneSpec
import com.gridgame.server.game.{Carried, ZoneRules}
import org.junit.Assert._
import org.junit.Test

import java.util.UUID
import java.util.concurrent.{CyclicBarrier, Executors, TimeUnit}
import scala.collection.mutable

/**
 * The pets of the MMO's world as a zone's server keeps them (design/mmo.md, *Pets*; server/game `Pets`), on a clock of
 * the test's own: a town's shop's keeper sells whoever stands by them that town's pet, for its price, while they have
 * the gold and a place for it, the gold taken and the place taken as one, and they and whoever is in sight of them told;
 * refused, told why, nothing taken; up to three; let go from anywhere; kept through a death, carried through a gate (and
 * across the control link) and forgotten with whoever leaves; told to whoever comes into sight of their owner, and a
 * change to whoever is in sight and nobody else; nothing of it in a match.
 *
 * The zone is a room of the test's own named as the Citadel's shop is, Flint at (Kx, Ky) and Captain Aldric across the
 * room (who sells nothing), big enough that a corner of it is out of sight of the counter.
 */
class PetsTest {
  private val Size = 160
  private val Kx = 20
  private val Ky = 20
  private val Flint = NpcDef.keeperOf("citadel_shop")
  // Before the counter, two cells from the keeper, where a buyer stands
  private val Bx = Kx
  private val By = Ky + 2
  // Out of sight of the counter (Sight: along and down the screen, more than Farthest)
  private val Far = (140, 140)
  private val Corgi = Pet.soldIn("citadel")
  private val Penguin = Pet.soldIn("tundra")
  private val Door = Gate("door", "citadel", "shop", 19, Size - 1, 3, 1, 20, Size - 5, door = true)
  private val East = Gate("east", "wildwood", "west", Size - 6, 100, 6, 7, Size - 12, 103)

  private def room(): WorldData = {
    val tiles = Array.fill[Tile](Size, Size)(Tile.Grass)
    new WorldData("shop", Size, Size, tiles, Seq(new Position(5, 30), new Position(35, 30)), "indoors",
      Seq(Region(com.gridgame.common.WorldRegistry.mmoZoneTitle("citadel_shop"), "indoors", Size / 2, Size / 2, Size)),
      Seq(Door, East), null, Nil, Seq(Npc(Flint.key, Kx, Ky), Npc("aldric", 60, 20)))
  }

  private def shop(clock: com.gridgame.common.GameClock.Manual, byRange: Boolean = false, persistent: Boolean = true): SimMatch =
    new SimMatch(clock, room(), persistent = persistent, byRange = byRange)

  private var seq = 0
  /** `p` asks to adopt `pet` at `price` (a pet's, unless the test says otherwise), as their client would: what they
    * were sent since. */
  private def adopt(m: TestMatch, p: Player, pet: PetDef, price: Int = Pet.Price): Seq[Packet] = adoptId(m, p, pet.id, price)
  private def adoptId(m: TestMatch, p: Player, pet: Byte, price: Int): Seq[Packet] = {
    seq += 1
    assertFalse("nothing of it is anyone else's to hear",
      m.instance.handler.processPacket(PacketSerializer.deserialize(GoldPacket.adopt(seq, p.getId, pet, price).serialize()), null, null))
    m.tcpSent(p)
  }
  private def letGo(m: TestMatch, p: Player, place: Int): Seq[Packet] = {
    seq += 1
    m.instance.handler.processPacket(PacketSerializer.deserialize(GoldPacket.letGo(seq, p.getId, place).serialize()), null, null)
    m.tcpSent(p)
  }
  private def golds(sent: Seq[Packet]): Seq[GoldPacket] = sent.collect { case g: GoldPacket => g }
  private def refusals(sent: Seq[Packet]): Seq[Byte] = golds(sent).filter(_.getAction == GoldAction.ADOPT_REFUSED).map(_.getWord)
  /** Each PETS said, about whom: their places, what changed, which place. */
  private def petsTold(sent: Seq[Packet]): Seq[(UUID, Seq[Byte], Byte, Int)] =
    golds(sent).filter(_.getAction == GoldAction.PETS).map(g => (g.getPlayerId, Pet.unpack(g.getPets).toSeq, g.getWord, g.getPlace))
  private def placesOf(m: TestMatch, p: Player): Seq[Byte] = Option(m.instance.petsOf(p.getId)).map(_.toSeq).getOrElse(Pet.none.toSeq)
  private def at(p: Player, x: Int, y: Int): Unit = p.setPosition(new Position(x, y))

  /** `amount` of gold into `p`'s purse the way any comes off the ground: laid where they stand, and taken once it has
    * settled. */
  private def give(m: SimMatch, p: Player, amount: Int): Unit = {
    val had = m.instance.goldOf(p.getId)
    val where = p.getPosition
    m.instance.layGold(where.getX, where.getY, amount)
    m.clock.advance(Coin.SettleMs)
    m.tick()
    assertEquals(had + amount, m.instance.goldOf(p.getId))
    m.tcpSent(p)
  }

  private def buyer(m: SimMatch, gold: Int, connected: Boolean = true): Player = {
    val p = m.join(CharacterId.Wizard, Bx, By, connected = connected)
    if (gold > 0) {
      if (connected) give(m, p, gold)
      else {
        m.instance.layGold(Bx, By, gold); m.clock.advance(Coin.SettleMs); m.tick()
        assertEquals(gold, m.instance.goldOf(p.getId))
      }
    }
    p
  }

  // ── Adopting ─────────────────────────────────────────────────────────────

  @Test def aPlayerAdoptsTheirTownsPetFromTheKeeperTheyStandByAndIsToldItFollowsThem(): Unit = Sim() { clock =>
    val m = shop(clock)
    val p = buyer(m, 700)
    val sent = adopt(m, p, Corgi)
    // Their purse as it is paid: all they have left, what it cost, which pet, where the keeper stands
    val purse = golds(sent).filter(_.getAction == GoldAction.PURSE)
    assertEquals(1, purse.size)
    assertEquals((GoldSource.ADOPTED, 200, Pet.Price, Corgi.id, Kx, Ky),
      (purse.head.getWord, purse.head.getTotal, purse.head.getAmount, purse.head.getPet, purse.head.getX, purse.head.getY))
    // ...and the pets that follow them now, into the first place
    assertEquals(Seq((p.getId, Seq(Corgi.id, 0.toByte, 0.toByte), PetChange.ADOPTED, 0)), petsTold(sent))
    assertEquals(Corgi.id, golds(sent).find(_.getAction == GoldAction.PETS).get.getPet)
    assertTrue("the purse first", sent.indexOf(purse.head) < sent.indexWhere { case g: GoldPacket => g.getAction == GoldAction.PETS; case _ => false })
    assertEquals(Seq(Corgi.id, 0.toByte, 0.toByte), placesOf(m, p))
    assertEquals(200, m.instance.goldOf(p.getId))
    assertTrue(refusals(sent).isEmpty)
    assertTrue(m.instance.journal.lines.exists(_.contains("adopted a Corgi Pup for 500 gold from Flint, into place 0")))
  }

  @Test def threeFollowAtOnceAndAFourthIsRefusedWithTheGoldKept(): Unit = Sim() { clock =>
    val m = shop(clock)
    val p = buyer(m, Pet.Price * 4)
    for (i <- 0 until Pet.MostAtOnce) {
      val told = petsTold(adopt(m, p, Corgi))
      assertEquals(s"into place $i", Seq(PetChange.ADOPTED), told.map(_._3))
      assertEquals(i, told.head._4)
    }
    assertEquals("three of one kind is a collection too", Seq.fill(3)(Corgi.id), placesOf(m, p))
    val fourth = adopt(m, p, Corgi)
    assertEquals(Seq(ShopRefusal.PETS_FULL), refusals(fourth))
    assertTrue("and nothing said of the purse or the pets", golds(fourth).forall(g => g.getAction == GoldAction.ADOPT_REFUSED))
    assertEquals(Pet.Price, m.instance.goldOf(p.getId))
    // Let one go, and its place is the next one's
    val let = letGo(m, p, 1)
    assertEquals(Seq((p.getId, Seq(Corgi.id, 0.toByte, Corgi.id), PetChange.LET_GO, 1)), petsTold(let))
    assertEquals(Seq(PetChange.ADOPTED -> 1), petsTold(adopt(m, p, Corgi)).map(t => t._3 -> t._4))
    assertEquals(0, m.instance.goldOf(p.getId))
  }

  @Test def eachRefusalSaysWhyAndTakesNothing(): Unit = Sim() { clock =>
    val m = shop(clock)
    val p = buyer(m, 1000)
    def refused(why: Byte, sent: Seq[Packet]): Unit = {
      assertEquals(Seq(why), refusals(sent))
      assertTrue(ShopRefusal.nameOf(why), petsTold(sent).isEmpty && golds(sent).forall(_.getAction == GoldAction.ADOPT_REFUSED))
      assertEquals(1000, m.instance.goldOf(p.getId))
      assertEquals(Pet.none.toSeq, placesOf(m, p))
    }
    refused(ShopRefusal.NOT_SOLD, adoptId(m, p, 99.toByte, Pet.Price))
    refused(ShopRefusal.NOT_SOLD, adoptId(m, p, 0.toByte, Pet.Price))
    // Another town's pet, at the Citadel's shop
    refused(ShopRefusal.NOT_SOLD, adopt(m, p, Penguin))
    refused(ShopRefusal.PRICE, adopt(m, p, Corgi, Pet.Price - 1))
    refused(ShopRefusal.PRICE, adopt(m, p, Corgi, 0))
    // By nobody who keeps a shop: across the room by Aldric, and a step past a talk's reach of Flint
    at(p, 60, 22)
    refused(ShopRefusal.TOO_FAR, adopt(m, p, Corgi))
    at(p, Kx, Ky + (Quest.TalkCells + Quest.TalkSlackCells).toInt + 1)
    refused(ShopRefusal.TOO_FAR, adopt(m, p, Corgi))
    at(p, Bx, By)
    p.setHealth(0)
    refused(ShopRefusal.DEAD, adopt(m, p, Corgi))
    p.setHealth(p.getMaxHealth)
    assertTrue(m.instance.journal.lines.count(_.contains("adoption refused")) >= 8)
    // A coin short. (The first buyer steps away from the counter first: gold laid under two who stand on one
    // cell goes to whichever of them the tick's grid comes to last, which goes by their ids, and a buyer's is
    // random: with both on the counter's cell this case gave the first buyer the second's gold, and failed, a
    // run in four)
    at(p, 60, 22)
    val poor = buyer(m, Pet.Price - 1)
    assertEquals(Seq(ShopRefusal.POOR), refusals(adopt(m, poor, Corgi)))
    assertEquals(Pet.Price - 1, m.instance.goldOf(poor.getId))
    assertNull(m.instance.petsOf(poor.getId))
    give(m, poor, 1)
    assertTrue(refusals(adopt(m, poor, Corgi)).isEmpty)
    assertEquals(0, m.instance.goldOf(poor.getId))
  }

  @Test def twoAtOnceWithTheGoldForOneAdoptOne(): Unit = Sim() { clock =>
    // (no connection: an EmbeddedChannel written from two threads at once is no connection's way: TavernsTest)
    val m = shop(clock)
    val pool = Executors.newFixedThreadPool(2)
    try {
      for (round <- 0 until 150) {
        val p = buyer(m, Pet.Price + 20, connected = false)
        val gate = new CyclicBarrier(2)
        val asks = (0 until 2).map(i => pool.submit(new Runnable {
          def run(): Unit = {
            gate.await()
            m.instance.handler.processPacket(GoldPacket.adopt(1000 + round * 2 + i, p.getId, Corgi.id, Pet.Price), null, null)
          }
        }))
        asks.foreach(_.get(10, TimeUnit.SECONDS))
        assertEquals(s"round $round: one adopted", 1, Pet.count(m.instance.petsOf(p.getId)))
        assertEquals(s"round $round: paid once", 20, m.instance.goldOf(p.getId))
        m.instance.handler.removePlayer(p.getId)
      }
    } finally pool.shutdownNow()
  }

  // ── Letting go ───────────────────────────────────────────────────────────

  @Test def aPetIsLetGoFromAnywhereAndAnEmptyOrMadeUpPlaceSaysSo(): Unit = Sim() { clock =>
    val m = shop(clock)
    val p = buyer(m, Pet.Price * 2)
    adopt(m, p, Corgi); adopt(m, p, Corgi)
    at(p, Far._1, Far._2)
    p.setHealth(0)
    val let = letGo(m, p, 0)
    assertEquals("dead, and far from any shop: let go all the same",
      Seq((p.getId, Seq(0.toByte, Corgi.id, 0.toByte), PetChange.LET_GO, 0)), petsTold(let))
    assertEquals(Corgi.id, golds(let).head.getPet)
    assertTrue("nothing given back", golds(let).forall(_.getAction == GoldAction.PETS))
    assertEquals(0, m.instance.goldOf(p.getId))
    // A place with nobody in it: the pets as they stand, to them alone, so a client that thought otherwise forgets
    assertEquals(Seq((p.getId, Seq(0.toByte, Corgi.id, 0.toByte), PetChange.SYNC, 0)), petsTold(letGo(m, p, 0)))
    // A place no one has: nothing said, and journalled
    assertTrue(letGo(m, p, Pet.MostAtOnce).isEmpty)
    assertTrue(letGo(m, p, -1).isEmpty)
    assertTrue(m.instance.journal.lines.exists(_.contains("letting a pet go refused: no place 3")))
    letGo(m, p, 1)
    assertNull("none left: nobody's pets kept", m.instance.petsOf(p.getId))
  }

  // ── A death, a gate, leaving ─────────────────────────────────────────────

  /** `p` is killed where they stand, by a shot of someone three cells off, who is then gone from the match. */
  private def dies(m: SimMatch, p: Player): Unit = {
    val where = p.getPosition
    val shooter = m.join(CharacterId.Spaceman, where.getX + 3, where.getY)
    p.setHealth(1)
    m.launch(shooter, ProjectileType.NORMAL, -1f, 0f)
    var ticks = 0
    while (!p.isDead && ticks < 40) { m.tick(); ticks += 1 }
    assertTrue("they died", p.isDead)
    m.instance.handler.removePlayer(shooter.getId)
  }

  @Test def aDeathKeepsThemAGateCarriesThemAndLeavingForgetsThem(): Unit = Sim() { clock =>
    val m = shop(clock)
    val went = mutable.Buffer[Carried]()
    m.instance.zone = new ZoneRules {
      def shut(zone: String): Byte = 0
      def crossed(player: Player, g: Gate, carried: Carried): Unit = went += carried
      def moved(player: Player, carried: Carried): Unit = went += carried
      def killedFromAfar(killerId: UUID, victimId: UUID, victimCharacter: Byte): Unit = ()
    }
    val p = buyer(m, Pet.Price * 2)
    adopt(m, p, Corgi); adopt(m, p, Corgi); letGo(m, p, 0)
    // A death keeps them, and so does the life after it
    dies(m, p)
    assertEquals(Seq(0.toByte, Corgi.id, 0.toByte), placesOf(m, p))
    m.instance.respawn(p.getId)
    assertFalse(p.isDead)
    assertEquals(Seq(0.toByte, Corgi.id, 0.toByte), placesOf(m, p))
    // Out through the gate, a while after the fight: carried, each in the place it had, and no longer this zone's
    at(p, East.padX - 1, East.padY + 3)
    clock.advance(5000)
    assertTrue("the step onto the pad is taken", m.move(p, East.padX, East.padY + 3, gapMs = 100) || went.nonEmpty)
    assertEquals("gone through, once", 1, went.size)
    val carried = went.head
    assertEquals(Seq(0.toByte, Corgi.id, 0.toByte), carried.pets)
    assertNull("which this zone no longer keeps", m.instance.petsOf(p.getId))
    // ...across the control link as JSON and back
    val across = ZoneSpec.carriedFrom(ZoneSpec.carriedJson(carried))
    assertEquals(carried.pets, across.pets)
    assertEquals("none said for none", Nil, ZoneSpec.carriedFrom(ZoneSpec.carriedJson(carried.copy(pets = Nil))).pets)
    // ...made good on the way: no more than three, an id that is no pet's an empty place
    val json = ZoneSpec.carriedJson(carried)
    val bad = new com.google.gson.JsonArray
    Seq(99, 5, 1, 2, 3).foreach(i => bad.add(i))
    json.add("pets", bad)
    assertEquals(Seq(0.toByte, 5.toByte, 1.toByte), ZoneSpec.carriedFrom(json).pets)
    // ...and here again on the other side, its owner told, and theirs before anyone sees them
    val other = shop(clock)
    val q = other.arrive(CharacterId.Wizard, new Position(Bx, By), across)
    assertEquals(Seq(0.toByte, Corgi.id, 0.toByte), placesOf(other, q))
    assertEquals(Seq((q.getId, Seq(0.toByte, Corgi.id, 0.toByte), PetChange.SYNC, 0)), petsTold(other.tcpSent(q)))
    // Arriving with none, told none: a client that kept some through the crossing forgets them
    val r = other.arrive(CharacterId.Wizard, new Position(Bx + 1, By), across.copy(pets = Nil))
    assertEquals(Seq((r.getId, Pet.none.toSeq, PetChange.SYNC, 0)), petsTold(other.tcpSent(r)))
    // Gone from the world, they are gone with them
    other.instance.handler.removePlayer(q.getId)
    assertNull(other.instance.petsOf(q.getId))
  }

  @Test def aThirdOfTheWorldsOwnBotsComeInFollowedByPets(): Unit = {
    val ids = (0L until 3000L).map(WorldBot.id)
    val kept = ids.map(com.gridgame.server.bots.WorldBots.petsOf)
    val some = kept.filter(_.nonEmpty)
    assertTrue(s"about a third (${some.size} of 3000)", some.size > 800 && some.size < 1200)
    for (p <- some) assertTrue(s"one to three pets there are: $p", p.size <= Pet.MostAtOnce && p.forall(Pet.isPet))
    assertEquals("every pet among them", Pet.all.map(_.id).toSet, some.flatten.toSet)
    assertEquals("the same bot, the same pets", kept, ids.map(com.gridgame.server.bots.WorldBots.petsOf))
  }

  @Test def aMatchThatIsNoWorldTakesNoRequestAndSaysNothing(): Unit = Sim() { clock =>
    val m = shop(clock, persistent = false)
    val p = m.join(CharacterId.Wizard, Bx, By)
    m.tcpSent(p)
    assertTrue(adopt(m, p, Corgi).isEmpty)
    assertTrue(letGo(m, p, 0).isEmpty)
    assertNull(m.instance.petsOf(p.getId))
  }

  // ── Who is told ──────────────────────────────────────────────────────────

  @Test def whoeverIsInSightOfAnOwnerIsToldTheirPetsAndNobodyElse(): Unit = Sim() { clock =>
    val m = shop(clock, byRange = true)
    val owner = m.arrive(CharacterId.Wizard, new Position(Bx, By))
    val near = m.arrive(CharacterId.Spaceman, new Position(Bx + 4, By))
    val far = m.arrive(CharacterId.Ranger, new Position(Far._1, Far._2))
    clock.advance(Crossing.SafeMs + 100)
    m.tick(3)
    m.sent(owner); m.sent(near); m.sent(far)
    give(m, owner, Pet.Price * 2)
    m.sent(owner); m.sent(near); m.sent(far)
    // Adopted: told to its owner and whoever is in sight of them, and nobody across the room
    adopt(m, owner, Corgi)
    m.tick()
    assertEquals(Seq((owner.getId, Seq(Corgi.id, 0.toByte, 0.toByte), PetChange.ADOPTED, 0)), petsTold(m.sent(near)))
    assertTrue("nothing of it out of sight", petsTold(m.sent(far)).isEmpty)
    // Someone walking into sight of them later is told the pets that follow them, with who they are
    at(far, Bx - 6, By - 2)
    m.tick(3)
    val late = m.sent(far)
    assertEquals(Seq((owner.getId, Seq(Corgi.id, 0.toByte, 0.toByte), PetChange.SYNC, 0)), petsTold(late).filter(_._1 == owner.getId).distinct)
    assertTrue("after who they are", late.indexWhere { case j: PlayerJoinPacket => j.getPlayerId == owner.getId; case _ => false } <
      late.indexWhere { case g: GoldPacket => g.getAction == GoldAction.PETS; case _ => false })
    // ...and nothing of anyone with none
    assertTrue(petsTold(late).forall(_._1 == owner.getId))
    // Said again now and then with who they are, to whoever is in sight (and never to themselves by it)
    m.sent(owner); m.sent(near)
    for (_ <- 0 until 12) { clock.advance(1000); m.tick() }
    assertTrue("said again", petsTold(m.sent(near)).exists(t => t._1 == owner.getId && t._3 == PetChange.SYNC))
    // An owner walking up to someone is introduced with their pets too
    val stranger = m.arrive(CharacterId.Monk, new Position(Far._1, Far._2))
    clock.advance(Crossing.SafeMs + 100)
    m.tick(3)
    m.sent(stranger)
    at(owner, Far._1 - 5, Far._2 - 1)
    m.tick(3)
    assertTrue(petsTold(m.sent(stranger)).exists(t => t._1 == owner.getId && t._2 == Seq(Corgi.id, 0.toByte, 0.toByte)))
  }
}
