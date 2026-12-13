#!/usr/bin/env python3
"""What is built in the MMO's world (scripts/generate_realm.py, which lays it out): the five regions
made for it, the Citadel (a walled town of four quarters), the Acropolis (a temple city on a plateau),
the Hollow (a crooked town under a castle), the Tangle (a stilt-town of decks round a great tree on
a lagoon) and the Aerie (an eyrie-town on a summit above the cloud), and the places out in the wilds
of every zone, a kit of them for each biome (a farmstead, a hunters' camp, a stone circle, a lake, a
ruined fort...), so that the wilderness is somewhere to go and somewhere to fight rather than noise.

    python3 scripts/realm_places.py --preview /tmp/places          # the towns and one of every
                                                                   # place in the wilds
    python3 scripts/realm_places.py --preview /tmp/places citadel  # only the Citadel

Everything is drawn on a `Canvas`, cells by their offset from its middle, with the few shapes a
town is made of (`rect`, `building`, `mass`, `court`, `ring`...). Everything is made to the maps'
two rules (scripts/map_audit.py): no gap under three cells, nothing of any size behind a way under
five. So cover either touches other cover (a crate against a wall, a row of stalls) or stands three
cells or more from it, and every lane, gate and door is five wide. A region ends on
map_audit.fill_tight, which says how much it had to fill: a place that needed any was drawn wrong.

A building is a mass of blocks: a ring of its walls (HOUSE, HALL, MARBLE, CASTLE) round a core of
its roof a storey higher (ROOF, SLATE_ROOF), so its roof steps up from its eaves; THATCH is a
cottage's, all one height (scripts/CLAUDE.md, *Tile Sprites*).

Three of each town's buildings are marked, a shop, a tavern and a bank, which players walk into
(design/mmo.md, *Buildings*): `door` puts a door before one (threshold on the street before its +x
or +y face, its sign beside it, a light on its other side) and says where it is, and
`marked_building` stands a building with its door (generate_realm.py builds the arenas' with it).
The Citadel's are its market's warehouse and guildhall and a house across the street from the
square; the Acropolis's the great temple, a stoa of the agora and a villa; the Hollow's the inn on its
square, a house in a row of the old town and the castle's gatehouse; the Tangle's the floating market's
hall, a longhouse and the vault under the Great Tree; the Aerie's a house of the Mews, the Valkyries' hall and
the Observatory (`Place.doors`).
"""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import generate_maps as gm  # noqa: E402
import map_audit  # noqa: E402
from generate_maps import (  # noqa: E402
    h01,
    GRASS, WATER, SAND, STONE, WALL, TREE, PATH, SNOW, ICE, FLOWERS, DIRT, COBBLE, CLIFF,
    RUINS, BUSH, ROCK, MUSHROOM, PALM, PINE, SNOWMAN, PLANKS, LAVA, MOUNTAIN, ASH, CINDER,
    CHARRED_TREE, MAGMA_ROCK, DEAD_GRASS, TOMBSTONE, DEAD_TREE, LANTERN, DUNE, CACTUS, MESA, BONES,
    CYPRESS, CORAL, CRYPT, BASALT, OBELISK, ICE_BLOCK, OBSIDIAN,
    HOUSE, ROOF, HALL, SLATE_ROOF, THATCH, CASTLE, MARBLE,
    STALL, CRATES, STATUE, BANNER, LAMP, HAYSTACK, TENT, COLUMN, WELL, BARREL,
    THRESHOLD, TAVERN_SIGN, SHOP_SIGN, BANK_SIGN,
    AUTUMN_GRASS, RED_LEAVES, HEATHER, MAPLE, PUMPKINS, IRON_FENCE, CAULDRON,
    JUNGLE_TREE, MANGROVE, BLACKWATER, GIANT_FLOWER, GLOWCAP,
    CLOUD, SLATE, STAR_PAVING, NEST, LIGHTNING_ROD,
    SAKURA, PETALS, BAMBOO, PADDY, TORII, STONE_LANTERN, SHOJI, RED_PLANKS,
    ASPHALT, TOWER_WALL, ROOFTOP, NEON_SIGN, VENDING, SERVER_RACK, CONTAINER, COOLANT,
    GLOAM, GLIMMER, AETHER, RUNE_STONE, BOOKSHELF, PAGES, ALEMBIC, TELESCOPE,
    TURF, SAWDUST, BOARDS, BOOTH, FESTOON, WAGON, MIRROR, GHOST_CAR,
    SLAG, NEEDLES, FIR, HEXSTONE, FORGE, ANVIL, SCRAP, DERRICK,
    SEABED, CORAL_SAND, WRACK, MOSAIC, CORAL_TREE, KELP, WRECK, SHELL_LAMP)
from map_audit import WALKABLE  # noqa: E402

FENCE, METAL, GLASS, ENERGY_FIELD, CIRCUIT, TOXIC, PLASMA = 12, 13, 14, 15, 16, 18, 19
MARSH, CRYSTAL, MOSS, THORNS, GRAVEL = 23, 24, 27, 31, 33
# The grounds with a little something on them (each shares the edge of the ground it is: Tile.scala,
# GroundEdges), the two a field is made of, and the things of the wilds' own
TALL_GRASS, LEAF_LITTER, SNOW_DRIFT, CRACKED_ICE, SHELLS, RIPPLES, SCORIA, RUBBLE, CRACKED_EARTH = 74, 75, 76, 77, 78, 79, 80, 81, 82
WHEAT, FURROWS = 83, 84
REEDS, STUMP, SCARECROW, SIGNPOST, BRAZIER, PYLON, URN, CAMPFIRE, STANDING_STONE = 85, 86, 87, 88, 89, 90, 91, 92, 93
# A marked building's sign, which stands beside its door (design/mmo.md, *Buildings*)
SIGNS = {"tavern": TAVERN_SIGN, "shop": SHOP_SIGN, "bank": BANK_SIGN}
DOOR_ARRIVE = 3     # someone coming out of a building stands this many cells out from its door's pad


# ---------------------------------------------------------------------------
# The canvas, and the shapes a place is made of
# ---------------------------------------------------------------------------

class Canvas:
    """Cells by their offset from the middle of what is being built. A cell nobody set is not the
    place's: whatever the world has there stays."""

    def __init__(self):
        self.cells = {}
        self.marks = []     # the landmarks standing on it: (kind, x, y), its anchor's cell (realm_wonders.stand)

    def put(self, x, y, t):
        self.cells[(x, y)] = t

    def get(self, x, y, default=None):
        return self.cells.get((x, y), default)

    def rect(self, x0, y0, w, h, t):
        for y in range(y0, y0 + h):
            for x in range(x0, x0 + w):
                self.cells[(x, y)] = t

    def frame(self, x0, y0, w, h, t, thick=1, gates=()):
        """The outline of a rectangle, `thick` cells of it, with a gap for each gate: (side, at,
        half), the side 'n', 's', 'w' or 'e', `at` cells along it from its low corner, the gap
        2 * half + 1 wide."""
        for y in range(y0, y0 + h):
            for x in range(x0, x0 + w):
                edge = min(x - x0, y - y0, x0 + w - 1 - x, y0 + h - 1 - y)
                if edge >= thick:
                    continue
                gap = False
                for (side, at, half) in gates:
                    if side in "ns" and abs(x - (x0 + at)) <= half and (y - y0 < thick if side == "n" else y0 + h - 1 - y < thick):
                        gap = True
                    if side in "we" and abs(y - (y0 + at)) <= half and (x - x0 < thick if side == "w" else x0 + w - 1 - x < thick):
                        gap = True
                if not gap:
                    self.cells[(x, y)] = t

    def building(self, x0, y0, w, h, wall, roof=None):
        """A building standing on the rectangle: its walls a ring a cell thick, its roof inside."""
        self.rect(x0, y0, w, h, wall)
        if roof is not None and w > 2 and h > 2:
            self.rect(x0 + 1, y0 + 1, w - 2, h - 2, roof)

    def mass(self, cells, wall, roof=None):
        """A building standing on any set of cells (a nave and its transept): walls wherever a
        cell has a neighbour outside the set, the roof everywhere else."""
        cells = set(cells)
        for (x, y) in cells:
            inside = all((x + ox, y + oy) in cells for oy in (-1, 0, 1) for ox in (-1, 0, 1))
            self.cells[(x, y)] = roof if (inside and roof is not None) else wall

    def disc(self, cx, cy, r, t, only=None):
        k = int(math.ceil(r))
        for y in range(cy - k, cy + k + 1):
            for x in range(cx - k, cx + k + 1):
                if math.hypot(x - cx, y - cy) <= r and (only is None or self.cells.get((x, y)) in only):
                    self.cells[(x, y)] = t

    def blob(self, cx, cy, r, t, salt, wobble=0.35):
        """A disc with an uneven edge: a pond, a clearing, a clump of rock."""
        k = int(math.ceil(r * (1 + wobble))) + 1
        for y in range(cy - k, cy + k + 1):
            for x in range(cx - k, cx + k + 1):
                a = math.atan2(y - cy, x - cx)
                edge = r * (1 + wobble * (math.sin(3 * a + salt) * 0.5 + math.sin(5 * a + salt * 1.7) * 0.3
                                          + math.sin(2 * a + salt * 0.6) * 0.2))
                if math.hypot(x - cx, y - cy) <= edge:
                    self.cells[(x, y)] = t

    def arc(self, cx, cy, r, t, a0, a1, thick=0.6):
        """Cells on a circle between two angles (degrees, 0 along +x, turning toward +y)."""
        k = int(r + 2)
        for y in range(cy - k, cy + k + 1):
            for x in range(cx - k, cx + k + 1):
                if abs(math.hypot(x - cx, y - cy) - r) <= thick:
                    a = math.degrees(math.atan2(y - cy, x - cx))
                    if ((a - a0) % 360.0) <= ((a1 - a0) % 360.0 or 360.0):
                        self.cells[(x, y)] = t

    def ring_of(self, cx, cy, r, n, t, turn=0.0, skip=()):
        """n things standing on a circle (a stone circle, a colonnade round a shrine)."""
        out = []
        for k in range(n):
            if k in skip:
                continue
            a = turn + 2 * math.pi * k / n
            p = (int(round(cx + r * math.cos(a))), int(round(cy + r * math.sin(a))))
            self.cells[p] = t
            out.append(p)
        return out

    def row(self, x0, y0, n, step, t, along="x"):
        for k in range(n):
            self.cells[(x0 + k * step, y0) if along == "x" else (x0, y0 + k * step)] = t

    def grid_of(self, x0, y0, nx, ny, step, t, pick=None):
        """Things set out every `step` cells each way (an orchard, a plot of graves): three cells
        or more of ground between any two of them when step is four."""
        for j in range(ny):
            for i in range(nx):
                tile = t if pick is None else pick(i, j)
                if tile is not None:
                    self.cells[(x0 + i * step, y0 + j * step)] = tile

    def stamp(self, other, ox, oy, flip_x=False, flip_y=False, swap=False):
        """Another canvas laid onto this one, its middle at (ox, oy), mirrored or turned (but one with a
        landmark standing on it only as it is: a landmark's art faces one way)."""
        assert not other.marks or not (flip_x or flip_y or swap), "a canvas with a landmark on it can't be turned"
        self.marks += [(kind, ox + x, oy + y) for (kind, x, y) in other.marks]
        for (x, y), t in other.cells.items():
            if swap:
                x, y = y, x
            if flip_x:
                x = -x
            if flip_y:
                y = -y
            self.cells[(ox + x, oy + y)] = t

    def bounds(self):
        xs = [x for (x, _) in self.cells]
        ys = [y for (_, y) in self.cells]
        return min(xs), min(ys), max(xs), max(ys)

    def to_grid(self, half, fill):
        n = 2 * half + 1
        g = [[fill] * n for _ in range(n)]
        for (x, y), t in self.cells.items():
            if -half <= x <= half and -half <= y <= half:
                g[y + half][x + half] = t
        return g


# ---------------------------------------------------------------------------
# A marked building's door: a shop's, a tavern's, a bank's
# ---------------------------------------------------------------------------

def door(c, kind, x, y, face, light=LAMP, sign_high=False):
    """The door into a marked building (design/mmo.md, *Buildings*), drawn on `c`: its pad, threshold
    three cells along the building's wall and two out from it, its low corner at (x, y); the wall it
    stands before is the building's +y face (`face` 's': the wall is the row above the pad) or its +x
    face ('e': the column before it), the two faces the camera sees, so the door, its step and its
    sign are seen. The building's sign stands against the wall at one end of the pad (its low end, or
    with `sign_high` its high one) and a `light` at the other (None: nothing). Returns the door as a
    zone's file has it, in the canvas's cells: its name (the building's kind), its pad, and where
    someone coming out stands (DOOR_ARRIVE cells out from the pad, before its middle)."""
    if face == "s":
        pad = dict(x=x, y=y, width=3, height=2)
        ends = [(x - 1, y), (x + 3, y)]
        arrive = dict(x=x + 1, y=y + 1 + DOOR_ARRIVE)
    elif face == "e":
        pad = dict(x=x, y=y, width=2, height=3)
        ends = [(x, y - 1), (x, y + 3)]
        arrive = dict(x=x + 1 + DOOR_ARRIVE, y=y + 1)
    else:
        raise ValueError(f"a door is on a building's +y face ('s') or its +x face ('e'), not '{face}'")
    for py in range(pad["y"], pad["y"] + pad["height"]):
        for px in range(pad["x"], pad["x"] + pad["width"]):
            c.put(px, py, THRESHOLD)
    sign, other = ends[::-1] if sign_high else ends
    c.put(*sign, SIGNS[kind])
    if light is not None:
        c.put(*other, light)
    return dict(name=kind, pad=pad, arrive=arrive)


def marked_building(c, kind, x0, y0, w, h, wall, roof, face, at, light=LAMP, sign_high=False):
    """A building that is a shop, a tavern or a bank, standing on the rectangle (`Canvas.building`),
    and its door (`door`) on its +y face ('s') or +x face ('e'), `at` cells along that face from its
    low corner. Returns the door."""
    c.building(x0, y0, w, h, wall, roof)
    span = w if face == "s" else h
    if not 1 <= at <= span - 4:
        raise ValueError(f"a door {at} cells along a face {span} long leaves no wall for its sign and light either side")
    if face == "s":
        return door(c, kind, x0 + at, y0 + h, face, light, sign_high)
    return door(c, kind, x0 + w, y0 + at, face, light, sign_high)


class Place:
    """A region made here, as an Arena's parts (generate_maps.Arena): its grid, its middle, the
    radius of its ground, its spawn points; and its marked buildings' doors (`door`), each in the
    grid's cells, which generate_realm.py writes into the zone's file."""

    def __init__(self, name, background, radius, canvas, fill, spawn_at, loose=None, doors=()):
        self.name, self.background, self.radius = name, background, radius
        half = radius + 12
        self.doors = [dict(d, pad=dict(d["pad"], x=d["pad"]["x"] + half, y=d["pad"]["y"] + half),
                           arrive=dict(x=d["arrive"]["x"] + half, y=d["arrive"]["y"] + half)) for d in doors]
        self.c = half
        self.size = 2 * half + 1
        self.grid = canvas.to_grid(half, fill)
        if loose is not None:
            scatter_loose(self, *loose)
        # what is left too narrow becomes the cover beside it: none, if it was drawn right
        self.filled = map_audit.fill_tight(self.grid) + map_audit.fill_side_rooms(self.grid, 60)
        self.spawns = []
        self.faults = []
        g = self.grid
        for (sx, sy) in spawn_at:
            best = None
            for oy in range(-6, 7):
                for ox in range(-6, 7):
                    x, y = half + sx + ox, half + sy + oy
                    d = math.hypot(ox, oy)
                    if best is not None and d >= best[0]:
                        continue
                    if all(g[y + j][x + i] in WALKABLE for j in (-2, -1, 0, 1, 2) for i in (-2, -1, 0, 1, 2)):
                        best = (d, (x, y))
            if best is None:
                self.faults.append(f"{name}: no open ground near spawn ({sx},{sy})")
            elif best[1] not in self.spawns:
                self.spawns.append(best[1])


def quarter(sx, sy, x0, y0, w, h):
    """A rectangle given in a quarter's own frame (both axes counted outward from the middle of the
    town) as one of the town's: (x0, y0, w, h) with its low corner first."""
    return (x0 if sx > 0 else -(x0 + w - 1), y0 if sy > 0 else -(y0 + h - 1), w, h)


def qpoint(sx, sy, x, y):
    return (sx * x, sy * y)


# ---------------------------------------------------------------------------
# The Citadel
# ---------------------------------------------------------------------------

CITADEL_R = 116
# a city block and the street beside it: thirteen cells and five, from eight out from an avenue's middle
BLOCK_W, STREET_W, BLOCK_0 = 13, 5, 8
PITCH = BLOCK_W + STREET_W


def block_origin(i):
    return BLOCK_0 + i * PITCH


def citadel():
    """The hub: a walled town round a fountain, a moat round its wall and a gate on each side.
    Avenues run in from the gates to the plaza and a ring road runs inside the wall; between them
    are four quarters, each its own: the castle (a keep in its bailey, the barracks along the
    avenues), the market (a square of stalls, a guildhall, warehouses), the houses (red roofs,
    gardens, a well on a green) and the cathedral with its park. Not symmetric: no match is played
    here, and a town whose four quarters were one quarter mirrored read as a pattern, not a place."""
    R = CITADEL_R
    c = Canvas()
    reach = R + 12

    # -- the ground plan: moat, wall, the green under it, the ring road, the avenues, the plaza --
    for dy in range(-reach, reach + 1):
        for dx in range(-reach, reach + 1):
            d = math.hypot(dx, dy)
            a = min(abs(dx), abs(dy))
            if d > R + 3:
                t = WATER                         # the moat
            elif d > R:
                t = CASTLE                        # the town's wall
            elif d <= 4.6:
                t = WATER                         # the fountain's basin
            elif d <= 7.6:
                t = STONE                         # its kerb
            elif d <= 24:
                t = COBBLE                        # the plaza
            elif a <= 4:
                t = COBBLE                        # the avenues
            elif d > R - 6:
                t = GRASS                         # the green under the wall
            elif d > R - 13:
                t = COBBLE                        # the ring road
            else:
                t = COBBLE                        # streets, until something is built
            c.put(dx, dy, t)
    c.put(0, 0, STATUE)                           # the fountain's figure

    # the wall's towers, sixteen of them between the gates, and a pair at each gate
    for k in range(16):
        ang = math.radians(11.25 + 22.5 * k)
        c.disc(int(round((R + 1.5) * math.cos(ang))), int(round((R + 1.5) * math.sin(ang))), 3.3, CASTLE)
    for (ux, uy) in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        for side in (-1, 1):
            c.disc(ux * (R + 1) - uy * side * 9, uy * (R + 1) + ux * side * 9, 3.6, CASTLE)
            # a banner inside each gate, against its tower
            c.put(ux * (R - 4) - uy * side * 9, uy * (R - 4) + ux * side * 9, BANNER)
    # trees along the green, against the wall
    for k in range(96):
        ang = math.radians(360.0 * (k + 0.5) / 96)
        x, y = int(round((R - 0.8) * math.cos(ang))), int(round((R - 0.8) * math.sin(ang)))
        if min(abs(x), abs(y)) > 14 and c.get(x, y) == GRASS:
            c.put(x, y, TREE if k % 3 else BUSH)

    # the plaza: a lawn in flower with a tree on it on each diagonal, lamps round the fountain,
    # statues beyond the lawns, banners at its edge
    for (qx, qy) in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
        c.disc(qx * 10, qy * 10, 3.4, GRASS)
        c.disc(qx * 10, qy * 10, 1.5, FLOWERS)
        c.put(qx * 10, qy * 10, TREE)
    c.ring_of(0, 0, 11, 8, LAMP, turn=math.radians(22.5))
    c.ring_of(0, 0, 20, 4, STATUE, turn=math.radians(45))
    c.ring_of(0, 0, 21, 8, BANNER, turn=math.radians(22.5))

    built = set()   # the blocks (quarter, i, j) something has been built on

    def block_free(i, j):
        """A block of the street grid is the town's to build on if it lies wholly between the
        plaza and the ring road."""
        x0, y0 = block_origin(i), block_origin(j)
        x1, y1 = x0 + BLOCK_W - 1, y0 + BLOCK_W - 1
        return math.hypot(x0, y0) >= 27 and math.hypot(x1, y1) <= R - 15

    def take(q, blocks):
        for (i, j) in blocks:
            built.add((q, i, j))

    # -- north-west (up the screen from the plaza): the castle --
    q = (-1, -1)
    castle_quarter(c, q)
    take(q, [(i, j) for i in range(1, 4) for j in range(1, 4)] + [(2, 0), (0, 2), (4, 1), (4, 2), (1, 4), (2, 4)])
    for (i, j) in ((0, 0), (1, 0), (3, 0), (4, 0), (0, 1), (0, 3), (0, 4)):
        if block_free(i, j):
            barracks(c, q, i, j)
            take(q, [(i, j)])

    # -- north-east (to the right): the market, the shop and the bank --
    q = (1, -1)
    doors = market_quarter(c, q)
    take(q, [(1, 1), (2, 1), (1, 2), (2, 2), (3, 1), (3, 2), (1, 3), (2, 3)])

    # -- south-west (to the left): the cathedral and its park --
    q = (-1, 1)
    cathedral_quarter(c, q)
    take(q, [(i, j) for i in range(1, 5) for j in range(0, 4)] + [(0, 2), (0, 3), (1, 4), (2, 4)])

    # -- everything else: houses, most of them in the south-east; where the ring road leaves no
    # room for a whole block, a cottage on the corner of it nearest the plaza --
    for q in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
        for j in range(6):
            for i in range(6):
                if (q, i, j) in built:
                    continue
                if block_free(i, j):
                    house_block(c, q, i, j)
                elif math.hypot(block_origin(i), block_origin(j)) >= 27 and \
                        math.hypot(block_origin(i) + 6, block_origin(j) + 6) <= R - 16 and \
                        all(c.get(*qpoint(q[0], q[1], block_origin(i) + ox, block_origin(j) + oy)) == COBBLE
                            for oy in range(-2, 9) for ox in range(-2, 9)):
                    c.building(*quarter(q[0], q[1], block_origin(i), block_origin(j), 7, 7), THATCH)
                    c.put(*qpoint(q[0], q[1], block_origin(i) + 7, block_origin(j) + 2), HAYSTACK)
                    c.put(*qpoint(q[0], q[1], block_origin(i) + 7, block_origin(j) + 3), CRATES)

    # the tavern (design/mmo.md, *Buildings*): the nearer of the two rows of houses on the block across
    # the street from the market square, its door in its end toward the square (its +x face)
    for y in range(-48, -43):
        assert c.get(20, y) == HOUSE, "the block across the street from the market is no longer two rows of houses"
    doors.append(door(c, "tavern", 21, -47, "e"))

    # the avenues: lamps, trees and banners down both sides: against a block's front where one
    # stands there, and only where the ground behind is open for three cells where none does
    for (ux, uy) in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        for k, d in enumerate(range(30, R - 16, 6)):
            for side in (-1, 1):
                def at(lat):
                    return c.get(ux * d - uy * side * lat, uy * d + ux * side * lat)
                if at(8) not in WALKABLE or all(at(lat) in WALKABLE for lat in (8, 9, 10)):
                    c.put(ux * d - uy * side * 7, uy * d + ux * side * 7, (LAMP, TREE, BANNER, TREE)[k % 4])

    # where the paving is still bare for eleven cells each way, a round of lawn with a tree on it
    # (now and then a lamp, or a well): the town's corners under the ring road are squares, not car parks
    for gy in range(-R, R + 1, 9):
        for gx in range(-R, R + 1, 9):
            x, y = gx + int(h01(gx, gy, 2401) * 3), gy + int(h01(gx, gy, 2403) * 3)
            d = math.hypot(x, y)
            if d < 30 or d > R - 20 or min(abs(x), abs(y)) < 12:
                continue
            if all(c.get(x + ox, y + oy) == COBBLE for oy in range(-5, 6) for ox in range(-5, 6)):
                r = h01(gx, gy, 2405)
                c.disc(x, y, 2.6, GRASS)
                c.put(x, y, WELL if r < 0.08 else LAMP if r < 0.2 else BUSH if r < 0.3 else TREE)

    spawn_at = []
    for k in range(8):
        ang = math.radians(22.5 + 45 * k)
        spawn_at.append((int(round(17 * math.cos(ang))), int(round(17 * math.sin(ang)))))
    for (ux, uy) in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        for d in (36, 58, 80, 100):
            spawn_at.append((ux * d + uy * 2, uy * d + ux * 2))
    for k in range(16):
        ang = math.radians(11.25 + 22.5 * k)
        spawn_at.append((int(round((R - 9.5) * math.cos(ang))), int(round((R - 9.5) * math.sin(ang)))))
    return Place("The Citadel", "sky", R, c, WATER, spawn_at, doors=doors)


