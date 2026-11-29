package com.gridgame.client.render

import com.gridgame.client.TestClient
import com.gridgame.client.render.hud.RegionTitles
import com.gridgame.common.WorldRegistry
import com.gridgame.common.model._
import com.gridgame.common.protocol._
import org.junit.Assert._
import org.junit.Test

/**
 * What the MMO's HUD says of where we are (RegionTitles, which hud/RegionPainter draws): the region the
 * pill names and the one lettered big as it is walked into, frame by frame as the renderer asks, from a
 * client driven by the server's packets: going into the world, walking, and crossing gates from zone to
 * zone (design/mmo.md, *How it looks*).
 */
class RegionTitlesTest {
  import RegionTitles.{QuietMs, ShowMs}

  /** A zone of the world, 60 cells square, its region a disc in the middle (where its spawn point is,
    * which a client stands on until the server places it), a gate on its north and its south edge. */
  private def zone(title: String, background: String, hub: Boolean = false): WorldData = {
    val base = WorldData.createEmpty(60, 60)
    new WorldData(title, 60, 60, base.tiles, base.spawnPoints, background,
      Seq(Region(title, background, 30, 30, 10, hub)),
      Seq(Gate("north", "x", "south", padX = 27, padY = 0, padWidth = 7, padHeight = 2, arriveX = 30, arriveY = 6),
        Gate("south", "x", "north", padX = 27, padY = 58, padWidth = 7, padHeight = 2, arriveX = 30, arriveY = 53)))
  }
  /** ...and one with a wonder out in its wilds, a disc south of its town (design/mmo.md, *Wonders*). */
  private def zoneWithAWonder(title: String, wonder: String): WorldData = {
    val z = zone(title, "night")
    new WorldData(title, 60, 60, z.tiles, z.spawnPoints, "night", z.regions, z.gates,
      wonders = Seq(Region(wonder, "night", 30, 50, 6)))
  }
  private val citadel = zone("The Citadel", "sky", hub = true)
  private val wildwood = zone("The Wildwood", "sky")
  private val archipelago = zone("The Archipelago", "sea")

  private val t = new TestClient(citadel)
  private val c = t.client
  private val said = new RegionTitles
  private var now = 1000000L
  private var moves = 0

  /** A frame, as the renderer draws one `ms` after the last: where we are drawn, whether the server has
    * placed us, whether this world came through a gate. The region lettered in it, by name, or null. */
  private def frame(ms: Long = 16): String = {
    now += ms
    val at = c.getLocalPosition
    said.frame(c.getWorld, c.getWorld.regionAt(at.getX, at.getY), c.getWorld.wonderAt(at.getX, at.getY), c.isPlaced,
      c.zoneChange != null, now)
    // RegionPainter letters nothing until the server has placed us
    val r = if (c.isPlaced) said.lettered(now) else null
    if (r == null) null else r.name
  }

  /** Frames for `ms`: every region lettered in them, in order, once each. */
  private def frames(ms: Long): Seq[String] =
    (0L until ms by 16L).map(_ => frame()).filter(_ != null).distinct

  private def named: String = if (said.shown == null) "the wilds" else said.shown.name

  /** The server puts us at (x, y) (a move of its own, which the client takes at once). */
  private def walkTo(x: Int, y: Int): Unit = { moves += 1; t.update(t.id, x, y, serverMoves = moves) }

  private def intoTheWorld(): Unit = {
    c.joinMmo()
    t.lobby(LobbyAction.JOINED, lobbyId = 40, status = 1)
    t.startMatch(spawn = (30, 30))
  }

  /** Through a gate into `next`: the zone left says we are going (the cut), the next zone's world is set
    * (its WORLD_INFO), frames pass while we are in neither, then its join echo places us at (x, y). */
  private def cross(into: String, next: WorldData, x: Int, y: Int): Seq[String] = {
    t.gameEvent(GameEvent.CROSSING, who = t.id, rank = CrossingWord.GOING, team = WorldRegistry.MmoZones.indexOf(into).toByte)
    val dark = frames(100)
    c.setWorld(next)
    val waiting = frames(200)
    t.join(t.id, x, y, name = "me", charId = c.selectedCharacterId)
    assertTrue(c.isPlaced)
    dark ++ waiting ++ frames(ShowMs + 500)
  }

