#!/usr/bin/env python3
"""The MMO's pets (design/mmo.md, *Pets*; common/model `Pet`; client/render `PetFollow`, `PetSprites`): the small
creatures a town's shop sells, which follow whoever bought them about the world. One sheet, `sprites/pets.png`, a
row a pet and a column a pose, and `sprites/pets.json`, which says which row each pet is (by its key, `Pet.all`'s)
and which columns are its poses: the client reads both.

    python3 scripts/generate_pets.py                   # -> sprites/pets.png, sprites/pets.json
    python3 scripts/generate_pets.py --gallery /tmp/p  # look at them: every pose four times the size on the grounds
                                                       # of the towns, and each pet beside a character for scale

Requires Pillow. A cell is CELL units square (the world's units: a character stands 44 tall), written at SCALE
texels a unit as the characters are; a pet faces right (the client turns it over for the left), three quarters to
us, and stands on the line FOOT down its cell, the middle of its cell across. Those that float or flutter are drawn
standing on the line all the same: the client lifts them off it.

**They are made to be cute** (the owner's ask: "The pets should be cute to make players want to have a collection of
them following"): a chibi's proportions, a head as big as the body or bigger, big round glossy eyes with two
catchlights, a blush on the cheek, a small smile, stubby legs; bold shapes and flat colour, since a pet is drawn
about half a character's height. In the game's hand (sprite_base): flat fills, one shadow tone, inked in its own hue,
ringed as the characters are.

The poses, in order (`POSES`): standing (0), standing with its eyes shut (1, a blink: the client blinks it now and
then), a step (2, legs apart, or wings up) and the next (3, legs under, wings down), sitting (4, settled by its owner
a while), and happy (5, eyes shut in a smile, mouth open: as it is adopted, and now and then with a heart over it).
"""

import argparse
import json
import math
import os
import sys

from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sprite_base import CLEAR, Ell, Limb, Poly, ScaledDraw, add_contour, arc_pts, blob, cel, ink, lit, mix, shade, stroke  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CELL = 32          # units a cell is across and down
SCALE = 2          # texels a unit
SS = 4             # drawn this many times as big again and resampled down
FOOT = 29.0        # where a pet stands in its cell, down it
MID = 15.0         # ...and across it (a little left of the middle: a pet faces right, its head out in front)

# The poses, a column each
STAND, BLINK, STEP_A, STEP_B, SIT, HAPPY = range(6)
POSES = dict(idle=[STAND], blink=[BLINK], move=[STEP_A, STEP_B], sit=[SIT], happy=[HAPPY])
COLS = 6

EYE = (34, 26, 40)
SHINE = (255, 255, 255)
BLUSH = (255, 140, 160)
NOSE = (44, 34, 40)
MOUTH = (120, 46, 58)
TONGUE = (240, 110, 120)

PETS = []          # (key, fn, palette), in Pet.all's order (the client finds them by key)


def pet(key, **pal):
    def deco(fn):
        PETS.append((key, fn, pal))
        return fn
    return deco


# -- The face: what makes a pet cute ----------------------------------------------------------------------------

def eye(d, x, y, r, f, glint=1.0, colour=EYE):
    """A pet's eye at (x, y), `r` across its half: big, round and glossy (a big catchlight high on the side the
    light is, a small one low on the other); shut in a line on a blink, and in a happy arc on HAPPY."""
    if f == BLINK:
        stroke(d, [(x - r * 0.9, y + 0.1), (x, y + r * 0.35), (x + r * 0.9, y + 0.1)], 0.75, colour)
        return
    if f == HAPPY:
        stroke(d, [(x - r * 0.95, y + r * 0.35), (x, y - r * 0.55), (x + r * 0.95, y + r * 0.35)], 0.85, colour)
        return
    Ell(x, y, r * 0.86, r).draw(d, fill=colour)
    Ell(x - r * 0.3, y - r * 0.38, r * 0.36 * glint, r * 0.36 * glint).draw(d, fill=SHINE)
    Ell(x + r * 0.32, y + r * 0.36, r * 0.16, r * 0.16).draw(d, fill=SHINE)


def blush(d, x, y, rx=1.5, ry=0.85, colour=BLUSH):
    Ell(x, y, rx, ry).draw(d, fill=colour + (170,))


def smile(d, x, y, f, w=1.0, colour=MOUTH, cat=True):
    """A small mouth: a cat's "w" (or a plain smile), open with its tongue showing when HAPPY."""
    if f == HAPPY:
        Poly(arc_pts(x, y - 0.2, 1.35 * w, 1.5, 0, 180, 10)).draw(d, fill=colour)
        Ell(x, y + 0.65, 0.85 * w, 0.55).draw(d, fill=TONGUE)
        return
    if cat:
        stroke(d, [(x - 1.3 * w, y - 0.2), (x - 0.65 * w, y + 0.45), (x, y - 0.05), (x + 0.65 * w, y + 0.45),
                   (x + 1.3 * w, y - 0.2)], 0.55, colour)
    else:
        stroke(d, [(x - 1.0 * w, y - 0.15), (x, y + 0.5), (x + 1.0 * w, y - 0.15)], 0.6, colour)


def lift(f):
    """How far up the whole pet is drawn in a pose: a step's spring (STEP_A), happy's little jump."""
    return {STEP_A: 0.8, HAPPY: 1.2}.get(f, 0.0)


def stub(d, x, y, w, h, colour, lw=0.8):
    """A stubby leg, its foot at (x, y): a rounded upright."""
    cel(d, Limb([(x, y - h), (x, y - w * 0.6)], [w, w * 1.05]), colour, sh=None, lw=lw)


# -- The pets, in Pet.all's order -------------------------------------------------------------------------------

