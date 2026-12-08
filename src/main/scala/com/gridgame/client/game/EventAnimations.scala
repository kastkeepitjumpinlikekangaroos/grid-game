package com.gridgame.client.game

import java.util.UUID
import java.util.concurrent.ConcurrentHashMap

/**
 * What the renderer shows of an event for a moment after it: a player being hit (the colour and
 * heading of what struck them, and every hit in order for the blood it draws: [[hitLog]]), an attack
 * someone made (when, and which way it was aimed: the pose and the facing they are drawn in while
 * it lasts, [[attackSeen]]), a death, a teleport, and every blast — each recorded here as it is
 * heard, read by the renderer every frame without allocating, and let expire.
 */
/** An attack a player was seen to make (EventAnimations.recordAttack): when, on the wall clock, and
  * which way in the world it was aimed. Written by whoever heard of it, read by the renderer. */
final class AttackSeen {
  @volatile var at = 0L
  @volatile var dx = 0f
  @volatile var dy = 0f

  /** Whether it was aimed anywhere (a slam and a burst all round are not). */
  def aimed: Boolean = dx != 0f || dy != 0f
}

trait EventAnimations { this: GameClient =>
  /** Every hit heard, in order, for the renderer to bleed (render/world/Blood). */
  val hitLog = new HitLog

  // Hit animation tracking (entries expire after HIT_EXPIRE_MS)
  // Stored as parallel maps so renderer can read each component without allocation per frame.
  private val playerHitTimes: ConcurrentHashMap[UUID, Long] = new ConcurrentHashMap()

  // Projectile colorRGB and screen-space direction at hit moment — used for themed/directional hit FX.
  private val playerHitColors: ConcurrentHashMap[UUID, Integer] = new ConcurrentHashMap()
  private val playerHitDx: ConcurrentHashMap[UUID, java.lang.Float] = new ConcurrentHashMap()
  private val playerHitDy: ConcurrentHashMap[UUID, java.lang.Float] = new ConcurrentHashMap()
  private val playerHitProjType: ConcurrentHashMap[UUID, java.lang.Byte] = new ConcurrentHashMap()
  private val HIT_EXPIRE_MS = 600L
  private var lastHitCleanupTime: Long = 0L

  // The last attack each player was seen to make: one record a player, made the first time they
  // attack and written in place after that
  private val attacksSeen: ConcurrentHashMap[UUID, AttackSeen] = new ConcurrentHashMap()

  /**
   * `playerId` attacked at `now`, aimed along (dx, dy) of the world (nought and nought for what is
   * aimed nowhere: a slam, a burst all round): ours as we fire, anyone else's as the server says
   * their projectile was thrown. What the renderer strikes their pose by, and turns them to face
   * (render/CLAUDE.md, *A player is never still*).
   */
  private[client] def recordAttack(playerId: UUID, dx: Float, dy: Float, now: Long): Unit = {
    var seen = attacksSeen.get(playerId)
    if (seen == null) {
      seen = new AttackSeen
      attacksSeen.put(playerId, seen)
    }
    seen.dx = dx
    seen.dy = dy
    seen.at = now
  }

  /** The last attack `playerId` was seen to make, or null if none was. */
  def attackSeen(playerId: UUID): AttackSeen = attacksSeen.get(playerId)

  // Death animation tracking: (timestamp, worldX, worldY, colorRGB)
  private[game] val deathAnimations: ConcurrentHashMap[UUID, Array[Long]] = new ConcurrentHashMap()

  // Teleport animation tracking: (timestamp, oldX, oldY, newX, newY, colorRGB)
  private[game] val teleportAnimations: ConcurrentHashMap[UUID, Array[Long]] = new ConcurrentHashMap()

  // A cross held up (ItemType.Cross), by whom: (timestamp, worldX, worldY), where its heal is drawn
  private[game] val healBursts: ConcurrentHashMap[UUID, Array[Long]] = new ConcurrentHashMap()

  /** `playerId` held up a cross at (x, y) at `now` (the server's USE of one): its light, drawn round that
    * spot for a moment (render DeathAndTeleportPainter.drawHealBursts). One a player at a time, the newest. */
  private[client] def recordHealBurst(playerId: UUID, x: Int, y: Int, now: Long): Unit =
    healBursts.put(playerId, Array(now, x.toLong, y.toLong))

  // Blasts going off: every explosion and splash, drawn as whoever threw it (GLBlastRenderers).
  // blastKey -> the fields at GameClient.BLAST_*. One map for both: a slam used to put an
  // explosion in one and a splash in another, and was drawn as both at once.
  private val blasts: ConcurrentHashMap[Long, Array[Long]] = new ConcurrentHashMap()

