package com.gridgame.client.gl

import org.lwjgl.opengl.GL11._
import org.lwjgl.BufferUtils

import java.awt.font.FontRenderContext
import java.awt.image.BufferedImage
import java.awt.{Color, Font, FontMetrics, Graphics2D, RenderingHints}
import scala.collection.mutable

/**
 * Anti-aliased Unicode font renderer using Java AWT for glyph rasterization.
 *
 * Unlike a fixed baked ASCII atlas, glyphs are rasterized on demand and packed
 * into one or more GL texture pages, so any script the bundled fonts cover
 * (Latin, Simplified Chinese, Korean, ...) renders — this is what lets the
 * in-game HUD, player names, and chat display CJK text.
 *
 * Each requested code point is drawn with the first font in [[GLFontRenderer.fontChain]]
 * that can display it (Exo 2 for Latin, Noto Sans SC for Han, Noto Sans KR for
 * Hangul), so a single renderer mixes scripts on one baseline.
 *
 * Draw text as textured quads via [[SpriteBatch]]. The public API
 * (charHeight, drawText*, measureWidth) is unchanged from the previous ASCII-only
 * renderer, so existing call sites are untouched.
 *
 * `pixelScale` is how many framebuffer pixels a unit of the projection the text is drawn with
 * covers — 2 for the HUD on a HiDPI screen. Glyphs are rasterized at `fontSize * pixelScale`
 * pixels and drawn back at `fontSize` units, so they land on the screen one texel to a pixel.
 * Rasterized at `fontSize` and magnified, every piece of text on a HiDPI screen came out soft.
 * All sizes and metrics are in units, whatever the scale. Every draw also takes a `scale`, for
 * text drawn with another projection (the world's, which is zoomed) or animated in size.
 */
