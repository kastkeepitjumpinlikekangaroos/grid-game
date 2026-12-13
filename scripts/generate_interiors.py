#!/usr/bin/env python3
"""Generate the insides of the MMO's buildings: in every zone's town a shop, a tavern and a bank,
each gone into by a door in the town (scripts/generate_realm.py stands the buildings and their
doors) and each a zone of its own (worlds/realm/<town>_<building>.json; design/mmo.md, *Buildings*).

    python3 scripts/generate_interiors.py                    # writes worlds/realm/<town>_<building>.json
    python3 scripts/generate_interiors.py --check            # only checks them, writes nothing
    python3 scripts/generate_interiors.py --preview /tmp/in  # also a picture of each, and its audit's
    python3 scripts/generate_interiors.py --out /tmp/w       # writes them under /tmp/w/realm/ instead

No dependencies; --preview needs Pillow. Deterministic: the same files every run. It takes a second.

An inside is a cutaway room: a floor inside a ring of walls a cell thick, and nothing past them (the
game draws its `indoors` background there). Its one door out is a doorway three wide in its near wall
(the map's last row: the side toward the camera), whose step is its pad (threshold), against the
map's edge: stepping onto it from inside is going out, to the door of the same building in the town
(a gate with `door`, named `door`, leading to the town's door named for the building, which leads
back). Someone coming in stands a few cells inside it (`arrive`); a death inside brings them back to
one of its spawn points, spread over the floor and clear of the door. Its one region is the room,
named for the building as WorldRegistry.mmoZoneTitle names it, and covers every cell of its floor:
the server stands the building's own townsfolk on it, who keep its peace as a town's do.

Each kind is one plan (PLANS, drawn as rows of characters: `LEGEND`), and each town builds its three
of its own walls and floors and lights (THEMES):

  tavern   42 by 30 of floor: a bar counter along the back wall's left third with barrels behind it,
           and behind its middle the tavern's barkeep (`npcs`: KEEPERS, who pours a beer for a little
           gold: design/mmo.md, *Taverns*), a hearth on the back wall between two lights with a rug
           before it, lamps on the back and side walls, tables in five rows either side of the way
           in, barrels in the corners and against the side walls.
  shop     30 by 21: shelves along the back wall (a shelf's goods face the room's +y: SHELF), a
           counter standing free before them (a market's stalls in the Dunes' and the Acropolis's),
           and behind its middle the shop's keeper (`npcs`: KEEPERS, who sells for gold: design/mmo.md,
           *Shops*), a rack of shelves standing free either side of the way in, crates and barrels
           against the side walls and in the corners, display tables.
  bank     36 by 24: a long counter across the room with the vault behind it five deep and
           strongboxes in a row against the back wall, a way six wide round each end of it, three
           pairs of columns either side of a rug down the middle from the doorway to the counter,
           banners and a light on each side wall, statues in the near corners.
  (Each was half as big each way until 2026-11-29: a room a screen across, the owner's "make the inside
  of the shops, taverns and banks bigger overall".)

Held to every map's rules (scripts/map_audit.py: no gap under three, nothing of any size behind a way
under five; so furniture is sparse, every piece touching a wall or other furniture or standing three
clear cells from it), and to an inside's (map_audit.door_problems: its one door, against the map's
edge, paired with its town's, leaving it only by that door, its region over its floor, its spawn
points), before anything is written. Its door's pair in the town is checked against the town's zone
as written (worlds/realm/<town>.json, or under --out if it is there).
"""

import argparse
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import map_audit  # noqa: E402
import realm_places as places  # noqa: E402
from generate_maps import (  # noqa: E402
    SAND, STONE, WALL, COBBLE, PLANKS, CINDER, BASALT, ICE_BLOCK, CRYPT,
    HOUSE, HALL, THATCH, CASTLE, MARBLE, STALL, CRATES, STATUE, BANNER, LAMP, COLUMN, LANTERN,
    BRAZIER, PYLON, URN,
    THRESHOLD, FLOORBOARDS, RUG, TABLE, BARREL, COUNTER, SHELF, HEARTH, STRONGBOX, PREVIEW_COLOURS, GLOWCAP,
    SHOJI, STONE_LANTERN, TOWER_WALL, RUNE_STONE, STAR_PAVING, FESTOON, MOSAIC, SHELL_LAMP)
