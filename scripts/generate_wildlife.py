#!/usr/bin/env python3
"""The world's wildlife (design/mmo.md, *Wildlife*; client/render `Wildlife`): the small creatures of the MMO's
zones, which are nothing to the game and are there to be seen moving: rabbits that bolt, birds that take off,
butterflies, crabs, frogs, ducks on a pond, a fish leaping. One sheet, `sprites/wildlife.png`, a row a look (a
creature in one zone's colours) and a column a pose, and `sprites/wildlife.json`, which says which row each look
is and which columns are its poses standing, moving and flying: the client reads both.

    python3 scripts/generate_wildlife.py                  # -> sprites/wildlife.png, sprites/wildlife.json
    python3 scripts/generate_wildlife.py --gallery /tmp/w # look at them: every look four times the size, on the
                                                          # grounds it lives on

Requires Pillow. A cell is CELL units square (the world's units: a cell of the map is 40 across, a character 44
tall), written at SCALE texels a unit as the tiles are; a creature faces right (the client turns it), and stands
on the line FOOT down its cell, the middle of its cell across. In the game's hand (sprite_base): flat fills, one
shadow tone, inked in its own hue, ringed as the characters are. They are small: a rabbit is nine units tall, a
fifth of a character, so each is a few bold shapes and no detail."""

import argparse
import json
import math
import os
import sys

from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sprite_base import CLEAR, Ell, Limb, Poly, ScaledDraw, add_contour, cel, ink, lit, mix, shade  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CELL = 24          # units a cell is across and down
SCALE = 2          # texels a unit
SS = 4             # drawn this many times as big again and resampled down
COLS = 6           # poses a row has room for
FOOT = 19.0        # where a creature stands in its cell, down it
MID = 12.0         # ...and across it

WHITE = (250, 250, 246)
BLACK = (40, 38, 46)
BEAK = (244, 176, 60)

LOOKS = []         # (name, fn, poses dict, palette), in the sheet's order


def look(name, poses, **pal):
    """Register a look: `poses` says which columns are which (`idle`, `move`, `fly`: lists of columns), `pal` its
    colours. The function draws pose `f` (a column) on `d`."""
    def deco(fn):
        LOOKS.append((name, fn, poses, pal))
        return fn
    return deco


def also(name, fn, poses, **pal):
    LOOKS.append((name, fn, poses, pal))


def eye(d, x, y, r=0.7):
    Ell(x, y, r, r).draw(d, fill=BLACK)


# -- Hoppers: a rabbit, and a hare of the snow -----------------------------------------------------------------

RABBIT = dict(idle=[0, 1], move=[2, 3])


def rabbit(d, f, p):
    fur, belly = p["fur"], p["belly"]
    x, y = MID, FOOT
    if f < 2:
        # sitting: a round body, a head up at its front, its ears (one folded as it listens)
        Ell(x - 4.6, y - 3.2, 1.7, 1.6).draw(d, fill=WHITE)
        cel(d, Ell(x - 0.8, y - 4.0, 4.6, 4.0), fur, sh=(1.0, 0.9), lw=0.9)
        cel(d, Ell(x + 2.2, y - 0.9, 2.0, 1.0), belly, sh=None, lw=0.7)
        cel(d, Limb([(x + 2.6, y - 8.6), (x + 1.6 if f == 0 else x - 0.4, y - 13.0 if f == 0 else y - 11.4)], [1.1, 0.8]), fur, sh=None, lw=0.8)
        cel(d, Limb([(x + 3.8, y - 8.8), (x + 4.2, y - 13.4)], [1.1, 0.8]), fur, sh=None, lw=0.8)
        cel(d, Ell(x + 3.4, y - 7.0, 2.7, 2.4), fur, sh=(0.6, 0.5), lw=0.9)
        eye(d, x + 4.4, y - 7.4)
        Ell(x + 6.0, y - 6.6, 0.5, 0.4).draw(d, fill=(236, 150, 160))
    else:
        # running: stretched out, ears laid back, hind legs out behind (2) or gathered under it (3)
        up = 2.5 if f == 2 else 3.4
        Ell(x - 5.8, y - up - 2.6, 1.5, 1.4).draw(d, fill=WHITE)
        cel(d, Ell(x - 0.4, y - up - 2.4, 5.6, 3.1), fur, sh=(1.0, 0.8), lw=0.9)
        if f == 2:
            cel(d, Limb([(x - 4.0, y - up - 1.0), (x - 7.6, y - 0.6)], [1.3, 0.8]), fur, sh=None, lw=0.8)
            cel(d, Limb([(x + 3.6, y - up - 1.0), (x + 7.0, y - 0.8)], [1.0, 0.7]), fur, sh=None, lw=0.8)
        else:
            cel(d, Limb([(x - 3.0, y - up - 0.6), (x - 0.6, y - up + 2.2)], [1.3, 0.8]), fur, sh=None, lw=0.8)
            cel(d, Limb([(x + 2.6, y - up - 0.6), (x + 1.4, y - up + 2.0)], [1.0, 0.7]), fur, sh=None, lw=0.8)
        cel(d, Limb([(x + 3.2, y - up - 5.0), (x - 0.6, y - up - 6.6)], [1.0, 0.7]), fur, sh=None, lw=0.8)
        cel(d, Ell(x + 4.6, y - up - 4.0, 2.6, 2.2), fur, sh=(0.6, 0.5), lw=0.9)
        eye(d, x + 5.6, y - up - 4.4)


