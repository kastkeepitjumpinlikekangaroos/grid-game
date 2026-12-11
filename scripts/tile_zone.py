#!/usr/bin/env python3
"""Lay a zone of the MMO's world side by side with itself, n by n: a big zone to measure on.

    python3 scripts/tile_zone.py citadel 4 --out /tmp/big     # writes /tmp/big/citadel_x4.json, 3,200 cells a side
    python3 scripts/tile_zone.py citadel 4 --out /tmp/big --joined   # ...citadel_x4_joined.json: the copies joined by roads
    python3 scripts/tile_zone.py tangle 2 --out /tmp/big --grid   # ...as a grid of numbers, to compare the loader on

**Not a map to play**, and held to none of the maps' rules: it is what the loader, the client and a zone's
server are measured on at a size no zone has yet (plans/mmo-bigger-world-0-overview.md: a zone four times
as wide is 2,960 a side, and the Citadel laid 4 by 4 is 3,200), read by the real WorldLoader, with the cells,
the camps and the things standing about that a zone of that size would have.

What is laid n by n, each copy moved by the map's width and height: the map's cells (its apron with it, so
between two copies lie the two aprons, eighty cells of the zones beside it: the copies are walled off from
each other by the borders' ranges, and nobody walks from one to the next), its camps, the spots for its
chest, and its landmarks (its wonders' and its curios': their footing is in every copy's cells). What only
the first copy has, top left: its region (its town), its spawn points, its gates and doors, its people, and
its wonders' names. So everyone arrives, and every bot of its own begins, in the first; the rest is country
with mobs asleep in it.

**`--joined` joins the copies**, for what must be measured on ground that can all be walked, as a real zone's
can (a walk from the town over the whole map: the server's `WorldWays`, a bot going anywhere): a road seven
cells wide straight across the whole map through the middle of every copy's region, and one straight down it,
laid over whatever was there. Without it a walk from the town reaches the first copy's ground and no more, a
sixteenth of a 4 by 4.

Its own ground (`bounds`) runs from the first copy's to the last's, so every copy's camps stand on ground the
game takes as there; what lay on an apron between two copies is then ground like any other, and where it can
be walked on (a pass going on past a gate) it is a pocket nobody reaches. It keeps the zone's name (a client's
wildlife and light go by it) and its origin. Written packed, as a zone is (map_audit.layer_of); `--grid`
writes the numbers instead. No dependencies.

To play it in a bench, name the file by its whole path: `world_bench --map=/tmp/big/citadel_x4.json`,
`render_bench --map=/tmp/big/citadel_x4.json --zone=citadel --mmo --at=400,400`.
"""

import argparse
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import map_audit  # noqa: E402

ROOT = map_audit.ROOT


ROAD = 6        # Tile.Path, what --joined lays its roads of
ROAD_HALF = 3   # ...seven cells wide


def tiled(w, n, joined=False):
    """The map `w` (a zone's file as json.load gives it) laid n by n; with `joined`, roads through every copy's
    region from one side of the whole to the other, so a walk from one reaches them all."""
    width, height = w["width"], w["height"]
    rows = map_audit.cells_of(w)
    x0, y0, bw, bh = map_audit.playable(w)

    def laid(things):
        return [dict(t, x=t["x"] + i * width, y=t["y"] + j * height) for j in range(n) for i in range(n) for t in things]

    out = {
        "name": w["name"],
        "background": w.get("background", "sky"),
        "width": width * n,
        "height": height * n,
    }
    if "origin" in w:
        out["origin"] = w["origin"]
    # its own ground: from the first copy's corner of it to the last copy's far corner
    out["bounds"] = {"x": x0, "y": y0, "width": width * (n - 1) + bw, "height": height * (n - 1) + bh}
    out["layers"] = [None]      # (its place among the keys, as a zone's file has them; filled in by whoever writes it)
    for key in ("spawnPoints", "regions", "gates", "npcs", "wonders"):      # the first copy's alone
        if key in w:
            out[key] = w[key]
    for key in ("camps", "chests", "landmarks"):                             # every copy's
        if key in w:
            out[key] = laid(w[key])
    # (the keys in a zone's own order, for whoever reads the file)
    order = ["name", "background", "width", "height", "origin", "bounds", "layers", "spawnPoints", "regions", "gates",
             "camps", "npcs", "chests", "wonders", "landmarks"]
    out = {k: out[k] for k in order if k in out}
    cells = [row * n for row in rows] * n
    if joined:
        cells = [list(row) for row in cells]        # (the rows above are one list many times over)
        b = out["bounds"]
        cx, cy = (w["regions"][0]["x"], w["regions"][0]["y"]) if w.get("regions") else (width // 2, height // 2)
        for j in range(n):
            for y in range(cy + j * height - ROAD_HALF, cy + j * height + ROAD_HALF + 1):
                cells[y][b["x"] + 2:b["x"] + b["width"] - 2] = [ROAD] * (b["width"] - 4)
        for i in range(n):
            for y in range(b["y"] + 2, b["y"] + b["height"] - 2):
                x = cx + i * width
                cells[y][x - ROAD_HALF:x + ROAD_HALF + 1] = [ROAD] * (2 * ROAD_HALF + 1)
    return out, cells


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("zone", help="a zone of the world (worlds/realm/<zone>.json), or a map's file")
    ap.add_argument("n", type=int, help="how many of it side by side, each way")
    ap.add_argument("--out", required=True, help="the folder to write <zone>_x<n>.json in (never worlds/: it is no map to play)")
    ap.add_argument("--grid", action="store_true", help="write its cells as a grid of numbers (<zone>_x<n>_grid.json), not packed")
    ap.add_argument("--joined", action="store_true", help="join the copies by roads through every copy's region "
                                                         "(<zone>_x<n>_joined.json), so all of it can be walked")
    args = ap.parse_args()
    if args.n < 1:
        ap.error("n is one or more")
    if os.path.abspath(args.out).startswith(os.path.join(ROOT, "worlds")):
        ap.error("--out is a scratch folder: a tiled zone is no map to play, and worlds/realm holds only the world's zones")
    path = args.zone if args.zone.endswith(".json") else os.path.join(ROOT, "worlds", "realm", f"{args.zone}.json")
    if not os.path.exists(path):
        ap.error(f"no such map: {path}")
    t0 = time.time()
    with open(path) as f:
        w = json.load(f)
    out, rows = tiled(w, args.n, args.joined)
    out["layers"] = [map_audit.layer_of(rows, packed=not args.grid)]
    name = os.path.basename(path)[:-len(".json")]
    os.makedirs(args.out, exist_ok=True)
    to = os.path.join(args.out, f"{name}_x{args.n}{'_joined' if args.joined else ''}{'_grid' if args.grid else ''}.json")
    with open(to, "w") as f:
        json.dump(out, f, indent=2)
        f.write("\n")
    b = out["bounds"]
    print(f"wrote {to} ({os.path.getsize(to) // 1024} KB): {out['width']}x{out['height']}, {out['width'] * out['height']:,} cells, "
          f"its own ground {b['width']}x{b['height']}, {len(out.get('camps', []))} camps of "
          f"{sum(c['count'] for c in out.get('camps', []))} mobs, {len(out.get('chests', []))} spots for its chest, "
          f"{len(out.get('landmarks', []))} landmarks, {len(out.get('gates', []))} gates and doors, "
          f"{len(out.get('npcs', []))} people, {len(out.get('spawnPoints', []))} spawn points, in {time.time() - t0:.1f}s")


if __name__ == "__main__":
    main()