@pet("corgi", fur=(236, 150, 72), white=(252, 246, 236), inner=(250, 186, 176))
def corgi(d, f, p):
    fur, white = p["fur"], p["white"]
    x, y = MID, FOOT - lift(f)
    sit = f == SIT
    # far legs, then the tail's fluff, the body, the near legs
    if not sit:
        a = 1.0 if f == STEP_A else -0.6 if f == STEP_B else 0.0
        stub(d, x - 4.6 - a, y, 1.35, 3.6, shade(fur))
        stub(d, x + 2.8 + a, y, 1.35, 3.6, shade(fur))
    blob(d, [Ell(x - 8.4, y - 6.4 + (1.6 if sit else 0), 2.3, 2.0), Ell(x - 9.4, y - 7.6 + (1.6 if sit else 0), 1.6, 1.4)],
         white, sh=None, lw=0.8)
    if sit:
        cel(d, Ell(x - 2.4, y - 4.8, 5.4, 4.6), fur, sh=(0.9, 0.9), lw=0.9)
        cel(d, Ell(x - 0.4, y - 3.4, 3.0, 2.8), white, sh=None, lw=0.7)
        stub(d, x + 1.8, y, 1.4, 5.2, fur)
        cel(d, Ell(x - 4.4, y - 1.0, 2.6, 1.6), fur, sh=None, lw=0.8)
    else:
        a = -0.8 if f == STEP_A else 0.6 if f == STEP_B else 0.0
        cel(d, Ell(x - 2.0, y - 5.2, 7.2, 3.9), fur, sh=(0.9, 0.9), lw=0.9)
        cel(d, Ell(x - 1.4, y - 3.2, 5.0, 1.7), white, sh=None, lw=0.6)
        stub(d, x - 5.8 + a, y, 1.45, 3.4, fur)
        stub(d, x + 1.8 - a, y, 1.45, 3.4, fur)
    # the head: big and round, a white blaze down its middle to the muzzle, ears up tall
    hx, hy = x + 4.2, y - (13.6 if sit else 12.2)
    for ex, lean in ((hx - 3.0, -1.6), (hx + 2.2, 1.0)):
        e = Poly([(ex - 2.0, hy - 3.2), (ex + lean, hy - 9.6), (ex + 2.4, hy - 3.0)])
        cel(d, e, fur, sh=None, lw=0.9)
        Poly([(ex - 0.9, hy - 3.6), (ex + lean * 0.7, hy - 7.8), (ex + 1.3, hy - 3.5)]).draw(d, fill=p["inner"])
    cel(d, Ell(hx, hy, 6.4, 5.6), fur, sh=(0.7, 0.8), lw=0.9)
    Poly([(hx + 0.6, hy - 5.4), (hx + 2.0, hy - 5.4), (hx + 3.4, hy - 0.4), (hx + 0.4, hy - 0.4)]).draw(d, fill=white)
    cel(d, Ell(hx + 3.4, hy + 1.8, 3.6, 2.8), white, sh=None, lw=0.7)
    Ell(hx + 6.2, hy + 0.6, 1.05, 0.8).draw(d, fill=NOSE)
    eye(d, hx + 1.6, hy - 1.0, 1.55, f)
    eye(d, hx + 5.0, hy - 1.2, 1.25, f, glint=0.8)
    blush(d, hx - 0.6, hy + 1.8)
    smile(d, hx + 4.8, hy + 2.6, f, w=0.9)


@pet("penguin", fluff=(170, 176, 190), cap=(52, 56, 74), face=(250, 250, 252), beak=(54, 50, 62), feet=(250, 160, 70))
def penguin(d, f, p):
    fluff = p["fluff"]
    x, y = MID + 1.0, FOOT - lift(f)
    squash = 0.6 if f == SIT else 0.0
    # its feet, out in front of it
    a = 0.8 if f == STEP_A else -0.8 if f == STEP_B else 0.0
    for fx in (x - 2.4 - a, x + 2.6 + a):
        cel(d, Ell(fx, y - 0.6, 1.9, 0.9), p["feet"], sh=None, lw=0.7)
    # one fluffy round of it, a cap of dark over its head, a white face
    rx, ry = 7.6 + squash, 9.0 - squash * 2
    cy = y - ry - 0.4
    puffs = [Ell(x, cy, rx, ry)] + [Ell(x + math.cos(t) * rx * 0.94, cy + math.sin(t) * ry * 0.94, 1.6, 1.5)
                                   for t in (math.radians(a2) for a2 in range(20, 360, 40))]
    blob(d, puffs, fluff, sh=(0.9, 0.9), lw=0.9)
    cap = d.sub()
    Ell(x, cy, rx, ry).draw(cap, fill=p["cap"])
    Ell(x + 2.2, cy + 2.4, rx * 0.86, ry * 0.86).draw(cap, fill=CLEAR)
    Poly([(x - rx, cy + 1.0), (x - rx, cy + ry), (x + rx, cy + ry), (x + rx, cy + 2.0)]).draw(cap, fill=CLEAR)
    clip = d.sub()
    Ell(x, cy, rx, ry).draw(clip, fill=(255, 255, 255))
    d.merge(cap, clip=clip)
    cel(d, Ell(x + 2.2, cy - 0.6, 4.8, 4.4), p["face"], sh=None, lw=0.6)
    # flippers out, waving a little as it waddles
    fl = 0.5 if f == STEP_A else -0.5 if f == STEP_B else 0.0
    cel(d, Limb([(x - rx + 1.4, cy + 1.0), (x - rx - 1.4, cy + 4.6 + fl)], [1.5, 0.9]), shade(fluff), sh=None, lw=0.7)
    cel(d, Limb([(x + rx - 1.0, cy + 1.8), (x + rx + 1.2, cy + 5.0 - fl)], [1.3, 0.8]), shade(fluff), sh=None, lw=0.7)
    eye(d, x + 0.8, cy - 1.0, 1.45, f)
    eye(d, x + 4.4, cy - 1.0, 1.25, f, glint=0.8)
    blush(d, x - 0.4, cy + 1.6)
    blush(d, x + 5.6, cy + 1.6, rx=1.0)
    Poly([(x + 2.0, cy + 0.6), (x + 4.0, cy + 0.6), (x + 3.0, cy + 2.2)]).draw(d, fill=p["beak"])
    if f == HAPPY:
        Ell(x + 3.0, cy + 2.6, 0.9, 0.7).draw(d, fill=TONGUE)


@pet("hedgehog", spines=(132, 96, 70), tips=(214, 182, 140), face=(246, 222, 186), inner=(240, 170, 160))
def hedgehog(d, f, p):
    x, y = MID, FOOT - lift(f)
    a = 0.7 if f == STEP_A else -0.7 if f == STEP_B else 0.0
    if f != SIT:
        for lx in (x - 4.0 - a, x + 1.6 + a):
            stub(d, lx, y, 1.2, 2.4, shade(p["face"]))
    # the spines: a dome of points, lighter at their tips
    cx, cy = x - 1.4, y - 6.2 + (0.6 if f == SIT else 0.0)
    pts = []
    n = 15
    for i in range(n + 1):
        t = math.pi * (1.0 + i / n * 1.05) - 0.08
        r = 8.2 if i % 2 == 0 else 6.4
        pts.append((cx + math.cos(t) * r * 1.05, cy + math.sin(t) * r * 0.86))
    pts += [(cx + 5.0, cy + 4.0), (cx - 7.6, cy + 4.6)]
    cel(d, Poly(pts), p["spines"], sh=(0.9, 0.9), lw=0.9)
    for i in range(1, n, 2):
        t = math.pi * (1.0 + (i - 0.5) / n * 1.05)
        sx, sy = cx + math.cos(t) * 5.0, cy + math.sin(t) * 4.0
        stroke(d, [(sx, sy), (sx + math.cos(t) * 1.4, sy + math.sin(t) * 1.2)], 0.6, p["tips"])
    # the face: a cream pear with a pointed snout, out in front of the spines
    hx, hy = x + 4.0, y - 6.0 + (0.6 if f == SIT else 0.0)
    snout = Poly(arc_pts(hx - 0.6, hy, 4.4, 4.0, 90, 270, 10) + [(hx + 2.6, hy - 2.4), (hx + 6.6, hy + 0.4), (hx + 2.4, hy + 3.4)])
    cel(d, snout, p["face"], sh=(0.6, 0.7), lw=0.85)
    cel(d, Ell(hx - 2.6, hy - 3.8, 1.5, 1.4), p["face"], sh=None, lw=0.7)
    Ell(hx - 2.6, hy - 3.7, 0.7, 0.6).draw(d, fill=p["inner"])
    Ell(hx + 6.5, hy + 0.3, 1.0, 0.85).draw(d, fill=NOSE)
    eye(d, hx + 0.6, hy - 0.8, 1.35, f)
    blush(d, hx - 0.6, hy + 1.8, rx=1.3)
    smile(d, hx + 3.6, hy + 2.0, f, w=0.7, cat=False)


