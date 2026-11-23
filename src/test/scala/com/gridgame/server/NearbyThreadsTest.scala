package com.gridgame.server

import com.gridgame.common.GameClock
import com.gridgame.common.model._
import com.gridgame.common.protocol._
import com.gridgame.server.game.{GameInstance, Listeners, MatchHost, Nearby}
import com.gridgame.server.net.{Outbox, RateLimiter, ReplayGuard, Sessions}
import io.netty.buffer.ByteBuf
import io.netty.channel.embedded.EmbeddedChannel
import io.netty.channel.socket.DatagramPacket
import org.junit.Assert._
import org.junit.Test

import java.net.InetSocketAddress
import java.util.UUID
import java.util.concurrent.CountDownLatch
import scala.collection.mutable

/**
 * A world's listeners' halves on threads of their own, as a server plays them: each tick's tape
 * handed to a half for each UDP socket and played on that socket's thread (game/Listeners, Tape;
 * design/mmo.md, *Told only what is near*). NearbyTest holds what everyone is told, with the halves in
 * the tick and on threads (`nearby_test_3_halves`); this holds what only threads make possible.
 *
 * The same world is played twice from one seed — its halves played inside the tick, and on threads
 * of their own held back for stretches while the world ticks on, players arriving, leaving and coming
 * back as someone new, and the server telling a player things itself meanwhile — and every player must
 * be sent the same bytes: by TCP, by datagram, and what the server sent them outside the world's pass.
 * The world decides everything a half sends (Nearby), so where and when a half plays changes nothing
 * a player is sent, if a tick's tape is played whole, in the order written, after the one before it,
 * and is not written again until every half has played it.
 */
class NearbyThreadsTest {
  import NearbyThreadsTest._

  @Test def halvesHeldBackHandOutEveryTickAsWrittenOnceTheyCatchUp(): Unit = {
    for (seed <- 1L to 2L) {
      val inTheTick = Sim(seed) { clock => val run = new Run(seed, clock, onThreads = false); run.play(ticks = 250); run.heard }
      var skimmed = 0L
      val held = Sim(seed) { clock =>
        val run = new Run(seed, clock, onThreads = true)
        // Each seed a placement of the halves (Nearby.HandOut): on the sockets' loops, and beside them
        run.world.near.handOutOn = if (seed % 2 == 1) Nearby.HandOut.Sockets else Nearby.HandOut.Beside
        // This world ticks as fast as it can, far faster than every 30ms: its halves may fall behind it
        // as they will, and none plays a tick behind (the next test is about that)
        run.world.near.maxBehind = Int.MaxValue
        // Every few ticks one half or all of them held back, for a tick to four, the world ticking on
        // meanwhile and as they catch up
        val holds = new scala.util.Random(seed * 31)
        var heldUntil = Map[Int, Int]()
        var latches = Map[Int, CountDownLatch]()
        var freeFrom = Map[Int, Int]().withDefaultValue(0)
        try run.play(ticks = 250, between = tick => {
          for ((i, until) <- heldUntil if tick >= until) {
            latches(i).countDown()
            latches -= i
            heldUntil -= i
            freeFrom += i -> (tick + 12)
          }
          if (tick % 7 == 3) {
            val which = if (holds.nextBoolean()) Seq(holds.nextInt(Halves)) else 0 until Halves
            for (i <- which if !latches.contains(i) && tick >= freeFrom(i)) {
              latches += i -> run.hold(i)
              heldUntil += i -> (tick + 1 + holds.nextInt(4))
            }
          }
        }) finally latches.values.foreach(_.countDown())
        val heard = run.heard
        skimmed = run.world.near.ticksSkimmed
        heard
      }
      assertEquals(s"seed $seed: no half was held so long it played behind", 0L, skimmed)
      assertSent(s"seed $seed", inTheTick, held)
    }
  }

