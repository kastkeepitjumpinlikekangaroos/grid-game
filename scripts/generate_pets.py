#!/usr/bin/env python3
"""The MMO's pets (design/mmo.md, *Pets*; common/model `Pet`; client/render `PetFollow`, `PetSprites`): the small
creatures a town's shop sells, which follow whoever bought them about the world. One sheet, `sprites/pets.png`, a
row a pet and a column a pose, and `sprites/pets.json`, which says which row each pet is (by its key, `Pet.all`'s)
and which columns are its poses: the client reads both.

    python3 scripts/generate_pets.py                   # -> sprites/pets.png, sprites/pets.json
    python3 scripts/generate_pets.py --gallery /tmp/p  # look at them: every pose twice the size, and each pet at the
                                                       # game's own size beside a character on grass, snow and paving

Requires Pillow. A cell is CELL units square (the world's units: a character stands 44 tall), written at SCALE
texels a unit; a pet faces right (the client turns it over for the left), three quarters to us, and stands on the
line FOOT down its cell, the middle of its cell across. Those that float or flutter are drawn standing on the line all
the same: the client lifts them off it.

**Four texels a unit, twice the characters'**: the game draws a pet's cell a fifth bigger than the cell (PetPainter's
PetScale) where it draws a character's frame at three quarters of it, so a pet is shown 1.6 times bigger a unit than a
character is; at the characters' two texels a unit a pet on a HiDPI screen was its sheet blown up nearly twice, soft
beside the crisp figure it follows, and the shop card's portrait nearly three times (scripts/CLAUDE.md, *Pets*).

**They are made to be cute** (the owner's ask: "The pets should be cute to make players want to have a collection of
them following"): a chibi's proportions, a head bigger than the body, big glossy eyes (a coloured iris darker at its
top and lit at its foot, a pupil, two catchlights, a lid line), a blush, a small mouth (a cat's "w", open with its
tongue out when happy), stubby legs, and something of its own each, of its town (the corgi's blue kerchief, the
penguin's red scarf, the hedgehog's apple, the kitten's collar and bell, the red panda's blossom...). In the game's
hand (sprite_base): flat fills, one hard shadow tone on the side away from the light and a rim of light on the side
toward it (`part`), inked in its own hue, ringed as the characters are.

The poses, in order (`POSES`): standing (0), standing with its eyes shut (1, a blink: the client blinks it now and
then), a step (2: legs reaching out, or wings up) and the next (3: legs gathered under it, wings down), sitting (4,
settled by its owner a while, its head tilted), and happy (5, eyes shut in a smile, mouth open, a little off the
ground: as it is adopted, and now and then with a heart over it).
"""

import argparse
import json
import math
import os
import sys

from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sprite_base import (CLEAR, Ell, Limb, Poly, ScaledDraw, add_contour, arc_pts, bez, blob, cel, ink, lit,  # noqa: E402
                         mix, shade, stroke)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CELL = 32          # units a cell is across and down
SCALE = 4          # texels a unit (the characters' two, twice: the module's docstring)
SS = 4             # drawn this many times as big again and resampled down
FOOT = 29.0        # where a pet stands in its cell, down it
MID = 15.0         # ...and across it (a little left of the middle: a pet faces right, its head out in front)

# The poses, a column each
STAND, BLINK, STEP_A, STEP_B, SIT, HAPPY = range(6)
POSES = dict(idle=[STAND], blink=[BLINK], move=[STEP_A, STEP_B], sit=[SIT], happy=[HAPPY])
COLS = 6

LW = 0.7           # a pet's outline, in units
LW_IN = 0.5        # a line inside it

LASH = (44, 26, 40)
PUPIL = (26, 18, 30)
SHINE = (255, 255, 255)
BLUSH = (255, 112, 146)
NOSE = (52, 34, 44)
MOUTH = (128, 36, 58)
TONGUE = (255, 116, 138)
GOLD = (255, 204, 70)

PETS = []          # (key, fn, palette), in Pet.all's order (the client finds them by key)


def pet(key, size=1.0, **pal):
    """A pet's drawing function, registered under its key with its colours; `size` is how big it is drawn about its
    foot (the middle of its cell across, FOOT down it): what a pet low and small to the ground (a turtle, a frog) has
    of its cell to grow into, so none of them is a speck beside a character, and none reaches its cell's edge."""
    pal = dict(pal, size=size)

    def deco(fn):
        PETS.append((key, fn, pal))
        return fn
    return deco


# -- Drawing turned: a part of a pet tilted, squashed or moved, with everything the kit draws on it -----------------

class Turned(object):
    """A ScaledDraw seen through a turn of `deg` about (cx, cy), a scale (sx, sy) about the same point and a shift:
    whatever the kit draws on it lands turned (`cel`'s bands and `blob`'s line too, being worked out on its layers).
    How a head tilts, a body squashes as it lands and a wing beats, without drawing each pose's points by hand."""

    def __init__(self, d, cx, cy, deg=0.0, sx=1.0, sy=1.0, dx=0.0, dy=0.0):
        self.d = d
        self.cx, self.cy, self.deg, self.sx, self.sy, self.dx, self.dy = cx, cy, deg, sx, sy, dx, dy
        a = math.radians(deg)
        self._cos, self._sin = math.cos(a), math.sin(a)

    def p(self, x, y):
        x, y = (x - self.cx) * self.sx, (y - self.cy) * self.sy
        return (self.cx + x * self._cos - y * self._sin + self.dx, self.cy + x * self._sin + y * self._cos + self.dy)

    def polygon(self, xy, fill=None, outline=None, width=1):
        self.d.polygon([self.p(x, y) for (x, y) in xy], fill=fill, outline=outline, width=width)

    def line(self, xy, fill=None, width=1, joint=None):
        self.d.line([self.p(x, y) for (x, y) in xy], fill=fill, width=width, joint=joint)

    def sub(self):
        return Turned(self.d.sub(), self.cx, self.cy, self.deg, self.sx, self.sy, self.dx, self.dy)

    def merge(self, layer, clip=None):
        self.d.merge(layer.d if isinstance(layer, Turned) else layer, clip=clip.d if isinstance(clip, Turned) else clip)

    @property
    def _img(self):
        return self.d._img

    @property
    def _s(self):
        return self.d._s


# -- Shapes, shaded as the characters are ------------------------------------------------------------------------

def part(d, shape, col, patches=(), sh=(0.9, 0.9), hi=(0.5, 0.5), lw=LW, tone=None, hi_tone=None, line=True,
         gloss=None):
    """A shape of a pet: its colour flat, its shadow band down and right away from the light, a rim of light along its
    upper left (`hi`), and `patches` (shape, colour) of other colours on it (a white bib, a belly), each clipped to it
    and shaded where it lies in the band, then its line in its own hue. `gloss` (x, y, rx, ry) is a soft shine on a
    round thing: a head, a shell, a hull."""
    shape.draw(d, fill=col)
    band = None
    if sh:
        band = d.sub()
        shape.draw(band, fill=(255, 255, 255))
        shape.shift(-sh[0], -sh[1]).draw(band, fill=CLEAR)
        s = d.sub()
        shape.draw(s, fill=tone or shade(col))
        d.merge(s, clip=band)
    if hi:
        h = d.sub()
        shape.draw(h, fill=hi_tone or lit(col, 0.9))
        shape.shift(hi[0], hi[1]).draw(h, fill=CLEAR)
        d.merge(h)
    if patches:
        mask = d.sub()
        shape.draw(mask, fill=(255, 255, 255))
        for (pshape, pcol) in patches:
            layer = d.sub()
            pshape.draw(layer, fill=pcol)
            if band is not None:
                dark = d.sub()
                pshape.draw(dark, fill=shade(pcol))
                layer.merge(dark, clip=band)
            d.merge(layer, clip=mask)
    if gloss:
        gx, gy, grx, gry = gloss
        g = d.sub()
        Ell(gx, gy, grx, gry).draw(g, fill=lit(col, 1.8) + (150,))
        mask = d.sub()
        shape.draw(mask, fill=(255, 255, 255))
        d.merge(g, clip=mask)
    if line:
        shape.draw(d, fill=None, outline=ink(col), width=lw)


def fluff(d, shapes, col, sh=(0.9, 0.9), lw=LW, tone=None, regions=()):
    """Several shapes as one fluffy mass with one line (sprite_base's `blob`): a ruff, a tail, a cloud of wool."""
    blob(d, shapes, col, sh=sh, tone=tone, lw=lw, regions=regions)


def leg(d, top, paw, w, col, sole=None, lw=LW_IN):
    """A stubby leg from `top` (a hip, a shoulder) down to its paw at `paw` (where its sole meets the ground): one
    tapered round mass with its paw a little wider, and its toes' line."""
    (tx, ty), (px, py) = top, paw
    fluff(d, [Limb([(tx, ty), (px, py - w * 0.8)], [w, w * 0.92]), Ell(px + w * 0.18, py - w * 0.62, w * 1.12, w * 0.7)],
          col, sh=(0.45, 0.35), lw=lw)
    if sole:
        Ell(px + w * 0.25, py - w * 0.3, w * 0.7, w * 0.26).draw(d, fill=sole)


# -- The face: what makes a pet cute ----------------------------------------------------------------------------

def eye(d, x, y, r, f, iris=(98, 64, 46), far=False, lash=LASH, flick=False, pupil=PUPIL, tall=1.22):
    """A pet's eye at (x, y), `r` across its half: tall and glossy, a coloured iris darker toward its top and lit at
    its foot, a pupil, a big catchlight high toward the light and a small one low on the other side, a lid's line
    over it (and a flick at its outer corner if `flick`). The far eye of a head seen three quarters on is narrower.
    Shut in a soft smile of a line on a blink, and in a happy arc on HAPPY."""
    rx, ry = r * (0.8 if far else 1.0), r * tall
    if f == BLINK:
        pts = bez((x - rx * 1.05, y + ry * 0.05), (x, y + ry * 0.62), (x + rx * 1.05, y + ry * 0.05), 8)
        stroke(d, pts, 0.72, lash)
        if flick:
            stroke(d, [pts[-1], (pts[-1][0] + 0.75, pts[-1][1] - 0.55)], 0.5, lash)
        return
    if f == HAPPY:
        stroke(d, bez((x - rx * 1.05, y + ry * 0.38), (x, y - ry * 0.78), (x + rx * 1.05, y + ry * 0.38), 8), 0.82, lash)
        return
    Ell(x, y, rx + 0.28, ry + 0.28).draw(d, fill=lash)
    layer = d.sub()
    Ell(x, y, rx, ry).draw(layer, fill=iris)
    Ell(x, y - ry * 0.42, rx * 1.1, ry * 0.7).draw(layer, fill=shade(iris, 2.4))
    Ell(x + rx * 0.1, y + ry * 0.62, rx * 0.72, ry * 0.4).draw(layer, fill=lit(iris, 1.6))
    Ell(x + rx * 0.08, y + ry * 0.02, rx * 0.52, ry * 0.6).draw(layer, fill=pupil)
    mask = d.sub()
    Ell(x, y, rx, ry).draw(mask, fill=(255, 255, 255))
    d.merge(layer, clip=mask)
    # the lid's line, heavier at its top
    top = arc_pts(x, y, rx + 0.3, ry + 0.3, 200, 340, 10)
    under = arc_pts(x, y + 0.25, rx - 0.05, ry - 0.2, 340, 200, 10)
    Poly(top + under).draw(d, fill=lash)
    if flick:
        tip = top[-1]
        stroke(d, [tip, (tip[0] + 0.9, tip[1] - 0.7)], 0.55, lash)
    Ell(x - rx * 0.34, y - ry * 0.3, rx * 0.44, ry * 0.34).draw(d, fill=SHINE)
    Ell(x + rx * 0.4, y + ry * 0.42, rx * 0.2, rx * 0.2).draw(d, fill=SHINE)


def blush(d, x, y, rx=1.5, ry=0.8, colour=BLUSH, a=150):
    Ell(x, y, rx, ry).draw(d, fill=colour + (a,))
    Ell(x - rx * 0.35, y - ry * 0.2, rx * 0.28, ry * 0.26).draw(d, fill=(255, 236, 240, 170))


def nose(d, x, y, r=1.0, colour=NOSE):
    """A button nose: a rounded triangle, wider at its top, with a shine."""
    Poly(arc_pts(x, y - r * 0.15, r, r * 0.62, 180, 360, 8) + bez((x + r, y - r * 0.15), (x + r * 0.5, y + r * 0.75),
                                                                    (x, y + r * 0.7), 4)[1:] +
         bez((x, y + r * 0.7), (x - r * 0.5, y + r * 0.75), (x - r, y - r * 0.15), 4)[1:]).draw(d, fill=colour)
    Ell(x - r * 0.32, y - r * 0.3, r * 0.34, r * 0.2).draw(d, fill=(255, 255, 255, 210))


def mouth_w(d, x, y, w=1.0, colour=MOUTH, lw=0.5):
    """A cat's "w" under the nose."""
    stroke(d, [(x - 1.25 * w, y - 0.25), (x - 0.62 * w, y + 0.42), (x, y - 0.05), (x + 0.62 * w, y + 0.42),
               (x + 1.25 * w, y - 0.25)], lw, colour)


def mouth_smile(d, x, y, w=1.0, colour=MOUTH, lw=0.5):
    stroke(d, bez((x - w, y - 0.2), (x, y + 0.75), (x + w, y - 0.2), 6), lw, colour)


def mouth_open(d, x, y, w=1.4, h=1.6, tongue=True, fang=False):
    """Open in joy: a rounded D, dark inside, the tongue at its foot."""
    shape = Poly(arc_pts(x, y, w, h, 0, 180, 12))
    shape.draw(d, fill=MOUTH)
    if tongue:
        layer = d.sub()
        Ell(x + w * 0.1, y + h * 0.95, w * 0.72, h * 0.55).draw(layer, fill=TONGUE)
        mask = d.sub()
        shape.draw(mask, fill=(255, 255, 255))
        d.merge(layer, clip=mask)
    shape.draw(d, fill=None, outline=ink(MOUTH), width=0.35)
    if fang:
        Poly([(x - w * 0.55, y), (x - w * 0.15, y), (x - w * 0.36, y + h * 0.42)]).draw(d, fill=(255, 255, 255))


def lift(f):
    """How far up the whole pet is drawn in a pose: a step's spring (STEP_A), happy's little jump."""
    return {STEP_A: 0.9, HAPPY: 1.6}.get(f, 0.0)


def ear(d, base0, tip, base1, col, inner, lean=0.0, lw=LW, inset=0.6):
    """A pointed ear, rounded at its tip, an inner of `inner` (None for none)."""
    (x0, y0), (tx, ty), (x1, y1) = base0, tip, base1
    pts = bez((x0, y0), (x0 + (tx - x0) * 0.4 - 0.4, ty + (y0 - ty) * 0.35), (tx, ty), 6) + \
        bez((tx, ty), (x1 + (tx - x1) * 0.4 + 0.4, ty + (y1 - ty) * 0.35), (x1, y1), 6)[1:]
    part(d, Poly(pts), col, sh=None, hi=None, lw=lw)
    if inner:
        cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
        k = inset
        ins = [(cx + (px - cx) * k + (tx - cx) * 0.06, cy + (py - cy) * k + 0.25) for (px, py) in pts]
        Poly(ins).draw(d, fill=inner)


# -- The pets, in Pet.all's order -------------------------------------------------------------------------------

