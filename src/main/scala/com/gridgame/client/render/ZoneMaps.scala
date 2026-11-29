package com.gridgame.client.render

import com.gridgame.client.gl.GLTexture
import com.gridgame.common.model.{Cliffs, Tile, TileForm, WorldData}

/**
 * The picture a zone of the MMO's world is drawn from on its map (hud/ZoneMapPainter: what Tab holds up
 * there, where a match has its scoreboard): a texel a cell, seen from straight above, each the colour of
 * its tile (`Tile.color`), lit from the top left of the screen so that what stands up out of the ground
 * reads as standing (a mass of rock by its levels, `Cliffs.levels`; a wall, a house or a tree a little; water
 * a little below the ground), and the apron (the strip of the zones beside it that its map shows past
 * each border, never stood on: `WorldData.play`) darkened and fading out to nothing at the map's edge,
 * so the zone's own ground is what the eye takes in. The painter lays it down as a diamond, the way the
 * match lays the map: up on the map is up on the screen.
 *
 * **It is made by whoever loads the map** ([[prepare]], which `TerrainTables.prepare` calls: the packet
 * thread as the server names a map, the thread that loads the next zone ahead of a gate), and kept by the
 * map itself while anything holds it, as its terrain's tables are: a zone's is 640,000 cells, and the render
 * thread only hands it to the GPU, with the world's first frame ([[upload]]). Only a world with regions or
 * gates (the MMO's zones, and its buildings' insides) has one; a lobby's map never asks.
 *
 * Its size is the map's rounded up to four each way, with two halvings of its own (so a zone drawn into a
 * small window is filtered and not picked), the texels past the map clear and the colour of the edge
 * beside them, so nothing dark bleeds in where it is filtered. No GL but [[upload]]: `ZoneMapsTest`.
 */
final class ZoneMapPicture(val w: Int, val h: Int, val texW: Int, val texH: Int,
                           /** RGBA, level 0 (texW x texH) and its halvings. */
                           val levels: Array[Array[Byte]]) {
  /** The colour of cell (x, y) as the picture has it, ARGB (for the tests). */
  def argb(x: Int, y: Int): Int = {
    val i = (y * texW + x) * 4
    val px = levels(0)
    ((px(i + 3) & 0xFF) << 24) | ((px(i) & 0xFF) << 16) | ((px(i + 1) & 0xFF) << 8) | (px(i + 2) & 0xFF)
  }
}

object ZoneMaps {
  final val MipLevels = 2

  /** How much brighter a cell rising toward the light is, and darker one in the lee of what stands beside it,
    * a level of rise (clamped to [[MostShade]] levels either way). */
  final val ShadePerLevel = 0.14f
  final val MostShade = 2f
  /** How far the apron is turned toward the card's navy, and how opaque it is at the zone's border (fading
    * to nothing at the map's edge). */
  final val ApronDim = 0.45f
  final val ApronAlpha = 0.85f
  /** The whole picture a little under the tiles' own colours, so the marks and names over it stand out, and its
    * pools (water, lava, the Aerie's sea of cloud) further: a sea of cloud a step under white glared off the
    * card's navy and outshone everything on it. */
  final val Dim = 0.92f
  final val PoolDim = 0.86f

  /** Does `world` have a map to hold up: a zone of the MMO's world, or one of its buildings' insides. */
  def wanted(world: WorldData): Boolean = world != null && (world.regions.nonEmpty || world.gateCount > 0)

  private final class Slot { var picture: ZoneMapPicture = _ }
  private val made = new java.util.WeakHashMap[WorldData, Slot]()

  /** Make `world`'s picture now, off the render thread, if it has a map to hold up. */
  def prepare(world: WorldData): Unit = if (wanted(world)) of(world)

  /** A map's picture: made now if nobody has, waited for if someone is. From any thread; one map's at a
    * time under its own lock, as TerrainTables does. */
  def of(world: WorldData): ZoneMapPicture = {
    val slot = made.synchronized {
      var s = made.get(world)
      if (s == null) { s = new Slot; made.put(world, s) }
      s
    }
    slot.synchronized {
      if (slot.picture == null) slot.picture = paint(world, TerrainTables.of(world))
      slot.picture
    }
  }

  /** Whether a map's picture is made (for the tests). */
  private[render] def ready(world: WorldData): Boolean = {
    val s = made.synchronized(made.get(world))
    s != null && s.synchronized(s.picture != null)
  }

  /** `picture` on the GPU, every level of it, filtered linearly through its halvings; magnified, texel for
    * texel if `crisp` (a building's inside, a few dozen cells drawn a dozen units a cell: filtered, it was a
    * blur). The render thread's. */
  def upload(picture: ZoneMapPicture, crisp: Boolean = false): GLTexture = {
    val tex = GLTexture.allocate(picture.texW, picture.texH, MipLevels, magnifyNearest = crisp)
    var level = 0
    while (level <= MipLevels) {
      val src = picture.levels(level)
      val buf = GLTexture.allocPixels(src.length)
      buf.put(src).flip()
      GLTexture.upload(tex, level, 0, 0, picture.texW >> level, picture.texH >> level, buf)
      GLTexture.freePixels(buf)
      level += 1
    }
    tex
  }

