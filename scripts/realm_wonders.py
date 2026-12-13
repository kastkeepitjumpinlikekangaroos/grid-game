#!/usr/bin/env python3
"""The wonders of the MMO's world (design/mmo.md, *Wonders*): the places out in each zone's wilds made to be
found and looked at, two a zone, each a hand-laid piece of ground a screen or two across with something very
big standing in it (a landmark: scripts/generate_landmarks.py draws them, and says what cells each stands on).
scripts/generate_realm.py lays them where its layout says (ZONES' `wonders`: which, and where in the zone's
block), before anything else is put in the wilds, and writes each zone's map with their names and discs
(`wonders`) and where each landmark is anchored (`landmarks`).

    python3 scripts/realm_wonders.py --preview /tmp/wonders             # each alone on its zone's ground,
    python3 scripts/realm_wonders.py --preview /tmp/wonders soul_well   # with its audit (Pillow)

A wonder is a function of a seed that draws on a `realm_places.Canvas` (cells by their offset from its
middle) and says how far from its middle anything of it stands, registered with `@wonder(key, name, zone)`.
The rules are the places' (realm_places.py), and these of its own:

- **A landmark is stood with `stand(c, kind, x, y)`**, its anchor's cell (the nearest corner of its footing)
  at (x, y): its footing's cells become `footing` (tile 139: nobody walks or shoots through it), the cells it
  only passes over stay ground and are kept clear, and the zone's map says where it is. A landmark's art faces
  one way, so a wonder is laid out the one way up and never turned.
- **What stands that tall hides the ground behind it** (up the screen: toward -x and -y) for its height: the
  game fades it while it hides the player looking, but lay a wonder so that what is behind a landmark is its
  own back wall, water, or nothing anyone needs to stand on.
- **The maps' two rules hold** (map_audit: no gap under three cells, no way under five): a landmark's footing
  is cover like any other, so it touches other cover or stands three clear cells from it, and a way between
  two of them is five wide.
- **Leave its edge to the land.** A cell set to None is ground kept clear and left to the zone's land to
  paint, so a wonder ends in the wilds round it and not on a line; its own grounds are the biome's and the
  ones that share their soft edges (tall grass, rubble, gravel, moss), never paving laid in a round (a
  staircase: scripts/CLAUDE.md, *What the Metropolis's taught*).
"""

import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import generate_maps as gm  # noqa: E402
import map_audit  # noqa: E402
import realm_places as P  # noqa: E402
from generate_maps import FOOTING, h01  # noqa: E402
from realm_places import *  # noqa: E402,F401,F403 (the tiles' names, and the canvas)
from realm_places import Canvas, _clear  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

_index = None


def _entries():
    global _index
    if _index is None:
        with open(os.path.join(ROOT, "sprites", "landmarks", "landmarks.json")) as f:
            _index = json.load(f)["landmarks"]
    return _index


def landmark(kind):
    """What the landmarks' index says of one (sprites/landmarks/landmarks.json, which generate_landmarks.py
    writes): the cells it stands on (`cells`) and passes over (`under`), each from its anchor."""
    index = _entries()
    if kind not in index:
        raise KeyError(f"no landmark called {kind}: draw it (scripts/generate_landmarks.py) before standing it")
    return index[kind]


def curios_of(zone):
    """A zone's curios as the index says them (generate_landmarks.py's `curio`: the small things the world's
    generator scatters over its wilds, design/mmo.md, *Curios*): [(kind, entry)], in the index's order. An
    entry's `curio` says which of the zone's lands it stands in, how many of it at the most, and whether it
    stands on the land or out in the water."""
    return [(kind, e) for (kind, e) in _entries().items() if e.get("zone") == zone and "curio" in e]


def stand(c, kind, x, y):
    """A landmark stood on a canvas, its anchor's cell at (x, y): footing under it, the ground it passes over
    kept clear."""
    e = landmark(kind)
    for (dx, dy) in e["cells"]:
        c.put(x + dx, y + dy, FOOTING)
    for (dx, dy) in e.get("under", ()):
        if c.get(x + dx, y + dy) in (None, FOOTING):
            c.put(x + dx, y + dy, None)
    c.marks.append((kind, x, y))


WONDERS = {}     # key -> dict(name, zone, make, afloat), in the order they were written


def wonder(key, name, zone, afloat=False):
    """Register a wonder: `name` is what the game calls it (lettered as it is walked into), `zone` whose it
    is; `afloat` for one that stands in water (or cloud, or lava) and not on the zone's ground, which lays
    whatever ground it has itself."""
    def deco(fn):
        assert key not in WONDERS, f"two wonders called {key}"
        WONDERS[key] = dict(name=name, zone=zone, make=fn, afloat=afloat)
        return fn
    return deco


def scatter(c, seed, tile, n, r0, r1, salt, clear=3, only=(None,)):
    """`n` of a thing standing loose between `r0` and `r1` cells from the middle, each on ground the canvas has
    left to the land (or one of `only`), `clear` cells from anything else set on it."""
    put = []
    for k in range(n * 8):
        if len(put) >= n:
            break
        a = 2 * math.pi * h01(seed, k, salt)
        d = r0 + (r1 - r0) * math.sqrt(h01(seed, k, salt + 1))
        x, y = int(round(d * math.cos(a))), int(round(d * math.sin(a)))
        if c.get(x, y, "none") not in only:
            continue
        near = [c.get(x + ox, y + oy) for oy in range(-clear, clear + 1) for ox in range(-clear, clear + 1) if (ox, oy) != (0, 0)]
        if any(t is not None and t not in map_audit.WALKABLE and t not in map_audit.POOLS for t in near):
            continue
        c.put(x, y, tile)
        put.append((x, y))
    return put


# ---------------------------------------------------------------------------
# The Necropolis
# ---------------------------------------------------------------------------

@wonder("wyrms_rest", "The Wyrm's Rest", "necropolis")
def wyrms_rest(seed):
    """A dragon's skeleton lying where it fell, along a way one walks under its ribs: eight pairs of them
    arching over a way seven wide, its skull at the way's end with a light still in its eye, the bones of its
    wings raised either side of its shoulders, and its tail trailing off in a curl of loose bones. It lies
    along x, its head down the screen to the right, in a hollow of bare earth among the dead trees, lanterns
    burning low along its flanks where somebody still comes."""
    c = Canvas()
    R = 46
    _clear(c, R)
    # the hollow it lies in: bare earth worn under the bones, gravel down the way
    for (x, r) in ((-30, 9), (-20, 11), (-9, 12), (2, 12), (12, 11)):
        c.blob(x, 0, r, DIRT, seed + x, wobble=0.22)
    for (x, r) in ((-28, 4), (-17, 5), (-6, 4), (5, 5)):
        c.blob(x, 0, r, GRAVEL, seed + x * 3, wobble=0.3)
    # its ribs, a pair every five cells, a foot either side of the way
    for x in range(-33, 6, 5):
        stand(c, "wyrm_rib", x, 0)
    # its skull at the way's end, down its own middle
    stand(c, "wyrm_skull", 19, 1)
    # its wings, raised either side of its shoulders
    stand(c, "wyrm_wing", 3, -10)
    stand(c, "wyrm_wing", 1, 13)
    # its tail: loose bones curling away behind it
    for k in range(5):
        c.put(-39 - k * 2, int(round(4.5 * math.sin(k * 1.25))) - k, BONES)
    # lanterns along its flanks, and the graves of those who came to look
    for x in (-26, -11):
        c.put(x, -9, LANTERN)
        c.put(x - 3, 9, LANTERN)
    for (x, y) in ((-34, -13), (-30, -13), (-26, -13), (-20, 14), (-16, 14)):
        c.put(x, y, TOMBSTONE)
    scatter(c, seed, BONES, 7, 16, 34, 9311)
    scatter(c, seed, DEAD_TREE, 9, 30, R - 3, 9321)
    return c, R


@wonder("soul_well", "The Soul Well", "necropolis")
def soul_well(seed):
    """A pit of ghost-fire in the fen, a column of it standing six characters high out of a round wall of old
    stone, and round it a ring of seven monoliths three characters tall, their runes lit by turns: two of them
    leaning, one snapped off. The ground inside the ring is rubble and bare earth, nothing growing; outside it
    the graves of those who came, each facing the fire, and the fen's pools."""
    c = Canvas()
    R = 30
    _clear(c, R)
    c.blob(0, 0, 18, DIRT, seed, wobble=0.12)
    c.blob(0, 0, 10, GRAVEL, seed + 3, wobble=0.18)
    stand(c, "soul_well", 1, 1)
    kinds = ("soul_obelisk", "soul_obelisk_leaning", "soul_obelisk", "soul_obelisk_broken", "soul_obelisk",
             "soul_obelisk_leaning", "soul_obelisk")
    for k, kind in enumerate(kinds):
        a = math.radians(12 + k * 360.0 / len(kinds))
        stand(c, kind, int(round(14 * math.cos(a))) + 1, int(round(14 * math.sin(a))) + 1)
    # the graves round it, in two broken rings, and pools of the fen between them
    for k in range(18):
        a = math.radians(k * 20 + 7)
        if h01(seed, k, 9331) < 0.3:
            continue
        r = 21 if k % 2 else 25
        c.put(int(round(r * math.cos(a))), int(round(r * math.sin(a))), TOMBSTONE)
    scatter(c, seed, REEDS, 6, 20, R - 2, 9341)
    return c, R


# ---------------------------------------------------------------------------
# The Tundra
# ---------------------------------------------------------------------------

@wonder("frozen_leviathan", "The Frozen Leviathan", "tundra")
def frozen_leviathan(seed):
    """A sea-beast frozen whole in a berg of blue ice out on the bay, the berg lying along x with the beast's
    head at its near end (down the screen to the right), its tail's fluke standing out of the far end's top:
    round it the bay's ice cracked where the berg heaved, snow drifted against its back, a hole of dark water
    at its head, and slabs of the ice it threw up tumbled round it in a broken ring, which is where whoever
    comes to look stands, in front of it and beside it."""
    c = Canvas()
    R = 34
    _clear(c, R)
    # the bay's ice round it, cracked where it heaved; snow drifted against its back and its far end
    c.blob(-1, -2, 17, ICE, seed, wobble=0.15)
    c.blob(0, -1, 11, CRACKED_ICE, seed + 1, wobble=0.3)
    c.blob(-9, -9, 6, SNOW_DRIFT, seed + 2, wobble=0.3)
    c.blob(-13, -2, 4, SNOW_DRIFT, seed + 3, wobble=0.3)
    stand(c, "leviathan_berg", 4, 0)
    # the hole of dark water by its head, where it broke the ice
    c.blob(11, -6, 3.6, WATER, seed + 5, wobble=0.25)
    c.blob(11, -6, 1.5, gm.DEEP, seed + 6, wobble=0.2)
    # the slabs it threw up, tumbled round it in a broken ring
    for (kind, x, y) in (("ice_slab", 2, 10), ("ice_jumble", 12, 7), ("ice_slab_turned", -13, 8), ("ice_jumble", -17, -4),
                         ("ice_slab", -5, -13), ("ice_slab_turned", 8, -12), ("ice_jumble", 19, 2), ("ice_slab", -9, 15)):
        stand(c, kind, x, y)
    scatter(c, seed, ICE_BLOCK, 6, 20, R - 4, 9411)
    return c, R