  @Test def aHalfTooFarBehindDropsThoseTicksDatagramsAndNothingElse(): Unit = {
    val seed = 5L
    val checkpoint = 140
    val inTheTick = Sim(seed) { clock => val run = new Run(seed, clock, onThreads = false); run.play(ticks = 220, checkpoint = checkpoint); run.heard }
    var skimmed = 0L
    var dropped = 0L
    val behind = Sim(seed) { clock =>
      val run = new Run(seed, clock, onThreads = true)
      var latch: CountDownLatch = null
      try run.play(ticks = 220, checkpoint = checkpoint, between = tick => {
        // Half 0 held back for more ticks than it may fall behind, then let go. The world ticks far
        // faster than every 30ms, so every half not held is waited for each tick: none falls behind
        // but the one held
        if (tick == 80) latch = run.hold(0)
        if (tick == 80 + Listeners.MaxBehind + 6) latch.countDown()
        val held = tick >= 80 && tick < 80 + Listeners.MaxBehind + 6
        for (i <- 0 until Halves if !(held && i == 0)) run.world.settleHalf(i)
      }) finally if (latch != null) latch.countDown()
      val heard = run.heard
      skimmed = run.world.near.ticksSkimmed
      dropped = run.world.outbox.datagramsDropped
      heard
    }
    assertTrue(s"it played ticks behind ($skimmed)", skimmed > 0)
    assertTrue(s"and counted their datagrams dropped ($dropped)", dropped > 0)
    var lostAny = false
    for ((a, b) <- inTheTick.zip(behind)) {
      val who = s"player ${a.n}"
      // What can't be lost, all of it: TCP, and what the server says to a player itself
      assertEquals(s"$who by TCP", a.byTcp, b.byTcp)
      assertEquals(s"$who told by the server itself", a.direct, b.direct)
      if (Outbox.socketOf(a.id, Halves) != 0) assertEquals(s"$who, of a half never behind, by datagram", a.datagrams, b.datagrams)
      else {
        // Its datagrams: some of those ticks' gone, the rest as they were, in order; and once it had
        // caught up, every one as before (it kept its listeners' cells all the while)
        assertTrue(s"$who: what it was sent by datagram is what it would have been, less some", isSubsequence(b.datagrams, a.datagrams))
        assertEquals(s"$who after it caught up", a.datagrams.drop(a.atCheckpoint), b.datagrams.drop(b.atCheckpoint))
        if (b.datagrams.size < a.datagrams.size) lostAny = true
      }
    }
    assertTrue("half 0's players lost datagrams", lostAny)
  }

  @Test def aWorldClosedWithTicksWaitingOnItsHalvesHandsNoneOfThemOut(): Unit = Sim(9L) { clock =>
    val run = new Run(9L, clock, onThreads = true)
    run.play(ticks = 20)
    run.heard
    val before = run.heard.map(e => (e.byTcp.size, e.datagrams.size))
    val latches = (0 until Halves).map(run.hold)
    try {
      run.play(ticks = 4, from = 20)
      run.world.gi.stop()
    } finally latches.foreach(_.countDown())
    val after = run.heard.map(e => (e.byTcp.size, e.datagrams.size))
    assertEquals("nothing of the ticks waiting as it closed", before, after)
  }

  @Test def aWorldHandingOutNowhereSendsNothingOfItsPassAndWritesItsOneTapeAgainAndAgain(): Unit = Sim(11L) { clock =>
    // The world bench's --hand-out=none (plans/mmo-scale-2-relays.md, *Before building anything*): the
    // world's half does all it does, every tick's tape written, and nobody plays it
    val run = new Run(11L, clock, onThreads = false)
    run.world.near.handOutOn = Nearby.HandOut.Nowhere
    run.play(ticks = 120)
    val heard = run.heard
    assertTrue(s"the tapes were written (${run.world.near.tapeEntries} entries)", run.world.near.tapeEntries > 1000)
    assertEquals("nothing of the pass by TCP", 0, heard.map(_.byTcp.size).sum)
    assertEquals("nor by datagram", 0, heard.map(_.datagrams.size).sum)
    assertTrue("what the server tells a player itself still goes", heard.exists(_.direct.nonEmpty))
    assertEquals("one tape, let go of as written and written again every tick", 1, run.world.near.tapesMade)
  }

  @Test def onlyTheBenchHandsOutNowhere(): Unit = {
    def env(value: String): String => String = name => if (name == "GRIDGAME_HAND_OUT") value else null
    assertEquals("a server told none hands out as it would anyway", Nearby.HandOut.Sockets, Nearby.HandOut.wanted(env("none")))
    assertEquals(Nearby.HandOut.Beside, Nearby.HandOut.wanted(env("beside")))
    assertEquals(Some(Nearby.HandOut.Nowhere), Nearby.HandOut.named("none", Nearby.HandOut.forBench))
  }

