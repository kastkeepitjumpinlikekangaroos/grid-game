package com.gridgame.client.devtools

import com.gridgame.common.Constants
import com.gridgame.common.model._
import com.gridgame.common.protocol.{GameEvent, GameEventPacket, Packet}
import com.gridgame.common.world.WorldLoader

import javafx.animation.AnimationTimer
import javafx.application.{Application, Platform}
import javafx.stage.{Screen, Stage}
import org.lwjgl.glfw.GLFW._
import org.lwjgl.opengl.GL11.glFinish

import java.lang.management.ManagementFactory
import java.util.UUID
import scala.jdk.CollectionConverters._
import com.gridgame.client.game.GameClient
import com.gridgame.client.gl.{GLFWManager, GLWindow, GpuProfiler, RenderQuality}
import com.gridgame.client.render.GLGameRenderer
import com.gridgame.client.render.projectiles.GLProjectileRenderers
import com.gridgame.client.render.blasts.GLBlastRenderers

/**
 * Dev tool: what a busy match costs the client. Not shipped — run with
 *
 *   bazel run //src/main/scala/com/gridgame/client:render_bench
 *   bazel run //src/main/scala/com/gridgame/client:render_bench -- --players=24 --projectiles=300 --quality=low
 *   bazel run //src/main/scala/com/gridgame/client:render_bench -- --barriers   # some players hold barriers
 *   bazel run //src/main/scala/com/gridgame/client:render_bench -- --traps      # traps on the ground
 *   bazel run //src/main/scala/com/gridgame/client:render_bench -- --divider    # a Teams match's opening wall
 *   bazel run //src/main/scala/com/gridgame/client:render_bench -- --ceasefire  # a free-for-all's opening ceasefire
 *   bazel run //src/main/scala/com/gridgame/client:render_bench -- --map=the_meadow.json --at=60,16
 *                                                                  # another map, standing on one cell of it
 *   bazel run //src/main/scala/com/gridgame/client:render_bench -- --types=LIGHTNING,SOUL_BOLT
 *                                                                  # only these projectile types in flight
 *   bazel run //src/main/scala/com/gridgame/client:render_bench -- --types=VORTEX_BOMB@Inferno
 *                                                                  # only that character's look of the type
 *   bazel run //src/main/scala/com/gridgame/client:render_bench -- --travelling
 *                                                                  # no ground slams, which pile up otherwise
 *   bazel run //src/main/scala/com/gridgame/client:render_bench -- --blasts=12
 *                                                                  # every character's blasts going off round us
 *                                                                  # (--blasts-of=frag,tesla_fork: only those styles)
 *   bazel run //src/main/scala/com/gridgame/client:render_bench -- --aim        # us charging a shot, its lane drawn
 *   bazel run //src/main/scala/com/gridgame/client:render_bench -- --hits       # every blow a projectile's hit: its
 *                                                                  # flash and its blood drawn
 *   bazel run //src/main/scala/com/gridgame/client:render_bench -- --kills      # the kill feed filling, kills of
 *                                                                  # ours announced, our run counted
 *   bazel run //src/main/scala/com/gridgame/client:render_bench -- --hold=fan   # us aiming a fan, its aim drawn
 *                                                                  # (primary, shot, blast, fan, dash, blink, trap)
 *   bazel run //src/main/scala/com/gridgame/client:render_bench -- --history    # the last seconds kept, small, as
 *                                                                  # a match's window keeps them (gl/FrameHistory);
 *                                                                  # --history-out=dir writes them out to look at
 *   bazel run //src/main/scala/com/gridgame/client:render_bench -- --scoreboard # the scoreboard Tab holds up, over it all
 *   bazel run //src/main/scala/com/gridgame/client:render_bench -- --menu       # the menu Esc brings up, over it all
 *   bazel run //src/main/scala/com/gridgame/client:render_bench -- --zoom=200   # the camera zoomed in (100 to 200)
 *   bazel run //src/main/scala/com/gridgame/client:render_bench -- --map=realm/citadel.json --at=town --mmo
 *                                                                  # the MMO's world (design/mmo.md), a zone of it: its
 *                                                                  # HUD, and the region's light and weather
 *   bazel run //src/main/scala/com/gridgame/client:render_bench -- --map=/tmp/big/citadel_x4.json --zone=citadel --at=400,400 --mmo
 *                                                                  # a map anywhere, by its whole path (a scratch zone:
 *                                                                  # scripts/tile_zone.py's), as the zone --zone names
 *   bazel run //src/main/scala/com/gridgame/client:render_bench -- --map=/tmp/big/citadel_x4.json --zone=citadel --at=400,400 --mmo --ahead=/tmp/big/citadel_x4.json
 *                                                                  # with another map held ready beside it, as the
 *                                                                  # client holds the zone across the nearest gate
 *   bazel run //src/main/scala/com/gridgame/client:render_bench -- --map=realm/citadel.json --at=town --mmo --scoreboard
 *                                                                  # the zone's map, which Tab holds up in the
 *                                                                  # MMO's world where a match has its scoreboard
 *   bazel run //src/main/scala/com/gridgame/client:render_bench -- --mmo --gold # the MMO's gold: its chest beside us,
 *                                                                  # guarded and free by turns, a gain a moment
 *   bazel run //src/main/scala/com/gridgame/client:render_bench -- --drunk      # us smashed (the view swaying,
 *                                                                  # wobbling and doubling, bubbles up the screen)
 *                                                                  # and everyone drunk, swaying, hiccupping, drinking
 *   bazel run //src/main/scala/com/gridgame/client:render_bench -- --mmo --pets # the MMO's pets: us and every
 *                                                                  # player followed by three, walked as they go
 *
 * Drives the real GLGameRenderer the way the client does — a GLFW window at the client's
 * size, frames driven by a JavaFX AnimationTimer on the FX thread — over a fabricated
 * firefight: players moving and taking damage, projectiles of every registered type in
 * flight, explosions, deaths and teleports going off. No server, no login, no match.
 *
 * Reports: CPU time to build a frame, time until the GPU has finished it (so a fill-rate
 * problem shows instead of hiding behind vsync; `--nofinish` leaves that wait out, as a match's
 * window draws), the GPU's own time on the frame (a timer query round it), bytes allocated on the
 * render thread, GC activity over the run, and on macOS the process footprint as Activity Monitor
 * shows it.
 *
 * What a part of the frame costs the GPU is read with frames back to back, not at sixty a second,
 * where a GPU that slows its clock to the work (an M4's) hides it (render/CLAUDE.md, *What the GPU's
 * time goes to*):
 *
 *   bazel run //src/main/scala/com/gridgame/client:render_bench -- \
 *     --jvm_flag=-Djavafx.animation.fullspeed=true --quality=high --travelling --at=67,65 --novsync
 */
