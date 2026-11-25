#!/usr/bin/env python3
"""Generate the MMO's world, The Realm (worlds/the_realm.json): one world of nine regions, each
the ground of a theme of characters in a block of wilderness of its own, walled off from the next
but at its gatehouses; and the same world cut into its nine zones (worlds/realm/<zone>.json), which
are what is played.

    python3 scripts/generate_realm.py                    # writes worlds/the_realm.json and worlds/realm/
    python3 scripts/generate_realm.py --check            # only checks them, writes nothing
    python3 scripts/generate_realm.py --preview /tmp/realm   # also a picture of each, and its audit's
    python3 scripts/generate_realm.py --out /tmp/w       # writes them under /tmp/w instead
    python3 scripts/generate_realm.py --only citadel,dunes --preview /tmp/realm --out /tmp/w
                                                         # only these zones, to look at while working
                                                         # on them: each exactly as the whole run makes it

No dependencies; --preview needs Pillow. The nine blocks are made side by side, a process each
(--jobs), since nothing in one depends on another: about a minute on an idle machine.

The world is 1500 cells square, the regions on a three-by-three grid of blocks 480 cells across:

    The Tundra (snow)          The Wildwood (sky)       The Archipelago (sea)
    The Necropolis (night)     The Citadel (the hub)    The Colony (space)
    The Cinderlands (volcano)  The Dunes (desert)       The Acropolis (sky)

  * A region stands in the middle of its block, a disc a little over two hundred cells across. Six
    are the big maps' own arenas, made by scripts/generate_maps.py's generators and cut out of them
    with a rim of their own border; the Colony is the_colony.json's deck, floating in its own pit of
    open space; the Citadel (a walled town, the hub) and the Acropolis (a temple city) are made for
    the world, in scripts/realm_places.py.
  * Round it are its wilds, 120 to 130 cells deep to its borders and far more toward the corners of
    its block: the biome of its region (BIOMES), in five lands (LANDS, LAYOUT: open country and
    close, wet ground and dry, something worked or ruined), each with its own ground, woods, small
    things (ponds, outcrops, rings of stones) and plots (fields, paddocks, plots of graves), a river
    through them (RIVERS), and places to find and to fight over (realm_places.WILDS: farmsteads
    and hamlets, camps, lakes, stone circles, groves, ruined forts, an oasis), fifteen and more a zone.
  * A region is entered by its gates, a way nine cells wide through its rim facing each neighbour on
    the grid, and a road seven wide winds from each to the gatehouse on the border it faces. A trail
    five wide rings the region out in its wilds, crossing every road, a spur off it toward each
    corner of the block.
  * A border runs along every line between two blocks, from the sea to the sea: each block's half
    of it a range five to twenty cells deep of what closes its land in (a land's `wall`), every tile
    of it stopping a shot. **Round a gate the range is 64 to 72 cells deep, and the road goes through
    it by a long pass that winds** (PASS, hall_half), a paved court before the gate. Where the road
    crosses the line is a gatehouse: the way through, paved with the gate's own floor (runes in
    lines of light), and a tower either side of each mouth (pale stone, red banners).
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
it; `Block.place_camps`, design/mmo.md, *Mobs*), where its quest giver stands (`npcs`: who, by
the name the game knows them by, and the cell; `Block.place_npcs`, design/mmo.md, *Quests*), and
the spots its chest of gold may stand at, one chest at a time (`chests`: cells deep in its wilds,
far from every way and camp; `Block.place_chests`, design/mmo.md, *The chest*).

Checked before writing, as WorldMapsTest's rules check the lobby maps: every spawn point on open
ground with open ground all round it, all open ground one region, and room to walk and to fight
everywhere (scripts/map_audit.py: no gap or path under three cells wide, nothing of any size
reached only by a way under five); and each zone besides: its gates on open ground, its border
unbroken but at them, walked and shot, and every gate paired (map_audit.gate_problems, pair_problems).
"""

import argparse
import bisect
import json
import math
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import generate_maps as gm  # noqa: E402
import map_audit  # noqa: E402
import realm_places as places  # noqa: E402
from generate_maps import (  # noqa: E402
    h01,
    GRASS, WATER, SAND, STONE, WALL, TREE, PATH, DEEP, SNOW, ICE, FLOWERS, DIRT, COBBLE, CLIFF,
    RUINS, BUSH, ROCK, MUSHROOM, PALM, PINE, SNOWMAN, PLANKS, LAVA, MOUNTAIN, ASH, CINDER,
    CHARRED_TREE, MAGMA_ROCK, DEAD_GRASS, TOMBSTONE, DEAD_TREE, LANTERN, DUNE, CACTUS, MESA, BONES,
    CYPRESS, CORAL, CRYPT, BASALT, GATE_FLOOR, GATEHOUSE, CASTLE, BANNER, LAMP)
from map_audit import WALKABLE, POOLS  # noqa: E402
from realm_places import (  # noqa: E402
    FENCE, METAL, MARSH, CRYSTAL, MOSS, THORNS, GRAVEL,
    TALL_GRASS, LEAF_LITTER, SNOW_DRIFT, CRACKED_ICE, SHELLS, RIPPLES, SCORIA, RUBBLE, CRACKED_EARTH,
    WHEAT, FURROWS, REEDS, STUMP, SCARECROW, SIGNPOST, BRAZIER, PYLON, URN, CAMPFIRE, STANDING_STONE,
    ICE_BLOCK, OBSIDIAN, OBELISK, STATUE, CRATES, HAYSTACK, COLUMN, MARBLE, TENT, WELL)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

CIRCUIT, VOID, TOXIC, PLASMA = 16, 17, 18, 19

BLOCK = 480                    # a region's block of the grid
MARGIN = 30                    # the sea round the three-by-three blocks
SIZE = 3 * BLOCK + 2 * MARGIN  # 1500
ROAD_HALF = 3                  # a road is seven cells wide
TRAIL_HALF = 2                 # a trail five
CLEAR_OF_ROADS = 9             # nothing grows within this of a road's middle
CLEAR_OF_TRAILS = 6            # nor this close to a trail's
CLEAR_OF_REGIONS = 10          # nor this close to a region's rim
TRAIL_AT = 166                 # a region's trail rings it about this far from its middle: TRAIL_DIP nearer where a road
TRAIL_DIP = 13                 # crosses it (a pass's mouth is not far beyond) and as much further toward the corners,
TRAIL_SWAY = 4                 # and wandering this much besides
SPUR_TO = (264, 282)           # a spur off the trail runs out this far from the middle: to a corner between two borders, to one by the sea
WILDS = 22                     # places to find in a zone's wilds, at most
STAMPS_THICK = 2.4             # ...and are tried this many times as often as a land's chances say (most find no room)
STAMP_STEP = 14                # the small things of a land stand on a grid this far apart, each a little off it
PLOT_STEP = 23                 # a worked land's plots on one this far apart: a plot and the lane beside it
LAND_WARP = 22                 # the line between two lands wanders this far
LAND_EDGE = 14                 # ...and within this of it the two lie in patches across one another

# The zones: the world cut on the lines between its blocks, each a map of its own (worlds/realm/)
LINES = (MARGIN + BLOCK, MARGIN + 2 * BLOCK)   # 510 and 990: where one block ends and the next begins, each way
BAND = 5                       # a zone's half of a border is this deep from the line at the least: it wanders BAND_WANDER either way
BAND_WANDER = 2
RANGE = 16                     # ...and this much deeper where the range it is stands thick
CLEAR_OF_BORDERS = 6           # nothing grows this close to a border's face
GATE_BAND = 6                  # a zone's half of the way through a gatehouse, straight
TOWER = 3                      # a gatehouse's towers, either side of the way through: this many cells across
TOWER_OUT = 3                  # ...standing this far into the zone out of the gate's floor
TOWER_IN = 1                   # ...and this far back along it
GATE_STRAIGHT = 14             # a road runs straight this far either side of the line it crosses
ARRIVE = 5                     # an arrival through a gate stands this far in from the gate's floor
PASS = (64, 72)                # the pass a road goes to its gate by: this deep each side of the line (by the gate)
PASS_FLAT = 32                 # the range it cuts through is as deep as the pass this far either side of the gate...
PASS_SLOPE = 50                # ...and falls away to the border's own depth over this much more
FORECOURT = 30                 # the last of a pass, before its gate, is a court: wider, paved, hung with banners
PASS_BENDS = (15, 19)          # a pass winds this far either side of its gate (by the gate, and its side of the line),
PASS_TURN = (44, 52)           # a bend and the next this far apart: so it is half as long again as it is deep, and the
                               # gate is seen only from the last of it
APRON = 40                     # a zone's map shows this much of the zones beside it past each line: to look at, not to stand on
NPC_REACH = 30                 # a zone's quest giver stands this near the middle of its region, at the most
CAMPS = 40                     # camps of mobs in a zone's wilds, at most
CAMPS_FEWEST = 16              # ...and fewer than this finding room in one is a fault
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
CHESTS = 12                    # spots a zone's chest of gold may stand at, at most (map_audit.CHESTS_FEWEST at the least)
CHEST_STEP = 6                 # ...looked for on a grid this far apart, each a little off its point
CHEST_FROM_WAYS = 32           # a spot is this far from every cell of a road or a trail, as the crow flies: further than a
                               # camp is, and out of sight of anyone walking one (a screen shows some twenty cells each way)
CHEST_FROM_REGION = 45         # ...and this far out from its region's rim, as a camp is (its guards are a camp)

# Where a block's wilds turn into the next block's: from this far off the line between them (the
# client's light turns with them over the same distance: Gate.BlendCells in Gate.scala), the front
# wandering BLEND_WARP either way
BLEND = 110
BLEND_WARP = 18


