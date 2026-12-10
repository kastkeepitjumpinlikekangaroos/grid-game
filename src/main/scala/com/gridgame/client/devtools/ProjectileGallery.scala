package com.gridgame.client.devtools

import com.gridgame.common.model.{CharacterDef, Projectile, ProjectileDef, ProjectileType, TrapDef, TrapType}
import org.lwjgl.BufferUtils
import org.lwjgl.glfw.GLFW._
import org.lwjgl.opengl.GL
import org.lwjgl.opengl.GL11._
import org.lwjgl.opengl.GL30._
import org.lwjgl.system.MemoryUtil.NULL

import java.awt.image.BufferedImage
import java.io.File
import java.util.UUID
import javax.imageio.ImageIO
import com.gridgame.client.gl.{DrawStream, GLFWManager, Matrix4, PostProcessor, ShaderProgram, ShapeBatch}
import com.gridgame.client.render.blasts.GLBlastRenderers
import com.gridgame.client.render.projectiles.GLProjectileRenderers

/**
 * Dev tool: renders every registered projectile type into a contact sheet PNG so the
 * whole roster can be eyeballed side by side. Not shipped — run with
 *
 *   bazel run //src/main/scala/com/gridgame/client:projectile_gallery -- out/dir
 *
 * Each cell draws one projectile over three terrain bands (dark stone, grass, sand),
 * because a projectile that reads well on one ground can vanish on another. Frames are
 * emitted at several animation ticks so motion-driven shapes can be judged too.
 *
 *   ... -- out/dir --focus=LIGHTNING,SOUL_BOLT,SONIC_WAVE@Musician
 *
 * writes focus_<NAME>.png instead: one sheet per type, four headings across and four moments
 * down, which is the loop for anything drawn along or behind its flight path (tails, tethers,
 * a bolt's channel) — the contact sheets only ever fly one way.
 *
 * A type several characters throw is drawn as each one's (GLProjectileRenderers.getRenderer with
 * the thrower). The sheets draw every type's own look, then every character's own look for a type
 * it throws, named TYPE@Character (in index.txt too, and for --focus=).
 *
 *   ... -- out/dir --blasts
 *   ... -- out/dir --blasts=WAIL,SEISMIC
 *
 * writes blasts_NN.png instead: every blast (GLBlastRenderers) a row, at five moments of its life
 * across, at its real size over four grounds (dark stone, grass, sand, snow), with a stand-in player
 * in the middle of it so what lies under them and what goes over them can be told apart.
 * blasts_NN.txt names each row: the style, who sets it off, and its radius.
 *
 *   ... -- out/dir --blasts --cover
 *
 * writes cover.txt instead: how much of a player each blast's air layer hides, the share of seven
 * stand-ins' pixels the layer changes, at forty moments of its life and with two seeds (its mean, its most,
 * and each moment's), to hold a redrawn blast to hiding a player no more than the old one did.
 */
object ProjectileGallery {

  // The renderer draws in the game's virtual (pre-zoom) space: the scene projection
  // covers windowWidth / CAMERA_ZOOM units, so a shape authored at N units lands on
  // screen at N * 1.6 px. The sheet reproduces that, or every judgement about size and
  // legibility would be made at 62% of the size the player actually sees.
  private val Zoom = 1.6f
  private val CellW = 240   // virtual units
  private val CellH = 165
  private val Cols = 4
  private val Rows = 4
  private val PerPage = Cols * Rows
  private val W = Math.round(CellW * Cols * Zoom)
  private val H = Math.round(CellH * Rows * Zoom)

  /** All (name, id) pairs declared on ProjectileType, in declaration (id) order. */
  private def allTypes: Seq[(String, Byte)] = {
    val m = ProjectileType.getClass.getDeclaredMethods
      .filter(mm => mm.getParameterCount == 0 && mm.getReturnType == java.lang.Byte.TYPE)
      .map(mm => (mm.getName, mm.invoke(ProjectileType).asInstanceOf[java.lang.Byte].byteValue()))
    m.sortBy { case (_, id) => id & 0xFF }.toSeq
  }

  /** One look to draw: a type, and who throws it (-1: the type's own look, as for a thrower nobody
    * knows). */
  private final case class Look(name: String, id: Byte, who: Byte)

  /** Every type's own look, then every character's own look for a type it throws, where it has one
    * other than the type's: TYPE@Character. */
  private def allLooks(types: Seq[(String, Byte)]): Seq[Look] = {
    val nameOf = types.map { case (n, id) => id -> n }.toMap
    val theirs = CharacterDef.all.flatMap { c =>
      Seq(c.primaryProjectileType, c.qAbility.projectileType, c.eAbility.projectileType).distinct
        .filter { t =>
          val r = GLProjectileRenderers.getRenderer(c.id.id, t)
          !(t >= -4 && t < 0) && r != null && (r ne GLProjectileRenderers.getRenderer(t))
        }
        .map(t => Look(s"${nameOf(t)}@${c.displayName}", t, c.id.id))
    }
    types.map { case (n, id) => Look(n, id, -1) } ++ theirs
  }

