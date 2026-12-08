package com.gridgame.client.render

import com.gridgame.client.gl.{GLTexture, TextureRegion}
import com.gridgame.common.model.ItemType

/**
 * The pickups' art on the GPU: sprites/items.png (scripts/generate_items.py) as one texture, and a
 * TextureRegion for each item's frames and for the twinkle. The world's items and the HUD's
 * inventory are both drawn from it (ItemPainter), and the MMO's gold: a coin, and its chest shut and
 * open (ChestPainter, GoldPainter). The MMO's taverns' mug of beer is in an atlas of its own,
 * sprites/tavern.png, made the same way and loaded the same way the first time it is asked for (`mug`):
 * in items.png every cell would have moved for it.
 *
 * It is filtered as the characters and the terrain are, linearly and through two halvings: an item
 * is a texel a pixel at High on a HiDPI screen and under a third of that at Low, and without the
 * halvings its ink broke up and crawled as it bobbed. Its clear texels take the colour of the art
 * beside them first (GLTexture.padTransparentRings), so a sample at an item's edge, or a halving of
 * it, mixes the edge with its own colour and not with the black a PNG leaves in a clear texel. The
 * art keeps clear of its cell's edge (generate_items.MARGIN, which ItemSpritesTest holds it to), so
 * no halving mixes one cell with the next and the cells need no gutters.
 */
object ItemSprites {
  /** A cell of the atlas, in texels, and how many of them a row holds. */
  val Cell = 128
  val Cols = 4
  val Rows = 5

  /** The gem's frames: a turn of 45 degrees, which brings an eight-sided stone back to where it
    * began, so they loop. Every other item is one frame. */
  val GemFrames = 8

  /** The texels at every edge of a cell that the art keeps out of. */
  val Margin = 6

  // Where each thing is in the atlas, cells counted along the rows (generate_items.py)
  private val GemCell = 0
  private val HeartCell = 8
  private val StarCell = 9
  private val ShieldCell = 10
  private val FenceCell = 11
  private val TwinkleCell = 12
  // The MMO's gold (design/mmo.md, *Gold*): a coin, and the zone's chest shut and open
  private val CoinCell = 13
  private val ChestCell = 14
  private val ChestOpenCell = 15
  // The items added since (2026-12-07): a blood drop, a cross, an arrow
  private val BloodDropCell = 16
  private val CrossCell = 17
  private val ArrowCell = 18

  private val MipLevels = 2

  /** The first cell of an item's frames, and how many it has. */
  def firstCell(itemType: ItemType): Int = itemType match {
    case ItemType.Gem => GemCell
    case ItemType.Heart => HeartCell
    case ItemType.Star => StarCell
    case ItemType.Shield => ShieldCell
    case ItemType.Fence => FenceCell
    case ItemType.BloodDrop => BloodDropCell
    case ItemType.Cross => CrossCell
    case ItemType.Arrow => ArrowCell
  }

  def frames(itemType: ItemType): Int = if (itemType == ItemType.Gem) GemFrames else 1

  /** The twinkle's cell. */
  def twinkleCell: Int = TwinkleCell

  /** The gold's cells: a coin, the chest shut, the chest open. */
  def coinCell: Int = CoinCell
  def chestCell: Int = ChestCell
  def chestOpenCell: Int = ChestOpenCell

  /** The tavern's atlas: its cells, and the mug of beer's (generate_items.py's TAVERN_COLS, MUG). */
  val TavernCols = 1
  val TavernRows = 1
  private val MugCell = 0

  private var texture: GLTexture = _
  private var regions: Array[TextureRegion] = _
  private var loadFailed = false
  private var tavernTexture: GLTexture = _
  private var tavernRegions: Array[TextureRegion] = _
  private var tavernFailed = false

