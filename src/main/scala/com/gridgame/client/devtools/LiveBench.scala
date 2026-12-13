package com.gridgame.client.devtools

import com.gridgame.client.game.{ClientState, GameClient}
import com.gridgame.client.gl.{FramePacer, GLFWManager, GLWindow, RenderQuality}
import com.gridgame.client.input.GLKeyboardHandler
import com.gridgame.client.render.{FrameClock, GLGameRenderer, GLSpriteGenerator, TerrainTables}
import com.gridgame.common.Constants
import com.gridgame.common.model._
import com.gridgame.common.protocol.{Packet, PlayerStepPacket, PlayerUpdatePacket, ProjectilePacket}
import com.gridgame.common.world.WorldLoader

import javafx.animation.AnimationTimer
import javafx.application.{Application, Platform}
import javafx.stage.{Screen, Stage}
import org.lwjgl.glfw.GLFW._
import org.lwjgl.opengl.GL11.glFinish

import java.lang.management.ManagementFactory
import java.util.UUID
import java.util.concurrent.atomic.AtomicReference
import scala.jdk.CollectionConverters._

/**
 * Dev tool: what playing costs the client, live. Not shipped — against a server already running
 * (run one from a scratch directory: it keeps its accounts where it is run),
 *
 *   bazel run //src/main/scala/com/gridgame/client:live_bench -- --port=25566 --mmo
 *   bazel run //src/main/scala/com/gridgame/client:live_bench -- --port=25566 --bots=7 --map=4
 *
 * The render bench draws a scene it makes up, standing still, with nothing on the wire. This plays:
 * a real GameClient signs up, goes into the MMO's world (`--mmo`) or a free-for-all against `--bots=`
 * on map `--map=` (its number in WorldRegistry), and is walked about by an autopilot that presses the
 * keyboard handler's own keys, from camp to camp of a zone (through its town between them) or from
 * place to place of an arena, shooting at whoever comes near. The frame loop is the match window's
 * (MatchWindow.open): the frame's time from the FramePacer, the keyboard handler's update, the
 * renderer, the pointer, the swap.
 *
 * What it says, of `--seconds=` of play after `--warmup=`: how far apart the frames came (what a
 * player sees: every frame more than a refresh and a half after the last is one they missed), what
 * building one cost the render thread and when the GPU had finished it, what each thread of the
 * client used and allocated (the packet thread's work is here, and nowhere in the render bench), the
 * collections, and the longest frames with what happened in each: a character's sheet loaded, a
 * collection, another map, someone walking into sight, and where the render thread was while it
 * ran long (a watch on it from a thread of its own: its stack every millisecond once a frame is five
 * old). Each world's first frame (through a gate, in at a door, out of one) is said apart: what it took to
 * build, the longest of the thirty after it, and where all of it went (its stack every fifth of a
 * millisecond from its start). `--csv=` writes every frame.
 *
 * `--nofinish` leaves out the glFinish that times the GPU, as a match's window does, when it is the
 * pacing itself being looked at: `frame through swap` is then what a match's recording calls a
 * frame's making, a wait on the GPU inside the swap included. `--hunt` stands and fights at each camp
 * it comes to. The last seconds are kept small as a match's window keeps them for a problem report
 * (gl/FrameHistory), unless `--nohistory`. `--stand` keeps us where the server put us. `--cross` walks to the
 * zone's nearest gate and through it, then to the town of the zone across and on through its nearest
 * gate, to see what a crossing costs (`--toward=<zones>`, a route: of the gates into those zones, the one into the
 * zone named last); `--doors` in and out of the town's buildings the same way; `--wonders` to each of the zone's
 * wonders in turn, and each one reached said in its log; `--via=x,y/x,y/...` to each of those cells of the zone the walk
 * starts in, in turn and round again, each reached said in its log (and out of any building it strays into).
 * `--character=` plays as that character (a CharacterId's number).
 */
object LiveBench {
  def main(args: Array[String]): Unit = {
    val rest = RenderQuality.configure(args)
    // The heap kept as the app keeps it in a match, so the collections counted here are a match's
    // (`--jvm_flag=-XX:G1PeriodicGCInterval=30000`, before the bench's own flags, has the menus' timer
    // running through it, as it did in every match until 2026-11-26)
    com.gridgame.client.diagnostics.HeapTuning.install()
    com.gridgame.client.diagnostics.HeapTuning.matchBegins()
    Application.launch(classOf[LiveBenchApp], rest: _*)
  }

