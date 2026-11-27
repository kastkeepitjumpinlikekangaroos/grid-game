package com.gridgame.client.diagnostics

import com.sun.management.{HotSpotDiagnosticMXBean, VMOption}

import java.lang.management.ManagementFactory

/**
 * How the JVM keeps its heap, for a game: given back in the menus, and never collected on a timer in a
 * match.
 *
 * The JVM's defaults suit a server: the heap grows to whatever the busiest moment needed and keeps
 * it, since HotSpot only shrinks after a full GC or a concurrent cycle and G1 rarely runs either in a
 * game this light on allocation. So a client that had been through a match sat in the menus holding
 * several hundred MB of heap it wasn't using. These are manageable flags, set here so they apply
 * however the game was launched (bazel run, the packaged app, java -jar); a value given on the command
 * line wins.
 *
 *  - Min/MaxHeapFreeRatio: shrink to at most 30% free rather than 70%.
 *  - G1PeriodicGCInterval: when no GC has run for 30s, run a concurrent cycle, which is when G1
 *    returns memory (JEP 346). **In the menus only** ([[matchBegins]], [[matchEnds]]). A match
 *    allocates so little that nothing else collects for a minute or two at a time, so it was this
 *    timer that did: every 30 seconds of play the world stopped for a young collection and then for
 *    the cycle's remark, 2 to 6 ms each (a free-for-all against 15 bots, 130 s: six pauses over a
 *    millisecond, every one of them the timer's), and a frame being built when one fell reached the
 *    GPU that much late. With the timer off a match has only the collections it fills the heap for.
 */
object HeapTuning {
  private val PeriodicMs = "30000"
  // Whether the periodic collection is ours to turn on and off: not when the command line set it
  private var periodicOurs = false

  private def hotspot: HotSpotDiagnosticMXBean = ManagementFactory.getPlatformMXBean(classOf[HotSpotDiagnosticMXBean])

  /** As the app starts: the heap kept small, and collected on the timer while nothing else does. */
  def install(): Unit = synchronized {
    try {
      val vm = hotspot
      def setIfDefault(name: String, value: String): Boolean = {
        val ours = vm.getVMOption(name).getOrigin == VMOption.Origin.DEFAULT
        if (ours) vm.setVMOption(name, value)
        ours
      }
      setIfDefault("MinHeapFreeRatio", "10") // first: Min may not exceed Max
      setIfDefault("MaxHeapFreeRatio", "30")
      periodicOurs = setIfDefault("G1PeriodicGCInterval", PeriodicMs) || periodicOurs
    } catch {
      case _: Throwable => // not HotSpot, or not G1: nothing to tune
    }
  }

  /** A match's window is up: nothing collects on a timer until [[matchEnds]]. */
  def matchBegins(): Unit = periodic("0")

  /** Back in the menus: collected on the timer again, which is what gives the match's heap back. */
  def matchEnds(): Unit = periodic(PeriodicMs)

  private def periodic(ms: String): Unit = synchronized {
    if (periodicOurs) try hotspot.setVMOption("G1PeriodicGCInterval", ms) catch { case _: Throwable => () }
  }

  /** The timer as the JVM has it now, in milliseconds (0: off), or -1 where there is none to ask. */
  def periodicMs: Long =
    try hotspot.getVMOption("G1PeriodicGCInterval").getValue.toLong catch { case _: Throwable => -1L }
}
