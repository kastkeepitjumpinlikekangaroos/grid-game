#!/usr/bin/env python3
"""The world's wildlife (design/mmo.md, *Wildlife*; client/render `Wildlife`): the small creatures of the MMO's
zones, which are nothing to the game and are there to be seen moving: rabbits that bolt, birds that take off,
butterflies, crabs, frogs, ducks on a pond, a fish leaping. One sheet, `sprites/wildlife.png`, a row a look (a
creature in one zone's colours) and a column a pose, and `sprites/wildlife.json`, which says which row each look
is and which columns are its poses standing, moving, flying and dipping: the client reads both.

    python3 scripts/generate_wildlife.py                   # -> sprites/wildlife.png, sprites/wildlife.json
    python3 scripts/generate_wildlife.py --gallery /tmp/w  # look at them: every pose three times the size, and every
                                                           # look at the game's own size beside a character on the
                                                           # grounds it lives on (--only rabbit,crab for a few)

Requires Pillow. A cell is CELL units square (the world's units: a character's 64-unit frame is drawn 48 across on
the game's canvas and a wildlife cell 24, so a unit here is a third bigger than a character's), written at SCALE
texels a unit; a creature faces right (the client turns it over), and stands on the line FOOT down its cell, the
middle of its cell across. What flies is drawn from above about the cell's middle (the client turns it the way it
flies). In the game's hand (sprite_base, and the pets' `part`): a flat fill, one hard shadow band down and right, a
rim of light up and left, a gloss on what is round, inked in its own hue and ringed as the characters are; chibi:
a big head and a big glossy eye with its catchlights.

**Three texels a unit** (the tiles' and characters' two, half as many again): the game draws a unit of a creature
its kind's `size` (about 1.2) canvas pixels across, which at High on a HiDPI screen at the camera's widest is about
four of the screen's: at two texels a unit the sheet was blown up near twice there, soft beside everything else
(scripts/CLAUDE.md, *Wildlife*).

**A pose's list is a sequence, not a set**: the client takes a creature's beat round its pose's list, so a list
says how long each picture is held. At rest a hopper's and a flock's beat goes IDLE_BEATS a second (client
`Wildlife.IdleBeats`), so their `idle` lists are their life at rest in quarter seconds (a rabbit sits, flicks an ear,
sits up to look about); a hopper's run is four beats a stride (`move`, push, stretch, gather, land).
"""

import argparse
import json
import math
import os
import random
import sys

from PIL import Image, ImageChops, ImageDraw, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sprite_base import (CLEAR, Ell, Limb, Poly, RRect, ScaledDraw, add_contour, arc_pts, bez, ink, lit,  # noqa: E402
                         mix, shade, stroke)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CELL = 24          # units a cell is across and down
SCALE = 3          # texels a unit (the module's docstring)
SS = 4             # drawn this many times as big again and resampled down
COLS = 7           # poses a row has room for
FOOT = 19.0        # where a creature stands in its cell, down it
MID = 12.0         # ...and across it
IDLE_BEATS = 4     # beats a second of a hopper's and a flock's life at rest (client Wildlife.IdleBeats)

LW = 0.72          # a creature's outline, in units
LW_IN = 0.42       # a line inside it

WHITE = (252, 252, 248)
EYE = (30, 24, 40)
SHINE = (255, 255, 255)
PINK = (250, 150, 170)
BEAK = (250, 182, 60)
BLUSH = (255, 120, 150)
FOAM = (255, 255, 255)

LOOKS = []         # (name, fn, poses dict, palette), in the sheet's order


def also(name, fn, poses, **pal):
    """Register a look: `fn` draws column `f` of it on `d` in the colours `pal`; `poses` says which columns are its
    poses (`idle`, `move`, `fly`, `dip`: each a sequence the client's beat goes round)."""
    LOOKS.append((name, fn, poses, pal))


def seq(*runs):
    """A pose's list from (column, beats) runs: seq((0, 12), (1, 2)) is twelve beats of column 0, then two of 1."""
    out = []
    for (c, n) in runs:
        out += [c] * n
    return out


# -- The kit -----------------------------------------------------------------------------------------------------

def oval(cx, cy, rx, ry, deg=0.0, n=None):
    """An ellipse about (cx, cy), turned `deg` (clockwise on the screen)."""
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    return Poly([(cx + x * c - y * s, cy + x * s + y * c) for (x, y) in arc_pts(0, 0, rx, ry, 0, 360, n)[:-1]])


def turned(pts, cx, cy, deg, sx=1.0, sy=1.0, dx=0.0, dy=0.0):
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    out = []
    for (x, y) in pts:
        x, y = (x - cx) * sx, (y - cy) * sy
        out.append((cx + x * c - y * s + dx, cy + x * s + y * c + dy))
    return out


def curve(*pts, n=6):
    """A smooth line through control points: quadratic pieces between the midpoints of its legs."""
    if len(pts) < 3:
        return list(pts)
    out = [pts[0]]
    for i in range(1, len(pts) - 1):
        a = pts[0] if i == 1 else ((pts[i - 1][0] + pts[i][0]) / 2, (pts[i - 1][1] + pts[i][1]) / 2)
        b = pts[-1] if i == len(pts) - 2 else ((pts[i][0] + pts[i + 1][0]) / 2, (pts[i][1] + pts[i + 1][1]) / 2)
        out += bez(a, pts[i], b, n)[1:]
    return out


def spline(pts, closed=True, n=6):
    """A smooth line through every one of `pts` (Catmull-Rom), round and back to the first if `closed`."""
    m = len(pts)
    out = []
    last = m if closed else m - 1
    for i in range(last):
        p0 = pts[(i - 1) % m] if (closed or i > 0) else pts[0]
        p1, p2 = pts[i], pts[(i + 1) % m]
        p3 = pts[(i + 2) % m] if (closed or i + 2 < m) else pts[-1]
        for j in range(n):
            t = j / float(n)
            t2, t3 = t * t, t * t * t
            out.append(tuple(0.5 * (2 * p1[c] + (-p0[c] + p2[c]) * t + (2 * p0[c] - 5 * p1[c] + 4 * p2[c] - p3[c]) * t2 +
                                    (-p0[c] + 3 * p1[c] - 3 * p2[c] + p3[c]) * t3) for c in (0, 1)))
    if not closed:
        out.append(pts[-1])
    return out


def taper(pts, w0, w1):
    """Widths along a line of points, from `w0` at its first to `w1` at its last."""
    n = max(1, len(pts) - 1)
    return [w0 + (w1 - w0) * i / n for i in range(len(pts))]


def _ring(layer, colour, lw):
    """The line round a layer's whole silhouette, inside it, `lw` units wide (worked out on the alpha, so several
    shapes drawn as one mass have one line round them and none across their seams)."""
    img = layer._img
    a = img.getchannel("A")
    box = a.getbbox()
    if box is None:
        return
    k = max(1, int(round(lw * layer._s)))
    pad = k + 2
    box = (max(0, box[0] - pad), max(0, box[1] - pad), min(img.width, box[2] + pad), min(img.height, box[3] + pad))
    sub = a.crop(box).point(lambda v: 255 if v > 127 else 0)
    inner = sub
    for _ in range(k):
        inner = inner.filter(ImageFilter.MinFilter(3))
    ring = ImageChops.subtract(sub, inner)
    img.paste(Image.new("RGBA", (box[2] - box[0], box[3] - box[1]), tuple(colour) + (255,)), box[:2], ring)


def mass(d, shapes, col, patches=(), sh=(0.7, 0.7), hi=(0.35, 0.35), lw=LW, tone=None, hi_tone=None, gloss=None,
         line=True, line_col=None, alpha=255):
    """A part of a creature: one shape or several drawn as one mass. Its colour flat, its shadow band down and right
    (the mass less itself pushed `sh` toward the light), a rim of light up and left (`hi`), `patches` (shape, colour)
    clipped to it and shaded in its band (a belly, a bib, spots), a soft `gloss` (x, y, rx, ry) on a round thing,
    and one line round it all in its own hue."""
    if isinstance(shapes, Poly):
        shapes = [shapes]
    fill = col if alpha == 255 else tuple(col) + (alpha,)
    m = d.sub()
    for s in shapes:
        s.draw(m, fill=fill)
    band = None
    if sh:
        band = d.sub()
        for s in shapes:
            s.draw(band, fill=(255, 255, 255))
        for s in shapes:
            s.shift(-sh[0], -sh[1]).draw(band, fill=CLEAR)
        t = d.sub()
        dark = tone or shade(col)
        for s in shapes:
            s.draw(t, fill=dark if alpha == 255 else tuple(dark) + (alpha,))
        m.merge(t, clip=band)
    if hi:
        h = d.sub()
        light = hi_tone or lit(col, 0.9)
        for s in shapes:
            s.draw(h, fill=light if alpha == 255 else tuple(light) + (alpha,))
        for s in shapes:
            s.shift(hi[0], hi[1]).draw(h, fill=CLEAR)
        m.merge(h)
    for (p, pc) in patches:
        layer = d.sub()
        p.draw(layer, fill=pc)
        if band is not None:
            dk = d.sub()
            p.draw(dk, fill=shade(pc))
            layer.merge(dk, clip=band)
        m.merge(layer, clip=m)
    if gloss:
        gx, gy, grx, gry = gloss
        g = d.sub()
        Ell(gx, gy, grx, gry).draw(g, fill=lit(col, 1.8) + (160,))
        m.merge(g, clip=m)
    if line:
        _ring(m, line_col or ink(col), lw)
    d.merge(m)


def eye(d, x, y, r, shut=False, iris=None, col=EYE):
    """A creature's eye: round, dark and glossy, a big catchlight up and left toward the light and a fleck down and
    right; `iris` a ring of colour round its foot (a frog's gold, a bat's). Shut, a soft arc."""
    if shut:
        stroke(d, bez((x - r * 1.05, y - r * 0.1), (x, y + r * 0.75), (x + r * 1.05, y - r * 0.1), 6), r * 0.55, col)
        return
    Ell(x, y, r, r * 1.1).draw(d, fill=col)
    if iris:
        layer = d.sub()
        Ell(x, y + r * 0.45, r * 0.95, r * 0.6).draw(layer, fill=iris)
        Ell(x, y + r * 0.05, r * 0.52, r * 0.62).draw(layer, fill=col)
        mask = d.sub()
        Ell(x, y, r, r * 1.1).draw(mask, fill=(255, 255, 255))
        d.merge(layer, clip=mask)
    Ell(x - r * 0.3, y - r * 0.36, r * 0.44, r * 0.42).draw(d, fill=SHINE)
    Ell(x + r * 0.38, y + r * 0.42, r * 0.17, r * 0.17).draw(d, fill=SHINE)


def blush(d, x, y, rx=0.9, ry=0.45, a=120):
    Ell(x, y, rx, ry).draw(d, fill=BLUSH + (a,))


def drops(d, pts, r=0.42):
    """Water flung off something: a drop at each point, lit."""
    for (x, y, k) in pts:
        Ell(x, y, r * k, r * k * 1.15).draw(d, fill=(214, 238, 255), outline=(80, 132, 186), width=0.26)
        Ell(x - r * k * 0.3, y - r * k * 0.35, r * k * 0.32, r * k * 0.32).draw(d, fill=SHINE)


# -- Hoppers: a rabbit, and the hares --------------------------------------------------------------------------------

# columns: sitting (0), sitting with an ear flicked and its eyes shut (1), sat up on its haunches to look about (2),
# and a hop (3 push, 4 stretched out, 5 gathered, 6 landing)
RABBIT = dict(idle=seq((0, 12), (1, 2), (0, 10), (2, 6), (0, 6), (1, 1), (0, 4)), move=[3, 4, 5, 6])


def _ear(d, base, mid, tip, fur, inner, wide=1.15, far=False, tips=None):
    col = shade(fur, 0.7) if far else fur
    shape = Limb([base, mid, tip], [wide * 0.85, wide, wide * 0.55])
    pats = []
    if inner and not far:
        ix, iy = (base[0] + mid[0]) / 2, (base[1] + mid[1]) / 2
        pats.append((Limb([(ix, iy), mid, ((mid[0] + tip[0]) / 2, (mid[1] + tip[1]) / 2)], [wide * 0.4, wide * 0.5, wide * 0.3]),
                     inner))
    if tips:
        pats.append((oval(tip[0], tip[1], wide * 0.9, wide * 1.4, math.degrees(math.atan2(tip[1] - mid[1], tip[0] - mid[0])) + 90),
                     tips))
    mass(d, shape, col, patches=pats, sh=(0.35, 0.35), hi=(0.25, 0.25) if not far else None, lw=LW * 0.85)


def _head(d, hx, hy, fur, belly, rx=3.2, ry=2.85, shut=False, deg=0.0, nose=PINK):
    """A rabbit's head about (hx, hy), facing right: its muzzle and cheek in its belly colour, a big eye, a nose."""
    mass(d, oval(hx, hy, rx, ry, deg), fur,
         patches=[(oval(hx + rx * 0.5, hy + ry * 0.42, rx * 0.55, ry * 0.48, deg), belly)],
         sh=(0.55, 0.55), hi=(0.3, 0.3), gloss=(hx - rx * 0.35, hy - ry * 0.5, rx * 0.4, ry * 0.22))
    a = math.radians(deg)

    def at(u, v):
        return (hx + u * math.cos(a) - v * math.sin(a), hy + u * math.sin(a) + v * math.cos(a))
    ex, ey = at(rx * 0.28, -ry * 0.18)
    eye(d, ex, ey, 0.95, shut=shut)
    nx, ny = at(rx * 0.97, ry * 0.12)
    Ell(nx, ny, 0.45, 0.36).draw(d, fill=nose)
    bx, by = at(rx * 0.35, ry * 0.5)
    blush(d, bx, by)


