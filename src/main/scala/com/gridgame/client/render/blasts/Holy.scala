package com.gridgame.client.render.blasts

import GLBlastRenderers._
import BlastKit._
import Pieces.{gx, gy}
import Toon.{pal, flashStar, shock, chunks, popBack, K_CHIP, INK, SHADE, BODY, LIGHT, HOT}
import Arcana.{beam, twinkles}

/**
 * Holy light, each its thrower's, in the gold of their projectiles (agent 06's: ink 0.4/0.22/0.03, body 1/0.8/0.22, pale
 * 1/0.94/0.6, white 1/1/0.92): the Cleric's smite, a beam of light driven down out of the sky onto a sun lying on the
 * ground with a cross at its heart; the Cleric's judgment, a golden glyph and a crown of beams driven down round its edge
 * one after another, feathers of the wings that carried it drifting down; and the Crusader's shield bash, his shield
 * (gold, white, a red cross) flashing up over a gold quake racing out.
 */
private[blasts] object Holy {
  // ink, shade, body, light, hot
  private val HOLY = pal(0x66380A, 0xCC8A1F, 0xFFCC38, 0xFFF099, 0xFFFFEB)
  private val PALE = pal(0x66380A, 0xE6B84A, 0xFFE68C, 0xFFF6C8, 0xFFFFFF)
  private val FEATHER = pal(0x4A3A1C, 0xC8BFA8, 0xFFFCF2, 0xF2D27A, 0xFFFFFF)
  private val ROCK = pal(0x2A1E10, 0x6B5A48, 0x96826A, 0xEADCB8, 0xFFF6DC)
  private val DUST = pal(0x4A402E, 0x9A8E76, 0xC8BCA4, 0xEAE2D0, 0xFFFFFF)
  private val SHIELD_RED = pal(0x40080A, 0x8A1418, 0xD8262A, 0xFF6A5E, 0xFFFFFF)

  /** A sun lying on the ground: `rays` long points and short between, `size` of the footprint out, turned `rot`, inked,
    * white at its heart going to gold. */
  private def sun(size: Float, rays: Int, rot: Float, a: Float): Unit = {
    if (layer != GROUND || a <= 0.01f || size <= 0.01f) return
    Matter.burstG(cx, cy, W * size, H / W, rays, 0.56f, rot, seed + 2201, 2.2f * k, HOLY, a)
  }

  /** A cross lying on the ground at the heart of it, upright on the screen (along the ground's own axes it was an X),
    * `s` units across: inked, white-gold. */
  private def cross(s: Float, a: Float): Unit = {
    if (layer != GROUND || a <= 0.01f || s < 2f) return
    val bw = s * 0.15f; val e = 1.4f * k
    val top = cy - s * 0.62f; val bot = cy + s * 0.38f; val arm = cy - s * 0.3f
    sb.fillRect(cx - bw - e, top - e, 2f * (bw + e), bot - top + 2f * e, HOLY(INK), HOLY(INK + 1), HOLY(INK + 2), 0.9f * a)
    sb.fillRect(cx - s * 0.42f - e, arm - bw - e, s * 0.84f + 2f * e, 2f * (bw + e), HOLY(INK), HOLY(INK + 1), HOLY(INK + 2), 0.9f * a)
    sb.fillRect(cx - bw, top, 2f * bw, bot - top, HOLY(HOT), HOLY(HOT + 1), HOLY(HOT + 2), a)
    sb.fillRect(cx - s * 0.42f, arm - bw, s * 0.84f, 2f * bw, HOLY(HOT), HOLY(HOT + 1), HOLY(HOT + 2), a)
  }

  /** A small burst of light lying on the ground at (x, y) where a beam struck, `r` out, over [t0, t0 + len]. */
  private def strike(x: Float, y: Float, r: Float, t0: Float, len: Float, sd: Int): Unit = {
    if (layer != GROUND || T < t0 || T >= t0 + len) return
    val u = (T - t0) / len
    Matter.burstG(x, y, r * popBack(Math.min(1f, u * 3f)), H / W, 8, 0.45f, hash(seed, sd) * 0.6f, seed + sd, 1.8f * k,
      HOLY, 1f - smooth(seg(u, 0.4f, 1f)))
  }

  // The Crusader's heater shield, a unit high: its outline, a point at its foot
  private val SX = Array(-0.9f, 0.9f, 0.94f, 0.62f, 0f, -0.62f, -0.94f)
  private val SY = Array(-1f, -1f, -0.18f, 0.58f, 1.16f, 0.58f, -0.18f)
  private val _hx = new Array[Float](7)
  private val _hy = new Array[Float](7)

  private def shieldPts(x: Float, y: Float, s: Float, grow: Float): Unit = {
    var i = 0
    while (i < 7) { _hx(i) = x + SX(i) * s + Math.signum(SX(i)) * grow; _hy(i) = y + SY(i) * s + Math.signum(SY(i)) * grow; i += 1 }
  }

  /** The Crusader's shield at (x, y), `s` half its height: inked, a gold rim, a white field with his red cross, a shine. */
  private def shield(x: Float, y: Float, s: Float, a: Float): Unit = {
    if (a <= 0.02f || s < 2f) return
    shieldPts(x, y, s, 2.2f * k)
    sb.fillPolygon(_hx, _hy, 7, HOLY(INK), HOLY(INK + 1), HOLY(INK + 2), 0.95f * a)
    shieldPts(x, y, s, 0f)
    sb.fillPolygon(_hx, _hy, 7, HOLY(BODY), HOLY(BODY + 1), HOLY(BODY + 2), a)
    shieldPts(x, y + s * 0.02f, s * 0.78f, 0f)
    sb.fillPolygon(_hx, _hy, 7, 0.98f, 0.97f, 0.93f, a)
    // the red cross, inked
    val bw = s * 0.15f
    sb.fillRect(x - bw - 1f, y - s * 0.7f - 1f, 2f * bw + 2f, s * 1.48f + 2f, SHIELD_RED(INK), SHIELD_RED(INK + 1), SHIELD_RED(INK + 2), a)
    sb.fillRect(x - s * 0.6f - 1f, y - s * 0.32f - bw - 1f, s * 1.2f + 2f, 2f * bw + 2f, SHIELD_RED(INK), SHIELD_RED(INK + 1),
      SHIELD_RED(INK + 2), a)
    sb.fillRect(x - bw, y - s * 0.7f, 2f * bw, s * 1.48f, SHIELD_RED(BODY), SHIELD_RED(BODY + 1), SHIELD_RED(BODY + 2), a)
    sb.fillRect(x - s * 0.6f, y - s * 0.32f - bw, s * 1.2f, 2f * bw, SHIELD_RED(BODY), SHIELD_RED(BODY + 1), SHIELD_RED(BODY + 2), a)
    // a shine down its left, and the rim lit along its top
    sb.strokeLine(x - s * 0.62f, y - s * 0.62f, x - s * 0.46f, y + s * 0.28f, s * 0.12f, 1f, 1f, 1f, 0.85f * a)
    sb.strokeLine(x - s * 0.84f, y - s * 0.93f, x + s * 0.84f, y - s * 0.93f, s * 0.1f, HOLY(LIGHT), HOLY(LIGHT + 1), HOLY(LIGHT + 2), a)
  }

  private[blasts] def holy(st: Int): Unit = {
    if (st == S_SMITE) {
      // The Cleric's smite: a beam out of the sky driven down onto the sun it burns into the ground, a cross at its heart
      val sp = popBack(seg(T, 0f, 0.1f))
      sun(0.6f * sp, 12, hash(seed, 2200) * 0.3f + T * 0.5f, 0.92f * (1f - smooth(seg(T, 0.5f, 0.85f))))
      cross(34f * k * sp, 1f - smooth(seg(T, 0.55f, 0.85f)))
      shock(0f, 0.45f, 7f, HOLY)
      if (layer != AIR) return
      val bp = seg(T, 0f, 0.34f)
      if (bp < 1f) {
        val foot = cy - (1f - easeOut(Math.min(1f, T / 0.035f))) * 200f * k
        beam(cx, foot, W * 0.15f * (1f - smooth(seg(bp, 0.25f, 1f))), 240f * k - (cy - foot), HOLY, 1f, 1.8f * k)
      }
      flashStar(0.1f, 0.3f, 8, HOLY, lift = 0.06f)
      Matter.leaves(4, 0.04f, 0.98f, 0.85f, 54f, 3.6f, FEATHER, 2210)
      twinkles(5, 0.08f, 0.85f, 0.75f, 40f, 5f, HOLY, 2220)
    } else if (st == S_JUDGMENT) {
      // The Cleric's judgment: a golden glyph burnt round everyone it caught, and a crown of beams driven down round its
      // edge one after another, the wings that carried it bursting into feathers
      val ga = life(T, 0.06f, 0.62f)
      Arcana.sigil(0.84f * popBack(seg(T, 0f, 0.12f)), T * 0.6f + hash(seed, 2250) * 0.4f, 5.2f * k, 12, HOLY, ga)
      sun(0.26f * popBack(seg(T, 0.02f, 0.14f)), 8, -T * 0.8f, 0.9f * ga)
      shock(0f, 0.4f, 6f, HOLY)
      var i = 0
      while (i < 5) {
        val th = (i + 0.25f) * TWO_PI / 5 + hash(seed, 2251) * 0.6f
        val t0 = 0.03f + 0.07f * i
        val bx = gx(cosf(th), 0.6f); val by = gy(sinf(th), 0.6f)
        strike(bx, by, W * 0.16f, t0 + 0.02f, 0.24f, 2260 + i)
        // a beam stands where it strikes: behind the middle it is the ground layer's, and whoever stands in front of it
        // is drawn over it
        if (mine(by)) {
          val bp = seg(T, t0, t0 + 0.22f)
          if (bp > 0f && bp < 1f) {
            val foot = by - (1f - easeOut(Math.min(1f, bp * 8f))) * 180f * k
            beam(bx, foot, W * 0.05f * (1f - smooth(seg(bp, 0.25f, 1f))), 210f * k - (by - foot), HOLY, 1f, 1.5f * k)
          }
        }
        i += 1
      }
      if (layer != AIR) return
      flashStar(0.08f, 0.28f, 8, HOLY, lift = 0.15f)
      Matter.leaves(7, 0f, 0.98f, 0.9f, 60f, 3.8f, FEATHER, 2270)
      twinkles(6, 0.06f, 0.9f, 0.85f, 46f, 5f, HOLY, 2280)
    } else {
      // S_SHIELD_BASH: the Crusader's shield flashing up over a gold quake racing out over the ground
      Matter.cracks(5, 0.72f, 0f, 0.12f, 5.2f, ROCK, 1f, 1f, 0.9f, 0.55f, 0.95f, out = 0.6f, sd = 2300, lip = false)
      shock(0f, 0.44f, 11f, HOLY)
      shock(0.07f, 0.52f, 5f, PALE)
      Matter.dust(4, 0.02f, 0.85f, 0.3f, 0.96f, 13f, DUST, 0.85f, 2310)
      if (layer != AIR) return
      val sp = seg(T, 0f, 0.55f)
      if (sp < 1f) {
        val pop = popBack(Math.min(1f, sp * 5f))
        val sy = cy - (60f + 10f * easeOut(sp)) * k
        val fa = 1f - smooth(seg(sp, 0.6f, 1f))
        // a flare of gold behind it as it flashes up
        val fl = seg(sp, 0f, 0.45f)
        if (fl < 1f) Matter.burstG(cx, sy, 24f * k * popBack(Math.min(1f, fl * 4f)), 1f, 8, 0.5f, sp, seed + 2320, 2f * k,
          HOLY, 1f - smooth(seg(fl, 0.4f, 1f)))
        shield(cx, sy, 15f * k * pop, fa)
      }
      chunks(K_CHIP, 5, 0f, 0.8f, 0.85f, 32f, 3.2f, ROCK, 2330, shadow = false)
      twinkles(2, 0.05f, 0.6f, 0.4f, 60f, 5f, HOLY, 2340)
    }
  }
}