  @Test def theTicksThreadHandsNothingOut(): Unit = Sim(3L) { clock =>
    val run = new Run(3L, clock, onThreads = true)
    val world = run.world
    val ann = world.join(300, 300)
    val bob = world.join(306, 300)
    world.tick()
    run.heard
    val latches = (0 until Halves).map(run.hold)
    try {
      world.chat(bob, "here")
      world.tick()
      // The tick is over, and its halves are held: nothing it said has gone anywhere yet
      assertTrue("nothing written by TCP on the tick's thread", world.ears.forall(e => e.tcp.synchronized(e.tcp.outboundMessages().isEmpty)))
    } finally latches.foreach(_.countDown())
    val heard = run.heard
    assertEquals("Ann hears Bob once his half has played", 1,
      heard.find(_.id == ann.getId).get.byTcp.count(_.startsWith(f"${PacketType.CHAT_MESSAGE.id}%02x")))
  }
}

object NearbyThreadsTest {
  val Halves = 3

  /** Is `a` what `b` is with some of it taken out, the rest in the same order? */
  def isSubsequence[T](a: collection.Seq[T], b: collection.Seq[T]): Boolean = {
    var j = 0
    a.forall { x =>
      while (j < b.size && b(j) != x) j += 1
      if (j < b.size) { j += 1; true } else false
    }
  }

  /** Two runs' players were sent the same, each by each transport (the first difference said). */
  def assertSent(what: String, a: Seq[Heard], b: Seq[Heard]): Unit = {
    assertEquals(s"$what: players", a.map(_.id), b.map(_.id))
    for ((x, y) <- a.zip(b)) {
      def same(how: String, p: collection.Seq[String], q: collection.Seq[String]): Unit = if (p != q) {
        val at = p.zip(q).indexWhere { case (u, v) => u != v } match { case -1 => Math.min(p.size, q.size); case i => i }
        fail(s"$what: player ${x.n} $how: ${p.size} against ${q.size}, first different at $at: ${p.lift(at)} / ${q.lift(at)}")
      }
      same("by TCP", x.byTcp, y.byTcp)
      same("told by the server itself", x.direct, y.direct)
      same("by datagram", x.datagrams, y.datagrams)
    }
  }

  /** What one player was sent, each frame and datagram as hex: by TCP from the world's pass, by TCP
    * from the server itself (their own state after a server move: nothing of the pass's), and by
    * datagram. `atCheckpoint`: how many datagrams by then. */
  final class Heard(val n: Int, val id: UUID, val tcp: EmbeddedChannel, val address: InetSocketAddress) {
    val byTcp = mutable.Buffer[String]()
    val direct = mutable.Buffer[String]()
    val datagrams = mutable.Buffer[String]()
    var atCheckpoint = 0
  }

  private def hex(b: Array[Byte]): String = b.map(x => f"${x & 0xFF}%02x").mkString

  /** A world told by range with three listeners' halves, played in the tick (EmbeddedChannels) or on
    * threads of their own (ServerTestKit.ThreadedUdp), with an Outbox of its own: its packets numbered
    * from the same count in every run. */
  final class World(clock: GameClock.Manual, onThreads: Boolean) {
    val outbox = new Outbox(new Sessions(new RateLimiter(), new ReplayGuard()))
    private val threaded = if (onThreads) new ServerTestKit.ThreadedUdp(Halves) else null
    private val embedded = if (onThreads) Nil else Seq.fill(Halves)(new EmbeddedChannel())
    outbox.attachUdpChannels(if (onThreads) threaded.channels else embedded)
    val gi = new GameInstance(7.toShort, "", 5, new MatchHost {
      def outbox: Outbox = World.this.outbox
      def endGame(lobbyId: Short): Unit = ()
    })
    gi.world = WorldData.createEmpty(600, 600)
    gi.tellOnlyWhoIsNear()
    gi.begin()
    gi.skipOpening()
    def near: Nearby = gi.nearby
    near.sayAgainEvery = Nearby.SayAgainMs

    val ears = mutable.Buffer[Heard]()
    private val byAddress = mutable.Map[InetSocketAddress, Heard]()
    private var made = 0
    private var seq = 0

    /** A player at (x, y): `id`'s again if given, as someone new (a new connection). */
    def join(x: Int, y: Int, id: UUID = null): Player = {
      made += 1
      val pid = if (id != null) id else new UUID(0x7EAD0000L, made)
      val p = new Player(pid, s"p$made", new Position(x, y), 0xFF336699)
      p.setCharacterId(Seq(CharacterId.Gladiator, CharacterId.Wizard, CharacterId.Vampire)(made % 3).id)
      p.setHealth(p.getMaxHealth)
      val ch = new ServerTestKit.PeerChannel()
      p.setTcpChannel(ch)
      val address = new InetSocketAddress("127.0.0.1", 50000 + made)
      p.setUdpAddress(address)
      val e = new Heard(made, pid, ch, address)
      ears += e
      byAddress(address) = e
      gi.registry.add(p)
      gi.killTracker.registerPlayer(pid)
      p
    }

