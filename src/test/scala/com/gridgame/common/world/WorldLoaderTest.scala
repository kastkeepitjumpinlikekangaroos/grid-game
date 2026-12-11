package com.gridgame.common.world

import com.google.gson.JsonParser
import com.gridgame.common.WorldRegistry
import com.gridgame.common.model.{Camp, CharacterDef, CharacterId, ChestSpot, Gate, Landmark, Npc, NpcDef, Playable, Position, Region, Tile, WorldData}
import org.junit.Assert._
import org.junit.Test

import java.io.{File, FileReader}
import java.nio.file.Files

/**
 * A map's JSON read into a world, layer type by layer type. Every map in worlds/ is one `grid`
 * layer (what the map editor saves) or, a zone of the MMO's world, one `packed` layer (a byte a cell,
 * deflated: scripts/map_audit.py, `layer_of`), so the other six — fill, rect, border, circle, line,
 * points, which a map written by hand is made of — were read by no map and no test.
 */
class WorldLoaderTest {
  private val G = Tile.Grass
  private val W = Tile.Wall
  private val A = Tile.Water

  /** A world of this size from these layers (JSON objects), read as a map file is. */
  private def world(width: Int, height: Int, layers: String*)(rest: String = ""): WorldData = {
    val json = s"""{"name": "test", "width": $width, "height": $height, "layers": [${layers.mkString(", ")}]$rest}"""
    val file = File.createTempFile("world", ".json")
    try {
      Files.write(file.toPath, json.getBytes("UTF-8"))
      WorldLoader.loadFromFile(file.getAbsolutePath)
    } finally file.delete()
  }

  /** The cells of the world that are `tile`. */
  private def cells(w: WorldData, tile: Tile): Set[(Int, Int)] =
    (for (y <- 0 until w.height; x <- 0 until w.width if w.getTile(x, y) == tile) yield (x, y)).toSet

  private def layer(kind: String, tile: Tile, rest: String = ""): String =
    s"""{"type": "$kind", "tile": "${tile.name}"${if (rest.isEmpty) "" else ", " + rest}}"""

  @Test def aWorldMadeOfRegionsKnowsWhichOneACellIsIn(): Unit = {
    val w = world(100, 100)(""", "background": "desert", "regions": [
      {"name": "Hub", "background": "sky", "x": 30, "y": 30, "radius": 10, "hub": true},
      {"name": "Night", "background": "night", "x": 70, "y": 70, "radius": 15}]""")
    assertEquals(Seq("Hub", "Night"), w.regions.map(_.name))
    assertEquals("Hub", w.hub.name)
    assertEquals("on its edge", "Hub", w.regionAt(30, 39.5).name)
    assertNull("just past it", w.regionAt(30, 40.5))
    assertNull("between them, the wilds", w.regionAt(50, 50))
    assertEquals("a region's own background in it", "night", w.backgroundAt(70.3, 62.2))
    assertEquals("the world's outside them", "desert", w.backgroundAt(50, 50))
    // in the wilds, the one whose edge is nearest: Night's is 7.4 cells from (60, 50), Hub's 26
    assertEquals("Night", w.nearestRegion(60, 50).name)
    assertEquals("Hub", w.nearestRegion(40, 40).name)
    assertEquals("in one, that one", "Hub", w.nearestRegion(31, 31).name)
    val plain = world(6, 4)()
    assertEquals("a lobby's map has none", Nil, plain.regions)
    assertNull(plain.hub)
    assertNull(plain.regionAt(3, 2))
    assertNull(plain.nearestRegion(3, 2))
    assertEquals("sky", plain.backgroundAt(3, 2))
  }

  @Test def aZoneOfTheWorldKnowsItsGatesAndWhichPadACellIsOn(): Unit = {
    val w = world(60, 40)(""", "gates": [
      {"name": "east", "to": "colony", "toGate": "west", "pad": {"x": 54, "y": 10, "width": 6, "height": 7}, "arrive": {"x": 49, "y": 13}},
      {"name": "north", "to": "wildwood", "toGate": "south", "pad": {"x": 20, "y": 0, "width": 7, "height": 6}, "arrive": {"x": 23, "y": 11}}]""")
    assertEquals(Seq("east", "north"), w.gates.map(_.name))
    val east = w.gate("east")
    assertEquals(Gate("east", "colony", "west", 54, 10, 6, 7, 49, 13), east)
    assertSame("its pad's corners", east, w.gateAt(54, 10))
    assertSame(east, w.gateAt(59, 16))
    assertNull("just past them", w.gateAt(53, 10))
    assertNull(w.gateAt(59, 17))
    assertNull("where an arrival stands is on no pad", w.gateAt(49, 13))
    assertSame(w.gate("north"), w.gateAt(26, 5))
    assertNull(w.gate("south"))
    assertEquals("a lobby's map has none", Nil, world(6, 4)().gates)
    assertNull(world(6, 4)().gateAt(0, 0))
    assertEquals("a gate through a border is no door", Nil, w.doors)
  }

