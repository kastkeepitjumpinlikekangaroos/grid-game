package com.gridgame.client.render

import com.gridgame.client.gl.GLTexture
import com.gridgame.common.model.WorldData

import java.nio.ByteBuffer

/**
 * The landmarks' art on the GPU (LandmarkDef; world/LandmarkPainter draws it): a texture a kind, each made
 * from its own picture under `sprites/landmarks/` and kept only while the map being drawn has that kind
 * standing in it, so what they cost in graphics memory is one zone's few and not the world's.
 *
 * **A picture is read and made ready off the render thread, by whoever loads the map** ([[prepare]], which
 * `TerrainTables.prepare` calls: the packet thread as the server names a map, the thread that loads the
 * next zone ahead of a gate): the file read and decoded, its clear texels given the colour of the art beside
 * them (so no dark fringe where it is filtered or halved), and its two halvings worked out; and which kind each
 * landmark is ([[Plan]]). The render thread only hands those to the GPU, and **not in a world's first frame**
 * ([[keepOnly]] as it is first drawn, then [[texture]] in the frames after it: what is in sight in the second,
 * the rest one a frame; render/CLAUDE.md, *A world's first frame*): a few megabytes copied, where reading and
 * decoding a picture this big is tens of milliseconds, a frame and more, and a zone's twenty kinds handed over
 * in its first frame were 3 to 5 ms of it. A kind nobody made ready (a dev tool's map, or one let go of in the
 * moment below) is read when it is asked for ([[readied]]), in that frame.
 *
 * **Each kind is a slot, and a slot is only ever changed under its own lock**: decoded (by either thread),
 * handed to the GPU (the render thread's), or let go of. What the loader made ready for a zone nobody went
 * into is let go of by its next [[prepare]], but never a kind of the world being drawn, which the render
 * thread pins as it changes worlds: the loader is often making ready the zone just left (its gate is a few
 * cells behind whoever just came through) while the render thread hands the new zone's pictures to the GPU.
 * Let go of before it was pinned (a frame's race), a picture is read again in the frame that wants it.
 *
 * Filtered as the terrain and the characters are, linearly through two halvings: a landmark is a texel a
 * pixel at High on a HiDPI screen and a third of that at Low.
 */
object LandmarkSprites {
  private val MipLevels = 2

  private final class Slot(val kind: String) {
    // The picture's levels, decoded and waiting for the GPU (null once they are there, or let go of)
    var levels: Array[ByteBuffer] = _
    var w = 0
    var h = 0
    var texture: GLTexture = _
    // Where its picture is solid (LandmarkMask), made as it is decoded and kept with its texture
    var mask: LandmarkMask = _
    var failed = false
    // A kind of the world the render thread draws (keepOnly): nobody else lets it go
    var pinned = false
  }

  private val slots = new java.util.HashMap[String, Slot]()

  private def slotOf(kind: String): Slot = slots.synchronized {
    var s = slots.get(kind)
    if (s == null) { s = new Slot(kind); slots.put(kind, s) }
    s
  }

  private def allSlots: Array[Slot] = slots.synchronized(slots.values().toArray(new Array[Slot](0)))

  private def kindsOf(world: WorldData): java.util.HashSet[String] = {
    val out = new java.util.HashSet[String]()
    var i = 0
    while (i < world.landmarkCount) { out.add(world.landmarkAt(i).kind); i += 1 }
    out
  }

  /**
   * Which kind each of a map's landmarks is, found once a map with the map ([[planOf]], which [[prepare]]
   * makes: the loaders' thread for a zone ahead of a gate) and kept by it (`WorldData.kept`): each landmark's
   * kind (null for one no art is known for), the kinds standing in it, each once in the order first met, and
   * each landmark's place among those. A zone four times as wide has three hundred landmarks and curios, each
   * found by its name: worked out in a world's first frame it was a part of that frame.
   */
  final class Plan(world: WorldData) {
    val defs: Array[LandmarkDef] = Array.tabulate(world.landmarkCount) { i =>
      val d = LandmarkDefs.of(world.landmarkAt(i).kind)
      if (d == null) System.err.println(s"LandmarkSprites: no landmark called '${world.landmarkAt(i).kind}'")
      d
    }
    val kinds: Array[LandmarkDef] = defs.filter(_ != null).distinct
    /** Each landmark's kind's place in [[kinds]], -1 for none. */
    val kindAt: Array[Int] = defs.map(d => if (d == null) -1 else kinds.indexOf(d))
  }

  /** A map's [[Plan]]: made now if nobody has, waited for if someone is. From any thread. */
  def planOf(world: WorldData): Plan = {
    val slot = world.kept(PlanKey)
    slot.synchronized {
      if (slot.value == null) slot.value = new Plan(world)
      slot.value.asInstanceOf[Plan]
    }
  }
  private object PlanKey

  /** Whether a map's plan is made (for the tests). */
  private[render] def planReady(world: WorldData): Boolean = {
    val slot = world.kept(PlanKey)
    slot.synchronized(slot.value != null)
  }

  /** Every kind of landmark standing in `world`, read and made ready for the GPU, and which is which: from
    * any thread. What was made ready for another map and never drawn is let go, but nothing of the world being
    * drawn. */
  def prepare(world: WorldData): Unit = {
    if (world.landmarkCount == 0) return
    planOf(world)
    val wanted = kindsOf(world)
    for (s <- allSlots if !wanted.contains(s.kind)) s.synchronized {
      if (!s.pinned && s.texture == null) { freeLevels(s); s.mask = null }
    }
    val kinds = wanted.iterator()
    while (kinds.hasNext) {
      val d = LandmarkDefs.of(kinds.next())
      if (d != null) {
        val s = slotOf(d.kind)
        s.synchronized { if (s.texture == null && s.levels == null && !s.failed) decode(d, s) }
      }
    }
  }

