package com.gridgame.client.render

import com.gridgame.common.model.{Cliffs, GroundEdges, Tile, WorldData}
import com.gridgame.common.world.WorldLoader

/**
 * What the terrain's painters read of a map that takes a look at every cell of it to work out: how
 * its rock rises in levels and what each cell of it shows (world/CliffPainter), and which ground lies
 * in each cell and where two kinds meet (world/GroundEdgePainter). For a zone of the MMO's world that
 * is 300,000 cells and 60 to 100 ms, which the render thread used to spend in its first frame of
 * every map: a frame that long each time we came through a gate or out of a building's door.
 *
 * So it is worked out once a map, by whoever loads the map, on the thread that loads it
 * ([[TerrainTables.loadMap]], [[TerrainTables.prepare]]: the packet thread as the server names a
 * match's map, the thread that loads the next zone's ahead of a gate), and kept with the map for as
 * long as anything holds it. The painters ask [[TerrainTables.of]], which only works one out for a
 * map nobody prepared (a dev tool's), and waits for one being worked out.
 *
 * Nothing of a mass of rock changes while a match is played. The ground's tables are kept up as tiles
 * change (a fence put down or gone), on the render thread ([[keepUp]], the ground painter's, once a frame):
 * the map counts the tiles changed in it and says which (`WorldData.tileChanges`, `tileChange`), and a frame
 * with nothing changed reads one number. The painter used to look at every cell on screen each frame to see
 * whether its tile was still the one the tables had read, fifteen thousand of them on a big screen.
 *
 * **Five bytes a cell, and nothing but bytes**: a zone of the MMO's world four times as wide is nine
 * million cells, and the tables are kept for as long as the map is. Each cell's tile was kept as well, a
 * reference (four bytes, only to notice a tile that had changed) and whether an edge passes through it was
 * a byte of its own (a bit of its layer's byte now: [[TerrainTables.Edged]]): ten bytes a cell, 102 MB for
 * a zone 3,200 cells a side where these are 51 (2026-12-11).
 */
final class TerrainTables private (
  val w: Int,
  val h: Int,
  /** Each cell's level of rock (Cliffs.levels: `Cliffs.LevelMask`, `Cliffs.Edge`). */
  val levels: Array[Byte],
  /** For each cell of rock, which of its levels have that level all round it (bit level - 1): its
    * whole top is that level's. */
  val whole: Array[Byte],
  /** What stands on a cell of rock's top: a tile's id and one more, 0 for nothing
    * ([[TerrainTables.keep]]; read back with [[TerrainTables.tileIdIn]], unsigned). */
  val crowns: Array[Byte],
  /** The ground that shows under a cell of rock where its corners are rounded off, the same way. */
  val grounds: Array[Byte],
  /** Each cell's layer of ground (GroundEdges.layerAt) in its low bits (`GroundEdges.LayerMask`), and
    * whether an edge between two kinds of ground passes through the cell ([[TerrainTables.Edged]]). */
  val layers: Array[Byte],
  // How many of the map's changes of tile the ground's tables have taken in (the render thread's from here)
  private var caughtUp: Int
) {
  /** Whether an edge between two kinds of ground passes through cell `i`. */
  def edged(i: Int): Boolean = (layers(i) & TerrainTables.Edged) != 0

  /** The ground's tables brought up to the map's tiles as they are now: every tile changed in `world` since
    * they were last (`WorldData.tileChanges`) read again where it is, on screen or off. One number read when
    * nothing has changed, which is nearly every frame. The render thread's, once a frame of this map. */
  def keepUp(world: WorldData): Unit = {
    val now = world.tileChanges
    if (now != caughtUp) {
      var n = caughtUp
      while (n != now) {
        val cell = world.tileChange(n)
        if (cell >= 0) { reread(world, cell % w, cell / w); n += 1 }
        else { rereadAll(world); n = now } // further behind than the map keeps: all of it again
      }
      caughtUp = now
    }
  }

  /** Cell (x, y) of `world` is another tile than these tables read it as (a fence put down or gone): its
    * layer and its neighbours' read again (a prop's ground is one of the four round it), and whether an
    * edge passes through each cell those can reach. */
  private[render] def reread(world: WorldData, x: Int, y: Int): Unit = {
    var cy = Math.max(0, y - 1)
    while (cy <= Math.min(h - 1, y + 1)) {
      var cx = Math.max(0, x - 1)
      while (cx <= Math.min(w - 1, x + 1)) { layers(cy * w + cx) = GroundEdges.layerAt(world, cx, cy).toByte; cx += 1 }
      cy += 1
    }
    // (every cell whose layer was just read is among these, so each one's bit is set again here)
    cy = Math.max(0, y - 2)
    while (cy <= Math.min(h - 1, y + 2)) {
      var cx = Math.max(0, x - 2)
      while (cx <= Math.min(w - 1, x + 2)) {
        val i = cy * w + cx
        val layer = layers(i) & GroundEdges.LayerMask
        layers(i) = (if (GroundEdges.hasEdge(layers, w, h, cx, cy)) layer | TerrainTables.Edged else layer).toByte
        cx += 1
      }
      cy += 1
    }
  }

  /** Every cell's layer and edge read again from the map as it is. */
  private def rereadAll(world: WorldData): Unit = {
    val fresh = GroundEdges.layers(world)
    System.arraycopy(fresh, 0, layers, 0, layers.length)
    TerrainTables.markEdges(layers, w, h)
  }
}