def bound(f):
    """A trotting pet's pose: how far up its body is, how far its legs reach (front, hind: + forward) and are lifted,
    how its head tilts and its tail swings. A step is a bound: legs reaching out (A), then gathered under it (B)."""
    if f == STEP_A:
        return dict(up=0.9, front=1.5, hind=-1.6, fl=0.6, hl=0.4, tilt=-4.0, tail=1.0, squash=1.0)
    if f == STEP_B:
        return dict(up=0.0, front=-0.6, hind=0.7, fl=0.0, hl=0.0, tilt=3.0, tail=-0.6, squash=0.95)
    if f == HAPPY:
        return dict(up=1.6, front=1.2, hind=-0.4, fl=2.6, hl=0.0, tilt=-9.0, tail=1.4, squash=1.0)
    return dict(up=0.0, front=0.0, hind=0.0, fl=0.0, hl=0.0, tilt=0.0, tail=0.0, squash=1.0)


@pet("corgi", size=1.04, fur=(240, 148, 62), white=(255, 250, 240), inner=(255, 178, 170), kerchief=(66, 118, 222),
     iris=(112, 66, 38))
def corgi(d, f, p):
    fur, white = p["fur"], p["white"]
    x, y = MID - 0.5, FOOT
    b = bound(f)
    sit = f == SIT
    body = Turned(d, x, y, 0.0, sx=2.0 - b["squash"], sy=b["squash"], dy=-b["up"])
    if sit:
        # sitting up on its haunches: the loaf turned upright, its fluffy rear on the ground, its front legs straight
        leg(d, (x + 0.6, y - 5.0), (x + 0.4, y), 1.4, shade(fur, 0.7), sole=shade(white, 0.7))
        fluff(d, [Ell(x - 6.4, y - 3.6, 1.3, 1.2)], fur, sh=(0.3, 0.3), lw=LW_IN)
        part(d, Ell(x - 1.6, y - 5.4, 4.6, 5.0), fur, patches=[(Ell(x + 0.8, y - 4.6, 3.0, 4.2), white)])
        part(d, Ell(x - 3.0, y - 2.4, 3.4, 2.4), fur, hi=None, patches=[(Ell(x - 4.6, y - 1.2, 2.4, 1.6), white)])
        leg(d, (x - 4.0, y - 1.4), (x - 1.6, y), 1.3, white, lw=LW_IN)
        leg(d, (x + 2.2, y - 5.0), (x + 2.2, y), 1.5, fur, sole=None)
        Ell(x + 2.4, y - 0.8, 1.55, 0.9).draw(d, fill=white)
    else:
        a, h = b["front"], b["hind"]
        # far legs, the rear's fluff, the long loaf of a body, the near legs
        leg(body, (x + 2.4, y - 4.0), (x + 2.6 + a * 0.6, y - b["fl"] * 0.7), 1.3, shade(fur, 0.7))
        leg(body, (x - 4.6, y - 4.0), (x - 4.8 + h * 0.6, y - b["hl"]), 1.3, shade(fur, 0.7))
        part(body, Ell(x - 1.8, y - 5.4, 6.8, 3.9), fur, patches=[(Ell(x - 1.0, y - 2.8, 5.6, 1.9), white),
                                                                  (Ell(x + 4.0, y - 5.0, 2.6, 3.4), white)])
        # its fluffy white rear and the nub of its tail
        fluff(body, [Ell(x - 8.6, y - 7.4 - b["tail"] * 0.8, 1.3, 1.2)], fur, sh=(0.3, 0.3), lw=LW_IN)
        fluff(body, [Ell(x - 7.0, y - 5.2, 2.2, 2.4), Ell(x - 7.6, y - 4.0, 1.8, 1.6)], white, sh=(0.4, 0.5), lw=LW_IN)
        leg(body, (x - 5.6, y - 3.6), (x - 5.6 + h, y - b["hl"]), 1.4, fur)
        leg(body, (x + 1.6, y - 3.6), (x + 1.8 + a, y - b["fl"]), 1.4, fur)
        for (lx, ly) in ((x - 5.4 + h, y - b["hl"]), (x + 2.0 + a, y - b["fl"])):
            Ell(lx, ly - 0.75, 1.5, 0.85).draw(body, fill=white)
    # its blue kerchief tied round its neck, its point on its chest
    hx, hy = x + 4.4, y - (14.6 if sit else 12.4) - (b["up"] if not sit else 0.0)
    tilt = b["tilt"] if not sit else 7.0
    head = Turned(d, hx, hy + 3.0, tilt)
    kc = p["kerchief"]
    part(head, Poly(bez((hx - 4.6, hy + 3.6), (hx - 0.4, hy + 6.6), (hx + 4.0, hy + 4.2), 8) +
                    [(hx + 1.8, hy + 7.0), (hx - 0.2, hy + 10.2), (hx - 2.4, hy + 7.4)]), kc, sh=(0.5, 0.5),
         hi=(0.4, 0.4), lw=LW_IN)
    Ell(hx - 0.4, hy + 8.0, 0.5, 0.5).draw(head, fill=lit(kc, 1.6))
    # ears up tall, a pink inside each
    ear(head, (hx - 5.6, hy - 1.4), (hx - 4.8 - (1.6 if f == STEP_A else 0.4), hy - 11.0), (hx - 0.2, hy - 4.8),
        shade(fur, 0.5), p["inner"])
    ear(head, (hx + 0.2, hy - 5.2), (hx + 3.0 + (1.0 if sit else 0.0), hy - 11.4), (hx + 5.8, hy - 1.8), fur, p["inner"])
    # the head: big and round, a white blaze down its middle to the muzzle and the cheeks
    skull = Poly(arc_pts(hx, hy, 6.6, 5.8, 0, 360, 40)[:-1])
    blaze = Poly([(hx + 1.6, hy - 6.2), (hx + 3.2, hy - 6.0), (hx + 4.0, hy - 1.2), (hx + 1.0, hy - 1.0)])
    part(head, skull, fur, patches=[(blaze, white), (Ell(hx + 3.4, hy + 2.4, 3.8, 2.8), white),
                                    (Ell(hx - 2.0, hy + 3.4, 3.2, 1.8), white)], gloss=(hx - 2.6, hy - 3.2, 2.2, 1.2))
    nose(head, hx + 6.4, hy + 0.9, 1.15)
    eye(head, hx + 0.9, hy - 0.6, 1.8, f, iris=p["iris"])
    eye(head, hx + 4.5, hy - 0.8, 1.5, f, iris=p["iris"], far=True)
    blush(head, hx - 1.4, hy + 1.9)
    if f == HAPPY:
        mouth_open(head, hx + 4.4, hy + 2.6, 1.5, 1.8)
    elif f == STEP_A:
        mouth_open(head, hx + 4.6, hy + 2.7, 1.1, 1.2)
    else:
        mouth_w(head, hx + 4.8, hy + 2.8, 0.85)


@pet("penguin", size=1.12, down=(182, 190, 208), cap=(60, 66, 94), face=(252, 252, 255), beak=(56, 52, 66),
     feet=(252, 156, 66),
     scarf=(228, 56, 72), stripe=(255, 236, 200), iris=(70, 70, 110))
def penguin(d, f, p):
    down = p["down"]
    x, y = MID + 1.0, FOOT
    sit = f == SIT
    jump = {HAPPY: 1.4}.get(f, 0.0)
    # its feet, out in front of it (one lifted on a step of its waddle)
    a = {STEP_A: 1.0, STEP_B: -1.0}.get(f, 0.0)
    for (fx, up) in ((x - 2.6, max(0.0, a) * 0.9), (x + 2.6, max(0.0, -a) * 0.9)):
        part(d, Ell(fx + 0.6, y - 0.75 - up - jump, 2.2, 1.0), p["feet"], sh=(0.0, 0.4), hi=None, lw=LW_IN)
    # one round of grey fluff, a fluff of down at its foot
    rx, ry = (8.0, 7.8) if sit else (7.2, 8.8)
    lean = {STEP_A: -4.0, STEP_B: 4.0}.get(f, 0.0)
    cy = y - ry - 0.6 - jump
    body = Turned(d, x, y - jump, lean)
    puffs = [Ell(x, cy, rx, ry)] + [Ell(x + math.cos(t) * rx * 0.95, cy + math.sin(t) * ry * 0.95, 1.6, 1.5)
                                    for t in (math.radians(a2) for a2 in range(20, 170, 30))]
    # the far flipper behind it, waving as it waddles, up for joy
    fl = {STEP_A: 0.8, STEP_B: -0.8, HAPPY: 3.4}.get(f, 0.0)
    part(body, Limb([(x + rx - 1.6, cy + 2.6), (x + rx + 1.0, cy + 5.4 - fl * 1.4)], [1.5, 1.2]), shade(down, 1.2),
         sh=None, hi=None, lw=LW_IN)
    fluff(body, puffs, down, sh=(0.9, 0.9))
    # a tuft of down standing up on its crown
    tuft = [(x - 2.4, cy - ry + 1.2), (x - 3.6, cy - ry - 2.6), (x - 0.8, cy - ry - 0.6), (x + 0.2, cy - ry - 3.6),
            (x + 1.0, cy - ry - 0.4), (x + 3.0, cy - ry - 2.2), (x + 2.0, cy - ry + 1.2)]
    part(body, Poly(bez(tuft[0], tuft[1], tuft[2], 5) + bez(tuft[2], tuft[3], tuft[4], 5)[1:] +
                    bez(tuft[4], tuft[5], tuft[6], 5)[1:]), down, sh=(0.3, 0.3), hi=None, lw=LW_IN)
    # its black hood over its head and down its back, and the white of its face
    back = (x + rx * math.cos(math.radians(140)), cy + ry * math.sin(math.radians(140)))
    hood = Poly(arc_pts(x, cy, rx, ry, 140, 376, 34) +
                bez((x + rx * 0.97, cy + ry * 0.28), (x + 1.0, cy + ry * 0.5), back, 8)[1:])
    part(body, hood, p["cap"], sh=(0.7, 0.7), hi=(0.5, 0.5), hi_tone=(100, 108, 138), lw=LW_IN,
         gloss=(x - 3.0, cy - ry * 0.66, 2.6, 1.3))
    fy = cy - 1.2
    face = Poly(arc_pts(x + 1.9, fy, 5.4, 4.9, 0, 360, 36)[:-1])
    part(body, face, p["face"], sh=(0.5, 0.6), hi=None, lw=LW_IN)
    eye(body, x + 0.4, fy - 0.6, 1.6, f, iris=p["iris"])
    eye(body, x + 4.4, fy - 0.6, 1.4, f, iris=p["iris"], far=True)
    blush(body, x - 0.6, fy + 1.9, rx=1.2)
    blush(body, x + 5.8, fy + 1.9, rx=0.9)
    # its beak: a little dark diamond, open for joy
    bx, by = x + 2.6, fy + 1.2
    if f == HAPPY:
        Poly([(bx - 1.0, by), (bx + 1.0, by), (bx, by - 0.9)]).draw(body, fill=p["beak"])
        Poly([(bx - 0.9, by + 0.4), (bx + 0.9, by + 0.4), (bx, by + 1.6)]).draw(body, fill=p["beak"])
        Ell(bx, by + 0.6, 0.6, 0.35).draw(body, fill=TONGUE)
    else:
        Poly([(bx - 1.0, by), (bx, by - 0.8), (bx + 1.0, by), (bx, by + 1.2)]).draw(body, fill=p["beak"])
        Ell(bx - 0.3, by - 0.15, 0.3, 0.18).draw(body, fill=(150, 150, 170))
    # a red knitted scarf round its neck, its ends flying out behind
    sy = cy + 3.8
    wave = {STEP_A: 1.0, STEP_B: -0.6, HAPPY: 1.6, SIT: -0.3}.get(f, 0.2)
    for (k, dy) in ((0, 0.0), (1, 1.6)):
        tail = Limb([(x - rx + 2.6, sy + 0.6 + dy), (x - rx - 0.2, sy + 1.4 + dy - wave * (1 - k * 0.4)),
                     (x - rx - 2.2 + k * 0.6, sy + 1.6 + dy - wave * (1.8 - k * 0.6))], [1.2, 1.1, 0.95])
        part(body, tail, shade(p["scarf"], 0.6 + k * 0.5), sh=None, hi=None, lw=LW_IN)
    top = bez((x - rx + 0.5, sy - 0.8), (x + 0.4, sy + 1.2), (x + rx - 0.6, sy - 1.2), 10)
    low = bez((x + rx - 0.4, sy + 0.8), (x + 0.4, sy + 3.4), (x - rx + 0.4, sy + 1.2), 10)
    band = Poly(top + low)
    stripe = Poly(bez((x - rx, sy + 0.0), (x + 0.4, sy + 2.0), (x + rx, sy - 0.4), 10) +
                  bez((x + rx, sy + 0.3), (x + 0.4, sy + 2.6), (x - rx, sy + 0.7), 10))
    part(body, band, p["scarf"], sh=(0.4, 0.5), hi=(0.3, 0.3), lw=LW_IN, patches=[(stripe, p["stripe"])])
    # the near flipper, out at its side over the scarf's ends
    part(body, Limb([(x - rx + 1.2, cy + 3.2), (x - rx - 1.0, cy + 6.2 - fl * 1.6)], [1.6, 1.25]), shade(down, 0.6),
         sh=(0.3, 0.3), hi=None, lw=LW_IN)


@pet("hedgehog", size=1.14, spines=(126, 88, 64), tips=(222, 190, 148), face=(250, 226, 190), inner=(242, 168, 160),
     apple=(232, 52, 56), leaf=(98, 186, 70), iris=(60, 40, 34))
