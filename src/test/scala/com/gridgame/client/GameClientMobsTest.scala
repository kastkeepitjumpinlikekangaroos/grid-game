package com.gridgame.client

import com.gridgame.client.audio.{AbilitySounds, AudioManager}
import com.gridgame.client.render.LiveStandings
import com.gridgame.client.render.projectiles.GLProjectileRenderers
import com.gridgame.common.model._
import com.gridgame.common.protocol._
import org.junit.Assert._
import org.junit.Test

import java.util.UUID

/**
 * The MMO's mobs as the client has them (design/mmo.md, *Mobs*): players in sight like any other,
 * known for what they are by their character. A mob's death is a death and nothing else (nothing is
 * scored for one, so nothing is counted, listed or announced); a mob's kill of us is our death, and
 * the feed names it; a mob is nobody on the scoreboard; and its blow has a look and a sound.
 */
class GameClientMobsTest {
  private val t = new TestClient()
  private val c = t.client
  private val Yeti = CharacterId.Yeti.id
  private val yeti = Mob.id(3)
  private val foe = UUID.randomUUID()

  private def inAMatch(): Unit = {
    t.startMatch(spawn = (5, 5))
    t.join(yeti, 9, 9, name = "Yeti", charId = Yeti)
    t.join(foe, 12, 9, charId = CharacterId.Wizard.id)
  }

  /** The server's word that a mob died by `who`: a KILL naming what it was, its killer's tally as it stood. */
  private def mobKilled(who: UUID, kills: Int = 0): Unit =
    t.gameEvent(GameEvent.KILL, who = who, target = yeti, kills = kills, rank = Yeti + 1, spawn = (9, 9))

  @Test def aMobIsInSightAsAPlayerIs(): Unit = {
    inAMatch()
    val p = c.getPlayers.get(yeti)
    assertNotNull(p)
    assertEquals(Yeti, p.getCharacterId)
    assertEquals("its own health, not a player's", CharacterDef.get(CharacterId.Yeti).maxHealth, p.getMaxHealth)
    assertEquals("named for what it is", "Yeti", com.gridgame.client.i18n.I18n.characterName(CharacterDef.get(p.getCharacterId)))
  }

  @Test def aMobsDeathIsADeathAndNothingElse(): Unit = {
    inAMatch()
    mobKilled(t.id)
    assertTrue("dead on our screen", c.getPlayers.get(yeti).isDead)
    assertTrue("and seen dying", c.getDeathAnimations.containsKey(yeti))
    assertEquals("no kill of ours", 0, c.killCount)
    assertEquals("no run begun", 0, c.killStreak)
    assertNull("nothing announced", c.lastKill)
    assertEquals("nothing in the feed", 0, c.killFeed.size)
    assertEquals("and nobody's tally moved", (0, 0, 0), (c.killsOf(t.id), c.deathsOf(yeti), c.killsOf(yeti)))
  }

  @Test def aMobKilledIsNoPartOfARunAndNoFirstBlood(): Unit = {
    inAMatch()
    // A mob first: the match's first kill of a player is still its first blood
    mobKilled(t.id)
    t.gameEvent(GameEvent.KILL, who = t.id, target = foe, kills = 1)
    assertEquals(1, c.killStreak)
    assertTrue("first blood", c.lastKill.firstBlood)
    val announced = c.lastKill
    t.gameEvent(GameEvent.RESPAWN, who = yeti, spawn = (9, 9))
    mobKilled(t.id, kills = 1)
    assertEquals("the run is what it was", 1, c.killStreak)
    assertSame("and what was announced still is", announced, c.lastKill)
    assertEquals("our kills as the server counts them", 1, c.killCount)
    t.gameEvent(GameEvent.KILL, who = t.id, target = foe, kills = 2)
    assertEquals(2, c.killStreak)
    assertEquals("two kills in the feed, and no mob", 2, c.killFeed.size)
  }

  @Test def someoneElsesKillOfAMobSaysNothing(): Unit = {
    inAMatch()
    mobKilled(foe)
    assertTrue(c.getPlayers.get(yeti).isDead)
    assertEquals(0, c.killFeed.size)
    assertEquals((0, 0), (c.killsOf(foe), c.deathsOf(yeti)))
  }

  @Test def aMobBackAtItsCampIsAliveAgain(): Unit = {
    inAMatch()
    mobKilled(t.id)
    t.gameEvent(GameEvent.RESPAWN, who = yeti, spawn = (20, 20))
    val p = c.getPlayers.get(yeti)
    assertFalse(p.isDead)
    assertEquals((20, 20), (p.getPosition.getX, p.getPosition.getY))
  }

  @Test def aMobsKillOfUsIsOurDeathAndTheFeedNamesIt(): Unit = {
    inAMatch()
    t.gameEvent(GameEvent.KILL, who = yeti, target = t.id, kills = 1)
    assertTrue(c.getIsDead)
    assertEquals("a death like any other", 1, c.deathCount)
    assertEquals("Yeti", c.lastKillerCharacterName)
    assertEquals(Yeti, c.lastKillerCharacter)
    val feed = c.killFeed.get(c.killFeed.size - 1)
    assertEquals(("Yeti", "You"), (feed.killerName, feed.victimName))
    assertEquals(Yeti, feed.killerCharacter)
    assertTrue(feed.onUs && !feed.byUs)
  }

  @Test def aMobIsNobodyOnTheScoreboard(): Unit = {
    inAMatch()
    val board = new LiveStandings()
    board.gather(c)
    assertEquals("us and the Wizard", Set(t.id, foe), board.ids.take(board.count).toSet)
    // Out of sight, kept apart, it is still nobody on it
    val gone = UUID.randomUUID()
    t.join(gone, 14, 9, charId = CharacterId.Golem.id)
    t.leave(gone)
    t.leave(yeti)
    board.gather(c)
    assertFalse(board.ids.take(board.count).contains(yeti))
  }

  @Test def everyMobsBlowHasALookAndASound(): Unit = {
    for (m <- CharacterDef.mobs) {
      val blow = m.primaryProjectileType
      assertNotNull(s"${m.displayName}'s ${ProjectileDef.get(blow).name} is drawn", GLProjectileRenderers.getRenderer(m.id.id, blow))
      val sound = AbilitySounds.forAttack(blow, m.id.id)
      assertNotEquals(s"${m.displayName}'s blow is heard as its own kind, not as a plain bolt", "atk_normal_bolt", sound)
      assertTrue(s"$sound is a sound there is", AbilitySounds.allSoundNames.contains(sound))
      assertEquals(s"${m.displayName}'s sounds are readied as it comes into sight", Seq(sound), AbilitySounds.soundsOf(m.id.id))
    }
  }
}
