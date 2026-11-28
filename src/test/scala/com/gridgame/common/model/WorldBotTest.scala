package com.gridgame.common.model

import org.junit.Assert._
import org.junit.Test

import java.util.UUID

/** The MMO's own bots told by their ids alone (design/mmo.md, *Bots*): the server keeps them apart from
  * players, lobbies' bots and every kind of mob, and nothing on the client needs to. */
class WorldBotTest {
  @Test def oneIsToldByItsIdAlone(): Unit = {
    val bot = WorldBot.id(7)
    assertTrue(WorldBot.is(bot))
    assertTrue("a bot, as far as whatever counts bots out goes", TeamAssignment.isBot(bot))
    assertFalse("and no mob: struck, scored and counted as a player", Mob.is(bot))
    assertFalse(Townsfolk.is(bot))
    assertFalse(Escort.is(bot))
    // Nobody else is one
    assertFalse("a player", WorldBot.is(UUID.randomUUID()))
    assertFalse("a lobby's bot", WorldBot.is(new UUID(0L, 3)))
    assertFalse("a mob", WorldBot.is(Mob.id(5)))
    assertFalse("one of a town's people", WorldBot.is(Townsfolk.id(5)))
    assertFalse("nobody", WorldBot.is(null))
  }

  @Test def eachHasAnIdOfItsOwnAndTheNumbersComeRound(): Unit = {
    assertEquals(100, (0L until 100L).map(WorldBot.id).distinct.size)
    // A server's count of them comes round below the mobs' ids rather than into them
    val last = WorldBot.id((1L << 39) - 1)
    assertTrue(WorldBot.is(last) && !Mob.is(last))
    assertEquals(WorldBot.id(0), WorldBot.id(1L << 39))
  }
}
