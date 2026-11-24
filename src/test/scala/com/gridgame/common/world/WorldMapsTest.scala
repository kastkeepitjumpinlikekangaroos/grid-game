package com.gridgame.common.world

import com.gridgame.common.Constants
import com.gridgame.common.WorldRegistry
import com.gridgame.common.model.{Gate, Position, TeamDivider, Tile, WorldData}
import org.junit.Assert._
import org.junit.Test

import scala.collection.mutable

/**
 * The maps a lobby can pick. The server spawns players on a map's spawn points and the client
 * draws it from the same file, so a spawn point in a wall, or ground no one can walk to from
 * the rest, is a player who can't play.
 */
class WorldMapsTest {
  private val worlds: Seq[(String, WorldData)] =
    (0 until WorldRegistry.size).map { i =>
      val f = WorldRegistry.getFilename(i)
      f -> WorldLoader.load("worlds/" + f)
    }

  @Test def everyRegisteredMapLoads(): Unit = {
    assertTrue(worlds.nonEmpty)
    for ((f, w) <- worlds) {
      assertTrue(f, w.width > 0 && w.height > 0)
      assertTrue(s"$f fits the grid positions can address", w.width <= Constants.MAX_WORLD_SIZE && w.height <= Constants.MAX_WORLD_SIZE)
      assertTrue(f, w.name.nonEmpty)
    }
  }

  @Test def everySpawnPointIsOpenGround(): Unit = {
    for ((f, w) <- worlds) {
      assertTrue(s"$f has spawn points", w.spawnPoints.nonEmpty)
      for (sp <- w.spawnPoints) assertTrue(s"$f $sp", w.isWalkable(sp))
    }
  }

  @Test def allOpenGroundIsOneRegion(): Unit = {
    // A walkable pocket nobody can reach is somewhere a spawn, a respawn or an item can strand you
    for ((f, w) <- worlds) assertOneRegion(f, w)
  }

  private def assertOneRegion(f: String, w: WorldData): Unit = {
    val start = w.spawnPoints.head
    val seen = Array.ofDim[Boolean](w.height, w.width)
    seen(start.getY)(start.getX) = true
    var reached = 1
    val queue = mutable.Queue((start.getX, start.getY))
    while (queue.nonEmpty) {
      val (x, y) = queue.dequeue()
      for ((nx, ny) <- Seq((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1))
           if w.isWalkable(nx, ny) && !seen(ny)(nx)) {
        seen(ny)(nx) = true
        reached += 1
        queue.enqueue((nx, ny))
      }
    }
    val walkable = (for (y <- 0 until w.height; x <- 0 until w.width if w.isWalkable(x, y)) yield 1).sum
    assertEquals(s"$f: open cells reachable from the first spawn", walkable, reached)
  }

  // ── The MMO's world (design/mmo.md): no lobby's map, but held to the same rules ──

  private lazy val realm: WorldData = WorldLoader.load("worlds/" + WorldRegistry.MmoWorld)

  @Test def theMmoWorldIsNineRegionsRoundItsHub(): Unit = {
    assertTrue("it fits the grid positions can address", realm.width <= Constants.MAX_WORLD_SIZE && realm.height <= Constants.MAX_WORLD_SIZE)
    assertEquals("one region a theme, each graded as that theme's maps are",
      Map("The Tundra" -> "snow", "The Wildwood" -> "sky", "The Archipelago" -> "sea",
        "The Necropolis" -> "night", "The Citadel" -> "sky", "The Colony" -> "space",
        "The Cinderlands" -> "volcano", "The Dunes" -> "desert", "The Acropolis" -> "sky"),
      realm.regions.map(r => r.name -> r.background).toMap)
    assertEquals("everyone arrives in the Citadel", Seq("The Citadel"), realm.regions.filter(_.hub).map(_.name))
    assertEquals(realm.regions.find(_.hub).get, realm.hub)
    for (a <- realm.regions; b <- realm.regions if a ne b)
      assertTrue(s"${a.name} and ${b.name} have wilderness between them", Math.hypot(a.x - b.x, a.y - b.y) > a.radius + b.radius + 40)
    for (r <- realm.regions) {
      assertTrue(s"${r.name} is in the world",
        r.x - r.radius >= 0 && r.y - r.radius >= 0 && r.x + r.radius < realm.width && r.y + r.radius < realm.height)
      // somewhere to arrive or come back to life in, on ground in the region and no other
      val inside = realm.spawnPoints.filter(p => r.contains(p.getX, p.getY))
      assertTrue(s"${r.name} has spawn points", inside.size >= 8)
      for (p <- inside) assertEquals(s"$p", r, realm.regionAt(p.getX, p.getY))
      assertEquals(s"${r.name}'s middle is its own", r.background, realm.backgroundAt(r.x, r.y))
    }
    assertTrue("every spawn point is in a region", realm.spawnPoints.forall(p => realm.regionAt(p.getX, p.getY) != null))
  }

