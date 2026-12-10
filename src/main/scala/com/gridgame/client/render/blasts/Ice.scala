package com.gridgame.client.render.blasts

import GLBlastRenderers._
import BlastKit._
import Pieces.{gx, gy, glints}
import Toon.{pal, flashStar, shock, smoke, chunks, popBack, cloudInk, cloudBody, K_SHARD, K_CHIP, K_BLOCK, K_GLOB,
  INK, SHADE, BODY, LIGHT}

/** Ice, each the end of its thrower's: the Avalanche's ice quake (a star of frost over the ground, crystals thrust up
  * and shattering) and his crush (his boulder of ice smashed into chunks, snow rolling out), the Cryomancer's frost
  * nova (a ring of frost racing out, crystals popping up behind it) and the Cloudrunner's hailstorm (a storm cloud
  * over it, hail hammering down onto a ring of frost). */
private[blasts] object Ice {
  // The Avalanche's and the Cryomancer's ice (agent 16's slams: ink 0.05/0.14/0.36, face 0.48/0.74/0.98, lit
  // 0.88/0.97/1): ink, shade, body, light, hot
  private val ICE = pal(0x0D2460, 0x4A86D0, 0x7ABDFA, 0xE0F7FF, 0xFFFFFF)
  private val FROST_POP = pal(0x0D2460, 0x4A86D0, 0x7ABDFA, 0x9CE0FF, 0xFFFFFF)
  // The crush's boulder (agent 16's: ice 0.6/0.82/0.98, shade 0.3/0.52/0.84) and its snow cap
  private val BOULDER = pal(0x0D2460, 0x4C85D6, 0x99D1FA, 0xDBF5FF, 0xFFFFFF)
  private val SNOW = pal(0x1A2E5A, 0xB4CCEE, 0xE2EEFF, 0xFFFFFF, 0xFFFFFF)
  // The Cloudrunner's storm cloud and his hail
  private val STORM = pal(0x141A2E, 0x5E6A88, 0x8C99B6, 0xC8D2E6, 0xEEF2FA)
  private val HAIL = pal(0x16285A, 0x8EB4E6, 0xD6E8FF, 0xFFFFFF, 0xFFFFFF)

  /** Hail out of the cloud over the blast: `n` stones each falling from `drop` units up onto a point of the footprint
    * over its own short span of [t0, t1], bouncing once as it lands, and a white star where it struck. */
  private def hailFall(n0: Int, t0: Float, t1: Float, drop: Float, size: Float, sd: Int): Unit = {
    if (layer != AIR) return
    val n = Math.max(1, (n0 * det + 0.5f).toInt)
    val s0 = seed * 41 + sd * 13
    var i = 0
    while (i < n) {
      val start = t0 + (t1 - t0) * 0.7f * h01(s0, i * 3)
      val p = seg(T, start, start + (t1 - t0) * 0.3f)
      if (p > 0f && p < 1f) {
        val th = (i + 0.6f * hash(s0, i * 3 + 1)) * TWO_PI / n
        val rho = 0.12f + 0.8f * h01(s0, i * 3 + 2)
        val bx = gx(cosf(th), rho); val by = gy(sinf(th), rho)
        val fall = seg(p, 0f, 0.5f)
        val z = if (fall < 1f) drop * k * (1f - fall * fall)
                else { val q = seg(p, 0.5f, 0.9f); 9f * k * 4f * q * (1f - q) }
        val a = 1f - smooth(seg(p, 0.75f, 1f))
        val sz = size * k * (0.7f + 0.5f * h01(s0, i))
        // its shadow, and a streak behind it while it falls
        if (z > 2f) sb.fillOval(bx, by, sz * 1.1f, sz * 0.42f, 0f, 0f, 0.05f, 0.25f * a, 8)
        if (fall < 1f) sb.strokeLine(bx, by - z - sz * 0.4f, bx, by - z - sz * 3.2f, sz * 0.9f, HAIL(LIGHT), HAIL(LIGHT + 1),
          HAIL(LIGHT + 2), 0.5f * a)
        sb.fillOval(bx, by - z, sz + 1.3f, sz + 1.3f, HAIL(INK), HAIL(INK + 1), HAIL(INK + 2), 0.92f * a, 9)
        sb.fillOval(bx, by - z, sz, sz, HAIL(BODY), HAIL(BODY + 1), HAIL(BODY + 2), a, 9)
        sb.fillOval(bx - sz * 0.3f, by - z - sz * 0.32f, sz * 0.4f, sz * 0.34f, 1f, 1f, 1f, a, 6)
        if (fall >= 1f && p < 0.72f) {
          // where it struck: a white star of four points, inked
          val q = seg(p, 0.5f, 0.72f)
          Matter.star(bx, by, sz * (1.3f + 1.4f * q), q * 0.6f, HAIL, 1f - q, inner = 0.3f)
        }
      }
      i += 1
    }
  }

  /** The Cloudrunner's storm cloud gathering over the blast, darkening as it breaks, then thinning away: clouds of it
    * inked as one mass, high over everyone's heads. */
  private def stormCloud(lift: Float): Unit = {
    if (layer != AIR) return
    val u = seg(T, 0f, 0.92f)
    if (u <= 0f || u >= 1f) return
    val grow = popBack(Math.min(1f, u * 5f))
    val a = 1f - smooth(seg(u, 0.7f, 1f))
    val n = 5
    var pass = 0
    while (pass < 2) {
      var i = 0
      while (i < n) {
        val ox = (i - 2) * W * 0.2f + sinf(MS * 0.002f + i) * 2f * k
        val oy = -lift * k - (if ((i & 1) == 1) 7f * k else 0f) - (if (i == 2) 5f * k else 0f)
        val r = (if (i == 2) 19f else if ((i & 1) == 1) 15f else 12f) * k * grow * (1f - 0.25f * smooth(seg(u, 0.6f, 1f)))
        val rot = i * 1.3f + MS * 0.0012f * (if ((i & 1) == 0) 1f else -1f)
        if (pass == 0) cloudInk(cx + ox, cy + oy, r, r * 0.78f, rot, seed + 90 + i, 2f * k,
          STORM(INK), STORM(INK + 1), STORM(INK + 2), 0.9f * a)
        else cloudBody(cx + ox, cy + oy, r, r * 0.78f, rot, seed + 90 + i, STORM(LIGHT), STORM(LIGHT + 1), STORM(LIGHT + 2),
          STORM(BODY), STORM(BODY + 1), STORM(BODY + 2), STORM(SHADE), STORM(SHADE + 1), STORM(SHADE + 2), a)
        i += 1
      }
      pass += 1
    }
  }

  private[blasts] def ice(st: Int): Unit = {
    (st: @scala.annotation.switch) match {
      case S_ICE_QUAKE =>
        // A star of frost runs out over the ground, a ring racing to the edge, crystals of ice thrust up in two rings,
        // holding, then shattering into shards; snow rolling out at their feet
        flashStar(0.05f, 0.22f, 10, FROST_POP, lift = 0.05f)
        Matter.frostStar(0.85f, popBack(seg(T, 0f, 0.2f)), hash(seed, 1000) * 0.5f, ICE, 0.95f * tail(T, 0.64f))
        shock(0f, 0.5f, 7f, ICE)
        Matter.dust(10, 0.04f, 1f, 0.3f, 0.95f, 18f, SNOW, 0.8f, 1, flat = 0.5f, inkA = 0.35f)
        Matter.crystalRing(5, 0.38f, 0.05f, 26f, 0.03f, 0.7f, ICE, 1, tilt = 0.25f, shatter = true)
        Matter.crystalRing(10, 0.76f, 0.06f, 32f, 0.08f, 0.74f, ICE, 2, tilt = 0.3f, shatter = true)
        Matter.shatter(K_SHARD, 14, 0.7f, 1f, 0.6f, 1.05f, 24f, 3.2f, ICE, 3)
        glints(5, 0.05f, 0.8f, 0.9f, 30f, 10f, 0.85f, 0.97f, 1f, 1f)
      case S_AVALANCHE =>
        // His boulder of ice smashes down: a pop of frost, a splat of snow and cracks of ice where it struck, chunks of
        // the boulder and clumps of its snow cap thrown and bouncing, snow rolling out over the ground
        flashStar(0.06f, 0.3f, 9, FROST_POP, lift = 0.1f)
        Matter.splat(0.36f, popBack(seg(T, 0f, 0.1f)), 1, SNOW, 0.95f * tail(T, 0.6f), drops = 4, glint = false, inkA = 0.6f)
        Matter.cracks(5, 0.7f, 0.01f, 0.1f, 3.4f, ICE, 0.9f, sd = 2)
        shock(0f, 0.5f, 6.4f, ICE)
        Matter.dust(7, 0.02f, 1f, 0.2f, 0.92f, 26f, SNOW, 0.9f, 3, flat = 0.52f, inkA = 0.35f)
        chunks(K_BLOCK, 5, 0f, 0.8f, 0.95f, 44f, 4.6f, BOULDER, 4)
        chunks(K_CHIP, 4, 0f, 0.7f, 0.9f, 34f, 3.2f, BOULDER, 5, shadow = false)
        chunks(K_GLOB, 3, 0f, 0.75f, 0.85f, 38f, 3.6f, SNOW, 6, shadow = false)
        smoke(2, 0.02f, 0.6f, 0.2f, 32f, 8f, 14f, SNOW, 0.75f, 7, lift = 4f, inkA = 0.45f)
        glints(3, 0.05f, 0.7f, 0.8f, 24f, 9f, 0.9f, 0.97f, 1f, 0.9f)
      case S_HAIL =>
        // The Cloudrunner's storm cloud gathers over it and breaks: hail hammering down onto a ring of frost
        Matter.frostStar(0.55f, popBack(seg(T, 0.05f, 0.25f)), hash(seed, 1000) * 0.5f, ICE, 0.75f * tail(T, 0.6f))
        shock(0.02f, 0.5f, 5f, ICE)
        stormCloud(70f)
        hailFall(16, 0.06f, 0.82f, 64f, 4.2f, 2)
        glints(4, 0.1f, 0.75f, 0.8f, 20f, 9f, 0.85f, 0.97f, 1f, 1f)
      case _ => // S_FROST: the Cryomancer's Frost Nova, a ring of frost racing out (and the frost traps nobody lays now)
        flashStar(0.05f, 0.24f, 10, FROST_POP, lift = 0.05f)
        Matter.frostStar(0.75f, popBack(seg(T, 0f, 0.18f)), hash(seed, 1000) * 0.5f, ICE, 0.9f * tail(T, 0.6f))
        shock(0f, 0.45f, 7f, ICE)
        Matter.dust(6, 0.06f, 1f, 0.35f, 0.98f, 19f, SNOW, 0.8f, 1, flat = 0.5f, inkA = 0.35f)
        // crystals popping up behind the ring as it passes, and sinking away
        Matter.crystalRing(9, 0.86f, 0.06f, 20f, 0.1f, 0.62f, ICE, 2, tilt = 0.35f, spread = 0.02f)
        Matter.crystalRing(4, 0.42f, 0.05f, 16f, 0.04f, 0.6f, ICE, 3, tilt = 0.2f)
        glints(3, 0.05f, 0.7f, 0.8f, 24f, 9f, 0.85f, 0.97f, 1f, 1f)
    }
  }
}
