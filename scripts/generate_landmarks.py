#!/usr/bin/env python3
"""The landmarks of the MMO's wonders: the very big things a zone's map has standing in it (design/mmo.md,
*Wonders*; common/model `Landmark`), each drawn here as one picture many times a character's height, where
nothing the terrain is made of stands taller than a tree.

    python3 scripts/generate_landmarks.py                    # -> sprites/landmarks/<kind>.png, landmarks.json
    python3 scripts/generate_landmarks.py --only kingsblade  # just these (commas), the index written whole
    python3 scripts/generate_landmarks.py --gallery /tmp/lm  # look at them: each on a floor of cells, with
                                                             # the cells it stands on and a character for scale
    python3 scripts/generate_landmarks.py --gallery /tmp/lm --only kingsblade,chess_king

Requires Pillow. Each zone's landmarks are in a module of their own (`landmarks_<zone>.py`, listed in ZONES
below), which registers them with `@landmark(...)` as it is imported. scripts/CLAUDE.md, *Landmarks*, has the
rules; the short of them:

- **Units.** A landmark is authored in the world's units: a cell's diamond is 40 across and 20 down, and a
  character stands about 44 tall. `m.at(x, y, h)` is the point of the picture at cell (x, y) from the
  landmark's anchor cell and `h` units up, so (0, 0) is the middle of the anchor's diamond, +x runs down the
  screen to the right and +y down it to the left. The picture is written at SCALE texels a unit, as the tiles
  are.
- **Footing.** `cells` are the cells it stands on, from its anchor: the map has `footing` there (tile 139),
  which nobody walks or shoots through. Its art at ground level stays inside them (what overhangs them is
  over heads: 50 units up and more), and covers them (the ground under a cell shut in by others is a guess).
  `under` are cells it passes over without standing on them: the way under an arch.
- **Depth.** The game draws it in upright strips, each as deep as the nearest cell of footing in its column
  (client/render `LandmarkDef`), so keep the anchor at the footing's nearest corner and what is drawn in a
  column over the cells of that column.
- **In the game's hand.** Flat cel fills with one shadow tone away from the light (upper left), inked in a
  dark version of each part's own hue, ringed as the characters and props are (`sprite_base`).
- **Glow, lights, particles.** A `glow` is a second picture of what is lit in it (drawn on `g`), which the
  game lays over the first as light, rising and falling; `lights` go to the game's light map (they are what
  shows in a dark zone); `emit` is what it throws into the air.
"""

import argparse
import importlib
import json
import math
import os
import sys

from PIL import Image, ImageChops, ImageDraw, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sprite_base import (CLEAR, Ell, Limb, Poly, RRect, ScaledDraw, add_contour, arc_pts, bez, blob,  # noqa: E402,F401
                         cel, clipped, cloud, crystal, flame, ink, leaf, lit, mix, shade, sparkle, star, stroke)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "sprites", "landmarks")

SCALE = 2          # texels of a picture to a unit of the world, as the tiles' art has
SS = 2             # ...and each drawn this many times as big again and resampled down
HW, HH = 20.0, 10.0  # half a cell's diamond
CHARACTER = 44     # how tall a character stands, to judge a landmark's size by
ZONE_MB = 26.0     # a zone's landmarks come to no more than this in graphics memory together (its curios 6 of it)

# The modules that draw them, a zone each, in the order the zones were added
ZONES = ("tundra", "wildwood", "archipelago", "necropolis", "citadel", "colony", "cinderlands", "dunes",
         "acropolis", "hollow", "tangle", "aerie", "shogunate", "metropolis", "arcanum", "carnival", "ironpeaks",
         "reef")

LANDMARKS = {}     # kind -> Mark, in the order they were registered

# Run as a script this module is `__main__`, and a zone's module importing `generate_landmarks` would get a
# second copy of it with a table of its own: they are one
sys.modules.setdefault("generate_landmarks", sys.modules[__name__])

SHADOW = (24, 30, 52)


class Mark:
    """One kind of landmark: how big its picture is, where its anchor cell is in it, what it stands on, and
    the function that draws it."""

    def __init__(self, kind, zone, size, anchor, cells, under, body, glow, lights, emit, draw,
                 frames=1, fps=8.0, sway=0.0, curio=None):
        self.kind, self.zone = kind, zone
        # a picture that moves: `frames` of it, shown in turn `fps` a second (the frame being drawn is `frame`,
        # and `phase` how far through the turn it is, 0 to 1); `sway`, how far its top leans in the wind, in units
        self.frames, self.fps, self.sway = int(frames), float(fps), float(sway)
        self.frame, self.phase = 0, 0.0
        # a curio (a small thing the world's generator scatters over a zone's wilds: design/mmo.md, *Curios*):
        # which lands it stands in, how many of it, whether it stands on the land or out in the water
        self.curio = curio
        self.w, self.h = size
        self.ax, self.ay = anchor
        self.cells = [tuple(c) for c in cells]
        self.under = [tuple(c) for c in under]
        self.body = body
        self.glow = glow
        self.lights = list(lights)
        self.emit = list(emit)
        self.draw = draw
        assert self.w % 2 == 0 and self.h % 2 == 0, f"{kind}: a picture's size is even each way ({self.w}x{self.h})"
        assert self.cells, f"{kind}: stands on nothing"

    def at(self, x, y, h=0.0):
        """The point of the picture at cell (x, y) from the anchor (fractions allowed: a cell runs half a cell
        either side of its middle) and `h` units up."""
        return (self.ax + (x - y) * HW, self.ay + (x + y) * HH - h)

    def diamond(self, x, y, h=0.0, grow=0.0):
        """Cell (x, y)'s diamond, `h` up, grown outward by `grow` units."""
        cx, cy = self.at(x, y, h)
        return Poly([(cx, cy - HH - grow), (cx + HW + 2 * grow, cy), (cx, cy + HH + grow), (cx - HW - 2 * grow, cy)])

    def quad(self, x0, y0, x1, y1, h=0.0):
        """The rectangle of ground from cell-corner (x0, y0) to (x1, y1), `h` up, as it lies on the screen."""
        return Poly([self.at(x0, y0, h), self.at(x1, y0, h), self.at(x1, y1, h), self.at(x0, y1, h)])

    def json(self):
        out = dict(file=f"{self.kind}.png", zone=self.zone, w=self.w, h=self.h, ax=self.ax, ay=self.ay,
                   cells=[list(c) for c in self.cells])
        if self.under:
            out["under"] = [list(c) for c in self.under]
        if self.body:
            out["body"] = list(self.body)
        if self.glow:
            out["glow"] = dict(period=self.glow.get("period", 3000), lo=self.glow.get("lo", 0.35), hi=self.glow.get("hi", 1.0),
                               **({"blend": self.glow["blend"]} if "blend" in self.glow else {}))
        if self.lights:
            out["lights"] = [dict(x=l["x"], y=l["y"], w=l["w"], rgb=list(l["rgb"]), a=l["a"],
                                  **({"mode": l["mode"]} if "mode" in l else {})) for l in self.lights]
        if self.emit:
            out["emit"] = [dict(x=e["x"], y=e["y"], sx=e.get("sx", 4), sy=e.get("sy", 4), kind=e["kind"], rate=e["rate"],
                                rgb=list(e["rgb"])) for e in self.emit]
        if self.frames > 1:
            out["frames"], out["fps"] = self.frames, self.fps
        if self.sway:
            out["sway"] = self.sway
        if self.curio:
            out["curio"] = dict(self.curio)
        return out


