package com.gridgame.common.model

import com.gridgame.common.WorldRegistry
import org.junit.Assert._
import org.junit.Test

/**
 * The MMO's taverns as data (design/mmo.md, *Taverns*; common/model `Tavern`, `Drunkenness`): what a tavern
 * pours and for how much, held to the owner's ask ("cheap beer") against what gold comes in; how drunk so many
 * drinks make someone, and for how long; how much is enough; the two bits a PLAYER_UPDATE says it in; who keeps
 * each town's tavern and who a drinker stands near enough to; and how a client eases the look of it.
 */
class TavernTest {
  private val Beer = Tavern.Beer

  @Test def aTavernPoursABeerAndItIsCheap(): Unit = {
    assertEquals(Seq(Beer), Tavern.Drinks)
    for (d <- Tavern.Drinks) {
      assertSame(d, Tavern.drinkOf(d.id))
      assertTrue(s"${d.name} costs something", d.price > 0)
      assertTrue(s"${d.name} says what it is", d.desc.trim.nonEmpty)
      assertTrue(s"${d.name}'s key is a word", d.key.matches("[a-z]+"))
    }
    for (id <- Seq(0, 2, 77, -1)) assertNull(s"no drink $id", Tavern.drinkOf(id.toByte))
    // Cheap: cheaper than anything a shop sells, a heart among them, and no more than the least a mob drops, so a
    // round of them is had for any camp's gold
    assertTrue("cheaper than a heart", Beer.price < Shop.HeartPrice)
    assertTrue("no dearer than the least a mob drops", Beer.price <= CharacterDef.mobs.map(Gold.droppedBy).min)
    // ...and as many as a barkeep pours anyone at once, for less than a quest's least pay
    assertTrue(Tavern.MostDrinks * Beer.price < QuestDef.all.filterNot(_.isEscort).map(_.reward).min)
  }

  @Test def howDrunkSoManyDrinksMakeSomeone(): Unit = {
    val per = Tavern.MsPerDrink
    assertEquals(0, Tavern.drinksIn(0L))
    assertEquals(0, Tavern.drinksIn(-5L))
    assertEquals(1, Tavern.drinksIn(1L))
    assertEquals(1, Tavern.drinksIn(per))
    assertEquals(2, Tavern.drinksIn(per + 1))
    assertEquals(Tavern.MostDrinks, Tavern.drinksIn(Tavern.MostDrinks * per))
    // Sober at none, tipsy at one, drunk at two and three, smashed at four and more
    val levels = (0 to Tavern.MostDrinks).map(n => Tavern.levelOf(n * per))
    assertEquals(Seq(Tavern.Sober, Tavern.Tipsy, Tavern.Drunk, Tavern.Drunk, Tavern.Smashed, Tavern.Smashed, Tavern.Smashed), levels)
    // Each level on the millisecond it begins
    assertEquals(Tavern.Tipsy, Tavern.levelOf(1L))
    assertEquals(Tavern.Drunk, Tavern.levelOf(per + 1))
    assertEquals(Tavern.Smashed, Tavern.levelOf(3 * per + 1))
    assertEquals(Tavern.Drunk, Tavern.levelOf(3 * per))
  }

  @Test def sixIsEnoughUntilOneWearsOff(): Unit = {
    val per = Tavern.MsPerDrink
    for (n <- 0 until Tavern.MostDrinks) assertTrue(s"$n in them: another", Tavern.mayPour(n * per))
    assertFalse(Tavern.mayPour(Tavern.MostDrinks * per))
    assertFalse("a millisecond short of one wearing off", Tavern.mayPour((Tavern.MostDrinks - 1) * per + 1))
    assertTrue(Tavern.mayPour((Tavern.MostDrinks - 1) * per))
    // Another drink's time counts from now for someone sober, from when the last wears off for someone drunk
    assertEquals(1000L + per, Tavern.soberAfterOneMore(0L, 1000L))
    assertEquals(1000L + per, Tavern.soberAfterOneMore(400L, 1000L))
    assertEquals(5000L + per, Tavern.soberAfterOneMore(5000L, 1000L))
  }