def hedgehog(d, f, p):
    x, y = MID - 0.5, FOOT
    b = bound(f)
    sit = f == SIT
    up = b["up"]
    a = {STEP_A: 1.0, STEP_B: -0.8, HAPPY: 0.6}.get(f, 0.0)
    # its little feet (tucked under it sitting)
    if not sit:
        leg(d, (x - 3.4, y - 2.6 - up), (x - 3.8 - a, y - b["hl"] - up * 0.5), 1.1, shade(p["face"], 1.4))
        leg(d, (x + 2.6, y - 2.6 - up), (x + 2.8 + a, y - b["fl"] * 0.4 - up * 0.5), 1.1, shade(p["face"], 1.4))
    body = Turned(d, x, y - up, -5.0 if f == STEP_A else (6.0 if sit else 0.0))
    # the spines: a dome of points, lighter at their tips, round its back
    cx, cy = x - 1.6, y - 6.6 - up + (0.6 if sit else 0.0)
    n = 17
    pts = []
    for i in range(n + 1):
        t = math.pi * (0.92 + i / n * 1.16)
        r = 8.6 if i % 2 == 0 else 6.8
        pts.append((cx + math.cos(t) * r * 1.08, cy + math.sin(t) * r * 0.9))
    # (its belly round under it, not a flat line)
    pts += bez((cx + 6.6, cy + 3.4), (cx + 1.0, cy + 6.6), (cx - 6.9, cy + 4.6), 8)
    shape = Poly(pts)
    # a pale tip on each spine (clipped to the dome), and a few spines' lines over its back
    tips = []
    for i in range(0, n + 1, 2):
        t = math.pi * (0.92 + i / n * 1.16)
        tx0, ty0 = cx + math.cos(t) * 8.4 * 1.08, cy + math.sin(t) * 8.4 * 0.9
        tips.append((Ell(tx0, ty0, 2.1, 2.1), p["tips"]))
    part(body, shape, p["spines"], sh=(1.0, 1.0), hi=None, patches=tips)
    for i in range(2, n - 1, 2):
        t = math.pi * (0.92 + i / n * 1.16)
        if math.sin(t) > -0.3:
            continue
        sx, sy = cx + math.cos(t) * 3.6 * 1.08, cy + math.sin(t) * 3.6 * 0.9
        stroke(body, [(sx, sy), (sx + math.cos(t) * 2.2, sy + math.sin(t) * 1.8)], 0.5, mix(p["spines"], p["tips"], 0.45))
    # an apple caught on its spines
    ax, ay = cx - 1.4, cy - 7.4
    part(body, Ell(ax, ay, 2.2, 2.0), p["apple"], sh=(0.5, 0.5), hi=(0.35, 0.35), lw=LW_IN,
         gloss=(ax - 0.8, ay - 0.8, 0.7, 0.5))
    stroke(body, [(ax + 0.1, ay - 1.8), (ax + 0.4, ay - 2.8)], 0.5, (110, 70, 40))
    part(body, Poly(bez((ax + 0.4, ay - 2.4), (ax + 1.6, ay - 3.6), (ax + 2.8, ay - 2.6), 5) +
                    bez((ax + 2.8, ay - 2.6), (ax + 1.6, ay - 1.8), (ax + 0.4, ay - 2.4), 5)[1:]),
         p["leaf"], sh=None, hi=None, lw=0.4)
    # the face: a cream pear with a pointed snout, out in front of the spines
    hx, hy = x + 4.0, y - 6.6 - up + (0.6 if sit else 0.0)
    head = Turned(d, hx, hy, b["tilt"] if not sit else -6.0, dy=0.0)
    cel(head, Ell(hx - 2.2, hy - 4.2, 1.6, 1.5), p["face"], sh=None, lw=LW_IN)
    Ell(hx - 2.2, hy - 4.1, 0.85, 0.75).draw(head, fill=p["inner"])
    snout = Poly(arc_pts(hx - 0.6, hy, 4.6, 4.2, 90, 270, 14) + bez((hx - 0.6, hy - 4.2), (hx + 4.0, hy - 3.6),
                                                                     (hx + 7.0, hy + 0.2), 6)[1:] +
                 bez((hx + 7.0, hy + 0.2), (hx + 4.6, hy + 3.6), (hx - 0.6, hy + 4.2), 6)[1:])
    part(head, snout, p["face"], sh=(0.6, 0.7), hi=None, gloss=(hx - 1.2, hy - 2.6, 1.8, 1.0))
    nose(head, hx + 6.8, hy + 0.1, 1.0)
    eye(head, hx + 1.2, hy - 0.9, 1.55, f, iris=p["iris"])
    blush(head, hx - 0.6, hy + 1.8, rx=1.3)
    if f == HAPPY:
        mouth_open(head, hx + 3.8, hy + 1.9, 1.0, 1.3)
    else:
        mouth_smile(head, hx + 3.9, hy + 2.0, 0.75)
    # a front paw at its chin, sitting
    if sit:
        leg(d, (x + 2.4, y - 2.4), (x + 3.0, y), 1.1, shade(p["face"], 1.2))


@pet("turtle", size=1.22, shell=(84, 164, 84), plates=(150, 208, 112), skin=(158, 216, 150), rim=(226, 204, 130),
     spots=(118, 182, 118), star=(255, 138, 108), iris=(46, 70, 60))
def turtle(d, f, p):
    sk = p["skin"]
    x, y = MID - 1.0, FOOT
    a = {STEP_A: 1.0, STEP_B: -1.0}.get(f, 0.0)
    sit = f == SIT
    up = {HAPPY: 1.2}.get(f, 0.0)
    # the far flippers, the shell, the near flippers, then the head
    part(d, Limb([(x + 3.4, y - 3.4 - up), (x + 5.6 + a, y - 1.8 - up * 0.5), (x + 6.8 + a, y - 1.2 - up * 0.5)],
                 [1.3, 1.7, 1.0]), shade(sk, 0.9), sh=None, hi=None, lw=LW_IN)
    part(d, Limb([(x - 4.6, y - 3.0 - up), (x - 6.6 - a, y - 1.6 - up * 0.5), (x - 7.6 - a, y - 1.2 - up * 0.5)],
                 [1.2, 1.4, 0.8]), shade(sk, 0.9), sh=None, hi=None, lw=LW_IN)
    # the shell: a rim, a dome of plates over it
    shell = Turned(d, x, y - up, -3.0 * a if not sit else 0.0)
    part(shell, Ell(x - 0.6, y - 3.4 - up, 7.8, 2.4), p["rim"], sh=(0.3, 0.6), hi=None, lw=LW_IN)
    dome = Poly(arc_pts(x - 0.6, y - 3.2 - up, 7.4, 8.0, 180, 360, 24))
    part(shell, dome, p["shell"], sh=(1.0, 0.9), hi=(0.5, 0.5), gloss=(x - 3.4, y - 8.6 - up, 2.4, 1.3))
    for (px, py, r) in ((x - 0.4, y - 7.0 - up, 2.5), (x - 4.6, y - 5.0 - up, 1.9), (x + 3.6, y - 5.0 - up, 1.9)):
        hexa = Poly([(px + math.cos(math.radians(k * 60 + 30)) * r, py + math.sin(math.radians(k * 60 + 30)) * r * 0.78)
                     for k in range(6)])
        hexa.draw(shell, fill=p["plates"], outline=ink(p["shell"]), width=0.45)
        Ell(px - r * 0.3, py - r * 0.3, r * 0.35, r * 0.2).draw(shell, fill=lit(p["plates"], 1.2))
    # a little starfish riding on its shell
    sx, sy = x + 1.6, y - 10.4 - up
    star_pts = []
    for k in range(10):
        rr = 1.9 if k % 2 == 0 else 0.85
        t = math.radians(-90 + k * 36 + 10)
        star_pts.append((sx + math.cos(t) * rr, sy + math.sin(t) * rr * 0.9))
    part(shell, Poly(star_pts), p["star"], sh=(0.3, 0.3), hi=None, lw=0.4)
    Ell(sx - 0.2, sy, 0.35, 0.3).draw(shell, fill=lit(p["star"], 1.4))
    part(d, Limb([(x - 3.6, y - 2.6 - up), (x - 5.4 + a, y - 1.2 - up * 0.5), (x - 6.6 + a, y - 0.9 - up * 0.5)],
                 [1.4, 1.6, 0.9]), sk, sh=(0.3, 0.3), hi=None, lw=LW_IN)
    # its front flipper: a paddle, up and waving for joy
    fw = {HAPPY: -5.0}.get(f, 0.0)
    part(d, Limb([(x + 3.6, y - 2.8 - up), (x + 5.8 - a, y - 1.4 - up * 0.5 + fw),
                  (x + 7.6 - a, y - 0.9 - up * 0.5 + fw * 1.2)], [1.5, 2.0, 1.1]), sk, sh=(0.3, 0.3), hi=None, lw=LW_IN)
    # the head, big for it, held up and out (in when it sits)
    hx, hy = (x + 7.4, y - 9.2 - up) if not sit else (x + 6.4, y - 7.6)
    head = Turned(d, hx, hy, {SIT: 8.0, HAPPY: -10.0, STEP_A: -4.0}.get(f, 0.0))
    part(d, Limb([(x + 4.0, y - 4.0 - up), (hx - 1.4, hy + 2.2)], [2.0, 2.2]), sk, sh=None, hi=None, lw=LW_IN)
    part(head, Ell(hx, hy, 4.8, 4.2), sk, sh=(0.6, 0.6), hi=(0.4, 0.4), gloss=(hx - 1.8, hy - 2.4, 1.6, 0.9),
         patches=[(Ell(hx - 3.0, hy - 1.6, 0.8, 0.6), p["spots"]), (Ell(hx - 1.6, hy - 3.4, 0.7, 0.5), p["spots"])])
    eye(head, hx - 0.1, hy - 0.6, 1.65, f, iris=p["iris"])
    eye(head, hx + 3.0, hy - 0.7, 1.3, f, iris=p["iris"], far=True)
    blush(head, hx - 2.0, hy + 1.8, rx=1.2)
    if f == HAPPY:
        mouth_open(head, hx + 1.8, hy + 1.8, 1.1, 1.3)
    else:
        mouth_smile(head, hx + 1.8, hy + 2.0, 0.8)


@pet("ghost", size=1.08, sheet=(248, 248, 255), shadow=(206, 206, 244), tongue=TONGUE, iris=(70, 64, 120))
def ghost(d, f, p):
    x, y = MID + 0.5, FOOT - 0.4
    sit = f == SIT
    up = {HAPPY: 1.4}.get(f, 0.0)
    w = 7.2
    top = y - 19.0 - up + (1.8 if sit else 0.0)
    lean = {STEP_A: -7.0, STEP_B: 5.0, HAPPY: -4.0}.get(f, 0.0)
    g = Turned(d, x, y - 6.0, lean)
    # a round top with a curl of wisp on it, a skirt rippling at its hem (the two steps ripple it the two ways)
    phase = {STEP_A: 0.0, STEP_B: math.pi, SIT: math.pi * 0.5, HAPPY: math.pi * 0.25}.get(f, math.pi * 0.5)
    pts = arc_pts(x, top + w, w, w, 180, 360, 20)
    hem = []
    lobes = 4
    span = 2 * w + 1.6
    for k in range(lobes):
        # each lobe a round dip of the hem, the four rising and falling in a ripple along it
        x0 = x + w + 0.8 - k * span / lobes
        x1 = x0 - span / lobes
        dip = y - 0.4 - up + math.sin(k * 1.6 + phase) * 0.9 - (0.8 if sit else 0.0)
        top_y = dip - 1.6
        hem += bez((x0, top_y), ((x0 + x1) / 2.0, dip + 1.6), (x1, top_y), 8)[(0 if k == 0 else 1):]
    curl = bez((x - 0.6, top + 0.4), (x + 0.6, top - 3.4), (x + 3.0, top - 2.6), 6) + \
        bez((x + 3.0, top - 2.6), (x + 1.2, top - 1.6), (x + 1.8, top + 0.6), 4)[1:]
    body = Poly(pts[:10] + curl + pts[11:] + [(x + w + 0.8, y - 4.0 - up)] + hem + [(x - w - 0.8, y - 4.0 - up)])
    part(g, body, p["sheet"], sh=(1.2, 1.0), tone=p["shadow"], hi=None, gloss=(x - 3.6, top + 3.0, 2.4, 1.4))
    # little arms out, waving as it goes, up for joy
    wave = {STEP_A: 1.0, STEP_B: -1.0, HAPPY: 4.0}.get(f, 0.0)
    part(g, Limb([(x - w + 0.8, top + 10.0), (x - w - 2.2, top + 8.4 - wave)], [1.4, 1.1]), p["sheet"],
         tone=p["shadow"], sh=(0.4, 0.4), hi=None, lw=LW_IN)
    part(g, Limb([(x + w - 0.8, top + 10.4), (x + w + 2.2, top + 9.0 - wave * 0.8)], [1.3, 1.0]), p["sheet"],
         tone=p["shadow"], sh=(0.4, 0.4), hi=None, lw=LW_IN)
    ey = top + w + 0.6
    eye(g, x + 0.2, ey, 1.85, f, iris=p["iris"])
    eye(g, x + 4.4, ey, 1.6, f, iris=p["iris"], far=True)
    blush(g, x - 1.8, ey + 2.6, rx=1.4)
    blush(g, x + 6.0, ey + 2.6, rx=1.1)
    if f == HAPPY:
        mouth_open(g, x + 2.4, ey + 2.6, 1.3, 1.7)
    elif f == SIT:
        mouth_smile(g, x + 2.4, ey + 2.8, 0.8)
    else:
        part(g, Ell(x + 2.4, ey + 3.1, 0.75, 0.9), MOUTH, sh=None, hi=None, lw=0.3)


@pet("bot", size=1.04, hull=(238, 244, 252), band=(64, 196, 214), screen=(30, 38, 64), glow=(110, 248, 255),
     lamp=(255, 96, 150),
     jet=(110, 220, 255))
def bot(d, f, p):
    x, y = MID + 0.5, FOOT - 1.8
    sit = f == SIT
    up = {HAPPY: 1.4}.get(f, 0.0)
    cy = y - 9.0 - up + (1.6 if sit else 0.0)
    tilt = {STEP_A: -7.0, STEP_B: 5.0, HAPPY: -5.0}.get(f, 0.0)
    g = Turned(d, x, cy, tilt)
    # its thrusters' flames under it, flickering the two steps' ways (out when it has landed, sitting)
    if not sit:
        jet = {STEP_A: 1.25, STEP_B: 0.75, HAPPY: 1.1}.get(f, 0.95)
        for jx in (x - 3.2, x + 3.2):
            for (r, ln, col) in ((1.5, 3.6, p["jet"] + (150,)), (1.0, 2.6, lit(p["jet"], 1.2) + (220,)),
                                 (0.55, 1.5, (255, 255, 255, 240))):
                tip = (jx, cy + 6.6 + ln * jet)
                Poly(arc_pts(jx, cy + 6.6, r, r, 180, 360, 8) +
                     bez((jx + r, cy + 6.6), (jx + r * 0.8, cy + 6.6 + ln * jet * 0.6), tip, 4)[1:] +
                     bez(tip, (jx - r * 0.8, cy + 6.6 + ln * jet * 0.6), (jx - r, cy + 6.6), 4)[1:]).draw(g, fill=col)
    else:
        for jx in (x - 3.4, x + 3.4):
            part(g, Limb([(jx, cy + 5.4), (jx + (jx - x) * 0.25, y + 1.2)], [0.9, 0.8]), shade(p["hull"], 2.0),
                 sh=None, hi=None, lw=LW_IN)
            part(g, Ell(jx + (jx - x) * 0.25, y + 1.0, 1.5, 0.75), shade(p["hull"], 1.5), sh=None, hi=None, lw=LW_IN)
    for jx in (x - 3.2, x + 3.2):
        part(g, Ell(jx, cy + 5.8, 2.0, 1.3), shade(p["hull"], 1.6), sh=(0.3, 0.4), hi=None, lw=LW_IN)
    # the antenna, a heart for its lamp bobbing on it
    bob = {STEP_A: 0.8, STEP_B: -0.5, HAPPY: 1.0}.get(f, 0.0)
    lx, ly = x + 1.8 + bob * 0.4, cy - 11.0 + bob
    stroke(g, bez((x + 0.4, cy - 6.6), (x + 0.8, cy - 9.4), (lx, ly + 1.2), 6), 0.7, ink(p["hull"]))
    lamp = p["lamp"] if f != BLINK else lit(p["lamp"], 0.6)
    heart = Poly(arc_pts(lx - 0.8, ly - 0.3, 0.95, 0.95, 150, 340, 8) + arc_pts(lx + 0.8, ly - 0.3, 0.95, 0.95, 200, 390, 8)
                 + [(lx, ly + 1.7)])
    part(g, heart, lamp, sh=None, hi=None, lw=0.45)
    Ell(lx - 0.9, ly - 0.6, 0.35, 0.3).draw(g, fill=SHINE)
    if f == HAPPY:
        for k in range(3):
            t = math.radians(-60 + k * 60)
            stroke(g, [(lx + math.cos(t - math.pi / 2) * 2.4, ly + math.sin(t - math.pi / 2) * 2.4),
                       (lx + math.cos(t - math.pi / 2) * 3.4, ly + math.sin(t - math.pi / 2) * 3.4)], 0.45, p["lamp"])
    # ear discs either side, a round body, a teal band round it, a dark screen for a face with its eyes lit on it
    part(g, Ell(x + 6.6, cy - 0.8, 1.4, 2.4), p["band"], sh=(0.3, 0.3), hi=None, lw=LW_IN)
    hull = Ell(x, cy, 7.6, 7.0)
    band = Poly([(x - 9, cy + 2.8), (x + 9, cy + 2.8), (x + 9, cy + 4.4), (x - 9, cy + 4.4)])
    part(g, hull, p["hull"], sh=(1.1, 1.1), tone=(196, 208, 232), hi=None, patches=[(band, p["band"])],
         gloss=(x - 3.8, cy - 4.0, 2.4, 1.3))
    part(g, Ell(x - 7.2, cy - 0.8, 1.2, 2.2), p["band"], sh=(0.3, 0.3), hi=None, lw=LW_IN)
    # a row of rivets along its band
    for k in range(-2, 3):
        Ell(x + k * 2.6 - 0.4, cy + 3.6, 0.35, 0.35).draw(g, fill=lit(p["band"], 1.3))
    sc = Poly([(x - 1.6, cy - 3.8), (x + 6.4, cy - 3.8), (x + 6.8, cy + 1.6), (x - 2.0, cy + 1.6)])
    part(g, sc, p["screen"], sh=None, hi=None, lw=LW_IN)
    Poly([(x - 1.0, cy - 3.3), (x + 1.6, cy - 3.3), (x - 0.4, cy - 1.0)]).draw(g, fill=(80, 96, 140))
    gl = p["glow"]
    ex0, ex1, ey = x + 0.8, x + 4.4, cy - 1.2
    if f == BLINK:
        for ex in (ex0, ex1):
            stroke(g, [(ex - 0.9, ey + 0.2), (ex + 0.9, ey + 0.2)], 0.7, gl)
    elif f == HAPPY:
        for ex in (ex0, ex1):
            stroke(g, [(ex - 1.0, ey + 0.5), (ex, ey - 0.8), (ex + 1.0, ey + 0.5)], 0.7, gl)
    else:
        for ex in (ex0, ex1):
            Poly(arc_pts(ex, ey, 1.0, 1.4, 0, 360, 14)[:-1]).draw(g, fill=gl)
            Ell(ex - 0.35, ey - 0.5, 0.35, 0.4).draw(g, fill=SHINE)
    if f == HAPPY:
        stroke(g, bez((ex0 + 0.4, cy + 0.2), (x + 2.6, cy + 1.6), (ex1 - 0.4, cy + 0.2), 5), 0.55, gl)
    else:
        stroke(g, [(x + 2.0, cy + 0.4), (x + 2.6, cy + 0.9), (x + 3.2, cy + 0.4)], 0.5, gl)
    blush(g, x - 0.2, cy + 0.8, rx=0.9, ry=0.5, a=170)
    blush(g, x + 5.6, cy + 0.8, rx=0.8, ry=0.5, a=170)