def rabbit(d, f, p):
    fur, belly, tail = p["fur"], p["belly"], p.get("tail", WHITE)
    inner, tips = p.get("inner", PINK), p.get("tips")
    ear = p.get("ear", 1.0)          # how long its ears are (a sand hare's are longer)
    x, y = MID, FOOT
    if f <= 2:
        up = f == 2
        # its scut of a tail, behind it all
        mass(d, [Ell(x - 5.4, y - 4.6 - (1.4 if up else 0), 1.5, 1.4), Ell(x - 6.2, y - 3.8 - (1.4 if up else 0), 1.1, 1.1),
                 Ell(x - 5.0, y - 3.6 - (1.4 if up else 0), 1.2, 1.1)], tail, sh=(0.3, 0.3), hi=None, lw=LW * 0.7,
             tone=mix(tail, fur, 0.18), line_col=mix(ink(fur), ink(tail), 0.4))
        hx, hy = (x + 3.0, y - 9.0) if up else (x + 3.6, y - 7.6)
        # the far ear, behind the head
        ftip = (hx - 2.6 * ear, hy - 7.0 * ear) if not up else (hx - 2.4 * ear, hy - 6.4 * ear)
        _ear(d, (hx - 0.9, hy - 1.8), (hx - 1.6 * ear, hy - 4.6 * ear), ftip, fur, None, far=True, tips=tips)
        if up:
            # sat up on its haunches: the body upright, its forepaws tucked at its chest
            mass(d, [oval(x - 1.0, y - 3.5, 4.3, 3.5), oval(x + 1.2, y - 6.0, 3.1, 3.8, 12)], fur,
                 patches=[(oval(x + 2.4, y - 5.0, 1.7, 3.2, 10), belly)], gloss=(x - 2.4, y - 5.6, 1.5, 0.8))
            mass(d, oval(x + 0.2, y - 0.8, 3.0, 0.95), fur, patches=[(oval(x + 2.2, y - 0.6, 1.2, 0.6), belly)],
                 sh=(0.3, 0.3), hi=None)
            mass(d, Limb([(x + 2.6, y - 6.6), (x + 3.8, y - 5.4)], [0.75, 0.6]), belly, sh=None, hi=None, lw=LW_IN)
        else:
            # sitting: a round haunch, a chest under its chin, the long hind foot along the ground
            mass(d, [oval(x - 1.4, y - 4.0, 4.6, 3.9), oval(x + 1.8, y - 3.6, 2.8, 3.4)], fur,
                 patches=[(oval(x + 2.8, y - 2.8, 1.7, 2.7), belly)], gloss=(x - 2.6, y - 6.2, 1.6, 0.8))
            mass(d, oval(x - 0.6, y - 0.75, 3.4, 0.95), fur, patches=[(oval(x + 1.6, y - 0.55, 1.4, 0.6), belly)],
                 sh=(0.3, 0.3), hi=None)
            for px in (x + 3.0, x + 4.4):
                mass(d, oval(px, y - 0.7, 0.85, 0.75), belly, sh=None, hi=None, lw=LW_IN)
        _head(d, hx, hy, fur, belly, shut=f == 1)
        # the near ear, over the head: flicked over at its middle (1)
        if f == 1:
            _ear(d, (hx - 0.2, hy - 2.0), (hx - 0.9 * ear, hy - 5.0 * ear), (hx + 1.4, hy - 6.4 * ear), fur, inner, tips=tips)
        else:
            ntip = (hx - 1.0 * ear, hy - 7.6 * ear) if not up else (hx - 0.9 * ear, hy - 6.8 * ear)
            _ear(d, (hx - 0.1, hy - 2.0), (hx - 0.4 * ear, hy - 5.0 * ear), ntip, fur, inner, tips=tips)
        return
    # the hop: (3) pushing off, hind legs out behind; (4) stretched out; (5) gathered, legs under it; (6) landing
    k = f - 3
    tilt = (-14.0, -4.0, 2.0, 16.0)[k]
    bx, by = x - 0.4, y - (4.6, 5.6, 5.4, 4.6)[k]
    blen, bh = (5.0, 5.8, 4.5, 4.8)[k], (3.2, 2.8, 3.5, 3.1)[k]
    a = math.radians(tilt)

    def at(u, v):
        return (bx + u * math.cos(a) - v * math.sin(a), by + u * math.sin(a) + v * math.cos(a))
    hx, hy = at(blen + 1.2, -2.0)
    hy += (0.0, 0.4, 0.0, 0.6)[k]
    # the far legs, behind
    if k == 0:
        hind = [at(-2.4, 1.6), (x - 6.2, y - 1.8), (x - 8.2, y - 0.9)]
        front = [at(3.0, 2.0), (x + 6.6, y - 2.4), (x + 8.2, y - 2.0)]
    elif k == 1:
        hind = [at(-2.8, 1.2), (x - 6.8, y - 3.8), (x - 8.8, y - 3.6)]
        front = [at(3.6, 1.8), (x + 6.8, y - 3.6), (x + 8.6, y - 3.2)]
    elif k == 2:
        hind = [at(-1.2, 2.2), (x + 1.4, y - 2.0), (x + 3.4, y - 1.4)]
        front = [at(3.0, 2.4), (x + 1.8, y - 1.4), (x + 0.4, y - 1.0)]
    else:
        hind = [at(-2.6, 0.8), (x - 6.0, y - 6.4), (x - 7.8, y - 7.4)]
        front = [at(3.4, 2.2), (x + 5.6, y - 1.0), (x + 6.8, y - 0.4)]
    far = shade(fur, 0.7)
    mass(d, Limb([(px + 0.6, py - 0.3) for (px, py) in front], [0.9, 0.75, 0.7]), far, sh=None, hi=None, lw=LW * 0.8)
    _ear(d, (hx - 1.0, hy - 1.6), (hx - 3.6 * ear, hy - 3.0 * ear), (hx - 6.4 * ear, hy - 2.6 * ear + (0, 1.0, -0.6, -1.2)[k]),
         fur, None, far=True, tips=tips)
    # the tail and the body, the near hind leg's great thigh on it
    tx, ty = at(-blen - 0.4, -0.6)
    mass(d, [Ell(tx, ty, 1.4, 1.3), Ell(tx - 0.7, ty + 0.6, 1.0, 1.0)], tail, sh=(0.3, 0.3), hi=None, lw=LW * 0.7,
         tone=mix(tail, fur, 0.18), line_col=mix(ink(fur), ink(tail), 0.4))
    mass(d, oval(bx, by, blen, bh, tilt), fur, patches=[(oval(*at(1.6, bh * 0.75), blen * 0.6, bh * 0.45, tilt), belly)],
         gloss=(*at(-0.8, -bh * 0.55), blen * 0.45, 0.7))
    thigh = at(-blen * 0.45, 0.4)
    mass(d, [oval(thigh[0], thigh[1], 2.7, 2.2, tilt), Limb(hind, [1.5, 1.1, 1.0])], fur, sh=(0.45, 0.45), hi=(0.25, 0.25),
         patches=[(Ell(hind[-1][0], hind[-1][1] + 0.3, 1.2, 0.8), belly)])
    mass(d, Limb(front, [1.0, 0.85, 0.8]), fur, sh=(0.3, 0.3), hi=None, lw=LW * 0.85,
         patches=[(Ell(front[-1][0], front[-1][1] + 0.3, 0.9, 0.7), belly)])
    _head(d, hx, hy, fur, belly, deg=tilt * 0.5)
    # the near ear laid back along its back as it runs
    _ear(d, (hx - 0.4, hy - 1.9), (hx - 3.2 * ear, hy - 3.6 * ear), (hx - 6.2 * ear, hy - 3.6 * ear + (0, 1.0, -0.8, -1.4)[k]),
         fur, inner, tips=tips)


also("rabbit", rabbit, RABBIT, fur=(184, 136, 96), belly=(244, 226, 200))
also("hare_snow", rabbit, RABBIT, fur=(246, 248, 252), belly=(255, 255, 255), tips=(70, 70, 86), inner=(250, 186, 196))
also("hare_sand", rabbit, RABBIT, fur=(218, 178, 120), belly=(248, 232, 198), ear=1.16)
also("rabbit_dusk", rabbit, RABBIT, fur=(124, 102, 98), belly=(200, 178, 168), inner=(226, 140, 150))


# -- Birds: one that pecks about on the ground and takes off -------------------------------------------------------------

# columns: standing (0), pecking at the ground (1), its head up singing (2); flying, seen from above (3 wings out
# and down, 4 at the foot of the beat, 5 folded coming up, 6 at the top)
BIRD = dict(idle=seq((0, 3), (1, 2), (0, 1), (1, 2), (0, 4), (2, 3), (0, 2), (1, 3), (0, 5), (1, 1), (0, 2)),
            move=[0], fly=[3, 4, 5, 6])


def _tail_fan(d, root, ang, length, spread, col, n=3, tips=None):
    """A tail of `n` feathers from `root`, pointing `ang` degrees, fanned `spread` degrees."""
    feathers = []
    for i in range(n):
        t = (i / (n - 1) - 0.5) if n > 1 else 0.0
        a = math.radians(ang + t * spread)
        tip = (root[0] + math.cos(a) * length, root[1] + math.sin(a) * length)
        feathers.append(Limb([root, tip], [0.75, 0.75]))
    mass(d, feathers, col, sh=(0.35, 0.35), hi=None, lw=LW * 0.85, patches=[] if not tips else
         [(Ell(root[0] + math.cos(math.radians(ang)) * length, root[1] + math.sin(math.radians(ang)) * length, 1.3, 1.6), tips)])


def _bird_head(d, hx, hy, r, body, beak, cap=None, deg=0.0, open_=False, shut=False, ring=None, crest=None):
    if crest:
        mass(d, [Limb([(hx - 0.4, hy - r * 0.7), (hx - 1.6, hy - r - 1.6)], [0.6, 0.3]),
                 Limb([(hx - 1.0, hy - r * 0.5), (hx - 2.6, hy - r - 0.8)], [0.5, 0.25])], crest, sh=None, hi=None, lw=LW_IN)
    pats = []
    if cap:
        pats.append((oval(hx - r * 0.2, hy - r * 0.75, r * 1.0, r * 0.62, deg), cap))
    if ring:
        pats.append((oval(hx + r * 0.25, hy - r * 0.12, r * 0.55, r * 0.55), ring))
    mass(d, Ell(hx, hy, r, r * 0.96), body, patches=pats, sh=(0.5, 0.5), hi=(0.3, 0.3),
         gloss=(hx - r * 0.35, hy - r * 0.5, r * 0.42, r * 0.22))
    a = math.radians(deg)
    ux, uy = math.cos(a), math.sin(a)
    # the beak: an upper and a lower half, apart when it sings
    bx, by = hx + ux * r * 0.86, hy + uy * r * 0.86 + 0.15
    ln = r * 0.85
    gap = 0.55 if open_ else 0.0
    up = [(bx - uy * 0.75, by + ux * -0.75), (bx + ux * ln - uy * gap * 0.5, by + uy * ln - gap * 0.6), (bx, by + 0.05)]
    lo = [(bx, by + 0.05), (bx + ux * ln * 0.82 + uy * gap * 0.3, by + uy * ln * 0.82 + gap * 0.6), (bx + uy * 0.55, by + 0.6)]
    mass(d, Poly(lo), shade(beak, 0.5), sh=None, hi=None, lw=LW_IN)
    mass(d, Poly(up), beak, sh=None, hi=None, lw=LW_IN)
    eye(d, hx + ux * r * 0.22 - uy * 0.1, hy - r * 0.18 + uy * r * 0.2, 0.78, shut=shut)


def bird(d, f, p):
    body, wing, breast, beak = p["body"], p["wing"], p.get("breast", p["body"]), p.get("beak", BEAK)
    legs, tips, cap = p.get("legs", mix(beak, (110, 80, 70), 0.45)), p.get("tips"), p.get("cap")
    long_tail = p.get("long_tail", 0.0)
    x, y = MID, FOOT
    if f <= 2:
        # on the ground, side on: (0) standing, (1) its head down pecking and its tail up, (2) its head up, singing
        tilt = (-10.0, 24.0, -20.0)[f]
        bx, by = x - 0.4, y - 4.6 + (0.4 if f == 1 else 0.0)
        a = math.radians(tilt)

        def at(u, v):
            return (bx + u * math.cos(a) - v * math.sin(a), by + u * math.sin(a) + v * math.cos(a))
        # legs, under it all
        for lx in (-0.5, 0.8):
            top = at(lx, 2.0)
            foot = (x + lx + 0.3, y - 0.2)
            stroke(d, [top, foot], 0.5, ink(legs))
            stroke(d, [foot, (foot[0] + 1.0, foot[1])], 0.42, ink(legs))
        _tail_fan(d, at(-3.0, -0.4), 180 + tilt - 28 + (14 if f == 1 else 0), 4.2 + long_tail, 26, wing, tips=None)
        mass(d, oval(bx, by, 4.0, 3.2, tilt), body, patches=[(oval(*at(1.6, 1.4), 2.6, 2.2, tilt), breast)],
             gloss=(*at(-0.6, -2.0), 1.6, 0.6))
        # the folded wing: coverts, a light bar, the long feathers to a point behind
        w0 = at(1.6, -1.6)
        wpts = curve(w0, at(0.2, -2.6), at(-3.2, -1.6), at(-5.0, 0.2), n=5) + curve(at(-5.0, 0.2), at(-2.6, 1.4), at(0.6, 1.0), w0, n=5)[1:]
        bar = [at(-0.6, -1.9), at(-1.2, 0.9)]
        mass(d, Poly(wpts), wing, patches=[(Limb(bar, [0.5, 0.5]), lit(wing, 1.2))] + ([(Poly([at(-2.6, -2.0), at(-5.4, 0.2), at(-2.2, 1.4)]), tips)] if tips else []),
             sh=(0.4, 0.4), hi=(0.25, 0.25))
        for (u, v) in ((-1.8, -0.6), (-3.0, -0.1)):
            stroke(d, [at(u, v), at(u - 1.4, v + 0.8)], 0.3, ink(wing))
        hx, hy = at(4.2, -3.0) if f != 1 else at(4.6, 0.4)
        if f == 1:
            hx, hy = x + 4.8, y - 2.4
        _bird_head(d, hx, hy, 2.7, body, beak, cap=cap, deg=(0.0, 58.0, -28.0)[f], open_=f == 2, shut=f == 2,
                   ring=p.get("ring"), crest=p.get("crest"))
        return
    # flying, seen from above, head to the right (the client turns it the way it flies): (3) its wings out wide, (4)
    # beating down and back, (5) folded back along it as it brings them up, (6) coming up and forward
    k = f - 3
    x, y = MID - 0.4, MID
    span, sweep, chord, fwd = ((8.6, 1.4, 3.6, 1.4), (6.8, 3.0, 3.0, 0.8), (4.6, 5.2, 2.4, 0.2), (6.6, 0.0, 3.0, 1.8))[k]
    _tail_fan(d, (x - 2.8, y), 180, 3.8 + long_tail, 46 if k != 2 else 30, wing, n=4)
    for side in (-1, 1):
        _top_wing(d, x, y, side, span, sweep, chord, wing, fwd=fwd, tips=tips, under=k == 2)
    _top_body(d, x, y, body, breast, beak, cap=cap)


