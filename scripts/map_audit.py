#!/usr/bin/env python3
"""Is there room to walk and to fight on every map?

    python3 scripts/map_audit.py                      # every map in worlds/, a line each
    python3 scripts/map_audit.py worlds/the_hive.json # only these
    python3 scripts/map_audit.py --out /tmp/audit     # also a picture of each, the tight ground marked
    python3 scripts/map_audit.py --strict             # exit 1 if any map breaks the rules below

No dependencies; --out needs Pillow.

A player stands on one cell, and one key walks a diagonal of the grid (W is up the screen, which
is (-1, -1) in the world); a diagonal step goes between two open cells only (WorldData.canStep),
and a blocked one slides along whichever side is open (LocalMovement). So a gap one cell wide in
a wall is slid straight past unless the player stops in front of it and holds the two keys that
walk an axis, and a path one cell wide is walked a step at a time. That is what this measures:

  the spine     the cells with open ground all round them (a 3x3 block: ROOM), joined to their
                neighbours on all eight sides. A step between two of them never meets a corner.
  roomy ground  everything within a step of the spine that can be walked to from the middle of
                the map: where a player walks without thinking about the walls.
  tight ground  the rest of the open ground: gaps and paths one or two cells wide, and whatever
                lies behind them. Counted apart: the cells with no 2x2 of open ground round them
                (one wide).
  lanes         the same with a 5x5 block (LANE): what can be reached without going through
                anything narrower than five cells, which is a bridge or a gate wide enough to
                step aside on. The audit lists what is left: a region reached only by something
                narrower is behind a choke. A lone prop (LONE cells of cover or fewer, touching
                no other) is not counted here: a walk goes round either side of a rock, and two
                rocks four cells apart are not a gate.

The rules (`problems`), which generate_maps.py checks before it writes a map and WorldMapsTest
checks for every registered map: no tight ground at all, and no ground off the lanes in a piece
bigger than an alcove (ALCOVE cells: a spawn pod with a door three wide, the corner behind a
rock), so that a long way, a bridge or a room of any size is five wide or has a way in that is.

A zone of the MMO's world (worlds/realm/*.json, scripts/generate_realm.py) has gates, and is held to
three rules more (`gate_problems`), which generate_realm.py checks before it writes the zones and
WorldMapsTest (`ZoneBorders`) for every zone. They are about the zone's own ground (`playable`): its
map goes on past each border it shares with another zone, a strip of that zone to be seen from
this side (its apron), which nobody stands on and nothing flies over, and none of this reads.

  gates         every gate's pad is open ground lying against one edge of the zone's ground, and
                an arrival through it stands on open ground clear of every pad, on the roomy ground
  walked        a walk from the zone's ground leaves it only by a pad: past them, it reaches no
                cell of its edge
  shot          nothing flies from the zone's ground to an edge it shares with a neighbour (one a
                pad lies against) but through a pad: no line of cells a shot flies over (open
                ground, water, lava) joins them, even corner to corner
  paired        (given the zone a gate leads to, beside it) that zone has the gate named, leading
                back to this one, its pad across the line from this one's

And a zone has camps, where its mobs live (`camps`: design/mmo.md, *Mobs*), held to one rule more
(`camp_problems`):

  camps         every camp's disc is on the zone's ground and mostly open (CAMP_OPEN of it), with
                open ground all round its middle and room for each of its mobs to stand with open
                ground all round it; no two overlap; and none has its middle within CAMP_CLEAR
                cells of a spawn point or of where an arrival through a gate stands, so nobody
                comes into the zone, or back from a death, in reach of a mob

And it has its people, who give its quests (`npcs`: design/mmo.md, *Quests*), held to one more
(`npc_problems`):

  npcs          each stands on the zone's ground, on open ground with open ground NPC_ROOM cells all
                round them (walked round, and seen whole), and NPC_CLEAR cells or more from every
                spawn point (nobody comes back from a death standing on one); in its town, within
                NPC_REACH cells of a region's middle (where anyone would look for them), or out in
                its wilds, in no region, saying which of its lands they stand in (`area`, a land its
                camps name); NPC_FROM_CAMPS cells or more from every camp's middle and every spot for
                its chest, so whoever stands talking to one is outside every camp's leash; no two
                within NPC_APART of each other, so whom a player stands by is never in doubt; and
                someone out in its wilds with NPC_CAMPS_NEAR camps or more of the land they stand in
                within NPC_CAMPS_WITHIN cells (all of them, in a land with fewer): their quest is an
                errand of minutes from where they stand, however wide the land

And it has the spots its chest of gold may stand at, one chest at a time (`chests`: design/mmo.md,
*The chest*), held to one more (`chest_problems`):

  chests        each spot's disc (CHEST_ROOM cells round it, where the chest's guards live) is on the
                zone's ground and mostly open (CHEST_OPEN of it), with open ground CHEST_CLEAR cells
                all round the chest itself and room for its guards beyond that (one more than the
                nearest camp has, of its kind); none within CAMP_CLEAR cells of a spawn point or
                a gate's arrival, as no camp is; none within CHEST_FROM_CAMPS of a camp's middle, so
                a fight for the chest is its guards' alone; no two within CHEST_APART of each
                other, so the next chest is somewhere else; and CHESTS_FEWEST of them at the least
                in a zone that has any, so nobody learns where it will be. In a zone with the ground
                for a chest in each of its lands at once (`chest_a_land`: GROUND_A_CHEST of open
                ground for each land its camps name, the server's rule), every such land has
                CHESTS_A_LAND spots or more, a spot's land being the land of the camp nearest it
                (Chest.landOf); and, told by the generator which land each stands in, each stands
                in the land it is counted in

And its town has three buildings with doors into them, a shop, a tavern and a bank, each of which is
a zone of its own (worlds/realm/<town>_<building>.json, scripts/generate_interiors.py), its inside;
a door is a gate (`door`) whose pad lies against no border, so `gate_problems` and `pair_problems`
pass over it but for walking round its pad, and it is held to rules of its own (`door_problems`):

  doors         a town zone's doors are three, named shop, tavern and bank, in that order after its
                gates through its borders, each leading to its inside's door (`<town>_<building>`'s
                DOOR_OUT) and that one back to it; each pad is threshold, 3 along the wall it stands
                before by 2 out from it, that wall the +x or +y face of a building (the faces drawn),
                on the roomy ground (no pad in a nook) and walked onto from the zone's ground; the
                building's sign stands beside it; and an arrival through it stands on open ground
                clear of every pad, on the roomy ground, a few cells (DOOR_ARRIVE) out from it.
                An inside is a room with one door, DOOR_OUT, leading back to its town's door of the
                same name, its pad a doorway of threshold 3 wide against an edge of the map, an
                arrival as a town's; left only by that door (no walk from its floor, and no shot,
                reaches the map's edge but through it); one region, which covers every cell of its
                floor; and INSIDE_SPAWNS spawn points or more, each with open floor all round it and
                INSIDE_SPAWN_CLEAR cells or more from its door. Its people (`_keeper_problems`, not
                `npc_problems`): a shop and a tavern have one each, its keeper (design/mmo.md, *Shops*;
                a tavern's barkeep, *Taverns*), on open floor with a counter or a stall (COUNTERS) the
                cell in front of them, open floor walked to from the room before the counter within
                TALK_CELLS of them, and NPC_CLEAR cells or more from every spawn point; a bank has nobody
  adventures    after its buildings' doors, a zone's wonders' doors into their adventures (design/mmo.md,
                *Adventures*; `adventure_of`): each named for its wonder, leading to its adventure's door
                (`<zone>_<wonder>`'s DOOR_OUT) and that one back to it; its pad 3 by 2 of the gates' rune
                floor (ADVENTURE_PAD) on the roomy ground, walked onto, an arrival a few cells off it. An
                adventure's hall is held as an inside is (one door back, its pad of rune floor, left only
                by it, one region over its floor, its spawn points clear of its door), and has nobody in it

    python3 scripts/map_audit.py --repair worlds/the_hive.json   # rewrite a map drawn by hand

--repair is for the four space arenas, which no script writes: a door one cell wide into a pod
becomes three, and five into a pod too big to be an alcove (`widen_necks`), and whatever is still
tight becomes the cover beside it (`fill_tight`: a dent in a wall is filled in, a strip between a
pod and the deck's edge goes to the edge). The generated maps are made to the rules by
generate_maps.py, which ends on the same `fill_tight`.

**A map's cells are read and written here, and nowhere else** (`cells_of`, `layer_of`; `load` and
`save` for a file): every script that reads a map's file or writes one goes through them, so a map's
cells may be written either of the two ways the game reads (WorldLoader.parseLayer):

  grid      a row a string of tile ids with spaces between: what the map editor saves, and what the
            lobbies' maps, the buildings' insides and the adventures' halls are, being small (two
            and a half bytes a cell)
  packed    every cell row by row from the top, a tile's id a byte, deflated (zlib) and written as
            base64: what a zone of the MMO's world is, about a ninth of a byte a cell. A tile's id
            must fit a byte (`layer_of` refuses one past 255, saying so)

A zone's file also says where its map lies in the world (`origin`: its corner in the generator's own
cells, which never move as zones are added), which is what lines two zones up across the line between
them (`world_origin`, `pair_problems`) now that no file is the whole world.

**A set of a map's cells is rows of bits** (`bits_of`, `Cells`; below, *a map's cells as rows of bits*):
the open ground, the spine, the roomy ground, the lanes, what a walk reaches, each a list of ints, one a
row, and everything that looks at every cell looks at a row at a time (`shrink`, `grow`, `flood`,
`pieces_of`, `rings`). An `Audit`'s sets answer as the sets of (x, y) they stand for (`(x, y) in
audit.roomy`, `len(audit.tight)`), and a piece of ground is still a list of (x, y) (`audit.cut_off`,
`components`). scripts/generate_realm.py asks its own questions of a block the same way.
"""

import argparse
import base64
import glob
import json
import math
import os
import sys
import zlib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Tile.scala: the tiles a player can stand on
WALKABLE = {0, 2, 3, 6, 8, 9, 13, 14, 16, 20, 21, 22, 23, 27, 30, 33, 40, 42, 45, 50, 56,
            74, 75, 76, 77, 78, 79, 80, 81, 82, 83, 84,   # ...the grounds with a little something on them, the fields
            94, 95, 96,                                   # ...a door's step, a building's floors
            106, 107, 108, 110,                           # ...the Hollow's grass, its leaves and heather, its pumpkins
            119, 120,                                     # ...the Aerie's slate and its star paving
            124, 126, 130,                                # ...the Shogunate's petals, its paddies, its red planks
            131,                                          # ...the Metropolis's asphalt
            140, 141, 145,                                # ...the Arcanum's gloam, its glimmer, its pages
            148, 149, 150,                                # ...the Carnival's turf, its sawdust, its boards
            156, 157, 159,                                # ...the Ironpeaks' slag, its needles, its hexstone
            164, 165, 166, 167}                           # ...the Reef's seabed, its coral grit, its weed, its mosaics