@pet("dragon", size=1.04, scales=(232, 78, 70), belly=(255, 214, 140), horn=(255, 238, 196), wing=(255, 156, 78),
     iris=(240, 160, 40))
def dragon(d, f, p):
    sc = p["scales"]
    x, y = MID - 0.5, FOOT
    sit = f == SIT
    up = {HAPPY: 1.4, STEP_A: 0.6}.get(f, 0.0)
    # the tail, curling up behind to a spade
    tl = {STEP_A: 1.0, STEP_B: -0.8, HAPPY: 1.6, SIT: -0.6}.get(f, 0.0)
    tail = Limb([(x - 3.0, y - 3.4 - up), (x - 6.6, y - 2.4 - up), (x - 9.4, y - 4.6 - up - tl),
                 (x - 10.0, y - 7.4 - up - tl * 1.5)], [2.2, 1.6, 1.0, 0.6])
    part(d, tail, sc, sh=(0.4, 0.5), hi=None, lw=LW_IN)
    # the spade at its tip: a heart of a leaf pointing back along the tail
    tx, ty = x - 10.0, y - 7.4 - up - tl * 1.5
    spade = Turned(d, tx, ty, -40.0 - tl * 8.0, sx=0.85, sy=0.85)
    part(spade, Poly(bez((tx, ty + 0.4), (tx - 2.6, ty + 0.2), (tx - 2.2, ty - 1.8), 6) +
                     bez((tx - 2.2, ty - 1.8), (tx - 1.2, ty - 2.6), (tx, ty - 4.2), 5)[1:] +
                     bez((tx, ty - 4.2), (tx + 1.2, ty - 2.6), (tx + 2.2, ty - 1.8), 5)[1:] +
                     bez((tx + 2.2, ty - 1.8), (tx + 2.6, ty + 0.2), (tx, ty + 0.4), 6)[1:]),
         shade(sc, 0.5), sh=(0.3, 0.3), hi=None, lw=LW_IN)
    # wings: a bat's, a bone along the front to three fingers, the skin scalloped between them; up on one step, down
    # on the other, folded sitting; the far one behind
    beat = {STEP_A: 1.0, STEP_B: -0.7, SIT: -1.3, HAPPY: 1.2}.get(f, 0.3)

    def wing(wx, k, col):
        rx0, ry0 = wx, y - 9.8 - up
        z = k * (0.95 if sit else 1.3)
        w = Turned(d, rx0, ry0, 22.0 * beat, sx=z, sy=z)
        wrist, tip, f2, f3 = (rx0 - 2.6, ry0 - 5.4), (rx0 - 7.4, ry0 - 5.6), (rx0 - 7.0, ry0 - 1.6), (rx0 - 4.4, ry0 + 0.8)
        edge = bez((rx0, ry0), (rx0 - 0.6, ry0 - 4.4), wrist, 5) + bez(wrist, (rx0 - 5.0, ry0 - 7.4), tip, 5)[1:]
        pts = edge + bez(tip, (rx0 - 5.4, ry0 - 3.8), f2, 5)[1:] + bez(f2, (rx0 - 4.8, ry0 - 1.2), f3, 5)[1:] + \
            bez(f3, (rx0 - 2.0, ry0 - 1.0), (rx0 + 0.4, ry0 + 1.2), 5)[1:]
        part(w, Poly(pts), col, sh=(0.4, 0.5), hi=None, lw=LW_IN)
        for q in (tip, f2, f3):
            stroke(w, [wrist, q], 0.45, shade(sc, 0.5))
        stroke(w, edge, 0.8, shade(sc, 0.4))
        Ell(wrist[0], wrist[1] - 0.2, 0.6, 0.5).draw(w, fill=p["horn"])

    wing(x - 0.6, 0.82, shade(p["wing"], 0.9))
    # a round body and its belly, two short legs
    if sit:
        part(d, Ell(x - 0.6, y - 5.4, 4.8, 5.2), sc, sh=(0.8, 0.8), hi=(0.4, 0.4),
             patches=[(Ell(x + 1.4, y - 5.0, 2.8, 4.0), p["belly"])])
        leg(d, (x - 2.0, y - 2.4), (x + 0.6, y), 1.3, sc)
        leg(d, (x + 2.8, y - 6.0), (x + 3.2, y - 3.4), 1.0, sc)
    else:
        a = {STEP_A: 0.8, STEP_B: -0.6}.get(f, 0.0)
        leg(d, (x + 1.6, y - 3.4 - up), (x + 2.0 + a, y - up * 0.6), 1.3, shade(sc, 0.7))
        part(d, Ell(x - 0.6, y - 5.6 - up, 5.0, 4.6), sc, sh=(0.8, 0.8), hi=(0.4, 0.4),
             patches=[(Ell(x + 1.4, y - 4.8 - up, 2.8, 3.6), p["belly"])])
        leg(d, (x - 2.4, y - 3.2 - up), (x - 2.4 - a, y - up * 0.6), 1.4, sc)
        leg(d, (x + 2.8, y - 6.4 - up), (x + 4.0, y - 4.2 - up - (2.0 if f == HAPPY else 0.0)), 1.0, sc)
    for k in range(3):
        stroke(d, [(x + 0.4, y - 7.2 - up + k * 1.4 + (0.2 if sit else 0.0)),
                   (x + 2.4, y - 7.0 - up + k * 1.4 + (0.2 if sit else 0.0))], 0.35, shade(p["belly"], 1.2))
    wing(x + 0.8, 1.0, p["wing"])
    # the head, big, two cream horns sweeping back, a round snout with nostrils
    hx, hy = x + 3.8, y - 12.6 - up + (-0.6 if sit else 0.0)
    head = Turned(d, hx, hy + 2.0, {SIT: 8.0, HAPPY: -8.0, STEP_A: -4.0}.get(f, 0.0))
    for (hx0, k) in ((hx - 3.4, 0.8), (hx - 0.2, 1.0)):
        part(head, Limb([(hx0 + 0.6, hy - 3.6), (hx0 - 0.6 * k, hy - 6.6), (hx0 - 2.6 * k, hy - 8.0)], [1.2, 0.8, 0.3]),
             p["horn"], sh=(0.2, 0.3), hi=None, lw=LW_IN)
    # a frill of spines down the back of its head
    for k in range(3):
        bx, by = hx - 5.4 + k * 0.4, hy - 1.6 + k * 2.0
        part(head, Poly([(bx + 0.6, by - 1.0), (bx - 1.6, by + 0.2), (bx + 0.8, by + 1.2)]), shade(p["wing"], 0.4),
             sh=None, hi=None, lw=0.4)
    part(head, Ell(hx, hy, 6.2, 5.6), sc, sh=(0.7, 0.7), hi=(0.45, 0.45), gloss=(hx - 2.8, hy - 3.0, 2.2, 1.2),
         patches=[(Ell(hx + 4.0, hy + 2.6, 3.4, 2.4), p["belly"])])
    Ell(hx + 5.6, hy + 1.2, 0.5, 0.36).draw(head, fill=ink(sc))
    Ell(hx + 3.6, hy + 1.2, 0.45, 0.32).draw(head, fill=ink(sc))
    eye(head, hx + 0.6, hy - 1.0, 1.85, f, iris=p["iris"])
    eye(head, hx + 4.0, hy - 1.2, 1.4, f, iris=p["iris"], far=True)
    blush(head, hx - 1.6, hy + 2.0)
    if f == HAPPY:
        mouth_open(head, hx + 4.2, hy + 3.2, 1.3, 1.5, fang=True)
        # a sneeze of sparks for joy
        for (sx, sy, r) in ((hx + 8.6, hy + 2.6, 1.1), (hx + 9.6, hy + 0.8, 0.7), (hx + 9.4, hy + 4.2, 0.6)):
            Ell(sx, sy, r * 1.5, r * 1.3).draw(head, fill=(255, 150, 60, 200))
            Ell(sx, sy, r, r * 0.9).draw(head, fill=(255, 236, 140, 240))
    else:
        mouth_smile(head, hx + 4.2, hy + 3.4, 1.0)
        Poly([(hx + 3.5, hy + 3.5), (hx + 4.1, hy + 3.7), (hx + 3.8, hy + 4.4)]).draw(head, fill=(255, 255, 255))


@pet("fennec", size=1.0, fur=(240, 206, 150), cream=(255, 246, 226), inner=(252, 176, 166), tip=(150, 104, 74),
     beads=(56, 196, 196), charm=GOLD, iris=(150, 92, 44))
def fennec(d, f, p):
    fur = p["fur"]
    x, y = MID - 0.2, FOOT
    b = bound(f)
    sit = f == SIT
    up = b["up"]
    body = Turned(d, x, y, 0.0, sx=2.0 - b["squash"], sy=b["squash"], dy=-up)
    # the great fluffy tail with its dark tip
    tw = b["tail"]
    if sit:
        tail = [Ell(x - 5.6, y - 1.8, 3.6, 2.0), Ell(x - 2.4, y - 0.9, 3.0, 1.3)]
        fluff(d, tail, fur, regions=[(Ell(x - 9.2, y - 2.4, 1.8, 1.8), p["tip"])])
    else:
        tail = [Ell(x - 7.2, y - 6.2 - tw, 3.4, 2.4), Ell(x - 9.4, y - 7.8 - tw * 1.6, 2.4, 2.0)]
        fluff(body, tail, fur, regions=[(Ell(x - 10.8, y - 8.6 - tw * 1.6, 1.7, 1.7), p["tip"])])
    if sit:
        leg(d, (x + 0.4, y - 5.0), (x + 0.6, y), 1.2, shade(fur, 0.7))
        part(d, Ell(x - 1.2, y - 5.2, 4.4, 4.8), fur, patches=[(Ell(x + 0.8, y - 4.8, 2.6, 3.8), p["cream"])])
        part(d, Ell(x - 2.6, y - 2.2, 2.8, 2.2), fur, hi=None)
        leg(d, (x + 2.0, y - 5.0), (x + 2.0, y), 1.3, fur)
    else:
        a, h = b["front"], b["hind"]
        leg(body, (x + 2.2, y - 4.0), (x + 2.6 + a * 0.6, y - b["fl"] * 0.7), 1.1, shade(fur, 0.7))
        leg(body, (x - 3.6, y - 4.0), (x - 3.8 + h * 0.6, y - b["hl"]), 1.1, shade(fur, 0.7))
        part(body, Ell(x - 0.8, y - 5.6, 5.6, 3.4), fur, patches=[(Ell(x + 0.2, y - 3.6, 4.4, 1.6), p["cream"])])
        leg(body, (x - 4.4, y - 4.2), (x - 4.4 + h, y - b["hl"]), 1.2, fur)
        leg(body, (x + 1.4, y - 4.2), (x + 1.6 + a, y - b["fl"]), 1.2, fur)
    hx, hy = x + 3.8, y - (12.6 if sit else 11.0) - (0.0 if sit else up)
    head = Turned(d, hx, hy + 3.0, b["tilt"] if not sit else 8.0)
    # its turquoise beads, a gold charm hanging from them
    for k in range(7):
        t = k / 6.0
        bx, by = hx - 3.6 + t * 6.0, hy + 4.0 + math.sin(t * math.pi) * 1.4
        part(head, Ell(bx, by, 0.75, 0.75), p["beads"], sh=None, hi=None, lw=0.35)
    part(head, Poly([(hx - 0.2, hy + 5.2), (hx + 1.0, hy + 6.4), (hx - 0.2, hy + 7.6), (hx - 1.4, hy + 6.4)]),
         p["charm"], sh=(0.25, 0.25), hi=None, lw=0.4)
    # the head and its enormous ears, swept back as it bounds
    sweep = {STEP_A: -1.6, HAPPY: -0.8, SIT: 0.6}.get(f, 0.0)
    ear(head, (hx - 4.6, hy - 1.6), (hx - 6.2 + sweep, hy - 13.2), (hx - 0.6, hy - 4.2), shade(fur, 0.5), p["inner"])
    ear(head, (hx + 0.2, hy - 4.4), (hx + 3.4 + sweep * 0.6, hy - 13.8), (hx + 5.0, hy - 2.0), fur, p["inner"])
    part(head, Ell(hx, hy, 5.8, 5.0), fur, gloss=(hx - 2.4, hy - 2.8, 2.0, 1.1),
         patches=[(Ell(hx + 3.4, hy + 2.0, 3.2, 2.4), p["cream"]), (Ell(hx - 2.2, hy + 2.8, 2.6, 1.6), p["cream"])])
    nose(head, hx + 6.0, hy + 0.8, 0.95)
    eye(head, hx + 1.0, hy - 0.8, 1.7, f, iris=p["iris"], flick=True)
    eye(head, hx + 4.3, hy - 0.9, 1.4, f, iris=p["iris"], far=True)
    blush(head, hx - 1.0, hy + 1.8, rx=1.3)
    if f == HAPPY:
        mouth_open(head, hx + 4.4, hy + 2.6, 1.2, 1.5)
    else:
        mouth_w(head, hx + 4.6, hy + 2.6, 0.8)


@pet("owlet", size=1.16, down=(166, 130, 104), chest=(244, 230, 204), disc=(252, 244, 228), iris=(255, 190, 40),
     beak=(246, 166, 60))
