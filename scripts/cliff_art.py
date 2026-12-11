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
from sprite_base import CLEAR, Ell, Poly, ScaledDraw, cel, mix, stroke  # noqa: E402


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
        """What lies on a whole top, variant f: quiet, in its middle, as on any ground, and drawn as on
        the ground (at height 0: `render_top` raises it to the top)."""
        pass

    # a top laid in a pattern by where on the cell a point is (a wall's walk of slabs), which a piece's
    # top and a whole top both follow, so they meet as one: top_at(a, b), a and b from the cell's middle
    has_top = False

    def top_at(self, a, b):
        return None


def _iso(u, v, h=0.0):
    return (CX + (u - v) * HW, BASE_Y - h + (u + v - 1.0) * HH)


def tint(c, k):
    """A colour a step toward shade (k > 0) or light (k < 0)."""
    return shade(c, k) if k > 0 else (lit(c, -k) if k < 0 else c)


def _kit():
    """generate_tiles' ground kit (spots, lays, stones, cracks, clumps of grass), which a whole top is
    dressed with as a ground is: imported when first wanted, since generate_tiles imports this module."""
    import generate_tiles
    return generate_tiles


class Facets(object):
    """Chunks of rock across a face, cut where a few seeds' cells meet (a Voronoi), so each is a
    flat-sided chunk. x is across the face, coming round every 40 pixels with the cell; y is how far
    down it. `ky` under 1 makes the chunks taller than they are wide, as slabs of a crag are.

    `at` says which chunk a point is in, how far it is inside it from the nearest of its edges and
    which way that edge lies (a unit vector toward the chunk across it), and where it is from the
    chunk's seed."""

    def __init__(self, seeds, ky=1.0):
        self.ky = ky
        self.pts = [(k, x + o, y * ky) for k, (x, y) in enumerate(seeds) for o in (-40.0, 0.0, 40.0)]

    def at(self, x, y):
        x %= 40.0
        yy = y * self.ky
        best, bd = None, 1e18
        for p in self.pts:
            d = (p[1] - x) ** 2 + (p[2] - yy) ** 2
            if d < bd:
                best, bd = p, d
        e, nx, ny = 1e9, 0.0, 0.0
        for p in self.pts:
            if p is best:
                continue
            dx, dy = p[1] - best[1], p[2] - best[2]
            ln = math.hypot(dx, dy)
            ee = ((p[1] - x) ** 2 + (p[2] - yy) ** 2 - bd) / (2.0 * ln)
            if ee < e:
                e, nx, ny = ee, dx / ln, dy / ln
        return best[0], e, nx, ny, x - best[1], y - best[2] / self.ky


def _near_path(x, y, pts, w):
    """Whether (x, y) is within w of the polyline `pts` (x coming round every 40 pixels)."""
    for o in (-40.0, 0.0, 40.0):
        for (ax, ay), (bx, by) in zip(pts, pts[1:]):
            ax, bx = ax + o, bx + o
            dx, dy = bx - ax, by - ay
            ln2 = dx * dx + dy * dy
            t = max(0.0, min(1.0, ((x - ax) * dx + (y - ay) * dy) / ln2))
            if (x - ax - t * dx) ** 2 + (y - ay - t * dy) ** 2 <= w * w:
                return True
    return False


def _stone_in(c, st, u, v, rr):
    """A stone set in a face, u and v across and down it in its own radii: lit round its upper left,
    in shade round its lower right, a dark rim round it."""
    if rr > 0.8:
        return shade(st, 1.0)
    if (u + 0.32) ** 2 + (v + 0.4) ** 2 < 0.24:
        return lit(st, 0.75)
    if (u + 0.2) ** 2 + (v + 0.26) ** 2 > 0.9:
        return shade(st, 0.7)
    return st