@wonder("frostfall", "The Frostfall", "tundra")
def frostfall(seed):
    """A waterfall frozen as it fell from the crags: a curtain of blue ice hanging in the corner of a cirque of
    dark rock, the cirque's two arms running out along x and y toward us, its plunge pool frozen in the floor
    between them and out before it, and on the pool columns of ice standing free where its icicles met the
    floor, to walk between. Snow lies drifted against the rock, gravel where it has fallen."""
    c = Canvas()
    R = 30
    _clear(c, R)
    # the rock's foot: gravel and drifted snow; the plunge pool frozen, out across the floor and before it
    c.blob(-8, -8, 12, GRAVEL, seed, wobble=0.25)
    c.blob(-13, -2, 5, SNOW_DRIFT, seed + 1, wobble=0.3)
    c.blob(-2, -13, 5, SNOW_DRIFT, seed + 2, wobble=0.3)
    c.blob(-3, -3, 10, ICE, seed + 3, wobble=0.18)
    c.blob(-4, -4, 6, CRACKED_ICE, seed + 4, wobble=0.25)
    stand(c, "frostfall", -9, -9)
    # the columns of ice standing free on the pool
    for (kind, x, y) in (("ice_column", -1, -4), ("ice_column", -4, 0), ("ice_column_lone", 2, 2), ("ice_column_lone", -6, 4),
                         ("ice_column_lone", 4, -6)):
        stand(c, kind, x, y)
    scatter(c, seed, ROCK, 6, 18, R - 3, 9511)
    return c, R


# ---------------------------------------------------------------------------
# The Wildwood
# ---------------------------------------------------------------------------

@wonder("elder_oak", "The Elder Oak", "wildwood")
def elder_oak(seed):
    """The one colossal tree of the world, in a clearing of the old wood: its trunk four cells across at the
    clearing's back, forking low into a crown that spreads wide rather than tall, an arm of it reaching out over the
    way to its door and another over the pool, sweeping down either side of the trunk where they are in sight, with
    lanterns hung along both; a doorway lit in its roots on the face of its trunk turned from the light (toward +x),
    a way to it along x passing under two of its roots that arch up out of the ground, and a pool at its foot to the
    way's left. Leaf litter and moss under it, stumps of the lesser trees cleared round it."""
    c = Canvas()
    R = 36
    _clear(c, R)
    c.blob(-3, -3, 16, LEAF_LITTER, seed, wobble=0.2)
    c.blob(-6, -6, 8, MOSS, seed + 1, wobble=0.25)
    c.blob(6, -5, 7, MOSS, seed + 2, wobble=0.3)
    stand(c, "elder_oak", -4, -4)
    stand(c, "elder_door", -3, -5)
    # the way to its door, under two of its roots
    for x in (2, 8):
        stand(c, "elder_root", x, -5)
    # the pool at its foot
    c.blob(-5, 5, 4.2, WATER, seed + 3, wobble=0.25)
    for a in (150, 60, 100):
        # reeds standing in its edge: the last cell of water out from its middle (a reed a cell or two off the
        # water left a strip of bank too narrow to walk, which the zone filled)
        last = None
        for k in range(0, 10):
            x, y = int(round(-5 + k * math.cos(math.radians(a)))), int(round(5 + k * math.sin(math.radians(a))))
            if c.get(x, y) != WATER:
                break
            last = (x, y)
        if last:
            c.put(*last, REEDS)
    # stumps of what was cleared round it, a lamp at the way's mouth
    for (x, y) in ((13, -1), (13, -9)):
        c.put(x, y, LAMP)
    scatter(c, seed, STUMP, 6, 16, R - 9, 9611)
    scatter(c, seed, MUSHROOM, 4, 14, R - 9, 9621)
    return c, R


@wonder("fairy_ring", "The Fairy Ring", "wildwood")
def fairy_ring(seed):
    """A ring of toadstools as tall as houses on the downs, round a floor of moss: seven great ones, red capped
    and spotted white, their gills lit from beneath, and between them clumps of little ones; motes rising off
    them into the ring. Flowers and long grass round it, the downs' own."""
    c = Canvas()
    R = 26
    _clear(c, R)
    c.blob(0, 0, 15, FLOWERS, seed, wobble=0.18)
    c.blob(0, 0, 10, MOSS, seed + 1, wobble=0.1)
    kinds = ("toadstool_great", "toadstool_tall", "toadstool_pair", "toadstool_great", "toadstool_tall", "toadstool_great", "toadstool_pair")
    for k, kind in enumerate(kinds):
        a = math.radians(20 + k * 360.0 / len(kinds))
        stand(c, kind, int(round(11 * math.cos(a))) + 1, int(round(11 * math.sin(a))) + 1)
    for k in range(len(kinds)):
        if k in (1, 4):
            continue
        a = math.radians(20 + (k + 0.5) * 360.0 / len(kinds))
        stand(c, "toadstool_small", int(round(11.5 * math.cos(a))), int(round(11.5 * math.sin(a))))
    scatter(c, seed, MUSHROOM, 5, 15, R - 3, 9631)
    scatter(c, seed, ROCK, 3, 16, R - 3, 9641)
    return c, R


# ---------------------------------------------------------------------------
# The Archipelago
# ---------------------------------------------------------------------------

@wonder("drowned_galleon", "The Drowned Galleon", "archipelago")
def drowned_galleon(seed):
    """A great ship broken in two on the tide flats, lying along x: its stern half settled and leaning, its
    castle's windows and its lantern still lit, its red sails torn on its masts; five cells of sand between
    the halves where it broke, a way through it, its cargo spilled there; its bow half reared up on its broken
    end, its stem and figurehead high over the open ground under its keel. Round it the flats' wet sand and
    shells, pools the tide left, wreckage."""
    c = Canvas()
    R = 34
    _clear(c, R)
    c.blob(0, 1, 16, SAND, seed, wobble=0.2)
    c.blob(-6, 6, 7, MARSH, seed + 1, wobble=0.3)
    c.blob(9, -6, 6, SHELLS, seed + 2, wobble=0.3)
    c.blob(1, 1, 5, SHELLS, seed + 3, wobble=0.25)
    stand(c, "galleon_stern", -2, 1)
    stand(c, "galleon_bow", 7, 1)
    stand(c, "galleon_cargo", -2, 3)
    # pools the tide left, one at the stern, one past the bow
    c.blob(-9, -10, 3.6, WATER, seed + 4, wobble=0.3)
    c.blob(14, 7, 3.4, WATER, seed + 5, wobble=0.3)
    # wreckage: crates washed up, a broken spar
    for (x, y) in ((-12, 6), (4, 9), (11, -4)):
        c.put(x, y, CRATES)
    scatter(c, seed, CORAL, 5, 14, R - 4, 9711)
    scatter(c, seed, ROCK, 4, 16, R - 4, 9721)
    return c, R


@wonder("krakens_reach", "The Kraken's Reach", "archipelago", afloat=True)
def krakens_reach(seed):
    """Colossal tentacles risen out of the lagoon in a ring round a deck of planks and rocks: the deck at the
    disc's west, a pier five wide from it east to the coves' shore passing under a loop of tentacle, the ring's
    arms curling over the deck toward its middle (those on the screen's left curling right, those on its right
    curling left), one coiled about a ship's anchor at the back, and the kraken's eye under the water off the
    deck's south side. Everything it stands on it lays itself: the deck, the pier, the tentacles' footing."""
    c = Canvas()
    R = 34
    _clear(c, R)
    # the deck, and a rock on its back corner
    c.rect(-10, -5, 13, 11, PLANKS)
    for (x, y) in ((-10, -5), (-9, -5), (-10, -4), (-8, -5), (-10, -3)):
        c.put(x, y, ROCK)
    # the pier east to the shore
    c.rect(3, -2, 31, 5, PLANKS)
    stand(c, "kraken_arch", 12, 0)
    # the ring of arms round the deck, in the water
    for (kind, a, r) in (("kraken_tentacle", 115, 11), ("kraken_tentacle", 160, 12), ("kraken_anchor", 210, 12),
                         ("kraken_tentacle_left", 255, 12), ("kraken_tentacle_left", 300, 11), ("kraken_tentacle", 75, 10)):
        ra = math.radians(a)
        stand(c, kind, int(round(-4 + r * math.cos(ra))), int(round(r * math.sin(ra))))
    stand(c, "kraken_eye", 1, 8)
    for (x, y) in ((0, 2), (-6, 2)):
        c.put(x, y, CRATES)
    return c, R


# ---------------------------------------------------------------------------
# The Citadel
# ---------------------------------------------------------------------------

@wonder("kingsblade", "The Kingsblade", "citadel")
def kingsblade(seed):
    """A sword the height of a tower driven into a heap of old stone on the heath, banners tied to its guard and
    a shaft of light on it: the ground round its heap worn bare by those who came to try it, and their shields
    left planted in a ring round it; an avenue of banners in to it from the south (+x+y, straight down the
    screen), where the heath's trail goes by, its way cobbled (grass spills over a paving's edge, so a slant
    of it is no staircase), so whoever comes up it walks straight at the sword."""
    c = Canvas()
    R = 30
    _clear(c, R)
    c.blob(0, 0, 11, DIRT, seed, wobble=0.18)
    c.blob(0, 0, 6, GRAVEL, seed + 1, wobble=0.25)
    # the avenue: cobbles seven cells across on the diagonal, from the worn ground out to the disc's edge, and
    # banners either side of it in pairs
    for y in range(-R, R + 1):
        for x in range(-R, R + 1):
            if abs(x - y) <= 3 and 14 <= x + y <= 44 and math.hypot(x, y) <= R - 2:
                c.put(x, y, COBBLE)
    for t in (11, 15, 19):
        c.put(t + 3, t - 3, BANNER)
        c.put(t - 3, t + 3, BANNER)
    stand(c, "kingsblade", 2, 2)
    # the shields of those who tried, in a ring round it, but for the avenue's mouth
    kinds = ("kingsblade_shield_kite", "kingsblade_shield_round", "kingsblade_shield_heater")
    for k in range(2, 8):
        a = math.radians(22.5 + k * 45)
        stand(c, kinds[k % 3], int(round(0.5 + 9.5 * math.cos(a))), int(round(0.5 + 9.5 * math.sin(a))))
    scatter(c, seed, ROCK, 6, 15, R - 3, 9811)
    scatter(c, seed, BUSH, 4, 16, R - 3, 9821)
    return c, R


