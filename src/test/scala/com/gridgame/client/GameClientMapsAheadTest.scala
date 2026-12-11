package com.gridgame.client

import com.gridgame.common.WorldRegistry
import com.gridgame.common.model._
import com.gridgame.common.protocol._
import org.junit.Assert._
import org.junit.Test

import java.util.concurrent.ConcurrentHashMap
import java.util.concurrent.atomic.AtomicInteger

/**
 * The maps the client has in hand ahead of a gate (client/game ZoneChange, `lookAhead`; design/mmo.md,
 * *Crossing*): the zone across the nearest gate loaded once we are within reach of it (by the zone's size:
 * Crossing.loadAheadCells), on a thread of its own, and no other zone's (a zone four times as wide is a hundred megabytes ready to draw); the
 * rooms behind the doors in reach beside it; the zone we leave kept as it is, and taken back as it was when we
 * go back into it, so a town's zone is never loaded again behind a building's door; every map let go once its
 * gate is out of reach, and with the world; and a map kept made ready again once the next world is drawn.
 *
 * The maps are the test's own, by the names the registry has for the real ones, and its loader counts what it
 * is asked for.
 */
class GameClientMapsAheadTest {
  // (a reach of the test's own, a big zone's: its maps are small, and by their size a gate would reach 40)
  private val Reach = Crossing.LoadAheadMost
  private val Keep = Crossing.KeepAheadCells
  private def fileOf(zone: String): String = WorldRegistry.mmoZoneFile(zone)

  // The Citadel in small: 600 x 700, a gate north into the Wildwood and one east into the Colony, a couple of
  // hundred cells apart, and its shop's door far south of them both
  private val north = Gate("north", "wildwood", "south", padX = 400, padY = 0, padWidth = 7, padHeight = 6, arriveX = 403, arriveY = 10)
  private val east = Gate("east", "colony", "west", padX = 594, padY = 100, padWidth = 6, padHeight = 7, arriveX = 588, arriveY = 103)
  private val shopDoor = Gate("shop", "citadel_shop", "door", padX = 500, padY = 600, padWidth = 3, padHeight = 1, arriveX = 501, arriveY = 602, door = true)
  // (and, for the case that wants a room and a zone in reach at once, a tavern's door by the east gate)
  private val tavernDoor = Gate("tavern", "citadel_tavern", "door", padX = 560, padY = 250, padWidth = 3, padHeight = 1, arriveX = 561, arriveY = 252, door = true)
  private def grass(name: String, w: Int, h: Int, gates: Gate*): WorldData = {
    val base = WorldData.createEmpty(w, h)
    new WorldData(name, w, h, base.tiles, base.spawnPoints, "sky", Seq(Region(name, "sky", w / 2, h / 2, 5, hub = true)), gates)
  }
  private val citadel = grass("The Citadel", 600, 700, north, east, shopDoor)

  // What the loader is asked for, and what it hands back: a map for each file, made anew each time
  private val loads = new ConcurrentHashMap[String, AtomicInteger]()
  private def loaded(zone: String): Int = { val n = loads.get(fileOf(zone)); if (n == null) 0 else n.get }
  /** How often each of `zones` has been loaded, once the loaders' thread has been given a moment to get to
    * what was asked of it (it loads on its own time) and then a moment more, for anything asked twice. */
  private def loadedOnceSettled(zones: String*): Seq[Int] = {
    val deadline = System.currentTimeMillis() + 3000
    while (zones.exists(loaded(_) == 0) && System.currentTimeMillis() < deadline) Thread.sleep(5)
    Thread.sleep(60)
    zones.map(loaded)
  }
  private def mapOf(file: String): WorldData = file match {
    case f if f == fileOf("citadel") => grass("The Citadel", 600, 700, north, east, shopDoor)
    case f if f == fileOf("wildwood") =>
      grass("The Wildwood", 600, 700, Gate("south", "citadel", "north", padX = 400, padY = 694, padWidth = 7, padHeight = 6, arriveX = 403, arriveY = 688))
    case f if f == fileOf("colony") =>
      grass("The Colony", 600, 700, Gate("west", "citadel", "east", padX = 0, padY = 100, padWidth = 6, padHeight = 7, arriveX = 10, arriveY = 103))
    case f if f == fileOf("citadel_shop") =>
      // (a long room: its far end is further from its door than any gate's reach)
      grass("Shop", 20, 400, Gate("door", "citadel", "shop", padX = 9, padY = 399, padWidth = 3, padHeight = 1, arriveX = 10, arriveY = 397, door = true))
    case f if f == fileOf("citadel_tavern") =>
      grass("Tavern", 20, 20, Gate("door", "citadel", "tavern", padX = 9, padY = 19, padWidth = 3, padHeight = 1, arriveX = 10, arriveY = 17, door = true))
  }