@pet("turtle", shell=(96, 170, 92), plates=(150, 206, 120), skin=(170, 220, 150), rim=(222, 200, 130))
def turtle(d, f, p):
    x, y = MID - 0.5, FOOT - lift(f) * 0.6
    a = 0.8 if f == STEP_A else -0.8 if f == STEP_B else 0.0
    # flippers: the far ones, the shell, the near ones and the head
    cel(d, Limb([(x - 4.0, y - 2.6), (x - 7.4 - a, y - 0.6)], [1.6, 1.0]), shade(p["skin"]), sh=None, lw=0.7)
    cel(d, Limb([(x + 3.6, y - 2.8), (x + 6.6 + a, y - 0.4)], [1.6, 1.0]), shade(p["skin"]), sh=None, lw=0.7)
    cel(d, Ell(x - 0.4, y - 3.2, 7.4, 2.4), p["rim"], sh=None, lw=0.8)
    dome = Poly(arc_pts(x - 0.4, y - 3.0, 7.2, 7.4, 180, 360, 18))
    cel(d, dome, p["shell"], sh=(0.9, 0.9), lw=0.9)
    for (px, py, r) in ((x - 0.4, y - 6.4, 2.4), (x - 4.2, y - 4.6, 1.8), (x + 3.4, y - 4.6, 1.8)):
        hexa = Poly([(px + math.cos(math.radians(k * 60)) * r, py + math.sin(math.radians(k * 60)) * r * 0.8) for k in range(6)])
        hexa.draw(d, fill=p["plates"], outline=ink(p["shell"]), width=0.5)
    cel(d, Limb([(x - 3.4, y - 2.4), (x - 5.0 + a, y - 1.0)], [1.7, 1.2]), p["skin"], sh=None, lw=0.7)
    cel(d, Limb([(x + 3.4, y - 2.4), (x + 5.2 - a, y - 1.0)], [1.7, 1.2]), p["skin"], sh=None, lw=0.7)
    # the head, big for it, held up and out (in when it sits)
    hx, hy = (x + 7.6, y - 7.6) if f != SIT else (x + 6.8, y - 6.0)
    cel(d, Limb([(x + 4.2, y - 3.6), (hx - 1.0, hy + 1.4)], [1.8, 2.0]), p["skin"], sh=None, lw=0.7)
    cel(d, Ell(hx, hy, 4.0, 3.6), p["skin"], sh=(0.6, 0.6), lw=0.85)
    eye(d, hx - 0.4, hy - 0.6, 1.45, f)
    eye(d, hx + 2.6, hy - 0.6, 1.05, f, glint=0.7)
    blush(d, hx - 1.8, hy + 1.6, rx=1.2)
    smile(d, hx + 1.6, hy + 1.8, f, w=0.8, cat=False)


@pet("ghost", sheet=(246, 248, 255), shadow=(200, 210, 240))
def ghost(d, f, p):
    x, y = MID + 0.5, FOOT - 1.0 - lift(f)
    w = 6.8
    top = y - 18.0 + (1.6 if f == SIT else 0.0)
    # a round top, a skirt that ripples at its hem (the two steps ripple it the two ways)
    phase = {STEP_A: 0.0, STEP_B: math.pi}.get(f, math.pi * 0.5)
    pts = arc_pts(x, top + w, w, w, 180, 360, 16)
    hem = []
    for i in range(9):
        t = i / 8.0
        hx = x + w + 0.6 - t * (2 * w + 1.2)
        hy = y - 0.6 + math.sin(t * math.pi * 3.0 + phase) * 1.1 + (1.0 if i % 2 else 0.0)
        hem.append((hx, hy))
    body = Poly(pts + [(x + w + 0.6, y - 3.0)] + hem + [(x - w - 0.6, y - 3.0)])
    cel(d, body, p["sheet"], sh=(1.2, 1.0), tone=p["shadow"], lw=0.9)
    # little arms out, waving as it goes
    wave = 0.8 if f == STEP_A else -0.8 if f == STEP_B else 0.0
    cel(d, Limb([(x - w + 0.6, top + 9.0), (x - w - 2.0, top + 7.0 + wave)], [1.2, 1.0]), p["sheet"], tone=p["shadow"],
        sh=None, lw=0.7)
    cel(d, Limb([(x + w - 0.6, top + 9.6), (x + w + 2.0, top + 8.0 - wave)], [1.2, 1.0]), p["sheet"], tone=p["shadow"],
        sh=None, lw=0.7)
    ey = top + w + 0.4
    eye(d, x + 0.2, ey, 1.7, f)
    eye(d, x + 4.2, ey, 1.4, f, glint=0.8)
    blush(d, x - 1.6, ey + 2.4)
    blush(d, x + 5.6, ey + 2.4, rx=1.1)
    if f == HAPPY:
        smile(d, x + 2.2, ey + 3.0, f, w=0.8)
    else:
        Ell(x + 2.2, ey + 3.0, 0.7, 0.8).draw(d, fill=MOUTH)


