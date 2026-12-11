package com.gridgame.server.game

import com.gridgame.common.Constants
import com.gridgame.server.game.ItemManager
import com.gridgame.common.model._
import com.gridgame.common.protocol._
import com.gridgame.server.{ServerTestKit, Sim, SimMatch}
import com.gridgame.server.net.Outbox
import org.junit.Assert._
import org.junit.Test

import java.util.UUID
import java.util.concurrent.{LinkedBlockingQueue, TimeUnit}

/**
 * What a match does on its clocks, and that a started match runs them. The match keeps one list of
 * what it does when (GameInstance.clocked), which `start` gives threads of their own and the tests'
 * clockwork plays on a clock of the test's own: so the first half here holds that list to the
 * rules, to the millisecond, and the second starts a real match and watches the system's clock do
 * the same for a few seconds — its first items, its ticks, a death and the life after it, and its
 * end. (In package `server.game` for the match's host and what it keeps to itself.)
 */
class MatchClocksTest {
  private def events(packets: Seq[Packet], eventType: Byte): Seq[GameEventPacket] =
    packets.collect { case g: GameEventPacket if g.getEventType == eventType => g }

  private def itemSpawns(packets: Seq[Packet]): Seq[ItemPacket] =
    packets.collect { case i: ItemPacket if i.getAction == ItemAction.SPAWN => i }

  // --- On a clock of the test's own ---

  @Test def aMatchTicksSpawnsItsItemsTellsTheTimeAndEndsWhenItsListSays(): Unit = ServerTestKit.quietly(Sim() { clock =>
    val m = new SimMatch(clock, WorldData.createEmpty(100, 100), minutes = 3, items = true, respawns = false)
    // Dead, so nothing is picked up from under the count
    val watcher = m.join(CharacterId.Gladiator, 50, 50)
    watcher.setHealth(0)
    val length = 3 * 60000L
    m.clearSent()

    m.advance(0)
    assertEquals("a batch as the match starts: five for a map of 100x100", 5, itemSpawns(m.sent(watcher)).size)
    assertEquals(5, m.instance.itemManager.size)

    m.advance(Constants.ITEM_SPAWN_INTERVAL_MS - 1)
    var heard = m.sent(watcher)
    assertEquals("and no more for a minute", 0, itemSpawns(heard).size)
    assertEquals("the projectile tick, every 30ms", (Constants.ITEM_SPAWN_INTERVAL_MS - 1) / 30, m.clockwork.ran("projectiles"))
    assertEquals("the player tick, every 200ms", (Constants.ITEM_SPAWN_INTERVAL_MS - 1) / 200, m.clockwork.ran("players"))
    assertEquals("the time left, said every ten seconds", Seq(170, 160, 150, 140, 130), events(heard, GameEvent.TIME_SYNC).map(_.getRemainingSeconds))

    m.advance(1)
    heard = m.sent(watcher)
    assertEquals("the next batch, on the minute", 5, itemSpawns(heard).size)
    assertEquals(Seq(120), events(heard, GameEvent.TIME_SYNC).map(_.getRemainingSeconds))

    m.advance(length - Constants.ITEM_SPAWN_INTERVAL_MS - 1)
    heard = m.sent(watcher)
    assertFalse("a millisecond from its end, it is still played", m.clockwork.isOver)
    assertEquals("the third minute's batch", 5, itemSpawns(heard).size)
    assertEquals((110 to 10 by -10).toSeq, events(heard, GameEvent.TIME_SYNC).map(_.getRemainingSeconds))
    assertEquals(1, m.instance.getRemainingSeconds)
    assertFalse(m.instance.isTimeUp)

    m.advance(1)
    heard = m.sent(watcher)
    assertTrue("over on the millisecond its time is up", m.clockwork.isOver)
    assertTrue(m.instance.isTimeUp)
    assertEquals(0, m.instance.getRemainingSeconds)
    assertEquals("everyone is told once that it is over", 1, events(heard, GameEvent.GAME_OVER).size)
    assertEquals("and nothing else of it is played on that millisecond: no tick, no items, no time", (0, 0),
      (itemSpawns(heard).size, events(heard, GameEvent.TIME_SYNC).size))
    assertEquals("every tick it had, and none on its last millisecond",
      Map("projectiles" -> (length / 30 - 1).toInt, "players" -> (length / 200 - 1).toInt, "items" -> 3, "time" -> 17),
      m.clockwork.ran.view.filterKeys(Set("projectiles", "players", "items", "time")).toMap)
  })

