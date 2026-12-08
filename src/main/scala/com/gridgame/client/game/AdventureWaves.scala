package com.gridgame.client.game

import com.gridgame.common.WorldRegistry
import com.gridgame.common.model.WaveWord
import com.gridgame.common.protocol.GameEventPacket

/**
 * An adventure's waves as the server last told them (design/mmo.md, *Adventures*; GameEvent.WAVE): what is happening
 * (`WaveWord`), which wave, how many of it are left, and when the next begins, on our own clock. Heard on the packet
 * thread, read by the HUD (hud/RegionPainter); forgotten with the world it was said of (a new WORLD_INFO).
 */
trait AdventureWaves { this: GameClient =>
  /** What the waves are doing (`WaveWord`), or -1 for nothing said in this world. */
  @volatile var waveWord: Int = -1
  /** The wave it is said of. */
  @volatile var waveNumber: Int = 0
  /** How many of it are left. */
  @volatile var waveLeft: Int = 0
  /** When the next wave begins, on the system's clock (ms), or 0. */
  @volatile var waveNextAtMs: Long = 0L

  /** Are we in an adventure's hall of the MMO's world? */
  def inAnAdventure: Boolean = isMmoMode && WorldRegistry.isMmoAdventure(zoneHere)

  private[game] def heardWave(p: GameEventPacket): Unit = {
    val secs = p.getRemainingSeconds
    waveNextAtMs = if (secs > 0) System.currentTimeMillis() + secs * 1000L else 0L
    waveNumber = p.getKills.toInt
    waveLeft = p.getDeaths.toInt
    waveWord = p.getRank.toInt
  }

  /** Nothing said of any waves: a new world. */
  private[game] def forgetWaves(): Unit = {
    waveWord = -1
    waveNumber = 0
    waveLeft = 0
    waveNextAtMs = 0L
  }

  /** The seconds left until the next wave begins, as the HUD counts them down (0: none coming). */
  def waveSecondsLeft(nowMs: Long): Int =
    if (waveNextAtMs <= 0L) 0 else Math.max(0L, (waveNextAtMs - nowMs + 999L) / 1000L).toInt

  /** Is a wave under way? */
  def waveUnderWay: Boolean = waveWord == WaveWord.UNDER_WAY
}