# Flat and uncrossable, but a shot flies over it (Tile.stopsProjectiles): water, deep water, lava, the
# Tangle's black water, the Aerie's sea of cloud, the Metropolis's coolant, the Arcanum's aether
POOLS = {1, 7, 10, 115, 118, 138, 142}
# What a shot flies over: everything else stops it
SHOT_THROUGH = WALKABLE | POOLS

ROOM = 3    # open ground this many cells across is roomy: a gap narrower is tight
LANE = 5    # a way between two parts of a map is this wide, or it is a choke
LONE = 2    # cover in a piece this small is a prop to walk round, not the side of a way
ALCOVE = 48 # ground off the lanes in a piece no bigger than this is an alcove, not somewhere cut off


def playable(w):
    """The part of a map the game is played on, (x, y, width, height): all of it, but a zone of the
    MMO's world, whose map shows a strip of the zones beside it past each border (its apron, which
    is nobody's ground: `bounds`, WorldData.play)."""
    b = w.get("bounds")
    return (b["x"], b["y"], b["width"], b["height"]) if b else (0, 0, w["width"], w["height"])


def cells_of(w):
    """A map's cells from its file (`w`: the file as json.load gives it): its rows from the top, each a
    list of tile ids, whichever way its layer is written (`grid` or `packed`: the docstring above). The
    whole map, its apron too; `load` gives the part of it the game is played on."""
    rows = None
    for layer in w["layers"]:
        if layer["type"] == "grid":
            rows = [[int(t) for t in row.split()] for row in layer["data"]]
        elif layer["type"] == "packed":
            width, height = w["width"], w["height"]
            cells = zlib.decompress(base64.b64decode(layer["data"]))
            if len(cells) != width * height:
                raise ValueError(f"a packed layer of {len(cells)} cells in a map of {width} by {height}")
            rows = [list(cells[y * width:(y + 1) * width]) for y in range(height)]
    return rows


def layer_of(rows, packed=False):
    """A map's cells as its file's one layer: a `grid`, or `packed` (a zone of the MMO's world: the
    docstring above). What reads either is `cells_of` here and WorldLoader in the game."""
    if not packed:
        return {"type": "grid", "data": [" ".join(str(t) for t in row) for row in rows]}
    width = len(rows[0])
    for y, row in enumerate(rows):
        if len(row) != width:
            raise ValueError(f"row {y} is {len(row)} cells and the first {width}: a packed layer is every cell of a rectangle")
        if min(row) < 0 or max(row) > 255:
            raise ValueError(f"row {y} has tile {max(row) if max(row) > 255 else min(row)}: a packed layer holds a tile's id "
                             "in a byte, so 0 to 255 (a 257th tile needs a wider cell here and in WorldLoader.readPacked)")
    cells = b"".join(bytes(row) for row in rows)
    return {"type": "packed", "data": base64.b64encode(zlib.compress(cells, 9)).decode("ascii")}


def load(path):
    """A map's cells and spawn points: of the part of it the game is played on (`playable`), in
    that part's own coordinates, which is all the rules here are about."""
    with open(path) as f:
        w = json.load(f)
    rows = cells_of(w)
    x0, y0, bw, bh = playable(w)
    rows = [row[x0:x0 + bw] for row in rows[y0:y0 + bh]]
    spawns = [(p["x"] - x0, p["y"] - y0) for p in w.get("spawnPoints", [])]
    return rows, spawns


def world_origin(path):
    """Where a zone's own ground (`playable`, its block) begins in the cells of the world it is a part
    of, by what its file says of where its map lies (`origin`, its map's corner): what lines up two
    zones' gates across the line between them (`pair_problems`). None for a map that doesn't say."""
    with open(path) as f:
        w = json.load(f)
    at = w.get("origin")
    if not at:
        return None
    x0, y0, _, _ = playable(w)
    return at["x"] + x0, at["y"] + y0


def load_gates(path):
    """A map's gates (a zone of the MMO's world has them; any other map none), in the coordinates
    of the part of it the game is played on, as `load` gives its cells."""
    with open(path) as f:
        w = json.load(f)
    x0, y0, _, _ = playable(w)
    gates = []
    for g in w.get("gates", []):
        g = dict(g, pad=dict(g["pad"], x=g["pad"]["x"] - x0, y=g["pad"]["y"] - y0),
                 arrive=dict(x=g["arrive"]["x"] - x0, y=g["arrive"]["y"] - y0))
        gates.append(g)
    return gates


def load_camps(path):
    """A map's camps (a zone of the MMO's world has them: where its mobs live), in the coordinates of
    the part of it the game is played on, as `load` gives its cells."""
    with open(path) as f:
        w = json.load(f)
    x0, y0, _, _ = playable(w)
    return [dict(c, x=c["x"] - x0, y=c["y"] - y0) for c in w.get("camps", [])]


def load_chests(path):
    """The spots a map's chest of gold may stand at (a zone of the MMO's world has them), in the
    coordinates of the part of it the game is played on, as `load` gives its cells."""
    with open(path) as f:
        w = json.load(f)
    x0, y0, _, _ = playable(w)
    return [dict(c, x=c["x"] - x0, y=c["y"] - y0) for c in w.get("chests", [])]


def load_npcs(path):
    """A map's people (a zone of the MMO's world has its quest givers), in the coordinates of the part
    of it the game is played on, and its regions the same way, as `load` gives its cells."""
    with open(path) as f:
        w = json.load(f)
    x0, y0, _, _ = playable(w)
    return ([dict(n, x=n["x"] - x0, y=n["y"] - y0) for n in w.get("npcs", [])],
            [dict(r, x=r["x"] - x0, y=r["y"] - y0) for r in w.get("regions", [])])


# -- a zone's people -------------------------------------------------------------

NPC_ROOM = 2        # open ground this many cells all round where one of a zone's people stands
NPC_CLEAR = 3       # ...who stands this far from every spawn point, at the least
NPC_REACH = 30      # ...and, in its town, no further than this from the middle of a region
NPC_FROM_CAMPS = 35  # ...and this far from every camp's middle and every spot for its chest: whoever stands within a
                    # talk of them (Quest.TalkCells, 4) is outside every camp's leash (Mob.LeashCells, 30), where no
                    # mob sets upon anyone
NPC_APART = 9       # ...and this far from each other: more than two talks' reach, so whom a player stands by is never in doubt
NPC_CAMPS_NEAR = 4  # ...and, out in the wilds, with this many camps of the land they stand in (all of them, in a land
NPC_CAMPS_WITHIN = 400  # with fewer) within this many cells: their quest is an errand of minutes from where they stand


def camps_in_reach(camps, area, x, y):
    """How many of `camps` of the land `area` lie within NPC_CAMPS_WITHIN cells of (x, y)."""
    return sum(1 for c in camps if c.get("area") == area and math.hypot(x - c["x"], y - c["y"]) <= NPC_CAMPS_WITHIN)


def camps_wanted(camps, area):
    """How many camps of the land `area` someone standing in it is to have within NPC_CAMPS_WITHIN cells."""
    return min(NPC_CAMPS_NEAR, sum(1 for c in camps if c.get("area") == area))


def npc_stands(rows, spawns, x, y):
    """Could one of a zone's people stand on (x, y)? Open ground NPC_ROOM cells all round it, on
    the zone's ground, and NPC_CLEAR from every spawn point."""
    h, w = len(rows), len(rows[0])
    r = NPC_ROOM
    if not (r <= x < w - r and r <= y < h - r):
        return False
    if any(rows[y + oy][x + ox] not in WALKABLE for oy in range(-r, r + 1) for ox in range(-r, r + 1)):
        return False
    return all(math.hypot(x - sx, y - sy) >= NPC_CLEAR for (sx, sy) in spawns)


def npc_problems(rows, spawns, regions, npcs, camps=(), chests=()):
    """A zone's people (the module's docstring: npcs)."""
    out = []
    h, w = len(rows), len(rows[0])
    lands = {c.get("area") for c in camps if c.get("area")}
    for i, n in enumerate(npcs):
        x, y = n["x"], n["y"]
        at = f"{n.get('npc') or 'nobody'} at ({x},{y})"
        if not n.get("npc"):
            out.append(f"{at}: stands there without a name")
        if not (0 <= x < w and 0 <= y < h):
            out.append(f"{at}: off the zone's ground")
            continue
        r = NPC_ROOM
        if not (r <= x < w - r and r <= y < h - r) or \
                any(rows[y + oy][x + ox] not in WALKABLE for oy in range(-r, r + 1) for ox in range(-r, r + 1)):
            out.append(f"{at}: no open ground {r} cells all round them")
        near = [s for s in spawns if math.hypot(x - s[0], y - s[1]) < NPC_CLEAR]
        if near:
            out.append(f"{at}: {math.hypot(x - near[0][0], y - near[0][1]):.0f} cells from the spawn point at {near[0]}")
        if n.get("area") is None:
            if not any(math.hypot(x - g["x"], y - g["y"]) <= min(NPC_REACH, g["radius"]) for g in regions):
                out.append(f"{at}: not within {NPC_REACH} cells of the middle of a region")
        else:
            if any(math.hypot(x - g["x"], y - g["y"]) <= g["radius"] for g in regions):
                out.append(f"{at}: says they stand out in the {n['area']}, and stands in a region")
            if lands and n["area"] not in lands:
                out.append(f"{at}: stands in the {n['area']}, which no camp of the zone's names")
            elif camps_in_reach(camps, n["area"], x, y) < camps_wanted(camps, n["area"]):
                out.append(f"{at}: {camps_in_reach(camps, n['area'], x, y)} camps of the {n['area']} within {NPC_CAMPS_WITHIN} cells, "
                           f"{camps_wanted(camps, n['area'])} wanted")
        for (what, things) in (("camp", camps), ("spot for its chest", chests)):
            for c in things:
                d = math.hypot(x - c["x"], y - c["y"])
                if d < NPC_FROM_CAMPS:
                    out.append(f"{at}: {d:.0f} cells from the {what} at ({c['x']},{c['y']})")
        for o in npcs[:i]:
            if math.hypot(x - o["x"], y - o["y"]) < NPC_APART:
                out.append(f"{at}: within {NPC_APART} cells of {o.get('npc') or 'somebody'} at ({o['x']},{o['y']})")
    return out


# -- a zone's camps --------------------------------------------------------------

CAMP_OPEN = 0.75    # a camp's disc is this much open ground at the least
CAMP_CLEAR = 45     # ...and its middle this far from every spawn point and every gate's arrival: a mob goes after
                    # nobody further from its camp's middle than its leash (Mob.LeashCells, 30)


def camp_cells(camp):
    r = camp["radius"]
    return [(camp["x"] + ox, camp["y"] + oy) for oy in range(-r, r + 1) for ox in range(-r, r + 1) if ox * ox + oy * oy <= r * r]