_zone = None


def landmark(kind, size, anchor, cells, under=(), body=None, glow=None, lights=(), emit=(), frames=1, fps=8.0, sway=0.0,
             curio=None):
    """Register a landmark: `size` its picture's (w, h) in units, `anchor` where the middle of its anchor
    cell's diamond is in it, `cells` what it stands on and `under` what it passes over (each (dx, dy) from the
    anchor), `body` the part of it that hides whoever is behind it (x0, y0, x1, y1; all of it above its anchor
    if not said), `glow` a dict(period=ms, lo=, hi=[, blend="over"]) if it has a second picture of what is lit,
    `lights` dicts(x=, y=, w=, rgb=(r, g, b) each 0..1, a=[, mode="pulse"|"flicker"|"spark"]) from the anchor
    on the screen (up is less), `emit` dicts(x=, y=, sx=, sy=, kind="sparks"|"embers"|"mist"|"motes"|"falls"|
    "petals"|"wisps", rate= a second, rgb=). The function drawn is `fn(d, g, m)`: `d` the picture, `g` its
    glow's (None without one), `m` the Mark (`m.at`).

    **One that moves** says `frames` (and `fps`, how many of them a second): its function is called once a frame
    with `m.frame` (0 to frames - 1) and `m.phase` (how far through the turn, 0 to 1: a wheel's angle, a flag's
    wave), and the game shows them in turn, round and round. `sway` is how far the top of its picture leans
    with the wind, in units (a tent's, a banner's, a tree's: 1 to 3), its foot staying put: no frames needed."""
    def deco(fn):
        assert kind not in LANDMARKS, f"two landmarks called {kind}"
        LANDMARKS[kind] = Mark(kind, _zone, size, anchor, cells, under, body, glow, lights, emit, fn,
                               frames=frames, fps=fps, sway=sway, curio=curio)
        return fn
    return deco


CURIO_ON = ("land", "water")


def curio(kind, size, anchor, cells, lands=(), many=6, on="land", **more):
    """Register a curio: a landmark the world's generator scatters over a zone's wilds, something to come upon and
    look at, with no name and no mark on any map (design/mmo.md, *Curios*; scripts/CLAUDE.md, *Curios*). All a
    landmark says of itself (`landmark`: `size`, `anchor`, `cells`, `glow`, `lights`, `emit`, `frames`, `fps`,
    `sway`), and where the generator stands it: `lands`, the zone's lands it may stand in by their keys (ZONES'
    lobes: the Citadel's "pasture"; none said, anywhere in its wilds), `many`, how many of it the zone has at the
    most, and `on`: "land" (open ground, every cell of its footing and a ring round it) or "water" (its footing
    out in the zone's water, lava or cloud, a few cells off a shore: a boat, a rock, a buoy)."""
    assert on in CURIO_ON, f"{kind}: a curio stands on one of {CURIO_ON}"
    return landmark(kind, size, anchor, cells, curio=dict(lands=list(lands), many=int(many), on=on), **more)


def rect(w, h, x=0, y=0):
    """A footing `w` cells along x by `h` along y whose nearest corner is (x, y) from the anchor: the cells
    back from it."""
    return [(x - i, y - j) for j in range(h) for i in range(w)]


# ---------------------------------------------------------------------------
# The kit, over sprite_base's: big solids as the screen sees them
# ---------------------------------------------------------------------------

class MarkDraw(ScaledDraw):
    """A ScaledDraw in a landmark's units. Line widths are in units too: 1.0 is a display pixel, which is
    what a prop's outline comes to; a landmark's outer line wants 1.2 to 1.6."""

    def sub(self):
        img = Image.new("RGBA", self._img.size, CLEAR)
        return MarkDraw(ImageDraw.Draw(img), self._s, img)


def over(d, shape, fill):
    """A shape laid over what is there with its own alpha (ImageDraw alone would replace it)."""
    layer = d.sub()
    shape.draw(layer, fill=fill)
    d.merge(layer)


def shadow(d, m, cells, a=70, grow=3.0):
    """The shadow on the ground under a landmark: its cells' diamonds as one soft-cornered shape, a little
    past them toward the viewer. Under everything else of the picture."""
    layer = d.sub()
    for (x, y) in cells:
        m.diamond(x, y, grow=grow).draw(layer, fill=SHADOW + (a,))
    d.merge(layer)


def pool(d, x, y, rx, ry, a=70):
    """A round shadow on the ground at picture point (x, y)."""
    over(d, Ell(x, y, rx, ry), SHADOW + (a,))


