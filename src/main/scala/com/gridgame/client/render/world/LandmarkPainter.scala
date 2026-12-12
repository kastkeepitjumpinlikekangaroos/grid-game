package com.gridgame.client.render
package world

import com.gridgame.client.gl.{GLTexture, RenderQuality}
import com.gridgame.common.model.WorldData

/**
 * The landmarks of the MMO's wonders (design/mmo.md, *Wonders*; common/model `Landmark`): the very big
 * things a zone's map has standing in it, a colossus, a great tree, the ribs of a leviathan, each many
 * times a character's height and many cells wide, where nothing the terrain is made of stands taller than
 * a tree.
 *
 * - **In upright strips, each at its own depth** (LandmarkDef): a run of strips is drawn in the depth pass
 *   after the blocks of the diagonal its nearest cell of footing is on ([[drawThrough]], which the frame calls
 *   a diagonal at a time), so whoever walks round a landmark is in front of the part of it they are in front
 *   of and behind the rest, as round a wall of blocks.
 * - **It fades while it hides us.** What stands that tall covers the ground behind it for a screen's height:
 *   while we are behind it and its art covers a good part of us ([[HideShare]] of a box our size, read off
 *   where its picture is solid: LandmarkMask) it is drawn at [[Faded]] of itself, eased, so we are never lost
 *   behind it; standing in an arch's opening, under a belly or between legs, where the picture is clear and
 *   we are seen through it, it doesn't fade. Everyone's name and health are over the frame as always.
 * - **Its glow** (a second picture, of what is lit in it) is drawn over each run as light, rising and falling;
 *   **its lights** go to the light map with the terrain's own; and **what it throws into the air** (sparks,
 *   mist, falling water) goes to the particles, each anchored to the world: it stays where it rose from as we
 *   walk past (ParticleSystem.shiftAnchored), where a particle is otherwise a thing of the screen's.
 *
 * - **One that moves** (LandmarkDef.frames: a mill's sails, a pump, a boat at anchor) is shown a picture at a
 *   time from its file, in turn; **one that sways** (LandmarkDef.sway: a balloon on its tether, a banner) is
 *   sheared about its anchor's line by the wind where it stands (Wind), not at Low, where nothing leans.
 *
 * A map with none costs a frame one comparison. Allocates nothing per frame: which kind each landmark is and
 * its picture are made ready by whoever loaded the map (LandmarkSprites), what the painter keeps of a world is
 * set up as it is first drawn, and the textures are handed to the GPU in the frames after that one, never in
 * it (render/CLAUDE.md, *A world's first frame*).
 */