def resample(pts, n):
    """`n` + 1 points evenly spaced along a line of points."""
    seg = [math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(pts, pts[1:])]
    total = sum(seg) or 1.0
    out, i, acc = [pts[0]], 0, 0.0
    for j in range(1, n):
        want = total * j / n
        while i < len(seg) - 1 and acc + seg[i] < want:
            acc += seg[i]
            i += 1
        t = (want - acc) / (seg[i] or 1.0)
        a, b = pts[i], pts[i + 1]
        out.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
    out.append(pts[-1])
    return out


def _top_wing(d, x, y, side, span, sweep, chord, col, fwd=1.2, tips=None, fingers=0, finger_len=2.2, under=False,
              dark=None, pointed=False):
    """A wing seen from above, out to `side` of a body along x with its head to +x: from its root out to a wrist
    `fwd` forward of it and on to a tip `sweep` back, `span` out; its trailing edge scalloped by its feathers, or
    broken into `fingers` (a raptor's spread primaries); a band of lighter coverts along its leading edge; `tips` the
    colour of its tip (a gull's), `dark` of its trailing feathers (a crane's)."""
    s = side
    rf, rb = (x + 1.0, y + s * 0.9), (x - chord + 0.6, y + s * 0.9)
    wrist = (x + 1.0 + fwd, y + s * span * 0.46)
    tip = (x - sweep, y + s * span)
    lead = curve(rf, (x + 1.3 + fwd, y + s * span * 0.2), wrist, (x - sweep * 0.45 + 0.9, y + s * span * 0.84), tip, n=4)
    tip_back = 0.0 if pointed else chord * 0.32
    base = curve(tip, (x - sweep - tip_back, y + s * span * 0.84), (x - chord - 0.3 - sweep * 0.35, y + s * span * 0.42), rb, n=5)
    cx_ = sum(p[0] for p in lead + base) / len(lead + base)
    cy_ = sum(p[1] for p in lead + base) / len(lead + base)
    trail = []
    marks = resample(base, 8)
    for a, b in zip(marks, marks[1:]):
        mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        ux, uy = cx_ - mx, cy_ - my
        ln = math.hypot(ux, uy) or 1.0
        trail += [a, (mx + ux / ln * 0.5, my + uy / ln * 0.5)]
    trail.append(marks[-1])
    shapes = [Poly(lead + trail[1:])]
    if fingers:
        # the primaries spread like fingers past the tip, each its own feather
        for j in range(fingers):
            t = (j + 0.5) / fingers
            bx_, by_ = resample(base, 10)[min(3, int(t * 4))]
            ang = math.atan2(s * (1.0 - 0.75 * t), -0.25 - 1.1 * t)
            ex_, ey_ = bx_ + math.cos(ang) * finger_len * (1.0 - 0.25 * t), by_ + math.sin(ang) * finger_len * (1.0 - 0.25 * t)
            shapes.append(Limb([(bx_ - math.cos(ang) * 1.2, by_ - math.sin(ang) * 1.2), (ex_, ey_)], [0.62, 0.42]))
    colour = lit(col, 0.5) if under else col
    pats = [(Limb(curve((x + 0.9, y + s * 1.2), (wrist[0] - 0.4, wrist[1]), (x - sweep * 0.55 + 0.2, y + s * span * 0.8), n=4),
                  [0.9, 0.9, 0.85, 0.75, 0.7, 0.62, 0.55, 0.5, 0.45]), lit(colour, 0.9))]
    if dark:
        pats.append((Poly(base + [(x - chord * 0.2, y + s * 0.9), (x - sweep * 0.55 - chord * 0.1, y + s * span * 0.62),
                                  (x - sweep * 0.9, y + s * span * 0.9)]), dark))
    if tips:
        pats.append((oval(tip[0] - chord * 0.25, tip[1] - s * span * 0.1, max(1.6, chord * 0.75), span * 0.3), tips))
    mass(d, shapes, colour, patches=pats, sh=(0.5, 0.5 * s), hi=(0.3, 0.3), lw=LW * 0.9)
    # a line or two between its coverts and its long feathers
    for t in (0.35, 0.65):
        a = (x - chord * 0.35 - sweep * t * 0.6, y + s * (1.4 + (span - 2.0) * t))
        stroke(d, [a, (a[0] - chord * 0.45, a[1] + s * 0.2)], 0.24, ink(colour))


def _top_body(d, x, y, body, breast, beak, cap=None, head=None, r=1.85):
    """A bird's body seen from above, its head to +x: plump, a round head, two eyes and its beak."""
    head = head or body
    mass(d, [oval(x - 0.4, y, 3.5, 2.2), Ell(x + 2.9, y, r, r * 0.95)], body,
         patches=[(oval(x + 0.6, y + 1.0, 2.4, 1.0), breast)] + ([(Ell(x + 3.0, y, r * 0.95, r * 0.9), head)] if head != body else []),
         sh=(0.5, 0.5), hi=(0.3, 0.3), gloss=(x - 0.6, y - 1.0, 1.8, 0.45))
    if cap:
        mass(d, oval(x + 2.8, y - 0.1, 1.3, 1.0), cap, sh=None, hi=None, lw=LW_IN)
    mass(d, Poly([(x + 2.9 + r * 0.8, y - 0.7), (x + 2.9 + r + 1.7, y), (x + 2.9 + r * 0.8, y + 0.7)]), beak, sh=None, hi=None, lw=LW_IN)
    for side in (-1, 1):
        Ell(x + 3.4, y + side * r * 0.62, 0.46, 0.46).draw(d, fill=EYE)
        Ell(x + 3.3, y + side * r * 0.62 - 0.15, 0.17, 0.17).draw(d, fill=SHINE)


also("sparrow", bird, BIRD, body=(186, 138, 96), wing=(124, 88, 62), breast=(238, 220, 196), cap=(150, 110, 84))
also("crow", bird, BIRD, body=(62, 60, 78), wing=(44, 42, 58), beak=(96, 94, 108), legs=(70, 66, 78))
also("gull", bird, BIRD, body=(252, 252, 250), wing=(178, 186, 200), tips=(48, 50, 60), legs=(236, 170, 90))
also("dove", bird, BIRD, body=(248, 246, 240), wing=(224, 222, 230), beak=(238, 150, 150), legs=(230, 140, 150))
also("pigeon", bird, BIRD, body=(142, 150, 172), wing=(102, 110, 132), breast=(150, 128, 176), beak=(212, 192, 172),
     legs=(220, 120, 120), ring=(110, 176, 150))
also("parrot", bird, BIRD, body=(230, 64, 56), wing=(52, 112, 218), breast=(252, 206, 70), beak=(62, 58, 64),
     long_tail=2.2, legs=(90, 86, 96))
also("finch_snow", bird, BIRD, body=(250, 250, 252), wing=(206, 214, 228), beak=(70, 70, 80), tips=(80, 84, 100),
     legs=(80, 80, 92))
also("ashbird", bird, BIRD, body=(98, 86, 90), wing=(66, 56, 62), breast=(242, 124, 58), beak=(244, 172, 80))
also("bluebird", bird, BIRD, body=(98, 158, 236), wing=(60, 108, 198), breast=(252, 170, 110))


# -- What flutters: a butterfly, a moth, a dragonfly, a bat --------------------------------------------------------------

# its wings open, half shut, nearly shut and shut, flapping: 0 1 2 3 2 1
FLUTTER = dict(idle=[0, 1, 2, 3, 2, 1], move=[0, 1, 2, 3, 2, 1], fly=[0, 1, 2, 3, 2, 1])
OPEN = (1.0, 0.68, 0.36, 0.12)


class _Squeezed(object):
    """A ScaledDraw seen squeezed across about x = `cx` by `k` (a wing folding up toward its body as seen from above;
    mirrored when `k` is less than nought): whatever is drawn through it lands squeezed."""

    def __init__(self, d, cx, k):
        self.d, self.cx, self.k = d, cx, k

    def _p(self, x, y):
        return (self.cx + (x - self.cx) * self.k, y)

    def polygon(self, xy, fill=None, outline=None, width=1):
        self.d.polygon([self._p(x, y) for (x, y) in xy], fill=fill, outline=outline, width=width)

    def line(self, xy, fill=None, width=1, joint=None):
        self.d.line([self._p(x, y) for (x, y) in xy], fill=fill, width=width, joint=joint)

    def sub(self):
        return _Squeezed(self.d.sub(), self.cx, self.k)

    def merge(self, layer, clip=None):
        self.d.merge(layer.d if isinstance(layer, _Squeezed) else layer, clip=clip.d if isinstance(clip, _Squeezed) else clip)

    @property
    def _img(self):
        return self.d._img

    @property
    def _s(self):
        return self.d._s


def butterfly(d, f, p):
    wing, spot = p["wing"], p.get("spot", WHITE)
    edge = p.get("edge", ink(wing))
    x, y = MID, MID + 0.6
    k = OPEN[f]
    for side in (-1, 1):
        w = _Squeezed(d, x, side * k)
        # the hind wing, then the fore wing over it: drawn on the right, folded toward the body by the squeeze
        hind = curve((x + 0.4, y + 0.2), (x + 4.4, y + 0.2), (x + 5.6, y + 3.4), (x + 3.0, y + 5.8), (x + 1.2, y + 5.0),
                     (x + 0.4, y + 2.2), n=5)
        mass(w, Poly(hind), shade(wing, 0.4),
             patches=[(Poly(curve((x + 4.4, y + 0.2), (x + 6.2, y + 3.2), (x + 3.2, y + 6.6), (x + 2.6, y + 4.6), (x + 4.0, y + 3.0),
                                  (x + 3.6, y + 0.8), n=4)), edge)],
             sh=(0.45, 0.45), hi=(0.25, 0.25), lw=LW * 0.85)
        fore = curve((x + 0.4, y - 0.6), (x + 2.4, y - 6.2), (x + 7.4, y - 7.0), (x + 7.0, y - 2.2), (x + 4.4, y + 0.4),
                     (x + 0.4, y + 0.6), n=5)
        mass(w, Poly(fore), wing,
             patches=[(Poly(curve((x + 4.6, y - 6.8), (x + 8.4, y - 7.6), (x + 7.4, y - 1.4), (x + 5.8, y - 1.0), (x + 6.6, y - 4.0),
                                  (x + 4.4, y - 5.2), n=4)), edge),
                      (Ell(x + 3.4, y - 3.0, 1.1, 1.1), spot)],
             sh=(0.45, 0.45), hi=(0.3, 0.3), lw=LW * 0.85, gloss=(x + 3.4, y - 4.6, 1.6, 0.6))
        if k > 0.3:
            for (u, v) in ((6.6, -5.6), (7.0, -3.6), (4.8, 4.8)):
                Ell(x + side * u * k, y + v, 0.36 * max(0.6, k), 0.36).draw(d, fill=WHITE)
    # the body: a head, a thorax, a long abdomen in rings, and clubbed feelers
    body = p.get("body", (54, 44, 56))
    mass(d, [oval(x, y + 2.0, 0.7, 2.8), Ell(x, y - 0.6, 0.95, 1.1), Ell(x, y - 2.2, 0.8, 0.75)], body,
         sh=(0.3, 0.3), hi=(0.2, 0.2), lw=LW * 0.7)
    for side in (-1, 1):
        stroke(d, curve((x + side * 0.3, y - 2.8), (x + side * 0.9, y - 5.0), (x + side * 2.2, y - 6.4), n=4), 0.44, ink(body))
        Ell(x + side * 2.3, y - 6.5, 0.62, 0.62).draw(d, fill=ink(body))


def moth(d, f, p):
    wing, spot = p["wing"], p.get("spot", WHITE)
    x, y = MID, MID + 0.4
    k = OPEN[f]
    fur = p.get("body", mix(wing, (90, 80, 70), 0.4))
    for side in (-1, 1):
        w = _Squeezed(d, x, side * k)
        hind = curve((x + 0.4, y + 0.4), (x + 4.4, y + 1.0), (x + 4.2, y + 4.4), (x + 1.4, y + 4.4), (x + 0.4, y + 2.4), n=5)
        mass(w, Poly(hind), shade(wing, 0.6), sh=(0.4, 0.4), hi=None, lw=LW * 0.85)
        # the fore wing: broad, its tip swept back, a band across it and an eye spot
        fore = curve((x + 0.4, y - 1.6), (x + 4.0, y - 4.6), (x + 7.8, y - 3.6), (x + 7.0, y + 1.2), (x + 3.2, y + 1.6),
                     (x + 0.4, y + 0.8), n=5)
        mass(w, Poly(fore), wing,
             patches=[(Limb([(x + 2.8, y - 3.6), (x + 4.2, y + 1.4)], [0.42, 0.42]), shade(wing, 0.9)),
                      (Limb([(x + 6.6, y - 3.4), (x + 6.4, y + 0.8)], [0.32, 0.32]), shade(wing, 0.7)),
                      (Ell(x + 5.0, y - 1.4, 1.15, 1.15), spot), (Ell(x + 5.0, y - 1.4, 0.5, 0.5), shade(wing, 1.6))],
             sh=(0.45, 0.45), hi=(0.3, 0.3), lw=LW * 0.85, gloss=(x + 3.6, y - 3.2, 1.6, 0.5))
    # a furry body and feathered feelers
    mass(d, [oval(x, y + 1.6, 1.0, 2.6), Ell(x, y - 1.2, 1.3, 1.3), Ell(x, y - 2.6, 0.95, 0.85)], fur,
         sh=(0.35, 0.35), hi=(0.2, 0.2), lw=LW * 0.7)
    for side in (-1, 1):
        ant = curve((x + side * 0.4, y - 3.2), (x + side * 1.4, y - 5.2), (x + side * 3.0, y - 6.0), n=4)
        stroke(d, ant, 0.3, ink(fur))
        for t in (0.35, 0.6, 0.85):
            i = int(t * (len(ant) - 1))
            ax, ay = ant[i]
            stroke(d, [(ax, ay), (ax + side * 0.5, ay - 0.7)], 0.24, ink(fur))
            stroke(d, [(ax, ay), (ax + side * 0.8, ay + 0.2)], 0.24, ink(fur))


