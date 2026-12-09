package com.gridgame.server.game

import com.gridgame.common.model.Player
import com.gridgame.common.model.Sight
import com.gridgame.server.net.Outbox

import java.util.UUID
import java.util.concurrent.Executor
import java.util.concurrent.atomic.AtomicInteger
import java.util.concurrent.atomic.AtomicLongArray

/**
 * The listener half of a world told by range: a share of its players as listeners (the cell the
 * world has each in, their datagram of the tick, their row in a table of cells), handed each tick's
 * [[Tape]] to give out to them — plans/mmo-scale-2-relays.md, *The cut*; design/mmo.md, *Told only
 * what is near*. The world ([[Nearby]]) decides what was said and where; a half works out which of
 * its own players hear each thing, keeps it for their datagram or writes it by TCP, and sends.
 *
 * A world has one half for each of the server's UDP sockets, with the players whose datagrams that
 * socket sends (`Outbox.socketOf`), and plays each tick's tape on that socket's own thread, as a task
 * of its event loop: a player's handing out, signing and writing all happen on the one thread, and the
 * world's tick does none of it (or, `Nearby.HandOut`, on a thread beside the socket's, or in the tick).
 * Either runs its tasks in the order they came, so a half plays the tapes in the order written, never
 * one before the one before it. A half
 * keeps nothing of the world's and reads nothing of it: the tape, and the bytes it carries, which never
 * change once made. What it keeps of its listeners is its own, touched only on the thread it plays on.
 *
 * Fallen behind for good (more than [[MaxBehind]] ticks waiting on it: its thread can't keep up), a
 * half plays a tick's tape keeping only what can't be lost — its listeners' cells, and everything by
 * TCP — and drops that tick's datagrams, counted, as a socket's backlog drops them: a lossy network,
 * which what goes by datagram is mended from. Played whole, the ticks waited on it with no end, the
 * process's memory going to tapes until there was none.
 */