def castle_quarter(c, q):
    """The keep in its bailey: a curtain wall with a tower at each corner and a gate toward each
    avenue, a parade ground before each gate; inside, the keep under its slate roof, a turret at
    each corner, a training yard and a garden."""
    sx, sy = q
    lo, hi = 27, 69                       # the bailey, in the quarter's frame, both ways
    span = hi - lo + 1
    mid = (lo + hi) // 2 - lo
    x0, y0, w, h = quarter(sx, sy, lo, lo, span, span)
    c.rect(x0, y0, w, h, STONE)
    # the gates are in the two walls that face the avenues: the low sides of the quarter's frame
    gates = [("n" if sy > 0 else "s", mid, 3), ("w" if sx > 0 else "e", mid, 3)]
    c.frame(x0, y0, w, h, CASTLE, thick=2, gates=gates)
    for (cx, cy) in ((lo, lo), (hi, lo), (lo, hi), (hi, hi)):
        px, py = qpoint(sx, sy, cx, cy)
        c.rect(px - 2, py - 2, 5, 5, CASTLE)
    # a banner either side of each gate, inside, against the wall
    for (gx, gy) in ((lo + mid - 5, lo + 2), (lo + mid + 5, lo + 2), (lo + 2, lo + mid - 5), (lo + 2, lo + mid + 5)):
        c.put(*qpoint(sx, sy, gx, gy), BANNER)
    # the keep
    kx, ky, kw, kh = quarter(sx, sy, 42, 42, 15, 15)
    c.rect(kx, ky, kw, kh, CASTLE)
    c.rect(kx + 2, ky + 2, kw - 4, kh - 4, SLATE_ROOF)
    c.rect(kx + 5, ky + 5, kw - 10, kh - 10, CASTLE)       # the great tower, through the roof
    for (cx, cy) in ((42, 42), (56, 42), (42, 56), (56, 56)):
        px, py = qpoint(sx, sy, cx, cy)
        c.rect(px - 1, py - 1, 3, 3, CASTLE)
    # the training yard: bare earth, a rack of crates against the curtain
    c.rect(*quarter(sx, sy, 30, 56, 9, 10), DIRT)
    for k in range(4):
        c.put(*qpoint(sx, sy, 29, 58 + k), CRATES)
    # the garden, a tree in it
    c.rect(*quarter(sx, sy, 58, 30, 8, 8), GRASS)
    c.rect(*quarter(sx, sy, 60, 32, 4, 4), FLOWERS)
    c.put(*qpoint(sx, sy, 62, 34), TREE)
    # the stable, against the far wall, hay beside it
    c.building(*quarter(sx, sy, 44, 63, 13, 5), THATCH)
    for k in (58, 59):
        c.put(*qpoint(sx, sy, k, 67), HAYSTACK)
    # statues before the keep's doors, a well, lamps against the curtain
    for (px, py) in ((49, 36), (36, 49)):
        c.put(*qpoint(sx, sy, px, py), STATUE)
    c.put(*qpoint(sx, sy, 62, 50), WELL)
    for k in (35, 61):
        c.put(*qpoint(sx, sy, 66, k), LAMP)
    c.put(*qpoint(sx, sy, 35, 66), LAMP)
    # the parade grounds before the gates: flagstones, a statue, banners
    for (i, j) in ((2, 0), (0, 2)):
        bx, by = block_origin(i), block_origin(j)
        c.rect(*quarter(sx, sy, bx, by, BLOCK_W, BLOCK_W), STONE)
        c.put(*qpoint(sx, sy, bx + 6, by + 6), STATUE)
        for (ox, oy) in ((1, 1), (11, 1), (1, 11), (11, 11)):
            c.put(*qpoint(sx, sy, bx + ox, by + oy), BANNER)


def barracks(c, q, i, j):
    """A block of the castle's quarter outside the bailey: a long hall of dressed stone, its yard
    beside it with crates against the wall."""
    sx, sy = q
    bx, by = block_origin(i), block_origin(j)
    along_x = (i + j) % 2 == 0
    if along_x:
        c.building(*quarter(sx, sy, bx, by, BLOCK_W, 5), HALL, SLATE_ROOF)
        c.rect(*quarter(sx, sy, bx, by + 5, BLOCK_W, 8), STONE)
        for k in (2, 3, 9, 10):
            c.put(*qpoint(sx, sy, bx + k, by + 5), CRATES)
        c.put(*qpoint(sx, sy, bx + 6, by + 9), BANNER)
    else:
        c.building(*quarter(sx, sy, bx, by, 5, BLOCK_W), HALL, SLATE_ROOF)
        c.rect(*quarter(sx, sy, bx + 5, by, 8, BLOCK_W), STONE)
        for k in (2, 3, 9, 10):
            c.put(*qpoint(sx, sy, bx + 5, by + k), CRATES)
        c.put(*qpoint(sx, sy, bx + 9, by + 6), BANNER)


def market_quarter(c, q):
    """The market: a square of flagstones four blocks across, rows of stalls on it round a well,
    crates at the ends of the rows, a guildhall on one side and warehouses on another. The guildhall
    is the bank and the warehouse nearest the avenue the shop (design/mmo.md, *Buildings*): each has
    its door in a face of it the camera sees (the quarter is +x and -y of the plaza, to the right on
    the screen, so a face toward the plaza is a +y face). Returns the two doors."""
    assert q == (1, -1), "the market's doors are where its quarter puts them: +x and -y of the plaza"
    sx, sy = q
    lo = block_origin(1)
    span = 2 * BLOCK_W + STREET_W          # 31
    c.rect(*quarter(sx, sy, lo, lo, span, span), STONE)
    mid = lo + span // 2
    c.put(*qpoint(sx, sy, mid, mid), WELL)
    # rows of six stalls, an aisle five wide between rows, the middle of the square clear
    for ry in (lo + 3, lo + 9, lo + span - 10, lo + span - 4):
        for rx in (lo + 3, lo + span - 9):
            for k in range(6):
                c.put(*qpoint(sx, sy, rx + k, ry), STALL)
            c.put(*qpoint(sx, sy, rx + (6 if rx == lo + 3 else -1), ry), CRATES)
    for (px, py) in ((mid - 5, mid - 5), (mid + 5, mid - 5), (mid - 5, mid + 5), (mid + 5, mid + 5)):
        c.put(*qpoint(sx, sy, px, py), LAMP)
    for (px, py) in ((lo, lo), (lo + span - 1, lo), (lo, lo + span - 1), (lo + span - 1, lo + span - 1)):
        c.put(*qpoint(sx, sy, px, py), BANNER)
    # the guildhall, the two blocks beyond the square away from the plaza: a long wing and three
    # short ones toward the square, a court five wide between each pair, banners at their mouths
    gx = block_origin(3)
    hall = {(x, y) for y in range(lo + 3, lo + span - 3) for x in range(gx + 8, gx + 13)}
    for wy in (lo + 3, lo + 13, lo + 23):
        hall |= {(x, y) for y in range(wy, wy + 5) for x in range(gx, gx + 8)}
    c.mass({qpoint(sx, sy, x, y) for (x, y) in hall}, HALL, SLATE_ROOF)
    for wy in (lo + 8, lo + 18):
        c.rect(*quarter(sx, sy, gx, wy, 8, 5), STONE)
    for k in (lo + 1, lo + span - 2):
        c.put(*qpoint(sx, sy, gx + 3, k), BANNER)
        c.put(*qpoint(sx, sy, gx + 9, k), BANNER)
    # the warehouses, the two blocks on its other side: sheds under thatch, crates stacked before them
    wy = block_origin(3)
    for bx in (lo, lo + PITCH):
        for ox in (0, 8):
            c.building(*quarter(sx, sy, bx + ox, wy + 2, 5, 9), THATCH)
            for k in (1, 2, 3):
                c.put(*qpoint(sx, sy, bx + ox + k, wy + 1), CRATES)
    # the shop: the first shed, its door where its crates stood, toward the square; the bank: the
    # guildhall, its door in the middle of its wing toward the plaza, between the banners at its mouth
    return [door(c, "shop", *qpoint(sx, sy, lo + 1, wy + 1), "s"),
            door(c, "bank", *qpoint(sx, sy, gx + 5, lo + 2), "s")]


def cathedral_quarter(c, q):
    """The cathedral, a nave and a transept under slate on a court of flagstones, statues and
    columns before its door; and beyond it the park: lawns in flower round a pond, walks through
    them, trees and hedges."""
    sx, sy = q
    # the court: three blocks by two, nearest the plaza
    c.rect(*quarter(sx, sy, 26, 8, 49, 31), STONE)
    nave = set()
    for y in range(13, 37):
        for x in range(45, 52):
            nave.add((x, y))
    for y in range(22, 29):
        for x in range(36, 61):
            nave.add((x, y))
    c.mass({qpoint(sx, sy, x, y) for (x, y) in nave}, HALL, SLATE_ROOF)
    # its two towers, either side of the door that faces the avenue
    c.rect(*quarter(sx, sy, 42, 11, 3, 4), CASTLE)
    c.rect(*quarter(sx, sy, 52, 11, 3, 4), CASTLE)
    for (px, py) in ((30, 12), (30, 23), (30, 34), (66, 12), (66, 23), (66, 34)):
        c.put(*qpoint(sx, sy, px, py), STATUE)
    for (px, py) in ((40, 34), (56, 34), (38, 12), (58, 12)):
        c.put(*qpoint(sx, sy, px, py), COLUMN)
    for (px, py) in ((27, 9), (73, 9), (27, 37), (73, 37), (48, 9)):
        c.put(*qpoint(sx, sy, px, py), TREE if px != 48 else BANNER)
    for (px, py) in ((34, 37), (48, 37), (62, 37)):
        c.put(*qpoint(sx, sy, px, py), LAMP)
    # the park: the rest of the quarter out to the ring road
    R = CITADEL_R
    for y in range(44, R):
        for x in range(8, R):
            d = math.hypot(x, y)
            if d > R - 15 or d < 27:
                continue
            c.put(*qpoint(sx, sy, x, y), GRASS)
    for x in range(26, R):
        for y in range(80, R):
            if math.hypot(x, y) <= R - 15:
                c.put(*qpoint(sx, sy, x, y), GRASS)
    # flowers in drifts
    for y in range(44, R):
        for x in range(8, R):
            p = qpoint(sx, sy, x, y)
            if c.get(*p) == GRASS and math.hypot(x, y) <= R - 15 and gm.noise(x, y, 5.0, 2203) > 0.66:
                c.put(*p, FLOWERS)
    # the pond, and a walk round it and out to the streets
    px, py = qpoint(sx, sy, 40, 64)
    for a in range(0, 360, 2):
        for r in (12, 13, 14):
            x, y = int(round(px + r * math.cos(math.radians(a)))), int(round(py + r * math.sin(math.radians(a))))
            if c.get(x, y) in (GRASS, FLOWERS):
                c.put(x, y, PATH)
    for k in range(-2, 3):
        for y in range(44, 52):
            p = qpoint(sx, sy, 40 + k, y)
            if c.get(*p) in (GRASS, FLOWERS):
                c.put(*p, PATH)
    c.blob(px, py, 6.5, WATER, 3.1, wobble=0.22)
    # trees in clumps and alone, hedges, a statue on the lawn
    for (tx, ty, r) in ((16, 54, 2.6), (66, 52, 3.0), (20, 84, 2.4), (62, 78, 2.8)):
        x, y = qpoint(sx, sy, tx, ty)
        c.blob(x, y, r, TREE, tx * 0.7, wobble=0.25)
    for (tx, ty) in ((26, 70), (54, 64), (40, 84), (30, 96), (52, 90), (72, 66), (14, 68), (48, 50), (30, 50)):
        p = qpoint(sx, sy, tx, ty)
        if c.get(*p) in (GRASS, FLOWERS):
            c.put(*p, TREE if (tx + ty) % 3 else BUSH)
    for (tx, ty) in ((22, 58), (58, 58)):
        c.put(*qpoint(sx, sy, tx, ty), STATUE)


def house_block(c, q, i, j):
    """A block of houses, one of a few kinds by where it is: a big house, an L round its yard, two
    rows with a garden of hedges and trees between them, a house beside its garden, a green with a
    well. Red roofs for the most part, slate here and there, thatch out by the wall."""
    sx, sy = q
    bx, by = block_origin(i), block_origin(j)
    r = h01(i * 5 + (sx > 0) * 2 + (sy > 0), j, 2301)
    r2 = h01(i, j * 7 + (sx > 0) * 2 + (sy > 0), 2303)
    far = math.hypot(bx + 6, by + 6) > 78
    wall, roof = (HOUSE, ROOF) if r2 < 0.72 else (HALL, SLATE_ROOF)
    if far and r2 > 0.5:
        wall, roof = THATCH, None

    def rect(x0, y0, w, h, t):
        c.rect(*quarter(sx, sy, bx + x0, by + y0, w, h), t)

    def building(x0, y0, w, h):
        c.building(*quarter(sx, sy, bx + x0, by + y0, w, h), wall, roof)

    def put(x, y, t):
        c.put(*qpoint(sx, sy, bx + x, by + y), t)

    def mass(cells):
        c.mass({qpoint(sx, sy, bx + x, by + y) for (x, y) in cells}, wall, roof)

    if r < 0.12:
        # a green: a lawn, a well in the middle, a tree in each corner
        rect(0, 0, BLOCK_W, BLOCK_W, GRASS)
        rect(4, 4, 5, 5, FLOWERS)
        put(6, 6, WELL)
        for (x, y) in ((1, 1), (11, 1), (1, 11), (11, 11)):
            put(x, y, TREE)
    elif r < 0.42:
        # four small houses, an alley between each pair, a garden where the alleys would meet
        for (x, y) in ((0, 0), (8, 0), (0, 8), (8, 8)):
            building(x, y, 5, 5)
        rect(5, 5, 3, 3, BUSH)
        put(6, 6, TREE)
    elif r < 0.57:
        # an L of a house round a yard, a tree in the yard
        mass({(x, y) for y in range(BLOCK_W) for x in range(BLOCK_W) if x < 5 or y < 5})
        rect(5, 5, 8, 8, STONE)
        put(9, 9, TREE)
    elif r < 0.74:
        # two rows, a garden of hedges between them
        building(0, 0, BLOCK_W, 5)
        building(0, 8, BLOCK_W, 5)
        rect(0, 5, BLOCK_W, 3, BUSH)
        for x in (2, 6, 10):
            put(x, 6, TREE)
    elif r < 0.90:
        # a house beside its garden
        building(0, 0, 6, BLOCK_W)
        rect(6, 0, 7, BLOCK_W, GRASS)
        rect(8, 2, 3, 9, FLOWERS)
        put(9, 6, TREE if r2 < 0.5 else WELL)
    else:
        # a house of three wings round a court open to the street
        mass({(x, y) for y in range(BLOCK_W) for x in range(BLOCK_W) if not (4 <= x <= 8 and y >= 4)})
        rect(4, 4, 5, 9, STONE)


# ---------------------------------------------------------------------------
# The Acropolis
# ---------------------------------------------------------------------------

ACROPOLIS_R = 110


def acropolis():
    """Greek myth's ground: a temple city on a plateau ringed by cliffs. In the middle the great
    temple, marble under a red roof in its colonnade, on a precinct of flagstones; sacred ways in
    from the four gates, columns, statues and cypresses along them; and round it a theatre (arcs of
    marble seats about its floor), the agora (two long stoas, stalls, a fountain), a sanctuary of
    pools in broken colonnades with a round shrine, and villas among their vineyards. Cypress
    groves, outcrops and meadow flowers between."""
    R = ACROPOLIS_R
    c = Canvas()
    reach = R + 12
    for dy in range(-reach, reach + 1):
        for dx in range(-reach, reach + 1):
            d = math.hypot(dx, dy)
            a = min(abs(dx), abs(dy))
            if d > R:
                t = CLIFF
            elif a <= 3 and d > 30:
                t = STONE                              # the sacred ways
            elif 30 <= d <= 34:
                t = STONE                              # the way round the precinct
            elif gm.noise(dx + 300, dy + 300, 5.5, 917) > 0.80 and d > 36:
                t = FLOWERS
            else:
                t = GRASS
            c.put(dx, dy, t)

    # the precinct and the great temple
    c.rect(-15, -25, 31, 51, STONE)
    c.rect(-4, -12, 9, 25, MARBLE)
    c.rect(-2, -10, 5, 21, ROOF)                        # its roof inside a cornice two cells deep
    for y in range(-16, 17, 4):
        c.put(-8, y, COLUMN)
        c.put(8, y, COLUMN)
    for x in range(-4, 5, 4):
        c.put(x, -16, COLUMN)
        c.put(x, 16, COLUMN)
    for (x, y) in ((-12, -22), (12, -22), (-12, 22), (12, 22)):
        c.put(x, y, STATUE)
    for (x, y) in ((0, -21), (0, 21)):
        c.put(x, y, LAMP)                               # the altars' fires

    # along the sacred ways: a column, a statue, a cypress, in turn, both sides
    for (ux, uy) in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        for k, d in enumerate(range(40, R - 6, 6)):
            for side in (-1, 1):
                t = (COLUMN, CYPRESS, STATUE, CYPRESS)[k % 4]
                c.put(ux * d - uy * side * 6, uy * d + ux * side * 6, t)

    theatre(c, 50, -50)
    agora(c, (1, 1))
    sanctuary(c, (-1, 1))
    villas(c, (-1, -1))

    # its marked buildings (design/mmo.md, *Buildings*), each door in a face the camera sees: the
    # bank the great temple, its door in its front toward the south way, the column before it taken
    # out; the shop the stoa along the agora's far side, its door in its end on the square; the
    # tavern the villa nearest the temple, its door in its front toward the city
    c.put(0, 16, STONE)
    doors = [door(c, "shop", 61, 69, "e"), door(c, "tavern", -50, -43, "s"), door(c, "bank", -1, 13, "s")]

    # cypress woods in what is left, clear of everything built, and outcrops of the plateau's rock
    taken = {p for p, t in c.cells.items() if t not in (GRASS, FLOWERS)}
    near = set()
    for (x, y) in taken:
        if math.hypot(x, y) <= R:
            for oy in range(-6, 7):
                for ox in range(-6, 7):
                    near.add((x + ox, y + oy))
    for dy in range(-R, R + 1):
        for dx in range(-R, R + 1):
            d = math.hypot(dx, dy)
            if d > R - 9 or (dx, dy) in near:
                continue
            if gm.noise(dx + 300, dy + 300, 9.0, 913) > 0.80:
                c.put(dx, dy, CYPRESS)
    for k in range(40):
        ang, d = 6.28 * h01(k, 1, 951), 40 + h01(k, 2, 951) * (R - 54)
        x, y = int(round(d * math.cos(ang))), int(round(d * math.sin(ang)))
        if all(c.get(x + ox, y + oy) in (GRASS, FLOWERS) for oy in range(-8, 9) for ox in range(-8, 9)):
            c.blob(x, y, 1.8 + h01(k, 3, 951) * 1.4, CLIFF, k * 1.9, wobble=0.2)
    spawn_at = []
    for k in range(8):
        ang = math.radians(22.5 + 45 * k)
        spawn_at.append((int(round(38 * math.cos(ang))), int(round(38 * math.sin(ang)))))
    for (ux, uy) in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        for d in (48, 70, 94):
            spawn_at.append((ux * d + uy * 1, uy * d + ux * 1))
    for k in range(16):
        ang = math.radians(11.25 + 22.5 * k)
        spawn_at.append((int(round((R - 12) * math.cos(ang))), int(round((R - 12) * math.sin(ang)))))
    loose = ({GRASS, FLOWERS}, lambda x, y, r: RUINS if r < 0.005 else ROCK if r < 0.010 else BUSH if r < 0.014 else None,
             947, lambda x, y: 36 < math.hypot(x, y) < R - 4)
    return Place("The Acropolis", "sky", R, c, CLIFF, spawn_at, loose, doors)


def theatre(c, cx, cy):
    """A theatre cut into the hill: a round floor with a statue on it, three arcs of marble seats
    rising behind it, eight cells of ground between each (an aisle that runs along a diagonal of
    the grid is five wide only if it is seven across), open toward the temple; a stage house across
    the open side."""
    toward = math.degrees(math.atan2(-cy, -cx))      # the way to the middle of the city
    c.disc(cx, cy, 33, GRASS, only=(GRASS, FLOWERS))
    c.disc(cx, cy, 5.2, STONE)
    c.put(cx, cy, STATUE)
    for r in (9, 18, 27):
        c.arc(cx, cy, r, MARBLE, toward + 80, toward - 80)
    # the stage house, between the floor and the temple
    ux, uy = math.cos(math.radians(toward)), math.sin(math.radians(toward))
    sx, sy = int(round(cx + ux * 15)), int(round(cy + uy * 15))
    c.building(sx - 4, sy - 2, 9, 5, MARBLE, ROOF)


def agora(c, q):
    """The agora: a square of flagstones, a stoa along two of its sides (a long hall of marble
    under a red roof, columns before it), stalls in rows, a fountain in the middle, statues."""
    sx, sy = q
    lo, span = 36, 37
    c.rect(*quarter(sx, sy, lo, lo, span, span), STONE)
    # the stoas: along the two far sides, a way seven wide between their ends
    c.building(*quarter(sx, sy, lo + span - 5, lo, 5, span - 12), MARBLE, ROOF)
    c.building(*quarter(sx, sy, lo, lo + span - 5, span - 12, 5), MARBLE, ROOF)
    for k in range(lo + 1, lo + span - 12, 4):
        c.put(*qpoint(sx, sy, lo + span - 9, k), COLUMN)
        c.put(*qpoint(sx, sy, k, lo + span - 9), COLUMN)
    mid = lo + 13
    c.put(*qpoint(sx, sy, mid, mid), WELL)
    # two rows of stalls, an aisle between them and the well
    for k in range(5):
        c.put(*qpoint(sx, sy, lo + 4 + k, lo + 4), STALL)
        c.put(*qpoint(sx, sy, lo + 16 + k, lo + 4), STALL)
        c.put(*qpoint(sx, sy, lo + 4, lo + 16 + k), STALL)
    for (px, py) in ((lo, lo), (lo + 19, lo + 19), (lo + 4, lo + 10)):
        c.put(*qpoint(sx, sy, px, py), STATUE)


def sanctuary(c, q):
    """The sanctuary: pools in rings of columns, some standing and some fallen, a floor of
    flagstones round each; a round shrine, eight columns about a statue; cypresses behind."""
    sx, sy = q
    for (px, py, salt) in ((46, 46, 1), (74, 38, 2), (38, 76, 3)):
        x, y = qpoint(sx, sy, px, py)
        c.disc(x, y, 9.0, STONE)
        c.disc(x, y, 3.0, WATER)
        for k in range(10):
            if k in (0, 5):
                continue                               # the ways in, toward the temple and away
            a = math.atan2(-y, -x) + 2 * math.pi * k / 10
            p = (int(round(x + 10 * math.cos(a))), int(round(y + 10 * math.sin(a))))
            c.put(*p, COLUMN if (k + salt) % 3 else RUINS)
    x, y = qpoint(sx, sy, 68, 66)
    c.disc(x, y, 7.5, STONE)
    c.ring_of(x, y, 5, 8, COLUMN, turn=math.radians(22.5))
    c.put(x, y, STATUE)
    for (px, py) in ((58, 84), (84, 56), (24, 60), (60, 24)):
        x, y = qpoint(sx, sy, px, py)
        a = math.degrees(math.atan2(-y, -x))
        c.arc(x, y, 5, CYPRESS, a + 75, a - 75, thick=0.75)


def villas(c, q):
    """Villas among their vineyards: a house under a red roof with its court, rows of vines set
    out beside it, a well; an olive grove between them."""
    sx, sy = q
    for (px, py, turn) in ((44, 44, 0), (72, 40, 1), (40, 74, 0)):
        c.building(*quarter(sx, sy, px, py, 11, 5), HOUSE, ROOF)
        c.building(*quarter(sx, sy, px, py + 5, 5, 4), HOUSE, ROOF)
        c.rect(*quarter(sx, sy, px + 5, py + 5, 6, 7), STONE)
        c.rect(*quarter(sx, sy, px, py + 9, 5, 3), STONE)
        c.put(*qpoint(sx, sy, px + 8, py + 9), WELL)
        # the vines: a grid of bushes four apart
        for j in range(4):
            for i in range(5):
                vx, vy = (px - 2 + i * 4, py + 17 + j * 4) if turn == 0 else (px + 17 + j * 4, py - 2 + i * 4)
                if math.hypot(vx, vy) <= ACROPOLIS_R - 9:
                    c.put(*qpoint(sx, sy, vx, vy), BUSH)
    for (px, py) in ((66, 70), (80, 62)):
        x, y = qpoint(sx, sy, px, py)
        c.blob(x, y, 3.2, TREE, px * 0.9, wobble=0.2)


# ---------------------------------------------------------------------------
# The Hollow
# ---------------------------------------------------------------------------

HOLLOW_R = 110
# The old town's rows of houses: six cells deep, a lane seven wide before each row (a door's step and
# whoever comes out of it fit in one), the houses six to nine across with an alley five wide or a yard
# seven wide between two, each row's first house where a hash puts it, so the alleys of one row never
# line up with the next's: lanes that don't meet square
ROW_DEEP, ROW_PITCH = 6, 13


