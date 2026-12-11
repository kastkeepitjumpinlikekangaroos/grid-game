package com.gridgame.server.game

import com.gridgame.common.GameClock
import com.gridgame.common.model.{CharacterDef, Chest, ChestSpot, Mob, Player, WorldData}
import com.gridgame.common.observability.{Attrs, Metrics}
import com.gridgame.common.protocol.{ChestRefusal, GoldAction, GoldPacket, GoldSource}

/** A chest of the zone's as it stands: its number in this world, where it is, what is in it, and the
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

/** A land of a zone as its chests go: the spots of the map that lie in it, the chest standing in it now
  * (or null), and, all under the chests' lock, when its next is due, where its last stood and the camp
  * that guarded that one. */
private[server] final class ChestLand(val name: String, val spots: Array[ChestSpot]) {
  @volatile var standing: ChestState = _
  var nextAt = 0L
  var lastSpot: ChestSpot = _
  var lastGuard: MobCamp = _
}

/**
 * The chests of a world that doesn't end (the MMO's zones: design/mmo.md, *The chest*): a chest of gold in
 * each of a zone's lands at a time, somewhere out in its wilds, for whoever finds it and opens it; **in a
 * zone with the ground for it** (`Chest.GroundAChest` of walkable ground a land: a zone four times as wide as
 * the zones of 720), and in any other one chest in the zone, as every zone had before 2026-12-11.
 *
 *  - **Each stands at one of the spots the zone's map has for it in its land** (`WorldData.chestSpots`: far
 *    from every road, trail and camp; a spot's land is the land of the map's camp nearest it,
 *    `Chest.landOf`, as its guards' kind is that camp's), picked at random as the world begins, with a
 *    hoard drawn between `Chest.GoldLeast` and `Chest.GoldMost`. A map whose camps say no land, or with no
 *    camps, or without the ground for a chest a land, is one land: one chest in it at a time, at any of
 *    its spots. A zone four times as wide with one chest in it was a chest nobody found.
 *  - **It is guarded**: a pack of its land's mob lives round it (`Mobs.standGuard`: a camp like any
 *    other, one more to it than the land's camps have), and it opens only while every one of them is
 *    dead. They come back in their time as any mob does, so they are all killed and it is opened
 *    before the first is back.
 *  - **Opened by whoever asks, standing by it** (GOLD OPEN, from `ChestRequests`): within
 *    `Chest.OpenCells` and the server's slack, alive, its guards dead. All of its gold is theirs
 *    (`Gold.earn`), and it is gone: everyone in sight is told who opened it and what it held.
 *  - **Its land's next stands somewhere else `Chest.AwayMs` later**: at another of the land's spots (the
 *    same, in a land with one), one nobody is within `Mob.WakeCells` of (so it is never seen to appear),
 *    its guards with it; a land with someone near every other spot waits until there is one. Each land
 *    keeps its own time.
 *  - **Told to whoever is in sight of it** as anything lying on the ground is (`Nearby`), with how
 *    many of its guards are alive, and again as that changes. Nobody further off is told there is one.
 *
 * Where each stands and whether it is there change under `chestLock`: a request (a connection's
 * thread) and the look that puts the next one down and brings a guard back (the mobs' clock, which
 * calls `chestLook` and `guardComesBack`). So a chest is opened once, and no guard comes back in
 * the moment it is opened.
 */
trait Chests { this: GameInstance =>
  private val chestLock = new Object
  // The zone's lands that have spots, in the order the map first names a spot of each: made as the world
  // begins, each one's `standing` anyone's to read
  @volatile private var lands: Array[ChestLand] = Chests.NoLands
  // Under chestLock: how many chests this world has had (the next one's number)
  private var chestsMade = 0
  // The mobs' clock's own: when it last looked
  private var chestLookedAt = 0L

  /** What a chest's spot and its hoard are drawn from: a test's own, for a world played the same twice. */
  private[server] var chestRandom = new java.util.Random()
  /** How long a land is without a chest after its one is opened (a test may have it shorter). */
  private[server] var chestAwayMs: Long = Chest.AwayMs

  /** Does this world's map have anywhere for a chest to stand? */
  def hasChestSpots: Boolean = world != null && world.chestSpots.nonEmpty

  /** A chest as it stands, or null while the zone has none: its first land's that has one (a map of one
    * land, a test's, has the one). */
  private[server] def chest: ChestState = {
    val ls = lands
    var i = 0
    while (i < ls.length) { val c = ls(i).standing; if (c != null) return c; i += 1 }
    null
  }

