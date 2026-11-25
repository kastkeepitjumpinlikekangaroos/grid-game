package com.gridgame.client.game

import com.gridgame.client.audio.AudioManager
import com.gridgame.common.GameClock
import com.gridgame.common.model._
import com.gridgame.common.protocol._

import java.util.UUID
import java.util.concurrent.ConcurrentHashMap

/**
 * A world told by range (the MMO's: design/mmo.md, *Told only what is near*): the server tells us
 * what happens within sight of us and nothing of the rest, so what we know of the world is what is
 * in sight. The server says which sight cell it has us in (GameEvent.SIGHT; common/model `Sight`),
 * and we keep to the rule it sends by: what that cell no longer reaches we forget, there and then
 * — the players standing there, the items and traps lying there, the zone's chest, the fences put up there — since
 * nothing more will be said of any of it, its going included. Walked back to, it is sent again.
 *
 * Who is in sight is everyone in `players`, as in a match: everything that draws or counts players
 * reads that. Someone who goes out of sight is kept apart ([[outOfSight]]), so the kill feed can
 * still name them and they are themselves again when they come back. They go out of it when:
 *
 *  - our own cell moves and no longer reaches where we last heard they were;
 *  - the server says they stepped out of it (GameEvent.OUT_OF_SIGHT, in the tick's datagram);
 *  - nothing is heard of them for `Sight.SilentMs`: that word may be lost, and everyone in sight is
 *    said again every `Sight.SayAgainMs`, moving or not.
 *
 * They come back with the first newer word on them: who they are (a join, which here comes again
 * and again, and by datagram) or how they are (an update).
 */
trait InSight { this: GameClient =>
  /** The sight cell the server has us in, or `Sight.Nowhere`: a match, where everyone is told
    * everything, or a world that hasn't said yet. */
  @volatile private var sightCell: Int = Sight.Nowhere

  // Players we have met who are out of our sight now. Bounded: the ones heard of longest ago go
  private val outOfSight = new ConcurrentHashMap[UUID, Player]()
  // The tiles the server has changed in our sight, and what each was before: put back when it
  // goes out of sight, as the server will say again what stands there when it comes back
  private val changedTiles = new ConcurrentHashMap[java.lang.Long, Tile]()
  private var silentCheckedAt = 0L
  // Who each of the world's short numbers is, as every whole update about a player says: its steps
  // name them by it (PlayerStepPacket)
  private val aliases = new ConcurrentHashMap[Integer, UUID]()

  /** Are we in a world told by range, as of the server's first word on where it has us? */
  def toldByRange: Boolean = sightCell != Sight.Nowhere

  /** The sight cell the server has us in (`Sight.Nowhere` in a match). */
  def getSightCell: Int = sightCell

  /** Is (x, y) within what the server tells us of? Everywhere is, in a match. */
  def inSight(x: Int, y: Int): Boolean = {
    val cell = sightCell
    cell == Sight.Nowhere || Sight.sees(cell, Sight.cellOf(x, y))
  }

  /** Someone we have met who is out of our sight, or null. */
  private[game] def metOutOfSight(playerId: UUID): Player = outOfSight.get(playerId)

  /** The server has us in another sight cell: forget what it no longer reaches. */
  private[game] def heardSight(packet: GameEventPacket): Unit = {
    val cell = Sight.cell(packet.getSpawnX, packet.getSpawnY)
    sightCell = cell
    val it = players.values().iterator()
    while (it.hasNext) {
      val p = it.next()
      val at = p.getPosition
      if (!Sight.sees(cell, Sight.cellOf(at.getX, at.getY))) {
        it.remove()
        keepOutOfSight(p)
      }
    }
    forgetItemsOutOfSight(cell)
    forgetTrapsOutOfSight(cell)
    forgetChestOutOfSight(cell)
    restoreTilesOutOfSight(cell)
  }

  /** The server says a player has stepped out of our sight, unless we have heard newer of them. */
  private[game] def heardOutOfSight(playerId: UUID, seq: Int): Unit = {
    if (playerId.equals(localPlayerId) || !newWordOn(playerId, seq)) return
    val p = players.remove(playerId)
    if (p != null) keepOutOfSight(p)
  }

  /**
   * Who a player is (a join, as a world told by range sends it: PlayerJoinPacket.inWorld): their
   * name, character and team, and their kills and deaths so far. It comes when they come into
   * sight, and again every few seconds while they are in it, so it changes nothing else about
   * someone we already have; someone we don't, it shows, where it says they are — unless we have
   * newer word that they left, or went out of sight.
   */
  private[game] def heardWho(join: PlayerJoinPacket): Unit = {
    val id = join.getPlayerId
    val newer = newWordOn(id, join.getSequenceNumber)
    var player = players.get(id)
    if (player == null) {
      if (!newer) return
      player = outOfSight.remove(id)
      if (player == null) player = new Player(id, join.getPlayerName, join.getPosition, join.getColorRGB, join.getHealth)
      else {
        player.setPosition(join.getPosition)
        player.setHealth(join.getHealth)
      }
      players.put(id, player)
      forgetDeparted(id)
    }
    player.setName(join.getPlayerName)
    player.setColorRGB(join.getColorRGB)
    player.setCharacterId(join.getCharacterId)
    player.setTeamId(join.getTeamId)
    player.updateHeartbeat()
    AudioManager.preloadCharacter(join.getCharacterId)
    heardTally(id, join.getKills, join.getDeaths)
  }