class GLFontRenderer(val fontSize: Int, val pixelScale: Float = 1f,
                     chain: Array[Font] = GLFontRenderer.fontChain, style: Int = Font.BOLD,
                     shared: GlyphPages = null) {
  import GLFontRenderer._

  private val rasterSize: Int = Math.max(1, Math.round(fontSize * pixelScale))
  /** Units per rasterized pixel. */
  private val unit: Float = fontSize.toFloat / rasterSize

  // Font fallback chain derived to this size. First font that canDisplay a
  // code point wins for that glyph.
  private val fonts: Array[Font] = chain.map(_.deriveFont(style, rasterSize.toFloat))

  // Shared graphics used only for measuring metrics.
  private val metricsG: Graphics2D = {
    val img = new BufferedImage(1, 1, BufferedImage.TYPE_INT_ARGB)
    img.createGraphics()
  }
  private val metricsByFont: Array[FontMetrics] = fonts.map(metricsG.getFontMetrics)

  // Common baseline + line box sized to the tallest font in the chain so mixed
  // Latin/CJK text shares a baseline and nothing clips.
  private val ascent: Int = metricsByFont.map(_.getAscent).max
  private val rasterCharHeight: Int = metricsByFont.map(_.getHeight).max + 2
  /** Height of a line, in units. */
  val charHeight: Int = Math.round(rasterCharHeight * unit)
  private val lineH: Float = rasterCharHeight * unit

  // Where the digits are inked, in units below the top of a line, measured with the hints they are
  // rasterized with
  private val digitInk =
    pickFont('0')._1.createGlyphVector(new FontRenderContext(null, true, true), "0123456789").getVisualBounds
  private val digitTop: Float = ((ascent + digitInk.getMinY) * unit).toFloat
  private val digitBottom: Float = ((ascent + digitInk.getMaxY) * unit).toFloat

  /**
   * Where to draw a line of digits so that their ink is centred on `y`, on a whole pixel so they stay
   * as sharp as they were rasterized. For a number that must sit inside a box: the line is much taller
   * than the digits, and they sit low in it, since every font in the chain shares the tallest one's
   * baseline — Noto's, which at 44 is 7 units below where Exo 2 alone would put its own.
   */
  def digitsCentredOn(y: Float): Float =
    Math.round((y - (digitTop + digitBottom) / 2) * pixelScale) / pixelScale

  /** A glyph's place in the atlas, and its advance and width in units. */
  private final class Glyph(val region: TextureRegion, val advance: Float, val width: Float)

  // Looked up once per character drawn, so the lookup must not allocate: Latin-1 (nearly
  // all HUD text) sits in a flat table, and everything else in a LongMap, which takes the
  // code point unboxed. The HashMap[Int, Glyph] this replaces boxed every CJK code point
  // and built a closure for its getOrElseUpdate default on every character.
  private val latinGlyphs = new Array[Glyph](256)
  private val glyphs = mutable.LongMap.empty[Glyph]

  // Where its glyphs are packed: pages of its own, or ones it shares with other fonts (the HUD's), so
  // that text in one beside text in another samples the same texture and is drawn in the same draw
  private val pages: GlyphPages = if (shared != null) shared else new GlyphPages()

  private def pickFont(cp: Int): (Font, FontMetrics) = {
    var i = 0
    while (i < fonts.length) {
      if (fonts(i).canDisplay(cp)) return (fonts(i), metricsByFont(i))
      i += 1
    }
    (fonts(0), metricsByFont(0))
  }

  private def rasterize(cp: Int): Glyph = {
    val (font, fm) = pickFont(cp)
    val advance = math.max(0, fm.charWidth(cp))
    val gw = math.max(1, advance)
    val gh = rasterCharHeight

    // Rasterize the single glyph to a transparent ARGB tile.
    val img = new BufferedImage(gw, gh, BufferedImage.TYPE_INT_ARGB)
    val g = img.createGraphics()
    g.setRenderingHint(RenderingHints.KEY_TEXT_ANTIALIASING, RenderingHints.VALUE_TEXT_ANTIALIAS_ON)
    g.setRenderingHint(RenderingHints.KEY_FRACTIONALMETRICS, RenderingHints.VALUE_FRACTIONALMETRICS_ON)
    g.setRenderingHint(RenderingHints.KEY_RENDERING, RenderingHints.VALUE_RENDER_QUALITY)
    g.setFont(font)
    g.setColor(Color.WHITE)
    if (cp != ' '.toInt) g.drawString(new String(Character.toChars(cp)), 0, ascent)
    g.dispose()

    pages.place(gw, gh)
    val page = pages.placedPage
    uploadGlyph(page, pages.placedX, pages.placedY, img)
    val region = page.region(pages.placedX, pages.placedY, gw, gh)

    new Glyph(region, advance * unit, gw * unit)
  }

  private def uploadGlyph(page: GLTexture, x: Int, y: Int, img: BufferedImage): Unit = {
    val w = img.getWidth
    val h = img.getHeight
    val px = img.getRGB(0, 0, w, h, null, 0, w)
    val buf = BufferUtils.createByteBuffer(w * h * 4)
    var i = 0
    while (i < px.length) {
      val p = px(i)
      buf.put(((p >> 16) & 0xFF).toByte) // r
        .put(((p >> 8) & 0xFF).toByte)   // g
        .put((p & 0xFF).toByte)          // b
        .put(((p >> 24) & 0xFF).toByte)  // a
      i += 1
    }
    buf.flip()
    glBindTexture(GL_TEXTURE_2D, page.id)
    glTexSubImage2D(GL_TEXTURE_2D, 0, x, y, w, h, GL_RGBA, GL_UNSIGNED_BYTE, buf)
  }

  private def glyph(cp: Int): Glyph = {
    if (cp >= 0 && cp < 256) {
      var g = latinGlyphs(cp)
      if (g == null) { g = rasterize(cp); latinGlyphs(cp) = g }
      g
    } else {
      var g = glyphs.getOrNull(cp.toLong)
      if (g == null) { g = rasterize(cp); glyphs.update(cp.toLong, g) }
      g
    }
  }

  /**
   * Pre-rasterize a set of code points (e.g. every glyph in the active language
   * catalog) so the first frame that shows them doesn't hitch. Must be called on
   * the GL thread.
   */
  def prewarm(codepoints: Array[Int]): Unit = {
    var i = 0
    while (i < codepoints.length) { glyph(codepoints(i)); i += 1 }
  }

  /** Draw text using a SpriteBatch. Returns the total width drawn. */
  def drawText(batch: SpriteBatch, text: String, x: Float, y: Float,
               r: Float = 1f, g: Float = 1f, b: Float = 1f, a: Float = 1f, scale: Float = 1f): Float = {
    var cx = x
    var i = 0
    val h = lineH * scale
    while (i < text.length) {
      val cp = text.codePointAt(i)
      i += Character.charCount(cp)
      val gl = glyph(cp)
      if (gl.advance > 0) batch.draw(gl.region, cx, y, gl.width * scale, h, r, g, b, a)
      cx += gl.advance * scale
    }
    cx - x
  }

  /** Draw text with a dark drop shadow for readability. */
  def drawTextShadow(batch: SpriteBatch, text: String, x: Float, y: Float,
                     r: Float = 1f, g: Float = 1f, b: Float = 1f, a: Float = 1f, scale: Float = 1f): Float = {
    val offset = Math.max(1f, fontSize / 16f) * scale
    drawText(batch, text, x + offset, y + offset, 0f, 0f, 0f, a * 0.6f, scale)
    drawText(batch, text, x, y, r, g, b, a, scale)
  }

  /** Draw outlined text (text with dark outline for strong readability).
   * Single-pass: iterates string once, drawing 5 quads per glyph (4 outline + 1 foreground). */
  def drawTextOutlined(batch: SpriteBatch, text: String, x: Float, y: Float,
                       r: Float = 1f, g: Float = 1f, b: Float = 1f, a: Float = 1f, scale: Float = 1f): Float =
    outlined(batch, text, x, y, r, g, b, a, scale, Math.max(1f, fontSize / 24f) * scale, a * 0.7f, 4)

  /**
   * Text with a heavy outline — eight copies round it rather than four, twice as far out and
   * darker — for text that floats over the world itself, where it can land on snow as easily
   * as on shadow. A damage number in the four-copy outline, pale yellow on a snowfield, all but
   * disappeared.
   */
  def drawTextOutlinedHeavy(batch: SpriteBatch, text: String, x: Float, y: Float,
                            r: Float, g: Float, b: Float, a: Float, scale: Float = 1f): Float =
    outlined(batch, text, x, y, r, g, b, a, scale, Math.max(1.5f, fontSize * 0.075f) * scale, a * 0.9f, 8)

  private def outlined(batch: SpriteBatch, text: String, x: Float, y: Float,
                       r: Float, g: Float, b: Float, a: Float, scale: Float,
                       o: Float, oa: Float, copies: Int): Float = {
    val ch = lineH * scale
    val d = o * 0.7071f
    var cx = x
    var i = 0
    while (i < text.length) {
      val cp = text.codePointAt(i)
      i += Character.charCount(cp)
      val gl = glyph(cp)
      if (gl.advance > 0) {
        val region = gl.region
        val wF = gl.width * scale
        batch.draw(region, cx - o, y, wF, ch, 0f, 0f, 0f, oa)
        batch.draw(region, cx + o, y, wF, ch, 0f, 0f, 0f, oa)
        batch.draw(region, cx, y - o, wF, ch, 0f, 0f, 0f, oa)
        batch.draw(region, cx, y + o, wF, ch, 0f, 0f, 0f, oa)
        if (copies > 4) {
          batch.draw(region, cx - d, y - d, wF, ch, 0f, 0f, 0f, oa)
          batch.draw(region, cx + d, y - d, wF, ch, 0f, 0f, 0f, oa)
          batch.draw(region, cx - d, y + d, wF, ch, 0f, 0f, 0f, oa)
          batch.draw(region, cx + d, y + d, wF, ch, 0f, 0f, 0f, oa)
        }
        batch.draw(region, cx, y, wF, ch, r, g, b, a)
      }
      cx += gl.advance * scale
    }
    cx - x
  }

  /** Measure the width of a string, in units. */
  def measureWidth(text: String, scale: Float = 1f): Float = {
    var w = 0f
    var i = 0
    while (i < text.length) {
      val cp = text.codePointAt(i)
      i += Character.charCount(cp)
      w += glyph(cp).advance
    }
    w * scale
  }

  /** Free its pages, unless it shares them: then they are their owner's to free. */
  def dispose(): Unit = if (shared == null) pages.dispose()
}

