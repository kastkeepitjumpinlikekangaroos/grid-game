package com.gridgame.client.gl

import org.junit.Assert._
import org.junit.Test

/**
 * Which unit each texture the waiting sprites of a DrawStream sample is on (TextureUnits): up to four
 * textures share a draw call, each on a unit of its own, where every change of texture used to be a draw
 * (gl/CLAUDE.md, *A draw samples up to four textures*).
 */
class TextureUnitsTest {
  private val tiles, characters, items, wildlife, glyphs = new Object

  @Test def eachTextureTakesTheFirstUnitFreeAndKeepsIt(): Unit = {
    val u = new TextureUnits(4)
    assertEquals(0, u.unitFor(tiles))
    assertEquals(1, u.unitFor(characters))
    // the depth pass going back and forth between a wall and someone standing by it: no new unit, no draw
    assertEquals(0, u.unitFor(tiles))
    assertEquals(1, u.unitFor(characters))
    assertEquals(2, u.unitFor(items))
    assertEquals(3, u.unitFor(wildlife))
    assertEquals(0, u.unitFor(tiles))
    assertSame(items, u.at(2))
    assertEquals(4, u.inUse)
  }

  @Test def aFifthTextureFindsNoUnitUntilWhatIsWaitingIsDrawn(): Unit = {
    val u = new TextureUnits(4)
    Seq(tiles, characters, items, wildlife).foreach(u.unitFor)
    assertEquals(-1, u.unitFor(glyphs))
    // asking takes nothing from the four
    assertEquals(3, u.unitFor(wildlife))
    u.clear()
    assertNull(u.at(1))
    assertEquals(0, u.inUse)
    assertEquals(0, u.unitFor(glyphs))
    assertEquals(1, u.unitFor(tiles))
  }

  @Test def withOneUnitEveryOtherTextureIsADraw(): Unit = {
    // a stream with no program for several textures: as every stream drew before
    val u = new TextureUnits(1)
    assertEquals(0, u.unitFor(tiles))
    assertEquals(0, u.unitFor(tiles))
    assertEquals(-1, u.unitFor(characters))
    u.clear()
    assertEquals(0, u.unitFor(characters))
  }

  @Test def oneTextureIsDrawnByTheProgramForOneWhereverItsUnit(): Unit = {
    // DrawStream.reserve draws what is waiting when the staging memory is full, mid-sprite: the sprite's
    // texture goes back on the unit its vertices already name, and is the only one taken
    val u = new TextureUnits(4)
    Seq(tiles, characters, items).foreach(u.unitFor)
    assertNull(u.only)
    u.clear()
    u.put(2, items)
    assertEquals(1, u.inUse)
    assertSame(items, u.only)
    assertEquals(2, u.unitFor(items))
    assertEquals(0, u.unitFor(characters))
    assertNull(u.only)
  }
}