object RenderBench {
  def main(args: Array[String]): Unit = {
    val rest = RenderQuality.configure(args)
    Application.launch(classOf[RenderBenchApp], rest: _*)
  }

  private[devtools] def footprint(): String = {
    if (!System.getProperty("os.name", "").toLowerCase.contains("mac")) return ""
    try {
      val pid = ProcessHandle.current().pid()
      val p = new ProcessBuilder("footprint", pid.toString).redirectErrorStream(true).start()
      val out = new String(p.getInputStream.readAllBytes())
      p.waitFor()
      def line(tag: String): String =
        out.linesIterator.find(_.contains(tag)).map(_.trim.split("\\s+").take(2).mkString(" ")).getOrElse("?")
      val total = out.linesIterator.find(_.contains("phys_footprint:")).map(_.split(":")(1).trim).getOrElse("?")
      // The driver's own graphics memory (the window's buffers among it) is counted apart from the
      // textures and buffers the game makes (IOAccelerator)
      s"footprint:           $total (graphics ${line("IOAccelerator (graphics)")}, " +
        s"driver graphics ${line("Owned physical footprint (unmapped) (graphics)")}, " +
        s"VM_ALLOCATE ${line("untagged (VM_ALLOCATE)")}, IOSurface ${line("IOSurface")}, malloc ${line("MALLOC_SMALL")})"
    } catch { case e: Exception => s"footprint unavailable: ${e.getMessage}" }
  }
}

class RenderBenchApp extends Application {
  /** Read back the default framebuffer and write it as a PNG. */
  private def saveFrame(path: String, w: Int, h: Int): Unit = {
    val buf = org.lwjgl.BufferUtils.createByteBuffer(w * h * 4)
    org.lwjgl.opengl.GL30.glBindFramebuffer(org.lwjgl.opengl.GL30.GL_FRAMEBUFFER, 0)
    org.lwjgl.opengl.GL11.glReadPixels(0, 0, w, h, org.lwjgl.opengl.GL11.GL_RGBA,
      org.lwjgl.opengl.GL11.GL_UNSIGNED_BYTE, buf)
    val img = new java.awt.image.BufferedImage(w, h, java.awt.image.BufferedImage.TYPE_INT_RGB)
    var y = 0
    while (y < h) {
      var x = 0
      while (x < w) {
        val o = ((h - 1 - y) * w + x) * 4
        img.setRGB(x, y, ((buf.get(o) & 0xFF) << 16) | ((buf.get(o + 1) & 0xFF) << 8) | (buf.get(o + 2) & 0xFF))
        x += 1
      }
      y += 1
    }
    javax.imageio.ImageIO.write(img, "png", new java.io.File(path))
  }

  private def argOf(args: Seq[String], name: String): Option[String] =
    args.find(_.startsWith(s"--$name=")).map(_.substring(name.length + 3))