  /**
   * The bench's client: the app's, which also notes, as the packet thread takes each packet, how long
   * the server took to answer a shot of ours with its projectile (from the press to the first word of
   * a projectile of ours not heard of before: the wait a player sees between the click and the shot),
   * and how far apart the steps of each of the others walking came (what RemoteMotion has to draw a
   * walk from).
   */
  private[devtools] final class Probe(host: String, port: Int, name: String)
      extends GameClient(host, port, WorldData.createEmpty(Constants.GRID_SIZE, Constants.GRID_SIZE), name) {
    @volatile var noting = false
    /** When the shot waiting for its answer was fired (System.nanoTime), 0 with none waiting. */
    @volatile var shotAtNs = 0L
    private val heardShots = new java.util.HashSet[Integer]()
    private val lastStepNs = new java.util.HashMap[AnyRef, java.lang.Long]()
    private val lastCell = new java.util.HashMap[AnyRef, Position]()
    private var answers = new Array[Long](256); private var answerCount = 0
    private var gaps = new Array[Long](4096); private var gapCount = 0

    override private[client] def processPacket(packet: Packet): Unit = {
      val now = System.nanoTime()
      packet match {
        case p: ProjectilePacket if p.getPlayerId.equals(getLocalPlayerId) =>
          if (heardShots.add(Integer.valueOf(p.getProjectileId))) {
            val at = shotAtNs
            if (at != 0L) {
              shotAtNs = 0L
              if (noting) synchronized {
                if (answerCount == answers.length) answers = java.util.Arrays.copyOf(answers, answerCount * 2)
                answers(answerCount) = now - at; answerCount += 1
              }
            }
          }
        case s: PlayerStepPacket => stepped(Integer.valueOf(s.getAlias), s.getPosition, now)
        case u: PlayerUpdatePacket if !u.getPlayerId.equals(getLocalPlayerId) => stepped(u.getPlayerId, u.getPosition, now)
        case _ =>
      }
      super.processPacket(packet)
    }

    // Someone is on another cell than when last heard of: the gap since their last step, while they walk
    private def stepped(who: AnyRef, at: Position, now: Long): Unit = {
      val was = lastCell.put(who, at)
      if (was == null || was == at) return
      val last = lastStepNs.put(who, java.lang.Long.valueOf(now))
      if (noting && last != null && now - last.longValue < 400000000L) synchronized {
        if (gapCount == gaps.length) gaps = java.util.Arrays.copyOf(gaps, gapCount * 2)
        gaps(gapCount) = now - last.longValue; gapCount += 1
      }
    }

    private def spread(a: Array[Long], n: Int): String = {
      val s = a.take(n).sorted
      def at(p: Double): Double = s(Math.min(n - 1, (n * p).toInt)) / 1e6
      f"p50 ${at(0.5)}%.0f ms, p90 ${at(0.9)}%.0f, p99 ${at(0.99)}%.0f, max ${at(1.0)}%.0f ($n)"
    }

    def summary: String = synchronized {
      (if (answerCount == 0) "no shot of ours answered" else s"a shot of ours answered after ${spread(answers, answerCount)}") + "; " +
        (if (gapCount == 0) "nobody else walked" else s"others' steps heard ${spread(gaps, gapCount)} apart")
    }
  }

  // The keys that walk us one cell along (dx, dy), as GLKeyboardHandler reads them: W is up the
  // screen (-1, -1), S down it, A left (-1, +1), D right (+1, -1), and two together a cell along
  // one of the map's own axes
  private def keysFor(dx: Int, dy: Int): Int = (dx, dy) match {
    case (1, 1) => S
    case (-1, -1) => W
    case (-1, 1) => A
    case (1, -1) => D
    case (1, 0) => S | D
    case (0, 1) => S | A
    case (-1, 0) => W | A
    case (0, -1) => W | D
    case _ => 0
  }
  private final val W = 1; private final val A = 2; private final val S = 4; private final val D = 8
  private val keyOf = Array(GLFW_KEY_W, GLFW_KEY_A, GLFW_KEY_S, GLFW_KEY_D)

