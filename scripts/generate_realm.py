#!/usr/bin/env python3
"""Generate the MMO's world, The Realm (worlds/the_realm.json): one world of nine regions, each
the ground of a theme of characters, joined by wilderness.

    python3 scripts/generate_realm.py                    # writes worlds/the_realm.json
    python3 scripts/generate_realm.py --check            # only checks it, writes nothing
    python3 scripts/generate_realm.py --preview /tmp/realm   # also a picture of it, and its audit's

No dependencies; --preview needs Pillow. It takes a minute or two: the room-to-walk rules are
measured over the whole world, nearly a million cells, in plain Python.

The world is 960 cells square, the regions on a three-by-three grid of blocks 300 cells across:

    The Tundra (snow)          The Wildwood (sky)       The Archipelago (sea)
    The Necropolis (night)     The Citadel (the hub)    The Colony (space)
    The Cinderlands (volcano)  The Dunes (desert)       The Acropolis (sky)

  * Six regions are the big maps' own arenas, made by scripts/generate_maps.py's generators and
    cut out of them with a rim of their own border (the Wildwood's forest, the Archipelago's sea,
    the Tundra's pines, the Cinderlands' moat of lava and basalt, the Necropolis's wall and dark
    wood, the Dunes' mesas); the Colony is the_colony.json's deck, floating in its own pit of
    open space. Each is the same map its theme's characters fight on, as big as it is there.
  * Two are new: the Citadel, a walled town round a fountain with a moat and four gates, where
    everyone arrives (the castle's characters, the medieval dozen, had no ground); and the
    Acropolis, a temple and broken colonnades on a plateau ringed by cliffs (Greek myth's).
  * A region is entered by its gates, a way nine cells wide through its rim (seven planks over
    water, a deck seven wide over open space) facing each neighbour on the grid, and a road seven
    wide winds from each gate to the facing gate of the next region: a ring of roads round the
    Citadel and four from its gates.
  * The wilderness between them takes the look of the nearest region (snowfields and pines by
    the Tundra, ash and burnt trees by the Cinderlands, sand and mesas by the Dunes...), its
    borders wandering with noise: clumps of its trees or rock to go round, ponds (lava pools by
    the volcano, frozen ones by the Tundra), loose rocks and props, and the sea all round.

The regions are written into the map as discs (`regions`: a name, the background the client
grades it by, the middle and the radius, and which is the hub), which is how the server knows
where to put a player arriving (the hub) or coming back from a death (the region they fell in,
or the one nearest), and how the client knows which region a player stands in: the light, the
weather and the name on the HUD follow it (design/mmo.md).

Checked before writing, as WorldMapsTest's rules check the lobby maps: every spawn point on open
ground with open ground two cells all round it, all open ground one region, and room to walk and
to fight everywhere (scripts/map_audit.py: no gap or path under three cells wide, nothing of any
size reached only by a way under five).
"""

import argparse
import json
import math
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import generate_maps as gm  # noqa: E402
import map_audit  # noqa: E402
from generate_maps import (  # noqa: E402
    Arena, canon, h01, sym8, horseshoe, knot, bar, on_axis, on_diagonal, near_any, backs, to_edge,
    off_the_ways, ring_cell,
    GRASS, WATER, SAND, STONE, WALL, TREE, PATH, DEEP, SNOW, ICE, FLOWERS, DIRT, COBBLE, CLIFF,
    RUINS, BUSH, ROCK, MUSHROOM, PALM, PINE, SNOWMAN, PLANKS, LAVA, MOUNTAIN, ASH, CINDER,
    CHARRED_TREE, MAGMA_ROCK, DEAD_GRASS, TOMBSTONE, DEAD_TREE, LANTERN, DUNE, CACTUS, MESA, BONES,
    CYPRESS, CORAL)
from map_audit import WALKABLE, POOLS  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

CIRCUIT, VOID = 16, 17

BLOCK = 300                    # a region's block of the grid
MARGIN = 30                    # the sea round the three-by-three blocks
SIZE = 3 * BLOCK + 2 * MARGIN  # 960
ROAD_HALF = 3                  # a road is seven cells wide
CLEAR_OF_ROADS = 9             # nothing grows within this of a road's middle
CLEAR_OF_REGIONS = 10          # nor this close to a region's rim