also("rabbit", rabbit, RABBIT, fur=(176, 132, 96), belly=(232, 214, 190))
also("hare_snow", rabbit, RABBIT, fur=(244, 246, 250), belly=(255, 255, 255))
also("hare_sand", rabbit, RABBIT, fur=(214, 176, 120), belly=(244, 226, 190))
also("rabbit_dusk", rabbit, RABBIT, fur=(120, 100, 96), belly=(190, 170, 160))


# -- Birds: one that pecks about on the ground and takes off -----------------------------------------------------

BIRD = dict(idle=[0, 1], move=[0], fly=[2, 3, 4, 3])


def bird(d, f, p):
    body, wing, breast, beak = p["body"], p["wing"], p.get("breast", p["body"]), p.get("beak", BEAK)
    x, y = MID, FOOT
    if f < 2:
        # on the ground: a plump body, a head up (0) or down at the ground (1), a tail up behind
        hx, hy = (x + 3.0, y - 6.4) if f == 0 else (x + 4.4, y - 2.6)
        d.line([(x - 0.6, y - 0.2), (x - 0.6, y - 2.0)], fill=ink(beak), width=0.6)
        d.line([(x + 1.2, y - 0.2), (x + 1.2, y - 2.0)], fill=ink(beak), width=0.6)
        cel(d, Poly([(x - 2.6, y - 3.4), (x - 6.2, y - 5.6), (x - 5.6, y - 3.0)]), wing, sh=None, lw=0.8)
        cel(d, Ell(x, y - 3.8, 3.6, 2.9), body, sh=(0.8, 0.7), lw=0.9)
        cel(d, Ell(x - 0.6, y - 4.0, 2.6, 1.7), wing, sh=None, lw=0.6)
        Ell(x + 1.6, y - 2.6, 1.6, 1.2).draw(d, fill=breast)
        cel(d, Ell(hx, hy, 2.1, 1.9), body, sh=(0.5, 0.4), lw=0.9)
        Poly([(hx + 1.7, hy - 0.5), (hx + 3.6, hy + (0.2 if f == 0 else 1.0)), (hx + 1.7, hy + 0.7)]).draw(d, fill=beak, outline=ink(beak), width=0.5)
        eye(d, hx + 0.7, hy - 0.5, 0.55)
    else:
        # flying, seen from above (the client turns it the way it flies): its wings out to both sides, spread
        # (2), half drawn in (3), swept back (4), its tail a fan behind
        x, y = MID, MID
        span = {2: 6.6, 3: 4.8, 4: 2.6}[f]
        sweep = {2: 0.0, 3: 1.4, 4: 3.2}[f]
        for side in (-1, 1):
            w = Poly([(x + 2.0, y + side * 0.8), (x + 1.2 - sweep * 0.5, y + side * span), (x - 1.6 - sweep, y + side * (span - 0.4)),
                      (x - 2.4, y + side * 0.8)])
            cel(d, w, wing, sh=None, lw=0.8)
        cel(d, Poly([(x - 2.8, y - 1.0), (x - 6.8, y - 2.0), (x - 6.8, y + 2.0), (x - 2.8, y + 1.0)]), wing, sh=None, lw=0.8)
        cel(d, Ell(x, y, 3.8, 2.1), body, sh=(0.6, 0.6), lw=0.9)
        cel(d, Ell(x + 3.7, y, 1.9, 1.7), body, sh=None, lw=0.9)
        Poly([(x + 5.2, y - 0.7), (x + 7.4, y), (x + 5.2, y + 0.7)]).draw(d, fill=beak, outline=ink(beak), width=0.5)


