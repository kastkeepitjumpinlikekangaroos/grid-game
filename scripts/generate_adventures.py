#!/usr/bin/env python3
"""Generate the MMO's adventures' halls: beneath each zone's two wonders a place of its own, gone into by a door
at the wonder (scripts/generate_realm.py lays it: `Block.place_adventure_doors`), each a zone of its own
(worlds/realm/<zone>_<wonder>.json; design/mmo.md, *Adventures*).

    python3 scripts/generate_adventures.py                    # writes worlds/realm/<zone>_<wonder>.json
    python3 scripts/generate_adventures.py --check            # only checks them, writes nothing
    python3 scripts/generate_adventures.py --preview /tmp/adv # also a picture of each, and its audit's
    python3 scripts/generate_adventures.py --out /tmp/w       # reads the zones from, and writes under, /tmp/w/realm/

No dependencies; --preview needs Pillow. Deterministic: the same files every run. Run it after generate_realm.py,
whose zones it reads (each wonder's name and its door, and the mobs living round it).

For now every adventure is the same plan (the scaffolding the owner asked for, 2026-12-08: "a long hall where tons
of mobs spawn and slowly approach the player"), in its zone's stone (generate_interiors' THEMES: the walls, floor
and light of its town's bank). A hall is a cut-away room as a building's inside is, nothing past its walls (the
game draws its `indoors` background there): HALL_W cells of floor across and HALL_L along, running up the screen
from its door (the map's last row, toward the camera, a doorway three wide of the gates' rune floor, as the
wonder's door is, against the map's edge); pairs of pillars standing free down it every PILLARS cells, lights
along its side walls. Whoever comes in stands a few cells inside the door (`a`); a death brings them back to one
of its spawn points near the door (`s`). Its one region is the hall, named as WorldRegistry.mmoZoneTitle names
the adventure ("Beneath the Wyrm's Rest"). The waves come from its far end (`waves`: the rectangle WAVE_ROWS deep
across it, and the mobs, by name, a wave of one kind at a time in turn): the mob of the land the wonder stands in
first (its nearest camp's), then the zone's others, nearest camp first.

Held to every map's rules (scripts/map_audit.py) and to a hall's (map_audit.door_problems: one door, against the
map's edge, paired with its wonder's door in the zone as written, left only by that door, its region over its
floor, its spawn points), and its waves' (each mob a camp of the zone names; the rectangle open floor at the far
end), before anything is written.
"""

import argparse
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import map_audit  # noqa: E402
from generate_interiors import THEMES, EXTRA_COLOURS, grid_of  # noqa: E402
from generate_maps import PREVIEW_COLOURS  # noqa: E402
from map_audit import WALKABLE  # noqa: E402
from realm_places import COLUMN  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

ZONES = map_audit.TOWNS              # WorldRegistry.MmoZones, in its order
BACKGROUND = "indoors"              # what the game draws past a hall's walls (and grades it by)
HALL_W = 21                         # cells of floor across the hall
HALL_L = 120                        # ...and along it, from its far end down to its door
PILLARS = 24                        # a pair of pillars standing free every this many cells along it
PILLAR_X = (6, 16)                  # ...this far across the floor (from the wall's cell, 0)
LIGHTS = 12                         # a light against each side wall every this many cells
WAVE_ROWS = 8                       # the waves begin in the hall's far end, this many rows of it deep
ARRIVE_IN = 4                       # whoever comes in stands this many cells inside the door
SPAWNS = ((4, 110), (8, 112), (14, 112), (18, 110), (4, 104), (18, 104), (8, 106), (14, 106))


def title_of(wonder):
    """What an adventure is called (WorldRegistry.mmoZoneTitle): beneath its wonder."""
    return "Beneath " + ("the " + wonder[4:] if wonder.startswith("The ") else wonder)


def zone_read(zone, out_dir):
    """A zone's map as written (under `out_dir`'s realm/ if it is there, else worlds/realm/), and its path."""
    for base in ([os.path.join(out_dir, "realm")] if out_dir else []) + [os.path.join(ROOT, "worlds", "realm")]:
        path = os.path.join(base, f"{zone}.json")
        if os.path.exists(path):
            with open(path) as f:
                return json.load(f), path
    return None, None