def box(d, m, x0, y0, x1, y1, z0, z1, col, top=None, left=None, right=None, lw=1.2, line=True):
    """A box standing on the ground from cell-corner (x0, y0) to (x1, y1) (x1 > x0, y1 > y0: a cell runs from
    its middle less a half to its middle and a half), from `z0` up to `z1`: its top, its left face (the one
    along y = y1, which the light is on) and its right (along x = x1, turned from the light), inked round its
    outline. Returns its three faces as Polys (top, left, right), for what goes on them."""
    tp = Poly([m.at(x0, y0, z1), m.at(x1, y0, z1), m.at(x1, y1, z1), m.at(x0, y1, z1)])
    lf = Poly([m.at(x0, y1, z1), m.at(x1, y1, z1), m.at(x1, y1, z0), m.at(x0, y1, z0)])
    rf = Poly([m.at(x1, y1, z1), m.at(x1, y0, z1), m.at(x1, y0, z0), m.at(x1, y1, z0)])
    lf.draw(d, fill=left or col)
    rf.draw(d, fill=right or shade(col, 1.1))
    tp.draw(d, fill=top or lit(col, 0.5))
    if line:
        k = ink(col)
        hull = Poly([m.at(x0, y0, z1), m.at(x1, y0, z1), m.at(x1, y0, z0), m.at(x1, y1, z0), m.at(x0, y1, z0), m.at(x0, y1, z1)])
        inner = mix(k, col, 0.35)
        d.line([m.at(x0, y1, z1), m.at(x1, y1, z1), m.at(x1, y0, z1)], fill=inner, width=lw * 0.7)
        d.line([m.at(x1, y1, z1), m.at(x1, y1, z0)], fill=inner, width=lw * 0.7)
        hull.draw(d, fill=None, outline=k, width=lw)
    return tp, lf, rf


def drum(d, m, x, y, r, z0, z1, col, top=None, lw=1.2, r1=None):
    """An upright round solid about cell point (x, y), `r` cells in radius (`r1` at its top, if it tapers), from
    `z0` up to `z1`: a column's drum, a tower, a plinth. Lit on its left, a band of shade down its right."""
    r1 = r if r1 is None else r1
    cx, cy0 = m.at(x, y, z0)
    _, cy1 = m.at(x, y, z1)
    rx0, ry0 = r * HW * 1.414, r * HH * 1.414
    rx1, ry1 = r1 * HW * 1.414, r1 * HH * 1.414
    body = Poly(arc_pts(cx, cy0, rx0, ry0, 0, 180, 14) + arc_pts(cx, cy1, rx1, ry1, 180, 360, 14))
    cel(d, body, col, sh=(max(1.5, rx0 * 0.45), 0.0), lw=lw)
    cel(d, Ell(cx, cy1, rx1, ry1), top or lit(col, 0.5), sh=None, lw=lw * 0.8)
    return body


def courses(d, shape, col, rows, x0, x1, y0, y1, slant=0.0, every=14.0, lw=0.6):
    """Courses of stone across a face (`shape`, which the lines are clipped to): `rows` of them between y0 and
    y1 at x0, each falling `slant` units a unit along x (0.5 on a left face, -0.5 on a right), a joint every
    `every` units, every other row half a stone along."""
    k = mix(ink(col), col, 0.45)

    def go(layer):
        for i in range(1, rows):
            y = y0 + (y1 - y0) * i / rows
            layer.line([(x0, y), (x1, y + (x1 - x0) * slant)], fill=k, width=lw)
        for i in range(rows):
            ya = y0 + (y1 - y0) * i / rows
            yb = y0 + (y1 - y0) * (i + 1) / rows
            x = x0 + (every * 0.5 if i % 2 else every)
            while x < x1:
                layer.line([(x, ya + (x - x0) * slant), (x, yb + (x - x0) * slant)], fill=k, width=lw)
                x += every
    clipped(d, shape, go)


def glow_dot(g, x, y, r, col, core=None):
    """On a glow's picture: a soft round light at (x, y), `col` fading out to nothing at `r`, a hot core."""
    for i in range(6):
        t = i / 5.0
        over(g, Ell(x, y, r * (1 - 0.8 * t), r * (1 - 0.8 * t)), tuple(col) + (int(40 + 150 * t * t),))
    if core:
        over(g, Ell(x, y, r * 0.18, r * 0.18), tuple(core) + (255,))


def glow_shape(g, shape, col, a=255):
    """On a glow's picture: a shape lit flat in `col`."""
    over(g, shape, tuple(col) + (a,))


# Solids of flat faces (a berg of ice, a slab, a crystal, a hull's planking), each face its own flat tone by
# which way it faces the light. Worked out in true lengths: a cell is CELL_UNITS long on the ground in the
# units heights are in (what makes the game's projection a true one), the camera looks along TOWARD_VIEW and
# the light comes from TOWARD_LIGHT (the upper left of the screen, and above: a box's top lit, its left face
# mid, its right in shade, as `box` has them).
CELL_UNITS = 24.5
TOWARD_VIEW = (1.0, 1.0, 0.816)
TOWARD_LIGHT = (-0.55, 0.35, 0.76)


def _unit(v):
    n = math.sqrt(sum(c * c for c in v)) or 1.0
    return tuple(c / n for c in v)


