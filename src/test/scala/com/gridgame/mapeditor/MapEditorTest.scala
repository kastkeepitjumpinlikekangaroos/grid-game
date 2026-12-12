package com.gridgame.mapeditor

import com.gridgame.common.WorldRegistry
import com.gridgame.common.model.{Tile, WorldData}
import com.gridgame.common.world.WorldLoader
import org.junit.Assert._
import org.junit.Test

import java.nio.file.{Files, Path, Paths}
import scala.collection.mutable
import scala.jdk.CollectionConverters._

/**
 * The map editor's model, which writes the maps the game is played on: what it saves is the map it
 * has, tile for tile, read back by the game's own loader (every map in worlds/, and maps edited at
 * random with every tool); undo and redo walk its edits back and forth exactly; and its tools draw
 * what they say and nothing off the map.
 */
class MapEditorTest {
  private val rnd = new scala.util.Random(5)
  private val dir: Path = Files.createTempDirectory("gridgame-mapeditor")

  // Every map in worlds/, the MMO's zones in worlds/realm/ among them (and the insides of their towns' buildings)
  private def maps: Seq[Path] =
    Files.walk(Paths.get("worlds")).iterator.asScala.filter(_.toString.endsWith(".json")).toSeq.sortBy(_.toString)

  /** A zone of the MMO's world (not a building's inside or a hall): 2,950 cells a side and more since
    * 2026-12-11, nine million cells, twenty-five megabytes saved as the grid the editor writes. Every one is
    * saved and read back once (`everyMapTheEditorSavesLoadsBackAsItWas`); the cases that edit one map over and
    * over, or keep every state of it, take the smaller maps (and the edits one zone, once): what they hold
    * is the editor's, not a map's size, and thirty states of a zone kept cell by cell were a gigabyte. */
  private def isZone(p: Path): Boolean =
    p.getParent.getFileName.toString == "realm" && WorldRegistry.MmoZones.contains(p.getFileName.toString.stripSuffix(".json"))
  private def smallMaps: Seq[Path] = maps.filterNot(isZone)

  private def ids(w: WorldData): Seq[Seq[Int]] = w.tiles.toSeq.map(_.toSeq.map(_.id))

  private def assertSameMap(what: String, a: WorldData, b: WorldData): Unit = {
    assertEquals(s"$what: its name", a.name, b.name)
    assertEquals(s"$what: its size", (a.width, a.height), (b.width, b.height))
    assertEquals(s"$what: its background", a.background, b.background)
    assertEquals(s"$what: its spawns", a.spawnPoints.map(p => (p.getX, p.getY)), b.spawnPoints.map(p => (p.getX, p.getY)))
    assertEquals(s"$what: its regions (the MMO's world has them)", a.regions, b.regions)
    assertEquals(s"$what: its gates (the MMO's zones have them)", a.gates, b.gates)
    assertEquals(s"$what: which part of it is its own ground (a zone's map has an apron past its borders)", a.play, b.play)
    assertEquals(s"$what: its camps (where a zone's mobs live)", a.camps, b.camps)
    assertEquals(s"$what: its people (where a zone's quest giver stands)", a.npcs, b.npcs)
    assertEquals(s"$what: where its chest of gold may stand", a.chestSpots, b.chestSpots)
    assertEquals(s"$what: its wonders (a zone's named places out in its wilds)", a.wonders, b.wonders)
    assertEquals(s"$what: the landmarks standing in them", a.landmarks, b.landmarks)
    assertEquals(s"$what: its waves (an adventure's hall has them)", a.waves, b.waves)
    assertEquals(s"$what: where it lies in the world (a zone says)", (a.originX, a.originY), (b.originX, b.originY))
    for (y <- 0 until a.height; x <- 0 until a.width)
      if (a.tiles(y)(x) != b.tiles(y)(x)) fail(s"$what: ($x, $y) was ${a.tiles(y)(x).name}, is ${b.tiles(y)(x).name}")
  }

  /** The map as the editor has it: its tiles, the spawns it keeps apart from them (the spawn tool's),
    * and a zone's regions, gates, camps, people, chest spots, wonders and landmarks, which it doesn't edit
    * and keeps. */
  private def asEdited(state: EditorState): WorldData =
    new WorldData(state.world.name, state.mapWidth, state.mapHeight, state.world.tiles,
      state.spawnPoints.toSeq.map { case (x, y) => new com.gridgame.common.model.Position(x, y) }, state.world.background,
      state.world.regions, state.world.gates, state.world.play, state.world.camps, state.world.npcs, state.world.chestSpots,
      state.world.wonders, state.world.landmarks, state.world.waves, state.world.originX, state.world.originY)

  /** Saved by the editor, and read back by the game. */
  private def saveAndLoad(state: EditorState): WorldData = {
    val file = dir.resolve(s"saved${rnd.nextInt(1 << 30)}.json").toString
    WorldSaver.save(state, file)
    assertFalse("saved", state.dirty)
    assertEquals(Some(file), state.currentFile)
    WorldLoader.load(file)
  }