  /**
   * What plays for the live bench. It walks us from place to place by the keyboard handler's own
   * keys, along the shortest way there is (found on a thread of its own, while we stand): in a zone
   * of the MMO's world from camp to camp, the nearest not yet been to, and through its town every
   * third leg, or with `cross` to the nearest gate and through it and then somewhere in the zone
   * across, by turns (a building's door with `doors`, a zone's gate without), and of those, where the map has a gate
   * into a zone `toward` names, the one into the zone it names last, by way of the zone's town (`--toward=`, a
   * route); in an arena to one place after another, picked by
   * `seed`. And it shoots at whoever is nearest, twice a second, but for a town's
   * people, and in the MMO's world at nobody while it stands in a town (a blow there makes us wanted). Dead, or between two zones, it waits; knocked off its way or stood still a second and a
   * half, it finds another.
   */
  private[devtools] final class Autopilot(client: Probe, keys: GLKeyboardHandler, mmo: Boolean, cross: Boolean, doors: Boolean,
                                          seed: Long, hunt: Boolean = false, toward: Seq[String] = Nil, wonders: Boolean = false,
                                          via: Seq[(Int, Int)] = Nil) {
    private val rng = new java.util.Random(seed)
    private val planner = java.util.concurrent.Executors.newSingleThreadExecutor((r: Runnable) => {
      val t = new Thread(r, "LiveBenchPlanner"); t.setDaemon(true); t
    })
    @volatile private var way: Array[Int] = _
    @volatile private var planning = false
    private var wayWorld: WorldData = _
    private var at = 0
    private var held = 0
    private var lastAt: Position = _
    private var lastMovedNs = 0L
    private var lastShotNs = 0L
    private var beenTo = Set.empty[Int]
    private var legs = 0
    // Legs walked in this map: a gate is gone to on every other one, so nobody walks out of a zone
    // by the gate they came in at as they arrive (a zone server takes so many crossings a minute)
    private var legsHere = 0
    private var cells = 0
    private var shotsFired = 0
    // `wonders`: the wonder the leg under way goes to (null for any other leg), how many legs have gone to one, and
    // which were reached, when
    @volatile private var toWonder: Region = _
    private var wonderLegs = 0
    private var startedNs = 0L
    private val reached = scala.collection.mutable.ArrayBuffer[String]()
    // `via`: the point the leg under way goes to (-1 for any other leg), how many legs have reached one, and the zone
    // they are cells of (the first the walk plans a leg in)
    @volatile private var toVia = -1
    private var viaLegs = 0
    private var viaZone: String = _
    // Hunting (`hunt`): since when we have stood fighting whoever is near, until when nobody is worth
    // stopping for (a fight that long is walked away from, so nothing holds us for good), and how
    // long we stood fighting in all
    private var fightingSinceNs = 0L
    private var noFightUntilNs = 0L
    private var foughtNs = 0L
    private var lastDriveNs = 0L
    private final val FightForNs = 25000000000L
    private final val WalkOnForNs = 6000000000L
    private final val FightWithin = 9.0

    def summary: String = s"walked $cells cells in $legs legs, shot $shotsFired times" +
      (if (hunt) f", stood fighting ${foughtNs / 1e9}%.0f s" else "") +
      (if (wonders) s", wonders reached: ${if (reached.isEmpty) "none" else reached.mkString(", ")}" else "") +
      (if (via.nonEmpty) s", points reached: ${if (reached.isEmpty) "none" else reached.mkString(", ")}" else "")

    // Whether anyone but a town's people is alive within `cells` of `pos`: a mob of the camp we came to
    private def someoneNear(pos: Position, cells: Double): Boolean = {
      val it = client.getPlayers.values().iterator()
      while (it.hasNext) {
        val p = it.next()
        if (!p.isDead && !Townsfolk.is(p.getId)) {
          val q = p.getPosition
          val dx = (q.getX - pos.getX).toDouble; val dy = (q.getY - pos.getY).toDouble
          if (dx * dx + dy * dy <= cells * cells) return true
        }
      }
      false
    }

    def drive(nowNs: Long): Unit = {
      if (startedNs == 0L) startedNs = nowNs
      val world = client.getWorld
      if (client.getIsDead || client.inNeitherZone) { hold(0); way = null; return }
      val pos = client.getLocalPosition
      if (world ne wayWorld) { way = null; wayWorld = world; beenTo = Set.empty; lastAt = null; legsHere = 0 }
      if (lastAt == null || pos != lastAt) {
        if (lastAt != null) cells += 1
        lastAt = pos
        lastMovedNs = nowNs
      }
      shoot(nowNs, pos)
      // Hunting: while someone is near we stand and fight, as a player at a camp does
      val since = lastDriveNs; lastDriveNs = nowNs
      if (hunt && mmo && nowNs >= noFightUntilNs && someoneNear(pos, FightWithin)) {
        if (fightingSinceNs == 0L) fightingSinceNs = nowNs
        if (nowNs - fightingSinceNs < FightForNs) {
          if (since != 0L) foughtNs += nowNs - since
          hold(0); way = null; lastMovedNs = nowNs
          return
        }
        fightingSinceNs = 0L
        noFightUntilNs = nowNs + WalkOnForNs
      } else fightingSinceNs = 0L
      val p = way
      if (p == null) { hold(0); if (!planning) plan(world, pos); return }
      val w = world.width
      val here = pos.getY * w + pos.getX
      var found = -1
      var i = Math.max(0, at - 2)
      while (i < Math.min(p.length, at + 4) && found < 0) { if (p(i) == here) found = i; i += 1 }
      // Off the way (knocked back, put down somewhere else) or stood still too long: another way
      if (found < 0 || nowNs - lastMovedNs > 1500000000L) { way = null; hold(0); lastMovedNs = nowNs; return }
      at = found
      if (at >= p.length - 1) {
        val v0 = toVia
        if (v0 >= 0) {
          val line = f"(${via(v0)._1},${via(v0)._2}) at ${(nowNs - startedNs) / 1e9}%.0f s"
          reached += line
          println(s"live bench: reached the point $line, standing at (${pos.getX},${pos.getY})")
          toVia = -1
          viaLegs += 1
        }
        val w0 = toWonder
        if (w0 != null) {
          val line = f"${w0.name} at ${(nowNs - startedNs) / 1e9}%.0f s"
          reached += line
          println(s"live bench: reached the wonder $line, standing at (${pos.getX},${pos.getY})")
          toWonder = null
          wonderLegs += 1
        }
        way = null; hold(0); legs += 1; legsHere += 1; return
      }
      val next = p(at + 1)
      hold(keysFor(next % w - pos.getX, next / w - pos.getY))
    }

    private def hold(want: Int): Unit = {
      var k = 0
      while (k < 4) {
        val bit = 1 << k
        if ((want & bit) != (held & bit))
          keys.invoke(0L, keyOf(k), 0, if ((want & bit) != 0) GLFW_PRESS else GLFW_RELEASE, 0)
        k += 1
      }
      held = want
    }

    private def shoot(nowNs: Long, pos: Position): Unit = {
      if (nowNs - lastShotNs < 500000000L) return
      lastShotNs = nowNs
      // Nothing shot in a town of the MMO's world: a blow at anyone there makes us wanted, and its people kill us over
      // and over, so we never got out of it (design/mmo.md, *Townsfolk*)
      if (mmo && wayWorld != null && wayWorld.regionAt(pos.getX, pos.getY) != null) return
      var nearest: Player = null
      var best = 12.0 * 12.0
      val it = client.getPlayers.values().iterator()
      while (it.hasNext) {
        val p = it.next()
        if (!p.isDead && !Townsfolk.is(p.getId)) {
          val q = p.getPosition
          val d = (q.getX - pos.getX).toDouble * (q.getX - pos.getX) + (q.getY - pos.getY).toDouble * (q.getY - pos.getY)
          if (d < best) { best = d; nearest = p }
        }
      }
      if (nearest != null) {
        val q = nearest.getPosition
        client.setMouseWorldPosition(q.getX, q.getY)
        client.shotAtNs = nowNs
        client.pressPrimary()
        client.releasePrimary()
        shotsFired += 1
      }
    }

    /** The way from `from` to the cell we can walk to nearest (tx, ty), looking no further than `margin` cells
      * outside the box the two lie in: null if nothing within a dozen cells of it is reached in there. It
      * stops as it gets there. (It looked over every cell of the map for every leg, and kept two numbers for
      * each, which was nothing in a zone of 300,000 walkable cells and is seventy megabytes a leg in one four
      * times as wide: the bench's own garbage, in the collections it counts.) */
    private def search(world: WorldData, from: Position, tx: Int, ty: Int, margin: Int): Array[Int] = {
      val W = world.width; val H = world.height
      val whole = margin == Int.MaxValue
      val x0 = if (whole) 0 else Math.max(0, Math.min(from.getX, tx) - margin)
      val y0 = if (whole) 0 else Math.max(0, Math.min(from.getY, ty) - margin)
      val x1 = if (whole) W else Math.min(W, Math.max(from.getX, tx) + margin + 1)
      val y1 = if (whole) H else Math.min(H, Math.max(from.getY, ty) + margin + 1)
      val w = x1 - x0; val h = y1 - y0
      val parent = new Array[Int](w * h)
      java.util.Arrays.fill(parent, -1)
      val queue = new Array[Int](w * h)
      val start = (from.getY - y0) * w + (from.getX - x0)
      var head = 0; var tail = 0
      queue(tail) = start; tail += 1
      parent(start) = start
      var bestCell = start
      var bestD = Double.MaxValue
      while (head < tail && bestD > 0.0) {
        val c = queue(head); head += 1
        val x = c % w + x0; val y = c / w + y0
        val d = (x - tx).toDouble * (x - tx) + (y - ty).toDouble * (y - ty)
        if (d < bestD) { bestD = d; bestCell = c }
        var dy = -1
        while (dy <= 1) {
          var dx = -1
          while (dx <= 1) {
            val nx = x + dx; val ny = y + dy
            if ((dx != 0 || dy != 0) && nx >= x0 && ny >= y0 && nx < x1 && ny < y1 && parent((ny - y0) * w + (nx - x0)) < 0 &&
                world.isWalkable(nx, ny) && (dx == 0 || dy == 0 || (world.isWalkable(nx, y) && world.isWalkable(x, ny)))) {
              parent((ny - y0) * w + (nx - x0)) = c
              queue(tail) = (ny - y0) * w + (nx - x0); tail += 1
            }
            dx += 1
          }
          dy += 1
        }
      }
      if (!whole && bestD > 12.0 * 12.0) return null
      val back = scala.collection.mutable.ArrayBuffer[Int]()
      var c = bestCell
      while (c != start) { back += (c / w + y0) * W + (c % w + x0); c = parent(c) }
      back += from.getY * W + from.getX
      back.reverseIterator.toArray
    }

    /** Where to next, and the way there, found on the planner's thread (`search`). */
    private def plan(world: WorldData, from: Position): Unit = {
      planning = true
      val leg = legs
      toWonder = null
      toVia = -1
      if (via.nonEmpty && viaZone == null) viaZone = world.name
      // Chosen here, on the frame's thread, which owns what we have been to
      val (tx, ty) =
        if (via.nonEmpty && world.name == viaZone) {
          // each of the points in turn; the same again after a death or a way found anew, the next once it is reached
          val i = viaLegs % via.size
          toVia = i
          via(i)
        } else if (via.nonEmpty && world.gates.nonEmpty) {
          // anywhere else (a building strayed into on the way: its door is a gate) out by the nearest gate
          val g = world.gates.minBy(g => Math.hypot(g.padX + g.padWidth / 2.0 - from.getX, g.padY + g.padHeight / 2.0 - from.getY))
          (g.padX + g.padWidth / 2, g.padY + g.padHeight / 2)
        } else if (mmo && wonders && world.wonders.nonEmpty) {
          // each of the zone's wonders in turn, to its middle (the nearest we can walk to it); the next once it is
          // reached, the same again after a death or a way found anew
          val w0 = world.wonders(wonderLegs % world.wonders.size)
          toWonder = w0
          (w0.x, w0.y)
        } else if (mmo && cross && legsHere % 2 == 1 && world.gates.exists(g => g.door == doors || world.gates.forall(_.door))) {
          val all = world.gates.filter(g => g.door == doors || world.gates.forall(_.door))
          // (of the gates into a zone `toward` names, the one into the zone it names last: a route, walked on, by way of
          // the zone's town where there is such a gate, never a camp)
          val listed = all.filter(g => toward.contains(g.to))
          val ways = if (listed.isEmpty) all else {
            val furthest = listed.map(g => toward.lastIndexOf(g.to)).max
            listed.filter(g => toward.lastIndexOf(g.to) == furthest)
          }
          val g = ways.minBy(g => Math.hypot(g.padX + g.padWidth / 2.0 - from.getX, g.padY + g.padHeight / 2.0 - from.getY))
          (g.padX + g.padWidth / 2, g.padY + g.padHeight / 2)
        } else if (mmo && world.camps.nonEmpty && leg % 3 != 2 && !world.gates.exists(g => toward.contains(g.to))) {
          if (beenTo.size >= world.camps.size) beenTo = Set.empty
          val i = world.camps.indices.filterNot(beenTo).minBy(i => Math.hypot(world.camps(i).x - from.getX, world.camps(i).y - from.getY))
          beenTo += i
          (world.camps(i).x, world.camps(i).y)
        } else if (mmo && (world.hub != null || world.regions.nonEmpty)) {
          // the hub's town, or in a zone with none the zone's own town (its region nearest us): a route's leg by way of
          // the town, where it once took a point anywhere on the map and walked a busy zone's camps to it (row 9b)
          val h = if (world.hub != null) world.hub
                  else world.regions.minBy(r => Math.hypot(r.x - from.getX, r.y - from.getY))
          (h.x + rng.nextInt(h.radius * 2 + 1) - h.radius, h.y + rng.nextInt(h.radius * 2 + 1) - h.radius)
        } else (rng.nextInt(world.width), rng.nextInt(world.height))
      planner.execute(() => {
        try {
          // First within a box round the two ends and a little more (a leg from camp to camp is a hundred cells
          // of a zone of nine million), then over the whole map, for a way that goes round something wider
          var found = search(world, from, tx, ty, 160)
          if (found == null) found = search(world, from, tx, ty, Int.MaxValue)
          at = 0
          way = found
        } finally planning = false
      })
    }
  }
}