private[render] final class LandmarkPainter(ctx: RenderContext) {
  import ctx._
  import LandmarkPainter._

  // The world these are of, and for each of its landmarks: its kind (null for one no art is known for),
  // its texture, how opaque it is drawn, and where its emitters' counts begin
  private var world: WorldData = _
  private var defs = new Array[LandmarkDef](0)
  // ...each one's kind's place among the world's kinds, the kinds, the next of them to hand to the GPU, and how
  // many frames of the world have been drawn (its first hands the GPU nothing)
  private var kindAt = new Array[Int](0)
  private var kinds = new Array[LandmarkDef](0)
  private var nextKind = 0
  private var framesOfWorld = 0
  private var textures = new Array[GLTexture](0)
  private var masks = new Array[LandmarkMask](0)
  private var fade = new Array[Float](0)
  private var emitAt = new Array[Int](0)
  private var emitOwed = new Array[Float](0)
  // ...and this frame, how far its top leans with the wind (one that sways: LandmarkDef.sway)
  private var leans = new Array[Float](0)
  // This frame: where each landmark's anchor is on the screen, and the runs to draw, sorted by diagonal
  // (diagonal, landmark, run in one long each)
  private var sxs = new Array[Float](0)
  private var sys = new Array[Float](0)
  private var runs = new Array[Long](64)
  private var runCount = 0
  private var cursor = 0
  // Where the camera had the world last frame, and which world: what the anchored particles are moved by
  private var shiftedFor: WorldData = _
  private var lastCamX = 0.0
  private var lastCamY = 0.0

  /** A new world drawn: which kind each of its landmarks is and where each is solid (the map's, made by whoever
    * loaded it: LandmarkSprites.Plan), its kinds pinned and the last world's let go of. **Its textures are
    * handed to the GPU in the frames after this one, not in it** ([[handOver]]: render/CLAUDE.md, *A world's
    * first frame*), and the last world's given back there too; everything else of a landmark (its lights, what
    * it throws into the air, whether it hides us) is its own from this frame, as it was. */
  private def setWorld(w: WorldData): Unit = {
    world = w
    val n = w.landmarkCount
    val plan = LandmarkSprites.planOf(w)
    defs = java.util.Arrays.copyOf(plan.defs, n)
    kindAt = plan.kindAt
    kinds = plan.kinds
    nextKind = 0
    framesOfWorld = 0
    textures = new Array[GLTexture](n)
    masks = new Array[LandmarkMask](n)
    fade = Array.fill(n)(1f)
    emitAt = new Array[Int](n + 1)
    leans = new Array[Float](n)
    sxs = new Array[Float](n)
    sys = new Array[Float](n)
    LandmarkSprites.keepOnly(w)
    // Each kind's picture can be had (decoded by whoever loaded the map) and where it is solid: once a kind
    val had = new Array[Boolean](kinds.length)
    val kindMask = new Array[LandmarkMask](kinds.length)
    var k = 0
    while (k < kinds.length) { had(k) = LandmarkSprites.readied(kinds(k)); kindMask(k) = LandmarkSprites.mask(kinds(k)); k += 1 }
    var i = 0
    var emitters = 0
    while (i < n) {
      emitAt(i) = emitters
      val d = defs(i)
      if (d != null) {
        if (!had(kindAt(i))) defs(i) = null
        else { masks(i) = kindMask(kindAt(i)); emitters += d.emitters.length }
      }
      i += 1
    }
    emitAt(n) = emitters
    emitOwed = new Array[Float](emitters)
    // What the last world held of the GPU is let go of: whatever map the client keeps in hand (the zone
    // just left, a town's while we are in one of its buildings) can have its pictures made ready again
    client.nowDrawing(w)
  }

  /** The frames after a world's first: the textures of the landmarks in sight handed to the GPU (all of them,
    * in the second frame, behind a crossing's dark), and of the rest of the world's kinds one a frame until
    * every one is there, and a few of the last world's given back. */
  private def handOver(): Unit = {
    LandmarkSprites.giveBack(GiveBackAFrame)
    while (nextKind < kinds.length && LandmarkSprites.onGpu(kinds(nextKind))) nextKind += 1
    if (nextKind < kinds.length) { LandmarkSprites.texture(kinds(nextKind)); nextKind += 1 }
  }

  /** The frame's landmarks: which are in sight, their lights, what they throw into the air, whether each
    * hides us, and their runs in the order the depth pass will come to them. `(localX, localY)` is where we
    * are drawn. Before the depth pass, after the frame's camera and the lights' clearing. */
  def beginFrame(w: WorldData, dt: Float, localX: Double, localY: Double): Unit = {
    runCount = 0
    cursor = 0
    if (w ne world) setWorld(w)
    if (framesOfWorld < 2) framesOfWorld += 1
    // (the world's first frame hands the GPU nothing; the frames after, what is in sight and then the rest)
    val handing = framesOfWorld > 1
    if (handing) handOver()
    if (defs.length == 0) return
    // what rose from a landmark stays where it rose as the camera moves (a new world's is gone with it)
    if (w eq shiftedFor) combatParticles.shiftAnchored((camOffX - lastCamX).toFloat, (camOffY - lastCamY).toFloat)
    shiftedFor = w; lastCamX = camOffX; lastCamY = camOffY
    val lsx = worldToScreenX(localX, localY).toFloat
    val lsy = worldToScreenY(localX, localY).toFloat
    val localDiag = EntityCollector.diagonalOf(localX, localY)
    val ease = 1f - Math.exp(-Math.max(0f, dt) / FadeS).toFloat
    val windy = RenderQuality.wind && living
    val windT = Wind.seconds(frameTimeMs)
    var i = 0
    while (i < defs.length) {
      val d = defs(i)
      if (d != null) {
        val l = w.landmarkAt(i)
        val sx = worldToScreenX(l.x, l.y).toFloat
        val sy = worldToScreenY(l.x, l.y).toFloat
        sxs(i) = sx; sys(i) = sy
        val left = sx - d.ax; val top = sy - d.ay
        if (left < canvasW + Margin && left + d.w > -Margin && top < canvasH + Margin && top + d.h > -Margin) {
          val diag = l.x + l.y
          val hides = hidesUs(d, masks(i), lsx - left, lsy - top, localDiag - diag)
          fade(i) += ((if (hides) Faded else 1f) - fade(i)) * ease
          lights(d, sx, sy, l.x, l.y)
          if (d.emitters.length > 0) emit(d, i, sx, sy, dt)
          leans(i) = if (windy && d.sway != 0f) d.sway * Wind.lean(l.x.toFloat, l.y.toFloat, windT) else 0f
          // In sight: its texture handed over now if it isn't yet (never in the world's first frame)
          if (textures(i) == null && handing) {
            textures(i) = LandmarkSprites.texture(d)
            if (textures(i) == null) defs(i) = null
          }
          var r = 0
          while (textures(i) != null && r < d.runCount) {
            if (runCount == runs.length) runs = java.util.Arrays.copyOf(runs, runs.length * 2)
            runs(runCount) = ((diag + d.runDepth(r) + DiagBias).toLong << 24) | (i.toLong << 8) | r
            runCount += 1
            r += 1
          }
        } else fade(i) = 1f
      }
      i += 1
    }
    if (runCount > 1) java.util.Arrays.sort(runs, 0, runCount)
  }

  /** Every run on diagonal `v` or behind it not drawn yet: after the diagonal's blocks, before whoever stands
    * on it. */
  def drawThrough(v: Int): Unit = {
    if (cursor == runCount) return
    val through = (v + DiagBias).toLong
    while (cursor < runCount && (runs(cursor) >> 24) <= through) { drawRun(runs(cursor)); cursor += 1 }
  }

  /** The runs nearer than every diagonal the depth pass walked (a landmark standing below the screen's foot
    * that reaches up into it). */
  def drawRest(): Unit = {
    while (cursor < runCount) { drawRun(runs(cursor)); cursor += 1 }
  }

  private def drawRun(run: Long): Unit = {
    val i = ((run >> 8) & 0xFFFF).toInt
    val r = (run & 0xFF).toInt
    val d = defs(i)
    val tex = textures(i)
    val left = sxs(i) - d.ax; val top = sys(i) - d.ay
    val x0 = d.runX0(r); val x1 = d.runX1(r)
    // The picture is the landmark, and to its right its glow if it has one
    val across = if (d.glow != null) 0.5f / d.w else 1f / d.w
    val u0 = x0 * across; val u1 = x1 * across
    val a = fade(i)
    // One that moves: its pictures lie one under the other in its file, shown in turn, each landmark in its
    // own time
    val frame = d.frameAt(frameTimeMs, i * 977L)
    val v0 = frame.toFloat / d.frames; val v1 = (frame + 1).toFloat / d.frames
    // One that sways: its picture sheared about its anchor's line, the top over by its lean and what is
    // under the line a little the other way, every run alike so they still meet
    val lean = leans(i)
    val topX = lean; val footX = if (lean == 0f) 0f else lean * (1f - d.h.toFloat / d.ay)
    beginSprites()
    spriteBatch.drawQuad(tex,
      left + x0 + topX, top, u0, v0,
      left + x1 + topX, top, u1, v0,
      left + x1 + footX, top + d.h, u1, v1,
      left + x0 + footX, top + d.h, u0, v1,
      1f, 1f, 1f, a)
    val g = d.glow
    if (g != null) {
      // each landmark in its own time, by where it stands
      val phase = (frameTimeMs + i * 977L) % g.periodMs
      val k = g.lo + (g.hi - g.lo) * (0.5f - 0.5f * Math.cos(phase * (2 * Math.PI / g.periodMs)).toFloat)
      if (k > 0.004f) {
        if (g.additive) spriteBatch.setAdditiveBlend(true)
        spriteBatch.drawQuad(tex,
          left + x0 + topX, top, 0.5f + u0, v0,
          left + x1 + topX, top, 0.5f + u1, v0,
          left + x1 + footX, top + d.h, 0.5f + u1, v1,
          left + x0 + footX, top + d.h, 0.5f + u0, v1,
          1f, 1f, 1f, k * a)
        if (g.additive) spriteBatch.setAdditiveBlend(false)
      }
    }
  }

  /** Its lights, to the light map: each in its own time, by the cell the landmark stands on. */
  private def lights(d: LandmarkDef, sx: Float, sy: Float, wx: Int, wy: Int): Unit = {
    var k = 0
    while (k < d.lights.length) {
      val l = d.lights(k)
      val t = animationTick + wx * 2.3 + wy * 1.7 + k * 5.1
      val move = (l.mode: @scala.annotation.switch) match {
        case LandmarkDef.Pulse => (0.8 + 0.2 * Math.sin(t * 0.04)).toFloat
        case LandmarkDef.Flicker => (0.85 + 0.1 * Math.sin(t * 0.13) + 0.05 * Math.sin(t * 0.31 + 1.3)).toFloat
        case LandmarkDef.Spark => (0.9 + 0.05 * Math.sin(t * 0.05) + (if (Math.sin(t * 0.31) > 0.95) 0.35 else 0.0)).toFloat
        case _ => 1f
      }
      lightSystem.addLight(sx + l.x, sy + l.y, l.width, l.r, l.g, l.b, l.strength * move)
      k += 1
    }
  }

  /** What it throws into the air this frame: each emitter owed `rate` particles a second. */
  private def emit(d: LandmarkDef, i: Int, sx: Float, sy: Float, dt: Float): Unit = {
    var k = 0
    while (k < d.emitters.length) {
      val e = d.emitters(k)
      val slot = emitAt(i) + k
      emitOwed(slot) = Math.min(MostOwed, emitOwed(slot) + e.rate * RenderQuality.particleScale * dt)
      while (emitOwed(slot) >= 1f) {
        emitOwed(slot) -= 1f
        val px = sx + e.x + (rng.nextFloat() - 0.5f) * 2f * e.spreadX
        val py = sy + e.y + (rng.nextFloat() - 0.5f) * 2f * e.spreadY
        val light = projectileLights
        (e.what: @scala.annotation.switch) match {
          case LandmarkDef.Sparks =>
            combatParticles.emit(px, py, (rng.nextFloat() - 0.5f) * 26f, -(22f + rng.nextFloat() * 40f),
              plife = 0.7f + rng.nextFloat() * 0.7f, pr = e.r, pg = e.g, pb = e.b, palpha = 0.95f,
              psize = 1.6f + rng.nextFloat() * 1.6f, pgravity = -8f, pdrag = 0.6f, additive = light,
              pkind = ParticleSystem.KIND_SPARK, anchored = true)
          case LandmarkDef.Embers =>
            combatParticles.emit(px, py, (rng.nextFloat() - 0.5f) * 14f, -(12f + rng.nextFloat() * 22f),
              plife = 1.1f + rng.nextFloat() * 1.1f, pr = e.r, pg = e.g, pb = e.b, palpha = 0.85f,
              psize = 1.3f + rng.nextFloat() * 1.2f, pgravity = -6f, pdrag = 0.3f, additive = light,
              pkind = ParticleSystem.KIND_STREAK, anchored = true)
          case LandmarkDef.Mist =>
            combatParticles.emit(px, py, (rng.nextFloat() - 0.5f) * 10f, -(3f + rng.nextFloat() * 8f),
              plife = 1.6f + rng.nextFloat() * 1.4f, pr = e.r, pg = e.g, pb = e.b, palpha = 0.22f,
              psize = 7f + rng.nextFloat() * 7f, pgravity = -2f, pdrag = 0.5f, shrink = false, soft = true,
              pkind = ParticleSystem.KIND_SMOKE, anchored = true)
          case LandmarkDef.Falls =>
            combatParticles.emit(px, py, (rng.nextFloat() - 0.5f) * 4f, 60f + rng.nextFloat() * 40f,
              plife = 0.5f + rng.nextFloat() * 0.4f, pr = e.r, pg = e.g, pb = e.b, palpha = 0.6f,
              psize = 1.4f + rng.nextFloat() * 1.2f, pgravity = 160f, shrink = false,
              pkind = ParticleSystem.KIND_RAIN, anchored = true)
          case LandmarkDef.Petals =>
            combatParticles.emit(px, py, 6f + (rng.nextFloat() - 0.5f) * 14f, 10f + rng.nextFloat() * 12f,
              plife = 2.2f + rng.nextFloat() * 1.6f, pr = e.r, pg = e.g, pb = e.b, palpha = 0.9f,
              psize = 2.2f + rng.nextFloat() * 1.4f, pgravity = 3f, pdrag = 0.2f, shrink = false,
              pkind = ParticleSystem.KIND_PETAL, anchored = true)
          case LandmarkDef.Wisps =>
            combatParticles.emit(px, py, (rng.nextFloat() - 0.5f) * 5f, -(14f + rng.nextFloat() * 14f),
              plife = 1.4f + rng.nextFloat() * 1.2f, pr = e.r, pg = e.g, pb = e.b, palpha = 0.7f,
              psize = 2.4f + rng.nextFloat() * 2.2f, pgravity = -3f, pdrag = 0.2f, additive = light, soft = true, anchored = true)
          case _ => // Motes
            combatParticles.emit(px, py, (rng.nextFloat() - 0.5f) * 9f, -(2f + rng.nextFloat() * 7f),
              plife = 1.8f + rng.nextFloat() * 1.8f, pr = e.r, pg = e.g, pb = e.b, palpha = 0.8f,
              psize = 1.2f + rng.nextFloat() * 1.3f, pgravity = -1f, pdrag = 0.3f, additive = light,
              pkind = if (rng.nextFloat() < 0.3f) ParticleSystem.KIND_SPARK else ParticleSystem.KIND_AUTO, anchored = true)
        }
      }
      k += 1
    }
  }
}

