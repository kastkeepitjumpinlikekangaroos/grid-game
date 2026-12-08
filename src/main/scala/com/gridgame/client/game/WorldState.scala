package com.gridgame.client.game

import com.gridgame.common.model._
import com.gridgame.common.protocol._

import java.util.concurrent.atomic.AtomicReference

/** The map the match is played on: the server names its file (WORLD_INFO), the UI loads it and
  * hands it over ([[setWorld]]), and the server's tile changes are made to it. */
trait WorldState { this: GameClient =>
  private[game] val currentWorld: AtomicReference[WorldData] = new AtomicReference(initialWorld)
  @volatile private var worldFileListener: String => Unit = _

  /** The zone of the MMO's world the server last named our map as (WorldRegistry.MmoAllZones: one of the
    * nine, a building's inside or an adventure's hall), or null for a map that is no zone's. */
  @volatile var zoneHere: String = _

  private[game] def handleTileUpdate(packet: TileUpdatePacket): Unit = {
    val world = currentWorld.get()
    val tile = Tile.fromId(packet.getTileId)
    // What stood there, to put back when it goes out of sight in a world told by range (InSight)
    noteTileChanged(world, packet.getTileX, packet.getTileY)
    world.setTile(packet.getTileX, packet.getTileY, tile)
  }

  private[game] def handleWorldInfo(packet: WorldInfoPacket): Unit = {
    val worldFile = packet.getWorldFile
    println(s"GameClient: Received world info from server: $worldFile")
    noteWorldFile(worldFile)
    zoneHere = com.gridgame.common.WorldRegistry.mmoZoneOf(worldFile)
    // (whatever an adventure's waves were, they were the last world's: AdventureWaves)
    forgetWaves()

    if (worldFileListener != null) {
      worldFileListener(worldFile)
    }
  }

  def getWorld: WorldData = currentWorld.get()

  def setWorld(world: WorldData): Unit = {
    // The next zone's world, a crossing under way: the frame is wholly dark from now until we are placed
    // (ZoneChangeState), never the next zone drawn half dark
    val crossing = zoneChange
    if (crossing != null && crossing.placedNs == 0L && crossing.switchedNs == 0L) crossing.switchedNs = System.nanoTime()
    currentWorld.set(world)
    // The divider may have been announced before the world it stands on arrived, or after
    installDivider()
    // Somewhere in the new world until the server's join echo, which follows the world on the
    // same connection, says where it placed us. Kept to ourselves: sent, the server took it as
    // our position (see LocalPlayer.handleOwnJoin).
    val tempSpawn = world.getValidSpawnPoint()
    localPosition.set(tempSpawn)
    println(s"GameClient: World changed to '${world.name}', temp spawn at $tempSpawn")
  }

  def setWorldFileListener(listener: String => Unit): Unit = {
    worldFileListener = listener
  }
}