  @Test def aTownKnowsItsDoorsAndABuildingsInsideItsDoorOut(): Unit = {
    // A building's door is a gate (design/mmo.md, *Buildings*): `door` says so, and a town's come after
    // its gates through its borders; an inside has one, back out to its town's door of the same name
    val town = world(60, 40)(""", "gates": [
      {"name": "east", "to": "colony", "toGate": "west", "pad": {"x": 54, "y": 10, "width": 6, "height": 7}, "arrive": {"x": 49, "y": 13}, "sky": "space"},
      {"name": "tavern", "to": "citadel_tavern", "toGate": "door", "door": true, "pad": {"x": 20, "y": 21, "width": 3, "height": 2}, "arrive": {"x": 21, "y": 26}},
      {"name": "bank", "to": "citadel_bank", "toGate": "door", "door": false, "pad": {"x": 30, "y": 21, "width": 2, "height": 3}, "arrive": {"x": 35, "y": 22}}]""")
    val tavern = town.gate("tavern")
    assertEquals(Gate("tavern", "citadel_tavern", "door", 20, 21, 3, 2, 21, 26, null, door = true), tavern)
    assertFalse("a gate through a border is no door", town.gate("east").door)
    assertFalse("nor is one that says it isn't", town.gate("bank").door)
    assertEquals(Seq(tavern), town.doors)
    assertSame("its pad is a pad as any gate's is", tavern, town.gateAt(22, 22))
    val inside = world(30, 22)(""", "background": "indoors", "gates": [
      {"name": "door", "to": "citadel", "toGate": "tavern", "door": true, "pad": {"x": 14, "y": 21, "width": 3, "height": 1}, "arrive": {"x": 15, "y": 18}}]""")
    assertEquals(Seq(Gate("door", "citadel", "tavern", 14, 21, 3, 1, 15, 18, null, door = true)), inside.doors)
    assertEquals("indoors", inside.background)
  }

  @Test def aZoneOfTheWorldKnowsWhereItsMobsLive(): Unit = {
    val w = world(60, 40)(""", "camps": [
      {"x": 20, "y": 12, "radius": 6, "mob": "Yeti", "count": 3},
      {"x": 44, "y": 30, "radius": 5, "mob": "Jackal", "count": 5, "area": "sandsea"}]""")
    assertEquals(Seq(Camp(20, 12, 6, "Yeti", 3), Camp(44, 30, 5, "Jackal", 5, "sandsea")), w.camps)
    assertEquals("which of the zone's sub-areas it stands in, where the map says", Seq(null, "sandsea"), w.camps.map(_.area))
    val camp = w.camps.head
    assertTrue("its middle, and its disc's edge", camp.contains(20, 12) && camp.contains(26, 12) && camp.contains(20, 6))
    assertFalse("a cell past it, and the corner of its square", camp.contains(27, 12) || camp.contains(25, 17))
    assertSame("its mob, by the name the map gives it", CharacterDef.get(CharacterId.Yeti), CharacterDef.mobNamed(camp.mob))
    assertEquals("a lobby's map has none", Nil, world(6, 4)().camps)
  }

  @Test def aZoneOfTheWorldKnowsWhereItsPeopleStand(): Unit = {
    val w = world(60, 40)(""", "npcs": [
      {"npc": "aldric", "x": 20, "y": 12},
      {"npc": "somebody new", "x": 44, "y": 30},
      {"npc": "elsie", "x": 50, "y": 8, "area": "pasture"}]""")
    assertEquals(Seq(Npc("aldric", 20, 12), Npc("somebody new", 44, 30), Npc("elsie", 50, 8, "pasture")), w.npcs)
    assertEquals("which of the zone's lands someone out in its wilds stands in, where the map says", Seq(null, null, "pasture"),
      w.npcs.map(_.area))
    assertEquals(3, w.npcCount)
    assertSame("who they are, by the name the map gives them", NpcDef.named("aldric"), w.npcAt(0).who)
    assertNull("someone the game doesn't know yet is nobody", w.npcAt(1).who)
    assertEquals(Npc("aldric", 20, 12), w.npcNear(22, 13, 4))
    assertNull("nobody that near", w.npcNear(30, 20, 4))
    assertEquals("a lobby's map has nobody", Nil, world(6, 4)().npcs)
  }

