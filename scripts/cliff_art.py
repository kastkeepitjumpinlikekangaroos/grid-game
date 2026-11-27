#!/usr/bin/env python3
"""The cliffs' pieces: what a mass of rock (mountain, cliff, mesa, basalt, ice) or of built stone (a
wall, a crypt's) is drawn from.

A mass of blocks drawn a cube a cell is a slab with a staircase for an outline. A mass of rock is
drawn as one rounded solid instead, the way the ground's edges are (GroundEdges): its outline on the
ground runs where a bilinear blend of the cells' "rock here", one value at each cell's centre, is one
half, so a straight run of cells keeps its edge on the cells' own, a corner is rounded, and a
staircase, which is how a map draws a slope, becomes a curve. That solid, raised to the rock's
height, is cut into pieces a cell can draw by looking at its neighbours: a cell is four quarters,
one at each corner of its diamond, and what a quarter shows depends only on the three cells that
meet it at that corner (the two across its edges and the one across the corner).

  corner   N (back), E (right), S (front), W (left)       -> the frame's row
  case     0 convex    neither edge neighbour is rock: a rounded corner
           1 edge      the neighbour along x is rock, the one along y open: a straight edge
           2 edge      the other way round
           3 fillet    as 1, and the cell across the corner is rock too: the edge turns outward,
                       filling the open cell's corner; this quarter draws the half next to it
           4 fillet    as 2
           5 full      both edge neighbours are rock: all top                 -> the frame's column
  and a seventh column: the whole top of a cell with rock all round it, four variants.

Each piece is the part of the solid that stands over its quarter (and over its half of a fillet),
so the pieces of a mass tile it exactly, each inside its own cell's column: drawn far to near, a cell
at a time, they sort among the players as blocks always have. A piece runs on a little under the
pieces drawn after it (the ones below it on the screen), so no seam shows between two of them.

The look of each rock is a `Look` below: a flat cel top, a face in bands of strata lit from the upper
left (three flat tones as the face turns), a lip of whatever lies on top hanging over the face, and
the characters' ink round the silhouette and along the foot.

    python3 scripts/cliff_art.py /tmp/cliffs     # every piece of every look, and a mass of each
"""

import math
import os
import random
import sys

from PIL import Image, ImageChops, ImageDraw, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from functools import lru_cache  # noqa: E402

import sprite_base  # noqa: E402
from sprite_base import CLEAR, Ell, Poly, ScaledDraw, cel, stroke  # noqa: E402


# A face is a handful of flat tones asked for a pixel at a time: each is worked out once
@lru_cache(maxsize=None)
def shade(c, k=1.0):
    return sprite_base.shade(c, k)


@lru_cache(maxsize=None)
def lit(c, k=1.0):
    return sprite_base.lit(c, k)


@lru_cache(maxsize=None)
def ink(c):
    return sprite_base.ink(c)

CELL_W, CELL_H = 80, 112
HW, HH = 40, 20
CX, BASE_Y = 40, 92
SS = 3            # supersampling
PAD = 6           # cell pixels of room round a frame while it is drawn, for the ink's sake
UNDER = 3.0       # how far a piece runs on under the pieces drawn after it, in cell pixels
INK = 1.9         # the line round the silhouette, in cell pixels (a prop's, PROP_INK times 1.4)
FILLET_LAP = 0.06 # how far a fillet's half runs past the line it shares with the other half, in cells
TOP_GROW = 8.0    # a whole top is painted this far past its own edge: the game draws it as its diamond,
                  # and reads a little round each texel, further in the atlas's halvings

CORNERS = (("N", -1, -1), ("E", 1, -1), ("S", 1, 1), ("W", -1, 1))   # name, toward x, toward y
CASES = ((0, 0, 0), (1, 0, 0), (0, 1, 0), (1, 0, 1), (0, 1, 1), (1, 1, 0))  # x neighbour, y neighbour, diagonal
PIECE_COLUMNS = len(CASES) + 1   # and the whole tops


# ---------------------------------------------------------------------------
# The solid
# ---------------------------------------------------------------------------

def grid_for(sx, sy, case):
    """The nine cells round a piece's own, as it knows them: itself rock, the three that meet its
    corner as its case says, and the rest open, which is the least rock there can be: what a piece
    draws past its own quarter is then never more than is really there."""
    x, y, dg = case
    g = {(i, j): 0 for i in (-1, 0, 1) for j in (-1, 0, 1)}
    g[(0, 0)] = 1
    g[(sx, 0)] = x
    g[(0, sy)] = y
    g[(sx, sy)] = dg
    return g


def field(g, a, b):
    """The blend of the cells' rock at (a, b), in cells from the piece's own cell's centre."""
    a = max(-1.0, min(1.0, a))
    b = max(-1.0, min(1.0, b))
    i0 = -1 if a < 0 else 0
    j0 = -1 if b < 0 else 0
    s = a - i0
    t = b - j0
    return ((1 - t) * ((1 - s) * g[(i0, j0)] + s * g[(i0 + 1, j0)]) +
            t * ((1 - s) * g[(i0, j0 + 1)] + s * g[(i0 + 1, j0 + 1)]))


