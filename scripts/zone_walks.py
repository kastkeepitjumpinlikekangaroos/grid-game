#!/usr/bin/env python3
"""How long is the walk? Each zone of the MMO's world, on foot: from each of its gates to each other
and to its town, by the shortest way there is and keeping to its roads, and how far its open ground lies
from any road or trail.

    python3 scripts/zone_walks.py                  # the tree's world (worlds/realm)
    python3 scripts/zone_walks.py /tmp/w           # a scratch one (/tmp/w/realm: generate_realm.py --out /tmp/w)
    python3 scripts/zone_walks.py /tmp/w --only citadel,dunes --jobs 4

No dependencies. The yardstick a zone's roads are laid by (plans/mmo-bigger-world-5-world.md): a zone
four times as wide is somewhere to be walked for minutes, and whether it is, and whether its ways reach
its ground, is measured here and not guessed.

  * **The walk is the game's** (Movement.intervalsFor, WorldData.canStep): a step to any of the eight
    cells round one, between two open cells if it is a diagonal (no corner is cut), one interval a step
    but straight across the screen (the world's anti-diagonal: a cell each way with opposite signs),
    which takes two, as long as the two steps round the corner. An interval is 50 ms for a character of
    speed 1.0 (twenty cells a second, `--speed` for another), nothing acting on them. So the time between
    two cells is the fewest intervals of any walk between them, found by a walk of the whole zone a ring
    at a time (the open ground as rows of bits: scripts/map_audit.py).
  * **From where an arrival through a gate stands** (`arrive`, in the court before the gate) **to where
    the next gate's does**, and to the town: the first cell of its region's disc the walk comes to.
  * **By road** is the same walk kept to the cells of the zone's roads and the passes they go to their
    gates by, and through the town (all of its region). The roads are the layout's (generate_realm.py's
    plan, at the scale the zone was made at, which its size says): a zone's file doesn't say where they
    run. So a world is measured with the generator it was made by; a zone whose map doesn't have open
    ground where the tree's layout draws its roads says so, and has no times by road. A gate no road
    comes to (a trail only) has none either.
  * **The furthest open ground from a way** is the cell of the zone's own open ground (outside its town)
    that is the longest walk from the nearest cell of a road or a trail, and how much of the open
    ground is more than `--far` cells' walk from one (400: the most plan 5 lets a zone's ground be).

A line a zone; then, with `--rules`, each against plan 5's three: its opposite gates three to four
minutes apart by road, its town a minute or more from every gate by road, none of its open ground more
than 400 cells' walk from a way.
"""

import argparse
import json
import math
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import map_audit  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STEP_MS = 50            # Movement.BASE_STEP_MS: a character of speed 1.0 steps a cell every this many ms
SIDES = ("north", "east", "south", "west")
OPPOSITE = (("north", "south"), ("east", "west"))


def walk(ground, w, start, marks, most=None):
    """The fewest intervals from `start` ({row: bits}, cells of `ground`) to each of `marks` (a name ->
    rows of bits: the first cell of them reached), by the game's steps over `ground` (rows of bits): a
    ring of the walk at a time. Returns ({name: intervals} for those reached, how many rings it walked,
    the last ring's cells, how many cells each ring had). Stops when every mark is reached, or with
    `most` rings walked."""
    h = len(ground)
    seen = [0] * h
    front = {}
    for y, bits in start.items():
        bits &= ground[y]
        if bits:
            front[y] = bits
            seen[y] |= bits
    found = {name: 0 for name, rows in marks.items() if any(rows.get(y, 0) & bits for y, bits in front.items())}
    left = {name: rows for name, rows in marks.items() if name not in found}
    rings = 0
    last = dict(front)
    sizes = [sum(map_audit.count_of(b) for b in front.values())]
    while front and (left or not marks) and (most is None or rings < most):
        nxt = {}
        for y, f in front.items():
            o = ground[y]
            side = (f << 1) | (f >> 1)
            nxt[y] = nxt.get(y, 0) | side
            if y:
                # up, and up and to the left (the diagonal down the screen's own axis: between two open cells)
                up = ground[y - 1]
                nxt[y - 1] = nxt.get(y - 1, 0) | f | ((f & (o << 1) & up) >> 1)
            if y + 1 < h:
                down = ground[y + 1]
                nxt[y + 1] = nxt.get(y + 1, 0) | f | ((f & (o >> 1) & down) << 1)
        front = {}
        for y, bits in nxt.items():
            bits &= ground[y] & ~seen[y]
            if bits:
                front[y] = bits
                seen[y] |= bits
        if not front:
            break
        rings += 1
        last = front
        sizes.append(sum(map_audit.count_of(b) for b in front.values()))
        for name in [n for n, rows in left.items() if any(rows.get(y, 0) & bits for y, bits in front.items())]:
            found[name] = rings
            del left[name]
    return found, rings, last, sizes


