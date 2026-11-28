package com.gridgame.server.game

import java.util.UUID
import java.util.concurrent.ConcurrentHashMap
import java.util.concurrent.atomic.AtomicInteger
import scala.jdk.CollectionConverters._

class KillTracker {
  private val kills = new ConcurrentHashMap[UUID, AtomicInteger]()
  private val deaths = new ConcurrentHashMap[UUID, AtomicInteger]()

  def registerPlayer(playerId: UUID): Unit = {
    kills.putIfAbsent(playerId, new AtomicInteger(0))
    deaths.putIfAbsent(playerId, new AtomicInteger(0))
  }

  def recordKill(killerId: UUID, victimId: UUID): Unit = {
    kills.computeIfAbsent(killerId, _ => new AtomicInteger(0)).incrementAndGet()
    deaths.computeIfAbsent(victimId, _ => new AtomicInteger(0)).incrementAndGet()
  }

  /** A kill of `killerId`'s made somewhere else: a shot they left behind in the zone they crossed out
    * of (design/mmo.md, *Crossing*). Their kills alone; the death is that zone's. */
  def creditKill(killerId: UUID): Unit = kills.computeIfAbsent(killerId, _ => new AtomicInteger(0)).incrementAndGet()

  /** A player arriving with the kills and deaths they carried: theirs from now, whatever this tracker
    * kept of them from a visit before. */
  def set(playerId: UUID, k: Int, d: Int): Unit = {
    kills.put(playerId, new AtomicInteger(k))
    deaths.put(playerId, new AtomicInteger(d))
  }

  /** Nothing kept of someone who will never be back: one of the world's own bots, gone (server.bots
    * WorldBots), whose id is never used again. A player's tally is kept for their next visit. */
  def forget(playerId: UUID): Unit = {
    kills.remove(playerId)
    deaths.remove(playerId)
  }

  def getKills(playerId: UUID): Int = {
    val counter = kills.get(playerId)
    if (counter != null) counter.get() else 0
  }

  def getDeaths(playerId: UUID): Int = {
    val counter = deaths.get(playerId)
    if (counter != null) counter.get() else 0
  }

  /** Returns (playerId, kills, deaths) for everyone in the match, leavers too, in no order:
    * MatchResults places them. */
  def getScoreboard: Seq[(UUID, Int, Int)] = {
    kills.keySet().asScala.toSeq.map { playerId =>
      (playerId, getKills(playerId), getDeaths(playerId))
    }
  }
}