  @Test def anUpdateSaysTheLevelInTwoBitsOfItsOwn(): Unit = {
    for (level <- Tavern.Sober to Tavern.Smashed) {
      val bits = Tavern.flagsOf(level)
      assertEquals(level, Tavern.levelIn(bits))
      assertEquals("in its two bits alone", 0, bits & ~Tavern.DrunkMask)
      // ...whatever else the byte says
      assertEquals(level, Tavern.levelIn(bits | 0x1F | 0x80))
    }
    assertEquals("bits 5 and 6", 0x60, Tavern.DrunkMask)
    assertEquals("none a town's wanting someone uses", 0, Tavern.DrunkMask & Townsfolk.WantedFlag)
    assertEquals("past smashed, smashed", Tavern.Smashed, Tavern.levelIn(Tavern.flagsOf(9)))
    assertEquals(Tavern.Sober, Tavern.levelIn(Tavern.flagsOf(-2)))
  }

  @Test def everyTownsTavernHasItsBarkeep(): Unit = {
    assertEquals("the building a barkeep keeps", WorldRegistry.MmoBuildings(1), Tavern.Building)
    val allTaverns = WorldRegistry.MmoInteriors.filter(z => WorldRegistry.mmoBuildingOf(z) == Tavern.Building)
    assertEquals("a tavern in every zone's town", WorldRegistry.MmoZones.size, allTaverns.size)
    // (a zone built in two halves has its barkeep with its second: until then its tavern stands empty;
    // WorldRegistry.MmoZonesAwaitingSights)
    val awaiting = allTaverns.filter(z => WorldRegistry.MmoZonesAwaitingSights.contains(WorldRegistry.mmoTownOf(z)))
    for (z <- awaiting) assertNull(s"$z awaits its barkeep", NpcDef.keeperOf(z))
    val taverns = allTaverns.filterNot(awaiting.contains)
    val barkeeps = NpcDef.keepers.filter(_.keepsTavern)
    assertEquals("a barkeep for each, in the order the insides are", taverns, barkeeps.map(_.zone))
    for (z <- taverns) {
      val k = NpcDef.keeperOf(z)
      assertNotNull(s"$z has a barkeep", k)
      assertTrue(k.keepsTavern)
      assertFalse(k.keepsShop)
      assertEquals(s"${k.name} stands in it alone", Seq(k), NpcDef.in(z))
      assertTrue(s"${k.name} says a word as their card comes up", k.greeting != null && k.greeting.trim.nonEmpty)
      assertTrue(s"${k.name} gives no quest", QuestDef.givenBy(k).isEmpty)
      assertTrue(s"${k.name} wears a character's look", CharacterDef.isValid(k.look.id))
      assertNotEquals("not the Wizard's", CharacterId.Wizard, k.look)
    }
    // The fourteen's after their shopkeepers, in a row (98 to 111: ids never move); a zone added since has its people,
    // its barkeep among them, after every one of those (the next free ids as it is built)
    val fourteen = WorldRegistry.MmoZones.take(14)
    val theirs = barkeeps.filter(k => fourteen.contains(WorldRegistry.mmoTownOf(k.zone)))
    val first = theirs.head.id
    assertEquals(NpcDef.keepers.filter(k => k.keepsShop && fourteen.contains(WorldRegistry.mmoTownOf(k.zone))).map(_.id).max + 1, first)
    assertEquals(98, first)
    assertEquals(theirs.indices.map(i => first + i), theirs.map(_.id))
    for (k <- barkeeps.filterNot(theirs.contains)) assertTrue(s"${k.name} after the fourteen's people", k.id > theirs.last.id)
  }