def camp_homes(rows, camp):
    """The cells of a camp a mob may live on: open ground with open ground all round it."""
    h, w = len(rows), len(rows[0])

    def open_round(x, y):
        return all(0 <= x + ox < w and 0 <= y + oy < h and rows[y + oy][x + ox] in WALKABLE for oy in (-1, 0, 1) for ox in (-1, 0, 1))
    return [(x, y) for (x, y) in camp_cells(camp) if open_round(x, y)]


def camp_problems(rows, spawns, gates, camps):
    """A zone's camps (the module's docstring: camps)."""
    out = []
    h, w = len(rows), len(rows[0])
    keep_off = [(x, y, "a spawn point") for (x, y) in spawns] + \
               [(g["arrive"]["x"], g["arrive"]["y"], f"the {g['name']} gate's arrival") for g in gates]
    for i, camp in enumerate(camps):
        x, y, r = camp["x"], camp["y"], camp["radius"]
        at = f"camp at ({x},{y})"
        if not camp.get("mob") or camp.get("count", 0) < 1 or r < 2:
            out.append(f"{at}: no mob, none of them, or no room (a radius under two)")
            continue
        cells = camp_cells(camp)
        if any(not (0 <= cx < w and 0 <= cy < h) for (cx, cy) in cells):
            out.append(f"{at}: its disc runs off the zone's ground")
            continue
        share = sum(1 for (cx, cy) in cells if rows[cy][cx] in WALKABLE) / float(len(cells))
        if share < CAMP_OPEN:
            out.append(f"{at}: only {100 * share:.0f}% of its disc is open ground")
        homes = camp_homes(rows, camp)
        if (x, y) not in homes:
            out.append(f"{at}: no open ground all round its middle")
        if len(homes) < camp["count"]:
            out.append(f"{at}: room for {len(homes)} of its {camp['count']} mobs")
        for (ox, oy, what) in keep_off:
            if math.hypot(x - ox, y - oy) < CAMP_CLEAR:
                out.append(f"{at}: {math.hypot(x - ox, y - oy):.0f} cells from {what} at ({ox},{oy})")
                break
        for other in camps[:i]:
            if math.hypot(x - other["x"], y - other["y"]) < r + other["radius"]:
                out.append(f"{at}: overlaps the camp at ({other['x']},{other['y']})")
    return out


# -- a zone's chest ---------------------------------------------------------------

CHEST_ROOM = 5          # a chest's guards live within this many cells of it (Chest.GuardCells)
CHEST_CLEAR = 2         # ...none on it or within this of it (Chest.GuardsClearCells), which is open ground all round it
CHEST_OPEN = 0.75       # a spot's disc is this much open ground at the least
CHEST_FROM_CAMPS = 40   # a spot is this far from every camp's middle: a fight within a guard's own reach of the
                        # chest (23 cells: camp_problems' note) is out of the nearest camp's (40 - 23 > 0 left over
                        # is all there is: led toward a camp, a fight for the chest can wake it)
CHEST_APART = 80        # ...and from every other spot
CHESTS_FEWEST = 5       # a zone with any has this many spots at the least
GROUND_A_CHEST = 600000  # a zone with this much open ground for each of its lands has a chest standing in each of them
                        # at once (Chest.GroundAChest: a zone four times as wide as its layout; `chest_a_land`),
CHESTS_A_LAND = 2       # ...and then each land has this many spots at the least (with one, its chest is back where it
                        # was five minutes after it is opened)


def chest_a_land(open_cells, lands):
    """Has a zone the ground for a chest in each of its lands at once: so much open ground for each of the
    lands its camps name (the server's rule, Chests.landsOf, of the lands its spots lie in)?"""
    return lands > 1 and open_cells >= lands * GROUND_A_CHEST


def chest_cells(spot):
    r = CHEST_ROOM
    return [(spot["x"] + ox, spot["y"] + oy) for oy in range(-r, r + 1) for ox in range(-r, r + 1) if ox * ox + oy * oy <= r * r]


def chest_homes(rows, spot):
    """The cells round a chest its guards may live on: open ground with open ground all round it,
    within CHEST_ROOM of the chest and more than CHEST_CLEAR from it (by the longer of the two
    ways), as the game takes them (the server's Mobs.homesOf)."""
    h, w = len(rows), len(rows[0])
    x0, y0 = spot["x"], spot["y"]

    def open_round(x, y):
        return all(0 <= x + ox < w and 0 <= y + oy < h and rows[y + oy][x + ox] in WALKABLE for oy in (-1, 0, 1) for ox in (-1, 0, 1))
    return [(x, y) for (x, y) in chest_cells(spot) if max(abs(x - x0), abs(y - y0)) > CHEST_CLEAR and open_round(x, y)]


def chest_guard_camp(camps, spot):
    """The camp a chest at `spot` takes its guards after: the nearest (the first of two as near), as
    the game picks it (Chest.guardedLike). A zone's lands each have a mob of their own, and a chest
    is guarded by what lives where it stands."""
    best, best_d = None, None
    for camp in camps:
        d = (camp["x"] - spot["x"]) ** 2 + (camp["y"] - spot["y"]) ** 2
        if best is None or d < best_d:
            best, best_d = camp, d
    return best


def chest_guards(camps, spot):
    """How many guard a chest at `spot`: one more than the camp they are like has (Chest.guards);
    none in a zone without camps."""
    like = chest_guard_camp(camps, spot)
    return like.get("count", 0) + 1 if like else 0


def chest_stands(rows, x, y):
    """Could a chest stand on (x, y)? Open ground CHEST_CLEAR cells all round it."""
    h, w = len(rows), len(rows[0])
    r = CHEST_CLEAR
    return r <= x < w - r and r <= y < h - r and \
        all(rows[y + oy][x + ox] in WALKABLE for oy in range(-r, r + 1) for ox in range(-r, r + 1))


def chest_problems(rows, spawns, gates, camps, chests, land_of=None):
    """The spots a zone's chest may stand at (the module's docstring: chests). (Not held off a wonder's door into its
    adventure: it is in its wonder, which keeps its own distance from them, `generate_realm.CHEST_FROM_WONDER`.)
    `land_of`, if given (the generator's: a map doesn't say), is the land a cell of the zone stands in, by its key."""
    out = []
    h, w = len(rows), len(rows[0])
    keep_off = [(x, y, "a spawn point") for (x, y) in spawns] + \
               [(g["arrive"]["x"], g["arrive"]["y"], f"the {g['name']} gate's arrival") for g in gates
                if not (g.get("door") and g["name"] not in BUILDINGS)]
    for i, spot in enumerate(chests):
        x, y = spot["x"], spot["y"]
        at = f"chest spot at ({x},{y})"
        guards = chest_guards(camps, spot)
        cells = chest_cells(spot)
        if any(not (0 <= cx < w and 0 <= cy < h) for (cx, cy) in cells):
            out.append(f"{at}: its disc runs off the zone's ground")
            continue
        share = sum(1 for (cx, cy) in cells if rows[cy][cx] in WALKABLE) / float(len(cells))
        if share < CHEST_OPEN:
            out.append(f"{at}: only {100 * share:.0f}% of its disc is open ground")
        if not chest_stands(rows, x, y):
            out.append(f"{at}: no open ground {CHEST_CLEAR} cells all round it")
        homes = chest_homes(rows, spot)
        if len(homes) < guards:
            out.append(f"{at}: room for {len(homes)} of its {guards} guards")
        for (ox, oy, what) in keep_off:
            if math.hypot(x - ox, y - oy) < CAMP_CLEAR:
                out.append(f"{at}: {math.hypot(x - ox, y - oy):.0f} cells from {what} at ({ox},{oy})")
                break
        for camp in camps:
            if math.hypot(x - camp["x"], y - camp["y"]) < CHEST_FROM_CAMPS:
                out.append(f"{at}: {math.hypot(x - camp['x'], y - camp['y']):.0f} cells from the camp at ({camp['x']},{camp['y']})")
                break
        for other in chests[:i]:
            if math.hypot(x - other["x"], y - other["y"]) < CHEST_APART:
                out.append(f"{at}: {math.hypot(x - other['x'], y - other['y']):.0f} cells from the spot at ({other['x']},{other['y']})")
                break
    if chests and len(chests) < CHESTS_FEWEST:
        out.append(f"only {len(chests)} spots for its chest: {CHESTS_FEWEST} at the least")
    # A zone with the ground for a chest in each land: a spot's land is the land of the camp nearest it
    # (Chest.landOf), every land has spots enough, and each stands in the land it is counted in
    lands = sorted({c["area"] for c in camps if c.get("area")})
    if chests and chest_a_land(sum(count_of(r) for r in bits_of(rows)), len(lands)):
        found = {area: 0 for area in lands}
        for spot in chests:
            area = chest_guard_camp(camps, spot).get("area")
            if area in found:
                found[area] += 1
            if land_of is not None and land_of(spot["x"], spot["y"]) != area:
                out.append(f"chest spot at ({spot['x']},{spot['y']}): it stands in the {land_of(spot['x'], spot['y'])}, and the "
                           f"camp nearest it is the {area}'s: the game would count it that land's")
        for area in lands:
            if found[area] < CHESTS_A_LAND:
                out.append(f"{found[area]} spots for its chest in its {area}: {CHESTS_A_LAND} at the least in each land of a zone "
                           f"with a chest in each")
    return out


# -- a zone's wonders ----------------------------------------------------------

FOOTING = 139        # Tile.Footing: what a landmark stands on
WONDERS_APART = 150  # two of a zone's wonders are this far apart, middle to middle: each is somewhere to walk to
WONDER_FROM_TOWN = 60  # ...and a wonder's edge this far out from its region's rim: out in the wilds


def landmark_index():
    """What cells each kind of landmark stands on and passes over: sprites/landmarks/landmarks.json, which
    scripts/generate_landmarks.py writes."""
    with open(os.path.join(ROOT, "sprites", "landmarks", "landmarks.json")) as f:
        return json.load(f)["landmarks"]


def load_wonders(path):
    """A map's wonders and the landmarks standing in them (a zone of the MMO's world has them), in the
    coordinates of the part of it the game is played on, as `load` gives its cells."""
    with open(path) as f:
        w = json.load(f)
    x0, y0, _, _ = playable(w)
    return ([dict(o, x=o["x"] - x0, y=o["y"] - y0) for o in w.get("wonders", [])],
            [dict(m, x=m["x"] - x0, y=m["y"] - y0) for m in w.get("landmarks", [])])