def gradient(g, a, b):
    """The field's slope on the screen at (a, b): which way is into the rock, in cell pixels."""
    e = 0.01
    fa = (field(g, a + e, b) - field(g, a - e, b)) / (2 * e)
    fb = (field(g, a, b + e) - field(g, a, b - e)) / (2 * e)
    # px = CX + (a - b) HW, py = BASE_Y + (a + b) HH
    return ((fa - fb) / (2.0 * HW), (fa + fb) / (2.0 * HH))


def world_of(px, py):
    """The ground point drawn at cell pixel (px, py), in cells from the cell's centre."""
    u = (px - CX) / float(HW)
    v = (py - BASE_Y) / float(HH)
    return ((u + v) / 2.0, (v - u) / 2.0)


def owner(sx, sy, case, a, b):
    """Whether ground point (a, b) is the piece's own: in its quarter, or in the half next to it of
    the open cell's quarter a fillet fills."""
    qa = a * sx
    qb = b * sy          # the quarter is 0..0.5 of each, toward the corner
    if 0.0 <= qa <= 0.5 and 0.0 <= qb <= 0.5:
        return True
    # a fillet's two halves each run a little past the line between them: the same rock drawn twice,
    # which leaves no seam whichever of the two is drawn first
    x, y, dg = case
    if x and dg and not y:       # the cell along y is open, and filled at this corner
        return 0.0 <= qa <= 0.5 and 0.5 < qb and qa + qb < 1.0 + FILLET_LAP
    if y and dg and not x:
        return 0.0 <= qb <= 0.5 and 0.5 < qa and qa + qb < 1.0 + FILLET_LAP
    return False


# ---------------------------------------------------------------------------
# Looks
# ---------------------------------------------------------------------------

