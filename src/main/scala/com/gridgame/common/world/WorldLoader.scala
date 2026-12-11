package com.gridgame.common.world

import com.google.gson.JsonParser
import com.google.gson.JsonObject
import com.google.gson.JsonArray
import com.gridgame.common.model.{Camp, ChestSpot, Gate, Landmark, Npc, Playable, Position, Region, Tile, WaveSpawn, WorldData}

import java.io.{File, FileReader, BufferedReader, InputStreamReader}
import scala.collection.mutable.ArrayBuffer

object WorldLoader {

  def load(path: String): WorldData = {
    // Try filesystem first
    val file = new File(path)
    if (file.exists()) return loadFromFile(file.getAbsolutePath)

    // Try relative to BUILD_WORKING_DIRECTORY (set by Bazel)
    val buildWorkDir = System.getenv("BUILD_WORKING_DIRECTORY")
    if (buildWorkDir != null) {
      val fromWorkDir = new File(buildWorkDir, path)
      if (fromWorkDir.exists()) return loadFromFile(fromWorkDir.getAbsolutePath)
    }

    // Try classpath (bundled in JAR)
    loadFromResource(path)
  }

  def loadFromFile(filePath: String): WorldData = {
    val file = new File(filePath)
    if (!file.exists()) {
      throw new IllegalArgumentException(s"World file not found: $filePath")
    }
    val reader = new BufferedReader(new FileReader(file))
    try {
      parseJson(reader)
    } catch {
      case e: IllegalArgumentException => throw new IllegalArgumentException(s"$filePath: ${e.getMessage}", e)
    } finally {
      reader.close()
    }
  }

  def loadFromResource(resourcePath: String): WorldData = {
    val stream = getClass.getClassLoader.getResourceAsStream(resourcePath)
    if (stream == null) {
      throw new IllegalArgumentException(s"World resource not found: $resourcePath")
    }
    val reader = new BufferedReader(new InputStreamReader(stream))
    try {
      parseJson(reader)
    } catch {
      case e: IllegalArgumentException => throw new IllegalArgumentException(s"$resourcePath: ${e.getMessage}", e)
    } finally {
      reader.close()
    }
  }

  private def parseJson(reader: BufferedReader): WorldData = {
    val jsonElement = JsonParser.parseReader(reader)
    val root = jsonElement.getAsJsonObject

    val name = root.get("name").getAsString
    val width = root.get("width").getAsInt
    val height = root.get("height").getAsInt
    val background = if (root.has("background")) root.get("background").getAsString else "sky"

    // Initialize tiles with default (grass)
    val tiles: Array[Array[Tile]] = new Array[Array[Tile]](height)
    var row = 0
    while (row < height) {
      val cells = new Array[Tile](width)
      java.util.Arrays.fill(cells.asInstanceOf[Array[AnyRef]], Tile.Grass)
      tiles(row) = cells
      row += 1
    }

    // Parse terrain layers
    if (root.has("layers")) {
      val layers = root.getAsJsonArray("layers")
      for (i <- 0 until layers.size()) {
        val layer = layers.get(i).getAsJsonObject
        parseLayer(layer, tiles, width, height)
      }
    }

    // Parse spawn points
    val spawnPoints = ArrayBuffer[Position]()
    if (root.has("spawnPoints")) {
      val spawns = root.getAsJsonArray("spawnPoints")
      for (i <- 0 until spawns.size()) {
        val spawn = spawns.get(i).getAsJsonObject
        val x = spawn.get("x").getAsInt
        val y = spawn.get("y").getAsInt
        if (x >= 0 && x < width && y >= 0 && y < height) {
          spawnPoints += new Position(x, y)
        }
      }
    }

    // Default spawn point if none defined
    if (spawnPoints.isEmpty) {
      spawnPoints += new Position(width / 2, height / 2)
    }

    val origin = if (root.has("origin")) root.getAsJsonObject("origin") else null
    new WorldData(name, width, height, tiles, spawnPoints.toSeq, background, parseRegions(root), parseGates(root),
      parsePlay(root), parseCamps(root), parseNpcs(root), parseChestSpots(root), parseWonders(root, background),
      parseLandmarks(root), parseWaves(root),
      // where the map's corner lies in the world it is a part of, if it says (`origin`: a zone of the MMO's world)
      if (origin == null) 0 else origin.get("x").getAsInt, if (origin == null) 0 else origin.get("y").getAsInt)
  }