  def main(args: Array[String]): Unit = {
    val outDir = new File(if (args.nonEmpty) args(0) else "gallery")
    outDir.mkdirs()

    GLFWManager.ensureInitialized()
    glfwDefaultWindowHints()
    glfwWindowHint(GLFW_CONTEXT_VERSION_MAJOR, 3)
    glfwWindowHint(GLFW_CONTEXT_VERSION_MINOR, 3)
    glfwWindowHint(GLFW_OPENGL_PROFILE, GLFW_OPENGL_CORE_PROFILE)
    glfwWindowHint(GLFW_OPENGL_FORWARD_COMPAT, GLFW_TRUE)
    glfwWindowHint(GLFW_VISIBLE, GLFW_FALSE)
    val win = glfwCreateWindow(W, H, "gallery", NULL, NULL)
    if (win == NULL) throw new RuntimeException("no window")
    glfwMakeContextCurrent(win)
    GL.createCapabilities()
    glDisable(GL_DEPTH_TEST)

    val sb = new ShapeBatch(new DrawStream(new ShaderProgram(DrawStream.VERT, DrawStream.FRAG)))
    // The scene target's pixels per unit, as GLGameRenderer sets it: ovals take their segment
    // counts from it, and left at 1 every curve in the sheet was cruder than in the game
    sb.pixelsPerUnit = Zoom
    val post = new PostProcessor(W, H)
    post.bloomThreshold = 0.80f
    post.bloomStrength = 0.22f
    post.vignetteStrength = 0f

    val types = allTypes
    val looks = allLooks(types)

    val compass = args.find(_.startsWith("--compass="))
    val launchArg = args.find(_.startsWith("--launch="))
    args.find(_.startsWith("--focus=")).orElse(compass).orElse(launchArg).foreach { a =>
      val named = a.substring(a.indexOf('=') + 1).split(",").map(_.trim).filter(_.nonEmpty)
      val chosen: Seq[Look] =
        if (named.sameElements(Array("ALL"))) looks
        else named.toSeq.flatMap { n =>
          val l = looks.find(_.name.equalsIgnoreCase(n))
          if (l.isEmpty) System.err.println(s"no projectile type or look named $n")
          l
        }
      chosen.foreach { look =>
        renderFocus(sb, post, look, compass.isDefined, launchArg.isDefined)
        val file = (if (compass.isDefined) "compass_" else if (launchArg.isDefined) "launch_" else "focus_") +
          look.name.replace(' ', '_') + ".png"
        ImageIO.write(readback(), "png", new File(outDir, file))
      }
      println(s"wrote focus sheets to ${outDir.getAbsolutePath}")
      glfwDestroyWindow(win)
      glfwTerminate()
      return
    }
    args.find(a => a == "--blasts" || a.startsWith("--blasts=")).foreach { a =>
      val only = if (a.startsWith("--blasts=")) a.substring("--blasts=".length).split(",").map(_.trim.toLowerCase).toSet
                 else Set.empty[String]
      if (args.contains("--cover")) renderCover(sb, post, outDir, only)
      else renderBlasts(sb, post, outDir, only)
      println(s"wrote blast sheets to ${outDir.getAbsolutePath}")
      glfwDestroyWindow(win)
      glfwTerminate()
      return
    }
    val pages = (looks.size + PerPage - 1) / PerPage
    val ticks = Seq(0, 9, 18, 27)

    if (args.length > 1 && args(1) == "--bench") {
      // Cost of one screen's worth of projectiles, so an art change can be checked
      // against the frame budget rather than guessed at.
      val slice = looks.slice(0, PerPage)
      var w = 0; while (w < 40) { renderPage(sb, post, slice, w); w += 1 }
      org.lwjgl.opengl.GL11.glFinish()
      val t0 = System.nanoTime()
      var i2 = 0; while (i2 < 200) { renderPage(sb, post, slice, i2); i2 += 1 }
      org.lwjgl.opengl.GL11.glFinish()
      val full = (System.nanoTime() - t0) / 200.0 / 1e6
      val empty = Seq.empty[Look]
      var w2 = 0; while (w2 < 40) { renderPage(sb, post, empty, w2); w2 += 1 }
      org.lwjgl.opengl.GL11.glFinish()
      val t1 = System.nanoTime()
      var i3 = 0; while (i3 < 200) { renderPage(sb, post, empty, i3); i3 += 1 }
      org.lwjgl.opengl.GL11.glFinish()
      val base = (System.nanoTime() - t1) / 200.0 / 1e6
      println(f"bench: $full%.3f ms/frame total, $base%.3f ms baseline (ground+post) => $PerPage%d projectiles cost ${full - base}%.3f ms at ${W}x$H")
    }

    val index = new StringBuilder
    for (page <- 0 until pages) {
      val slice = looks.slice(page * PerPage, (page + 1) * PerPage)
      slice.zipWithIndex.foreach { case (look, i) =>
        index.append(s"$page ${i / Cols} ${i % Cols} ${look.name} ${look.id & 0xFF}\n")
      }
      for (t <- ticks) {
        renderPage(sb, post, slice, t)
        val img = readback()
        ImageIO.write(img, "png", new File(outDir, f"page${page}%02d_t${t}%02d.png"))
      }
    }
    java.nio.file.Files.write(new File(outDir, "index.txt").toPath, index.toString.getBytes("UTF-8"))
    renderImpacts(sb, post, types, outDir)
    renderFlyers(sb, post, types, outDir)
    println(s"wrote ${pages * ticks.size} sheets for ${types.size} types and ${looks.size - types.size} " +
      s"characters' own looks to ${outDir.getAbsolutePath}")
    glfwDestroyWindow(win)
    glfwTerminate()
  }