  @Test def aZoneOfTheWorldKnowsWhereItsChestMayStand(): Unit = {
    val w = world(60, 40)(""", "chests": [
      {"x": 20, "y": 12},
      {"x": 44, "y": 30}]""")
    assertEquals(Seq(ChestSpot(20, 12), ChestSpot(44, 30)), w.chestSpots)
    assertEquals(5.0, w.chestSpots.head.cellsFrom(23, 16), 1e-9)
    assertEquals("a lobby's map has nowhere for one", Nil, world(6, 4)().chestSpots)
  }

  @Test def aZoneOfTheWorldKnowsItsWondersAndTheLandmarksStandingInThem(): Unit = {
    val w = world(60, 40)(""", "background": "night", "wonders": [
      {"name": "The Soul Well", "x": 20, "y": 12, "radius": 6},
      {"name": "The Wyrm's Rest", "x": 44, "y": 28, "radius": 9}],
      "landmarks": [{"kind": "soul_well", "x": 21, "y": 13}, {"kind": "wyrm_rib", "x": 44, "y": 28}]""")
    // a wonder is a place with a name, under its zone's own sky (design/mmo.md, *Wonders*)
    assertEquals(Seq(Region("The Soul Well", "night", 20, 12, 6), Region("The Wyrm's Rest", "night", 44, 28, 9)), w.wonders)
    assertSame("the wonder a cell is in", w.wonders.head, w.wonderAt(20, 12))
    assertSame("to its edge", w.wonders.head, w.wonderAt(26, 12))
    assertNull("and no further", w.wonderAt(27, 12))
    assertSame(w.wonders(1), w.wonderAt(40, 30))
    assertNull("the wilds between them", w.wonderAt(32, 20))
    assertEquals("it is no region: a town is one, with what a town has", Nil, w.regions)
    assertNull(w.regionAt(20, 12))
    assertEquals(Seq(Landmark("soul_well", 21, 13), Landmark("wyrm_rib", 44, 28)), w.landmarks)
    assertEquals(2, w.landmarkCount)
    assertEquals(Landmark("wyrm_rib", 44, 28), w.landmarkAt(1))
    val plain = world(6, 4)()
    assertEquals("a lobby's map has none", (Nil, Nil, 0), (plain.wonders, plain.landmarks, plain.landmarkCount))
    assertNull(plain.wonderAt(3, 2))
  }

  @Test def aZonesWildsAndItsLightTurnTowardTheZoneAcrossEachGate(): Unit = {
    // A gate says the sky of the zone across; how much of what is at a point is that zone's rises
    // from none Gate.BlendCells from the border the gate is a door through to a half on the border
    // (design/mmo.md, *The world*: the ground is laid to the same share, and the light follows it)
    val w = world(300, 260)(""", "gates": [
      {"name": "east", "to": "colony", "toGate": "west", "pad": {"x": 294, "y": 100, "width": 6, "height": 7}, "arrive": {"x": 289, "y": 103}, "sky": "space"},
      {"name": "north", "to": "wildwood", "toGate": "south", "pad": {"x": 20, "y": 0, "width": 7, "height": 6}, "arrive": {"x": 23, "y": 11}, "sky": "sky"},
      {"name": "south", "to": "dunes", "toGate": "north", "pad": {"x": 20, "y": 254, "width": 7, "height": 6}, "arrive": {"x": 23, "y": 248}},
      {"name": "west", "to": "necropolis", "toGate": "east", "pad": {"x": 0, "y": 100, "width": 6, "height": 7}, "arrive": {"x": 11, "y": 103}, "sky": "night"}]""")
    assertEquals(4, w.gateCount)
    assertEquals(Seq("space", "sky", null, "night"), (0 until 4).map(w.skyOf))
    assertEquals("space", w.gate("east").sky)
    val reach = Gate.BlendCells
    // east: by how far the point is from the map's east edge, whatever its row
    assertEquals(0.5f, w.skyShare(0, 299, 30), 1e-6f)
    assertEquals(0.25f, w.skyShare(0, 299 - reach / 2.0, 200), 1e-6f)
    assertEquals(0f, w.skyShare(0, 299 - reach, 30), 0f)
    assertEquals(0f, w.skyShare(0, 10, 30), 0f)
    assertTrue("nearer the border, more of it", w.skyShare(0, 280, 30) > w.skyShare(0, 240, 30))
    // north, south and west each by their own edge
    assertEquals(0.5f, w.skyShare(1, 150, 0), 1e-6f)
    assertEquals(0.25f, w.skyShare(1, 150, reach / 2.0), 1e-6f)
    assertEquals(0f, w.skyShare(1, 150, reach + 1), 0f)
    assertEquals(0.5f, w.skyShare(2, 150, 259), 1e-6f)
    assertEquals(0f, w.skyShare(2, 150, 259 - reach), 0f)
    assertEquals(0.5f, w.skyShare(3, 0, 130), 1e-6f)
    assertEquals(0.25f, w.skyShare(3, reach / 2.0, 130), 1e-6f)
    // in a corner two zones' shares are had at once, and never more than the whole between them
    assertTrue(w.skyShare(0, 290, 8) + w.skyShare(1, 290, 8) <= 1f)
    // a map whose gates say no sky, and a lobby's map, which has none
    assertEquals(0, world(6, 4)().gateCount)
  }

