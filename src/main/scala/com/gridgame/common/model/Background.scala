package com.gridgame.common.model

/**
 * The backgrounds a map (`WorldData.background`), a region of one (`Region.background`) or the zone
 * across a gate (`Gate.sky`) may be drawn and graded under, by name. The client's renderer has a row
 * for each (client/render `Backgrounds`: its grade, its ambient light, its sky's painter, its weather,
 * the HUD's colours for it; `BackgroundsTest` holds the two lists together), and the map editor offers
 * them. A name that isn't one of them is drawn as the sky.
 */
object Background {
  val Names: Seq[String] = Seq("sky", "sea", "snow", "space", "desert", "volcano", "night", "cityscape", "ocean", "indoors", "dusk",
    "jungle", "clouds", "blossom", "arcane", "carnival", "ironpeaks", "reef")
}