  @Test def aDrinkerStandsByTheNearestBarkeepWithinATalk(): Unit = {
    val garrick = NpcDef.keeperOf("citadel_tavern")
    val other = NpcDef.keeperOf("tundra_tavern")
    val flint = NpcDef.keeperOf("citadel_shop")
    val world = new WorldData("tavern", 40, 40, Array.fill[Tile](40, 40)(Tile.Grass), Seq(new Position(1, 1)), "indoors",
      npcs = Seq(Npc(garrick.key, 10, 10), Npc(other.key, 30, 10), Npc(flint.key, 10, 20), Npc("aldric", 20, 20)))
    assertEquals(garrick.key, Tavern.barkeepNear(world, 10, 13).npc)
    assertEquals("four cells off is a talk", garrick.key, Tavern.barkeepNear(world, 10, 14).npc)
    assertNull("five is too far", Tavern.barkeepNear(world, 10, 15))
    assertEquals("...but for the server's slack", garrick.key, Tavern.barkeepNear(world, 10, 15, Quest.TalkSlackCells).npc)
    assertEquals("the nearer of two", other.key, Tavern.barkeepNear(world, 28, 10, 30).npc)
    assertNull("a shopkeeper pours nothing", Tavern.barkeepNear(world, 10, 19))
    assertNull("nor does a quest giver", Tavern.barkeepNear(world, 20, 19))
    assertNull("nor anyone, in a world with nobody", Tavern.barkeepNear(null, 10, 10))
    // ...and a barkeep sells nothing
    assertNull(Shop.keeperNear(world, 10, 13))
  }

  @Test def theLookOfItEasesInAndOut(): Unit = {
    val d = new Drunkenness
    assertEquals(0f, d.intensity(0L), 0f)
    // In: from nothing toward tipsy's look over InMs, never past it, never back
    d.heard(Tavern.Tipsy, 1000L)
    assertEquals(Tavern.Tipsy, d.current)
    assertEquals(0f, d.intensity(1000L), 0f)
    var last = 0f
    var t = 1000L
    while (t <= 1000L + Drunkenness.InMs.toLong + 100) {
      val now = d.intensity(t)
      assertTrue(s"at $t: $now after $last", now >= last)
      assertTrue(now <= Drunkenness.lookOf(Tavern.Tipsy))
      last = now
      t += 37
    }
    assertEquals(Drunkenness.lookOf(Tavern.Tipsy), d.intensity(1000L + Drunkenness.InMs.toLong), 1e-6f)
    // Heard again at the same level: nothing changes
    d.heard(Tavern.Tipsy, 9000L)
    assertEquals(Drunkenness.lookOf(Tavern.Tipsy), d.intensity(9000L), 1e-6f)
    // Smashed half way in, and heard drunk then: eased from wherever the look had got to, never jumping
    d.heard(Tavern.Smashed, 10000L)
    val half = d.intensity(10000L + Drunkenness.InMs.toLong / 2)
    d.heard(Tavern.Drunk, 10000L + Drunkenness.InMs.toLong / 2)
    assertEquals(half, d.intensity(10000L + Drunkenness.InMs.toLong / 2), 1e-6f)
    // Out, more slowly than in
    assertTrue(Drunkenness.OutMs > Drunkenness.InMs)
    d.heard(Tavern.Sober, 20000L)
    assertTrue(d.intensity(20000L + Drunkenness.InMs.toLong) > 0f)
    assertEquals(0f, d.intensity(20000L + Drunkenness.OutMs.toLong), 0f)
    // The looks rise with the levels, and sober looks like nothing
    assertEquals(0f, Drunkenness.lookOf(Tavern.Sober), 0f)
    assertTrue(Drunkenness.lookOf(Tavern.Tipsy) < Drunkenness.lookOf(Tavern.Drunk))
    assertTrue(Drunkenness.lookOf(Tavern.Drunk) < Drunkenness.lookOf(Tavern.Smashed))
    assertEquals(1f, Drunkenness.lookOf(Tavern.Smashed), 0f)
    // Reset: sober at once, and when they drank forgotten
    d.heard(Tavern.Smashed, 30000L)
    d.drankAt = 30000L
    d.reset()
    assertEquals((Tavern.Sober, 0L), (d.current, d.drankAt))
    assertEquals(0f, d.intensity(30001L), 0f)
  }
}
