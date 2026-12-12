package com.gridgame.client.render

import com.gridgame.common.model.{Escort, Gate, NpcDef, Playable, Position, QuestDef, QuestLog, QuestState, Tile, WorldData}
import org.junit.Assert._
import org.junit.Test

/**
 * Where the zone's map (hud/ZoneMapPainter: what Tab holds up in the MMO's world) lies and what it marks,
 * with no window (ZoneMapLayout): the map laid as the match lays it, up on the map up on the screen, inside
 * its box and centred in it; each gate's arrow pointing out across its own border; a camp marked while a
 * quest of ours still wants its mob; and an escort's way, the gate the quests' tracker names.
 */
class ZoneMapLayoutTest {
  private val Eps = 1e-3f

  @Test def theMapIsLaidAsTheMatchLaysItInsideItsBoxAndCentred(): Unit = {
    val l = new ZoneMapLayout
    l.fit(800, 790, 100f, 80f, 1400f, 600f)
    val xs = Seq(l.cornerX(0, 0), l.cornerX(800, 0), l.cornerX(800, 790), l.cornerX(0, 790))
    val ys = Seq(l.cornerY(0, 0), l.cornerY(800, 0), l.cornerY(800, 790), l.cornerY(0, 790))
    for (x <- xs) assertTrue(s"$x across", x >= 100f - Eps && x <= 1500f + Eps)
    for (y <- ys) assertTrue(s"$y down", y >= 80f - Eps && y <= 680f + Eps)
    // as tall as the box (the box is wider than the map's diamond), and in the middle of it both ways
    assertEquals(80f, ys.min, Eps); assertEquals(680f, ys.max, Eps)
    assertEquals(800f, (xs.min + xs.max) / 2f, Eps)
    // the top corner is cell (0, 0)'s, the map's own (0, 0) up the screen, as the match draws it
    assertEquals(ys.min, l.cornerY(0, 0), Eps)
  }

  @Test def aWayOnTheScreenIsTheSameWayOnTheMap(): Unit = {
    val l = new ZoneMapLayout
    l.fit(400, 400, 0f, 0f, 1000f, 500f)
    // Any two cells lie apart on the map as they do in the match, scaled: IsometricTransform's mapping
    val cells = Seq((10.0, 20.0), (200.5, 30.0), (399.0, 399.0), (0.0, 250.0), (123.25, 77.75))
    for ((ax, ay) <- cells; (bx, by) <- cells) {
      val mx = IsometricTransform.worldToScreenX(bx, by, 0) - IsometricTransform.worldToScreenX(ax, ay, 0)
      val my = IsometricTransform.worldToScreenY(bx, by, 0) - IsometricTransform.worldToScreenY(ax, ay, 0)
      val scale = l.k / com.gridgame.common.Constants.ISO_HALF_W
      assertEquals((mx * scale).toFloat, l.sx(bx, by) - l.sx(ax, ay), 1e-2f)
      assertEquals((my * scale).toFloat, l.sy(bx, by) - l.sy(ax, ay), 1e-2f)
    }
    // a cell's middle is the middle of its four corners
    assertEquals((l.cornerX(7, 3) + l.cornerX(8, 3) + l.cornerX(8, 4) + l.cornerX(7, 4)) / 4f, l.sx(7, 3), Eps)
    assertEquals((l.cornerY(7, 3) + l.cornerY(8, 3) + l.cornerY(8, 4) + l.cornerY(7, 4)) / 4f, l.sy(7, 3), Eps)
  }

  @Test def aBuildingsInsideIsNeverDrawnMoreThanSoMuchACell(): Unit = {
    val l = new ZoneMapLayout
    l.fit(26, 18, 0f, 0f, 1600f, 800f)
    assertEquals(ZoneMapLayout.MostPerCell, l.k, Eps)
    // and still in the middle of its box
    assertEquals(800f, (l.cornerX(0, 18) + l.cornerX(26, 0)) / 2f, Eps)
    assertEquals(400f, (l.cornerY(0, 0) + l.cornerY(26, 18)) / 2f, Eps)
  }