  @Test def aZonesApronIsDrawnAndNobodysToStandOnOrShootOver(): Unit = {
    // A zone's map goes on past each border it shares with another zone: an apron of that zone's
    // ground, there to be seen (design/mmo.md, *The world*). `bounds` says which part is the zone's
    // own; the rest is terrain to whatever draws it and nothing to the game. Here a map 30 by 20
    // whose own ground is the 20 by 12 from (6, 4), all grass but a pool on the apron, and a gate
    // through the east edge of its own ground
    val w = world(30, 20, layer("fill", G), layer("rect", A, """"x": 27, "y": 9, "width": 2, "height": 2"""))(
      """, "bounds": {"x": 6, "y": 4, "width": 20, "height": 12}, "gates": [
        {"name": "east", "to": "colony", "toGate": "west", "pad": {"x": 23, "y": 8, "width": 3, "height": 3},
         "arrive": {"x": 20, "y": 9}, "sky": "space"}]""")
    assertEquals(Playable(6, 4, 20, 12), w.play)
    assertEquals((6, 4, 20, 12), (w.playX, w.playY, w.playWidth, w.playHeight))
    // its own ground is the game's, to the cell
    for ((x, y) <- Seq((6, 4), (25, 15), (15, 9))) {
      assertTrue(s"($x,$y)", w.inPlay(x, y)); assertTrue(s"($x,$y)", w.isWalkable(x, y)); assertFalse(s"($x,$y)", w.stopsProjectile(x, y))
    }
    // the apron is on the map, the tiles it was given, and that is all: grass nobody walks, water a
    // shot stops at, as both do off the map
    for ((x, y) <- Seq((5, 4), (6, 3), (26, 9), (25, 16), (0, 0), (29, 19), (27, 9))) {
      assertFalse(s"($x,$y)", w.inPlay(x, y))
      assertFalse(s"($x,$y) can't be stood on", w.isWalkable(x, y)); assertFalse(w.isTileWalkable(x, y))
      assertTrue(s"($x,$y) stops a shot", w.stopsProjectile(x, y))
      assertFalse(s"no step onto ($x,$y)", w.canStep(x - 1, y, 1, 0))
    }
    assertEquals(G, w.getTile(26, 9)); assertEquals(A, w.getTile(27, 9))
    // the border a gate is a door through is the edge of the zone's own ground, and the light turns
    // toward the zone across by how far a point is from that, not from the edge of the map
    assertEquals(0.5f, w.skyShare(0, 25, 9), 1e-6f)
    assertEquals(0.5f * (1f - 10f / Gate.BlendCells), w.skyShare(0, 15, 9), 1e-6f)
    // any other map is all its own
    val whole = world(30, 20, layer("fill", G))()
    assertNull(whole.play)
    assertEquals((0, 0, 30, 20), (whole.playX, whole.playY, whole.playWidth, whole.playHeight))
    assertTrue(whole.inPlay(0, 0) && whole.inPlay(29, 19) && !whole.inPlay(30, 19) && !whole.inPlay(-1, 0))
  }

  @Test def aWorldWithNoLayersIsGrass(): Unit = {
    val w = world(6, 4)()
    assertEquals((6, 4), (w.width, w.height))
    assertEquals(24, cells(w, G).size)
    assertEquals("test", w.name)
    assertEquals("a map that names no background has the sky", "sky", w.background)
  }

