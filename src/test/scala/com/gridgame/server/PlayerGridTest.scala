package com.gridgame.server.game

import com.gridgame.common.model._
import org.junit.Assert._
import org.junit.Test

import java.util.UUID
import scala.collection.mutable

/**
 * The projectile tick finds who a shot or a blast can reach through PlayerGrid, squares of 4 cells,
 * rather than by looking at everyone. A shot looks only in the 3x3 squares round the centre of its
 * hit circle (Projectile.hitCentreX: where it is, or behind that for a wave or a melee swing), so
 * its circle can be no wider than they reach: a type added with a hit radius past them would pass
 * through players it plainly covers, whenever they stood in the next square out. Held against looking at everyone, over the
 * roster's own furthest reach, at every offset within a square, off the map's edge included.
 */
class PlayerGridTest {
  private val reach: Float = CharacterDef.all
    .flatMap(c => Seq(c.primaryProjectileType, c.qAbility.projectileType, c.eAbility.projectileType))
    .filter(_ >= 0).distinct
    .map(t => ProjectileDef.get(t).hitRadius)
    .max

  private def crowd(rnd: scala.util.Random, n: Int): Seq[Player] =
    (0 until n).map(_ => new Player(UUID.randomUUID(), "p", new Position(rnd.nextInt(80), rnd.nextInt(80)), 0, 100, 100))

  @Test def aShotIsShownEveryoneItCanReach(): Unit = {
    val rnd = new scala.util.Random(4)
    for (_ <- 0 until 200) {
      val players = crowd(rnd, 60)
      val grid = new PlayerGrid
      grid.rebuild(java.util.Arrays.asList(players: _*))
      for (_ <- 0 until 200) {
        // Anywhere a shot can be: a cell covers half a cell either side of its centre
        val (x, y) = (rnd.nextFloat() * 81 - 0.5f, rnd.nextFloat() * 81 - 0.5f)
        val shown = mutable.HashSet[Player]()
        grid.forEachNearby(x, y)(shown += _)
        for (p <- players if Projectile.distanceToPlayer(x, y, p) <= reach)
          assertTrue(s"a shot at ($x, $y) reaching $reach isn't shown ${p.getPosition}", shown.contains(p))
      }
    }
  }

  @Test def aBlastIsShownEveryoneWithinItsRadius(): Unit = {
    val rnd = new scala.util.Random(5)
    for (_ <- 0 until 200) {
      val players = crowd(rnd, 60)
      val grid = new PlayerGrid
      grid.rebuild(java.util.Arrays.asList(players: _*))
      for (_ <- 0 until 100) {
        val (x, y) = (rnd.nextFloat() * 81 - 0.5f, rnd.nextFloat() * 81 - 0.5f)
        val radius = rnd.nextFloat() * 12
        val shown = mutable.HashSet[Player]()
        grid.forEachNearbyPlayer(x, y, radius)(shown += _)
        for (p <- players if Projectile.distanceToPlayer(x, y, p) <= radius)
          assertTrue(s"a blast of $radius at ($x, $y) isn't shown ${p.getPosition}", shown.contains(p))
      }
    }
  }

  @Test def onlyThoseAShotCanHitAreInIt(): Unit = {
    val rnd = new scala.util.Random(6)
    val players = crowd(rnd, 30)
    players(0).damage(1000)
    players(1).setShieldUntil(System.currentTimeMillis() + 60000)
    players(2).setPhasedUntil(System.currentTimeMillis() + 60000)
    val grid = new PlayerGrid
    grid.rebuild(java.util.Arrays.asList(players: _*))
    val hittable = (0 until grid.hittableSize).map(grid.hittable(_)).toSet
    assertEquals(players.drop(3).toSet, hittable)
    // And rebuilt in place, a tick on, from fewer
    grid.rebuild(java.util.Arrays.asList(players.drop(20): _*))
    assertEquals(players.drop(20).toSet, (0 until grid.hittableSize).map(grid.hittable(_)).toSet)
    val shown = mutable.HashSet[Player]()
    for (p <- players) grid.forEachNearby(p.getPosition.getX.toFloat, p.getPosition.getY.toFloat)(shown += _)
    assertTrue("nobody from the last tick's", shown.subsetOf(players.drop(20).toSet))
  }

  /**
   * A world that doesn't end has its players, bots and mobs wander over all of it, and the grid kept a
   * square for every one any of them had ever stood in: half a million of them in a zone of the MMO's
   * world four times as wide. It keeps the ones someone stands in now, and finds everyone as before.
   */
  @Test def aSquareNobodyStandsInIsForgotten(): Unit = {
    val rnd = new scala.util.Random(7)
    val grid = new PlayerGrid
    // Forty walk a long way across a big map, a square or so a tick, some of them together
    val players = (0 until 40).map(i => new Player(UUID.randomUUID(), "p", new Position(4 * (i / 2), 8 * (i % 7)), 0, 100, 100))
    var stoodIn = Set[(Int, Int)]()
    for (tick <- 0 until 600) {
      for (p <- players) {
        val at = p.getPosition
        p.setPosition(new Position(at.getX + 3 + rnd.nextInt(4), Math.max(0, Math.min(2000, at.getY + rnd.nextInt(9) - 3))))
      }
      grid.rebuild(java.util.Arrays.asList(players: _*))
      val now = players.map(p => (p.getPosition.getX / 4, p.getPosition.getY / 4)).toSet
      stoodIn ++= now
      assertEquals(s"tick $tick: a square for each one someone stands in, and no other", now.size, grid.squares)
      // ...and everyone still found where they are, and nobody where they were
      for (p <- players) {
        val shown = mutable.HashSet[Player]()
        grid.forEachNearby(p.getPosition.getX.toFloat, p.getPosition.getY.toFloat)(shown += _)
        assertTrue(shown.contains(p))
        for (o <- shown) assertTrue(s"${o.getPosition} shown from ${p.getPosition}",
          Math.abs(o.getPosition.getX / 4 - p.getPosition.getX / 4) <= 1 && Math.abs(o.getPosition.getY / 4 - p.getPosition.getY / 4) <= 1)
      }
    }
    assertTrue(s"they stood in ${stoodIn.size} squares on the way", stoodIn.size > 5000)
    // Someone who can no longer be hit leaves their square too, and an empty world keeps none
    players.head.damage(1000)
    grid.rebuild(java.util.Arrays.asList(players: _*))
    assertEquals(players.tail.map(p => (p.getPosition.getX / 4, p.getPosition.getY / 4)).toSet.size, grid.squares)
    grid.rebuild(java.util.Collections.emptyList[Player]())
    assertEquals(0, grid.squares)
    assertEquals(0, grid.hittableSize)
    // ...and takes them back
    grid.rebuild(java.util.Arrays.asList(players.tail: _*))
    assertEquals(players.size - 1, grid.hittableSize)
  }
}
