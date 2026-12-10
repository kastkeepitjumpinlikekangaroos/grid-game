package com.gridgame.client.render.blasts

import GLBlastRenderers._
import BlastKit._
import Pieces.{gx, gy, glints, streaks}
import Toon.{pal, flashStar, burstP, shock, ring, hexBand, soot, smoke, sparks, chunks, popBack,
  K_CHIP, K_SHARD, K_BLOCK, K_PLATE, INK, SHADE, BODY, LIGHT, HOT}

/** Earth, each the end of its thrower's: the Earthshaker's quake (cracks, rock spikes thrust up, rubble, dust rolling
  * out), the Beetle's (dirt and bronze chitin), the Golem's (stone blocks, his cyan rune), the Gorilla's pound (a
  * crater, clods and turf), the Mech Pilot's rocket fist (a hex shock, sparks, bolts, steam), Anubis's judgment
  * (sand spouts round a gold circle, an ankh), the Berserker's axes whirling, the Astronomer's meteor. */
private[blasts] object Earth {
  // ── Palettes: ink, shade, body, light, hot ──
  // The Earthshaker's earth (agent 16's 0.62/0.48/0.28) and its rock and dust
  private val EARTH = pal(0x1E150C, 0x6E5230, 0x9E7A47, 0xD2BB94, 0xF2E6CC)
  private val EARTH_POP = pal(0x1E150C, 0x8A6A40, 0xB8925A, 0xE8D2A6, 0xFFFFFF)
  private val ROCK = pal(0x1F1712, 0x6B5A48, 0x96826A, 0xCDBDA2, 0xF0E6D4)
  private val DUST = pal(0x3A2E20, 0x8A7050, 0xB09470, 0xDCCAA8, 0xF4ECDC)
  // The Beetle's bronze-green chitin and his dirt
  private val CHITIN = pal(0x0E1C10, 0x2E5A30, 0x4E8A4C, 0xA6D88A, 0xEAFFD8)
  private val DIRT = pal(0x1A1008, 0x5A3E22, 0x7E5A34, 0xB48A58, 0xE6CCA0)
  // The Golem's stone (0.6/0.62/0.68) and his rune's cyan (0x4FE6FF)
  private val STONE = pal(0x12141A, 0x666A76, 0x9599A6, 0xCDD2DE, 0xF2F5FA)
  private val RUNE = pal(0x062A36, 0x1E9AB8, 0x4FE6FF, 0xB8F8FF, 0xFFFFFF)
  private val STONE_DUST = pal(0x30333C, 0x8A8E98, 0xAEB2BC, 0xD6DAE2, 0xF2F4F8)
  // The Gorilla's earth (0xC29C5C) and the turf his fist tears up: its lit edge grass
  private val CRATER = pal(0x140C06, 0x3E2A16, 0x5A3E22, 0x8E6A40, 0xC29C5C)
  private val TURF = pal(0x160E06, 0x4A321C, 0x6E4E2C, 0x6CC04A, 0xB8F08C)
  // The Mech Pilot's steel and his rocket's orange (0xFF9C3F)
  private val STEEL = pal(0x10141C, 0x5A6272, 0x8A94A8, 0xC8D0DE, 0xFFFFFF)
  private val ROCKET = pal(0x3A1404, 0xC8541A, 0xFF9C3F, 0xFFD08A, 0xFFFFFF)
  private val STEAM = pal(0x3A4048, 0xB8C0C8, 0xDCE2E8, 0xF8FAFC, 0xFFFFFF)
  // Anubis's sand (0.97/0.77/0.26) and gold (0xFFD24A)
  private val SAND = pal(0x3A260A, 0xB8862E, 0xE8B850, 0xFFE29A, 0xFFF8E0)
  private val GOLD = pal(0x3A2604, 0xC88A14, 0xFFD24A, 0xFFF0A0, 0xFFFFFF)
  // The Berserker's rage (1/0.56/0.2) and his axes' cuts, white-hot at their edge
  private val RAGE = pal(0x2A0E04, 0xB8461A, 0xFF7A22, 0xFFC27A, 0xFFF6E0)
  // The Astronomer's falling star: its purple stone and its gold fire (agent 05's), and his stars
  private val METEOR_ROCK = pal(0x2E1F3D, 0x56456B, 0x94809F, 0xDBCCDB, 0xFFF4FF)
  private val METEOR_BOWL = pal(0x0E0914, 0x231A2C, 0x3E3048, 0x5A4866, 0x8A7896)
  private val POUND_BOWL = pal(0x0E0804, 0x2A1A0C, 0x4A3218, 0x6A4A26, 0x8E6A40)
  private val METEOR_FIRE = pal(0x5C2408, 0xFF751F, 0xFFC233, 0xFFF2A8, 0xFFFFFF)
  private val STAR = pal(0x3A2604, 0xE0A020, 0xFFD24A, 0xFFF2A0, 0xFFFFFF)
  private val SMOKE = pal(0x1C1820, 0x4E4854, 0x6E6874, 0x96909C, 0xC8C2CC)

  /** A crater where something came down: a dark bowl, its rim raised and lit on its far side. */
  private def crater(size: Float, p: Array[Float], bowlP: Array[Float], a0: Float): Unit = {
    if (layer != GROUND) return
    val a = a0 * Math.min(1f, T * 12f) * tail(T, 0.6f)
    if (a <= 0.01f) return
    val grow = popBack(seg(T, 0f, 0.08f))
    Matter.bowl(size * 0.9f, grow, 7, bowlP, a)
    ring(size * grow, 5.6f * k, 1.5f * k, p, a, front = HOT, back = LIGHT)
  }

  /** A circle of runes on the ground, `rho` of the footprint out: a band of `p` inked, a thin ring inside it, and `n`
    * marks across it turning with `rot`, glowing. */
  private def runes(rho: Float, n: Int, rot: Float, w: Float, p: Array[Float], a: Float, inner: Boolean = true): Unit = {
    if (layer != GROUND || a <= 0.01f) return
    ring(rho, w * k, 1.4f * k, p, a, front = HOT, back = BODY)
    if (inner) ring(rho * 0.8f, w * 0.4f * k, 1.1f * k, p, 0.8f * a, front = LIGHT, back = BODY)
    var i = 0
    while (i < n) {
      val th = rot + i * TWO_PI / n
      val c = cosf(th); val s = sinf(th)
      // an angular mark across the band between the rings, a hook one way or the other
      val tx = -s * 3.4f * k; val ty = c * 1.7f * k
      Matter.colL(0) = gx(c, rho * 0.84f); Matter.colY(0) = gy(s, rho * 0.84f)
      Matter.colL(1) = gx(c, rho * 0.96f); Matter.colY(1) = gy(s, rho * 0.96f)
      Matter.colL(2) = Matter.colL(1) + (if ((i & 1) == 0) tx else -tx); Matter.colY(2) = Matter.colY(1) + (if ((i & 1) == 0) ty else -ty)
      sb.strokePolyline(Matter.colL, Matter.colY, 3, 1.6f * k + 2f, p(INK), p(INK + 1), p(INK + 2), 0.8f * a)
      sb.strokePolyline(Matter.colL, Matter.colY, 3, 1.6f * k, p(LIGHT), p(LIGHT + 1), p(LIGHT + 2), a)
      i += 1
    }
  }

  /** An ankh of gold at (x, y), `s` its scale: its loop, its shaft and its bar, inked, lit, a glint on its loop. */
  private def ankh(x: Float, y: Float, s: Float, a: Float): Unit = {
    if (a <= 0.02f) return
    var pass = 0
    while (pass < 3) {
      val grow = if (pass == 0) 2.4f else 0f
      val wk = if (pass == 2) 0.32f else 1f
      val p = if (pass == 0) INK else if (pass == 1) BODY else LIGHT
      val al = if (pass == 0) 0.95f * a else a
      val ox = if (pass == 2) -0.9f * s else 0f
      sb.strokeOval(x + ox, y - 7.5f * s, 3.8f * s, 4.8f * s, 2.9f * s * wk + grow, GOLD(p), GOLD(p + 1), GOLD(p + 2), al, 16)
      sb.strokeLine(x + ox, y - 2.6f * s, x + ox, y + 9f * s, 3.1f * s * wk + grow, GOLD(p), GOLD(p + 1), GOLD(p + 2), al)
      sb.strokeLine(x - 5.8f * s, y - 1.6f * s + (if (pass == 2) -0.7f * s else 0f), x + 5.8f * s,
        y - 1.6f * s + (if (pass == 2) -0.7f * s else 0f), 2.7f * s * wk + grow, GOLD(p), GOLD(p + 1), GOLD(p + 2), al)
      pass += 1
    }
    sb.fillOval(x - 2.6f * s, y - 10.4f * s, 0.9f * s, 0.7f * s, 1f, 1f, 1f, a, 6)
  }

  /** Spouts of sand shooting up round a ring and falling back, far to near: a column of sand, lit along its left, a
    * puff of it billowing off its top. */
  private def sandSpouts(n: Int, rho: Float, h0: Float, t0: Float): Unit = {
    val s0 = seed * 59
    var i = 0
    while (i < n) {
      val th = (i + 0.4f * hash(s0, i)) * TWO_PI / n
      _ux(i) = th; _ordY(i) = gy(sinf(th), rho)
      i += 1
    }
    sortFarToNear(n)
    var j = 0
    while (j < n) {
      val i2 = _ord(j)
      val y = _ordY(i2)
      if (mine(y)) {
        val th = _ux(i2)
        val start = t0 + 0.08f * h01(s0, 30 + i2)
        val p = seg(T, start, start + 0.55f)
        if (p > 0f && p < 1f) {
          val hh = h0 * k * (0.75f + 0.4f * h01(s0, 40 + i2)) *
            (if (p < 0.3f) popBack(p / 0.3f) else 1f - smooth((p - 0.3f) / 0.7f))
          val x = gx(cosf(th), rho)
          val a = tail(p, 0.7f)
          val bw = 2.2f * k; val tw = 6.4f * k
          if (hh > 3f) {
            val m = 4
            var pass = 0
            while (pass < 2) {
              val e = if (pass == 0) 1.6f else 0f
              var q = 0
              while (q < m) {
                val v = q.toFloat / (m - 1)
                val half = bw + (tw - bw) * v + e
                val ox = cosf(th) * hh * 0.15f * v
                Matter.colL(q) = x + ox - half; Matter.colR(q) = x + ox + half
                Matter.colY(q) = y - hh * v + (if (q == 0) e * 0.5f else 0f)
                q += 1
              }
              Matter.column(m, pass == 0, SAND, a)
              pass += 1
            }
            // the puff billowing off its top
            val tx = x + cosf(th) * hh * 0.15f; val ty = y - hh - tw * 0.2f
            Matter.puff(tx, ty, tw * 1.3f, tw * 0.95f, th + MS * 0.003f, s0 + i2, 1.5f * k, SAND, 0.85f * a, ink = true)
            Matter.puff(tx, ty, tw * 1.3f, tw * 0.95f, th + MS * 0.003f, s0 + i2, 0f, SAND, a, ink = false)
          }
        }
      }
      j += 1
    }
  }

  private[blasts] def earth(st: Int): Unit = {
    (st: @scala.annotation.switch) match {
      case S_AXE_WHIRL =>
        // The Berserker's axes whirled round him: their cuts sweeping the ground in a ring, white-hot at their edge in
        // his rage's orange, the dirt and chips they throw up, the streaks of the haste he spins on at
        shock(0f, 0.4f, 6f, RAGE)
        flashStar(0.05f, 0.22f, 9, RAGE, lift = 0.08f)
        if (layer == GROUND) {
          val p = seg(T, 0f, 0.6f)
          if (p > 0f && p < 1f) {
            val a = (1f - smooth(seg(p, 0.45f, 1f))) * Math.min(1f, p * 10f)
            val spin = hash(seed, 1500) * PI + easeOut(p) * PI * 2.4f
            var i = 0
            while (i < 3) {
              Matter.swoosh(0.46f + 0.17f * i, (16f - 2.4f * i) * k, spin + i * TWO_PI / 3, 2.1f, 14, RAGE, a)
              i += 1
            }
          }
        }
        streaks(10, 0.02f, 0.34f, 0.25f, 1.05f, 0.3f, 2.6f, 1f, 0.72f, 0.42f, 0.8f, 3)
        Matter.dust(8, 0.04f, 0.9f, 0.4f, 0.95f, 16f, DUST, 0.75f, 1, flat = 0.5f, inkA = 0.35f)
        chunks(K_CHIP, 9, 0.01f, 0.7f, 0.95f, 30f, 2.8f, DIRT, 2)
      case S_METEOR =>
        // The Astronomer's falling star come down: a KA-BOOM of its gold fire, a crater with a raised rim, cracks
        // glowing out of it, its purple stone thrown up in chunks, his stars flung out twinkling, smoke rising
        burstP(cx, cy - H * 0.05f, W * 0.3f * (0.8f + 0.3f * easeOut(seg(T, 0f, 0.05f))), 0.62f, 10, 0.5f,
          hash(seed, 41) * 0.6f, seed + 41, 2.8f * k, METEOR_FIRE,
          if (layer == AIR && T < 0.07f) 1f - smooth(seg(T, 0.035f, 0.07f)) else 0f)
        crater(0.42f, METEOR_ROCK, METEOR_BOWL, 0.95f)
        Matter.cracks(7, 0.88f, 0.02f, 0.12f, 3.8f, METEOR_ROCK, 0.9f, 1f, 0.66f, 0.22f, 0.95f, sd = 1)
        shock(0f, 0.45f, 8f, METEOR_FIRE)
        chunks(K_CHIP, 6, 0f, 0.8f, 0.95f, 50f, 4f, METEOR_ROCK, 1)
        sparks(6, 0f, 0.4f, 1f, 30f, 12f, 2.4f, METEOR_FIRE, 2)
        flungStars(4, 0.02f, 0.85f, 0.95f, 46f, 4.4f)
        smoke(2, 0.12f, 0.9f, 0.2f, 60f, 6f, 11f, SMOKE, 0.6f, 3, lift = 18f)
      case S_SEISMIC =>
        // The Earthshaker's quake: a pop of dust, cracks running out, rock spikes thrust up in two rings and sinking
        // back, rubble thrown that falls and bounces, dust rolling out over the ground
        flashStar(0.05f, 0.2f, 10, EARTH_POP, lift = 0.05f)
        soot(0.5f, 8, 0.2f, 0.15f, 0.08f, 0.35f)
        Matter.cracks(10, 0.95f, 0.02f, 0.15f, 4.4f, EARTH, 0.9f)
        shock(0f, 0.5f, 8f, EARTH)
        Matter.dust(8, 0.05f, 1f, 0.2f, 1f, 30f, DUST, 0.8f, 1, flat = 0.48f, inkA = 0.35f)
        Matter.crystalRing(6, 0.45f, 0.06f, 22f, 0.02f, 0.66f, ROCK, 1, tilt = 0.2f, wK = 0.38f, spread = 0.04f)
        Matter.crystalRing(10, 0.8f, 0.06f, 28f, 0.07f, 0.7f, ROCK, 2, tilt = 0.25f, wK = 0.38f, spread = 0.04f)
        chunks(K_CHIP, 10, 0.02f, 0.8f, 1f, 44f, 3.6f, ROCK, 3)
      case S_TREMOR =>
        // The Beetle's tremor: cracks, a ring of dirt and one of his bronze chitin, clods thrown, flecks of his shell
        burstP(cx, cy - H * 0.1f, W * 0.3f * (0.8f + 0.3f * easeOut(seg(T, 0f, 0.06f))), 0.72f, 10, 0.5f,
          hash(seed, 41) * 0.6f, seed + 41, 2.6f * k, CHITIN, if (layer == AIR && T < 0.08f) 1f - smooth(seg(T, 0.04f, 0.08f)) else 0f)
        Matter.cracks(8, 0.85f, 0.02f, 0.14f, 4f, DIRT, 0.9f)
        shock(0f, 0.45f, 8f, DIRT)
        shock(0.08f, 0.6f, 4f, CHITIN, hit = 0.5f)
        Matter.dust(10, 0.04f, 0.95f, 0.2f, 0.95f, 24f, DUST, 0.8f, 1, flat = 0.48f, inkA = 0.35f)
        chunks(K_BLOCK, 10, 0.01f, 0.8f, 0.95f, 44f, 3.6f, DIRT, 2)
        chunks(K_SHARD, 6, 0f, 0.65f, 0.8f, 34f, 4f, CHITIN, 3)
      case S_GOLEM =>
        // The Golem's quake: his rune's circle glowing cyan on the ground, cracks with it glowing in them, stone blocks
        // thrown that fall and bounce, a pop of cyan, dust, rune sparks
        flashStar(0.05f, 0.22f, 10, RUNE, lift = 0.05f)
        runes(0.62f, 8, T * 0.4f + hash(seed, 2) * PI, 3.4f, RUNE, 0.95f * life(T, 0.05f, 0.55f))
        Matter.cracks(7, 0.9f, 0.02f, 0.14f, 4.6f, STONE, 0.9f, 0.31f, 0.9f, 1f, 0.95f)
        shock(0f, 0.45f, 9f, STONE)
        Matter.dust(8, 0.05f, 0.95f, 0.2f, 0.95f, 26f, STONE_DUST, 0.8f, 1, flat = 0.48f, inkA = 0.35f)
        chunks(K_BLOCK, 8, 0.01f, 0.8f, 0.95f, 50f, 5f, STONE, 2)
        sparks(8, 0.02f, 0.55f, 0.8f, 26f, 10f, 2f, RUNE, 3)
      case S_POUND =>
        // The Gorilla's fist comes down: a pop of dust, a crater with a raised rim, cracks out of it, clods and turf
        // torn up and thrown, dust rolling out
        flashStar(0.06f, 0.28f, 9, EARTH_POP, lift = 0.08f)
        crater(0.46f, CRATER, POUND_BOWL, 0.95f)
        Matter.cracks(6, 0.78f, 0.02f, 0.12f, 3.8f, CRATER, 0.9f, sd = 1)
        shock(0f, 0.45f, 8f, EARTH)
        Matter.dust(8, 0.04f, 0.95f, 0.3f, 0.95f, 20f, DUST, 0.8f, 1, flat = 0.5f, inkA = 0.35f)
        chunks(K_BLOCK, 6, 0.01f, 0.8f, 0.9f, 46f, 4f, TURF, 2)
        chunks(K_CHIP, 4, 0.01f, 0.75f, 0.85f, 38f, 3.2f, CRATER, 3)
      case S_MECH =>
        // The Mech Pilot's rocket fist slams down: a pop of its orange, a hexagonal shock off the fist, cracks, sparks,
        // bolts flung, steam venting
        flashStar(0.06f, 0.26f, 9, ROCKET, lift = 0.08f)
        soot(0.36f, 7, 0.1f, 0.1f, 0.12f, 0.4f)
        Matter.cracks(6, 0.72f, 0.02f, 0.12f, 3.4f, STEEL, 0.85f)
        if (layer == GROUND) {
          val p = seg(T, 0f, 0.4f)
          if (p > 0f && p < 1f) {
            val e = easeOut3(p)
            hexBand(0.15f + 0.8f * e, 0.2f, 6f * k * (1f - 0.5f * p), 1.5f * k, STEEL, 1f - smooth(seg(p, 0.5f, 1f)))
            hexBand(0.1f + 0.5f * e, 0.2f + PI / 6, 3f * k, 1.2f * k, ROCKET, 0.9f * (1f - smooth(seg(p, 0.3f, 1f))))
          }
        }
        shock(0f, 0.42f, 6f, STEEL)
        sparks(14, 0f, 0.35f, 0.9f, 20f, 12f, 2.2f, ROCKET, 1)
        chunks(K_PLATE, 6, 0.01f, 0.8f, 0.85f, 34f, 2.8f, STEEL, 2)
        smoke(5, 0.1f, 0.95f, 0.3f, 34f, 7f, 15f, STEAM, 0.65f, 3, lift = 4f, inkA = 0.5f)
      case _ => // S_SCALES: Anubis's judgment
        // A circle of gold runes on the sand, cracks of gold, spouts of sand shooting up round it, an ankh rising in a
        // burst of gold light over the middle, sand rolling out
        val ga = life(T, 0.08f, 0.66f)
        runes(0.86f, 10, T * 0.3f, 3.6f, GOLD, 0.95f * ga, inner = false)
        Matter.cracks(6, 0.8f, 0.04f, 0.2f, 3.6f, SAND, 0.85f, 1f, 0.82f, 0.29f, 0.95f, sd = 1)
        shock(0f, 0.5f, 7f, SAND)
        Matter.dust(6, 0.05f, 1f, 0.3f, 0.95f, 26f, SAND, 0.75f, 2, flat = 0.48f, inkA = 0.35f)
        sandSpouts(7, 0.8f, 38f, 0.05f)
        if (layer == AIR) {
          val ap = seg(T, 0.03f, 0.88f)
          if (ap > 0f && ap < 1f) {
            val ay = cy - (18f + 34f * easeOut(ap)) * k
            val aa = life(ap, 0.12f, 0.6f)
            Matter.burstG(cx, ay - 6f * k, 17f * k * popBack(Math.min(1f, ap * 4f)), 1f, 10, 0.45f, MS * 0.0006f, seed + 3,
              2f * k, GOLD, 0.55f * aa)
            ankh(cx, ay, 2.3f * k, aa)
          }
        }
        glints(5, 0.05f, 0.85f, 0.8f, 40f, 10f, 1f, 0.9f, 0.5f, 1f)
    }
  }

  /** The Astronomer's stars flung out of his meteor's fall, turning, twinkling as they arc down. */
  private def flungStars(n: Int, t0: Float, t1: Float, reach: Float, lift: Float, size: Float): Unit = {
    if (layer != AIR) return
    val u = seg(T, t0, t1)
    if (u <= 0f || u >= 1f) return
    val s0 = seed * 23 + 777
    var i = 0
    while (i < n) {
      val hA = hash(s0, i * 3); val hB = h01(s0, i * 3 + 1); val hC = h01(s0, i * 3 + 2)
      val th = (i + 0.5f * hA) * TWO_PI / n
      val v = Math.min(1f, u / (0.75f + 0.2f * hC))
      val rho = 0.08f + (reach * (0.5f + 0.5f * hB) - 0.08f) * easeOut(v)
      val z = lift * k * (0.6f + 0.4f * hB) * 4f * v * (1f - v) + 6f * k
      val tw = 0.8f + 0.2f * sinf(MS * 0.03f + i * 2f)
      val a = 1f - smooth(seg(u, 0.7f, 1f))
      Matter.star(gx(cosf(th), rho), gy(sinf(th), rho) - z, size * k * (0.7f + 0.5f * hC) * tw, hA * 2f + v * 6f, STAR, a)
      i += 1
    }
  }
}
