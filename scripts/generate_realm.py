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
(--jobs), since nothing in one depends on another: a couple of minutes on an idle machine.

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
    its block: the biome of its region (BIOMES), woods and open country, and places to find and to
    fight over (realm_places.WILDS: farmsteads and hamlets, camps, lakes, stone circles, groves,
    ruined forts, an oasis), a dozen and more a zone.
  * A region is entered by its gates, a way nine cells wide through its rim facing each neighbour on
    the grid, and a road seven wide winds from each to the gatehouse on the border it faces. A trail
    five wide rings the region out in its wilds, crossing every road.
  * A border runs along every line between two blocks, from the sea to the sea: each block's half
    of it a band about five cells deep of what closes its biome in (BORDERS), every one stopping a
    shot. Where a road crosses one is a gatehouse: the way through, paved with the gate's own floor
    (runes in lines of light), and a tower either side of each mouth (pale stone, red banners).
  * **The wilds turn into the next zone's as they near its border** (`Block.theme`): from BLEND cells
    off the line, patches of the neighbour's biome (its ground, its trees, its rocks, its road)
    appear among a block's own and grow until the two are half and half at the border, the same
    patches carrying on across it, and thin out again on the far side. So the road from the
    Citadel's farmland to the Tundra is frosted, then snow among pines, before it reaches the gate,
    and nobody steps through a door from one world into another.

The regions are written into the map as discs (`regions`: a name, the background the client
grades it by, the middle and the radius, and which is the hub), which is how the server knows
where to put a player arriving (the hub) or coming back from a death (the region they fell in,
or the one nearest), and how the client knows which region a player stands in: the light, the
weather and the name on the HUD follow it (design/mmo.md).