def solid_faces(m, verts, faces):
    """The faces of a convex solid that show (`verts` (x, y, h): cells from the anchor and units up; `faces`
    lists of indices into them, either way round), nearest last: each (Poly on the picture, how much it faces
    the light from -1 to 1, its indices)."""
    tv = [(x * CELL_UNITS, y * CELL_UNITS, h) for (x, y, h) in verts]
    mid = tuple(sum(p[i] for p in tv) / len(tv) for i in range(3))
    view, light = _unit(TOWARD_VIEW), _unit(TOWARD_LIGHT)
    out = []
    for f in faces:
        a, b, c = tv[f[0]], tv[f[1]], tv[f[2]]
        u = tuple(b[i] - a[i] for i in range(3))
        w = tuple(c[i] - a[i] for i in range(3))
        n = (u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0])
        fc = tuple(sum(tv[i][k] for i in f) / len(f) for k in range(3))
        if sum(n[k] * (fc[k] - mid[k]) for k in range(3)) < 0:
            n = tuple(-c for c in n)
        n = _unit(n)
        if sum(n[k] * view[k] for k in range(3)) <= 0.02:
            continue
        depth = fc[0] + fc[1] + 0.816 * fc[2]
        out.append((depth, Poly([m.at(*verts[i]) for i in f]), sum(n[k] * light[k] for k in range(3)), tuple(f)))
    out.sort(key=lambda t: t[0])
    return [(p, k, f) for (_, p, k, f) in out]


def solid(d, m, verts, faces, tone, lw=1.4, line=None, inner=0.6, creases=True):
    """A convex solid of flat faces, each filled with `tone(k)` (k how much it faces the light, -1 to 1),
    inked round its outline in `line` (ink of its darkest face if not said) and between its faces a lighter
    line `inner` as wide (0 for none): only where the tone changes (`creases`), or between every two. Returns
    its faces as `solid_faces` gives them, for what goes on them."""
    shown = solid_faces(m, verts, faces)
    if not shown:
        return shown
    for (p, k, _) in shown:
        p.draw(d, fill=tone(k))
    k_ink = line or ink(tone(min(k for (_, k, _) in shown)))
    edges = {}
    for (_, k, f) in shown:
        for i in range(len(f)):
            edges.setdefault(tuple(sorted((f[i], f[(i + 1) % len(f)]))), []).append(tone(k))
    for (e, ts) in edges.items():
        if len(ts) > 1 and inner and (ts[0] != ts[1] or not creases):
            d.line([m.at(*verts[e[0]]), m.at(*verts[e[1]])], fill=mix(k_ink, tone(0.3), 0.55), width=lw * inner)
    for (e, ts) in edges.items():
        if len(ts) == 1:
            a, b = m.at(*verts[e[0]]), m.at(*verts[e[1]])
            d.line([a, b], fill=k_ink, width=lw)
            for (x, y) in (a, b):
                Ell(x, y, lw * 0.5, lw * 0.5, 6).draw(d, fill=k_ink)
    return shown


def mask_of(d, polys):
    """A layer with `polys` filled on it: what `clip_to` clips to (the faces a solid showed, a berg's outline)."""
    layer = d.sub()
    for p in polys:
        p.draw(layer, fill=(255, 255, 255))
    return layer


def clip_to(d, mask, fn):
    """Run fn(layer) on a fresh layer and merge it where `mask` (a layer: `mask_of`) is opaque."""
    layer = d.sub()
    fn(layer)
    d.merge(layer, clip=mask)


def hull(points):
    """The faces of the convex hull of `points` ((x, y, h), a few dozen at most: it tries every three), each a
    triangle of indices into them: the corners of a berg or a boulder, and `solid` draws it."""
    tv = [(x * CELL_UNITS, y * CELL_UNITS, h) for (x, y, h) in points]
    n, faces = len(tv), []
    for i in range(n):
        for j in range(i + 1, n):
            for k in range(j + 1, n):
                a, b, c = tv[i], tv[j], tv[k]
                u = tuple(b[q] - a[q] for q in range(3))
                w = tuple(c[q] - a[q] for q in range(3))
                nn = (u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0])
                size = math.sqrt(sum(v * v for v in nn))
                if size < 1e-6:
                    continue
                side = [sum(nn[q] * (tv[p][q] - a[q]) for q in range(3)) / size for p in range(n) if p not in (i, j, k)]
                if all(s <= 1e-6 for s in side) or all(s >= -1e-6 for s in side):
                    faces.append((i, j, k))
    return faces


def tones(lit_col, mid_col, shade_col, hi=0.55, lo=0.12):
    """A solid's three flat tones by how much a face is turned to the light: lit, mid, in shade."""
    return lambda k: lit_col if k >= hi else (mid_col if k >= lo else shade_col)


def lathe(d, m, x, y, prof, col, dark=None, top=None, lw=1.4, rings=(), term=0.4, shine=None, steps=20):
    """A round solid turned on a lathe, standing upright on cell point (x, y) (a chess piece, a column, a
    bottle, an engine's drum): `prof` is its outline from its foot up, each point (z, r), `z` units up and `r`
    how far its edge stands out from its axis across the screen (a round section of it lies on the screen as an
    ellipse r across and r / 2 down; r 0 is a tip). Filled flat in `col`, the side turned from the light (from
    `term` of the way out on the right) in `dark` (shade(col)), every ledge facing up (where its outline steps
    in going up: two points at one height) and its top in `top` (lit(col, 0.6)), a part that slopes in more
    than it rises (a dome) lit as a top; `shine` (a colour) a narrow lit stripe down its left. Inked round
    its whole outline once in ink(col), and a lighter line round the front of each ledge and of each height in
    `rings`. Returns its mass, a layer (`clip_to` draws on it)."""
    cx, cy = m.at(x, y)
    dark = dark or shade(col)
    top = top or lit(col, 0.6)
    k_in = mix(ink(col), col, 0.45)
    mass = d.sub()
    a = math.degrees(math.acos(max(-0.99, min(0.99, term))))
    n = len(prof)
    ledges = []

    def r_at(z):
        for i in range(n - 1):
            (z0, r0), (z1, r1) = prof[i], prof[i + 1]
            if z0 <= z <= z1 and z1 > z0:
                return r0 + (r1 - r0) * (z - z0) / (z1 - z0)
        return 0.0
    for i in range(n - 1):
        (z0, r0), (z1, r1) = prof[i], prof[i + 1]
        if z1 - z0 < 0.01:
            if r1 < r0 - 0.01:
                ledges.append((z0, r0))
                Ell(cx, cy - z0, r0, r0 * 0.5).draw(mass, fill=top)
            continue
        body = Poly(arc_pts(cx, cy - z0, r0, r0 * 0.5, 0, 180, steps) + arc_pts(cx, cy - z1, r1, r1 * 0.5, 180, 360, steps))
        up = (r0 - r1) > (z1 - z0) * 0.9
        body.draw(mass, fill=top if up else col)
        if max(r0, r1) > 0.6:
            Poly(arc_pts(cx, cy - z0, r0, r0 * 0.5, a, 0, 8) + arc_pts(cx, cy - z1, r1, r1 * 0.5, 0, a, 8)).draw(
                mass, fill=shade(top, 0.6) if up else dark)
            if shine and not up:
                Poly(arc_pts(cx, cy - z0, r0, r0 * 0.5, 150, 132, 4) + arc_pts(cx, cy - z1, r1, r1 * 0.5, 132, 150, 4)).draw(
                    mass, fill=shine)
    zt, rt = prof[-1]
    if rt > 0.6:
        ledges.append((zt, rt))
        Ell(cx, cy - zt, rt, rt * 0.5).draw(mass, fill=top)
    for (z, r) in ledges:
        mass.line(arc_pts(cx, cy - z, r, r * 0.5, 0, 180, steps), fill=k_in, width=lw * 0.6)
    for z in rings:
        r = r_at(z)
        if r > 0.6:
            mass.line(arc_pts(cx, cy - z, r, r * 0.5, 0, 180, steps), fill=k_in, width=lw * 0.6)
    # one outline round all of it: the mass's edge, eroded by the line's width
    al = mass._img.getchannel("A")
    k = max(1, int(round(lw * mass._s)))
    ring = ImageChops.subtract(al, al.filter(ImageFilter.MinFilter(2 * k + 1)))
    mass._img.paste(Image.new("RGBA", mass._img.size, tuple(ink(col)) + (255,)), (0, 0), ring)
    d.merge(mass)
    return mass


