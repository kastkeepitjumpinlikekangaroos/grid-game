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
                round them (walked round, and seen whole), in a region and within NPC_REACH cells
                of its middle (where anyone would look for them), and NPC_CLEAR cells or more from
                every spawn point (nobody comes back from a death standing on one); no two on one
                cell

And it has the spots its chest of gold may stand at, one chest at a time (`chests`: design/mmo.md,
*The chest*), held to one more (`chest_problems`):

  chests        each spot's disc (CHEST_ROOM cells round it, where the chest's guards live) is on the
                zone's ground and mostly open (CHEST_OPEN of it), with open ground CHEST_CLEAR cells
                all round the chest itself and room for its guards beyond that (one more of the
                zone's mob than a camp of it has); none within CAMP_CLEAR cells of a spawn point or
                a gate's arrival, as no camp is; none within CHEST_FROM_CAMPS of a camp's middle, so
                a fight for the chest is its guards' alone; no two within CHEST_APART of each
                other, so the next chest is somewhere else; and CHESTS_FEWEST of them at the least
                in a zone that has any, so nobody learns where it will be

    python3 scripts/map_audit.py --repair worlds/the_hive.json   # rewrite a map drawn by hand

--repair is for the four space arenas, which no script writes: a door one cell wide into a pod
becomes three, and five into a pod too big to be an alcove (`widen_necks`), and whatever is still
tight becomes the cover beside it (`fill_tight`: a dent in a wall is filled in, a strip between a
pod and the deck's edge goes to the edge). The generated maps are made to the rules by
generate_maps.py, which ends on the same `fill_tight`.
"""

import argparse
import glob
import json
import math
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Tile.scala: the tiles a player can stand on
WALKABLE = {0, 2, 3, 6, 8, 9, 13, 14, 16, 20, 21, 22, 23, 27, 30, 33, 40, 42, 45, 50, 56,
            74, 75, 76, 77, 78, 79, 80, 81, 82, 83, 84}   # ...the grounds with a little something on them, the fields
# Flat and uncrossable, but a shot flies over it (Tile.stopsProjectiles)
POOLS = {1, 7, 10}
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


def load(path):
    """A map's cells and spawn points: of the part of it the game is played on (`playable`), in
    that part's own coordinates, which is all the rules here are about."""
    with open(path) as f:
        w = json.load(f)
    rows = None
    for layer in w["layers"]:
        if layer["type"] == "grid":
            rows = [[int(t) for t in row.split()] for row in layer["data"]]
    x0, y0, bw, bh = playable(w)
    rows = [row[x0:x0 + bw] for row in rows[y0:y0 + bh]]
    spawns = [(p["x"] - x0, p["y"] - y0) for p in w.get("spawnPoints", [])]
    return rows, spawns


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
    """A map's people (a zone of the MMO's world has its quest giver), in the coordinates of the part
    of it the game is played on, and its regions the same way, as `load` gives its cells."""
    with open(path) as f:
        w = json.load(f)
    x0, y0, _, _ = playable(w)
    return ([dict(n, x=n["x"] - x0, y=n["y"] - y0) for n in w.get("npcs", [])],
            [dict(r, x=r["x"] - x0, y=r["y"] - y0) for r in w.get("regions", [])])


# -- a zone's people -------------------------------------------------------------

NPC_ROOM = 2        # open ground this many cells all round where one of a zone's people stands
NPC_CLEAR = 3       # ...who stands this far from every spawn point, at the least
NPC_REACH = 30      # ...and no further than this from the middle of a region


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


def npc_problems(rows, spawns, regions, npcs):
    """A zone's people (the module's docstring: npcs)."""
    out = []
    h, w = len(rows), len(rows[0])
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
        if not any(math.hypot(x - g["x"], y - g["y"]) <= min(NPC_REACH, g["radius"]) for g in regions):
            out.append(f"{at}: not within {NPC_REACH} cells of the middle of a region")
        if any(o["x"] == x and o["y"] == y for o in npcs[:i]):
            out.append(f"{at}: someone stands there already")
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


def chest_guards(camps):
    """How many guard a zone's chest: one more of its mob than a camp of it has (Chest.guards); none
    in a zone without camps."""
    return camps[0].get("count", 0) + 1 if camps else 0


def chest_stands(rows, x, y):
    """Could a chest stand on (x, y)? Open ground CHEST_CLEAR cells all round it."""
    h, w = len(rows), len(rows[0])
    r = CHEST_CLEAR
    return r <= x < w - r and r <= y < h - r and \
        all(rows[y + oy][x + ox] in WALKABLE for oy in range(-r, r + 1) for ox in range(-r, r + 1))


def chest_problems(rows, spawns, gates, camps, chests):
    """The spots a zone's chest may stand at (the module's docstring: chests)."""
    out = []
    h, w = len(rows), len(rows[0])
    keep_off = [(x, y, "a spawn point") for (x, y) in spawns] + \
               [(g["arrive"]["x"], g["arrive"]["y"], f"the {g['name']} gate's arrival") for g in gates]
    guards = chest_guards(camps)
    for i, spot in enumerate(chests):
        x, y = spot["x"], spot["y"]
        at = f"chest spot at ({x},{y})"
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


def on_side(x, y, side, w, h):
    return {"west": x == 0, "east": x == w - 1, "north": y == 0, "south": y == h - 1}[side]


def gate_problems(rows, spawns, gates, roomy=None):
    """A zone's gates and the borders between them (the module's docstring: gates, walked, shot).
    `roomy`, if given, is the Audit's roomy ground, which an arrival must stand on."""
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
    start = next(((x, y) for (x, y) in spawns if rows[y][x] in WALKABLE and (x, y) not in pads), None)
    if start is None:
        return out + ["no spawn point on open ground to walk from"]
    seen, stack = {start}, [start]
    while stack:
        x, y = stack.pop()
        for p in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if 0 <= p[0] < w and 0 <= p[1] < h and p not in seen and p not in pads and rows[p[1]][p[0]] in WALKABLE:
                seen.add(p)
                stack.append(p)
    leaks = sorted(p for p in seen if p[0] in (0, w - 1) or p[1] in (0, h - 1))
    if leaks:
        out.append(f"{len(leaks)} cells of the map's edge are walked to past the pads, e.g. {leaks[:4]}")
    for gate in gates:
        if not any((x + ox, y + oy) in seen for (x, y) in pad_cells(gate) for (ox, oy) in ((1, 0), (-1, 0), (0, 1), (0, -1))):
            out.append(f"gate {gate['name']}: its pad can't be walked onto from the zone's ground")
    # Shot: from that ground, over whatever a shot flies over, corner to corner too, past no pad,
    # to no cell of an edge a gate lies against
    flown, stack = set(seen), list(seen)
    while stack:
        x, y = stack.pop()
        for oy in (-1, 0, 1):
            for ox in (-1, 0, 1):
                p = (x + ox, y + oy)
                if 0 <= p[0] < w and 0 <= p[1] < h and p not in flown and p not in pads and rows[p[1]][p[0]] in SHOT_THROUGH:
                    flown.add(p)
                    stack.append(p)
    shot = sorted(p for p in flown if any(on_side(p[0], p[1], s, w, h) for s in cut))
    if shot:
        out.append(f"{len(shot)} cells of an edge the zone shares with a neighbour can be shot to past the pads, e.g. {shot[:4]}")
    return out


def pair_problems(zone, gates, size, others):
    """`zone`'s gates against the zones they lead to (`others`: a zone's name -> (its gates, its
    size)): each leads to a gate there that leads back, its pad across the line from this one's
    (the same rows, or columns, and the other side)."""
    out = []
    w, h = size
    facing = {"east": "west", "west": "east", "north": "south", "south": "north"}
    for gate in gates:
        there = others.get(gate["to"])
        if there is None:
            out.append(f"gate {gate['name']}: it leads to {gate['to']}, which isn't a zone")
            continue
        theirs, (tw, th) = there
        pair = next((g for g in theirs if g["name"] == gate["toGate"]), None)
        if pair is None:
            out.append(f"gate {gate['name']}: {gate['to']} has no gate {gate['toGate']}")
            continue
        if pair["to"] != zone or pair["toGate"] != gate["name"]:
            out.append(f"gate {gate['name']}: {gate['to']}'s gate {gate['toGate']} leads to {pair['to']}'s {pair['toGate']}, not back")
            continue
        mine, its = side_of(gate, w, h), side_of(pair, tw, th)
        p, q = gate["pad"], pair["pad"]
        across = (p["y"], p["height"]) == (q["y"], q["height"]) if mine in ("east", "west") else (p["x"], p["width"]) == (q["x"], q["width"])
        if mine is None or its != facing[mine] or not across:
            out.append(f"gate {gate['name']}: its pad isn't across the line from {gate['to']}'s gate {gate['toGate']}")
    return out


def save(path, rows):
    """Write a map's tiles back, everything else in the file as it was."""
    with open(path) as f:
        w = json.load(f)
    for layer in w["layers"]:
        if layer["type"] == "grid":
            layer["data"] = [" ".join(str(t) for t in row) for row in rows]
    with open(path, "w") as f:
        json.dump(w, f, indent=2)
        f.write("\n")


def open_blocks(walk, n):
    """The cells whose n x n block (n odd, the cell in its middle) is all open ground."""
    h, w = len(walk), len(walk[0])
    k = n // 2
    # a summed-area table of the blocked cells
    sat = [[0] * (w + 1) for _ in range(h + 1)]
    for y in range(h):
        row, above, run = sat[y + 1], sat[y], 0
        wy = walk[y]
        for x in range(w):
            run += 0 if wy[x] else 1
            row[x + 1] = above[x + 1] + run
    out = [[False] * w for _ in range(h)]
    for y in range(k, h - k):
        for x in range(k, w - k):
            if walk[y][x]:
                blocked = sat[y + k + 1][x + k + 1] - sat[y - k][x + k + 1] - sat[y + k + 1][x - k] + sat[y - k][x - k]
                out[y][x] = blocked == 0
    return out


def components(cells, diagonal=True):
    """The connected pieces of a set of cells, biggest first."""
    steps = ((1, 0), (-1, 0), (0, 1), (0, -1)) + (((1, 1), (1, -1), (-1, 1), (-1, -1)) if diagonal else ())
    left = set(cells)
    out = []
    while left:
        start = left.pop()
        piece, stack = [start], [start]
        while stack:
            x, y = stack.pop()
            for (ox, oy) in steps:
                p = (x + ox, y + oy)
                if p in left:
                    left.remove(p)
                    piece.append(p)
                    stack.append(p)
        out.append(piece)
    out.sort(key=len, reverse=True)
    return out


def reach(walk, n):
    """What a player keeping n cells of open ground round them can reach: the biggest joined-up
    piece of the n-spine, and every cell within its blocks. Returns (ground, spine pieces)."""
    h, w = len(walk), len(walk[0])
    spine = open_blocks(walk, n)
    pieces = components([(x, y) for y in range(h) for x in range(w) if spine[y][x]])
    ground = set()
    k = n // 2
    if pieces:
        for (x, y) in pieces[0]:
            for oy in range(-k, k + 1):
                for ox in range(-k, k + 1):
                    ground.add((x + ox, y + oy))
    return ground, pieces


def walkable(rows):
    return [[t in WALKABLE for t in row] for row in rows]


def narrow_cells(rows):
    """The open cells with no ROOM x ROOM block of open ground round them, anywhere on the map."""
    walk = walkable(rows)
    h, w = len(rows), len(rows[0])
    spine = open_blocks(walk, ROOM)
    k = ROOM // 2
    near = [[False] * w for _ in range(h)]
    for y in range(k, h - k):
        row = spine[y]
        for x in range(k, w - k):
            if row[x]:
                for yy in range(y - k, y + k + 1):
                    for xx in range(x - k, x + k + 1):
                        near[yy][xx] = True
    return [(x, y) for y in range(h) for x in range(w) if walk[y][x] and not near[y][x]]


def fill_tight(rows):
    """Open ground too narrow to walk becomes the cover beside it: the gap between two rocks one
    cell apart closes, a dent in a wall fills in, a strip of deck between a pod and the edge goes
    to the edge. Each cell takes the tile most of the blocked cells round it have (the lowest id
    of them on a tie), which is the same choice for a cell and its mirror image, so a symmetric
    map stays one. Repeated until there is none: filling a gap can leave the ground beside it
    narrow. Returns how many cells it filled. It does not join anything up: ground that was
    reached only through a gap is left cut off, for the map's checks to refuse."""
    filled = 0
    while True:
        narrow = narrow_cells(rows)
        if not narrow:
            return filled
        changes = {}
        for (x, y) in narrow:
            count = {}
            for oy in (-1, 0, 1):
                for ox in (-1, 0, 1):
                    yy, xx = y + oy, x + ox
                    if 0 <= yy < len(rows) and 0 <= xx < len(rows[0]) and rows[yy][xx] not in WALKABLE:
                        count[rows[yy][xx]] = count.get(rows[yy][xx], 0) + 1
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
    walk = walkable(rows)
    h, w = len(rows), len(rows[0])
    spine = open_blocks(walk, n)
    pieces = components([(x, y) for y in range(h) for x in range(w) if spine[y][x]])
    k = n // 2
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
            for (x, y) in reaches[i]:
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


def fill_stranded(rows, most):
    """Open ground a walk can't reach from the biggest piece of it, in pieces of `most` cells or
    fewer, becomes the cover round it. Returns how many cells it filled."""
    h, w = len(rows), len(rows[0])
    pieces = components([(x, y) for y in range(h) for x in range(w) if rows[y][x] in WALKABLE], diagonal=False)
    filled = 0
    for piece in pieces[1:]:
        if len(piece) > most:
            continue
        count = {}
        for (x, y) in piece:
            for (ox, oy) in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                t = rows[y + oy][x + ox]
                if t not in WALKABLE:
                    count[t] = count.get(t, 0) + 1
        t = min(count, key=lambda t: (-count[t], t))
        for (x, y) in piece:
            rows[y][x] = t
        filled += len(piece)
    return filled


def fill_side_rooms(rows, most):
    """Ground with room in it that is still not roomy: joined to the rest only past two corners
    (a squeeze on a diagonal, which leaves no cell narrow), or not at all. In pieces of `most`
    cells or fewer it becomes the cover round it. Returns how many cells it filled."""
    walk = walkable(rows)
    h, w = len(rows), len(rows[0])
    roomy, _ = reach(walk, ROOM)
    apart = [(x, y) for y in range(h) for x in range(w) if walk[y][x] and (x, y) not in roomy]
    filled = 0
    for piece in components(apart, diagonal=False):
        if len(piece) > most:
            continue
        count = {}
        for (x, y) in piece:
            for oy in (-1, 0, 1):
                for ox in (-1, 0, 1):
                    t = rows[y + oy][x + ox]
                    if t not in WALKABLE:
                        count[t] = count.get(t, 0) + 1
        if not count:
            continue
        t = min(count, key=lambda t: (-count[t], t))
        for (x, y) in piece:
            rows[y][x] = t
        filled += len(piece)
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


class Audit:
    def __init__(self, rows, spawns):
        self.rows, self.spawns = rows, spawns
        h, w = len(rows), len(rows[0])
        self.walk = walk = walkable(rows)
        self.open = {(x, y) for y in range(h) for x in range(w) if walk[y][x]}
        self.roomy, _ = reach(walk, ROOM)
        # the lanes are measured with the lone props taken away
        without = [list(row) for row in walk]
        for piece in components([(x, y) for y in range(h) for x in range(w) if not walk[y][x]]):
            if len(piece) <= LONE:
                for (x, y) in piece:
                    without[y][x] = True
        self.lanes, _ = reach(without, LANE)
        self.tight = self.open - self.roomy
        # one wide: no 2x2 of open ground holds the cell
        def in_square(x, y):
            for (ox, oy) in ((0, 0), (-1, 0), (0, -1), (-1, -1)):
                if all((x + ox + i, y + oy + j) in self.open for i in (0, 1) for j in (0, 1)):
                    return True
            return False
        self.one_wide = {p for p in self.tight if not in_square(*p)}
        # ground off the lanes, in pieces: a big piece is somewhere only a choke leads to
        self.off_lanes = components(self.open - self.lanes, diagonal=False)
        self.cut_off = [p for p in self.off_lanes if len(p) > ALCOVE]
        # open ground a walk can't reach from the roomy ground at all
        seen, stack = set(), []
        if self.roomy & self.open:
            start = min(self.roomy & self.open)
            seen.add(start)
            stack.append(start)
        while stack:
            x, y = stack.pop()
            for p in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if p in self.open and p not in seen:
                    seen.add(p)
                    stack.append(p)
        self.stranded = self.open - seen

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
        off = sum(len(p) for p in self.off_lanes)
        return (f"{n} open, tight {len(self.tight)} ({100.0 * len(self.tight) / n:.2f}%, one wide {len(self.one_wide)}), "
                f"off the {LANE}-lanes {off} ({100.0 * off / n:.1f}%) of which behind a choke "
                f"{sum(len(p) for p in self.cut_off)} in {len(self.cut_off)} places")

    def picture(self, path, scale=5):
        from PIL import Image
        h, w = len(self.rows), len(self.rows[0])
        img = Image.new("RGB", (w, h))
        px = img.load()
        cut = {c for p in self.cut_off for c in p}
        for y in range(h):
            for x in range(w):
                t = self.rows[y][x]
                p = (x, y)
                if p in self.one_wide:
                    c = (255, 0, 0)
                elif p in self.tight:
                    c = (255, 150, 0)
                elif p in cut:
                    c = (255, 235, 60)
                elif p in self.open and p not in self.lanes:
                    c = (205, 225, 150)
                elif p in self.open:
                    c = (236, 236, 228)
                elif t in POOLS:
                    c = (70, 150, 220)
                else:
                    c = (52, 56, 66)
                px[x, y] = c
        for (x, y) in self.spawns:
            px[x, y] = (0, 160, 60)
        img = img.resize((w * scale, h * scale), Image.NEAREST)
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
        print(f"{os.path.basename(path)}: {a.line()}{f', {len(gates)} gates' if gates else ''}"
              f"{f', {len(camps)} camps' if camps else ''}{f', {len(npcs)} npc' if npcs else ''}"
              f"{f', {len(chests)} chest spots' if chests else ''}")
        problems = a.problems() + camp_problems(rows, spawns, gates, camps) + npc_problems(rows, spawns, regions, npcs) + \
            chest_problems(rows, spawns, gates, camps, chests)
        if gates:
            # a zone of the MMO's world: its gates, its borders, and its gates' pairs in the zones
            # beside it (each the file of that name in the same folder)
            problems += gate_problems(rows, spawns, gates, a.roomy)
            others = {}
            for gate in gates:
                there = os.path.join(os.path.dirname(path), gate["to"] + ".json")
                if os.path.exists(there):
                    their_rows, _ = load(there)
                    others[gate["to"]] = (load_gates(there), (len(their_rows[0]), len(their_rows)))
            zone = os.path.basename(path)[:-len(".json")]
            problems += pair_problems(zone, gates, (len(rows[0]), len(rows)), others)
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