class Look(object):
    """How one rock is painted. Heights and widths are in cell pixels (twice display units).

    A face is flat tones, as everything here is: the rock's own colour by which way the face is turned
    (three of them, so a rounded corner turns in facets), in bands of strata from its top to its
    foot, or piled of big round stones, each lit from the upper left, dark between them. What is across a face comes round with the cell (40 pixels), so a face runs on from one
    cell's pieces to the next's; what is up and down it is measured from its top."""
    name = "rock"
    height = 56                     # the top above the foot
    top = (200, 196, 190)           # the flat top
    top_rim = None                  # a lighter band along the top's front edge, or None
    rim_width = 3.0
    wall = (160, 150, 140)          # the face, lit side
    # bands of strata, from the top of the face down: (how far down it ends, 0..1, tone) where tone
    # mixes the face toward light (< 0) or shade (> 0)
    bands = ((0.34, 0.0), (0.62, 0.35), (0.84, 0.1), (1.0, 0.55))
    band_wave = 1.6                 # how far a band's edge wanders up and down
    band_lip = True                 # a lit line along the top of each band
    turn = (0.0, 0.85, 1.7)         # the shade of a face turned to the light, to the eye, away
    lip = None                      # what hangs over the face: a colour, or None
    lip_depth = 9.0
    lip_scallop = 5.0               # how much deeper the lip's lobes hang
    lip_lobes = 2                   # lobes to a cell's width
    lip_shadow = 3.0                # the shade the lip casts on the face under it
    lip_shadow_tone = 0.9
    foot_shade = 7.0                # the face darkens this far up from its foot
    grooves = 0                     # upright grooves to a cell's width (basalt's columns)
    column_steps = None             # the columns' heads at different heights: depths, one a column
    column_tones = None             # and each column's tone
    shine = False                   # streaks of shine across the face (ice)
    # a built wall's face: this many courses of dressed stone down it, so many stones to a cell's
    # width, each course half a stone along from the one above, mortar between them
    courses = 0
    course_stones = 2
    # stones in the face: (across a cell 0..40, how far down 0..1, rx, ry, tone). A few small ones set
    # in soil; or, with `piled`, the face is nothing but them, big and close, dark between
    stones = ()
    stone = (176, 168, 156)
    piled = False

    def top_colour(self):
        return self.top

    def face(self, facing):
        """The face's own colour by which way it is turned: 0 to the light, 1 to the eye, 2 away."""
        k = self.turn[facing]
        return shade(self.wall, k) if k else self.wall

    def band_at(self, depth, px):
        """Which band a point `depth` down the face is in, at cell pixel column px."""
        wave = math.sin(px * 2 * math.pi / 40.0) * self.band_wave + math.sin(px * 2 * math.pi / 20.0 + 1.3) * self.band_wave * 0.5
        frac = (depth + wave) / float(self.height)
        prev = 0.0
        for k, (end, tone) in enumerate(self.bands):
            if frac < end or k == len(self.bands) - 1:
                return k, (frac - prev) * self.height, tone
            prev = end
        return len(self.bands) - 1, 0.0, self.bands[-1][1]

    def lip_reach(self, px):
        """How far down the face the lip hangs at column px."""
        if self.lip is None:
            return 0.0
        lobe = abs(math.sin(px * math.pi * self.lip_lobes / 40.0))
        return self.lip_depth + self.lip_scallop * lobe

    def wall_colour(self, depth, t, px, facing):
        """The face `depth` below its top edge and t above its foot, at column px."""
        base = self.face(facing)
        x = px % 40.0
        if self.column_steps:
            n = len(self.column_steps)
            col = int(x / (40.0 / n)) % n
            head = self.column_steps[col]
            if depth < head:
                # the head of a column standing a little lower than its neighbours: the top shows
                return lit(self.top, 0.25 if facing == 0 else 0.0) if facing < 2 else shade(self.top, 0.5)
            if self.column_tones:
                k = self.column_tones[col]
                base = shade(base, k) if k > 0 else (lit(base, -k) if k < 0 else base)
            if depth - head < 2.2:
                return lit(base, 0.7)
        reach = self.lip_reach(px)
        if self.lip is not None and depth < reach:
            lipc = self.lip if facing == 0 else shade(self.lip, 0.55 if facing == 1 else 1.1)
            if reach - depth < 1.5:
                return ink(lipc)
            return lipc
        k, into, tone = self.band_at(depth, px)
        c = base
        if tone > 0:
            c = shade(c, tone)
        elif tone < 0:
            c = lit(c, -tone)
        if self.band_lip and k > 0 and into < 1.5:
            c = lit(c, 0.6)
        elif self.band_lip and k > 0 and into < 3.0:
            c = shade(c, 0.55)
        if self.courses:
            rh = self.height / float(self.courses)
            row = min(self.courses - 1, int(depth / rh))
            into_row = depth - row * rh
            sw = 40.0 / self.course_stones
            along = x + (sw * 0.5 if row % 2 else 0.0)
            gx = along % sw
            if into_row < 1.3 and row > 0 or gx < 1.3:
                c = shade(base, 1.5)                       # mortar
            else:
                k = (0.0, 0.28, -0.22, 0.12)[(row * 3 + int(along / sw)) % 4]
                c = shade(base, k) if k > 0 else (lit(base, -k) if k < 0 else base)
                if into_row < 2.8 and row > 0:
                    c = lit(c, 0.5)                        # each stone's top edge catches the light
        if self.piled:
            # what shows between the stones: the dark of the gaps
            c = shade(base, 1.9)
        for (sx_, sd, rx, ry, stone_tone) in self.stones:
            u = (((x - sx_ + 20.0) % 40.0) - 20.0) / rx
            v = (depth - sd * self.height) / ry
            rr = u * u + v * v
            if rr <= 1.0:
                st = base if self.piled else (self.stone if facing == 0 else shade(self.stone, 0.6 if facing == 1 else 1.2))
                if stone_tone > 0:
                    st = shade(st, stone_tone)
                elif stone_tone < 0:
                    st = lit(st, -stone_tone)
                if (u + 0.30) ** 2 + (v + 0.42) ** 2 < 0.26:
                    c = lit(st, 0.75)          # lit from the upper left
                elif (u + 0.22) ** 2 + (v + 0.28) ** 2 > 1.0:
                    c = shade(st, 0.9)         # and in shade round its lower right
                else:
                    c = st
                break
        if self.lip is not None and depth < reach + self.lip_shadow:
            c = shade(c, self.lip_shadow_tone)
        if self.grooves:
            gw = 40.0 / self.grooves
            gx = x % gw
            if gx < 1.4:
                c = shade(c, 1.1)
            elif gx < 3.0:
                c = lit(c, 0.4)
        if self.shine:
            d = (px + depth * 0.55) % 40.0
            if 6.0 < d < 10.5 or 13.0 < d < 14.6:
                c = lit(c, 1.0)
        if t < self.foot_shade:
            c = shade(c, 0.6)
        return c

    def tops(self, d, f, r):
        """What lies on a whole top, variant f: quiet, in its middle, as on any ground."""
        pass


def _iso(u, v, h=0.0):
    return (CX + (u - v) * HW, BASE_Y - h + (u + v - 1.0) * HH)


class MountainRock(Look):
    """A mountain's lower ground: slate, in thick beds broken into blocks, its top bare rock."""
    name = "mountain"
    height = 56
    top = (204, 206, 220)
    top_rim = (226, 228, 240)
    wall = (156, 154, 176)
    bands = ((1.0, 0.0),)
    band_lip = False
    piled = True
    stones = ((9.5, 0.33, 12.5, 14.0, 0.0), (30.5, 0.27, 9.0, 11.0, 0.3), (37.5, 0.56, 4.5, 5.5, 0.1),
              (25.0, 0.76, 13.0, 12.5, -0.12), (3.0, 0.84, 9.5, 9.5, 0.35), (13.5, 0.99, 5.0, 4.0, 0.15))
    lip = (204, 206, 220)
    lip_depth = 3.0
    lip_scallop = 1.5
    lip_shadow = 2.5

    def tops(self, d, f, r):
        c = self.top
        if f == 1:
            x, y = _iso(0.42, 0.5, self.height)
            stroke(d, [(x - 7, y - 1), (x - 1, y + 1.4), (x + 6, y - 0.4)], 1.1, shade(c, 0.8))
        elif f == 2:
            x, y = _iso(0.58, 0.44, self.height)
            cel(d, Ell(x, y, 4.6, 2.8), shade(c, 0.6), sh=(1.0, 1.0), hi=(0.8, 0.7), hi_tone=lit(c, 0.4), line=False)
        elif f == 3:
            x, y = _iso(0.5, 0.56, self.height)
            stroke(d, [(x - 5, y + 1), (x + 1, y - 1.2), (x + 7, y + 0.6)], 1.1, shade(c, 0.8))