def owlet(d, f, p):
    x, y = MID + 0.5, FOOT
    sit = f == SIT
    up = {HAPPY: 1.4}.get(f, 0.0)
    cy = y - 8.8 - up + (0.4 if sit else 0.0)
    # tiny feet, a round fluffy body, wings flapping
    for fx in (x - 1.8, x + 1.8):
        for k in (-0.9, 0.0, 0.9):
            stroke(d, [(fx, y - 1.4 - up), (fx + k, y - 0.3 - up)], 0.6, p["beak"])
    flap = {STEP_A: 1.0, STEP_B: -0.7, SIT: -1.0, HAPPY: 1.3}.get(f, 0.0)

    def wing(side, col):
        root = (x + side * 4.6, cy - 1.0)
        wing_pts = [root, (x + side * (7.6 + flap * 1.6), cy - 2.6 - flap * 4.4),
                    (x + side * (9.0 + flap * 0.8), cy + 0.6 - flap * 2.6), (x + side * (8.2 + flap * 0.2), cy + 3.2 - flap * 1.0),
                    (x + side * 6.4, cy + 4.4 - flap * 0.4), (x + side * 4.4, cy + 3.8)]
        part(d, Poly(wing_pts), col, sh=None, hi=None, lw=LW_IN)
        for k in (1, 2, 3):
            q = wing_pts[k + 1]
            stroke(d, [(q[0] - side * 0.6, q[1] - 0.2), (q[0] - side * 2.0, q[1] - 0.6)], 0.4, ink(col))

    wing(1, shade(p["down"], 0.7))
    puffs = [Ell(x, cy, 6.8, 7.6)] + [Ell(x + math.cos(t) * 6.4, cy + 0.8 + math.sin(t) * 6.8, 1.5, 1.4)
                                     for t in (math.radians(a) for a in range(25, 165, 28))]
    fluff(d, puffs, p["down"], sh=(0.8, 0.9))
    # its cream chest with rows of little marks
    part(d, Ell(x + 0.6, cy + 3.0, 4.0, 3.8), p["chest"], sh=(0.4, 0.5), hi=None, lw=LW_IN)
    for (mx, my) in ((x - 1.0, cy + 2.4), (x + 1.4, cy + 2.4), (x + 0.2, cy + 4.0), (x + 2.4, cy + 4.0), (x - 1.8, cy + 4.0)):
        stroke(d, bez((mx - 0.6, my), (mx, my + 0.6), (mx + 0.6, my), 3), 0.4, shade(p["chest"], 1.8))
    wing(-1, p["down"])
    # its tufts, and the two discs of its face with great round eyes, gold round black
    for (tx, lean) in ((x - 3.2, -2.2), (x + 3.8, 1.8)):
        part(d, Poly([(tx - 1.6, cy - 5.6), (tx + lean, cy - 10.4), (tx + 1.6, cy - 6.0)]), p["down"], sh=None, hi=None)
    head = Turned(d, x + 1.6, cy - 2.4, {SIT: 9.0, HAPPY: -8.0}.get(f, 0.0))
    for (ex, r) in ((x - 0.8, 3.0), (x + 3.8, 2.6)):
        part(head, Ell(ex, cy - 2.4, r, r * 0.96), p["disc"], sh=(0.3, 0.4), hi=None, lw=LW_IN)
    for (ex, r, far) in ((x - 0.8, 2.1, False), (x + 3.8, 1.8, True)):
        if f in (BLINK, HAPPY):
            eye(head, ex, cy - 2.4, r * 0.9, f)
        else:
            Ell(ex, cy - 2.3, r * 1.02, r * 1.02).draw(head, fill=ink(p["iris"]))
            Ell(ex, cy - 2.3, r * 0.92, r * 0.92).draw(head, fill=p["iris"])
            Ell(ex + 0.1, cy - 2.2, r * 0.56, r * 0.6).draw(head, fill=PUPIL)
            Ell(ex - r * 0.32, cy - 2.8, r * 0.3, r * 0.28).draw(head, fill=SHINE)
            Ell(ex + r * 0.34, cy - 1.7, r * 0.13, r * 0.13).draw(head, fill=SHINE)
    bx, by = x + 1.5, cy - 0.8
    if f == HAPPY:
        part(head, Poly([(bx - 0.9, by - 0.4), (bx + 0.9, by - 0.4), (bx, by + 0.6)]), p["beak"], sh=None, hi=None, lw=0.35)
        part(head, Poly([(bx - 0.6, by + 0.9), (bx + 0.6, by + 0.9), (bx, by + 1.7)]), p["beak"], sh=None, hi=None, lw=0.35)
    else:
        part(head, Poly([(bx - 0.9, by - 0.4), (bx + 0.9, by - 0.4), (bx, by + 1.6)]), p["beak"], sh=None, hi=None, lw=0.35)
    blush(head, x - 2.8, cy + 0.6, rx=1.1)
    blush(head, x + 6.0, cy + 0.6, rx=0.9)


@pet("kitten", size=1.08, fur=(62, 56, 86), rim=(124, 116, 164), inner=(255, 164, 186), iris=(132, 226, 96), sock=(240, 236, 248),
     collar=(255, 128, 40), bell=GOLD)
def kitten(d, f, p):
    fur = p["fur"]
    x, y = MID - 0.5, FOOT
    b = bound(f)
    sit = f == SIT
    up = b["up"]
    body = Turned(d, x, y, 0.0, sx=2.0 - b["squash"], sy=b["squash"], dy=-up)
    # the tail, up and curled at its tip, swinging as it goes
    sw = b["tail"]
    if sit:
        tail = Limb([(x - 3.6, y - 1.6), (x - 6.6, y - 1.4), (x - 8.2, y - 3.2), (x - 7.8, y - 5.2)], [1.2, 1.1, 0.9, 0.8])
        part(d, tail, fur, sh=None, hi=None, lw=LW_IN)
    else:
        tail = Limb([(x - 4.6, y - 5.2), (x - 7.6, y - 8.0), (x - 8.4 + sw, y - 12.6), (x - 6.6 + sw * 1.4, y - 14.2)],
                    [1.3, 1.1, 0.95, 0.85])
        part(body, tail, fur, sh=None, hi=(0.3, 0.3), hi_tone=p["rim"], lw=LW_IN)
    if sit:
        leg(d, (x + 0.6, y - 5.0), (x + 0.6, y), 1.2, shade(fur, 0.5), sole=p["sock"])
        part(d, Ell(x - 1.4, y - 5.0, 4.4, 4.8), fur, hi_tone=p["rim"])
        part(d, Ell(x - 2.8, y - 2.2, 2.8, 2.2), fur, hi=None)
        leg(d, (x + 2.0, y - 5.0), (x + 2.0, y), 1.3, fur)
        Ell(x + 2.2, y - 0.75, 1.3, 0.8).draw(d, fill=p["sock"])
    else:
        a, h = b["front"], b["hind"]
        leg(body, (x + 2.0, y - 4.0), (x + 2.4 + a * 0.6, y - b["fl"] * 0.7), 1.1, shade(fur, 0.5))
        leg(body, (x - 3.6, y - 4.0), (x - 3.8 + h * 0.6, y - b["hl"]), 1.1, shade(fur, 0.5))
        part(body, Ell(x - 0.8, y - 5.6, 5.4, 3.4), fur, hi_tone=p["rim"])
        for (lx, px) in ((x - 4.4, x - 4.4 + h), (x + 1.2, x + 1.4 + a)):
            pl = b["hl"] if lx < x else b["fl"]
            leg(body, (lx, y - 4.2), (px, y - pl), 1.2, fur)
            Ell(px + 0.2, y - pl - 0.75, 1.3, 0.8).draw(body, fill=p["sock"])
    hx, hy = x + 3.6, y - (12.8 if sit else 11.4) - (0.0 if sit else up)
    head = Turned(d, hx, hy + 3.0, b["tilt"] if not sit else 9.0)
    # its collar and its bell
    part(head, Poly(bez((hx - 4.4, hy + 3.6), (hx, hy + 6.4), (hx + 4.2, hy + 4.0), 8) +
                    bez((hx + 4.0, hy + 5.8), (hx, hy + 8.2), (hx - 4.2, hy + 5.4), 8)), p["collar"], sh=(0.3, 0.4),
         hi=(0.3, 0.3), lw=LW_IN)
    part(head, Ell(hx + 0.4, hy + 8.2, 1.3, 1.25), p["bell"], sh=(0.3, 0.3), hi=None, lw=0.4,
         gloss=(hx, hy + 7.8, 0.5, 0.4))
    stroke(head, [(hx - 0.5, hy + 8.6), (hx + 1.3, hy + 8.6)], 0.3, ink(p["bell"]))
    # ears, a pink inside each (one flopped a little as it tilts its head, sitting)
    ear(head, (hx - 5.0, hy - 1.6), (hx - 5.2 - (1.2 if f == STEP_A else 0.0), hy - 9.2), (hx - 1.2, hy - 4.4),
        fur, p["inner"])
    ear(head, (hx + 0.8, hy - 4.6), (hx + 3.6 + (1.0 if sit else 0.0), hy - 9.6 + (1.0 if sit else 0.0)),
        (hx + 5.2, hy - 1.8), fur, p["inner"])
    part(head, Ell(hx, hy, 6.0, 5.2), fur, hi_tone=p["rim"], gloss=(hx - 2.6, hy - 3.0, 2.0, 1.0),
         patches=[(Ell(hx + 3.2, hy + 2.2, 2.6, 1.8), lit(fur, 1.2))])
    for (ex, r, far) in ((hx + 0.8, 1.9, False), (hx + 4.3, 1.55, True)):
        eye(head, ex, hy - 0.6, r, f, iris=p["iris"], far=far, flick=not far, lash=(18, 14, 30))
    nose(head, hx + 3.6, hy + 1.6, 0.6, colour=p["inner"])
    blush(head, hx - 1.0, hy + 2.0, rx=1.3)
    if f == HAPPY:
        mouth_open(head, hx + 3.6, hy + 2.6, 1.1, 1.3, fang=True)
    else:
        mouth_w(head, hx + 3.6, hy + 2.6, 0.7, colour=(250, 196, 220), lw=0.4)
    for k in (-0.6, 0.6):
        stroke(head, [(hx + 5.6, hy + 1.7 + k), (hx + 8.0, hy + 1.2 + k * 2.0)], 0.3, (226, 220, 244))


@pet("frog", size=1.18, skin=(104, 210, 76), belly=(244, 250, 196), eye=(240, 48, 48), feet=(255, 148, 54), stripe=(62, 116, 226))
def frog(d, f, p):
    sk = p["skin"]
    x, y = MID - 0.2, FOOT
    air = {STEP_A: 2.4, HAPPY: 1.6}.get(f, 0.0)
    crouch = f in (STAND, BLINK, SIT, STEP_B)
    # landing from a hop it squashes a little, sitting it settles lower still
    sq = {STEP_B: 0.85, SIT: 0.92}.get(f, 1.0)
    st = {STEP_A: 1.06}.get(f, 1.0)
    body = Turned(d, x, y, -10.0 if f == STEP_A else 0.0, sx=(2.0 - sq) * (2.0 - st), sy=sq * st, dy=-air)
    # hind legs, folded crouching or thrown out behind mid-hop
    if crouch:
        part(body, Ell(x - 4.6, y - 2.8, 3.6, 2.8), sk, sh=(0.5, 0.6), hi=(0.3, 0.3))
        part(body, Ell(x - 3.4, y - 0.7, 2.8, 0.9), p["feet"], sh=None, hi=None, lw=LW_IN)
    else:
        part(body, Limb([(x - 3.4, y - 3.6), (x - 6.8, y - 2.4), (x - 9.0, y - 0.8)], [2.6, 1.8, 1.1]), sk,
             sh=(0.4, 0.4), hi=None, lw=LW_IN)
        for k in (-1, 0, 1):
            part(body, Limb([(x - 9.0, y - 0.8), (x - 10.8, y - 0.8 + k * 0.9)], [0.55, 0.6]), p["feet"], sh=None,
                 hi=None, lw=0.35)
    # a round body, a pale belly, the blue stripe along its flank
    part(body, Ell(x, y - 5.0, 6.4, 4.8), sk, sh=(0.8, 0.8), hi=(0.45, 0.45),
         patches=[(Ell(x + 2.0, y - 3.2, 3.8, 2.8), p["belly"]),
                  (Poly(bez((x - 5.8, y - 5.6), (x - 3.0, y - 3.4), (x - 0.2, y - 2.6), 6) +
                        bez((x - 0.2, y - 1.8), (x - 3.4, y - 2.4), (x - 5.6, y - 4.4), 6)), p["stripe"])])
    for (sx, sy, r) in ((x - 2.6, y - 7.6, 0.6), (x - 0.4, y - 8.2, 0.45), (x - 4.2, y - 6.2, 0.4)):
        Ell(sx, sy, r, r * 0.8).draw(body, fill=lit(sk, 1.3))
    arm_up = -3.6 if f == HAPPY else 0.0
    fx = x + 3.8 + (0.9 if f == STEP_B else 0.0)
    part(body, Limb([(x + 2.4, y - 4.6), (x + 3.4, y - 2.6 + arm_up * 0.5), (fx, y - 0.9 + arm_up)], [1.25, 1.1, 1.0]), sk,
         sh=(0.3, 0.3), hi=None, lw=LW_IN)
    for k in (-0.9, 0.0, 0.9):
        part(body, Ell(fx + k + 0.4, y - 0.55 + arm_up, 0.7, 0.55), p["feet"], sh=None, hi=None, lw=0.3)
    # the head: wide, two great red eyes sitting up on top of it
    hx, hy = x + 3.2, y - 9.6
    head = Turned(body, hx, hy + 2.0, {SIT: 7.0, HAPPY: -8.0}.get(f, 0.0))
    for (ex, r) in ((hx - 2.4, 2.5), (hx + 2.6, 2.2)):
        part(head, Ell(ex, hy - 3.0, r, r), sk, sh=None, hi=None)
    part(head, Ell(hx, hy, 5.6, 3.8), sk, sh=(0.6, 0.6), hi=(0.4, 0.4), gloss=(hx - 2.4, hy - 1.6, 2.0, 0.9))
    for (ex, r) in ((hx - 2.4, 2.5), (hx + 2.6, 2.2)):
        Ell(ex, hy - 3.0, r - 0.4, r - 0.4).draw(head, fill=sk)
        if f in (BLINK, HAPPY):
            eye(head, ex, hy - 2.8, r * 0.72, f)
        else:
            Ell(ex, hy - 3.0, r * 0.86, r * 0.86).draw(head, fill=ink(p["eye"]))
            Ell(ex, hy - 3.0, r * 0.78, r * 0.78).draw(head, fill=p["eye"])
            Ell(ex, hy - 2.6, r * 0.66, r * 0.4).draw(head, fill=lit(p["eye"], 1.0))
            Ell(ex + 0.1, hy - 3.0, r * 0.26, r * 0.6).draw(head, fill=PUPIL)
            Ell(ex - r * 0.32, hy - 3.6, r * 0.26, r * 0.24).draw(head, fill=SHINE)
            Ell(ex + r * 0.34, hy - 2.4, r * 0.11, r * 0.11).draw(head, fill=SHINE)
    blush(head, hx - 2.6, hy + 1.2, rx=1.2)
    blush(head, hx + 4.0, hy + 1.2, rx=1.0)
    if f == HAPPY:
        mouth_open(head, hx + 0.8, hy + 1.0, 1.6, 1.6)
    else:
        stroke(head, bez((hx - 2.6, hy + 0.8), (hx + 0.6, hy + 2.6), (hx + 4.2, hy + 0.8), 8), 0.55, ink(sk))


