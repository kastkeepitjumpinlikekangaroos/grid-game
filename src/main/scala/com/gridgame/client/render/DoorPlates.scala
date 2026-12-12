package com.gridgame.client.render

import com.gridgame.client.i18n.Messages
import com.gridgame.common.WorldRegistry
import com.gridgame.common.model.{Gate, WorldData}

/**
 * What the plates over a map's marked doors say (world/DoorPainter; design/mmo.md, *Buildings*): each door, its
 * middle in the world, the kind of building in gold ("Tavern"), or "Adventure", or "Way out", and the name of
 * what is through it. Found once a map, with the map, by whoever loads it (`TerrainTables.prepare`), and kept by
 * the map (`WorldData.kept`), so a world's first frame finds them made. No GL.
 */
final class DoorPlates(world: WorldData) {
  val doors: Array[Gate] = world.doors.toArray
  val midX: Array[Double] = doors.map(g => g.padX + (g.padWidth - 1) / 2.0)
  val midY: Array[Double] = doors.map(g => g.padY + (g.padHeight - 1) / 2.0)
  val heads: Array[String] = doors.map { g =>
    val building = WorldRegistry.mmoBuildingOf(g.to)
    if (building != null) Messages.t(building.capitalize)
    else if (WorldRegistry.isMmoAdventure(g.to)) Messages.t("Adventure")
    else Messages.t("Way out")
  }
  val names: Array[String] = doors.map(g => WorldRegistry.mmoZoneTitle(g.to))
}

object DoorPlates {
  /** A map's plates: made now if nobody has, waited for if someone is. From any thread. */
  def of(world: WorldData): DoorPlates = {
    val slot = world.kept(DoorPlates)
    slot.synchronized {
      if (slot.value == null) slot.value = new DoorPlates(world)
      slot.value.asInstanceOf[DoorPlates]
    }
  }

  /** Make a map's plates now, off the render thread, if it has doors. */
  def prepare(world: WorldData): Unit = if (world.doors.nonEmpty) of(world)

  /** Whether a map's plates are made (for the tests). */
  private[render] def ready(world: WorldData): Boolean = {
    val slot = world.kept(DoorPlates)
    slot.synchronized(slot.value != null)
  }
}
