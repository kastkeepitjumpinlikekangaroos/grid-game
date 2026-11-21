package com.gridgame.server.game

import java.lang.management.ManagementFactory
import scala.jdk.CollectionConverters._

/**
 * What a server's status line says of its process since the last time it was asked: how late its
 * matches' ticks ran (TickStats), the CPU it used, its collections, its heap and its threads. A match
 * server logs it every 30s while it plays anything (cluster/MatchServer), and the central server when
 * told to (`--status-seconds`), which is how the MMO's world played there is measured
 * (ops/kubernetes/CLAUDE.md, *The MMO's world, from real clients*). One a process: each `take`
 * starts TickStats' window afresh.
 */
final class ProcessStatus {
  private val os = ManagementFactory.getOperatingSystemMXBean.asInstanceOf[com.sun.management.OperatingSystemMXBean]
  private val gcs = ManagementFactory.getGarbageCollectorMXBeans.asScala.toSeq
  private var lastCpuNs = os.getProcessCpuTime
  private var lastAt = System.nanoTime()
  private var lastGcs = 0L
  private var lastGcMs = 0L

  /** Since the last: "ticks p50 <=1ms, ...; CPU 0.42 of 8 core(s); GC 3 collection(s), 25ms; heap
    * 120MB of 2048MB; 45 threads". */
  def take(): String = synchronized {
    val cpu = os.getProcessCpuTime
    val now = System.nanoTime()
    val cores = (cpu - lastCpuNs).toDouble / math.max(1L, now - lastAt)
    lastCpuNs = cpu
    lastAt = now
    val gcCount = gcs.map(_.getCollectionCount.max(0L)).sum
    val gcMs = gcs.map(_.getCollectionTime.max(0L)).sum
    val (collections, collectedMs) = (gcCount - lastGcs, gcMs - lastGcMs)
    lastGcs = gcCount
    lastGcMs = gcMs
    val window = TickStats.take()
    val heap = ManagementFactory.getMemoryMXBean.getHeapMemoryUsage
    f"ticks ${window.describe}; CPU $cores%.2f of ${Runtime.getRuntime.availableProcessors} core(s); " +
      f"GC $collections collection(s), ${collectedMs}ms; heap ${heap.getUsed / 1048576}MB of ${heap.getMax / 1048576}MB; " +
      f"${ManagementFactory.getThreadMXBean.getThreadCount} threads"
  }
}