  private def renderPage(sb: ShapeBatch, post: PostProcessor,
                         slice: Seq[Look], tick: Int): Unit = {
    post.animationTime = tick * 0.016f
    post.beginScene()
    val proj = Matrix4.orthographic(0f, W / Zoom, H / Zoom, 0f)
    sb.begin(proj)

    // Ground: real isometric tile diamonds (40x20 virtual units, as in game) in three
    // bands — dark stone, grass, sand — because a projectile that reads on one ground
    // can disappear on another.
    var i = 0
    while (i < slice.size) {
      val cx = (i % Cols) * CellW
      val cy = (i / Cols) * CellH
      drawGround(sb, cx.toFloat, cy.toFloat)
      i += 1
    }

    i = 0
    while (i < slice.size) {
      val look = slice(i)
      val cx = (i % Cols) * CellW
      val cy = (i / Cols) * CellH
      // Origin sits right-of-centre: every projectile's head is at its hitbox and
      // trails, tethers and wakes stream out BEHIND it (leftward here), so that is where
      // the room is needed.
      val sx = cx + CellW * 0.62f
      val sy = cy + CellH * 0.55f
      val p = makeProjectile(look.id, i, look.who)
      val r = GLProjectileRenderers.getRenderer(look.who, look.id)
      GLProjectileRenderers.draw(p, sx, sy, sb, tick, 0.55f, 0.7f, 0.95f)
      i += 1
    }
    sb.end()
    post.endScene(W, H)
  }

  // Screen-cardinal headings in world space (right, left, up, down on screen), and how far the
  // projectile has flown down each row of a focus sheet, with the tick it is drawn at
  private val FocusHeadings = Array((0.7071f, -0.7071f), (-0.7071f, 0.7071f), (-0.7071f, -0.7071f), (0.7071f, 0.7071f))
  private val FocusFlown = Array(1.5f, 3f, 4.5f, 6f)
  private val FocusTicks = Array(0, 7, 14, 21)

  /** The world heading that flies at `k` sixteenths of a turn on screen, clockwise from right. */
  private def compassHeading(k: Int): (Float, Float) = {
    val th = k * Math.PI / 8
    val c = Math.cos(th); val s = Math.sin(th)
    val wx = c / 20 + s / 10; val wy = s / 10 - c / 20
    val l = Math.hypot(wx, wy)
    ((wx / l).toFloat, (wy / l).toFloat)
  }

