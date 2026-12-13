package com.gridgame.common.model

sealed trait Tile {
  def id: Int
  def name: String
  def walkable: Boolean
  def color: Int // ARGB color for rendering

  /** Whether a projectile is stopped by the tile: everything nobody can walk on stops one, but
    * water and lava, which a shot flies over as it does over the ground. */
  def stopsProjectiles: Boolean = !walkable

  /** How the tile stands on the map, which is how it is drawn — see [[TileForm]]. */
  def form: TileForm = if (walkable) TileForm.Ground else TileForm.Block

  /** For a [[TileForm.Prop]], the ground it grows out of when it isn't standing in any other
    * (see [[Tile.groundUnder]]). Meaningless for the other forms. */
  def ground: Tile = Tile.Grass

  /** Whether its four atlas frames are an animation, cycled cell by cell (a pool's ripples, the
    * energy field's shimmer), rather than four variants of it picked by position ([[variantAt]]): a
    * block that stands still has one frame four times, or, as a town's houses have, four faces (a
    * window, a door, a plain wall) so a street of them isn't one house stamped along it. */
  def animates: Boolean = form eq TileForm.Pool

  /** Which of its four variants cell (x, y) shows, by where it is, so a field of it isn't one tile
    * stamped over and over. Ground is scattered ([[Tile.scattered]]): by the rule the rest keep, which comes
    * round every four cells along a row or a column, a cell and the one a step down the screen from it
    * (x + 1, y + 1) are the same variant, and a field of any ground was four tiles in upright stripes, each
    * mark of one repeated straight down the screen at every cell (a beach's starfish in columns). Blocks keep
    * it: a town's walls show their four faces in turn along a wall. */
  def variantAt(x: Int, y: Int): Int =
    if (form eq TileForm.Ground) Tile.scattered(x, y) else ((x * 7 + y * 13) & 0x7FFFFFFF) % 4
}

/**
 * How a tile stands on the map. The server only cares whether a tile can be walked on and whether
 * it stops a projectile; this is for everything that draws the world (the game, the map editor),
 * and it decides the pass a tile is drawn in and what is drawn under it.
 */
sealed abstract class TileForm

object TileForm {
  /** Walkable ground: a flat diamond, drawn before everything else. */
  case object Ground extends TileForm

  /** A flat surface nobody can walk on — water, lava. It lies level with the ground, so it is
    * drawn with the ground, animates, and casts no shadow. */
  case object Pool extends TileForm

  /** A solid block rising off the ground — a wall, a cliff, the void. Its sprite covers its whole
    * cell, and it is drawn in depth order with everything standing on the map. */
  case object Block extends TileForm

  /** Something standing on the ground — a tree, a rock, a bush. Its sprite leaves the ground
    * around it showing, so whatever ground it stands in is laid under it first
    * ([[Tile.groundUnder]]), and the same tree can stand in a meadow or on a beach. */
  case object Prop extends TileForm
}

object Tile {
  case object Grass extends Tile {
    val id = 0
    val name = "grass"
    val walkable = true
    val color = 0xFF80CE50 // Meadow green
  }

  case object Water extends Tile {
    val id = 1
    val name = "water"
    val walkable = false
    override val form: TileForm = TileForm.Pool
    override val stopsProjectiles: Boolean = false
    val color = 0xFF4ABAF0 // Bright blue
  }

  case object Sand extends Tile {
    val id = 2
    val name = "sand"
    val walkable = true
    val color = 0xFFFAE7B0 // Warm sand
  }

  case object Stone extends Tile {
    val id = 3
    val name = "stone"
    val walkable = true
    val color = 0xFFD6D0C4 // Pale flagstone
  }

  case object Wall extends Tile {
    val id = 4
    val name = "wall"
    val walkable = false
    val color = 0xFFCEBC9C // Sandstone bricks
    // What shows under the edge of a mass of it with no ground beside it (Cliffs.groundUnder)
    override def ground: Tile = Sand
  }

  case object Tree extends Tile {
    val id = 5
    val name = "tree"
    val walkable = false
    override val form: TileForm = TileForm.Prop
    override def ground: Tile = Grass
    val color = 0xFF4FA64A // Canopy green, darker than the grass it stands in
  }

  case object Path extends Tile {
    val id = 6
    val name = "path"
    val walkable = true
    val color = 0xFFE6C68C // Dirt path
  }

  case object DeepWater extends Tile {
    val id = 7
    val name = "deep_water"
    val walkable = false
    override val form: TileForm = TileForm.Pool
    override val stopsProjectiles: Boolean = false
    val color = 0xFF2E80D6 // Deep blue
  }

  case object Snow extends Tile {
    val id = 8
    val name = "snow"
    val walkable = true
    val color = 0xFFF2F7FF // Snow white
  }

  case object Ice extends Tile {
    val id = 9
    val name = "ice"
    val walkable = true
    val color = 0xFFC0EAFC // Pale ice
  }

  case object Lava extends Tile {
    val id = 10
    val name = "lava"
    val walkable = false
    override val form: TileForm = TileForm.Pool
    // A shot flies over it, as over water: it lies level with the ground
    override val stopsProjectiles: Boolean = false
    val color = 0xFFFF8028 // Molten orange
  }

  case object Mountain extends Tile {
    val id = 11
    val name = "mountain"
    val walkable = false
    val color = 0xFF9C9AB0 // Slate
    // What shows under the edge of a mass of it with no ground beside it (Cliffs.groundUnder)
    override def ground: Tile = Dirt
  }

  case object Fence extends Tile {
    val id = 12
    val name = "fence"
    val walkable = false
    val color = 0xFFD6A062 // Plank wood
  }

  case object Metal extends Tile {
    val id = 13
    val name = "metal"
    val walkable = true
    val color = 0xFFB2C0D0 // Steel plate
  }

  case object Glass extends Tile {
    val id = 14
    val name = "glass"
    val walkable = true
    val color = 0xFFAAE4F4 // Glass cyan
  }

  case object EnergyField extends Tile {
    val id = 15
    val name = "energy_field"
    val walkable = false
    override def animates: Boolean = true
    val color = 0xFFB274F0 // Violet force field
  }

  case object Circuit extends Tile {
    val id = 16
    val name = "circuit"
    val walkable = true
    val color = 0xFF24726E // Deck teal
    /** Deck plating, plates two cells across: its variants are a plate's four quarters. */
    override def variantAt(x: Int, y: Int): Int = (x & 1) + 2 * (y & 1)
  }

  /** Open space below the edge of the space maps' arena: flat, nobody can stand there, and it stops
    * a shot as a wall does. Its frames are four skies, picked by position, not an animation. */
  case object Void extends Tile {
    val id = 17
    val name = "void"
    val walkable = false
    override val form: TileForm = TileForm.Pool
    override def animates: Boolean = false
    val color = 0xFF18143E // Deep space
    /** Its four skies scattered, as the ground's variants are: by the blocks' rule its stars stood in columns. */
    override def variantAt(x: Int, y: Int): Int = Tile.scattered(x, y)
  }

  case object Toxic extends Tile {
    val id = 18
    val name = "toxic"
    val walkable = false
    override val form: TileForm = TileForm.Prop
    override def ground: Tile = Circuit
    val color = 0xFF92E848 // Slime green
  }

  case object Plasma extends Tile {
    val id = 19
    val name = "plasma"
    val walkable = false
    override val form: TileForm = TileForm.Prop
    override def ground: Tile = Circuit
    val color = 0xFFFF68B6 // Hot pink
  }

  case object Flowers extends Tile {
    val id = 20
    val name = "flowers"
    val walkable = true
    val color = 0xFF9CD46A // Meadow in flower
  }

  case object Dirt extends Tile {
    val id = 21
    val name = "dirt"
    val walkable = true
    val color = 0xFFC08E5E // Brown earth
  }

  case object Cobblestone extends Tile {
    val id = 22
    val name = "cobblestone"
    val walkable = true
    val color = 0xFFB6B4C0 // Cobbles
  }

  /** Wet ground: dirt, sodden in patches, a puddle and a reed's stub on it. One of the detail
    * grounds (see [[TallGrass]]): it shares the dirt's layer, and is its colour at its edge. */
  case object Marsh extends Tile {
    val id = 23
    val name = "marsh"
    val walkable = true
    val color = 0xFFAA805C // Wet earth
  }

  case object Crystal extends Tile {
    val id = 24
    val name = "crystal"
    val walkable = false
    override val form: TileForm = TileForm.Prop
    override def ground: Tile = Stone
    val color = 0xFFB280F0 // Amethyst
  }

  case object Coral extends Tile {
    val id = 25
    val name = "coral"
    val walkable = false
    override val form: TileForm = TileForm.Prop
    override def ground: Tile = Sand
    val color = 0xFFFF7896 // Coral pink
  }

  case object Ruins extends Tile {
    val id = 26
    val name = "ruins"
    val walkable = false
    override val form: TileForm = TileForm.Prop
    override def ground: Tile = Grass
    val color = 0xFFE8E2D6 // Weathered marble
  }

  /** Grass with cushions of moss and clover in it: a detail ground of the grass's (see [[TallGrass]]). */
  case object Moss extends Tile {
    val id = 27
    val name = "moss"
    val walkable = true
    val color = 0xFF74BE50 // Mossy grass
  }

  case object Obsidian extends Tile {
    val id = 28
    val name = "obsidian"
    val walkable = false
    override val form: TileForm = TileForm.Prop
    override def ground: Tile = Circuit
    val color = 0xFF423868 // Volcanic glass
  }

  case object Cliff extends Tile {
    val id = 29
    val name = "cliff"
    val walkable = false
    val color = 0xFFBE8252 // Earth under grass
    // What shows under the edge of a mass of it with no ground beside it (Cliffs.groundUnder)
    override def ground: Tile = Dirt
  }

