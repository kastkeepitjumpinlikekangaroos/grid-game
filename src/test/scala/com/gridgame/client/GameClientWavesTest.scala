package com.gridgame.client

import com.gridgame.common.WorldRegistry
import com.gridgame.common.model._
import com.gridgame.common.protocol._
import org.junit.Assert._
import org.junit.Test

import java.util.UUID

/**
 * An adventure's waves as the client keeps them (design/mmo.md, *Adventures*; client/game `AdventureWaves`): each of the
 * server's words (GameEvent.WAVE: coming, under way and how many are left, cleared, the party fallen) taken as it comes,
 * the seconds to the next counted down on our own clock and rounded up; in a hall only in the world and only in a hall
 * (`inAnAdventure`); and forgotten with the world it was said of (a new WORLD_INFO, a crossing's, or a new match).
 */
class GameClientWavesTest {
  private val t = new TestClient()
  private val c = t.client
  private var seq = 50000
  private def nextSeq(): Int = { seq += 1; seq }
  private val Hall = WorldRegistry.MmoAdventures.head

  private def inTheWorld(zone: String): Unit = {
    c.joinMmo()
    t.lobby(LobbyAction.JOINED, lobbyId = 40, status = 1)
    t.startMatch(spawn = (20, 20))
    t.receive(new WorldInfoPacket(nextSeq(), WorldRegistry.mmoZoneFile(zone)))
  }

  private def wave(word: Byte, n: Int, left: Int, secs: Int): Unit =
    t.receive(new GameEventPacket(nextSeq(), t.id, Packet.getCurrentTimestamp, GameEvent.WAVE, 7.toShort, secs,
      n.toShort, left.toShort, null, word, 0.toShort, 0.toShort))

  @Test def eachWordIsTakenAsItComesAndItsSecondsCountedDown(): Unit = {
    inTheWorld(Hall)
    assertTrue(c.inAnAdventure)
    assertEquals("nothing said yet", -1, c.waveWord)
    val before = System.currentTimeMillis()
    wave(WaveWord.COMING, 1, 0, 6)
    val after = System.currentTimeMillis()
    assertEquals(WaveWord.COMING.toInt, c.waveWord)
    assertEquals(1, c.waveNumber)
    assertTrue(c.waveNextAtMs >= before + 6000L && c.waveNextAtMs <= after + 6000L)
    // Counted down on our own clock, a part of a second shown as the whole second it is in
    val at = c.waveNextAtMs
    assertEquals(6, c.waveSecondsLeft(at - 6000L))
    assertEquals(6, c.waveSecondsLeft(at - 5001L))
    assertEquals(5, c.waveSecondsLeft(at - 5000L))
    assertEquals(1, c.waveSecondsLeft(at - 1L))
    assertEquals(0, c.waveSecondsLeft(at))
    assertEquals("never below none", 0, c.waveSecondsLeft(at + 10000L))
    // Under way: how many are left, and nothing coming
    wave(WaveWord.UNDER_WAY, 1, 9, 0)
    assertTrue(c.waveUnderWay)
    assertEquals((1, 9), (c.waveNumber, c.waveLeft))
    assertEquals(0L, c.waveNextAtMs)
    assertEquals(0, c.waveSecondsLeft(System.currentTimeMillis()))
    wave(WaveWord.UNDER_WAY, 1, 4, 0)
    assertEquals(4, c.waveLeft)
    wave(WaveWord.CLEARED, 1, 0, 8)
    assertFalse(c.waveUnderWay)
    assertEquals(WaveWord.CLEARED.toInt, c.waveWord)
    assertEquals(8, c.waveSecondsLeft(c.waveNextAtMs - 8000L))
    wave(WaveWord.FALLEN, 1, 0, 10)
    assertEquals(WaveWord.FALLEN.toInt, c.waveWord)
  }

  @Test def aNewWorldOrANewMatchForgetsThem(): Unit = {
    inTheWorld(Hall)
    wave(WaveWord.UNDER_WAY, 3, 7, 0)
    // Back up the hall's door: the zone's WORLD_INFO
    t.receive(new WorldInfoPacket(nextSeq(), WorldRegistry.mmoZoneFile("citadel")))
    assertFalse(c.inAnAdventure)
    assertEquals((-1, 0, 0, 0L), (c.waveWord, c.waveNumber, c.waveLeft, c.waveNextAtMs))
    // Down again, and a new match (the lobby browser's next) forgets them too
    t.receive(new WorldInfoPacket(nextSeq(), WorldRegistry.mmoZoneFile(Hall)))
    wave(WaveWord.COMING, 1, 0, 6)
    t.startMatch(spawn = (20, 20))
    assertEquals(-1, c.waveWord)
    assertEquals(0L, c.waveNextAtMs)
  }

  @Test def aHallIsOnlyAnAdventureInTheWorld(): Unit = {
    // A match on a hall's map (a dev tool's, say) is no adventure; nor is a zone of the world that isn't a hall
    t.startMatch(spawn = (20, 20))
    t.receive(new WorldInfoPacket(nextSeq(), WorldRegistry.mmoZoneFile(Hall)))
    assertFalse(c.inAnAdventure)
    inTheWorld("citadel")
    assertFalse(c.inAnAdventure)
    inTheWorld(WorldRegistry.MmoAdventures.last)
    assertTrue(c.inAnAdventure)
    assertTrue(WorldRegistry.MmoAdventures.forall(WorldRegistry.isMmoAdventure))
    assertFalse(WorldRegistry.isMmoAdventure(null))
  }
}