also("sparrow", bird, BIRD, body=(176, 130, 92), wing=(120, 86, 62), breast=(232, 214, 190))
also("crow", bird, BIRD, body=(58, 56, 72), wing=(40, 38, 52), beak=(86, 84, 96))
also("gull", bird, BIRD, body=(250, 250, 248), wing=(176, 184, 196))
also("dove", bird, BIRD, body=(246, 244, 238), wing=(222, 220, 226), beak=(236, 150, 150))
also("pigeon", bird, BIRD, body=(140, 148, 168), wing=(100, 108, 130), breast=(150, 130, 170), beak=(210, 190, 170))
also("parrot", bird, BIRD, body=(226, 66, 58), wing=(52, 110, 214), breast=(250, 204, 70), beak=(60, 56, 60))
also("finch_snow", bird, BIRD, body=(250, 250, 252), wing=(210, 216, 228), beak=(70, 70, 80))
also("ashbird", bird, BIRD, body=(96, 84, 88), wing=(64, 54, 60), breast=(236, 120, 60), beak=(240, 170, 80))
also("bluebird", bird, BIRD, body=(96, 156, 232), wing=(62, 110, 196), breast=(250, 206, 150))


# -- What flutters: a butterfly, a moth, a dragonfly, a bat -----------------------------------------------------

FLUTTER = dict(idle=[0, 1, 2, 1], move=[0, 1, 2, 1], fly=[0, 1, 2, 1])


def butterfly(d, f, p):
    wing, spot = p["wing"], p.get("spot", WHITE)
    x, y = MID, MID
    k = (1.0, 0.6, 0.2)[f]      # how far open its wings are
    for side in (-1, 1):
        up = Poly([(x, y - 0.6), (x + side * 5.2 * k, y - 4.6), (x + side * 6.0 * k, y - 0.8), (x + side * 1.0 * k, y + 0.6)])
        lo = Poly([(x, y + 0.4), (x + side * 4.4 * k, y + 0.6), (x + side * 3.6 * k, y + 4.0), (x + side * 0.6 * k, y + 2.2)])
        cel(d, up, wing, sh=None, lw=0.8)
        cel(d, lo, shade(wing, 0.5), sh=None, lw=0.8)
        if k > 0.5:
            Ell(x + side * 3.8 * k, y - 2.2, 0.9, 0.9).draw(d, fill=spot)
    cel(d, Ell(x, y, 0.8, 2.6), BLACK, sh=None, lw=0.5)


def dragonfly(d, f, p):
    body, wing = p["body"], (226, 240, 250)
    x, y = MID, MID
    k = (1.0, 0.7, 0.35)[f]
    for side in (-1, 1):
        for back in (0.0, 2.2):
            w = Poly([(x + 1.0 - back, y), (x + 2.2 - back, y + side * 5.6 * k), (x - 0.4 - back, y + side * 6.0 * k), (x - 0.6 - back, y)])
            w.draw(d, fill=wing, outline=mix(wing, body, 0.5), width=0.5)
    cel(d, Limb([(x + 3.6, y), (x - 6.4, y)], [1.1, 0.6]), body, sh=None, lw=0.7)
    cel(d, Ell(x + 4.0, y, 1.3, 1.2), shade(body, 0.6), sh=None, lw=0.7)


def bat(d, f, p):
    fur = p["fur"]
    x, y = MID, MID
    lift = (-4.6, -0.8, 3.0)[f]
    for side in (-1, 1):
        w = Poly([(x + side * 1.0, y - 0.8), (x + side * 5.0, y + lift - 1.2), (x + side * 9.0, y + lift + 0.6),
                  (x + side * 6.6, y + lift * 0.4 + 2.2), (x + side * 4.6, y + lift * 0.3 + 1.2), (x + side * 2.6, y + 2.4), (x + side * 1.0, y + 1.6)])
        cel(d, w, shade(fur, 0.5), sh=None, lw=0.8)
    cel(d, Ell(x, y + 0.2, 1.9, 2.4), fur, sh=None, lw=0.8)
    for side in (-1, 1):
        Poly([(x + side * 0.4, y - 1.8), (x + side * 1.8, y - 4.2), (x + side * 1.9, y - 1.4)]).draw(d, fill=fur, outline=ink(fur), width=0.5)
    Ell(x - 0.7, y - 0.6, 0.4, 0.4).draw(d, fill=p.get("eye", (250, 220, 120)))
    Ell(x + 0.7, y - 0.6, 0.4, 0.4).draw(d, fill=p.get("eye", (250, 220, 120)))