@pet("bot", hull=(236, 242, 248), band=(70, 200, 210), screen=(36, 44, 70), glow=(120, 250, 255), lamp=(255, 110, 150))
def bot(d, f, p):
    x, y = MID + 0.5, FOOT - 2.0 - lift(f)
    cy = y - 8.6 + (1.0 if f == SIT else 0.0)
    # its thrusters' glow under it, flickering the two steps' ways
    jet = {STEP_A: 1.0, STEP_B: 0.7}.get(f, 0.85)
    for jx in (x - 3.0, x + 3.0):
        Ell(jx, y + 0.4, 1.3, 1.6 * jet).draw(d, fill=p["glow"] + (150,))
        Ell(jx, y + 0.1, 0.6, 0.8 * jet).draw(d, fill=(255, 255, 255, 220))
    for jx in (x - 3.0, x + 3.0):
        cel(d, Ell(jx, y - 1.4, 1.8, 1.2), shade(p["hull"], 2.0), sh=None, lw=0.7)
    # the antenna, its lamp bobbing
    bob = 0.6 if f == STEP_A else -0.3 if f == STEP_B else 0.0
    stroke(d, [(x + 0.6, cy - 6.6), (x + 1.4, cy - 10.0 + bob)], 0.7, ink(p["hull"]))
    cel(d, Ell(x + 1.5, cy - 10.6 + bob, 1.3, 1.3), p["lamp"], sh=None, lw=0.6)
    Ell(x + 1.1, cy - 11.0 + bob, 0.45, 0.45).draw(d, fill=SHINE)
    # a round body, a teal band round it, a dark screen for a face with its eyes lit on it
    cel(d, Ell(x, cy, 7.2, 6.8), p["hull"], sh=(1.0, 1.0), lw=0.9)
    clip = d.sub()
    Ell(x, cy, 7.2, 6.8).draw(clip, fill=(255, 255, 255))
    layer = d.sub()
    Poly([(x - 8, cy + 2.6), (x + 8, cy + 2.6), (x + 8, cy + 4.2), (x - 8, cy + 4.2)]).draw(layer, fill=p["band"])
    d.merge(layer, clip=clip)
    Ell(x, cy, 7.2, 6.8).draw(d, fill=None, outline=ink(p["hull"]), width=0.9)
    sc = Poly([(x - 1.0, cy - 3.4), (x + 6.0, cy - 3.4), (x + 6.6, cy + 1.6), (x - 1.6, cy + 1.6)])
    cel(d, sc, p["screen"], sh=None, lw=0.7)
    g = p["glow"]
    if f == BLINK:
        for ex in (x + 1.4, x + 4.2):
            stroke(d, [(ex - 0.8, cy - 1.0), (ex + 0.8, cy - 1.0)], 0.7, g)
    elif f == HAPPY:
        for ex in (x + 1.4, x + 4.2):
            stroke(d, [(ex - 0.9, cy - 0.4), (ex, cy - 1.6), (ex + 0.9, cy - 0.4)], 0.7, g)
    else:
        for ex in (x + 1.4, x + 4.2):
            Ell(ex, cy - 1.0, 0.9, 1.2).draw(d, fill=g)
            Ell(ex - 0.3, cy - 1.4, 0.3, 0.3).draw(d, fill=SHINE)
    stroke(d, [(x + 2.0, cy + 0.4), (x + 2.8, cy + 0.9), (x + 3.6, cy + 0.4)], 0.5, g)
    blush(d, x - 2.4, cy + 1.6, rx=1.3, ry=0.7)
    Ell(x - 3.6, cy - 3.6, 1.6, 1.0).draw(d, fill=(255, 255, 255, 200))


@pet("dragon", scales=(232, 84, 74), belly=(255, 214, 150), horn=(255, 236, 190), wing=(250, 160, 90))
def dragon(d, f, p):
    sc = p["scales"]
    x, y = MID - 0.5, FOOT - lift(f) * 0.5
    # the tail, curling up behind to a spade
    cel(d, Limb([(x - 3.0, y - 3.0), (x - 7.4, y - 2.6), (x - 9.4, y - 5.6)], [2.0, 1.4, 0.8]), sc, sh=None, lw=0.8)
    cel(d, Poly([(x - 9.4, y - 5.0), (x - 11.2, y - 7.6), (x - 8.0, y - 7.6)]), sc, sh=None, lw=0.7)
    # wings: up on one step, down on the other, folded sitting
    up = {STEP_A: 1.0, STEP_B: -0.4, SIT: -0.8}.get(f, 0.4)
    for wx, k, col in ((x - 2.6, 0.8, shade(p["wing"])), (x + 0.6, 1.0, p["wing"])):
        tip = (wx - 6.0 * k, y - 11.5 - up * 5.0 * k)
        mem = Poly([(wx, y - 8.6), tip, (wx - 5.0 * k, y - 8.6 - up * 2.0), (wx - 3.2 * k, y - 7.0 - up * 1.0),
                    (wx - 1.4 * k, y - 6.2)])
        cel(d, mem, col, sh=None, lw=0.8)
        stroke(d, [(wx, y - 8.6), tip], 0.6, ink(sc))
    # a round body and its belly, two short legs
    cel(d, Ell(x - 0.8, y - 5.2, 4.8, 4.6), sc, sh=(0.8, 0.8), lw=0.9)
    cel(d, Ell(x + 1.0, y - 4.6, 2.8, 3.4), p["belly"], sh=None, lw=0.6)
    a = 0.6 if f == STEP_A else -0.6 if f == STEP_B else 0.0
    stub(d, x - 2.4 - a, y, 1.4, 2.4, sc)
    stub(d, x + 1.6 + a, y, 1.4, 2.4, sc)
    # the head, big, two cream horns, a snout with nostrils
    hx, hy = x + 3.8, y - 12.0
    for hx0, lean in ((hx - 2.4, -1.4), (hx + 0.6, 0.0)):
        cel(d, Limb([(hx0, hy - 3.8), (hx0 + lean - 0.4, hy - 7.6)], [1.1, 0.4]), p["horn"], sh=None, lw=0.6)
    cel(d, Ell(hx, hy, 5.8, 5.2), sc, sh=(0.7, 0.7), lw=0.9)
    cel(d, Ell(hx + 4.0, hy + 1.8, 3.0, 2.4), sc, sh=None, lw=0.8)
    Ell(hx + 5.4, hy + 0.9, 0.45, 0.35).draw(d, fill=ink(sc))
    eye(d, hx + 0.6, hy - 1.2, 1.6, f)
    blush(d, hx - 1.4, hy + 1.8)
    smile(d, hx + 4.0, hy + 3.2, f, w=0.8, cat=False)
    if f == HAPPY:
        # a little puff of flame for joy
        Ell(hx + 7.8, hy + 2.6, 1.2, 0.9).draw(d, fill=(255, 190, 80, 220))
        Ell(hx + 8.8, hy + 2.2, 0.7, 0.6).draw(d, fill=(255, 236, 150, 220))