@pet("lamb", size=1.15, wool=(252, 252, 255), face=(108, 98, 132), hoof=(70, 64, 86), bell=GOLD, bow=(110, 176, 250),
     iris=(60, 52, 90))
def lamb(d, f, p):
    x, y = MID + 0.5, FOOT - 1.0
    sit = f == SIT
    up = {HAPPY: 1.2}.get(f, 0.0)
    cy = y - 8.0 - up + (1.4 if sit else 0.0)
    a = {STEP_A: 1.0, STEP_B: -1.0}.get(f, 0.0)
    tilt = {STEP_A: -5.0, STEP_B: 4.0}.get(f, 0.0)
    g = Turned(d, x, cy, tilt)
    # little dark legs dangling under the cloud of it (kicking as it floats along)
    if not sit:
        for (lx, k) in ((x - 4.0, 1), (x - 1.4, -1), (x + 1.6, 1), (x + 4.0, -1)):
            ft = (lx + a * k * 0.8, y - up - (0.6 if k * a > 0 else 0.0))
            part(g, Limb([(lx, cy + 3.2), ft], [0.85, 0.8]), p["hoof"], sh=None, hi=None, lw=0.4)
    else:
        for lx in (x - 3.0, x + 3.6):
            part(g, Ell(lx, y + 0.0 - 0.6, 1.4, 0.75), p["hoof"], sh=None, hi=None, lw=0.4)
    # a cloud of wool
    puffs = [Ell(x - 0.6, cy, 6.6, 4.6)]
    for t in range(0, 360, 30):
        r = math.radians(t + 8)
        puffs.append(Ell(x - 0.6 + math.cos(r) * 6.0, cy + math.sin(r) * 4.0, 2.3, 2.1))
    fluff(d if tilt == 0 else g, puffs, p["wool"], sh=(0.8, 1.0), tone=(208, 214, 240),
          regions=[(Ell(x - 3.6, cy - 3.2, 2.2, 1.2), (255, 255, 255))])
    for (wx, wy) in ((x - 2.6, cy - 0.4), (x - 4.6, cy + 1.6), (x - 0.6, cy + 2.0)):
        stroke(g, bez((wx - 0.9, wy), (wx, wy - 0.8), (wx + 0.9, wy), 4), 0.35, (200, 206, 234))
    # its face, dark, with floppy ears, a tuft of wool on top, a bell on a blue ribbon
    hx, hy = x + 5.4, cy - 2.4
    head = Turned(g, hx, hy, {SIT: 9.0, HAPPY: -10.0}.get(f, 0.0))
    flop = {STEP_A: -0.8, STEP_B: 0.8, HAPPY: -1.2}.get(f, 0.0)
    part(head, Limb([(hx - 2.6, hy - 1.2), (hx - 5.0, hy + 0.2 + flop)], [1.0, 1.2]), shade(p["face"], 0.6), sh=None,
         hi=None, lw=LW_IN)
    part(head, Ell(hx, hy + 0.4, 4.2, 4.0), p["face"], sh=(0.5, 0.5), hi=(0.35, 0.35),
         gloss=(hx - 1.4, hy - 1.6, 1.4, 0.8))
    part(head, Limb([(hx + 2.8, hy - 1.0), (hx + 5.0, hy + 0.6 - flop)], [1.0, 1.2]), p["face"], sh=None, hi=None,
         lw=LW_IN, patches=[(Ell(hx + 4.4, hy + 0.4 - flop, 0.8, 0.6), (240, 160, 190))])
    fluff(head, [Ell(hx - 0.8, hy - 3.2, 2.2, 1.6), Ell(hx + 1.0, hy - 3.6, 1.8, 1.4), Ell(hx + 2.2, hy - 2.8, 1.2, 1.1)],
          p["wool"], sh=(0.4, 0.5), tone=(208, 214, 240), lw=LW_IN)
    for (ex, r, far) in ((hx - 1.0, 1.45, False), (hx + 2.0, 1.25, True)):
        if f in (BLINK, HAPPY):
            eye(head, ex, hy + 0.5, r, f, lash=(250, 246, 255))
        else:
            Ell(ex, hy + 0.5, r * (0.8 if far else 1.0) + 0.3, r * 1.2 + 0.3).draw(head, fill=(250, 246, 255))
            eye(head, ex + 0.1, hy + 0.6, r * 0.9, f, iris=p["iris"], far=far)
    blush(head, hx - 2.0, hy + 2.2, rx=1.0, ry=0.6)
    if f == HAPPY:
        mouth_open(head, hx + 0.6, hy + 2.4, 0.8, 1.0)
    else:
        mouth_smile(head, hx + 0.6, hy + 2.6, 0.6, colour=(250, 200, 220), lw=0.4)
    stroke(head, bez((hx - 3.6, hy + 3.2), (hx - 1.0, hy + 4.6), (hx + 1.6, hy + 3.8), 6), 1.0, p["bow"])
    part(head, Poly([(hx - 3.0, hy + 3.4), (hx - 5.2, hy + 2.2), (hx - 4.8, hy + 4.8)]), p["bow"], sh=None, hi=None, lw=0.4)
    part(head, Ell(hx - 1.0, hy + 5.6, 1.3, 1.25), p["bell"], sh=(0.3, 0.3), hi=None, lw=0.4,
         gloss=(hx - 1.4, hy + 5.2, 0.5, 0.4))
    stroke(head, [(hx - 1.8, hy + 6.0), (hx - 0.2, hy + 6.0)], 0.3, ink(p["bell"]))


@pet("red_panda", size=1.02, fur=(218, 92, 40), mask=(255, 246, 236), dark=(76, 40, 40), ring=(150, 62, 32),
     blossom=(255, 170, 200), iris=(90, 50, 34))
def red_panda(d, f, p):
    fur = p["fur"]
    x, y = MID - 0.4, FOOT
    b = bound(f)
    sit = f == SIT
    up = b["up"]
    body = Turned(d, x, y, 0.0, sx=2.0 - b["squash"], sy=b["squash"], dy=-up)
    # the great ringed tail
    tw = b["tail"]
    if sit:
        tpts = [(x - 3.4, y - 1.8), (x - 7.2, y - 2.0), (x - 9.0, y - 4.6), (x - 8.6, y - 7.6)]
        tg = d
    else:
        tpts = [(x - 4.4, y - 5.0), (x - 8.4, y - 6.0 - tw * 0.4), (x - 10.4, y - 9.4 - tw), (x - 9.4, y - 12.4 - tw * 1.4)]
        tg = body
    tail = Limb(tpts, [2.1, 2.5, 2.3, 1.7])
    rings = []
    for k in range(3):
        (ax, ay), (bx2, by2) = tpts[k], tpts[k + 1]
        mx, my = (ax + bx2) / 2.0, (ay + by2) / 2.0
        ang = math.atan2(by2 - ay, bx2 - ax)
        rings.append((Poly([(mx + math.cos(ang) * 0.7 + math.sin(ang) * 3.0, my + math.sin(ang) * 0.7 - math.cos(ang) * 3.0),
                            (mx + math.cos(ang) * 0.7 - math.sin(ang) * 3.0, my + math.sin(ang) * 0.7 + math.cos(ang) * 3.0),
                            (mx - math.cos(ang) * 0.7 - math.sin(ang) * 3.0, my - math.sin(ang) * 0.7 + math.cos(ang) * 3.0),
                            (mx - math.cos(ang) * 0.7 + math.sin(ang) * 3.0, my - math.sin(ang) * 0.7 - math.cos(ang) * 3.0)]),
                      p["ring"]))
    part(tg, tail, fur, sh=(0.5, 0.5), hi=(0.35, 0.35), patches=rings, lw=LW_IN)
    if sit:
        leg(d, (x + 0.6, y - 5.0), (x + 0.6, y), 1.3, shade(p["dark"], 0.5))
        part(d, Ell(x - 1.2, y - 5.0, 4.6, 4.8), fur, patches=[(Ell(x + 0.8, y - 3.2, 2.8, 2.4), p["dark"])])
        part(d, Ell(x - 2.8, y - 2.2, 2.8, 2.2), fur, hi=None)
        leg(d, (x + 2.0, y - 5.0), (x + 2.0, y), 1.4, p["dark"])
    else:
        a, h = b["front"], b["hind"]
        leg(body, (x + 2.2, y - 4.0), (x + 2.6 + a * 0.6, y - b["fl"] * 0.7), 1.3, shade(p["dark"], 0.5))
        leg(body, (x - 3.6, y - 4.0), (x - 3.8 + h * 0.6, y - b["hl"]), 1.3, shade(p["dark"], 0.5))
        part(body, Ell(x - 0.8, y - 5.4, 5.8, 3.6), fur, patches=[(Ell(x + 0.4, y - 2.6, 4.2, 1.4), p["dark"])])
        leg(body, (x - 4.4, y - 3.8), (x - 4.4 + h, y - b["hl"]), 1.4, p["dark"])
        leg(body, (x + 1.4, y - 3.8), (x + 1.6 + a, y - b["fl"]), 1.4, p["dark"])
    hx, hy = x + 3.6, y - (12.8 if sit else 11.2) - (0.0 if sit else up)
    head = Turned(d, hx, hy + 3.0, b["tilt"] if not sit else 8.0)
    # round ears, white-rimmed, a cherry blossom tucked by the near one
    for (ex, ey) in ((hx - 4.2, hy - 3.8), (hx + 2.4, hy - 4.6)):
        part(head, Ell(ex, ey, 2.3, 2.2), fur, sh=None, hi=None)
        Ell(ex + 0.1, ey + 0.2, 1.6, 1.5).draw(head, fill=p["mask"])
        Ell(ex + 0.2, ey + 0.5, 1.0, 0.9).draw(head, fill=p["dark"])
    part(head, Ell(hx, hy, 6.2, 5.2), fur, gloss=(hx - 2.8, hy - 3.0, 2.0, 1.0),
         patches=[(Ell(hx + 2.8, hy + 2.2, 3.6, 2.4), p["mask"]), (Ell(hx - 2.6, hy + 1.6, 1.9, 1.6), p["mask"]),
                  (Ell(hx + 0.6, hy - 3.2, 1.4, 0.75), p["mask"]), (Ell(hx + 4.0, hy - 3.2, 1.1, 0.65), p["mask"])])
    # the blossom: five pink petals round a gold heart
    bx, by = hx - 2.2, hy - 4.6
    petals = [Ell(bx + math.cos(math.radians(k * 72 - 90)) * 1.0, by + math.sin(math.radians(k * 72 - 90)) * 1.0, 0.85, 0.85)
              for k in range(5)]
    fluff(head, petals, p["blossom"], sh=None, lw=0.35)
    Ell(bx, by, 0.45, 0.45).draw(head, fill=GOLD)
    nose(head, hx + 5.6, hy + 1.0, 0.9)
    eye(head, hx + 0.6, hy - 0.7, 1.7, f, iris=p["iris"])
    eye(head, hx + 4.0, hy - 0.8, 1.4, f, iris=p["iris"], far=True)
    blush(head, hx - 1.2, hy + 2.6, rx=1.2)
    if f == HAPPY:
        mouth_open(head, hx + 3.8, hy + 2.8, 1.1, 1.4)
    else:
        mouth_w(head, hx + 3.8, hy + 2.8, 0.75)


@pet("axolotl", size=1.08, skin=(255, 172, 198), belly=(255, 218, 230), gill=(236, 74, 130), glow=(255, 150, 220),
     iris=(40, 30, 50))
def axolotl(d, f, p):
    sk = p["skin"]
    x, y = MID - 0.8, FOOT
    sit = f == SIT
    up = {HAPPY: 1.2}.get(f, 0.0)
    # its tail with a fin along it, swaying the steps' ways
    sway = {STEP_A: 1.0, STEP_B: -1.0, HAPPY: 1.6}.get(f, 0.0)
    tpts = [(x - 3.0, y - 3.8 - up), (x - 7.2, y - 3.6 - up + sway * 0.5), (x - 11.0, y - 5.0 - up + sway)]
    fluff(d, [Limb(tpts, [2.8, 2.3, 0.6]), Limb(tpts, [1.7, 1.3, 0.5])], p["belly"], sh=(0.3, 0.4), lw=LW_IN)
    part(d, Limb(tpts, [1.7, 1.2, 0.4]), sk, sh=(0.3, 0.4), hi=None, lw=LW_IN)
    a = {STEP_A: 0.9, STEP_B: -0.9}.get(f, 0.0)
    # sitting, its legs tucked under and its body down on the ground
    low = 1.0 if sit else 0.0
    for lx in (x - 2.6 - a, x + 2.8 + a):
        leg(d, (lx, y - 3.4 - up + low), (lx + 0.4, y - up * 0.6), 0.9, shade(sk, 0.8))
    part(d, Ell(x, y - 4.4 - up + low, 5.4, 3.3), sk, sh=(0.7, 0.8), hi=(0.4, 0.4),
         patches=[(Ell(x + 0.8, y - 2.6 - up + low, 3.6, 1.4), p["belly"])])
    for (sx, sy) in ((x - 2.8, y - 6.0), (x - 0.4, y - 6.8), (x + 1.8, y - 6.2)):
        Ell(sx, sy - up + low, 0.5, 0.4).draw(d, fill=lit(sk, 1.4))
    for lx in (x - 1.6 + a, x + 3.8 - a):
        leg(d, (lx, y - 3.2 - up + low), (lx + 0.4, y - up * 0.6), 1.0, sk)
    # a wide head, its frilly gills three a side (lit at their tips: it glows a little under the neon), big eyes far
    # apart and a wide happy smile
    hx, hy = x + 4.8, y - 9.4 - up + low
    head = Turned(d, hx, hy + 2.0, {SIT: 7.0, HAPPY: -9.0, STEP_A: -3.0, STEP_B: 3.0}.get(f, 0.0))
    wig = {STEP_A: 6.0, STEP_B: -6.0, HAPPY: 10.0}.get(f, 0.0)

    def gills(gx0, gy0, angs, length, colour):
        for k, ang in enumerate(angs):
            t = math.radians(ang + wig * (1 if k % 2 else -1))
            gx, gy = gx0 + math.cos(t) * length, gy0 + math.sin(t) * length * 0.92
            fluff(head, [Limb([(gx0, gy0), (gx, gy)], [1.05, 0.85])] +
                  [Ell(gx0 + (gx - gx0) * j, gy0 + (gy - gy0) * j, 0.75, 0.75) for j in (0.45, 0.75, 1.0)],
                  colour, sh=None, lw=0.45)
            Ell(gx, gy, 0.55, 0.55).draw(head, fill=p["glow"])
            Ell(gx - 0.15, gy - 0.15, 0.25, 0.25).draw(head, fill=(255, 240, 250))

    gills(hx - 4.0, hy - 0.4, (-150, -118, -86), 4.8, shade(p["gill"], 0.5))
    part(head, Ell(hx, hy, 5.8, 4.5), sk, sh=(0.6, 0.6), hi=(0.4, 0.4), gloss=(hx - 2.4, hy - 2.6, 2.0, 1.0))
    gills(hx + 3.2, hy - 2.2, (-70, -40, -12), 3.4, p["gill"])
    eye(head, hx - 0.9, hy - 0.4, 1.55, f, iris=p["iris"])
    eye(head, hx + 3.2, hy - 0.5, 1.3, f, iris=p["iris"], far=True)
    blush(head, hx - 2.8, hy + 1.8, rx=1.2)
    blush(head, hx + 4.6, hy + 1.6, rx=0.9)
    if f == HAPPY:
        mouth_open(head, hx + 1.2, hy + 1.6, 1.5, 1.6)
    else:
        stroke(head, bez((hx - 1.6, hy + 1.4), (hx + 1.2, hy + 3.0), (hx + 3.8, hy + 1.4), 8), 0.55, ink(sk))


