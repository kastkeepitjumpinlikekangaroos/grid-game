package com.gridgame.common.model

class WorldData(
  val name: String,
  val width: Int,
  val height: Int,
  val tiles: Array[Array[Tile]],
  val spawnPoints: Seq[Position],
  val background: String = "sky",
  /** The world's named parts, if it is made of several (the MMO's: [[Region]]); a lobby's map has none. */
  val regions: Seq[Region] = Nil,
  /** Its ways into the zones beside it, if it is a zone of the MMO's world ([[Gate]]); any other map has none. */
  val gates: Seq[Gate] = Nil
) {
  private val regionArray: Array[Region] = regions.toArray
  private val gateArray: Array[Gate] = gates.toArray

  /** The gate whose pad (x, y) is on, or null. Allocates nothing. */
  def gateAt(x: Int, y: Int): Gate = {
    var i = 0
    while (i < gateArray.length) {
      val g = gateArray(i)
      if (g.onPad(x, y)) return g
      i += 1
    }
    null
  }

  /** The gate of this name, or null. */
  def gate(name: String): Gate = gates.find(_.name == name).orNull

  // The edge of the map each gate's pad lies against, which is the border it is a door through:
  // 0 west, 1 east, 2 north, 3 south (-1 a pad against none: no map made by generate_realm.py)
  private val gateSide: Array[Int] = gateArray.map { g =>
    if (g.padX == 0) 0 else if (g.padX + g.padWidth == width) 1 else if (g.padY == 0) 2
    else if (g.padY + g.padHeight == height) 3 else -1
  }

  /** How many gates the map has: [[skyOf]] and [[skyShare]] take 0 until this. */
  def gateCount: Int = gateArray.length

  /** The background of the zone across gate `i`, or null if the map doesn't say. */
  def skyOf(i: Int): String = gateArray(i).sky

  /** How much of what is at (x, y) is the zone's across gate `i`: none [[Gate.BlendCells]] or more
    * from the border that gate is a door through, rising evenly to a half on the border itself, where
    * the zone across takes over with its own half. The ground is laid to the same share
    * (scripts/generate_realm.py, `Block.theme`), and the light follows it (client/render/CLAUDE.md,
    * *Grading*). Allocates nothing: the renderer asks every frame. */
  def skyShare(i: Int, x: Double, y: Double): Float = {
    val d = gateSide(i) match {
      case 0 => x
      case 1 => width - 1 - x
      case 2 => y
      case 3 => height - 1 - y
      case _ => return 0f
    }
    if (d >= Gate.BlendCells) 0f else if (d <= 0) 0.5f else (0.5 * (1.0 - d / Gate.BlendCells)).toFloat
  }

  /** The region (x, y) is in, or null where it is in none (the wilderness between them, or anywhere
    * in a world with none). Allocates nothing: the renderer asks every frame. */
  def regionAt(x: Double, y: Double): Region = {
    var i = 0
    while (i < regionArray.length) {
      val r = regionArray(i)
      if (r.contains(x, y)) return r
      i += 1
    }
    null
  }

  /** The background (x, y) is drawn and graded by: its region's, or the world's own outside them. */
  def backgroundAt(x: Double, y: Double): String = {
    val r = regionAt(x, y)
    if (r != null) r.background else background
  }

  /** The region whose edge is nearest (x, y), the one it is in if it is in one; null in a world
    * with none. */
  def nearestRegion(x: Double, y: Double): Region = {
    var best: Region = null
    var bestD = Double.MaxValue
    var i = 0
    while (i < regionArray.length) {
      val r = regionArray(i)
      val d = r.distanceFromEdge(x, y)
      if (d < bestD) { best = r; bestD = d }
      i += 1
    }
    best
  }

  /** The region a player arriving in the world is put in, or null in a world without one. */
  def hub: Region = regions.find(_.hub).orNull

  /**
   * The opening divider standing over this world while a team match begins, or null (see
   * [[TeamDivider]]). It is not terrain — the tiles are untouched — but nothing may stand on the
   * cells it runs through while it is up, so it is folded into [[isWalkable]]: every movement,
   * teleport, throw, bot path and spawn check in the game already asks that question.
   */
  @volatile var divider: TeamDivider = _

  def getTile(x: Int, y: Int): Tile = {
    if (x >= 0 && x < width && y >= 0 && y < height) {
      tiles(y)(x)
    } else {
      Tile.Wall // Out of bounds is treated as wall
    }
  }

  /** The terrain alone, with no divider standing over it. */
  def isTileWalkable(x: Int, y: Int): Boolean = getTile(x, y).walkable

  /** Does the terrain at (x, y) stop a projectile ([[Tile.stopsProjectiles]]: all of it nobody
    * can walk on but water)? Off the map it does. The divider is not terrain: it stops shots on
    * its own line, and stops the ones that fly over walls as surely as the rest ([[TeamDivider]],
    * ProjectileManager). */
  def stopsProjectile(x: Int, y: Int): Boolean = getTile(x, y).stopsProjectiles

  def isWalkable(x: Int, y: Int): Boolean = {
    val d = divider
    isTileWalkable(x, y) && (d == null || !d.blocks(x, y))
  }

  def isWalkable(pos: Position): Boolean = {
    isWalkable(pos.getX, pos.getY)
  }

  /**
   * May one step from (fromX, fromY) to the cell (dx, dy) away, one of the eight round it? Onto a
   * cell one can stand on, and, for a diagonal step, between two that are open too
   * ([[cornersOpen]]). Steps (phased ones too), the bots' ways round walls, and pushes and pulls all
   * go by it.
   */
  def canStep(fromX: Int, fromY: Int, dx: Int, dy: Int): Boolean =
    isWalkable(fromX + dx, fromY + dy) && cornersOpen(fromX, fromY, dx, dy)

  /**
   * A diagonal step from (fromX, fromY) by (dx, dy) passes the corner the two cells beside it
   * share: are both of them open? A straight step passes none. A step that cut a wall's corner
   * had the player's sprite in the wall for half of it, on every screen, and one between two
   * blocks touching at a corner went through a wall that looks whole.
   */
  def cornersOpen(fromX: Int, fromY: Int, dx: Int, dy: Int): Boolean =
    dx == 0 || dy == 0 || (isWalkable(fromX + dx, fromY) && isWalkable(fromX, fromY + dy))

  def setTile(x: Int, y: Int, tile: Tile): Boolean = {
    if (x >= 0 && x < width && y >= 0 && y < height) {
      tiles(y)(x) = tile
      true
    } else {
      false
    }
  }

  def getRandomSpawnPoint(): Position = {
    if (spawnPoints.nonEmpty) {
      spawnPoints(scala.util.Random.nextInt(spawnPoints.length))
    } else {
      // Default to center if no spawn points defined
      new Position(width / 2, height / 2)
    }
  }

  private val MIN_SPAWN_DISTANCE = 50

  private def isFarEnough(x: Int, y: Int, occupied: Set[(Int, Int)]): Boolean = {
    occupied.forall { case (ox, oy) =>
      val dx = x - ox
      val dy = y - oy
      Math.sqrt(dx.toDouble * dx + dy.toDouble * dy) >= MIN_SPAWN_DISTANCE
    }
  }

  private val anyCell: (Int, Int) => Boolean = (_, _) => true

  def getValidSpawnPoint(): Position = getValidSpawnPoint(Set.empty)

  def getValidSpawnPoint(occupied: Set[(Int, Int)]): Position = getValidSpawnPoint(occupied, anyCell)

  /**
   * A spawn point away from the cells in `occupied`, out of those `accept` allows — which is how
   * a team match keeps each team in its own half of the map (see [[TeamDivider]]). A half that
   * has nowhere to put anyone falls back to the whole map rather than to the middle of it.
   */
  def getValidSpawnPoint(occupied: Set[(Int, Int)], accept: (Int, Int) => Boolean): Position = {
    // Try spawn points with full minimum distance
    if (spawnPoints.nonEmpty) {
      val shuffled = scala.util.Random.shuffle(spawnPoints)
      for (spawn <- shuffled) {
        if (isWalkable(spawn) && accept(spawn.getX, spawn.getY) && isFarEnough(spawn.getX, spawn.getY, occupied)) {
          return spawn
        }
      }
    }

    // No predefined spawn point works — find a random walkable tile far from others
    val candidates = scala.collection.mutable.ArrayBuffer[Position]()
    for (y <- 0 until height; x <- 0 until width) {
      if (isWalkable(x, y) && accept(x, y) && isFarEnough(x, y, occupied)) {
        candidates += new Position(x, y)
      }
    }
    if (candidates.nonEmpty) {
      return candidates(scala.util.Random.nextInt(candidates.size))
    }

    // Map too small for full distance — relax to half, then quarter, then any
    for (relaxed <- Seq(MIN_SPAWN_DISTANCE / 2, MIN_SPAWN_DISTANCE / 4, 5, 1)) {
      val relaxedCandidates = scala.collection.mutable.ArrayBuffer[Position]()
      for (y <- 0 until height; x <- 0 until width) {
        if (isWalkable(x, y) && accept(x, y) && occupied.forall { case (ox, oy) =>
          val dx = x - ox; val dy = y - oy
          Math.sqrt(dx.toDouble * dx + dy.toDouble * dy) >= relaxed
        }) {
          relaxedCandidates += new Position(x, y)
        }
      }
      if (relaxedCandidates.nonEmpty) {
        return relaxedCandidates(scala.util.Random.nextInt(relaxedCandidates.size))
      }
    }

    // Nowhere in the half it was asked for: anywhere at all, rather than the middle of the map
    if (accept ne anyCell) return getValidSpawnPoint(occupied)

    // Last resort
    new Position(width / 2, height / 2)
  }
}

object WorldData {
  def createEmpty(width: Int, height: Int): WorldData = {
    val tiles: Array[Array[Tile]] = Array.fill(height, width)(Tile.Grass)
    new WorldData("Empty World", width, height, tiles, Seq(new Position(width / 2, height / 2)))
  }
}