# ---------------------------------------------------------------------------
# The finish (the sprite quality pass, 2026-12-11): a part finished whole, its light and its ink worked out on
# its pixels, as the tiles' made things are (generate_tiles `_done`). A redrawn landmark or curio draws each of its
# masses on a layer of its own and finishes it: a rim of light along its edge toward the light, a band of shade
# along the edge away from it, one bold line round the whole part in a dark of what it borders, and its own lines
# inside it lighter. What isn't drawn through these is as it was.
# ---------------------------------------------------------------------------

def _toward(h, target, amount):
    return (h + (((target - h + 0.5) % 1.0) - 0.5) * amount) % 1.0


def _hsv_map(img, fh, fs, fv, low=None, lows=0.1):
    """`img` (RGB or RGBA) with every pixel's hue, saturation and value (each 0 to 1) put through fh, fs, fv; where
    a pixel's saturation is under `lows`, through `low` (a (fh, fs, fv)) instead. Alpha kept."""
    rgb = img.convert("RGB")
    h, s, v = rgb.convert("HSV").split()

    def run(fns):
        a, b, c = fns
        return Image.merge("HSV", (h.point([int(round(a(i / 255.0) * 255)) % 256 for i in range(256)]),
                                   s.point([max(0, min(255, int(round(b(i / 255.0) * 255)))) for i in range(256)]),
                                   v.point([max(0, min(255, int(round(c(i / 255.0) * 255)))) for i in range(256)]))).convert("RGB")
    out = run((fh, fs, fv))
    if low is not None:
        out = Image.composite(run(low), out, s.point(lambda q: 255 if q < lows * 255 else 0))
    if img.mode == "RGBA":
        out = out.convert("RGBA")
        out.putalpha(img.getchannel("A"))
    return out


def lit_px(img, k=1.0):
    """`lit` (sprite_base) worked on every pixel: a step lighter, warmed toward yellow."""
    return _hsv_map(img, lambda h: _toward(h, 0.14, 0.05 * k), lambda s: s * (1.0 - 0.2 * k),
                    lambda v: v * (1.0 + 0.1 * k) + 0.07 * k)


def shade_px(img, k=1.0):
    """`shade` worked on every pixel: a step darker, toward violet (a grey toward slate)."""
    return _hsv_map(img, lambda h: _toward(h, 0.72, 0.06 * k), lambda s: s * (1.0 + 0.12 * k) + 0.03 * k,
                    lambda v: v * (1.0 - 0.16 * k),
                    low=(lambda h: 0.66, lambda s: min(0.25, 0.06 * k + s), lambda v: v * (1.0 - 0.17 * k)), lows=0.08)


def ink_px(img):
    """`ink` worked on every pixel: the line a colour is outlined in, its own hue dark and a little richer."""
    return _hsv_map(img, lambda h: _toward(h, 0.72, 0.10), lambda s: min(1.0, s * 0.5 + 0.45), lambda v: max(0.13, v * 0.44),
                    low=(lambda h: _toward(h, 0.68, 0.8), lambda s: 0.28, lambda v: max(0.15, v * 0.40)), lows=0.12)


def _moved_a(a, dx, dy):
    """An alpha channel moved by (dx, dy) pixels, clear where it came in from outside."""
    out = Image.new("L", a.size, 0)
    out.paste(a, (int(round(dx)), int(round(dy))))
    return out


