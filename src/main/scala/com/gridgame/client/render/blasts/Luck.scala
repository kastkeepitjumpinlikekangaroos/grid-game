package com.gridgame.client.render.blasts

import GLBlastRenderers._
import BlastKit._
import Pieces.{gx, gy, streaks}
import Toon.{pal, shock, popBack, INK, SHADE, BODY, LIGHT, HOT}
import Arcana.{popFlat, twinkles}

/**
 * Luck: the Gambler's Lucky Streak, the jackpot. A gold pop on the ground and a gold ring racing out over it; his coins
 * (agent 16's: gold 1/0.8/0.24 inked 0.4/0.24/0.04) flung up flipping, falling with their weight, bouncing and lying
 * there; his cards (the ace of spades and a heart, their backs his wine) flung up and fluttering down face and back by
 * turns; a pair of dice tumbling, bouncing twice and coming to rest; gold stars spinning out; and the streaks of the
 * haste it gives him.
 */
private[blasts] object Luck {
  // ink, shade, body, light, hot
  private val GOLD = pal(0x66380A, 0xC88A14, 0xFFCC3D, 0xFFF0A0, 0xFFFFF0)
  private val STAR = pal(0x5A3404, 0xE0A020, 0xFFD24A, 0xFFF2A0, 0xFFFFFF)
  private val CARD_INK_R = 0.14f; private val CARD_INK_G = 0.08f; private val CARD_INK_B = 0.12f
  private val _cx = new Array[Float](8)
  private val _cy = new Array[Float](8)

  /** Where a thing flung up out of the middle is at `u` of its flight: out along `th` to `d` of the footprint, up to
    * `zMax` units, landing at `land` and bouncing once lower to `bounce`. Into (_fx, _fy, _fz). */
  private var _fx = 0f; private var _fy = 0f; private var _fz = 0f
  private def flight(u: Float, th: Float, d: Float, zMax: Float, land: Float, bounce: Float): Unit = {
    val rho = 0.06f + (d - 0.06f) * (if (u < land) easeOut(u / land) * 0.85f
                                     else 0.85f + 0.15f * easeOut(Math.min(1f, (u - land) / (bounce - land))))
    _fz = if (u < land) { val v = u / land; zMax * 4f * v * (1f - v) }
          else if (u < bounce) { val v = (u - land) / (bounce - land); zMax * 0.24f * 4f * v * (1f - v) }
          else 0f
    _fx = gx(cosf(th), rho); _fy = gy(sinf(th), rho)
  }

  /** A gold coin at (x, y), `r` across, turned edge-on by `flip` (1 face on), or lying flat on the ground (`flat`). */
  private def coin(x: Float, y: Float, r: Float, flip: Float, flat: Boolean, a: Float): Unit = {
    if (a <= 0.02f || r < 0.8f) return
    val rx = if (flat) r else r * (0.22f + 0.78f * flip)
    val ry = if (flat) r * 0.52f else r
    sb.fillOval(x, y, rx + 1.3f, ry + 1.3f, GOLD(INK), GOLD(INK + 1), GOLD(INK + 2), 0.92f * a, 12)
    // its face, the rim showing a tone down below it (its thickness)
    sb.fillOval(x, y, rx, ry, GOLD(SHADE), GOLD(SHADE + 1), GOLD(SHADE + 2), a, 12)
    if (!flat) sb.fillOval(x - rx * 0.06f, y - ry * 0.1f, rx * 0.84f, ry * 0.84f, GOLD(BODY), GOLD(BODY + 1), GOLD(BODY + 2), a, 9)
    if (rx > 2f) sb.fillOval(x - rx * 0.3f, y - ry * 0.34f, rx * 0.26f, ry * 0.2f, GOLD(HOT), GOLD(HOT + 1), GOLD(HOT + 2), a, 6)
  }

  /** A playing card at (x, y), `s` half its height, turned `ang`, its width `flip` (its sign which side shows): its face
    * white with a pip (`spade` black, else a red heart), its back his wine with a gold border. */
  private def card(x: Float, y: Float, s: Float, ang: Float, flip: Float, spade: Boolean, a: Float): Unit = {
    if (a <= 0.02f || s < 1f) return
    val hw = s * 0.7f * Math.max(0.12f, Math.abs(flip))
    val c = cosf(ang); val sn = sinf(ang)
    var pass = 0
    while (pass < 3) {
      val e = if (pass == 0) 1.4f else if (pass == 1) 0f else -s * 0.14f
      val w = hw + e; val h = s + e
      if (w > 0.3f && h > 0.3f) {
        _cx(0) = x - c * w + sn * h; _cy(0) = y - sn * w - c * h
        _cx(1) = x + c * w + sn * h; _cy(1) = y + sn * w - c * h
        _cx(2) = x + c * w - sn * h; _cy(2) = y + sn * w + c * h
        _cx(3) = x - c * w - sn * h; _cy(3) = y - sn * w + c * h
        if (pass == 0) sb.fillPolygon(_cx, _cy, 4, CARD_INK_R, CARD_INK_G, CARD_INK_B, 0.92f * a)
        else if (flip >= 0f) {
          if (pass == 1) sb.fillPolygon(_cx, _cy, 4, 0.99f, 0.98f, 0.94f, a)
        } else {
          if (pass == 1) sb.fillPolygon(_cx, _cy, 4, 0.95f, 0.78f, 0.3f, a)
          else sb.fillPolygon(_cx, _cy, 4, 0.5f, 0.08f, 0.18f, a)
        }
      }
      pass += 1
    }
    if (flip >= 0f && hw > 1f) {
      // the pip: a spade (a round bottom, a point up, a stem) or a heart (two lobes over a point)
      val ps = s * 0.34f
      val r = if (spade) 0.1f else 0.86f; val g = if (spade) 0.08f else 0.12f; val b = if (spade) 0.12f else 0.16f
      val sq = Math.max(0.12f, Math.abs(flip))
      val px = x; val py = y
      if (spade) {
        sb.fillOval(px - ps * 0.42f * sq * c, py + ps * 0.2f, ps * 0.5f * sq, ps * 0.48f, r, g, b, a, 8)
        sb.fillOval(px + ps * 0.42f * sq * c, py + ps * 0.2f, ps * 0.5f * sq, ps * 0.48f, r, g, b, a, 8)
        _cx(0) = px - ps * 0.88f * sq; _cy(0) = py + ps * 0.2f
        _cx(1) = px; _cy(1) = py - ps * 1.05f
        _cx(2) = px + ps * 0.88f * sq; _cy(2) = py + ps * 0.2f
        sb.fillPolygon(_cx, _cy, 3, r, g, b, a)
      } else {
        sb.fillOval(px - ps * 0.42f * sq * c, py - ps * 0.24f, ps * 0.5f * sq, ps * 0.48f, r, g, b, a, 8)
        sb.fillOval(px + ps * 0.42f * sq * c, py - ps * 0.24f, ps * 0.5f * sq, ps * 0.48f, r, g, b, a, 8)
        _cx(0) = px - ps * 0.9f * sq; _cy(0) = py - ps * 0.1f
        _cx(1) = px + ps * 0.9f * sq; _cy(1) = py - ps * 0.1f
        _cx(2) = px; _cy(2) = py + ps * 1f
        sb.fillPolygon(_cx, _cy, 3, r, g, b, a)
      }
    }
  }

  // The pips of a die's face, in its unit square, for 1 to 6
  private val PIPS_X = Array(Array(0f), Array(-0.5f, 0.5f), Array(-0.5f, 0f, 0.5f), Array(-0.5f, 0.5f, -0.5f, 0.5f),
    Array(-0.5f, 0.5f, 0f, -0.5f, 0.5f), Array(-0.5f, 0.5f, -0.5f, 0.5f, -0.5f, 0.5f))
  private val PIPS_Y = Array(Array(0f), Array(-0.5f, 0.5f), Array(-0.5f, 0f, 0.5f), Array(-0.5f, -0.5f, 0.5f, 0.5f),
    Array(-0.5f, -0.5f, 0f, 0.5f, 0.5f), Array(-0.5f, -0.5f, 0f, 0f, 0.5f, 0.5f))

  /** A die tumbling in the air at (x, y): a square `s` across turned `ang`, inked, white, `face` (1-6) of pips on it. */
  private def dieTumbling(x: Float, y: Float, s: Float, ang: Float, face: Int, a: Float): Unit = {
    if (a <= 0.02f) return
    val c = cosf(ang); val sn = sinf(ang)
    var pass = 0
    while (pass < 2) {
      val h = s * 0.5f + (if (pass == 0) 1.5f else 0f)
      _cx(0) = x + (-h * c + h * sn); _cy(0) = y + (-h * sn - h * c)
      _cx(1) = x + (h * c + h * sn); _cy(1) = y + (h * sn - h * c)
      _cx(2) = x + (h * c - h * sn); _cy(2) = y + (h * sn + h * c)
      _cx(3) = x + (-h * c - h * sn); _cy(3) = y + (-h * sn + h * c)
      if (pass == 0) sb.fillPolygon(_cx, _cy, 4, CARD_INK_R, CARD_INK_G, CARD_INK_B, 0.95f * a)
      else sb.fillPolygon(_cx, _cy, 4, 0.99f, 0.97f, 0.93f, a)
      pass += 1
    }
    val px = PIPS_X(face - 1); val py = PIPS_Y(face - 1)
    val pr = s * 0.1f
    var i = 0
    while (i < px.length) {
      val lx = px(i) * s * 0.55f; val ly = py(i) * s * 0.55f
      val px0 = x + lx * c - ly * sn; val py0 = y + lx * sn + ly * c
      sb.fillRect(px0 - pr, py0 - pr, 2f * pr, 2f * pr, if (face == 1) 0.86f else 0.12f, 0.1f, 0.14f, a)
      i += 1
    }
  }

  /** A die at rest on the ground at (x, y), `s` across, its `face` up: `Toon.cube`'s cube in white, pips on its top. */
  private val DIE = pal(0x241420, 0xB8AFA8, 0xE8E2DA, 0xFFFFFF, 0xFFFFFF)
  private def dieAtRest(x: Float, y: Float, s: Float, face: Int, a: Float): Unit = {
    if (a <= 0.02f) return
    Toon.cube(x, y, s, DIE, a)
    // its top's middle, and its two half-diagonals across the rhombus
    val tx = x; val ty = y - s * 0.55f - s * 0.25f
    val px = PIPS_X(face - 1); val py = PIPS_Y(face - 1)
    val pr = s * 0.08f
    var i = 0
    while (i < px.length) {
      // the top's square: u along its lower right edge, v along its lower left
      val u = px(i) * 1.1f; val v = py(i) * 1.1f
      sb.fillRect(tx + (u - v) * s * 0.25f - pr, ty + (u + v) * s * 0.125f - pr * 0.6f, 2f * pr, 1.2f * pr,
        if (face == 1) 0.86f else 0.12f, 0.1f, 0.14f, a)
      i += 1
    }
  }

  private[blasts] def luck(): Unit = {
    // The jackpot: a gold pop on the ground, a gold ring racing out over it, the streaks of his haste
    popFlat(0f, 0.18f, 0.42f, 12, GOLD, 2400)
    shock(0f, 0.42f, 7f, GOLD)
    streaks(10, 0.02f, 0.35f, 0.2f, 1f, 0.3f, 2.6f, 1f, 0.84f, 0.3f, 0.85f, 1)
    val s0 = seed * 7 + 2410
    // Coins: flung up flipping, falling with their weight, bouncing, lying there gold on the ground
    val nc = Math.max(4, (6 * det + 0.5f).toInt)
    var i = 0
    while (i < nc) {
      val hA = hash(s0, i * 5); val hB = h01(s0, i * 5 + 1); val hC = h01(s0, i * 5 + 2)
      val u = seg(T, 0.01f * i, 0.95f)
      if (u > 0f && u < 1f) {
        val th = (i + 0.45f * hA) * TWO_PI / nc
        val land = 0.4f + 0.16f * hC; val bounce = land + 0.16f
        flight(u, th, 0.5f + 0.42f * hB, (56f + 18f * hB) * k, land, bounce)
        val a = 1f - smooth(seg(u, 0.78f, 1f))
        val r = (2.7f + 1.1f * hC) * k
        val resting = u >= bounce
        if (resting) {
          if (layer == GROUND) coin(_fx, _fy, r, 1f, flat = true, a)
        } else if (layer == AIR) {
          if (_fz > 2f) sb.fillOval(_fx, _fy, r * 0.9f, r * 0.36f, 0f, 0f, 0f, 0.2f * a, 8)
          coin(_fx, _fy - _fz - r, r, Math.abs(cosf(u * (14f + 8f * hB) + hA * 3f)), flat = false, a)
        }
      }
      i += 1
    }
    // Dice: two, tumbling high, bouncing twice and coming to rest showing their faces
    i = 0
    while (i < 2) {
      val hA = hash(s0, 90 + i); val hB = h01(s0, 91 + i * 3)
      val u = seg(T, 0.02f, 0.97f)
      if (u > 0f && u < 1f) {
        val th = (if (i == 0) 0.6f else 3.6f) + hA * 0.8f
        val land = 0.34f + 0.06f * i; val bounce = land + 0.2f
        flight(u, th, 0.42f + 0.2f * hB, 66f * k, land, bounce)
        val a = 1f - smooth(seg(u, 0.82f, 1f))
        val s = 6.4f * k
        // its face up the same from its landing on; tumbling, it turns over every so often
        val rest = 2 + ((seed + i * 3) & 3)
        if (u >= bounce) {
          if (layer == GROUND) dieAtRest(_fx, _fy, s, rest, a)
        } else if (layer == AIR) {
          if (_fz > 2f) sb.fillOval(_fx, _fy, s * 0.6f, s * 0.24f, 0f, 0f, 0f, 0.2f * a, 8)
          val spin = u * (16f + 6f * hB) * (if (i == 0) 1f else -1f)
          val face = if (u >= land) rest else 1 + ((u * 14f).toInt + i * 2) % 6
          dieTumbling(_fx, _fy - _fz - s * 0.6f, s, spin, face, a)
        }
      }
      i += 1
    }
    if (layer != AIR) return
    // Cards: flung up fast, then fluttering down, swaying, face and back by turns
    val nk = Math.max(3, (5 * det + 0.5f).toInt)
    i = 0
    while (i < nk) {
      val hA = hash(s0, 40 + i * 4); val hB = h01(s0, 41 + i * 4); val hC = h01(s0, 42 + i * 4)
      val u = seg(T, 0f, 0.96f)
      val th = (i + 0.5f * hA) * TWO_PI / nk + 0.4f
      val d = 0.45f + 0.45f * hB
      val v = Math.min(1f, u / (0.78f + 0.15f * hC))
      val zMax = (62f + 16f * hB) * k
      val z = if (v < 0.22f) zMax * easeOut(v / 0.22f) else zMax * (1f - smooth((v - 0.22f) / 0.78f))
      val rho = 0.06f + (d - 0.06f) * (if (v < 0.22f) easeOut(v / 0.22f) * 0.7f else 0.7f + 0.3f * (v - 0.22f) / 0.78f)
      val sway = if (v < 1f) sinf(v * 8f + hA * 5f) * 5f * k * Math.min(1f, v * 3f) else 0f
      val a = 1f - smooth(seg(u, 0.8f, 1f))
      card(gx(cosf(th), rho) + sway, gy(sinf(th), rho) - z, 4.5f * k, sinf(v * 6f + hC * 4f) * 0.8f + hA,
        cosf(v * 11f + hB * 6f), (i & 1) == 0, a)
      i += 1
    }
    // Stars spinning out, and the gold twinkling
    i = 0
    while (i < 3) {
      val hA = hash(s0, 70 + i); val hB = h01(s0, 71 + i * 2)
      val u = seg(T, 0.02f, 0.7f)
      if (u > 0f && u < 1f) {
        val th = (i + 0.5f + 0.4f * hA) * TWO_PI / 3
        val rho = 0.1f + 0.75f * easeOut(u) * (0.7f + 0.3f * hB)
        val z = (48f + 20f * hB) * k * sinf(Math.min(1f, u * 1.3f) * PI * 0.85f + 0.15f)
        Matter.star(gx(cosf(th), rho), gy(sinf(th), rho) - z, 3.8f * k * popBack(Math.min(1f, u * 5f)), u * 9f * (if ((i & 1) == 0) 1f else -1f),
          STAR, 1f - smooth(seg(u, 0.6f, 1f)))
      }
      i += 1
    }
    twinkles(2, 0.05f, 0.75f, 0.7f, 34f, 4.5f, GOLD, 2420)
  }
}
