package com.gridgame.client.render

import com.gridgame.common.Constants
import com.gridgame.common.model.Tile
import com.gridgame.client.gl.{GLTexture, SpriteBatch, TextureRegion}


/**
 * The tile atlas on the GPU: sprites/tiles.png as one texture, a TextureRegion per tile and frame
 * (whole, or with the empty rows above its art trimmed off), and [[drawDiamond]] for the ground.
 *
 * It is filtered as the characters are, linearly and through two halvings, so the terrain's lines
 * and outlines come out as smooth as theirs at any scale. Picked a texel per pixel, at the 80 texels
 * to 64 or 128 pixels a cell is drawn at, every line was a staircase of doubled and dropped texels.
 * Filtered, a pixel reads a little round its texel, so each cell is laid in a slot of its own with a
 * gutter of its own border texels round it, and its transparent texels take the colour of the art
 * beside them: a sample at the edge of a cell, or a halving of one, never reads the cell next to it in
 * the atlas or the black a PNG leaves in a clear texel. Without them every corner of the ground's
 * diamonds carried a dark dash.
 */
object GLTileRenderer {
  private val cellW = Constants.TILE_ATLAS_CELL_W  // 80
  private val cellH = Constants.TILE_ATLAS_CELL_H  // 112
  // Each cell's slot in the texture: the cell, and a gutter round it as wide as the halvings need
  // (a texel of the last one)
  private val MipLevels = 2
  private val Gutter = 1 << MipLevels
  private val slotW = cellW + 2 * Gutter
  private val slotH = cellH + 2 * Gutter
  // The PNG is one row of tiles, an id its column; the texture wraps them into as few bands as keep
  // it inside 4096 texels across, each band a tile's frames down, the tiles shared evenly between
  // them (55 in one row are 4840 texels, more than the oldest GPUs this runs on will take): `bandsFor`
  private[render] val MaxAcross = 4096
  private var perBand = MaxAcross / slotW

  /** How the atlas lays `tiles` tiles' slots: as few bands as keep every band within [[MaxAcross]] texels, and
    * the tiles shared evenly among them, (bands, tiles a band). Worked out from the slots a band holds (46): from
    * the texels the tiles come to, as it was until 2026-12-12, 139 tiles were three bands of 47, 4,136 texels across,
    * and 93 and 185 the same, where the 140 of the world's fourteen zones are four bands of 35 either way (a zone
    * brings six to eight; tiles to 254 fit a map's byte: `TileAtlasTest`). */
  private[render] def bandsFor(tiles: Int): (Int, Int) = {
    val most = MaxAcross / slotW
    val bands = Math.max(1, (tiles + most - 1) / most)
    (bands, (tiles + bands - 1) / bands)
  }

  /** The texels across one band of `tiles` tiles' slots is: the texture's width. */
  private[render] def bandTexels(tiles: Int): Int = bandsFor(tiles)._2 * slotW
  @inline private def slotX(id: Int): Int = (id % perBand) * slotW
  @inline private def slotY(id: Int, frame: Int): Int = ((id / perBand) * numFrames + frame) * slotH

  private var texture: GLTexture = _
  private var numTiles: Int = 0
  private var numFrames: Int = 1
  // regions(tileId)(frame) = TextureRegion
  private var regions: Array[Array[TextureRegion]] = _
  // Same cells with the empty rows above the artwork cut off, plus how much was cut.
  // A flat ground tile only paints the bottom 40 of its 112 atlas rows, so drawing the
  // whole cell rasterizes (and alpha-blends) nearly 3x the pixels it needs to — and ground
  // covers the entire screen. Trimming is pixel-identical and is measured per frame at
  // load time, so it follows whatever generate_tiles.py produces.
  private var trimmed: Array[Array[TextureRegion]] = _
  private var trimTopPx: Array[Array[Float]] = _
  // The columns after the tiles' own are the cliffs' pieces (Cliffs in common/model): each drawn
  // where it lies in its cell, as the box round its art and a texel more. Most of a piece's cell is
  // clear, so only that box is in the texture, the boxes packed on shelves under the tiles' bands:
  // in cells of their own, as the tiles are, 224 pieces took 12MB of it, and packed they take 5.
  // (column - firstPiece)(frame): the region, where it goes in the display cell, and where the
  // corner of its cell would be in the texture (for a whole top, drawn as its diamond)
  private var firstPiece = 0
  private var pieces: Array[Array[TextureRegion]] = _
  private var pieceX: Array[Array[Float]] = _
  private var pieceY: Array[Array[Float]] = _
  private var pieceW: Array[Array[Float]] = _
  private var pieceH: Array[Array[Float]] = _
  private var pieceCellX: Array[Array[Int]] = _
  private var pieceCellY: Array[Array[Int]] = _