class Masoned(object):
    """Courses of dressed stone down a face: `rows` the depths a course lies between, `cuts` where each
    course's stones are cut (across the cell's 40 pixels, coming round with it). Each stone a tone of
    its own, its top edge and its left lit, its foot and its right in shade, mortar between."""

    def __init__(self, rows, cuts, tones, mortar=1.2, bevel=1.7, joint=1.1):
        self.rows, self.cuts, self.tones = rows, cuts, tones
        self.mortar, self.bevel, self.joint = mortar, bevel, joint

    def at(self, base, depth, x):
        """The colour at a point of the face, and (row, stone, how far across it 0..1, down it 0..1), or
        None and None above the first course."""
        rows = self.rows
        if depth < rows[0]:
            return None, None
        j = len(rows) - 2
        for i in range(len(rows) - 1):
            if depth < rows[i + 1]:
                j = i
                break
        b0, b1 = rows[j], rows[j + 1]
        cuts = self.cuts[j % len(self.cuts)]
        x %= 40.0
        k = 0
        while k < len(cuts) and x >= cuts[k]:
            k += 1
        a0 = cuts[k - 1] if k > 0 else cuts[-1] - 40.0
        a1 = cuts[k] if k < len(cuts) else cuts[0] + 40.0
        stone = (j * 7 + (k % len(cuts)) * 3) % len(self.tones)
        c = tint(base, self.tones[stone])
        fy, fx = depth - b0, x - a0
        gy, gx = b1 - depth, a1 - x
        jw = self.joint / 2.0
        if (fy < jw and j > 0) or gy < jw or fx < jw or gx < jw:
            return shade(base, self.mortar), (j, k, 0.0, 0.0)
        info = (j, k % len(cuts), fx / (a1 - a0), fy / (b1 - b0))
        if fy < jw + self.bevel:
            return lit(c, 0.55), info
        if gy < jw + self.bevel * 0.8:
            return shade(c, 0.5), info
        if fx < jw + self.bevel * 0.6:
            return lit(c, 0.3), info
        if gx < jw + self.bevel * 0.6:
            return shade(c, 0.3), info
        return c, info


class FacetedRock(Look):
    """Rock whose face is big flat-sided slabs, as the natural props' rocks are (scripts/CLAUDE.md, *A
    natural prop has volume*): each slab's top a lit ledge, its left edge lit, its underside and right
    edge in shade, its right plane turned from the light a step darker than its left, a dark crack
    between two. Two slabs a cell and a break across each: small chunks were a paving in a mass."""
    seeds = ()
    ky = 1.0
    chunk_tones = (0.0,)
    crack = 1.25
    crack_tone = 2.3
    ledge = 3.8
    ledge_tone = 0.95
    side_lit = 2.0
    under = 2.6
    side_shade = 1.8
    ridge = 0.55
    ridge_slope = 0.15
    low = 0.2           # the lower part of the face a step darker, away from the sky

    def __init__(self):
        self._facets = Facets(self.seeds, self.ky)

    def chunk(self, base, depth, px):
        """The face's colour from its slabs alone, and what part of a slab the point is."""
        k, e, nx, ny, dx, dy = self._facets.at(px, depth)
        c = tint(base, self.chunk_tones[k % len(self.chunk_tones)])
        if e < self.crack:
            return shade(base, self.crack_tone), "crack"
        if ny < -0.55 and e < self.ledge:
            return lit(c, self.ledge_tone), "ledge"
        if nx < -0.6 and e < self.side_lit:
            return lit(c, 0.3), "lit"
        if ny > 0.55 and e < self.under:
            return shade(c, 0.6), "under"
        if nx > 0.6 and e < self.side_shade:
            return shade(c, 0.45), "side"
        if dx > dy * self.ridge_slope + 1.5:
            return shade(c, self.ridge), "plane"
        return c, "body"

    def lip_colour(self, depth, reach, facing):
        lipc = self.lip if facing == 0 else shade(self.lip, 0.55 if facing == 1 else 1.1)
        if reach - depth < 1.5:
            return ink(lipc)
        return lipc

    def wall_colour(self, depth, t, px, facing):
        base = self.face(facing)
        reach = self.lip_reach(px)
        if self.lip is not None and depth < reach:
            return self.lip_colour(depth, reach, facing)
        c, _ = self.chunk(base, depth, px)
        if self.lip is not None and depth < reach + self.lip_shadow:
            c = shade(c, self.lip_shadow_tone)
        if t < self.foot_shade:
            c = shade(c, 0.6)
        elif t < self.height * 0.36:
            c = shade(c, self.low)
        return c