from map_audit import WALKABLE  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

METAL, ENERGY_FIELD, CIRCUIT = 13, 15, 16

TOWNS = ("tundra", "wildwood", "archipelago", "necropolis", "citadel", "colony", "cinderlands", "dunes", "acropolis",
         "hollow", "tangle", "aerie", "shogunate", "metropolis",     # (the zones added since the nine on the end, as WorldRegistry.MmoAllZones has them)
         "arcanum", "carnival", "ironpeaks", "reef")
BUILDINGS = map_audit.BUILDINGS        # shop, tavern, bank: WorldRegistry.MmoBuildings

# What each building is called: its map's name and its region's (WorldRegistry.mmoZoneTitle, which
# the HUD letters as it is gone into; WorldMapsTest holds the two to each other)
TITLES = {
    "tundra_shop": "The Trapper's Lodge", "tundra_tavern": "The Frosted Mead Hall", "tundra_bank": "The Ice Vault",
    "wildwood_shop": "The Forester's Store", "wildwood_tavern": "The Mossy Stump", "wildwood_bank": "The Oaken Vault",
    "archipelago_shop": "The Chandlery", "archipelago_tavern": "The Salty Gull", "archipelago_bank": "The Harbour Strongroom",
    "necropolis_shop": "The Bone Market", "necropolis_tavern": "The Last Rites", "necropolis_bank": "The Crypt Vault",
    "citadel_shop": "Guildhall Provisions", "citadel_tavern": "The Crown and Tankard", "citadel_bank": "The Citadel Treasury",
    "colony_shop": "The Supply Depot", "colony_tavern": "The Airlock Cantina", "colony_bank": "The Colony Credit Union",
    "cinderlands_shop": "The Forge Goods", "cinderlands_tavern": "The Ember Hearth", "cinderlands_bank": "The Obsidian Vault",
    "dunes_shop": "The Caravan Bazaar", "dunes_tavern": "The Thirsty Camel", "dunes_bank": "The Sandstone Treasury",
    "acropolis_shop": "The Agora Emporium", "acropolis_tavern": "The Laurel Cup", "acropolis_bank": "The Temple Treasury",
    "hollow_shop": "The Curio Cabinet", "hollow_tavern": "The Headless Horseman", "hollow_bank": "The Count's Coffers",
    "tangle_shop": "The Floating Market", "tangle_tavern": "The Croaking Frog", "tangle_bank": "The Sunken Hoard",
    "aerie_shop": "The Fletcher's Loft", "aerie_tavern": "The Thunderhead", "aerie_bank": "The Sky Vault",
    "shogunate_shop": "The Lantern Market", "shogunate_tavern": "The Jade Teahouse", "shogunate_bank": "The Rice Exchange",
    "metropolis_shop": "Byte and Bolt", "metropolis_tavern": "The Neon Noodle", "metropolis_bank": "The Data Vault",
    "arcanum_shop": "The Apothecary", "arcanum_tavern": "The Spilt Inkwell", "arcanum_bank": "The Vault Below",
    "carnival_shop": "The Prize Booth", "carnival_tavern": "The Greasepaint", "carnival_bank": "The Box Office",
    "ironpeaks_shop": "The Ironmonger's", "ironpeaks_tavern": "The Hammer and Horn", "ironpeaks_bank": "The Strongroom",
    "reef_shop": "The Beachcomber's", "reef_tavern": "The Diving Bell", "reef_bank": "The Counting House",
}

BACKGROUND = "indoors"     # what the game draws past an inside's walls (and grades it by)