@pet("inkling", size=1.06, ink_=(64, 96, 214), deep=(40, 52, 150), gloss_=(170, 206, 255), hat=(112, 70, 186),
     band=GOLD, quill=(250, 246, 236), iris=(40, 170, 220))
def inkling(d, f, p):
    """A drop of the Spilt Inkwell's ink that got out of its pot and won't go back in: a round blob of glossy blue with
    big eyes and two little nubs for arms, in a mage's pointed hat of violet with a gilt band and a star, a quill tucked
    in it; it hops (stretched as it springs, squashed as it lands, a ring of ink drops splashed round it)."""
    ink_ = p["ink_"]
    x, y = MID + 0.6, FOOT
    up = {STEP_A: 2.0, HAPPY: 1.6}.get(f, 0.0)
    # stretched tall as it springs, squashed wide as it lands, settled low sitting
    sx = {STEP_A: 0.88, STEP_B: 1.16, SIT: 1.08}.get(f, 1.0)
    sy = {STEP_A: 1.10, STEP_B: 0.82, SIT: 0.92}.get(f, 1.0)
    if f == STEP_B:
        # the splash it lands in: drops of ink round its foot
        for (dx, dy, r) in ((-8.2, -0.4, 0.9), (-6.6, 0.4, 0.6), (7.4, -0.2, 0.8), (8.8, -1.0, 0.5), (-9.4, -1.6, 0.45)):
            part(d, Ell(x + dx, y + dy - 0.6, r * 1.3, r), ink_, sh=None, hi=None, lw=0.35, gloss=(x + dx - 0.3, y + dy - 0.9, r * 0.5, r * 0.3))
    if f == STEP_A:
        # a drop or two left behind it as it springs
        for (dx, dy, r) in ((-2.0, -0.6, 0.7), (1.0, -1.2, 0.5)):
            part(d, Ell(x + dx, y + dy, r, r * 1.2), ink_, sh=None, hi=None, lw=0.3)
    body = Turned(d, x, y - up, {STEP_A: -6.0, HAPPY: -5.0}.get(f, 0.0), sx=sx, sy=sy, dy=0.0)
    bx, by = x, y - up
    # its nubs of arms, up for joy
    arm = -3.0 if f == HAPPY else (-1.0 if f == STEP_A else 0.0)
    part(body, Ell(bx - 7.0, by - 4.4 + arm, 1.8, 1.4), ink_, sh=(0.3, 0.3), hi=None, tone=p["deep"], lw=LW_IN)
    part(body, Ell(bx + 7.2, by - 4.0 + arm, 1.7, 1.3), ink_, sh=(0.3, 0.3), hi=None, tone=p["deep"], lw=LW_IN)
    # the blob: a drop sat on its round bottom, a little point at its crown under the hat
    blob_pts = arc_pts(bx, by - 6.2, 7.4, 6.2, -10, 190, 22) + \
        bez((bx - 7.3, by - 7.4), (bx - 6.0, by - 12.6), (bx - 0.6, by - 13.4), 6)[1:] + \
        bez((bx - 0.6, by - 13.4), (bx + 5.8, by - 12.6), (bx + 7.3, by - 7.4), 6)[1:]
    part(body, Poly(blob_pts), ink_, sh=(1.2, 1.0), tone=p["deep"], hi=(0.5, 0.5), hi_tone=lit(ink_, 1.0),
         gloss=(bx - 3.4, by - 9.6, 2.4, 1.6))
    # a glint of the lamp off it, low on its belly
    Ell(bx + 3.6, by - 2.6, 1.2, 0.6).draw(body, fill=p["gloss_"] + (200,))
    # its face
    ey = by - 7.0
    eye(body, bx - 0.4, ey, 2.0, f, iris=p["iris"])
    eye(body, bx + 4.0, ey, 1.75, f, iris=p["iris"], far=True)
    blush(body, bx - 2.6, ey + 2.8, rx=1.3)
    blush(body, bx + 5.8, ey + 2.8, rx=1.0)
    if f == HAPPY:
        mouth_open(body, bx + 1.8, ey + 2.8, 1.4, 1.6)
    elif f == SIT:
        mouth_smile(body, bx + 1.8, ey + 3.0, 0.8, colour=(190, 214, 255))
    else:
        mouth_w(body, bx + 1.8, ey + 2.9, 0.8, colour=(190, 214, 255))
    # the hat, tipped back as it springs and over its eyes a little as it sits
    hx, hy = bx - 0.4, by - 12.2
    hat = Turned(body, hx, hy, {STEP_A: -14.0, STEP_B: 6.0, SIT: 12.0, HAPPY: -10.0}.get(f, -4.0))
    part(hat, Ell(hx, hy, 6.4, 1.9), p["hat"], sh=(0.0, 0.6), hi=(0.0, -0.3), lw=LW)
    cone = bez((hx - 4.6, hy - 0.4), (hx - 2.8, hy - 5.0), (hx + 0.2, hy - 7.6), 8) + \
        bez((hx + 0.2, hy - 7.6), (hx + 2.4, hy - 9.0), (hx + 5.6, hy - 7.8), 6)[1:] + \
        bez((hx + 5.6, hy - 7.8), (hx + 2.8, hy - 6.6), (hx + 3.0, hy - 4.4), 5)[1:] + [(hx + 4.4, hy - 0.4)]
    part(hat, Poly(cone), p["hat"], sh=(1.1, 0.0), hi=(0.4, 0.0), lw=LW)
    part(hat, Poly([(hx - 4.6, hy - 0.4), (hx + 4.4, hy - 0.4), (hx + 4.0, hy - 2.4), (hx - 4.0, hy - 2.4)]), p["band"],
         sh=None, hi=None, lw=LW_IN)
    # a star on it, and a quill tucked in its band
    sx_, sy_ = hx - 0.6, hy - 4.4
    Poly([(sx_ + (1.4 if k % 2 == 0 else 0.6) * math.cos(math.radians(-90 + k * 36)),
           sy_ + (1.4 if k % 2 == 0 else 0.6) * math.sin(math.radians(-90 + k * 36))) for k in range(10)]).draw(hat, fill=p["band"])
    # (a feather: its vane a curved leaf either side of its shaft, a notch in it, its quill's gilt nib in the band)
    base, tip = (hx + 3.0, hy - 1.6), (hx + 7.6, hy - 7.6)
    vane = bez(base, (hx + 6.6, hy - 3.0), tip, 8) + bez(tip, (hx + 3.8, hy - 5.8), (hx + 3.4, hy - 2.4), 8)[1:]
    part(hat, Poly(vane), p["quill"], sh=(0.4, 0.3), hi=None, lw=0.45, tone=(206, 214, 238))
    stroke(hat, bez((hx + 3.2, hy - 2.0), (hx + 5.2, hy - 4.2), (hx + 7.4, hy - 7.4), 6), 0.3, (170, 170, 196))
    stroke(hat, [(hx + 5.9, hy - 4.2), (hx + 6.7, hy - 4.0)], 0.35, (170, 170, 196))
    Ell(hx + 3.0, hy - 1.4, 0.7, 0.5).draw(hat, fill=p["band"])



@pet("balloon_pup", size=1.08, rubber=(255, 132, 186), deep=(214, 76, 140), shine=(255, 226, 240), knot=(196, 58, 120),
     bow=(232, 52, 64), bow2=(255, 250, 240), iris=(54, 120, 210), string=(250, 244, 232))
def balloon_pup(d, f, p):
    """A dog twisted out of a pink balloon by a clown of the Ringside that came alive with a squeak: a sausage of a body,
    a round head with a sausage of a snout, two loops for ears and four stubby sausages for legs, every twist a little
    pinched knot, glossy all over with a balloon's shine; big eyes, a blush, a bow of the fair's red and white at its
    neck and its tied end trailing a curl of string. It floats (the client lifts it): its legs paddle the air as it goes,
    tucked as it sits, out for joy."""
    rub, deep = p["rubber"], p["deep"]
    x, y = MID - 0.4, FOOT - 1.0
    up = {HAPPY: 1.4}.get(f, 0.0)
    sit = f == SIT
    tilt = {STEP_A: -6.0, STEP_B: 4.0, HAPPY: -4.0, SIT: 3.0}.get(f, 0.0)
    g = Turned(d, x, y - 7.0, tilt)
    by = y - 7.4 - up + (1.0 if sit else 0.0)

    def sausage(dd, a, b, r, **kw):
        part(dd, Limb([a, b], [r, r], cap=True, cap0=True), rub, sh=(0.6, 0.8), tone=deep, hi=(0.35, 0.35),
             hi_tone=lit(rub, 0.8), **kw)

    def knot(dd, kx, ky, r=0.7):
        Ell(kx, ky, r, r * 0.9).draw(dd, fill=p["knot"])

    # the tied end and its curl of string, out behind
    tx, ty = x - 8.2, by - 1.6
    stroke(g, bez((tx - 0.6, ty), (tx - 3.2, ty + 2.4), (tx - 2.0, ty + 5.2), 6) + bez((tx - 2.0, ty + 5.2), (tx - 0.8, ty + 7.6),
                                                                                    (tx - 3.0, ty + 9.6), 5)[1:], 0.34, p["string"])
    # its legs: two far ones first, then its body, then the near two (paddling as it goes, tucked as it sits)
    swing = {STEP_A: 1.6, STEP_B: -1.6, HAPPY: 2.2}.get(f, 0.0)
    drop = 2.2 if sit else 4.6

    def legs(far):
        for (k, lx) in enumerate((x - 5.4, x + 2.6)):
            s_ = swing * (1 if (k == 0) != far else -1)
            ox = 0.9 if far else 0.0
            a = (lx + ox, by + 1.2)
            b = (lx + ox + s_, by + 1.2 + drop)
            sausage(g, a, b, 1.25, lw=LW_IN if far else LW)
    legs(True)
    # the tail: a short sausage curled up at the back
    sausage(g, (x - 7.2, by - 0.6), (x - 8.6, by - 3.8 - (1.0 if f == HAPPY else 0.0)), 1.05)
    # the body: one long sausage, glossy
    part(g, Limb([(x - 7.0, by), (x + 3.0, by - 0.4)], [2.9, 2.9], cap=True, cap0=True), rub, sh=(0.9, 1.0), tone=deep,
         hi=(0.4, 0.5), hi_tone=lit(rub, 0.8), gloss=(x - 3.0, by - 1.8, 3.0, 0.8))
    legs(False)
    for (kx, ky) in ((x - 7.0, by - 0.4), (x - 5.4, by + 1.4), (x + 2.6, by + 1.2)):
        knot(g, kx, ky)
    # the head: a round balloon, the snout a short sausage out in front, the ears two loops up and back
    hx, hy = x + 5.4, by - 4.6
    head = Turned(g, hx, hy + 2.0, {SIT: 8.0, HAPPY: -6.0}.get(f, 0.0))
    perk = 1.2 if f == HAPPY else 0.0
    for (ex, far) in ((hx - 2.6, True), (hx - 0.4, False)):
        loop = Poly(arc_pts(ex, hy - 4.8 - perk, 1.7, 3.2, 0, 360, 18)[:-1])
        part(head, loop, deep if far else rub, sh=(0.5, 0.5), tone=shade(deep) if far else deep, hi=None, lw=LW_IN if far else LW)
        Ell(ex + 0.2, hy - 4.6 - perk, 0.7, 1.7).draw(head, fill=shade(deep, 1.2) if far else deep)
    part(head, Ell(hx, hy, 5.2, 4.7), rub, sh=(1.0, 1.0), tone=deep, hi=(0.5, 0.5), hi_tone=lit(rub, 0.8),
         gloss=(hx - 2.0, hy - 2.2, 2.0, 1.2))
    sausage(head, (hx + 4.2, hy + 1.8), (hx + 7.2, hy + 1.6), 1.6)
    nose(head, hx + 8.4, hy + 1.2, 0.9, colour=p["knot"])
    knot(head, hx + 4.0, hy + 1.9, 0.6)
    eye(head, hx - 0.2, hy - 0.8, 1.8, f, iris=p["iris"])
    eye(head, hx + 2.9, hy - 1.0, 1.5, f, iris=p["iris"], far=True)
    blush(head, hx - 2.2, hy + 1.8, rx=1.2)
    if f == HAPPY:
        mouth_open(head, hx + 1.6, hy + 2.8, 1.1, 1.3)
    else:
        mouth_smile(head, hx + 1.6, hy + 3.0, 0.7)
    # its bow: the fair's red and white, at its neck
    bx_, by_ = x + 2.4, by - 2.6
    for sd in (-1, 1):
        wing = Poly([(bx_, by_), (bx_ + sd * 2.6, by_ - 1.6), (bx_ + sd * 2.8, by_ + 1.4)])
        part(g, wing, p["bow"], sh=(0.3, 0.3), hi=None, lw=LW_IN)
        g.line([(bx_ + sd * 1.0, by_ - 0.5), (bx_ + sd * 2.2, by_ + 0.8)], fill=p["bow2"], width=0.5)
    part(g, Ell(bx_, by_, 0.9, 0.9), p["bow"], sh=None, hi=None, lw=LW_IN)
    # a balloon's shine: a streak of white on its body and its head
    g.line([(x - 5.0, by - 2.0), (x - 2.0, by - 2.4)], fill=p["shine"] + (230,), width=0.6)
    head.line([(hx - 2.8, hy - 2.4), (hx - 1.6, hy - 3.2)], fill=p["shine"] + (230,), width=0.6)


@pet("pebble", size=1.12, stone=(172, 174, 188), deep=(124, 126, 150), lichen=(220, 184, 88), moss=(118, 180, 92),
     sprout=(56, 126, 80), iron=(108, 114, 132), cord=(156, 108, 68), iris=(238, 142, 52))
