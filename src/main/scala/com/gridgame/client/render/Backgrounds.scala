package com.gridgame.client.render

import com.gridgame.client.gl.DisplayFont.Face

/**
 * Every background a map, a region of one or the zone across a gate is drawn and graded under
 * (common/model `Background.Names`), a row each: everything the renderer knows of one by its name
 * (client/render/CLAUDE.md, *Grading*). `GLGameRenderer.setGrade` and `gradeOf` read its grade and its
 * ambient light, `world/BackgroundPainter` draws its sky by its id, `world/ParticleSpawner` lets its
 * weather fall, and `hud/RegionPainter` letters a region of it in its face. A name no row has is drawn
 * as the sky's. A new background is a row here, its name in `Background.Names`, and its painter in
 * `BackgroundPainter` (a method, and a case for its id in `renderBackground`).
 */
object Backgrounds {
  /** How a background is graded (*Grading*). */
  sealed abstract class Grade
  /** Daylight: the art's own colours (no tone map, rolled off above 0.8), bloom only above 0.97 at
    * 0.16, a light vignette, the lights' gain 0.35, and no light on a shot: in daylight a pool of light
    * only washed sand and snow toward white. */
  case object Bright extends Grade
  /** A dark scene its own lights light: the art's own colours (no tone map), bloom above 0.9 at 0.2,
    * vignette 0.16, the lights' gain 0.6, shots lit. Space, the volcano, the night and a building's
    * inside. */
  case object Lit extends Grade
  /** The old dark grade, ACES over the art: no map uses one. A sky of the MMO's world is never one,
    * since a zone's light is mixed with the next zone's toward a gate and the tone map can't be. */
  case object Toned extends Grade

  /**
   * What falls, rises or drifts in front of the world under a background, as numbers. So many a
   * second (by the quality's particle scale); each placed anywhere across the screen and `padX` past
   * either side (a draw), and down it from `yFrom` of the screen over `ySpan` of it (a draw) and
   * `yOff` units; moving across at `vxFrom` and up to `vxSpan` more (a draw), and down at `vy` (up if
   * it is less than nothing) and `vyNear` more the nearer it is; living `lifeFrom` seconds and up to
   * `lifeSpan` more (a draw); its colour (its green up to `gSpan` more, a draw of its own when that
   * isn't nought); `alpha` and `size` and `alphaNear`, `sizeNear` more the nearer it is (how near is
   * the first draw: the near ones bigger, quicker and brighter). The draws are taken in that order.
   * `kind` is the shape each is drawn as (ParticleSystem's: a dot unless it says, KIND_LEAF a leaf
   * that turns, spins and sways as it falls, its own seed saying how).
   */
  final case class Weather(perSecond: Float, padX: Float, yFrom: Float, ySpan: Float, yOff: Float,
                           vxFrom: Float, vxSpan: Float, vy: Float, vyNear: Float, lifeFrom: Float, lifeSpan: Float,
                           r: Float, g: Float, gSpan: Float, b: Float, alpha: Float, alphaNear: Float,
                           size: Float, sizeNear: Float, additive: Boolean, shrink: Boolean, soft: Boolean,
                           kind: Int = ParticleSystem.KIND_AUTO)

  /** Snow: flakes anywhere on the screen, so a snowfall is already falling when the match starts,
    * drifting down and a little sideways, small ones the far ones, slower and fainter. */
  val Snowfall: Weather = Weather(perSecond = 26f, padX = 30f, yFrom = 0f, ySpan = 0.9f, yOff = -10f,
    vxFrom = -4f, vxSpan = 10f, vy = 9f, vyNear = 16f, lifeFrom = 3.5f, lifeSpan = 3f,
    r = 0.94f, g = 0.97f, gSpan = 0f, b = 1f, alpha = 0.6f, alphaNear = 0.4f, size = 1f, sizeNear = 1.8f,
    additive = false, shrink = false, soft = true)