def wonder_problems(rows, regions, wonders, landmarks, index=None):
    """A zone's wonders and their landmarks (design/mmo.md, *Wonders*): each wonder's disc on the zone's own
    ground, out in its wilds (WONDER_FROM_TOWN past its region's rim) and WONDERS_APART from the next; each
    landmark of a kind the game has art for, in a wonder (or, a curio, out of every one: design/mmo.md,
    *Curios*), every cell it stands on footing (nobody walks through what is drawn there) and every cell it
    passes over open ground (the way under an arch); and no footing but a landmark's."""
    out = []
    if not wonders and not landmarks:
        return out
    index = landmark_index() if index is None else index
    h, w = len(rows), len(rows[0])
    for i, o in enumerate(wonders):
        at = f"the wonder {o['name']} at ({o['x']},{o['y']})"
        r = o["radius"]
        if not (r <= o["x"] < w - r and r <= o["y"] < h - r):
            out.append(f"{at}: its disc runs off the zone's ground")
        for reg in regions:
            d = math.hypot(o["x"] - reg["x"], o["y"] - reg["y"]) - reg["radius"] - r
            if d < WONDER_FROM_TOWN:
                out.append(f"{at}: {d:.0f} cells from {reg['name']}'s rim: {WONDER_FROM_TOWN} at the least")
        for other in wonders[:i]:
            d = math.hypot(o["x"] - other["x"], o["y"] - other["y"])
            if d < WONDERS_APART:
                out.append(f"{at}: {d:.0f} cells from {other['name']}: {WONDERS_APART} at the least")
    stood = set()
    for m in landmarks:
        at = f"the landmark {m['kind']} at ({m['x']},{m['y']})"
        e = index.get(m["kind"])
        if e is None:
            out.append(f"{at}: no landmark of that kind (scripts/generate_landmarks.py)")
            continue
        inside = any(math.hypot(m["x"] - o["x"], m["y"] - o["y"]) <= o["radius"] for o in wonders)
        # a curio (a small thing scattered over the wilds: design/mmo.md, *Curios*) stands anywhere but in one
        if "curio" in e and inside:
            out.append(f"{at}: a curio standing in a wonder")
        elif "curio" not in e and not inside:
            out.append(f"{at}: in no wonder")
        for (dx, dy) in e["cells"]:
            x, y = m["x"] + dx, m["y"] + dy
            stood.add((x, y))
            if not (0 <= x < w and 0 <= y < h) or rows[y][x] != FOOTING:
                out.append(f"{at}: the cell ({x},{y}) it stands on is not footing")
                break
        for (dx, dy) in e.get("under", ()):
            x, y = m["x"] + dx, m["y"] + dy
            if not (0 <= x < w and 0 <= y < h) or rows[y][x] not in WALKABLE:
                out.append(f"{at}: the cell ({x},{y}) it passes over is not open ground")
                break
    bare = sum(row.count(FOOTING) for row in rows) - sum(1 for (x, y) in stood if 0 <= x < w and 0 <= y < h and rows[y][x] == FOOTING)
    if bare:
        out.append(f"{bare} cells of footing with no landmark standing on them")
    return out


# -- a zone's gates and borders ------------------------------------------------

def pad_cells(gate):
    p = gate["pad"]
    return [(x, y) for y in range(p["y"], p["y"] + p["height"]) for x in range(p["x"], p["x"] + p["width"])]


def side_of(gate, w, h):
    """The edge of a w x h map a gate's pad lies against ('west', 'east', 'north', 'south'), or None
    if it lies against none, or two."""
    p = gate["pad"]
    x0, y0, x1, y1 = p["x"], p["y"], p["x"] + p["width"] - 1, p["y"] + p["height"] - 1
    sides = [s for (s, on) in (("west", x0 == 0), ("east", x1 == w - 1), ("north", y0 == 0), ("south", y1 == h - 1)) if on]
    return sides[0] if len(sides) == 1 else None


def _without(bits, w, h, pads):
    """Rows of bits with the pads' cells taken out."""
    for (x, y) in pads:
        if 0 <= x < w and 0 <= y < h:
            bits[y] &= ~(1 << x)
    return bits


def walked(rows, spawns, pads):
    """The ground a walk from the first spawn point on open ground (and on no pad) reaches, past no
    pad: a set of cells (`Cells`), or None if no spawn point is on open ground."""
    h, w = len(rows), len(rows[0])
    start = next(((x, y) for (x, y) in spawns if 0 <= x < w and 0 <= y < h and rows[y][x] in WALKABLE and (x, y) not in pads), None)
    if start is None:
        return None
    ground = _without(bits_of(rows), w, h, pads)
    return Cells(flood(ground, w, {start[1]: 1 << start[0]}, diagonal=False), w)


def walked_onto(seen, gate):
    """Can a gate's pad be stepped onto from the ground `seen` (`walked`)?"""
    return any((x + ox, y + oy) in seen for (x, y) in pad_cells(gate) for (ox, oy) in ((1, 0), (-1, 0), (0, 1), (0, -1)))


def shot_from(rows, seen, pads):
    """Every cell a shot from the ground `seen` flies to: over whatever a shot flies over, corner to
    corner too, past no pad (`Cells`)."""
    h, w = len(rows), len(rows[0])
    flown = _without(bits_of(rows, SHOT_THROUGH), w, h, pads)
    # (the ground it is shot from is shot over, whatever lies on it)
    flown = [f | s for (f, s) in zip(flown, seen.bits)]
    return Cells(flood(flown, w, {y: r for y, r in enumerate(seen.bits) if r}, diagonal=True), w)


def gate_problems(rows, spawns, gates, roomy=None):
    """A zone's gates and the borders between them (the module's docstring: gates, walked, shot).
    `roomy`, if given, is the Audit's roomy ground, which an arrival must stand on. A building's door
    (`door`) lies against no border: its pad is one more to walk round here, and the rest of it is
    `door_problems`'."""
    out = []
    h, w = len(rows), len(rows[0])
    pads, cut, names = set(), set(), set()
    for gate in gates:
        name = gate["name"]
        if name in names:
            out.append(f"two gates named {name}")
        names.add(name)
        cells = pad_cells(gate)
        if not cells or any(not (0 <= x < w and 0 <= y < h) or rows[y][x] not in WALKABLE for (x, y) in cells):
            out.append(f"gate {name}: its pad isn't all open ground on the map")
            continue
        if gate.get("door"):
            pads |= set(cells)
            continue
        side = side_of(gate, w, h)
        if side is None:
            out.append(f"gate {name}: its pad doesn't lie against one edge of the map")
            continue
        cut.add(side)
        pads |= set(cells)
    for gate in gates:
        ax, ay = gate["arrive"]["x"], gate["arrive"]["y"]
        round_it = [(ax + ox, ay + oy) for oy in (-1, 0, 1) for ox in (-1, 0, 1)]
        if any(not (0 <= x < w and 0 <= y < h) or rows[y][x] not in WALKABLE or (x, y) in pads for (x, y) in round_it):
            out.append(f"gate {gate['name']}: an arrival at ({ax},{ay}) has no open ground clear of the pads all round it")
        elif roomy is not None and (ax, ay) not in roomy:
            out.append(f"gate {gate['name']}: an arrival at ({ax},{ay}) stands off the roomy ground")
    if not gates:
        return out
    # Walked: from the zone's ground, past no pad, nowhere on the map's edge
    seen = walked(rows, spawns, pads)
    if seen is None:
        return out + ["no spawn point on open ground to walk from"]
    leaks = seen.on_edge()
    if leaks:
        out.append(f"{len(leaks)} cells of the map's edge are walked to past the pads, e.g. {leaks[:4]}")
    for gate in gates:
        if gate.get("door"):
            continue
        if not walked_onto(seen, gate):
            out.append(f"gate {gate['name']}: its pad can't be walked onto from the zone's ground")
    # Shot: from that ground, over whatever a shot flies over, corner to corner too, past no pad,
    # to no cell of an edge a gate lies against
    shot = shot_from(rows, seen, pads).on_edge(cut)
    if shot:
        out.append(f"{len(shot)} cells of an edge the zone shares with a neighbour can be shot to past the pads, e.g. {shot[:4]}")
    return out


def pair_problems(zone, gates, size, others, origin=(0, 0)):
    """`zone`'s gates against the zones they lead to (`others`: a zone's name -> (its gates, its
    size), or (its gates, its size, where its coordinates begin in the world's)): each leads to a gate
    there that leads back, its pad across the line from this one's (the same rows, or columns, of the
    world, and the other side). `origin` is where `zone`'s coordinates begin in the world's: two zones
    side by side begin together along their line unless one of them has the sea's margin at an end of
    it and the other a border (a zone's west empty, the one below it with a neighbour there)."""
    out = []
    w, h = size
    facing = {"east": "west", "west": "east", "north": "south", "south": "north"}
    for gate in gates:
        if gate.get("door"):
            continue                    # door_problems pairs a building's door with its inside
        there = others.get(gate["to"])
        if there is None:
            out.append(f"gate {gate['name']}: it leads to {gate['to']}, which isn't a zone")
            continue
        theirs, (tw, th) = there[0], there[1]
        # (lined up in the world's cells when both are known, else in their own, as zones always began)
        (ox, oy), (tx, ty) = (origin, there[2]) if len(there) > 2 else ((0, 0), (0, 0))
        pair = next((g for g in theirs if g["name"] == gate["toGate"]), None)
        if pair is None:
            out.append(f"gate {gate['name']}: {gate['to']} has no gate {gate['toGate']}")
            continue
        if pair["to"] != zone or pair["toGate"] != gate["name"]:
            out.append(f"gate {gate['name']}: {gate['to']}'s gate {gate['toGate']} leads to {pair['to']}'s {pair['toGate']}, not back")
            continue
        mine, its = side_of(gate, w, h), side_of(pair, tw, th)
        p, q = gate["pad"], pair["pad"]
        across = (p["y"] + oy, p["height"]) == (q["y"] + ty, q["height"]) if mine in ("east", "west") else \
            (p["x"] + ox, p["width"]) == (q["x"] + tx, q["width"])
        if mine is None or its != facing[mine] or not across:
            out.append(f"gate {gate['name']}: its pad isn't across the line from {gate['to']}'s gate {gate['toGate']}")
    return out


# -- a town's buildings, and their insides ---------------------------------------

BUILDINGS = ("shop", "tavern", "bank")      # WorldRegistry.MmoBuildings: a town's doors, in this order
THRESHOLD = 94                              # a door's step, which is its pad
SIGNS = {"tavern": 97, "shop": 98, "bank": 99}
DOOR_OUT = "door"                           # what an inside's one door is called
DOOR_ARRIVE = 8                             # an arrival through a door stands no further than this from its pad
INSIDE_SPAWNS = 4                           # an inside has this many spawn points at the least...
INSIDE_SPAWN_CLEAR = 4                      # ...each this far from its pad
COUNTERS = (102, 65)                        # what a shop's keeper stands behind: a counter, or a market's stall
TALK_CELLS = 4                              # how near a keeper a player stands to buy (Quest.TalkCells)
# The zones of the world (WorldRegistry.MmoZones), each with its town's buildings and its wonders' adventures
TOWNS = ("tundra", "wildwood", "archipelago", "necropolis", "citadel", "colony", "cinderlands", "dunes", "acropolis",
         "hollow", "tangle", "aerie", "shogunate", "metropolis", "arcanum", "carnival", "ironpeaks", "reef")
ADVENTURE_PAD = 56                          # an adventure's door, at its wonder and in its hall: the gates' rune floor