  @Test def theMmoWorldsSpawnPointsAreOpenGroundAndAllOfItIsOneRegion(): Unit = {
    for (sp <- realm.spawnPoints) assertTrue(s"$sp", realm.isWalkable(sp))
    assertOneRegion(WorldRegistry.MmoWorld, realm)
  }

  @Test def theMmoWorldHasRoomToWalkAndToFight(): Unit = {
    val problems = MapRoom.problems(realm)
    assertEquals(problems.mkString("; "), Nil, problems)
  }

  @Test def theMmoWorldIsNoMapALobbyCanPick(): Unit =
    assertFalse((0 until WorldRegistry.size).map(WorldRegistry.getFilename).contains(WorldRegistry.MmoWorld))

  // ── The MMO's world cut into zones (design/mmo.md, *The world*): each the block of the grid a region
  // stands in, a map of its own, held to every map's rules and to its gates' and borders' ──

  private lazy val zones: Map[String, WorldData] =
    WorldRegistry.MmoZones.map(z => z -> WorldLoader.load("worlds/" + WorldRegistry.mmoZoneFile(z))).toMap

  @Test def theZonesAreTheNineRegionsEachAMapOfItsOwn(): Unit = {
    val files = new java.io.File("worlds/realm").list().filter(_.endsWith(".json")).map(_.stripSuffix(".json")).toSet
    assertEquals("every zone listed has a map, and every map there is a zone", WorldRegistry.MmoZones.toSet, files)
    assertEquals(realm.regions.map(_.name).toSet, zones.values.map(_.name).toSet)
    for ((z, w) <- zones) {
      assertTrue(s"$z fits the grid positions can address", w.width <= Constants.MAX_WORLD_SIZE && w.height <= Constants.MAX_WORLD_SIZE)
      assertTrue(s"$z is a block of the world, 480-510 cells a side", Seq(w.width, w.height).forall(n => n >= 480 && n <= 510))
      // its wilds are the greater part of it: the region's disc is under a quarter of the zone
      assertTrue(s"$z is mostly wilds", Math.PI * w.regions.head.radius * w.regions.head.radius < 0.25 * w.width * w.height)
      assertEquals(s"$z: one region, its own", Seq(w.name), w.regions.map(_.name))
      val r = w.regions.head
      val inTheWorld = realm.regions.find(_.name == r.name).get
      assertEquals(s"$z's region is the world's", (inTheWorld.background, inTheWorld.radius, inTheWorld.hub), (r.background, r.radius, r.hub))
      assertEquals(s"$z: its sky is its region's", r.background, w.background)
      assertTrue(s"$z has spawn points", w.spawnPoints.size >= 8)
      for (p <- w.spawnPoints) {
        assertTrue(s"$z $p", w.isWalkable(p))
        assertEquals(s"$z $p is in its region", r, w.regionAt(p.getX, p.getY))
      }
    }
    assertEquals("everyone arrives in the Citadel's", Seq(WorldRegistry.MmoHubZone), zones.collect { case (z, w) if w.hub != null => z }.toSeq)
  }

  @Test def eachZoneIsCutFromTheWorldCellForCell(): Unit = {
    // The world played until crossing lands is the_realm.json; its zones are cut from it on the lines
    // between its blocks, so the two can't part: made by one run of scripts/generate_realm.py
    for ((z, w) <- zones) {
      val r = w.regions.head
      val inTheWorld = realm.regions.find(_.name == r.name).get
      val (ox, oy) = (inTheWorld.x - r.x, inTheWorld.y - r.y)
      for (y <- 0 until w.height; x <- 0 until w.width)
        if (w.getTile(x, y) ne realm.getTile(ox + x, oy + y)) fail(s"$z ($x,$y) is ${w.getTile(x, y).name}, the world's ${realm.getTile(ox + x, oy + y).name}")
      assertEquals(s"$z: the world's spawn points in its block, and no others",
        realm.spawnPoints.map(p => (p.getX - ox, p.getY - oy)).filter { case (x, y) => x >= 0 && y >= 0 && x < w.width && y < w.height }.toSet,
        w.spawnPoints.map(p => (p.getX, p.getY)).toSet)
    }
  }