object TerrainTables {
  /** A tile kept in a byte of a table (what stands on a rock's top, the ground under its corner): its
    * id and one more, so 0 is none. Ids from 127 are past what a signed byte holds, so... */
  def keep(tileId: Int): Byte = (tileId + 1).toByte

  /** ...the id a table's byte keeps is read back unsigned: -1 for none. (Read signed, as it was, a tile
    * of id 127 and past stood on no rock and lay under no corner: the new zones' tiles start at 106.) */
  def tileIdIn(kept: Byte): Int = (kept & 0xFF) - 1

  /** The bit of a cell's byte of `layers` that says an edge passes through it: over a layer's five. */
  final val Edged = 0x80

  /** Each cell of a grid of layers an edge passes through, marked with [[Edged]] (its neighbours' layers are
    * read through the layer's own bits, so a bit set here is nothing to them). */
  private def markEdges(layers: Array[Byte], w: Int, h: Int): Unit = {
    var y = 0
    while (y < h) {
      var x = 0
      while (x < w) {
        val i = y * w + x
        if (GroundEdges.hasEdge(layers, w, h, x, y)) layers(i) = (layers(i) | Edged).toByte
        x += 1
      }
      y += 1
    }
  }

  /** A map's tables: worked out now if nobody has, waited for if someone is. From any thread. **Kept by
    * the map itself** (`WorldData.kept`) and by nothing else, so they go when the map does. */
  def of(world: WorldData): TerrainTables = {
    // One map's at a time under its own lock, so the render thread asking for the map it draws never
    // waits behind another map being made ready
    val slot = world.kept(TerrainTables)
    slot.synchronized {
      if (slot.value == null) slot.value = build(world)
      slot.value.asInstanceOf[TerrainTables]
    }
  }

  /** Make a map ready to draw, off the render thread: its first frame then reads what is here, and the frames
    * after it hand the GPU the pictures of whatever landmarks stand in it, read and decoded here, and which is
    * which (LandmarkSprites), and the picture its map is drawn from in the MMO's world and what is marked on it
    * (ZoneMaps), made here (render/CLAUDE.md, *A world's first frame*). */
  def prepare(world: WorldData): Unit = {
    of(world)
    LandmarkSprites.prepare(world)
    ZoneMaps.prepare(world)
    // ...and the words on the plates over its doors (a zone of the MMO's world's town)
    DoorPlates.prepare(world)
    // ...and the wildlife's pictures, for a map that has any (a zone of the MMO's world)
    if (Wildlife.Fauna.of(world).homes.length > 0) WildlifeSprites.prepare()
    // ...and the pets', for a map of the MMO's world (every zone of it has a gate, a building's inside its door)
    if (world.gateCount > 0) PetSprites.prepare()
  }

  /** A map read from `path` (WorldLoader) and made ready to draw, on the thread that asks. */
  def loadMap(path: String): WorldData = {
    val world = WorldLoader.load(path)
    prepare(world)
    world
  }

  private def build(world: WorldData): TerrainTables = {
    val w = world.width; val h = world.height
    // (the tiles changed before this are in what is read below; any changed while it is read is read again)
    val changesSeen = world.tileChanges
    // Each cell's tile first, by its id: everything after asks about a cell's neighbours by theirs
    val tileIds = world.tileIds()
    val levels = Cliffs.levels(world, tileIds)
    val whole = new Array[Byte](w * h)
    val crowns = new Array[Byte](w * h)
    val grounds = new Array[Byte](w * h)
    val layers = GroundEdges.layers(world, tileIds)
    // Whether cell (x, y) is rock of the tile `id` at `level` or above
    def in(x: Int, y: Int, id: Byte, level: Int): Boolean =
      x >= 0 && y >= 0 && x < w && y < h && { val j = y * w + x; (levels(j) & Cliffs.LevelMask) >= level && tileIds(j) == id }
    var y = 0
    while (y < h) {
      val row = world.tiles(y)
      var x = 0
      while (x < w) {
        val i = y * w + x
        val top = levels(i) & Cliffs.LevelMask
        if (top != 0) {
          val tile = row(x)
          val id = tileIds(i)
          var bits = 0
          var level = 1
          while (level <= top) {
            // the level all round it: its whole top is that level's
            if (in(x - 1, y - 1, id, level) && in(x, y - 1, id, level) && in(x + 1, y - 1, id, level) &&
                in(x - 1, y, id, level) && in(x + 1, y, id, level) &&
                in(x - 1, y + 1, id, level) && in(x, y + 1, id, level) && in(x + 1, y + 1, id, level))
              bits |= 1 << (level - 1)
            level += 1
          }
          whole(i) = bits.toByte
          if ((levels(i) & Cliffs.Edge) != 0) {
            val under = Cliffs.groundUnder(world, x, y)
            if (under != null) grounds(i) = keep(under.id)
          }
          if ((bits & (1 << (top - 1))) != 0) {
            val crown = Cliffs.crown(tile, top, x, y, world.skyOfGround(x, y))
            if (crown != null) crowns(i) = keep(crown.id)
          }
        }
        x += 1
      }
      y += 1
    }
    markEdges(layers, w, h)
    new TerrainTables(w, h, levels, whole, crowns, grounds, layers, changesSeen)
  }
}