def finish(layer, rim=1.3, rim_k=1.0, deep=1.6, deep_k=0.8, lw=1.4, light=(-0.6, -0.8), line=None):
    """Finish a layer (a MarkDraw from `d.sub()`) in place: along the edge of what is on it toward the light a band
    `rim` units in from its line lifted `rim_k` steps (`lit_px`), along the edge away from the light a band `deep`
    wide sunk `deep_k` steps (`shade_px`), and round all of it a line `lw` wide in the ink of what it borders (or
    `line`, a colour). 0 for any of them leaves it out."""
    full, s = layer._img, layer._s
    box_ = full.getchannel("A").getbbox()
    if box_ is None:
        return layer
    # worked on the part of the layer that has anything on it, and a margin past it as wide as the furthest reach
    pad = int(math.ceil((max(rim, deep) + lw + 1.0) * s)) + 4
    box_ = (max(0, box_[0] - pad), max(0, box_[1] - pad), min(full.width, box_[2] + pad), min(full.height, box_[3] + pad))
    img = full.crop(box_)
    a = img.getchannel("A")
    k = max(1, int(round(lw * s))) if lw else 0
    inner = a.filter(ImageFilter.MinFilter(2 * k + 1)) if k else a
    lx, ly = light
    if deep:
        r = (deep + lw) * s
        band = ImageChops.subtract(inner, _moved_a(a, lx * r, ly * r))
        img.paste(shade_px(img, deep_k), (0, 0), band)
    if rim:
        r = (rim + lw) * s
        band = ImageChops.subtract(inner, _moved_a(a, -lx * r, -ly * r))
        img.paste(lit_px(img, rim_k), (0, 0), band)
    if k:
        ring = ImageChops.subtract(a, inner)
        src = Image.new("RGBA", img.size, tuple(line) + (255,)) if line else ink_px(img)
        keep = img.getchannel("A")
        img.paste(src, (0, 0), ring)
        img.putalpha(keep)
    full.paste(img, box_[:2])
    return layer