@pet("fennec", fur=(238, 206, 152), cream=(255, 244, 222), inner=(250, 180, 168), tip=(130, 92, 70))
def fennec(d, f, p):
    fur = p["fur"]
    x, y = MID - 0.5, FOOT - lift(f)
    sit = f == SIT
    # the fluffy tail with its dark tip
    tail = [Ell(x - 7.4, y - 5.0 - (1.4 if sit else 0), 3.0, 2.2), Ell(x - 9.6, y - 6.6 - (1.4 if sit else 0), 2.0, 1.7)]
    blob(d, tail, fur, sh=None, lw=0.8)
    Ell(x - 10.4, y - 7.2 - (1.4 if sit else 0), 1.3, 1.1).draw(d, fill=p["tip"])
    a = 0.9 if f == STEP_A else -0.7 if f == STEP_B else 0.0
    if not sit:
        stub(d, x - 4.0 - a, y, 1.1, 3.8, shade(fur))
        stub(d, x + 2.2 + a, y, 1.1, 3.8, shade(fur))
        cel(d, Ell(x - 1.2, y - 5.4, 5.6, 3.4), fur, sh=(0.8, 0.8), lw=0.9)
        cel(d, Ell(x + 0.4, y - 4.2, 3.4, 1.6), p["cream"], sh=None, lw=0.6)
        stub(d, x - 4.8 + a * 0.5, y, 1.2, 3.6, fur)
        stub(d, x + 1.4 - a * 0.5, y, 1.2, 3.6, fur)
    else:
        cel(d, Ell(x - 1.4, y - 4.6, 4.6, 4.2), fur, sh=(0.8, 0.8), lw=0.9)
        cel(d, Ell(x + 0.6, y - 4.0, 2.6, 2.8), p["cream"], sh=None, lw=0.6)
        stub(d, x + 1.6, y, 1.2, 5.0, fur)
    # the head and its enormous ears
    hx, hy = x + 3.8, y - (12.8 if sit else 11.6)
    for ex, lean in ((hx - 3.6, -3.2), (hx + 1.4, 1.6)):
        e = Poly([(ex - 2.4, hy - 2.4), (ex + lean, hy - 12.0), (ex + 2.8, hy - 2.2)])
        cel(d, e, fur, sh=None, lw=0.9)
        Poly([(ex - 1.2, hy - 3.0), (ex + lean * 0.8, hy - 10.0), (ex + 1.6, hy - 2.8)]).draw(d, fill=p["inner"])
    cel(d, Ell(hx, hy, 5.4, 4.6), fur, sh=(0.6, 0.7), lw=0.9)
    cel(d, Ell(hx + 3.2, hy + 1.6, 3.0, 2.2), p["cream"], sh=None, lw=0.7)
    Ell(hx + 5.8, hy + 0.7, 0.9, 0.7).draw(d, fill=NOSE)
    eye(d, hx + 1.0, hy - 0.8, 1.45, f)
    eye(d, hx + 4.2, hy - 0.9, 1.15, f, glint=0.8)
    blush(d, hx - 0.8, hy + 1.6, rx=1.3)
    smile(d, hx + 4.2, hy + 2.4, f, w=0.8)


@pet("owlet", down=(170, 140, 116), chest=(240, 226, 200), disc=(252, 244, 228), iris=(255, 196, 60), beak=(240, 170, 70))
def owlet(d, f, p):
    x, y = MID + 0.5, FOOT - lift(f)
    cy = y - 8.4 + (0.3 if f == SIT else 0.0)
    # tiny feet, a round fluffy body, wings flapping
    for fx in (x - 1.6, x + 1.8):
        stroke(d, [(fx - 0.8, y - 0.2), (fx, y - 1.6), (fx + 0.8, y - 0.2)], 0.6, p["beak"])
    flap = {STEP_A: 1.0, STEP_B: -0.6, SIT: -1.0}.get(f, 0.0)
    for side, col in ((-1, shade(p["down"])), (1, p["down"])):
        wx = x + side * 6.4
        wing = Poly([(x + side * 4.4, cy - 2.0), (wx + side * 2.6, cy - 2.0 - flap * 4.0), (wx + side * 1.2, cy + 3.6 - flap * 1.2),
                     (x + side * 4.6, cy + 3.4)])
        cel(d, wing, col, sh=None, lw=0.8)
    puffs = [Ell(x, cy, 6.6, 7.4)] + [Ell(x + math.cos(t) * 6.2, cy + 1.0 + math.sin(t) * 6.6, 1.5, 1.4)
                                     for t in (math.radians(a) for a in range(30, 160, 30))]
    blob(d, puffs, p["down"], sh=(0.8, 0.9), lw=0.9)
    cel(d, Ell(x + 0.6, cy + 2.8, 3.6, 3.6), p["chest"], sh=None, lw=0.6)
    for k in range(3):
        stroke(d, [(x - 0.8 + k * 1.4, cy + 2.0 + (k % 2) * 1.2), (x - 0.2 + k * 1.4, cy + 2.6 + (k % 2) * 1.2)], 0.4,
               shade(p["chest"], 1.6))
    # its tufts, and the two discs of its face with great round eyes, gold round black
    for tx, lean in ((x - 3.0, -1.8), (x + 3.6, 1.6)):
        cel(d, Poly([(tx - 1.4, cy - 5.6), (tx + lean, cy - 9.6), (tx + 1.4, cy - 5.8)]), p["down"], sh=None, lw=0.8)
    for ex, r in ((x - 0.6, 2.7), (x + 3.6, 2.4)):
        cel(d, Ell(ex, cy - 2.4, r, r), p["disc"], sh=None, lw=0.6)
    for ex, r in ((x - 0.6, 1.9), (x + 3.6, 1.6)):
        if f in (BLINK, HAPPY):
            eye(d, ex, cy - 2.4, r * 0.9, f)
        else:
            Ell(ex, cy - 2.4, r, r).draw(d, fill=p["iris"])
            eye(d, ex + 0.2, cy - 2.3, r * 0.62, f)
    Poly([(x + 1.2, cy - 1.2), (x + 2.6, cy - 1.2), (x + 1.9, cy + 0.6)]).draw(d, fill=p["beak"], outline=ink(p["beak"]),
                                                                            width=0.4)
    blush(d, x - 2.6, cy + 0.6, rx=1.1)
    blush(d, x + 5.6, cy + 0.6, rx=0.9)