# The King's Game's position, a piece to a square (file along x, rank along y; White's side the +y edge): no
# two on squares side by side (a piece is a cell of cover in the middle of its square, and two squares side by
# side would leave two cells between them, too tight to walk), Black's queen taken and lying beside the board
CHESS_POSITION = (
    ("chess_king_white", 6, 7), ("chess_rook_white", 3, 7), ("chess_queen_white", 3, 4), ("chess_bishop_white", 1, 5),
    ("chess_knight_white", 4, 3), ("chess_pawn_white", 0, 6), ("chess_pawn_white", 2, 6), ("chess_pawn_white", 5, 6),
    ("chess_pawn_white", 7, 6), ("chess_pawn_white", 6, 5),
    ("chess_king_black", 6, 0), ("chess_rook_black", 4, 0), ("chess_bishop_black", 2, 3), ("chess_knight_black", 1, 2),
    ("chess_pawn_black", 0, 1), ("chess_pawn_black", 2, 1), ("chess_pawn_black", 5, 1), ("chess_pawn_black", 7, 1),
    ("chess_pawn_black", 6, 2))
SQUARE = 3      # cells a side of a square of the board


@wonder("kings_game", "The King's Game", "citadel")
def kings_game(seed):
    """A chess board laid in the pastures, eight squares by eight of three cells by three, square to the grid,
    pale flagstones and dark slate in turn, with pieces three and four characters tall standing on it in the
    middle of a game, white marble against black, and Black's queen taken and lying on her side in the meadow
    beside it; banners at its corners. A ring of mown grass round it, the pastures' long grass beyond."""
    c = Canvas()
    R = 28
    _clear(c, R)
    h = 4 * SQUARE
    c.rect(-h - 2, -h - 2, 2 * h + 4, 2 * h + 4, GRASS)
    for j in range(8):
        for i in range(8):
            c.rect(-h + SQUARE * i, -h + SQUARE * j, SQUARE, SQUARE, STONE if (i + j) % 2 == 0 else SLATE)
    for (kind, i, j) in CHESS_POSITION:
        stand(c, kind, -h + 1 + SQUARE * i, -h + 1 + SQUARE * j)
    stand(c, "chess_queen_fallen", h + 3, 3)
    for (x, y) in ((-h - 2, -h - 2), (h + 1, -h - 2), (h + 1, h + 1), (-h - 2, h + 1)):
        c.put(x, y, BANNER)
    return c, R


# ---------------------------------------------------------------------------
# The Colony
# ---------------------------------------------------------------------------

# The Fallen Ark's landmarks, each at its anchor (the nearest cell of its footing), from the wonder's middle: its hull
# lies with its broken end's axis on (-15, 4) and its stern's on (6, -5), turned 22 degrees from across the screen
# (scripts/landmarks_colony.py, ARK_TURN), so the anchors are where that puts them
ARK_HULL_AT = (7, -2)
ARK_BELL_AT = (9, -2)          # the bell of its engine, hanging from the stern
ARK_RIBS_AT = (("ark_rib", -18, 9), ("ark_rib_bare", -22, 11))      # the frames standing past its broken end
ARK_FURROW = ((10.2, -4.1), (0.982, 0.191))      # where the furrow it ploughed starts (the bell's mouth), and its way


@wonder("fallen_ark", "The Fallen Ark", "colony")
def fallen_ark(seed):
    """A starship come down in the salvage fields long ago: a broken length of its hull lying sunk in the dust across
    the wonder's middle, turned so its stern is nearer us than its broken end, at the head of the furrow it ploughed
    coming in from the east. The bell of its engine hangs from its stern swung round on its mount, its core still
    burning, looking back down the furrow toward whoever comes up it from the spur; past its broken end, to the west,
    two of its frames stand on their own, arches to walk under. The furrow is gravel churned up between banks of
    cracked earth; the ground round the hull is scorched and cracked, plates of it lie flat in the dust, its cargo
    spilled, rocks thrown up, and the salvagers' masts stand at the furrow's mouth."""
    c = Canvas()
    R = 32
    _clear(c, R)
    # the scorched ground round it
    for (x, y, r) in ((-12, 6, 9), (-3, 2, 10), (5, -2, 8), (-22, 8, 7)):
        c.blob(x, y, r, CRACKED_EARTH, seed + x * 7 + y, wobble=0.28)
    # the furrow: gravel between banks of cracked earth, from the bell's mouth back east toward the spur
    (fx, fy), (dx, dy) = ARK_FURROW
    for y in range(-R, R + 1):
        for x in range(-R, R + 1):
            along = (x - fx) * dx + (y - fy) * dy
            across = -(x - fx) * dy + (y - fy) * dx
            if not (-1.0 <= along <= 23.0) or math.hypot(x, y) > R - 3:
                continue
            w = 4.4 - 0.06 * along + 0.5 * math.sin(along * 0.7 + seed)
            if abs(across) <= w * 0.55:
                c.put(x, y, GRAVEL)
            elif abs(across) <= w:
                c.put(x, y, CRACKED_EARTH)
    # gravel thrown out of its broken end, round the frames
    c.blob(-21, 8, 4, GRAVEL, seed + 5, wobble=0.3)
    stand(c, "ark_hull", *ARK_HULL_AT)
    stand(c, "ark_engine", *ARK_BELL_AT)
    for (kind, x, y) in ARK_RIBS_AT:
        stand(c, kind, x, y)
    # pieces of its plating torn off as it came down, stuck in the furrow's banks, and rocks it threw up onto them;
    # its deck plates lying in the dust, its cargo spilled, and the salvagers' masts at the furrow's mouth
    for (k, along) in enumerate((6.0, 11.0, 16.5)):
        side = 1 if k % 2 else -1
        x, y = fx + dx * along - dy * side * 3.4, fy + dy * along + dx * side * 3.4
        stand(c, "ark_plate_bent" if k == 1 else "ark_plate", int(round(x)), int(round(y)))
    for (x, y, w, h) in ((15, -3, 2, 2), (21, 0, 2, 2), (-4, 12, 2, 2), (-27, 4, 2, 2), (2, 9, 3, 2), (-10, -12, 2, 2)):
        c.rect(x, y, w, h, METAL)
    for (x, y) in ((13, 6), (-9, 15), (-15, -12)):
        c.put(x, y, CRATES)
    for (x, y) in ((30, -8), (29, 7)):
        c.put(x, y, PYLON)
    scatter(c, seed, ROCK, 4, 16, R - 3, 9911)
    return c, R


SHARD_RING = (("shard_great", 20), ("shard_lean", 80), ("shard_great_cyan", 140), ("shard_great", 205), ("shard_lean", 265),
              ("shard_great_cyan", 320))


@wonder("singing_shards", "The Singing Shards", "colony")
def singing_shards(seed):
    """Crystals many characters tall round the crater that grew them, on the crystal flats: the crater in the
    middle, its floor the light they came from; round it six of them in a ring, violet and cyan by turns (bursts
    of prisms as tall as towers, and great single ones leaning out from the pit), each lit from inside and
    pulsing in its own time, and clumps of small ones between; the ground cracked out from the crater in rays,
    small crystals of the flats' own scattered beyond."""
    c = Canvas()
    R = 28
    _clear(c, R)
    c.blob(0, 0, 16, CRACKED_EARTH, seed, wobble=0.2)
    c.blob(0, 0, 7, GRAVEL, seed + 1, wobble=0.2)
    stand(c, "shard_heart", 2, 2)
    for (kind, a) in SHARD_RING:
        r = math.radians(a)
        cx, cy = 9.5 * math.cos(r), 9.5 * math.sin(r)
        if kind == "shard_lean":
            stand(c, kind, int(round(cx + 0.5)), int(round(cy + 0.5)))
        else:
            stand(c, kind, int(round(cx + 1)), int(round(cy + 1)))
    for k in range(6):
        r = math.radians(50 + k * 60)
        stand(c, "shard_small", int(round(13.5 * math.cos(r))), int(round(13.5 * math.sin(r))))
    scatter(c, seed, CRYSTAL, 7, 18, R - 3, 9921)
    scatter(c, seed, ROCK, 3, 18, R - 3, 9931)
    return c, R


# ---------------------------------------------------------------------------
# The Cinderlands
# ---------------------------------------------------------------------------

@wonder("titans_forge", "The Titan's Forge", "cinderlands", afloat=True)
def titans_forge(seed):
    """An island in the caldera's lava with the Titan's anvil on it, broadside to whoever comes, its hammer
    laid on it, chained down, its runes and its metal still glowing, and the Titan's hearth beside it; reached
    from the caldera's south-east shore by a causeway on the diagonal x = y (straight up the screen), cinder
    between two kerbs of basalt, braziers burning along it. Everything it stands on it lays itself: the island
    (cinder, a floor of pale ash round the anvil), the causeway, its kerbs; the lava round it is the caldera's.
    It keeps clear only round the island and along the causeway: the caldera's south-east shore has a sliver of
    the range in it inside the disc, which no cell of a wonder may touch."""
    c = Canvas()
    R = 38
    _clear(c, 15)
    for y in range(-R, R + 1):
        for x in range(-R, R + 1):
            if abs(x - y) <= 9 and 10 <= x + y <= 54 and math.hypot(x, y) <= R - 1:
                c.put(x, y, None)
    c.blob(-2, -2, 12.5, CINDER, seed, wobble=0.16)
    c.blob(-10, 3, 5.5, CINDER, seed + 3, wobble=0.15)      # room behind the hearth (a spit of it the zone filled)
    c.blob(-2, -2, 8, ASH, seed + 1, wobble=0.2)
    c.blob(-8, 1, 3, SCORIA, seed + 2, wobble=0.3)
    # the causeway: up the diagonal from the island's edge to the shore and on onto it, kerbed with basalt
    for y in range(-R, R + 1):
        for x in range(-R, R + 1):
            if 14 <= x + y <= 52 and math.hypot(x, y) <= R - 1:
                if abs(x - y) <= 6:
                    c.put(x, y, CINDER)
                elif abs(x - y) == 7 and x + y <= 40:
                    c.put(x, y, BASALT)
    for t in range(10, 26, 5):
        c.put(t + 3, t - 3, BRAZIER)
        c.put(t - 3, t + 3, BRAZIER)
    stand(c, "titan_anvil", 0, 0)
    stand(c, "titan_hearth", -9, 3)
    for (x, y) in ((6, 1), (1, 6), (-10, -5), (-5, -10)):     # (three clear of the lava: one a cell off it left a spit
        c.put(x, y, BRAZIER)                                   # too narrow, which the zone filled)
    return c, R