  // One texel in texture coordinates, for drawing a flat tile as exactly its diamond
  private var texelU = 0f
  private var texelV = 0f
  // The diamond a tile stands on, in a cell's texels: centred on column 40, from row 72 to row 112
  private val centerCol = cellW / 2
  private val bottomRow = cellH
  private val midRow = cellH - Constants.ISO_HALF_H * 2
  private val topRow = cellH - Constants.ISO_HALF_H * 4

  private def ensureLoaded(): Unit = {
    if (texture != null) return
    try {
      // Row of the first non-transparent pixel in each (tile, frame) cell.
      var contentTop: Array[Array[Int]] = null
      // The box round each piece's art, in its cell's texels: left, top, right and bottom (past them)
      var box: Array[Array[Array[Int]]] = null
      // Where each piece's box is put in the texture: its slot's corner
      var slotAtX: Array[Array[Int]] = null
      var slotAtY: Array[Array[Int]] = null
      texture = GLTexture.decode("sprites/tiles.png") { (px, w, h) =>
        val columns = (w / cellW).max(1)
        val nf = (h / cellH).max(1)
        // the tiles' own columns, then the pieces'
        val nt = Math.min(columns, Tile.all.size)
        numTiles = nt
        numFrames = nf
        val (bands, across) = bandsFor(nt)
        perBand = across
        contentTop = Array.ofDim[Int](nt, nf)
        firstPiece = nt
        box = Array.ofDim[Int](columns - firstPiece, nf, 4)
        var pc = firstPiece
        while (pc < columns) {
          var f = 0
          while (f < nf) {
            var l = cellW; var t = cellH; var r = 0; var b = 0
            var row = 0
            while (row < cellH) {
              val y = f * cellH + row
              var col = 0
              while (col < cellW) {
                if (px.get(((y.toLong * w + pc * cellW + col) * 4 + 3).toInt) != 0) {
                  if (col < l) l = col
                  if (col + 1 > r) r = col + 1
                  if (row < t) t = row
                  if (row + 1 > b) b = row + 1
                }
                col += 1
              }
              row += 1
            }
            val bx = box(pc - firstPiece)(f)
            if (r > l) {
              // a texel more all round, where the cell has one: an edge's fade is the piece's own
              bx(0) = Math.max(0, l - 1); bx(1) = Math.max(0, t - 1)
              bx(2) = Math.min(cellW, r + 1); bx(3) = Math.min(cellH, b + 1)
            }
            f += 1
          }
          pc += 1
        }
        var id = 0
        while (id < nt) {
          var f = 0
          while (f < nf) {
            var row = 0
            var found = -1
            while (row < cellH && found < 0) {
              val y = f * cellH + row
              var col = 0
              while (col < cellW && found < 0) {
                // RGBA8: alpha is the 4th byte of each pixel
                if (px.get(((y.toLong * w + id * cellW + col) * 4 + 3).toInt) != 0) found = row
                col += 1
              }
              row += 1
            }
            contentTop(id)(f) = if (found < 0) 0 else found
            f += 1
          }
          id += 1
        }
        // Clear texels take the colour of the art beside them, as far as a halving reaches: the
        // ground is drawn as exact diamonds with blending off, and a flat tile's edge is a staircase
        // crossing the diamond's true edge, so the pixels just inside it read texels just outside
        GLTexture.padTransparentRings(px, w, h, cellW, cellH, 2 * Gutter)
        // The pieces' boxes, on shelves under the tiles' bands, the tallest first (a shelf is as tall
        // as its first): each in a slot with the same gutter round it, its sides whole numbers of the
        // last halving's texels
        val texW = perBand * slotW
        val np = columns - firstPiece
        @inline def whole(v: Int): Int = (v + Gutter - 1) / Gutter * Gutter
        slotAtX = Array.ofDim[Int](np, nf)
        slotAtY = Array.ofDim[Int](np, nf)
        val order = (for (c <- 0 until np; f <- 0 until nf if box(c)(f)(2) > box(c)(f)(0)) yield (c, f))
          .sortBy { case (c, f) => (-(box(c)(f)(3) - box(c)(f)(1)), c, f) }
        var shelfY = bands * nf * slotH
        var shelfH = 0
        var penX = 0
        for ((c, f) <- order) {
          val b = box(c)(f)
          val sw = whole(b(2) - b(0) + 2 * Gutter); val sh = whole(b(3) - b(1) + 2 * Gutter)
          if (penX + sw > texW) { shelfY += shelfH; shelfH = 0; penX = 0 }
          if (shelfH == 0) shelfH = sh
          slotAtX(c)(f) = penX; slotAtY(c)(f) = shelfY
          penX += sw
        }
        // Each cell into its slot, the gutter round it its own border texels again, and its halvings,
        // a slot at a time: the slots line up with every halving, so a slot's are the atlas's there
        val tex = GLTexture.allocate(texW, shelfY + shelfH, MipLevels)
        val levels = Array.tabulate(MipLevels + 1)(l => GLTexture.allocPixels((slotW >> l) * (slotH >> l) * 4))
        try {
          // in the decoded pixels' byte order, so a texel is copied as an int and comes out as it went in
          levels(0).order(px.order())
          var f = 0
          while (f < nf) {
            var t = 0
            while (t < nt) {
              val slot = levels(0)
              var sy = 0
              while (sy < slotH) {
                val cy = Math.max(0, Math.min(cellH - 1, sy - Gutter))
                var sx = 0
                while (sx < slotW) {
                  val cx = Math.max(0, Math.min(cellW - 1, sx - Gutter))
                  slot.putInt((sy * slotW + sx) * 4, px.getInt(((f * cellH + cy) * w + t * cellW + cx) * 4))
                  sx += 1
                }
                sy += 1
              }
              var l = 0
              while (l <= MipLevels) {
                if (l > 0) GLTexture.halve(levels(l - 1), slotW >> (l - 1), slotH >> (l - 1), levels(l))
                GLTexture.upload(tex, l, slotX(t) >> l, slotY(t, f) >> l, slotW >> l, slotH >> l, levels(l))
                l += 1
              }
              t += 1
            }
            f += 1
          }
          // and each piece's box into its own, the same way
          for ((c, f) <- order) {
            val b = box(c)(f)
            val bw = b(2) - b(0); val bh = b(3) - b(1)
            val sw = whole(bw + 2 * Gutter); val sh = whole(bh + 2 * Gutter)
            val slot = levels(0)
            var sy = 0
            while (sy < sh) {
              val cy = b(1) + Math.max(0, Math.min(bh - 1, sy - Gutter))
              var sx = 0
              while (sx < sw) {
                val cx = b(0) + Math.max(0, Math.min(bw - 1, sx - Gutter))
                slot.putInt((sy * sw + sx) * 4, px.getInt(((f * cellH + cy) * w + (firstPiece + c) * cellW + cx) * 4))
                sx += 1
              }
              sy += 1
            }
            var l = 0
            while (l <= MipLevels) {
              if (l > 0) GLTexture.halve(levels(l - 1), sw >> (l - 1), sh >> (l - 1), levels(l))
              GLTexture.upload(tex, l, slotAtX(c)(f) >> l, slotAtY(c)(f) >> l, sw >> l, sh >> l, levels(l))
              l += 1
            }
          }
        } finally levels.foreach(GLTexture.freePixels)
        tex
      }
      texelU = 1f / texture.width
      texelV = 1f / texture.height
      regions = Array.tabulate(numTiles) { id =>
        Array.tabulate(numFrames) { frame =>
          texture.region(slotX(id) + Gutter, slotY(id, frame) + Gutter, cellW, cellH)
        }
      }
      // Atlas cells are 2x the display cell, so an atlas row is half a display pixel.
      val atlasToDisplay = Constants.TILE_CELL_HEIGHT.toFloat / cellH
      trimmed = Array.tabulate(numTiles) { id =>
        Array.tabulate(numFrames) { frame =>
          val top = if (contentTop == null) 0 else contentTop(id)(frame)
          texture.region(slotX(id) + Gutter, slotY(id, frame) + Gutter + top, cellW, cellH - top)
        }
      }
      trimTopPx = Array.tabulate(numTiles) { id =>
        Array.tabulate(numFrames) { frame =>
          val top = if (contentTop == null) 0 else contentTop(id)(frame)
          top * atlasToDisplay
        }
      }
      val np = box.length
      pieces = Array.tabulate(np) { c =>
        Array.tabulate(numFrames) { frame =>
          val b = box(c)(frame)
          if (b(2) <= b(0)) null
          else texture.region(slotAtX(c)(frame) + Gutter, slotAtY(c)(frame) + Gutter, b(2) - b(0), b(3) - b(1))
        }
      }
      pieceCellX = Array.tabulate(np)(c => Array.tabulate(numFrames)(f => slotAtX(c)(f) + Gutter - box(c)(f)(0)))
      pieceCellY = Array.tabulate(np)(c => Array.tabulate(numFrames)(f => slotAtY(c)(f) + Gutter - box(c)(f)(1)))
      pieceX = Array.tabulate(np)(c => Array.tabulate(numFrames)(f => box(c)(f)(0) * atlasToDisplay))
      pieceY = Array.tabulate(np)(c => Array.tabulate(numFrames)(f => box(c)(f)(1) * atlasToDisplay))
      pieceW = Array.tabulate(np)(c => Array.tabulate(numFrames)(f => (box(c)(f)(2) - box(c)(f)(0)) * atlasToDisplay))
      pieceH = Array.tabulate(np)(c => Array.tabulate(numFrames)(f => (box(c)(f)(3) - box(c)(f)(1)) * atlasToDisplay))
    } catch {
      case e: Exception =>
        System.err.println(s"GLTileRenderer: Failed to load tiles.png: ${e.getMessage}")
        numTiles = 0
        numFrames = 1
        regions = Array.empty
        trimmed = Array.empty
        trimTopPx = Array.empty
        pieces = Array.empty
    }
  }