@pet("kitten", fur=(70, 64, 92), rim=(118, 110, 150), inner=(250, 168, 186), iris=(150, 230, 110), sock=(240, 236, 246))
def kitten(d, f, p):
    fur = p["fur"]
    x, y = MID - 0.5, FOOT - lift(f)
    sit = f == SIT
    # the tail, up and curled at its tip
    sway = 0.8 if f == STEP_A else -0.8 if f == STEP_B else 0.0
    cel(d, Limb([(x - 5.0, y - 4.6), (x - 8.2, y - 7.6), (x - 8.6 + sway, y - 12.4), (x - 7.0 + sway, y - 13.6)],
                [1.3, 1.1, 0.9, 0.8]), fur, sh=None, lw=0.8)
    a = 0.9 if f == STEP_A else -0.7 if f == STEP_B else 0.0
    if not sit:
        stub(d, x - 3.8 - a, y, 1.1, 3.6, shade(fur))
        stub(d, x + 2.0 + a, y, 1.1, 3.6, shade(fur))
        cel(d, Ell(x - 1.0, y - 5.2, 5.4, 3.4), fur, sh=(0.8, 0.8), hi=(0.6, 0.6), hi_tone=p["rim"], lw=0.9)
        for lx in (x - 4.6 + a * 0.5, x + 1.2 - a * 0.5):
            stub(d, lx, y, 1.2, 3.6, fur)
            Ell(lx, y - 0.7, 1.15, 0.8).draw(d, fill=p["sock"])
    else:
        cel(d, Ell(x - 1.2, y - 4.6, 4.4, 4.4), fur, sh=(0.8, 0.8), hi=(0.6, 0.6), hi_tone=p["rim"], lw=0.9)
        stub(d, x + 1.6, y, 1.2, 5.0, fur)
        Ell(x + 1.6, y - 0.7, 1.15, 0.8).draw(d, fill=p["sock"])
    hx, hy = x + 3.6, y - (12.6 if sit else 11.4)
    for ex, lean in ((hx - 3.2, -1.2), (hx + 2.0, 1.4)):
        e = Poly([(ex - 2.2, hy - 2.8), (ex + lean, hy - 8.2), (ex + 2.4, hy - 2.6)])
        cel(d, e, fur, sh=None, lw=0.9)
        Poly([(ex - 1.0, hy - 3.2), (ex + lean * 0.8, hy - 6.6), (ex + 1.2, hy - 3.1)]).draw(d, fill=p["inner"])
    cel(d, Ell(hx, hy, 5.8, 5.0), fur, sh=(0.6, 0.7), hi=(0.5, 0.5), hi_tone=p["rim"], lw=0.9)
    for ex, r, g in ((hx + 0.8, 1.6, 1.0), (hx + 4.2, 1.35, 0.8)):
        if f in (BLINK, HAPPY):
            eye(d, ex, hy - 0.6, r, f, colour=(250, 240, 250))
        else:
            Ell(ex, hy - 0.6, r * 0.92, r * 1.08).draw(d, fill=p["iris"])
            Ell(ex + 0.1, hy - 0.5, r * 0.4, r * 0.85).draw(d, fill=EYE)
            Ell(ex - r * 0.35, hy - 1.1, r * 0.3 * g, r * 0.3 * g).draw(d, fill=SHINE)
    Poly([(hx + 2.4, hy + 1.2), (hx + 3.6, hy + 1.2), (hx + 3.0, hy + 1.9)]).draw(d, fill=p["inner"])
    blush(d, hx - 0.8, hy + 2.0, rx=1.3)
    smile(d, hx + 3.0, hy + 2.6, f, w=0.8, colour=(250, 200, 220))
    for k in (-0.5, 0.5):
        stroke(d, [(hx + 5.4, hy + 1.6 + k), (hx + 7.6, hy + 1.2 + k * 2.2)], 0.3, (220, 214, 236))


@pet("frog", skin=(110, 210, 80), belly=(240, 248, 190), eye=(232, 52, 52), feet=(255, 150, 60), stripe=(70, 120, 220))
def frog(d, f, p):
    sk = p["skin"]
    x, y = MID, FOOT - lift(f) * (2.6 if f == STEP_A else 1.0)
    crouch = f in (STAND, BLINK, SIT, STEP_B)
    # landing from a hop it squashes a little, sitting it settles lower still
    sq = {STEP_B: 0.5, SIT: 0.9}.get(f, 0.0)
    # hind legs, folded crouching or thrown out behind mid-hop
    if crouch:
        cel(d, Ell(x - 4.6, y - 2.6, 3.4, 2.6), sk, sh=None, lw=0.8)
        cel(d, Ell(x - 3.6, y - 0.4, 2.4, 0.8), p["feet"], sh=None, lw=0.6)
    else:
        cel(d, Limb([(x - 3.6, y - 3.4), (x - 7.4, y - 1.6), (x - 9.6, y + 0.4)], [1.8, 1.2, 0.8]), sk, sh=None, lw=0.8)
        cel(d, Ell(x - 10.0, y + 0.4, 1.6, 0.7), p["feet"], sh=None, lw=0.6)
    # a round body, a pale belly, the blue stripe along its flank
    cel(d, Ell(x, y - 5.0 + sq * 0.6, 6.2 + sq * 0.5, 4.8 - sq * 0.6), sk, sh=(0.8, 0.8), lw=0.9)
    cel(d, Ell(x + 2.0, y - 3.4 + sq * 0.3, 3.6, 2.6 - sq * 0.3), p["belly"], sh=None, lw=0.6)
    stroke(d, [(x - 4.6, y - 4.6 + sq * 0.5), (x - 1.4, y - 3.0 + sq * 0.3)], 0.9, p["stripe"])
    fx = x + 3.6 + (0.9 if f == STEP_B else 0.0)
    stub(d, fx, y, 0.9, 2.4 - sq, sk)
    cel(d, Ell(fx + 0.4, y - 0.3, 1.5, 0.6), p["feet"], sh=None, lw=0.5)
    # the head: wide, two great red eyes sitting up on top of it
    hx, hy = x + 3.4, y - 9.4 + sq * 1.2
    cel(d, Ell(hx, hy, 5.2, 3.6), sk, sh=(0.6, 0.6), lw=0.9)
    for ex, r in ((hx - 2.2, 2.3), (hx + 2.4, 2.0)):
        cel(d, Ell(ex, hy - 3.0, r, r), sk, sh=None, lw=0.8)
        if f in (BLINK, HAPPY):
            eye(d, ex, hy - 3.0, r * 0.75, f)
        else:
            Ell(ex, hy - 3.0, r * 0.82, r * 0.82).draw(d, fill=p["eye"])
            Ell(ex + 0.2, hy - 2.9, r * 0.3, r * 0.62).draw(d, fill=EYE)
            Ell(ex - r * 0.3, hy - 3.5, r * 0.24, r * 0.24).draw(d, fill=SHINE)
    blush(d, hx - 2.2, hy + 1.2, rx=1.2)
    blush(d, hx + 3.6, hy + 1.2, rx=1.0)
    if f == HAPPY:
        smile(d, hx + 1.0, hy + 1.2, f, w=1.0)
    else:
        stroke(d, [(hx - 2.0, hy + 0.9), (hx + 1.0, hy + 1.8), (hx + 4.0, hy + 0.9)], 0.6, ink(sk))