# Who keeps each town's shop and tavern, by the name the game knows them by (common/model NpcDef: a keeper's
# zone is the inside of the building they keep), standing at `k` in its plan: behind the shop's counter's
# middle, where a player buys standing before the counter, two or three cells from them (design/mmo.md,
# *Shops*); behind the middle of the tavern's bar, where a player orders a drink the same way (*Taverns*). A
# bank has nobody yet. WorldMapsTest holds each building's one person to NpcDef.keeperOf. A town built in two halves
# (WorldRegistry.MmoZonesAwaitingSights: plans/mmo-bigger-world-8-zones.md) has its keepers written with its second: until
# then its shop and its tavern stand empty (the Arcanum's between rows 8a and 8b, 2026-12-12; the Carnival's between 9a
# and 9b, the same day; the Ironpeaks' between 10a and 10b, 2026-12-13; the Reef's between 11a and 11b, the same day).
KEEPERS = {
    "shop": {
        "tundra": "grizzle", "wildwood": "burdock", "archipelago": "finn", "necropolis": "rattles",
        "citadel": "flint", "colony": "nanette", "cinderlands": "kiln", "dunes": "selket", "acropolis": "stheno",
        "hollow": "ebenezer", "tangle": "anansi", "aerie": "kestrel", "shogunate": "mujina", "metropolis": "patch",
        "arcanum": "mortar", "carnival": "motley", "ironpeaks": "torvald", "reef": "flotsam",
    },
    "tavern": {
        "tundra": "ulfa", "wildwood": "burl", "archipelago": "barnacle", "necropolis": "grimsby",
        "citadel": "garrick", "colony": "zed", "cinderlands": "cinder", "dunes": "zahra", "acropolis": "brontes",
        "hollow": "hal", "tangle": "glimmer", "aerie": "hoarfrost", "shogunate": "kage", "metropolis": "lumen",
        "arcanum": "wort", "carnival": "fiametta", "ironpeaks": "haldor", "reef": "bettany",
    },
}

# A plan's characters. Walls, floor and the light are the town's (THEMES); the rest is the same
# everywhere. `a`, `s` and `k` are floor: where someone coming in stands, the spawn points, and where the
# building's keeper stands (a shop's behind its counter, a tavern's behind its bar: KEEPERS); `A` is where
# someone coming in stands on a rug (the bank's runner, which an `a` left a hole in).
LEGEND = {
    "#": "wall", ".": "floor", "a": "floor", "A": RUG, "s": "floor", "k": "floor", "~": RUG, "D": THRESHOLD,
    "C": COUNTER, "B": BARREL, "T": TABLE, "S": SHELF, "H": HEARTH, "X": STRONGBOX, "K": CRATES,
    "O": COLUMN, "U": STATUE, "N": "banner", "L": "light",
}