/**
 * Pages of glyphs, shelf-packed and grown a page at a time, which one font or several fill: fonts that
 * share them draw from the same texture, so the HUD's text in its five sizes, beside one another, is
 * one draw where it was a draw at every change of size. Only the render thread uses them.
 */
final class GlyphPages(val dim: Int = 1024) {
  private val Pad = 2
  private val pages = scala.collection.mutable.ArrayBuffer[GLTexture]()
  private var penX = Pad
  private var penY = Pad
  private var rowH = 0
  // Where the last [[place]] put its picture
  private[gl] var placedPage: GLTexture = _
  private[gl] var placedX = 0
  private[gl] var placedY = 0

  /** Room for a picture `w` x `h` texels: on the shelf, on a new one, or on a new page. */
  private[gl] def place(w: Int, h: Int): Unit = {
    if (pages.isEmpty) newPage()
    if (penX + w + Pad > dim) { penX = Pad; penY += rowH + Pad; rowH = 0 }
    if (penY + h + Pad > dim) newPage()
    placedPage = pages.last
    placedX = penX
    placedY = penY
    penX += w + Pad
    rowH = math.max(rowH, h)
  }

  private def newPage(): Unit = {
    pages += GLTexture.createEmpty(dim, dim, nearest = false)
    penX = Pad
    penY = Pad
    rowH = 0
  }