@pet("lamb", wool=(252, 252, 255), face=(112, 102, 134), hoof=(70, 64, 86), bell=(255, 206, 80), bow=(130, 190, 250))
def lamb(d, f, p):
    x, y = MID + 0.5, FOOT - 1.4 - lift(f)
    cy = y - 7.6 + (0.8 if f == SIT else 0.0)
    a = 0.7 if f == STEP_A else -0.7 if f == STEP_B else 0.0
    # little dark legs dangling under the cloud of it
    if f != SIT:
        for lx in (x - 3.6 - a, x - 1.2 + a, x + 1.6 - a, x + 3.8 + a):
            stroke(d, [(lx, cy + 3.6), (lx, y)], 1.0, p["hoof"])
    # a cloud of wool
    puffs = [Ell(x - 0.6, cy, 6.4, 4.4)]
    for t in range(0, 360, 36):
        r = math.radians(t)
        puffs.append(Ell(x - 0.6 + math.cos(r) * 5.8, cy + math.sin(r) * 3.8, 2.2, 2.0))
    blob(d, puffs, p["wool"], sh=(0.8, 1.0), tone=(206, 214, 236), lw=0.9)
    # its face, dark, with floppy ears, a tuft of wool on top, a bell on a blue ribbon
    hx, hy = x + 5.2, cy - 2.6
    for ex, ey, lean in ((hx - 3.2, hy - 0.6, -1.6), (hx + 2.6, hy - 0.2, 1.4)):
        cel(d, Ell(ex + lean * 0.4, ey + 0.6, 1.8, 1.0), p["face"], sh=None, lw=0.7)
    cel(d, Ell(hx, hy + 0.4, 4.0, 4.0), p["face"], sh=(0.4, 0.4), lw=0.85)
    blob(d, [Ell(hx - 0.6, hy - 3.0, 2.0, 1.4), Ell(hx + 1.0, hy - 3.2, 1.6, 1.2)], p["wool"], sh=None, lw=0.7)
    for ex, r in ((hx - 0.9, 1.4), (hx + 2.0, 1.2)):
        if f in (BLINK, HAPPY):
            eye(d, ex, hy + 0.3, r, f, colour=(250, 248, 255))
        else:
            Ell(ex, hy + 0.3, r * 0.86, r).draw(d, fill=(250, 248, 255))
            Ell(ex + 0.15, hy + 0.45, r * 0.6, r * 0.75).draw(d, fill=EYE)
            Ell(ex - 0.15, hy, r * 0.25, r * 0.25).draw(d, fill=SHINE)
    blush(d, hx - 1.6, hy + 2.0, rx=1.0, ry=0.6)
    smile(d, hx + 0.8, hy + 2.6, f, w=0.6, colour=(250, 200, 220), cat=False)
    stroke(d, [(hx - 3.4, hy + 3.4), (hx + 0.4, hy + 4.4)], 0.9, p["bow"])
    cel(d, Ell(hx - 1.4, hy + 5.2, 1.1, 1.1), p["bell"], sh=None, lw=0.6)


@pet("red_panda", fur=(214, 92, 44), mask=(252, 244, 236), dark=(72, 40, 40), ring=(150, 64, 34))
def red_panda(d, f, p):
    fur = p["fur"]
    x, y = MID - 0.5, FOOT - lift(f)
    sit = f == SIT
    # the great ringed tail
    tpts = [(x - 4.0, y - 4.4), (x - 8.2, y - 5.4), (x - 10.4, y - 9.0), (x - 9.8, y - 12.0)]
    tail = Limb(tpts, [2.0, 2.4, 2.2, 1.6])
    cel(d, tail, fur, sh=None, lw=0.8)
    clip = d.sub()
    tail.draw(clip, fill=(255, 255, 255))
    layer = d.sub()
    for k, (bx, by) in enumerate([(x - 6.6, y - 5.2), (x - 9.4, y - 7.2), (x - 10.2, y - 10.4)]):
        Ell(bx, by, 2.6, 0.9).draw(layer, fill=p["ring"])
    d.merge(layer, clip=clip)
    tail.draw(d, fill=None, outline=ink(fur), width=0.8)
    a = 0.9 if f == STEP_A else -0.7 if f == STEP_B else 0.0
    if not sit:
        stub(d, x - 3.6 - a, y, 1.3, 3.4, shade(p["dark"]))
        stub(d, x + 2.0 + a, y, 1.3, 3.4, shade(p["dark"]))
        cel(d, Ell(x - 1.0, y - 5.0, 5.6, 3.6), fur, sh=(0.8, 0.8), lw=0.9)
        cel(d, Ell(x + 0.2, y - 2.8, 3.8, 1.4), p["dark"], sh=None, lw=0.6)
        stub(d, x - 4.4 + a * 0.5, y, 1.4, 3.4, p["dark"])
        stub(d, x + 1.2 - a * 0.5, y, 1.4, 3.4, p["dark"])
    else:
        cel(d, Ell(x - 1.2, y - 4.6, 4.6, 4.4), fur, sh=(0.8, 0.8), lw=0.9)
        cel(d, Ell(x + 0.4, y - 3.0, 2.6, 2.2), p["dark"], sh=None, lw=0.6)
        stub(d, x + 1.6, y, 1.4, 5.0, p["dark"])
    hx, hy = x + 3.6, y - (12.6 if sit else 11.2)
    for ex in (hx - 3.6, hx + 2.6):
        cel(d, Ell(ex, hy - 4.0, 2.0, 1.9), fur, sh=None, lw=0.8)
        Ell(ex, hy - 4.0, 1.4, 1.3).draw(d, fill=p["mask"])
        Ell(ex, hy - 3.7, 0.8, 0.7).draw(d, fill=p["dark"])
    cel(d, Ell(hx, hy, 6.0, 5.0), fur, sh=(0.6, 0.7), lw=0.9)
    # its white mask: brows over the eyes, cheeks and muzzle, and the russet tear-marks under the eyes
    for ex, r in ((hx + 0.6, 1.5), (hx + 4.0, 1.25)):
        Ell(ex - 0.2, hy - 2.8, r * 0.9, 0.7).draw(d, fill=p["mask"])
    cel(d, Ell(hx + 2.6, hy + 2.0, 3.6, 2.4), p["mask"], sh=None, lw=0.6)
    Ell(hx - 2.2, hy + 1.4, 1.6, 1.4).draw(d, fill=p["mask"])
    Ell(hx + 5.2, hy + 1.0, 0.9, 0.7).draw(d, fill=NOSE)
    eye(d, hx + 0.6, hy - 0.8, 1.5, f)
    eye(d, hx + 4.0, hy - 0.9, 1.2, f, glint=0.8)
    blush(d, hx - 1.2, hy + 2.6, rx=1.2)
    smile(d, hx + 3.6, hy + 2.6, f, w=0.8)