  /** Every chest standing in the zone, a land's each. */
  private[server] def chests: Seq[ChestState] = lands.toSeq.map(_.standing).filter(_ != null)

  /** The zone's lands as its chests go (the tests'). */
  private[server] def chestLands: Seq[ChestLand] = lands.toSeq

  /** As the world begins: a chest in each of its lands that has spots, at any of them. */
  private[game] def placeFirstChest(): Unit = {
    if (!persistent || !hasChestSpots) return
    chestLock.synchronized {
      lands = landsOf(world)
      lands.foreach(land => placeChest(land, land.spots(chestRandom.nextInt(land.spots.length))))
    }
  }

  /** The map's spots by the land each lies in (`Chest.landOf`, asked of the camps that name a mob there is,
    * as the guards' kind is: Mobs.standGuard), the lands in the order the map first names a spot of each. */
  private def landsOf(w: WorldData): Array[ChestLand] = {
    val camps = w.camps.filter(c => CharacterDef.mobNamed(c.mob) != null)
    val byLand = new java.util.LinkedHashMap[String, scala.collection.mutable.ArrayBuffer[ChestSpot]]()
    w.chestSpots.foreach { s =>
      byLand.computeIfAbsent(Chest.landOf(camps, s.x, s.y), _ => scala.collection.mutable.ArrayBuffer.empty[ChestSpot]) += s
    }
    // A chest in each land only where the zone has the ground for it (Chest.GroundAChest of it a land): a
    // zone with less is one land as its chests go, with one chest at any of its spots, as every zone had
    if (byLand.size > 1 && w.walkableCells < byLand.size.toLong * Chest.GroundAChest)
      return Array(new ChestLand("", w.chestSpots.toArray))
    val out = Array.newBuilder[ChestLand]
    byLand.forEach((name, spots) => out += new ChestLand(name, spots.toArray))
    out.result()
  }

  /**
   * The mobs' clock's look at the chests, once every `Chests.LookMs`: in each land with none standing and
   * the wait since its last over, the next is put down, if there is a spot for it.
   */
  private[game] def chestLook(now: Long): Unit = {
    if (!persistent || !hasChestSpots) return
    if (now - chestLookedAt < Chests.LookMs && now >= chestLookedAt) return
    chestLookedAt = now
    chestLock.synchronized {
      val ls = lands
      var dismissedGone = false
      var i = 0
      while (i < ls.length) {
        val land = ls(i)
        if (land.standing == null) {
          // An opened chest's guards are done with: nothing more is thought of them (Mobs)
          if (!dismissedGone) { dismissGuards(); dismissedGone = true }
          if (now >= land.nextAt) {
            val spot = quietSpot(land)
            if (spot != null) placeChest(land, spot)
          }
        }
        i += 1
      }
    }
  }

  // quietSpot's scratch (under chestLock): the land's spots it may stand at, and whether each is quiet
  private var maybeAt = new Array[ChestSpot](16)
  private var quietAt = new Array[Boolean](16)

  /** A spot for a land's next chest: not where its last stood (if it has another), and with nobody
    * within `Mob.WakeCells` of it, so neither it nor its guards are seen to appear. One of those at
    * random, or null if there is none just now. Everyone awake against each of the land's spots, once. */
  private def quietSpot(land: ChestLand): ChestSpot = {
    val spots = land.spots
    if (maybeAt.length < spots.length) { maybeAt = new Array[ChestSpot](spots.length); quietAt = new Array[Boolean](spots.length) }
    var n = 0
    var i = 0
    while (i < spots.length) {
      if (spots.length == 1 || spots(i) != land.lastSpot) { maybeAt(n) = spots(i); quietAt(n) = true; n += 1 }
      i += 1
    }
    val reach = Mob.WakeCells.toDouble
    var quiet = n
    // (Those awake: whoever is asleep is a mob or one of a town's people, who are nobody to hide it from)
    val it = registry.getAwake.iterator()
    while (quiet > 0 && it.hasNext) {
      val p = it.next()
      if (!Mob.is(p.getId)) {
        val at = p.getPosition
        i = 0
        while (i < n) {
          if (quietAt(i) && maybeAt(i).cellsFrom(at.getX, at.getY) <= reach) { quietAt(i) = false; quiet -= 1 }
          i += 1
        }
      }
    }
    if (quiet == 0) return null
    var pick = chestRandom.nextInt(quiet)
    i = 0
    while (i < n) {
      if (quietAt(i)) { if (pick == 0) return maybeAt(i); pick -= 1 }
      i += 1
    }
    null
  }