  private def opened(path: Path): EditorState = {
    val state = new EditorState
    state.loadWorld(WorldLoader.load(path.toString), path.toString)
    state
  }

  @Test def everyMapTheEditorSavesLoadsBackAsItWas(): Unit = {
    assertTrue("the maps are here", maps.nonEmpty)
    assertTrue("the MMO's zones among them, gates and all", maps.exists(p => WorldLoader.load(p.toString).gates.nonEmpty))
    assertTrue("...their towns' doors into their buildings",
      maps.exists(p => WorldLoader.load(p.toString).doors.count(d => WorldRegistry.MmoBuildings.contains(d.name)) == 3))
    assertTrue("...and their wonders' doors down into their adventures",
      maps.exists(p => WorldLoader.load(p.toString).doors.exists(d => WorldRegistry.isMmoAdventure(d.to))))
    assertTrue("...and the adventures' halls, each with its waves", maps.exists(p => WorldLoader.load(p.toString).waves != null))
    assertTrue("...and the buildings' insides, each with its door out", maps.exists(p => WorldLoader.load(p.toString).background == "indoors"))
    assertTrue("...and their aprons", maps.exists(p => WorldLoader.load(p.toString).play != null))
    assertTrue("...and their mobs' camps", maps.exists(p => WorldLoader.load(p.toString).camps.nonEmpty))
    assertTrue("...and their people", maps.exists(p => WorldLoader.load(p.toString).npcs.nonEmpty))
    assertTrue("...and where their chests may stand", maps.exists(p => WorldLoader.load(p.toString).chestSpots.nonEmpty))
    assertTrue("...and their wonders, landmarks and all", maps.exists(p => WorldLoader.load(p.toString).landmarks.nonEmpty))
    // (a zone's own map is written packed, which the editor opens as any map and saves as a grid: the same cells)
    assertTrue("...and where each lies in the world", maps.exists { p => val w = WorldLoader.load(p.toString); (w.originX, w.originY) != ((0, 0)) })
    for (path <- maps) assertSameMap(path.getFileName.toString, WorldLoader.load(path.toString), saveAndLoad(opened(path)))
  }

  /** One random edit with one of the editor's tools, as its canvas makes them, sometimes off the map. */
  private def edit(state: EditorState): Unit = {
    val (w, h) = (state.mapWidth, state.mapHeight)
    def x = rnd.nextInt(w + 10) - 5
    def y = rnd.nextInt(h + 10) - 5
    val tile = Tile.all(rnd.nextInt(Tile.all.size))
    rnd.nextInt(5) match {
      case 0 => DrawingTools.pencil(state, x, y, 1 + rnd.nextInt(5), tile)
      case 1 => DrawingTools.drawRect(state, x, y, x, y, tile)
      case 2 => DrawingTools.drawCircle(state, x, y, x, y, tile)
      case 3 => DrawingTools.floodFill(state, x, y, tile)
      case _ =>
        // The spawn tool: one added on the map, or the last taken away (one is always left: a map
        // saved with none is given one at its middle as it is read, the game's choice and not the editor's)
        if (state.spawnPoints.size > 1 && rnd.nextBoolean()) state.spawnPoints.remove(state.spawnPoints.size - 1)
        else state.spawnPoints += ((rnd.nextInt(w), rnd.nextInt(h)))
    }
  }

  @Test def editsLoadBackAsTheyWereMade(): Unit = {
    // (three of the smaller maps three times over, a town's buildings' insides among them, and a zone once:
    // its apron, gates, camps and people kept through the edits)
    val edited = smallMaps.take(3).flatMap(p => Seq(p, p, p)) ++ maps.find(isZone)
    assertTrue("a zone among them", edited.exists(isZone))
    for (path <- edited) {
      val state = opened(path)
      for (_ <- 0 until 40) edit(state)
      assertSameMap(s"${path.getFileName} edited", asEdited(state), saveAndLoad(state))
    }
  }

  @Test def aNewMapSavesAsMade(): Unit = {
    val state = new EditorState
    state.createNewWorld("A new map", 37, 23, "space", Tile.Sand)
    for (_ <- 0 until 30) edit(state)
    assertSameMap("a new map", asEdited(state), saveAndLoad(state))
  }

  @Test def undoWalksEveryEditBackAndRedoForwardAgain(): Unit = {
    val state = opened(smallMaps.head)
    val undo = new UndoManager()
    val history = mutable.Buffer(ids(state.world))
    // As the canvas does it: a snapshot before each edit
    for (_ <- 0 until 30) {
      undo.saveSnapshot(state)
      edit(state)
      history += ids(state.world)
    }
    for (i <- history.indices.reverse.tail) {
      undo.undo(state)
      assertEquals(s"undone back to edit $i", history(i), ids(state.world))
    }
    assertFalse(undo.canUndo)
    for (i <- 1 until history.size) {
      undo.redo(state)
      assertEquals(s"redone to edit $i", history(i), ids(state.world))
    }
    assertFalse(undo.canRedo)
    // A new edit after an undo leaves nothing to redo
    undo.undo(state)
    undo.saveSnapshot(state)
    edit(state)
    assertFalse(undo.canRedo)
  }

