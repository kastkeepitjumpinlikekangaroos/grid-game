package com.gridgame.client.render

import com.gridgame.common.model.Pet
import org.junit.Assert._
import org.junit.Test

import java.io.{File, FileReader}
import javax.imageio.ImageIO

/** The pets' sheet against the index scripts/generate_pets.py writes beside it, and against the pets the game has
  * (Pet.all): the sheet is the grid the index says, every pet has a row of its own, and every pose has the pet drawn in
  * its cell, clear of the cell's edge (a picture is filtered and halved: one that touched its edge would show its
  * neighbour's), its feet on the index's line, and each pose a picture of its own. */
class PetSpritesTest {
  private lazy val layout: PetSprites.Layout = {
    val r = new FileReader(PetSprites.Index)
    try PetSprites.read(r) finally r.close()
  }
  private lazy val sheet = ImageIO.read(new File(PetSprites.Sheet))
  private def cell: Int = layout.cell * layout.scale

  @Test def theSheetIsTheGridTheIndexSaysARowAPet(): Unit = {
    assertEquals(PetSprites.Columns * cell, sheet.getWidth)
    assertEquals(layout.rows * cell, sheet.getHeight)
    assertTrue("it has an alpha channel", sheet.getColorModel.hasAlpha)
    assertTrue("a cell halves twice (PetSprites)", cell % 4 == 0)
    for (p <- Pet.all) assertTrue(s"${p.key} has a row", layout.row(p) >= 0)
    assertEquals("a row of its own each", Pet.all.size, Pet.all.map(layout.row).distinct.size)
    assertEquals("no row nobody is", Pet.all.size, layout.rows)
    assertTrue("a pet stands inside its cell", layout.foot > layout.cell / 2 && layout.foot < layout.cell)
  }

  @Test def everyPoseHasItsPetDrawnClearOfTheEdgeOnItsFeet(): Unit = {
    for (p <- Pet.all) {
      val row = layout.row(p)
      val pictures = (0 until PetSprites.Columns).map { col =>
        var solid = 0
        var onEdge = 0
        var lowest = -1
        val px = new Array[Int](cell * cell)
        for (y <- 0 until cell; x <- 0 until cell) {
          val argb = sheet.getRGB(col * cell + x, row * cell + y)
          px(y * cell + x) = argb
          val a = argb >>> 24
          if (a > 128) { solid += 1; lowest = Math.max(lowest, y) }
          if (a > 24 && (x < 2 || y < 2 || x >= cell - 2 || y >= cell - 2)) onEdge += 1
        }
        assertTrue(s"${p.key}: pose $col is drawn ($solid texels)", solid >= 300)
        assertEquals(s"${p.key}: pose $col is clear of its cell's edge", 0, onEdge)
        // Its feet on the line, a unit under it at the most and three over it (a step's spring, happy's jump); those that
        // float are drawn standing on it all the same: the client lifts them. In units, whatever the sheet's texels a unit
        val foot = layout.foot * layout.scale
        assertTrue(s"${p.key}: pose $col stands on the line ($lowest against $foot)",
          lowest <= foot + layout.scale && lowest >= foot - 3 * layout.scale)
        px.toSeq
      }
      assertEquals(s"${p.key}: each pose its own picture", PetSprites.Columns, pictures.distinct.size)
    }
  }
}