  /** Where an adventure's waves come from, if the map is one's hall (`waves`: design/mmo.md, *Adventures*): the
    * mobs, by name, and the rectangle at the hall's far end they begin in. */
  private def parseWaves(root: JsonObject): WaveSpawn = {
    if (!root.has("waves")) return null
    val w = root.getAsJsonObject("waves")
    val mobs = w.getAsJsonArray("mobs")
    WaveSpawn((0 until mobs.size()).map(i => mobs.get(i).getAsString),
      w.get("x").getAsInt, w.get("y").getAsInt, w.get("width").getAsInt, w.get("height").getAsInt)
  }

  /** The map's wonders, if it has any (`wonders`: a zone of the MMO's world): each a disc of its wilds with
    * a name (design/mmo.md, *Wonders*), under the map's own background. */
  private def parseWonders(root: JsonObject, background: String): Seq[Region] = {
    if (!root.has("wonders")) return Nil
    val arr = root.getAsJsonArray("wonders")
    (0 until arr.size()).map { i =>
      val w = arr.get(i).getAsJsonObject
      Region(w.get("name").getAsString, background, w.get("x").getAsInt, w.get("y").getAsInt, w.get("radius").getAsInt)
    }
  }

  /** The very big things standing in the map, if it has any (`landmarks`: a wonder's, in a zone of the
    * MMO's world): each the name its art goes by and the cell it is anchored to. */
  private def parseLandmarks(root: JsonObject): Seq[Landmark] = {
    if (!root.has("landmarks")) return Nil
    val arr = root.getAsJsonArray("landmarks")
    (0 until arr.size()).map { i =>
      val l = arr.get(i).getAsJsonObject
      Landmark(l.get("kind").getAsString, l.get("x").getAsInt, l.get("y").getAsInt)
    }
  }

  /** Where the map's chest of gold may stand, if it has one (`chests`: a zone of the MMO's world):
    * each a cell out in its wilds (design/mmo.md, *The chest*). */
  private def parseChestSpots(root: JsonObject): Seq[ChestSpot] = {
    if (!root.has("chests")) return Nil
    val arr = root.getAsJsonArray("chests")
    (0 until arr.size()).map { i =>
      val c = arr.get(i).getAsJsonObject
      ChestSpot(c.get("x").getAsInt, c.get("y").getAsInt)
    }
  }

  /** Where the map's people stand, if it has any (`npcs`: a zone of the MMO's world, its quest
    * givers): each who, by the name the code knows them by, the cell, and for someone out in its wilds
    * which of the zone's lands they stand in (`area`; design/mmo.md, *Quests*). */
  private def parseNpcs(root: JsonObject): Seq[Npc] = {
    if (!root.has("npcs")) return Nil
    val arr = root.getAsJsonArray("npcs")
    (0 until arr.size()).map { i =>
      val n = arr.get(i).getAsJsonObject
      Npc(n.get("npc").getAsString, n.get("x").getAsInt, n.get("y").getAsInt, if (n.has("area")) n.get("area").getAsString else null)
    }
  }

  /** Where the map's mobs live, if it has any (`camps`: a zone of the MMO's world): each a disc of
    * its wilds, the kind of mob it holds and how many, and which of the zone's sub-areas it stands in
    * if the map says (`area`; design/mmo.md, *Mobs*). */
  private def parseCamps(root: JsonObject): Seq[Camp] = {
    if (!root.has("camps")) return Nil
    val arr = root.getAsJsonArray("camps")
    (0 until arr.size()).map { i =>
      val c = arr.get(i).getAsJsonObject
      Camp(c.get("x").getAsInt, c.get("y").getAsInt, c.get("radius").getAsInt, c.get("mob").getAsString,
        c.get("count").getAsInt, if (c.has("area")) c.get("area").getAsString else null)
    }
  }

  /** The part of the map the game is played on, if it says (`bounds`: a zone of the MMO's world,
    * whose map shows a strip of the zones beside it past its borders); all of it otherwise. */
  private def parsePlay(root: JsonObject): Playable = {
    if (!root.has("bounds")) return null
    val b = root.getAsJsonObject("bounds")
    Playable(b.get("x").getAsInt, b.get("y").getAsInt, b.get("width").getAsInt, b.get("height").getAsInt)
  }

  /** A zone's gates, if it is a zone of the MMO's world: each a name, the zone and gate it leads to,
    * its pad (a rectangle), where an arrival through it stands, the sky of the zone across, and
    * whether it is a building's door (`door`: design/mmo.md, *Buildings*). */
  private def parseGates(root: JsonObject): Seq[Gate] = {
    if (!root.has("gates")) return Nil
    val arr = root.getAsJsonArray("gates")
    (0 until arr.size()).map { i =>
      val g = arr.get(i).getAsJsonObject
      val pad = g.getAsJsonObject("pad")
      val arrive = g.getAsJsonObject("arrive")
      Gate(g.get("name").getAsString, g.get("to").getAsString, g.get("toGate").getAsString,
        pad.get("x").getAsInt, pad.get("y").getAsInt, pad.get("width").getAsInt, pad.get("height").getAsInt,
        arrive.get("x").getAsInt, arrive.get("y").getAsInt,
        if (g.has("sky")) g.get("sky").getAsString else null,
        g.has("door") && g.get("door").getAsBoolean)
    }
  }