also("butterfly_yellow", butterfly, FLUTTER, wing=(250, 212, 72))
also("butterfly_white", butterfly, FLUTTER, wing=(250, 250, 244), spot=(120, 120, 140))
also("butterfly_orange", butterfly, FLUTTER, wing=(244, 140, 48), spot=(40, 38, 46))
also("butterfly_blue", butterfly, FLUTTER, wing=(70, 150, 250), spot=(200, 236, 255))
also("butterfly_pink", butterfly, FLUTTER, wing=(250, 160, 196))
also("moth_pale", butterfly, FLUTTER, wing=(206, 214, 190), spot=(120, 130, 110))
also("moth_ember", butterfly, FLUTTER, wing=(255, 150, 60), spot=(255, 236, 160))
also("moth_neon", butterfly, FLUTTER, wing=(120, 250, 240), spot=(255, 255, 255))
also("dragonfly_blue", dragonfly, FLUTTER, body=(60, 150, 230))
also("dragonfly_red", dragonfly, FLUTTER, body=(226, 80, 60))
also("bat", bat, FLUTTER, fur=(78, 66, 96))


# -- Scuttlers: a crab, a lizard, a rat, a frog -----------------------------------------------------------------

SCUTTLE = dict(idle=[0, 1], move=[2, 3])


def crab(d, f, p):
    shell = p["shell"]
    x, y = MID, FOOT
    step = (0.0, 0.0, 0.8, -0.8)[f]
    up = 2.2 if f == 1 else 0.0      # its claws up, alarmed
    for side in (-1, 1):
        for k in range(3):
            fx = x + side * (2.6 + k * 1.3)
            d.line([(fx, y - 2.6), (fx + side * 1.6, y - 0.4 + (step if (k + (side > 0)) % 2 else -step))], fill=ink(shell), width=0.8)
        cel(d, Limb([(x + side * 3.2, y - 3.6), (x + side * 5.6, y - 5.2 - up)], [0.9, 0.9]), shell, sh=None, lw=0.7)
        cel(d, Ell(x + side * 6.4, y - 5.8 - up, 1.8, 1.4), lit(shell, 0.3), sh=None, lw=0.8)
    cel(d, Ell(x, y - 3.2, 4.4, 2.8), shell, sh=(0.9, 0.8), lw=0.9)
    for side in (-1, 1):
        d.line([(x + side * 1.4, y - 5.4), (x + side * 1.6, y - 7.0)], fill=ink(shell), width=0.6)
        Ell(x + side * 1.6, y - 7.4, 0.8, 0.8).draw(d, fill=BLACK)


def lizard(d, f, p):
    skin = p["skin"]
    x, y = MID, FOOT
    bend = (0.0, 0.0, 1.0, -1.0)[f]
    tail = Limb([(x - 2.6, y - 1.8), (x - 5.6, y - 1.4 + bend), (x - 9.0, y - 1.8 - bend)], [1.2, 0.8, 0.3])
    cel(d, tail, skin, sh=None, lw=0.8)
    for (lx, s) in ((-2.0, 1), (2.4, -1)):
        d.line([(x + lx, y - 1.6), (x + lx + s * bend - 1.0, y + 0.2)], fill=ink(skin), width=0.9)
        d.line([(x + lx, y - 2.2), (x + lx - s * bend + 1.0, y - 3.8)], fill=ink(skin), width=0.9)
    cel(d, Ell(x, y - 2.0, 4.0, 1.7), skin, sh=(0.7, 0.5), lw=0.9)
    hx = x + 4.6
    hy = y - 2.4 - (1.2 if f == 1 else 0.0)
    cel(d, Ell(hx, hy, 2.2, 1.5), skin, sh=None, lw=0.9)
    eye(d, hx + 0.6, hy - 0.5, 0.5)
    if "crest" in p:
        for k in range(4):
            Poly([(x - 2.4 + k * 1.6, y - 3.4), (x - 1.6 + k * 1.6, y - 5.0), (x - 0.8 + k * 1.6, y - 3.4)]).draw(d, fill=p["crest"])