  private val t = new TestClient(citadel)
  private val c = t.client
  c.loadAheadCells = Reach
  private val zoneA = new Object
  private var conn: AnyRef = zoneA
  private var seq = 70000
  private def nextSeq(): Int = { seq += 1; seq }
  private var moves = 0

  // The app's glue (MatchWindow.loadWorld): the map the server names is the one in hand, if one is
  private val taken = new java.util.ArrayList[(String, WorldData, Boolean)]()
  c.zoneMapLoader = file => { loads.computeIfAbsent(file, _ => new AtomicInteger()).incrementAndGet(); mapOf(file) }
  c.setWorldFileListener { file =>
    val ahead = c.preloadedWorld(file)
    val world = if (ahead != null) ahead else mapOf(file)
    taken.add((file, world, ahead != null))
    c.setWorld(world)
  }

  private def heard(p: Packet): Unit = { c.heardFromServer(conn, p); c.processQueued() }

  /** In the world, in the Citadel (or a Citadel of the case's own), at (x, y). */
  private def inTheCitadelAt(x: Int, y: Int, world: WorldData = citadel): Unit = {
    c.joinMmo()
    t.lobby(LobbyAction.JOINED, lobbyId = 40, status = 1)
    t.lobby(LobbyAction.GAME_STARTING)
    c.inZoneOn(zoneA)
    c.zoneHere = "citadel"
    c.setWorld(world)
    t.join(t.id, x, y, "me", c.selectedCharacterId)
    assertEquals((x, y), t.at)
  }

  /** Put down at (x, y) by the server, and the maps in hand looked at as a step there looks at them. */
  private def standAt(x: Int, y: Int): Unit = {
    moves += 1
    t.update(t.id, x, y, serverMoves = moves)
    assertEquals((x, y), t.at)
    c.lookAhead()
  }

  /** Through a gate into `zone`, arriving at (x, y) of it: the cut, the next zone's world, its join echo. */
  private def crossInto(zone: String, x: Int, y: Int): WorldData = {
    heard(new GameEventPacket(nextSeq(), t.id, GameEvent.CROSSING, 40.toShort, 0, 0.toShort, 0.toShort, null, CrossingWord.GOING,
      0.toShort, 0.toShort, WorldRegistry.mmoZoneIndex(zone).toByte))
    assertTrue(c.inNeitherZone)
    conn = new Object
    c.arrivingOn(conn)
    heard(new AuthResponsePacket(nextSeq(), true, t.id, "Joined the world"))
    heard(new WorldInfoPacket(nextSeq(), fileOf(zone)))
    heard(new PlayerJoinPacket(nextSeq(), t.id, Packet.getCurrentTimestamp, new Position(x, y), 0xFF00AA00, "me", 100,
      c.selectedCharacterId, 0.toByte))
    assertTrue(c.isPlaced)
    assertEquals(zone, c.zoneHere)
    moves = 0
    c.getWorld
  }

  @Test def theZoneAcrossIsLoadedAheadOnceWeAreNearItsGate(): Unit = {
    // Further from the north gate's pad than its reach (and from the east gate's): nothing
    inTheCitadelAt(403, 5 + Reach + 1)
    c.lookAhead()
    assertEquals(0, c.mapsAhead)
    // A step nearer, a real one: within reach, and the Wildwood is loading, once, on a thread of its own
    c.movePlayer(0, -1)
    assertEquals((403, 5 + Reach), t.at)
    assertTrue(c.loadingAheadOf(fileOf("wildwood")))
    assertFalse("and no other", c.loadingAheadOf(fileOf("colony")))
    for (step <- 1 to 30) standAt(403, 5 + Reach - step)
    val wildwood = c.preloadedWorld(fileOf("wildwood"))
    assertEquals("The Wildwood", wildwood.name)
    assertEquals("once, however many steps", 1, loaded("wildwood"))
    assertNull("taken once", c.preloadedWorld(fileOf("wildwood")))
  }

