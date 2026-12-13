package com.gridgame.common.model

import org.junit.Assert._
import org.junit.Test

/**
 * Gold as data (design/mmo.md, *Gold*, *The chest*): what each mob drops, more the harder it is to
 * kill; what each quest pays, more the harder it is; what a purse holds; and the chest's own
 * numbers, which both ends keep.
 */
class GoldTest {
  private def blow(m: CharacterDef): Int = ProjectileDef.get(m.primaryProjectileType).damage

  @Test def everyMobDropsGoldAndNobodyElseDoes(): Unit = {
    for (m <- CharacterDef.mobs) {
      assertTrue(s"${m.displayName} drops ${Gold.droppedBy(m)}", Gold.droppedBy(m) >= 1)
      assertEquals(Gold.droppedBy(m), Gold.droppedBy(m.id.id))
    }
    for (c <- CharacterDef.all) assertEquals(s"${c.displayName} is no mob", 0, Gold.droppedBy(c.id.id))
    assertEquals(0, Gold.droppedBy(null: CharacterDef))
    // (an id past the last mob's: 200 was one until the Reef's Anglerfish took it, 2026-12-13)
    assertEquals("nor an id that is nobody's", 0, Gold.droppedBy(250.toByte))
  }

  @Test def aMobThatIsHarderToKillDropsMore(): Unit = {
    val mobs = CharacterDef.mobs
    // Tougher and hitting at least as hard, or hitting harder and at least as tough: never less
    for (a <- mobs; b <- mobs if a.maxHealth >= b.maxHealth && blow(a) >= blow(b))
      assertTrue(s"${a.displayName} (${a.maxHealth}, ${blow(a)}) drops no less than ${b.displayName} (${b.maxHealth}, ${blow(b)})",
        Gold.droppedBy(a) >= Gold.droppedBy(b))
    // What it is made of: a coin for so much health, and one for so much of its blow
    for (m <- mobs)
      assertEquals(m.displayName, Math.round(m.maxHealth / Gold.HealthACoin + blow(m) / Gold.DamageACoin), Gold.droppedBy(m))
    // The two kinds: the ones that lumber, each a fight of its own, drop three times what the ones
    // that run do and more
    val (lumber, run) = mobs.partition(_.moveSpeed < 0.6f)
    assertTrue(lumber.nonEmpty && run.nonEmpty)
    assertTrue(s"${lumber.map(Gold.droppedBy).min} against ${run.map(Gold.droppedBy).max}",
      lumber.map(Gold.droppedBy).min >= 2 * run.map(Gold.droppedBy).max)
    // As they stand (move a mob's health or its blow and this moves with it, on purpose)
    assertEquals(Seq(7, 10, 30, 27, 26, 7, 30, 8, 34,
      26, 6, 9, 32, 10, 6, 26, 34, 6, 10, 7, 28, 9, 7, 27, 32, 6, 8, 6, 31, 9, 7, 32, 28, 8, 8, 5, 33, 5, 7, 30, 34, 5, 9, 7, 32,
      10, 29, 6, 33, 6,
      31, 5, 33, 5, 6,
      8, 7, 32, 6, 30,
      28, 7, 9, 7, 33,
      5, 7, 9, 26, 34,
      // the Arcanum's (plans/mmo-bigger-world-zone-arcanum.md): the Living Tome, the Runeguard, the Familiar, the
      // Homunculus, the Arcane Sentry
      6, 37, 6, 7, 29,
      // the Carnival's (plans/mmo-bigger-world-zone-carnival.md): the Carousel Horse, the Clockwork Monkey, the Fluff, the
      // Jack-in-the-Box, the Strongman
      9, 7, 6, 28, 35,
      // the Ironpeaks' (plans/mmo-bigger-world-zone-ironpeaks.md): the Kobold Miner, the Rust Wasp, the Runaway Cart, the
      // Cave Bear, the Rock Troll
      7, 5, 9, 32, 37,
      // the Reef's (plans/mmo-bigger-world-zone-reef.md): the Moray, the Sea Urchin, the Pufferfish, the Anglerfish, the Giant
      // Clam
      7, 5, 7, 33, 36), mobs.map(Gold.droppedBy))
  }