  private def decode(d: LandmarkDef, slot: Slot): Unit = {
    try {
      GLTexture.decode(LandmarkDefs.Dir + d.file) { (px, w, h) =>
        val halves = if (d.glow != null) 2 else 1
        val scale = LandmarkDefs.scale
        // one that moves has its pictures one under the other (LandmarkDef.frames)
        if (w != d.w * scale * halves || h != d.h * scale * d.frames)
          throw new RuntimeException(s"${d.file} is ${w}x$h, not ${d.w * scale * halves}x${d.h * scale * d.frames}")
        if ((w / halves) % (1 << MipLevels) != 0 || (h / d.frames) % (1 << MipLevels) != 0)
          throw new RuntimeException(s"${d.file} is ${w}x$h: each picture must halve $MipLevels times")
        val levels = new Array[ByteBuffer](MipLevels + 1)
        levels(0) = GLTexture.copyPixels(px)
        slot.mask = LandmarkMask.of(px, w, h, d.w, d.h, scale)
        // as far as the last halving and a linear sample of it reach; the landmark and its glow each a cell
        GLTexture.padTransparentRings(levels(0), w, h, w / halves, h / d.frames, 2 << MipLevels)
        var level = 1
        while (level <= MipLevels) {
          val lw = w >> level; val lh = h >> level
          levels(level) = GLTexture.allocPixels(lw * lh * 4)
          GLTexture.halve(levels(level - 1), lw * 2, lh * 2, levels(level))
          level += 1
        }
        slot.w = w; slot.h = h
        slot.levels = levels
      }
    } catch {
      case e: Exception =>
        System.err.println(s"LandmarkSprites: ${d.kind}: ${e.getMessage}")
        slot.failed = true
    }
  }

  /** The kind's texture, handed to the GPU now if it hasn't been (and read now, if nobody made it ready), or
    * null if its picture can't be had. The render thread's. */
  def texture(d: LandmarkDef): GLTexture = {
    val slot = slotOf(d.kind)
    slot.synchronized {
      if (slot.texture == null && !slot.failed) {
        if (slot.levels == null) decode(d, slot)
        if (slot.levels != null) {
          val tex = GLTexture.allocate(slot.w, slot.h, MipLevels)
          var level = 0
          while (level <= MipLevels) {
            GLTexture.upload(tex, level, 0, 0, slot.w >> level, slot.h >> level, slot.levels(level))
            level += 1
          }
          slot.texture = tex
          freeLevels(slot)
        }
      }
      slot.texture
    }
  }

  /** Where the kind's picture is solid, once it has been decoded (after [[readied]] or [[texture]]), or null.
    * The render thread's. */
  def mask(d: LandmarkDef): LandmarkMask = {
    val slot = slotOf(d.kind)
    slot.synchronized(slot.mask)
  }

  /** Whether the kind's picture can be had: decoded and waiting for the GPU, or on it, with its mask (read
    * now, on the render thread, if nobody made it ready: a dev tool's map, or one let go of in a frame's race).
    * Nothing goes to the GPU. The render thread's, as a world is first drawn. */
  def readied(d: LandmarkDef): Boolean = {
    val slot = slotOf(d.kind)
    slot.synchronized {
      if (slot.texture == null && slot.levels == null && !slot.failed) decode(d, slot)
      !slot.failed
    }
  }

  /** Whether the kind's texture is on the GPU already. */
  def onGpu(d: LandmarkDef): Boolean = {
    val slot = slotOf(d.kind)
    slot.synchronized(slot.texture != null || slot.failed)
  }

  // Textures of kinds no longer drawn, waiting to be given back a few a frame (giveBack): the render thread's
  private val toGiveBack = new java.util.ArrayDeque[GLTexture]()

  /** The world drawn is now `world`: its kinds pinned, and every other kind's picture let go of and its
    * texture taken from it, to be given back to the GPU over the frames that follow ([[giveBack]]): a world's
    * first frame takes nothing back, as it hands nothing over (render/CLAUDE.md, *A world's first frame*). The
    * render thread's, as a new world is first drawn (one with no landmarks too). */
  def keepOnly(world: WorldData): Unit = {
    val wanted = kindsOf(world)
    for (s <- allSlots) s.synchronized {
      s.pinned = wanted.contains(s.kind)
      if (!s.pinned) {
        if (s.texture != null) { toGiveBack.add(s.texture); s.texture = null }
        freeLevels(s)
        s.mask = null
      }
    }
  }

  /** Up to `n` of the textures let go of given back to the GPU. The render thread's, once a frame. */
  def giveBack(n: Int): Unit = {
    var k = 0
    while (k < n && !toGiveBack.isEmpty) { toGiveBack.poll().dispose(); k += 1 }
  }

  /** Whether a kind's picture is decoded and waiting for the GPU, or on it: for the tests. */
  private[render] def ready(kind: String): Boolean = {
    val s = slots.synchronized(slots.get(kind))
    s != null && s.synchronized(s.levels != null || s.texture != null)
  }

  // Its lock held
  private def freeLevels(slot: Slot): Unit = {
    if (slot.levels != null) {
      slot.levels.foreach(b => if (b != null) GLTexture.freePixels(b))
      slot.levels = null
    }
  }

  /** Everything given back: the render thread's, as the renderer goes. */
  def dispose(): Unit = {
    giveBack(Int.MaxValue)
    for (s <- allSlots) s.synchronized {
      if (s.texture != null) { s.texture.dispose(); s.texture = null }
      freeLevels(s)
      s.mask = null
      s.pinned = false
    }
    slots.synchronized(slots.clear())
  }
}
