package com.gridgame.common.model

/**
 * The part of a map that is the game's: where anyone stands, walks or shoots. A map is all its own
 * but a zone of the MMO's world, whose map goes on past each border it shares with another zone, a
 * strip of that zone's ground drawn there to be seen ([[WorldData.play]]; design/mmo.md, *The world*).
 */
final case class Playable(x: Int, y: Int, width: Int, height: Int)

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
  val gates: Seq[Gate] = Nil,
  /** The part of it the game is played on, if that isn't all of it (null: all of it). A zone of the
    * MMO's world shows a strip of each zone beside it past the border between them, its apron
    * (scripts/generate_realm.py, `APRON`), so the land goes on past a border and a gate is a way
    * through, not the edge of the world. The apron is terrain like any other to whatever draws the
    * map, and nothing at all to the game: no cell of it can be stood on or walked to, and a shot
    * ends where the zone's own ground does, as at the edge of any map ([[inPlay]]). */
  val play: Playable = null,
  /** Where its mobs live, if it has any ([[Camp]]: a zone of the MMO's world); any other map has none. */
  val camps: Seq[Camp] = Nil,
  /** Where its people stand, if it has any ([[Npc]]: a zone of the MMO's world, its quest giver); any
    * other map has none. */
  val npcs: Seq[Npc] = Nil,
  /** Where its chest of gold may stand, if it has one ([[ChestSpot]]: a zone of the MMO's world, which
    * has one chest at a time, at one of these); any other map has none. */
  val chestSpots: Seq[ChestSpot] = Nil,
  /** Its wonders, if it has any (a zone of the MMO's world: design/mmo.md, *Wonders*): the places out in
    * its wilds made to be found and looked at, each a disc with a name, which the HUD says as it is walked
    * into. A [[Region]] each for that and for nothing else: a wonder's `background` is its zone's, and none
    * of what a region is to the game (a town, its people, where anyone arrives) is true of one. */
  val wonders: Seq[Region] = Nil,
  /** The very big things standing in it, if it has any ([[Landmark]]: a wonder's colossus, its great tree),
    * each drawn by a client over the cells of footing the map has under it; any other map has none. */
  val landmarks: Seq[Landmark] = Nil,
  /** Where its waves come from, if it is an adventure's hall ([[WaveSpawn]]: design/mmo.md, *Adventures*); null for
    * any other map. */
  val waves: WaveSpawn = null,
  /** Where the map's corner (its cell (0, 0), its apron's if it has one) lies in the world it is a part of, if its
    * file says (`origin`: a zone of the MMO's world, in the cells its generator lays the whole world out in, which
    * never move as zones are added, so a zone west or north of the first has a place below nought); (0, 0) for any
    * other map. **Nothing to the game**, which plays each zone in its own cells: it is what lines two zones side by
    * side up (each one's apron is the other's own ground, cell for cell: WorldMapsTest), and what a map of the
    * whole world would be laid out by (design/mmo.md, *The world*). */
  val originX: Int = 0,
  val originY: Int = 0
) {
  /** Is it an adventure's hall, whose mobs come in waves? */
  def isAdventure: Boolean = waves != null

  /** How many cells of the part of it the game is played on can be walked on ([[isTileWalkable]]), as its tiles
    * were when this was first asked (a fence put down since is not taken off it; the opening's divider is no
    * part of it): how much ground a zone of the MMO's world has, which its server lays its items by. Counted
    * once: a zone four times as wide is nine million cells. */
  lazy val walkableCells: Int = countWalkable()

  // (By itself, not in the lazy value's own body: that is run holding the map's lock, where the JVM won't
  // compile a loop under way, and nine million cells looked at as bytecode were 180 ms of a zone's opening)
  private def countWalkable(): Int = {
    var n = 0
    var y = playY0
    while (y < playY1) {
      val row = tiles(y)
      var x = playX0
      // (A tile asked what it is is a call a cell: asked once a run of the same tile, which a map's rows are)
      var last: Tile = null
      var open = false
      while (x < playX1) {
        val t = row(x)
        if (t ne last) { last = t; open = t.walkable }
        if (open) n += 1
        x += 1
      }
      y += 1
    }
    n
  }

  // What whoever draws the map has worked out of it and keeps with it, by who keeps it
  private val keptWith = new java.util.concurrent.ConcurrentHashMap[AnyRef, WorldData.Kept]()

  /** Where `owner` keeps what it has worked out of this map (the client's renderer: what its terrain's
    * painters read of it, the picture its map is drawn from), one slot an owner, made the first time it is
    * asked for. **Held by the map and by nothing else**, so what is kept goes when the map does, in the same
    * collection: a zone four times as wide has a hundred megabytes of it, and kept beside the map in a table
    * of weak keys, as it was, it outlived the map until that table was next looked in (a zone left through a
    * gate kept its tables until the next map was loaded). From any thread; the slot is its owner's to lock. */
  def kept(owner: AnyRef): WorldData.Kept = {
    val k = keptWith.get(owner)
    if (k != null) k
    else {
      keptWith.putIfAbsent(owner, new WorldData.Kept)
      keptWith.get(owner)
    }
  }

  private val regionArray: Array[Region] = regions.toArray
  private val gateArray: Array[Gate] = gates.toArray
  private val npcArray: Array[Npc] = npcs.toArray
  private val wonderArray: Array[Region] = wonders.toArray
  private val landmarkArray: Array[Landmark] = landmarks.toArray

  /** The wonder (x, y) is in, or null. Allocates nothing: the renderer asks every frame. */
  def wonderAt(x: Double, y: Double): Region = {
    var i = 0
    while (i < wonderArray.length) {
      val w = wonderArray(i)
      if (w.contains(x, y)) return w
      i += 1
    }
    null
  }

  /** How many landmarks stand in the map: [[landmarkAt]] takes 0 until this. */
  def landmarkCount: Int = landmarkArray.length

  /** The `i`th of the landmarks standing in the map. Allocates nothing. */
  def landmarkAt(i: Int): Landmark = landmarkArray(i)

  /** How many people stand in the map: [[npcAt]] takes 0 until this. */
  def npcCount: Int = npcArray.length

  /** The `i`th of the people standing in the map. Allocates nothing. */
  def npcAt(i: Int): Npc = npcArray(i)

  /** Whoever of the map's people stands nearest (x, y) and no further off than `cells`, or null.
    * Allocates nothing: the client asks every frame whom we could talk to. */
  def npcNear(x: Double, y: Double, cells: Double): Npc = {
    var nearest: Npc = null
    var least = cells
    var i = 0
    while (i < npcArray.length) {
      val d = npcArray(i).cellsFrom(x, y)
      if (d <= least) { least = d; nearest = npcArray(i) }
      i += 1
    }
    nearest
  }

  /** Where the one a map calls `key` stands in it, or null. */
  def npc(key: String): Npc = npcs.find(_.npc.equalsIgnoreCase(key)).orNull

  private val playX0: Int = if (play == null) 0 else Math.max(0, play.x)
  private val playY0: Int = if (play == null) 0 else Math.max(0, play.y)
  private val playX1: Int = if (play == null) width else Math.min(width, play.x + play.width)
  private val playY1: Int = if (play == null) height else Math.min(height, play.y + play.height)

  /** The part of the map the game is played on: all of it, but in a zone with an apron ([[play]]). */
  def playX: Int = playX0
  def playY: Int = playY0
  def playWidth: Int = playX1 - playX0
  def playHeight: Int = playY1 - playY0

  /** Is (x, y) on the part of the map the game is played on? Off the map, and on a zone's apron, it
    * is not: nobody stands there and nothing flies there. Allocates nothing. */
  def inPlay(x: Int, y: Int): Boolean = x >= playX0 && x < playX1 && y >= playY0 && y < playY1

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

  /** Is (x, y) on a gate's pad (a building's door's among them) or within `cells` of one? What may not
    * be fenced (Crossing.FenceClearCells). Allocates nothing. */
  def nearAPad(x: Int, y: Int, cells: Int): Boolean = {
    var i = 0
    while (i < gateArray.length) {
      if (gateArray(i).cellsFromPad(x, y) <= cells) return true
      i += 1
    }
    false
  }

  /** Its buildings' doors (in a town), or the door out (in a building's inside): the gates that are
    * doors ([[Gate.door]]). */
  lazy val doors: Seq[Gate] = gates.filter(_.door)

  // The edge of the zone's own ground each gate's pad lies against, which is the border it is a door
  // through: 0 west, 1 east, 2 north, 3 south (-1 a pad against none: no map made by generate_realm.py)
  // (-1 too for a building's door: it is a way through no border, and the light turns toward nothing)
  private val gateSide: Array[Int] = gateArray.map { g =>
    if (g.door) -1 else if (g.padX == playX0) 0 else if (g.padX + g.padWidth == playX1) 1 else if (g.padY == playY0) 2
    else if (g.padY + g.padHeight == playY1) 3 else -1
  }

  /** How many gates the map has: [[skyOf]] and [[skyShare]] take 0 until this. */
  def gateCount: Int = gateArray.length

  /** The background of the zone across gate `i`, or null if the map doesn't say. */
  def skyOf(i: Int): String = gateArray(i).sky

  /** The sky of the zone whose ground (x, y) is: the map's own on its own ground, and on its apron, past one of
    * its borders (past two at a corner: the one it is further past), the sky the gate through that border names;
    * the map's own wherever it doesn't say. What stands on a mountain's top asks it (`Cliffs.crown`): a zone's
    * map shows the next zone's range past its border. Allocates nothing. */
  def skyOfGround(x: Int, y: Int): String = {
    if (inPlay(x, y)) return background
    val west = playX0 - x; val east = x - (playX1 - 1); val north = playY0 - y; val south = y - (playY1 - 1)
    var side = 0; var most = west
    if (east > most) { side = 1; most = east }
    if (north > most) { side = 2; most = north }
    if (south > most) { side = 3; most = south }
    var i = 0
    while (i < gateArray.length) {
      if (gateSide(i) == side && gateArray(i).sky != null) return gateArray(i).sky
      i += 1
    }
    background
  }

  /** How much of what is at (x, y) is the zone's across gate `i`: none [[Gate.BlendCells]] or more
    * from the border that gate is a door through, rising evenly to a half on the border itself, where
    * the zone across takes over with its own half. The ground is laid to the same share
    * (scripts/generate_realm.py, `Block.theme`), and the light follows it (client/render/CLAUDE.md,
    * *Grading*). Allocates nothing: the renderer asks every frame. */
  def skyShare(i: Int, x: Double, y: Double): Float = {
    val d = gateSide(i) match {
      case 0 => x - playX0
      case 1 => playX1 - 1 - x
      case 2 => y - playY0
      case 3 => playY1 - 1 - y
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

  /** Every cell's tile by its id, a byte a cell, row by row (cell (x, y) at `y * width + x`; an id past 127
    * a negative byte, read back with `& 0xFF`): made anew each time it is asked for, for whoever is about to
    * look at every cell of the map and its neighbours (the client's tables of a map: `Cliffs.levels`,
    * `GroundEdges.layers`). A tile asked its id is a call that can't be inlined, there being a hundred and
    * more kinds of tile, and asked once a cell here it needn't be asked again for each of a cell's eight
    * neighbours: nine million cells, in a zone of the MMO's world. */
  def tileIds(): Array[Byte] = {
    val out = new Array[Byte](width * height)
    var y = 0
    while (y < height) {
      val row = tiles(y)
      val base = y * width
      var x = 0
      while (x < width) { out(base + x) = row(x).id.toByte; x += 1 }
      y += 1
    }
    out
  }

  def getTile(x: Int, y: Int): Tile = {
    if (x >= 0 && x < width && y >= 0 && y < height) {
      tiles(y)(x)
    } else {
      Tile.Wall // Out of bounds is treated as wall
    }
  }

  /** The terrain alone, with no divider standing over it: ground of the map's that the game is
    * played on ([[inPlay]]: none of a zone's apron is, whatever its tiles). */
  def isTileWalkable(x: Int, y: Int): Boolean = inPlay(x, y) && getTile(x, y).walkable

  /** Does the terrain at (x, y) stop a projectile ([[Tile.stopsProjectiles]]: all of it nobody
    * can walk on but water)? Off the map it does, and on a zone's apron. The divider is not terrain:
    * it stops shots on its own line, and stops the ones that fly over walls as surely as the rest
    * ([[TeamDivider]], ProjectileManager). */
  def stopsProjectile(x: Int, y: Int): Boolean = !inPlay(x, y) || getTile(x, y).stopsProjectiles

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
      changes.synchronized {
        if (changedCells == null) changedCells = new Array[Int](WorldData.ChangesKept)
        changedCells(changeCount & (WorldData.ChangesKept - 1)) = y * width + x
        changeCount += 1
      }
      true
    } else {
      false
    }
  }

  // Every tile changed through setTile, in the order they were: how many, and the cells of the newest
  // WorldData.ChangesKept of them (made at the first: most maps never change)
  private val changes = new Object
  @volatile private var changeCount = 0
  private var changedCells: Array[Int] = _

  /** How many times a tile of the map has been changed through [[setTile]] (a fence put down, or put back)
    * since the map was made. **Whoever keeps something worked out of the tiles up to date asks this, and then
    * [[tileChange]] for each change it hasn't taken in** (the client's ground tables, once a frame): one number
    * read, where a look at every cell on screen to see whether its tile was still the one read was a call a cell
    * every frame. A tile written straight into [[tiles]] is no change to anyone who asks here. Any thread. */
  def tileChanges: Int = changeCount

  /** The cell change number `n` was made to (the first is 0), as `y * width + x`; -1 for one older than the
    * newest [[WorldData.ChangesKept]], which are all that are kept, or one not made yet. Any thread. */
  def tileChange(n: Int): Int = changes.synchronized {
    if (n < 0 || n >= changeCount || changeCount - n > WorldData.ChangesKept) -1
    else changedCells(n & (WorldData.ChangesKept - 1))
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

  /**
   * A cell anyone can walk on that `accept` allows, `apart` cells or more from every one of (ox, oy), each
   * such cell as likely as any other; null if the map has none. Cells are drawn at random first, which finds
   * one at once wherever a fair share of the map will do, whatever the map's size; only where few will (a map
   * crowded for the distance, or `accept` a corner of it) is every cell looked at, counted and then the one
   * drawn found, with nothing made for any of them. Every cell used to be looked at every time and a
   * `Position` made for each that would do, on whatever thread asked: nine million of them in a zone four
   * times as wide.
   */
  private def openCellApart(ox: Array[Int], oy: Array[Int], apart: Int, accept: (Int, Int) => Boolean): Position = {
    val apartSq = apart.toLong * apart
    def does(x: Int, y: Int): Boolean = {
      if (!isWalkable(x, y) || !accept(x, y)) return false
      var k = 0
      while (k < ox.length) {
        val dx = (x - ox(k)).toLong
        val dy = (y - oy(k)).toLong
        if (dx * dx + dy * dy < apartSq) return false
        k += 1
      }
      true
    }
    var tries = 0
    while (tries < WorldData.SpawnDraws) {
      val x = scala.util.Random.nextInt(width)
      val y = scala.util.Random.nextInt(height)
      if (does(x, y)) return new Position(x, y)
      tries += 1
    }
    var count = 0
    var y = 0
    while (y < height) {
      var x = 0
      while (x < width) { if (does(x, y)) count += 1; x += 1 }
      y += 1
    }
    if (count == 0) return null
    var pick = scala.util.Random.nextInt(count)
    y = 0
    while (y < height) {
      var x = 0
      while (x < width) {
        if (does(x, y)) { if (pick == 0) return new Position(x, y); pick -= 1 }
        x += 1
      }
      y += 1
    }
    null
  }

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

    // No predefined spawn point works: a walkable cell `accept` allows, far from the others, any of them as
    // likely as any other; and on a map too small for the full distance, at half of it, a quarter, five
    // cells, one
    val n = occupied.size
    val ox = new Array[Int](n)
    val oy = new Array[Int](n)
    var i = 0
    occupied.foreach { case (x, y) => ox(i) = x; oy(i) = y; i += 1 }
    var tier = 0
    while (tier < WorldData.SpawnDistances.length) {
      val found = openCellApart(ox, oy, WorldData.SpawnDistances(tier), accept)
      if (found != null) return found
      tier += 1
    }

    // Nowhere in the half it was asked for: anywhere at all, rather than the middle of the map
    if (accept ne anyCell) return getValidSpawnPoint(occupied)

    // Last resort
    new Position(width / 2, height / 2)
  }
}

object WorldData {
  /** A slot of what someone keeps with a map ([[WorldData.kept]]): theirs to lock while they fill it. */
  final class Kept { var value: AnyRef = _ }

  /** How many of a map's newest changes of tile are kept by cell ([[WorldData.tileChange]]; a power of two).
    * Whoever falls further behind than this reads the whole map again: a zone's fences in sight are a few
    * dozen, put back and told again as we come and go. */
  final val ChangesKept = 4096

  /** How far from everyone a life begins where no spawn point will do ([[WorldData.getValidSpawnPoint]]): fifty
    * cells, and on a map with nowhere that far from everyone half of it, a quarter, five cells, one. */
  private val SpawnDistances: Array[Int] = Array(50, 25, 12, 5, 1)
  /** How many cells are drawn at random for such a place before every cell of the map is looked at. */
  private val SpawnDraws = 64

  def createEmpty(width: Int, height: Int): WorldData = {
    val tiles: Array[Array[Tile]] = Array.fill(height, width)(Tile.Grass)
    new WorldData("Empty World", width, height, tiles, Seq(new Position(width / 2, height / 2)))
  }
}