  /**
   * `--launch=` is a launch: two headings, eight cells each, the projectile a third of a cell further
   * in each, from the moment it is thrown.
   *
   * `--compass=` is the same sheet with sixteen headings instead, a sixteenth of a turn apart on
   * screen, clockwise from right, all at one distance: the diagonals, where a tail meant to curl
   * "up" or a head meant to mirror at "left" changes its mind. `ALL` for either names every look.
   *
   * One type four ways: columns fly right, left, up and down the screen, rows have flown further
   * at later ticks. Each cell is clipped to itself, since a tail or a tether can run further
   * than a cell, and the head is set off toward where it is heading so what trails it has room.
   */
  private def renderFocus(sb: ShapeBatch, post: PostProcessor, look: Look, compass: Boolean = false,
                          launch: Boolean = false): Unit = {
    val id = look.id
    post.animationTime = 0f
    post.beginScene()
    sb.begin(Matrix4.orthographic(0f, W / Zoom, H / Zoom, 0f))
    var cell = 0
    while (cell < PerPage) {
      drawGround(sb, ((cell % Cols) * CellW).toFloat, ((cell / Cols) * CellH).toFloat)
      cell += 1
    }
    sb.flush()
    glEnable(GL_SCISSOR_TEST)
    var row = 0
    while (row < Rows) {
      var col = 0
      while (col < Cols) {
        val cell0 = row * Cols + col
        val hx0 = if (cell0 / 8 == 0) 1f else -1f; val hy0 = if (cell0 / 8 == 0) 0.4f else -0.4f
        // A launch: one heading, a sixth of a cell further each cell, a tick later
        val (hx, hy) = if (compass) compassHeading(cell0) else if (launch) compassHeading(1 + 6 * (cell0 / 8)) else FocusHeadings(col)
        val p = new Projectile(row * 11 + col * 3 + 5, UUID.randomUUID(), 10f, 10f, hx, hy, 0x88AAFF, 0, id, look.who)
        var guard = 0
        // Half way along a short one: past 85% of its range a projectile is burning out
        val flown = if (launch) 0.02f + (cell0 % 8) * 0.34f
          else if (compass) Math.min(3f, ProjectileDef.get(id).effectiveMaxRange(0) * 0.5f) else FocusFlown(row)
        while (p.getDistanceTraveled < flown && guard < 400) { p.moveStep(if (launch) 0.02f else 0.25f); guard += 1 }
        // Head set off from the middle toward its heading, by half the screen length it has flown
        val fx = (p.getX - 10f) - (p.getY - 10f); val fy = (p.getX - 10f) + (p.getY - 10f)
        // (A launch at its true screen length, from a start set back the other way, so what it leaves
        // where it was thrown from stays put)
        val sx = col * CellW + CellW * 0.5f + (if (launch) fx * 20f - hx0 * 34f else fx * 10f)
        val sy = row * CellH + CellH * 0.55f + (if (launch) fy * 10f - hy0 * 17f else fy * 5f)
        glScissor(Math.round(col * CellW * Zoom), Math.round(H - (row + 1) * CellH * Zoom),
          Math.round(CellW * Zoom), Math.round(CellH * Zoom))
        val r = GLProjectileRenderers.getRenderer(look.who, id)
        GLProjectileRenderers.draw(p, sx, sy, sb, if (launch) cell0 else FocusTicks(row), 0.55f, 0.7f, 0.95f)
        sb.flush()
        col += 1
      }
      row += 1
    }
    glDisable(GL_SCISSOR_TEST)
    sb.end()
    post.endScene(W, H)
  }

  /** One cell of ground: iso diamonds banded dark / grass / sand, plus a player-sized
   *  reference box so the projectile's scale against a character is obvious. */
  private def drawGround(sb: ShapeBatch, ox: Float, oy: Float): Unit = {
    sb.fillRect(ox, oy, CellW.toFloat, CellH.toFloat, 0.30f, 0.42f, 0.26f, 1f)
    val hw = 20f; val hh = 10f
    var row = -2
    while (row < 14) {
      var col = -6
      while (col < 12) {
        val dx = ox + (col - row) * hw + CellW * 0.5f
        val dy = oy + (col + row) * hh - CellH * 0.15f
        if (dx > ox - hw && dx < ox + CellW + hw && dy > oy - hh && dy < oy + CellH + hh) {
          val band = ((dy - oy) / (CellH / 3f)).toInt
          val (r, g, b) = band match {
            case 0 => (0.17f, 0.19f, 0.23f)
            case 1 => (0.29f, 0.45f, 0.27f)
            case _ => (0.74f, 0.66f, 0.48f)
          }
          val v = if (((row + col) & 1) == 0) 1f else 0.92f
          val xs = Array(dx, dx + hw, dx, dx - hw)
          val ys = Array(dy - hh, dy, dy + hh, dy)
          sb.fillPolygon(xs, ys, r * v, g * v, b * v, 1f)
        }
        col += 1
      }
      row += 1
    }
    // 48-unit player footprint marker (PLAYER_DISPLAY_SIZE_PX) for scale
    sb.strokeRect(ox + 6f, oy + CellH - 54f, 48f, 48f, 1f, 1f, 1f, 1f, 0.18f)
  }

  /**
   * Terrain impact sheet: each row is one projectile running into a wall block and being
   * absorbed, each column a later moment of the fade (t = 0.05, 0.3, 0.55, 0.8). Written
   * as impacts_NN.png next to the pages.
   */
  private def renderImpacts(sb: ShapeBatch, post: PostProcessor, types: Seq[(String, Byte)], outDir: File): Unit = {
    val picks = Seq("NORMAL", "FIREBALL", "ARROW", "LASER", "AXE", "FROST_SHARD", "GRENADE", "BULLET")
    val byName = types.toMap
    val ts = Array(0.05f, 0.3f, 0.55f, 0.8f)
    val wall = com.gridgame.common.model.Tile.Wall.color
    picks.grouped(Rows).zipWithIndex.foreach { case (group, sheet) =>
      post.beginScene()
      sb.begin(Matrix4.orthographic(0f, W / Zoom, H / Zoom, 0f))
      var row = 0
      while (row < group.size) {
        var col = 0
        while (col < Cols) {
          val cx = col * CellW; val cy = row * CellH
          drawGround(sb, cx.toFloat, cy.toFloat)
          // Impact point on the wall's up-left face; the wall's own diamond is half a tile on
          val ix = cx + CellW * 0.5f; val iy = cy + CellH * 0.55f
          val wx = ix + 10f; val wy = iy + 5f
          drawWallBlock(sb, wx, wy, 18f)
          val p = makeProjectile(byName(group(row)), row * 7 + col)
          GLProjectileRenderers.drawAbsorbed(p, ix, iy, sb, 9, ts(col), hitTerrain = true, wall, 0.55f, 0.7f, 0.95f)
          col += 1
        }
        row += 1
      }
      sb.end()
      post.endScene(W, H)
      ImageIO.write(readback(), "png", new File(outDir, f"impacts_$sheet%02d.png"))
      val idx = new StringBuilder
      group.zipWithIndex.foreach { case (n, r) => idx.append(s"$r $n\n") }
      java.nio.file.Files.write(new File(outDir, f"impacts_$sheet%02d.txt").toPath, idx.toString.getBytes("UTF-8"))
    }
  }

