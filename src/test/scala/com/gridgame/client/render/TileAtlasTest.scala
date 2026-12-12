package com.gridgame.client.render

import com.gridgame.common.model.Tile
import org.junit.Assert._
import org.junit.Test

/**
 * How the tile atlas lays the tiles' slots in its texture (`GLTileRenderer.bandsFor`; render/CLAUDE.md, *The terrain
 * is filtered as the characters are*): in bands, none wider than 4,096 texels (all the oldest GPUs this runs on
 * promise), for every number of tiles a map's byte can name, so a zone's new tiles never make it a texture some GPU
 * won't take. Each zone added to the MMO's world brings six to eight (plans/mmo-bigger-world-7-zones-groundwork.md).
 */
class TileAtlasTest {
  private val SlotW = GLTileRenderer.bandTexels(1)

  @Test def everyBandIsWithinWhatTheOldestGpusTakeForAsManyTilesAsAByteNames(): Unit = {
    // (a tile's id is a byte in a zone's packed map, and its id and one in a byte of TerrainTables: 255 tiles at most)
    for (tiles <- 1 to 255) {
      val (bands, across) = GLTileRenderer.bandsFor(tiles)
      assertTrue(s"$tiles tiles: a band $across slots, ${across * SlotW} texels", across * SlotW <= GLTileRenderer.MaxAcross)
      assertTrue(s"$tiles tiles: every one has a slot", bands * across >= tiles)
      assertTrue(s"$tiles tiles: no band empty", (bands - 1) * across < tiles)
      assertEquals(s"$tiles tiles: as few bands as that", Math.ceil(tiles / (GLTileRenderer.MaxAcross / SlotW).toDouble).toInt, bands)
    }
    // The way it was worked out until 2026-12-12, from the texels the tiles come to: three bands of 47 for 139,
    // 4,136 texels across (it fails with that put back); wherever that was within 4,096 it is unchanged
    for (tiles <- 1 to 255) {
      val oldBands = (tiles * SlotW + GLTileRenderer.MaxAcross - 1) / GLTileRenderer.MaxAcross
      val oldAcross = (tiles + oldBands - 1) / oldBands
      if (oldAcross * SlotW <= GLTileRenderer.MaxAcross)
        assertEquals(s"$tiles tiles laid as they were", (oldBands, oldAcross), GLTileRenderer.bandsFor(tiles))
    }
    assertEquals("139 tiles: four bands", (4, 35), GLTileRenderer.bandsFor(139))
  }

  @Test def theWorldsTilesAreLaidAsTheyWere(): Unit = {
    // The 140 there were on 2026-12-12: four bands of 35, 3,080 texels across, the fourth from tile 105, every one of
    // them drawn in the golden frames (and however many there are now, within the 4,096)
    assertEquals((4, 35), GLTileRenderer.bandsFor(140))
    assertEquals(35 * 88, GLTileRenderer.bandTexels(140))
    assertTrue(GLTileRenderer.bandTexels(Tile.all.size) <= GLTileRenderer.MaxAcross)
    // ...and four zones more at eight tiles each, then eight zones more: four bands of 43, then five of 41
    assertEquals((4, 43), GLTileRenderer.bandsFor(172))
    assertEquals((5, 41), GLTileRenderer.bandsFor(204))
  }
}