  @Test def everyZoneHasRoomToWalkAndToFightAndAllOfItIsOneRegion(): Unit = {
    for ((z, w) <- zones) {
      assertEquals(s"$z: ${MapRoom.problems(w).mkString("; ")}", Nil, MapRoom.problems(w))
      assertOneRegion(z, w)
    }
  }

  @Test def everyGateIsOnOpenGroundWithItsPairInTheZoneItNames(): Unit = {
    for ((z, w) <- zones) {
      val problems = ZoneBorders.gateProblems(w) ++ ZoneBorders.pairProblems(z, w, zones)
      assertEquals(s"$z: ${problems.mkString("; ")}", Nil, problems)
    }
    // a road between every two regions side by side on the grid, and a gate at each end of it
    assertEquals("twelve pairs", 24, zones.values.map(_.gates.size).sum)
  }

  @Test def aZonesWildsTurnIntoTheNextZonesTowardItsBorder(): Unit = {
    // Nobody steps through a gate from one world into another: from Gate.BlendCells off a border,
    // patches of the next zone's ground come in among a zone's own, until the two are half and half
    // on the border, and each gate names the sky across for the light to follow (design/mmo.md, *The
    // world*). Counted where a ground is one zone's alone: snow, the graveyard's grass, scorched rock
    // and deep sand are laid by no other zone's wilds.
    val ground = Map("tundra" -> Tile.Snow, "necropolis" -> Tile.DeadGrass, "cinderlands" -> Tile.Cinder, "dunes" -> Tile.Dune)
    var counted = 0
    for ((z, w) <- zones; g <- w.gates) {
      assertEquals(s"$z's ${g.name} gate names the sky across", zones(g.to).background, g.sky)
      for (theirs <- ground.get(g.to)) {
        // the cells from `from` to `to` in from the border the gate is in, along the middle half of it
        def share(from: Int, to: Int): Double = {
          var of = 0; var all = 0
          for (d <- from until to; t <- (if (g.name == "east" || g.name == "west") w.height else w.width) / 4 until
              (if (g.name == "east" || g.name == "west") w.height else w.width) * 3 / 4) {
            val (x, y) = g.name match {
              case "west" => (d, t); case "east" => (w.width - 1 - d, t)
              case "north" => (t, d); case _ => (t, w.height - 1 - d)
            }
            if (w.regionAt(x, y) == null && w.getTile(x, y).walkable) { all += 1; if (w.getTile(x, y) eq theirs) of += 1 }
          }
          if (all == 0) 0.0 else of.toDouble / all
        }
        val (near, mid, far) = (share(8, 30), share(50, 75), share(Gate.BlendCells + 25, Gate.BlendCells + 45))
        assertTrue(s"$z by its ${g.name} border is a good part ${g.to}'s ground: $near", near > 0.2 && near < 0.8)
        assertTrue(s"$z: less of it further in ($near, then $mid)", mid > 0.0 && mid < near)
        assertEquals(s"$z: none of it past where the two meet", 0.0, far, 0.0)
        counted += 1
      }
    }
    assertEquals("the gates into the Tundra, the Necropolis, the Cinderlands and the Dunes", 10, counted)
  }

  @Test def theBorderIsUnbrokenButAtItsGates(): Unit = {
    for ((z, w) <- zones) {
      val problems = ZoneBorders.borderProblems(w)
      assertEquals(s"$z: ${problems.mkString("; ")}", Nil, problems)
    }
  }

  // The zones' rules, each broken by hand on a copy of the Citadel's zone (its four gates, and a
  // border of trees and hedges on every side)

  private lazy val citadel = zones(WorldRegistry.MmoHubZone)

  private def copyOf(w: WorldData, gates: Seq[Gate] = null)(change: Array[Array[Tile]] => Unit): WorldData = {
    val tiles = w.tiles.map(_.clone())
    change(tiles)
    new WorldData(w.name, w.width, w.height, tiles, w.spawnPoints, w.background, w.regions, if (gates == null) w.gates else gates)
  }

  /** A cell of the Citadel's ground a short way in from its east edge, away from its gate, and the
    * cells from there to the edge. */
  private def toTheEastEdge: Seq[(Int, Int)] = {
    val w = citadel
    val east = w.gate("east")
    val y = (0 until w.height).find(y => Math.abs(y - east.padY) > 40 && w.isWalkable(w.width - 20, y)).get
    (w.width - 20 until w.width).map(x => (x, y))
  }