    def step(p: Player, x: Int, y: Int): Unit = {
      clock.advance(50)
      seq += 1
      val packet = new PlayerUpdatePacket(seq, p.getId, Packet.getCurrentTimestamp, new Position(x, y), p.getColorRGB,
        p.getHealth, 0, 0, p.getCharacterId, p.getTeamId, p.getServerMoves, 0, 0)
      if (gi.handler.processPacket(packet, null, p.getUdpAddress)) gi.broadcastToInstanceExcluding(gi.relayed(packet), p.getId)
    }

    def chat(p: Player, text: String): Unit = {
      seq += 1
      gi.broadcastToInstance(new ChatMessagePacket(seq, p.getId, Packet.getCurrentTimestamp, 0.toByte, text))
    }

    def tick(): Unit = {
      clock.advance(30)
      gi.tickProjectiles()
    }

    /** Half `i`'s thread kept busy until the latch is let go: what the world hands it meanwhile waits. */
    def hold(i: Int): CountDownLatch = {
      val latch = new CountDownLatch(1)
      near.handOutExecutor(i).execute(new Runnable { def run(): Unit = latch.await() })
      latch
    }

    /** Half `i` has played every tick handed to it so far (none before the world's first tick). */
    def settleHalf(i: Int): Unit = {
      val on = near.handOutExecutor(i)
      if (on != null) {
        val done = new CountDownLatch(1)
        on.execute(new Runnable { def run(): Unit = done.countDown() })
        done.await()
      }
    }

    /** Everything sent so far, read into each player's record: once every half has caught up. */
    def collect(): Unit = {
      if (onThreads) {
        assertTrue("the halves caught up", near == null || near.awaitHandedOut())
        threaded.settle()
      }
      ears.foreach { e =>
        e.tcp.synchronized {
          e.tcp.runPendingTasks()
          Iterator.continually(e.tcp.readOutbound[ByteBuf]()).takeWhile(_ != null).foreach { b =>
            val a = new Array[Byte](b.readableBytes())
            b.getBytes(b.readerIndex(), a)
            b.release()
            // Their own state, after a server move, is the server's to send them, not the pass's
            val own = a(0) == PacketType.PLAYER_UPDATE.id && PacketSerializer.deserialize(a.take(64)).getPlayerId == e.id
            (if (own) e.direct else e.byTcp) += hex(a)
          }
        }
      }
      def arrived(d: DatagramPacket): Unit = {
        val c = d.content()
        val a = new Array[Byte](c.readableBytes())
        c.getBytes(c.readerIndex(), a)
        byAddress.get(d.recipient()).foreach(_.datagrams += hex(a))
        d.release()
      }
      if (onThreads) threaded.drain(arrived)
      else embedded.foreach { ch =>
        ch.runPendingTasks()
        Iterator.continually(ch.readOutbound[DatagramPacket]()).takeWhile(_ != null).foreach(arrived)
      }
    }
  }

  /**
   * One run: a world, and a script played into it from a seed — steps, jumps across the world, the
   * server moving players (and telling them itself), arrivals, leavers, someone back as someone new,
   * items, traps, fences, shots, deaths and respawns, chat — between its ticks.
   */
  final class Run(seed: Long, clock: GameClock.Manual, onThreads: Boolean) {
    val world = new World(clock, onThreads)
    private val rng = new scala.util.Random(seed)
    private val everyone = mutable.Buffer[Player]()
    private var nextItem = 20000
    private def somewhere(): (Int, Int) = (200 + rng.nextInt(200), 200 + rng.nextInt(200))
    private def at(p: Player) = (p.getPosition.getX, p.getPosition.getY)
    private def arrive(): Unit = { val (x, y) = somewhere(); everyone += world.join(x, y) }

    def hold(i: Int): CountDownLatch = world.hold(i)

    /** Everything sent so far, by player. */
    def heard: Seq[Heard] = { world.collect(); world.ears.toSeq }