  /**
   * One of the cliffs' pieces (atlas column `column`, frame `frame`: Cliffs in common/model) where it
   * lies in its cell, the cell's display rectangle having its top left corner at (cellLeft, cellTop).
   */
  def drawPiece(batch: SpriteBatch, column: Int, frame: Int, cellLeft: Float, cellTop: Float, light: Float): Unit = {
    ensureLoaded()
    val c = column - firstPiece
    if (c < 0 || c >= pieces.length) return
    val region = pieces(c)(frame)
    if (region != null) batch.draw(region, cellLeft + pieceX(c)(frame), cellTop + pieceY(c)(frame), pieceW(c)(frame),
      pieceH(c)(frame), light, light, light, 1f)
  }

  // How far a whole top is drawn past its two near edges, in cells: under whatever is drawn after it
  private val TopUnder = 0.05f

  /**
   * The whole top of a cell of a cliff (atlas column `column`, frame `frame`), `height` display units
   * above the middle (sx, sy) of the diamond it stands on: drawn as exactly its diamond, as the
   * ground is, so a plateau of them covers each pixel once, but a little past its two near edges,
   * under the pieces and the tops drawn after it. Its art is one flat colour to well past its edge.
   */
  def drawTop(batch: SpriteBatch, column: Int, frame: Int, height: Float, sx: Float, sy: Float, light: Float): Unit = {
    ensureLoaded()
    val c = column - firstPiece
    if (c < 0 || c >= pieces.length) return
    val f = frame % numFrames
    if (pieces(c)(f) == null) return
    val hw = Constants.ISO_HALF_W.toFloat; val hh = Constants.ISO_HALF_H.toFloat
    val cy = sy - height
    val ex = hw * TopUnder; val ey = hh * TopUnder
    // the same diamond in the cell's texels: twice the display's units, its middle the height above
    // the middle of the cell's own
    val u0 = (pieceCellX(c)(f) + centerCol) * texelU
    val v0 = (pieceCellY(c)(f) + midRow - 2f * height) * texelV
    val tu = 2f * hw * texelU; val tv = 2f * hh * texelV
    batch.drawQuad(texture,
      sx - hw - ex, cy + ey, u0 - tu * (1 + TopUnder), v0 + tv * TopUnder,
      sx, cy - hh, u0, v0 - tv,
      sx + hw + ex, cy + ey, u0 + tu * (1 + TopUnder), v0 + tv * TopUnder,
      sx, cy + hh + 2 * ey, u0, v0 + tv * (1 + 2 * TopUnder),
      light, light, light, 1f)
  }