  @Test def aWayWalkedThroughTheBorderIsFound(): Unit = {
    val holed = copyOf(citadel)(t => toTheEastEdge.foreach { case (x, y) => t(y)(x) = Tile.Grass })
    assertTrue(ZoneBorders.borderProblems(holed).mkString("; "), ZoneBorders.borderProblems(holed).exists(_.contains("walked")))
  }

  @Test def aShotThroughTheBorderIsFoundWhereNobodyWalks(): Unit = {
    // water in the border: nobody walks it, and a shot flies over it to the edge
    val watered = copyOf(citadel)(t => toTheEastEdge.foreach { case (x, y) => if (!t(y)(x).walkable) t(y)(x) = Tile.Water })
    val problems = ZoneBorders.borderProblems(watered)
    assertFalse(problems.mkString("; "), problems.exists(_.contains("walked")))
    assertTrue(problems.mkString("; "), problems.exists(_.contains("shot")))
    // and a corner between two blocks of the border is a way through for a shot
    val (x0, y0) = toTheEastEdge.find { case (x, y) => !citadel.isWalkable(x, y) }.get
    val stair = copyOf(citadel) { t =>
      for ((x, y) <- toTheEastEdge if x >= x0) t(y)(x) = if ((x - x0) % 2 == 0) Tile.Water else Tile.Wall
      for ((x, y) <- toTheEastEdge if x >= x0) t(y + 1)(x) = if ((x - x0) % 2 == 0) Tile.Wall else Tile.Water
    }
    assertTrue(ZoneBorders.borderProblems(stair).mkString("; "), ZoneBorders.borderProblems(stair).exists(_.contains("shot")))
  }

  @Test def aPadOffOpenGroundOrOffTheEdgeIsFound(): Unit = {
    val east = citadel.gate("east")
    def moved(g: Gate): WorldData = copyOf(citadel, citadel.gates.map(o => if (o.name == "east") g else o))(_ => ())
    assertTrue(ZoneBorders.gateProblems(moved(east.copy(padY = east.padY + 10))).exists(_.contains("open ground")))
    assertTrue(ZoneBorders.gateProblems(moved(east.copy(padX = east.padX - 2))).exists(_.contains("edge")))
    assertTrue(ZoneBorders.gateProblems(moved(east.copy(arriveX = east.padX + 1))).exists(_.contains("arrival")))
    // and a pad that leaves the border closed off: walked onto from nowhere
    val walled = copyOf(citadel)(t => for (y <- east.padY until east.padY + east.padHeight) t(y)(east.padX - 1) = Tile.Wall)
    assertTrue(ZoneBorders.borderProblems(walled).mkString("; "), ZoneBorders.borderProblems(walled).exists(_.contains("walked onto")))
  }

  @Test def aGateThatLeadsNowhereOrNotBackIsFound(): Unit = {
    val east = citadel.gate("east")
    def leading(g: Gate): List[String] =
      ZoneBorders.pairProblems(WorldRegistry.MmoHubZone, copyOf(citadel, citadel.gates.map(o => if (o.name == "east") g else o))(_ => ()), zones)
    assertTrue(leading(east.copy(to = "atlantis")).exists(_.contains("isn't a zone")))
    assertTrue(leading(east.copy(toGate = "east")).exists(_.contains("no gate")))
    assertTrue(leading(east.copy(to = "dunes", toGate = "north")).exists(_.contains("not back")))
    assertTrue(leading(east.copy(padY = east.padY + 2)).exists(_.contains("across the line")))
    assertEquals(Nil, leading(east))
  }

  @Test def bothTeamsHaveSpawnPointsInTheirOwnHalf(): Unit = {
    // A Teams match spawns each team in its own half of the map (TeamDivider)
    for ((f, w) <- worlds) {
      val sides = w.spawnPoints.map(p => TeamDivider.sideOf(w, p.getX, p.getY))
      assertTrue(s"$f: team 1's half", sides.contains(-1))
      assertTrue(s"$f: team 2's half", sides.contains(1))
    }
  }