# The plans, the map's rows top (the back wall) to bottom (the near wall, its doorway). A counter
# is a row along x (COUNTER's art runs that way, as a stall's does); a shelf and the hearth have
# their backs to the low-y side of their cell, so they stand against the back wall or free with nothing
# behind them the camera sees (the shop's racks); whatever stands free stands three clear cells from
# anything else, and anything bigger than a table or a column leaves ways five wide round it or shuts off
# no more than an alcove (the strip behind the tavern's bar, three deep; the bank's vault is five deep, a
# way of its own, its counter too long for less).
PLANS = {
    "tavern": [
        "############################################",
        "#BBBBBBBBBBBBB...L.........LHL........L...B#",
        "#........................~~~~~~~...........#",
        "#........................~~~~~~~...........#",
        "#......k.................~~~~~~~...........#",
        "#CCCCCCCCCCCCC...........~~~~~~~...........#",
        "#..........................................#",
        "#...s................s..............s......#",
        "#..........................................#",
        "#L........................................L#",
        "#...T...T...T...T.........T...T...T...T....#",
        "#..........................................#",
        "#..........................................#",
        "#..........................................#",
        "#B....T...T...T.............T...T...T.....B#",
        "#B........................................B#",
        "#....................s.....................#",
        "#..........................................#",
        "#...T...T...T...T.........T...T...T...T....#",
        "#..........................................#",
        "#..s....................................s..#",
        "#..........................................#",
        "#B....T...T...T.............T...T...T.....B#",
        "#..........................................#",
        "#..........................................#",
        "#..........................................#",
        "#...T...T...T...T.........T...T...T...T....#",
        "#....................a.....................#",
        "#..........................................#",
        "#.......s.........................s........#",
        "#B........................................B#",
        "####################DDD#####################",
    ],
    "shop": [
        "################################",
        "#SSSSSSSSSSSSSSSSSSSSSSSSSSSKKK#",
        "#.............................B#",
        "#.............................B#",
        "#...s..........................#",
        "#..............k..........s....#",
        "#..........CCCCCCCCC...........#",
        "#K.............................#",
        "#K............................B#",
        "#B...s...................s....B#",
        "#..............T...............#",
        "#..............................#",
        "#...SSSSSS...........SSSSSS....#",
        "#..............................#",
        "#..............................#",
        "#..s........................s..#",
        "#.....T.................T......#",
        "#..............................#",
        "#..............a...............#",
        "#........s............s........#",
        "#K............................B#",
        "#KB..........................BK#",
        "##############DDD###############",
    ],
    "bank": [
        "######################################",
        "#....NLXXXXXXXXXXXXXXXXXXXXXXXXLN....#",
        "#....................................#",
        "#..s..............................s..#",
        "#....................................#",
        "#....................................#",
        "#....................................#",
        "#......CCCCCCCCCCCCCCCCCCCCCCCC......#",
        "#...............~~~~~................#",
        "#...............~~~~~................#",
        "#...............~~~~~................#",
        "#N.........O....~~~~~....O..........N#",
        "#...............~~~~~................#",
        "#......s........~~~~~........s.......#",
        "#...............~~~~~................#",
        "#L..............~~~~~...............L#",
        "#..........O....~~~~~....O...........#",
        "#...............~~~~~................#",
        "#......s........~~~~~........s.......#",
        "#N..............~~~~~...............N#",
        "#...............~~~~~................#",
        "#...s......O....~~A~~....O......s....#",
        "#...............~~~~~................#",
        "#...............~~~~~................#",
        "#U..............~~~~~...............U#",
        "#################DDD##################",
    ],
}