  @Test def aQuestPaysMoreTheHarderItIs(): Unit = {
    for (q <- QuestDef.all if !q.isEscort) {
      assertTrue(s"'${q.title}' pays ${q.reward}", q.reward > 0)
      assertEquals(s"'${q.title}' is paid by what it asks", Gold.paidFor(q.mob, q.count), q.reward)
      assertEquals("in tens", 0, q.reward % Gold.QuestRound)
      // As much again as its kills dropped on the way, to the nearest ten
      assertEquals(q.title, (q.count * Gold.droppedBy(q.target) * Gold.QuestShare).toDouble, q.reward.toDouble, Gold.QuestRound / 2.0)
      // More of the same mob is more gold, and so is as many of a harder one
      assertTrue(Gold.paidFor(q.mob, q.count + 10) > q.reward)
      assertTrue(Gold.paidFor(q.mob, q.count - 10) < q.reward)
    }
    assertTrue("twenty-five yetis are worth more than twenty-five rats",
      Gold.paidFor(CharacterId.Yeti, 25) > Gold.paidFor(CharacterId.GiantRat, 25))
    assertEquals("nothing for nothing", 0, Gold.paidFor(CharacterId.GiantRat, 0))
    assertEquals(0, Gold.paidFor(CharacterId.Wizard, 50))
    // As they stand: the nine zones' first nine, then each one's other four, then their escorts; then each
    // zone added since, its five (the Hollow's, the Tangle's, the Aerie's and its escort), then the west column's
    // other two escorts, written with the Aerie (Hue's, Skye's). The Cinderlands' brutes, glasshorns and
    // salamanders and the Hollow's crows were asked for again as the Tangle came beside them (their camps moved),
    // the Tundra's snowmen and rams and the Hollow's mandrakes as the Aerie did, the Archipelago's seals as the
    // Shogunate did, and the Colony's drones and the Shogunate's oni as the Metropolis did; then the Shogunate's five;
    // then the Metropolis's five and its escort, and the east column's other escort, Meridian's, written with it.
    // Fifteen were asked for again as the wonders came into their zones (design/mmo.md, *Wonders*: the camps round
    // each moved): Mort's, Hollis's, Quill's, Anselm's, Hester's, Pholus's, Wren's, Graves's, the Elders', Sura's,
    // Altair's, Celeste's, Suzaku's, Shiro's and Juniper's. An escort is 300 a gate since the zones were made four
    // times as wide (2026-12-12; 200 until then). Then the zones added since then, from 84 in their givers' order: the
    // Arcanum's five (its escort came with the Reef's), the Carnival's five (its escort came with the Ironpeaks'), the
    // Ironpeaks' five and the two escorts of the ring it closes with the Carnival, a gate each, and the Reef's five and the
    // two escorts of the ring it closes with the Arcanum, the last, a gate each
    assertEquals(Seq(350, 400, 750, 680, 570, 220, 600, 480, 680,
      210, 210, 480, 160, 150, 150, 610, 310, 500, 270, 150, 170, 490, 220, 320, 280, 140, 210, 210, 190,
      340, 640, 220, 130, 200, 500, 160, 250, 180, 300, 340, 130, 130, 260, 180, 140,
      300, 300, 300, 300, 300, 300, 300, 300, 600,
      400, 730, 140, 330, 160,
      870, 80, 630, 150, 90,
      370, 180, 580, 170, 140, 300,
      300, 600,
      780, 110, 250, 110, 430,
      150, 110, 260, 570, 480, 300,
      300,
      240, 440, 140, 170, 410,
      220, 280, 420, 390, 180,
      280, 270, 180, 450, 590, 300, 300,
      280, 210, 180, 460, 580, 300, 300), QuestDef.all.map(_.reward))
  }