private[server] final class Listeners(val index: Int, halves: Int, outbox: Outbox, cells: Nearby.Cells,
                                      tcpByType: AtomicLongArray, runOn: Int => Executor, maxBehind: Int = Listeners.MaxBehind) {
  import Listeners._

  private val ears = new java.util.HashMap[UUID, Ear]()
  private val listening = new Array[Row](cells.count)
  /** Which cells of the table have any of its listeners in them, a bit a cell, `words` longs a row of
    * the table (a row: every cell along, at one down). Each thing said is handed to the marked cells
    * round it, and the empty ones among the 169 aren't looked in: in a fight spread evenly each half
    * has a quarter of the listeners, and most cells round anything have none of its own (half of each
    * UDP thread's work in `brawl` at 9,000, looking: plans/mmo-scale-2-relays.md, *After phase 1*). */
  private val words = (cells.across + 63) >>> 6
  private val occupied = new Array[Long]((cells.downMax + 1) * words)
  /** Its listeners whose cell changed this tick, and who has been written to. */
  private val turned = new java.util.ArrayList[Ear]()
  private val written = new java.util.ArrayList[Ear]()
  private var round = 0
  // The listener last named: what comes into a turned listener's sight follows its turning
  private var lastId: UUID = _
  private var lastEar: Ear = _

  /** Tapes handed to it and not yet played. */
  private val waiting = new AtomicInteger()
  /** The world is closed: what is still waiting is let go of, not played. */
  @volatile private var closed = false

  /** Packets it gave its listeners, by either transport; of those, by TCP. */
  @volatile var told = 0L
  @volatile var toldByTcp = 0L
  /** Ticks it played behind, their datagrams dropped. */
  @volatile var skimmed = 0L

  /** A tick's tape, to be played where this half plays (inline, here, if that is this thread). */
  def hand(tape: Tape): Unit = {
    waiting.incrementAndGet()
    val where = runOn(index)
    if (where == null) run(tape)
    else try where.execute(new Runnable { def run(): Unit = Listeners.this.run(tape) })
    catch {
      // Its thread has stopped (the server is stopping): nothing more is sent by it
      case _: java.util.concurrent.RejectedExecutionException =>
        waiting.decrementAndGet()
        tape.done()
    }
  }

  /** Is a tape waiting on it, or being played? */
  def busy: Boolean = waiting.get() > 0

  /** The world is closed: nothing more is handed out, and what waits is let go of. */
  def close(): Unit = closed = true

  private def run(tape: Tape): Unit =
    try if (!closed) play(tape)
    catch {
      // A tick it couldn't hand out (a bug) costs its listeners that tick, not every tick after
      case e: Throwable =>
        System.err.println(s"Nearby: listener half ${index + 1} couldn't hand out tick ${tape.round}: $e")
        forgetTheTick()
    } finally {
      turned.clear()
      waiting.decrementAndGet()
      tape.done()
    }

  /** What a tick it couldn't finish kept for its listeners, let go of: the next starts clean. */
  private def forgetTheTick(): Unit = {
    var i = 0
    while (i < written.size()) {
      val ear = written.get(i)
      java.util.Arrays.fill(ear.kept.asInstanceOf[Array[AnyRef]], 0, ear.keptCount, null)
      ear.keptCount = 0
      ear.keptBytes = 0
      ear.wroteTcp = false
      i += 1
    }
    written.clear()
  }

  /** Every entry of the tick, in the order written, then each of its listeners written to sent theirs. */
  private def play(t: Tape): Unit = {
    round = t.round
    // Ticks waiting behind this one, past the mark: this one's datagrams are dropped
    val skim = waiting.get() - 1 > maxBehind
    val kinds = t.kinds
    val n = t.size
    var i = 0
    while (i < n) {
      kinds(i) match {
        case Tape.ToCell => if (!skim || t.tcp(i)) toCell(t, i)
        case Tape.ToPlayer => if (t.half(i) == index) toPlayer(t, i, skim)
        case Tape.Turned => if (t.half(i) == index) turn(t, i)
        case Tape.Left => if (t.half(i) == index) leave(t.id(i))
        case Tape.Introduce => if (!skim) introduce(t, i)
        case Tape.Gone => if (!skim) gone(t, i)
        case _ =>
      }
      i += 1
    }
    send()
    if (skim) {
      skimmed += 1
      // A datagram, at least, to each of them this tick
      outbox.countDropped(ears.size)
    }
  }

  // ── The entries ──────────────────────────────────────────────────────────

  /** To whoever is in sight of the cell (written out, not through forEachSeeing: this is every packet
    * of the world). Which of them comes first is nobody's business: each is sent it once. */
  private def toCell(t: Tape, i: Int): Unit = {
    val cell = t.cell(i)
    val data = t.data(i)
    val tcp = t.tcp(i)
    val except = t.id(i)
    val notTo = t.notTo(i)
    val notTo2 = t.notTo2(i)
    val anyone = notTo == null && notTo2 == null
    val a0 = Sight.alongOf(cell)
    val d0 = Sight.downOf(cell)
    // The cells in sight of it on the world: its columns (a cell along, from the table's first) and rows
    val c0 = Math.max(0, a0 - Sight.Reach - cells.alongMin)
    val c1 = Math.min(cells.across - 1, a0 + Sight.Reach - cells.alongMin)
    var d = Math.max(0, d0 - Sight.Reach)
    val dLast = Math.min(cells.downMax, d0 + Sight.Reach)
    // Down the rows, then along each, the marked cells alone: a row of the table is cells along, side by side
    while (d <= dLast && c0 <= c1) {
      var w = c0 >>> 6
      while (w <= (c1 >>> 6)) {
        var bits = marked(d, w, c0, c1)
        while (bits != 0L) {
          val row = listening(d * cells.across + (w << 6) + java.lang.Long.numberOfTrailingZeros(bits))
          bits &= bits - 1
          val in = row.ears
          var k = row.size - 1
          while (k >= 0) {
            val ear = in(k)
            if (except == null || !except.equals(ear.id)) {
              if (tcp) writeTcp(ear, data)
              // (Whoever it concerns has it by TCP)
              else if (anyone || !(ear.id.equals(notTo) || ear.id.equals(notTo2))) keep(ear, data)
            }
            k -= 1
          }
        }
        w += 1
      }
      d += 1
    }
  }

  private def toPlayer(t: Tape, i: Int, skim: Boolean): Unit = {
    val ear = earOf(t.id(i))
    if (ear != null) {
      if (t.tcp(i)) writeTcp(ear, t.data(i))
      else if (!skim) keep(ear, t.data(i))
    }
  }

  /** A listener in another cell (their SIGHT, by TCP, is the first thing sent them after). An arrival,
    * or one back as a new arrival, is new here. */
  private def turn(t: Tape, i: Int): Unit = {
    val id = t.id(i)
    val player = t.player(i)
    var ear = ears.get(id)
    if (ear == null || (ear.player ne player)) {
      if (ear != null) unseat(ear)
      ear = new Ear(id, player)
      ears.put(id, ear)
    }
    if (ear.at >= 0) leaveRow(ear)
    ear.from = t.other(i)
    ear.cell = t.cell(i)
    joinRow(ear)
    ear.turnedIn = round
    turned.add(ear)
    lastId = id
    lastEar = ear
  }

  private def leave(id: UUID): Unit = {
    val ear = ears.remove(id)
    if (ear != null) unseat(ear)
  }

  private def unseat(ear: Ear): Unit = {
    if (ear.at >= 0) leaveRow(ear)
    ear.cell = Sight.Nowhere
    if (lastEar eq ear) { lastId = null; lastEar = null }
  }

  /** Who and how `subject` is (and the pets that follow them), to whoever it is new to: in sight of where they
    * stepped and not of where they were, or turned this tick from a cell that didn't see where they were. */
  private def introduce(t: Tape, i: Int): Unit = {
    val subject = t.id(i)
    val here = t.cell(i)
    val was = t.other(i)
    val who = t.data(i)
    val how = t.data2(i)
    val pets = t.data3(i)
    forEachSeeing(here, butNot = was) { ear =>
      if (!ear.id.equals(subject)) { keep(ear, who); keep(ear, how); if (pets != null) keep(ear, pets) }
    }
    if (was != Sight.Nowhere) {
      var k = 0
      while (k < turned.size()) {
        val ear = turned.get(k)
        if (!ear.id.equals(subject) && Sight.sees(ear.cell, here) && Sight.sees(ear.cell, was) && !Sight.sees(ear.from, was)) {
          keep(ear, who)
          keep(ear, how)
          if (pets != null) keep(ear, pets)
        }
        k += 1
      }
    }
  }

  /** That `subject` is out of sight, to whoever's cell reaches where they were and not where they are,
    * but one who moved this tick from a cell that didn't see it (their client never had them). */
  private def gone(t: Tape, i: Int): Unit = {
    val subject = t.id(i)
    val was = t.cell(i)
    val here = t.other(i)
    val data = t.data(i)
    forEachSeeing(was, butNot = here) { ear =>
      if (!ear.id.equals(subject) && (ear.turnedIn != round || Sight.sees(ear.from, was))) keep(ear, data)
    }
  }

  /** Each of its listeners in a cell that reaches `cell` and not `butNot` (the marked cells alone, as
    * in toCell). */
  private def forEachSeeing(cell: Int, butNot: Int)(fn: Ear => Unit): Unit = {
    val a0 = Sight.alongOf(cell)
    val d0 = Sight.downOf(cell)
    val c0 = Math.max(0, a0 - Sight.Reach - cells.alongMin)
    val c1 = Math.min(cells.across - 1, a0 + Sight.Reach - cells.alongMin)
    var d = Math.max(0, d0 - Sight.Reach)
    val dLast = Math.min(cells.downMax, d0 + Sight.Reach)
    while (d <= dLast && c0 <= c1) {
      var w = c0 >>> 6
      while (w <= (c1 >>> 6)) {
        var bits = marked(d, w, c0, c1)
        while (bits != 0L) {
          val c = (w << 6) + java.lang.Long.numberOfTrailingZeros(bits)
          bits &= bits - 1
          if (!Sight.sees(butNot, Sight.cell(c + cells.alongMin, d))) {
            val row = listening(d * cells.across + c)
            var k = 0
            while (k < row.size) { fn(row.ears(k)); k += 1 }
          }
        }
        w += 1
      }
      d += 1
    }
  }

  /** Row `d`'s marked cells in its word `w`, of the columns `c0` to `c1`: a bit a cell. */
  private def marked(d: Int, w: Int, c0: Int, c1: Int): Long = {
    var bits = occupied(d * words + w)
    if (w == (c0 >>> 6)) bits &= -1L << (c0 & 63)
    if (w == (c1 >>> 6)) bits &= -1L >>> (63 - (c1 & 63))
    bits
  }

  // ── Sending ──────────────────────────────────────────────────────────────

  private def earOf(id: UUID): Ear =
    if (id eq lastId) lastEar
    else {
      val ear = ears.get(id)
      lastId = id
      lastEar = ear
      ear
    }

  private def touched(ear: Ear): Unit =
    if (ear.writtenIn != round) {
      ear.writtenIn = round
      written.add(ear)
    }

  /** A packet for the listener's datagram of this tick. */
  private def keep(ear: Ear, data: Array[Byte]): Unit = {
    touched(ear)
    if (ear.keptCount == ear.kept.length) ear.kept = java.util.Arrays.copyOf(ear.kept, ear.keptCount * 2)
    ear.kept(ear.keptCount) = data
    ear.keptCount += 1
    ear.keptBytes += data.length
  }

  /** A packet to the listener by TCP, written now and flushed as the tick's tape ends. */
  private def writeTcp(ear: Ear, data: Array[Byte]): Unit = {
    touched(ear)
    ear.wroteTcp = true
    told += 1
    toldByTcp += 1
    tcpByType.incrementAndGet(data(0) & 0x1F)
    try outbox.sendRawBuffered(data, true, ear.player)
    catch { case _: Exception => } // a connection going as it is written to costs only itself
  }

  /** The tick's end: every listener written to has their TCP flushed and their datagram sent. */
  private def send(): Unit = {
    var sentAny = false
    var i = 0
    while (i < written.size()) {
      val ear = written.get(i)
      try {
        if (ear.wroteTcp) {
          ear.wroteTcp = false
          outbox.flush(ear.player)
        }
        val n = ear.keptCount
        if (n > 0) {
          told += n
          try outbox.sendBatch(ear.player, ear.kept, n, ear.keptBytes)
          finally {
            java.util.Arrays.fill(ear.kept.asInstanceOf[Array[AnyRef]], 0, n, null)
            ear.keptCount = 0
            ear.keptBytes = 0
          }
          sentAny = true
        }
      } catch { case _: Exception => }
      i += 1
    }
    written.clear()
    // Its own socket's, when each half has one: they are all its listeners'
    if (sentAny) { if (halves == outbox.udpSockets) outbox.flushUdp(index) else outbox.flushUdp() }
  }

  /** Into the row of its cell; the cell marked once anyone is in it. */
  private def joinRow(ear: Ear): Unit = {
    val i = cells.indexOf(Sight.alongOf(ear.cell), Sight.downOf(ear.cell))
    var row = listening(i)
    if (row == null) {
      row = new Row
      listening(i) = row
    }
    row.add(ear)
    if (row.size == 1) mark(i, on = true)
  }

  /** Out of the row of its cell; the cell no longer marked once nobody is in it. */
  private def leaveRow(ear: Ear): Unit = {
    val i = cells.indexOf(Sight.alongOf(ear.cell), Sight.downOf(ear.cell))
    val row = listening(i)
    if (row != null) {
      row.remove(ear)
      if (row.size == 0) mark(i, on = false)
    }
  }

  private def mark(i: Int, on: Boolean): Unit = {
    val d = i / cells.across
    val c = i - d * cells.across
    val w = d * words + (c >>> 6)
    if (on) occupied(w) |= 1L << (c & 63) else occupied(w) &= ~(1L << (c & 63))
  }

  // ── For the tests ────────────────────────────────────────────────────────

  /** How many listeners it has (on its own thread: a test's, or once it is quiet). */
  private[server] def count: Int = ears.size
}