def dragonfly(d, f, p):
    body = p["body"]
    x, y = MID, MID
    glass = mix((228, 244, 255), body, 0.32)
    vein = mix(glass, body, 0.65)
    # its four glassy wings, beating out of step: fore and hind turned by turns
    fore, hind = ((-20.0, 16.0), (0.0, 0.0), (16.0, -20.0))[f]
    for side in (-1, 1):
        for (root, ang, ln) in (((x - 0.8, y), hind, 7.2), ((x + 0.8, y), fore, 7.6)):
            a = math.radians(90 * side + side * ang)
            # the wing's long axis out from its root, a little back
            ux, uy = math.cos(a), math.sin(a)
            tip = (root[0] + ux * ln, root[1] + uy * ln)
            mid = ((root[0] + tip[0]) / 2, (root[1] + tip[1]) / 2)
            w = oval(mid[0], mid[1], ln / 2 + 0.2, 1.0, math.degrees(a))
            mass(d, w, glass, sh=None, hi=None, lw=LW * 0.5, line_col=vein, alpha=125)
            stroke(d, [root, (tip[0] - ux * 0.6, tip[1] - uy * 0.6)], 0.2, vein + (170,))
            sx, sy = root[0] + ux * ln * 0.82, root[1] + uy * ln * 0.82
            Ell(sx, sy, 0.45, 0.45).draw(d, fill=shade(body, 1.2))
    # the long abdomen in rings, the thorax, and its great eyes
    tail = Limb([(x - 0.4, y), (x - 5.0, y), (x - 9.2, y)], [0.85, 0.6, 0.42])
    rings = [(Limb([(x - 1.6 - i * 1.5, y - 1.0), (x - 1.6 - i * 1.5, y + 1.0)], [0.25, 0.25]), shade(body, 1.4)) for i in range(5)]
    mass(d, tail, body, patches=rings, sh=(0.2, 0.25), hi=(0.15, 0.15), lw=LW * 0.75)
    mass(d, oval(x + 1.2, y, 2.0, 1.4), body, sh=(0.35, 0.35), hi=(0.25, 0.25), gloss=(x + 0.8, y - 0.6, 0.9, 0.35), lw=LW * 0.8)
    for side in (-1, 1):
        mass(d, Ell(x + 3.6, y + side * 0.9, 1.15, 1.05), lit(body, 0.8), sh=(0.25, 0.25), hi=None, lw=LW * 0.7,
             gloss=(x + 3.4, y + side * 0.9 - 0.4, 0.5, 0.3))


def bat(d, f, p):
    fur = p["fur"]
    skin = p.get("skin", mix(shade(fur, 0.6), (150, 90, 140), 0.2))
    x, y = MID, MID + 0.6
    # its wings: (0) up, (1) out, (2) down and cupped, (3) folding up again
    lift = (-5.2, -1.0, 3.4, -2.6)[f]
    reach = (8.8, 10.2, 8.2, 6.6)[f]
    for side in (-1, 1):
        wrist = (x + side * reach * 0.55, y + lift * 0.7 - 1.4)
        tip = (x + side * reach, y + lift + 0.4)
        f1 = (x + side * reach * 0.85, y + lift * 0.45 + 2.6)
        f2 = (x + side * reach * 0.58, y + lift * 0.25 + 3.4)
        pts = [(x + side * 1.2, y - 1.2), wrist, tip]
        pts += curve(tip, (tip[0] - side * 0.2, tip[1] + 1.8), f1, n=3)[1:]
        pts += curve(f1, (f1[0] - side * 1.0, f1[1] - 0.6), f2, n=3)[1:]
        pts += curve(f2, (f2[0] - side * 1.2, f2[1] - 0.8), (x + side * 1.4, y + 2.6), n=3)[1:]
        mass(d, Poly(pts), skin, sh=(0.4, 0.4), hi=(0.3, 0.3), lw=LW * 0.85)
        for bone in (tip, f1, f2):
            stroke(d, [wrist, bone], 0.32, ink(skin))
        stroke(d, [(x + side * 1.2, y - 0.8), wrist], 0.42, ink(skin))
        mass(d, Ell(wrist[0], wrist[1], 0.5, 0.5), lit(skin, 0.6), sh=None, hi=None, lw=LW_IN)
    # ears, then a round furry body and head as one
    for side in (-1, 1):
        mass(d, Poly([(x + side * 0.6, y - 3.4), (x + side * 2.6, y - 7.0), (x + side * 2.8, y - 2.6)]), fur,
             patches=[(Poly([(x + side * 1.2, y - 3.4), (x + side * 2.4, y - 5.8), (x + side * 2.4, y - 3.0)]), (226, 140, 170))],
             sh=None, hi=None, lw=LW * 0.85)
    mass(d, [Ell(x, y + 0.9, 2.4, 2.5), Ell(x, y - 2.0, 2.5, 2.2), Ell(x - 1.4, y + 2.6, 0.7, 0.7), Ell(x + 1.4, y + 2.6, 0.7, 0.7)],
         fur, patches=[(oval(x, y + 1.2, 1.4, 1.6), lit(fur, 0.7))], sh=(0.5, 0.5), hi=(0.3, 0.3),
         gloss=(x - 0.8, y - 3.0, 1.0, 0.45))
    glow = p.get("eye", (252, 222, 110))
    for side in (-1, 1):
        Ell(x + side * 1.0, y - 2.1, 0.72, 0.8).draw(d, fill=glow)
        Ell(x + side * 1.0 + 0.1, y - 1.9, 0.38, 0.5).draw(d, fill=EYE)
        Ell(x + side * 1.0 - 0.25, y - 2.4, 0.22, 0.22).draw(d, fill=SHINE)
    stroke(d, bez((x - 0.8, y - 0.8), (x, y - 0.3), (x + 0.8, y - 0.8), 4), 0.3, ink(fur))
    for side in (-1, 1):
        Poly([(x + side * 0.55, y - 0.65), (x + side * 0.2, y - 0.6), (x + side * 0.4, y + 0.1)]).draw(d, fill=WHITE)


also("butterfly_yellow", butterfly, FLUTTER, wing=(252, 214, 70), edge=(64, 54, 50))
also("butterfly_white", butterfly, FLUTTER, wing=(252, 252, 246), spot=(120, 120, 140), edge=(150, 156, 176))
also("butterfly_orange", butterfly, FLUTTER, wing=(246, 140, 46), spot=(40, 38, 46), edge=(46, 36, 40))
also("butterfly_blue", butterfly, FLUTTER, wing=(74, 152, 252), spot=(206, 238, 255), edge=(30, 50, 110))
also("butterfly_pink", butterfly, FLUTTER, wing=(252, 162, 198), edge=(196, 76, 130))
also("moth_pale", moth, FLUTTER, wing=(210, 216, 192), spot=(120, 130, 110))
also("moth_ember", moth, FLUTTER, wing=(255, 152, 60), spot=(255, 238, 160))
also("moth_neon", moth, FLUTTER, wing=(120, 250, 240), spot=(255, 255, 255))
also("dragonfly_blue", dragonfly, dict(idle=[0, 1, 2, 1], move=[0, 1, 2, 1], fly=[0, 1, 2, 1]), body=(60, 150, 232))
also("dragonfly_red", dragonfly, dict(idle=[0, 1, 2, 1], move=[0, 1, 2, 1], fly=[0, 1, 2, 1]), body=(228, 80, 60))
also("bat", bat, dict(idle=[0, 1, 2, 3], move=[0, 1, 2, 3], fly=[0, 1, 2, 3]), fur=(82, 68, 102))


# -- Scuttlers: a crab, a lizard, a rat, a frog ---------------------------------------------------------------------------

# columns: at rest (0), alarmed or busy (1: a crab's claws up, a lizard's head up and tongue out, a rat up on its
# haunches, a frog croaking), and four of going (2 3 4 5)
SCUTTLE_MOVE = [2, 3, 4, 5]


def _pincer(d, cx, cy, ang, gape, col, size=1.0):
    """A crab's claw about (cx, cy): a round fist with a wedge of a mouth open `gape` degrees, facing `ang` (0 to the
    right, -90 up), its two fingers the wedge's sides; a tooth on each."""
    r = 2.1 * size
    a0, a1 = ang + gape / 2.0, ang - gape / 2.0 + 360.0
    pts = arc_pts(cx, cy, r, r, a0, a1, 22)
    inner = (cx + math.cos(math.radians(ang)) * r * 0.15, cy + math.sin(math.radians(ang)) * r * 0.15)
    mass(d, Poly(pts + [inner]), col, sh=(0.45, 0.45), hi=(0.3, 0.3), gloss=(cx - r * 0.35, cy - r * 0.35, r * 0.4, r * 0.25))
    for t in (a0, a1):
        tx, ty = cx + math.cos(math.radians(t)) * r * 0.86, cy + math.sin(math.radians(t)) * r * 0.86
        Ell(tx, ty, 0.3 * size, 0.3 * size).draw(d, fill=lit(col, 1.2))


def crab(d, f, p):
    shell = p["shell"]
    x, y = MID, FOOT
    k = f - 2
    bob = (0.0, 0.0, 0.0, -0.5, 0.0, -0.5)[f]
    up = f == 1
    sy = y - 4.4 + bob
    leg = shade(shell, 0.35)
    # legs, three a side, jointed and pointed, their feet on the ground: stepping by turns as it goes
    for side in (-1, 1):
        for j in range(3):
            lift = 0.0
            if k >= 0:
                lift = 0.9 if (j + k + (side > 0)) % 2 == 0 else 0.0
            knee = (x + side * (5.2 + j * 0.8), sy - 0.6 - j * 0.2 - lift * 0.4)
            foot = (x + side * (5.6 + j * 1.3), y - 0.2 - lift)
            mass(d, Limb([(x + side * (2.8 + j * 0.9), sy + 1.0), knee, foot], [0.55, 0.48, 0.12]), leg, sh=None, hi=(0.15, 0.15),
                 lw=LW * 0.7)
    # eyes on stalks, big, white and glossy
    lift_e = 0.5 if up else 0.0
    for side in (-1, 1):
        stroke(d, [(x + side * 1.2, sy - 2.2), (x + side * 1.6, sy - 3.8 - lift_e)], 0.6, ink(shell))
        Ell(x + side * 1.6, sy - 4.7 - lift_e, 1.4, 1.45).draw(d, fill=WHITE, outline=ink(shell), width=0.4)
        eye(d, x + side * 1.6 + 0.25, sy - 4.5 - lift_e, 0.62)
    # the shell: wide and domed, a pale rim under it, spots, a gloss
    mass(d, Poly(curve((x - 5.4, sy + 0.8), (x - 5.6, sy - 2.6), (x, sy - 3.4), (x + 5.6, sy - 2.6), (x + 5.4, sy + 0.8),
                       (x, sy + 2.4), (x - 5.4, sy + 0.8), n=5)), shell,
         patches=[(oval(x, sy + 2.0, 4.4, 1.0), lit(shell, 1.4)), (Ell(x - 2.6, sy - 1.6, 0.6, 0.45), lit(shell, 1.1)),
                  (Ell(x + 2.8, sy - 1.2, 0.5, 0.4), lit(shell, 1.1)), (Ell(x + 0.6, sy - 2.4, 0.4, 0.3), lit(shell, 1.1))],
         sh=(0.6, 0.6), hi=(0.35, 0.35), gloss=(x - 1.4, sy - 2.2, 2.2, 0.6))
    stroke(d, bez((x - 0.9, sy + 0.2), (x, sy + 0.9), (x + 0.9, sy + 0.2), 4), 0.36, ink(shell))
    blush(d, x - 2.4, sy + 0.4, 0.8, 0.4, 110)
    blush(d, x + 2.4, sy + 0.4, 0.8, 0.4, 110)
    # its claws on short arms: (1) up and open, snapping; swaying as it goes
    for side in (-1, 1):
        sway = (0.0, 0.0, 0.5, -0.4, -0.5, 0.4)[f] * side
        if up:
            elbow, (cx_, cy_), ang, gape = (x + side * 6.0, sy - 1.6), (x + side * 6.8, sy - 5.2), -75.0, 70.0
        else:
            elbow, (cx_, cy_), ang, gape = (x + side * 6.4, sy + 0.4 + sway), (x + side * 7.2, sy - 2.0 + sway), -50.0, 34.0
        mass(d, Limb([(x + side * 4.4, sy + 0.4), elbow, (cx_, cy_ + 1.0)], [0.7, 0.75, 0.75]), shell, sh=(0.3, 0.3), hi=None,
             lw=LW * 0.8)
        _pincer(d, cx_, cy_, ang if side > 0 else 180 - ang, gape, lit(shell, 0.3), size=0.95)