# Each town's: the walls and floor of each of its three, its light (lit by the game), and anything
# of a plan it has of its own instead (a market's stalls for a counter)
THEMES = {
    "citadel":     dict(wall=dict(tavern=HOUSE, shop=HALL, bank=CASTLE),
                        floor=dict(tavern=FLOORBOARDS, shop=FLOORBOARDS, bank=STONE), light=LAMP),
    "acropolis":   dict(wall=dict(tavern=MARBLE, shop=MARBLE, bank=MARBLE),
                        floor=dict(tavern=STONE, shop=STONE, bank=STONE), light=BRAZIER, banner=URN,
                        instead=dict(shop={COUNTER: STALL})),
    "wildwood":    dict(wall=dict(tavern=THATCH, shop=THATCH, bank=HOUSE),
                        floor=dict(tavern=FLOORBOARDS, shop=FLOORBOARDS, bank=FLOORBOARDS), light=LAMP),
    "tundra":      dict(wall=dict(tavern=HOUSE, shop=HOUSE, bank=ICE_BLOCK),
                        floor=dict(tavern=FLOORBOARDS, shop=FLOORBOARDS, bank=STONE), light=LAMP),
    "archipelago": dict(wall=dict(tavern=THATCH, shop=THATCH, bank=HALL),
                        floor=dict(tavern=PLANKS, shop=PLANKS, bank=STONE), light=LAMP),
    "necropolis":  dict(wall=dict(tavern=CRYPT, shop=CRYPT, bank=CASTLE),
                        floor=dict(tavern=FLOORBOARDS, shop=COBBLE, bank=STONE), light=LANTERN),
    "colony":      dict(wall=dict(tavern=HALL, shop=HALL, bank=ENERGY_FIELD),
                        floor=dict(tavern=METAL, shop=METAL, bank=METAL), light=PYLON),
    "cinderlands": dict(wall=dict(tavern=BASALT, shop=BASALT, bank=BASALT),
                        floor=dict(tavern=FLOORBOARDS, shop=CINDER, bank=STONE), light=BRAZIER),
    "dunes":       dict(wall=dict(tavern=WALL, shop=WALL, bank=WALL),
                        floor=dict(tavern=SAND, shop=STONE, bank=STONE), light=BRAZIER, banner=URN,
                        instead=dict(shop={COUNTER: STALL})),
    "hollow":      dict(wall=dict(tavern=HOUSE, shop=HOUSE, bank=CASTLE),
                        floor=dict(tavern=FLOORBOARDS, shop=FLOORBOARDS, bank=STONE), light=LANTERN),
    "tangle":      dict(wall=dict(tavern=THATCH, shop=THATCH, bank=HALL),
                        floor=dict(tavern=PLANKS, shop=PLANKS, bank=STONE), light=GLOWCAP),
    "aerie":       dict(wall=dict(tavern=HALL, shop=HOUSE, bank=MARBLE),
                        floor=dict(tavern=FLOORBOARDS, shop=FLOORBOARDS, bank=STONE), light=LAMP),
    "shogunate":   dict(wall=dict(tavern=SHOJI, shop=SHOJI, bank=HALL),
                        floor=dict(tavern=FLOORBOARDS, shop=FLOORBOARDS, bank=STONE), light=STONE_LANTERN),
    # (the Metropolis's bank walled in a force field, as the Colony's is, on the deck's plate)
    "metropolis":  dict(wall=dict(tavern=TOWER_WALL, shop=TOWER_WALL, bank=ENERGY_FIELD),
                        floor=dict(tavern=METAL, shop=METAL, bank=CIRCUIT), light=PYLON),
    # (the Arcanum's: pale stone, the bank under the tower with no top marble on midnight star paving, rune stones lit)
    "arcanum":     dict(wall=dict(tavern=HALL, shop=HALL, bank=MARBLE),
                        floor=dict(tavern=FLOORBOARDS, shop=STONE, bank=STAR_PAVING), light=RUNE_STONE),
    # (the Carnival's: the cook tent and the prize booth timber on boards, the box office stone, festoons for lamps)
    "carnival":    dict(wall=dict(tavern=HOUSE, shop=HOUSE, bank=HALL),
                        floor=dict(tavern=FLOORBOARDS, shop=FLOORBOARDS, bank=STONE), light=FESTOON),
    # (the Ironpeaks': the mead hall timber on boards, the ironmonger's and the foundry's strongroom dressed stone on
    # flagstones, braziers for lamps)
    "ironpeaks":   dict(wall=dict(tavern=HOUSE, shop=HALL, bank=HALL),
                        floor=dict(tavern=FLOORBOARDS, shop=STONE, bank=STONE), light=BRAZIER),
    # (the Reef's: the diving bell's stone round on boards, the beachcomber's timber on boards, the counting house the old
    # city's marble on its mosaics, shell lamps)
    "reef":        dict(wall=dict(tavern=HALL, shop=HOUSE, bank=MARBLE),
                        floor=dict(tavern=FLOORBOARDS, shop=FLOORBOARDS, bank=MOSAIC), light=SHELL_LAMP),
}