  /**
   * Draw a flat tile — ground or a pool — as exactly its diamond: corners left (xl, ym), top
   * (xc, yt), right (xr, ym) and bottom (xc, yb) on screen, each on the matching corner of the
   * tile's diamond in the atlas. Drawn as the cell's bounding rectangle instead, as the ground
   * used to be, every pixel of the ground was shaded and blended twice, since each tile's
   * transparent corners lie under its neighbours. Neighbours built from the same corner floats
   * meet exactly, so the ground can be drawn with blending off.
   */
  def drawDiamond(batch: SpriteBatch, tileId: Int, frame: Int,
                  xl: Float, xc: Float, xr: Float, yt: Float, ym: Float, yb: Float): Unit = {
    ensureLoaded()
    if (numTiles == 0) return
    val id = if (tileId >= 0 && tileId < numTiles) tileId else 0
    val f = frame % numFrames
    val u0 = (slotX(id) + Gutter) * texelU
    val v0 = (slotY(id, f) + Gutter) * texelV
    batch.drawQuad(texture,
      xl, ym, u0, v0 + midRow * texelV,
      xc, yt, u0 + centerCol * texelU, v0 + topRow * texelV,
      xr, ym, u0 + cellW * texelU, v0 + midRow * texelV,
      xc, yb, u0 + centerCol * texelU, v0 + bottomRow * texelV)
  }