def rat(d, f, p):
    fur = p["fur"]
    x, y = MID, FOOT
    stretch = (0.0, 0.0, 0.8, -0.4)[f]
    d.line([(x - 3.8, y - 1.6), (x - 7.0, y - 0.8), (x - 9.4, y - 2.0 + stretch)], fill=(214, 150, 150), width=0.8)
    cel(d, Ell(x - 0.4, y - 2.6, 4.2 + stretch, 2.5), fur, sh=(0.8, 0.7), lw=0.9)
    hx, hy = x + 4.2 + stretch, y - 2.4 - (1.6 if f == 1 else 0.0)
    cel(d, Poly([(hx - 1.6, hy - 1.6), (hx + 2.8, hy + 0.2), (hx - 1.6, hy + 1.6)]), fur, sh=None, lw=0.9)
    cel(d, Ell(hx - 1.2, hy - 1.8, 1.2, 1.2), mix(fur, (236, 170, 170), 0.5), sh=None, lw=0.6)
    eye(d, hx + 0.2, hy - 0.4, 0.5)
    for lx in (-2.4, 1.8):
        d.line([(x + lx, y - 0.8), (x + lx + (0.8 if f == 2 else -0.4 if f == 3 else 0), y)], fill=ink(fur), width=0.8)


def frog(d, f, p):
    skin, belly = p["skin"], p.get("belly", (232, 236, 180))
    x, y = MID, FOOT
    if f < 2:
        # squatting, its throat out as it croaks (1)
        for side in (-1, 1):
            cel(d, Ell(x - 2.2 + side * 0.2, y - 1.4, 2.6, 1.6), shade(skin, 0.4), sh=None, lw=0.8)
        cel(d, Ell(x, y - 3.0, 3.8, 2.9), skin, sh=(0.8, 0.7), lw=0.9)
        cel(d, Ell(x + 2.0, y - 2.0, 1.6 + (1.0 if f == 1 else 0), 1.3 + (0.7 if f == 1 else 0)), belly, sh=None, lw=0.6)
        for ex in (1.0, 3.4):
            cel(d, Ell(x + ex, y - 5.4, 1.2, 1.2), skin, sh=None, lw=0.8)
            eye(d, x + ex + 0.2, y - 5.5, 0.6)
    else:
        # leaping: stretched (2), legs trailing; then gathered to land (3)
        up = 3.0
        if f == 2:
            cel(d, Limb([(x - 3.0, y - up - 1.2), (x - 6.4, y - up + 1.0), (x - 9.0, y - up + 0.2)], [1.2, 0.9, 0.5]), shade(skin, 0.4), sh=None, lw=0.8)
        else:
            cel(d, Limb([(x - 2.0, y - up - 0.4), (x - 4.4, y - up + 2.0), (x - 1.4, y - up + 2.6)], [1.2, 0.9, 0.5]), shade(skin, 0.4), sh=None, lw=0.8)
        cel(d, Ell(x, y - up - 2.2, 4.4, 2.5), skin, sh=(0.8, 0.6), lw=0.9)
        Ell(x + 1.6, y - up - 1.2, 2.0, 1.0).draw(d, fill=belly)
        cel(d, Ell(x + 3.0, y - up - 4.2, 1.2, 1.2), skin, sh=None, lw=0.8)
        eye(d, x + 3.2, y - up - 4.3, 0.6)
        cel(d, Limb([(x + 3.2, y - up - 1.0), (x + 5.8, y - up + 0.6)], [0.8, 0.5]), skin, sh=None, lw=0.7)


also("crab", crab, SCUTTLE, shell=(232, 96, 70))
also("crab_blue", crab, SCUTTLE, shell=(86, 150, 220))
also("lizard_sand", lizard, SCUTTLE, skin=(206, 170, 104))
also("lizard_green", lizard, SCUTTLE, skin=(104, 196, 96))
also("salamander", lizard, SCUTTLE, skin=(60, 52, 60), crest=(255, 140, 50))
also("skitter", lizard, SCUTTLE, skin=(150, 170, 190), crest=(110, 230, 240))
also("rat", rat, SCUTTLE, fur=(126, 114, 118))
also("rat_dark", rat, SCUTTLE, fur=(84, 76, 92))
also("frog", frog, SCUTTLE, skin=(110, 190, 86))
also("frog_blue", frog, SCUTTLE, skin=(60, 120, 240), belly=(250, 220, 80))
also("frog_red", frog, SCUTTLE, skin=(232, 70, 60), belly=(60, 60, 90))