  case object Ash extends Tile {
    val id = 30
    val name = "ash"
    val walkable = true
    val color = 0xFF8C8686 // Grey ash
  }

  case object Thorns extends Tile {
    val id = 31
    val name = "thorns"
    val walkable = false
    override val form: TileForm = TileForm.Prop
    override def ground: Tile = Dirt
    val color = 0xFF528446 // Bramble green
  }

  case object Basalt extends Tile {
    val id = 32
    val name = "basalt"
    val walkable = false
    val color = 0xFF605A7A // Dark columns
    // What shows under the edge of a mass of it with no ground beside it (Cliffs.groundUnder)
    override def ground: Tile = Cinder
  }

  /** Stony ground: dirt with a scatter of pebbles on it, a detail ground of the dirt's (see
    * [[TallGrass]]). */
  case object Gravel extends Tile {
    val id = 33
    val name = "gravel"
    val walkable = true
    val color = 0xFFBE9670 // Pebbles in earth
  }

  // Props and ground for the bright maps (the Meadow, the Lagoon, the Snowglobe)

  case object Bush extends Tile {
    val id = 34
    val name = "bush"
    val walkable = false
    override val form: TileForm = TileForm.Prop
    val color = 0xFF5EB456 // Leafy green
  }

  case object Rock extends Tile {
    val id = 35
    val name = "rock"
    val walkable = false
    override val form: TileForm = TileForm.Prop
    val color = 0xFFA8A29A // Weathered grey
  }

  case object Mushroom extends Tile {
    val id = 36
    val name = "mushroom"
    val walkable = false
    override val form: TileForm = TileForm.Prop
    val color = 0xFFFF9234 // Orange cap
  }

  case object Palm extends Tile {
    val id = 37
    val name = "palm"
    val walkable = false
    override val form: TileForm = TileForm.Prop
    override def ground: Tile = Sand
    val color = 0xFF62BE46 // Frond green
  }

  case object Pine extends Tile {
    val id = 38
    val name = "pine"
    val walkable = false
    override val form: TileForm = TileForm.Prop
    override def ground: Tile = Snow
    val color = 0xFF3E9068 // Evergreen
  }

  case object Snowman extends Tile {
    val id = 39
    val name = "snowman"
    val walkable = false
    override val form: TileForm = TileForm.Prop
    override def ground: Tile = Snow
    val color = 0xFFF4F8FF // Snow white
  }

  case object Planks extends Tile {
    val id = 40
    val name = "planks"
    val walkable = true
    val color = 0xFFC8955C // Boardwalk wood
  }

  case object IceBlock extends Tile {
    val id = 41
    val name = "ice_block"
    val walkable = false
    val color = 0xFFA6DEFA // Glacier blue
    // What shows under the edge of a mass of it with no ground beside it (Cliffs.groundUnder)
    override def ground: Tile = Snow
  }

  // The volcano maps (the Crucible, the Caldera, the Cinderlands): scorched rock, with ash lying on
  // it and lava (above) running through it

  case object Cinder extends Tile {
    val id = 42
    val name = "cinder"
    val walkable = true
    val color = 0xFF96706C // Scorched rock
  }

  case object CharredTree extends Tile {
    val id = 43
    val name = "charred_tree"
    val walkable = false
    override val form: TileForm = TileForm.Prop
    override def ground: Tile = Cinder
    val color = 0xFF3E3038 // Burnt wood
  }

  case object MagmaRock extends Tile {
    val id = 44
    val name = "magma_rock"
    val walkable = false
    override val form: TileForm = TileForm.Prop
    override def ground: Tile = Cinder
    val color = 0xFF54404A // Dark rock, cracked and glowing
  }

  // The graveyard maps (the Crypt, the Graveyard, the Necropolis), under the moon

  case object DeadGrass extends Tile {
    val id = 45
    val name = "dead_grass"
    val walkable = true
    val color = 0xFF68867A // Grass by moonlight
  }

  case object Tombstone extends Tile {
    val id = 46
    val name = "tombstone"
    val walkable = false
    override val form: TileForm = TileForm.Prop
    override def ground: Tile = DeadGrass
    val color = 0xFFA9A8BC // Headstone grey
    // Graves stand in rows, every fourth cell: by the usual rule a whole plot of them was one stone
    override def variantAt(x: Int, y: Int): Int = Tile.scattered(x, y)
  }

  case object DeadTree extends Tile {
    val id = 47
    val name = "dead_tree"
    val walkable = false
    override val form: TileForm = TileForm.Prop
    override def ground: Tile = DeadGrass
    val color = 0xFF6E6478 // Bare grey wood
  }

  case object Crypt extends Tile {
    val id = 48
    val name = "crypt"
    val walkable = false
    val color = 0xFF6E6C84 // Mausoleum stone
    // What shows under the edge of a mass of it with no ground beside it (Cliffs.groundUnder)
    override def ground: Tile = DeadGrass
  }

  case object Lantern extends Tile {
    val id = 49
    val name = "lantern"
    val walkable = false
    override val form: TileForm = TileForm.Prop
    override def ground: Tile = DeadGrass
    val color = 0xFFFFC65A // Candlelight
    // Lamps stand at even steps along a path, as the graves do
    override def variantAt(x: Int, y: Int): Int = Tile.scattered(x, y)
  }

  case object Cypress extends Tile {
    val id = 55
    val name = "cypress"
    val walkable = false
    override val form: TileForm = TileForm.Prop
    override def ground: Tile = DeadGrass
    val color = 0xFF3E6E68 // Dark evergreen
  }

  /** The way through a gatehouse between two zones of the MMO's world, which is a gate's pad
    * (Gate; design/mmo.md, *The world*): dark slabs set with runes in lines of light, which the game
    * lights besides, so a door through a border reads as one on any ground. Built in pieces, as
    * flagstones are (GroundEdges takes no part). */
  case object GateFloor extends Tile {
    val id = 56
    val name = "gate_floor"
    val walkable = true
    val color = 0xFF403A7E // Rune-set slate
  }

  /** A gatehouse's tower, either side of the way through: pale dressed stone, a banner down each face. */
  case object Gatehouse extends Tile {
    val id = 57
    val name = "gatehouse"
    val walkable = false
    val color = 0xFFC6CEE2 // Pale dressed stone
  }

  // The desert maps (the Tomb, the Oasis, the Dunes)

  case object Dune extends Tile {
    val id = 50
    val name = "dune"
    val walkable = true
    val color = 0xFFEEC478 // Deep golden sand
  }

  case object Cactus extends Tile {
    val id = 51
    val name = "cactus"
    val walkable = false
    override val form: TileForm = TileForm.Prop
    override def ground: Tile = Dune
    val color = 0xFF5FAE5A // Cactus green
  }

  case object Obelisk extends Tile {
    val id = 52
    val name = "obelisk"
    val walkable = false
    override val form: TileForm = TileForm.Prop
    override def ground: Tile = Dune
    val color = 0xFFD9B77C // Carved sandstone
  }

  case object Mesa extends Tile {
    val id = 53
    val name = "mesa"
    val walkable = false
    val color = 0xFFD27C4E // Red rock
    // What shows under the edge of a mass of it with no ground beside it (Cliffs.groundUnder)
    override def ground: Tile = Dune
  }

  case object Bones extends Tile {
    val id = 54
    val name = "bones"
    val walkable = false
    override val form: TileForm = TileForm.Prop
    override def ground: Tile = Dune
    val color = 0xFFEFE8D6 // Bleached bone
  }

  // A town's tiles (the MMO's Citadel and Acropolis, and what is built out in its wilds:
  // scripts/generate_realm.py; design/mmo.md, *The world*). A building is a mass of blocks: a ring
  // of its walls (House, Hall, Thatch, Marble: their faces a window, a door, a plain wall by where a
  // cell is, their tops the eaves) round a core of its roof a storey higher (Roof, SlateRoof), so a
  // roof steps up from its eaves to its ridge. Everything else is something standing in a street.

  /** A town house's wall: plaster between dark timbers, a window or a door in each face; its top is
    * the eaves of its red tiled roof, which is what it is from above. */
  case object House extends Tile {
    val id = 58
    val name = "house"
    val walkable = false
    val color = 0xFFB84A34 // Its eaves: clay tiles, a shade deeper than the roof's
  }

  /** A roof of red clay tiles, a storey over the walls round it. */
  case object Roof extends Tile {
    val id = 59
    val name = "roof"
    val walkable = false
    val color = 0xFFC8553C // Clay tiles
  }

  /** A hall's wall of pale dressed stone (a guildhall, a chapel, a barracks), a lancet window, a
    * door or a buttress in each face; its top is the eaves of its slate roof, which is what it is
    * from above. */
  case object Hall extends Tile {
    val id = 60
    val name = "hall"
    val walkable = false
    val color = 0xFF4E6C9C // Its eaves: slate, a shade deeper than the roof's
  }

  /** A roof of blue slate, a storey over the walls round it. */
  case object SlateRoof extends Tile {
    val id = 61
    val name = "slate_roof"
    val walkable = false
    val color = 0xFF5878A8 // Slate
  }

  /** A cottage, a barn or a hut: boards under a roof of thatch. */
  case object Thatch extends Tile {
    val id = 62
    val name = "thatch"
    val walkable = false
    val color = 0xFFD8B45C // Straw
  }

  /** A castle's wall and its towers: big blocks of blue-grey stone, an arrow slit or a pennant in a
    * face, battlements along the top of each face and a flagged walk on it. Not a gatehouse's pale
    * stone ([[Gatehouse]]): that is a zone's door. */
  case object Castle extends Tile {
    val id = 63
    val name = "castle"
    val walkable = false
    val color = 0xFF8C94AC // Castle stone
  }

