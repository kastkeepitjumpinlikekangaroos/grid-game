package com.gridgame.client.render.blasts

import GLBlastRenderers._
import BlastKit._
import Pieces.glints
import Toon.{pal, flashStar, shock, chunks, popBack, K_CHIP, K_BLOCK, INK, SHADE, BODY, LIGHT, HOT}

/** Stone: Medusa's gaze (her eye opening over the blast, a wave of stone rolling out over the ground and leaving it
  * grey and cracked, chips of it flung); and the generic blast. */
private[blasts] object Stone {
  // Medusa's stone, the ground it leaves, her eye's gold and her lids' green (her gaze's eye, agent 15's)
  private val STONE = pal(0x15151A, 0x6A6A70, 0x9C9CA2, 0xD4D4D8, 0xF4F4F6)
  private val FLOOR = pal(0x15151A, 0x7C7A80, 0x9A989C, 0xBEBCC0, 0xE4E2E6)
  private val GAZE = pal(0x2A1A04, 0xE08A14, 0xFFD133, 0xFFF0A0, 0xFFFFFF)
  private val LIDS = pal(0x0A1E0C, 0x2E6A34, 0x4E9A50, 0x9CD88A, 0xE0FFD0)

  /** Medusa's eye opening over the blast: an almond between green lids, its white cream, a gold iris with a black slit,
    * a glint, inked; `open` how far open (0 shut, a line). */
  private def gorgonEye(x: Float, y: Float, w: Float, h0: Float, open: Float, a: Float): Unit = {
    if (a <= 0.02f) return
    val h = Math.max(0.8f, h0 * open)
    val n = 6
    var pass = 0
    while (pass < 3) {
      val grow = if (pass == 0) 2.6f else if (pass == 1) 1.4f else 0f
      val hh = if (pass == 1) h + 2.6f else h
      var i = 0
      while (i < n) {
        val u = i.toFloat / (n - 1)
        Matter.colL(i) = x - w - grow + 2f * (w + grow) * u; Matter.colY(i) = y - (hh + grow) * sinf(u * PI)
        i += 1
      }
      i = 1
      while (i < n - 1) {
        val u = 1f - i.toFloat / (n - 1)
        Matter.colL(n + i - 1) = x - w - grow + 2f * (w + grow) * u; Matter.colY(n + i - 1) = y + (hh + grow) * 0.85f * sinf(u * PI)
        i += 1
      }
      (pass: @scala.annotation.switch) match {
        case 0 => sb.fillPolygon(Matter.colL, Matter.colY, 2 * n - 2, LIDS(INK), LIDS(INK + 1), LIDS(INK + 2), 0.95f * a)
        case 1 => sb.fillPolygon(Matter.colL, Matter.colY, 2 * n - 2, LIDS(BODY), LIDS(BODY + 1), LIDS(BODY + 2), a)
        case _ => sb.fillPolygon(Matter.colL, Matter.colY, 2 * n - 2, 1f, 0.97f, 0.86f, a)
      }
      pass += 1
    }
    if (open < 0.15f) return
    val ir = Math.min(h * 0.95f, w * 0.48f)
    sb.fillOval(x, y, ir + 1f, ir + 1f, GAZE(INK), GAZE(INK + 1), GAZE(INK + 2), a, 14)
    sb.fillOval(x, y, ir, ir, GAZE(SHADE), GAZE(SHADE + 1), GAZE(SHADE + 2), a, 14)
    sb.fillOval(x - ir * 0.1f, y - ir * 0.12f, ir * 0.78f, ir * 0.74f, GAZE(BODY), GAZE(BODY + 1), GAZE(BODY + 2), a, 14)
    Matter.colL(0) = x; Matter.colY(0) = y - ir * 0.92f
    Matter.colL(1) = x + ir * 0.22f; Matter.colY(1) = y
    Matter.colL(2) = x; Matter.colY(2) = y + ir * 0.92f
    Matter.colL(3) = x - ir * 0.22f; Matter.colY(3) = y
    sb.fillPolygon(Matter.colL, Matter.colY, 4, 0.04f, 0.03f, 0.02f, a)
    sb.fillOval(x - ir * 0.4f, y - ir * 0.4f, ir * 0.2f, ir * 0.16f, 1f, 1f, 1f, 0.95f * a, 8)
  }

  private[blasts] def petrify(): Unit = {
    // A wave of stone rolls out over the ground, leaving it grey and cracked; her eye opens over it, glaring, and
    // closes; chips of stone flung up off the wave
    val wp = seg(T, 0.08f, 0.45f)
    Matter.splat(0.7f, easeOut3(wp), 1, FLOOR, 0.8f * Math.min(1f, wp * 3f) * tail(T, 0.62f), drops = 0, glint = false, inkA = 0.55f,
      maxPts = 16)
    shock(0.08f, 0.6f, 12f, STONE, hit = 0.6f)
    Matter.cracks(5, 0.82f, 0.12f, 0.42f, 3.2f, STONE, 0.85f, sd = 1)
    if (layer == AIR) {
      val ep = seg(T, 0f, 0.66f)
      if (ep < 1f) {
        val open = popBack(seg(ep, 0.02f, 0.2f)) * (1f - smooth(seg(ep, 0.74f, 1f)))
        flashGaze(ep)
        gorgonEye(cx, cy - 36f * k, 24f * k, 13f * k, open, Math.min(1f, ep * 12f) * (1f - smooth(seg(ep, 0.9f, 1f))))
      }
    }
    chunks(K_CHIP, 6, 0.1f, 0.85f, 0.95f, 30f, 3.4f, STONE, 1, shadow = false)
    chunks(K_BLOCK, 2, 0.14f, 0.85f, 0.8f, 36f, 3.8f, STONE, 2)
    glints(4, 0.05f, 0.6f, 0.5f, 30f, 9f, 1f, 0.85f, 0.3f, 0.9f)
  }

  /** The gaze's flash as her eye opens: a burst of her gold behind it. */
  private def flashGaze(ep: Float): Unit = {
    val u = seg(ep, 0.06f, 0.3f)
    if (u <= 0f || u >= 1f) return
    Matter.burstG(cx, cy - 36f * k, 30f * k * popBack(Math.min(1f, u * 3f)), 0.72f, 9, 0.45f, hash(seed, 7) * 0.5f, seed + 7,
      2f * k, GAZE, 0.85f * (1f - smooth(seg(u, 0.4f, 1f))))
  }

  // The generic blast's palette, made from the thrower's colour as it is drawn (a type with no blast of its own)
  private val GENERIC = new Array[Float](15)

  /** A blast with no style of its own: a flash, a ring racing out and a scorch, in the thrower's colour. */
  private[blasts] def generic(): Unit = {
    var j = 0
    while (j < 3) {
      val c = if (j == 0) pcR else if (j == 1) pcG else pcB
      GENERIC(INK + j) = c * 0.18f
      GENERIC(SHADE + j) = c * 0.6f
      GENERIC(BODY + j) = c
      GENERIC(LIGHT + j) = lit(c)
      GENERIC(HOT + j) = 1f
      j += 1
    }
    flashStar(0.07f, 0.26f, 9, GENERIC, lift = 0.08f)
    Toon.soot(0.5f, 7, pcR * 0.3f, pcG * 0.3f, pcB * 0.3f, 0.4f)
    shock(0f, 0.5f, 6f, GENERIC)
    Toon.sparks(8, 0f, 0.4f, 0.9f, 16f, 10f, 2f, GENERIC, 1)
  }
}
