package com.gridgame.client.render

import com.google.gson.{JsonArray, JsonObject, JsonParser}
import com.gridgame.client.gl.{GLTexture, TextureRegion}

import java.io.{InputStreamReader, Reader}
import java.nio.ByteBuffer
import java.nio.charset.StandardCharsets

/**
 * The wildlife's art (Wildlife; world/WildlifePainter draws it): `sprites/wildlife.png`, one sheet for every
 * creature, a row a look and a column a pose, and `sprites/wildlife.json`, which says which row each look is and
 * which columns are its poses standing, moving, flying and with its head under (scripts/generate_wildlife.py
 * writes both).
 *
 * **Read and made ready off the render thread, by whoever loads a map that has wildlife** ([[prepare]], which
 * `TerrainTables.prepare` calls): the file decoded, its clear texels given the colour of the art beside them
 * (so nothing dark fringes a creature where it is filtered, turned or halved), and its two halvings worked
 * out. The render thread only hands those to the GPU. A sheet nobody made
 * ready (a dev tool's map) is read then, in that frame. 3.8 MB of graphics memory, from then until the
 * renderer goes. It is handed over in the first frame of a world that has wildlife ([[warm]]), behind the
 * world's fade, not in the frame a creature is first drawn.
 */
object WildlifeSprites {
  val Sheet = "sprites/wildlife.png"
  val Index = "sprites/wildlife.json"
  private val MipLevels = 2

  /** One look: its row of the sheet, and the columns that are its poses (Wildlife's: idle, moving, flying,
    * dipping). A pose it has no pictures of is shown as it stands. */
  final class Look(val name: String, val row: Int, val idle: Array[Int], val move: Array[Int], val fly: Array[Int],
                   val dip: Array[Int]) {
    /** The column of the sheet for a pose at a beat: the beat taken round the pose's pictures. */
    def column(pose: Int, beat: Int): Int = {
      val of = pose match {
        case Wildlife.PoseMove => move
        case Wildlife.PoseFly => fly
        case Wildlife.PoseDip => dip
        case _ => idle
      }
      val cols = if (of.length > 0) of else idle
      cols(Math.floorMod(beat, cols.length))
    }
  }

  /** What the index says: how big a cell is in units and how many texels there are to a unit, how many
    * columns the sheet has, where in its cell a creature stands (units down it), and the looks by name. */
  final class Layout(val cell: Int, val scale: Int, val cols: Int, val foot: Float, val looks: Map[String, Look]) {
    val rows: Int = if (looks.isEmpty) 0 else looks.values.map(_.row).max + 1
  }

  private def columns(o: JsonObject, key: String): Array[Int] =
    if (!o.has(key)) Array.empty
    else { val a: JsonArray = o.getAsJsonArray(key); Array.tabulate(a.size())(i => a.get(i).getAsInt) }

  /** The index, from its text. */
  def read(text: Reader): Layout = {
    val root = JsonParser.parseReader(text).getAsJsonObject
    val looks = Map.newBuilder[String, Look]
    val it = root.getAsJsonObject("looks").entrySet().iterator()
    while (it.hasNext) {
      val e = it.next()
      val o = e.getValue.getAsJsonObject
      looks += e.getKey -> new Look(e.getKey, o.get("row").getAsInt, columns(o, "idle"), columns(o, "move"), columns(o, "fly"),
        columns(o, "dip"))
    }
    new Layout(root.get("cell").getAsInt, root.get("scale").getAsInt, root.get("cols").getAsInt, root.get("foot").getAsFloat,
      looks.result())
  }

  /** The index: read once, when first asked. One with no looks (and said so once) if it can't be read. */
  lazy val layout: Layout = {
    val in = LandmarkDefs.open(Index)
    if (in == null) { System.err.println(s"WildlifeSprites: no $Index"); new Layout(24, 2, 1, 19f, Map.empty) }
    else try read(new InputStreamReader(in, StandardCharsets.UTF_8)) catch {
      case e: Exception => System.err.println(s"WildlifeSprites: $Index: ${e.getMessage}"); new Layout(24, 2, 1, 19f, Map.empty)
    } finally in.close()
  }