def hollow():
    """The Hollow's town (plans/mmo-zones-2-hollow.md): a crooked town under a castle, in its pumpkin
    fields, a wall of dark stone round it and a ring of maples outside that. Ways in from the four gates
    to a statue in a dry basin of fallen leaves in the middle; off it to the south-east the square, a clock tower stopped at dusk
    on it and the inn (the tavern) on its north side; up the screen to the north-west the Count's castle,
    wings of stone under slate round a court in a bailey of dead lawn railed in black iron, its gatehouse
    wing the bank; the old town to the east, rows of houses under slate along lanes that don't meet
    square (the shop among them); the churchyard to the south-west, a chapel and graves in threes behind
    iron, cypresses along its railing; the harvest market south of the square. Not symmetric: no match is
    played here, and a town of quarters alike reads as a pattern, not a place."""
    R = HOLLOW_R
    c = Canvas()
    reach = R + 12
    for dy in range(-reach, reach + 1):
        for dx in range(-reach, reach + 1):
            d = math.hypot(dx, dy)
            a = min(abs(dx), abs(dy))
            if d > R + 3:
                r = h01(dx + 500, dy + 500, 2501)
                t = MAPLE if r < 0.72 else DEAD_TREE if r < 0.86 else THORNS    # the maples outside the wall
            elif d >= R:
                t = CASTLE                        # the town's wall
            elif d <= 2.6:
                t = RED_LEAVES                    # the dry fountain's basin, leaves blown into it
            elif d <= 7.6:
                t = STONE                         # its kerb
            elif a <= 4:
                t = COBBLE                        # the four ways in, from the gates to the fountain
            elif d > R - 6:
                t = AUTUMN_GRASS                  # the green under the wall
            elif d > R - 13:
                t = COBBLE                        # the ring road
            elif gm.noise(dx + 500, dy + 500, 6.0, 2513) > 0.66:
                t = RED_LEAVES                    # commons between the quarters, leaves in drifts on them
            else:
                t = AUTUMN_GRASS
            c.put(dx, dy, t)
    c.put(0, 0, STATUE)                           # the fountain's figure, with no water about her

    # the wall's towers, at uneven steps round it (a crooked town), standing out from it rather than into
    # the green (where a tower's round met the wall's it left slivers too narrow to walk); and a pair at
    # each gate with a lantern inside it, against the wall
    ang, k = 7.0, 0
    while ang < 360.0:
        x, y = (R + 3.2) * math.cos(math.radians(ang)), (R + 3.2) * math.sin(math.radians(ang))
        if min(abs(x), abs(y)) > 17:
            c.disc(int(round(x)), int(round(y)), 3.0 + h01(k, 2, 2503) * 0.7, CASTLE)
        ang += 17.0 + h01(k, 1, 2503) * 13.0
        k += 1
    for (ux, uy) in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        for side in (-1, 1):
            c.disc(ux * (R + 3) - uy * side * 9, uy * (R + 3) + ux * side * 9, 3.6, CASTLE)
            c.put(ux * (R - 1) - uy * side * 9, uy * (R - 1) + ux * side * 9, LANTERN)
    # maples along the green, a bare one here and there, standing three cells and more off the wall
    # (against it, where its staircase stepped away from a tree it left a sliver too narrow to walk)
    for k in range(80):
        ang = math.radians(360.0 * (k + 0.5) / 80)
        x, y = int(round((R - 4.6) * math.cos(ang))), int(round((R - 4.6) * math.sin(ang)))
        if min(abs(x), abs(y)) > 14 and c.get(x, y) == AUTUMN_GRASS:
            c.put(x, y, DEAD_TREE if h01(k, 3, 2505) < 0.2 else MAPLE)

    doors =[hollow_old_town(c), hollow_square(c), hollow_castle(c)]
    hollow_market(c)
    hollow_churchyard(c)

    # where the ground is still bare for eleven cells each way, a maple (now and then a lantern, or a bare
    # tree), on a round of autumn grass where it is paving
    bare = (COBBLE, AUTUMN_GRASS, RED_LEAVES)
    for gy in range(-R, R + 1, 9):
        for gx in range(-R, R + 1, 9):
            x, y = gx + int(h01(gx + 500, gy + 500, 2507) * 3), gy + int(h01(gx + 500, gy + 500, 2509) * 3)
            d = math.hypot(x, y)
            if d < 30 or d > R - 20 or min(abs(x), abs(y)) < 12:
                continue
            if all(c.get(x + ox, y + oy) in bare for oy in range(-5, 6) for ox in range(-5, 6)):
                r = h01(gx + 500, gy + 500, 2511)
                if c.get(x, y) == COBBLE:
                    c.disc(x, y, 2.6, AUTUMN_GRASS)
                c.put(x, y, LANTERN if r < 0.15 else DEAD_TREE if r < 0.3 else MAPLE)

    spawn_at = []
    for k in range(8):
        ang = math.radians(22.5 + 45 * k)
        spawn_at.append((int(round(17 * math.cos(ang))), int(round(17 * math.sin(ang)))))
    for (ux, uy) in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        for d in (36, 58, 80, 100):
            spawn_at.append((ux * d + uy * 2, uy * d + ux * 2))
    for k in range(16):
        ang = math.radians(11.25 + 22.5 * k)
        spawn_at.append((int(round((R - 9.5) * math.cos(ang))), int(round((R - 9.5) * math.sin(ang)))))
    return Place("The Hollow", "dusk", R, c, MAPLE, spawn_at, doors=doors)


