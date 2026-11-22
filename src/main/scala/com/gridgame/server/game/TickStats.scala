package com.gridgame.server.game

import java.util.concurrent.atomic.{AtomicLong, AtomicLongArray}

/**
 * How late ticks ran against the moment each was due, and how long each took, since whoever reports
 * them last took the window: a bucket a millisecond of lateness, the latest, and their running time
 * all together. Recording is two atomic adds and a compare: it runs on every tick of every match.
 * `TickStats` is the whole process's; each match keeps one of its own as well (`GameInstance.ticks`),
 * which is what a zone server's status line says of each of its zones (cluster/MatchServer).
 */
final class TickWindow {
  import TickStats.BoundsMs

  private val counts = new AtomicLongArray(BoundsMs.length + 1)
  private val worstNs = new AtomicLong()
  private val busyNs = new AtomicLong()

  /** A tick that started `lateNs` after it was due and took `tookNs`. */
  def record(lateNs: Long, tookNs: Long): Unit = {
    val lateMs = lateNs / 1e6
    var i = 0
    while (i < BoundsMs.length && lateMs > BoundsMs(i)) i += 1
    counts.incrementAndGet(i)
    busyNs.addAndGet(tookNs)
    var w = worstNs.get()
    while (lateNs > w && !worstNs.compareAndSet(w, lateNs)) w = worstNs.get()
  }

  /** The ticks since the last `take`, and a new window begun. */
  def take(): TickStats.Window = {
    val c = Array.tabulate(BoundsMs.length + 1)(i => counts.getAndSet(i, 0L))
    TickStats.Window(c, worstNs.getAndSet(0L) / 1e6, busyNs.getAndSet(0L) / 1e6)
  }
}

/**
 * How late this process's matches run their projectile ticks, against the moment each was due
 * (`GameInstance.tickProjectiles`, every 30ms from the match's start), every match's ticks counted
 * together. A tick runs late when its thread isn't run in time (every core busy, a CPU limit's
 * throttling, a GC pause) or the one before it overran, and a late tick is a hitch in every
 * projectile its players see. A match server says how its window went in its status line
 * (cluster/MatchServer), which is what its capacity was measured by (ops/kubernetes/CLAUDE.md).
 */
object TickStats {
  /** The buckets' upper bounds, in ms: a tick 0.4ms late counts in the first, one 6.5ms late in 7's.
    * A millisecond apart up to 20: the world bench holds a tick to 5ms past the latest an idle timer
    * of its own beside it ran (src/test/CLAUDE.md), on machines whose timers are anything up to 10ms
    * late with nothing to do (a Mac's coalesced timers, Docker's VM), which coarser buckets couldn't
    * say. */
  val BoundsMs: Array[Int] = (1 to 20).toArray ++ Array(25, 30, 40, 50, 75, 100)

  private val all = new TickWindow

  /** A tick that started `lateNs` after it was due and took `tookNs`. */
  def record(lateNs: Long, tookNs: Long): Unit = all.record(lateNs, tookNs)

  /** The ticks since the last `take`, and a new window begun. */
  def take(): Window = all.take()

  /** @param counts how many ticks fell in each bucket (the last: over the last bound)
    * @param worstMs the latest of them
    * @param busyMs the ticks' own running time, all together */
  final case class Window(counts: Array[Long], worstMs: Double, busyMs: Double) {
    def ticks: Long = counts.sum

    /** How long a tick took on average, ms (0 without any). */
    def meanMs: Double = if (ticks == 0) 0.0 else busyMs / ticks

    /** The share of ticks no more than `ms` late (`ms` one of the bounds). */
    def within(ms: Int): Double = {
      val i = BoundsMs.indexOf(ms)
      require(i >= 0, s"$ms isn't one of the bounds")
      if (ticks == 0) 1.0 else counts.take(i + 1).sum.toDouble / ticks
    }

    /** The bound the `p`th percentile of ticks were within (Int.MaxValue: later than every bound). */
    def percentileMs(p: Double): Int = {
      val n = ticks
      if (n == 0) return 0
      val want = math.ceil(p / 100.0 * n).toLong
      var seen = 0L
      var i = 0
      while (i < counts.length) {
        seen += counts(i)
        if (seen >= want) return if (i < BoundsMs.length) BoundsMs(i) else Int.MaxValue
        i += 1
      }
      Int.MaxValue
    }

    private def bound(ms: Int): String = if (ms == Int.MaxValue) s">${BoundsMs.last}ms" else s"<=${ms}ms"

    /** A line for a log: "p50 <=1ms, p99 <=5ms, p99.9 <=7ms, worst 7.2ms late". */
    def describe: String =
      if (ticks == 0) "no ticks"
      else f"p50 ${bound(percentileMs(50))}, p99 ${bound(percentileMs(99))}, p99.9 ${bound(percentileMs(99.9))}, " +
        f"worst $worstMs%.1fms late"

    /** One world's, shorter, for a list of them: "its tick 1.2ms, p99 <=4ms late, worst 6.1ms". */
    def describeShort: String =
      if (ticks == 0) "no ticks"
      else f"its tick $meanMs%.1fms, p99 ${bound(percentileMs(99))} late, worst $worstMs%.1fms"
  }
}
