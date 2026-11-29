package com.gridgame.client

import com.gridgame.client.devtools.{ReplayRecording, ReplaySession}
import com.gridgame.client.render.RemoteMotion
import com.gridgame.common.Constants
import com.gridgame.common.model._
import org.junit.Test

import java.nio.file.Paths
import java.util.UUID
import scala.collection.mutable
import scala.jdk.CollectionConverters._

/** TEMPORARY probe: a real session's recording played into the client at 60 frames a second, everyone else
  * walked by RemoteMotion as the renderer walks them, and where a bot was drawn moving fast. */
class BotDrawnPaceProbeTest {
  private final class Track {
    var name = ""
    var lastSx = Double.NaN
    var lastSy = Double.NaN
    var fastFrom = -1L
    var fastDist = 0.0
    var fastFrames = 0
    var lastCell = (Int.MinValue, Int.MinValue)
    val heard = mutable.Buffer[(Long, Int, Int)]()   // when (micros) each new cell was heard, and where
    var paceAtStart = 0.0
    var drawnS = 0.0
    var drawnDist = 0.0
  }

  @Test def drawn(): Unit = {
    val path = Option(System.getenv("PROBE_REPORT")).getOrElse(sys.error("PROBE_REPORT"))
    val session = new ReplaySession(ReplayRecording.load(Paths.get(path)))
    val end = session.recording.records.last.timeMicros
    val frameMicros = 16667L
    val tracks = mutable.Map[UUID, Track]()
    val motions = mutable.Map[UUID, RemoteMotion]()
    val episodes = mutable.Buffer[String]()
    var t = 0L
    var lastNs = ReplaySession.nanosAt(0)
    while (t < end) {
      t += frameMicros
      session.advanceTo(t)
      val now = ReplaySession.nanosAt(t)
      val dt = (now - lastNs) / 1e9
      lastNs = now
      val c = session.client
      c.getPlayers.values().asScala.foreach { p =>
        val id = p.getId
        if (p.isDead) motions.remove(id)
        else if (WorldBot.is(id)) {
          val pos = p.getPosition
          val tr = tracks.getOrElseUpdate(id, new Track)
          tr.name = p.getName
          if ((pos.getX, pos.getY) != tr.lastCell) { tr.heard += ((t, pos.getX, pos.getY)); tr.lastCell = (pos.getX, pos.getY) }
          val motion = motions.getOrElseUpdate(id, new RemoteMotion)
          motion.update(pos.getX, pos.getY, p.getKnockbacks, now, dt)
          val sx = (motion.x - motion.y) * Constants.ISO_HALF_W
          val sy = (motion.x + motion.y) * Constants.ISO_HALF_H
          if (!tr.lastSx.isNaN) {
            val step = Math.hypot(sx - tr.lastSx, sy - tr.lastSy)
            if (step < 300) { tr.drawnDist += step; if (step > 0.01) tr.drawnS += dt }
            val fast = step / dt > 600 && step < 300
            if (fast) {
              if (tr.fastFrom < 0) { tr.fastFrom = t; tr.fastDist = 0; tr.fastFrames = 0; tr.paceAtStart = motion.cellsPerSecond }
              tr.fastDist += step
              tr.fastFrames += 1
            } else if (tr.fastFrom >= 0) {
              if (tr.fastFrames >= 12) {
                val secs = (t - tr.fastFrom) / 1e6
                // What came in for this bot from a second before to the stretch's end: cells and their gaps
                val around = tr.heard.filter { case (at, _, _) => at >= tr.fastFrom - 1000000L && at <= t }
                val hops = around.zip(around.drop(1)).map { case ((a0, x0, y0), (a1, x1, y1)) =>
                  s"${Math.max(Math.abs(x1 - x0), Math.abs(y1 - y0))}c/${(a1 - a0) / 1000}ms" }
                episodes += f"${tr.fastFrom / 60000000L}%02d:${(tr.fastFrom % 60000000L) / 1e6}%05.2f ${tr.name}%-20s drawn ${tr.fastDist / secs}%5.0f units/s for ${secs}%.2fs (pace it measured ${tr.paceAtStart}%.0f cells/s)  heard: ${hops.takeRight(14).mkString(" ")}"
              }
              tr.fastFrom = -1
            }
          }
          tr.lastSx = sx
          tr.lastSy = sy
        }
      }
    }
    val all = tracks.values.filter(_.drawnS > 1)
    println(f"PACE ${all.size} bots drawn over ${all.map(_.drawnS).sum}%.0fs of moving: ${all.map(_.drawnDist).sum / all.map(_.drawnS).sum}%.0f units/s on average (a player walks 400)")
    println(s"PACE ${episodes.size} stretches of a fifth of a second or more drawn faster than 600 units/s:")
    episodes.foreach(e => println("PACE   " + e))
  }
}