    /** `ticks` ticks of the script (from tick `from`); `between` before each; what each player had by
      * datagram by `checkpoint` noted. */
    def play(ticks: Int, from: Int = 0, checkpoint: Int = -1, between: Int => Unit = _ => ()): Unit = {
      val gi = world.gi
      if (from == 0) for (_ <- 0 until 14) arrive()
      for (tick <- from until from + ticks) {
        between(tick)
        if (tick == checkpoint) { world.collect(); world.ears.foreach(e => e.atCheckpoint = e.datagrams.size) }
        for (_ <- 0 until 1 + rng.nextInt(7)) {
          val alive = everyone.filter(p => !p.isDead)
          rng.nextInt(100) match {
            case r if r < 55 && alive.nonEmpty =>
              val p = alive(rng.nextInt(alive.size))
              val (x, y) = at(p)
              val dx = if (rng.nextInt(4) == 0) rng.nextInt(3) - 1 else Integer.signum(p.getId.hashCode % 3)
              val dy = if (rng.nextInt(4) == 0) rng.nextInt(3) - 1 else Integer.signum((p.getId.hashCode >> 4) % 3)
              val (tx, ty) = (Math.max(1, Math.min(598, x + dx)), Math.max(1, Math.min(598, y + dy)))
              if (gi.world.isWalkable(tx, ty)) world.step(p, tx, ty)
            case r if r < 61 && alive.nonEmpty =>
              // Put somewhere else by the server, which tells them itself, by TCP, at once
              val p = alive(rng.nextInt(alive.size))
              val (x, y) = somewhere()
              gi.moveByServer(p, new Position(x, y))
              gi.broadcastToInstance(gi.stateUpdate(p))
            case r if r < 64 => if (everyone.size < 22) arrive()
            case r if r < 66 =>
              if (everyone.size > 6) gi.handler.removePlayer(everyone.remove(rng.nextInt(everyone.size)).getId)
            case r if r < 67 =>
              // Out and back in between two ticks, with the same id: someone new
              if (everyone.size > 6) {
                val p = everyone.remove(rng.nextInt(everyone.size))
                gi.handler.removePlayer(p.getId)
                val (x, y) = somewhere()
                everyone += world.join(x, y, p.getId)
              }
            case r if r < 73 =>
              val (x, y) = somewhere()
              nextItem += 1
              val item = new Item(nextItem, x, y, ItemType.Heart)
              gi.broadcastToInstance(new ItemPacket(world.outbox.nextSeq(), new UUID(0L, 0L), x, y, item.itemType.id, item.id, ItemAction.SPAWN))
              gi.itemManager.place(item)
            case r if r < 78 && alive.nonEmpty =>
              val p = alive(rng.nextInt(alive.size))
              val (x, y) = at(p)
              val (tx, ty) = (x + rng.nextInt(5) - 2, y + rng.nextInt(5) - 2)
              if (gi.trapManager.trapAt(tx, ty) == null) {
                val placed = gi.trapManager.place(p.getId, 0, tx, ty, TrapType.BEAR_TRAP, GameClock.now() - 5000)
                if (placed != null) {
                  placed.removed.foreach(gi.broadcastTrap(_, TrapAction.REMOVE))
                  gi.broadcastTrap(placed.trap, TrapAction.SPAWN)
                }
              }
            case r if r < 81 && alive.nonEmpty =>
              val p = alive(rng.nextInt(alive.size))
              val (x, y) = at(p)
              val (tx, ty) = (x + rng.nextInt(7) - 3, y + rng.nextInt(7) - 3)
              if (gi.world.isWalkable(tx, ty) && !everyone.exists(o => at(o) == ((tx, ty))) && gi.world.setTile(tx, ty, Tile.Fence))
                gi.broadcastTileUpdate(p.getId, tx, ty, Tile.Fence.id)
            case r if r < 89 && alive.nonEmpty =>
              val p = alive(rng.nextInt(alive.size))
              val a = rng.nextDouble() * Math.PI * 2
              val shot = gi.projectileManager.spawnProjectile(p.getId, p.getPosition.getX, p.getPosition.getY,
                Math.cos(a).toFloat, Math.sin(a).toFloat, p.getColorRGB, 0, ProjectileType.NORMAL)
              if (shot != null) gi.broadcastProjectileSpawn(shot)
            case r if r < 92 && alive.size > 1 =>
              // A burn to the death, from someone near or far: the KILL by TCP to the two, with the
              // datagram to whoever saw
              val victim = alive(rng.nextInt(alive.size))
              val killer = alive(rng.nextInt(alive.size))
              if (killer ne victim) {
                victim.applyBurn(victim.getHealth * 2, 100, 100, killer.getId)
                victim.setLastBurnTick(0)
                gi.tickPlayers()
              }
            case r if r < 96 =>
              val dead = everyone.filter(_.isDead)
              if (dead.nonEmpty) gi.respawn(dead(rng.nextInt(dead.size)).getId)
            case r if r < 98 && alive.nonEmpty => world.chat(alive(rng.nextInt(alive.size)), "hello")
            case _ => clock.advance(rng.nextInt(400))
          }
        }
        world.tick()
      }
    }
  }
}
