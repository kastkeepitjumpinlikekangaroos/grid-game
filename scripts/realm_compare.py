#!/usr/bin/env python3
"""Compare two runs of scripts/generate_realm.py (and generate_interiors.py), zone by zone: what a
change to the world's tables did to each zone, told apart as a zone's own ground (its `bounds`, what
the game plays on) and its apron (what its map shows of the zones beside it, which changes whenever
they do), and where each lies in the world (its `origin`, which no change to the grid moves: a zone
that says it has moved has).

    python3 scripts/realm_compare.py <before> <after>    # each a folder with realm/ in it
    python3 scripts/realm_compare.py /tmp/realm-before worlds

A zone's line says: `same` (byte for byte); or what differs of its own ground (cells, and its lists:
gates, camps, people, the chest's spots, spawn points, regions, each said only if it changed), how
many cells of its apron, and its origin if that moved; `the same map, written differently` where the
two files differ and nothing in them does (a grid against a packed layer, or packed by another zlib:
a zone's cells are compared as cells, map_audit.cells_of); `new`, or `gone`. A building's inside is
the same or not. No dependencies.
"""

import argparse
import filecmp
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import map_audit  # noqa: E402


def grid(m):
    return map_audit.cells_of(m) or []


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
    ga, gb = grid(a), grid(b)

    def rest(m):
        return {k: v for (k, v) in m.items() if k != "layers"}
    if ga == gb and rest(a) == rest(b):
        return "the same map, written differently"
    if "bounds" not in a and "bounds" not in b:
        return "differs"
    (ax, ay, aw, ah), (bx, by, bw, bh) = own(a), own(b)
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
    # where its own ground lies in the world (a map with no origin, one written before 2026-12-11, says nothing)
    if "origin" in a and "origin" in b:
        at_a, at_b = (a["origin"]["x"] + ax, a["origin"]["y"] + ay), (b["origin"]["x"] + bx, b["origin"]["y"] + by)
        if at_a != at_b:
            out.append(f"its own ground was at {at_a} of the world and is at {at_b}")
    # the apron: every cell of the map outside its own ground, where the two maps both have one
    if (a["width"], a["height"], ax, ay) == (b["width"], b["height"], bx, by):
        n = sum(1 for y in range(a["height"]) for x in range(a["width"])
                if not (ax <= x < ax + aw and ay <= y < ay + ah) and ga[y][x] != gb[y][x])
        out.append(f"its apron: {n} cells differ" if n else "its apron the same")
    else:
        out.append(f"its map was {a['width']}x{a['height']} and is {b['width']}x{b['height']} "
                   f"(its own ground at ({ax},{ay}), now ({bx},{by})): its apron changed")
    return "; ".join(out)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("before", help="a folder with realm/ in it")
    ap.add_argument("after", help="another, to compare with it")
    args = ap.parse_args()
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