  @Test def aGatesReachGoesByHowBigTheZoneIs(): Unit = {
    // A twentieth of the zone's width, 40 at the least and 200 at the most: today's zones as they always were
    assertEquals(40, Crossing.loadAheadCells(800))
    assertEquals(40, Crossing.loadAheadCells(790))
    assertEquals("a room", 40, Crossing.loadAheadCells(44))
    assertEquals("a zone four times as wide", 148, Crossing.loadAheadCells(2960))
    assertEquals(160, Crossing.loadAheadCells(3200))
    assertEquals(200, Crossing.loadAheadCells(4096))
    assertEquals(200, Crossing.loadAheadCells(100000))
    // ...and with nothing said the client goes by the map it is in: this Citadel is 700 across, so 40
    c.loadAheadCells = -1
    inTheCitadelAt(403, 5 + 41)
    c.lookAhead()
    assertEquals(0, c.mapsAhead)
    standAt(403, 5 + 40)
    assertTrue(c.loadingAheadOf(fileOf("wildwood")))
    // kept the little past it, then let go
    standAt(403, 5 + 40 + Keep)
    assertTrue(c.loadingAheadOf(fileOf("wildwood")))
    standAt(403, 5 + 40 + Keep + 1)
    assertEquals(0, c.mapsAhead)
  }

  @Test def onlyTheZoneAcrossTheNearestGateIsInHand(): Unit = {
    // By the north gate: the Wildwood
    inTheCitadelAt(403, 100)
    c.lookAhead()
    assertTrue(c.loadingAheadOf(fileOf("wildwood")))
    assertEquals(1, c.mapsAhead)
    // Walked east along the border: both gates in reach, the east one the nearer, but not by enough to
    // let a zone in hand go for it (a walk along the line between two gates would load both over and over)
    standAt(480, 100)
    assertTrue(Crossing.cellsFrom(north, 480, 100) <= Reach && Crossing.cellsFrom(east, 480, 100) < Crossing.cellsFrom(north, 480, 100))
    assertTrue("the Wildwood still", c.loadingAheadOf(fileOf("wildwood")))
    assertFalse(c.loadingAheadOf(fileOf("colony")))
    // Nearer the east gate than the north one by more than that: the Colony's, and the Wildwood's let go
    standAt(570, 103)
    assertTrue(Crossing.cellsFrom(east, 570, 103) + Keep < Crossing.cellsFrom(north, 570, 103))
    assertTrue(c.loadingAheadOf(fileOf("colony")))
    assertFalse("one zone's map in hand, never two", c.loadingAheadOf(fileOf("wildwood")))
    assertEquals(1, c.mapsAhead)
    // ...and back to where the Wildwood's was kept: the Colony's now, by the same rule
    standAt(480, 100)
    assertTrue(c.loadingAheadOf(fileOf("colony")))
    assertEquals(1, c.mapsAhead)
    // (the Colony's read once; the Wildwood's once too, or never, if it was let go before its turn came)
    assertEquals("read once", Seq(1), loadedOnceSettled("colony"))
    assertTrue(s"the Wildwood's ${loaded("wildwood")} times", loaded("wildwood") <= 1)
  }

  @Test def aMapLetGoBeforeItsLoadingBeganIsNeverBegun(): Unit = {
    // The loaders' thread reads one map at a time. With it busy on the Wildwood's, the Colony's waits its turn;
    // let go while it waits (we walked back out of its gate's reach), it is never read at all
    val busy = new java.util.concurrent.CountDownLatch(1)
    val begun = new java.util.concurrent.CountDownLatch(1)
    c.zoneMapLoader = file => {
      loads.computeIfAbsent(file, _ => new AtomicInteger()).incrementAndGet()
      if (file == fileOf("wildwood")) { begun.countDown(); busy.await(10, java.util.concurrent.TimeUnit.SECONDS) }
      mapOf(file)
    }
    try {
      inTheCitadelAt(403, 100)
      c.lookAhead()
      assertTrue("the Wildwood's being read", begun.await(5, java.util.concurrent.TimeUnit.SECONDS))
      // By the east gate: the Wildwood's let go (its reading can't be stopped), the Colony's asked for
      standAt(570, 103)
      assertTrue(c.loadingAheadOf(fileOf("colony")))
      assertFalse(c.loadingAheadOf(fileOf("wildwood")))
      // ...and out of every gate's reach before the loaders get to it
      standAt(300, 400)
      assertEquals(0, c.mapsAhead)
    } finally busy.countDown()
    // The loaders' thread free again: something asked for after it is read, and the Colony's never was
    standAt(403, 100)
    assertNotNull(c.preloadedWorld(fileOf("wildwood")))
    assertEquals("the Wildwood's, twice asked for", 2, loaded("wildwood"))
    assertEquals("the Colony's, let go before its turn", 0, loaded("colony"))
  }