  /** A world's regions, if it is made of several (the MMO's): each a disc with a name and a background,
    * one of them perhaps the hub. */
  private def parseRegions(root: JsonObject): Seq[Region] = {
    if (!root.has("regions")) return Nil
    val arr = root.getAsJsonArray("regions")
    (0 until arr.size()).map { i =>
      val r = arr.get(i).getAsJsonObject
      Region(
        r.get("name").getAsString,
        if (r.has("background")) r.get("background").getAsString else "sky",
        r.get("x").getAsInt,
        r.get("y").getAsInt,
        r.get("radius").getAsInt,
        r.has("hub") && r.get("hub").getAsBoolean)
    }
  }

  private def parseLayer(layer: JsonObject, tiles: Array[Array[Tile]], width: Int, height: Int): Unit = {
    val layerType = layer.get("type").getAsString
    lazy val tileType = Tile.fromName(layer.get("tile").getAsString)

    layerType match {
      case "fill" =>
        // Fill entire area
        for (y <- 0 until height; x <- 0 until width) {
          tiles(y)(x) = tileType
        }

      case "rect" =>
        // Fill a rectangle
        val x1 = layer.get("x").getAsInt
        val y1 = layer.get("y").getAsInt
        val w = layer.get("width").getAsInt
        val h = layer.get("height").getAsInt
        for (y <- y1 until Math.min(y1 + h, height); x <- x1 until Math.min(x1 + w, width)) {
          if (x >= 0 && y >= 0) {
            tiles(y)(x) = tileType
          }
        }

      case "border" =>
        // Create a border around the map
        val thickness = if (layer.has("thickness")) layer.get("thickness").getAsInt else 1
        for (t <- 0 until thickness) {
          for (x <- 0 until width) {
            if (t < height) tiles(t)(x) = tileType
            if (height - 1 - t >= 0) tiles(height - 1 - t)(x) = tileType
          }
          for (y <- 0 until height) {
            if (t < width) tiles(y)(t) = tileType
            if (width - 1 - t >= 0) tiles(y)(width - 1 - t) = tileType
          }
        }

      case "circle" =>
        // Fill a circle
        val cx = layer.get("cx").getAsInt
        val cy = layer.get("cy").getAsInt
        val radius = layer.get("radius").getAsInt
        for (y <- Math.max(0, cy - radius) until Math.min(height, cy + radius + 1)) {
          for (x <- Math.max(0, cx - radius) until Math.min(width, cx + radius + 1)) {
            val dx = x - cx
            val dy = y - cy
            if (dx * dx + dy * dy <= radius * radius) {
              tiles(y)(x) = tileType
            }
          }
        }

      case "line" =>
        // Draw a line (for paths, rivers, etc.)
        val x1 = layer.get("x1").getAsInt
        val y1 = layer.get("y1").getAsInt
        val x2 = layer.get("x2").getAsInt
        val y2 = layer.get("y2").getAsInt
        val thickness = if (layer.has("thickness")) layer.get("thickness").getAsInt else 1
        drawLine(tiles, x1, y1, x2, y2, thickness, tileType, width, height)

      case "points" =>
        // Place tiles at specific points
        val points = layer.getAsJsonArray("points")
        for (i <- 0 until points.size()) {
          val point = points.get(i).getAsJsonObject
          val x = point.get("x").getAsInt
          val y = point.get("y").getAsInt
          if (x >= 0 && x < width && y >= 0 && y < height) {
            tiles(y)(x) = tileType
          }
        }

      case "grid" =>
        // Full grid of space-separated tile IDs per row: what the map editor saves, and every map but a
        // zone of the MMO's world is. Rows and cells past the map's size are left out, and what a short
        // grid doesn't reach stays grass
        val data = layer.getAsJsonArray("data")
        var y = 0
        val rows = Math.min(data.size(), height)
        while (y < rows) {
          readRow(data.get(y).getAsString, tiles(y), width, y)
          y += 1
        }

      case "packed" =>
        // Every cell of the map, row by row, a tile's id a byte, deflated and written as base64: what a
        // zone of the MMO's world is written as (scripts/map_audit.py, `layer_of`), a ninth of a byte a
        // cell where a grid is two and a half
        readPacked(layer.get("data").getAsString, tiles, width, height)

      case _ =>
        println(s"Unknown layer type: $layerType")
    }
  }