  /** A temple's wall of white marble, half columns along its faces. */
  case object Marble extends Tile {
    val id = 64
    val name = "marble"
    val walkable = false
    val color = 0xFFF0ECE4 // Marble
  }

  /** A market stall under a striped awning. */
  case object Stall extends Tile {
    val id = 65
    val name = "stall"
    val walkable = false
    override val form: TileForm = TileForm.Prop
    override def ground: Tile = Cobblestone
    val color = 0xFFD86A5A // Awning red
    // Stalls stand in rows
    override def variantAt(x: Int, y: Int): Int = Tile.scattered(x, y)
  }

  /** What is stacked in a yard or on a quay: barrels, crates, sacks, a handcart. */
  case object Crates extends Tile {
    val id = 66
    val name = "crates"
    val walkable = false
    override val form: TileForm = TileForm.Prop
    override def ground: Tile = Cobblestone
    val color = 0xFFB0824C // Crate wood
    override def variantAt(x: Int, y: Int): Int = Tile.scattered(x, y)
  }

  /** A statue on its plinth. */
  case object Statue extends Tile {
    val id = 67
    val name = "statue"
    val walkable = false
    override val form: TileForm = TileForm.Prop
    override def ground: Tile = Stone
    val color = 0xFFC8CCD4 // Carved stone
    override def variantAt(x: Int, y: Int): Int = Tile.scattered(x, y)
  }

  /** A banner on a pole, along an avenue, by a gate, over a camp. */
  case object Banner extends Tile {
    val id = 68
    val name = "banner"
    val walkable = false
    override val form: TileForm = TileForm.Prop
    override def ground: Tile = Cobblestone
    val color = 0xFFC43446 // Banner red
    override def variantAt(x: Int, y: Int): Int = Tile.scattered(x, y)
  }

  /** A street lamp, which sheds light as a graveyard's lantern does. */
  case object Lamp extends Tile {
    val id = 69
    val name = "lamp"
    val walkable = false
    override val form: TileForm = TileForm.Prop
    override def ground: Tile = Cobblestone
    val color = 0xFFFFD27A // Lamplight
    override def variantAt(x: Int, y: Int): Int = Tile.scattered(x, y)
  }

  /** A farm's haystack, its bales and sheaves, a scarecrow. */
  case object Haystack extends Tile {
    val id = 70
    val name = "haystack"
    val walkable = false
    override val form: TileForm = TileForm.Prop
    override def ground: Tile = Grass
    val color = 0xFFE2C25E // Hay
    override def variantAt(x: Int, y: Int): Int = Tile.scattered(x, y)
  }

  /** A camp's tent. */
  case object Tent extends Tile {
    val id = 71
    val name = "tent"
    val walkable = false
    override val form: TileForm = TileForm.Prop
    override def ground: Tile = Grass
    val color = 0xFFE4D8BC // Canvas
    override def variantAt(x: Int, y: Int): Int = Tile.scattered(x, y)
  }

  /** A marble column standing whole (a broken one is [[Ruins]]). */
  case object Column extends Tile {
    val id = 72
    val name = "column"
    val walkable = false
    override val form: TileForm = TileForm.Prop
    override def ground: Tile = Stone
    val color = 0xFFECE8E0 // Marble
    // Colonnades stand at even steps
    override def variantAt(x: Int, y: Int): Int = Tile.scattered(x, y)
  }

  /** A well, or a small fountain. */
  case object Well extends Tile {
    val id = 73
    val name = "well"
    val walkable = false
    override val form: TileForm = TileForm.Prop
    override def ground: Tile = Cobblestone
    val color = 0xFF8FA6B8 // Wet stone
    override def variantAt(x: Int, y: Int): Int = Tile.scattered(x, y)
  }

  // The wilds' detail (scripts/generate_tiles.py, *The wilds*): what the MMO's world lays over its
  // plain ground so a stretch of it isn't one tile from end to end, and what stands in each biome.

  /** Grass grown long. The first of the detail grounds: a ground with a little something on it, as
    * [[Flowers]] is grass in flower. Each shares its plain ground's layer in [[GroundEdges]] (so
    * nothing is drawn where the two meet, and it meets everything else as the plain ground does) and
    * is that ground's colour to its edge; its own `color` is the plain ground's a shade toward what
    * lies on it. A map lays them in swathes: ground is one opaque diamond a cell whatever its
    * tile, so the variety costs the renderer nothing. With it: [[LeafLitter]] and [[Moss]] (grass),
    * [[SnowDrift]] (snow), [[CrackedIce]] (ice), [[Shells]] (sand), [[Ripples]] (the desert's deep
    * sand), [[Scoria]] (the volcano's rock), [[Rubble]] (the graveyard's grass), and
    * [[CrackedEarth]], [[Marsh]] and [[Gravel]] (dirt). */
  case object TallGrass extends Tile {
    val id = 74
    val name = "tall_grass"
    val walkable = true
    val color = 0xFF74C44C // Longer, deeper grass
  }

  /** A wood's floor: grass with fallen leaves and a twig on it. */
  case object LeafLitter extends Tile {
    val id = 75
    val name = "leaf_litter"
    val walkable = true
    val color = 0xFF8CC454 // Grass under fallen leaves
  }

  /** Snow the wind has rippled, dry grass showing through. */
  case object SnowDrift extends Tile {
    val id = 76
    val name = "snow_drift"
    val walkable = true
    val color = 0xFFE8F0FC // Snow in blue ripples
  }

  /** Ice with fine cracks across it and a dusting of snow. */
  case object CrackedIce extends Tile {
    val id = 77
    val name = "cracked_ice"
    val walkable = true
    val color = 0xFFCCEEFD // Ice, cracked pale
  }

  /** Sand with shells, a starfish and pebbles on it. */
  case object Shells extends Tile {
    val id = 78
    val name = "shells"
    val walkable = true
    val color = 0xFFFAE0B2 // Sand with shells
  }

  /** The desert's deep sand combed into long ripples, a stone and a dry tuft in it. */
  case object Ripples extends Tile {
    val id = 79
    val name = "ripples"
    val walkable = true
    val color = 0xFFE8BC70 // Rippled golden sand
  }

  /** The volcano's scorched rock, cracked as it cooled, clinker and ash on it. Nothing on it
    * glows: the lava beside it is what does. */
  case object Scoria extends Tile {
    val id = 80
    val name = "scoria"
    val walkable = true
    val color = 0xFF8A6664 // Cracked scorched rock
  }

  /** The graveyard's grass where nothing is tended: dead leaves, a root, a chip of stone or bone. */
  case object Rubble extends Tile {
    val id = 81
    val name = "rubble"
    val walkable = true
    val color = 0xFF70867C // Littered moonlit grass
  }

  /** Dirt dried hard, a web of cracks across it. */
  case object CrackedEarth extends Tile {
    val id = 82
    val name = "cracked_earth"
    val walkable = true
    val color = 0xFFB88658 // Dry cracked earth
  }

  /** A field of wheat, in rows along the world's x that run on from cell to cell: ground built in
    * pieces, as a boardwalk is (no layer in [[GroundEdges]]), for a farm's square fields. */
  case object Wheat extends Tile {
    val id = 83
    val name = "wheat"
    val walkable = true
    val color = 0xFFEEC860 // Wheat gold
  }

  /** A ploughed field: brown ridges in the same rows as the [[Wheat]]'s, darker than the dirt. */
  case object Furrows extends Tile {
    val id = 84
    val name = "furrows"
    val walkable = true
    val color = 0xFF966848 // Turned earth
  }

  /** A clump of reeds and cattails at a marsh's edge. */
  case object Reeds extends Tile {
    val id = 85
    val name = "reeds"
    val walkable = false
    override val form: TileForm = TileForm.Prop
    override def ground: Tile = Marsh
    val color = 0xFF7CAC5A // Reed green
  }

  /** What is left of a tree: a stump, a fallen mossy log, a stump with toadstools, a broken snag. */
  case object Stump extends Tile {
    val id = 86
    val name = "stump"
    val walkable = false
    override val form: TileForm = TileForm.Prop
    override def ground: Tile = Grass
    val color = 0xFF96623A // Bark
  }

  /** A scarecrow on its pole, in a field. */
  case object Scarecrow extends Tile {
    val id = 87
    val name = "scarecrow"
    val walkable = false
    override val form: TileForm = TileForm.Prop
    override def ground: Tile = Dirt
    val color = 0xFFDCB25C // Straw
    override def variantAt(x: Int, y: Int): Int = Tile.scattered(x, y)
  }

  /** A signpost where ways part: a wooden post, a board or two pointing. */
  case object Signpost extends Tile {
    val id = 88
    val name = "signpost"
    val walkable = false
    override val form: TileForm = TileForm.Prop
    override def ground: Tile = Path
    val color = 0xFFD6A86E // Board wood
    override def variantAt(x: Int, y: Int): Int = Tile.scattered(x, y)
  }

  /** A bowl of fire on its stand, which sheds light as a street lamp does, warmer and livelier. */
  case object Brazier extends Tile {
    val id = 89
    val name = "brazier"
    val walkable = false
    override val form: TileForm = TileForm.Prop
    override def ground: Tile = Stone
    val color = 0xFFFFB442 // Firelight
    override def variantAt(x: Int, y: Int): Int = Tile.scattered(x, y)
  }

  /** A light mast, the space colony's own: a slim metal post, a cyan-white light at its head,
    * which sheds that light on the ground round it. */
  case object Pylon extends Tile {
    val id = 90
    val name = "pylon"
    val walkable = false
    override val form: TileForm = TileForm.Prop
    override def ground: Tile = Dirt
    val color = 0xFF82ECFF // Its light
    override def variantAt(x: Int, y: Int): Int = Tile.scattered(x, y)
  }