def lizard(d, f, p):
    skin = p["skin"]
    crest, spots = p.get("crest"), p.get("spots", lit(skin, 1.0))
    x, y = MID, FOOT
    k = f - 2
    phase = (0.0, 0.0, 0.0, 1.0, 0.0, -1.0)[f]
    swing = (0.0, 0.0, 1.0, 0.0, -1.0, 0.0)[f]
    up = f == 1
    # a body seen from above and a little to the side: its spine an S that swings as it runs
    x -= 0.5
    sp = [(x - 9.2, y - 3.6 - phase * 0.6), (x - 7.0, y - 2.2 + phase * 0.9), (x - 4.0, y - 2.8 - phase * 0.4),
          (x - 0.6, y - 3.2), (x + 3.0, y - 3.4 - (1.4 if up else 0)), (x + 5.6, y - 4.2 - (2.4 if up else 0))]
    hx, hy = x + 7.0 - (0.6 if up else 0), y - 4.9 - (3.2 if up else 0)
    far = shade(skin, 0.7)
    # far legs, behind the body: splayed up, stepping by turns
    for (lx, s) in ((1.8, 1), (-3.0, -1)):
        root = (x + lx, y - 3.6 - (0.7 if up and lx > 0 else 0))
        reach = s * swing * 1.2
        knee = (root[0] + 1.0 + reach, root[1] - 1.6)
        foot = (root[0] + 1.6 + reach * 1.4, root[1] - 0.6)
        mass(d, Limb([root, knee, foot], [0.55, 0.5, 0.4]), far, sh=None, hi=None, lw=LW * 0.75)
    body = Limb(sp, [0.25, 0.75, 1.5, 1.85, 1.6, 1.2])
    pats = [(Ell(sp[i][0] + 0.2, sp[i][1] - 0.5, 0.5, 0.38), spots) for i in (2, 3, 4)]
    pats += [(Ell((sp[i][0] + sp[i + 1][0]) / 2, (sp[i][1] + sp[i + 1][1]) / 2 - 0.2, 0.42, 0.32), spots) for i in (1, 2, 3)]
    pats.append((Limb([(x - 4.0, y - 1.6), (x + 4.0, y - 2.2)], [0.5, 0.6]), lit(skin, 0.9)))
    mass(d, body, skin, patches=pats, sh=(0.35, 0.45), hi=(0.3, 0.3), gloss=(x - 0.6, y - 4.4, 2.6, 0.4))
    if crest:
        for i in range(5):
            u = x - 4.4 + i * 1.7
            v = y - 4.6 - (0.0 if i < 3 or not up else (i - 2) * 0.8)
            mass(d, Poly([(u - 0.7, v + 0.6), (u - 0.1, v - 1.0), (u + 0.6, v + 0.6)]), crest, sh=None, hi=None, lw=LW * 0.6)
    # the near legs, in front: down and out, stepping out of step with the far ones
    for (lx, s) in ((2.0, -1), (-3.2, 1)):
        root = (x + lx, y - 2.0 - (0.7 if up and lx > 0 else 0))
        reach = s * swing * 1.2
        knee = (root[0] + 1.2 + reach, root[1] + 1.0)
        foot = (root[0] + 1.6 + reach * 1.5, y - 0.4)
        mass(d, Limb([root, knee, foot], [0.65, 0.55, 0.45]), skin, sh=None, hi=None, lw=LW * 0.8)
        for t in (-0.7, 0.0, 0.7):
            stroke(d, [foot, (foot[0] + 0.9, foot[1] + t * 0.6)], 0.28, ink(skin))
    # its head: flat and wedge-shaped, an eye on top, a smile
    hp = [(hx + u * 1.25, hy + v * 1.25) for (u, v) in ((-2.0, -0.4), (-0.6, -1.9), (2.6, -0.8), (2.8, 0.4), (0.4, 1.3), (-2.0, 1.0),
                                                       (-2.0, -0.4))]
    mass(d, Poly(curve(*hp, n=4)), skin, sh=(0.4, 0.4), hi=(0.3, 0.3), gloss=(hx - 0.4, hy - 1.2, 1.2, 0.4))
    eye(d, hx + 0.3, hy - 0.6, 0.88)
    stroke(d, bez((hx + 1.3, hy + 0.7), (hx + 2.3, hy + 0.9), (hx + 3.2, hy + 0.3), 4), 0.27, ink(skin))
    blush(d, hx + 1.0, hy + 0.5, 0.6, 0.3, 100)
    if up:
        stroke(d, [(hx + 3.3, hy + 0.3), (hx + 4.4, hy + 0.6)], 0.32, (236, 84, 110))
        stroke(d, [(hx + 4.4, hy + 0.6), (hx + 4.9, hy + 0.2)], 0.26, (236, 84, 110))
        stroke(d, [(hx + 4.4, hy + 0.6), (hx + 4.9, hy + 1.1)], 0.26, (236, 84, 110))


def rat(d, f, p):
    fur = p["fur"]
    belly = p.get("belly", lit(fur, 0.9))
    tailc, pink = p.get("tail", (226, 156, 160)), p.get("pink", (240, 160, 172))
    x, y = MID, FOOT
    k = f - 2
    up = f == 1
    stretch = (0.0, 0.0, 0.9, 0.2, -0.6, 0.2)[f]
    bob = (0.0, 0.0, -0.6, 0.0, -0.4, 0.0)[f]
    # its long tail, curling up behind
    sw = (0.0, 0.0, 1.0, 0.0, -1.0, 0.0)[f]
    tail = curve((x - 3.2, y - 2.4), (x - 6.4, y - 1.0 + sw * 0.5), (x - 9.0, y - 2.6 - sw), (x - 10.0, y - 6.0 - sw * 0.8), n=5)
    mass(d, Limb(tail, taper(tail, 0.55, 0.15)), tailc, sh=None, hi=(0.15, 0.15), lw=LW * 0.7)
    if up:
        # up on its haunches, sniffing the air, its forepaws held up
        mass(d, [oval(x - 0.8, y - 3.4, 3.4, 3.2), oval(x + 0.8, y - 6.4, 2.4, 3.0, 20)], fur,
             patches=[(oval(x + 1.6, y - 4.6, 1.3, 2.6, 20), belly)], sh=(0.55, 0.55), hi=(0.3, 0.3),
             gloss=(x - 1.8, y - 5.2, 1.3, 0.6))
        hx, hy, deg = x + 2.6, y - 9.4, -30.0
        for px in (x + 2.6, x + 3.4):
            mass(d, Ell(px, y - 6.4, 0.55, 0.5), pink, sh=None, hi=None, lw=LW_IN)
        mass(d, oval(x + 0.2, y - 0.6, 2.2, 0.75), fur, sh=None, hi=None, lw=LW * 0.8)
    else:
        bx = x - 0.8 + stretch * 0.4
        for (lx, ph) in ((-2.6, 1), (2.0, -1)):
            lift = 0.7 if (k >= 0 and (k + (ph > 0)) % 2 == 0) else 0.0
            mass(d, Limb([(bx + lx, y - 2.2 + bob), (bx + lx + 0.6 * ph * (1 if k >= 0 else 0), y - 0.4 - lift)], [0.6, 0.5]),
                 shade(fur, 0.6), sh=None, hi=None, lw=LW * 0.7)
        mass(d, oval(bx, y - 3.2 + bob, 4.4 + stretch, 3.0 - stretch * 0.3, -4.0), fur,
             patches=[(oval(bx + 1.2, y - 1.4 + bob, 3.0, 1.0), belly)], sh=(0.55, 0.55), hi=(0.3, 0.3),
             gloss=(bx - 1.0, y - 5.4 + bob, 2.0, 0.6))
        for (lx, ph) in ((-2.2, -1), (2.6, 1)):
            lift = 0.7 if (k >= 0 and (k + (ph > 0)) % 2 == 1) else 0.0
            foot = (bx + lx + 0.7 * ph * (1 if k >= 0 else 0) + 0.4, y - 0.4 - lift)
            mass(d, Limb([(bx + lx, y - 2.0 + bob), foot], [0.6, 0.5]), fur, sh=None, hi=None, lw=LW * 0.7)
            mass(d, oval(foot[0] + 0.4, foot[1], 0.7, 0.4), pink, sh=None, hi=None, lw=LW_IN)
        hx, hy, deg = bx + 5.0 + stretch * 0.6, y - 4.4 + bob, 8.0
    # the head: a round skull to a pointed snout, a big round ear, whiskers
    a = math.radians(deg)

    def at(u, v):
        return (hx + u * math.cos(a) - v * math.sin(a), hy + u * math.sin(a) + v * math.cos(a))
    ex_ = at(-1.0, -2.2)
    mass(d, Ell(ex_[0], ex_[1], 1.65, 1.6), fur, patches=[(Ell(ex_[0] + 0.2, ex_[1] + 0.2, 1.0, 0.95), pink)], sh=(0.3, 0.3),
         hi=None, lw=LW * 0.85)
    head = Poly(curve(at(-2.2, -1.6), at(0.2, -2.4), at(3.6, -0.2), at(3.8, 0.3), at(0.6, 1.7), at(-2.2, 1.4), at(-2.2, -1.6), n=4))
    mass(d, head, fur, patches=[(oval(*at(1.4, 0.9), 1.6, 0.7, deg), belly)], sh=(0.4, 0.4), hi=(0.3, 0.3),
         gloss=(*at(-0.6, -1.4), 1.0, 0.4))
    nx, ny = at(3.8, 0.1)
    Ell(nx, ny, 0.5, 0.42).draw(d, fill=pink, outline=ink(pink), width=0.22)
    eye(d, *at(0.5, -0.5), 0.72)
    blush(d, *at(1.0, 0.6), 0.7, 0.36, 110)
    for t in (-0.5, 0.4):
        stroke(d, [at(2.8, 0.4), at(4.8, 0.4 + t * 1.6)], 0.18, ink(fur) + (210,))
    ear2 = at(-1.6, -1.6)
    mass(d, Ell(ear2[0] + 0.4, ear2[1] - 0.6, 1.35, 1.3), fur, patches=[(Ell(ear2[0] + 0.6, ear2[1] - 0.4, 0.8, 0.75), pink)],
         sh=(0.3, 0.3), hi=None, lw=LW * 0.85)


def _webbed(d, heel, ang, col, ln=2.2):
    """A frog's webbed foot from its heel, pointing `ang` degrees: three toes splayed with the web between."""
    a = math.radians(ang)
    pts = [heel]
    for t in (-0.5, 0.0, 0.5):
        b = a + t
        tip = (heel[0] + math.cos(b) * ln, heel[1] + math.sin(b) * ln)
        pts += [tip, (heel[0] + math.cos(b + 0.25) * ln * 0.7, heel[1] + math.sin(b + 0.25) * ln * 0.7)]
    pts = pts[:-1]
    mass(d, Poly(pts), col, sh=None, hi=None, lw=LW * 0.7)
    for t in (-0.5, 0.0, 0.5):
        b = a + t
        Ell(heel[0] + math.cos(b) * ln, heel[1] + math.sin(b) * ln, 0.38, 0.38).draw(d, fill=lit(col, 0.7))


def _frog_eyes(d, hx, hy, skin, iris, shut=False):
    """A frog's eyes bulging up on top of its head: the far one behind and smaller, the near one big."""
    mass(d, Ell(hx - 0.7, hy - 0.3, 1.35, 1.3), shade(skin, 0.3), sh=None, hi=None, lw=LW * 0.85)
    if shut:
        eye(d, hx - 0.5, hy - 0.3, 0.7, shut=True)
    else:
        Ell(hx - 0.45, hy - 0.4, 0.78, 0.85).draw(d, fill=EYE)
        Ell(hx - 0.7, hy - 0.7, 0.3, 0.3).draw(d, fill=SHINE)
    mass(d, Ell(hx + 1.7, hy + 0.1, 1.7, 1.65), skin, sh=(0.3, 0.3), hi=(0.25, 0.25), lw=LW * 0.85)
    eye(d, hx + 1.85, hy - 0.05, 1.08, shut=shut, iris=iris)


def frog(d, f, p):
    skin, belly = p["skin"], p.get("belly", (234, 238, 176))
    spots, legc = p.get("spots"), p.get("legs", skin)
    iris = p.get("iris", (250, 200, 70))
    x, y = MID, FOOT
    k = f - 2
    if f <= 1 or k == 0:
        # squatting (0), its throat out as it croaks (1), or crouched low to spring (2)
        low = 0.9 if k == 0 else 0.0
        mass(d, [oval(x - 2.6, y - 2.2 + low * 0.3, 2.9, 2.1 - low * 0.2, -18),
                 Limb([(x - 2.0, y - 0.9), (x - 0.2, y - 0.5), (x + 1.4, y - 0.5)], [0.85, 0.7, 0.6])], legc,
             sh=(0.4, 0.4), hi=(0.25, 0.25), lw=LW * 0.9)
        _webbed(d, (x + 1.0, y - 0.5), 8, legc, 1.6)
        body = [oval(x, y - 3.6 + low * 0.6, 4.5, 3.3 - low * 0.4, -8), Ell(x + 2.6, y - 5.4 + low, 3.0, 2.4)]
        pats = [(oval(x + 2.2, y - 2.1 + low * 0.4, 3.0, 1.5, -4), belly)]
        if spots:
            pats += [(Ell(x - 2.2, y - 4.8 + low, 0.8, 0.6), spots), (Ell(x + 0.4, y - 6.2 + low, 0.65, 0.5), spots),
                     (Ell(x - 3.4, y - 2.9, 0.55, 0.45), spots), (Ell(x + 1.6, y - 4.0 + low, 0.5, 0.4), spots)]
        mass(d, body, skin, patches=pats, sh=(0.6, 0.6), hi=(0.35, 0.35), gloss=(x - 1.0, y - 5.6 + low, 2.4, 0.7))
        if f == 1:
            # the throat's sac, blown up round and shiny
            sac = mix(belly, WHITE, 0.55)
            mass(d, Ell(x + 3.8, y - 2.3, 2.6, 2.3), sac, sh=(0.35, 0.35), hi=None, lw=LW * 0.55, line_col=shade(skin, 0.6))
            Ell(x + 3.0, y - 3.4, 0.7, 0.45).draw(d, fill=SHINE)
        # the front arm, its hand flat on the ground
        mass(d, Limb([(x + 2.8, y - 2.8 + low * 0.5), (x + 3.8, y - 0.6)], [0.75, 0.6]), legc, sh=None, hi=(0.2, 0.2), lw=LW * 0.85)
        _webbed(d, (x + 3.8, y - 0.6), 10, legc, 1.3)
        hx, hy = x + 2.2, y - 7.4 + low
        _frog_eyes(d, hx, hy, skin, iris, shut=f == 1)
        stroke(d, curve((x + 0.8, y - 4.1 + low), (x + 3.6, y - 3.2 + low), (x + 5.4, y - 4.6 + low), n=4), 0.34, ink(skin))
        blush(d, x + 3.9, y - 4.8 + low, 0.8, 0.4)
        return
    # the leap: (3) stretched out, its legs straight out behind; (4) gathering them in the air; (5) landing on its hands
    tilt = (0.0, -16.0, -2.0, 18.0)[k]
    bx, by = x - 0.4, y - 4.6
    a = math.radians(tilt)

    def at(u, v):
        return (bx + u * math.cos(a) - v * math.sin(a), by + u * math.sin(a) + v * math.cos(a))
    if k == 1:
        leg, foot_ang = [at(-2.8, 0.6), at(-5.6, 1.6), at(-8.0, 1.4)], 170.0
    elif k == 2:
        leg, foot_ang = [at(-2.6, 1.0), at(-4.4, 2.4), at(-1.8, 3.0)], 10.0
    else:
        leg, foot_ang = [at(-2.6, 0.4), at(-5.2, -1.4), at(-7.0, -0.2)], 200.0
    mass(d, [oval(*at(-2.4, 0.6), 2.4, 1.7, tilt - 10), Limb(leg, [1.25, 0.85, 0.7])], legc, sh=(0.35, 0.35), hi=(0.2, 0.2),
         lw=LW * 0.9)
    _webbed(d, leg[-1], foot_ang + tilt, legc, 1.8)
    body = [oval(bx, by, 4.9 if k == 1 else 4.4, 2.8 if k == 1 else 3.1, tilt), Ell(*at(2.8, -1.4), 2.8, 2.3)]
    pats = [(oval(*at(1.6, 1.6), 3.0, 1.2, tilt), belly)]
    if spots:
        pats += [(Ell(*at(-2.0, -1.2), 0.8, 0.6), spots), (Ell(*at(0.6, -2.4), 0.6, 0.45), spots)]
    mass(d, body, skin, patches=pats, sh=(0.6, 0.6), hi=(0.35, 0.35), gloss=(*at(-0.8, -2.0), 2.2, 0.6))
    if k == 3:
        arm = [at(2.6, 1.4), (bx + 4.6, y - 0.6)]
        hand = 20.0
    elif k == 1:
        arm = [at(2.8, 1.4), at(5.8, 2.2)]
        hand = tilt + 15.0
    else:
        arm = [at(2.6, 1.4), at(3.6, 3.2)]
        hand = 60.0
    mass(d, Limb(arm, [0.72, 0.58]), legc, sh=None, hi=(0.2, 0.2), lw=LW * 0.85)
    _webbed(d, arm[-1], hand, legc, 1.3)
    hx, hy = at(2.2, -3.4)
    _frog_eyes(d, hx, hy, skin, iris)
    stroke(d, curve(at(0.8, -0.9), at(3.2, -0.5), at(5.4, -1.7), n=4), 0.34, ink(skin))