  def getNumFrames: Int = {
    ensureLoaded()
    numFrames
  }

  def getTileRegion(tileId: Int, frame: Int): TextureRegion = {
    ensureLoaded()
    if (regions.isEmpty) return null
    val id = if (tileId >= 0 && tileId < numTiles) tileId else 0
    val f = frame % numFrames
    regions(id)(f)
  }

  def getTileRegion(tileId: Int): TextureRegion = getTileRegion(tileId, 0)

  /**
   * Cell region with the transparent rows above the artwork removed. Pair with
   * [[getTrimTopPx]], which says how far down the display cell the returned region starts.
   */
  def getTrimmedRegion(tileId: Int, frame: Int): TextureRegion = {
    ensureLoaded()
    if (trimmed == null || trimmed.isEmpty) return null
    val id = if (tileId >= 0 && tileId < numTiles) tileId else 0
    trimmed(id)(frame % numFrames)
  }

  /** Display-space pixels of empty space trimmed off the top of a cell. */
  def getTrimTopPx(tileId: Int, frame: Int): Float = {
    ensureLoaded()
    if (trimTopPx == null || trimTopPx.isEmpty) return 0f
    val id = if (tileId >= 0 && tileId < numTiles) tileId else 0
    trimTopPx(id)(frame % numFrames)
  }

  def getTexture: GLTexture = {
    ensureLoaded()
    texture
  }

  def dispose(): Unit = {
    if (texture != null) {
      texture.dispose()
      texture = null
      regions = null
      trimmed = null
      trimTopPx = null
      pieces = null
    }
  }
}
