package com.gridgame.client.render.projectiles

import com.gridgame.common.model.Projectile
import com.gridgame.client.gl.ShapeBatch
import GLProjectileRenderers.Renderer
import ProjectileKit._
import Silhouettes._

/**
 * Shafts flying point-first (flyingShaft): arrows, darts, spears, thorns, shards of ice and crystal, the
 * void lance; and the Serpent's spit of venom. Each is its thrower's: the Ranger's red-fletched arrows,
 * the Centaur's barred hawk feathers and bronze, the arrow item's orange; the Valkyrie's spear winged
 * like her helm and the Centaur's javelin with its red tassel; the Chameleon's blowpipe dart with its
 * tuft changing colour, the Assassin's kunai on its red ribbon, the Stymphalian Bird's bronze feather;
 * the Druid's briar thorn, the Thornweaver's rose and the Treant's stake; the Cryomancer's icicle, the
 * Frostbite's jaws, the Glacier's chunk with its gem, the Shardling's crystal; the Voidwalker's lance of
 * starry void.
 *
 * A look is authored once in a local frame (+x the point, +y across) as convex Parts, its first `inkN`
 * the silhouette: those are pushed out by the ink's width and filled in its ink first (`fillFat`), then
 * every part is filled over them, so the whole is inked as one in half the vertices a stroke round each
 * part was. It is lit from the upper left at every heading: the frame is mirrored across the flight
 * (`flipOf`) so its -y side is always the side toward the light.
 */