  /** Embers: rising and drifting, dying as they go, few and small, so none is taken for a shot. */
  val Embers: Weather = Weather(perSecond = 9f, padX = 20f, yFrom = 0.15f, ySpan = 0.9f, yOff = 0f,
    vxFrom = -5f, vxSpan = 10f, vy = -10f, vyNear = -14f, lifeFrom = 2.2f, lifeSpan = 2.2f,
    r = 1f, g = 0.55f, gSpan = 0.25f, b = 0.18f, alpha = 0.35f, alphaNear = 0.35f, size = 0.8f, sizeNear = 1.1f,
    additive = true, shrink = true, soft = true)

  /** Leaves: maples' leaves in front of the world, seven or so a second, falling slowly and sideways,
    * turning as they go (ParticleSystem.KIND_LEAF); red through orange to gold (their green a draw),
    * the near ones bigger and quicker. The Hollow's autumn. */
  val Leaves: Weather = Weather(perSecond = 7f, padX = 40f, yFrom = 0f, ySpan = 0.9f, yOff = -12f,
    vxFrom = 5f, vxSpan = 14f, vy = 8f, vyNear = 11f, lifeFrom = 4f, lifeSpan = 3f,
    r = 0.96f, g = 0.30f, gSpan = 0.46f, b = 0.12f, alpha = 0.8f, alphaNear = 0.2f, size = 2.2f, sizeNear = 1.8f,
    additive = false, shrink = false, soft = false, kind = ParticleSystem.KIND_LEAF)

  /** Petals: cherry blossom coming down in front of the world, ten or so a second, slowly and on a breeze,
    * each turning and swaying as it falls (ParticleSystem.KIND_PETAL); pink to the palest pink (their green a
    * draw), the near ones bigger and quicker. The Shogunate's spring: snow's weather in another colour, and a
    * breeze. */
  val Petals: Weather = Weather(perSecond = 10f, padX = 50f, yFrom = 0f, ySpan = 0.9f, yOff = -12f,
    vxFrom = 7f, vxSpan = 12f, vy = 6f, vyNear = 9f, lifeFrom = 4.5f, lifeSpan = 3f,
    r = 0.98f, g = 0.70f, gSpan = 0.16f, b = 0.80f, alpha = 0.8f, alphaNear = 0.2f, size = 1.4f, sizeNear = 1.2f,
    additive = false, shrink = false, soft = false, kind = ParticleSystem.KIND_PETAL)

  /** Rain: thirty or so drops a second in front of the world, thin pale streaks falling fast on a slight slant and
    * gone in half a second (ParticleSystem.KIND_RAIN), the near ones longer, quicker and brighter. The Metropolis's
    * night: kept thin, since it falls over every fight there. */
  val Rain: Weather = Weather(perSecond = 30f, padX = 60f, yFrom = 0f, ySpan = 0.9f, yOff = -10f,
    vxFrom = -34f, vxSpan = 10f, vy = 170f, vyNear = 110f, lifeFrom = 0.35f, lifeSpan = 0.3f,
    r = 0.70f, g = 0.80f, gSpan = 0.06f, b = 0.96f, alpha = 0.22f, alphaNear = 0.22f, size = 0.55f, sizeNear = 0.4f,
    additive = false, shrink = false, soft = true, kind = ParticleSystem.KIND_RAIN)

  /** Fireflies: a few a second under the Tangle's canopy, green-gold motes that rise a little, drift
    * sideways and go out: the embers' weather, slower and another colour. */
  val Fireflies: Weather = Weather(perSecond = 4f, padX = 30f, yFrom = 0.2f, ySpan = 0.75f, yOff = 0f,
    vxFrom = -3f, vxSpan = 10f, vy = -3f, vyNear = -3f, lifeFrom = 2.6f, lifeSpan = 2.4f,
    r = 0.70f, g = 0.92f, gSpan = 0.08f, b = 0.34f, alpha = 0.55f, alphaNear = 0.35f, size = 0.9f, sizeNear = 0.8f,
    additive = true, shrink = true, soft = true)