  @Test def aFillCoversTheWholeMap(): Unit = {
    val w = world(5, 3, layer("fill", A))()
    assertEquals(15, cells(w, A).size)
  }

  @Test def aRectCoversExactlyItsCells(): Unit = {
    val w = world(8, 8, layer("rect", W, """"x": 2, "y": 3, "width": 3, "height": 2"""))()
    assertEquals((for (x <- 2 to 4; y <- 3 to 4) yield (x, y)).toSet, cells(w, W))
  }

  @Test def aRectIsCutOffAtTheMapsEdges(): Unit = {
    // Hanging off the far corner, and off the near one: only the part on the map is drawn
    val far = world(6, 6, layer("rect", W, """"x": 4, "y": 4, "width": 10, "height": 10"""))()
    assertEquals(Set((4, 4), (5, 4), (4, 5), (5, 5)), cells(far, W))
    val near = world(6, 6, layer("rect", W, """"x": -3, "y": -2, "width": 5, "height": 4"""))()
    assertEquals(Set((0, 0), (1, 0), (0, 1), (1, 1)), cells(near, W))
  }

  @Test def aBorderRunsRoundTheEdgeAsThickAsItSays(): Unit = {
    val one = world(6, 5, layer("border", W))()
    assertEquals("a border is one cell thick unless it says",
      (for (x <- 0 until 6; y <- 0 until 5 if x == 0 || y == 0 || x == 5 || y == 4) yield (x, y)).toSet, cells(one, W))
    val two = world(7, 7, layer("border", W, """"thickness": 2"""))()
    assertEquals((for (x <- 0 until 7; y <- 0 until 7 if x < 2 || y < 2 || x > 4 || y > 4) yield (x, y)).toSet, cells(two, W))
    // Thicker than the map is all of the map, and no error
    val all = world(4, 3, layer("border", W, """"thickness": 9"""))()
    assertEquals(12, cells(all, W).size)
  }

  @Test def aCircleCoversTheCellsWithinItsRadius(): Unit = {
    val w = world(11, 11, layer("circle", A, """"cx": 5, "cy": 5, "radius": 3"""))()
    val expected = (for (x <- 0 until 11; y <- 0 until 11 if (x - 5) * (x - 5) + (y - 5) * (y - 5) <= 9) yield (x, y)).toSet
    assertEquals(expected, cells(w, A))
    assertTrue("its edge on an axis is in it", expected.contains((8, 5)) && expected.contains((5, 2)))
    assertFalse("its bounding square's corner is not", expected.contains((8, 8)))
    // One hanging off the corner of the map is cut off there
    val corner = world(6, 6, layer("circle", A, """"cx": 0, "cy": 0, "radius": 2"""))()
    assertEquals(Set((0, 0), (1, 0), (2, 0), (0, 1), (1, 1), (0, 2)), cells(corner, A))
  }

  @Test def aLineJoinsItsEndsWhicheverWayItRuns(): Unit = {
    val ends = Seq(
      ((1, 1), (8, 1)), ((8, 1), (1, 1)), // along a row, both ways
      ((2, 0), (2, 9)), ((2, 9), (2, 0)), // along a column
      ((0, 0), (9, 9)), ((9, 0), (0, 9)), // both diagonals
      ((1, 2), (9, 5)), ((9, 5), (1, 2)), ((3, 9), (5, 0)), // shallow and steep
      ((4, 4), (4, 4))) // a point
    for (((x1, y1), (x2, y2)) <- ends) {
      val w = world(10, 10, layer("line", W, s""""x1": $x1, "y1": $y1, "x2": $x2, "y2": $y2"""))()
      val drawn = cells(w, W)
      val what = s"the line ($x1,$y1) to ($x2,$y2)"
      assertTrue(s"$what has both its ends", drawn.contains((x1, y1)) && drawn.contains((x2, y2)))
      // One cell a step of its longer side: no gaps, and none doubled up
      assertEquals(s"$what is a cell wide", Math.max(Math.abs(x2 - x1), Math.abs(y2 - y1)) + 1, drawn.size)
      for ((x, y) <- drawn) {
        assertTrue(s"$what stays between its ends", x >= Math.min(x1, x2) && x <= Math.max(x1, x2) &&
          y >= Math.min(y1, y2) && y <= Math.max(y1, y2))
        val joined = drawn.size == 1 || drawn.exists { case (ox, oy) => (ox, oy) != ((x, y)) && Math.abs(ox - x) <= 1 && Math.abs(oy - y) <= 1 }
        assertTrue(s"$what is unbroken at ($x,$y)", joined)
      }
    }
  }