@pet("axolotl", skin=(255, 172, 196), belly=(255, 214, 226), gill=(236, 80, 130), glow=(255, 150, 220))
def axolotl(d, f, p):
    sk = p["skin"]
    x, y = MID - 1.0, FOOT - lift(f) * 0.6
    # its tail with a fin along it, swaying the steps' ways
    sway = 0.9 if f == STEP_A else -0.9 if f == STEP_B else 0.0
    fin = Limb([(x - 3.0, y - 3.6), (x - 7.4, y - 3.4 + sway * 0.4), (x - 11.0, y - 4.6 + sway)], [2.6, 2.2, 0.6])
    cel(d, fin, p["belly"], sh=None, lw=0.7)
    cel(d, Limb([(x - 3.0, y - 3.6), (x - 7.4, y - 3.4 + sway * 0.4), (x - 10.6, y - 4.4 + sway)], [1.6, 1.2, 0.4]), sk,
        sh=None, lw=0.7)
    a = 0.7 if f == STEP_A else -0.7 if f == STEP_B else 0.0
    # sitting, its legs tucked under and its body down on the ground
    low = 1.0 if f == SIT else 0.0
    for lx in (x - 2.6 - a, x + 2.8 + a):
        stub(d, lx, y, 0.9, 2.6 - low, shade(sk))
    cel(d, Ell(x, y - 4.2 + low, 5.2, 3.2), sk, sh=(0.7, 0.8), lw=0.9)
    cel(d, Ell(x + 0.8, y - 2.6 + low, 3.4, 1.4), p["belly"], sh=None, lw=0.5)
    for lx in (x - 1.8 + a, x + 3.6 - a):
        stub(d, lx, y, 1.0, 2.6 - low, sk)
    # a wide head, its frilly gills three a side, big eyes far apart and a wide happy smile
    hx, hy = x + 4.8, y - 9.0 + low
    for k in range(3):
        t = math.radians(-150 + k * 32)
        gx, gy = hx - 3.6 + math.cos(t) * 4.6, hy + math.sin(t) * 4.2 - 0.4
        cel(d, Limb([(hx - 3.6, hy - 0.4), (gx, gy)], [1.0, 1.0]), p["gill"], sh=None, lw=0.6)
        for j in (0.4, 0.75):
            Ell(hx - 3.6 + (gx - hx + 3.6) * j, hy - 0.4 + (gy - hy + 0.4) * j, 0.8, 0.8).draw(d, fill=lit(p["gill"], 1.4))
    cel(d, Ell(hx, hy, 5.6, 4.4), sk, sh=(0.6, 0.6), lw=0.9)
    for k in range(2):
        t = math.radians(-40 + k * 30)
        gx, gy = hx + 3.8 + math.cos(t) * 2.8, hy - 2.2 + math.sin(t) * 2.4
        cel(d, Limb([(hx + 3.2, hy - 2.0), (gx, gy)], [0.8, 0.8]), p["gill"], sh=None, lw=0.5)
    eye(d, hx - 0.8, hy - 0.6, 1.35, f)
    eye(d, hx + 3.0, hy - 0.6, 1.15, f, glint=0.8)
    blush(d, hx - 2.4, hy + 1.6, rx=1.2)
    blush(d, hx + 4.2, hy + 1.6, rx=0.9)
    if f == HAPPY:
        smile(d, hx + 1.2, hy + 1.6, f, w=1.0)
    else:
        stroke(d, [(hx - 1.4, hy + 1.4), (hx + 1.2, hy + 2.3), (hx + 3.6, hy + 1.4)], 0.6, ink(sk))


# ---------------------------------------------------------------------------------------------------------------

def render(fn, f, pal):
    s = SCALE * SS
    img = Image.new("RGBA", (CELL * s, CELL * s), CLEAR)
    d = ScaledDraw(ImageDraw.Draw(img), s, img)
    fn(d, f, pal)
    return add_contour(img.resize((CELL * SCALE, CELL * SCALE), Image.LANCZOS), scale=1)


def sheet():
    cell = CELL * SCALE
    img = Image.new("RGBA", (COLS * cell, len(PETS) * cell), CLEAR)
    index = {}
    for row, (key, fn, pal) in enumerate(PETS):
        assert key not in index, f"two pets called {key}"
        for c in range(COLS):
            img.paste(render(fn, c, pal), (c * cell, row * cell))
        index[key] = dict(row=row)
    return img, index


def gallery(out_dir):
    """Every pet's poses four times the size, each on a town's ground; and each at the game's own size beside a
    character (the Wizard's standing frame, scaled as the game scales a frame to its tile) on grass."""
    os.makedirs(out_dir, exist_ok=True)
    img, index = sheet()
    cell = CELL * SCALE
    k = 4
    grounds = ((128, 206, 80), (240, 244, 250), (250, 231, 176), (104, 134, 122), (66, 70, 92), (180, 160, 140), (40, 44, 58))
    out = Image.new("RGBA", (COLS * cell * k, len(PETS) * cell * k), (0, 0, 0, 255))
    for i, (key, _, _) in enumerate(PETS):
        band = Image.new("RGBA", (COLS * cell * k, cell * k), grounds[i % len(grounds)] + (255,))
        strip = img.crop((0, i * cell, COLS * cell, (i + 1) * cell)).resize((COLS * cell * k, cell * k), Image.LANCZOS)
        band.alpha_composite(strip)
        ImageDraw.Draw(band).text((6, 4), key, fill=(0, 0, 0, 255))
        out.paste(band, (0, i * cell * k))
    out.save(os.path.join(out_dir, "pets.png"))
    # each at the game's size (2 texels a unit, the character's 128 texels for 64 units), three times up, with a
    # character for scale
    wizard = Image.open(os.path.join(ROOT, "sprites", "wizard.png")).convert("RGBA").crop((0, 384, 128, 512))
    unit = 2
    k = 3
    w = 128 + len(PETS) * cell
    scene = Image.new("RGBA", (w, 128), (128, 206, 80, 255))
    scene.alpha_composite(wizard, (0, 0))
    for i in range(len(PETS)):
        frame = img.crop((0, i * cell, cell, (i + 1) * cell))
        # a pet's foot line on the character's (60 of its 64 units)
        scene.alpha_composite(frame, (128 + i * cell, int(60 * unit - FOOT * unit)))
    scene.resize((w * k, 128 * k), Image.LANCZOS).save(os.path.join(out_dir, "pets_scale.png"))
    print(f"{len(PETS)} pets in {out_dir}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--gallery", help="write pictures of every pet here to look at, and nothing into sprites/")
    args = ap.parse_args()
    if args.gallery:
        gallery(args.gallery)
        return
    img, index = sheet()
    img.save(os.path.join(ROOT, "sprites", "pets.png"), optimize=True)
    with open(os.path.join(ROOT, "sprites", "pets.json"), "w") as f:
        json.dump({"cell": CELL, "scale": SCALE, "cols": COLS, "foot": FOOT, "poses": POSES, "pets": index}, f, indent=1)
        f.write("\n")
    print(f"sprites/pets.png: {img.width}x{img.height}, {len(index)} pets; sprites/pets.json")


if __name__ == "__main__":
    main()