class MountainRock(FacetedRock):
    """A mountain's lower ground: grey slate standing in slabs, a break across each, its top bare rock
    with a stone or a crack lying on it."""
    name = "mountain"
    height = 56
    top = (204, 206, 220)
    top_rim = (226, 228, 240)
    wall = (156, 154, 176)
    # two slabs a cell, each broken across at a different height
    seeds = ((9, 20), (12, 52), (29, 32), (31, 2), (10, -30), (30, -36), (10, 92), (30, 86))
    ky = 0.55
    chunk_tones = (0.0, 0.24, -0.14, 0.14, 0.0, 0.0, 0.0, 0.0)
    top_rim = (232, 234, 244)
    rim_width = 4.0
    lip = (204, 206, 220)
    lip_depth = 3.0
    lip_scallop = 1.5
    lip_shadow = 2.5

    def tops(self, d, f, r):
        gt = _kit()
        c = self.top
        # a cell in four has something on it, somewhere else in each: one on every cell was a lattice
        gt._lays(d, r, c, 1, 1, lit_k=0.45, deep_k=0.36, size=1.2)
        taken = []
        if f == 1:
            for (x, y) in gt.spots(r, 1, 10.0, 3.0, 3.0, gap=12.0, lim=0.74, taken=taken):
                gt._crackline(d, r, x, y, 19.0, shade(c, 0.8), lit(c, 0.55), 1.0)


class MountainSnow(MountainRock):
    """A mountain's higher ground: the same slate under deep snow, which hangs over its edge in drifts."""
    name = "peak"
    height = 56
    top = (244, 248, 255)
    top_rim = None
    wall = (146, 146, 172)
    seeds = ((9, 26), (12, 56), (29, 36), (31, 8), (10, -24), (30, -30), (10, 96), (30, 90))
    lip = (244, 248, 255)
    lip_depth = 11.0
    lip_scallop = 8.0
    lip_lobes = 2
    lip_shadow = 3.5
    lip_shadow_tone = 1.1

    def lip_colour(self, depth, reach, facing):
        lipc = self.lip if facing == 0 else shade(self.lip, 0.35 if facing == 1 else 0.75)
        if reach - depth < 1.5:
            return ink(shade(self.lip, 0.8))
        if reach - depth < 4.0:
            return mix(lipc, (196, 214, 246), 0.6)        # the drift's underside, in blue shade
        return lipc

    def tops(self, d, f, r):
        gt = _kit()
        c = self.top
        gt._lays(d, r, c, 0, 1, deep_k=0.22)
        lee, core = (224, 234, 251), (212, 225, 249)
        taken = []
        for (x, y) in gt.spots(r, (1, 1, 2, 0)[f], 8.0, 2.4, 2.6, gap=13.0, lim=0.82, taken=taken):
            k = r.uniform(0.9, 1.15)
            w = 7.4 * k
            Poly(sprite_base.arc_pts(x, y, w, 2.8 * k, 0, 180, 12) +
                 sprite_base.arc_pts(x, y + 0.3 * k, w, 1.1 * k, 180, 0, 12)).draw(d, fill=lee)
            Poly(sprite_base.arc_pts(x + 1.2 * k, y + 0.5 * k, w * 0.62, 1.9 * k, 10, 170, 10) +
                 sprite_base.arc_pts(x + 1.2 * k, y + 0.7 * k, w * 0.62, 0.7 * k, 170, 10, 10)).draw(d, fill=core)
        if f == 3:     # a stone of the slate under it poking through
            for (x, y) in gt.spots(r, 1, 4.0, 3.0, 2.0, gap=12.0, lim=0.78, taken=taken):
                gt._stone_lying(d, x, y, 3.4, 2.1, mix(self.wall, c, 0.2))
                Ell(x - 0.8, y - 1.2, 2.4, 0.9).draw(d, fill=c)


