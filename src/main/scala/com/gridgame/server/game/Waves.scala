package com.gridgame.server.game

import com.gridgame.common.model._
import com.gridgame.common.protocol._

import java.util.UUID

/**
 * An adventure's waves (design/mmo.md, *Adventures*; common/model `Adventure`): the world of an adventure's hall (its
 * map's `waves`: `WorldData.waves`), a copy a party, has its zone's mobs come down it in waves, one kind a wave in the
 * map's turn, from the hall's far end. The first wave begins `Adventure.FirstWaveMs` after the first of them comes in;
 * each wave is so much of its kind's health between them (`Adventure.sizeOf`), more each wave; a wave's mobs march at
 * whoever is nearest, wherever they are in the hall, slowly until they are near (Mobs, `MobCamp.marching`), and stay
 * dead; once every one of a wave is dead the next begins `Adventure.BreatherMs` later. **Whenever every player in the
 * hall is dead at once, the party has fallen**: what is left of the wave falls where it stands, and the waves begin again
 * from the first `Adventure.AgainMs` later (they come back to life by the door, as a death in any world brings a player
 * back in the region they fell in). With nobody left in the hall it is all forgotten, and whoever comes into it next (it
 * lingers a while, as any zone does) begins from the first wave. A wave's mobs drop no gold and count toward no quest
 * (Lives.mobKilled): what an adventure pays is still to be made.
 *
 * Everyone in the hall is told how the waves stand by TCP (GameEvent.WAVE, `WaveWord`), as it changes and as they
 * arrive (`waveArrives`). All of it is the mobs' clock's (`waveLook`, from Mobs.tickMobs, on each look round), but the
 * word to an arrival, which only reads what the clock last said.
 */
trait Waves { this: GameInstance =>
  // The mobs' clock's own: the wave that is or was last in the hall (0: none yet), its camp while it stands, and when
  // the next begins (0: none booked)
  private var wave = 0
  private var waveCamp: MobCamp = _
  private var nextWaveAt = 0L
  private var leftTold = -1
  // What everyone in the hall was last told, for an arrival: (word, wave, left, when the next begins), or null
  @volatile private var waveTold: (Byte, Int, Int, Long) = _

  /** The wave in the hall now, or the last (0 for none yet): the tests'. */
  private[server] def waveNumber: Int = wave

  /** The mobs of the wave in the hall now, or none (the tests'). */
  private[server] def waveMobs: Seq[Player] = { val c = waveCamp; if (c == null) Nil else c.mobs.toSeq.map(_.player) }

  /** When the next wave begins, on the mobs' clock (0: none booked; the tests'). */
  private[server] def nextWaveDue: Long = nextWaveAt

  /** A look at the hall, on the mobs' clock: the party fallen, a wave cleared, the next begun. */
  private[game] def waveLook(now: Long): Unit = {
    val w = world
    val spec = if (w == null) null else w.waves
    if (spec == null || spec.mobs.isEmpty) return
    // Who is in the hall: its players (not the mobs, nor anyone walking with a player, who falls with them)
    var here = 0
    var alive = 0
    val it = registry.getPlayerValues.iterator()
    while (it.hasNext) {
      val p = it.next()
      if (!Mob.is(p.getId)) { here += 1; if (!p.isDead) alive += 1 }
    }
    if (here == 0) {
      // Nobody left: all of it forgotten, for whoever comes in next
      if (wave != 0 || waveCamp != null || nextWaveAt != 0L) {
        endRun()
        wave = 0
        nextWaveAt = 0L
        waveTold = null
        journal.note("the hall is empty: its waves are over")
      }
      return
    }
    if (alive == 0 && wave > 0) {
      // The party has fallen: the hall cleared, and the waves again from the first
      endRun()
      journal.note(s"the party fell to wave $wave: the waves begin again from the first")
      wave = 0
      nextWaveAt = now + Adventure.AgainMs
      tell(WaveWord.FALLEN, 1, 0, nextWaveAt, now)
      return
    }
    val c = waveCamp
    if (c != null) {
      var left = 0
      var k = 0
      while (k < c.mobs.length) { if (!c.mobs(k).player.isDead) left += 1; k += 1 }
      if (left == 0) {
        dismissWave()
        waveCamp = null
        leftTold = -1
        nextWaveAt = now + Adventure.BreatherMs
        journal.note(s"wave $wave cleared")
        tell(WaveWord.CLEARED, wave, 0, nextWaveAt, now)
      } else if (left != leftTold) {
        leftTold = left
        tell(WaveWord.UNDER_WAY, wave, left, 0L, now)
      }
    } else if (nextWaveAt == 0L) {
      nextWaveAt = now + Adventure.FirstWaveMs
      tell(WaveWord.COMING, wave + 1, 0, nextWaveAt, now)
    } else if (now >= nextWaveAt && alive > 0) startWave(spec, now)
  }