def hollow_row(c, front, x_from, x_to_far, salt, skip=()):
    """A row of the Hollow's old town along x, its houses' front walls (their +y faces, which the camera
    sees) on the row `front` and ROW_DEEP back from it: houses of timber under slate six to nine across,
    an alley five wide or a yard seven wide (a maple in it) between two, the first where a hash puts it,
    from `x_from` until a house's far corner would be further from the middle than `x_to_far` allows
    (a function of y: how far out a row may run there). `skip`: (x0, x1) stretches left empty (the inn).
    A lantern stands in the lane at every other alley's mouth, against the house before it. Returns the
    houses, (x0, y0, w, h)."""
    y0 = front - ROW_DEEP + 1
    x = x_from + int(h01(front + 500, salt, 2521) * 5)
    houses = []
    k = 0
    while True:
        w = 6 + int(h01(x + 500, front + 500, 2523 + salt) * 4)
        far = x_to_far(y0 if y0 < 0 else front)
        if x + w - 1 > far:
            break
        if any(a <= x + w - 1 and x <= b for (a, b) in skip):
            x = max(b for (a, b) in skip if a <= x + w - 1 and x <= b) + 6
            continue
        c.building(x, y0, w, ROW_DEEP, HOUSE, SLATE_ROOF)
        houses.append((x, y0, w, ROW_DEEP))
        yard = h01(x + 500, front + 500, 2525 + salt) < 0.3
        gap = 7 if yard else 5
        if yard:
            c.put(x + w + 3, y0 + ROW_DEEP // 2, MAPLE)
        elif k % 2 == 0:
            c.put(x + w - 1, front + 1, LANTERN)
        x += w + gap
        k += 1
    return houses


def hollow_old_town(c):
    """The old town, east of the middle: rows of houses along lanes seven wide, north of the east way and
    east of the square south of it. The shop is a house of the third row up from the square, its door on
    the lane. Returns the shop's door."""
    R = HOLLOW_R

    def out_to(y):
        return int(math.sqrt(max(0.0, (R - 14) ** 2 - y * y)))

    # its lanes are cobbled: the quarter north of the east way, and east of the square south of it
    for (x0, y0, x1, y1) in ((5, -R, R, -5), (45, 5, R, R)):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if math.hypot(x, y) <= R - 13:
                    c.put(x, y, COBBLE)
    shop = None
    for j in range(7):
        front = -13 - ROW_PITCH * j
        houses = hollow_row(c, front, 8, out_to, j, skip=((9, 25),) if j == 0 else ())
        if j == 2 and houses:
            # the shop: the first house of the row past thirty cells out, made seven across, its door in
            # the middle of its front
            x0, y0, w, h = next((hh for hh in houses if hh[0] >= 30), houses[-1])
            shop = door(c, "shop", x0 + (w - 3) // 2, front + 1, "s", LANTERN)
    for j in range(6):
        hollow_row(c, 13 + ROW_PITCH * j, 48, out_to, 10 + j)
    return shop


def hollow_square(c):
    """The square, off the middle to the south-east: cobbles from the fountain out, the clock tower on its
    far corner (a hall of stone under slate, its tower through the roof), a maple on a round of grass on
    two of its sides; the inn on its north side, a long house under slate, its door on the square (the
    tavern). Returns the tavern's door."""
    c.rect(-10, -10, 53, 53, COBBLE)
    # the fountain again (the square's paving went over the middle), and lanterns round it
    for dy in range(-8, 9):
        for dx in range(-8, 9):
            d = math.hypot(dx, dy)
            if d <= 2.6:
                c.put(dx, dy, RED_LEAVES)
            elif d <= 7.6:
                c.put(dx, dy, STONE)
    c.put(0, 0, STATUE)
    c.ring_of(0, 0, 11, 8, LANTERN, turn=math.radians(22.5))
    # the clock tower
    c.building(27, 27, 7, 7, HALL, SLATE_ROOF)
    c.rect(29, 29, 3, 3, HALL)
    c.put(34, 33, LANTERN)
    c.put(33, 34, LANTERN)
    # maples on rounds of grass
    for (x, y) in ((33, 10), (10, 33)):
        c.disc(x, y, 2.6, AUTUMN_GRASS)
        c.put(x, y, MAPLE)
    # the inn
    c.building(10, -18, 15, ROW_DEEP, HOUSE, SLATE_ROOF)
    return door(c, "tavern", 16, -12, "s", LANTERN)


def hollow_castle(c):
    """The Count's castle, up the screen to the north-west: a bailey of dead lawn railed in black iron, a
    gate in each of its two near sides, a statue for each post; in it, wings of stone under slate in an L
    round a court, the keep at their corner with its tower through its roof, a well and two bare trees on
    the lawn; and in the railing's near side toward the west way the gatehouse wing, whose door is on the
    street: the bank. Returns the bank's door."""
    lo, hi = -66, -16
    c.rect(lo, lo, hi - lo + 1, hi - lo + 1, DEAD_GRASS)
    for k in range(lo, hi + 1):
        for (x, y) in ((k, lo), (lo, k), (k, hi), (hi, k)):
            c.put(x, y, IRON_FENCE)
    for k in range(-30, -23):
        c.put(k, hi, COBBLE)                      # the gate toward the west way
        c.put(hi, k, COBBLE)                      # ...and toward the north way
    for p in ((-31, hi), (-23, hi), (hi, -31), (hi, -23)):
        c.put(*p, STATUE)
    # the keep and its two wings, one building
    wings = {(x, y) for y in range(-60, -49) for x in range(-60, -49)}
    wings |= {(x, y) for y in range(-60, -53) for x in range(-49, -28)}
    wings |= {(x, y) for y in range(-49, -28) for x in range(-60, -53)}
    c.mass(wings, CASTLE, SLATE_ROOF)
    c.rect(-56, -56, 3, 3, CASTLE)                # the keep's tower, through its roof
    c.put(-40, -42, WELL)
    c.put(-26, -48, DEAD_TREE)
    c.put(-48, -26, DEAD_TREE)
    # the gatehouse wing, in the railing's line
    c.building(-52, -22, 11, 7, CASTLE, SLATE_ROOF)
    return door(c, "bank", -48, -15, "s", LANTERN)


def hollow_market(c):
    """The harvest market, south of the square: rows of stalls with crates at their ends, a stand of
    pumpkins before each row, stooks of corn in a row, lanterns at its corners, on flagstones."""
    for y in range(46, HOLLOW_R):
        for x in range(6, 45):
            if math.hypot(x, y) <= HOLLOW_R - 13:
                c.put(x, y, STONE)
    for ry in (52, 58, 72, 78):
        for rx in (12, 26):
            for k in range(6):
                c.put(rx + k, ry, STALL)
            c.put(rx + 6, ry, CRATES)
    for rx in (12, 26):
        c.rect(rx, 64, 6, 3, PUMPKINS)
    for k in range(3):
        c.put(38 + k, 52, HAYSTACK)
        c.put(38 + k, 72, HAYSTACK)
    for (x, y) in ((8, 48), (42, 48), (8, 84)):
        c.put(x, y, LANTERN)


def hollow_churchyard(c):
    """The churchyard, to the south-west: a lawn railed in black iron with a gate toward each of the two
    ways beside it, the chapel on it (a nave and its transept, stone under slate), graves in threes with a
    lantern at the head of each row, and cypresses along the inside of the railing's far sides."""
    lo, hi = 16, 66
    for y in range(lo, hi + 1):
        for x in range(-hi, -lo + 1):
            c.put(x, y, RED_LEAVES if gm.noise(x + 500, y + 500, 6.0, 2531) > 0.64 else AUTUMN_GRASS)
    for k in range(lo, hi + 1):
        for (x, y) in ((-k, lo), (-k, hi), (-lo, k), (-hi, k)):
            c.put(x, y, IRON_FENCE)
    for k in range(38, 45):
        c.put(-lo, k, COBBLE)                     # the gate toward the south way
        c.put(-k, lo, COBBLE)                     # ...and toward the west way
    nave = {(x, y) for y in range(24, 47) for x in range(-50, -43)}
    nave |= {(x, y) for y in range(30, 37) for x in range(-56, -37)}
    c.mass(nave, HALL, SLATE_ROOF)
    for y in range(24, 55, 6):
        c.put(-34, y, LANTERN)
        for x in (-33, -32, -31, -27, -26, -25):
            c.put(x, y, TOMBSTONE)
    for k in range(20, 64, 4):
        c.put(-hi + 1, k, CYPRESS)
        c.put(-k, hi - 1, CYPRESS)


# ---------------------------------------------------------------------------
# The Tangle
# ---------------------------------------------------------------------------

TANGLE_R = 110
# The stilt-town's boardwalks round the tree, two rings of them seven wide (the four ways in are seven wide too)
TANGLE_RINGS = ((44, 51), (96, 103))


def tangle():
    """The Tangle's town (plans/mmo-zones-3-tangle.md): a stilt-town round a great tree on the middle island
    of the delta, most of it deck over a lagoon of its black water, the jungle standing round the lagoon in a
    ring of great trees and mangroves. Boardwalks seven wide in from the four ways to the tree, and round it
    in two rings; water and islands of mangroves between. In the middle the Great Tree, a mass of great
    trees on a mound of moss with glowing toadstools at its foot, a deck all round it, and behind it under
    its roots the one stone building, the vault that is the bank; up the screen to the north-west the
    longhouses, thatched halls each on a deck of its own (the tavern one of them); to the north-east the
    floating market, stalls in rows on a wide deck, its hall (the shop) and boats moored at its edge; down
    the screen in front of the tree the landing, crates stacked on it and boats tied up, open water past it;
    to the south-west the frog pools, lily pools in mangroves with decks between, where the Mudslinger's
    people are from. Its people are all beasts. Not symmetric: no match is played here."""
    R = TANGLE_R
    c = Canvas()
    reach = R + 12
    for dy in range(-reach, reach + 1):
        for dx in range(-reach, reach + 1):
            d = math.hypot(dx, dy)
            a = min(abs(dx), abs(dy))
            if a <= 3:
                t = PLANKS                        # the ways in, through the jungle round the lagoon too
            elif d > R:
                r = h01(dx + 500, dy + 500, 2601)
                t = JUNGLE_TREE if r < 0.6 else MANGROVE if r < 0.88 else PALM     # the jungle round the lagoon
            elif d <= 21 or any(lo <= d <= hi for (lo, hi) in TANGLE_RINGS):
                t = PLANKS                        # the ways in, the rings, the deck round the tree
            else:
                t = BLACKWATER
            c.put(dx, dy, t)

    doors = [tangle_market(c), tangle_longhouses(c), tangle_tree(c)]
    tangle_landing(c)
    tangle_frog_pools(c)
    tangle_water(c)

    spawn_at = []
    for ang in (0, 40, 80, 120, 160, 290, 330):         # round the tree, but where its vault stands
        spawn_at.append((int(round(16 * math.cos(math.radians(ang)))), int(round(16 * math.sin(math.radians(ang))))))
    for (ux, uy) in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        for d in (33, 58, 80):
            spawn_at.append((ux * d + uy * 1, uy * d + ux * 1))
    for k in range(16):
        ang = math.radians(11.25 + 22.5 * k)
        spawn_at.append((int(round(99.5 * math.cos(ang))), int(round(99.5 * math.sin(ang)))))
    return Place("The Tangle", "jungle", R, c, JUNGLE_TREE, spawn_at, doors=[d for d in doors if d is not None])


def _deck(c, cells_of, lo=TANGLE_RINGS[0][0], hi=TANGLE_RINGS[1][1]):
    """Planks over every cell of `cells_of` (x, y) between the two rings' outer edges."""
    for (x, y) in cells_of:
        if lo <= math.hypot(x, y) <= hi:
            c.put(x, y, PLANKS)


def _rect(x0, y0, w, h):
    return [(x, y) for y in range(y0, y0 + h) for x in range(x0, x0 + w)]


def tangle_tree(c):
    """The Great Tree: a mass of great trees on a mound of moss in the middle of the deck, glowing toadstools
    at its foot all round but before it (where its first quest giver stands, toward the eye); behind it,
    under its roots, the vault of stone that is the bank, its door on its face toward the west way. Returns
    the bank's door."""
    for dy in range(-8, 9):
        for dx in range(-8, 9):
            d = math.hypot(dx, dy)
            if d <= 4.6:
                c.put(dx, dy, JUNGLE_TREE)
            elif d <= 7.4:
                c.put(dx, dy, MOSS)
    for ang in (100, 160, 205, 250, 295, 350):
        x, y = int(round(5.3 * math.cos(math.radians(ang)))), int(round(5.3 * math.sin(math.radians(ang))))
        c.put(x, y, GLOWCAP)
    # the vault, on a deck of its own behind the tree, which the plaza's runs into
    for (x, y) in _rect(-23, -23, 21, 21):
        if c.get(x, y) == BLACKWATER:
            c.put(x, y, PLANKS)
    c.building(-17, -17, 9, 9, HALL, SLATE_ROOF)
    return door(c, "bank", -15, -8, "s", GLOWCAP)


def tangle_longhouses(c):
    """The longhouses, up the screen to the north-west: thatched halls seven across and nineteen long, each on
    a deck of its own over the water: one off the north way, one off the west way, and one between them
    out on the water, a pier seven wide from its deck to the inner ring. The one off the north way is the
    tavern, its door on its face toward the way. Returns the tavern's door."""
    _deck(c, _rect(-32, -90, 29, 31))
    c.building(-26, -84, 7, 19, THATCH)
    tavern = door(c, "tavern", -19, -77, "e", GLOWCAP)
    _deck(c, _rect(-90, -32, 31, 29))
    c.building(-84, -26, 19, 7, THATCH)
    _deck(c, _rect(-68, -62, 31, 19))
    _deck(c, _rect(-44, -44, 7, 15))
    c.building(-62, -56, 19, 7, THATCH)
    return tavern


def tangle_market(c):
    """The floating market, to the north-east: a wide deck along the east way between the rings, stalls in
    rows on it with crates at their ends, its hall (the shop, thatched) at its far edge with its door toward
    the stalls, and two boats moored past the hall, planks with crates in them. Returns the shop's door."""
    _deck(c, [(x, y) for (x, y) in _rect(4, -46, 93, 43)])
    c.building(62, -46, 9, 8, THATCH)
    shop = door(c, "shop", 65, -38, "s", GLOWCAP)
    for ry in (-28, -20, -12):
        for (x0, n) in ((54, 6), (70, 6)):
            for k in range(n):
                c.put(x0 + k, ry, STALL)
            c.put(x0 + n, ry, CRATES)
    for bx in (46, 72):
        for y in range(-54, -46):
            for x in range(bx, bx + 5):
                c.put(x, y, CRATES if y == -54 else PLANKS)
    return shop


def tangle_landing(c):
    """The landing, down the screen in front of the tree: a deck along the east way's south side, crates
    stacked at its corners, and boats tied up off its far edge; open water past it."""
    _deck(c, _rect(52, 4, 30, 17))
    for (x, y) in ((52, 19), (52, 20), (53, 20), (81, 19), (81, 20), (80, 20)):
        c.put(x, y, CRATES)
    for bx in (58, 70):
        for y in range(21, 31):
            for x in range(bx, bx + 5):
                c.put(x, y, CRATES if y == 30 else PLANKS)


def tangle_frog_pools(c):
    """The frog pools, to the south-west: a deck over all of that quarter between the rings, and lily pools
    let into it, mangroves standing in their edges, decks seven and more wide between them; and the huts of
    the Mudslinger's people, thatched, here and there between the pools."""
    _deck(c, [(x, y) for (x, y) in _rect(-96, 4, 93, 93)])
    pools = []
    for k in range(200):
        ang = math.radians(96 + 78 * h01(k, 1, 2611))
        d = 56 + 36 * h01(k, 2, 2611)
        x, y = int(round(d * math.cos(ang))), int(round(d * math.sin(ang)))
        r = 4.6 + 2.8 * h01(k, 3, 2611)
        if x > -10 or y < 10 or d - r < 53 or d + r > 94:
            continue
        if all(math.hypot(x - px, y - py) >= r + pr + 7 for (px, py, pr) in pools):
            pools.append((x, y, r))
    for k, (x, y, r) in enumerate(pools):
        p = Canvas()
        p.blob(0, 0, r, BLACKWATER, k * 1.7, wobble=0.15)
        _rim(p, BLACKWATER, k + 31, MANGROVE, 0.3)
        for (px, py), t in p.cells.items():
            c.put(x + px, y + py, t)
    huts = 0
    for k in range(60):
        ang, d = math.radians(98 + 74 * h01(k, 4, 2611)), 58 + 30 * h01(k, 5, 2611)
        x0, y0 = int(round(d * math.cos(ang))) - 3, int(round(d * math.sin(ang))) - 3
        if huts < 5 and x0 + 6 < -8 and y0 > 8 and all(math.hypot(x0 + 3 - px, y0 + 3 - py) >= pr + 9 for (px, py, pr) in pools) \
                and all(c.get(x, y) == PLANKS for (x, y) in _rect(x0 - 5, y0 - 5, 16, 16)):
            c.building(x0, y0, 6, 6, THATCH)
            huts += 1


def tangle_water(c):
    """The lagoon between the decks: islands of mangroves standing in it, and glowing toadstools on tussocks
    a cell off the boardwalks' edges, the town's lamps, so the ways are lit across the water."""
    water = {p for p, t in c.cells.items() if t == BLACKWATER}
    # glowcaps a cell off the ways in, every dozen cells, by turns either side
    for (ux, uy) in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        for k, d in enumerate(range(26, 104, 12)):
            side = 1 if k % 2 == 0 else -1
            p = (ux * d - uy * side * 4, uy * d + ux * side * 4)
            if p in water:
                c.put(*p, GLOWCAP)
    # mangroves in clumps out in the water, clear of the decks
    for k in range(160):
        ang, d = 6.283 * h01(k, 1, 2621), 24 + 84 * h01(k, 2, 2621)
        x, y = int(round(d * math.cos(ang))), int(round(d * math.sin(ang)))
        r = 1.6 + 1.6 * h01(k, 3, 2621)
        if all(c.get(x + ox, y + oy) == BLACKWATER for oy in range(-6, 7) for ox in range(-6, 7)):
            clump = Canvas()
            clump.blob(0, 0, r, MANGROVE, k * 0.7, wobble=0.25)
            for (px, py), t in clump.cells.items():
                c.put(x + px, y + py, t)


# ---------------------------------------------------------------------------
# The Aerie
# ---------------------------------------------------------------------------

AERIE_R = 110
# The Mews' rows of small houses: five cells deep, a lane seven wide before each row (a door's step and
# whoever comes out of it fit in one), the houses five to seven across with an alley five wide or a yard seven
# wide between two (a roc's nest in it)
MEWS_DEEP, MEWS_PITCH = 5, 12


def aerie():
    """The Aerie's town (plans/mmo-zones-4-aerie.md): an eyrie-town on the summit of the zone's spiral, white
    stone under blue slate, brass on everything, a balustrade of marble round it and the summit's pines and
    boulders beyond. Ways in from the four gates to the Roost in the middle, a round perch-tower of marble with
    columns at its foot on a plaza with a wind-rose let into it in star paving; up the screen to the north-east
    the Observatory, wings of marble under slate round a court of star paving where crystals stand, its rotunda
    in the far wing and the bank's door on the court; east of it the Storm Spire, a keep with a ring of
    lightning rods round it; down the screen to the south-east the Landing, an open field of flagstones hung
    with banners, stalls along its far side, between the two ways the roads come in by over their bridges; to
    the north-west the Mews, rows of small houses with the rocs' nests in the yards between them (the shop, the
    Fletcher's Loft, one of them); to the south-west the Valkyries' hall, the biggest house in town, in three
    wings round two courts (the tavern, the Thunderhead). Not symmetric: no match is played here."""
    R = AERIE_R
    c = Canvas()
    reach = R + 12
    for dy in range(-reach, reach + 1):
        for dx in range(-reach, reach + 1):
            d = math.hypot(dx, dy)
            a = min(abs(dx), abs(dy))
            if d > R + 3:
                r = h01(dx + 500, dy + 500, 2701)
                t = PINE if r < 0.6 else ROCK if r < 0.85 else BUSH      # the summit's edge past the balustrade
            elif d >= R:
                t = MARBLE                        # the balustrade round the town
            elif d <= 24:
                t = STONE                         # the Roost's plaza
            elif a <= 4:
                t = STONE                         # the four ways in, from the gates to the plaza
            elif d > R - 6:
                t = GRASS                         # the green under the balustrade
            elif d > R - 13:
                t = STONE                         # the ring road
            else:
                t = GRASS                         # alpine lawns between the quarters, until something is built
            c.put(dx, dy, t)

    # towers on the balustrade at uneven steps, standing out from it; a pair at each gate with a lightning rod
    # inside each, against the balustrade
    ang, k = 11.0, 0
    while ang < 360.0:
        x, y = (R + 3.2) * math.cos(math.radians(ang)), (R + 3.2) * math.sin(math.radians(ang))
        if min(abs(x), abs(y)) > 17:
            c.disc(int(round(x)), int(round(y)), 3.0 + h01(k, 2, 2703) * 0.6, MARBLE)
        ang += 19.0 + h01(k, 1, 2703) * 11.0
        k += 1
    for (ux, uy) in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        for side in (-1, 1):
            c.disc(ux * (R + 3) - uy * side * 9, uy * (R + 3) + ux * side * 9, 3.6, MARBLE)
            c.put(ux * (R - 1) - uy * side * 9, uy * (R - 1) + ux * side * 9, LIGHTNING_ROD)
    # pines along the green, a boulder now and then, four and five cells in from the balustrade
    for k in range(80):
        ang = math.radians(360.0 * (k + 0.5) / 80)
        x, y = int(round((R - 4.6) * math.cos(ang))), int(round((R - 4.6) * math.sin(ang)))
        if min(abs(x), abs(y)) > 14 and c.get(x, y) == GRASS:
            c.put(x, y, ROCK if h01(k, 3, 2705) < 0.2 else PINE)

    aerie_roost(c)
    doors = [aerie_mews(c), aerie_hall(c), aerie_observatory(c)]
    aerie_spire(c)
    aerie_landing(c)

    # where the ground is still bare for eleven cells each way (but on the Landing, which is meant to be open), a
    # pine (now and then a statue, or a lightning rod), on a round of grass where it is paving
    bare = (STONE, GRASS)
    for gy in range(-R, R + 1, 9):
        for gx in range(-R, R + 1, 9):
            x, y = gx + int(h01(gx + 500, gy + 500, 2707) * 3), gy + int(h01(gx + 500, gy + 500, 2709) * 3)
            d = math.hypot(x, y)
            if d < 30 or d > R - 20 or min(abs(x), abs(y)) < 12 or \
                    (x > 0 and y > 0 and math.hypot(max(0, x - 54), max(0, y - 54)) <= 18):
                continue
            if all(c.get(x + ox, y + oy) in bare for oy in range(-5, 6) for ox in range(-5, 6)):
                r = h01(gx + 500, gy + 500, 2711)
                if c.get(x, y) == STONE:
                    c.disc(x, y, 2.6, GRASS)
                c.put(x, y, LIGHTNING_ROD if r < 0.15 else STATUE if r < 0.3 else PINE)

    spawn_at = []
    for k in range(8):
        ang = math.radians(22.5 + 45 * k)
        spawn_at.append((int(round(17 * math.cos(ang))), int(round(17 * math.sin(ang)))))
    for (ux, uy) in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        for d in (36, 58, 80, 100):
            spawn_at.append((ux * d + uy * 2, uy * d + ux * 2))
    for k in range(16):
        ang = math.radians(11.25 + 22.5 * k)
        spawn_at.append((int(round((R - 9.5) * math.cos(ang))), int(round((R - 9.5) * math.sin(ang)))))
    return Place("The Aerie", "clouds", R, c, PINE, spawn_at, doors=doors)


def aerie_roost(c):
    """The Roost, in the middle: a round perch-tower of marble under slate, eight columns standing round its foot
    (none on the diagonal toward the eye, where the zone's first giver stands before it), on the plaza, and let
    into the plaza in star paving a wind-rose, its four long points along the ways and four short ones between."""
    for dy in range(-23, 24):
        for dx in range(-23, 24):
            d = math.hypot(dx, dy)
            if d < 9.5 or d > 23:
                continue
            ang = math.degrees(math.atan2(dy, dx)) % 360.0
            k = int(round(ang / 45.0)) % 8
            off = abs(((ang - 45.0 * k) + 180.0) % 360.0 - 180.0)      # degrees from the nearest point
            tip = 22.0 if k % 2 == 0 else 15.0
            if d <= tip - (tip - 9.5) * off / 22.5:
                c.put(dx, dy, STAR_PAVING)
    tower = [(x, y) for y in range(-5, 6) for x in range(-5, 6) if math.hypot(x, y) <= 4.6]
    c.mass(tower, MARBLE, SLATE_ROOF)
    c.ring_of(0, 0, 8, 8, COLUMN, turn=math.radians(22.5))


def aerie_observatory(c):
    """The Observatory, up the screen to the north-east beside the north way, where the causeway comes in: wings of
    marble under slate round three sides of a court of star paving (the far wing along x, the two others along y),
    open toward the middle of the town; a rotunda in the far wing; crystals standing in the court in two rows of
    three; the bank's door (the Sky Vault) in the far wing's face on the court. Returns the bank's door."""
    c.rect(19, -71, 27, 26, STAR_PAVING)
    wings = {(x, y) for y in range(-78, -71) for x in range(12, 53)}
    wings |= {(x, y) for y in range(-71, -45) for x in range(12, 19)}
    wings |= {(x, y) for y in range(-71, -45) for x in range(46, 53)}
    wings |= {(x, y) for y in range(-87, -72) for x in range(25, 40) if math.hypot(x - 32, y + 80) <= 6.5}
    c.mass(wings, MARBLE, SLATE_ROOF)
    for y in (-62, -54):
        for x in (26, 32, 38):
            c.put(x, y, CRYSTAL)
    return door(c, "bank", 24, -71, "s", LAMP)


def aerie_spire(c):
    """The Storm Spire, east of the Observatory beside the east way: a keep of dark stone under slate, and round
    it a ring of ten lightning rods, which draw the storms off the town."""
    c.building(67, -33, 11, 11, CASTLE, SLATE_ROOF)
    c.ring_of(72, -28, 12, 10, LIGHTNING_ROD)


def aerie_landing(c):
    """The Landing, down the screen to the south-east between the east way and the south way, which the two roads
    come into the town by over their bridges: an open field of flagstones from the plaza out to a lawn, banners
    standing in two lines across it as a field's markers do, a lightning rod at each end of each line, and stalls
    in two rows along its far side with crates at their ends."""
    for y in range(5, 67):
        for x in range(5, 67):
            if math.hypot(x, y) > 24 and math.hypot(max(0, x - 54), max(0, y - 54)) <= 12:
                c.put(x, y, STONE)
    for ly in (30, 46):
        c.put(12, ly, LIGHTNING_ROD)
        for x in range(20, 54, 8):
            c.put(x, ly, BANNER)
        c.put(58, ly, LIGHTNING_ROD)
    for y0 in (56, 62):
        for x0 in (14, 30):
            for k in range(6):
                c.put(x0 + k, y0, STALL)
            c.put(x0 + 6, y0, CRATES)


def aerie_row(c, front, salt):
    """A row of the Mews along x, the houses' front walls (their +y faces, which the camera sees) on the row
    `front` and MEWS_DEEP back from it: small houses of timber under slate five to seven across, from as far west
    as the ring road lets the row's far corner come to ten cells short of the north way, an alley five wide or a
    yard seven wide between two, a roc's nest in a yard; a lamp in the lane at every other alley's mouth, against
    the house before it. Returns the houses, (x0, y0, w, h)."""
    R = AERIE_R
    y0 = front - MEWS_DEEP + 1
    far = int(math.sqrt(max(0.0, (R - 14) ** 2 - y0 * y0)))
    x = -far + int(h01(front + 500, salt, 2721) * 4)
    houses = []
    k = 0
    while True:
        w = 5 + int(h01(x + 500, front + 500, 2723 + salt) * 3)
        if x + w - 1 > -10:
            break
        c.building(x, y0, w, MEWS_DEEP, HOUSE, SLATE_ROOF)
        houses.append((x, y0, w, MEWS_DEEP))
        yard = h01(x + 500, front + 500, 2725 + salt) < 0.35
        gap = 7 if yard else 5
        if yard and x + w + gap + 4 <= -10:
            c.put(x + w + 3, y0 + MEWS_DEEP // 2, NEST)
        elif k % 2 == 0:
            c.put(x + w - 1, front + 1, LAMP)
        x += w + gap
        k += 1
    return houses


def aerie_mews(c):
    """The Mews, up the screen to the north-west: rows of small houses along lanes seven wide, from the west way
    up to the ring road, the rocs' nests in the yards between them. The shop (the Fletcher's Loft) is the middle
    house of the third row up, its door in the middle of its front. Returns the shop's door."""
    shop = None
    for j in range(7):
        front = -14 - MEWS_PITCH * j
        if front - MEWS_DEEP + 1 < -(AERIE_R - 22):
            break
        houses = aerie_row(c, front, j)
        if j == 2 and houses:
            x0, y0, w, h = houses[len(houses) // 2]
            shop = door(c, "shop", x0 + (w - 3) // 2, front + 1, "s", LAMP)
    return shop


def aerie_hall(c):
    """The Valkyries' hall, down the screen to the south-west: the biggest house in town, a long hall of stone
    under slate along x with three wings running south from it round two courts open toward the camera, a
    statue of a Valkyrie in the west court; the tavern (the Thunderhead), its door in the hall's face on the east
    court. Returns the tavern's door."""
    hall = {(x, y) for y in range(30, 37) for x in range(-74, -29)}
    for (x0, x1) in ((-74, -68), (-55, -49), (-36, -30)):
        hall |= {(x, y) for y in range(37, 61) for x in range(x0, x1 + 1)}
    c.mass(hall, HALL, SLATE_ROOF)
    c.put(-62, 50, STATUE)
    return door(c, "tavern", -44, 37, "s", LAMP)


# ---------------------------------------------------------------------------
# The Shogunate
# ---------------------------------------------------------------------------

SHOGUNATE_R = 110
# The market street's shops: six cells deep, the street between the two rows eleven wide (a stall before a
# shop and a lantern at an alley's mouth leave seven of it), the shops five to seven across with an alley
# five wide between two
SHOP_DEEP = 6


def shogunate():
    """The Shogunate's town (plans/mmo-zones-5-shogunate.md): a castle town at the pivot of the zone's fan, a
    white wall under a cap of tiles round it and a moat outside that, red bridges where the four ways cross it,
    cherries and maples along the green inside. In the middle a cherry on a round of fallen petals in a square of
    flagstones, stone lanterns round it. Up the screen to the north-west the castle: a moat round an island of
    dressed stone, two red bridges over it, cherries along its bank, and in a court of gravel the keep, white
    walls under blue-grey roofs with its upper tier standing in the lower's roof; the Rice Exchange (the bank), a
    storehouse of white plaster, by its south bridge. To the north-east the temple garden: a pond with a red bridge
    over it, torii either side of its ways in, stone lanterns down them, the temple's hall and a small pagoda.
    Down the screen to the south-east the market street: one long street of small shops facing each other,
    stalls before them and lanterns at the alleys (the Lantern Market, the shop, among them), and a row of houses
    behind. To the south-west the dojo, a hall round a yard of gravel with banners at its gate, and the tea
    houses, thatched among cherries, the biggest of them the Jade Teahouse (the tavern). Not symmetric: no
    match is played here."""
    R = SHOGUNATE_R
    c = Canvas()
    reach = R + 12
    for dy in range(-reach, reach + 1):
        for dx in range(-reach, reach + 1):
            d = math.hypot(dx, dy)
            a = min(abs(dx), abs(dy))
            if d > R + 3:
                t = WATER                         # the moat
            elif d >= R:
                t = SHOJI                         # the town's wall: white plaster under a cap of tiles
            elif d <= 2.6:
                t = PETALS                        # the round under the cherry in the middle
            elif d <= 22:
                t = STONE                         # the square
            elif a <= 4:
                t = STONE                         # the four ways in, from the gates to the square
            elif d > R - 6:
                t = GRASS                         # the green under the wall
            elif d > R - 13:
                t = STONE                         # the ring road
            elif gm.noise(dx + 500, dy + 500, 6.0, 2913) > 0.64:
                t = PETALS                        # commons between the quarters, blossom fallen on them
            else:
                t = GRASS
            c.put(dx, dy, t)
    c.put(0, 0, SAKURA)                           # the cherry in the middle of the town
    c.ring_of(0, 0, 11, 8, STONE_LANTERN, turn=math.radians(22.5))

    # bastions of dressed stone on the wall at uneven steps, standing out into the moat; a pair at each gate
    # with a stone lantern inside each, against it (`wall`, the built stone drawn as a mass: the castle stone's
    # battlements and heraldic shields made them a knight's towers)
    ang, k = 13.0, 0
    while ang < 360.0:
        x, y = (R + 3.2) * math.cos(math.radians(ang)), (R + 3.2) * math.sin(math.radians(ang))
        if min(abs(x), abs(y)) > 17:
            c.disc(int(round(x)), int(round(y)), 3.0 + h01(k, 2, 2903) * 0.7, WALL)
        ang += 21.0 + h01(k, 1, 2903) * 14.0
        k += 1
    for (ux, uy) in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        for side in (-1, 1):
            c.disc(ux * (R + 3) - uy * side * 9, uy * (R + 3) + ux * side * 9, 3.6, WALL)
            c.put(ux * (R - 1) - uy * side * 9, uy * (R - 1) + ux * side * 9, STONE_LANTERN)
    # cherries along the green, a maple now and then, four and five cells in from the wall (a maple's red,
    # not a pine: the pine is a snowy fir, and in a town of blossom in spring it said winter)
    for k in range(80):
        ang = math.radians(360.0 * (k + 0.5) / 80)
        x, y = int(round((R - 4.6) * math.cos(ang))), int(round((R - 4.6) * math.sin(ang)))
        if min(abs(x), abs(y)) > 14 and c.get(x, y) == GRASS:
            c.put(x, y, MAPLE if h01(k, 3, 2905) < 0.25 else SAKURA)

    doors = [shogunate_market(c), shogunate_teahouses(c), shogunate_castle(c)]
    shogunate_temple(c)
    shogunate_dojo(c)

    # where the ground is still bare for eleven cells each way, a cherry (now and then a stone lantern, or a
    # maple), on a round of grass where it is paving
    bare = (STONE, GRASS, PETALS)
    for gy in range(-R, R + 1, 9):
        for gx in range(-R, R + 1, 9):
            x, y = gx + int(h01(gx + 500, gy + 500, 2907) * 3), gy + int(h01(gx + 500, gy + 500, 2909) * 3)
            d = math.hypot(x, y)
            if d < 30 or d > R - 20 or min(abs(x), abs(y)) < 12:
                continue
            if all(c.get(x + ox, y + oy) in bare for oy in range(-5, 6) for ox in range(-5, 6)):
                r = h01(gx + 500, gy + 500, 2911)
                if c.get(x, y) == STONE:
                    c.disc(x, y, 2.6, GRASS)
                c.put(x, y, STONE_LANTERN if r < 0.15 else MAPLE if r < 0.3 else SAKURA)

    spawn_at = []
    for k in range(8):
        ang = math.radians(22.5 + 45 * k)
        spawn_at.append((int(round(17 * math.cos(ang))), int(round(17 * math.sin(ang)))))
    for (ux, uy) in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        for d in (36, 58, 80, 100):
            spawn_at.append((ux * d + uy * 2, uy * d + ux * 2))
    for k in range(16):
        ang = math.radians(11.25 + 22.5 * k)
        spawn_at.append((int(round((R - 9.5) * math.cos(ang))), int(round((R - 9.5) * math.sin(ang)))))
    return Place("The Shogunate", "blossom", R, c, WATER, spawn_at, doors=doors)


def shogunate_castle(c):
    """The castle, up the screen to the north-west: a moat four wide round an island, its edge a base of dressed
    stone two deep (`wall`, the built stone that is drawn as a mass: the castle stone's battlements and heraldic
    shields made it a knight's), a red bridge seven wide over the moat toward the north way and another toward the west way,
    cherries along the moat's bank; on the island a court of gravel and the keep, white walls under blue-grey
    roofs, its upper tier standing in the lower's roof, stone lanterns at its doors. By the south bridge, across
    the street from it, the Rice Exchange: a storehouse of white plaster under slate, its door on the street
    (the bank). Returns the bank's door."""
    lo, hi = -67, -24
    for y in range(lo, hi + 1):
        for x in range(lo, hi + 1):
            edge = min(x - lo, y - lo, hi - x, hi - y)
            c.put(x, y, WATER if edge < 4 else WALL if edge < 6 else GRAVEL)
    # the bridges, and the gaps in the base where they come onto the island
    for k in range(-49, -42):
        for j in range(hi - 5, hi + 1):
            t = RED_PLANKS if j > hi - 4 else GRAVEL
            c.put(j, k, t)                        # toward the north way, the island's +x side
            c.put(k, j, t)                        # toward the west way, its +y side
    # the keep: its lower tier a hall of white walls round a roof of slate, and in that roof the upper tier's
    # white walls and its own roof
    keep = {(x, y) for y in range(-55, -36) for x in range(-55, -36)}
    c.mass(keep, SHOJI, SLATE_ROOF)
    c.building(-50, -50, 9, 9, SHOJI, SLATE_ROOF)
    for (x, y) in ((-36, -50), (-36, -42), (-50, -36), (-42, -36)):
        c.put(x, y, STONE_LANTERN)                # at the keep's doors, against its walls
    # cherries along the moat's bank, against the water; stone lanterns at the bridges' feet
    for k in (-64, -58, -36, -30):
        c.put(hi + 1, k, SAKURA)
        c.put(k, hi + 1, SAKURA)
        c.put(lo - 1, k, SAKURA)
        c.put(k, lo - 1, SAKURA)
    for k in (-50, -42):
        c.put(hi + 1, k, STONE_LANTERN)
        c.put(k, hi + 1, STONE_LANTERN)
    # the Rice Exchange, a storehouse of white plaster under slate across the street from the south bridge
    c.building(-64, -17, 11, 6, SHOJI, SLATE_ROOF)
    return door(c, "bank", -60, -11, "s", STONE_LANTERN)


def shogunate_temple(c):
    """The temple garden, up the screen to the north-east: moss and fallen petals, a pond with sand at its edge
    and a red bridge straight over it, the temple's hall of white walls under slate beyond it, a small pagoda;
    a walk of flagstones in to it from the north way and another from the east way, a torii either side of
    each where it leaves the way and stone lanterns down both sides of it."""
    for y in range(-96, -5):
        for x in range(6, 97):
            if math.hypot(x, y) <= SHOGUNATE_R - 14 and min(x, -y) >= 6 and c.get(x, y) in (GRASS, PETALS):
                c.put(x, y, MOSS if gm.noise(x + 500, y + 500, 7.0, 2921) > 0.6 else c.get(x, y))
    # the pond, sand round it, the bridge over it along x
    c.blob(40, -46, 13.5, SAND, 3.1, wobble=0.12)
    c.blob(40, -46, 11.0, WATER, 3.1, wobble=0.12)
    for y in range(-49, -42):
        for x in range(24, 57):
            if c.get(x, y) == WATER:
                c.put(x, y, RED_PLANKS)
    # the walks: from the north way east to the pond's bridge and on from it to the hall, and from the east way
    # north to the hall
    for y in range(-48, -43):
        for x in range(5, 72):
            if c.get(x, y) != RED_PLANKS:
                c.put(x, y, STONE)
    for x in range(64, 69):
        for y in range(-52, -4):
            c.put(x, y, STONE)
    for (x, y) in ((9, -49), (9, -42), (63, -9), (69, -9)):
        c.put(x, y, TORII)
    for x in (15, 21):
        c.put(x, -49, STONE_LANTERN)
        c.put(x, -42, STONE_LANTERN)
    for y in range(-16, -40, -7):
        c.put(63, y, STONE_LANTERN)
        c.put(69, y, STONE_LANTERN)
    # the temple's hall, where the two walks meet past the pond, and the pagoda north of the pond
    c.building(60, -60, 13, 8, SHOJI, SLATE_ROOF)
    c.building(22, -78, 5, 5, SHOJI, SLATE_ROOF)
    for (x, y) in ((21, -73), (27, -73)):
        c.put(x, y, STONE_LANTERN)


def shogunate_market(c):
    """The market street, down the screen to the south-east: one long street along x, eleven wide, the shops in a
    row either side of it, white walls under slate five to seven across with an alley five wide between two;
    stalls before some of them, a stone lantern at each alley's mouth; a row of houses behind the far row along a
    lane of their own. The shop (the Lantern Market) is a shop of the near row, its door on the street. Returns the
    shop's door."""
    R = SHOGUNATE_R
    y_near, y_far = 44, 56                        # the two rows' fronts: the street between, rows 45 to 55

    def out_to(y):
        return int(math.sqrt(max(0.0, (R - 15) ** 2 - y * y)))
    for y in range(y_near + 1, y_far):
        for x in range(5, out_to(y) + 1):
            c.put(x, y, STONE)
    shop = None
    for (front, deep, sgn, salt) in ((y_near, SHOP_DEEP, -1, 0), (y_far, SHOP_DEEP, 1, 1)):
        x = 9 + int(h01(front, salt, 2931) * 3)
        k = 0
        y0 = front - deep + 1 if sgn < 0 else front
        far_y = y0 if sgn < 0 else y0 + deep - 1
        while True:
            w = 5 + int(h01(x + 500, front + 500, 2933 + salt) * 3)
            if x + w - 1 > out_to(far_y + (0 if sgn < 0 else 1)) - 2:
                break
            c.building(x, y0, w, deep, SHOJI, SLATE_ROOF)
            if sgn < 0 and shop is None and x >= 30:
                # its door at its far end, so the door's light and the alley's lantern stand side by side
                shop = door(c, "shop", x + w - 4, front + 1, "s", STONE_LANTERN)
            elif sgn < 0 and h01(x, front, 2935) < 0.5:
                for kk in range(1, w):
                    c.put(x + kk, front + 1, STALL)
            if k % 2 == 0:
                c.put(x + w, front + (1 if sgn < 0 else -1), STONE_LANTERN)
            x += w + 5
            k += 1
    # a row of houses behind the far row, facing a lane of their own
    lane = 80
    for y in range(lane - 3, lane + 4):
        for x in range(5, out_to(y) + 1):
            c.put(x, y, STONE)
    x = 9
    while True:
        w = 6 + int(h01(x + 500, lane, 2937) * 3)
        if x + w - 1 > out_to(lane - 4) - 2:
            break
        c.building(x, lane - 9, w, 6, SHOJI, SLATE_ROOF)
        x += w + 5
    return shop


def shogunate_dojo(c):
    """The dojo, to the south-west beside the west way: a hall of white walls under slate in a ring round a yard
    of gravel, its gate seven wide toward the west way with a banner either side of it, a stone lantern in each
    of the yard's far corners."""
    lo_x, hi_x, lo_y, hi_y = -82, -50, 12, 44
    ring = set()
    for y in range(lo_y, hi_y + 1):
        for x in range(lo_x, hi_x + 1):
            edge = min(x - lo_x, y - lo_y, hi_x - x, hi_y - y)
            if edge < 6:
                ring.add((x, y))
            else:
                c.put(x, y, GRAVEL)
    gate_x = (lo_x + hi_x) // 2
    ring -= {(x, y) for y in range(lo_y, lo_y + 6) for x in range(gate_x - 3, gate_x + 4)}
    for y in range(lo_y, lo_y + 6):
        for x in range(gate_x - 3, gate_x + 4):
            c.put(x, y, GRAVEL)
    c.mass(ring, SHOJI, SLATE_ROOF)
    c.put(gate_x - 4, lo_y - 1, BANNER)
    c.put(gate_x + 4, lo_y - 1, BANNER)
    c.put(lo_x + 6, hi_y - 6, STONE_LANTERN)
    c.put(hi_x - 6, hi_y - 6, STONE_LANTERN)


def shogunate_teahouses(c):
    """The tea houses, to the south-west between the dojo and the south way: thatched houses among cherries on
    grass strewn with petals, and the biggest of them the Jade Teahouse, white walls under slate, its door toward
    the south way (the tavern). Returns the tavern's door."""
    c.building(-34, 52, 13, 7, SHOJI, SLATE_ROOF)
    tavern = door(c, "tavern", -29, 59, "s", STONE_LANTERN)
    for (x0, y0, w, h) in ((-58, 56, 7, 5), (-46, 70, 5, 7), (-30, 76, 7, 5), (-64, 72, 7, 5), (-20, 64, 5, 7)):
        c.building(x0, y0, w, h, THATCH)
    return tavern


# ---------------------------------------------------------------------------
# The Metropolis's town: the Core
# ---------------------------------------------------------------------------

METROPOLIS_R = 108
CORE_RING = 6           # the ring of towers round the Core: from R out, this many cells deep
CORE_PLAZA = 22         # the plaza in the middle, a square: this far out along x and y
CORE_KEEP = 96          # what stands in a quarter keeps inside this (five cells from the ring road)


def metropolis():
    """The Metropolis's town, the Core (plans/mmo-zones-6-metropolis.md): a disc of the city inside a ring of towers,
    their walls lit and their roofs of two heights, broken only where its four avenues of steel go out to the strip,
    and a ring road of asphalt inside them that nothing stands on. In the middle the plaza, a square of steel set with
    panels of lit glass, a plasma core on a plinth of deck in a ring of masts where a fountain would be. Steel is built
    in pieces and keeps its cells' edges (nothing spills over it): round, the plaza and a ring road of it had a
    staircase for an edge, so steel here is laid square to the grid or not at all. Up the screen to the north-east the Exchange: the
    Data Vault (the bank), a glass tower in three wings round a forecourt of lit glass. Down the screen to the
    south-east the arcade: two rows of small fronts facing across a street, a sign against every one, the brightest
    street in the game, Byte and Bolt (the shop) on its corner nearest the plaza and the Neon Noodle (the tavern) along
    it. Up the screen to the north-west the labs: courts of the deck's teal plate with a small tower at each corner,
    force fields for fences and a plasma core in each. To the south-west the transit hall: one long hall, a deck of
    teal plate before it, containers and crates at its end. Elsewhere small towers on the asphalt, a sign against
    each, and masts. Not symmetric: no match is played here."""
    R = METROPOLIS_R
    c = Canvas()
    reach = R + 12
    for dy in range(-reach, reach + 1):
        for dx in range(-reach, reach + 1):
            d = math.hypot(dx, dy)
            a = min(abs(dx), abs(dy))
            if d >= R:
                t = ASPHALT                       # under the ring of towers, and the street outside it
            elif max(abs(dx), abs(dy)) <= CORE_PLAZA:
                t = METAL                         # the plaza
            elif a <= 4:
                t = METAL                         # the four avenues, from the plaza out through the ring
            else:
                t = ASPHALT                       # (the ring road inside the towers is kept clear: CORE_KEEP)
            c.put(dx, dy, t)
    core_ring(c, R)
    core_plaza(c)
    doors = core_arcade(c) + [core_exchange(c)]
    core_labs(c)
    core_transit(c)
    core_infill(c, R)

    spawn_at = []
    for k in range(8):
        ang = math.radians(45 * k)
        spawn_at.append((int(round(17 * math.cos(ang))), int(round(17 * math.sin(ang)))))
    for (ux, uy) in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        for d in (36, 58, 80, 98):
            spawn_at.append((ux * d + uy * 2, uy * d + ux * 2))
    for k in range(16):
        ang = math.radians(11.25 + 22.5 * k)
        spawn_at.append((int(round((R - 3.5) * math.cos(ang))), int(round((R - 3.5) * math.sin(ang)))))
    return Place("The Metropolis", "cityscape", R, c, ASPHALT, spawn_at, doors=doors)


def core_ring(c, R):
    """The ring of towers round the Core, CORE_RING deep from R out, broken nine cells wide where the avenues go out
    (generate_realm cuts the gates' seven of steel through each break): in each quarter of it, towers of a dozen to
    sixteen cells along it, each a mass of its own (its wall round its roof a storey higher, so two side by side are a
    slot of the wall's height between two roofs), one in four a storey lower (all wall)."""
    quarters = {}
    k = R + CORE_RING
    for y in range(-k, k + 1):
        for x in range(-k, k + 1):
            if R <= math.hypot(x, y) < R + CORE_RING and min(abs(x), abs(y)) > 4:
                q = (x > 0, y > 0)
                quarters.setdefault(q, []).append((x, y))
    for qi, (q, cells) in enumerate(sorted(quarters.items())):
        # along the quarter's arc, from one avenue's break to the next
        def along(p):
            return math.atan2(abs(p[1]), abs(p[0])) * (R + CORE_RING / 2.0)
        cells.sort(key=along)
        length = along(cells[-1]) - along(cells[0])
        n = max(1, int(round(length / 14.0)))
        cuts = [along(cells[0]) + length * i / n + (h01(qi, i, 2951) - 0.5) * 4.0 for i in range(1, n)]
        towers = [[] for _ in range(n)]
        for p in cells:
            towers[sum(1 for cut in cuts if along(p) >= cut)].append(p)
        for i, tower in enumerate(towers):
            c.mass(tower, TOWER_WALL, None if h01(qi, i, 2953) < 0.25 else ROOFTOP)


def core_plaza(c):
    """The plaza: steel set with panels of lit glass, three cells square, sixteen of them, eight and sixteen cells out
    along x and y (each whole and the four ways across the plaza between them); the plasma core on its plinth of deck
    in the middle, and a ring of eight masts round it where a fountain would be."""
    panel = (7, 8, 9, 15, 16, 17)
    for y in range(-CORE_PLAZA, CORE_PLAZA + 1):
        for x in range(-CORE_PLAZA, CORE_PLAZA + 1):
            if abs(x) in panel and abs(y) in panel:
                c.put(x, y, GLASS)
    c.disc(0, 0, 2.6, CIRCUIT)
    c.put(0, 0, PLASMA)
    c.ring_of(0, 0, 11, 8, PYLON, turn=math.radians(22.5))


def core_exchange(c):
    """The Exchange, up the screen to the north-east: the Data Vault (the bank), a glass tower in three wings seven
    across round a forecourt of lit glass that opens to the south, toward the east avenue; its door in the middle of
    the north wing's face across the forecourt, the bank's sign and a neon sign either side of it, and a mast either
    side of the forecourt's mouth. Returns the bank's door."""
    x0, x1, y0, y1 = 30, 66, -66, -30
    wings = set()
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if x <= x0 + 6 or x >= x1 - 6 or y <= y0 + 6:
                wings.add((x, y))
            else:
                c.put(x, y, GLASS)
    c.mass(wings, TOWER_WALL, ROOFTOP)
    c.put(40, y1 + 3, PYLON)
    c.put(56, y1 + 3, PYLON)
    return door(c, "bank", (x0 + x1) // 2 - 1, y0 + 7, "s", NEON_SIGN)


def core_arcade(c):
    """The arcade, down the screen to the south-east: one street along x, its two rows of small fronts five to seven
    across facing across it, a neon sign against every front, so the street between them is five wide at its
    narrowest and the brightest in the game; an alley five wide after every second or third front, and before and
    after each with a door. Byte and Bolt (the shop) is the near row's first, on its corner nearest the plaza; the
    Neon Noodle (the tavern) further along the near row. Returns the shop's door and the tavern's."""
    near0, near1 = 34, 39          # the near row: its fronts the +y face the camera sees, on the street
    far0, far1 = 47, 52            # the far row: its fronts face the other way (the street is 40 to 46)
    doors = []
    for (y0, y1, sign_y, salt) in ((near0, near1, near1 + 1, 0), (far0, far1, far0 - 1, 1)):
        def out_to(y):
            return int(math.sqrt(max(0.0, CORE_KEEP ** 2 - y * y)))
        x, k, run = 9, 0, 0
        while True:
            w = 5 + int(h01(x + 500, y0 + 500, 2961 + salt) * 3)
            # the shop on the near row's corner, then the tavern four fronts along it
            kind = "shop" if (salt == 0 and k == 0) else "tavern" if (salt == 0 and k == 4) else None
            if kind == "tavern" and run:
                x += 5                    # an alley before a door
                run = 0
            if x + w - 1 > out_to(y1 + 1) - 2:
                break
            c.building(x, y0, w, y1 - y0 + 1, TOWER_WALL, ROOFTOP)
            if kind is not None:
                doors.append(door(c, kind, x + (w - 3) // 2, sign_y, "s", NEON_SIGN))
            else:
                c.put(x + w - 2, sign_y, NEON_SIGN)
            x += w
            k += 1
            run += 1
            if kind is not None or run >= 2 + int(h01(x, y0, 2963 + salt) * 2):
                x += 5                    # an alley five wide
                run = 0
    return doors


def core_labs(c):
    """The labs, up the screen to the north-west: courts of the deck's teal plate, a small tower at each corner of each
    and force fields between them for a fence, a gate five wide in the middle of the two sides toward the town's
    middle, a plasma core in each court's middle: Tesla's and the Graviton's."""
    for (cx, cy, h) in ((-40, -40, 11), (-74, -24, 9)):
        c.rect(cx - h, cy - h, 2 * h + 1, 2 * h + 1, CIRCUIT)
        for (sx, sy) in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
            c.building(cx + (h - 4 if sx > 0 else -h), cy + (h - 4 if sy > 0 else -h), 5, 5, TOWER_WALL, ROOFTOP)
        for t in range(-h + 5, h - 4):
            gate = abs(t) <= 2
            c.put(cx + t, cy - h, ENERGY_FIELD)                               # its north side
            c.put(cx - h, cy + t, ENERGY_FIELD)                               # its west
            c.put(cx + t, cy + h, CIRCUIT if gate else ENERGY_FIELD)          # its south, toward the middle
            c.put(cx + h, cy + t, CIRCUIT if gate else ENERGY_FIELD)          # its east
        c.put(cx, cy, PLASMA)


def core_transit(c):
    """The transit hall, to the south-west: one long hall along x in three lengths (a slot of the wall's height
    between each two roofs), its front (its +y face, toward the camera) on a deck of the stacks' teal plate with
    masts along the deck's far edge; at the hall's west end a stack of containers with crates against it."""
    y0, y1 = 31, 37
    for (x0, x1) in ((-72, -56), (-55, -39), (-38, -22)):
        c.building(x0, y0, x1 - x0 + 1, y1 - y0 + 1, TOWER_WALL, ROOFTOP)
    c.rect(-72, y1 + 1, 51, 17, CIRCUIT)
    for x in range(-68, -21, 10):
        c.put(x, 54, PYLON)
    c.rect(-80, 31, 3, 5, CONTAINER)
    c.put(-77, 33, CRATES)
    c.put(-77, 34, CRATES)


def core_infill(c, R):
    """Wherever the asphalt is still bare round a point of a grid ten cells across, a small tower five or six across
    (its wall round its roof) with a neon sign against its +y face, five cells clear of anything else, or, one in
    four, a mast."""
    for gy in range(-R, R + 1, 10):
        for gx in range(-R, R + 1, 10):
            x = gx + int(h01(gx + 500, gy + 500, 2971) * 3)
            y = gy + int(h01(gx + 500, gy + 500, 2973) * 3)
            d = math.hypot(x, y)
            if d < CORE_PLAZA + 8 or d > CORE_KEEP - 5 or min(abs(x), abs(y)) < 11:
                continue
            w = 5 + int(h01(gx + 500, gy + 500, 2977) * 2)
            x0, y0 = x - w // 2, y - w // 2
            if all(c.get(xx, yy) == ASPHALT for yy in range(y0 - 5, y0 + w + 5) for xx in range(x0 - 5, x0 + w + 5)):
                if h01(gx + 500, gy + 500, 2975) < 0.25:
                    c.put(x, y, PYLON)
                else:
                    c.building(x0, y0, w, w, TOWER_WALL, ROOFTOP)
                    c.put(x0 + w // 2, y0 + w, NEON_SIGN)


def scatter_loose(place, on, fn, salt, keep=lambda x, y: True, gap=gm.SCATTER_GAP):
    """Loose props over a place's open ground, each three cells or more from any other cover."""
    g, n, c = place.grid, place.size, place.c
    wanted = {}
    for y in range(gap, n - gap):
        for x in range(gap, n - gap):
            if g[y][x] in on and keep(x - c, y - c):
                t = fn(x - c, y - c, h01(x, y, salt))
                if t is not None:
                    wanted[(x, y)] = (t, h01(x, y, salt + 2))
    for (x, y), (t, draw) in wanted.items():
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
            g[y][x] = t


# ---------------------------------------------------------------------------
# The places out in the wilds
# ---------------------------------------------------------------------------
#
# Each is a function of a seed that draws on a Canvas round (0, 0) and returns it with its radius:
# how far from its middle anything of it stands. generate_realm.py picks where each goes (clear of
# the roads, the regions, the borders and each other), lays its cells over the wilderness, and
# keeps the woods and the loose rocks a few cells back from it. A cell set to None is ground the
# place wants clear but leaves to the biome to paint.

def _clear(c, r):
    c.disc(0, 0, r, None)


def lake(seed, tile, shore=None, ring=None, r=None):
    """A pond or a lake of the biome's own water (ice by the Tundra, lava by the volcano), a shore
    round it, something growing or standing along the shore."""
    c = Canvas()
    r = r or 7 + int(h01(seed, 1, 3001) * 8)
    _clear(c, r + 7)
    if shore is not None:
        c.blob(0, 0, r + 2.5, shore, seed * 1.3)
    c.blob(0, 0, r, tile, seed * 1.3)
    if ring is not None:
        n = max(5, int(2 * math.pi * (r + 5) / 9))
        for k in range(n):
            if h01(seed, k, 3003) < 0.3:
                continue
            a = 2 * math.pi * (k + h01(seed, k, 3005) * 0.5) / n
            p = (int(round((r + 5.5) * math.cos(a))), int(round((r + 5.5) * math.sin(a))))
            if c.get(*p) is None:
                c.put(*p, ring)
    return c, r + 7


def knots(seed, tile, n=None, spread=14):
    """Clumps of rock (crags, basalt, mesas, blocks of ice) a few cells across with ways five wide
    and more between them: cover to fight round."""
    c = Canvas()
    n = n or 5 + int(h01(seed, 2, 3011) * 4)
    _clear(c, spread + 6)
    placed = []
    for k in range(n * 6):
        if len(placed) >= n:
            break
        a = 2 * math.pi * h01(seed, k, 3013)
        d = spread * math.sqrt(h01(seed, k, 3015))
        x, y = int(round(d * math.cos(a))), int(round(d * math.sin(a)))
        rad = 1.6 + h01(seed, k, 3017) * 1.8
        if all(math.hypot(x - px, y - py) >= rad + pr + 6 for (px, py, pr) in placed):
            placed.append((x, y, rad))
            c.blob(x, y, rad, tile, seed + k, wobble=0.25)
    return c, spread + 6


def circle(seed, stone, middle=None, floor=None, r=None):
    """A circle of standing things (stones, snowmen, obelisks, statues) about something in the
    middle: a place people meet, and fight."""
    c = Canvas()
    r = r or 7 + int(h01(seed, 3, 3021) * 3)
    _clear(c, r + 5)
    if floor is not None:
        c.disc(0, 0, r - 2.5, floor)
    n = max(6, int(2 * math.pi * r / 5.2))
    c.ring_of(0, 0, r, n, stone, turn=h01(seed, 4, 3023) * 6.28)
    if middle is not None:
        c.put(0, 0, middle)
    return c, r + 5


def grove(seed, tree, inside=None, floor=None):
    """A horseshoe of trees three deep with a clearing inside it and one wide mouth."""
    c = Canvas()
    r = 9 + int(h01(seed, 5, 3031) * 4)
    _clear(c, r + 6)
    mouth = h01(seed, 6, 3033) * 360.0
    for rr in (r, r + 1, r + 2):
        c.arc(0, 0, rr, tree, mouth + 55, mouth - 55, thick=0.75)
    if floor is not None:
        c.disc(0, 0, r - 3.5, floor)
    if inside is not None:
        c.ring_of(0, 0, r - 5, 5, inside, turn=h01(seed, 7, 3035) * 6.28)
    return c, r + 6


def orchard(seed, tree, floor=None, nx=None, ny=None, other=None):
    """Trees (or graves, or vines) set out in rows four cells apart."""
    c = Canvas()
    nx = nx or 5 + int(h01(seed, 8, 3041) * 3)
    ny = ny or 4 + int(h01(seed, 9, 3043) * 3)
    w, h = (nx - 1) * 4, (ny - 1) * 4
    r = int(math.hypot(w, h) / 2) + 5
    _clear(c, r)
    if floor is not None:
        c.rect(-w // 2 - 2, -h // 2 - 2, w + 5, h + 5, floor)
    c.grid_of(-w // 2, -h // 2, nx, ny, 4, tree,
              pick=None if other is None else (lambda i, j: other if h01(seed + i, j, 3045) < 0.18 else tree))
    return c, r


def camp(seed, tent=TENT, extras=(CRATES,), middle=CAMPFIRE, floor=None, banner=BANNER):
    """A camp: tents in a ring about a fire, what they carry stacked beside them, a banner."""
    c = Canvas()
    n = 4 + int(h01(seed, 10, 3051) * 3)
    r = 7
    _clear(c, r + 6)
    if floor is not None:
        c.disc(0, 0, r - 2.5, floor)
    turn = h01(seed, 11, 3053) * 6.28
    spots = c.ring_of(0, 0, r, n + 1, tent, turn=turn, skip=(0,))
    for k, (x, y) in enumerate(spots):
        if extras and h01(seed, k, 3055) < 0.6:
            # beside the tent, further out, touching it
            ox = 1 if x > 0 else -1
            c.put(x + ox, y, extras[k % len(extras)])
    if middle is not None:
        c.put(0, 0, middle)
    if banner is not None:
        c.put(int(round((r + 3) * math.cos(turn))), int(round((r + 3) * math.sin(turn))), banner)
    return c, r + 6


def hamlet(seed, wall=THATCH, roof=None, floor=PATH, yard=(HAYSTACK,), middle=WELL, lamp=LAMP):
    """A hamlet: a few cottages round a green with a well on it, lanes seven wide between them,
    what the people keep stacked against their walls."""
    c = Canvas()
    _clear(c, 24)
    c.disc(0, 0, 7.5, floor)
    if middle is not None:
        c.put(0, 0, middle)
    turn = int(h01(seed, 12, 3061) * 4)
    plots = [(-16, -15, 7, 5), (6, -17, 5, 7), (10, 7, 7, 5), (-13, 9, 5, 7), (-3, 14, 7, 5)]
    n = 3 + int(h01(seed, 13, 3063) * 3)
    for k, (x0, y0, w, h) in enumerate(plots[:n]):
        for _ in range(turn):
            x0, y0, w, h = -(y0 + h - 1), x0, h, w
        c.building(x0, y0, w, h, wall, roof)
        if yard:
            # against the wall that faces away from the green
            t = yard[k % len(yard)]
            side_x = x0 - 1 if x0 + w / 2 < 0 else x0 + w
            c.put(side_x, y0 + 1, t)
            c.put(side_x, y0 + 2, t)
    if lamp is not None:
        for (x, y) in ((5, 0), (-5, 0)):
            c.put(x, y, lamp)
    return c, 24


def farmstead(seed, field=None, roof=ROOF):
    """A farm: the house and its barn, a field of turned earth fenced on three sides with its
    stacks of hay, a well in the yard (`field`: what grows in it, wheat or furrows by the seed if
    nothing says; `roof`: the house's)."""
    c = Canvas()
    _clear(c, 22)
    c.building(-16, -11, 9, 5, HOUSE, roof)
    c.building(-16, 2, 5, 9, THATCH)
    c.put(-11, 4, HAYSTACK)
    c.put(-11, 5, CRATES)
    c.rect(-7, -5, 7, 7, PATH)
    c.put(-4, -2, WELL)
    # the field
    c.rect(2, -13, 15, 25, field if field is not None else WHEAT if h01(seed, 1, 3073) < 0.6 else FURROWS)
    c.frame(1, -14, 17, 27, FENCE, gates=[("w", 13, 4), ("n", 8, 3), ("s", 8, 3)])
    for j in range(5):
        for i in range(3):
            if (i, j) == (1, 2):
                c.put(5 + i * 4, -9 + j * 4, SCARECROW)
            elif h01(seed + i, j, 3071) < 0.6:
                c.put(5 + i * 4, -9 + j * 4, HAYSTACK)
    return c, 22


def court(seed, wall, floor, middle=None, corner=None, half=None, inside=None):
    """A walled court: a square of wall with a gate seven wide in the middle of each side, a floor
    inside, something in its middle and at its corners (a ruined fort, a cemetery, an obelisk
    court)."""
    c = Canvas()
    half = half or 9 + int(h01(seed, 14, 3081) * 3)
    _clear(c, int(half * 1.5) + 5)
    n = 2 * half + 1
    c.rect(-half, -half, n, n, floor)
    broken = h01(seed, 15, 3083)
    gates = [("n", half, 3), ("s", half, 3), ("w", half, 3), ("e", half, 3)]
    c.frame(-half, -half, n, n, wall, gates=gates)
    if corner is not None:
        for (x, y) in ((-half, -half), (half, -half), (-half, half), (half, half)):
            c.rect(x - 1, y - 1, 3, 3, corner)
    if broken < 0.5:
        # a corner of it fallen: its tower and seven cells of wall either side of it gone
        k = int(broken * 8) % 4
        qx, qy = ((-1, -1), (1, -1), (-1, 1), (1, 1))[k]
        for y in range(0, half + 2):
            for x in range(0, half + 2):
                if max(x, y) >= half - 1 and min(x, y) >= half - 7:
                    c.put(qx * x, qy * y, floor if max(x, y) <= half else None)
    if middle is not None:
        c.put(0, 0, middle)
    if inside is not None:
        for (x, y) in ((-half + 4, -half + 4), (half - 4, -half + 4), (-half + 4, half - 4), (half - 4, half - 4)):
            if c.get(x, y) == floor:
                c.put(x, y, inside)
    return c, int(half * 1.5) + 5


def chapel(seed, wall=HALL, roof=SLATE_ROOF, grave=TOMBSTONE, light=LANTERN, floor=None):
    """A chapel and its yard: a small hall under slate, graves in rows beside it, a light at the
    door."""
    c = Canvas()
    _clear(c, 20)
    c.building(-10, -5, 7, 11, wall, roof)
    if floor is not None:
        c.rect(-3, -2, 6, 5, floor)
    c.put(-3, -4, light)
    c.put(-3, 4, light)
    c.grid_of(3, -8, 3, 5, 4, grave)
    return c, 20


def shrine(seed, block=MARBLE, roof=ROOF, column=COLUMN, floor=STONE, figure=STATUE):
    """A shrine: a little temple on its floor, a colonnade down each side, a statue before it."""
    c = Canvas()
    _clear(c, 18)
    c.rect(-10, -10, 21, 21, floor)
    c.building(-3, -5, 7, 9, block, roof)
    for x in range(-8, 9, 4):
        c.put(x, -9, column)
        if x != 0:
            c.put(x, 9, column)
    c.put(0, 7, figure)
    c.put(-4, -5, URN)
    c.put(4, -5, URN)
    return c, 18


def outpost(seed, floor=METAL, things=(CRATES, CRATES, TENT), light=PYLON, core=OBSIDIAN):
    """An outpost in the badlands: a pad of plating, what was landed on it stacked at its corners,
    a lamp, a tent or two beside it."""
    c = Canvas()
    _clear(c, 15)
    c.rect(-6, -6, 13, 13, floor)
    c.rect(-1, -1, 3, 3, core)
    for k, (x, y) in enumerate(((-6, -6), (6, -6), (-6, 6), (6, 6))):
        c.put(x, y, things[k % len(things)])
        c.put(x + (1 if x < 0 else -1), y, things[(k + 1) % len(things)])
    c.put(0, -9, light)
    c.put(-10, 2, TENT)
    c.put(10, -2, TENT)
    return c, 15


def crash(seed):
    """Where something came down from the Colony's sky: a scar of deck plating, glass and slime
    and a live core strewn over it."""
    c = Canvas()
    _clear(c, 14)
    c.blob(0, 0, 8, CIRCUIT, seed * 0.9, wobble=0.3)
    spots = [(0, 0, OBSIDIAN), (4, -3, PLASMA), (-4, 3, TOXIC), (-3, -5, OBSIDIAN), (5, 4, TOXIC)]
    for (x, y, t) in spots:
        if c.get(x, y) == CIRCUIT:
            c.put(x, y, t)
    return c, 14


def wreck(seed):
    """A ship's hull on the sand: its deck of planks, a rail down each side, what it carried."""
    c = Canvas()
    _clear(c, 15)
    for y in range(-3, 4):
        w = 11 - abs(y)
        c.rect(-w, y, 2 * w + 1, 1, PLANKS)
    for x in range(-7, 8):
        if abs(x) > 2:
            c.put(x, -4, FENCE)
            c.put(x, 4, FENCE)
    for (x, y) in ((-5, 3), (-4, 3), (5, -3), (6, -3)):
        c.put(x, y, CRATES)
    return c, 15


def oasis(seed, tree=PALM, floor=SAND, water=WATER):
    """An oasis: a pool in a ring of palms open on one side, grass at its edge."""
    c = Canvas()
    r = 5 + int(h01(seed, 16, 3091) * 3)
    _clear(c, r + 10)
    _clear(c, r + 15)
    c.blob(0, 0, r + 5, floor, seed * 1.1, wobble=0.15)
    c.blob(0, 0, r + 1.5, GRASS, seed * 0.7, wobble=0.15)
    c.blob(0, 0, r, water, seed * 0.7, wobble=0.15)
    # the palms stand well back from the water: the ground between is eight cells across, so a way
    # round the pool is five wide on a diagonal of the grid too
    mouth = h01(seed, 17, 3093) * 360.0
    for rr in (r + 10, r + 11):
        c.arc(0, 0, rr, tree, mouth + 60, mouth - 60, thick=0.75)
    return c, r + 15


def caravan(seed):
    """A caravan halted: stalls in a row, tents behind them, bales and jars, a banner."""
    c = Canvas()
    _clear(c, 16)
    c.rect(-8, -3, 17, 7, SAND)
    for x in range(-8, 9):
        if abs(x) > 2:
            c.put(x, -5, STALL)
    for k, x in enumerate((-9, -4, 2, 8)):
        c.put(x, 7, TENT)
        c.put(x + 1, 7, CRATES if k % 2 == 0 else URN)
    c.put(0, 0, WELL)
    c.put(-12, -5, BANNER)
    c.put(12, -5, BANNER)
    return c, 16


def tower(seed, wall=CASTLE, roof=SLATE_ROOF, banner=BANNER, rubble=ROCK):
    """A watchtower: a square of castle wall under slate, a banner at its door, stones fallen
    round it."""
    c = Canvas()
    _clear(c, 12)
    c.building(-3, -3, 7, 7, wall, roof)
    c.put(0, 4, banner) if banner is not None else None
    for k in range(4):
        a = 2 * math.pi * (k + h01(seed, k, 3101)) / 4
        c.put(int(round(8 * math.cos(a))), int(round(8 * math.sin(a))), rubble)
    return c, 12


def ruin(seed, wall, floor=None, prop=RUINS):
    """What is left of a hall: two corners of its walls still standing, its floor, its columns."""
    c = Canvas()
    _clear(c, 15)
    if floor is not None:
        c.rect(-8, -6, 17, 13, floor)
    for x in range(-9, -2):
        c.put(x, -7, wall)
    for y in range(-7, 0):
        c.put(-9, y, wall)
    for x in range(3, 10):
        c.put(x, 7, wall)
    for y in range(1, 8):
        c.put(9, y, wall)
    c.grid_of(-4, -2, 3, 2, 4, prop)
    return c, 15


# ---------------------------------------------------------------------------
# The small things of a land (generate_realm.py, `place_stamps`)
# ---------------------------------------------------------------------------
#
# As a place is, but a few cells across, and set out by the dozen wherever its land is (a land is a
# part of a zone's wilds with a character of its own: generate_realm.LANDS): a pond, an outcrop, a
# copse, a ring of stones, a few graves. Each is a function of a seed that returns its canvas and
# how far from its middle anything of it stands. Cover in one touches other cover or stands three
# cells off it, as everywhere.

def _rim(c, pool, seed, thing, chance, gap=4):
    """Things standing in the edge of a pool (reeds, coral, a rock): each takes one of the pool's
    outermost cells, so it stands at the water and not a cell back from it, `gap` cells or more
    from the next."""
    edge = sorted(p for p, t in c.cells.items() if t == pool and
                  any(c.cells.get((p[0] + ox, p[1] + oy)) != pool for (ox, oy) in ((1, 0), (-1, 0), (0, 1), (0, -1))))
    put = []
    for (x, y) in edge:
        if h01(seed + x * 31, y, 3203) < chance and all(max(abs(x - px), abs(y - py)) >= gap for (px, py) in put):
            c.put(x, y, thing)
            put.append((x, y))


def pond(seed, tile=WATER, shore=None, rim=None, lo=2.2, hi=4.6, rim_chance=0.3):
    """A pool of water (or lava, or a hole in the ice), a shore of its own round it if it has one,
    and what stands in its edge."""
    c = Canvas()
    r = lo + h01(seed, 1, 3201) * (hi - lo)
    out = int(math.ceil(r * 1.3)) + (3 if shore is not None else 1)
    _clear(c, out)
    if shore is not None:
        c.blob(0, 0, r + 1.7, shore, seed * 1.3, wobble=0.22)
    c.blob(0, 0, r, tile, seed * 1.3, wobble=0.22)
    if rim is not None:
        _rim(c, tile, seed, rim, rim_chance)
    return c, out


def outcrop(seed, tile, lo=1.7, hi=3.4, speck=None):
    """A knot of rock (a crag, a mesa, basalt, a block of ice, a knoll with grass on its top)."""
    c = Canvas()
    r = lo + h01(seed, 2, 3205) * (hi - lo)
    out = int(math.ceil(r * 1.25)) + 1
    _clear(c, out)
    c.blob(0, 0, r, tile, seed * 0.9, wobble=0.25)
    if speck is not None:
        _rim(c, tile, seed, speck, 0.25)
    return c, out


def copse(seed, tree, other=None, lo=2.4, hi=4.4):
    """A stand of trees, a few of them something else."""
    c = Canvas()
    r = lo + h01(seed, 3, 3207) * (hi - lo)
    out = int(math.ceil(r * 1.25)) + 1
    _clear(c, out)
    c.blob(0, 0, r, tree, seed * 1.1, wobble=0.25)
    if other is not None:
        for (x, y) in sorted(c.cells):
            if c.cells[(x, y)] == tree and h01(seed + x * 17, y, 3209) < 0.3:
                c.put(x, y, other)
    return c, out


def ringlet(seed, thing, middle=None, lo=3, hi=5):
    """A ring of things standing four cells and more apart (toadstools, stones, snowmen), about
    something or nothing."""
    c = Canvas()
    r = lo + int(h01(seed, 4, 3211) * (hi - lo + 1))
    _clear(c, r + 2)
    c.ring_of(0, 0, r, max(4, int(2 * math.pi * r / 4.8)), thing, turn=h01(seed, 5, 3213) * 6.28)
    if middle is not None:
        c.put(0, 0, middle)
    return c, r + 2


def cluster(seed, things, n=None):
    """A few things standing against one another: a row of graves and their lantern, stacked
    crates, a rick of hay, a pile of bones."""
    c = Canvas()
    n = n or 2 + int(h01(seed, 6, 3215) * 3)
    _clear(c, n + 2)
    along = h01(seed, 7, 3217) < 0.5
    for k in range(n):
        t = things[k % len(things)]
        c.put(*((k - n // 2, 0) if along else (0, k - n // 2)), t)
    if n >= 3 and h01(seed, 8, 3219) < 0.6:
        c.put(*((-(n // 2), 1) if along else (1, -(n // 2))), things[-1])
    return c, n + 2


def wallbit(seed, wall, lo=3, hi=6, prop=None):
    """What is left of a wall: a straight length of it or a corner, something fallen at its foot."""
    c = Canvas()
    a = lo + int(h01(seed, 9, 3221) * (hi - lo + 1))
    b = 0 if h01(seed, 10, 3223) < 0.45 else lo + int(h01(seed, 11, 3225) * (hi - lo))
    sx = 1 if h01(seed, 12, 3227) < 0.5 else -1
    sy = 1 if h01(seed, 13, 3229) < 0.5 else -1
    _clear(c, max(a, b) + 2)
    for k in range(a):
        c.put(sx * k, 0, wall)
    for k in range(b):
        c.put(0, sy * k, wall)
    if prop is not None:
        c.put(sx * (a - 1), -sy, prop)
    return c, max(a, b) + 2


# ---------------------------------------------------------------------------
# The plots of a land that is worked (generate_realm.py, `place_plots`)
# ---------------------------------------------------------------------------
#
# A plot is a rectangle of a land that people keep: a field of wheat, a paddock, an orchard, a
# plot of graves, a landing pad. generate_realm.py sets them out on a grid with lanes between, each
# a function of a seed and the plot's width and height that draws on a Canvas round (0, 0).

def _plot(w, h):
    return Canvas(), -(w // 2), -(h // 2)


def wheatfield(seed, w, h):
    """Standing wheat, stooks of it here and there."""
    c, x0, y0 = _plot(w, h)
    c.rect(x0, y0, w, h, WHEAT)
    for j, y in enumerate(range(y0 + 3, y0 + h - 3, 6)):
        for x in range(x0 + 3 + (3 if j % 2 else 0), x0 + w - 3, 6):
            if h01(seed + x, y, 3301) < 0.5:
                c.put(x, y, HAYSTACK)
    return c


def ploughland(seed, w, h):
    """Turned earth, and the scarecrow that keeps it."""
    c, x0, y0 = _plot(w, h)
    c.rect(x0, y0, w, h, FURROWS)
    c.put(x0 + w // 2 + int((h01(seed, 1, 3303) - 0.5) * (w - 8)), y0 + h // 2 + int((h01(seed, 2, 3303) - 0.5) * (h - 8)), SCARECROW)
    return c


def paddock(seed, w, h, grass=TALL_GRASS, inset=0):
    """A fenced pasture: a gate seven wide in two of its sides, hay against the fence. `inset`: the fence stands that
    many cells in from the plot's edge on its grass, so its gates open onto ground five wide and more with the lane
    round the plot (`vineyard`'s `edge` says why); a plot too small for a pen five cells across inside it is the grass
    and the hay alone."""
    c, x0, y0 = _plot(w, h)
    c.rect(x0, y0, w, h, grass)
    if inset and min(w, h) - 2 * inset - 2 < 5:
        c.put(x0 + inset + 1, y0 + inset + 1, HAYSTACK)
        c.put(x0 + inset + 2, y0 + inset + 1, HAYSTACK)
        return c
    fx, fy, fw, fh = x0 + inset, y0 + inset, w - 2 * inset, h - 2 * inset
    sides = (("w", fh // 2), ("e", fh // 2)) if h01(seed, 3, 3305) < 0.5 else (("n", fw // 2), ("s", fw // 2))
    c.frame(fx, fy, fw, fh, FENCE, gates=[(side, at, 3) for (side, at) in sides])
    c.put(fx + 1, fy + 1, HAYSTACK)
    c.put(fx + 2, fy + 1, HAYSTACK)
    return c


def orchard_plot(seed, w, h, tree=TREE, floor=None, other=None):
    """Trees in rows four cells apart."""
    c, x0, y0 = _plot(w, h)
    if floor is not None:
        c.rect(x0, y0, w, h, floor)
    c.grid_of(x0 + 1, y0 + 1, (w - 2) // 4 + 1, (h - 2) // 4 + 1, 4, tree,
              pick=None if other is None else (lambda i, j: other if h01(seed + i, j, 3307) < 0.2 else tree))
    return c


def vineyard(seed, w, h, vine=BUSH, floor=None, edge=0):
    """Rows of vines, a lane five wide between every two. `edge`: the rows stand that many cells in from the plot's
    edges on its floor. A plot keeps a lane of three round it (`place_plots`), and where cover stood past that lane a
    lane between two rows that ran to the plot's edges was reached only by a way three wide: the zone's audit (a meadow
    reached only by a way under five cells wide becomes cover) filled the whole of it. Two cells in, the rows have five
    of open ground all round them (the Carnival's booths, hedges and sidings, row 9b: 4,272 cells of its plots filled
    as too tight, nearly all of them their lanes)."""
    c, x0, y0 = _plot(w, h)
    if floor is not None:
        c.rect(x0, y0, w, h, floor)
    for y in range(y0 + edge, y0 + h - edge, 6):
        for x in range(x0 + edge, x0 + w - edge):
            c.put(x, y, vine)
    return c


def hedged(seed, w, h, floor=FLOWERS, hedge=BUSH):
    """A meadow kept behind a hedge on two of its sides."""
    c, x0, y0 = _plot(w, h)
    c.rect(x0, y0, w, h, floor)
    for x in range(x0, x0 + w):
        c.put(x, y0, hedge)
    for y in range(y0, y0 + h):
        c.put(x0 if h01(seed, 4, 3309) < 0.5 else x0 + w - 1, y, hedge)
    return c


def graveplot(seed, w, h, grave=TOMBSTONE, light=LANTERN, floor=None):
    """Graves three side by side, five cells to the next three and six to the next row, a lantern
    at the head of each row."""
    c, x0, y0 = _plot(w, h)
    if floor is not None:
        c.rect(x0, y0, w, h, floor)
    for y in range(y0 + 1, y0 + h - 1, 6):
        c.put(x0, y, light)
        for x in range(x0 + 1, x0 + w - 2, 8):
            for k in range(3):
                c.put(x + k, y, grave)
    return c


def pad(seed, w, h, floor=METAL, things=(CRATES, CRATES, OBSIDIAN), light=PYLON):
    """A landing pad out in the badlands: plating, what was set down on it stacked at its corners,
    a mast with a light."""
    c, x0, y0 = _plot(w, h)
    w, h = min(w, 15), min(h, 15)
    x0, y0 = -(w // 2), -(h // 2)
    c.rect(x0, y0, w, h, floor)
    for k, (x, y) in enumerate(((x0, y0), (x0 + w - 1, y0), (x0, y0 + h - 1), (x0 + w - 1, y0 + h - 1))):
        if h01(seed, k, 3311) < 0.7:
            c.put(x, y, things[k % len(things)])
            c.put(x + (1 if x < 0 else -1), y, things[(k + 1) % len(things)])
    c.put(x0 + w // 2, y0 - 1, light)
    return c


def colonnade(seed, w, h, column=COLUMN, fallen=RUINS, floor=STONE, jar=URN):
    """What is left of a hall of columns: its floor, its columns four cells apart, some fallen,
    some gone, a jar or two left against one."""
    c, x0, y0 = _plot(w, h)
    c.rect(x0, y0, w, h, floor)

    def pick(i, j):
        r = h01(seed + i * 7, j, 3313)
        return None if r < 0.2 else (fallen if r < 0.45 else column)
    c.grid_of(x0 + 1, y0 + 1, (w - 2) // 4 + 1, (h - 2) // 4 + 1, 4, None, pick=pick)
    if jar is not None and c.get(x0 + 1, y0 + 1) is not None:
        c.put(x0 + 2, y0 + 1, jar)
    return c


def pumpkin_patch(seed, w, h):
    """The wheatfield's twin in the Hollow: pumpkins in rows on dark soil, and the scarecrow that
    keeps them."""
    c, x0, y0 = _plot(w, h)
    c.rect(x0, y0, w, h, PUMPKINS)
    c.put(x0 + w // 2 + int((h01(seed, 1, 3317) - 0.5) * (w - 8)), y0 + h // 2 + int((h01(seed, 2, 3317) - 0.5) * (h - 8)), SCARECROW)
    return c


def paddyfield(seed, w, h):
    """The wheatfield's twin in the Shogunate: a rice paddy, standing water with the rice in rows, walked through,
    and in half of them the scarecrow that keeps it."""
    c, x0, y0 = _plot(w, h)
    c.rect(x0, y0, w, h, PADDY)
    if h01(seed, 3, 3321) < 0.5:
        c.put(x0 + w // 2 + int((h01(seed, 1, 3321) - 0.5) * (w - 8)), y0 + h // 2 + int((h01(seed, 2, 3321) - 0.5) * (h - 8)),
              SCARECROW)
    return c


def jinja(seed):
    """A shrine in the Shogunate's wilds: a small hall of white walls under slate on a court of flagstones, a torii
    either side of the court's mouth and stone lanterns down the way in to the hall."""
    c = Canvas()
    _clear(c, 17)
    c.rect(-9, -10, 19, 22, STONE)
    c.building(-5, -9, 11, 7, SHOJI, SLATE_ROOF)
    for y in (2, 7):
        c.put(-4, y, STONE_LANTERN)
        c.put(4, y, STONE_LANTERN)
    c.put(-4, 12, TORII)
    c.put(4, 12, TORII)
    return c, 17


def pagoda(seed):
    """A pagoda out in the wilds: a tower of white walls under slate five across on its court of flagstones, a stone
    lantern at each corner of the court."""
    c = Canvas()
    _clear(c, 12)
    c.rect(-6, -6, 13, 13, STONE)
    c.building(-2, -2, 5, 5, SHOJI, SLATE_ROOF)
    for (x, y) in ((-6, -6), (6, -6), (-6, 6), (6, 6)):
        c.put(x, y, STONE_LANTERN)
    return c, 12


def shopblock(seed, w, h):
    """The neon strip's shop block: a building five to seven across (a tower's wall round its roof a storey higher)
    in the middle of its plot on a pavement of steel a cell wide (the rest of the plot is the strip's asphalt: paved
    whole, the strip was more steel than street), a neon sign against each of the two faces the camera sees (its +y
    face at its low end, its +x face at its near end) and a vending machine on the corner they meet at, against the
    +y face."""
    c, x0, y0 = _plot(w, h)
    bw = min(w - 4, 5 + int(h01(seed, 1, 3331) * 3))
    bh = min(h - 4, 5 + int(h01(seed, 2, 3331) * 3))
    bx, by = -(bw // 2), -(bh // 2)
    c.rect(bx - 1, by - 1, bw + 2, bh + 2, METAL)
    c.building(bx, by, bw, bh, TOWER_WALL, ROOFTOP)
    c.put(bx, by + bh, NEON_SIGN)
    c.put(bx + bw - 1, by + bh, VENDING)
    c.put(bx + bw, by, NEON_SIGN)
    return c


def plaza(seed, w, h):
    """A plaza on the neon strip: a plot of steel, a square of lit glass in its middle with a statue or a plasma core
    on it, and a mast at each corner."""
    c, x0, y0 = _plot(w, h)
    c.rect(x0, y0, w, h, METAL)
    c.rect(-2, -2, 5, 5, GLASS)
    c.put(0, 0, STATUE if h01(seed, 3, 3333) < 0.5 else PLASMA)
    for (x, y) in ((x0, y0), (x0 + w - 1, y0), (x0, y0 + h - 1), (x0 + w - 1, y0 + h - 1)):
        c.put(x, y, PYLON)
    return c


def landing(seed):
    """A landing pad out in the Metropolis: a square of the deck's teal plate, a mast at each corner, crates set down
    against two of them and a vending machine at its edge."""
    c = Canvas()
    _clear(c, 13)
    c.rect(-7, -7, 15, 15, CIRCUIT)
    for k, (x, y) in enumerate(((-7, -7), (7, -7), (-7, 7), (7, 7))):
        c.put(x, y, PYLON)
        if h01(seed, k, 3335) < 0.5:
            c.put(x + (1 if x < 0 else -1), y, CRATES)
    c.put(0, 8, VENDING)
    return c, 13


def ironyard(seed, w, h, floor=None, grave=TOMBSTONE, figure=STATUE):
    """A yard in black iron railings (a manor's family plot): a gate five wide in the middle of one
    side, a statue in each corner away from it and a row of graves against the far railing, each
    touching the iron, so the yard is open ground inside its railing with nothing standing free."""
    c, x0, y0 = _plot(w, h)
    if floor is not None:
        c.rect(x0, y0, w, h, floor)
    side = "nswe"[int(h01(seed, 5, 3319) * 4)]
    c.frame(x0, y0, w, h, IRON_FENCE, gates=[(side, (w if side in "ns" else h) // 2, 2)])
    far = {"n": "s", "s": "n", "w": "e", "e": "w"}[side]
    # the far side's inner corners and the middle of its railing
    if far in "ns":
        y = y0 + 1 if far == "n" else y0 + h - 2
        for x in (x0 + 1, x0 + w - 2):
            c.put(x, y, figure)
        for k in range(-1, 2):
            c.put(x0 + w // 2 + k, y, grave)
    else:
        x = x0 + 1 if far == "w" else x0 + w - 2
        for y in (y0 + 1, y0 + h - 2):
            c.put(x, y, figure)
        for k in range(-1, 2):
            c.put(x, y0 + h // 2 + k, grave)
    return c


# What stands in each biome's wilds, and how often against the rest (generate_realm.BIOMES names
# the biomes). Each entry: (weight, maker(seed) -> (canvas, radius)).
WILDS = {
    "farm": [
        (3, farmstead),
        (2, lambda s: hamlet(s, HOUSE, ROOF, PATH, (HAYSTACK, CRATES))),
        (2, lambda s: orchard(s, TREE)),
        (2, lambda s: lake(s, WATER, SAND, BUSH)),
        (1, lambda s: circle(s, STANDING_STONE, STATUE)),
        (1, lambda s: tower(s)),
        (1, lambda s: grove(s, TREE, None, FLOWERS)),
    ],
    "meadow": [
        (3, lambda s: grove(s, TREE, MUSHROOM, FLOWERS)),
        (2, lambda s: lake(s, WATER, None, BUSH)),
        (2, lambda s: circle(s, STANDING_STONE, MUSHROOM)),
        (2, lambda s: hamlet(s, THATCH, None, PATH, (CRATES, HAYSTACK))),
        (1, lambda s: ruin(s, WALL, STONE)),
        (1, lambda s: orchard(s, MUSHROOM, FLOWERS, 4, 4)),
        (1, lambda s: camp(s)),
    ],
    "snow": [
        (3, lambda s: lake(s, ICE, None, PINE)),
        (2, lambda s: camp(s, TENT, (CRATES,), CAMPFIRE, None)),
        (2, lambda s: knots(s, ICE_BLOCK)),
        (2, lambda s: circle(s, SNOWMAN, None, ICE)),
        (2, lambda s: grove(s, PINE)),
        (1, lambda s: knots(s, MOUNTAIN)),
        (1, lambda s: hamlet(s, THATCH, None, PATH, (CRATES,), WELL, LAMP)),
    ],
    "beach": [
        (3, lambda s: lake(s, WATER, SAND, PALM)),
        (2, lambda s: hamlet(s, THATCH, None, PLANKS, (CRATES,), WELL, None)),
        (2, wreck),
        (2, lambda s: grove(s, PALM, CORAL)),
        (2, lambda s: circle(s, CORAL, None, SAND)),
        (1, lambda s: camp(s, TENT, (CRATES,), CAMPFIRE, SAND)),
    ],
    "grave": [
        (3, lambda s: chapel(s)),
        (2, lambda s: court(s, CRYPT, COBBLE, STATUE, CRYPT, inside=LANTERN)),
        (2, lambda s: orchard(s, TOMBSTONE, None, other=LANTERN)),
        (2, lambda s: grove(s, DEAD_TREE, LANTERN)),
        (1, lambda s: circle(s, STANDING_STONE, STATUE, COBBLE)),
        (1, lambda s: knots(s, CRYPT, 4)),
    ],
    "badlands": [
        (3, outpost),
        (2, crash),
        (3, lambda s: knots(s, MOUNTAIN)),
        (1, lambda s: camp(s, TENT, (CRATES,), CAMPFIRE, None)),
        (1, lambda s: circle(s, ROCK, OBSIDIAN)),
    ],
    "ash": [
        (3, lambda s: lake(s, LAVA, ASH, MAGMA_ROCK)),
        (2, lambda s: court(s, CASTLE, ASH, STATUE, CASTLE, inside=BRAZIER)),
        (3, lambda s: knots(s, BASALT)),
        (2, lambda s: grove(s, CHARRED_TREE, MAGMA_ROCK)),
        (1, lambda s: tower(s, CASTLE, SLATE_ROOF, None, MAGMA_ROCK)),
        (1, lambda s: circle(s, MAGMA_ROCK, None, ASH)),
    ],
    "desert": [
        (3, oasis),
        (2, caravan),
        (2, lambda s: court(s, WALL, STONE, OBELISK, None, inside=BRAZIER)),
        (2, lambda s: knots(s, MESA)),
        (2, lambda s: circle(s, OBELISK, None, STONE)),
        (1, lambda s: orchard(s, CACTUS, None, 4, 4, other=BONES)),
        (1, lambda s: ruin(s, WALL, STONE, RUINS)),
    ],
    "olive": [
        (3, shrine),
        (2, lambda s: orchard(s, BUSH, None, other=TREE)),
        (2, lambda s: lake(s, WATER, None, CYPRESS)),
        (2, lambda s: circle(s, COLUMN, STATUE, STONE)),
        (2, lambda s: hamlet(s, HOUSE, ROOF, STONE, (CRATES,), WELL, LAMP)),
        (1, lambda s: grove(s, CYPRESS, RUINS, FLOWERS)),
        (1, lambda s: ruin(s, MARBLE, STONE, COLUMN)),
    ],
    # The Hollow's: a farm with its pumpkin field, a hamlet under slate, a chapel and its graves, a grove of
    # maples with one mouth, an outwork of the Count's (ruined), a ring of standing stones about a witch's
    # cauldron, a watchtower, a tarn in its marsh with bare trees round it
    "autumn": [
        (3, lambda s: farmstead(s, PUMPKINS, SLATE_ROOF)),
        (2, lambda s: hamlet(s, HOUSE, SLATE_ROOF, PATH, (HAYSTACK, CRATES), WELL, LANTERN)),
        (2, lambda s: chapel(s)),
        (2, lambda s: grove(s, MAPLE, None, RED_LEAVES)),
        (1, lambda s: court(s, CASTLE, COBBLE, STATUE, CASTLE, inside=LANTERN)),
        (2, lambda s: circle(s, STANDING_STONE, CAULDRON)),
        (1, lambda s: tower(s, CASTLE, SLATE_ROOF, BANNER, ROCK)),
        (2, lambda s: lake(s, WATER, MARSH, DEAD_TREE)),
    ],
    # The Tangle's: a lake of black water in its mangroves, a grove of great trees with one mouth and glowing
    # toadstools in its clearing, a court of the sunken temple's, what is left of a hall of it, a hunters'
    # camp, a hamlet of thatch on its deck, a ring of statues about a giant flower, a river boat aground
    "jungle": [
        (3, lambda s: lake(s, BLACKWATER, MARSH, MANGROVE)),
        (2, lambda s: grove(s, JUNGLE_TREE, GLOWCAP, MOSS)),
        (2, lambda s: court(s, WALL, STONE, STATUE, WALL, inside=URN)),
        (1, lambda s: ruin(s, WALL, MOSS, STATUE)),
        (2, lambda s: camp(s, TENT, (CRATES,), CAMPFIRE, None)),
        (2, lambda s: hamlet(s, THATCH, None, PLANKS, (CRATES,), WELL, GLOWCAP)),
        (1, lambda s: circle(s, STATUE, GIANT_FLOWER, MOSS)),
        (1, wreck),
    ],
    # The Aerie's: a tarn among boulders, a ring of standing stones hung with a banner, crags, a grove of pines, a
    # shrine of columns on star paving, a marble ruin, a shepherds' hamlet lit by a lightning rod, a beacon tower,
    # a camp
    "peaks": [
        (3, lambda s: lake(s, WATER, GRAVEL, ROCK)),
        (2, lambda s: circle(s, STANDING_STONE, BANNER, GRAVEL)),
        (2, lambda s: knots(s, MOUNTAIN)),
        (2, lambda s: grove(s, PINE, None, TALL_GRASS)),
        (1, lambda s: shrine(s, MARBLE, SLATE_ROOF, COLUMN, STAR_PAVING, STATUE)),
        (1, lambda s: ruin(s, MARBLE, STONE, COLUMN)),
        (2, lambda s: hamlet(s, HOUSE, SLATE_ROOF, STONE, (HAYSTACK, CRATES), WELL, LIGHTNING_ROD)),
        (1, lambda s: tower(s, CASTLE, SLATE_ROOF, BANNER, ROCK)),
        (1, lambda s: camp(s, TENT, (CRATES,), CAMPFIRE, None)),
    ],
    # The Shogunate's: a shrine with a torii either side of its mouth, an orchard of cherries on fallen petals, a
    # koi pond with sand at its edge and stone lanterns round it, a farm hamlet under thatch, a bamboo grove with one
    # mouth and a lantern in its clearing, a ring of stone lanterns, a pagoda, a camp
    "blossom": [
        (3, jinja),
        (2, lambda s: orchard(s, SAKURA, PETALS)),
        (2, lambda s: lake(s, WATER, SAND, STONE_LANTERN)),
        (2, lambda s: hamlet(s, THATCH, None, PATH, (HAYSTACK, CRATES), WELL, STONE_LANTERN)),
        (2, lambda s: grove(s, BAMBOO, STONE_LANTERN, LEAF_LITTER)),
        (1, lambda s: circle(s, STONE_LANTERN, None, STONE)),
        (1, pagoda),
        (1, lambda s: camp(s, TENT, (CRATES,), CAMPFIRE, None)),
    ],
    # The Metropolis's: an outpost of steel plate, a crash site, a court walled in towers with a plasma core in it and
    # taller towers at its corners, a yard of containers, a ring of neon signs about a vending machine, a landing pad,
    # a camp of tents under a mast
    "city": [
        (3, lambda s: outpost(s, METAL, (CRATES, CRATES, VENDING), PYLON, OBSIDIAN)),
        (2, crash),
        (2, lambda s: court(s, TOWER_WALL, METAL, PLASMA, ROOFTOP, inside=PYLON)),
        (2, lambda s: knots(s, CONTAINER)),
        (2, lambda s: circle(s, NEON_SIGN, VENDING, ASPHALT)),
        (1, landing),
        (1, lambda s: camp(s, TENT, (CRATES,), PYLON, None)),
    ],
    # The Arcanum's: a circle of rune stones on flagstones, a pool of aether ringed with crystal, a ruined reading room of
    # shelves on its pages, a mage's tower of marble, a grove of crystal with a rune stone in its glade, a shrine of
    # columns on star paving, scholars' cottages lit by a rune stone, a camp
    "arcane": [
        (3, lambda s: circle(s, RUNE_STONE, None, STONE)),
        (2, lambda s: lake(s, AETHER, STONE, CRYSTAL)),
        (2, lambda s: ruin(s, WALL, PAGES, BOOKSHELF)),
        (2, lambda s: tower(s, MARBLE, SLATE_ROOF, BANNER, RUINS)),
        (2, lambda s: grove(s, CRYSTAL, RUNE_STONE, GLIMMER)),
        (1, lambda s: shrine(s, MARBLE, SLATE_ROOF, COLUMN, STAR_PAVING, STATUE)),
        (1, lambda s: hamlet(s, HOUSE, SLATE_ROOF, STONE, (CRATES,), WELL, RUNE_STONE)),
        (1, lambda s: camp(s, TENT, (CRATES,), CAMPFIRE, None)),
    ],
    # The Carnival's: a ring of painted wagons round a fire, a stand of game booths in rows on sawdust, a big top's camp of
    # tents and wagons under a banner, a boating lake with sand at its edge and bushes round it, a hamlet of the
    # showfolk's cottages lit by a festoon, a hedged garden with a mirror in its middle, the ghost train's shed with a car
    # in it, a knot of wagons
    "fair": [
        (3, lambda s: circle(s, WAGON, CAMPFIRE, TURF)),
        (2, lambda s: orchard(s, BOOTH, SAWDUST, other=FESTOON)),
        (2, lambda s: camp(s, TENT, (WAGON, CRATES), CAMPFIRE, None)),
        (2, lambda s: lake(s, WATER, SAND, BUSH)),
        (1, lambda s: hamlet(s, HOUSE, ROOF, PATH, (WAGON, HAYSTACK), WELL, FESTOON)),
        (1, lambda s: grove(s, BUSH, MIRROR, STONE)),
        (1, lambda s: court(s, HALL, GRAVEL, GHOST_CAR, None, inside=CRATES)),
        (1, lambda s: knots(s, WAGON)),
    ],
    # the Ironpeaks': quench pools ringed with scrap, a ring of standing stones on the heights, stands of basalt, a copse of
    # firs, a miners' hamlet, a forge's court, a woodcutters' camp, an old tower of the mountain's
    "iron": [
        (3, lambda s: lake(s, WATER, DIRT, ROCK)),
        (2, lambda s: knots(s, BASALT)),
        (2, lambda s: grove(s, FIR, None, NEEDLES)),
        (2, lambda s: hamlet(s, HOUSE, SLATE_ROOF, COBBLE, (CRATES, ANVIL), WELL, BRAZIER)),
        (1, lambda s: court(s, HALL, COBBLE, FORGE, None, inside=ANVIL)),
        (1, lambda s: circle(s, STANDING_STONE, BRAZIER, DIRT)),
        (1, lambda s: camp(s, TENT, (CRATES,), CAMPFIRE, None)),
        (1, lambda s: tower(s, CASTLE, SLATE_ROOF, BANNER, ROCK)),
    ],
    # the Reef's: a rock pool ringed with coral on the seabed, a ship's hull aground, a glade in a horseshoe of branching
    # coral lit by a shell lamp, a drowned shrine of columns on its mosaics, what is left of a drowned house, stands of
    # wrecks, a ring of coral about a lamp, beachcombers' huts of thatch on boards, a camp
    "reef": [
        (3, lambda s: lake(s, WATER, SEABED, CORAL)),
        (2, wreck),
        (2, lambda s: grove(s, CORAL_TREE, SHELL_LAMP, CORAL_SAND)),
        (2, lambda s: ruin(s, MARBLE, MOSAIC, COLUMN)),
        (1, lambda s: shrine(s, MARBLE, SLATE_ROOF, COLUMN, MOSAIC, STATUE)),
        (1, lambda s: knots(s, WRECK)),
        (1, lambda s: circle(s, CORAL, SHELL_LAMP, CORAL_SAND)),
        (1, lambda s: hamlet(s, THATCH, None, PLANKS, (CRATES,), WELL, SHELL_LAMP)),
        (1, lambda s: camp(s, TENT, (CRATES,), CAMPFIRE, None)),
    ],
}


def pick_wild(biome, seed):
    """One of a biome's places, by its weights."""
    kit = WILDS[biome]
    total = sum(w for (w, _) in kit)
    r = h01(seed, 19, 3111) * total
    for k, (w, make) in enumerate(kit):
        if r < w:
            return k, make
        r -= w
    return len(kit) - 1, kit[-1][1]


# ---------------------------------------------------------------------------
# The Arcanum
# ---------------------------------------------------------------------------

ARCANUM_R = 110
# The apothecaries' rows: five cells deep, a lane seven wide before each row, the houses five to seven across with an
# alley five wide or a yard seven wide between two (an alchemist's glassware in a yard)
APOTH_DEEP, APOTH_PITCH = 5, 12


def arcanum():
    """The Arcanum's town, the Collegium (plans/mmo-bigger-world-zone-arcanum.md): a college of mages on the hub its
    country broke from, pale stone under slate, a balustrade of marble round it and crystal growing in the green beyond.
    The four ways in meet in the quadrangle, a square court of star paving with lawns of violet grass in its corners, a
    ring of rune stones at its heart and a cloister of columns along two of its sides. Up the screen to the north-east
    the tower with no top, a round tower of marble broken off short, rubble round its foot, and the hall at its foot the
    bank (the Vault Below); down the screen to the south-west the refectory, a long hall with two wings round a court,
    the tavern (the Spilt Inkwell); to the south-east the apothecaries' rows, small houses along lanes with alchemists'
    glassware in their yards, one of them the shop (the Apothecary); to the north-west the scriptorium, four small halls
    each round a court strewn with pages, shelves of books against their walls. Rune stones light its ways. Not
    symmetric: no match is played here."""
    R = ARCANUM_R
    c = Canvas()
    reach = R + 12
    for dy in range(-reach, reach + 1):
        for dx in range(-reach, reach + 1):
            d = math.hypot(dx, dy)
            a = min(abs(dx), abs(dy))
            if d > R + 3:
                r = h01(dx + 500, dy + 500, 2801)
                t = CRYSTAL if r < 0.35 else BUSH if r < 0.75 else ROCK    # crystal growing past the balustrade
            elif d >= R:
                t = MARBLE                        # the balustrade round the town
            elif abs(dx) <= 22 and abs(dy) <= 22:
                t = STAR_PAVING                   # the quadrangle
            elif a <= 4:
                t = STONE                         # the four ways in, from the gates to the quadrangle
            elif d > R - 6:
                t = GLOAM                         # the green under the balustrade
            elif d > R - 13:
                t = STONE                         # the ring road
            else:
                t = GLOAM                         # lawns between the quarters, until something is built
            c.put(dx, dy, t)

    # towers on the balustrade at uneven steps, standing out from it; a pair at each gate with a rune stone inside each
    ang, k = 7.0, 0
    while ang < 360.0:
        x, y = (R + 3.2) * math.cos(math.radians(ang)), (R + 3.2) * math.sin(math.radians(ang))
        if min(abs(x), abs(y)) > 17:
            c.disc(int(round(x)), int(round(y)), 3.0 + h01(k, 2, 2803) * 0.6, MARBLE)
        ang += 21.0 + h01(k, 1, 2803) * 12.0
        k += 1
    for (ux, uy) in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        for side in (-1, 1):
            c.disc(ux * (R + 3) - uy * side * 9, uy * (R + 3) + ux * side * 9, 3.6, MARBLE)
            c.put(ux * (R - 1) - uy * side * 9, uy * (R - 1) + ux * side * 9, RUNE_STONE)
    # crystals along the green, a boulder now and then, four and five cells in from the balustrade
    for k in range(72):
        ang = math.radians(360.0 * (k + 0.5) / 72)
        x, y = int(round((R - 4.6) * math.cos(ang))), int(round((R - 4.6) * math.sin(ang)))
        if min(abs(x), abs(y)) > 14 and c.get(x, y) == GLOAM:
            c.put(x, y, ROCK if h01(k, 3, 2805) < 0.2 else CRYSTAL)

    arcanum_quadrangle(c)
    doors = [arcanum_apothecaries(c), arcanum_refectory(c), arcanum_tower(c)]
    arcanum_scriptorium(c)
    # rune stones along the ways in, either side by turns
    for (ux, uy) in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        for k, d in enumerate(range(30, 92, 14)):
            side = 1 if k % 2 == 0 else -1
            x, y = ux * d - uy * side * 6, uy * d + ux * side * 6
            if c.get(x, y) == GLOAM:
                c.put(x, y, RUNE_STONE)

    # where the ground is still bare for eleven cells each way, a crystal (now and then a statue, or a rune stone), on a
    # round of the violet grass where it is paving
    bare = (STONE, GLOAM)
    for gy in range(-R, R + 1, 9):
        for gx in range(-R, R + 1, 9):
            x, y = gx + int(h01(gx + 500, gy + 500, 2807) * 3), gy + int(h01(gx + 500, gy + 500, 2809) * 3)
            d = math.hypot(x, y)
            if d < 30 or d > R - 20 or min(abs(x), abs(y)) < 12:
                continue
            if all(c.get(x + ox, y + oy) in bare for oy in range(-5, 6) for ox in range(-5, 6)):
                r = h01(gx + 500, gy + 500, 2811)
                if c.get(x, y) == STONE:
                    c.disc(x, y, 2.6, GLOAM)
                c.put(x, y, RUNE_STONE if r < 0.15 else STATUE if r < 0.3 else CRYSTAL)

    spawn_at = []
    for k in range(8):
        ang = math.radians(22.5 + 45 * k)
        spawn_at.append((int(round(15 * math.cos(ang))), int(round(15 * math.sin(ang)))))
    for (ux, uy) in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        for d in (36, 58, 80, 100):
            spawn_at.append((ux * d + uy * 2, uy * d + ux * 2))
    for k in range(16):
        ang = math.radians(11.25 + 22.5 * k)
        spawn_at.append((int(round((R - 9.5) * math.cos(ang))), int(round((R - 9.5) * math.sin(ang)))))
    return Place("The Arcanum", "arcane", R, c, CRYSTAL, spawn_at, doors=doors)


def arcanum_quadrangle(c):
    """The quadrangle, in the middle: a square court of star paving (laid by the town's first pass), a lawn of the violet
    grass in each of its corners with a crystal in it, a ring of six rune stones at its heart, and a cloister of columns
    along its north and west sides (four cells apart, none in a way in)."""
    for (sx, sy) in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
        x0, y0, w, h = quarter(sx, sy, 9, 9, 11, 11)
        c.rect(x0, y0, w, h, GLOAM)
        c.put(sx * 14, sy * 14, CRYSTAL)
    c.ring_of(0, 0, 6, 6, RUNE_STONE, turn=math.radians(30))
    for k in (8, 12, 16, 20):
        for s_ in (-1, 1):
            c.put(s_ * k, -23, COLUMN)
            c.put(-23, s_ * k, COLUMN)


def arcanum_tower(c):
    """The tower with no top, up the screen to the north-east: a round tower of marble broken off short, its rubble
    lying round its foot, and at its foot a hall of stone under slate along x, the bank (the Vault Below), its door in the
    hall's face toward the middle of the town. Returns the bank's door."""
    tower = [(x, y) for y in range(-56, -39) for x in range(38, 55) if math.hypot(x - 46, y + 48) <= 7.2]
    c.mass(tower, MARBLE)
    for k in range(7):
        ang = math.radians(150 + 40 * k)
        x, y = int(round(46 + 11 * math.cos(ang))), int(round(-48 + 11 * math.sin(ang)))
        if -36 > y:
            c.put(x, y, RUINS)
    c.building(32, -35, 28, 7, HALL, SLATE_ROOF)
    # east of it the stargazers' college, a hall along x with two wings running south round a court open toward the
    # camera, a telescope in the court
    college = {(x, y) for y in range(-44, -38) for x in range(64, 85)}
    for (x0, x1) in ((64, 69), (79, 84)):
        college |= {(x, y) for y in range(-38, -21) for x in range(x0, x1 + 1)}
    c.mass(college, HALL, SLATE_ROOF)
    c.put(74, -30, TELESCOPE)
    return door(c, "bank", 44, -28, "s", RUNE_STONE)


def arcanum_refectory(c):
    """The refectory, down the screen to the south-west: the biggest hall in town, a long hall of stone under slate
    along x with a wing running south from either end of it round a court open toward the camera, a statue in the court;
    the tavern (the Spilt Inkwell), its door in the hall's face on the court. Returns the tavern's door."""
    hall = {(x, y) for y in range(28, 35) for x in range(-72, -31)}
    for (x0, x1) in ((-72, -66), (-40, -34)):
        hall |= {(x, y) for y in range(35, 57) for x in range(x0, x1 + 1)}
    c.mass(hall, HALL, SLATE_ROOF)
    c.put(-59, 48, STATUE)
    # the masters' houses in two rows below it, toward the ring road
    for j, front in enumerate((70, 82)):
        arcanum_row(c, front, 7 + j, sx=-1, yard_thing=CRYSTAL)
    return door(c, "tavern", -55, 35, "s", RUNE_STONE)


def arcanum_row(c, front, salt, sx=1, yard_thing=ALEMBIC):
    """A row of small houses along x, their front walls (their +y faces, which the camera sees) on the row `front` and
    APOTH_DEEP back from it: houses of timber under slate five to seven across, from twelve cells off the south way (east
    of it, or with `sx` -1 west) to as far as the ring road lets the row's far corner go, an alley five wide or a yard
    seven wide between two (`yard_thing` in a yard: an alchemist's glassware); a rune stone in the lane at every other
    alley's mouth, against the house before it. Returns the houses, (x0, y0, w, h), x0 their low x."""
    R = ARCANUM_R
    y0 = front - APOTH_DEEP + 1
    far = int(math.sqrt(max(0.0, (R - 16) ** 2 - (front + 1) ** 2)))
    x = 12 + int(h01(front + 500, salt, 2821) * 3)
    houses = []
    k = 0

    def at(x, w):
        return x if sx > 0 else -(x + w - 1)

    while True:
        w = 5 + int(h01(x + 500, front + 500, 2823 + salt) * 3)
        if x + w - 1 > far:
            break
        c.building(at(x, w), y0, w, APOTH_DEEP, HOUSE, SLATE_ROOF)
        houses.append((at(x, w), y0, w, APOTH_DEEP))
        yard = h01(x + 500, front + 500, 2825 + salt) < 0.35
        gap = 7 if yard else 5
        if yard and x + w + gap + 4 <= far:
            c.put(at(x + w + 3, 1), y0 + APOTH_DEEP // 2, yard_thing)
        elif k % 2 == 0 and x + w + gap + 4 <= far:
            c.put(at(x + w - 1 if sx > 0 else x, 1), front + 1, RUNE_STONE)
        x += w + gap
        k += 1
    return houses


def arcanum_apothecaries(c):
    """The apothecaries' rows, down the screen to the south-east: rows of small houses along lanes seven wide, from the
    quadrangle down to the ring road. The shop (the Apothecary) is the middle house of the second row down, its door in
    the middle of its front. Returns the shop's door."""
    shop = None
    for j in range(6):
        front = 30 + APOTH_PITCH * j
        if front + 1 > ARCANUM_R - 22:
            break
        houses = arcanum_row(c, front, j)
        if j == 1 and houses:
            x0, y0, w, h = houses[len(houses) // 2]
            shop = door(c, "shop", x0 + (w - 3) // 2, front + 1, "s", RUNE_STONE)
    return shop


def arcanum_scriptorium(c):
    """The scriptorium, up the screen to the north-west: four small halls of stone under slate, each an L round a court
    of flagstones strewn with pages, open toward the camera and the streets five wide between them, a shelf of books in
    the court's corner against both its walls."""
    for (ux, uy) in ((-66, -66), (-44, -66), (-66, -44), (-44, -44)):
        hall = {(x, y) for y in range(uy, uy + 6) for x in range(ux, ux + 17)}
        hall |= {(x, y) for y in range(uy + 6, uy + 17) for x in range(ux, ux + 6)}
        c.rect(ux + 6, uy + 6, 11, 11, PAGES)
        c.mass(hall, HALL, SLATE_ROOF)
        c.put(ux + 6, uy + 6, BOOKSHELF)


# ---------------------------------------------------------------------------
# The Carnival
# ---------------------------------------------------------------------------

CARNIVAL_R = 110
# The prize booths' rows: five cells deep, a lane seven wide before each row, the booths five to seven across with an
# alley five wide or a yard seven wide between two (a game booth in a yard)
BOOTH_DEEP, BOOTH_PITCH = 5, 12


def carnival():
    """The Carnival's town, the Ringside (plans/mmo-bigger-world-zone-carnival.md): the showfolk's winter quarters that
    never wintered, at the head of the pier on the bay's west shore, a hedge round it and the downs' green beyond. The four
    ways in meet at the ring, a round of sawdust kerbed with cobbles, a festoon of lanterns at its heart and painted wagons
    parked round its rim. Up the screen to the north-east the ticket hall, a long hall of stone under red tiles with a
    wing at either end, the bank (the Box Office); down the screen to the south-west the cook tent, a timber hall in two
    wings round a yard of crates and barrels, the tavern (the Greasepaint); to the south-east the prize booths, small
    booths along lanes with game stalls in their yards, one of them the shop (the Prize Booth); to the north-west the
    showfolk's caravans, rows of wagons on the green between thatched cottages. The east way runs straight out onto the
    pier's boards. Festoons light its ways. Not symmetric: no match is played here."""
    R = CARNIVAL_R
    c = Canvas()
    reach = R + 12
    for dy in range(-reach, reach + 1):
        for dx in range(-reach, reach + 1):
            d = math.hypot(dx, dy)
            a = min(abs(dx), abs(dy))
            if d > R + 3 and a > 4:
                r = h01(dx + 500, dy + 500, 2851)
                t = TREE if r < 0.35 else BUSH                               # the downs' copses past the hedge
            elif d > R + 3:
                t = BOARDS if dx > 0 else COBBLE                             # the ways on out to the downs (and the pier)
            elif d >= R:
                t = BOARDS if (dx > 0 and abs(dy) <= 4) else COBBLE if a <= 4 else BUSH   # the hedge round the town
            elif d <= 22:
                t = SAWDUST                       # the ring
            elif d <= 25:
                t = COBBLE                        # its kerb
            elif a <= 4:
                t = BOARDS if dx > 0 and abs(dy) <= 4 and d > R - 30 else COBBLE   # the four ways in (the east one onto the pier)
            elif d > R - 6:
                t = TURF                          # the green under the hedge
            elif d > R - 13:
                t = COBBLE                        # the ring road
            else:
                t = TURF                          # greens between the quarters, until something is built
            c.put(dx, dy, t)

    # festoons along the hedge at uneven steps, against it; a pair at each way in
    ang, k = 9.0, 0
    while ang < 360.0:
        x, y = (R - 1.0) * math.cos(math.radians(ang)), (R - 1.0) * math.sin(math.radians(ang))
        xi, yi = int(round(x)), int(round(y))
        sx, sy = (1 if xi > 0 else -1), (1 if yi > 0 else -1)
        # in an inner corner of the hedge's steps, touching it both ways (anywhere else it leaves a pocket a cell wide)
        spot = next(((xi + ox, yi + oy) for oy in (0, -sy, sy, -2 * sy) for ox in (0, -sx, sx, -2 * sx)
                     if c.get(xi + ox, yi + oy) == TURF and c.get(xi + ox + sx, yi + oy) == BUSH
                     and c.get(xi + ox, yi + oy + sy) == BUSH), None)
        if min(abs(xi), abs(yi)) > 12 and spot is not None:
            c.put(*spot, FESTOON)
        ang += 19.0 + h01(k, 1, 2853) * 10.0
        k += 1
    for (ux, uy) in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        for side in (-1, 1):
            c.put(ux * (R - 1) - uy * side * 7, uy * (R - 1) + ux * side * 7, FESTOON)

    carnival_ring(c)
    doors = [carnival_booths(c), carnival_cook_tent(c), carnival_ticket_hall(c)]
    carnival_caravans(c)
    # festoons along the ways in, either side by turns
    for (ux, uy) in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        for k, d in enumerate(range(34, 92, 14)):
            side = 1 if k % 2 == 0 else -1
            x, y = ux * d - uy * side * 6, uy * d + ux * side * 6
            if c.get(x, y) in (TURF, COBBLE):
                c.put(x, y, FESTOON)

    # where the ground is still bare for eleven cells each way, a tree (now and then a wagon, or a festoon), on a round of
    # the green where it is paving
    bare = (COBBLE, TURF)
    for gy in range(-R, R + 1, 9):
        for gx in range(-R, R + 1, 9):
            x, y = gx + int(h01(gx + 500, gy + 500, 2857) * 3), gy + int(h01(gx + 500, gy + 500, 2859) * 3)
            d = math.hypot(x, y)
            if d < 34 or d > R - 20 or min(abs(x), abs(y)) < 12:
                continue
            if all(c.get(x + ox, y + oy) in bare for oy in range(-5, 6) for ox in range(-5, 6)):
                r = h01(gx + 500, gy + 500, 2861)
                if c.get(x, y) == COBBLE:
                    c.disc(x, y, 2.6, TURF)
                c.put(x, y, FESTOON if r < 0.15 else WAGON if r < 0.35 else TREE)

    spawn_at = []
    for k in range(8):
        ang = math.radians(22.5 + 45 * k)
        spawn_at.append((int(round(15 * math.cos(ang))), int(round(15 * math.sin(ang)))))
    for (ux, uy) in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        for d in (36, 58, 80, 100):
            spawn_at.append((ux * d + uy * 2, uy * d + ux * 2))
    for k in range(16):
        ang = math.radians(11.25 + 22.5 * k)
        spawn_at.append((int(round((R - 9.5) * math.cos(ang))), int(round((R - 9.5) * math.sin(ang)))))
    return Place("The Carnival", "carnival", R, c, BUSH, spawn_at, doors=doors)


def carnival_ring(c):
    """The ring, in the middle: a round of sawdust kerbed with cobbles (laid by the town's first pass), a festoon of
    lanterns at its heart and a ring of four more round it, and painted wagons parked round its rim outside the kerb,
    nose to tail in fours with the ways in clear between them."""
    c.put(0, 0, FESTOON)
    c.ring_of(0, 0, 7, 4, FESTOON, turn=math.radians(45))
    # the wagons: an arc of them in each quarter, nose to tail (cover touching cover), the ways in clear between
    for q in range(4):
        a0 = 90 * q + 22
        c.arc(0, 0, 29, WAGON, a0, a0 + 46, thick=0.5)


def carnival_ticket_hall(c):
    """The ticket hall, up the screen to the north-east: a long hall of stone under red tiles along x with a wing running
    north from either end of it, the bank (the Box Office), its door in the hall's face toward the ring; behind it the
    showmen's offices, two smaller halls. Returns the bank's door."""
    hall = {(x, y) for y in range(-42, -35) for x in range(30, 66)}
    for (x0, x1) in ((30, 36), (59, 65)):
        hall |= {(x, y) for y in range(-60, -42) for x in range(x0, x1 + 1)}
    c.mass(hall, HALL, ROOF)
    c.put(48, -52, WAGON)
    for (x0, y0) in ((72, -48), (72, -66)):
        c.building(x0, y0, 7, 7, HALL, ROOF)
    return door(c, "bank", 46, -35, "s", FESTOON)


def carnival_cook_tent(c):
    """The cook tent, down the screen to the south-west: a long hall of timber under red tiles along x with a wing running
    south from either end of it round a yard open toward the camera, crates and barrels in the yard; the tavern (the
    Greasepaint), its door in the hall's face on the yard. Returns the tavern's door."""
    hall = {(x, y) for y in range(30, 37) for x in range(-70, -30)}
    for (x0, x1) in ((-70, -64), (-37, -31)):
        hall |= {(x, y) for y in range(37, 56) for x in range(x0, x1 + 1)}
    c.mass(hall, HOUSE, ROOF)
    c.put(-56, 47, CRATES)
    c.put(-45, 47, BARREL)
    # the cooks' booths in two rows below it, toward the ring road
    for j, front in enumerate((70, 82)):
        carnival_row(c, front, 7 + j, sx=-1, yard_thing=WAGON)
    return door(c, "tavern", -53, 37, "s", FESTOON)


def carnival_row(c, front, salt, sx=1, yard_thing=BOOTH):
    """A row of small booths along x, their front walls (their +y faces, which the camera sees) on the row `front` and
    BOOTH_DEEP back from it: timber under red tiles, five to seven across, from twelve cells off the south way (east of it,
    or with `sx` -1 west) to as far as the ring road lets the row's far corner go, an alley five wide or a yard seven wide
    between two (`yard_thing` in a yard: a game booth); a festoon in the lane at every other alley's mouth, against the
    booth before it. Returns the booths, (x0, y0, w, h), x0 their low x."""
    R = CARNIVAL_R
    y0 = front - BOOTH_DEEP + 1
    far = int(math.sqrt(max(0.0, (R - 16) ** 2 - (front + 1) ** 2)))
    x = 12 + int(h01(front + 500, salt, 2871) * 3)
    houses = []
    k = 0

    def at(x, w):
        return x if sx > 0 else -(x + w - 1)

    while True:
        w = 5 + int(h01(x + 500, front + 500, 2873 + salt) * 3)
        if x + w - 1 > far:
            break
        c.building(at(x, w), y0, w, BOOTH_DEEP, HOUSE, ROOF)
        houses.append((at(x, w), y0, w, BOOTH_DEEP))
        yard = h01(x + 500, front + 500, 2875 + salt) < 0.35
        gap = 7 if yard else 5
        if yard and x + w + gap + 4 <= far:
            c.put(at(x + w + 3, 1), y0 + BOOTH_DEEP // 2, yard_thing)
        elif k % 2 == 0 and x + w + gap + 4 <= far:
            c.put(at(x + w - 1 if sx > 0 else x, 1), front + 1, FESTOON)
        x += w + gap
        k += 1
    return houses


def carnival_booths(c):
    """The prize booths, down the screen to the south-east: rows of small booths along lanes seven wide, from the ring
    down to the ring road. The shop (the Prize Booth) is the middle booth of the second row down, its door in the middle
    of its front. Returns the shop's door."""
    shop = None
    for j in range(6):
        front = 36 + BOOTH_PITCH * j
        if front + 1 > CARNIVAL_R - 22:
            break
        houses = carnival_row(c, front, j)
        if j == 1 and houses:
            x0, y0, w, h = houses[len(houses) // 2]
            shop = door(c, "shop", x0 + (w - 3) // 2, front + 1, "s", FESTOON)
    return shop


def carnival_caravans(c):
    """The caravans, up the screen to the north-west: the showfolk's wagons parked in rows on the green, nose to tail in
    threes with lanes five wide between the rows, and four thatched cottages among them where the old hands live."""
    for (ux, uy) in ((-64, -66), (-44, -66), (-64, -44)):
        c.building(ux, uy, 7, 6, THATCH)
    for j, y in enumerate(range(-92, -30, 6)):
        for i, x in enumerate(range(-94, -32, 4)):
            if (i % 4) == 3:
                continue
            if any(c.get(x + ox, y + oy) not in (TURF, None) for oy in (-2, -1, 0, 1, 2) for ox in (-2, -1, 0, 1, 2)):
                continue
            if math.hypot(x, y) > CARNIVAL_R - 18 or min(abs(x), abs(y)) < 12:
                continue
            c.put(x, y, WAGON)


# ---------------------------------------------------------------------------
# The Ironpeaks
# ---------------------------------------------------------------------------

IRONPEAKS_R = 110
# The ironmongers' rows: five cells deep, a lane seven wide before each row, the smiths' shops five to seven across with
# an alley five wide or a yard seven wide between two (an anvil or a forge in a yard)
SMITHY_DEEP, SMITHY_PITCH = 5, 12


def ironpeaks():
    """The Ironpeaks' town, Anvilgate (plans/mmo-bigger-world-zone-ironpeaks.md): a walled forge town at the foot of the
    second terrace, a round wall of dressed stone with a gate on each of its four ways and firs on the slopes past it. The
    ways meet at the square, cobbles round a forge with braziers about it. Up the screen to the north-east the foundry, a
    long hall of stone under slate with a wing at either end round a yard of forges and anvils, the bank (the
    Strongroom); down the screen to the south-west the mead hall, a long timber hall under red tiles with a wing at
    either end round a yard of barrels, the tavern (the Hammer and Horn); to the south-east the ironmongers, rows of
    smiths' shops along lanes, anvils and forges in their yards, one of them the shop (the Ironmonger's); to the
    north-west the miners' rows, cottages under thatch with crates between them. Braziers light its ways. Not
    symmetric: no match is played here."""
    R = IRONPEAKS_R
    c = Canvas()
    reach = R + 12
    for dy in range(-reach, reach + 1):
        for dx in range(-reach, reach + 1):
            d = math.hypot(dx, dy)
            a = min(abs(dx), abs(dy))
            if d > R + 3 and a > 4:
                r = h01(dx + 500, dy + 500, 2901)
                t = FIR if r < 0.35 else BUSH                                 # firs on the slopes past the wall
            elif d > R + 3:
                t = COBBLE                                                   # the ways on out of the gates
            elif d >= R:
                t = COBBLE if a <= 4 else WALL                               # the wall round the town, a gate on each way
            elif d <= 20:
                t = COBBLE                        # the square
            elif a <= 4:
                t = COBBLE                        # the four ways in
            elif d > R - 6:
                t = GRASS                         # the green under the wall
            elif d > R - 13:
                t = COBBLE                        # the ring road
            else:
                t = GRASS                         # greens between the quarters, until something is built
            c.put(dx, dy, t)

    # braziers along the wall at uneven steps, in an inner corner of its steps, touching it both ways; a pair at each gate
    ang, k = 11.0, 0
    while ang < 360.0:
        x, y = (R - 1.0) * math.cos(math.radians(ang)), (R - 1.0) * math.sin(math.radians(ang))
        xi, yi = int(round(x)), int(round(y))
        sx, sy = (1 if xi > 0 else -1), (1 if yi > 0 else -1)
        spot = next(((xi + ox, yi + oy) for oy in (0, -sy, sy, -2 * sy) for ox in (0, -sx, sx, -2 * sx)
                     if c.get(xi + ox, yi + oy) == GRASS and c.get(xi + ox + sx, yi + oy) == WALL
                     and c.get(xi + ox, yi + oy + sy) == WALL), None)
        if min(abs(xi), abs(yi)) > 12 and spot is not None:
            c.put(*spot, BRAZIER)
        ang += 21.0 + h01(k, 1, 2903) * 10.0
        k += 1
    for (ux, uy) in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        for side in (-1, 1):
            c.put(ux * (R - 1) - uy * side * 7, uy * (R - 1) + ux * side * 7, BRAZIER)

    ironpeaks_square(c)
    doors = [ironpeaks_smithies(c), ironpeaks_mead_hall(c), ironpeaks_foundry(c)]
    ironpeaks_rows(c)
    # braziers along the ways in, either side by turns
    for (ux, uy) in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        for k, d in enumerate(range(32, 92, 14)):
            side = 1 if k % 2 == 0 else -1
            x, y = ux * d - uy * side * 6, uy * d + ux * side * 6
            if c.get(x, y) in (GRASS, COBBLE):
                c.put(x, y, BRAZIER)

    # where the ground is still bare for eleven cells each way, a fir (now and then an anvil, or a brazier), on a round of
    # grass where it is paving
    bare = (COBBLE, GRASS)
    for gy in range(-R, R + 1, 9):
        for gx in range(-R, R + 1, 9):
            x, y = gx + int(h01(gx + 500, gy + 500, 2907) * 3), gy + int(h01(gx + 500, gy + 500, 2909) * 3)
            d = math.hypot(x, y)
            if d < 32 or d > R - 20 or min(abs(x), abs(y)) < 12:
                continue
            if all(c.get(x + ox, y + oy) in bare for oy in range(-5, 6) for ox in range(-5, 6)):
                r = h01(gx + 500, gy + 500, 2911)
                if c.get(x, y) == COBBLE:
                    c.disc(x, y, 2.6, GRASS)
                c.put(x, y, BRAZIER if r < 0.15 else ANVIL if r < 0.30 else FIR)

    spawn_at = []
    for k in range(8):
        ang = math.radians(22.5 + 45 * k)
        spawn_at.append((int(round(14 * math.cos(ang))), int(round(14 * math.sin(ang)))))
    for (ux, uy) in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        for d in (36, 58, 80, 100):
            spawn_at.append((ux * d + uy * 2, uy * d + ux * 2))
    for k in range(16):
        ang = math.radians(11.25 + 22.5 * k)
        spawn_at.append((int(round((R - 9.5) * math.cos(ang))), int(round((R - 9.5) * math.sin(ang)))))
    return Place("The Ironpeaks", "ironpeaks", R, c, FIR, spawn_at, doors=doors)


def ironpeaks_square(c):
    """The square, in the middle: cobbles (laid by the town's first pass) round a forge at its heart, four braziers round
    it, and anvils on blocks set round the square's rim in arcs, the ways in clear between them."""
    c.put(0, 0, FORGE)
    c.ring_of(0, 0, 7, 4, BRAZIER, turn=math.radians(45))
    for q in range(4):
        a0 = 90 * q + 24
        c.arc(0, 0, 24, ANVIL, a0, a0 + 42, thick=0.5)


def ironpeaks_foundry(c):
    """The foundry, up the screen to the north-east: a long hall of dressed stone under slate along x with a wing running
    north from either end of it round a yard of forges and anvils, the bank (the Strongroom), its door in the hall's face
    toward the square; behind it the assayers' two smaller halls. Returns the bank's door."""
    hall = {(x, y) for y in range(-42, -35) for x in range(30, 66)}
    for (x0, x1) in ((30, 36), (59, 65)):
        hall |= {(x, y) for y in range(-60, -42) for x in range(x0, x1 + 1)}
    c.mass(hall, HALL, SLATE_ROOF)
    c.put(44, -52, FORGE)
    c.put(52, -52, ANVIL)
    for (x0, y0) in ((72, -48), (72, -66)):
        c.building(x0, y0, 7, 7, HALL, SLATE_ROOF)
    return door(c, "bank", 46, -35, "s", BRAZIER)


def ironpeaks_mead_hall(c):
    """The mead hall, down the screen to the south-west: a long hall of timber under red tiles along x with a wing running
    south from either end of it round a yard open toward the camera, barrels and crates in the yard; the tavern (the
    Hammer and Horn), its door in the hall's face on the yard. Returns the tavern's door."""
    hall = {(x, y) for y in range(30, 37) for x in range(-70, -30)}
    for (x0, x1) in ((-70, -64), (-37, -31)):
        hall |= {(x, y) for y in range(37, 56) for x in range(x0, x1 + 1)}
    c.mass(hall, HOUSE, ROOF)
    c.put(-56, 47, BARREL)
    c.put(-45, 47, CRATES)
    # the brewers' and coopers' sheds in two rows below it, toward the ring road
    for j, front in enumerate((70, 82)):
        ironpeaks_row(c, front, 7 + j, sx=-1, yard_thing=CRATES)
    return door(c, "tavern", -53, 37, "s", BRAZIER)


def ironpeaks_row(c, front, salt, sx=1, yard_thing=ANVIL):
    """A row of small shops along x, their front walls (their +y faces, which the camera sees) on the row `front` and
    SMITHY_DEEP back from it: timber under red tiles, five to seven across, from twelve cells off the south way (east of
    it, or with `sx` -1 west) to as far as the ring road lets the row's far corner go, an alley five wide or a yard seven
    wide between two (`yard_thing` in a yard); a brazier in the lane at every other alley's mouth, against the shop
    before it. Returns the shops, (x0, y0, w, h), x0 their low x."""
    R = IRONPEAKS_R
    y0 = front - SMITHY_DEEP + 1
    far = int(math.sqrt(max(0.0, (R - 16) ** 2 - (front + 1) ** 2)))
    x = 12 + int(h01(front + 500, salt, 2913) * 3)
    houses = []
    k = 0

    def at(x, w):
        return x if sx > 0 else -(x + w - 1)

    while True:
        w = 5 + int(h01(x + 500, front + 500, 2915 + salt) * 3)
        if x + w - 1 > far:
            break
        c.building(at(x, w), y0, w, SMITHY_DEEP, HOUSE, ROOF)
        houses.append((at(x, w), y0, w, SMITHY_DEEP))
        yard = h01(x + 500, front + 500, 2917 + salt) < 0.35
        gap = 7 if yard else 5
        if yard and x + w + gap + 4 <= far:
            c.put(at(x + w + 3, 1), y0 + SMITHY_DEEP // 2, yard_thing)
        elif k % 2 == 0 and x + w + gap + 4 <= far:
            c.put(at(x + w - 1 if sx > 0 else x, 1), front + 1, BRAZIER)
        x += w + gap
        k += 1
    return houses


def ironpeaks_smithies(c):
    """The ironmongers, down the screen to the south-east: rows of smiths' shops along lanes seven wide, from the square
    down to the ring road, forges and anvils in their yards. The shop (the Ironmonger's) is the middle shop of the second
    row down, its door in the middle of its front. Returns the shop's door."""
    shop = None
    for j in range(6):
        front = 34 + SMITHY_PITCH * j
        if front + 1 > IRONPEAKS_R - 22:
            break
        houses = ironpeaks_row(c, front, j, yard_thing=FORGE if j % 2 else ANVIL)
        if j == 1 and houses:
            x0, y0, w, h = houses[len(houses) // 2]
            shop = door(c, "shop", x0 + (w - 3) // 2, front + 1, "s", BRAZIER)
    return shop


def ironpeaks_rows(c):
    """The miners' rows, up the screen to the north-west: cottages under thatch in rows on the green, lanes five wide
    between them, crates of ore stacked at the rows' ends."""
    for (ux, uy) in ((-64, -66), (-44, -66), (-64, -44)):
        c.building(ux, uy, 7, 6, THATCH)
    for j, y in enumerate(range(-92, -30, 6)):
        for i, x in enumerate(range(-94, -32, 4)):
            if (i % 4) == 3:
                continue
            if any(c.get(x + ox, y + oy) not in (GRASS, None) for oy in (-2, -1, 0, 1, 2) for ox in (-2, -1, 0, 1, 2)):
                continue
            if math.hypot(x, y) > IRONPEAKS_R - 18 or min(abs(x), abs(y)) < 12:
                continue
            c.put(x, y, CRATES)


# ---------------------------------------------------------------------------
# The Reef
# ---------------------------------------------------------------------------

REEF_R = 110
# The beachcombers' rows: five cells deep, a lane seven wide before each row, the shops five to seven across with an alley
# five wide or a yard seven wide between two (what the tide left, crated, in a yard)
COMBER_DEEP, COMBER_PITCH = 5, 12


def reef():
    """The Reef's town, Low Water (plans/mmo-bigger-world-zone-reef.md): the forum of the drowned city in the middle of the
    starfish, lived in again now the sea has gone out, the old marble wall round it and coral standing past it. The four
    ways in meet in the forum, a square of mosaics with the lawns of its corners gone to coral grit and a coral tree in
    each, a ring of the old statues at its heart round a lamp of a great shell, and along two of its sides a colonnade of
    the old columns with stalls under awnings between them. Up the screen to the north-east the counting house, a long
    hall of marble under red tiles at the foot of the old treasury, a round of marble with no roof, the bank (the
    Counting House); down the screen to the south-west the diving bell, a round hall of stone under slate like a bell set
    down on the sand, the tavern (the Diving Bell); to the south-east the beachcombers' rows, small houses along lanes with
    what the tide left in their yards, one of them the shop (the Beachcomber's); to the north-west the drowned houses lived in
    again, four marble halls each round a court of mosaics with an old column standing in its corner. Shell lamps light
    its ways. Laid on the Collegium's plan of quarters (a plan that filled none), in its own stone, buildings and things.
    Not symmetric: no match is played here."""
    R = REEF_R
    c = Canvas()
    reach = R + 12
    for dy in range(-reach, reach + 1):
        for dx in range(-reach, reach + 1):
            d = math.hypot(dx, dy)
            a = min(abs(dx), abs(dy))
            if d > R + 3:
                r = h01(dx + 500, dy + 500, 2901)
                t = CORAL_TREE if r < 0.3 else KELP if r < 0.55 else CORAL if r < 0.8 else ROCK   # the reef past the wall
            elif d >= R:
                t = MARBLE                        # the old wall round the forum
            elif abs(dx) <= 22 and abs(dy) <= 22:
                t = MOSAIC                        # the forum
            elif a <= 4:
                t = STONE                         # the four ways in, from the gates to the forum
            elif d > R - 6:
                t = SEABED                        # the sand under the wall
            elif d > R - 13:
                t = STONE                         # the ring road
            else:
                t = SEABED                        # sand between the quarters, until something is built
            c.put(dx, dy, t)

    # the wall's old towers at uneven steps, standing out from it; a pair at each gate with a shell lamp inside each
    ang, k = 11.0, 0
    while ang < 360.0:
        x, y = (R + 3.2) * math.cos(math.radians(ang)), (R + 3.2) * math.sin(math.radians(ang))
        if min(abs(x), abs(y)) > 17:
            c.disc(int(round(x)), int(round(y)), 3.0 + h01(k, 2, 2903) * 0.6, MARBLE)
        ang += 21.0 + h01(k, 1, 2903) * 12.0
        k += 1
    for (ux, uy) in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        for side in (-1, 1):
            c.disc(ux * (R + 3) - uy * side * 9, uy * (R + 3) + ux * side * 9, 3.6, MARBLE)
            c.put(ux * (R - 1) - uy * side * 9, uy * (R - 1) + ux * side * 9, SHELL_LAMP)
    # coral along the sand, a boulder now and then, four and five cells in from the wall
    for k in range(72):
        ang = math.radians(360.0 * (k + 0.5) / 72)
        x, y = int(round((R - 4.6) * math.cos(ang))), int(round((R - 4.6) * math.sin(ang)))
        if min(abs(x), abs(y)) > 14 and c.get(x, y) == SEABED:
            c.put(x, y, ROCK if h01(k, 3, 2905) < 0.2 else CORAL)

    reef_forum(c)
    doors = [reef_beachcombers(c), reef_diving_bell(c), reef_counting_house(c)]
    reef_drowned_houses(c)
    # shell lamps along the ways in, either side by turns
    for (ux, uy) in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        for k, d in enumerate(range(30, 92, 14)):
            side = 1 if k % 2 == 0 else -1
            x, y = ux * d - uy * side * 6, uy * d + ux * side * 6
            if c.get(x, y) == SEABED:
                c.put(x, y, SHELL_LAMP)

    # where the ground is still bare for eleven cells each way, a coral tree (now and then a statue, or a shell lamp), on a
    # round of the coral grit where it is paving
    bare = (STONE, SEABED)
    for gy in range(-R, R + 1, 9):
        for gx in range(-R, R + 1, 9):
            x, y = gx + int(h01(gx + 500, gy + 500, 2907) * 3), gy + int(h01(gx + 500, gy + 500, 2909) * 3)
            d = math.hypot(x, y)
            if d < 30 or d > R - 20 or min(abs(x), abs(y)) < 12:
                continue
            if all(c.get(x + ox, y + oy) in bare for oy in range(-5, 6) for ox in range(-5, 6)):
                r = h01(gx + 500, gy + 500, 2911)
                if c.get(x, y) == STONE:
                    c.disc(x, y, 2.6, CORAL_SAND)
                c.put(x, y, SHELL_LAMP if r < 0.15 else STATUE if r < 0.3 else CORAL_TREE)

    spawn_at = []
    for k in range(8):
        ang = math.radians(22.5 + 45 * k)
        spawn_at.append((int(round(15 * math.cos(ang))), int(round(15 * math.sin(ang)))))
    for (ux, uy) in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        for d in (36, 58, 80, 100):
            spawn_at.append((ux * d + uy * 2, uy * d + ux * 2))
    for k in range(16):
        ang = math.radians(11.25 + 22.5 * k)
        spawn_at.append((int(round((R - 9.5) * math.cos(ang))), int(round((R - 9.5) * math.sin(ang)))))
    return Place("The Reef", "reef", R, c, CORAL_TREE, spawn_at, doors=doors)


def reef_forum(c):
    """The forum, in the middle: a square of mosaics (laid by the town's first pass), a bed of coral grit in each of its
    corners with a coral tree in it, a ring of six of the old statues at its heart round a lamp of a great shell, and a
    colonnade along its north and west sides, the old columns four cells apart with a stall under its awning between every
    other two (none in a way in)."""
    for (sx, sy) in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
        x0, y0, w, h = quarter(sx, sy, 9, 9, 11, 11)
        c.rect(x0, y0, w, h, CORAL_SAND)
        c.put(sx * 14, sy * 14, CORAL_TREE)
    c.put(0, 0, SHELL_LAMP)
    c.ring_of(0, 0, 6, 6, STATUE, turn=math.radians(30))
    for i, k in enumerate((8, 12, 16, 20)):
        thing = COLUMN if i % 2 == 0 else STALL
        for s_ in (-1, 1):
            c.put(s_ * k, -23, thing)
            c.put(-23, s_ * k, thing)


def reef_counting_house(c):
    """The counting house, up the screen to the north-east: the old treasury, a round of marble with no roof, its fallen
    stones lying round its foot, and at its foot a long hall of marble under red tiles along x, the bank (the Counting
    House), its door in the hall's face toward the middle of the town; east of it the harbour hall, a hall along x with two
    wings running south round a court open toward the camera, crates in the court. Returns the bank's door."""
    treasury = [(x, y) for y in range(-56, -39) for x in range(38, 55) if math.hypot(x - 46, y + 48) <= 7.2]
    c.mass(treasury, MARBLE)
    for k in range(7):
        ang = math.radians(150 + 40 * k)
        x, y = int(round(46 + 11 * math.cos(ang))), int(round(-48 + 11 * math.sin(ang)))
        if -36 > y:
            c.put(x, y, RUINS)
    c.building(32, -35, 28, 7, MARBLE, ROOF)
    harbour = {(x, y) for y in range(-44, -38) for x in range(64, 85)}
    for (x0, x1) in ((64, 69), (79, 84)):
        harbour |= {(x, y) for y in range(-38, -21) for x in range(x0, x1 + 1)}
    c.mass(harbour, HALL, ROOF)
    c.put(74, -30, CRATES)
    return door(c, "bank", 44, -28, "s", SHELL_LAMP)


def reef_diving_bell(c):
    """The diving bell, down the screen to the south-west: a round hall of stone under slate set down on the sand like the
    bell it is named for, the tavern (the Diving Bell), its door in its face toward the camera; beside it the divers'
    sheds, a hall along x with a wing running south from its west end, a stack of the old diving helmets' crates in the
    yard. Returns the tavern's door."""
    bell = {(x, y) for y in range(28, 54) for x in range(-66, -38) if math.hypot(x + 52, y - 41) <= 12.5}
    c.mass(bell, HALL, SLATE_ROOF)
    sheds = {(x, y) for y in range(28, 34) for x in range(-86, -69)}
    sheds |= {(x, y) for y in range(34, 45) for x in range(-86, -80)}
    c.mass(sheds, HOUSE, ROOF)
    c.put(-80, 40, CRATES)
    c.put(-80, 39, BARREL)
    # the divers' houses in two rows below it, toward the ring road
    for j, front in enumerate((70, 82)):
        reef_row(c, front, 7 + j, sx=-1, yard_thing=CORAL_TREE)
    return door(c, "tavern", -53, 54, "s", SHELL_LAMP)


def reef_row(c, front, salt, sx=1, yard_thing=CRATES):
    """A row of small houses along x, their front walls (their +y faces, which the camera sees) on the row `front` and
    COMBER_DEEP back from it: houses of timber under red tiles five to seven across, from twelve cells off the south way
    (east of it, or with `sx` -1 west) to as far as the ring road lets the row's far corner go, an alley five wide or a yard
    seven wide between two (`yard_thing` in a yard: crates of what the tide left); a shell lamp in the lane at every other alley's mouth,
    against the house before it. Returns the houses, (x0, y0, w, h), x0 their low x."""
    R = REEF_R
    y0 = front - COMBER_DEEP + 1
    far = int(math.sqrt(max(0.0, (R - 16) ** 2 - (front + 1) ** 2)))
    x = 12 + int(h01(front + 500, salt, 2921) * 3)
    houses = []
    k = 0

    def at(x, w):
        return x if sx > 0 else -(x + w - 1)

    while True:
        w = 5 + int(h01(x + 500, front + 500, 2923 + salt) * 3)
        if x + w - 1 > far:
            break
        c.building(at(x, w), y0, w, COMBER_DEEP, HOUSE, ROOF)
        houses.append((at(x, w), y0, w, COMBER_DEEP))
        yard = h01(x + 500, front + 500, 2925 + salt) < 0.35
        gap = 7 if yard else 5
        if yard and x + w + gap + 4 <= far:
            c.put(at(x + w + 3, 1), y0 + COMBER_DEEP // 2, yard_thing)
        elif k % 2 == 0 and x + w + gap + 4 <= far:
            c.put(at(x + w - 1 if sx > 0 else x, 1), front + 1, SHELL_LAMP)
        x += w + gap
        k += 1
    return houses


def reef_beachcombers(c):
    """The beachcombers' rows, down the screen to the south-east: rows of small houses along lanes seven wide, from the
    forum down to the ring road, what the tide left sold from them. The shop (the Beachcomber's) is the middle house of the
    second row down, its door in the middle of its front. Returns the shop's door."""
    shop = None
    for j in range(6):
        front = 30 + COMBER_PITCH * j
        if front + 1 > REEF_R - 22:
            break
        houses = reef_row(c, front, j)
        if j == 1 and houses:
            x0, y0, w, h = houses[len(houses) // 2]
            shop = door(c, "shop", x0 + (w - 3) // 2, front + 1, "s", SHELL_LAMP)
    return shop


def reef_drowned_houses(c):
    """The drowned houses, up the screen to the north-west: four halls of the old city's marble, roofed again in red tiles,
    each an L round a court of mosaics open toward the camera and the streets five wide between them, an old column
    standing in the court's corner against both its walls."""
    for (ux, uy) in ((-66, -66), (-44, -66), (-66, -44), (-44, -44)):
        hall = {(x, y) for y in range(uy, uy + 6) for x in range(ux, ux + 17)}
        hall |= {(x, y) for y in range(uy + 6, uy + 17) for x in range(ux, ux + 6)}
        c.rect(ux + 6, uy + 6, 11, 11, MOSAIC)
        c.mass(hall, MARBLE, ROOF)
        c.put(ux + 6, uy + 6, COLUMN)


# ---------------------------------------------------------------------------
# Looking at them
# ---------------------------------------------------------------------------

# The preview's colours for a marked building's door and sign, and for what stands inside one
# (generate_interiors.py), which generate_maps' table has none of
BUILDING_COLOURS = {gm.FOOTING: (0, 255, 255), THRESHOLD: (240, 120, 210), 95: (196, 150, 100), 96: (170, 50, 66), TAVERN_SIGN: (255, 196, 40),
                    SHOP_SIGN: (60, 200, 255), BANK_SIGN: (255, 240, 80), 100: (128, 76, 36), 101: (150, 96, 44),
                    102: (96, 56, 26), 103: (116, 84, 54), 104: (255, 96, 20), 105: (226, 186, 50)}


def preview(grid, path, scale=4, spawns=()):
    from PIL import Image
    colours = dict(gm.PREVIEW_COLOURS)
    colours.update({CIRCUIT: (36, 114, 110), 17: (24, 20, 62), 28: (66, 56, 104), TOXIC: (146, 232, 72),
                    FENCE: (150, 110, 60), METAL: (178, 192, 208), PLASMA: (255, 104, 182), 41: (120, 190, 240),
                    GLASS: (170, 228, 244), ENERGY_FIELD: (178, 116, 240)})
    colours.update(BUILDING_COLOURS)
    h, w = len(grid), len(grid[0])
    img = Image.new("RGB", (w, h))
    px = img.load()
    for y in range(h):
        for x in range(w):
            px[x, y] = colours.get(grid[y][x], (255, 0, 255))
    for (x, y) in spawns:
        px[x, y] = (0, 0, 0)
    img.resize((w * scale, h * scale), Image.NEAREST).save(path)


def main():
    import argparse
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("what", nargs="*", help="citadel, acropolis, hollow, tangle, aerie, shogunate, metropolis, arcanum, "
                                            "carnival, ironpeaks, reef, wilds (default: all)")
    ap.add_argument("--preview", required=True, help="where to write the pictures")
    args = ap.parse_args()
    what = args.what or ["citadel", "acropolis", "hollow", "tangle", "aerie", "shogunate", "metropolis", "arcanum", "carnival",
                         "ironpeaks", "reef", "wilds"]
    os.makedirs(args.preview, exist_ok=True)
    for name, make in (("citadel", citadel), ("acropolis", acropolis), ("hollow", hollow), ("tangle", tangle),
                       ("aerie", aerie), ("shogunate", shogunate), ("metropolis", metropolis), ("arcanum", arcanum),
                       ("carnival", carnival), ("ironpeaks", ironpeaks), ("reef", reef)):
        if name not in what:
            continue
        p = make()
        a = map_audit.Audit(p.grid, p.spawns)
        print(f"{p.name}: {p.size}x{p.size}, {len(p.spawns)} spawns, {p.filled} cells filled as too tight; {a.line()}")
        for d in p.doors:
            print(f"  the {d['name']}'s door: pad at ({d['pad']['x'] - p.c},{d['pad']['y'] - p.c}) from the middle, "
                  f"{d['pad']['width']}x{d['pad']['height']}")
        for f in p.faults + a.problems():
            print(f"  PROBLEM: {f}")
        preview(p.grid, os.path.join(args.preview, name + ".png"), 4, p.spawns)
        a.picture(os.path.join(args.preview, name + "_audit.png"), scale=4)
    if "wilds" in what:
        for biome, kit in WILDS.items():
            ground = {"farm": GRASS, "meadow": GRASS, "snow": SNOW, "beach": SAND, "grave": DEAD_GRASS,
                      "badlands": DIRT, "ash": CINDER, "desert": DUNE, "olive": GRASS, "autumn": AUTUMN_GRASS,
                      "jungle": GRASS, "peaks": GRASS, "blossom": GRASS, "city": ASPHALT, "arcane": GLOAM,
                      "fair": TURF, "iron": GRASS, "reef": SEABED}[biome]
            n = len(kit)
            cell = 64
            g = [[ground] * (cell * n) for _ in range(cell)]
            for k, (_, make) in enumerate(kit):
                c, r = make(7 + k * 13)
                for (x, y), t in c.cells.items():
                    if t is not None and 0 <= y + cell // 2 < cell and 0 <= x + cell // 2 < cell:
                        g[y + cell // 2][k * cell + x + cell // 2] = t
            filled = map_audit.fill_tight([row[:] for row in g])
            a = map_audit.Audit(g, [])
            print(f"wilds of {biome}: {n} places, {filled} cells too tight; {a.line()}")
            for f in a.problems():
                print(f"  PROBLEM: {f}")
            preview(g, os.path.join(args.preview, f"wilds_{biome}.png"), 4)
            a.picture(os.path.join(args.preview, f"wilds_{biome}_audit.png"), scale=4)


if __name__ == "__main__":
    main()