def adventure_of(zone):
    """The zone and the wonder an adventure is beneath ('necropolis_wyrms_rest' is ('necropolis', 'wyrms_rest'):
    design/mmo.md, *Adventures*), or None for any other zone."""
    town, _, wonder = zone.partition("_")
    return (town, wonder) if town in TOWNS and wonder and wonder not in BUILDINGS else None


def inside_of(zone):
    """The town and the building a zone is the inside of ('citadel_tavern' is ('citadel', 'tavern')),
    or None for any other zone."""
    town, _, building = zone.rpartition("_")
    return (town, building) if town and building in BUILDINGS else None


def door_problems(zone, rows, spawns, gates, regions, roomy=None, others=None, npcs=()):
    """A town zone's doors into its buildings, or a building's inside and its door back out (the
    module's docstring: doors), and an inside's people (a shop's keeper: `npcs`). `roomy` is the Audit's
    roomy ground, which an arrival and a door's pad stand on; `others` (a zone's name -> (its gates, its
    size), as pair_problems takes) the zones the doors lead to, for their pairs: each one not in it is
    passed over."""
    others = others or {}
    inside = inside_of(zone)
    if inside is not None:
        return _inside_problems(zone, inside, rows, spawns, gates, regions, roomy, others, npcs)
    adventure = adventure_of(zone)
    if adventure is not None:
        return _room_problems(zone, rows, spawns, gates, regions, roomy, others, adventure, ADVENTURE_PAD, "its hall")
    out = []
    h, w = len(rows), len(rows[0])
    # A town's doors into its buildings, and after them its wonders' doors into their adventures
    doors = [g for g in gates if g.get("door") and g["name"] in BUILDINGS]
    ways_down = [g for g in gates if g.get("door") and g["name"] not in BUILDINGS]
    names = [g["name"] for g in doors]
    if names != list(BUILDINGS):
        out.append(f"its doors are {names}: a town has {list(BUILDINGS)}, in that order")
    if any(not g.get("door") for g in gates[next((i for i, g in enumerate(gates) if g.get("door")), len(gates)):]):
        out.append("a gate through a border comes after its doors: the doors come last")
    if [g["name"] for g in gates if g.get("door")] != names + [g["name"] for g in ways_down]:
        out.append("a door into an adventure comes before a building's: its buildings' doors come first")
    pads = {c for g in gates for c in pad_cells(g)}
    seen = walked(rows, spawns, pads)
    for g in ways_down:
        out += _adventure_door_problems(zone, rows, g, pads, roomy, seen, others)
    for g in doors:
        name = g["name"]
        at = f"the {name}'s door"
        if g.get("to") != f"{zone}_{name}" or g.get("toGate") != DOOR_OUT:
            out.append(f"{at}: it leads to {g.get('to')}'s {g.get('toGate')}, not {zone}_{name}'s {DOOR_OUT}")
        if g.get("sky"):
            out.append(f"{at}: it names a sky, which no light turns toward through a door")
        cells = pad_cells(g)
        p = g["pad"]
        if sorted((p["width"], p["height"])) != [2, 3]:
            out.append(f"{at}: its pad is {p['width']} by {p['height']}, not 3 along its wall by 2 out from it")
        if not cells or any(not (0 <= x < w and 0 <= y < h) or rows[y][x] != THRESHOLD for (x, y) in cells):
            out.append(f"{at}: its pad isn't all threshold on the zone's ground")
            continue
        # Before a wall that is drawn: the +x or +y face of a building, its back against that face
        back = [(x, p["y"] - 1) for x in range(p["x"], p["x"] + p["width"])] if p["width"] == 3 else \
            [(p["x"] - 1, y) for y in range(p["y"], p["y"] + p["height"])]
        if any(not (0 <= x < w and 0 <= y < h) or rows[y][x] in WALKABLE for (x, y) in back):
            out.append(f"{at}: its pad lies against no wall facing +x or +y, which is where a door is seen")
        if roomy is not None and any(c not in roomy for c in cells):
            out.append(f"{at}: its pad is in a nook, off the roomy ground")
        if seen is not None and not walked_onto(seen, g):
            out.append(f"{at}: its pad can't be walked onto from the zone's ground")
        near = {(x + ox, y + oy) for (x, y) in cells for oy in (-1, 0, 1) for ox in (-1, 0, 1)} - set(cells)
        if not any(0 <= x < w and 0 <= y < h and rows[y][x] == SIGNS.get(name) for (x, y) in near):
            out.append(f"{at}: no sign of a {name} beside it")
        out += _arrival_problems(at, rows, g, pads, roomy)
        out += _door_pair_problems(at, zone, g, others, g.get("to"), DOOR_OUT)
    return out


def _arrival_problems(at, rows, g, pads, roomy):
    """Where someone coming through a door stands: open ground all round, clear of every pad, on the
    roomy ground, a few cells from the door's pad."""
    h, w = len(rows), len(rows[0])
    ax, ay = g["arrive"]["x"], g["arrive"]["y"]
    round_it = [(ax + ox, ay + oy) for oy in (-1, 0, 1) for ox in (-1, 0, 1)]
    if any(not (0 <= x < w and 0 <= y < h) or rows[y][x] not in WALKABLE or (x, y) in pads for (x, y) in round_it):
        return [f"{at}: an arrival at ({ax},{ay}) has no open ground clear of the pads all round it"]
    if roomy is not None and (ax, ay) not in roomy:
        return [f"{at}: an arrival at ({ax},{ay}) stands off the roomy ground"]
    off = min(max(abs(ax - x), abs(ay - y)) for (x, y) in pad_cells(g))
    if off > DOOR_ARRIVE:
        return [f"{at}: an arrival at ({ax},{ay}) stands {off} cells from its pad, more than a few"]
    return []


def _door_pair_problems(at, zone, g, others, there, its):
    """A door against the door it leads to (when `others` has that zone): a door, leading back."""
    if there not in others:
        return []
    pair = next((o for o in others[there][0] if o["name"] == its), None)
    if pair is None or not pair.get("door"):
        return [f"{at}: {there} has no door {its}"]
    if pair.get("to") != zone or pair.get("toGate") != g["name"]:
        return [f"{at}: {there}'s door {its} leads to {pair.get('to')}'s {pair.get('toGate')}, not back"]
    return []


def _adventure_door_problems(zone, rows, g, pads, roomy, seen, others):
    """A wonder's door into its adventure, in its zone (design/mmo.md, *Adventures*): leading to the adventure's door
    out, its pad three by two of the gates' rune floor on the roomy ground and walked onto, an arrival a few cells
    off it, and no sky."""
    out = []
    h, w = len(rows), len(rows[0])
    name = g["name"]
    at = f"the door into the adventure beneath {name}"
    if g.get("to") != f"{zone}_{name}" or g.get("toGate") != DOOR_OUT:
        out.append(f"{at}: it leads to {g.get('to')}'s {g.get('toGate')}, not {zone}_{name}'s {DOOR_OUT}")
    if g.get("sky"):
        out.append(f"{at}: it names a sky, which no light turns toward through a door")
    p = g["pad"]
    cells = pad_cells(g)
    if sorted((p["width"], p["height"])) != [2, 3]:
        out.append(f"{at}: its pad is {p['width']} by {p['height']}, not 3 by 2")
    if not cells or any(not (0 <= x < w and 0 <= y < h) or rows[y][x] != ADVENTURE_PAD for (x, y) in cells):
        return out + [f"{at}: its pad isn't all rune floor on the zone's ground"]
    if roomy is not None and any(c not in roomy for c in cells):
        out.append(f"{at}: its pad is in a nook, off the roomy ground")
    if seen is not None and not walked_onto(seen, g):
        out.append(f"{at}: its pad can't be walked onto from the zone's ground")
    out += _arrival_problems(at, rows, g, pads, roomy)
    out += _door_pair_problems(at, zone, g, others, g.get("to"), DOOR_OUT)
    return out


def _inside_problems(zone, inside, rows, spawns, gates, regions, roomy, others, npcs=()):
    town, building = inside
    seen, out = _room_problems(zone, rows, spawns, gates, regions, roomy, others, inside, THRESHOLD, "its floor",
                               seen_too=True)
    return out + _keeper_problems(building, rows, spawns, seen, npcs, town)


def _room_problems(zone, rows, spawns, gates, regions, roomy, others, back, pad_tile, floor, seen_too=False):
    """A place gone into by a door (a building's inside, `THRESHOLD` its doorway; an adventure's hall, its doorway the
    rune floor): one door, DOOR_OUT, leading back to `back`, (the zone, its door's name there), its pad a doorway 3 wide
    against an edge of the map, an arrival a few cells in; left only by that door; one region over all its floor; its
    spawn points clear of the door. With `seen_too`, the floor walked from a spawn point too."""
    town, building = back
    out = []
    h, w = len(rows), len(rows[0])
    if len(gates) != 1 or not gates[0].get("door") or gates[0]["name"] != DOOR_OUT:
        out.append(f"its gates are {[g['name'] for g in gates]}: it has one, a door called {DOOR_OUT}")
    doors = [g for g in gates if g.get("door")]
    pads = {c for g in gates for c in pad_cells(g)}
    for g in doors:
        at = "its door out"
        if g.get("to") != town or g.get("toGate") != building:
            out.append(f"{at}: it leads to {g.get('to')}'s {g.get('toGate')}, not {town}'s {building}")
        p = g["pad"]
        cells = pad_cells(g)
        if sorted((p["width"], p["height"])) != [1, 3]:
            out.append(f"{at}: its pad is {p['width']} by {p['height']}, not a doorway 3 wide")
        if not cells or any(not (0 <= x < w and 0 <= y < h) or rows[y][x] != pad_tile for (x, y) in cells):
            out.append(f"{at}: its pad isn't all {'threshold' if pad_tile == THRESHOLD else 'rune floor'} on the map")
            continue
        if side_of(g, w, h) is None:
            out.append(f"{at}: its pad doesn't lie against one edge of the map")
        out += _arrival_problems(at, rows, g, pads, roomy)
        out += _door_pair_problems(at, zone, g, others, town, building)
    # It is left only by its door: no walk from its floor, and no shot, reaches the map's edge but there
    seen = walked(rows, spawns, pads)
    if seen is None:
        out.append("no spawn point on open ground to walk from")
        return (None, out) if seen_too else out
    leaks = seen.on_edge()
    if leaks:
        out.append(f"{len(leaks)} cells of the map's edge are walked to past its door, e.g. {leaks[:4]}")
    for g in doors:
        if not walked_onto(seen, g):
            out.append(f"its door out: its pad can't be walked onto from {floor}")
    shot = shot_from(rows, seen, pads).on_edge()
    if shot:
        out.append(f"{len(shot)} cells of the map's edge can be shot to past its door, e.g. {shot[:4]}")
    # Its region is its floor, all of it; its spawn points are spread over it
    if len(regions) != 1:
        out.append(f"{len(regions)} regions: it is one, {floor}")
    else:
        r = regions[0]
        outside = [(x, y) for y in range(h) for x in range(w)
                   if rows[y][x] in WALKABLE and math.hypot(x - r["x"], y - r["y"]) > r["radius"]]
        if outside:
            out.append(f"{len(outside)} cells of its floor are outside its region, e.g. {outside[:4]}")
    if len(spawns) < INSIDE_SPAWNS:
        out.append(f"{len(spawns)} spawn points: an inside has {INSIDE_SPAWNS} at the least")
    for (x, y) in spawns:
        if any(not (0 <= x + ox < w and 0 <= y + oy < h) or rows[y + oy][x + ox] not in WALKABLE or (x + ox, y + oy) in pads
               for oy in (-1, 0, 1) for ox in (-1, 0, 1)):
            out.append(f"spawn ({x},{y}) has no open floor all round it")
        elif pads and min(math.hypot(x - px, y - py) for (px, py) in pads) < INSIDE_SPAWN_CLEAR:
            out.append(f"spawn ({x},{y}) is under {INSIDE_SPAWN_CLEAR} cells from its door")
    return (seen, out) if seen_too else out


