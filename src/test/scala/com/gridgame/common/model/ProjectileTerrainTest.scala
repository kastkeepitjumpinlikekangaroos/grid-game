package com.gridgame.common.model

import org.junit.Test
import org.junit.Assert._

import java.util.UUID

/**
 * Terrain collision has to agree with where tiles are drawn. The renderer draws tile (c, r)
 * centred on world (c, r), so it covers [c - 0.5, c + 0.5). Collision used to truncate
 * (x.toInt), which put every wall half a tile down-screen of its sprite: shots heading
 * toward the camera sank halfway into wall blocks before stopping, shots heading away
 * stopped short, and projectiles flew half a tile off the bottom map edges.
 */
class ProjectileTerrainTest {

  private def proj(x: Float, y: Float, dx: Float, dy: Float, pType: Byte = ProjectileType.NORMAL) =
    new Projectile(1, UUID.randomUUID(), x, y, dx, dy, 0xFFFFFF, 0, pType)

  private def worldWithWall(wx: Int, wy: Int): WorldData = {
    val w = WorldData.createEmpty(8, 8)
    w.setTile(wx, wy, Tile.Wall)
    w
  }

  @Test
  def stopsAtTheDrawnFaceHeadingTowardTheCamera(): Unit = {
    // Heading +x into a wall at (4, 3), whose drawn face is at x = 3.5
    val world = worldWithWall(4, 3)
    assertFalse(proj(3.45f, 3f, 1f, 0f).hitsTerrain(world))
    assertTrue(proj(3.55f, 3f, 1f, 0f).hitsTerrain(world))
  }

  @Test
  def reachesTheDrawnFaceHeadingAwayFromTheCamera(): Unit = {
    // Heading -x into a wall at (2, 3), whose drawn face is at x = 2.5
    val world = worldWithWall(2, 3)
    assertFalse(proj(2.55f, 3f, -1f, 0f).hitsTerrain(world))
    assertTrue(proj(2.45f, 3f, -1f, 0f).hitsTerrain(world))
  }

  @Test
  def mapEdgesAreWhereTheOuterTilesEnd(): Unit = {
    val world = WorldData.createEmpty(8, 8)
    assertFalse(proj(7.45f, 3f, 1f, 0f).isOutOfBounds(world))
    assertTrue(proj(7.55f, 3f, 1f, 0f).isOutOfBounds(world))
    assertFalse(proj(3f, -0.45f, 0f, -1f).isOutOfBounds(world))
    assertTrue(proj(3f, -0.55f, 0f, -1f).isOutOfBounds(world))
  }

  @Test
  def aShotEndsWhereAZonesOwnGroundDoesNotOutOnItsApron(): Unit = {
    // A zone of the MMO's world shows a strip of the zones beside it past its borders
    // (WorldData.play): a shot flying out through a gate ends where the zone's ground does, as at
    // the edge of any map, though the map goes on
    val tiles = Array.fill(8, 12)(Tile.Grass: Tile)
    val world = new WorldData("zone", 12, 8, tiles, Seq(new Position(4, 4)), play = Playable(2, 1, 6, 6))
    assertFalse(proj(7.45f, 3f, 1f, 0f).isOutOfBounds(world))
    assertTrue("past its east edge, on the apron", proj(7.55f, 3f, 1f, 0f).isOutOfBounds(world))
    assertFalse(proj(2f, 3f, -1f, 0f).isOutOfBounds(world))
    assertTrue("past its west edge", proj(1.45f, 3f, -1f, 0f).isOutOfBounds(world))
    assertTrue("past its north edge", proj(4f, 0.45f, 0f, -1f).isOutOfBounds(world))
    assertTrue("and the apron stops one as a wall does", proj(9f, 3f, 1f, 0f).hitsTerrain(world))
  }

  @Test
  def ricochetLeavesTheShardOnTheWalkableSideOfTheFace(): Unit = {
    CharacterDef.all // registers every ProjectileDef, including the shard's bounce count
    val world = worldWithWall(4, 3)
    val p = proj(3.6f, 3f, 1f, 0f, ProjectileType.RICOCHET_SHARD)
    assertTrue(p.hitsTerrain(world))
    assertTrue(p.ricochet(world))
    assertFalse("snapped back out of the wall", p.hitsTerrain(world))
    assertEquals(3.49f, p.getX, 1e-4f)
  }

  @Test
  def aShotFliesOverWaterAndLavaAndIsStoppedByEverythingElseNobodyCanWalkOn(): Unit = {
    for (tile <- Tile.all) {
      val world = WorldData.createEmpty(8, 8)
      world.setTile(4, 3, tile)
      // what lies level with the ground: water, the volcano's lava, the Tangle's black water and the Aerie's cloud
      val flat = tile == Tile.Water || tile == Tile.DeepWater || tile == Tile.Lava || tile == Tile.Blackwater || tile == Tile.Cloud ||
        tile == Tile.Coolant || tile == Tile.Aether
      assertEquals(tile.name, !tile.walkable && !flat, proj(4f, 3f, 1f, 0f).hitsTerrain(world))
    }
  }

  @Test
  def aRicochetOffAWallStandingInWaterTurnsOffItsFace(): Unit = {
    // A wall down x = 4 with water in front of it. The shard came in over the water, so that is
    // the side of the face it struck; taken for closed, the water made the bounce a corner's, and
    // the shard reversed where it stood, half a cell inside the wall
    val world = WorldData.createEmpty(8, 8)
    for (y <- 0 until 8) { world.setTile(4, y, Tile.Wall); world.setTile(3, y, Tile.Water) }
    val s = (1.0 / Math.sqrt(2.0)).toFloat
    val p = proj(3.6f, 3f, s, s, ProjectileType.RICOCHET_SHARD)
    assertTrue(p.hitsTerrain(world))
    assertTrue(p.ricochet(world))
    assertEquals("snapped back onto the water side of the face", 3.49f, p.getX, 1e-4f)
    assertFalse(p.hitsTerrain(world))
    assertTrue("turned off the face, not straight back", p.dx < 0f && p.dy > 0f)
  }
}