  /** A player out of our sight we have newer word of: back in it, as that word says they are. The
    * caller applies the rest of it. Null if we never met them. */
  private[game] def backInSight(update: PlayerUpdatePacket): Player = {
    val player = outOfSight.remove(update.getPlayerId)
    if (player != null) {
      // As they are now: nothing of where and how they were when last seen is a move or a death
      player.setPosition(update.getPosition)
      player.setHealth(update.getHealth)
      player.setKnockbacks(update.getKnockbacks)
      players.put(player.getId, player)
    }
    player
  }

  /** The world calls `playerId` by `alias` in its steps (0: by none). */
  private[game] def heardAlias(alias: Int, playerId: UUID): Unit =
    if (alias > 0 && alias <= PlayerStepPacket.MaxAlias) {
      val key = Integer.valueOf(alias)
      if (!playerId.equals(aliases.get(key))) aliases.put(key, playerId)
    }

  /**
   * A step (PlayerStepPacket): someone in sight is somewhere else now, and nothing else about them
   * has changed. It moves them as an update's position does, and counts as word of them. One we
   * can't place is dropped: about a number we haven't been told the owner of, or someone not in
   * sight — the state that names them, or shows them, went missing, and comes again within moments
   * (every eighth step of a walk is a whole update, and everyone is said again every few seconds).
   */
  private[game] def heardStep(step: PlayerStepPacket): Unit = {
    val id = aliases.get(Integer.valueOf(step.getAlias))
    if (id == null || id.equals(localPlayerId)) return
    var player = players.get(id)
    if (player == null) {
      // Someone we have met, out of our sight: back in it, walking, so alive and with nothing on
      // them (only then is a step told as a step); their health as it is comes with their state
      if (!outOfSight.containsKey(id) || !newWordOn(id, step.getSequenceNumber)) return
      player = outOfSight.remove(id)
      if (player == null) return
      player.setPosition(step.getPosition)
      if (player.isDead) player.setHealth(player.getMaxHealth)
      nothingOn(player)
      players.put(id, player)
      return
    }
    if (!newWordOn(id, step.getSequenceNumber)) return
    heardAt(player, step.getPosition, wasAlive = !player.isDead, knockedBack = false, player.getColorRGB)
    player.updateHeartbeat()
  }

  /** A player has left the world (their PLAYER_LEAVE): gone from sight and from memory, unless we
    * have newer word of them (they are back already). Nothing older than this is taken after it. */
  private[game] def heardLeftTheWorld(playerId: UUID, seq: Int): Unit = {
    if (!newWordOn(playerId, seq)) return
    players.remove(playerId)
    outOfSight.remove(playerId)
    forgetHitOn(playerId)
  }

  /**
   * Whoever nothing has been heard of for `Sight.SilentMs` is out of sight: the word that they
   * stepped out of it goes by datagram, and may never have come. Looked at twice a second, as
   * packets arrive (the packet thread).
   */
  private[game] def loseSightOfTheSilent(): Unit = {
    if (sightCell == Sight.Nowhere) return
    val now = GameClock.now()
    if (now - silentCheckedAt < 500) return
    silentCheckedAt = now
    val it = players.values().iterator()
    while (it.hasNext) {
      val p = it.next()
      if (now - p.getLastUpdateTime > Sight.SilentMs) {
        it.remove()
        keepOutOfSight(p)
      }
    }
  }

  private def keepOutOfSight(p: Player): Unit = {
    outOfSight.put(p.getId, p)
    if (outOfSight.size() > InSight.MetKept) {
      // The half heard of longest ago go: we may never meet them again
      val all = new java.util.ArrayList[Player](outOfSight.values())
      all.sort((a, b) => java.lang.Long.compare(a.getLastUpdateTime, b.getLastUpdateTime))
      var i = 0
      while (i < all.size() / 2) { outOfSight.remove(all.get(i).getId); i += 1 }
    }
  }

  /** The server changed the tile at (x, y) to `tile`: remembered, in a world told by range, with
    * what stood there, to be put back when it goes out of sight. */
  private[game] def noteTileChanged(world: WorldData, x: Int, y: Int): Unit = {
    if (sightCell == Sight.Nowhere) return
    changedTiles.putIfAbsent(InSight.at(x, y), world.getTile(x, y))
  }

  private def restoreTilesOutOfSight(cell: Int): Unit = {
    if (changedTiles.isEmpty) return
    val world = currentWorld.get()
    val it = changedTiles.entrySet().iterator()
    while (it.hasNext) {
      val e = it.next()
      val x = (e.getKey.longValue >> 32).toInt
      val y = e.getKey.longValue.toInt
      if (!Sight.sees(cell, Sight.cellOf(x, y))) {
        if (world != null) world.setTile(x, y, e.getValue)
        it.remove()
      }
    }
  }

  /** No world: no cell, nobody met, and the tiles we changed put back (the world may be kept). */
  private[game] def forgetSight(): Unit = {
    sightCell = Sight.Nowhere
    outOfSight.clear()
    aliases.clear()
    val world = currentWorld.get()
    if (world != null) changedTiles.forEach((at, was) => world.setTile((at.longValue >> 32).toInt, at.longValue.toInt, was))
    changedTiles.clear()
    silentCheckedAt = 0L
  }
}

object InSight {
  /** How many players out of our sight are kept by name before the ones heard of longest ago go. */
  val MetKept = 512

  private def at(x: Int, y: Int): java.lang.Long = java.lang.Long.valueOf((x.toLong << 32) | (y & 0xFFFFFFFFL))
}