KEPT = ("shop", "tavern")                   # the buildings someone keeps (a bank has nobody yet)
# The towns of zones built in two halves whose second half (their sights and their services, their keepers among them) is
# still to come: their shops and taverns stand empty until then (WorldRegistry.MmoZonesAwaitingSights, which
# WorldMapsTest holds the maps to; plans/mmo-bigger-world-8-zones.md). Empty while every town is whole (the Arcanum's was
# here between rows 8a and 8b, 2026-12-12; the Carnival's between rows 9a and 9b, the same day; the Ironpeaks' between rows
# 10a and 10b, 2026-12-13; the Reef's between rows 11a and 11b, the same day: every zone whole since)
AWAITING_SIGHTS = set()


def _keeper_problems(building, rows, spawns, seen, npcs, town=None):
    """An inside's people: a shop and a tavern have one each, its keeper (the shop's, who sells; the tavern's
    barkeep, who pours), standing on open floor behind its counter or bar (the cell in front of them, toward
    the door, a counter or a stall), with open floor walked to from the room before it within a talk of them
    (TALK_CELLS: where a player buys or orders), NPC_CLEAR from every spawn point; a bank has nobody yet
    (design/mmo.md, *Shops*, *Taverns*). Who they are is the game's to say (WorldMapsTest: NpcDef.keeperOf)."""
    want = 1 if building in KEPT and town not in AWAITING_SIGHTS else 0
    if len(npcs) != want:
        return [f"{len(npcs)} people stand in it: a {building} has {want}"]
    out = []
    h, w = len(rows), len(rows[0])
    for n in npcs:
        x, y = n["x"], n["y"]
        at = f"its keeper {n.get('npc') or 'nobody'} at ({x},{y})"
        if not (0 <= x < w and 0 <= y + 1 < h) or rows[y][x] not in WALKABLE:
            out.append(f"{at}: not on open floor")
            continue
        if rows[y + 1][x] not in COUNTERS:
            out.append(f"{at}: no counter in front of them")
        before = [(cx, cy) for cy in range(y + 2, min(h, y + TALK_CELLS + 1)) for cx in range(x - TALK_CELLS, x + TALK_CELLS + 1)
                  if 0 <= cx < w and math.hypot(cx - x, cy - y) <= TALK_CELLS and rows[cy][cx] in WALKABLE
                  and (seen is None or (cx, cy) in seen)]
        if not before:
            out.append(f"{at}: nowhere before the counter within {TALK_CELLS} cells of them to buy from")
        near = [sp for sp in spawns if math.hypot(x - sp[0], y - sp[1]) < NPC_CLEAR]
        if near:
            out.append(f"{at}: {math.hypot(x - near[0][0], y - near[0][1]):.0f} cells from the spawn point at {near[0]}")
    return out


def save(path, rows):
    """Write a map's tiles back (every cell of it: `rows` as `cells_of` gives them), everything else in
    the file as it was, its layer the kind it was."""
    with open(path) as f:
        w = json.load(f)
    if (len(rows[0]), len(rows)) != (w["width"], w["height"]):
        raise ValueError(f"{path} is {w['width']} by {w['height']} and these rows {len(rows[0])} by {len(rows)}")
    for layer in w["layers"]:
        if layer["type"] in ("grid", "packed"):
            layer.update(layer_of(rows, packed=layer["type"] == "packed"))
    with open(path, "w") as f:
        json.dump(w, f, indent=2)
        f.write("\n")


# -- a map's cells as rows of bits -----------------------------------------------
#
# Everything here that looks at every cell of a map does it a row at a time. A set of a map's cells is a
# list of ints, one a row, bit x of row y the cell (x, y): the open ground, the spine, the roomy ground,
# what a walk reaches. The ground a block of open cells stands in is an AND of three rows and of a row
# shifted against itself, what is within a step of it an OR, and a walk a row filled run by run (`flood`),
# each a handful of operations on a whole row at once, where there was a tuple and a set's entry a cell. A
# zone of the MMO's world four times as wide is nine million cells (plans/mmo-bigger-world-4-generator.md):
# by cells its audit held a kilobyte a cell and took two thirds of the generator's time; by rows it is a
# bit a cell and a set, and a twentieth of the time. What they answer is what the walks cell by cell
# answered, on every map there is and on thousands made at random to have faults (2026-12-11).

if hasattr(int, "bit_count"):
    _count = int.bit_count
else:                                       # (Python 3.9, the system's)
    def _count(r):
        return bin(r).count("1")
count_of = _count                           # how many cells a row of bits has

_REV = bytes(int(f"{i:08b}"[::-1], 2) for i in range(256))      # a byte's bits turned end for end
_TABLES = {}


def _table(tiles):
    """What bytes.translate turns a row of tiles' ids into: the digit 1 for each of `tiles`, 0 for any other."""
    key = tiles if isinstance(tiles, frozenset) else frozenset(tiles)
    t = _TABLES.get(key)
    if t is None:
        t = _TABLES[key] = bytes(49 if i in key else 48 for i in range(256))
    return t


def bits_of(rows, tiles=None):
    """A map's rows (each a row of tiles' ids: a list, or bytes) as rows of bits: bit x of row y is set where
    that cell is one of `tiles` (open ground, unless told otherwise)."""
    tiles = WALKABLE if tiles is None else tiles
    table = _table(tiles)
    out = []
    for row in rows:
        try:
            digits = bytes(row).translate(table)
        except (ValueError, TypeError):     # an id past a byte, or a cell that is nothing (None)
            digits = bytes(49 if t in tiles else 48 for t in row)
        out.append(int(digits[::-1], 2))
    return out


def cells_in(r):
    """The x of each cell of a row of bits, the least first."""
    digits = bin(r)[:1:-1]
    x = digits.find("1")
    while x >= 0:
        yield x
        x = digits.find("1", x + 1)


class Cells:
    """A set of a map's cells, kept as rows of bits (`bits`: bit x of row y the cell (x, y)), which answers
    as the set of (x, y) it stands for: `(x, y) in cells`, `len(cells)`, a walk through it (a row at a time
    from the top, each row from the left), whether it has any."""

    __slots__ = ("bits", "w", "h", "_n")

    def __init__(self, bits, w):
        self.bits, self.w, self.h, self._n = bits, w, len(bits), None

    def __contains__(self, p):
        x, y = p
        return 0 <= y < self.h and 0 <= x < self.w and (self.bits[y] >> x) & 1 == 1

    def __len__(self):
        if self._n is None:
            self._n = sum(_count(r) for r in self.bits if r)
        return self._n

    def __bool__(self):
        return any(self.bits)

    def __iter__(self):
        for y, r in enumerate(self.bits):
            if r:
                for x in cells_in(r):
                    yield (x, y)

    def on_edge(self, sides=("west", "east", "north", "south")):
        """Its cells on the map's edge (on those sides of it), sorted."""
        out = set()
        if "north" in sides:
            out.update((x, 0) for x in cells_in(self.bits[0]))
        if "south" in sides:
            out.update((x, self.h - 1) for x in cells_in(self.bits[-1]))
        west, east = "west" in sides, "east" in sides
        if west or east:
            for y, r in enumerate(self.bits):
                if west and r & 1:
                    out.add((0, y))
                if east and (r >> (self.w - 1)) & 1:
                    out.add((self.w - 1, y))
        return sorted(out)

    @staticmethod
    def of(cells):
        """The set of these cells, each an (x, y) on the map (none below nought)."""
        rows = {}
        w = 1
        for (x, y) in cells:
            rows[y] = rows.get(y, 0) | (1 << x)
            if x >= w:
                w = x + 1
        return Cells([rows.get(y, 0) for y in range(max(rows) + 1 if rows else 0)], w)


def shrink(bits, k):
    """The cells with a block of set cells 2k + 1 across round them, all of it on the map: rows of bits."""
    h = len(bits)
    out = [0] * h
    for y in range(k, h - k):
        v = bits[y]
        for j in range(1, k + 1):
            v &= bits[y - j] & bits[y + j]
        if v:
            r = v
            for i in range(1, k + 1):
                r &= (v >> i) & (v << i)
            out[y] = r
    return out


def grow(bits, w, k):
    """Every cell within k of a set cell (by the longer of the two ways), on the map: rows of bits."""
    h = len(bits)
    full = (1 << w) - 1
    out = []
    for y in range(h):
        v = bits[y]
        for j in range(1, k + 1):
            if y >= j:
                v |= bits[y - j]
            if y + j < h:
                v |= bits[y + j]
        if v:
            r = v
            for i in range(1, k + 1):
                r |= (v << i) | (v >> i)
            v = r & full
        out.append(v)
    return out


def _rev(r, nb):
    """A row of bits turned end for end (in a field of nb bytes)."""
    return int.from_bytes(r.to_bytes(nb, "little").translate(_REV), "big")


def _flood(bits, back, nb, seeds, diagonal):
    """What a walk over the set cells reaches from `seeds` ({row: bits}, each of them set cells): {row: bits}.
    `back` is the rows turned end for end (`_rev`). A row is filled a run at a time: adding a run's seeds
    to the run carries through it from the lowest of them to its top, and the same on the row turned round
    fills it from the highest down to its foot."""
    h = len(bits)
    got = {}
    pend = dict(seeds)
    while pend:
        y, s = pend.popitem()
        m = bits[y]
        have = got.get(y, 0)
        s &= m & ~have
        if not s:
            continue
        up = (((m + s) ^ m) | s) & m
        mr, sr = back[y], _rev(s, nb)
        f = up | _rev((((mr + sr) ^ mr) | sr) & mr, nb)
        got[y] = have | f
        if diagonal:
            f |= (f << 1) | (f >> 1)
        if y:
            t = f & bits[y - 1] & ~got.get(y - 1, 0)
            if t:
                pend[y - 1] = pend.get(y - 1, 0) | t
        if y + 1 < h:
            t = f & bits[y + 1] & ~got.get(y + 1, 0)
            if t:
                pend[y + 1] = pend.get(y + 1, 0) | t
    return got