  /** The next wave into the hall, at its far end. */
  private def startWave(spec: WaveSpawn, now: Long): Unit = {
    val n = wave + 1
    val kind = CharacterDef.mobNamed(Adventure.kindOf(spec, n))
    if (kind == null) {
      // A map naming a mob there is none of: that wave passes, said once
      journal.note(s"wave $n names no mob there is ('${Adventure.kindOf(spec, n)}')")
      wave = n
      nextWaveAt = now + Adventure.BreatherMs
      return
    }
    val homes = homesFor(spec, Adventure.sizeOf(n, kind.maxHealth), n)
    if (homes.isEmpty) { nextWaveAt = now + Adventure.BreatherMs; return }
    val camp = Camp(spec.x + spec.width / 2, spec.y + spec.height / 2,
      Math.max(spec.width, spec.height), kind.id.name, homes.length)
    wave = n
    waveCamp = standWave(kind, camp, homes)
    nextWaveAt = 0L
    leftTold = homes.length
    journal.note(s"wave $n: ${homes.length} ${kind.displayName}")
    tell(WaveWord.UNDER_WAY, n, homes.length, 0L, now)
  }

  /** Where `count` of a wave stand as it begins: cells of the hall's far end with open floor all round, on no pad,
    * spread over it (every other cell each way, then the rest), in an order of the wave's own. */
  private def homesFor(spec: WaveSpawn, count: Int, n: Int): Array[Position] = {
    val spread = Array.newBuilder[Position]
    val rest = Array.newBuilder[Position]
    var y = spec.y
    while (y < spec.y + spec.height) {
      var x = spec.x
      while (x < spec.x + spec.width) {
        if (openAllRound(x, y)) (if ((x - spec.x) % 2 == 0 && (y - spec.y) % 2 == 0) spread else rest) += new Position(x, y)
        x += 1
      }
      y += 1
    }
    val rnd = new java.util.Random(0x5EEDL * n + spec.x * 31L + spec.y)
    def shuffled(a: Array[Position]): Array[Position] = {
      var i = a.length - 1
      while (i > 0) { val j = rnd.nextInt(i + 1); val t = a(i); a(i) = a(j); a(j) = t; i -= 1 }
      a
    }
    (shuffled(spread.result()) ++ shuffled(rest.result())).take(count)
  }

  private def openAllRound(x: Int, y: Int): Boolean = {
    if (!world.isWalkable(x, y) || world.gateAt(x, y) != null) return false
    var oy = -1
    while (oy <= 1) {
      var ox = -1
      while (ox <= 1) { if (!world.isWalkable(x + ox, y + oy)) return false; ox += 1 }
      oy += 1
    }
    true
  }

  /** The wave in the hall gone, its mobs left standing fallen. */
  private def endRun(): Unit = {
    dismissWave()
    waveCamp = null
    leftTold = -1
  }

  /** Everyone in the hall told how the waves stand (and it kept, for whoever arrives). */
  private def tell(word: Byte, n: Int, left: Int, nextAt: Long, now: Long): Unit = {
    waveTold = (word, n, left, nextAt)
    val it = registry.getPlayerValues.iterator()
    while (it.hasNext) {
      val p = it.next()
      if (!Mob.is(p.getId)) sendWave(p, word, n, left, nextAt, now)
    }
  }

  private def sendWave(p: Player, word: Byte, n: Int, left: Int, nextAt: Long, now: Long): Unit = {
    val seconds = if (nextAt <= 0L) 0 else Math.max(0L, (nextAt - now + 999L) / 1000L).toInt
    val packet = new GameEventPacket(outbox.nextSeq(), p.getId, GameEvent.WAVE, gameId, seconds,
      Math.min(n, Short.MaxValue).toShort, Math.min(left, Short.MaxValue).toShort, null, word, 0.toShort, 0.toShort)
    try outbox.sendRaw(packet.serialize(), true, p) catch { case _: Exception => }
  }

  /** An arrival in an adventure's hall told how its waves stand, as everyone in it was last told (nothing yet: the
    * mobs' clock tells them at its next look). */
  private[game] def waveArrives(p: Player): Unit = {
    val t = waveTold
    if (t != null && world != null && world.isAdventure) sendWave(p, t._1, t._2, t._3, t._4, com.gridgame.common.GameClock.now())
  }

  private[game] def forgetWaves(): Unit = {
    wave = 0
    waveCamp = null
    nextWaveAt = 0L
    leftTold = -1
    waveTold = null
  }
}