  @Test def anEscortPaysByTheGatesBetweenWhereItsTravellerWaitsAndHome(): Unit = {
    // design/mmo.md, *Escorts*: a walk through each zone between, and back for them from wherever they fall
    for (q <- QuestDef.all if q.isEscort) {
      val gates = Escort.gatesBetween(q.zone, q.to)
      assertEquals(s"'${q.title}', ${q.zone} to ${q.to}", gates * Gold.EscortGate, q.reward)
      assertEquals(q.reward, Gold.paidForEscort(q.zone, q.to))
    }
    assertEquals("one gate", Gold.EscortGate, Gold.paidForEscort("citadel", "necropolis"))
    assertEquals("two", 2 * Gold.EscortGate, Gold.paidForEscort("tundra", "citadel"))
    assertEquals("corner to corner, four", 4 * Gold.EscortGate, Gold.paidForEscort("tundra", "acropolis"))
    // the west column's ring: Lady Vesper's and Hue's a gate each, Skye's two (through the Hollow, then north again)
    assertEquals(Gold.EscortGate, Gold.paidForEscort("aerie", "hollow"))
    assertEquals(Gold.EscortGate, Gold.paidForEscort("hollow", "tangle"))
    assertEquals(2 * Gold.EscortGate, Gold.paidForEscort("tangle", "aerie"))
    // and the east column's, Meridian's and Kodama's, a gate each
    assertEquals(Gold.EscortGate, Gold.paidForEscort("shogunate", "metropolis"))
    assertEquals(Gold.EscortGate, Gold.paidForEscort("metropolis", "shogunate"))
    assertEquals("nothing to stay where they are", 0, Gold.paidForEscort("dunes", "dunes"))
    assertEquals("nor to or from somewhere that is no zone of the nine", 0, Gold.paidForEscort("citadel", "citadel_tavern"))
    assertEquals(0, Gold.paidForEscort(null, "dunes"))
  }

  @Test def aPurseOnlyGrowsAndNoFurtherThanItHolds(): Unit = {
    assertEquals(47, Gold.plus(40, 7))
    assertEquals(40, Gold.plus(40, 0))
    assertEquals("earning less than nothing takes nothing", 40, Gold.plus(40, -5))
    assertEquals(Gold.Most, Gold.plus(Gold.Most - 3, 10))
    assertEquals(Gold.Most, Gold.plus(Gold.Most, Int.MaxValue))
  }

  @Test def goldOnTheGroundsNumbers(): Unit = {
    assertEquals("taken from as near as an item is", com.gridgame.common.Constants.ITEM_PICKUP_RADIUS, Gold.PickupCells)
    assertTrue("seen to fall before anyone has it", Gold.SettleMs >= 200L && Gold.SettleMs <= 1000L)
    // Long enough to come back from a death for it: the wait for the next life, and a run from the
    // region out to the wilds
    assertTrue(Gold.LiesMs >= com.gridgame.common.Constants.RESPAWN_DELAY_MS + 20000L)
    assertTrue(Gold.MostPiles >= 100)
  }

  @Test def theChestsNumbers(): Unit = {
    assertTrue(Chest.GoldLeast > 0 && Chest.GoldMost > Chest.GoldLeast)
    // Worth finding: at its least what the least of the quests pays and more, at its most more than any
    assertTrue(Chest.GoldLeast >= QuestDef.all.map(_.reward).min)
    assertTrue(Chest.GoldMost > QuestDef.all.map(_.reward).max)
    // One more guard than a camp has, and none where there are no camps
    assertEquals(6, Chest.guards(5))
    assertEquals(3, Chest.guards(2))
    assertEquals(0, Chest.guards(0))
    // Opened from beside it: to the cell
    assertTrue(Chest.inReach(50, 50, 53, 50))
    assertFalse(Chest.inReach(50, 50, 54, 50))
    assertTrue("the server's slack", Chest.inReach(50, 50, 55, 50, Chest.OpenSlackCells))
    assertFalse(Chest.inReach(50, 50, 56, 50, Chest.OpenSlackCells))
    assertTrue("its guards stand clear of it, inside their ground", Chest.GuardsClearCells < Chest.GuardCells)
    assertTrue("gone for minutes once opened", Chest.AwayMs >= 60000L)
  }
}