  @Test def theGeneratedMapsAreMirrorImagesAcrossTheDivider(): Unit = {
    // scripts/generate_maps.py builds its maps symmetric about the divider's line, so a Teams match
    // on one is the same match from either side. (The four space maps predate it: they are centred
    // half a cell off the line.)
    val older = Set("the_cell.json", "the_hive.json", "the_nexus.json", "the_colony.json")
    assertEquals("the generated maps", 15, worlds.count(w => !older(w._1)))
    for ((f, w) <- worlds if !older(f)) {
      val line = TeamDivider.line(w)
      for (y <- 0 until w.height; x <- 0 until w.width if 2 * line - x < w.width)
        assertSame(s"$f ($x,$y)", w.getTile(x, y), w.getTile(2 * line - x, y))
      val sides = w.spawnPoints.map(p => TeamDivider.sideOf(w, p.getX, p.getY))
      assertEquals(s"$f: as many spawn points each side", sides.count(_ < 0), sides.count(_ > 0))
      assertFalse(s"$f: none on the line", sides.contains(0))
    }
  }

  // -- room to walk and to fight ------------------------------------------------------------

  @Test def everyMapHasRoomToWalkAndToFight(): Unit = {
    // One key walks a diagonal of the grid, a diagonal step goes between two open cells only, and a
    // blocked one slides along whichever side is open: a gap one cell wide is slid straight past,
    // and a bridge three wide leaves nowhere to step aside from a shot. The Archipelago's
    // boardwalks were three cells wide and two round its rings, the Graveyard's vaults had gates
    // of one cell, the space maps' spawn pods doors of one, and every wood was trees a cell apart
    // (scripts/map_audit.py measures the same and draws it; generate_maps.py builds to it).
    for ((f, w) <- worlds) assertEquals(s"$f: ${MapRoom.problems(w).mkString("; ")}", Nil, MapRoom.problems(w))
  }

  /** A walled room 24 cells square inside, with whatever `rows` put in it ('#' wall, anything else
    * floor), its top-left cell at the room's top-left. */
  private def room(rows: String*): WorldData = {
    val n = 26
    val tiles = Array.tabulate[Tile](n, n) { (y, x) =>
      val edge = x == 0 || y == 0 || x == n - 1 || y == n - 1
      val drawn = y - 1 >= 0 && y - 1 < rows.length && x - 1 >= 0 && x - 1 < rows(y - 1).length && rows(y - 1)(x - 1) == '#'
      if (edge || drawn) Tile.Wall else Tile.Grass
    }
    new WorldData("room", n, n, tiles, Seq(new Position(3, 3)))
  }

  /** A wall across the room on its tenth row, with a door of `door` cells in the middle of it. */
  private def walled(door: Int): WorldData = {
    val left = (24 - door) / 2
    room((Seq.fill(9)("") :+ ("#" * left + "." * door + "#" * (24 - left - door))): _*)
  }

  @Test def anOpenRoomHasRoom(): Unit = assertEquals(Nil, MapRoom.problems(room()))

  @Test def aDoorOfOneOrTwoCellsIsTight(): Unit = {
    for (door <- Seq(1, 2)) {
      val problems = MapRoom.problems(walled(door))
      assertTrue(s"a door of $door: $problems", problems.exists(_.contains("tight")))
    }
  }

  @Test def aDoorOfThreeOrFourCellsIntoHalfTheRoomIsAChoke(): Unit = {
    // Wide enough to walk through, too narrow to be the only way to somewhere of any size
    for (door <- Seq(3, 4)) {
      val problems = MapRoom.problems(walled(door))
      assertFalse(s"a door of $door is not tight: $problems", problems.exists(_.contains("tight")))
      assertTrue(s"a door of $door: $problems", problems.exists(_.contains("under 5")))
    }
  }

  @Test def aDoorOfFiveCellsIsAWayIn(): Unit = assertEquals(Nil, MapRoom.problems(walled(5)))

  @Test def aDoorOfThreeIntoAnAlcoveIsAllowed(): Unit = {
    // A spawn pod: five cells square inside, a door of three. Small enough to be an alcove
    val pod = room(
      "", "", "", "", "",
      "....#######",
      "....#.....#",
      "....#.....#",
      "....#.....#",
      "....#.....#",
      "....#.....#",
      "....##...##")
    assertEquals(Nil, MapRoom.problems(pod))
  }

  @Test def loneRocksFourCellsApartAreNotAGate(): Unit = {
    // A walk goes round either side of a rock: a row of them with three cells between is not a wall
    // with gates of three in it, and is not counted against the ways across a map
    val rocks = room((Seq.fill(9)("") :+ "...#...#...#...#...#...."): _*)
    assertEquals(Nil, MapRoom.problems(rocks))
    // ...but three in a row are the side of a way
    val walls = room((Seq.fill(9)("") :+ "###...###...###...###..."): _*)
    assertTrue(MapRoom.problems(walls).exists(_.contains("under 5")))
  }