def stamp(lines, half, w, h, x0, y0):
    """The cells of ways through these lines of points, each `half` cells either side of its middle (as
    generate_realm.Block.stamp lays a way): {row: bits}, in a block whose corner is the world's (x0, y0)."""
    rows = {}
    k = int(half) + 1
    for pts in lines:
        for p in pts:
            px, py = p[0], p[1]
            for y in range(math.floor(py) - k, math.floor(py) + k + 2):
                if not 0 <= y - y0 < h:
                    continue
                for x in range(math.floor(px) - k, math.floor(px) + k + 2):
                    if 0 <= x - x0 < w and math.hypot(x - px, y - py) <= half + 0.5:
                        rows[y - y0] = rows.get(y - y0, 0) | (1 << (x - x0))
    return rows


def clock(intervals, speed):
    """Intervals as minutes and seconds on foot."""
    if intervals is None:
        return "-"
    s = int(round(intervals * STEP_MS / speed / 1000.0))
    return f"{s // 60}:{s % 60:02d}"


def measure(args):
    """One zone: (its key, its line of the table, what `--rules` holds it to)."""
    path, speed, far = args
    key = os.path.basename(path)[:-len(".json")]
    t0 = time.time()
    with open(path) as f:
        zone = json.load(f)
    rows, _ = map_audit.load(path)
    h, w = len(rows), len(rows[0])
    open_ = map_audit.bits_of(rows)
    gates = [g for g in map_audit.load_gates(path) if not g.get("door")]
    _, regions = map_audit.load_npcs(path)
    town = regions[0]
    disc = {}
    r = town["radius"]
    for y in range(max(0, town["y"] - r), min(h, town["y"] + r + 1)):
        for x in range(max(0, town["x"] - r), min(w, town["x"] + r + 1)):
            if (x - town["x"]) ** 2 + (y - town["y"]) ** 2 <= r * r:
                disc[y] = disc.get(y, 0) | (1 << x)
    arrive = {g["name"]: {g["arrive"]["y"]: 1 << g["arrive"]["x"]} for g in gates}
    names = [g["name"] for g in sorted(gates, key=lambda g: SIDES.index(g["name"]))]

    # the layout's ways, at the scale the zone was made at (a block 720 a side for each step of it)
    import generate_realm as gr
    scale = max(1, map_audit.playable(zone)[2] // gr.LAYOUT)
    if gr.SCALE != scale:
        gr.set_scale(scale)
    notes = []
    roads = trails = None
    if key in gr.BY_KEY:
        p = gr.plan()
        x0, y0 = map_audit.world_origin(path) or p.origin(key)
        roads = stamp(p.roads[key] + [pts for (pts, _) in p.passes[key]], gr.ROAD_HALF, w, h, x0, y0)
        trails = stamp(p.trails[key], gr.TRAIL_HALF, w, h, x0, y0)
        laid = sum(map_audit.count_of(b) for b in roads.values())
        on = sum(map_audit.count_of(b & open_[y]) for y, b in roads.items())
        if laid == 0 or on < 0.9 * laid:
            notes.append(f"only {on} of the {laid} cells the tree's layout draws its roads over are open ground on this map: "
                         "it was made by another layout, and has no times by road")
            roads = trails = None
    else:
        notes.append("no zone of the tree's layouts: no times by road")

    # the shortest walk: from the town to every gate, and from each gate to those after it
    to_town, between = {}, {}
    found, _, _, _ = walk(open_, w, disc, arrive)
    to_town = {name: found.get(name) for name in names}
    for i, name in enumerate(names[:-1]):
        found, _, _, _ = walk(open_, w, arrive[name], {other: arrive[other] for other in names[i + 1:]})
        for other in names[i + 1:]:
            between[(name, other)] = found.get(other)
    # ...and by road: the roads' cells, and all of the town
    town_by_road, by_road = {}, {}
    if roads is not None:
        way = [(roads.get(y, 0) | disc.get(y, 0)) & open_[y] for y in range(h)]
        found, _, _, _ = walk(way, w, disc, arrive)
        town_by_road = {name: found.get(name) for name in names}
        for i, name in enumerate(names[:-1]):
            found, _, _, _ = walk(way, w, arrive[name], {other: arrive[other] for other in names[i + 1:]})
            for other in names[i + 1:]:
                by_road[(name, other)] = found.get(other)
    # the furthest open ground from a road or a trail, by the walk
    furthest = None
    if roads is not None:
        ways = {y: roads.get(y, 0) | trails.get(y, 0) for y in set(roads) | set(trails)}
        wilds = [o & ~disc.get(y, 0) for y, o in enumerate(open_)]
        start = {y: b | disc.get(y, 0) for y, b in ways.items()}
        for y, b in disc.items():
            start.setdefault(y, b)
        _, rings, last, sizes = walk(open_, w, start, {})
        y, bits = next(iter(sorted(last.items())))
        beyond = sum(sizes[far + 1:])
        total = sum(map_audit.count_of(b) for b in wilds) or 1
        furthest = dict(cells=rings, x=next(map_audit.cells_in(bits)), y=y, beyond=beyond, share=100.0 * beyond / total)

    def both(a, b):
        short, road = between.get((a, b), between.get((b, a))), by_road.get((a, b), by_road.get((b, a)))
        return f"{a}-{b} {clock(short, speed)}" + (f" ({clock(road, speed)} by road)" if roads is not None else "")
    line = f"{key} ({w}x{h}): town to gate: " + \
        ", ".join(f"{n} {clock(to_town[n], speed)}" + (f" ({clock(town_by_road.get(n), speed)} by road)" if roads is not None else "")
                  for n in names) + \
        ("; gate to gate: " + ", ".join(both(a, b) for i, a in enumerate(names) for b in names[i + 1:]) if len(names) > 1 else "")
    if furthest:
        line += f"; the furthest open ground from a road or a trail {furthest['cells']} cells' walk, at ({furthest['x']},{furthest['y']}): " \
                f"{furthest['share']:.1f}% of its open ground is over {far}"
    line += f" [{time.time() - t0:.0f}s]"
    for n in notes:
        line += f"\n  note: {key}: {n}"
    seconds = lambda n: None if n is None else n * STEP_MS / speed / 1000.0       # noqa: E731
    rules = dict(
        key=key,
        opposite=[(a, b, seconds(by_road.get((a, b), by_road.get((b, a))))) for (a, b) in OPPOSITE if a in names and b in names] if roads is not None else None,
        town=[(n, seconds(town_by_road.get(n))) for n in names] if roads is not None else None,
        furthest=furthest)
    return key, line, rules


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("world", nargs="?", help="the folder a world was written under (realm/ in it): worlds/ by default")
    ap.add_argument("--only", help="only these zones (names, with commas)")
    ap.add_argument("--jobs", type=int, default=min(4, os.cpu_count() or 4), help="how many zones to measure at once")
    ap.add_argument("--speed", type=float, default=1.0, help="the walker's speed (1.0: twenty cells a second)")
    ap.add_argument("--far", type=int, default=400, help="open ground further than this many cells' walk from a way is counted")
    ap.add_argument("--rules", action="store_true", help="also hold each zone to plan 5's three rules")
    args = ap.parse_args()
    base = os.path.join(args.world or os.path.join(ROOT, "worlds"), "realm")
    zones = [z for z in map_audit.TOWNS if os.path.exists(os.path.join(base, z + ".json"))]
    zones += sorted(os.path.basename(p)[:-len(".json")] for p in os.listdir(base)
                    if p.endswith(".json") and "_" not in p and p[:-len(".json")] not in zones)
    if args.only:
        zones = [z for z in zones if z in args.only.split(",")]
    if not zones:
        ap.error(f"no zones under {base}")
    work = [(os.path.join(base, z + ".json"), args.speed, args.far) for z in zones]
    if args.jobs <= 1 or len(work) == 1:
        done = [measure(w) for w in work]
    else:
        import multiprocessing
        with multiprocessing.Pool(min(args.jobs, len(work))) as pool:
            done = pool.map(measure, work, chunksize=1)
    for (_, line, _) in done:
        print(line)
    if args.rules:
        print("\nheld to plan 5's rules (opposite gates 3:00 to 4:00 apart by road; the town 1:00 or more from every gate by road; "
              f"no open ground over {args.far} cells' walk from a way):")
        for (key, _, r) in done:
            if r["opposite"] is None:
                print(f"  {key}: not measured by road")
                continue
            said = []
            for (a, b, s) in r["opposite"]:
                said.append(f"{a}-{b} {'no road' if s is None else clock(s * 1000.0 / STEP_MS * args.speed, args.speed)}"
                            + ("" if s is not None and 180 <= s <= 240 else " (outside)"))
            near = min(((s, n) for (n, s) in r["town"] if s is not None), default=None)
            if near:
                said.append(f"the town {clock(near[0] * 1000.0 / STEP_MS * args.speed, args.speed)} from its {near[1]} gate"
                            + ("" if near[0] >= 60 else " (under a minute)"))
            f = r["furthest"]
            said.append(f"its furthest ground {f['cells']} cells from a way" + ("" if f["cells"] <= args.far else " (too far)"))
            print(f"  {key}: " + "; ".join(said))


if __name__ == "__main__":
    main()