@wonder("phoenix_roost", "The Phoenix Roost", "cinderlands")
def phoenix_roost(seed):
    """A spire of black basalt standing in the basalt stands by the caldera, a nest of scorched branches on top
    as wide as a house and a phoenix of fire in it; the ground round its foot burnt to ash and strewn with its
    feathers of flame, still burning; a broken ring of the stands' basalt round that, obsidian and charred trees
    beyond."""
    c = Canvas()
    R = 30
    _clear(c, R)
    c.blob(0, 0, 11, ASH, seed, wobble=0.2)
    c.blob(0, 0, 5, SCORIA, seed + 1, wobble=0.3)
    stand(c, "phoenix_spire", 1, 1)
    for k in range(7):
        a = math.radians(15 + k * 360 / 7.0 + 14 * (h01(seed, k, 9941) - 0.5))
        r = 5.5 + 2.5 * h01(seed, k, 9951)
        stand(c, "phoenix_feather", int(round(r * math.cos(a))), int(round(r * math.sin(a))))
    # a broken ring of basalt round it, wide gaps to walk through
    for k in range(6):
        a = math.radians(40 + k * 60)
        c.blob(int(round(16 * math.cos(a))), int(round(16 * math.sin(a))), 1.8, BASALT, seed + 10 + k, wobble=0.3)
    scatter(c, seed, OBSIDIAN, 5, 19, R - 3, 9961)
    scatter(c, seed, CHARRED_TREE, 4, 20, R - 3, 9971)
    return c, R


# ---------------------------------------------------------------------------
# The Dunes
# ---------------------------------------------------------------------------

SUN_OBELISKS = ((-5, 5), (3, 5), (-5, 12), (3, 12), (-5, 19), (3, 19), (-5, 26), (3, 26))   # in pairs along the avenue,
                                                                                            # the last on the left broken


@wonder("sun_pyramid", "The Sun Pyramid", "dunes")
def sun_pyramid(seed):
    """A smooth pyramid of white limestone in the sand sea, its capstone of gold shining, its lit face (+y, down
    the screen to the left) toward whoever comes: a court of flagstones across its foot and an avenue of them seven
    wide running from it to the disc's edge, red granite obelisks in pairs along it, one snapped off; a sphinx
    couched on the court's left beside the avenue's head, its face to the way; braziers at the avenue's mouth.
    The sand round it rippled, nothing else."""
    c = Canvas()
    R = 38
    _clear(c, R)
    c.blob(0, 16, 16, SAND, seed, wobble=0.18)
    for (x, y, r) in ((-20, 14, 7), (18, 8, 8), (14, -26, 6), (-24, -12, 6), (-16, -22, 5)):
        c.blob(x, y, r, RIPPLES, seed + x, wobble=0.3)
    # the court across its foot, and the avenue from it to the edge
    c.rect(-13, -7, 23, 7, STONE)
    c.rect(-4, 0, 7, 37, STONE)
    stand(c, "sun_pyramid", 5, -8)
    stand(c, "sun_sphinx", -10, 3)
    for k, (x, y) in enumerate(SUN_OBELISKS):
        stand(c, "sun_obelisk_broken" if k == 6 else "sun_obelisk", x, y)
    for (x, y) in ((-6, 33), (4, 33), (-16, -2), (10, -1)):
        c.put(x, y, BRAZIER)
    for (x, y) in ((8, 3), (-8, 9)):
        c.put(x, y, URN)
    scatter(c, seed, BONES, 4, 18, R - 3, 9991)
    scatter(c, seed, ROCK, 4, 20, R - 3, 9993)
    return c, R


@wonder("sky_arch", "The Sky Arch", "dunes")
def sky_arch(seed):
    """A natural arch of red sandstone in the mesas, standing across the screen with a way five wide under it
    straight up the screen; its span a beam of pale caprock along the sky. Beside it, off its right foot,
    a boulder balanced on a neck of rock the wind has all but worn through; round it hoodoos, spires of the banded
    rock with caps of the pale. Cracked red earth under it, the mesas' rippled sand round it, a few outcrops of their
    rock at the back, cactus."""
    c = Canvas()
    R = 30
    _clear(c, R)
    c.blob(0, 0, 13, CRACKED_EARTH, seed, wobble=0.2)
    c.blob(9, 9, 7, CRACKED_EARTH, seed + 1, wobble=0.3)
    for (x, y, r) in ((-14, 10, 7), (12, -12, 7), (-6, -18, 6), (18, 6, 6)):
        c.blob(x, y, r, RIPPLES, seed + x, wobble=0.3)
    stand(c, "sky_arch", 0, 0)
    stand(c, "balanced_rock", 10, -7)
    stand(c, "hoodoo", -11, 2)
    stand(c, "hoodoo_twin", 3, -12)
    stand(c, "hoodoo", -5, -12)
    for (x, y, r) in ((-18, -14, 2.6), (-22, -2, 2.0), (14, -18, 2.2)):
        c.blob(x, y, r, MESA, seed + x * 3, wobble=0.25)
    scatter(c, seed, CACTUS, 6, 14, R - 3, 9995)
    scatter(c, seed, ROCK, 5, 14, R - 3, 9997)
    return c, R


# ---------------------------------------------------------------------------
# The Acropolis
# ---------------------------------------------------------------------------

@wonder("colossus", "The Colossus", "acropolis", afloat=True)
def colossus(seed):
    """A giant of bronze on the terraces' cape, astride the way front on at the water's edge, a foot on a plinth of
    marble either side of it and a torch held up, burning, looking out over the sea: a square court of marble
    flagstones round its feet (a diamond on the screen, the way running through it from its top corner, where the
    land is, to its bottom, which stands out over the sea as a quay), tripods of bronze with fire in their bowls
    flanking the way in front of it, columns at the court's two side corners and cypresses on the land behind it.
    It stands where the cape's east shore crosses the screen, so the sea is in front of it: it lays its own ground
    and clears only round it (afloat), the sea round the quay the zone's own."""
    c = Canvas()
    R = 26
    for y in range(-R, R + 1):
        for x in range(-R, R + 1):
            if math.hypot(x, y) <= R and x + y <= 12:
                c.put(x, y, None)
    c.blob(-4, -4, 13, DIRT, seed, wobble=0.2)
    c.rect(-7, -7, 18, 18, STONE)
    stand(c, "colossus", 0, 0)
    stand(c, "colossus_tripod", 7, 1)
    stand(c, "colossus_tripod", 1, 7)
    for (x, y) in ((-7, 10), (10, -7)):
        c.put(x, y, COLUMN)
    for (x, y) in ((-11, 1), (-11, -5), (1, -11), (-5, -11), (-14, -9), (-9, -14)):
        c.put(x, y, CYPRESS)
    scatter(c, seed, BUSH, 3, 15, R - 3, 9981, only=(None,))
    scatter(c, seed, ROCK, 3, 15, R - 3, 9983, only=(None,))
    return c, R


@wonder("wooden_horse", "The Wooden Horse", "acropolis")
def wooden_horse(seed):
    """A horse of planks on wheels as tall as a temple, in a meadow among the olive groves, broadside across the
    screen with its head to the right, a way under its belly straight up the screen; its hatch hanging open and a
    rope ladder down from it. The crane it was raised with still stands off its tail, crates of its makers' gear by it;
    off its head the camp they left, tents round a dead fire. Flowers and long grass round it, olives at the edge."""
    c = Canvas()
    R = 30
    _clear(c, R)
    c.blob(0, 0, 18, FLOWERS, seed, wobble=0.2)
    c.blob(-4, -2, 9, TALL_GRASS, seed + 1, wobble=0.3)
    c.blob(0, 0, 6, DIRT, seed + 2, wobble=0.3)
    stand(c, "wooden_horse", 0, 0)
    stand(c, "horse_crane", -9, 6)
    for (x, y) in ((-12, 9), (-7, 11), (-13, 4)):
        c.put(x, y, CRATES)
    # the camp its makers left, off its head: tents round a dead fire
    for (x, y) in ((12, -10), (16, -6), (9, -15)):
        c.put(x, y, TENT)
    c.put(13, -12, CAMPFIRE)
    scatter(c, seed, TREE, 8, 20, R - 3, 9985)
    scatter(c, seed, BUSH, 4, 14, R - 3, 9987)
    return c, R


# ---------------------------------------------------------------------------
# The Hollow
# ---------------------------------------------------------------------------

JACK_COMPANY = (("jack_small", 4, -9), ("jack_grin", -9, 3), ("jack_pair", 6, 3), ("jack_small", -6, 6), ("jack_grin", 9, -4))


@wonder("old_jack", "Old Jack", "hollow")
def old_jack(seed):
    """A carved pumpkin the size of a house in a clearing of the russet wood, its candle coming and going in its eyes
    and its grin, face to the way: round it its smaller kin, some carved and lit, a pair not yet; the patch it grew
    in run wild about it (rows of pumpkins either side of the clearing, dark earth and fallen leaves between), a
    scarecrow, a dead tree over it full of crows, the Hollow's lanterns where the spur comes in. The wood closes round
    it."""
    c = Canvas()
    R = 28
    _clear(c, R)
    c.blob(0, 0, 15, RED_LEAVES, seed, wobble=0.25)
    c.blob(0, 0, 8, DIRT, seed + 1, wobble=0.3)
    # the patch, run wild: two fields of it either side of the clearing, square to the world
    c.rect(-17, -6, 7, 12, PUMPKINS)
    c.rect(-6, -18, 12, 7, PUMPKINS)
    stand(c, "old_jack", 2, 2)
    for (kind, x, y) in JACK_COMPANY:
        stand(c, kind, x, y)
    stand(c, "crow_tree", -8, -8)
    c.put(-14, 9, SCARECROW)
    for (x, y) in ((14, 9), (9, 14), (17, -2)):
        c.put(x, y, LANTERN)
    for (x, y) in ((-13, 13), (13, -13)):
        c.put(x, y, HAYSTACK)
    scatter(c, seed, MAPLE, 7, 19, R - 2, 9961)
    scatter(c, seed, STUMP, 3, 15, R - 3, 9963)
    return c, R


ABBEY_NAVE = (("abbey_arch", -3), ("abbey_arch_broken", 3), ("abbey_arch", 9))   # its nave's arches, each over the cell (k, k)