  @Test def aSqueezeBetweenTwoCornersIsTight(): Unit = {
    // Two walls meeting corner to corner but for one cell: every cell either side has room round
    // it, and the way through is one diagonal step
    val rows = (0 until 24).map { y =>
      (0 until 24).map(x => if ((x + y == 23) && x != 11 && x != 12) '#' else '.').mkString
    }
    assertTrue(MapRoom.problems(room(rows: _*)).exists(_.contains("tight")))
  }

  @Test def displayNamesComeFromFileNames(): Unit = {
    assertEquals("The Cell", WorldRegistry.getDisplayName(0))
    assertEquals(WorldRegistry.getFilename(0), WorldRegistry.getFilename(-1))
    assertEquals(WorldRegistry.getFilename(0), WorldRegistry.getFilename(WorldRegistry.size))
    for (i <- 0 until WorldRegistry.size) assertEquals(i, WorldRegistry.getIndex(WorldRegistry.getFilename(i)))
  }
}

/**
 * Is there room to walk and to fight on a map? scripts/map_audit.py's rules, which generate_maps.py
 * builds every map to, measured here on the maps the game loads:
 *
 *  - no tight ground: every open cell is within a step of the map's spine, the cells with open
 *    ground all round them (3x3) joined to their neighbours on all eight sides. What is left
 *    out is a gap or a path one or two cells wide, and whatever lies behind one;
 *  - nothing of any size behind a choke: the same with 5x5 (a lane), counting no lone prop (cover
 *    of one or two cells: a rock to walk round), leaves no piece of ground bigger than an alcove.
 */
object MapRoom {
  val Room = 3
  val Lane = 5
  val Lone = 2
  val Alcove = 48

  def problems(w: WorldData): List[String] = {
    val walk = Array.tabulate(w.height, w.width)((y, x) => w.isTileWalkable(x, y))
    val out = List.newBuilder[String]

    val roomy = reach(walk, Room)
    val tight = for (y <- 0 until w.height; x <- 0 until w.width if walk(y)(x) && !roomy(y)(x)) yield (x, y)
    if (tight.nonEmpty) out += s"${tight.size} cells of tight ground (a gap or a path under $Room cells wide), e.g. ${tight.take(4).mkString(" ")}"

    // The lanes are measured with the lone props taken away
    val without = walk.map(_.clone())
    for (piece <- pieces(walk.map(_.map(!_)), diagonal = true) if piece.size <= Lone; (x, y) <- piece) without(y)(x) = true
    val lanes = reach(without, Lane)
    val off = Array.tabulate(w.height, w.width)((y, x) => walk(y)(x) && !lanes(y)(x))
    val cutOff = pieces(off, diagonal = false).filter(_.size > Alcove)
    if (cutOff.nonEmpty)
      out += s"${cutOff.map(_.size).sum} cells in ${cutOff.size} places are reached only by a way under $Lane cells wide, e.g. ${cutOff.take(4).map(_.head).mkString(" ")}"
    out.result()
  }

  /** The roomy ground: what a player keeping a 3x3 of open ground round them reaches. */
  def roomy(w: WorldData): Array[Array[Boolean]] = reach(Array.tabulate(w.height, w.width)((y, x) => w.isTileWalkable(x, y)), Room)

  /** What can be reached keeping n cells of open ground round oneself: every cell of the n x n
    * blocks of the biggest joined-up piece of the cells that have one. */
  private def reach(walk: Array[Array[Boolean]], n: Int): Array[Array[Boolean]] = {
    val h = walk.length
    val w = walk(0).length
    val k = n / 2
    val spine = Array.tabulate(h, w) { (y, x) =>
      y >= k && x >= k && y < h - k && x < w - k &&
        (-k to k).forall(oy => (-k to k).forall(ox => walk(y + oy)(x + ox)))
    }
    val out = Array.ofDim[Boolean](h, w)
    val all = pieces(spine, diagonal = true)
    if (all.nonEmpty) for ((x, y) <- all.maxBy(_.size); oy <- -k to k; ox <- -k to k) out(y + oy)(x + ox) = true
    out
  }