  /** Pots left standing: an amphora, a pair of jars, a broken one, a wide bowl. */
  case object Urn extends Tile {
    val id = 91
    val name = "urn"
    val walkable = false
    override val form: TileForm = TileForm.Prop
    override def ground: Tile = Stone
    val color = 0xFFD88256 // Fired clay
    override def variantAt(x: Int, y: Int): Int = Tile.scattered(x, y)
  }

  /** A camp's fire in its ring of stones, which sheds its light on the ground round it. */
  case object Campfire extends Tile {
    val id = 92
    val name = "campfire"
    val walkable = false
    override val form: TileForm = TileForm.Prop
    override def ground: Tile = Dirt
    val color = 0xFFF67030 // Flame
    override def variantAt(x: Int, y: Int): Int = Tile.scattered(x, y)
  }

  /** A stone stood on end long ago: plain, leaning, lichened, carved with a spiral. */
  case object StandingStone extends Tile {
    val id = 93
    val name = "standing_stone"
    val walkable = false
    override val form: TileForm = TileForm.Prop
    override def ground: Tile = Grass
    val color = 0xFFA0A2AE // Weathered stone
    // Stones stand in rings and rows
    override def variantAt(x: Int, y: Int): Int = Tile.scattered(x, y)
  }

  // The MMO's buildings players walk into (design/mmo.md, *Buildings*; scripts/generate_tiles.py):
  // the step before a marked building's door, the floors inside, the sign that says whose door it
  // is, and what stands inside a tavern, a shop and a bank. The three grounds are built in pieces
  // (GroundEdges takes no part); the furniture stands on the boards, the signs on the cobbles.

  /** The step before a marked building's door, which is where stepping in takes you inside (and, in
    * a gap in a room's wall, out again): a slab of warm sandstone a cell, a strip of brass round it
    * and a red mat on it, which the game lights warm, so a doorway reads as one on any ground. */
  case object Threshold extends Tile {
    val id = 94
    val name = "threshold"
    val walkable = true
    val color = 0xFFE6A468 // Warm sandstone
  }

  /** The wooden floor inside a tavern or a shop: oak boards in rows along the world's x, butted
    * tight end to end, which run on from cell to cell as a boardwalk's do. */
  case object Floorboards extends Tile {
    val id = 95
    val name = "floorboards"
    val walkable = true
    val color = 0xFFC68856 // Oak
  }

  /** A carpet for a bank's or a tavern's floor: deep red panels edged in gold, a medallion in each,
    * so a rectangle of it is one rug. */
  case object Rug extends Tile {
    val id = 96
    val name = "rug"
    val walkable = true
    val color = 0xFFBE363E // Deep red
  }

  /** The sign standing beside a tavern's door: a big board hung from an arm, a foaming tankard on
    * green in a gold rim. With the shop's and the bank's (one family, the board's colour and its
    * picture apart), what marks a building as one to walk into. */
  case object TavernSign extends Tile {
    val id = 97
    val name = "tavern_sign"
    val walkable = false
    override val form: TileForm = TileForm.Prop
    override def ground: Tile = Cobblestone
    val color = 0xFF349654 // Its board's green
    override def variantAt(x: Int, y: Int): Int = Tile.scattered(x, y)
  }

  /** The sign beside a shop's door: a sack of goods on blue. */
  case object ShopSign extends Tile {
    val id = 98
    val name = "shop_sign"
    val walkable = false
    override val form: TileForm = TileForm.Prop
    override def ground: Tile = Cobblestone
    val color = 0xFF3A6CD6 // Its board's blue
    override def variantAt(x: Int, y: Int): Int = Tile.scattered(x, y)
  }

  /** The sign beside a bank's door: stacks of gold coins on purple. */
  case object BankSign extends Tile {
    val id = 99
    val name = "bank_sign"
    val walkable = false
    override val form: TileForm = TileForm.Prop
    override def ground: Tile = Cobblestone
    val color = 0xFF8248BE // Its board's purple
    override def variantAt(x: Int, y: Int): Int = Tile.scattered(x, y)
  }

  /** A tavern's table: round with mugs on it, with a candle and plates, with cards and coins, a
    * small square one with stools round it. */
  case object Table extends Tile {
    val id = 100
    val name = "table"
    val walkable = false
    override val form: TileForm = TileForm.Prop
    override def ground: Tile = Floorboards
    val color = 0xFFB87C4C // Table wood
    // Tables stand in rows across a room
    override def variantAt(x: Int, y: Int): Int = Tile.scattered(x, y)
  }

  /** Barrels and kegs: one barrel, two, a keg on a trestle with its tap, a barrel with a mug on it. */
  case object Barrel extends Tile {
    val id = 101
    val name = "barrel"
    val walkable = false
    override val form: TileForm = TileForm.Prop
    override def ground: Tile = Floorboards
    val color = 0xFFB87C48 // Barrel oak
    override def variantAt(x: Int, y: Int): Int = Tile.scattered(x, y)
  }

  /** A counter (a tavern's bar, a shop's, a bank's) the whole length of its cell along the world's
    * x, so counters side by side along x are one long counter: bare, or with mugs and a tap, goods
    * and scales, a ledger and coins on it. */
  case object Counter extends Tile {
    val id = 102
    val name = "counter"
    val walkable = false
    override val form: TileForm = TileForm.Prop
    override def ground: Tile = Floorboards
    val color = 0xFF9C623E // Dark panelled wood
    override def variantAt(x: Int, y: Int): Int = Tile.scattered(x, y)
  }

  /** Tall shelves of goods against the wall at the back of the cell (its low-y side), their open
    * front toward the room's high y: potions, bolts of cloth, tools, jars. */
  case object Shelf extends Tile {
    val id = 103
    val name = "shelf"
    val walkable = false
    override val form: TileForm = TileForm.Prop
    override def ground: Tile = Floorboards
    val color = 0xFF966440 // Shelf wood
    override def variantAt(x: Int, y: Int): Int = Tile.scattered(x, y)
  }

  /** A stone fireplace against the wall at the back of the cell, a fire burning in it, which sheds
    * its light on the floor round it as a brazier does. */
  case object Hearth extends Tile {
    val id = 104
    val name = "hearth"
    val walkable = false
    override val form: TileForm = TileForm.Prop
    override def ground: Tile = Floorboards
    val color = 0xFFB2AAA6 // Hearth stone
    override def variantAt(x: Int, y: Int): Int = Tile.scattered(x, y)
  }

  /** A bank's: an iron-bound strongbox, a safe, sacks of coin, a little vault door on a stone plinth. */
  case object Strongbox extends Tile {
    val id = 105
    val name = "strongbox"
    val walkable = false
    override val form: TileForm = TileForm.Prop
    override def ground: Tile = Floorboards
    val color = 0xFF585C78 // Iron
    override def variantAt(x: Int, y: Int): Int = Tile.scattered(x, y)
  }

  // The Hollow's (plans/mmo-zones-2-hollow.md; scripts/generate_tiles.py, *The Hollow*): an autumn at dusk that
  // never ends. Its turf gone to straw and the two drifts laid over it, the maples that read from a screen away,
  // a field of pumpkins, black iron, and a witch's cauldron on its fire.

  /** The Hollow's ground: turf gone ochre and olive, its tufts to straw. A layer of its own in
    * [[GroundEdges]], above the grass's; its two drifts share it. */
  case object AutumnGrass extends Tile {
    val id = 106
    val name = "autumn_grass"
    val walkable = true
    val color = 0xFF9C8A4A // Autumn turf
  }

  /** Fallen maple leaves on the autumn grass, red over gold, a few to a cell: a detail of [[AutumnGrass]]. */
  case object RedLeaves extends Tile {
    val id = 107
    val name = "red_leaves"
    val walkable = true
    val color = 0xFFA37540 // Autumn turf under fallen leaves
  }

  /** Low heather in purple cushions on the autumn grass: the moors' own drift, a detail of [[AutumnGrass]]. */
  case object Heather extends Tile {
    val id = 108
    val name = "heather"
    val walkable = true
    val color = 0xFF977D5C // Turf in heather
  }

  /** A maple: a round crown of orange, of red, of gold, or one half bare, the brightest thing on the
    * Hollow's ground. */
  case object Maple extends Tile {
    val id = 109
    val name = "maple"
    val walkable = false
    override val form: TileForm = TileForm.Prop
    override def ground: Tile = AutumnGrass
    val color = 0xFFE8832A // Pumpkin-orange leaves
  }

  /** A field of pumpkins in rows along the world's x on dark soil, a vine along each row and the
    * pumpkins at steps that come round with the cell: built in pieces as [[Wheat]] is (no layer in
    * [[GroundEdges]]), for a plot's rectangle. */
  case object Pumpkins extends Tile {
    val id = 110
    val name = "pumpkins"
    val walkable = true
    val color = 0xFF5E4232 // Dark soil
  }

  /** Black wrought-iron railings on a stone foot, spear points along their top: built a cell at a
    * time, as the [[Fence]] is, and it stops a shot as the wooden one does. */
  case object IronFence extends Tile {
    val id = 111
    val name = "iron_fence"
    val walkable = false
    val color = 0xFF2E2C38 // Wrought iron
  }

  /** A witch's cauldron on its fire: an iron pot of green brew, bubbles rising, which sheds a green
    * light on the ground round it. */
  case object Cauldron extends Tile {
    val id = 112
    val name = "cauldron"
    val walkable = false
    override val form: TileForm = TileForm.Prop
    override def ground: Tile = Marsh
    val color = 0xFF9BE86A // Witch green
    override def variantAt(x: Int, y: Int): Int = Tile.scattered(x, y)
  }

