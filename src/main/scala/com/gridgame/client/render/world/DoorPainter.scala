package com.gridgame.client.render
package world

import com.gridgame.client.i18n.Messages
import com.gridgame.common.{Constants, WorldRegistry}
import com.gridgame.common.model.{Gate, WorldData}

/**
 * What a marked building's door says (design/mmo.md, *Buildings*): over each of the town's doors on
 * screen, a plate naming what is inside, the kind of building in gold ("Tavern") over its own name
 * ("The Crown and Tankard"); inside, over the door back out, "Way out" over the town it leads to. The
 * door itself is the map's (its threshold, lit, and the sign beside it: scripts/CLAUDE.md, *Tile
 * Sprites*): this is what reads it from across a street, and says which is which before the sign is
 * near enough to make out.
 *
 * Drawn over the finished frame with the name plates (WorldOverlayPainter, in the overlay's units),
 * so the grade never dims it and it is one size on the screen at any zoom. Allocates nothing per
 * frame: a world's doors and their words are found once, when the world is new.
 */
private[render] final class DoorPainter(ctx: RenderContext) {
  import ctx._
  import DoorPainter._

  // The world they are for, its doors, each's middle in the world, and its two lines
  private var forWorld: WorldData = _
  private var doors: Array[Gate] = Array.empty
  private var midX: Array[Double] = Array.empty
  private var midY: Array[Double] = Array.empty
  private var heads: Array[String] = Array.empty
  private var names: Array[String] = Array.empty

  private def doorsOf(world: WorldData): Unit = if (world ne forWorld) {
    forWorld = world
    doors = if (world == null) Array.empty else world.doors.toArray
    midX = doors.map(g => g.padX + (g.padWidth - 1) / 2.0)
    midY = doors.map(g => g.padY + (g.padHeight - 1) / 2.0)
    heads = doors.map { g =>
      val building = WorldRegistry.mmoBuildingOf(g.to)
      if (building != null) Messages.t(building.capitalize)
      else if (WorldRegistry.isMmoAdventure(g.to)) Messages.t("Adventure")
      else Messages.t("Way out")
    }
    names = doors.map(g => WorldRegistry.mmoZoneTitle(g.to))
  }

  /** Over the finished frame, in the overlay's units: each door's plate, its kind in gold over its name. */
  def drawOverlay(): Unit = {
    doorsOf(client.getWorld)
    if (doors.isEmpty) return
    val k = overlayScale
    val headScale = HeadUnits / fontMedium.fontSize
    val nameScale = NameUnits / fontMedium.fontSize
    val headH = fontMedium.charHeight * headScale
    val nameH = fontMedium.charHeight * nameScale
    val h = headH + nameH + 6f

    // The plates' glass, a gold rim, and a little glow over each
    beginShapes()
    shapeBatch.setAlphaMultiplier(overlayAlpha)
    var i = 0
    while (i < doors.length) {
      if (onScreen(i)) {
        val cx = (worldToScreenX(midX(i), midY(i)) * k).toFloat
        val y = ((worldToScreenY(midX(i), midY(i)) - AboveUnits) * k).toFloat - h
        val w = Math.max(fontMedium.measureWidth(heads(i), headScale), fontMedium.measureWidth(names(i), nameScale)) + 16f
        shapeBatch.fillRoundedRectGradient(cx - w / 2, y, w, h, 6f,
          0.10f, 0.07f, 0.05f, 0.82f,
          0.05f, 0.03f, 0.02f, 0.88f)
        shapeBatch.strokeRoundedRect(cx - w / 2, y, w, h, 6f, 1.2f, NpcPainter.GoldR, NpcPainter.GoldG, NpcPainter.GoldB, 0.65f)
      }
      i += 1
    }
    shapeBatch.resetModifiers()

    beginSprites()
    i = 0
    while (i < doors.length) {
      if (onScreen(i)) {
        val cx = (worldToScreenX(midX(i), midY(i)) * k).toFloat
        val y = ((worldToScreenY(midX(i), midY(i)) - AboveUnits) * k).toFloat - h
        fontMedium.drawText(spriteBatch, heads(i), cx - fontMedium.measureWidth(heads(i), headScale) / 2, y + 1.5f,
          NpcPainter.GoldTextR, NpcPainter.GoldTextG, NpcPainter.GoldTextB, overlayAlpha, headScale)
        fontMedium.drawText(spriteBatch, names(i), cx - fontMedium.measureWidth(names(i), nameScale) / 2, y + headH + 3f,
          0.86f, 0.82f, 0.74f, overlayAlpha, nameScale)
      }
      i += 1
    }
  }

  /** Is door `i`'s plate on the screen (with a margin for its width)? */
  private def onScreen(i: Int): Boolean = {
    val sx = worldToScreenX(midX(i), midY(i))
    val sy = worldToScreenY(midX(i), midY(i))
    sx > -160 && sx < canvasW + 160 && sy > -40 && sy < canvasH + 120
  }
}

private[render] object DoorPainter {
  // How tall the plate's two lines stand, in the overlay's units: the kind a little bigger than a quest
  // giver's name, read from further off
  final val HeadUnits = 14f
  final val NameUnits = 9.5f
  // How far over the door's step the plate's foot hangs, in the world's units: over the sign beside it
  // and the head of whoever stands on the step
  final val AboveUnits: Double = Constants.PLAYER_PLATE_ABOVE_FEET + 14.0
}