  @Test def aThickLineIsThatWideAndCutOffAtTheEdge(): Unit = {
    val w = world(8, 8, layer("line", A, """"x1": 0, "y1": 3, "x2": 7, "y2": 3, "thickness": 3"""))()
    assertEquals((for (x <- 0 until 8; y <- 2 to 4) yield (x, y)).toSet, cells(w, A))
    // Along the top edge, half of it is off the map
    val top = world(8, 8, layer("line", A, """"x1": 0, "y1": 0, "x2": 7, "y2": 0, "thickness": 3"""))()
    assertEquals((for (x <- 0 until 8; y <- 0 to 1) yield (x, y)).toSet, cells(top, A))
  }

  @Test def pointsArePutWhereTheySayAndNotOffTheMap(): Unit = {
    val w = world(5, 5, layer("points", W,
      """"points": [{"x": 0, "y": 0}, {"x": 4, "y": 4}, {"x": 2, "y": 3}, {"x": 5, "y": 1}, {"x": -1, "y": 2}, {"x": 1, "y": 99}]"""))()
    assertEquals(Set((0, 0), (4, 4), (2, 3)), cells(w, W))
  }

  @Test def aGridIsReadRowByRowAsTileIds(): Unit = {
    val w = world(3, 2, s"""{"type": "grid", "data": ["${W.id} ${G.id} ${A.id}", "${A.id} ${W.id} ${G.id}"]}""")()
    assertEquals(Seq(W, G, A), (0 until 3).map(w.getTile(_, 0)))
    assertEquals(Seq(A, W, G), (0 until 3).map(w.getTile(_, 1)))
  }

  @Test def aGridShorterOrLongerThanTheMapIsReadAsFarAsEitherGoes(): Unit = {
    // Rows and cells past the map's size are left out; what a short grid doesn't reach stays grass
    val w = world(3, 3, s"""{"type": "grid", "data": ["${W.id} ${W.id} ${W.id} ${W.id} ${W.id}", "${W.id}"]}""")()
    assertEquals(Set((0, 0), (1, 0), (2, 0), (0, 1)), cells(w, W))
    val long = world(2, 1, s"""{"type": "grid", "data": ["${A.id} ${A.id}", "${A.id} ${A.id}", "${A.id} ${A.id}"]}""")()
    assertEquals(2, cells(long, A).size)
  }

  /** A packed layer of these cells, as scripts/map_audit.py's `layer_of` writes one: the bytes deflated (zlib's
    * wrapper) and written as base64. */
  private def packed(cells: Array[Byte]): String = {
    val deflater = new java.util.zip.Deflater(9)
    deflater.setInput(cells)
    deflater.finish()
    val out = new java.io.ByteArrayOutputStream()
    val buffer = new Array[Byte](256)
    while (!deflater.finished()) out.write(buffer, 0, deflater.deflate(buffer))
    deflater.end()
    s"""{"type": "packed", "data": "${java.util.Base64.getEncoder.encodeToString(out.toByteArray)}"}"""
  }

  private def refused(what: String)(load: => WorldData): String =
    try { load; fail(s"$what loaded"); "" } catch { case e: IllegalArgumentException => e.getMessage }

  @Test def aPackedLayerIsEveryCellRowByRowATilesIdAByte(): Unit = {
    val w = world(3, 2, packed(Array(W, G, A, A, W, G).map(_.id.toByte)))()
    assertEquals(Seq(W, G, A), (0 until 3).map(w.getTile(_, 0)))
    assertEquals(Seq(A, W, G), (0 until 3).map(w.getTile(_, 1)))
    // An id past 127 is a byte below nought, and is read as the id it is
    val last = Tile.all.last
    assertTrue("the tiles run past what a signed byte holds", last.id > 127)
    assertEquals(last, world(1, 1, packed(Array(last.id.toByte)))().getTile(0, 0))
    // A map of some size comes out as it went in: more rows than the reader's buffer holds at once
    val random = new scala.util.Random(11)
    val (width, height) = (301, 173)
    val cells = Array.fill(width * height)(random.nextInt(Tile.all.size).toByte)
    val big = world(width, height, packed(cells))()
    for (y <- 0 until height; x <- 0 until width)
      if (big.getTile(x, y).id != (cells(y * width + x) & 0xFF)) fail(s"($x,$y) is ${big.getTile(x, y).name}, packed as ${cells(y * width + x) & 0xFF}")
  }