  // The Tangle's (plans/mmo-zones-3-tangle.md; scripts/generate_tiles.py, *The Tangle*): a jungle river's delta.
  // The great tree its canopy is a wood of, the mangrove that stands in its pools' edges on its stilt roots, the
  // delta's black water, the giant flowers of its glades, and the glowing toadstools that light its dark lands.

  /** A great tree of the jungle: a trunk on flaring buttress roots, a crown in three masses, vines hanging from
    * it. Taller and wider than a [[Tree]]: a wood of them is the Tangle's canopy. One variant has an orchid on
    * its vine, one moss on its buttresses, one a parrot in its crown: scattered, since by the usual rule a wood
    * of them had a parrot every fourth tree along every row, a lattice of red dots, and the parrot's is one
    * tree in sixteen (a plain crown otherwise), a bird now and then and not a flock. */
  case object JungleTree extends Tile {
    val id = 113
    val name = "jungle_tree"
    val walkable = false
    override val form: TileForm = TileForm.Prop
    override def ground: Tile = Grass
    val color = 0xFF145C3A // Deep jungle
    override def variantAt(x: Int, y: Int): Int = {
      val v = Tile.scattered(x, y)
      if (v == 3 && !Tile.oneIn(x, y, 4)) 2 else v
    }
  }

  /** A mangrove: a small crown on a cage of stilt roots, standing in wet ground or a pool's edge. */
  case object Mangrove extends Tile {
    val id = 114
    val name = "mangrove"
    val walkable = false
    override val form: TileForm = TileForm.Prop
    override def ground: Tile = Marsh
    val color = 0xFF5C7834 // Mangrove olive
  }

  /** The delta's black water: still and teal-black, flown over as water is. Its four frames are four
    * stillnesses picked by position, not an animation: a faint sheen on two, a lily pad on one and a pad with a
    * lotus on another. A pad sits in the middle of its cell, so pads on one cell in two (as four scattered
    * variants put them) stood on the cells' grid, polka dots over a channel: a pad is one cell in twelve and
    * a lotus one in forty-eight, the rest sheen. A layer of its own in [[GroundEdges]], just under the water's. */
  case object Blackwater extends Tile {
    val id = 115
    val name = "blackwater"
    val walkable = false
    override val form: TileForm = TileForm.Pool
    override val stopsProjectiles: Boolean = false
    override def animates: Boolean = false
    val color = 0xFF1C4B4A // Blackwater
    override def variantAt(x: Int, y: Int): Int =
      if (Tile.oneIn(x, y, 12)) (if (Tile.oneIn(y, x, 4)) 3 else 1)
      else Tile.scattered(x, y) & 2   // 0 or 2: the sheens
  }

  /** A flower as tall as a character, in the Tangle's glades: a magenta orchid, an orange hibiscus, a yellow
    * one, a blue one. The only warm colours in the zone. */
  case object GiantFlower extends Tile {
    val id = 116
    val name = "giant_flower"
    val walkable = false
    override val form: TileForm = TileForm.Prop
    override def ground: Tile = Grass
    val color = 0xFFD94FB3 // Orchid
  }

  /** A cluster of toadstools glowing cyan-green, which light the ground round them in the game: the Tangle's
    * lamps, along its roads and out in its dark lands. Set out at even steps, so its variant is scattered. */
  case object Glowcap extends Tile {
    val id = 117
    val name = "glowcap"
    val walkable = false
    override val form: TileForm = TileForm.Prop
    override def ground: Tile = Marsh
    val color = 0xFF7CF5C8 // Glowcap
    override def variantAt(x: Int, y: Int): Int = Tile.scattered(x, y)
  }

  // The Aerie's (plans/mmo-zones-4-aerie.md; scripts/generate_tiles.py, *The Aerie*): peaks above a sea of cloud.
  // The cloud its peaks stand in, the dark slate of its storm fields, the star court's midnight paving, a roc's nest
  // and the lightning rods that light its roads.

  /** The top of a cloud, which the Aerie's peaks stand in: a step under white, soft blue hollows in it, flown over
    * as water is (nobody stands on it). Its four frames are four stillnesses picked by position, not an animation,
    * and the hollows are soft and scattered, so a sea of it is no lattice. A layer of its own in [[GroundEdges]],
    * the lowest but open space's: every ground that meets it stands on a drop of bare rock over it. */
  case object Cloud extends Tile {
    val id = 118
    val name = "cloud"
    val walkable = false
    override val form: TileForm = TileForm.Pool
    override val stopsProjectiles: Boolean = false
    override def animates: Boolean = false
    val color = 0xFFE8EEF8 // A step under white
    override def variantAt(x: Int, y: Int): Int = Tile.scattered(x, y)
  }

  /** Dark blue-grey rock, flat, a seam or two a cell: the ground of the Aerie's storm fields. A layer of its own in
    * [[GroundEdges]], high in the order: only grass spills over it. */
  case object Slate extends Tile {
    val id = 119
    val name = "slate"
    val walkable = true
    val color = 0xFF4F5878 // Storm slate
  }

  /** Midnight-blue flags, one in three set with a small constellation in gold line: the floors of the Aerie's star
    * court. Built in pieces, as a gate's floor is (GroundEdges takes no part); not lit. Which flags have a
    * constellation is by a hash of their own, so a floor of it is no lattice of stars. */
  case object StarPaving extends Tile {
    val id = 120
    val name = "star_paving"
    val walkable = true
    val color = 0xFF2F3A6B // Star paving
    override def variantAt(x: Int, y: Int): Int =
      if (Tile.oneIn(x, y, 3)) 2 + (Tile.scattered(x, y) & 1) else Tile.scattered(x, y) & 1
  }

  /** A roc's nest of sticks, a cell across and low, in the Aerie's eyries: with eggs, with broken shell, empty, with a
    * feather or two. Set out in twos and threes, so its variant is scattered. */
  case object Nest extends Tile {
    val id = 121
    val name = "nest"
    val walkable = false
    override val form: TileForm = TileForm.Prop
    override def ground: Tile = Dirt
    val color = 0xFF96704A // Sticks
    override def variantAt(x: Int, y: Int): Int = Tile.scattered(x, y)
  }

  /** A brass lightning rod on a stone foot, a crackle of light at its tip, which lights the ground round it a pale blue
    * in the game: the Aerie's road light, and what stands in rings in its storm fields and round its Storm Spire. Set
    * out at even steps, so its variant is scattered. */
  case object LightningRod extends Tile {
    val id = 122
    val name = "lightning_rod"
    val walkable = false
    override val form: TileForm = TileForm.Prop
    override def ground: Tile = Stone
    val color = 0xFFBFE8FF // Lightning
    override def variantAt(x: Int, y: Int): Int = Tile.scattered(x, y)
  }

  // The Shogunate's (plans/mmo-zones-5-shogunate.md; scripts/generate_tiles.py, *The Shogunate*): the far east in
  // spring. Its cherries and the petals fallen under them, its bamboo, its rice standing in water, the vermilion of
  // its torii and its bridges, the stone lanterns that light its roads, and the white walls of its town.

  /** A cherry tree in blossom: the round tree's crown in three pinks and one in white, a dark trunk, inked as every
    * tree is. Set out in orchards at even steps, so its variant is scattered (by the usual rule an orchard of them was
    * one colour). */
  case object Sakura extends Tile {
    val id = 123
    val name = "sakura"
    val walkable = false
    override val form: TileForm = TileForm.Prop
    override def ground: Tile = Grass
    val color = 0xFFF6B7C8 // Sakura pink
    override def variantAt(x: Int, y: Int): Int = Tile.scattered(x, y)
  }

  /** Grass strewn with fallen cherry petals: a detail of [[Grass]], its colour to its edge, pink in its middle. */
  case object Petals extends Tile {
    val id = 124
    val name = "petals"
    val walkable = true
    val color = 0xFF9ECA6C // Grass under fallen petals
  }

  /** Bamboo: three or four tall culms with their leaves, the ground showing between, a forest of it the densest thing
    * in the game. */
  case object Bamboo extends Tile {
    val id = 125
    val name = "bamboo"
    val walkable = false
    override val form: TileForm = TileForm.Prop
    override def ground: Tile = Grass
    val color = 0xFF7DB548 // Bamboo green
  }

  /** A rice paddy: standing water the colour of jade with the rice in rows along the world's x that run on from cell
    * to cell, walked through as a field of wheat is: ground built in pieces, as [[Wheat]] is (no layer in
    * [[GroundEdges]]), for a plot's rectangle. */
  case object Paddy extends Tile {
    val id = 126
    val name = "paddy"
    val walkable = true
    val color = 0xFF7CC7B4 // Paddy water
  }

  /** A torii: a vermilion gate, two posts and two lintels, square to the eye, a cell across. It stands beside a way,
    * never over it; set out at even steps down a shrine's walk, so its variant is scattered. */
  case object Torii extends Tile {
    val id = 127
    val name = "torii"
    val walkable = false
    override val form: TileForm = TileForm.Prop
    override def ground: Tile = Stone
    val color = 0xFFD9422B // Vermilion
    override def variantAt(x: Int, y: Int): Int = Tile.scattered(x, y)
  }

  /** A stone lantern on its post, its window lit warm, which lights the ground round it as a street lamp does: the
    * Shogunate's road light. Set out at even steps, so its variant is scattered. */
  case object StoneLantern extends Tile {
    val id = 128
    val name = "stone_lantern"
    val walkable = false
    override val form: TileForm = TileForm.Prop
    override def ground: Tile = Stone
    val color = 0xFFFFD68C // Lantern light
    override def variantAt(x: Int, y: Int): Int = Tile.scattered(x, y)
  }