class GrassCliff(Look):
    """MapleStory's platform: a meadow on top, its turf hanging over the edge in big round lobes (lit
    along their crowns, in shade where they turn under, inked round their feet), brown soil in beds
    under it set with a few stones, a root or two hanging out of it."""
    name = "cliff"
    height = 56
    top = (128, 206, 80)
    wall = (190, 130, 82)
    bands = ((0.4, 0.0), (0.66, 0.34), (0.86, 0.12), (1.0, 0.52))
    band_wave = 1.6
    lip = (106, 186, 70)
    lip_depth = 8.0
    lip_scallop = 10.0
    lip_shadow = 4.0
    lip_shadow_tone = 1.3
    # lobes across a cell: (where each begins, how wide, how deep, 0..1), round at their feet, notched where they meet
    LOBES = ((0.0, 14.0, 1.0), (14.0, 7.0, 0.45), (21.0, 12.0, 0.85), (33.0, 7.0, 0.55))
    stones = ((8.0, 0.58, 5.0, 3.6, 0.0), (27.5, 0.78, 4.0, 2.8, 0.15), (34.5, 0.47, 2.8, 2.1, -0.1))
    stone = (190, 178, 164)
    roots = (((14.5, 0.0), (15.6, 5.0), (14.0, 9.5), (15.0, 14.0)), ((30.5, 0.0), (29.6, 4.0), (30.8, 8.0)))

    def lip_reach(self, px):
        x = px % 40.0
        reach = self.lip_depth
        for (a0, w, k) in self.LOBES:
            if a0 <= x < a0 + w:
                u = (x - a0) / (w / 2.0) - 1.0
                reach = self.lip_depth + self.lip_scallop * k * math.sqrt(max(0.0, 1.0 - u * u))
            # a blade of grass hanging in the notch where two lobes meet
            dx = min(abs(x - a0), abs(x - a0 - 40.0), abs(x - a0 + 40.0))
            if dx < 1.5:
                reach = max(reach, self.lip_depth + 5.0 * (1.0 - dx / 1.5))
        return reach

    def wall_colour(self, depth, t, px, facing):
        base = self.face(facing)
        reach = self.lip_reach(px)
        x = px % 40.0
        if depth < reach:
            # the turf in the top's own green, its lobes inked round their feet, a band of shade where it turns under
            turf = self.top if facing == 0 else shade(self.top, 0.3 if facing == 1 else 0.6)
            if reach - depth < 1.6:
                return ink(shade(self.lip, 0.8))
            if reach - depth < 3.6:
                return self.lip if facing == 0 else shade(self.lip, 0.45 if facing == 1 else 0.9)
            return turf
        k, into, tone = self.band_at(depth, px)
        c = tint(base, tone)
        if k > 0 and into < 1.4:
            c = lit(c, 0.6)
        elif k > 0 and into < 2.8:
            c = shade(c, 0.55)
        for (sx_, sd, rx, ry, st_tone) in self.stones:
            u = (((x - sx_ + 20.0) % 40.0) - 20.0) / rx
            v = (depth - sd * self.height) / ry
            rr = u * u + v * v
            if rr <= 1.0:
                st = self.stone if facing == 0 else shade(self.stone, 0.6 if facing == 1 else 1.2)
                c = _stone_in(c, tint(st, st_tone), u, v, rr)
                break
        for root in self.roots:
            pts = [(rx_, reach - 1.0 + ry_) for (rx_, ry_) in root]
            if depth < pts[-1][1] + 0.6:
                if _near_path(x, depth, pts, 0.95):
                    c = shade(base, 1.35)
                elif _near_path(x + 1.1, depth, pts, 0.5):
                    c = lit(base, 0.2)
        if depth < reach + self.lip_shadow:
            c = shade(c, self.lip_shadow_tone)
        if t < self.foot_shade:
            c = shade(c, 0.6)
        return c

    def tops(self, d, f, r):
        gt = _kit()
        gt._lays(d, r, self.top, 1, 1, lit_k=0.26, deep_k=0.26)
        for i, (x, y) in enumerate(gt.spots(r, (2, 1, 2, 1)[f], 6.0, 8.6, 1.8, gap=19.0, lim=0.84)):
            gt._clump(d, x, y, self.top, r.uniform(0.8, 1.05), r.uniform(-0.8, 0.8), (1, -1)[i % 2])