  /** An atlas of `cols` x `rows` cells, its clear texels padded and its halvings made as the items' are. */
  private def loadAtlas(path: String, cols: Int, rows: Int): GLTexture =
    GLTexture.decode(path) { (px, w, h) =>
      if (w != cols * Cell || h != rows * Cell)
        throw new RuntimeException(s"$path is ${w}x$h, not ${cols * Cell}x${rows * Cell}")
      // as far as the last halving and a linear sample of it reach
      GLTexture.padTransparentRings(px, w, h, Cell, Cell, 2 << MipLevels)
      val tex = GLTexture.allocate(w, h, MipLevels)
      GLTexture.upload(tex, 0, 0, 0, w, h, px)
      var src = px
      var level = 1
      var scratch: java.nio.ByteBuffer = null
      try {
        while (level <= MipLevels) {
          val lw = w >> level; val lh = h >> level
          val dst = GLTexture.allocPixels(lw * lh * 4)
          GLTexture.halve(src, lw * 2, lh * 2, dst)
          GLTexture.upload(tex, level, 0, 0, lw, lh, dst)
          if (scratch != null) GLTexture.freePixels(scratch)
          scratch = dst
          src = dst
          level += 1
        }
      } finally if (scratch != null) GLTexture.freePixels(scratch)
      tex
    }

  private def ensureLoaded(): Unit = {
    if (texture != null || loadFailed) return
    try {
      texture = loadAtlas("sprites/items.png", Cols, Rows)
      regions = Array.tabulate(Cols * Rows)(i => texture.region((i % Cols) * Cell, (i / Cols) * Cell, Cell, Cell))
    } catch {
      case e: Exception =>
        System.err.println(s"ItemSprites: failed to load sprites/items.png: ${e.getMessage}")
        loadFailed = true
        texture = null
        regions = null
    }
  }

  private def ensureTavernLoaded(): Unit = {
    if (tavernTexture != null || tavernFailed) return
    try {
      tavernTexture = loadAtlas("sprites/tavern.png", TavernCols, TavernRows)
      tavernRegions = Array.tabulate(TavernCols * TavernRows)(i =>
        tavernTexture.region((i % TavernCols) * Cell, (i / TavernCols) * Cell, Cell, Cell))
    } catch {
      case e: Exception =>
        System.err.println(s"ItemSprites: failed to load sprites/tavern.png: ${e.getMessage}")
        tavernFailed = true
        tavernTexture = null
        tavernRegions = null
    }
  }

  /** A glass mug of beer, its head frothing over the rim (design/mmo.md, *Taverns*): over a barkeep's plate,
    * on their card, in a drinker's hand. Its art is centred on its cell, as an item's is. Null if its atlas
    * couldn't be loaded. */
  def mug: TextureRegion = {
    ensureTavernLoaded()
    if (tavernRegions == null) null else tavernRegions(MugCell)
  }

  /** Frame `frame` of an item (any number: it wraps), or null if the atlas couldn't be loaded. */
  def region(itemType: ItemType, frame: Int): TextureRegion = {
    ensureLoaded()
    if (regions == null) return null
    val n = frames(itemType)
    regions(firstCell(itemType) + (if (n == 1) 0 else ((frame % n) + n) % n))
  }

  /** The twinkle: white, for the renderer to tint, turn and size. Null if the atlas couldn't be loaded. */
  def twinkle: TextureRegion = {
    ensureLoaded()
    if (regions == null) null else regions(TwinkleCell)
  }

  /** A gold coin, the HUD's sign for gold. Null if the atlas couldn't be loaded. */
  def coin: TextureRegion = {
    ensureLoaded()
    if (regions == null) null else regions(CoinCell)
  }

  /** The MMO's chest of gold, shut or `open`. Null if the atlas couldn't be loaded. */
  def chest(open: Boolean): TextureRegion = {
    ensureLoaded()
    if (regions == null) null else regions(if (open) ChestOpenCell else ChestCell)
  }

  def dispose(): Unit = {
    if (texture != null) texture.dispose()
    texture = null
    regions = null
    loadFailed = false
    if (tavernTexture != null) tavernTexture.dispose()
    tavernTexture = null
    tavernRegions = null
    tavernFailed = false
  }
}