def centre_of(col, row):
    return (MARGIN + BLOCK * col + BLOCK // 2, MARGIN + BLOCK * row + BLOCK // 2)


# ---------------------------------------------------------------------------
# Smooth noise over the whole world, its lattice worked out once
# ---------------------------------------------------------------------------

class Noise:
    """Value noise in [0, 1) at (x, y), smooth between lattice points `scale` cells apart, as
    generate_maps.noise is; the lattice is drawn once, so a cell costs a few multiplications."""

    def __init__(self, scale, salt, size=SIZE):
        self.scale = scale
        n = int(size / scale) + 3
        self.lat = [[h01(i, j, salt) for i in range(n)] for j in range(n)]

    def at(self, x, y):
        fx, fy = x / self.scale, y / self.scale
        ix, iy = int(fx), int(fy)
        tx, ty = fx - ix, fy - iy
        tx, ty = tx * tx * (3 - 2 * tx), ty * ty * (3 - 2 * ty)
        r0, r1 = self.lat[iy], self.lat[iy + 1]
        return (r0[ix] * (1 - tx) + r0[ix + 1] * tx) * (1 - ty) + (r1[ix] * (1 - tx) + r1[ix + 1] * tx) * ty


# ---------------------------------------------------------------------------
# The two new regions
# ---------------------------------------------------------------------------

def citadel():
    """The hub: a town inside a wall, a moat round it and four gates on the axes; a plaza with a
    fountain in the middle, avenues out to the gates and along the diagonals, a ring road inside
    the wall, and between them city blocks on a grid of streets five cells wide: in each a house,
    a hall filling the block, a garden with a tree, or a yard with a well."""
    m = Arena("The Citadel", None, 240, 92, "sky")
    R = m.radius
    STREETS = 16   # a block of eleven cells and the street beside it, both ways

    def block_of(a, b):
        """Which block a canonical offset is in and where in it (0..10 each way), or None on a
        street: blocks eleven cells across from a cell past the axis avenue's edge (so the avenue
        and its pavements are nine wide), a street five wide after each."""
        if a < 5:
            return None
        ua, ub = (a - 5) % STREETS, (b - 5) % STREETS
        if ua > 10 or ub > 10:
            return None
        return ((a - 5) // STREETS, (b - 5) // STREETS, ua, ub)

    def fn(dx, dy, d):
        a, b = canon(dx, dy)
        if d > R + 2.5:
            return WATER                      # the moat
        if d > R:
            return WALL                       # the town's wall
        if d <= 4.6:
            return WATER                      # the fountain
        if d <= 22:
            # the plaza, a lantern at each of eight points round the fountain
            if (a, b) in ((0, 13), (9, 9)):
                return LANTERN
            return COBBLE
        if on_axis(a, 3) or on_diagonal(a, b, 4):
            return COBBLE                     # the avenues
        if d > R - 5:
            return GRASS                      # the green under the wall
        if d > R - 13:
            return COBBLE                     # the ring road
        s = block_of(a, b)
        if s is None:
            return COBBLE                     # a street
        i, j, ua, ub = s
        # a block is built on only if the whole of it is clear of the plaza, the diagonal avenue
        # (five cells of street at least between them) and the ring road
        a0, b0 = 5 + i * STREETS, 5 + j * STREETS
        if math.hypot(a0, b0) < 27 or math.hypot(a0 + 11, b0 + 11) > R - 18 or b0 - (a0 + 10) < 10:
            return STONE
        kind = h01(i, j, 811)
        if kind < 0.55:
            # a house, two cells in from the block's edge all round
            return WALL if 2 <= ua <= 8 and 2 <= ub <= 8 else STONE
        if kind < 0.70:
            return WALL                       # a hall, the whole block
        if kind < 0.86:
            # a garden: a lawn with a tree in the middle of it
            return TREE if (ua, ub) == (5, 5) else GRASS
        # a yard, with a well in it
        return WATER if (ua, ub) == (5, 5) else STONE

    m.paint(fn)
    m.open_up(WALL)
    m.place_spawns([(12, 22.5), (18, 10), (18, 35), (R - 9, 10), (R - 9, 35), (R - 9, 22.5)])
    return m


def acropolis():
    """Greek myth's ground: a temple on a plateau, ringed by cliffs. The temple stands in the
    middle, a floor of stone inside a colonnade with its columns four cells apart; sacred ways of
    flagstones run out on the axes; round it, rings of broken columns about pools, cypress groves
    open to the middle, outcrops of rock, and meadow flowers."""
    m = Arena("The Acropolis", None, 240, 96, "sky")
    R = m.radius
    T = 15                                         # the temple's floor, from its middle to its edge
    rings = sym8([(32, 32), (16, 56), (40, 64)])     # broken colonnades round a pool
    groves = sym8([(18, 36), (8, 78), (48, 58)])
    outcrops = sym8([(28, 46), (12, 64), (54, 54)])
    cypresses = sym8([(6, 26), (24, 80)])

    def fn(dx, dy, d):
        a, b = canon(dx, dy)
        if d > R:
            return CLIFF
        # the temple: its floor, columns along its edge four cells apart, and its altar
        if b <= T:
            if b == T and a % 4 == 1:
                return RUINS
            if (a, b) == (0, 0):
                return RUINS
            return STONE
        # the sacred ways, five flagstones wide, and a ring of them round the temple
        if on_axis(a, 2) or (T + 5 <= b <= T + 8 and d <= 34):
            return STONE
        if d > R - 3:
            return GRASS
        # rings of broken columns round a pool: columns standing on a ring with gaps of three or
        # more between them (a column, then an arc of nothing), a wide way in from the middle, and
        # a floor of flagstones round the pool six cells across
        e = to_edge(dx, dy, rings)
        if e <= 2.6:
            return WATER
        if e <= 11.6:
            if ring_cell(dx, dy, rings, 10.0, 0.6, gaps=(180,), gap_w=80) and \
                    ring_cell(dx, dy, rings, 10.0, 0.6, gaps=(-105, -70, -35, 0, 35, 70, 105), gap_w=20):
                return RUINS
            return STONE if e <= 8.6 else GRASS
        if horseshoe(dx, dy, groves, 4.5, 150):
            return CYPRESS
        k = knot(dx, dy, outcrops)
        if k:
            return CLIFF if k == 1 else GRASS
        if near_any(dx, dy, cypresses, 0.9):
            return CYPRESS
        if 26 < d < R - 6 and off_the_ways(a, b, d, R) and to_edge(dx, dy, rings + groves + outcrops) > 11:
            # olive woods (cypress, the darker trees of the south) in solid clumps
            if gm.noise(a, b, 7.0, 913) > 0.80:
                return CYPRESS
        if gm.noise(a, b, 4.0, 917) > 0.78:
            return FLOWERS
        return GRASS

    def loose(a, b, d):
        r = h01(a, b, 919)
        if 24 < d < R - 4:
            return RUINS if r < 0.006 else ROCK if r < 0.012 else BUSH if r < 0.016 else None
        return None

    m.paint(fn)
    m.scatter({GRASS, FLOWERS}, loose)
    m.open_up(CYPRESS)
    m.place_spawns([(11, 22.5), (24, 8), (40, 22.5), (60, 30), (72, 12), (86, 26)])
    return m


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


# ---------------------------------------------------------------------------
# What each region is, and what grows round it
# ---------------------------------------------------------------------------

# rim: how much of its border is kept round its arena; gate: what its gates are made of (a tile,
# or one for each tile of the rim it passes through); half: half its gates' width; biome: the
# wilderness round it
REGIONS = [
    dict(key="tundra", make=gm.tundra, col=0, row=0, rim=8, gate=SNOW, half=4, biome="snow"),
    dict(key="wildwood", make=gm.wildwood, col=1, row=0, rim=8, gate=PATH, half=4, biome="meadow"),
    dict(key="archipelago", make=gm.archipelago, col=2, row=0, rim=8, gate=PLANKS, half=3, biome="beach"),
    dict(key="necropolis", make=gm.necropolis, col=0, row=1, rim=8, gate=COBBLE, half=4, biome="grave"),
    dict(key="citadel", make=citadel, col=1, row=1, rim=8, gate={WALL: COBBLE, WATER: PLANKS}, half=4,
         biome="farm", hub=True),
    dict(key="colony", make=Colony, col=2, row=1, rim=10, gate=CIRCUIT, half=3, biome="badlands"),
    dict(key="cinderlands", make=gm.cinderlands, col=0, row=2, rim=8, gate=ASH, half=4, biome="ash"),
    dict(key="dunes", make=gm.dunes, col=1, row=2, rim=8, gate=STONE, half=4, biome="desert"),
    dict(key="acropolis", make=acropolis, col=2, row=2, rim=8, gate=STONE, half=4, biome="olive"),
]

# The wilderness, by the region it is nearest: its ground, the patches in it (and how often), what
# grows in clumps (and how thickly: the noise over which it does), its loose props (each with its
# chance a cell), its roads, and its ponds (None: none)
BIOMES = {
    "meadow": dict(ground=GRASS, patch=FLOWERS, patch_at=0.80, clump=(TREE, BUSH), clump_at=0.70,
                   loose=((ROCK, 0.004), (BUSH, 0.008), (TREE, 0.011), (MUSHROOM, 0.012)), road=PATH, pond=WATER),
    "farm": dict(ground=GRASS, patch=DIRT, patch_at=0.83, clump=(TREE, BUSH), clump_at=0.76,
                 loose=((BUSH, 0.005), (ROCK, 0.008), (TREE, 0.010)), road=PATH, pond=WATER),
    "snow": dict(ground=SNOW, patch=ICE, patch_at=0.82, clump=(PINE, PINE), clump_at=0.70,
                 loose=((ROCK, 0.004), (PINE, 0.008), (SNOWMAN, 0.009)), road=PATH, pond=ICE),
    "beach": dict(ground=SAND, patch=GRASS, patch_at=0.72, clump=(PALM, BUSH), clump_at=0.76,
                  loose=((ROCK, 0.004), (PALM, 0.009), (CORAL, 0.010)), road=PATH, pond=WATER),
    "grave": dict(ground=DEAD_GRASS, patch=DIRT, patch_at=0.84, clump=(DEAD_TREE, CYPRESS), clump_at=0.72,
                  loose=((TOMBSTONE, 0.005), (DEAD_TREE, 0.009), (ROCK, 0.011)), road=COBBLE, pond=None),
    "badlands": dict(ground=DIRT, patch=GRASS, patch_at=0.74, clump=(MOUNTAIN, MOUNTAIN), clump_at=0.75,
                     loose=((ROCK, 0.007), (BUSH, 0.010)), road=PATH, pond=None),
    "ash": dict(ground=CINDER, patch=ASH, patch_at=0.76, clump=(CHARRED_TREE, CHARRED_TREE), clump_at=0.73,
                loose=((MAGMA_ROCK, 0.004), (CHARRED_TREE, 0.008), (ROCK, 0.010)), road=ASH, pond=LAVA),
    "desert": dict(ground=DUNE, patch=SAND, patch_at=0.74, clump=(MESA, MESA), clump_at=0.76,
                   loose=((CACTUS, 0.006), (BONES, 0.009), (ROCK, 0.011)), road=SAND, pond=WATER),
    "olive": dict(ground=GRASS, patch=FLOWERS, patch_at=0.78, clump=(CYPRESS, CYPRESS), clump_at=0.74,
                  loose=((RUINS, 0.003), (ROCK, 0.006), (CYPRESS, 0.010)), road=STONE, pond=WATER),
}

# What a lantern stands beside: a grave biome's road is lit every so often
LANTERN_EVERY = 18


# ---------------------------------------------------------------------------
# The realm
# ---------------------------------------------------------------------------

class Realm:
    def __init__(self):
        self.size = SIZE
        self.grid = [[DEEP] * SIZE for _ in range(SIZE)]
        self.spawns = []
        self.regions = []          # (spec, made, centre (x, y), arena radius, disc radius)
        self.faults = []
        self.fixed = [[False] * SIZE for _ in range(SIZE)]   # cells the wilderness leaves alone
        self.road = [[0] * SIZE for _ in range(SIZE)]        # 2 on a road, 1 within reach of one

    # -- the regions --------------------------------------------------------

    def place_regions(self):
        for spec in REGIONS:
            t = time.time()
            made = spec["make"]()
            cx, cy = centre_of(spec["col"], spec["row"])
            R = made.radius
            disc = R + spec["rim"]
            c = made.c
            for dy in range(-disc, disc + 1):
                for dx in range(-disc, disc + 1):
                    if dx * dx + dy * dy <= disc * disc:
                        self.grid[cy + dy][cx + dx] = made.grid[c + dy][c + dx]
                        self.fixed[cy + dy][cx + dx] = True
            for (sx, sy) in made.spawns:
                if math.hypot(sx - c, sy - c) <= R:
                    self.spawns.append((cx + sx - c, cy + sy - c))
            self.regions.append((spec, made, (cx, cy), R, disc))
            print(f"  {made.name}: {time.time() - t:.1f}s")

    def gate_directions(self, spec):
        """Each way out of a region: toward each of its neighbours on the grid."""
        out = []
        for (ox, oy) in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            col, row = spec["col"] + ox, spec["row"] + oy
            if 0 <= col < 3 and 0 <= row < 3:
                out.append((ox, oy))
        return out

    def cut_gates(self):
        """A way through each region's rim toward each neighbour: from a little inside its arena
        out past the rim, nine cells wide (seven over water or space), of the region's own road."""
        self.gates = {}
        for (spec, made, (cx, cy), R, disc) in self.regions:
            gate, half = spec["gate"], spec["half"]
            for (ux, uy) in self.gate_directions(spec):
                for d in range(R - 14, disc + 4):
                    for t in range(-half, half + 1):
                        x, y = cx + ux * d - uy * t, cy + uy * d + ux * t
                        cur = self.grid[y][x]
                        # inside the arena only what stands in the way goes; through the rim and a
                        # few cells past it, all of it is the gate
                        if d > R or cur not in WALKABLE:
                            self.grid[y][x] = gate.get(cur, gate[WALL]) if isinstance(gate, dict) else gate
                        self.fixed[y][x] = True
                # where the road from this gate starts: just past the end of the gate
                self.gates[(spec["key"], ux, uy)] = (cx + ux * (disc + 3), cy + uy * (disc + 3))

    # -- the roads ----------------------------------------------------------

    def lay_roads(self):
        """A road from each gate to the facing gate of the next region, seven wide, winding a
        little: a cubic curve that leaves each gate straight out of it."""
        by_key = {spec["key"]: spec for (spec, _, _, _, _) in self.regions}
        done = set()
        self.road_lines = []
        for (spec, _, _, _, _) in self.regions:
            for (ux, uy) in self.gate_directions(spec):
                other = next(s for s in by_key.values() if s["col"] == spec["col"] + ux and s["row"] == spec["row"] + uy)
                pair = tuple(sorted((spec["key"], other["key"])))
                if pair in done:
                    continue
                done.add(pair)
                p0 = self.gates[(spec["key"], ux, uy)]
                p3 = self.gates[(other["key"], -ux, -uy)]
                length = math.hypot(p3[0] - p0[0], p3[1] - p0[1])
                # a sideways wander, the same each run
                swing = (h01(len(done), 7, 331) - 0.5) * 0.5 * length
                p1 = (p0[0] + ux * length / 3 - uy * swing, p0[1] + uy * length / 3 + ux * swing)
                p2 = (p3[0] - ux * length / 3 - uy * swing, p3[1] - uy * length / 3 + ux * swing)
                pts = []
                steps = int(length * 2)
                for i in range(steps + 1):
                    t = i / steps
                    u = 1 - t
                    x = u ** 3 * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t ** 3 * p3[0]
                    y = u ** 3 * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t ** 3 * p3[1]
                    pts.append((x, y))
                self.road_lines.append(pts)
                for (x, y) in pts:
                    self.stamp_road(x, y)

    def stamp_road(self, px, py):
        reach = CLEAR_OF_ROADS
        for y in range(int(py) - reach, int(py) + reach + 2):
            for x in range(int(px) - reach, int(px) + reach + 2):
                if 0 <= x < SIZE and 0 <= y < SIZE:
                    d = math.hypot(x - px, y - py)
                    if d <= ROAD_HALF + 0.5:
                        self.road[y][x] = 2
                    elif d <= reach and self.road[y][x] == 0:
                        self.road[y][x] = 1

    # -- the wilderness -----------------------------------------------------

    def biome_at(self, x, y, noises):
        """The biome of the region whose rim is nearest, give or take the noise that makes their
        borders wander: two octaves, a broad one that pushes a border tens of cells either way and a
        fine one that frays it."""
        best, best_d = None, 1e9
        for k, (spec, _, (cx, cy), _, disc) in enumerate(self.regions):
            d = math.hypot(x - cx, y - cy) - disc
            if d > best_d + 150:
                continue
            broad, fine = noises[k]
            d += (broad.at(x, y) - 0.5) * 120 + (fine.at(x, y) - 0.5) * 30
            if d < best_d:
                best, best_d = spec["biome"], d
        return best

    def rim_distance(self, x, y):
        return min(math.hypot(x - cx, y - cy) - disc for (_, _, (cx, cy), _, disc) in self.regions)

    def paint_wilderness(self):
        noises = [(Noise(70.0, 1201 + k), Noise(17.0, 1251 + k)) for k in range(len(self.regions))]
        shore = Noise(23.0, 1301)
        patches = Noise(5.0, 1303)
        clumps = Noise(11.0, 1305)
        # where the woods are thick and where the country is open
        woods = Noise(60.0, 1309)
        kind = Noise(3.0, 1307)
        g, road, fixed = self.grid, self.road, self.fixed
        self.biomes = [[None] * SIZE for _ in range(SIZE)]
        for y in range(SIZE):
            for x in range(SIZE):
                if fixed[y][x]:
                    continue
                edge = min(x, y, SIZE - 1 - x, SIZE - 1 - y) + (shore.at(x, y) - 0.5) * 14
                biome = BIOMES[self.biome_at(x, y, noises)]
                self.biomes[y][x] = biome
                if edge < 9:
                    g[y][x] = DEEP
                    continue
                if edge < 17:
                    g[y][x] = WATER
                    continue
                if road[y][x] == 2:
                    g[y][x] = biome["road"]
                    continue
                ground = biome["patch"] if patches.at(x, y) > biome["patch_at"] else biome["ground"]
                thick = biome["clump_at"] + (0.5 - woods.at(x, y)) * 0.3
                if road[y][x] == 0 and edge > 24 and clumps.at(x, y) > thick and \
                        self.rim_distance(x, y) > CLEAR_OF_REGIONS:
                    first, second = biome["clump"]
                    ground = first if kind.at(x, y) < 0.7 else second
                g[y][x] = ground

    def dig_ponds(self):
        """A few ponds of each biome's water (frozen by the Tundra, lava by the volcano) where the
        wilderness is widest: well clear of the roads, the regions and the sea."""
        g, road = self.grid, self.road
        placed = 0
        for k in range(400):
            x = int(80 + h01(k, 1, 1401) * (SIZE - 160))
            y = int(80 + h01(k, 2, 1401) * (SIZE - 160))
            biome = self.biomes[y][x]
            if biome is None or biome["pond"] is None:
                continue
            r = 5 + h01(k, 3, 1401) * 8
            if self.rim_distance(x, y) < r + 18:
                continue
            if any(road[yy][xx] for yy in range(int(y - r - 6), int(y + r + 7), 3)
                   for xx in range(int(x - r - 6), int(x + r + 7), 3)):
                continue
            wobble = Noise(4.0, 1411 + k, size=int(2 * r + 20))
            for yy in range(int(y - r - 4), int(y + r + 5)):
                for xx in range(int(x - r - 4), int(x + r + 5)):
                    e = math.hypot(xx - x, yy - y) + (wobble.at(xx - x + r + 6, yy - y + r + 6) - 0.5) * 6
                    if e <= r and not self.fixed[yy][xx]:
                        g[yy][xx] = biome["pond"]
            placed += 1
            if placed >= 26:
                break
        return placed

    def light_grave_roads(self):
        """Lanterns along the roads through the graveyard's wilderness, at the road's edge."""
        g = self.grid
        n = 0
        for pts in self.road_lines:
            for i in range(0, len(pts) - 2, LANTERN_EVERY * 2):
                (x0, y0), (x1, y1) = pts[i], pts[i + 2]
                L = math.hypot(x1 - x0, y1 - y0) or 1
                nx, ny = -(y1 - y0) / L, (x1 - x0) / L
                for side in (1, -1):
                    x, y = int(round(x0 + nx * side * (ROAD_HALF + 3))), int(round(y0 + ny * side * (ROAD_HALF + 3)))
                    if self.biomes[y][x] is BIOMES["grave"] and not self.fixed[y][x] and g[y][x] in WALKABLE and \
                            self.road[y][x] == 1:
                        g[y][x] = LANTERN
                        n += 1
        return n

    def scatter(self):
        """Loose props over the wilderness's open ground, each kept three cells or more from any
        other cover (as Arena.scatter keeps them) and off the roads."""
        g, gap = self.grid, gm.SCATTER_GAP
        wanted = {}
        for y in range(gap, SIZE - gap):
            for x in range(gap, SIZE - gap):
                biome = self.biomes[y][x]
                if biome is None or self.road[y][x] or g[y][x] not in WALKABLE:
                    continue
                r = h01(x, y, 1501)
                for (tile, upto) in biome["loose"]:
                    if r < upto:
                        wanted[(x, y)] = (tile, h01(x, y, 1503))
                        break
        placed = 0
        for (x, y), (tile, draw) in wanted.items():
            ok = True
            for oy in range(-gap, gap + 1):
                for ox in range(-gap, gap + 1):
                    if (ox, oy) == (0, 0):
                        continue
                    if g[y + oy][x + ox] not in WALKABLE:
                        ok = False
                    other = wanted.get((x + ox, y + oy))
                    if other is not None and other[1] >= draw:
                        ok = False
            if ok:
                g[y][x] = tile
                placed += 1
        return placed

    def open_up(self):
        """As Arena.open_up does for a map: ground too narrow to walk becomes the cover beside it,
        and ground nobody can reach becomes the cover round it, until neither finds anything. Then
        the audit: a meadow the woods have closed in, reached only by a way under five cells wide
        (or only past two corners), becomes wood too. The regions came already made to the rules,
        so a choke inside one is a fault, not something to fill."""
        total = 0
        for _ in range(6):
            while True:
                n = map_audit.fill_tight(self.grid) + map_audit.fill_side_rooms(self.grid, 60)
                n += map_audit.fill_stranded(self.grid, 200)
                total += n
                if n == 0:
                    break
            audit = map_audit.Audit(self.grid, self.spawns)
            pieces = audit.cut_off + map_audit.components(list(audit.tight), diagonal=False)
            if not pieces:
                return total
            for piece in pieces:
                if any(self.fixed[y][x] for (x, y) in piece):
                    self.faults.append(f"{len(piece)} cells of a region round {min(piece)} are behind a choke")
                    continue
                total += self.fill(piece)
            if self.faults:
                return total
        self.faults.append("the wilderness still has chokes after six passes")
        return total

    def fill(self, piece):
        """Ground becomes the cover most of the cells round it are."""
        g, inside = self.grid, set(piece)
        count = {}
        for (x, y) in piece:
            for oy in (-1, 0, 1):
                for ox in (-1, 0, 1):
                    p = (x + ox, y + oy)
                    if p not in inside:
                        t = g[p[1]][p[0]]
                        if t not in WALKABLE and t not in POOLS:
                            count[t] = count.get(t, 0) + 1
        if not count:
            return 0
        t = min(count, key=lambda t: (-count[t], t))
        for (x, y) in piece:
            g[y][x] = t
        return len(piece)

    # -- checks and output --------------------------------------------------

    def check(self):
        g = self.grid
        problems = list(self.faults)
        # open ground a cell all round every spawn point (the Colony's pods, drawn by hand, have
        # no more than that; every other region's spawns have two)
        for (x, y) in self.spawns:
            if not all(g[y + oy][x + ox] in WALKABLE for oy in (-1, 0, 1) for ox in (-1, 0, 1)):
                problems.append(f"spawn ({x},{y}) has no open ground a cell all round it")
        hubs = [r for r in self.regions if r[0].get("hub")]
        if len(hubs) != 1:
            problems.append(f"{len(hubs)} hubs: there must be one, where everyone arrives")
        else:
            (_, _, (cx, cy), R, _) = hubs[0]
            if not any(math.hypot(x - cx, y - cy) <= R for (x, y) in self.spawns):
                problems.append("no spawn points in the hub")
        for (spec, made, (cx, cy), R, _) in self.regions:
            if not any(math.hypot(x - cx, y - cy) <= R for (x, y) in self.spawns):
                problems.append(f"no spawn points in {made.name}")
        problems += map_audit.Audit(g, self.spawns).problems()
        return problems

    def stats(self):
        g = self.grid
        walk = sum(1 for row in g for t in row if t in WALKABLE)
        return f"{SIZE}x{SIZE}, {walk} open cells ({100.0 * walk / (SIZE * SIZE):.0f}%), " \
               f"{len(self.regions)} regions, {len(self.spawns)} spawns"

    def to_json(self):
        return {
            "name": "The Realm",
            "background": "sky",
            "width": SIZE,
            "height": SIZE,
            "layers": [{"type": "grid", "data": [" ".join(str(t) for t in row) for row in self.grid]}],
            "spawnPoints": [{"x": x, "y": y} for (x, y) in self.spawns],
            "regions": [
                dict(name=made.name, background=made.background, x=cx, y=cy, radius=disc,
                     **({"hub": True} if spec.get("hub") else {}))
                for (spec, made, (cx, cy), _, disc) in self.regions
            ],
        }


def build():
    realm = Realm()
    t0 = time.time()
    print("regions:")
    realm.place_regions()
    realm.cut_gates()
    realm.lay_roads()
    print(f"roads laid: {time.time() - t0:.1f}s")
    realm.paint_wilderness()
    print(f"wilderness painted: {time.time() - t0:.1f}s")
    print(f"ponds: {realm.dig_ponds()}, lanterns: {realm.light_grave_roads()}, props: {realm.scatter()}")
    filled = realm.open_up()
    print(f"opened up ({filled} cells filled): {time.time() - t0:.1f}s")
    return realm


def preview(realm, out):
    """A pixel a cell, in each tile's colour (generate_maps' table, and the space deck's)."""
    from PIL import Image
    colours = dict(gm.PREVIEW_COLOURS)
    colours.update({CIRCUIT: (36, 114, 110), VOID: (24, 20, 62), 28: (66, 56, 104), 18: (146, 232, 72)})
    img = Image.new("RGB", (SIZE, SIZE))
    px = img.load()
    for y in range(SIZE):
        row = realm.grid[y]
        for x in range(SIZE):
            px[x, y] = colours.get(row[x], (255, 0, 255))
    for (x, y) in realm.spawns:
        px[x, y] = (0, 0, 0)
    img.save(os.path.join(out, "the_realm.png"))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", action="store_true", help="check the world, write nothing")
    ap.add_argument("--preview", help="also write a picture of the world, and of its audit, here")
    args = ap.parse_args()
    realm = build()
    t = time.time()
    problems = realm.check()
    print(f"the_realm.json: {realm.stats()} (checked in {time.time() - t:.0f}s)")
    for p in problems:
        print(f"  PROBLEM: {p}")
    if args.preview:
        os.makedirs(args.preview, exist_ok=True)
        preview(realm, args.preview)
        map_audit.Audit(realm.grid, realm.spawns).picture(os.path.join(args.preview, "the_realm_audit.png"), scale=1)
    if problems:
        sys.exit(1)
    if not args.check:
        path = os.path.join(ROOT, "worlds", "the_realm.json")
        with open(path, "w") as f:
            json.dump(realm.to_json(), f, indent=2)
            f.write("\n")
        print(f"wrote {path} ({os.path.getsize(path) // 1024} KB)")


if __name__ == "__main__":
    main()
