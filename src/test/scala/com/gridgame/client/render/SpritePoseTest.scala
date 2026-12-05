package com.gridgame.client.render

import com.gridgame.common.model.{Direction, SpriteSheet}
import org.junit.Assert._
import org.junit.Test

/**
 * Which pose and facing someone is drawn in (SpritePose, SpriteSheet; render/CLAUDE.md, *A player is
 * never still*): standing breathes, an attack is its strike and then its recovery in the facing it was
 * aimed, a charge holds the pose it strikes from, and a step turns a figure the way the screen sees it.
 */
class SpritePoseTest {
  private val T = 1700000000000L

  @Test def standingStillIsNeverOneFrame(): Unit = {
    val seen = (0L until 1300L by 20L).map(dt => SpritePose.column(T + dt, 0L, charging = false, moving = false, 0)).distinct
    assertEquals("a breath is standing, in, its peak, in", Set(0, 4, 5), seen.toSet)
    // ...and out again by the way it came: never from the peak straight to standing
    val order = (0L until 2400L by 20L).map(dt => SpritePose.column(T + dt, 0L, charging = false, moving = false, 0))
    order.sliding(2).foreach { case Seq(a, b) => assertFalse(s"$a then $b", Set(a, b) == Set(0, 5)) }
  }

  @Test def aCrowdDoesNotBreatheAsOne(): Unit = {
    val at = (0 until 40).map(seed => SpritePose.column(T, 0L, charging = false, moving = false, seed * 7919)).distinct
    assertTrue(s"forty people at one moment are in $at", at.size >= 3)
  }

  @Test def walkingStrides(): Unit = {
    val seen = (0L until 400L by 10L).map(dt => SpritePose.column(T + dt, 0L, charging = false, moving = true, 0))
    assertEquals(Set(1, 2, 3), seen.toSet)
    assertFalse("the standing frame is no part of a walk", seen.contains(SpriteSheet.Stand))
  }

  @Test def anAttackIsItsStrikeThenItsRecovery(): Unit = {
    def at(dt: Long, moving: Boolean) = SpritePose.column(T + dt, T, charging = false, moving, 0)
    for (moving <- Seq(false, true)) {
      assertEquals(SpriteSheet.Strike, at(0, moving))
      assertEquals(SpriteSheet.Strike, at(SpritePose.StrikeMs - 1, moving))
      assertEquals(SpriteSheet.Ready, at(SpritePose.StrikeMs, moving))
      assertEquals(SpriteSheet.Ready, at(SpritePose.AttackMs - 1, moving))
      assertNotEquals(SpriteSheet.Ready, at(SpritePose.AttackMs, moving))
      assertNotEquals(SpriteSheet.Strike, at(SpritePose.AttackMs, moving))
    }
    // One heard of a moment before the frame's time (the packet thread stamps as the frame is drawn)
    // is not an attack yet, and one never made is none
    assertNotEquals(SpriteSheet.Strike, SpritePose.column(T - 5, T, charging = false, moving = false, 0))
    assertNotEquals(SpriteSheet.Strike, SpritePose.column(T, 0L, charging = false, moving = false, 0))
  }

  @Test def aChargeHoldsThePoseItStrikesFrom(): Unit = {
    for (moving <- Seq(false, true); dt <- 0L until 1000L by 50L)
      assertEquals(SpriteSheet.Ready, SpritePose.column(T + dt, 0L, charging = true, moving, 0))
    assertEquals("and lets go as the strike", SpriteSheet.Strike, SpritePose.column(T, T, charging = true, moving = false, 0))
  }

  @Test def theLungeIsAtTheInstantAndGoneWithTheStrike(): Unit = {
    assertEquals(1f, SpritePose.lunge(T, T), 1e-6f)
    assertTrue(SpritePose.lunge(T + 40, T) < SpritePose.lunge(T + 10, T))
    assertEquals(0f, SpritePose.lunge(T + SpritePose.StrikeMs, T), 0f)
    assertEquals(0f, SpritePose.lunge(T, 0L), 0f)
  }

  @Test def aStepTurnsAFigureTheWayTheScreenSeesIt(): Unit = {
    import Direction._
    // The world lies as a diamond: W is (-1, -1), up the screen; D is (1, -1), across it to the right
    for (was <- Seq(Down, Up, Left, Right)) {
      assertEquals(Up, SpriteSheet.facing(-1, -1, was))
      assertEquals(Down, SpriteSheet.facing(1, 1, was))
      assertEquals(Left, SpriteSheet.facing(-1, 1, was))
      assertEquals(Right, SpriteSheet.facing(1, -1, was))
      assertEquals("no step, no turn", was, SpriteSheet.facing(0, 0, was))
    }
    // On a diagonal of the screen a figure keeps whichever of the two it had, else takes the profile
    assertEquals(Down, SpriteSheet.facing(1, 0, Down))      // down and to the right
    assertEquals(Right, SpriteSheet.facing(1, 0, Right))
    assertEquals(Right, SpriteSheet.facing(1, 0, Up))
    assertEquals(Right, SpriteSheet.facing(1, 0, Left))
    assertEquals(Up, SpriteSheet.facing(-1, 0, Up))         // up and to the left
    assertEquals(Left, SpriteSheet.facing(-1, 0, Down))
    assertEquals(Left, SpriteSheet.facing(0, 1, Right))     // down and to the left
    assertEquals(Right, SpriteSheet.facing(0, -1, Left))    // up and to the right
  }

  @Test def anAttackTurnsAFigureToItsAimWhileItLasts(): Unit = {
    import Direction._
    assertEquals(Right, SpriteSheet.facingAim(1f, -1f))
    assertEquals(Left, SpriteSheet.facingAim(-1f, 1f))
    assertEquals(Up, SpriteSheet.facingAim(-1f, -1f))
    assertEquals(Down, SpriteSheet.facingAim(1f, 1f))
    // along the world's own axes the aim is a diagonal of the screen, nearer across than up or down
    assertEquals(Right, SpriteSheet.facingAim(1f, 0f))
    assertEquals(Left, SpriteSheet.facingAim(0f, 1f))
    // while it is drawn, the aim; after it, the way they were going; aimed nowhere (a slam), no turn
    assertEquals(Up, SpritePose.facing(T + 100, T, -1f, -1f, Down))
    assertEquals(Down, SpritePose.facing(T + SpritePose.AttackMs, T, -1f, -1f, Down))
    assertEquals(Down, SpritePose.facing(T + 100, T, 0f, 0f, Down))
  }
}