SCUTTLE = dict(idle=seq((0, 8), (1, 3), (0, 6), (1, 1), (0, 1), (1, 1), (0, 6)), move=SCUTTLE_MOVE)
also("crab", crab, SCUTTLE, shell=(236, 98, 70))
also("crab_blue", crab, SCUTTLE, shell=(88, 152, 224))
LIZARD = dict(idle=seq((0, 10), (1, 3), (0, 3), (1, 2), (0, 8)), move=SCUTTLE_MOVE)
also("lizard_sand", lizard, LIZARD, skin=(210, 172, 104), spots=(156, 118, 72))
also("lizard_green", lizard, LIZARD, skin=(108, 200, 96), spots=(236, 226, 110))
also("salamander", lizard, LIZARD, skin=(64, 56, 66), crest=(255, 140, 50), spots=(255, 190, 60))
also("skitter", lizard, LIZARD, skin=(152, 172, 194), crest=(110, 232, 244), spots=(110, 232, 244))
RAT = dict(idle=seq((0, 8), (1, 5), (0, 6), (1, 2), (0, 5)), move=SCUTTLE_MOVE)
also("rat", rat, RAT, fur=(132, 118, 124))
also("rat_dark", rat, RAT, fur=(88, 80, 98), belly=(132, 124, 140))
FROG = dict(idle=seq((0, 7), (1, 2), (0, 1), (1, 2), (0, 9)), move=SCUTTLE_MOVE)
also("frog", frog, FROG, skin=(112, 194, 86))
also("frog_blue", frog, FROG, skin=(62, 124, 244), belly=(252, 222, 80), spots=(26, 34, 70), legs=(40, 80, 200))
also("frog_red", frog, FROG, skin=(236, 72, 60), belly=(62, 62, 96), legs=(60, 80, 190), spots=(40, 38, 70))


# -- On and in the water: a duck, a fish leaping, a fin, a koi under the surface -----------------------------------------

# a duck's columns: floating (0), bobbing down (1), its head up and back (2), dabbling with its tail up and its feet
# kicking (3); the client's beat goes round 0 1 2 1 slowly
SWIM = dict(idle=[0, 1, 2, 1], move=[0, 1, 2, 1], dip=[3])
WATER = 17.8       # where the water cuts a creature afloat


def _waterline(d, x0, x1, y):
    """The water lapping at something afloat: a bright broken line along it."""
    stroke(d, [(x0, y), (x0 + (x1 - x0) * 0.42, y)], 0.5, FOAM + (190,))
    stroke(d, [(x0 + (x1 - x0) * 0.55, y), (x1, y)], 0.5, FOAM + (190,))


def _cut(d, fn, y):
    """Whatever `fn` draws on a layer, with all of it under the water's line `y` taken away."""
    layer = d.sub()
    fn(layer)
    layer._img.paste(CLEAR, (0, int(round(y * layer._s)), layer._img.width, layer._img.height))
    d.merge(layer)


def duck(d, f, p):
    body, head, bill = p["body"], p["head"], p.get("bill", BEAK)
    kind = p.get("kind", "duck")
    wing = p.get("wing", shade(body, 0.6))
    feet = p.get("feet", (250, 150, 60) if kind != "swan" else (60, 58, 66))
    swan = kind == "swan"
    x, y = MID - 0.6, WATER
    if f == 3:
        # dabbling: its head under, its round rear up with its tail cocked, its feet paddling the air
        def dab(L):
            rear = oval(x - 0.2, y - 1.2, 3.8, 4.2, -18)
            mass(L, rear, body, patches=[(oval(x + 0.6, y - 1.6, 2.4, 2.8, -18), wing)] +
                 ([(oval(x + 0.4, y - 2.6, 0.8, 1.3, -18), p["speculum"])] if "speculum" in p else []),
                 sh=(0.55, 0.55), hi=(0.35, 0.35), gloss=(x - 1.4, y - 3.6, 1.2, 0.7))
        _cut(d, dab, y + 0.3)
        mass(d, Poly(spline([(x - 2.6, y - 4.4), (x - 3.4, y - 6.6), (x - 2.2, y - 7.4), (x - 1.0, y - 5.0)], n=4)),
             lit(body, 0.5) if not swan else body, sh=(0.25, 0.25), hi=None, lw=LW * 0.8)
        for (fx, fy, ang) in ((x + 0.6, y - 5.4, -60.0), (x + 2.2, y - 4.4, -25.0)):
            a = math.radians(ang)
            ax_, ay_ = fx + math.cos(a) * 1.1, fy + math.sin(a) * 1.1
            stroke(d, [(fx, fy), (ax_, ay_)], 0.45, ink(feet))
            web = Poly(spline([(ax_, ay_), (ax_ + math.cos(a - 0.6) * 1.9, ay_ + math.sin(a - 0.6) * 1.9),
                               (ax_ + math.cos(a) * 1.5, ay_ + math.sin(a) * 1.5),
                               (ax_ + math.cos(a + 0.6) * 1.9, ay_ + math.sin(a + 0.6) * 1.9)], n=3))
            mass(d, web, feet, sh=None, hi=None, lw=LW * 0.6)
        _waterline(d, x - 4.0, x + 3.6, y + 0.1)
        drops(d, [(x - 4.8, y - 1.4, 0.9), (x + 4.4, y - 1.0, 0.8), (x - 4.2, y - 3.2, 0.6)])
        return
    bob = (0.0, 0.45, 0.0)[f]
    nod = (0.0, 0.6, -0.8)[f]

    def hull(L):
        # the body afloat: a boat of a bird, its tail up at the back, its folded wing on its side
        tail = (x - 6.6, y - 4.4 + bob) if not swan else (x - 6.6, y - 6.2 + bob)
        shape = Poly(curve((x - 4.6, y + 0.8), (x - 6.2, y - 1.4), tail, (x - 4.6, y - 3.6 + bob), (x - 1.0, y - 4.6 + bob),
                           (x + 3.6, y - 4.2 + bob), (x + 5.4, y - 1.6 + bob), (x + 4.2, y + 0.8), n=5))
        pats = []
        if "breast" in p:
            pats.append((oval(x + 4.0, y - 1.6 + bob, 2.4, 2.6), p["breast"]))
        if "flank" in p:
            pats.append((oval(x - 0.6, y - 0.8 + bob, 3.6, 1.5), p["flank"]))
        mass(L, shape, body, patches=pats, sh=(0.6, 0.6), hi=(0.35, 0.35), gloss=(x - 0.8, y - 3.6 + bob, 2.6, 0.5))
        wy = y - 2.2 + bob
        if swan:
            # a swan's wings held up over its back like sails
            wshape = Poly(curve((x + 2.8, wy - 1.0), (x + 1.0, wy - 4.6), (x - 2.6, wy - 6.4), (x - 6.4, wy - 5.2),
                                (x - 5.0, wy - 2.4), (x - 5.8, wy - 0.6), (x - 1.6, wy + 1.0), (x + 2.8, wy - 1.0), n=4))
        else:
            wshape = Poly(curve((x + 3.0, wy - 1.6), (x - 0.4, wy - 2.4), (x - 4.6, wy - 1.6), (x - 6.0, wy + 0.2), (x - 2.0, wy + 1.4),
                                (x + 2.4, wy + 0.6), (x + 3.0, wy - 1.6), n=4))
        wp = []
        if "speculum" in p:
            wp.append((Limb([(x - 3.6, wy - 0.4), (x - 1.2, wy - 0.2)], [0.75, 0.75]), p["speculum"]))
        mass(L, wshape, wing, patches=wp, sh=(0.4, 0.4), hi=(0.3, 0.3))
        for u in (-1.2, -2.6, -4.0):
            stroke(L, [(x + u, wy + 0.4 - (1.4 if swan else 0)), (x + u - 1.0, wy + 1.0 - (1.4 if swan else 0))], 0.28, ink(wing))
        if "sail" in p:
            # a mandarin's orange sails up over its back
            for (u, h) in ((-1.8, 3.2), (-0.4, 2.8)):
                mass(L, Poly(curve((x + u - 1.4, wy - 1.8), (x + u - 0.6, wy - 1.8 - h * 1.2), (x + u + 1.0, wy - 1.8 - h * 0.7),
                                   (x + u + 0.8, wy - 1.4), n=4)), p["sail"], sh=(0.3, 0.3), hi=(0.2, 0.2), lw=LW * 0.8)
    _cut(d, hull, y + 0.3)
    _waterline(d, x - 4.6, x + 4.4, y + 0.1)
    if swan:
        # a swan's neck in its S, its head small, an orange bill with a black knob at its root
        neck = curve((x + 3.0, y - 3.0 + bob), (x + 6.2, y - 5.2 + bob), (x + 3.6, y - 9.0 + bob), (x + 4.4, y - 11.8 + bob + nod), n=6)
        mass(d, Limb(neck, taper(neck, 1.55, 1.0)), body, sh=(0.3, 0.3), hi=(0.25, 0.25))
        hx, hy = x + 5.0, y - 12.4 + bob + nod
        mass(d, oval(hx, hy, 2.1, 1.7, 8), head, sh=(0.4, 0.4), hi=(0.25, 0.25), gloss=(hx - 0.6, hy - 0.7, 0.9, 0.35))
        mass(d, Poly(curve((hx + 1.0, hy - 0.8), (hx + 3.2, hy - 0.3), (hx + 4.0, hy + 1.0), (hx + 1.0, hy + 0.9), n=3)), bill,
             sh=None, hi=(0.15, 0.15), lw=LW_IN)
        mass(d, Ell(hx + 1.1, hy - 0.2, 0.75, 0.85), (44, 42, 50), sh=None, hi=None, lw=LW_IN)
        eye(d, hx + 0.2, hy - 0.4, 0.62)
        return
    hx, hy = x + 5.0 + nod * 0.6, y - 7.4 + bob + nod
    if f == 2:
        hx, hy = x + 4.4, y - 8.6
    neck = [(x + 3.2, y - 3.2 + bob), (hx - 0.4, hy + 0.6)]
    mass(d, Limb(neck, [1.5, 1.3]), head, patches=[(Limb([(x + 3.2, y - 3.9 + bob), (x + 4.8, y - 4.6 + bob)], [0.45, 0.45]), p["ring"])]
         if "ring" in p else [], sh=(0.3, 0.3), hi=None)
    pats = []
    if "cheek" in p:
        pats.append((oval(hx + 0.2, hy + 1.1, 1.9, 1.1), p["cheek"]))
    if "stripe" in p:
        pats.append((Limb([(hx + 0.6, hy - 1.0), (hx - 0.8, hy - 1.0), (hx - 2.2, hy - 0.2)], [0.42, 0.42, 0.3]), p["stripe"]))
    if "crest" in p:
        mass(d, Poly(curve((hx - 1.4, hy - 2.0), (hx - 3.6, hy - 1.8), (hx - 4.0, hy + 0.4), (hx - 1.8, hy + 0.6), n=3)), p["crest"],
             sh=(0.3, 0.3), hi=None, lw=LW * 0.8)
    mass(d, Ell(hx, hy, 2.4, 2.2), head, patches=pats, sh=(0.45, 0.45), hi=(0.3, 0.3), gloss=(hx - 0.9, hy - 1.1, 1.0, 0.4))
    # a duck's bill: flat and rounded, with its nail
    mass(d, Poly(curve((hx + 1.6, hy - 0.4), (hx + 3.6, hy - 0.2), (hx + 4.4, hy + 0.6), (hx + 3.2, hy + 1.0), (hx + 1.6, hy + 0.9), n=3)),
         bill, sh=(0.2, 0.2), hi=(0.15, 0.15), lw=LW_IN)
    Ell(hx + 3.9, hy + 0.5, 0.35, 0.3).draw(d, fill=shade(bill, 1.6))
    eye(d, hx + 0.7, hy - 0.4, 0.74)