def wave_mobs(zone_map, wonder):
    """The mobs an adventure's waves are, in their turn: the nearest camp's to the wonder (the land it stands in),
    then each other kind the zone's camps hold, nearest camp first."""
    order = []
    for c in sorted(zone_map.get("camps", []), key=lambda c: (math.hypot(c["x"] - wonder["x"], c["y"] - wonder["y"]), c["mob"])):
        if c["mob"] not in order:
            order.append(c["mob"])
    return order


def hall(zone, key, name, mobs):
    """One adventure's hall: its map, as the file has it."""
    theme = THEMES[zone]
    wall, floor, light = theme["wall"]["bank"], theme["floor"]["bank"], theme["light"]
    w, h = HALL_W + 2, HALL_L + 2
    rows = [[wall] * w for _ in range(h)]
    for y in range(1, h - 1):
        for x in range(1, w - 1):
            rows[y][x] = floor
    for y in range(PILLARS, HALL_L - PILLARS // 2, PILLARS):
        for x in PILLAR_X:
            rows[y][x] = COLUMN
    for y in range(LIGHTS // 2, HALL_L, LIGHTS):
        rows[y][1] = light
        rows[y][w - 2] = light
    door = [(x, h - 1) for x in range((w - 3) // 2, (w - 3) // 2 + 3)]
    for (x, y) in door:
        rows[y][x] = map_audit.ADVENTURE_PAD
    px = door[0][0]
    arrive = (px + 1, h - 1 - ARRIVE_IN)
    cx, cy = (w - 1) // 2, (h - 1) // 2
    floor_cells = [(x, y) for y in range(h) for x in range(w) if rows[y][x] in WALKABLE]
    radius = int(math.ceil(max(math.hypot(x - cx, y - cy) for (x, y) in floor_cells)))
    title = title_of(name)
    return {
        "name": title,
        "background": BACKGROUND,
        "width": w,
        "height": h,
        "layers": [{"type": "grid", "data": [" ".join(str(t) for t in row) for row in rows]}],
        "spawnPoints": [{"x": x, "y": y} for (x, y) in SPAWNS],
        "regions": [{"name": title, "background": BACKGROUND, "x": cx, "y": cy, "radius": radius}],
        "gates": [{"name": map_audit.DOOR_OUT, "to": zone, "toGate": key, "door": True,
                   "pad": {"x": px, "y": h - 1, "width": 3, "height": 1},
                   "arrive": {"x": arrive[0], "y": arrive[1]}}],
        "waves": {"mobs": mobs, "x": 1, "y": 1, "width": HALL_W, "height": WAVE_ROWS},
    }


DOOR_BEYOND = 10                    # a wonder's door stands in it, or this near its edge (generate_realm.ADVENTURE_BEYOND)


def all_halls(out_dir):
    """Every adventure's hall, by zone, in WorldRegistry.MmoAdventures' order (each zone's in the order its map
    lists its wonders), the zones they were read from (a zone's name -> (its gates, its size), its camps' mobs), and
    what is wrong: a wonder with no door."""
    made, zones, problems = {}, {}, []
    for zone in ZONES:
        m, _ = zone_read(zone, out_dir)
        if m is None:
            print(f"  note: no zone written for {zone}: its adventures are not made", file=sys.stderr)
            continue
        zones[zone] = ((m["gates"], (m["width"], m["height"])), {c["mob"] for c in m.get("camps", [])})
        doors = [g for g in m["gates"] if g.get("door") and g["name"] not in map_audit.BUILDINGS]
        wonders = m.get("wonders", [])

        def nearest(g):
            return min(wonders, key=lambda o: math.hypot(g["pad"]["x"] - o["x"], g["pad"]["y"] - o["y"]) - o["radius"])
        for wonder in wonders:
            # its door: the one nearest it of all the wonders', in it or a few cells off its edge
            door = next((g for g in doors if nearest(g) is wonder and g["to"] == f"{zone}_{g['name']}" and
                         math.hypot(g["pad"]["x"] - wonder["x"], g["pad"]["y"] - wonder["y"]) <= wonder["radius"] + DOOR_BEYOND), None)
            if door is None:
                problems.append(f"{zone}: its wonder {wonder['name']} has no door into an adventure")
                continue
            made[f"{zone}_{door['name']}"] = hall(zone, door["name"], wonder["name"], wave_mobs(m, wonder))
    return made, zones, problems


def problems_of(zone, m, zones):
    """A hall's faults: the maps' rules, and a hall's (map_audit.door_problems), its door paired with its wonder's,
    and its waves'."""
    rows = grid_of(m)
    spawns = [(p["x"], p["y"]) for p in m["spawnPoints"]]
    audit = map_audit.Audit(rows, spawns)
    out = audit.problems()
    town = map_audit.adventure_of(zone)[0]
    others = {town: zones[town][0]} if town in zones else {}
    out += map_audit.door_problems(zone, rows, spawns, m["gates"], m["regions"], audit.roomy, others)
    if [r["name"] for r in m["regions"]] != [m["name"]]:
        out.append(f"its map and its region aren't both called {m['name']}")
    v = m["waves"]
    if not v["mobs"]:
        out.append("its waves are of no mob")
    for mob in v["mobs"]:
        if town in zones and mob not in zones[town][1]:
            out.append(f"its waves are of {mob}, which no camp of {town} holds")
    box = [(x, y) for y in range(v["y"], v["y"] + v["height"]) for x in range(v["x"], v["x"] + v["width"])]
    walkable = [c for c in box if rows[c[1]][c[0]] in WALKABLE]
    if len(walkable) < len(box) * 0.9 or any(c not in audit.roomy for c in walkable):
        out.append("where its waves begin isn't open floor")
    pad_y = m["gates"][0]["pad"]["y"]
    if v["y"] + v["height"] > pad_y - HALL_L // 2:
        out.append("its waves begin less than half the hall from its door")
    return [f"{zone}: {p}" for p in out], audit


def preview(m, path, scale=6):
    """A picture of a hall, `scale` pixels a cell, each tile its colour: spawn points black, where an arrival
    stands cyan, where the waves begin outlined red."""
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
    v = m["waves"]
    d.rectangle([pad + v["x"] * scale, pad + v["y"] * scale, pad + (v["x"] + v["width"]) * scale - 1,
                 pad + (v["y"] + v["height"]) * scale - 1], outline=(230, 60, 60))
    for p in m["spawnPoints"]:
        cx, cy = pad + (p["x"] + 0.5) * scale, pad + (p["y"] + 0.5) * scale
        d.ellipse([cx - scale / 3, cy - scale / 3, cx + scale / 3, cy + scale / 3], fill=(0, 0, 0))
    a = m["gates"][0]["arrive"]
    cx, cy = pad + (a["x"] + 0.5) * scale, pad + (a["y"] + 0.5) * scale
    d.ellipse([cx - scale / 3, cy - scale / 3, cx + scale / 3, cy + scale / 3], fill=(0, 230, 255))
    img.save(path)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", action="store_true", help="check the halls, write nothing")
    ap.add_argument("--preview", help="also write a picture of each hall, and of its audit, here")
    ap.add_argument("--out", help="where to read the zones from and write the halls to (realm/ in it): worlds/ by default")
    args = ap.parse_args()
    made, zones, problems = all_halls(args.out)
    for zone, m in made.items():
        found, audit = problems_of(zone, m, zones)
        problems += found
        print(f"realm/{zone}.json: {m['name']}, {m['width']}x{m['height']}, {audit.line()}, "
              f"waves of {', '.join(m['waves']['mobs'])}")
        if args.preview:
            os.makedirs(args.preview, exist_ok=True)
            preview(m, os.path.join(args.preview, f"{zone}.png"))
            audit.picture(os.path.join(args.preview, f"{zone}_audit.png"), scale=4)
    for p in problems:
        print(f"  PROBLEM: {p}")
    if problems:
        sys.exit(1)
    if not args.check:
        out = os.path.join(args.out or os.path.join(ROOT, "worlds"), "realm")
        os.makedirs(out, exist_ok=True)
        for zone, m in made.items():
            with open(os.path.join(out, f"{zone}.json"), "w") as f:
                json.dump(m, f, indent=2)
                f.write("\n")
        print(f"wrote {len(made)} halls to {out}")


if __name__ == "__main__":
    main()
