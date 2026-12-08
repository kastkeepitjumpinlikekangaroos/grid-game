package com.gridgame.common.model

/**
 * Where an adventure's waves come from (design/mmo.md, *Adventures*): the mobs that come down its hall, by the
 * names the game knows them by (CharacterDef.mobNamed), a wave of one kind at a time in this order and round
 * again, and the rectangle of the far end of the hall they stand in as each wave begins (`waves` in an adventure's
 * map: scripts/generate_adventures.py). A map with none is no adventure.
 */
final case class WaveSpawn(mobs: Seq[String], x: Int, y: Int, width: Int, height: Int) {
  /** Is (px, py) in the rectangle the waves begin in? */
  def contains(px: Int, py: Int): Boolean = px >= x && px < x + width && py >= y && py < y + height
}

/**
 * The rules of an adventure, which both ends keep (design/mmo.md, *Adventures*): beneath each wonder of the MMO's
 * world a hall of its own, a copy a party, down which its zone's mobs come in waves that march slowly at whoever
 * is in it. The server runs them (server/game `Waves`); a client is told how they stand (GameEvent.WAVE).
 */
object Adventure {
  /** How long after the first of a party comes into the hall the first wave begins. */
  val FirstWaveMs: Long = 6000L

  /** How long after a wave is cleared the next begins. */
  val BreatherMs: Long = 8000L

  /** How long after the whole party has fallen (every player in the hall dead at once) the waves begin again from
    * the first, the hall cleared of what was left of the last. */
  val AgainMs: Long = 10000L

  /** How much health a wave's mobs come to between them, the first wave's, and how much more each wave after it
    * brings: a wave of rats is many and a wave of yetis few. */
  val FirstWaveHealth: Int = 600
  val WaveHealthMore: Int = 250

  /** A wave is never fewer than this, nor more. */
  val LeastInAWave: Int = 2
  val MostInAWave: Int = 30

  /** A mob of a wave marches: while whoever it is after is further off than this, each of its steps takes
    * [[MarchPace]] times its own; nearer, it closes at its own pace. */
  val MarchCells: Int = 7
  val MarchPace: Float = 2.5f

  /** The kind of mob wave `n` (from 1) is, by the name the game knows it by: the map's in turn, round again. */
  def kindOf(spawn: WaveSpawn, n: Int): String = spawn.mobs((Math.max(1, n) - 1) % spawn.mobs.size)

  /** How many of a kind with `health` wave `n` (from 1) is. */
  def sizeOf(n: Int, health: Int): Int = {
    val budget = FirstWaveHealth + WaveHealthMore * (Math.max(1, n) - 1)
    Math.max(LeastInAWave, Math.min(MostInAWave, Math.round(budget.toFloat / Math.max(1, health))))
  }
}

/** How an adventure's waves stand, as GameEvent.WAVE's `rank` says it. */
object WaveWord {
  /** Wave `kills` begins in `remainingSeconds`. */
  val COMING: Byte = 0
  /** Wave `kills` is in the hall, `deaths` of it left. */
  val UNDER_WAY: Byte = 1
  /** Wave `kills` is cleared; the next begins in `remainingSeconds`. */
  val CLEARED: Byte = 2
  /** The whole party has fallen: the hall is cleared, and the waves begin again from the first in `remainingSeconds`. */
  val FALLEN: Byte = 3
}