  /** The tile a map's cell names by its id. **An id the game has no tile for is refused**, the map with
    * it: read as grass, as it once was, a map made against a tile that has since gone (or by a newer
    * generator than the build) loaded with grass where its walls were, on one end and not the other, and
    * said nothing. */
  private def tileOf(id: Int, x: Int, y: Int): Tile = {
    if (!Tile.isId(id)) throw new IllegalArgumentException(s"cell ($x,$y) is tile $id, which the game has no tile for")
    Tile.byId(id)
  }

  /** A grid's row: tile ids with spaces between, as far as the map is wide. */
  private def readRow(row: String, into: Array[Tile], width: Int, y: Int): Unit = {
    val n = row.length
    var i = 0
    var x = 0
    while (x < width && i < n) {
      while (i < n && Character.isWhitespace(row.charAt(i))) i += 1
      if (i < n) {
        val from = i
        var id = 0
        while (i < n && row.charAt(i) >= '0' && row.charAt(i) <= '9' && i - from < 6) {
          id = id * 10 + (row.charAt(i) - '0')
          i += 1
        }
        if (i == from || (i < n && !Character.isWhitespace(row.charAt(i))))
          throw new IllegalArgumentException(s"row $y of a grid has something that is no tile's id at its character $from")
        into(x) = tileOf(id, x, y)
        x += 1
      }
    }
  }

  /**
   * A packed layer's cells: `data` is base64 of the map's `width * height` bytes deflated (zlib's
   * wrapper, as Python's `zlib.compress` writes), row by row from the top, a cell's tile id a byte read
   * unsigned. So a tile's id must fit a byte: 140 of them today, and a 257th tile would need a wider
   * cell here before a map could hold it (the writer refuses an id past 255, saying so). Inflated a
   * row at a time, so reading a zone of nine million cells holds its tiles and little else. It must hold
   * exactly the map's cells, no fewer and no more: nobody writes one by hand, so one that doesn't is cut
   * short or belongs to another size of map, and is refused.
   */
  private def readPacked(data: String, tiles: Array[Array[Tile]], width: Int, height: Int): Unit = {
    val deflated =
      try java.util.Base64.getDecoder.decode(data)
      catch { case e: IllegalArgumentException => throw new IllegalArgumentException(s"a packed layer's data isn't base64: ${e.getMessage}") }
    val byId = new Array[Tile](256)
    var id = 0
    while (id < 256) { if (Tile.isId(id)) byId(id) = Tile.byId(id); id += 1 }
    val inflater = new java.util.zip.Inflater()
    try {
      inflater.setInput(deflated)
      val row = new Array[Byte](width)
      var y = 0
      while (y < height) {
        var got = 0
        while (got < width) {
          val n = inflater.inflate(row, got, width - got)
          if (n == 0) throw new IllegalArgumentException(
            s"a packed layer ends in row $y: it holds fewer cells than the map's $width by $height")
          got += n
        }
        val into = tiles(y)
        var x = 0
        while (x < width) {
          val tile = byId(row(x) & 0xFF)
          into(x) = if (tile != null) tile else tileOf(row(x) & 0xFF, x, y)
          x += 1
        }
        y += 1
      }
      if (inflater.inflate(new Array[Byte](1)) != 0)
        throw new IllegalArgumentException(s"a packed layer holds more cells than the map's $width by $height")
      if (!inflater.finished()) throw new IllegalArgumentException("a packed layer's data is cut short")
    } catch {
      case e: java.util.zip.DataFormatException => throw new IllegalArgumentException(s"a packed layer's data isn't deflated: ${e.getMessage}")
    } finally inflater.end()
  }

  private def drawLine(tiles: Array[Array[Tile]], x1: Int, y1: Int, x2: Int, y2: Int,
                       thickness: Int, tile: Tile, width: Int, height: Int): Unit = {
    val dx = Math.abs(x2 - x1)
    val dy = Math.abs(y2 - y1)
    val sx = if (x1 < x2) 1 else -1
    val sy = if (y1 < y2) 1 else -1
    var err = dx - dy
    var x = x1
    var y = y1

    while (true) {
      // Draw with thickness
      for (ty <- -(thickness / 2) to (thickness / 2)) {
        for (tx <- -(thickness / 2) to (thickness / 2)) {
          val px = x + tx
          val py = y + ty
          if (px >= 0 && px < width && py >= 0 && py < height) {
            tiles(py)(px) = tile
          }
        }
      }

      if (x == x2 && y == y2) return

      val e2 = 2 * err
      if (e2 > -dy) {
        err -= dy
        x += sx
      }
      if (e2 < dx) {
        err += dx
        y += sy
      }
    }
  }
}