def centre_of(col, row):
    return (MARGIN + BLOCK * col + BLOCK // 2, MARGIN + BLOCK * row + BLOCK // 2)


def span(i):
    """The cells of the world a column (or a row) of blocks has as a zone: its block, and the sea
    beside it at the world's edge."""
    return (0 if i == 0 else LINES[i - 1], SIZE if i == 2 else LINES[i])


def block_at(x, y):
    """The column and row of the block (x, y) is in."""
    return (0 if x < LINES[0] else 1 if x < LINES[1] else 2, 0 if y < LINES[0] else 1 if y < LINES[1] else 2)


def to_line(x, y):
    """How far (x, y) is from the nearest line between blocks, either way."""
    return min(min(abs(x + 0.5 - L), abs(y + 0.5 - L)) for L in LINES)


# ---------------------------------------------------------------------------
# Smooth noise over the world, its lattice worked out once for the part a block needs
# ---------------------------------------------------------------------------

class Noise:
    """Value noise in [0, 1) at (x, y), smooth between lattice points `scale` cells apart, as
    generate_maps.noise is. The lattice is the world's (a point's value depends only on where it
    is), drawn once for the cells from (x0, y0) to (x1, y1), so every block reads the same noise
    where two of them meet."""

    def __init__(self, scale, salt, x0=0, y0=0, x1=SIZE, y1=SIZE):
        self.scale = scale
        self.i0, self.j0 = int(x0 // scale), int(y0 // scale)
        ni, nj = int(x1 / scale) + 3 - self.i0, int(y1 / scale) + 3 - self.j0
        self.lat = [[h01(self.i0 + i, self.j0 + j, salt) for i in range(ni)] for j in range(nj)]

    def at(self, x, y):
        fx, fy = x / self.scale, y / self.scale
        ix, iy = int(fx), int(fy)
        tx, ty = fx - ix, fy - iy
        tx, ty = tx * tx * (3 - 2 * tx), ty * ty * (3 - 2 * ty)
        ix -= self.i0
        r0, r1 = self.lat[iy - self.j0], self.lat[iy - self.j0 + 1]
        return (r0[ix] * (1 - tx) + r0[ix + 1] * tx) * (1 - ty) + (r1[ix] * (1 - tx) + r1[ix + 1] * tx) * ty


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
        box = (max(0, x0 - 12), max(0, y0 - 12), min(SIZE, x1 + 12), min(SIZE, y1 + 12))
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
        px = min(SIZE - 1.0, max(0.0, x + (self.wx.at(x, y) - 0.5) * 2 * self.warp))
        py = min(SIZE - 1.0, max(0.0, y + (self.wy.at(x, y) - 0.5) * 2 * self.warp))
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
        self.grid = [[int(t) for t in row.split()] for row in
                     next(layer for layer in w["layers"] if layer["type"] == "grid")["data"]]
        self.c = w["width"] // 2
        self.radius = 104
        self.spawns = [(p["x"], p["y"]) for p in w["spawnPoints"]]
        self.faults = []


# make: what makes it; R: the radius of its ground and rim: how much of its border is kept round
# that (its disc is the two together); sky: the background it is graded by; gate: what its gates
# are made of (a tile, or one for each tile of the rim it passes through, None for any other);
# npc: who gives the zone's quest (common/model NpcDef's key), standing by the middle of the region;
# half: half its gates' width; biome: the wilderness round it; mob: what lives in the camps of its
# wilds, by the name the game knows it by (common/model/roster/Mobs.scala), and how many to a camp:
# three or fewer of the ones that lumber, four or five of the ones that run
REGIONS = [
    dict(key="tundra", make=gm.tundra, col=0, row=0, R=100, rim=8, sky="snow", gate=SNOW, half=4, biome="snow", mob=("Yeti", 3), npc="bjorn"),
    dict(key="wildwood", make=gm.wildwood, col=1, row=0, R=100, rim=8, sky="sky", gate=PATH, half=4, biome="meadow", mob=("WildBoar", 4), npc="rowan"),
    dict(key="archipelago", make=gm.archipelago, col=2, row=0, R=100, rim=8, sky="sea", gate=PLANKS, half=3, biome="beach", mob=("ReefCrab", 3), npc="marlo"),
    dict(key="necropolis", make=gm.necropolis, col=0, row=1, R=100, rim=8, sky="night", gate=COBBLE, half=4, biome="grave", mob=("Shambler", 3), npc="mort"),
    dict(key="citadel", make=places.citadel, col=1, row=1, R=places.CITADEL_R, rim=8, sky="sky",
         gate={WATER: PLANKS, None: COBBLE}, half=4, biome="farm", hub=True, mob=("GiantRat", 5), npc="aldric"),
    dict(key="colony", make=Colony, col=2, row=1, R=104, rim=10, sky="space", gate=CIRCUIT, half=3, biome="badlands", mob=("ScrapDrone", 4), npc="kessa"),
    dict(key="cinderlands", make=gm.cinderlands, col=0, row=2, R=100, rim=8, sky="volcano", gate=ASH, half=4, biome="ash", mob=("MagmaBrute", 3), npc="varga"),
    dict(key="dunes", make=gm.dunes, col=1, row=2, R=100, rim=8, sky="desert", gate=STONE, half=4, biome="desert", mob=("Jackal", 5), npc="zahir"),
    dict(key="acropolis", make=places.acropolis, col=2, row=2, R=places.ACROPOLIS_R, rim=8, sky="sky", gate=STONE,
         half=4, biome="olive", mob=("MarbleColossus", 2), npc="thalia"),
]
BY_KEY = {spec["key"]: spec for spec in REGIONS}
BY_CELL = {(spec["col"], spec["row"]): spec for spec in REGIONS}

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
        "downs": land("meadow", "the downs", patches=((TALL_GRASS, 14, 0.26), (FLOWERS, 9, 0.24)), woods=0.05,
                      loose=((ROCK, 0.003), (BUSH, 0.003), (STANDING_STONE, 0.001)),
                      stamps=((0.10, lambda s: P.ringlet(s, STANDING_STONE)), (0.10, lambda s: P.pond(s, WATER, None, REEDS)),
                              (0.08, lambda s: P.copse(s, BUSH, TREE, 2.0, 3.2)))),
        "oldwood": land("meadow", "the old wood", patches=((LEAF_LITTER, 10, 0.46), (MOSS, 7, 0.20)), woods=0.30, grain=16,
                        loose=((MUSHROOM, 0.004), (STUMP, 0.004), (ROCK, 0.002), (BUSH, 0.003)),
                        stamps=((0.12, lambda s: P.ringlet(s, MUSHROOM)), (0.10, lambda s: P.cluster(s, (STUMP,), 2)),
                                (0.06, lambda s: P.outcrop(s, CLIFF, 1.6, 2.6)))),
        "mire": land("meadow", "the mire", patches=((TALL_GRASS, 6, 0.20), (MARSH, 9, 0.42)), clump=(BUSH, THORNS), woods=0.08,
                     grain=8, loose=((REEDS, 0.006), (THORNS, 0.003), (ROCK, 0.002), (STUMP, 0.002)),
                     stamps=((0.42, lambda s: P.pond(s, WATER, None, REEDS, 2.0, 5.0, 0.45)),
                             (0.08, lambda s: P.copse(s, THORNS, BUSH, 2.0, 3.0)))),
        "glades": land("meadow", "the glades", patches=((MOSS, 10, 0.35), (FLOWERS, 5, 0.12)), clump=(TREE, MUSHROOM), woods=0.14,
                       grain=9, loose=((MUSHROOM, 0.008), (BUSH, 0.002), (ROCK, 0.002)),
                       stamps=((0.20, lambda s: P.ringlet(s, MUSHROOM, None, 3, 5)), (0.10, lambda s: P.copse(s, MUSHROOM, BUSH, 2.0, 3.0)),
                               (0.06, lambda s: P.ringlet(s, STANDING_STONE, MUSHROOM, 3, 4)))),
        "lakes": land("meadow", "the lakes", patches=((TALL_GRASS, 12, 0.22), (FLOWERS, 6, 0.08), (SAND, 6, 0.05)), woods=0.08,
                      loose=((ROCK, 0.003), (BUSH, 0.004), (REEDS, 0.002)),
                      stamps=((0.38, lambda s: P.pond(s, WATER, SAND, REEDS, 3.0, 7.0, 0.3)),
                              (0.08, lambda s: P.copse(s, TREE, BUSH, 2.4, 3.6)))),
    },
    "farm": {
        "fields": land("farm", "the fields", patches=((TALL_GRASS, 11, 0.15), (FLOWERS, 7, 0.06)), woods=0.03,
                       loose=((BUSH, 0.002), (ROCK, 0.002)),
                       stamps=((0.08, lambda s: P.cluster(s, (HAYSTACK,))), (0.05, lambda s: P.pond(s, WATER, None, REEDS, 2.0, 3.0)),
                               (0.05, lambda s: P.copse(s, TREE, BUSH, 2.0, 2.8))),
                       plots=(0.92, ((4, P.wheatfield), (3, P.ploughland), (2, P.paddock), (1, lambda s, w, h: P.hedged(s, w, h, FLOWERS))))),
        "orchards": land("farm", "the orchards", patches=((TALL_GRASS, 9, 0.20), (FLOWERS, 8, 0.15)), woods=0.04,
                         loose=((BUSH, 0.003), (STUMP, 0.002)),
                         stamps=((0.08, lambda s: P.cluster(s, (CRATES, CRATES, HAYSTACK))), (0.06, lambda s: P.copse(s, TREE, BUSH, 2.0, 3.0))),
                         plots=(0.85, ((4, lambda s, w, h: P.orchard_plot(s, w, h, TREE, None, BUSH)), (2, lambda s, w, h: P.vineyard(s, w, h, BUSH)),
                                       (1, P.paddock), (1, lambda s, w, h: P.hedged(s, w, h, FLOWERS))))),
        "pasture": land("farm", "the pastures", patches=((TALL_GRASS, 13, 0.42), (FLOWERS, 6, 0.12), (DIRT, 5, 0.04)), woods=0.04,
                        loose=((BUSH, 0.004), (ROCK, 0.003), (TREE, 0.002)),
                        stamps=((0.10, lambda s: P.pond(s, WATER, DIRT, REEDS, 2.2, 3.6)), (0.10, lambda s: P.cluster(s, (HAYSTACK,))),
                                (0.06, lambda s: P.copse(s, TREE, BUSH, 2.2, 3.2))),
                        plots=(0.32, ((1, P.paddock),))),
        "woodlot": land("farm", "the woodlots", patches=((LEAF_LITTER, 10, 0.42), (MOSS, 6, 0.08)), woods=0.26, grain=14,
                        loose=((STUMP, 0.006), (MUSHROOM, 0.002), (BUSH, 0.003)),
                        stamps=((0.12, lambda s: P.cluster(s, (STUMP, STUMP, CRATES))), (0.06, lambda s: P.ringlet(s, MUSHROOM)))),
        "heath": land("farm", "the heath", patches=((DIRT, 9, 0.14), (FLOWERS, 10, 0.22), (MOSS, 7, 0.10)), woods=0.07,
                      loose=((ROCK, 0.005), (BUSH, 0.005), (STANDING_STONE, 0.001)),
                      stamps=((0.10, lambda s: P.ringlet(s, STANDING_STONE)), (0.10, lambda s: P.pond(s, WATER, None, REEDS, 2.2, 4.0)),
                              (0.08, lambda s: P.outcrop(s, CLIFF, 1.6, 2.8)))),
    },
    "snow": {
        "taiga": land("snow", "the taiga", patches=((SNOW_DRIFT, 10, 0.30),), woods=0.30, grain=15,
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
        "jungle": land("beach", "the jungle", ground=GRASS, patches=((TALL_GRASS, 9, 0.35), (LEAF_LITTER, 8, 0.20), (SAND, 7, 0.07)),
                       woods=0.30, grain=14, loose=((BUSH, 0.006), (PALM, 0.004), (MUSHROOM, 0.002)),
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
        "deadwood": land("grave", "the dead wood", patches=((RUBBLE, 9, 0.36), (DIRT, 6, 0.08)), woods=0.26, grain=14,
                         loose=((DEAD_TREE, 0.004), (STUMP, 0.004), (THORNS, 0.003), (ROCK, 0.002)),
                         stamps=((0.08, lambda s: P.cluster(s, (TOMBSTONE, TOMBSTONE, LANTERN))), (0.08, lambda s: P.copse(s, THORNS, DEAD_TREE, 2.0, 3.0)))),
        "barrows": land("grave", "the burial fields", patches=((RUBBLE, 8, 0.20), (DIRT, 7, 0.12)), clump=(CYPRESS, CYPRESS), woods=0.04,
                        loose=((TOMBSTONE, 0.004), (ROCK, 0.002)),
                        plots=(0.60, ((4, P.graveplot), (1, lambda s, w, h: P.colonnade(s, w, h, STATUE, RUINS, COBBLE, LANTERN)))),
                        stamps=((0.10, lambda s: P.outcrop(s, CRYPT, 1.4, 2.4, LANTERN)),)),
        "fen": land("grave", "the fen", patches=((DIRT, 6, 0.10), (MARSH, 9, 0.42)), clump=(THORNS, DEAD_TREE), woods=0.09, grain=8,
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
        "scrub": land("badlands", "the scrub", patches=((CRACKED_EARTH, 8, 0.15), (GRASS, 9, 0.30), (TALL_GRASS, 6, 0.12)),
                      clump=(BUSH, TREE), woods=0.10, loose=((BUSH, 0.008), (ROCK, 0.004)),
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
        "burnt": land("ash", "the burnt forest", patches=((SCORIA, 8, 0.20), (ASH, 9, 0.30)), woods=0.28, grain=13,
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
        "oases": land("desert", "the oases", patches=((SAND, 8, 0.20), (GRASS, 9, 0.18), (TALL_GRASS, 6, 0.08)), clump=(PALM, BUSH), woods=0.09,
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
        "groves": land("olive", "the olive groves", patches=((TALL_GRASS, 10, 0.20), (DIRT, 6, 0.06)), woods=0.04,
                       loose=((BUSH, 0.003), (ROCK, 0.002)),
                       plots=(0.72, ((4, lambda s, w, h: P.orchard_plot(s, w, h, TREE, None, BUSH)), (3, lambda s, w, h: P.vineyard(s, w, h, BUSH)),
                                     (1, lambda s, w, h: P.hedged(s, w, h, FLOWERS, CYPRESS))))),
        "hills": land("olive", "the cypress hills", patches=((GRAVEL, 8, 0.12), (FLOWERS, 8, 0.12)), woods=0.20, grain=11,
                      loose=((ROCK, 0.004), (CYPRESS, 0.004)),
                      stamps=((0.14, lambda s: P.outcrop(s, CLIFF, 1.8, 3.2)),)),
        "meadows": land("olive", "the meadows", patches=((TALL_GRASS, 13, 0.25), (FLOWERS, 10, 0.36)), woods=0.04,
                        loose=((BUSH, 0.004), (ROCK, 0.002)),
                        stamps=((0.10, lambda s: P.pond(s, WATER, None, REEDS, 2.2, 4.2)), (0.05, lambda s: P.ringlet(s, COLUMN, STATUE, 3, 4)))),
        "ruins": land("olive", "the fallen temples", patches=((GRAVEL, 8, 0.15), (STONE, 6, 0.10)), woods=0.05,
                      loose=((RUINS, 0.005), (COLUMN, 0.002), (URN, 0.003)),
                      plots=(0.36, ((1, P.colonnade),)),
                      stamps=((0.18, lambda s: P.wallbit(s, MARBLE, 3, 5, URN)),)),
        "terraces": land("olive", "the terraces", patches=((DIRT, 8, 0.15), (MOSS, 7, 0.12)), clump=(CLIFF, CLIFF), woods=0.12, grain=8,
                         loose=((BUSH, 0.006), (CYPRESS, 0.003), (ROCK, 0.003)),
                         stamps=((0.12, lambda s: P.wallbit(s, CLIFF, 4, 7)),),
                         plots=(0.28, ((1, lambda s, w, h: P.vineyard(s, w, h, BUSH)),))),
    },
}

# Where each zone's lands lie: the eight round its region (east, then on round by the south: the
# way an angle turns on the map), and the four out in the corners of its block (south-east,
# south-west, north-west, north-east)
LAYOUT = {
    "wildwood": (("downs", "glades", "oldwood", "lakes", "oldwood", "mire", "downs", "lakes"), ("oldwood", "mire", "glades", "downs")),
    "citadel": (("heath", "fields", "pasture", "orchards", "woodlot", "fields", "orchards", "pasture"), ("woodlot", "heath", "pasture", "fields")),
    "tundra": (("taiga", "springs", "crags", "snowfield", "icefield", "snowfield", "icefield", "taiga"), ("crags", "taiga", "icefield", "crags")),
    "archipelago": (("strand", "tideflats", "jungle", "grassdunes", "jungle", "coves", "strand", "tideflats"), ("strand", "jungle", "grassdunes", "coves")),
    "necropolis": (("barrows", "cypresses", "deadwood", "fen", "ruins", "fen", "deadwood", "barrows"), ("ruins", "deadwood", "cypresses", "fen")),
    "colony": (("salvage", "dustplain", "canyons", "scrub", "scrub", "canyons", "dustplain", "crystals"), ("crystals", "canyons", "salvage", "dustplain")),
    "cinderlands": (("burnt", "lavafield", "ashdunes", "basalt", "lavafield", "burnt", "ashdunes", "basalt"), ("glass", "ashdunes", "basalt", "lavafield")),
    "dunes": (("ruinfield", "sandsea", "oases", "mesas", "boneyard", "sandsea", "oases", "mesas"), ("boneyard", "sandsea", "mesas", "ruinfield")),
    "acropolis": (("meadows", "groves", "hills", "ruins", "groves", "terraces", "meadows", "hills"), ("ruins", "terraces", "hills", "groves")),
}

# Each zone's river: where it runs, as (the angle from the middle of its region, how far out)
# points it winds through (east is 0 and south 90; a distance under a hundred is from the region's
# rim), from where it rises under a border's range, round one side of the region inside the trail
# (which is where it crosses a road, by a bridge) and out to the sea; what it is, the bank beside
# it, and what bridges it (nothing, where it is walked across: ice, a dry bed). The Citadel's runs
# in to its moat and out of it again.
RIVERS = {
    "tundra": [dict(way=((45, 312), (55, 226), (72, 34), (90, 26), (112, 32), (130, 200), (148, 300)), tile=ICE, walked=True)],
    "wildwood": [dict(way=((135, 312), (143, 224), (158, 34), (180, 26), (205, 32), (228, 205), (250, 282)), tile=WATER, reeds=True)],
    "archipelago": [dict(way=((135, 312), (125, 222), (108, 34), (90, 26), (68, 32), (52, 210), (36, 320)), tile=WATER, reeds=True)],
    "necropolis": [dict(way=((315, 312), (305, 222), (290, 34), (270, 26), (250, 32), (232, 200), (205, 294)), tile=WATER, bank=DIRT, reeds=True)],
    "citadel": [dict(way=((228, 312), (222, 236), (229, 172), (225, 122)), tile=WATER, reeds=True),
                dict(way=((45, 122), (41, 172), (50, 236), (43, 312)), tile=WATER, reeds=True)],
    "colony": [dict(way=((225, 312), (236, 222), (252, 30), (270, 22), (292, 28), (308, 212), (326, 320)), tile=SAND, walked=True, bridge=None)],
    "cinderlands": [dict(way=((315, 312), (326, 222), (342, 34), (0, 26), (20, 32), (38, 205), (62, 296)), tile=LAVA, bank=ASH)],
    "dunes": [dict(way=((225, 312), (212, 222), (196, 34), (180, 26), (160, 32), (143, 205), (118, 296)), tile=CRACKED_EARTH, walked=True, bridge=None)],
    "acropolis": [dict(way=((225, 312), (238, 222), (254, 30), (270, 22), (290, 28), (306, 210), (328, 314)), tile=WATER, reeds=True)],
}

# The spurs off each zone's trail: the angle each runs out at, toward a corner of its block and
# aside from where the river runs
SPURS = {
    "tundra": (33, 118, 225, 315),
    "wildwood": (45, 122, 214, 315),
    "archipelago": (148, 66, 225, 315),
    "necropolis": (328, 246, 135, 45),
    "citadel": (135, 315, 62, 242),
    "colony": (212, 296, 45, 135),
    "cinderlands": (302, 26, 135, 225),
    "dunes": (238, 155, 45, 315),
    "acropolis": (212, 294, 45, 135),
}


# ---------------------------------------------------------------------------
# The plan: where everything in the world goes, worked out from the table alone
# ---------------------------------------------------------------------------

def curve(pa, pb, u, sway=0.0, turns=1.0, phase=0.0):
    """A cubic curve from pa to pb that leaves pa going `u` and comes into pb going `u`, a point
    every half cell, swaying `sway` cells either side of it on the way (none at its ends, where it
    still runs the way `u`)."""
    ux, uy = u
    along = abs((pb[0] - pa[0]) * ux + (pb[1] - pa[1]) * uy)
    p1 = (pa[0] + ux * along / 3, pa[1] + uy * along / 3)
    p2 = (pb[0] - ux * along / 3, pb[1] - uy * along / 3)
    steps = max(1, int(math.hypot(pb[0] - pa[0], pb[1] - pa[1]) * 2))
    pts = []
    for i in range(steps + 1):
        t = i / steps
        v = 1 - t
        x = v ** 3 * pa[0] + 3 * v * v * t * p1[0] + 3 * v * t * t * p2[0] + t ** 3 * pb[0]
        y = v ** 3 * pa[1] + 3 * v * v * t * p1[1] + 3 * v * t * t * p2[1] + t ** 3 * pb[1]
        w = sway * math.sin(math.pi * t) ** 2 * math.sin(2 * math.pi * turns * t + phase)
        pts.append((x - uy * w, y + ux * w))
    return pts


def straight(pa, pb):
    steps = max(1, int(math.hypot(pb[0] - pa[0], pb[1] - pa[1]) * 2))
    return [(pa[0] + (pb[0] - pa[0]) * i / steps, pa[1] + (pb[1] - pa[1]) * i / steps) for i in range(steps + 1)]


class Plan:
    """Where the regions stand, where each road leaves one, where it crosses the line into the next
    block (a gatehouse, at the end of a pass) and how it winds between, each region's trail and the
    spurs off it, where each zone's lands lie, and where its river runs. All of it follows from
    the tables above and a few hashes, so every block's process draws the same plan."""

    def __init__(self):
        self.centre = {s["key"]: centre_of(s["col"], s["row"]) for s in REGIONS}
        self.disc = {s["key"]: s["R"] + s["rim"] for s in REGIONS}
        self.exits = {}        # (key, ux, uy) -> where the road from that gate starts, just past its end
        for s in REGIONS:
            cx, cy = self.centre[s["key"]]
            for (ux, uy) in self.directions(s):
                d = self.disc[s["key"]] + 3
                self.exits[(s["key"], ux, uy)] = (cx + ux * d, cy + uy * d)
        self.crossings = []    # where each road crosses the line between its two blocks: a gatehouse
        self.roads = []        # each road's points, a point every half cell
        done = set()
        for s in REGIONS:
            for (ux, uy) in self.directions(s):
                o = BY_CELL[(s["col"] + ux, s["row"] + uy)]
                pair = tuple(sorted((s["key"], o["key"])))
                if pair in done:
                    continue
                done.add(pair)
                n = len(done)
                p0, p3 = self.exits[(s["key"], ux, uy)], self.exits[(o["key"], -ux, -uy)]
                # the line between the two blocks, which runs across the road's way
                line = LINES[min(s["col"], o["col"])] if ux else LINES[min(s["row"], o["row"])]
                reach0 = abs((line - 0.5) - (p0[0] if ux else p0[1])) - GATE_STRAIGHT
                reach3 = abs((line - 0.5) - (p3[0] if ux else p3[1])) - GATE_STRAIGHT
                # where on the line: aside from the middle of the two gates, the same each run, no
                # further than the shorter curve can turn to
                swing = (h01(n, 7, 331) - 0.5) * 0.8 * min(reach0, reach3)
                at = int(round(((p0[1] + p3[1]) / 2 if ux else (p0[0] + p3[0]) / 2) + swing))
                cross = (line - 0.5, at) if ux else (at, line - 0.5)
                a = (cross[0] - ux * GATE_STRAIGHT, cross[1] - uy * GATE_STRAIGHT)
                b = (cross[0] + ux * GATE_STRAIGHT, cross[1] + uy * GATE_STRAIGHT)
                pts = curve(p0, a, (ux, uy), 7 + 6 * h01(n, 1, 337), 1.0 + h01(n, 2, 337), 6.28 * h01(n, 3, 337)) + \
                    straight(a, b) + \
                    curve(b, p3, (ux, uy), 7 + 6 * h01(n, 4, 337), 1.0 + h01(n, 5, 337), 6.28 * h01(n, 6, 337))
                low, high = (s, o) if ux + uy > 0 else (o, s)
                # the pass it goes through, this deep either side of the line: there the road winds
                # from side to side (none at the gate, where it runs straight, nor at the pass's mouth)
                length = PASS[0] + int(h01(n, 8, 331) * (PASS[1] - PASS[0] + 1))
                bent = []
                for (x, y) in pts:
                    across = (x if ux else y) - (line - 0.5)
                    d = abs(across)
                    if GATE_STRAIGHT < d < length:
                        side = 1 if across > 0 else 0
                        u = (d - GATE_STRAIGHT) / (length - GATE_STRAIGHT)
                        amp = PASS_BENDS[0] + h01(n, 10 + side, 331) * (PASS_BENDS[1] - PASS_BENDS[0])
                        turn = PASS_TURN[0] + h01(n, 12 + side, 331) * (PASS_TURN[1] - PASS_TURN[0])
                        way = 1 if h01(n, 14 + side, 331) < 0.5 else -1
                        w = way * amp * math.sin(math.pi * u) ** 0.6 * math.sin(2 * math.pi * (d - GATE_STRAIGHT) / turn)
                        x, y = (x, y + w) if ux else (x + w, y)
                    bent.append((x, y))
                pts = bent
                self.roads.append(pts)
                self.crossings.append(dict(axis="x" if ux else "y", line=line, at=at, low=low["key"], high=high["key"],
                                           length=length, n=n))
        # the trails: a ring round each region out in its wilds, never quite a circle, and the spurs
        # off it, each out toward a corner of the block
        self.trails, self.spurs, self._trail = {}, {}, {}
        for k, s in enumerate(REGIONS):
            key = s["key"]
            cx, cy = self.centre[key]
            self._trail[key] = [6.28 * h01(k, j, 347) for j in range(3)]
            steps = int(2 * math.pi * TRAIL_AT * 2)
            pts = []
            for i in range(steps + 1):
                a = 2 * math.pi * i / steps
                r = self.trail_r(key, a)
                pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
            self.trails[key] = pts
            self.spurs[key] = []
            for j, deg in enumerate(SPURS[key]):
                a = math.radians(deg)
                r0 = self.trail_r(key, a)
                r1 = SPUR_TO[1] if self.sea_beyond(s, math.cos(a), math.sin(a)) else SPUR_TO[0]
                ph, turns = 6.28 * h01(k, j, 349), 1.0 + h01(k, j, 351)
                n = int((r1 - r0) * 2)
                spur = []
                for i in range(n + 1):
                    t = i / n
                    r = r0 + (r1 - r0) * t
                    aa = a + 7.0 / r * math.sin(math.pi * t) * math.sin(2 * math.pi * turns * t + ph)
                    spur.append((cx + r * math.cos(aa), cy + r * math.sin(aa)))
                self.spurs[key].append(spur)
        # the lands: eight round each region and four out in the corners of its block, each where
        # the layout says, a little off its place
        self.sites = {}
        for k, s in enumerate(REGIONS):
            key = s["key"]
            cx, cy = self.centre[key]
            kit = LANDS[s["biome"]]
            ring, corners = LAYOUT[key]
            sites = []
            for j, name in enumerate(ring):
                a = math.radians(45.0 * j + (h01(k, j, 353) - 0.5) * 16)
                r = self.disc[key] + 62 + (h01(k, j, 355) - 0.5) * 20
                sites.append((cx + r * math.cos(a), cy + r * math.sin(a), kit[name]))
            for j, name in enumerate(corners):
                a = math.radians(45.0 + 90.0 * j + (h01(k, j, 357) - 0.5) * 12)
                r = 286 + (h01(k, j, 359) - 0.5) * 24
                sites.append((cx + r * math.cos(a), cy + r * math.sin(a), kit[name]))
            self.sites[key] = sites
        # the rivers
        self.rivers = {s["key"]: [self.river(k, j, s["key"], spec) for j, spec in enumerate(RIVERS.get(s["key"], ()))]
                       for k, s in enumerate(REGIONS)}

    def trail_r(self, key, a):
        """How far from the middle of its region a zone's trail is, at the angle `a`."""
        ph = self._trail[key]
        sway = TRAIL_SWAY / 10.0
        return TRAIL_AT - TRAIL_DIP * math.cos(4 * a) + \
            sway * (5 * math.sin(2 * a + ph[0]) + 3 * math.sin(3 * a + ph[1]) + 2 * math.sin(5 * a + ph[2]))

    @staticmethod
    def sea_beyond(spec, dx, dy):
        """Is the corner of its block that lies the way (dx, dy) from a region one the sea is at?"""
        return (spec["col"] == 0 and dx < 0) or (spec["col"] == 2 and dx > 0) or \
            (spec["row"] == 0 and dy < 0) or (spec["row"] == 2 and dy > 0)

    def river(self, k, j, key, spec):
        """A river's points: a smooth curve through its way's points (a Catmull-Rom spline), a
        point every half cell, winding aside from it (less where it runs between the region and
        its trail, none at its ends), each with how wide the river is there (half its width: it
        swells and narrows, and opens toward its mouth)."""
        cx, cy = self.centre[key]
        disc = self.disc[key]
        way = []
        for (deg, r) in spec["way"]:
            r = r if r >= 100 else disc + r
            way.append((cx + r * math.cos(math.radians(deg)), cy + r * math.sin(math.radians(deg))))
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
        along = [0.0]
        for i in range(1, len(line)):
            along.append(along[-1] + math.hypot(line[i][0] - line[i - 1][0], line[i][1] - line[i - 1][1]))
        total = along[-1]
        ph = [6.28 * h01(k, j * 8 + n, 361) for n in range(3)]
        pts = []
        for i, (x, y) in enumerate(line):
            (ax, ay), (bx, by) = line[max(0, i - 2)], line[min(len(line) - 1, i + 2)]
            L = math.hypot(bx - ax, by - ay) or 1.0
            nx, ny = -(by - ay) / L, (bx - ax) / L
            s = along[i]
            out = math.hypot(x - cx, y - cy) - disc
            amp = max(0.0, min(5.0, (out - 22) * 0.2)) * min(1.0, s / 24.0, (total - s) / 24.0)
            m = amp * (0.6 * math.sin(s / 9.0 + ph[0]) + 0.4 * math.sin(s / 21.0 + ph[1]))
            half = 2.3 + 0.5 * math.sin(s / 13.0 + ph[2]) + 1.2 * max(0.0, 1.0 - (total - s) / 40.0)
            pts.append((x + nx * m, y + ny * m, half, s))
        out = dict(bank=None, bridge="biome", walked=False, reeds=False)
        out.update(spec)
        out.update(pts=pts, length=total)
        return out

    @staticmethod
    def directions(spec):
        """Each way out of a region: toward each of its neighbours on the grid."""
        out = []
        for (ox, oy) in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if 0 <= spec["col"] + ox < 3 and 0 <= spec["row"] + oy < 3:
                out.append((ox, oy))
        return out

    OPPOSITE = {"east": "west", "west": "east", "north": "south", "south": "north"}

    def origin(self, key, apron=False):
        """Where a zone's own coordinates begin in the world's: its block's corner, or with its
        apron (what its map shows of the zones beside it) the corner of that."""
        spec = BY_KEY[key]
        x0, y0 = span(spec["col"])[0], span(spec["row"])[0]
        if apron:
            x0 -= APRON if spec["col"] > 0 else 0
            y0 -= APRON if spec["row"] > 0 else 0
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
            name = ("east" if low else "west") if c["axis"] == "x" else ("south" if low else "north")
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
        spec = BY_KEY[key]
        (x0, x1), (y0, y1) = span(spec["col"]), span(spec["row"])
        return (x1 - x0, y1 - y0)

    def zone_box(self, key):
        """The cells of the world a zone's map shows: its block (and the sea beside it at the
        world's edge), and APRON cells of whatever lies past each line it ends on."""
        spec = BY_KEY[key]
        (x0, x1), (y0, y1) = span(spec["col"]), span(spec["row"])
        return (x0 - (APRON if spec["col"] > 0 else 0), y0 - (APRON if spec["row"] > 0 else 0),
                x1 + (APRON if spec["col"] < 2 else 0), y1 + (APRON if spec["row"] < 2 else 0))


_plan = None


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

# what a cell is kept for: nothing, to stay open, a road, a trail (or a bridge), a river
FREE, CLEAR, ROAD, TRAIL, WATERWAY = 0, 1, 2, 3, 4


class Block:
    def __init__(self, key):
        self.key = key
        self.spec = spec = BY_KEY[key]
        self.plan = plan()
        self.biome = spec["biome"]
        (self.x0, self.x1), (self.y0, self.y1) = span(spec["col"]), span(spec["row"])
        self.w, self.h = self.x1 - self.x0, self.y1 - self.y0
        self.cx, self.cy = self.plan.centre[key]
        self.disc = self.plan.disc[key]
        w, h = self.w, self.h
        self.grid = [[DEEP] * w for _ in range(h)]
        self.fixed = [[False] * w for _ in range(h)]   # cells the wilderness leaves alone
        self.keep = [[FREE] * w for _ in range(h)]
        self.place = [[0] * w for _ in range(h)]       # which of the wilds' places a cell is, from 1 (-1: a plot or a small thing)
        self.land = [[None] * w for _ in range(h)]     # the land each cell of the wilds is
        self.hall = [[False] * w for _ in range(h)]    # the cells of the passes to its gates
        self.court = [[False] * w for _ in range(h)]   # ...and of those the forecourts before the gates, which are paved
        self.band = [[False] * w for _ in range(h)]    # the cells of its halves of its borders
        self.riv = [[0] * w for _ in range(h)]         # which river a cell is in, from 1
        self.bank = [[0] * w for _ in range(h)]        # ...or on the bank of
        self.spawns = []
        self.faults = []
        self.notes = []
        self.wilds = []        # (x, y, radius, what)
        self.claim = [[False] * w for _ in range(h)]   # the cells a place, a plot or a small thing has taken, and the room it keeps round it
        self.counts = dict(stamps=0, plots=0, bridges=0)
        self.camps = []        # where its mobs live: dict(x, y, radius, mob, count), in the block's own coordinates
        self.npcs = []         # where its people stand: dict(npc, x, y), in the block's own coordinates
        self.chests = []       # where its chest of gold may stand: dict(x, y), in the block's own coordinates
        # the lines this block ends on, each with the zone either side of it: (axis, line, low, high)
        self.borders = []
        col, row = spec["col"], spec["row"]
        for (axis, i, lo, hi) in (("x", col, (col - 1, row), (col + 1, row)), ("y", row, (col, row - 1), (col, row + 1))):
            if i > 0:
                self.borders.append((axis, LINES[i - 1], BY_CELL[lo]["key"], key))
            if i < 2:
                self.borders.append((axis, LINES[i], key, BY_CELL[hi]["key"]))
        self.box = box = (self.x0, self.y0, self.x1, self.y1)
        self.share = {"x": Share(1711, *box), "y": Share(1721, *box)}
        self.warp = Noise(40.0, 1731, *box)
        self.crags = Noise(7.0, 1611, *box)
        self.lwx, self.lwy = Noise(45.0, 1741, *box), Noise(45.0, 1743, *box)
        self.ledge = Share(1751, *box)
        self._patches, self._woods = {}, {}

    def inside(self, x, y):
        return self.x0 <= x < self.x1 and self.y0 <= y < self.y1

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

    def land_at(self, key, x, y):
        """Which of a zone's lands (x, y) is: that of the nearest of its sites (Plan.sites), read a
        little aside from where the cell is so the line between two lands wanders, and within
        LAND_EDGE of that line one or the other in patches (one question, asked the same from
        both sides: is this cell the later site's?)."""
        wx = x + (self.lwx.at(x, y) - 0.5) * 2 * LAND_WARP
        wy = y + (self.lwy.at(x, y) - 0.5) * 2 * LAND_WARP
        i1 = i2 = -1
        d1 = d2 = 1e18
        sites = self.plan.sites[key]
        for i, (sx, sy, _) in enumerate(sites):
            d = (wx - sx) * (wx - sx) + (wy - sy) * (wy - sy)
            if d < d1:
                i2, d2 = i1, d1
                i1, d1 = i, d
            elif d < d2:
                i2, d2 = i, d
        a, b = sites[i1][2], sites[i2][2]
        if a is b:
            return a
        t = (math.sqrt(d2) - math.sqrt(d1)) / 2        # how far inside the nearest site's land
        if t >= LAND_EDGE:
            return a
        lo, hi = (i1, i2) if i1 < i2 else (i2, i1)
        toward_hi = -t if i1 == lo else t
        return sites[hi][2] if self.ledge.below(x, y, 0.5 + 0.5 * toward_hi / LAND_EDGE) else sites[lo][2]

    def lay_lands(self):
        """The land every cell of the block is (the region's own cells too: nothing there asks)."""
        land = self.land
        for y in range(self.y0, self.y1):
            row = land[y - self.y0]
            for x in range(self.x0, self.x1):
                row[x - self.x0] = self.land_at(self.zone_at(x, y), x, y)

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
        """A way through the region's rim toward each neighbour: from a little inside its arena out
        past the rim, nine cells wide (seven over water or space), of the region's own road."""
        spec, R, disc = self.spec, self.spec["R"], self.disc
        gate, half = spec["gate"], spec["half"]
        for (ux, uy) in Plan.directions(spec):
            for d in range(R - 14, disc + 4):
                for t in range(-half, half + 1):
                    x, y = self.cx + ux * d - uy * t - self.x0, self.cy + uy * d + ux * t - self.y0
                    cur = self.grid[y][x]
                    # inside the arena only what stands in the way goes; through the rim and a few
                    # cells past it, all of it is the gate
                    if d > R or cur not in WALKABLE:
                        self.grid[y][x] = gate.get(cur, gate[None]) if isinstance(gate, dict) else gate
                    self.fixed[y][x] = True

    # -- the roads, the trail and its spurs, the passes ------------------------------------------

    def stamp(self, pts, half, clear, what):
        keep = self.keep
        for p in pts:
            px, py = p[0], p[1]
            if not (self.x0 - clear - 1 <= px < self.x1 + clear + 1 and self.y0 - clear - 1 <= py < self.y1 + clear + 1):
                continue
            for y in range(int(py) - clear, int(py) + clear + 2):
                for x in range(int(px) - clear, int(px) + clear + 2):
                    if self.inside(x, y):
                        d = math.hypot(x - px, y - py)
                        if d <= half + 0.5:
                            if keep[y - self.y0][x - self.x0] != ROAD:
                                keep[y - self.y0][x - self.x0] = what
                        elif d <= clear and keep[y - self.y0][x - self.x0] == FREE:
                            keep[y - self.y0][x - self.x0] = CLEAR

    def my_crossings(self):
        """This block's gates: (the road's points, the crossing) for each."""
        return [(self.plan.roads[i], c) for i, c in enumerate(self.plan.crossings) if self.key in (c["low"], c["high"])]

    def lay_roads(self):
        """A road from each of the region's gates to the gatehouse on the border it faces, seven
        wide, winding a little and straight through the border (Plan); the trail, five wide, that
        rings the region out in its wilds and crosses every road, and the spurs off it toward the
        corners of the block; and the pass each road goes to its gate by, cut through the range
        the border is there (`hall_half`: how wide, by how far from the line)."""
        for pts in self.plan.roads:
            self.stamp(pts, ROAD_HALF, CLEAR_OF_ROADS, ROAD)
        self.stamp(self.plan.trails[self.key], TRAIL_HALF, CLEAR_OF_TRAILS, TRAIL)
        for spur in self.plan.spurs[self.key]:
            self.stamp(spur, TRAIL_HALF, CLEAR_OF_TRAILS, TRAIL)
        hall, keep = self.hall, self.keep
        for (pts, c) in self.my_crossings():
            ragged = Noise(5.0, 1651 + c["n"], 0, 0, 120, 8)
            for (px, py) in pts:
                if not self.inside(int(px), int(py)):
                    continue
                s = abs((px if c["axis"] == "x" else py) - (c["line"] - 0.5))
                if s > c["length"] + 1:
                    continue
                half = hall_half(s, c["length"]) + (ragged.at(s, 3) - 0.5) * 1.2
                k = int(half) + 1
                for y in range(int(py) - k, int(py) + k + 2):
                    for x in range(int(px) - k, int(px) + k + 2):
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
        cells = []
        for (axis, line, low, high) in self.borders:
            side = 1 if (self.x0 if axis == "x" else self.y0) == line else -1     # this block is the high side, or the low
            k = LINES.index(line)
            houses = [(c["at"], c["length"]) for c in self.plan.crossings if c["axis"] == axis and c["line"] == line]
            salt = 1601 + 4 * k + 2 * (side > 0) + (axis == "y") * 16
            wander, thick = Noise(9.0, salt, 0, 0, SIZE, 100), Noise(38.0, salt + 100, 0, 0, SIZE, 100)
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
                    if not band[gy][gx]:
                        band[gy][gx] = True
                        cells.append((gx, gy))
        # how far behind a face each cell of the range is: a face is a cell with open ground (or a
        # gate's floor) beside it
        w, h = self.w, self.h
        behind = {}
        ring = []
        for (gx, gy) in cells:
            for (ox, oy) in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nx, ny = gx + ox, gy + oy
                if 0 <= nx < w and 0 <= ny < h and not band[ny][nx] and g[ny][nx] != GATEHOUSE:
                    behind[(gx, gy)] = 1
                    ring.append((gx, gy))
                    break
        faces = list(ring)
        d = 1
        while ring and d < 6:
            d += 1
            nxt = []
            for (gx, gy) in ring:
                for oy in (-1, 0, 1):
                    for ox in (-1, 0, 1):
                        p = (gx + ox, gy + oy)
                        if p not in behind and 0 <= p[0] < w and 0 <= p[1] < h and band[p[1]][p[0]]:
                            behind[p] = d
                            nxt.append(p)
            ring = nxt
        for (gx, gy) in cells:
            x, y = gx + self.x0, gy + self.y0
            b = behind.get((gx, gy), 9)
            g[gy][gx] = self.land[gy][gx]["wall"](b == 1, b >= 5, self.crags.at(x, y), h01(x, y, 1613))
            fixed[gy][gx] = True
        # nothing grows close to a face
        for (gx, gy) in faces:
            for yy in range(max(0, gy - CLEAR_OF_BORDERS), min(h, gy + CLEAR_OF_BORDERS + 1)):
                row = keep[yy]
                for xx in range(max(0, gx - CLEAR_OF_BORDERS), min(w, gx + CLEAR_OF_BORDERS + 1)):
                    if row[xx] == FREE:
                        row[xx] = CLEAR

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
                for y in range(int(py) - k, int(py) + k + 2):
                    for x in range(int(px) - k, int(px) + k + 2):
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
                if not self.inside(int(px), int(py)):
                    continue
                gx, gy = int(px) - self.x0, int(py) - self.y0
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
        for y in range(int(py) - k, int(py) + k + 2):
            for x in range(int(px) - k, int(px) + k + 2):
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

    def lay(self, canvas, x, y, n):
        """A place's cells laid over the wilderness at (x, y), which keeps its woods and loose rocks
        back from them (a cell it sets to None is ground it wants clear and leaves to the land)."""
        g, fixed, keep = self.grid, self.fixed, self.keep
        for (dx, dy), t in canvas.cells.items():
            px, py = x + dx, y + dy
            if not self.inside(px, py):
                continue
            gx, gy = px - self.x0, py - self.y0
            self.claim[gy][gx] = True
            if fixed[gy][gx] or keep[gy][gx] >= ROAD:
                continue
            if keep[gy][gx] == FREE:
                keep[gy][gx] = CLEAR
            if t is not None:
                g[gy][gx] = t
                fixed[gy][gx] = True
                self.place[gy][gx] = n

    def place_wilds(self):
        """The places to find in the wilds (realm_places.WILDS): each of the land the ground is
        where it stands (so one of the next zone's now and then, toward its border), clear of the
        region, the borders and their passes, the sea, the roads, the river and each other. The
        first stand at the ends of the trail's spurs, which is what a spur leads to; then every
        other one beside the trail, the rest anywhere."""
        seed0 = self.spec["col"] * 3 + self.spec["row"]
        trail = self.plan.trails[self.key]
        ends = [spur[-1] for spur in self.plan.spurs[self.key]]
        kinds = {}
        for k in range(700):
            if len(self.wilds) >= WILDS:
                break
            seed = seed0 * 1000 + k
            at_end = k < 8 * len(ends)
            beside_trail = not at_end and k % 2 == 0
            if at_end:
                ex, ey = ends[k % len(ends)]
                if any(math.hypot(ex - ox, ey - oy) < orr + 14 for (ox, oy, orr, _) in self.wilds):
                    continue    # that spur has its place
                x, y = int(ex), int(ey)
            elif beside_trail:
                tx, ty = trail[int(h01(seed, 1, 3201) * (len(trail) - 1))]
                x, y = int(tx), int(ty)
            else:
                x = self.x0 + int(h01(seed, 2, 3201) * self.w)
                y = self.y0 + int(h01(seed, 3, 3201) * self.h)
            if not self.inside(x, y):
                continue
            land = self.land[y - self.y0][x - self.x0]
            kind, make = places.pick_wild(land["kit"], seed)
            if kinds.get((land["kit"], kind), 0) >= 2:
                continue
            canvas, r = make(seed)
            if at_end or beside_trail:
                # off the trail's end, or to one side of the trail: its edge a few cells from the trail's
                out = (r + TRAIL_HALF + 4) * (1 if at_end or h01(seed, 4, 3201) < 0.5 else -1)
                d = math.hypot(x - self.cx, y - self.cy) or 1.0
                turn = (h01(seed, 5, 3201) - 0.5) * 1.6 if at_end else 0.0
                ux, uy = (x - self.cx) / d, (y - self.cy) / d
                ux, uy = ux * math.cos(turn) - uy * math.sin(turn), ux * math.sin(turn) + uy * math.cos(turn)
                x, y = int(round(x + ux * out)), int(round(y + uy * out))
            if not self.room_for(x, y, r):
                continue
            kinds[(land["kit"], kind)] = kinds.get((land["kit"], kind), 0) + 1
            self.wilds.append((x, y, r, f"{land['kit']} {kind}"))
            self.lay(canvas, x, y, len(self.wilds))

    def room_for(self, x, y, r, apart=10):
        """Is there room for something `r` cells across about (x, y)? Clear of the region, the sea,
        the other places, and of everything kept: the roads, the trail, the river, the borders and
        the passes through them."""
        if self.rim_distance(x, y) < r + 8:
            return False
        if min(x, y, SIZE - 1 - x, SIZE - 1 - y) < r + 36:
            return False
        if any(math.hypot(x - ox, y - oy) < r + orr + apart for (ox, oy, orr, _) in self.wilds):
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
                if self.band[gy][gx] or self.hall[gy][gx]:
                    return False
                if d2 <= (r + 1) * (r + 1) and (self.keep[gy][gx] >= ROAD or self.fixed[gy][gx]):
                    return False
        return True

    def free_round(self, x, y, r):
        """Is there room for a small thing `r` cells across about (x, y)? Nothing built within
        three cells of it, no way or water, no pass, and clear of every other thing put down."""
        if self.rim_distance(x, y) < r + CLEAR_OF_REGIONS or min(x, y, SIZE - 1 - x, SIZE - 1 - y) < r + 30:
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
                plots = self.land[y - self.y0][x - self.x0]["plots"]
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
        if self.rim_distance(x, y) < rad + CLEAR_OF_REGIONS or min(x, y, SIZE - 1 - x, SIZE - 1 - y) < max(w, h) / 2 + 32:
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
                stamps = self.land[y - self.y0][x - self.x0]["stamps"]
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
        """Everything nothing else has claimed: the sea round the world and the strip along it;
        the river, its banks and its bridges; the roads and the trails in the road of the land each
        cell of them is; and the land's ground, the drifts of other ground over it (`patches`), and
        its woods in clumps (`Woods`: thick where a slow noise says the country is close and thin
        where it is open, a clump's edge its second tile and its heart its first), kept clear of the
        roads, the river, the region, the borders and the places."""
        box = self.box
        shore, bays, thick = Noise(23.0, 1301, *box), Noise(70.0, 1311, *box), Noise(60.0, 1309, *box)
        g, keep, fixed, land, riv, bank = self.grid, self.keep, self.fixed, self.land, self.riv, self.bank
        rivers = self.plan.rivers[self.key]
        coastal = self.spec["col"] != 1 or self.spec["row"] != 1
        paving = BIOMES[self.biome]["paving"]      # a court is all one paving, its zone's own
        for y in range(self.y0, self.y1):
            gy = y - self.y0
            for x in range(self.x0, self.x1):
                gx = x - self.x0
                if fixed[gy][gx]:
                    continue
                edge = 999.0
                if coastal:
                    edge = min(x, y, SIZE - 1 - x, SIZE - 1 - y)
                    if edge < 48:
                        edge += (shore.at(x, y) - 0.5) * 14 + (bays.at(x, y) - 0.5) * 18
                        if edge < 9:
                            g[gy][gx] = DEEP
                            continue
                        if edge < 17:
                            g[gy][gx] = WATER
                            continue
                it = land[gy][gx]
                if edge < 21:
                    g[gy][gx] = it["coast"]
                    continue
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
                ground = it["ground"]
                for k, (tile, scale, share) in enumerate(it["patches"]):
                    if self.patches(scale, k).over(x, y, share):
                        ground = tile
                if kept == FREE and edge > 27 and self.rim_distance(x, y) > CLEAR_OF_REGIONS:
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
        (`dress`), and a pair of markers at its mouth. A signpost where the trail meets a road. And
        reeds in the edge of a river that has them."""
        g = self.grid
        n = 0
        mine = {id(pts): c for (pts, c) in self.my_crossings()}
        for pts in self.plan.roads:
            c = mine.get(id(pts))
            last, marked = None, False
            for i in range(0, len(pts) - 2, 4):
                (px, py), (qx, qy) = pts[i], pts[i + 2]
                if not self.inside(int(px), int(py)):
                    continue
                gx0, gy0 = int(px) - self.x0, int(py) - self.y0
                it = self.land[gy0][gx0]
                L = math.hypot(qx - px, qy - py) or 1.0
                nx, ny = -(qy - py) / L, (qx - px) / L
                s = abs((px if c["axis"] == "x" else py) - (c["line"] - 0.5)) if c is not None else 999.0
                if c is not None and s <= c["length"] + 4:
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
                    continue
                tile, every = it["light"]
                if last is not None and math.hypot(px - last[0], py - last[1]) < every:
                    continue
                side = 1 if n % 2 == 0 else -1
                if self.stand(px + nx * side * (ROAD_HALF + 3), py + ny * side * (ROAD_HALF + 3), tile, 2):
                    last = (px, py)
                    n += 1
        # a signpost where the trail meets a road, and where a spur leaves the trail
        for pts in self.plan.roads + self.plan.spurs[self.key]:
            for i in range(0, len(pts) - 2, 2):
                (px, py), (qx, qy) = pts[i], pts[i + 2]
                r = math.hypot(px - self.cx, py - self.cy)
                if not self.inside(int(px), int(py)) or r > TRAIL_AT + 40:
                    continue
                at = self.plan.trail_r(self.key, math.atan2(py - self.cy, px - self.cx))
                if abs(r - at) <= 0.6:
                    L = math.hypot(qx - px, qy - py) or 1.0
                    tx, ty = (qx - px) / L, (qy - py) / L
                    out = 1 if (px - self.cx) * tx + (py - self.cy) * ty > 0 else -1
                    for side in (1, -1):
                        if self.stand(px + out * tx * 6 - ty * side * 6, py + out * ty * 6 + tx * side * 6, SIGNPOST, 1):
                            n += 1
                            break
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
                for (tile, chance) in self.land[gy][gx]["loose"]:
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
            pieces = audit.cut_off + map_audit.components(list(audit.tight), diagonal=False)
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
            for x in range(self.w):
                if self.grid[y][x] != before[y][x]:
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
        """Ground becomes the cover most of the cells round it are."""
        g, inside = self.grid, set(piece)
        count = {}
        for (x, y) in piece:
            for oy in (-1, 0, 1):
                for ox in (-1, 0, 1):
                    p = (x + ox, y + oy)
                    if p not in inside and 0 <= p[0] < self.w and 0 <= p[1] < self.h:
                        t = g[p[1]][p[0]]
                        if t not in WALKABLE and t not in POOLS:
                            count[t] = count.get(t, 0) + 1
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
        gates = self.plan.gates_of(self.key)
        problems += audit.problems()
        problems += map_audit.gate_problems(g, spawns, gates, audit.roomy)
        others = {s["key"]: (self.plan.gates_of(s["key"]), self.plan.zone_size(s["key"])) for s in REGIONS}
        problems += map_audit.pair_problems(self.key, gates, (self.w, self.h), others)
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
        dist = [[reach] * w for _ in range(h)]
        ring = [(x, y) for y in range(h) for x in range(w) if keep[y][x] in (ROAD, TRAIL)]
        for (x, y) in ring:
            dist[y][x] = 0
        for d in range(1, reach):
            out = []
            for (x, y) in ring:
                for oy in (-1, 0, 1):
                    yy = y + oy
                    if 0 <= yy < h:
                        row = dist[yy]
                        for xx in (x - 1, x, x + 1):
                            if 0 <= xx < w and row[xx] > d:
                                row[xx] = d
                                out.append((xx, yy))
            ring = out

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
        """Where the zone's mobs live (design/mmo.md, *Mobs*): up to CAMPS discs of open ground out in
        its wilds, CAMP_APART from one another, each holding so many of the zone's mob (`mob`). The
        ground is as the rest of the block left it: a camp takes nothing and changes no cell. It is
        looked for on a grid, each point a little off itself and the points in an order of their
        own, and stands where there is room: CAMP_FROM_REGION out from the region's rim and
        map_audit.CAMP_CLEAR from where anyone arrives, so nobody comes into the zone or back from a
        death in reach of a mob; CAMP_FROM_WAYS from every cell of a road or a trail, as the crow
        flies, so whoever keeps to a way is left alone; on no place, border or pass; on roomy
        ground, most of its disc open, with room for three times its mobs to stand. Returns its
        faults."""
        mob, count = self.spec["mob"]
        g, w, h = self.grid, self.w, self.h
        far_from_ways = self.far_from_ways(CAMP_FROM_WAYS)
        r = CAMP_RADIUS
        disc = [(ox, oy) for oy in range(-r, r + 1) for ox in range(-r, r + 1) if ox * ox + oy * oy <= r * r]
        gates = self.plan.gates_of(self.key)
        arrivals = [(gate["arrive"]["x"], gate["arrive"]["y"]) for gate in gates]
        salt = 4100 + self.spec["col"] * 3 + self.spec["row"]
        spots = []
        for j in range(CAMP_STEP // 2, h, CAMP_STEP):
            for i in range(CAMP_STEP // 2, w, CAMP_STEP):
                spots.append((h01(i, j, salt), i + int((h01(i, j, salt + 10) - 0.5) * 0.8 * CAMP_STEP),
                              j + int((h01(i, j, salt + 20) - 0.5) * 0.8 * CAMP_STEP)))
        for (_, x, y) in sorted(spots):
            if len(self.camps) >= CAMPS:
                break
            if not (r + 2 <= x < w - r - 2 and r + 2 <= y < h - r - 2):
                continue
            if self.rim_distance(x + self.x0, y + self.y0) < CAMP_FROM_REGION:
                continue
            if (x, y) not in self.audit.roomy:
                continue
            if any(math.hypot(x - c["x"], y - c["y"]) < CAMP_APART for c in self.camps):
                continue
            if any(math.hypot(x - ax, y - ay) < map_audit.CAMP_CLEAR for (ax, ay) in arrivals):
                continue
            if not far_from_ways(x, y):
                continue
            cells = [(x + ox, y + oy) for (ox, oy) in disc]
            if any(self.band[cy][cx] or self.hall[cy][cx] or self.place[cy][cx] > 0 for (cx, cy) in cells):
                continue
            if sum(1 for (cx, cy) in cells if g[cy][cx] in WALKABLE) < 0.85 * len(cells):
                continue
            camp = dict(x=x, y=y, radius=r, mob=mob, count=count)
            homes = map_audit.camp_homes(g, camp)
            if (x, y) not in homes or len(homes) < 3 * count:
                continue
            self.camps.append(camp)
        spawns = [(x - self.x0, y - self.y0) for (x, y) in self.spawns]
        problems = map_audit.camp_problems(g, spawns, gates, self.camps)
        if len(self.camps) < CAMPS_FEWEST:
            problems.append(f"only {len(self.camps)} camps found room in its wilds")
        return [f"{self.key}: {p}" for p in problems]

    def place_chests(self):
        """Where the zone's chest of gold may stand (design/mmo.md, *The chest*): up to CHESTS cells
        deep in its wilds, of which the game has a chest at one at a time, its guards round it. A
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
        guards = map_audit.chest_guards(self.camps)
        salt = 5200 + self.spec["col"] * 3 + self.spec["row"]
        spots = []
        for j in range(CHEST_STEP // 2, h, CHEST_STEP):
            for i in range(CHEST_STEP // 2, w, CHEST_STEP):
                spots.append((h01(i, j, salt), i + int((h01(i, j, salt + 10) - 0.5) * 0.8 * CHEST_STEP),
                              j + int((h01(i, j, salt + 20) - 0.5) * 0.8 * CHEST_STEP)))
        for (_, x, y) in sorted(spots):
            if len(self.chests) >= CHESTS:
                break
            if not (r + 2 <= x < w - r - 2 and r + 2 <= y < h - r - 2):
                continue
            if self.rim_distance(x + self.x0, y + self.y0) < CHEST_FROM_REGION:
                continue
            if (x, y) not in self.audit.roomy:
                continue
            if any(math.hypot(x - c["x"], y - c["y"]) < map_audit.CHEST_APART for c in self.chests):
                continue
            if any(math.hypot(x - c["x"], y - c["y"]) < map_audit.CHEST_FROM_CAMPS for c in self.camps):
                continue
            if any(math.hypot(x - ax, y - ay) < map_audit.CAMP_CLEAR for (ax, ay) in arrivals):
                continue
            if not far_from_ways(x, y):
                continue
            cells = [(x + ox, y + oy) for (ox, oy) in disc]
            if any(self.band[cy][cx] or self.hall[cy][cx] or self.place[cy][cx] > 0 for (cx, cy) in cells):
                continue
            if sum(1 for (cx, cy) in cells if g[cy][cx] in WALKABLE) < 0.85 * len(cells):
                continue
            spot = dict(x=x, y=y)
            if not map_audit.chest_stands(g, x, y) or len(map_audit.chest_homes(g, spot)) < 3 * guards:
                continue
            self.chests.append(spot)
        spawns = [(x - self.x0, y - self.y0) for (x, y) in self.spawns]
        problems = map_audit.chest_problems(g, spawns, gates, self.camps, self.chests)
        if not self.chests:
            problems.append("nowhere in its wilds for its chest to stand")
        return [f"{self.key}: {p}" for p in problems]

    def place_npcs(self):
        """Where the zone's quest giver stands (design/mmo.md, *Quests*): before whatever is at the
        middle of its region (a fountain, a great tomb, a temple, a frozen pond), which is where
        anyone would look for them. Straight in front of the middle as the game draws it (the same
        number of cells along x and along y: nearer the eye, so nothing built there hides them), as
        near it as there is room: open ground two cells all round, so they are walked round and
        seen whole, and map_audit.NPC_CLEAR from every spawn point, so nobody comes back from a
        death standing on them. Takes nothing and changes no cell, as a camp does. Returns its
        faults."""
        who = self.spec.get("npc")
        if not who:
            return []
        g = self.grid
        cx, cy = self.cx - self.x0, self.cy - self.y0
        spawns = [(x - self.x0, y - self.y0) for (x, y) in self.spawns]
        for k in range(1, NPC_REACH):
            x, y = cx + k, cy + k
            if math.hypot(k, k) > NPC_REACH:
                break
            if map_audit.npc_stands(g, spawns, x, y):
                self.npcs.append(dict(npc=who, x=x, y=y))
                break
        region = dict(self.region(), x=cx, y=cy)
        problems = map_audit.npc_problems(g, spawns, [region], self.npcs)
        if not self.npcs:
            problems.append(f"no room for {who} within {NPC_REACH} cells of its region's middle")
        return [f"{self.key}: {p}" for p in problems]

    def region(self, apron=False):
        x0, y0 = self.plan.origin(self.key, apron)
        return dict(name=self.made.name, background=self.made.background, x=self.cx - x0, y=self.cy - y0,
                    radius=self.disc, **({"hub": True} if self.spec.get("hub") else {}))

    def stats(self):
        walk = sum(1 for row in self.grid for t in row if t in WALKABLE)
        gates = self.plan.gates_of(self.key)
        return f"{self.w}x{self.h}, {walk} open cells ({100.0 * walk / (self.w * self.h):.0f}%), " \
               f"{len(self.spawns)} spawns, {len(self.wilds)} places, {self.counts['plots']} plots and " \
               f"{self.counts['stamps']} small things in its wilds, {len(self.camps)} camps of {self.spec['mob'][1]} " \
               f"{self.spec['mob'][0]}, {len(self.chests)} spots for its chest, gates {', '.join(g['name'] + ' to ' + g['to'] for g in gates)}"


def build_block(args):
    """One block of the world, start to finish: everything of a zone's map that is the zone's own.
    A process's whole job (build): returns what the world, and the zones' maps, are assembled from."""
    key, preview_dir = args
    t0 = time.time()
    took = []

    def step(what, fn):
        t = time.time()
        out = fn()
        took.append(f"{what} {time.time() - t:.1f}")
        return out
    b = Block(key)
    step("region", b.place_region)
    b.cut_gates()
    step("lands", b.lay_lands)
    step("roads", b.lay_roads)
    step("borders", b.lay_borders)
    step("river", b.lay_rivers)
    step("places", b.place_wilds)
    step("plots", b.place_plots)
    step("small", b.place_stamps)
    step("paint", b.paint_wilderness)
    lights = step("dress", b.dress)
    props = step("scatter", b.scatter)
    filled = step("open", b.open_up)
    problems = step("check", b.check)
    problems += step("camps", b.place_camps)
    problems += step("npcs", b.place_npcs)
    problems += step("chests", b.place_chests)
    if os.environ.get("REALM_TIMES"):
        print(f"{key}: " + ", ".join(took), file=sys.stderr)
    if preview_dir:
        pads = [c for g in b.plan.gates_of(key) for c in map_audit.pad_cells(g)]
        preview(b.grid, [(x - b.x0, y - b.y0) for (x, y) in b.spawns], os.path.join(preview_dir, f"{key}.png"), pads, b.camps, b.chests)
        b.audit.picture(os.path.join(preview_dir, f"{key}_audit.png"), scale=2)
    line = f"realm/{key}.json: {b.stats()}; region {b.made_in:.0f}s, {lights} things along its ways, {props} props, " \
           f"{filled} cells filled, {time.time() - t0:.0f}s"
    return dict(key=key, grid=b.grid, spawns=b.spawns, region=b.region(apron=True), world_region=dict(
        b.region(), x=b.cx, y=b.cy), name=b.made.name, background=b.made.background, problems=problems,
        notes=[f"{key}: {n}" for n in b.notes], line=line, wilds=[(x - b.x0, y - b.y0, r, what) for (x, y, r, what) in b.wilds],
        camps=b.camps, npcs=b.npcs, chests=b.chests)


def zone_json(block, world):
    """A zone's map: its block, and round it its apron, APRON cells of whatever the world has past
    each line the block ends on (`world`: every cell of the world, None where this run made none).
    The apron is there to be seen from the zone's side of its borders, so that the land goes on
    past them and a gate is a way through and not the world's edge; nobody stands on it or
    shoots over it (`bounds`: the zone's own ground, which is all the game takes as there:
    WorldData.playable). Everything in the map's own coordinates, which begin at the apron's corner."""
    key = block["key"]
    p = plan()
    bx0, by0 = p.origin(key)
    zx0, zy0, zx1, zy1 = p.zone_box(key)
    w, h = p.zone_size(key)
    rows = []
    for y in range(zy0, zy1):
        row = []
        for x in range(zx0, zx1):
            t = world[y][x]
            row.append(DEEP if t is None else t)
        rows.append(" ".join(str(t) for t in row))
    return {
        "name": block["name"],
        "background": block["background"],
        "width": zx1 - zx0,
        "height": zy1 - zy0,
        "bounds": {"x": bx0 - zx0, "y": by0 - zy0, "width": w, "height": h},
        "layers": [{"type": "grid", "data": rows}],
        "spawnPoints": [{"x": x - zx0, "y": y - zy0} for (x, y) in block["spawns"]],
        "regions": [block["region"]],
        "gates": p.gates_of(key, apron=True),
        # where its mobs live (the block's own coordinates are the map's less its apron)
        "camps": [dict(c, x=c["x"] + bx0 - zx0, y=c["y"] + by0 - zy0) for c in block["camps"]],
        # ...and where its people stand
        "npcs": [dict(n, x=n["x"] + bx0 - zx0, y=n["y"] + by0 - zy0) for n in block["npcs"]],
        # ...and where its chest of gold may stand
        "chests": [dict(c, x=c["x"] + bx0 - zx0, y=c["y"] + by0 - zy0) for c in block["chests"]],
    }


def build(keys, jobs, preview_dir):
    work = [(key, preview_dir) for key in keys]
    if jobs <= 1 or len(work) == 1:
        return [build_block(w) for w in work]
    import multiprocessing
    with multiprocessing.Pool(min(jobs, len(work))) as pool:
        return pool.map(build_block, work, chunksize=1)


# The preview's colours for the grounds with something on them and the wilds' own things, wherever
# generate_maps' table has none: a shade off the ground each is, so a land shows as a texture
EXTRA_COLOURS = {MARSH: (132, 122, 84), MOSS: (104, 186, 78), GRAVEL: (178, 160, 136), THORNS: (96, 84, 60), CRYSTAL: (150, 230, 240),
                 TALL_GRASS: (108, 192, 70), LEAF_LITTER: (150, 190, 76), SNOW_DRIFT: (226, 236, 250), CRACKED_ICE: (170, 218, 244),
                 SHELLS: (244, 220, 180), RIPPLES: (232, 196, 124), SCORIA: (100, 76, 76), RUBBLE: (118, 138, 120),
                 CRACKED_EARTH: (172, 132, 92), WHEAT: (236, 200, 84), FURROWS: (140, 96, 60), REEDS: (70, 130, 60),
                 STUMP: (120, 86, 52), SCARECROW: (200, 120, 40), SIGNPOST: (110, 70, 40), BRAZIER: (255, 140, 40),
                 PYLON: (120, 240, 255), URN: (190, 110, 70), CAMPFIRE: (255, 110, 30), STANDING_STONE: (110, 112, 120),
                 FENCE: (150, 110, 60), METAL: (178, 192, 208)}


def preview(grid, spawns, path, pads=(), camps=(), chests=()):
    """A pixel a cell, in each tile's colour (generate_maps' table, and the space deck's and the
    gatehouses'); spawn points black, a zone's pads magenta, its camps ringed in red, the spots
    its chest may stand at crossed in white on black."""
    from PIL import Image
    colours = dict(gm.PREVIEW_COLOURS)
    colours.update({CIRCUIT: (36, 114, 110), VOID: (24, 20, 62), 28: (66, 56, 104), 18: (146, 232, 72),
                    12: (150, 110, 60), 13: (178, 192, 208), 19: (255, 104, 182), 41: (120, 190, 240)})
    for t, c in EXTRA_COLOURS.items():
        colours.setdefault(t, c)
    h, w = len(grid), len(grid[0])
    img = Image.new("RGB", (w, h))
    px = img.load()
    for y in range(h):
        row = grid[y]
        for x in range(w):
            px[x, y] = colours.get(row[x], (255, 0, 255)) if row[x] is not None else (20, 20, 24)
    for (x, y) in pads:
        px[x, y] = (230, 40, 200)
    for (x, y) in spawns:
        px[x, y] = (0, 0, 0)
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
    img.save(path)


def write(path, world):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        json.dump(world, f, indent=2)
        f.write("\n")
    print(f"wrote {path} ({os.path.getsize(path) // 1024} KB)")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", action="store_true", help="check the world and its zones, write nothing")
    ap.add_argument("--preview", help="also write a picture of the world and of each zone, and of their audits, here")
    ap.add_argument("--out", help="where to write the world and its zones (realm/ in it): worlds/ by default")
    ap.add_argument("--only", help="make only these zones (names, with commas): nothing is written but their "
                                   "pictures, and with --out their maps there (never into worlds/: the world is one piece)")
    ap.add_argument("--jobs", type=int, default=os.cpu_count() or 4, help="how many blocks to make at once")
    args = ap.parse_args()
    keys = [s["key"] for s in REGIONS]
    if args.only:
        wanted = args.only.split(",")
        unknown = [k for k in wanted if k not in keys]
        if unknown:
            ap.error(f"--only names zones ({', '.join(keys)}): {', '.join(unknown)}")
        keys = [k for k in keys if k in wanted]
    if args.preview:
        os.makedirs(args.preview, exist_ok=True)
    t0 = time.time()
    blocks = build(keys, args.jobs, args.preview)
    problems = []
    for b in blocks:
        print(b["line"])
        if args.only:
            # where its places are, to go and look at them
            print("  places: " + ", ".join(f"{what} ({x},{y})" for (x, y, r, what) in b["wilds"]))
            print("  camps: " + ", ".join(f"({c['x']},{c['y']})" for c in b["camps"]))
            print("  npcs: " + ", ".join(f"{n['npc']} ({n['x']},{n['y']})" for n in b["npcs"]))
            print("  chests: " + ", ".join(f"({c['x']},{c['y']})" for c in b["chests"]))
        for n in b["notes"]:
            print(f"  note: {n}")
        problems += b["problems"]
    print(f"{len(blocks)} zones made and checked in {time.time() - t0:.0f}s")
    # the world: the blocks side by side (None wherever this run made none)
    by_key = {b["key"]: b for b in blocks}
    world = [[None] * SIZE for _ in range(SIZE)]
    for b in blocks:
        x0, y0 = plan().origin(b["key"])
        for y, row in enumerate(b["grid"]):
            world[y0 + y][x0:x0 + len(row)] = row
    if args.only:
        for p in problems:
            print(f"  PROBLEM: {p}")
        if args.out and os.path.abspath(args.out) != os.path.join(ROOT, "worlds"):
            # what a zone's map shows of the zones beside it is the sea, for any this run didn't make
            for b in blocks:
                write(os.path.join(args.out, "realm", f"{b['key']}.json"), zone_json(b, world))
        sys.exit(1 if problems else 0)
    spawns = [p for s in REGIONS for p in by_key[s["key"]]["spawns"]]
    if any(t is None for row in world for t in row):
        problems.append("the blocks don't make the world's square")
    hubs = [s for s in REGIONS if s.get("hub")]
    if len(hubs) != 1:
        problems.append(f"{len(hubs)} hubs: there must be one, where everyone arrives")
    walk = sum(1 for row in world for t in row if t in WALKABLE)
    print(f"the_realm.json: {SIZE}x{SIZE}, {walk} open cells ({100.0 * walk / (SIZE * SIZE):.0f}%), "
          f"{len(REGIONS)} regions, {len(spawns)} spawns")
    for p in problems:
        print(f"  PROBLEM: {p}")
    if args.preview:
        preview(world, spawns, os.path.join(args.preview, "the_realm.png"))
    if problems:
        sys.exit(1)
    if not args.check:
        out = args.out or os.path.join(ROOT, "worlds")
        write(os.path.join(out, "the_realm.json"), {
            "name": "The Realm",
            "background": "sky",
            "width": SIZE,
            "height": SIZE,
            "layers": [{"type": "grid", "data": [" ".join(str(t) for t in row) for row in world]}],
            "spawnPoints": [{"x": x, "y": y} for (x, y) in spawns],
            "regions": [by_key[s["key"]]["world_region"] for s in REGIONS],
        })
        for s in REGIONS:
            write(os.path.join(out, "realm", f"{s['key']}.json"), zone_json(by_key[s["key"]], world))


if __name__ == "__main__":
    main()