class MountainSnow(Look):
    """A mountain's higher ground: the same slate under deep snow, which hangs over its edge in drifts."""
    name = "peak"
    height = 56
    top = (244, 248, 255)
    top_rim = None
    wall = (146, 146, 172)
    bands = ((1.0, 0.0),)
    band_lip = False
    piled = True
    stones = ((11.0, 0.46, 12.5, 13.0, 0.0), (32.0, 0.42, 9.0, 11.0, 0.3), (38.5, 0.70, 4.5, 5.5, 0.1),
              (25.5, 0.82, 12.5, 11.0, -0.12), (4.0, 0.88, 9.0, 8.5, 0.35))
    lip = (244, 248, 255)
    lip_depth = 11.0
    lip_scallop = 8.0
    lip_lobes = 2
    lip_shadow = 3.5
    lip_shadow_tone = 1.1

    def tops(self, d, f, r):
        if f in (1, 3):
            x, y = _iso(0.45 if f == 1 else 0.58, 0.5, self.height)
            Ell(x, y, 8.0, 2.6).draw(d, fill=(224, 234, 252))


class GrassCliff(Look):
    """MapleStory's platform: a meadow on top, a lip of it hanging over brown soil set with stones."""
    name = "cliff"
    height = 56
    top = (128, 206, 80)
    wall = (190, 130, 82)
    bands = ((0.40, 0.0), (0.68, 0.4), (1.0, 0.15))
    band_wave = 1.4
    lip = (106, 186, 70)
    lip_depth = 10.0
    lip_scallop = 6.0
    lip_lobes = 3
    lip_shadow = 3.5
    lip_shadow_tone = 1.2
    stones = ((9.0, 0.5, 4.2, 3.2, 0.0), (27.0, 0.72, 3.4, 2.6, 0.0), (33.0, 0.42, 2.6, 2.0, 0.0))

    def tops(self, d, f, r):
        dark = shade(self.top, 0.55)
        for (u, v) in (((0.3, 0.38), (0.66, 0.6)), ((0.6, 0.3), (0.36, 0.66)), ((0.5, 0.5),), ((0.28, 0.58), (0.7, 0.42)))[f]:
            x, y = _iso(u, v, self.height)
            Poly([(x - 3.2, y), (x - 2.5, y - 3.0), (x - 1.2, y - 0.9), (x - 0.2, y - 4.4), (x + 0.9, y - 0.9),
                  (x + 2.4, y - 3.4), (x + 3.2, y)]).draw(d, fill=dark)


class Mesa(Look):
    """Red rock standing out of the desert: a pale cap, and beds of strata in reds and ochres."""
    name = "mesa"
    height = 60
    top = (236, 176, 126)
    top_rim = (248, 202, 154)
    wall = (210, 124, 78)
    bands = ((0.15, -0.55), (0.31, 0.0), (0.50, -0.3), (0.66, 0.5), (0.85, 0.0), (1.0, 0.7))
    band_wave = 1.2
    lip = (236, 176, 126)
    lip_depth = 3.0
    lip_scallop = 1.5
    lip_shadow = 2.5

    def tops(self, d, f, r):
        c = self.top
        if f == 1:
            x, y = _iso(0.5, 0.48, self.height)
            stroke(d, [(x - 8, y), (x - 2, y + 1.5), (x + 2, y - 0.7), (x + 8, y + 0.9)], 1.1, shade(c, 0.7))
        elif f == 3:
            x, y = _iso(0.46, 0.54, self.height)
            cel(d, Ell(x, y, 3.8, 2.3), shade(c, 0.5), sh=(0.9, 0.9), line=False)


class Basalt(Look):
    """Volcanic rock in upright columns, their heads at different heights along the edge."""
    name = "basalt"
    height = 56
    top = (122, 114, 152)
    top_rim = (142, 134, 172)
    wall = (96, 90, 122)
    bands = ((0.55, 0.0), (1.0, 0.3))
    band_wave = 0.0
    band_lip = False
    turn = (0.0, 0.7, 1.4)
    grooves = 4
    column_steps = (0.0, 6.0, 2.0, 8.0)
    column_tones = (0.0, 0.3, -0.25, 0.15)
    foot_shade = 6.0

    def tops(self, d, f, r):
        c = self.top
        # the heads of the columns: hexagons in the middle of the top, a different few each variant
        for (u, v, k) in (((0.36, 0.4, 0), (0.64, 0.6, 1)), ((0.5, 0.5, 1),), ((0.4, 0.62, 1), (0.62, 0.36, 0)),
                          ((0.34, 0.5, 0), (0.66, 0.5, 1)))[f]:
            x, y = _iso(u, v, self.height)
            Poly([(x + 7.0 * math.cos(math.radians(a)), y + 3.5 * math.sin(math.radians(a)))
                  for a in range(0, 360, 60)]).draw(d, fill=lit(c, 0.35) if k else shade(c, 0.4))