  /** The joined-up pieces of the cells that are set. */
  private def pieces(cells: Array[Array[Boolean]], diagonal: Boolean): Seq[Seq[(Int, Int)]] = {
    val h = cells.length
    val w = cells(0).length
    val seen = Array.ofDim[Boolean](h, w)
    val steps = Seq((1, 0), (-1, 0), (0, 1), (0, -1)) ++ (if (diagonal) Seq((1, 1), (1, -1), (-1, 1), (-1, -1)) else Nil)
    val out = Seq.newBuilder[Seq[(Int, Int)]]
    for (y0 <- 0 until h; x0 <- 0 until w if cells(y0)(x0) && !seen(y0)(x0)) {
      val piece = mutable.ArrayBuffer((x0, y0))
      seen(y0)(x0) = true
      var i = 0
      while (i < piece.size) {
        val (x, y) = piece(i)
        i += 1
        for ((ox, oy) <- steps) {
          val nx = x + ox
          val ny = y + oy
          if (nx >= 0 && ny >= 0 && nx < w && ny < h && cells(ny)(nx) && !seen(ny)(nx)) {
            seen(ny)(nx) = true
            piece += ((nx, ny))
          }
        }
      }
      out += piece.toSeq
    }
    out.result()
  }
}

/**
 * A zone of the MMO's world (worlds/realm/: scripts/generate_realm.py, whose map_audit.gate_problems
 * and pair_problems these are, measured here on the maps the game loads): its gates, and the border
 * round it.
 *
 *  - gates: every pad is open ground lying against one edge of the map; an arrival through it stands
 *    on open ground with a cell of it all round, clear of every pad, on the roomy ground, a few cells
 *    in from its pad
 *  - walked: a walk from the zone's ground leaves the map only by a pad, and gets onto every pad
 *  - shot: nothing flies from the zone's ground to an edge it shares with a neighbour (one a pad lies
 *    against) but through a pad: no line of cells a shot flies over (open ground, water, lava) joins
 *    them, even corner to corner. The sea at the world's edge is flown over, as it always was
 *  - paired: the gate it leads to leads back to it, its pad across the line from this one's
 */
object ZoneBorders {
  private val Facing = Map("east" -> "west", "west" -> "east", "north" -> "south", "south" -> "north")

  /** The edge of the map a gate's pad lies against, if it lies against exactly one. */
  def sideOf(g: Gate, w: WorldData): Option[String] = {
    val sides = Seq("west" -> (g.padX == 0), "east" -> (g.padX + g.padWidth == w.width),
      "north" -> (g.padY == 0), "south" -> (g.padY + g.padHeight == w.height)).collect { case (s, true) => s }
    if (sides.size == 1) Some(sides.head) else None
  }

  private def padCells(g: Gate): Seq[(Int, Int)] =
    for (y <- g.padY until g.padY + g.padHeight; x <- g.padX until g.padX + g.padWidth) yield (x, y)

  private def onMap(w: WorldData, x: Int, y: Int): Boolean = x >= 0 && y >= 0 && x < w.width && y < w.height

  def gateProblems(w: WorldData): List[String] = {
    val out = List.newBuilder[String]
    val roomy = MapRoom.roomy(w)
    if (w.gates.map(_.name).distinct.size != w.gates.size) out += "two gates of one name"
    for (g <- w.gates) {
      if (g.padWidth < 1 || g.padHeight < 1 || padCells(g).exists { case (x, y) => !onMap(w, x, y) || !w.isTileWalkable(x, y) })
        out += s"gate ${g.name}: its pad isn't all open ground on the map"
      else if (sideOf(g, w).isEmpty) out += s"gate ${g.name}: its pad doesn't lie against one edge of the map"
      val round = for (dy <- -1 to 1; dx <- -1 to 1) yield (g.arriveX + dx, g.arriveY + dy)
      if (round.exists { case (x, y) => !w.isTileWalkable(x, y) || w.gateAt(x, y) != null })
        out += s"gate ${g.name}: an arrival at (${g.arriveX},${g.arriveY}) has no open ground clear of the pads all round it"
      else if (!roomy(g.arriveY)(g.arriveX))
        out += s"gate ${g.name}: an arrival at (${g.arriveX},${g.arriveY}) stands off the roomy ground"
      else {
        val off = Math.max(Math.max(g.padX - g.arriveX, g.arriveX - (g.padX + g.padWidth - 1)),
          Math.max(g.padY - g.arriveY, g.arriveY - (g.padY + g.padHeight - 1)))
        if (off > 8) out += s"gate ${g.name}: an arrival at (${g.arriveX},${g.arriveY}) stands $off cells from its pad, more than a few"
      }
    }
    out.result()
  }

