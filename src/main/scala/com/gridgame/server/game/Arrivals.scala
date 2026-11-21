package com.gridgame.server.game

import com.gridgame.common.model._
import com.gridgame.common.protocol._
import io.netty.channel.Channel

import java.util.UUID

/**
 * A world that doesn't end, the MMO's (design/mmo.md): a match in play from its first player's
 * arrival until its last has left, that players arrive in while it runs. An arrival is put in the
 * hub, as the character they picked, sent the world as it stands as a rejoiner is sent a match
 * (JoinRequests.admit), and everyone else told they are there. A death brings a player back in the
 * region they fell in, or in the wilderness the region nearest where they fell (worldSpawn).
 */
trait Arrivals { this: GameInstance =>
  /**
   * `connected`, the server's player for a session (its name, colour and connections), arrives as
   * character `charId`. Returns them as the match has them.
   */
  def arrive(connected: Player, charId: Byte): Player = {
    val id = connected.getId
    val charDef = CharacterDef.get(charId)
    val player = spawnLock.synchronized {
      val spot = worldSpawn(null, id)
      val p = new Player(id, connected.getName, spot, connected.getColorRGB, charDef.maxHealth, charDef.maxHealth)
      p.setCharacterId(charId)
      p.setTcpChannel(connected.getTcpChannel)
      if (connected.getUdpAddress != null) p.setUdpAddress(connected.getUdpAddress)
      registry.add(p)
      killTracker.registerPlayer(id)
      p
    }
    val at = player.getPosition
    journal.note(player, s"arrived in the world as ${MatchJournal.characterName(charId)}, at (${at.getX},${at.getY})")
    // The world as it stands, as a player coming back to a match is sent it: which match, the map,
    // their own join (where they were put), everyone else, the items, traps and tiles
    val channel = connected.getTcpChannel.asInstanceOf[Channel]
    if (channel != null) handler.admit(player, channel)
    // and everyone else told where they are, as a match's start tells everyone
    broadcastToInstanceExcluding(new PlayerJoinPacket(outbox.nextSeq(), id, at, player.getColorRGB, player.getName,
      player.getHealth, charId, player.getTeamId), id)
    player
  }

  /**
   * Where a life in a world that doesn't end starts: arriving (`near` null), at a spawn point of
   * its hub; after a death, at one of the region the player fell in, or of the region nearest where
   * they fell. Of those, one with nobody alive within ArrivalApartCells of it, picked at random, if
   * there is one; else the one furthest from anyone. A world without regions spawns anywhere.
   */
  private[server] def worldSpawn(near: Position, self: UUID): Position = {
    val region = if (near == null) world.hub else world.nearestRegion(near.getX, near.getY)
    val inRegion = if (region == null) Nil else world.spawnPoints.filter(p => region.contains(p.getX, p.getY))
    val candidates = if (inRegion.nonEmpty) inRegion else world.spawnPoints
    if (candidates.isEmpty) return world.getValidSpawnPoint()
    val living = scala.collection.mutable.ArrayBuffer.empty[Position]
    registry.forEachPlayer { p => if (!p.isDead && !p.getId.equals(self)) living += p.getPosition }
    def clearance(s: Position): Double =
      if (living.isEmpty) Double.MaxValue
      else living.iterator.map(o => Math.hypot(o.getX - s.getX, o.getY - s.getY)).min
    val apart = candidates.filter(s => world.isWalkable(s) && clearance(s) >= Arrivals.ApartCells)
    if (apart.nonEmpty) apart(scala.util.Random.nextInt(apart.size))
    else candidates.maxBy(clearance)
  }
}

object Arrivals {
  /** How far from anyone alive a life in the world starts, when a spawn point that far is free. */
  val ApartCells = 12.0
}