  @Test def aZoneInHandIsKeptALittlePastItsGatesReachThenLetGo(): Unit = {
    inTheCitadelAt(403, 5 + Reach)
    c.lookAhead()
    assertTrue(c.loadingAheadOf(fileOf("wildwood")))
    // Back out of reach, and a little: still in hand (walking along the line loads it once)
    standAt(403, 5 + Reach + Keep)
    assertTrue(c.loadingAheadOf(fileOf("wildwood")))
    standAt(403, 5 + Reach + 1)
    standAt(403, 5 + Reach)
    assertEquals(Seq(1), loadedOnceSettled("wildwood"))
    // Further than that: let go, and not begun again until we are back in reach
    standAt(403, 5 + Reach + Keep + 1)
    assertEquals(0, c.mapsAhead)
    standAt(403, 5 + Reach + 1)
    assertEquals(0, c.mapsAhead)
    standAt(403, 5 + Reach)
    assertTrue(c.loadingAheadOf(fileOf("wildwood")))
    assertNotNull(c.preloadedWorld(fileOf("wildwood")))
    assertEquals(2, loaded("wildwood"))
  }

  @Test def theRoomsBehindTheDoorsInReachAreKeptBesideIt(): Unit = {
    // By the shop's door, every gate far off: its inside, a room
    inTheCitadelAt(501, 605, grass("The Citadel", 600, 700, north, east, shopDoor, tavernDoor))
    c.lookAhead()
    assertTrue(c.loadingAheadOf(fileOf("citadel_shop")))
    assertEquals(1, c.mapsAhead)
    // By the east gate, the tavern's door out of reach: the Colony's, and the shop's inside let go
    standAt(561, 40)
    assertTrue(Crossing.cellsFrom(tavernDoor, 561, 40) > Reach && Crossing.cellsFrom(east, 561, 40) <= Reach)
    assertTrue(c.loadingAheadOf(fileOf("colony")))
    assertEquals(1, c.mapsAhead)
    // The tavern's door in reach as well: its inside beside the zone's map, which a room never takes the place of
    standAt(561, 60)
    assertTrue(Crossing.cellsFrom(tavernDoor, 561, 60) <= Reach && Crossing.cellsFrom(east, 561, 60) <= Reach)
    assertTrue(c.loadingAheadOf(fileOf("citadel_tavern")))
    assertTrue("a room beside it lets no zone go", c.loadingAheadOf(fileOf("colony")))
    assertEquals(2, c.mapsAhead)
    standAt(561, 255)
    assertEquals(2, c.mapsAhead)
    assertEquals("each read once", Seq(1, 1), loadedOnceSettled("citadel_tavern", "colony"))
    assertTrue(s"the shop's ${loaded("citadel_shop")} times", loaded("citadel_shop") <= 1)
  }

  @Test def theZoneWeLeaveStaysInHandAndIsTakenBackAsItWas(): Unit = {
    inTheCitadelAt(403, 10)
    c.lookAhead()
    // Through the north gate into the Wildwood, arriving at its gate back: the Wildwood's map the one loaded
    // ahead, and the Citadel's kept, the very map we walked, nothing loaded for it
    val wildwood = crossInto("wildwood", 403, 688)
    assertEquals("The Wildwood", wildwood.name)
    assertTrue("the next zone's map was in hand", taken.get(taken.size - 1)._3)
    assertTrue(c.loadingAheadOf(fileOf("citadel")))
    assertEquals(1, c.mapsAhead)
    assertEquals(0, loaded("citadel"))
    // Back through it: the Citadel as we left it, and the Wildwood kept in its turn
    val back = crossInto("citadel", 403, 10)
    assertSame("the map we left, not one read again", citadel, back)
    assertEquals(0, loaded("citadel"))
    assertTrue(c.loadingAheadOf(fileOf("wildwood")))
    assertEquals(1, c.mapsAhead)
    assertSame(wildwood, crossInto("wildwood", 403, 688))
    assertEquals("the Wildwood read once in all", 1, loaded("wildwood"))
  }

  @Test def aZoneLeftAndWalkedAwayFromIsLetGo(): Unit = {
    inTheCitadelAt(403, 10)
    c.lookAhead()
    crossInto("wildwood", 403, 688)
    assertTrue(c.loadingAheadOf(fileOf("citadel")))
    // Out of its gate's reach, and the little past it
    standAt(403, 694 - Reach - Keep)
    assertTrue(c.loadingAheadOf(fileOf("citadel")))
    standAt(403, 694 - Reach - Keep - 1)
    assertEquals("nothing holds the zone we left", 0, c.mapsAhead)
  }