  // A zone in small, its own ground inside an apron of 10, a gate on each border and a door in its town
  private def zone(): WorldData = {
    val w = 100; val h = 90
    new WorldData("zone", w, h, Array.fill[Tile](h, w)(Tile.Grass), Seq(new Position(50, 45)),
      gates = Seq(
        Gate("west", "shop", "door", 50, 45, 3, 2, 51, 48, door = true),
        Gate("north", "a", "south", 47, 10, 7, 6, 50, 20),
        Gate("east", "b", "west", 84, 40, 6, 7, 80, 43),
        Gate("south", "c", "north", 47, 74, 7, 6, 50, 70),
        Gate("west", "d", "east", 10, 40, 6, 7, 20, 43)),
      play = Playable(10, 10, 80, 70))
  }

  @Test def eachGatesArrowPointsOutAcrossItsOwnBorder(): Unit = {
    val world = zone()
    val l = new ZoneMapLayout
    l.fit(world.width, world.height, 0f, 0f, 1000f, 500f)
    assertEquals(Seq(-1, 2, 1, 3, 0), world.gates.map(g => ZoneMapLayout.sideOf(world, g)))
    for (g <- world.gates if !g.door) {
      val side = ZoneMapLayout.sideOf(world, g)
      val ox = ZoneMapLayout.OutX(side); val oy = ZoneMapLayout.OutY(side)
      assertEquals(1f, Math.hypot(ox, oy).toFloat, Eps)
      // the way a step out of the zone through it goes across the screen
      val (dx, dy) = side match { case 0 => (-1, 0); case 1 => (1, 0); case 2 => (0, -1); case _ => (0, 1) }
      val sx = l.sx(g.padX + dx, g.padY + dy) - l.sx(g.padX, g.padY)
      val sy = l.sy(g.padX + dx, g.padY + dy) - l.sy(g.padX, g.padY)
      val len = Math.hypot(sx, sy).toFloat
      assertEquals(g.name, sx / len, ox, Eps)
      assertEquals(g.name, sy / len, oy, Eps)
    }
  }

  @Test def aCampIsMarkedWhileAQuestOfOursStillWantsItsMob(): Unit = {
    val q = QuestDef.all.find(!_.isEscort).get
    val mob = q.target.id.id
    val log = new QuestLog
    assertFalse("not taken", ZoneMapLayout.wanted(mob, log))
    log.set(q.id, QuestState.Active, 0)
    assertTrue("taken", ZoneMapLayout.wanted(mob, log))
    log.set(q.id, QuestState.Active, q.count - 1)
    assertTrue("a kill to go", ZoneMapLayout.wanted(mob, log))
    log.set(q.id, QuestState.Active, q.count)
    assertFalse("every kill made: its giver is what to look for", ZoneMapLayout.wanted(mob, log))
    log.set(q.id, QuestState.Done, q.count)
    assertFalse("handed in", ZoneMapLayout.wanted(mob, log))
    // and no other mob's camps for it
    val other = QuestDef.all.find(o => !o.isEscort && o.target.id.id != mob).get.target.id.id
    log.set(q.id, QuestState.Active, 0)
    assertEquals(QuestDef.countingKillsOf(other).exists(o => log.state(o.id) == QuestState.Active), ZoneMapLayout.wanted(other, log))
  }