The zones (Zone) are the blocks cut out on the lines, the sea beside them at the world's edge, each
in its own coordinates with its one region, its spawn points and its gates (`gates`: a name for its
side, its pad, the zone and gate it leads to, where an arrival through it stands, and the sky of
the zone across, which the client's light turns toward as its ground does: `sky`).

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

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

CIRCUIT, VOID = 16, 17

BLOCK = 480                    # a region's block of the grid
MARGIN = 30                    # the sea round the three-by-three blocks
SIZE = 3 * BLOCK + 2 * MARGIN  # 1500
ROAD_HALF = 3                  # a road is seven cells wide
TRAIL_HALF = 2                 # a trail five
CLEAR_OF_ROADS = 9             # nothing grows within this of a road's middle
CLEAR_OF_TRAILS = 6            # nor this close to a trail's
CLEAR_OF_REGIONS = 10          # nor this close to a region's rim
TRAIL_OUT = 58                 # a region's trail rings it about this far out from its rim
WILDS = 22                     # places to find in a zone's wilds, at most

# The zones: the world cut on the lines between its blocks, each a map of its own (worlds/realm/)
LINES = (MARGIN + BLOCK, MARGIN + 2 * BLOCK)   # 510 and 990: where one block ends and the next begins, each way
BAND = 5                       # a zone's half of a border, from the line in; it wanders BAND_WANDER either way
BAND_WANDER = 2
CLEAR_OF_BORDERS = 6           # nothing grows this close to a border's face
GATE_BAND = 6                  # a zone's half of the border across a gatehouse, straight
TOWER = 3                      # a gatehouse's towers, either side of the way through: this many cells across
TOWER_OUT = 3                  # ...standing this far into the zone out of the border's face
TOWER_IN = 1                   # ...and this far into the border (the rest of the way through is the border's)
GATE_STRAIGHT = 14             # a road runs straight this far either side of the line it crosses
ARRIVE = 5                     # an arrival through a gate stands this far in from the border's face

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
# half: half its gates' width; biome: the wilderness round it
REGIONS = [
    dict(key="tundra", make=gm.tundra, col=0, row=0, R=100, rim=8, sky="snow", gate=SNOW, half=4, biome="snow"),
    dict(key="wildwood", make=gm.wildwood, col=1, row=0, R=100, rim=8, sky="sky", gate=PATH, half=4, biome="meadow"),
    dict(key="archipelago", make=gm.archipelago, col=2, row=0, R=100, rim=8, sky="sea", gate=PLANKS, half=3, biome="beach"),
    dict(key="necropolis", make=gm.necropolis, col=0, row=1, R=100, rim=8, sky="night", gate=COBBLE, half=4, biome="grave"),
    dict(key="citadel", make=places.citadel, col=1, row=1, R=places.CITADEL_R, rim=8, sky="sky",
         gate={WATER: PLANKS, None: COBBLE}, half=4, biome="farm", hub=True),
    dict(key="colony", make=Colony, col=2, row=1, R=104, rim=10, sky="space", gate=CIRCUIT, half=3, biome="badlands"),
    dict(key="cinderlands", make=gm.cinderlands, col=0, row=2, R=100, rim=8, sky="volcano", gate=ASH, half=4, biome="ash"),
    dict(key="dunes", make=gm.dunes, col=1, row=2, R=100, rim=8, sky="desert", gate=STONE, half=4, biome="desert"),
    dict(key="acropolis", make=places.acropolis, col=2, row=2, R=places.ACROPOLIS_R, rim=8, sky="sky", gate=STONE,
         half=4, biome="olive"),
]
BY_KEY = {spec["key"]: spec for spec in REGIONS}
BY_CELL = {(spec["col"], spec["row"]): spec for spec in REGIONS}

# The wilderness, by biome: its ground, the patches in it (and how often), what grows in clumps
# (and how thickly: the noise over which it does), its loose props (each with its chance a cell),
# its roads, the strip along the sea, and what stands along its roads to light them (and how many
# cells apart)
BIOMES = {
    "meadow": dict(ground=GRASS, patch=FLOWERS, patch_at=0.80, clump=(TREE, BUSH), clump_at=0.70,
                   loose=((ROCK, 0.004), (BUSH, 0.008), (TREE, 0.011), (MUSHROOM, 0.012)), road=PATH, coast=SAND,
                   light=(LAMP, 34)),
    "farm": dict(ground=GRASS, patch=DIRT, patch_at=0.83, clump=(TREE, BUSH), clump_at=0.76,
                 loose=((BUSH, 0.005), (ROCK, 0.008), (TREE, 0.010)), road=PATH, coast=SAND, light=(LAMP, 24)),
    "snow": dict(ground=SNOW, patch=ICE, patch_at=0.82, clump=(PINE, PINE), clump_at=0.70,
                 loose=((ROCK, 0.004), (PINE, 0.008), (SNOWMAN, 0.009)), road=PATH, coast=ICE, light=(LAMP, 34)),
    "beach": dict(ground=SAND, patch=GRASS, patch_at=0.72, clump=(PALM, BUSH), clump_at=0.76,
                  loose=((ROCK, 0.004), (PALM, 0.009), (CORAL, 0.010)), road=PATH, coast=SAND, light=(LAMP, 34)),
    "grave": dict(ground=DEAD_GRASS, patch=DIRT, patch_at=0.84, clump=(DEAD_TREE, CYPRESS), clump_at=0.72,
                  loose=((TOMBSTONE, 0.005), (DEAD_TREE, 0.009), (ROCK, 0.011)), road=COBBLE, coast=DIRT,
                  light=(LANTERN, 18)),
    "badlands": dict(ground=DIRT, patch=GRASS, patch_at=0.74, clump=(MOUNTAIN, MOUNTAIN), clump_at=0.75,
                     loose=((ROCK, 0.007), (BUSH, 0.010)), road=PATH, coast=SAND, light=(LAMP, 26)),
    "ash": dict(ground=CINDER, patch=ASH, patch_at=0.76, clump=(CHARRED_TREE, CHARRED_TREE), clump_at=0.73,
                loose=((MAGMA_ROCK, 0.004), (CHARRED_TREE, 0.008), (ROCK, 0.010)), road=ASH, coast=ASH,
                light=(LAMP, 26)),
    "desert": dict(ground=DUNE, patch=SAND, patch_at=0.74, clump=(MESA, MESA), clump_at=0.76,
                   loose=((CACTUS, 0.006), (BONES, 0.009), (ROCK, 0.011)), road=SAND, coast=SAND, light=(LAMP, 34)),
    "olive": dict(ground=GRASS, patch=FLOWERS, patch_at=0.78, clump=(CYPRESS, CYPRESS), clump_at=0.74,
                  loose=((RUINS, 0.003), (ROCK, 0.006), (CYPRESS, 0.010)), road=STONE, coast=SAND, light=(LAMP, 24)),
}

# What closes each biome in, as a zone's half of a border (and the large maps' own edges, where they
# stop a shot: the Archipelago's sea and the Cinderlands' moat of lava don't, nor the Colony's open
# space). A tile for a cell of it, by whether it is on the border's face (the cell its zone sees
# first) and a smooth noise there, so crags come in clumps rather than speckled. Every one stops a
# shot: nothing is seen or shot across a border.
BORDERS = {
    "snow": lambda face, r: PINE if face or r < 0.62 else MOUNTAIN,          # pines, crags among them
    "meadow": lambda face, r: (TREE if r < 0.3 else BUSH) if face else TREE,  # a forest behind a hedge
    "farm": lambda face, r: (TREE if r < 0.3 else BUSH) if face else TREE,
    "beach": lambda face, r: (PALM if r < 0.4 else BUSH) if face else PALM,   # a palm wood
    "grave": lambda face, r: CRYPT if face else (DEAD_TREE if r < 0.3 else CYPRESS),  # the cemetery's wall, a dark wood
    "badlands": lambda face, r: MOUNTAIN,                                      # crags
    "ash": lambda face, r: CHARRED_TREE if face and r < 0.35 else BASALT,      # the crater's wall
    "desert": lambda face, r: MESA,                                            # red rock
    "olive": lambda face, r: CYPRESS if face else CLIFF,                       # cliffs, cypresses before them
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
    block (a gatehouse) and how it winds between, and each region's trail. All of it follows from
    REGIONS and a few hashes, so every block's process draws the same plan."""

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
                self.roads.append(pts)
                low, high = (s, o) if ux + uy > 0 else (o, s)
                self.crossings.append(dict(axis="x" if ux else "y", line=line, at=at, low=low["key"], high=high["key"]))
        # the trails: a ring round each region out in its wilds, never quite a circle
        self.trails = {}
        for k, s in enumerate(REGIONS):
            cx, cy = self.centre[s["key"]]
            base = self.disc[s["key"]] + TRAIL_OUT
            ph = [6.28 * h01(k, j, 347) for j in range(3)]
            pts = []
            steps = int(2 * math.pi * base * 2)
            for i in range(steps + 1):
                a = 2 * math.pi * i / steps
                r = base + 8 * math.sin(2 * a + ph[0]) + 5 * math.sin(3 * a + ph[1]) + 3 * math.sin(5 * a + ph[2])
                pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
            self.trails[s["key"]] = pts

    @staticmethod
    def directions(spec):
        """Each way out of a region: toward each of its neighbours on the grid."""
        out = []
        for (ox, oy) in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if 0 <= spec["col"] + ox < 3 and 0 <= spec["row"] + oy < 3:
                out.append((ox, oy))
        return out

    OPPOSITE = {"east": "west", "west": "east", "north": "south", "south": "north"}

    def gates_of(self, key):
        """A zone's gates, in its own coordinates: one for each road leaving it, named for the side
        it is on. Its pad is the zone's half of the way through the gatehouse, against the edge of
        its map; it leads to the zone across the line, to the gate there whose pad meets it; an
        arrival through it stands on its road ARRIVE cells in from the border's face; and `sky` is
        the background of the zone across."""
        spec = BY_KEY[key]
        x0, y0 = span(spec["col"])[0], span(spec["row"])[0]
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


_plan = None


def plan():
    global _plan
    if _plan is None:
        _plan = Plan()
    return _plan


# ---------------------------------------------------------------------------
# A block: a region, its wilds, its halves of its borders; which is a zone
# ---------------------------------------------------------------------------

FREE, CLEAR, ROAD, TRAIL = 0, 1, 2, 3     # what a cell is kept for: nothing, to stay open, a road, a trail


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
        self.grid = [[DEEP] * self.w for _ in range(self.h)]
        self.fixed = [[False] * self.w for _ in range(self.h)]   # cells the wilderness leaves alone
        self.keep = [[FREE] * self.w for _ in range(self.h)]
        self.place = [[0] * self.w for _ in range(self.h)]       # which of the wilds' places a cell is, from 1
        self.spawns = []
        self.faults = []
        self.notes = []
        self.wilds = []        # (x, y, radius, what)
        # the lines this block ends on, each with the biome either side of it: (axis, line, low, high)
        self.borders = []
        col, row = spec["col"], spec["row"]
        for (axis, i, lo, hi) in (("x", col, (col - 1, row), (col + 1, row)), ("y", row, (col, row - 1), (col, row + 1))):
            if i > 0:
                self.borders.append((axis, LINES[i - 1], BY_CELL[lo]["biome"], self.biome))
            if i < 2:
                self.borders.append((axis, LINES[i], self.biome, BY_CELL[hi]["biome"]))
        box = (self.x0, self.y0, self.x1, self.y1)
        self.share = {"x": Share(1711, *box), "y": Share(1721, *box)}
        self.warp = Noise(40.0, 1731, *box)
        self.crags = Noise(7.0, 1611, *box)

    def inside(self, x, y):
        return self.x0 <= x < self.x1 and self.y0 <= y < self.y1

    # -- which biome a cell is: its block's, or near a border the next block's -----------------

    def theme(self, x, y):
        """The biome of the wilderness at (x, y): its block's own, but for the patches of the next
        block's that come in toward the line between them. Along each line the same question is
        asked on both sides (is this cell the high side's?), of the same noise, with the share that
        says yes rising from none BLEND cells before the line through a half on it to all BLEND
        past it: so a patch that straddles the line is one patch."""
        best, near = self.biome, None
        for (axis, line, low, high) in self.borders:
            t = (x if axis == "x" else y) + 0.5 - line
            if abs(t) > BLEND + BLEND_WARP:
                continue
            t += (self.warp.at(x, y) - 0.5) * 2 * BLEND_WARP
            if abs(t) >= BLEND:
                continue
            it = high if self.share[axis].below(x, y, 0.5 + 0.5 * t / BLEND) else low
            if it != self.biome and (near is None or abs(t) < near):
                best, near = it, abs(t)
        return best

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

    # -- the roads and the trail --------------------------------------------

    def stamp(self, pts, half, clear, what):
        keep = self.keep
        for (px, py) in pts:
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

    def lay_roads(self):
        """A road from each of the region's gates to the gatehouse on the border it faces, seven
        wide, winding a little and straight through the border (Plan); and the trail, five wide,
        that rings the region out in its wilds and crosses every road."""
        for pts in self.plan.roads:
            self.stamp(pts, ROAD_HALF, CLEAR_OF_ROADS, ROAD)
        self.stamp(self.plan.trails[self.key], TRAIL_HALF, CLEAR_OF_TRAILS, TRAIL)

    # -- the borders between the zones --------------------------------------

    def lay_borders(self):
        """This block's half of the border along each line it ends on, from the sea at one end of
        the world to the sea at the other: a band BAND cells deep from the line, its face wandering
        a cell or two either way, of what closes in the biome each cell of it is (BORDERS: every one
        stops a shot; near the line that is as much the next block's as this one's). It is cut only
        where a road crosses, by a gatehouse: the way through, the road's width, paved with the
        gate's floor (this block's half of it is its zone's pad), and a tower either side of its
        mouth, standing TOWER_OUT cells out of the band's face. Across a gatehouse the band is
        GATE_BAND deep and straight. Nothing of it is the wilderness's to paint."""
        g, fixed = self.grid, self.fixed
        gate_span = ROAD_HALF + TOWER + 1
        for (axis, line, low, high) in self.borders:
            side = 1 if (self.x0 if axis == "x" else self.y0) == line else -1     # this block is the high side, or the low
            k = LINES.index(line)
            houses = [c["at"] for c in self.plan.crossings if c["axis"] == axis and c["line"] == line]
            wander = Noise(9.0, 1601 + 4 * k + 2 * (side > 0) + (axis == "y") * 16, 0, 0, SIZE, 100)
            t0, t1 = (self.y0, self.y1) if axis == "x" else (self.x0, self.x1)
            for t in range(t0, t1):
                if any(abs(t - h) <= gate_span for h in houses):
                    depth = GATE_BAND
                else:
                    w = int(round((wander.at(t, 40 * k + 20) - 0.5) * 4 * BAND_WANDER))
                    depth = BAND + max(-BAND_WANDER, min(BAND_WANDER, w))
                for i in range(depth):
                    a = line + i if side > 0 else line - 1 - i
                    x, y = (a, t) if axis == "x" else (t, a)
                    g[y - self.y0][x - self.x0] = BORDERS[self.theme(x, y)](i == depth - 1, self.crags.at(x, y))
                    fixed[y - self.y0][x - self.x0] = True
            # the gatehouses: the way through, and a tower either side of its mouth
            for h in houses:
                if not (t0 <= h < t1):
                    continue
                for t in range(h - ROAD_HALF - TOWER, h + ROAD_HALF + TOWER + 1):
                    way = abs(t - h) <= ROAD_HALF
                    deep = range(GATE_BAND) if way else range(GATE_BAND - TOWER_IN, GATE_BAND + TOWER_OUT)
                    for i in deep:
                        a = line + i if side > 0 else line - 1 - i
                        x, y = (a, t) if axis == "x" else (t, a)
                        g[y - self.y0][x - self.x0] = GATE_FLOOR if way else GATEHOUSE
                        fixed[y - self.y0][x - self.x0] = True

    # -- the places out in the wilds ----------------------------------------

    def rim_distance(self, x, y):
        return math.hypot(x - self.cx, y - self.cy) - self.disc

    def place_wilds(self):
        """The places to find in the wilds (realm_places.WILDS): each of the biome the ground is
        where it stands (so one of the next zone's now and then, toward its border), clear of the
        region, the borders, the gatehouses, the sea, the roads and each other; every other one
        beside the trail. Its cells are laid over the wilderness, which keeps its woods and loose
        rocks a few cells back from it."""
        g, fixed, keep = self.grid, self.fixed, self.keep
        seed0 = self.spec["col"] * 3 + self.spec["row"]
        trail = self.plan.trails[self.key]
        houses = []
        for c in self.plan.crossings:
            if self.key in (c["low"], c["high"]):
                houses.append((c["line"], c["at"]) if c["axis"] == "x" else (c["at"], c["line"]))
        kinds = {}
        for k in range(600):
            if len(self.wilds) >= WILDS:
                break
            seed = seed0 * 1000 + k
            beside_trail = k % 2 == 0
            if beside_trail:
                tx, ty = trail[int(h01(seed, 1, 3201) * (len(trail) - 1))]
                x, y = int(tx), int(ty)
            else:
                x = self.x0 + int(h01(seed, 2, 3201) * self.w)
                y = self.y0 + int(h01(seed, 3, 3201) * self.h)
            if not self.inside(x, y):
                continue
            biome = self.theme(x, y)
            kind, make = places.pick_wild(biome, seed)
            if kinds.get((biome, kind), 0) >= 2:
                continue
            canvas, r = make(seed)
            if beside_trail:
                # off the trail, on one side of it or the other, its edge a few cells from the trail's
                out = (r + TRAIL_HALF + 4) * (1 if h01(seed, 4, 3201) < 0.5 else -1)
                d = math.hypot(x - self.cx, y - self.cy) or 1.0
                x, y = int(round(x + (x - self.cx) / d * out)), int(round(y + (y - self.cy) / d * out))
            if not self.room_for(x, y, r, houses):
                continue
            kinds[(biome, kind)] = kinds.get((biome, kind), 0) + 1
            self.wilds.append((x, y, r, f"{biome} {kind}"))
            n = len(self.wilds)
            for (dx, dy), t in canvas.cells.items():
                px, py = x + dx, y + dy
                if not self.inside(px, py):
                    continue
                gx, gy = px - self.x0, py - self.y0
                if fixed[gy][gx] or keep[gy][gx] >= ROAD:
                    continue
                if keep[gy][gx] == FREE:
                    keep[gy][gx] = CLEAR
                if t is not None:
                    g[gy][gx] = t
                    fixed[gy][gx] = True
                    self.place[gy][gx] = n

    def room_for(self, x, y, r, houses):
        if self.rim_distance(x, y) < r + 8:
            return False
        if to_line(x, y) < r + BAND + BAND_WANDER + 4:
            return False
        if min(x, y, SIZE - 1 - x, SIZE - 1 - y) < r + 36:
            return False
        if any(math.hypot(x - hx, y - hy) < r + 26 for (hx, hy) in houses):
            return False
        if any(math.hypot(x - ox, y - oy) < r + orr + 10 for (ox, oy, orr, _) in self.wilds):
            return False
        k = r + 1
        for yy in range(y - k, y + k + 1):
            for xx in range(x - k, x + k + 1):
                if (xx - x) ** 2 + (yy - y) ** 2 <= k * k:
                    if not self.inside(xx, yy) or self.keep[yy - self.y0][xx - self.x0] >= ROAD:
                        return False
        return True

    # -- the wilderness -----------------------------------------------------

    def paint_wilderness(self):
        """Everything nothing else has claimed: the sea round the world and the strip along it, the
        roads and the trail in the road of the biome each cell of them is, and the biome's ground,
        its patches, and its woods in clumps (noise at scale 11 over a threshold that a second
        noise, at 60, lowers where the woods are thick and raises where the country is open), kept
        clear of the roads, the region, the borders and the places."""
        box = (self.x0, self.y0, self.x1, self.y1)
        shore, patches, clumps = Noise(23.0, 1301, *box), Noise(5.0, 1303, *box), Noise(11.0, 1305, *box)
        woods, kind = Noise(60.0, 1309, *box), Noise(3.0, 1307, *box)
        g, keep, fixed = self.grid, self.keep, self.fixed
        self.biomes = [[None] * self.w for _ in range(self.h)]
        coastal = self.spec["col"] != 1 or self.spec["row"] != 1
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
                        edge += (shore.at(x, y) - 0.5) * 14
                        if edge < 9:
                            g[gy][gx] = DEEP
                            continue
                        if edge < 17:
                            g[gy][gx] = WATER
                            continue
                biome = BIOMES[self.theme(x, y)]
                self.biomes[gy][gx] = biome
                if edge < 21:
                    g[gy][gx] = biome["coast"]
                    continue
                if keep[gy][gx] >= ROAD:
                    g[gy][gx] = biome["road"]
                    continue
                ground = biome["patch"] if patches.at(x, y) > biome["patch_at"] else biome["ground"]
                if keep[gy][gx] == FREE and edge > 27:
                    thick = biome["clump_at"] + (0.5 - woods.at(x, y)) * 0.4
                    if clumps.at(x, y) > thick and self.rim_distance(x, y) > CLEAR_OF_REGIONS and \
                            to_line(x, y) > BAND + BAND_WANDER + CLEAR_OF_BORDERS:
                        first, second = biome["clump"]
                        ground = first if kind.at(x, y) < 0.7 else second
                g[gy][gx] = ground

    def dress_roads(self):
        """What stands along the roads: a light every so often at the road's edge, by turns on one
        side and the other (lanterns through the graveyard's wilds, lamps elsewhere, closer
        together where it is dark), and banners both sides down the last of the way to a
        gatehouse."""
        g = self.grid
        n = 0
        for pts in self.plan.roads:
            last = None
            for i in range(0, len(pts) - 2, 4):
                (px, py), (qx, qy) = pts[i], pts[i + 2]
                if not self.inside(int(px), int(py)):
                    continue
                L = math.hypot(qx - px, qy - py) or 1.0
                nx, ny = -(qy - py) / L, (qx - px) / L
                near_gate = to_line(px, py) < GATE_STRAIGHT + 12
                biome = self.biomes[int(py) - self.y0][int(px) - self.x0]
                if biome is None:
                    continue
                tile, every = biome["light"]
                if near_gate:
                    tile, every = BANNER, 7
                if last is not None and math.hypot(px - last[0], py - last[1]) < every:
                    continue
                sides = (1, -1) if near_gate else ((1,) if n % 2 == 0 else (-1,))
                for side in sides:
                    x, y = int(round(px + nx * side * (ROAD_HALF + 3))), int(round(py + ny * side * (ROAD_HALF + 3)))
                    if not self.inside(x, y) or to_line(x, y) < GATE_BAND + TOWER_OUT + 3:
                        continue
                    gx, gy = x - self.x0, y - self.y0
                    if self.fixed[gy][gx] or self.keep[gy][gx] != CLEAR or g[gy][gx] not in WALKABLE:
                        continue
                    if not self.open_round(gx, gy, 2):
                        continue
                    g[gy][gx] = tile
                    last = (px, py)
                n += 1
        return n

    def open_round(self, gx, gy, k):
        for yy in range(gy - k, gy + k + 1):
            for xx in range(gx - k, gx + k + 1):
                if (xx, yy) != (gx, gy) and (not (0 <= xx < self.w and 0 <= yy < self.h) or self.grid[yy][xx] not in WALKABLE):
                    return False
        return True

    def scatter(self):
        """Loose props over the wilderness's open ground, each kept three cells or more from any
        other cover (as Arena.scatter keeps them) and off the roads and the places."""
        g, gap = self.grid, gm.SCATTER_GAP
        wanted = {}
        for gy in range(gap, self.h - gap):
            for gx in range(gap, self.w - gap):
                biome = self.biomes[gy][gx]
                if biome is None or self.keep[gy][gx] != FREE or g[gy][gx] not in WALKABLE:
                    continue
                x, y = gx + self.x0, gy + self.y0
                r = h01(x, y, 1501)
                for (tile, upto) in biome["loose"]:
                    if r < upto:
                        wanted[(gx, gy)] = (tile, h01(x, y, 1503))
                        break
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
                if any(self.fixed[y][x] and not self.place[y][x] for (x, y) in piece):
                    self.faults.append(f"{len(piece)} cells of the region round {min(piece)} are behind a choke")
                    stop = True
                    continue
                total += self.fill(piece)
            if stop:
                break
        else:
            self.faults.append("the wilderness still has chokes after six passes")
        changed = {}
        in_region = 0
        for y in range(self.h):
            for x in range(self.w):
                if self.grid[y][x] != before[y][x]:
                    if self.place[y][x]:
                        changed[self.place[y][x]] = changed.get(self.place[y][x], 0) + 1
                    elif self.fixed[y][x]:
                        in_region += 1
        if in_region:
            self.notes.append(f"{in_region} cells of the region, its gates or its borders were filled as too tight")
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

    def region(self):
        return dict(name=self.made.name, background=self.made.background, x=self.cx - self.x0, y=self.cy - self.y0,
                    radius=self.disc, **({"hub": True} if self.spec.get("hub") else {}))

    def stats(self):
        walk = sum(1 for row in self.grid for t in row if t in WALKABLE)
        gates = self.plan.gates_of(self.key)
        return f"{self.w}x{self.h}, {walk} open cells ({100.0 * walk / (self.w * self.h):.0f}%), " \
               f"{len(self.spawns)} spawns, {len(self.wilds)} places in its wilds, " \
               f"gates {', '.join(g['name'] + ' to ' + g['to'] for g in gates)}"

    def to_json(self):
        # The zone's own sky is its region's (what shows past its border, as at the edge of a
        # lobby's map), so its wilderness is graded as its region is
        return {
            "name": self.made.name,
            "background": self.made.background,
            "width": self.w,
            "height": self.h,
            "layers": [{"type": "grid", "data": [" ".join(str(t) for t in row) for row in self.grid]}],
            "spawnPoints": [{"x": x - self.x0, "y": y - self.y0} for (x, y) in self.spawns],
            "regions": [self.region()],
            "gates": self.plan.gates_of(self.key),
        }


def build_block(args):
    """One block of the world, start to finish: everything a zone's map is. A process's whole job
    (build): returns what the world is assembled from."""
    key, preview_dir = args
    t0 = time.time()
    b = Block(key)
    b.place_region()
    b.cut_gates()
    b.lay_roads()
    b.lay_borders()
    b.place_wilds()
    b.paint_wilderness()
    lights = b.dress_roads()
    props = b.scatter()
    filled = b.open_up()
    problems = b.check()
    if preview_dir:
        pads = [c for g in b.plan.gates_of(key) for c in map_audit.pad_cells(g)]
        preview(b.grid, [(x - b.x0, y - b.y0) for (x, y) in b.spawns], os.path.join(preview_dir, f"{key}.png"), pads)
        b.audit.picture(os.path.join(preview_dir, f"{key}_audit.png"), scale=2)
    line = f"realm/{key}.json: {b.stats()}; region {b.made_in:.0f}s, {lights} lights and banners, {props} props, " \
           f"{filled} cells filled, {time.time() - t0:.0f}s"
    return dict(key=key, grid=b.grid, spawns=b.spawns, region=b.region(), world_region=dict(
        b.region(), x=b.cx, y=b.cy), zone=b.to_json(), problems=problems, notes=[f"{key}: {n}" for n in b.notes],
        line=line, wilds=[(x - b.x0, y - b.y0, r, what) for (x, y, r, what) in b.wilds])


def build(keys, jobs, preview_dir):
    work = [(key, preview_dir) for key in keys]
    if jobs <= 1 or len(work) == 1:
        return [build_block(w) for w in work]
    import multiprocessing
    with multiprocessing.Pool(min(jobs, len(work))) as pool:
        return pool.map(build_block, work, chunksize=1)


def preview(grid, spawns, path, pads=()):
    """A pixel a cell, in each tile's colour (generate_maps' table, and the space deck's and the
    gatehouses'); spawn points black, a zone's pads magenta."""
    from PIL import Image
    colours = dict(gm.PREVIEW_COLOURS)
    colours.update({CIRCUIT: (36, 114, 110), VOID: (24, 20, 62), 28: (66, 56, 104), 18: (146, 232, 72),
                    12: (150, 110, 60), 13: (178, 192, 208), 19: (255, 104, 182), 41: (120, 190, 240)})
    h, w = len(grid), len(grid[0])
    img = Image.new("RGB", (w, h))
    px = img.load()
    for y in range(h):
        row = grid[y]
        for x in range(w):
            px[x, y] = colours.get(row[x], (255, 0, 255))
    for (x, y) in pads:
        px[x, y] = (230, 40, 200)
    for (x, y) in spawns:
        px[x, y] = (0, 0, 0)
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
        for n in b["notes"]:
            print(f"  note: {n}")
        problems += b["problems"]
    print(f"{len(blocks)} zones made and checked in {time.time() - t0:.0f}s")
    if args.only:
        for p in problems:
            print(f"  PROBLEM: {p}")
        if args.out and os.path.abspath(args.out) != os.path.join(ROOT, "worlds"):
            for b in blocks:
                write(os.path.join(args.out, "realm", f"{b['key']}.json"), b["zone"])
        sys.exit(1 if problems else 0)
    # the world: the nine blocks side by side
    by_key = {b["key"]: b for b in blocks}
    world = []
    for row in range(3):
        parts = [by_key[BY_CELL[(col, row)]["key"]]["grid"] for col in range(3)]
        for y in range(len(parts[0])):
            world.append(parts[0][y] + parts[1][y] + parts[2][y])
    spawns = [p for s in REGIONS for p in by_key[s["key"]]["spawns"]]
    if len(world) != SIZE or any(len(r) != SIZE for r in world):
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
            write(os.path.join(out, "realm", f"{s['key']}.json"), by_key[s["key"]]["zone"])


if __name__ == "__main__":
    main()