  @Test def aPackedLayerThatIsNotExactlyTheMapsCellsIsRefused(): Unit = {
    // Nobody writes one by hand: fewer cells or more than the map has is a file cut short, or another map's
    val six = Array(W, G, A, A, W, G).map(_.id.toByte)
    assertTrue(refused("a layer of too few cells")(world(3, 3, packed(six))()).contains("fewer cells"))
    assertTrue(refused("a layer of too many cells")(world(2, 2, packed(six))()).contains("more cells"))
    assertTrue(refused("a layer of no cells")(world(2, 2, packed(Array.empty[Byte]))()).contains("fewer cells"))
    assertTrue(refused("data that isn't base64")(world(3, 2, """{"type": "packed", "data": "not base64!"}""")()).contains("base64"))
    assertTrue(refused("data that isn't deflated")(world(3, 2, """{"type": "packed", "data": "AAAAAAAAAAAAAAAA"}""")()).contains("deflated"))
    // ...and the same bytes cut off before their end
    val whole = packed(Array.fill(4000)(W.id.toByte) ++ Array.tabulate(4000)(i => (i % 7).toByte))
    val data = whole.substring(whole.indexOf("\"data\": \"") + 9, whole.length - 2)
    val cut = java.util.Base64.getEncoder.encodeToString(java.util.Base64.getDecoder.decode(data).dropRight(12))
    refused("a layer cut short")(world(80, 100, s"""{"type": "packed", "data": "$cut"}""")())
  }

  /**
   * An id the tileset doesn't have was once read as grass (Tile.fromId), so a map saved against a tile
   * that has since gone, or made by a newer generator than the build, loaded with grass where its walls
   * were, and said nothing: on a client and not its server, or the other way round. It is refused now,
   * the map with it, by either kind of layer, saying which cell.
   */
  @Test def aCellThatIsNoTileIsRefusedAndNotReadAsGrass(): Unit = {
    val none = Tile.all.size
    assertFalse(Tile.isId(none)); assertFalse(Tile.isId(-1)); assertFalse(Tile.isId(255))
    assertTrue(Tile.isId(0)); assertTrue(Tile.isId(none - 1))
    // every id there is names the tile at its place, so nothing between two tiles is a gap
    for ((t, i) <- Tile.all.zipWithIndex) { assertEquals(t.name, i, t.id); assertSame(t, Tile.byId(i)) }
    for (id <- Seq(none, 255, 9999, 1234567)) {
      val message = refused(s"a grid with tile $id")(world(3, 2, s"""{"type": "grid", "data": ["${W.id} ${G.id} ${A.id}", "${A.id} $id ${G.id}"]}""")())
      assertTrue(message, message.contains("(1,1)") || message.contains("row 1"))
    }
    for (id <- Seq(none, 200, 255)) {
      val message = refused(s"a packed layer with tile $id")(world(3, 2, packed(Array(W.id, G.id, A.id, A.id, id, G.id).map(_.toByte)))())
      assertTrue(message, message.contains("(1,1)") && message.contains(id.toString))
    }
    for (row <- Seq("1 x 3", "1 -2 3", "1 2.5 3", "1,2,3"))
      refused(s"a grid's row '$row'")(world(3, 1, s"""{"type": "grid", "data": ["$row"]}""")())
    // (spaces of any kind and number between ids, and before the first, are a grid's as they always were)
    assertEquals(Seq(W, G, A), (0 until 3).map(world(3, 1, s"""{"type": "grid", "data": ["  ${W.id}  ${G.id}\\t${A.id} "]}""")().getTile(_, 0)))
  }

  @Test def aZoneSaysWhereItLiesInTheWorld(): Unit = {
    // `origin`: its map's corner in the world's own cells, which may be below nought (a zone west of the first)
    val w = world(4, 4)(""", "origin": {"x": -720, "y": 1470}""")
    assertEquals((-720, 1470), (w.originX, w.originY))
    assertEquals("a map that doesn't say lies at nought", (0, 0), (world(4, 4)().originX, world(4, 4)().originY))
  }