  /**
   * Flight sheet: each row is one wall-passing projectile crossing a wall block, each column
   * a point along the crossing — before it, over its near half, over its far half, past it.
   * Mirrors the game's order: the block, then the shadow on whatever surface is under the
   * projectile, then the projectile itself lifted by GLProjectileRenderers.flyLift.
   * Written as flyers_00.png.
   */
  private def renderFlyers(sb: ShapeBatch, post: PostProcessor, types: Seq[(String, Byte)], outDir: File): Unit = {
    val picks = Seq("SOUL_BOLT", "LIGHTNING", "SONIC_WAVE", "RAILGUN")
    val byName = types.toMap
    val offs = Array(-1.3f, -0.25f, 0.25f, 1.3f)
    val e = 18f
    post.beginScene()
    sb.begin(Matrix4.orthographic(0f, W / Zoom, H / Zoom, 0f))
    var row = 0
    while (row < picks.size) {
      var col = 0
      while (col < Cols) {
        val cx = col * CellW; val cy = row * CellH
        drawGround(sb, cx.toFloat, cy.toFloat)
        val bx = cx + CellW * 0.5f; val by = cy + CellH * 0.62f
        drawWallBlock(sb, bx, by, e)
        val k = offs(col)
        val sx = bx + k * 20f; val sy = by + k * 10f
        val p = makeProjectile(byName(picks(row)), row * 5 + col)
        val lift = GLProjectileRenderers.flyLift(p, 9)
        val groundY = if (Math.abs(k) < 0.5f) sy - e else sy
        GLProjectileRenderers.drawFlightShadow(p, sx, groundY, sb, 9, lift)
        GLProjectileRenderers.draw(p, sx, sy - lift, sb, 9, 0.55f, 0.7f, 0.95f)
        col += 1
      }
      row += 1
    }
    sb.end()
    post.endScene(W, H)
    ImageIO.write(readback(), "png", new File(outDir, "flyers_00.png"))
  }

  /** A wall-coloured elevated block, `e` tall, whose ground diamond is centred on (wx, wy). */
  private def drawWallBlock(sb: ShapeBatch, wx: Float, wy: Float, e: Float): Unit = {
    val wall = com.gridgame.common.model.Tile.Wall.color
    val wr = ((wall >> 16) & 0xFF) / 255f; val wg = ((wall >> 8) & 0xFF) / 255f; val wb = (wall & 0xFF) / 255f
    _polyXs(0) = wx - 20f; _polyYs(0) = wy - e
    _polyXs(1) = wx; _polyYs(1) = wy - 10f - e
    _polyXs(2) = wx + 20f; _polyYs(2) = wy - e
    _polyXs(3) = wx + 20f; _polyYs(3) = wy
    _polyXs(4) = wx; _polyYs(4) = wy + 10f
    _polyXs(5) = wx - 20f; _polyYs(5) = wy
    sb.fillPolygon(_polyXs, _polyYs, 6, wr * 0.7f, wg * 0.7f, wb * 0.7f, 1f)
    _polyXs(0) = wx - 20f; _polyYs(0) = wy - e
    _polyXs(1) = wx; _polyYs(1) = wy - 10f - e
    _polyXs(2) = wx + 20f; _polyYs(2) = wy - e
    _polyXs(3) = wx; _polyYs(3) = wy + 10f - e
    sb.fillPolygon(_polyXs, _polyYs, 4, wr * 1.15f, wg * 1.15f, wb * 1.15f, 1f)
  }

  private val _polyXs = new Array[Float](8)
  private val _polyYs = new Array[Float](8)

  /** A projectile travelling right-and-down (screen-right in the isometric projection). */
  private def makeProjectile(id: Byte, seed: Int, who: Byte = -1): Projectile = {
    val p = new Projectile(seed * 7 + 3, UUID.randomUUID(), 10f, 10f, 1f, 0f, 0x88AAFF, 0, id, who)
    // A third of the way into this type's own range, not a fixed six steps. Six steps put
    // every short-range projectile — a talon, a fang, a punch fly 2-3 cells — past
    // its end of range, so the cell showed it dissipating at 30% alpha and 130% scale,
    // which is not a state a player ever aims at. Lifetime-driven visuals still show.
    val target = ProjectileDef.get(id).effectiveMaxRange(0) * 0.35
    var guard = 0
    while (p.getDistanceTraveled < target && guard < 64) { p.moveStep(1f); guard += 1 }
    p
  }