  @Test def aRegionWalkedIntoIsLetteredOnceAWhile(): Unit = {
    intoTheWorld()
    assertEquals("going in, the hub's name goes up", Seq("The Citadel"), frames(ShowMs + 500))
    assertEquals("The Citadel", named)
    walkTo(30, 5)
    assertEquals(Seq(), frames(1000))
    assertEquals("the wilds", named)
    // Back within QuietMs: named, not lettered again
    walkTo(30, 28)
    assertEquals(Seq(), frames(1000))
    assertEquals("The Citadel", named)
    // Away longer than that: lettered again as we come back
    walkTo(30, 5)
    frames(QuietMs + 100)
    walkTo(30, 28)
    assertEquals(Seq("The Citadel"), frames(ShowMs + 500))
  }

  @Test def aWonderWalkedIntoIsNamedAndLetteredAsFound(): Unit = {
    val necropolis = zoneWithAWonder("The Necropolis", "The Soul Well")
    intoTheWorld()
    frames(ShowMs + 500)
    walkTo(30, 3)
    frames(1000)
    assertEquals(Seq(), cross("necropolis", necropolis, 30, 6))
    assertEquals("the wilds", named)
    // Out of the wilds into the wonder's disc: the pill names it, and its name goes up as something found
    walkTo(30, 46)
    assertEquals(Seq("The Soul Well"), frames(ShowMs + 500))
    assertEquals("The Soul Well", named)
    assertTrue("lettered as found", said.discovered)
    // Out of it and back in a moment: named again, not lettered again
    walkTo(30, 42)
    assertEquals(Seq(), frames(1000))
    assertEquals("the wilds", named)
    walkTo(30, 50)
    assertEquals(Seq(), frames(1000))
    assertEquals("The Soul Well", named)
    // Its town walked into long after is lettered as a town is, and is nothing found
    walkTo(30, 42)
    frames(QuietMs + 100)
    walkTo(30, 30)
    assertEquals(Seq("The Necropolis"), frames(ShowMs + 500))
    assertFalse("a town is walked into, not found", said.discovered)
    // ...and the wonder again, long after: found again
    walkTo(30, 50)
    assertEquals(Seq("The Soul Well"), frames(ShowMs + 500))
    assertTrue(said.discovered)
  }

  @Test def nothingIsSaidBeforeTheServerPlacesUs(): Unit = {
    c.joinMmo()
    t.lobby(LobbyAction.JOINED, lobbyId = 40, status = 1)
    t.lobby(LobbyAction.GAME_STARTING)
    c.setWorld(citadel)
    // Standing on the spawn point the client puts us on until its join echo: in the region, and quiet
    assertEquals("The Citadel", c.getWorld.regionAt(c.getLocalPosition.getX, c.getLocalPosition.getY).name)
    assertEquals(Seq(), frames(500))
    assertNull(said.shown)
    t.join(t.id, 30, 30, name = "me")
    assertEquals(Seq("The Citadel"), frames(500))
  }

  @Test def throughAGateNoZoneBehindIsEverLetteredAgain(): Unit = {
    intoTheWorld()
    assertEquals(Seq("The Citadel"), frames(ShowMs + 500))
    walkTo(30, 3)
    frames(1000)
    // Into the Wildwood through its south gate, arriving in its wilds: the zone's name was lettered over
    // the frame as we crossed (RegionPainter.drawZoneTitle), and nothing is lettered under it
    assertEquals(Seq(), cross("wildwood", wildwood, 30, 53))
    assertEquals("the wilds", named)
    // On through its north gate into the Archipelago, two hops from the Citadel: still nothing
    walkTo(30, 3)
    frames(1000)
    assertEquals(Seq(), cross("archipelago", archipelago, 30, 53))
    // Its region walked into soon after, from the gate: the zone's name was its announcement
    walkTo(30, 30)
    assertEquals(Seq(), frames(ShowMs))
    assertEquals("The Archipelago", named)
    // Left, and come back to long after: lettered, as any region is
    walkTo(30, 50)
    frames(QuietMs + 100)
    walkTo(30, 30)
    assertEquals(Seq("The Archipelago"), frames(ShowMs + 500))
  }

  @Test def aRegionsNameUpAsWeCrossGoesWithTheZone(): Unit = {
    intoTheWorld()
    // Through the gate a moment after the Citadel's name went up, before it was down
    assertEquals("The Citadel", frame())
    walkTo(30, 3)
    assertEquals(Seq(), cross("wildwood", wildwood, 30, 53))
  }
}
