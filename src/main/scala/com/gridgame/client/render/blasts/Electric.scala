package com.gridgame.client.render.blasts

import GLBlastRenderers._
import BlastKit._
import Pieces._
import Toon._

/**
 * Electricity: a crackling ball of it where it struck, fat cartoon bolts bursting out over the ground and struck
 * afresh as they fade, sparks spat out, and the burnt scar it leaves on the ground under a ring racing out to the
 * edge of what it caught. Each its thrower's, the end of their lightning: the Stormcaller's yellow (and his
 * thunder out of his scowling storm cloud), Tesla's blue round the purple plasma globe at his bolt's head (and his
 * arcs that fork), the Cyborg's overclock a pulse of hexagons and data, the Jellyfish's pink discharge out of a bell
 * of light.
 */
private[blasts] object Electric {
  // ink, shade, body, light, hot: each its projectile's lightning (agent 06's: ink c*0.1 + (0.08, 0.05, 0.2), core
  // mix(c, 1, 0.82)), the Stormcaller's yellow 1/0.86/0.16, Tesla's 0.38/0.82/1
  private val STORM = pal(0x2E2337, 0xC89410, 0xFFDB29, 0xFFEE94, 0xFFF9D9)
  private val TESLA = pal(0x1E224C, 0x2E7ACC, 0x61D1FF, 0xB0EAFF, 0xE3F7FF)
  private val FORK = pal(0x140C4C, 0x4A4ACC, 0x7AA8FF, 0xC6D8FF, 0xFFFFFF)
  private val GLOBE = pal(0x1C0640, 0x5A1EA8, 0x9A4CFF, 0xD2A8FF, 0xFFFFFF)
  // the Jellyfish's own pink, 0.97/0.6/0.88 inked 0.36/0.07/0.32, with yellow sparks (agent 11's)
  private val JELLY = pal(0x5C1252, 0xC0489A, 0xF799E0, 0xFFD0F2, 0xFFF4FC)
  private val CYBER = pal(0x04283A, 0x1A86A8, 0x4CD6FF, 0xB0F2FF, 0xFFFFFF)
  private val DATA = pal(0x04283A, 0x147A8A, 0x34C8C8, 0xA8FFF2, 0xFFFFFF)
  private val CLOUD = pal(0x14141E, 0x3A3C4C, 0x575A6E, 0x7E8298, 0xFFE24A)

  private val SPARK_STORM = pal(0x2A2008, 0, 0, 0xFFE860, 0xFFFFE0)
  private val SPARK_TESLA = pal(0x0A1A48, 0, 0, 0x8ADCFF, 0xF0FCFF)
  private val SPARK_JELLY = pal(0x5C1252, 0, 0, 0xFFF273, 0xFFFBD0)
  private val SPARK_CYBER = pal(0x04283A, 0, 0, 0x7AE8FF, 0xF0FFFF)

  /** `n` bolts out of the middle to `reach` of the footprint, struck afresh every `every` ms until `t1`: its shape
    * jumps, as lightning's does, but its strength only ever falls. `fork`: each splits in two half way. They crawl
    * over the ground, under whoever stands in them: drawn over them, fat as they are, they hid them. */
  private def arcBurst(n: Int, reach: Float, t1: Float, every: Float, w: Float, p: Array[Float], sd: Int,
                       fork: Boolean = false): Unit = {
    if (layer != GROUND || T >= t1) return
    val epoch = (MS / every).toInt
    val a = 1f - smooth(seg(T, t1 * 0.45f, t1))
    // out from the middle over the first moments, thinning as it goes
    val out = easeOut3(Math.min(1f, T / 0.06f))
    val ww = w * k * (1f - 0.35f * T / t1)
    val s0 = seed * 5 + sd * 17 + epoch * 131
    var i = 0
    while (i < n) {
      val th = (i + 0.6f * hash(s0, i)) * TWO_PI / n
      val c = cosf(th); val s = sinf(th)
      val x0 = cx; val y0 = cy
      if (fork) {
        val mx = gx(c, reach * 0.5f * out); val my = gy(s, reach * 0.5f * out)
        zap(x0, y0, mx, my, 2, 5f * k, s0 + i, ww, p, a, tipW = 0.65f)
        var f = 0
        while (f < 2) {
          val fa = th + (if (f == 0) -0.36f else 0.36f) + 0.12f * hash(s0, 40 + i * 2 + f)
          zap(mx, my, gx(cosf(fa), reach * out), gy(sinf(fa), reach * out), 2, 4f * k, s0 + 50 + i * 2 + f,
            ww * 0.68f, p, a)
          f += 1
        }
      } else {
        val rr = reach * out * (0.74f + 0.26f * h01(s0, 20 + i))
        zap(x0, y0, gx(c, rr), gy(s, rr), 3, 6.5f * k, s0 + i, ww, p, a)
      }
      i += 1
    }
  }

  /** The ball of light crackling where it struck, over [0, t1]: a jagged burst jumping round each strike. */
  private def sparkBall(t1: Float, size: Float, p: Array[Float], every: Float = 60f): Unit = {
    if (layer != AIR || T >= t1) return
    val epoch = (MS / every).toInt
    val u = T / t1
    val r = size * k * popBack(Math.min(1f, u * 5f)) * (1f - 0.45f * smooth(u))
    val a = 1f - smooth(seg(u, 0.6f, 1f))
    burst(cx, cy - H * 0.15f, r, 0.9f, 9, 0.48f, hash(seed, epoch) * PI, seed + epoch, 2.4f * k,
      p(INK), p(INK + 1), p(INK + 2), 1f, 1f, 1f, p(HOT), p(HOT + 1), p(HOT + 2), p(BODY), p(BODY + 1), p(BODY + 2), a)
  }

  /** Tesla's plasma globe at the heart of his blast: a purple ball, inked, lit, arcs flickering inside it. */
  private def plasmaGlobe(t1: Float, size: Float): Unit = {
    if (layer != AIR || T >= t1) return
    val u = T / t1
    val r = size * k * popBack(Math.min(1f, u * 5f)) * (1f - 0.35f * smooth(seg(u, 0.5f, 1f)))
    val a = 1f - smooth(seg(u, 0.65f, 1f))
    val x = cx; val y = cy - H * 0.2f - 6f * k
    sb.fillOval(x, y, r + 2.2f * k, r + 2.2f * k, GLOBE(INK), GLOBE(INK + 1), GLOBE(INK + 2), 0.95f * a, 18)
    sb.fillOval(x, y, r, r, GLOBE(BODY), GLOBE(BODY + 1), GLOBE(BODY + 2), a, 18)
    sb.fillOval(x - r * 0.3f, y - r * 0.34f, r * 0.34f, r * 0.24f, GLOBE(HOT), GLOBE(HOT + 1), GLOBE(HOT + 2), 0.9f * a, 10)
    val epoch = (MS / 55f).toInt
    var i = 0
    while (i < 2) {
      val th = hash(seed + epoch, 60 + i) * PI + i * 2.6f
      zap(x, y, x + cosf(th) * r * 0.85f, y + sinf(th) * r * 0.85f, 1, 2.6f * k, seed + epoch * 3 + i, 1.8f * k,
        TESLA, a, tipW = 0.5f)
      i += 1
    }
  }

  // The Jellyfish's bell: its outline, a dome over a scalloped rim
  private val BELL_X = Array(-1f, -0.92f, -0.7f, -0.38f, 0f, 0.38f, 0.7f, 0.92f, 1f, 0.66f, 0.33f, 0f, -0.33f, -0.66f)
  private val BELL_Y = Array(0.2f, -0.28f, -0.66f, -0.9f, -1f, -0.9f, -0.66f, -0.28f, 0.2f, 0.36f, 0.22f, 0.38f, 0.22f, 0.36f)

  /** The Jellyfish's bell of light, popping up over where it discharged, its little face, and its arcs hanging
    * down out of its rim like tentacles. */
  private def jellyBell(t1: Float): Unit = {
    if (layer != AIR || T >= t1) return
    val u = T / t1
    val r = 15f * k * popBack(Math.min(1f, u * 4.5f)) * (1f - 0.3f * smooth(seg(u, 0.5f, 1f)))
    val a = 1f - smooth(seg(u, 0.62f, 1f))
    val x = cx; val y = cy - H * 0.2f - 16f * k - 6f * k * sinf(MS * 0.012f)
    var pass = 0
    while (pass < 2) {
      val g = if (pass == 0) 2.4f * k else 0f
      var i = 0
      while (i < 14) {
        val bx = BELL_X(i); val by = BELL_Y(i)
        val d = Math.sqrt(bx * bx + by * by).toFloat
        _xs(i) = x + bx * r + (if (d > 0.01f) bx / d * g else 0f)
        _ys(i) = y + by * r * 0.82f + (if (d > 0.01f) by / d * g else 0f)
        i += 1
      }
      if (pass == 0) sb.fillFan(x, y, _xs, _ys, 14, JELLY(INK), JELLY(INK + 1), JELLY(INK + 2), 0.95f * a)
      else sb.fillFanShaded(x - r * 0.3f, y - r * 0.4f, _xs, _ys, 14, 0.5f, 1f, 0.96f, 1f, a,
        JELLY(LIGHT), JELLY(LIGHT + 1), JELLY(LIGHT + 2), a, JELLY(BODY), JELLY(BODY + 1), JELLY(BODY + 2), a)
      pass += 1
    }
    // its face: two dots and a little smile
    val ey = y - r * 0.2f
    sb.fillOval(x - r * 0.3f, ey, r * 0.1f, r * 0.13f, JELLY(INK), JELLY(INK + 1), JELLY(INK + 2), a, 8)
    sb.fillOval(x + r * 0.3f, ey, r * 0.1f, r * 0.13f, JELLY(INK), JELLY(INK + 1), JELLY(INK + 2), a, 8)
    sb.strokeArc(x, ey + r * 0.1f, r * 0.18f, r * 0.12f, 0.3f, PI - 0.6f, 1.6f * k, JELLY(INK), JELLY(INK + 1), JELLY(INK + 2), a, 5)
    // tentacles of lightning down out of its rim
    val epoch = (MS / 65f).toInt
    var i = 0
    while (i < 4) {
      val bx = x + (-0.7f + 0.47f * i) * r
      val by = y + r * 0.3f
      zap(bx, by, bx + hash(seed + epoch, 70 + i) * 8f * k, by + 20f * k, 2, 3f * k, seed + epoch * 5 + i,
        3f * k, JELLY, a, tipW = 0.3f)
      i += 1
    }
  }

  /** The Stormcaller's storm cloud over his thunder, scowling, gone once it has struck. */
  private def stormCloud(x: Float, y: Float, t1: Float): Unit = {
    if (layer != AIR || T >= t1) return
    val u = T / t1
    val r = 26f * k * popBack(Math.min(1f, u * 5f)) * (1f - 0.4f * smooth(seg(u, 0.55f, 1f)))
    val a = 1f - smooth(seg(u, 0.6f, 1f))
    cloudP(x, y, r * 1.3f, r * 0.7f, MS * 0.0015f, seed + 3, 2.4f * k, CLOUD, a, 0.95f)
    // its scowl: brows down toward the middle over two glaring slits
    var e = -1
    while (e <= 1) {
      val ex = x + e * r * 0.32f; val ey = y + r * 0.04f
      sb.strokeLine(ex - e * r * 0.26f, ey - r * 0.22f, ex + e * r * 0.04f, ey - r * 0.08f, 2.6f * k, 0.06f, 0.06f, 0.1f, a)
      sb.fillOval(ex, ey + r * 0.02f, r * 0.11f, r * 0.06f, 1f, 0.9f, 0.3f, a, 8)
      e += 2
    }
  }

  private[blasts] def electric(st: Int): Unit = {
    (st: @scala.annotation.switch) match {
      case S_STORM =>
        scar(7, 0.82f, 1f, 0.9f, 0.35f, 0.95f)
        soot(0.4f, 8, 0.1f, 0.1f, 0.08f, 0.4f)
        shock(0f, 0.44f, 6f, STORM)
        arcBurst(6, 0.95f, 0.5f, 70f, 8f, STORM, 1)
        if (layer != AIR) return
        flashStar(0.045f, 0.3f, 10, STORM)
        sparkBall(0.32f, 13f, STORM)
        sparks(10, 0f, 0.36f, 1f, 18f, 16f, 2.2f, SPARK_STORM, 1)
      case S_THUNDER =>
        scar(9, 0.92f, 1f, 0.95f, 0.6f, 1f)
        soot(0.5f, 9, 0.08f, 0.08f, 0.07f, 0.5f)
        shock(0f, 0.46f, 8f, STORM)
        if (T > 0.05f && T < 0.46f) {
          // Arcs crawling out over the ground from where it struck
          val epoch = (MS / 75f).toInt
          val a = life(seg(T, 0.05f, 0.46f), 0.1f, 0.4f)
          var i = 0
          while (i < 4 && layer == GROUND) {
            val th = (i + 0.5f * hash(seed + epoch, 960 + i)) * TWO_PI / 4
            zap(cx, cy, gx(cosf(th), 0.88f), gy(sinf(th), 0.88f), 3, 5f * k, seed + epoch * 9 + i, 5f * k, STORM, a)
            i += 1
          }
        }
        if (layer != AIR) return
        // The bolt out of his storm cloud, and a second strike down the same channel
        val topX = cx + hash(seed, 950) * 14f * k
        val topY = cy - 190f * k
        stormCloud(topX, topY, 0.42f)
        var s = 0
        while (s < 2) {
          val t0 = if (s == 0) 0f else 0.14f
          val sp = seg(T, t0, t0 + 0.13f)
          if (sp > 0f && sp < 1f) {
            val a = 1f - smooth(seg(sp, 0.55f, 1f))
            zap(topX, topY + 10f * k, cx, cy - 2f, 5, 18f * k, seed * 7 + s, 14f * k, STORM, a, tipW = 0.55f)
          }
          s += 1
        }
        flashStar(0.05f, 0.34f, 12, STORM, lift = 0.1f)
        sparkBall(0.3f, 14f, STORM)
        sparks(12, 0f, 0.4f, 1f, 24f, 18f, 2.4f, SPARK_STORM, 1)
      case S_TESLA =>
        scar(6, 0.78f, 0.45f, 0.85f, 1f, 0.9f)
        // Coil rings, one after another, as off his coils
        shock(0f, 0.36f, 4.6f, TESLA)
        shock(0.07f, 0.44f, 3.8f, TESLA)
        shock(0.14f, 0.52f, 3f, TESLA)
        arcBurst(5, 0.95f, 0.5f, 70f, 7f, TESLA, 1)
        if (layer != AIR) return
        flashStar(0.045f, 0.3f, 10, TESLA)
        plasmaGlobe(0.4f, 10f)
        sparks(6, 0f, 0.36f, 1f, 18f, 16f, 2.4f, SPARK_TESLA, 1)
      case S_JELLY_SHOCK =>
        // The Jellyfish discharging: pink arcs out of a bell of light, crackling round the edge of everyone it caught
        scar(6, 0.72f, 1f, 0.55f, 0.88f, 0.85f)
        shock(0f, 0.4f, 5.6f, JELLY)
        shock(0.08f, 0.48f, 3.6f, JELLY)
        arcBurst(5, 0.95f, 0.5f, 60f, 6.8f, JELLY, 1)
        if (layer != AIR) return
        flashStar(0.045f, 0.3f, 10, JELLY)
        jellyBell(0.5f)
        sparks(10, 0f, 0.36f, 1f, 16f, 15f, 2.2f, SPARK_JELLY, 1)
      case S_TESLA_FORK =>
        scar(5, 0.72f, 0.55f, 0.9f, 1f, 0.9f)
        shock(0f, 0.42f, 5f, FORK)
        arcBurst(3, 0.95f, 0.45f, 80f, 8f, FORK, 1, fork = true)
        if (layer != AIR) return
        flashStar(0.045f, 0.28f, 9, FORK)
        plasmaGlobe(0.32f, 8f)
        sparks(5, 0f, 0.34f, 1f, 16f, 15f, 2.4f, SPARK_TESLA, 1)
      case _ => // S_OVERCLOCK
        // The Cyborg overclocking: a pulse of hexagons turning out over the ground, speed lines, data flung up
        val ga = life(T, 0.06f, 0.5f)
        if (layer == GROUND) {
          val rot = T * 0.7f
          val grow = popBack(seg(T, 0f, 0.14f))
          hexBand(0.92f * grow, rot, 8f * k, 1.8f * k, CYBER, ga)
          hexBand(0.58f * grow, rot + PI / 6, 6f * k, 1.6f * k, CYBER, ga * 0.95f)
          hexBand(0.26f * grow, rot, 4.6f * k, 1.5f * k, CYBER, ga * 0.9f)
        }
        shock(0f, 0.4f, 6f, CYBER)
        streaks(14, 0.02f, 0.42f, 0.2f, 1.1f, 0.3f, 3.4f, 0.55f, 1f, 0.95f, 0.95f, 1)
        if (layer != AIR) return
        flashStar(0.04f, 0.2f, 8, CYBER)
        var i = 0
        val n = Math.max(4, (8 * det + 0.5f).toInt)
        val u = seg(T, 0.03f, 0.85f)
        if (u > 0f && u < 1f) {
          // bits of data flung up off the pulse, blinking out
          while (i < n) {
            val th = (i + 0.5f * hash(seed, 1300 + i)) * TWO_PI / n
            val rho = (0.5f + 0.45f * h01(seed, 1310 + i)) * (0.6f + 0.4f * easeOut(u))
            val z = 46f * k * easeOut(u) * (0.5f + 0.5f * h01(seed, 1320 + i))
            val blink = if (((MS / 90f).toInt + i) % 5 == 0) 0.35f else 1f
            cube(gx(cosf(th), rho), gy(sinf(th), rho) - z, 3.2f * k * (1f - 0.4f * u), DATA,
              blink * (1f - smooth(seg(u, 0.6f, 1f))))
            i += 1
          }
        }
        sparks(8, 0f, 0.36f, 1f, 16f, 15f, 2.2f, SPARK_CYBER, 2)
    }
  }
}