  /** `targetId` was struck at `now` by a projectile of this colour, heading and type, at (x, y): what
    * the hit effect drawn on them is made of, and the blood it draws. */
  private[client] def recordHit(targetId: UUID, colorRGB: Int, x: Float, y: Float, dx: Float, dy: Float, pType: Byte,
                                now: Long): Unit = {
    playerHitTimes.put(targetId, now)
    playerHitColors.put(targetId, Integer.valueOf(colorRGB))
    playerHitDx.put(targetId, java.lang.Float.valueOf(dx))
    playerHitDy.put(targetId, java.lang.Float.valueOf(dy))
    playerHitProjType.put(targetId, java.lang.Byte.valueOf(pType))
    hitLog.add(targetId, x, y, dx, dy, pType, now)
  }

  def getPlayerHitTime(playerId: UUID): Long =
    playerHitTimes.getOrDefault(playerId, 0L)

  /** Color of the projectile that last hit this player (0 if none). */
  def getPlayerHitColorRGB(playerId: UUID): Int = {
    val v = playerHitColors.get(playerId)
    if (v == null) 0 else v.intValue()
  }

  /** Direction (world space) the projectile that last hit this player was traveling. */
  def getPlayerHitDx(playerId: UUID): Float = {
    val v = playerHitDx.get(playerId)
    if (v == null) 0f else v.floatValue()
  }

  def getPlayerHitDy(playerId: UUID): Float = {
    val v = playerHitDy.get(playerId)
    if (v == null) 0f else v.floatValue()
  }

  def getPlayerHitProjectileType(playerId: UUID): Byte = {
    val v = playerHitProjType.get(playerId)
    if (v == null) 0.toByte else v.byteValue()
  }

  /** Periodic cleanup of expired hit entries to prevent unbounded growth. Call from packet processing, not render. */
  private[game] def cleanupHitTimes(): Unit = {
    val now = System.currentTimeMillis()
    if (now - lastHitCleanupTime > 2000) {
      lastHitCleanupTime = now
      val iter = playerHitTimes.entrySet().iterator()
      while (iter.hasNext) {
        val entry = iter.next()
        if (now - entry.getValue > HIT_EXPIRE_MS) {
          val k = entry.getKey
          iter.remove()
          playerHitColors.remove(k)
          playerHitDx.remove(k)
          playerHitDy.remove(k)
          playerHitProjType.remove(k)
        }
      }
    }
  }

  /** They left the match: no hit on them left to draw. */
  private[game] def forgetHitOn(playerId: UUID): Unit = {
    attacksSeen.remove(playerId)
    playerHitTimes.remove(playerId)
    playerHitColors.remove(playerId)
    playerHitDx.remove(playerId)
    playerHitDy.remove(playerId)
    playerHitProjType.remove(playerId)
  }

  /** No match: nothing of its events left to draw. */
  private[game] def forgetAnimations(): Unit = {
    deathAnimations.clear()
    teleportAnimations.clear()
    healBursts.clear()
    blasts.clear()
    attacksSeen.clear()
    playerHitTimes.clear()
    playerHitColors.clear()
    playerHitDx.clear()
    playerHitDy.clear()
    playerHitProjType.clear()
  }

  def getDeathAnimations: ConcurrentHashMap[UUID, Array[Long]] = deathAnimations

  def getTeleportAnimations: ConcurrentHashMap[UUID, Array[Long]] = teleportAnimations

  /** Crosses held up lately: who -> (timestamp, worldX, worldY). */
  def getHealBursts: ConcurrentHashMap[UUID, Array[Long]] = healBursts

  /** Blasts going off, for the renderer: blastKey -> the fields at GameClient.BLAST_*. */
  def getBlasts: ConcurrentHashMap[Long, Array[Long]] = blasts

  /** A blast going off at (x, y): an explosion or a splash of `radius` cells, set off by a
    * projectile of `pType` (or a trap of that type) thrown by a `charId`. The first under a key
    * is the one drawn. */
  private[client] def blast(key: Long, x: Float, y: Float, colorRGB: Int, radius: Float, pType: Byte, charId: Byte,
                            trap: Boolean): Unit =
    blasts.putIfAbsent(key, Array(System.currentTimeMillis(), (x * 1000).toLong, (y * 1000).toLong,
      colorRGB.toLong, (radius * 1000).toLong, pType.toLong, charId.toLong, if (trap) 1L else 0L,
      ((key ^ (key >>> 29)) * 0x9E3779B97F4A7C15L) >>> 40, 0L))
}