  /** The Shogunate's wall: white plaster between dark timbers on a stone footing, a paper screen, a sliding door, a
    * lattice or plain plaster in a face by where the cell is; its top the eaves of the blue-grey tiled roof over it,
    * which is what it is from above. A building's ring of wall, as [[House]]'s is, and the town's wall. */
  case object Shoji extends Tile {
    val id = 129
    val name = "shoji"
    val walkable = false
    val color = 0xFF4E6C9C // Its eaves: tiles, a shade deeper than the slate roof's
  }

  /** A bridge's deck of vermilion planks, a rail's shadow along it: the Shogunate's bridges and its town's ways over
    * its moat. Built in pieces, as [[Planks]] are (no layer in [[GroundEdges]]). */
  case object RedPlanks extends Tile {
    val id = 130
    val name = "red_planks"
    val walkable = true
    val color = 0xFFC44632 // Vermilion deck
  }

  // The Metropolis's (plans/mmo-zones-6-metropolis.md; scripts/generate_tiles.py, *The Metropolis*): a night city on a
  // grid of canals. Its wet asphalt, its towers' walls of dark glass with their windows lit and the roofs a storey over
  // them, the neon signs and vending machines that light it, the stacks' server racks, the docks' shipping containers,
  // and the reactor park's glowing coolant.

  /** Wet asphalt, near black: a faint sheen, a seam, nothing else. The quietest ground in the game and the darkest,
    * so everything reads on it and the city's lights are what colour it. A layer of its own in [[GroundEdges]], low
    * among them with the pavings: grass and dirt spill over it. */
  case object Asphalt extends Tile {
    val id = 131
    val name = "asphalt"
    val walkable = true
    val color = 0xFF232A3B // Asphalt
  }

  /** A tower's wall of dark glass and steel, its windows lit amber, lit cyan, dark, or a door, by where the cell is;
    * its top the parapet of the roof over it. A building's ring of wall, as [[House]]'s is, and the face of the
    * Metropolis's range of towers. Its windows are painted, not lights of the game's: there are thousands. */
  case object Tower extends Tile {
    val id = 132
    val name = "tower"
    val walkable = false
    val color = 0xFF343A54 // Dark glass
  }

  /** A tower's flat roof a storey over its walls: a vent, a water tank, a skylight, or bare, by where the cell is, and
    * a line of neon along its edge. A building's core, as [[Roof]] is, and the field behind the face of the range. */
  case object Rooftop extends Tile {
    val id = 133
    val name = "rooftop"
    val walkable = false
    val color = 0xFF545A70 // Roof felt
  }

  /** A neon sign on its post, its panel lit with bars of writing in magenta, cyan, amber or green: the colour of its
    * light in the game too. Set out at even steps (along a pass, a shop's faces), so its variant is scattered, and
    * its light follows its variant. */
  case object NeonSign extends Tile {
    val id = 134
    val name = "neon_sign"
    val walkable = false
    override val form: TileForm = TileForm.Prop
    override def ground: Tile = Asphalt
    val color = 0xFFFF3FA4 // Neon magenta
    override def variantAt(x: Int, y: Int): Int = Tile.scattered(x, y)
  }

  /** A vending machine, corner on, its front lit: a small pale light of its own in the game. It stands against a
    * wall, by turns with a sign down a pass. */
  case object Vending extends Tile {
    val id = 135
    val name = "vending"
    val walkable = false
    override val form: TileForm = TileForm.Prop
    override def ground: Tile = Asphalt
    val color = 0xFFDCECFF // Its lit front
    override def variantAt(x: Int, y: Int): Int = Tile.scattered(x, y)
  }

  /** A server rack: a tall cabinet, rounded and inked all round, rows of small green and cyan lights down its front,
    * standing a little over a character. The stacks set them out in long rows on the deck; none sheds light in the
    * game (rows of them would use the light pool up). */
  case object ServerRack extends Tile {
    val id = 136
    val name = "server_rack"
    val walkable = false
    override val form: TileForm = TileForm.Prop
    override def ground: Tile = Circuit
    val color = 0xFF1E343C // Its cabinet
    override def variantAt(x: Int, y: Int): Int = Tile.scattered(x, y)
  }

  /** A shipping container, ribbed, its doors on one end, in red, blue, yellow or teal: lower than a wall. Stacked in
    * clumps it is the docks' stack yard; which colour a cell is is scattered, so a clump is no pattern. */
  case object Container extends Tile {
    val id = 137
    val name = "container"
    val walkable = false
    val color = 0xFFC8463C // Container red
    override def variantAt(x: Int, y: Int): Int = Tile.scattered(x, y)
  }

  /** The reactor park's coolant: acid-green liquid in slow swirls, flown over as water is, and lit as lava is (a light
    * to every fourth cell each way). A layer of its own in [[GroundEdges]], over the lava's, with a glow of its own
    * where anything meets it. */
  case object Coolant extends Tile {
    val id = 138
    val name = "coolant"
    val walkable = false
    override val form: TileForm = TileForm.Pool
    override val stopsProjectiles: Boolean = false
    val color = 0xFF92E848 // Acid green
  }

  /** What a landmark stands on (the MMO's wonders: [[Landmark]], design/mmo.md, *Wonders*): a cell nobody walks
    * or shoots through, with nothing of its own to draw. The ground round it is laid under it, as under any prop
    * ([[groundUnder]], which looks further for a cell of it shut in by others), and what is seen standing there is
    * the landmark's own art, which the client draws over its cells (client/render, `LandmarkPainter`). */
  case object Footing extends Tile {
    val id = 139
    val name = "footing"
    val walkable = false
    override val form: TileForm = TileForm.Prop
    val color = 0xFF8C8A96 // Worked stone
  }

  // The Arcanum's (plans/mmo-bigger-world-zone-arcanum.md; scripts/generate_tiles.py, *The Arcanum*): a mages' country in
  // a violet twilight, broken into shards over chasms of aether. Its violet grass and the motes of light in it, the
  // aether, the standing stones cut with glowing runes that light its roads and stand in rows in its fields, the
  // library's fallen shelves and the pages blown over its paving, the alchemists' glassware and the heights' brass.

  /** The Arcanum's grass: short turf in a blue violet, quiet, a soft lay or two. A layer of its own in [[GroundEdges]], on
    * top of them all: it spills over every other ground, as the Hollow's autumn grass does. */
  case object Gloam extends Tile {
    val id = 140
    val name = "gloam"
    val walkable = true
    val color = 0xFF7C70B8 // Gloam violet
  }

  /** Gloam with motes of pale light caught in it and now and then a rune scratched in the turf: a detail of [[Gloam]],
    * its colour to its edge. The rune is one cell in eleven, scattered (`Tile.oneIn`), so a field of it is no lattice, and
    * the three motes a third each of the rest. */
  case object Glimmer extends Tile {
    val id = 141
    val name = "glimmer"
    val walkable = true
    val color = 0xFF8578C2 // Gloam with motes in it
    override def variantAt(x: Int, y: Int): Int =
      if (Tile.oneIn(x, y, 11)) 3 else Tile.scatteredOf(x, y, 3)
  }

  /** Raw magic lying in the Arcanum's chasms: deep violet, pale cyan swirls turning slowly in it and specks of light,
    * flown over as water is (nobody stands on it). The zone's sea. A layer of its own in [[GroundEdges]], with the pools
    * over the coolant's, carrying a soft cyan glow where anything meets it; lit here and there as lava is. */
  case object Aether extends Tile {
    val id = 142
    val name = "aether"
    val walkable = false
    override val form: TileForm = TileForm.Pool
    override val stopsProjectiles: Boolean = false
    val color = 0xFF3E3478 // Aether's deep
  }

  /** A standing stone of grey-violet rock, runes cut down its face glowing cyan, which lights the ground round it in the
    * game: the Arcanum's road light, and what its rune fields set out in long rows. Tall, broad, leaning or a pair; set
    * out at even steps, so its variant is scattered. */
  case object RuneStone extends Tile {
    val id = 143
    val name = "rune_stone"
    val walkable = false
    override val form: TileForm = TileForm.Prop
    override def ground: Tile = Gloam
    val color = 0xFF706888 // Rune-cut stone
    override def variantAt(x: Int, y: Int): Int = Tile.scattered(x, y)
  }

  /** A library's shelf of books, as tall as a character: full and upright, leaning with its books spilling, fallen on its
    * back, or a heap of books by a lectern. The Arcanum's library ruins are full of them. */
  case object Bookshelf extends Tile {
    val id = 144
    val name = "bookshelf"
    val walkable = false
    override val form: TileForm = TileForm.Prop
    override def ground: Tile = Stone
    val color = 0xFF784A2C // Shelf wood
    override def variantAt(x: Int, y: Int): Int = Tile.scattered(x, y)
  }

  /** Flagstones with a few loose pages blown over them and now and then a fallen book: a detail of [[Stone]], its colour
    * to its edge. */
  case object Pages extends Tile {
    val id = 145
    val name = "pages"
    val walkable = true
    val color = 0xFFAEA79A // Flagstones under pages
  }

  /** An alchemist's glassware: a retort on a brass stand over a burner, a flask bubbling over a flame, a still's coil, a
    * rack of vials; its brew lit green and violet, which lights the ground round it in the game. The Arcanum's alembic
    * marsh. Set out here and there, so its variant is scattered. */
  case object Alembic extends Tile {
    val id = 146
    val name = "alembic"
    val walkable = false
    override val form: TileForm = TileForm.Prop
    override def ground: Tile = Marsh
    val color = 0xFFA0E896 // Its brew
    override def variantAt(x: Int, y: Int): Int = Tile.scattered(x, y)
  }

