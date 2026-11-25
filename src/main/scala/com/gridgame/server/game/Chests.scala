package com.gridgame.server.game

import com.gridgame.common.GameClock
import com.gridgame.common.model.{Chest, ChestSpot, Mob, Player}
import com.gridgame.common.observability.{Attrs, Metrics}
import com.gridgame.common.protocol.{ChestRefusal, GoldAction, GoldPacket, GoldSource}

/** The zone's chest as it stands: its number in this world, where it is, what is in it, and the
  * camp of mobs guarding it (null: none). */
private[server] final class ChestState(val id: Int, val spot: ChestSpot, val gold: Int, val guard: MobCamp) {
  /** How many of its guards are alive. */
  def guardsAlive: Int = {
    if (guard == null) return 0
    var n = 0
    var i = 0
    while (i < guard.mobs.length) { if (!guard.mobs(i).player.isDead) n += 1; i += 1 }
    n
  }

  /** Is `mob` one of its guards? */
  def guardedBy(mob: Player): Boolean = {
    if (guard == null) return false
    var i = 0
    while (i < guard.mobs.length) { if (guard.mobs(i).player eq mob) return true; i += 1 }
    false
  }
}

/**
 * The chest of a world that doesn't end (the MMO's zones: design/mmo.md, *The chest*): one chest of
 * gold a zone at a time, somewhere out in its wilds, for whoever finds it and opens it.
 *
 *  - **It stands at one of the spots the zone's map has for it** (`WorldData.chestSpots`: far from
 *    every road, trail and camp), picked at random as the world begins, with a hoard drawn between
 *    `Chest.GoldLeast` and `Chest.GoldMost`.
 *  - **It is guarded**: a pack of the zone's mob lives round it (`Mobs.standGuard`: a camp like any
 *    other, one more to it than the zone's camps have), and it opens only while every one of them is
 *    dead. They come back in their time as any mob does, so they are all killed and it is opened
 *    before the first is back.
 *  - **Opened by whoever asks, standing by it** (GOLD OPEN, from `ChestRequests`): within
 *    `Chest.OpenCells` and the server's slack, alive, its guards dead. All of its gold is theirs
 *    (`Gold.earn`), and it is gone: everyone in sight is told who opened it and what it held.
 *  - **The next stands somewhere else `Chest.AwayMs` later**: at another spot, one nobody is within
 *    `Mob.WakeCells` of (so it is never seen to appear), its guards with it; a zone with someone near
 *    every other spot waits until there is one.
 *  - **Told to whoever is in sight of it** as anything lying on the ground is (`Nearby`), with how
 *    many of its guards are alive, and again as that changes. Nobody further off is told there is one.
 *
 * Where it stands and whether it is there change under `chestLock`: a request (a connection's
 * thread) and the look that puts the next one down and brings a guard back (the mobs' clock, which
 * calls `chestLook` and `guardComesBack`). So a chest is opened once, and no guard comes back in
 * the moment it is opened.
 */
trait Chests { this: GameInstance =>
  private val chestLock = new Object
  @volatile private var standing: ChestState = _
  // Under chestLock: when the next is due, where the last stood, how many this world has had
  private var nextChestAt = 0L
  private var lastSpot: ChestSpot = _
  private var chestsMade = 0
  // The mobs' clock's own: when it last looked
  private var chestLookedAt = 0L

  /** What a chest's spot and its hoard are drawn from: a test's own, for a world played the same twice. */
  private[server] var chestRandom = new java.util.Random()
  /** How long the zone is without a chest after one is opened (a test may have it shorter). */
  private[server] var chestAwayMs: Long = Chest.AwayMs

  /** Does this world's map have anywhere for a chest to stand? */
  def hasChestSpots: Boolean = world != null && world.chestSpots.nonEmpty

  /** The chest as it stands, or null while the zone has none. */
  private[server] def chest: ChestState = standing

  /** As the world begins: its first chest, at any of its spots. */
  private[game] def placeFirstChest(): Unit = {
    if (!persistent || !hasChestSpots) return
    chestLock.synchronized {
      val spots = world.chestSpots
      placeChest(spots(chestRandom.nextInt(spots.size)))
    }
  }

  /**
   * The mobs' clock's look at the chest, once every `Chests.LookMs`: with none standing and the wait
   * since the last over, the next is put down, if there is a spot for it.
   */
  private[game] def chestLook(now: Long): Unit = {
    if (!persistent || !hasChestSpots) return
    if (now - chestLookedAt < Chests.LookMs && now >= chestLookedAt) return
    chestLookedAt = now
    chestLock.synchronized {
      if (standing == null) {
        // The last chest's guards are done with: nothing more is thought of them (Mobs)
        dismissGuards()
        if (now >= nextChestAt) {
          val spot = quietSpot()
          if (spot != null) placeChest(spot)
        }
      }
    }
  }