  override def start(stage: Stage): Unit = {
    val args = getParameters.getRaw.asScala.toSeq
    val frames = argOf(args, "frames").map(_.toInt).getOrElse(900)
    val warmup = argOf(args, "warmup").map(_.toInt).getOrElse(300)
    // (never none: its shots, deaths and teleports are theirs, and with nobody the bench stood still for good)
    val nPlayers = Math.max(1, argOf(args, "players").map(_.toInt).getOrElse(16))
    val nProjectiles = argOf(args, "projectiles").map(_.toInt).getOrElse(150)
    val mapFile = argOf(args, "map").getOrElse("the_hive.json")
    val screenshot = argOf(args, "screenshot") // --screenshot=out.png saves the last frame

    CharacterDef.all // registers every ProjectileDef
    Platform.setImplicitExit(false)
    val bounds = Screen.getPrimary.getVisualBounds
    val w = argOf(args, "w").map(_.toInt).getOrElse(bounds.getWidth.toInt)
    val h = argOf(args, "h").map(_.toInt).getOrElse(bounds.getHeight.toInt)
    val window = new GLWindow("Render bench", w, h)
    window.create()
    if (args.contains("--novsync")) glfwSwapInterval(0)
    window.show()

    // --at=x,y stands the local player on that cell (it must be open ground), for looking at one
    // part of a map: the client puts us on one of the world's spawn points, so give it only that one
    // (a map under worlds/ by its name there, or a file anywhere by its whole path)
    val loaded = if (new java.io.File(mapFile).isAbsolute) WorldLoader.loadFromFile(mapFile) else WorldLoader.load("worlds/" + mapFile)
    // ...or --at=<a place of the map's own>: `town` (its first region's middle), `camp` or `camp:<n>` (beside
    // its first camp, or its n-th), `gate:<side>` (where an arrival through that gate stands), `wonder` or
    // `wonder:<n>` (a few cells toward us from a wonder's middle), `giver` (beside its first quest giver out
    // in its wilds). A place read from the map is there the next time the world is made; a cell by number is
    // somewhere else (the zones were made four times as wide on 2026-12-11, and every example's cell moved)
    def placeNamed(name: String): Array[Int] = {
      val (what, which) = name.split(":", 2) match { case Array(a, b) => (a, b); case Array(a) => (a, "") }
      def nth[T](of: Seq[T]): T = of(if (which.isEmpty) 0 else which.toInt)
      what match {
        case "town" => val r = loaded.regions.head; Array(r.x, r.y)
        case "camp" => val c = nth(loaded.camps); Array(c.x - c.radius - 2, c.y + 1)
        case "gate" => val g = loaded.gate(which); Array(g.arriveX, g.arriveY)
        case "wonder" => val o = nth(loaded.wonders); Array(o.x + 7, o.y + 7)
        case "giver" => val n = loaded.npcs.find(_.inTheWilds).getOrElse(loaded.npcs.head); Array(n.x - 2, n.y + 1)
        case _ => throw new IllegalArgumentException(s"--at=$name: x,y, or town, camp[:n], gate:<side>, wonder[:n], giver")
      }
    }
    val world = argOf(args, "at").map(a => if (a.headOption.exists(c => c.isDigit || c == '-')) a.split(",").map(_.trim.toInt) else placeNamed(a)) match {
      case Some(Array(x, y)) =>
        // On the open ground nearest to it: a cell of rock or water there used to stand us on a spawn
        // point picked at random, a different scene every run and nothing said
        val at = (0 to 40).iterator.flatMap(r => for (dy <- (-r to r).iterator; dx <- (-r to r).iterator
          if Math.max(Math.abs(dx), Math.abs(dy)) == r) yield (x + dx, y + dy)).find { case (cx, cy) => loaded.isWalkable(cx, cy) }
          .getOrElse((x, y))
        if (at != (x, y)) println(s"render bench: ($x,$y) isn't open ground, standing on (${at._1},${at._2})")
        new WorldData(loaded.name, loaded.width, loaded.height, loaded.tiles, Seq(new Position(at._1, at._2)), loaded.background,
          loaded.regions, loaded.gates, loaded.play, loaded.camps, loaded.npcs, loaded.chestSpots, loaded.wonders, loaded.landmarks)
      case _ => loaded
    }
    // --ahead=<map> holds another map ready to draw beside the one drawn, as the client holds the zone across
    // the nearest gate (client/game ZoneChange): what two zones in hand cost the heap. Loaded and made ready
    // as the client's loader does it (render/TerrainTables.loadMap), before the first frame
    val ahead = argOf(args, "ahead").map { f =>
      val path = if (new java.io.File(f).isAbsolute) f else "worlds/" + f
      val w = com.gridgame.client.render.TerrainTables.loadMap(path)
      println(s"render bench: ${w.name} (${w.width}x${w.height}) held ready beside the map drawn")
      w
    }
    val client = new GameClient("localhost", 0, world, "Bench")
    val renderer = new GLGameRenderer(client)
    // --scoreboard holds the scoreboard Tab holds up over every frame, and --menu has the menu Esc
    // brings up over it (render/CLAUDE.md, *The scoreboard Tab holds up*, *The menu Esc brings up*);
    // --zoom= is the camera's (RenderQuality.configure took it). Off by default, like the rest.
    // --still draws the MMO's world as it stood before it lived (no wind, no wildlife, no clouds' shadows), to
    // measure what they cost against (render/CLAUDE.md, *A world that lives*)
    if (args.contains("--still")) RenderQuality.still = true
    if (args.contains("--scoreboard")) renderer.scoreboardShown = true
    if (args.contains("--menu")) renderer.menu.open()
    // --mmo draws the HUD as the MMO's world has it (design/mmo.md): the region we stand in named where
    // the clock goes, and announced as we arrive. Use it with --map=realm/<zone>.json --at=x,y. We are
    // placed where we stand, as the server's join echo places a player
    if (args.contains("--mmo")) {
      client.isMmoMode = true
      // the zone the map is (its map's title, with --scoreboard: what Tab holds up in the MMO's world)
      // (--zone= says which for a map that is no zone's own file: a scratch zone's)
      client.zoneHere = argOf(args, "zone").getOrElse(com.gridgame.common.WorldRegistry.mmoZoneOf(mapFile))
      client.clientState = com.gridgame.client.game.ClientState.PLAYING
      val at = client.getLocalPosition
      client.processPacket(new com.gridgame.common.protocol.PlayerJoinPacket(1, client.getLocalPlayerId, at, 0xFF3366CC, "Bench",
        client.getSelectedCharacterMaxHealth, client.selectedCharacterId, 0.toByte))
    }
    val rng = new java.util.Random(42)
    val home = client.getLocalPosition

    def walkableNear(cx: Int, cy: Int, radius: Int): Position = {
      var tries = 0
      while (tries < 200) {
        val x = cx + rng.nextInt(radius * 2 + 1) - radius
        val y = cy + rng.nextInt(radius * 2 + 1) - radius
        if (world.isWalkable(x, y)) return new Position(x, y)
        tries += 1
      }
      new Position(cx, cy)
    }

    // Players around the local player, a spread of characters
    val chars = CharacterDef.all.toArray
    // --effects puts a status effect on everyone, cycling through them, so the effect renderers
    // are in the frame too — they are some of the most expensive things drawn over a player.
    // Off by default, so the numbers stay comparable with the ones in CLAUDE.md.
    val withEffects = args.contains("--effects")
    // --barriers has every fourth player hold a barrier up, turning, and struck now and then. Off by
    // default for the same reason.
    val withBarriers = args.contains("--barriers")
    if (withBarriers) client.localTeamId = 1
    // --traps scatters 30 traps of every kind over the ground, half of them ours (drawn plainly)
    // and half an enemy's (drawn faint), with some still arming and some going off. Off by
    // default for the same reason as the two above.
    val withTraps = args.contains("--traps")
    val nTraps = if (withTraps) argOf(args, "traps").map(_.toInt).getOrElse(30) else 0
    // The opening of a match (MatchOpening), which is otherwise only the first thirty seconds of
    // a real one: --divider raises the wall a Teams match opens with, with shots striking it, and
    // --ceasefire holds everyone's fire the way a free-for-all's opening does. Both are told to
    // the client exactly as the server tells it, so the countdown under the clock runs; the wall
    // is then stood a few cells from the local player rather than down the middle of the map,
    // since what there is to look at is the wall itself. `=<seconds>` shortens the opening, which
    // is how to watch it end.
    val withDivider = args.exists(a => a == "--divider" || a.startsWith("--divider="))
    val withLock = args.exists(a => a == "--ceasefire" || a.startsWith("--ceasefire="))
    if (withDivider || withLock) {
      val flag = if (withDivider) "divider" else "ceasefire"
      val ms = argOf(args, flag).map(_.toDouble).map(secs => (secs * 1000).toInt)
        .getOrElse(Constants.MATCH_OPENING_MS)
      val rules = if (withDivider) MatchOpening.DIVIDER else MatchOpening.NO_ATTACKS
      client.processPacket(new GameEventPacket(1, new UUID(0L, 0L), Packet.getCurrentTimestamp,
        GameEvent.MATCH_OPENING, 0.toShort, 0, 0.toShort, 0.toShort, null, 0.toByte, 0.toShort,
        0.toShort, 0.toByte, ms, rules))
      if (withDivider) {
        val raised = client.divider
        world.divider = new TeamDivider(raised.axisX, home.getX + 5, raised.endsAt)
      }
      // The countdown under the match clock is part of what there is to look at, and the top of
      // the HUD is only drawn in a match. R is on its first minute, as at a match's start
      client.clientState = com.gridgame.client.game.ClientState.PLAYING
      client.startResetCooldown()
    }
    // --aim has us charge a shot all through the run, as the Tidecaller, starting it again every five
    // seconds and turning the aim slowly round, so the lane on the ground (AimArrowPainter) is drawn
    // growing and full, running free and stopped by walls. Off by default, like the rest.
    val withAim = args.contains("--aim")
    // --hits makes every blow a player takes (one every 45 frames each) a projectile's hit, an arrow
    // from any side, so the hits' flashes and the blood they draw (render/CLAUDE.md, *A hit draws
    // blood*) are in the frame: with 16 players, 21 a second. Off by default, like the rest.
    val withHits = args.contains("--hits")
    // --kills has a kill every 70 frames, every other one ours, so the kill feed, a kill of ours
    // announced and our run of kills in a row (render/CLAUDE.md, *A kill is announced*) are in the frame:
    // runs of four, ended and begun again. Off by default, like the rest.
    val withKills = args.contains("--kills")
    // --gold, with --mmo, puts the MMO's gold in the frame (render/CLAUDE.md, *The MMO's gold*): its
    // chest two cells from us, guarded for four seconds and free for four, by turns, and gold falling
    // on the ground round us every twenty frames (a mob's worth, and every fifth a fortune with its sum
    // over it), each lying four seconds and then taken by us, so a dozen piles, the chest's light and
    // glints, the prompt, the purse, the sparks and the gains are all drawn. Off by default.
    val withGold = args.contains("--gold") && args.contains("--mmo")
    var goldHad = 0
    // --drunk has us smashed all through the run (design/mmo.md, *Taverns*; render/CLAUDE.md, *The MMO's taverns*):
    // the view swaying, wobbling and doubling in the composite's distortion, beer's bubbles up the screen and the
    // pill beside the purse; and every player drunk at one of the four levels by turns, swaying and hiccupping, one
    // of them drinking every forty frames and us every 160. Off by default, like the rest.
    val withDrunk = args.contains("--drunk")
    // The match window's history of the last seconds, read back as it does (design/diagnostics.md)
    val historyOut = argOf(args, "history-out")
    val history = if (args.contains("--history") || historyOut.isDefined) Some(new com.gridgame.client.gl.FrameHistory()) else None
    if (withAim) {
      client.selectedCharacterId = CharacterId.Tidecaller.id
      client.packetSink = _ => ()
    }
    // --hold=<kind> has us aim an attack of that kind all through the run (the primary held, or a shot,
    // blast, fan, dash, blink or trap taken up and never cast, as the first character in the roster
    // with one: HeldAims),
    // the aim turning slowly round, so its aim on the ground (AimArrowPainter.drawHeld) is drawn,
    // running free and stopped by walls. Off by default, like the rest.
    val held = argOf(args, "hold").map(HeldAims.holder)
    held.foreach { case (who, _) =>
      client.selectedCharacterId = who.id
      client.packetSink = _ => ()
    }
    // --spread=screen puts the players anywhere on the screen rather than within ten cells of us, and
    // keeps them there: what a crowd of --players= looks like (a zone's crowd: design/mmo.md, *How many
    // it holds*). The window shows a rectangle in x - y and x + y (the isometric view: Sight), half
    // the window's width over a cell's half width at the camera's zoom one way, its height the other.
    // Off by default, like the rest.
    val onScreen = argOf(args, "spread").contains("screen")
    val zoom = com.gridgame.client.render.GameCamera.playersZoom
    val halfU = (w / 2.0 / (Constants.ISO_HALF_W * zoom)).toInt
    val halfV = (h / 2.0 / (Constants.ISO_HALF_H * zoom)).toInt
    def inView(x: Int, y: Int): Boolean =
      Math.abs((x - y) - (home.getX - home.getY)) <= halfU && Math.abs((x + y) - (home.getX + home.getY)) <= halfV
    def placeOnScreen(): Position = {
      var tries = 0
      while (tries < 500) {
        val u = rng.nextInt(halfU * 2 + 1) - halfU
        val v = rng.nextInt(halfV * 2 + 1) - halfV
        if (((u + v) & 1) == 0) {
          val x = home.getX + (u + v) / 2
          val y = home.getY + (v - u) / 2
          if (world.isWalkable(x, y)) return new Position(x, y)
        }
        tries += 1
      }
      walkableNear(home.getX, home.getY, 10)
    }
    val players = (0 until nPlayers).map { i =>
      val id = UUID.randomUUID()
      val p = new Player(id, s"Bot$i", if (onScreen) placeOnScreen() else walkableNear(home.getX, home.getY, 10),
        Player.generateColorFromUUID(id), 100)
      p.setCharacterId(chars((i * 7) % chars.length).id.id)
      if (withEffects) {
        val forever = System.currentTimeMillis() + 3600000L
        (i % 7) match {
          case 0 => p.setFrozenUntil(forever)
          case 1 => p.setFrozenUntil(forever); p.setStunnedUntil(forever) // a stun is a freeze wearing stars
          case 2 => p.applyPoison(1, 3600000, 1000, null)
          case 3 => p.applyBurn(1, 3600000, 1000, null)
          case 4 => p.setRootedUntil(forever)
          case 5 => p.setSlowedUntil(forever)
          case _ => p.setSpeedBoostUntil(forever)
        }
      }
      // Half of them on our side, so both tints are in the frame
      if (withBarriers && i % 4 == 0) {
        p.raiseBarrier(System.currentTimeMillis(), 3600000, (i * 0.7).toFloat)
        p.setTeamId(if (i % 8 == 0) 1 else 2)
      }
      if (withDrunk) p.drunk.heard(i % 4, System.currentTimeMillis() - 30000L)
      client.getPlayers.put(id, p)
      p
    }.toArray
    if (withDrunk) {
      client.drunk.heard(com.gridgame.common.model.Tavern.Smashed, System.currentTimeMillis() - 30000L)
      client.drunkUntil = System.currentTimeMillis() + 3600000L
    }
    // --pets, with --mmo, puts the MMO's pets in the frame (design/mmo.md, *Pets*; render/CLAUDE.md, *The MMO's pets*):
    // us and every player followed by three, the fourteen by turns, walked after them as they step about (their
    // trails, their gaits, gathering as they stand, puffs and hearts). Off by default, like the rest.
    if (args.contains("--pets") && args.contains("--mmo")) {
      import com.gridgame.common.model.Pet
      def three(i: Int): Array[Byte] = Array.tabulate(Pet.MostAtOnce)(k => Pet.all((i * Pet.MostAtOnce + k) % Pet.all.size).id)
      client.holdPets(three(0))
      players.zipWithIndex.foreach { case (p, i) => client.holdPetsOf(p.getId, three(i + 1)) }
    }

    // Items scattered nearby
    val itemTypes = Array[ItemType](ItemType.Gem, ItemType.Heart, ItemType.Star, ItemType.Shield, ItemType.Fence)
    (0 until 10).foreach { i =>
      val pos = walkableNear(home.getX, home.getY, 12)
      client.getItems.put(i, new Item(i, pos.getX, pos.getY, itemTypes(i % itemTypes.length)))
    }

    // Traps: every kind, ours and an enemy's, some of them still arming
    val trapTypes = TrapDef.all.map(_.id).toArray
    val trapOwner = UUID.randomUUID()
    (0 until nTraps).foreach { i =>
      val pos = walkableNear(home.getX, home.getY, 11)
      val now = System.currentTimeMillis()
      // Every third is still arming, and a couple are nearly out of time
      val placed = now - (if (i % 3 == 0) 0L else 4000L)
      val life = if (i % 7 == 0) 900L else TrapDef.get(trapTypes(i % trapTypes.length)).lifetimeMs.toLong
      client.getTraps.put(i, new Trap(i, if (i % 2 == 0) client.getLocalPlayerId else trapOwner,
        0.toByte, pos.getX, pos.getY, trapTypes(i % trapTypes.length), placed,
        placed + TrapDef.get(trapTypes(i % trapTypes.length)).armDelayMs, placed + life))
    }

    // Projectiles: cycle through every registered type so every renderer gets exercised, or
    // through only the ones named by --types=LIGHTNING,SOUL_BOLT,... so a change to a few
    // renderers isn't diluted across all 176 of them
    val named = ProjectileType.getClass.getDeclaredMethods
      .filter(m => m.getParameterCount == 0 && m.getReturnType == java.lang.Byte.TYPE)
      .map(m => m.getName -> m.invoke(ProjectileType).asInstanceOf[java.lang.Byte].byteValue()).toMap
    // --travelling leaves out the ground slams (speed 0, range 0), which go off at once in a match but
    // are never retired here: without it, a few seconds in, 120 of the 150 are slams (render/CLAUDE.md,
    // *The render bench's projectiles are mostly ground slams*). Off by default, like the rest.
    val travelling = args.contains("--travelling")
    // A name may say whose look it is (VORTEX_BOMB@Inferno): that character throws every one of it, so a
    // look of a type several characters throw can be measured alone
    val typeNames = argOf(args, "types").map(_.split(",").map(_.trim).filter(_.nonEmpty))
    val types = (typeNames match {
      case Some(list) => list.map { n =>
        val tn = n.takeWhile(_ != '@')
        named.getOrElse(tn, throw new IllegalArgumentException(s"no projectile type named $tn"))
      }
      case None => (0 until 256).map(_.toByte).filter(t => GLProjectileRenderers.getRenderer(t) != null).toArray
    }).filter(t => !travelling || (ProjectileDef.get(t).speedMultiplier > 0f && ProjectileDef.get(t).maxRange > 0))
    // Each type's thrower, where its name said one (-1: each of its throwers in turn)
    val typeWho: Array[Byte] = typeNames match {
      case Some(list) if !travelling => list.map { n =>
        val at = n.indexOf('@')
        if (at < 0) -1.toByte
        else {
          val who = n.substring(at + 1)
          CharacterDef.all.find(_.id.name.equalsIgnoreCase(who))
            .getOrElse(throw new IllegalArgumentException(s"no character named $who")).id.id
        }
      }
      case _ => Array.fill(types.length)(-1.toByte)
    }
    // --blasts=N keeps about N blasts going off round us, every character's in turn (each thrown
    // by its own character, so each is drawn as it is in a match). Off by default, like the rest.
    val blastTarget = argOf(args, "blasts").map(_.toInt).getOrElse(if (args.contains("--blasts")) 12 else 0)
    // --blasts-of=frag,tesla_fork keeps to those styles (by name, as the gallery's --blasts= takes them)
    val blastsOf: Set[String] = argOf(args, "blasts-of").map(_.split(",").map(_.trim.toLowerCase.replace('_', ' ')).toSet)
      .getOrElse(Set.empty)
    val blastRoster: Array[(Byte, Byte, Float)] = CharacterDef.all.flatMap { c =>
      Seq(c.primaryProjectileType, c.qAbility.projectileType, c.eAbility.projectileType).flatMap { t =>
        if (t >= -4 && t < 0) None
        else {
          val d = ProjectileDef.get(t)
          d.aoeOnHit.map(_.radius).orElse(d.explosionConfig.map(_.blastRadius)).orElse(d.aoeOnMaxRange.map(_.radius))
            .map(r => (c.id.id, t, r))
        }
      }
    }.distinct.filter { case (who, t, _) =>
      blastsOf.isEmpty || blastsOf.contains(GLBlastRenderers.name(GLBlastRenderers.styleOf(who, t)))
    }.toArray
    if (blastTarget > 0 && blastRoster.isEmpty) throw new IllegalArgumentException(s"no blast is named any of $blastsOf")
    var blastCursor = 0
    var nextBlastKey = 1L
    def blastNear(now: Long): Unit = {
      val (who, t, r) = blastRoster(blastCursor % blastRoster.length); blastCursor += 1
      val at = walkableNear(home.getX, home.getY, 9)
      client.blast(nextBlastKey, at.getX + rng.nextFloat() - 0.5f, at.getY + rng.nextFloat() - 0.5f,
        0xFF8899FF, r, t, who, trap = false)
      nextBlastKey += 1
    }

    // Each projectile thrown by a character who throws its type, each of them in turn, so a type
    // several characters throw is drawn as each one's (GLProjectileRenderers), as in a match
    val throwers: Map[Byte, Array[Byte]] = CharacterDef.all.flatMap { c =>
      Seq(c.primaryProjectileType, c.qAbility.projectileType, c.eAbility.projectileType).distinct.map(t => t -> c.id.id)
    }.groupBy(_._1).map { case (t, cs) => t -> cs.map(_._2).toArray }
    var nextProjId = 1
    var typeCursor = 0
    def spawnProjectile(): Unit = {
      val shooter = players(rng.nextInt(players.length))
      val sp = shooter.getPosition
      val ang = rng.nextDouble() * Math.PI * 2
      val t = types(typeCursor % types.length)
      val forced = typeWho(typeCursor % types.length)
      val who = if (forced != -1) forced
        else throwers.get(t).map(cs => cs((typeCursor / types.length) % cs.length)).getOrElse(-1.toByte)
      typeCursor += 1
      val p = new Projectile(nextProjId, shooter.getId, sp.getX + 0.5f, sp.getY + 0.5f,
        Math.cos(ang).toFloat, Math.sin(ang).toFloat, shooter.getColorRGB, rng.nextInt(100), t, who)
      client.getProjectiles.put(nextProjId, p)
      nextProjId += 1
    }
    (0 until nProjectiles).foreach(_ => spawnProjectile())

    def stepWorld(frame: Int): Unit = {
      val now = System.currentTimeMillis()
      // --effects: every other stunned player is knocked up (a Launch), again and again, a second
      // in the air and half a second down
      if (withEffects) {
        var i = 1
        while (i < players.length) {
          val p = players(i)
          if (i % 14 == 1 && now >= p.getAirborneUntil + 500) p.setAirborne(now, now + 1000)
          i += 7
        }
      }
      // Projectiles fly ~20 server ticks a second; retire and replace at max range
      val it = client.getProjectiles.values().iterator()
      var retired = 0
      while (it.hasNext) {
        val p = it.next()
        p.moveStep(0.33f)
        val pDef = ProjectileDef.get(p.projectileType)
        if (p.getDistanceTraveled > pDef.maxRange || p.isOutOfBounds(world)) {
          it.remove()
          retired += 1
          // Going off at the end of its range, as it does in a match
          if (pDef.isExplosive || pDef.aoeOnMaxRange.isDefined) {
            val r = Math.max(pDef.explosionConfig.map(_.blastRadius).getOrElse(0f), pDef.aoeOnMaxRange.map(_.radius).getOrElse(0f))
            val shooter = client.getPlayers.get(p.ownerId)
            client.blast(GameClient.blastKey(p.id, frame), p.getX, p.getY, p.colorRGB, r, p.projectileType,
              if (shooter != null) shooter.getCharacterId else -1, trap = false)
          }
        }
      }
      var i = 0
      while (i < retired) { spawnProjectile(); i += 1 }

      // Players step a cell every few frames and trade damage
      i = 0
      while (i < players.length) {
        val p = players(i)
        if ((frame + i) % 3 == 0) {
          val pos = p.getPosition
          val nx = pos.getX + rng.nextInt(3) - 1
          val ny = pos.getY + rng.nextInt(3) - 1
          if (world.isWalkable(nx, ny) && (if (onScreen) inView(nx, ny) else Math.abs(nx - home.getX) < 14 && Math.abs(ny - home.getY) < 14)) {
            if (nx != pos.getX || ny != pos.getY) p.setDirection(Direction.fromMovement(nx - pos.getX, ny - pos.getY))
            p.setPosition(new Position(nx, ny))
          }
        }
        if ((frame + i * 5) % 45 == 0) {
          val hp = p.getHealth - (5 + rng.nextInt(26))
          p.setHealth(if (hp <= 0) 100 else hp)
          if (withHits) {
            val a = rng.nextDouble() * Math.PI * 2
            val dx = Math.cos(a).toFloat; val dy = Math.sin(a).toFloat
            val pos = p.getPosition
            client.recordHit(p.getId, p.getColorRGB, pos.getX - 1.8f * dx, pos.getY - 1.8f * dy, dx, dy,
              ProjectileType.ARROW, now)
          }
        }
        i += 1
      }
      // Barriers turning as their holders aim, and stopping a shot every half second or so
      if (withBarriers) {
        i = 0
        while (i < players.length) {
          val p = players(i)
          if (p.hasBarrier) {
            p.setBarrierAngle(p.getBarrierAngle + 0.02f)
            if ((frame + i) % 30 == 0) {
              val a = p.getBarrierAngle
              val pos = p.getPosition
              client.recordBarrierImpact(p.getId, pos.getX + 2f * Math.cos(a).toFloat,
                pos.getY + 2f * Math.sin(a).toFloat, now)
            }
          }
          i += 1
        }
      }
      // Traps going off and being laid again, so the sprung-trap effects are in the frame too
      if (withTraps && frame % 20 == 0) {
        val id = (frame / 20) % Math.max(1, nTraps)
        val trap = client.getTraps.remove(id)
        if (trap != null) {
          client.getTrapEffects.put(id, Array(now, (trap.x * 1000).toLong, (trap.y * 1000).toLong,
            trap.trapType.toLong))
        }
        val pos = walkableNear(home.getX, home.getY, 11)
        val tType = trapTypes(id % trapTypes.length)
        client.getTraps.put(id, new Trap(id, if (id % 2 == 0) client.getLocalPlayerId else trapOwner,
          0.toByte, pos.getX, pos.getY, tType, now, now + TrapDef.get(tType).armDelayMs,
          now + TrapDef.get(tType).lifetimeMs))
      }

      // Shots stopping on the divider, so its flash is in the frame too
      if (withDivider && frame % 25 == 0) {
        val d = world.divider
        val along = home.getY + rng.nextInt(11) - 5
        client.recordDividerImpact(d.at.toFloat, along.toFloat, now)
      }

      // Our charge: begun again every 300 frames (it fills in 240), aimed a little further round each frame
      if (withAim) {
        if (frame % 300 == 0) { client.isCharging = false; client.startCharging() }
        val a = frame * 0.004
        client.setMouseWorldPosition(home.getX + 6 * Math.cos(a), home.getY + 6 * Math.sin(a))
      }
      // The attack we aim: pressed once and never let go or cast, aimed a little further round each frame
      held.foreach { case (_, slot) =>
        if (client.aimingSlot < 0) HeldAims.press(client, slot)
        val a = frame * 0.004
        client.setMouseWorldPosition(home.getX + 7 * Math.cos(a), home.getY + 7 * Math.sin(a))
      }

      // Blasts going off round us, one every so often so that about blastTarget are going at once
      if (blastTarget > 0 && frame % Math.max(1, 72 / blastTarget) == 0) blastNear(now)

      if (withDrunk) {
        if (frame % 40 == 0 && players.nonEmpty) players((frame / 40) % players.length).drunk.drankAt = now
        if (frame % 160 == 0) client.drunk.drankAt = now
      }

      if (withGold) {
        import com.gridgame.common.protocol.{GoldPacket, GoldSource}
        if (frame % 240 == 0)
          client.processPacket(GoldPacket.chest(frame + 1, 1, home.getX + 2, home.getY - 1, if ((frame / 240) % 2 == 0) 3 else 0))
        if (frame % 20 == 0) {
          import com.gridgame.client.game.Gold
          val id = frame / 20
          val fell = System.currentTimeMillis()
          client.goldPiles.put(id, new Gold.Pile(id, home.getX + rng.nextInt(13) - 6, home.getY + rng.nextInt(13) - 6,
            if (id % 5 == 4) 420 else 7 + rng.nextInt(28), fell))
          // The one that fell four seconds ago is ours: straight onto the client's logs, as its packet
          // thread writes them (a PURSE would be heard too)
          val old = client.goldPiles.remove(id - 12)
          if (old != null) {
            goldHad += old.amount
            client.gold = goldHad
            client.goldGone.add(old.amount, Gold.TakenByUs, old.x, old.y, fell)
            client.goldLog.add(old.amount, GoldSource.GROUND, old.x, old.y, fell)
          }
        }
      }
      if (withKills && frame % 70 == 0) {
        val a = players(rng.nextInt(players.length)); val b = players(rng.nextInt(players.length))
        val ours = (frame / 70) % 2 == 0
        val victim = CharacterDef.get(b.getCharacterId).displayName
        client.killFeed.add(new com.gridgame.client.game.KillFeedEntry(now,
          if (ours) "You" else CharacterDef.get(a.getCharacterId).displayName, victim,
          if (ours) client.selectedCharacterId else a.getCharacterId, b.getCharacterId, 0, 0, ours, false))
        while (client.killFeed.size > 5) client.killFeed.remove(0)
        if (ours) {
          val run = if (client.killStreak >= 4) 1 else client.killStreak + 1
          client.killStreak = run
          client.killCount += 1
          client.lastKill = new com.gridgame.client.game.KillMoment(now, run, victim, b.getCharacterId, false)
        }
      }
      // A death and a teleport somewhere every couple of seconds
      if (frame % 120 == 0) {
        val p = players(rng.nextInt(players.length)); val pos = p.getPosition
        client.getDeathAnimations.put(UUID.randomUUID(), Array(now, pos.getX.toLong, pos.getY.toLong,
          p.getColorRGB.toLong, p.getCharacterId.toLong))
      }
      if (frame % 90 == 45) {
        val p = players(rng.nextInt(players.length)); val pos = p.getPosition
        val to = walkableNear(pos.getX, pos.getY, 5)
        client.getTeleportAnimations.put(p.getId, Array(now, pos.getX.toLong, pos.getY.toLong,
          to.getX.toLong, to.getY.toLong, p.getColorRGB.toLong))
      }
    }

    val threads = ManagementFactory.getThreadMXBean.asInstanceOf[com.sun.management.ThreadMXBean]
    val gcs = ManagementFactory.getGarbageCollectorMXBeans.asScala.toSeq
    def gcCount = gcs.map(_.getCollectionCount).sum
    def gcMs = gcs.map(_.getCollectionTime).sum

    // --nofinish leaves out the glFinish that times the frame's end, as a match's window draws
    val finishGpu = !args.contains("--nofinish")
    // The GPU's own time on each frame: a timer query round the whole of it, read back eight frames on
    // so nothing waits for it. Not while the GPU profiler has queries of its own open, and not with
    // --nofinish: a query still open makes the swap wait for the GPU as a glFinish would (0.4 ms a swap
    // became 11), which is the very thing --nofinish is there to leave out
    val tq = new Array[Int](8)
    val tqOn = finishGpu && !GpuProfiler.enabled
    var tqMade = false
    val gpuQ = new Array[Long](frames); var gpuQN = 0
    val cpuNs = new Array[Long](frames)
    val gpuNs = new Array[Long](frames)
    val threadCpuNs = new Array[Long](frames)
    var alloc0 = 0L; var gc0 = 0L; var gcMs0 = 0L; var wall0 = 0L
    var frame = 0
    var lastNs = 0L
    var historyNs = 0L
    var historyMaxNs = 0L
    val swapNs = new Array[Long](frames)
    var swapAfterCaptureNs = 0L; var swapAfterCaptureMaxNs = 0L; var swapsAfterCapture = 0

    // Same loop shape as MatchWindow.open
    val loop: AnimationTimer = new AnimationTimer {
      override def handle(now: Long): Unit = {
        glfwPollEvents()
        if (window.shouldClose) { finish(frame - warmup); return }
        stepWorld(frame)
        val dt = if (lastNs == 0L) 1.0 / 60 else Math.min((now - lastNs) / 1e9, 0.05)
        lastNs = now
        if (frame == warmup) {
          alloc0 = threads.getCurrentThreadAllocatedBytes
          gc0 = gcCount; gcMs0 = gcMs; wall0 = System.nanoTime()
        }
        if (tqOn) {
          import org.lwjgl.opengl.GL15._; import org.lwjgl.opengl.GL33._
          if (!tqMade) { var i = 0; while (i < tq.length) { tq(i) = glGenQueries(); i += 1 }; tqMade = true }
          val slot = frame % tq.length
          if (frame - tq.length >= warmup && gpuQN < gpuQ.length) { gpuQ(gpuQN) = glGetQueryObjecti64(tq(slot), GL_QUERY_RESULT); gpuQN += 1 }
          glBeginQuery(GL_TIME_ELAPSED, tq(slot))
        }
        val c0 = threads.getCurrentThreadCpuTime
        val t0 = System.nanoTime()
        history.foreach(_.beginFrame())
        renderer.render(dt, window.fbWidth, window.fbHeight, window.width, window.height)
        // and the pointer over it, as MatchWindow draws it: circling the middle of the screen
        val turn = frame * 0.02
        renderer.drawCursor(window.width * (0.5 + 0.25 * Math.cos(turn)), window.height * (0.5 + 0.25 * Math.sin(turn)),
          window.fbWidth, window.width, window.height)
        var captured = false
        history.foreach { h =>
          val h0 = System.nanoTime()
          val before = h.captures
          h.capture(window.fbWidth, window.fbHeight, h0)
          captured = h.captures != before
          val took = System.nanoTime() - h0
          if (frame >= warmup) { historyNs += took; historyMaxNs = Math.max(historyMaxNs, took) }
        }
        val t1 = System.nanoTime()
        val c1 = threads.getCurrentThreadCpuTime
        if (tqOn) org.lwjgl.opengl.GL15.glEndQuery(org.lwjgl.opengl.GL33.GL_TIME_ELAPSED)
        if (finishGpu) glFinish()
        val t2 = System.nanoTime()
        val idx = frame - warmup
        if (idx >= 0) { cpuNs(idx) = t1 - t0; gpuNs(idx) = t2 - t0; threadCpuNs(idx) = c1 - c0 }
        if (idx == frames - 1) screenshot.foreach(path => saveFrame(path, window.fbWidth, window.fbHeight))
        val s0 = System.nanoTime()
        window.swapBuffers()
        // The swap is timed apart: a match's window counts it in a frame's making, and after a capture
        // for the history it is the swap that would wait, if anything does
        if (idx >= 0) {
          val took = System.nanoTime() - s0
          swapNs(idx) = took
          if (captured) { swapAfterCaptureNs += took; swapAfterCaptureMaxNs = Math.max(swapAfterCaptureMaxNs, took); swapsAfterCapture += 1 }
        }
        frame += 1
        if (frame - warmup >= frames) finish(frames)
      }

      private def finish(n0: Int): Unit = {
        stop()
        val n = Math.max(1, n0)
        val wallMs = (System.nanoTime() - wall0) / 1e6
        val allocPerFrame = (threads.getCurrentThreadAllocatedBytes - alloc0).toDouble / n
        def pct(a: Array[Long], p: Double): Double = {
          val s = a.take(n).sorted
          s(Math.min(n - 1, (n * p).toInt)) / 1e6
        }
        def mean(a: Array[Long]): Double = a.take(n).sum / 1e6 / n
        val gcN = gcCount - gc0; val gcT = gcMs - gcMs0
        val fp = RenderBench.footprint()
        System.gc(); System.gc()
        val heap = ManagementFactory.getMemoryMXBean.getHeapMemoryUsage
        println(f"render bench: ${window.fbWidth}x${window.fbHeight} fb (${window.width}x${window.height} window), " +
          f"quality ${RenderQuality.tierName}, $nPlayers players, ${client.getProjectiles.size} projectiles${if (travelling) " (travelling)" else ""}, " +
          f"${if (withEffects) "status effects, " else ""}${if (withBarriers) "barriers, " else ""}" +
          f"${if (withTraps) s"$nTraps traps, " else ""}${if (blastTarget > 0) s"~$blastTarget blasts, " else ""}" +
          f"${if (withAim) "aiming, " else ""}${if (withHits) "hits, " else ""}${held.fold("")(h => s"holding ${CharacterDef.get(h._1).displayName}'s attack, ")}" +
          f"${if (history.isDefined) "history kept, " else ""}$n frames")
        println(f"  frame build (wall):  mean ${mean(cpuNs)}%.2f ms, p50 ${pct(cpuNs, 0.5)}%.2f, p99 ${pct(cpuNs, 0.99)}%.2f, max ${pct(cpuNs, 1.0)}%.2f")
        println(f"  frame build (CPU):   mean ${mean(threadCpuNs)}%.2f ms, p50 ${pct(threadCpuNs, 0.5)}%.2f, p99 ${pct(threadCpuNs, 0.99)}%.2f  (render thread CPU time)")
        println(f"  frame done (GPU):    mean ${mean(gpuNs)}%.2f ms, p50 ${pct(gpuNs, 0.5)}%.2f, p99 ${pct(gpuNs, 0.99)}%.2f, max ${pct(gpuNs, 1.0)}%.2f")
        println(f"  swap (wall):         mean ${mean(swapNs)}%.2f ms, p50 ${pct(swapNs, 0.5)}%.2f, p99 ${pct(swapNs, 0.99)}%.2f, max ${pct(swapNs, 1.0)}%.2f")
        println(f"  wall:                ${wallMs / n}%.2f ms/frame (includes vsync)")
        if (gpuQN > 0) {
          val q = gpuQ.take(gpuQN).sorted
          println(f"  GPU's own time:      mean ${q.sum / 1e6 / gpuQN}%.2f ms, p50 ${q(gpuQN / 2) / 1e6}%.2f, p99 ${q((gpuQN * 0.99).toInt) / 1e6}%.2f, max ${q.last / 1e6}%.2f  (a timer query round the frame)")
        }
        println(f"  allocated:           ${allocPerFrame / 1024}%.1f KB/frame on the render thread (${allocPerFrame * 60 / 1048576}%.1f MB/s at 60 fps)")
        println(f"  GC:                  $gcN collections, $gcT ms total during the run")
        println(f"  heap:                ${heap.getUsed / 1048576.0}%.1f MB live after GC, ${heap.getCommitted / 1048576.0}%.1f MB committed" +
          ahead.map(w => s" (two maps in hand: ${w.name} held ready, ${w.width}x${w.height})").getOrElse(""))
        println(s"  $fp")
        if (GpuProfiler.enabled) println(GpuProfiler.report())
        history.foreach { h =>
          val kept = h.frames
          println(f"  history:             ${kept.size} frames kept (${kept.map(_.jpeg.length.toLong).sum / 1024} KB), ${h.skipped} skipped; " +
            f"capture ${historyNs / 1e3 / n}%.1f us a frame on average, ${historyMaxNs / 1e3}%.0f us at most; " +
            f"the swap after a capture ${swapAfterCaptureNs / 1e6 / Math.max(1, swapsAfterCapture)}%.2f ms on average, ${swapAfterCaptureMaxNs / 1e6}%.2f at most ($swapsAfterCapture)")
          // --history-out=dir: the frames kept, as JPEGs, to look at
          historyOut.foreach { dir =>
            val d = java.nio.file.Paths.get(dir)
            java.nio.file.Files.createDirectories(d)
            kept.zipWithIndex.foreach { case (f, i) => java.nio.file.Files.write(d.resolve(f"history-$i%03d.jpg"), f.jpeg) }
            println(s"  history written to $d")
          }
          h.dispose()
        }
        renderer.dispose()
        window.destroy()
        GLFWManager.terminate()
        Platform.exit()
        System.exit(0)
      }
    }
    loop.start()
  }
}