  /** How high cell `i` stands, in levels: a mass of rock by its own levels, any other block one, a prop
    * (a tree, a lamp) part of one, a pool a little under the ground. */
  private def heightOf(tile: Tile, level: Int): Float =
    if (level > 0) level.toFloat
    else tile.form match {
      case TileForm.Block => 1f
      case TileForm.Prop => 0.6f
      case TileForm.Pool => -0.3f
      case _ => 0f
    }

  /** The picture of `world`, with its rock's levels from `tables`. */
  def paint(world: WorldData, tables: TerrainTables): ZoneMapPicture = {
    val w = world.width; val h = world.height
    val tw = (w + 3) & ~3; val th = (h + 3) & ~3
    val heights = new Array[Float](w * h)
    var y = 0
    while (y < h) {
      val row = world.tiles(y)
      var x = 0
      while (x < w) {
        val i = y * w + x
        heights(i) = heightOf(row(x), tables.levels(i) & Cliffs.LevelMask)
        x += 1
      }
      y += 1
    }
    @inline def heightAt(x: Int, y: Int, own: Float): Float =
      if (x < 0 || y < 0 || x >= w || y >= h) own else heights(y * w + x)

    // How far past the zone's own ground the apron runs on each side, to fade it out over
    val playX0 = world.playX; val playY0 = world.playY
    val playX1 = playX0 + world.playWidth; val playY1 = playY0 + world.playHeight
    val apron = Math.max(1, Math.max(Math.max(playX0, w - playX1), Math.max(playY0, h - playY1)))

    val px = new Array[Byte](tw * th * 4)
    y = 0
    while (y < h) {
      val row = world.tiles(y)
      var x = 0
      while (x < w) {
        val c = row(x).color
        var r = ((c >> 16) & 0xFF) / 255f; var g = ((c >> 8) & 0xFF) / 255f; var b = (c & 0xFF) / 255f
        // Lit from the top left of the screen: the cell up the screen and to the left of it is (x - 1, y), the
        // one up and to the right (x, y - 1). Rising toward the light, brighter; in the lee of a wall, darker
        val own = heights(y * w + x)
        val rise = 0.7f * (own - heightAt(x - 1, y, own)) + 0.3f * (own - heightAt(x, y - 1, own))
        val shade = (1f + ShadePerLevel * Math.max(-MostShade, Math.min(MostShade, rise))) *
          (if (row(x).form eq TileForm.Pool) Dim * PoolDim else Dim)
        r *= shade; g *= shade; b *= shade
        var a = 1f
        // The apron: turned toward the card's navy, and fading to nothing at the map's edge
        val past = Math.max(Math.max(playX0 - x, x - (playX1 - 1)), Math.max(playY0 - y, y - (playY1 - 1)))
        if (past > 0) {
          r += (0.06f - r) * ApronDim; g += (0.08f - g) * ApronDim; b += (0.16f - b) * ApronDim
          a = ApronAlpha * Math.max(0f, 1f - past.toFloat / apron)
        }
        val o = (y * tw + x) * 4
        px(o) = channel(r); px(o + 1) = channel(g); px(o + 2) = channel(b); px(o + 3) = channel(a)
        x += 1
      }
      y += 1
    }
    // Past the map, clear and the colour of the edge beside it
    y = 0
    while (y < th) {
      var x = if (y < h) w else 0
      while (x < tw) {
        val from = (Math.min(y, h - 1) * tw + Math.min(x, w - 1)) * 4
        val o = (y * tw + x) * 4
        px(o) = px(from); px(o + 1) = px(from + 1); px(o + 2) = px(from + 2); px(o + 3) = 0
        x += 1
      }
      y += 1
    }

    val levels = new Array[Array[Byte]](MipLevels + 1)
    levels(0) = px
    var level = 1
    while (level <= MipLevels) {
      levels(level) = halve(levels(level - 1), tw >> (level - 1), th >> (level - 1))
      level += 1
    }
    new ZoneMapPicture(w, h, tw, th, levels)
  }

  private def channel(v: Float): Byte = Math.round(Math.max(0f, Math.min(1f, v)) * 255f).toByte

  /** RGBA `src`, `w` x `h` (both even), halved: each texel the mean of the four under it, its colour
    * weighted by their alpha (so a clear texel's colour counts for nothing), its alpha their mean. */
  private def halve(src: Array[Byte], w: Int, h: Int): Array[Byte] = {
    val dw = w / 2; val dh = h / 2
    val dst = new Array[Byte](dw * dh * 4)
    var y = 0
    while (y < dh) {
      var x = 0
      while (x < dw) {
        val a = ((y * 2) * w + x * 2) * 4; val b = a + w * 4
        val a0 = src(a + 3) & 0xFF; val a1 = src(a + 7) & 0xFF; val a2 = src(b + 3) & 0xFF; val a3 = src(b + 7) & 0xFF
        val sumA = a0 + a1 + a2 + a3
        val o = (y * dw + x) * 4
        var c = 0
        while (c < 3) {
          val v0 = src(a + c) & 0xFF; val v1 = src(a + 4 + c) & 0xFF; val v2 = src(b + c) & 0xFF; val v3 = src(b + 4 + c) & 0xFF
          val v = if (sumA == 0) (v0 + v1 + v2 + v3 + 2) / 4 else (v0 * a0 + v1 * a1 + v2 * a2 + v3 * a3 + sumA / 2) / sumA
          dst(o + c) = v.toByte
          c += 1
        }
        dst(o + 3) = ((sumA + 2) >> 2).toByte
        x += 1
      }
      y += 1
    }
    dst
  }
}
