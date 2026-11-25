package com.gridgame.client.render

import scala.collection.mutable.ArrayBuffer

/**
 * A paragraph broken into lines no wider than a box, for the HUD's cards that have sentences in them
 * (a quest giver's words: hud/QuestPanelPainter). Broken at spaces; and between any two characters of
 * a script written without them (Chinese, Japanese), but never before a mark that closes a clause, so
 * no line begins with a comma or a full stop. A word wider than the box has a line to itself and runs
 * over: nothing here cuts a word.
 *
 * `wrap` keeps what it last made, so a card drawn every frame breaks its words once.
 */
final class TextLines {
  private var forText: String = _
  private var forWidth = 0f
  private var forMeasure: AnyRef = _
  private var made: Array[String] = TextLines.None

  /** `text` in lines no wider than `maxWidth` as `measure` measures them (by `key`, whatever stands
    * for how it measures: the font): made again only when one of the three changes. */
  def wrap(text: String, maxWidth: Float, key: AnyRef, measure: String => Float): Array[String] = {
    if ((text ne forText) || maxWidth != forWidth || (key ne forMeasure)) {
      forText = text; forWidth = maxWidth; forMeasure = key
      made = TextLines.break(text, maxWidth, measure)
    }
    made
  }
}

object TextLines {
  private val None = new Array[String](0)

  // Written without spaces, so broken anywhere: Han, kana, their punctuation and the full-width
  // forms. (Hangul is written with spaces between words, and is broken at them.)
  private def breaksAnywhere(c: Char): Boolean =
    (c >= 0x2E80 && c <= 0x312F) || (c >= 0x3190 && c <= 0x9FFF) || (c >= 0xFF00 && c <= 0xFFEF)

  // A mark that closes a clause or a bracket: it stays with what it follows
  private def closes(c: Char): Boolean = "，。！？、；：）」』》〉】,.!?;:)".indexOf(c) >= 0

  /** `text` in lines no wider than `maxWidth`, as `measure` measures a string. */
  def break(text: String, maxWidth: Float, measure: String => Float): Array[String] = {
    if (text == null || text.isEmpty) return None
    // Its pieces, each with whether a space came before it: a word, or one character of a script
    // written without spaces (with any closing marks that follow it)
    val pieces = ArrayBuffer[(String, Boolean)]()
    val piece = new StringBuilder
    var spaced = false
    var pendingSpace = false
    def end(): Unit = if (piece.nonEmpty) { pieces += ((piece.toString, spaced)); piece.clear() }
    var i = 0
    while (i < text.length) {
      val c = text.charAt(i)
      if (c == ' ' || c == '\n') { end(); pendingSpace = true }
      else {
        val startsNew = piece.isEmpty || (!closes(c) && (breaksAnywhere(c) || breaksAnywhere(piece.charAt(piece.length - 1))))
        if (startsNew) { end(); spaced = pendingSpace; pendingSpace = false }
        piece.append(c)
      }
      i += 1
    }
    end()
    val lines = ArrayBuffer[String]()
    val line = new StringBuilder
    pieces.foreach { case (p, space) =>
      if (line.isEmpty) line.append(p)
      else {
        val joined = line.toString + (if (space) " " else "") + p
        if (measure(joined) <= maxWidth) { line.clear(); line.append(joined) }
        else { lines += line.toString; line.clear(); line.append(p) }
      }
    }
    if (line.nonEmpty) lines += line.toString
    lines.toArray
  }
}