# -- On and in the water: a duck, a fish leaping, a fin, a koi under the surface ---------------------------------

SWIM = dict(idle=[0, 1], move=[0, 1], dip=[2])


def duck(d, f, p):
    body, head, bill = p["body"], p["head"], p.get("bill", BEAK)
    x, y = MID, FOOT - 3.0
    bob = 0.5 if f == 1 else 0.0
    if f == 2:
        # dabbling: its tail up and its head under
        cel(d, Poly([(x - 3.6, y - 0.2), (x - 0.6, y - 7.4), (x + 2.6, y - 0.2)]), body, sh=(0.8, 0.0), lw=0.9)
        Poly([(x - 1.4, y - 6.2), (x - 0.6, y - 8.6), (x + 0.4, y - 6.2)]).draw(d, fill=WHITE, outline=ink(body), width=0.5)
    else:
        cel(d, Poly([(x - 6.4, y - 3.6 + bob), (x - 3.0, y - 2.6 + bob), (x - 3.8, y - 0.6 + bob)]), body, sh=None, lw=0.8)
        cel(d, Ell(x - 0.6, y - 2.2 + bob, 5.0, 2.7), body, sh=(0.9, 0.7), lw=0.9)
        cel(d, Ell(x - 1.2, y - 2.4 + bob, 3.0, 1.5), shade(body, 0.4), sh=None, lw=0.6)
        cel(d, Limb([(x + 3.0, y - 3.2 + bob), (x + 3.8, y - 6.0 + bob)], [1.3, 1.2]), head, sh=None, lw=0.8)
        cel(d, Ell(x + 4.2, y - 6.8 + bob, 2.1, 1.9), head, sh=(0.5, 0.4), lw=0.9)
        Poly([(x + 5.8, y - 7.2 + bob), (x + 8.2, y - 6.4 + bob), (x + 5.8, y - 5.8 + bob)]).draw(d, fill=bill, outline=ink(bill), width=0.5)
        eye(d, x + 4.8, y - 7.2 + bob, 0.5)


def fish(d, f, p):
    scale = p["scale"]
    x, y = MID, MID
    ang = (-58.0, 0.0, 58.0)[f]      # rising, level, diving
    ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))

    def at(u, v):
        return (x + u * ca - v * sa, y + u * sa + v * ca)
    cel(d, Poly([at(-3.4, 0), at(-6.8, -2.6), at(-6.2, 0), at(-6.8, 2.6)]), shade(scale, 0.5), sh=None, lw=0.8)
    cel(d, Poly([at(5.2, 0), at(2.0, -2.5), at(-2.0, -2.0), at(-4.0, 0), at(-2.0, 2.0), at(2.0, 2.5)]), scale, sh=(0.6, 0.6), lw=0.9)
    Poly([at(0.6, -2.3), at(-1.6, -4.0), at(-2.0, -2.0)]).draw(d, fill=shade(scale, 0.5), outline=ink(scale), width=0.5)
    Ell(*at(3.2, -0.6), 0.6, 0.6).draw(d, fill=BLACK)


def fin(d, f, p):
    x, y = MID, FOOT - 2.0
    lean = 0.8 if f == 1 else 0.0
    cel(d, Poly([(x - 4.2, y), (x - 1.4 + lean, y - 8.6), (x + 0.6 + lean, y - 8.0), (x + 3.8, y)]), p["skin"], sh=(1.2, 0.0), lw=0.9)


def koi(d, f, p):
    # seen from above, under the surface: the client draws it faint
    scale, patch = p["scale"], p.get("patch", WHITE)
    x, y = MID, MID
    wag = (1.4, -1.4)[f % 2]
    cel(d, Poly([(x - 4.0, y), (x - 8.0, y - 2.2 + wag), (x - 7.0, y + wag * 0.4), (x - 8.0, y + 2.2 + wag)]), scale, sh=None, lw=0.6)
    cel(d, Poly([(x + 6.0, y), (x + 2.4, y - 2.4), (x - 2.0, y - 1.8), (x - 4.4, y + wag * 0.2), (x - 2.0, y + 1.8), (x + 2.4, y + 2.4)]),
        scale, sh=None, lw=0.6)
    Ell(x + 0.6, y - 0.2, 1.8, 1.3).draw(d, fill=patch)
    Ell(x - 2.4, y + 0.4, 1.0, 0.8).draw(d, fill=patch)