@wonder("rose_window", "The Rose Window", "hollow")
def rose_window(seed):
    """A ruined abbey in the manor grounds: its nave running straight up the screen under three pointed arches (one
    broken), cobbled and strewn with fallen leaves, lanterns along it; at its head, up the screen, its west wall
    standing alone with the rose window in it still glazed and lit, its colours thrown on the nave's floor, a doorway
    through its foot to the graves behind it. Graves in rows either side of the nave, maples and dead trees round it; a
    spur comes up to the nave's mouth from the manor's trail."""
    c = Canvas()
    R = 30
    _clear(c, R)
    c.blob(0, 0, 18, GRAVEL, seed, wobble=0.2)
    for y in range(-R, R + 1):
        for x in range(-R, R + 1):
            if abs(x - y) <= 4 and -22 <= x + y <= 24 and math.hypot(x, y) <= R - 2:
                c.put(x, y, COBBLE)
    for (x, y, r) in ((-12, 4, 3.0), (6, -11, 3.0), (-16, -6, 2.6), (14, 9, 2.6)):
        c.blob(x, y, r, RED_LEAVES, seed + x * 7, wobble=0.35)
    stand(c, "rose_window", -9, -9)
    for (kind, k) in ABBEY_NAVE:
        stand(c, kind, k, k)
    # graves in rows either side of the nave, behind the arches' feet; the abbey's graveyard behind its wall
    for k in (0, 6, 12):
        for (dx, dy) in ((7, -7), (8, -9), (-7, 7), (-9, 8)):
            x, y = k + dx, k + dy
            if math.hypot(x, y) <= R - 3:
                c.put(x, y, TOMBSTONE)
    for (x, y) in ((-17, -11), (-14, -16), (-11, -19), (-19, -15), (-16, -20)):
        c.put(x, y, TOMBSTONE)
    for (x, y) in ((3, -3), (-3, 3), (9, 3), (3, 9)):
        c.put(x, y, LANTERN)
    scatter(c, seed, MAPLE, 5, 21, R - 2, 9971)
    scatter(c, seed, DEAD_TREE, 3, 21, R - 2, 9973)
    return c, R


# ---------------------------------------------------------------------------
# The Tangle
# ---------------------------------------------------------------------------

JAGUAR_AT = (6, 6)      # the head's anchor (the middle of the front of the way through its jaws), from the wonder's middle


@wonder("jaguar_gate", "The Jaguar Gate", "tangle")
def jaguar_gate(seed):
    """A colossal jaguar's head of the temple's stone set in the wall of a court of the sunken temple, front on, its
    open jaws the court's gate: the way through them runs straight up the screen out of a forecourt of flagstones in
    front of it into the court behind it. The court's two front walls run from the head's ends, one along x and one
    along y (lengths of the temple's wall, a V on the screen with the head at its foot); inside it, flagstones through
    moss, stelae of the temple at its sides, where they are seen beside the head, jade statues, urns and glowing
    toadstools, and its far walls broken. What is behind the head is hidden by it from in front: the court's things
    stand beside it, or far enough back to be over its crown."""
    c = Canvas()
    R = 27
    _clear(c, R)
    hx, hy = JAGUAR_AT
    c.blob(0, 0, 18, MOSS, seed, wobble=0.22)
    # the court: flagstones behind the head between its walls, moss coming up through them
    for y in range(-R, R + 1):
        for x in range(-R, R + 1):
            ux, uy = x - hx, y - hy
            if ux <= 2 and uy <= 2 and ux + uy <= -6 and ux >= -22 and uy >= -22 and math.hypot(x, y) <= R - 2:
                c.put(x, y, STONE)
    for (x, y, r) in ((-8, -2, 3.4), (-2, -9, 3.0), (-13, -11, 3.2), (-6, -14, 2.6), (-14, -4, 2.4)):
        c.blob(x, y, r, MOSS, seed + x * 5 + y, wobble=0.35)
    # the forecourt before its jaws, flagstones square to the world (a diamond on the screen under the head)
    c.rect(hx + 1, hy + 1, 9, 9, STONE)
    for (x, y, r) in ((hx + 7, hy + 3, 1.0), (hx + 3, hy + 7, 0.9)):
        c.blob(x, y, r, MOSS, seed + 11 + x, wobble=0.3)
    stand(c, "jaguar_gate", hx, hy)
    # the court's front walls, from the head's back corners: along x on its left, along y on its right
    for k in range(9, 23):
        c.put(hx - k, hy + 3, WALL)
        c.put(hx + 3, hy - k, WALL)
    # its far walls, broken: lengths of them with wide gaps
    for k in list(range(-22, -15)) + list(range(-9, -3)):
        c.put(hx - 23, hy + k, WALL)
        c.put(hx + k, hy - 23, WALL)
    # stelae at the court's sides (beside the head, seen past its cheeks), and two out in the forecourt's corners
    for (kind, x, y) in (("jaguar_stela", hx - 16, hy - 1), ("jaguar_stela_leaning", hx - 1, hy - 16), ("jaguar_stela", hx - 19, hy - 8),
                         ("jaguar_stela", hx - 8, hy - 19), ("jaguar_stela_broken", hx + 11, hy - 2), ("jaguar_stela_leaning", hx - 2, hy + 11)):
        stand(c, kind, x, y)
    # jade statues in the court's far corners and by its walls, urns, the temple's glowing toadstools
    for (x, y) in ((hx - 19, hy - 19), (hx - 19, hy - 4), (hx - 4, hy - 19)):
        c.put(x, y, STATUE)
    for (x, y) in ((hx - 14, hy - 14), (hx - 11, hy - 6), (hx - 6, hy - 11)):
        c.put(x, y, URN)
    for (x, y) in ((hx + 10, hy + 6), (hx + 6, hy + 10), (hx - 17, hy - 12), (hx - 12, hy - 17)):
        c.put(x, y, GLOWCAP)
    scatter(c, seed, JUNGLE_TREE, 5, 21, R - 2, 9611)
    scatter(c, seed, BUSH, 4, 16, R - 3, 9613)
    return c, R


LOTUS_AT = (-5, -5)     # the lotus's middle, from the wonder's middle (its anchor is two cells nearer, the nearest of its foot)


@wonder("moon_lotus", "The Moon Lotus", "tangle", afloat=True)
def moon_lotus(seed):
    """A lotus as wide as a house open on the black water of the delta, off the bog's west shore, luminous, the moon in
    its heart: its buds standing round it out of the water, some shut, one opening, its pads lying about it with their
    rims turned up. A deck of planks before it (down the screen from it), and a boardwalk five wide from the deck east
    to the shore, landing among reeds and glowing toadstools. Afloat: the water round it is the channel's, and it sets
    only the deck, the boardwalk, the landing and what stands in the water; the bog's shore has a sliver of the range
    in it south of the boardwalk's landing, which it keeps off."""
    c = Canvas()
    R = 24
    lx, ly = LOTUS_AT
    # nothing over the water but what stands in it; the landing on the shore cleared round the boardwalk's end
    for y in range(-R, R + 1):
        for x in range(-R, R + 1):
            if math.hypot(x, y) <= R and (y <= 8 or x <= 4):
                c.put(x, y, None)
    # the deck before the lotus, and the boardwalk from it to the shore and onto it
    c.rect(-1, -1, 7, 7, PLANKS)
    c.rect(6, 0, 12, 5, PLANKS)
    # the landing: the bog's mud worn bare where the boardwalk comes ashore
    c.blob(19, 2, 5, DIRT, seed, wobble=0.3)
    for (x, y) in ((17, -3), (17, 7), (22, -1)):
        c.put(x, y, GLOWCAP)
    # the lotus, and round it in the water its buds and its pads
    stand(c, "moon_lotus", lx + 2, ly + 2)
    for (kind, x, y) in (("lotus_bud", lx - 8, ly + 1), ("lotus_bud_open", lx - 5, ly - 5), ("lotus_bud", lx + 2, ly - 8),
                         ("lotus_bud_bent", lx + 6, ly - 2), ("lotus_bud", 9, -4), ("lotus_bud_bent", 8, 8), ("lotus_bud_open", -4, 8)):
        stand(c, kind, x, y)
    for (kind, x, y) in (("lotus_pad", lx - 6, ly + 6), ("lotus_pad", lx + 5, ly - 7), ("lotus_pad_small", lx - 9, ly - 3),
                         ("lotus_pad_small", 12, -5), ("lotus_pad", 2, 10), ("lotus_pad_small", lx - 1, ly - 11), ("lotus_pad_small", -6, 3)):
        stand(c, kind, x, y)
    return c, R


# ---------------------------------------------------------------------------
# The Aerie
# ---------------------------------------------------------------------------

ORRERY_AT = (-1, -1)    # the orrery's middle, from the wonder's middle (its anchor is two cells nearer, the nearest of its foot)


@wonder("great_orrery", "The Great Orrery", "aerie")
def great_orrery(seed):
    """The star court's armillary of brass, on the tip of the court's causeway north of the trail, where the sky is all
    round it: a court of the midnight star paving square to the world round its plinth (a diamond on the screen), a
    border of flagstones round that with columns at its corners, the court's telescope on its left raised to the sky
    and its celestial globe on its right; the orrery's worlds swing out over the paving on their arms, over heads.
    Banners on the border, the lightning rods the Aerie lights its ways with at the court's near corners, and beyond it
    the court's own flagstones and grass. Its spur comes up level with it on the screen, from its left, where it is
    seen whole as one walks up to it (from in front only its plinth is in sight until one is at its foot)."""
    c = Canvas()
    R = 26
    _clear(c, R)
    ox, oy = ORRERY_AT
    c.blob(ox, oy, 14, STONE, seed, wobble=0.18)
    c.rect(ox - 8, oy - 8, 17, 17, STONE)
    c.rect(ox - 6, oy - 6, 13, 13, STAR_PAVING)
    stand(c, "great_orrery", ox + 2, oy + 2)
    stand(c, "orrery_telescope", ox - 3, oy + 7)
    stand(c, "orrery_globe", ox + 7, oy - 3)
    for (x, y) in ((ox - 8, oy - 8), (ox + 8, oy - 8), (ox - 8, oy + 8), (ox + 8, oy + 8)):
        c.put(x, y, COLUMN)
    for (x, y) in ((ox - 8, oy - 2), (ox - 2, oy - 8), (ox + 8, oy + 3), (ox + 3, oy + 8)):
        c.put(x, y, BANNER)
    for (x, y) in ((ox + 11, oy + 6), (ox + 6, oy + 11)):
        c.put(x, y, LIGHTNING_ROD)
    scatter(c, seed, COLUMN, 3, 16, R - 3, 9701)
    scatter(c, seed, CRYSTAL, 3, 16, R - 3, 9703)
    return c, R