def fish(d, f, p):
    scale = p["scale"]
    back, belly, stripe = shade(scale, 0.8), lit(scale, 1.1), p.get("stripe")
    fancy = p.get("fancy", False)
    ang = (-52.0, 0.0, 52.0)[f]      # rising out of the water, over the top of its leap, diving back in

    def body(L):
        x, y = MID + 0.4, MID
        # its tail: forked, or a goldfish's long double veil
        if fancy:
            # a goldfish's veil: two broad lobes flowing back, see-through at their edges
            for dy in (-1.0, 1.0):
                mass(L, Poly(curve((x - 3.4, y + dy * 0.2), (x - 5.6, y + dy * 3.4), (x - 8.8, y + dy * 4.2), (x - 9.4, y + dy * 2.0),
                                   (x - 7.6, y + dy * 0.6), (x - 3.4, y), n=4)), lit(scale, 0.5), sh=(0.3, 0.3), hi=(0.2, 0.2),
                     lw=LW * 0.8, alpha=235,
                     patches=[(Limb([(x - 4.4, y + dy * 0.8), (x - 8.0, y + dy * 2.6)], [0.25, 0.2]), shade(scale, 0.4)),
                              (Limb([(x - 4.6, y + dy * 0.3), (x - 8.6, y + dy * 1.2)], [0.25, 0.2]), shade(scale, 0.4))])
        else:
            mass(L, Poly(curve((x - 3.6, y - 0.4), (x - 6.4, y - 3.2), (x - 7.4, y - 2.8), (x - 6.2, y), (x - 7.4, y + 2.8),
                               (x - 6.4, y + 3.2), (x - 3.6, y + 0.4), n=3)), back, sh=(0.3, 0.3), hi=None, lw=LW * 0.85)
        # the dorsal fin
        mass(L, Poly(curve((x + 1.0, y - 2.4), (x - 0.4, y - 4.6), (x - 2.6, y - 3.6), (x - 2.8, y - 1.8), n=3)), back, sh=None, hi=None,
             lw=LW * 0.8)
        shape = Poly(curve((x + 5.4, y + 0.2), (x + 4.6, y - 2.6), (x + 0.2, y - 3.0), (x - 3.6, y - 1.2), (x - 4.2, y),
                           (x - 3.6, y + 1.2), (x + 0.2, y + 2.8), (x + 4.6, y + 2.4), (x + 5.4, y + 0.2), n=4))
        pats = [(oval(x + 0.6, y + 1.8, 4.6, 1.3), belly), (oval(x, y - 2.0, 4.4, 1.0), back)]
        if stripe:
            pats.append((Limb([(x - 3.2, y + 0.2), (x + 0.6, y - 0.1), (x + 3.6, y + 0.1)], [0.35, 0.65, 0.4]), stripe))
        mass(L, shape, scale, patches=pats, sh=(0.6, 0.6), hi=(0.35, 0.35), gloss=(x + 0.8, y - 1.2, 2.4, 0.45))
        # scales, a gill's curve, the pectoral fin
        for (u, v) in ((-1.2, -0.6), (0.2, 0.6), (-2.4, 0.6), (1.4, -0.8)):
            stroke(L, bez((x + u, y + v - 0.5), (x + u + 0.5, y + v), (x + u, y + v + 0.5), 3), 0.22, shade(scale, 1.3))
        stroke(L, bez((x + 2.6, y - 1.6), (x + 1.9, y), (x + 2.6, y + 1.6), 4), 0.3, ink(scale))
        mass(L, Poly([(x + 1.6, y + 1.0), (x - 0.6, y + 2.6), (x + 0.6, y + 1.0)]), lit(scale, 0.5), sh=None, hi=None, lw=LW_IN)
        eye(L, x + 3.6, y - 0.6, 0.78)
        Ell(x + 5.1, y + 0.7, 0.4, 0.32).draw(L, fill=ink(scale))
    layer = d.sub()
    body(layer)
    turned_ = layer._img.rotate(-ang, resample=Image.BICUBIC, center=(MID * layer._s, MID * layer._s))
    d._img.alpha_composite(turned_)
    # water flung off it as it goes
    if f == 0:
        drops(d, [(MID - 3.6, MID + 6.0, 1.0), (MID - 1.6, MID + 7.6, 0.8), (MID - 5.4, MID + 4.4, 0.7), (MID + 0.6, MID + 6.8, 0.6)])
    elif f == 1:
        drops(d, [(MID - 7.6, MID + 1.4, 0.8), (MID - 9.0, MID - 0.6, 0.6), (MID + 6.8, MID + 2.4, 0.6)])
    else:
        drops(d, [(MID - 4.6, MID - 6.0, 1.0), (MID - 6.4, MID - 4.6, 0.7), (MID - 2.6, MID - 7.8, 0.6)])


def fin(d, f, p):
    skin = p["skin"]
    x, y = MID + 0.4, FOOT - 1.6
    lean = (0.0, 0.4, 0.8, 0.4)[f]
    wave = (0.0, 0.5, 1.0, 0.5)[f]
    # the dark of it under the water, the fin cutting the surface (a shark's: its back edge hooked), foam round its foot
    Ell(x - 1.4, y + 1.0, 5.6, 1.4).draw(d, fill=shade(skin, 1.2) + (110,))
    shape = Poly(spline([(x - 3.6, y + 0.4), (x - 2.0, y - 4.2), (x + 0.2 + lean, y - 8.6), (x + 0.6 + lean, y - 8.2),
                         (x + 0.6 + lean * 0.5, y - 4.6), (x + 1.6, y - 1.4), (x + 3.6, y + 0.4)], closed=True, n=5))
    mass(d, shape, skin, patches=[(Limb([(x - 2.8, y), (x - 0.4 + lean, y - 7.6)], [0.5, 0.2]), lit(skin, 1.2)),
                                  (oval(x + 0.4, y, 3.8, 0.8), shade(skin, 0.6))],
         sh=(0.75, 0.0), hi=(0.4, 0.2), gloss=(x - 1.2, y - 4.4, 0.45, 1.8))
    # a collar of foam where it cuts the water, a bow wave curling off its front, the wake spreading behind
    for (u, v, r) in ((-3.6, 0.5, 0.75), (-2.6, 0.9, 0.6), (2.8, 0.9, 0.65), (3.8, 0.4, 0.8)):
        Ell(x + u, y + v, r * 1.2, r * 0.8).draw(d, fill=FOAM + (235,), outline=(150, 190, 220, 220), width=0.22)
    stroke(d, spline([(x + 3.4, y + 0.6), (x + 4.6, y - 0.4 - wave * 0.4), (x + 5.6, y + 0.4)], closed=False, n=4), 0.55, FOAM + (235,))
    for side in (-1, 1):
        stroke(d, spline([(x - 3.6, y + 0.6), (x - 5.4 - wave, y + 0.7 + side * 0.8), (x - 7.6 - wave, y + 0.9 + side * 1.3)],
                         closed=False, n=4), 0.4, FOAM + (140,))
    drops(d, [(x + 5.2, y - 1.4 - wave * 0.6, 0.6), (x + 6.2, y - 0.6 - (1.0 - wave) * 0.6, 0.45)])


def koi(d, f, p):
    # seen from above under the surface (the client draws it faint): a long plump fish, its pectoral fins out like
    # fans, its veil of a tail flowing behind as it wags
    scale, patch = p["scale"], p.get("patch", WHITE)
    x, y = MID + 0.6, MID
    b = (0.0, 1.0, -1.0)[f]
    fins = lit(scale, 0.55)
    tr = (x - 5.0, y + b * 0.9)
    tail = spline([(tr[0] + 0.6, tr[1] - 0.6), (tr[0] - 1.6, tr[1] - 2.4 + b * 0.6), (tr[0] - 4.2, tr[1] - 2.8 + b * 1.2),
                   (tr[0] - 3.2, tr[1] - 0.8 + b * 1.0), (tr[0] - 2.4, tr[1] + b * 0.9), (tr[0] - 3.2, tr[1] + 0.8 + b * 1.0),
                   (tr[0] - 4.2, tr[1] + 2.8 + b * 1.2), (tr[0] - 1.6, tr[1] + 2.4 + b * 0.6), (tr[0] + 0.6, tr[1] + 0.6)], n=4)
    mass(d, Poly(tail), fins, patches=[(Limb([(tr[0] - 0.4, tr[1]), (tr[0] - 3.4, tr[1] - 1.6 + b * 1.1)], [0.2, 0.15]), scale),
                                        (Limb([(tr[0] - 0.4, tr[1]), (tr[0] - 3.4, tr[1] + 1.6 + b * 1.1)], [0.2, 0.15]), scale)],
         sh=None, hi=(0.2, 0.2), lw=LW * 0.65, alpha=235)
    for side in (-1, 1):
        mass(d, Poly(spline([(x + 2.8, y + side * 1.4), (x + 1.8, y + side * 3.4), (x + 0.2, y + side * 3.6), (x + 0.6, y + side * 1.6)],
                            n=4)), fins, sh=None, hi=None, lw=LW * 0.65, alpha=235)
    body = Poly(spline([(x + 6.0, y), (x + 4.8, y - 1.5), (x + 2.0, y - 2.1), (x - 1.4, y - 1.6 + b * 0.35), (x - 3.8, y - 0.8 + b * 0.75),
                        (x - 5.0, y + b * 0.9), (x - 3.8, y + 0.8 + b * 0.75), (x - 1.4, y + 1.6 + b * 0.35), (x + 2.0, y + 2.1),
                        (x + 4.8, y + 1.5)], n=4))
    pats = [(oval(x + 2.0, y - 0.4, 2.2, 1.5, 10), patch), (oval(x - 1.8, y + b * 0.5 + 0.5, 1.5, 1.1), patch),
            (Ell(x + 4.4, y + 0.9, 0.8, 0.6), patch)]
    mass(d, body, scale, patches=pats, sh=(0.35, 0.45), hi=(0.25, 0.25), gloss=(x + 1.6, y - 1.0, 2.6, 0.42))
    stroke(d, spline([(x + 3.0, y - 0.1), (x, y + b * 0.1), (x - 3.0, y + b * 0.6)], closed=False, n=4), 0.3, lit(scale, 0.8) + (200,))
    for side in (-1, 1):
        Ell(x + 4.6, y + side * 1.05, 0.44, 0.44).draw(d, fill=EYE)
        stroke(d, bez((x + 5.8, y + side * 0.6), (x + 6.8, y + side * 1.0), (x + 6.9, y + side * 1.9), 3), 0.24, ink(scale))


also("duck", duck, SWIM, body=(170, 128, 94), head=(44, 124, 86), ring=(250, 250, 246), breast=(146, 92, 70),
     speculum=(70, 110, 230), wing=(150, 140, 130))
also("swan", duck, SWIM, body=(252, 252, 250), head=(252, 252, 250), bill=(242, 132, 60), kind="swan", wing=(238, 240, 246))
also("duck_mandarin", duck, SWIM, body=(234, 152, 72), head=(94, 62, 142), bill=(232, 82, 70), stripe=(252, 250, 240),
     cheek=(246, 156, 70), breast=(110, 70, 140), sail=(246, 130, 50), flank=(236, 210, 156), wing=(150, 98, 70),
     crest=(196, 96, 62))
also("fish", fish, dict(idle=[1], move=[0, 1, 2]), scale=(172, 198, 216), stripe=(236, 150, 170))
also("fish_gold", fish, dict(idle=[1], move=[0, 1, 2]), scale=(246, 162, 60), fancy=True)
also("fin", fin, dict(idle=[0, 1, 2, 1], move=[0, 1, 2, 1]), skin=(98, 112, 134))
also("koi", koi, dict(idle=[0, 1, 0, 2], move=[0, 1, 0, 2]), scale=(246, 122, 50), patch=(252, 248, 240))
also("koi_white", koi, dict(idle=[0, 1, 0, 2], move=[0, 1, 0, 2]), scale=(250, 246, 238), patch=(238, 92, 50))


# -- What the wind rolls, and what soars over it all ----------------------------------------------------------------

def _tangle(seed):
    """A tumbleweed's twigs: arcs round a ball, the same a quarter turn round (so four pictures a quarter turn apart
    go round and round without a jump), front and back."""
    rnd = random.Random(seed)
    arcs = []
    for _ in range(7):
        r = rnd.uniform(2.2, 5.2)
        a0 = rnd.uniform(0, 360)
        sweep = rnd.uniform(70, 150)
        cx, cy = rnd.uniform(-1.4, 1.4), rnd.uniform(-1.4, 1.4)
        front = rnd.random() < 0.55
        for q in range(4):
            arcs.append((cx, cy, r, a0 + q * 90, sweep, front))
            cx, cy = -cy, cx
    return arcs


def tumbleweed(d, f, p):
    twig = p["twig"]
    x, y = MID, FOOT - 5.8
    turn = f * 22.5
    R = 5.6
    # the ball: see-through, a dark heart, its back twigs, then its front twigs over them, lit up and left
    Ell(x, y, R, R * 0.97).draw(d, fill=tuple(twig) + (70,))
    Ell(x + 0.6, y + 0.6, R * 0.55, R * 0.55).draw(d, fill=tuple(shade(twig, 1.4)) + (120,))
    for (cx, cy, r, a0, sweep, front) in _tangle(7):
        c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
        px, py = x + cx * c - cy * s, y + cx * s + cy * c
        pts = [pt for pt in arc_pts(px, py, r, r, a0 + turn, a0 + turn + sweep, 10) if math.hypot(pt[0] - x, pt[1] - y) < R + 0.4]
        if len(pts) < 2:
            continue
        if front:
            stroke(d, pts, 0.62, ink(twig))
            stroke(d, pts, 0.32, lit(twig, 0.6))
        else:
            stroke(d, pts, 0.5, shade(twig, 1.2))
    # thorny ends poking out of it
    for j in range(8):
        a = math.radians(turn + j * 45 + 12)
        r0, r1 = R - 0.6, R + 0.9
        stroke(d, [(x + math.cos(a) * r0, y + math.sin(a) * r0), (x + math.cos(a + 0.18) * r1, y + math.sin(a + 0.18) * r1)], 0.34,
               ink(twig))
    # a rim of light up and left
    stroke(d, arc_pts(x, y, R - 0.3, R - 0.3, 190, 260, 8), 0.4, lit(twig, 1.0) + (200,))