  def borderProblems(w: WorldData): List[String] = {
    if (w.gates.isEmpty) return Nil
    val out = List.newBuilder[String]
    def onPad(x: Int, y: Int): Boolean = w.gateAt(x, y) != null
    val from = w.spawnPoints.find(p => w.isTileWalkable(p.getX, p.getY) && !onPad(p.getX, p.getY))
    if (from.isEmpty) return List("no spawn point on open ground to walk from")
    val start = from.get
    // Walked: from the zone's ground, past no pad
    val walked = Array.ofDim[Boolean](w.height, w.width)
    val queue = mutable.Queue((start.getX, start.getY))
    walked(start.getY)(start.getX) = true
    while (queue.nonEmpty) {
      val (x, y) = queue.dequeue()
      for ((nx, ny) <- Seq((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1))
           if onMap(w, nx, ny) && !walked(ny)(nx) && w.isTileWalkable(nx, ny) && !onPad(nx, ny)) {
        walked(ny)(nx) = true
        queue.enqueue((nx, ny))
      }
    }
    def onEdge(x: Int, y: Int): Boolean = x == 0 || y == 0 || x == w.width - 1 || y == w.height - 1
    val leaks = for (y <- 0 until w.height; x <- 0 until w.width if walked(y)(x) && onEdge(x, y)) yield (x, y)
    if (leaks.nonEmpty) out += s"${leaks.size} cells of the map's edge are walked to past the pads, e.g. ${leaks.take(4).mkString(" ")}"
    for (g <- w.gates if !padCells(g).exists { case (x, y) =>
      Seq((1, 0), (-1, 0), (0, 1), (0, -1)).exists { case (dx, dy) => onMap(w, x + dx, y + dy) && walked(y + dy)(x + dx) } })
      out += s"gate ${g.name}: its pad can't be walked onto from the zone's ground"
    // Shot: from that ground, over whatever a shot flies over, corner to corner too, past no pad
    val cut = w.gates.flatMap(sideOf(_, w)).toSet
    def onCut(x: Int, y: Int): Boolean = (cut("west") && x == 0) || (cut("east") && x == w.width - 1) ||
      (cut("north") && y == 0) || (cut("south") && y == w.height - 1)
    val flown = walked.map(_.clone())
    for (y <- 0 until w.height; x <- 0 until w.width if walked(y)(x)) queue.enqueue((x, y))
    while (queue.nonEmpty) {
      val (x, y) = queue.dequeue()
      for (dy <- -1 to 1; dx <- -1 to 1) {
        val (nx, ny) = (x + dx, y + dy)
        if (onMap(w, nx, ny) && !flown(ny)(nx) && !w.stopsProjectile(nx, ny) && !onPad(nx, ny)) {
          flown(ny)(nx) = true
          queue.enqueue((nx, ny))
        }
      }
    }
    val shot = for (y <- 0 until w.height; x <- 0 until w.width if flown(y)(x) && onCut(x, y)) yield (x, y)
    if (shot.nonEmpty)
      out += s"${shot.size} cells of an edge the zone shares with a neighbour can be shot to past the pads, e.g. ${shot.take(4).mkString(" ")}"
    out.result()
  }

  def pairProblems(zone: String, w: WorldData, zones: Map[String, WorldData]): List[String] = {
    val out = List.newBuilder[String]
    for (g <- w.gates) zones.get(g.to) match {
      case None => out += s"gate ${g.name}: it leads to ${g.to}, which isn't a zone"
      case Some(there) =>
        val pair = there.gate(g.toGate)
        if (pair == null) out += s"gate ${g.name}: ${g.to} has no gate ${g.toGate}"
        else if (pair.to != zone || pair.toGate != g.name)
          out += s"gate ${g.name}: ${g.to}'s gate ${g.toGate} leads to ${pair.to}'s ${pair.toGate}, not back"
        else {
          val mine = sideOf(g, w)
          val across = mine match {
            case Some("east") | Some("west") => (g.padY, g.padHeight) == ((pair.padY, pair.padHeight))
            case Some(_) => (g.padX, g.padWidth) == ((pair.padX, pair.padWidth))
            case None => false
          }
          if (!across || sideOf(pair, there) != mine.map(Facing))
            out += s"gate ${g.name}: its pad isn't across the line from ${g.to}'s gate ${g.toGate}"
        }
    }
    out.result()
  }
}
