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
 * Nothing of a mass of rock changes while a match is played. The ground's tables are the ground
 * painter's to keep up as tiles change (a fence put down or gone), on the render thread: `tiles` is
 * each cell's tile as the tables last read it.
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
  /** Each cell's layer of ground (GroundEdges.layerAt). */
  val layers: Array[Byte],
  /** Each cell's tile as `layers` was read from it. */
  val tiles: Array[Tile],
  /** Whether an edge between two kinds of ground passes through each cell. */
  val edged: Array[Boolean]
)

object TerrainTables {
  /** A tile kept in a byte of a table (what stands on a rock's top, the ground under its corner): its
    * id and one more, so 0 is none. Ids from 127 are past what a signed byte holds, so... */
  def keep(tileId: Int): Byte = (tileId + 1).toByte

  /** ...the id a table's byte keeps is read back unsigned: -1 for none. (Read signed, as it was, a tile
    * of id 127 and past stood on no rock and lay under no corner: the new zones' tiles start at 106.) */
  def tileIdIn(kept: Byte): Int = (kept & 0xFF) - 1

  // By the map itself, and gone with it: a map's tables hold nothing of the map but its tiles' kinds
  private final class Slot { var tables: TerrainTables = _ }
  private val made = new java.util.WeakHashMap[WorldData, Slot]()

  /** A map's tables: worked out now if nobody has, waited for if someone is. From any thread. */
  def of(world: WorldData): TerrainTables = {
    val slot = made.synchronized {
      var s = made.get(world)
      if (s == null) { s = new Slot; made.put(world, s) }
      s
    }
    // One map's at a time under its own lock, so the render thread asking for the map it draws never
    // waits behind another map being made ready
    slot.synchronized {
      if (slot.tables == null) slot.tables = build(world)
      slot.tables
    }
  }

  /** Make a map ready to draw, off the render thread: its first frame then reads what is here, and hands
    * the GPU the pictures of whatever landmarks stand in it, read and decoded here (LandmarkSprites), and
    * the picture its map is drawn from in the MMO's world (ZoneMaps), made here. */
  def prepare(world: WorldData): Unit = {
    of(world)
    LandmarkSprites.prepare(world)
    ZoneMaps.prepare(world)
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
    val levels = Cliffs.levels(world)
    val whole = new Array[Byte](w * h)
    val crowns = new Array[Byte](w * h)
    val grounds = new Array[Byte](w * h)
    val layers = GroundEdges.layers(world)
    val tiles = new Array[Tile](w * h)
    val edged = new Array[Boolean](w * h)
    // Whether cell (x, y) is `tile`'s rock at `level` or above
    def in(x: Int, y: Int, tile: Tile, level: Int): Boolean =
      x >= 0 && y >= 0 && x < w && y < h && (levels(y * w + x) & Cliffs.LevelMask) >= level && (world.tiles(y)(x) eq tile)
    var y = 0
    while (y < h) {
      val row = world.tiles(y)
      var x = 0
      while (x < w) {
        val i = y * w + x
        val tile = row(x)
        tiles(i) = tile
        edged(i) = GroundEdges.hasEdge(layers, w, h, x, y)
        val top = levels(i) & Cliffs.LevelMask
        if (top != 0) {
          var bits = 0
          var level = 1
          while (level <= top) {
            // the level all round it: its whole top is that level's
            if (in(x - 1, y - 1, tile, level) && in(x, y - 1, tile, level) && in(x + 1, y - 1, tile, level) &&
                in(x - 1, y, tile, level) && in(x + 1, y, tile, level) &&
                in(x - 1, y + 1, tile, level) && in(x, y + 1, tile, level) && in(x + 1, y + 1, tile, level))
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
    new TerrainTables(w, h, levels, whole, crowns, grounds, layers, tiles, edged)
  }
}