def flood(bits, w, seeds, diagonal=False):
    """What a walk over the set cells reaches from `seeds` ({row: bits}), a step to a side at a time, or
    corner to corner too (`diagonal`): rows of bits."""
    nb = (w + 7) // 8
    got = _flood(bits, [_rev(r, nb) if r else 0 for r in bits], nb, {y: s & bits[y] for y, s in seeds.items()}, diagonal)
    return [got.get(y, 0) for y in range(len(bits))]


def pieces_of(bits, w, diagonal=True, biggest=False):
    """The joined-up pieces of a set of cells, the biggest first: each (how many cells, {row: its bits}). Of
    two as big, the one whose first cell comes first, a row at a time from the top. With `biggest`, the
    biggest alone (a list of one, or none), found without walking every piece where one is most of the set."""
    nb = (w + 7) // 8
    back = [_rev(r, nb) if r else 0 for r in bits]
    left = list(bits)
    rest = sum(_count(r) for r in bits if r) if biggest else 0
    out = []
    best = (0, None)
    for y in range(len(left)):
        while left[y]:
            got = _flood(bits, back, nb, {y: left[y] & -left[y]}, diagonal)
            n = 0
            for yy, b in got.items():
                left[yy] &= ~b
                n += _count(b)
            if biggest:
                rest -= n
                if n > best[0]:
                    best = (n, got)
                if best[0] >= rest:
                    return [best]
            else:
                out.append((n, got))
    if biggest:
        return [best] if best[0] else []
    out.sort(key=lambda p: -p[0])
    return out


def cells_of_piece(got):
    """A piece's cells ({row: bits}, as `pieces_of` gives it) as a list of (x, y)."""
    return [(x, y) for y in sorted(got) for x in cells_in(got[y])]


def components(cells, diagonal=True):
    """The connected pieces of a set of cells (a `Cells`, or any (x, y)s), biggest first: each a list of
    (x, y)."""
    if not isinstance(cells, Cells):
        cells = Cells.of(cells)
    return [cells_of_piece(got) for (_, got) in pieces_of(cells.bits, cells.w, diagonal)]


def rings(bits, w, limit):
    """How many rings out from the nearest set cell each cell of the map is (a walk of eight ways out from
    them, a ring at a time), as far as `limit`, and `limit` for every cell further than that: rows of bytes."""
    if not 0 < limit < 256:
        raise ValueError(f"rings counted to {limit}: a byte a cell holds 1 to 255")
    h = len(bits)
    full = (1 << w) - 1
    ones = bytes(1 if c == 49 else 0 for c in range(256))
    # how many of the first `limit` rings' discs each cell is in, a byte a cell: a cell k rings out is in
    # every disc from the k-th on
    held = [0] * h
    disc = list(bits)
    for k in range(limit):
        if k:
            grown = []
            for y in range(h):
                v = disc[y]
                if y:
                    v |= disc[y - 1]
                if y + 1 < h:
                    v |= disc[y + 1]
                grown.append((v | (v << 1) | (v >> 1)) & full if v else 0)
            disc = grown
        for y in range(h):
            r = disc[y]
            if r:
                held[y] += int.from_bytes(bin(r)[2:].encode().translate(ones), "big")
    far = bytes(limit - c if c <= limit else 0 for c in range(256))
    return [bytearray(n.to_bytes(w, "little").translate(far)) for n in held]