private[render] object Shafts {
  final val SHF_SPEAR = 0
  final val SHF_ARROW = 1
  final val SHF_DART = 2
  final val SHF_THORN = 3
  final val SHF_PARROW = 4
  final val SHF_ICE = 5
  final val SHF_LANCE = 6
  final val SHF_CARROW = 7    // the Centaur's arrow
  final val SHF_IARROW = 8    // the arrow item's
  final val SHF_QUILL = 9     // the Stymphalian Bird's bronze feather
  final val SHF_KUNAI = 10    // the Assassin's
  final val SHF_JAVELIN = 11  // the Centaur's spear
  final val SHF_ROSE = 12     // the Thornweaver's thorn
  final val SHF_STAKE = 13    // the Treant's
  final val SHF_FANG = 14     // the Frostbite's bite
  final val SHF_CHUNK = 15    // the Glacier's
  final val SHF_CRYSTAL = 16  // the Shardling's
  final val SHF_AMBER = 17    // the Adbot's: the Shardling's crystal as an advertisement's amber flash

  // ── Ink filled behind ──

  private val _ix = new Array[Float](64)
  private val _iy = new Array[Float](64)
  private val _enx = new Array[Float](64)
  private val _eny = new Array[Float](64)

  /**
   * Fill the convex polygon (xs, ys, n) pushed out `w` all round, in one colour: an ink filled behind what
   * is drawn over it, n vertices where a stroke round it is 2n (and a third of the indices). Its corners
   * are mitred, at most 2.6 w out, so a needle's point keeps its ink without a spike.
   */
  private[projectiles] def fillFat(sb: ShapeBatch, xs: Array[Float], ys: Array[Float], n: Int, w: Float,
                                   r: Float, g: Float, b: Float, a: Float): Unit = {
    if (n < 3 || a <= 0.01f) return
    var area = 0f
    var i = 0
    while (i < n) { val j = if (i == n - 1) 0 else i + 1; area += xs(i) * ys(j) - xs(j) * ys(i); i += 1 }
    val sg = if (area >= 0f) 1f else -1f
    i = 0
    while (i < n) {
      val j = if (i == n - 1) 0 else i + 1
      val dx = xs(j) - xs(i); val dy = ys(j) - ys(i)
      val l = Math.sqrt(dx * dx + dy * dy).toFloat
      if (l > 1e-4f) { _enx(i) = sg * dy / l; _eny(i) = -sg * dx / l } else { _enx(i) = 0f; _eny(i) = 0f }
      i += 1
    }
    i = 0
    while (i < n) {
      val p = if (i == 0) n - 1 else i - 1
      var ax = _enx(p); var ay = _eny(p); var bx = _enx(i); var by = _eny(i)
      if (ax == 0f && ay == 0f) { ax = bx; ay = by }
      if (bx == 0f && by == 0f) { bx = ax; by = ay }
      val d = Math.max(0.3f, 1f + ax * bx + ay * by)
      val k = w / d
      _ix(i) = xs(i) + (ax + bx) * k; _iy(i) = ys(i) + (ay + by) * k
      i += 1
    }
    sb.fillPolygon(_ix, _iy, n, r, g, b, a)
  }

  /** Which way across the flight the frame is mirrored, so local -y is the side toward the light. */
  @inline private[projectiles] def flipOf(ndx: Float, ndy: Float): Float =
    if (-ndy * KEY_LIGHT_X + ndx * KEY_LIGHT_Y > 0f) -1f else 1f

  /** A local point of a shaft's frame, mirrored by `flip`, into (_ptX, _ptY). */
  @inline private def lp(lx: Float, ly: Float, cx: Float, cy: Float, ndx: Float, ndy: Float, s: Float, flip: Float): Unit =
    dirPoint(lx, ly * flip, cx, cy, ndx, ndy, s)

  /** A look: its parts in drawing order, the first `inkN` its silhouette, inked in (ir, ig, ib); those before
    * `fillFrom` are only its ink (a blade's whole outline, filled by its two faces side by side), so nothing
    * is filled twice over. */
  private final class Look(val parts: Array[Part], val inkN: Int, val ir: Float, val ig: Float, val ib: Float,
                           val fillFrom: Int = 0)

  private def inkLook(sb: ShapeBatch, l: Look, cx: Float, cy: Float, ndx: Float, ndy: Float, s: Float,
                      flip: Float, w: Float, a: Float): Unit = {
    var i = 0
    while (i < l.inkN) {
      val pt = l.parts(i)
      blitPartDir(pt, cx, cy, ndx, ndy, s, flip)
      fillFat(sb, _shpXs, _shpYs, pt.n, w, l.ir, l.ig, l.ib, a)
      i += 1
    }
  }

  private def fillLook(sb: ShapeBatch, l: Look, cx: Float, cy: Float, ndx: Float, ndy: Float, s: Float,
                       flip: Float, tr: Float, tg: Float, tb: Float, a: Float): Unit = {
    var i = l.fillFrom
    while (i < l.parts.length) {
      val pt = l.parts(i)
      blitPartDir(pt, cx, cy, ndx, ndy, s, flip)
      sb.fillPolygon(_shpXs, _shpYs, pt.n, mix(pt.r, tr, pt.tint), mix(pt.g, tg, pt.tint), mix(pt.b, tb, pt.tint), a)
      i += 1
    }
  }

  @inline private def lit(c: Float, k: Float): Float = c + (1f - c) * k

  private def p(pts: Array[Float], r: Float, g: Float, b: Float, tint: Float = 0f): Part = part(pts, r, g, b, tint)

  // ═══════════════════════════════════════════════════════════════
  //  ARROWS
  // ═══════════════════════════════════════════════════════════════

  /** Three feathers round the shaft from `xf` back to `xb`, `h` tall, their tips swept back `sweep`: the
    * cock feather in (cr, cg, cb), the hens in (hr, hg, hb); a band across them (`band` 1: one stripe
    * in (br, bg, bb)) or a hawk's bars (2: three). */
  private final class Fletch(val xf: Float, val xb: Float, val h: Float, val sweep: Float,
                             val cr: Float, val cg: Float, val cb: Float,
                             val hr: Float, val hg: Float, val hb: Float,
                             val band: Int, val br: Float, val bg: Float, val bb: Float)

  private final class Arrow(val look: Look, val fl: Fletch,
                            // where the head's lit edge runs, for the glint
                            val ex0: Float, val ey0: Float, val ex1: Float, val ey1: Float)

  /**
   * An arrow: a slim shaft with its top lit, a nock with its notch, thread lashing the head on, and a
   * head (`head` parts: its first the silhouette) — the feathers are drawn apart, turning.
   */
  private def arrowLook(wr: Float, wg: Float, wb: Float, tr: Float, tg: Float, tb: Float,
                        head: Array[Part], ir: Float, ig: Float, ib: Float): Look = {
    val sil = Array(
      head(0),
      p(Array(-1.02f,-0.05f, 0.60f,-0.05f, 0.60f,0.05f, -1.02f,0.05f), wr, wg, wb),
      p(Array(-1.19f,-0.085f, -1.00f,-0.085f, -1.00f,0.085f, -1.19f,0.085f), wr * 0.5f, wg * 0.5f, wb * 0.5f),
      p(Array(0.38f,-0.085f, 0.58f,-0.085f, 0.58f,0.085f, 0.38f,0.085f), tr, tg, tb),
      p(Array(-1.00f,-0.075f, -0.90f,-0.075f, -0.90f,0.075f, -1.00f,0.075f), tr, tg, tb))
    val detail = Array(
      p(Array(-0.90f,-0.045f, 0.38f,-0.045f, 0.38f,-0.006f, -0.90f,-0.006f), lit(wr, 0.42f), lit(wg, 0.42f), lit(wb, 0.42f)),
      p(Array(-1.19f,-0.03f, -1.11f,0f, -1.19f,0.03f), 0.08f, 0.05f, 0.04f),
      p(Array(0.44f,-0.085f, 0.47f,-0.085f, 0.47f,0.085f, 0.44f,0.085f), tr * 0.55f, tg * 0.55f, tb * 0.55f),
      p(Array(0.51f,-0.085f, 0.54f,-0.085f, 0.54f,0.085f, 0.51f,0.085f), tr * 0.55f, tg * 0.55f, tb * 0.55f),
      p(Array(0.38f,-0.085f, 0.58f,-0.085f, 0.58f,-0.05f, 0.38f,-0.05f), lit(tr, 0.4f), lit(tg, 0.4f), lit(tb, 0.4f)))
    new Look(sil ++ detail ++ head.drop(1), sil.length, ir, ig, ib, 1)
  }

  /** A broadhead (its first part its outline, for its ink): barbs either side of the shaft, its lower face in
    * shade, its upper face lit, a ridge down its middle and a shine along its upper edge. */
  private def broadhead(r: Float, g: Float, b: Float, w: Float): Array[Part] = Array(
    p(Array(0.54f,-0.09f, 0.62f,-w, 1.42f,0f, 0.62f,w, 0.54f,0.09f), 0f, 0f, 0f),
    p(Array(0.54f,0f, 1.42f,0f, 0.62f,w, 0.54f,0.09f), r * 0.62f, g * 0.62f, b * 0.68f),
    p(Array(0.54f,0f, 0.54f,-0.09f, 0.62f,-w, 1.42f,0f), lit(r, 0.35f), lit(g, 0.35f), lit(b, 0.35f)),
    p(Array(0.62f,0.02f, 1.36f,0.005f, 1.36f,0.03f, 0.62f,w * 0.32f), r * 0.45f, g * 0.45f, b * 0.52f),
    p(Array(0.68f,-w * 0.86f, 0.76f,-w * 0.86f, 1.34f,-0.04f, 1.28f,-0.04f), 1f, 1f, 1f))

  /** A leaf point: long and narrow, no barbs. */
  private def leafhead(r: Float, g: Float, b: Float, w: Float): Array[Part] = Array(
    p(Array(0.54f,-0.08f, 0.80f,-w, 1.44f,0f, 0.80f,w, 0.54f,0.08f), 0f, 0f, 0f),
    p(Array(0.54f,0f, 1.44f,0f, 0.80f,w, 0.54f,0.08f), r * 0.6f, g * 0.6f, b * 0.6f),
    p(Array(0.54f,0f, 0.54f,-0.08f, 0.80f,-w, 1.44f,0f), lit(r, 0.3f), lit(g, 0.3f), lit(b, 0.3f)),
    p(Array(0.64f,-0.012f, 1.36f,-0.004f, 1.36f,0.006f, 0.64f,0.014f), r * 0.4f, g * 0.4f, b * 0.4f),
    p(Array(0.84f,-w * 0.84f, 0.92f,-w * 0.84f, 1.36f,-0.03f, 1.30f,-0.03f), 1f, 0.98f, 0.9f))

  // The Ranger's: a red feather like his cap's for each hen, the cock feather white, lashed in his green,
  // a steel broadhead
  private val RANGER = new Arrow(
    arrowLook(0.66f, 0.46f, 0.26f, 0.30f, 0.62f, 0.24f, broadhead(0.80f, 0.84f, 0.94f, 0.41f), 0.09f, 0.05f, 0.04f),
    new Fletch(-0.40f, -0.98f, 0.42f, 0.16f, 0.98f, 0.96f, 0.92f, 0.90f, 0.20f, 0.16f, 0, 0f, 0f, 0f),
    0.70f, -0.38f, 1.30f, -0.04f)
  // His poisoned one: green feathers, the head wet with it
  private val POISONED = new Arrow(
    arrowLook(0.52f, 0.40f, 0.24f, 0.46f, 0.24f, 0.52f, broadhead(0.56f, 0.94f, 0.42f, 0.41f), 0.05f, 0.09f, 0.04f),
    new Fletch(-0.40f, -0.98f, 0.42f, 0.16f, 0.80f, 0.96f, 0.46f, 0.30f, 0.66f, 0.22f, 0, 0f, 0f, 0f),
    0.70f, -0.38f, 1.30f, -0.04f)
  // The Centaur's: hawk feathers barred brown and cream on a dark shaft, a bronze leaf point, bronze lashing
  private val CENTAUR = new Arrow(
    arrowLook(0.40f, 0.27f, 0.16f, 0.86f, 0.62f, 0.26f, leafhead(0.94f, 0.66f, 0.30f, 0.30f), 0.10f, 0.06f, 0.03f),
    new Fletch(-0.42f, -1.00f, 0.40f, 0.20f, 0.96f, 0.88f, 0.70f, 0.66f, 0.44f, 0.22f, 2, 0.30f, 0.18f, 0.09f),
    0.86f, -0.26f, 1.32f, -0.03f)
  // The arrow item's (the items' atlas, generate_items.arrow): orange feathers with a white band, an ash
  // shaft, red lashing, a blue-steel broadhead
  private val ITEM = new Arrow(
    arrowLook(0.84f, 0.62f, 0.38f, 0.86f, 0.16f, 0.14f, broadhead(0.70f, 0.76f, 0.94f, 0.43f), 0.12f, 0.05f, 0.04f),
    new Fletch(-0.40f, -0.98f, 0.44f, 0.18f, 1f, 0.46f, 0.20f, 0.96f, 0.40f, 0.18f, 1, 0.99f, 0.97f, 0.92f),
    0.70f, -0.40f, 1.30f, -0.04f)

  private val _vx = new Array[Float](4)
  private val _vy = new Array[Float](4)

  /** Feather `i` of three round the shaft, turned to `th`, into _vx/_vy; false while it is edge on. */
  private def vanePts(f: Fletch, th: Float, x0: Float, x1: Float, cx: Float, cy: Float, ndx: Float, ndy: Float,
                      s: Float, flip: Float): Boolean = {
    val sn = Math.sin(th).toFloat
    if (Math.abs(sn) < 0.12f) return false
    val r0 = 0.05f * sn
    // the top edge: from the front's rise (x at 0.88 h) back to the swept tip (at h)
    val xd = f.xb + (f.xf - f.xb) * 0.45f
    val xt = f.xb - f.sweep
    @inline def top(x: Float): Float = {
      if (x >= xd) f.h * 0.88f * (f.xf - x) / (f.xf - xd) else f.h * (0.88f + 0.12f * (xd - x) / (xd - xt))
    }
    if (x0 == f.xf && x1 == xt) {
      lp(f.xf, r0, cx, cy, ndx, ndy, s, flip); _vx(0) = _ptX; _vy(0) = _ptY
      lp(f.xb, r0, cx, cy, ndx, ndy, s, flip); _vx(1) = _ptX; _vy(1) = _ptY
      lp(xt, r0 + f.h * sn, cx, cy, ndx, ndy, s, flip); _vx(2) = _ptX; _vy(2) = _ptY
      lp(xd, r0 + f.h * 0.88f * sn, cx, cy, ndx, ndy, s, flip); _vx(3) = _ptX; _vy(3) = _ptY
    } else {
      // a band across it, from x0 to x1 (x0 > x1), up to its top edge
      lp(x0, r0, cx, cy, ndx, ndy, s, flip); _vx(0) = _ptX; _vy(0) = _ptY
      lp(x1, r0, cx, cy, ndx, ndy, s, flip); _vx(1) = _ptX; _vy(1) = _ptY
      lp(x1, r0 + top(x1) * sn * 0.97f, cx, cy, ndx, ndy, s, flip); _vx(2) = _ptX; _vy(2) = _ptY
      lp(x0, r0 + top(x0) * sn * 0.97f, cx, cy, ndx, ndy, s, flip); _vx(3) = _ptX; _vy(3) = _ptY
    }
    true
  }

  /**
   * The three feathers, turning about the shaft as it spins: pass 0 their ink, pass 1 those turned away
   * from us (in shade, before the shaft), pass 2 those toward us (lit as they face us, after it), with
   * their band or bars.
   */
  private def vanes(sb: ShapeBatch, f: Fletch, pass: Int, spin: Float, cx: Float, cy: Float, ndx: Float, ndy: Float,
                    s: Float, flip: Float, w: Float, ir: Float, ig: Float, ib: Float, a: Float): Unit = {
    val xt = f.xb - f.sweep
    var i = 0
    while (i < 3) {
      val th = spin + i * 2.0944f
      val cs = Math.cos(th).toFloat
      val front = cs >= 0f
      if (pass == 0 || (pass == 1) != front) {
        if (vanePts(f, th, f.xf, xt, cx, cy, ndx, ndy, s, flip)) {
          if (pass == 0) fillFat(sb, _vx, _vy, 4, w, ir, ig, ib, a)
          else {
            val cr = if (i == 0) f.cr else f.hr; val cg = if (i == 0) f.cg else f.hg; val cb = if (i == 0) f.cb else f.hb
            val k = if (front) 0.84f + 0.16f * cs else 0.62f
            val l = if (front) 0.18f * cs else 0f
            sb.fillPolygon(_vx, _vy, 4, lit(cr * k, l), lit(cg * k, l), lit(cb * k, l), a)
            if (front && f.band == 1) {
              if (vanePts(f, th, -0.74f, -0.82f, cx, cy, ndx, ndy, s, flip)) sb.fillPolygon(_vx, _vy, 4, f.br, f.bg, f.bb, a)
            } else if (front && f.band == 2 && i != 0) {
              var b = 0
              while (b < 3) {
                val x0 = -0.56f - b * 0.15f
                if (vanePts(f, th, x0, x0 - 0.05f, cx, cy, ndx, ndy, s, flip)) sb.fillPolygon(_vx, _vy, 4, f.br, f.bg, f.bb, a)
                b += 1
              }
            }
          }
        }
      }
      i += 1
    }
  }

  // ═══════════════════════════════════════════════════════════════
  //  SPEARS
  // ═══════════════════════════════════════════════════════════════

  // The Valkyrie's: an ash shaft lit along its top, a gold butt spike, a leather grip bound twice, a gold
  // socket with a white wing either side of it like her helm's, and a steel leaf blade, its upper face lit,
  // a ridge down it and a shine on its edge. Inked as one.
  private val SPEAR = new Look(Array(
    p(Array(0.62f,-0.12f, 0.86f,-0.31f, 1.46f,0f, 0.86f,0.31f, 0.62f,0.12f), 0f, 0f, 0f),
    p(Array(-1.20f,-0.06f, 0.50f,-0.06f, 0.50f,0.06f, -1.20f,0.06f), 0.70f, 0.50f, 0.28f),
    p(Array(-1.44f,0f, -1.18f,-0.11f, -1.18f,0.11f), 0.92f, 0.72f, 0.26f),
    p(Array(-0.38f,-0.09f, 0.04f,-0.09f, 0.04f,0.09f, -0.38f,0.09f), 0.36f, 0.22f, 0.16f),
    p(Array(0.60f,-0.09f, 0.36f,-0.52f, 0.27f,-0.51f, 0.48f,-0.09f), 1f, 1f, 1f),
    p(Array(0.55f,-0.09f, 0.16f,-0.40f, 0.08f,-0.37f, 0.43f,-0.09f), 0.80f, 0.86f, 0.98f),
    p(Array(0.60f,0.09f, 0.48f,0.09f, 0.27f,0.51f, 0.36f,0.52f), 0.82f, 0.86f, 0.96f),
    p(Array(0.55f,0.09f, 0.43f,0.09f, 0.08f,0.37f, 0.16f,0.40f), 0.62f, 0.68f, 0.84f),
    p(Array(0.40f,-0.12f, 0.66f,-0.12f, 0.66f,0.12f, 0.40f,0.12f), 0.92f, 0.72f, 0.26f),
    p(Array(0.64f,0f, 1.46f,0f, 0.86f,0.31f, 0.64f,0.12f), 0.50f, 0.54f, 0.64f),
    // the shaft's lit top, the grip's bindings, the socket's lit top
    p(Array(-1.16f,-0.055f, 0.40f,-0.055f, 0.40f,-0.012f, -1.16f,-0.012f), 0.92f, 0.76f, 0.52f),
    p(Array(-0.30f,-0.09f, -0.24f,-0.09f, -0.30f,0.09f, -0.36f,0.09f), 0.18f, 0.10f, 0.07f),
    p(Array(-0.10f,-0.09f, -0.04f,-0.09f, -0.10f,0.09f, -0.16f,0.09f), 0.18f, 0.10f, 0.07f),
    p(Array(0.40f,-0.12f, 0.66f,-0.12f, 0.66f,-0.05f, 0.40f,-0.05f), 1f, 0.92f, 0.56f),
    // the blade's lit face, ridge and shine
    p(Array(0.64f,0f, 0.64f,-0.12f, 0.86f,-0.31f, 1.46f,0f), 0.88f, 0.92f, 1f),
    p(Array(0.68f,-0.014f, 1.38f,-0.004f, 1.38f,0.008f, 0.68f,0.02f), 0.30f, 0.33f, 0.42f),
    p(Array(0.90f,-0.27f, 0.98f,-0.27f, 1.38f,-0.03f, 1.32f,-0.03f), 1f, 1f, 1f)
  ), 9, 0.09f, 0.06f, 0.05f, 1)

  // The Centaur's: a hunting javelin, a dark shaft, a long bronze point, bronze bands, a leather grip; a red
  // tassel of horsehair streams from its socket (drawn apart)
  private val JAVELIN = new Look(Array(
    p(Array(0.58f,-0.09f, 0.88f,-0.24f, 1.48f,0f, 0.88f,0.24f, 0.58f,0.09f), 0f, 0f, 0f),
    p(Array(-1.22f,-0.055f, 0.52f,-0.055f, 0.52f,0.055f, -1.22f,0.055f), 0.42f, 0.28f, 0.17f),
    p(Array(-1.36f,0f, -1.20f,-0.09f, -1.20f,0.09f), 0.86f, 0.60f, 0.26f),
    p(Array(-0.34f,-0.085f, 0.04f,-0.085f, 0.04f,0.085f, -0.34f,0.085f), 0.46f, 0.28f, 0.18f),
    p(Array(0.40f,-0.10f, 0.62f,-0.10f, 0.62f,0.10f, 0.40f,0.10f), 0.90f, 0.62f, 0.26f),
    p(Array(0.60f,0f, 1.48f,0f, 0.88f,0.24f, 0.60f,0.09f), 0.62f, 0.38f, 0.14f),
    p(Array(-1.18f,-0.05f, 0.40f,-0.05f, 0.40f,-0.012f, -1.18f,-0.012f), 0.66f, 0.48f, 0.32f),
    p(Array(-0.26f,-0.085f, -0.21f,-0.085f, -0.21f,0.085f, -0.26f,0.085f), 0.24f, 0.13f, 0.08f),
    p(Array(-0.08f,-0.085f, -0.03f,-0.085f, -0.03f,0.085f, -0.08f,0.085f), 0.24f, 0.13f, 0.08f),
    p(Array(0.40f,-0.10f, 0.62f,-0.10f, 0.62f,-0.04f, 0.40f,-0.04f), 1f, 0.84f, 0.46f),
    p(Array(0.60f,0f, 0.60f,-0.09f, 0.88f,-0.24f, 1.48f,0f), 1f, 0.78f, 0.40f),
    p(Array(0.64f,-0.012f, 1.40f,-0.004f, 1.40f,0.008f, 0.64f,0.016f), 0.40f, 0.22f, 0.07f),
    p(Array(0.92f,-0.21f, 1.00f,-0.21f, 1.40f,-0.03f, 1.34f,-0.03f), 1f, 0.96f, 0.80f)
  ), 5, 0.12f, 0.06f, 0.03f, 1)

  // ═══════════════════════════════════════════════════════════════
  //  DARTS, THE KUNAI, THE BRONZE FEATHER
  // ═══════════════════════════════════════════════════════════════

  // The Chameleon's blowpipe dart: a steel needle green with poison at its point, a slim bamboo shaft with
  // its nodes, a red collar, and a fluffy tuft of down behind (its colour changes as it flies: drawn apart)
  private val DART = new Look(Array(
    p(Array(-0.56f,-0.045f, 0.64f,-0.045f, 0.64f,0.045f, -0.56f,0.045f), 0.78f, 0.74f, 0.36f),
    p(Array(0.56f,-0.075f, 1.38f,0f, 0.56f,0.075f), 0.66f, 0.72f, 0.80f),
    p(Array(-0.60f,-0.10f, -0.44f,-0.10f, -0.44f,0.10f, -0.60f,0.10f), 0.86f, 0.20f, 0.18f),
    p(Array(-0.52f,-0.04f, 0.56f,-0.04f, 0.56f,-0.008f, -0.52f,-0.008f), 0.96f, 0.92f, 0.62f),
    p(Array(-0.12f,-0.045f, -0.08f,-0.045f, -0.08f,0.045f, -0.12f,0.045f), 0.40f, 0.36f, 0.14f),
    p(Array(0.26f,-0.045f, 0.30f,-0.045f, 0.30f,0.045f, 0.26f,0.045f), 0.40f, 0.36f, 0.14f),
    p(Array(0.58f,0f, 1.38f,0f, 0.58f,-0.075f), 0.92f, 0.95f, 1f),
    p(Array(0.98f,-0.04f, 1.38f,0f, 0.98f,0.04f), 0.48f, 0.96f, 0.34f),
    p(Array(-0.60f,-0.10f, -0.44f,-0.10f, -0.44f,-0.05f, -0.60f,-0.05f), 1f, 0.52f, 0.44f)
  ), 3, 0.06f, 0.08f, 0.04f)
  // The chameleon's own colours, which the tuft goes through as it flies: green, gold, orange, pink, teal
  private val CHAM = Array(0.36f, 0.84f, 0.26f, 0.98f, 0.84f, 0.20f, 1f, 0.50f, 0.18f, 0.96f, 0.40f, 0.62f,
    0.24f, 0.78f, 0.74f)

  // The Assassin's kunai: a dark steel blade with its edge lit and its point green with venom, a grip
  // wrapped in his navy and his scarf's red, a ring at its end (drawn apart, with the red ribbon off it)
  private val KUNAI = new Look(Array(
    p(Array(0.30f,-0.09f, 0.50f,-0.25f, 1.38f,0f, 0.50f,0.25f, 0.30f,0.09f), 0f, 0f, 0f),
    p(Array(-0.46f,-0.07f, 0.32f,-0.07f, 0.32f,0.07f, -0.46f,0.07f), 0.20f, 0.17f, 0.32f),
    p(Array(0.30f,0f, 0.30f,-0.09f, 0.50f,-0.25f, 1.38f,0f), 0.80f, 0.82f, 0.94f),
    p(Array(0.30f,0f, 1.38f,0f, 0.50f,0.25f, 0.30f,0.09f), 0.40f, 0.40f, 0.52f),
    p(Array(0.94f,-0.115f, 1.38f,0f, 0.94f,0.115f), 0.44f, 0.88f, 0.34f),
    p(Array(0.96f,-0.10f, 1.38f,0f, 1.10f,-0.02f), 0.78f, 1f, 0.66f),
    p(Array(-0.40f,-0.07f, -0.30f,-0.07f, -0.36f,0.07f, -0.46f,0.07f), 0.82f, 0.16f, 0.20f),
    p(Array(-0.16f,-0.07f, -0.06f,-0.07f, -0.12f,0.07f, -0.22f,0.07f), 0.82f, 0.16f, 0.20f),
    p(Array(0.08f,-0.07f, 0.18f,-0.07f, 0.12f,0.07f, 0.02f,0.07f), 0.82f, 0.16f, 0.20f)
  ), 2, 0.07f, 0.05f, 0.12f, 1)

  // The Stymphalian Bird's bronze feather: sharp at its front, its narrow leading vane lit gold and its broad
  // trailing vane in shade, split in two places, a pale shaft down it, barbs scored back across it, the bare
  // quill at its back
  private val QUILL = new Look(Array(
    p(Array(1.34f,0f, 0.70f,-0.13f, -0.10f,-0.21f, -0.80f,-0.19f, -1.08f,-0.07f, -1.12f,0.02f, -1.04f,0.17f,
      -0.70f,0.34f, 0.00f,0.32f, 0.70f,0.16f), 0f, 0f, 0f),
    p(Array(-1.34f,-0.03f, -1.02f,-0.03f, -1.02f,0.03f, -1.34f,0.03f), 0.96f, 0.86f, 0.62f),
    p(Array(1.34f,0f, -1.12f,0.02f, -1.04f,0.17f, -0.70f,0.34f, 0.00f,0.32f, 0.70f,0.16f), 0.58f, 0.34f, 0.12f),
    p(Array(1.34f,0f, 0.70f,-0.13f, -0.10f,-0.21f, -0.80f,-0.19f, -1.08f,-0.07f, -1.12f,0.02f), 1f, 0.74f, 0.30f),
    p(Array(1.20f,-0.01f, 0.70f,-0.10f, -0.10f,-0.17f, -0.40f,-0.08f), 1f, 0.92f, 0.58f),
    p(Array(1.30f,0.01f, 0.70f,0.15f, 0.00f,0.30f, -0.30f,0.20f), 0.80f, 0.52f, 0.20f),
    p(Array(-1.06f,-0.016f, 1.26f,-0.004f, 1.26f,0.008f, -1.06f,0.024f), 1f, 0.94f, 0.70f),
    p(Array(0.30f,-0.01f, 0.10f,-0.19f, 0.05f,-0.19f, 0.24f,-0.01f), 0.62f, 0.38f, 0.12f),
    p(Array(-0.20f,-0.01f, -0.42f,-0.19f, -0.48f,-0.19f, -0.26f,-0.01f), 0.62f, 0.38f, 0.12f),
    p(Array(-0.62f,-0.01f, -0.84f,-0.16f, -0.90f,-0.15f, -0.68f,-0.01f), 0.62f, 0.38f, 0.12f),
    p(Array(0.40f,0.03f, 0.34f,0.03f, 0.10f,0.27f, 0.16f,0.27f), 0.36f, 0.20f, 0.06f),
    p(Array(-0.06f,0.03f, -0.12f,0.03f, -0.42f,0.31f, -0.36f,0.32f), 0.36f, 0.20f, 0.06f),
    p(Array(-0.50f,0.03f, -0.56f,0.03f, -0.86f,0.27f, -0.80f,0.29f), 0.36f, 0.20f, 0.06f),
    // the splits in its trailing vane
    p(Array(-0.22f,0.33f, -0.36f,0.16f, -0.30f,0.33f), 0.16f, 0.08f, 0.02f),
    p(Array(0.42f,0.21f, 0.26f,0.10f, 0.34f,0.23f), 0.16f, 0.08f, 0.02f)
  ), 2, 0.16f, 0.08f, 0.02f, 1)

  // ═══════════════════════════════════════════════════════════════
  //  THORNS
  // ═══════════════════════════════════════════════════════════════

  /** A thorn on a bit of its stem: the spike broad at its foot and hooked up toward its point (three spans,
    * inked as one), darker at its foot and lit along its top, a sprig of stem behind it with a small thorn of
    * its own and a leaf with its vein. */
  private def thornLook(br: Float, bg: Float, bb: Float, tr: Float, tg: Float, tb: Float,
                        sr: Float, sg: Float, sb: Float, ir: Float, ig: Float, ib: Float): Look = new Look(Array(
    p(Array(-0.62f,-0.30f, 0.20f,-0.18f, 0.20f,0.25f, -0.62f,0.36f), br, bg, bb),
    p(Array(0.18f,-0.18f, 0.80f,-0.12f, 0.78f,0.10f, 0.18f,0.25f), mix(br, tr, 0.45f), mix(bg, tg, 0.45f), mix(bb, tb, 0.45f)),
    p(Array(0.76f,-0.12f, 1.32f,-0.17f, 0.74f,0.10f), tr, tg, tb),
    p(Array(-1.24f,-0.06f, -0.56f,-0.06f, -0.56f,0.06f, -1.24f,0.06f), sr, sg, sb),
    p(Array(-1.00f,-0.05f, -0.92f,-0.28f, -0.82f,-0.05f), sr * 0.8f, sg * 0.8f, sb * 0.8f),
    p(Array(-0.72f,0.05f, -0.96f,0.15f, -1.06f,0.36f, -0.88f,0.44f, -0.70f,0.24f), 0.32f, 0.66f, 0.24f),
    // the spike's lit top, its shine, the shade under its belly
    p(Array(-0.60f,-0.28f, 0.20f,-0.17f, 0.20f,-0.07f, -0.60f,-0.12f), lit(br, 0.3f), lit(bg, 0.3f), lit(bb, 0.3f)),
    p(Array(0.20f,-0.17f, 0.80f,-0.11f, 0.80f,-0.05f, 0.20f,-0.07f), lit(mix(br, tr, 0.45f), 0.3f), lit(mix(bg, tg, 0.45f), 0.3f),
      lit(mix(bb, tb, 0.45f), 0.3f)),
    p(Array(0.80f,-0.11f, 1.30f,-0.16f, 0.80f,-0.05f), lit(tr, 0.35f), lit(tg, 0.35f), lit(tb, 0.35f)),
    p(Array(-0.40f,-0.21f, 0.60f,-0.15f, 0.60f,-0.12f, -0.40f,-0.17f), 1f, 0.96f, 0.86f),
    p(Array(-0.60f,0.22f, 0.20f,0.13f, 0.20f,0.25f, -0.60f,0.36f), br * 0.66f, bg * 0.66f, bb * 0.66f),
    p(Array(-0.78f,0.07f, -0.86f,0.38f, -0.89f,0.37f, -0.81f,0.07f), 0.16f, 0.40f, 0.12f),
    p(Array(-0.74f,0.06f, -0.96f,0.17f, -0.82f,0.24f), 0.54f, 0.86f, 0.40f)
  ), 6, ir, ig, ib)

  // The Druid's: a briar thorn, deep red-brown going ruddy at its point, on a green-brown stem
  private val THORN = thornLook(0.36f, 0.19f, 0.16f, 0.78f, 0.64f, 0.48f, 0.40f, 0.42f, 0.18f, 0.12f, 0.05f, 0.04f)

  // The Thornweaver's: a rose's thorn, green going red at its point, on a green stem, a pink bud on its end
  // (drawn apart, with petals coming off it)
  private val ROSE = thornLook(0.30f, 0.58f, 0.22f, 0.92f, 0.26f, 0.34f, 0.26f, 0.52f, 0.18f, 0.05f, 0.10f, 0.04f)
  private val BUD = Array.tabulate(20)(i => if (i % 2 == 0) (-1.44 + 0.22 * Math.cos(Math.PI * i / 10)).toFloat
    else (0.21 * Math.sin(Math.PI * (i - 1) / 10)).toFloat)
  private val BUD_LIT = Array(-1.26f,-0.06f, -1.38f,-0.18f, -1.52f,-0.19f, -1.60f,-0.08f, -1.44f,-0.02f)
  private val BUD_CURL = Array(-1.30f,0.02f, -1.40f,-0.08f, -1.50f,-0.04f, -1.46f,0.10f, -1.36f,0.12f)
  private val SEPAL_A = Array(-1.18f,-0.03f, -1.40f,-0.24f, -1.30f,-0.02f)
  private val SEPAL_B = Array(-1.18f,0.03f, -1.30f,0.02f, -1.40f,0.24f)

  // The Treant's: a stake of his own wood, a branch broken off and whittled, its bark grooved and knotted, its
  // point cut in facets of pale wood, a twig with a leaf sprouting from it
  private val STAKE = new Look(Array(
    p(Array(0.44f,-0.16f, 1.30f,0.02f, 0.44f,0.16f), 0f, 0f, 0f),
    p(Array(-1.18f,-0.21f, 0.46f,-0.16f, 0.46f,0.16f, -1.18f,0.23f), 0.38f, 0.26f, 0.15f),
    p(Array(-0.32f,-0.17f, -0.50f,-0.44f, -0.44f,-0.46f, -0.24f,-0.17f), 0.36f, 0.26f, 0.14f),
    p(Array(-0.48f,-0.42f, -0.80f,-0.56f, -0.82f,-0.68f, -0.62f,-0.66f, -0.44f,-0.48f), 0.36f, 0.72f, 0.28f),
    // the bark's lit top, its grooves, a knot
    p(Array(-1.16f,-0.20f, 0.44f,-0.15f, 0.44f,-0.06f, -1.16f,-0.08f), 0.54f, 0.38f, 0.22f),
    p(Array(-1.10f,-0.12f, -0.30f,-0.10f, -0.30f,-0.075f, -1.10f,-0.095f), 0.24f, 0.15f, 0.08f),
    p(Array(-0.80f,0.04f, 0.40f,0.02f, 0.40f,0.05f, -0.80f,0.07f), 0.24f, 0.15f, 0.08f),
    p(Array(-1.10f,0.14f, -0.20f,0.12f, -0.20f,0.15f, -1.10f,0.17f), 0.24f, 0.15f, 0.08f),
    p(Array(-0.10f,0.04f, 0.02f,-0.04f, 0.14f,0.04f, 0.02f,0.12f), 0.22f, 0.13f, 0.07f),
    p(Array(-0.06f,0.04f, 0.02f,-0.01f, 0.10f,0.04f, 0.02f,0.09f), 0.60f, 0.44f, 0.26f),
    // the point's lit facet and its shaded one; the broken end, pale, with its rings
    p(Array(0.44f,-0.16f, 1.30f,0.02f, 0.46f,0.02f), 0.94f, 0.80f, 0.54f),
    p(Array(0.46f,0.02f, 1.30f,0.02f, 0.44f,0.16f), 0.56f, 0.40f, 0.22f),
    p(Array(-1.22f,-0.18f, -1.14f,-0.19f, -1.14f,0.21f, -1.22f,0.20f), 0.78f, 0.62f, 0.40f),
    p(Array(-0.62f,-0.47f, -0.78f,-0.58f, -0.80f,-0.56f, -0.64f,-0.45f), 0.18f, 0.44f, 0.12f)
  ), 4, 0.10f, 0.06f, 0.03f, 1)

  // ═══════════════════════════════════════════════════════════════
  //  ICE AND CRYSTAL
  // ═══════════════════════════════════════════════════════════════

  /** An icicle: a long crystal pointed at both ends, a splinter swept back off either side, its facets
    * three tones (the top lit nearly white, the front, the underside deep), a cold shine along its top. */
  private def icicle(dr: Float, dg: Float, db: Float, mr: Float, mg: Float, mb: Float, lr: Float, lg: Float, lb: Float,
                     ir: Float, ig: Float, ib: Float): Look = new Look(Array(
    p(Array(-1.10f,0f, -0.70f,-0.29f, 0.36f,-0.32f, 1.32f,0f, 0.36f,0.32f, -0.70f,0.29f), 0f, 0f, 0f),
    p(Array(-0.46f,-0.20f, -0.94f,-0.60f, 0.06f,-0.27f), mr, mg, mb),
    p(Array(-0.46f,0.20f, 0.06f,0.27f, -0.94f,0.60f), dr, dg, db),
    // its facets, side by side: the top lit, the front (and the sliver by its back point), the underside
    p(Array(-0.70f,-0.29f, 0.36f,-0.32f, 1.32f,0f, -0.70f,-0.08f), lr, lg, lb),
    p(Array(-1.10f,0f, -0.70f,-0.29f, -0.70f,-0.08f), mr, mg, mb),
    p(Array(-1.10f,0f, -0.70f,-0.08f, 1.32f,0f, 0.36f,0.12f, -0.70f,0.11f), mr, mg, mb),
    p(Array(-0.70f,0.11f, 0.36f,0.12f, 0.36f,0.32f, -0.70f,0.29f), dr, dg, db),
    p(Array(0.36f,0.12f, 1.32f,0f, 0.36f,0.32f), dr, dg, db),
    p(Array(-1.10f,0f, -0.70f,0.11f, -0.70f,0.29f), dr, dg, db),
    p(Array(-0.52f,-0.22f, -0.88f,-0.52f, -0.36f,-0.25f), lr, lg, lb),
    p(Array(-0.60f,-0.25f, 0.40f,-0.28f, 0.40f,-0.24f, -0.60f,-0.21f), 1f, 1f, 1f),
    p(Array(-0.70f,0.11f, 1.16f,0.02f, 0.36f,0.16f, -0.70f,0.15f), lit(mr, 0.4f), lit(mg, 0.4f), lit(mb, 0.4f))
  ), 3, ir, ig, ib, 1)

  // The Cryomancer's (the type's own, and the retired glacier spike's): clear blue ice
  private val ICICLE = icicle(0.18f, 0.42f, 0.80f, 0.46f, 0.76f, 0.98f, 0.86f, 0.96f, 1f, 0.04f, 0.10f, 0.30f)
  // The Shardling's: violet crystal; and the Adbot's, an advertisement's amber flash
  private val CRYSTAL = icicle(0.40f, 0.18f, 0.66f, 0.76f, 0.52f, 0.98f, 0.96f, 0.86f, 1f, 0.14f, 0.04f, 0.24f)
  private val AMBER = icicle(0.70f, 0.34f, 0.06f, 1f, 0.66f, 0.20f, 1f, 0.92f, 0.62f, 0.24f, 0.10f, 0.02f)

  // The Glacier's: a chunk off him, blocky and broad, its three faces (the top lit, the front, the underside
  // deep), a crust of snow along its top, cracks in it, and his blue gem set in its front
  private val CHUNK = new Look(Array(
    p(Array(-1.06f,0f, -0.86f,-0.40f, 0.30f,-0.44f, 1.32f,0f, 0.30f,0.44f, -0.86f,0.40f), 0f, 0f, 0f),
    // its faces, side by side: the top lit, the front (and the sliver by its back), the underside deep
    p(Array(-0.86f,-0.40f, 0.30f,-0.44f, 1.32f,0f, -0.86f,-0.14f), 0.84f, 0.94f, 1f),
    p(Array(-1.06f,0f, -0.86f,-0.40f, -0.86f,-0.14f), 0.56f, 0.80f, 0.98f),
    p(Array(-1.06f,0f, -0.86f,-0.14f, 1.32f,0f, 0.30f,0.16f, -0.86f,0.14f), 0.56f, 0.80f, 0.98f),
    p(Array(-0.86f,0.14f, 0.30f,0.16f, 0.30f,0.44f, -0.86f,0.40f), 0.26f, 0.50f, 0.84f),
    p(Array(0.30f,0.16f, 1.32f,0f, 0.30f,0.44f), 0.26f, 0.50f, 0.84f),
    p(Array(-1.06f,0f, -0.86f,0.14f, -0.86f,0.40f), 0.26f, 0.50f, 0.84f),
    p(Array(-0.84f,-0.40f, 0.30f,-0.44f, 0.78f,-0.26f, -0.84f,-0.32f), 1f, 1f, 1f),
    p(Array(-0.60f,0.04f, -0.10f,0.20f, -0.12f,0.23f, -0.62f,0.07f), 0.88f, 0.97f, 1f),
    p(Array(0.62f,-0.10f, 0.96f,0.00f, 0.95f,0.03f, 0.61f,-0.07f), 0.96f, 1f, 1f),
    p(Array(-0.36f,-0.02f, 0.06f,-0.27f, 0.48f,-0.02f, 0.06f,0.23f), 0.06f, 0.22f, 0.62f),
    p(Array(-0.30f,-0.02f, 0.06f,-0.23f, 0.42f,-0.02f, 0.06f,0.19f), 0.16f, 0.44f, 0.96f),
    p(Array(-0.30f,-0.02f, 0.06f,-0.23f, 0.42f,-0.02f), 0.50f, 0.80f, 1f),
    p(Array(-0.10f,-0.10f, 0.04f,-0.17f, 0.10f,-0.09f), 1f, 1f, 1f)
  ), 1, 0.04f, 0.12f, 0.32f, 1)

  // The Frostbite's bite: two jagged icicles hinged at their back, two big white teeth on each inner edge,
  // snapping shut (each turned about its hinge, drawn apart)
  private val JAW = new Look(Array(
    p(Array(-0.96f,-0.02f, -0.74f,-0.25f, 0.40f,-0.23f, 1.26f,0.05f, 0.40f,0.06f, -0.74f,0.06f), 0.34f, 0.64f, 0.96f),
    p(Array(-0.10f,0.05f, 0.06f,0.27f, 0.22f,0.05f), 0.96f, 0.99f, 1f),
    p(Array(0.44f,0.06f, 0.58f,0.24f, 0.72f,0.06f), 0.96f, 0.99f, 1f),
    p(Array(-0.74f,-0.25f, 0.40f,-0.23f, 1.26f,0.05f, -0.74f,-0.07f), 0.78f, 0.93f, 1f),
    p(Array(-0.56f,-0.20f, 0.40f,-0.19f, 0.40f,-0.16f, -0.56f,-0.17f), 1f, 1f, 1f),
    p(Array(-0.02f,0.07f, 0.06f,0.20f, 0.10f,0.07f), 0.80f, 0.90f, 1f)
  ), 3, 0.03f, 0.10f, 0.32f)

  // ═══════════════════════════════════════════════════════════════
  //  THE VOID LANCE
  // ═══════════════════════════════════════════════════════════════

  // The Voidwalker's gravity lance: a long tear of starry void, black-violet, inside a magenta rim that is a
  // crescent of light along its front (the void set back in it), a white-hot point
  private val LANCE = new Look(Array(
    p(Array(-1.16f,0f, -0.40f,-0.20f, 0.28f,-0.30f, 1.46f,0f, 0.28f,0.30f, -0.40f,0.20f), 0.20f, 0.06f, 0.36f),
    p(Array(0.28f,-0.30f, 1.46f,0f, 1.18f,0f, 0.22f,-0.22f), 1f, 0.66f, 0.98f),
    p(Array(0.28f,0.30f, 0.22f,0.22f, 1.18f,0f, 1.46f,0f), 0.96f, 0.34f, 0.90f),
    p(Array(-0.94f,0f, -0.42f,-0.09f, 0.16f,-0.13f, 0.90f,0f, 0.16f,0.13f, -0.42f,0.09f), 0.05f, 0.01f, 0.11f),
    p(Array(1.10f,-0.05f, 1.46f,0f, 1.10f,0.05f), 1f, 0.96f, 1f)
  ), 1, 0.10f, 0.02f, 0.16f)

  private def lookOf(kind: Int): Look = kind match {
    case SHF_SPEAR   => SPEAR
    case SHF_JAVELIN => JAVELIN
    case SHF_DART    => DART
    case SHF_KUNAI   => KUNAI
    case SHF_QUILL   => QUILL
    case SHF_THORN   => THORN
    case SHF_ROSE    => ROSE
    case SHF_STAKE   => STAKE
    case SHF_ICE     => ICICLE
    case SHF_CRYSTAL => CRYSTAL
    case SHF_AMBER   => AMBER
    case SHF_CHUNK   => CHUNK
    case SHF_FANG    => JAW
    case SHF_LANCE   => LANCE
    case _           => RANGER.look
  }

  private def arrowOf(kind: Int): Arrow = kind match {
    case SHF_PARROW => POISONED
    case SHF_CARROW => CENTAUR
    case SHF_IARROW => ITEM
    case _          => RANGER
  }

  /** A four-pointed glint at (x, y), `rad` long: two crossed diamonds. */
  private[projectiles] def glint(sb: ShapeBatch, x: Float, y: Float, rad: Float, r: Float, g: Float, b: Float, a: Float): Unit = {
    if (rad < 0.4f || a <= 0.01f) return
    _polyXs4(0) = x + rad; _polyYs4(0) = y; _polyXs4(1) = x; _polyYs4(1) = y + rad * 0.26f
    _polyXs4(2) = x - rad; _polyYs4(2) = y; _polyXs4(3) = x; _polyYs4(3) = y - rad * 0.26f
    sb.fillPolygon(_polyXs4, _polyYs4, 4, r, g, b, a)
    _polyXs4(0) = x + rad * 0.26f; _polyYs4(0) = y; _polyXs4(1) = x; _polyYs4(1) = y + rad
    _polyXs4(2) = x - rad * 0.26f; _polyYs4(2) = y; _polyXs4(3) = x; _polyYs4(3) = y - rad
    sb.fillPolygon(_polyXs4, _polyYs4, 4, r, g, b, a)
  }

  /** A line from (x0, y0) to (x1, y1) narrowing from `w` to a hair and fading out: the air a shaft parts. */
  @inline private def wake(sb: ShapeBatch, x0: Float, y0: Float, x1: Float, y1: Float, w: Float,
                           r: Float, g: Float, b: Float, a: Float): Unit = {
    _pvX(0) = x0; _pvY(0) = y0; _pvX(1) = x1; _pvY(1) = y1
    sb.strokePolylineTapered(_pvX, _pvY, 2, w, 0.3f, r, g, b, a, 0f)
  }

  /**
   * A shaft flying point-first: an arrow, a dart, a spear, a thorn, a shard. A whole object about two tiles
   * long with a head that carries real area; under it a shadow along it, behind it the air it parts (a
   * wake off its tail and off each side), and what it sheds of its own.
   */
  private[projectiles] def flyingShaft(kind: Int, r: Float, g: Float, b: Float, size: Float = 24f): Renderer =
    (proj, sx, sy, sb, tick) => drawShaft(kind, r, g, b, size, proj, sx, sy, sb, tick)

  private def drawShaft(kind: Int, r: Float, g: Float, b: Float, size: Float,
                        proj: Projectile, sx: Float, sy: Float, sb: ShapeBatch, tick: Int): Unit = {
    val phase = (tick + proj.id * 31) * 0.4
    computeAllDynamics(proj, r, g, b, phase)
    val a = dynAlpha
    val dr = _evoR; val dg = _evoG; val db = _evoB
    // Physical shafts barely inflate with charge
    val ds = Math.min(dynScale, 1.25f)
    val s = size * ds
    screenDir(proj)
    val ndx = _sdx; val ndy = _sdy
    val flip = flipOf(ndx, ndy)
    // the ink's width: a long pole's a little finer than a head's, or the ink is most of a spear
    val w = clampF(s * 0.058f, 1.2f, 1.75f) * (if (kind == SHF_SPEAR || kind == SHF_JAVELIN) 0.8f else 1f)
    val fletched = kind == SHF_ARROW || kind == SHF_PARROW || kind == SHF_CARROW || kind == SHF_IARROW
    val id = proj.id

    // Its shadow on the ground, along it
    val n0 = Glyphs.rotEllipsePts(sx - ndx * s * 0.05f, sy + s * 0.44f, ndx, ndy, s * 1.0f, s * 0.1f, 10)
    sb.fillPolygon(Glyphs._gx, Glyphs._gy, n0, 0f, 0f, 0f, 0.2f * a)

    // The air it parts: off its tail, and off each side
    val wl = s * 1.6f * dynTrail
    lp(-1.12f, 0f, sx, sy, ndx, ndy, s, flip)
    wake(sb, _ptX, _ptY, _ptX - ndx * wl, _ptY - ndy * wl, s * 0.1f, mix(dr, 1f, 0.6f), mix(dg, 1f, 0.6f), mix(db, 1f, 0.6f), 0.55f * a)
    var side = -1f
    while (side <= 1f) {
      lp(-0.6f, side * 0.46f, sx, sy, ndx, ndy, s, flip)
      wake(sb, _ptX, _ptY, _ptX - ndx * wl * 0.55f + side * ndy * s * 0.12f, _ptY - ndy * wl * 0.55f - side * ndx * s * 0.12f,
        1.5f, 1f, 1f, 1f, 0.5f * a)
      side += 2f
    }

    if (fletched) drawArrow(arrowOf(kind), kind, proj, sx, sy, sb, tick, ndx, ndy, s, flip, w, dr, dg, db, a)
    else if (kind == SHF_FANG) drawJaws(proj, sx, sy, sb, tick, ndx, ndy, s, flip, w, dr, dg, db, a)
    else {
      val l = lookOf(kind)
      before(kind, proj, sx, sy, sb, tick, ndx, ndy, s, flip, w, l, a)
      inkLook(sb, l, sx, sy, ndx, ndy, s, flip, w, a)
      if (kind == SHF_ROSE) inkBud(sb, sx, sy, ndx, ndy, s, flip, w, a)
      fillLook(sb, l, sx, sy, ndx, ndy, s, flip, dr, dg, db, a)
      after(kind, proj, sx, sy, sb, tick, ndx, ndy, s, flip, w, r, g, b, a)
    }

    lp(1.0f, 0f, sx, sy, ndx, ndy, s, flip)
    drawChargeCrackle(_ptX, _ptY, s * 0.5f, r, g, b, a, sb, phase, proj.chargeLevel)
    drawReturnGhosts(sx, sy, s * 0.5f, dr, dg, db, a, sb, proj)
  }

  /** An arrow: the feathers turned away from us, the shaft and its head, the feathers toward us; a
    * glint running down the head's edge; the air curling off the feathers as it spins. */
  private def drawArrow(ar: Arrow, kind: Int, proj: Projectile, sx: Float, sy: Float, sb: ShapeBatch, tick: Int,
                        ndx: Float, ndy: Float, s: Float, flip: Float, w: Float,
                        dr: Float, dg: Float, db: Float, a: Float): Unit = {
    val l = ar.look; val f = ar.fl
    val spin = (tick * 0.33 + proj.id * 1.7).toFloat
    // The air curling off the cock feather's tip as it turns
    var i = 0
    while (i < 6) {
      val t = i / 5f
      val sn = Math.sin(spin + t * 3.4f).toFloat
      lp(f.xb - f.sweep - t * 1.1f, (0.05f + f.h) * sn * (1f - 0.35f * t), sx, sy, ndx, ndy, s, flip)
      _pvX(i) = _ptX; _pvY(i) = _ptY
      i += 1
    }
    sb.strokePolylineTapered(_pvX, _pvY, 6, 1.6f, 0.4f, 1f, 1f, 1f, 0.5f * a, 0f)

    inkLook(sb, l, sx, sy, ndx, ndy, s, flip, w, a)
    vanes(sb, f, 0, spin, sx, sy, ndx, ndy, s, flip, w, l.ir, l.ig, l.ib, a)
    vanes(sb, f, 1, spin, sx, sy, ndx, ndy, s, flip, w, l.ir, l.ig, l.ib, a)
    fillLook(sb, l, sx, sy, ndx, ndy, s, flip, dr, dg, db, a)
    vanes(sb, f, 2, spin, sx, sy, ndx, ndy, s, flip, w, l.ir, l.ig, l.ib, a)

    // A glint running down the head's lit edge
    val gt = Glyphs.loop(tick, 0.06, proj.id * 0.21)
    if (gt < 0.6f) {
      val u = gt / 0.6f
      lp(mix(ar.ex0, ar.ex1, u), mix(ar.ey0, ar.ey1, u), sx, sy, ndx, ndy, s, flip)
      glint(sb, _ptX, _ptY, s * 0.2f * Math.sin(u * Math.PI).toFloat + 0.5f, 1f, 1f, 1f, a)
    }
    if (kind == SHF_PARROW) venomDrips(sb, tick, proj.id, sx, sy, ndx, ndy, s, flip, 1.3f, a)
  }

  /** Venom beading off a point at `x` along the shaft and falling away. */
  private def venomDrips(sb: ShapeBatch, tick: Int, id: Int, sx: Float, sy: Float, ndx: Float, ndy: Float,
                         s: Float, flip: Float, x: Float, a: Float): Unit = {
    var i = 0
    while (i < 2) {
      val t = Glyphs.loop(tick, 0.045, i * 0.5 + id * 0.19)
      lp(x - t * 0.7f, 0.06f, sx, sy, ndx, ndy, s, flip)
      val dy = t * t * 13f
      val rr = 2.6f * (1f - t * 0.45f)
      sb.fillOval(_ptX, _ptY + dy, rr + 0.9f, rr * 1.25f + 0.9f, 0.06f, 0.22f, 0.04f, 0.9f * (1f - t) * a, 7)
      sb.fillOval(_ptX, _ptY + dy, rr, rr * 1.25f, 0.46f, 0.92f, 0.32f, (1f - t) * a, 7)
      sb.fillOval(_ptX - rr * 0.3f, _ptY + dy - rr * 0.4f, rr * 0.36f, rr * 0.36f, 0.9f, 1f, 0.8f, (1f - t) * a, 5)
      i += 1
    }
  }

  /** What is drawn under the shaft before it, by kind: the dart's tuft goes after its shaft's ink. */
  private def before(kind: Int, proj: Projectile, sx: Float, sy: Float, sb: ShapeBatch, tick: Int,
                     ndx: Float, ndy: Float, s: Float, flip: Float, w: Float, l: Look, a: Float): Unit = {
    kind match {
      case SHF_LANCE =>
        // Wisps of void streaming off it, and the space it bends: rings closing in on the shaft
        var k = 0
        while (k < 2) {
          val t = Glyphs.loop(tick, 0.05, k * 0.5 + proj.id * 0.13)
          lp(-0.5f + k * 0.7f - t * 0.4f, 0f, sx, sy, ndx, ndy, s, flip)
          val n = Glyphs.rotEllipsePts(_ptX, _ptY, ndx, ndy, s * (0.08f + (1f - t) * 0.1f), s * (0.26f + (1f - t) * 0.5f), 12)
          sb.strokePolygon(Glyphs._gx, Glyphs._gy, n, 2.2f * t + 0.6f, 0.9f, 0.5f, 1f, 0.7f * t * a)
          k += 1
        }
        var i = 0
        while (i < 3) {
          val t = Glyphs.loop(tick, 0.04, i / 3.0 + proj.id * 0.23)
          val lat = hash2(proj.id + 9, i) * 0.22f
          lp(-0.9f - t * 1.4f, lat + Math.sin(t * 6f + i).toFloat * 0.1f, sx, sy, ndx, ndy, s, flip)
          val x0 = _ptX; val y0 = _ptY
          lp(-1.3f - t * 1.4f, lat * 1.6f, sx, sy, ndx, ndy, s, flip)
          wake(sb, x0, y0, _ptX, _ptY, 4.2f * (1f - t) + 0.8f, 0.58f, 0.22f, 0.84f, 0.7f * (1f - t) * a)
          i += 1
        }
      case _ =>
    }
  }

  /** The rose's bud and its sepals, inked with the rest. */
  private def inkBud(sb: ShapeBatch, sx: Float, sy: Float, ndx: Float, ndy: Float, s: Float, flip: Float, w: Float, a: Float): Unit = {
    val n = localPts(BUD, sx, sy, ndx, ndy, s, flip)
    fillFat(sb, _lx, _ly, n, w, 0.20f, 0.04f, 0.10f, a)
  }

  private val _lx = new Array[Float](16)
  private val _ly = new Array[Float](16)

  /** Local points (x0, y0, x1, y1...) of a shaft's frame into _lx/_ly. */
  private def localPts(local: Array[Float], sx: Float, sy: Float, ndx: Float, ndy: Float, s: Float, flip: Float): Int = {
    val n = local.length / 2
    var i = 0
    while (i < n) { lp(local(i * 2), local(i * 2 + 1), sx, sy, ndx, ndy, s, flip); _lx(i) = _ptX; _ly(i) = _ptY; i += 1 }
    n
  }

  /** What each kind draws over itself and sheds behind it. */
  private def after(kind: Int, proj: Projectile, sx: Float, sy: Float, sb: ShapeBatch, tick: Int,
                    ndx: Float, ndy: Float, s: Float, flip: Float, w: Float, r: Float, g: Float, b: Float, a: Float): Unit = {
    val id = proj.id
    kind match {
      case SHF_SPEAR | SHF_JAVELIN =>
        if (kind == SHF_JAVELIN) {
          // A red tassel of horsehair streaming from the socket
          var k = 0
          while (k < 2) {
            var i = 0
            while (i < 4) {
              val t = i / 3f
              val sw = Math.sin(tick * 0.32 - t * 3.4 + k * 1.3 + id).toFloat * 0.07f * t
              lp(0.44f - t * (0.66f + k * 0.08f), 0.07f + k * 0.035f + t * (0.06f + k * 0.05f) + sw, sx, sy, ndx, ndy, s, flip)
              _pvX(i) = _ptX; _pvY(i) = _ptY
              i += 1
            }
            sb.strokePolylineTapered(_pvX, _pvY, 4, 4.2f, 1.2f, 0.30f, 0.04f, 0.03f, a, a)
            sb.strokePolylineTapered(_pvX, _pvY, 4, 2.6f, 0.5f, if (k == 1) 1f else 0.88f, if (k == 1) 0.40f else 0.18f, 0.14f, a, a)
            k += 1
          }
        }
        // The point carries its distance-damage ramp: it brightens as the throw travels, which is exactly when
        // it starts hitting harder; and a light runs up the blade
        val heat = _lifePct
        lp(1.36f, 0f, sx, sy, ndx, ndy, s, flip)
        sb.fillStarFlare(_ptX, _ptY, s * (0.3f + heat * 0.62f), 2.2f, (tick * 0.24 + id).toFloat, 0.5f, 1f,
          mix(1f, 0.85f, heat), mix(0.95f, 0.45f, heat), (0.35f + heat * 0.6f) * a)
        val gt = Glyphs.loop(tick, 0.06, id * 0.21)
        if (gt < 0.55f) {
          val u = gt / 0.55f
          lp(0.70f + u * 0.62f, -0.22f + u * 0.18f, sx, sy, ndx, ndy, s, flip)
          glint(sb, _ptX, _ptY, s * 0.22f * Math.sin(u * Math.PI).toFloat + 0.5f, 1f, 1f, 1f, a)
        }

      case SHF_DART =>
        // The tuft of down, going through the chameleon's colours as it flies
        val ct = ((tick * 0.012 + id * 0.37) % 1.0).toFloat * 5f
        val c0 = ct.toInt % 5; val c1 = (c0 + 1) % 5; val u = ct - ct.toInt
        val tr = mix(CHAM(c0 * 3), CHAM(c1 * 3), u); val tg = mix(CHAM(c0 * 3 + 1), CHAM(c1 * 3 + 1), u)
        val tb = mix(CHAM(c0 * 3 + 2), CHAM(c1 * 3 + 2), u)
        // a cone of down: round at its back, drawn in to the collar
        lp(-1.02f, 0f, sx, sy, ndx, ndy, s, flip)
        val tx = _ptX; val ty = _ptY
        val tr0 = s * 0.30f; val tl = s * 0.5f
        val fw = 0.04f * s
        var n = Glyphs.teardropPts(tx, ty, tr0 + w, ndx, ndy, tl + w, tl, 0f, fw, tick * 0.5, true)
        sb.fillRibbon(Glyphs._gx, Glyphs._gy, n, tr * 0.2f, tg * 0.2f, tb * 0.2f, a)
        n = Glyphs.teardropPts(tx, ty, tr0, ndx, ndy, tl, tl, 0f, fw, tick * 0.5, true)
        sb.fillRibbon(Glyphs._gx, Glyphs._gy, n, tr * 0.74f, tg * 0.74f, tb * 0.74f, a)
        lp(-1.0f, -0.08f, sx, sy, ndx, ndy, s, flip)
        n = Glyphs.teardropPts(_ptX, _ptY, tr0 * 0.62f, ndx, ndy, tl * 0.8f, tl, 0f, fw, tick * 0.5, false)
        sb.fillRibbon(Glyphs._gx, Glyphs._gy, n, lit(tr, 0.4f), lit(tg, 0.4f), lit(tb, 0.4f), a)
        // its fluff fluttering
        var k = -1
        while (k <= 1) {
          val fl = Math.sin(tick * 0.5 + k * 2 + id).toFloat * 0.05f
          lp(-1.0f, k * 0.2f, sx, sy, ndx, ndy, s, flip); val x0 = _ptX; val y0 = _ptY
          lp(-1.42f, k * 0.32f + fl, sx, sy, ndx, ndy, s, flip)
          wake(sb, x0, y0, _ptX, _ptY, 2.2f, lit(tr, 0.5f), lit(tg, 0.5f), lit(tb, 0.5f), 0.85f * a)
          k += 2
        }
        // redraw the collar over the tuft's root
        n = localPts(COLLAR, sx, sy, ndx, ndy, s, flip)
        sb.fillPolygon(_lx, _ly, n, 0.86f, 0.20f, 0.18f, a)
        venomDrips(sb, tick, id, sx, sy, ndx, ndy, s, flip, 1.32f, a)

      case SHF_KUNAI =>
        // The ring at its end, and the red ribbon streaming off it
        lp(-0.64f, 0f, sx, sy, ndx, ndy, s, flip)
        val rx = _ptX; val ry = _ptY
        var i = 0
        while (i < 5) {
          val t = i / 4f
          val sw = Math.sin(tick * 0.36 - t * 3.2 + id).toFloat * 0.16f * t
          lp(-0.78f - t * 0.9f, sw, sx, sy, ndx, ndy, s, flip)
          _pvX(i) = _ptX; _pvY(i) = _ptY
          i += 1
        }
        sb.strokePolylineTapered(_pvX, _pvY, 5, s * 0.17f, s * 0.05f, 0.24f, 0.03f, 0.05f, a, 0.6f * a)
        sb.strokePolylineTapered(_pvX, _pvY, 5, s * 0.11f, s * 0.02f, 0.88f, 0.16f, 0.20f, a, 0.6f * a)
        sb.strokeOval(rx, ry, s * 0.17f, s * 0.15f, s * 0.1f, 0.07f, 0.05f, 0.12f, a, 8)
        sb.strokeOval(rx, ry, s * 0.17f, s * 0.15f, s * 0.05f, 0.62f, 0.62f, 0.74f, a, 8)
        venomDrips(sb, tick, id, sx, sy, ndx, ndy, s, flip, 1.3f, a)

      case SHF_QUILL =>
        // Down shed off it, drifting
        var i = 0
        while (i < 2) {
          val t = Glyphs.loop(tick, 0.035, i * 0.5 + id * 0.13)
          lp(-1.0f - t * 1.5f, (hash2(id, i) * 0.4f) + Math.sin(t * 5f + i).toFloat * 0.15f, sx, sy, ndx, ndy, s, flip)
          glint(sb, _ptX, _ptY + t * t * 6f, 3.2f * (1f - t * 0.5f), 1f, 0.8f, 0.42f, 0.8f * (1f - t) * a)
          i += 1
        }

      case SHF_THORN | SHF_STAKE =>
        // Leaves (bark chips off the stake) shaken loose behind it, turning over as they fall away
        var i = 0
        while (i < 3) {
          val t = Glyphs.loop(tick, 0.035, i / 3.0 + id * 0.13)
          val drift = Math.sin(t * 6.0 + i).toFloat * 0.28f
          lp(-1.1f - t * 1.5f, drift, sx, sy, ndx, ndy, s, flip)
          val turn = Math.cos(t * 9f + i).toFloat
          val lx = _ptX; val ly = _ptY + t * t * 9f
          val lr = 3.4f * (1f - t * 0.4f)
          if (kind == SHF_THORN) {
            sb.fillOval(lx, ly, lr + 0.9f, lr * Math.abs(turn) * 0.6f + 1.5f, 0.06f, 0.16f, 0.04f, 0.9f * (1f - t) * a, 7)
            sb.fillOval(lx, ly, lr, lr * Math.abs(turn) * 0.6f + 0.6f, 0.38f, 0.70f, 0.26f, (1f - t) * a, 7)
          } else {
            _polyXs4(0) = lx - lr; _polyYs4(0) = ly - lr * 0.3f * turn; _polyXs4(1) = lx + lr * 0.2f; _polyYs4(1) = ly - lr * 0.6f
            _polyXs4(2) = lx + lr; _polyYs4(2) = ly + lr * 0.3f * turn; _polyXs4(3) = lx - lr * 0.2f; _polyYs4(3) = ly + lr * 0.5f
            fillFat(sb, _polyXs4, _polyYs4, 4, 0.9f, 0.10f, 0.06f, 0.03f, (1f - t) * a)
            sb.fillPolygon(_polyXs4, _polyYs4, 4, 0.56f, 0.40f, 0.24f, (1f - t) * a)
          }
          i += 1
        }

      case SHF_ROSE =>
        // The bud on its end, its sepals; petals coming off it
        var n = localPts(BUD, sx, sy, ndx, ndy, s, flip)
        sb.fillPolygon(_lx, _ly, n, 0.86f, 0.30f, 0.54f, a)
        n = localPts(BUD_LIT, sx, sy, ndx, ndy, s, flip)
        sb.fillPolygon(_lx, _ly, n, 1f, 0.66f, 0.82f, a)
        n = localPts(BUD_CURL, sx, sy, ndx, ndy, s, flip)
        sb.strokePolyline(_lx, _ly, n, 1.3f, 0.52f, 0.10f, 0.30f, a)
        n = localPts(SEPAL_A, sx, sy, ndx, ndy, s, flip); sb.fillPolygon(_lx, _ly, n, 0.30f, 0.62f, 0.22f, a)
        n = localPts(SEPAL_B, sx, sy, ndx, ndy, s, flip); sb.fillPolygon(_lx, _ly, n, 0.22f, 0.48f, 0.16f, a)
        var i = 0
        while (i < 3) {
          val t = Glyphs.loop(tick, 0.03, i / 3.0 + id * 0.17)
          val drift = Math.sin(t * 5.0 + i * 2).toFloat * 0.3f
          lp(-1.6f - t * 1.4f, drift, sx, sy, ndx, ndy, s, flip)
          val turn = Math.cos(t * 8f + i).toFloat
          val pr = 3.2f * (1f - t * 0.4f)
          sb.fillOval(_ptX, _ptY + t * t * 8f, pr + 0.8f, pr * 0.62f * Math.abs(turn) + 1.4f, 0.36f, 0.06f, 0.16f, 0.8f * (1f - t) * a, 7)
          sb.fillOval(_ptX, _ptY + t * t * 8f, pr, pr * 0.62f * Math.abs(turn) + 0.6f, 1f, 0.62f, 0.80f, (1f - t) * a, 7)
          i += 1
        }

      case SHF_ICE | SHF_CRYSTAL | SHF_AMBER | SHF_CHUNK =>
        // A snowflake's glint twinkling in it, and frost shed behind it, settling
        val tw = 0.5f + 0.5f * Math.sin(tick * 0.21 + id).toFloat
        lp(if (kind == SHF_CHUNK) 0.04f else 0.30f, -0.1f, sx, sy, ndx, ndy, s, flip)
        glint(sb, _ptX, _ptY, s * (0.12f + 0.14f * tw), 1f, 1f, 1f, a)
        val cr = if (kind == SHF_ICE || kind == SHF_CHUNK) 0.86f else 1f
        val cg = if (kind == SHF_CRYSTAL) 0.80f else if (kind == SHF_AMBER) 0.86f else 0.96f
        val cb = if (kind == SHF_AMBER) 0.6f else 1f
        var i = 0
        while (i < 3) {
          val t = Glyphs.loop(tick, 0.04, i / 3.0 + id * 0.17)
          val drift = Math.sin(t * 5.0 + i * 2.1).toFloat * 0.32f
          lp(-1.1f - t * 1.7f, drift, sx, sy, ndx, ndy, s, flip)
          glint(sb, _ptX, _ptY, 5f * (1f - t * 0.6f), cr, cg, cb, 0.85f * (1f - t) * a)
          i += 1
        }
        if (kind == SHF_CHUNK && proj.remainingBounces < com.gridgame.common.model.ProjectileDef.get(proj.projectileType).ricochetCount) {
          // a bounce taken: chips flying off it
          lp(-0.4f, 0f, sx, sy, ndx, ndy, s, flip)
          sb.fillStarFlare(_ptX, _ptY, s * 0.5f, 1.6f, (tick * 0.3).toFloat, 0.6f, 0.8f, 0.95f, 1f, 0.5f * a)
        }

      case SHF_LANCE =>
        // Stars drifting back through the void and twinkling; its point burning white
        var i = 0
        while (i < 3) {
          val t = Glyphs.loop(tick, 0.035, i / 3.0 + id * 0.17)
          val tw = 0.55f + 0.45f * Math.sin(tick * 0.4 + i * 1.9).toFloat
          lp(0.8f - t * 1.6f, hash2(id + 5, i) * 0.12f * (1f - t * 0.5f), sx, sy, ndx, ndy, s, flip)
          glint(sb, _ptX, _ptY, (2.2f + 1.6f * tw) * (1f - t * 0.4f), 1f, 0.94f, 1f, (0.5f + 0.5f * tw) * a)
          i += 1
        }
        val heat = _lifePct
        lp(1.4f, 0f, sx, sy, ndx, ndy, s, flip)
        sb.fillStarFlare(_ptX, _ptY, s * (0.28f + heat * 0.4f), 2f, (tick * 0.2 + id).toFloat, 0.45f, 1f, 0.8f, 1f, (0.5f + 0.4f * heat) * a)

      case _ =>
    }
  }

  private val COLLAR = Array(-0.60f,-0.10f, -0.44f,-0.10f, -0.44f,0.10f, -0.60f,0.10f)

  // The jaws' own frame: each jaw turned about its hinge
  private val _jx = new Array[Float](8)
  private val _jy = new Array[Float](8)

  /** Part `pt` of a jaw, turned by (c, sn) about the hinge at (hx, 0), mirrored across by `m`, into _jx/_jy. */
  private def jawPart(pt: Part, c: Float, sn: Float, m: Float, sx: Float, sy: Float, ndx: Float, ndy: Float,
                      s: Float, flip: Float): Unit = {
    val hx = -0.9f
    var i = 0
    while (i < pt.n) {
      val x = pt.xs(i) - hx; val y = pt.ys(i) * m
      lp(hx + x * c + y * sn * m, (-x * sn * m + y * c) - 0.03f * m, sx, sy, ndx, ndy, s, flip)
      _jx(i) = _ptX; _jy(i) = _ptY
      i += 1
    }
  }

  /** The Frostbite's bite: two jagged icicles, teeth inward, opening and snapping shut on their hinge. */
  private def drawJaws(proj: Projectile, sx: Float, sy: Float, sb: ShapeBatch, tick: Int,
                       ndx: Float, ndy: Float, s: Float, flip: Float, w: Float,
                       dr: Float, dg: Float, db: Float, a: Float): Unit = {
    val t = Glyphs.loop(tick, 0.05, proj.id * 0.27)
    // open slowly, then snap shut
    val open = if (t < 0.75f) t / 0.75f else 1f - (t - 0.75f) / 0.25f
    val ang = 0.06f + 0.34f * open * open
    val c = Math.cos(ang).toFloat; val sn = Math.sin(ang).toFloat
    val l = JAW
    var pass = 0
    while (pass < 2) {
      var m = -1f
      while (m <= 1f) {
        var i = 0
        while (i < l.parts.length) {
          if (pass == 1 || i < l.inkN) {
            val pt = l.parts(i)
            jawPart(pt, c, sn, -m, sx, sy, ndx, ndy, s, flip)
            if (pass == 0) fillFat(sb, _jx, _jy, pt.n, w, l.ir, l.ig, l.ib, a)
            else {
              val k = if (m > 0f && (i == 0 || i == 3)) 0.78f else 1f
              sb.fillPolygon(_jx, _jy, pt.n, pt.r * k, pt.g * k, pt.b * k, a)
            }
          }
          i += 1
        }
        m += 2f
      }
      if (pass == 0) {
        // the mouth between them, dark, the teeth white against it
        lp(-0.9f, 0f, sx, sy, ndx, ndy, s, flip)
        _polyXs3(0) = _ptX; _polyYs3(0) = _ptY
        val tx = 1.0f + 0.9f; val ty = 0.04f
        lp(-0.9f + tx * c + ty * sn - 0.04f, -tx * sn + ty * c - 0.03f, sx, sy, ndx, ndy, s, flip)
        _polyXs3(1) = _ptX; _polyYs3(1) = _ptY
        lp(-0.9f + tx * c + ty * sn - 0.04f, tx * sn - ty * c + 0.03f, sx, sy, ndx, ndy, s, flip)
        _polyXs3(2) = _ptX; _polyYs3(2) = _ptY
        sb.fillPolygon(_polyXs3, _polyYs3, 3, 0.04f, 0.08f, 0.26f, a)
      }
      pass += 1
    }
    // Frost breathed out between them, and the frost it sheds
    var i = 0
    while (i < 3) {
      val tt = Glyphs.loop(tick, 0.045, i / 3.0 + proj.id * 0.17)
      lp(-1.0f - tt * 1.6f, Math.sin(tt * 5f + i * 2.1f).toFloat * 0.3f, sx, sy, ndx, ndy, s, flip)
      glint(sb, _ptX, _ptY, 5f * (1f - tt * 0.6f), 0.86f, 0.96f, 1f, 0.85f * (1f - tt) * a)
      i += 1
    }
    if (open < 0.15f) {
      lp(1.2f, 0f, sx, sy, ndx, ndy, s, flip)
      glint(sb, _ptX, _ptY, s * 0.36f * (1f - open / 0.15f), 1f, 1f, 1f, a)
    }
  }

  // ═══════════════════════════════════════════════════════════════
  //  THE SERPENT'S VENOM SPIT
  // ═══════════════════════════════════════════════════════════════

  /**
   * The Serpent's venom spit (POISON_DART, his Venom Spit): a gob of green venom drawn out behind as it
   * flies, inked, lit along its top with a hard shine, droplets flung off it and a drip stretching off its
   * foot. (It was the Chameleon's dart.)
   */
  private[projectiles] def drawVenomSpit(proj: Projectile, sx: Float, sy: Float, sb: ShapeBatch, tick: Int): Unit = {
    val phase = (tick + proj.id * 31) * 0.4
    computeAllDynamics(proj, 0.45f, 0.9f, 0.3f, phase)
    val a = dynAlpha
    val ds = Math.min(dynScale, 1.3f)
    screenDir(proj)
    val ndx = _sdx; val ndy = _sdy
    val r = 7.4f * ds
    val len = 22f * ds * dynTrail
    val wob = Math.sin(phase * 1.4).toFloat * 1.6f * ds
    val id = proj.id
    sb.fillOval(sx - ndx * 6f * ds, sy + 11f * ds, 11f * ds, 3.2f * ds, 0f, 0f, 0f, 0.2f * a, 9)
    // Droplets flung off it
    var i = 0
    while (i < 3) {
      val t = Glyphs.loop(tick, 0.06, i / 3.0 + id * 0.29)
      val lat = hash2(id + 3, i) * 10f * ds
      val back = r + t * 30f * ds
      val x = sx - ndx * back - ndy * lat; val y = sy - ndy * back + ndx * lat + t * t * 10f * ds
      val dr = (2.4f - t * 1.2f) * ds
      sb.fillOval(x, y, dr + 0.9f, dr + 0.9f, 0.06f, 0.2f, 0.04f, 0.9f * (1f - t) * a, 6)
      sb.fillOval(x, y, dr, dr, 0.5f, 0.92f, 0.32f, (1f - t) * a, 6)
      i += 1
    }
    var n = Glyphs.teardropPts(sx, sy, r + 1.8f, -ndx, -ndy, len + 2.4f, len, 0f, wob, phase, true)
    sb.fillRibbon(Glyphs._gx, Glyphs._gy, n, 0.06f, 0.20f, 0.04f, a)
    n = Glyphs.teardropPts(sx, sy, r, -ndx, -ndy, len, len, 0f, wob, phase, true)
    sb.fillRibbon(Glyphs._gx, Glyphs._gy, n, 0.30f, 0.70f, 0.18f, a)
    n = Glyphs.teardropPts(sx - ndy * r * 0.18f, sy + ndx * r * 0.18f - r * 0.25f, r * 0.6f, -ndx, -ndy, len * 0.55f, len, 0f, wob, phase, false)
    sb.fillRibbon(Glyphs._gx, Glyphs._gy, n, 0.54f, 0.94f, 0.34f, a)
    // bubbles in it and its shine
    sb.fillOval(sx - ndx * r * 1.2f, sy - ndy * r * 1.2f + r * 0.2f, r * 0.22f, r * 0.22f, 0.78f, 1f, 0.6f, 0.9f * a, 6)
    sb.fillOval(sx - r * 0.32f, sy - r * 0.42f, r * 0.34f, r * 0.24f, 1f, 1f, 1f, 0.95f * a, 7)
    // A drip stretching off its foot
    val dt = Glyphs.loop(tick, 0.04, id * 0.31)
    val dx0 = sx - ndx * r * 0.6f; val dy0 = sy + r * 0.8f
    val dl = 3f + dt * 9f * ds
    _pvX(0) = dx0; _pvY(0) = dy0; _pvX(1) = dx0; _pvY(1) = dy0 + dl
    sb.strokePolylineTapered(_pvX, _pvY, 2, 3.6f * ds, 1.4f * ds, 0.06f, 0.2f, 0.04f, a, a)
    sb.strokePolylineTapered(_pvX, _pvY, 2, 2.2f * ds, 0.6f * ds, 0.5f, 0.92f, 0.32f, a, a)
    sb.fillOval(dx0, dy0 + dl, 1.8f * ds, 2.2f * ds, 0.5f, 0.92f, 0.32f, a, 6)
    drawChargeCrackle(sx, sy, 14f * ds, 0.45f, 0.9f, 0.3f, a, sb, phase, proj.chargeLevel)
  }
}