  /** Motes: a few a second over the Arcanum, the aether's light coming up off the ground, pale cyan going to violet
    * (their green a draw), rising slowly and going out: the fireflies' weather, slower, higher and another colour. */
  val Motes: Weather = Weather(perSecond = 5f, padX = 30f, yFrom = 0.25f, ySpan = 0.75f, yOff = 0f,
    vxFrom = -2f, vxSpan = 4f, vy = -5f, vyNear = -4f, lifeFrom = 3.0f, lifeSpan = 2.6f,
    r = 0.62f, g = 0.62f, gSpan = 0.30f, b = 1f, alpha = 0.5f, alphaNear = 0.35f, size = 0.85f, sizeNear = 0.8f,
    additive = true, shrink = true, soft = true)

  /** Confetti: a few flecks a second over the Carnival, coming down in front of the world slowly and turning as they
    * fall (ParticleSystem.KIND_PETAL, smaller), red through orange to gold (their green a draw), the near ones bigger and
    * quicker: the petals' weather, fewer, smaller and brighter. */
  val Confetti: Weather = Weather(perSecond = 6f, padX = 50f, yFrom = 0f, ySpan = 0.9f, yOff = -12f,
    vxFrom = -4f, vxSpan = 8f, vy = 5f, vyNear = 7f, lifeFrom = 4.5f, lifeSpan = 3f,
    r = 1f, g = 0.30f, gSpan = 0.60f, b = 0.34f, alpha = 0.85f, alphaNear = 0.15f, size = 1.0f, sizeNear = 0.9f,
    additive = false, shrink = false, soft = false, kind = ParticleSystem.KIND_PETAL)

  /** Soot: a few dark flecks a second over the Ironpeaks, smoke from its forges coming down out of the overcast, drifting
    * down and sideways slowly as snow does but fewer and darker, grey going to a warm brown (their green a draw), the near
    * ones bigger and quicker: snow's weather in another colour, never added as light. */
  val Soot: Weather = Weather(perSecond = 8f, padX = 40f, yFrom = 0f, ySpan = 0.9f, yOff = -10f,
    vxFrom = 2f, vxSpan = 8f, vy = 6f, vyNear = 10f, lifeFrom = 4.0f, lifeSpan = 3f,
    r = 0.30f, g = 0.28f, gSpan = 0.06f, b = 0.27f, alpha = 0.55f, alphaNear = 0.3f, size = 0.9f, sizeNear = 1.2f,
    additive = false, shrink = false, soft = true)

  /**
   * One background. `id` is what the frame keeps (`RenderContext.bgType`) and the painter draws by;
   * `ambient` the light everything is lit by before any light of its own (the composite multiplies it by
   * 1.6: 0.625 is the art's own brightness); `face` the colours a region of it is lettered in on the HUD
   * (a hub's are gold whatever its background); `weather` null where nothing falls.
   */
  final class Background private[Backgrounds] (val name: String, val id: Byte, val grade: Grade, val ambient: Float,
                                              val face: Face, val weather: Weather,
                                              /** Open daylight sky overhead, whose clouds' shadows cross the ground
                                                * of a world that lives (world/CloudShadowPainter). */
                                              val cloudShadows: Boolean = false) {
    override def toString: String = name
  }

