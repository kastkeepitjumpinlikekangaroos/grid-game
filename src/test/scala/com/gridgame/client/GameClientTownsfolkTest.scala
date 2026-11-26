package com.gridgame.client

import com.gridgame.client.render.LiveStandings
import com.gridgame.common.WorldRegistry
import com.gridgame.common.model._
import com.gridgame.common.protocol._
import org.junit.Assert._
import org.junit.Test

import java.util.UUID

/**
 * The MMO's townsfolk as the client has them (design/mmo.md, *Townsfolk*): players in sight like any
 * other, wearing roster characters' looks, told apart by their ids. Whoever a town wants is so by the
 * server's word, the flag on every update about them, and so are we: our death ends it, and a new match
 * and a crossing's cut forget it. A townsperson's death is a death and nothing else; its kill of us is
 * our death under "Townsfolk"; and a townsperson is nobody on the scoreboard.
 */
class GameClientTownsfolkTest {
  private val town = Region("The Citadel", "sky", 30, 30, 20, hub = true)
  private val gate = Gate("north", "wildwood", "south", padX = 20, padY = 0, padWidth = 7, padHeight = 6, arriveX = 23, arriveY = 10)
  private val zoneMap: WorldData = {
    val base = WorldData.createEmpty(60, 60)
    new WorldData("The Citadel", 60, 60, base.tiles, base.spawnPoints, "sky", Seq(town), Seq(gate))
  }
  private val t = new TestClient(zoneMap)
  private val c = t.client
  private val Crusader = CharacterId.Crusader.id
  private val guard = Townsfolk.id(4)
  private val foe = UUID.randomUUID()
  private var seq = 60000
  private def nextSeq(): Int = { seq += 1; seq }

  private def inTheWorld(): Unit = {
    c.joinMmo()
    t.lobby(LobbyAction.JOINED, lobbyId = 40, status = 1)
    t.startMatch(spawn = (30, 32))
    t.join(guard, 33, 32, name = Townsfolk.Name, charId = Crusader, health = 290)
    t.join(foe, 27, 32, charId = CharacterId.Wizard.id)
  }

  @Test def oneIsInSightAsAPlayerIsAndTougherThanItsLook(): Unit = {
    inTheWorld()
    val p = c.getPlayers.get(guard)
    assertNotNull(p)
    assertEquals(Crusader, p.getCharacterId)
    assertEquals("twice its look's health, as the server gives it", CharacterDef.get(CharacterId.Crusader).maxHealth * Townsfolk.HealthTimes, p.getMaxHealth)
    assertEquals(290, p.getHealth)
  }

  @Test def whoeverATownWantsIsSoByTheServersWord(): Unit = {
    inTheWorld()
    val p = c.getPlayers.get(foe)
    assertFalse(p.isWantedByTown)
    t.update(foe, 27, 32, flags2 = Townsfolk.WantedFlag, charId = CharacterId.Wizard.id)
    assertTrue(p.isWantedByTown)
    // Among the other flags, not instead of them
    t.update(foe, 27, 32, flags2 = Townsfolk.WantedFlag | 0x02, charId = CharacterId.Wizard.id)
    assertTrue(p.isWantedByTown && p.isPoisoned)
    // Forgiven: the next word without it
    t.update(foe, 27, 32, charId = CharacterId.Wizard.id)
    assertFalse(p.isWantedByTown)
    // Killed, they have paid, whatever came before
    t.update(foe, 27, 32, flags2 = Townsfolk.WantedFlag, charId = CharacterId.Wizard.id)
    t.gameEvent(GameEvent.KILL, who = guard, target = foe, kills = 1, spawn = (27, 32))
    assertFalse(p.isWantedByTown)
  }

