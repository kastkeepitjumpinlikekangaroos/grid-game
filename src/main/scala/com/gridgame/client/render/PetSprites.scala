package com.gridgame.client.render

import com.google.gson.JsonParser
import com.gridgame.client.gl.{GLTexture, TextureRegion}
import com.gridgame.common.model.{Pet, PetDef}

import java.io.{InputStreamReader, Reader}
import java.nio.ByteBuffer
import java.nio.charset.StandardCharsets

/**
 * The pets' art (design/mmo.md, *Pets*; world/PetPainter draws them, and the pet card its portraits):
 * `sprites/pets.png`, one sheet, a row a pet and a column a pose, and `sprites/pets.json`, which says which row each
 * pet is by its key (`PetDef.key`) and how big a cell is (scripts/generate_pets.py writes both). The columns are the
 * script's poses: [[Stand]], [[Blink]], two steps ([[StepA]], [[StepB]]), [[Sit]] and [[Happy]]. A pet faces right
 * (turned over for the left) and stands on the line `foot` units down its cell.
 *
 * **Read and made ready off the render thread, by whoever loads a map of the MMO's world** ([[prepare]], which
 * `TerrainTables.prepare` calls, as the wildlife's): the file decoded, its clear texels given the colour of the art
 * beside them, and its two halvings worked out. The render thread only hands those to the GPU, the first time a pet is
 * drawn or [[warm]] is asked. 7.2 MB of graphics memory (four texels a unit), from then until the renderer goes. A
 * sheet nobody made ready (a dev tool's) is read then, in that frame.
 */
object PetSprites {
  val Sheet = "sprites/pets.png"
  val Index = "sprites/pets.json"
  private val MipLevels = 2

  // The poses, a column each (scripts/generate_pets.py's)
  final val Stand = 0
  final val Blink = 1
  final val StepA = 2
  final val StepB = 3
  final val Sit = 4
  final val Happy = 5
  final val Columns = 6

  /** What the index says: how big a cell is in units, how many texels a unit, where in its cell a pet stands (units
    * down it), and each pet's row by its id (-1 for a pet the sheet hasn't). */
  final class Layout(val cell: Int, val scale: Int, val foot: Float, val rowOf: Array[Int]) {
    val rows: Int = if (rowOf.isEmpty) 0 else rowOf.max + 1
    /** The row of `pet`, or -1. */
    def row(pet: PetDef): Int = if (pet == null || pet.id <= 0 || pet.id >= rowOf.length) -1 else rowOf(pet.id)
  }

  /** The index, from its text: each of `Pet.all` by its key. */
  def read(text: Reader): Layout = {
    val root = JsonParser.parseReader(text).getAsJsonObject
    val pets = root.getAsJsonObject("pets")
    val rowOf = Array.fill(Pet.all.size + 1)(-1)
    Pet.all.foreach { p =>
      if (pets.has(p.key)) rowOf(p.id) = pets.getAsJsonObject(p.key).get("row").getAsInt
      else System.err.println(s"PetSprites: no pet called '${p.key}' in $Index")
    }
    new Layout(root.get("cell").getAsInt, root.get("scale").getAsInt, root.get("foot").getAsFloat, rowOf)
  }

  /** The index: read once, when first asked. One with no pets (and said so once) if it can't be read. */
  lazy val layout: Layout = {
    val none = new Layout(32, 2, 29f, Array.fill(Pet.all.size + 1)(-1))
    val in = LandmarkDefs.open(Index)
    if (in == null) { System.err.println(s"PetSprites: no $Index"); none }
    else try read(new InputStreamReader(in, StandardCharsets.UTF_8)) catch {
      case e: Exception => System.err.println(s"PetSprites: $Index: ${e.getMessage}"); none
    } finally in.close()
  }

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
        if (w != Columns * cellPx || h != l.rows * cellPx)
          throw new RuntimeException(s"$Sheet is ${w}x$h, not ${Columns * cellPx}x${l.rows * cellPx}")
        val made = new Array[ByteBuffer](MipLevels + 1)
        made(0) = GLTexture.copyPixels(px)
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
        System.err.println(s"PetSprites: ${e.getMessage}")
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
        regions = Array.tabulate(Columns * l.rows)(i => tex.region((i % Columns) * cellPx, (i / Columns) * cellPx, cellPx, cellPx))
      }
    }
  }

  /** The sheet on the GPU now, if it isn't: the render thread's, in the first frame anyone with a pet is drawn in. */
  def warm(): Unit = if (texture == null && !failed) ensureTexture()

  /** The picture of `pet` in pose `column`, or null if the sheet can't be had or hasn't it. The render thread's. */
  def region(pet: PetDef, column: Int): TextureRegion = {
    if (texture == null) { if (failed) return null; ensureTexture(); if (texture == null) return null }
    val row = layout.row(pet)
    if (row < 0 || column < 0 || column >= Columns) return null
    val i = row * Columns + column
    if (i < regions.length) regions(i) else null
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
