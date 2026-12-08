package com.gridgame.server.game

import com.gridgame.common.Constants
import com.gridgame.common.GameClock
import com.gridgame.common.model._
import com.gridgame.common.protocol._

import java.util.UUID

/**
 * What the items that do more than their user's own state do, for a player's use (ItemRequests) and a
 * bot's (server/bots BotItems) alike (design/combat.md, *Item Types*):
 *
 *  - **A blood drop's life steal**: for `Constants.LIFESTEAL_DURATION_MS` every point of damage its user
 *    deals heals them as much (`drinkBlood`, which every blow that lands is told of through the registry's
 *    witness, and a burn's or a poison's bite through Vitals), and everyone is told as it wears off
 *    (`lifeStealWearsOff`, on the player tick), so no client draws it a moment longer than it lasts.
 *  - **A cross's heal**: its user and everyone on their side within `Constants.CROSS_HEAL_RADIUS` of them
 *    (`healsAlongside`: their team in a match of teams, and in the MMO's world the traveller and the
 *    hirelings walking with them), each healed `Constants.CROSS_HEAL_SHARE` of their own health; told to
 *    whoever is in sight as a USE where it was used, for every client to draw it there.
 *  - **An arrow**: a projectile of its own (`ProjectileType.ITEM_ARROW`) loosed from where the server has
 *    its user along the heading they aimed, refused as a shot would be (held, phased, in the opening's
 *    ceasefire, no heading, as many in flight as anyone may have).
 */
trait ItemEffects { this: GameInstance =>

  /**
   * A blow of `byId`'s has dealt `damage` to `victim`: if a blood drop runs in them, every point of it
   * heals them, up to their health. Any thread (whatever the blow landed on); the dead heal nothing.
   */
  private[game] def drinkBlood(byId: UUID, victim: Player, damage: Int): Unit = {
    if (damage <= 0 || byId == null) return
    val by = registry.get(byId)
    if (by == null || (by eq victim) || !by.hasLifeSteal) return
    val healed = by.synchronized {
      val h = by.getHealth
      if (h <= 0) false
      else {
        by.setHealth(Math.min(by.getMaxHealth, h + damage))
        by.getHealth != h
      }
    }
    if (healed) broadcastBuffered(stateUpdate(by))
  }

  /** A blood drop of `p`'s that has run out by `now` is taken off them and everyone told, so that every
    * client takes its look off them then: nothing else is said of a player whose effects end. */
  private[game] def lifeStealWearsOff(p: Player, now: Long): Unit = {
    val until = p.getLifeStealUntil
    if (until != 0L && now >= until) {
      p.setLifeStealUntil(0L)
      broadcastToInstance(stateUpdate(p))
    }
  }

  /** `user` drinks a blood drop: its life steal, from now, told to everyone. */
  private[server] def startLifeSteal(user: Player): Unit = {
    user.setLifeStealUntil(GameClock.now() + Constants.LIFESTEAL_DURATION_MS)
    broadcastToInstance(stateUpdate(user))
  }

  /**
   * Is `other` on the side of `userId`, for a heal of theirs: themselves; in a match of teams, their team;
   * and in the MMO's world the traveller walking with them and their hirelings. Never anyone else's
   * companion, a mob or one of a town's people.
   */
  private[game] def healsAlongside(userId: UUID, other: Player): Boolean = {
    val id = other.getId
    if (id.equals(userId)) return true
    // A party of the MMO's world is a side (Fellows): its fellows, and their hirelings and travellers
    if (areFellows(userId, id)) return true
    if (Hireling.is(id)) return userId.equals(hireOwnerOf(id))
    if (Escort.is(id)) return userId.equals(escortOwnerOf(id))
    if (Mob.is(id) || gameMode == 0) return false
    val t1 = teamAssignments.get(userId)
    val t2 = teamAssignments.get(id)
    t1 != null && t2 != null && t1.byteValue() != 0 && t1.byteValue() == t2.byteValue()
  }

  /**
   * `user` holds up a cross where the server has them: they and everyone on their side within
   * `Constants.CROSS_HEAL_RADIUS` cells are each healed `Constants.CROSS_HEAL_SHARE` of their own health
   * (the dead nothing), each told to everyone, and its use told to whoever is in sight of it. How many it
   * reached, the user among them. Walks the registry, as a trap's blast does: any thread.
   */
  private[server] def crossHeal(user: Player): Int = {
    val pos = user.getPosition
    val ux = pos.getX
    val uy = pos.getY
    val reach = Constants.CROSS_HEAL_RADIUS * Constants.CROSS_HEAL_RADIUS
    var reached = 0
    registry.forEachPlayer { p =>
      if (!p.isDead && healsAlongside(user.getId, p)) {
        val at = p.getPosition
        val dx = (at.getX - ux).toFloat
        val dy = (at.getY - uy).toFloat
        if (dx * dx + dy * dy <= reach) {
          reached += 1
          val healed = p.synchronized {
            val h = p.getHealth
            if (h <= 0) false
            else {
              val amount = Math.max(1, Math.round(p.getMaxHealth * Constants.CROSS_HEAL_SHARE))
              p.setHealth(Math.min(p.getMaxHealth, h + amount))
              p.getHealth != h
            }
          }
          if (healed) broadcastToInstance(stateUpdate(p))
        }
      }
    }
    // Seen where it was held up, by whoever is in sight of it (the client draws its light there)
    broadcastToInstance(new ItemPacket(outbox.nextSeq(), user.getId, ux, uy, ItemType.Cross.id, 0, ItemAction.USE))
    reached
  }

  /** The least length a heading is a direction at all: a client sends a unit one. */
  private val MinArrowHeading = 0.5f

  /**
   * `user` looses an arrow along (dx, dy), from where the server has them: the projectile, told to everyone
   * as any shot is, or null if it was refused (no heading, dead, held, phased, the opening's ceasefire, as
   * many of theirs in flight as anyone may have), which the caller gives the arrow back for.
   */
  private[server] def looseArrow(user: Player, dx: Float, dy: Float): Projectile = {
    if (!java.lang.Float.isFinite(dx) || !java.lang.Float.isFinite(dy)) return null
    val len = Math.sqrt(dx * dx + dy * dy).toFloat
    if (len < MinArrowHeading) return null
    if (user.isDead || user.isFrozen || user.isPhased || attacksLocked) return null
    val pos = user.getPosition
    val arrow = projectileManager.spawnProjectile(user.getId, pos.getX, pos.getY, dx / len, dy / len, user.getColorRGB,
      0, ProjectileType.ITEM_ARROW)
    if (arrow != null) broadcastProjectileSpawn(arrow)
    arrow
  }
}