  /** A spot for the next chest: not where the last stood (if there is another), and with nobody
    * within `Mob.WakeCells` of it, so neither it nor its guards are seen to appear. One of those at
    * random, or null if there is none just now. */
  private def quietSpot(): ChestSpot = {
    val spots = world.chestSpots
    val open = new java.util.ArrayList[ChestSpot](spots.size)
    val reach = Mob.WakeCells.toDouble
    spots.foreach { s =>
      if (spots.size == 1 || s != lastSpot) {
        var quiet = true
        val it = registry.getPlayerValues.iterator()
        while (quiet && it.hasNext) {
          val p = it.next()
          if (!Mob.is(p.getId)) {
            val at = p.getPosition
            if (s.cellsFrom(at.getX, at.getY) <= reach) quiet = false
          }
        }
        if (quiet) open.add(s)
      }
    }
    if (open.isEmpty) null else open.get(chestRandom.nextInt(open.size()))
  }

  // Under chestLock: a chest at `spot`, its guards round it, and whoever is in sight told
  private def placeChest(spot: ChestSpot): Unit = {
    chestsMade += 1
    val gold = Chest.GoldLeast + chestRandom.nextInt(Chest.GoldMost - Chest.GoldLeast + 1)
    val guard = standGuard(spot)
    val c = new ChestState(chestsMade, spot, gold, guard)
    lastSpot = spot
    standing = c
    journal.note(s"a chest of $gold gold stands at (${spot.x},${spot.y})" +
      (if (guard != null) s", ${guard.mobs.length} ${guard.kind.displayName} guarding it" else ", unguarded"))
    broadcastToInstance(chestPacket(c))
  }

  private def chestPacket(c: ChestState): GoldPacket =
    GoldPacket.chest(outbox.nextSeq(), c.id, c.spot.x, c.spot.y, c.guardsAlive)

  /** The chest as whoever comes into sight of it is told it, or null while there is none (Nearby). */
  private[game] def chestOnTheGround: GoldPacket = {
    val c = standing
    if (c == null) null else chestPacket(c)
  }

  /** The chest, to a player of a world where everyone is told everything (a rejoin). */
  private[game] def sendChestTo(player: Player): Unit = {
    val packet = chestOnTheGround
    if (packet != null) try outbox.sendRaw(packet.serialize(), true, player) catch { case _: Exception => }
  }

  /** A mob has died, or come back: if it guards the chest, whoever is in sight of the chest is told
    * how many still do. */
  private[game] def chestGuardChanged(mob: Player): Unit = {
    val c = standing
    if (c != null && mob != null && c.guardedBy(mob)) broadcastToInstance(chestPacket(c))
  }

  /**
   * A guard's time dead is up (the mobs' clock): it comes back, unless its chest was opened
   * meanwhile. Under the chest's lock, so it is back before a request is judged or not at all.
   */
  private[game] def guardComesBack(camp: MobCamp, mob: Player): Boolean = {
    val back = chestLock.synchronized {
      if (camp.dismissed) false else { respawn(mob.getId); true }
    }
    if (back) chestGuardChanged(mob)
    back
  }

  /**
   * What `player`'s client asks about the chest (GOLD OPEN), judged against the server's own view:
   * the chest there is, the player alive and standing by it, and every one of its guards dead.
   * Opened, its gold is theirs and everyone in sight is told; refused, they are told why.
   */
  private[game] def chestRequest(player: Player, packet: GoldPacket): Unit = {
    // A chest is the world's: a match has none, and says nothing of one
    if (!persistent) return
    val id = player.getId
    def refuse(why: Byte): Unit = {
      Metrics.validationFailed.add(1L, Attrs.VfChest)
      journal.refused(player, s"chest refused (${ChestRefusal.nameOf(why)}): opening chest ${packet.getChest}")
      try outbox.sendRaw(GoldPacket.refused(outbox.nextSeq(), id, packet.getChest, why).serialize(), true, player)
      catch { case _: Exception => }
    }
    if (!GoldAction.isRequest(packet.getAction)) return refuse(ChestRefusal.GONE)
    chestLock.synchronized {
      val c = standing
      val at = player.getPosition
      if (c == null || c.id != packet.getChest) refuse(ChestRefusal.GONE)
      else if (player.isDead) refuse(ChestRefusal.DEAD)
      else if (!Chest.inReach(c.spot.x, c.spot.y, at.getX, at.getY, Chest.OpenSlackCells)) refuse(ChestRefusal.TOO_FAR)
      else if (c.guardsAlive > 0) refuse(ChestRefusal.GUARDED)
      else {
        standing = null
        nextChestAt = GameClock.now() + chestAwayMs
        if (c.guard != null) c.guard.dismissed = true
        journal.note(player, s"opened the chest at (${c.spot.x},${c.spot.y}): ${c.gold} gold")
        broadcastToInstance(GoldPacket.opened(outbox.nextSeq(), id, c.id, c.spot.x, c.spot.y, c.gold))
        earn(player, c.gold, GoldSource.CHEST, c.spot.x, c.spot.y)
      }
    }
  }

  /** No chest, as the world stops. */
  private[game] def forgetChest(): Unit = chestLock.synchronized {
    standing = null
    lastSpot = null
    nextChestAt = 0L
  }
}

object Chests {
  /** How often the mobs' clock looks whether the next chest is due. */
  private[server] val LookMs: Long = 1000L
}
