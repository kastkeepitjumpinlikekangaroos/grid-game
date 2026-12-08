package com.gridgame.client.gl

/**
 * Which texture unit each texture the sprites waiting in a [[DrawStream]] sample is on: up to `count`
 * textures between them, each on a unit of its own, so a sprite of the tile atlas, one of the characters'
 * atlas and one of the items' (the depth pass, all through it) go in one draw call, where each change of
 * texture used to be one (gl/CLAUDE.md, *A draw samples up to four textures*). No GL: the stream binds them
 * as it draws. Asked for a texture, it gives the unit the texture is on already, or the first one free;
 * with every unit taken by another, none (-1), and the stream draws what is waiting first and asks again.
 */
private[gl] final class TextureUnits(val count: Int) {
  private val on = new Array[AnyRef](count)

  /** The unit `t` is sampled on, given the first one free if it isn't on one yet; -1 when all are taken. */
  def unitFor(t: AnyRef): Int = {
    var free = -1
    var k = 0
    while (k < count) {
      val s = on(k)
      if (s eq t) return k
      if (s == null && free < 0) free = k
      k += 1
    }
    if (free >= 0) on(free) = t
    free
  }

  /** What unit `k` is to have bound when what is waiting is drawn (null: nothing waiting samples it). */
  def at(k: Int): AnyRef = on(k)

  /** `t` on unit `k` again (what was waiting was drawn in the middle of a sprite, which goes on with the
    * unit its vertices already name). */
  def put(k: Int, t: AnyRef): Unit = on(k) = t

  /** How many units are taken. */
  def inUse: Int = {
    var n = 0
    var k = 0
    while (k < count) { if (on(k) != null) n += 1; k += 1 }
    n
  }

  /** The texture on a unit when only one is taken, wherever it is; null when none is, or more than one. */
  def only: AnyRef = {
    var t: AnyRef = null
    var k = 0
    while (k < count) {
      if (on(k) != null) { if (t != null) return null; t = on(k) }
      k += 1
    }
    t
  }

  /** Nothing waiting: every unit free. */
  def clear(): Unit = {
    var k = 0
    while (k < count) { on(k) = null; k += 1 }
  }
}