class Ice(Look):
    """A shelf of glacier ice, snow settled on it."""
    name = "ice"
    height = 40
    top = (236, 246, 255)
    wall = (166, 222, 250)
    bands = ((0.5, 0.0), (1.0, 0.45))
    band_wave = 0.8
    band_lip = False
    turn = (0.0, 0.6, 1.3)
    lip = (240, 248, 255)
    lip_depth = 7.0
    lip_scallop = 5.0
    lip_lobes = 2
    lip_shadow = 2.0
    lip_shadow_tone = 0.6
    shine = True
    foot_shade = 4.0

    def tops(self, d, f, r):
        if f in (0, 2):
            x, y = _iso(0.5, 0.5, self.height)
            Ell(x + (3 if f else -3), y, 8.0, 2.6).draw(d, fill=(218, 234, 252))


class Masonry(Look):
    """A built wall of sandstone: courses of dressed blocks under a coping, a walk of pale slabs on top."""
    name = "wall"
    height = 50
    top = (230, 216, 188)
    top_rim = (244, 234, 210)
    wall = (204, 184, 152)
    bands = ((1.0, 0.0),)
    band_lip = False
    turn = (0.0, 0.6, 1.25)
    courses = 4
    course_stones = 2
    lip = (236, 222, 194)
    lip_depth = 4.0
    lip_scallop = 0.0
    lip_shadow = 3.0
    lip_shadow_tone = 1.0
    foot_shade = 5.0

    def tops(self, d, f, r):
        c = self.top
        if f in (1, 2):
            x, y = _iso(0.5, 0.5, self.height)
            stroke(d, [(x - 14, y + (3 if f == 1 else -3)), (x + 14, y + (-4 if f == 1 else 4))], 1.0, shade(c, 0.6))


class CryptStone(Look):
    """A mausoleum's wall: big blocks of dark stone, moss hanging over its edge."""
    name = "crypt"
    height = 60
    top = (150, 148, 178)
    top_rim = (170, 168, 196)
    wall = (128, 124, 156)
    bands = ((1.0, 0.0),)
    band_lip = False
    turn = (0.0, 0.7, 1.4)
    courses = 4
    course_stones = 2
    lip = (104, 150, 112)
    lip_depth = 6.0
    lip_scallop = 4.0
    lip_lobes = 4
    lip_shadow = 3.0
    lip_shadow_tone = 1.0
    foot_shade = 6.0

    def tops(self, d, f, r):
        c = self.top
        if f in (0, 3):
            x, y = _iso(0.5, 0.5, self.height)
            stroke(d, [(x - 13, y + (3 if f == 0 else -3)), (x + 13, y + (-3 if f == 0 else 3))], 1.0, shade(c, 0.6))
        elif f == 2:
            x, y = _iso(0.44, 0.56, self.height)
            Ell(x, y, 5.0, 2.2).draw(d, fill=(118, 156, 124))


LOOKS = (MountainRock(), MountainSnow(), GrassCliff(), Mesa(), Basalt(), Ice(), Masonry(), CryptStone())


# ---------------------------------------------------------------------------
# Drawing a piece
# ---------------------------------------------------------------------------

def _facing(nx, ny):
    """Which way a face is turned, from the screen direction out of the rock at its foot: 0 to the
    light (the left), 1 to the eye, 2 away from the light."""
    ln = math.hypot(nx, ny) or 1.0
    k = nx / ln
    return 0 if k < -0.22 else (2 if k > 0.22 else 1)


