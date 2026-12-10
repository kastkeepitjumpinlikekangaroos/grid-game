package com.gridgame.client.render.blasts

import GLBlastRenderers._
import BlastKit._
import Pieces._
import Toon._

/**
 * Lava and flame, each its thrower's: the Magma Knight's molten rock splashing and crusting over, Cerberus's
 * crimson pool and the three flames of his three heads, the Chef's flambé flaring up blue-footed in a pinch of
 * spice, the Phoenix's tail of flame feathers fanned over the ground, and the Pyromancer going up in a ring of fire
 * racing out.
 */
private[blasts] object Fire {
  private val FLASH_FIRE = pal(0x5A1C04, 0, 0, 0xFFB52A, 0)
  private val FLASH_HELL = pal(0x3A0204, 0, 0, 0xFF4A2A, 0)
  private val FLASH_BLUE = pal(0x0C1E5A, 0, 0, 0x7AB8FF, 0)

  private val RING_FIRE = pal(0x3C1404, 0xB2400F, 0xF2801E, 0xFFC84E, 0xFFF8DC)
  private val RING_HELL = pal(0x2A0204, 0x7A0A10, 0xD01E26, 0xFF6A3A, 0xFFD0A0)
  private val RING_BLUE = pal(0x0A1650, 0x2850C8, 0x4C86FF, 0xA6CCFF, 0xF2F8FF)


  private val LAVA_GLOB = pal(0x3A0C02, 0xB83806, 0xFF7A16, 0xFFB848, 0xFFF0A8)
  private val HELL_GLOB = pal(0x2A0204, 0x7A0A10, 0xD01E26, 0xFF6A3A, 0xFFC0A0)
  private val CRUST = pal(0x0E0807, 0x2A1E1B, 0x3E2E2A, 0xFF7A1A, 0xFFB050)
  private val SMOKE_HELL = pal(0x120406, 0x30141C, 0x46202A, 0x6A3440, 0x904A58)

  // Flames: ink, -, body, heart
  private val FLAME = pal(0x420A02, 0, 0xFF5A10, 0xFFE05A, 0xFFF8D0)
  private val FLAME_HELL = pal(0x140204, 0, 0xC8141E, 0xFF7A2A, 0xFFD0A0)
  private val FLAME_FLAMBE = pal(0x0C1650, 0, 0xFF9A1E, 0x8ED2FF, 0xFFFFFF)

  // A pinch of spice: paprika, parsley, saffron
  private val PAPRIKA = pal(0x2A0604, 0x8A1A0E, 0xD8361E, 0xFF8A6A, 0xFFFFFF)
  private val PARSLEY = pal(0x0C2406, 0x2A6A18, 0x46A82A, 0x9EE07A, 0xFFFFFF)
  private val SAFFRON = pal(0x3A2404, 0xB07A10, 0xF2B21E, 0xFFE07A, 0xFFFFFF)

  private[blasts] def lava(st: Int): Unit = {
    val hell = st == S_HELLFIRE
    if (hell) lavaPool(0.42f, 0.95f, 0.14f, 0.1f, 0.18f, 0.03f, 0.06f, 1)
    else lavaPool(0.42f, 1f, 0.5f, 0.08f, 0.28f, 0.09f, 0.05f, 1)
    if (hell) {
      soot(0.6f, 8, 0.1f, 0.02f, 0.03f, 0.45f)
      shock(0f, 0.5f, 6f, RING_HELL)
      // Cerberus: three flames out of the back of the pool, one for each head, the middle one the tallest
      var i = 0
      while (i < 3) {
        val ox = (i - 1) * 0.2f
        val oy = if (i == 1) -0.22f else -0.08f
        val x = cx + ox * W; val y = cy + oy * H
        if (mine(y)) {
          val start = 0.02f + 0.04f * i
          val up = popBack(seg(T, start, start + 0.12f))
          val down = 1f - smooth(seg(T, 0.55f + 0.05f * i, 1f))
          val lick = 0.86f + 0.14f * sinf(MS * 0.019f + i * 2f)
          val h = (if (i == 1) 36f else 27f) * k * up * down * lick
          Toon.flame(x, y, 7f * k, h, sinf(MS * 0.012f + i * 2.1f) * 3f * k + ox * 10f * k, (if (i == 0) -1f else 1f) * (0.09f + 0.08f * sinf(MS * 0.025f + i)),
            FLAME_HELL, Math.min(1f, down * 1.4f))
        }
        i += 1
      }
    } else {
      soot(0.55f, 8, 0.12f, 0.05f, 0.03f, 0.45f)
      shock(0f, 0.5f, 6f, RING_FIRE)
      // a crown of molten rock splashing up where it landed
      crown(5, 0.16f, 11f, 2.4f, 0f, 0.38f, 1f, 0.52f, 0.1f, 1f, 3)
    }
    if (layer != AIR) return
    if (hell) {
      flashStar(0.045f, 0.3f, 9, FLASH_HELL)
      chunks(K_GLOB, 5, 0f, 0.6f, 0.9f, 26f, 2.7f, HELL_GLOB, 1)
      smoke(2, 0.3f, 1f, 0.06f, 34f, 7f, 12f, SMOKE_HELL, 0.65f, 3, lift = 40f)
    } else {
      // The Magma Knight's molten rock: a splash of it, globs flung out, the crust it cools to, a wisp of smoke
      flashStar(0.04f, 0.26f, 9, FLASH_FIRE)
      chunks(K_GLOB, 5, 0f, 0.6f, 0.95f, 18f, 2.6f, LAVA_GLOB, 1)
      chunks(K_BLOCK, 2, 0f, 0.7f, 0.85f, 22f, 2.7f, CRUST, 2)
    }
  }

  // Scratch for a flame feather's outline
  private val _fx = new Array[Float](10)
  private val _fy = new Array[Float](10)

  /** A feather of flame lying on the ground from `rho0` to `rho1` along `th`, `hw` half-wide at its widest: a lens,
    * so convex. Red-orange round a gold vane, a white quill down it, inked bold. */
  private def flameFeather(th: Float, rho0: Float, rho1: Float, hw: Float, a: Float): Unit = {
    val c = cosf(th); val s = sinf(th)
    val bx = gx(c, rho0); val by = gy(s, rho0)
    val tx = gx(c, rho1); val ty = gy(s, rho1)
    val dx = tx - bx; val dy = ty - by
    val len = Math.sqrt(dx * dx + dy * dy).toFloat
    if (len < 2f || a <= 0.02f) return
    val nx = -dy / len; val ny = dx / len
    var pass = 0
    while (pass < 3) {
      val wk = (pass: @scala.annotation.switch) match { case 0 => 1f; case 1 => 0.86f; case _ => 0.44f }
      val grow = if (pass == 0) 2.2f * k else 0f
      _fx(0) = bx - dx * 0.03f - dx / len * grow; _fy(0) = by - dy * 0.03f - dy / len * grow
      var i = 1
      while (i <= 3) {
        val u = i * 0.25f
        val wu = hw * wk * sinf(u * PI * 0.92f + 0.12f) + grow
        _fx(i) = bx + dx * u + nx * wu; _fy(i) = by + dy * u + ny * wu
        _fx(8 - i) = bx + dx * u - nx * wu; _fy(8 - i) = by + dy * u - ny * wu
        i += 1
      }
      _fx(4) = tx + dx * (grow / len); _fy(4) = ty + dy * (grow / len)
      (pass: @scala.annotation.switch) match {
        case 0 => sb.fillPolygon(_fx, _fy, 8, 0.34f, 0.06f, 0.02f, 0.92f * a)
        case 1 => sb.fillPolygon(_fx, _fy, 8, 0.98f, 0.32f, 0.08f, a)
        case _ => sb.fillPolygon(_fx, _fy, 8, 1f, 0.8f, 0.24f, a)
      }
      pass += 1
    }
    sb.strokeLine(bx, by, bx + dx * 0.85f, by + dy * 0.85f, 1.5f * k, 1f, 0.97f, 0.8f, a)
  }

  /**
   * The Pyromancer's Combust: a wall of fire racing out from him over the ground to the edge of what it catches,
   * each flame leaping up as the front reaches it and dying back behind it.
   */
  private def fireWave(n0: Int, t0: Float, t1: Float, h0: Float, w0: Float): Unit = {
    val n = Math.min(32, Math.max(6, (n0 * (0.6f + 0.4f * det) + 0.5f).toInt))
    val u = seg(T, t0, t1)
    if (u <= 0f || u >= 1f) return
    val front = 0.12f + 0.88f * easeOut3(u)
    val s0 = seed * 29 + 17
    var i = 0
    while (i < n) {
      val th = (i + 0.4f * hash(s0, i)) * TWO_PI / n
      val rr = front * (0.9f + 0.1f * h01(s0, 20 + i))
      _ordY(i) = gy(sinf(th), rr)
      _ux(i) = gx(cosf(th), rr)
      _us(i) = th
      i += 1
    }
    sortFarToNear(n)
    val rise = popBack(Math.min(1f, u * 4f))
    val die = 1f - smooth(seg(u, 0.55f, 1f))
    var j = 0
    while (j < n) {
      val i2 = _ord(j)
      val y = _ordY(i2)
      // all of it on the ground, under whoever it reaches: racing out over them, it hid them as it passed
      if (layer == GROUND) {
        val lick = 0.84f + 0.16f * sinf(MS * 0.02f + i2 * 1.9f)
        val h = h0 * k * (0.75f + 0.45f * h01(s0, 40 + i2)) * rise * die * lick
        // leaning out, the way the wall goes
        val lean = cosf(_us(i2)) * 0.5f * w0 * k + sinf(MS * 0.013f + i2) * 1.6f * k
        Toon.flame(_ux(i2), y, w0 * k, h, lean, (if (cosf(_us(i2)) >= 0f) 1f else -1f) * (0.09f + 0.08f * sinf(MS * 0.024f + i2)),
          FLAME, Math.min(1f, die * 1.3f))
      }
      j += 1
    }
  }

  private[blasts] def flame(st: Int): Unit = {
    if (st == S_COMBUST) {
      // The Pyromancer going up in flame: a ring of fire racing out over everyone near, the ground scorched behind
      // it, and the streaks of the haste he leaves it at
      soot(0.7f, 10, 0.16f, 0.05f, 0.02f, 0.45f)
      shock(0f, 0.46f, 8f, RING_FIRE)
      fireWave(12, 0.01f, 0.62f, 32f, 8f)
      streaks(10, 0.02f, 0.32f, 0.18f, 1f, 0.32f, 2.6f, 1f, 0.72f, 0.28f, 0.85f, 2)
      if (layer != AIR) return
      flashStar(0.04f, 0.3f, 10, FLASH_FIRE)
    } else if (st == S_FLAMBE) {
      // The Chef's flambé: blue-footed flames round the pan, the flare up out of the middle, a pinch of spice
      shock(0f, 0.42f, 5f, RING_BLUE)
      flameField(5, 0.5f, ringOf = true, 24f, 6.6f, 0.02f, 0f, 0.3f, FLAME_FLAMBE, 1)
      if (layer != AIR) return
      flashStar(0.04f, 0.3f, 9, FLASH_BLUE)
      // The flare up out of the middle: orange round a blue heart, as the Chef's own flame
      val wp = seg(T, 0f, 0.42f)
      if (wp > 0f && wp < 1f) {
        val h = 46f * k * popBack(seg(wp, 0f, 0.22f)) * (1f - smooth(seg(wp, 0.45f, 1f)))
        Toon.flame(cx - 3f * k, cy - H * 0.08f, 8f * k, h, sinf(MS * 0.015f) * 3f * k - 2f * k, -0.1f - 0.08f * sinf(MS * 0.03f), FLAME_FLAMBE,
          1f - seg(wp, 0.8f, 1f))
      }
      chunks(K_CHIP, 2, 0.02f, 0.7f, 0.85f, 34f, 2f, PAPRIKA, 1, shadow = false)
      chunks(K_SLIVER, 2, 0.02f, 0.7f, 0.9f, 38f, 1.8f, PARSLEY, 2, shadow = false)
      chunks(K_CHIP, 2, 0.02f, 0.7f, 0.8f, 30f, 1.8f, SAFFRON, 3, shadow = false)
    } else {
      // S_PHOENIX: the Phoenix's tail of flame fanned out over the ground, its crest of fire, embers rising
      shock(0f, 0.42f, 6f, RING_FIRE)
      if (layer == GROUND) {
        var i = 0
        while (i < 9) {
          val th = (i + 0.3f * hash(seed, 700 + i)) * TWO_PI / 9
          val unfurl = popBack(seg(T, 0.01f + 0.015f * i, 0.16f + 0.015f * i))
          val a = tail(T, 0.5f)
          val flutter = 1f + 0.12f * sinf(MS * 0.02f + i * 1.3f)
          flameFeather(th, 0.08f, 0.1f + 0.8f * Math.min(1f, unfurl), W * 0.1f * flutter * Math.min(1.1f, unfurl), a)
          i += 1
        }
      }
      flameField(3, 0.1f, ringOf = true, 24f, 5.6f, 0.02f, 0f, 0.4f, FLAME, 1)
      if (layer != AIR) return
      flashStar(0.04f, 0.26f, 10, FLASH_FIRE)
      motes(8, 0.05f, 1f, 0.8f, 70f, 2f, 1f, 0.72f, 0.22f, 1f, 1)
    }
  }
}