  @Test def ofTheCampsNoQuestWantsOnlyThoseRoundUsAreDrawnFadingOut(): Unit = {
    // A zone four times as wide has six to nine hundred camps: drawn every one, they buried its map. Those no quest
    // of ours wants are drawn a screen or two round us, wholly, then fading, then not at all
    assertEquals(1f, ZoneMapLayout.nearAlpha(0, 0), 0f)
    assertEquals("wholly, a screen off", 1f, ZoneMapLayout.nearAlpha(ZoneMapLayout.NearFullCells, 0), 0f)
    val between = ZoneMapLayout.nearAlpha(0, (ZoneMapLayout.NearFullCells + ZoneMapLayout.NearCells) / 2)
    assertTrue(s"fading: $between", between > 0.3f && between < 0.7f)
    assertEquals("not at all past it", 0f, ZoneMapLayout.nearAlpha(ZoneMapLayout.NearCells, 1), 0f)
    assertEquals(0f, ZoneMapLayout.nearAlpha(-400, 900), 0f)
    // by the distance on the map, whichever way
    assertEquals(ZoneMapLayout.nearAlpha(70, 50), ZoneMapLayout.nearAlpha(-50, -70), 1e-6f)
  }

  @Test def ofTheCampsAQuestWantsTheNearestToUsBeat(): Unit = {
    // Eight camps along a line, every other one wanted: the nearest three wanted to (500, 0) beat, nearest first
    val xs = Array(0, 100, 200, 300, 400, 500, 600, 700)
    val ys = Array.fill(8)(0)
    val wanted = Array(true, false, true, false, true, false, true, false)
    val into = new Array[Int](ZoneMapLayout.BeatNearest)
    val dist = new Array[Double](ZoneMapLayout.BeatNearest)
    assertEquals(3, ZoneMapLayout.BeatNearest)
    assertEquals(3, ZoneMapLayout.nearestWanted(xs, ys, wanted, placed = true, 500, 0, into, dist))
    assertEquals(Seq(4, 6, 2), into.toSeq)
    // whichever order they come in
    val rev = Array(700, 600, 500, 400, 300, 200, 100, 0)
    assertEquals(3, ZoneMapLayout.nearestWanted(rev, ys, wanted.reverse, placed = true, 450, 0, into, dist))
    assertEquals(Seq(3, 1, 5), into.toSeq)
    // fewer wanted than beat: as many as there are; none wanted: none
    val one = Array(false, false, false, false, false, true, false, false)
    assertEquals(1, ZoneMapLayout.nearestWanted(xs, ys, one, placed = true, 0, 0, into, dist))
    assertEquals(5, into(0))
    assertEquals(0, ZoneMapLayout.nearestWanted(xs, ys, new Array[Boolean](8), placed = true, 0, 0, into, dist))
    // not placed (in neither zone): the first of them, never where we were
    assertEquals(3, ZoneMapLayout.nearestWanted(xs, ys, wanted, placed = false, 700, 0, into, dist))
    assertEquals(Seq(0, 2, 4), into.toSeq)
  }

  @Test def anEscortsWayIsTheGateTheTrackerNames(): Unit = {
    val world = zone()
    val nessa = QuestDef.givenBy(NpcDef.named("nessa")).head
    val log = new QuestLog
    assertEquals("nobody with us", ZoneMapLayout.NoWay, ZoneMapLayout.escortWay(world, "citadel", log))
    log.set(nessa.id, QuestState.Active, 0)
    assertEquals("taken, not yet picked up", ZoneMapLayout.NoWay, ZoneMapLayout.escortWay(world, "citadel", log))
    log.set(nessa.id, QuestState.Active, Escort.With)
    // home to the Necropolis from the Citadel: its west gate (the border's, never the door of the same name)
    val name = Escort.nextGate("citadel", nessa.to)
    assertEquals("west", name)
    assertEquals(4, ZoneMapLayout.escortWay(world, "citadel", log))
    // in her own zone: into its town
    assertEquals(ZoneMapLayout.IntoTown, ZoneMapLayout.escortWay(world, nessa.to, log))
    // nowhere the way isn't known from (a building's inside)
    assertEquals(ZoneMapLayout.NoWay, ZoneMapLayout.escortWay(world, null, log))
  }
}