def pebble(d, f, p):
    """A chip off the Sleeping Giant's thumb that woke up: a round grey pebble that is all body and face, two stubby
    legs of stone and two little pebble arms, big eyes the orange of a forge, a blush, a tuft of grass on its top with a
    fir seedling in it, lichen on it here and there and a crack where it came off the thumb; a horseshoe of the town's
    iron hung round it on a cord, for luck. It waddles (the client rocks it): its legs step out and under as it goes,
    tucked as it sits, its arms up for joy."""
    st, deep = p["stone"], p["deep"]
    x, y = MID - 0.4, FOOT
    sit = f == SIT
    up = {HAPPY: 1.6}.get(f, 0.0)
    a = {STEP_A: 1.2, STEP_B: -1.2}.get(f, 0.0)
    g = Turned(d, x, y, {STEP_A: -4.0, STEP_B: 4.0, HAPPY: -3.0, SIT: 2.0}.get(f, 0.0))
    cy = y - (7.6 if sit else 9.2) - up         # the body's middle
    # its legs: the far one, then (after the body) the near one; tucked under it as it sits
    if not sit:
        leg(g, (x - 2.4, cy + 4.0), (x - 2.0 - a * 0.8, y - up), 1.7, deep, sole=shade(deep, 1.2))
    # its far arm, behind
    fa = {HAPPY: -5.0}.get(f, 0.0)
    part(g, Ell(x - 7.4, cy + 1.6 + fa * 0.6, 1.7, 1.5), deep, sh=(0.3, 0.3), hi=None, lw=LW_IN)
    # the body: one round pebble, a little wider than tall, glossy
    body = Ell(x, cy, 8.4, 7.8)
    part(g, body, st, sh=(1.3, 1.2), tone=deep, hi=(0.5, 0.5), hi_tone=lit(st, 0.8), gloss=(x - 3.2, cy - 4.0, 2.4, 1.4),
         patches=[(Ell(x - 4.6, cy + 2.6, 1.3, 0.9), p["lichen"]), (Ell(x + 5.6, cy - 4.4, 0.9, 0.7), p["lichen"]),
                  (Ell(x - 5.8, cy - 1.0, 0.7, 0.5), p["lichen"])])
    # the crack where it came off the thumb, on its upper left
    g.line([(x - 6.4, cy - 3.2), (x - 4.8, cy - 2.6), (x - 4.2, cy - 1.0)], fill=shade(deep, 1.4), width=0.4)
    # its tuft of grass on its top, a fir seedling standing in it
    tx, ty = x - 0.6, cy - 7.4
    fluff(g, [Ell(tx, ty, 2.4, 1.0), Ell(tx - 1.4, ty - 0.4, 1.2, 0.8), Ell(tx + 1.4, ty - 0.3, 1.1, 0.7)], p["moss"], sh=(0.3, 0.3),
          lw=LW_IN)
    stroke(g, [(tx + 0.2, ty - 0.4), (tx + 0.2, ty - 2.2)], 0.4, (110, 76, 52))
    for (k, (w, h)) in enumerate(((1.8, 1.4), (1.4, 1.2), (0.9, 1.0))):
        yy = ty - 1.4 - k * 1.0
        part(g, Poly([(tx + 0.2 - w, yy), (tx + 0.2 + w, yy), (tx + 0.2, yy - h * 1.4)]), p["sprout"], sh=(0.4, 0.0), hi=None,
             lw=LW_IN)
    # its face, three quarters to the right: big eyes, a blush, a small mouth
    eye(g, x + 2.2, cy - 1.0, 1.95, f, iris=p["iris"])
    eye(g, x + 6.0, cy - 1.2, 1.5, f, iris=p["iris"], far=True)
    blush(g, x + 0.2, cy + 2.2, rx=1.4)
    blush(g, x + 6.8, cy + 2.0, rx=0.8, ry=0.6)
    if f == HAPPY:
        mouth_open(g, x + 4.2, cy + 2.6, 1.1, 1.3)
    else:
        mouth_smile(g, x + 4.2, cy + 2.8, 0.75)
    # the horseshoe on its cord, hung round it under its face, ends up for luck
    stroke(g, bez((x - 2.4, cy + 3.4), (x + 2.2, cy + 6.4), (x + 6.8, cy + 3.6), 6), 0.45, p["cord"])
    hx, hy = x + 2.4, cy + 6.6
    shoe = arc_pts(hx, hy - 0.8, 1.8, 1.9, 0, 180, 8)
    stroke(g, shoe, 1.2, ink(p["iron"]))
    stroke(g, shoe, 0.7, lit(p["iron"], 0.6))
    for (nx, ny) in (shoe[1], shoe[-2]):
        Ell(nx, ny, 0.18, 0.18).draw(g, fill=lit(p["iron"], 1.4))
    # the near leg and the near arm, up for joy
    if not sit:
        leg(g, (x + 2.6, cy + 4.4), (x + 3.0 + a, y - up), 1.8, st, sole=deep)
    else:
        part(g, Ell(x + 3.4, cy + 6.6, 2.2, 1.4), st, sh=(0.3, 0.4), tone=deep, hi=None, lw=LW_IN)
    na = {HAPPY: -6.0, STEP_A: 0.6, STEP_B: -0.6}.get(f, 0.0)
    part(g, Ell(x + 7.8, cy + 4.0 + na * 0.7, 1.9, 1.7), st, sh=(0.4, 0.4), tone=deep, hi=(0.2, 0.2), lw=LW_IN)



@pet("seahorse", size=0.94, body=(255, 152, 98), deep=(222, 96, 86), belly=(255, 226, 172), fin=(156, 232, 226),
     fin_deep=(84, 176, 188), pearl=(248, 242, 240), shell=(255, 196, 206), iris=(56, 150, 204))
def seahorse(d, f, p):
    """A seahorse foal of the Reef that never noticed the sea went out and swims on through the air: coral orange with a
    pale ridged belly, a big round head with a long snout, its tail curled into a spiral under it, a little fin on its
    back like a fan of turquoise glass that flutters as it goes; big blue eyes, a blush, a string of the Reef's pearls
    round its neck and a scallop shell for a crown. It floats (the client lifts it): it bobs and leans into a step, its
    fin a blur, its tail curls tighter as it sits, and it throws its head back for joy."""
    col, deep = p["body"], p["deep"]
    x, y = MID - 0.6, FOOT
    up = {HAPPY: 1.4}.get(f, 0.0)
    sit = f == SIT
    tilt = {STEP_A: -6.0, STEP_B: 3.0, HAPPY: -8.0, SIT: 4.0}.get(f, 0.0)
    g = Turned(d, x, y - 12.0, tilt, dy=-up + (0.8 if sit else 0.0))
    # the tail, from under its belly down and curled into a spiral at its foot (tighter as it sits)
    cx, cy = x + (0.4 if sit else 1.2), y - 2.4
    curl = [(x - 1.2, y - 10.0), (x - 2.8, y - 6.4), (x - 2.4, y - 3.0)]
    r0 = 1.8 if sit else 2.2
    for k in range(10):
        a = math.radians(200.0 - k * 38.0)
        r = r0 * (1.0 - k / 13.0)
        curl.append((cx + r * math.cos(a), cy + r * 0.9 * math.sin(a)))
    widths = [2.3, 2.0, 1.6] + [max(0.35, 1.3 - k * 0.11) for k in range(10)]
    part(g, Limb(curl, widths), col, sh=(0.4, 0.5), tone=deep, hi=(0.25, 0.25), hi_tone=lit(col, 0.7), lw=LW_IN)
    # its fin on its back, a fan of glass: up as a step pushes, down as the next comes
    fa = {STEP_A: -18.0, STEP_B: 12.0, HAPPY: -24.0, SIT: 10.0}.get(f, 0.0)
    fx, fy = x - 3.8, y - 13.6
    fin = []
    for k in range(7):
        a = math.radians(150.0 + fa + k * 14.0)
        fin.append((fx + 4.2 * math.cos(a), fy + 4.2 * math.sin(a)))
    part(g, Poly([(fx + 0.6, fy - 1.6)] + fin + [(fx + 0.8, fy + 1.8)]), p["fin"], sh=(0.4, 0.4), tone=p["fin_deep"], hi=None,
         lw=LW_IN)
    for k in (1, 3, 5):
        g.line([(fx + 0.4, fy), fin[k]], fill=p["fin_deep"], width=0.35)
    # the body: a bean leaning forward, its belly pale and ridged
    body = Poly(bez((x - 1.0, y - 19.0), (x - 6.6, y - 15.0), (x - 2.2, y - 9.4), 8) +
                bez((x - 2.2, y - 9.4), (x + 4.8, y - 8.0), (x + 4.6, y - 14.2), 8)[1:] +
                bez((x + 4.6, y - 14.2), (x + 4.2, y - 18.6), (x + 1.4, y - 20.0), 6)[1:])
    belly = Poly(bez((x + 0.2, y - 17.8), (x + 5.8, y - 14.6), (x + 1.2, y - 9.2), 8) + [(x - 0.4, y - 10.2), (x + 1.6, y - 15.0)])
    part(g, body, col, patches=[(belly, p["belly"])], sh=(0.8, 0.7), tone=deep, hi=(0.4, 0.4), hi_tone=lit(col, 0.7),
         gloss=(x - 2.0, y - 16.0, 1.4, 1.0))
    for k in range(5):
        yy = y - 16.8 + k * 1.6
        g.line([(x + 1.0 + 0.2 * k, yy), (x + 3.6 - 0.3 * abs(k - 2), yy + 0.4)], fill=shade(p["belly"], 0.9), width=0.35)
    # the head, round, a long snout forward to a little mouth
    hx, hy = x + 1.4, y - 20.6
    snout = Limb([(hx + 3.2, hy + 1.2), (hx + 7.0, hy + 1.8), (hx + 8.2, hy + 1.8)], [1.5, 1.0, 1.05], cap=True, cap0=True)
    part(g, snout, col, sh=(0.2, 0.4), tone=deep, hi=(0.15, 0.2), hi_tone=lit(col, 0.7), lw=LW_IN)
    part(g, Ell(hx, hy, 4.8, 4.3), col, sh=(0.8, 0.7), tone=deep, hi=(0.4, 0.4), hi_tone=lit(col, 0.7), gloss=(hx - 1.6, hy - 1.8, 1.2, 0.8))
    if f == HAPPY:
        mouth_open(g, hx + 8.4, hy + 1.8, 0.6, 0.7, tongue=False)
    else:
        Ell(hx + 8.4, hy + 1.8, 0.35, 0.35).draw(g, fill=ink(col))
    # its crown: a scallop shell, a pink fan with ribs
    sx, sy = hx - 0.8, hy - 3.9
    shell = Poly(arc_pts(sx, sy, 2.2, 1.9, 180, 360, 10) + [(sx + 0.6, sy + 0.6), (sx - 0.6, sy + 0.6)])
    part(g, shell, p["shell"], sh=(0.3, 0.2), tone=shade(p["shell"], 0.6), hi=None, lw=LW_IN)
    for k in range(4):
        a = math.radians(205 + k * 43)
        g.line([(sx, sy + 0.3), (sx + 1.9 * math.cos(a), sy + 1.7 * math.sin(a))], fill=shade(p["shell"], 0.9), width=0.3)
    # big eye and a blush
    eye(g, hx + 1.4, hy - 0.2, 2.0, f, iris=p["iris"])
    blush(g, hx + 2.8, hy + 2.3, rx=1.3, ry=0.65)
    # the string of pearls round its neck
    for k in range(6):
        t = k / 5.0
        px_ = x - 1.4 + 5.2 * t
        py_ = y - 17.6 + 1.6 * math.sin(math.pi * t)
        part(g, Ell(px_, py_, 0.62, 0.62), p["pearl"], sh=(0.2, 0.2), tone=(210, 200, 222), hi=None, lw=0.3,
             gloss=(px_ - 0.2, py_ - 0.2, 0.2, 0.15))

# ---------------------------------------------------------------------------------------------------------------

def render(fn, f, pal):
    s = SCALE * SS
    img = Image.new("RGBA", (CELL * s, CELL * s), CLEAR)
    d = ScaledDraw(ImageDraw.Draw(img), s, img)
    k = pal.get("size", 1.0)
    fn(d if k == 1.0 else Turned(d, MID, FOOT, 0.0, sx=k, sy=k), f, pal)
    return add_contour(img.resize((CELL * SCALE, CELL * SCALE), Image.LANCZOS), scale=1)


def sheet(only=None):
    cell = CELL * SCALE
    img = Image.new("RGBA", (COLS * cell, len(PETS) * cell), CLEAR)
    index = {}
    for row, (key, fn, pal) in enumerate(PETS):
        assert key not in index, f"two pets called {key}"
        if only is None or key in only:
            for c in range(COLS):
                img.paste(render(fn, c, pal), (c * cell, row * cell))
        index[key] = dict(row=row)
    return img, index


# -- The gallery --------------------------------------------------------------------------------------------------

# A pet's cell is drawn PetScale (1.2) of its units on the game's canvas, a character's 64-unit frame at 48: so beside
# a character's frame of F pixels a pet's cell is F * 32 * 1.2 / 48 of them (PetPainter, Constants.PLAYER_DISPLAY_SIZE_PX)
PET_TO_FRAME = CELL * 1.2 / 48.0
# The game's grounds to judge them on: grass, snow and the Citadel's cobbles (tiles.png's columns)
GROUNDS = (("grass", 0), ("snow", 8), ("cobbles", 22))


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


def scale_strip(img, frame_px, poses=(STAND,), rows=None):
    """Every pet in `poses` beside a character, its frame `frame_px` across, on each of GROUNDS: a band a ground."""
    cell = CELL * SCALE
    wizard = Image.open(os.path.join(ROOT, "sprites", "wizard.png")).convert("RGBA").crop((0, 0, 128, 128))
    wz = wizard.resize((frame_px, frame_px), Image.LANCZOS)
    pc = int(round(frame_px * PET_TO_FRAME))
    step = int(pc * 0.78)
    rows = list(range(len(PETS))) if rows is None else rows
    w = frame_px + len(rows) * len(poses) * step + pc // 2
    h = int(frame_px * 1.05)
    bands = []
    for (name, tid) in GROUNDS:
        band = _ground(tid, w, h, frame_px / 96.0)
        foot = int(h - frame_px * 0.12)
        band.alpha_composite(wz, (0, int(foot - frame_px * 60 / 64.0)))
        i = 0
        for row in rows:
            for pose in poses:
                c = img.crop((pose * cell, row * cell, (pose + 1) * cell, (row + 1) * cell)).resize((pc, pc), Image.LANCZOS)
                px = frame_px + i * step - pc // 8
                py = int(foot - pc * FOOT / CELL)
                band.alpha_composite(c, (px, py))
                i += 1
        bands.append(band)
    out = Image.new("RGBA", (w, h * len(bands)), (0, 0, 0, 255))
    for k, b in enumerate(bands):
        out.paste(b, (0, k * h))
    return out


def gallery(out_dir, only=None):
    """Every pet's poses twice the size, each on a town's ground; and each pet at the game's own size beside a
    character (the Wizard's standing frame) on grass, snow and a town's cobbles: at a 1x screen's size
    (`pets_scale.png`, a character's frame 77 pixels as the game draws it at a zoom of 100%) and a HiDPI one's
    (`pets_scale_2x.png`)."""
    os.makedirs(out_dir, exist_ok=True)
    img, index = sheet(only)
    cell = CELL * SCALE
    k = 2
    grounds = ((128, 206, 80), (240, 244, 250), (250, 231, 176), (104, 134, 122), (66, 70, 92), (180, 160, 140), (40, 44, 58))
    rows = [i for i, (key, _, _) in enumerate(PETS) if only is None or key in only]
    out = Image.new("RGBA", (COLS * cell * k, len(rows) * cell * k), (0, 0, 0, 255))
    for j, i in enumerate(rows):
        key = PETS[i][0]
        band = Image.new("RGBA", (COLS * cell * k, cell * k), grounds[i % len(grounds)] + (255,))
        strip = img.crop((0, i * cell, COLS * cell, (i + 1) * cell)).resize((COLS * cell * k, cell * k), Image.LANCZOS)
        band.alpha_composite(strip)
        ImageDraw.Draw(band).text((6, 4), key, fill=(0, 0, 0, 255))
        out.paste(band, (0, j * cell * k))
    out.save(os.path.join(out_dir, "pets.png"))
    poses = (STAND,) if only is None else tuple(range(COLS))
    scale_strip(img, 77, poses, rows).save(os.path.join(out_dir, "pets_scale.png"))
    scale_strip(img, 154, poses, rows).save(os.path.join(out_dir, "pets_scale_2x.png"))
    print(f"{len(rows)} pets in {out_dir}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--gallery", help="write pictures of every pet here to look at, and nothing into sprites/")
    ap.add_argument("--only", help="with --gallery: just these pets (commas), for working on one")
    args = ap.parse_args()
    if args.gallery:
        gallery(args.gallery, set(args.only.split(",")) if args.only else None)
        return
    img, index = sheet()
    img.save(os.path.join(ROOT, "sprites", "pets.png"), optimize=True)
    with open(os.path.join(ROOT, "sprites", "pets.json"), "w") as f:
        json.dump({"cell": CELL, "scale": SCALE, "cols": COLS, "foot": FOOT, "poses": POSES, "pets": index}, f, indent=1)
        f.write("\n")
    print(f"sprites/pets.png: {img.width}x{img.height}, {len(index)} pets; sprites/pets.json")


if __name__ == "__main__":
    main()