class Mesa(Look):
    """Red rock standing out of the desert: a pale cap, and beds of strata in creams, reds and ochres,
    each bed's top a lit ledge standing out over the bed under it, which lies in its shade, the ledges'
    edges weathered into lobes. Beds alone: joints up a bed made the face plaid, or brickwork."""
    name = "mesa"
    height = 60
    top = (236, 176, 126)
    top_rim = (250, 210, 166)
    rim_width = 4.0
    wall = (210, 124, 78)
    # (where a bed ends down the face, its tone, how far its foot's lobes hang, how many to a cell)
    beds = ((0.17, -0.6, 2.4, 2), (0.42, 0.06, 3.2, 1), (0.64, -0.38, 2.8, 2), (0.84, 0.42, 3.0, 1),
            (1.0, 0.78, 0.0, 2))
    lip = (236, 176, 126)
    lip_depth = 3.0
    lip_scallop = 1.5
    lip_shadow = 2.5

    def bed_at(self, depth, px):
        """Which bed a point is in and how far below its top edge, the edges hanging in lobes."""
        prev_edge = 0.0
        for k, (end, tone, hang, lobes) in enumerate(self.beds):
            edge = end * self.height + hang * abs(math.sin((px + k * 7.0) * math.pi * lobes / 40.0))
            if depth < edge or k == len(self.beds) - 1:
                return k, depth - prev_edge, tone
            prev_edge = edge
        return len(self.beds) - 1, 0.0, self.beds[-1][1]

    def wall_colour(self, depth, t, px, facing):
        base = self.face(facing)
        reach = self.lip_reach(px)
        if depth < reach:
            lipc = self.lip if facing == 0 else shade(self.lip, 0.55 if facing == 1 else 1.1)
            return ink(lipc) if reach - depth < 1.5 else lipc
        k, into, tone = self.bed_at(depth, px)
        c = tint(base, tone)
        if k > 0 and into < 1.0:
            c = shade(base, 1.2)                          # the crease under the bed above
        elif k > 0 and into < 4.0:
            c = shade(c, 0.55)                            # in the shade of the bed above
        elif k > 0 and into < 5.6:
            c = lit(c, 0.25)
        end = self.beds[k][0] * self.height
        if k < len(self.beds) - 1 and end - depth < 2.0 and end - depth > -3.0:
            c = lit(c, 0.6)                               # the ledge's lit lip, along the bed's foot
        if depth < reach + self.lip_shadow:
            c = shade(c, self.lip_shadow_tone)
        if t < self.foot_shade:
            c = shade(c, 0.6)
        return c

    def tops(self, d, f, r):
        gt = _kit()
        c = self.top
        gt._lays(d, r, c, 1, 1, lit_k=0.45, deep_k=0.34, size=1.2)
        taken = []
        if f == 1:
            for (x, y) in gt.spots(r, 1, 10.0, 3.0, 3.0, gap=12.0, lim=0.74, taken=taken):
                gt._crackline(d, r, x, y, 18.0, shade(c, 0.65), lit(c, 0.45), 1.0)


class Basalt(Look):
    """Volcanic rock in upright columns, three to a cell, each a prism lit down its left face and in
    shade down its right, dark between them, broken across somewhere, their heads at different heights
    with the top of each showing where it stands lower than the next."""
    name = "basalt"
    height = 56
    top = (122, 114, 152)
    top_rim = (146, 138, 178)
    rim_width = 3.5
    wall = (96, 90, 122)
    turn = (0.0, 0.55, 1.2)
    COLUMNS = 3
    column_steps = (0.0, 7.0, 3.0)
    column_tones = (0.0, 0.2, -0.18)
    breaks = (26.0, 40.0, 33.0)
    foot_shade = 6.0

    def wall_colour(self, depth, t, px, facing):
        base = self.face(facing)
        x = px % 40.0
        w = 40.0 / self.COLUMNS
        col = int(x / w) % self.COLUMNS
        u = (x - col * w) / w
        head = self.column_steps[col]
        if depth < head:
            return lit(self.top, 0.3) if facing == 0 else (self.top if facing == 1 else shade(self.top, 0.45))
        c = tint(base, self.column_tones[col])
        if t < self.height * 0.4:
            c = shade(c, 0.2)
        if u < 0.09 or u > 0.97:
            c = shade(base, 1.7)                            # the dark between two columns
        elif depth - head < 2.6:
            c = lit(c, 1.1)                                 # the edge of its head
        elif abs(u - 0.44) < 0.035:
            c = lit(c, 1.0)                                 # the arris between its two faces
        elif u < 0.44:
            c = lit(c, 0.62)
        else:
            c = shade(c, 0.5)
        b = self.breaks[col]
        if 0.09 <= u <= 0.97:
            if 0.0 <= depth - b < 1.1:
                c = shade(base, 1.6)
            elif 1.1 <= depth - b < 2.6:
                c = lit(c, 0.6)
        if t < self.foot_shade:
            c = shade(c, 0.6)
        return c

    def tops(self, d, f, r):
        gt = _kit()
        c = self.top
        gt._lays(d, r, c, 1, 1, lit_k=0.34, deep_k=0.34, size=1.2)
        taken = []
        if f == 0:
            for (x, y) in gt.spots(r, 1, 10.0, 3.0, 3.0, gap=12.0, lim=0.74, taken=taken):
                gt._crackline(d, r, x, y, 18.0, shade(c, 0.6), lit(c, 0.4), 1.0)