  @Test def undoKeepsItsLastFiftyEdits(): Unit = {
    val state = new EditorState
    state.createNewWorld("undo", 10, 10, "sky", Tile.Grass)
    val undo = new UndoManager()
    val history = mutable.Buffer(ids(state.world))
    for (i <- 0 until 70) {
      undo.saveSnapshot(state)
      state.setTile(i % 10, i / 10, Tile.Wall)
      history += ids(state.world)
    }
    var undone = 0
    while (undo.canUndo) { undo.undo(state); undone += 1 }
    assertEquals(50, undone)
    assertEquals("as it was fifty edits ago", history(history.size - 1 - 50), ids(state.world))
  }

  @Test def aFloodFillTakesExactlyTheRegionItStartsIn(): Unit =
    for (_ <- 0 until 200) {
      val state = new EditorState
      val (w, h) = (1 + rnd.nextInt(20), 1 + rnd.nextInt(20))
      state.createNewWorld("fill", w, h, "sky", Tile.Grass)
      for (x <- 0 until w; y <- 0 until h if rnd.nextDouble() < 0.4) state.setTile(x, y, Tile.Wall)
      val (sx, sy) = (rnd.nextInt(w), rnd.nextInt(h))
      val target = state.world.tiles(sy)(sx)
      // The region, found here a different way: grown cell by cell until nothing joins it
      val region = mutable.Set((sx, sy))
      var grew = true
      while (grew) {
        val more = for ((x, y) <- region.toSeq; (dx, dy) <- Seq((1, 0), (-1, 0), (0, 1), (0, -1));
                        (nx, ny) = (x + dx, y + dy) if nx >= 0 && ny >= 0 && nx < w && ny < h &&
                          state.world.tiles(ny)(nx) == target && !region.contains((nx, ny))) yield (nx, ny)
        grew = more.nonEmpty
        region ++= more
      }
      val before = ids(state.world)
      val paint = if (target == Tile.Water) Tile.Sand else Tile.Water
      DrawingTools.floodFill(state, sx, sy, paint)
      for (y <- 0 until h; x <- 0 until w) {
        val want = if (region.contains((x, y))) paint.id else before(y)(x)
        assertEquals(s"($x, $y) of a $w x $h fill from ($sx, $sy)", want, state.world.tiles(y)(x).id)
      }
    }

  @Test def aRectangleAndABrushCoverTheirCellsAndNothingElse(): Unit =
    for (_ <- 0 until 200) {
      val state = new EditorState
      state.createNewWorld("rect", 15, 12, "sky", Tile.Grass)
      val (x1, y1, x2, y2) = (rnd.nextInt(25) - 5, rnd.nextInt(22) - 5, rnd.nextInt(25) - 5, rnd.nextInt(22) - 5)
      DrawingTools.drawRect(state, x1, y1, x2, y2, Tile.Wall)
      for (y <- 0 until 12; x <- 0 until 15) {
        val inside = x >= Math.min(x1, x2) && x <= Math.max(x1, x2) && y >= Math.min(y1, y2) && y <= Math.max(y1, y2)
        assertEquals(s"($x, $y) of the rectangle ($x1, $y1)-($x2, $y2)", inside, state.world.tiles(y)(x) == Tile.Wall)
      }
      val brush = new EditorState
      brush.createNewWorld("brush", 15, 12, "sky", Tile.Grass)
      val (bx, by, size) = (rnd.nextInt(25) - 5, rnd.nextInt(22) - 5, 1 + rnd.nextInt(6))
      DrawingTools.pencil(brush, bx, by, size, Tile.Wall)
      val painted = (for (y <- 0 until 12; x <- 0 until 15 if brush.world.tiles(y)(x) == Tile.Wall) yield (x, y)).toSet
      val want = (for (dy <- -size / 2 until -size / 2 + size; dx <- -size / 2 until -size / 2 + size
                       if bx + dx >= 0 && bx + dx < 15 && by + dy >= 0 && by + dy < 12) yield (bx + dx, by + dy)).toSet
      assertEquals(s"a brush of $size at ($bx, $by)", want, painted)
    }

  @Test def aCircleIsRoundAndWithinItsBox(): Unit =
    for (_ <- 0 until 100) {
      val state = new EditorState
      state.createNewWorld("circle", 40, 40, "sky", Tile.Grass)
      val (cx, cy, r) = (10 + rnd.nextInt(20), 10 + rnd.nextInt(20), rnd.nextInt(9))
      DrawingTools.drawCircle(state, cx - r, cy - r, cx + r, cy + r, Tile.Wall)
      for (y <- 0 until 40; x <- 0 until 40) {
        val inside = (x - cx) * (x - cx) + (y - cy) * (y - cy) <= r * r
        assertEquals(s"($x, $y) of a circle of $r at ($cx, $cy)", inside, state.world.tiles(y)(x) == Tile.Wall)
      }
    }
}