private[server] object Listeners {
  /**
   * How many ticks may wait on a half before it plays one behind (its datagrams dropped): a quarter of
   * a second. A tick's burst (a wave of respawns, a crowd) is one long tape, not ticks queued behind
   * it; a half this far behind has a thread that is not keeping up.
   */
  val MaxBehind = 8

  /** One listener, as a half keeps them. */
  private final class Ear(val id: UUID, val player: Player) {
    /** The cell the world has them in, and the one before; the tick they last turned, and were last
      * written to. */
    var cell: Int = Sight.Nowhere
    var from: Int = Sight.Nowhere
    var turnedIn = 0
    var writtenIn = 0
    /** Where they are in their cell's row. */
    var at = -1
    /** Their datagram of this tick, and what its packets come to. */
    var kept = new Array[Array[Byte]](16)
    var keptCount = 0
    var keptBytes = 0
    var wroteTcp = false
  }

  /** The listeners of one cell. Each knows where in its row it is, so it leaves in one step. */
  private final class Row {
    var ears = new Array[Ear](4)
    var size = 0

    def add(ear: Ear): Unit = {
      if (size == ears.length) ears = java.util.Arrays.copyOf(ears, size * 2)
      ears(size) = ear
      ear.at = size
      size += 1
    }

    def remove(ear: Ear): Unit = {
      val at = ear.at
      if (at < 0 || at >= size || (ears(at) ne ear)) return
      size -= 1
      val last = ears(size)
      ears(at) = last
      ears(size) = null
      last.at = at
      ear.at = -1
    }
  }
}