def band(d, mask, toward, width, col):
    """On `d`, inside the region `mask` (a layer: `mask_of`, or one `lathe` or `done` returned), a band `width` units
    deep along its edge that faces `toward` (a direction on the screen), painted `col` (RGBA): a bevel of light along
    what faces the light, a bounce of light along the foot of what is in shade, the deep of ice low in a face."""
    a = mask._img.getchannel("A")
    r = width * d._s
    b = ImageChops.subtract(a, _moved_a(a, -toward[0] * r, -toward[1] * r))
    if col[3] < 255:
        b = b.point(lambda v: v * col[3] // 255)
    d._img.paste(Image.new("RGBA", d._img.size, tuple(col[:3]) + (255,)), (0, 0), b)


def done(d, fn, **kw):
    """A part drawn by fn(layer) on a layer of its own, finished whole (`finish`'s words) and laid on `d`. Returns
    the layer (`clip_to` draws on it)."""
    layer = d.sub()
    fn(layer)
    finish(layer, **kw)
    d.merge(layer)
    return layer


def tint(d, mask, rgb, mode="mul", a=1.0):
    """Over `d` where `mask` (a layer, or an L image at the layer's size) is opaque: every pixel multiplied by `rgb`
    (mode "mul": a shade that keeps the colours and the detail under it, darker) or screened with it ("screen": a
    light). `a` how much of it. Alpha kept. (The sprite quality pass, 2026-12-11: what lets a mass be drawn in its flat
    colours and its details first and lit whole after, as a painter shades over local colour.)"""
    img = d._img
    m = mask if isinstance(mask, Image.Image) else mask._img.getchannel("A")
    if a < 1.0:
        m = m.point(lambda v: int(v * a))
    solid = Image.new("RGBA", img.size, tuple(rgb[:3]) + (255,))
    keep = img.getchannel("A")
    out = ImageChops.multiply(img, solid) if mode == "mul" else ImageChops.screen(img, solid)
    img.paste(out, (0, 0), m)
    img.putalpha(keep)


def light_mass(d, mass, sh, hi=None, shade_rgb=(200, 192, 226), core_rgb=(170, 160, 206), reflect_rgb=None,
               lit_rgb=(96, 88, 60), spec_rgb=None, k=1.0):
    """Light a mass already drawn on `d` in its flat colours (`mass`: a layer whose opaque part is the mass, as
    `mask_of` gives): the crescent of it `sh` deep on its side from the light (a shift on the screen, as `cel` has it)
    multiplied by `shade_rgb`, the inner half of that by `core_rgb` again, its very edge screened with `reflect_rgb` (the
    ground's light thrown back up into it), and a crescent `hi` deep on its side to the light screened with `lit_rgb`
    (and `spec_rgb` in a narrower one: a metal's hot streak). Everything under it keeps its colour, a step down or up."""
    a = mass._img.getchannel("A") if not isinstance(mass, Image.Image) else mass
    s = d._s

    def cres(dx, dy):
        return ImageChops.subtract(a, _moved_a(a, dx * s, dy * s))
    tint(d, cres(-sh[0], -sh[1]), shade_rgb, a=k)
    if core_rgb:
        tint(d, cres(-sh[0] * 0.55, -sh[1] * 0.55), core_rgb, a=k)
    if reflect_rgb:
        tint(d, cres(-sh[0] * 0.16, -sh[1] * 0.16), reflect_rgb, mode="screen", a=k)
    if hi:
        if lit_rgb:
            tint(d, cres(hi[0], hi[1]), lit_rgb, mode="screen", a=k)
        if spec_rgb:
            tint(d, cres(hi[0] * 0.42, hi[1] * 0.42), spec_rgb, mode="screen", a=k)


# ---------------------------------------------------------------------------
# Rendering
# ---------------------------------------------------------------------------

def render(mark, frame=0):
    """A landmark's picture at SCALE texels a unit, and its glow's (None without one): its `frame`th, for one
    that moves."""
    mark.frame, mark.phase = frame, frame / float(max(1, mark.frames))
    s = SCALE * SS
    size = (mark.w * s, mark.h * s)
    img = Image.new("RGBA", size, CLEAR)
    d = MarkDraw(ImageDraw.Draw(img), s, img)
    gimg = Image.new("RGBA", size, CLEAR) if mark.glow else None
    g = MarkDraw(ImageDraw.Draw(gimg), s, gimg) if mark.glow else None
    mark.draw(d, g, mark)
    out = (mark.w * SCALE, mark.h * SCALE)
    base = add_contour(img.resize(out, Image.LANCZOS), scale=1)
    glow = None
    if gimg is not None:
        # a glow is light: soft at its edges, and only where the landmark is not in front of nothing at all
        glow = gimg.resize(out, Image.LANCZOS).filter(ImageFilter.GaussianBlur(0.8))
    return base, glow


def body_of(mark, base):
    """The part of the picture that hides whoever stands behind it, in units: what is opaque of it, down to
    its anchor's line (what is below that is at its feet, and hides nobody)."""
    if mark.body:
        return mark.body
    a = base.getchannel("A").point(lambda v: 255 if v > 128 else 0)
    box_ = a.getbbox()
    if box_ is None:
        return (0, 0, mark.w, mark.ay)
    x0, y0, x1, _ = box_
    return (x0 // SCALE, y0 // SCALE, -(-x1 // SCALE), mark.ay)


def render_all(mark):
    """Every frame of a landmark: [(picture, glow)], one for one that stands still. A frame of one that moves
    keeps its top and bottom rows clear, since the frames lie one over the other in its file and the game reads
    a little past a frame's edge."""
    out = [render(mark, f) for f in range(mark.frames)]
    mark.frame, mark.phase = 0, 0.0
    if mark.frames > 1:
        for f, (base, _) in enumerate(out):
            a = base.getchannel("A")
            edge = max(a.crop((0, 0, a.width, 4)).getextrema()[1], a.crop((0, a.height - 4, a.width, a.height)).getextrema()[1])
            assert edge < 24, f"{mark.kind}: frame {f} is drawn into its picture's top or bottom rows (leave two units clear)"
    return out


def save(mark, frames):
    """Its file: each frame the picture and, to its right, its glow if it has one; the frames one under the
    other."""
    os.makedirs(OUT, exist_ok=True)
    base = frames[0][0]
    across = 2 if frames[0][1] is not None else 1
    pic = Image.new("RGBA", (base.width * across, base.height * len(frames)), CLEAR)
    for f, (b, g) in enumerate(frames):
        pic.paste(b, (0, f * base.height))
        if g is not None:
            pic.paste(g, (base.width, f * base.height))
    pic.save(os.path.join(OUT, f"{mark.kind}.png"), optimize=True)


def load_zones():
    global _zone
    here = os.path.dirname(os.path.abspath(__file__))
    for z in ZONES:
        # a zone's wonders' landmarks, then its curios
        for module in (f"landmarks_{z}", f"curios_{z}"):
            if os.path.exists(os.path.join(here, f"{module}.py")):
                _zone = z
                importlib.import_module(module)
    _zone = None


def index_path():
    return os.path.join(OUT, "landmarks.json")


def read_index():
    """The landmarks the game knows, as the index says them: kind -> its entry. What the world's generator
    reads for where each stands (no Pillow)."""
    with open(index_path()) as f:
        return json.load(f)["landmarks"]


# ---------------------------------------------------------------------------
# The gallery
# ---------------------------------------------------------------------------

# The ground each zone's landmarks are looked at on: about what they stand on in the game
FLOORS = {"tundra": (236, 242, 250), "wildwood": (118, 190, 84), "archipelago": (244, 226, 174), "necropolis": (104, 134, 122),
          "citadel": (128, 206, 80), "colony": (196, 150, 110), "cinderlands": (150, 112, 108), "dunes": (238, 196, 120),
          "acropolis": (140, 200, 96), "hollow": (156, 138, 74), "tangle": (74, 150, 84), "aerie": (150, 196, 110),
          "shogunate": (140, 204, 100), "metropolis": (62, 66, 84), "arcanum": (124, 112, 184),
          "carnival": (70, 150, 92), "ironpeaks": (150, 128, 100), "reef": (220, 214, 196)}


# ...and what a curio that stands in a zone's water is looked at on: its sea, its lava, its cloud
WATERS = {"cinderlands": (232, 96, 40), "aerie": (236, 240, 248), "tangle": (38, 54, 60), "metropolis": (40, 60, 96),
          "necropolis": (52, 84, 110), "hollow": (60, 80, 110), "arcanum": (62, 52, 120), "carnival": (58, 92, 150),
          "ironpeaks": (64, 84, 98), "reef": (46, 128, 214)}


def _floor(mark, pad):
    """A floor of cells under and round a landmark, at SCALE: its footing tinted, what it passes over
    outlined, and where the anchor is."""
    W, H = (mark.w + 2 * pad) * SCALE, (mark.h + 2 * pad) * SCALE
    img = Image.new("RGBA", (W, H), (58, 66, 84, 255))
    d = ScaledDraw(ImageDraw.Draw(img), SCALE, img)
    ox, oy = pad + mark.ax, pad + mark.ay
    span = int((mark.w + mark.h + 4 * pad) / HW) + 2
    for y in range(-span, span):
        for x in range(-span, span):
            cx, cy = ox + (x - y) * HW, oy + (x + y) * HH
            if cx < -HW or cy < -HH or cx > mark.w + 2 * pad + HW or cy > mark.h + 2 * pad + HH:
                continue
            col = FLOORS.get(mark.zone, (126, 178, 96))
            if mark.curio and mark.curio["on"] == "water":
                col = WATERS.get(mark.zone, (74, 186, 240))
            if (x + y) % 2:
                col = tuple(int(c * 0.94) for c in col)
            if (x, y) in mark.cells:
                col = (176, 150, 120)
            elif (x, y) in mark.under:
                col = (150, 190, 210)
            d.polygon([(cx, cy - HH), (cx + HW, cy), (cx, cy + HH), (cx - HW, cy)], fill=col)
    return img, ox, oy


def _character():
    """A character to stand beside it, at SCALE: the wizard, facing us."""
    try:
        sheet = Image.open(os.path.join(ROOT, "sprites", "wizard.png")).convert("RGBA")
    except OSError:
        return None
    frame = sheet.crop((0, 0, 128, 128))
    size = 48 * SCALE
    return frame.resize((size, size), Image.LANCZOS)


def gallery(marks, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    who = _character()
    for mark in marks:
        base, glow = render(mark)
        pad = 60
        img, ox, oy = _floor(mark, pad)
        img.alpha_composite(base, (pad * SCALE, pad * SCALE))
        if glow is not None:
            # as the game lays it on at its brightest: added
            lit_ = Image.new("RGBA", img.size, (0, 0, 0, 0))
            lit_.paste(glow, (pad * SCALE, pad * SCALE))
            rgb = ImageChops.add(img.convert("RGB"), Image.composite(lit_.convert("RGB"), Image.new("RGB", img.size), lit_.getchannel("A")))
            img = rgb.convert("RGBA")
        d = ImageDraw.Draw(img)
        # its lights, as rings; what it throws, as crosses
        for l in mark.lights:
            x, y, r = (ox + l["x"]) * SCALE, (oy + l["y"]) * SCALE, l["w"] * 0.5 * SCALE
            col = tuple(int(255 * c) for c in l["rgb"])
            d.ellipse([x - r, y - r * 0.5, x + r, y + r * 0.5], outline=col, width=2)
            d.ellipse([x - 4, y - 4, x + 4, y + 4], fill=col)
        for e in mark.emit:
            x, y = (ox + e["x"]) * SCALE, (oy + e["y"]) * SCALE
            col = tuple(int(255 * c) for c in e["rgb"])
            d.line([x - 6, y, x + 6, y], fill=col, width=2)
            d.line([x, y - 6, x, y + 6], fill=col, width=2)
        # someone standing in front of it, two cells out from its anchor toward us, and someone beside it
        if who is not None:
            lx, ly = min(mark.cells, key=lambda c: (c[0] - c[1], -c[0] - c[1]))
            for (cx, cy) in ((1.5, 1.5), (lx - 1.3, ly + 1.3)):
                fx = (ox + (cx - cy) * HW) * SCALE
                fy = (oy + (cx + cy) * HH) * SCALE
                img.alpha_composite(who, (int(fx - who.width / 2), int(fy - who.height * 60 / 64)))
        bx0, by0, bx1, by1 = body_of(mark, base)
        d.rectangle([(pad + bx0) * SCALE, (pad + by0) * SCALE, (pad + bx1) * SCALE, (pad + by1) * SCALE], outline=(255, 255, 255, 90))
        img.save(os.path.join(out_dir, f"{mark.kind}.png"))
        moves = ""
        if mark.frames > 1:
            # one that moves: its frames side by side on its floor's colour, to see the turn
            frames = render_all(mark)
            floor = FLOORS.get(mark.zone, (126, 178, 96))
            if mark.curio and mark.curio["on"] == "water":
                floor = WATERS.get(mark.zone, (74, 186, 240))
            strip = Image.new("RGBA", (base.width * len(frames), base.height), floor + (255,))
            for f, (b, g) in enumerate(frames):
                strip.alpha_composite(b, (f * base.width, 0))
            strip.save(os.path.join(out_dir, f"{mark.kind}_frames.png"))
            moves = f", {mark.frames} frames at {mark.fps:g} a second ({mark.kind}_frames.png)"
        if mark.sway:
            moves += f", sways {mark.sway:g}"
        print(f"  {mark.kind}: {mark.w}x{mark.h} units, {mark.h / CHARACTER:.1f} characters tall, stands on {len(mark.cells)} cells{moves}")
    print(f"gallery in {out_dir}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--only", help="draw only these kinds (commas)")
    ap.add_argument("--gallery", help="write a picture of each here to look at, and nothing into sprites/")
    ap.add_argument("--zone", help="draw only these zones' (commas)")
    ap.add_argument("--curios", action="store_true", help="draw only the curios")
    args = ap.parse_args()
    load_zones()
    marks = list(LANDMARKS.values())
    if args.zone:
        marks = [m for m in marks if m.zone in args.zone.split(",")]
    if args.curios:
        marks = [m for m in marks if m.curio]
    partly = bool(args.only or args.zone or args.curios)
    if args.only:
        wanted = args.only.split(",")
        unknown = [k for k in wanted if k not in LANDMARKS]
        if unknown:
            ap.error(f"no landmark called {', '.join(unknown)} ({', '.join(LANDMARKS)})")
        marks = [LANDMARKS[k] for k in wanted]
    if args.gallery:
        gallery(marks, args.gallery)
        return
    index = {}
    if partly and os.path.exists(index_path()):
        index = read_index()
    for mark in marks:
        frames = render_all(mark)
        base, glow = frames[0]
        mark.body = body_of(mark, base)
        save(mark, frames)
        print(f"sprites/landmarks/{mark.kind}.png: {base.width}x{base.height}{' and its glow' if glow else ''}"
              f"{f', {len(frames)} frames' if len(frames) > 1 else ''}")
    # the index is every landmark there is, in the order they were registered: a kind not drawn this run keeps
    # the entry it had
    entries = {}
    for kind, mark in LANDMARKS.items():
        entries[kind] = mark.json() if (mark in marks or kind not in index) else index[kind]
    with open(index_path(), "w") as f:
        json.dump({"scale": SCALE, "landmarks": entries}, f, indent=1)
        f.write("\n")
    print(f"wrote {index_path()} ({len(entries)} landmarks)")
    # what each zone's come to in graphics memory while it is the zone drawn (LandmarkSprites: a texture a kind,
    # its two halvings a third as much again)
    for zone in ZONES:
        its = [e for e in entries.values() if e.get("zone") == zone]
        if its:
            texels = sum(e["w"] * e["h"] * SCALE * SCALE * (2 if "glow" in e else 1) * e.get("frames", 1) for e in its)
            mb = texels * 4 * 4 / 3 / 1e6
            curios = [e for e in its if "curio" in e]
            ctexels = sum(e["w"] * e["h"] * SCALE * SCALE * (2 if "glow" in e else 1) * e.get("frames", 1) for e in curios)
            print(f"  {zone}: {len(its)} landmarks, {mb:.1f} MB of textures"
                  f"{f' ({len(curios)} of them curios, {ctexels * 4 * 4 / 3 / 1e6:.1f} MB)' if curios else ''}"
                  f"{' (over ZONE_MB: draw them smaller)' if mb > ZONE_MB else ''}")


if __name__ == "__main__":
    main()
