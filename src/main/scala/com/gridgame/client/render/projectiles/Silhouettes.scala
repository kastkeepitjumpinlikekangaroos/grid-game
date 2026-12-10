package com.gridgame.client.render.projectiles

import com.gridgame.client.gl.ShapeBatch
import ProjectileKit._

/**
 * Recognisable objects flying point-first — a spear, an arrow, a fist, a slug — authored once in a local frame
 * (+x along the object, +y across it) as convex Parts, each a material colour with a weight toward the
 * projectile's own colour, and stamped onto the travel vector (blitPartDir, dirPoint: only its breadth narrowed
 * by FLAT_Y), inked as one by fattened copies filled behind (drawPartsDirUnion). A Part must be convex:
 * fillPolygon fans from its first vertex and fillFat offsets each edge. ISO_Y is the ground plane's squash, which
 * what spins flat in it (Blades, Chains, Undead) is laid in.
 */
private[render] object Silhouettes {
  private[projectiles] val ISO_Y = 0.6f

  /** One convex piece of a silhouette. `tint` blends the part toward the projectile's
   *  registered colour, so steel stays steel while the energy parts take the character's
   *  palette. */
  private[projectiles] final class Part(val xs: Array[Float], val ys: Array[Float],
                           val r: Float, val g: Float, val b: Float, val tint: Float) {
    val n: Int = xs.length
  }

  private[projectiles] def part(pts: Array[Float], r: Float, g: Float, b: Float, tint: Float): Part = {
    val n = pts.length / 2
    val xs = new Array[Float](n); val ys = new Array[Float](n)
    var i = 0; while (i < n) { xs(i) = pts(i * 2); ys(i) = pts(i * 2 + 1); i += 1 }
    new Part(xs, ys, r, g, b, tint)
  }

  // Scratch for the transformed polygon. Sized for the largest part plus headroom.
  private[projectiles] val _shpXs = new Array[Float](16)
  private[projectiles] val _shpYs = new Array[Float](16)

  /** A local point stamped by [[dirPoint]] lands in (_ptX, _ptY). */
  private[projectiles] var _ptX = 0f; private[projectiles] var _ptY = 0f

  // ── Steel, shared by the silhouettes (the slug, the hooks) ──
  private[projectiles] val STEEL_R = 0.84f; private[projectiles] val STEEL_G = 0.87f; private[projectiles] val STEEL_B = 0.93f
  private[projectiles] val DKSTEEL_R = 0.46f; private[projectiles] val DKSTEEL_G = 0.50f; private[projectiles] val DKSTEEL_B = 0.58f

  // ── Direction-aligned silhouettes (spears, arrows, darts, thorns) ──
  //
  // A flying shaft must NOT go through blitPart's extra ISO_Y squash: the travel vector
  // handed to the renderer is already in screen space, and squashing it again shortens a
  // spear thrown "north" to two thirds of one thrown "east". These stamp with a pure
  // screen rotation and narrow only the cross-axis, so the object still reads as lying
  // flat without changing length with heading.
  private val FLAT_Y = 0.80f

  @inline private[projectiles] def blitPartDir(p: Part, cx: Float, cy: Float, fx: Float, fy: Float,
                                  s: Float, flipY: Float): Unit = {
    val px = -fy * FLAT_Y; val py = fx * FLAT_Y
    var i = 0; while (i < p.n) {
      val lx = p.xs(i) * s; val ly = p.ys(i) * flipY * s
      _shpXs(i) = cx + lx * fx + ly * px
      _shpYs(i) = cy + lx * fy + ly * py
      i += 1
    }
  }

  /** A silhouette flying point-first, inked as one piece: every part's ink (a copy of it fattened by half of
    * `outlineW`, filled behind: `Shafts.fillFat`, n vertices where a stroke round it was 2n) before any part's body,
    * so a shape split into spans for convexity is inked round the whole and not segmented. */
  private[projectiles] def drawPartsDirUnion(sb: ShapeBatch, parts: Array[Part], cx: Float, cy: Float,
                                fx: Float, fy: Float, s: Float, tr: Float, tg: Float, tb: Float,
                                alpha: Float, outlineW: Float, flipY: Float = 1f): Unit = {
    if (alpha <= 0.01f) return
    var i = 0
    while (i < parts.length) {
      val pt = parts(i)
      blitPartDir(pt, cx, cy, fx, fy, s, flipY)
      Shafts.fillFat(sb, _shpXs, _shpYs, pt.n, outlineW * 0.5f, 0.06f, 0.05f, 0.07f, 0.85f * alpha)
      i += 1
    }
    i = 0
    while (i < parts.length) {
      val pt = parts(i)
      blitPartDir(pt, cx, cy, fx, fy, s, flipY)
      sb.fillPolygon(_shpXs, _shpYs, pt.n,
        mix(pt.r, tr, pt.tint), mix(pt.g, tg, pt.tint), mix(pt.b, tb, pt.tint), alpha)
      i += 1
    }
  }

  @inline private[projectiles] def dirPoint(lx: Float, ly: Float, cx: Float, cy: Float,
                               fx: Float, fy: Float, s: Float): Unit = {
    _ptX = cx + lx * s * fx + ly * s * FLAT_Y * -fy
    _ptY = cy + lx * s * fy + ly * s * FLAT_Y * fx
  }
}