  // Each kind's look, found once (null for a kind that is only a light, or whose look the sheet doesn't have)
  private lazy val lookOfKind: java.util.IdentityHashMap[Wildlife.Kind, Look] = {
    val out = new java.util.IdentityHashMap[Wildlife.Kind, Look]()
    Wildlife.Fauna.kinds.foreach { k =>
      if (k.look != null) layout.looks.get(k.look) match {
        case Some(l) => out.put(k, l)
        case None => System.err.println(s"WildlifeSprites: no look called '${k.look}' (${k.name})")
      }
    }
    out
  }

  /** The look of a kind, or null. */
  def lookOf(kind: Wildlife.Kind): Look = lookOfKind.get(kind)

  // The sheet: decoded and waiting for the GPU (levels), or on it (texture). Changed only under `lock`
  private val lock = new Object
  private var levels: Array[ByteBuffer] = _
  private var texW = 0
  private var texH = 0
  private var texture: GLTexture = _
  private var regions: Array[TextureRegion] = _
  private var failed = false

  /** The sheet read and made ready for the GPU: from any thread, once. */
  def prepare(): Unit = lock.synchronized {
    if (texture == null && levels == null && !failed) decode()
  }

  // The lock held
  private def decode(): Unit = {
    try {
      val l = layout
      val cellPx = l.cell * l.scale
      GLTexture.decode(Sheet) { (px, w, h) =>
        if (w != l.cols * cellPx || h != l.rows * cellPx)
          throw new RuntimeException(s"$Sheet is ${w}x$h, not ${l.cols * cellPx}x${l.rows * cellPx}")
        val made = new Array[ByteBuffer](MipLevels + 1)
        made(0) = GLTexture.copyPixels(px)
        // as far as the last halving and a linear sample of it reach
        GLTexture.padTransparentRings(made(0), w, h, cellPx, cellPx, 2 << MipLevels)
        var level = 1
        while (level <= MipLevels) {
          val lw = w >> level; val lh = h >> level
          made(level) = GLTexture.allocPixels(lw * lh * 4)
          GLTexture.halve(made(level - 1), lw * 2, lh * 2, made(level))
          level += 1
        }
        texW = w; texH = h
        levels = made
      }
    } catch {
      case e: Exception =>
        System.err.println(s"WildlifeSprites: ${e.getMessage}")
        failed = true
    }
  }

  // The render thread's: the sheet handed to the GPU if it hasn't been (and read now, if nobody made it ready)
  private def ensureTexture(): Unit = lock.synchronized {
    if (texture == null && !failed) {
      if (levels == null) decode()
      if (levels != null) {
        val tex = GLTexture.allocate(texW, texH, MipLevels)
        var level = 0
        while (level <= MipLevels) {
          GLTexture.upload(tex, level, 0, 0, texW >> level, texH >> level, levels(level))
          level += 1
        }
        levels.foreach(GLTexture.freePixels)
        levels = null
        texture = tex
        val l = layout
        val cellPx = l.cell * l.scale
        regions = Array.tabulate(l.cols * l.rows)(i => tex.region((i % l.cols) * cellPx, (i / l.cols) * cellPx, cellPx, cellPx))
      }
    }
  }

  /** The sheet on the GPU now, if it isn't: the render thread's, in the first frame of a world that has
    * wildlife (behind its fade), so that the frame the first creature is drawn in hasn't it to hand over. */
  def warm(): Unit = if (texture == null && !failed) ensureTexture()

  /** The picture of a look at a column of the sheet, or null if the sheet can't be had. The render thread's. */
  def region(look: Look, column: Int): TextureRegion = {
    if (texture == null) { if (failed) return null; ensureTexture(); if (texture == null) return null }
    val i = look.row * layout.cols + column
    if (i >= 0 && i < regions.length) regions(i) else null
  }

  /** Whether the sheet is decoded and waiting for the GPU, or on it: for the tests. */
  private[render] def ready: Boolean = lock.synchronized(levels != null || texture != null)

  /** Everything given back: the render thread's, as the renderer goes. */
  def dispose(): Unit = lock.synchronized {
    if (texture != null) { texture.dispose(); texture = null }
    if (levels != null) { levels.foreach(GLTexture.freePixels); levels = null }
    regions = null
    failed = false
  }
}