def render_solid(look, inside, owned, facing, window, foot_ink_only=False):
    """A solid of the look's rock as an RGBA cell and the mask of what of it is `owned`.

    `inside(a, b)` says whether ground point (a, b) is under the rock, `owned(a, b)` whether what
    stands over it is this picture's to draw, `facing(a, b)` which way the face over a point of its
    foot is turned; `window` is the cell pixels worth working out (x0, y0, x1, y1). Every pixel the
    solid covers there is painted, owned or not, so the colour at a cut is the rock's own; the mask
    is hard along a cut (the next piece carries on from it) and the picture's own soft edge is the
    solid's silhouette."""
    H = look.height * SS
    w = (CELL_W + 2 * PAD) * SS
    h = (CELL_H + 2 * PAD) * SS
    under = int(round(UNDER * SS))
    rgba = Image.new("RGBA", (w, h), CLEAR)
    cover = Image.new("L", (w, h), 0)
    mine = Image.new("L", (w, h), 0)
    px_out = rgba.load()
    cv = cover.load()
    mn = mine.load()
    x0 = max(0, int((window[0] + PAD) * SS))
    x1 = min(w, int(math.ceil((window[2] + PAD) * SS)))
    y0 = max(0, int((window[1] + PAD) * SS))
    y1 = min(h, int(math.ceil((window[3] + PAD) * SS)))
    span = (y1 - y0) + H + under + 2
    top_c = look.top_colour()
    rim_px = int(look.rim_width * SS) + 1
    for xi in range(x0, x1):
        px = (xi + 0.5) / SS - PAD
        # the column of ground points under this column of pixels: in the rock, and the piece's own
        ins = [False] * span
        own = [False] * span
        for k in range(span):
            py = (y0 + k + 0.5) / SS - PAD
            a, b = world_of(px, py)
            if inside(a, b):
                ins[k] = True
                own[k] = owned(a, b)
        # a piece runs on under the pieces drawn after it: its own ground, and a little below it
        run = 0
        for k in range(span):
            if own[k]:
                run = under
            elif run > 0:
                own[k] = True
                run -= 1
        # the lowest rock at or above each point (what a pixel sees is the lowest within the height)
        prev = [-1] * span
        last = -1
        for k in range(span):
            if ins[k]:
                last = k
            prev[k] = last
        face = None
        face_at = -1
        for k in range(y1 - y0):
            foot = prev[k + H]
            if foot < k:
                continue
            yi = y0 + k
            cv[xi, yi] = 255
            if own[foot]:
                mn[xi, yi] = 255
            if foot == k + H:
                # the top: lighter along its front edge
                c = top_c
                if look.top_rim is not None:
                    e = foot
                    lim = min(span - 1, foot + rim_px)
                    while e < lim and ins[e + 1]:
                        e += 1
                    if e < lim:
                        c = look.top_rim
            else:
                if foot != face_at:
                    fy = (y0 + foot + 0.5) / SS - PAD
                    a, b = world_of(px, fy)
                    face = facing(a, b)
                    face_at = foot
                t = (foot - k) / float(SS)
                c = look.wall_colour(look.height - t, t, px, face)
            px_out[xi, yi] = (c[0], c[1], c[2], 255)
    # the line round the silhouette: what is covered, less what is covered well inside it
    k = int(round(INK * SS))
    if foot_ink_only:
        inner = ImageChops.offset(cover, 0, -k)
        ImageDraw.Draw(inner).rectangle((0, h - k, w, h), fill=0)
    else:
        inner = cover.filter(ImageFilter.MinFilter(2 * k + 1))
    line = ImageChops.subtract(cover, inner)
    ink_c = ink(shade(look.wall, 1.2))
    rgba.paste(Image.new("RGBA", (w, h), ink_c + (255,)), (0, 0), line)
    # colour and the silhouette's soft edge, resampled with the colour weighted by its cover
    size = (CELL_W + 2 * PAD, CELL_H + 2 * PAD)
    small = rgba.convert("RGBa").resize(size, Image.LANCZOS).convert("RGBA")
    # what is this picture's own, hard: a pixel most of whose rock is its own. So a cut between two
    # pieces is a hard edge on the pieces' own line (the piece drawn first runs on under it), and a
    # pixel on the silhouette, part rock and all of that the piece's, keeps the silhouette's soft edge
    mine_s = mine.resize(size, Image.BOX)
    cover_s = cover.resize(size, Image.BOX)
    own_small = Image.new("L", size, 0)
    mp, cp, op = mine_s.load(), cover_s.load(), own_small.load()
    for y in range(size[1]):
        for x in range(size[0]):
            m = mp[x, y]
            if m and 2 * m >= cp[x, y]:
                op[x, y] = 255
    box = (PAD, PAD, PAD + CELL_W, PAD + CELL_H)
    return small.crop(box), own_small.crop(box)


def _quarter_window(sx, sy, case, height):
    """The cell pixels a piece can show in: over its quarter and its half of a fillet, with room
    round them for the line."""
    pts = [(0.0, 0.0), (0.5 * sx, 0.0), (0.0, 0.5 * sy), (0.5 * sx, 0.5 * sy)]
    x, y, dg = case
    if x and dg and not y:
        pts.append((0.0, 1.0 * sy))
    if y and dg and not x:
        pts.append((1.0 * sx, 0.0))
    xs = [CX + (a - b) * HW for (a, b) in pts]
    ys = [BASE_Y + (a + b) * HH for (a, b) in pts]
    m = UNDER * 2 + INK + 3
    return (min(xs) - m, min(ys) - height - m, max(xs) + m, max(ys) + m)


def render_piece(look, sx, sy, case):
    """One piece as an RGBA cell: the solid over its quarter (and its half of a fillet)."""
    g = grid_for(sx, sy, case)

    def facing(a, b):
        gx, gy = gradient(g, a, b)
        return _facing(-gx, -gy)
    img, own = render_solid(look, lambda a, b: field(g, a, b) >= 0.5, lambda a, b: owner(sx, sy, case, a, b),
                            facing, _quarter_window(sx, sy, case, look.height))
    img.putalpha(ImageChops.multiply(img.getchannel("A"), own))
    return img


def render_block(look):
    """The rock as one cell of it alone and square, as any block is drawn: what the map editor and the
    menus' map pictures stand in a cell, which meets its neighbours as blocks do (its faces whole, a
    line only along its foot). The caller cuts it to a block's own outline."""
    e = 0.535   # a pixel and a half past the cell's own edge: the outline it is cut to has rock all along it
    img, _ = render_solid(look, lambda a, b: abs(a) <= e and abs(b) <= e, lambda a, b: True,
                          lambda a, b: 0 if b >= a else 2, (-PAD, -PAD, CELL_W + PAD, CELL_H + PAD),
                          foot_ink_only=True)
    return img


