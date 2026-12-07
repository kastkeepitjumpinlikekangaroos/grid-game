package com.gridgame.common.model

import org.junit.Assert._
import org.junit.Test

import java.util.UUID

/**
 * The MMO's hirelings as both ends keep them (design/mmo.md, *Hirelings*; common/model `Hireling`): told by their
 * ids alone, a mob's and no town's people's or traveller's; as tough as a player of their look, and striking as often
 * as one's primary; an hour of hire, which the wire carries; and a price set against what gold comes in and what a
 * shop asks (two thousand, the owner's).
 */
class HirelingTest {
  @Test def oneIsToldByTheirIdAlone(): Unit = {
    val ids = (0L until 1000L).map(Hireling.id) ++ Seq(Hireling.id(Long.MaxValue), Hireling.id(-1L))
    ids.foreach { id =>
      assertTrue(s"$id", Hireling.is(id))
      assertTrue("a mob's, so nothing scores, counts or seats them", Mob.is(id))
      assertFalse("no town's people's", Townsfolk.is(id))
      assertFalse("no traveller's", Escort.is(id))
      assertFalse("no world bot's", WorldBot.is(id))
    }
    assertEquals("an id each", 1000, (0L until 1000L).map(Hireling.id).distinct.size)
    // ...and nobody else's is one
    val others = Seq(Mob.id(0), Mob.id(5000), Townsfolk.id(0), Townsfolk.id(23), Escort.id(0, NpcDef.all.find(_.key == "nessa").get),
      WorldBot.id(3), new UUID(0L, 7001L), UUID.randomUUID(), null)
    others.foreach(id => assertFalse(s"$id", Hireling.is(id)))
  }

  @Test def oneFightsAsAPlayerOfTheirLookDoes(): Unit = {
    // As tough as a player of the look (the townsperson they were is twice that), for every look a town wears
    Townsfolk.zones.values.flatten.toSeq.distinct.foreach { id =>
      val look = CharacterDef.get(id)
      assertEquals(look.displayName, look.maxHealth, Hireling.healthOf(look))
      // Both ends give a player their health by their id and character
      val p = new Player(Hireling.id(3), "them", new Position(1, 1), 0)
      p.setCharacterId(look.id.id)
      val player = new Player(UUID.randomUUID(), "them", new Position(1, 1), 0)
      player.setCharacterId(look.id.id)
      assertEquals(look.displayName, player.getMaxHealth, p.getMaxHealth)
    }
    // A blow as often as a player's primary, at the look's own walk in a fight
    assertEquals(com.gridgame.common.Constants.SHOOT_COOLDOWN_MS, Hireling.AttackEveryMs)
    assertEquals(1.0, Hireling.FightPace, 0.0)
  }

  @Test def aHireIsAnHourWhichTheWireCarries(): Unit = {
    assertEquals(3600L * 1000L, Hireling.ForMs)
    assertEquals(Hireling.ForMs, Hireling.onTheWire(Hireling.ForMs).toLong)
    assertEquals(0, Hireling.onTheWire(-5L))
    assertEquals(Int.MaxValue, Hireling.onTheWire(Long.MaxValue))
    assertEquals(0L, Hireling.leftMs(1000L, 2000L))
    assertEquals(500L, Hireling.leftMs(2500L, 2000L))
  }

  @Test def aHireCostsTwoThousandSeveralQuestsPay(): Unit = {
    // The owner's number (2026-12-07): two thousand for the hour, dearer than anything a shop sells and than any
    // one quest pays, so a hire is saved up for over several (and the world's own bots save their gold for one)
    assertEquals(2000, Hireling.Price)
    val dearest = Shop.Goods.map(Shop.priceOf).max
    assertTrue(s"${Hireling.Price} against the shop's dearest $dearest", Hireling.Price > dearest)
    val pays = QuestDef.all.map(_.reward)
    assertTrue(s"${Hireling.Price} against the most a quest pays, ${pays.max}", Hireling.Price > pays.max)
  }

  @Test def oneIsHiredFromWithinATalk(): Unit = {
    assertTrue(Hireling.inReach(10, 10, 14, 10))
    assertFalse(Hireling.inReach(10, 10, 15, 10))
    assertTrue("the server's slack", Hireling.inReach(10, 10, 16, 10, Quest.TalkSlackCells))
    assertFalse(Hireling.inReach(10, 10, 17, 10, Quest.TalkSlackCells))
  }
}