class Ice(Look):
    """A shelf of glacier ice, snow settled on it: clear blue going deep toward its foot, a frosted band
    under the snow, streaks of shine across it, a fracture caught inside, icicles hanging off the snow."""
    name = "ice"
    height = 40
    top = (236, 246, 255)
    wall = (166, 222, 250)
    turn = (0.0, 0.5, 1.1)
    lip = (240, 248, 255)
    lip_depth = 6.0
    lip_scallop = 4.0
    lip_lobes = 2
    lip_shadow = 2.0
    lip_shadow_tone = 0.6
    foot_shade = 4.0
    icicles = ((9.0, 3.0, 10.0), (14.0, 2.0, 5.0), (29.5, 2.6, 7.5), (35.0, 1.8, 4.0))
    fracture = ((22.0, 12.0), (27.5, 19.0), (25.0, 26.0), (29.0, 33.0))

    def wall_colour(self, depth, t, px, facing):
        base = self.face(facing)
        reach = self.lip_reach(px)
        x = px % 40.0
        snow = self.lip if facing == 0 else shade(self.lip, 0.3 if facing == 1 else 0.7)
        if depth < reach:
            if reach - depth < 1.3:
                return ink(shade(self.wall, 0.5))
            return snow
        for (ix, iw, ln) in self.icicles:
            a = abs(x - ix) / (iw / 2.0)
            if a < 1.0 and depth < reach - 0.5 + ln * (1.0 - a):
                edge = a > 0.62 or depth > reach - 0.5 + ln * (1.0 - a) - 0.9
                return shade(self.wall, 0.75) if edge else (lit(snow, 0.2) if x < ix else mix(snow, self.wall, 0.4))
        c = base
        below = depth - reach
        if below < 3.0:
            c = lit(c, 0.6)                                 # frost under the snow
        elif depth > self.height * 0.7:
            c = mix(shade(c, 0.6), (70, 140, 214), 0.35)    # deep in the ice, bluer
        elif depth > self.height * 0.48:
            c = mix(shade(c, 0.28), (96, 170, 232), 0.2)
        d = (px + depth * 0.55) % 40.0
        if 4.5 < d < 10.0:
            c = lit(c, 1.35)                                # a broad streak of shine across it
        elif 12.0 < d < 13.4:
            c = lit(c, 0.95)
        if _near_path(x, depth, self.fracture, 0.55):
            c = lit(c, 1.3)
        if below < self.lip_shadow:
            c = shade(c, self.lip_shadow_tone)
        if t < self.foot_shade:
            c = shade(c, 0.6)
        return c

    def tops(self, d, f, r):
        gt = _kit()
        c = self.top
        gt._lays(d, r, c, 0, 1, deep_k=0.2)
        taken = []
        if f == 2:    # a window of the ice through the snow, a crack in it
            for (x, y) in gt.spots(r, 1, 11.0, 4.0, 4.0, gap=12.0, lim=0.7, taken=taken):
                gt._lay(d, x, y, 10.0, 4.0, mix(c, self.wall, 0.55), r, lobes=3)
                stroke(d, [(x - 6, y + 2.0), (x + 4, y - 2.2)], 1.1, lit(mix(c, self.wall, 0.55), 0.9))
                gt._crackline(d, r, x + 1, y + 0.6, 10.0, shade(self.wall, 0.4), None, 0.6, forks=0)
        lee = (222, 236, 252)
        for (x, y) in gt.spots(r, (1, 1, 0, 1)[f], 8.0, 2.4, 2.6, gap=13.0, lim=0.82, taken=taken):
            Poly(sprite_base.arc_pts(x, y, 7.0, 2.6, 0, 180, 12) +
                 sprite_base.arc_pts(x, y + 0.3, 7.0, 1.0, 180, 0, 12)).draw(d, fill=lee)


