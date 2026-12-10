package com.gridgame.client.render.blasts

import GLBlastRenderers._
import BlastKit._
import Pieces.{gx, gy, tendril}
import Toon.{pal, burst, shock, smoke, chunks, popBack, K_SHARD, K_PLATE, K_BLOCK, INK, SHADE, BODY, LIGHT, HOT}

/** Liquids and gas, each the end of its thrower's projectile: the Plague Doctor's fly-blown goo (its flies and its
  * stink), his bottle of pus (glass, the plague's red cross, sludge, purple gas) and his miasma (a fog with a skull
  * laughing up out of it); the Alchemist's potion (bubbles of every colour) and his flask of acid (glass, fizzing,
  * steam); the Scorpion's venom spray sizzling; the Mudslinger's mud (a crown of it, globs, his lily pad); the
  * Kraken's ink and his tentacles; the Hydra's swamp gas and its heads rising out of it. */
private[blasts] object Liquids {
  // ── Palettes: ink, shade, body, light, hot ──
  // The Plague Doctor's pus, the glob's and the bottle's (agent 11's and 16's)
  private val PUS = pal(0x212405, 0x757F14, 0xBDC733, 0xF0F58F, 0xFFFFE6)
  private val PUS_POP = pal(0x212405, 0x757F14, 0xBDC733, 0xE4F070, 0xFFFFFF)
  // The plague's stink, a sickly green going grey
  private val STINK = pal(0x1C2408, 0x6B7A2E, 0x9DAE52, 0xCDDA8C, 0xF0F6D0)
  // The blight's gas: a sickly purple
  private val BLIGHT_GAS = pal(0x1C0D28, 0x5A3878, 0x8A62A8, 0xBEA2D8, 0xEADCF6)
  // Glass, pale and green-white
  private val GLASS = pal(0x173226, 0x7FB295, 0xC6EDD4, 0xF2FFF6, 0xFFFFFF)
  // The bottle's label, the plague's red cross on it (a plate with a band of HOT)
  private val LABEL = pal(0x2A1A10, 0xC9B990, 0xEFE4C4, 0xFFF8E6, 0xD11F1A)
  private val CORK = pal(0x2A1808, 0x7A5028, 0xB07C44, 0xDDAE74, 0xF2D8A8)
  // The Alchemist's potion (his toxic orb's lime) and the colours its bubbles come in
  private val POTION = pal(0x1C3006, 0x4E8A14, 0x85D11F, 0xC8F570, 0xF5FFD8)
  private val BUB_PINK = pal(0x4A0E36, 0xC23F96, 0xFF6FD0, 0xFFC2EC, 0xFFFFFF)
  private val BUB_CYAN = pal(0x0A3A4A, 0x2A9EC0, 0x5CE6FF, 0xC4F6FF, 0xFFFFFF)
  private val BUB_LIME = pal(0x1C3006, 0x6AB82A, 0xA8F04A, 0xE2FFB8, 0xFFFFFF)
  private val POTION_SMOKE = pal(0x2C1240, 0x9A6AC8, 0xC6A2E8, 0xEEDCFF, 0xFFFFFF)
  // His acid (the flask's glow, 0x7CF240) and its steam
  private val ACID = pal(0x163A06, 0x4FA21E, 0x8EE63A, 0xD2FF8A, 0xF4FFE0)
  private val STEAM = pal(0x34443A, 0xB4C6B2, 0xDCE8D8, 0xF6FBF2, 0xFFFFFF)
  // The Scorpion's venom (its spray's 0xA8F03A)
  private val VENOM = pal(0x283A04, 0x86A818, 0xC2E634, 0xEEFF96, 0xFFFFE8)
  // The Mudslinger's mud (agent 16's), his lily pad and its bud
  private val MUD = pal(0x1F1205, 0x6B4A22, 0x8E6A3C, 0xB88E58, 0xE6CC9C)
  private val PAD = pal(0x12280A, 0x3E8A26, 0x6BBD42, 0xA8E07A, 0xE0FFC8)
  private val BUD = pal(0x4A1430, 0xD8608E, 0xFF8FBD, 0xFFC8DE, 0xFFFFFF)
  // The Kraken's ink (agent 16's) and his tentacle, lit blue, spotted white
  private val INKP = pal(0x05030D, 0x15122A, 0x241F44, 0x5A52A0, 0xB8B0F0)
  private val INK_POP = pal(0x05030D, 0x2A2550, 0x3C3570, 0x6B61A8, 0xC8C0FF)
  // The miasma's fog (agent 11's skull) and the Hydra's swamp gas, violet swirling in it
  private val MIASMA = pal(0x1A2608, 0x5C7A1F, 0x94B83D, 0xDBF080, 0xF4FFC8)
  private val MIASMA_FOG = pal(0x141E06, 0x40581A, 0x62802A, 0x8FAE48, 0xC8DC8C)
  private val SKULL = pal(0x1A2608, 0x8FA65A, 0xC8DC8E, 0xEEF8C4, 0x9CFF5A)
  private val SWAMP = pal(0x0D2120, 0x3D8052, 0x75CC5C, 0xCCFA80, 0xF0FFD0)
  private val SWIRL = pal(0x1E0E36, 0x6A44A8, 0x9A72D8, 0xD2BCF6, 0xFFFFFF)
  private val HYDRA = pal(0x0E2410, 0x3E8A3A, 0x7CD25A, 0xC4F59A, 0xFFE45A)

  // ── The plague's flies and stink ──

  /** Flies buzzing up out of the goo and away in loops (the fly-blown glob's): a dark body, white wings beating. */
  private def flies(n: Int, t0: Float, t1: Float, height: Float): Unit = {
    if (layer != AIR || T <= t0 || T >= t1) return
    val u = seg(T, t0, t1)
    val a = Math.min(1f, u * 8f) * (1f - smooth(seg(u, 0.7f, 1f)))
    var i = 0
    while (i < n) {
      val ph = MS * (0.011f + 0.004f * h01(seed, 600 + i)) + i * 1.9f
      val out = 4f + 16f * easeOut(u) * (0.6f + 0.4f * h01(seed, 620 + i))
      val rr = out * k
      val x = cx + cosf(ph) * rr + sinf(ph * 2.3f) * 3f * k
      val y = cy - (height * easeOut(Math.min(1f, u * 2f)) + 6f * u) * k + sinf(ph * 1.3f) * rr * 0.4f
      val flap = 0.4f + 0.6f * Math.abs(sinf(MS * 0.09f + i * 2f))
      val ws = 2.6f * k
      sb.fillOval(x - ws * 0.7f, y - ws * 0.7f, ws + 0.9f, ws * flap + 0.9f, 0.1f, 0.12f, 0.06f, 0.8f * a, 6)
      sb.fillOval(x + ws * 0.7f, y - ws * 0.7f, ws + 0.9f, ws * flap + 0.9f, 0.1f, 0.12f, 0.06f, 0.8f * a, 6)
      sb.fillOval(x - ws * 0.7f, y - ws * 0.7f, ws, ws * flap, 0.94f, 0.97f, 1f, 0.9f * a, 6)
      sb.fillOval(x + ws * 0.7f, y - ws * 0.7f, ws, ws * flap, 0.94f, 0.97f, 1f, 0.9f * a, 6)
      sb.fillOval(x, y, 2.3f * k, 1.9f * k, 0.06f, 0.07f, 0.04f, a, 6)
      i += 1
    }
  }

  /** The stink rising off it, as off the glob it was: wavy lines, inked, rising and fading. */
  private def stink(n: Int, t0: Float, t1: Float, spread: Float, p: Array[Float]): Unit = {
    if (layer != AIR || T <= t0 || T >= t1) return
    var l = 0
    while (l < n) {
      val u = seg(T, t0 + (t1 - t0) * 0.25f * l / Math.max(1, n - 1), t1)
      if (u > 0f && u < 1f) {
        val bx = cx + (l - (n - 1) * 0.5f) * spread * W / Math.max(1, n - 1)
        val by = cy - H * 0.2f - u * 22f * k
        val a = Math.min(1f, u * 6f) * (1f - smooth(seg(u, 0.55f, 1f)))
        var pass = 0
        while (pass < 2) {
          var i = 0
          while (i < 5) {
            val v = i / 4f
            Matter.colL(i) = bx + sinf(MS * 0.012f + v * 6f + l) * 2.8f * k
            Matter.colY(i) = by - v * 19f * k
            _pw(i) = (3.6f * (1f - v) + 1.3f) * k + (if (pass == 0) 2.2f else 0f)
            _pa(i) = (1f - v * 0.6f) * a * (if (pass == 0) 0.85f else 1f)
            i += 1
          }
          if (pass == 0) sb.strokePolylineVar(Matter.colL, Matter.colY, _pw, _pa, 5, p(INK), p(INK + 1), p(INK + 2))
          else sb.strokePolylineVar(Matter.colL, Matter.colY, _pw, _pa, 5, p(LIGHT), p(LIGHT + 1), p(LIGHT + 2))
          pass += 1
        }
      }
      l += 1
    }
  }

  // ── The Mudslinger's lily pad ──

  /** His lily pad flung off the mud, spinning up and over and landing flat, its pink bud beside it. */
  private def lilyPad(t0: Float, t1: Float): Unit = {
    if (layer != AIR) return
    val u = seg(T, t0, t1)
    if (u <= 0f || u >= 1f) return
    val th = hash(seed, 700) * PI + 0.6f
    val c = cosf(th); val s = sinf(th)
    val land = 0.55f
    val v = Math.min(1f, u / land)
    val rho = 0.08f + 0.62f * v
    val z = 40f * k * 4f * v * (1f - v)
    val x = gx(c, rho); val y = gy(s, rho) - z
    val a = 1f - smooth(seg(u, 0.75f, 1f))
    val spin = if (u < land) u * 14f else land * 14f
    val r = 9f * k
    val flat = if (u < land) 0.45f + 0.55f * Math.abs(cosf(spin * 0.7f)) else 0.5f
    val n = 10
    var pass = 0
    while (pass < 2) {
      val e = if (pass == 0) 1.4f else 0f
      var i = 0
      while (i < n) {
        val ang = spin + i * TWO_PI / n
        // its notch: the point at 0 pulled in to the middle
        val rr = if (i == 0) r * 0.15f else r + e
        Matter.colL(i) = x + cosf(ang) * rr; Matter.colY(i) = y + sinf(ang) * rr * flat
        i += 1
      }
      if (pass == 0) sb.fillFan(x, y, Matter.colL, Matter.colY, n, PAD(INK), PAD(INK + 1), PAD(INK + 2), 0.92f * a)
      else sb.fillFanGradient(x - r * 0.3f, y - r * 0.2f * flat, Matter.colL, Matter.colY, n,
        PAD(LIGHT), PAD(LIGHT + 1), PAD(LIGHT + 2), a, PAD(SHADE), PAD(SHADE + 1), PAD(SHADE + 2), a)
      pass += 1
    }
    // the bud on it, pink, a glint
    val bxx = x + cosf(spin + 2.2f) * r * 0.35f; val byy = y + sinf(spin + 2.2f) * r * 0.35f * flat - 2f * k
    sb.fillOval(bxx, byy, 2.6f * k + 1.2f, 3f * k + 1.2f, BUD(INK), BUD(INK + 1), BUD(INK + 2), 0.92f * a, 8)
    sb.fillOval(bxx, byy, 2.6f * k, 3f * k, BUD(BODY), BUD(BODY + 1), BUD(BODY + 2), a, 8)
    sb.fillOval(bxx - 0.8f * k, byy - 1f * k, 0.9f * k, 1f * k, 1f, 1f, 1f, a, 6)
  }

  // ── The Kraken's tentacles ──

  /** Tentacles rising out of the ink, far to near: slapping up out of it, curling, and sliding back down; navy, lit
    * blue down one side, white spots up the other. */
  private def tentacles(n: Int): Unit = {
    val s0 = seed * 41
    var i = 0
    while (i < n) {
      val th = (i + 0.5f * hash(s0, i)) * TWO_PI / n
      val rr = 0.28f + 0.4f * h01(s0, 10 + i)
      _ordY(i) = gy(sinf(th), rr); _ux(i) = gx(cosf(th), rr); _us(i) = cosf(th)
      i += 1
    }
    sortFarToNear(n)
    var j = 0
    while (j < n) {
      val i2 = _ord(j)
      val x = _ux(i2); val y = _ordY(i2)
      if (mine(y)) {
        val start = 0.06f + 0.1f * h01(s0, 20 + i2)
        val rise = easeOut3(seg(T, start, start + 0.16f)) * (1f - smooth(seg(T, 0.64f, 0.92f)))
        if (rise > 0.02f) {
          val side = if (_us(i2) >= 0f) 1f else -1f
          // the ring of ink it rose through
          sb.fillOval(x, y, 8f * k + 1.4f, 3.2f * k + 1.2f, INKP(INK), INKP(INK + 1), INKP(INK + 2), 0.9f * rise, 12)
          sb.fillOval(x, y, 8f * k, 3.2f * k, INKP(LIGHT), INKP(LIGHT + 1), INKP(LIGHT + 2), rise, 12)
          tendril(x, y, -PI * 0.5f + side * 0.2f, (40f + 12f * h01(s0, 30 + i2)) * k, rise,
            side * (1.6f + 0.4f * sinf(MS * 0.006f + i2)), 8.6f * k, 0.2f, 0.3f, 0.62f, 1f,
            hr = 0.5f, hg = 0.62f, hb = 0.94f)
          // white spots up its inner side
          var p = 2
          while (p < 8) {
            val sx = _px(p) - side * 2.4f * k * (1f - p / 10f); val sy = _py(p)
            val ss = 1.7f * k * (1f - p / 12f)
            sb.fillOval(sx, sy, ss, ss * 0.8f, 0.96f, 0.97f, 1f, rise, 6)
            p += 2
          }
        }
      }
      j += 1
    }
  }

  private[blasts] def liquid(st: Int): Unit = {
    (st: @scala.annotation.switch) match {
      case S_PLAGUE =>
        // The fly-blown glob bursts: a pop of goo, a splat with its flies buzzing up out of it and its stink rising
        Matter.splat(0.32f, popBack(seg(T, 0f, 0.1f)), 1, PUS, 0.95f * tail(T, 0.55f), drops = 6)
        Matter.splatPop(0.09f, 0.42f, 7, PUS_POP)
        shock(0f, 0.6f, 3.6f, PUS)
        Matter.drops(8, 0.01f, 0.6f, 0.85f, 22f, 2.6f, PUS, 2, tailK = 0.55f)
        stink(3, 0.12f, 0.95f, 0.36f, STINK)
        flies(3, 0.06f, 1f, 20f)
      case S_ALCHEMY =>
        // The Alchemist's potion pops: a lime splat, drops of it, and bubbles of every colour he brews rising and popping
        Matter.splat(0.28f, popBack(seg(T, 0f, 0.1f)), 1, POTION, 0.95f * tail(T, 0.5f), drops = 5)
        Matter.splatPop(0.09f, 0.4f, 6, POTION)
        shock(0f, 0.55f, 3.4f, POTION)
        Matter.drops(5, 0f, 0.55f, 0.85f, 24f, 2.6f, POTION, 2, tailK = 0.55f)
        smoke(1, 0.04f, 0.8f, 0.1f, 50f, 4f, 8f, POTION_SMOKE, 0.65f, 3, lift = 14f)
        Matter.bubbles(2, 0.04f, 0.95f, 0.45f, 54f, 3.5f, BUB_PINK, 4)
        Matter.bubbles(2, 0.06f, 0.95f, 0.45f, 60f, 3.2f, BUB_CYAN, 5)
        Matter.bubbles(1, 0.08f, 0.95f, 0.4f, 50f, 3.4f, BUB_LIME, 6)
      case S_BLIGHT =>
        // The bottle of pus smashes: glass, its label with the plague's cross, its cork; a sludge of pus spreading,
        // globs of it thrown, and a sickly purple gas welling up off it
        Matter.splat(0.42f, popBack(seg(T, 0.01f, 0.13f)), 1, PUS, 0.95f * tail(T, 0.62f), drops = 8)
        Matter.splatPop(0.08f, 0.36f, 8, PUS_POP)
        shock(0f, 0.55f, 5f, PUS)
        Matter.bubbles(4, 0.15f, 0.85f, 0.32f, 5f, 3f, PUS, 3)
        chunks(K_SHARD, 8, 0f, 0.6f, 0.9f, 30f, 3.2f, GLASS, 1)
        chunks(K_PLATE, 2, 0f, 0.7f, 0.7f, 38f, 3.6f, LABEL, 2)
        chunks(K_BLOCK, 1, 0f, 0.7f, 0.6f, 44f, 2.6f, CORK, 3)
        Matter.drops(8, 0.01f, 0.75f, 0.95f, 36f, 3.4f, PUS, 4, tailK = 0.55f)
        Matter.dust(8, 0.06f, 1f, 0.15f, 0.78f, 24f, BLIGHT_GAS, 0.8f, 5, flat = 0.5f, inkA = 0.4f)
        smoke(3, 0.12f, 1f, 0.2f, 52f, 7f, 13f, BLIGHT_GAS, 0.7f, 6, out = 0.1f, lift = 14f)
      case S_ACID_FLASK =>
        // The flask smashes: glass and its neck, a splash of lime acid fizzing on the ground, burning holes in it,
        // steam rising off it
        Matter.splat(0.38f, popBack(seg(T, 0f, 0.12f)), 1, ACID, 0.95f * tail(T, 0.6f), drops = 7)
        Matter.splatPop(0.08f, 0.38f, 7, ACID)
        burns(5, 0.3f, 0.1f, 0.3f, 0.6f)
        shock(0f, 0.6f, 4.4f, ACID)
        chunks(K_SHARD, 7, 0f, 0.6f, 0.95f, 28f, 3f, GLASS, 1)
        Matter.drops(7, 0f, 0.6f, 0.9f, 26f, 2.8f, ACID, 2, tailK = 0.6f)
        Matter.bubbles(7, 0.1f, 0.9f, 0.32f, 6f, 2.6f, ACID, 3)
        smoke(3, 0.2f, 1f, 0.3f, 50f, 5f, 10f, STEAM, 0.5f, 4, lift = 14f, inkA = 0.45f)
      case S_ACID_SPRAY =>
        // The Scorpion's venom sprays down: spattered over the ground in streaks of drops, sizzling into it
        Matter.splat(0.3f, popBack(seg(T, 0f, 0.12f)), 1, VENOM, 0.95f * tail(T, 0.55f), drops = 9)
        Matter.splatPop(0.07f, 0.34f, 7, VENOM)
        burns(4, 0.24f, 0.1f, 0.3f, 0.55f)
        shock(0f, 0.55f, 3.6f, VENOM)
        Matter.drops(12, 0f, 0.42f, 0.95f, 12f, 2.4f, VENOM, 1, tailK = 0.7f)
        Matter.bubbles(6, 0.1f, 0.8f, 0.3f, 5f, 2.4f, VENOM, 2)
        smoke(3, 0.12f, 1f, 0.3f, 40f, 4f, 9f, STEAM, 0.5f, 3, lift = 8f, inkA = 0.45f)
      case S_MUD =>
        // The mud bomb lands: a splat of mud and a thick crown of it, globs thrown that splat where they land, his lily
        // pad flung off spinning with its bud, mud bubbling
        burst(cx, cy - H * 0.05f, W * 0.28f * (0.8f + 0.2f * easeOut(seg(T, 0f, 0.06f))), 0.62f, 9, 0.55f, hash(seed, 41) * 0.6f,
          seed + 41, 2.6f * k, MUD(INK), MUD(INK + 1), MUD(INK + 2), MUD(HOT), MUD(HOT + 1), MUD(HOT + 2),
          MUD(LIGHT), MUD(LIGHT + 1), MUD(LIGHT + 2), MUD(BODY), MUD(BODY + 1), MUD(BODY + 2),
          if (layer == AIR && T < 0.06f) 1f - smooth(seg(T, 0.03f, 0.06f)) else 0f)
        Matter.splat(0.46f, popBack(seg(T, 0.01f, 0.2f)), 1, MUD, 0.97f * tail(T, 0.62f), drops = 9)
        shock(0f, 0.6f, 5f, MUD)
        Matter.crown(8, 0.2f, 15f, 0.01f, 0.48f, MUD, 2, ball = 3.4f, flare = 0.25f, inner = BODY)
        Matter.drops(8, 0.01f, 0.75f, 1f, 42f, 3.4f, MUD, 3, tailK = 0.45f)
        Matter.bubbles(4, 0.25f, 0.9f, 0.3f, 4f, 2.8f, MUD, 4)
        lilyPad(0.02f, 0.95f)
      case _ => // S_INK
        // The Kraken's ink: a dark splat of it spreading, a pop of ink, drops flung, his tentacles rising out of it
        Matter.splat(0.5f, popBack(seg(T, 0f, 0.15f)), 1, INKP, 0.95f * tail(T, 0.66f), drops = 10)
        Matter.splatPop(0.08f, 0.4f, 8, INK_POP)
        shock(0f, 0.6f, 6f, INK_POP)
        tentacles(6)
        Matter.drops(10, 0f, 0.6f, 0.9f, 30f, 3f, INKP, 2, tailK = 0.6f)
        Matter.bubbles(4, 0.2f, 0.9f, 0.4f, 6f, 3f, INK_POP, 3)
    }
  }

  /** Holes burnt into the ground under acid: dark, ragged, smoking (`n` of them, `spread` of the footprint out). */
  private def burns(n: Int, spread: Float, g0: Float, g1: Float, out: Float): Unit = {
    if (layer != GROUND) return
    val a = 0.85f * seg(T, g0, g1) * tail(T, out)
    if (a <= 0.01f) return
    var i = 0
    while (i < n) {
      val th = h01(seed, 800 + i) * TWO_PI; val rr = spread * h01(seed, 810 + i)
      val x = gx(cosf(th), rr); val y = gy(sinf(th), rr)
      val s = (2.4f + 1.6f * h01(seed, 820 + i)) * k
      sb.fillOval(x, y, s * 1.5f, s * 0.75f, 0.12f, 0.1f, 0.03f, a, 10)
      sb.fillOval(x + s * 0.2f, y + s * 0.15f, s * 0.9f, s * 0.42f, 0.03f, 0.03f, 0.01f, a, 8)
      i += 1
    }
  }

  // ── Gas ──

  /** A skull of gas laughing up out of the miasma: its cranium and jaw inked as one, lit from the upper left, its
    * sockets dark with a green light in each, its nose, its teeth; the jaw dropping as it laughs. */
  private val SKX = Array(0f, 0.55f, 0.92f, 1f, 0.9f, 0.62f, 0.3f, -0.3f, -0.62f, -0.9f, -1f, -0.92f, -0.55f)
  private val SKY = Array(-1f, -0.9f, -0.55f, -0.05f, 0.38f, 0.62f, 0.7f, 0.7f, 0.62f, 0.38f, -0.05f, -0.55f, -0.9f)

  private def skull(x: Float, y: Float, sz: Float, jaw: Float, a: Float): Unit = {
    if (a <= 0.02f || sz < 2f) return
    val p = SKULL
    var pass = 0
    while (pass < 2) {
      val e = if (pass == 0) 2f else 0f
      var i = 0
      while (i < 13) {
        Matter.colL(i) = x + SKX(i) * (sz + e); Matter.colY(i) = y + SKY(i) * (sz * 0.92f + e)
        i += 1
      }
      // the jaw: a rounded block hanging under the cheeks, dropping as it laughs
      val jy = y + sz * (0.62f + 0.3f * jaw)
      if (pass == 0) {
        sb.fillFan(x, y, Matter.colL, Matter.colY, 13, p(INK), p(INK + 1), p(INK + 2), 0.92f * a)
        sb.fillOval(x, jy, sz * 0.56f + e, sz * 0.34f + e, p(INK), p(INK + 1), p(INK + 2), 0.92f * a, 12)
      } else {
        sb.fillOval(x, jy, sz * 0.56f, sz * 0.34f, p(BODY), p(BODY + 1), p(BODY + 2), a, 12)
        sb.fillFanGradient(x - sz * 0.35f, y - sz * 0.45f, Matter.colL, Matter.colY, 13,
          p(LIGHT), p(LIGHT + 1), p(LIGHT + 2), a, p(SHADE), p(SHADE + 1), p(SHADE + 2), a)
        // the mouth between the two, dark, teeth hanging into it and standing up out of the jaw
        sb.fillOval(x, y + sz * 0.62f + sz * 0.12f * jaw, sz * 0.4f, sz * (0.06f + 0.16f * jaw), p(INK), p(INK + 1), p(INK + 2), a, 10)
        var t = 0
        while (t < 4) {
          val tx = x + (t - 1.5f) * sz * 0.17f
          sb.fillRect(tx - sz * 0.06f, y + sz * 0.5f, sz * 0.12f, sz * 0.16f, 0.95f, 0.98f, 0.85f, a)
          t += 1
        }
      }
      pass += 1
    }
    // sockets, a green light in each, and the nose
    sb.fillOval(x - sz * 0.38f, y + sz * 0.02f, sz * 0.27f, sz * 0.3f, p(INK), p(INK + 1), p(INK + 2), a, 10)
    sb.fillOval(x + sz * 0.38f, y + sz * 0.02f, sz * 0.27f, sz * 0.3f, p(INK), p(INK + 1), p(INK + 2), a, 10)
    sb.fillOval(x - sz * 0.36f, y + sz * 0.04f, sz * 0.1f, sz * 0.12f, p(HOT), p(HOT + 1), p(HOT + 2), a, 6)
    sb.fillOval(x + sz * 0.4f, y + sz * 0.04f, sz * 0.1f, sz * 0.12f, p(HOT), p(HOT + 1), p(HOT + 2), a, 6)
    Matter.colL(0) = x; Matter.colY(0) = y + sz * 0.22f
    Matter.colL(1) = x + sz * 0.1f; Matter.colY(1) = y + sz * 0.42f
    Matter.colL(2) = x - sz * 0.1f; Matter.colY(2) = y + sz * 0.42f
    sb.fillPolygon(Matter.colL, Matter.colY, 3, p(INK), p(INK + 1), p(INK + 2), a)
  }

  /** The Hydra's heads of gas rising out of its fog, far to near: a neck of swamp gas curling up, a head on it with
    * two yellow eyes slit black, its jaw open on a fang. */
  private def hydraHeads(n: Int): Unit = {
    val s0 = seed * 43
    var i = 0
    while (i < n) {
      val th = (i + 0.3f * hash(s0, i)) * TWO_PI / n + 0.5f
      _ordY(i) = gy(sinf(th), 0.3f); _ux(i) = gx(cosf(th), 0.3f); _us(i) = cosf(th)
      i += 1
    }
    sortFarToNear(n)
    var j = 0
    while (j < n) {
      val i2 = _ord(j)
      val x = _ux(i2); val y = _ordY(i2)
      if (mine(y)) {
        val start = 0.05f + 0.07f * i2
        val grow = popBack(seg(T, start, start + 0.22f))
        val a = 1f - smooth(seg(T, 0.6f + 0.06f * i2, 0.92f))
        if (grow > 0.02f && a > 0.02f) {
          val side = if (_us(i2) >= 0f) 1f else -1f
          tendril(x, y, -PI * 0.5f + side * 0.3f, 42f * k, grow, side * (1.5f + 0.35f * sinf(MS * 0.004f + i2)),
            11f * k, 0.46f, 0.8f, 0.36f, 0.92f * a, hr = 0.8f, hg = 0.98f, hb = 0.5f)
          val hx = _px(8); val hy = _py(8)
          val dx = _px(8) - _px(7); val dy = _py(8) - _py(7)
          val dl = Math.max(0.01f, Math.sqrt(dx * dx + dy * dy).toFloat)
          val ux = dx / dl; val uy = dy / dl
          val hs = 8f * k * Math.min(1f, grow)
          // the head: an egg of gas along the neck's end, its snout forward, inked, lit from the upper left
          var pass = 0
          while (pass < 2) {
            val e = if (pass == 0) 1.6f else 0f
            var q = 0
            while (q < 8) {
              val th = q * TWO_PI / 8
              val along = cosf(th) * (hs * (1f + 0.42f * cosf(th))) + hs * 0.35f
              val across = sinf(th) * hs * 0.72f
              Matter.colL(q) = hx + ux * (along + e * cosf(th)) - uy * (across + e * sinf(th))
              Matter.colY(q) = hy + uy * (along + e * cosf(th)) + ux * (across + e * sinf(th)) - hs * 0.3f
              q += 1
            }
            val ox = hx + ux * hs * 0.35f; val oy = hy + uy * hs * 0.35f - hs * 0.3f
            if (pass == 0) sb.fillFan(ox, oy, Matter.colL, Matter.colY, 8, HYDRA(INK), HYDRA(INK + 1), HYDRA(INK + 2), 0.92f * a)
            else sb.fillFanGradient(ox - hs * 0.25f, oy - hs * 0.25f, Matter.colL, Matter.colY, 8,
              HYDRA(LIGHT), HYDRA(LIGHT + 1), HYDRA(LIGHT + 2), a, HYDRA(SHADE), HYDRA(SHADE + 1), HYDRA(SHADE + 2), a)
            pass += 1
          }
          // a fang under its snout and an eye, yellow, slit black
          val ex = hx + ux * hs * 0.2f; val ey = hy + uy * hs * 0.2f - hs * 0.35f
          sb.fillOval(ex, ey, hs * 0.3f + 0.8f, hs * 0.26f + 0.8f, HYDRA(INK), HYDRA(INK + 1), HYDRA(INK + 2), a, 8)
          sb.fillOval(ex, ey, hs * 0.3f, hs * 0.26f, HYDRA(HOT), HYDRA(HOT + 1), HYDRA(HOT + 2), a, 8)
          sb.fillRect(ex - hs * 0.04f, ey - hs * 0.2f, hs * 0.08f, hs * 0.4f, 0.05f, 0.06f, 0.02f, a)
          val fx = hx + ux * hs * 1.1f; val fy = hy + uy * hs * 1.1f + hs * 0.05f
          Matter.colL(0) = fx - hs * 0.12f; Matter.colY(0) = fy
          Matter.colL(1) = fx + hs * 0.12f; Matter.colY(1) = fy
          Matter.colL(2) = fx; Matter.colY(2) = fy + hs * 0.45f
          sb.fillPolygon(Matter.colL, Matter.colY, 3, 1f, 1f, 0.92f, a)
        }
      }
      j += 1
    }
  }

  private[blasts] def gas(st: Int): Unit = {
    if (st == S_MIASMA) {
      // The miasma rolls out over the ground as a fog round everyone's feet, a few clouds of it rising, and a skull of
      // it laughing up out of the middle and coming apart
      shock(0f, 0.65f, 5f, MIASMA)
      Matter.dust(9, 0f, 1f, 0.1f, 0.82f, 26f, MIASMA_FOG, 0.7f, 1, flat = 0.5f, inkA = 0.3f)
      smoke(3, 0.15f, 1f, 0.3f, 56f, 8f, 14f, MIASMA, 0.6f, 2, lift = 14f)
      if (layer == AIR) {
        val sp = seg(T, 0.06f, 0.88f)
        if (sp > 0f && sp < 1f) {
          val sz = 19f * k * (0.6f + 0.5f * popBack(Math.min(1f, sp * 3f))) * (1f - 0.3f * smooth(seg(sp, 0.6f, 1f)))
          val jaw = Math.abs(sinf(MS * 0.016f)) * Math.min(1f, sp * 4f)
          skull(cx, cy - (24f + 44f * easeOut(sp)) * k, sz, jaw, life(sp, 0.12f, 0.62f))
        }
      }
      Matter.bubbles(5, 0.1f, 0.9f, 0.6f, 30f, 2.4f, MIASMA, 3)
    } else {
      // S_VENOM_CLOUD: the Hydra's swamp gas lying low over the ground, its heads of gas rising out of it, violet
      // bubbles of the thicker gas welling up and popping
      shock(0f, 0.6f, 4.4f, SWAMP)
      Matter.dust(9, 0f, 1f, 0.1f, 0.72f, 22f, SWAMP, 0.85f, 1, flat = 0.5f, inkA = 0.5f)
      hydraHeads(3)
      Matter.bubbles(5, 0.08f, 0.9f, 0.5f, 26f, 2.8f, SWIRL, 2)
      Matter.drops(5, 0.02f, 0.6f, 0.7f, 22f, 2.4f, SWAMP, 3, tailK = 0.6f)
    }
  }
}