  /** The observatory heights' brass: a telescope on its tripod, an armillary sphere, a sundial on a plinth, a small domed
    * housing with its slit open. Set out here and there, so its variant is scattered. */
  case object Telescope extends Tile {
    val id = 147
    val name = "telescope"
    val walkable = false
    override val form: TileForm = TileForm.Prop
    override def ground: Tile = Stone
    val color = 0xFFD6AA48 // Brass
    override def variantAt(x: Int, y: Int): Int = Tile.scattered(x, y)
  }

  // The Carnival's (plans/mmo-bigger-world-zone-carnival.md; scripts/generate_tiles.py, *The Carnival*): a fair that never
  // packs up on seaside downs round a bay, under a rose dusk. Its trodden green, the midway's sawdust, the pier's boards,
  // the game booths under striped awnings, the festoons of lanterns that light its ways, its painted wagons, the mirrors
  // of its hedged gardens and the ghost train's cars.

  /** The Carnival's grass: a deep seaside green, trodden by crowds, lays of it worn and clumps of blades with their
    * shadows, as quiet as the grass. A layer of its own in [[GroundEdges]], on top of them all: it spills over every other
    * ground, as the Arcanum's gloam does. */
  case object Turf extends Tile {
    val id = 148
    val name = "turf"
    val walkable = true
    val color = 0xFF46965C // Trodden seaside green
  }

  /** The midway's floor: the trodden path strewn with golden sawdust and wisps of straw, a detail of [[Path]], its colour
    * to its edge. */
  case object Sawdust extends Tile {
    val id = 149
    val name = "sawdust"
    val walkable = true
    val color = 0xFFE6C27E // Path under sawdust
  }

  /** The pier's planking: weathered boards along x over the dark of their gaps, nails and knots, a board running on into
    * the next cell. Laid as a paving is (its tile a pattern to its edge), with a layer of its own in [[GroundEdges]] over
    * the cobbles, so whatever grows spills over its edge, and over the water it stands on a riser of dark piles. */
  case object Boards extends Tile {
    val id = 150
    val name = "boards"
    val walkable = true
    val color = 0xFFA87E54 // Weathered boards
  }

  /** A game booth of the midway under a striped awning of red and white: a ring toss of bottles, a coconut shy, a high
    * striker's bell post, a prize stall of bears. Set out in rows, so its variant is scattered. */
  case object Booth extends Tile {
    val id = 151
    val name = "booth"
    val walkable = false
    override val form: TileForm = TileForm.Prop
    override def ground: Tile = Sawdust
    val color = 0xFFDC3C3C // Awning red
    override def variantAt(x: Int, y: Int): Int = Tile.scattered(x, y)
  }

  /** A striped pole hung with a string of lanterns and bulbs: the Carnival's road light, which lights the ground round it
    * warm gold in the game. Set out at even steps, so its variant is scattered. */
  case object Festoon extends Tile {
    val id = 152
    val name = "festoon"
    val walkable = false
    override val form: TileForm = TileForm.Prop
    override def ground: Tile = Turf
    val color = 0xFFFFC850 // Lantern gold
    override def variantAt(x: Int, y: Int): Int = Tile.scattered(x, y)
  }

  /** A circus wagon on spoked wheels, painted red and gold: a cage wagon with its door open, a caravan with a chimney, a
    * calliope wagon, a ticket wagon. Parked in rows and rings, so its variant is scattered. */
  case object Wagon extends Tile {
    val id = 153
    val name = "wagon"
    val walkable = false
    override val form: TileForm = TileForm.Prop
    override def ground: Tile = Turf
    val color = 0xFFBE2832 // Wagon red
    override def variantAt(x: Int, y: Int): Int = Tile.scattered(x, y)
  }

  /** A tall mirror in a gilt frame on feet, out in the hall of mirrors' gardens: an oval, a wavy funhouse one, a screen of
    * three panels, one cracked. Set out in rows, so its variant is scattered. */
  case object Mirror extends Tile {
    val id = 154
    val name = "mirror"
    val walkable = false
    override val form: TileForm = TileForm.Prop
    override def ground: Tile = Stone
    val color = 0xFFBEDCF0 // Silvered glass
    override def variantAt(x: Int, y: Int): Int = Tile.scattered(x, y)
  }

  /** The ghost train: a little car with a skull for its front on a length of rail, two of them coupled, a buffer stop
    * with a red lamp, a signal. Set out in sidings, so its variant is scattered. */
  case object GhostCar extends Tile {
    val id = 155
    val name = "ghost_car"
    val walkable = false
    override val form: TileForm = TileForm.Prop
    override def ground: Tile = Gravel
    val color = 0xFF7E54A0 // Ghost train purple
    override def variantAt(x: Int, y: Int): Int = Tile.scattered(x, y)
  }

  // The Ironpeaks' (plans/mmo-bigger-world-zone-ironpeaks.md; scripts/generate_tiles.py, *The Ironpeaks*): mountains that
  // are worked, under a cold overcast. The slag heaps' clinker, the pine steeps' needles and their firs, the giants'
  // causeway's floor of basalt columns' tops, the forges that light its vale, the smiths' anvils, the rusted iron of its
  // scrap and the quarry's derricks and cut stone.

  /** The slag heaps' floor: clinker from the furnaces, near black gone grey-brown, lays of rust over it and a cinder or a
    * rusted bolt lying in it, as quiet as gravel. A layer of its own in [[GroundEdges]], over the dirt's: the grass spills
    * over it, and it over the dirt and the gravel. */
  case object Slag extends Tile {
    val id = 156
    val name = "slag"
    val walkable = true
    val color = 0xFF4A4440 // Clinker
  }

  /** The pine steeps' floor: dark earth under fallen needles lying in drifts, a cone or two, a detail of [[Dirt]], its
    * colour to its edge. */
  case object Needles extends Tile {
    val id = 157
    val name = "needles"
    val walkable = true
    val color = 0xFF9A6E44 // Earth under needles
  }

  /** A dark green spruce of the pine steeps, with no snow on it ([[Pine]] is the snowy fir): tall, broad, a pair, one a
    * storm broke. Stands in woods, so its variant is scattered. */
  case object Fir extends Tile {
    val id = 158
    val name = "fir"
    val walkable = false
    override val form: TileForm = TileForm.Prop
    override def ground: Tile = Grass
    val color = 0xFF2E5A3C // Spruce
    override def variantAt(x: Int, y: Int): Int = Tile.scattered(x, y)
  }

  /** The giants' causeway's floor: the tops of basalt columns, hexagons in rows that run on into the next cell, each a
    * tone of its own, the joints between them a step darker. Laid as a paving is (its tile a pattern to its edge), with a
    * layer of its own in [[GroundEdges]] over the cobbles, so whatever grows spills over its edge, and where it stands
    * over lower ground it stands on a riser of dark column faces. */
  case object Hexstone extends Tile {
    val id = 159
    val name = "hexstone"
    val walkable = true
    val color = 0xFF5A6068 // Basalt's tops
  }

  /** A smith's forge of stone, its fire's mouth glowing, bellows, a chimney stub smoking; a smelter, a charcoal clamp, a
    * hearth with tongs: the forge vale's light, which lights the ground round it a forge's orange in the game. Set out
    * at even steps, so its variant is scattered. */
  case object Forge extends Tile {
    val id = 160
    val name = "forge"
    val walkable = false
    override val form: TileForm = TileForm.Prop
    override def ground: Tile = Cobblestone
    val color = 0xFFFF8A30 // Forge's mouth
    override def variantAt(x: Int, y: Int): Int = Tile.scattered(x, y)
  }

  /** The smiths' gear: an anvil on its block with a hammer, a quench trough, a grindstone, a rack of horseshoes and
    * tongs. Set out in rows, so its variant is scattered. */
  case object Anvil extends Tile {
    val id = 161
    val name = "anvil"
    val walkable = false
    override val form: TileForm = TileForm.Prop
    override def ground: Tile = Cobblestone
    val color = 0xFF505A64 // Iron
    override def variantAt(x: Int, y: Int): Int = Tile.scattered(x, y)
  }

  /** Rusted iron of the slag heaps: a boiler on its side, a heap of girders, a broken cogwheel, a bent rail and a wheel.
    * Set out in heaps, so its variant is scattered. */
  case object Scrap extends Tile {
    val id = 162
    val name = "scrap"
    val walkable = false
    override val form: TileForm = TileForm.Prop
    override def ground: Tile = Slag
    val color = 0xFFA0502A // Rust
    override def variantAt(x: Int, y: Int): Int = Tile.scattered(x, y)
  }

  /** The quarry's: a timber derrick with a block on its hook, a stack of cut blocks, a block half split with wedges, a
    * windlass. Set out in rows, so its variant is scattered. */
  case object Derrick extends Tile {
    val id = 163
    val name = "derrick"
    val walkable = false
    override val form: TileForm = TileForm.Prop
    override def ground: Tile = Gravel
    val color = 0xFFB4AAA0 // Cut stone
    override def variantAt(x: Int, y: Int): Int = Tile.scattered(x, y)
  }

  // The Reef's (plans/mmo-bigger-world-zone-reef.md; scripts/generate_tiles.py, *The Reef*): the sea's floor at the lowest
  // tide there ever was, in full daylight. The dry seabed, its pink grit of broken coral and its stranded weed, the drowned
  // city's mosaics, branching coral standing as trees, tall kelp that sways, the wrecks of its wreck field and the lamps of
  // great shells that light its ways.

  /** The Reef's floor: the sea's bed dried pale in the sun, a pearl sand with the water's ripples set in it and a shell or
    * two, as quiet as sand. A layer of its own in [[GroundEdges]], over the sand's: what grows spills over it. */
  case object Seabed extends Tile {
    val id = 164
    val name = "seabed"
    val walkable = true
    val color = 0xFFDCD6C4 // Pearl sand
  }