  @Test def layersAreLaidDownInOrder(): Unit = {
    val w = world(6, 6, layer("fill", A), layer("rect", G, """"x": 1, "y": 1, "width": 4, "height": 4"""),
      layer("points", W, """"points": [{"x": 2, "y": 2}]"""))()
    assertEquals(A, w.getTile(0, 0))
    assertEquals(G, w.getTile(1, 1))
    assertEquals("the last layer to cover a cell is the one it keeps", W, w.getTile(2, 2))
    // And the other way round, the fill wipes out everything under it
    val wiped = world(6, 6, layer("points", W, """"points": [{"x": 2, "y": 2}]"""), layer("fill", A))()
    assertEquals(36, cells(wiped, A).size)
  }

  @Test def aLayerOfAKindNobodyKnowsChangesNothing(): Unit = {
    val w = world(4, 4, layer("spiral", W, """"turns": 3"""))()
    assertEquals(16, cells(w, G).size)
  }

  @Test def spawnPointsOffTheMapAreLeftOut(): Unit = {
    val w = world(10, 8)(""", "spawnPoints": [{"x": 2, "y": 3}, {"x": 10, "y": 3}, {"x": 4, "y": -1}, {"x": 9, "y": 7}]""")
    assertEquals(Seq(new Position(2, 3), new Position(9, 7)), w.spawnPoints)
  }

  @Test def aMapWithNoSpawnPointsOfItsOwnSpawnsInItsMiddle(): Unit = {
    assertEquals(Seq(new Position(5, 4)), world(10, 8)().spawnPoints)
    assertEquals("and one whose every point is off it",
      Seq(new Position(5, 4)), world(10, 8)(""", "spawnPoints": [{"x": 40, "y": 40}]""").spawnPoints)
  }

  @Test def aMapNamesItsBackground(): Unit =
    assertEquals("space", world(4, 4)(""", "background": "space"""").background)

  @Test def aMapThatIsNotThereIsAnErrorNotAnEmptyWorld(): Unit = {
    for (load <- Seq[() => WorldData](() => WorldLoader.loadFromFile("/no/such/map.json"), () => WorldLoader.load("worlds/no_such_map.json")))
      try { load(); fail("a missing map loaded") } catch { case _: IllegalArgumentException => }
  }

  /**
   * Every map a lobby can pick and every zone of the MMO's world (their gatehouses are tiles of their
   * own, as are their buildings' doors and what stands inside them, whose insides are zones too, and the
   * adventures' halls) is written whole, a cell for each of its cells, every one a tile the game has:
   * as a `grid`, or a zone's own map as a `packed` layer (and only those: the insides and halls are
   * small, and are grids), which WorldLoader refuses if it is anything else.
   */
  @Test def everyCellOfEveryMapIsATileTheGameHas(): Unit = {
    val known = Tile.all.map(_.id).toSet
    val names = (0 until WorldRegistry.size).map(WorldRegistry.getFilename) ++ WorldRegistry.MmoAllZones.map(WorldRegistry.mmoZoneFile)
    val packedMaps = scala.collection.mutable.Set[String]()
    for (name <- names) {
      val reader = new FileReader("worlds/" + name)
      val root = try JsonParser.parseReader(reader).getAsJsonObject finally reader.close()
      val (width, height) = (root.get("width").getAsInt, root.get("height").getAsInt)
      val layers = root.getAsJsonArray("layers")
      assertEquals(s"$name is one layer, all of its cells", 1, layers.size())
      for (l <- 0 until layers.size()) {
        val layer = layers.get(l).getAsJsonObject
        layer.get("type").getAsString match {
          case "grid" =>
            val data = layer.getAsJsonArray("data")
            assertEquals(s"$name has a row for each of its $height", height, data.size())
            for (y <- 0 until data.size()) {
              val ids = data.get(y).getAsString.split("\\s+")
              assertEquals(s"$name's row $y has a cell for each of its $width columns", width, ids.length)
              for (id <- ids) assertTrue(s"$name's row $y has tile $id, which the game has no tile for", known.contains(id.toInt))
            }
          case "packed" => packedMaps += name
          case other => fail(s"$name has a $other layer")
        }
      }
      // ...and read by the game, it is the size it says, every cell a tile (a packed layer of any other
      // number of cells, or with an id that is no tile, is refused: above)
      val w = WorldLoader.load("worlds/" + name)
      assertEquals(name, (width, height), (w.width, w.height))
      assertEquals(name, (height, width), (w.tiles.length, w.tiles(0).length))
      for (row <- w.tiles; t <- row) if (t == null || !known(t.id)) fail(s"$name has a cell that is no tile")
    }
    assertEquals("the world's zones are written packed, and nothing else is",
      WorldRegistry.MmoZones.map(WorldRegistry.mmoZoneFile).toSet, packedMaps.toSet)
  }
}
