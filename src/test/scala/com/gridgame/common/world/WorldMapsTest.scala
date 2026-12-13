package com.gridgame.common.world

import com.gridgame.common.Constants
import com.gridgame.common.WorldRegistry
import com.gridgame.common.model.{Camp, CharacterDef, Chest, ChestSpot, Escort, Gate, Landmark, Mob, Npc, NpcDef, Position, Quest, QuestDef, Region, Shop, Tavern, TeamDivider, Tile, TileForm, WorldData}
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

  private def assertRoom(f: String, w: WorldData): Unit = {
    val problems = MapRoom.problems(w)
    assertEquals(s"$f: ${problems.mkString("; ")}", Nil, problems)
  }

  private def assertOneRegion(f: String, w: WorldData): Unit = {
    val open = Cells.of(w)((x, y) => w.isWalkable(x, y))
    val start = w.spawnPoints.head
    val seen = new Cells(w.width, w.height)
    seen.set(start.getY * w.width + start.getX) = true
    Cells.spread(seen, open, diagonal = false)
    assertEquals(s"$f: open cells reachable from the first spawn", open.count, seen.count)
  }

  // ── The MMO's world (design/mmo.md): no lobby's map, and no map at all: it is its zones side by side
  // (worlds/the_realm.json was all of it, until 2026-12-11; nothing played it), each held to the lobby
  // maps' rules and to a zone's own, below ──

  @Test def theMmoWorldIsARegionAZoneRoundItsHub(): Unit = {
    assertEquals("one region a theme, each graded as that theme's maps are",
      Map("The Tundra" -> "snow", "The Wildwood" -> "sky", "The Archipelago" -> "sea",
        "The Necropolis" -> "night", "The Citadel" -> "sky", "The Colony" -> "space",
        "The Cinderlands" -> "volcano", "The Dunes" -> "desert", "The Acropolis" -> "sky",
        "The Hollow" -> "dusk", "The Tangle" -> "jungle", "The Aerie" -> "clouds", "The Shogunate" -> "blossom",
        "The Metropolis" -> "cityscape", "The Arcanum" -> "arcane", "The Carnival" -> "carnival",
        "The Ironpeaks" -> "ironpeaks", "The Reef" -> "reef"),
      zones.values.flatMap(_.regions).map(r => r.name -> r.background).toMap)
    assertEquals("a zone's region is called what the registry calls the zone",
      WorldRegistry.MmoZones.map(WorldRegistry.mmoZoneTitle).toSet, zones.values.flatMap(_.regions).map(_.name).toSet)
    assertEquals("everyone arrives in the Citadel", Seq("The Citadel"), zones.values.flatMap(_.regions).filter(_.hub).map(_.name).toSeq)
    // where each region's middle is in the world's own cells (its zone's origin, and its place in its zone's map)
    val inTheWorld = for ((z, w) <- zones.toSeq; r <- w.regions) yield (r, origins(z)._1 + r.x, origins(z)._2 + r.y)
    for ((a, ax, ay) <- inTheWorld; (b, bx, by) <- inTheWorld if a ne b)
      assertTrue(s"${a.name} and ${b.name} have wilderness between them", Math.hypot(ax - bx, ay - by) > a.radius + b.radius + 40)
    for ((z, w) <- zones; r <- w.regions) {
      assertTrue(s"${r.name} is on its zone's own ground", w.inPlay(r.x - r.radius, r.y - r.radius) && w.inPlay(r.x + r.radius, r.y + r.radius))
      assertEquals(s"${r.name}'s middle is its own", r.background, w.backgroundAt(r.x, r.y))
    }
  }

  @Test def noZoneOfTheMmoWorldIsAMapALobbyCanPick(): Unit = {
    val lobbies = (0 until WorldRegistry.size).map(WorldRegistry.getFilename).toSet
    for (z <- WorldRegistry.MmoAllZones) assertFalse(z, lobbies.contains(WorldRegistry.mmoZoneFile(z)))
    assertFalse("the world's whole map went", new java.io.File("worlds/the_realm.json").exists())
  }

  // ── The MMO's world cut into zones (design/mmo.md, *The world*): each the block of the grid a region
  // stands in, a map of its own, held to every map's rules and to its gates' and borders' ──

  /** scripts/generate_realm.py's BLOCK, MARGIN and APRON: a zone's block of the world's grid, the sea's margin past
    * each side of it with no zone beyond, and how far its map goes on past each side with one. */
  private val Block = 2880
  private val Margin = 30
  private val Apron = 40

  private lazy val zones: Map[String, WorldData] =
    WorldRegistry.MmoZones.map(z => z -> WorldLoader.load("worlds/" + WorldRegistry.mmoZoneFile(z))).toMap

  /** The insides of the towns' buildings, a zone each (design/mmo.md, *Buildings*; scripts/generate_interiors.py). */
  private lazy val insides: Map[String, WorldData] =
    WorldRegistry.MmoInteriors.map(z => z -> WorldLoader.load("worlds/" + WorldRegistry.mmoZoneFile(z))).toMap

  @Test def theZonesAreTheNineRegionsEachAMapOfItsOwn(): Unit = {
    val files = new java.io.File("worlds/realm").list().filter(_.endsWith(".json")).map(_.stripSuffix(".json")).toSet
    assertEquals("every zone listed has a map (the insides of the towns' buildings among them), and every map there is a zone",
      WorldRegistry.MmoAllZones.toSet, files)
    assertEquals(WorldRegistry.MmoZones.map(WorldRegistry.mmoZoneTitle).toSet, zones.values.map(_.name).toSet)
    for ((z, w) <- zones) {
      assertTrue(s"$z fits the grid positions can address", w.width <= Constants.MAX_WORLD_SIZE && w.height <= Constants.MAX_WORLD_SIZE)
      // its own ground is a block of the world, 720 cells square, and the sea's margin (30 cells) on
      // each side with no zone past it (WorldRegistry.mmoNeighbour: the world's edge, whether the grid
      // ends there or the cell is empty); its map goes on past each border it shares with another zone,
      // an apron of that zone's ground to be seen and not stood on (WorldData.play;
      // scripts/generate_realm.py, APRON)
      val sides = Seq("west", "north", "east", "south")
      val beyond = sides.map(s => WorldRegistry.mmoNeighbour(z, s) != null)
      val aprons = Seq(w.playX, w.playY, w.width - w.playX - w.playWidth, w.height - w.playY - w.playHeight)
      assertEquals(s"$z's ground is a block of the world and the sea's margin where no zone is past it",
        (Block + Margin * Seq(beyond(0), beyond(2)).count(!_), Block + Margin * Seq(beyond(1), beyond(3)).count(!_)), (w.playWidth, w.playHeight))
      assertEquals(s"$z's apron is $Apron cells past each side with a zone past it, and none at the sea: $aprons",
        beyond.map(b => if (b) Apron else 0), aprons)
      assertEquals(s"$z has an apron past each of its gates' borders and no other", w.gates.count(!_.door), aprons.count(_ == Apron))
      var y = 0
      while (y < w.height) {
        var x = 0
        while (x < w.width) {
          if (!w.inPlay(x, y)) {
            if (w.isWalkable(x, y)) fail(s"$z ($x,$y) is on its apron and can be walked on")
            if (!w.stopsProjectile(x, y)) fail(s"$z ($x,$y) is on its apron and a shot flies over it")
          }
          x += 1
        }
        y += 1
      }
      // its wilds are the greater part of it: the region's disc is under a quarter of the zone
      assertTrue(s"$z is mostly wilds", Math.PI * w.regions.head.radius * w.regions.head.radius < 0.25 * w.playWidth * w.playHeight)
      assertEquals(s"$z: one region, its own", Seq(w.name), w.regions.map(_.name))
      val r = w.regions.head
      assertEquals(s"$z: its region is the hub, or isn't", z == WorldRegistry.MmoHubZone, r.hub)
      assertEquals(s"$z: its sky is its region's", r.background, w.background)
      assertTrue(s"$z has spawn points", w.spawnPoints.size >= 8)
      for (p <- w.spawnPoints) {
        assertTrue(s"$z $p", w.isWalkable(p))
        assertEquals(s"$z $p is in its region", r, w.regionAt(p.getX, p.getY))
      }
    }
    assertEquals("everyone arrives in the Citadel's", Seq(WorldRegistry.MmoHubZone), zones.collect { case (z, w) if w.hub != null => z }.toSeq)
  }

  /** Where each zone's map begins in the world's cells, as its file says (`origin`: WorldData.originX, originY):
    * what a cell of its map is, plus this, is in the world. */
  private lazy val origins: Map[String, (Int, Int)] = zones.map { case (z, w) => z -> ((w.originX, w.originY)) }

  /** A zone's own ground in the world's cells: x0, y0, x1, y1 (the last two past its end). */
  private def ownInTheWorld(z: String): (Int, Int, Int, Int) = {
    val (w, (ox, oy)) = (zones(z), origins(z))
    (ox + w.playX, oy + w.playY, ox + w.playX + w.playWidth, oy + w.playY + w.playHeight)
  }

  @Test def everyZoneLiesWhereTheGridSaysInTheWorld(): Unit = {
    // Each zone's file says where its map lies in the world (`origin`), and nothing else says where the
    // world's parts are now that no map is all of it: its own ground begins at its block's corner on the
    // registry's grid (the Tundra's block, cell (0, 0), a margin of sea in from nought, a block a cell from
    // there either way, so below nought west of it), or the sea's margin before that where no zone is past
    // that side. So two zones side by side share the line between them, and a gate's pad in one is across it
    // from its pair in the other (ZoneBorders.pairProblems, by the same origins)
    for (z <- WorldRegistry.MmoZones) {
      val (col, row) = WorldRegistry.mmoZoneCell(z)
      val (x0, y0, _, _) = ownInTheWorld(z)
      assertEquals(s"$z's own ground begins where its block does in the world, or the sea's margin before it",
        (Margin + col * Block - (if (WorldRegistry.mmoNeighbour(z, "west") == null) Margin else 0),
          Margin + row * Block - (if (WorldRegistry.mmoNeighbour(z, "north") == null) Margin else 0)), (x0, y0))
    }
  }

  @Test def twoZonesSideBySideAgree(): Unit = {
    // What a zone's map shows past its borders (its apron) is the ground of the zones beside it, and the two
    // can't part: every cell of a zone's apron is, cell for cell, the own ground of the zone that lies there
    // in the world (by their origins), and the deep sea where no zone does (an empty cell of the grid). One run
    // of scripts/generate_realm.py makes them all. Where two zones' margins of sea meet (each beside the same
    // empty cell of the grid, one along its side and one along the next: the cell's corner), each zone's own
    // map has its own, a third zone's apron shows the older zone's (the first in the registry's order), and
    // nobody walks there in either
    val names = WorldRegistry.MmoZones.toArray
    val own = names.map(ownInTheWorld)
    var compared = 0
    for (n <- names.indices) {
      val z = names(n)
      val w = zones(z)
      val (ox, oy) = origins(z)
      // Its own ground: nobody else's, but a corner of the sea's margin an older zone has too
      for (e <- 0 until n) {
        val ((x0, y0, x1, y1), (ex0, ey0, ex1, ey1)) = (own(n), own(e))
        val (tx, ty) = origins(names(e))
        for (wy <- Math.max(y0, ey0) until Math.min(y1, ey1); wx <- Math.max(x0, ex0) until Math.min(x1, ex1))
          if (w.isTileWalkable(wx - ox, wy - oy) || zones(names(e)).isTileWalkable(wx - tx, wy - ty))
            fail(s"$z (${wx - ox},${wy - oy}) is its own and ${names(e)}'s, and walked on")
      }
      // Its apron: the own ground of the zone that lies there (the first of them, where two do)
      var y = 0
      while (y < w.height) {
        var x = 0
        while (x < w.width) {
          if (!w.inPlay(x, y)) {
            val wx = ox + x
            val wy = oy + y
            var owner = -1
            var i = 0
            while (i < own.length && owner < 0) {
              val o = own(i)
              if (wx >= o._1 && wy >= o._2 && wx < o._3 && wy < o._4) owner = i
              i += 1
            }
            if (owner < 0) {
              if (w.getTile(x, y) ne Tile.DeepWater) fail(s"$z ($x,$y) is ${w.getTile(x, y).name} where no zone lies: the deep sea")
            } else {
              val (tx, ty) = origins(names(owner))
              val theirs = zones(names(owner)).getTile(wx - tx, wy - ty)
              if (w.getTile(x, y) ne theirs)
                fail(s"$z ($x,$y) is ${w.getTile(x, y).name} on its apron, and ${names(owner)}'s own (${wx - tx},${wy - ty}) there is ${theirs.name}")
              compared += 1
            }
          } else if (x == w.playX && y >= w.playY && y < w.playY + w.playHeight) x = w.playX + w.playWidth - 1   // (past its own ground)
          x += 1
        }
        y += 1
      }
    }
    // (an apron's depth past each side of each line between two zones, for a block's length and more)
    val lines = WorldRegistry.MmoZones.map(z => Seq("east", "south").count(WorldRegistry.mmoNeighbour(z, _) != null)).sum
    assertTrue(s"$compared cells of the zones' aprons held to the zones beside them", compared >= lines * 2 * Apron * Block)
  }

  @Test def everyZoneHasRoomToWalkAndToFightAndAllOfItIsOneRegion(): Unit = {
    for ((z, w) <- zones) {
      val problems = MapRoom.problems(w)
      assertEquals(s"$z: ${problems.mkString("; ")}", Nil, problems)
      assertOneRegion(z, w)
    }
  }

  @Test def everyGateIsOnOpenGroundWithItsPairInTheZoneItNames(): Unit = {
    for ((z, w) <- zones) {
      val problems = ZoneBorders.gateProblems(w) ++ ZoneBorders.pairProblems(z, w, zones, origins)
      assertEquals(s"$z: ${problems.mkString("; ")}", Nil, problems)
    }
    // a road between every two regions side by side on the grid, and a gate at each end of it
    val pairs = WorldRegistry.MmoZones.map(z => Seq("east", "south").count(WorldRegistry.mmoNeighbour(z, _) != null)).sum
    assertEquals("a gate at each end of every road between two zones side by side", 2 * pairs, zones.values.map(_.gates.count(!_.door)).sum)
  }

  @Test def everyTwoZonesSideBySideHaveAGateEachToTheOther(): Unit = {
    // The grid as the registry has it (WorldRegistry.mmoZoneCell, mmoNeighbour: what the way home is
    // found on, Escort.nextGate) is the grid the maps were made on: past each side of a zone with a
    // zone beside it is a gate of that side's name leading there, and no gate leads anywhere else
    for ((z, w) <- zones; side <- Seq("north", "east", "south", "west")) {
      val there = WorldRegistry.mmoNeighbour(z, side)
      val gate = w.gate(side)
      if (there == null) assertTrue(s"$z has no zone past its $side side, and no gate there", gate == null || gate.door)
      else {
        assertNotNull(s"$z has a gate on its $side side, to $there", gate)
        assertEquals(s"$z's $side gate leads to the zone past that side", there, gate.to)
      }
    }
  }

  @Test def aZonesWildsTurnIntoTheNextZonesTowardItsBorder(): Unit = {
    // Nobody steps through a gate from one world into another: from Gate.BlendCells off a border,
    // patches of the next zone's ground come in among a zone's own, until the two are half and half
    // on the border, and each gate names the sky across for the light to follow (design/mmo.md, *The
    // world*). Counted where a ground is one zone's alone: snow and ice, the graveyard's grass, scorched
    // rock and ash, deep sand, and the Hollow's autumn grass (each with the quiet variants of it its lands
    // are laid in) are laid by no zone beside theirs; nor the Aerie's grass in flower and its slate (the Tundra and
    // the Hollow lay grass only by their far borders, where the Wildwood's and the Tangle's comes in); nor the
    // Shogunate's fallen petals and moss (the Archipelago, beside it, lays neither: its grass, sand and shells are
    // everyone's), and its hot springs' gravel and old snow (the springs are the land the Metropolis, beside it to the
    // south, has nearest that border, and they lay neither petals nor moss; neither neighbour lays gravel or snow). The
    // Metropolis's own ground alone is asphalt, which its districts by its borders lay little of (the green belt's lawn
    // none, the stacks' deck in drifts), so too little of it comes over them to count and its borders aren't counted.
    // And the Arcanum's violet grass, the gloam, and its glimmer: the world's alone (its shards' rims come to twelve of
    // the layout's cells off both its borders, so it comes over the Metropolis's docks and the Acropolis's hills). And the
    // Carnival's trodden turf and the midway's sawdust: the world's alone (its back's rim comes to twelve of the layout's
    // cells off its border with the Metropolis, so they come over the reactor park's east blocks). And the Ironpeaks' slag,
    // the pine steeps' needles and the causeway's hexstone: the world's alone (its lowest terrace comes to twelve of the
    // layout's cells off its border with the Carnival, its middle one off its border with the Shogunate by its gate, so they
    // come over the Carnival's north arm and the Shogunate's shrine steps). The Ironpeaks lays no gravel, moss, petals or snow
    // anywhere, which are the Shogunate's by their border. And the Reef's seabed, its coral grit, its stranded weed and the
    // drowned city's mosaics: the world's alone (its north arm's tip comes to twelve of the layout's cells off its border with
    // the Carnival and its west arm's off its border with the Arcanum, so they come over the Carnival's south arm and the
    // Arcanum's marsh shard). The Reef lays none of the Carnival's turf or sawdust nor the Arcanum's gloam or glimmer, and
    // the Carnival's ghost train's yards, the land by that border, have turf trodden among their sidings for it to come in.
    val ground: Map[String, Set[Tile]] = Map(
      "tundra" -> Set(Tile.Snow, Tile.SnowDrift, Tile.Ice, Tile.CrackedIce),
      "necropolis" -> Set(Tile.DeadGrass, Tile.Rubble),
      "cinderlands" -> Set(Tile.Cinder, Tile.Scoria, Tile.Ash),
      "dunes" -> Set(Tile.Dune, Tile.Ripples),
      "hollow" -> Set(Tile.AutumnGrass, Tile.RedLeaves, Tile.Heather),
      "aerie" -> Set(Tile.Grass, Tile.TallGrass, Tile.Flowers, Tile.Slate),
      "shogunate" -> Set(Tile.Petals, Tile.Moss, Tile.Gravel, Tile.Snow),
      "arcanum" -> Set(Tile.Gloam, Tile.Glimmer),
      "carnival" -> Set(Tile.Turf, Tile.Sawdust),
      "ironpeaks" -> Set(Tile.Slag, Tile.Needles, Tile.Hexstone),
      "reef" -> Set(Tile.Seabed, Tile.CoralSand, Tile.Wrack, Tile.Mosaic))
    // what is built, not grown: no zone's ground in particular (a field's rows among it, the pumpkins' too)
    val built: Set[Tile] = Set(Tile.Stone, Tile.Cobblestone, Tile.Metal, Tile.GateFloor, Tile.Path, Tile.Planks, Tile.Circuit,
      Tile.Wheat, Tile.Furrows, Tile.Pumpkins, Tile.Paddy, Tile.RedPlanks)
    var counted = 0
    for ((z, w) <- zones; g <- w.gates if !g.door) {
      assertEquals(s"$z's ${g.name} gate names the sky across", zones(g.to).background, g.sky)
      for (theirs <- ground.get(g.to)) {
        // the zone's own ground from `from` to `to` cells in from the border the gate is in, all along it
        def share(from: Int, to: Int): Double = {
          var of = 0; var all = 0
          val along = if (g.name == "east" || g.name == "west") w.playHeight else w.playWidth
          for (d <- from until to; t <- 0 until along) {
            val (x, y) = g.name match {
              case "west" => (w.playX + d, w.playY + t); case "east" => (w.playX + w.playWidth - 1 - d, w.playY + t)
              case "north" => (w.playX + t, w.playY + d); case _ => (w.playX + t, w.playY + w.playHeight - 1 - d)
            }
            val tile = w.getTile(x, y)
            if (w.regionAt(x, y) == null && tile.walkable && !built(tile)) { all += 1; if (theirs(tile)) of += 1 }
          }
          if (all == 0) 0.0 else of.toDouble / all
        }
        // (a zone's ground stands back from its borders now, in a shape of its own with a range round
        // it: by a border there is the pass to its gate, paved, and whatever of its lobes comes that
        // near, so the strips are deep ones, and the share is of what ground there is)
        val (near, mid, far) = (share(8, 60), share(60, Gate.BlendCells), share(Gate.BlendCells + 25, Gate.BlendCells + 45))
        assertTrue(s"$z by its ${g.name} border is a good part ${g.to}'s ground: $near", near > 0.05 && near < 0.8)
        assertTrue(s"$z: no more of it further in ($near, then $mid)", mid > 0.0 && mid <= near)
        assertEquals(s"$z: none of it past where the two meet", 0.0, far, 0.0)
        counted += 1
      }
    }
    assertEquals("the gates into the Tundra, the Necropolis, the Cinderlands, the Dunes, the Hollow, the Aerie, the Shogunate, the Arcanum, the Carnival, the Ironpeaks and the Reef: one from each zone beside them",
      ground.keys.toSeq.map(z => Seq("north", "east", "south", "west").count(WorldRegistry.mmoNeighbour(z, _) != null)).sum, counted)
  }

  @Test def aZonesApronIsUnderTheSkyOfTheZoneWhoseGroundItIs(): Unit = {
    // What stands on a mountain's top asks it (Cliffs.crown): the zone's own sky on its own ground, and past each
    // border, on the apron, the sky its gate there names, the sky of the zone whose ground that is
    for ((z, w) <- zones) {
      assertEquals(z, w.background, w.skyOfGround(w.playX + w.playWidth / 2, w.playY + w.playHeight / 2))
      assertEquals(z, w.background, w.skyOfGround(w.playX, w.playY))
      for (g <- w.gates if !g.door) {
        val (x, y) = g.name match {
          case "west" => (w.playX - 10, g.padY); case "east" => (w.playX + w.playWidth + 9, g.padY)
          case "north" => (g.padX, w.playY - 10); case _ => (g.padX, w.playY + w.playHeight + 9)
        }
        assertEquals(s"$z past its ${g.name} border", g.sky, w.skyOfGround(x, y))
      }
    }
    assertEquals("the Shogunate's range seen from the Archipelago", "blossom", zones("archipelago").skyOfGround(
      zones("archipelago").playX + zones("archipelago").playWidth + 20, zones("archipelago").playY + 300))
  }

  @Test def theBorderIsUnbrokenButAtItsGates(): Unit = {
    for ((z, w) <- zones) {
      val problems = ZoneBorders.borderProblems(w)
      assertEquals(s"$z: ${problems.mkString("; ")}", Nil, problems)
    }
  }

  // ── Where each zone's mobs live (design/mmo.md, *Mobs*): its camps, held to scripts/map_audit.py's
  // camp_problems on the maps the game loads ──

  @Test def everyZoneHasCampsOfItsLandsOwnMobs(): Unit = {
    val kinds = for ((z, w) <- zones) yield {
      // scripts/generate_realm.py's CAMPS_FEWEST (the most a zone could have, sixty, went when a zone was made
      // four times as wide, 2026-12-11: how many is the rate's, below, and a zone has hundreds)
      assertTrue(s"$z has ${w.camps.size} camps", w.camps.size >= 16)
      // As thick on the ground as they were when a zone was a square with its region in the middle
      // (the owner's, 2026-11-26: bigger zones, the mobs no thinner and no thicker): 1.37 to 1.87
      // camps to every ten thousand cells of wilds that can be walked, by zone (CAMPS_PER_10K)
      val region = w.regions.head
      var wilds = 0
      for (y <- w.playY until w.playY + w.playHeight) {
        var x = w.playX
        while (x < w.playX + w.playWidth) { if (w.isWalkable(x, y) && !region.contains(x, y)) wilds += 1; x += 1 }
      }
      val thick = 10000.0 * w.camps.size / wilds
      assertTrue(f"$z has $thick%.3f camps to ten thousand cells of its wilds", thick >= 1.3 && thick <= 1.95)
      // Each says which of the zone's sub-areas it stands in, and every sub-area has some: a zone is
      // five lands (design/mmo.md, *The world*)...
      assertTrue(s"$z: every camp says which sub-area it is in", w.camps.forall(c => c.area != null && c.area.nonEmpty))
      val areas = w.camps.groupBy(_.area)
      assertTrue(s"$z's camps stand in five sub-areas, two or more in each: ${areas.map { case (a, cs) => a -> cs.size }}",
        areas.size == 5 && areas.values.forall(_.size >= 2))
      // ...and each land has a mob of its own (the owner's, 2026-11-26: different mobs in each
      // sub-area of each zone): one kind in all of a land's camps, as many to each, and no two
      // lands of the zone the same kind
      val ofLand = for ((area, camps) <- areas) yield {
        val named = camps.map(_.mob).distinct
        assertEquals(s"$z's $area has one kind of mob in all its camps: $named", 1, named.size)
        val kind = CharacterDef.mobNamed(named.head)
        assertNotNull(s"$z's $area names a mob there is: ${named.head}", kind)
        // Few of the ones that lumber to a camp, more of the ones that run
        val count = camps.map(_.count).distinct
        assertEquals(s"$z's $area has camps all one size: $count", 1, count.size)
        assertTrue(s"$z's $area: ${count.head} ${kind.displayName} to a camp",
          if (kind.moveSpeed < 0.6f) count.head >= 2 && count.head <= 3 else count.head >= 4 && count.head <= 5)
        kind
      }
      assertEquals(s"$z's five lands have five kinds of mob: ${ofLand.map(_.displayName)}", 5, ofLand.toSet.size)
      // Both kinds to fight in every zone: some that lumber, some that run
      assertTrue(s"$z has mobs that lumber and mobs that run", ofLand.exists(_.moveSpeed < 0.6f) && ofLand.exists(_.moveSpeed >= 0.6f))
      val problems = ZoneCamps.problems(w)
      assertEquals(s"$z: ${problems.mkString("; ")}", Nil, problems)
      // Out in its wilds: none in its region, where everyone arrives and comes back from a death
      for (c <- w.camps) assertNull(s"$z's camp at (${c.x},${c.y}) is in its region", w.regionAt(c.x, c.y))
      ofLand
    }
    assertEquals(WorldRegistry.MmoZones.size, kinds.size)
    // Every mob there is lives somewhere, and in one land of one zone
    assertEquals("a land for every mob, and every mob its own", CharacterDef.mobs.size, kinds.map(_.size).sum)
    assertEquals(CharacterDef.mobs.toSet, kinds.flatten.toSet)
  }

  // ── Where each zone's quest givers stand (design/mmo.md, *Quests*): held to scripts/map_audit.py's
  // npc_problems on the maps the game loads ──

  @Test def everyZoneHasItsQuestGiversInItsTownAndOutInItsWilds(): Unit = {
    val seen = for ((z, w) <- zones.toSeq) yield {
      val problems = ZoneNpcs.problems(w)
      assertEquals(s"$z: ${problems.mkString("; ")}", Nil, problems)
      assertEquals(s"$z has everyone whose zone it is, once each", NpcDef.in(z).map(_.key).sorted, w.npcs.map(_.npc.toLowerCase).sorted)
      val region = w.regions.head
      val (wild, town) = w.npcs.partition(_.inTheWilds)
      // (a zone whose ring of travellers isn't whole has none yet: Escort.ringless)
      val traveller = if (Escort.ringless(z)) 0 else 1
      assertEquals(s"$z: two in its town, and its traveller", 2 + traveller, town.size)
      assertEquals(s"$z: three out in its wilds", 3, wild.size)
      // Its traveller waits in its town, to be taken home (design/mmo.md, *Escorts*)
      val travellers = town.filter(n => QuestDef.givenBy(n.who).exists(_.isEscort))
      assertEquals(s"$z: its traveller waits in its town", traveller, travellers.size)
      assertFalse(s"$z: nobody out in its wilds is a traveller", wild.exists(n => QuestDef.givenBy(n.who).exists(_.isEscort)))
      // The zone's first giver straight in front of whatever is at the middle of its region as the game
      // draws it, so nothing built there hides them; the town's other in front of the middle too
      val first = w.npcs.head
      assertEquals(s"$z's first is its first giver", NpcDef.firstGiverOf(z), first.who)
      assertTrue(s"${first.who.name} stands before the middle of ${region.name}", first.x > region.x && first.x - region.x == first.y - region.y)
      for (n <- town) assertTrue(s"${n.who.name} stands in front of the middle of ${region.name}", n.x + n.y > region.x + region.y)
      // Someone out in the wilds has their quest's mob within reach: thirteen camps of it and more within 400
      // cells of every one of the forty-two (2026-12-12; four is what the audit holds a zone to)
      for (n <- wild) {
        val quest = QuestDef.givenBy(n.who).head
        val near = w.camps.count(c => CharacterDef.mobNamed(c.mob).id == quest.mob && Math.hypot(n.x - c.x, n.y - c.y) <= ZoneNpcs.CampsWithin)
        assertTrue(s"${n.who.name} of $z has $near camps of '${quest.title}' within ${ZoneNpcs.CampsWithin} cells", near >= ZoneNpcs.CampsNear)
      }
      for (n <- w.npcs) {
        // Their quest is for a mob that lives in this zone (in one of its lands), and for no more of it
        // than the zone has at once, so it waits on nothing coming back. (It was for most of them too, two
        // thirds and more, while a land held a dozen: a land of a zone four times as wide holds hundreds,
        // and is somewhere to hunt, not an errand sixteen times as long; the quests ask what they asked.
        // A traveller's is an escort, for no mob)
        val quest = QuestDef.givenBy(n.who).head
        if (!quest.isEscort) {
        val living = w.camps.filter(c => CharacterDef.mobNamed(c.mob).id == quest.mob)
        val many = living.map(_.count).sum
        assertTrue(s"'${quest.title}' is for a mob of $z's", many > 0)
        assertTrue(s"'${quest.title}' asks for ${quest.count} of the $many in $z", quest.count <= many)
        // Whoever is out in the wilds stands in the land their quest's mob lives in
        if (n.inTheWilds) assertEquals(s"${n.who.name} stands where their quest's mob lives", Seq(n.area), living.map(_.area).distinct)
        }
        // ...and whoever stands talking to anyone is outside every camp's leash (a mob sets upon nobody
        // further than that from its camp's middle) and the chest's guards', wherever it stands
        for (c <- w.camps)
          assertTrue(s"$z's camp at (${c.x},${c.y}) is out of reach of whoever talks to ${n.who.name}",
            Math.hypot(c.x - n.x, c.y - n.y) > Mob.LeashCells + Quest.TalkCells)
        for (c <- w.chestSpots)
          assertTrue(s"$z's spot for its chest at (${c.x},${c.y}) is out of reach of whoever talks to ${n.who.name}",
            Math.hypot(c.x - n.x, c.y - n.y) > Mob.LeashCells + Quest.TalkCells)
      }
      // The town's other asks for what lives in the land round the town: a camp of it is as near the
      // region's middle as any camp, give or take a few cells. (The one nearest alone was a coin toss:
      // a cell or two decided it in three zones, and the Hollow's coming put a Gargoyle of the
      // Necropolis's broken town at 167 cells from its middle and a Skeleton of the burial fields round it
      // at 168, four more by 181. Most of the nearest five isn't it either: the Archipelago's grass dunes
      // have the one nearest camp and the strand three of the next four.) In six zones of ten that tells
      // the land round the town from every other by 19 cells or more (asking for the first of the wilds'
      // three's mob instead, it failed at the Colony); in the Tundra, the Necropolis, the Citadel and the
      // Dunes two lands' camps lie within ten cells of the town's nearest, and it takes either.
      val second = QuestDef.givenBy(town(1).who).head
      def from(c: Camp) = Math.hypot(c.x - region.x, c.y - region.y)
      val nearestOfAny = w.camps.map(from).min
      val nearestOfItsMob = w.camps.filter(c => CharacterDef.mobNamed(c.mob).id == second.mob).map(from).minOption
      assertTrue(s"$z's ${town(1).who.name} asks for what lives nearest the town: ${CharacterDef.get(second.mob).displayName}'s " +
        s"nearest camp is $nearestOfItsMob cells off, the nearest of any $nearestOfAny",
        nearestOfItsMob.exists(_ <= nearestOfAny + 10.0))
      w.npcs.map(_.who)
    }
    // (but the shopkeepers, who stand in their shops: everyShopHasItsKeeperBehindItsCounter)
    assertEquals("everyone with a quest, each in their zone", NpcDef.all.filter(_.keeps == null).toSet, seen.flatten.toSet)
  }

  @Test def everyTravellersWayHomeIsThroughGatesTheZonesHave(): Unit = {
    // design/mmo.md, *Escorts*: the way home a traveller's tracker shows (Escort.nextGate, a gate at a
    // time) is a way through the zones' own gates, as many as Escort.gatesBetween says
    for (from <- WorldRegistry.MmoZones; to <- WorldRegistry.MmoZones) {
      var at = from
      var gates = 0
      while (at != to && gates <= WorldRegistry.MmoZones.size) {
        val side = Escort.nextGate(at, to)
        val gate = zones(at).gate(side)
        assertNotNull(s"$at has a $side gate, on the way from $from to $to", gate)
        at = gate.to
        gates += 1
      }
      assertEquals(s"$from to $to", to, at)
      assertEquals(s"$from to $to, gate by gate", Escort.gatesBetween(from, to), gates)
      assertNull(s"at $to, home", Escort.nextGate(to, to))
    }
  }

  @Test def noLobbysMapHasAnyoneStandingInIt(): Unit =
    for (i <- 0 until WorldRegistry.size)
      assertEquals(WorldRegistry.getFilename(i), Nil, WorldLoader.load("worlds/" + WorldRegistry.getFilename(i)).npcs)

  @Test def aQuestGiverWithNoRoomOrOutOfPlaceIsFound(): Unit = {
    val w = citadel
    val npc = w.npcs.head
    val wild = w.npcs.find(_.inTheWilds).get
    def at(n: Npc, change: Array[Array[Tile]] => Unit = _ => ()): WorldData = {
      val tiles = w.tiles.map(_.clone())
      change(tiles)
      new WorldData(w.name, w.width, w.height, tiles, w.spawnPoints, w.background, w.regions, w.gates, w.play, w.camps, Seq(n),
        w.chestSpots)
    }
    def found(world: WorldData, what: String): Unit = {
      val problems = ZoneNpcs.problems(world)
      assertTrue(s"'$what' in ${problems.mkString("; ")}", problems.exists(_.contains(what)))
    }
    assertEquals(Nil, ZoneNpcs.problems(at(npc)))
    assertEquals(Nil, ZoneNpcs.problems(at(wild)))
    // A wall two cells from them: not walked round, and half hidden
    found(at(npc, t => t(npc.y + 2)(npc.x - 2) = Tile.Wall), "open ground")
    found(at(wild, t => t(wild.y - 2)(wild.x + 2) = Tile.Wall), "open ground")
    // Standing on a spawn point's doorstep
    val spawn = w.spawnPoints.head
    found(at(npc.copy(x = spawn.getX + 1, y = spawn.getY)), "spawn point")
    // Someone of the town out in the wilds, where nobody would look for them
    val camp = w.camps.head
    found(at(npc.copy(x = camp.x, y = camp.y)), "middle of a region")
    // ...and someone of the wilds in the town
    found(at(wild.copy(x = npc.x, y = npc.y)), "in a region")
    // ...or in a land no camp of the zone's names
    found(at(wild.copy(area = "nowhere")), "no camp")
    // ...or a long walk from anything of their land to hunt: beside the camp of another land furthest from
    // every camp of their own
    val ownCamps = w.camps.filter(_.area == wild.area)
    val farOff = w.camps.filter(_.area != wild.area).maxBy(c => ownCamps.map(o => Math.hypot(c.x - o.x, c.y - o.y)).min)
    assertTrue(ownCamps.forall(o => Math.hypot(farOff.x - o.x, farOff.y - o.y) > ZoneNpcs.CampsWithin + 50))
    found(at(wild.copy(x = farOff.x + 40, y = farOff.y)), s"0 camps of the ${wild.area} within ${ZoneNpcs.CampsWithin} cells, ${ZoneNpcs.CampsNear} wanted")
    // In reach of a camp's mobs, or the chest's guards, as they talk
    found(at(wild.copy(x = camp.x + 20, y = camp.y)), "cells from the camp")
    val chest = w.chestSpots.head
    found(at(wild.copy(x = chest.x, y = chest.y + 20)), "cells from the spot for its chest")
    // On the zone's apron, which is nobody's ground
    found(at(npc.copy(x = 2, y = npc.y)), "off the zone's ground")
    // Someone the game doesn't know
    found(at(npc.copy(npc = "nobody")), "nobody the game knows")
    // Two within a talk of each other: whom a player stands by would be in doubt
    def two(a: Npc, b: Npc) =
      new WorldData(w.name, w.width, w.height, w.tiles, w.spawnPoints, w.background, w.regions, w.gates, w.play, w.camps, Seq(a, b), w.chestSpots)
    assertTrue(ZoneNpcs.problems(two(npc, npc)).exists(_.contains("within")))
    assertTrue(ZoneNpcs.problems(two(npc, npc.copy(npc = "hollis", x = npc.x + 6, y = npc.y - 6))).exists(_.contains("within")))
    assertEquals(Nil, ZoneNpcs.problems(two(npc, w.npcs(1))))
  }

  // ── Where each zone's chest of gold may stand (design/mmo.md, *The chest*): held to
  // scripts/map_audit.py's chest_problems on the maps the game loads ──

  @Test def everyZoneHasSpotsForItsChestHiddenInItsWilds(): Unit =
    for ((z, w) <- zones) {
      // scripts/map_audit.py's CHESTS_FEWEST and CHESTS_A_LAND, and generate_realm.py's CHESTS. Every zone has
      // the ground for a chest in each of its lands at once now (Chest.GroundAChest of it a land: the
      // server's rule, Chests.landsOf), so its spots are a land's: two to twelve in each land its camps
      // name, a spot's land its nearest camp's (Chest.landOf), which is where that land's chest stands
      val lands = w.camps.map(_.area).distinct
      assertTrue(s"$z has the ground for a chest in each of its ${lands.size} lands: ${w.walkableCells} cells",
        w.walkableCells >= lands.size.toLong * Chest.GroundAChest)
      val byLand = w.chestSpots.groupBy(s => Chest.landOf(w.camps, s.x, s.y))
      assertEquals(s"$z has spots for a chest in every land", lands.toSet, byLand.keySet)
      for ((land, spots) <- byLand)
        assertTrue(s"$z's $land has ${spots.size} spots for its chest", spots.size >= 2 && spots.size <= 12)
      val problems = ZoneChests.problems(w)
      assertEquals(s"$z: ${problems.mkString("; ")}", Nil, problems)
      for (s <- w.chestSpots) {
        // Out in its wilds: none in its region, where everyone arrives and comes back from a death
        assertNull(s"$z's chest spot at (${s.x},${s.y}) is in its region", w.regionAt(s.x, s.y))
        // and whoever stands by a chest to open it is out of reach of every camp's mobs: what they
        // fight for it is its guards, which the map can't know and the mobs' own numbers say
        for (c <- w.camps)
          assertTrue(s"$z's chest spot at (${s.x},${s.y}) is in reach of the camp at (${c.x},${c.y})",
            Math.hypot(c.x - s.x, c.y - s.y) > ZoneCamps.reach(c) + Chest.OpenCells + Chest.OpenSlackCells)
      }
      // Its guards are what lives where it stands, the kind of the nearest camp and one more of
      // them than that camp has: of the land the spot is in, for all but the odd spot on the line
      // between two lands, and always of this zone
      val like = w.chestSpots.map(s => s -> Chest.guardedLike(w.camps, s.x, s.y))
      for ((s, camp) <- like) {
        assertNotNull(s"$z's chest spot at (${s.x},${s.y}) has a camp to take its guards after", camp)
        assertTrue(w.camps.forall(c => Math.hypot(c.x - s.x, c.y - s.y) >= Math.hypot(camp.x - s.x, camp.y - s.y)))
        assertEquals(camp.count + 1, Chest.guards(camp.count))
      }
      assertTrue(s"$z's chest is guarded by different kinds at different spots: ${like.map(_._2.mob).distinct}", like.map(_._2.mob).distinct.size >= 2)
    }

  @Test def noLobbysMapHasAChest(): Unit =
    for (i <- 0 until WorldRegistry.size)
      assertEquals(WorldRegistry.getFilename(i), Nil, WorldLoader.load("worlds/" + WorldRegistry.getFilename(i)).chestSpots)

  @Test def aChestSpotWithNoRoomOrInTheWrongPlaceIsFound(): Unit = {
    val w = citadel
    val spots = w.chestSpots
    val spot = spots.head
    def at(chests: Seq[ChestSpot], change: Array[Array[Tile]] => Unit = _ => ()): WorldData = {
      val tiles = w.tiles.map(_.clone())
      change(tiles)
      new WorldData(w.name, w.width, w.height, tiles, w.spawnPoints, w.background, w.regions, w.gates, w.play, w.camps, w.npcs, chests)
    }
    def found(world: WorldData, what: String): Unit = {
      val problems = ZoneChests.problems(world)
      assertTrue(s"'$what' in ${problems.mkString("; ")}", problems.exists(_.contains(what)))
    }
    assertEquals(Nil, ZoneChests.problems(at(spots)))
    // Something built two cells from it: no open ground all round the chest
    found(at(spots, t => t(spot.y + 2)(spot.x - 2) = Tile.Wall), "open ground 2 cells all round")
    // Most of its disc walled up: nowhere for its guards
    found(at(spots, t => for (dy <- -5 to 5; dx <- -5 to 5 if Math.max(Math.abs(dx), Math.abs(dy)) >= 3) t(spot.y + dy)(spot.x + dx) = Tile.Wall), "of its disc is open ground")
    // (one more than the nearest camp has, of its kind: Chest.guardedLike)
    val guards = Chest.guards(Chest.guardedLike(w.camps, spot.x, spot.y).count)
    found(at(spots, t => for (dy <- -5 to 5; dx <- -5 to 5 if Math.max(Math.abs(dx), Math.abs(dy)) >= 3) t(spot.y + dy)(spot.x + dx) = Tile.Wall), s"of its $guards guards")
    // Beside a camp: its mobs would be in the fight for it
    val camp = w.camps.head
    found(at(spots :+ ChestSpot(camp.x + 20, camp.y)), "cells from the camp at")
    // Where someone arrives through a gate, or comes back from a death
    val gate = w.gates.head
    found(at(spots :+ ChestSpot(gate.arriveX, gate.arriveY + 20)), "gate's arrival")
    val spawn = w.spawnPoints.head
    found(at(spots :+ ChestSpot(spawn.getX + 30, spawn.getY)), "spawn point")
    // Two near each other: the next chest would be where the last was
    found(at(spots :+ ChestSpot(spot.x + 12, spot.y)), "cells from the spot at")
    // On the zone's apron, which is nobody's ground
    found(at(spots :+ ChestSpot(2, spot.y)), "off the zone's ground")
    // Too few: whoever found one would know where the next is
    found(at(spots.take(ZoneChests.Fewest - 1)), "spots for its chest")
    assertEquals("none at all is a zone without a chest, and no fault of the map's", Nil, ZoneChests.problems(at(Nil)))
  }

  // ── Each zone's wonders and the landmarks standing in them (design/mmo.md, *Wonders*): held to
  // scripts/map_audit.py's wonder_problems on the maps the game loads ──

  @Test def everyZoneHasTwoWondersOutInItsWildsWithLandmarksStandingInThem(): Unit = {
    val names = mutable.Set[String]()
    val kindsOf = mutable.Map[String, String]()
    // (a zone built in two halves has its wonders, and its curios, with its second: until then it has none; its landmarks
    // are all of them, so it has none of those either. WorldRegistry.MmoZonesAwaitingSights)
    for (z <- WorldRegistry.MmoZonesAwaitingSights)
      assertEquals(s"$z awaits its wonders and its curios", (Nil, Nil), (zones(z).wonders, zones(z).landmarks))
    for ((z, w) <- zones if !WorldRegistry.MmoZonesAwaitingSights.contains(z)) {
      assertEquals(s"$z has two wonders: ${w.wonders.map(_.name)}", 2, w.wonders.size)
      val problems = ZoneWonders.problems(w)
      assertEquals(s"$z: ${problems.mkString("; ")}", Nil, problems)
      for (o <- w.wonders) {
        assertTrue(s"${o.name} is the name of one wonder in the world", names.add(o.name))
        assertEquals(s"${o.name} is under its zone's sky", w.background, o.background)
        assertNull(s"${o.name} is out in its zone's wilds, in no region", w.regionAt(o.x, o.y))
        // something very big stands in each: that is what a wonder is
        assertTrue(s"${o.name} has a landmark standing in it", w.landmarks.exists(m => o.contains(m.x, m.y)))
        // and it is left alone: no camp's mobs reach whoever stands looking, nobody with a quest stands in it,
        // and the zone's chest is hidden somewhere else
        for (c <- w.camps)
          assertTrue(s"$z's camp at (${c.x},${c.y}) is in reach of ${o.name}", Math.hypot(c.x - o.x, c.y - o.y) >= o.radius + ZoneWonders.FromCamps)
        for (n <- w.npcs) assertFalse(s"${n.npc} stands in ${o.name}", o.contains(n.x, n.y))
        for (c <- w.chestSpots) assertFalse(s"$z's chest may stand in ${o.name}", o.contains(c.x, c.y))
        // a way leads to it: open ground of the zone's reaches its edge (all of a zone's open ground is one piece)
        assertTrue(s"${o.name} has open ground in it", (-o.radius to o.radius).exists(d => w.isWalkable(o.x + d, o.y) || w.isWalkable(o.x, o.y + d)))
      }
      // a kind of landmark is one zone's: each zone's wonders look like nowhere else
      for (m <- w.landmarks) assertEquals(s"the landmark ${m.kind} stands in one zone", z, kindsOf.getOrElseUpdate(m.kind, z))
    }
    assertEquals("two wonders a zone in the world", 2 * WorldRegistry.MmoZones.count(z => !WorldRegistry.MmoZonesAwaitingSights.contains(z)),
      names.size)
  }

  // ── Each zone's curios (design/mmo.md, *Curios*): the small things standing about in its wilds, held to where
  // scripts/generate_realm.py's place_curios stands them ──

  @Test def everyZoneHasItsCuriosStandingAboutItsWilds(): Unit = {
    // (but a zone awaiting its sights, which has none yet: everyZoneHasTwoWonders...)
    for ((z, w) <- zones if !WorldRegistry.MmoZonesAwaitingSights.contains(z)) {
      val its = w.landmarks.filter(m => ZoneWonders.curios.contains(m.kind))
      // (104 to 166 a zone in a world four times as wide, 2026-12-11; eighteen to twenty-four when a zone was 720
      // cells across: a kind's `many` is to every CurioGround cells of its lands' ground now, generate_realm.py's
      // CURIO_GROUND)
      assertTrue(s"$z has curios all over its wilds (${its.size})", its.size >= 80 && its.size <= 240)
      val kinds = its.groupBy(_.kind)
      assertTrue(s"$z has five kinds of them or more (${kinds.keys.toSeq.sorted.mkString(", ")})", kinds.size >= 5)
      val town = w.regions.head
      for ((kind, of) <- kinds) {
        val curio = ZoneWonders.curios(kind)
        assertEquals(s"$kind is $z's", z, curio.zone)
        // No more of a kind than its `many` to every CurioGround cells of ground: of its own lands' ground by
        // the generator's count, which a map's file doesn't say, so of all the zone's own ground here
        val most = Math.max(curio.many, Math.ceil(curio.many.toDouble * w.playWidth * w.playHeight / ZoneWonders.CurioGround).toInt)
        assertTrue(s"$z has ${of.size} of $kind, $most at the most", of.size <= most)
      }
      for (m <- its) {
        val at = s"$z's ${m.kind} at (${m.x},${m.y})"
        val curio = ZoneWonders.curios(m.kind)
        // out in the wilds, and in nobody's way: the town is its people's, a wonder is laid by hand, a camp is
        // somewhere to fight
        assertTrue(s"$at is out of the town", town.distanceFromEdge(m.x, m.y) >= ZoneWonders.CurioFromRegion)
        for (o <- w.wonders)
          assertTrue(s"$at is clear of ${o.name}", o.distanceFromEdge(m.x, m.y) >= ZoneWonders.CurioFromWonder)
        for (c <- w.camps)
          assertTrue(s"$at is clear of the camp at (${c.x},${c.y})", Math.hypot(c.x - m.x, c.y - m.y) >= ZoneWonders.CurioFromCamps)
        for (c <- w.chestSpots) assertTrue(s"$at is clear of the chest's spot", Math.hypot(c.x - m.x, c.y - m.y) >= 10)
        for (n <- w.npcs) assertTrue(s"$at is clear of ${n.npc}", Math.hypot(n.x - m.x, n.y - m.y) >= 8)
        for (g <- w.gates) assertTrue(s"$at is clear of where the gate ${g.name} puts people", Math.hypot(g.arriveX - m.x, g.arriveY - m.y) >= 14)
        for (o <- its if o ne m)
          assertTrue(s"$at is a walk from the next (${o.kind} at (${o.x},${o.y}))", Math.hypot(o.x - m.x, o.y - m.y) >= ZoneWonders.CurioApart)
        val foot = ZoneWonders.cellsOf(m).toSet
        if (curio.afloat) {
          // out in the water, a few cells off a shore to be seen from
          for ((fx, fy) <- foot; dy <- -2 to 2; dx <- -2 to 2 if !foot((fx + dx, fy + dy)))
            assertTrue(s"$at stands in open water", w.inPlay(fx + dx, fy + dy) && (w.getTile(fx + dx, fy + dy).form eq TileForm.Pool))
          assertTrue(s"$at is in sight of a shore", (for (dy <- -9 to 9; dx <- -9 to 9) yield (m.x + dx, m.y + dy)).exists { case (x, y) => w.isTileWalkable(x, y) })
        } else {
          // open ground all round what it stands on: nothing by it is a squeeze, and no way is shut
          for ((fx, fy) <- foot; dy <- -ZoneWonders.CurioClear to ZoneWonders.CurioClear; dx <- -ZoneWonders.CurioClear to ZoneWonders.CurioClear
               if !foot((fx + dx, fy + dy)))
            assertTrue(s"$at has open ground round it (${fx + dx},${fy + dy})", w.isTileWalkable(fx + dx, fy + dy))
        }
      }
    }
    // every curio there is art for stands somewhere: none is drawn for nothing
    val stood = zones.values.flatMap(_.landmarks.map(_.kind)).toSet
    assertEquals("curios drawn that stand nowhere", Set.empty, ZoneWonders.curios.keySet -- stood)
  }

  @Test def aCurioInAWonderIsFound(): Unit = {
    val w = zones("necropolis")
    val wonder = w.wonders.head
    val curio = w.landmarks.find(m => ZoneWonders.curios.contains(m.kind)).get
    val (cells, _) = ZoneWonders.index(curio.kind)
    // the same curio stood in the middle of a wonder, on footing of its own
    val spot = (for (dy <- -wonder.radius to wonder.radius; dx <- -wonder.radius to wonder.radius
                     if Math.hypot(dx, dy) <= wonder.radius - 4) yield (wonder.x + dx, wonder.y + dy))
      .find { case (x, y) => cells.forall { case (cx, cy) => w.isTileWalkable(x + cx, y + cy) } }.get
    assertTrue(wonder.contains(spot._1, spot._2))
    val tiles = w.tiles.map(_.clone())
    for ((cx, cy) <- cells) tiles(spot._2 + cy)(spot._1 + cx) = Tile.Footing
    val moved = new WorldData(w.name, w.width, w.height, tiles, w.spawnPoints, w.background, w.regions, w.gates, w.play, w.camps, w.npcs,
      w.chestSpots, w.wonders, w.landmarks :+ Landmark(curio.kind, spot._1, spot._2))
    val problems = ZoneWonders.problems(moved)
    assertTrue(problems.mkString("; "), problems.exists(_.contains("a curio standing in a wonder")))
    assertEquals(Nil, ZoneWonders.problems(w))
  }

  @Test def noLobbysMapHasAWonderOrALandmarkAndNoInsideEither(): Unit = {
    for (i <- 0 until WorldRegistry.size) {
      val w = WorldLoader.load("worlds/" + WorldRegistry.getFilename(i))
      assertEquals(WorldRegistry.getFilename(i), (Nil, Nil), (w.wonders, w.landmarks))
      assertFalse(s"${WorldRegistry.getFilename(i)} has no footing", w.tiles.exists(_.contains(Tile.Footing)))
    }
    for ((z, w) <- insides) assertEquals(z, (Nil, Nil), (w.wonders, w.landmarks))
  }

  @Test def aWonderOrALandmarkOutOfPlaceIsFound(): Unit = {
    val w = zones("necropolis")
    val wonder = w.wonders.head
    val mark = w.landmarks.find(m => wonder.contains(m.x, m.y)).get
    def at(wonders: Seq[Region] = w.wonders, landmarks: Seq[Landmark] = w.landmarks, change: Array[Array[Tile]] => Unit = _ => ()): WorldData = {
      val tiles = w.tiles.map(_.clone())
      change(tiles)
      new WorldData(w.name, w.width, w.height, tiles, w.spawnPoints, w.background, w.regions, w.gates, w.play, w.camps, w.npcs,
        w.chestSpots, wonders, landmarks)
    }
    def found(world: WorldData, what: String): Unit = {
      val problems = ZoneWonders.problems(world)
      assertTrue(s"'$what' in ${problems.mkString("; ")}", problems.exists(_.contains(what)))
    }
    assertEquals(Nil, ZoneWonders.problems(at()))
    val town = w.regions.head
    // In the town, or hard by it: a wonder is out in the wilds, somewhere to walk to
    found(at(wonders = Seq(wonder, Region("Too Near", w.background, town.x + town.radius + 40, town.y, 20))), "rim")
    // Two side by side: the second is no walk from the first
    found(at(wonders = w.wonders :+ Region("Beside It", w.background, wonder.x + 60, wonder.y, 10)), "cells from")
    // On the zone's apron, which is nobody's ground
    found(at(wonders = Seq(wonder, Region("Off The Edge", w.background, 8, wonder.y + 200, 20))), "off the zone's ground")
    // A landmark nobody has drawn, and one standing out in the wilds in no wonder
    found(at(landmarks = w.landmarks :+ Landmark("a thing nobody drew", mark.x, mark.y)), "no landmark of that kind")
    val (fx, fy) = ZoneWonders.cellsOf(mark).head
    val away = (wonder.x + wonder.radius + 30) - mark.x
    found(at(landmarks = w.landmarks :+ Landmark(mark.kind, mark.x + away, mark.y),
      change = t => for ((dx, dy) <- ZoneWonders.index(mark.kind)._1) t(mark.y + dy)(mark.x + away + dx) = Tile.Footing), "in no wonder")
    // A cell it stands on open ground: someone could walk through what is drawn there
    found(at(change = t => t(fy)(fx) = Tile.DeadGrass), "is not footing")
    // Footing with nothing standing on it: bare ground nobody can walk onto
    found(at(change = t => t(wonder.y)(wonder.x + wonder.radius - 2) = Tile.Footing), "with no landmark")
    // The way under an arch walled up
    val arch = w.landmarks.find(m => ZoneWonders.index(m.kind)._2.nonEmpty).get
    val (ux, uy) = ZoneWonders.index(arch.kind)._2.head
    found(at(change = t => t(arch.y + uy)(arch.x + ux) = Tile.Wall), "passes over is not open ground")
  }

  @Test def noLobbysMapHasCamps(): Unit =
    for (i <- 0 until WorldRegistry.size)
      assertEquals(WorldRegistry.getFilename(i), Nil, WorldLoader.load("worlds/" + WorldRegistry.getFilename(i)).camps)

  /** The Citadel's zone with its camps changed. */
  private def withCamps(camps: Seq[Camp], change: Array[Array[Tile]] => Unit = _ => ()): WorldData = {
    val w = citadel
    val tiles = w.tiles.map(_.clone())
    change(tiles)
    new WorldData(w.name, w.width, w.height, tiles, w.spawnPoints, w.background, w.regions, w.gates, w.play, camps)
  }

  @Test def aCampWithNoRoomOrInReachOfAnArrivalIsFound(): Unit = {
    val camp = citadel.camps.head
    def found(w: WorldData, what: String): Unit = {
      val problems = ZoneCamps.problems(w)
      assertTrue(s"'$what' in ${problems.mkString("; ")}", problems.exists(_.contains(what)))
    }
    assertEquals(Nil, ZoneCamps.problems(withCamps(Seq(camp))))
    // Walled over: no open ground in it
    found(withCamps(Seq(camp), t => for (dy <- -3 to 3; dx <- -3 to 3) t(camp.y + dy)(camp.x + dx) = Tile.Wall), "open ground")
    // A rock on its middle
    found(withCamps(Seq(camp), t => t(camp.y)(camp.x) = Tile.Wall), "its middle")
    // More mobs than it has cells for them to stand on
    found(withCamps(Seq(camp.copy(radius = 2, count = 40))), "room for")
    // Beside a spawn point, and beside where an arrival through a gate stands
    val spawn = citadel.spawnPoints.head
    found(withCamps(Seq(camp.copy(x = spawn.getX + 20, y = spawn.getY))), "a spawn point")
    val east = citadel.gate("east")
    found(withCamps(Seq(camp.copy(x = east.arriveX - 30, y = east.arriveY))), "gate's arrival")
    // Off the zone's own ground, on its apron
    found(withCamps(Seq(camp.copy(x = citadel.playX - 10))), "off the zone's ground")
    // Two on top of one another, two near enough that a fight at one is in reach of the other, a
    // mob nobody knows, none of them
    found(withCamps(Seq(camp, camp.copy(x = camp.x + 5))), "overlaps")
    val apart = Math.ceil(Mob.LeashCells + ZoneCamps.reach(camp)).toInt
    val way = if (camp.x + apart + camp.radius < citadel.playX + citadel.playWidth) 1 else -1
    found(withCamps(Seq(camp, camp.copy(x = camp.x + way * (apart - 1)))), "in reach of the other")
    assertFalse(ZoneCamps.problems(withCamps(Seq(camp, camp.copy(x = camp.x + way * apart)))).exists(_.contains("in reach")))
    found(withCamps(Seq(camp.copy(mob = "Dragon"))), "no mob")
    found(withCamps(Seq(camp.copy(count = 0))), "no mob")
  }

  // The zones' rules, each broken by hand on a copy of the Citadel's zone (its four gates, and a
  // border of trees and hedges on every side)

  private lazy val citadel = zones(WorldRegistry.MmoHubZone)

  private def copyOf(w: WorldData, gates: Seq[Gate] = null)(change: Array[Array[Tile]] => Unit): WorldData = {
    val tiles = w.tiles.map(_.clone())
    change(tiles)
    new WorldData(w.name, w.width, w.height, tiles, w.spawnPoints, w.background, w.regions, if (gates == null) w.gates else gates,
      w.play)
  }

  /** A cell of the Citadel's ground a short way in from the east edge of it, away from its gate and
    * the range the gate's pass is cut through, and the cells from there to that edge. */
  private def toTheEastEdge: Seq[(Int, Int)] = {
    val w = citadel
    val east = w.gate("east")
    val edge = w.playX + w.playWidth
    val y = (w.playY until w.playY + w.playHeight).find(y => Math.abs(y - east.padY) > 110 && w.isWalkable(edge - 30, y)).get
    (edge - 30 until edge).map(x => (x, y))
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
    // nor may it lie out on the apron, past the zone's own ground: no ground there is anyone's to stand on
    assertTrue(ZoneBorders.gateProblems(moved(east.copy(padX = east.padX + east.padWidth))).exists(_.contains("open ground")))
    assertTrue(ZoneBorders.gateProblems(moved(east.copy(arriveX = east.padX + 1))).exists(_.contains("arrival")))
    // and a pad that leaves the border closed off: walked onto from nowhere
    val walled = copyOf(citadel)(t => for (y <- east.padY until east.padY + east.padHeight) t(y)(east.padX - 1) = Tile.Wall)
    assertTrue(ZoneBorders.borderProblems(walled).mkString("; "), ZoneBorders.borderProblems(walled).exists(_.contains("walked onto")))
  }

  @Test def aGateThatLeadsNowhereOrNotBackIsFound(): Unit = {
    val east = citadel.gate("east")
    def leading(g: Gate): List[String] =
      ZoneBorders.pairProblems(WorldRegistry.MmoHubZone, copyOf(citadel, citadel.gates.map(o => if (o.name == "east") g else o))(_ => ()), zones,
        origins)
    assertTrue(leading(east.copy(to = "atlantis")).exists(_.contains("isn't a zone")))
    // (a gate by no side's name: the Colony has one on every side since the Metropolis came east of it)
    assertTrue(leading(east.copy(toGate = "up")).exists(_.contains("no gate")))
    assertTrue(leading(east.copy(to = "dunes", toGate = "north")).exists(_.contains("not back")))
    assertTrue(leading(east.copy(padY = east.padY + 2)).exists(_.contains("across the line")))
    assertEquals(Nil, leading(east))
  }

  // ── The towns' buildings (design/mmo.md, *Buildings*): in every zone's town a shop, a tavern and a
  // bank, each with a door in the town that is a gate into its inside, a zone of its own: a room with
  // one door back out. Held to scripts/map_audit.py's door_problems (`ZoneDoors`) on the maps the game
  // loads, and each rule broken by hand on a copy of the Citadel's zone or of its tavern ──

  @Test def everyTownHasAShopATavernAndABankEachADoorIntoItsInside(): Unit =
    for ((z, w) <- zones) {
      assertEquals(s"$z's doors, after its gates through its borders: its buildings', then its wonders'",
        WorldRegistry.MmoBuildings ++ ZoneDoors.waysDown(w).map(_.name), w.gates.dropWhile(!_.door).map(_.name))
      assertEquals(s"$z: its doors are its buildings'", WorldRegistry.MmoBuildings.map(WorldRegistry.mmoInterior(z, _)),
        ZoneDoors.buildingDoors(w).map(_.to))
      val problems = ZoneDoors.townProblems(z, w, insides)
      assertEquals(s"$z: ${problems.mkString("; ")}", Nil, problems)
      // the town's own: in its region, where its people keep the peace
      for (d <- ZoneDoors.buildingDoors(w))
        assertEquals(s"$z's ${d.name}'s door is in its town", w.regions.head, w.regionAt(d.padX, d.padY))
    }

  // ── The adventures (design/mmo.md, *Adventures*): beneath each zone's two wonders a hall of its own, gone into by
  // a door at the wonder, a zone of its own (scripts/generate_adventures.py) ──

  /** The adventures' halls, a zone each. */
  private lazy val halls: Map[String, WorldData] =
    WorldRegistry.MmoAdventures.map(z => z -> WorldLoader.load("worlds/" + WorldRegistry.mmoZoneFile(z))).toMap

  @Test def everyWonderHasADoorDownIntoTheAdventureBeneathIt(): Unit =
    for ((z, w) <- zones) {
      val downs = ZoneDoors.waysDown(w)
      assertEquals(s"$z: a door for each of its wonders", w.wonders.size, downs.size)
      assertEquals(s"$z: its doors lead to its adventures", WorldRegistry.MmoAdventures.filter(a => WorldRegistry.mmoAdventureZoneOf(a) == z),
        downs.map(_.to))
      for (d <- downs) {
        // at the wonder it is beneath (in it, or where its way comes to it), which the adventure is named for
        val wonder = ZoneDoors.wonderOf(w, d)
        assertNotNull(s"$z's ${d.name}'s door is at a wonder", wonder)
        assertEquals(s"$z's ${d.name}", "Beneath " + (if (wonder.name.startsWith("The ")) "the " + wonder.name.substring(4) else wonder.name),
          WorldRegistry.mmoZoneTitle(d.to))
        // in no town, and out of every camp's reach (a wonder is left alone: *Wonders*)
        assertNull(s"$z's ${d.name}'s door is out in the wilds", w.regionAt(d.padX, d.padY))
        for (c <- w.camps) assertTrue(s"$z's ${d.name}'s door is out of the camp at (${c.x},${c.y})'s reach",
          Math.hypot(d.padX - c.x, d.padY - c.y) > Mob.LeashCells + c.radius)
      }
      val problems = ZoneDoors.adventureDoorProblems(z, w, halls)
      assertEquals(s"$z: ${problems.mkString("; ")}", Nil, problems)
    }

  @Test def everyAdventureIsAHallWithOneDoorBackOutAndItsZonesMobsComingDownItInWaves(): Unit = {
    assertEquals("two adventures a zone (a zone awaiting its sights, none yet)",
      WorldRegistry.MmoZones.count(z => !WorldRegistry.MmoZonesAwaitingSights.contains(z)) * 2, halls.size)
    for ((z, w) <- halls) {
      val zone = WorldRegistry.mmoAdventureZoneOf(z)
      assertEquals(s"$z is named for its wonder", WorldRegistry.mmoZoneTitle(z), w.name)
      assertEquals(s"$z: one region, the hall", Seq(w.name), w.regions.map(_.name))
      assertEquals(s"$z is indoors", "indoors", w.background)
      assertNull(s"$z: nobody arrives in the world there", w.hub)
      assertNull(s"$z is all its own ground", w.play)
      assertEquals(s"$z: no camps, chests, people or wonders of its own", (Nil, Nil, Nil, Nil), (w.camps, w.chestSpots, w.npcs, w.wonders))
      for (p <- w.spawnPoints) assertTrue(s"$z $p", w.isWalkable(p))
      assertRoom(z, w)
      assertOneRegion(z, w)
      val problems = ZoneDoors.hallProblems(z, w, zones)
      assertEquals(s"$z: ${problems.mkString("; ")}", Nil, problems)
      // Its waves: its zone's mobs, each a kind there is and one its zone's camps hold, the land the wonder stands in
      // first; begun at its far end, half the hall and more from its door, on open floor
      val v = w.waves
      assertNotNull(s"$z has waves", v)
      assertTrue(s"$z's waves are of its zone's mobs", v.mobs.nonEmpty && v.mobs.distinct == v.mobs)
      for (m <- v.mobs) {
        assertNotNull(s"$z's $m is a mob", CharacterDef.mobNamed(m))
        assertTrue(s"$z's $m lives in $zone", zones(zone).camps.exists(_.mob == m))
      }
      val wonder = ZoneDoors.wonderOf(zones(zone), zones(zone).gate(WorldRegistry.mmoAdventureWonderOf(z)))
      val nearest = zones(zone).camps.minBy(c => Math.hypot(c.x - wonder.x, c.y - wonder.y))
      assertEquals(s"$z's first wave is of the land its wonder stands in", nearest.mob, v.mobs.head)
      val door = w.gate(ZoneDoors.Out)
      assertTrue(s"$z's waves begin half the hall from its door", door.padY - (v.y + v.height) >= w.height / 2 - 2)
      val box = for (y <- v.y until v.y + v.height; x <- v.x until v.x + v.width) yield (x, y)
      assertTrue(s"$z's waves begin on open floor", box.count { case (x, y) => w.isTileWalkable(x, y) } >= box.size * 9 / 10)
      assertTrue(s"$z's waves begin clear of its door", box.forall { case (x, y) => w.gateAt(x, y) == null })
    }
  }

  @Test def aWondersDoorOrAHallLeadingAstrayIsFound(): Unit = {
    val z = "necropolis"
    val necropolis = zones(z)
    val down = ZoneDoors.waysDown(necropolis).head
    def town(g: Gate): List[String] =
      ZoneDoors.adventureDoorProblems(z, withDoors(necropolis, necropolis.gates.map(o => if (o.name == down.name) g else o))(), halls)
    // (a copy of the zone keeps its wonders, which a door is held to being in)
    def withWonders(w: WorldData): WorldData = new WorldData(w.name, w.width, w.height, w.tiles, w.spawnPoints, w.background, w.regions,
      w.gates, w.play, w.camps, w.npcs, w.chestSpots, necropolis.wonders, necropolis.landmarks)
    def tiled(change: Array[Array[Tile]] => Unit): List[String] = ZoneDoors.adventureDoorProblems(z, withWonders(withDoors(necropolis)(change)), halls)
    assertEquals(Nil, ZoneDoors.adventureDoorProblems(z, necropolis, halls))
    // Leading to another adventure, or to a hall whose door doesn't lead back
    found(town(down.copy(to = "necropolis_soul_well")), "not necropolis_")
    val hall = WorldRegistry.mmoAdventure(z, down.name)
    val astray = halls.updated(hall, withDoors(halls(hall), halls(hall).gates.map(_.copy(toGate = "soul_well")))())
    found(ZoneDoors.adventureDoorProblems(z, necropolis, astray), "not back")
    // Its pad off its rune floor, or too small, or out of its wonder
    found(tiled(t => t(down.padY)(down.padX) = Tile.Cobblestone), "rune floor")
    found(town(down.copy(padWidth = 2)), "not 3 by 2")
    // Where someone coming back up stands: on the pad
    found(town(down.copy(arriveX = down.padX + 1, arriveY = down.padY)), "arrival")
    // Before a building's door, or a hall's door leading back to the wrong wonder
    found(ZoneDoors.townProblems(z, withDoors(necropolis, necropolis.gates.filterNot(_.door) ++ ZoneDoors.waysDown(necropolis) ++
      ZoneDoors.buildingDoors(necropolis))(), insides), "its buildings' doors come first")
    val out = halls(hall).gate(ZoneDoors.Out)
    found(ZoneDoors.hallProblems(hall, withDoors(halls(hall), Seq(out.copy(toGate = "soul_well")))(), zones), "not necropolis's")
    found(ZoneDoors.hallProblems(hall, withDoors(halls(hall))(t => t(out.padY)(out.padX) = Tile.Threshold), zones), "rune floor")
    found(ZoneDoors.hallProblems(hall, withDoors(halls(hall))(t => t(0)(5) = Tile.Stone), zones), "walked to")
  }

  @Test def everyBuildingsInsideIsARoomWithOneDoorBackOut(): Unit = {
    assertEquals("a shop, a tavern and a bank in every town", WorldRegistry.MmoZones.size * 3, insides.size)
    for ((z, w) <- insides) {
      assertEquals(s"$z is named for its building", WorldRegistry.mmoZoneTitle(z), w.name)
      assertEquals(s"$z: one region, the room", Seq(w.name), w.regions.map(_.name))
      assertEquals(s"$z is indoors", "indoors", w.background)
      assertEquals(s"$z is indoors all through", Seq("indoors"), w.regions.map(_.background))
      assertNull(s"$z: nobody arrives in the world there", w.hub)
      assertNull(s"$z is all its own ground", w.play)
      assertEquals(s"$z: no camps or chests of its own", (Nil, Nil), (w.camps, w.chestSpots))
      for (p <- w.spawnPoints) assertTrue(s"$z $p", w.isWalkable(p))
      assertRoom(z, w)
      assertOneRegion(z, w)
      val problems = ZoneDoors.insideProblems(z, w, zones)
      assertEquals(s"$z: ${problems.mkString("; ")}", Nil, problems)
    }
  }

  @Test def everyShopAndTavernHasItsKeeperBehindItsCounter(): Unit = {
    // design/mmo.md, *Shops*, *Taverns*: the one person in a shop is its keeper, behind its counter, someone to
    // buy from before it, and in a tavern its barkeep behind its bar; nobody stands in a bank yet
    val keepers = for ((z, w) <- insides.toSeq) yield {
      val keeper = NpcDef.keeperOf(z)
      val building = WorldRegistry.mmoBuildingOf(z)
      if ((building == Shop.Building || building == Tavern.Building) &&
          WorldRegistry.MmoZonesAwaitingSights.contains(WorldRegistry.mmoTownOf(z))) {
        // (a town built in two halves has its keepers with its second: until then its shop and its tavern stand empty)
        assertNull(s"$z awaits its keeper", keeper)
        assertEquals(s"$z: nobody yet", Nil, w.npcs)
      } else if (building == Shop.Building || building == Tavern.Building) {
        assertNotNull(s"$z has a keeper", keeper)
        assertEquals(s"$z: its keeper and nobody else", Seq(keeper.key), w.npcs.map(_.npc.toLowerCase))
        assertSame(keeper, w.npcs.head.who)
        assertEquals(s"$z: ${keeper.name} keeps it", building, keeper.keeps)
      } else assertEquals(s"$z: nobody", Nil, w.npcs)
      w.npcs.map(_.who)
    }
    assertEquals("every keeper in their shop or tavern", NpcDef.keepers.toSet, keepers.flatten.toSet)
  }

  @Test def aKeeperOutFromBehindTheirCounterIsFound(): Unit = {
    val z = WorldRegistry.mmoInterior(WorldRegistry.MmoHubZone, Shop.Building)
    val shop = insides(z)
    val k = shop.npcs.head
    def inside(npcs: Seq[Npc], spawns: Seq[Position] = shop.spawnPoints)(change: Array[Array[Tile]] => Unit = _ => ()): List[String] = {
      val tiles = shop.tiles.map(_.clone())
      change(tiles)
      ZoneDoors.insideProblems(z, new WorldData(shop.name, shop.width, shop.height, tiles, spawns, shop.background,
        shop.regions, shop.gates, shop.play, Nil, npcs), zones)
    }
    assertEquals(Nil, inside(shop.npcs)())
    found(inside(Nil)(), "a shop has 1")
    found(inside(shop.npcs :+ Npc("aldric", 3, 10))(), "a shop has 1")
    found(inside(Seq(k.copy(y = k.y + 2)))(), "no counter in front of them")
    found(inside(Seq(k))(t => t(k.y)(k.x) = Tile.Counter), "not on open floor")
    found(inside(Seq(k), shop.spawnPoints :+ new Position(k.x + 1, k.y - 1))(), "from the spawn point")
    // Walled off from the room: nowhere before the counter to buy from
    found(inside(Seq(k))(t => for (y <- k.y + 2 to k.y + Quest.TalkCells.toInt; x <- 0 until shop.width) if (t(y)(x).walkable) t(y)(x) = Tile.Barrel),
      "nowhere before the counter")
    // ...a tavern with nobody behind its bar, and a bank with somebody in it
    val tz = WorldRegistry.mmoInterior(WorldRegistry.MmoHubZone, "tavern")
    found(ZoneDoors.insideProblems(tz, new WorldData(tavern.name, tavern.width, tavern.height, tavern.tiles, tavern.spawnPoints,
      tavern.background, tavern.regions, tavern.gates, tavern.play, Nil, Nil), zones), "a tavern has 1")
    val bz = WorldRegistry.mmoInterior(WorldRegistry.MmoHubZone, "bank")
    val bank = insides(bz)
    found(ZoneDoors.insideProblems(bz, new WorldData(bank.name, bank.width, bank.height, bank.tiles, bank.spawnPoints,
      bank.background, bank.regions, bank.gates, bank.play, Nil, Seq(Npc("flint", 5, 5))), zones), "a bank has 0")
  }

  private lazy val tavern = insides(WorldRegistry.mmoInterior(WorldRegistry.MmoHubZone, "tavern"))

  private def withDoors(w: WorldData, gates: Seq[Gate] = null, regions: Seq[com.gridgame.common.model.Region] = null,
                        spawns: Seq[Position] = null)(change: Array[Array[Tile]] => Unit = _ => ()): WorldData = {
    val tiles = w.tiles.map(_.clone())
    change(tiles)
    new WorldData(w.name, w.width, w.height, tiles, if (spawns == null) w.spawnPoints else spawns, w.background,
      if (regions == null) w.regions else regions, if (gates == null) w.gates else gates, w.play, w.camps, w.npcs, w.chestSpots)
  }

  private def found(problems: List[String], what: String): Unit =
    assertTrue(s"'$what' in ${problems.mkString("; ")}", problems.exists(_.contains(what)))

  @Test def aTownsDoorOutOfPlaceOrLeadingAstrayIsFound(): Unit = {
    val z = WorldRegistry.MmoHubZone
    val bank = citadel.gate("bank")
    def town(g: Gate): List[String] = ZoneDoors.townProblems(z, withDoors(citadel, citadel.gates.map(o => if (o.name == "bank") g else o))(), insides)
    def tiled(change: Array[Array[Tile]] => Unit): List[String] = ZoneDoors.townProblems(z, withDoors(citadel)(change), insides)
    assertEquals(Nil, town(bank))
    // Two doors, or out of order, or one before a gate through the border
    found(ZoneDoors.townProblems(z, withDoors(citadel, citadel.gates.filterNot(_.name == "bank"))(), insides), "a town has")
    found(ZoneDoors.townProblems(z, withDoors(citadel, citadel.gates.filterNot(_.door) ++ citadel.doors.reverse)(), insides), "a town has")
    found(ZoneDoors.townProblems(z, withDoors(citadel, citadel.doors ++ citadel.gates.filterNot(_.door))(), insides), "doors come last")
    // Into the wrong building, or into an inside whose door doesn't lead back
    found(town(bank.copy(to = "citadel_tavern")), "not citadel_bank's door")
    found(town(bank.copy(toGate = "back")), "not citadel_bank's door")
    val astray = insides.updated("citadel_bank", withDoors(insides("citadel_bank"), insides("citadel_bank").gates.map(_.copy(toGate = "tavern")))())
    found(ZoneDoors.townProblems(z, citadel, astray), "not back")
    // Its pad off its threshold, or not before a wall, or out in the street
    found(tiled(t => t(bank.padY)(bank.padX) = Tile.Cobblestone), "threshold")
    found(town(bank.copy(padY = bank.padY + 1)), "threshold")
    found(tiled(t => for (x <- bank.padX until bank.padX + bank.padWidth) t(bank.padY - 1)(x) = Tile.Cobblestone), "no wall")
    found(town(bank.copy(padWidth = 2)), "not 3 along its wall")
    // Its sign gone from beside it
    found(tiled(t => for (y <- bank.padY - 1 to bank.padY + bank.padHeight; x <- bank.padX - 1 to bank.padX + bank.padWidth)
      if (t(y)(x) == Tile.BankSign) t(y)(x) = Tile.Lamp), "no sign of a bank")
    // Its pad in a nook: walls either side of its outer row too
    found(tiled { t =>
      for (y <- bank.padY to bank.padY + 1) { t(y)(bank.padX - 1) = Tile.Hall; t(y)(bank.padX + bank.padWidth) = Tile.Hall }
      for (x <- bank.padX - 1 to bank.padX + bank.padWidth) t(bank.padY + 2)(x) = if (x == bank.padX + 1) Tile.Cobblestone else Tile.Hall
    }, "nook")
    // Where someone coming out stands: on the pad, beside a wall, or across the street
    found(town(bank.copy(arriveX = bank.padX + 1, arriveY = bank.padY + 1)), "arrival")
    found(tiled(t => t(bank.arriveY + 1)(bank.arriveX) = Tile.Hall), "arrival")
    found(town(bank.copy(arriveX = bank.padX + 12)), "more than a few")
  }

  @Test def anInsideThatLetsAnyoneOutButByItsDoorIsFound(): Unit = {
    val z = WorldRegistry.mmoInterior(WorldRegistry.MmoHubZone, "tavern")
    val out = tavern.gate("door")
    def inside(w: WorldData): List[String] = ZoneDoors.insideProblems(z, w, zones)
    assertEquals(Nil, inside(tavern))
    // A hole through its back wall: walked out of
    found(inside(withDoors(tavern)(t => t(0)(15) = Tile.Floorboards)), "walked to")
    // Water in its wall: nobody walks out, but a shot flies out
    val wet = inside(withDoors(tavern)(t => t(0)(15) = Tile.Water))
    assertFalse(wet.mkString("; "), wet.exists(_.contains("walked to")))
    found(wet, "shot to")
    // Its door not against the map's edge, off its threshold, or a door too narrow to be one
    found(inside(withDoors(tavern, Seq(out.copy(padY = out.padY - 1)))(t =>
      for (x <- out.padX until out.padX + out.padWidth) t(out.padY - 1)(x) = Tile.Threshold)), "edge of the map")
    found(inside(withDoors(tavern)(t => t(out.padY)(out.padX + 1) = Tile.Floorboards)), "threshold")
    found(inside(withDoors(tavern, Seq(out.copy(padWidth = 2)))()), "doorway 3 wide")
    // Leading to the wrong building of the town, or to a door that doesn't lead back here
    found(inside(withDoors(tavern, Seq(out.copy(toGate = "bank")))()), "not citadel's tavern")
    found(ZoneDoors.insideProblems(z, tavern, zones.updated("citadel",
      withDoors(citadel, citadel.gates.map(g => if (g.name == "tavern") g.copy(toGate = "back") else g))())), "not back")
    // A second way out, or none
    found(inside(withDoors(tavern, Seq(out, out.copy(name = "window")))()), "an inside has one")
    found(inside(withDoors(tavern, Seq(out.copy(door = false)))()), "an inside has one")
    // Its region short of its floor's corners
    val r = tavern.regions.head
    found(inside(withDoors(tavern, regions = Seq(r.copy(radius = r.radius - 3)))()), "outside its region")
    // Too few spawn points, and one on the doorstep
    found(inside(withDoors(tavern, spawns = tavern.spawnPoints.take(3))()), "spawn points")
    found(inside(withDoors(tavern, spawns = tavern.spawnPoints :+ new Position(out.padX + 1, out.padY - 2))()), "from its door")
    // Someone coming in standing in the doorway, or in a corner
    found(inside(withDoors(tavern, Seq(out.copy(arriveY = out.padY - 1)))()), "arrival")
    found(inside(withDoors(tavern, Seq(out.copy(arriveX = 1, arriveY = 1)))()), "arrival")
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
    for ((f, w) <- worlds) assertRoom(f, w)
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
 * Some of a map's cells, as one flat array of flags, the cell (x, y) at `y * width + x`: what the walks over
 * every cell of a map go by here ([[MapRoom]], the floods of [[ZoneBorders]] and [[ZoneDoors]], the one region
 * all open ground is), with no pair of numbers made for a cell and no queue of them: a zone of the MMO's world
 * is nine million cells at four times its width, and walked as rows of rows of boxed pairs the fourteen took
 * over a minute as they were.
 */
final class Cells(val width: Int, val height: Int, val set: Array[Boolean]) {
  def this(width: Int, height: Int) = this(width, height, new Array[Boolean](width * height))

  /** Is (x, y) one of them? Off the map, no. */
  def at(x: Int, y: Int): Boolean = x >= 0 && y >= 0 && x < width && y < height && set(y * width + x)

  def count: Int = {
    var n = 0
    var i = 0
    while (i < set.length) { if (set(i)) n += 1; i += 1 }
    n
  }

  def copy: Cells = new Cells(width, height, set.clone())
}

object Cells {
  /** The cells of `w` that `is` says. */
  def of(w: WorldData)(is: (Int, Int) => Boolean): Cells = {
    val out = new Cells(w.width, w.height)
    var y = 0
    while (y < w.height) {
      val row = y * w.width
      var x = 0
      while (x < w.width) { out.set(row + x) = is(x, y); x += 1 }
      y += 1
    }
    out
  }

  /** What can be walked on, whatever the divider: the zone's own ground, of a zone. */
  def walkable(w: WorldData): Cells = of(w)((x, y) => w.isTileWalkable(x, y))

  /** The eight steps from a cell: the four along the grid first, then corner to corner. */
  val StepX: Array[Int] = Array(1, -1, 0, 0, 1, 1, -1, -1)
  val StepY: Array[Int] = Array(0, 0, 1, -1, 1, -1, 1, -1)

  /** Spread `seen` over `open`: every open cell reached from one already seen, a step at a time along the grid
    * (and corner to corner, with `diagonal`), is seen too. */
  def spread(seen: Cells, open: Cells, diagonal: Boolean): Unit = {
    val width = seen.width
    val height = seen.height
    val steps = if (diagonal) 8 else 4
    var queue = new Array[Int](Math.max(16, seen.count))
    var tail = 0
    var i = 0
    while (i < seen.set.length) { if (seen.set(i)) { queue(tail) = i; tail += 1 }; i += 1 }
    var head = 0
    while (head < tail) {
      val at = queue(head)
      head += 1
      val x = at % width
      val y = at / width
      var s = 0
      while (s < steps) {
        val nx = x + StepX(s)
        val ny = y + StepY(s)
        if (nx >= 0 && ny >= 0 && nx < width && ny < height) {
          val to = ny * width + nx
          if (open.set(to) && !seen.set(to)) {
            seen.set(to) = true
            if (tail == queue.length) queue = java.util.Arrays.copyOf(queue, Math.min(seen.set.length, tail * 2))
            queue(tail) = to
            tail += 1
          }
        }
        s += 1
      }
    }
  }

  /** The first few of `n` cells as they are written in a fault: "(x,y) (x,y)". */
  def written(cells: Cells, is: Int => Boolean, few: Int = 4): String = {
    val out = new StringBuilder
    var found = 0
    var i = 0
    while (i < cells.set.length && found < few) {
      if (is(i)) { if (found > 0) out.append(' '); out.append(s"(${i % cells.width},${i / cells.width})"); found += 1 }
      i += 1
    }
    out.toString
  }
}

/**
 * The joined-up pieces of some cells (side by side, and corner to corner with `diagonal`): which piece each cell
 * is in (`of`: 0 for a cell that isn't one of them, else a piece's number, from 1 in the order their first cells
 * come, rows from the top), how many cells each is, and its first cell.
 */
final class Pieces(cells: Cells, diagonal: Boolean) {
  private val width = cells.width
  private val height = cells.height
  val of: Array[Int] = new Array[Int](cells.set.length)
  private var sizes = new Array[Int](64)
  private var firsts = new Array[Int](64)
  private var made = 0

  {
    val steps = if (diagonal) 8 else 4
    val queue = new Array[Int](cells.count)
    var from = 0
    while (from < cells.set.length) {
      if (cells.set(from) && of(from) == 0) {
        made += 1
        if (made == sizes.length) { sizes = java.util.Arrays.copyOf(sizes, made * 2); firsts = java.util.Arrays.copyOf(firsts, made * 2) }
        firsts(made) = from
        of(from) = made
        queue(0) = from
        var head = 0
        var tail = 1
        while (head < tail) {
          val at = queue(head)
          head += 1
          val x = at % width
          val y = at / width
          var s = 0
          while (s < steps) {
            val nx = x + Cells.StepX(s)
            val ny = y + Cells.StepY(s)
            if (nx >= 0 && ny >= 0 && nx < width && ny < height) {
              val to = ny * width + nx
              if (cells.set(to) && of(to) == 0) { of(to) = made; queue(tail) = to; tail += 1 }
            }
            s += 1
          }
        }
        sizes(made) = tail
      }
      from += 1
    }
  }

  /** How many pieces: they are numbered 1 to this. */
  def count: Int = made
  def sizeOf(piece: Int): Int = sizes(piece)
  /** A piece's first cell, rows from the top, as (x, y). */
  def firstOf(piece: Int): (Int, Int) = (firsts(piece) % width, firsts(piece) / width)
  /** The biggest piece, the first of them if several are; 0 if there is none. */
  def biggest: Int = {
    var best = 0
    var p = 1
    while (p <= made) { if (best == 0 || sizes(p) > sizes(best)) best = p; p += 1 }
    best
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
 *
 * On flat arrays ([[Cells]], [[Pieces]]) since 2026-12-11, and held then to what it said as rows of rows of
 * pairs, fault for fault, on every map in worlds/ and on thousands made at random to have faults: a zone of
 * 3,200 cells a side takes it a second or two and a few hundred megabytes.
 */
object MapRoom {
  val Room = 3
  val Lane = 5
  val Lone = 2
  val Alcove = 48

  def problems(w: WorldData): List[String] = problemsOf(Cells.walkable(w))

  /** The faults of a map whose open ground is `walk`. */
  def problemsOf(walk: Cells): List[String] = {
    val (width, height, cells) = (walk.width, walk.height, walk.set.length)
    val out = List.newBuilder[String]

    val roomy = reach(walk, Room)
    var tight = 0
    var i = 0
    while (i < cells) { if (walk.set(i) && !roomy.set(i)) tight += 1; i += 1 }
    if (tight > 0)
      out += s"$tight cells of tight ground (a gap or a path under $Room cells wide), e.g. ${Cells.written(walk, c => walk.set(c) && !roomy.set(c))}"

    // The lanes are measured with the lone props taken away
    val cover = new Cells(width, height)
    i = 0
    while (i < cells) { cover.set(i) = !walk.set(i); i += 1 }
    val props = new Pieces(cover, diagonal = true)
    val without = walk.copy
    i = 0
    while (i < cells) { if (cover.set(i) && props.sizeOf(props.of(i)) <= Lone) without.set(i) = true; i += 1 }
    val lanes = reach(without, Lane)
    val off = new Cells(width, height)
    i = 0
    while (i < cells) { off.set(i) = walk.set(i) && !lanes.set(i); i += 1 }
    val behind = new Pieces(off, diagonal = false)
    var (places, of) = (0, 0)
    val first = new StringBuilder
    var p = 1
    while (p <= behind.count) {
      if (behind.sizeOf(p) > Alcove) {
        if (places < 4) { if (places > 0) first.append(' '); first.append(behind.firstOf(p).toString) }
        places += 1
        of += behind.sizeOf(p)
      }
      p += 1
    }
    if (places > 0) out += s"$of cells in $places places are reached only by a way under $Lane cells wide, e.g. $first"
    out.result()
  }

  /** The roomy ground: what a player keeping a 3x3 of open ground round them reaches. */
  def roomy(w: WorldData): Cells = reach(Cells.walkable(w), Room)

  /** What can be reached keeping n cells of open ground round oneself: every cell of the n x n
    * blocks of the biggest joined-up piece of the cells that have one. */
  private def reach(walk: Cells, n: Int): Cells = {
    val (w, h) = (walk.width, walk.height)
    val k = n / 2
    // The spine: the cells with n by n of open ground round them. A cell has n of it along its row if the
    // run of open cells ending k to its right is n long or more, and n by n if n rows running have that
    val along = new Array[Boolean](w * h)
    var y = 0
    while (y < h) {
      var run = 0
      var x = 0
      while (x < w) {
        run = if (walk.set(y * w + x)) run + 1 else 0
        if (run >= n) along(y * w + x - k) = true
        x += 1
      }
      y += 1
    }
    val spine = new Cells(w, h)
    var x = 0
    while (x < w) {
      var run = 0
      y = 0
      while (y < h) {
        run = if (along(y * w + x)) run + 1 else 0
        if (run >= n) spine.set((y - k) * w + x) = true
        y += 1
      }
      x += 1
    }
    val pieces = new Pieces(spine, diagonal = true)
    val out = new Cells(w, h)
    val biggest = pieces.biggest
    if (biggest != 0) {
      // every cell of the n by n round each cell of it (which is on the map: a spine's cell is k in from
      // every edge): n along the row, and then n down the column from each of those
      java.util.Arrays.fill(along, false)
      var i = 0
      while (i < along.length) {
        if (pieces.of(i) == biggest) { var d = -k; while (d <= k) { along(i + d) = true; d += 1 } }
        i += 1
      }
      i = 0
      while (i < along.length) {
        if (along(i)) { var d = -k; while (d <= k) { out.set(i + d * w) = true; d += 1 } }
        i += 1
      }
    }
    out
  }
}

/**
 * A zone's camps, where its mobs live (design/mmo.md, *Mobs*; scripts/map_audit.py's camp_problems,
 * measured here on the maps the game loads): every camp names a mob there is and holds one or more;
 * its disc is on the zone's own ground and mostly open (`Open` of it), with open ground all round
 * its middle and a cell with open ground all round it for each of its mobs; no two overlap; and
 * none has its middle within `Clear` cells of a spawn point or of where an arrival through a gate
 * stands: a mob goes after nobody further than Mob.LeashCells from its camp's middle, so nobody
 * comes into the zone, or back from a death, in reach of one. And one of its own, measured against
 * the mobs' own numbers: no two camps so near that a fight at one, kept inside its leash, is in
 * reach of the other's mobs (`reach`).
 */
object ZoneCamps {
  val Open = 0.75
  val Clear = 45

  private def cells(c: Camp): Seq[(Int, Int)] =
    for (dy <- -c.radius to c.radius; dx <- -c.radius to c.radius if dx * dx + dy * dy <= c.radius * c.radius) yield (c.x + dx, c.y + dy)

  private def openRound(w: WorldData, x: Int, y: Int): Boolean =
    (-1 to 1).forall(dy => (-1 to 1).forall(dx => w.isTileWalkable(x + dx, y + dy)))

  def problems(w: WorldData): List[String] = {
    val out = List.newBuilder[String]
    assert(Clear > Mob.LeashCells + 10, "a camp is kept further from an arrival than its mobs go")
    val keepOff = w.spawnPoints.map(p => (p.getX, p.getY, "a spawn point")) ++
      w.gates.map(g => (g.arriveX, g.arriveY, s"the ${g.name} gate's arrival"))
    for ((c, i) <- w.camps.zipWithIndex) {
      val at = s"camp at (${c.x},${c.y})"
      if (CharacterDef.mobNamed(c.mob) == null || c.count < 1 || c.radius < 2) out += s"$at: no mob there is, none of them, or no room"
      else if (cells(c).exists { case (x, y) => !w.inPlay(x, y) }) out += s"$at: its disc runs off the zone's ground"
      else {
        val share = cells(c).count { case (x, y) => w.isTileWalkable(x, y) }.toDouble / cells(c).size
        if (share < Open) out += f"$at: only ${100 * share}%.0f%% of its disc is open ground"
        val homes = cells(c).filter { case (x, y) => openRound(w, x, y) }
        if (!homes.contains((c.x, c.y))) out += s"$at: no open ground all round its middle"
        if (homes.size < c.count) out += s"$at: room for ${homes.size} of its ${c.count} mobs"
        keepOff.find { case (x, y, _) => Math.hypot(c.x - x, c.y - y) < Clear }.foreach { case (x, y, what) =>
          out += s"$at: ${Math.hypot(c.x - x, c.y - y).round} cells from $what at ($x,$y)"
        }
        for (o <- w.camps.take(i)) {
          val d = Math.hypot(c.x - o.x, c.y - o.y)
          if (d < c.radius + o.radius) out += s"$at: overlaps the camp at (${o.x},${o.y})"
          else if (CharacterDef.mobNamed(o.mob) != null && d < Mob.LeashCells + Math.max(reach(c), reach(o)))
            out += f"$at: $d%.0f cells from the camp at (${o.x},${o.y}): a fight at one is in reach of the other"
        }
      }
    }
    out.result()
  }

  /** How far from its camp's middle a mob that has strolled as far as it goes sets upon anyone: its
    * home is in the camp's disc, a stroll goes up to Mob.StrollCells either way from there, and from
    * where it stands it goes after whoever is within its `aggroCells`. A player fighting one camp
    * stays within its leash (Mob.LeashCells) or its mobs give up, so two camps this far apart and
    * the leash keep every fight at one out of the other's reach (scripts/generate_realm.py's
    * CAMP_APART keeps to it; map_audit.py can't, knowing nothing of the mobs). */
  def reach(c: Camp): Double =
    c.radius + Mob.StrollCells * Math.sqrt(2) + CharacterDef.mobNamed(c.mob).mob.aggroCells
}

/**
 * Where a zone's people stand (worlds/realm/: scripts/generate_realm.py's `place_npcs`, whose
 * map_audit.npc_problems these are, measured here on the maps the game loads; design/mmo.md,
 * *Quests*): each is someone the game knows, on the zone's own ground with open ground `Room` cells
 * all round them (walked round, and seen whole) and `Clear` cells or more from every spawn point
 * (nobody comes back from a death standing on one); in its town, within `Reach` cells of the middle of
 * a region (where anyone would look for them), or out in its wilds, in no region, in a land its camps
 * name (`Npc.area`); `FromCamps` cells or more from every camp's middle and every spot for its chest
 * (whoever stands within a talk of them is outside every camp's leash, `Mob.LeashCells`); no two
 * within `Apart` of each other (whom a player stands by is never in doubt); and someone out in the wilds
 * with `CampsNear` camps or more of the land they stand in within `CampsWithin` cells (all of them, in a
 * land with fewer): their quest is an errand of minutes from where they stand, however wide the land
 * (a zone four times as wide has lands a thousand cells across: plans/mmo-bigger-world-6-play.md).
 */
object ZoneNpcs {
  val Room = 2
  val Clear = 3
  val Reach = 30
  val FromCamps = 35
  val Apart = 9
  val CampsNear = 4
  val CampsWithin = 400

  def problems(w: WorldData): List[String] = {
    val out = List.newBuilder[String]
    val lands = w.camps.flatMap(c => Option(c.area)).toSet
    for ((n, i) <- w.npcs.zipWithIndex) {
      val at = s"${n.npc} at (${n.x},${n.y})"
      if (n.who == null) out += s"$at: nobody the game knows"
      if (!w.inPlay(n.x, n.y)) out += s"$at: off the zone's ground"
      else {
        if (!(-Room to Room).forall(dy => (-Room to Room).forall(dx => w.isTileWalkable(n.x + dx, n.y + dy))))
          out += s"$at: no open ground $Room cells all round them"
        w.spawnPoints.find(p => Math.hypot(n.x - p.getX, n.y - p.getY) < Clear).foreach(p =>
          out += s"$at: ${Math.hypot(n.x - p.getX, n.y - p.getY).round} cells from the spawn point at (${p.getX},${p.getY})")
        if (!n.inTheWilds) {
          if (!w.regions.exists(r => Math.hypot(n.x - r.x, n.y - r.y) <= Math.min(Reach, r.radius)))
            out += s"$at: not within $Reach cells of the middle of a region"
        } else {
          if (w.regions.exists(r => Math.hypot(n.x - r.x, n.y - r.y) <= r.radius))
            out += s"$at: says they stand out in the ${n.area}, and stands in a region"
          if (lands.nonEmpty && !lands.contains(n.area)) out += s"$at: stands in the ${n.area}, which no camp of the zone's names"
          else {
            val ofLand = w.camps.filter(_.area == n.area)
            val near = ofLand.count(c => Math.hypot(n.x - c.x, n.y - c.y) <= CampsWithin)
            val wanted = Math.min(CampsNear, ofLand.size)
            if (near < wanted) out += s"$at: $near camps of the ${n.area} within $CampsWithin cells, $wanted wanted"
          }
        }
        for (c <- w.camps if Math.hypot(n.x - c.x, n.y - c.y) < FromCamps)
          out += s"$at: ${Math.hypot(n.x - c.x, n.y - c.y).round} cells from the camp at (${c.x},${c.y})"
        for (c <- w.chestSpots if Math.hypot(n.x - c.x, n.y - c.y) < FromCamps)
          out += s"$at: ${Math.hypot(n.x - c.x, n.y - c.y).round} cells from the spot for its chest at (${c.x},${c.y})"
        for (o <- w.npcs.take(i) if Math.hypot(n.x - o.x, n.y - o.y) < Apart)
          out += s"$at: within $Apart cells of ${o.npc} at (${o.x},${o.y})"
      }
    }
    out.result()
  }
}

/**
 * Where a zone's chest of gold may stand (worlds/realm/: scripts/generate_realm.py's `place_chests`,
 * whose map_audit.chest_problems these are, measured here on the maps the game loads; design/mmo.md,
 * *The chest*): each spot on the zone's own ground, its disc (where the chest's guards live:
 * Chest.GuardCells) mostly open, open ground Chest.GuardsClearCells all round the chest itself and
 * room for its guards beyond that; `Clear` cells from every spawn point and gate's arrival, as a camp
 * is; `FromCamps` from every camp's middle; `Apart` from every other spot; `Fewest` of them at the
 * least in a zone that has any.
 */
object ZoneChests {
  val Open = 0.75
  val Clear = ZoneCamps.Clear
  val FromCamps = 40
  val Apart = 80
  val Fewest = 5

  private def cells(s: ChestSpot): Seq[(Int, Int)] = {
    val r = Chest.GuardCells
    for (dy <- -r to r; dx <- -r to r if dx * dx + dy * dy <= r * r) yield (s.x + dx, s.y + dy)
  }

  private def openRound(w: WorldData, x: Int, y: Int): Boolean =
    (-1 to 1).forall(dy => (-1 to 1).forall(dx => w.isTileWalkable(x + dx, y + dy)))

  /** The cells a chest's guards may live on, as the server takes them (its Mobs.homesOf). */
  def homes(w: WorldData, s: ChestSpot): Seq[(Int, Int)] =
    cells(s).filter { case (x, y) => Math.max(Math.abs(x - s.x), Math.abs(y - s.y)) > Chest.GuardsClearCells && openRound(w, x, y) }

  def problems(w: WorldData): List[String] = {
    val out = List.newBuilder[String]
    // (not a wonder's door down into its adventure: it is at its wonder, which keeps its own distance from them,
    // as map_audit.chest_problems has it)
    val keepOff = w.spawnPoints.map(p => (p.getX, p.getY, "a spawn point")) ++
      w.gates.filterNot(g => g.door && !WorldRegistry.MmoBuildings.contains(g.name))
        .map(g => (g.arriveX, g.arriveY, s"the ${g.name} gate's arrival"))
    for ((s, i) <- w.chestSpots.zipWithIndex) {
      val at = s"chest spot at (${s.x},${s.y})"
      // One more than the nearest camp has, of its kind (Chest.guardedLike; map_audit.chest_guards)
      val guards = Chest.guards(Option(Chest.guardedLike(w.camps, s.x, s.y)).map(_.count).getOrElse(0))
      if (cells(s).exists { case (x, y) => !w.inPlay(x, y) }) out += s"$at: off the zone's ground"
      else {
        val share = cells(s).count { case (x, y) => w.isTileWalkable(x, y) }.toDouble / cells(s).size
        if (share < Open) out += f"$at: only ${100 * share}%.0f%% of its disc is open ground"
        val r = Chest.GuardsClearCells
        if (!(-r to r).forall(dy => (-r to r).forall(dx => w.isTileWalkable(s.x + dx, s.y + dy))))
          out += s"$at: no open ground $r cells all round it"
        val room = homes(w, s).size
        if (room < guards) out += s"$at: room for $room of its $guards guards"
        keepOff.find { case (x, y, _) => Math.hypot(s.x - x, s.y - y) < Clear }.foreach { case (x, y, what) =>
          out += s"$at: ${Math.hypot(s.x - x, s.y - y).round} cells from $what at ($x,$y)"
        }
        w.camps.find(c => Math.hypot(s.x - c.x, s.y - c.y) < FromCamps).foreach(c =>
          out += f"$at: ${Math.hypot(s.x - c.x, s.y - c.y)}%.0f cells from the camp at (${c.x},${c.y})")
        w.chestSpots.take(i).find(o => Math.hypot(s.x - o.x, s.y - o.y) < Apart).foreach(o =>
          out += f"$at: ${Math.hypot(s.x - o.x, s.y - o.y)}%.0f cells from the spot at (${o.x},${o.y})")
      }
    }
    if (w.chestSpots.nonEmpty && w.chestSpots.size < Fewest) out += s"only ${w.chestSpots.size} spots for its chest: $Fewest at the least"
    out.result()
  }
}

/**
 * A zone's wonders and the landmarks standing in them (scripts/map_audit.py's wonder_problems, on the maps
 * the game loads; design/mmo.md, *Wonders*): each wonder's disc on the zone's own ground, `FromTown` cells out
 * past its region's rim and `Apart` from the zone's other; each landmark of a kind the landmarks' index has
 * (sprites/landmarks/landmarks.json, which scripts/generate_landmarks.py writes and the client draws by), in a
 * wonder, every cell it stands on [[Tile.Footing]] and every cell it passes over open ground; and no footing
 * anywhere with no landmark standing on it.
 */
object ZoneWonders {
  val FromTown = 60
  val Apart = 150
  /** A camp's middle is this far out from a wonder's edge (generate_realm.py's CAMP_FROM_WONDER): a mob's leash. */
  val FromCamps = 30

  /** What each kind of landmark stands on and passes over, each cell from its anchor. */
  lazy val index: Map[String, (Seq[(Int, Int)], Seq[(Int, Int)])] = {
    val reader = new java.io.FileReader("sprites/landmarks/landmarks.json")
    try {
      val marks = com.google.gson.JsonParser.parseReader(reader).getAsJsonObject.getAsJsonObject("landmarks")
      def cells(o: com.google.gson.JsonObject, key: String): Seq[(Int, Int)] =
        if (!o.has(key)) Nil
        else {
          val a = o.getAsJsonArray(key)
          (0 until a.size()).map { i => val c = a.get(i).getAsJsonArray; (c.get(0).getAsInt, c.get(1).getAsInt) }
        }
      val out = Map.newBuilder[String, (Seq[(Int, Int)], Seq[(Int, Int)])]
      val it = marks.entrySet().iterator()
      while (it.hasNext) {
        val e = it.next()
        out += e.getKey -> ((cells(e.getValue.getAsJsonObject, "cells"), cells(e.getValue.getAsJsonObject, "under")))
      }
      out.result()
    } finally reader.close()
  }

  /** The cells of the map a landmark stands on. */
  def cellsOf(m: Landmark): Seq[(Int, Int)] = index(m.kind)._1.map { case (dx, dy) => (m.x + dx, m.y + dy) }

  /** A kind of curio as the index says it (design/mmo.md, *Curios*; scripts/generate_landmarks.py's `curio`): the
    * zone it is of, how many of it the zone has at the most, and whether it stands out in the water. */
  final case class Curio(zone: String, many: Int, afloat: Boolean)

  /** The kinds of landmark that are curios: the small things scattered over a zone's wilds, in no wonder. */
  lazy val curios: Map[String, Curio] = {
    val reader = new java.io.FileReader("sprites/landmarks/landmarks.json")
    try {
      val marks = com.google.gson.JsonParser.parseReader(reader).getAsJsonObject.getAsJsonObject("landmarks")
      val out = Map.newBuilder[String, Curio]
      val it = marks.entrySet().iterator()
      while (it.hasNext) {
        val e = it.next()
        val o = e.getValue.getAsJsonObject
        if (o.has("curio")) {
          val c = o.getAsJsonObject("curio")
          out += e.getKey -> Curio(o.get("zone").getAsString, c.get("many").getAsInt, c.get("on").getAsString == "water")
        }
      }
      out.result()
    } finally reader.close()
  }

  /** How far a curio stands from things (scripts/generate_realm.py's CURIO_*): open ground this far all round
    * what it stands on, this far from the next curio, from its region's rim, from a camp's middle and out from
    * a wonder's edge. */
  val CurioClear = 5
  val CurioApart = 34
  /** A kind's `many` is how many of it there are to this much ground of the lands it stands in (CURIO_GROUND). */
  val CurioGround = 300000
  val CurioFromRegion = 16
  val CurioFromCamps = 16
  val CurioFromWonder = 16

  def problems(w: WorldData): List[String] = {
    val out = List.newBuilder[String]
    for ((o, i) <- w.wonders.zipWithIndex) {
      val at = s"the wonder ${o.name} at (${o.x},${o.y})"
      val r = o.radius
      if (!(w.inPlay(o.x - r, o.y - r) && w.inPlay(o.x + r, o.y + r))) out += s"$at: off the zone's ground"
      for (reg <- w.regions) {
        val d = reg.distanceFromEdge(o.x, o.y) - r
        if (d < FromTown) out += f"$at: $d%.0f cells from ${reg.name}'s rim: $FromTown at the least"
      }
      w.wonders.take(i).find(p => Math.hypot(o.x - p.x, o.y - p.y) < Apart).foreach(p =>
        out += f"$at: ${Math.hypot(o.x - p.x, o.y - p.y)}%.0f cells from ${p.name}: $Apart at the least")
    }
    val stood = new Cells(w.width, w.height)
    for (m <- w.landmarks) {
      val at = s"the landmark ${m.kind} at (${m.x},${m.y})"
      index.get(m.kind) match {
        case None => out += s"$at: no landmark of that kind"
        case Some((cells, under)) =>
          // a curio stands anywhere but in a wonder; anything else, in one
          val inside = w.wonders.exists(_.contains(m.x, m.y))
          if (curios.contains(m.kind) && inside) out += s"$at: a curio standing in a wonder"
          else if (!curios.contains(m.kind) && !inside) out += s"$at: in no wonder"
          val on = cells.map { case (dx, dy) => (m.x + dx, m.y + dy) }
          for ((x, y) <- on if x >= 0 && y >= 0 && x < w.width && y < w.height) stood.set(y * w.width + x) = true
          on.find { case (x, y) => !w.inPlay(x, y) || (w.getTile(x, y) ne Tile.Footing) }.foreach { case (x, y) =>
            out += s"$at: the cell ($x,$y) it stands on is not footing" }
          under.map { case (dx, dy) => (m.x + dx, m.y + dy) }.find { case (x, y) => !w.isTileWalkable(x, y) }.foreach { case (x, y) =>
            out += s"$at: the cell ($x,$y) it passes over is not open ground" }
      }
    }
    var bare = 0
    var y = 0
    while (y < w.height) {
      val row = w.tiles(y)
      var x = 0
      while (x < w.width) { if ((row(x) eq Tile.Footing) && !stood.set(y * w.width + x)) bare += 1; x += 1 }
      y += 1
    }
    if (bare > 0) out += s"$bare cells of footing with no landmark standing on them"
    out.result()
  }
}

/**
 * A zone of the MMO's world (worlds/realm/: scripts/generate_realm.py, whose map_audit.gate_problems
 * and pair_problems these are, measured here on the maps the game loads): its gates, and the border
 * round it.
 *
 *  - gates: every pad is open ground lying against one edge of the zone's own ground (WorldData.play:
 *    its map goes on past that edge, the apron it shows of the zone across); an arrival through it
 *    stands on open ground with a cell of it all round, clear of every pad, on the roomy ground, a few
 *    cells in from its pad
 *  - walked: a walk from the zone's ground reaches the edge of it only on a pad, and gets onto every pad
 *  - shot: nothing flies from the zone's ground to an edge it shares with a neighbour (one a pad lies
 *    against) but through a pad: no line of cells a shot flies over (open ground, water, lava) joins
 *    them, even corner to corner. The sea at the world's edge is flown over, as it always was
 *  - paired: the gate it leads to leads back to it, its pad across the line from this one's
 *
 * A building's door ([[Gate.door]]) is a gate through no border: its pad is one more for a walk to go
 * round here, and the rest of it is [[ZoneDoors]]'.
 */
object ZoneBorders {
  private val Facing = Map("east" -> "west", "west" -> "east", "north" -> "south", "south" -> "north")

  /** The edge of the zone's own ground a gate's pad lies against, if it lies against exactly one. */
  def sideOf(g: Gate, w: WorldData): Option[String] = {
    val sides = Seq("west" -> (g.padX == w.playX), "east" -> (g.padX + g.padWidth == w.playX + w.playWidth),
      "north" -> (g.padY == w.playY), "south" -> (g.padY + g.padHeight == w.playY + w.playHeight)).collect { case (s, true) => s }
    if (sides.size == 1) Some(sides.head) else None
  }

  private def padCells(g: Gate): Seq[(Int, Int)] =
    for (y <- g.padY until g.padY + g.padHeight; x <- g.padX until g.padX + g.padWidth) yield (x, y)

  private def onMap(w: WorldData, x: Int, y: Int): Boolean = x >= 0 && y >= 0 && x < w.width && y < w.height

  def gateProblems(w: WorldData): List[String] = {
    val out = List.newBuilder[String]
    val roomy = MapRoom.roomy(w)
    if (w.gates.map(_.name).distinct.size != w.gates.size) out += "two gates of one name"
    for (g <- w.gates if !g.door) {
      if (g.padWidth < 1 || g.padHeight < 1 || padCells(g).exists { case (x, y) => !onMap(w, x, y) || !w.isTileWalkable(x, y) })
        out += s"gate ${g.name}: its pad isn't all open ground on the map"
      else if (sideOf(g, w).isEmpty) out += s"gate ${g.name}: its pad doesn't lie against one edge of the zone's ground"
      val round = for (dy <- -1 to 1; dx <- -1 to 1) yield (g.arriveX + dx, g.arriveY + dy)
      if (round.exists { case (x, y) => !w.isTileWalkable(x, y) || w.gateAt(x, y) != null })
        out += s"gate ${g.name}: an arrival at (${g.arriveX},${g.arriveY}) has no open ground clear of the pads all round it"
      else if (!roomy.at(g.arriveX, g.arriveY))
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
    val walked = new Cells(w.width, w.height)
    walked.set(start.getY * w.width + start.getX) = true
    Cells.spread(walked, Cells.of(w)((x, y) => w.isTileWalkable(x, y) && !onPad(x, y)), diagonal = false)
    val (x0, y0, x1, y1) = (w.playX, w.playY, w.playX + w.playWidth - 1, w.playY + w.playHeight - 1)
    def onEdge(i: Int): Boolean = { val x = i % w.width; val y = i / w.width; x == x0 || y == y0 || x == x1 || y == y1 }
    val leaks = count(walked, onEdge)
    if (leaks > 0) out += s"$leaks cells of the edge of the zone's ground are walked to past the pads, e.g. ${Cells.written(walked, i => walked.set(i) && onEdge(i))}"
    for (g <- w.gates if !g.door && !padCells(g).exists { case (x, y) =>
      Seq((1, 0), (-1, 0), (0, 1), (0, -1)).exists { case (dx, dy) => walked.at(x + dx, y + dy) } })
      out += s"gate ${g.name}: its pad can't be walked onto from the zone's ground"
    // Shot: from that ground, over whatever a shot flies over, corner to corner too, past no pad
    val cut = w.gates.filterNot(_.door).flatMap(sideOf(_, w)).toSet
    val (west, east, north, south) = (cut("west"), cut("east"), cut("north"), cut("south"))
    def onCut(i: Int): Boolean = { val x = i % w.width; val y = i / w.width; (west && x == x0) || (east && x == x1) || (north && y == y0) || (south && y == y1) }
    val flown = walked.copy
    Cells.spread(flown, Cells.of(w)((x, y) => !w.stopsProjectile(x, y) && !onPad(x, y)), diagonal = true)
    val shot = count(flown, onCut)
    if (shot > 0)
      out += s"$shot cells of an edge the zone shares with a neighbour can be shot to past the pads, e.g. ${Cells.written(flown, i => flown.set(i) && onCut(i))}"
    out.result()
  }

  /** How many of `cells` are ones `is` says (by their place in its array). */
  private def count(cells: Cells, is: Int => Boolean): Int = {
    var n = 0
    var i = 0
    while (i < cells.set.length) { if (cells.set(i) && is(i)) n += 1; i += 1 }
    n
  }

  /** Each gate of `zone` against the one it leads to: leading back, and its pad across the line from
    * this one's, in the world's cells (`origins`: where each zone's map begins in them; two zones
    * side by side begin together along their line unless one has the sea's margin at an end of it
    * and the other a border). */
  def pairProblems(zone: String, w: WorldData, zones: Map[String, WorldData], origins: Map[String, (Int, Int)]): List[String] = {
    val out = List.newBuilder[String]
    for (g <- w.gates if !g.door) zones.get(g.to) match {
      case None => out += s"gate ${g.name}: it leads to ${g.to}, which isn't a zone"
      case Some(there) =>
        val pair = there.gate(g.toGate)
        if (pair == null) out += s"gate ${g.name}: ${g.to} has no gate ${g.toGate}"
        else if (pair.to != zone || pair.toGate != g.name)
          out += s"gate ${g.name}: ${g.to}'s gate ${g.toGate} leads to ${pair.to}'s ${pair.toGate}, not back"
        else {
          val mine = sideOf(g, w)
          val ((ox, oy), (tx, ty)) = (origins(zone), origins(g.to))
          val across = mine match {
            case Some("east") | Some("west") => (oy + g.padY, g.padHeight) == ((ty + pair.padY, pair.padHeight))
            case Some(_) => (ox + g.padX, g.padWidth) == ((tx + pair.padX, pair.padWidth))
            case None => false
          }
          if (!across || sideOf(pair, there) != mine.map(Facing))
            out += s"gate ${g.name}: its pad isn't across the line from ${g.to}'s gate ${g.toGate}"
        }
    }
    out.result()
  }
}

/**
 * A town's doors into its buildings, and each building's inside (design/mmo.md, *Buildings*;
 * scripts/map_audit.py's door_problems, measured here on the maps the game loads: scripts/generate_realm.py
 * stands the buildings and their doors, scripts/generate_interiors.py makes the insides).
 *
 *  - a town: its doors ([[Gate.door]]) are three, the shop's, the tavern's and the bank's, in that
 *    order after its gates through its borders, each leading to its inside's door out (`<town>_<building>`'s
 *    `Out`) and that one back to it; each pad is threshold, 3 along the wall it stands before by 2 out
 *    from it, that wall a +x or +y face of a building (the faces drawn), on the roomy ground (no pad in
 *    a nook) and walked onto from the zone's ground; the building's sign stands beside it; and an
 *    arrival through it stands on open ground clear of every pad, on the roomy ground, a few cells
 *    (`Arrive`) out from it
 *  - an inside: a room with one gate, a door called `Out`, leading back to its town's door of its
 *    building's name; its pad a doorway of threshold three wide against the map's edge; an arrival as
 *    a town's; left only by that door (no walk from its floor, and no shot, reaches the map's edge but
 *    through it); one region, its floor, taking in every cell of it; `Spawns` spawn points or more,
 *    each with open floor all round it and `SpawnClear` cells or more from its door
 */
object ZoneDoors {
  val Out = "door"
  val Arrive = 8
  val Spawns = 4
  val SpawnClear = 4
  /** One of an inside's people stands this far from every spawn point (map_audit.NPC_CLEAR). */
  val NpcClear = 3

  def signOf(building: String): Tile = building match {
    case "tavern" => Tile.TavernSign
    case "shop" => Tile.ShopSign
    case "bank" => Tile.BankSign
    case _ => null
  }

  private def padCells(g: Gate): Seq[(Int, Int)] =
    for (y <- g.padY until g.padY + g.padHeight; x <- g.padX until g.padX + g.padWidth) yield (x, y)

  private val Steps = Seq((1, 0), (-1, 0), (0, 1), (0, -1))

  /** The ground a walk from the first spawn point on open ground reaches, past no pad. */
  private def walked(w: WorldData): Cells = {
    val seen = new Cells(w.width, w.height)
    w.spawnPoints.find(p => w.isTileWalkable(p.getX, p.getY) && w.gateAt(p.getX, p.getY) == null).foreach { p =>
      seen.set(p.getY * w.width + p.getX) = true
      Cells.spread(seen, Cells.of(w)((x, y) => w.isTileWalkable(x, y) && w.gateAt(x, y) == null), diagonal = false)
    }
    seen
  }

  private def walkedOnto(w: WorldData, seen: Cells, g: Gate): Boolean =
    padCells(g).exists { case (x, y) => Steps.exists { case (dx, dy) => seen.at(x + dx, y + dy) } }

  private def arrivalProblems(at: String, w: WorldData, g: Gate, roomy: Cells): List[String] = {
    val round = for (dy <- -1 to 1; dx <- -1 to 1) yield (g.arriveX + dx, g.arriveY + dy)
    if (round.exists { case (x, y) => !w.isTileWalkable(x, y) || w.gateAt(x, y) != null })
      List(s"$at: an arrival at (${g.arriveX},${g.arriveY}) has no open ground clear of the pads all round it")
    else if (!roomy.at(g.arriveX, g.arriveY)) List(s"$at: an arrival at (${g.arriveX},${g.arriveY}) stands off the roomy ground")
    else {
      val off = padCells(g).map { case (x, y) => Math.max(Math.abs(x - g.arriveX), Math.abs(y - g.arriveY)) }.min
      if (off > Arrive) List(s"$at: an arrival at (${g.arriveX},${g.arriveY}) stands $off cells from its pad, more than a few") else Nil
    }
  }

  private def pairProblems(at: String, zone: String, g: Gate, others: Map[String, WorldData], there: String, its: String): List[String] =
    others.get(there) match {
      case None => List(s"$at: it leads to $there, which isn't a zone")
      case Some(o) =>
        val pair = o.gate(its)
        if (pair == null || !pair.door) List(s"$at: $there has no door $its")
        else if (pair.to != zone || pair.toGate != g.name) List(s"$at: $there's door $its leads to ${pair.to}'s ${pair.toGate}, not back")
        else Nil
    }

  /** A zone's doors into its town's buildings (named for them), apart from its wonders' doors into their adventures. */
  def buildingDoors(w: WorldData): Seq[Gate] = w.doors.filter(d => WorldRegistry.MmoBuildings.contains(d.name))
  def waysDown(w: WorldData): Seq[Gate] = w.doors.filterNot(d => WorldRegistry.MmoBuildings.contains(d.name))

  /** How far past a wonder's edge its door may stand, where its way comes to it (generate_realm.ADVENTURE_BEYOND). */
  val Beyond = 10

  /** The wonder a door down stands at: the nearest, in it or within [[Beyond]] of its edge; null for none. */
  def wonderOf(w: WorldData, g: Gate): com.gridgame.common.model.Region =
    w.wonders.filter(o => Math.hypot(g.padX + 1 - o.x, g.padY - o.y) <= o.radius + Beyond)
      .sortBy(o => Math.hypot(g.padX + 1 - o.x, g.padY - o.y) - o.radius).headOption.orNull

  def townProblems(zone: String, w: WorldData, insides: Map[String, WorldData]): List[String] = {
    val out = List.newBuilder[String]
    val doors = buildingDoors(w)
    if (doors.map(_.name) != WorldRegistry.MmoBuildings)
      out += s"its doors are ${doors.map(_.name).mkString(", ")}: a town has ${WorldRegistry.MmoBuildings.mkString(", ")}, in that order"
    if (!w.gates.dropWhile(!_.door).forall(_.door)) out += "a gate through a border comes after its doors: the doors come last"
    if (w.doors.map(_.name) != doors.map(_.name) ++ waysDown(w).map(_.name))
      out += "a door into an adventure comes before a building's: its buildings' doors come first"
    val roomy = MapRoom.roomy(w)
    val seen = walked(w)
    for (g <- doors) {
      val at = s"the ${g.name}'s door"
      val inside = WorldRegistry.mmoInterior(zone, g.name)
      if (g.to != inside || g.toGate != Out) out += s"$at: it leads to ${g.to}'s ${g.toGate}, not $inside's $Out"
      if (g.sky != null) out += s"$at: it names a sky, which no light turns toward through a door"
      if (Seq(g.padWidth, g.padHeight).sorted != Seq(2, 3)) out += s"$at: its pad is ${g.padWidth} by ${g.padHeight}, not 3 along its wall by 2 out from it"
      if (padCells(g).exists { case (x, y) => !w.inPlay(x, y) || (w.getTile(x, y) ne Tile.Threshold) })
        out += s"$at: its pad isn't all threshold on the zone's ground"
      else {
        // before a wall the camera sees: a building's +y face (the row before a pad 3 wide) or its +x face
        val back = if (g.padWidth == 3) (g.padX until g.padX + 3).map(x => (x, g.padY - 1)) else (g.padY until g.padY + g.padHeight).map(y => (g.padX - 1, y))
        if (back.exists { case (x, y) => w.isTileWalkable(x, y) }) out += s"$at: its pad lies against no wall facing +x or +y, which is where a door is seen"
        if (padCells(g).exists { case (x, y) => !roomy.at(x, y) }) out += s"$at: its pad is in a nook, off the roomy ground"
        if (!walkedOnto(w, seen, g)) out += s"$at: its pad can't be walked onto from the zone's ground"
        val beside = (for (y <- g.padY - 1 to g.padY + g.padHeight; x <- g.padX - 1 to g.padX + g.padWidth) yield (x, y)).filterNot(padCells(g).contains)
        if (!beside.exists { case (x, y) => w.getTile(x, y) eq signOf(g.name) }) out += s"$at: no sign of a ${g.name} beside it"
        out ++= arrivalProblems(at, w, g, roomy)
        out ++= pairProblems(at, zone, g, insides, inside, Out)
      }
    }
    out.result()
  }

  /** A zone's wonders' doors down into their adventures (design/mmo.md, *Adventures*), as map_audit.py's
    * _adventure_door_problems: each named for its wonder and leading to its adventure's door out, standing in that
    * wonder, its pad three by two of the gates' rune floor on the roomy ground and walked onto, an arrival a few cells
    * off it, no sky, and paired with its hall's door (in `halls`). */
  def adventureDoorProblems(zone: String, w: WorldData, halls: Map[String, WorldData]): List[String] = {
    val out = List.newBuilder[String]
    val roomy = MapRoom.roomy(w)
    val seen = walked(w)
    for (g <- waysDown(w)) {
      val at = s"the door into the adventure beneath ${g.name}"
      val hall = WorldRegistry.mmoAdventure(zone, g.name)
      if (!WorldRegistry.isMmoAdventure(hall)) out += s"$at: $hall is no adventure"
      if (g.to != hall || g.toGate != Out) out += s"$at: it leads to ${g.to}'s ${g.toGate}, not $hall's $Out"
      if (g.sky != null) out += s"$at: it names a sky, which no light turns toward through a door"
      if (Seq(g.padWidth, g.padHeight).sorted != Seq(2, 3)) out += s"$at: its pad is ${g.padWidth} by ${g.padHeight}, not 3 by 2"
      if (padCells(g).exists { case (x, y) => !w.inPlay(x, y) || (w.getTile(x, y) ne Tile.GateFloor) })
        out += s"$at: its pad isn't all rune floor on the zone's ground"
      else {
        if (wonderOf(w, g) == null) out += s"$at: its pad isn't at a wonder"
        if (padCells(g).exists { case (x, y) => !roomy.at(x, y) }) out += s"$at: its pad is in a nook, off the roomy ground"
        if (!walkedOnto(w, seen, g)) out += s"$at: its pad can't be walked onto from the zone's ground"
        out ++= arrivalProblems(at, w, g, roomy)
        out ++= pairProblems(at, zone, g, halls, hall, Out)
      }
    }
    out.result()
  }

  /** An adventure's hall (design/mmo.md, *Adventures*): a room as an inside is, its doorway the gates' rune floor,
    * leading back to its wonder's door, and nobody standing in it. */
  def hallProblems(zone: String, w: WorldData, zones: Map[String, WorldData]): List[String] = {
    val out = List.newBuilder[String]
    out ++= roomProblems(zone, w, zones, WorldRegistry.mmoAdventureZoneOf(zone), WorldRegistry.mmoAdventureWonderOf(zone),
      Tile.GateFloor, "rune floor")
    if (w.npcs.nonEmpty) out += s"${w.npcs.size} people stand in it: a hall has nobody"
    out.result()
  }

  def insideProblems(zone: String, w: WorldData, zones: Map[String, WorldData]): List[String] = {
    val out = List.newBuilder[String]
    val building = WorldRegistry.mmoBuildingOf(zone)
    out ++= roomProblems(zone, w, zones, WorldRegistry.mmoTownOf(zone), building, Tile.Threshold, "threshold")
    val seen = walked(w)
    keeperProblems(w, building, seen, out, WorldRegistry.MmoZonesAwaitingSights.contains(WorldRegistry.mmoTownOf(zone)))
    out.result()
  }

  /** A place gone into by a door: one door back out to `back` in `town`, its pad a doorway 3 wide of `padTile` against
    * the map's edge, an arrival a few cells in, left only by that door, one region over all its floor, its spawn points
    * clear of the door. */
  private def roomProblems(zone: String, w: WorldData, zones: Map[String, WorldData], town: String, building: String,
                           padTile: Tile, padName: String): List[String] = {
    val out = List.newBuilder[String]
    if (w.gates.size != 1 || !w.gates.head.door || w.gates.head.name != Out)
      out += s"its gates are ${w.gates.map(_.name).mkString(", ")}: an inside has one, a door called $Out"
    val roomy = MapRoom.roomy(w)
    for (g <- w.doors) {
      val at = "its door out"
      if (g.to != town || g.toGate != building) out += s"$at: it leads to ${g.to}'s ${g.toGate}, not $town's $building"
      if (Seq(g.padWidth, g.padHeight).sorted != Seq(1, 3)) out += s"$at: its pad is ${g.padWidth} by ${g.padHeight}, not a doorway 3 wide"
      if (padCells(g).exists { case (x, y) => w.getTile(x, y) ne padTile }) out += s"$at: its pad isn't all $padName on the map"
      else if (ZoneBorders.sideOf(g, w).isEmpty) out += s"$at: its pad doesn't lie against one edge of the map"
      out ++= arrivalProblems(at, w, g, roomy)
      out ++= pairProblems(at, zone, g, zones, town, building)
    }
    // It is left only by its door: no walk from its floor, and no shot, reaches the map's edge but there
    def onEdge(x: Int, y: Int): Boolean = x == 0 || y == 0 || x == w.width - 1 || y == w.height - 1
    val seen = walked(w)
    val leaks = for (y <- 0 until w.height; x <- 0 until w.width if seen.at(x, y) && onEdge(x, y)) yield (x, y)
    if (leaks.nonEmpty) out += s"${leaks.size} cells of the map's edge are walked to past its door, e.g. ${leaks.take(4).mkString(" ")}"
    for (g <- w.doors if !walkedOnto(w, seen, g)) out += "its door out: its pad can't be walked onto from the floor"
    val flown = seen.copy
    Cells.spread(flown, Cells.of(w)((x, y) => !w.stopsProjectile(x, y) && w.gateAt(x, y) == null), diagonal = true)
    val shot = for (y <- 0 until w.height; x <- 0 until w.width if flown.at(x, y) && onEdge(x, y)) yield (x, y)
    if (shot.nonEmpty) out += s"${shot.size} cells of the map's edge can be shot to past its door, e.g. ${shot.take(4).mkString(" ")}"
    // Its region is its floor, all of it; its spawn points are spread over it, clear of its door
    if (w.regions.size != 1) out += s"${w.regions.size} regions: an inside is one, its floor"
    else {
      val r = w.regions.head
      val outside = for (y <- 0 until w.height; x <- 0 until w.width if w.isTileWalkable(x, y) && !r.contains(x, y)) yield (x, y)
      if (outside.nonEmpty) out += s"${outside.size} cells of its floor are outside its region, e.g. ${outside.take(4).mkString(" ")}"
    }
    if (w.spawnPoints.size < Spawns) out += s"${w.spawnPoints.size} spawn points: an inside has $Spawns at the least"
    val pads = w.doors.flatMap(padCells)
    for (p <- w.spawnPoints) {
      val (x, y) = (p.getX, p.getY)
      if ((-1 to 1).exists(dy => (-1 to 1).exists(dx => !w.isTileWalkable(x + dx, y + dy) || w.gateAt(x + dx, y + dy) != null)))
        out += s"spawn ($x,$y) has no open floor all round it"
      else if (pads.nonEmpty && pads.map { case (px, py) => Math.hypot(x - px, y - py) }.min < SpawnClear)
        out += s"spawn ($x,$y) is under $SpawnClear cells from its door"
    }
    out.result()
  }

  private def keeperProblems(w: WorldData, building: String, seen: Cells, out: mutable.Builder[String, List[String]],
                             awaiting: Boolean): Unit = {
    // Its people (design/mmo.md, *Shops*, *Taverns*): a shop and a tavern have one each, its keeper (the
    // tavern's its barkeep), on open floor behind its counter or bar (a counter, or a market's stall, in front of
    // them toward the door), with open floor walked to from the room before it within a talk of them, where a
    // player buys or orders; three cells from every spawn point. A bank has nobody yet. As map_audit.py's
    // _keeper_problems. A town built in two halves has its keepers with its second, its shop and tavern empty until then
    // (WorldRegistry.MmoZonesAwaitingSights; map_audit.AWAITING_SIGHTS)
    val want = if ((building == Shop.Building || building == Tavern.Building) && !awaiting) 1 else 0
    if (w.npcs.size != want) out += s"${w.npcs.size} people stand in it: a $building has $want"
    else for (n <- w.npcs) {
      val at = s"its keeper ${n.npc} at (${n.x},${n.y})"
      if (!w.isTileWalkable(n.x, n.y)) out += s"$at: not on open floor"
      else {
        val front = w.getTile(n.x, n.y + 1)
        if ((front ne Tile.Counter) && (front ne Tile.Stall)) out += s"$at: no counter in front of them"
        val reach = Quest.TalkCells.toInt
        val before = for (y <- n.y + 2 to Math.min(w.height - 1, n.y + reach); x <- n.x - reach to n.x + reach
                          if x >= 0 && x < w.width && Math.hypot(x - n.x, y - n.y) <= Quest.TalkCells && seen.at(x, y)) yield (x, y)
        if (before.isEmpty) out += s"$at: nowhere before the counter within a talk of them to buy from"
      }
      for (p <- w.spawnPoints if Math.hypot(p.getX - n.x, p.getY - n.y) < NpcClear)
        out += s"$at: ${Math.hypot(p.getX - n.x, p.getY - n.y).round} cells from the spawn point at (${p.getX},${p.getY})"
    }
  }
}