ISLES_TERRACE = 8       # the terrace at the tip of the land is this many cells a side, its far corner the wonder's middle


@wonder("drifting_isles", "The Drifting Isles", "aerie", afloat=True)
def drifting_isles(seed):
    """Islets of rock hanging over the sea of cloud off the outer bend of the windswept steps, seen from a terrace of
    flagstones laid on the very tip of the land: the terrace square to the world, its far corner (the wonder's middle,
    up the screen) where the land ends, columns either side of that corner and banners at its side corners; round it
    in the cloud, up the screen and either side of it, the isles: the greatest out to the left with a ruined portico on
    it and a stream falling off it into the cloud, two smaller ones higher out to the right, their water falling too,
    lumps of bare rock afloat between them. Afloat: everything over the cloud is the isles' footing, which draws cloud under
    it; the land round the terrace is left to the steps."""
    c = Canvas()
    R = 20
    n = ISLES_TERRACE
    # the land at the tip cleared for the terrace and round it; nothing laid over the cloud but the isles
    for y in range(-R, R + 1):
        for x in range(-R, R + 1):
            if math.hypot(x - n / 2.0, y - n / 2.0) <= n * 0.95:
                c.put(x, y, None)
    c.rect(0, 0, n, n, STONE)
    for (x, y) in ((0, 3), (3, 0)):          # (three in from the edge: the cloud's edge is the side of a gap as cover is)
        c.put(x, y, COLUMN)
    for (x, y) in ((0, n - 1), (n - 1, 0)):
        c.put(x, y, BANNER)
    c.put(n - 1, n - 1, LIGHTNING_ROD)
    # the isles, round the terrace's far corner in the cloud
    for (kind, x, y) in (("isle_great", -5, 8), ("isle_small", 7, -6), ("isle_rock", -3, -3), ("isle_rock", -10, 1),
                         ("isle_small", 12, -10)):
        stand(c, kind, x, y)
    return c, R


# ---------------------------------------------------------------------------
# The Shogunate
# ---------------------------------------------------------------------------

@wonder("nine_roof_pagoda", "The Nine-Roof Pagoda", "shogunate")
def nine_roof_pagoda(seed):
    """A pagoda of vermilion nine roofs high on the shrine steps, in a court of flagstones sixteen cells square (a
    diamond on the screen) in raked gravel: an avenue of flagstones in to the court from the west (up the screen to the
    left, where the spur comes in: walked down it, the pagoda is seen whole, down the screen to the right), stone
    lanterns in pairs along it and two great lanterns of bronze at its mouth into the court; the temple's bell in its
    tower beside the avenue, passed on the way in; cherries round it with their petals under them, a maple or two,
    moss."""
    c = Canvas()
    R = 28
    _clear(c, R)
    c.blob(0, 0, 17, GRAVEL, seed, wobble=0.12)
    for (x, y, r) in ((-13, 13, 5.0), (13, -13, 5.0), (14, 12, 4.0), (-12, -14, 4.0)):
        c.blob(x, y, r, MOSS, seed + x * 3 + y, wobble=0.3)
    # the court, and the avenue to it from the west, six wide (the pagoda's middle is between four cells)
    # cherries round the court with their petals under them, and a maple or two (the petals laid before anything
    # stands on them)
    trees = ((-14, -9, SAKURA), (-11, -15, SAKURA), (-4, -16, MAPLE), (5, -15, SAKURA), (12, -10, SAKURA), (15, -3, MAPLE),
             (15, 5, SAKURA), (11, 13, SAKURA), (3, 15, SAKURA), (-6, 15, MAPLE), (-17, 12, SAKURA))
    for (x, y, t) in trees:
        if t == SAKURA:
            c.blob(x, y, 3.2, PETALS, seed + x * 7 + y, wobble=0.3)
    c.rect(-8, -8, 16, 16, STONE)
    c.rect(-27, -3, 19, 6, STONE)
    stand(c, "pagoda", 1, 1)
    stand(c, "pagoda_bell", -13, 8)
    for y in (-4, 3):
        stand(c, "pagoda_lantern", -9, y)
        for x in (-13, -17, -21, -25):
            c.put(x, y, STONE_LANTERN)
    for (x, y, t) in trees:
        c.put(x, y, t)
    scatter(c, seed, SAKURA, 4, 19, R - 3, 9801)
    scatter(c, seed, ROCK, 3, 19, R - 3, 9803)
    return c, R


SEA_TORII_X = 13        # the torii stands across the pier this far out along it from the wonder's middle


@wonder("sea_gate", "The Sea Gate", "shogunate", afloat=True)
def sea_gate(seed):
    """A torii of vermilion as tall as a tower standing in the sea off the shrine steps' tip, where the shore runs
    straight down the screen and the open sea is to its right: a pier of red planks five wide out along x from a court
    of flagstones on the shore, under the torii and on to a landing past it in the open sea, so whoever walks out has it
    in sight the whole way, down the screen to the right of them; stone lanterns standing in the water in pairs along
    the pier, the wedded rocks off its south side roped together. Afloat: it lays its court, its pier and its landing
    over the sea, and the water round them is the sea's."""
    c = Canvas()
    R = 26
    _clear(c, R)
    t = SEA_TORII_X
    # the court on the shore at the pier's head (its corner over the water a quay), cherries and lanterns on it
    c.blob(-25, 4, 3.6, PETALS, seed, wobble=0.3)
    c.blob(-19, 10, 3.6, PETALS, seed + 1, wobble=0.3)
    c.rect(-22, -5, 10, 11, STONE)
    for (x, y) in ((-25, 4), (-19, 10)):
        c.put(x, y, SAKURA)
    for (x, y) in ((-22, -5), (-22, 5), (-13, 5)):
        c.put(x, y, STONE_LANTERN)
    # the pier, under the torii and on to the landing
    c.rect(-12, -2, t + 17, 5, RED_PLANKS)
    c.rect(t + 4, -3, 6, 7, RED_PLANKS)
    stand(c, "sea_torii", t, 0)
    # stone lanterns in the water in pairs along it, four clear of each other and of the torii's legs
    for k, x in enumerate(range(t - 5, -6, -4)):
        stand(c, "sea_lantern_moss" if k % 2 else "sea_lantern", x, 3)
        stand(c, "sea_lantern" if k % 2 else "sea_lantern_moss", x, -3)
    stand(c, "wedded_rocks", t - 7, 11)
    return c, R


# ---------------------------------------------------------------------------
# The Metropolis
# ---------------------------------------------------------------------------

@wonder("idol", "The Idol", "metropolis")
def idol(seed):
    """A hologram many storeys tall over a plaza in a corner of the neon strip: a singer made of light standing on the
    beam of her dais, the plaza square to the world, wet asphalt with an apron of steel along its two near edges and a
    panel of lit glass in its left, right and near corners (nothing pale up the screen from her: she is light, added,
    and over pale steel she burnt out to white), the projectors that throw her on its left and right corners (its ends
    across the screen) and a mast at its near corner; a walk of flagstones in to it from the north, where the
    spur comes down from the west road (walked down it she is in sight whole, down the screen ahead); neon signs and
    vending machines round its edge, the strip's wet asphalt round that. She hides nobody: the plaza is open ground
    to fight across under her."""
    c = Canvas()
    R = 21
    _clear(c, R)
    # the ground up the screen from her, as far as she rises, kept wet asphalt (a drift of the strip's flagstones the
    # land laid there stood behind her shoulders, and burnt white under her)
    for y in range(-R, R + 1):
        for x in range(-R, R + 1):
            if abs(x - y) <= 5 and x + y < 0 and math.hypot(x, y) <= R - 1:
                c.put(x, y, ASPHALT)
    c.rect(-2, -R + 1, 5, R - 9, STONE)            # the walk in from the north
    # the plaza: wet asphalt (she is light, added, and reads against the dark: over pale steel she burnt out to
    # white, and whatever is up the screen from her is behind her), an apron of steel two wide along its two near
    # edges, a panel of lit glass in its left, right and near corners
    c.rect(-8, -8, 17, 17, ASPHALT)
    c.rect(-8, 7, 17, 2, METAL)
    c.rect(7, -8, 2, 17, METAL)
    for (x, y) in ((-6, 4), (4, -6), (4, 4)):
        c.rect(x, y, 3, 3, GLASS)
    stand(c, "idol", 1, 1)
    stand(c, "idol_projector", -8, 8)
    stand(c, "idol_projector_r", 8, -8)
    c.put(8, 8, PYLON)                              # (a mast at the far corner stood behind her shoulders, and its light
                                                    # under her glow burnt white)
    for (x, y) in ((-3, -10), (3, -10), (-10, 2), (2, 10), (10, -2), (-10, -4)):
        c.put(x, y, NEON_SIGN)
    for (x, y) in ((3, 10), (10, 3)):
        c.put(x, y, VENDING)
    scatter(c, seed, NEON_SIGN, 3, 14, R - 3, 9901)
    scatter(c, seed, CRATES, 2, 14, R - 3, 9903)
    return c, R


ENGINE_MOAT = (12.0, 13.6)      # the coolant's ring round the Sun Engine's yard, cells from its middle


@wonder("sun_engine", "The Sun Engine", "metropolis")
def sun_engine(seed):
    """A torus of steel on pylons in the reactor park with a caged sun burning in it, where the east trail from the town
    ends at the park's north-south trail: its yard the park's wet asphalt under it (a yard of pale steel, under the sun's
    light, burnt white), and round the yard a ring of the reactor's glowing coolant, broken on the west for a walkway of
    steel in from the trail's end between two capacitor coils crackling at its mouth, so whoever comes out of the town
    walks straight at it (down the screen to the right, in sight whole). The ring of coolant is round, as a pool may be;
    the steel only square. Masts and plasma cores round the ring, three and more clear of it, the park's teal plate
    beyond."""
    c = Canvas()
    R = 27
    _clear(c, R)
    c.blob(0, 0, 22, ASPHALT, seed, wobble=0.15)
    for (x, y, r) in ((14, -16, 4.0), (-8, 19, 3.6), (18, 12, 3.4), (-17, -15, 3.4)):
        c.blob(x, y, r, CIRCUIT, seed + x * 3 + y, wobble=0.3)
    r0, r1 = ENGINE_MOAT
    for y in range(-R, R + 1):
        for x in range(-R, R + 1):
            d = math.hypot(x, y)
            if r0 <= d <= r1 and not (x < 0 and abs(y) <= 3):
                c.put(x, y, COOLANT)
    c.rect(-R + 1, -3, R - 13, 7, METAL)           # the walkway in from the west, over the ring's gap, to the yard's
                                                    # asphalt (pale steel under the sun's light burnt white)
    stand(c, "sun_engine", 0, 0)
    for y in (-4, 4):
        stand(c, "sun_coil", -18, y)
    for (x, y) in ((0, -18), (13, -13), (18, 0), (13, 13), (0, 18)):     # (three and more clear of the ring: the coolant's
        c.put(x, y, PYLON)                                                  # edge is the side of a gap as cover is)
    for (x, y) in ((-14, -14), (-14, 14), (20, -8), (20, 8)):
        c.put(x, y, PLASMA)
    scatter(c, seed, CRATES, 3, 17, R - 3, 9911)
    return c, R


