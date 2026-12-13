package com.gridgame.client.render
package world

import com.gridgame.common.model._

import org.lwjgl.opengl.GL11._

import com.gridgame.client.gl.{GLTexture, RenderQuality, ShapeBatch, TextureRegion}

/**
 * The sky, sea, city, desert, space, snowfield, volcano, night, the Hollow's dusk, the Tangle's jungle, the Aerie's sea of
 * cloud, the Shogunate's spring or a building's dark behind the map,
 * by the background the frame is under (its row of Backgrounds, by its id: a new background is a
 * method here and its case in `renderBackground`). It
 * only shows past the edge of the map, so it is drawn into a cached target of its own, redrawn every
 * few frames while it shows, and blitted behind the ground.
 */
private[render] final class BackgroundPainter(ctx: RenderContext) {
  import ctx._

  // Background FBO cache — re-render every N frames to amortize procedural generation cost
  private var bgCacheFBO: GLTexture = _
  private var bgCacheRegion: TextureRegion = _
  private var bgCacheValid = false
  private var bgCacheTick = 0
  private var bgCacheType: Byte = -1
  // The view it was drawn for, in world units: the window over the camera's zoom
  private var bgCacheCanvasW = 0.0
  private var bgCacheCanvasH = 0.0

  // Pre-allocated polygon scratch shared by the status-effect / buff renderers
  private val _fxXs = new Array[Float](8)
  private val _fxYs = new Array[Float](8)

  // Pre-allocated arrays for dune/wave background layers (avoids per-call allocation): a ribbon of
  // the ridge's 61 points left to right, then the bottom of the screen right to left
  private val _bgPolyXs = new Array[Float](122)
  private val _bgPolyYs = new Array[Float](122)

  private def hash(seed: Int): Double = {
    val x = Math.sin(seed.toDouble * 127.1 + 311.7) * 43758.5453
    x - x.floor
  }

  // Each background's painter, by its id (Backgrounds.all: its place there)
  private def renderBackground(): Unit = {
    (bgType: @scala.annotation.switch) match {
      case 0 => drawSkyBg()
      case 1 => drawCityscapeBg()
      case 2 => drawSpaceBg()
      case 3 => drawDesertBg()
      case 4 => drawOceanBg()
      case 5 => drawSnowBg()
      case 6 => drawSeaBg()
      case 7 => drawVolcanoBg()
      case 8 => drawNightBg()
      case 9 => drawIndoorsBg()
      case 10 => drawDuskBg()
      case 11 => drawJungleBg()
      case 12 => drawCloudsBg()
      case 13 => drawBlossomBg()
      case 14 => drawArcaneBg()
      case 15 => drawCarnivalBg()
      case 16 => drawIronpeaksBg()
      case 17 => drawReefBg()
      case _ => drawSkyBg()
    }
  }

  /** Behind a building's inside (design/mmo.md, *Buildings*), which is a room cut away from the town
    * round it: nothing, a warm dark deepening toward the foot of the screen, so the lamplit room stands
    * in it as on a stage and nothing past its walls is taken for somewhere to go. */
  private def drawIndoorsBg(): Unit = {
    val w = canvasW.toFloat; val h = canvasH.toFloat
    verticalGradient(0f, h, w, 0.085f, 0.060f, 0.045f, 0.030f, 0.020f, 0.018f)
    // the room's own warmth on the dark round it, a little above the middle where the room stands
    shapeBatch.setAdditiveBlend(true)
    shapeBatch.fillOvalSoft(w * 0.5f, h * 0.45f, w * 0.55f, h * 0.5f, 0.22f, 0.12f, 0.05f, 0.30f, 0f, 40)
    shapeBatch.setAdditiveBlend(false)
  }

  // Ridges of hills for the bright backgrounds, as a ribbon: the ridge left to right, then the
  // bottom of the screen right to left (ShapeBatch.fillRibbon). A heightfield polygon fanned from
  // one corner (fillPolygon) mis-triangulates wherever a slope faces away from that corner.
  private val HILL_PTS = 41
  private val _hillXs = new Array[Float](HILL_PTS * 2)
  private val _hillYs = new Array[Float](HILL_PTS * 2)

  /** A vertical gradient over the whole screen, in one quad the GPU interpolates. It was drawn as
    * fourteen flat bands, and the steps between them showed as stripes across the sky. */
  private def skyGradient(w: Float, h: Float, r0: Float, g0: Float, b0: Float, r1: Float, g1: Float, b1: Float): Unit =
    verticalGradient(0f, h, w, r0, g0, b0, r1, g1, b1)

  private def verticalGradient(y0: Float, y1: Float, w: Float,
                               r0: Float, g0: Float, b0: Float, r1: Float, g1: Float, b1: Float): Unit =
    shapeBatch.fillRectGradient(0f, y0, w, y1 - y0, r0, g0, b0, 1f, r0, g0, b0, 1f, r1, g1, b1, 1f, r1, g1, b1, 1f)

  /** Height of a ridge at point i of HILL_PTS: round humps, as MapleStory draws its hills. */
  private def ridgeY(i: Int, baseY: Float, amp: Float, seed: Int, sharp: Boolean): Float = {
    val a = i * 0.34 + seed * 1.7
    val hump = if (sharp) Math.abs(Math.sin(a)) * 0.7 + Math.abs(Math.sin(a * 2.3 + 1.1)) * 0.3
               else 0.55 + 0.3 * Math.sin(a) + 0.15 * Math.sin(a * 2.7 + seed)
    (baseY - amp * hump).toFloat
  }

  /** One ridge of hills across the screen, with an outline along its top. `lift` raises the
    * outline pass above the fill, 0 for none. */
  private def drawHills(w: Float, h: Float, yFrac: Float, ampFrac: Float, parallax: Float, seed: Int,
                        r: Float, g: Float, b: Float, lr: Float, lg: Float, lb: Float, lift: Float,
                        sharp: Boolean = false): Unit = {
    val step = (w + 80f) / (HILL_PTS - 1)
    val shift = ((parallax % step) + step) % step
    val baseY = h * yFrac; val amp = h * ampFrac
    val first = Math.floor(parallax / step).toInt
    var pass = if (lift > 0f) 0 else 1
    while (pass < 2) {
      val up = if (pass == 0) lift else 0f
      var i = 0
      while (i < HILL_PTS) {
        _hillXs(i) = -40f + i * step - shift
        _hillYs(i) = ridgeY(i + first, baseY, amp, seed, sharp) - up
        _hillXs(HILL_PTS * 2 - 1 - i) = _hillXs(i)
        _hillYs(HILL_PTS * 2 - 1 - i) = h + 4f
        i += 1
      }
      if (pass == 0) shapeBatch.fillRibbon(_hillXs, _hillYs, HILL_PTS * 2, lr, lg, lb, 1f)
      else shapeBatch.fillRibbon(_hillXs, _hillYs, HILL_PTS * 2, r, g, b, 1f)
      pass += 1
    }
  }

  /** A fat round tree standing on ridge point i, for the hills behind the meadow. */
  private def drawHillTree(w: Float, h: Float, yFrac: Float, ampFrac: Float, parallax: Float, seed: Int,
                           every: Int, size: Float): Unit = {
    val step = (w + 80f) / (HILL_PTS - 1)
    val shift = ((parallax % step) + step) % step
    val first = Math.floor(parallax / step).toInt
    var i = 1
    while (i < HILL_PTS - 1) {
      if (((i + first) % every + every) % every == 0) {
        val x = -40f + i * step - shift
        val y = ridgeY(i + first, h * yFrac, h * ampFrac, seed, sharp = false) + size * 0.4f
        shapeBatch.fillRect(x - size * 0.12f, y - size * 0.9f, size * 0.24f, size * 0.9f, 0.45f, 0.30f, 0.20f, 1f)
        shapeBatch.fillOval(x, y - size * 1.25f, size * 0.78f, size * 0.7f, 0.22f, 0.45f, 0.26f, 1f, 16)
        shapeBatch.fillOval(x, y - size * 1.25f, size * 0.68f, size * 0.6f, 0.38f, 0.70f, 0.34f, 1f, 16)
        shapeBatch.fillOval(x - size * 0.16f, y - size * 1.42f, size * 0.36f, size * 0.3f, 0.50f, 0.80f, 0.42f, 1f, 12)
      }
      i += 1
    }
  }

  /** A pine standing on ridge point i, for the hills behind the snowfield: three tiers, snow on each. */
  private def drawHillPine(w: Float, h: Float, yFrac: Float, ampFrac: Float, parallax: Float, seed: Int,
                           every: Int, size: Float): Unit = {
    val step = (w + 80f) / (HILL_PTS - 1)
    val shift = ((parallax % step) + step) % step
    val first = Math.floor(parallax / step).toInt
    var i = 1
    while (i < HILL_PTS - 1) {
      if (((i + first) % every + every) % every == 0) {
        val x = -40f + i * step - shift
        val y = ridgeY(i + first, h * yFrac, h * ampFrac, seed, sharp = false) + size * 0.3f
        var k = 0
        while (k < 3) {
          val base = y - k * size * 0.55f
          val half = size * (0.62f - k * 0.14f)
          _fxXs(0) = x;        _fxYs(0) = base - size * 0.8f
          _fxXs(1) = x + half; _fxYs(1) = base
          _fxXs(2) = x - half; _fxYs(2) = base
          shapeBatch.fillPolygon(_fxXs, _fxYs, 3, 0.30f, 0.50f, 0.55f, 1f)
          _fxXs(1) = x + half * 0.45f; _fxYs(1) = base - size * 0.45f
          _fxXs(2) = x - half * 0.45f; _fxYs(2) = base - size * 0.45f
          shapeBatch.fillPolygon(_fxXs, _fxYs, 3, 0.93f, 0.96f, 1f, 1f)
          k += 1
        }
      }
      i += 1
    }
  }

  // A cloud's lobes: offset from its centre and radius, in multiples of its size
  private val CLOUD_LOBES = 5
  private val _cloudOX = Array(-0.95f, -0.38f, 0.30f, 0.92f, 0.0f)
  private val _cloudOY = Array(0.12f, -0.22f, -0.30f, 0.08f, 0.18f)
  private val _cloudR = Array(0.52f, 0.72f, 0.68f, 0.50f, 0.80f)

  /** A MapleStory cloud: fat round lobes, a pale shade on its underside, a blue outline. */
  private def drawCelCloud(cx: Float, cy: Float, s: Float, lr: Float, lg: Float, lb: Float,
                           sr: Float, sg: Float, sb: Float, br: Float, bg: Float, bb: Float): Unit = {
    var pass = 0
    while (pass < 3) {
      var k = 0
      while (k < CLOUD_LOBES) {
        val x = cx + _cloudOX(k) * s; val y = cy + _cloudOY(k) * s; val rr = _cloudR(k) * s
        pass match {
          case 0 => shapeBatch.fillOval(x, y, rr + 1.6f, rr * 0.82f + 1.6f, lr, lg, lb, 1f, 20)
          case 1 => shapeBatch.fillOval(x, y, rr, rr * 0.82f, sr, sg, sb, 1f, 20)
          case _ => shapeBatch.fillOval(x - rr * 0.1f, y - rr * 0.16f, rr * 0.9f, rr * 0.74f, br, bg, bb, 1f, 20)
        }
        k += 1
      }
      pass += 1
    }
  }

  /** Clouds drifting across a band of the sky, `count` of them, wrapping round the screen. */
  private def drawCloudBand(w: Float, h: Float, yFrac: Float, speed: Float, parallax: Float, scale: Float,
                            count: Int, seed: Int, snowy: Boolean): Unit = {
    val span = w + 240f
    var i = 0
    while (i < count) {
      val baseX = hash(seed + i * 17).toFloat * span
      val x = (((baseX + animationTick * speed + parallax) % span) + span) % span - 120f
      val y = h * yFrac + (hash(seed + i * 17 + 5).toFloat - 0.5f) * h * 0.12f
      val s = scale * (0.75f + hash(seed + i * 17 + 9).toFloat * 0.5f)
      if (snowy) drawCelCloud(x, y, s, 0.62f, 0.68f, 0.84f, 0.86f, 0.89f, 0.96f, 0.97f, 0.98f, 1f)
      else drawCelCloud(x, y, s, 0.50f, 0.68f, 0.92f, 0.82f, 0.90f, 1f, 1f, 1f, 1f)
      i += 1
    }
  }

  /** MapleStory's sky: bright blue paling toward the horizon, fat outlined clouds, and rolling
    * green hills with round trees on them. Behind the Meadow, and any map that names no background. */
  private def drawSkyBg(): Unit = {
    val w = canvasW.toFloat; val h = canvasH.toFloat
    skyGradient(w, h, 0.38f, 0.68f, 1f, 0.80f, 0.93f, 1f)
    val px = (camOffX * 0.02).toFloat
    drawCloudBand(w, h, 0.16f, 0.05f, px * 0.3f, 26f, 4, 311, snowy = false)
    // a far range, blue with distance, then nearer green hills with trees along them
    drawHills(w, h, 0.64f, 0.10f, px * 0.5f, 7, 0.60f, 0.78f, 0.90f, 0f, 0f, 0f, 0f, sharp = true)
    drawHillTree(w, h, 0.76f, 0.06f, px, 3, 4, 11f)
    drawHills(w, h, 0.76f, 0.06f, px, 3, 0.52f, 0.80f, 0.42f, 0.30f, 0.56f, 0.30f, 1.5f)
    drawHills(w, h, 0.88f, 0.05f, px * 1.6f, 13, 0.46f, 0.74f, 0.36f, 0.27f, 0.50f, 0.26f, 1.5f)
    drawCloudBand(w, h, 0.34f, 0.11f, px * 0.6f, 20f, 3, 733, snowy = false)
  }

  /** Open sea to a far horizon under MapleStory's sky, with a couple of islands on it, for the
    * Lagoon: its sea runs to the edge of the world, and the sky's green hills beyond that read as
    * the sea stopping at a field. The water below the horizon matches the deep water tiles. */
  private def drawSeaBg(): Unit = {
    val w = canvasW.toFloat; val h = canvasH.toFloat
    val horizon = h * 0.36f
    // sky, down to the horizon
    verticalGradient(0f, horizon, w, 0.38f, 0.68f, 1f, 0.82f, 0.93f, 1f)
    var i = 0
    val px = (camOffX * 0.02).toFloat
    drawCloudBand(w, h, 0.12f, 0.05f, px * 0.3f, 22f, 4, 919, snowy = false)
    // sea, pale at the horizon and deepening toward the viewer
    verticalGradient(horizon, h, w, 0.48f, 0.76f, 0.94f, 0.18f, 0.50f, 0.84f)
    // two islands on the horizon: a green hump with a palm on it
    var k = 0
    while (k < 2) {
      val span = w + 400f
      val ix = (((hash(907 + k * 31).toFloat * span + px * 0.4f) % span) + span) % span - 200f
      val iw = 46f + k * 30f
      shapeBatch.fillOval(ix, horizon + 1f, iw + 1.5f, 11f + k * 4f + 1.5f, 0.28f, 0.52f, 0.30f, 1f, 24)
      shapeBatch.fillOval(ix, horizon + 1f, iw, 11f + k * 4f, 0.46f, 0.76f, 0.38f, 1f, 24)
      shapeBatch.fillRect(ix - iw - 2f, horizon, iw * 2f + 4f, 16f, 0.46f, 0.74f, 0.92f, 1f)
      shapeBatch.fillOval(ix, horizon + 1.5f, iw, 3f, 0.95f, 0.90f, 0.72f, 1f, 20)
      shapeBatch.strokeLine(ix + 4f, horizon - 9f - k * 3f, ix + 8f, horizon - 22f - k * 3f, 1.6f, 0.52f, 0.36f, 0.24f, 1f)
      shapeBatch.fillOval(ix + 8f, horizon - 23f - k * 3f, 7f, 3f, 0.30f, 0.62f, 0.32f, 1f, 12)
      k += 1
    }
    // light on the water: short strokes drifting along, thicker toward the viewer
    i = 0
    while (i < 36) {
      val t = hash(1301 + i * 7).toFloat
      val y = horizon + 6f + (h - horizon - 6f) * t * t
      val len = 5f + t * 14f
      val span = w + 60f
      val x = (((hash(1302 + i * 7).toFloat * span + animationTick * (0.05f + t * 0.12f) + px * (0.5f + t)) % span) + span) % span - 30f
      val a = 0.35f + 0.35f * Math.sin(animationTick * 0.03 + i).toFloat
      shapeBatch.strokeLine(x, y, x + len, y, 1f + t * 1.4f, 0.85f, 0.95f, 1f, a)
      i += 1
    }
  }

  /** A winter sky over snowy hills with firs on them, for the Snowglobe. Snow falls in front of
    * the world as well (spawnSnowParticle). */
  private def drawSnowBg(): Unit = {
    val w = canvasW.toFloat; val h = canvasH.toFloat
    skyGradient(w, h, 0.58f, 0.70f, 0.93f, 0.90f, 0.94f, 1f)
    val px = (camOffX * 0.02).toFloat
    drawCloudBand(w, h, 0.18f, 0.04f, px * 0.3f, 24f, 4, 511, snowy = true)
    drawHills(w, h, 0.62f, 0.14f, px * 0.5f, 5, 0.80f, 0.86f, 0.97f, 0.62f, 0.70f, 0.88f, 1.2f, sharp = true)
    drawHillPine(w, h, 0.76f, 0.06f, px, 9, 3, 13f)
    drawHills(w, h, 0.76f, 0.06f, px, 9, 0.95f, 0.97f, 1f, 0.66f, 0.74f, 0.90f, 1.5f)
    drawHills(w, h, 0.88f, 0.05f, px * 1.6f, 17, 0.90f, 0.93f, 0.99f, 0.64f, 0.72f, 0.88f, 1.5f)
  }

  /** The city by night (the Metropolis's sky, plans/mmo-zones-6-metropolis.md): a violet night, the city's light on
    * the cloud along the horizon, two ranks of towers with their windows lit, a neon sign down a third of the far ones
    * in the city's four signs' colours and a red beacon on some roofs, and a haze of rain at its foot. */
  private def drawCityscapeBg(): Unit = {
    val w = canvasW.toFloat; val h = canvasH.toFloat
    // Dark gradient sky
    verticalGradient(0f, h, w, 0.05f, 0.02f, 0.15f, 0.13f, 0.07f, 0.10f)
    var i = 0
    // Horizon glow, a band of the signs' magenta low in it
    shapeBatch.fillRect(0, h * 0.55f, w, h * 0.15f, 0.2f, 0.08f, 0.3f, 0.3f)
    shapeBatch.fillRect(0, h * 0.5f, w, h * 0.1f, 0.3f, 0.1f, 0.4f, 0.15f)
    shapeBatch.fillRect(0, h * 0.6f, w, h * 0.07f, 0.55f, 0.12f, 0.45f, 0.12f)

    val px = (camOffX * 0.02).toFloat
    // Buildings
    i = 0
    while (i < 30) {
      val bx = ((hash(i * 7).toFloat * (w + 200) - 100 + px * 0.5f) % (w + 200)) - 100
      val bw = 25 + hash(i * 7 + 1).toFloat * 45
      val bh = h * (0.12f + hash(i * 7 + 2).toFloat * 0.30f)
      val by = h - bh
      shapeBatch.fillRect(bx, by, bw, bh, 0.08f, 0.06f, 0.16f, 0.85f)
      // Windows
      var wy = by + 5
      var windowIdx = 0
      while (wy < h - 8) {
        var wx = bx + 4
        while (wx < bx + bw - 5) {
          val windowSeed = i * 1000 + windowIdx
          val isLit = hash(windowSeed) > 0.4
          if (isLit) {
            val flicker = if (hash(windowSeed + 500) > 0.7)
              (0.6 + 0.4 * Math.sin(animationTick * 0.05 + hash(windowSeed + 300) * 20)).toFloat
            else 1f
            val warmth = hash(windowSeed + 100)
            var wr = 0f; var wg = 0f; var wb = 0f
            if (warmth < 0.6) { wr = 1f; wg = 0.85f; wb = 0.3f }
            else if (warmth < 0.85) { wr = 0.8f; wg = 0.85f; wb = 1f }
            else if (hash(windowSeed + 200) < 0.5) { wr = 0f; wg = 0.9f; wb = 1f }
            else { wr = 1f; wg = 0.2f; wb = 0.8f }
            shapeBatch.fillRect(wx, wy, 3f, 4f, wr, wg, wb, 0.7f * flicker)
          }
          wx += 7
          windowIdx += 1
        }
        wy += 8
      }
      // a neon sign down a third of them, in one of the city's four signs' colours, glowing; a beacon on some roofs
      if (hash(i * 7 + 3) < 0.34) {
        val c = (hash(i * 7 + 4) * 4).toInt
        var sr = 1f; var sg = 0.25f; var sb = 0.64f
        if (c == 1) { sr = 0.15f; sg = 0.88f; sb = 0.94f }
        else if (c == 2) { sr = 1f; sg = 0.7f; sb = 0.28f }
        else if (c >= 3) { sr = 0.57f; sg = 0.91f; sb = 0.28f }
        val sx = bx + (if (hash(i * 7 + 5) < 0.5) 2f else bw - 6f)
        val sy = by + bh * 0.12f
        val sh = bh * 0.34f
        shapeBatch.fillRect(sx - 3f, sy - 3f, 10f, sh + 6f, sr, sg, sb, 0.16f)
        shapeBatch.fillRect(sx, sy, 4f, sh, sr, sg, sb, 0.9f)
      }
      if (hash(i * 7 + 6) < 0.3) shapeBatch.fillRect(bx + bw * 0.5f - 1.5f, by - 3f, 3f, 3f, 1f, 0.22f, 0.2f, 0.9f)
      i += 1
    }
    // Near buildings
    i = 0
    while (i < 10) {
      val bx = ((hash(i * 13 + 200).toFloat * (w + 300) - 150 + px) % (w + 300)) - 150
      val bw = 50 + hash(i * 13 + 201).toFloat * 60
      val bh = h * (0.08f + hash(i * 13 + 202).toFloat * 0.15f)
      shapeBatch.fillRect(bx, h - bh, bw, bh, 0.03f, 0.02f, 0.06f, 0.95f)
      i += 1
    }
    // Near foreground atmospheric overlay (0.15x parallax, very subtle)
    val nearAlpha = 0.04f
    shapeBatch.fillRect(0, h * 0.85f, w, h * 0.15f, 0.05f, 0.02f, 0.12f, nearAlpha)
    // a haze of rain at its foot, the city's light caught in it
    shapeBatch.fillRect(0, h * 0.72f, w, h * 0.28f, 0.42f, 0.36f, 0.62f, 0.09f)
    shapeBatch.fillRect(0, h * 0.86f, w, h * 0.14f, 0.5f, 0.42f, 0.7f, 0.07f)
  }

  private def drawSpaceBg(): Unit = {
    val w = canvasW.toFloat; val h = canvasH.toFloat
    verticalGradient(0f, h, w, 0.006f, 0.004f, 0.02f, 0.018f, 0.012f, 0.06f)
    var i = 0
    val px = (camOffX * 0.01).toFloat; val py = (camOffY * 0.01).toFloat

    // Nebulae
    drawNebula(w * 0.3f + px * 2, h * 0.35f + py * 2, w * 0.35f, h * 0.3f, 0.4f, 0.1f, 0.6f,
      (0.06 + 0.02 * Math.sin(animationTick * 0.008)).toFloat)
    drawNebula(w * 0.75f + px * 1.5f, h * 0.6f + py * 1.5f, w * 0.25f, h * 0.2f, 0.1f, 0.3f, 0.5f,
      (0.04 + 0.015 * Math.sin(animationTick * 0.01 + 2)).toFloat)

    // Stars with additive blending for glow
    shapeBatch.setAdditiveBlend(true)
    i = 0
    while (i < 120) {
      val sx = ((hash(i * 3).toFloat * w + px * (0.5f + hash(i * 3 + 10).toFloat * 2)) % w)
      val sy = ((hash(i * 3 + 1).toFloat * h + py * (0.5f + hash(i * 3 + 11).toFloat * 2)) % h)
      val baseBrightness = 0.3f + hash(i * 3 + 2).toFloat * 0.7f
      val twinkleSpeed = 0.02f + hash(i * 3 + 5).toFloat * 0.04f
      val twinklePhase = hash(i * 3 + 6).toFloat * Math.PI.toFloat * 2
      val twinkle = (0.5 + 0.5 * Math.sin(animationTick * twinkleSpeed + twinklePhase)).toFloat
      val brightness = baseBrightness * (0.4f + 0.6f * twinkle)
      val colorSeed = hash(i * 3 + 7)
      var sr = 0f; var sg = 0f; var sb = 0f
      if (colorSeed < 0.6) { sr = 1f; sg = 1f; sb = 1f }
      else if (colorSeed < 0.8) { sr = 0.7f; sg = 0.8f; sb = 1f }
      else { sr = 1f; sg = 0.95f; sb = 0.7f }
      val size = 1f + hash(i * 3 + 8).toFloat * 2f
      // Star core — use fillDot for small stars (6 verts vs 60)
      if (size <= 2f) shapeBatch.fillDot(sx, sy, size, sr, sg, sb, brightness)
      else shapeBatch.fillOval(sx, sy, size, size, sr, sg, sb, brightness, 8)
      // Glow halo (additive)
      if (baseBrightness > 0.6f) {
        shapeBatch.fillOvalSoft(sx, sy, size * 3, size * 3, sr, sg, sb, brightness * 0.3f, 0f, 12)
      }
      // Cross glint for bright stars
      if (baseBrightness > 0.8f && twinkle > 0.7f) {
        val glintLen = size * 2.5f * twinkle
        shapeBatch.strokeLine(sx - glintLen, sy, sx + glintLen, sy, 0.5f, sr, sg, sb, brightness * 0.4f)
        shapeBatch.strokeLine(sx, sy - glintLen, sx, sy + glintLen, 0.5f, sr, sg, sb, brightness * 0.4f)
      }
      i += 1
    }
    shapeBatch.setAdditiveBlend(false)

    // Moon
    val moonX = w * 0.8f + px * 3; val moonY = h * 0.2f + py * 3; val moonR = 25f
    shapeBatch.fillOval(moonX, moonY, moonR, moonR, 0.25f, 0.22f, 0.35f, 0.6f)
    shapeBatch.fillOval(moonX + moonR * 0.4f, moonY, moonR, moonR, 0.02f, 0.01f, 0.05f, 0.7f)
  }

  private def drawNebula(cx: Float, cy: Float, rw: Float, rh: Float, nr: Float, ng: Float, nb: Float, alpha: Float): Unit = {
    shapeBatch.setAdditiveBlend(true)
    var i = 5
    while (i >= 1) {
      val t = i.toFloat / 5
      shapeBatch.fillOvalSoft(cx, cy, rw * t * 0.5f, rh * t * 0.5f, nr, ng, nb, alpha * t * 0.6f, 0f, 16)
      i -= 1
    }
    shapeBatch.setAdditiveBlend(false)
  }

  /** Where ridge point i of a row of hills is on the screen (drawHills' own arithmetic), into
    * _ridgeX/_ridgeY; false if it isn't one of the `every`-th. */
  private var _ridgeX = 0f
  private var _ridgeY = 0f
  private def ridgePoint(i: Int, w: Float, h: Float, yFrac: Float, ampFrac: Float, parallax: Float, seed: Int,
                         every: Int, sharp: Boolean): Boolean = {
    val step = (w + 80f) / (HILL_PTS - 1)
    val shift = ((parallax % step) + step) % step
    val first = Math.floor(parallax / step).toInt
    if (((i + first) % every + every) % every != 0) return false
    _ridgeX = -40f + i * step - shift
    _ridgeY = ridgeY(i + first, h * yFrac, h * ampFrac, seed, sharp)
    true
  }

  /** The desert behind the Tomb, the Oasis and the Dunes, drawn as the sky is: a hot blue sky
    * paling to sand at the horizon, a white sun, buttes of red rock and a pair of pyramids far off,
    * and dunes rolling up to the map. (It was an orange dusk with translucent dunes, from before the
    * bright maps; no map used it.) */
  private def drawDesertBg(): Unit = {
    val w = canvasW.toFloat; val h = canvasH.toFloat
    skyGradient(w, h, 0.36f, 0.66f, 0.98f, 0.99f, 0.91f, 0.72f)
    val px = (camOffX * 0.02).toFloat
    // the sun, with a ring of its own light round it
    val sunX = w * 0.74f + px * 0.2f; val sunY = h * 0.17f
    shapeBatch.fillOval(sunX, sunY, 34f, 34f, 1f, 0.96f, 0.78f, 0.45f, 28)
    shapeBatch.fillOval(sunX, sunY, 25f, 25f, 1f, 0.99f, 0.90f, 1f, 28)
    drawCloudBand(w, h, 0.13f, 0.03f, px * 0.3f, 16f, 3, 419, snowy = false)
    // buttes of red rock on the horizon: flat tops, a lit face and a shaded one
    var k = 0
    while (k < 4) {
      val span = w + 360f
      val bx = (((hash(1501 + k * 37).toFloat * span + px * 0.45f) % span) + span) % span - 180f
      val bw = 34f + hash(1502 + k * 37).toFloat * 44f
      val bh = h * (0.10f + hash(1503 + k * 37).toFloat * 0.08f)
      val base = h * 0.70f
      _fxXs(0) = bx - bw * 1.25f; _fxYs(0) = base
      _fxXs(1) = bx - bw;         _fxYs(1) = base - bh
      _fxXs(2) = bx + bw;         _fxYs(2) = base - bh
      _fxXs(3) = bx + bw * 1.25f; _fxYs(3) = base
      shapeBatch.fillPolygon(_fxXs, _fxYs, 4, 0.86f, 0.55f, 0.40f, 1f)
      _fxXs(0) = bx + bw * 0.25f; _fxYs(0) = base
      _fxXs(1) = bx + bw * 0.25f; _fxYs(1) = base - bh
      shapeBatch.fillPolygon(_fxXs, _fxYs, 4, 0.72f, 0.42f, 0.34f, 1f)
      shapeBatch.fillRect(bx - bw, base - bh, bw * 2f, 2.2f, 0.95f, 0.70f, 0.50f, 1f)
      shapeBatch.fillRect(bx - bw * 1.1f, base - bh * 0.55f, bw * 2.2f, 1.6f, 0.66f, 0.38f, 0.32f, 1f)
      k += 1
    }
    // two pyramids, further off than the dunes
    k = 0
    while (k < 2) {
      val span = w + 500f
      val cx = (((hash(1601 + k * 53).toFloat * span + px * 0.6f) % span) + span) % span - 250f
      val half = 52f + k * 26f
      val base = h * 0.73f
      _fxXs(0) = cx - half; _fxYs(0) = base
      _fxXs(1) = cx;        _fxYs(1) = base - half * 0.78f
      _fxXs(2) = cx + half; _fxYs(2) = base
      shapeBatch.fillPolygon(_fxXs, _fxYs, 3, 0.95f, 0.80f, 0.52f, 1f)
      _fxXs(0) = cx + half * 0.3f
      shapeBatch.fillPolygon(_fxXs, _fxYs, 3, 0.80f, 0.62f, 0.40f, 1f)
      k += 1
    }
    drawHills(w, h, 0.74f, 0.06f, px, 21, 0.96f, 0.82f, 0.54f, 0.80f, 0.62f, 0.36f, 1.5f)
    drawHills(w, h, 0.87f, 0.06f, px * 1.6f, 29, 0.93f, 0.76f, 0.46f, 0.78f, 0.58f, 0.32f, 1.5f)
  }

  /** A band of smoke, or of cloud by night: the sky's fat clouds in the dark's colours. */
  private def drawDarkCloudBand(w: Float, h: Float, yFrac: Float, speed: Float, parallax: Float, scale: Float,
                                count: Int, seed: Int, lr: Float, lg: Float, lb: Float, sr: Float, sg: Float,
                                sb: Float, br: Float, bg: Float, bb: Float): Unit = {
    val span = w + 240f
    var i = 0
    while (i < count) {
      val baseX = hash(seed + i * 17).toFloat * span
      val x = (((baseX + animationTick * speed + parallax) % span) + span) % span - 120f
      val y = h * yFrac + (hash(seed + i * 17 + 5).toFloat - 0.5f) * h * 0.12f
      val sc = scale * (0.75f + hash(seed + i * 17 + 9).toFloat * 0.5f)
      drawCelCloud(x, y, sc, lr, lg, lb, sr, sg, sb, br, bg, bb)
      i += 1
    }
  }

  /** The volcano behind the Crucible, the Caldera and the Cinderlands: a sky black with smoke over
    * a horizon that glows, a mountain on it with fire in its mouth and running down its side, and
    * ridges of dark rock up to the map. Embers rise in front of the world as well
    * (spawnEmberParticle). */
  private def drawVolcanoBg(): Unit = {
    val w = canvasW.toFloat; val h = canvasH.toFloat
    skyGradient(w, h, 0.09f, 0.04f, 0.09f, 0.78f, 0.27f, 0.12f)
    val px = (camOffX * 0.02).toFloat
    drawDarkCloudBand(w, h, 0.13f, 0.04f, px * 0.3f, 30f, 5, 613, 0.07f, 0.03f, 0.07f, 0.17f, 0.09f, 0.13f,
      0.26f, 0.14f, 0.17f)
    // a far range, red with the glow behind it
    drawHills(w, h, 0.66f, 0.13f, px * 0.5f, 11, 0.36f, 0.13f, 0.14f, 0f, 0f, 0f, 0f, sharp = true)
    // the mountain: its cone, the fire in its mouth, a river of it down the near slope
    val span = w + 700f
    val mx = (((hash(1701).toFloat * span + px * 0.7f) % span) + span) % span - 350f
    val base = h * 0.78f; val half = 190f; val top = base - 150f
    val glow = (0.75 + 0.25 * Math.sin(animationTick * 0.03)).toFloat
    shapeBatch.setAdditiveBlend(true)
    shapeBatch.fillOvalSoft(mx, top - 8f, 120f, 80f, 1f, 0.42f, 0.10f, 0.30f * glow, 0f, 24)
    shapeBatch.setAdditiveBlend(false)
    _fxXs(0) = mx - half;  _fxYs(0) = base
    _fxXs(1) = mx - 34f;   _fxYs(1) = top
    _fxXs(2) = mx + 34f;   _fxYs(2) = top
    _fxXs(3) = mx + half;  _fxYs(3) = base
    shapeBatch.fillPolygon(_fxXs, _fxYs, 4, 0.20f, 0.08f, 0.12f, 1f)
    _fxXs(0) = mx + 6f; _fxXs(1) = mx + 12f
    shapeBatch.fillPolygon(_fxXs, _fxYs, 4, 0.14f, 0.06f, 0.10f, 1f)
    // (inside its rim: as wide as the cone's top it sat on it like a lid)
    shapeBatch.fillOval(mx, top + 3f, 27f, 3.6f, 1f, 0.62f, 0.16f, 1f, 20)
    shapeBatch.fillOval(mx, top + 2.6f, 17f, 2f, 1f, 0.90f, 0.50f, 1f, 16)
    shapeBatch.strokeLine(mx - 10f, top + 4f, mx - 30f, top + 52f, 5f, 1f, 0.55f, 0.14f, 1f)
    shapeBatch.strokeLine(mx - 30f, top + 52f, mx - 22f, top + 96f, 4f, 1f, 0.50f, 0.12f, 1f)
    shapeBatch.strokeLine(mx - 22f, top + 96f, mx - 46f, base, 3.4f, 0.95f, 0.42f, 0.10f, 1f)
    shapeBatch.strokeLine(mx - 10f, top + 4f, mx - 30f, top + 52f, 1.6f, 1f, 0.88f, 0.46f, 1f)
    // nearer ridges of dark rock, their crests lit from below
    drawHills(w, h, 0.79f, 0.07f, px, 15, 0.15f, 0.07f, 0.11f, 0.62f, 0.22f, 0.10f, 1.4f, sharp = true)
    drawHills(w, h, 0.89f, 0.06f, px * 1.6f, 23, 0.10f, 0.05f, 0.08f, 0.50f, 0.17f, 0.08f, 1.4f)
    // the glow of the lava round the map, up from the foot of the screen
    shapeBatch.setAdditiveBlend(true)
    shapeBatch.fillRectGradient(0f, h * 0.72f, w, h * 0.28f, 1f, 0.36f, 0.08f, 0f, 1f, 0.36f, 0.08f, 0f,
      1f, 0.36f, 0.08f, 0.22f, 1f, 0.36f, 0.08f, 0.22f)
    shapeBatch.setAdditiveBlend(false)
  }

  /** Night over the Crypt, the Graveyard and the Necropolis: a big pale moon in a violet sky, a
    * few stars, clouds crossing them, and hills with crosses and bare trees along their tops. */
  private def drawNightBg(): Unit = {
    val w = canvasW.toFloat; val h = canvasH.toFloat
    skyGradient(w, h, 0.05f, 0.05f, 0.15f, 0.27f, 0.21f, 0.42f)
    val px = (camOffX * 0.02).toFloat
    var i = 0
    while (i < 70) {
      val sx = (((hash(i * 3 + 2000).toFloat * w + px * 0.15f) % w) + w) % w
      val sy = hash(i * 3 + 2001).toFloat * h * 0.55f
      val tw = (0.55 + 0.45 * Math.sin(animationTick * (0.02 + hash(i * 3 + 2002) * 0.03) + i)).toFloat
      val sr = 0.7f + hash(i * 3 + 2003).toFloat * 0.9f
      shapeBatch.fillOval(sx, sy, sr, sr, 0.90f, 0.92f, 1f, 0.35f + 0.5f * tw, 8)
      i += 1
    }
    // the moon, a halo round it, three seas on its face
    val moonX = w * 0.72f + px * 0.2f; val moonY = h * 0.20f; val moonR = 38f
    shapeBatch.setAdditiveBlend(true)
    shapeBatch.fillOvalSoft(moonX, moonY, moonR * 3.2f, moonR * 3.2f, 0.55f, 0.60f, 0.95f, 0.20f, 0f, 28)
    shapeBatch.setAdditiveBlend(false)
    shapeBatch.fillOval(moonX, moonY, moonR + 1.8f, moonR + 1.8f, 0.42f, 0.44f, 0.66f, 1f, 32)
    shapeBatch.fillOval(moonX, moonY, moonR, moonR, 0.84f, 0.86f, 0.80f, 1f, 32)
    shapeBatch.fillOval(moonX - moonR * 0.10f, moonY - moonR * 0.12f, moonR * 0.86f, moonR * 0.84f, 0.96f, 0.96f, 0.86f, 1f, 32)
    shapeBatch.fillOval(moonX - moonR * 0.30f, moonY - moonR * 0.25f, moonR * 0.22f, moonR * 0.18f, 0.84f, 0.85f, 0.78f, 1f, 14)
    shapeBatch.fillOval(moonX + moonR * 0.22f, moonY + moonR * 0.10f, moonR * 0.28f, moonR * 0.22f, 0.84f, 0.85f, 0.78f, 1f, 14)
    shapeBatch.fillOval(moonX - moonR * 0.15f, moonY + moonR * 0.42f, moonR * 0.14f, moonR * 0.11f, 0.84f, 0.85f, 0.78f, 1f, 12)
    drawDarkCloudBand(w, h, 0.20f, 0.05f, px * 0.3f, 24f, 4, 811, 0.08f, 0.08f, 0.20f, 0.16f, 0.16f, 0.33f,
      0.25f, 0.25f, 0.45f)
    // a far range, then the hills the graves are on
    drawHills(w, h, 0.64f, 0.11f, px * 0.5f, 31, 0.16f, 0.14f, 0.31f, 0f, 0f, 0f, 0f, sharp = true)
    i = 1
    while (i < HILL_PTS - 1) {
      if (ridgePoint(i, w, h, 0.77f, 0.06f, px, 37, 3, sharp = false)) {
        val x = _ridgeX; val y = _ridgeY + 3f
        if ((i & 1) == 0) {
          // a cross
          shapeBatch.fillRect(x - 1.6f, y - 17f, 3.2f, 17f, 0.07f, 0.07f, 0.16f, 1f)
          shapeBatch.fillRect(x - 6f, y - 13f, 12f, 3.2f, 0.07f, 0.07f, 0.16f, 1f)
        } else {
          // a bare tree
          shapeBatch.strokeLine(x, y, x + 1f, y - 20f, 3f, 0.07f, 0.07f, 0.16f, 1f)
          shapeBatch.strokeLine(x + 0.6f, y - 11f, x + 10f, y - 22f, 1.8f, 0.07f, 0.07f, 0.16f, 1f)
          shapeBatch.strokeLine(x + 1f, y - 16f, x - 9f, y - 27f, 1.8f, 0.07f, 0.07f, 0.16f, 1f)
          shapeBatch.strokeLine(x + 1f, y - 20f, x + 4f, y - 31f, 1.4f, 0.07f, 0.07f, 0.16f, 1f)
          shapeBatch.strokeLine(x - 4f, y - 21.5f, x - 5f, y - 30f, 1.2f, 0.07f, 0.07f, 0.16f, 1f)
        }
      }
      i += 1
    }
    drawHills(w, h, 0.77f, 0.06f, px, 37, 0.10f, 0.11f, 0.23f, 0.30f, 0.30f, 0.52f, 1.3f)
    drawHills(w, h, 0.89f, 0.05f, px * 1.6f, 43, 0.07f, 0.08f, 0.17f, 0.24f, 0.24f, 0.44f, 1.3f)
    // mist lying in the hollows
    shapeBatch.fillRectGradient(0f, h * 0.70f, w, h * 0.30f, 0.62f, 0.68f, 0.90f, 0f, 0.62f, 0.68f, 0.90f, 0f,
      0.62f, 0.68f, 0.90f, 0.16f, 0.62f, 0.68f, 0.90f, 0.16f)
  }

  /** The Hollow's endless autumn dusk (plans/mmo-zones-2-hollow.md): deep violet overhead through rose
    * to a band of orange at the horizon, a few stars in the violet, a harvest moon big and low and the
    * colour of a candle, and three ranks of hills near black against it, the far one with a castle's
    * outline on it, two windows lit, the nearest with bare trees along it. Nothing in it moves (the
    * sun went behind the hills and stayed there): only its leaves fall, which are the weather. */
  private def drawDuskBg(): Unit = {
    val w = canvasW.toFloat; val h = canvasH.toFloat
    verticalGradient(0f, h * 0.40f, w, 0.16f, 0.09f, 0.28f, 0.52f, 0.24f, 0.40f)
    verticalGradient(h * 0.40f, h * 0.62f, w, 0.52f, 0.24f, 0.40f, 0.96f, 0.56f, 0.28f)
    verticalGradient(h * 0.62f, h, w, 0.96f, 0.56f, 0.28f, 0.40f, 0.18f, 0.16f)
    val px = (camOffX * 0.02).toFloat
    // a few stars in the violet, still
    var i = 0
    while (i < 26) {
      val sx = (((hash(i * 3 + 4100).toFloat * w + px * 0.15f) % w) + w) % w
      val sy = hash(i * 3 + 4101).toFloat * h * 0.30f
      val sr = 0.6f + hash(i * 3 + 4103).toFloat * 0.8f
      shapeBatch.fillOval(sx, sy, sr, sr, 1f, 0.92f, 0.86f, 0.35f + hash(i * 3 + 4102).toFloat * 0.35f, 8)
      i += 1
    }
    // the harvest moon, low and big, a candle's colour, its glow over the horizon's band
    val moonX = w * 0.30f + px * 0.2f; val moonY = h * 0.50f; val moonR = 56f
    shapeBatch.setAdditiveBlend(true)
    shapeBatch.fillOvalSoft(moonX, moonY, moonR * 3.4f, moonR * 2.6f, 0.60f, 0.34f, 0.12f, 0.22f, 0f, 32)
    shapeBatch.setAdditiveBlend(false)
    shapeBatch.fillOval(moonX, moonY, moonR + 2f, moonR + 2f, 0.80f, 0.46f, 0.26f, 1f, 36)
    shapeBatch.fillOval(moonX, moonY, moonR, moonR, 1f, 0.80f, 0.46f, 1f, 36)
    shapeBatch.fillOval(moonX - moonR * 0.10f, moonY - moonR * 0.12f, moonR * 0.86f, moonR * 0.84f, 1f, 0.87f, 0.58f, 1f, 36)
    shapeBatch.fillOval(moonX - moonR * 0.32f, moonY - moonR * 0.22f, moonR * 0.24f, moonR * 0.19f, 0.95f, 0.76f, 0.46f, 1f, 14)
    shapeBatch.fillOval(moonX + moonR * 0.26f, moonY + moonR * 0.14f, moonR * 0.30f, moonR * 0.22f, 0.95f, 0.76f, 0.46f, 1f, 14)
    shapeBatch.fillOval(moonX - moonR * 0.06f, moonY + moonR * 0.46f, moonR * 0.15f, moonR * 0.11f, 0.95f, 0.76f, 0.46f, 1f, 12)
    // the far rank, its rim lit by the last of the sunset, and the castle on it
    drawHills(w, h, 0.66f, 0.11f, px * 0.5f, 61, 0.15f, 0.08f, 0.19f, 0.46f, 0.20f, 0.26f, 1.6f, sharp = true)
    i = 1
    while (i < HILL_PTS - 1) {
      if (ridgePoint(i, w, h, 0.66f, 0.11f, px * 0.5f, 61, 23, sharp = true)) drawDuskCastle(_ridgeX, _ridgeY + 6f)
      i += 1
    }
    // the middle rank, then the near one with its bare trees
    drawHills(w, h, 0.78f, 0.06f, px, 67, 0.10f, 0.055f, 0.13f, 0.30f, 0.13f, 0.20f, 1.4f)
    i = 1
    while (i < HILL_PTS - 1) {
      if (ridgePoint(i, w, h, 0.89f, 0.05f, px * 1.6f, 71, 2, sharp = false)) {
        val x = _ridgeX; val y = _ridgeY + 3f
        val k = 0.8f + hash(i * 7 + 4200).toFloat * 0.5f
        val f = if ((i & 2) == 0) 1f else -1f
        shapeBatch.strokeLine(x, y, x + f * 1f, y - 22f * k, 3f, 0.045f, 0.03f, 0.06f, 1f)
        shapeBatch.strokeLine(x + f * 0.6f, y - 12f * k, x + f * 11f, y - 24f * k, 1.8f, 0.045f, 0.03f, 0.06f, 1f)
        shapeBatch.strokeLine(x + f * 1f, y - 17f * k, x - f * 9f, y - 29f * k, 1.8f, 0.045f, 0.03f, 0.06f, 1f)
        shapeBatch.strokeLine(x + f * 1f, y - 21f * k, x + f * 4f, y - 33f * k, 1.4f, 0.045f, 0.03f, 0.06f, 1f)
      }
      i += 1
    }
    drawHills(w, h, 0.89f, 0.05f, px * 1.6f, 71, 0.06f, 0.04f, 0.08f, 0.20f, 0.09f, 0.14f, 1.3f)
    // the warm haze the sunset leaves lying in the hollows
    shapeBatch.fillRectGradient(0f, h * 0.72f, w, h * 0.28f, 0.95f, 0.50f, 0.25f, 0f, 0.95f, 0.50f, 0.25f, 0f,
      0.95f, 0.50f, 0.25f, 0.12f, 0.95f, 0.50f, 0.25f, 0.12f)
  }

  /** The Carnival's rose dusk (plans/mmo-bigger-world-zone-carnival.md): indigo overhead through violet to a band of warm
    * rose and peach at the horizon, a few stars in the indigo; along the horizon the fair seen far off over the sea, dark
    * against the glow, the points of big tops and a great wheel turning slowly with its bulbs lit round its rim; swags of
    * lantern lights strung low across it, twinkling; and now and then a firework bursting high up and fading, three of
    * them each on a time of its own. Its confetti falling is the weather. */
  /** The Ironpeaks' cold overcast (plans/mmo-bigger-world-zone-ironpeaks.md): a low grey-blue cloud overhead, paler toward
    * the horizon, two ranks of dark peaks against it, the far one blue with snow on its tops and the near one iron grey,
    * columns of smoke leaning from chimneys at the near rank's foot, and the orange of forges glowing down there, each
    * breathing on a time of its own. Its soot coming down is the weather. */
  private def drawIronpeaksBg(): Unit = {
    val w = canvasW.toFloat; val h = canvasH.toFloat
    verticalGradient(0f, h * 0.55f, w, 0.40f, 0.44f, 0.50f, 0.62f, 0.66f, 0.70f)
    verticalGradient(h * 0.55f, h, w, 0.62f, 0.66f, 0.70f, 0.30f, 0.30f, 0.33f)
    val px = (camOffX * 0.02).toFloat
    // bands of low cloud drifting across the overcast
    var c = 0
    while (c < 7) {
      val cx = (((hash(6100 + c * 3).toFloat * (w + 400f) + px * 0.3f + animationTick * 0.05f) % (w + 400f)) + w + 400f) % (w + 400f) - 200f
      val cy = h * (0.08f + 0.36f * hash(6101 + c * 3).toFloat)
      val cw = w * (0.18f + 0.16f * hash(6102 + c * 3).toFloat)
      shapeBatch.fillOvalSoft(cx, cy, cw, h * 0.05f, 0.70f, 0.72f, 0.76f, 0.30f, 0f, 24)
      c += 1
    }
    // the far rank of peaks, blue, snow on their tops
    val far = h * 0.66f
    var j = 0
    while (j < 8) {
      val x = (((hash(6200 + j * 3).toFloat * (w + 240f) + px * 0.25f) % (w + 240f)) + w + 240f) % (w + 240f) - 120f
      val s = h * (0.16f + 0.12f * hash(6201 + j * 3).toFloat)
      _fxXs(0) = x - s * 1.3f; _fxYs(0) = far
      _fxXs(1) = x - s * 0.2f; _fxYs(1) = far - s * 0.9f
      _fxXs(2) = x; _fxYs(2) = far - s
      _fxXs(3) = x + s * 0.3f; _fxYs(3) = far - s * 0.86f
      _fxXs(4) = x + s * 1.3f; _fxYs(4) = far
      shapeBatch.fillPolygon(_fxXs, _fxYs, 5, 0.36f, 0.40f, 0.48f, 1f)
      _fxXs(0) = x - s * 0.36f; _fxYs(0) = far - s * 0.72f
      _fxXs(1) = x - s * 0.2f; _fxYs(1) = far - s * 0.9f
      _fxXs(2) = x; _fxYs(2) = far - s
      _fxXs(3) = x + s * 0.3f; _fxYs(3) = far - s * 0.86f
      _fxXs(4) = x + s * 0.44f; _fxYs(4) = far - s * 0.7f
      shapeBatch.fillPolygon(_fxXs, _fxYs, 5, 0.86f, 0.88f, 0.92f, 1f)
      j += 1
    }
    // the near rank, iron grey, with smoke leaning from its foot and forges glowing there
    val near = h * 0.76f
    var k = 0
    while (k < 6) {
      val x = (((hash(6300 + k * 3).toFloat * (w + 300f) + px * 0.5f) % (w + 300f)) + w + 300f) % (w + 300f) - 150f
      val s = h * (0.13f + 0.08f * hash(6301 + k * 3).toFloat)
      _fxXs(0) = x - s * 1.6f; _fxYs(0) = near
      _fxXs(1) = x - s * 0.5f; _fxYs(1) = near - s * 0.7f
      _fxXs(2) = x; _fxYs(2) = near - s
      _fxXs(3) = x + s * 0.6f; _fxYs(3) = near - s * 0.6f
      _fxXs(4) = x + s * 1.6f; _fxYs(4) = near
      shapeBatch.fillPolygon(_fxXs, _fxYs, 5, 0.22f, 0.23f, 0.26f, 1f)
      k += 1
    }
    shapeBatch.fillRect(0f, near, w, h - near, 0.22f, 0.23f, 0.26f, 1f)
    var f = 0
    while (f < 6) {
      val x = (((hash(6400 + f * 3).toFloat * w + px * 0.5f) % w) + w) % w
      val y = near - 2f - 6f * hash(6401 + f * 3).toFloat
      // its smoke, puffs leaning downwind as they rise and thin
      var q = 0
      while (q < 6) {
        val t = ((animationTick * 0.004 + q / 6.0 + hash(6402 + f * 3)) % 1.0).toFloat
        shapeBatch.fillOvalSoft(x + t * h * 0.06f, y - t * h * 0.22f, 5f + t * 16f, 4f + t * 12f, 0.42f, 0.42f, 0.44f,
          0.32f * (1f - t), 0f, 14)
        q += 1
      }
      f += 1
    }
    shapeBatch.setAdditiveBlend(true)
    f = 0
    while (f < 6) {
      val x = (((hash(6400 + f * 3).toFloat * w + px * 0.5f) % w) + w) % w
      val y = near - 2f - 6f * hash(6401 + f * 3).toFloat
      val breath = (0.7 + 0.3 * Math.sin(animationTick * (0.03 + 0.02 * hash(6403 + f * 3)) + f * 1.7)).toFloat
      shapeBatch.fillOvalSoft(x, y, 14f, 7f, 1f, 0.52f, 0.20f, 0.40f * breath, 0f, 14)
      shapeBatch.fillOval(x, y, 2.0f, 1.4f, 1f, 0.80f, 0.46f, 0.9f * breath, 6)
      f += 1
    }
    shapeBatch.setAdditiveBlend(false)
  }

  /** The Reef's (plans/mmo-bigger-world-zone-reef.md): the sea's floor at the lowest tide there ever was, in full
    * daylight. A clear sky pale toward a far horizon where the sea stands held back, a long wall of turquoise water with
    * its crest breaking white along it; before it the dry seabed in ranks, the far one pearl-blue with distance and the
    * heads of coral standing up along it, the next a coral pink with a wreck's masts on it, the nearest pearl sand; a few
    * soft clouds drifting, and gulls wheeling over it all. */
  private def drawReefBg(): Unit = {
    val w = canvasW.toFloat; val h = canvasH.toFloat
    val horizon = h * 0.40f
    verticalGradient(0f, horizon, w, 0.30f, 0.66f, 0.96f, 0.76f, 0.92f, 0.98f)
    val px = (camOffX * 0.02).toFloat
    drawCloudBand(w, h, 0.12f, 0.04f, px * 0.3f, 20f, 4, 6600, snowy = false)
    // the sun, high, a soft halo round it
    val sx = w * 0.22f + px * 0.1f; val sy = h * 0.10f
    shapeBatch.setAdditiveBlend(true)
    shapeBatch.fillOvalSoft(sx, sy, 70f, 70f, 1f, 0.96f, 0.84f, 0.30f, 0f, 40)
    shapeBatch.setAdditiveBlend(false)
    shapeBatch.fillOval(sx, sy, 14f, 14f, 1f, 0.98f, 0.90f, 1f, 32)
    // the sea held back on the horizon: a wall of turquoise water, deep at its foot, its crest breaking white along it
    val wallTop = horizon - h * 0.05f
    verticalGradient(wallTop, horizon + h * 0.05f, w, 0.30f, 0.78f, 0.80f, 0.06f, 0.40f, 0.52f)
    var i = 0
    while (i < 40) {
      val span = w + 60f
      val x = (((hash(6610 + i * 3).toFloat * span + animationTick * 0.06f + px * 0.2f) % span) + span) % span - 30f
      val a = (0.45 + 0.35 * Math.sin(animationTick * 0.05 + i * 1.3)).toFloat
      shapeBatch.fillOvalSoft(x, wallTop + 1f, 10f + 8f * hash(6611 + i * 3).toFloat, 3f, 0.92f, 1f, 1f, a, 0f, 12)
      i += 1
    }
    // the far seabed, pale blue with distance, the heads of coral standing up along it
    drawHills(w, h, 0.58f, 0.07f, px * 0.4f, 21, 0.70f, 0.80f, 0.84f, 0f, 0f, 0f, 0f)
    var k = 0
    while (k < 9) {
      val span = w + 200f
      val x = (((hash(6620 + k * 5).toFloat * span + px * 0.4f) % span) + span) % span - 100f
      val y = h * 0.55f + h * 0.03f * hash(6621 + k * 5).toFloat
      val s = 6f + 8f * hash(6622 + k * 5).toFloat
      val tone = hash(6623 + k * 5).toFloat
      shapeBatch.fillOval(x, y - s * 0.6f, s, s * 0.8f, 0.80f + 0.1f * tone, 0.66f, 0.74f + 0.08f * tone, 1f, 16)
      shapeBatch.fillOval(x + s * 0.7f, y - s * 0.3f, s * 0.6f, s * 0.5f, 0.84f, 0.72f, 0.80f, 1f, 12)
      k += 1
    }
    // the next rank, coral pink, a wreck's masts standing on it
    drawHills(w, h, 0.72f, 0.06f, px * 0.8f, 23, 0.94f, 0.70f, 0.68f, 0.62f, 0.38f, 0.40f, 1.5f)
    k = 0
    while (k < 2) {
      val span = w + 400f
      val x = (((hash(6640 + k * 7).toFloat * span + px * 0.8f) % span) + span) % span - 200f
      val y = h * 0.68f
      shapeBatch.strokeLine(x, y, x - 4f, y - h * 0.12f, 2.2f, 0.36f, 0.26f, 0.22f, 1f)
      shapeBatch.strokeLine(x + 16f, y + 2f, x + 18f, y - h * 0.08f, 1.8f, 0.36f, 0.26f, 0.22f, 1f)
      shapeBatch.strokeLine(x - 14f, y - h * 0.09f, x + 6f, y - h * 0.10f, 1.4f, 0.36f, 0.26f, 0.22f, 1f)
      k += 1
    }
    // the nearest, pearl sand
    drawHills(w, h, 0.86f, 0.05f, px * 1.4f, 25, 0.95f, 0.92f, 0.84f, 0.70f, 0.64f, 0.54f, 1.5f)
    // gulls wheeling over it, each a little v that beats
    var g = 0
    while (g < 5) {
      val t = animationTick * (0.004 + 0.002 * hash(6650 + g).toFloat) + hash(6651 + g) * 6.28
      val gx = w * (0.2f + 0.6f * hash(6652 + g).toFloat) + (Math.cos(t) * w * 0.12).toFloat
      val gy = h * (0.18f + 0.14f * hash(6653 + g).toFloat) + (Math.sin(t * 1.3) * h * 0.04).toFloat
      val beat = (2.5 + 2.0 * Math.sin(animationTick * 0.2 + g * 2.1)).toFloat
      shapeBatch.strokeLine(gx - 6f, gy - beat, gx, gy, 1.3f, 0.30f, 0.34f, 0.40f, 1f)
      shapeBatch.strokeLine(gx, gy, gx + 6f, gy - beat, 1.3f, 0.30f, 0.34f, 0.40f, 1f)
      g += 1
    }
  }

  private def drawCarnivalBg(): Unit = {
    val w = canvasW.toFloat; val h = canvasH.toFloat
    verticalGradient(0f, h * 0.40f, w, 0.10f, 0.08f, 0.27f, 0.38f, 0.20f, 0.46f)
    verticalGradient(h * 0.40f, h * 0.64f, w, 0.38f, 0.20f, 0.46f, 0.96f, 0.58f, 0.52f)
    verticalGradient(h * 0.64f, h, w, 0.96f, 0.58f, 0.52f, 0.30f, 0.15f, 0.32f)
    val px = (camOffX * 0.02).toFloat
    var i = 0
    while (i < 46) {
      val sx = (((hash(i * 3 + 5400).toFloat * w + px * 0.15f) % w) + w) % w
      val sy = hash(i * 3 + 5401).toFloat * h * 0.36f
      val tw = (0.55 + 0.45 * Math.sin(animationTick * (0.02 + hash(i * 3 + 5402) * 0.03) + i)).toFloat
      val sr = 0.6f + hash(i * 3 + 5403).toFloat * 0.8f
      shapeBatch.fillOval(sx, sy, sr, sr, 1f, 0.94f, 0.88f, 0.25f + 0.40f * tw, 8)
      i += 1
    }
    // fireworks: three, each bursting high up on a time of its own (seven seconds or so round), its sparks flying out
    // on a ring and falling a little as they fade, gold, rose and teal
    shapeBatch.setAdditiveBlend(true)
    var fw = 0
    while (fw < 3) {
      val period = 420 + fw * 70
      val t = ((animationTick + fw * 157) % period).toFloat
      if (t < 110f) {
        val k = t / 110f
        val cycle = (animationTick + fw * 157) / period
        val cx = (((hash(5500 + fw * 7 + (cycle % 13).toInt * 3).toFloat * w + px * 0.2f) % w) + w) % w
        val cy = h * (0.10f + 0.18f * hash(5501 + fw * 7 + (cycle % 11).toInt * 3).toFloat)
        val rad = h * 0.09f * (1f - (1f - k) * (1f - k))
        val a = (1f - k) * 0.85f
        val fr = if (fw == 2) 0.42f else 1f
        val fg = if (fw == 0) 0.82f else if (fw == 1) 0.46f else 0.96f
        val fb = if (fw == 0) 0.36f else if (fw == 1) 0.62f else 0.88f
        var s = 0
        while (s < 14) {
          val ang = s * (Math.PI * 2 / 14) + fw
          val sx = cx + Math.cos(ang).toFloat * rad
          val sy = cy + Math.sin(ang).toFloat * rad + k * k * h * 0.03f
          shapeBatch.fillOvalSoft(sx, sy, 3.2f, 3.2f, fr, fg, fb, a, 0f, 10)
          shapeBatch.fillOval(sx, sy, 1.1f, 1.1f, 1f, 0.98f, 0.9f, a, 6)
          s += 1
        }
        if (k < 0.25f) shapeBatch.fillOvalSoft(cx, cy, h * 0.05f, h * 0.05f, fr, fg, fb, 0.35f * (1f - k * 4f), 0f, 20)
      }
      fw += 1
    }
    shapeBatch.setAdditiveBlend(false)
    // the fair far off on the horizon: big tops' points and a great wheel, dark against the glow
    val hz = h * 0.64f
    val dark = 0.20f
    var j = 0
    while (j < 9) {
      val x = (((hash(5600 + j * 3).toFloat * w + px * 0.4f) % (w + 160f)) + w + 160f) % (w + 160f) - 80f
      val s = 18f + 26f * hash(5601 + j * 3).toFloat
      _fxXs(0) = x - s * 1.4f; _fxYs(0) = hz
      _fxXs(1) = x - s * 0.9f; _fxYs(1) = hz - s * 0.45f
      _fxXs(2) = x; _fxYs(2) = hz - s * 1.05f
      _fxXs(3) = x + s * 0.9f; _fxYs(3) = hz - s * 0.45f
      _fxXs(4) = x + s * 1.4f; _fxYs(4) = hz
      shapeBatch.fillPolygon(_fxXs, _fxYs, 5, dark, dark * 0.55f, dark * 1.1f, 1f)
      shapeBatch.strokeLine(x, hz - s * 1.05f, x, hz - s * 1.35f, 1.4f, dark, dark * 0.55f, dark * 1.1f, 1f)
      j += 1
    }
    val wx = ((((w * 0.68f + px * 0.4f) % (w + 300f)) + w + 300f) % (w + 300f)) - 150f
    val wr = h * 0.13f
    val wy = hz - wr - 6f
    shapeBatch.strokeLine(wx, wy, wx - wr * 0.55f, hz, 2.4f, dark, dark * 0.55f, dark * 1.1f, 1f)
    shapeBatch.strokeLine(wx, wy, wx + wr * 0.55f, hz, 2.4f, dark, dark * 0.55f, dark * 1.1f, 1f)
    shapeBatch.strokeOval(wx, wy, wr, wr, 2.6f, dark, dark * 0.55f, dark * 1.1f, 1f)
    val turn = animationTick * 0.002
    var sp = 0
    while (sp < 12) {
      val ang = turn + sp * (Math.PI * 2 / 12)
      shapeBatch.strokeLine(wx, wy, wx + Math.cos(ang).toFloat * wr, wy + Math.sin(ang).toFloat * wr, 1.0f,
        dark, dark * 0.55f, dark * 1.1f, 1f)
      sp += 1
    }
    shapeBatch.setAdditiveBlend(true)
    var b = 0
    while (b < 24) {
      val ang = turn + b * (Math.PI * 2 / 24)
      val tw = (0.6 + 0.4 * Math.sin(animationTick * 0.05 + b * 1.3)).toFloat
      shapeBatch.fillOval(wx + Math.cos(ang).toFloat * wr, wy + Math.sin(ang).toFloat * wr, 1.6f, 1.6f, 1f, 0.86f, 0.46f, 0.7f * tw, 6)
      b += 1
    }
    // swags of lantern lights strung low across the sky, sagging between their posts, twinkling
    var sw = 0
    while (sw < 5) {
      val x0 = sw * w / 4f - w / 8f + ((px * 0.6f) % (w / 4f))
      val x1 = x0 + w / 4f
      val y0 = h * (0.70f + 0.05f * (sw % 2))
      var q = 0
      while (q <= 10) {
        val u = q / 10f
        val x = x0 + (x1 - x0) * u
        val y = y0 + 4f * u * (1f - u) * h * 0.05f
        val tw = (0.55 + 0.45 * Math.sin(animationTick * 0.07 + q * 2.1 + sw)).toFloat
        val c = (q + sw) % 3
        val lg = if (c == 0) 0.80f else if (c == 1) 0.42f else 0.96f
        val lb = if (c == 0) 0.40f else if (c == 1) 0.42f else 0.80f
        shapeBatch.fillOvalSoft(x, y, 5f, 5f, 1f, lg, lb, 0.22f * tw, 0f, 10)
        shapeBatch.fillOval(x, y, 1.5f, 1.5f, 1f, lg, lb, 0.85f * tw, 6)
        q += 1
      }
      sw += 1
    }
    shapeBatch.setAdditiveBlend(false)
    // the sea far below the fair, in the dusk's last light
    shapeBatch.fillRectGradient(0f, h * 0.80f, w, h * 0.20f, 0.30f, 0.15f, 0.32f, 0f, 0.30f, 0.15f, 0.32f, 0f,
      0.20f, 0.10f, 0.26f, 0.5f, 0.20f, 0.10f, 0.26f, 0.5f)
  }

  /** The Arcanum's violet twilight (plans/mmo-bigger-world-zone-arcanum.md): indigo overhead through violet to a band of
    * rose gold at the horizon, stars in the indigo, two ribbons of the aether's light across it (an aurora, pale cyan and
    * violet, drifting slowly), and shards of the broken country floating in it at three depths, dark violet rock lit
    * along its top with the aether's glow under each, the near ones bigger and lower, bobbing a little. Its motes rising
    * are the weather. */
  private def drawArcaneBg(): Unit = {
    val w = canvasW.toFloat; val h = canvasH.toFloat
    verticalGradient(0f, h * 0.42f, w, 0.09f, 0.07f, 0.25f, 0.30f, 0.18f, 0.52f)
    verticalGradient(h * 0.42f, h * 0.64f, w, 0.30f, 0.18f, 0.52f, 0.84f, 0.52f, 0.58f)
    verticalGradient(h * 0.64f, h, w, 0.84f, 0.52f, 0.58f, 0.26f, 0.18f, 0.44f)
    val px = (camOffX * 0.02).toFloat
    var i = 0
    while (i < 60) {
      val sx = (((hash(i * 3 + 5100).toFloat * w + px * 0.15f) % w) + w) % w
      val sy = hash(i * 3 + 5101).toFloat * h * 0.40f
      val tw = (0.55 + 0.45 * Math.sin(animationTick * (0.02 + hash(i * 3 + 5102) * 0.03) + i)).toFloat
      val sr = 0.6f + hash(i * 3 + 5103).toFloat * 0.9f
      shapeBatch.fillOval(sx, sy, sr, sr, 0.92f, 0.90f, 1f, 0.30f + 0.45f * tw, 8)
      i += 1
    }
    // the aurora: two ribbons of soft light along slow waves, drifting
    shapeBatch.setAdditiveBlend(true)
    var band = 0
    while (band < 2) {
      var k = 0
      while (k <= 20) {
        val x = k * w / 20f + px * 0.3f
        val y = h * (0.14f + 0.10f * band) + Math.sin(k * 0.55 + animationTick * 0.004 + band * 2.1).toFloat * h * 0.045f
        if (band == 0) shapeBatch.fillOvalSoft(x, y, w / 13f, h * 0.034f, 0.30f, 0.80f, 0.95f, 0.13f, 0f, 20)
        else shapeBatch.fillOvalSoft(x, y, w / 15f, h * 0.026f, 0.55f, 0.38f, 0.95f, 0.11f, 0f, 20)
        k += 1
      }
      band += 1
    }
    shapeBatch.setAdditiveBlend(false)
    // the shards floating at three depths, far to near
    var depth = 0
    while (depth < 3) {
      val n = 6 - depth
      val par = 0.3f + 0.45f * depth
      val dark = 0.16f + 0.05f * depth
      var j = 0
      while (j < n) {
        val seed = 5200 + depth * 40 + j * 4
        val x = (((hash(seed).toFloat * w + px * par) % (w + 120f)) + w + 120f) % (w + 120f) - 60f
        val bob = Math.sin(animationTick * 0.01 + j * 1.7 + depth).toFloat * (2f + depth * 1.5f)
        val y = h * (0.50f + 0.11f * depth) + hash(seed + 1).toFloat * h * 0.06f + bob
        val s = (12f + 13f * depth) * (0.7f + 0.6f * hash(seed + 2).toFloat)
        shapeBatch.setAdditiveBlend(true)
        shapeBatch.fillOvalSoft(x, y + s * 0.55f, s * 1.5f, s * 0.55f, 0.35f, 0.75f, 1f, 0.16f, 0f, 20)
        shapeBatch.setAdditiveBlend(false)
        // an upturned wedge of rock: a flat top a little tilted, a point beneath
        val tilt = (hash(seed + 3).toFloat - 0.5f) * s * 0.3f
        _fxXs(0) = x - s; _fxYs(0) = y - tilt
        _fxXs(1) = x + s; _fxYs(1) = y + tilt
        _fxXs(2) = x + s * 0.55f; _fxYs(2) = y + s * 0.55f
        _fxXs(3) = x + s * 0.1f; _fxYs(3) = y + s * 1.15f
        _fxXs(4) = x - s * 0.5f; _fxYs(4) = y + s * 0.6f
        shapeBatch.fillPolygon(_fxXs, _fxYs, 5, dark * 0.6f, dark * 0.5f, dark * 1.3f, 1f)
        _fxXs(0) = x - s * 0.88f; _fxYs(0) = y - tilt * 0.88f + 1f
        _fxXs(1) = x + s * 0.9f; _fxYs(1) = y + tilt * 0.9f + 1f
        _fxXs(2) = x + s * 0.45f; _fxYs(2) = y + s * 0.5f
        _fxXs(3) = x + s * 0.08f; _fxYs(3) = y + s * 1.0f
        _fxXs(4) = x - s * 0.42f; _fxYs(4) = y + s * 0.52f
        shapeBatch.fillPolygon(_fxXs, _fxYs, 5, dark, dark * 0.85f, dark * 1.9f, 1f)
        // its top, lit by the twilight, a tuft of violet grass on it
        shapeBatch.strokeLine(x - s * 0.95f, y - tilt * 0.95f, x + s * 0.95f, y + tilt * 0.95f, 2.2f + depth * 0.6f,
          0.46f, 0.40f, 0.72f, 1f)
        j += 1
      }
      depth += 1
    }
    // the haze the aether casts up into the low sky
    shapeBatch.fillRectGradient(0f, h * 0.74f, w, h * 0.26f, 0.40f, 0.72f, 0.95f, 0f, 0.40f, 0.72f, 0.95f, 0f,
      0.40f, 0.72f, 0.95f, 0.12f, 0.40f, 0.72f, 0.95f, 0.12f)
  }

  /** The Tangle's jungle (plans/mmo-zones-3-tangle.md): no sky in it at all, a green-gold haze under the
    * canopy, shafts of light slanting down through it, the trunks of great trees going back into it at three
    * depths (the far ones pale in the haze, the near ones dark and buttressed), and along the top the canopy's
    * dark scalloped underside with vines hanging from it. Nothing in it moves but its fireflies, the weather. */
  private def drawJungleBg(): Unit = {
    val w = canvasW.toFloat; val h = canvasH.toFloat
    verticalGradient(0f, h * 0.34f, w, 0.09f, 0.20f, 0.12f, 0.34f, 0.48f, 0.24f)
    verticalGradient(h * 0.34f, h * 0.70f, w, 0.34f, 0.48f, 0.24f, 0.60f, 0.68f, 0.32f)
    verticalGradient(h * 0.70f, h, w, 0.60f, 0.68f, 0.32f, 0.24f, 0.36f, 0.19f)
    val px = (camOffX * 0.02).toFloat
    // the shafts of light, slanting down from gaps in the canopy
    shapeBatch.setAdditiveBlend(true)
    var i = 0
    while (i < 5) {
      val span = w * 1.3f
      val x0 = (((hash(i * 5 + 5100).toFloat * span + px * 0.3f) % span) + span) % span - w * 0.15f
      val wd = 16f + hash(i * 5 + 5101).toFloat * 34f
      val slant = h * 0.32f
      _fxXs(0) = x0; _fxYs(0) = 0f
      _fxXs(1) = x0 + wd; _fxYs(1) = 0f
      _fxXs(2) = x0 + wd * 1.8f + slant; _fxYs(2) = h
      _fxXs(3) = x0 + slant; _fxYs(3) = h
      shapeBatch.fillPolygon(_fxXs, _fxYs, 4, 0.50f, 0.48f, 0.20f, 0.05f + hash(i * 5 + 5102).toFloat * 0.05f)
      i += 1
    }
    shapeBatch.setAdditiveBlend(false)
    // three ranks of trunks, each moving a little more with the camera than the one behind it
    drawTrunks(w, h, 16, 5200, px * 0.4f, 6f, h * 0.82f, 0.42f, 0.54f, 0.30f)
    drawTrunks(w, h, 10, 5300, px * 0.8f, 12f, h * 0.92f, 0.24f, 0.34f, 0.19f)
    drawTrunks(w, h, 5, 5400, px * 1.4f, 24f, h * 1.02f, 0.10f, 0.15f, 0.09f)
    // the canopy's underside along the top: scallops of dark leaves, a lighter one here and there
    val n = (w / 46f).toInt + 3
    i = 0
    while (i < n) {
      val x = i * (w / (n - 2)) + ((px * 1.2f) % (w / (n - 2))) - w / (n - 2)
      val rx = 34f + hash(i * 3 + 5500).toFloat * 22f
      val ry = 22f + hash(i * 3 + 5501).toFloat * 18f
      shapeBatch.fillOval(x, h * 0.02f, rx, ry + h * 0.04f, 0.05f, 0.14f, 0.08f, 1f, 24)
      if (hash(i * 3 + 5502) < 0.5) shapeBatch.fillOval(x - rx * 0.3f, h * 0.02f + ry * 0.4f, rx * 0.5f, ry * 0.45f, 0.10f, 0.26f, 0.13f, 1f, 18)
      i += 1
    }
    // vines hanging from it, a leaf or two on each
    i = 0
    while (i < 14) {
      val x = ((hash(i * 4 + 5600).toFloat * w + px * 1.2f) % w + w) % w
      val ln = h * (0.10f + hash(i * 4 + 5601).toFloat * 0.22f)
      val top = h * 0.04f + 10f
      val sway = (hash(i * 4 + 5602).toFloat - 0.5f) * 16f
      shapeBatch.strokeLine(x, top, x + sway * 0.5f, top + ln * 0.5f, 2f, 0.08f, 0.22f, 0.10f, 1f)
      shapeBatch.strokeLine(x + sway * 0.5f, top + ln * 0.5f, x + sway, top + ln, 1.6f, 0.08f, 0.22f, 0.10f, 1f)
      shapeBatch.fillOval(x + sway * 0.5f + 3f, top + ln * 0.55f, 4f, 2.2f, 0.14f, 0.34f, 0.15f, 1f, 10)
      shapeBatch.fillOval(x + sway - 3f, top + ln * 0.9f, 3.6f, 2f, 0.14f, 0.34f, 0.15f, 1f, 10)
      i += 1
    }
  }

  /** The Aerie's (plans/mmo-zones-4-aerie.md): all sky above the weather, a deep clear blue overhead paling to the
    * horizon and the sun high with a thin halo; below the horizon not hills but the tops of a sea of cloud in three
    * ranks, the far one blue with distance and the nearest white, and two far peaks standing out of it, snow on
    * their tops. Nothing in it moves but the cloud, slowly. */
  private def drawCloudsBg(): Unit = {
    val w = canvasW.toFloat; val h = canvasH.toFloat
    val horizon = h * 0.44f
    verticalGradient(0f, horizon, w, 0.15f, 0.42f, 0.88f, 0.70f, 0.85f, 1f)
    // the horizon's own blue on down behind the far rank of cloud, whose sheet begins under it (left bare, the
    // target's dark showed between the sky and the cloud's tops in a band across the screen)
    shapeBatch.fillRect(0f, horizon, w, h * 0.10f, 0.70f, 0.85f, 1f, 1f)
    val px = (camOffX * 0.02).toFloat
    // the sun, high, a thin halo round it
    val sx = w * 0.74f + px * 0.1f; val sy = h * 0.13f
    shapeBatch.setAdditiveBlend(true)
    shapeBatch.fillOvalSoft(sx, sy, 78f, 78f, 1f, 0.95f, 0.80f, 0.34f, 0f, 40)
    shapeBatch.setAdditiveBlend(false)
    shapeBatch.strokeOval(sx, sy, 36f, 36f, 1.4f, 1f, 1f, 1f, 0.40f, 48)
    shapeBatch.fillOval(sx, sy, 15f, 15f, 1f, 0.98f, 0.88f, 1f, 32)
    // two far peaks standing out of the cloud, slate with snow on their tops
    var k = 0
    while (k < 2) {
      val span = w + 600f
      val x = (((hash(6100 + k * 13).toFloat * span + px * 0.25f) % span) + span) % span - 300f
      val ph = h * (0.16f + 0.06f * k)
      val pw = ph * (1.05f + 0.25f * hash(6101 + k * 13).toFloat)
      val base = horizon + h * 0.06f
      _fxXs(0) = x - pw; _fxYs(0) = base
      _fxXs(1) = x; _fxYs(1) = base - ph
      _fxXs(2) = x + pw * 0.85f; _fxYs(2) = base
      shapeBatch.fillPolygon(_fxXs, _fxYs, 3, 0.48f, 0.56f, 0.72f, 1f)
      // its shaded side
      _fxXs(0) = x; _fxYs(0) = base - ph
      _fxXs(1) = x + pw * 0.85f; _fxYs(1) = base
      _fxXs(2) = x + pw * 0.15f; _fxYs(2) = base
      shapeBatch.fillPolygon(_fxXs, _fxYs, 3, 0.40f, 0.47f, 0.62f, 1f)
      // snow on its top
      _fxXs(0) = x - pw * 0.30f; _fxYs(0) = base - ph * 0.70f
      _fxXs(1) = x; _fxYs(1) = base - ph
      _fxXs(2) = x + pw * 0.25f; _fxYs(2) = base - ph * 0.70f
      shapeBatch.fillPolygon(_fxXs, _fxYs, 3, 0.94f, 0.96f, 1f, 1f)
      k += 1
    }
    // the cloud: three ranks of tops, each over a sheet of its own colour to the foot of the screen, the far one
    // blue with distance, the nearest white
    drawCloudRank(w, h, horizon + h * 0.05f, 15f, 14, 6200, px * 0.35f, 0.02f, 0.62f, 0.72f, 0.88f, 0.74f, 0.82f, 0.94f)
    drawCloudRank(w, h, h * 0.62f, 24f, 10, 6300, px * 0.7f, 0.035f, 0.70f, 0.78f, 0.92f, 0.86f, 0.91f, 0.98f)
    drawCloudRank(w, h, h * 0.80f, 36f, 8, 6400, px * 1.2f, 0.05f, 0.76f, 0.83f, 0.95f, 0.95f, 0.97f, 1f)
  }

  /** The Shogunate's spring (plans/mmo-zones-5-shogunate.md): a pale clear blue going to peach and pink at the horizon,
    * a few soft clouds; the mountain, large and off to one side, blue-violet with a white cap and its right flank in
    * shade; and before it ranks of low hills, the far one blue-grey with a pagoda's outline on it, the next pink
    * with blossom in clumps along its top, the nearest a darker blue-grey. Nothing in it moves but the clouds: its
    * petals fall, which are the weather. */
  private def drawBlossomBg(): Unit = {
    val w = canvasW.toFloat; val h = canvasH.toFloat
    verticalGradient(0f, h * 0.36f, w, 0.47f, 0.70f, 0.96f, 0.78f, 0.87f, 0.98f)
    verticalGradient(h * 0.36f, h * 0.62f, w, 0.78f, 0.87f, 0.98f, 1.0f, 0.86f, 0.84f)
    verticalGradient(h * 0.62f, h, w, 1.0f, 0.86f, 0.84f, 0.95f, 0.76f, 0.82f)
    val px = (camOffX * 0.02).toFloat
    drawCloudBand(w, h, 0.13f, 0.04f, px * 0.3f, 22f, 3, 7311, snowy = false)
    drawBlossomMountain(w * 0.27f + px * 0.2f, h * 0.71f, Math.max(w * 0.26f, h * 0.42f), h * 0.50f)
    // the far rank, blue-grey, a pagoda on it here and there
    drawHills(w, h, 0.68f, 0.08f, px * 0.5f, 81, 0.60f, 0.64f, 0.80f, 0.72f, 0.76f, 0.90f, 1.4f)
    var i = 1
    while (i < HILL_PTS - 1) {
      if (ridgePoint(i, w, h, 0.68f, 0.08f, px * 0.5f, 81, 29, sharp = false)) drawPagoda(_ridgeX, _ridgeY + 6f)
      i += 1
    }
    // the middle rank pink with blossom: clumps of it along its top, a pale one and a deep one by turns
    i = 1
    while (i < HILL_PTS - 1) {
      if (ridgePoint(i, w, h, 0.79f, 0.06f, px, 83, 2, sharp = false)) {
        val k = 9f + hash(i * 5 + 7400).toFloat * 6f
        val deep = hash(i * 5 + 7401) < 0.4
        val r = if (deep) 0.90f else 0.98f
        val g = if (deep) 0.52f else 0.80f
        val b = if (deep) 0.66f else 0.86f
        shapeBatch.fillOval(_ridgeX, _ridgeY + 2f, k * 1.25f, k * 0.85f, r * 0.86f, g * 0.86f, b * 0.9f, 1f, 18)
        shapeBatch.fillOval(_ridgeX - k * 0.15f, _ridgeY + 1f - k * 0.1f, k * 1.05f, k * 0.7f, r, g, b, 1f, 18)
      }
      i += 1
    }
    drawHills(w, h, 0.79f, 0.06f, px, 83, 0.93f, 0.70f, 0.78f, 0.99f, 0.86f, 0.90f, 1.6f)
    // the near rank
    drawHills(w, h, 0.90f, 0.05f, px * 1.6f, 87, 0.44f, 0.52f, 0.62f, 0.58f, 0.66f, 0.76f, 1.3f)
  }

  /** The Shogunate's mountain: a broad cone with its sides swept in and its top cut flat, blue-violet, its right
    * flank a shade darker, and a white cap with a ragged foot. Drawn as ribbons over its own heightfield (a fan from
    * one corner fills a hollow side wrongly), its foot at `base`, `half` either side of its middle, `tall` high. */
  private def drawBlossomMountain(mx: Float, base: Float, half: Float, tall: Float): Unit = {
    val n = 30
    val flat = 0.06f
    def profile(u: Float): Float = {
      val a = Math.abs(u)
      val f = if (a <= flat) 1f else Math.pow((1f - a) / (1f - flat), 1.55).toFloat
      base - tall * f
    }
    // the whole of it, lit
    var i = 0
    while (i < n) {
      val u = -1f + 2f * i / (n - 1)
      _bgPolyXs(i) = mx + u * half; _bgPolyYs(i) = profile(u)
      _bgPolyXs(2 * n - 1 - i) = mx + u * half; _bgPolyYs(2 * n - 1 - i) = base + 6f
      i += 1
    }
    shapeBatch.fillRibbon(_bgPolyXs, _bgPolyYs, 2 * n, 0.55f, 0.56f, 0.78f, 1f)
    // its right flank in shade: between its outline and a line from the top of that flank to its foot
    i = 0
    while (i < n) {
      val t = i.toFloat / (n - 1)
      val u = flat + (1f - flat) * t
      _bgPolyXs(i) = mx + u * half; _bgPolyYs(i) = profile(u)
      _bgPolyXs(2 * n - 1 - i) = mx + half * (flat + 0.32f * t); _bgPolyYs(2 * n - 1 - i) = base - tall + (tall + 6f) * t
      i += 1
    }
    shapeBatch.fillRibbon(_bgPolyXs, _bgPolyYs, 2 * n, 0.45f, 0.46f, 0.68f, 1f)
    // the cap: the outline down to where the snow ends, and back along its ragged foot
    val snow = 0.36f
    i = 0
    while (i < n) {
      val u = -snow + 2f * snow * i / (n - 1)
      val top = profile(u)
      val edge = (1f - Math.abs(u) / snow)
      val jag = if ((i & 1) == 0) 0.07f else -0.02f
      val foot = Math.max(top, base - tall * (0.62f - (jag + 0.06f) * edge) - 2f)
      _bgPolyXs(i) = mx + u * half; _bgPolyYs(i) = top
      _bgPolyXs(2 * n - 1 - i) = mx + u * half; _bgPolyYs(2 * n - 1 - i) = foot
      i += 1
    }
    shapeBatch.fillRibbon(_bgPolyXs, _bgPolyYs, 2 * n, 0.96f, 0.97f, 1f, 1f)
  }

  /** A pagoda's outline on the far hills: five tiers, each a roof with its eaves turned up over a narrower storey,
    * a spire on top, all one blue-grey a little darker than its hills. */
  private def drawPagoda(x: Float, y: Float): Unit = {
    val r = 0.44f; val g = 0.48f; val b = 0.64f
    var k = 0
    var top = y
    while (k < 5) {
      val wd = 22f - k * 3.2f
      val storey = 7f - k * 0.6f
      shapeBatch.fillRect(x - wd * 0.42f, top - storey, wd * 0.84f, storey, r, g, b, 1f)
      top -= storey
      // the roof: a wide flat band, its two ends turned up
      _fxXs(0) = x - wd * 0.75f; _fxYs(0) = top - 2.6f
      _fxXs(1) = x + wd * 0.75f; _fxYs(1) = top - 2.6f
      _fxXs(2) = x + wd * 0.5f; _fxYs(2) = top + 0.6f
      _fxXs(3) = x - wd * 0.5f; _fxYs(3) = top + 0.6f
      shapeBatch.fillPolygon(_fxXs, _fxYs, 4, r, g, b, 1f)
      top -= 2.6f
      k += 1
    }
    shapeBatch.fillRect(x - 0.9f, top - 11f, 1.8f, 11f, r, g, b, 1f)
  }

  /** One rank of the Aerie's sea of cloud across the screen: a sheet of its colour from `topY` down to the foot of
    * the screen and over its top edge `n` fat clouds side by side, drifting slowly with the camera, lit on top
    * (`lr`..: the shaded underside, `br`..: the lit tops). */
  private def drawCloudRank(w: Float, h: Float, topY: Float, scale: Float, n: Int, seed: Int, parallax: Float, speed: Float,
                            sr: Float, sg: Float, sb: Float, br: Float, bg: Float, bb: Float): Unit = {
    shapeBatch.fillRect(0f, topY, w, h - topY, sr, sg, sb, 1f)
    val span = w + 4f * scale
    var i = 0
    while (i < n) {
      val baseX = (i + hash(seed + i * 7).toFloat * 0.6f) * span / n
      val x = (((baseX + animationTick * speed + parallax) % span) + span) % span - 2f * scale
      val y = topY + (hash(seed + i * 7 + 3).toFloat - 0.5f) * scale * 0.5f
      val s = scale * (0.85f + hash(seed + i * 7 + 5).toFloat * 0.5f)
      drawCelCloud(x, y, s, sr * 0.86f, sg * 0.88f, sb * 0.94f, sr, sg, sb, br, bg, bb)
      i += 1
    }
  }

  /** One rank of the jungle's trunks across the screen: `n` of them about `width` wide, standing down to
    * `footY`, each flaring into buttresses at its foot, in one colour, a darker strip down its right. */
  private def drawTrunks(w: Float, h: Float, n: Int, seed: Int, parallax: Float, width: Float, footY: Float,
                         r: Float, g: Float, b: Float): Unit = {
    var k = 0
    while (k < n) {
      val x = ((hash(seed + k * 2).toFloat * w + parallax) % w + w) % w
      val tw = width * (0.75f + hash(seed + k * 2 + 1).toFloat * 0.5f)
      shapeBatch.fillRect(x - tw / 2f, 0f, tw, footY, r, g, b, 1f)
      shapeBatch.fillRect(x + tw * 0.15f, 0f, tw * 0.35f, footY, r * 0.8f, g * 0.8f, b * 0.8f, 1f)
      _fxXs(0) = x - tw / 2f; _fxYs(0) = footY - tw * 2.2f
      _fxXs(1) = x + tw / 2f; _fxYs(1) = footY - tw * 2.2f
      _fxXs(2) = x + tw * 1.4f; _fxYs(2) = footY
      _fxXs(3) = x - tw * 1.4f; _fxYs(3) = footY
      shapeBatch.fillPolygon(_fxXs, _fxYs, 4, r, g, b, 1f)
      k += 1
    }
  }

  /** The Count's castle against the sunset, on the dusk's far hills: a keep, two towers with their
    * spires, a curtain wall, all one dark outline, and two windows lit. */
  private def drawDuskCastle(x: Float, y: Float): Unit = {
    val r = 0.10f; val g = 0.05f; val b = 0.13f
    shapeBatch.fillRect(x - 26f, y - 18f, 52f, 18f, r, g, b, 1f)            // the curtain wall
    shapeBatch.fillRect(x - 12f, y - 40f, 22f, 40f, r, g, b, 1f)            // the keep
    var k = 0
    while (k < 4) {                                                         // its battlements
      shapeBatch.fillRect(x - 12f + k * 6f, y - 44f, 4f, 4f, r, g, b, 1f)
      k += 1
    }
    var s = 0
    while (s < 2) {                                                         // two towers, their spires
      val tx = if (s == 0) x - 24f else x + 16f
      val th = if (s == 0) 30f else 36f
      shapeBatch.fillRect(tx, y - th, 9f, th, r, g, b, 1f)
      _fxXs(0) = tx - 2f; _fxYs(0) = y - th
      _fxXs(1) = tx + 4.5f; _fxYs(1) = y - th - 15f
      _fxXs(2) = tx + 11f; _fxYs(2) = y - th
      shapeBatch.fillPolygon(_fxXs, _fxYs, 3, r, g, b, 1f)
      s += 1
    }
    // two windows lit in the keep
    shapeBatch.setAdditiveBlend(true)
    shapeBatch.fillOvalSoft(x - 4f, y - 28f, 8f, 8f, 0.9f, 0.6f, 0.2f, 0.35f, 0f, 12)
    shapeBatch.fillOvalSoft(x + 4f, y - 20f, 8f, 8f, 0.9f, 0.6f, 0.2f, 0.35f, 0f, 12)
    shapeBatch.setAdditiveBlend(false)
    shapeBatch.fillRect(x - 5.2f, y - 30.5f, 2.6f, 4.4f, 1f, 0.84f, 0.45f, 1f)
    shapeBatch.fillRect(x + 2.8f, y - 22.5f, 2.6f, 4.4f, 1f, 0.84f, 0.45f, 1f)
  }

  private def drawOceanBg(): Unit = {
    val w = canvasW.toFloat; val h = canvasH.toFloat
    verticalGradient(0f, h, w, 0.02f, 0.08f, 0.25f, 0.06f, 0.20f, 0.40f)
    var i = 0
    val px = (camOffX * 0.02).toFloat
    // Caustics
    shapeBatch.setAdditiveBlend(true)
    i = 0
    while (i < 18) {
      val cx = ((hash(i * 5).toFloat * w * 1.3f - w * 0.15f + px * (0.3f + hash(i * 5 + 3).toFloat)) % (w + 100)) - 50
      val cy = hash(i * 5 + 1).toFloat * h
      val rad = 30 + hash(i * 5 + 2).toFloat * 60
      val pulse = (0.5 + 0.5 * Math.sin(animationTick * 0.02 + hash(i * 5 + 4) * Math.PI * 2)).toFloat
      shapeBatch.fillOvalSoft(cx, cy, rad, rad, 0.2f, 0.6f, 0.8f, 0.03f + 0.03f * pulse, 0f, 16)
      i += 1
    }
    shapeBatch.setAdditiveBlend(false)
    // Wave layers
    drawWaveLayer(w, h, 0.15f, px, 0.05f, 0.18f, 0.38f, 0.15f, 0.008f, 8f, 0)
    drawWaveLayer(w, h, 0.30f, px, 0.04f, 0.15f, 0.35f, 0.12f, 0.012f, 6f, 50)
    drawWaveLayer(w, h, 0.50f, px, 0.03f, 0.12f, 0.32f, 0.10f, 0.015f, 5f, 100)
    drawWaveLayer(w, h, 0.65f, px, 0.03f, 0.10f, 0.30f, 0.10f, 0.018f, 4.5f, 150)
    drawWaveLayer(w, h, 0.80f, px, 0.02f, 0.08f, 0.28f, 0.08f, 0.022f, 4f, 200)
    // Foam
    shapeBatch.setAdditiveBlend(true)
    i = 0
    while (i < 12) {
      val foamY = h * (0.2f + hash(i * 11).toFloat * 0.7f)
      val foamX = ((hash(i * 11 + 1).toFloat * w * 1.5f - w * 0.25f + animationTick * (0.2f + hash(i * 11 + 2).toFloat * 0.3f) + px) % (w + 200)) - 100
      val foamW = 20 + hash(i * 11 + 3).toFloat * 50
      val foamH = 2 + hash(i * 11 + 4).toFloat * 3
      val pulse = (0.5 + 0.5 * Math.sin(animationTick * 0.025 + hash(i * 11 + 5) * 10)).toFloat
      shapeBatch.fillOval(foamX + foamW / 2, foamY + foamH / 2, foamW / 2, foamH / 2, 0.6f, 0.8f, 0.9f, 0.08f * pulse)
      i += 1
    }
    shapeBatch.setAdditiveBlend(false)
    // Near surface light rays (0.15x parallax)
    val nearPx = (camOffX * 0.15).toFloat
    shapeBatch.setAdditiveBlend(true)
    var ri = 0
    while (ri < 5) {
      val rx = ((hash(ri * 11 + 400).toFloat * w + nearPx * 0.5f) % (w + 100)) - 50
      val rayW = 30f + hash(ri * 11 + 401).toFloat * 50f
      val rayA = 0.03f + 0.02f * Math.sin(animationTick * 0.015 + ri * 1.5).toFloat
      shapeBatch.fillRectGradient(rx, 0, rayW, h,
        0.3f, 0.6f, 0.8f, rayA, 0.3f, 0.6f, 0.8f, rayA,
        0.2f, 0.5f, 0.7f, 0f, 0.2f, 0.5f, 0.7f, 0f)
      ri += 1
    }
    shapeBatch.setAdditiveBlend(false)
  }

  private def drawWaveLayer(w: Float, h: Float, yFrac: Float, parallax: Float,
                            r: Float, g: Float, b: Float, alpha: Float,
                            speed: Float, amplitude: Float, seedOff: Int): Unit = {
    val baseY = h * yFrac
    val points = 60
    val xStep = (w + 40) / points
    val n = (points + 1) * 2
    var i = 0
    while (i <= points) {
      val x = -20 + i * xStep + parallax * (0.3f + yFrac)
      _bgPolyXs(i) = x
      _bgPolyYs(i) = (baseY +
        Math.sin(i * 0.12 + seedOff * 0.1 + animationTick * speed) * amplitude +
        Math.sin(i * 0.25 + seedOff * 0.3 + animationTick * speed * 1.3) * amplitude * 0.5 +
        Math.sin(i * 0.06 + seedOff * 0.7 + animationTick * speed * 0.7) * amplitude * 1.5).toFloat
      _bgPolyXs(n - 1 - i) = x; _bgPolyYs(n - 1 - i) = h + 10
      i += 1
    }
    shapeBatch.fillRibbon(_bgPolyXs, _bgPolyYs, n, r, g, b, alpha)
  }

  def create(width: Int, height: Int): Unit = {
    bgCacheFBO = GLTexture.createFBO(width, height)
    bgCacheRegion = flippedRegion(bgCacheFBO)
  }

  def resize(width: Int, height: Int): Unit = {
    bgCacheFBO = GLTexture.resizeFBO(bgCacheFBO, width, height)
    bgCacheRegion = flippedRegion(bgCacheFBO)
    bgCacheValid = false
  }

  /** Draw the frame's background (the world's, or the region's we stand in: `background`) into its
    * cached target again if it shows and has gone stale: its animation moves on every few frames
    * (RenderQuality.bgCacheInterval). */
  def refresh(visible: Boolean): Unit = {
    if (!visible) bgCacheValid = false // stale by the time it next shows
    // and drawn for another view (the window's size, or the camera's zoom, changed)
    if (canvasW != bgCacheCanvasW || canvasH != bgCacheCanvasH) bgCacheValid = false
    val bgStale = !bgCacheValid || bgType != bgCacheType ||
      (animationTick - bgCacheTick) >= RenderQuality.bgCacheInterval
    if (visible && bgStale) {
      bgCacheFBO.bindAsTarget()  // sets viewport to FBO dimensions
      glClearColor(0f, 0f, 0f, 1f)
      glClear(GL_COLOR_BUFFER_BIT)
      shapeBatch.begin(projection)
      renderBackground()
      shapeBatch.end()
      bgCacheFBO.unbindTarget()
      bgCacheValid = true; bgCacheTick = animationTick; bgCacheType = bgType
      bgCacheCanvasW = canvasW; bgCacheCanvasH = canvasH
    }
  }

  /** The cached background, over the whole screen. */
  def blit(): Unit = {
    beginSprites()
    spriteBatch.draw(bgCacheRegion, 0f, 0f, canvasW.toFloat, canvasH.toFloat)
  }

  def dispose(): Unit = if (bgCacheFBO != null) bgCacheFBO.dispose()
}