def open_blocks(walk, n):
    """The cells whose n x n block (n odd, the cell in its middle) is all open ground: `walk` the open
    ground as rows of bits (`bits_of`), and so is what is returned."""
    return shrink(walk, n // 2)


def _reach(walk, w, n):
    """What a player keeping n cells of open ground round them can reach: the biggest joined-up piece of
    the n-spine, and every cell within its blocks. Rows of bits, of rows of bits."""
    k = n // 2
    core = [0] * len(walk)
    for (_, got) in pieces_of(shrink(walk, k), w, biggest=True):
        for y, r in got.items():
            core[y] = r
    return grow(core, w, k)


def reach(rows, n):
    """What a player keeping n cells of open ground round them can reach on a map (`rows` of tiles): a
    `Cells`."""
    w = len(rows[0])
    return Cells(_reach(bits_of(rows), w, n), w)


def narrow_cells(rows):
    """The open cells with no ROOM x ROOM block of open ground round them, anywhere on the map."""
    walk = bits_of(rows)
    k = ROOM // 2
    near = grow(shrink(walk, k), len(rows[0]), k)
    return [(x, y) for y, (a, b) in enumerate(zip(walk, near)) if a & ~b for x in cells_in(a & ~b)]


def fill_tight(rows):
    """Open ground too narrow to walk becomes the cover beside it: the gap between two rocks one
    cell apart closes, a dent in a wall fills in, a strip of deck between a pod and the edge goes
    to the edge. Each cell takes the tile most of the blocked cells round it have (the lowest id
    of them on a tie), which is the same choice for a cell and its mirror image, so a symmetric
    map stays one. Repeated until there is none: filling a gap can leave the ground beside it
    narrow. Returns how many cells it filled. It does not join anything up: ground that was
    reached only through a gap is left cut off, for the map's checks to refuse. (Ground never becomes a
    landmark's footing, whatever stands beside it: footing is where a landmark stands and nowhere else,
    `wonder_problems`. A cell with no other cover by it is left as it is, for the checks to refuse.)"""
    filled = 0
    h, w = len(rows), len(rows[0])
    while True:
        narrow = narrow_cells(rows)
        if not narrow:
            return filled
        changes = {}
        for (x, y) in narrow:
            count = {}
            for yy in (y - 1, y, y + 1):
                if 0 <= yy < h:
                    row = rows[yy]
                    for xx in (x - 1, x, x + 1):
                        if 0 <= xx < w and row[xx] not in WALKABLE and row[xx] != FOOTING:
                            count[row[xx]] = count.get(row[xx], 0) + 1
            if count:
                changes[(x, y)] = min(count, key=lambda t: (-count[t], t))
        if not changes:
            return filled
        for (x, y), t in changes.items():
            rows[y][x] = t
        filled += len(changes)


def spine_pieces(rows, n):
    """The n-spine in joined-up pieces, biggest first, and what each reaches: every cell of its
    cells' n x n blocks."""
    k = n // 2
    w = len(rows[0])
    pieces = components(Cells(shrink(bits_of(rows), k), w))
    reaches = []
    for piece in pieces:
        r = set()
        for (x, y) in piece:
            for oy in range(-k, k + 1):
                for ox in range(-k, k + 1):
                    r.add((x + ox, y + oy))
        reaches.append(r)
    return pieces, reaches


def widen_necks(rows, n, least):
    """Where two parts of a map with room in them (n x n of open ground) are joined only by
    something narrower, the cover either side of that neck is opened, a cell each side, until
    they are joined by n: a spawn pod's door one cell wide becomes three, then a big pod's three
    five. Only a part that reaches `least` cells or more is worth a door; a smaller one is left,
    to be filled in or to stay an alcove. Returns how many cells of cover it opened."""
    h, w = len(rows), len(rows[0])
    opened = 0
    for _ in range(8):
        pieces, reaches = spine_pieces(rows, n)
        if len(pieces) < 2:
            break
        owner = {}
        for i, r in enumerate(reaches):
            if i == 0 or len(r) >= least:
                for c in r:
                    owner.setdefault(c, i)
        loose = [(x, y) for y in range(h) for x in range(w)
                 if rows[y][x] in WALKABLE and not any((x, y) in r for r in reaches)]
        # only the walls of the part being joined on are opened: a block that stands in front of
        # a pod's door is not its wall
        walls = {}
        for piece in components([(x, y) for y in range(h) for x in range(w) if rows[y][x] not in WALKABLE]):
            near = set()
            for (x, y) in piece:
                for oy in (-1, 0, 1):
                    for ox in (-1, 0, 1):
                        i = owner.get((x + ox, y + oy))
                        if i:
                            near.add(i)
            for c in piece:
                walls[c] = near
        change = {}
        for group in components(loose):
            touching = set()
            for (x, y) in group:
                for oy in (-1, 0, 1):
                    for ox in (-1, 0, 1):
                        if (x + ox, y + oy) in owner:
                            touching.add(owner[(x + ox, y + oy)])
            if 0 not in touching or len(touching) < 2:
                continue
            tiles = [rows[y][x] for (x, y) in group]
            ground = max(set(tiles), key=lambda t: (tiles.count(t), -t))
            for (x, y) in group:
                for oy in (-1, 0, 1):
                    for ox in (-1, 0, 1):
                        yy, xx = y + oy, x + ox
                        if 0 < yy < h - 1 and 0 < xx < w - 1 and walls.get((xx, yy), set()) & touching:
                            change[(xx, yy)] = ground
        # two parts that touch with nothing loose between them and are still not joined: a
        # squeeze past two corners (a pod's mouth on a diagonal). The corners go.
        for i in range(1, len(reaches)):
            if len(reaches[i]) < least:
                continue
            for (x, y) in sorted(reaches[i]):     # (in an order of its own: the last to open a corner says what ground it is)
                if any(p in reaches[0] for p in ((x, y), (x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1))):
                    for oy in (-1, 0, 1):
                        for ox in (-1, 0, 1):
                            yy, xx = y + oy, x + ox
                            if 0 < yy < h - 1 and 0 < xx < w - 1 and i in walls.get((xx, yy), ()):
                                change[(xx, yy)] = rows[y][x]
        if not change:
            break
        for (x, y), t in change.items():
            rows[y][x] = t
        opened += len(change)
    return opened


def _cover_round(rows, piece, corners):
    """What a piece of ground is to become: the tile most of the cover beside its cells is (a step to a
    side, or corner to corner too; the lowest id of them on a tie), or None with none beside it. A cell
    past the map's edge is nobody's cover, and a landmark's footing is never what ground becomes."""
    h, w = len(rows), len(rows[0])
    steps = ((1, 0), (-1, 0), (0, 1), (0, -1)) + (((1, 1), (1, -1), (-1, 1), (-1, -1)) if corners else ())
    count = {}
    for (x, y) in piece:
        for (ox, oy) in steps:
            xx, yy = x + ox, y + oy
            if 0 <= xx < w and 0 <= yy < h:
                t = rows[yy][xx]
                if t not in WALKABLE and t != FOOTING:
                    count[t] = count.get(t, 0) + 1
    return min(count, key=lambda t: (-count[t], t)) if count else None


def fill_stranded(rows, most):
    """Open ground a walk can't reach from the biggest piece of it, in pieces of `most` cells or
    fewer, becomes the cover round it. Returns how many cells it filled."""
    filled = 0
    for (n, got) in pieces_of(bits_of(rows), len(rows[0]), diagonal=False)[1:]:
        if n > most:
            continue
        piece = cells_of_piece(got)
        t = _cover_round(rows, piece, corners=False)
        if t is None:
            continue
        for (x, y) in piece:
            rows[y][x] = t
        filled += n
    return filled


def fill_side_rooms(rows, most):
    """Ground with room in it that is still not roomy: joined to the rest only past two corners
    (a squeeze on a diagonal, which leaves no cell narrow), or not at all. In pieces of `most`
    cells or fewer it becomes the cover round it. Returns how many cells it filled."""
    w = len(rows[0])
    walk = bits_of(rows)
    apart = [a & ~b for (a, b) in zip(walk, _reach(walk, w, ROOM))]
    filled = 0
    for (n, got) in pieces_of(apart, w, diagonal=False):
        if n > most:
            continue
        piece = cells_of_piece(got)
        t = _cover_round(rows, piece, corners=True)
        if t is None:
            continue
        for (x, y) in piece:
            rows[y][x] = t
        filled += n
    return filled


def repair(rows):
    """Bring a map drawn by hand to the rules: doors widened, then what is still tight filled.
    Returns (cells of cover opened, cells of ground filled)."""
    opened = widen_necks(rows, ROOM, 0)
    filled = fill_tight(rows) + fill_stranded(rows, 16)
    while True:
        more = fill_side_rooms(rows, 16)
        if not more:
            break
        filled += more + fill_tight(rows)
    # a room too big to be an alcove wants a way in five wide
    for _ in range(4):
        a = Audit(rows, [])
        if not a.cut_off:
            break
        more = widen_necks(rows, LANE, ALCOVE // 2)
        if not more:
            break
        opened += more
        filled += fill_tight(rows)
    return opened, filled


def _lone(walk, w):
    """The cells of cover that stand alone: in a piece of LONE cells or fewer, touching no other, corner to
    corner. Rows of bits, of the open ground's."""
    h = len(walk)
    full = (1 << w) - 1
    cover = [~r & full for r in walk]
    if LONE != 2:
        out = [0] * h
        for (n, got) in pieces_of(cover, w):
            if n <= LONE:
                for y, r in got.items():
                    out[y] |= r
        return out
    # by itself (no cover in the eight cells round it), or one of two side by side or corner to corner
    # (each the only cover round the other)
    alone, paired = [0] * h, [0] * h
    for y in range(h):
        c = cover[y]
        if not c:
            continue
        a = cover[y - 1] if y else 0
        b = cover[y + 1] if y + 1 < h else 0
        some = more = 0
        for v in (a << 1, a, a >> 1, c << 1, c >> 1, b << 1, b, b >> 1):
            more |= some & v
            some |= v
        alone[y] = c & ~some
        paired[y] = c & some & ~more
    out = []
    for y in range(h):
        s = paired[y]
        if s:
            a = paired[y - 1] if y else 0
            b = paired[y + 1] if y + 1 < h else 0
            s &= (a << 1) | a | (a >> 1) | (s << 1) | (s >> 1) | (b << 1) | b | (b >> 1)
        out.append(alone[y] | s)
    return out


class Audit:
    """A map held to the rules (the module's docstring): its open ground, the roomy ground, the lanes, and
    what is left over, each a set of cells (`Cells`), and `cut_off`, the pieces of ground behind a choke, each
    a list of (x, y)."""

    def __init__(self, rows, spawns):
        self.rows, self.spawns = rows, spawns
        h, w = len(rows), len(rows[0])
        walk = bits_of(rows)
        self.open = Cells(walk, w)
        roomy = _reach(walk, w, ROOM)
        self.roomy = Cells(roomy, w)
        # the lanes are measured with the lone props taken away
        lanes = _reach([a | b for (a, b) in zip(walk, _lone(walk, w))], w, LANE)
        self.lanes = Cells(lanes, w)
        tight = [a & ~b for (a, b) in zip(walk, roomy)]
        self.tight = Cells(tight, w)
        # one wide: no 2x2 of open ground holds the cell
        one_wide = []
        below = 0
        for y in range(h):
            t = tight[y]
            if t:
                r = walk[y]
                above = (r & (r >> 1) & walk[y + 1] & (walk[y + 1] >> 1)) if y + 1 < h else 0
                if y:
                    below = walk[y - 1] & (walk[y - 1] >> 1) & r & (r >> 1)
                else:
                    below = 0
                t &= ~(above | (above << 1) | below | (below << 1))
            one_wide.append(t)
        self.one_wide = Cells(one_wide, w)
        # ground off the lanes, in pieces: a big piece is somewhere only a choke leads to
        self._off = pieces_of([a & ~b for (a, b) in zip(walk, lanes)], w, diagonal=False)
        self.cut_off = [cells_of_piece(got) for (n, got) in self._off if n > ALCOVE]
        # open ground a walk can't reach from the roomy ground at all
        start = next(({y: r & -r} for y, r in enumerate(roomy) if r), None)
        seen = flood(walk, w, start) if start else [0] * h
        self.stranded = Cells([a & ~b for (a, b) in zip(walk, seen)], w)

    @property
    def off_lanes(self):
        """The ground off the lanes, in pieces, biggest first: each a list of (x, y)."""
        return [cells_of_piece(got) for (_, got) in self._off]

    def problems(self):
        out = []
        if self.tight:
            eg = sorted(self.tight)[:4]
            out.append(f"{len(self.tight)} cells of tight ground (a gap or a path under {ROOM} cells wide), "
                       f"{len(self.one_wide)} of them one cell wide, e.g. {eg}")
        if self.stranded:
            out.append(f"{len(self.stranded)} open cells can't be walked to from the rest, e.g. {sorted(self.stranded)[:4]}")
        if self.cut_off:
            n = sum(len(p) for p in self.cut_off)
            eg = [min(p) for p in self.cut_off[:4]]
            out.append(f"{n} cells in {len(self.cut_off)} places are reached only by a way under {LANE} cells wide, e.g. {eg}")
        return out

    def line(self):
        n = len(self.open)
        off = sum(k for (k, _) in self._off)
        return (f"{n} open, tight {len(self.tight)} ({100.0 * len(self.tight) / n:.2f}%, one wide {len(self.one_wide)}), "
                f"off the {LANE}-lanes {off} ({100.0 * off / n:.1f}%) of which behind a choke "
                f"{sum(len(p) for p in self.cut_off)} in {len(self.cut_off)} places")

    def picture(self, path, scale=5):
        from PIL import Image
        h, w = len(self.rows), len(self.rows[0])
        cut = [0] * h
        for (n, got) in self._off:
            if n > ALCOVE:
                for y, r in got.items():
                    cut[y] |= r
        pools = bits_of(self.rows, POOLS)
        # each cell's colour by the first of these it is: one wide, tight, cut off, off the lanes, open, a
        # pool; and whatever is none of them, cover
        layers = ((self.one_wide.bits, 1), (self.tight.bits, 2), (cut, 3), ([a & ~b for (a, b) in zip(self.open.bits, self.lanes.bits)], 4),
                  (self.open.bits, 5), (pools, 6))
        palette = [(52, 56, 66), (255, 0, 0), (255, 150, 0), (255, 235, 60), (205, 225, 150), (236, 236, 228), (70, 150, 220),
                   (0, 160, 60)]
        cells = bytearray()
        for y in range(h):
            row = bytearray(w)
            taken = 0
            for (bits, colour) in layers:
                for x in cells_in(bits[y] & ~taken):
                    row[x] = colour
                taken |= bits[y]
            cells += row
        for (x, y) in self.spawns:
            cells[y * w + x] = 7
        img = Image.frombytes("P", (w, h), bytes(cells))
        img.putpalette([v for c in palette for v in c])
        img = img.convert("RGB").resize((w * scale, h * scale), Image.NEAREST)
        img.save(path)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("maps", nargs="*", help="map files (default: every map in worlds/)")
    ap.add_argument("--out", help="write a picture of each map here: red one wide, orange tight, "
                                  "yellow cut off from the lanes, pale green off the lanes in nooks")
    ap.add_argument("--strict", action="store_true", help="exit 1 if a map breaks the rules")
    ap.add_argument("--repair", action="store_true",
                    help="rewrite the maps named: doors one wide become three, tight ground becomes cover")
    args = ap.parse_args()
    if args.repair and not args.maps:
        ap.error("--repair rewrites the maps it is given: name them")
    paths = args.maps or sorted(glob.glob(os.path.join(ROOT, "worlds", "*.json")) +
                                glob.glob(os.path.join(ROOT, "worlds", "realm", "*.json")))
    failed = False
    for path in paths:
        rows, spawns = load(path)
        if args.repair:
            with open(path) as f:
                if "bounds" in json.load(f):
                    ap.error(f"{path} is a zone of the MMO's world: scripts/generate_realm.py makes it, to the rules")
            opened, filled = repair(rows)
            save(path, rows)
            print(f"{os.path.basename(path)}: opened {opened} cells of cover beside doors, filled {filled} cells of tight ground")
        a = Audit(rows, spawns)
        gates = load_gates(path)
        camps = load_camps(path)
        npcs, regions = load_npcs(path)
        chests = load_chests(path)
        wonders, landmarks = load_wonders(path)
        print(f"{os.path.basename(path)}: {a.line()}{f', {len(gates)} gates' if gates else ''}"
              f"{f', {len(camps)} camps' if camps else ''}{f', {len(npcs)} npc' if npcs else ''}"
              f"{f', {len(chests)} chest spots' if chests else ''}"
              f"{f', {len(wonders)} wonders of {len(landmarks)} landmarks' if wonders else ''}")
        zone = os.path.basename(path)[:-len(".json")]
        # (an inside's people are its keeper, standing behind a counter: door_problems holds them)
        people = npc_problems(rows, spawns, regions, npcs, camps, chests) if inside_of(zone) is None and adventure_of(zone) is None else []
        problems = a.problems() + camp_problems(rows, spawns, gates, camps) + people + \
            chest_problems(rows, spawns, gates, camps, chests) + wonder_problems(rows, regions, wonders, landmarks)
        if gates:
            # a zone of the MMO's world: its gates, its borders, and its gates' pairs in the zones
            # beside it (each the file of that name in the same folder); and a town's doors into its
            # buildings, or a building's inside and its door out, each paired with the other
            zone = os.path.basename(path)[:-len(".json")]
            if inside_of(zone) is None and adventure_of(zone) is None:
                problems += gate_problems(rows, spawns, gates, a.roomy)
            others = {}
            mine = world_origin(path)
            for gate in gates:
                there = os.path.join(os.path.dirname(path), gate["to"] + ".json")
                if os.path.exists(there):
                    their_rows, _ = load(there)
                    theirs = world_origin(there)
                    others[gate["to"]] = (load_gates(there), (len(their_rows[0]), len(their_rows))) + \
                        ((theirs,) if mine and theirs else ())
            problems += pair_problems(zone, gates, (len(rows[0]), len(rows)), others, mine or (0, 0))
            problems += door_problems(zone, rows, spawns, gates, regions, a.roomy, others, npcs)
        for p in problems:
            print(f"  PROBLEM: {p}")
            failed = True
        if args.out:
            os.makedirs(args.out, exist_ok=True)
            a.picture(os.path.join(args.out, os.path.basename(path).replace(".json", ".png")))
    if failed and args.strict:
        sys.exit(1)


if __name__ == "__main__":
    main()