def interior(town, building):
    """One inside: its map, as the file has it."""
    zone = f"{town}_{building}"
    theme = THEMES[town]
    plan = PLANS[building]
    h, w = len(plan), len(plan[0])
    assert all(len(row) == w for row in plan), f"{building}'s plan isn't square"
    instead = theme.get("instead", {}).get(building, {})
    rows, spawns, arrive, pad, keeper = [], [], None, [], None
    for y, line in enumerate(plan):
        row = []
        for x, ch in enumerate(line):
            what = LEGEND[ch]
            t = {"wall": theme["wall"][building], "floor": theme["floor"][building], "light": theme["light"],
                 "banner": theme.get("banner", BANNER)}.get(what, what)
            row.append(instead.get(t, t))
            if ch == "s":
                spawns.append((x, y))
            elif ch in "aA":
                arrive = (x, y)
            elif ch == "k":
                keeper = (x, y)
            elif ch == "D":
                pad.append((x, y))
        rows.append(row)
    # The room's region: its middle, and far enough out to take in every cell of its floor
    floor = [(x, y) for y in range(h) for x in range(w) if rows[y][x] in WALKABLE]
    cx, cy = (w - 1) // 2, (h - 1) // 2
    radius = int(math.ceil(max(math.hypot(x - cx, y - cy) for (x, y) in floor)))
    px, py = min(x for (x, _) in pad), min(y for (_, y) in pad)
    title = TITLES[zone]
    made = {
        "name": title,
        "background": BACKGROUND,
        "width": w,
        "height": h,
        "layers": [map_audit.layer_of(rows)],
        "spawnPoints": [{"x": x, "y": y} for (x, y) in spawns],
        "regions": [{"name": title, "background": BACKGROUND, "x": cx, "y": cy, "radius": radius}],
        "gates": [{"name": map_audit.DOOR_OUT, "to": town, "toGate": building, "door": True,
                   "pad": {"x": px, "y": py, "width": max(x for (x, _) in pad) - px + 1, "height": max(y for (_, y) in pad) - py + 1},
                   "arrive": {"x": arrive[0], "y": arrive[1]}}],
    }
    if keeper is not None and town in KEEPERS.get(building, {}):
        made["npcs"] = [{"npc": KEEPERS[building][town], "x": keeper[0], "y": keeper[1]}]
    return made


def all_interiors():
    """Every town's three, by zone, in WorldRegistry.MmoInteriors' order."""
    return {f"{town}_{b}": interior(town, b) for town in TOWNS for b in BUILDINGS}


def grid_of(m):
    """A map's cells, of one made here or a zone's file read (map_audit.cells_of: a zone's are packed)."""
    return map_audit.cells_of(m)


def problems_of(zone, m, towns):
    """An inside's faults: the maps' rules, and an inside's (map_audit.door_problems), its door
    paired with its town's (`towns`: a zone's name -> (its gates, its size), for those there are)."""
    rows = grid_of(m)
    spawns = [(p["x"], p["y"]) for p in m["spawnPoints"]]
    audit = map_audit.Audit(rows, spawns)
    out = audit.problems()
    out += map_audit.door_problems(zone, rows, spawns, m["gates"], m["regions"], audit.roomy, towns, m.get("npcs", []))
    if m["name"] != TITLES[zone] or [r["name"] for r in m["regions"]] != [TITLES[zone]]:
        out.append(f"its map and its region aren't both called {TITLES[zone]}")
    return [f"{zone}: {p}" for p in out], audit


def towns_written(out_dir):
    """The town zones' gates as written (under `out_dir`'s realm/ if a town is there, else worlds/realm/),
    for an inside's door to be paired with its town's."""
    towns = {}
    for town in TOWNS:
        for base in ([os.path.join(out_dir, "realm")] if out_dir else []) + [os.path.join(ROOT, "worlds", "realm")]:
            path = os.path.join(base, f"{town}.json")
            if os.path.exists(path):
                rows, _ = map_audit.load(path)
                towns[town] = (map_audit.load_gates(path), (len(rows[0]), len(rows)))
                break
    return towns


def furniture_of(m):
    """How many of each thing stand in it, for the line it is reported in."""
    count = {}
    for row in grid_of(m):
        for t in row:
            count[t] = count.get(t, 0) + 1
    return count