def render_top(look, f):
    """The whole top of a cell with rock all round it: the flat top, well past its own edge (the
    game draws it as its diamond, a little further toward the eye), and what lies on it."""
    s = 4
    img = Image.new("RGBA", (CELL_W * s, CELL_H * s), look.top_colour() + (255,))
    d = ScaledDraw(ImageDraw.Draw(img), s, img)
    h = look.height
    gr = TOP_GROW
    look.tops(d, f, random.Random(look.height * 131 + f))
    out = img.resize((CELL_W, CELL_H), Image.LANCZOS)
    # hard, as the ground's diamonds are: every texel the game can read is the top's own colour
    m = Image.new("L", (CELL_W * s, CELL_H * s), 0)
    ImageDraw.Draw(m).polygon([(v * s) for pt in ((CX, BASE_Y - h - HH - gr), (CX + HW + 2 * gr, BASE_Y - h),
                                                   (CX, BASE_Y - h + HH + gr), (CX - HW - 2 * gr, BASE_Y - h))
                               for v in pt], fill=255)
    out.putalpha(m.resize((CELL_W, CELL_H), Image.BOX).point(lambda v: 255 if v >= 128 else 0))
    return out


def render_look(look):
    """A look's seven columns of four frames: the pieces by case and corner, then the whole tops."""
    sheet = Image.new("RGBA", (PIECE_COLUMNS * CELL_W, 4 * CELL_H), CLEAR)
    for c, case in enumerate(CASES):
        for r, (_, sx, sy) in enumerate(CORNERS):
            sheet.paste(render_piece(look, sx, sy, case), (c * CELL_W, r * CELL_H))
    for f in range(4):
        sheet.paste(render_top(look, f), (len(CASES) * CELL_W, f * CELL_H))
    return sheet


def _render_look_at(i):
    return render_look(LOOKS[i])


def render_looks():
    """Every look's sheet, in LOOKS' order, a process each."""
    import multiprocessing
    with multiprocessing.Pool(min(len(LOOKS), os.cpu_count() or 2)) as pool:
        return pool.map(_render_look_at, range(len(LOOKS)))


# ---------------------------------------------------------------------------
# Putting a mass together (as the game does: Cliffs in common/model, CliffPainter in the client)
# ---------------------------------------------------------------------------

def case_of(x, y, dg):
    if not x and not y:
        return 0
    if x and y:
        return 5
    if x:
        return 3 if dg else 1
    return 4 if dg else 2


def draw_mass(canvas, sheet, mask, ox, oy, lift=0):
    """Draw the cells of `mask` (a set of (x, y)) from a look's sheet onto canvas, far to near, the
    centre of cell (0, 0)'s diamond at (ox, oy), `lift` cell pixels above the ground."""
    cells = sorted(mask, key=lambda c: (c[0] + c[1], c[0]))
    for (x, y) in cells:
        px = ox + (x - y) * HW - CX
        py = oy + (x + y) * HH - BASE_Y - lift
        around = [(x + i, y + j) in mask for j in (-1, 0, 1) for i in (-1, 0, 1)]
        if all(around):
            f = scattered(x, y)
            tile = sheet.crop((len(CASES) * CELL_W, f * CELL_H, (len(CASES) + 1) * CELL_W, (f + 1) * CELL_H))
            canvas.alpha_composite(tile, (px, py))
            continue
        for r in (0, 3, 1, 2):   # the back corner, the two sides, the front
            _, sx, sy = CORNERS[r]
            c = case_of((x + sx, y) in mask, (x, y + sy) in mask, (x + sx, y + sy) in mask)
            tile = sheet.crop((c * CELL_W, r * CELL_H, (c + 1) * CELL_W, (r + 1) * CELL_H))
            canvas.alpha_composite(tile, (px, py))


# Each rock's looks, level by level, by tile id (Cliffs.looksById in common/model)
TILE_LOOKS = {11: (0, 1, 1), 29: (2, 2), 53: (3, 3), 32: (4, 4), 41: (5, 5), 4: (6,), 48: (7,)}
# How much darker each level below a rock's highest is drawn (Cliffs.light)
LEVEL_SHADE = 0.075


def scattered(x, y):
    """Tile.scattered: a variant that doesn't repeat along a row or a column (Int arithmetic)."""
    h = ((x * 73856093) ^ (y * 19349663)) & 0xFFFFFFFF
    h ^= h >> 13
    h = (h * 0x5bd1e995) & 0xFFFFFFFF
    h ^= h >> 15
    return (h & 0x7FFFFFFF) % 4


def grid_levels(grid):
    """Every cell of rock's level in a grid of tile ids ([row][col]), simply: a level begins two
    cells in from the edge of the one below (the game's wanders: Cliffs.levels)."""
    h, w = len(grid), len(grid[0])
    lv = {}
    for tid, looks in TILE_LOOKS.items():
        mask = {(x, y) for y in range(h) for x in range(w) if grid[y][x] == tid}
        level = 1
        while mask and level <= len(looks):
            for c in mask:
                lv[c] = level
            mask = _erode(mask, 2)
            level += 1
    return lv