# ---------------------------------------------------------------------------
# The Arcanum
# ---------------------------------------------------------------------------

SPELL_RING = 12         # the ring of rune stones round the Unfinished Spell's court, cells from its middle


@wonder("unfinished_spell", "The Unfinished Spell", "arcanum")
def unfinished_spell(seed):
    """A mage's tower on the north shard's rune fields caught in the instant it blew apart: its stump standing in a court
    of cracked flagstones, everything above it hanging round a sphere of light (all of it the one landmark, over heads),
    a chunk of its wall afloat over its own crater on the court's east side and the mage's desk on its west; round the
    court the ring of rune stones the spell was cast in, broken on the north where the spur comes in (walked down it, the
    tower is ahead, down the screen, in sight whole), the mage's pages blown over the flagstones, loose rocks of the
    blast out on the glimmering turf, crystal grown where the magic soaked in."""
    c = Canvas()
    R = 26
    _clear(c, R)
    c.blob(0, 0, 17, GLIMMER, seed, wobble=0.2)
    c.blob(0, 0, 9.5, STONE, seed + 1, wobble=0.14)
    c.blob(-5, 7, 2.6, PAGES, seed + 2, wobble=0.3)            # the mage's pages, blown out of their desk
    stand(c, "spell_tower", 0, 0)
    stand(c, "spell_chunk", 6, -4)
    stand(c, "spell_desk", -4, 6)
    # the ring of rune stones, broken on the north (-y) where the way comes in, one of them gone
    for k in range(10):
        a = math.radians(-90 + 18 + k * 36)
        x, y = int(round(SPELL_RING * math.cos(a))), int(round(SPELL_RING * math.sin(a)))
        if k in (0, 4, 9):
            continue                    # the way in, between the ring's two northmost stones; one blown away
        c.put(x, y, RUNE_STONE)
    scatter(c, seed, CRYSTAL, 4, 15, R - 3, 9921)
    scatter(c, seed, ROCK, 3, 15, R - 3, 9925)
    scatter(c, seed, RUNE_STONE, 2, 16, R - 3, 9923)
    return c, R


STACKS_WALL = -4        # the canyon's tall side: its bookcases stand on this row (y), their books to +y
STACKS_COURT = (18, 0)  # the reading court at its east end, and the great lectern in its middle


@wonder("the_stacks", "The Stacks", "arcanum")
def the_stacks(seed):
    """A canyon walled with bookcases in the library's ruins: the cases five people tall standing end to end along its
    north side (a row along x, their books facing the way, their backs to the ruins), books flying off them
    over the way and pages drifting down; on its south side cases fallen on their backs with their books spilt, gaps
    between them; its floor the library's flagstones strewn with pages. It runs from its mouth on the west, where the
    spur comes in (walked down it the cases are on the left, the way ahead and down the screen), to a round reading court
    at its east end with the great lectern in its middle, two more cases behind it."""
    c = Canvas()
    R = 30
    _clear(c, R)
    w = STACKS_WALL
    # the canyon's floor (its tall side's back is to the ruins)
    c.rect(-27, w + 1, 38, 7, STONE)
    for (x, y, r) in ((-20, 0, 2.6), (-9, 2, 2.2), (2, -1, 2.4), (9, 2, 1.8)):
        c.blob(x, y, r, PAGES, seed + x * 3 + y, wobble=0.3)
    # the reading court at its east end
    cx, cy = STACKS_COURT
    c.blob(cx, cy, 7.5, STONE, seed + 7, wobble=0.12)
    c.rect(cx - 4, cy - 4, 9, 9, STAR_PAVING)             # the lectern's floor of star paving, square to the world
    # the tall side: seven cases end to end along the row, the third and the sixth burst (their heap a row out, in the
    # canyon), and two more behind the court
    for (k, x) in enumerate(range(-22, 9, 5)):
        if k in (2, 5):
            stand(c, "stacks_shelf_spill", x, w + 1)
        else:
            stand(c, "stacks_shelf", x, w)
    for x in (17, 22):
        stand(c, "stacks_shelf", x, cy - 8)
    # the fallen side: cases on their backs, five cells apart
    for x in (-21, -11, -1):
        stand(c, "stacks_heap", x, w + 9)
    stand(c, "stacks_lectern", cx + 1, cy + 1)
    # rune stones lighting its mouth, a scatter of the ruins' columns and urns round it
    for (x, y) in ((-29, w + 1), (-29, w + 7)):
        c.put(x, y, RUNE_STONE)
    scatter(c, seed, COLUMN, 3, 16, R - 3, 9931)
    scatter(c, seed, URN, 2, 16, R - 3, 9933)
    return c, R


# ---------------------------------------------------------------------------
# The Ironpeaks
# ---------------------------------------------------------------------------

LIFT_AT = (-4, 3)       # the Lift's anchor (the nearest corner of its collar), from the wonder's middle
LIFT_HOUSE = (6, -5)    # ...and its winding house's from the Lift's (landmarks_ironpeaks.HOUSE_AT says the same)


@wonder("great_lift", "The Great Lift", "ironpeaks")
def great_lift(seed):
    """A mine's headframe in the quarry, its wheel turning over its shaft, and its winding house beside it with the rope
    running between them over the yard: a yard of cobbles square to the world round both, worn into the quarry's bare
    earth, the stone cut out of the shaft stacked under derricks along its edges, a spoil heap of the shaft's rock behind
    the headframe, braziers at the yard's corners, an anvil by the house, crates."""
    c = Canvas()
    R = 24
    _clear(c, R)
    lx, ly = LIFT_AT
    hx, hy = lx + LIFT_HOUSE[0], ly + LIFT_HOUSE[1]
    c.blob(0, 0, 19, DIRT, seed, wobble=0.25)
    for (x, y, r) in ((-12, 8, 3.0), (10, 10, 2.6), (12, -12, 2.8), (-10, -14, 2.4)):
        c.blob(x, y, r, STONE, seed + x * 7 + y, wobble=0.3)
    # the yard, square to the world, round the headframe and the house
    c.rect(lx - 6, hy - 6, (hx + 4) - (lx - 6) + 1, (ly + 4) - (hy - 6) + 1, COBBLE)
    stand(c, "great_lift", lx, ly)
    stand(c, "lift_house", hx, hy)
    # the spoil heap behind the headframe, up the screen from it
    c.blob(lx - 11, ly - 15, 2.6, MOUNTAIN, seed + 3, wobble=0.2)
    # cut stone stacked under derricks along the yard's south and west edges, crates
    for (x, y) in ((lx - 6, ly + 4), (lx - 1, ly + 4), (lx + 4, ly + 4), (lx - 6, ly - 1)):
        c.put(x, y, DERRICK)
    for (x, y) in ((hx + 4, hy + 5), (hx + 4, hy - 6)):
        c.put(x, y, CRATES)
    # braziers at the yard's corners, an anvil by the house's door
    for (x, y) in ((lx - 6, hy - 6), (hx + 4, ly + 4)):
        c.put(x, y, BRAZIER)
    c.put(hx + 4, hy - 1, ANVIL)
    scatter(c, seed, ROCK, 5, 17, R - 2, 9971)
    scatter(c, seed, DERRICK, 3, 18, R - 3, 9973)
    return c, R


GIANT_AT = (-4, -4)     # the giant's anchor (the middle of his face's front row), from the wonder's middle
GIANT_HAND = (6, 6)     # ...and his hand's from his, three cells clear of his chin (landmarks_ironpeaks.HAND_AT says the same)


@wonder("sleeping_giant", "The Sleeping Giant", "ironpeaks")
def sleeping_giant(seed):
    """A giant asleep in the causeway's back wall: his face a cliff of granite across the screen, the rock of the wall
    running on behind him and out either side of his shoulders, his hand open on the ground before his chin (three cells
    clear of it, a way round it) with the miners' shrine in it; a way of bare earth worn to the shrine down the screen from it, standing stones along it and a
    brazier either side of the hand, basalt standing in clumps about the floor, firs at its edge."""
    c = Canvas()
    R = 28
    _clear(c, R)
    gx, gy = GIANT_AT
    hx, hy = gx + GIANT_HAND[0], gy + GIANT_HAND[1]
    gu, gv = gx - gy, gx + gy
    # the wall he lies in: rock from the row behind his face's band back to the disc's edge, and either side of his band
    # down to its front row, so his shoulders go into it
    for y in range(-R, R + 1):
        for x in range(-R, R + 1):
            if (x + y <= gv - 5 or (x + y <= gv and abs(x - y - gu) >= 12)) and math.hypot(x, y) <= R - 1:
                c.put(x, y, MOUNTAIN)
    stand(c, "sleeping_giant", gx, gy)
    stand(c, "giant_hand", hx, hy)
    # the way worn to the shrine, down the screen from the hand, standing stones along it
    for k in range(1, 9):
        for w in (-1, 0, 1):
            c.put(hx + k + w, hy + k - w, DIRT)
            c.put(hx + k + w + 1, hy + k - w, DIRT)
    for k in (3, 7):
        c.put(hx + k - 3, hy + k + 3, STANDING_STONE)
        c.put(hx + k + 3, hy + k - 3, STANDING_STONE)
    for (x, y) in ((hx - 7, hy + 3), (hx + 3, hy - 7)):
        c.put(x, y, BRAZIER)
    # basalt standing in clumps about the floor, firs and rocks toward its edge
    for (x, y, r) in ((-6, 17, 1.6), (17, -6, 1.6), (16, 10, 1.4)):
        c.blob(x, y, r, BASALT, seed + x * 3 + y, wobble=0.2)
    scatter(c, seed, FIR, 6, 18, R - 2, 9981)
    scatter(c, seed, ROCK, 4, 14, R - 3, 9983)
    return c, R


# ---------------------------------------------------------------------------
# The Reef
# ---------------------------------------------------------------------------

MAEL_AT = (-8, 8)          # the Maelstrom's middle, from the wonder's: out in the trench
MAEL_WRECK = (12, 0)       # ...the wreck it threw out (the middle of her keel's front row), on the shore
MAEL_SHORE = (-0.6, 0.8)   # ...and which way the trench lies from the shore at the wonder's middle: its spot is chosen so