class LiveBenchApp extends Application {
  private def argOf(args: Seq[String], name: String): Option[String] =
    args.find(_.startsWith(s"--$name=")).map(_.substring(name.length + 3))

  override def start(stage: Stage): Unit = {
    val args = getParameters.getRaw.asScala.toSeq
    val host = argOf(args, "host").getOrElse("127.0.0.1")
    val port = argOf(args, "port").map(_.toInt).getOrElse(Constants.SERVER_PORT)
    val mmo = args.contains("--mmo")
    // --still: the MMO's world as it stood before it lived (no wind, no wildlife, no clouds' shadows), to
    // measure what they cost a session against (render/CLAUDE.md, *A world that lives*)
    if (args.contains("--still")) RenderQuality.still = true
    val bots = argOf(args, "bots").map(_.toInt).getOrElse(7)
    val mapIndex = argOf(args, "map").map(_.toInt).getOrElse(4)
    val seconds = argOf(args, "seconds").map(_.toDouble).getOrElse(60.0)
    val warmupS = argOf(args, "warmup").map(_.toDouble).getOrElse(5.0)
    val finishGpu = !args.contains("--nofinish")
    val stand = args.contains("--stand")
    // --hunt stands and fights at each camp it comes to, as a player hunting its mobs does, where
    // without it we shoot in passing; --nohistory leaves out the last seconds a match's window keeps
    val hunt = args.contains("--hunt")
    val history = if (args.contains("--nohistory")) null else new com.gridgame.client.gl.FrameHistory()
    val doors = args.contains("--doors")
    // --wonders: to each of the zone's wonders in turn (the MMO's), each reached said in the log
    val wonders = args.contains("--wonders")
    // --via=x,y/x,y/...: to each of those cells of the zone the walk starts in, in turn and round again, each reached said
    // in the log (out of any building strayed into on the way)
    val via = argOf(args, "via").map(_.split("/").map(_.trim).filter(_.nonEmpty).map { p =>
      val Array(x, y) = p.split(","); (x.trim.toInt, y.trim.toInt)
    }.toSeq).getOrElse(Seq.empty[(Int, Int)])
    val cross = args.contains("--cross") || doors
    // --toward=<zones>: a route. A crossing leg takes, of the gates into the zones it names, the one into the zone named
    // last, where without it the nearest gate: --toward=metropolis,arcanum walks the gate between those two both ways,
    // --toward=colony,metropolis,arcanum from the hub on to the Arcanum (and then the Metropolis's and back)
    val toward = argOf(args, "toward").map(_.split(",").map(_.trim).filter(_.nonEmpty).toSeq).getOrElse(Seq.empty[String])
    val csv = argOf(args, "csv")
    val character = argOf(args, "character").map(_.toInt.toByte).getOrElse(CharacterId.Ranger.id)
    val name = argOf(args, "name").getOrElse(s"bench${(System.nanoTime() / 1000 % 100000000L).abs}")

    CharacterDef.all
    // The text's catalog, as the app loads it (its glyphs are made as the fonts are): English, or --lang=
    com.gridgame.client.i18n.Messages.init()
    com.gridgame.client.i18n.Messages.useForThisRun(argOf(args, "lang").getOrElse("en"))
    Platform.setImplicitExit(false)
    val bounds = Screen.getPrimary.getVisualBounds
    val w = argOf(args, "w").map(_.toInt).getOrElse(bounds.getWidth.toInt)
    val h = argOf(args, "h").map(_.toInt).getOrElse(bounds.getHeight.toInt)
    val window = new GLWindow("Live bench", w, h)
    window.create()
    // As a match's window: on a Mac the display paces the frames, not the swap
    if (System.getProperty("os.name", "").toLowerCase.contains("mac") && pulseFollowsDisplay) window.setVsync(false)
    window.show()

    val client = new LiveBench.Probe(host, port, name)
    val renderer = new GLGameRenderer(client, FrameClock.onFrames(() => client.frameNanos))
    GLSpriteGenerator.inBackground = true
    client.setRejoinListener(() => renderer.resetVisualPosition())
    // The map the server names, as the match's window loads it (MatchWindow.loadWorld): on the packet thread
    @volatile var worldsSet = 0
    client.zoneMapLoader = file => TerrainTables.loadMap("worlds/" + file)
    client.zoneMapReadier = world => TerrainTables.prepare(world)
    client.setWorldFileListener { file =>
      val ahead = client.preloadedWorld(file)
      val world = if (ahead != null) ahead else WorldLoader.load("worlds/" + file)
      TerrainTables.prepare(world)
      client.setWorld(world)
      renderer.resetVisualPosition()
      worldsSet += 1
    }
    val failure = new AtomicReference[String]()
    client.authResponseListener = (ok: Boolean, id: UUID, message: String) =>
      if (ok) {
        client.completeAuthAndJoin(id, name)
        client.selectCharacter(character)
        if (mmo) client.joinMmo()
        else {
          // A free-for-all against bots, as a lobby's host starts one
          client.createLobby("live bench", mapIndex, 10)
          val starter = new Thread(() => {
            val until = System.currentTimeMillis() + 10000
            while (client.currentLobbyId == 0 && System.currentTimeMillis() < until) Thread.sleep(20)
            var i = 0
            while (i < bots) { client.addBot(); Thread.sleep(60); i += 1 }
            Thread.sleep(300)
            client.startGame()
          }, "LiveBenchLobby")
          starter.setDaemon(true)
          starter.start()
        }
      } else failure.set(s"the server refused the sign-up: $message")
    try {
      client.connect()
      client.sendAuthRequest(name, "livebench1", isSignup = true)
    } catch { case e: Exception => failure.set(s"no server at $host:$port ($e)") }

    val keys = new GLKeyboardHandler(client, renderer.menu, renderer.quests)
    val pilot = new LiveBench.Autopilot(client, keys, mmo, cross, doors, seed = 42L, hunt = hunt, toward = toward,
      wonders = wonders, via = via)

    val threads = ManagementFactory.getThreadMXBean.asInstanceOf[com.sun.management.ThreadMXBean]
    val gcs = ManagementFactory.getGarbageCollectorMXBeans.asScala.toSeq
    def gcCount: Long = gcs.map(_.getCollectionCount).sum
    def gcMs: Long = gcs.map(_.getCollectionTime).sum
    final case class Use(name: String, cpuNs: Long, bytes: Long)
    def threadUse(): Map[Long, Use] = {
      val ids = threads.getAllThreadIds
      val bytes = threads.getThreadAllocatedBytes(ids)
      ids.indices.flatMap { i =>
        val info = threads.getThreadInfo(ids(i))
        if (info == null) None else Some(ids(i) -> Use(info.getThreadName, threads.getThreadCpuTime(ids(i)), bytes(i)))
      }.toMap
    }

    val maxFrames = ((seconds + 5) * 250).toInt
    val gapNs = new Array[Long](maxFrames)       // since the frame before began
    val buildNs = new Array[Long](maxFrames)     // the renderer and the pointer, on the render thread
    val madeNs = new Array[Long](maxFrames)      // the whole frame through its swap, as a match's recording has it
    val roundTripMs = new Array[Int](maxFrames)  // the last heartbeat's round trip as the client reckons it, each frame
    val doneNs = new Array[Long](maxFrames)      // until the GPU had finished it
    val cpuNs = new Array[Long](maxFrames)       // the render thread's CPU in the whole frame
    val allocB = new Array[Long](maxFrames)
    val atNs = new Array[Long](maxFrames)
    val sheets = new Array[Int](maxFrames)       // character sheets uploaded so far
    val gcAt = new Array[Long](maxFrames)
    val worldAt = new Array[Int](maxFrames)
    val inSight = new Array[Int](maxFrames)
    val shots = new Array[Int](maxFrames)
    val whereX = new Array[Short](maxFrames)     // the cell we stood on
    val whereY = new Array[Short](maxFrames)
    // Each world's first frame drawn while measuring: its frame's number, and the zone it came from and went to
    val firsts = scala.collection.mutable.ArrayBuffer[(Int, String, String)]()
    var drawnWorld: WorldData = null
    var drawnZone: String = null
    var n = 0
    var readyAtNs = 0L
    var measuring = false
    var startNs = 0L
    var use0: Map[Long, Use] = Map.empty
    var gc0 = 0L; var gcMs0 = 0L
    var lastStartNs = 0L
    var waitedSince = System.nanoTime()

    // Where the render thread is while a frame runs long: its stack, every millisecond from five into
    // the frame, kept with the frame's number; and in a world's first frame (through a gate, in or out of a
    // door) every fifth of a millisecond from its start, all of it, since what a new world costs is the question
    val fxThread = Thread.currentThread()
    @volatile var frameBeganNs = 0L
    @volatile var frameNo = -1
    @volatile var frameIsFirst = false
    @volatile var measuringNow = false
    val caught = new java.util.concurrent.ConcurrentLinkedQueue[(Int, Array[StackTraceElement])]()
    // The heap as the session goes (off the render thread, twice a second): the most used and committed
    @volatile var heapUsedMost = 0L
    @volatile var heapCommittedMost = 0L
    var heapSampledNs = 0L
    val watch = new Thread(() => {
      while (true) {
        val nowNs = System.nanoTime()
        if (nowNs - heapSampledNs > 500000000L && measuringNow) {
          heapSampledNs = nowNs
          val h = ManagementFactory.getMemoryMXBean.getHeapMemoryUsage
          heapUsedMost = Math.max(heapUsedMost, h.getUsed); heapCommittedMost = Math.max(heapCommittedMost, h.getCommitted)
        }
        val first = frameIsFirst
        if (first) java.util.concurrent.locks.LockSupport.parkNanos(200000L) else Thread.sleep(1)
        val began = frameBeganNs
        val no = frameNo
        if (began != 0L && no >= 0 && (first || System.nanoTime() - began > 5000000L) && caught.size < 20000) {
          val trace = fxThread.getStackTrace
          if (frameNo == no && frameBeganNs == began) caught.add((no, trace))
        }
      }
    }, "LiveBenchWatch")
    watch.setDaemon(true)
    watch.start()

    val pacer = new FramePacer(window.refreshHz)
    val loop: AnimationTimer = new AnimationTimer {
      override def handle(now: Long): Unit = {
        val frameStartNs = System.nanoTime()
        if (failure.get != null) { println(s"live bench: ${failure.get}"); quit(1); return }
        glfwPollEvents()
        if (window.shouldClose) { report(); return }
        val playing = client.clientState == ClientState.PLAYING && client.isPlaced &&
          (if (mmo) client.toldByRange else client.openingEndsAtMs > 0 && !client.attacksLocked)
        if (!playing && readyAtNs == 0L && frameStartNs - waitedSince > 90_000_000_000L) {
          println("live bench: never got into play (is the server up, and is this its port?)"); quit(1); return
        }
        if (playing && readyAtNs == 0L) readyAtNs = frameStartNs
        if (readyAtNs != 0L && !measuring && frameStartNs - readyAtNs >= (warmupS * 1e9).toLong) {
          measuring = true
          measuringNow = true
          startNs = frameStartNs
          lastStartNs = 0L
          use0 = threadUse()
          gc0 = gcCount; gcMs0 = gcMs
          client.noting = true
        }
        if (measuring && (frameStartNs - startNs >= (seconds * 1e9).toLong || n >= maxFrames)) { report(); return }

        val a0 = threads.getCurrentThreadAllocatedBytes
        val c0 = threads.getCurrentThreadCpuTime
        client.beginFrame(pacer.next(frameStartNs))
        val deltaSec = Math.min(pacer.deltaSec, 0.05)
        if (client.clientState == ClientState.PLAYING) {
          if (readyAtNs != 0L && !stand) pilot.drive(frameStartNs)
          keys.update()
          // A world's first frame: the one this frame draws isn't the one the last drew
          val drawing = client.getWorld
          val first = (drawing ne drawnWorld) && drawnWorld != null
          if (drawing ne drawnWorld) {
            if (first && measuring) firsts += ((n, drawnZone, client.zoneHere))
            drawnWorld = drawing; drawnZone = client.zoneHere
          }
          val t0 = System.nanoTime()
          if (measuring) { frameIsFirst = first; frameNo = n; frameBeganNs = t0 }
          if (history != null) history.beginFrame()
          renderer.render(deltaSec, window.fbWidth, window.fbHeight, window.width, window.height)
          renderer.drawCursor(window.width * 0.5, window.height * 0.5, window.fbWidth, window.width, window.height)
          val t1 = System.nanoTime()
          frameBeganNs = 0L
          frameIsFirst = false
          if (finishGpu) glFinish()
          val t2 = System.nanoTime()
          // The last seconds kept small for a problem report, as a match's window keeps them
          if (history != null) history.capture(window.fbWidth, window.fbHeight, frameStartNs)
          window.swapBuffers()
          if (measuring) {
            gapNs(n) = if (lastStartNs == 0L) 0L else frameStartNs - lastStartNs
            buildNs(n) = t1 - t0
            madeNs(n) = System.nanoTime() - frameStartNs
            roundTripMs(n) = client.lastRoundTripMs
            doneNs(n) = t2 - frameStartNs
            cpuNs(n) = threads.getCurrentThreadCpuTime - c0
            allocB(n) = threads.getCurrentThreadAllocatedBytes - a0
            atNs(n) = frameStartNs - startNs
            sheets(n) = GLSpriteGenerator.sheetsUploaded
            gcAt(n) = gcCount
            worldAt(n) = worldsSet
            inSight(n) = client.getPlayers.size
            shots(n) = client.getProjectiles.size
            val pos = client.getLocalPosition
            whereX(n) = pos.getX.toShort
            whereY(n) = pos.getY.toShort
            n += 1
            lastStartNs = frameStartNs
          }
        }
      }

      private def quit(code: Int): Unit = {
        stop()
        try client.disconnect() catch { case _: Throwable => }
        if (history != null) history.dispose()
        renderer.dispose()
        window.destroy()
        GLFWManager.terminate()
        Platform.exit()
        System.exit(code)
      }

      private def report(): Unit = {
        stop()
        if (n < 2) { println("live bench: nothing measured"); quit(1); return }
        val wallS = (atNs(n - 1) + 1) / 1e9
        val use1 = threadUse()
        val gcN = gcCount - gc0; val gcT = gcMs - gcMs0
        def sorted(a: Array[Long], from: Int = 0): Array[Long] = a.slice(from, n).sorted
        def pct(s: Array[Long], p: Double): Double = s(Math.min(s.length - 1, (s.length * p).toInt)) / 1e6
        def mean(a: Array[Long]): Double = a.take(n).sum / 1e6 / n
        val refreshMs = 1000.0 / Math.max(1, window.refreshHz)
        val gaps = sorted(gapNs, 1)
        val late = gapNs.slice(1, n).count(_ > refreshMs * 1.5e6)
        val veryLate = gapNs.slice(1, n).count(_ > refreshMs * 2.5e6)
        val overBudget = doneNs.take(n).count(_ > refreshMs * 1e6)
        val world = client.getWorld
        println(f"live bench: ${if (mmo) "the MMO's world" else s"a free-for-all against $bots bots"} on ${world.name} " +
          f"(${world.width}x${world.height}), ${window.fbWidth}x${window.fbHeight} fb, quality ${RenderQuality.tierName}, " +
          f"${window.refreshHz} Hz, $n frames in $wallS%.1f s (${n / wallS}%.1f fps)")
        println(f"  frame to frame:      p50 ${pct(gaps, 0.5)}%.2f ms, p99 ${pct(gaps, 0.99)}%.2f, p99.9 ${pct(gaps, 0.999)}%.2f, max ${pct(gaps, 1.0)}%.2f; " +
          f"$late late (over ${refreshMs * 1.5}%.0f ms), $veryLate of them over ${refreshMs * 2.5}%.0f ms")
        val b = sorted(buildNs); val d = sorted(doneNs); val c = sorted(cpuNs)
        println(f"  frame build (wall):  mean ${mean(buildNs)}%.2f ms, p50 ${pct(b, 0.5)}%.2f, p99 ${pct(b, 0.99)}%.2f, max ${pct(b, 1.0)}%.2f")
        val m = sorted(madeNs)
        println(f"  frame through swap:  mean ${mean(madeNs)}%.2f ms, p50 ${pct(m, 0.5)}%.2f, p95 ${pct(m, 0.95)}%.2f, p99 ${pct(m, 0.99)}%.2f, max ${pct(m, 1.0)}%.2f; " +
          f"${(0 until n).count(i => madeNs(i) > 8000000L)} over 8 ms, ${(0 until n).count(i => madeNs(i) > 16000000L)} over 16 (what a match's recording calls a frame's making)")
        println(f"  render thread CPU:   mean ${mean(cpuNs)}%.2f ms a frame, p99 ${pct(c, 0.99)}%.2f")
        if (finishGpu)
          println(f"  frame done (GPU):    mean ${mean(doneNs)}%.2f ms, p50 ${pct(d, 0.5)}%.2f, p99 ${pct(d, 0.99)}%.2f, max ${pct(d, 1.0)}%.2f; " +
            f"$overBudget over a refresh ($refreshMs%.1f ms)")
        println(f"  allocated:           ${allocB.take(n).sum / 1024.0 / n}%.1f KB/frame on the render thread")
        println(f"  GC:                  $gcN collections, $gcT ms")
        println(f"  in sight:            ${inSight.take(n).sum.toDouble / n}%.1f players on average, ${inSight.take(n).max} at most; " +
          f"${shots.take(n).sum.toDouble / n}%.1f projectiles, ${shots.take(n).max} at most; " +
          f"${sheets(n - 1)} character sheets uploaded, ${sheets(n - 1) - sheets(0)} of them while measured; ${pilot.summary}")
        println(s"  the network:         ${client.summary}")
        val trips = roundTripMs.take(n).filter(_ >= 0).sorted
        if (trips.nonEmpty) println(f"  round trips:         a heartbeat out by UDP to its echo by TCP, as the client reckons it and sampled each frame: " +
          f"p50 ${trips(trips.length / 2)} ms, p90 ${trips((trips.length * 0.9).toInt)}, p99 ${trips((trips.length * 0.99).toInt)}, max ${trips.last}")
        println("  threads (CPU of one core, allocation):")
        use1.toSeq.map { case (id, u) =>
          val was = use0.get(id)
          (u.name, (u.cpuNs - was.fold(0L)(_.cpuNs)) / 1e9 / wallS * 100, (u.bytes - was.fold(0L)(_.bytes)) / 1024.0 / wallS)
        }.filter(t => t._2 >= 0.05 || t._3 >= 1.0).sortBy(-_._2).foreach { case (who, cpu, kb) =>
          println(f"    $who%-28s $cpu%6.2f%%  $kb%9.1f KB/s")
        }
        // A frame is late for what the one before it took: the longest of those, and what went on in each
        val traces = caught.asScala.toSeq.groupBy(_._1)
        def where(frame: Int): String = traces.get(frame).fold("") { seen =>
          // each stack by the first three of the game's own methods from its top
          val places = seen.map { case (_, trace) =>
            trace.iterator.filter(_.getClassName.startsWith("com.gridgame")).take(3)
              .map(e => s"${e.getClassName.substring(e.getClassName.lastIndexOf('.') + 1)}.${e.getMethodName}").mkString(" < ")
          }
          places.groupBy(identity).toSeq.sortBy(-_._2.size).take(2).map { case (place, hits) => s"${hits.size}x $place" }.mkString("; ")
        }
        println("  the longest frames to build (at; build; done; the gap after it; what came with it; where it was):")
        (1 until n - 1).sortBy(i => -buildNs(i)).take(14).sortBy(identity).foreach { i =>
          val why = Seq(
            if (sheets(i) != sheets(i - 1)) Some(s"${sheets(i) - sheets(i - 1)} sheet(s) uploaded") else None,
            if (gcAt(i) != gcAt(i - 1)) Some(s"${gcAt(i) - gcAt(i - 1)} collection(s)") else None,
            if (worldAt(i) != worldAt(i - 1)) Some("another map") else None,
            if (inSight(i) != inSight(i - 1)) Some(f"in sight ${inSight(i - 1)} -> ${inSight(i)}") else None,
            if (allocB(i) > 262144) Some(f"${allocB(i) / 1048576.0}%.1f MB allocated") else None
          ).flatten.mkString(", ")
          println(f"    ${atNs(i) / 1e9}%7.2f s  ${buildNs(i) / 1e6}%6.2f  ${doneNs(i) / 1e6}%6.2f  ${gapNs(i + 1) / 1e6}%6.2f  at (${whereX(i)},${whereY(i)})  $why")
          val at = where(i)
          if (at.nonEmpty) println(s"               $at")
        }
        // Each world's first frame (a crossing's: through a gate, in at a door, out of one), all of it sampled
        if (firsts.nonEmpty) {
          def doorOf(zone: String): Boolean = zone != null && com.gridgame.common.WorldRegistry.isMmoBeyondADoor(zone)
          def kindOf(from: String, to: String): String =
            if (doorOf(to) && !doorOf(from)) "in at a door" else if (doorOf(from) && !doorOf(to)) "out of a door" else "a gate"
          println("  a world's first frames (at; build; done; the gap after it; the longest build of the 30 after; from -> to; where it went):")
          firsts.foreach { case (i, from, to) =>
            val after = if (i + 1 < n) buildNs.slice(i + 1, Math.min(n, i + 31)).max / 1e6 else 0.0
            val gap = if (i + 1 < n) gapNs(i + 1) / 1e6 else 0.0
            println(f"    ${atNs(i) / 1e9}%7.2f s  ${buildNs(i) / 1e6}%6.2f  ${doneNs(i) / 1e6}%6.2f  $gap%6.2f  $after%6.2f  $from -> $to, ${kindOf(from, to)}")
            traces.get(i).foreach { seen =>
              val places = seen.map { case (_, trace) =>
                trace.iterator.filter(_.getClassName.startsWith("com.gridgame")).take(3)
                  .map(e => s"${e.getClassName.substring(e.getClassName.lastIndexOf('.') + 1)}.${e.getMethodName}").mkString(" < ")
              }
              println(s"               ${places.size} samples: " + places.groupBy(identity).toSeq.sortBy(-_._2.size).take(5)
                .map { case (place, hits) => s"${hits.size}x $place" }.mkString("; "))
            }
          }
          val byKind = firsts.groupBy { case (_, from, to) => kindOf(from, to) }
          println("  first frames' build: " + Seq("a gate", "in at a door", "out of a door").flatMap { k =>
            byKind.get(k).map(fs => f"$k ${fs.map(f => f"${buildNs(f._1) / 1e6}%.2f").mkString(", ")} ms")
          }.mkString("; "))
        }
        csv.foreach { path =>
          val out = new java.io.PrintWriter(path)
          out.println("at_s,gap_ms,build_ms,done_ms,cpu_ms,alloc_bytes,sheets,gcs,worlds,in_sight,projectiles,x,y")
          var i = 0
          while (i < n) {
            out.println(f"${atNs(i) / 1e9}%.4f,${gapNs(i) / 1e6}%.3f,${buildNs(i) / 1e6}%.3f,${doneNs(i) / 1e6}%.3f,${cpuNs(i) / 1e6}%.3f," +
              s"${allocB(i)},${sheets(i)},${gcAt(i)},${worldAt(i)},${inSight(i)},${shots(i)},${whereX(i)},${whereY(i)}")
            i += 1
          }
          out.close()
          println(s"  frames written to $path")
        }
        println(s"  ${RenderBench.footprint()}")
        // ...and what is live of it, once measuring is over and a collection can cost nothing it measures
        measuringNow = false
        val heapMax = ManagementFactory.getMemoryMXBean.getHeapMemoryUsage.getMax
        System.gc(); System.gc()
        val live = ManagementFactory.getMemoryMXBean.getHeapMemoryUsage
        println(f"  heap:                at most ${heapUsedMost / 1048576.0}%.0f MB used and ${heapCommittedMost / 1048576.0}%.0f MB committed " +
          f"while measured (of ${heapMax / 1048576.0}%.0f), ${live.getUsed / 1048576.0}%.1f MB live after GC at the end")
        quit(0)
      }
    }
    loop.start()
  }

  /** Whether JavaFX's pulse follows the display's refresh (MatchWindow.pulseFollowsDisplay). */
  private def pulseFollowsDisplay: Boolean =
    try {
      val toolkit = Class.forName("com.sun.javafx.tk.Toolkit").getMethod("getToolkit").invoke(null)
      val field = toolkit.getClass.getDeclaredField("nativeSystemVsync")
      field.setAccessible(true)
      field.getBoolean(toolkit)
    } catch { case _: Throwable => false }
}