  // Under chestLock: a chest at `spot`, in `land`, its guards round it, and whoever is in sight told
  private def placeChest(land: ChestLand, spot: ChestSpot): Unit = {
    chestsMade += 1
    val gold = Chest.GoldLeast + chestRandom.nextInt(Chest.GoldMost - Chest.GoldLeast + 1)
    val guard = standGuard(spot, land.name, land.lastGuard)
    val c = new ChestState(chestsMade, spot, gold, guard)
    land.lastSpot = spot
    land.lastGuard = guard
    land.standing = c
    journal.note(s"a chest of $gold gold stands at (${spot.x},${spot.y})" +
      (if (land.name.nonEmpty) s" in the ${land.name}" else "") +
      (if (guard != null) s", ${guard.mobs.length} ${guard.kind.displayName} guarding it" else ", unguarded"))
    broadcastToInstance(chestPacket(c))
  }

  private def chestPacket(c: ChestState): GoldPacket =
    GoldPacket.chest(outbox.nextSeq(), c.id, c.spot.x, c.spot.y, c.guardsAlive)

  /** Each chest standing, as whoever comes into sight of it is told it (Nearby). */
  private[game] def forEachChestOnTheGround(fn: GoldPacket => Unit): Unit = {
    val ls = lands
    var i = 0
    while (i < ls.length) { val c = ls(i).standing; if (c != null) fn(chestPacket(c)); i += 1 }
  }

  /** The chests, to a player of a world where everyone is told everything (a rejoin). */
  private[game] def sendChestTo(player: Player): Unit =
    forEachChestOnTheGround(packet => try outbox.sendRaw(packet.serialize(), true, player) catch { case _: Exception => })

  /** A mob has died, or come back: if it guards a chest, whoever is in sight of that chest is told
    * how many still do. */
  private[game] def chestGuardChanged(mob: Player): Unit = {
    if (mob == null) return
    val ls = lands
    var i = 0
    while (i < ls.length) {
      val c = ls(i).standing
      if (c != null && c.guardedBy(mob)) { broadcastToInstance(chestPacket(c)); return }
      i += 1
    }
  }

  /**
   * A guard's time dead is up (the mobs' clock): it comes back, unless its chest was opened
   * meanwhile. Under the chests' lock, so it is back before a request is judged or not at all.
   */
  private[game] def guardComesBack(camp: MobCamp, mob: Player): Boolean = {
    val back = chestLock.synchronized {
      if (camp.dismissed) false else { respawn(mob.getId); true }
    }
    if (back) chestGuardChanged(mob)
    back
  }

  /**
   * What `player`'s client asks about a chest (GOLD OPEN), judged against the server's own view:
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
      // The land whose chest it is, if it still stands
      val ls = lands
      var land: ChestLand = null
      var i = 0
      while (i < ls.length && land == null) {
        val s = ls(i).standing
        if (s != null && s.id == packet.getChest) land = ls(i)
        i += 1
      }
      val c = if (land == null) null else land.standing
      val at = player.getPosition
      if (c == null) refuse(ChestRefusal.GONE)
      else if (player.isDead) refuse(ChestRefusal.DEAD)
      else if (!Chest.inReach(c.spot.x, c.spot.y, at.getX, at.getY, Chest.OpenSlackCells)) refuse(ChestRefusal.TOO_FAR)
      else if (c.guardsAlive > 0) refuse(ChestRefusal.GUARDED)
      else {
        land.standing = null
        land.nextAt = GameClock.now() + chestAwayMs
        if (c.guard != null) c.guard.dismissed = true
        journal.note(player, s"opened the chest at (${c.spot.x},${c.spot.y}): ${c.gold} gold")
        broadcastToInstance(GoldPacket.opened(outbox.nextSeq(), id, c.id, c.spot.x, c.spot.y, c.gold))
        earn(player, c.gold, GoldSource.CHEST, c.spot.x, c.spot.y)
      }
    }
  }

  /** No chest, as the world stops. */
  private[game] def forgetChest(): Unit = chestLock.synchronized {
    lands = Chests.NoLands
  }
}

object Chests {
  /** How often the mobs' clock looks whether a land's next chest is due. */
  private[server] val LookMs: Long = 1000L
  private[game] val NoLands: Array[ChestLand] = Array.empty
}