def draw_rock(img, atlas, first_column, grid, lv, x, y, sx, sy):
    """Cell (x, y) of a grid's rock onto img as the game draws it (CliffPainter), the middle of its
    diamond at (sx, sy): each level that shows, its whole top or its four pieces. `atlas` is the tile
    atlas, whose columns from `first_column` on are the looks' pieces."""
    tid = grid[y][x]
    looks = TILE_LOOKS[tid]

    def has(cx, cy, level):
        return lv.get((cx, cy), 0) >= level and grid[cy][cx] == tid

    def inside(level):
        return all(has(x + i, y + j, level) for j in (-1, 0, 1) for i in (-1, 0, 1))

    def put(column, frame, lift, level):
        tile = atlas.crop((column * CELL_W, frame * CELL_H, (column + 1) * CELL_W, (frame + 1) * CELL_H))
        k = 1.0 - LEVEL_SHADE * (len(looks) - level)
        if k < 1.0:
            r, g, b, a = tile.split()
            tile = Image.merge("RGBA", (r.point(lambda v: int(v * k)), g.point(lambda v: int(v * k)),
                                        b.point(lambda v: int(v * k)), a))
        img.alpha_composite(tile, (int(sx - CX), int(sy - BASE_Y - lift)))

    top = lv[(x, y)]
    lift = 0
    for level in range(1, top + 1):
        look = looks[level - 1]
        column = first_column + look * PIECE_COLUMNS
        if level == top or not inside(level + 1):
            if inside(level):
                put(column + len(CASES), scattered(x, y), lift, level)
            else:
                for r in (0, 3, 1, 2):
                    _, cx_, cy_ = CORNERS[r]
                    put(column + case_of(has(x + cx_, y, level), has(x, y + cy_, level), has(x + cx_, y + cy_, level)),
                        r, lift, level)
        lift += LOOKS[look].height


def _blob(seed, n=17):
    """A mass shaped the way the maps' are: a noisy blob with a bay and a spur."""
    r = random.Random(seed)
    cells = set()
    cx = cy = n // 2
    for y in range(n):
        for x in range(n):
            ang = math.atan2(y - cy, x - cx)
            rad = n * 0.34 + math.sin(ang * 3 + seed) * 1.6 + math.sin(ang * 5 + seed * 2.0) * 1.0 + r.uniform(-0.5, 0.5)
            if math.hypot(x - cx, y - cy) <= rad:
                cells.add((x, y))
    for k in range(5):
        cells.add((cx + n // 3 + k - 1, cy - n // 3 + 1))
        cells.add((1 + k, n - 3))
    cells.add((1, 1))
    cells.add((3, 2))
    cells.add((4, 3))
    return cells


def _erode(mask, steps):
    m = set(mask)
    for _ in range(steps):
        m = {c for c in m if all((c[0] + i, c[1] + j) in m for i in (-1, 0, 1) for j in (-1, 0, 1))}
    return m


def preview(out_dir):
    os.makedirs(out_dir, exist_ok=True)
    sheets = render_looks()
    strip = Image.new("RGBA", (PIECE_COLUMNS * CELL_W * len(LOOKS), 4 * CELL_H), (92, 98, 116, 255))
    for i, s in enumerate(sheets):
        strip.alpha_composite(s, (i * PIECE_COLUMNS * CELL_W, 0))
    strip.save(os.path.join(out_dir, "pieces.png"))
    grounds = {"mountain": (128, 206, 80), "peak": (242, 247, 255), "cliff": (128, 206, 80), "mesa": (238, 196, 120),
               "basalt": (150, 112, 108), "ice": (242, 247, 255), "wall": (250, 231, 176), "crypt": (104, 134, 122)}
    n = 17
    tile_w = n * 2 * HW + 80
    tile_h = n * 2 * HH + 200
    page = Image.new("RGBA", (tile_w * 3, tile_h * ((len(LOOKS) + 2) // 3)), (40, 44, 60, 255))
    for i, lk in enumerate(LOOKS):
        scene = Image.new("RGBA", (tile_w, tile_h), grounds[lk.name] + (255,))
        mask = _blob(i + 1, n)
        ox = tile_w // 2
        oy = 150
        draw_mass(scene, sheets[i], mask, ox, oy)
        if lk.name not in ("wall", "crypt"):
            upper = _erode(mask, 2)
            up_sheet = sheets[1] if lk.name == "mountain" else sheets[i]
            draw_mass(scene, up_sheet, upper, ox, oy, lift=lk.height)
        page.alpha_composite(scene, ((i % 3) * tile_w, (i // 3) * tile_h))
    page.save(os.path.join(out_dir, "masses.png"))
    print("wrote", os.path.join(out_dir, "pieces.png"), "and masses.png")


if __name__ == "__main__":
    preview(sys.argv[1] if len(sys.argv) > 1 else "/tmp/cliffs")