class Masonry(Look):
    """A built wall of sandstone: courses of dressed stones of mixed lengths, each lit along its top and
    its left and shaded along its foot and its right, under a coping; a walk of pale slabs on top."""
    name = "wall"
    height = 50
    top = (230, 216, 188)
    top_rim = (244, 234, 210)
    wall = (204, 184, 152)
    bands = ((1.0, 0.0),)
    band_lip = False
    turn = (0.0, 0.6, 1.25)
    lip = (236, 222, 194)
    lip_depth = 4.5
    lip_scallop = 0.0
    lip_shadow = 2.6
    lip_shadow_tone = 0.8
    foot_shade = 5.0
    masoned = Masoned((5.0, 16.5, 27.5, 38.5, 50.0), ((0.0, 17.0, 29.0), (8.0, 22.0, 35.0), (3.0, 14.0, 31.0),
                                                     (10.5, 21.0, 34.0)),
                      (0.0, 0.16, -0.14, 0.08, -0.06, 0.24, 0.04))

    def wall_colour(self, depth, t, px, facing):
        base = self.face(facing)
        lipc = self.lip if facing == 0 else shade(self.lip, 0.55 if facing == 1 else 1.1)
        if depth < self.lip_depth:
            if depth < 1.4:
                return lit(lipc, 0.5)                       # the coping's lit edge
            if self.lip_depth - depth < 1.1:
                return ink(shade(lipc, 0.5))
            return lipc
        c, _ = self.masoned.at(base, depth, px)
        if c is None:
            c = base
        if depth < self.lip_depth + self.lip_shadow:
            c = shade(c, self.lip_shadow_tone)
        if t < self.foot_shade:
            c = shade(c, 0.6)
        return c

    has_top = True

    def top_at(self, a, b):
        """The walk: slabs two a cell across and two along, each course of them half a slab along from the
        last, a joint a shade under the stone, each slab's far edges lit."""
        c = self.top
        j = int(math.floor(b * 2.0 + 1.0)) % 2
        off = 0.25 if j else 0.0
        fa = ((a + 0.5 + off) * 2.0) % 1.0
        fb = ((b + 0.5) * 2.0) % 1.0
        if fa < 0.03 or fa > 0.97 or fb < 0.035 or fb > 0.965:
            return shade(c, 0.32)
        tone = (0.0, 0.08, -0.06, 0.04)[(int(math.floor((a + off) * 2.0)) * 3 + j) % 4]
        cc = tint(c, tone)
        if fa < 0.09 or fb < 0.1:
            return lit(cc, 0.25)
        return cc

    def tops(self, d, f, r):
        pass