  // ── Blasts ──

  private case class BlastEntry(style: Int, radius: Float, who: String)

  /** Every blast the roster sets off, with who sets it off and at what radius, plus the ones no
    * character throws (a mine's, the frost trap's, the generic). */
  private def blastCatalogue: Seq[BlastEntry] = {
    val found = scala.collection.mutable.LinkedHashMap[Int, (Float, List[String])]()
    CharacterDef.all.foreach { c =>
      Seq("P" -> c.primaryProjectileType, "Q" -> c.qAbility.projectileType, "E" -> c.eAbility.projectileType).foreach {
        case (slot, t) =>
          if (!(t >= -4 && t < 0)) {
            val d = ProjectileDef.get(t)
            val r = d.aoeOnHit.map(_.radius)
              .orElse(d.explosionConfig.map(_.blastRadius).orElse(d.aoeOnMaxRange.map(_.radius)))
            r.foreach { radius =>
              val st = GLBlastRenderers.styleOf(c.id.id, t)
              val (r0, who) = found.getOrElse(st, (radius, Nil))
              found(st) = (Math.max(r0, radius), who :+ s"${c.displayName} $slot")
            }
          }
      }
    }
    val mine = TrapDef.get(TrapType.MINE).explosion.map(_.blastRadius).getOrElse(3f)
    val extra = Seq(
      BlastEntry(GLBlastRenderers.trapStyle(TrapType.MINE), mine, "any mine"),
      BlastEntry(GLBlastRenderers.S_FROST, 3.5f, "frost trap"),
      BlastEntry(GLBlastRenderers.S_GENERIC, 3f, "a type with no blast of its own"))
    found.toSeq.map { case (st, (r, who)) => BlastEntry(st, r, who.mkString(", ")) } ++
      extra.filterNot(e => found.contains(e.style))
  }

  private val BlastMoments = Array(0.04f, 0.12f, 0.25f, 0.45f, 0.72f)

  /**
   * One sheet per four blasts, sorted by size, each a row at five moments of its life. A sheet
   * is sized to its biggest blast, which can be bigger than the window the gallery draws in, so
   * it is drawn in window-sized tiles and put back together.
   */
  private def renderBlasts(sb: ShapeBatch, post: PostProcessor, outDir: File, only: Set[String]): Unit = {
    val all = blastCatalogue.filter(e => only.isEmpty || only.contains(GLBlastRenderers.name(e.style).replace(' ', '_')) ||
      only.contains(GLBlastRenderers.name(e.style)))
    val sorted = all.sortBy(_.radius)
    sorted.grouped(Rows).zipWithIndex.foreach { case (group, sheet) =>
      val maxW = GLBlastRenderers.footprintW(group.map(_.radius).max)
      val cellW = Math.max(200f, maxW * 2.25f)
      val cellH = Math.max(180f, maxW * 1.2f + 110f)
      val cols = BlastMoments.length
      val sheetW = cellW * cols; val sheetH = cellH * group.size
      val pxW = Math.round(sheetW * Zoom); val pxH = Math.round(sheetH * Zoom)
      val img = new BufferedImage(pxW, pxH, BufferedImage.TYPE_INT_RGB)
      val tileU = W / Zoom; val tileV = H / Zoom
      var ty = 0
      while (ty * H < pxH) {
        var tx = 0
        while (tx * W < pxW) {
          val x0 = tx * tileU; val y0 = ty * tileV
          post.beginScene()
          sb.begin(Matrix4.orthographic(x0, x0 + tileU, y0 + tileV, y0))
          glEnable(GL_SCISSOR_TEST)
          var row = 0
          while (row < group.size) {
            var col = 0
            while (col < cols) {
              val ox = col * cellW; val oy = row * cellH
              // Clip to the cell, in this tile's pixels
              val sxp = Math.round((ox - x0) * Zoom); val syp = Math.round((oy - y0) * Zoom)
              val swp = Math.round(cellW * Zoom); val shp = Math.round(cellH * Zoom)
              sb.flush()
              glScissor(sxp, H - (syp + shp), swp, shp)
              drawGroundCell(sb, ox, oy, cellW, cellH)
              val e = group(row)
              val cx = ox + cellW * 0.5f; val cy = oy + cellH * 0.62f
              val w = GLBlastRenderers.footprintW(e.radius); val h = GLBlastRenderers.footprintH(e.radius)
              val t = BlastMoments(col)
              val ms = t * GLBlastRenderers.durationMs(e.style)
              val seed = 97 + row * 31 + sheet * 7
              GLBlastRenderers.draw(sb, e.style, GLBlastRenderers.GROUND, cx, cy, w, h, t, ms, seed, 1f, 0.55f, 0.7f, 0.95f)
              drawStandIn(sb, cx + w * 0.3f, cy + h * 0.12f)
              GLBlastRenderers.draw(sb, e.style, GLBlastRenderers.AIR, cx, cy, w, h, t, ms, seed, 1f, 0.55f, 0.7f, 0.95f)
              col += 1
            }
            row += 1
          }
          sb.flush()
          glDisable(GL_SCISSOR_TEST)
          sb.end()
          post.endScene(W, H)
          val tile = readback()
          val cw = Math.min(W, pxW - tx * W); val ch = Math.min(H, pxH - ty * H)
          img.setRGB(tx * W, ty * H, cw, ch, tile.getRGB(0, 0, cw, ch, null, 0, cw), 0, cw)
          tx += 1
        }
        ty += 1
      }
      ImageIO.write(img, "png", new File(outDir, f"blasts_$sheet%02d.png"))
      val idx = new StringBuilder
      group.zipWithIndex.foreach { case (e, r) =>
        idx.append(s"$r ${GLBlastRenderers.name(e.style)} (r ${e.radius}): ${e.who}\n")
      }
      idx.append(s"columns at t = ${BlastMoments.mkString(", ")}\n")
      java.nio.file.Files.write(new File(outDir, f"blasts_$sheet%02d.txt").toPath, idx.toString.getBytes("UTF-8"))
    }
  }