  /** The coral forest's floor: the seabed strewn with pink grit of broken coral and small shells, a detail of [[Seabed]],
    * its colour to its edge. */
  case object CoralSand extends Tile {
    val id = 165
    val name = "coral_sand"
    val walkable = true
    val color = 0xFFE6C4BE // Seabed under coral grit
  }

  /** The kelp woods' floor and the strand along every shore: the seabed with weed stranded on it in drifts, a bladder or
    * two, a detail of [[Seabed]], its colour to its edge. */
  case object Wrack extends Tile {
    val id = 166
    val name = "wrack"
    val walkable = true
    val color = 0xFFB0B08C // Seabed under weed
  }

  /** The drowned city's paving: mosaics of turquoise, pearl and coral in a pattern that runs on into the next cell,
    * barnacles on its stones. Laid as a paving is (its tile a pattern to its edge), with a layer of its own in
    * [[GroundEdges]] over the hexstone, so whatever grows spills over its edge, and where it stands over lower ground it
    * stands on a riser of old marble. */
  case object Mosaic extends Tile {
    val id = 167
    val name = "mosaic"
    val walkable = true
    val color = 0xFF5CB0B4 // Turquoise tesserae
  }

  /** Branching coral standing as a tree: a great staghorn, a sea fan, a table coral on its stalk, a tree of pink coral;
    * coral pink, orange, violet and pearl. Stands in woods, so its variant is scattered. */
  case object CoralTree extends Tile {
    val id = 168
    val name = "coral_tree"
    val walkable = false
    override val form: TileForm = TileForm.Prop
    override def ground: Tile = Seabed
    val color = 0xFFEE7478 // Coral pink
    override def variantAt(x: Int, y: Int): Int = Tile.scattered(x, y)
  }

  /** Tall kelp standing as the sea left it: brown-green fronds on their stalks, bladders along them, which the wind sways as
    * it does a tree. Stands in woods, so its variant is scattered. */
  case object Kelp extends Tile {
    val id = 169
    val name = "kelp"
    val walkable = false
    override val form: TileForm = TileForm.Prop
    override def ground: Tile = Seabed
    val color = 0xFF687434 // Kelp
    override def variantAt(x: Int, y: Int): Int = Tile.scattered(x, y)
  }

  /** The wreck field's: a hull's ribs standing out of the sand, a broken bow with its figurehead, an anchor by a cannon,
    * a sea chest burst open and empty among barrels. Set out in clusters, so its variant is scattered. */
  case object Wreck extends Tile {
    val id = 170
    val name = "wreck"
    val walkable = false
    override val form: TileForm = TileForm.Prop
    override def ground: Tile = Seabed
    val color = 0xFF6C523C // Old timbers
    override def variantAt(x: Int, y: Int): Int = Tile.scattered(x, y)
  }

  /** The Reef's lamp: a great spiral shell lit from inside on a post of driftwood, a cluster of glowing anemones, a lantern
    * hung from a mast's stump, a pearl on a plinth: the light of its ways, which lights the ground round it a pearly pink
    * in the game. Set out at even steps, so its variant is scattered. */
  case object ShellLamp extends Tile {
    val id = 171
    val name = "shell_lamp"
    val walkable = false
    override val form: TileForm = TileForm.Prop
    override def ground: Tile = Seabed
    val color = 0xFFFCCEAA // Its glow
    override def variantAt(x: Int, y: Int): Int = Tile.scattered(x, y)
  }

  val all: Seq[Tile] = Seq(
    Grass, Water, Sand, Stone, Wall, Tree, Path, DeepWater, Snow, Ice, Lava, Mountain, Fence,
    Metal, Glass, EnergyField, Circuit, Void, Toxic, Plasma,
    Flowers, Dirt, Cobblestone, Marsh, Crystal, Coral, Ruins, Moss,
    Obsidian, Cliff, Ash, Thorns, Basalt, Gravel,
    Bush, Rock, Mushroom, Palm, Pine, Snowman, Planks, IceBlock,
    Cinder, CharredTree, MagmaRock, DeadGrass, Tombstone, DeadTree, Crypt, Lantern,
    Dune, Cactus, Obelisk, Mesa, Bones, Cypress, GateFloor, Gatehouse,
    House, Roof, Hall, SlateRoof, Thatch, Castle, Marble,
    Stall, Crates, Statue, Banner, Lamp, Haystack, Tent, Column, Well,
    TallGrass, LeafLitter, SnowDrift, CrackedIce, Shells, Ripples, Scoria, Rubble, CrackedEarth,
    Wheat, Furrows, Reeds, Stump, Scarecrow, Signpost, Brazier, Pylon, Urn, Campfire, StandingStone,
    Threshold, Floorboards, Rug, TavernSign, ShopSign, BankSign, Table, Barrel, Counter, Shelf, Hearth, Strongbox,
    AutumnGrass, RedLeaves, Heather, Maple, Pumpkins, IronFence, Cauldron,
    JungleTree, Mangrove, Blackwater, GiantFlower, Glowcap,
    Cloud, Slate, StarPaving, Nest, LightningRod,
    Sakura, Petals, Bamboo, Paddy, Torii, StoneLantern, Shoji, RedPlanks,
    Asphalt, Tower, Rooftop, NeonSign, Vending, ServerRack, Container, Coolant,
    Footing,
    Gloam, Glimmer, Aether, RuneStone, Bookshelf, Pages, Alembic, Telescope,
    Turf, Sawdust, Boards, Booth, Festoon, Wagon, Mirror, GhostCar,
    Slag, Needles, Fir, Hexstone, Forge, Anvil, Scrap, Derrick,
    Seabed, CoralSand, Wrack, Mosaic, CoralTree, Kelp, Wreck, ShellLamp
  )

  /** A variant for cell (x, y) that doesn't repeat along a row, a column or any even step of
    * either, for tiles a map sets out at even steps. */
  def scatteredAt(x: Int, y: Int): Int = scattered(x, y)

  private def scattered(x: Int, y: Int): Int = scatteredOf(x, y, 4)

  /** [[scattered]]'s hash, one of `n` (the Arcanum's glimmer picks one of its three motes by it). */
  private def scatteredOf(x: Int, y: Int, n: Int): Int = {
    var h = x * 73856093 ^ y * 19349663
    h ^= h >>> 13; h *= 0x5bd1e995; h ^= h >>> 15
    (h & 0x7FFFFFFF) % n
  }

  /** Whether cell (x, y) is one of one cell in `n`, by a hash of its own (not [[scattered]]'s): for a detail a
    * variant has alone that must be rarer than one cell in four (the black water's pads, a great tree's parrot). */
  private def oneIn(x: Int, y: Int, n: Int): Boolean = {
    var h = x * 83492791 ^ y * 50331653
    h ^= h >>> 15; h *= 0x2c1b3c6d; h ^= h >>> 12; h *= 0x297a2d39; h ^= h >>> 15
    (h & 0x7FFFFFFF) % n == 0
  }

  def fromId(id: Int): Tile = all.find(_.id == id).getOrElse(Grass)

  /** The tile with an id that is one ([[isId]]), at once (an id is a tile's place in [[all]]). */
  def byId(id: Int): Tile = byIds(id)
  private lazy val byIds: Array[Tile] = all.toArray

  /** Is `id` a tile's? What reads a map asks before [[byId]] (WorldLoader refuses a map with a cell that isn't),
    * where [[fromId]] takes whatever it is given for grass. */
  def isId(id: Int): Boolean = id >= 0 && id < byIds.length

  def fromName(name: String): Tile = all.find(_.name == name).getOrElse(Grass)

  /**
   * The ground a prop at (x, y) is drawn standing in: its own [[Tile.ground]] if any of the four
   * cells around it is that, otherwise the first walkable ground around it, otherwise its own.
   * So a tree at the edge of a meadow stands on grass even beside a path, a rock on a beach
   * stands in sand, and a tree deep in a forest — nothing but trees around it — still has grass
   * under it. Allocates nothing: the renderer asks it for every prop on screen, every frame.
   */
  def groundUnder(world: WorldData, x: Int, y: Int): Tile = {
    val own = world.getTile(x, y).ground
    var first: Tile = null
    var i = 0
    while (i < 4) {
      val n = (i: @scala.annotation.switch) match {
        case 0 => world.getTile(x, y + 1)
        case 1 => world.getTile(x + 1, y)
        case 2 => world.getTile(x - 1, y)
        case _ => world.getTile(x, y - 1)
      }
      if (n.form eq TileForm.Ground) {
        if (n eq own) return own
        if (first == null) first = n
      }
      i += 1
    }
    if (first != null) first
    else if (world.getTile(x, y) eq Footing) footingGround(world, x, y)
    else own
  }

  /** The ground under a cell of a landmark's footing with no walkable ground beside it (the middle of a wide
    * footing, or one standing in water): the nearest ground or pool to it, a ring of cells at a time, as far as
    * a footing is ever wide; grass if there is none. Asked for the few such cells on screen, and allocates nothing. */
  private def footingGround(world: WorldData, x: Int, y: Int): Tile = {
    var r = 1
    while (r <= FootingReach) {
      var pool: Tile = null
      var i = -r
      while (i <= r) {
        // the ring's four sides, a cell of each at a time
        var k = 0
        while (k < 4) {
          val t = (k: @scala.annotation.switch) match {
            case 0 => world.getTile(x + i, y + r)
            case 1 => world.getTile(x + r, y + i)
            case 2 => world.getTile(x + i, y - r)
            case _ => world.getTile(x - r, y + i)
          }
          if (t.form eq TileForm.Ground) return t
          if (pool == null && (t.form eq TileForm.Pool)) pool = t
          k += 1
        }
        i += 1
      }
      if (pool != null) return pool
      r += 1
    }
    Grass
  }
  private val FootingReach = 8
}