class CryptStone(Look):
    """A mausoleum's wall: big old blocks of dark stone, moss hanging over its edge in drips and growing
    in the joints and on a stone here and there, a crack through one, damp at its foot."""
    name = "crypt"
    height = 60
    top = (150, 148, 178)
    top_rim = (170, 168, 196)
    wall = (128, 124, 156)
    bands = ((1.0, 0.0),)
    band_lip = False
    turn = (0.0, 0.7, 1.4)
    lip = (104, 150, 112)
    lip_depth = 6.0
    lip_scallop = 4.0
    lip_shadow = 3.0
    lip_shadow_tone = 1.0
    foot_shade = 6.0
    moss = (104, 150, 112)
    masoned = Masoned((7.0, 25.0, 43.0, 60.0), ((6.0, 26.0), (16.0, 36.0), (3.0, 22.0)),
                      (0.0, 0.2, -0.12, 0.1, 0.28, -0.04), mortar=1.4, bevel=2.0, joint=1.3)
    DRIPS = ((5.0, 1.6, 9.0), (13.0, 1.2, 4.0), (22.5, 2.0, 13.0), (33.0, 1.4, 6.0))
    crack = ((24.0, 26.0), (27.0, 31.0), (25.0, 35.0), (28.5, 40.0))
    patches = ((30.0, 11.0, 5.2, 3.2), (8.0, 47.0, 4.6, 2.8))

    def lip_reach(self, px):
        x = px % 40.0
        reach = self.lip_depth + 2.0 * abs(math.sin(x * math.pi * 4 / 40.0))
        for (dx, w, ln) in self.DRIPS:
            a = abs(x - dx) / w
            if a < 1.0:
                reach = max(reach, self.lip_depth + ln * math.sqrt(1.0 - a * a))
        return reach

    def wall_colour(self, depth, t, px, facing):
        base = self.face(facing)
        x = px % 40.0
        mossc = self.moss if facing == 0 else shade(self.moss, 0.55 if facing == 1 else 1.0)
        reach = self.lip_reach(px)
        if depth < reach:
            if reach - depth < 1.2:
                return ink(mossc)
            if depth < 2.0:
                return lit(mossc, 0.4)
            return mossc
        c, info = self.masoned.at(base, depth, px)
        if c is None:
            c = base
        elif info[2] == 0.0 and info[3] == 0.0 and depth < 24.0:
            c = mix(c, mossc, 0.55)                         # moss in the upper joints
        for (mx, my, rx, ry) in self.patches:
            u = (((x - mx + 20.0) % 40.0) - 20.0) / rx
            v = (depth - my) / ry
            if u * u + v * v <= 1.0:
                c = lit(mossc, 0.3) if (u + 0.3) ** 2 + (v + 0.4) ** 2 < 0.3 else mossc
        if _near_path(x, depth, self.crack, 0.6):
            c = shade(base, 1.5)
        if depth < reach + self.lip_shadow:
            c = shade(c, self.lip_shadow_tone)
        if t < 9.0:
            c = mix(c, shade(mossc, 0.8), 0.25)              # damp at its foot
        if t < self.foot_shade:
            c = shade(c, 0.6)
        return c

    has_top = True

    def top_at(self, a, b):
        """Big slabs, two a cell each way, each course half a slab along from the last, joints the moss
        has got into."""
        c = self.top
        j = int(math.floor(b * 2.0 + 1.0)) % 2
        off = 0.25 if j else 0.0
        fa = ((a + 0.5 + off) * 2.0) % 1.0
        fb = ((b + 0.5) * 2.0) % 1.0
        if fa < 0.03 or fa > 0.97 or fb < 0.03 or fb > 0.97:
            return mix(shade(c, 0.4), self.moss, 0.35)
        tone = (0.0, 0.12, -0.08, 0.06)[(int(math.floor((a + off) * 2.0)) * 3 + j) % 4]
        cc = tint(c, tone)
        if fa < 0.09 or fb < 0.1:
            return lit(cc, 0.22)
        return cc

    def tops(self, d, f, r):
        gt = _kit()
        c = self.top
        taken = []
        if f == 2:
            for (x, y) in gt.spots(r, 1, 7.0, 3.0, 3.0, gap=14.0, lim=0.7, taken=taken):
                gt._cushion(d, x, y, self.moss, 1.1, r, ground=c)
        if f == 1:
            for (x, y) in gt.spots(r, 1, 8.0, 2.6, 2.6, gap=12.0, lim=0.72, taken=taken):
                gt._crackline(d, r, x, y, 13.0, shade(c, 0.7), lit(c, 0.35), 0.9)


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


_WALL_MEMO = {}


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
    wall_memo = _WALL_MEMO.setdefault(id(look), {})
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
                if look.has_top:
                    a, b = world_of(px, (y0 + foot + 0.5) / SS - PAD)
                    c = look.top_at(a, b) or top_c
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
                # a face's colour is a function of where across the cell (it comes round every 40
                # pixels), how far above the foot and which way it is turned: worked out once a look
                key = ((2 * xi + 1 - 2 * SS * PAD) % (2 * SS * 40), foot - k, face)
                c = wall_memo.get(key)
                if c is None:
                    t = (foot - k) / float(SS)
                    c = look.wall_colour(look.height - t, t, px, face)
                    wall_memo[key] = c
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
    h = look.height
    gr = TOP_GROW
    if look.has_top:
        px = img.load()
        for y in range(CELL_H * s):
            for x in range(CELL_W * s):
                a, b = world_of((x + 0.5) / s, (y + 0.5) / s + h)
                c = look.top_at(a, b)
                if c is not None:
                    px[x, y] = c + (255,)
    # what lies on it, drawn as on the ground (the ground's kit places things on a cell's diamond at its
    # foot), then raised to the top
    layer = Image.new("RGBA", (CELL_W * s, CELL_H * s), CLEAR)
    look.tops(ScaledDraw(ImageDraw.Draw(layer), s, layer), f, random.Random(look.height * 131 + f))
    img.alpha_composite(layer, (0, 0), (0, h * s))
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
