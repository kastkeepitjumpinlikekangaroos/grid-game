#!/usr/bin/env python3
"""Compare two runs of scripts/generate_realm.py (and generate_interiors.py), zone by zone: what a
change to the world's tables did to each zone, told apart as a zone's own ground (its `bounds`, what
the game plays on) and its apron (what its map shows of the zones beside it, which changes whenever
they do), and the world drawn whole, lined up on a region the two runs share (a zone added west of
the nine moves every cell of the world's file, which begins at its least cell).

    python3 scripts/realm_compare.py <before> <after>    # each a folder of the_realm.json and realm/
    python3 scripts/realm_compare.py /tmp/realm-before worlds

A zone's line says: `same` (byte for byte); or what differs of its own ground (cells, and its lists:
gates, camps, people, the chest's spots, spawn points, regions, each said only if it changed) and how
many cells of its apron; `new`, or `gone`. A building's inside is the same or not. No dependencies.
"""

import argparse
import filecmp
import json
import os


def grid(m):
    for layer in m["layers"]:
        if layer["type"] == "grid":
            return [[int(t) for t in row.split()] for row in layer["data"]]
    return []


def own(m):
    """A zone's own ground in its map: (x, y, width, height), all of it for a map without `bounds`."""
    b = m.get("bounds")
    return (b["x"], b["y"], b["width"], b["height"]) if b else (0, 0, m["width"], m["height"])


def lists_of(m):
    """What a zone's map lists, each point moved to its own ground's corner, so a map whose apron grew
    on one side (its own coordinates beginning further out) still says the same of its own ground."""
    x0, y0, _, _ = own(m)

    def moved(d):
        d = dict(d)
        for k in ("pad", "arrive"):
            if k in d:
                d[k] = dict(d[k], x=d[k]["x"] - x0, y=d[k]["y"] - y0)
        if "x" in d and "y" in d:
            d["x"], d["y"] = d["x"] - x0, d["y"] - y0
        return d
    return {k: [moved(d) for d in m.get(k, [])] for k in ("gates", "camps", "npcs", "chests", "spawnPoints", "regions")}


def compare_zone(a_path, b_path):
    if filecmp.cmp(a_path, b_path, shallow=False):
        return "same"
    with open(a_path) as f:
        a = json.load(f)
    with open(b_path) as f:
        b = json.load(f)
    if "bounds" not in a and "bounds" not in b:
        return "differs"
    (ax, ay, aw, ah), (bx, by, bw, bh) = own(a), own(b)
    ga, gb = grid(a), grid(b)
    out = []
    if (aw, ah) != (bw, bh):
        out.append(f"its own ground was {aw}x{ah} and is {bw}x{bh}")
    else:
        n = sum(1 for y in range(ah) for x in range(aw) if ga[ay + y][ax + x] != gb[by + y][bx + x])
        out.append(f"its own ground: {n} cells of {aw * ah} differ" if n else "its own ground the same")
    la, lb = lists_of(a), lists_of(b)
    changed = [k for k in la if la[k] != lb[k]]
    if changed:
        out.append(f"its {', '.join(changed)} changed")
    for k in ("name", "background"):
        if a.get(k) != b.get(k):
            out.append(f"its {k} was {a.get(k)!r} and is {b.get(k)!r}")
    # the apron: every cell of the map outside its own ground, where the two maps both have one
    if (a["width"], a["height"], ax, ay) == (b["width"], b["height"], bx, by):
        n = sum(1 for y in range(a["height"]) for x in range(a["width"])
                if not (ax <= x < ax + aw and ay <= y < ay + ah) and ga[y][x] != gb[y][x])
        out.append(f"its apron: {n} cells differ" if n else "its apron the same")
    else:
        out.append(f"its map was {a['width']}x{a['height']} and is {b['width']}x{b['height']} "
                   f"(its own ground at ({ax},{ay}), now ({bx},{by})): its apron changed")
    return "; ".join(out)


def compare_world(a_path, b_path):
    if filecmp.cmp(a_path, b_path, shallow=False):
        return "same"
    with open(a_path) as f:
        a = json.load(f)
    with open(b_path) as f:
        b = json.load(f)
    ra, rb = {r["name"]: r for r in a["regions"]}, {r["name"]: r for r in b["regions"]}
    shared = [n for n in ra if n in rb]
    if not shared:
        return "differs, and has no region in common to line the two up by"
    dx, dy = rb[shared[0]]["x"] - ra[shared[0]]["x"], rb[shared[0]]["y"] - ra[shared[0]]["y"]
    ga, gb = grid(a), grid(b)
    n = inside = 0
    for y in range(a["height"]):
        for x in range(a["width"]):
            if 0 <= y + dy < b["height"] and 0 <= x + dx < b["width"]:
                inside += 1
                if ga[y][x] != gb[y + dy][x + dx]:
                    n += 1
    out = [f"{a['width']}x{a['height']} then {b['width']}x{b['height']}, lined up on {shared[0]} ({dx:+},{dy:+})",
           f"{n} of the {inside} cells the two share differ"]
    new = [r for r in rb if r not in ra]
    if new:
        out.append(f"regions new: {', '.join(new)}")
    return "; ".join(out)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("before", help="a folder with the_realm.json and realm/")
    ap.add_argument("after", help="another, to compare with it")
    args = ap.parse_args()
    a_world, b_world = (os.path.join(d, "the_realm.json") for d in (args.before, args.after))
    if os.path.exists(a_world) and os.path.exists(b_world):
        print(f"the_realm.json: {compare_world(a_world, b_world)}")
    a_dir, b_dir = (os.path.join(d, "realm") for d in (args.before, args.after))
    names = sorted(set(os.listdir(a_dir)) | set(os.listdir(b_dir)))
    for name in names:
        if not name.endswith(".json"):
            continue
        a_path, b_path = os.path.join(a_dir, name), os.path.join(b_dir, name)
        if not os.path.exists(a_path):
            print(f"realm/{name}: new")
        elif not os.path.exists(b_path):
            print(f"realm/{name}: gone")
        else:
            print(f"realm/{name}: {compare_zone(a_path, b_path)}")


if __name__ == "__main__":
    main()