  @Test def weAreWantedByTheServersWordUntilWeDie(): Unit = {
    inTheWorld()
    assertFalse(c.wantedByTown)
    t.update(t.id, 30, 32, flags2 = Townsfolk.WantedFlag)
    assertTrue(c.wantedByTown)
    assertSame("the town we were nearest", town, c.wantedBy)
    val since = c.wantedSince
    assertTrue(since > 0L)
    // Said again, it is the same time wanted, not a new one
    Thread.sleep(2)
    t.update(t.id, 30, 32, flags2 = Townsfolk.WantedFlag)
    assertEquals(since, c.wantedSince)
    // Our death ends it, whichever of the update or the KILL says so first
    t.gameEvent(GameEvent.KILL, who = guard, target = t.id, kills = 1)
    assertTrue(c.getIsDead)
    assertFalse(c.wantedByTown)
    // Forgiven while alive: the next word without it
    t.gameEvent(GameEvent.RESPAWN, who = t.id, spawn = (30, 32))
    t.update(t.id, 30, 32, flags2 = Townsfolk.WantedFlag)
    assertTrue(c.wantedByTown)
    t.update(t.id, 30, 32)
    assertFalse(c.wantedByTown)
  }

  @Test def aNewMatchAndACrossingsCutForgetIt(): Unit = {
    inTheWorld()
    t.update(t.id, 30, 32, flags2 = Townsfolk.WantedFlag)
    assertTrue(c.wantedByTown)
    c.processPacket(new GameEventPacket(nextSeq(), t.id, GameEvent.CROSSING, 40.toShort, 0, 0.toShort, 0.toShort, null,
      CrossingWord.GOING, 0.toShort, 0.toShort, WorldRegistry.MmoZones.indexOf("wildwood").toByte))
    assertNotNull("crossing", c.zoneChange)
    assertFalse("the zone left's word on us", c.wantedByTown)
    assertNull(c.wantedBy)
    t.update(t.id, 30, 32, flags2 = Townsfolk.WantedFlag)
    assertTrue(c.wantedByTown)
    t.startMatch(spawn = (30, 32))
    assertFalse("a new match's", c.wantedByTown)
  }

  @Test def aTownspersonsDeathIsADeathAndNothingElse(): Unit = {
    inTheWorld()
    // Killed by us (we were wanted, or it couldn't have been): the death, and nothing scored
    t.gameEvent(GameEvent.KILL, who = t.id, target = guard, kills = 0, rank = Crusader + 1, spawn = (33, 32))
    assertTrue("dead on our screen", c.getPlayers.get(guard).isDead)
    assertTrue("and seen dying", c.getDeathAnimations.containsKey(guard))
    assertEquals("no kill of ours", 0, c.killCount)
    assertEquals("no run begun", 0, c.killStreak)
    assertNull("nothing announced", c.lastKill)
    assertEquals("nothing in the feed", 0, c.killFeed.size)
    assertEquals("and nobody's tally moved", (0, 0), (c.killsOf(t.id), c.deathsOf(guard)))
  }

  @Test def aTownspersonsKillOfUsIsOurDeathUnderTownsfolk(): Unit = {
    inTheWorld()
    t.gameEvent(GameEvent.KILL, who = guard, target = t.id, kills = 1)
    assertTrue(c.getIsDead)
    assertEquals("a death like any other", 1, c.deathCount)
    assertEquals(Townsfolk.Name, c.lastKillerCharacterName)
    assertEquals("their look's face", Crusader, c.lastKillerCharacter)
    val feed = c.killFeed.get(c.killFeed.size - 1)
    assertEquals((Townsfolk.Name, "You"), (feed.killerName, feed.victimName))
    assertEquals(Crusader, feed.killerCharacter)
  }

  @Test def aTownspersonIsNobodyOnTheScoreboard(): Unit = {
    inTheWorld()
    val board = new LiveStandings()
    board.gather(c)
    assertEquals("us and the Wizard", Set(t.id, foe), board.ids.take(board.count).toSet)
    t.leave(guard)
    board.gather(c)
    assertFalse("nor once gone", board.ids.take(board.count).contains(guard))
  }
}