  val Sky = new Background("sky", 0, Bright, 0.625f, Face.Leaf, null, cloudShadows = true)
  // the Metropolis's city by night (plans/mmo-zones-6-metropolis.md): lit by its own signs, masts and coolant, a shade
  // under the night's ambient's and over the graveyard's; rain falls. In the old ACES grade (Toned) until it was a zone's
  // sky, which no map had used it for, and a zone's light is mixed with its neighbours' at a gate
  val Cityscape = new Background("cityscape", 1, Lit, 0.50f, Face.Neon, Rain)
  // the deck's own colours, a little dimmed
  val Space = new Background("space", 2, Lit, 0.55f, Face.Sky, null)
  // a bright map, as the sky's are
  val Desert = new Background("desert", 3, Bright, 0.625f, Face.Gold, null, cloudShadows = true)
  // no map uses it
  val Ocean = new Background("ocean", 4, Toned, 0.50f, Face.Leaf, null)
  val Snow = new Background("snow", 5, Bright, 0.625f, Face.Dusk, Snowfall, cloudShadows = true)
  val Sea = new Background("sea", 6, Bright, 0.625f, Face.Sky, null, cloudShadows = true)
  // dimmed: the lava lights what is near it
  val Volcano = new Background("volcano", 7, Lit, 0.54f, Face.Ember, Embers)
  // moonlight: the lanterns, shots and players light the rest
  val Night = new Background("night", 8, Lit, 0.52f, Face.Violet, null)
  // a building's inside, lamplit: its hearth and its doorway light the rest (design/mmo.md, *Buildings*)
  val Indoors = new Background("indoors", 9, Lit, 0.58f, Face.Gold, null)
  // the Hollow's endless autumn dusk: a shade lighter than the night, its ground warm and to stay warm;
  // lanterns and cauldrons light it, and its leaves fall (plans/mmo-zones-2-hollow.md)
  val Dusk = new Background("dusk", 10, Lit, 0.56f, Face.Pumpkin, Leaves)
  // the Tangle's jungle: day, but under the canopy, a shade under the sky's; its glowcaps light its dark
  // places and its fireflies drift (plans/mmo-zones-3-tangle.md)
  val Jungle = new Background("jungle", 11, Bright, 0.58f, Face.Jungle, Fireflies)
  // the Aerie's sky above a sea of cloud: as bright as the sky's, nothing falling (plans/mmo-zones-4-aerie.md)
  val Clouds = new Background("clouds", 12, Bright, 0.625f, Face.Brass, null, cloudShadows = true)
  // the Shogunate's spring sky, as bright as the sky's, its cherry petals falling (plans/mmo-zones-5-shogunate.md)
  val Blossom = new Background("blossom", 13, Bright, 0.625f, Face.Blossom, Petals, cloudShadows = true)
  // the Arcanum's violet twilight (plans/mmo-bigger-world-zone-arcanum.md): a dark scene its rune stones and its aether
  // light, but bright enough to read every figure, between the dusk's and the day's; motes of the aether rise
  val Arcane = new Background("arcane", 14, Lit, 0.60f, Face.Arcane, Motes)
  // the Carnival's rose dusk (plans/mmo-bigger-world-zone-carnival.md): the warm night beside the Metropolis's cold one, its
  // festoons of lanterns its light, a shade under the Arcanum's twilight and over the Hollow's dusk; confetti falls
  val Carnival = new Background("carnival", 15, Lit, 0.58f, Face.Carnival, Confetti)
  // the Ironpeaks' cold overcast (plans/mmo-bigger-world-zone-ironpeaks.md): a dull day the forges and braziers light, a
  // shade over the Arcanum's twilight and under the day's, no sun for clouds' shadows; soot comes down out of it
  val Ironpeaks = new Background("ironpeaks", 16, Lit, 0.62f, Face.Iron, Soot)
  // the Reef's full daylight (plans/mmo-bigger-world-zone-reef.md): the sea's floor at the lowest tide there ever was, under
  // the open sky, as bright as the sky's and its clouds' shadows crossing it; nothing falls (its shell lamps light it only
  // as daylight lets a light)
  val Reef = new Background("reef", 17, Bright, 0.625f, Face.Reef, null, cloudShadows = true)

  /** Every background, by id: a row's id is its place here. */
  val all: IndexedSeq[Background] = IndexedSeq(Sky, Cityscape, Space, Desert, Ocean, Snow, Sea, Volcano, Night, Indoors, Dusk,
    Jungle, Clouds, Blossom, Arcane, Carnival, Ironpeaks, Reef)

  private val byName = new java.util.HashMap[String, Background]()
  all.foreach(b => byName.put(b.name, b))

  /** The background of that name; the sky's for a name no row has (or none). Allocates nothing: a zone
    * with gates asks every frame (GLGameRenderer.gradeOf). */
  def of(name: String): Background = {
    val b = if (name == null) null else byName.get(name)
    if (b == null) Sky else b
  }
}
