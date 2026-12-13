#!/usr/bin/env python3
"""Generate the MMO's world, The Realm: one world of zones (sixteen since the Carnival), each a
shape of its own with its region (the ground of a theme of characters, its town) somewhere in it, walled
off from the next but at its gatehouses, written as its zones, a map each (worlds/realm/<zone>.json),
which are what is played. No file is the whole world (worlds/the_realm.json was, until 2026-12-11:
nothing played it, and at four times the width it would not have fitted a map): each zone's says where
it lies in it (`origin`), and `--preview` still draws it whole.

    python3 scripts/generate_realm.py                    # writes worlds/realm/<zone>.json, every zone
    python3 scripts/generate_realm.py --check            # only checks them, writes nothing
    python3 scripts/generate_realm.py --plan /tmp/plan   # only draws each zone's layout (its shape, its lands,
                                                         # its ways) and the world's: seconds, for working on one
    python3 scripts/generate_realm.py --preview /tmp/realm   # also a picture of each, and its audit's
    python3 scripts/generate_realm.py --out /tmp/w       # writes them under /tmp/w instead
    python3 scripts/generate_realm.py --only citadel,dunes --preview /tmp/realm --out /tmp/w
                                                         # only these zones, to look at while working
                                                         # on them: each exactly as the whole run makes it
    scripts/realm_same.sh                                # is what the generators write still the tree's, byte for byte?
    python3 scripts/generate_realm.py --scale 4 --out /tmp/w4    # a scratch world four times as wide (below, the scale)
    python3 scripts/generate_realm.py --scale 4 --plan /tmp/plan # ...and its layouts, a pixel to four cells, in ten seconds
    python3 scripts/zone_walks.py /tmp/w4                # how long the walk is, gate to gate and to the town

No dependencies; --preview and --plan need Pillow. The blocks are made side by side, a process
each (--jobs: a core each, or as many as there is memory free for), since nothing in one depends on another:
a quarter of a minute on an idle machine, a block four seconds and a hundred megabytes; four times as wide,
four minutes, a block a minute and 0.85 GB (REALM_TIMES=1 prints each step's time and the process's peak).

**The scale.** A zone's layout (ZONES, GATES) is written in the cells of a block 720 across and laid out
SCALE times as wide: where things are is multiplied (a zone's town, its lobes, lakes and seas, its ways' and
rivers' points, its wonders' spots, its gates' places), and what is a size of a thing or a reach of the game
is not (a way's width, a pass, a town, a place, a camp and every distance kept from one); its outline and its
ways wander slower besides, its ways' curves turn by how far apart their points are, and what there was so
many of a zone (places, the chest's spots, curios) goes by the ground. At a scale of one, which the tree is
at until the world is made again, all of it is what it was. scripts/CLAUDE.md, *The scale*, has the rules.

The world is 17340 cells by 8700 at a scale of four (no map is: it is its zones side by side), the zones on a
six-by-three grid of blocks 2880 cells across (720 of the layout's), the nine in the middle three columns and the zones
added since west and east of them, the sixth column's north and south cells the sea until their zones come:

    The Aerie (clouds)      The Tundra (snow)          The Wildwood (sky)       The Archipelago (sea)   The Shogunate (blossom)       (the sea)
    The Hollow (dusk)       The Necropolis (night)     The Citadel (the hub)    The Colony (space)      The Metropolis (cityscape)    The Carnival (carnival)
    The Tangle (jungle)     The Cinderlands (volcano)  The Dunes (desert)       The Acropolis (sky)     The Arcanum (arcane)          (the sea)

The grid is what REGIONS says it is (`regrid`): any rectangle of blocks, from the least column and row a
zone has to the most, a cell no zone has left empty (the sea), and a zone added west of the nine in column
-1 and east of them in column 3. The generator's own coordinates never move, so the nine come out as they were wherever nothing new
touches them; each side of a block with no zone past it is the world's edge (the sea's margin, no border,
no apron), and a way to a gate GATES hasn't got yet is left out (scripts/CLAUDE.md, *The grid*).

  * **A zone is laid out by hand** (ZONES): where its region stands, the lobes its ground is made
    of (rounds and lengths of ground, each one of its lands: together they are its shape, a hook
    round a bay, a ring round a lake, islands, a pinwheel), what the rest of its block is (the sea,
    a lake, or the range that closes it in), and its roads, trails and rivers, each through its
    points. `--plan` draws a layout in seconds. A way is never stopped by the shape: where one
    crosses a range it has a cut through it, and where it crosses water a bridge (lay_shape).
  * A region is a disc a little over two hundred cells across. Six are the big maps' own arenas,
    made by scripts/generate_maps.py's generators and cut out of them with a rim of their own
    border; the Colony is the_colony.json's deck, floating in its own pit of open space; the
    Citadel (a walled town, the hub) and the Acropolis (a temple city) are made for the world, in
    scripts/realm_places.py. It is entered by its ways in, nine cells wide through its rim, on the
    sides its layout says.
  * Its wilds are the biome of its region (BIOMES), in five lands (LANDS: open country and close,
    wet ground and dry, something worked or ruined), which are its sub-areas: each lobe of its shape
    is one, with its own ground, woods, small things (ponds, outcrops, rings of stones) and plots
    (fields, paddocks, plots of graves), and places to find and to fight over (realm_places.WILDS:
    farmsteads and hamlets, camps, lakes, stone circles, groves, ruined forts, an oasis), sixteen and
    more a zone. Its camps say which land each stands in, and a land may name a mob of its own.
  * A border runs along every line between two blocks, from the sea to the sea: each block's half
    of it a range five to twenty cells deep at the least, of what closes its land in (a land's
    `wall`), every tile of it stopping a shot, and running on from there to the zone's ground
    wherever the zone's shape stands back from the line. **Round a gate the range is 64 to 72 cells
    deep, and the road goes through it by a long pass that winds** (PASS, hall_half, Plan.approach),
    a paved court before the gate. Where the road crosses the line (GATES: how far along it) is a
    gatehouse: the way through, paved with the gate's own floor (runes in lines of light), and a
    tower either side of each mouth (pale stone, red banners).
  * **Each region is a town with three marked buildings**, a shop, a tavern and a bank, each with a
    door before it: threshold on the street, its sign beside it, a gate (`door`) into the building's
    inside, which is a zone of its own (scripts/generate_interiors.py). The Citadel's and the
    Acropolis's are buildings of the town (realm_places gives them doors); an arena's are built for
    it near its middle (BUILDINGS, `Block.place_buildings`, `build`).
  * **The wilds turn into the next zone's as they near its border** (`Block.zone_at`): from BLEND
    cells off the line, patches of the neighbour's lands (their ground, trees, rocks, road) appear
    among a block's own and grow until the two are half and half at the border, the same patches
    carrying on across it, and thin out again on the far side. So the road from the Citadel's
    farmland to the Tundra is frosted, then snow among pines, before it reaches the gate, and
    nobody steps through a door from one world into another.

The regions are written into the map as discs (`regions`: a name, the background the client
grades it by, the middle and the radius, and which is the hub), which is how the server knows
where to put a player arriving (the hub) or coming back from a death (the region they fell in,
or the one nearest), and how the client knows which region a player stands in: the light, the
weather and the name on the HUD follow it (design/mmo.md).

The zones are the blocks cut out on the lines, the sea beside them at the world's edge, and round
each its apron: APRON cells of the world past each line it ends on, so its map shows the next zone
through its gates and over its borders (`bounds` in its file says which part is its own: the game
plays on that and no more, WorldData.play). Each is
in its own coordinates with its one region, its spawn points and its gates (`gates`: a name for its
side, its pad, the zone and gate it leads to, where an arrival through it stands, and the sky of
the zone across, which the client's light turns toward as its ground does: `sky`), and the camps
its mobs live in (`camps`: a disc of open ground out in its wilds, the zone's mob and how many of
it, and which of the zone's lands it stands in, `area`; `Block.place_camps`, design/mmo.md, *Mobs*), where its quest givers stand (`npcs`: who,
by the name the game knows them by, and the cell, and for each of the three out in its wilds the land they stand in, `area`;
GIVERS, `Block.place_npcs`, design/mmo.md, *Quests*), and
the spots its chest of gold may stand at, one chest at a time (`chests`: cells deep in its wilds,
far from every way and camp; `Block.place_chests`, design/mmo.md, *The chest*). After its gates
through its borders, its `gates` has its town's doors (`door`: the shop's, the tavern's, the bank's,
each leading to `<zone>_<building>`'s door out; `Block.door_gates`).

Checked before writing, as WorldMapsTest's rules check the lobby maps: every spawn point on open
ground with open ground all round it, all open ground one region, and room to walk and to fight
everywhere (scripts/map_audit.py: no gap or path under three cells wide, nothing of any size
reached only by a way under five); and each zone besides: its gates on open ground, its border
unbroken but at them, walked and shot, and every gate paired (map_audit.gate_problems, pair_problems);
and its town's three doors, each before its building's wall with its sign beside it, and paired with
its inside's door out (map_audit.door_problems, against the insides generate_interiors.py makes); and
where its people stand, in its town or out in its wilds, clear of its camps (map_audit.npc_problems).
"""

import argparse
import json
import math
import os
import sys
import time
import zlib
from array import array

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import generate_interiors as interiors  # noqa: E402
import generate_maps as gm  # noqa: E402
import map_audit  # noqa: E402
import realm_places as places  # noqa: E402
import realm_wonders as wonders  # noqa: E402
from generate_maps import (  # noqa: E402
    h01,
    GRASS, WATER, SAND, STONE, WALL, TREE, PATH, DEEP, SNOW, ICE, FLOWERS, DIRT, COBBLE, CLIFF,
    RUINS, BUSH, ROCK, MUSHROOM, PALM, PINE, SNOWMAN, PLANKS, LAVA, MOUNTAIN, ASH, CINDER,
    CHARRED_TREE, MAGMA_ROCK, DEAD_GRASS, TOMBSTONE, DEAD_TREE, LANTERN, DUNE, CACTUS, MESA, BONES,
    CYPRESS, CORAL, CRYPT, BASALT, GATE_FLOOR, GATEHOUSE, CASTLE, BANNER, LAMP,
    HOUSE, ROOF, HALL, SLATE_ROOF, THATCH,
    AUTUMN_GRASS, RED_LEAVES, HEATHER, MAPLE, PUMPKINS, IRON_FENCE, CAULDRON,
    JUNGLE_TREE, MANGROVE, BLACKWATER, GIANT_FLOWER, GLOWCAP,
    CLOUD, SLATE, STAR_PAVING, NEST, LIGHTNING_ROD,
    SAKURA, PETALS, BAMBOO, PADDY, TORII, STONE_LANTERN, SHOJI, RED_PLANKS,
    ASPHALT, TOWER_WALL, ROOFTOP, NEON_SIGN, VENDING, SERVER_RACK, CONTAINER, COOLANT,
    GLOAM, GLIMMER, AETHER, RUNE_STONE, BOOKSHELF, PAGES, ALEMBIC, TELESCOPE,
    TURF, SAWDUST, BOARDS, BOOTH, FESTOON, WAGON, MIRROR, GHOST_CAR,
    SLAG, NEEDLES, FIR, HEXSTONE, FORGE, ANVIL, SCRAP, DERRICK,
    SEABED, CORAL_SAND, WRACK, MOSAIC, CORAL_TREE, KELP, WRECK, SHELL_LAMP)
from generate_maps import FOOTING  # noqa: E402
from map_audit import WALKABLE, POOLS  # noqa: E402
from realm_places import (  # noqa: E402
    FENCE, METAL, GLASS, ENERGY_FIELD, MARSH, CRYSTAL, MOSS, THORNS, GRAVEL,
    TALL_GRASS, LEAF_LITTER, SNOW_DRIFT, CRACKED_ICE, SHELLS, RIPPLES, SCORIA, RUBBLE, CRACKED_EARTH,
    WHEAT, FURROWS, REEDS, STUMP, SCARECROW, SIGNPOST, BRAZIER, PYLON, URN, CAMPFIRE, STANDING_STONE,
    ICE_BLOCK, OBSIDIAN, OBELISK, STATUE, CRATES, HAYSTACK, COLUMN, MARBLE, TENT, WELL)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

CIRCUIT, VOID, TOXIC, PLASMA = 16, 17, 18, 19

# A zone's layout (ZONES, GATES) is written in the cells of a block LAYOUT across, and laid out SCALE times as
# wide: where things are is multiplied (a zone's town, its lobes, lakes and seas, the points of its ways and
# rivers, its wonders' spots, a gate's place along its line), what is a size of a thing or a reach of the game
# is not (scripts/CLAUDE.md, *The scale*). 1 in the tree until the world is made again four times as wide
# (plans/mmo-bigger-world-5-world.md): `--scale`, or REALM_SCALE in the environment, for a scratch run
# (`set_scale`).
LAYOUT = 720
SCALE = 4
_plan = None                   # the plan, drawn once (`plan`)
BLOCK = LAYOUT * SCALE         # a zone's block of the grid
MARGIN = 30                    # the sea beyond a block on each side with no zone past it: the world's edge
ROAD_HALF = 3                  # a road is seven cells wide
TRAIL_HALF = 2                 # a trail five
CLEAR_OF_ROADS = 9             # nothing grows within this of a road's middle
CLEAR_OF_TRAILS = 6            # nor this close to a trail's
CLEAR_OF_REGIONS = 10          # nor this close to a region's rim
ROAD_SWAY = 5                  # a road wanders this far either side of the line drawn for it (ZONES), a trail TRAIL_SWAY
TRAIL_SWAY = 4
WILDS = 34                     # places to find in a zone's wilds, at most, in a zone a layout wide (past that: PLACES_PER_100K)
WILD_TRIES = 1200              # ...looked for this many times in one, and as many again for each block of its size the zone is
WILD_KINDS = 3                 # ...no more than this many of a kind in one,
WILD_KIND_ACROSS = 700         # ...and past that in no round of the zone this far across: a fourth is refused where three of
                               # its kind stand within half this of it
STAMPS_THICK = 2.4             # ...and are tried this many times as often as a land's chances say (most find no room)
STAMP_STEP = 14                # the small things of a land stand on a grid this far apart, each a little off it
PLOT_STEP = 23                 # a worked land's plots on one this far apart: a plot and the lane beside it
LAND_WARP = 22                 # the line between two lands wanders this far, and a zone's outline with it
LAND_EDGE = 9                  # ...and within this of it the two lie in patches across one another
COAST_ROUGH = 5                # a zone's outline is rough by this much besides, in bights and points a dozen cells across
DEFILE = 3.5                   # a way through a range that is no gate's pass goes by a cut this much wider than itself either side
SHALLOWS = 7                   # water within this of the land is shallow, the rest deep
SHORE = 3                      # ground within this of water is the land's strand (its `coast`)
SHORE_CLEAR = 7                # ...and nothing grows this close to it
BRIDGE_HALF = 3                # a way over water is seven wide at the least (a trail's bridge is as wide as a road's)

# The zones: the world cut on the lines between its blocks, each a map of its own (worlds/realm/).
# The line between column (or row) i and the next is at MARGIN + BLOCK * (i + 1): 750 and 1470 among
# the nine, 30 west of the Tundra's column, 2190 east of the Archipelago's (`line_after`)
BAND = 5                       # a zone's half of a border is this deep from the line at the least: it wanders BAND_WANDER either way
BAND_WANDER = 2
RANGE = 16                     # ...and this much deeper where the range it is stands thick
CLEAR_OF_BORDERS = 6           # nothing grows this close to a border's face
GATE_BAND = 6                  # a zone's half of the way through a gatehouse, straight
TOWER = 3                      # a gatehouse's towers, either side of the way through: this many cells across
TOWER_OUT = 3                  # ...standing this far into the zone out of the gate's floor
TOWER_IN = 1                   # ...and this far back along it
GATE_STRAIGHT = 14             # a road runs straight this far either side of the line it crosses
LEAD = 26                      # ...and comes square out of a region's way in, and into a pass's mouth, for this far (in a
                               # zone a layout wide: SCALE times as far in a wider one, Plan.points)
ARRIVE = 5                     # an arrival through a gate stands this far in from the gate's floor
PASS = (64, 72)                # the pass a road goes to its gate by: this deep each side of the line (by the gate)
PASS_FLAT = 32                 # the range it cuts through is as deep as the pass this far either side of the gate...
PASS_SLOPE = 50                # ...and falls away to the border's own depth over this much more
FORECOURT = 30                 # the last of a pass, before its gate, is a court: wider, paved, hung with banners
PASS_BENDS = (15, 19)          # a pass winds this far either side of its gate (by the gate, and its side of the line),
PASS_TURN = (44, 52)           # a bend and the next this far apart: so it is half as long again as it is deep, and the
                               # gate is seen only from the last of it
APRON = 40                     # a zone's map shows this much of the zones beside it past each line: to look at, not to stand on
NPC_REACH = 30                 # a zone's quest givers in its town stand this near the middle of its region, at the most
NPC_BESIDE = (2, 5)            # a giver out in its wilds stands this many cells off the edge of a road or a trail: beside it
NPC_FROM_REGION = 40           # ...and this far out past its region's rim, out in the wilds
CAMPS_FEWEST = 16              # camps of mobs in a zone's wilds: fewer than this finding room in one is a fault
# How thick the camps lie: so many to every ten thousand cells of a zone's wilds that can be walked, which is what
# each zone had when it was a square 480 across with its region in the middle (2026-11-26: measured on those maps
# before they were redrawn). A zone has as many camps as its wilds, at that, come to, or as many as find room.
CAMPS_PER_10K = dict(tundra=1.460, wildwood=1.375, archipelago=1.727, necropolis=1.406, citadel=1.473, colony=1.567,
                     cinderlands=1.866, dunes=1.459, acropolis=1.460,
                     # the zones added since: the middle of the nine's (plans/mmo-zones-0-overview.md)
                     hollow=1.6, tangle=1.6, aerie=1.6, shogunate=1.6, metropolis=1.6,
                     # ...and since the world was four times as wide (plans/mmo-bigger-world-8-zones.md)
                     arcanum=1.6, carnival=1.6, ironpeaks=1.6, reef=1.6)
# How thick the places of the wilds stand: so many to every hundred thousand cells of a zone's ground outside its
# town, which is what each zone had on the maps of 2026-12-11, a layout wide (18 to 30 of them, held there to
# three of a kind a zone). A zone wider than its layout has as many as its ground, at that, comes to, or as
# many as find room (place_wilds); a zone a layout wide has what it had.
PLACES_PER_100K = dict(tundra=7.69, wildwood=7.62, archipelago=9.51, necropolis=7.29, citadel=8.53, colony=6.31,
                       cinderlands=6.26, dunes=7.52, acropolis=6.81, hollow=9.52, tangle=7.32, aerie=10.03, shogunate=10.45,
                       metropolis=7.73)
PLACES_PER_100K_NEW = 8.0      # ...and a zone that has no number yet (the middle of the fourteen's)
CAMP_RADIUS = 6                # a camp is a disc this many cells round its middle
CAMP_STEP = 10                 # camps are looked for on a grid this far apart, each a little off its point
CAMP_APART = 55                # two camps' middles are this far apart at the least: a fight kept inside one camp's leash
                               # (Mob.LeashCells, 30) is out of every other camp's reach (a mob that has strolled as far
                               # as it goes sets upon nobody further than 23 cells from its camp's middle: a home up to
                               # six out, a stroll up to four each way, a reach of eleven at the most)
CAMP_FROM_REGION = 45          # a camp's middle is this far out from its region's rim (map_audit.CAMP_CLEAR: nobody
                               # comes back from a death in reach of a mob),
CAMP_FROM_WAYS = 24            # and this far from every cell of a road or a trail, as the crow flies: whoever keeps to a
                               # way is left alone
CHESTS = 12                    # spots a zone's chest of gold may stand at, at most (map_audit.CHESTS_FEWEST at the least); in a
                               # zone with the ground for a chest in each land (map_audit.chest_a_land), that many a land
CHEST_STEP = 6                 # ...looked for on a grid this far apart, each a little off its point
CHEST_FROM_WAYS = 32           # a spot is this far from every cell of a road or a trail, as the crow flies: further than a
                               # camp is, and out of sight of anyone walking one (a screen shows some twenty cells each way)
CHEST_FROM_REGION = 45         # ...and this far out from its region's rim, as a camp is (its guards are a camp)
CAMP_FROM_WONDER = 30          # a camp's middle is this far out from a wonder's edge: whoever stands looking is left alone
CHEST_FROM_WONDER = 12         # ...and a spot for the chest this far (its guards are a camp of their own)
# A zone's curios (design/mmo.md, *Curios*; generate_landmarks.py's `curio`): the small things scattered over its wilds
CURIO_STEP = 7                 # ...looked for on a grid this far apart, each a little off its point
CURIO_CLEAR = 5                # open ground this far all round every cell one stands on: nothing by it is a squeeze
CURIO_APART = 34               # two curios are this far apart at the least, and...
CURIO_SAME = 110               # ...two of one kind this far: the next of it is a walk away
CURIO_FROM_REGION = 16         # one stands this far out from its region's rim: the town is its people's
CURIO_FROM_CAMPS = 16          # ...this far from every camp's middle (a camp is somewhere to fight)
CURIO_FROM_WONDER = 16         # ...this far out from a wonder's edge (a wonder is laid by hand)
CURIO_FROM_CHEST = 12          # ...this far from every spot for the chest (its guards stand round it)
CURIO_FROM_PEOPLE = 9          # ...this far from everyone with a quest
CURIO_FROM_ARRIVAL = 16        # ...and from where anyone arrives through a gate
CURIO_BESIDE = (6, 20)         # three in five of a kind stand this many cells off a road or a trail: in sight from it
CURIO_OFFSHORE = (3, 7)        # one that stands in the water stands this far off the nearest land: in sight from it
CURIO_GROUND = 300000          # a kind's `many` (the landmarks' index) is how many of it a zone a layout wide has: in a wider
                               # one, that many to every this much ground of the lands it stands in

# A wonder's door into the adventure beneath it (design/mmo.md, *Adventures*; Block.place_adventure_doors): a pad
# three cells by two of the gates' rune floor, in the wonder's disc, out from under every landmark's picture
ADVENTURE_PAD = map_audit.ADVENTURE_PAD
ADVENTURE_ARRIVE = 3          # whoever comes back out stands this many cells in front of the pad (toward +y)
ADVENTURE_FROM_EDGE = 3       # the pad stands this far in from the wonder's edge if it can...
ADVENTURE_BEYOND = 10         # ...and no further out than this past it (a wonder with no room: where its way comes to it)

# Where a block's wilds turn into the next block's: from this far off the line between them (the
# client's light turns with them over the same distance: Gate.BlendCells in Gate.scala), the front
# wandering BLEND_WARP either way. In a zone a layout wide; in one SCALE times as wide, by the scale's
# square root (`set_scale`: 220 at four)
BLEND_ACROSS = 110
BLEND = int(round(BLEND_ACROSS * math.sqrt(SCALE)))
BLEND_WARP = 18

# A shape that still wanders at the size. An outline that wanders LAND_WARP either way reads as a coast on a
# lobe 120 across and as a ruled line on one 480 across: past a scale of one the outline and the lines
# between lands (LAND_WARP), the outline's roughness (COAST_ROUGH), a way's sway and a river's each gain a
# slower wander on top of the one they have, SCALE times as long and SCALE - 1 times as far (none at a scale
# of one; at four the outline 60 cells either way over 160, its bights 15 deep and 48 across, a road 15
# either way over half a thousand). A straight zone gains none.
SLOW_WARP = (20.0, 40.0)       # the outline's slower wander: this far either way for each step of the scale past one, over
                               # this many cells for each step of the scale
SLOW_ROUGH = (5.0, 12.0)       # ...and its roughness's


def slow(per_step):
    """How far a slower wander goes, at this scale: so much for each step of the scale past one."""
    return per_step * (SCALE - 1)


def set_scale(scale):
    """Lay the world out `scale` times as wide as its layouts are written (SCALE): the block, the blend,
    and everything that follows from REGIONS at that size (`regrid`). Before any plan is drawn."""
    global SCALE, BLOCK, BLEND, _plan
    if scale < 1 or scale != int(scale):
        raise ValueError(f"a scale of {scale}: a whole number of times as wide, one or more")
    SCALE = int(scale)
    BLOCK = LAYOUT * SCALE
    BLEND = int(round(BLEND_ACROSS * math.sqrt(SCALE)))
    _plan = None
    if "REGIONS" in globals():
        regrid()


def line_after(i):
    """Where the line between column (or row) `i` of blocks and the next is, in the world's cells."""
    return MARGIN + BLOCK * (i + 1)


# ---------------------------------------------------------------------------
# Smooth noise over the world, its lattice worked out once for the part a block needs
# ---------------------------------------------------------------------------

class Noise:
    """Value noise in [0, 1) at (x, y), smooth between lattice points `scale` cells apart, as
    generate_maps.noise is. The lattice is the world's (a point's value depends only on where it
    is), drawn once for the cells from (x0, y0) to (x1, y1), so every block reads the same noise
    where two of them meet. A point west or north of the world's first cell (a block of column -1
    begins below nought) reads the lattice there as anywhere: the cell it is in is its floor."""

    def __init__(self, scale, salt, x0, y0, x1, y1):
        self.scale = scale
        self.i0, self.j0 = int(x0 // scale), int(y0 // scale)
        ni, nj = int(x1 / scale) + 3 - self.i0, int(y1 / scale) + 3 - self.j0
        # (rows of doubles, eight bytes a point: a list of floats is thirty-two, and a block four times as wide
        # reads a few million points of the finer noises)
        self.lat = [array("d", [h01(self.i0 + i, self.j0 + j, salt) for i in range(ni)]) for j in range(nj)]

    def at(self, x, y):
        fx, fy = x / self.scale, y / self.scale
        ix, iy = math.floor(fx), math.floor(fy)
        tx, ty = fx - ix, fy - iy
        tx, ty = tx * tx * (3 - 2 * tx), ty * ty * (3 - 2 * ty)
        ix -= self.i0
        r0, r1 = self.lat[iy - self.j0], self.lat[iy - self.j0 + 1]
        return (r0[ix] * (1 - tx) + r0[ix + 1] * tx) * (1 - ty) + (r1[ix] * (1 - tx) + r1[ix + 1] * tx) * ty

    def row(self, x0, x1, y, step=1):
        """`at(x, y)` for every whole x from x0 up to x1 (every `step`-th of them), as a list: the same sums
        in the same order, what is the row's alone worked out once."""
        scale, i0 = self.scale, self.i0
        fy = y / scale
        iy = math.floor(fy)
        ty = fy - iy
        ty = ty * ty * (3 - 2 * ty)
        r0, r1 = self.lat[iy - self.j0], self.lat[iy - self.j0 + 1]
        out = []
        for x in range(x0, x1, step):
            fx = x / scale
            ix = math.floor(fx)
            tx = fx - ix
            tx = tx * tx * (3 - 2 * tx)
            ix -= i0
            out.append((r0[ix] * (1 - tx) + r0[ix + 1] * tx) * (1 - ty) + (r1[ix] * (1 - tx) + r1[ix + 1] * tx) * ty)
        return out


class Share:
    """Noise that says which of two things a cell is when a given share of the cells are to be the
    first: `below(x, y, share)` is true for that share of the world, in patches (two sizes of
    noise, so a patch has a ragged edge), and for a bigger share the same patches grown. Plain
    noise bunches round a half, so a threshold isn't a share: this reads the threshold a share
    needs off the noise's own spread, measured once over a patch of the world."""

    def __init__(self, salt, x0, y0, x1, y1, big=30.0, small=9.0):
        self.a = Noise(big, salt, x0, y0, x1, y1)
        self.b = Noise(small, salt + 1, x0, y0, x1, y1)
        a, b = Noise(big, salt, 0, 0, 640, 640), Noise(small, salt + 1, 0, 0, 640, 640)
        sample = sorted(0.62 * a.at(x, y) + 0.38 * b.at(x, y) for y in range(3, 640, 7) for x in range(2, 640, 7))
        # the value under which each thousandth of the world lies
        self.cut = [sample[min(len(sample) - 1, int(len(sample) * k / 1000.0))] for k in range(1001)]

    def below(self, x, y, share):
        if share <= 0.0:
            return False
        if share >= 1.0:
            return True
        return 0.62 * self.a.at(x, y) + 0.38 * self.b.at(x, y) < self.cut[int(share * 1000)]


class Patches:
    """Noise that says whether a cell is one of a given share of the world, in patches `scale`
    cells across: `over(x, y, share)` is true for that share of the cells (the ones the noise is
    highest in), and for a bigger share the same patches grown. As `Share` does, it reads the
    threshold a share needs off the noise's own spread, measured once."""

    _cut = None

    def __init__(self, scale, salt, x0, y0, x1, y1):
        self.n = Noise(scale, salt, x0, y0, x1, y1)
        if Patches._cut is None:
            n = Noise(8.3, 99, 0, 0, 640, 640)
            sample = sorted(n.at(x, y) for y in range(3, 640, 5) for x in range(2, 640, 5))
            Patches._cut = [sample[min(len(sample) - 1, int(len(sample) * k / 1000.0))] for k in range(1001)]

    def over(self, x, y, share):
        return self.n.at(x, y) > Patches._cut[1000 - int(max(0.0, min(1.0, share)) * 1000)]


class Woods:
    """Where the woods stand (or the crags, the mesas: whatever a land grows in clumps): two sizes
    of noise read a little aside from where a cell is (a third noise says how far), so a clump is
    a ragged shape and not the lattice's own squares. A cell is in a clump where `value` is over
    `cut(share)`, the threshold that share of the world lies over; how far over says how deep in
    the clump it is, by which a wood's edge is its bushes and its heart its trees."""

    _cut = None

    def __init__(self, grain, salt, x0, y0, x1, y1):
        box = (max(X0, x0 - 12), max(Y0, y0 - 12), min(X1, x1 + 12), min(Y1, y1 + 12))
        self.a = Noise(float(grain), salt, *box)
        self.b = Noise(grain / 2.6, salt + 1, *box)
        self.wx = Noise(grain * 1.7, salt + 2, x0, y0, x1, y1)
        self.wy = Noise(grain * 1.7, salt + 3, x0, y0, x1, y1)
        self.warp = grain * 0.55
        if Woods._cut is None:
            a, b = Noise(11.0, 97, 0, 0, 640, 640), Noise(11.0 / 2.6, 98, 0, 0, 640, 640)
            sample = sorted(0.68 * a.at(x, y) + 0.32 * b.at(x, y) for y in range(3, 640, 5) for x in range(2, 640, 5))
            Woods._cut = [sample[min(len(sample) - 1, int(len(sample) * k / 1000.0))] for k in range(1001)]

    def value(self, x, y):
        px = min(X1 - 1.0, max(float(X0), x + (self.wx.at(x, y) - 0.5) * 2 * self.warp))
        py = min(Y1 - 1.0, max(float(Y0), y + (self.wy.at(x, y) - 0.5) * 2 * self.warp))
        return 0.68 * self.a.at(px, py) + 0.32 * self.b.at(px, py)

    @staticmethod
    def cut(share):
        return Woods._cut[1000 - int(max(0.0, min(1.0, share)) * 1000)]


# ---------------------------------------------------------------------------
# What each region is, and what grows round it
# ---------------------------------------------------------------------------

class Colony:
    """The Colony's deck, read from its map (drawn by hand, not generated), as an Arena's parts."""

    def __init__(self):
        with open(os.path.join(ROOT, "worlds", "the_colony.json")) as f:
            w = json.load(f)
        self.name = w["name"]
        self.background = w["background"]
        self.grid = map_audit.cells_of(w)
        self.c = w["width"] // 2
        self.radius = 104
        self.spawns = [(p["x"], p["y"]) for p in w["spawnPoints"]]
        self.faults = []


# make: what makes it; R: the radius of its ground and rim: how much of its border is kept round
# that (its disc is the two together); sky: the background it is graded by; gate: what its gates
# are made of (a tile, or one for each tile of the rim it passes through, None for any other);
# half: half its gates' width; biome: the wilderness round it; mob: the zone's first mob, which its
# first quest is for, by the name the game knows it by (common/model/roster/Mobs.scala), and how many
# to a camp: what lives in each of its lands is MOBS', below, which this one heads. Who gives its
# quests, and where each stands, is GIVERS', below MOBS
REGIONS = [
    dict(key="tundra", make=gm.tundra, col=0, row=0, R=100, rim=8, sky="snow", gate=SNOW, half=4, biome="snow", mob=("Yeti", 3)),
    dict(key="wildwood", make=gm.wildwood, col=1, row=0, R=100, rim=8, sky="sky", gate=PATH, half=4, biome="meadow", mob=("WildBoar", 5)),
    dict(key="archipelago", make=gm.archipelago, col=2, row=0, R=100, rim=8, sky="sea", gate=PLANKS, half=3, biome="beach", mob=("ReefCrab", 3)),
    dict(key="necropolis", make=gm.necropolis, col=0, row=1, R=100, rim=8, sky="night", gate=COBBLE, half=4, biome="grave", mob=("Shambler", 3)),
    dict(key="citadel", make=places.citadel, col=1, row=1, R=places.CITADEL_R, rim=8, sky="sky",
         gate={WATER: PLANKS, None: COBBLE}, half=4, biome="farm", hub=True, mob=("GiantRat", 5)),
    dict(key="colony", make=Colony, col=2, row=1, R=104, rim=10, sky="space", gate=CIRCUIT, half=3, biome="badlands", mob=("ScrapDrone", 4)),
    dict(key="cinderlands", make=gm.cinderlands, col=0, row=2, R=100, rim=8, sky="volcano", gate=ASH, half=4, biome="ash", mob=("MagmaBrute", 3)),
    dict(key="dunes", make=gm.dunes, col=1, row=2, R=100, rim=8, sky="desert", gate=STONE, half=4, biome="desert", mob=("Jackal", 5)),
    dict(key="acropolis", make=places.acropolis, col=2, row=2, R=places.ACROPOLIS_R, rim=8, sky="sky", gate=STONE,
         half=4, biome="olive", mob=("MarbleColossus", 2)),
    # The zones added since the nine (plans/mmo-zones-0-overview.md), each on the end: a zone's place here seeds
    # its roads' sway, so the nine keep theirs
    dict(key="hollow", make=places.hollow, col=-1, row=1, R=places.HOLLOW_R, rim=8, sky="dusk", gate=COBBLE, half=4,
         biome="autumn", mob=("Werewolf", 4)),
    dict(key="tangle", make=places.tangle, col=-1, row=2, R=places.TANGLE_R, rim=8, sky="jungle",
         gate={BLACKWATER: PLANKS, None: PATH}, half=3, biome="jungle", mob=("Caiman", 3)),
    dict(key="aerie", make=places.aerie, col=-1, row=0, R=places.AERIE_R, rim=8, sky="clouds",
         gate={CLOUD: PLANKS, None: STONE}, half=3, biome="peaks", mob=("CloudSheep", 5)),
    dict(key="shogunate", make=places.shogunate, col=3, row=0, R=places.SHOGUNATE_R, rim=8, sky="blossom",
         gate={WATER: RED_PLANKS, None: PATH}, half=4, biome="blossom", mob=("Kappa", 3)),
    dict(key="metropolis", make=places.metropolis, col=3, row=1, R=places.METROPOLIS_R, rim=8, sky="cityscape",
         gate=METAL, half=3, biome="city", mob=("Bitmite", 5)),
    # ...and the zones added once the world was four times as wide (plans/mmo-bigger-world-8-zones.md), the grid's empty
    # cell first
    dict(key="arcanum", make=places.arcanum, col=3, row=2, R=places.ARCANUM_R, rim=8, sky="arcane",
         gate=STONE, half=4, biome="arcane", mob=("LivingTome", 5)),
    # ...and the sixth column's middle, east of the Metropolis (plans/mmo-bigger-world-zone-carnival.md)
    dict(key="carnival", make=places.carnival, col=4, row=1, R=places.CARNIVAL_R, rim=8, sky="carnival",
         gate=COBBLE, half=4, biome="fair", mob=("CarouselHorse", 4)),
    # ...and the sixth column's top, east of the Shogunate and north of the Carnival (plans/mmo-bigger-world-zone-ironpeaks.md)
    dict(key="ironpeaks", make=places.ironpeaks, col=4, row=0, R=places.IRONPEAKS_R, rim=8, sky="ironpeaks",
         gate=COBBLE, half=4, biome="iron", mob=("KoboldMiner", 5)),
    # ...and the sixth column's foot, south of the Carnival and east of the Arcanum, the last (plans/mmo-bigger-world-zone-reef.md)
    dict(key="reef", make=places.reef, col=4, row=2, R=places.REEF_R, rim=8, sky="reef",
         gate=STONE, half=4, biome="reef", mob=("Moray", 5)),
]


def regrid():
    """Work out from REGIONS what follows from it: the zones by key and by cell, and the world's grid.

    The grid is what REGIONS says it is: from the least `col` among its zones to the most, and the same
    of `row`, every cell of that rectangle a block; a cell no zone has is empty, the sea. The
    generator's own coordinates never move: the Tundra's block begins at MARGIN whatever is added, and a
    block of column -1 begins at MARGIN - BLOCK, below nought. So every noise and hash the nine read is
    the one they always read, and they come out as they were wherever no new zone touches them. The
    world's box is the blocks and the sea's margin round them, X0 to X1 and Y0 to Y1 (0 to 2220 each way
    for the nine alone; its file is written with its least cell at nought).

    Run at import; and again by whoever adds a row to REGIONS before planning anything (a scratch zone:
    scripts/CLAUDE.md, *The MMO's world*)."""
    global BY_KEY, BY_CELL, COLS, ROWS, X0, X1, Y0, Y1
    BY_KEY = {spec["key"]: spec for spec in REGIONS}
    BY_CELL = {(spec["col"], spec["row"]): spec for spec in REGIONS}
    assert len(BY_KEY) == len(BY_CELL) == len(REGIONS), "a zone a key and a cell, and no two alike"
    COLS = (min(s["col"] for s in REGIONS), max(s["col"] for s in REGIONS))
    ROWS = (min(s["row"] for s in REGIONS), max(s["row"] for s in REGIONS))
    X0, X1 = BLOCK * COLS[0], BLOCK * (COLS[1] + 1) + 2 * MARGIN
    Y0, Y1 = BLOCK * ROWS[0], BLOCK * (ROWS[1] + 1) + 2 * MARGIN


regrid()
if os.environ.get("REALM_SCALE"):
    # (a scratch run's: `--scale` sets it too, so the blocks' processes, each of which reads this module
    # afresh, are at the scale the run is)
    set_scale(int(os.environ["REALM_SCALE"]))

# Each line between two columns ("x") or two rows ("y") of blocks, by the column or row on its low
# side (`line_after`), and the number its border's noise is seeded by (lay_borders: salts 1601 + 4k
# + 2 by its side + 16 for a row's, and the row of its noise, 40k + 20). The nine's four keep the 0 and 1
# they always had each way; a line added since takes the next free for its axis. The line east of column 3
# (a sixth column's, plans/mmo-bigger-world-8-zones.md: the Carnival's, the Ironpeaks', the Reef's) is 4,
# written before any zone used it (2026-12-12, plans/mmo-bigger-world-7-zones-groundwork.md): its salts are
# 1617 and 1619, which the rows' line of k 0 has too, read on its noise's row 180 where that line's is row 20,
# so the two never read one point (a salt met at another row or scale is another noise: the groundwork's
# 1609 to 1615 meet the crags' and the walls' too). A fourth row's lines would be ("y", -1) and ("y", 3):
# give them 2 and 3 before building one; a seventh column's ("x", -2) and ("x", 4), 5 and 6.
LINE_K = {("x", 0): 0, ("x", 1): 1, ("y", 0): 0, ("y", 1): 1, ("x", -1): 2, ("x", 2): 3, ("x", 3): 4}

# A zone's cell seeds what is hashed by zone (its places, its camps, its chest's spots, where its people
# stand): `col * 3 + row`, the nine's 0 to 8 as they always were, and their own for the cells added
# since (-3 to -1 in column -1, 9 to 11 in column 3, the empty cell south of the Metropolis's 11 among
# them, and 12 to 14 in a sixth column, column 4: every cell of columns -1 to 4 and rows 0 to 2 its own,
# checked 2026-12-12). A fourth row would meet the next column's (row 3 of column c is row 0 of column
# c + 1): give it a rule of its own before building one.


def cell_seed(spec):
    return spec["col"] * 3 + spec["row"]


def zone_beyond(spec, side):
    """The zone past that side of a zone's block, or None: no zone, the world's edge on that side,
    whether the grid ends there or the cell is empty (the sea)."""
    dx, dy = SIDES[side]
    return BY_CELL.get((spec["col"] + dx, spec["row"] + dy))


def span_of(spec):
    """The cells of the world a zone has as its own, (x0, y0, x1, y1): its block, and the sea's margin
    on each side with no zone beyond it (MARGIN cells: the world's edge, whether the grid ends there or
    the cell beyond is empty). The nine's are as they always were, a corner zone 750 square."""
    bx, by = MARGIN + BLOCK * spec["col"], MARGIN + BLOCK * spec["row"]
    return (bx - (0 if zone_beyond(spec, "west") else MARGIN), by - (0 if zone_beyond(spec, "north") else MARGIN),
            bx + BLOCK + (0 if zone_beyond(spec, "east") else MARGIN), by + BLOCK + (0 if zone_beyond(spec, "south") else MARGIN))

# The marked buildings of the towns that are a large map's arena (design/mmo.md, *Buildings*; the
# Citadel's and the Acropolis's are buildings of their own already, given doors in realm_places): a
# shop, a tavern and a bank, each a building of the town's kind (realm_places.marked_building: a ring
# of its wall round its roof a storey higher) near the middle of the region where a town's heart would
# be, on open ground off the region's axes and its ways in. A site is the building's kind, its low
# corner as an offset from the middle of the region, its size, the face its door is in (`s` its +y
# face, `e` its +x face: the faces the camera sees) and how far along that face, and its wall and roof
# (a bank of stone among houses of timber or thatch); then its sign beside the door and a light
# (`light`, the town's own) on its other side. Whatever small cover stands within BUILT_CLEAR of
# one is taken up (`Block.build`); none of it may be near a spawn point.
BUILDINGS = {
    "tundra": dict(light=LAMP, sites=[
        ("tavern", -17, 9, 8, 7, "s", 2, HOUSE, SLATE_ROOF), ("shop", 10, -16, 6, 7, "e", 2, HOUSE, SLATE_ROOF),
        ("bank", -15, -14, 7, 7, "e", 2, HALL, SLATE_ROOF)]),
    "wildwood": dict(light=LAMP, sites=[
        ("tavern", -13, 7, 6, 6, "e", 2, HOUSE, ROOF), ("shop", 7, -13, 6, 6, "s", 2, THATCH, None),
        ("bank", -13, -12, 6, 6, "e", 1, HALL, SLATE_ROOF)]),
    "archipelago": dict(light=LAMP, sites=[
        ("tavern", -34, -36, 7, 6, "s", 1, THATCH, None), ("shop", 28, -36, 7, 6, "s", 3, THATCH, None),
        ("bank", -36, 28, 6, 7, "e", 3, HALL, SLATE_ROOF)]),
    "necropolis": dict(light=LANTERN, sites=[
        ("tavern", -43, -43, 9, 9, "s", 3, CRYPT, SLATE_ROOF), ("shop", 35, -43, 9, 9, "s", 3, CRYPT, SLATE_ROOF),
        ("bank", -43, 35, 9, 9, "e", 3, CASTLE, SLATE_ROOF)]),
    "colony": dict(light=places.PYLON, sites=[
        ("tavern", -19, 8, 8, 7, "s", 2, HALL, SLATE_ROOF), ("shop", 8, -19, 6, 7, "e", 2, HALL, SLATE_ROOF),
        ("bank", -19, -19, 7, 7, "e", 2, HALL, SLATE_ROOF)]),
    "cinderlands": dict(light=places.BRAZIER, sites=[
        ("tavern", -30, -32, 8, 6, "s", 1, BASALT, ROOF), ("shop", 22, -33, 7, 6, "s", 3, BASALT, ROOF),
        ("bank", -33, 22, 6, 7, "e", 3, BASALT, SLATE_ROOF)]),
    "dunes": dict(light=places.BRAZIER, sites=[
        ("tavern", -13, 9, 6, 6, "e", 2, WALL, ROOF), ("shop", 9, -13, 6, 6, "s", 2, WALL, ROOF),
        ("bank", -14, -13, 6, 6, "s", 1, WALL, SLATE_ROOF)]),
}
BUILT_CLEAR = 3        # a marked building, its sign and its light stand this many cells clear of other cover
BUILT_MOVES = 4        # ...and cover in a piece no bigger than this in the way is taken up; anything bigger is a fault

# ---------------------------------------------------------------------------
# The wilderness: a biome for each region, and the lands each is made of
# ---------------------------------------------------------------------------

P = places

# What closes each biome in, as a zone's half of a border (and the large maps' own edges, where they
# stop a shot: the Archipelago's sea and the Cinderlands' moat of lava don't, nor the Colony's open
# space). A tile for a cell of it, by whether it is on the border's face (a cell that has open
# ground beside it: toward the zone, or along a pass), whether it is deep in it (five cells and more
# behind any face), a smooth noise there (so crags come in clumps rather than speckled) and a rough
# one (a thing here and there). Every one stops a shot: nothing is seen or shot across a border.

def wall_snow(face, deep, r, q):          # pines, crags among them and a range of them behind
    if face:
        return PINE
    return (MOUNTAIN if r > 0.40 else PINE) if deep else (PINE if r < 0.62 else MOUNTAIN)


def wall_wood(face, deep, r, q):          # a forest behind a hedge, knolls deep in it
    if face:
        return TREE if r < 0.3 else BUSH
    return CLIFF if deep and r > 0.70 else TREE


def wall_palm(face, deep, r, q):          # a palm wood, bluffs deep in it
    if face:
        return PALM if r < 0.4 else BUSH
    return CLIFF if deep and r > 0.72 else PALM


def wall_grave(face, deep, r, q):         # the cemetery's wall, a dark wood behind it, vaults in the wood
    if face:
        return CRYPT
    if deep and r > 0.74:
        return CRYPT
    return DEAD_TREE if r < 0.3 else CYPRESS


# A range of rock is a tableland if it is all one block: its tops, all one height, are a field of
# one colour as wide as the range. So wherever the smooth noise runs low there is a gully in it
# instead, of what grows or lies in that country (boulders and scrub, cactus, burnt trees,
# cypresses), which stops a walk and a shot as surely and breaks the top up.

def wall_crag(face, deep, r, q):          # crags, gullies of boulders and scrub in them
    if r < 0.26 and not face:
        return ROCK if q < 0.55 else BUSH
    return ROCK if face and q < 0.2 else MOUNTAIN


def wall_ash(face, deep, r, q):           # the crater's wall, burnt trees before it and in its clefts
    if face and r < 0.35:
        return CHARRED_TREE
    if r < 0.24:
        return MAGMA_ROCK if q < 0.4 else CHARRED_TREE
    return BASALT


def wall_mesa(face, deep, r, q):          # red rock, gullies of cactus and boulders in it
    if r < 0.25 and not face:
        return CACTUS if q < 0.45 else ROCK
    return MESA


def wall_olive(face, deep, r, q):         # cliffs, cypresses before them, olives in their folds
    if face:
        return CYPRESS
    if r < 0.25:
        return TREE if q < 0.6 else BUSH        # (a cypress with no ground beside it stands in the graveyard's)
    return CLIFF


def wall_hollow(face, deep, r, q):        # the russet wood closing in, bare trees in it, tors deep inside
    if face:
        return MAPLE if r < 0.5 else THORNS
    if deep and r > 0.70:
        return MOUNTAIN
    return DEAD_TREE if q < 0.3 else MAPLE


def wall_jungle(face, deep, r, q):        # great trees, palms among them, mossed bluffs deep inside
    if face:
        return JUNGLE_TREE if r < 0.6 else BUSH
    if deep and r > 0.72:
        return CLIFF
    return PALM if q < 0.2 else JUNGLE_TREE


def wall_peak(face, deep, r, q):          # mountain, gullies of pine and boulders in it: it rises into snow by itself
    if r < 0.22 and not face:
        return PINE if q < 0.5 else ROCK
    return MOUNTAIN


def wall_bamboo(face, deep, r, q):        # bamboo, pines in it, and the mountain behind, a gully of bamboo here and there
    if face:
        return BAMBOO
    if deep and r > 0.22:                 # (behind the bamboo all of it mountain but its gullies, as the Aerie's peaks are:
        return MOUNTAIN                   # one mass, which rises in levels to snow; at the plan's 0.45 it was half bamboo)
    return BAMBOO if q < 0.7 else PINE


def wall_city(face, deep, r, q):          # towers shoulder to shoulder: their walls where a street runs, roofs of two heights behind
    if face:                              # (a range all one height is a tableland: where the smooth noise runs low the roofs
        return TOWER_WALL                 # are the walls' own height, a storey under the rest)
    return TOWER_WALL if r < 0.30 else ROOFTOP


def wall_arcane(face, deep, r, q):        # crags of pale rock, crystal grown along their faces and in their gullies
    if face:                                # (the mountain's grey slabs: the cliff's turf was a meadow's in the gloam)
        return CRYSTAL if r < 0.40 else MOUNTAIN
    if r < 0.24:
        return CRYSTAL if q < 0.55 else ROCK
    return MOUNTAIN


def wall_iron(face, deep, r, q):          # grey crags, a gully of firs and boulders here and there: it rises into snow by itself
    if r < 0.20 and not face:             # (the mountain's grey rock, never the cliff's green turf: worked mountains)
        return FIR if q < 0.5 else ROCK
    return MOUNTAIN


def wall_reef(face, deep, r, q):          # the reef's walls: grey crags grown over with coral, kelp in their gullies
    if face:                              # (the mountain's rock, never the cliff's green turf: a sea floor)
        return CORAL_TREE if r < 0.42 else MOUNTAIN
    if r < 0.22:
        return KELP if q < 0.55 else ROCK
    return MOUNTAIN


def wall_fair(face, deep, r, q):          # clipped hedges and a painted wagon here and there, a wood behind, the downs' chalk
    if face:                              # deep in it
        return WAGON if q < 0.06 else BUSH if r < 0.55 else TREE
    return CLIFF if deep and r > 0.70 else TREE if q < 0.75 else BUSH


# A biome is what all of a region's wilds have in common: its ground, what grows in clumps (and how
# much of the land that is, and how big a clump: `woods`, `grain`), its loose props (each with its
# chance a cell), its roads and what a river is bridged with, the strip along the sea, what lights
# its roads (and how many cells apart), what closes it in (`wall`), what stands down its passes (a
# light and a marker, by turns: `dress`) and what the court before a gate is paved with (`paving`),
# and which kit of places is found there (`kit`: realm_places.WILDS).
BIOMES = {
    "meadow": dict(paving=COBBLE, ground=GRASS, clump=(TREE, BUSH), woods=0.10, grain=11, road=PATH, coast=SAND, bridge=PLANKS,
                   light=(LAMP, 34), wall=wall_wood, dress=(LAMP, STANDING_STONE), kit="meadow"),
    "farm": dict(paving=COBBLE, ground=GRASS, clump=(TREE, BUSH), woods=0.06, grain=11, road=PATH, coast=SAND, bridge=PLANKS,
                 light=(LAMP, 24), wall=wall_wood, dress=(LAMP, BANNER), kit="farm"),
    "snow": dict(paving=STONE, ground=SNOW, clump=(PINE, PINE), woods=0.10, grain=11, road=PATH, coast=ICE, bridge=PLANKS,
                 light=(LAMP, 34), wall=wall_snow, dress=(LAMP, STANDING_STONE), kit="snow"),
    "beach": dict(paving=STONE, ground=SAND, clump=(PALM, BUSH), woods=0.08, grain=11, road=PATH, coast=SAND, bridge=PLANKS,
                  light=(LAMP, 34), wall=wall_palm, dress=(LAMP, PALM), kit="beach"),
    "grave": dict(paving=COBBLE, ground=DEAD_GRASS, clump=(DEAD_TREE, CYPRESS), woods=0.10, grain=11, road=COBBLE, coast=DIRT,
                  bridge=COBBLE, light=(LANTERN, 18), wall=wall_grave, dress=(LANTERN, STATUE), kit="grave"),
    "badlands": dict(paving=METAL, ground=DIRT, clump=(MOUNTAIN, MOUNTAIN), woods=0.08, grain=11, road=PATH, coast=SAND,
                     bridge=METAL, light=(PYLON, 26), wall=wall_crag, dress=(PYLON, CRATES), kit="badlands"),
    "ash": dict(paving=STONE, ground=CINDER, clump=(CHARRED_TREE, CHARRED_TREE), woods=0.08, grain=11, road=ASH, coast=ASH,
                bridge=STONE, light=(BRAZIER, 26), wall=wall_ash, dress=(BRAZIER, OBSIDIAN), kit="ash"),
    "desert": dict(paving=STONE, ground=DUNE, clump=(MESA, MESA), woods=0.06, grain=11, road=SAND, coast=SAND, bridge=STONE,
                   light=(BRAZIER, 34), wall=wall_mesa, dress=(BRAZIER, OBELISK), kit="desert"),
    "olive": dict(paving=STONE, ground=GRASS, clump=(CYPRESS, CYPRESS), woods=0.08, grain=11, road=STONE, coast=SAND, bridge=STONE,
                  light=(LAMP, 24), wall=wall_olive, dress=(BRAZIER, COLUMN), kit="olive"),
    "autumn": dict(paving=COBBLE, ground=AUTUMN_GRASS, clump=(MAPLE, BUSH), woods=0.10, grain=11, road=PATH, coast=DIRT,
                   bridge=PLANKS, light=(LANTERN, 22), wall=wall_hollow, dress=(LANTERN, STATUE), kit="autumn"),
    # the Tangle's: its roads lit by the glowing toadstools that grow along them
    "jungle": dict(paving=STONE, ground=GRASS, clump=(JUNGLE_TREE, BUSH), woods=0.14, grain=13, road=PATH, coast=MARSH,
                   bridge=PLANKS, light=(GLOWCAP, 22), wall=wall_jungle, dress=(GLOWCAP, STATUE), kit="jungle"),
    # the Aerie's: its peaks stand in a sea of cloud (its zone's `sea`), each edge a strand of gravel over a drop of bare
    # rock (the game draws the rock: GroundEdges); its roads lit by the lightning rods that stand along them
    "peaks": dict(paving=STONE, ground=GRASS, clump=(PINE, BUSH), woods=0.05, grain=10, road=STONE, coast=GRAVEL,
                  bridge=PLANKS, light=(LIGHTNING_ROD, 30), wall=wall_peak, dress=(LIGHTNING_ROD, STANDING_STONE), kit="peaks"),
    # the Shogunate's: its roads lit by stone lanterns, its bridges vermilion planks, torii standing down its passes
    "blossom": dict(paving=STONE, ground=GRASS, clump=(SAKURA, BUSH), woods=0.10, grain=11, road=PATH, coast=SAND,
                    bridge=RED_PLANKS, light=(STONE_LANTERN, 24), wall=wall_bamboo, dress=(STONE_LANTERN, TORII), kit="blossom"),
    # the Metropolis's: a night city on canals. Its roads cobbled, its quays and bridges steel, a mast every few dozen
    # cells, its range a skyline of towers, and down its passes neon signs and vending machines. Steel (and glass) is
    # built in pieces and takes no part in the ground's soft edges (GroundEdges), so it is laid only in what is square
    # to the grid (a quay, a bridge, a court, a plot): a road of it winding down a pass, or a drift or a pond's rim of
    # it, had a staircase for an edge (2026-11-28, judged in the game); the roads and the drifts are grounds with
    # layers of their own
    "city": dict(paving=METAL, ground=ASPHALT, clump=(CONTAINER, CONTAINER), woods=0.0, grain=6, road=COBBLE, coast=METAL,
                 bridge=METAL, light=(PYLON, 22), wall=wall_city, dress=(NEON_SIGN, VENDING), kit="city"),
    # the Arcanum's: a mages' country of violet grass (gloam), its shards over chasms of aether (the zone's `sea`), each
    # edge a strand of gravel; its roads and its arches over the chasms old flagstones, lit by the rune stones that stand
    # along them; crystal grown in clumps; pale crags crowned with crystal where it is closed in
    "arcane": dict(paving=STONE, ground=GLOAM, clump=(CRYSTAL, BUSH), woods=0.06, grain=9, road=STONE, coast=GRAVEL,
                   bridge=STONE, light=(RUNE_STONE, 26), wall=wall_arcane, dress=(RUNE_STONE, COLUMN), kit="arcane"),
    # the Carnival's: a fair on seaside downs round a bay, its grass trodden turf (a ground of its own), a beach along every
    # shore; its roads trodden paths lit by festoons of lanterns, its bridges and its pier boards; trees and hedges in
    # clumps; hedges, a wood and chalk downs where it is closed in
    "fair": dict(paving=COBBLE, ground=TURF, clump=(TREE, BUSH), woods=0.05, grain=10, road=PATH, coast=SAND, bridge=BOARDS,
                 light=(FESTOON, 24), wall=wall_fair, dress=(FESTOON, BANNER), kit="fair"),
    # the Ironpeaks': worked mountains, three terraces under a cold overcast, thin mountain grass between the workings; its
    # roads cobbled and lit by iron braziers, its bridges timber, a strand of bare earth along its pools (no gravel: the
    # Shogunate's hot springs' gravel is its own by their border, WorldMapsTest's blend); firs in clumps; grey crags where it
    # is closed in, which rise into snow by themselves
    "iron": dict(paving=COBBLE, ground=GRASS, clump=(FIR, BUSH), woods=0.08, grain=11, road=COBBLE, coast=DIRT, bridge=PLANKS,
                 light=(BRAZIER, 26), wall=wall_iron, dress=(BRAZIER, BANNER), kit="iron"),
    # the Reef's: the sea's floor at the lowest tide there ever was, pale seabed in full daylight, weed stranded along every
    # shore of its trenches; its roads the drowned city's old marble flags (built, so neither neighbour's blend counts them),
    # lit by lamps of great shells, its causeways over the trenches coral grit; coral standing as trees; crags of grey rock
    # grown over with coral where it is closed in (the mountain's, never the cliff's green turf)
    "reef": dict(paving=STONE, ground=SEABED, clump=(CORAL_TREE, CORAL), woods=0.06, grain=10, road=STONE, coast=WRACK,
                 bridge=CORAL_SAND, light=(SHELL_LAMP, 26), wall=wall_reef, dress=(SHELL_LAMP, COLUMN), kit="reef"),
}


def land(biome, name, **over):
    """A land: a part of a zone's wilds with a character of its own, its biome's but for what it
    says itself. `patches`: what lies over its ground in drifts, each (tile, how many cells across
    a drift is, the share of the land it covers), the later over the earlier; `loose`: its loose
    props, each with its chance a cell; `stamps`: its small things (realm_places: a pond, an
    outcrop, a ring of stones), each with the chance a point of the grid they stand on has one;
    `plots`: for a land that is worked, the chance a plot of its grid is kept and what the plots
    are, each with its weight."""
    d = dict(BIOMES[biome], patches=(), loose=(), stamps=(), plots=None)
    d.update(over)
    d.update(biome=biome, name=name)
    return d


# The lands of each biome, by the key a zone's layout names them by (LAYOUT). Five a biome: every
# zone has open country and close, wet ground and dry, something worked or ruined, so that a walk
# round a region is a walk through several places. Their grounds are the biome's own and the
# quiet variants of it (tall grass, fallen leaves, drifted snow, shells: the same ground with a
# little something on it, which costs the game nothing to draw), in drifts of a few sizes.
LANDS = {
    "meadow": {
        "downs": land("meadow", "the downs", patches=((TALL_GRASS, 14, 0.22), (FLOWERS, 12, 0.50)), woods=0.03,
                      loose=((ROCK, 0.003), (BUSH, 0.002), (STANDING_STONE, 0.002)),
                      stamps=((0.16, lambda s: P.ringlet(s, STANDING_STONE)), (0.10, lambda s: P.outcrop(s, CLIFF, 1.8, 3.2)),
                              (0.06, lambda s: P.pond(s, WATER, None, REEDS)))),
        "oldwood": land("meadow", "the old wood", patches=((LEAF_LITTER, 10, 0.60), (MOSS, 7, 0.25)), woods=0.46, grain=18,
                        loose=((MUSHROOM, 0.004), (STUMP, 0.006), (ROCK, 0.002), (BUSH, 0.004)),
                        stamps=((0.12, lambda s: P.ringlet(s, MUSHROOM)), (0.12, lambda s: P.cluster(s, (STUMP,), 2)),
                                (0.06, lambda s: P.outcrop(s, CLIFF, 1.6, 2.6)))),
        "mire": land("meadow", "the mire", ground=MARSH, patches=((GRASS, 8, 0.28), (TALL_GRASS, 6, 0.14)), clump=(BUSH, THORNS),
                     woods=0.09, grain=8, loose=((REEDS, 0.008), (THORNS, 0.004), (STUMP, 0.003), (ROCK, 0.002)),
                     stamps=((0.46, lambda s: P.pond(s, WATER, None, REEDS, 2.0, 5.0, 0.45)),
                             (0.08, lambda s: P.copse(s, THORNS, BUSH, 2.0, 3.0)))),
        "glades": land("meadow", "the glades", patches=((MOSS, 10, 0.55), (FLOWERS, 5, 0.10)), clump=(MUSHROOM, MUSHROOM), woods=0.15,
                       grain=7, loose=((MUSHROOM, 0.008), (BUSH, 0.002), (ROCK, 0.002)),
                       stamps=((0.20, lambda s: P.ringlet(s, MUSHROOM, None, 3, 5)), (0.10, lambda s: P.copse(s, MUSHROOM, BUSH, 2.0, 3.0)),
                               (0.06, lambda s: P.ringlet(s, STANDING_STONE, MUSHROOM, 3, 4)))),
        "lakes": land("meadow", "the lakes", patches=((TALL_GRASS, 12, 0.22), (SAND, 7, 0.14)), woods=0.07,
                      loose=((ROCK, 0.003), (BUSH, 0.004), (REEDS, 0.003)),
                      stamps=((0.50, lambda s: P.pond(s, WATER, SAND, REEDS, 3.0, 8.0, 0.3)),
                              (0.08, lambda s: P.copse(s, TREE, BUSH, 2.4, 3.6)))),
    },
    "farm": {
        "fields": land("farm", "the fields", patches=((TALL_GRASS, 11, 0.15), (FLOWERS, 7, 0.06)), woods=0.02,
                       loose=((BUSH, 0.002), (ROCK, 0.002)),
                       stamps=((0.08, lambda s: P.cluster(s, (HAYSTACK,))), (0.05, lambda s: P.pond(s, WATER, None, REEDS, 2.0, 3.0)),
                               (0.05, lambda s: P.copse(s, TREE, BUSH, 2.0, 2.8))),
                       plots=(0.94, ((4, P.wheatfield), (3, P.ploughland), (1, P.paddock), (1, lambda s, w, h: P.hedged(s, w, h, FLOWERS))))),
        "orchards": land("farm", "the orchards", patches=((TALL_GRASS, 9, 0.20), (FLOWERS, 8, 0.15)), woods=0.03,
                         loose=((BUSH, 0.003), (STUMP, 0.002)),
                         stamps=((0.08, lambda s: P.cluster(s, (CRATES, CRATES, HAYSTACK))), (0.06, lambda s: P.copse(s, TREE, BUSH, 2.0, 3.0))),
                         plots=(0.90, ((5, lambda s, w, h: P.orchard_plot(s, w, h, TREE, None, BUSH)), (2, lambda s, w, h: P.vineyard(s, w, h, BUSH)),
                                       (1, lambda s, w, h: P.hedged(s, w, h, FLOWERS))))),
        "pasture": land("farm", "the pastures", patches=((TALL_GRASS, 13, 0.60), (FLOWERS, 6, 0.10)), woods=0.02,
                        loose=((BUSH, 0.003), (ROCK, 0.002), (TREE, 0.002)),
                        stamps=((0.10, lambda s: P.pond(s, WATER, DIRT, REEDS, 2.2, 3.6)), (0.18, lambda s: P.cluster(s, (HAYSTACK,))),
                                (0.05, lambda s: P.copse(s, TREE, BUSH, 2.2, 3.2))),
                        plots=(0.50, ((1, P.paddock),))),
        "woodlot": land("farm", "the woodlots", patches=((LEAF_LITTER, 10, 0.60), (MOSS, 6, 0.15)), woods=0.44, grain=17,
                        loose=((STUMP, 0.008), (MUSHROOM, 0.003), (BUSH, 0.004)),
                        stamps=((0.14, lambda s: P.cluster(s, (STUMP, STUMP, CRATES))), (0.06, lambda s: P.ringlet(s, MUSHROOM)))),
        "heath": land("farm", "the heath", patches=((FLOWERS, 9, 0.22), (GRAVEL, 10, 0.36), (DIRT, 7, 0.16)), clump=(BUSH, THORNS),
                      woods=0.07, grain=7, loose=((ROCK, 0.010), (BUSH, 0.005), (STANDING_STONE, 0.002), (THORNS, 0.003)),
                      stamps=((0.14, lambda s: P.ringlet(s, STANDING_STONE)), (0.06, lambda s: P.pond(s, WATER, None, REEDS, 2.2, 4.0)),
                              (0.16, lambda s: P.outcrop(s, CLIFF, 1.6, 3.0)))),
    },
    "snow": {
        "taiga": land("snow", "the taiga", patches=((SNOW_DRIFT, 10, 0.30),), woods=0.40, grain=16,
                      loose=((PINE, 0.004), (STUMP, 0.004), (ROCK, 0.003)),
                      stamps=((0.10, lambda s: P.cluster(s, (STUMP, STUMP, CRATES))), (0.08, lambda s: P.pond(s, ICE, None, None, 2.4, 4.0)))),
        "icefield": land("snow", "the ice fields", ground=ICE, patches=((CRACKED_ICE, 9, 0.40), (SNOW, 12, 0.30)),
                         clump=(ICE_BLOCK, ICE_BLOCK), woods=0.05, grain=7, loose=((ROCK, 0.003),),
                         stamps=((0.16, lambda s: P.outcrop(s, ICE_BLOCK, 1.5, 2.8)), (0.12, lambda s: P.pond(s, WATER, None, None, 1.8, 3.0)))),
        "crags": land("snow", "the crags", patches=((SNOW_DRIFT, 9, 0.25), (GRAVEL, 8, 0.22)), clump=(MOUNTAIN, MOUNTAIN), woods=0.16,
                      grain=9, loose=((ROCK, 0.008), (PINE, 0.004)),
                      stamps=((0.16, lambda s: P.outcrop(s, MOUNTAIN, 1.8, 3.4)),)),
        "snowfield": land("snow", "the snowfields", patches=((SNOW_DRIFT, 14, 0.46), (ICE, 6, 0.06)), woods=0.04,
                          loose=((SNOWMAN, 0.002), (ROCK, 0.003), (PINE, 0.002)),
                          stamps=((0.08, lambda s: P.ringlet(s, SNOWMAN)), (0.08, lambda s: P.copse(s, PINE, None, 2.0, 3.2)),
                                  (0.06, lambda s: P.wallbit(s, ICE_BLOCK, 3, 5)))),
        "springs": land("snow", "the hot springs", patches=((SNOW_DRIFT, 9, 0.20), (GRASS, 9, 0.24), (MOSS, 6, 0.10)),
                        clump=(PINE, BUSH), woods=0.10, loose=((BUSH, 0.004), (ROCK, 0.005)),
                        stamps=((0.34, lambda s: P.pond(s, WATER, GRASS, ROCK, 2.0, 4.2, 0.2)),)),
    },
    "beach": {
        "strand": land("beach", "the strand", patches=((GRASS, 11, 0.10), (SHELLS, 9, 0.30)), woods=0.07,
                       loose=((CORAL, 0.003), (ROCK, 0.003), (PALM, 0.003), (STUMP, 0.002)),
                       stamps=((0.20, lambda s: P.pond(s, WATER, None, CORAL, 2.0, 3.6, 0.35)), (0.08, lambda s: P.copse(s, PALM, BUSH, 2.0, 3.0)))),
        "jungle": land("beach", "the jungle", ground=GRASS, patches=((TALL_GRASS, 9, 0.35), (LEAF_LITTER, 8, 0.25), (SAND, 7, 0.05)),
                       woods=0.42, grain=16, loose=((BUSH, 0.006), (PALM, 0.004), (MUSHROOM, 0.002)),
                       stamps=((0.10, lambda s: P.pond(s, WATER, None, REEDS, 2.2, 4.0)),)),
        "tideflats": land("beach", "the tide flats", patches=((MARSH, 9, 0.20), (SHELLS, 7, 0.25)), woods=0.02, road=PLANKS,
                          loose=((REEDS, 0.004), (ROCK, 0.003), (CORAL, 0.003)),
                          stamps=((0.50, lambda s: P.pond(s, WATER, None, REEDS, 2.6, 6.0, 0.3)),)),
        "grassdunes": land("beach", "the dunes", patches=((DUNE, 12, 0.22), (GRASS, 10, 0.30), (TALL_GRASS, 8, 0.16)),
                           clump=(BUSH, PALM), woods=0.06, loose=((ROCK, 0.003), (BUSH, 0.006)),
                           stamps=((0.08, lambda s: P.copse(s, BUSH, PALM, 2.0, 3.0)), (0.06, lambda s: P.cluster(s, (STUMP,), 2)))),
        "coves": land("beach", "the coves", patches=((SHELLS, 8, 0.30), (GRASS, 9, 0.12)), clump=(CLIFF, CLIFF), woods=0.09, grain=8,
                      loose=((CORAL, 0.006), (ROCK, 0.005)),
                      stamps=((0.22, lambda s: P.pond(s, WATER, None, CORAL, 2.2, 4.4, 0.4)), (0.10, lambda s: P.outcrop(s, CLIFF, 1.6, 3.0)))),
    },
    "grave": {
        "deadwood": land("grave", "the dead wood", patches=((RUBBLE, 9, 0.36), (DIRT, 6, 0.08)), woods=0.38, grain=16,
                         loose=((DEAD_TREE, 0.004), (STUMP, 0.004), (THORNS, 0.003), (ROCK, 0.002)),
                         stamps=((0.08, lambda s: P.cluster(s, (TOMBSTONE, TOMBSTONE, LANTERN))), (0.08, lambda s: P.copse(s, THORNS, DEAD_TREE, 2.0, 3.0)))),
        "barrows": land("grave", "the burial fields", patches=((RUBBLE, 8, 0.20), (DIRT, 7, 0.12)), clump=(CYPRESS, CYPRESS), woods=0.04,
                        loose=((TOMBSTONE, 0.004), (ROCK, 0.002)),
                        plots=(0.60, ((4, P.graveplot), (1, lambda s, w, h: P.colonnade(s, w, h, STATUE, RUINS, COBBLE, LANTERN)))),
                        stamps=((0.10, lambda s: P.outcrop(s, CRYPT, 1.4, 2.4, LANTERN)),)),
        "fen": land("grave", "the fen", ground=MARSH, patches=((DEAD_GRASS, 8, 0.30), (DIRT, 6, 0.08)), clump=(THORNS, DEAD_TREE), woods=0.09, grain=8,
                    loose=((REEDS, 0.006), (THORNS, 0.003), (BONES, 0.002)),
                    stamps=((0.40, lambda s: P.pond(s, WATER, None, REEDS, 2.0, 5.0, 0.4)),)),
        "cypresses": land("grave", "the cypress walks", patches=((RUBBLE, 12, 0.15),), clump=(CYPRESS, CYPRESS), woods=0.18, grain=10,
                          loose=((CYPRESS, 0.004), (TOMBSTONE, 0.002), (STATUE, 0.0008)),
                          stamps=((0.10, lambda s: P.ringlet(s, STATUE, LANTERN, 3, 4)), (0.08, lambda s: P.cluster(s, (TOMBSTONE, TOMBSTONE, LANTERN))))),
        "ruins": land("grave", "the broken town", patches=((RUBBLE, 9, 0.30), (COBBLE, 6, 0.10)), clump=(CRYPT, CRYPT), woods=0.05, grain=6,
                      loose=((RUINS, 0.004), (TOMBSTONE, 0.003), (STANDING_STONE, 0.001)),
                      stamps=((0.22, lambda s: P.wallbit(s, CRYPT, 3, 6, RUINS)), (0.08, lambda s: P.ringlet(s, STANDING_STONE, LANTERN, 3, 4)))),
    },
    "badlands": {
        "dustplain": land("badlands", "the dust plain", patches=((GRAVEL, 7, 0.15), (CRACKED_EARTH, 11, 0.40)), woods=0.05,
                          loose=((ROCK, 0.006), (BUSH, 0.003), (BONES, 0.002))),
        "canyons": land("badlands", "the canyons", patches=((GRAVEL, 9, 0.35),), woods=0.24, grain=12, loose=((ROCK, 0.008),),
                        stamps=((0.14, lambda s: P.outcrop(s, MOUNTAIN, 1.8, 3.4)),)),
        "scrub": land("badlands", "the scrub", patches=((CRACKED_EARTH, 8, 0.12), (GRASS, 10, 0.46), (TALL_GRASS, 6, 0.16)),
                      clump=(BUSH, TREE), woods=0.13, loose=((BUSH, 0.008), (ROCK, 0.004)),
                      stamps=((0.08, lambda s: P.pond(s, WATER, GRASS, REEDS, 2.0, 3.4)),)),
        "salvage": land("badlands", "the salvage fields", patches=((GRAVEL, 8, 0.20),), woods=0.04,
                        loose=((CRATES, 0.003), (OBSIDIAN, 0.003), (ROCK, 0.004)),
                        plots=(0.34, ((1, P.pad),)),
                        stamps=((0.10, lambda s: P.cluster(s, (CRATES, CRATES, PYLON))), (0.06, P.crash))),
        "crystals": land("badlands", "the crystal flats", patches=((CRACKED_EARTH, 10, 0.32),), clump=(CRYSTAL, CRYSTAL), woods=0.07, grain=6,
                         loose=((CRYSTAL, 0.008), (ROCK, 0.003)),
                         stamps=((0.14, lambda s: P.ringlet(s, CRYSTAL, OBSIDIAN, 3, 4)), (0.10, lambda s: P.copse(s, CRYSTAL, OBSIDIAN, 1.6, 2.6)))),
    },
    "ash": {
        "burnt": land("ash", "the burnt forest", patches=((SCORIA, 8, 0.20), (ASH, 9, 0.30)), woods=0.38, grain=15,
                      loose=((CHARRED_TREE, 0.004), (STUMP, 0.003), (ROCK, 0.003))),
        "lavafield": land("ash", "the lava fields", patches=((SCORIA, 9, 0.42),), clump=(BASALT, BASALT), woods=0.04, grain=7,
                          loose=((MAGMA_ROCK, 0.006),),
                          stamps=((0.46, lambda s: P.pond(s, LAVA, None, MAGMA_ROCK, 2.0, 5.5, 0.3)),)),
        "ashdunes": land("ash", "the ash dunes", ground=ASH, patches=((CINDER, 10, 0.25),), woods=0.03,
                         loose=((ROCK, 0.004), (BONES, 0.003), (CHARRED_TREE, 0.002))),
        "basalt": land("ash", "the basalt stands", patches=((ASH, 6, 0.10), (SCORIA, 8, 0.30)), clump=(BASALT, BASALT), woods=0.20, grain=9,
                       loose=((MAGMA_ROCK, 0.005), (OBSIDIAN, 0.003)),
                       stamps=((0.14, lambda s: P.outcrop(s, BASALT, 1.6, 3.0)),)),
        "glass": land("ash", "the glass flats", patches=((SCORIA, 11, 0.50),), clump=(OBSIDIAN, OBSIDIAN), woods=0.06, grain=6,
                      loose=((OBSIDIAN, 0.008), (MAGMA_ROCK, 0.003)),
                      stamps=((0.12, lambda s: P.ringlet(s, OBSIDIAN, BRAZIER, 3, 4)), (0.10, lambda s: P.pond(s, LAVA, None, OBSIDIAN, 1.8, 3.0, 0.3)))),
    },
    "desert": {
        "sandsea": land("desert", "the sand sea", patches=((SAND, 14, 0.20), (RIPPLES, 12, 0.50)), woods=0.02,
                        loose=((BONES, 0.003), (ROCK, 0.003))),
        "mesas": land("desert", "the mesas", patches=((RIPPLES, 9, 0.20), (CRACKED_EARTH, 9, 0.15)), woods=0.22, grain=12,
                      loose=((ROCK, 0.005), (CACTUS, 0.005)),
                      stamps=((0.12, lambda s: P.outcrop(s, MESA, 1.8, 3.4)),)),
        "oases": land("desert", "the oases", patches=((SAND, 8, 0.20), (GRASS, 10, 0.32), (TALL_GRASS, 6, 0.12)), clump=(PALM, BUSH), woods=0.13,
                      loose=((PALM, 0.004), (CACTUS, 0.003), (ROCK, 0.002)),
                      stamps=((0.26, lambda s: P.pond(s, WATER, GRASS, REEDS, 2.4, 4.6, 0.3)),)),
        "boneyard": land("desert", "the boneyard", patches=((RIPPLES, 8, 0.15), (CRACKED_EARTH, 10, 0.36)), woods=0.03,
                         loose=((BONES, 0.012), (ROCK, 0.004), (CACTUS, 0.003)),
                         stamps=((0.14, lambda s: P.cluster(s, (BONES,), 4)), (0.06, lambda s: P.ringlet(s, OBELISK, BONES, 3, 4)))),
        "ruinfield": land("desert", "the lost city", patches=((SAND, 10, 0.25), (STONE, 6, 0.08)), clump=(WALL, WALL), woods=0.04, grain=5,
                          loose=((RUINS, 0.005), (URN, 0.003), (OBELISK, 0.001)),
                          plots=(0.34, ((2, lambda s, w, h: P.colonnade(s, w, h, OBELISK, RUINS, STONE, URN)),
                                        (1, lambda s, w, h: P.colonnade(s, w, h, COLUMN, RUINS, STONE, URN)))),
                          stamps=((0.20, lambda s: P.wallbit(s, WALL, 3, 6, URN)),)),
    },
    "olive": {
        "groves": land("olive", "the olive groves", patches=((TALL_GRASS, 10, 0.20), (DIRT, 6, 0.06)), woods=0.03,
                       loose=((BUSH, 0.003), (ROCK, 0.002)),
                       plots=(0.88, ((4, lambda s, w, h: P.orchard_plot(s, w, h, TREE, None, BUSH)), (3, lambda s, w, h: P.vineyard(s, w, h, BUSH)),
                                     (1, lambda s, w, h: P.hedged(s, w, h, FLOWERS, CYPRESS))))),
        "hills": land("olive", "the cypress hills", patches=((GRAVEL, 9, 0.34), (DIRT, 7, 0.12)), woods=0.30, grain=12,
                      loose=((ROCK, 0.008), (CYPRESS, 0.004)),
                      stamps=((0.20, lambda s: P.outcrop(s, CLIFF, 1.8, 3.4)),)),
        "meadows": land("olive", "the meadows", patches=((TALL_GRASS, 13, 0.22), (FLOWERS, 11, 0.55)), woods=0.02,
                        loose=((BUSH, 0.004), (ROCK, 0.002)),
                        stamps=((0.14, lambda s: P.pond(s, WATER, None, REEDS, 2.2, 4.2)), (0.05, lambda s: P.ringlet(s, COLUMN, STATUE, 3, 4)))),
        "ruins": land("olive", "the fallen temples", patches=((GRAVEL, 8, 0.20), (STONE, 7, 0.24)), woods=0.03,
                      loose=((RUINS, 0.008), (COLUMN, 0.004), (URN, 0.004)),
                      plots=(0.55, ((1, P.colonnade),)),
                      stamps=((0.26, lambda s: P.wallbit(s, MARBLE, 3, 5, URN)), (0.08, lambda s: P.ringlet(s, COLUMN, STATUE, 3, 4)))),
        "terraces": land("olive", "the terraces", patches=((DIRT, 8, 0.30), (MOSS, 7, 0.10)), clump=(CLIFF, CLIFF), woods=0.18, grain=9,
                         loose=((BUSH, 0.006), (CYPRESS, 0.003), (ROCK, 0.003)),
                         stamps=((0.20, lambda s: P.wallbit(s, CLIFF, 4, 7)),),
                         plots=(0.45, ((1, lambda s, w, h: P.vineyard(s, w, h, BUSH)),))),
    },
    # The Hollow's (plans/mmo-zones-2-hollow.md). No green drifts: tall grass, leaf litter, flowers and moss
    # are grass with something on it, and laid on autumn grass each would be another ground with an inked
    # edge round every drift; the autumn's own two are fallen maple leaves and heather (each shares the
    # autumn grass's layer), and the dirt's gravel and marsh. So a paddock here is fenced autumn grass
    "autumn": {
        "fields": land("autumn", "the pumpkin fields", patches=((RED_LEAVES, 8, 0.12),), woods=0.02,
                       loose=((HAYSTACK, 0.002), (BUSH, 0.002), (ROCK, 0.002)),
                       stamps=((0.08, lambda s: P.cluster(s, (HAYSTACK,))), (0.05, lambda s: P.pond(s, WATER, None, REEDS, 2.0, 3.0)),
                               (0.05, lambda s: P.copse(s, MAPLE, BUSH, 2.0, 2.8))),
                       plots=(0.90, ((5, P.pumpkin_patch), (2, P.ploughland), (1, lambda s, w, h: P.paddock(s, w, h, AUTUMN_GRASS))))),
        "russet": land("autumn", "the russet wood", patches=((RED_LEAVES, 10, 0.60), (DIRT, 6, 0.08)), woods=0.44, grain=17,
                       loose=((STUMP, 0.006), (MUSHROOM, 0.004), (DEAD_TREE, 0.003), (LANTERN, 0.0015)),
                       stamps=((0.12, lambda s: P.ringlet(s, MUSHROOM)), (0.10, lambda s: P.cluster(s, (STUMP, STUMP, LANTERN))),
                               (0.06, lambda s: P.outcrop(s, CLIFF, 1.6, 2.6)))),
        "moors": land("autumn", "the moors", patches=((HEATHER, 11, 0.38), (GRAVEL, 9, 0.22), (MARSH, 7, 0.10)),
                      clump=(THORNS, BUSH), woods=0.05, grain=7,
                      loose=((ROCK, 0.008), (STANDING_STONE, 0.003), (DEAD_TREE, 0.002)),
                      stamps=((0.22, lambda s: P.pond(s, WATER, None, REEDS, 2.2, 4.6, 0.35)), (0.12, lambda s: P.ringlet(s, STANDING_STONE)),
                              (0.10, lambda s: P.outcrop(s, MOUNTAIN, 1.8, 3.2)))),
        "manor": land("autumn", "the manor grounds", patches=((GRAVEL, 8, 0.24), (RED_LEAVES, 7, 0.14)), clump=(BUSH, BUSH),
                      woods=0.05, grain=6, loose=((STATUE, 0.003), (LANTERN, 0.002), (URN, 0.002), (DEAD_TREE, 0.002)),
                      plots=(0.55, ((3, lambda s, w, h: P.hedged(s, w, h, GRAVEL)), (2, P.ironyard),
                                    (1, lambda s, w, h: P.colonnade(s, w, h, STATUE, RUINS, COBBLE, LANTERN)))),
                      stamps=((0.14, lambda s: P.wallbit(s, CASTLE, 3, 6, LANTERN)), (0.06, lambda s: P.pond(s, WATER, COBBLE, STATUE, 2.0, 3.0)))),
        "briars": land("autumn", "the briars", ground=MARSH, patches=((DIRT, 8, 0.25), (AUTUMN_GRASS, 7, 0.15)),
                       clump=(THORNS, DEAD_TREE), woods=0.22, grain=9,
                       loose=((MUSHROOM, 0.006), (REEDS, 0.005), (BONES, 0.002), (CAULDRON, 0.0015)),
                       stamps=((0.30, lambda s: P.pond(s, WATER, None, REEDS, 2.0, 4.5, 0.4)),
                               (0.10, lambda s: P.cluster(s, (CAULDRON, STUMP, MUSHROOM))), (0.08, lambda s: P.copse(s, THORNS, DEAD_TREE, 2.0, 3.0)))),
    },
    # The Tangle's (plans/mmo-zones-3-tangle.md): a jungle river's delta. The mangroves and the blackwater are
    # both wet ground with black pools, told apart by what stands in them (mangroves on their roots in the
    # pools' edges, against dead trees and glowing toadstools) and by how much of each is water; the glades
    # the brightest ground in the world, the canopy nearly dark under its great trees, the temple paving
    # through moss, lengths of wall, and mounds of the bluffs' rock that were pyramids
    "jungle": {
        "mangroves": land("jungle", "the mangroves", ground=MARSH, patches=((GRASS, 8, 0.16), (DIRT, 7, 0.10)),
                          clump=(MANGROVE, MANGROVE), woods=0.12, grain=8, road=PLANKS,
                          loose=((REEDS, 0.010), (STUMP, 0.003), (ROCK, 0.002)),
                          stamps=((0.50, lambda s: P.pond(s, BLACKWATER, None, MANGROVE, 2.4, 6.0, 0.35)),)),
        "glades": land("jungle", "the orchid glades", patches=((MOSS, 10, 0.40), (FLOWERS, 8, 0.30), (TALL_GRASS, 7, 0.10)), woods=0.05,
                       loose=((GIANT_FLOWER, 0.010), (BUSH, 0.004), (MUSHROOM, 0.002)),
                       stamps=((0.20, lambda s: P.ringlet(s, GIANT_FLOWER, None, 3, 5)), (0.10, lambda s: P.copse(s, JUNGLE_TREE, BUSH, 2.0, 3.0)),
                               (0.08, lambda s: P.pond(s, WATER, None, REEDS, 2.0, 3.6)))),
        "canopy": land("jungle", "the canopy", patches=((LEAF_LITTER, 10, 0.55), (TALL_GRASS, 8, 0.25)), woods=0.46, grain=18,
                       loose=((BUSH, 0.008), (STUMP, 0.004), (GLOWCAP, 0.003), (MUSHROOM, 0.003)),
                       stamps=((0.10, lambda s: P.cluster(s, (STUMP, GLOWCAP, GLOWCAP))), (0.06, lambda s: P.outcrop(s, CLIFF, 1.6, 2.8)),
                               (0.06, lambda s: P.pond(s, BLACKWATER, None, REEDS, 2.0, 3.4)))),
        "bog": land("jungle", "the blackwater", ground=MARSH, patches=((DIRT, 8, 0.25),), clump=(DEAD_TREE, THORNS), woods=0.07, grain=7,
                    loose=((GLOWCAP, 0.008), (REEDS, 0.008), (STUMP, 0.006), (BONES, 0.002)),
                    stamps=((0.60, lambda s: P.pond(s, BLACKWATER, None, REEDS, 3.0, 8.0, 0.3)),)),
        "temple": land("jungle", "the sunken temple", patches=((MOSS, 9, 0.34), (STONE, 7, 0.24)), clump=(WALL, WALL), woods=0.06, grain=6,
                       loose=((RUINS, 0.006), (BUSH, 0.005), (STATUE, 0.003), (URN, 0.003)),
                       plots=(0.40, ((1, lambda s, w, h: P.colonnade(s, w, h, STATUE, RUINS, STONE, URN)),)),
                       stamps=((0.20, lambda s: P.wallbit(s, WALL, 3, 6, URN)), (0.10, lambda s: P.outcrop(s, CLIFF, 3.2, 4.6)),
                               (0.08, lambda s: P.ringlet(s, STATUE, URN, 3, 4)))),
    },
    # The Aerie's (plans/mmo-zones-4-aerie.md): peaks above a sea of cloud. The high meadows the open country
    # either gate comes into, alpine grass in flower with tarns and folds of sheep; the windswept steps bare
    # pale gravel and paving-stone with crags in clumps and rings of stones hung with banners; the eyries brown
    # earth and crags with the rocs' nests in twos and threes among bones; the storm fields, two islands of dark
    # slate, the space arenas' violet glass in clumps on it, ringed by lightning rods; the star court round the town and up its
    # causeway, flagstones through grass, colonnades round floors of midnight paving set with stars. (No old snow
    # in the meadows, as the plan had: snow is the Tundra's ground alone, and none of it may lie in the Aerie
    # further in than where the two zones' grounds meet: WorldMapsTest.)
    "peaks": {
        "meadows": land("peaks", "the high meadows", patches=((TALL_GRASS, 13, 0.25), (FLOWERS, 10, 0.30)), woods=0.03,
                        loose=((ROCK, 0.004), (BUSH, 0.003), (PINE, 0.002)),
                        stamps=((0.10, lambda s: P.pond(s, WATER, None, None, 2.2, 3.8)), (0.08, lambda s: P.copse(s, PINE, BUSH, 2.0, 3.0)),
                                (0.06, lambda s: P.ringlet(s, STANDING_STONE))),
                        plots=(0.25, ((1, P.paddock),))),
        "steps": land("peaks", "the windswept steps", ground=GRAVEL, patches=((STONE, 10, 0.34), (GRASS, 7, 0.12)),
                      clump=(MOUNTAIN, MOUNTAIN), woods=0.12, grain=9,
                      loose=((ROCK, 0.008), (STANDING_STONE, 0.004), (BANNER, 0.002)),
                      stamps=((0.16, lambda s: P.outcrop(s, MOUNTAIN, 1.8, 3.2)), (0.12, lambda s: P.ringlet(s, STANDING_STONE, BANNER, 3, 4)))),
        "eyries": land("peaks", "the eyries", ground=DIRT, patches=((GRAVEL, 9, 0.30), (GRASS, 8, 0.18)),
                       clump=(MOUNTAIN, MOUNTAIN), woods=0.16, grain=10,
                       loose=((NEST, 0.006), (ROCK, 0.006), (BONES, 0.003), (BUSH, 0.003)),
                       stamps=((0.22, lambda s: P.cluster(s, (NEST, NEST, BONES))), (0.14, lambda s: P.outcrop(s, MOUNTAIN, 2.0, 3.6)))),
        "stormfields": land("peaks", "the storm fields", ground=SLATE, patches=((STONE, 7, 0.10),), clump=(OBSIDIAN, OBSIDIAN),
                            woods=0.05, grain=6, loose=((OBSIDIAN, 0.006), (LIGHTNING_ROD, 0.004), (ROCK, 0.003)),
                            stamps=((0.14, lambda s: P.ringlet(s, LIGHTNING_ROD, OBSIDIAN, 3, 4)),
                                    (0.12, lambda s: P.pond(s, WATER, None, OBSIDIAN, 1.8, 3.2, 0.3)))),
        "court": land("peaks", "the star court", ground=STONE, patches=((GRASS, 9, 0.22), (GRAVEL, 7, 0.12)), woods=0.02,
                      loose=((COLUMN, 0.005), (RUINS, 0.005), (CRYSTAL, 0.003), (STATUE, 0.002)),
                      plots=(0.55, ((3, lambda s, w, h: P.colonnade(s, w, h, COLUMN, RUINS, STAR_PAVING, STATUE)),
                                    (1, lambda s, w, h: P.colonnade(s, w, h, COLUMN, RUINS, STAR_PAVING, CRYSTAL)))),
                      stamps=((0.16, lambda s: P.wallbit(s, MARBLE, 3, 5, URN)), (0.10, lambda s: P.ringlet(s, COLUMN, CRYSTAL, 3, 4)))),
    },
    # The Shogunate's (plans/mmo-zones-5-shogunate.md): the far east in spring, a fan of peninsulas. The paddies the
    # largest, plots of standing water with the rice in rows over nine tenths of it, lanes of grass between, a rick
    # here and there; the blossom groves round the town, grass strewn pink under cherries in clumps and in rows, koi
    # ponds with sand at their edge; the bamboo forest, bamboo nearly half of it, fallen leaves and moss underfoot;
    # the shrine steps, paving and moss in drifts, maples in red, walks of torii with a stone lantern between each
    # two; the hot springs under the southern crags, grey gravel with old snow lying on it, pines and the odd maple,
    # pools everywhere among rocks
    "blossom": {
        "paddies": land("blossom", "the paddies", patches=((TALL_GRASS, 10, 0.12),), woods=0.02,
                        loose=((BUSH, 0.002), (HAYSTACK, 0.002), (STONE_LANTERN, 0.001)),
                        stamps=((0.06, lambda s: P.pond(s, WATER, None, REEDS, 2.0, 3.0)), (0.05, lambda s: P.cluster(s, (HAYSTACK,)))),
                        plots=(0.92, ((6, P.paddyfield), (1, P.ploughland), (1, lambda s, w, h: P.hedged(s, w, h, FLOWERS))))),
        "groves": land("blossom", "the blossom groves", patches=((PETALS, 10, 0.42), (TALL_GRASS, 8, 0.12)), woods=0.16, grain=9,
                       loose=((SAKURA, 0.004), (STONE_LANTERN, 0.002), (ROCK, 0.002)),
                       stamps=((0.12, lambda s: P.pond(s, WATER, SAND, REEDS, 2.2, 4.0)), (0.10, lambda s: P.copse(s, SAKURA, None, 2.0, 3.0)),
                               (0.06, lambda s: P.ringlet(s, STONE_LANTERN, None, 3, 4))),
                       plots=(0.25, ((1, lambda s, w, h: P.orchard_plot(s, w, h, SAKURA, None, BUSH)),))),
        "bamboo": land("blossom", "the bamboo forest", patches=((LEAF_LITTER, 10, 0.50), (MOSS, 7, 0.15)), clump=(BAMBOO, BAMBOO),
                       woods=0.46, grain=15, loose=((BAMBOO, 0.006), (ROCK, 0.003), (STUMP, 0.003)),
                       stamps=((0.08, lambda s: P.cluster(s, (STONE_LANTERN, ROCK))), (0.06, lambda s: P.pond(s, WATER, None, REEDS, 2.0, 3.2)))),
        "shrines": land("blossom", "the shrine steps", patches=((STONE, 9, 0.30), (MOSS, 8, 0.24), (GRAVEL, 7, 0.10)),
                        clump=(MAPLE, BUSH), woods=0.10, grain=8,
                        loose=((TORII, 0.004), (STONE_LANTERN, 0.004), (PINE, 0.003), (STATUE, 0.002)),
                        plots=(0.34, ((1, lambda s, w, h: P.colonnade(s, w, h, TORII, STONE_LANTERN, STONE, STATUE)),)),
                        stamps=((0.16, lambda s: P.ringlet(s, STONE_LANTERN, TORII, 3, 4)), (0.10, lambda s: P.copse(s, MAPLE, BUSH, 2.0, 3.0)))),
        "springs": land("blossom", "the hot springs", ground=GRAVEL, patches=((SNOW, 9, 0.22), (GRASS, 8, 0.18), (STONE, 6, 0.08)),
                        clump=(PINE, MAPLE), woods=0.10, loose=((ROCK, 0.010), (MAPLE, 0.003), (STONE_LANTERN, 0.002)),
                        stamps=((0.40, lambda s: P.pond(s, WATER, STONE, ROCK, 2.0, 4.6, 0.25)),)),
    },
    # The Metropolis's (plans/mmo-zones-6-metropolis.md): a night city on a grid of canals, each land a district of
    # one block or two. The neon strip round the town, wet asphalt worn through here and there to flagstones and
    # cobbles, small shop blocks with signs on their faces on pavements of steel, plazas; the stacks, the space maps'
    # teal deck patched with asphalt, server racks in long rows (a vineyard to the generator) and cooling pools; the
    # green belt, the one place anything grows, lawn too even to be real, worn bare here and there, trees in rows,
    # flower beds behind hedges, round pools in stone rims; the reactor park, asphalt and the deck's teal plate and
    # bare earth, pools of glowing coolant, plasma cores, lengths of force field and rings of masts; the docks,
    # concrete with containers stacked in ragged clumps, crates, a wreck, puddles. (The plan had steel and glass in
    # drifts and the reactor on steel: see BIOMES' city row for why not. No gravel, petals, moss or snow anywhere:
    # those are the Shogunate's alone by their border, WorldMapsTest's blend.)
    "city": {
        "strip": land("city", "the neon strip", patches=((STONE, 8, 0.14), (COBBLE, 6, 0.06)),
                      loose=((NEON_SIGN, 0.004), (VENDING, 0.003), (PYLON, 0.002), (CRATES, 0.002)),
                      plots=(0.70, ((3, P.shopblock), (1, P.plaza)))),
        "stacks": land("city", "the stacks", ground=CIRCUIT, patches=((ASPHALT, 8, 0.18),),
                       loose=((PYLON, 0.003), (CRATES, 0.003), (PLASMA, 0.002)),
                       plots=(0.70, ((3, lambda s, w, h: P.vineyard(s, w, h, SERVER_RACK)), (1, P.pad))),
                       stamps=((0.10, lambda s: P.cluster(s, (SERVER_RACK, SERVER_RACK, PYLON))),
                               (0.06, lambda s: P.pond(s, COOLANT, None, None, 1.8, 3.0)))),
        "greenbelt": land("city", "the green belt", ground=GRASS, patches=((FLOWERS, 8, 0.18), (TALL_GRASS, 9, 0.12), (DIRT, 6, 0.06)),
                          clump=(TREE, BUSH), woods=0.08, grain=7, loose=((BUSH, 0.004), (PYLON, 0.003), (STATUE, 0.001)),
                          plots=(0.45, ((2, lambda s, w, h: P.hedged(s, w, h, FLOWERS)),
                                        (2, lambda s, w, h: P.orchard_plot(s, w, h, TREE, None, BUSH)), (1, P.pad))),
                          stamps=((0.14, lambda s: P.pond(s, WATER, STONE, None, 2.2, 4.0)), (0.08, lambda s: P.copse(s, TREE, BUSH, 2.0, 3.0)))),
        "reactor": land("city", "the reactor park", ground=ASPHALT, patches=((CIRCUIT, 9, 0.22), (DIRT, 7, 0.12)),
                        clump=(ENERGY_FIELD, ENERGY_FIELD), woods=0.03, grain=5,
                        loose=((PLASMA, 0.005), (PYLON, 0.004), (OBSIDIAN, 0.002), (CRATES, 0.002)),
                        stamps=((0.34, lambda s: P.pond(s, COOLANT, None, None, 2.0, 5.0, 0.3)), (0.12, lambda s: P.ringlet(s, PYLON, PLASMA, 3, 4)),
                                (0.08, lambda s: P.wallbit(s, ENERGY_FIELD, 3, 5)))),
        "docks": land("city", "the docks", ground=STONE, patches=((ASPHALT, 9, 0.25), (COBBLE, 6, 0.08)), woods=0.16, grain=8,
                      loose=((CRATES, 0.008), (PYLON, 0.003)),
                      plots=(0.30, ((1, P.pad),)),
                      stamps=((0.12, lambda s: P.cluster(s, (CRATES, CRATES, PYLON))), (0.10, P.crash),
                              (0.06, lambda s: P.pond(s, WATER, None, None, 2.0, 3.0)))),
    },
    # The Arcanum's (plans/mmo-bigger-world-zone-arcanum.md): a shattered disc of five shards and its hub. The rune fields
    # round the town and over the north shard, violet grass with its motes of light in drifts, standing stones in long
    # alignments over it and rune stones lit among them; the library's ruins, flagstones blown with pages through the
    # grass, colonnades and lengths of wall, shelves of books fallen and standing; the crystal gardens, the Colony's
    # crystal grown in clumps and in beds, pools of aether; the alembic marsh, wet ground and pools, the alchemists'
    # glassware and the Hollow's cauldrons lit among the reeds; the observatory heights, gravel and paving, crags, the
    # brass of the stargazers and courts of the Aerie's star paving. (No green drifts on the gloam: tall grass, moss and
    # flowers are grass with something on it, and each would be another ground with an inked edge round every drift.)
    "arcane": {
        "library": land("arcane", "the library's ruins", ground=STONE, patches=((PAGES, 9, 0.30), (GLOAM, 10, 0.32), (GRAVEL, 7, 0.06)),
                        clump=(WALL, WALL), woods=0.05, grain=6,
                        loose=((BOOKSHELF, 0.006), (RUINS, 0.004), (COLUMN, 0.003), (URN, 0.002), (STATUE, 0.001)),
                        plots=(0.45, ((2, lambda s, w, h: P.colonnade(s, w, h, COLUMN, BOOKSHELF, PAGES, URN)),
                                      (1, lambda s, w, h: P.colonnade(s, w, h, COLUMN, RUINS, STONE, STATUE)))),
                        stamps=((0.20, lambda s: P.wallbit(s, WALL, 3, 6, BOOKSHELF)), (0.10, lambda s: P.cluster(s, (BOOKSHELF, BOOKSHELF, RUINS))))),
        "runes": land("arcane", "the rune fields", patches=((GLIMMER, 11, 0.40), (STONE, 7, 0.08)), woods=0.03, grain=9,
                      loose=((STANDING_STONE, 0.003), (RUNE_STONE, 0.0015), (BUSH, 0.002), (ROCK, 0.002)),
                      plots=(0.55, ((3, lambda s, w, h: P.orchard_plot(s, w, h, STANDING_STONE, GLIMMER, RUNE_STONE)),
                                    (1, lambda s, w, h: P.hedged(s, w, h, GLIMMER, STANDING_STONE)))),
                      stamps=((0.14, lambda s: P.ringlet(s, STANDING_STONE, RUNE_STONE, 3, 5)), (0.06, lambda s: P.outcrop(s, MOUNTAIN, 1.6, 2.8)))),
        "crystals": land("arcane", "the crystal gardens", patches=((GLIMMER, 9, 0.45), (STONE, 6, 0.06)), clump=(CRYSTAL, BUSH),
                         woods=0.18, grain=7, loose=((CRYSTAL, 0.008), (BUSH, 0.003)),
                         plots=(0.40, ((2, lambda s, w, h: P.orchard_plot(s, w, h, CRYSTAL, GLIMMER, BUSH)),
                                       (1, lambda s, w, h: P.hedged(s, w, h, GLIMMER, BUSH)))),
                         stamps=((0.16, lambda s: P.copse(s, CRYSTAL, BUSH, 2.0, 3.0)), (0.10, lambda s: P.pond(s, AETHER, STONE, CRYSTAL, 2.0, 3.4)),
                                 (0.08, lambda s: P.ringlet(s, CRYSTAL, RUNE_STONE, 3, 4)))),
        "marsh": land("arcane", "the alembic marsh", ground=MARSH, patches=((GLOAM, 9, 0.30), (DIRT, 7, 0.12)), clump=(DEAD_TREE, BUSH),
                      woods=0.08, grain=8, loose=((REEDS, 0.008), (ALEMBIC, 0.003), (CAULDRON, 0.0015), (STUMP, 0.003)),
                      stamps=((0.44, lambda s: P.pond(s, WATER, None, REEDS, 2.0, 4.6, 0.35)),
                              (0.12, lambda s: P.cluster(s, (ALEMBIC, CAULDRON, CRATES))), (0.06, lambda s: P.pond(s, AETHER, None, ALEMBIC, 1.8, 3.0, 0.3)))),
        "heights": land("arcane", "the observatory heights", ground=GRAVEL, patches=((STONE, 9, 0.30), (GLOAM, 8, 0.22)),
                        clump=(MOUNTAIN, MOUNTAIN), woods=0.14, grain=10, loose=((ROCK, 0.006), (TELESCOPE, 0.004), (RUNE_STONE, 0.001)),
                        plots=(0.25, ((1, lambda s, w, h: P.colonnade(s, w, h, COLUMN, TELESCOPE, STAR_PAVING, STATUE)),)),
                        stamps=((0.16, lambda s: P.outcrop(s, MOUNTAIN, 1.8, 3.4)), (0.12, lambda s: P.ringlet(s, TELESCOPE, None, 3, 4)))),
    },
    # The Carnival's (plans/mmo-bigger-world-zone-carnival.md): a horseshoe of seaside downs round a bay. The midway down
    # its back round the town, the path strewn with sawdust between rows of game booths, turf trodden through it; the big
    # top grounds in its north-west, turf and trodden earth, tents and wagons in camps, a wood; the hall of mirrors'
    # gardens out along the north arm, lawns behind clipped hedges, paving, mirrors in gilt frames, statues, a maze of
    # hedges (its ridges); the ghost train's yards along the south arm, gravel and bare earth, the ghost train's cars in
    # sidings and loose, its sheds, dead trees; and the pier out into the bay from the town, boards over the water, booths
    # along it. (No grass drifts on the turf: tall grass and flowers are grass with something on it, each another ground
    # with an inked edge round every drift)
    "fair": {
        "midway": land("fair", "the midway", ground=SAWDUST, patches=((TURF, 10, 0.34), (COBBLE, 7, 0.06)), woods=0.02, grain=8,
                       loose=((BOOTH, 0.004), (FESTOON, 0.002), (CRATES, 0.002), (BANNER, 0.001)),
                       plots=(0.55, ((3, lambda s, w, h: P.vineyard(s, w, h, BOOTH, SAWDUST, edge=2)),
                                     (1, lambda s, w, h: P.orchard_plot(s, w, h, FESTOON, SAWDUST, BOOTH)))),
                       stamps=((0.16, lambda s: P.cluster(s, (BOOTH, BOOTH, CRATES))), (0.08, lambda s: P.ringlet(s, FESTOON, BOOTH, 3, 4)))),
        "bigtop": land("fair", "the big top grounds", patches=((DIRT, 9, 0.22), (SAWDUST, 7, 0.10)), woods=0.07, grain=11,
                       loose=((TENT, 0.003), (WAGON, 0.003), (HAYSTACK, 0.002), (BUSH, 0.002)),
                       plots=(0.30, ((2, lambda s, w, h: P.paddock(s, w, h, TURF, inset=2)), (1, lambda s, w, h: P.orchard_plot(s, w, h, TENT, DIRT, WAGON)))),
                       stamps=((0.16, lambda s: P.cluster(s, (TENT, TENT, WAGON))), (0.10, lambda s: P.ringlet(s, WAGON, CAMPFIRE, 3, 4)),
                               (0.06, lambda s: P.copse(s, TREE, BUSH, 2.2, 3.4)))),
        "mirrors": land("fair", "the hall of mirrors' gardens", patches=((STONE, 9, 0.26), (COBBLE, 6, 0.06)), clump=(BUSH, BUSH),
                        woods=0.08, grain=7, loose=((MIRROR, 0.004), (BUSH, 0.003), (STATUE, 0.001)),
                        plots=(0.55, ((2, lambda s, w, h: P.vineyard(s, w, h, BUSH, TURF, edge=2)), (2, lambda s, w, h: P.hedged(s, w, h, STONE, BUSH)),
                                      (1, lambda s, w, h: P.orchard_plot(s, w, h, MIRROR, STONE, STATUE)))),
                        stamps=((0.14, lambda s: P.ringlet(s, MIRROR, STATUE, 3, 4)), (0.08, lambda s: P.pond(s, WATER, STONE, BUSH, 2.0, 3.4)))),
        "yards": land("fair", "the ghost train's yards", ground=GRAVEL, patches=((DIRT, 9, 0.30), (TURF, 10, 0.30),
                                                                                (DEAD_GRASS, 8, 0.16)),
                      clump=(DEAD_TREE, BUSH), woods=0.07, grain=8,
                      loose=((GHOST_CAR, 0.004), (CRATES, 0.002), (DEAD_TREE, 0.002), (LANTERN, 0.001)),
                      plots=(0.35, ((2, lambda s, w, h: P.vineyard(s, w, h, GHOST_CAR, GRAVEL, edge=2)),)),
                      stamps=((0.14, lambda s: P.cluster(s, (GHOST_CAR, CRATES, LANTERN))), (0.10, lambda s: P.wallbit(s, WALL, 3, 6, CRATES)),
                              (0.10, lambda s: P.pond(s, WATER, None, DEAD_TREE, 2.0, 3.6, 0.3)))),
        "pier": land("fair", "the pier", ground=BOARDS, coast=BOARDS, road=BOARDS, woods=0.0,
                     loose=((BOOTH, 0.004), (FESTOON, 0.002), (CRATES, 0.002)),
                     plots=(0.40, ((1, lambda s, w, h: P.vineyard(s, w, h, BOOTH, BOARDS, edge=2)),)),
                     stamps=((0.16, lambda s: P.cluster(s, (BOOTH, CRATES, FESTOON))),)),
    },
    # The Ironpeaks' (plans/mmo-bigger-world-zone-ironpeaks.md): mountains that are worked, three terraces under a cold
    # overcast. The quarry on the middle terrace, bare earth and pale bedrock, stacks of cut stone and derricks in rows,
    # crags of the mountain cut into, pits of water; the forge vale round the town on the lowest terrace, cobbles and slag lit
    # by forges, anvils and forges in the smiths' yards, a sluice of lava; the slag heaps west of it, clinker and bare earth,
    # rusted scrap in heaps, quench pools; the pine steeps on the middle terrace by the Shogunate's border, needles under dark
    # firs and grey crags; the giants' causeway on the highest, the basalt columns' tops for its floor and stands of basalt.
    # (No gravel, moss, petals or snow anywhere: those are the Shogunate's by their border, WorldMapsTest's blend. Floored
    # rows stand two cells in from their plot's edges, `edge=2`, or their lanes are filled as too tight: 9b's finding)
    "iron": {
        "quarry": land("iron", "the quarry", ground=DIRT, patches=((STONE, 10, 0.34), (CRACKED_EARTH, 7, 0.10)),
                       clump=(MOUNTAIN, MOUNTAIN), woods=0.06, grain=9, loose=((DERRICK, 0.004), (CRATES, 0.002), (ROCK, 0.004)),
                       plots=(0.45, ((3, lambda s, w, h: P.vineyard(s, w, h, DERRICK, STONE, edge=2)), (1, P.pad))),
                       stamps=((0.14, lambda s: P.outcrop(s, MOUNTAIN, 1.8, 3.4)), (0.12, lambda s: P.pond(s, WATER, STONE, None, 2.0, 3.6)),
                               (0.10, lambda s: P.cluster(s, (DERRICK, DERRICK, CRATES))))),
        "forge": land("iron", "the forge vale", ground=COBBLE, patches=((SLAG, 9, 0.32), (DIRT, 7, 0.08)), woods=0.02, grain=7,
                      loose=((FORGE, 0.003), (ANVIL, 0.004), (CRATES, 0.002)),
                      plots=(0.40, ((2, lambda s, w, h: P.orchard_plot(s, w, h, ANVIL, COBBLE, FORGE)),
                                    (1, lambda s, w, h: P.vineyard(s, w, h, ANVIL, SLAG, edge=2)))),
                      stamps=((0.16, lambda s: P.cluster(s, (FORGE, ANVIL, CRATES))), (0.10, lambda s: P.wallbit(s, WALL, 3, 6, FORGE)),
                              (0.06, lambda s: P.pond(s, LAVA, STONE, None, 1.8, 3.0)))),
        "slag": land("iron", "the slag heaps", ground=SLAG, patches=((DIRT, 9, 0.18), (CRACKED_EARTH, 7, 0.08)), clump=(SCRAP, ROCK),
                     woods=0.05, grain=7, loose=((SCRAP, 0.006), (ROCK, 0.004), (DEAD_TREE, 0.002)),
                     stamps=((0.18, lambda s: P.pond(s, WATER, None, SCRAP, 2.0, 3.8, 0.3)), (0.14, lambda s: P.cluster(s, (SCRAP, SCRAP, ROCK))),
                             (0.10, lambda s: P.outcrop(s, MOUNTAIN, 1.8, 3.2)))),
        "steeps": land("iron", "the pine steeps", patches=((NEEDLES, 10, 0.40), (STONE, 7, 0.08)), clump=(FIR, FIR), woods=0.24, grain=14,
                       loose=((STUMP, 0.004), (ROCK, 0.003), (BUSH, 0.003)),
                       stamps=((0.14, lambda s: P.outcrop(s, MOUNTAIN, 1.8, 3.4)), (0.10, lambda s: P.copse(s, FIR, BUSH, 2.0, 3.0)),
                               (0.06, lambda s: P.pond(s, WATER, STONE, REEDS, 2.0, 3.4)))),
        "causeway": land("iron", "the giants' causeway", ground=HEXSTONE, patches=((GRASS, 9, 0.28), (DIRT, 7, 0.08)),
                         clump=(BASALT, BASALT), woods=0.10, grain=8, loose=((ROCK, 0.004), (STANDING_STONE, 0.002)),
                         stamps=((0.18, lambda s: P.outcrop(s, BASALT, 1.8, 3.6)), (0.10, lambda s: P.ringlet(s, STANDING_STONE, None, 3, 4)))),
    },
    # The Reef's (plans/mmo-bigger-world-zone-reef.md): the sea's floor at the lowest tide there ever was, a starfish of five
    # arms of dry seabed round a drowned city, trenches of deep water between them. The drowned city in the middle and down
    # the south-west arm, its streets' mosaics under the sand, columns and statues standing and fallen, walls of its marble;
    # the coral forest along the west arm to the Arcanum's border, branching coral for trees on pink grit; the kelp woods
    # along the east arm, tall weed standing in woods on drifts of stranded wrack; the tide flats down the south-south-east
    # arm, wet sand and mud with shells and pools everywhere (the Archipelago's own grounds: neither neighbour's), boardwalks
    # for its roads; the wreck field up the north arm to the Carnival's gate, hulls, anchors, cannon and burst chests on dark
    # silt. (None of the Carnival's turf or sawdust nor the Arcanum's gloam or glimmer: WorldMapsTest's blend. Floored rows
    # stand two cells in from their plot's edges, `edge=2`: 9b's finding)
    "reef": {
        "city": land("reef", "the drowned city", patches=((MOSAIC, 9, 0.34), (STONE, 7, 0.08), (CORAL_SAND, 8, 0.10)),
                     clump=(WALL, WALL), woods=0.05, grain=6,
                     loose=((COLUMN, 0.004), (RUINS, 0.004), (STATUE, 0.0015), (CORAL, 0.002)),
                     plots=(0.45, ((2, lambda s, w, h: P.colonnade(s, w, h, COLUMN, RUINS, MOSAIC, STATUE)),
                                   (1, lambda s, w, h: P.colonnade(s, w, h, COLUMN, CORAL, STONE, URN)))),
                     stamps=((0.20, lambda s: P.wallbit(s, WALL, 3, 6, COLUMN)), (0.10, lambda s: P.cluster(s, (STATUE, COLUMN, RUINS))))),
        "coral": land("reef", "the coral forest", patches=((CORAL_SAND, 10, 0.42), (WRACK, 8, 0.06)), clump=(CORAL_TREE, CORAL),
                      woods=0.22, grain=12, loose=((CORAL, 0.005), (ROCK, 0.003), (CORAL_TREE, 0.002)),
                      stamps=((0.14, lambda s: P.copse(s, CORAL_TREE, CORAL, 2.0, 3.2)),
                              (0.10, lambda s: P.pond(s, WATER, None, CORAL, 2.0, 3.6, 0.35)),
                              (0.08, lambda s: P.ringlet(s, CORAL, SHELL_LAMP, 3, 4)))),
        "kelp": land("reef", "the kelp woods", patches=((WRACK, 9, 0.40), (CORAL_SAND, 7, 0.05)), clump=(KELP, KELP),
                     woods=0.22, grain=13, loose=((KELP, 0.005), (ROCK, 0.003), (CORAL, 0.002)),
                     stamps=((0.14, lambda s: P.copse(s, KELP, ROCK, 2.0, 3.0)),
                             (0.12, lambda s: P.pond(s, WATER, None, KELP, 2.0, 3.8, 0.35)),
                             (0.06, lambda s: P.outcrop(s, MOUNTAIN, 1.6, 2.8)))),
        "flats": land("reef", "the tide flats", ground=SAND, patches=((SEABED, 11, 0.24), (MARSH, 9, 0.18), (SHELLS, 7, 0.26)),
                      woods=0.02, road=PLANKS, loose=((ROCK, 0.003), (CORAL, 0.003), (REEDS, 0.002)),
                      stamps=((0.50, lambda s: P.pond(s, WATER, None, ROCK, 2.6, 6.0, 0.3)),
                              (0.10, lambda s: P.pond(s, WATER, None, CORAL, 2.0, 3.6, 0.35)))),
        "wrecks": land("reef", "the wreck field", patches=((DIRT, 9, 0.24), (WRACK, 8, 0.20)), clump=(ROCK, ROCK),
                       woods=0.03, grain=8, loose=((WRECK, 0.005), (ROCK, 0.003), (CRATES, 0.002)),
                       stamps=((0.16, lambda s: P.cluster(s, (WRECK, WRECK, CRATES))),
                               (0.10, lambda s: P.pond(s, WATER, None, WRECK, 2.0, 3.8, 0.3)),
                               (0.06, lambda s: P.outcrop(s, MOUNTAIN, 1.6, 2.8)))),
    },
}

# What lives in each land (design/mmo.md, *Mobs*): the mob by the name the game knows it by
# (common/model/roster/Mobs.scala, a CharacterId's name) and how many to a camp, two or three of the
# ones that lumber and four or five of the ones that run. A land's camps hold its own (place_camps),
# so a zone's five sub-areas are fought five ways. The first named in each biome is the zone's first
# mob, which its quest is for (REGIONS' `mob`): it lives in one of the zone's larger lands, so there
# are as many of it standing at once as its quest asks for (WorldMapsTest).
MOBS = {
    "meadow": dict(downs=("WildBoar", 5), oldwood=("Stag", 4), mire=("GiantToad", 3), glades=("Sporeling", 5),
                   lakes=("SnappingTurtle", 2)),
    "farm": dict(orchards=("GiantRat", 5), fields=("Scarecrow", 3), pasture=("Goose", 5), woodlot=("Badger", 4), heath=("Ogre", 2)),
    "snow": dict(taiga=("Yeti", 3), icefield=("Penguin", 5), crags=("CragRam", 4), snowfield=("Snowman", 3),
                 springs=("SnowMonkey", 4)),
    "beach": dict(strand=("ReefCrab", 3), jungle=("Panther", 4), tideflats=("Mudskipper", 5), grassdunes=("MonitorLizard", 3),
                  coves=("BullSeal", 2)),
    "grave": dict(cypresses=("Shambler", 3), deadwood=("GiantBat", 5), barrows=("Skeleton", 4), fen=("Wisp", 4),
                  ruins=("Gargoyle", 2)),
    "badlands": dict(salvage=("ScrapDrone", 4), dustplain=("Dustworm", 2), canyons=("DrillBot", 3), scrub=("ScrubStalker", 4),
                     crystals=("Shardling", 4)),
    "ash": dict(basalt=("MagmaBrute", 3), burnt=("AshHound", 4), lavafield=("Salamander", 4), ashdunes=("CinderImp", 5),
                glass=("Glasshorn", 2)),
    "desert": dict(sandsea=("Jackal", 5), mesas=("Saguaro", 3), oases=("Hippo", 2), boneyard=("Vulture", 4),
                   ruinfield=("Scarab", 5)),
    "olive": dict(groves=("MarbleColossus", 2), hills=("BronzeBull", 2), meadows=("GiantBee", 5), ruins=("StymphalianBird", 4),
                  terraces=("Satyr", 4)),
    "autumn": dict(moors=("Werewolf", 4), fields=("LanternJack", 3), russet=("CarrionCrow", 5), manor=("HauntedArmour", 2),
                   briars=("Mandrake", 4)),
    "jungle": dict(mangroves=("Caiman", 3), glades=("DartFrog", 4), canopy=("GiantSloth", 2), bog=("Bloodfly", 5),
                   temple=("ArmyAnt", 5)),
    # (the Orreries three to a camp, not two: the star court has room for three camps, the town's rim keeping them
    # off all but the causeway's far end, and two a camp would be six, the least a quest for one may ask)
    "peaks": dict(meadows=("CloudSheep", 5), steps=("Squall", 4), eyries=("RocHatchling", 3), stormfields=("Thunderling", 4),
                  court=("Orrery", 3)),
    # (the Karakasa five to a camp, not four: the Metropolis's road south through the groves left them room for three camps,
    # and a quest for one that runs asks for fifteen at the least)
    "blossom": dict(paddies=("Kappa", 3), groves=("Karakasa", 5), bamboo=("Tanuki", 5), shrines=("Kitsune", 4), springs=("Oni", 2)),
    "city": dict(stacks=("Bitmite", 5), strip=("Adbot", 4), greenbelt=("Mowbot", 4), reactor=("CoolantOoze", 3), docks=("Crusher", 2)),
    "arcane": dict(library=("LivingTome", 5), runes=("Runeguard", 2), crystals=("Familiar", 4), marsh=("Homunculus", 4),
                   heights=("ArcaneSentry", 3)),
    "fair": dict(mirrors=("CarouselHorse", 4), midway=("ClockworkMonkey", 5), bigtop=("Strongman", 2), yards=("JackInTheBox", 3),
                 pier=("Fluff", 4)),
    "iron": dict(quarry=("KoboldMiner", 5), forge=("RunawayCart", 4), slag=("RustWasp", 5), steeps=("CaveBear", 2),
                 causeway=("RockTroll", 2)),
    "reef": dict(coral=("Moray", 5), kelp=("SeaUrchin", 5), city=("Pufferfish", 4), wrecks=("Anglerfish", 2),
                 flats=("GiantClam", 2)),
}

for _biome, _kit in LANDS.items():
    assert set(MOBS[_biome]) == set(_kit), f"{_biome}: a mob for each of its lands, and no other"
    for _key, _land in _kit.items():
        _land["key"] = _key
        _land["mob"] = MOBS[_biome][_key]
for _spec in REGIONS:
    assert _spec["mob"] == next(iter(MOBS[_spec["biome"]].values())), f"{_spec['key']}: its first mob heads its biome's"

# Who gives each zone's quests, by the name the game knows them by (common/model NpcDef's key), one for
# each of its lands' mobs (QuestDef says which mob each asks for), and where each stands (place_npcs;
# design/mmo.md, *Quests*): "town", in its region, the first straight in front of the middle and the next
# beside them; or one of the zone's lands, beside a road or a trail where it runs through that land, which
# is the land whose mob they ask for (WorldMapsTest holds the maps to it). The first asks for the zone's
# first mob, as before there were more; the second for what lives in the land round the town; the third,
# in the town too, is its traveller, a long way from home, who asks to be taken there (design/mmo.md,
# *Escorts*), and stands where they are picked up
GIVERS = {
    "tundra": (("bjorn", "town"), ("ingrid", "town"), ("merriweather", "town"), ("olaf", "icefield"), ("sigrun", "crags"),
               ("yuki", "springs")),
    "wildwood": (("rowan", "town"), ("briony", "town"), ("rime", "town"), ("corwin", "oldwood"), ("pike", "lakes"),
                 ("morwen", "mire")),
    "archipelago": (("marlo", "town"), ("tobias", "town"), ("oakheart", "town"), ("quill", "jungle"), ("jan", "coves"),
                    ("pip", "tideflats")),
    "necropolis": (("mort", "town"), ("anselm", "town"), ("brand", "town"), ("hester", "deadwood"), ("elspeth", "fen"),
                   ("roland", "ruins")),
    "citadel": (("aldric", "town"), ("hollis", "town"), ("nessa", "town"), ("elsie", "pasture"), ("edric", "heath"),
                ("hew", "woodlot")),
    "colony": (("kessa", "town"), ("okoro", "town"), ("marina", "town"), ("tamsin", "canyons"), ("rook", "scrub"),
               ("lin", "crystals")),
    "cinderlands": (("varga", "town"), ("drogan", "town"), ("akhet", "town"), ("sabine", "glass"), ("pyrrha", "lavafield"),
                    ("zoltan", "ashdunes")),
    "dunes": (("zahir", "town"), ("nefret", "town"), ("asterion", "town"), ("wiley", "mesas"), ("azhar", "oases"),
              ("sekhem", "boneyard")),
    "acropolis": (("thalia", "town"), ("melissa", "town"), ("unitseven", "town"), ("theron", "hills"), ("pholus", "ruins"),
                  ("dione", "terraces")),
    # the zones added since the nine: the west column's travellers are a ring of their own (Hue home to the
    # Tangle, Skye home to the Aerie, Lady Vesper home to the Hollow), written together with the Aerie, its last
    "hollow": (("grimm", "town"), ("barnaby", "town"), ("hue", "town"), ("wren", "russet"), ("graves", "manor"),
               ("hazel", "briars")),
    "tangle": (("elders", "town"), ("orchid", "town"), ("skye", "town"), ("bodo", "canopy"), ("fenwick", "bog"),
               ("sura", "temple")),
    "aerie": (("altair", "town"), ("celeste", "town"), ("vesper", "town"), ("aella", "eyries"), ("gale", "steps"),
              ("fulmar", "stormfields")),
    # ...and the east column's another (Meridian home to the Metropolis, Kodama home to the Shogunate), written together
    # with the Metropolis, its last
    "shogunate": (("daichi", "town"), ("hana", "town"), ("meridian", "town"), ("kuma", "bamboo"), ("suzaku", "shrines"),
                  ("shiro", "springs")),
    "metropolis": (("volta", "town"), ("dax", "town"), ("kodama", "town"), ("juniper", "greenbelt"), ("flux", "reactor"),
                   ("sal", "docks")),
    # ...and since the world was four times as wide (plans/mmo-bigger-world-8-zones.md): the Arcanum's ring of travellers is
    # the Reef's (Wobble waits in the Collegium to go home to the Reef, Magister Proteus in Low Water to go home to the
    # Arcanum), written with the Reef, which closed it, the last
    "arcanum": (("vellum", "town"), ("ogham", "town"), ("wobble", "town"), ("hex", "crystals"), ("phial", "marsh"),
                ("azimuth", "heights")),
    # ...and the Carnival's, whose ring of travellers is the Ironpeaks' (Old Ingot waits in the Ringside to go home to the
    # Ironpeaks, Rosin in Anvilgate to go home to the Carnival), written with the Ironpeaks, which closed it
    "carnival": (("calliope", "town"), ("bellamy", "town"), ("ingot", "town"), ("ottokar", "bigtop"), ("mortimer", "yards"),
                 ("floss", "pier")),
    "ironpeaks": (("hulda", "town"), ("gunnar", "town"), ("rosin", "town"), ("mags", "slag"), ("sigge", "steeps"),
                  ("cairn", "causeway")),
    "reef": (("brine", "town"), ("gorgo", "town"), ("proteus", "town"), ("marram", "kelp"), ("fathom", "wrecks"),
             ("mudge", "flats")),
}

for _key, _givers in GIVERS.items():
    assert _givers[0][1] == "town", f"{_key}: its first giver stands in its town"
    for (_who, _where) in _givers:
        assert _where == "town" or _where in LANDS[BY_KEY[_key]["biome"]], f"{_key}: {_who} stands in {_where}, no land of its"
assert sorted(GIVERS) == sorted(BY_KEY), "givers in every zone"

# How each zone is laid out, by hand: every one a shape of its own, with its region somewhere in it
# (design/mmo.md, *The world*). All of it in the cells of the zone's block, from the block's corner
# (x east, y south, 0 to BLOCK: the sea round the world lies beyond, at the world's edge).
#
#   city     the middle of its region
#   ways     the sides of its region there is a way in on (cut_gates), for a road or a trail to leave by
#   lobes    its ground, and which of its lands each part of it is: (land, x, y, r), a round of it,
#            (land, x1, y1, x2, y2, r), a length of it that wide either side of a line, or ("rect", land,
#            x1, y1, x2, y2), a rectangle of it (how deep a cell is in it, how far from its nearest side). The
#            zone's ground is all of them together, its outline wandering (LAND_WARP, COAST_ROUGH); where two
#            overlap, a cell is the land of whichever it is deeper in. A land is a sub-area of the zone:
#            several lobes may be one land, and the zone's camps say which they stand in.
#   straight a zone whose outline and lines between its lands are straight (the Metropolis's blocks): none of
#            them wanders or is rough, two lands meet on a line, its strand is a quay three cells wide, its
#            shallows as wide all along, and its roads and trails run through their points as straight
#            lengths, turning corners (its passes still wind, and its wilds still turn into the next zone's)
#   barrier  what whatever is not its ground is: "range" (what closes its biome in, a land's `wall`:
#            mountains, forest, mesas) or "sea"
#   seas     where that is the sea all the same, in a zone closed in by ranges: shapes as a lobe's
#   sea      what its sea is: (the tile by the land, the tile beyond), (WATER, DEEP) unless it says so (the
#            Aerie's is cloud): its seas, its share of the sea round the world and its margin are laid in it
#   lakes    water (or lava) cut out of its ground: (tile, x, y, r) or (tile, x1, y1, x2, y2, r)
#   ridges   the range standing in its ground: shapes as a lobe's, each a mass of what closes its biome in (a
#            wood in the fields, a mesa in the sand sea, a stand of crags), walked round and shot round; a
#            way drawn across one has its cut through it, as through any range (lay_shape)
#   roads    seven wide, each through its points: ("city", side) is where the way in on that side of
#            its region comes out, ("gate", side) the mouth of the pass to its gate on that side
#   trails   five wide, the same; a place stands at the far end of each (place_wilds)
#   rivers   as roads, with ("city", degrees, cells out from its rim) for a point told from the region
#
# A way over water is a bridge and a way through a range a cut (lay_shape), so a road may be drawn
# across anything.
ZONES = {
    # A hook of land round a frozen bay: the ice out in it walked on, the sea north and west of the bay; south of
    # it the crags run on west to the pass to the Aerie's gate
    "tundra": dict(
        city=(450, 440), ways=("east", "south", "west"), barrier="range",
        lobes=(("snowfield", 450, 440, 195), ("taiga", 590, 110, 615, 290, 95), ("taiga", 620, 580, 80),
               ("springs", 380, 120, 110), ("icefield", 190, 260, 155), ("icefield", 80, 120, 80),
               ("crags", 110, 520, 260, 610, 100)),
        seas=((0, 0, 720, 0, 85), (0, 0, 0, 400, 85), (150, 150, 250)),
        # leads of open water in the bay's ice, and stands of pine and crag out on the snowfields
        lakes=((WATER, 118, 262, 140, 300, 13), (WATER, 262, 205, 15), (WATER, 62, 185, 13)),
        ridges=((345, 492, 24), (566, 332, 20), (330, 300, 18)),
        roads=((("city", "east"), ("gate", "east")), (("city", "south"), (385, 598), ("gate", "south")),
               ((385, 598), (280, 560), (170, 560), ("gate", "west"))),
        trails=((("city", "west"), (270, 410), (200, 300), (150, 200), (90, 120)),
                ((600, 385), (642, 290), (652, 170), (612, 68), (540, 52)),     # up the taiga's east side
                ((642, 290), (560, 200), (470, 140), (380, 110), (340, 62), (392, 30)),    # ...and across it to the hot springs
                ((204, 306), (226, 292), (240, 280)),        # a spur out onto the bay's ice, to the Frozen Leviathan
                ((206, 560), (202, 552), (198, 546)),        # ...and one up from the west road into the crags, to the Frostfall
                ((400, 422), (385, 330), (372, 240), (380, 110)),               # north from the town's west trail to the springs
                ((200, 300), (112, 335), (62, 262), (90, 120)),                 # round the bay's ice, west...
                ((150, 200), (248, 150), (305, 228), (300, 335), (270, 410)),   # ...and east
                ((532, 416), (588, 500), (632, 578), (602, 650), (545, 628)),   # south-east from the east road into the far taiga
                ((512, 424), (492, 330), (476, 245)),                           # ...and north from it up the snowfields to the river
                ((240, 560), (185, 468), (100, 452), (58, 505)),                # up over the crags
                ((150, 562), (140, 640), (205, 682))),                          # ...and down their south side
        wonders=(("frozen_leviathan", 241.25, 268), ("frostfall", 197.5, 535.75)),
        rivers=(dict(way=((690, 60), (610, 210), (520, 280), (400, 270), (300, 150), (290, 60)), tile=ICE, walked=True),)),
    # A ring of country round a great lake, the sea to the north
    "wildwood": dict(
        city=(230, 480), ways=("west", "south", "east", "north"), barrier="range",
        lobes=(("glades", 230, 480, 190), ("downs", 130, 240, 150), ("lakes", 410, 290, 190), ("lakes", 380, 90, 560, 100, 95),
               ("mire", 640, 250, 105), ("oldwood", 570, 520, 150), ("oldwood", 430, 610, 80)),
        seas=((0, 0, 720, 0, 60),),
        lakes=((WATER, 410, 290, 125),),
        # knolls of forest standing in the glades
        ridges=((158, 418, 22), (318, 398, 20)),
        # the west road swings down through the glades' south-west and up the border to its gate, the south road
        # east under the lake's foot and back: each a minute and more from the town
        roads=((("city", "west"), (105, 555), ("gate", "west")), (("city", "south"), (378, 572), ("gate", "south")),
               (("city", "east"), (450, 480), ("gate", "east"))),
        trails=((("city", "north"), (250, 280), (300, 130), (440, 70), (580, 110), (662, 235), (600, 400)),
                ((250, 280), (160, 260), (85, 300), (50, 230), (90, 170), (160, 102)),    # over the downs and round them
                ((560, 455), (600, 560), (470, 620), (418, 662)),
                ((600, 560), (668, 588), (692, 520)),        # out to the old wood's east
                ((600, 560), (590, 625), (565, 668)),        # ...its south
                ((668, 588), (660, 646)),
                ((236, 545), (246, 612), (272, 668)),        # south from the town to the glades' foot
                ((246, 612), (182, 656)),
                ((580, 110), (642, 68)),                     # the lakes' north-east corner
                ((606, 168), (545, 190), (502, 216)),        # ...and down to the great lake's north-east shore
                ((604, 541), (584, 539), (563, 537)),        # a spur west into the old wood, to the Elder Oak's door
                ((152, 250), (158, 243), (164, 236))),       # ...and one up onto the downs, to the Fairy Ring
        wonders=(("elder_oak", 551, 537.75), ("fairy_ring", 170.5, 230.75)),
        rivers=(dict(way=((400, 170), (420, 100), (450, 20)), tile=WATER, reeds=True),)),
    # Islands in the sea, joined by boardwalks, off a strip of mainland along the three borders (the Shogunate's, east,
    # since 2026-11-27: a road through the coves to its gate, where a trail ended)
    "archipelago": dict(
        city=(300, 400), ways=("west", "south", "north", "east"), barrier="sea",
        # (four times as wide, an island is the size one ever was and a boardwalk as long, and there are thirty where
        # there were six: a ring of four round the town's lagoon, a wider ring beyond, and a third out to the strips of
        # mainland along the three borders, each strip a quarter as deep as the block was. The strand west and round
        # the town, the dunes north-west, the tide flats north and north-east, the coves east, the jungle south)
        lobes=(("strand", 45, 200, 45, 640, 32), ("jungle", 60, 672, 420, 675, 32), ("coves", 676, 250, 676, 600, 30),
               ("strand", 218, 408, 40), ("grassdunes", 296, 316, 40), ("strand", 384, 386, 40), ("jungle", 302, 486, 40),
               ("grassdunes", 196, 310, 44), ("grassdunes", 290, 212, 42), ("tideflats", 392, 285, 44), ("strand", 492, 372, 46),
               ("jungle", 404, 482, 44), ("jungle", 270, 585, 42), ("strand", 205, 505, 44), ("strand", 118, 410, 40),
               ("grassdunes", 120, 235, 46), ("grassdunes", 205, 150, 46), ("tideflats", 322, 115, 44), ("tideflats", 428, 125, 46),
               ("tideflats", 538, 110, 48), ("tideflats", 488, 250, 46), ("tideflats", 598, 200, 46),
               ("coves", 580, 300, 40), ("coves", 598, 398, 46), ("coves", 590, 505, 44),
               ("jungle", 420, 585, 44), ("jungle", 532, 598, 46), ("jungle", 630, 620, 44),
               ("strand", 120, 560, 44), ("jungle", 200, 610, 40)),
        # the west road goes island to island down to the strand's foot and up the mainland to its gate
        roads=((("city", "west"), (218, 408), (205, 505), (120, 560), (58, 546), ("gate", "west")),
               (("city", "south"), (302, 486), (270, 585), ("gate", "south")),
               (("city", "east"), (384, 386), (492, 372), (598, 398), ("gate", "east"))),
        trails=((("city", "north"), (296, 316), (290, 212), (205, 150)),
                ((296, 316), (196, 310), (120, 235), (50, 215)),
                ((290, 212), (322, 115), (428, 125), (538, 110), (598, 200)),
                ((296, 316), (392, 285), (488, 250), (580, 300), (598, 398)),
                ((598, 200), (580, 300)),
                ((384, 386), (404, 482), (420, 585)),
                ((420, 585), (532, 598), (630, 620), (668, 590)),
                ((598, 398), (590, 505), (532, 598)),
                ((218, 408), (118, 410)),
                ((205, 505), (200, 610), (185, 688), (125, 692), (58, 662)),
                ((50, 215), (45, 300), (45, 400)),
                ((60, 560), (48, 640)),
                ((300, 662), (400, 672)),
                ((672, 395), (676, 300), (672, 252)),
                ((672, 430), (676, 540), (668, 590)),
                ((590, 505), (572, 505), (559.5, 505))),     # a spur west across its island to the Kraken's Reach's pier
        # (the Drowned Galleon lies by the trail across the tide flats)
        wonders=(("drowned_galleon", 432, 137.5), ("krakens_reach", 547.5, 505)),
        rivers=()),
    # A long country winding from its north gate to its south, the sea to the west where its river comes
    # out, and north of that its fen running on to the pass to the Hollow's gate
    "necropolis": dict(
        city=(480, 330), ways=("north", "east", "south", "west"), barrier="range",
        lobes=(("barrows", 480, 330, 195), ("deadwood", 150, 140, 340, 110, 110), ("fen", 110, 340, 130, 560, 105),
               ("cypresses", 280, 600, 540, 590, 95), ("ruins", 270, 410, 100), ("cypresses", 630, 560, 75)),
        seas=((0, 560, 0, 720, 60),),
        # walled woods standing among the barrows
        ridges=((585, 300, 22), (430, 228, 22)),
        # the north road swings east round the barrows' head and west along the dead wood's edge to its gate, the
        # east road down through the barrows' south-east and up the border, the south road west by the broken town
        roads=((("city", "east"), (618, 452), ("gate", "east")), (("city", "north"), (545, 175), (420, 95), ("gate", "north")),
               (("city", "south"), (385, 520), ("gate", "south")), (("city", "west"), (300, 390), (190, 430), ("gate", "west"))),
        trails=(((190, 430), (120, 540), (100, 630), (160, 668)),
                ((395, 84), (330, 130), (250, 140), (140, 210), (100, 310), (42, 355), (48, 425)),
                ((398, 585), (330, 600), (220, 610)),
                ((330, 600), (300, 668)),
                ((400, 588), (470, 562), (560, 560), (640, 560)),
                ((560, 560), (586, 640), (560, 690)),
                ((618, 452), (662, 482)),
                ((412, 336), (352, 268), (335, 185), (330, 130)),        # up the barrows' west side to the dead wood
                ((140, 210), (72, 150), (60, 96), (105, 52), (150, 48)),  # the dead wood's west end
                ((250, 140), (228, 85), (212, 38)),
                ((250, 140), (205, 118), (172, 112)),         # a spur into the dead wood, to the Wyrm's Rest
                ((150, 470), (150, 420), (150, 400))),        # ...and one up the fen from its trail, to the Soul Well
        wonders=(("wyrms_rest", 158.5, 111), ("soul_well", 150, 390.5)),
        rivers=(dict(way=((700, 650), (610, 560), (520, 505), (380, 490), (250, 520), (140, 600), (40, 640)), tile=WATER, bank=DIRT, reeds=True),)),
    # The hub: the town in the middle of its fields, four valleys curling out from it like a pinwheel's arms
    "citadel": dict(
        city=(350, 375), ways=("north", "east", "south", "west"), barrier="range",
        lobes=(("fields", 350, 375, 205),
               ("orchards", 330, 150, 500, 95, 85), ("orchards", 500, 95, 630, 150, 70),
               ("pasture", 550, 390, 630, 520, 85), ("pasture", 630, 520, 580, 640, 70),
               ("heath", 370, 580, 210, 640, 85), ("heath", 210, 640, 90, 590, 70),
               ("woodlot", 150, 360, 90, 220, 85), ("woodlot", 90, 220, 140, 100, 70)),
        lakes=((WATER, 592, 615, 30),),
        # two woods in the fields, in the quarters the roads swing away from
        ridges=((520, 275, 28), (178, 468, 34), (440, 305, 22), (255, 445, 24)),
        # each road swings wide as the valleys curl, the way a pinwheel turns: north by the orchards' foot, east
        # through the pastures by the King's Game, south over the heath by the Kingsblade, west under the woodlots
        roads=((("city", "north"), (455, 215), ("gate", "north")), (("city", "east"), (570, 500), ("gate", "east")),
               (("city", "south"), (235, 545), ("gate", "south")), (("city", "west"), (170, 200), ("gate", "west"))),
        trails=(((405, 125), (500, 92), (630, 150), (668, 92)),
                ((400, 128), (310, 150), (250, 118)),
                ((575, 500), (650, 560), (642, 640), (572, 672)),
                ((462, 415), (520, 355), (562, 312)),
                ((240, 560), (200, 645), (90, 590), (58, 655)),
                ((335, 620), (400, 588), (452, 580)),
                ((170, 200), (118, 150), (140, 100), (178, 52)),
                ((250, 318), (185, 345), (130, 395), (105, 445)),
                ((185, 345), (152, 305)),
                ((98, 258), (55, 205), (34, 168))),
        wonders=(("kingsblade", 281.25, 612), ("kings_game", 590, 475)),
        rivers=(dict(way=(("city", 225, 190), ("city", 222, 112), ("city", 229, 48), ("city", 225, -2)), tile=WATER, reeds=True),
                dict(way=(("city", 45, -2), ("city", 41, 48), ("city", 50, 112), ("city", 43, 200)), tile=WATER, reeds=True))),
    # A dust plain with three canyons running east from it to the Metropolis's border, like the fingers of a hand (to
    # the sea, until 2026-11-28): the middle one's way is the road to its gate
    "colony": dict(
        city=(290, 380), ways=("north", "west", "south", "east"), barrier="range",
        # (the canyons are as wide as they were, and five where there were three: two to the crystal flats, the
        # road's to the salvage fields, two to the scrub; the plain runs out along its north and south roads)
        lobes=(("dustplain", 290, 380, 205), ("dustplain", 380, 190, 310, 60, 34), ("dustplain", 300, 580, 430, 680, 34),
               ("canyons", 390, 235, 505, 165, 32), ("canyons", 505, 165, 600, 150, 30), ("crystals", 630, 120, 88),
               ("canyons", 455, 300, 560, 265, 28), ("canyons", 560, 265, 640, 250, 26), ("canyons", 640, 250, 650, 205, 26),
               ("canyons", 470, 400, 560, 432, 30), ("canyons", 560, 432, 650, 400, 30), ("salvage", 650, 400, 75),
               ("canyons", 455, 470, 560, 520, 28), ("canyons", 560, 520, 640, 545, 26),
               ("canyons", 400, 530, 500, 610, 32), ("canyons", 500, 610, 560, 650, 30), ("scrub", 610, 630, 95),
               ("scrub", 110, 610, 95), ("salvage", 120, 150, 95)),
        # crags standing out of the plain
        ridges=((215, 305, 20), (372, 292, 18), (170, 440, 18)),
        roads=((("city", "west"), (140, 245), (104, 345), ("gate", "west")), (("city", "north"), (400, 200), ("gate", "north")),
               (("city", "south"), (200, 520), ("gate", "south")),
               (("city", "east"), (560, 432), ("gate", "east"))),
        trails=(((395, 212), (505, 165), (600, 150), (640, 95), (682, 62)),
                ((372, 382), (430, 315), (560, 265), (640, 250), (652, 200), (600, 150)),
                ((430, 404), (470, 465), (560, 520), (640, 545), (652, 602)),
                ((283, 442), (350, 500), (410, 535), (500, 610), (565, 652), (640, 682)),
                ((200, 520), (120, 560), (110, 640), (60, 662)),
                ((140, 245), (125, 172), (68, 160), (86, 92), (140, 56)),
                ((140, 245), (165, 205), (200, 180), (202, 160))),    # a spur round the Fallen Ark's mouth to its east side,
                                                                      # where its engine's nozzle points
        # (the Singing Shards stand a dozen cells off the crystal flats' trail, short of its end)
        wonders=(("fallen_ark", 192, 159.5), ("singing_shards", 605.5, 126)),
        rivers=(dict(way=((50, 220), (140, 280), (170, 380), (150, 500), (60, 560)), tile=SAND, walked=True, bridge=None),)),
    # A ring of burnt country round a caldera full of lava, the sea west (beside the caldera, where its river of
    # lava comes out) and south; north of the caldera its basalt stands run on to the pass to the Tangle's gate
    "cinderlands": dict(
        city=(470, 260), ways=("north", "east", "south", "west"), barrier="range",
        lobes=(("burnt", 470, 260, 195), ("lavafield", 250, 280, 130), ("basalt", 90, 460, 125), ("basalt", 110, 250, 90),
               ("ashdunes", 260, 650, 115), ("glass", 450, 510, 125), ("ashdunes", 610, 610, 105), ("glass", 640, 440, 70)),
        seas=((0, 380, 0, 720, 60), (0, 720, 720, 720, 60)),
        lakes=((LAVA, 265, 470, 115),),
        # spurs of the crater's wall standing in the burnt forest: the north road and the east go round one each
        ridges=((505, 128, 28), (602, 285, 24)),
        roads=((("city", "north"), (592, 118), ("gate", "north")), (("city", "east"), (600, 382), ("gate", "east")),
               (("city", "west"), (330, 300), (190, 215), ("gate", "west"))),
        trails=(((262, 258), (150, 330), (70, 470), (140, 610), (270, 650), (420, 590), (480, 470), ("city", "south")),
                ((420, 590), (520, 640), (610, 620)),
                ((600, 382), (652, 452), (662, 542), (610, 620)),        # down the glass flats' east to the far ash dunes
                ((372, 282), (340, 200), (322, 140), (382, 95)),         # the burnt forest's north-west
                ((100, 545), (45, 572)),                                 # the basalt's shore
                ((472, 332), (402, 380), (352, 402)),                    # ...and down to the caldera's rim
                ((478, 222), (450, 186), (425, 150)),                    # ...and north of the town
                ((650, 298), (622, 240), (585, 190), (590, 125)),        # ...and its east, from the east road to the north
                ((380, 607), (373, 586), (367, 569), (364, 563))),       # a spur up to the Titan's Forge's causeway, on the caldera's shore
        # (the Phoenix Roost stands fifteen cells off the ring trail where it runs down the west of the caldera)
        wonders=(("titans_forge", 356.5, 554), ("phoenix_roost", 85.5, 482.5)),
        rivers=(dict(way=((205, 540), (130, 625), (60, 690)), tile=LAVA, bank=ASH),)),
    # The lost city in the north-east, the mesas west of it, the sand sea running down to the coast
    "dunes": dict(
        city=(470, 300), ways=("north", "east", "south", "west"), barrier="range",
        lobes=(("ruinfield", 470, 300, 200), ("mesas", 110, 250, 320, 270, 95), ("sandsea", 230, 510, 195),
               ("oases", 590, 570, 130), ("boneyard", 130, 95, 100)),
        seas=((0, 720, 720, 720, 60),),
        # mesas standing alone: two out in the sand sea, two among the lost city's fields
        ridges=((150, 420, 26), (300, 622, 24), (522, 402, 22), (398, 402, 20)),
        # the north road swings east round the lost city's head, the east road up to the wadi and down it to its gate
        roads=((("city", "north"), (560, 150), ("gate", "north")), (("city", "west"), (300, 330), ("gate", "west")),
               (("city", "east"), (625, 255), ("gate", "east"))),
        trails=((("city", "south"), (450, 480), (540, 570), (620, 600), (695, 585)),
                ((450, 480), (330, 520), (200, 520), (100, 610)),
                ((540, 570), (525, 640), (565, 692)),                    # the oases' south
                ((200, 262), (150, 180), (120, 95), (170, 45)),
                ((120, 95), (62, 70)),
                ((200, 520), (105, 462), (70, 378), (110, 290)),         # up the sand sea's west to the mesas' road
                ((205, 522), (210, 612), (255, 690)),                    # down its middle to the shore
                ((545, 572), (575, 480), (592, 392), (622, 300)),        # up the wadi from the oases to the east road
                ((330, 520), (320, 610), (362, 672)),                    # ...and down to its shore
                ((402, 304), (360, 220), (335, 160), (412, 100)),        # the lost city's north-west
                ((250, 513), (250, 496), (250, 480)),        # a spur up from the sand sea's trail, to the Sun Pyramid's avenue
                ((312, 326), (302, 290), (292, 252))),       # ...and one up from the west road into the mesas, to the Sky Arch
        wonders=(("sun_pyramid", 250, 467.5), ("sky_arch", 285.25, 244)),
        rivers=(dict(way=((640, 215), (652, 300), (650, 360), (560, 460), (478, 558)), tile=CRACKED_EARTH, walked=True, bridge=None),)),
    # A headland in the sea: the temple city on its height, capes and terraces below; its east coast a border since the
    # Arcanum (2026-12-12, plans/mmo-bigger-world-zone-arcanum.md), a road east from the town to its gate
    "acropolis": dict(
        city=(420, 290), ways=("north", "west", "south", "east"), barrier="range",
        lobes=(("meadows", 420, 290, 205), ("groves", 110, 330, 150, 570, 110), ("hills", 620, 130, 105), ("hills", 650, 330, 65),
               ("ruins", 520, 520, 650, 640, 85), ("terraces", 320, 610, 115)),
        seas=((0, 720, 720, 720, 60),),
        # bluffs standing in the meadows below the city
        ridges=((502, 382, 22), (340, 362, 18), (318, 472, 22)),
        # (the north road swings west through the meadows' head and back to its gate: a minute and more from the town)
        roads=((("city", "north"), (322, 150), ("gate", "north")), (("city", "west"), (200, 400), ("gate", "west")),
               (("city", "east"), (590, 385), ("gate", "east"))),
        trails=((("city", "south"), (400, 520), (320, 610)),
                ((400, 520), (520, 520), (650, 640)),
                (("city", "east"), (610, 260), (620, 130), (672, 72)),
                ((200, 400), (130, 540), (100, 622), (172, 662)),
                ((205, 398), (190, 310), (110, 255), (62, 330)),         # up through the groves' north
                ((548, 272), (602, 352), (586, 432), (532, 512)),        # down the east coast from the hills' trail to the fallen temples
                ((602, 352), (668, 326)),
                ((500, 286), (522, 200), (506, 126)),                    # the meadows' north-east
                ((318, 155), (262, 170), (220, 215)),                    # ...and north-west
                ((600, 595), (575, 660), (602, 700)),                    # the fallen temples' shore, south...
                ((575, 570), (640, 546), (688, 576)),                    # ...and east
                ((320, 610), (250, 642), (230, 692)),                    # the terraces' west
                ((320, 610), (360, 632), (390, 646), (404, 654.5)),      # on from the terraces' trail down the cape, to the Colossus
                ((137, 447), (137, 430), (137, 412))),       # ...and a spur up from the west road into the groves, to the Wooden Horse
        # (the meadows are the town's round, all of them within sixty cells of its rim: the Wooden Horse stands in a
        # meadow of its own among the olive groves)
        wonders=(("colossus", 411, 661.5), ("wooden_horse", 136.5, 401.5)),
        rivers=(dict(way=((40, 60), (170, 190), (240, 420), (240, 560), (200, 700)), tile=WATER, reeds=True),)),
    # Two hollows and the gorge between (plans/mmo-zones-2-hollow.md): the upper round the town in its pumpkin
    # fields, the russet wood beyond; a ridge of dark wood and tors across the zone from the west coast to the
    # east border; the lower hollow the moors, the manor in its grounds, the briars down the west side. The
    # only way through the ridge but the hill path over its west end is one gorge, where the south road and
    # the river go through together and the road crosses the river on a bridge. Its north and south gates
    # (the Aerie's, the Tangle's) are written for the world as it will be: left out until they are built
    "hollow": dict(
        city=(500, 235), ways=("north", "east", "south", "west"), barrier="range",
        lobes=(("fields", 500, 235, 180), ("fields", 655, 70, 665, 390, 58), ("russet", 235, 145, 125), ("russet", 150, 90, 330, 80, 70),
               ("moors", 300, 625, 165), ("moors", 150, 660, 80), ("manor", 545, 610, 120),
               ("briars", 95, 430, 100, 520, 92)),
        seas=((0, 560, 0, 720, 50),),
        lakes=((WATER, 300, 652, 22),),
        # stands of the russet wood out in the fields, a tor on the moors
        ridges=((432, 300, 20), (570, 182, 18), (232, 640, 18)),
        # the south road in two: down through the gorge to the moors, and on to the Tangle's gate. The north road
        # swings east through the fields' far corner and back to its gate, the east road north of the town and down
        # the border: each a minute and more from the town
        roads=((("city", "north"), (628, 98), ("gate", "north")), (("city", "east"), (645, 205), (668, 340), ("gate", "east")),
               (("city", "south"), (420, 400), (350, 470), (370, 560)),
               ((370, 560), (440, 630), ("gate", "south"))),
        trails=((("city", "west"), (350, 190), (235, 150), (165, 72), (92, 112)),
                ((235, 150), (150, 280), (100, 400), (110, 500), (200, 570)),     # the hill path over the ridge
                ((370, 560), (200, 570), (140, 660), (85, 672)),
                ((370, 560), (440, 630), (545, 610), (645, 640), (655, 565), (625, 508)),
                ((240, 148), (300, 95), (346, 46)),                  # the russet wood's north
                ((165, 72), (182, 30), (245, 28)),
                ((628, 98), (675, 60), (692, 28)),                   # the fields' far corner
                ((405, 208), (368, 290), (335, 336)),                # the fields' west
                ((400, 205), (386, 142), (366, 86)),                 # ...and north-west
                ((562, 240), (585, 330), (585, 402)),                # ...and down to the river in their south-east
                ((372, 562), (355, 640), (330, 700), (262, 706)),    # round the tarn's east and under it
                ((104, 460), (45, 490), (40, 556)),                  # the briars' shore
                ((545, 610), (500, 542), (476, 500)),                # the manor grounds' north-west...
                ((545, 610), (570, 680), (612, 712)),                # ...and south
                ((300, 172), (300, 205), (299.5, 225), (296, 237.5)),    # a spur down into the russet wood, round to Old Jack's face
                ((590, 619), (590, 597), (589, 575))),               # ...and one up from the manor's trail to the Rose Window's nave
        # (the pumpkin fields are the town's round but for a strip along the Necropolis's border, in its blend and by
        # the east road: Old Jack stands in a clearing of the russet wood, in a patch of its own)
        wonders=(("old_jack", 289, 229), ("rose_window", 581.75, 567.5)),
        rivers=(dict(way=((690, 70), (640, 200), (600, 330), (470, 410), (380, 440), (300, 500), (190, 610), (40, 640)),
                     tile=WATER, bank=DIRT, reeds=True),)),
    # A jungle river's delta (plans/mmo-zones-3-tangle.md): the river comes in through the north-east range and
    # at the apex splits into channels of black water fifty cells wide, flown over and not walked, which fan to
    # the west coast and the south. The land is what lies between them: the north bank (the canopy, and the
    # mangroves in its north-west), the middle island (the orchid glades, the stilt-town on it), the west
    # island (more mangroves), and the east bank (the sunken temple, and the blackwater below it). The town's
    # island is reached by three bridges and no other way. Its north gate (the Hollow's) and east (the
    # Cinderlands') are on the north bank
    "tangle": dict(
        city=(300, 425), ways=("north", "east", "south", "west"), barrier="range",
        lobes=(("canopy", 545, 135, 175), ("canopy", 300, 115, 118), ("canopy", 410, 225, 50), ("mangroves", 105, 205, 108),
               ("glades", 300, 425, 172), ("glades", 315, 590, 100), ("glades", 400, 470, 70),
               ("mangroves", 88, 500, 100), ("mangroves", 75, 640, 78),
               ("temple", 615, 405, 102), ("temple", 640, 480, 668, 548, 56), ("temple", 525, 405, 55), ("canopy", 505, 330, 38), ("bog", 540, 615, 125)),
        seas=((0, 0, 0, 720, 52), (0, 720, 720, 720, 52)),
        # the channels, as wide as they ever were (fifty cells and a little more, flown over) and more of them: from
        # the apex the west arm to the sea, the south arm to the sea, and a middle one between them down the east of
        # the town's island; one between the town's island and the west island, and one across the west island to
        # the sea; a backwater off the river round the north of the canopy's island to the west arm; one across the
        # east bank between the temple and the blackwater; and the pool in the south arm the Moon Lotus floats in
        lakes=((BLACKWATER, 478, 262, 300, 248, 8), (BLACKWATER, 300, 248, 165, 325, 8), (BLACKWATER, 165, 325, 20, 345, 9),
               (BLACKWATER, 478, 262, 462, 420, 8), (BLACKWATER, 462, 420, 420, 560, 8), (BLACKWATER, 420, 560, 372, 720, 9),
               (BLACKWATER, 478, 262, 405, 335, 6), (BLACKWATER, 405, 335, 372, 440, 6), (BLACKWATER, 372, 440, 335, 560, 6),
               (BLACKWATER, 335, 560, 305, 720, 7),
               (BLACKWATER, 165, 325, 190, 500, 6.5), (BLACKWATER, 190, 500, 150, 720, 7.5),
               (BLACKWATER, 190, 500, 100, 565, 6), (BLACKWATER, 100, 565, 15, 585, 7),
               (BLACKWATER, 598, 125, 480, 95, 6), (BLACKWATER, 480, 95, 380, 130, 6), (BLACKWATER, 380, 130, 300, 200, 6),
               (BLACKWATER, 300, 200, 262, 258, 6),
               (BLACKWATER, 450, 470, 500, 525, 6), (BLACKWATER, 500, 525, 610, 528, 6), (BLACKWATER, 610, 528, 720, 572, 7),
               (BLACKWATER, 425, 612, 20)),
        roads=((("city", "north"), (332, 250), (430, 182), (495, 100), ("gate", "north")),
               (("city", "east"), (385, 422), (465, 400), (525, 351), (560, 320), ("gate", "east"))),
        trails=(((498, 72), (400, 60), (300, 90), (200, 150), (105, 205), (42, 238)),      # along the north bank to the mangroves
                ((505, 60), (565, 48), (625, 28)),
                ((565, 48), (596, 92)),
                ((300, 90), (262, 40)),
                ((350, 232), (305, 222), (285, 236)),                                       # the canopy's island's west point
                ((150, 455), (140, 380), (148, 338)),                                       # the west island's north point
                ((662, 180), (622, 150), (596, 130)),                                       # ...and over the river to the glade in its fork
                ((268, 106), (262, 165), (248, 222)),                                       # the north bank's point above the west arm
                ((512, 611), (480, 560), (462, 520)),                                       # the blackwater's corner between two channels
                ((560, 320), (535, 285), (512, 262)),                                       # under the river, by the apex
                ((415, 195), (470, 200), (505, 172), (526, 150)),                           # the canopy's island
                ((428, 184), (414, 142), (403, 132)),
                ((505, 172), (500, 150), (512, 138)),
                ((470, 200), (478, 234)),
                ((312, 335), (250, 330), (205, 372)),                                       # the town's island, north-west
                (("city", "west"), (185, 440), (88, 500), (50, 468)),
                (("city", "south"), (305, 590), (300, 660)),
                ((88, 500), (80, 580), (75, 640), (112, 690)),
                ((425, 410), (398, 500), (372, 600), (348, 700)),                           # the glades' east island, end to end
                ((525, 351), (545, 470), (540, 615), (640, 580), (702, 604)),
                ((560, 320), (615, 405), (672, 385), (690, 450), (702, 522)),
                ((540, 462), (492, 488)),
                ((540, 615), (555, 680), (612, 712)),                                       # the blackwater's shore
                ((555, 680), (498, 702)),
                ((82, 590), (135, 566), (172, 541)),                                        # the west island's corner between two channels
                ((318, 302), (385, 292), (438, 290)),                                       # the town's island, its point under the apex
                ((304, 520), (245, 545), (212, 612)),                                       # the town's island, south-west
                ((640, 270), (662, 180), (692, 92)),                                        # the east bank's north, under the river
                ((545, 478), (557, 480), (568, 482)),                       # a spur east off the east bank's trail, to the
                                                                            # Jaguar Gate's forecourt
                ((540, 600), (512, 611), (486, 618), (450, 616.5))),        # ...and one west through the blackwater to the
                                                                            # shore, where the Moon Lotus's boardwalk lands
        wonders=(("jaguar_gate", 573.5, 474), ("moon_lotus", 441, 616)),
        rivers=(dict(way=((700, 40), (610, 110), (540, 200), (478, 262)), tile=BLACKWATER, reeds=True),)),
    # Peaks above a sea of cloud (plans/mmo-zones-4-aerie.md): a spiral, the town on the summit in the middle. The
    # cloud is the zone's sea (`sea`: what its seas, its share of the sea round the world and its margin are), flown
    # over as water is, so each winding shoots at the next across its moat
    "aerie": dict(
        city=(335, 330), ways=("north", "east", "south", "west"), barrier="sea", sea=(CLOUD, CLOUD),
        # (four times as wide, the arm is as wide as it ever was and goes round nearly twice, a moat of cloud fifty
        # cells wide between each winding and the next: the summit; a causeway north to the first winding, which goes
        # west, south and east and stops short of the causeway (the star court, then the eyries); a causeway out from
        # its end to the second, which goes north, west, south and east again (the windswept steps, then the high
        # meadows) and stops short of where it began; and outside that, south and east, a third arc of the meadows
        # with both gates off it. The roads go straight out from the town over the three moats, a short bridge each;
        # the trail goes the long way round. Off the third arc's north end the storm fields: four isles of dark slate
        # in a chain across the north-east, a bridge from each to the next and one back to the second winding)
        lobes=(("court", 335, 330, 62), ("court", 335, 272, 335, 222, 20),
               ("court", 335, 214, 280, 228, 40), ("court", 280, 228, 239, 266, 40), ("court", 239, 266, 220, 319, 40),
               ("court", 220, 319, 228, 375, 40),
               ("eyries", 228, 375, 262, 420, 40), ("eyries", 262, 420, 313, 444, 40), ("eyries", 313, 444, 369, 441, 40),
               ("eyries", 369, 441, 417, 412, 40), ("eyries", 417, 412, 446, 363, 40), ("eyries", 446, 363, 449, 307, 40),
               ("eyries", 449, 307, 424, 256, 40), ("eyries", 433, 268, 512, 217, 18),
               ("steps", 525, 241, 477, 176, 40), ("steps", 477, 176, 409, 133, 40), ("steps", 409, 133, 329, 120, 40),
               ("steps", 329, 120, 251, 138, 40), ("steps", 251, 138, 185, 184, 40), ("steps", 185, 184, 140, 251, 40),
               ("steps", 140, 251, 125, 330, 40),
               ("meadows", 125, 330, 140, 409, 40), ("meadows", 140, 409, 185, 476, 40), ("meadows", 185, 476, 251, 522, 40),
               ("meadows", 251, 522, 329, 540, 40), ("meadows", 329, 540, 409, 527, 40), ("meadows", 409, 527, 477, 484, 40),
               ("meadows", 477, 484, 525, 419, 40),
               ("meadows", 259, 624, 367, 632, 40), ("meadows", 367, 632, 470, 602, 40), ("meadows", 470, 602, 557, 538, 40),
               ("meadows", 557, 538, 615, 448, 40), ("meadows", 615, 448, 639, 343, 40), ("meadows", 639, 343, 624, 236, 40),
               ("meadows", 462, 606, 480, 690, 34), ("meadows", 592, 490, 692, 560, 34),
               ("stormfields", 645, 140, 40), ("stormfields", 560, 95, 40), ("stormfields", 475, 60, 36),
               ("stormfields", 675, 60, 32)),
        roads=((("city", "east"), (445, 366), (522, 425), (597, 485), ("gate", "east")),
               (("city", "south"), (364, 442), (406, 528), (447, 613), ("gate", "south"))),
        trails=((("city", "north"), (335, 214), (280, 228), (239, 266), (220, 319), (228, 375), (262, 420), (313, 444),
                 (369, 441), (417, 412), (446, 363), (449, 307), (424, 256), (468, 242), (512, 217)),     # the first winding
                ((512, 217), (477, 176), (409, 133), (329, 120), (251, 138), (185, 184), (140, 251), (125, 330), (140, 409),
                 (185, 476), (251, 522), (329, 540), (406, 528)),                                         # the second
                ((406, 528), (477, 484), (522, 425)),                                                     # ...to its end
                (("city", "west"), (219, 330), (125, 330)),     # two bridges straight over to the west
                ((259, 624), (367, 632), (447, 613)),           # the third arc, west of the south road
                ((447, 613), (470, 602), (557, 538), (597, 485)),
                ((597, 485), (615, 448), (639, 343), (624, 236)),
                ((624, 236), (645, 140), (560, 95), (475, 60), (446, 156)),      # the storm fields, isle to isle and back
                ((645, 140), (675, 62)),
                ((258, 250), (260, 230), (264, 214.5)),         # a spur out across the first winding to the Great Orrery
                                                                # (from its left, level with it on the screen, where it
                                                                # is seen whole as one comes)
                ((185, 184), (176, 172), (165, 160.5))),        # ...and one out to the second winding's outer bend, to the
                                                                # terrace the Drifting Isles are seen from
        wonders=(("great_orrery", 272, 206), ("drifting_isles", 159.5, 155)),
        rivers=()),
    # The far east in spring (plans/mmo-zones-5-shogunate.md): a folding fan. The castle town at the pivot, at the foot
    # of the mountain that fills the block's south-west corner (nothing of the layout comes near it, so the range there
    # is one mass that rises in levels to snow); four long peninsulas spread from the town north to south-east into
    # the sea, an inlet between each two, each peninsula a land (the bamboo forest, the paddies, the shrine steps, the
    # hot springs) and the blossom groves round the town; at their tips a trail goes from one to the next over three
    # red bridges. Both passes wind through the mountain's flanks to the town: west from the Archipelago, south from
    # the Metropolis (written for the world as it would be, and left out until the Metropolis was built)
    "shogunate": dict(
        city=(275, 455), ways=("north", "east", "south", "west"), barrier="range",
        # (each peninsula's tip has a horn toward the next one's, so the strait between two tips is a bridge's
        # length, fifty cells, however wide the inlet behind it lies)
        lobes=(("groves", 275, 455, 190),
               ("bamboo", 250, 300, 225, 95, 82), ("bamboo", 225, 95, 331, 72, 26),
               ("paddies", 400, 345, 560, 135, 88), ("paddies", 585, 105, 80), ("paddies", 585, 105, 389, 78, 26),
               ("paddies", 600, 150, 653, 236, 26),
               ("shrines", 455, 455, 665, 395, 76), ("shrines", 665, 395, 659, 296, 26), ("shrines", 665, 395, 668, 496, 26),
               ("springs", 400, 585, 640, 640, 78), ("springs", 640, 640, 663, 556, 26)),
        # (the east coast the sea north of the first inlet and south of the second, the shrine steps' tip between them on the
        # Ironpeaks' border since 2026-12-13, plans/mmo-bigger-world-zone-ironpeaks.md: the sea down the whole east line was
        # `(720, 0, 720, 720, 48)` while no zone was past it)
        seas=((0, 0, 720, 0, 48), (720, 0, 720, 190, 48), (720, 560, 720, 720, 48),          # the north coast, the east
              (345, 20, 345, 225, 46), (720, 235, 545, 345, 42), (720, 525, 545, 520, 40)),   # the three inlets
        lakes=((WATER, 332, 528, 13),),
        # stands of bamboo among the blossom groves
        ridges=((178, 398, 20), (352, 400, 20)),
        # (the west road swings down round the mountain's foot and up to its gate, the south road east by the
        # springs' foot and back: each a minute and more from the town)
        # (and east down the shrine steps to the Ironpeaks' gate on their tip, where a trail ran out to the tip before)
        roads=((("city", "west"), (125, 525), ("gate", "west")), (("city", "south"), (365, 592), ("gate", "south")),
               (("city", "east"), (455, 455), (665, 395), ("gate", "east"))),
        trails=((("city", "north"), (250, 300), (225, 95)),
                ((300, 330), (400, 345), (560, 135), (585, 105), (626, 60)),
                ((365, 592), (420, 590), (640, 640)),
                ((225, 95), (331, 72), (389, 78), (585, 105)),           # tip to tip: the first red bridge...
                ((585, 105), (653, 236), (659, 296), (665, 395)),        # ...the second...
                ((665, 395), (668, 496), (663, 556), (640, 640)),        # ...and the third
                ((205, 465), (155, 400), (132, 335)),                    # the groves under the mountain
                ((170, 492), (180, 570), (190, 632)),
                ((520, 612), (512, 692)),
                ((245, 262), (188, 212), (166, 132), (198, 58)),         # the bamboo's west flank
                ((250, 300), (300, 240), (312, 180), (292, 122)),        # ...and its east, by the river
                ((518, 437), (519, 418), (521, 400), (528, 391)),       # a spur north off the shrines' trail to the Nine-Roof
                                                                        # Pagoda's avenue, walked east down it
                ((606, 412), (612, 380), (617, 352), (618.5, 337))),    # ...and one north off the tip-to-tip trail to the
                                                                        # court at the Sea Gate's pier
        wonders=(("nine_roof_pagoda", 537.25, 390.75), ("sea_gate", 612, 328)),
        rivers=(dict(way=((60, 290), (170, 325), (300, 300), (335, 190), (345, 70)), tile=WATER, reeds=True),)),
    # A night city on a grid of canals (plans/mmo-zones-6-metropolis.md): nine straight-edged blocks, three by three,
    # canals forty wide between them and the harbour beyond on the east (and on the south, the open cell's sea, until the
    # Arcanum was built there, 2026-12-12: the docks' last row runs to twelve of the layout's cells off that line now, and
    # the south street on through them to its gate; and the harbour east of it until the Carnival was, the same day: the
    # reactor park's east column and the docks' two east blocks run to twelve of the layout's cells off that line, and its
    # east road goes down the town's south street, along the sixth row's and up the last column a block to its gate at
    # 483, not along the east street, whose end, 385, is the Sun Engine's: plans/mmo-bigger-world-zone-carnival.md). The
    # middle block, the biggest, is the neon strip round the town; the eight round it are four districts of two
    # blocks each: the stacks west (where the Colony's road comes in), the green belt north (where the
    # Shogunate's does), the reactor park east, the docks south. Every way from one block to the next is a bridge,
    # and a canal is flown over, so every quay is a firing line onto the next block's. Its streets are straight and
    # turn corners (`straight`): the west road jogs south at the stacks' trail to meet its gate, which is fifteen
    # cells south of the town's middle
    "metropolis": dict(
        city=(360, 385), ways=("north", "east", "south", "west"), barrier="sea", straight=True,
        # (four times as wide, a block and a canal are the size they ever were and there are forty-nine blocks, seven by
        # seven, where there were nine: the strip the nine in the middle, the town in the middle one of those; the
        # stacks the two west columns from the strip's row down, the green belt the two north rows west of the reactor
        # park, the reactor park the two east columns down to the strip's last row, the docks the two south rows east
        # of the stacks. The north row and the west column stand fifty cells from their borders, as the blocks always
        # did, so the Shogunate's and the Colony's ground comes in over them toward the line)
        lobes=(("rect", "strip", 310, 335, 410, 435), ("rect", "strip", 210, 226, 300, 325), ("rect", "strip", 310, 226, 410, 325),
               ("rect", "strip", 420, 226, 505, 325), ("rect", "strip", 210, 335, 300, 435), ("rect", "strip", 420, 335, 505, 435),
               ("rect", "strip", 210, 445, 300, 521), ("rect", "strip", 310, 445, 410, 521), ("rect", "strip", 420, 445, 505, 521),
               ("rect", "stacks", 12, 226, 101, 325), ("rect", "stacks", 111, 226, 200, 325), ("rect", "stacks", 12, 335, 101, 435),
               ("rect", "stacks", 111, 335, 200, 435), ("rect", "stacks", 12, 445, 101, 521), ("rect", "stacks", 111, 445, 200, 521),
               ("rect", "stacks", 12, 531, 101, 608), ("rect", "stacks", 111, 531, 200, 608), ("rect", "stacks", 12, 618, 101, 695),
               ("rect", "stacks", 111, 618, 200, 695),
               ("rect", "greenbelt", 12, 12, 101, 109), ("rect", "greenbelt", 111, 12, 200, 109), ("rect", "greenbelt", 210, 12, 300, 109),
               ("rect", "greenbelt", 310, 12, 410, 109), ("rect", "greenbelt", 420, 12, 505, 109), ("rect", "greenbelt", 12, 119, 101, 216),
               ("rect", "greenbelt", 111, 119, 200, 216), ("rect", "greenbelt", 210, 119, 300, 216), ("rect", "greenbelt", 310, 119, 410, 216),
               ("rect", "greenbelt", 420, 119, 505, 216),
               ("rect", "reactor", 515, 12, 600, 109), ("rect", "reactor", 610, 12, 708, 109), ("rect", "reactor", 515, 119, 600, 216),
               ("rect", "reactor", 610, 119, 708, 216), ("rect", "reactor", 515, 226, 600, 325), ("rect", "reactor", 610, 226, 708, 325),
               ("rect", "reactor", 515, 335, 600, 435), ("rect", "reactor", 610, 335, 708, 435), ("rect", "reactor", 515, 445, 600, 521),
               ("rect", "reactor", 610, 445, 708, 521),
               ("rect", "docks", 210, 531, 300, 608), ("rect", "docks", 310, 531, 410, 608), ("rect", "docks", 420, 531, 505, 608),
               ("rect", "docks", 515, 531, 600, 608), ("rect", "docks", 610, 531, 708, 608), ("rect", "docks", 210, 618, 300, 708),
               ("rect", "docks", 310, 618, 410, 708), ("rect", "docks", 420, 618, 505, 708), ("rect", "docks", 515, 618, 600, 708),
               ("rect", "docks", 610, 618, 708, 708)),
        roads=((("city", "west"), (60, 385), (60, 400), ("gate", "west")),
               (("city", "north"), (360, 167), (255, 167), ("gate", "north")),
               (("city", "south"), (360, 570), (255, 570), ("gate", "south")),
               (("city", "south"), (360, 570), (652, 570), (652, 483), ("gate", "east"))),
        # a street down every column of blocks, and one across the second row, the town's and the sixth: a bridge
        # square over every canal on the way
        trails=(((60, 38), (60, 385)), ((60, 400), (60, 656)),
                ((155, 38), (155, 656)),
                ((255, 167), (255, 490)),           # ...the third column's, south off the north road to the Idol, in the
                                                    # strip's south-west block (walked down it, she is in sight whole ahead)
                ((255, 570), (255, 656)),
                ((360, 167), (360, 38)), (("city", "south"), (360, 690)),
                ((462, 38), (462, 656)), ((557, 38), (557, 656)), ((652, 38), (652, 656)),
                ((255, 167), (60, 167)), ((360, 167), (652, 167)),
                (("city", "east"), (652, 385)),
                ((60, 570), (652, 570))),
        # (the Sun Engine stands at the east street's end, where it meets the last column's: its walkway carries the
        # street's line on into its yard, and needs no spur)
        wonders=(("idol", 255, 498.75), ("sun_engine", 660.5, 385)),
        rivers=()),
    # A shattered disc (plans/mmo-bigger-world-zone-arcanum.md): a round country broken into five great shards drifted a
    # little apart from the hub they broke from, the town on the hub, chasms of glowing aether between them (the zone's
    # `sea`, flown over as water is) and every way over a chasm an arch of old stone. The hub and the north shard the
    # rune fields, the north shard on the Metropolis's border; the west-north-west shard the library's ruins, on the
    # Acropolis's; the east-north-east the alembic marsh, where the Reef's gate will be; the south-south-east the
    # observatory heights and the south-south-west the crystal gardens, on the world's edge. Each shard is two arcs of
    # lengths about the hub, an inner and an outer, and has a crack or two of aether in it (its grain, at four times the
    # width); a ring of trail runs round all five a little past their middles, bridging each chasm between two. Its east
    # road is written for the world as it will be, in two so the marsh's half is laid now, the rest left out until the
    # Reef's gate is in GATES
    "arcanum": dict(
        city=(360, 360), ways=("north", "east", "south", "west"), barrier="sea", sea=(AETHER, AETHER),
        lobes=(("runes", 360, 360, 110),
               ("runes", 310, 185, 360, 178, 52), ("runes", 360, 178, 410, 185, 52),
               ("runes", 256, 89, 360, 70, 58), ("runes", 360, 70, 464, 89, 58), ("runes", 240, 42, 470, 42, 30),
               ("marsh", 511, 258, 533, 304, 52), ("marsh", 533, 304, 542, 354, 52),
               ("marsh", 585, 177, 636, 270, 58), ("marsh", 636, 270, 650, 375, 58),
               ("heights", 503, 472, 467, 507, 52), ("heights", 467, 507, 422, 531, 52),
               ("heights", 603, 518, 530, 595, 58), ("heights", 530, 595, 435, 640, 58),
               ("crystals", 298, 531, 253, 507, 52), ("crystals", 253, 507, 217, 472, 52),
               ("crystals", 285, 640, 190, 595, 58), ("crystals", 190, 595, 117, 518, 58),
               ("library", 178, 354, 187, 304, 52), ("library", 187, 304, 209, 258, 52),
               ("library", 70, 375, 84, 270, 58), ("library", 84, 270, 135, 177, 58)),
        # the cracks: one in from each shard's outer rim, one out from its inner
        lakes=((AETHER, 414, 22, 402, 95, 6),
               (AETHER, 704, 306, 625, 318, 6),
               (AETHER, 518, 670, 482, 599, 6), (AETHER, 452, 449, 488, 484, 5),
               (AETHER, 114, 606, 170, 550, 6), (AETHER, 304, 475, 282, 520, 5),
               (AETHER, 50, 202, 121, 238, 6), (AETHER, 233, 342, 184, 335, 5)),
        # crags crowned with crystal standing in the heights and the gardens
        ridges=((566, 548, 20), (480, 618, 16), (250, 620, 18)),
        roads=((("city", "north"), (322, 222), (290, 110), ("gate", "north")),
               (("city", "west"), (215, 382), (110, 345), ("gate", "west")),
               (("city", "east"), (505, 345), (560, 225)),
               ((560, 225), (635, 195), (700, 240), ("gate", "east"))),
        trails=(((360, 288), (396, 298), (422, 324), (432, 360), (422, 396), (396, 422), (360, 432), (324, 422), (298, 396),
                 (288, 360), (298, 324), (324, 298), (360, 288)),                     # round the hub
                (("city", "south"), (330, 452), (262, 520)),                       # out over an arch to the gardens
                ((396, 422), (466, 512)),                                          # ...and to the heights
                ((360, 120), (434, 132), (501, 166), (554, 219), (588, 286), (600, 360), (588, 434), (554, 501), (501, 554),
                 (434, 588), (360, 600), (286, 588), (219, 554), (166, 501), (132, 434), (120, 360), (132, 286), (166, 219),
                 (219, 166), (286, 132), (360, 120)),                              # the ring, round all five shards
                ((600, 305), (650, 300)),                                          # out to the marsh's crack
                ((554, 219), (630, 150)),                                          # ...its north end
                ((600, 360), (690, 372)),                                          # ...its east rim
                ((501, 166), (452, 226), (470, 238)),                              # the north shard's inner corner
                ((434, 132), (500, 60)),                                           # the north shard's ends
                ((286, 132), (230, 55)),
                ((272, 62), (420, 40), (468, 52)),                                 # ...and along its rim on the border
                ((501, 554), (560, 600)),                                          # the heights' rim
                ((588, 434), (650, 500)),                                          # ...its east end
                ((434, 588), (440, 680)),                                          # ...its south
                ((219, 554), (160, 600)),                                          # the gardens' rim
                ((166, 501), (100, 540)),                                          # ...their west end
                ((286, 588), (290, 670)),                                          # ...their south
                ((166, 219), (110, 192), (62, 178)),                               # the library's north-west end, past its crack
                ((426, 131), (423, 150), (421, 170)),                              # a spur south off the ring to the Unfinished
                                                                                   # Spell (walked down it, the tower is ahead)
                ((141, 268), (165, 270), (190, 270))),                             # ...and one east off it into the Stacks'
                                                                                   # canyon, walked down it
        wonders=(("unfinished_spell", 420, 185), ("the_stacks", 200, 270)),
        rivers=()),
    # A horseshoe round a bay (plans/mmo-bigger-world-zone-carnival.md): one long curve of seaside downs open to the sea on
    # the east, the town on its back's inner shore at the head of a pier that runs out into the bay and turns toward the
    # south arm's tip, an arch of boards over the strait between. The midway down the back round the town, by the
    # Metropolis's border; the big top grounds in the north-west corner and along the north arm's west half, the hall of
    # mirrors' gardens along its east half to its tip, a maze of hedges in them (its ridges); the ghost train's yards in
    # the south-west corner and along the south arm; the pier. Each arm is a plain nine hundred cells across, so each has
    # something standing in it: a boating lake, ponds in the yards' hollows, a wood, a hill over the ghost train's tunnel.
    # Its north road (to the Ironpeaks) and the south road on past the pier (to the Reef) are written for the world as it
    # will be and left out until GATES has their rows
    "carnival": dict(
        city=(250, 360), ways=("north", "east", "south", "west"), barrier="sea",
        lobes=(("midway", 125, 230, 125, 490, 105), ("midway", 250, 360, 50),
               ("bigtop", 150, 125, 360, 112, 105),
               ("mirrors", 400, 112, 610, 125, 100),
               ("yards", 150, 595, 360, 608, 105), ("yards", 360, 608, 540, 600, 100),
               ("pier", 290, 360, 470, 360, 22), ("pier", 470, 360, 560, 395, 22), ("pier", 560, 395, 585, 462, 22)),
        lakes=((WATER, 80, 330, 95, 345, 15),                                   # the midway's boating lake
               (WATER, 270, 60, 290, 66, 13),                                   # a pond in the big top grounds
               (WATER, 220, 650, 240, 655, 11), (WATER, 430, 560, 430, 560, 11)),  # the yards' hollows
        # the mirrors' maze of hedges, a wood in the big top grounds, a hill over the ghost train's tunnel
        ridges=((450, 60, 520, 66, 7), (430, 165, 500, 160, 7), (560, 85, 600, 160, 7),
                (215, 45, 235, 55, 14), (330, 662, 360, 668, 14)),
        roads=((("city", "west"), (160, 300), (80, 380), ("gate", "west")),
               (("city", "north"), (250, 230), (300, 110), ("gate", "north")),
               (("city", "east"), (470, 360), (560, 395), (585, 462)),
               ((585, 462), (590, 560), ("gate", "south"))),
        trails=(((160, 300), (115, 230), (130, 140)),                          # up the back into the big top grounds' corner
                ((80, 380), (100, 480), (110, 560), (150, 610)),               # down the back into the yards' corner
                ((130, 140), (250, 105), (400, 110), (540, 120), (640, 130)),  # the north arm's length
                ((150, 610), (280, 615), (420, 610), (560, 595)),               # the south arm's length
                (("city", "north"), (228, 290), (205, 200), (250, 105)),        # the town's north way, up the back's shore
                (("city", "south"), (226, 430), (205, 520), (280, 615)),        # ...and its south
                ((115, 230), (40, 255)),                                        # the back's west rim
                ((250, 105), (300, 40)), ((330, 110), (340, 195)),              # the big top grounds' flanks
                ((400, 110), (470, 38), (610, 45), (680, 100), (640, 130)),     # round the mirrors' maze, north...
                ((540, 120), (530, 200), (420, 200), (400, 110)),               # ...and south
                ((150, 610), (80, 668)), ((280, 615), (290, 690)),              # the yards' south-west corner and rim
                ((420, 610), (460, 690)), ((560, 595), (640, 570)),             # ...on east to the arm's tip
                ((420, 610), (380, 525), (460, 505)), ((205, 520), (300, 505)),  # ...and its inner shore
                ((130, 140), (115, 60), (165, 28)), ((460, 690), (570, 680)),
                ((306, 614), (306.5, 609), (307, 604.75))),                    # a spur north off the south arm's trail to
                                                                                # the Laughing Gate's forecourt's corner (walked
                                                                                # up it, its face comes into sight from its grin up)
        # the Grand Wheel beside the pier's road near its end, west of it (the road passes it, the wheel in sight from it);
        # the Laughing Gate in the ghost train's yards along the south arm, its face toward the arm's trail
        wonders=(("grand_wheel", 571.25, 435.25), ("laughing_gate", 305, 600)),
        rivers=()),
    # A staircase (plans/mmo-bigger-world-zone-ironpeaks.md): mountains that are worked, three broad terraces stepping up from
    # the Carnival's border to a peak in the north-east, a wall of range between each two that the road and the trails cross
    # by cuts. The lowest terrace along the Carnival's border, the slag heaps west and the forge vale east round the town,
    # which stands at the foot of the second; the middle terrace from the Shogunate's border, the pine steeps west by its
    # gate and the quarry east; the highest the giants' causeway, back from both borders. The north-east corner is the range
    # alone, one mass that rises in levels to snow: the peak. The road comes up from the Carnival's gate across the lowest
    # terrace to the town, and on up through the wall by a cut and west along the middle terrace to the Shogunate's gate
    "ironpeaks": dict(
        city=(480, 548), ways=("north", "east", "south", "west"), barrier="range",
        # (each terrace a length either side of its line, with a bulge or two so its edge is no ruled line)
        lobes=(("slag", 140, 625, 330, 628, 88), ("slag", 250, 560, 44), ("forge", 400, 628, 620, 622, 88), ("forge", 480, 548, 52),
               ("steeps", -20, 392, 290, 386, 85), ("steeps", 165, 302, 44), ("quarry", 380, 380, 630, 360, 85),
               ("causeway", 120, 150, 520, 136, 82), ("causeway", 300, 62, 40), ("causeway", 450, 212, 34)),
        lakes=((WATER, 205, 655, 10),                                         # a quench pool in the slag heaps
               (WATER, 565, 412, 11),                                         # the quarry's flooded pit
               (WATER, 190, 338, 10)),                                        # a tarn on the pine steeps
        # crags standing in the terraces: spoil in the slag heaps, a face the quarry is cutting into, two stands on the causeway
        ridges=((108, 598, 14), (640, 412, 14), (240, 108, 16), (470, 176, 12)),
        # (the south road swung east into the vale and back west under it, so the town is a minute and more from its gate)
        roads=((("city", "south"), (530, 660), (340, 678), ("gate", "south")),
               (("city", "north"), (470, 420), (300, 396), (140, 402), ("gate", "west"))),
        trails=((("city", "west"), (380, 568), (250, 605), (140, 640), (90, 690)),   # west along the lowest terrace, the slag
                (("city", "east"), (580, 575), (660, 630), (620, 695)),               # ...and east through the forge vale
                ((660, 630), (695, 572)),                                             # ...past the sluice to the vale's end
                ((470, 420), (580, 384), (665, 330)),                                 # east along the middle terrace, the quarry
                ((300, 396), (420, 332), (530, 300)),                                 # ...and along its north side
                ((140, 402), (60, 332), (38, 296)),                                   # the steeps' far corner by the border
                ((140, 402), (70, 448), (24, 470)),                                   # ...and its corner under it
                ((225, 398), (160, 330), (140, 288)),                                 # ...and its north side, past the tarn
                ((300, 396), (290, 280), (280, 160)),                                 # up through the second wall to the causeway
                ((90, 78), (80, 150), (280, 160), (430, 132), (560, 122)),            # ...and along it
                ((430, 132), (450, 222)),                                             # ...its south-east side
                ((280, 160), (300, 110), (306, 72), (288, 50)),                       # ...and up its north side into the bay
                                                                                      # of the wall the Sleeping Giant lies in,
                                                                                      # its last stretch straight up the screen
                                                                                      # to his face
                ((560, 122), (588, 200), (560, 228)),                                 # ...and its east end
                ((560, 391), (547, 377), (535, 365))),                                # a spur off the quarry's trail to the
                                                                                      # Great Lift's yard, up the screen to it
        # the Sleeping Giant in the bay of the wall on the causeway's north side, his face to the south-east and his back
        # in the rock; the Great Lift in the quarry between its two trails, north of the quarry's flooded pit
        wonders=(("sleeping_giant", 282, 44), ("great_lift", 530, 360)),
        rivers=(dict(way=((615, 548), (640, 612), (612, 705)), tile=LAVA, bank=STONE),)),
    # A starfish (plans/mmo-bigger-world-zone-reef.md): the sea's floor at the lowest tide there ever was, five arms of dry
    # seabed spreading from the drowned city in the middle, trenches of deep water between them (the sea, flown over), the
    # tips of four of them joined two by two by causeways of coral grit (the land's bridge). The drowned city round the town
    # and down the south-west arm; the coral forest along the west arm to the Arcanum's gate, its tip along that border; the
    # wreck field up the north arm to the Carnival's gate, the Carnival's pier the way to it, its tip along that border; the
    # kelp woods along the east arm and the tide flats down the south-south-east one, their tips hooked toward each other
    # and joined; the south-west arm's tip and the west arm's joined the same way. The wide bay between the north and the
    # west arms is the sea, which the two borders' range stands in
    "reef": dict(
        city=(380, 390), ways=("north", "east", "south", "west"), barrier="sea",
        lobes=(("city", 380, 390, 125),
               ("wrecks", 408, 337, 489, 188, 80), ("wrecks", 489, 188, 572, 40, 62), ("wrecks", 520, 24, 650, 24, 26),
               ("coral", 321, 378, 155, 343, 82), ("coral", 155, 343, 40, 320, 62), ("coral", 24, 230, 24, 400, 28),
               ("coral", 40, 320, 44, 470, 40),
               ("kelp", 440, 393, 610, 400, 80), ("kelp", 610, 400, 680, 404, 60), ("kelp", 684, 410, 676, 556, 38),
               ("flats", 404, 445, 474, 600, 80), ("flats", 474, 600, 515, 680, 60), ("flats", 520, 676, 668, 646, 34),
               ("city", 342, 436, 233, 567, 80), ("city", 233, 567, 150, 667, 60), ("city", 130, 668, 80, 572, 40)),
        # reefs of rock standing in the arms
        ridges=((470, 240, 15), (190, 345, 16), (580, 420, 15), (450, 560, 14), (250, 560, 14)),
        roads=((("city", "north"), (402, 300), (470, 180), (555, 60), ("gate", "north")),
               (("city", "west"), (250, 372), (130, 342), ("gate", "west"))),
        trails=(((130, 342), (60, 380), (48, 460), (62, 560)),                 # down the coral forest's tip to its causeway
                ((62, 560), (100, 640), (180, 640), (260, 530), ("city", "south")),  # ...over it and up the drowned city's arm
                (("city", "east"), (520, 398), (640, 404), (680, 470), (672, 590)),  # out along the kelp woods to its causeway
                ((672, 590), (640, 650), (540, 680), (480, 600), (430, 500)),   # ...over it and back up the tide flats
                ((470, 180), (560, 40), (630, 30)),                            # the wreck field's tip along the border
                ((402, 300), (500, 250), (530, 150)),                          # ...and its east flank
                ((520, 398), (610, 360), (700, 350)),                          # the kelp woods' north flank
                ((540, 680), (450, 700), (410, 640)),                          # the tide flats' south rim
                ((480, 600), (392, 584)),                                      # ...and their west flank
                ((250, 372), (200, 300), (150, 272)),                          # the coral forest's north flank
                ((130, 342), (60, 300), (28, 222)),                            # ...and its tip up the border
                ((640, 404), (624, 438), (606, 468), (597, 482)),              # a spur off the kelp woods' trail down to
                                                                               # the lookout over the Maelstrom, coming
                                                                               # in level with it across the screen
                ((213, 606), (206, 600), (200.75, 594.75))),                   # a spur off the drowned city's arm's
                                                                               # trail up the screen to the Pearl's gate
        # the Maelstrom out in the trench off the kelp woods' south shore, seen from a lookout on the shore across the
        # screen from it; the Pearl in its temple court in the drowned city's south-west arm, its gate toward the arm's
        # trail
        wonders=(("maelstrom", 592, 486), ("the_pearl", 196, 590)),
        rivers=()),
}

# Where the road between each two zones side by side crosses the line between them (a gatehouse): the
# zone on the low side of the line (west, or north), the one on the high side, and how far along the
# line, in cells from the corner of their blocks (the two blocks of a row, or of a column, begin together)
GATES = (
    ("tundra", "wildwood", 330), ("wildwood", "archipelago", 430),
    ("necropolis", "citadel", 300), ("citadel", "colony", 400),
    ("cinderlands", "dunes", 250), ("dunes", "acropolis", 470),
    ("tundra", "necropolis", 300), ("necropolis", "cinderlands", 430),
    ("wildwood", "citadel", 330), ("citadel", "dunes", 410),
    ("archipelago", "colony", 300), ("colony", "acropolis", 440),
    # ...and since the nine, each on the end (a gate's place here seeds its pass), written once both its zones are
    ("hollow", "necropolis", 440),
    ("tangle", "cinderlands", 250), ("hollow", "tangle", 500),
    ("aerie", "tundra", 560), ("aerie", "hollow", 480),
    ("archipelago", "shogunate", 410),
    ("colony", "metropolis", 400), ("shogunate", "metropolis", 255),
    # ...and since the world was four times as wide (plans/mmo-bigger-world-8-zones.md)
    ("metropolis", "arcanum", 255), ("acropolis", "arcanum", 330),
    ("metropolis", "carnival", 483),
    ("shogunate", "ironpeaks", 350), ("ironpeaks", "carnival", 260),
    ("carnival", "reef", 590), ("arcanum", "reef", 285),
)

SIDES = {"east": (1, 0), "west": (-1, 0), "south": (0, 1), "north": (0, -1)}


# ---------------------------------------------------------------------------
# The plan: where everything in the world goes, worked out from the tables alone
# ---------------------------------------------------------------------------

def smooth(way):
    """A smooth curve through `way`'s points (a Catmull-Rom spline), a point every half cell. In a zone
    wider than its layout, one that turns by how far apart its points are (`smooth_by_chords`)."""
    if SCALE > 1:
        return smooth_by_chords(way)
    way = [tuple(p) for p in way]
    ctl = [way[0]] + way + [way[-1]]
    line = []
    for i in range(1, len(ctl) - 2):
        p0, p1, p2, p3 = ctl[i - 1], ctl[i], ctl[i + 1], ctl[i + 2]
        steps = max(2, int(math.hypot(p2[0] - p1[0], p2[1] - p1[1]) * 2))
        for n in range(steps):
            t = n / steps
            line.append(tuple(0.5 * (2 * p1[c] + (p2[c] - p0[c]) * t + (2 * p0[c] - 5 * p1[c] + 4 * p2[c] - p3[c]) * t * t
                                     + (3 * p1[c] - p0[c] - 3 * p2[c] + p3[c]) * t ** 3) for c in (0, 1)))
    line.append(way[-1])
    return line


def smooth_by_chords(way):
    """A smooth curve through `way`'s points, a point every half cell, each point's lean by how far the
    points either side of it are (a centripetal Catmull-Rom spline). The plain one leans every point by
    half the way from the point before to the point after, which is right when a way's points are about as
    far apart as each other, as a layout's are: but where a way comes square into a pass's mouth, or out
    of a town's way in, there is a point a little way out (LEAD), and in a zone four times as wide the
    next is a thousand cells off. Leaning by that, the road ran on eighty cells past the mouth and came
    back, its points too far apart on the way to cut it through the range (the Citadel at four,
    2026-12-11: two gates of four walled in). This one never overshoots a point, however they lie."""
    way = [tuple(p) for p in way]
    way = [p for i, p in enumerate(way) if i == 0 or p != way[i - 1]]
    ctl = [way[0]] + way + [way[-1]]
    line = []
    for i in range(1, len(ctl) - 2):
        p0, p1, p2, p3 = ctl[i - 1], ctl[i], ctl[i + 1], ctl[i + 2]
        chord = math.hypot(p2[0] - p1[0], p2[1] - p1[1])
        a, b, c = math.hypot(p1[0] - p0[0], p1[1] - p0[1]) ** 0.5, chord ** 0.5, math.hypot(p3[0] - p2[0], p3[1] - p2[1]) ** 0.5
        # the lean at each end of this length, for a curve drawn from nought to one along it
        m1 = [p2[k] - p1[k] if a == 0 else b * ((p1[k] - p0[k]) / a - (p2[k] - p0[k]) / (a + b) + (p2[k] - p1[k]) / b) for k in (0, 1)]
        m2 = [p2[k] - p1[k] if c == 0 else b * ((p2[k] - p1[k]) / b - (p3[k] - p1[k]) / (b + c) + (p3[k] - p2[k]) / c) for k in (0, 1)]
        steps = max(2, int(chord * 2))
        for n in range(steps):
            t = n / steps
            h00, h10, h01, h11 = 2 * t ** 3 - 3 * t * t + 1, t ** 3 - 2 * t * t + t, -2 * t ** 3 + 3 * t * t, t ** 3 - t * t
            line.append(tuple(h00 * p1[k] + h10 * m1[k] + h01 * p2[k] + h11 * m2[k] for k in (0, 1)))
    line.append(way[-1])
    return line


def polyline(way):
    """A line of straight lengths through `way`'s points, a point every half cell: a straight zone's way
    (ZONES' `straight`), which turns a corner where a curve would sweep round it."""
    way = [tuple(p) for p in way]
    line = []
    for (ax, ay), (bx, by) in zip(way, way[1:]):
        steps = max(1, int(math.hypot(bx - ax, by - ay) * 2))
        for n in range(steps):
            t = n / steps
            line.append((ax + (bx - ax) * t, ay + (by - ay) * t))
    line.append(way[-1])
    return line


def lengths(line):
    """How far along it each point of a line is."""
    along = [0.0]
    for i in range(1, len(line)):
        along.append(along[-1] + math.hypot(line[i][0] - line[i - 1][0], line[i][1] - line[i - 1][1]))
    return along


def wander(line, sway, salt, k):
    """A line swaying `sway` cells either side of itself as it goes: none at its ends, where it
    meets what it joins. Past a scale of one it sways slower besides (`slow`): SCALE times as long a
    swing, SCALE - 1 times as far."""
    along = lengths(line)
    total = along[-1]
    ph = [6.28 * h01(salt, k * 8 + n, 367) for n in range(2)]
    slower = slow(sway)
    if slower:
        ph2 = [6.28 * h01(salt, k * 8 + n, 367) for n in (2, 3)]
    out = []
    for i, (x, y) in enumerate(line):
        (ax, ay), (bx, by) = line[max(0, i - 2)], line[min(len(line) - 1, i + 2)]
        L = math.hypot(bx - ax, by - ay) or 1.0
        s = along[i]
        m = sway * min(1.0, s / 36.0, (total - s) / 36.0) * (0.6 * math.sin(s / 19.0 + ph[0]) + 0.4 * math.sin(s / 43.0 + ph[1]))
        if slower:
            m += slower * min(1.0, s / (36.0 * SCALE), (total - s) / (36.0 * SCALE)) * \
                (0.6 * math.sin(s / (19.0 * SCALE) + ph2[0]) + 0.4 * math.sin(s / (43.0 * SCALE) + ph2[1]))
        out.append((x - (by - ay) / L * m, y + (bx - ax) / L * m))
    return out


def shape(p, bx=0, by=0):
    """A lobe's (or a sea's, or a lake's) shape as (x1, y1, x2, y2, r) in the world's cells, from its
    layout's (which is in the cells of a block LAYOUT across: laid out SCALE times as wide, where it is and
    how big): a round is a length of none; a rectangle, ("rect", x1, y1, x2, y2), has no r (None), its
    corners (x1, y1) and (x2, y2)."""
    k = SCALE
    if p[0] == "rect":
        return (bx + p[1] * k, by + p[2] * k, bx + p[3] * k, by + p[4] * k, None)
    p = (p[0], p[1], p[0], p[1], p[2]) if len(p) == 3 else p
    return (bx + p[0] * k, by + p[1] * k, bx + p[2] * k, by + p[3] * k, p[4] * k)


def rect_depth(x1, y1, x2, y2, x, y):
    """How deep inside a rectangle (x, y) is, which is how far from its nearest side; under nought,
    that far outside it."""
    ox, oy = max(x1 - x, 0.0, x - x2), max(y1 - y, 0.0, y - y2)
    if ox > 0.0 or oy > 0.0:
        return -math.hypot(ox, oy)
    return min(x - x1, x2 - x, y - y1, y2 - y)


def depth_in(s, x, y):
    """How deep inside a shape (x, y) is: under nought, that far outside it."""
    x1, y1, x2, y2, r = s
    if r is None:
        return rect_depth(x1, y1, x2, y2, x, y)
    px, py, dx, dy = x - x1, y - y1, x2 - x1, y2 - y1
    L2 = dx * dx + dy * dy
    if L2:
        t = max(0.0, min(1.0, (px * dx + py * dy) / L2))
        px, py = px - t * dx, py - t * dy
    return r - math.hypot(px, py)


class Plan:
    """Where each zone's region stands, where each road crosses the line into the next block (a
    gatehouse, at the end of a pass) and how the pass winds, each zone's roads and trails, the
    lobes its ground is made of and which land each is, its seas and lakes, and where its river
    runs. All of it follows from the tables above (ZONES, GATES) and a few hashes, so every
    block's process draws the same plan."""

    def __init__(self):
        self.corner = {s["key"]: (MARGIN + BLOCK * s["col"], MARGIN + BLOCK * s["row"]) for s in REGIONS}
        self.centre = {key: (bx + ZONES[key]["city"][0] * SCALE, by + ZONES[key]["city"][1] * SCALE) for key, (bx, by) in self.corner.items()}
        self.disc = {s["key"]: s["R"] + s["rim"] for s in REGIONS}
        self.crossings = []    # where each road crosses the line between its two blocks: a gatehouse
        for n, (low, high, at) in enumerate(GATES, 1):
            missing = [z for z in (low, high) if z not in BY_KEY]
            if missing:
                raise ValueError(f"GATES: {' and '.join(missing)} is no zone of REGIONS (a gate is written once both are)")
            a, b = BY_KEY[low], BY_KEY[high]
            if a["row"] == b["row"] and b["col"] == a["col"] + 1:
                axis, line, at = "x", line_after(a["col"]), self.corner[low][1] + at * SCALE
            elif a["col"] == b["col"] and b["row"] == a["row"] + 1:
                axis, line, at = "y", line_after(a["row"]), self.corner[low][0] + at * SCALE
            else:
                raise ValueError(f"GATES: {low} and {high} are not side by side, low side first")
            # the pass it goes through is this deep either side of the line
            length = PASS[0] + int(h01(n, 8, 331) * (PASS[1] - PASS[0] + 1))
            self.crossings.append(dict(axis=axis, line=line, at=at, low=low, high=high, length=length, n=n))
        self.passes, self.roads, self.trails, self.rivers = {}, {}, {}, {}
        self.lobes, self.seas, self.lakes, self.ridges = {}, {}, {}, {}
        self.left_out = {}     # each zone's ways to a gate GATES hasn't yet (no zone across): (what, side)
        for k, s in enumerate(REGIONS):
            key = s["key"]
            z = ZONES[key]
            bx, by = self.corner[key]
            # the last of each road to a gate: down its pass, winding
            self.passes[key] = [(self.approach(key, c), c) for c in self.crossings if key in (c["low"], c["high"])]
            # A way to a gate there is no zone across yet is left out (a zone's layout is written once, for
            # the world as it will be: design/mmo.md, *The world*), and the others keep the sway they have
            # with it in (their place in the layout's list seeds it)
            self.left_out[key] = [(what, p[1]) for (what, ways) in (("road", z["roads"]), ("trail", z["trails"]))
                                  for way in ways for p in way if p[0] == "gate" and not self.has_gate(key, p[1])]
            if z.get("straight"):
                # a straight zone's ways run through their points as straight lengths, and turn corners (its
                # passes still wind: `approach`)
                self.roads[key] = [polyline(self.points(key, way)) for way in z["roads"] if self.reaches(key, way)]
                self.trails[key] = [polyline(self.points(key, way)) for way in z["trails"] if self.reaches(key, way)]
            else:
                self.roads[key] = [wander(smooth(self.points(key, way)), ROAD_SWAY, 337 + k, j)
                                   for j, way in enumerate(z["roads"]) if self.reaches(key, way)]
                self.trails[key] = [wander(smooth(self.points(key, way)), TRAIL_SWAY, 347 + k, j)
                                    for j, way in enumerate(z["trails"]) if self.reaches(key, way)]
            self.rivers[key] = [self.river(k, j, key, spec) for j, spec in enumerate(z.get("rivers", ()))]
            kit = LANDS[s["biome"]]
            # a lobe is (land, ...) or, a rectangle, ("rect", land, x1, y1, x2, y2)
            self.lobes[key] = [(kit[lobe[1]], shape(("rect",) + tuple(lobe[2:]), bx, by)) if lobe[0] == "rect"
                               else (kit[lobe[0]], shape(lobe[1:], bx, by)) for lobe in z["lobes"]]
            self.seas[key] = [shape(p, bx, by) for p in z.get("seas", ())]
            self.lakes[key] = [(lake[0], shape(lake[1:], bx, by)) for lake in z.get("lakes", ())]
            self.ridges[key] = [shape(p, bx, by) for p in z.get("ridges", ())]

    def ways(self, key):
        """Each way out of a zone's region, as the way it faces."""
        return [SIDES[side] for side in ZONES[key]["ways"]]

    def exit(self, key, side, out=3):
        """Where the way in on that side of a zone's region comes out, `out` cells past its rim."""
        (cx, cy), (ux, uy) = self.centre[key], SIDES[side]
        d = self.disc[key] + out
        return (cx + ux * d, cy + uy * d)

    def crossing(self, key, side):
        """A zone's gate on that side: its crossing."""
        for c in self.crossings:
            if key in (c["low"], c["high"]) and self.side_of(key, c) == side:
                return c
        raise ValueError(f"ZONES: {key} has no gate on its {side} side")

    def has_gate(self, key, side):
        """Has a zone a gate on that side (a row of GATES, with a zone across)?"""
        return any(key in (c["low"], c["high"]) and self.side_of(key, c) == side for c in self.crossings)

    def reaches(self, key, way):
        """Is every gate a way of a zone's layout goes to one GATES has? (A way to one it hasn't yet is
        left out: `left_out`.)"""
        return all(p[0] != "gate" or self.has_gate(key, p[1]) for p in way)

    @staticmethod
    def side_of(key, c):
        low = c["low"] == key
        return ("east" if low else "west") if c["axis"] == "x" else ("south" if low else "north")

    @staticmethod
    def off_line(key, c, d, aside=0.0):
        """The point `d` cells from a crossing's line into a zone, on the gate's own way (or `aside` of it)."""
        a = c["line"] - 0.5 + (-d if c["low"] == key else d)
        return (a, c["at"] + aside) if c["axis"] == "x" else (c["at"] + aside, a)

    def approach(self, key, c):
        """The last of a road to a gate, from the mouth of its pass to the line: straight at the
        gate, and winding from side to side between (none at the mouth, where the road comes in)."""
        n, length = c["n"], c["length"]
        side = 0 if c["low"] == key else 1
        amp = PASS_BENDS[0] + h01(n, 10 + side, 331) * (PASS_BENDS[1] - PASS_BENDS[0])
        turn = PASS_TURN[0] + h01(n, 12 + side, 331) * (PASS_TURN[1] - PASS_TURN[0])
        way = 1 if h01(n, 14 + side, 331) < 0.5 else -1
        pts = []
        for i in range(int((length + 6) * 2), -1, -1):
            d = i / 2.0
            w = 0.0
            if GATE_STRAIGHT < d < length:
                u = (d - GATE_STRAIGHT) / (length - GATE_STRAIGHT)
                w = way * amp * math.sin(math.pi * u) ** 0.6 * math.sin(2 * math.pi * (d - GATE_STRAIGHT) / turn)
            pts.append(self.off_line(key, c, d, w))
        return pts

    def points(self, key, way):
        """A way's points in the world's cells: a point of the layout where it is at this scale,
        ("city", side) where that way in to the region comes out (and a point straight out from it, so
        the way leaves square), ("gate", side) the mouth of that gate's pass (and a point straight out
        from it). The point straight out is LEAD cells out, SCALE times as far at SCALE: the curve through
        a way's points turns by how far apart they are, and a point 26 cells from the mouth with the next
        a thousand off sent the road past the mouth and back (a zone four times as wide, 2026-12-11)."""
        bx, by = self.corner[key]
        out = []
        for i, p in enumerate(way):
            if p[0] == "city":
                pts = [self.exit(key, p[1]), self.exit(key, p[1], LEAD * SCALE)]
            elif p[0] == "gate":
                c = self.crossing(key, p[1])
                pts = [self.off_line(key, c, c["length"] + 6), self.off_line(key, c, c["length"] + 6 + LEAD * SCALE)]
            else:
                pts = [(bx + p[0] * SCALE, by + p[1] * SCALE)]
            out += pts if i == 0 else pts[::-1]
        return out

    def nearest(self, key, x, y):
        """The land of whichever of a zone's lobes (x, y) is deepest in, or nearest to."""
        best, land = -1e18, None
        for (it, s) in self.lobes[key]:
            d = depth_in(s, x, y)
            if d > best:
                best, land = d, it
        return land

    def river(self, k, j, key, spec):
        """A river's points: a smooth curve through its way's points, a point every half cell,
        winding aside from it (less where it runs by the region, none at its ends; past a scale of one,
        slower besides: `slow`), each with how wide the river is there (half its width: it swells and
        narrows, and opens toward its mouth). A point told from the region, so many cells out from its rim,
        is SCALE times as far out (and one written inside the rim, the Citadel's river's ends in its moat,
        where it is: the region is the size it was)."""
        cx, cy = self.centre[key]
        bx, by = self.corner[key]
        disc = self.disc[key]
        way = []
        for p in spec["way"]:
            if p[0] == "city":
                r, a = disc + (p[2] * SCALE if p[2] > 0 else p[2]), math.radians(p[1])
                way.append((cx + r * math.cos(a), cy + r * math.sin(a)))
            else:
                way.append((bx + p[0] * SCALE, by + p[1] * SCALE))
        line = smooth(way)
        along = lengths(line)
        total = along[-1]
        ph = [6.28 * h01(k, j * 8 + n, 361) for n in range(5 if SCALE > 1 else 3)]
        pts = []
        for i, (x, y) in enumerate(line):
            (ax, ay), (qx, qy) = line[max(0, i - 2)], line[min(len(line) - 1, i + 2)]
            L = math.hypot(qx - ax, qy - ay) or 1.0
            nx, ny = -(qy - ay) / L, (qx - ax) / L
            s = along[i]
            out = math.hypot(x - cx, y - cy) - disc
            aside = max(0.0, min(5.0, (out - 22) * 0.2))
            amp = aside * min(1.0, s / 24.0, (total - s) / 24.0)
            m = amp * (0.6 * math.sin(s / 9.0 + ph[0]) + 0.4 * math.sin(s / 21.0 + ph[1]))
            if SCALE > 1:
                m += slow(aside) * min(1.0, s / (24.0 * SCALE), (total - s) / (24.0 * SCALE)) * \
                    (0.6 * math.sin(s / (9.0 * SCALE) + ph[3]) + 0.4 * math.sin(s / (21.0 * SCALE) + ph[4]))
            half = 2.3 + 0.5 * math.sin(s / 13.0 + ph[2]) + 1.2 * max(0.0, 1.0 - (total - s) / 40.0)
            pts.append((x + nx * m, y + ny * m, half, s))
        out = dict(bank=None, bridge="biome", walked=False, reeds=False)
        out.update(spec)
        out.update(pts=pts, length=total)
        return out

    OPPOSITE = {"east": "west", "west": "east", "north": "south", "south": "north"}

    def origin(self, key, apron=False):
        """Where a zone's own coordinates begin in the world's: the corner of its ground (its block,
        and the sea beside it at the world's edge), or with its apron (what its map shows of the
        zones beside it) the corner of that."""
        spec = BY_KEY[key]
        x0, y0, _, _ = span_of(spec)
        if apron:
            x0 -= APRON if zone_beyond(spec, "west") else 0
            y0 -= APRON if zone_beyond(spec, "north") else 0
        return x0, y0

    def gates_of(self, key, apron=False):
        """A zone's gates, in its own coordinates (its block's, or with `apron` its map's): one for
        each road leaving it, named for the side it is on. Its pad is the zone's half of the way
        through the gatehouse, against the line its ground ends on; it leads to the zone across the
        line, to the gate there whose pad meets it; an arrival through it stands on its road ARRIVE
        cells in from the gate's floor; and `sky` is the background of the zone across."""
        x0, y0 = self.origin(key, apron)
        gates = []
        for c in self.crossings:
            if key not in (c["low"], c["high"]):
                continue
            low = c["low"] == key
            name = self.side_of(key, c)
            # across the line: the zone's half of the way through, against its edge; along it, the road's width
            a0 = c["line"] - GATE_BAND if low else c["line"]
            arrive = c["line"] - GATE_BAND - ARRIVE if low else c["line"] + GATE_BAND - 1 + ARRIVE
            t0 = c["at"] - ROAD_HALF
            if c["axis"] == "x":
                pad = dict(x=a0 - x0, y=t0 - y0, width=GATE_BAND, height=2 * ROAD_HALF + 1)
                at = dict(x=arrive - x0, y=c["at"] - y0)
            else:
                pad = dict(x=t0 - x0, y=a0 - y0, width=2 * ROAD_HALF + 1, height=GATE_BAND)
                at = dict(x=c["at"] - x0, y=arrive - y0)
            to = c["high"] if low else c["low"]
            gates.append(dict(name=name, to=to, toGate=self.OPPOSITE[name], pad=pad, arrive=at, sky=BY_KEY[to]["sky"]))
        gates.sort(key=lambda g: ("north", "east", "south", "west").index(g["name"]))
        return gates

    def zone_size(self, key):
        x0, y0, x1, y1 = span_of(BY_KEY[key])
        return (x1 - x0, y1 - y0)

    def zone_box(self, key):
        """The cells of the world a zone's map shows: its block (and the sea beside it at the
        world's edge), and APRON cells of whatever lies past each line it ends on (each side with a
        zone beyond it)."""
        spec = BY_KEY[key]
        x0, y0, x1, y1 = span_of(spec)
        return (x0 - (APRON if zone_beyond(spec, "west") else 0), y0 - (APRON if zone_beyond(spec, "north") else 0),
                x1 + (APRON if zone_beyond(spec, "east") else 0), y1 + (APRON if zone_beyond(spec, "south") else 0))


def plan():
    global _plan
    if _plan is None:
        _plan = Plan()
    return _plan


def hall_half(s, length):
    """Half the width of a pass, `s` cells from the line it leads to (of `length`): the gatehouse's
    own width at the gate, a forecourt before it, then a way eleven wide with one wider room on
    it, and a mouth that opens."""
    if s < 11:
        h = 6.5
    elif s < FORECOURT:
        h = 6.5 + 3.5 * math.sin(math.pi * (s - 11) / (FORECOURT - 11.0))
    else:
        h = 5.4
    room = 0.66 * length
    if abs(s - room) < 6 and s >= FORECOURT:
        h = max(h, 5.4 + 3.0 * math.cos(math.pi * (s - room) / 12.0))
    if s > length - 8:
        h = max(h, 5.4 + (s - (length - 8)) * 0.9)
    return h


# ---------------------------------------------------------------------------
# A block: a region, its wilds, its halves of its borders; which is a zone
# ---------------------------------------------------------------------------

_insides = None


def insides():
    """The insides of the towns' buildings (scripts/generate_interiors.py), as pair_problems takes
    the zones beside one: a zone's name -> (its gates, its size). Each door of a town is paired with
    its inside's door out."""
    global _insides
    if _insides is None:
        _insides = {z: (m["gates"], (m["width"], m["height"])) for z, m in interiors.all_interiors().items()}
    return _insides


# what a cell is kept for: nothing, to stay open, a road, a trail (or a bridge), a river
FREE, CLEAR, ROAD, TRAIL, WATERWAY = 0, 1, 2, 3, 4

# what a cell is of its zone's shape: the range that closes the zone in, its ground, the sea, a lake
RANGE, LAND, SEA, LAKE = 0, 1, 2, 3

# A block's grids are rows of bytes: a tile's id, a flag, which of a few things a cell is, a byte a cell
# (`rows_of`), where each was a list of lists, a pointer a cell, a dozen and more of them, and a block four
# times as wide is nine million cells (plans/mmo-bigger-world-4-generator.md: the whole block made in a sixth
# of the memory, 2026-12-11). A cell's land is its number among the block's lands (`Block.lands`, nought for
# none). What is asked of every cell at once is asked of rows of bits (scripts/map_audit.py: `bits_of`,
# `flood`, `rings`, `grow`), a row a number: what a walk reaches, how far each cell is from the water or a way.
bits_of, cells_in = map_audit.bits_of, map_audit.cells_in
ON = frozenset((1,))            # a grid of flags' set cells, for `bits_of`
NO_LAKE = 255                   # no lake's tile (lay_shape)


def rows_of(w, h, v=0):
    """A grid of small numbers (0 to 255), each `v`: a row of bytes a row."""
    return [bytearray([v]) * w for _ in range(h)]


def flags_of(r, w):
    """A row of bits as a row of bytes, 1 for each set cell."""
    return bytearray(bin(r)[:1:-1].ljust(w, "0").encode().translate(_ONES))


class Near:
    """Things on a block by where they are, in squares of cells: what a step that keeps its distance from
    every thing put down so far asks (is any within so far of here?), where each walked all of them. A camp
    was asked of each of forty; of the six hundred a zone four times as wide has, by every spot of a grid
    eighty thousand points big, it is an hour. The answers are the walk's: the same things, measured the same."""

    def __init__(self, size=64):
        self.size, self.squares = size, {}

    def add(self, x, y, what=None):
        self.squares.setdefault((int(x // self.size), int(y // self.size)), []).append((x, y, what))

    def within(self, x, y, r):
        """Each thing less than `r` from (x, y): (how far, x, y, what was put with it)."""
        size, squares = self.size, self.squares
        for j in range(int((y - r) // size), int((y + r) // size) + 1):
            for i in range(int((x - r) // size), int((x + r) // size) + 1):
                for (ox, oy, what) in squares.get((i, j), ()):
                    d = math.hypot(x - ox, y - oy)
                    if d < r:
                        yield d, ox, oy, what

    def any_within(self, x, y, r):
        for _ in self.within(x, y, r):
            return True
        return False


_ONES = bytes(1 if c == 49 else 0 for c in range(256))
_OPEN = bytes(1 if t in WALKABLE else 0 for t in range(256))     # a row of tiles to a row of flags: open ground


class Block:
    def __init__(self, key):
        self.key = key
        self.spec = spec = BY_KEY[key]
        self.plan = plan()
        self.biome = spec["biome"]
        self.x0, self.y0, self.x1, self.y1 = span_of(spec)
        self.w, self.h = self.x1 - self.x0, self.y1 - self.y0
        self.cx, self.cy = self.plan.centre[key]
        self.disc = self.plan.disc[key]
        # what its sea is laid in: the tile by the land and the one beyond (ZONES' `sea`; water and deep water)
        self.sea_near, self.sea_far = ZONES[key].get("sea", (WATER, DEEP))
        w, h = self.w, self.h
        self.grid = rows_of(w, h, self.sea_far)
        self.fixed = rows_of(w, h)                     # cells the wilderness leaves alone
        self.keep = rows_of(w, h, FREE)
        # which of the wilds' places a cell is, from 1 (-1: a plot or a small thing): two bytes a cell
        self.place = [array("h", [0]) * w for _ in range(h)]
        self.lands = [None]                            # the lands its cells are of, its own and the zones' beside it: by number
        self._land_no = {}
        self.land = None                               # the land each cell of the wilds is: its number in `lands` (lay_shape)
        self.hall = rows_of(w, h)                      # the cells of the passes to its gates
        self.court = rows_of(w, h)                     # ...and of those the forecourts before the gates, which are paved
        self.band = rows_of(w, h)                      # the cells of its halves of its borders
        self.riv = rows_of(w, h)                       # which river a cell is in, from 1
        self.bank = rows_of(w, h)                      # ...or on the bank of
        self.kind = None                               # what each cell is of the zone's shape (lay_shape)
        self.own = None                                # the land of the zone's own each cell is, its sub-area: its number (lay_shape)
        self.decked = rows_of(w, h)                    # the cells of a way that are over water: a bridge's
        self.shore = None                              # how far each cell is from water, as far as anything asks
        self.spawns = []
        self.faults = []
        self.notes = []
        self.wilds = []        # (x, y, radius, what)
        self.wilds_near, self.wilds_widest = Near(128), 0      # ...by where they stand (`take_wild`), and the widest of them
        self.camps_near, self.chests_near = Near(), Near()     # its camps and its chest's spots, by where they stand
        self.claim = rows_of(w, h)                     # the cells a place, a plot or a small thing has taken, and the room it keeps round it
        self.counts = dict(stamps=0, plots=0, bridges=0)
        self.camps = []        # where its mobs live: dict(x, y, radius, mob, count, area), in the block's own coordinates
        self.npcs = []         # where its people stand: dict(npc, x, y), in the block's own coordinates
        self.chests = []       # where its chest of gold may stand: dict(x, y), in the block's own coordinates
        self.chests_by_land = None      # ...and, found a land at a time, how many each land has (place_chests)
        self.places_wanted = 0          # how many places its wilds wanted (place_wilds)
        self.doors = []        # its town's doors into its buildings: dict(name, pad, arrive), in the block's own coordinates
        self.wonders = []      # its wonders: dict(key, name, x, y, radius), in the block's own coordinates
        self.landmarks = []    # the landmarks standing in them: dict(kind, x, y), the same; and after them its curios'
        self.curios = 0        # how many of its landmarks are curios, scattered over its wilds (place_curios)
        # the lines this block ends on, each with the zone either side of it: (axis, line, low, high); a
        # side with no zone beyond it is the world's edge (its margin of sea), and has no border
        self.borders = []
        col, row = spec["col"], spec["row"]
        for (axis, i, lo, hi) in (("x", col, "west", "east"), ("y", row, "north", "south")):
            if zone_beyond(spec, lo):
                self.borders.append((axis, line_after(i - 1), zone_beyond(spec, lo)["key"], key))
            if zone_beyond(spec, hi):
                self.borders.append((axis, line_after(i), key, zone_beyond(spec, hi)["key"]))
        for (what, side) in self.plan.left_out[key]:
            self.notes.append(f"its {what} to a gate on its {side} side is left out: there is no zone across yet")
        self.box = box = (self.x0, self.y0, self.x1, self.y1)
        self.share = {"x": Share(1711, *box), "y": Share(1721, *box)}
        self.warp = Noise(40.0, 1731, *box)
        self.crags = Noise(7.0, 1611, *box)
        self.lwx, self.lwy = Noise(45.0, 1741, *box), Noise(45.0, 1743, *box)
        self.ledge = Share(1751, *box)
        self.rough = Noise(12.0, 1761, *box)
        self._patches, self._woods, self._near = {}, {}, {}

    def inside(self, x, y):
        return self.x0 <= x < self.x1 and self.y0 <= y < self.y1

    def land_no(self, it):
        """A land's number among this block's (`lands`), which is what a cell of `land` or `own` holds."""
        n = self._land_no.get(id(it))
        if n is None:
            n = self._land_no[id(it)] = len(self.lands)
            self.lands.append(it)
        return n

    # -- which zone's a cell of the wilds is, and which of its lands ----------------------------

    def zone_at(self, x, y):
        """The zone whose wilds (x, y) is laid as: its block's own, but for the patches of the next
        block's that come in toward the line between them. Along each line the same question is
        asked on both sides (is this cell the high side's?), of the same noise, with the share that
        says yes rising from none BLEND cells before the line through a half on it to all BLEND
        past it: so a patch that straddles the line is one patch."""
        best, near = self.key, None
        for (axis, line, low, high) in self.borders:
            t = (x if axis == "x" else y) + 0.5 - line
            if abs(t) > BLEND + BLEND_WARP:
                continue
            t += (self.warp.at(x, y) - 0.5) * 2 * BLEND_WARP
            if abs(t) >= BLEND:
                continue
            it = high if self.share[axis].below(x, y, 0.5 + 0.5 * t / BLEND) else low
            if it != self.key and (near is None or abs(t) < near):
                best, near = it, abs(t)
        return best

    def land_far(self, key, x, y):
        """Which of a zone's lands (x, y) would be (its number: `lands`), told to six cells: for a cell
        none of this zone's lobes reaches, and for the next zone's lands, which come in toward the line
        between the two (`zone_at`)."""
        # (int(), not a floor: the nine's warped cells dip a little below nought in their west and north
        # margins, where a floor would move them; a bucket a cell narrower there is nothing to the rest)
        k = (key, int(x) // 6, int(y) // 6)
        it = self._near.get(k)
        if it is None:
            it = self._near[k] = self.land_no(self.plan.nearest(key, k[1] * 6 + 3, k[2] * 6 + 3))
        return it

    def spread(self, src, limit):
        """How far each cell of the block is from the nearest cell of `src` (rows of bits), as far as
        `limit` (and `limit` for whatever is further): a walk of eight ways out from them, a ring at
        a time (map_audit.rings). Rows of bytes."""
        return map_audit.rings(src, self.w, limit)

    def shape_cells(self, step=1):
        """What every cell of the block is of the zone's shape, before its ways are cut through it
        (`lay_shape`): (the land of the zone's own it is, the land it is laid as, what it is of the shape,
        the tile of the lake it is in), each a grid of bytes, a land by its number (`lands`). With `step`,
        of every so many cells each way alone (grids that much smaller: cell (i, j) of them the block's
        (i * step, j * step)), which is what `--plan` draws a zone by when a block is too wide to look at a
        pixel a cell."""
        x0, y0, x1, y1, key = self.x0, self.y0, self.x1, self.y1, self.key
        xs, ys = range(x0, x1, step), range(y0, y1, step)
        w, h = len(xs), len(ys)
        lwx, lwy, rough = self.lwx, self.lwy, self.rough
        # A straight zone (ZONES' `straight`, the Metropolis's grid of blocks) is read where each cell is: its
        # outline and the lines between its lands neither wander nor are rough, and two lands meet on a line
        straight = bool(ZONES[key].get("straight"))
        # ...and any other's wander slower besides past a scale of one (SLOW_WARP, SLOW_ROUGH: none at one)
        slow_warp, slow_rough = (0.0, 0.0) if straight else (slow(SLOW_WARP[0]), slow(SLOW_ROUGH[0]))
        warp = 0.0 if straight else LAND_WARP + slow_warp
        roughest = COAST_ROUGH + slow_rough
        # where each cell is read (WX, WY) and how rough the outline is there (RO): rows of doubles
        if straight:
            WX = [array("d", [x + 0.5 for x in xs])] * h
            WY = [array("d", [y + 0.5]) * w for y in ys]
            RO = [array("d", [0.0]) * w] * h
        else:
            WX = [array("d", [x + 0.5 + (v - 0.5) * 2 * LAND_WARP for (x, v) in zip(xs, lwx.row(x0, x1, y, step))]) for y in ys]
            WY = [array("d", [y + 0.5 + (v - 0.5) * 2 * LAND_WARP for v in lwy.row(x0, x1, y, step)]) for y in ys]
            RO = [array("d", [(v - 0.5) * 2 * COAST_ROUGH for v in rough.row(x0, x1, y, step)]) for y in ys]
            if slow_warp:
                across = SLOW_WARP[1] * SCALE
                swx, swy = Noise(across, 1745, *self.box), Noise(across, 1747, *self.box)
                srough = Noise(SLOW_ROUGH[1] * SCALE, 1763, *self.box)
                for (y, wxr, wyr, ror) in zip(ys, WX, WY, RO):
                    for i, v in enumerate(swx.row(x0, x1, y, step)):
                        wxr[i] += (v - 0.5) * 2 * slow_warp
                    for i, v in enumerate(swy.row(x0, x1, y, step)):
                        wyr[i] += (v - 0.5) * 2 * slow_warp
                    for i, v in enumerate(srough.row(x0, x1, y, step)):
                        ror[i] += (v - 0.5) * 2 * slow_rough

        def span(lo, hi, low, high, first):
            """The cells of the grid from the world's `lo` up to `hi`, held to the block's (`low` to `high`)."""
            lo, hi = max(low, lo), min(high, hi)
            return range(-(-(lo - first) // step), -(-(hi - first) // step))

        def cells_of(shape, reach):
            """Every cell of the grid within `reach` of a shape: (gx, gy, how deep in it)."""
            lx1, ly1, lx2, ly2, r = shape
            if r is None:       # a rectangle: how far from its nearest side
                across = span(math.floor(lx1 - reach - warp), math.floor(lx2 + reach + warp) + 1, x0, x1, x0)
                for gy in span(math.floor(ly1 - reach - warp), math.floor(ly2 + reach + warp) + 1, y0, y1, y0):
                    wxr, wyr = WX[gy], WY[gy]
                    for gx in across:
                        f = rect_depth(lx1, ly1, lx2, ly2, wxr[gx], wyr[gx])
                        if f > -reach:
                            yield gx, gy, f
                return
            m = r + reach + warp
            across = span(math.floor(min(lx1, lx2) - m), math.floor(max(lx1, lx2) + m) + 1, x0, x1, x0)
            dx, dy = lx2 - lx1, ly2 - ly1
            L2 = dx * dx + dy * dy
            for gy in span(math.floor(min(ly1, ly2) - m), math.floor(max(ly1, ly2) + m) + 1, y0, y1, y0):
                wxr, wyr = WX[gy], WY[gy]
                for gx in across:
                    px, py = wxr[gx] - lx1, wyr[gx] - ly1
                    if L2:
                        t = (px * dx + py * dy) / L2
                        if t > 0.0:
                            if t > 1.0:
                                t = 1.0
                            px -= t * dx
                            py -= t * dy
                    f = r - math.sqrt(px * px + py * py)
                    if f > -reach:
                        yield gx, gy, f

        # the lobe each cell is deepest in, and the next deepest of another land: how deep (rows of doubles), and
        # which land, by its number (nought: none)
        NEG = -1e9
        f1, f2 = [array("d", [NEG]) * w for _ in range(h)], [array("d", [NEG]) * w for _ in range(h)]
        a1, a2 = rows_of(w, h), rows_of(w, h)
        for (land_of_it, shape) in self.plan.lobes[key]:
            it = self.land_no(land_of_it)
            for gx, gy, f in cells_of(shape, 2 * LAND_EDGE + roughest + 1):
                if a1[gy][gx] == it:
                    if f > f1[gy][gx]:
                        f1[gy][gx] = f
                elif f > f1[gy][gx]:
                    f2[gy][gx], a2[gy][gx] = f1[gy][gx], a1[gy][gx]
                    f1[gy][gx], a1[gy][gx] = f, it
                elif a2[gy][gx] == it:
                    if f > f2[gy][gx]:
                        f2[gy][gx] = f
                elif f > f2[gy][gx]:
                    f2[gy][gx], a2[gy][gx] = f, it
        lake = rows_of(w, h, NO_LAKE)       # the tile of the lake a cell is in
        for (tile, shape) in self.plan.lakes[key]:
            for gx, gy, f in cells_of(shape, roughest + 1):
                if f + RO[gy][gx] > 0:
                    lake[gy][gx] = tile
        ridge = rows_of(w, h)               # is a cell on a ridge: the range, standing in the zone's ground
        for shape in self.plan.ridges[key]:
            for gx, gy, f in cells_of(shape, roughest + 1):
                if f + RO[gy][gx] > 0:
                    ridge[gy][gx] = 1
        sea = rows_of(w, h, 1 if ZONES[key].get("barrier") == "sea" else 0)
        for shape in self.plan.seas[key]:
            for gx, gy, f in cells_of(shape, roughest + 1):
                if f + RO[gy][gx] > 0:
                    sea[gy][gx] = 1
        # The sides at the world's edge (no zone beyond: the grid ends there, or the cell is empty): the
        # sea round the world is measured to the nearest of them, from each column and each row
        far = self.w + self.h
        at_edge = {side: zone_beyond(self.spec, side) is None for side in ("west", "east", "north", "south")}
        coastal = any(at_edge.values())
        edge_x = [min(x - x0 if at_edge["west"] else far, x1 - 1 - x if at_edge["east"] else far) for x in xs]
        edge_y = [min(y - y0 if at_edge["north"] else far, y1 - 1 - y if at_edge["south"] else far) for y in ys]
        strand, bays = Noise(23.0, 1301, *self.box), Noise(70.0, 1311, *self.box)
        ledge, lands = self.ledge, self.lands
        # (a cell is asked whose wilds it is only within the blend of a line the block ends on: `zone_at`)
        blend = BLEND + BLEND_WARP
        by_x, by_y = bytearray(w), bytearray(h)
        for (axis, line, _, _) in self.borders:
            if axis == "x":
                for gx, x in enumerate(xs):
                    if abs(x + 0.5 - line) <= blend:
                        by_x[gx] = 1
            else:
                for gy, y in enumerate(ys):
                    if abs(y + 0.5 - line) <= blend:
                        by_y[gy] = 1
        own, land, kind = rows_of(w, h), rows_of(w, h), rows_of(w, h, RANGE)
        for gy, y in enumerate(ys):
            a1r, a2r, f1r, f2r, wxr, wyr, ror = a1[gy], a2[gy], f1[gy], f2[gy], WX[gy], WY[gy], RO[gy]
            ownr, landr, kindr, laker, sear, ridger = own[gy], land[gy], kind[gy], lake[gy], sea[gy], ridge[gy]
            fixedr, hallr = self.fixed[y - y0], self.hall[y - y0]
            blended, ey = by_y[gy], edge_y[gy]
            for gx, x in enumerate(xs):
                a = a1r[gx]
                if not a:
                    it = self.land_far(key, wxr[gx], wyr[gx])
                else:
                    it, b = a, a2r[gx]
                    if b and not straight:
                        t = (f1r[gx] - f2r[gx]) / 2      # how far inside the deeper lobe's land
                        if t < LAND_EDGE:
                            lo, hi = (a, b) if lands[a]["key"] < lands[b]["key"] else (b, a)
                            toward_hi = -t if a == lo else t
                            it = hi if ledge.below(x, y, 0.5 + 0.5 * toward_hi / LAND_EDGE) else lo
                ownr[gx] = it
                if blended or by_x[gx]:
                    zone = self.zone_at(x, y)
                    landr[gx] = it if zone == key else self.land_far(zone, wxr[gx], wyr[gx])
                else:
                    landr[gx] = it
                if fixedr[x - x0]:
                    kindr[gx] = LAND            # the region
                    continue
                if coastal:
                    edge = min(edge_x[gx], ey)
                    if edge < 48 and edge + (strand.at(x, y) - 0.5) * 14 + (bays.at(x, y) - 0.5) * 18 < 17:
                        kindr[gx] = SEA         # the sea round the world
                        continue
                if hallr[x - x0]:
                    kindr[gx] = LAND
                elif laker[gx] != NO_LAKE:
                    kindr[gx] = LAKE
                elif ridger[gx]:
                    pass                        # a ridge: the range (a way across it has its cut: lay_shape)
                elif f1r[gx] + ror[gx] > 0:
                    kindr[gx] = LAND
                elif sear[gx]:
                    kindr[gx] = SEA
        return own, land, kind, lake

    def lay_shape(self):
        """The zone's shape, and the land every cell of it is (design/mmo.md, *The world*).

        Its ground is its lobes together (Plan.lobes: rounds and lengths of ground laid out by hand,
        each one of its lands), every cell read a little aside from where it is, so its outline and
        the line between two lands wander (LAND_WARP), and the outline is rough besides
        (COAST_ROUGH); past a scale of one, each slower besides (SLOW_WARP, SLOW_ROUGH). A cell is the land of the lobe it is deepest in, and within LAND_EDGE of
        another's, one or the other in patches (one question, asked the same from both sides).
        Toward a line between two blocks it is the next zone's land in patches (`zone_at`). All of that
        is `shape_cells`.

        Whatever is not its ground is the sea (the world's edge always; a zone's `seas`, or all of
        it for a zone whose barrier is the sea), a lake cut out of the ground (`lakes`), or the
        range that closes the zone in, which `lay_borders` builds. A way is never stopped: where a
        road or a trail crosses a range there is a cut through it, and where it crosses water a
        bridge, seven wide at the least. The water is painted here, shallow by the land and deep
        beyond, and kept (`fixed`)."""
        x0, y0, w, h, key = self.x0, self.y0, self.w, self.h, self.key
        straight = bool(ZONES[key].get("straight"))
        lands = self.lands
        self.own, self.land, self.kind, lake = self.shape_cells()
        kind, fixed = self.kind, self.fixed
        # the ways: a cut where one crosses a range, a bridge where one crosses water
        keep, bridge = self.keep, self.decked
        was = [row[:] for row in kind]
        ragged = Noise(6.0, 1771, *self.box)
        roads = self.plan.roads[key] + [pts for (pts, _) in self.plan.passes[key]]
        for (lines, half, what) in ((roads, ROAD_HALF, ROAD), (self.plan.trails[key], TRAIL_HALF, TRAIL)):
            for pts in lines:
                for (px, py) in pts[::2]:
                    cx, cy = math.floor(px), math.floor(py)
                    if not self.inside(cx, cy):
                        continue
                    at = was[cy - y0][cx - x0]
                    cut = half + 1.5 + (DEFILE + (ragged.at(px, py) - 0.5) * 2.4 if at == RANGE else 0.0)
                    over = (max(half, BRIDGE_HALF) if at in (SEA, LAKE) else half) + 0.5
                    k = int(max(cut, over)) + 1
                    for yy in range(cy - k, cy + k + 2):
                        for xx in range(cx - k, cx + k + 2):
                            if not self.inside(xx, yy):
                                continue
                            gx, gy = xx - x0, yy - y0
                            c = kind[gy][gx]
                            if c == LAND or fixed[gy][gx]:
                                continue
                            d = math.hypot(xx - px, yy - py)
                            if c == RANGE:
                                if d <= cut:
                                    kind[gy][gx] = LAND
                            elif d <= over:
                                bridge[gy][gx] = True
                                if keep[gy][gx] != ROAD:
                                    keep[gy][gx] = what
        # a river goes through a range by a gorge of its own
        for river in self.plan.rivers[key]:
            for (px, py, half, _) in river["pts"][::2]:
                cx, cy = math.floor(px), math.floor(py)
                if not self.inside(cx, cy) or was[cy - y0][cx - x0] != RANGE:
                    continue
                k = int(half) + 3
                for yy in range(cy - k, cy + k + 1):
                    for xx in range(cx - k, cx + k + 1):
                        if self.inside(xx, yy) and kind[yy - y0][xx - x0] == RANGE and math.hypot(xx - px, yy - py) <= half + 2.5:
                            kind[yy - y0][xx - x0] = LAND
        del was
        # ground no way reaches is no ground of the zone's: an islet the outline's wandering cut off
        # goes under the water beside it, a pocket in a range is the range's
        full = (1 << w) - 1
        ground = bits_of(kind, (LAND,))
        reached = map_audit.flood([a | b for (a, b) in zip(ground, bits_of(bridge, ON))], w,
                                  {self.cy - y0: 1 << (self.cx - x0)})
        seas, lakes = bits_of(kind, (SEA,)), bits_of(kind, (LAKE,))
        lost = 0
        for (n, piece) in map_audit.pieces_of([a & ~b for (a, b) in zip(ground, reached)], w, diagonal=False):
            # what lies beside it, a step to a side: the sea, else a lake (its tile), else the range
            by_sea, tile = False, None
            for gy, r in piece.items():
                for (yy, beside) in ((gy, ((r << 1) | (r >> 1)) & full & ~r), (gy - 1, r & ~piece.get(gy - 1, 0)),
                                     (gy + 1, r & ~piece.get(gy + 1, 0))):
                    if 0 <= yy < h and beside:
                        if beside & seas[yy]:
                            by_sea = True
                        for gx in cells_in(beside & lakes[yy]):
                            tile = lake[yy][gx]
            to = SEA if by_sea else LAKE if tile is not None else RANGE
            for gy, r in piece.items():
                row = kind[gy]
                for gx in cells_in(r):
                    row[gx] = to
                    if to == LAKE:
                        lake[gy][gx] = tile
            lost += n
        if lost > 4000 * SCALE * SCALE:
            self.notes.append(f"{lost} cells of its lobes are reached by no way: under the water, or the range's")
        # the water: shallow by the land, deep beyond (a lake of water too); the sea in the zone's own (`sea`:
        # water and deep water unless it says otherwise, the Aerie's cloud); and how far the ground is from it
        wet = [k & ~b & ~f for (k, b, f) in zip(bits_of(kind, (SEA, LAKE)), bits_of(bridge, ON), bits_of(fixed, ON))]
        off = self.spread([~r & full for r in wet], SHALLOWS + 4)
        self.shore = self.spread(wet, SHORE_CLEAR + 2)
        depth = Noise(9.0, 1781, *self.box)
        near, far = self.sea_near, self.sea_far
        g, land = self.grid, self.land
        for gy in range(h):
            if not wet[gy] and not any(bridge[gy]):
                continue
            kindr, fixedr = kind[gy], fixed[gy]
            for gx in range(w):
                if fixedr[gx] or kindr[gx] not in (SEA, LAKE):
                    continue
                if bridge[gy][gx]:
                    g[gy][gx] = lands[land[gy][gx]]["bridge"]
                elif kindr[gx] == LAKE:
                    tile = lake[gy][gx]
                    if tile == WATER and off[gy][gx] > SHALLOWS + (depth.at(x0 + gx, y0 + gy) - 0.5) * 5:
                        tile = DEEP
                    g[gy][gx] = tile
                elif straight:
                    # a straight zone's canals deepen as dug ones do: the shallows along every quay as wide
                    g[gy][gx] = far if near != far and off[gy][gx] > SHALLOWS else near
                else:
                    g[gy][gx] = far if near != far and off[gy][gx] > SHALLOWS + (depth.at(x0 + gx, y0 + gy) - 0.5) * 5 else near
                fixedr[gx] = True

    def patches(self, scale, k):
        p = self._patches.get((scale, k))
        if p is None:
            p = self._patches[(scale, k)] = Patches(float(scale), 1801 + 7 * k + int(scale * 13), *self.box)
        return p

    def woods(self, grain):
        w = self._woods.get(grain)
        if w is None:
            w = self._woods[grain] = Woods(grain, 1901 + grain * 5, *self.box)
        return w

    # -- the region ---------------------------------------------------------

    def place_region(self):
        spec = self.spec
        t = time.time()
        self.made = made = spec["make"]()
        if made.radius != spec["R"] or made.background != spec["sky"]:
            self.faults.append(f"{made.name} is made with radius {made.radius} under '{made.background}': the table says "
                               f"{spec['R']} and '{spec['sky']}'")
        self.faults += list(getattr(made, "faults", []))
        if getattr(made, "filled", 0):
            self.notes.append(f"{made.filled} cells of {made.name} were too tight and filled")
        R, disc, c = made.radius, self.disc, made.c
        for dy in range(-disc, disc + 1):
            for dx in range(-disc, disc + 1):
                if dx * dx + dy * dy <= disc * disc:
                    self.grid[self.cy + dy - self.y0][self.cx + dx - self.x0] = made.grid[c + dy][c + dx]
                    self.fixed[self.cy + dy - self.y0][self.cx + dx - self.x0] = True
        for (sx, sy) in made.spawns:
            if math.hypot(sx - c, sy - c) <= R:
                self.spawns.append((self.cx + sx - c, self.cy + sy - c))
        self.made_in = time.time() - t

    def cut_gates(self):
        """A way through the region's rim on each side its zone's layout says (ZONES, `ways`), for a
        road or a trail to leave by: from a little inside its arena out past the rim, nine cells wide
        (seven over water or space), of the region's own road."""
        spec, R, disc = self.spec, self.spec["R"], self.disc
        gate, half = spec["gate"], spec["half"]
        for (ux, uy) in self.plan.ways(self.key):
            for d in range(R - 14, disc + 4):
                for t in range(-half, half + 1):
                    x, y = self.cx + ux * d - uy * t - self.x0, self.cy + uy * d + ux * t - self.y0
                    cur = self.grid[y][x]
                    # inside the arena only what stands in the way goes; through the rim and a few
                    # cells past it, all of it is the gate
                    if d > R or cur not in WALKABLE:
                        self.grid[y][x] = gate.get(cur, gate[None]) if isinstance(gate, dict) else gate
                    self.fixed[y][x] = True

    # -- the town's marked buildings: a shop, a tavern and a bank, each with its door ---------------

    def place_buildings(self):
        """The doors into the town's three marked buildings (design/mmo.md, *Buildings*): the
        Citadel's and the Acropolis's are buildings of the town already (realm_places gave them their
        doors), and an arena's are built here, on its table's sites (BUILDINGS), with their doors
        (`build`). Each door's pad, threshold before the building's wall, is a gate into the
        building's inside (`door_gates`)."""
        cx, cy = self.cx - self.x0, self.cy - self.y0
        doors = []
        k = self.made.c
        for d in getattr(self.made, "doors", []):
            doors.append(dict(d, pad=dict(d["pad"], x=d["pad"]["x"] - k + cx, y=d["pad"]["y"] - k + cy),
                              arrive=dict(x=d["arrive"]["x"] - k + cx, y=d["arrive"]["y"] - k + cy)))
        spec = BUILDINGS.get(self.key)
        if spec:
            canvas = places.Canvas()
            for (kind, x0, y0, w, h, face, at, wall, roof) in spec["sites"]:
                d = places.marked_building(canvas, kind, x0, y0, w, h, wall, roof, face, at, spec["light"])
                doors.append(dict(d, pad=dict(d["pad"], x=d["pad"]["x"] + cx, y=d["pad"]["y"] + cy),
                                  arrive=dict(x=d["arrive"]["x"] + cx, y=d["arrive"]["y"] + cy)))
            self.build(canvas, cx, cy)
        order = {b: i for i, b in enumerate(map_audit.BUILDINGS)}
        self.doors = sorted(doors, key=lambda d: order.get(d["name"], len(order)))

    def build(self, canvas, cx, cy):
        """Lay what `canvas` has (cells as offsets from (cx, cy), the region's middle in the block's
        cells) over the region, BUILT_CLEAR cells clear of any other cover: cover in a piece of
        BUILT_MOVES cells or fewer within that is taken up, its ground laid where it stood (a rock, a
        snowman, a tree), and anything else there is a fault, as is a spawn point within it, a built
        cell on water or on one of the region's axes (where its ways in run)."""
        g = self.grid
        built = {(cx + x, cy + y): t for (x, y), t in canvas.cells.items()}
        r = BUILT_CLEAR
        near = {(x + ox, y + oy) for (x, y) in built for oy in range(-r, r + 1) for ox in range(-r, r + 1)}
        moved = set()
        for (x, y) in sorted(near):
            if (x, y) in moved or g[y][x] in WALKABLE:
                continue
            # the piece of cover this is (corner to corner), up to just past what may be moved
            piece, stack = {(x, y)}, [(x, y)]
            while stack and len(piece) <= BUILT_MOVES:
                px, py = stack.pop()
                for oy in (-1, 0, 1):
                    for ox in (-1, 0, 1):
                        q = (px + ox, py + oy)
                        if q not in piece and 0 <= q[0] < self.w and 0 <= q[1] < self.h and g[q[1]][q[0]] not in WALKABLE:
                            piece.add(q)
                            stack.append(q)
            if len(piece) > BUILT_MOVES or any(g[py][px] in POOLS for (px, py) in piece):
                self.faults.append(f"a building at ({x},{y}) stands within {r} cells of cover that can't be moved "
                                   f"({len(piece)} cells and more, or water)")
                continue
            count = {}
            for (px, py) in piece:
                for oy in (-1, 0, 1):
                    for ox in (-1, 0, 1):
                        t = g[py + oy][px + ox]
                        if t in WALKABLE:
                            count[t] = count.get(t, 0) + 1
            if not count:
                self.faults.append(f"a building at ({x},{y}) stands on cover with no ground round it")
                continue
            ground = min(count, key=lambda t: (-count[t], t))
            for (px, py) in piece:
                g[py][px] = ground
            moved |= piece
        for (x, y) in built:
            if abs(x - cx) <= ROAD_HALF + 2 or abs(y - cy) <= ROAD_HALF + 2:
                self.faults.append(f"a building at ({x},{y}) stands on the region's axis, where a way in runs")
                break
        for (sx, sy) in self.spawns:
            sx, sy = sx - self.x0, sy - self.y0
            if any(max(abs(sx - x), abs(sy - y)) <= r for (x, y) in built):
                self.faults.append(f"the spawn point at ({sx},{sy}) is within {r} cells of a building")
        for (x, y), t in built.items():
            g[y][x] = t
        if moved:
            self.notes.append(f"{len(moved)} cells of cover were taken up from round its buildings")

    def door_gates(self, apron=False):
        """The town's doors as gates (each `door`): named for its building, leading to the building's
        inside (`<zone>_<building>`, a zone of its own: scripts/generate_interiors.py) and to its door
        out, its pad and where someone coming out stands, in the block's own coordinates or (with
        `apron`) its map's; and after them its wonders' doors, each named for its wonder and leading to the
        adventure beneath it the same way (`<zone>_<wonder>`: scripts/generate_adventures.py)."""
        bx, by = self.plan.origin(self.key)
        ax, ay = self.plan.origin(self.key, apron)
        dx, dy = bx - ax, by - ay
        return [dict(name=d["name"], to=f"{self.key}_{d['name']}", toGate=map_audit.DOOR_OUT, door=True,
                     pad=dict(d["pad"], x=d["pad"]["x"] + dx, y=d["pad"]["y"] + dy),
                     arrive=dict(x=d["arrive"]["x"] + dx, y=d["arrive"]["y"] + dy)) for d in self.doors]

    # -- the roads, the trail and its spurs, the passes ------------------------------------------

    def stamp(self, pts, half, clear, what):
        keep = self.keep
        for p in pts:
            px, py = p[0], p[1]
            if not (self.x0 - clear - 1 <= px < self.x1 + clear + 1 and self.y0 - clear - 1 <= py < self.y1 + clear + 1):
                continue
            for y in range(math.floor(py) - clear, math.floor(py) + clear + 2):
                for x in range(math.floor(px) - clear, math.floor(px) + clear + 2):
                    if self.inside(x, y):
                        d = math.hypot(x - px, y - py)
                        if d <= half + 0.5:
                            if keep[y - self.y0][x - self.x0] != ROAD:
                                keep[y - self.y0][x - self.x0] = what
                        elif d <= clear and keep[y - self.y0][x - self.x0] == FREE:
                            keep[y - self.y0][x - self.x0] = CLEAR

    def my_crossings(self):
        """This block's gates: (the points of the pass to it, the crossing) for each."""
        return self.plan.passes[self.key]

    def lay_roads(self):
        """The zone's ways, as its layout draws them (Plan): its roads, seven wide, from its
        region's ways in to the mouths of its gates' passes, winding a little; its trails, five
        wide, out into each of its lands; and the pass each road goes to its gate by, straight
        through the border at the gate and winding before it, cut through the range the border is
        there (`hall_half`: how wide, by how far from the line)."""
        for pts in self.plan.roads[self.key]:
            self.stamp(pts, ROAD_HALF, CLEAR_OF_ROADS, ROAD)
        for (pts, _) in self.my_crossings():
            self.stamp(pts, ROAD_HALF, CLEAR_OF_ROADS, ROAD)
        for trail in self.plan.trails[self.key]:
            self.stamp(trail, TRAIL_HALF, CLEAR_OF_TRAILS, TRAIL)
        hall, keep = self.hall, self.keep
        for (pts, c) in self.my_crossings():
            ragged = Noise(5.0, 1651 + c["n"], 0, 0, 120, 8)
            for (px, py) in pts:
                if not self.inside(math.floor(px), math.floor(py)):
                    continue
                s = abs((px if c["axis"] == "x" else py) - (c["line"] - 0.5))
                if s > c["length"] + 1:
                    continue
                half = hall_half(s, c["length"]) + (ragged.at(s, 3) - 0.5) * 1.2
                k = int(half) + 1
                for y in range(math.floor(py) - k, math.floor(py) + k + 2):
                    for x in range(math.floor(px) - k, math.floor(px) + k + 2):
                        if self.inside(x, y) and math.hypot(x - px, y - py) <= half:
                            hall[y - self.y0][x - self.x0] = True
                            # the court ends on a line of the grid, square to the gate: its paving is
                            # built in pieces, and any other edge to it is a staircase
                            if abs((x if c["axis"] == "x" else y) - (c["line"] - 0.5)) < FORECOURT:
                                self.court[y - self.y0][x - self.x0] = True
                            if keep[y - self.y0][x - self.x0] == FREE:
                                keep[y - self.y0][x - self.x0] = CLEAR

    # -- the borders between the zones --------------------------------------

    def lay_borders(self):
        """This block's half of the border along each line it ends on, from the sea at one end of
        the world to the sea at the other: a range BAND cells deep from the line at the least and
        RANGE deeper where it stands thick, its face wandering a cell or two, of what closes in the
        land each cell of it is (`wall`: every one stops a shot; near the line that is as much the
        next block's as this one's). **Round a gate it is as deep as the gate's pass is long**
        (PASS_FLAT either side of it, falling away over PASS_SLOPE more), and the pass is cut
        through it (`hall`): so a road comes to its gate down a long way between two walls, and
        the range is what a traveller sees ahead from the trail. It is cut nowhere else. At the
        line is the gatehouse: the way through, the road's width, paved with the gate's floor (this
        block's half of it is its zone's pad), and a tower either side of its mouth. Nothing of it
        is the wilderness's to paint."""
        g, fixed, band, hall, keep = self.grid, self.fixed, self.band, self.hall, self.keep
        for (axis, line, low, high) in self.borders:
            side = 1 if (self.x0 if axis == "x" else self.y0) == line else -1     # this block is the high side, or the low
            k = LINE_K[(axis, (line - MARGIN) // BLOCK - 1)]
            houses = [(c["at"], c["length"]) for c in self.plan.crossings if c["axis"] == axis and c["line"] == line]
            salt = 1601 + 4 * k + 2 * (side > 0) + (axis == "y") * 16
            # (along the line from end to end of the world, whichever way it runs; its row of the noise, 40k + 20)
            along = (min(X0, Y0), 0, max(X1, Y1), 40 * k + 60)
            wander, thick = Noise(9.0, salt, *along), Noise(38.0, salt + 100, *along)
            t0, t1 = (self.y0, self.y1) if axis == "x" else (self.x0, self.x1)
            for t in range(t0, t1):
                w = int(round((wander.at(t, 40 * k + 20) - 0.5) * 4 * BAND_WANDER))
                deep = BAND + int(round(max(0.0, thick.at(t, 40 * k + 20) - 0.38) / 0.62 * RANGE))
                gate = None
                for (at, length) in houses:
                    dt = abs(t - at)
                    if dt <= ROAD_HALF + TOWER:
                        gate = at
                    # each flank of the range its own: how far it stays at its full depth, how fast it falls away
                    flank = salt * 4 + (1 if t > at else 0) + at
                    flat = PASS_FLAT + int(h01(flank, 1, 1621) * 12)
                    slope = PASS_SLOPE - 14 + int(h01(flank, 2, 1621) * 28)
                    if dt <= flat:
                        deep = max(deep, length)
                    elif dt < flat + slope:
                        deep = max(deep, int(round(length * 0.5 * (1 + math.cos(math.pi * (dt - flat) / slope)))))
                deep += max(-BAND_WANDER, min(BAND_WANDER, w))
                for i in range(deep):
                    a = line + i if side > 0 else line - 1 - i
                    x, y = (a, t) if axis == "x" else (t, a)
                    gx, gy = x - self.x0, y - self.y0
                    if gate is not None:
                        # the gatehouse's own columns: the way through, and a tower either side of it
                        if abs(t - gate) <= ROAD_HALF and i < GATE_BAND + TOWER_OUT:
                            if i < GATE_BAND:
                                g[gy][gx] = GATE_FLOOR
                                fixed[gy][gx] = True
                            continue
                        if GATE_BAND - TOWER_IN <= i < GATE_BAND + TOWER_OUT:
                            g[gy][gx] = GATEHOUSE
                            fixed[gy][gx] = True
                            continue
                    if i >= GATE_BAND + TOWER_OUT and hall[gy][gx]:
                        continue
                    band[gy][gx] = True
        # and whatever of the block is neither the zone's ground nor water: the range that closes
        # its shape in (lay_shape), as deep as the block has room for. (The range is most of many a block:
        # from here it is rows of bits, `range_`, and `band` is made of them again a row at a time.)
        w, h = self.w, self.h
        full = (1 << w) - 1
        range_ = [b | (k & ~f) for (b, k, f) in zip(bits_of(band, ON), bits_of(self.kind, (RANGE,)), bits_of(fixed, ON))]
        for gy in range(h):
            if range_[gy]:
                band[gy] = flags_of(range_[gy], w)
        # a face is a cell of it with open ground (or a gate's floor, or water) beside it; and how far behind
        # a face each cell is, through the range, as far as says what it is made of: a face, the four rings
        # behind one, or deeper
        beside = [~b & ~t & full for (b, t) in zip(range_, bits_of(g, (GATEHOUSE,)))]
        faces = []
        for gy in range(h):
            b = range_[gy]
            if b:
                o = beside[gy]
                o = (o << 1) | (o >> 1) | (beside[gy - 1] if gy else 0) | (beside[gy + 1] if gy + 1 < h else 0)
                b &= o
            faces.append(b)
        shallow = faces
        for _ in range(3):
            shallow = [a & b for (a, b) in zip(map_audit.grow(shallow, w, 1), range_)]
        crags, lands = self.crags, self.lands
        for gy in range(h):
            if not range_[gy]:
                continue
            y = gy + self.y0
            row, landr, fixedr = g[gy], self.land[gy], fixed[gy]
            face, near = flags_of(faces[gy], w), flags_of(shallow[gy], w)
            for gx in cells_in(range_[gy]):
                x = gx + self.x0
                row[gx] = lands[landr[gx]]["wall"](face[gx] == 1, near[gx] == 0, crags.at(x, y), h01(x, y, 1613))
                fixedr[gx] = True
        # nothing grows close to a face
        for gy, r in enumerate(map_audit.grow(faces, w, CLEAR_OF_BORDERS)):
            if r:
                row = keep[gy]
                for gx in cells_in(r):
                    if row[gx] == FREE:
                        row[gx] = CLEAR

    # -- the river ----------------------------------------------------------

    def lay_rivers(self):
        """The zone's river (Plan.river): its water (or ice, or lava, or its dry bed), a bank a cell
        or two deep, and nothing growing within four cells of it. Where a road or the trail crosses
        it there is a bridge, and one besides wherever it would otherwise run sixty cells without:
        seven wide, square across it. A river nobody needs a bridge over (ice, a dry bed) is
        walked across anywhere."""
        riv, bank, keep, fixed, hall = self.riv, self.bank, self.keep, self.fixed, self.hall
        for n, river in enumerate(self.plan.rivers[self.key], 1):
            pts = river["pts"]
            for (px, py, half, s) in pts:
                k = int(half) + 5
                for y in range(math.floor(py) - k, math.floor(py) + k + 2):
                    for x in range(math.floor(px) - k, math.floor(px) + k + 2):
                        if not self.inside(x, y):
                            continue
                        gx, gy = x - self.x0, y - self.y0
                        if fixed[gy][gx] or hall[gy][gx]:
                            continue
                        d = math.hypot(x - px, y - py)
                        if d <= half:
                            riv[gy][gx] = n
                            if keep[gy][gx] in (FREE, CLEAR):
                                keep[gy][gx] = WATERWAY
                        elif d <= half + 1.7:
                            bank[gy][gx] = n
                            if keep[gy][gx] == FREE:
                                keep[gy][gx] = CLEAR
                        elif d <= half + 4 and keep[gy][gx] == FREE:
                            keep[gy][gx] = CLEAR
            if river["walked"]:
                continue
            # the bridges: where the trail crosses (a road's is as wide as the road), and wherever
            # it would run too far without one
            since, last = 30.0, None
            for i, (px, py, half, s) in enumerate(pts):
                if not self.inside(math.floor(px), math.floor(py)):
                    continue
                gx, gy = math.floor(px) - self.x0, math.floor(py) - self.y0
                step = 0.0 if last is None else s - last
                last = s
                since += step
                crossed = keep[gy][gx] in (ROAD, TRAIL)
                if crossed and keep[gy][gx] == TRAIL and since > 6:
                    self.bridge(pts, i)
                if crossed:
                    since = 0.0
                elif since > 58 and 24 < s < river["length"] - 30 and riv[gy][gx] == n and not fixed[gy][gx]:
                    if self.bridge(pts, i):
                        self.counts["bridges"] += 1
                        since = 0.0

    def bridge(self, pts, i):
        """A bridge across the river at its i-th point: seven wide, square to the river, from bank
        to bank and a few cells of path beyond each."""
        (px, py, half, _) = pts[i]
        (ax, ay, _, _), (bx, by, _, _) = pts[max(0, i - 3)], pts[min(len(pts) - 1, i + 3)]
        L = math.hypot(bx - ax, by - ay) or 1.0
        tx, ty = (bx - ax) / L, (by - ay) / L
        reach = half + 4.5
        k = int(reach) + 2
        cells = []
        for y in range(math.floor(py) - k, math.floor(py) + k + 2):
            for x in range(math.floor(px) - k, math.floor(px) + k + 2):
                along, across = (x - px) * tx + (y - py) * ty, -(x - px) * ty + (y - py) * tx
                if abs(along) <= 3.5 and abs(across) <= reach:
                    if not self.inside(x, y) or self.fixed[y - self.y0][x - self.x0] or self.hall[y - self.y0][x - self.x0]:
                        return False
                    cells.append((x - self.x0, y - self.y0))
        for (gx, gy) in cells:
            if self.keep[gy][gx] != ROAD:
                self.keep[gy][gx] = TRAIL
        # no water left between the bridge and a way that crosses beside it: a cell of the river
        # with ways on three sides of it is the bridge's too
        for _ in range(3):
            for (gx, gy) in cells:
                for (ox, oy) in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1), (1, -1), (-1, 1)):
                    nx, ny = gx + ox, gy + oy
                    if 0 <= nx < self.w and 0 <= ny < self.h and self.keep[ny][nx] == WATERWAY and not self.fixed[ny][nx]:
                        ways = sum(1 for (px, py) in ((1, 0), (-1, 0), (0, 1), (0, -1))
                                   if 0 <= nx + px < self.w and 0 <= ny + py < self.h and self.keep[ny + py][nx + px] in (ROAD, TRAIL))
                        if ways >= 3:
                            self.keep[ny][nx] = TRAIL
        return True

    # -- the places out in the wilds ----------------------------------------

    def rim_distance(self, x, y):
        return math.hypot(x - self.cx, y - self.cy) - self.disc

    def lay(self, canvas, x, y, n, afloat=False):
        """A place's cells laid over the wilderness at (x, y), which keeps its woods and loose rocks
        back from them (a cell it sets to None is ground it wants clear and leaves to the land).
        `afloat`: it stands in water, and what it sets is laid over the sea or a lake too (a wonder's:
        an islet, a deck, a landmark's footing out in a lagoon)."""
        g, fixed, keep = self.grid, self.fixed, self.keep
        for (dx, dy), t in canvas.cells.items():
            px, py = x + dx, y + dy
            if not self.inside(px, py):
                continue
            gx, gy = px - self.x0, py - self.y0
            self.claim[gy][gx] = True
            wet = afloat and self.kind[gy][gx] in (SEA, LAKE) and not self.decked[gy][gx]
            if (fixed[gy][gx] and not wet) or keep[gy][gx] >= ROAD:
                continue
            if keep[gy][gx] == FREE:
                keep[gy][gx] = CLEAR
            if t is not None:
                g[gy][gx] = t
                fixed[gy][gx] = True
                self.place[gy][gx] = n

    def place_wonders(self):
        """The zone's wonders (design/mmo.md, *Wonders*; realm_wonders): the places made to be found and looked
        at, each where the zone's layout says (ZONES' `wonders`: which, and where in its block), laid before
        anything else is put in its wilds, so the places, the plots and the small things find their room round
        them. A wonder is laid by hand, so one with no room where it was put is a fault, and says what is in its
        way. Its landmarks are kept for the zone's map (`landmarks`: each where its anchor's cell is), with its
        name and its disc (`wonders`)."""
        bx, by = self.plan.corner[self.key]
        for n, (key, wx, wy) in enumerate(ZONES[self.key].get("wonders", ())):
            it = wonders.WONDERS[key]
            canvas, r = it["make"](cell_seed(self.spec) * 100 + n)
            x, y = bx + int(round(wx * SCALE)), by + int(round(wy * SCALE))      # (a spot may be written to a part of a cell)
            why = self.wonder_room(x, y, r, canvas, it["afloat"])
            if it["zone"] != self.key:
                why = f"it is {it['zone']}'s"
            if why:
                self.faults.append(f"its wonder {key} has no room at ({wx},{wy}): {why}")
                continue
            self.take_wild(x, y, r, f"wonder {key}")
            self.lay(canvas, x, y, len(self.wilds), afloat=it["afloat"])
            self.wonders.append(dict(key=key, name=it["name"], x=x - self.x0, y=y - self.y0, radius=r))
            self.landmarks += [dict(kind=kind, x=x + dx - self.x0, y=y + dy - self.y0) for (kind, dx, dy) in canvas.marks]

    def take_wild(self, x, y, r, what):
        """One more place of the wilds (a wonder among them), `r` round at (x, y)."""
        self.wilds.append((x, y, r, what))
        self.wilds_near.add(x, y, r)
        self.wilds_widest = max(self.wilds_widest, r)

    def wonder_room(self, x, y, r, canvas, afloat):
        """What is in the way of a wonder `r` cells round at (x, y), or None: its whole disc inside the block
        and clear of the region, on no border or pass, on the zone's own ground (but one that stands in water:
        `afloat`), and every cell it sets clear of the roads, the trails and the river."""
        if self.rim_distance(x, y) < r + 8:
            return f"it is {self.rim_distance(x, y):.0f} cells from the region's rim, and {r} round"
        off = border = water = ways = 0
        for (dx, dy), t in canvas.cells.items():
            px, py = x + dx, y + dy
            if not self.inside(px, py):
                off += 1
                continue
            gx, gy = px - self.x0, py - self.y0
            if self.band[gy][gx] or self.hall[gy][gx]:
                border += 1
            elif self.kind[gy][gx] != LAND and not (afloat and self.kind[gy][gx] in (SEA, LAKE)):
                water += 1
            elif t is not None and (self.keep[gy][gx] >= ROAD or (self.fixed[gy][gx] and self.kind[gy][gx] == LAND)
                                    or self.decked[gy][gx]):
                ways += 1
        said = [f"{n} of its cells {what}" for (n, what) in ((off, "are off the block"), (border, "are on a border or a pass"),
                (water, "are off the zone's ground (the sea, a lake, the range)"), (ways, "are on a road, a trail or the river")) if n]
        return ", ".join(said) or None

    def place_wilds(self):
        """The places to find in the wilds (realm_places.WILDS): each of the land the ground is
        where it stands (so one of the next zone's now and then, toward its border), clear of the
        region, the borders and their passes, the water, the roads, the river and each other. The
        first stand at the far ends of the trails, which is what a trail leads to; then every other
        one beside a trail, the rest anywhere."""
        seed0 = cell_seed(self.spec)
        trails = [t for t in self.plan.trails[self.key] if len(t) > 24]
        along = [(t, i) for t in trails for i in range(8, len(t) - 8)]
        kinds = {}      # where the places of each kind stand
        most = WILDS
        if SCALE > 1:
            # as thick as the zone had them when it was a layout wide, by its ground (PLACES_PER_100K)
            disc = self.disc
            ground = sum(row.count(LAND) for row in self.kind) - \
                sum(1 for dy in range(-disc, disc + 1) for dx in range(-disc, disc + 1) if dx * dx + dy * dy <= disc * disc)
            most = len(self.wilds) + int(round(PLACES_PER_100K.get(self.key, PLACES_PER_100K_NEW) * ground / 100000.0))
        self.places_wanted = most - len(self.wilds)
        for k in range(WILD_TRIES * SCALE * SCALE):
            if len(self.wilds) >= most:
                break
            seed = seed0 * 1000 + k
            at_end = k < 8 * len(trails)
            beside_trail = not at_end and k % 2 == 0 and bool(along)
            ux = uy = 0.0
            if at_end:
                t = trails[k % len(trails)]
                (ex, ey), (bx, by) = t[-1], t[-9]
                if any(d < orr + 14 for (d, _, _, orr) in self.wilds_near.within(ex, ey, self.wilds_widest + 14)):
                    continue    # that trail has its place
                x, y = math.floor(ex), math.floor(ey)
                L = math.hypot(ex - bx, ey - by) or 1.0
                ux, uy = (ex - bx) / L, (ey - by) / L                      # on past its end
            elif beside_trail:
                t, i = along[int(h01(seed, 1, 3201) * (len(along) - 1))]
                (tx, ty), (ax, ay), (bx, by) = t[i], t[i - 4], t[i + 4]
                x, y = math.floor(tx), math.floor(ty)
                L = math.hypot(bx - ax, by - ay) or 1.0
                ux, uy = -(by - ay) / L, (bx - ax) / L                     # to one side of it
            else:
                x = self.x0 + int(h01(seed, 2, 3201) * self.w)
                y = self.y0 + int(h01(seed, 3, 3201) * self.h)
            if not self.inside(x, y):
                continue
            land = self.lands[self.land[y - self.y0][x - self.x0]]
            kind, make = places.pick_wild(land["kit"], seed)
            same = kinds.setdefault((land["kit"], kind), [])
            if SCALE == 1 and len(same) >= WILD_KINDS:
                continue
            canvas, r = make(seed)
            if at_end or beside_trail:
                # off the trail's end, or to one side of the trail: its edge a few cells from the trail's
                out = (r + TRAIL_HALF + 4) * (1 if at_end or h01(seed, 4, 3201) < 0.5 else -1)
                turn = (h01(seed, 5, 3201) - 0.5) * 1.6 if at_end else 0.0
                ux, uy = ux * math.cos(turn) - uy * math.sin(turn), ux * math.sin(turn) + uy * math.cos(turn)
                x, y = int(round(x + ux * out)), int(round(y + uy * out))
            # (in a zone wider than its layout, no more of a kind in any round of it a layout's zone across)
            if SCALE > 1 and sum(1 for (ox, oy) in same if math.hypot(x - ox, y - oy) < WILD_KIND_ACROSS / 2.0) >= WILD_KINDS:
                continue
            if not self.room_for(x, y, r):
                continue
            same.append((x, y))
            self.take_wild(x, y, r, f"{land['kit']} {kind}")
            self.lay(canvas, x, y, len(self.wilds))

    def room_for(self, x, y, r, apart=10):
        """Is there room for something `r` cells across about (x, y)? Clear of the region, the
        water, the other places, and of everything kept: the roads, the trails, the river, the
        borders and the passes through them."""
        if self.rim_distance(x, y) < r + 8:
            return False
        if any(d < r + orr + apart for (d, _, _, orr) in self.wilds_near.within(x, y, r + self.wilds_widest + apart)):
            return False
        k = r + 4
        for yy in range(y - k, y + k + 1):
            for xx in range(x - k, x + k + 1):
                d2 = (xx - x) ** 2 + (yy - y) ** 2
                if d2 > k * k:
                    continue
                if not self.inside(xx, yy):
                    return False
                gx, gy = xx - self.x0, yy - self.y0
                if self.band[gy][gx] or self.hall[gy][gx] or self.kind[gy][gx] != LAND:
                    return False
                if d2 <= (r + 1) * (r + 1) and (self.keep[gy][gx] >= ROAD or self.fixed[gy][gx]):
                    return False
        return True

    def free_round(self, x, y, r):
        """Is there room for a small thing `r` cells across about (x, y)? Nothing built within
        three cells of it, no way or water, no pass, and clear of every other thing put down."""
        if self.rim_distance(x, y) < r + CLEAR_OF_REGIONS:
            return False
        k = r + 3
        for yy in range(y - k, y + k + 1):
            for xx in range(x - k, x + k + 1):
                if (xx - x) ** 2 + (yy - y) ** 2 <= k * k and not self.open_at(xx, yy):
                    return False
        return True

    def open_at(self, x, y):
        """Is (x, y) the wilderness's own still: nothing built on it, no way or water, no pass?"""
        if not self.inside(x, y):
            return False
        gx, gy = x - self.x0, y - self.y0
        return not (self.fixed[gy][gx] or self.claim[gy][gx] or self.hall[gy][gx] or self.keep[gy][gx] >= ROAD)

    def place_plots(self):
        """The plots of the lands that are worked (a land's `plots`: fields, paddocks, orchards,
        plots of graves, landing pads): on a grid PLOT_STEP across, each plot a rectangle some way
        short of its square of the grid, so there is a lane seven wide and more between any two;
        a square is kept where the land says, if the whole of it is free."""
        for j in range(self.y0 // PLOT_STEP, self.y1 // PLOT_STEP + 1):
            for i in range(self.x0 // PLOT_STEP, self.x1 // PLOT_STEP + 1):
                w = 12 + int(h01(i, j, 3401) * 5)
                h = 12 + int(h01(i, j, 3403) * 5)
                x = i * PLOT_STEP + PLOT_STEP // 2 + int((h01(i, j, 3405) - 0.5) * (PLOT_STEP - 7 - w))
                y = j * PLOT_STEP + PLOT_STEP // 2 + int((h01(i, j, 3407) - 0.5) * (PLOT_STEP - 7 - h))
                if not self.inside(x, y):
                    continue
                plots = self.lands[self.land[y - self.y0][x - self.x0]]["plots"]
                if plots is None or h01(i, j, 3409) >= plots[0]:
                    continue
                # as it is; a little aside; then smaller
                for (ox, oy, less) in ((0, 0, 0), (3, 0, 0), (-3, 0, 0), (0, 3, 0), (0, -3, 0), (0, 0, 3), (3, 3, 3), (-3, -3, 3)):
                    if w - less >= 9 and h - less >= 9 and self.room_for_rect(x + ox, y + oy, w - less, h - less):
                        x, y, w, h = x + ox, y + oy, w - less, h - less
                        break
                else:
                    continue
                total = sum(wt for (wt, _) in plots[1])
                r = h01(i, j, 3411) * total
                make = plots[1][-1][1]
                for (wt, m) in plots[1]:
                    if r < wt:
                        make = m
                        break
                    r -= wt
                self.lay(make(i * 1000 + j, w, h), x, y, -1)
                # and the lane round it stays open
                for yy in range(y - h // 2 - 3, y - h // 2 + h + 3):
                    for xx in range(x - w // 2 - 3, x - w // 2 + w + 3):
                        if self.inside(xx, yy):
                            self.claim[yy - self.y0][xx - self.x0] = True
                            if self.keep[yy - self.y0][xx - self.x0] == FREE:
                                self.keep[yy - self.y0][xx - self.x0] = CLEAR
                self.counts["plots"] += 1

    def room_for_rect(self, x, y, w, h):
        rad = math.hypot(w, h) / 2
        if self.rim_distance(x, y) < rad + CLEAR_OF_REGIONS:
            return False
        for yy in range(y - h // 2 - 3, y - h // 2 + h + 3):
            for xx in range(x - w // 2 - 3, x - w // 2 + w + 3):
                if not self.open_at(xx, yy):
                    return False
        return True

    def place_stamps(self):
        """The small things of each land (a land's `stamps`: ponds, outcrops, copses, rings of
        stones): one to a point of a grid STAMP_STEP across, each a little off its point, where
        the land there says and there is room."""
        for j in range(self.y0 // STAMP_STEP, self.y1 // STAMP_STEP + 1):
            for i in range(self.x0 // STAMP_STEP, self.x1 // STAMP_STEP + 1):
                x = i * STAMP_STEP + int(h01(i, j, 3501) * (STAMP_STEP - 4))
                y = j * STAMP_STEP + int(h01(i, j, 3503) * (STAMP_STEP - 4))
                if not self.inside(x, y):
                    continue
                stamps = self.lands[self.land[y - self.y0][x - self.x0]]["stamps"]
                if not stamps:
                    continue
                # a land's chances say how its things stand to one another, and how thick they lie
                # beside another land's; as many again are tried as find room (a point in three)
                thick = min(STAMPS_THICK, 0.9 / sum(chance for (chance, _) in stamps))
                r = h01(i, j, 3505) / thick
                for (chance, make) in stamps:
                    if r < chance:
                        canvas, radius = make(i * 1000 + j)
                        if self.free_round(x, y, radius):
                            self.lay(canvas, x, y, -1)
                            for yy in range(y - radius - 3, y + radius + 4):
                                for xx in range(x - radius - 3, x + radius + 4):
                                    if self.inside(xx, yy) and (xx - x) ** 2 + (yy - y) ** 2 <= (radius + 3) ** 2:
                                        self.claim[yy - self.y0][xx - self.x0] = True
                                        if self.keep[yy - self.y0][xx - self.x0] == FREE:
                                            self.keep[yy - self.y0][xx - self.x0] = CLEAR
                            self.counts["stamps"] += 1
                        break
                    r -= chance

    # -- the wilderness -----------------------------------------------------

    def paint_wilderness(self):
        """Everything nothing else has claimed (the water is painted already, with the shape): the
        river, its banks and its bridges; the roads and the trails in the road of the land each
        cell of them is; the strand along the water (a land's `coast`); and the land's ground, the
        drifts of other ground over it (`patches`), and its woods in clumps (`Woods`: thick where a
        slow noise says the country is close and thin where it is open, a clump's edge its second
        tile and its heart its first), kept clear of the roads, the river, the water, the region,
        the borders and the places."""
        box = self.box
        thick, sand = Noise(60.0, 1309, *box), Noise(5.0, 1303, *box)
        g, keep, fixed, land, riv, bank, shore = self.grid, self.keep, self.fixed, self.land, self.riv, self.bank, self.shore
        lands = self.lands
        rivers = self.plan.rivers[self.key]
        paving = BIOMES[self.biome]["paving"]      # a court is all one paving, its zone's own
        # a straight zone's strand is a quay, SHORE cells wide all along the water (anywhere else it wanders)
        quay = bool(ZONES[self.key].get("straight"))
        for y in range(self.y0, self.y1):
            gy = y - self.y0
            for x in range(self.x0, self.x1):
                gx = x - self.x0
                if fixed[gy][gx]:
                    continue
                it = lands[land[gy][gx]]
                kept = keep[gy][gx]
                if kept == WATERWAY:
                    g[gy][gx] = rivers[riv[gy][gx] - 1]["tile"]
                    continue
                if kept >= ROAD:
                    over = riv[gy][gx]
                    bridge = rivers[over - 1]["bridge"] if over else None
                    if bridge is None:
                        g[gy][gx] = paving if self.court[gy][gx] else it["road"]
                    else:
                        g[gy][gx] = it["bridge"] if bridge == "biome" else bridge
                    continue
                if bank[gy][gx] and rivers[bank[gy][gx] - 1]["bank"] is not None:
                    g[gy][gx] = rivers[bank[gy][gx] - 1]["bank"]
                    continue
                if self.court[gy][gx]:
                    g[gy][gx] = paving
                    continue
                near = shore[gy][gx]
                if near <= SHORE if quay else (near <= SHORE + 2 and near <= SHORE + (sand.at(x, y) - 0.5) * 3):
                    g[gy][gx] = it["coast"]
                    continue
                ground = it["ground"]
                for k, (tile, scale, share) in enumerate(it["patches"]):
                    if self.patches(scale, k).over(x, y, share):
                        ground = tile
                if kept == FREE and near >= SHORE_CLEAR and self.rim_distance(x, y) > CLEAR_OF_REGIONS:
                    woods = self.woods(it["grain"])
                    v = woods.value(x, y)
                    share = it["woods"] * (0.35 + 1.3 * thick.at(x, y))
                    cut = Woods.cut(share)
                    if v > cut:
                        first, second = it["clump"]
                        # its edge is its second thing (the bushes of a wood), its heart its first
                        ground = second if v < cut + 0.012 and h01(x, y, 1307) < 0.7 else first
                g[gy][gx] = ground

    def dress(self):
        """What stands along the ways. Along a road, a light every so often at its edge, by turns
        on one side and the other (each land's own: lamps, lanterns, braziers, the Colony's masts,
        closer together where it is dark). Down a pass, against its walls: banners both sides
        through the forecourt before the gate, then a light and a marker of the land's own by turns
        (`dress`), and a pair of markers at its mouth. A signpost where a trail leaves a road. And
        reeds in the edge of a river that has them."""
        g = self.grid
        n = 0
        for pts in self.plan.roads[self.key]:
            last = None
            for i in range(0, len(pts) - 2, 4):
                (px, py), (qx, qy) = pts[i], pts[i + 2]
                if not self.inside(math.floor(px), math.floor(py)):
                    continue
                it = self.lands[self.land[math.floor(py) - self.y0][math.floor(px) - self.x0]]
                L = math.hypot(qx - px, qy - py) or 1.0
                nx, ny = -(qy - py) / L, (qx - px) / L
                tile, every = it["light"]
                if last is not None and math.hypot(px - last[0], py - last[1]) < every:
                    continue
                side = 1 if n % 2 == 0 else -1
                if self.stand(px + nx * side * (ROAD_HALF + 3), py + ny * side * (ROAD_HALF + 3), tile, 2):
                    last = (px, py)
                    n += 1
        for (pts, c) in self.my_crossings():
            last, marked = None, False
            for i in range(0, len(pts) - 2, 4):
                (px, py), (qx, qy) = pts[i], pts[i + 2]
                if not self.inside(math.floor(px), math.floor(py)):
                    continue
                it = self.lands[self.land[math.floor(py) - self.y0][math.floor(px) - self.x0]]
                L = math.hypot(qx - px, qy - py) or 1.0
                nx, ny = -(qy - py) / L, (qx - px) / L
                s = abs((px if c["axis"] == "x" else py) - (c["line"] - 0.5))
                if s < GATE_BAND + TOWER_OUT + 2:
                    continue
                if s > c["length"] - 1:
                    # the mouth: a marker either side of the road, out in the open
                    if not marked and s > c["length"] + 2:
                        marked = True
                        for side in (1, -1):
                            self.stand(px + nx * side * (ROAD_HALF + 4), py + ny * side * (ROAD_HALF + 4), it["dress"][1], 2)
                    continue
                forecourt = s < FORECOURT
                every = 5 if forecourt else 6
                if last is not None and math.hypot(px - last[0], py - last[1]) < every:
                    continue
                tile = BANNER if forecourt else it["dress"][n % 2]
                put = False
                for side in (1, -1):
                    put = self.against_wall(px, py, nx * side, ny * side, tile) or put
                if put:
                    last = (px, py)
                    n += 1
        # a signpost where a trail leaves a road (or the region's way in)
        for pts in self.plan.trails[self.key]:
            for i in (12, 20, 28):
                if i + 2 >= len(pts):
                    break
                (px, py), (qx, qy) = pts[i], pts[i + 2]
                L = math.hypot(qx - px, qy - py) or 1.0
                tx, ty = (qx - px) / L, (qy - py) / L
                if any(self.stand(px - ty * side * (TRAIL_HALF + 3), py + tx * side * (TRAIL_HALF + 3), SIGNPOST, 1) for side in (1, -1)):
                    n += 1
                    break
        # reeds in the river's edge
        riv = self.riv
        for river_n, river in enumerate(self.plan.rivers[self.key], 1):
            if not river["reeds"]:
                continue
            for gy in range(2, self.h - 2):
                for gx in range(2, self.w - 2):
                    if riv[gy][gx] != river_n or g[gy][gx] != river["tile"] or h01(gx + self.x0, gy + self.y0, 1521) >= 0.10:
                        continue
                    if not any(g[gy + oy][gx + ox] in WALKABLE for (ox, oy) in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                        continue
                    if any(g[gy + oy][gx + ox] == REEDS for oy in range(-3, 4) for ox in range(-3, 4)):
                        continue
                    g[gy][gx] = REEDS
        return n

    def stand(self, px, py, tile, k):
        """A thing put down by a way at (px, py), if that is open ground of the wilderness's with
        open ground `k` cells all round it."""
        x, y = int(round(px)), int(round(py))
        if not self.inside(x, y):
            return False
        gx, gy = x - self.x0, y - self.y0
        if self.fixed[gy][gx] or self.keep[gy][gx] != CLEAR or self.grid[gy][gx] not in WALKABLE or self.hall[gy][gx]:
            return False
        if not self.open_round(gx, gy, k):
            return False
        self.grid[gy][gx] = tile
        return True

    def against_wall(self, px, py, nx, ny, tile):
        """A thing put down in a pass, against its wall: out from the road's middle at (px, py)
        the way (nx, ny), in the last open cell before the wall."""
        g = self.grid
        for d in range(ROAD_HALF + 2, 16):
            x, y = int(round(px + nx * d)), int(round(py + ny * d))
            if not self.inside(x, y):
                return False
            gx, gy = x - self.x0, y - self.y0
            if g[gy][gx] in WALKABLE:
                continue
            if not self.band[gy][gx]:
                return False        # something else stands there
            x, y = int(round(px + nx * (d - 1))), int(round(py + ny * (d - 1)))
            gx, gy = x - self.x0, y - self.y0
            if not self.inside(x, y) or g[gy][gx] not in WALKABLE or self.keep[gy][gx] >= ROAD or self.fixed[gy][gx]:
                return False
            # nothing else within three cells of it along the wall
            for oy in range(-3, 4):
                for ox in range(-3, 4):
                    if (ox, oy) != (0, 0) and 0 <= gx + ox < self.w and 0 <= gy + oy < self.h:
                        t = g[gy + oy][gx + ox]
                        if t not in WALKABLE and not self.band[gy + oy][gx + ox]:
                            return False
            g[gy][gx] = tile
            return True
        return False

    def open_round(self, gx, gy, k):
        for yy in range(gy - k, gy + k + 1):
            for xx in range(gx - k, gx + k + 1):
                if (xx, yy) != (gx, gy) and (not (0 <= xx < self.w and 0 <= yy < self.h) or self.grid[yy][xx] not in WALKABLE):
                    return False
        return True

    def scatter(self):
        """Loose props over the wilderness's open ground, each land's own, each kept three cells or
        more from any other cover (as Arena.scatter keeps them) and off the roads and the places."""
        g, gap = self.grid, gm.SCATTER_GAP
        wanted = {}
        for gy in range(gap, self.h - gap):
            for gx in range(gap, self.w - gap):
                if self.keep[gy][gx] != FREE or self.fixed[gy][gx] or g[gy][gx] not in WALKABLE:
                    continue
                x, y = gx + self.x0, gy + self.y0
                r = h01(x, y, 1501)
                for (tile, chance) in self.lands[self.land[gy][gx]]["loose"]:
                    if r < chance:
                        wanted[(gx, gy)] = (tile, h01(x, y, 1503))
                        break
                    r -= chance
        placed = 0
        for (gx, gy), (tile, draw) in wanted.items():
            ok = True
            for oy in range(-gap, gap + 1):
                for ox in range(-gap, gap + 1):
                    if (ox, oy) == (0, 0):
                        continue
                    if g[gy + oy][gx + ox] not in WALKABLE:
                        ok = False
                    other = wanted.get((gx + ox, gy + oy))
                    if other is not None and other[1] >= draw:
                        ok = False
            if ok:
                g[gy][gx] = tile
                placed += 1
        return placed

    def open_up(self):
        """As Arena.open_up does for a map: ground too narrow to walk becomes the cover beside it,
        and ground nobody can reach becomes the cover round it, until neither finds anything. Then
        the audit: a meadow the woods have closed in, reached only by a way under five cells wide
        (or only past two corners), becomes wood too. The regions came already made to the rules,
        so a choke inside one is a fault, not something to fill; and a place in the wilds that had
        to be filled was drawn wrong, and is noted."""
        before = [row[:] for row in self.grid]
        total = 0
        for _ in range(6):
            while True:
                n = map_audit.fill_tight(self.grid) + map_audit.fill_side_rooms(self.grid, 60)
                n += map_audit.fill_stranded(self.grid, 200)
                total += n
                if n == 0:
                    break
            audit = map_audit.Audit(self.grid, [(x - self.x0, y - self.y0) for (x, y) in self.spawns])
            pieces = audit.cut_off + map_audit.components(audit.tight, diagonal=False)
            if not pieces:
                break
            stop = False
            for piece in pieces:
                if any(self.fixed[y][x] and not self.place[y][x] and not self.band[y][x] for (x, y) in piece):
                    self.faults.append(f"{len(piece)} cells of the region round {min(piece)} are behind a choke")
                    stop = True
                    continue
                total += self.fill(piece)
            if stop:
                break
        else:
            self.faults.append("the wilderness still has chokes after six passes")
        changed = {}
        in_region = small = 0
        for y in range(self.h):
            now, was = self.grid[y], before[y]
            if now == was:
                continue
            for x in range(self.w):
                if now[x] != was[x]:
                    if self.place[y][x] > 0:
                        changed[self.place[y][x]] = changed.get(self.place[y][x], 0) + 1
                    elif self.place[y][x] < 0:
                        small += 1
                    elif self.fixed[y][x]:
                        in_region += 1
        if in_region:
            self.notes.append(f"{in_region} cells of the region, its gates or its borders were filled as too tight")
        if small > 40:
            self.notes.append(f"{small} cells of its plots and small things were filled as too tight")
        for n, cells in sorted(changed.items()):
            x, y, r, what = self.wilds[n - 1]
            self.notes.append(f"{cells} cells of the {what} at ({x - self.x0},{y - self.y0}) were filled as too tight")
        self.audit = audit
        return total

    def fill(self, piece):
        """Ground becomes the cover most of the cells round it are; or, with nothing but water (or
        lava) round it and the way it is reached by (a spit out into a lake, a pond in its neck),
        that. Never a landmark's footing: a strip of a wonder's deck too narrow to walk, between one of
        its landmarks and the water, goes under the water (it became footing with nothing standing on
        it, which is a fault, where a wonder met its shore another way: the Moon Lotus at four)."""
        g, inside = self.grid, set(piece)
        count, pools = {}, {}
        for (x, y) in piece:
            for oy in (-1, 0, 1):
                for ox in (-1, 0, 1):
                    p = (x + ox, y + oy)
                    if p not in inside and 0 <= p[0] < self.w and 0 <= p[1] < self.h:
                        t = g[p[1]][p[0]]
                        if t in POOLS:
                            pools[t] = pools.get(t, 0) + 1
                        elif t not in WALKABLE and t != FOOTING:
                            count[t] = count.get(t, 0) + 1
        count = count or pools
        if not count:
            return 0
        t = min(count, key=lambda t: (-count[t], t))
        for (x, y) in piece:
            g[y][x] = t
        return len(piece)

    # -- the zone -----------------------------------------------------------

    def check(self):
        """The maps' rules (map_audit: room to walk and to fight, all open ground one piece), its
        spawn points (each on open ground with open ground a cell all round it, every one in its
        region), and its gates and borders (map_audit.gate_problems, pair_problems)."""
        g = self.grid
        problems = list(self.faults)
        spawns = [(x - self.x0, y - self.y0) for (x, y) in self.spawns]
        region = self.region()
        if not spawns:
            problems.append("no spawn points")
        for (x, y) in spawns:
            if not all(g[y + oy][x + ox] in WALKABLE for oy in (-1, 0, 1) for ox in (-1, 0, 1)):
                problems.append(f"spawn ({x},{y}) has no open ground a cell all round it")
            if math.hypot(x - region["x"], y - region["y"]) > region["radius"]:
                problems.append(f"spawn ({x},{y}) is outside its region")
        audit = map_audit.Audit(g, spawns)
        self.audit = audit
        gates = self.plan.gates_of(self.key) + self.door_gates()
        problems += audit.problems()
        problems += map_audit.gate_problems(g, spawns, gates, audit.roomy)
        others = {s["key"]: (self.plan.gates_of(s["key"]), self.plan.zone_size(s["key"]), self.plan.origin(s["key"])) for s in REGIONS}
        problems += map_audit.pair_problems(self.key, gates, (self.w, self.h), others, self.plan.origin(self.key))
        problems += map_audit.door_problems(self.key, g, spawns, gates, [region], audit.roomy, insides())
        problems += map_audit.wonder_problems(g, [region], self.wonders, self.landmarks)
        return [f"{self.key}: {p}" for p in problems]

    def far_from_ways(self, reach):
        """A function of a cell of the block: is it `reach` cells or more from every cell of a road
        or a trail, as the crow flies?

        How far each cell is from one is found as far as `reach` by a walk of eight ways out from
        them, a ring at a time. The walk is never longer than the crow flies, and the crow never
        flies more than 1.42 times as far, so it settles most cells; the rest are measured (by the
        walk alone, a camp stood ten cells further off a way that runs along a diagonal than off one
        that runs along the grid)."""
        keep, w, h = self.keep, self.w, self.h
        dist = self.rings_from_ways(reach)

        def far(x, y):
            d = dist[y][x]
            if d >= reach:                  # as far by the walk, so at least as far as the crow flies
                return True
            if d * math.sqrt(2) < reach:    # the crow flies no further than 1.42 times the walk
                return False
            return not any(keep[yy][xx] in (ROAD, TRAIL) and (xx - x) ** 2 + (yy - y) ** 2 < reach * reach
                           for yy in range(max(0, y - reach + 1), min(h, y + reach))
                           for xx in range(max(0, x - reach + 1), min(w, x + reach)))
        return far

    def place_camps(self):
        """Where the zone's mobs live (design/mmo.md, *Mobs*): discs of open ground out in its wilds, as
        many as its wilds come to at the rate the zone always had (CAMPS_PER_10K),
        CAMP_APART from one another, each holding so many of its land's mob (`mob`). The
        ground is as the rest of the block left it: a camp takes nothing and changes no cell. It is
        looked for on a grid, each point a little off itself and the points in an order of their
        own, and stands where there is room: CAMP_FROM_REGION out from the region's rim and
        map_audit.CAMP_CLEAR from where anyone arrives, so nobody comes into the zone or back from a
        death in reach of a mob; CAMP_FROM_WAYS from every cell of a road or a trail, as the crow
        flies, so whoever keeps to a way is left alone; on no place, border or pass; on roomy
        ground, most of its disc open, with room for three times its mobs to stand. Returns its
        faults."""
        g, w, h = self.grid, self.w, self.h
        far_from_ways = self.far_from_ways(CAMP_FROM_WAYS)
        # as many as its wilds come to at the rate the zones always had (CAMPS_PER_10K)
        wild = self.open_cells()
        cx, cy, disc = self.cx - self.x0, self.cy - self.y0, self.disc
        wild -= sum(1 for gy in range(max(0, cy - disc), min(h, cy + disc + 1)) for gx in range(max(0, cx - disc), min(w, cx + disc + 1))
                    if g[gy][gx] in WALKABLE and self.rim_distance(gx + self.x0, gy + self.y0) <= 0)
        most = int(round(CAMPS_PER_10K[self.key] * wild / 10000.0))
        self.wild_cells, self.camps_wanted = wild, most
        r = CAMP_RADIUS
        disc = [(ox, oy) for oy in range(-r, r + 1) for ox in range(-r, r + 1) if ox * ox + oy * oy <= r * r]
        gates = self.plan.gates_of(self.key)
        arrivals = [(gate["arrive"]["x"], gate["arrive"]["y"]) for gate in gates]
        salt = 4100 + cell_seed(self.spec)
        spots = []
        for j in range(CAMP_STEP // 2, h, CAMP_STEP):
            for i in range(CAMP_STEP // 2, w, CAMP_STEP):
                spots.append((h01(i, j, salt), i + int((h01(i, j, salt + 10) - 0.5) * 0.8 * CAMP_STEP),
                              j + int((h01(i, j, salt + 20) - 0.5) * 0.8 * CAMP_STEP)))
        for (_, x, y) in sorted(spots):
            if len(self.camps) >= most:
                break
            if not (r + 2 <= x < w - r - 2 and r + 2 <= y < h - r - 2):
                continue
            if self.rim_distance(x + self.x0, y + self.y0) < CAMP_FROM_REGION:
                continue
            if (x, y) not in self.audit.roomy:
                continue
            if self.camps_near.any_within(x, y, CAMP_APART):
                continue
            if any(math.hypot(x - ax, y - ay) < map_audit.CAMP_CLEAR for (ax, ay) in arrivals):
                continue
            # ...nor within a mob's reach of a wonder: whoever stands looking at one is left alone
            if any(math.hypot(x - o["x"], y - o["y"]) < o["radius"] + CAMP_FROM_WONDER for o in self.wonders):
                continue
            if not far_from_ways(x, y):
                continue
            cells = [(x + ox, y + oy) for (ox, oy) in disc]
            if any(self.band[cy][cx] or self.hall[cy][cx] or self.place[cy][cx] > 0 for (cx, cy) in cells):
                continue
            if sum(1 for (cx, cy) in cells if g[cy][cx] in WALKABLE) < 0.85 * len(cells):
                continue
            # the land it stands in is its sub-area of the zone, which says what lives there (MOBS:
            # the name and how many)
            area = self.lands[self.own[y][x]]
            its, many = area["mob"]
            camp = dict(x=x, y=y, radius=r, mob=its, count=many, area=area["key"])
            homes = map_audit.camp_homes(g, camp)
            if (x, y) not in homes or len(homes) < 3 * many:
                continue
            self.camps.append(camp)
            self.camps_near.add(x, y)
        spawns = [(x - self.x0, y - self.y0) for (x, y) in self.spawns]
        problems = map_audit.camp_problems(g, spawns, gates, self.camps)
        if len(self.camps) < CAMPS_FEWEST:
            problems.append(f"only {len(self.camps)} camps found room in its wilds")
        # every sub-area of the zone has something living in it
        for name in sorted({it["key"] for (it, _) in self.plan.lobes[self.key]}):
            n = sum(1 for c in self.camps if c["area"] == name)
            if n < 2:
                problems.append(f"{n} camps in its {name}: a sub-area has two at the least")
        return [f"{self.key}: {p}" for p in problems]

    def place_chests(self):
        """Where the zone's chest of gold may stand (design/mmo.md, *The chest*): up to CHESTS cells
        deep in its wilds, of which the game has a chest at one at a time, its guards round it; **in a
        zone with the ground for a chest in each of its lands at once** (map_audit.chest_a_land, which is
        the server's rule: a zone four times as wide as its layout) **up to CHESTS in each land**, each
        nearer a camp of the land it stands in than any other land's, since a spot's land is, to the game,
        the land of the camp nearest it (Chest.landOf), and two at the least in every land (a land with
        one has its chest back where it was five minutes after it is opened). A
        spot takes nothing and changes no cell, as a camp does, and is found the same way, on a
        grid, each point a little off itself and the points in an order of their own, after the
        camps: where a chest would be **hidden**, CHEST_FROM_WAYS from every cell of a road or a
        trail (further than a camp is, and out of sight of anyone on one) and
        map_audit.CHEST_FROM_CAMPS from every camp's middle (the wilds between the camps, which
        nobody goes to for a camp's sake); CHEST_FROM_REGION out from the region's rim and
        map_audit.CAMP_CLEAR from where anyone arrives, as a camp is, since its guards are one;
        map_audit.CHEST_APART from every other spot, so the next chest is a walk from the last; on
        no place, border or pass; on roomy ground, most of its disc open, open ground all round the
        chest, and room for three times its guards to stand. Returns its faults."""
        g, w, h = self.grid, self.w, self.h
        far_from_ways = self.far_from_ways(CHEST_FROM_WAYS)
        r = map_audit.CHEST_ROOM
        disc = [(ox, oy) for oy in range(-r, r + 1) for ox in range(-r, r + 1) if ox * ox + oy * oy <= r * r]
        gates = self.plan.gates_of(self.key)
        arrivals = [(gate["arrive"]["x"], gate["arrive"]["y"]) for gate in gates]
        salt = 5200 + cell_seed(self.spec)
        lands = sorted({c["area"] for c in self.camps})
        a_land = map_audit.chest_a_land(self.open_cells(), len(lands))
        found = {area: 0 for area in lands}
        spots = []
        for j in range(CHEST_STEP // 2, h, CHEST_STEP):
            for i in range(CHEST_STEP // 2, w, CHEST_STEP):
                spots.append((h01(i, j, salt), i + int((h01(i, j, salt + 10) - 0.5) * 0.8 * CHEST_STEP),
                              j + int((h01(i, j, salt + 20) - 0.5) * 0.8 * CHEST_STEP)))
        for (_, x, y) in sorted(spots):
            if (min(found.values()) if a_land else len(self.chests)) >= CHESTS:
                break
            if not (r + 2 <= x < w - r - 2 and r + 2 <= y < h - r - 2):
                continue
            if self.rim_distance(x + self.x0, y + self.y0) < CHEST_FROM_REGION:
                continue
            if (x, y) not in self.audit.roomy:
                continue
            if self.chests_near.any_within(x, y, map_audit.CHEST_APART):
                continue
            if self.camps_near.any_within(x, y, map_audit.CHEST_FROM_CAMPS):
                continue
            if any(math.hypot(x - ax, y - ay) < map_audit.CAMP_CLEAR for (ax, ay) in arrivals):
                continue
            # ...nor in a wonder or hard by one: a chest is hidden, and its guards are a camp of their own
            if any(math.hypot(x - o["x"], y - o["y"]) < o["radius"] + CHEST_FROM_WONDER for o in self.wonders):
                continue
            if not far_from_ways(x, y):
                continue
            cells = [(x + ox, y + oy) for (ox, oy) in disc]
            if any(self.band[cy][cx] or self.hall[cy][cx] or self.place[cy][cx] > 0 for (cx, cy) in cells):
                continue
            if sum(1 for (cx, cy) in cells if g[cy][cx] in WALKABLE) < 0.85 * len(cells):
                continue
            spot = dict(x=x, y=y)
            if a_land:
                # the land it stands in is the land of the camp nearest it, and that land has room for one more
                area = self.lands[self.own[y][x]]["key"]
                if found.get(area, CHESTS) >= CHESTS or map_audit.chest_guard_camp(self.camps, spot)["area"] != area:
                    continue
            if not map_audit.chest_stands(g, x, y) or len(map_audit.chest_homes(g, spot)) < 3 * map_audit.chest_guards(self.camps, spot):
                continue
            self.chests.append(spot)
            self.chests_near.add(x, y)
            if a_land:
                found[area] += 1
        self.chests_by_land = found if a_land else None
        spawns = [(x - self.x0, y - self.y0) for (x, y) in self.spawns]
        problems = map_audit.chest_problems(g, spawns, gates, self.camps, self.chests,
                                            land_of=lambda x, y: self.lands[self.own[y][x]]["key"])
        if not self.chests:
            problems.append("nowhere in its wilds for its chest to stand")
        return [f"{self.key}: {p}" for p in problems]

    def place_npcs(self):
        """Where the zone's people stand, who give its quests (GIVERS: who, and where; design/mmo.md,
        *Quests*). Each takes nothing and changes no cell, as a camp does, and is found on the block as
        everything else left it, after its camps and its chest's spots:

          * **the first, before whatever is at the middle of its region** (a fountain, a great tomb, a
            temple, a frozen pond), where anyone would look for them: straight in front of the middle
            as the game draws it (the same number of cells along x and along y: nearer the eye, so
            nothing built there hides them), as near it as there is room;
          * **anyone else of the town beside them**: in front of the middle too, as near the eye as they
            are (along the screen's across from them: as many cells along x as back along y) or as near
            it as there is room, and then as near them as puts two talks' reach between them
            (map_audit.NPC_APART), the right before the left, no further than NPC_REACH from the
            middle;
          * **the rest out in the wilds** (`wild_spot`), each in the land whose mob they ask for,
            beside a road or a trail where it runs through that land, as deep in it as such a cell is.

        Every one on open ground map_audit.NPC_ROOM cells all round (walked round, and seen whole), on
        the audit's roomy ground, map_audit.NPC_CLEAR from every spawn point (nobody comes back from a
        death standing on them), NPC_APART from each other, and map_audit.NPC_FROM_CAMPS from every
        camp's middle and every spot for the chest, so that whoever stands talking to one is outside
        every camp's leash. Returns its faults."""
        g = self.grid
        cx, cy = self.cx - self.x0, self.cy - self.y0
        spawns = [(x - self.x0, y - self.y0) for (x, y) in self.spawns]
        roomy = self.audit.roomy
        apart, from_camps = map_audit.NPC_APART, map_audit.NPC_FROM_CAMPS
        problems = []

        def clear(x, y):
            return ((x, y) in roomy and map_audit.npc_stands(g, spawns, x, y)
                    and not self.camps_near.any_within(x, y, from_camps)
                    and not self.chests_near.any_within(x, y, from_camps)
                    and all(math.hypot(x - n["x"], y - n["y"]) >= apart for n in self.npcs))
        beside = None
        for (who, where) in GIVERS[self.key]:
            spot = None
            if where == "town" and not self.npcs:
                for k in range(1, NPC_REACH):
                    if math.hypot(k, k) > NPC_REACH:
                        break
                    if clear(cx + k, cy + k):
                        spot = (cx + k, cy + k)
                        break
            elif where == "town":
                # beside the first: in front of the middle, as near the eye as they are, then as near them,
                # the right before the left (on the screen's across, that is as many cells along x as back
                # along y from them)
                x1, y1 = self.npcs[0]["x"], self.npcs[0]["y"]
                spots = [(x, y) for y in range(cy - NPC_REACH, cy + NPC_REACH + 1) for x in range(cx - NPC_REACH, cx + NPC_REACH + 1)
                         if math.hypot(x - cx, y - cy) <= NPC_REACH]
                spots.sort(key=lambda p: (p[0] + p[1] < cx + cy, abs(p[0] + p[1] - x1 - y1), math.hypot(p[0] - x1, p[1] - y1), -p[0]))
                spot = next((p for p in spots if clear(*p)), None)
            else:
                if beside is None:
                    beside = self.rings_from_ways(NPC_BESIDE[1] + 1)
                spot = self.wild_spot(where, beside, clear)
            if spot is None:
                problems.append(f"no room for {who} " + (f"within {NPC_REACH} cells of its region's middle" if where == "town" else
                                                         f"beside a way through its {where}"))
                continue
            self.npcs.append(dict(npc=who, x=spot[0], y=spot[1], **({} if where == "town" else {"area": where})))
        region = dict(self.region(), x=cx, y=cy)
        problems += map_audit.npc_problems(g, spawns, [region], self.npcs, self.camps, self.chests)
        return [f"{self.key}: {p}" for p in problems]

    def place_curios(self):
        """The zone's curios (design/mmo.md, *Curios*): the small things standing about in its wilds to come upon,
        each a landmark of a kind the landmarks' index marks as one (generate_landmarks.py's `curio`: which of
        the zone's lands it stands in, how many of it at the most, on the land or out in the water). They are
        stood last, on the block as everything else left it, and **nothing else moves for them**: each on open
        ground of one of its lands (the zone's own, not the next zone's coming in toward a border) with
        CURIO_CLEAR cells of open ground all round what it stands on, so nothing by it is a squeeze and no way
        is shut; clear of the town, the borders and their passes, the roads and trails, the wilds' places, the
        wonders, every camp, every spot for the chest, everyone with a quest and where anyone arrives; out of
        the strip along each border that the zone across shows as its apron (a map has the footing of what
        stands in its apron, never the landmark); CURIO_APART from the next curio and CURIO_SAME from the next
        of its kind. Three in five of a kind stand
        where a road or a trail goes by (CURIO_BESIDE off it), the rest anywhere, for whoever leaves the ways. One
        that stands in the water (a boat, a buoy) stands a few cells off a shore of one of its lands, all its
        footing and two cells round it water. Found on a grid, each point a little off itself, the points in an
        order of their own, as the camps are. Its landmarks join the zone's (`landmarks`); returns its faults."""
        kinds = wonders.curios_of(self.key)
        if not kinds:
            return []
        w, h = self.w, self.h
        beside = self.rings_from_ways(CURIO_BESIDE[1] + 2)
        arrivals = [(gate["arrive"]["x"], gate["arrive"]["y"]) for gate in self.plan.gates_of(self.key)]
        salt0 = 7400 + cell_seed(self.spec)
        stood = Near(128)       # the curios standing so far, by where, each with its kind
        ground = self.ground_by_land() if SCALE > 1 else {}
        first = len(self.landmarks)
        for n, (kind, e) in enumerate(kinds):
            cur = e["curio"]
            lands, afloat = set(cur["lands"]), cur["on"] == "water"
            cells = [tuple(c) for c in e["cells"]]
            salt = salt0 + 37 * n
            near, far = [], []
            for j in range(CURIO_STEP // 2, h, CURIO_STEP):
                for i in range(CURIO_STEP // 2, w, CURIO_STEP):
                    x = i + int((h01(i, j, salt + 1) - 0.5) * 0.8 * CURIO_STEP)
                    y = j + int((h01(i, j, salt + 2) - 0.5) * 0.8 * CURIO_STEP)
                    if not (12 <= x < w - 12 and 12 <= y < h - 12):
                        continue
                    by_a_way = not afloat and CURIO_BESIDE[0] <= beside[y][x] <= CURIO_BESIDE[1]
                    (near if by_a_way else far).append((h01(i, j, salt), x, y))
            near.sort()
            far.sort()
            # so many of a kind in a zone a layout wide; in a wider one, that many to every CURIO_GROUND cells
            # of the lands it stands in (or off the shore of)
            want = cur["many"]
            if SCALE > 1:
                cells_of_them = sum(n for (name, n) in ground.items() if not lands or name in lands)
                want = max(1, int(round(cur["many"] * cells_of_them / float(CURIO_GROUND))))
            by_ways = (want * 3 + 4) // 5
            many = 0
            for (spots, most) in ((near, by_ways), (far, want), (near, want)):
                for (_, x, y) in spots:
                    if many >= most:
                        break
                    if not self.curio_room(kind, cells, x, y, lands, afloat, stood, arrivals):
                        continue
                    for (dx, dy) in cells:
                        self.grid[y + dy][x + dx] = FOOTING
                        self.fixed[y + dy][x + dx] = True
                        self.claim[y + dy][x + dx] = True
                    self.landmarks.append(dict(kind=kind, x=x, y=y))
                    stood.add(x, y, kind)
                    many += 1
            if many == 0:
                self.notes.append(f"nowhere for its curio {kind} ({', '.join(sorted(lands)) or 'anywhere'})")
        self.curios = len(self.landmarks) - first
        # the map's rules again, with the curios standing: room to walk and to fight, all open ground one piece
        spawns = [(x - self.x0, y - self.y0) for (x, y) in self.spawns]
        audit = map_audit.Audit(self.grid, spawns)
        problems = audit.problems()
        problems += map_audit.wonder_problems(self.grid, [self.region()], self.wonders, self.landmarks)
        # (the ground as they leave it, for the wonders' doors stood after them)
        self.audit = audit
        return [f"{self.key}: with its curios standing, {p}" for p in problems]

    def walked_round(self, o, px, py, ax, ay):
        """Is a wonder's door with its pad at (px, py) walked round, never through: with its pad taken as cover, the
        ground round the wonder held to the maps' rules is no tighter, no more of it behind a choke and none of it
        out of reach from where whoever comes back up stands (a pad on a boardwalk five wide, the way to the rest of a
        wonder, would leave a cell either side of it, and whoever walked out to the wonder would be taken down)."""
        m = o["radius"] + 16
        x0, y0 = max(0, o["x"] - m), max(0, o["y"] - m)
        x1, y1 = min(self.w, o["x"] + m + 1), min(self.h, o["y"] + m + 1)
        crop = [row[x0:x1] for row in self.grid[y0:y1]]
        at = [(ax - x0, ay - y0)]
        before = map_audit.Audit(crop, at)
        for j in range(2):
            crop[py + j - y0] = list(crop[py + j - y0])
            for i in range(3):
                crop[py + j - y0][px + i - x0] = WALL
        after = map_audit.Audit(crop, at)

        def cost(a):
            return len(a.tight), sum(len(p) for p in a.cut_off), len(a.stranded)
        b, c = cost(before), cost(after)
        # (the pad's own six cells are no longer open: none of them counts against it)
        return c[0] <= b[0] and c[1] <= b[1] and c[2] <= b[2]

    def place_adventure_doors(self):
        """Each wonder's door into the adventure beneath it (design/mmo.md, *Adventures*): a pad of the gates' rune
        floor three cells by two (ADVENTURE_PAD), a gate with `door` leading to the adventure (`<zone>_<wonder>`, a
        zone of its own: scripts/generate_adventures.py) and named for the wonder. Laid after everything else, on
        the block as everything else left it, over open ground that stays open ground: **nothing else in the zone
        moves for it**, nor does a walk or a shot go anywhere it didn't. It stands in the wonder's disc,
        ADVENTURE_FROM_EDGE in from its edge, or with no room there no further than ADVENTURE_BEYOND past it (the
        Kraken's Reach: its deck is under the kraken's arms but at its pier's mouth, so its door is where the pier
        comes ashore), on the roomy ground and on no way, with open ground a cell all round
        it and where whoever comes back out stands (ADVENTURE_ARRIVE in front of it, toward +y, which is down the
        screen and in sight; an arrival, so CAMP_CLEAR from every camp's middle as every arrival is, and from every
        spot for the chest where it can be: a wonder is 12 from one, and the Moon Lotus's deck is all within 45 of
        one), out from under every one of the wonder's landmarks' pictures (the ground is drawn before them: one
        standing over the pad would hide it), and **walked round** (`walked_round`: taken as cover, the pad leaves
        the ground round the wonder no tighter, so it never stands on a way anyone walks along to the rest of the
        wonder); of those places, the nearest the wonder's middle.
        A wonder with no such place is a fault. Returns the faults."""
        index = map_audit.landmark_index()
        g, w, h = self.grid, self.w, self.h
        roomy = self.audit.roomy
        taken = {c for d in self.doors for c in map_audit.pad_cells(d)}
        problems = []
        for o in self.wonders:
            # Each of its landmarks' pictures on the screen (a cell's middle at ((x - y) * 20, (x + y) * 10) units)
            shown = []
            for m in self.landmarks:
                if math.hypot(m["x"] - o["x"], m["y"] - o["y"]) > o["radius"] + 40:
                    continue
                e = index.get(m["kind"])
                if e is None:
                    continue
                sx, sy = (m["x"] - m["y"]) * 20, (m["x"] + m["y"]) * 10
                shown.append((sx - e["ax"], sy - e["ay"], sx - e["ax"] + e["w"], sy - e["ay"] + e["h"]))

            def hidden(x, y):
                sx, sy = (x - y) * 20, (x + y) * 10
                return any(x0 - 20 < sx < x1 + 20 and y0 - 10 < sy < y1 + 10 for (x0, y0, x1, y1) in shown)

            def open_round(cells):
                return all(0 <= x < w and 0 <= y < h and g[y][x] in WALKABLE and (x, y) not in taken
                           for (cx, cy) in cells for y in (cy - 1, cy, cy + 1) for x in (cx - 1, cx, cx + 1))

            found = []
            r = o["radius"] + ADVENTURE_BEYOND
            for py in range(o["y"] - r, o["y"] + r):
                for px in range(o["x"] - r, o["x"] + r):
                    pad = [(px + i, py + j) for j in range(2) for i in range(3)]
                    if any(math.hypot(x - o["x"], y - o["y"]) > r for (x, y) in pad):
                        continue
                    if not all(0 <= x < w and 0 <= y < h for (x, y) in pad):
                        continue
                    outside = any(math.hypot(x - o["x"], y - o["y"]) > o["radius"] - ADVENTURE_FROM_EDGE for (x, y) in pad)
                    ax, ay = px + 1, py + 1 + ADVENTURE_ARRIVE
                    if not open_round(pad) or not open_round([(ax, ay)]):
                        continue
                    if any(c not in roomy for c in pad) or (ax, ay) not in roomy:
                        continue
                    if any(self.keep[y][x] in (ROAD, TRAIL) for (x, y) in pad):
                        continue
                    if any(hidden(x, y) for (x, y) in pad + [(ax, ay)]):
                        continue
                    # whoever comes back up is an arrival: out of every camp's reach, as every arrival is, and if it
                    # can be, of every spot for the chest (whose guards are a camp)
                    if self.camps_near.any_within(ax, ay, map_audit.CAMP_CLEAR):
                        continue
                    near_chest = self.chests_near.any_within(ax, ay, map_audit.CAMP_CLEAR)
                    d = math.hypot(px + 1 - o["x"], py + 0.5 - o["y"])
                    found.append(((outside, near_chest, round(d, 3), h01(px, py, 5150)), px, py, ax, ay))
            found.sort()
            best = next((f for f in found if self.walked_round(o, f[1], f[2], f[3], f[4])), None)
            if best is None:
                problems.append(f"{self.key}: its wonder {o['key']} has nowhere for the door into its adventure")
                continue
            _, px, py, ax, ay = best
            for j in range(2):
                for i in range(3):
                    g[py + j][px + i] = ADVENTURE_PAD
                    self.fixed[py + j][px + i] = True
                    taken.add((px + i, py + j))
            self.doors.append(dict(name=o["key"], pad=dict(x=px, y=py, width=3, height=2), arrive=dict(x=ax, y=ay)))
        # Held to the doors' rules with them standing (map_audit.door_problems: the buildings' and the wonders')
        spawns = [(x - self.x0, y - self.y0) for (x, y) in self.spawns]
        gates = self.plan.gates_of(self.key) + self.door_gates()
        problems += [f"{self.key}: {p}" for p in
                     map_audit.door_problems(self.key, g, spawns, gates, [self.region()], roomy, insides()) +
                     map_audit.camp_problems(g, spawns, gates, self.camps) +
                     map_audit.chest_problems(g, spawns, gates, self.camps, self.chests)]
        return problems

    def curio_room(self, kind, cells, x, y, lands, afloat, stood, arrivals):
        """Whether a curio of `kind` may stand with its anchor at (x, y) of the block (place_curios's rules)."""
        w, h, g = self.w, self.h, self.grid
        if self.rim_distance(x + self.x0, y + self.y0) < CURIO_FROM_REGION:
            return False
        for (d, _, _, other) in stood.within(x, y, CURIO_SAME):
            if d < CURIO_APART or other == kind:
                return False
        if self.camps_near.any_within(x, y, CURIO_FROM_CAMPS):
            return False
        if any(math.hypot(x - o["x"], y - o["y"]) < o["radius"] + CURIO_FROM_WONDER for o in self.wonders):
            return False
        if self.chests_near.any_within(x, y, CURIO_FROM_CHEST):
            return False
        if any(math.hypot(x - p["x"], y - p["y"]) < CURIO_FROM_PEOPLE for p in self.npcs):
            return False
        if any(math.hypot(x - ax, y - ay) < CURIO_FROM_ARRIVAL for (ax, ay) in arrivals):
            return False
        foot = [(x + dx, y + dy) for (dx, dy) in cells]
        # ...and out of the strip of this zone that the zone across each border shows as its apron (APRON cells
        # of it, to look at): a map has the footing of whatever stands in its apron and not the landmark, which
        # is the other zone's, so a curio there would be bare ground from across the border and pop up at the gate
        for (axis, line, _, _) in self.borders:
            for (fx, fy) in foot:
                if abs((fx + self.x0 if axis == "x" else fy + self.y0) - line) <= APRON + CURIO_CLEAR:
                    return False
        if not afloat:
            it = self.own[y][x]
            if not it or self.land[y][x] != it or (lands and self.lands[it]["key"] not in lands):
                return False
        k = 2 if afloat else CURIO_CLEAR
        seen = set()
        for (fx, fy) in foot:
            for yy in range(fy - k, fy + k + 1):
                for xx in range(fx - k, fx + k + 1):
                    if (xx, yy) in seen:
                        continue
                    seen.add((xx, yy))
                    if not (0 <= xx < w and 0 <= yy < h):
                        return False
                    if self.band[yy][xx] or self.hall[yy][xx] or self.decked[yy][xx] or self.place[yy][xx] > 0:
                        return False
                    if afloat:
                        if self.kind[yy][xx] not in (SEA, LAKE) or g[yy][xx] not in POOLS or self.riv[yy][xx] or self.claim[yy][xx]:
                            return False
                    elif self.kind[yy][xx] != LAND or g[yy][xx] not in WALKABLE or self.keep[yy][xx] >= ROAD:
                        return False
        if afloat:
            # a few cells off a shore of one of its lands, where it is seen from
            lo, hi = CURIO_OFFSHORE
            nearest, shore = None, None
            for yy in range(max(0, y - hi), min(h, y + hi + 1)):
                for xx in range(max(0, x - hi), min(w, x + hi + 1)):
                    if self.kind[yy][xx] == LAND and g[yy][xx] in WALKABLE:
                        d = min(math.hypot(xx - fx, yy - fy) for (fx, fy) in foot)
                        if nearest is None or d < nearest:
                            nearest, shore = d, self.lands[self.own[yy][xx]]
            if nearest is None or not lo <= nearest <= hi:
                return False
            if lands and (shore is None or shore["key"] not in lands):
                return False
        return True

    def rings_from_ways(self, reach):
        """How many rings out from the nearest cell of a road or a trail each cell of the block is (a
        walk of eight ways out from them, a ring at a time), as far as `reach`; `reach` for every cell
        further than that. Rows of bytes."""
        return map_audit.rings(bits_of(self.keep, (ROAD, TRAIL)), self.w, reach)

    def wild_spot(self, area, beside, clear):
        """Where someone of the zone's wilds stands (place_npcs): in the land `area`, beside a road or a
        trail where it runs through it (NPC_BESIDE cells off its edge, where anyone walking it sees
        them), NPC_FROM_REGION out past the region's rim, on no border or pass, on ground laid as the
        zone's own land (not as the next zone's, which comes in toward a border), and as deep in that
        land as any such cell (`depth_in`: the one with the most of the land's own ground round it, a
        hash of the cell between two as deep), where `clear` says one could stand, **and within reach of
        the camps of their mob** (map_audit.NPC_CAMPS_NEAR of the land's camps, or all it has, within
        NPC_CAMPS_WITHIN cells: in a land a thousand cells across the deepest cell beside a way may be
        a long walk from anything to hunt, and a quest is an errand of minutes; every giver of the
        fourteen zones had thirteen camps and more in reach where they stood, so the rule moved nobody,
        2026-12-12). None if there is no such cell."""
        lo, hi = NPC_BESIDE
        own, land, band, hall = self.own, self.land, self.band, self.hall
        salt = 6300 + cell_seed(self.spec)
        best, best_score = None, None
        # (and within reach of their mob's camps: `in_reach`, asked only of a cell that would be the best)
        wanted = map_audit.camps_wanted(self.camps, area)
        for y in range(self.h):
            row, owned, laid = beside[y], own[y], land[y]
            for x in range(self.w):
                if not lo <= row[x] <= hi:
                    continue
                it = owned[x]
                if not it or self.lands[it]["key"] != area or laid[x] != it or band[y][x] or hall[y][x]:
                    continue
                if self.rim_distance(x + self.x0, y + self.y0) < NPC_FROM_REGION or not clear(x, y):
                    continue
                if any(math.hypot(x - o["x"], y - o["y"]) < o["radius"] for o in self.wonders):
                    continue    # nobody with a quest stands in a wonder: it is somewhere to look at
                score = (self.depth_in(area, x, y), h01(x, y, salt))
                if (best_score is None or score > best_score) and map_audit.camps_in_reach(self.camps, area, x, y) >= wanted:
                    best, best_score = (x, y), score
        return best

    def depth_in(self, area, x, y):
        """How deep in the land `area` (x, y) is: how many of the points on four rings round it, eight
        to thirty-two cells out, are that land's own ground (the zone's ground, laid as its own land)."""
        n = 0
        for r in (8, 16, 24, 32):
            for k in range(16):
                a = k * math.pi / 8
                xx, yy = int(round(x + r * math.cos(a))), int(round(y + r * math.sin(a)))
                if 0 <= xx < self.w and 0 <= yy < self.h and self.kind[yy][xx] == LAND:
                    it = self.own[yy][xx]
                    if it and self.lands[it]["key"] == area and self.land[yy][xx] == it:
                        n += 1
        return n

    def ground_by_land(self):
        """How many cells of the zone's ground each of its own lands comes to: {the land's key: cells}."""
        out = {}
        ground = bits_of(self.kind, (LAND,))
        for (it, _) in self.plan.lobes[self.key]:
            if it["key"] not in out:
                n = self.land_no(it)
                out[it["key"]] = sum(map_audit.count_of(a & b) for (a, b) in zip(ground, bits_of(self.own, (n,))) if a)
        return out

    def open_cells(self):
        """How many cells of the block are open ground, as it stands."""
        return sum(row.translate(_OPEN).count(1) for row in self.grid)

    def region(self, apron=False):
        x0, y0 = self.plan.origin(self.key, apron)
        return dict(name=self.made.name, background=self.made.background, x=self.cx - x0, y=self.cy - y0,
                    radius=self.disc, **({"hub": True} if self.spec.get("hub") else {}))

    def stats(self):
        walk = self.open_cells()
        gates = self.plan.gates_of(self.key)
        by_area = {}
        for c in self.camps:
            n, _, _ = by_area.get(c["area"], (0, None, 0))
            by_area[c["area"]] = (n + 1, c["mob"], c["count"])
        ground = sum(row.count(LAND) for row in self.kind)
        # (what a zone wider than its layout has by its ground: how many places it wanted, its chest's spots by land)
        wanted = f" ({self.places_wanted} wanted and its wonders)" if SCALE > 1 else ""
        by_land = self.chests_by_land
        spots = f" ({', '.join(f'{a} {n}' for a, n in sorted(by_land.items()))})" if by_land else ""
        return f"{self.w}x{self.h}, its ground {ground} cells ({100.0 * ground / (self.w * self.h):.0f}%), {walk} open, " \
               f"{len(self.spawns)} spawns, {len(self.wilds)} places{wanted}, {self.counts['plots']} plots and " \
               f"{self.counts['stamps']} small things in its wilds, {len(self.camps)} camps of " \
               f"{sum(c['count'] for c in self.camps)} mobs ({self.camps_wanted} wanted for {self.wild_cells} open cells of wilds: " \
               f"{1e4 * len(self.camps) / max(1, self.wild_cells):.3f} to ten thousand; " \
               f"{', '.join(f'{a} {n} of {many} {mob}' for a, (n, mob, many) in sorted(by_area.items()))}), " \
               f"{len(self.chests)} spots for its chest{spots}, {self.curios} curios, {len(self.npcs)} people with quests " \
               f"({sum(1 for n in self.npcs if 'area' not in n)} in its town), gates {', '.join(g['name'] + ' to ' + g['to'] for g in gates)}"


def peak_mb():
    """The most memory this process has held so far, in megabytes (its resident set at its largest)."""
    import resource
    peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return peak / (1024.0 * 1024.0) if sys.platform == "darwin" else peak / 1024.0


def build_block(args):
    """One block of the world, start to finish: everything of a zone's map that is the zone's own.
    A process's whole job (build): returns what the world, and the zones' maps, are assembled from."""
    key, preview_dir = args
    t0 = time.time()
    took = []

    def step(what, fn):
        t = time.time()
        out = fn()
        took.append(f"{what} {time.time() - t:.1f}s {peak_mb():.0f}MB")
        return out
    b = Block(key)
    step("region", b.place_region)
    b.cut_gates()
    step("buildings", b.place_buildings)
    step("roads", b.lay_roads)
    step("shape", b.lay_shape)
    step("borders", b.lay_borders)
    step("river", b.lay_rivers)
    step("wonders", b.place_wonders)
    step("places", b.place_wilds)
    step("plots", b.place_plots)
    step("small", b.place_stamps)
    step("paint", b.paint_wilderness)
    lights = step("dress", b.dress)
    props = step("scatter", b.scatter)
    filled = step("open", b.open_up)
    problems = step("check", b.check)
    problems += step("camps", b.place_camps)
    problems += step("chests", b.place_chests)
    problems += step("npcs", b.place_npcs)
    problems += step("curios", b.place_curios)
    problems += step("adventures", b.place_adventure_doors)
    if os.environ.get("REALM_TIMES"):
        # what each step took, and the most memory the process had held by the end of it
        print(f"{key}: " + ", ".join(took), file=sys.stderr)
    if preview_dir:
        pads = [c for g in b.plan.gates_of(key) + b.door_gates() for c in map_audit.pad_cells(g)]
        preview(b.grid, [(x - b.x0, y - b.y0) for (x, y) in b.spawns], os.path.join(preview_dir, f"{key}.png"), pads, b.camps, b.chests,
                b.npcs, b.wonders)
        b.audit.picture(os.path.join(preview_dir, f"{key}_audit.png"), scale=2)
    line = f"realm/{key}.json: {b.stats()}; region {b.made_in:.0f}s, {lights} things along its ways, {props} props, " \
           f"{filled} cells filled, {time.time() - t0:.0f}s"
    # (its cells go back to whoever asked deflated, a megabyte or so where a block four times as wide is nine:
    # the world is never held whole: `World`)
    return dict(key=key, cells=zlib.compress(b"".join(b.grid), 1), w=b.w, h=b.h, open=b.open_cells(),
        spawns=b.spawns, region=b.region(apron=True),
        name=b.made.name, background=b.made.background, problems=problems,
        notes=[f"{key}: {n}" for n in b.notes], line=line, wilds=[(x - b.x0, y - b.y0, r, what) for (x, y, r, what) in b.wilds],
        camps=b.camps, npcs=b.npcs, chests=b.chests, doors=b.door_gates(apron=True), wonders=b.wonders, landmarks=b.landmarks)


AREA_COLOURS = ((126, 200, 96), (236, 212, 120), (150, 196, 224), (214, 150, 190), (240, 160, 96), (170, 150, 220),
                (120, 214, 190), (200, 200, 200))


def plan_block(args):
    """A picture of one zone's plan alone, in a few seconds: its shape (each of its lands a colour
    of its own, the range dark, the water blue), its region, its roads, trails and river and its
    passes. What a layout (ZONES) is drawn and judged by, before the whole block is made.

    **A pixel to SCALE cells**: a zone as wide as its layout is drawn a pixel a cell, from the block's
    own shape (`lay_shape`: its ways' cuts through the range, and the ground no way reaches drowned);
    a wider one from every SCALE-th cell each way (`shape_cells`), which is the same picture in the
    same few seconds, with no cuts, and whatever of its ground a walk over the picture's own cells
    doesn't reach from the town shown dull red (an islet the block will drown: told to SCALE cells, so
    a neck narrower than that reads as cut)."""
    key, out_dir = args
    from PIL import Image
    step = SCALE
    b = Block(key)
    b.place_region()
    b.cut_gates()
    b.lay_roads()
    if step == 1:
        b.lay_shape()
        own, land, kind, lake = b.own, b.land, b.kind, b.grid
    else:
        own, land, kind, lake = b.shape_cells(step)
    h, w = len(kind), len(kind[0])
    names = []
    for (it, _) in b.plan.lobes[key]:
        if it["key"] not in names:
            names.append(it["key"])
    colours = dict(gm.PREVIEW_COLOURS)
    colours.update({CIRCUIT: (36, 114, 110), VOID: (24, 20, 62), 28: (66, 56, 104), 18: (146, 232, 72), 19: (255, 104, 182),
                    METAL: (178, 192, 208), GLASS: (170, 228, 244), ENERGY_FIELD: (178, 116, 240)})
    colours.update(places.BUILDING_COLOURS)
    cut_off = None
    if step > 1:
        # what a walk from the town reaches over the picture's cells: its ground, its ways and its passes
        ways = [[b.keep[gy * step][gx * step] in (ROAD, TRAIL) or b.hall[gy * step][gx * step] for gx in range(w)] for gy in range(h)]
        ground = bits_of(kind, (LAND,))
        open_ = [g | int("".join("1" if on else "0" for on in reversed(row)), 2) for (g, row) in zip(ground, ways)]
        reached = map_audit.flood(open_, w, {(b.cy - b.y0) // step: 1 << ((b.cx - b.x0) // step)}, diagonal=True)
        cut_off = [flags_of(g & ~r, w) for (g, r) in zip(ground, reached)]
    img = Image.new("RGB", (w, h))
    px = img.load()
    count = {n: 0 for n in names}
    lost = 0
    for gy in range(h):
        cy = gy * step
        for gx in range(w):
            cx = gx * step
            k = kind[gy][gx]
            x, y = cx + b.x0, cy + b.y0
            if b.rim_distance(x, y) <= 0:
                c = colours.get(b.grid[cy][cx], (255, 0, 255))
            elif b.hall[cy][cx]:
                c = (250, 250, 250)
            elif b.keep[cy][cx] == ROAD:
                c = (120, 84, 40)
            elif b.keep[cy][cx] == TRAIL:
                c = (250, 240, 200)
            elif k == RANGE:
                c = (58, 62, 66)
            elif k == SEA:
                c = (40, 96, 190) if b.sea_near == WATER else colours.get(b.sea_near, (40, 96, 190))
            elif k == LAKE:
                c = (230, 90, 40) if lake[gy][gx] == LAVA else (70, 150, 230)
            elif cut_off is not None and cut_off[gy][gx]:
                c = (150, 60, 60)
                lost += 1
            else:
                name = b.lands[own[gy][gx]]["key"]
                c = AREA_COLOURS[names.index(name) % len(AREA_COLOURS)]
                count[name] += 1
                if land[gy][gx] != own[gy][gx]:
                    c = tuple(int(v * 0.8) for v in c)      # the next zone's land coming in
            px[gx, gy] = c
    for river in b.plan.rivers[key]:
        for (rx, ry, half, _) in river["pts"]:
            if b.inside(math.floor(rx), math.floor(ry)):
                px[(math.floor(rx) - b.x0) // step, (math.floor(ry) - b.y0) // step] = (0, 230, 255)
    # the lines the block ends on
    for (axis, line, low, high) in b.borders:
        for t in range(h if axis == "x" else w):
            a = (line - (b.x0 if axis == "x" else b.y0) - (1 if low == key else 0)) // step
            if 0 <= a < (w if axis == "x" else h):
                px[(a, t) if axis == "x" else (t, a)] = (255, 0, 255)
    # where its wonders are to stand, each a ring as wide as it is
    bx, by = b.plan.corner[key]
    for (wkey, wx, wy) in ZONES[key].get("wonders", ()):
        _, r = wonders.WONDERS[wkey]["make"](0)
        for k in range(360):
            a = math.radians(k)
            cx = int(round((bx + wx * SCALE - b.x0 + r * math.cos(a)) / step))
            cy = int(round((by + wy * SCALE - b.y0 + r * math.sin(a)) / step))
            if 0 <= cx < w and 0 <= cy < h:
                px[cx, cy] = (255, 255, 255)
    img.save(os.path.join(out_dir, f"{key}_plan.png"))
    each = step * step
    ground = sum(count.values()) * each
    about = "" if step == 1 else "about "
    return dict(key=key, w=w, h=h, origin=(b.x0, b.y0), path=os.path.join(out_dir, f"{key}_plan.png"),
                line=f"{key}: its ground {about}{ground} cells ({100.0 * ground / (b.w * b.h):.0f}% of {b.w}x{b.h}); "
                     + ", ".join(f"{n} {count[n] * each}" for n in names)
                     + (f"; {about}{lost * each} cells of its lobes no way reaches" if lost else ""))


def plan_pictures(keys, jobs, out_dir):
    """`--plan`: a picture of each zone's plan (a pixel to SCALE cells), and of the world's (a third the size)."""
    import multiprocessing
    from PIL import Image
    os.makedirs(out_dir, exist_ok=True)
    work = [(key, out_dir) for key in keys]
    with multiprocessing.Pool(min(jobs, len(work))) as pool:
        done = pool.map(plan_block, work, chunksize=1)
    third = 3 * SCALE
    world = Image.new("RGB", ((X1 - X0) // third, (Y1 - Y0) // third), (20, 20, 24))
    for d in done:
        print(d["line"])
    for d in reversed(done):        # (the first zone's where two zones' margins meet: `World.box`)
        img = Image.open(d["path"]).resize((d["w"] // 3, d["h"] // 3))
        world.paste(img, ((d["origin"][0] - X0) // third, (d["origin"][1] - Y0) // third))
    world.save(os.path.join(out_dir, "world_plan.png"))


def zone_json(block, world):
    """A zone's map: its block, and round it its apron, APRON cells of whatever the world has past
    each line the block ends on (`world`: the blocks this run made, side by side: `World`; the deep sea
    where it made none). The apron is there to be seen from the zone's side of its borders, so that the land goes on
    past them and a gate is a way through and not the world's edge; nobody stands on it or
    shoots over it (`bounds`: the zone's own ground, which is all the game takes as there:
    WorldData.playable). Everything in the map's own coordinates, which begin at the apron's corner;
    `origin` says where that corner is in the world's (the generator's own cells, which never move as
    zones are added: a zone west of the Tundra's column begins below nought), which is what lines two
    zones up now that no file is the whole world (map_audit.world_origin, WorldMapsTest).
    Its own ground is its block's, cell for cell: where its sea's margin and another zone's meet at the
    corner of an empty cell, each zone's map has its own and the world the first's (`World.box`).
    Its cells are written packed (map_audit.layer_of: a byte a cell, deflated), a ninth of a byte a cell
    where a grid of numbers is two and a half."""
    key = block["key"]
    p = plan()
    bx0, by0 = p.origin(key)
    zx0, zy0, zx1, zy1 = p.zone_box(key)
    w, h = p.zone_size(key)
    rows = world.box(zx0, zy0, zx1, zy1, own=key)
    return {
        "name": block["name"],
        "background": block["background"],
        "width": zx1 - zx0,
        "height": zy1 - zy0,
        "origin": {"x": zx0, "y": zy0},
        "bounds": {"x": bx0 - zx0, "y": by0 - zy0, "width": w, "height": h},
        "layers": [map_audit.layer_of(rows, packed=True)],
        "spawnPoints": [{"x": x - zx0, "y": y - zy0} for (x, y) in block["spawns"]],
        "regions": [block["region"]],
        # its gates through its borders, then its town's doors into its buildings (shop, tavern, bank)
        "gates": p.gates_of(key, apron=True) + block["doors"],
        # where its mobs live (the block's own coordinates are the map's less its apron)
        "camps": [dict(c, x=c["x"] + bx0 - zx0, y=c["y"] + by0 - zy0) for c in block["camps"]],
        # ...and where its people stand
        "npcs": [dict(n, x=n["x"] + bx0 - zx0, y=n["y"] + by0 - zy0) for n in block["npcs"]],
        # ...and where its chest of gold may stand
        "chests": [dict(c, x=c["x"] + bx0 - zx0, y=c["y"] + by0 - zy0) for c in block["chests"]],
        # its wonders, each a name and a disc, and the landmarks standing in them, each where its anchor's cell is
        "wonders": [dict(name=o["name"], x=o["x"] + bx0 - zx0, y=o["y"] + by0 - zy0, radius=o["radius"]) for o in block["wonders"]],
        "landmarks": [dict(m, x=m["x"] + bx0 - zx0, y=m["y"] + by0 - zy0) for m in block["landmarks"]],
    }


class World:
    """The world as a run made it: its blocks side by side (an empty cell of the grid, or a zone `--only`
    left out, the deep sea). What each zone's apron is cut from (`zone_json`), and what `--preview` draws
    whole; no file is it, **and nothing holds it whole**: each block's cells are kept as its process handed
    them back, deflated, and the few a zone's map needs (its own, and a strip of each block beside it) are
    opened as they are asked for. A world of blocks four times as wide is 130 million cells: held whole, a list
    a row as it was, it was a gigabyte of the process that only had to cut the aprons
    (plans/mmo-bigger-world-4-generator.md). Where two zones' margins of sea meet (each beside the same empty
    cell, one along its side and one along the next: the cell's corner), the world has the first's, in the
    order they were made (REGIONS'): the older zone's is the world's as it was, and each zone's map has its
    own (`zone_json`)."""

    KEPT = 4        # this many blocks' cells are kept open at once

    def __init__(self, blocks):
        p = plan()
        self.blocks = {b["key"]: b for b in blocks}
        self.spans = {b["key"]: p.origin(b["key"]) + (b["w"], b["h"]) for b in blocks}
        self._open = {}

    def rows(self, key):
        """A block's cells, a row of bytes a row."""
        rows = self._open.pop(key, None)
        if rows is None:
            b = self.blocks[key]
            cells, w = memoryview(zlib.decompress(b["cells"])), b["w"]
            rows = [cells[i:i + w] for i in range(0, len(cells), w)]
            while len(self._open) >= self.KEPT:
                self._open.pop(next(iter(self._open)))
        self._open[key] = rows
        return rows

    def box(self, x0, y0, x1, y1, own=None, step=1):
        """The world's cells from (x0, y0) to (x1, y1), a row of bytes a row (with `step`, every so many of
        them each way: a picture's): of two blocks that both have a cell the first's in the order they were
        made, and `own`'s before any other's."""
        out = [bytearray([DEEP]) * len(range(x0, x1, step)) for _ in range(y0, y1, step)]
        for key in [k for k in reversed(list(self.blocks)) if k != own] + ([own] if own else []):
            bx, by, bw, bh = self.spans[key]
            ax0, ay0, ax1, ay1 = max(x0, bx), max(y0, by), min(x1, bx + bw), min(y1, by + bh)
            # (the first cell of the block's that is one of those asked for, each way)
            ax0 += (x0 - ax0) % step
            ay0 += (y0 - ay0) % step
            if ax0 >= ax1 or ay0 >= ay1:
                continue
            rows = self.rows(key)
            for y in range(ay0, ay1, step):
                part = rows[y - by][ax0 - bx:ax1 - bx:step]
                out[(y - y0) // step][(ax0 - x0) // step:(ax0 - x0) // step + len(part)] = part
        return out

    def open_cells(self):
        """How many of the world's cells are open ground: each block's, less whatever of it lies under a
        block made before it."""
        n = sum(b["open"] for b in self.blocks.values())
        keys = list(self.blocks)
        for j, key in enumerate(keys):
            bx, by, bw, bh = self.spans[key]
            under = set()
            for other in keys[:j]:
                ox, oy, ow, oh = self.spans[other]
                under.update((x, y) for y in range(max(by, oy), min(by + bh, oy + oh)) for x in range(max(bx, ox), min(bx + bw, ox + ow)))
            if under:
                rows = self.rows(key)
                n -= sum(1 for (x, y) in under if rows[y - by][x - bx] in WALKABLE)
        return n


def empty_cells_at_sea(world):
    """A whole run's world: every cell of a zone's block made (the empty cells of the grid, and the sea's
    margin beside them that no zone has, are the deep sea: `World.box`). Its faults."""
    problems = []
    for spec in REGIONS:
        key = spec["key"]
        x0, y0, x1, y1 = span_of(spec)
        if world.spans.get(key) != (x0, y0, x1 - x0, y1 - y0):
            problems.append(f"{key}'s block was never made, or not all of it: the cells from ({x0},{y0}) to ({x1},{y1}) of the world")
    return problems


# What a block's process holds at its most, measured (2026-12-11, REALM_TIMES=1): 60 MB before it has a block
# (the generators, the plan, the region), and 95 bytes a cell by the end (its grids, sixteen bytes a cell; the
# shape's fields, rows of doubles, while it is laid; the noises' lattices; the audit's rows): 100 MB for a block
# a layout wide, 0.85 GB for one four times as wide.
BLOCK_MB = (60.0, 95.0)


def free_mb():
    """How much memory the machine has to give, in megabytes: what is free and what it would let go of
    without putting anyone's in swap (a Mac's `vm_stat`: its free, speculative and purgeable pages and half
    of its inactive ones, the rest of which are somebody's memory it would have to write out; Linux's
    MemAvailable). None where neither says."""
    import subprocess
    try:
        if sys.platform == "darwin":
            out = subprocess.run(["vm_stat"], capture_output=True, text=True, timeout=5).stdout
            page = int(out.split("page size of")[1].split()[0])
            pages = 0.0
            for line in out.splitlines():
                name, _, n = line.partition(":")
                if name.strip() in ("Pages free", "Pages speculative", "Pages purgeable"):
                    pages += int(n.strip().rstrip("."))
                elif name.strip() == "Pages inactive":
                    pages += int(n.strip().rstrip(".")) / 2.0
            return pages * page / 1048576.0
        with open("/proc/meminfo") as f:
            for line in f:
                if line.startswith("MemAvailable:"):
                    return int(line.split()[1]) / 1024.0
    except (OSError, ValueError, IndexError, subprocess.SubprocessError):
        pass
    return None


def jobs_for(blocks):
    """How many blocks to make at once when nobody says: one for each core, and no more than the memory
    the machine has free when the run begins holds (four fifths of it: a block over its share is a
    process in swap, and the disk is what swap eats), each block's process at its peak (BLOCK_MB). One
    at the least: one block at a time is a longer run, not a failed one."""
    cores = os.cpu_count() or 4
    free = free_mb()
    if free is None:
        return max(1, min(cores, blocks))
    each = BLOCK_MB[0] + BLOCK_MB[1] * (BLOCK + 2 * MARGIN) ** 2 / 1048576.0
    return max(1, min(cores, blocks, int(0.8 * free / each)))


def build(keys, jobs, preview_dir):
    work = [(key, preview_dir) for key in keys]
    if jobs <= 1 or len(work) == 1:
        return [build_block(w) for w in work]
    import multiprocessing
    with multiprocessing.Pool(min(jobs, len(work))) as pool:
        return pool.map(build_block, work, chunksize=1)


# The preview's colours for the grounds with something on them and the wilds' own things, wherever
# generate_maps' table has none: a shade off the ground each is, so a land shows as a texture
EXTRA_COLOURS = {FOOTING: (0, 255, 255), MARSH: (132, 122, 84), MOSS: (104, 186, 78), GRAVEL: (178, 160, 136), THORNS: (96, 84, 60), CRYSTAL: (150, 230, 240),
                 TALL_GRASS: (108, 192, 70), LEAF_LITTER: (150, 190, 76), SNOW_DRIFT: (226, 236, 250), CRACKED_ICE: (170, 218, 244),
                 SHELLS: (244, 220, 180), RIPPLES: (232, 196, 124), SCORIA: (100, 76, 76), RUBBLE: (118, 138, 120),
                 CRACKED_EARTH: (172, 132, 92), WHEAT: (236, 200, 84), FURROWS: (140, 96, 60), REEDS: (70, 130, 60),
                 STUMP: (120, 86, 52), SCARECROW: (200, 120, 40), SIGNPOST: (110, 70, 40), BRAZIER: (255, 140, 40),
                 PYLON: (120, 240, 255), URN: (190, 110, 70), CAMPFIRE: (255, 110, 30), STANDING_STONE: (110, 112, 120),
                 FENCE: (150, 110, 60), METAL: (178, 192, 208), GLASS: (170, 228, 244), ENERGY_FIELD: (178, 116, 240)}


def preview(grid, spawns, path, pads=(), camps=(), chests=(), npcs=(), sights=()):
    """A pixel a cell, in each tile's colour (generate_maps' table, and the space deck's and the
    gatehouses'); spawn points black, a zone's pads magenta, its camps ringed in red, the spots
    its chest may stand at crossed in white on black, where its people stand a gold square
    ringed in black, and its wonders ringed in white (a landmark's footing is cyan)."""
    from PIL import Image
    colours = dict(gm.PREVIEW_COLOURS)
    colours.update({CIRCUIT: (36, 114, 110), VOID: (24, 20, 62), 28: (66, 56, 104), 18: (146, 232, 72),
                    12: (150, 110, 60), 13: (178, 192, 208), 19: (255, 104, 182), 41: (120, 190, 240)})
    for t, c in EXTRA_COLOURS.items():
        colours.setdefault(t, c)
    colours.update(places.BUILDING_COLOURS)
    h, w = len(grid), len(grid[0])
    img = Image.frombytes("P", (w, h), b"".join(bytes(row) for row in grid))
    img.putpalette([v for t in range(256) for v in colours.get(t, (255, 0, 255))])
    img = img.convert("RGB")
    px = img.load()
    for (x, y) in pads:
        px[x, y] = (230, 40, 200)
    for (x, y) in spawns:
        px[x, y] = (0, 0, 0)
    for o in sights:
        for k in range(360):
            a = math.radians(k)
            cx, cy = int(round(o["x"] + o["radius"] * math.cos(a))), int(round(o["y"] + o["radius"] * math.sin(a)))
            if 0 <= cx < w and 0 <= cy < h:
                px[cx, cy] = (255, 255, 255)
    for c in camps:
        for k in range(72):
            a = math.radians(k * 5)
            cx, cy = int(round(c["x"] + c["radius"] * math.cos(a))), int(round(c["y"] + c["radius"] * math.sin(a)))
            if 0 <= cx < w and 0 <= cy < h:
                px[cx, cy] = (235, 30, 30)
    for c in chests:
        for k in range(-4, 5):
            for (cx, cy) in ((c["x"] + k, c["y"] + k), (c["x"] + k, c["y"] - k)):
                if 0 <= cx < w and 0 <= cy < h:
                    px[cx, cy] = (255, 255, 255) if abs(k) < 4 else (0, 0, 0)
    for n in npcs:
        for oy in range(-4, 5):
            for ox in range(-4, 5):
                if 0 <= n["x"] + ox < w and 0 <= n["y"] + oy < h:
                    px[n["x"] + ox, n["y"] + oy] = (255, 200, 40) if max(abs(ox), abs(oy)) < 3 else (0, 0, 0)
    img.save(path)


def write(path, world):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        json.dump(world, f, indent=2)
        f.write("\n")
    print(f"wrote {path} ({os.path.getsize(path) // 1024} KB)")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", action="store_true", help="check the world's zones, write nothing")
    ap.add_argument("--preview", help="also write a picture of the world and of each zone, and of their audits, here")
    ap.add_argument("--out", help="where to write the world's zones (realm/ in it): worlds/ by default")
    ap.add_argument("--only", help="make only these zones (names, with commas): nothing is written but their "
                                   "pictures, and with --out their maps there (never into worlds/: the world is one piece)")
    ap.add_argument("--jobs", type=int, help="how many blocks to make at once: a core each by default, or as many as "
                                              "there is memory free for, if that is fewer (`jobs_for`)")
    ap.add_argument("--scale", type=int, help="lay the world out this many times as wide as its layouts are written "
                                               f"({SCALE} without it), for a scratch run: with --out, --only, --plan or --check")
    ap.add_argument("--plan", help="only draw each zone's plan here (its shape, its lands, its ways), and the world's: "
                                   "seconds a zone, for working on a layout (ZONES)")
    args = ap.parse_args()
    if args.scale is not None and args.scale != SCALE:
        if not (args.out or args.only or args.plan or args.check):
            ap.error(f"--scale {args.scale} is not the tree's ({SCALE}): a world at another scale is a scratch one (--out <dir>)")
        # (the blocks' processes each read this module afresh: the environment tells them the scale)
        os.environ["REALM_SCALE"] = str(args.scale)
        set_scale(args.scale)
    keys = [s["key"] for s in REGIONS]
    if args.only:
        wanted = args.only.split(",")
        unknown = [k for k in wanted if k not in keys]
        if unknown:
            ap.error(f"--only names zones ({', '.join(keys)}): {', '.join(unknown)}")
        keys = [k for k in keys if k in wanted]
    if args.plan:
        plan_pictures(keys, args.jobs or os.cpu_count() or 4, args.plan)
        return
    jobs = args.jobs or jobs_for(len(keys))
    if args.preview:
        os.makedirs(args.preview, exist_ok=True)
    t0 = time.time()
    blocks = build(keys, jobs, args.preview)
    problems = []
    for b in blocks:
        print(b["line"])
        if args.only:
            # where its places are, to go and look at them
            print("  places: " + ", ".join(f"{what} ({x},{y})" for (x, y, r, what) in b["wilds"]))
            print("  camps: " + ", ".join(f"({c['x']},{c['y']})" for c in b["camps"]))
            print("  npcs: " + ", ".join(f"{n['npc']} ({n['x']},{n['y']}{', ' + n['area'] if 'area' in n else ''})" for n in b["npcs"]))
            print("  chests: " + ", ".join(f"({c['x']},{c['y']})" for c in b["chests"]))
            print("  wonders: " + ", ".join(f"{o['name']} ({o['x']},{o['y']}), {o['radius']} round" for o in b["wonders"]))
            print("  doors: " + ", ".join(f"{d['name']} pad ({d['pad']['x']},{d['pad']['y']}) arrive ({d['arrive']['x']},{d['arrive']['y']})"
                                          for d in b["doors"]))
        for n in b["notes"]:
            print(f"  note: {n}")
        problems += b["problems"]
    print(f"{len(blocks)} zones made and checked in {time.time() - t0:.0f}s" + (f", {jobs} at once" if len(blocks) > 1 else ""))
    by_key = {b["key"]: b for b in blocks}
    world = World(blocks)
    if args.only:
        for p in problems:
            print(f"  PROBLEM: {p}")
        if args.out and os.path.abspath(args.out) != os.path.join(ROOT, "worlds"):
            # what a zone's map shows of the zones beside it is the sea, for any this run didn't make
            for b in blocks:
                write(os.path.join(args.out, "realm", f"{b['key']}.json"), zone_json(b, world))
        sys.exit(1 if problems else 0)
    # (the world's picture, like the file it once had, is drawn with its least cell at nought)
    spawns = [(x - X0, y - Y0) for s in REGIONS for (x, y) in by_key[s["key"]]["spawns"]]
    problems += empty_cells_at_sea(world)
    hubs = [s for s in REGIONS if s.get("hub")]
    if len(hubs) != 1:
        problems.append(f"{len(hubs)} hubs: there must be one, where everyone arrives")
    W, H = X1 - X0, Y1 - Y0
    walk = world.open_cells()
    print(f"the world: {W}x{H}, {walk} open cells ({100.0 * walk / (W * H):.0f}%), "
          f"{len(REGIONS)} regions, {len(spawns)} spawns")
    for p in problems:
        print(f"  PROBLEM: {p}")
    if args.preview:
        # (a pixel to SCALE cells: a pixel a cell of a world four times as wide is 126 megapixels)
        preview(world.box(X0, Y0, X1, Y1, step=SCALE), [(x // SCALE, y // SCALE) for (x, y) in spawns],
                os.path.join(args.preview, "the_realm.png"))
    if problems:
        sys.exit(1)
    if os.environ.get("REALM_TIMES"):
        print(f"the run's own process held {peak_mb():.0f}MB at its most", file=sys.stderr)
    if not args.check:
        out = args.out or os.path.join(ROOT, "worlds")
        for s in REGIONS:
            write(os.path.join(out, "realm", f"{s['key']}.json"), zone_json(by_key[s["key"]], world))


if __name__ == "__main__":
    main()
