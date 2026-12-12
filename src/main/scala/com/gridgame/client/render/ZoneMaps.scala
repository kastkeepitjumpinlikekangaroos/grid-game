package com.gridgame.client.render

import com.gridgame.client.gl.GLTexture
import com.gridgame.client.i18n.Messages
import com.gridgame.common.WorldRegistry
import com.gridgame.common.model.{CharacterDef, Cliffs, Gate, Npc, Region, Tile, TileForm, WorldData}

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
 * map itself while anything holds it, as its terrain's tables are (`WorldData.kept`): a zone's is 640,000
 * cells, and the render thread only hands it to the GPU, with the world's first frame ([[upload]]). Only a
 * world with regions or gates (the MMO's zones, and its buildings' insides) has one; a lobby's map never asks.
 *
 * **A texel is a cell while the map is no more than [[ZoneMaps.MostAcross]] cells across, and a square of
 * several past that** ([[ZoneMaps.scaleFor]]: two a side for a zone 2,960 across): their blend, as its own
 * halvings are made, so a picture two cells a texel is exactly the first halving of one a texel a cell. On the
 * biggest screen (4480 pixels across) the card shows such a zone at a pixel and a third a cell across and two
 * thirds of one down, so the GPU was already drawing it more from that halving than from the picture itself:
 * side by side there the two can't be told apart (2026-12-11; at three cells a texel, a map 3,200 across, the
 * thinnest roads are a little softer). A texel a cell, such a zone's picture was 46 MB on the heap and again
 * on the GPU, where this is 11.5. Whatever is placed on the picture is placed by cells (ZoneMapLayout),
 * whatever its scale.
 *
 * Its size is the map's texels rounded up to four each way, with two halvings of its own (so a zone drawn
 * into a small window is filtered and not picked), the texels past the map clear and the colour of the edge
 * beside them, so nothing dark bleeds in where it is filtered. No GL but [[upload]]: `ZoneMapsTest`.
 */
