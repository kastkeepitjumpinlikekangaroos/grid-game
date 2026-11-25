package com.gridgame.client.render

import org.junit.Assert._
import org.junit.Test

/** A paragraph broken into lines for a card (render/TextLines): at spaces, between the characters of
  * a script written without them, never before a mark that closes a clause, and never inside a word. */
class TextLinesTest {
  // Every character as wide as the next: ten units
  private val measure: String => Float = s => s.length * 10f

  @Test def wordsAreBrokenAtSpacesAndNeverInside(): Unit = {
    val lines = TextLines.break("The fields beyond the walls are overrun", 120f, measure)
    assertEquals(Seq("The fields", "beyond the", "walls are", "overrun"), lines.toSeq)
    assertTrue(lines.forall(l => measure(l) <= 120f))
    assertEquals("the same words, in order", "The fields beyond the walls are overrun", lines.mkString(" "))
    // A word wider than the box has a line to itself and runs over
    assertEquals(Seq("a", "considerable", "sum"), TextLines.break("a considerable sum", 50f, measure).toSeq)
    assertEquals(Seq("one line"), TextLines.break("one line", 500f, measure).toSeq)
    assertEquals(0, TextLines.break("", 100f, measure).length)
    assertEquals(0, TextLines.break(null, 100f, measure).length)
  }

  @Test def aScriptWithoutSpacesIsBrokenBetweenItsCharactersButNotBeforeAClosingMark(): Unit = {
    val text = "城墙外的田地被占了。巨鼠，个头像猎犬。"
    val lines = TextLines.break(text, 50f, measure)
    assertEquals("nothing lost, nothing added", text, lines.mkString)
    assertTrue(s"no line begins with a mark that closes a clause: ${lines.toSeq}", lines.forall(l => !"，。！？、".contains(l.head)))
    assertTrue("each within the box, but for a closing mark kept with what it follows", lines.forall(l => measure(l) <= 60f))
    assertTrue(lines.length >= 4)
    // Latin words among them stay whole
    val mixed = TextLines.break("按 F7 切换画质设置", 40f, measure)
    assertTrue(mixed.toSeq.toString, mixed.contains("F7") || mixed.exists(_.contains("F7")))
    assertFalse(mixed.exists(l => l == "F" || l.startsWith("7")))
    // Korean is written with spaces, and broken at them
    assertEquals(Seq("쥐들은 오솔길", "너머 밭에"), TextLines.break("쥐들은 오솔길 너머 밭에", 80f, measure).toSeq)
  }

  @Test def aCardBreaksItsWordsOnce(): Unit = {
    val lines = new TextLines
    val text = "The fields beyond the walls are overrun"
    val key = new Object
    var measured = 0
    val counting: String => Float = s => { measured += 1; measure(s) }
    val first = lines.wrap(text, 120f, key, counting)
    val count = measured
    assertTrue(count > 0)
    assertSame("the same lines, nothing measured again", first, lines.wrap(text, 120f, key, counting))
    assertEquals(count, measured)
    // Another width, other words or another font: made again
    assertNotSame(first, lines.wrap(text, 200f, key, counting))
    assertEquals(Seq("Other words"), lines.wrap("Other words", 200f, key, counting).toSeq)
    assertTrue(measured > count)
  }
}