also("duck", duck, SWIM, body=(168, 126, 92), head=(44, 120, 84))
also("swan", duck, SWIM, body=(252, 252, 250), head=(252, 252, 250), bill=(240, 130, 60))
also("duck_mandarin", duck, SWIM, body=(232, 150, 70), head=(92, 60, 140), bill=(230, 80, 70))
also("fish", fish, dict(idle=[1], move=[0, 1, 2]), scale=(170, 196, 214))
also("fish_gold", fish, dict(idle=[1], move=[0, 1, 2]), scale=(244, 160, 60))
also("fin", fin, dict(idle=[0, 1], move=[0, 1]), skin=(96, 110, 130))
also("koi", koi, dict(idle=[0, 1], move=[0, 1]), scale=(244, 120, 50), patch=(252, 248, 240))
also("koi_white", koi, dict(idle=[0, 1], move=[0, 1]), scale=(250, 246, 238), patch=(236, 90, 50))


# -- What the wind rolls, and what soars over it all ---------------------------------------------------------------

def tumbleweed(d, f, p):
    twig = p["twig"]
    x, y = MID, FOOT - 5.6
    turn = f * math.pi / 8
    cel(d, Ell(x, y, 5.6, 5.4), mix(twig, (255, 255, 255), 0.12), sh=(1.2, 1.0), lw=1.0)
    for k in range(8):
        a = turn + k * math.pi / 4
        r0, r1 = 1.2, 5.0
        d.line([(x + math.cos(a) * r0, y + math.sin(a) * r0), (x + math.cos(a + 0.5) * r1, y + math.sin(a + 0.5) * r1)],
               fill=ink(twig), width=0.7)
        d.line([(x + math.cos(a + 0.3) * 3.2, y + math.sin(a + 0.3) * 3.2), (x + math.cos(a - 0.4) * 4.6, y + math.sin(a - 0.4) * 4.6)],
               fill=shade(twig, 0.6), width=0.6)


def soarer(d, f, p):
    # a great bird seen from above, high up (the client turns it the way it flies): wings spread wide (0) or a
    # little drawn in (1), fingers at their tips, a fan of a tail
    body, wing = p["body"], p["wing"]
    x, y = MID, MID
    k = 0.86 if f == 1 else 1.0
    for side in (-1, 1):
        w = Poly([(x + 1.6, y + side * 1.0), (x + 2.8, y + side * 5.4 * k), (x + 1.2, y + side * 9.6 * k),
                  (x - 1.2, y + side * 9.1 * k), (x - 1.8, y + side * 5.0 * k), (x - 1.6, y + side * 1.0)])
        cel(d, w, wing, sh=None, lw=0.9)
        for j in range(3):
            d.line([(x - 0.2, y + side * (6.6 + j * 1.0) * k), (x - 2.6, y + side * (7.1 + j * 1.0) * k)], fill=ink(wing), width=0.5)
    cel(d, Poly([(x - 1.0, y - 1.6), (x - 5.6, y - 2.6), (x - 5.6, y + 2.6), (x - 1.0, y + 1.6)]), wing, sh=None, lw=0.8)
    cel(d, Ell(x, y, 3.0, 1.9), body, sh=None, lw=0.9)
    cel(d, Ell(x + 3.3, y, 1.5, 1.5), p.get("head", body), sh=None, lw=0.8)
    Poly([(x + 4.4, y - 0.5), (x + 6.0, y), (x + 4.4, y + 0.5)]).draw(d, fill=BEAK, outline=ink(BEAK), width=0.4)


def drone(d, f, p):
    hull = p["hull"]
    x, y = MID, MID
    for side in (-1, 1):
        d.line([(x, y), (x + side * 6.0, y - 2.0)], fill=ink(hull), width=1.0)
        blur = Ell(x + side * 6.4, y - 2.8, 4.0 if f == 0 else 2.6, 1.0)
        blur.draw(d, fill=(220, 236, 250, 150), outline=(150, 170, 200, 200), width=0.4)
    cel(d, Ell(x, y, 3.6, 2.6), hull, sh=(0.8, 0.7), lw=0.9)
    Ell(x + 1.2, y + 0.6, 1.3, 1.1).draw(d, fill=p["lamp"], outline=ink(hull), width=0.5)