final class ZoneMapPicture(/** The map, in cells. */
                           val w: Int, val h: Int, val texW: Int, val texH: Int,
                           /** RGBA, level 0 (texW x texH) and its halvings. */
                           val levels: Array[Array[Byte]],
                           /** How many cells a texel is across and down. */
                           val scale: Int = 1) {
  /** The colour of cell (x, y) as the picture has it (its texel's), ARGB (for the tests). */
  def argb(x: Int, y: Int): Int = {
    val i = ((y / scale) * texW + x / scale) * 4
    val px = levels(0)
    ((px(i + 3) & 0xFF) << 24) | ((px(i) & 0xFF) << 16) | ((px(i + 1) & 0xFF) << 8) | (px(i + 2) & 0xFF)
  }

  /** How far across and down its texture the map reaches (the rest is the clear texels past it): where the
    * map's far corner is in it, for whoever draws it. */
  def u1: Float = w.toFloat / (scale * texW)
  def v1: Float = h.toFloat / (scale * texH)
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

  /** The most texels a picture is across or down, a texel a cell: a bigger map's are several cells each. */
  final val MostAcross = 1536

  /** How many cells a side a texel of a map `w` x `h` is: one while the map is [[MostAcross]] or less across,
    * and past that the least whole number that brings it to that many texels or under (2 for a zone 2,960
    * across). So today's zones, 800 across, are a texel a cell as they always were. */
  def scaleFor(w: Int, h: Int): Int = {
    val across = Math.max(w, h)
    if (across <= MostAcross) 1 else (across + MostAcross - 1) / MostAcross
  }

  /** Make `world`'s picture and its marks now, off the render thread, if it has a map to hold up. */
  def prepare(world: WorldData): Unit = if (wanted(world)) { of(world); marksOf(world) }

  /** What is marked on a map's card, found once a map ([[ZoneMapMarks]]): made now if nobody has, waited for
    * if someone is, kept by the map. From any thread. */
  def marksOf(world: WorldData): ZoneMapMarks = {
    val slot = world.kept(ZoneMapMarks)
    slot.synchronized {
      if (slot.value == null) slot.value = new ZoneMapMarks(world)
      slot.value.asInstanceOf[ZoneMapMarks]
    }
  }

  /** Whether a map's marks are found (for the tests). */
  private[render] def marksReady(world: WorldData): Boolean = {
    val slot = world.kept(ZoneMapMarks)
    slot.synchronized(slot.value != null)
  }

  /** How many bytes of a picture go to the GPU in a frame as a world's map is handed over ([[ZoneMapUpload]]): a
    * band of rows about this big, a fifth of a millisecond on the machine it was measured on (2026-12-12). */
  final val BandBytes = 1 << 20

  /** The bands a picture is handed to the GPU in, each `(level, first row, rows)` of that level's texels, in
    * order: every level's rows, each once, no band more than `bytes` but for a single row that is. */
  def bands(picture: ZoneMapPicture, bytes: Int): Array[Int] = {
    val out = new scala.collection.mutable.ArrayBuilder.ofInt
    var level = 0
    while (level <= MipLevels) {
      val rowBytes = Math.max(1, picture.texW >> level) * 4
      val rows = Math.max(1, picture.texH >> level)
      val each = Math.max(1, bytes / rowBytes)
      var y = 0
      while (y < rows) {
        val n = Math.min(each, rows - y)
        out += level; out += y; out += n
        y += n
      }
      level += 1
    }
    out.result()
  }

  /** A map's picture: made now if nobody has, waited for if someone is. From any thread; one map's at a
    * time under its own lock, as TerrainTables does, and kept by the map itself as its tables are. */
  def of(world: WorldData): ZoneMapPicture = {
    val slot = world.kept(ZoneMaps)
    slot.synchronized {
      if (slot.value == null) slot.value = paint(world, TerrainTables.of(world))
      slot.value.asInstanceOf[ZoneMapPicture]
    }
  }

  /** Whether a map's picture is made (for the tests). */
  private[render] def ready(world: WorldData): Boolean = {
    val slot = world.kept(ZoneMaps)
    slot.synchronized(slot.value != null)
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

  // What the picture asks of a tile, by its id, so a cell is asked what it is once (a tile asked anything is a
  // call a cell, and a zone four times as wide is nine million cells): its colour, whether it is a pool, and
  // how high it stands where it is no mass of rock, in levels (a block one, a prop, a tree or a lamp, part of
  // one, a pool a little under the ground)
  private val tileCount = Tile.all.map(_.id).max + 1
  private val colourById: Array[Int] = Array.tabulate(tileCount)(id => Tile.byId(id).color)
  private val poolById: Array[Boolean] = Array.tabulate(tileCount)(id => Tile.byId(id).form eq TileForm.Pool)
  private val standsById: Array[Float] = Array.tabulate(tileCount) { id =>
    Tile.byId(id).form match {
      case TileForm.Block => 1f
      case TileForm.Prop => 0.6f
      case TileForm.Pool => -0.3f
      case _ => 0f
    }
  }

  /** The picture of `world`, with its rock's levels from `tables`, at the scale its size asks for. */
  def paint(world: WorldData, tables: TerrainTables): ZoneMapPicture =
    paint(world, tables, scaleFor(world.width, world.height))

  /** The same, `scale` cells a side to a texel. Made a row of cells at a time, with nothing held of the map
    * but the rows in hand: at a texel a cell straight into the picture, and at more a texel's rows of cells
    * shaded and then blended into it. */
  def paint(world: WorldData, tables: TerrainTables, scale: Int): ZoneMapPicture = {
    val w = world.width; val h = world.height
    val s = Math.max(1, scale)
    // the texels the map takes, and the texture's
    val cw = (w + s - 1) / s; val ch = (h + s - 1) / s
    val tw = (cw + 3) & ~3; val th = (ch + 3) & ~3

    // How far past the zone's own ground the apron runs on each side, to fade it out over
    val playX0 = world.playX; val playY0 = world.playY
    val playX1 = playX0 + world.playWidth; val playY1 = playY0 + world.playHeight
    val apron = Math.max(1, Math.max(Math.max(playX0, w - playX1), Math.max(playY0, h - playY1)))

    // A row's tiles by their ids, how high each cell of it stands (a mass of rock by its own levels), and how
    // high each of the row before it does (the light comes from there)
    val ids = new Array[Int](w)
    var above = new Array[Float](w)
    var here = new Array[Float](w)
    def read(y: Int): Unit = {
      val swap = above; above = here; here = swap
      val row = world.tiles(y)
      val base = y * w
      var x = 0
      while (x < w) {
        val id = row(x).id
        ids(x) = id
        val level = tables.levels(base + x) & Cliffs.LevelMask
        here(x) = if (level > 0) level.toFloat else standsById(id)
        x += 1
      }
    }

    /** Row `y` of cells, each one's colour as RGBA, into `dst` from `at`. Rows are asked for in order, once. */
    def shade(y: Int, dst: Array[Byte], at: Int): Unit = {
      read(y)
      var x = 0
      while (x < w) {
        val c = colourById(ids(x))
        var r = ((c >> 16) & 0xFF) / 255f; var g = ((c >> 8) & 0xFF) / 255f; var b = (c & 0xFF) / 255f
        // Lit from the top left of the screen: the cell up the screen and to the left of it is (x - 1, y), the
        // one up and to the right (x, y - 1). Rising toward the light, brighter; in the lee of a wall, darker
        // (off the map, the cell's own height: nothing rises or falls there)
        val own = here(x)
        val left = if (x == 0) own else here(x - 1)
        val up = if (y == 0) own else above(x)
        val rise = 0.7f * (own - left) + 0.3f * (own - up)
        val shade = (1f + ShadePerLevel * Math.max(-MostShade, Math.min(MostShade, rise))) *
          (if (poolById(ids(x))) Dim * PoolDim else Dim)
        r *= shade; g *= shade; b *= shade
        var a = 1f
        // The apron: turned toward the card's navy, and fading to nothing at the map's edge
        val past = Math.max(Math.max(playX0 - x, x - (playX1 - 1)), Math.max(playY0 - y, y - (playY1 - 1)))
        if (past > 0) {
          r += (0.06f - r) * ApronDim; g += (0.08f - g) * ApronDim; b += (0.16f - b) * ApronDim
          a = ApronAlpha * Math.max(0f, 1f - past.toFloat / apron)
        }
        val o = at + x * 4
        dst(o) = channel(r); dst(o + 1) = channel(g); dst(o + 2) = channel(b); dst(o + 3) = channel(a)
        x += 1
      }
    }

    val px = new Array[Byte](tw * th * 4)
    if (s == 1) {
      var y = 0
      while (y < h) { shade(y, px, y * tw * 4); y += 1 }
    } else {
      // A texel's rows of cells, shaded, then each square of them blended into its texel as a halving
      // blends four: colour weighted by alpha (a clear cell's counts for nothing), alpha their mean; the
      // cells of a square that lie past the map's edge are clear ones
      val band = new Array[Byte](s * w * 4)
      val cells = s * s
      var ty = 0
      while (ty < ch) {
        val rows = Math.min(s, h - ty * s)
        var j = 0
        while (j < rows) { shade(ty * s + j, band, j * w * 4); j += 1 }
        var tx = 0
        while (tx < cw) {
          val cols = Math.min(s, w - tx * s)
          var sumA = 0; var sumR = 0; var sumG = 0; var sumB = 0
          var plainR = 0; var plainG = 0; var plainB = 0
          j = 0
          while (j < rows) {
            var i = 0
            while (i < cols) {
              val o = (j * w + tx * s + i) * 4
              val r = band(o) & 0xFF; val g = band(o + 1) & 0xFF; val b = band(o + 2) & 0xFF; val a = band(o + 3) & 0xFF
              sumA += a; sumR += r * a; sumG += g * a; sumB += b * a
              plainR += r; plainG += g; plainB += b
              i += 1
            }
            j += 1
          }
          val o = (ty * tw + tx) * 4
          if (sumA == 0) {
            val n = rows * cols
            px(o) = ((plainR + n / 2) / n).toByte; px(o + 1) = ((plainG + n / 2) / n).toByte; px(o + 2) = ((plainB + n / 2) / n).toByte
          } else {
            px(o) = ((sumR + sumA / 2) / sumA).toByte; px(o + 1) = ((sumG + sumA / 2) / sumA).toByte
            px(o + 2) = ((sumB + sumA / 2) / sumA).toByte
          }
          px(o + 3) = ((sumA + cells / 2) / cells).toByte
          tx += 1
        }
        ty += 1
      }
    }
    // Past the map, clear and the colour of the edge beside it
    var y = 0
    while (y < th) {
      var x = if (y < ch) cw else 0
      while (x < tw) {
        val from = (Math.min(y, ch - 1) * tw + Math.min(x, cw - 1)) * 4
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
    new ZoneMapPicture(w, h, tw, th, levels, s)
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

/**
 * What a zone's map card marks of its map (hud/ZoneMapPainter: design/mmo.md, *The zone's map*), found once a
 * map, with the map, by whoever loads it ([[ZoneMaps.prepare]], from `TerrainTables.prepare`: the loaders'
 * thread for a zone ahead of a gate), and kept by the map itself (`WorldData.kept`): its towns, wonders, the
 * gates out of it (each one's place in the world's gates, the side of the map it is on and the zone across),
 * its doors (what each is, and what is said of it), its people, and its camps with their mobs. A zone four
 * times as wide has seven hundred camps, each mob found by its name: worked out in a world's first frame, on
 * the render thread, it was a part of that frame (2026-12-12). No GL: `ZoneMapsTest`.
 */
final class ZoneMapMarks(world: WorldData) {
  import ZoneMapMarks._

  val towns: Array[Region] = world.regions.toArray
  val townNames: Array[String] = towns.map(_.name)
  val wonders: Array[Region] = world.wonders.toArray
  private val ways = world.gates.zipWithIndex.filter { case (g, _) => !g.door && ZoneMapLayout.sideOf(world, g) >= 0 }
  val gates: Array[Gate] = ways.map(_._1).toArray
  /** Each gate's place in the world's gates. */
  val gateIndex: Array[Int] = ways.map(_._2).toArray
  val gateSide: Array[Int] = gates.map(g => ZoneMapLayout.sideOf(world, g))
  val gateNames: Array[String] = gates.map(g => WorldRegistry.mmoZoneTitle(g.to))
  val doors: Array[Gate] = world.doors.toArray
  val doorKind: Array[Int] = doors.map { g =>
    WorldRegistry.mmoBuildingOf(g.to) match {
      case "shop" => Shop
      case "tavern" => Tavern
      case "bank" => Bank
      case _ => if (WorldRegistry.isMmoAdventure(g.to)) Below else WayOut
    }
  }
  val doorNames: Array[String] = doors.map { g =>
    if (WorldRegistry.isMmoAdventure(g.to)) Messages.t("Adventure")
    else if (WorldRegistry.mmoBuildingOf(g.to) == null) Messages.t("Way out") else ""
  }
  /** The zone's people who are someone (a quest giver, a keeper, a traveller). */
  val npcs: Array[Npc] = (0 until world.npcCount).map(world.npcAt).filter(_.who != null).toArray
  val campX: Array[Int] = world.camps.map(_.x).toArray
  val campY: Array[Int] = world.camps.map(_.y).toArray
  /** Each camp's mob's character id, 0 for one no character is known for. */
  val campMob: Array[Byte] = world.camps.map { c => val d = CharacterDef.mobNamed(c.mob); if (d == null) 0.toByte else d.id.id }.toArray
}

object ZoneMapMarks {
  // A door's kind: what its picture is
  final val Shop = 0
  final val Tavern = 1
  final val Bank = 2
  final val WayOut = 3
  /** A wonder's door down into its adventure (design/mmo.md, *Adventures*): a word, as the way out is. */
  final val Below = 4
}

/**
 * A zone's map's picture handed to the GPU a band of rows a frame ([[ZoneMaps.bands]], about
 * [[ZoneMaps.BandBytes]] each: a dozen frames for a zone four times as wide) in the frames after its world's
 * first, or the rest of it at once when the card is held up before it is all there ([[finish]]). Handed over
 * whole with the world's first frame, as it was, it was 2 to 3 ms of that frame (2026-12-12). The texture is
 * what one upload of every level made: the same texels. The render thread's.
 */
final class ZoneMapUpload(val picture: ZoneMapPicture, crisp: Boolean) {
  private val bands = ZoneMaps.bands(picture, ZoneMaps.BandBytes)
  private var at = 0
  private var tex: GLTexture = _
  private var buf: java.nio.ByteBuffer = _

  /** The texture, once it is all there; null until then. */
  def texture: GLTexture = if (done) tex else null
  def done: Boolean = tex != null && at == bands.length

  /** The next band to the GPU (the texture made with the first). */
  def step(): Unit = {
    if (tex == null) {
      tex = GLTexture.allocate(picture.texW, picture.texH, ZoneMaps.MipLevels, magnifyNearest = crisp)
      var most = 0
      var b = 0
      while (b < bands.length) { most = Math.max(most, (picture.texW >> bands(b)) * 4 * bands(b + 2)); b += 3 }
      buf = GLTexture.allocPixels(Math.max(4, most))
    }
    if (at < bands.length) {
      val level = bands(at); val y = bands(at + 1); val rows = bands(at + 2)
      val w = picture.texW >> level
      buf.clear()
      buf.put(picture.levels(level), y * w * 4, rows * w * 4).flip()
      GLTexture.upload(tex, level, 0, y, w, rows, buf)
      at += 3
    }
    if (at == bands.length && buf != null) { GLTexture.freePixels(buf); buf = null }
  }

  /** Whatever is left of it to the GPU now. */
  def finish(): Unit = while (!done) step()

  /** Given back, whether it was all there or not. */
  def dispose(): Unit = {
    if (buf != null) { GLTexture.freePixels(buf); buf = null }
    if (tex != null) { tex.dispose(); tex = null }
  }
}