def soarer(d, f, p):
    # a great bird seen from above, high up (the client turns it the way it flies), its wings spread wide: (0) at full
    # stretch, (1) its tips swept back a little, (2) its wings a little up and forward, beating
    body, wing = p["body"], p["wing"]
    head, beak = p.get("head", body), p.get("beak", BEAK)
    kind = p.get("kind", "raptor")
    x, y = MID - 0.6, MID
    if kind == "long":
        # an albatross: long narrow wings to a point, hardly a beat
        span, sweep, chord, fwd = ((10.6, 2.2, 2.6, 0.8), (10.2, 3.2, 2.5, 0.4), (9.8, 1.4, 2.6, 1.2))[f]
        fingers, flen = 0, 0.0
    elif kind == "crane":
        span, sweep, chord, fwd = ((9.6, 0.8, 4.0, 1.2), (9.0, 2.2, 3.8, 0.6), (7.8, -0.4, 3.6, 1.8))[f]
        fingers, flen = 0, 0.0
    else:
        span, sweep, chord, fwd = ((8.3, 0.8, 4.6, 1.2), (8.0, 1.8, 4.4, 0.6), (7.4, 0.0, 4.2, 1.8))[f]
        fingers, flen = 5, 2.1
    tail = p.get("tail", wing)
    if kind == "crane":
        # its long legs trailing past a short tail
        for side in (-1, 1):
            stroke(d, [(x - 2.4, y + side * 0.4), (x - 8.6, y + side * 0.7)], 0.4, (70, 70, 80))
            stroke(d, [(x - 8.6, y + side * 0.7), (x - 9.3, y + side * 1.2)], 0.3, (70, 70, 80))
    mass(d, Poly(curve((x - 2.4, y - 1.4), (x - 5.4, y - 2.8), (x - 6.6, y - 1.0), (x - 6.8, y), (x - 6.6, y + 1.0), (x - 5.4, y + 2.8),
                       (x - 2.4, y + 1.4), n=4)), tail, sh=(0.3, 0.3), hi=(0.2, 0.2), lw=LW * 0.9)
    for side in (-1, 1):
        _top_wing(d, x, y, side, span, sweep, chord, wing, fwd=fwd, fingers=fingers, finger_len=flen, dark=p.get("dark"),
                  pointed=kind == "long", tips=shade(wing, 1.3) if kind == "long" else None)
    if kind == "crane":
        # a crane's neck out straight, black, its red crown
        mass(d, [oval(x - 0.2, y, 3.2, 1.9)], body, sh=(0.4, 0.4), hi=(0.3, 0.3), gloss=(x - 0.6, y - 0.8, 1.6, 0.4))
        mass(d, Limb([(x + 2.0, y), (x + 5.8, y)], [0.9, 0.7]), (54, 54, 62), sh=None, hi=None, lw=LW * 0.8)
        hx = x + 6.6
        mass(d, Ell(hx, y, 1.15, 1.0), (54, 54, 62), patches=[(Ell(hx - 0.1, y, 0.62, 0.55), head)], sh=None, hi=None, lw=LW * 0.8)
        mass(d, Poly([(hx + 0.7, y - 0.4), (hx + 3.2, y), (hx + 0.7, y + 0.4)]), (238, 212, 120), sh=None, hi=None, lw=LW_IN)
        return
    _top_body(d, x + 0.2, y, body, body, beak, head=head, r=1.6)


def drone(d, f, p):
    hull, lamp = p["hull"], p["lamp"]
    x, y = MID, MID + 0.4
    # rotors on their arms either side, a blur of blades; skids under it, and a lamp that blinks on its antenna
    for side in (-1, 1):
        rx_, ry_ = x + side * 7.0, y - 2.4
        stroke(d, [(x + side * 2.6, y - 0.8), (rx_, ry_ + 0.6)], 0.9, ink(hull))
        stroke(d, [(x + side * 2.6, y - 0.8), (rx_, ry_ + 0.6)], 0.5, lit(hull, 0.4))
        mass(d, RRect(rx_ - 0.6, ry_ - 0.2, rx_ + 0.6, ry_ + 1.4, 0.3), shade(hull, 0.6), sh=None, hi=None, lw=LW_IN)
        Ell(rx_, ry_ - 0.4, 4.2, 1.1).draw(d, fill=(226, 240, 252, 120), outline=(150, 176, 210, 170), width=0.3)
        a = (20.0, -20.0)[f] * side
        u = math.cos(math.radians(a)) * 3.8
        v = math.sin(math.radians(a)) * 0.9
        stroke(d, [(rx_ - u, ry_ - 0.4 - v), (rx_ + u, ry_ - 0.4 + v)], 0.4, (240, 248, 255, 220))
    for side in (-1, 1):
        stroke(d, [(x + side * 1.6, y + 2.0), (x + side * 2.4, y + 4.0)], 0.4, ink(hull))
    stroke(d, [(x - 3.4, y + 4.0), (x + 3.4, y + 4.0)], 0.45, ink(hull))
    mass(d, Poly(curve((x - 3.8, y + 0.4), (x - 3.4, y - 2.8), (x, y - 3.0), (x + 3.4, y - 2.8), (x + 3.8, y + 0.4), (x, y + 2.8),
                       (x - 3.8, y + 0.4), n=5)), hull,
         patches=[(Limb([(x - 3.4, y + 0.2), (x + 3.4, y + 0.2)], [0.35, 0.35]), shade(hull, 0.9))],
         sh=(0.5, 0.5), hi=(0.35, 0.35), gloss=(x - 1.2, y - 2.0, 1.8, 0.5))
    # the lamp, its eye: glowing in its middle
    mass(d, Ell(x + 0.4, y + 0.8, 1.6, 1.5), shade(hull, 1.8), sh=None, hi=None, lw=LW_IN)
    Ell(x + 0.4, y + 0.8, 1.05, 1.0).draw(d, fill=lamp)
    Ell(x + 0.1, y + 0.5, 0.45, 0.4).draw(d, fill=SHINE)
    stroke(d, [(x - 1.2, y - 2.8), (x - 1.8, y - 5.0)], 0.3, ink(hull))
    Ell(x - 1.8, y - 5.2, 0.55, 0.55).draw(d, fill=lamp if f == 0 else shade(lamp, 1.6), outline=ink(lamp), width=0.2)


also("tumbleweed", tumbleweed, dict(idle=[0], move=[0, 1, 2, 3]), twig=(198, 162, 106))
also("tumbleweed_rust", tumbleweed, dict(idle=[0], move=[0, 1, 2, 3]), twig=(172, 112, 88))
also("vulture", soarer, dict(idle=[0], move=[0], fly=[0, 0, 0, 1, 0, 0, 2]), body=(76, 64, 62), wing=(58, 48, 48),
     head=(220, 124, 112), beak=(236, 220, 190), dark=(36, 30, 32))
also("eagle", soarer, dict(idle=[0], move=[0], fly=[0, 0, 0, 1, 0, 0, 2]), body=(122, 86, 58), wing=(98, 68, 48),
     head=(252, 252, 246), tail=(250, 250, 244))
also("albatross", soarer, dict(idle=[0], move=[0], fly=[0, 0, 0, 1]), body=(252, 252, 250), wing=(202, 208, 218),
     kind="long", beak=(244, 210, 120))
also("crane", soarer, dict(idle=[0], move=[0], fly=[0, 2, 1, 2]), body=(252, 252, 250), wing=(246, 246, 248), head=(230, 66, 58),
     kind="crane", dark=(46, 46, 54))
also("drone", drone, dict(idle=[0, 1], move=[0, 1], fly=[0, 1]), hull=(212, 220, 232), lamp=(110, 240, 250))
also("drone_city", drone, dict(idle=[0, 1], move=[0, 1], fly=[0, 1]), hull=(72, 78, 98), lamp=(255, 90, 190))


# ---------------------------------------------------------------------------------------------------------------

def render(fn, f, pal):
    s = SCALE * SS
    img = Image.new("RGBA", (CELL * s, CELL * s), CLEAR)
    d = ScaledDraw(ImageDraw.Draw(img), s, img)
    fn(d, f, pal)
    return add_contour(img.resize((CELL * SCALE, CELL * SCALE), Image.LANCZOS), scale=1)


def columns(poses):
    return sorted({c for cols in poses.values() for c in cols})


def sheet(only=None):
    cell = CELL * SCALE
    img = Image.new("RGBA", (COLS * cell, len(LOOKS) * cell), CLEAR)
    index = {}
    for row, (name, fn, poses, pal) in enumerate(LOOKS):
        assert name not in index, f"two looks called {name}"
        for c in columns(poses):
            assert c < COLS, f"{name}: pose {c} is past the sheet's {COLS} columns"
            if only is None or name in only:
                img.paste(render(fn, c, pal), (c * cell, row * cell))
        index[name] = dict(row=row, **poses)
    return img, index


# -- The gallery --------------------------------------------------------------------------------------------------

# The game draws a wildlife cell CELL canvas pixels across (times its kind's size) and a character's 64-unit frame 48:
# beside a character's frame of F pixels a cell is F * CELL / 48 of them (WildlifePainter, Constants.PLAYER_DISPLAY_SIZE_PX)
CELL_TO_FRAME = CELL / 48.0
# Each look on a ground it lives on (tiles.png's columns): grass, sand, snow, water, the marsh, cobbles, ash
GROUND_OF = dict(rabbit=0, hare_snow=8, hare_sand=2, rabbit_dusk=0, sparrow=0, crow=21, gull=2, dove=22, pigeon=22, parrot=0,
                 finch_snow=8, ashbird=30, bluebird=0, crab=2, crab_blue=23, lizard_sand=2, lizard_green=0, salamander=30,
                 skitter=21, rat=22, rat_dark=22, frog=23, frog_blue=0, frog_red=0, duck=1, swan=1, duck_mandarin=1, fish=1,
                 fish_gold=1, fin=7, koi=1, koi_white=1, tumbleweed=2, tumbleweed_rust=21)


def _ground(tid, w, h, k):
    """A field of tile `tid` at `k` of the atlas's size (the atlas is twice a 1x screen's), w by h pixels."""
    atlas = Image.open(os.path.join(ROOT, "sprites", "tiles.png")).convert("RGBA")
    cw, ch = 80, 112
    out = Image.new("RGBA", (int(w / k) + 160, int(h / k) + 160), (0, 0, 0, 255))
    for gy in range(-2, int(h / k / 20) + 4):
        for gx in range(-2, int(w / k / 40) + 4):
            v = ((gx * 7 + gy * 13) & 0x7FFFFFFF) % 4
            tile = atlas.crop((tid * cw, v * ch, tid * cw + cw, v * ch + ch))
            sx = gx * 80 + (40 if gy % 2 else 0) - 40
            sy = gy * 20 - (ch - 20)
            out.paste(tile, (sx + 80, sy + 80), tile)
    return out.crop((80, 80, 80 + int(w / k), 80 + int(h / k))).resize((w, h), Image.LANCZOS)


def scale_strip(img, index, names, frame_px, per_look=3):
    """Each look in `names` at the game's own size beside a character (its frame `frame_px` across), on a ground it
    lives on, a few of its poses each: what flies over a meadow, from above."""
    cell = CELL * SCALE
    wizard = Image.open(os.path.join(ROOT, "sprites", "wizard.png")).convert("RGBA").crop((0, 0, 128, 128))
    wz = wizard.resize((frame_px, frame_px), Image.LANCZOS)
    pc = int(round(frame_px * CELL_TO_FRAME))
    step = int(pc * 0.8)
    h = int(frame_px * 0.95)
    bands = []
    for name in names:
        look = index[name]
        cols = []
        for key in ("idle", "move", "fly", "dip"):
            for c in look.get(key, []):
                if c not in cols:
                    cols.append(c)
        cols = cols[:max(per_look, 7)]
        w = frame_px + len(cols) * step + pc
        band = _ground(GROUND_OF.get(name, 0), w, h, frame_px / 96.0)
        foot = int(h - frame_px * 0.14)
        band.alpha_composite(wz, (0, int(foot - frame_px * 60 / 64.0)))
        for i, c in enumerate(cols):
            pic = img.crop((c * cell, look["row"] * cell, (c + 1) * cell, (look["row"] + 1) * cell)).resize((pc, pc), Image.LANCZOS)
            band.alpha_composite(pic, (frame_px + i * step, int(foot - pc * FOOT / CELL)))
        ImageDraw.Draw(band).text((3, 2), name, fill=(0, 0, 0, 255))
        bands.append(band)
    # in columns, so a page of them is about as wide as it is tall
    width, height = max(b.width for b in bands), bands[0].height
    ncol = max(1, int(round(math.sqrt(len(bands) * height / float(width)))))
    nrow = (len(bands) + ncol - 1) // ncol
    out = Image.new("RGBA", (width * ncol, height * nrow), (30, 30, 36, 255))
    for i, b in enumerate(bands):
        out.paste(b, ((i // nrow) * width, (i % nrow) * height))
    return out


def gallery(out_dir, only=None):
    """Every look's poses three times the size on a plain ground; and each at the game's own size beside a character
    (the Wizard's standing frame) on a ground it lives on, at a 1x screen's size (`wildlife_scale.png`, a character's
    frame 77 pixels as the game draws it at the camera's widest) and a HiDPI one's (`wildlife_scale_2x.png`)."""
    os.makedirs(out_dir, exist_ok=True)
    img, index = sheet(only)
    cell = CELL * SCALE
    k = 3
    grounds = ((128, 206, 80), (250, 231, 176), (240, 244, 250), (104, 134, 122), (74, 186, 240), (62, 66, 84))
    names = [n for n in index if only is None or n in only]
    per = 12
    for page in range(0, len(names), per):
        some = names[page:page + per]
        out = Image.new("RGBA", (COLS * cell * k, len(some) * cell * k), (0, 0, 0, 255))
        for i, name in enumerate(some):
            row = index[name]["row"]
            band = Image.new("RGBA", (COLS * cell * k, cell * k), grounds[(page // per + i) % len(grounds)] + (255,))
            strip = img.crop((0, row * cell, COLS * cell, (row + 1) * cell)).resize((COLS * cell * k, cell * k), Image.LANCZOS)
            band.alpha_composite(strip)
            ImageDraw.Draw(band).text((6, 4), name, fill=(0, 0, 0, 255))
            out.paste(band, (0, i * cell * k))
        out.save(os.path.join(out_dir, f"wildlife_{page // per}.png"))
    scale_strip(img, index, names, 77).save(os.path.join(out_dir, "wildlife_scale.png"))
    scale_strip(img, index, names, 154).save(os.path.join(out_dir, "wildlife_scale_2x.png"))
    print(f"{len(names)} looks in {out_dir}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--gallery", help="write pictures of every look here to look at, and nothing into sprites/")
    ap.add_argument("--only", help="with --gallery: just these looks (commas), for working on a few")
    args = ap.parse_args()
    if args.gallery:
        gallery(args.gallery, set(args.only.split(",")) if args.only else None)
        return
    img, index = sheet()
    img.save(os.path.join(ROOT, "sprites", "wildlife.png"), optimize=True)
    # a look a line: its pose lists are long (a hopper's life at rest, beat by beat)
    head = json.dumps({"cell": CELL, "scale": SCALE, "cols": COLS, "foot": FOOT})[:-1]
    looks = ",\n".join("  %s: %s" % (json.dumps(name), json.dumps(look)) for name, look in index.items())
    with open(os.path.join(ROOT, "sprites", "wildlife.json"), "w") as f:
        f.write(head + ',\n "looks": {\n' + looks + "\n }\n}\n")
    print(f"sprites/wildlife.png: {img.width}x{img.height}, {len(index)} looks; sprites/wildlife.json")


if __name__ == "__main__":
    main()