  /** How many pages it has. */
  def count: Int = pages.length

  def dispose(): Unit = { pages.foreach(_.dispose()); pages.clear() }
}

object GLFontRenderer {
  /** Every printable character of ASCII: what a player's name, a number and most of a HUD are
    * written in, for a font to [[GLFontRenderer.prewarm]] whatever the language's own catalog holds. */
  val Ascii: Array[Int] = (32 to 126).toArray

  /** What a number is written with: the digits, and the signs and letters that go with one (a
    * minus as it is typeset, a times, a second's s, a thousand's k). */
  val Figures: Array[Int] = "0123456789 +-\u2212\u00d7%.,:/!?xskKmM".codePoints().toArray

  private def loadFont(resource: String): Option[Font] =
    try {
      val stream = getClass.getResourceAsStream(resource)
      if (stream == null) None
      else {
        val f = Font.createFont(Font.TRUETYPE_FONT, stream)
        stream.close()
        Some(f)
      }
    } catch { case _: Exception => None }

  /**
   * Ordered font fallback chain, loaded once from bundled TTFs. Exo 2 (Latin)
   * first for its game aesthetic, then Noto Sans SC (Han) and KR (Hangul) for
   * CJK coverage. Falls back to system sans-serif if a resource is missing.
   */
  val fontChain: Array[Font] = {
    val chain = Seq(
      loadFont("/fonts/Exo2-Bold.ttf"),
      loadFont("/fonts/NotoSansSC-i18n.ttf"),
      loadFont("/fonts/NotoSansKR-i18n.ttf")
    ).flatten.toArray
    if (chain.isEmpty) Array(new Font(Font.SANS_SERIF, Font.BOLD, 16)) else chain
  }

  /** Primary (Latin) font — retained for any callers that want a base AWT font. */
  val gameFont: Font = fontChain.head

  /**
   * Exo 2 Black first, for the HUD's numbers, as the menus' stat tiles set theirs (`.stat-value`). Its
   * own weight is the black, so it is derived plain: derived bold, AWT would thicken it again.
   */
  val blackChain: Array[Font] = {
    val black = loadFont("/fonts/Exo2-Black.ttf").toArray
    if (black.isEmpty) fontChain else black ++ fontChain.tail
  }
}
