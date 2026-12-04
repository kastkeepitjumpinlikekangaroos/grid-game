package com.gridgame.client.render

import org.junit.Assert._
import org.junit.Test

import java.io.{File, FileReader}
import javax.imageio.ImageIO

/** The wildlife's sheet against the index scripts/generate_wildlife.py writes beside it, and against the kinds
  * the game has (Wildlife.Fauna.kinds): the sheet is the grid the index says, every kind's look is in it, and
  * every pose a look names has a creature drawn in its cell, clear of the cell's edge (a picture is turned and
  * filtered: one that touched its edge would show its neighbour's). */
class WildlifeSpritesTest {
  private lazy val layout: WildlifeSprites.Layout = {
    val r = new FileReader(WildlifeSprites.Index)
    try WildlifeSprites.read(r) finally r.close()
  }
  private lazy val sheet = ImageIO.read(new File(WildlifeSprites.Sheet))

  @Test def theSheetIsTheGridTheIndexSays(): Unit = {
    val cell = layout.cell * layout.scale
    assertTrue("there are looks", layout.looks.size >= 40)
    assertEquals(layout.cols * cell, sheet.getWidth)
    assertEquals(layout.rows * cell, sheet.getHeight)
    assertTrue("it has an alpha channel", sheet.getColorModel.hasAlpha)
    assertTrue("a cell halves twice (WildlifeSprites)", cell % 4 == 0)
    assertEquals("a row a look", layout.looks.size, layout.looks.values.map(_.row).toSet.size)
    assertTrue("a creature stands inside its cell", layout.foot > layout.cell / 2 && layout.foot < layout.cell)
  }

  @Test def everyKindHasItsLookAndEveryLookItsKind(): Unit = {
    for (k <- Wildlife.Fauna.kinds) {
      if (k.look == null) assertTrue(s"${k.name} with no picture is a light", k.glow != 0)
      else {
        assertTrue(s"${k.name}'s look ${k.look} is in the sheet", layout.looks.contains(k.look))
        val look = layout.looks(k.look)
        assertTrue(s"${k.look} stands", look.idle.nonEmpty)
        if (k.way == Wildlife.Flock) assertTrue(s"${k.look} flies", look.fly.length >= 2)
        if (k.dips) assertTrue(s"${k.look} dips", look.dip.nonEmpty)
        if (k.way == Wildlife.Hopper || k.way == Wildlife.Leaper || k.way == Wildlife.Roller)
          assertTrue(s"${k.look} moves", look.move.nonEmpty)
      }
    }
    val used = Wildlife.Fauna.kinds.flatMap(k => Option(k.look)).toSet
    assertEquals("no look nobody wears", Set.empty, layout.looks.keySet -- used)
    assertEquals("no kind named twice", Wildlife.Fauna.kinds.size, Wildlife.Fauna.kinds.map(_.name).distinct.size)
  }

  @Test def everyPoseHasACreatureDrawnInItsCellClearOfItsEdge(): Unit = {
    val cell = layout.cell * layout.scale
    for ((name, look) <- layout.looks; col <- (look.idle ++ look.move ++ look.fly ++ look.dip).distinct) {
      assertTrue(s"$name: column $col is on the sheet", col >= 0 && col < layout.cols)
      var solid = 0
      var onEdge = 0
      for (y <- 0 until cell; x <- 0 until cell) {
        val a = sheet.getRGB(col * cell + x, look.row * cell + y) >>> 24
        if (a > 128) solid += 1
        if (a > 24 && (x < 2 || y < 2 || x >= cell - 2 || y >= cell - 2)) onEdge += 1
      }
      assertTrue(s"$name: something is drawn in column $col ($solid texels)", solid >= 30)
      assertEquals(s"$name: column $col is clear of its cell's edge", 0, onEdge)
    }
  }

  @Test def aPoseItHasNoPicturesOfIsShownAsItStands(): Unit = {
    val look = new WildlifeSprites.Look("x", 3, Array(0, 1), Array(2, 3), Array.empty, Array.empty)
    assertEquals(0, look.column(Wildlife.PoseIdle, 0))
    assertEquals(1, look.column(Wildlife.PoseIdle, 1))
    assertEquals(0, look.column(Wildlife.PoseIdle, 2))
    assertEquals(3, look.column(Wildlife.PoseMove, 1))
    assertEquals(3, look.column(Wildlife.PoseMove, -1))
    assertEquals("no pictures of it flying: as it stands", 1, look.column(Wildlife.PoseFly, 1))
    assertEquals(0, look.column(Wildlife.PoseDip, 0))
  }
}