also("tumbleweed", tumbleweed, dict(idle=[0], move=[0, 1, 2, 3]), twig=(196, 160, 104))
also("tumbleweed_rust", tumbleweed, dict(idle=[0], move=[0, 1, 2, 3]), twig=(170, 110, 86))
also("vulture", soarer, dict(idle=[0], move=[0], fly=[0, 0, 0, 1]), body=(74, 62, 60), wing=(56, 46, 46), head=(214, 120, 110))
also("eagle", soarer, dict(idle=[0], move=[0], fly=[0, 0, 0, 1]), body=(120, 84, 56), wing=(96, 66, 46), head=(250, 250, 246))
also("albatross", soarer, dict(idle=[0], move=[0], fly=[0, 0, 0, 1]), body=(250, 250, 248), wing=(200, 206, 216))
also("crane", soarer, dict(idle=[0], move=[0], fly=[0, 0, 1, 1]), body=(252, 252, 250), wing=(244, 244, 246), head=(226, 66, 58))
also("drone", drone, dict(idle=[0, 1], move=[0, 1], fly=[0, 1]), hull=(210, 218, 230), lamp=(110, 240, 250))
also("drone_city", drone, dict(idle=[0, 1], move=[0, 1], fly=[0, 1]), hull=(70, 76, 96), lamp=(255, 90, 190))


# ---------------------------------------------------------------------------------------------------------------

def render(fn, f, pal):
    s = SCALE * SS
    img = Image.new("RGBA", (CELL * s, CELL * s), CLEAR)
    d = ScaledDraw(ImageDraw.Draw(img), s, img)
    fn(d, f, pal)
    return add_contour(img.resize((CELL * SCALE, CELL * SCALE), Image.LANCZOS), scale=1)


def columns(poses):
    return sorted({c for cols in poses.values() for c in cols})


def sheet():
    cell = CELL * SCALE
    img = Image.new("RGBA", (COLS * cell, len(LOOKS) * cell), CLEAR)
    index = {}
    for row, (name, fn, poses, pal) in enumerate(LOOKS):
        assert name not in index, f"two looks called {name}"
        for c in columns(poses):
            assert c < COLS, f"{name}: pose {c} is past the sheet's {COLS} columns"
            img.paste(render(fn, c, pal), (c * cell, row * cell))
        index[name] = dict(row=row, **poses)
    return img, index


def gallery(out_dir):
    os.makedirs(out_dir, exist_ok=True)
    img, index = sheet()
    cell = CELL * SCALE
    k = 4
    grounds = ((128, 206, 80), (250, 231, 176), (240, 244, 250), (104, 134, 122), (74, 186, 240), (62, 66, 84))
    per = 14
    names = list(index)
    for page in range(0, len(names), per):
        some = names[page:page + per]
        out = Image.new("RGBA", (COLS * cell * k, len(some) * cell * k), (0, 0, 0, 255))
        for i, name in enumerate(some):
            row = index[name]["row"]
            band = Image.new("RGBA", (COLS * cell * k, cell * k), grounds[(page // per + i) % len(grounds)] + (255,))
            strip = img.crop((0, row * cell, COLS * cell, (row + 1) * cell)).resize((COLS * cell * k, cell * k), Image.NEAREST)
            band.alpha_composite(strip)
            ImageDraw.Draw(band).text((6, 4), name, fill=(0, 0, 0, 255))
            out.paste(band, (0, i * cell * k))
        out.save(os.path.join(out_dir, f"wildlife_{page // per}.png"))
    print(f"{len(names)} looks in {out_dir}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--gallery", help="write pictures of every look here to look at, and nothing into sprites/")
    args = ap.parse_args()
    if args.gallery:
        gallery(args.gallery)
        return
    img, index = sheet()
    img.save(os.path.join(ROOT, "sprites", "wildlife.png"), optimize=True)
    with open(os.path.join(ROOT, "sprites", "wildlife.json"), "w") as f:
        json.dump({"cell": CELL, "scale": SCALE, "cols": COLS, "foot": FOOT, "looks": index}, f, indent=1)
        f.write("\n")
    print(f"sprites/wildlife.png: {img.width}x{img.height}, {len(index)} looks; sprites/wildlife.json")


if __name__ == "__main__":
    main()