  @Test def aTownsZoneIsKeptWhileWeAreInItsBuildingHoweverFarIn(): Unit = {
    inTheCitadelAt(501, 602)
    c.lookAhead()
    val shop = crossInto("citadel_shop", 10, 397)
    assertEquals("Shop", shop.name)
    assertTrue(c.loadingAheadOf(fileOf("citadel")))
    // To the room's far end, further from its door than any gate reaches: the town's zone is still in hand
    standAt(10, 5)
    assertTrue(Crossing.cellsFrom(shop.gates.head, 10, 5) > Reach + Keep)
    assertTrue("kept while we are inside, however far in", c.loadingAheadOf(fileOf("citadel")))
    assertEquals(1, c.mapsAhead)
    // Out again: the town as we left it, never read again; and the room kept beside it, its door in reach
    standAt(10, 397)
    assertSame(citadel, crossInto("citadel", 501, 602))
    assertEquals("the town's zone was never loaded behind the door", 0, loaded("citadel"))
    assertTrue(c.loadingAheadOf(fileOf("citadel_shop")))
    assertSame("and the room as it was", shop, crossInto("citadel_shop", 10, 397))
    assertEquals(1, loaded("citadel_shop"))
  }

  @Test def lookingAheadAtEveryStepAllocatesNothing(): Unit = {
    // It is asked at every step of ours, on the render thread: with a room and a zone in hand and nothing to
    // begin or let go, it makes nothing
    inTheCitadelAt(561, 60, grass("The Citadel", 600, 700, north, east, shopDoor, tavernDoor))
    c.lookAhead()
    assertEquals(2, c.mapsAhead)
    assertEquals(Seq(1, 1), loadedOnceSettled("citadel_tavern", "colony"))
    val threads = java.lang.management.ManagementFactory.getThreadMXBean.asInstanceOf[com.sun.management.ThreadMXBean]
    val me = Thread.currentThread.getId
    def allocatedBy(n: Int): Long = {
      val before = threads.getThreadAllocatedBytes(me)
      var i = 0
      while (i < n) { c.lookAhead(); i += 1 }
      threads.getThreadAllocatedBytes(me) - before
    }
    allocatedBy(20000) // (warm: the measuring itself, and the JIT's own)
    val bytes = allocatedBy(20000)
    assertTrue(s"$bytes bytes over 20,000 looks", bytes < 20000)
    assertEquals(2, c.mapsAhead)
  }

  @Test def leavingTheWorldLetsEveryMapGo(): Unit = {
    inTheCitadelAt(403, 10)
    c.lookAhead()
    crossInto("wildwood", 403, 688)
    assertEquals(1, c.mapsAhead)
    c.returnToLobbyBrowser()
    assertEquals(0, c.mapsAhead)
    // ...and nothing is looked for out of the world
    c.lookAhead()
    assertEquals(0, c.mapsAhead)
  }

  @Test def aMapKeptInHandIsMadeReadyAgainOnceTheNextWorldIsDrawn(): Unit = {
    // What the renderer held of the zone left (the pictures of what stands in it) it gives back as it first
    // draws the next: only then is the map kept made ready again, by the app's own, on the loaders' thread
    val readied = new java.util.concurrent.ConcurrentLinkedQueue[(WorldData, String)]()
    c.zoneMapReadier = w => { readied.add((w, Thread.currentThread.getName)); () }
    inTheCitadelAt(403, 10)
    c.lookAhead()
    val wildwood = crossInto("wildwood", 403, 688)
    assertTrue("not before the next world is drawn", readied.isEmpty)
    // (a late first frame of the zone we left, drawn after its cut: it is the one in hand, and the renderer
    // still has everything of it)
    c.nowDrawing(citadel)
    Thread.sleep(80)
    assertTrue("never the world being drawn", readied.isEmpty)
    c.nowDrawing(wildwood)
    // (taking it waits for it to be ready)
    assertSame(citadel, c.preloadedWorld(fileOf("citadel")))
    assertEquals(1, readied.size)
    assertSame(citadel, readied.peek()._1)
    assertEquals("on the loaders' thread, never the renderer's", "ZoneMapAhead", readied.peek()._2)
    // The world being drawn is never made ready under the renderer, nor anything with no map in hand
    readied.clear()
    c.nowDrawing(wildwood)
    assertTrue(readied.isEmpty)
  }
}