  /**
   * How much of a player each blast's air layer hides: each blast drawn at forty moments of its life with seven stand-ins
   * in it (one where the sheets put it, six round it half way out), twice over with two seeds, once without its air
   * layer and once with it, and the share of each stand-in's box (22 by 55 units round it) whose pixels the layer
   * changes by more than a little. A line a blast in cover.txt: its mean over its life and the stand-ins, its most at
   * any moment, and each moment's.
   */
  private def renderCover(sb: ShapeBatch, post: PostProcessor, outDir: File, only: Set[String]): Unit = {
    val all = blastCatalogue.filter(e => only.isEmpty || only.contains(GLBlastRenderers.name(e.style).replace(' ', '_')) ||
      only.contains(GLBlastRenderers.name(e.style)))
    val out = new StringBuilder
    val n = 40
    val seeds = Array(97, 211)
    all.sortBy(_.radius).foreach { e =>
      val w = GLBlastRenderers.footprintW(e.radius); val h = GLBlastRenderers.footprintH(e.radius)
      val cellW = Math.max(200f, w * 2.25f); val cellH = Math.max(180f, w * 1.2f + 110f)
      val cx = cellW * 0.5f; val cy = cellH * 0.62f
      // the stand-ins, far to near
      val spots = (Seq((cx + w * 0.3f, cy + h * 0.12f)) ++ (0 until 6).map { i =>
        val a = i * Math.PI / 3 + 0.3
        (cx + (Math.cos(a) * 0.45 * w).toFloat, cy + (Math.sin(a) * 0.45 * h).toFloat)
      }).sortBy(_._2)
      val bw = Math.round(22f * Zoom); val bh = Math.round(55f * Zoom)
      var sum = 0.0; var most = 0.0
      val each = new StringBuilder
      var i = 0
      while (i < n) {
        val t = (i + 0.5f) / n
        val ms = t * GLBlastRenderers.durationMs(e.style)
        var moment = 0.0
        seeds.foreach { sd =>
          val shots = new Array[Array[Array[Int]]](2)
          var pass = 0
          while (pass < 2) {
            post.beginScene()
            sb.begin(Matrix4.orthographic(0f, W / Zoom, H / Zoom, 0f))
            drawGroundCell(sb, 0f, 0f, cellW, cellH)
            GLBlastRenderers.draw(sb, e.style, GLBlastRenderers.GROUND, cx, cy, w, h, t, ms, sd, 1f, 0.55f, 0.7f, 0.95f)
            spots.foreach { case (px, py) => drawStandIn(sb, px, py) }
            if (pass == 1) GLBlastRenderers.draw(sb, e.style, GLBlastRenderers.AIR, cx, cy, w, h, t, ms, sd, 1f, 0.55f, 0.7f, 0.95f)
            sb.flush()
            sb.end()
            post.endScene(W, H)
            shots(pass) = spots.map { case (px, py) =>
              readRegion(Math.round((px - 11f) * Zoom), Math.round((py - 53f) * Zoom), bw, bh)
            }.toArray
            pass += 1
          }
          var b = 0
          while (b < spots.size) {
            var changed = 0
            var j = 0
            while (j < bw * bh) {
              val a = shots(0)(b)(j); val c = shots(1)(b)(j)
              val d = Math.abs(((a >> 16) & 0xFF) - ((c >> 16) & 0xFF)) + Math.abs(((a >> 8) & 0xFF) - ((c >> 8) & 0xFF)) +
                Math.abs((a & 0xFF) - (c & 0xFF))
              if (d > 90) changed += 1
              j += 1
            }
            moment += changed.toDouble / (bw * bh)
            b += 1
          }
        }
        val share = moment / (seeds.length * spots.size)
        sum += share; most = Math.max(most, share)
        each.append(' ').append(Math.round(share * 100))
        i += 1
      }
      out.append(f"${GLBlastRenderers.name(e.style).replace(' ', '_')}%-14s mean ${sum / n * 100}%5.1f%%  most ${most * 100}%5.1f%%  |$each\n")
    }
    java.nio.file.Files.write(new File(outDir, "cover.txt").toPath, out.toString.getBytes("UTF-8"))
    print(out)
  }