  @Test def aBatchOfItemsIsSizedToTheMapAndTheGroundHoldsFortyAtMost(): Unit = ServerTestKit.quietly(Sim() { clock =>
    // One to every 2000 cells, three at least and twenty at most
    for (((w, h), batch) <- Seq((20, 20) -> 3, (60, 60) -> 3, (100, 80) -> 4, (100, 100) -> 5, (200, 200) -> 20, (400, 300) -> 20)) {
      val m = new SimMatch(clock, WorldData.createEmpty(w, h), minutes = 5, items = true, respawns = false)
      assertEquals(s"a batch on a map of ${w}x$h", batch, m.instance.itemsPerBatch)
      m.advance(0)
      assertEquals(s"on the ground as a match on ${w}x$h starts", batch, m.instance.itemManager.size)
      m.advance(4 * 60000L)
      assertEquals(s"after four minutes on ${w}x$h, nobody there to pick them up", Math.min(40, 5 * batch), m.instance.itemManager.size)
    }
  })

  @Test def aZonesItemsAreAsThickOnItsGroundHoweverWideItIs(): Unit = ServerTestKit.quietly(Sim() { clock =>
    // A zone of the MMO's world (a world that doesn't end) has twenty a batch and forty at the most, as every
    // zone 720 cells across has always had, or one a batch to every ItemManager.ZoneGroundAnItem cells of its
    // ground that can be walked on, and two batches at the most, where that is more: sixteen times the ground,
    // sixteen times the items
    def zone(w: Int, h: Int, walls: Int = 0, play: Playable = null, persistent: Boolean = true): SimMatch = {
      val tiles = Array.fill[Tile](h, w)(Tile.Grass)
      // (`walls` columns of wall down its west side: ground nobody walks, and no ground for an item)
      for (y <- 0 until h; x <- 0 until walls) tiles(y)(x) = Tile.Wall
      new SimMatch(clock, new WorldData("zone", w, h, tiles, Seq(new Position(w - 5, h / 2)), play = play),
        minutes = 5, items = true, respawns = false, persistent = persistent)
    }
    val per = ItemManager.ZoneGroundAnItem
    // (Each made as its turn comes: they are played on one clock)
    for ((what, make, batch, most) <- Seq[(String, () => SimMatch, Int, Int)](
        ("a zone as wide as today's", () => zone(720, 720), 31, 62),
        ("one with as much ground as today's widest has (the Dunes's 324,000 cells)", () => zone(720, 720, walls = 270), 20, 40),
        ("a small one", () => zone(200, 200), 20, 40),
        ("one four times as wide", () => zone(1600, 1600, walls = 320), 125, 250),
        ("its apron no ground of its own", () => zone(1680, 1680, play = Playable(40, 40, 1600, 1600)), 156, 312),
        ("a lobby's map as big, which is no zone", () => zone(1600, 1600, persistent = false), 20, 40))) {
      val m = make()
      assertEquals(s"$what: a batch", batch, m.instance.itemsPerBatch)
      assertEquals(s"$what: at the most", most, m.instance.mostItemsOnTheGround)
      m.advance(0)
      assertEquals(s"$what: on the ground as it begins", batch, m.instance.itemManager.size)
      m.advance(4 * 60000L)
      assertEquals(s"$what: four minutes on, nobody there to pick them up", most, m.instance.itemManager.size)
    }
    assertEquals(125, 1600 * (1600 - 320) / per)
  })

  @Test def theTimePlayedAndTheTimeLeftAreCountedInWholeSeconds(): Unit = Sim() { clock =>
    // Left: the second that is running out, so it reads 0 only once the time is up. Played: the
    // seconds that have gone by whole, which is what a match's results are kept with
    val m = new SimMatch(clock, minutes = 2)
    assertEquals((120, 0), (m.instance.getRemainingSeconds, m.instance.getElapsedSeconds))
    m.advance(1)
    assertEquals((120, 0), (m.instance.getRemainingSeconds, m.instance.getElapsedSeconds))
    m.advance(999)
    assertEquals((119, 1), (m.instance.getRemainingSeconds, m.instance.getElapsedSeconds))
    m.advance(89500)
    assertEquals((30, 90), (m.instance.getRemainingSeconds, m.instance.getElapsedSeconds))
    assertEquals(30, m.instance.timeSyncPacket().getRemainingSeconds)
  }

  // --- On the system's ---

  /** Where a match of the test's own sends its packets and says it is over. */
  private final class Host extends MatchHost {
    def outbox: Outbox = ServerTestKit.server.outbox
    val ended = new LinkedBlockingQueue[(Short, Long)]()
    def endGame(lobbyId: Short): Unit = ended.add((lobbyId, System.nanoTime()))
  }

  private def waitUntil(what: String, withinMs: Long)(done: => Boolean): Long = {
    val from = System.nanoTime()
    while (!done) {
      if ((System.nanoTime() - from) / 1000000L > withinMs) fail(s"$what: not within ${withinMs}ms")
      Thread.sleep(5)
    }
    System.nanoTime()
  }