private[render] object LandmarkPainter {
  /**
   * Whether a landmark hides us: we stand at (x, y) in its picture's units (our feet), `behind` diagonals from
   * its anchor's. We are behind the strip over where we stand, inside the part of its picture that can hide
   * anyone (`body`), and its picture is solid over a good part of a box our size ([[HideShare]]: `mask`, or
   * all of `body` for a picture whose mask isn't known). Standing in an arch's opening, under a belly or between
   * legs, the picture is clear over us: we are seen through it, and it needn't fade.
   */
  def hidesUs(d: LandmarkDef, mask: LandmarkMask, x: Float, y: Float, behind: Int): Boolean =
    x + BodyHalf > d.body(0) && x - BodyHalf < d.body(2) && y > d.body(1) && y - BodyTall < d.body(3) &&
      behind < d.depthAt(x) &&
      (mask == null || mask.share(x - BodyHalf, y - BodyTall, x + BodyHalf, y) >= HideShare)

  /** How opaque a landmark is drawn while it hides us. */
  val Faded = 0.34f
  /** How much of a box our size its picture has to cover for it to hide us. */
  val HideShare = 0.3f
  /** How quickly it fades and comes back: two thirds of the way in this many seconds. */
  private val FadeS = 0.14f
  /** How much of us has to be under its art for it to hide us: half our width either side of where we stand,
    * and our height above it. */
  private val BodyHalf = 9f
  private val BodyTall = 40f
  /** How far past the screen's edge a landmark's art may be and still have its lights and particles made. */
  private val Margin = 60f
  /** Added to a diagonal so it sorts as a positive number. */
  private val DiagBias = 1 << 16
  /** An emitter owes no more than this many particles at once (a frame after a long one). */
  private val MostOwed = 6f
  /** How many of the last world's landmarks' textures are given back to the GPU a frame. */
  private val GiveBackAFrame = 4
}
