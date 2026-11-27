package com.gridgame.client.render

import org.junit.Assert._
import org.junit.Test

/**
 * Which character's sheet sits where in the character atlas (SheetSlots): a slot for every character
 * met, the atlas growing to hold them, and, as tall as it gets, the slot of whoever was drawn longest
 * ago. A walk through the MMO's world meets more characters than the atlas has slots; the one past
 * its last slot used to be refused for good, and was never drawn.
 */
class SheetSlotsTest {
  // Eight a row, two rows growing to eight, as the atlas has: 16, 32, 64 slots
  private def slots = new SheetSlots(8, 2, 8, 128)

  @Test def everyCharacterMetHasASlotOfItsOwn(): Unit = {
    val s = slots
    assertEquals(0, s.rows)
    val taken = (0 until 16).map(id => s.take(id, frame = 1, evictAfter = 60))
    assertEquals((0 until 16).toSet, taken.toSet)
    assertEquals(2, s.rows)
    (0 until 16).foreach(id => assertEquals(id, s.ownerOf(s.slotOf(id))))
    assertFalse("nothing to move in an atlas that hasn't grown", s.isMoving)
  }

  @Test def aFullAtlasGrowsAndWhatItHeldWaitsToBeMoved(): Unit = {
    val s = slots
    (0 until 16).foreach(id => s.take(id, 1, 60))
    val slot = s.take(16, 2, 60)
    assertEquals("twice the rows", 4, s.rows)
    assertTrue("a slot of the bigger atlas's", slot >= 16 && slot < 32)
    assertEquals(-1, s.lastEvicted)
    // Every sheet the smaller atlas held is to be moved, each in the slot it had; the newcomer isn't
    assertTrue(s.isMoving)
    (0 until 16).foreach { id => assertTrue(s.awaitsMove(id)); assertTrue(s.slotOf(id) < 16) }
    assertFalse(s.awaitsMove(16))
    (0 until 15).foreach(id => assertTrue(s.moved(id)))
    assertTrue("until the last of them is", s.isMoving)
    assertTrue(s.moved(15))
    assertFalse(s.isMoving)
    assertFalse("moved once", s.moved(15))
  }

  @Test def itDoesNotGrowAgainWhileItIsStillMoving(): Unit = {
    val s = slots
    (0 until 16).foreach(id => s.take(id, 1, 60))
    (16 until 32).foreach(id => assertTrue(s.take(id, 2, 60) >= 0))
    assertEquals(4, s.rows)
    // Full again, the first sixteen not yet moved: no slot, nobody's taken, and no taller
    assertEquals(-1, s.take(32, 500, 60))
    assertEquals(4, s.rows)
    assertEquals(-1, s.lastEvicted)
    assertEquals(-1, s.slotOf(32))
    (0 until 16).foreach(s.moved)
    assertTrue("once they are, it grows", s.take(32, 501, 60) >= 32)
    assertEquals(8, s.rows)
  }

  @Test def aSheetDroppedWhileItWaitsIsNotWaitedFor(): Unit = {
    val s = slots
    (0 until 16).foreach(id => s.take(id, 1, 60))
    s.take(16, 2, 60)
    (0 until 15).foreach(s.moved)
    val freed = s.slotOf(15)
    s.drop(15)
    assertFalse(s.isMoving)
    assertEquals(-1, s.slotOf(15))
    assertEquals(-1, s.ownerOf(freed))
    assertEquals("its slot is the next one's", freed, s.take(40, 3, 60))
  }

  // The atlas as tall as it gets and full, everyone in it last drawn on the frame of their number
  private def full: SheetSlots = {
    val s = slots
    (0 until 64).foreach { id =>
      s.take(id, id + 1, 60)
      // (moved as it grows, so that it can grow again)
      if (s.isMoving) (0 until 64).foreach(s.moved)
    }
    assertEquals(8, s.rows)
    (0 until 64).foreach(id => s.touch(id, id + 1))
    s
  }

  @Test def theSixtyFifthCharacterTakesTheSlotOfWhoeverWasDrawnLongestAgo(): Unit = {
    val s = full
    s.touch(0, 900)   // the first one met is on the screen still
    val slot = s.take(100, frame = 1000, evictAfter = 60)
    assertTrue("a slot is found", slot >= 0)
    assertEquals("the one drawn longest ago gives up theirs", 1, s.lastEvicted)
    assertEquals(-1, s.slotOf(1))
    assertEquals(100, s.ownerOf(slot))
    assertEquals(slot, s.slotOf(100))
    assertEquals("no taller", 8, s.rows)
    assertFalse(s.isMoving)
    // and the one after takes the next longest
    s.take(101, 1000, 60)
    assertEquals(2, s.lastEvicted)
  }

  @Test def nobodyDrawnJustNowGivesUpTheirSlot(): Unit = {
    val s = full
    (0 until 64).foreach(id => s.touch(id, 1000 - (id % 30)))   // all within half a second
    assertEquals("sixty-four on the screen: the next waits", -1, s.take(100, 1000, 60))
    assertEquals(-1, s.lastEvicted)
    assertEquals(-1, s.slotOf(100))
    (0 until 64).foreach(id => assertTrue(s.slotOf(id) >= 0))
    // A renderer of single frames takes anyone not in this frame, and nobody who is
    (0 until 64).foreach(id => s.touch(id, 1000))
    assertEquals(-1, s.take(100, 1000, evictAfter = 1))
    s.touch(5, 999)
    assertTrue(s.take(100, 1000, evictAfter = 1) >= 0)
    assertEquals(5, s.lastEvicted)
  }

  @Test def clearedItIsEmpty(): Unit = {
    val s = full
    s.clear()
    assertEquals(0, s.rows)
    (0 until 64).foreach(id => assertEquals(-1, s.slotOf(id)))
    assertEquals(0, s.take(7, 1, 60))
    assertEquals(2, s.rows)
  }
}