EXTRA_COLOURS = dict(places.BUILDING_COLOURS)
EXTRA_COLOURS.update({METAL: (178, 192, 208), ENERGY_FIELD: (178, 116, 240), CIRCUIT: (36, 114, 110)})


def preview(m, path, scale=14):
    """A picture of an inside, `scale` pixels a cell, each tile its colour; spawn points black, where an
    arrival stands cyan, its keeper (a shop's) a gold square, the region's edge drawn round it."""
    from PIL import Image, ImageDraw
    colours = dict(PREVIEW_COLOURS)
    colours.update(EXTRA_COLOURS)
    rows = grid_of(m)
    h, w = len(rows), len(rows[0])
    pad = 2 * scale
    img = Image.new("RGB", (w * scale + 2 * pad, h * scale + 2 * pad), (22, 18, 26))
    d = ImageDraw.Draw(img)
    for y in range(h):
        for x in range(w):
            c = colours.get(rows[y][x], (255, 0, 255))
            d.rectangle([pad + x * scale, pad + y * scale, pad + (x + 1) * scale - 1, pad + (y + 1) * scale - 1], fill=c)
    r = m["regions"][0]
    rx, ry, rr = pad + (r["x"] + 0.5) * scale, pad + (r["y"] + 0.5) * scale, r["radius"] * scale
    d.ellipse([rx - rr, ry - rr, rx + rr, ry + rr], outline=(120, 200, 120))
    for p in m["spawnPoints"]:
        cx, cy = pad + (p["x"] + 0.5) * scale, pad + (p["y"] + 0.5) * scale
        d.ellipse([cx - scale / 3, cy - scale / 3, cx + scale / 3, cy + scale / 3], fill=(0, 0, 0))
    a = m["gates"][0]["arrive"]
    cx, cy = pad + (a["x"] + 0.5) * scale, pad + (a["y"] + 0.5) * scale
    d.ellipse([cx - scale / 3, cy - scale / 3, cx + scale / 3, cy + scale / 3], fill=(0, 230, 255))
    for n in m.get("npcs", []):
        cx, cy = pad + (n["x"] + 0.5) * scale, pad + (n["y"] + 0.5) * scale
        d.rectangle([cx - scale / 3, cy - scale / 3, cx + scale / 3, cy + scale / 3], fill=(255, 200, 60))
    img.save(path)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", action="store_true", help="check the insides, write nothing")
    ap.add_argument("--preview", help="also write a picture of each inside, and of its audit, here")
    ap.add_argument("--out", help="where to write them (realm/ in it): worlds/ by default")
    args = ap.parse_args()
    towns = towns_written(args.out)
    problems = []
    made = all_interiors()
    for zone, m in made.items():
        found, audit = problems_of(zone, m, towns)
        problems += found
        n = furniture_of(m)
        print(f"realm/{zone}.json: {m['name']}, {m['width']}x{m['height']}, {audit.line()}, {len(m['spawnPoints'])} spawns, "
              f"region r {m['regions'][0]['radius']}, {sum(v for t, v in n.items() if t not in WALKABLE)} cells of walls and furniture")
        if args.preview:
            os.makedirs(args.preview, exist_ok=True)
            preview(m, os.path.join(args.preview, f"{zone}.png"))
            audit.picture(os.path.join(args.preview, f"{zone}_audit.png"), scale=10)
    missing = [t for t in TOWNS if t not in towns]
    if missing:
        print(f"  note: no zone written for {', '.join(missing)}: their doors' pairs are not checked")
    for p in problems:
        print(f"  PROBLEM: {p}")
    if problems:
        sys.exit(1)
    if not args.check:
        out = os.path.join(args.out or os.path.join(ROOT, "worlds"), "realm")
        os.makedirs(out, exist_ok=True)
        for zone, m in made.items():
            path = os.path.join(out, f"{zone}.json")
            with open(path, "w") as f:
                json.dump(m, f, indent=2)
                f.write("\n")
        print(f"wrote {len(made)} insides to {out}")


if __name__ == "__main__":
    main()