  /** The window's pixels in a box (x, y down from its top left, w by h), as 0xRRGGBB, row by row from the top. */
  private def readRegion(x: Int, y: Int, w: Int, h: Int): Array[Int] = {
    val buf = BufferUtils.createByteBuffer(w * h * 4)
    glBindFramebuffer(GL_FRAMEBUFFER, 0)
    glReadPixels(x, H - y - h, w, h, GL_RGBA, GL_UNSIGNED_BYTE, buf)
    val px = new Array[Int](w * h)
    var row = 0
    while (row < h) {
      var col = 0
      while (col < w) {
        val o = ((h - 1 - row) * w + col) * 4
        px(row * w + col) = ((buf.get(o) & 0xFF) << 16) | ((buf.get(o + 1) & 0xFF) << 8) | (buf.get(o + 2) & 0xFF)
        col += 1
      }
      row += 1
    }
    px
  }

  /** A cell of ground for a blast: diamonds banded dark stone, grass, sand and snow across it. */
  private def drawGroundCell(sb: ShapeBatch, ox: Float, oy: Float, cw: Float, ch: Float): Unit = {
    sb.fillRect(ox, oy, cw, ch, 0.30f, 0.42f, 0.26f, 1f)
    val hw = 20f; val hh = 10f
    val rows = (ch / hh).toInt + 4
    val cols = (cw / hw).toInt + 4
    var row = -rows
    while (row < rows) {
      var col = -cols
      while (col < cols) {
        val dx = ox + (col - row) * hw + cw * 0.5f
        val dy = oy + (col + row) * hh
        if (dx > ox - hw && dx < ox + cw + hw && dy > oy - hh && dy < oy + ch + hh) {
          val band = ((dx - ox) / (cw / 4f)).toInt
          val v = if (((row + col) & 1) == 0) 1f else 0.92f
          val r = if (band == 0) 0.17f else if (band == 1) 0.29f else if (band == 2) 0.74f else 0.9f
          val g = if (band == 0) 0.19f else if (band == 1) 0.45f else if (band == 2) 0.66f else 0.93f
          val b = if (band == 0) 0.23f else if (band == 1) 0.27f else if (band == 2) 0.48f else 0.97f
          _polyXs(0) = dx; _polyYs(0) = dy - hh
          _polyXs(1) = dx + hw; _polyYs(1) = dy
          _polyXs(2) = dx; _polyYs(2) = dy + hh
          _polyXs(3) = dx - hw; _polyYs(3) = dy
          sb.fillPolygon(_polyXs, _polyYs, 4, r * v, g * v, b * v, 1f)
        }
        col += 1
      }
      row += 1
    }
  }

  /** A stand-in for a player, 48 units tall, where a blast has caught them. */
  private def drawStandIn(sb: ShapeBatch, x: Float, y: Float): Unit = {
    sb.fillOvalSoft(x, y + 1f, 14f, 5f, 0f, 0f, 0f, 0.35f, 0f, 12)
    sb.fillRoundedRect(x - 10f, y - 34f, 20f, 34f, 8f, 0.12f, 0.12f, 0.18f, 1f)
    sb.fillRoundedRect(x - 8.5f, y - 32.5f, 17f, 31f, 7f, 0.58f, 0.62f, 0.74f, 1f)
    sb.fillOval(x, y - 42f, 10.5f, 10f, 0.12f, 0.12f, 0.18f, 1f, 14)
    sb.fillOval(x, y - 42f, 9f, 8.5f, 0.86f, 0.8f, 0.72f, 1f, 14)
  }

  private def readback(): BufferedImage = {
    val buf = BufferUtils.createByteBuffer(W * H * 4)
    glBindFramebuffer(GL_FRAMEBUFFER, 0)
    glReadPixels(0, 0, W, H, GL_RGBA, GL_UNSIGNED_BYTE, buf)
    val img = new BufferedImage(W, H, BufferedImage.TYPE_INT_RGB)
    var y = 0
    while (y < H) {
      var x = 0
      while (x < W) {
        val o = ((H - 1 - y) * W + x) * 4
        val r = buf.get(o) & 0xFF
        val g = buf.get(o + 1) & 0xFF
        val b = buf.get(o + 2) & 0xFF
        img.setRGB(x, y, (r << 16) | (g << 8) | b)
        x += 1
      }
      y += 1
    }
    img
  }
}