@wonder("maelstrom", "The Maelstrom", "reef", afloat=True)
def maelstrom(seed):
    """The sea standing up again out of the trench off the kelp woods' south shore, a tower of water turning with three
    wrecks going round in it, seen from a lookout on the shore across the screen from it: the wreck it threw out lying
    broadside on the shore beyond the lookout, shell lamps either side of where one stands to watch, heads of coral and
    old timbers strewn along the strand, kelp. Afloat: the tower stands in the trench, its footing out in the water, and
    everything else the wonder sets is four cells and more inland of the shore (the side away from `MAEL_SHORE`), so none
    of it is laid out over the water; the rest of the disc is left to the land, and the sea in it stays the sea."""
    c = Canvas()
    R = 24
    _clear(c, R)
    nx, ny = MAEL_SHORE

    def put(x, y, t, inland=4):
        if nx * x + ny * y <= -inland:
            c.put(x, y, t)
    stand(c, "maelstrom", *MAEL_AT)
    stand(c, "maelstrom_wreck", *MAEL_WRECK)
    # the lookout: shell lamps either side of where one stands to watch, the strand's wrack worn bare under them
    for (x, y) in ((1, -6), (-4, -7)):
        put(x, y, SHELL_LAMP)
    # heads of coral and old timbers strewn along the strand, kelp further in
    for (x, y, t) in ((15, 4, CORAL), (-9, -12, CORAL), (12, -12, WRECK), (-2, -14, WRECK), (17, -6, KELP), (5, -17, KELP),
                      (19, 1, ROCK), (-12, -9, ROCK)):
        put(x, y, t)
    return c, R


PEARL_AT = (-4, -4)        # the clam's anchor (its front row's middle), from the wonder's middle
PEARL_GATE = (9, 9)        # ...and the temple's gate's (the middle of its way's front row): the court's near corner, far
                           # enough down the screen that its pediment's top stays under the clam's foot (26 steps of x + y)


@wonder("the_pearl", "The Pearl", "reef")
def the_pearl(seed):
    """The drowned city's old temple court with the Pearl in it: a court of mosaics square to the world, the giant clam
    lying open at its far side, its pearl glowing; the temple's gate standing at its near corner, through which the way in
    comes up the screen to it; columns of the temple still standing along the court's sides, a statue either side of the
    clam, shell lamps lit before it, heads of coral grown in the court's corners; seabed and coral grit round it, worn
    bare where the divers came."""
    c = Canvas()
    R = 26
    _clear(c, R)
    c.blob(0, 0, 18, SEABED, seed, wobble=0.25)
    for (x, y, r) in ((-14, 6, 3.0), (8, -14, 2.6), (12, 12, 2.4)):
        c.blob(x, y, r, CORAL_SAND, seed + x * 7 + y, wobble=0.3)
    c.rect(-6, -6, 15, 15, MOSAIC)
    stand(c, "pearl_clam", *PEARL_AT)
    stand(c, "pearl_arch", *PEARL_GATE)
    # the temple's columns still standing outside the court's two far sides, three cells clear of the clam's ends (its
    # band reaches (-9, -3) and (-3, -9))
    for k in (2, 6, 10):
        c.put(-8, k, COLUMN)
        c.put(k, -8, COLUMN)
    # a statue either side before the clam, and shell lamps lit before it on the court
    c.put(-4, 3, STATUE)
    c.put(3, -4, STATUE)
    for (x, y) in ((0, 1), (1, 0)):
        c.put(x, y, SHELL_LAMP)
    scatter(c, seed, CORAL, 4, 19, R - 3, 9991)
    scatter(c, seed, COLUMN, 3, 18, R - 4, 9993)
    return c, R


# ---------------------------------------------------------------------------
# Looking at them
# ---------------------------------------------------------------------------

# ---------------------------------------------------------------------------
# The Carnival
# ---------------------------------------------------------------------------

WHEEL_AT = (5, -2)      # the wheel's anchor (the front middle of its deck), from the wonder's middle: toward the pier's road


@wonder("grand_wheel", "The Grand Wheel", "carnival")
def grand_wheel(seed):
    """A great wheel turning on its boarding deck out on the pier near its end, beside the pier's road on its west (walked
    down the road, the wheel is beside it and a little ahead, in sight whole): the pier's boards round it, its ticket booth
    before the deck on the road's side, festoons of lanterns round the plaza's edge, a row of booths along its far side
    looking back at it, a barrel at each end of them."""
    c = Canvas()
    R = 22
    _clear(c, R)                # (its ground the pier's own boards; the pier's road runs through its east edge, where it
                                # sets nothing: a crate scattered there was a cell on the road)
    wx, wy = WHEEL_AT
    stand(c, "grand_wheel", wx, wy)
    stand(c, "wheel_booth", wx + 4, wy + 6)
    # a row of booths along its far side (along y, west of it), looking back at the wheel, a gap in its middle, a barrel
    # at each end
    for k in list(range(-8, -3)) + list(range(4, 9)):
        c.put(-9, k, BOOTH)
    for k in (-9, 9):
        c.put(-9, k, BARREL)
    # festoons round the plaza's edge, each three and more clear of anything
    for k in range(10):
        a = math.radians(-160 + k * 34)
        x, y = int(round(16 * math.cos(a))), int(round(16 * math.sin(a)))
        near = [c.get(x + ox, y + oy) for oy in range(-3, 4) for ox in range(-3, 4)]
        if x < 6 and all(t in (None, BOARDS) for t in near):
            c.put(x, y, FESTOON)
    return c, R


LAUGH_AT = (6, 6)       # the face's anchor (the middle of the front of the way through its mouth), from the wonder's middle


@wonder("laughing_gate", "The Laughing Gate", "carnival")
def laughing_gate(seed):
    """A funhouse's face in the ghost train's yards, front on, laughing, its mouth open down to the ground and the way
    through it straight up the screen out of a forecourt of cobbles into the funhouse's court behind it, as the
    Jaguar Gate's jaws are the way into its temple's: the court's two front walls run from the face's back corners (old
    brick, a V on the screen with the face at its foot), its far walls broken; in it cobbles, the funhouse's mirrors
    standing at its sides where they are seen past the face's cheeks and toward its back, festoons; a ghost train's cars
    in the forecourt's corners, its lanterns; the yards' bare earth and dead trees round it all."""
    c = Canvas()
    R = 27
    _clear(c, R)
    hx, hy = LAUGH_AT
    c.blob(0, 0, 19, DIRT, seed, wobble=0.22)
    # the court: cobbles behind the face between its walls
    for y in range(-R, R + 1):
        for x in range(-R, R + 1):
            ux, uy = x - hx, y - hy
            if ux <= 2 and uy <= 2 and ux + uy <= -5 and ux >= -21 and uy >= -21 and math.hypot(x, y) <= R - 2:
                c.put(x, y, COBBLE)
    for (x, y, r) in ((-8, -3, 2.6), (-3, -10, 2.4), (-12, -12, 2.8)):
        c.blob(x, y, r, DIRT, seed + x * 5 + y, wobble=0.35)
    # the forecourt before its mouth, cobbles square to the world (flagstones there were white under its lights)
    c.rect(hx + 1, hy + 1, 9, 9, COBBLE)
    stand(c, "laughing_gate", hx, hy)
    # the court's front walls, from the face's back corners: along x on its left, along y on its right
    for k in range(7, 22):
        c.put(hx - k, hy + 3, WALL)
        c.put(hx + 3, hy - k, WALL)
    # its far walls, broken: lengths of them with wide gaps
    for k in list(range(-21, -15)) + list(range(-9, -3)):
        c.put(hx - 22, hy + k, WALL)
        c.put(hx + k, hy - 22, WALL)
    # the funhouse's mirrors: tall ones at the court's sides, seen past the face's cheeks; wide ones further back
    for (kind, x, y) in (("laughing_mirror", hx - 15, hy - 1), ("laughing_mirror", hx - 1, hy - 15),
                         ("laughing_mirror_wide", hx - 13, hy - 9), ("laughing_mirror_wide", hx - 9, hy - 13),
                         ("laughing_mirror", hx - 18, hy - 18)):
        stand(c, kind, x, y)
    for (x, y) in ((hx - 9, hy - 5), (hx - 5, hy - 9)):
        c.put(x, y, MIRROR)
    for (x, y) in ((hx - 19, hy - 10), (hx - 10, hy - 19), (hx - 14, hy - 4), (hx - 4, hy - 14)):
        c.put(x, y, FESTOON)
    # the ghost train's cars in the forecourt's corners, its lanterns
    for (x, y) in ((hx + 9, hy + 2), (hx + 2, hy + 9)):
        c.put(x, y, GHOST_CAR)
    for (x, y) in ((hx + 11, hy + 6), (hx + 6, hy + 11)):
        c.put(x, y, LANTERN)
    scatter(c, seed, DEAD_TREE, 5, 20, R - 2, 9951)
    scatter(c, seed, CRATES, 3, 16, R - 3, 9953)
    return c, R


GROUNDS = {"tundra": SNOW, "wildwood": GRASS, "archipelago": SAND, "necropolis": DEAD_GRASS, "citadel": GRASS, "colony": DIRT,
           "cinderlands": CINDER, "dunes": DUNE, "acropolis": GRASS, "hollow": AUTUMN_GRASS, "tangle": GRASS, "aerie": GRASS,
           "shogunate": GRASS, "metropolis": ASPHALT, "arcanum": GLOAM, "carnival": TURF, "ironpeaks": HEXSTONE,
           "reef": SEABED}


def main():
    import argparse
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("what", nargs="*", help="which wonders, by key (default: all)")
    ap.add_argument("--preview", required=True, help="where to write the pictures")
    args = ap.parse_args()
    os.makedirs(args.preview, exist_ok=True)
    for key, w in WONDERS.items():
        if args.what and key not in args.what:
            continue
        c, r = w["make"](7)
        half = r + 6
        g = c.to_grid(half, GROUNDS[w["zone"]])
        g = [[GROUNDS[w["zone"]] if t is None else t for t in row] for row in g]
        filled = map_audit.fill_tight([row[:] for row in g])
        a = map_audit.Audit(g, [])
        marks = ", ".join(f"{kind} ({x},{y})" for (kind, x, y) in c.marks)
        print(f"{key} ({w['name']}, {w['zone']}): {r} cells round, {filled} cells too tight; {a.line()}; landmarks: {marks}")
        for f in a.problems():
            print(f"  PROBLEM: {f}")
        P.preview(g, os.path.join(args.preview, f"{key}.png"), 6)
        a.picture(os.path.join(args.preview, f"{key}_audit.png"), scale=6)


if __name__ == "__main__":
    main()