  @Test def aStartedMatchRunsItsClocksBringsBackItsDeadAndEndsItselfOnTime(): Unit = {
    val host = new Host
    val instance = new GameInstance(4242.toShort, "", 1, host)
    instance.world = WorldData.createEmpty(100, 100)
    instance.isPractice = true // no opening, and a second's wait for a new life
    instance.durationMs = 2600L
    def player(x: Int, y: Int): Player = {
      val p = new Player(UUID.randomUUID(), "p", new Position(x, y), 0xFF336699)
      p.setCharacterId(CharacterId.Gladiator.id)
      p.setHealth(p.getMaxHealth)
      instance.registry.add(p)
      p
    }
    val victim = player(20, 20)
    val poisoner = player(70, 70)
    // The threads a match's clocks run on (each named for the match and what it runs:
    // match-4242-tickProjectiles), over whatever the server the test kit shares already had running
    host.outbox
    def clockThreads: Set[Thread] = {
      import scala.jdk.CollectionConverters._
      Thread.getAllStackTraces.keySet.asScala.filter(t => t.isAlive && t.getName.startsWith("match-4242-")).toSet
    }
    val threadsBefore = clockThreads
    val errors = ServerTestKit.captureStderr(ServerTestKit.quietly {
      val startedAt = System.nanoTime()
      instance.start()
      assertTrue("a thread for each of its clocks, its respawns and its end", (clockThreads -- threadsBefore).size >= instance.clocked.size)
      try {
        assertEquals("its first items are on the ground as start returns", instance.itemsPerBatch, instance.itemManager.size)
        // The player tick: a poison that kills in well under a second
        victim.setHealth(5)
        victim.applyPoison(60, 600, 200, poisoner.getId)
        val diedAt = waitUntil("the poison's bites, on the player tick", 1500)(victim.isDead)
        // (Scored by the tick that killed them, a moment after the blow: another thread's)
        waitUntil("the kill scored", 1000)(instance.killTracker.getKills(poisoner.getId) == 1)
        Thread.sleep(500)
        assertTrue("still down half a second on", victim.isDead)
        val backAt = waitUntil("the new life, on the respawn clock", 2500)(!victim.isDead)
        assertTrue(s"a second after the death, or thereabouts: ${(backAt - diedAt) / 1000000L}ms", (backAt - diedAt) / 1000000L >= 900)
        assertEquals(victim.getMaxHealth, victim.getHealth)
        // Its end, by itself, when its time is up
        val over = host.ended.poll(4, TimeUnit.SECONDS)
        assertNotNull("the match said it was over", over)
        assertEquals(4242.toShort, over._1)
        val lastedMs = (over._2 - startedAt) / 1000000L
        assertTrue(s"when its 2600ms were up, and no sooner: ${lastedMs}ms", lastedMs >= 2600 && lastedMs < 4200)
        val ticks = instance.getProjectileTick
        assertTrue(s"a projectile tick every 30ms the while: $ticks of them", ticks >= 2600 / 30 / 2 && ticks <= lastedMs / 30 + 2)
      } finally instance.stop()
      val ticksAtTheStop = instance.getProjectileTick
      Thread.sleep(150)
      assertEquals("and stopped, it ticks no more", ticksAtTheStop, instance.getProjectileTick)
      assertFalse(instance.isRunning)
      waitUntil("every thread it ran on, gone with it", 3000)((clockThreads -- threadsBefore).isEmpty)
    })
    assertEquals("nothing went wrong on any of its threads", "", errors)
  }

  /**
   * A tick is timed (TickStats) from when it was booked, not from before the match's clocks were
   * made: a JVM's first match takes milliseconds to make them (executors, classes, lambdas), and
   * timed from before that every tick it ran was counted that much late, in a match server's status
   * line and in the world bench's verdict on a world, its only match (design/mmo.md, *How many it
   * holds*).
   */
  @Test def aTickIsTimedFromWhenItWasBookedNotFromBeforeItsClocksWereMade(): Unit = {
    val instance = new GameInstance(4243.toShort, "", 1, new Host) {
      // Slower to make than a JVM's first match's clocks, so that time can't hide in a timer's slack
      override private[server] def clocked: Seq[Clocked] = { Thread.sleep(80); super.clocked }
    }
    instance.world = WorldData.createEmpty(100, 100)
    instance.isPractice = true
    ServerTestKit.quietly {
      TickStats.take()
      instance.start()
      try Thread.sleep(450) finally instance.stop()
    }
    val window = TickStats.take()
    assertTrue(s"its ticks ran: ${window.ticks}", window.ticks >= 5)
    assertTrue(s"on time, not the 80ms its clocks took to make: ${window.describe}", window.percentileMs(50) <= 30)
  }
}
