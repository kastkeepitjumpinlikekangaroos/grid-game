package com.gridgame.client.render.projectiles

import com.gridgame.client.gl.ShapeBatch
import GLProjectileRenderers.Renderer
import ProjectileKit._
import Silhouettes.ISO_Y

/** Thrown weapons tumbling end over end (bladeSpinner: each its thrower's axe, sword, knife or femur, and the
  * playing cards) and the throwing stars (shuriken). Each is authored once in a local frame and drawn lying in
  * the ground plane as it turns: inked as one silhouette (its ink a fattened copy filled behind it), its faces
  * flat tones laid side by side, the bevel along an edge lit or shaded by which way it has turned to the light,
  * so the steel flashes once a turn and a glint fires as it does. The spin is sold by the cuts an edge leaves
  * round it as it turns (Slashes.swoosh), not by ghosts of the shape or a haze. */
private[render] object Blades {
  // ── Weapon kinds ──
  final val WPN_AXE = 0        // the Berserker's bearded axe, his war paint's blue on its grip
  final val WPN_KATANA = 1     // the Samurai's
  final val WPN_KNIFE = 2      // the Chef's cleaver
  final val WPN_SWORD = 3      // the Paladin's holy blade: gold wings for a guard, a sapphire pommel
  final val WPN_BONE = 4       // the Skeleton King's femur
  final val WPN_CURSED = 5     // the Dullahan's falchion, its edge glowing
  final val WPN_CARD = 6       // the Jester's: a red diamond, a harlequin back
  final val WPN_BONE_AXE = 7   // the Skeleton King's jawbone axe
  final val WPN_LABRYS = 8     // the Barbarian's double-bitted axe
  final val WPN_ARENA = 9      // the Gladiator's bronze axe with its red crest
  final val WPN_CRUSADER = 10  // the Crusader's longsword, a red cross on its pommel
  final val WPN_RUNE = 11      // the Death Knight's and the Revenant's runeblade, its fuller glowing
  final val WPN_SPADE = 12     // the Gambler's ace of spades
  final val WPN_JOKER = 13     // the Gambler's wild card, gold

  // ── Throwing stars ──
  final val STAR_ROGUE = 0     // straight bright blades on a teal-corded hub
  final val STAR_TOXIC = 1     // the Rogue's, coated green and dripping
  final val STAR_ASSASSIN = 2  // hooked gunmetal blades, his scarf's red ribbon streaming off the hub

  // How a face is coloured
  private final val T_FIX = 0   // its own colour
  private final val T_NEG = 1   // a bevel toward local -y: lit when that side has turned to the light
  private final val T_POS = 2   // toward +y
  private final val T_LOOK = 3  // the look's colour (the renderer's r, g, b): `r` how bright, `g` how near white

  /** One convex piece of a weapon in its local frame (+x toward its head, +y the side it leads with). */
  private final class Pc(val xs: Array[Float], val ys: Array[Float], val r: Float, val g: Float, val b: Float,
                         val tone: Int) {
    val n: Int = xs.length
  }

  private def pc(pts: Array[Float], r: Float, g: Float, b: Float, tone: Int = T_FIX): Pc = {
    val n = pts.length / 2
    val xs = new Array[Float](n); val ys = new Array[Float](n)
    var i = 0
    while (i < n) { xs(i) = pts(i * 2); ys(i) = pts(i * 2 + 1); i += 1 }
    new Pc(xs, ys, r, g, b, tone)
  }

  /** A band along an edge as fillRibbon wants it (its outer run, its inner run reversed), shaded from the
    * edge (r0, g0, b0) to its inner side (r1, g1, b1). */
  private final class Band(val xs: Array[Float], val ys: Array[Float], val r0: Float, val g0: Float, val b0: Float,
                           val r1: Float, val g1: Float, val b1: Float, val tone: Int) {
    val n: Int = xs.length
  }

  private def band(outer: Array[Float], inner: Array[Float], r0: Float, g0: Float, b0: Float,
                   r1: Float, g1: Float, b1: Float, tone: Int): Band = {
    val m = outer.length / 2
    val n = 2 * m
    val xs = new Array[Float](n); val ys = new Array[Float](n)
    var i = 0
    while (i < m) {
      xs(i) = outer(i * 2); ys(i) = outer(i * 2 + 1)
      xs(n - 1 - i) = inner(i * 2); ys(n - 1 - i) = inner(i * 2 + 1)
      i += 1
    }
    new Band(xs, ys, r0, g0, b0, r1, g1, b1, tone)
  }

  /** The inner edge of a bevel along the convex edge `e`: each point drawn in toward (cx, cy), by `depth` at the
    * middle of the edge and not at all at its ends, so the bevel runs out at the toe and the heel as a real
    * one does (and the cheek inside it, the bit's outline with this for its edge, stays convex). */
  private def bevelIn(e: Array[Float], cx: Float, cy: Float, depth: Float): Array[Float] = {
    val m = e.length / 2
    val o = new Array[Float](e.length)
    var i = 0
    while (i < m) {
      val k = 1f - depth * Math.sin(Math.PI * i / (m - 1)).toFloat
      o(i * 2) = cx + (e(i * 2) - cx) * k; o(i * 2 + 1) = cy + (e(i * 2 + 1) - cy) * k
      i += 1
    }
    o
  }

  private def cat(parts: Array[Float]*): Array[Float] = parts.flatten.toArray

  /** Local points mirrored across the x axis, in the same order (a band's runs stay paired). */
  private def flipY(pts: Array[Float]): Array[Float] = Array.tabulate(pts.length)(i => if ((i & 1) == 1) -pts(i) else pts(i))

  /** A regular octagon about (cx, cy), `rx` by `ry`, as local points. */
  private def octo(cx: Float, cy: Float, rx: Float, ry: Float): Array[Float] =
    Array.tabulate(16)(i => if ((i & 1) == 0) cx + rx * Math.cos(Math.PI * (i / 2) / 4 + Math.PI / 8).toFloat
                            else cy + ry * Math.sin(Math.PI * (i / 2) / 4 + Math.PI / 8).toFloat)

  /** A diamond about (cx, cy), `rx` along and `ry` across, as local points. */
  private def rhomb(cx: Float, cy: Float, rx: Float, ry: Float): Array[Float] =
    Array(cx - rx, cy, cx, cy - ry, cx + rx, cy, cx, cy + ry)

  private def quad(x0: Float, y0: Float, x1: Float, y1: Float): Array[Float] = Array(x0, y0, x1, y0, x1, y1, x0, y1)

  private def mirrorY(pts: Array[Float]): Array[Float] = {
    // Mirrored across the x axis, its order reversed so it winds the same way
    val m = pts.length / 2
    val o = new Array[Float](pts.length)
    var i = 0
    while (i < m) { o(i * 2) = pts((m - 1 - i) * 2); o(i * 2 + 1) = -pts((m - 1 - i) * 2 + 1); i += 1 }
    o
  }

  /**
   * A weapon: `ink` the convex pieces of its silhouette (each filled fattened behind it, in (ir, ig, ib)), `fills`
   * its faces in drawing order, `bands` the bevels along its curved edges, `over` what lies on top (rivets, a
   * gem, a pip). The glint fires at (glx, gly) as the bevel of tone `glTone` turns to the light; its cuts are
   * swept `reach` out at the angle `tip` (in its frame) of the point that leads them.
   */
  private final class Wpn(val ink: Array[Pc], val fills: Array[Pc], val bands: Array[Band], val over: Array[Pc],
                          val ir: Float, val ig: Float, val ib: Float, val glx: Float, val gly: Float,
                          val glTone: Int, val reach: Float, val tip: Float, val edged: Boolean = true)

  // ── Steel, wood and bone ──
  private final val ST_R = 0.60f; private final val ST_G = 0.65f; private final val ST_B = 0.75f       // a cheek
  private final val DS_R = 0.36f; private final val DS_G = 0.39f; private final val DS_B = 0.47f       // dark iron
  private final val WD_R = 0.55f; private final val WD_G = 0.36f; private final val WD_B = 0.20f       // a haft
  private final val INK_R = 0.07f; private final val INK_G = 0.05f; private final val INK_B = 0.09f

  // A haft along x from `x0` to `x1`, `h` either side, with its two sides lit by turns as it rolls
  private def haftFills(x0: Float, x1: Float, h: Float, r: Float, g: Float, b: Float): Array[Pc] = Array(
    pc(quad(x0, -h, x1, h), r, g, b),
    pc(quad(x0, -h, x1, -h * 0.35f), mix(r, 1f, 0.3f), mix(g, 1f, 0.3f), mix(b, 1f, 0.3f), T_NEG),
    pc(quad(x0, h * 0.4f, x1, h), r * 0.82f, g * 0.82f, b * 0.82f, T_POS))

  // ── The Berserker's bearded axe ──
  private val AXE_EDGE = Array(1.30f, 0.64f, 1.36f, 0.92f, 1.26f, 1.16f, 0.98f, 1.28f, 0.62f, 1.24f, 0.30f, 1.08f, 0.16f, 0.86f)
  private val AXE_EYE = Array(0.34f, -0.22f, 0.88f, -0.22f)
  private val AXE: Wpn = {
    val in = bevelIn(AXE_EDGE, 0.62f, 0.1f, 0.26f)
    val haft = quad(-1.12f, -0.13f, 0.72f, 0.13f)
    val pommel = quad(-1.30f, -0.18f, -1.08f, 0.18f)
    val poll = Array(0.38f, -0.20f, 0.84f, -0.20f, 0.80f, -0.44f, 0.42f, -0.44f)
    new Wpn(
      Array(pc(haft, 0, 0, 0), pc(pommel, 0, 0, 0), pc(poll, 0, 0, 0), pc(cat(AXE_EYE, AXE_EDGE), 0, 0, 0)),
      haftFills(-1.12f, 0.72f, 0.13f, WD_R, WD_G, WD_B) ++ Array(
        // His war paint's blue on the grip, bound twice
        pc(quad(-1.04f, -0.15f, -0.52f, 0.15f), 0.2f, 0.42f, 0.78f),
        pc(quad(-0.86f, -0.15f, -0.82f, 0.15f), 0.1f, 0.2f, 0.42f),
        pc(quad(-0.70f, -0.15f, -0.66f, 0.15f), 0.1f, 0.2f, 0.42f),
        pc(pommel, DS_R, DS_G, DS_B),
        pc(poll, DS_R, DS_G, DS_B),
        pc(cat(AXE_EYE, in), 0.42f, 0.47f, 0.58f),
        // The hard shine across the cheek, as on the items' steel
        pc(Array(0.86f, 0.10f, 1.02f, 0.30f, 0.66f, 0.86f, 0.52f, 0.74f), 0.8f, 0.84f, 0.94f)),
      Array(band(AXE_EDGE, in, 1f, 1f, 1f, 0.84f, 0.88f, 0.96f, T_POS)),
      Array(pc(rhomb(0.62f, 0.05f, 0.09f, 0.09f), 0.22f, 0.24f, 0.3f)),
      INK_R, INK_G, INK_B, 1.18f, 1.06f, T_POS, 1.66f, 0.6f)
  }

  // ── The Barbarian's labrys: two bits, a spike, a fur grip ──
  private val LAB_EDGE = Array(1.12f, 0.46f, 1.18f, 0.80f, 1.02f, 1.06f, 0.56f, 1.16f, 0.10f, 1.06f, -0.06f, 0.80f, 0.0f, 0.46f)
  private val LAB_EYE = Array(0.30f, 0.10f, 0.82f, 0.10f)
  private val LABRYS: Wpn = {
    val in = bevelIn(LAB_EDGE, 0.56f, 0.12f, 0.26f)
    val bitP = cat(LAB_EYE, LAB_EDGE); val bitN = mirrorY(bitP)
    val cheekP = cat(LAB_EYE, in); val cheekN = mirrorY(cheekP)
    val haft = quad(-1.14f, -0.12f, 0.80f, 0.12f)
    val spike = Array(0.78f, -0.11f, 1.30f, 0f, 0.78f, 0.11f)
    val fur = octo(-0.74f, 0f, 0.30f, 0.21f)
    val cap = quad(-1.30f, -0.15f, -1.10f, 0.15f)
    val iron = 0.46f
    new Wpn(
      Array(pc(haft, 0, 0, 0), pc(spike, 0, 0, 0), pc(fur, 0, 0, 0), pc(cap, 0, 0, 0), pc(bitP, 0, 0, 0), pc(bitN, 0, 0, 0)),
      haftFills(-1.14f, 0.80f, 0.12f, 0.42f, 0.28f, 0.17f) ++ Array(
        pc(fur, 0.64f, 0.46f, 0.28f),
        pc(octo(-0.80f, -0.06f, 0.18f, 0.11f), 0.8f, 0.64f, 0.42f),
        pc(cap, DS_R, DS_G, DS_B),
        pc(spike, 0.7f, 0.73f, 0.8f),
        pc(cheekP, iron, iron * 1.04f, iron * 1.14f),
        pc(cheekN, iron * 0.86f, iron * 0.9f, iron),
        pc(Array(0.66f, 0.16f, 0.80f, 0.22f, 0.56f, 0.82f, 0.44f, 0.76f), 0.8f, 0.83f, 0.9f)),
      Array(
        band(LAB_EDGE, in, 1f, 1f, 1f, 0.72f, 0.75f, 0.82f, T_POS),
        band(flipY(LAB_EDGE), flipY(in), 1f, 1f, 1f, 0.72f, 0.75f, 0.82f, T_NEG)),
      Array(pc(quad(0.40f, -0.13f, 0.72f, 0.13f), 0.3f, 0.3f, 0.34f)),
      INK_R, INK_G, INK_B, 1.0f, 1.02f, T_POS, 1.42f, 1.0f)
  }

  // ── The Gladiator's bronze axe, its red crest ──
  private val ARN_EDGE = Array(1.24f, 0.56f, 1.32f, 0.86f, 1.20f, 1.12f, 0.92f, 1.24f, 0.56f, 1.18f, 0.30f, 1.00f, 0.20f, 0.74f)
  private val ARENA: Wpn = {
    val in = bevelIn(ARN_EDGE, 0.62f, 0.1f, 0.26f)
    val haft = quad(-1.12f, -0.12f, 0.72f, 0.12f)
    val pommel = octo(-1.18f, 0f, 0.13f, 0.17f)
    val crest = Array(0.44f, -0.20f, 0.74f, -0.20f, 0.70f, -0.56f, 0.58f, -0.72f, 0.46f, -0.56f)
    new Wpn(
      Array(pc(haft, 0, 0, 0), pc(pommel, 0, 0, 0), pc(crest, 0, 0, 0), pc(cat(AXE_EYE, ARN_EDGE), 0, 0, 0)),
      haftFills(-1.12f, 0.72f, 0.12f, 0.38f, 0.22f, 0.14f) ++ Array(
        pc(quad(-0.96f, -0.14f, -0.88f, 0.14f), 1f, 0.8f, 0.3f),
        pc(quad(-0.56f, -0.14f, -0.48f, 0.14f), 1f, 0.8f, 0.3f),
        pc(pommel, 0.95f, 0.74f, 0.28f),
        pc(crest, 0.84f, 0.12f, 0.12f),
        pc(Array(0.50f, -0.22f, 0.58f, -0.22f, 0.57f, -0.56f, 0.52f, -0.5f), 1f, 0.42f, 0.34f),
        pc(cat(AXE_EYE, in), 0.78f, 0.52f, 0.24f)),
      Array(band(ARN_EDGE, in, 1f, 0.96f, 0.7f, 0.96f, 0.74f, 0.3f, T_POS)),
      Array(pc(octo(0.62f, 0.12f, 0.1f, 0.1f), 1f, 0.84f, 0.36f)),
      INK_R, INK_G, INK_B, 1.12f, 1.0f, T_POS, 1.6f, 0.62f)
  }

  // ── The Skeleton King's jawbone axe: a thighbone haft, a jaw for a bit with its teeth for an edge ──
  private val BJ_EDGE = Array(1.20f, 0.50f, 1.30f, 0.80f, 1.18f, 1.04f, 0.90f, 1.16f, 0.56f, 1.12f, 0.30f, 0.96f, 0.18f, 0.70f)
  private val BONE_AXE: Wpn = {
    val in = bevelIn(BJ_EDGE, 0.62f, 0.1f, 0.3f)
    val eye = Array(0.30f, -0.18f, 0.80f, -0.18f)
    val haft = quad(-1.0f, -0.12f, 0.66f, 0.12f)
    val knobA = octo(-1.06f, -0.14f, 0.17f, 0.15f); val knobB = octo(-1.06f, 0.14f, 0.17f, 0.15f)
    // Teeth standing on the jaw's edge, out from its middle
    val teeth = Array.tabulate(5) { k =>
      val i = k + 1
      val ex = BJ_EDGE(i * 2); val ey = BJ_EDGE(i * 2 + 1)
      val dx = ex - 0.62f; val dy = ey - 0.1f
      val l = Math.sqrt(dx * dx + dy * dy).toFloat
      val ux = dx / l; val uy = dy / l
      val w = 0.1f
      val h = if (k == 2) 0.12f else 0.09f
      Array(ex - uy * w - ux * 0.06f, ey + ux * w - uy * 0.06f, ex + ux * h, ey + uy * h, ex + uy * w - ux * 0.06f, ey - ux * w - uy * 0.06f)
    }
    val lash = quad(0.24f, -0.17f, 0.44f, 0.17f)
    new Wpn(
      Array(pc(haft, 0, 0, 0), pc(knobA, 0, 0, 0), pc(knobB, 0, 0, 0), pc(cat(eye, BJ_EDGE), 0, 0, 0)) ++
        teeth.map(t => pc(t, 0, 0, 0)),
      haftFills(-1.0f, 0.66f, 0.12f, 0.88f, 0.84f, 0.7f) ++ Array(
        pc(knobA, 0.92f, 0.88f, 0.74f), pc(knobB, 0.8f, 0.76f, 0.62f)) ++
        teeth.map(t => pc(t, 0.99f, 0.98f, 0.92f)) ++ Array(
        pc(cat(eye, in), 0.74f, 0.68f, 0.52f)),
      Array(band(BJ_EDGE, in, 0.98f, 0.96f, 0.86f, 0.88f, 0.84f, 0.68f, T_POS)),
      Array(pc(lash, 0.95f, 0.74f, 0.26f), pc(quad(0.30f, -0.17f, 0.34f, 0.17f), 0.6f, 0.4f, 0.1f),
        pc(octo(0.66f, 0.46f, 0.1f, 0.12f), 0.3f, 0.22f, 0.18f)),
      0.18f, 0.12f, 0.08f, 1.16f, 0.9f, T_POS, 1.56f, 0.6f)
  }

  // ── The Samurai's katana: curved, its edge on the side it leads with ──
  private val KAT_SPINE = Array(-0.20f, -0.09f, 0.30f, -0.10f, 0.78f, -0.13f, 1.12f, -0.18f, 1.42f, -0.28f)
  private val KAT_EDGE = Array(-0.20f, 0.09f, 0.30f, 0.09f, 0.78f, 0.07f, 1.12f, 0.02f, 1.42f, -0.28f)
  private val KATANA: Wpn = {
    def lerpRun(a: Array[Float], b: Array[Float], t: Float) = Array.tabulate(a.length)(i => a(i) + (b(i) - a(i)) * t)
    val ridge = lerpRun(KAT_SPINE, KAT_EDGE, 0.36f)
    val hamon = lerpRun(KAT_EDGE, ridge, 0.42f)
    // Its ink in spans of two stations each (a curved blade is no convex shape)
    val spans = Array.tabulate(4) { i =>
      if (i < 3) Array(KAT_SPINE(i * 2), KAT_SPINE(i * 2 + 1), KAT_SPINE(i * 2 + 2), KAT_SPINE(i * 2 + 3),
        KAT_EDGE(i * 2 + 2), KAT_EDGE(i * 2 + 3), KAT_EDGE(i * 2), KAT_EDGE(i * 2 + 1))
      else Array(KAT_SPINE(6), KAT_SPINE(7), KAT_SPINE(8), KAT_SPINE(9), KAT_EDGE(6), KAT_EDGE(7))
    }
    val tsuba = octo(-0.25f, 0f, 0.09f, 0.26f)
    val tsuka = quad(-1.12f, -0.11f, -0.32f, 0.11f)
    val kashira = quad(-1.22f, -0.12f, -1.10f, 0.12f)
    new Wpn(
      spans.map(s => pc(s, 0, 0, 0)) ++ Array(pc(tsuba, 0, 0, 0), pc(tsuka, 0, 0, 0), pc(kashira, 0, 0, 0)),
      Array(
        pc(tsuka, 0.74f, 0.12f, 0.14f),
        pc(rhomb(-0.48f, 0f, 0.08f, 0.075f), 0.98f, 0.92f, 0.8f),
        pc(rhomb(-0.70f, 0f, 0.08f, 0.075f), 0.98f, 0.92f, 0.8f),
        pc(rhomb(-0.92f, 0f, 0.08f, 0.075f), 0.98f, 0.92f, 0.8f),
        pc(kashira, 0.22f, 0.18f, 0.24f),
        pc(tsuba, 0.94f, 0.74f, 0.28f),
        pc(quad(-0.20f, -0.105f, -0.08f, 0.105f), 1f, 0.86f, 0.4f)),
      Array(
        band(KAT_SPINE, ridge, 0.7f, 0.76f, 0.86f, 0.62f, 0.68f, 0.8f, T_NEG),
        band(ridge, hamon, 0.78f, 0.84f, 0.95f, 0.86f, 0.92f, 1f, T_POS),
        band(hamon, KAT_EDGE, 0.96f, 0.98f, 1f, 1f, 1f, 1f, T_POS)),
      Array.empty,
      INK_R, INK_G, INK_B, 1.26f, -0.16f, T_POS, 1.5f, -0.18f)
  }

  // ── The Paladin's holy blade: gold wings for a guard, a gold fuller, a sapphire ──
  private val SWORD: Wpn = {
    val blade = Array(-0.16f, -0.17f, 1.02f, -0.15f, 1.40f, 0f, 1.02f, 0.15f, -0.16f, 0.17f)
    val wingN = Array(-0.14f, -0.10f, -0.16f, -0.30f, -0.34f, -0.60f, -0.50f, -0.52f, -0.26f, -0.10f)
    val wingP = mirrorY(wingN)
    val grip = quad(-0.94f, -0.10f, -0.24f, 0.10f)
    val gem = octo(-1.04f, 0f, 0.13f, 0.15f)
    new Wpn(
      Array(pc(blade, 0, 0, 0), pc(wingN, 0, 0, 0), pc(wingP, 0, 0, 0), pc(grip, 0, 0, 0), pc(gem, 0, 0, 0)),
      Array(
        pc(Array(-0.16f, -0.17f, 1.02f, -0.15f, 1.40f, 0f, -0.16f, 0f), 0.86f, 0.9f, 0.98f, T_NEG),
        pc(Array(-0.16f, 0f, 1.40f, 0f, 1.02f, 0.15f, -0.16f, 0.17f), 0.8f, 0.84f, 0.94f, T_POS),
        pc(Array(-0.10f, -0.04f, 0.86f, -0.03f, 1.0f, 0f, 0.86f, 0.03f, -0.10f, 0.04f), 1f, 0.82f, 0.3f),
        pc(grip, 0.96f, 0.92f, 0.82f),
        pc(quad(-0.70f, -0.11f, -0.62f, 0.11f), 0.95f, 0.74f, 0.28f),
        pc(quad(-0.48f, -0.11f, -0.40f, 0.11f), 0.95f, 0.74f, 0.28f),
        pc(wingN, 1f, 0.84f, 0.36f, T_NEG),
        pc(wingP, 0.96f, 0.76f, 0.3f, T_POS),
        pc(quad(-0.24f, -0.12f, -0.12f, 0.12f), 1f, 0.84f, 0.36f),
        pc(gem, 0.26f, 0.5f, 1f)),
      Array.empty,
      Array(pc(octo(-1.07f, -0.05f, 0.05f, 0.05f), 0.86f, 0.94f, 1f)),
      0.16f, 0.09f, 0.03f, 1.24f, -0.05f, T_NEG, 1.48f, 0f)
  }

  // ── The Crusader's longsword: a gold cross-guard, a red grip, a red cross on a white pommel ──
  private val CRUSADER: Wpn = {
    val blade = Array(-0.18f, -0.14f, 1.12f, -0.12f, 1.44f, 0f, 1.12f, 0.12f, -0.18f, 0.14f)
    val guard = quad(-0.31f, -0.52f, -0.18f, 0.52f)
    val grip = quad(-0.98f, -0.10f, -0.30f, 0.10f)
    val pommel = octo(-1.08f, 0f, 0.12f, 0.17f)
    new Wpn(
      Array(pc(blade, 0, 0, 0), pc(guard, 0, 0, 0), pc(grip, 0, 0, 0), pc(pommel, 0, 0, 0)),
      Array(
        pc(Array(-0.18f, -0.14f, 1.12f, -0.12f, 1.44f, 0f, -0.18f, 0f), 0.84f, 0.88f, 0.94f, T_NEG),
        pc(Array(-0.18f, 0f, 1.44f, 0f, 1.12f, 0.12f, -0.18f, 0.14f), 0.76f, 0.8f, 0.88f, T_POS),
        pc(quad(-0.12f, -0.025f, 0.98f, 0.025f), 0.42f, 0.46f, 0.56f),
        pc(grip, 0.7f, 0.1f, 0.12f),
        pc(quad(-0.31f, -0.52f, -0.18f, 0f), 0.98f, 0.82f, 0.36f, T_NEG),
        pc(quad(-0.31f, 0f, -0.18f, 0.52f), 0.9f, 0.7f, 0.26f, T_POS),
        pc(pommel, 0.96f, 0.95f, 0.92f),
        pc(quad(-1.11f, -0.13f, -1.05f, 0.13f), 0.86f, 0.1f, 0.12f),
        pc(quad(-1.17f, -0.035f, -0.99f, 0.035f), 0.86f, 0.1f, 0.12f)),
      Array.empty, Array.empty,
      INK_R, INK_G, INK_B, 1.3f, -0.05f, T_NEG, 1.5f, 0f)
  }

  // ── The Chef's cleaver: a broad blade with a hole, a riveted wooden handle ──
  private val CLEAVER: Wpn = {
    val blade = Array(-0.22f, -0.18f, 1.00f, -0.18f, 1.08f, -0.06f, 1.10f, 0.62f, 0.98f, 0.72f, -0.14f, 0.66f, -0.22f, 0.52f)
    val handle = Array(-1.10f, -0.13f, -0.22f, -0.11f, -0.22f, 0.11f, -1.10f, 0.13f)
    val bolster = Array(-0.32f, -0.15f, -0.18f, -0.17f, -0.18f, 0.17f, -0.32f, 0.15f)
    new Wpn(
      Array(pc(blade, 0, 0, 0), pc(handle, 0, 0, 0), pc(bolster, 0, 0, 0)),
      Array(
        pc(handle, 0.5f, 0.3f, 0.16f),
        pc(Array(-1.10f, -0.13f, -0.22f, -0.11f, -0.22f, -0.04f, -1.10f, -0.05f), 0.68f, 0.46f, 0.28f, T_NEG),
        pc(Array(-0.22f, -0.18f, 1.00f, -0.18f, 1.08f, -0.06f, 1.09f, 0.44f, -0.21f, 0.44f), 0.7f, 0.74f, 0.82f),
        pc(Array(-0.2f, -0.18f, 1.0f, -0.18f, 1.04f, -0.12f, -0.2f, -0.1f), 0.9f, 0.93f, 0.98f, T_NEG),
        pc(bolster, 0.82f, 0.85f, 0.92f)),
      Array(band(Array(1.09f, 0.44f, 1.10f, 0.62f, 0.98f, 0.72f, -0.14f, 0.66f, -0.22f, 0.52f),
        Array(1.09f, 0.44f, 1.02f, 0.46f, 0.92f, 0.46f, -0.12f, 0.44f, -0.21f, 0.44f),
        1f, 1f, 1f, 0.84f, 0.88f, 0.96f, T_POS)),
      Array(
        pc(octo(0.84f, 0.02f, 0.1f, 0.1f), 0.12f, 0.1f, 0.12f),
        pc(octo(-0.48f, 0f, 0.05f, 0.05f), 0.98f, 0.82f, 0.42f),
        pc(octo(-0.86f, 0f, 0.05f, 0.05f), 0.98f, 0.82f, 0.42f)),
      INK_R, INK_G, INK_B, 0.96f, 0.6f, T_POS, 1.4f, 0.5f)
  }

  // ── The Dullahan's falchion: black steel widening to a clipped point, its edge glowing ──
  private val CURSED: Wpn = {
    val blade = Array(-0.22f, -0.15f, 1.18f, -0.15f, 1.40f, 0f, 1.12f, 0.30f, 0.50f, 0.32f, -0.22f, 0.17f)
    val cheek = Array(-0.22f, -0.15f, 1.18f, -0.15f, 1.40f, 0f, 1.06f, 0.20f, 0.48f, 0.21f, -0.22f, 0.09f)
    val spikeN = Array(-0.36f, -0.12f, -0.20f, -0.12f, 0.02f, -0.50f)
    val spikeP = Array(-0.36f, 0.12f, 0.02f, 0.50f, -0.20f, 0.12f)
    val grip = quad(-1.02f, -0.10f, -0.32f, 0.10f)
    val gem = octo(-1.10f, 0f, 0.12f, 0.14f)
    new Wpn(
      Array(pc(blade, 0, 0, 0), pc(spikeN, 0, 0, 0), pc(spikeP, 0, 0, 0), pc(grip, 0, 0, 0), pc(gem, 0, 0, 0)),
      Array(
        pc(cheek, 0.24f, 0.18f, 0.24f),
        pc(Array(-0.22f, -0.15f, 1.18f, -0.15f, 1.30f, -0.07f, -0.22f, -0.07f), 0.44f, 0.38f, 0.46f, T_NEG),
        pc(rhomb(0.18f, 0.06f, 0.09f, 0.06f), 1f, 0f, 0f, T_LOOK),
        pc(rhomb(0.52f, 0.07f, 0.09f, 0.06f), 1f, 0f, 0f, T_LOOK),
        pc(rhomb(0.86f, 0.06f, 0.09f, 0.06f), 1f, 0f, 0f, T_LOOK),
        pc(grip, 0.2f, 0.13f, 0.17f),
        pc(spikeN, 0.3f, 0.26f, 0.32f, T_NEG),
        pc(spikeP, 0.3f, 0.26f, 0.32f, T_POS),
        pc(gem, 1f, 0.15f, 0f, T_LOOK)),
      Array(band(Array(1.40f, 0f, 1.12f, 0.30f, 0.50f, 0.32f, -0.22f, 0.17f),
        Array(1.40f, 0f, 1.06f, 0.20f, 0.48f, 0.21f, -0.22f, 0.09f), -1f, 0.6f, 0f, -1f, 0f, 0f, T_LOOK)),
      Array.empty,
      0.12f, 0.02f, 0.06f, 1.2f, 0.16f, T_POS, 1.5f, 0.2f)
  }

  // ── The Death Knight's and the Revenant's runeblade: dark and broad, its fuller burning in their colour ──
  private val RUNE: Wpn = {
    val blade = Array(-0.20f, -0.20f, 1.06f, -0.20f, 1.44f, 0f, 1.06f, 0.20f, -0.20f, 0.20f)
    val guard = Array(-0.34f, -0.56f, -0.18f, -0.42f, -0.18f, 0.42f, -0.34f, 0.56f)
    val grip = quad(-0.98f, -0.10f, -0.32f, 0.10f)
    val skull = octo(-1.08f, 0f, 0.15f, 0.17f)
    new Wpn(
      Array(pc(blade, 0, 0, 0), pc(guard, 0, 0, 0), pc(grip, 0, 0, 0), pc(skull, 0, 0, 0)),
      Array(
        pc(Array(-0.20f, -0.20f, 1.06f, -0.20f, 1.44f, 0f, -0.20f, 0f), 0.42f, 0.42f, 0.5f, T_NEG),
        pc(Array(-0.20f, 0f, 1.44f, 0f, 1.06f, 0.20f, -0.20f, 0.20f), 0.32f, 0.32f, 0.4f, T_POS),
        pc(Array(-0.12f, -0.07f, 0.96f, -0.06f, 1.14f, 0f, 0.96f, 0.06f, -0.12f, 0.07f), 1f, 0.15f, 0f, T_LOOK),
        pc(Array(-0.08f, -0.03f, 0.92f, -0.025f, 1.02f, 0f, 0.92f, 0.025f, -0.08f, 0.03f), 1f, 0.75f, 0f, T_LOOK),
        pc(grip, 0.18f, 0.14f, 0.2f),
        pc(guard, 0.3f, 0.28f, 0.36f),
        pc(skull, 0.9f, 0.88f, 0.8f)),
      Array.empty,
      Array(
        pc(rhomb(0.14f, 0f, 0.06f, 0.08f), 0.12f, 0.1f, 0.14f),
        pc(rhomb(0.46f, 0f, 0.06f, 0.08f), 0.12f, 0.1f, 0.14f),
        pc(rhomb(0.78f, 0f, 0.06f, 0.08f), 0.12f, 0.1f, 0.14f),
        pc(octo(-1.1f, -0.06f, 0.04f, 0.05f), 0.1f, 0.08f, 0.1f),
        pc(octo(-1.1f, 0.06f, 0.04f, 0.05f), 0.1f, 0.08f, 0.1f)),
      0.08f, 0.06f, 0.12f, 1.3f, -0.06f, T_NEG, 1.5f, 0f)
  }

  // ── The femur: a shaft, two knobs at each end ──
  private val FEMUR: Wpn = {
    val shaft = quad(-0.84f, -0.13f, 0.84f, 0.13f)
    val knobs = Array(octo(-0.90f, -0.19f, 0.26f, 0.24f), octo(-0.90f, 0.19f, 0.26f, 0.24f),
      octo(0.90f, -0.19f, 0.26f, 0.24f), octo(0.90f, 0.19f, 0.26f, 0.24f))
    new Wpn(
      Array(pc(shaft, 0, 0, 0)) ++ knobs.map(k => pc(k, 0, 0, 0)),
      Array(
        pc(shaft, 0.86f, 0.82f, 0.68f),
        pc(quad(-0.84f, -0.13f, 0.84f, -0.04f), 0.97f, 0.95f, 0.86f, T_NEG),
        pc(quad(-0.84f, 0.05f, 0.84f, 0.13f), 0.74f, 0.7f, 0.56f, T_POS),
        pc(knobs(0), 0.94f, 0.91f, 0.8f, T_NEG), pc(knobs(1), 0.86f, 0.82f, 0.68f, T_POS),
        pc(knobs(2), 0.94f, 0.91f, 0.8f, T_NEG), pc(knobs(3), 0.86f, 0.82f, 0.68f, T_POS)),
      Array.empty,
      Array(pc(rhomb(0.04f, 0.02f, 0.16f, 0.025f), 0.5f, 0.44f, 0.32f)),
      0.2f, 0.16f, 0.1f, 0.94f, -0.26f, T_NEG, 1.32f, 0.2f, edged = false)
  }

  private def wpnOf(kind: Int): Wpn = kind match {
    case WPN_AXE      => AXE
    case WPN_KATANA   => KATANA
    case WPN_KNIFE    => CLEAVER
    case WPN_SWORD    => SWORD
    case WPN_BONE     => FEMUR
    case WPN_CURSED   => CURSED
    case WPN_BONE_AXE => BONE_AXE
    case WPN_LABRYS   => LABRYS
    case WPN_ARENA    => ARENA
    case WPN_CRUSADER => CRUSADER
    case WPN_RUNE     => RUNE
    case _            => AXE
  }

  // ── Drawing a weapon ──

  private val _bx = new Array[Float](32)
  private val _by = new Array[Float](32)
  private var _cx = 0f; private var _cy = 0f; private var _ca = 1f; private var _sa = 0f; private var _s = 1f
  private var _sclX = 1f
  private var _k = 0f                              // how far local -y faces the light, -1 to 1
  private var _lr = 1f; private var _lg = 1f; private var _lb = 1f   // the look's colour

  @inline private def tx(lx: Float, ly: Float): Float = _cx + (lx * _sclX * _ca - ly * _sa) * _s
  @inline private def ty(lx: Float, ly: Float): Float = _cy + (lx * _sclX * _sa + ly * _ca) * _s * ISO_Y

  private def blit(xs: Array[Float], ys: Array[Float], n: Int): Unit = {
    var i = 0
    while (i < n) { _bx(i) = tx(xs(i), ys(i)); _by(i) = ty(xs(i), ys(i)); i += 1 }
  }

  /** Set the frame: centred on (cx, cy), turned by (ca, sa), `s` units to a local unit, its length scaled
    * `sclX` (a card flipping); and how far its -y side faces the light. */
  private def setFrame(cx: Float, cy: Float, ca: Float, sa: Float, s: Float, sclX: Float): Unit = {
    _cx = cx; _cy = cy; _ca = ca; _sa = sa; _s = s; _sclX = sclX
    // Local -y on the screen, against the light (up and to the left)
    val vx = sa; val vy = -ca * ISO_Y
    val l = Math.sqrt(vx * vx + vy * vy).toFloat
    _k = (vx * KEY_LIGHT_X + vy * KEY_LIGHT_Y) / Math.max(0.05f, l)
  }

  @inline private def kOf(tone: Int): Float = if (tone == T_NEG) _k else if (tone == T_POS) -_k else 0f
  @inline private def lit(c: Float, k: Float): Float = if (k > 0f) c + (1f - c) * 0.6f * k else c * (1f + 0.38f * k)

  private def fillPc(sb: ShapeBatch, p: Pc, a: Float): Unit = {
    blit(p.xs, p.ys, p.n)
    if (p.tone == T_LOOK) sb.fillPolygon(_bx, _by, p.n, mix(_lr * p.r, 1f, p.g), mix(_lg * p.r, 1f, p.g), mix(_lb * p.r, 1f, p.g), a)
    else { val k = kOf(p.tone); sb.fillPolygon(_bx, _by, p.n, lit(p.r, k), lit(p.g, k), lit(p.b, k), a) }
  }

  private def drawWeapon(sb: ShapeBatch, w: Wpn, a: Float, inkW: Float): Unit = {
    var i = 0
    while (i < w.ink.length) {
      val p = w.ink(i)
      blit(p.xs, p.ys, p.n)
      Shafts.fillFat(sb, _bx, _by, p.n, inkW, w.ir, w.ig, w.ib, 0.96f * a)
      i += 1
    }
    i = 0
    while (i < w.fills.length) { fillPc(sb, w.fills(i), a); i += 1 }
    i = 0
    while (i < w.bands.length) {
      val b = w.bands(i)
      blit(b.xs, b.ys, b.n)
      if (b.tone == T_LOOK)
        // A glowing edge: white-hot at its rim (r0 < 0 marks it), the look's colour inside
        sb.fillRibbonGradient(_bx, _by, b.n, mix(_lr, 1f, 0.7f), mix(_lg, 1f, 0.7f), mix(_lb, 1f, 0.7f), a, _lr, _lg, _lb, a)
      else {
        // A bevel shades less than a face turns away: it is what stands it off the cheek
        val k = kOf(b.tone); val kb = if (k < 0f) k * 0.45f else k
        sb.fillRibbonGradient(_bx, _by, b.n, lit(b.r0, kb), lit(b.g0, kb), lit(b.b0, kb), a, lit(b.r1, kb), lit(b.g1, kb), lit(b.b1, kb), a)
      }
      i += 1
    }
    i = 0
    while (i < w.over.length) { fillPc(sb, w.over(i), a); i += 1 }
  }

  /** The glint off a weapon's edge as its bevel turns to the light: two crossed diamonds at (lx, ly). */
  private def edgeGlint(sb: ShapeBatch, lx: Float, ly: Float, k: Float, s: Float, a: Float): Unit = {
    if (k <= 0.5f) return
    val t = (k - 0.5f) / 0.5f
    Shafts.glint(sb, tx(lx, ly), ty(lx, ly), s * (0.28f + 0.42f * t), 1f, 1f, 1f, 0.95f * a * t)
  }

  /**
   * A thrown weapon tumbling: `kind` its own (each its thrower's), turning `spinRate` radians a tick in the ground
   * plane. An edged one turns in a wheel of its own cuts (Slashes.swoosh): one swept round behind the point that
   * leads it and a smaller one behind its butt, inked, in `cut` (0xRRGGBB) or its own colour (r, g, b), which is
   * also what its glowing parts burn in; a femur or a card trails a fainter swoosh with no ink. It lies over its
   * shadow, inked as one, its bevels flashing as they turn to the light, a glint fired off its edge as they do.
   */
  private[projectiles] def bladeSpinner(kind: Int, r: Float, g: Float, b: Float, size: Float = 22f,
                           spinRate: Double = 0.30, cut: Int = -1): Renderer = {
    val cr = if (cut < 0) r else ((cut >> 16) & 0xFF) / 255f
    val cg = if (cut < 0) g else ((cut >> 8) & 0xFF) / 255f
    val cb = if (cut < 0) b else (cut & 0xFF) / 255f
    val card = kind == WPN_CARD || kind == WPN_SPADE || kind == WPN_JOKER
    val w = if (card) null else wpnOf(kind)
    (proj, sx, sy, sb, tick) => {
      val spin = tick * spinRate + proj.id * 2.1
      computeAllDynamics(proj, r, g, b, spin)
      val a = dynAlpha
      // Physical weapons ignore most of the charge inflation: a 2x axe reads as a bug
      val ds = Math.min(dynScale, 1.3f)
      val s = size * 0.80f * ds
      screenDir(proj)
      val ndx = _sdx; val ndy = _sdy
      val sp = spin.toFloat
      val ca = Math.cos(spin).toFloat; val sa = Math.sin(spin).toFloat
      _lr = r; _lg = g; _lb = b

      // Its shadow on the ground under it
      sb.fillOval(sx + 2f, sy + s * 0.62f, s * 1.05f, s * 0.3f, 0f, 0f, 0f, 0.24f * a, 12)

      if (card) drawCard(sb, kind, sx, sy, sp, s, r, g, b, a, ndx, ndy)
      else {
        val ia = 0.95f * a
        if (w.edged) {
          // The wheel of its cuts: behind its butt, then behind the point that leads
          Slashes.swoosh(sb, sx, sy, sp + w.tip + 3.1416f, 2.2f, s * w.reach * 0.78f, s * 0.38f, ISO_Y, 12, 2f,
            cr * 0.14f, cg * 0.14f, cb * 0.2f, cr * 0.42f, cg * 0.42f, cb * 0.52f, cr, cg, cb, ia * 0.85f, 0.32f)
          Slashes.swoosh(sb, sx, sy, sp + w.tip, 2.9f, s * w.reach, s * 0.66f, ISO_Y, 16, 2.4f,
            cr * 0.14f, cg * 0.14f, cb * 0.2f, cr * 0.42f, cg * 0.42f, cb * 0.52f, cr, cg, cb, ia, 0.32f)
        } else
          // The femur's: the Skeleton King's corpse-green, faint and uninked
          Slashes.swoosh(sb, sx, sy, sp + w.tip, 2.6f, s * w.reach, s * 0.5f, ISO_Y, 12, 0f,
            0f, 0f, 0f, 0.3f, 0.52f, 0.18f, 0.62f, 0.86f, 0.42f, 0.55f * a, 0.3f)
        setFrame(sx, sy, ca, sa, s, 1f)
        drawWeapon(sb, w, a, clampF(s * 0.12f, 1.6f, 2.8f))
        edgeGlint(sb, w.glx, w.gly, kOf(w.glTone), s, a)
      }
      drawChargeCrackle(sx, sy, s * 1.3f, r, g, b, a, sb, spin, proj.chargeLevel)
      drawReturnGhosts(sx, sy, s * 0.9f, r, g, b, a, sb, proj)
    }
  }

  // ── Cards ──
  private val CARD_O = Array(-0.72f, -0.42f, -0.64f, -0.50f, 0.64f, -0.50f, 0.72f, -0.42f,
    0.72f, 0.42f, 0.64f, 0.50f, -0.64f, 0.50f, -0.72f, 0.42f)
  private val CARD_IN = Array(-0.62f, -0.36f, -0.56f, -0.42f, 0.56f, -0.42f, 0.62f, -0.36f,
    0.62f, 0.36f, 0.56f, 0.42f, -0.56f, 0.42f, -0.62f, 0.36f)
  private val CARD_OX = CARD_O.indices.collect { case i if (i & 1) == 0 => CARD_O(i) }.toArray
  private val CARD_OY = CARD_O.indices.collect { case i if (i & 1) == 1 => CARD_O(i) }.toArray
  private val CARD_IX = CARD_IN.indices.collect { case i if (i & 1) == 0 => CARD_IN(i) }.toArray
  private val CARD_IY = CARD_IN.indices.collect { case i if (i & 1) == 1 => CARD_IN(i) }.toArray
  private val PIP = rhomb(0f, 0f, 0.36f, 0.3f)
  private val PIP_X = Array(PIP(0), PIP(2), PIP(4), PIP(6)); private val PIP_Y = Array(PIP(1), PIP(3), PIP(5), PIP(7))
  // A spade, point toward +x: a heart's two lobes and its point, and a stem
  private val SPADE_L = octo(-0.1f, -0.14f, 0.17f, 0.17f); private val SPADE_R = octo(-0.1f, 0.14f, 0.17f, 0.17f)
  private val SPADE_LX = SPADE_L.indices.collect { case i if (i & 1) == 0 => SPADE_L(i) }.toArray
  private val SPADE_LY = SPADE_L.indices.collect { case i if (i & 1) == 1 => SPADE_L(i) }.toArray
  private val SPADE_RX = SPADE_R.indices.collect { case i if (i & 1) == 0 => SPADE_R(i) }.toArray
  private val SPADE_RY = SPADE_R.indices.collect { case i if (i & 1) == 1 => SPADE_R(i) }.toArray
  private val SPADE_TX = Array(0.38f, -0.1f, -0.1f); private val SPADE_TY = Array(0f, -0.3f, 0.3f)
  private val SPADE_SX = Array(-0.14f, -0.42f, -0.42f); private val SPADE_SY = Array(0f, -0.12f, 0.12f)
  private val _starX = new Array[Float](10)
  private val _starY = new Array[Float](10)

  /** A playing card flipping about its short axis as it flies: its face, then its back, the edge between them a
    * sliver that glints. The Jester's (WPN_CARD) a red diamond on white, a purple back with a red diamond; the
    * Gambler's ace (WPN_SPADE) a black spade, a wine back with a gold diamond; his wild card (WPN_JOKER) gold,
    * a gold star on its face and its back. */
  private def drawCard(sb: ShapeBatch, kind: Int, sx: Float, sy: Float, sp: Float, s: Float,
                       r: Float, g: Float, b: Float, a: Float, ndx: Float, ndy: Float): Unit = {
    val flip = Math.cos(sp * 1.1).toFloat
    val face = flip >= 0f
    val sclX = Math.max(0.16f, Math.abs(flip))
    // The air it cuts, in its colour: no ink
    Slashes.swoosh(sb, sx, sy, sp + 0.6f, 2.4f, s * 1.0f, s * 0.42f, ISO_Y, 12, 0f,
      0f, 0f, 0f, r * 0.6f, g * 0.6f, b * 0.6f, mix(r, 1f, 0.3f), mix(g, 1f, 0.3f), mix(b, 1f, 0.3f), 0.5f * a, 0.3f)
    val ca = Math.cos(sp).toFloat; val sa = Math.sin(sp).toFloat
    setFrame(sx, sy, ca, sa, s, sclX)
    blit(CARD_OX, CARD_OY, 8)
    Shafts.fillFat(sb, _bx, _by, 8, clampF(s * 0.1f, 1.5f, 2.4f), 0.1f, 0.06f, 0.1f, 0.95f * a)
    // Its face white, or its back's field; the card's edge paler by the light as it tips
    val edge = 0.06f * _k
    if (face) {
      // A rim in its colour round a white face
      if (kind == WPN_SPADE) sb.fillPolygon(_bx, _by, 8, 0.12f, 0.1f, 0.14f, a)
      else sb.fillPolygon(_bx, _by, 8, r, g, b, a)
      blit(CARD_IX, CARD_IY, 8)
      sb.fillPolygon(_bx, _by, 8, Math.min(1f, 0.95f + edge), Math.min(1f, 0.94f + edge), Math.min(1f, 0.9f + edge), a)
    }
    else {
      if (kind == WPN_JOKER) sb.fillPolygon(_bx, _by, 8, 0.98f, 0.86f, 0.4f, a)
      else if (kind == WPN_SPADE) sb.fillPolygon(_bx, _by, 8, 0.96f, 0.9f, 0.76f, a)
      else sb.fillPolygon(_bx, _by, 8, 0.96f, 0.86f, 0.98f, a)
      blit(CARD_IX, CARD_IY, 8)
      if (kind == WPN_JOKER) sb.fillPolygon(_bx, _by, 8, 0.84f, 0.56f, 0.12f, a)
      else if (kind == WPN_SPADE) sb.fillPolygon(_bx, _by, 8, 0.56f, 0.08f, 0.12f, a)
      else sb.fillPolygon(_bx, _by, 8, 0.46f, 0.18f, 0.62f, a)
    }
    if (kind == WPN_SPADE && face) {
      blit(SPADE_LX, SPADE_LY, 8); sb.fillPolygon(_bx, _by, 8, 0.1f, 0.09f, 0.12f, a)
      blit(SPADE_RX, SPADE_RY, 8); sb.fillPolygon(_bx, _by, 8, 0.1f, 0.09f, 0.12f, a)
      blit(SPADE_TX, SPADE_TY, 3); sb.fillPolygon(_bx, _by, 3, 0.1f, 0.09f, 0.12f, a)
      blit(SPADE_SX, SPADE_SY, 3); sb.fillPolygon(_bx, _by, 3, 0.1f, 0.09f, 0.12f, a)
    } else if (kind == WPN_JOKER) {
      // A five-pointed star, fanned from its middle
      var i = 0
      while (i < 10) {
        val rad = if ((i & 1) == 0) 0.42f else 0.18f
        val an = i * 0.6283f
        val lx = Math.cos(an).toFloat * rad; val ly = Math.sin(an).toFloat * rad * 1.2f
        _starX(i) = tx(lx, ly); _starY(i) = ty(lx, ly)
        i += 1
      }
      if (face) sb.fillFan(_cx, _cy, _starX, _starY, 10, 0.92f, 0.62f, 0.1f, a)
      else sb.fillFan(_cx, _cy, _starX, _starY, 10, 1f, 0.94f, 0.62f, a)
    } else {
      blit(PIP_X, PIP_Y, 4)
      if (face) sb.fillPolygon(_bx, _by, 4, r, g, b, a)
      else if (kind == WPN_SPADE) sb.fillPolygon(_bx, _by, 4, 1f, 0.8f, 0.3f, a)
      else sb.fillPolygon(_bx, _by, 4, 0.92f, 0.22f, 0.28f, a)
    }
    if (face && kind != WPN_JOKER) {
      // The corners' small pips
      var c = 0
      while (c < 2) {
        val sg = if (c == 0) -1f else 1f
        var i = 0
        while (i < 4) { _bx(i) = tx(sg * 0.5f + PIP_X(i) * 0.3f, sg * 0.28f + PIP_Y(i) * 0.3f); _by(i) = ty(sg * 0.5f + PIP_X(i) * 0.3f, sg * 0.28f + PIP_Y(i) * 0.3f); i += 1 }
        if (kind == WPN_SPADE) sb.fillPolygon(_bx, _by, 4, 0.1f, 0.09f, 0.12f, a)
        else sb.fillPolygon(_bx, _by, 4, r, g, b, a)
        c += 1
      }
    }
    // Edge on, it catches the light
    if (sclX < 0.4f) Shafts.glint(sb, sx, sy - s * 0.1f, s * 0.75f * (0.4f - sclX) / 0.24f, 1f, 1f, 1f, 0.9f * a)
  }

  // ── Throwing stars ──
  private val ROGUE_BLADE = Array(0.16f, -0.34f, 0.74f, -0.30f, 1.30f, -0.02f, 0.60f, 0.26f, 0.14f, 0.30f)
  private val ASSN_BLADE = Array(0.14f, -0.30f, 0.70f, -0.40f, 1.30f, -0.30f, 0.66f, 0.06f, 0.14f, 0.26f)
  // Each blade's two faces along its ridge (from the hub to its tip): toward -y and toward +y
  private def starFaces(b: Array[Float]): (Array[Float], Array[Float], Array[Float], Array[Float]) = {
    val hx = (b(0) + b(8)) * 0.5f; val hy = (b(1) + b(9)) * 0.5f
    (Array(hx, b(0), b(2), b(4)), Array(hy, b(1), b(3), b(5)), Array(hx, b(4), b(6), b(8)), Array(hy, b(5), b(7), b(9)))
  }
  private def turnQ(xs: Array[Float], ys: Array[Float], q: Int): (Array[Float], Array[Float]) = {
    val ox = xs.indices.map(i => q match { case 0 => xs(i); case 1 => -ys(i); case 2 => -xs(i); case _ => ys(i) }).toArray
    val oy = xs.indices.map(i => q match { case 0 => ys(i); case 1 => xs(i); case 2 => -ys(i); case _ => -xs(i) }).toArray
    (ox, oy)
  }
  // [kind][q]: the blade's outline, its -y face, its +y face
  private val STAR_O: Array[Array[(Array[Float], Array[Float])]] = Array(ROGUE_BLADE, ROGUE_BLADE, ASSN_BLADE).map { b =>
    val xs = Array(b(0), b(2), b(4), b(6), b(8)); val ys = Array(b(1), b(3), b(5), b(7), b(9))
    Array.tabulate(4)(q => turnQ(xs, ys, q))
  }
  private val STAR_FN: Array[Array[(Array[Float], Array[Float])]] = Array(ROGUE_BLADE, ROGUE_BLADE, ASSN_BLADE).map { b =>
    val f = starFaces(b); Array.tabulate(4)(q => turnQ(f._1, f._2, q))
  }
  private val STAR_FP: Array[Array[(Array[Float], Array[Float])]] = Array(ROGUE_BLADE, ROGUE_BLADE, ASSN_BLADE).map { b =>
    val f = starFaces(b); Array.tabulate(4)(q => turnQ(f._3, f._4, q))
  }
  private val HUB = octo(0f, 0f, 0.3f, 0.3f)
  private val HUB_X = HUB.indices.collect { case i if (i & 1) == 0 => HUB(i) }.toArray
  private val HUB_Y = HUB.indices.collect { case i if (i & 1) == 1 => HUB(i) }.toArray

  /**
   * A four-bladed throwing star lying in the ground plane, spinning: each blade inked, its two faces either side
   * of its ridge lit or shaded by how they have turned to the light, so light runs round it as it spins and a
   * glint fires off whichever tip has the light; a hub with a hole; two cuts swept round opposite one another in
   * `cut`. The Rogue's (STAR_ROGUE) bright steel on a teal cord, his toxic one (STAR_TOXIC) coated green and
   * flinging drips, the Assassin's (STAR_ASSASSIN) hooked gunmetal with his scarf's red ribbon streaming off it.
   */
  private[projectiles] def shuriken(r: Float, g: Float, b: Float, size: Float = 26f, cut: Int = -1,
                                    kind: Int = STAR_ROGUE): Renderer = {
    val cr = if (cut < 0) r else ((cut >> 16) & 0xFF) / 255f
    val cg = if (cut < 0) g else ((cut >> 8) & 0xFF) / 255f
    val cb = if (cut < 0) b else (cut & 0xFF) / 255f
    val outl = STAR_O(kind); val fn = STAR_FN(kind); val fp = STAR_FP(kind)
    // Steel, or the green it is coated in, or gunmetal
    val mr = if (kind == STAR_TOXIC) 0.46f else if (kind == STAR_ASSASSIN) 0.44f else 0.76f
    val mg = if (kind == STAR_TOXIC) 0.78f else if (kind == STAR_ASSASSIN) 0.46f else 0.8f
    val mb = if (kind == STAR_TOXIC) 0.36f else if (kind == STAR_ASSASSIN) 0.56f else 0.9f
    (proj, sx, sy, sb, tick) => {
      val spin = tick * 0.55 + proj.id * 2.1
      computeAllDynamics(proj, r, g, b, spin)
      val a = dynAlpha
      // Steel doesn't inflate with charge: a 2x throwing star reads as a bug
      val ds = Math.min(dynScale, 1.3f)
      val s = size * 0.62f * ds
      screenDir(proj)
      val ndx = _sdx; val ndy = _sdy
      val sp = spin.toFloat
      val ca = Math.cos(spin).toFloat; val sa = Math.sin(spin).toFloat

      sb.fillOval(sx + 2f, sy + s * 0.62f, s * 0.95f, s * 0.28f, 0f, 0f, 0f, 0.24f * a, 12)
      if (kind == STAR_ASSASSIN) {
        // His scarf's red ribbon, tied to the hub and streaming back off it, rippling
        val px = -ndy; val py = ndx
        var i = 0
        while (i < 5) {
          val t = i / 4f
          val wv = Math.sin(sp * 0.9 - i * 1.3).toFloat * s * 0.22f * t
          _pvX(i) = sx - ndx * s * 1.9f * t + px * wv; _pvY(i) = sy - ndy * s * 1.9f * t + py * wv
          i += 1
        }
        sb.strokePolylineTapered(_pvX, _pvY, 5, s * 0.5f, s * 0.2f, 0.2f, 0.02f, 0.04f, 0.92f * a, 0.6f * a)
        sb.strokePolylineTapered(_pvX, _pvY, 5, s * 0.34f, s * 0.08f, 0.9f, 0.14f, 0.16f, a, 0.7f * a)
      } else if (kind == STAR_TOXIC) {
        // Drips flung off it, falling behind
        var i = 0
        while (i < 3) {
          val t = Glyphs.loop(proj.id + tick, 0.06, i / 3.0)
          val dx = sx - ndx * s * (0.6f + 1.8f * t) + hash2(proj.id, i) * s * 0.5f
          val dy = sy - ndy * s * (0.6f + 1.8f * t) + t * t * s * 0.6f
          val dr = s * 0.12f * (1f - t * 0.5f)
          sb.fillOval(dx, dy, dr + 1f, dr * 1.25f + 1f, 0.06f, 0.2f, 0.04f, 0.8f * a * (1f - t), 6)
          sb.fillOval(dx, dy, dr, dr * 1.25f, 0.5f, 0.92f, 0.3f, a * (1f - t), 6)
          i += 1
        }
      }
      // The cuts its points leave, opposite one another
      var c = 0
      while (c < 2) {
        Slashes.swoosh(sb, sx, sy, sp + c * 3.1416f, 2.1f, s * 1.5f, s * 0.5f, ISO_Y, 12, 2f,
          cr * 0.14f, cg * 0.14f, cb * 0.2f, cr * 0.42f, cg * 0.42f, cb * 0.52f, cr, cg, cb, 0.95f * a, 0.3f)
        c += 1
      }
      setFrame(sx, sy, ca, sa, s, 1f)
      val inkW = clampF(s * 0.13f, 1.5f, 2.6f)
      var q = 0
      while (q < 4) {
        val o = outl(q); blit(o._1, o._2, 5)
        Shafts.fillFat(sb, _bx, _by, 5, inkW, 0.06f, 0.05f, 0.08f, 0.96f * a)
        q += 1
      }
      blit(HUB_X, HUB_Y, 8)
      Shafts.fillFat(sb, _bx, _by, 8, inkW, 0.06f, 0.05f, 0.08f, 0.96f * a)
      // Each blade's faces: the light comes round them a quarter turn apart
      var bestK = -2f; var bestQ = 0
      q = 0
      while (q < 4) {
        // A blade's -y face, its frame turned q quarter turns: local -y of blade q
        val kq = if (q == 0) _k else if (q == 2) -_k else {
          val lx = if (q == 1) 1f else -1f
          val vx = lx * ca; val vy = lx * sa * ISO_Y
          (vx * KEY_LIGHT_X + vy * KEY_LIGHT_Y) / Math.max(0.05f, Math.sqrt(vx * vx + vy * vy).toFloat)
        }
        val n = fn(q); blit(n._1, n._2, 4)
        sb.fillPolygon(_bx, _by, 4, lit(mr, kq), lit(mg, kq), lit(mb, kq), a)
        val p = fp(q); blit(p._1, p._2, 4)
        sb.fillPolygon(_bx, _by, 4, lit(mr * 0.9f, -kq), lit(mg * 0.9f, -kq), lit(mb * 0.9f, -kq), a)
        if (kq > bestK) { bestK = kq; bestQ = q }
        if (-kq > bestK) { bestK = -kq; bestQ = q }
        q += 1
      }
      // The hub: dark iron, a corded ring in the Rogue's teal or the Assassin's violet, a hole
      blit(HUB_X, HUB_Y, 8)
      if (kind == STAR_ASSASSIN) sb.fillPolygon(_bx, _by, 8, 0.5f, 0.32f, 0.7f, a)
      else sb.fillPolygon(_bx, _by, 8, 0.18f, 0.58f, 0.6f, a)
      sb.fillOval(sx, sy, s * 0.13f, s * 0.13f * ISO_Y, 0.06f, 0.05f, 0.08f, a, 6)
      // The tip with the light on it glints
      val tq = bestQ
      val tlx = if (tq == 0) 1.22f else if (tq == 2) -1.22f else 0f
      val tly = if (tq == 1) 1.22f else if (tq == 3) -1.22f else 0f
      edgeGlint(sb, tlx, tly, bestK, s * 0.6f, a)
      drawChargeCrackle(sx, sy, s * 1.3f, r, g, b, a, sb, spin, proj.chargeLevel)
      drawReturnGhosts(sx, sy, s * 0.9f, r, g, b, a, sb, proj)
    }
  }
}
