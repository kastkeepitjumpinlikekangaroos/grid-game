#!/usr/bin/env python3
"""Generate sprites/tiles.png -- the isometric tileset, drawn in MapleStory's style.

    python3 scripts/generate_tiles.py        # needs Pillow
    python3 scripts/tile_gallery.py /tmp/tg  # then look at it (see that script)

Layout: one 80x112 cell per tile id (2x the 40x56 display cell) across, four
rows down. The diamond a tile stands on is centred at (40, 92), 80 wide and 40
tall; a block of height h has its top diamond h pixels higher and two side
faces below it.

What the four rows are depends on the tile's form (TileForm in Tile.scala,
mirrored in TILES below):

- GROUND  walkable floor. Four *variants*; the renderer picks one by position,
          scattered (Tile.variantAt), so a field of grass isn't one tuft stamped
          over and over, nor four tiles in upright stripes.
- POOL    water, lava: level with the ground, can't be walked on. Four
          *animation frames*, cycled with a per-cell offset.
- BLOCK   walls, cliffs, the void: a solid box that fills its cell. Four
          animation frames (identical when it doesn't move).
- PROP    trees, rocks, bushes: something standing on the ground, drawn on a
          transparent cell. The renderer lays the ground it stands in under it
          (Tile.groundUnder), so one tree serves a meadow and a beach alike.
          Four *variants*, picked by position.

Style -- the same rules as the characters (sprite_base.py), because that is
what makes the world look like it belongs to them:

- Flat cel shading. Every surface is one flat colour with one hard-edged
  shadow tone on the side away from the light (upper left): the left face of a
  block is lit, the right face is in shade. No gradients, no noise.
- Outlines in a dark version of the part's own hue (`ink`), never black. A
  prop is inked PROP_INK times heavier than it is authored and ringed with the
  characters' contour (`add_contour`), so it reads at their weight.
- Bright, saturated, friendly: round trees, fat mushrooms, a grass lip hanging
  over brown soil on a cliff.

Three rules specific to terrain, all learned from how the renderer tiles it:

- Ground and pool tiles are seamless. They are cut to a hard-edged diamond
  (the same mask the old tileset used, so neighbours meet exactly) and nothing
  on them is outlined or shaded toward an edge: any mark that touches the edge
  of one tile shows up as a grid across a whole field of them. Details sit in
  the middle.
- A block only ever inks its bottom edge. Its top diamond meets its
  neighbours' and its side faces are covered by the block in front of it, so a
  line anywhere else draws a seam between every pair of blocks in a wall.
  Anything on a side face only shows on the outside of a mass of blocks --
  which is exactly where a cliff's grass lip belongs.
- Walkable ground stays quiet. It covers most of the screen, and players and
  projectiles have to read on top of it: low-contrast details, far apart, and
  no crumbs of a pixel or two. A ground that grows is its own colour (its
  Tile.color) to its edge: the renderer paints it over a neighbour where two
  kinds of ground meet (GroundEdges).
"""

import math
import os
import random
import sys

from PIL import Image, ImageChops, ImageDraw, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sprite_base import (CLEAR, Ell, Limb, Poly, RRect, ScaledDraw, add_contour, arc_pts, blob,  # noqa: E402
                         cel, clipped, flame, flame_pts, glow, ink, leaf, lit, mix, shade, sparkle, star, stroke,
                         xform)
import cliff_art  # noqa: E402

CELL_W, CELL_H = 80, 112
HW, HH = 40, 20
CX, BASE_Y = 40, 92
FRAMES = 4
SS = 4  # supersampling: every cell is drawn at 4x and resampled down
# Props are inked this much heavier than they are authored (PropDraw), and ringed as the
# characters are (add_contour), so a tree reads at the weight of the figure beside it
PROP_INK = 1.35

GROUND, POOL, BLOCK, PROP = "ground", "pool", "block", "prop"


# ---------------------------------------------------------------------------
# Palette
# ---------------------------------------------------------------------------

GRASS = (128, 206, 80)
FLOWER_PINK = (255, 150, 188)
FLOWER_YELLOW = (255, 220, 84)
FLOWER_WHITE = (252, 252, 255)
FLOWER_BLUE = (138, 188, 255)
FLOWER_LILAC = (204, 162, 255)
FLOWER_ORANGE = (255, 172, 84)
PATH = (230, 198, 140)
DIRT = (192, 142, 94)
SOIL = (182, 124, 76)
SAND = (250, 231, 176)
SNOW = (242, 247, 255)
ICE = (192, 234, 252)
STONE = (214, 208, 196)
COBBLE = (182, 180, 192)
PLANK = (216, 164, 102)
MOSS = (104, 172, 80)
MARSH = (130, 150, 88)
ASH = (140, 134, 134)
METAL = (178, 192, 208)
GLASS = (170, 228, 244)
CIRCUIT = (36, 114, 110)
VOID = (24, 20, 62)
WATER = (74, 186, 240)
DEEP = (46, 128, 214)
LAVA = (255, 128, 40)
BARK = (150, 98, 58)
LEAF = (100, 196, 76)
PINE = (64, 150, 106)
ROCK = (172, 166, 158)
WOOD = (214, 160, 98)
SHADOW = (24, 52, 44)


# ---------------------------------------------------------------------------
# Geometry
# ---------------------------------------------------------------------------

def iso(u, v, h=0.0):
    """A point on a tile's own square (u along world x, v along world y, both
    0..1) at height h, in cell pixels."""
    return (CX + (u - v) * HW, BASE_Y - h + (u + v - 1.0) * HH)


def top(h=0.0, grow=0.0):
    """The diamond at height h, grown outward by `grow` pixels."""
    return Poly([(CX, BASE_Y - h - HH - grow), (CX + HW + 2 * grow, BASE_Y - h),
                 (CX, BASE_Y - h + HH + grow), (CX - HW - 2 * grow, BASE_Y - h)])


def left_face(h, grow=0.6):
    return Poly([(-grow, BASE_Y - h), (CX, BASE_Y + HH - h), (CX + grow, BASE_Y + HH + grow),
                 (-grow, BASE_Y + grow)])


def right_face(h, grow=0.6):
    return Poly([(CX - grow, BASE_Y + HH - h), (CELL_W + grow, BASE_Y - h),
                 (CELL_W + grow, BASE_Y + grow), (CX - grow, BASE_Y + HH + grow)])


def lface(s, t, h):
    """A point on a block's left face: s from its left edge to the front corner,
    t from the top of the face (0) to the ground (1)."""
    return (s * CX, BASE_Y - h + s * HH + t * h)


def rface(s, t, h):
    """A point on a block's right face: s from the front corner to its right edge."""
    return (CX + s * HW, BASE_Y + HH - h - s * HH + t * h)


def face_quad(fn, s0, s1, t0, t1, h):
    return Poly([fn(s0, t0, h), fn(s1, t0, h), fn(s1, t1, h), fn(s0, t1, h)])


class PropDraw(ScaledDraw):
    """A ScaledDraw for props: it scales everything about a prop's foot (the middle of its
    diamond) by k, so a prop can be drawn bigger without restating it, and inks every
    outline PROP_INK times heavier. Line widths don't scale with k, so every prop is inked
    at the same weight whatever its size."""

    def __init__(self, draw, scale, image, k):
        ScaledDraw.__init__(self, draw, scale, image)
        self._k = k

    def _w(self, width):
        return max(1, int(round((width if width else 1) * self._s * PROP_INK)))

    def _m(self, x, y):
        return (CX + (x - CX) * self._k, BASE_Y + (y - BASE_Y) * self._k)

    def _pts(self, xy):
        s = self._s
        if len(xy) and isinstance(xy[0], (tuple, list)):
            return [tuple(v * s for v in self._m(x, y)) for (x, y) in xy]
        out = []
        for i in range(0, len(xy), 2):
            x, y = self._m(xy[i], xy[i + 1])
            out += [x * s, y * s]
        return out

    def _box(self, xy):
        if len(xy) and isinstance(xy[0], (tuple, list)):
            (x0, y0), (x1, y1) = xy[0], xy[1]
        else:
            x0, y0, x1, y1 = xy
        (x0, y0), (x1, y1) = self._m(x0, y0), self._m(x1, y1)
        return ScaledDraw._box(self, (x0, y0, x1, y1))

    def sub(self):
        img = Image.new("RGBA", self._img.size, CLEAR)
        return PropDraw(ImageDraw.Draw(img), self._s, img, self._k)


def classify(px, py, h):
    """Whether pixel (px, py) belongs to a tile of height h: its top diamond, or
    one of its two side faces. The same test as the tileset has always used, so
    a field of tiles still meets without a gap or a doubled line."""
    top_cy = BASE_Y - h
    if abs(px - CX) / HW + abs(py - top_cy) / HH <= 1.0:
        return True
    if h <= 0:
        return False
    if px <= CX:
        yt = BASE_Y - h + px * 0.5
        yb = BASE_Y + px * 0.5
        if yt <= py <= yb:
            return True
    if px >= CX:
        rpx = px - CX
        yt = BASE_Y + HH - h - rpx * 0.5
        yb = BASE_Y + HH - rpx * 0.5
        if yt <= py <= yb:
            return True
    return False


_masks = {}


def hard_mask(h):
    if h not in _masks:
        m = Image.new("L", (CELL_W, CELL_H), 0)
        px = m.load()
        for y in range(CELL_H):
            for x in range(CELL_W):
                if classify(x, y, h):
                    px[x, y] = 255
        _masks[h] = m
    return _masks[h]


def spots(r, n, rx, up, down, gap=10.0, lim=0.74, taken=None, tries=600):
    """Up to n places on a tile's diamond, in cell pixels, for details that reach rx either side of
    their point, `up` above it and `down` below it: each wholly inside the diamond (no nearer its
    edge than `lim` of the way out to it), and `gap` pixels from the others, and from those already
    `taken` (which these are added to), as the ground is seen (half as far down the screen as
    across: it lies at a slant)."""
    pts = []
    others = taken if taken is not None else []
    for _ in range(tries):
        if len(pts) >= n:
            break
        x = CX + r.uniform(-lim, lim) * HW
        y = BASE_Y + r.uniform(-lim, lim) * HH
        if (abs(x - CX) + rx) / HW + max(abs(y - up - BASE_Y), abs(y + down - BASE_Y)) / HH > lim:
            continue
        if all((x - a) ** 2 + (2.0 * (y - b)) ** 2 >= gap * gap for a, b in others + pts):
            pts.append((x, y))
    others.extend(pts)
    return pts


# ---------------------------------------------------------------------------
# Small motifs
# ---------------------------------------------------------------------------

def shadow(d, x, y, rx, ry, a=78):
    """A prop's contact shadow: one hard-edged ellipse, translucent, laid on
    whatever ground the renderer puts under it."""
    Ell(x, y, rx, ry).draw(d, fill=SHADOW + (a,))


def tuft(d, x, y, col, k=1.0):
    """Three blades of grass standing up out of the ground."""
    Poly([(x - 3.2 * k, y), (x - 2.5 * k, y - 3.0 * k), (x - 1.2 * k, y - 0.9 * k),
          (x - 0.2 * k, y - 4.4 * k), (x + 0.9 * k, y - 0.9 * k), (x + 2.4 * k, y - 3.4 * k),
          (x + 3.2 * k, y)]).draw(d, fill=col)


def flower(d, x, y, col, k=1.0, center=(255, 206, 80)):
    """A five-petal flower seen from above and a little to the side."""
    for i in range(5):
        a = math.radians(-90 + i * 72)
        Ell(x + math.cos(a) * 1.7 * k, y + math.sin(a) * 1.25 * k, 1.35 * k, 1.1 * k).draw(
            d, fill=shade(col, 0.5) if i in (1, 2) else col)
    Ell(x, y, 0.9 * k, 0.75 * k).draw(d, fill=center)


def bloom(d, x, y, col, k=1.0, center=(255, 206, 80)):
    """A five-petal flower inked as the characters are: the petals one mass with one
    outline, a round heart."""
    petals = []
    for i in range(5):
        a = math.radians(-90 + i * 72)
        petals.append(Ell(x + math.cos(a) * 1.6 * k, y + math.sin(a) * 1.2 * k, 1.3 * k, 1.05 * k))
    blob(d, petals, col, sh=(0.3 * k, 0.3 * k), lw=0.5)
    Ell(x, y, 0.8 * k, 0.65 * k).draw(d, fill=center)


def pebble(d, x, y, rx, ry, col, line=True):
    """A stone: flat, a shadow side and a lit top. One lying in the ground goes uninked
    (line=False): that small, inked, it read as a ring."""
    cel(d, Ell(x, y, rx, ry), col, sh=(rx * 0.3, ry * 0.45), hi=(rx * 0.25, ry * 0.3), hi_tone=lit(col, 0.5),
        line=line, lw=0.7)


# ---------------------------------------------------------------------------
# The ground's kit (2026-12-10): what every ground and pool is drawn with
# ---------------------------------------------------------------------------
#
# A ground covers most of the screen and everyone has to read on it, so it is drawn quiet but finished:
# - lays: a few big soft patches a few levels off its own tone (where the sun falls, where it is worn, damp or
#   lusher), a size bigger than anything standing on it, which is what makes it read as a painted surface rather
#   than a flat fill, and its marks as lying in it rather than stamped on it;
# - a few things lying or growing in it, each drawn whole, as the props are but smaller and uninked: a lit side
#   and a shaded one, a contact shadow under whatever stands up out of it, three pixels and more across (crumbs
#   of a pixel or two were noise beside the characters' clean shapes);
# - its own colour to its edge: nothing nearer the diamond's edge than `spots`' `lim` of the way out to it.
# These are new helpers beside the old `tuft` and `pebble`, which props still draw with.

def _lay(d, x, y, rx, ry, col, r, lobes=2):
    """A soft patch of a tone lying on the ground: an oval and lobes off it, flattened as the ground is seen,
    uninked, reaching no further than (rx, ry) from (x, y)."""
    Ell(x, y, rx * 0.66, ry * 0.7).draw(d, fill=col)
    a0 = r.uniform(0, math.pi * 2)
    for i in range(lobes):
        a = a0 + i * (math.pi * 2 / lobes) + r.uniform(-0.5, 0.5)
        k = r.uniform(0.75, 1.0)
        Ell(x + math.cos(a) * rx * 0.44, y + math.sin(a) * ry * 0.38, rx * 0.54 * k, ry * 0.58 * k).draw(d, fill=col)


def _lays(d, r, base, n_lit, n_deep, lit_k=0.3, deep_k=0.28, size=1.0, taken=None, lim=0.8):
    """A ground's lays: `n_lit` a little lighter than `base` (toward its own lit tone) and `n_deep` a little
    deeper (toward its shade), each somewhere else, kept apart. Returns where they lie."""
    taken = [] if taken is None else taken
    out = []
    for (n, col) in ((n_lit, mix(base, lit(base, 1.0), lit_k)), (n_deep, mix(base, shade(base, 1.0), deep_k))):
        for (x, y) in spots(r, n, 15.0 * size, 6.2 * size, 6.2 * size, gap=22.0 * size, lim=lim, taken=taken):
            _lay(d, x, y, 14.0 * size * r.uniform(0.85, 1.05), 5.8 * size * r.uniform(0.85, 1.05), col, r, lobes=3)
            out.append((x, y))
    return out


def _clump(d, x, y, base, k=1.0, lean=0.0, flip=1, tall=1.0, back_k=0.72, front_k=0.36):
    """A clump of grass standing out of the ground: a contact shadow, three blades behind a shade darker than
    `base`, three in front a little darker, all tapering and leaning apart. About 11 by 8 pixels at k = 1."""
    Ell(x + 0.6 * k, y + 0.5 * k, 5.4 * k, 1.6 * k).draw(d, fill=mix(base, shade(base, 1.0), 0.5))
    back, front = shade(base, back_k), shade(base, front_k)
    for (blades, col) in ((((-3.0, -2.6, 5.6), (-0.4, -0.6, 8.2), (2.6, 2.8, 6.2)), back),
                          (((-1.8, -1.8, 6.4), (1.0, 1.2, 7.4), (3.6, 3.4, 4.4)), front)):
        for (bx, dx, h) in blades:
            h *= tall
            Limb([(x + flip * bx * k, y), (x + flip * (bx + dx * 0.3) * k, y - h * 0.55 * k),
                  (x + flip * (bx + dx + lean) * k, y - h * k)], [1.25 * k, 0.95 * k, 0.2], cap=False).draw(d, fill=col)


def _stone_lying(d, x, y, rx, ry, col, k=1.0):
    """A stone lying in the ground, drawn whole and uninked: a contact shadow along its foot, its body, its lit
    top toward the light (upper left) and its shaded side away from it."""
    Ell(x + 0.5 * k, y + ry * 0.45, rx * 1.02, ry * 0.8).draw(d, fill=shade(col, 1.25))
    cel(d, Ell(x, y, rx, ry), col, sh=(rx * 0.32, ry * 0.5), tone=shade(col, 0.75), line=False)
    Ell(x - rx * 0.28, y - ry * 0.32, rx * 0.5, ry * 0.38).draw(d, fill=lit(col, 0.6))


# ---------------------------------------------------------------------------
# Walkable ground: flat diamond, quiet details in the middle
# ---------------------------------------------------------------------------

def ground_fill(d, col):
    top(0, grow=3.0).draw(d, fill=col)


def _grass(d, f, r, base=GRASS):
    """A meadow's turf: its own green to its edge, a lay of it lit by the sun and a lay a shade lusher, somewhere
    else in each of the four, and a few clumps of grass standing in it, each with its shadow. Nothing in flower,
    no pale fleck: a detail that bright was a grid of dots across a field."""
    ground_fill(d, base)
    _lays(d, r, base, 1, 1, lit_k=0.26, deep_k=0.26)
    for i, (x, y) in enumerate(spots(r, (2, 2, 3, 2)[f], 6.0, 8.6, 1.8, gap=19.0, lim=0.86)):
        _clump(d, x, y, base, r.uniform(0.75, 1.05), r.uniform(-0.8, 0.8), (1, -1)[i % 2])


def _grass_tile(d, f, r):
    _grass(d, f, r)


def _posy(d, x, y, col, k, n=3, base=GRASS, center=(255, 206, 80)):
    """A clump of flowers in the grass: its shadow, a few leaves, and `n` blooms of one colour in a posy, inked as
    the characters' flowers are."""
    Ell(x + 0.6 * k, y + 1.6 * k, 6.2 * k, 1.8 * k).draw(d, fill=mix(base, shade(base, 1.0), 0.5))
    for (lx, ly, ang) in ((-3.4, 1.4, 196), (3.2, 1.2, 344), (0.6, 1.8, 268)):
        leaf(d, x + lx * k, y + ly * k, ang, 4.4 * k, 2.3 * k, shade(base, 0.45), vein=False)
    for (bx, by) in ((-2.4, -0.2), (2.3, -0.8), (0.1, -2.6), (0.5, 1.0))[:n]:
        bloom(d, x + bx * k, y + by * k, col, 1.18 * k, center)


FLOWER_POSIES = ((FLOWER_PINK, FLOWER_YELLOW), (FLOWER_WHITE, FLOWER_LILAC), (FLOWER_YELLOW, FLOWER_BLUE),
                 (FLOWER_ORANGE, FLOWER_PINK))


def _leaf_lying(d, x, y, ang, ln, col, ground):
    """A leaf lying on the ground: the shadow it casts, a pointed oval, the half away from the light a shade darker
    (the fold of its midrib), uninked (that small, inked, it is a ring)."""
    w = ln * 0.52
    upper = [(ln * (t - 0.5), -w / 2.0 * math.sin(math.pi * t) ** 0.8) for t in (0.2, 0.4, 0.6, 0.8)]
    lower = [(ln * (t - 0.5), w / 2.0 * math.sin(math.pi * t) ** 0.8) for t in (0.8, 0.6, 0.4, 0.2)]

    def lying(pts, dx=0.0, dy=0.0):
        return Poly([(x + px + dx, y + py * 0.62 + dy) for (px, py) in xform(pts, 0.0, 0.0, ang)])
    outline = [(-ln / 2.0, 0.0)] + upper + [(ln / 2.0, 0.0)] + lower
    lying(outline, 0.7, 0.8).draw(d, fill=mix(ground, shade(ground, 1.0), 0.5))
    lying(outline).draw(d, fill=col)
    lying([(-ln / 2.0, 0.0), (ln / 2.0, 0.0)] + lower).draw(d, fill=shade(col, 0.6))


def _cushion(d, x, y, col, k, r, lit_k=0.35, shade_k=0.55, ground=None):
    """A low cushion of something growing (moss, heather): its shadow, a mass of round lobes, its lee a shade darker,
    its crown lit."""
    if ground is not None:
        Ell(x + 0.8 * k, y + 1.2 * k, 7.2 * k, 2.2 * k).draw(d, fill=mix(ground, shade(ground, 1.0), 0.5))
    parts = [Ell(x, y, 4.6 * k, 2.5 * k), Ell(x - 3.6 * k, y + 0.6 * k, 3.0 * k, 1.8 * k),
             Ell(x + 3.7 * k, y + 0.5 * k, 2.9 * k, 1.7 * k), Ell(x - 1.4 * k, y - 1.5 * k, 2.8 * k, 1.6 * k),
             Ell(x + 1.8 * k, y - 1.2 * k, 2.6 * k, 1.5 * k)]
    blob(d, parts, col, sh=(1.0 * k, 1.1 * k), tone=shade(col, shade_k), line=False)
    for (cx, cy, rx, ry) in ((-1.6, -1.8, 1.7, 0.8), (1.6, -1.5, 1.5, 0.7), (-3.9, 0.1, 1.3, 0.6)):
        Ell(x + cx * k, y + cy * k, rx * k, ry * k).draw(d, fill=lit(col, lit_k))


def _flowers(d, f, r):
    """A meadow in flower: the grass's own green to its edge (a detail of it: GroundEdges.detailOf), a lay of it lit,
    a clump of grass, and two posies of flowers of two colours, each three or four blooms in its own leaves. Posies,
    not single flowers: a flower a spot was confetti from a screen away."""
    ground_fill(d, GRASS)
    _lays(d, r, GRASS, 1, 0, lit_k=0.34)
    taken = []
    for i, (x, y) in enumerate(spots(r, 2, 7.4, 6.0, 3.4, gap=24.0, lim=0.82, taken=taken)):
        _posy(d, x, y, FLOWER_POSIES[f][i], r.uniform(0.95, 1.1), (3, 4)[(i + f) % 2])
    for (x, y) in spots(r, 1, 6.0, 8.6, 1.8, gap=16.0, lim=0.86, taken=taken):
        _clump(d, x, y, GRASS, r.uniform(0.85, 1.0))


def _pebbles(d, r, n, taken, tones, size=1.0, lim=0.86, gap=13.0):
    """A few stones lying in the ground (`_stone_lying`), kept apart and off the edge, in turn of `tones`."""
    for i, (x, y) in enumerate(spots(r, n, 3.4 * size, 2.2 * size, 2.8 * size, gap=gap, lim=lim, taken=taken)):
        k = size * r.uniform(0.85, 1.15)
        _stone_lying(d, x, y, 2.9 * k, 1.8 * k, tones[i % len(tones)], k)


def _crackline(d, r, x, y, ln, col, lit_col=None, lw=0.9, a=None, forks=1):
    """A crack lying in the ground: a jagged line, its lip lit along the side toward the light, a fork off it."""
    a = r.uniform(-0.45, 0.45) if a is None else a
    ca, sa = math.cos(a), math.sin(a)
    pts = []
    for i in range(6):
        t = i / 5.0 - 0.5
        j = 0.0 if i in (0, 5) else r.uniform(0.05, 0.11) * ln * (1 if i % 2 else -1)
        pts.append((x + ca * ln * t - sa * j, y + (sa * ln * t + ca * j) * 0.5))
    if lit_col is not None:
        stroke(d, [(px, py + 0.75) for (px, py) in pts], lw * 0.9, lit_col)
    stroke(d, pts, lw, col)
    for k in range(forks):
        px, py = pts[(2, 3, 1)[k % 3]]
        b = a + (1 if k % 2 == 0 else -1) * r.uniform(0.7, 1.1)
        bl = ln * r.uniform(0.22, 0.3)
        stroke(d, [(px, py), (px + math.cos(b) * bl, py + math.sin(b) * bl * 0.5)], lw * 0.8, col)


def _path(d, f, r):
    """A trodden path, packed earth: its own colour to its edge, a lay of it worn paler and one a shade deeper,
    somewhere else in each of the four, two or three pebbles lying in it, each with its lit top and its shadow, and a
    crack across one of the four. Specks of a pixel or two were crumbs beside the characters."""
    ground_fill(d, PATH)
    _lays(d, r, PATH, 1, 1, lit_k=0.42, deep_k=0.34)
    taken = []
    _pebbles(d, r, (2, 3, 2, 2)[f], taken, (mix(PATH, (172, 146, 120), 0.6), mix(PATH, (204, 176, 140), 0.6)))
    if f == 3:
        for (x, y) in spots(r, 1, 8.0, 2.6, 2.6, gap=12.0, lim=0.8, taken=taken):
            _crackline(d, r, x, y, 15.0, shade(PATH, 0.75), lit(PATH, 0.35), 0.85)


def _dirt(d, f, r):
    """Bare earth: its own brown to its edge, a damp lay a shade deeper and a dry one paler, clods of it lying in it
    (its own colour, lit on top), a grey pebble, and a crack in one of the four."""
    ground_fill(d, DIRT)
    _lays(d, r, DIRT, 1, 1, lit_k=0.32, deep_k=0.34)
    taken = []
    for (x, y) in spots(r, 2, 3.6, 2.4, 2.6, gap=12.0, lim=0.86, taken=taken):
        k = r.uniform(0.9, 1.2)
        _stone_lying(d, x, y, 3.0 * k, 1.9 * k, mix(DIRT, lit(DIRT, 1.0), 0.12), k)
    _pebbles(d, r, 1, taken, (mix(DIRT, (150, 140, 132), 0.55),))
    if f == 2:
        for (x, y) in spots(r, 1, 8.0, 2.6, 2.6, gap=12.0, lim=0.8, taken=taken):
            _crackline(d, r, x, y, 15.0, shade(DIRT, 0.8), lit(DIRT, 0.3), 0.9)


def _wind_ripple(d, x, y, w, base, k=1.0, amp=1.4, crest_k=0.6, lee_k=0.42):
    """A ripple the wind left in sand or snow: an arch lying across the ground, its crest lit and the lee under it in
    shade, both tapering to nothing at its ends."""
    n = 10
    pts = [(x - w / 2.0 + w * i / float(n), y - amp * k * math.sin(math.pi * i / float(n))) for i in range(n + 1)]
    taper = [0.15 + 0.85 * math.sin(math.pi * i / float(n)) ** 0.6 for i in range(n + 1)]
    Limb([(px, py + 1.05 * k) for (px, py) in pts], [t * 0.95 * k for t in taper], cap=False).draw(
        d, fill=mix(base, shade(base, 1.0), lee_k))
    Limb(pts, [t * 0.62 * k for t in taper], cap=False).draw(d, fill=mix(base, lit(base, 1.0), crest_k))


def _sand(d, f, r):
    """Beach sand: pale to its edge, a damp lay a shade deeper and a dry one paler, two ripples the wind left (a lit
    crest, a shaded lee), and in one of the four a small pink shell. A starfish on a cell in four stood in a grid
    across a beach: what the tide leaves is the shells' own ground."""
    ground_fill(d, SAND)
    _lays(d, r, SAND, 1, 1, lit_k=0.5, deep_k=0.3)
    taken = []
    for (x, y) in spots(r, 2, 9.0, 2.2, 2.0, gap=11.0, lim=0.84, taken=taken):
        _wind_ripple(d, x, y, r.uniform(15.0, 18.0), SAND, r.uniform(0.9, 1.1), crest_k=0.75, lee_k=0.32)
    if f == 1:
        for (x, y) in spots(r, 1, 3.8, 3.0, 2.4, gap=10.0, lim=0.8, taken=taken):
            _scallop(d, x, y, mix((246, 196, 182), SAND, 0.25), 0.9, r.uniform(-25, 25))


def _snow(d, f, r):
    """Snow: white to its edge, a lay of blue shade where it lies lower, and soft drifts on it, each a mound lit on
    top with its lee in pale blue under it, two or three a cell and each somewhere else. A sparkle on it was a crumb."""
    ground_fill(d, SNOW)
    _lays(d, r, SNOW, 0, 1, deep_k=0.22)
    lee, core = (224, 234, 251), (212, 225, 249)
    for (x, y) in spots(r, (2, 3, 2, 3)[f], 8.0, 2.4, 2.6, gap=13.0, lim=0.84):
        k = r.uniform(0.85, 1.15)
        w = 7.4 * k
        Poly(arc_pts(x, y, w, 2.8 * k, 0, 180, 12) + arc_pts(x, y + 0.3 * k, w, 1.1 * k, 180, 0, 12)).draw(d, fill=lee)
        Poly(arc_pts(x + 1.2 * k, y + 0.5 * k, w * 0.62, 1.9 * k, 10, 170, 10)
             + arc_pts(x + 1.2 * k, y + 0.7 * k, w * 0.62, 0.7 * k, 170, 10, 10)).draw(d, fill=core)


def _ice(d, f, r):
    """Ice: pale blue to its edge, a lay of it frosted paler and one clear and deeper, two long streaks of shine lying
    along it, and a fine crack in two of the four. Pale on pale: bright flecks on it were a flock of white birds."""
    ground_fill(d, ICE)
    _lays(d, r, ICE, 1, 1, lit_k=0.45, deep_k=0.36)
    shine = mix(ICE, (255, 255, 255), 0.72)
    taken = []
    for (x, y) in spots(r, 1, 9.0, 4.0, 4.0, gap=10.0, lim=0.8, taken=taken):
        for off in (0.0, 3.6):
            stroke(d, [(x - 7 + off, y + 3.2 - off * 0.25), (x + 6 + off, y - 2.8 - off * 0.25)], 1.4 - off * 0.12, shine)
    if f in (1, 2):
        for (x, y) in spots(r, 1, 8.0, 2.6, 2.6, gap=12.0, lim=0.8, taken=taken):
            _crackline(d, r, x, y, 15.0, shade(ICE, 0.55), mix(ICE, (255, 255, 255), 0.6), 0.6)


def _stone(d, f, r):
    """Flagstones: four slabs to a tile, the joints running the tile's own axes, where a slab is cut somewhere else in
    each of the four. Each slab a tone of its own, its bevel lit along its far edges, a lay of wear on one, and in two
    of the four a crack across a slab with its lip lit. The mortar is a shade under the stone, no darker: a paving of it
    stays quiet under everyone on it (a shaded near edge to each slab as well made traps on it measure weaker)."""
    mortar = shade(STONE, 0.85)
    ground_fill(d, mortar)
    tones = [STONE, mix(STONE, (228, 218, 200), 0.6), mix(STONE, (198, 198, 206), 0.6), mix(STONE, (220, 206, 186), 0.5)]
    g = 0.03
    cuts = ((0.0, 0.5, 1.0), (0.0, 0.42, 1.0), (0.0, 0.58, 1.0), (0.0, 0.5, 1.0))[f]
    vcuts = ((0.0, 0.5, 1.0), (0.0, 0.5, 1.0), (0.0, 0.46, 1.0), (0.0, 0.55, 1.0))[f]
    worn = r.randrange(4)
    cracked = r.randrange(4) if f in (1, 3) else -1
    k = 0
    for i in range(2):
        for j in range(2):
            u0, u1 = cuts[i] + g, cuts[i + 1] - g
            v0, v1 = vcuts[j] + g, vcuts[j + 1] - g
            col = tones[(k + f) % 4]
            Poly([iso(u0, v0), iso(u1, v0), iso(u1, v1), iso(u0, v1)]).draw(d, fill=col)
            e = 0.026
            # the bevel: lit along the far edges (low u, low v), where the light catches it
            Poly([iso(u0, v0), iso(u1, v0), iso(u1 - e, v0 + e), iso(u0 + e, v0 + e), iso(u0 + e, v1 - e), iso(u0, v1)]).draw(
                d, fill=lit(col, 0.4))
            cx, cy = iso((u0 + u1) / 2.0 + r.uniform(-0.05, 0.05), (v0 + v1) / 2.0 + r.uniform(-0.05, 0.05))
            if k == worn:
                _lay(d, cx, cy, 8.0, 3.2, mix(col, shade(col, 1.0), 0.28), r)
            if k == cracked:
                _crackline(d, r, cx, cy, 11.0, shade(col, 0.9), lit(col, 0.5), 0.7)
            k += 1


COBBLE_ROWS = 4          # courses of setts a cell along world x, each half a sett along from the last
COBBLE_ALONG = 3


def _cobble(d, f, r):
    """Cobbles: rounded setts laid in courses along world x, four to a cell, each course half a sett along from the last
    (a sett at a cell's edge runs on into the next cell, as a field's rows do, and is the same in all four variants:
    only setts wholly inside a cell change with the variant). Each sett lit on its far side and shaded on its near one,
    its own tone among four close greys, in mortar a step darker. Setts kept off the cell's edge made a grid of
    doubled mortar across a square; and dark mortar round pale stones was the busiest ground in the game."""
    sett = shade(COBBLE, 0.7)
    mortar = shade(COBBLE, 1.35)
    ground_fill(d, mortar)
    tones = (sett, mix(sett, (196, 188, 184), 0.45), mix(sett, (156, 160, 182), 0.45), mix(sett, (182, 176, 168), 0.45))
    gu, gv = 0.022, 0.03
    for j in range(-1, COBBLE_ROWS + 1):
        v0, v1 = j / float(COBBLE_ROWS) + gv, (j + 1) / float(COBBLE_ROWS) - gv
        off = 0.5 * (j % 2) / COBBLE_ALONG
        for i in range(-1, COBBLE_ALONG + 1):
            u0, u1 = i / float(COBBLE_ALONG) + off + gu, (i + 1) / float(COBBLE_ALONG) + off - gu
            inside = u0 > 0.0 and u1 < 1.0 and v0 > 0.0 and v1 < 1.0
            # a sett crossing the edge is the same in every cell it is drawn in: its tone by where it lies in the course
            pick = (((i % COBBLE_ALONG) * 7 + (j % COBBLE_ROWS) * 3) % 4) if not inside else ((i * 5 + j * 3 + f * 3 + r.randrange(2)) % 4)
            col = tones[pick]
            shrink = r.uniform(0.0, 0.02) if inside else 0.0
            quad = _rounded_quad(u0 + shrink, u1 - shrink, v0 + shrink, v1 - shrink, 0.06, n=3)
            Poly([(x + 0.4, y + 0.7) for (x, y) in quad]).draw(d, fill=shade(mortar, 0.35))
            cel(d, Poly(quad), col, sh=(1.1, 0.9), tone=shade(col, 0.42), hi=(0.9, 0.7), hi_tone=lit(col, 0.4), line=False)


def _boards(d, f, r, base, gap, lit_k=0.45, grain=True, nails=True):
    """Three boards to a cell along world x over a gap of `gap` (a boardwalk's water, a bridge's), a split in some, a
    lit edge and a shadow side to each, the grain running along it in long faint lines, a knot in one, and a nail with
    its glint at each end. A board runs on into the next cell along x: its ends are where the variants put them."""
    ground_fill(d, gap)
    tones = (base, mix(base, lit(base, 1.0), 0.28), mix(base, shade(base, 1.0), 0.3))
    knot_at = r.randrange(3)
    for j in range(3):
        v0, v1 = j / 3.0 + 0.025, (j + 1) / 3.0 - 0.025
        split = (None, 0.55, None, 0.4, 0.62, None)[(j + f * 2) % 6]
        spans = [(0.0, 1.0)] if split is None else [(0.0, split - 0.012), (split + 0.012, 1.0)]
        for n, (u0, u1) in enumerate(spans):
            col = tones[(j + n + f) % 3]
            Poly([iso(u0, v0), iso(u1, v0), iso(u1, v1), iso(u0, v1)]).draw(d, fill=col)
            stroke(d, [iso(u0, v0 + 0.035), iso(u1, v0 + 0.035)], 1.0, lit(col, lit_k))
            stroke(d, [iso(u0, v1 - 0.035), iso(u1, v1 - 0.035)], 1.1, shade(col, 0.55))
            if grain:
                for (gv, a0, a1) in ((0.36, 0.12, 0.58), (0.62, 0.34, 0.86), (0.5, 0.66, 0.92)):
                    ga, gb = u0 + (u1 - u0) * a0, u0 + (u1 - u0) * a1
                    if gb - ga > 0.08:
                        vv = v0 + (v1 - v0) * gv
                        stroke(d, [iso(ga, vv), iso((ga + gb) / 2.0, vv + 0.012), iso(gb, vv)], 0.55, shade(col, 0.22))
            if j == knot_at and n == 0 and u1 - u0 > 0.4:
                x, y = iso(u0 + (u1 - u0) * 0.42, (v0 + v1) / 2.0)
                Ell(x, y, 2.0, 0.95).draw(d, fill=shade(col, 0.5))
                Ell(x + 0.3, y + 0.1, 1.1, 0.5).draw(d, fill=shade(col, 0.95))
            if nails:
                for uu in (u0 + 0.07, u1 - 0.07):
                    if 0.03 < uu < 0.97:
                        x, y = iso(uu, (v0 + v1) / 2)
                        Ell(x + 0.2, y + 0.3, 0.95, 0.65).draw(d, fill=shade(col, 1.0))
                        Ell(x, y, 0.85, 0.6).draw(d, fill=shade(col, 1.5))
                        Ell(x - 0.25, y - 0.2, 0.4, 0.25).draw(d, fill=lit(col, 0.9))


def _planks(d, f, r):
    """A boardwalk over the water: three wide boards to a tile along world x over the dark of the gap between them,
    each with its lit edge, its shadow side, its grain and a nail at each end. Four thin ones read as pinstripes from a
    few tiles away. Built in pieces: GroundEdges takes no part."""
    _boards(d, f, r, PLANK, shade(PLANK, 1.6))


def _ash(d, f, r):
    """Ash: grey to its edge, soft drifts of it paler where it has blown, a lay a shade deeper, and lumps of cinder
    lying in it, each with its lit top and its shadow. Embers on it were orange specks: the lava is what glows."""
    ground_fill(d, ASH)
    _lays(d, r, ASH, 1, 1, lit_k=0.45, deep_k=0.3)
    taken = []
    for (x, y) in spots(r, 1, 8.0, 2.4, 2.6, gap=10.0, lim=0.84, taken=taken):
        _wind_ripple(d, x, y, r.uniform(14.0, 17.0), ASH, 1.0, crest_k=0.55, lee_k=0.4)
    _pebbles(d, r, (1, 2, 1, 2)[f], taken, (shade(ASH, 0.7), mix(ASH, (110, 98, 98), 0.5)), size=1.1)


def _metal(d, f, r):
    """The space maps' plating: a steel plate a cell in a seam of its own, lit along its far edges and shaded along its
    near ones, brushed in long faint streaks, a rivet at each corner with its glint, a scuff of it a shade deeper, and
    a welded seam across two of the four. Built in pieces: GroundEdges takes no part."""
    seam = shade(METAL, 1.2)
    ground_fill(d, seam)
    g = 0.03
    Poly([iso(g, g), iso(1 - g, g), iso(1 - g, 1 - g), iso(g, 1 - g)]).draw(d, fill=METAL)
    x, y = iso(*((0.4, 0.6), (0.62, 0.42), (0.55, 0.55), (0.4, 0.4))[f])
    _lay(d, x, y, 11.0, 4.2, mix(METAL, shade(METAL, 1.0), 0.3), r)
    for (u0, v, u1) in ((0.18, 0.3, 0.62), (0.4, 0.52, 0.86), (0.14, 0.74, 0.5)):
        stroke(d, [iso(u0, v + 0.02 * f), iso(u1, v + 0.02 * f)], 0.6, lit(METAL, 0.35))
    stroke(d, [iso(1 - g - 0.03, g + 0.03), iso(1 - g - 0.03, 1 - g - 0.03), iso(g + 0.03, 1 - g - 0.03)], 0.9, shade(METAL, 0.45))
    stroke(d, [iso(g + 0.03, 1 - g - 0.03), iso(g + 0.03, g + 0.03), iso(1 - g - 0.03, g + 0.03)], 0.9, lit(METAL, 0.8))
    for (u, v) in ((0.12, 0.12), (0.88, 0.12), (0.88, 0.88), (0.12, 0.88)):
        x, y = iso(u, v)
        Ell(x + 0.3, y + 0.4, 1.4, 0.9).draw(d, fill=shade(METAL, 0.8))
        Ell(x, y, 1.3, 0.85).draw(d, fill=mix(METAL, shade(METAL, 1.0), 0.4))
        Ell(x - 0.35, y - 0.3, 0.6, 0.35).draw(d, fill=lit(METAL, 1.0))
    if f in (1, 3):
        stroke(d, [iso(0.26, 0.5), iso(0.74, 0.5)], 1.0, shade(METAL, 0.5))
        stroke(d, [iso(0.26, 0.47), iso(0.74, 0.47)], 0.5, lit(METAL, 0.6))


def _glass(d, f, r):
    """A floor of glass panes over the deep: a pane a cell in a frame of its own, the light lying in it as two broad
    bands of shine across it, somewhere else in each of the four, and its far edges lit. Built in pieces."""
    ground_fill(d, shade(GLASS, 0.6))
    g = 0.035
    Poly([iso(g, g), iso(1 - g, g), iso(1 - g, 1 - g), iso(g, 1 - g)]).draw(d, fill=GLASS)
    x, y = iso(*((0.62, 0.62), (0.4, 0.66), (0.66, 0.4), (0.5, 0.56))[f])
    _lay(d, x, y, 10.0, 3.8, mix(GLASS, shade(GLASS, 1.0), 0.3), r)
    shine = (236, 250, 255)
    x, y = iso(0.3 + 0.08 * f, 0.3)
    stroke(d, [(x - 5, y + 3.4), (x + 5, y - 1.4)], 2.0, mix(GLASS, shine, 0.6))
    stroke(d, [(x - 1, y + 5.6), (x + 5.6, y + 2.4)], 1.0, mix(GLASS, shine, 0.75))
    stroke(d, [iso(g + 0.03, 1 - g - 0.03), iso(g + 0.03, g + 0.03), iso(1 - g - 0.03, g + 0.03)], 0.8, lit(GLASS, 0.8))


def _circuit(d, f, r):
    """The space maps' floor: deck plating, plates two cells across. Its four variants are the four
    quarters of a plate, which the renderer picks by where a cell is, (x & 1) + 2 (y & 1)
    (Tile.panels), so every cell draws the whole plate and keeps its own quarter. Lit along its upper
    edges and shaded along its lower ones as the characters' parts are, in a margin of the deck's own
    colour, close in tone, so a floor of it reads as one surface. A plate a cell was a grid of tiles,
    and the thin bright circuit traces before it read as static a few tiles away."""
    ground_fill(d, CIRCUIT)
    qx, qy = f & 1, f >> 1
    plate_col = mix(CIRCUIT, (112, 214, 200), 0.16)
    g = 0.05
    plate = Poly(_rounded_quad(g - qx, 2 - g - qx, g - qy, 2 - g - qy, 0.3, n=6))
    cel(d, plate, plate_col, sh=(2.0, 1.0), hi=(1.6, 0.8), hi_tone=lit(plate_col, 0.3), line=False)
    # a rivet in each of the plate's corners, and a light at its middle
    for (u, v) in ((0.22, 0.22), (1.78, 0.22), (1.78, 1.78), (0.22, 1.78)):
        x, y = iso(u - qx, v - qy)
        Ell(x, y, 1.2, 0.75).draw(d, fill=shade(plate_col, 0.7))
        Ell(x - 0.3, y - 0.25, 0.55, 0.3).draw(d, fill=lit(plate_col, 0.6))
    x, y = iso(1 - qx, 1 - qy)
    cel(d, Ell(x, y, 4.2, 2.3), shade(plate_col, 0.6), sh=None, line=False)
    cel(d, Ell(x, y - 0.3, 2.8, 1.5), (110, 228, 214), sh=(0.6, 0.3), lw=0.6)
    Ell(x - 0.9, y - 0.9, 0.9, 0.45).draw(d, fill=(232, 255, 250))


def _hull(pts):
    """The convex hull of points, counterclockwise on the screen (y down)."""
    pts = sorted(set(pts))
    if len(pts) < 3:
        return pts

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lower, upper = [], []
    for p in pts:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], p) <= 0:
            lower.pop()
        lower.append(p)
    for p in reversed(pts):
        while len(upper) >= 2 and cross(upper[-2], upper[-1], p) <= 0:
            upper.pop()
        upper.append(p)
    return lower[:-1] + upper[:-1]


def rounded_block(d, h, top_col, side_col, inset=0.08, rad=0.24, lw=1.2, top_hi=None):
    """A block that stands in its cell as one object, as a prop does: a rounded square of the cell
    raised `h` off the ground, its sides lit toward the light and shaded away from it, its top lit
    along the back, inked all round. Returns the top's outline and the whole silhouette's, for what
    goes on it."""
    foot = _rounded_quad(inset, 1 - inset, inset, 1 - inset, rad, n=6)
    top_pts = [(x, y - h) for (x, y) in foot]
    hull = _hull(foot + top_pts)
    sides = d.sub()
    Poly(hull).draw(sides, fill=side_col)
    # the right-hand side, turned from the light, a step darker
    right = d.sub()
    Poly([(CX, 0), (CELL_W, 0), (CELL_W, CELL_H), (CX, CELL_H)]).draw(right, fill=shade(side_col, 0.9))
    sides.merge(right, clip=sides)
    d.merge(sides)
    cel(d, Poly(top_pts), top_col, sh=(1.6, 1.2), hi=(1.2, 0.8), hi_tone=top_hi or lit(top_col, 0.45),
        line=False)
    Poly(hull).draw(d, fill=None, outline=ink(side_col), width=lw)
    Poly(top_pts).draw(d, fill=None, outline=ink(shade(side_col, 0.4)), width=lw * 0.8)
    return top_pts, hull


def _rounded_quad(u0, u1, v0, v1, rad, n=4):
    """The points round the square [u0, u1] x [v0, v1] of a tile, its corners rounded off by `rad`
    (in the tile's units), on the screen."""
    pts = []
    for (cu, cv, a0) in ((u1 - rad, v0 + rad, -90), (u1 - rad, v1 - rad, 0), (u0 + rad, v1 - rad, 90),
                         (u0 + rad, v0 + rad, 180)):
        for k in range(n + 1):
            a = math.radians(a0 + 90.0 * k / n)
            pts.append(iso(cu + math.cos(a) * rad, cv + math.sin(a) * rad))
    return pts


# ---------------------------------------------------------------------------
# Pools: level with the ground, animated
# ---------------------------------------------------------------------------

def _swell(s):
    """How big a crest is at step s of its four (0 rising, 1 at its height, 2 breaking, 3 gone flat)."""
    return (0.55, 1.0, 0.85, 0.35)[s % 4]


def _water_pool(d, f, r, base=WATER, crest=(172, 228, 255), n=3, deep=(30, 108, 196), glint=True, calm=1.0):
    """Open water, four frames of an animation (each cell its own place in the cycle, TerrainPainter): its own blue to
    its edge and `n` crests each rising, at its height, breaking and gone flat in turn, each a step behind the last,
    drifting a pixel or two down the screen as it goes, its trough under it; a glint of the sun winking on the first.
    Nothing stays put on it: a mark that is in every frame is on every cell of a lake, and a lay a cell was a lattice
    of blots. Calm: from frame to frame a crest's size and a pixel or two of where it is change, so a lake doesn't
    flicker under everyone on it."""
    ground_fill(d, base)
    anchors = spots(r, n, 8.0, 3.0, 3.2, gap=14.0, lim=0.88, taken=[], tries=1600)
    for i, (x, y) in enumerate(anchors):
        s = (f + i * 3) % 4
        k = _swell(s)
        w = r.uniform(11.0, 14.0) * (0.7 + 0.3 * k)
        x2, y2 = x + (s - 1.5) * 1.1, y + (s - 1.5) * 0.55
        pts = [(x2 - w / 2.0 + w * j / 8.0, y2 - 1.3 * k * math.sin(math.pi * j / 8.0)) for j in range(9)]
        taper = [0.2 + 0.8 * math.sin(math.pi * j / 8.0) for j in range(9)]
        Limb([(px, py + 1.4) for (px, py) in pts], [t * 0.9 * k for t in taper], cap=False).draw(d, fill=mix(base, deep, 0.55 * calm))
        Limb(pts, [t * 0.8 * (0.5 + 0.5 * k) for t in taper], cap=False).draw(d, fill=mix(base, crest, (0.45 + 0.55 * k) * calm))
        if glint and i == 0 and s in (1, 2):
            sparkle(d, x2 - w * 0.12, y2 - 1.8, (2.6, 1.7)[s - 1], mix(crest, (255, 255, 255), 0.6))


def _water(d, f, r):
    _water_pool(d, f, r)


def _deep_water(d, f, r):
    """Deep water: the lake's blue gone to the deep's, two crests, no glint (a glint on every cell of a sea was
    static)."""
    _water_pool(d, f, r, base=DEEP, crest=(112, 182, 246), n=2, deep=(24, 84, 170), glint=False, calm=0.6)


def _lava(d, f, r):
    """Molten rock, four frames of an animation: its orange to its edge, a plate of black crust adrift on it (its
    crack dim, then glowing, then the plate broken in two along it, then the halves sinking apart, then whole again), two
    swirls of its hottest drifting and curling, and a bubble swelling and bursting. One plate a cell: two plates and a hot
    spot a cell were confetti over a lake (and its vents, a cell in five, are TerrainPainter's). Each cell is at its own
    place in the cycle, so a lake shows every stage of the crust at once rather than one plate stamped on every cell."""
    ground_fill(d, LAVA)
    hot, core = (255, 206, 84), (255, 244, 190)
    cool, crust = (214, 82, 36), (112, 46, 38)
    # the crust: a plate of it adrift, its crack glowing, then breaking in two along it and the halves sinking, then
    # whole again (each cell at its own place in the cycle, so a lake shows every stage of it at once)
    pl = spots(r, 1, 8.0, 3.4, 3.4, gap=8.0, lim=0.74)
    px, py = pl[0] if pl else iso(0.66, 0.34)
    swirls = spots(r, 2, 7.0, 3.0, 3.2, gap=19.0, lim=0.88, taken=[(px, py)])
    for i, (x, y) in enumerate(swirls):
        s = (f + i * 2) % 4
        x2, y2 = x + (s - 1.5) * 0.9, y - (s - 1.5) * 0.4
        w = 11.0
        pts = [(x2 - w / 2.0 + w * j / 10.0, y2 + math.sin(j / 10.0 * math.pi * 2 + s * 0.8) * 1.3) for j in range(11)]
        taper = [0.2 + 0.8 * math.sin(math.pi * j / 10.0) for j in range(11)]
        Limb(pts, [t * 1.0 for t in taper], cap=False).draw(d, fill=hot)
        Limb(pts[3:8], [0.45] * 5, cap=False).draw(d, fill=core)
    k = 0.95
    shape = [(-6, 0), (-2, -2.8), (4, -2.4), (7, 0.4), (2, 3.0), (-4, 2.4)]
    crack = [(-4.4, 0.6), (-0.6, -0.4), (1.4, 1.6), (5.0, 0.4)]
    halves = ([(-6, 0), (-2, -2.8), (-0.6, -0.4), (1.4, 1.6), (2, 3.0), (-4, 2.4)],
              [(-2, -2.8), (4, -2.4), (7, 0.4), (2, 3.0), (1.4, 1.6), (-0.6, -0.4)])

    def plate_at(pts, dx, dy, sc=1.0):
        cx = sum(p[0] for p in pts) / len(pts)
        cy = sum(p[1] for p in pts) / len(pts)
        return Poly([(px + (cx + (x - cx) * sc) * k + dx, py + (cy + (y - cy) * sc) * k + dy) for (x, y) in pts])

    def crust_piece(poly):
        poly.shift(0.0, 1.0).draw(d, fill=cool)
        cel(d, poly, crust, sh=(1.0, 1.0), tone=shade(crust, 0.5), hi=(0.8, 0.8), hi_tone=mix(crust, cool, 0.45), line=False)
    if f in (0, 1):
        crust_piece(plate_at(shape, 0.0, 0.0))
        glow = (mix(hot, cool, 0.55), hot)[f]
        stroke(d, [(px + x * k, py + y * k) for (x, y) in crack], 0.8 + 0.3 * f, glow)
        stroke(d, [(px - 0.6 * k, py - 0.4), (px + 0.6 * k, py - 2.2 * k)], 0.6, glow)
    else:
        apart, sc = (1.0, 1.0) if f == 2 else (1.9, 0.78)
        Ell(px + 0.4, py + 0.3, 6.4 * k, 2.4 * k).draw(d, fill=mix(LAVA, hot, 0.55))
        stroke(d, [(px + x * k, py + y * k) for (x, y) in crack], 1.6, core if f == 2 else hot)
        crust_piece(plate_at(halves[0], -apart, -apart * 0.4, sc))
        crust_piece(plate_at(halves[1], apart, apart * 0.4, sc))
    # a bubble swelling and bursting
    bx, by = spots(r, 1, 3.6, 3.0, 2.0, gap=12.0, lim=0.74, taken=list(swirls) + [(px, py)])[0]
    if f < 3:
        rad = (1.5, 2.3, 3.1)[f]
        cel(d, Ell(bx, by - rad * 0.3, rad, rad * 0.75), (255, 170, 60), sh=(0.5, 0.5), tone=(234, 112, 40), line=False)
        Ell(bx - rad * 0.3, by - rad * 0.6, rad * 0.38, rad * 0.26).draw(d, fill=core)
    else:
        Ell(bx, by, 3.6, 1.6).draw(d, fill=mix(LAVA, hot, 0.6))
        for a in range(0, 360, 60):
            x2 = bx + math.cos(math.radians(a)) * 3.8
            y2 = by + math.sin(math.radians(a)) * 1.8
            Ell(x2, y2 - 0.6, 0.9, 0.7).draw(d, fill=hot)


# ---------------------------------------------------------------------------
# Blocks: a box filling its cell; ink only on the bottom edge
# ---------------------------------------------------------------------------

def box(d, h, top_col, left_col, right_col):
    left_face(h).draw(d, fill=left_col)
    right_face(h).draw(d, fill=right_col)
    top(h, grow=0.6).draw(d, fill=top_col)


def base_line(d, col, lw=1.3):
    stroke(d, [(0, BASE_Y - 0.4), (CX, BASE_Y + HH - 0.4), (CELL_W, BASE_Y - 0.4)], lw, col)


def _obsidian(d, f, r):
    """Volcanic glass, the space maps' tall cover: a rounded block of it standing in its cell as one object, inked all
    round as a prop is, its top cut in facets of different lights, broad bands of shine down its faces as glass has. One
    plain, one chipped at its front corner, one with shards standing up off its back,
    one with a violet glint deep in it."""
    shadow(d, 40, 95, 24, 8)
    o = (74, 62, 118)
    h = 40
    top_col = (98, 84, 152)
    if f == 2:      # shards standing up off its back, behind the block
        for (u, v, ln, a, w) in ((0.22, 0.3, 18, -104, 7), (0.45, 0.2, 22, -86, 8), (0.7, 0.32, 16, -64, 6.5)):
            x, y = iso(u, v, h - 2)
            _gem(d, x, y + 4, a, ln + 4, w, lit(top_col, 0.2))
    top_pts, hull = rounded_block(d, h, top_col, o, top_hi=lit(top_col, 0.5))
    # the top's facets: a ridge across it from its left corner to its right, a lit and a dimmer half
    x0, y0 = iso(0.1, 0.9, h)
    x1, y1 = iso(0.9, 0.1, h)
    xm, ym = iso(0.45, 0.42, h)

    def facets(L):
        Poly([(x0, y0), (xm, ym), (x1, y1)] + [iso(u, v, h) for (u, v) in ((1.0, 0.0), (1.0, 1.0), (0.0, 1.0))]).draw(
            L, fill=shade(top_col, 0.35))
        Poly([(xm, ym)] + [iso(u, v, h) for (u, v) in ((0.1, 0.1), (0.04, 0.5), (0.1, 0.9))]).draw(L, fill=lit(top_col, 1.1))
        stroke(L, [(x0, y0), (xm, ym), (x1, y1)], 0.7, lit(top_col, 1.4))

    def shine(layer):
        for (s0, s1, k) in ((0.16, 0.27, 0.9), (0.34, 0.39, 0.7)):
            a0, b0 = iso(s0, 1 - 0.08)
            a1, b1 = iso(s1, 1 - 0.08)
            Poly([(a0, b0 - h + 2), (a1, b1 - h + 2), (a1, b1), (a0, b0)]).draw(layer, fill=lit(o, k))
        a0, b0 = iso(1 - 0.08, 0.58)
        a1, b1 = iso(1 - 0.08, 0.68)
        Poly([(a0, b0 - h + 2), (a1, b1 - h + 2), (a1, b1), (a0, b0)]).draw(layer, fill=lit(shade(o, 0.9), 0.5))
        if f == 3:
            glow(layer, *iso(0.55, 0.92, h * 0.5), 5.0, (200, 140, 255), strength=0.9)
            sparkle(layer, *iso(0.55, 0.92, h * 0.5), 2.4, (236, 210, 255))
    clipped(d, Poly(hull), shine)
    clipped(d, Poly(top_pts), facets)
    if f == 1:      # chipped at its front corner: a bite out of it, lit inside
        cx, cy = iso(0.92, 0.92, h)
        chip = Poly([(cx - 7, cy - 1.5), (cx - 2, cy + 6), (cx + 6, cy + 0.5), (cx + 1, cy - 2.5)])
        cel(d, chip, lit(top_col, 0.9), sh=(1.0, 1.0), tone=shade(o, 0.4), line=False)
        stroke(d, [(cx - 7, cy - 1.5), (cx - 2, cy + 6), (cx + 6, cy + 0.5)], 0.7, ink(o))
    Poly(hull).draw(d, fill=None, outline=ink(o), width=1.2)
    x, y = iso(0.36, 0.36, h)
    blob(d, [Ell(x - 3, y, 7, 2.0), Ell(x + 4, y - 0.5, 4, 1.4)], (220, 212, 250), sh=None, line=False)


def _void(d, f, r):
    """Open space below the edge of the space maps' arena: deep indigo, flat, as a pool is (the floor, circuit, spills
    over it with a rim and a hull of its own where the two meet: GroundEdges). Its four frames are four skies, scattered
    by position (Tile.Void.variantAt), not an animation, each a few stars of three sizes in three tints, a bright one
    with its four points on two of them and a wisp of nebula, barely lighter than the dark, on the others."""
    ground_fill(d, VOID)
    tones = ((236, 240, 255), (196, 210, 255), (255, 236, 200))
    if f in (0, 2):
        for (x, y) in spots(r, 1, 14.0, 5.0, 5.0, gap=20.0, lim=0.8):
            _lay(d, x, y, 13.0, 4.6, mix(VOID, (92, 64, 160) if f == 0 else (52, 84, 150), 0.2), r, lobes=3)
    for i, (x, y) in enumerate(spots(r, (4, 3, 5, 4)[f], 2.0, 2.0, 2.0, gap=11.0, lim=0.84)):
        rad = r.uniform(0.7, 1.05)
        Ell(x, y, rad, rad * 0.9).draw(d, fill=mix(tones[i % 3], VOID, r.uniform(0.1, 0.35)))
    if f in (1, 3):
        x, y = spots(r, 1, 3.4, 3.4, 3.4, gap=8.0, lim=0.74)[0]
        sparkle(d, x, y, 2.8, (226, 234, 255))


def _toxic(d, f, r):
    """Slime, the space maps' low cover: a block of green jelly standing in its cell as one object, rounded and inked
    all round as a prop is, glossy across its top, drips running down its sides and pooling at its foot, bubbles caught
    in it. One with a bone sunk in it, one with a big bubble rising, one oozing over at its front, one with a sheen."""
    shadow(d, 40, 95, 23, 8)
    g = (146, 232, 72)
    h = 24
    top_pts, hull = rounded_block(d, h, lit(g, 0.25), shade(g, 0.3), top_hi=lit(g, 0.9))
    side = shade(g, 0.3)

    def inside(L):
        # a deeper green low in the jelly, and its drips
        Poly([iso(0.02, 1.02, 0), iso(1.02, 0.02, 0), iso(1.02, 0.02, h * 0.35), iso(0.02, 1.02, h * 0.35)]).draw(
            L, fill=shade(g, 0.75))
        for (u, ln) in ((0.22, 0.55), (0.5, 0.35), (0.78, 0.7)) if f != 2 else ((0.3, 0.5), (0.62, 0.42)):
            x, y = iso(u, 0.98, h)
            Limb([(x, y - 1), (x + 0.3, y + h * ln * 0.6), (x, y + h * ln)], [1.6, 1.4, 1.8], cap=True).draw(L, fill=lit(g, 0.35))
        if f == 0:      # a bone sunk in it
            x, y = iso(0.5, 0.75, h * 0.45)
            for s in (-1, 1):
                Ell(x + s * 5.0, y - 0.6 + s * 0.8, 1.7, 1.5).draw(L, fill=(226, 236, 196))
                Ell(x + s * 5.6, y + 1.0 + s * 0.8, 1.5, 1.3).draw(L, fill=(226, 236, 196))
            stroke(L, [(x - 4.6, y + 0.1 - 0.8), (x + 4.6, y + 0.1 + 0.8)], 2.2, (226, 236, 196))
        bubbles = (((0.3, 0.75, 0.62, 1.0), (0.72, 0.62, 0.32, 0.7)), ((0.58, 0.8, 0.5, 2.0), (0.3, 0.66, 0.24, 0.7)),
                   ((0.3, 0.7, 0.55, 0.8), (0.75, 0.55, 0.3, 1.0)), ((0.55, 0.82, 0.4, 1.2), (0.25, 0.6, 0.72, 0.6)))[f]
        for (u, v, t, k) in bubbles:
            x, y = iso(u, v)
            y -= h * t
            cel(L, Ell(x, y, 1.7 * k, 1.5 * k), lit(g, 0.6), sh=(0.4 * k, 0.4 * k), line=True, line_color=shade(g, 0.9), lw=0.5)
            Ell(x - 0.5 * k, y - 0.5 * k, 0.55 * k, 0.45 * k).draw(L, fill=(255, 255, 255))
    clipped(d, Poly(hull), inside)
    if f == 2:      # oozing over its front, a lobe of it slumped onto the ground
        x, y = iso(0.62, 0.98, 0)
        lobe = Poly(arc_pts(x, y - 1.5, 9, 4.0, 0, 360, 18))
        cel(d, lobe, lit(g, 0.1), sh=(1.4, 1.0), tone=side, line=True, line_color=ink(side), lw=1.0)
        Ell(x - 5, y - 2.4, 2.4, 0.9).draw(d, fill=lit(g, 0.9))
    # pooled at its foot
    for (u, v, rx) in ((0.3, 0.96, 3.6), (0.96, 0.42, 3.2)):
        x, y = iso(u, v)
        cel(d, Ell(x, y + 0.6, rx, rx * 0.42), lit(g, 0.1), sh=(0.6, 0.4), tone=side, line=True, line_color=ink(side), lw=0.7)
    Poly(hull).draw(d, fill=None, outline=ink(side), width=1.2)
    x, y = iso(0.38, 0.4, h)
    blob(d, [Ell(x - 3, y, 7, 2.0), Ell(x + 4, y - 0.4, 4, 1.5)], (236, 255, 210), sh=None, line=False)
    if f == 3:
        stroke(d, [iso(0.2, 0.7, h), iso(0.55, 0.3, h)], 0.9, (244, 255, 226))


def _plasma(d, f, r):
    """A plasma core, the space maps' cover: a socket of dark machined steel, bolted, a vent lit on its face, and on it a
    capsule of glass full of hot pink light, white at its heart, under a cap ring of steel with a glint; the light laid
    on the socket. Its four: the plasma swirling; a bright orb ringed; the glass cracked and spitting sparks; cables run
    off the socket into the ground."""
    shadow(d, 40, 95, 22, 8)
    steel = (84, 78, 124)
    pink = (255, 104, 182)
    hot = (255, 214, 238)
    lay = d.sub()
    # the socket
    foot = _rounded_quad(0.07, 0.93, 0.07, 0.93, 0.22, n=6)
    top_pts = [(x, y - 8.0) for (x, y) in foot]
    sock = Poly(_hull(foot + top_pts))
    sock.draw(lay, fill=steel)

    def sides(layer):
        Poly([(CX, 0), (CELL_W, 0), (CELL_W, CELL_H), (CX, CELL_H)]).draw(layer, fill=shade(steel, 0.9))
        Poly([(0, 94), (CELL_W, 94), (CELL_W, CELL_H), (0, CELL_H)]).draw(layer, fill=shade(steel, 1.5))
    clipped(lay, sock, sides)
    Poly(top_pts).draw(lay, fill=lit(steel, 0.35))
    stroke(lay, top_pts[len(top_pts) // 4: len(top_pts) * 3 // 4 + 1], 0.8, lit(steel, 0.9))
    for (u, v) in ((0.16, 0.86), (0.86, 0.16), (0.5, 0.95), (0.95, 0.5)):
        x, y = iso(u, v, 4.0)
        Ell(x, y, 1.0, 0.8).draw(lay, fill=shade(steel, 1.6))
        Ell(x - 0.3, y - 0.3, 0.45, 0.4).draw(lay, fill=lit(steel, 1.2))
    for k in range(3):
        a, b = iso(0.3 + k * 0.08, 0.93, 6.0), iso(0.3 + k * 0.08, 0.93, 2.4)
        stroke(lay, [a, b], 0.9, (255, 150, 206) if f != 2 else (255, 236, 160))
    # the capsule
    cap_foot = _rounded_quad(0.2, 0.8, 0.2, 0.8, 0.26, n=6)
    lo = [(x, y - 8.0) for (x, y) in cap_foot]
    hi_ = [(x, y - 27.0) for (x, y) in cap_foot]
    glass = Poly(_hull(lo + hi_))
    glass.draw(lay, fill=pink)

    def light(layer):
        Poly([(CX - 10, 0), (CX + 30, 0), (CX + 30, CELL_H), (CX - 10, CELL_H)]).draw(layer, fill=shade(pink, 0.7))
        Poly([(CX + 10, 0), (CX + 30, 0), (CX + 30, CELL_H), (CX + 10, CELL_H)]).draw(layer, fill=shade(pink, 1.4))
        Poly([(CX - 30, 0), (CX - 9, 0), (CX - 9, CELL_H), (CX - 30, CELL_H)]).draw(layer, fill=lit(pink, 0.4))
        cx, cy = 40, 72.0
        if f == 1:
            Ell(cx, cy, 7.4, 7.6).draw(layer, fill=lit(pink, 0.6))
            Ell(cx, cy, 4.4, 4.6).draw(layer, fill=hot)
            Ell(cx - 1.2, cy - 1.4, 1.6, 1.6).draw(layer, fill=(255, 255, 255))
            stroke(layer, arc_pts(cx, cy, 11.0, 3.2, 200, 520, 30), 0.8, hot)
        else:
            Poly([(cx - 5, 81), (cx - 2.4, 62), (cx + 2.4, 62), (cx + 5, 81)]).draw(layer, fill=lit(pink, 0.55))
            Poly([(cx - 2.2, 81), (cx - 1.0, 63), (cx + 1.0, 63), (cx + 2.2, 81)]).draw(layer, fill=hot)
        if f == 0:
            for k in range(3):
                pts = [(cx + math.cos(math.radians(k * 120 + a * 30)) * (2.0 + a * 0.9),
                        cy - 6 + a * 1.6 + math.sin(math.radians(k * 120 + a * 30)) * (1.0 + a * 0.45)) for a in range(9)]
                stroke(layer, pts, 0.8, (255, 236, 246))
        # the glass's shine, down its lit side
        Poly([(CX - 19, 58), (CX - 16, 58), (CX - 16, 86), (CX - 19, 84)]).draw(layer, fill=(255, 236, 248))
        Poly([(CX - 14, 60), (CX - 13, 60), (CX - 13, 87), (CX - 14, 86)]).draw(layer, fill=lit(pink, 0.9))
    clipped(lay, glass, light)
    if f == 2:
        stroke(lay, [(46.4, 62), (44.0, 66.6), (47.6, 70.2), (45.0, 75.0)], 0.7, (255, 250, 252))
        stroke(lay, [(44.0, 66.6), (41.6, 68.0)], 0.5, (255, 250, 252))
    # the cap ring of steel
    cap_lo = [(x, y - 26.0) for (x, y) in _rounded_quad(0.17, 0.83, 0.17, 0.83, 0.28, n=6)]
    cap_hi = [(x, y - 30.0) for (x, y) in _rounded_quad(0.17, 0.83, 0.17, 0.83, 0.28, n=6)]
    ring_sil = Poly(_hull(cap_lo + cap_hi))
    ring_sil.draw(lay, fill=steel)
    clipped(lay, ring_sil, lambda layer: Poly([(CX, 0), (CELL_W, 0), (CELL_W, CELL_H), (CX, CELL_H)]).draw(layer, fill=shade(steel, 0.9)))
    Poly(cap_hi).draw(lay, fill=lit(steel, 0.4))
    inner = [(x, y - 30.0) for (x, y) in _rounded_quad(0.27, 0.73, 0.27, 0.73, 0.2, n=6)]
    Poly(inner).draw(lay, fill=lit(pink, 0.5))
    if f == 0:
        x, y = iso(0.5, 0.5, 30)
        pts = [(x + math.cos(math.radians(a * 25)) * (1.2 + a * 0.75), y + math.sin(math.radians(a * 25)) * (0.6 + a * 0.38))
               for a in range(12)]
        stroke(lay, pts, 1.0, (255, 250, 252))
    else:
        Ell(*iso(0.5, 0.5, 30), 3.6, 1.8).draw(lay, fill=hot)
    stroke(lay, cap_hi[len(cap_hi) // 4: len(cap_hi) * 3 // 4 + 1], 0.7, lit(steel, 1.0))
    _glint(lay, *iso(0.2, 0.62, 29.4), 0.8)
    if f == 3:      # cables off the socket into the ground
        for (pts, w) in (([iso(0.93, 0.55, 3.0), iso(1.0, 0.62, 0.5), (70.0, 99.0)], 1.6),
                         ([iso(0.6, 0.93, 3.0), iso(0.62, 1.0, 0.5), (31.0, 101.0)], 1.4)):
            stroke(lay, pts, w, (40, 38, 56))
            stroke(lay, [(x - 0.3, y - 0.4) for (x, y) in pts], w * 0.3, (110, 106, 150))
    _done(d, lay, ink(shade(steel, 0.8)), 1.2)
    _warmth(d, 40, 70, 20, (255, 120, 200), 0.45, 0.9)
    if f == 2:
        for (x, y, s) in ((50.6, 60.0, 1.4), (53.4, 56.6, 1.0), (48.0, 55.0, 0.8)):
            sparkle(d, x, y, s * 1.6, (255, 236, 248))


ENERGY = (178, 116, 240)          # Tile.EnergyField.color
ENERGY_HOT = (246, 232, 255)
ENERGY_DEEP = (92, 52, 168)


def _energy(d, f, r):
    """A wall of energy (the space maps', the Colony's and the Metropolis's vaults): a slab of violet light, deep in its
    middle and bright toward its top and foot, a honeycomb of lit lines over its faces and its top, and in each frame a
    few of its cells flaring white and a spark where lines meet. The game runs each cell's four frames at a phase of its
    own, so nothing that changes from frame to frame comes near a face's edge (a honeycomb rising up the faces jumped a
    quarter of a row at every cell of a wall): a wall of it twinkles, cell by cell."""
    h = 44
    e = ENERGY
    box(d, h, lit(e, 0.35), e, shade(e, 0.9))
    rowh = 7.0
    # which honeycomb cells flare in each frame, on a face: (column, row), clear of its edges
    flares = (((1, 1), (2, 4)), ((2, 2), (1, 5)), ((1, 3), (2, 5)), ((2, 1), (1, 4)))[f]
    for k, (P, Q, clip, tone) in enumerate(_faces(h, 0.0, 0.9)):
        face = shade(e, tone) if tone > 0.05 else e
        deep = mix(face, ENERGY_DEEP, 0.6)
        line = lit(face, 0.95)

        def cell_pts(i, j, rad=1.0):
            a = i * 10.0 + (5.0 if j % 2 else 0.0)
            b = 3.5 + j * rowh
            return [P(a + 5.0 * rad * math.cos(math.radians(t)), b + 4.0 * rad * math.sin(math.radians(t)))
                    for t in range(30, 391, 60)]

        def paint(layer):
            Q(0, HW, 0, h).draw(layer, fill=face)
            Q(0, HW, 8, h - 8).draw(layer, fill=mix(face, deep, 0.5))
            Q(0, HW, 14, h - 14).draw(layer, fill=deep)
            Q(0, HW, 0, 3.0).draw(layer, fill=lit(face, 0.75))
            Q(0, HW, h - 2.6, h).draw(layer, fill=lit(face, 0.5))
            for (i, j) in flares:
                ii = i if k == 0 else 3 - i
                Poly(cell_pts(ii, j)).draw(layer, fill=lit(face, 0.85))
                Poly(cell_pts(ii, j, 0.5)).draw(layer, fill=ENERGY_HOT)
            for j in range(0, 7):
                for i in range(-1, 5):
                    stroke(layer, cell_pts(i, j), 0.7, line)
            i, j = flares[0]
            x, y = P(i * 10.0 + 5.0 + (5.0 if j % 2 else 0.0), 3.5 + j * rowh + 2.0)
            sparkle(layer, x, y, 2.6, ENERGY_HOT)
        clipped(d, clip, paint)

    def top_paint(layer):
        top(h, grow=TOP_GROW).draw(layer, fill=lit(e, 0.35))
        cells = ((0.25, 0.25), (0.75, 0.25), (0.5, 0.5), (0.25, 0.75), (0.75, 0.75), (0.0, 0.5), (1.0, 0.5), (0.5, 0.0),
                 (0.5, 1.0), (0.0, 0.0), (1.0, 0.0), (0.0, 1.0), (1.0, 1.0))
        for n, (u, v) in enumerate(cells):
            pts = [iso(u + 0.18 * math.cos(math.radians(t)), v + 0.18 * math.sin(math.radians(t)), h)
                   for t in range(0, 361, 60)]
            if n == (0, 2, 4, 1)[f] or (n == 3 and f == 2):
                Poly(pts).draw(layer, fill=lit(e, 0.8))
            stroke(layer, pts, 0.7, lit(e, 1.0))
    clipped(d, top(h, grow=TOP_GROW), top_paint)
    base_line(d, ink(shade(e, 1.2)))


FENCE_WOOD = (204, 150, 92)


def _fence(d, f, r):
    """A wooden barricade, what a Fence item puts down on every map: three thick planks across a stout post where two
    cells meet (half of it in each, so a row of them is one barricade), a brace between the planks, iron nails, the
    dark of the gaps between the planks; every plank's top edge lit, its foot in shade, grain and a knot in it. Its top
    is the planks' ends and the posts' heads seen from above."""
    h = 30
    w = FENCE_WOOD
    box(d, h, lit(w, 0.2), w, shade(w, 1.2))
    for (P, Q, clip, tone) in _faces(h, 0.0, 1.2):
        def T(c, k=1.0):
            return shade(c, tone * k) if tone * k > 0.05 else c
        wood = T(w)
        Q(0, HW, 0, h).draw(d, fill=shade(w, 1.6 + tone * 0.3))          # the dark behind the planks
        for j, (b0, b1) in enumerate(((0.0, 8.8), (10.6, 19.0), (20.8, 28.6))):
            pc = (wood, lit(wood, 0.12), shade(wood, 0.1))[j]
            Q(0, HW, b0, b1).draw(d, fill=pc)
            Q(0, HW, b0, b0 + 1.5).draw(d, fill=lit(pc, 0.6))
            Q(0, HW, b1 - 1.3, b1).draw(d, fill=shade(pc, 0.5))
            g0 = (6.0, 17.0, 9.0)[j]
            stroke(d, [P(g0, b0 + 4.0), P(g0 + 12.0, b0 + 4.6), P(g0 + 18.0, b0 + 4.2)], 0.6, shade(pc, 0.4))
            if j == 1:
                x, y = P(27.0, b0 + 4.4)
                Ell(x, y, 1.6, 1.1).draw(d, fill=shade(pc, 0.6))
        # the brace, across the planks, nailed at both ends
        brace = T(lit(w, 0.05))
        Poly([P(7.0, 26.0), P(10.5, 26.0), P(33.0, 4.0), P(29.5, 4.0)]).draw(d, fill=shade(brace, 0.9))
        Poly([P(6.0, 25.0), P(9.5, 25.0), P(32.0, 3.0), P(28.5, 3.0)]).draw(d, fill=brace)
        stroke(d, [P(6.6, 24.4), P(28.9, 3.4)], 0.7, lit(brace, 0.55))
        # half a post at each end: a post stands where two cells meet
        post = T(shade(w, 0.25))
        for (a0, a1) in ((0.0, 3.4), (HW - 3.4, HW)):
            Q(a0, a1, 0.0, h).draw(d, fill=post)
        Q(0.0, 1.2, 0.0, h).draw(d, fill=lit(post, 0.4))
        Q(HW - 1.0, HW, 0.0, h).draw(d, fill=shade(post, 0.4))
        for (a, b) in ((7.8, 24.0), (30.6, 4.6), (1.8, 4.4), (1.8, 14.8), (1.8, 24.8), (HW - 1.8, 4.4), (HW - 1.8, 14.8),
                       (HW - 1.8, 24.8)):
            x, y = P(a, b)
            Ell(x, y, 0.95, 0.95).draw(d, fill=(82, 74, 86))
            Ell(x - 0.3, y - 0.3, 0.4, 0.4).draw(d, fill=(196, 196, 206))
    # the top: the planks' ends and the posts' heads, from above
    tc = lit(w, 0.2)
    for (v0, v1) in ((0.0, 0.3), (0.35, 0.65), (0.7, 1.0)):
        Poly([iso(0.0, v0, h), iso(1.0, v0, h), iso(1.0, v1, h), iso(0.0, v1, h)]).draw(d, fill=tc)
        stroke(d, [iso(0.02, v0 + 0.02, h), iso(0.98, v0 + 0.02, h)], 0.6, lit(tc, 0.5))
    for v in (0.3, 0.65):
        Poly([iso(0.0, v, h), iso(1.0, v, h), iso(1.0, v + 0.05, h), iso(0.0, v + 0.05, h)]).draw(d, fill=shade(w, 1.2))
    base_line(d, ink(shade(w, 1.2)))


# ---------------------------------------------------------------------------
# Props: standing on the ground, drawn on a transparent cell
# ---------------------------------------------------------------------------

# ---------------------------------------------------------------------------
# The natural props' kit (2026-12-10): what the trees, bushes, rocks, mushrooms and crystals are drawn with
# ---------------------------------------------------------------------------
#
# A prop is where the scenery has its personality, so it is drawn as the characters are, bold, inked and with
# volume, the light from the upper left:
# - a crown of leaves is clumps (`_crown`), each a scalloped oval (`_scalloped`: round bumps meeting in sharp notches)
#   laid from the bottom of the crown up as shingles lie, a cap of lit leaves on its upper left and its underside a
#   band of the deep tone over the lit top of the clump below; the clumps on the crown's lit side a step lighter than
#   those in its shade, the whole inked round its outline and nothing inked inside it (a seam round every clump made a
#   wood a field of broccoli at the MMO's zoom). A ball of one tone with marks on it read as a flat disc in a wood;
# - a trunk (`_trunk`) flares into roots at its foot and forks into limbs that reach up into the crown, lit down its
#   left, shaded down its right, its bark in a few strokes and a knot;
# - a rock (`_facet_rock`) is a chunk of a few straight facets, its top lit, its left face its own tone, its right in
#   shade, a ridge line between them, where the old boulder was a grey ellipse;
# - a mushroom (`_shroom`) is fat, a stem with a skirt under a domed cap with big round spots on it;
# - a crystal (`_gem`) is a long point of three faces, lit, its own tone and dark, its tip faceted, a glint on it.
# The four variants of one differ by shape, size and a detail, never by colour alone. These are new helpers beside
# the old ones (`_boulder`, `tuft`, `pebble`), which the built props and the grounds still draw with.

def _scalloped(cx, cy, rx, ry, n=7, depth=0.14, turn=0.0, pointed=False):
    """A clump of leaves' outline: an oval whose edge is n round bumps meeting in sharp notches (or, `pointed`, n
    sharp points with round hollows between them, as a maple's leaves are)."""
    pts = []
    m = max(28, n * 9)
    for i in range(m):
        t = 2.0 * math.pi * i / m
        k = (1.0 - depth * abs(math.sin(n * t / 2.0 + turn)) if pointed else
             1.0 - depth + depth * abs(math.sin(n * t / 2.0 + turn)))
        pts.append((cx + math.cos(t) * rx * k, cy + math.sin(t) * ry * k))
    return Poly(pts)


def _ring(layer, col, lw):
    """The ink round a layer's whole silhouette, laid inside its edge (as `blob` inks a mass), `lw` before PROP_INK."""
    a = layer._img.getchannel("A")
    k = max(1, int(round(lw * PROP_INK * layer._s)))
    ring = ImageChops.subtract(a, a.filter(ImageFilter.MinFilter(2 * k + 1)))
    layer._img.paste(Image.new("RGBA", layer._img.size, tuple(col) + (255,)), (0, 0), ring)


def _fill_holes(layer, col):
    """Fill whatever a layer leaves clear but encloses (where three clumps of a crown meet round a gap) with `col`."""
    w, h = layer._img.size
    a = Image.new("L", (w + 2, h + 2), 0)
    a.paste(layer._img.getchannel("A").point(lambda v: 255 if v > 0 else 0), (1, 1))
    ImageDraw.floodfill(a, (0, 0), 128)
    holes = a.crop((1, 1, w + 1, h + 1)).point(lambda v: 255 if v == 0 else 0)
    layer._img.paste(Image.new("RGBA", layer._img.size, tuple(col) + (255,)), (0, 0), holes)


def _crown(d, clumps, col, lit_col=None, deep=None, line=None, lw=1.3, n=6, depth=0.2, cap=0.7, seams=False,
           tone_k=1.0, drop=0.24, extra=None, pointed=False):
    """A crown of leaves with volume: `clumps` (x, y, rx, ry[, bumps]), laid from the bottom of the crown up, each
    clump over the ones below it as shingles lie: a scalloped oval in the crown's tone (a step lighter on the crown's
    upper left, a step deeper on its lower right) with a cap of lit leaves on its upper left and its underside in the
    deep tone, a band `drop` of its height, which lies over the lit top of the clump below and is what gives the crown
    its depth; inked round its outline. `seams` would line each clump's underside too (off: in a wood they were
    texture). `pointed` gives the clumps points (a maple's leaves). `extra` draws on the crown's layer before its ink
    (fruit, blossom, a bird)."""
    lit_col = lit_col or lit(col, 1.1)
    deep = deep or shade(col, 1.7)
    shapes = [(c, _scalloped(c[0], c[1], c[2], c[3], n=n if len(c) < 5 else c[4], depth=depth, turn=0.37 * i,
                             pointed=pointed)) for i, c in enumerate(clumps)]
    x0 = min(c[0] - c[2] for c in clumps)
    x1 = max(c[0] + c[2] for c in clumps)
    y0 = min(c[1] - c[3] for c in clumps)
    y1 = max(c[1] + c[3] for c in clumps)
    mx, my, hw, hh = (x0 + x1) / 2.0, (y0 + y1) / 2.0, max(1.0, (x1 - x0) / 2.0), max(1.0, (y1 - y0) / 2.0)
    seam = mix(deep, ink(col), 0.45)
    mass = d.sub()
    # the crown's core, in the deep tone, so no notch between two clumps that touch is a hole through it
    def inner(c):
        return [(c[0] + math.cos(a) * c[2] * 0.7, c[1] + math.sin(a) * c[3] * 0.7) for a in (0.0, 1.57, 3.14, 4.71)]
    for i, a in enumerate(clumps):
        for b in clumps[i + 1:]:
            if math.hypot((a[0] - b[0]) / (a[2] + b[2]), (a[1] - b[1]) / (a[3] + b[3])) < 0.8:
                Poly(_hull(inner(a) + inner(b))).draw(mass, fill=deep)
    for (c, s) in shapes:
        s.draw(mass, fill=deep)
    _fill_holes(mass, deep)
    for (c, s) in sorted(shapes, key=lambda cs: (-(cs[0][1] + cs[0][3] * 0.3), -cs[0][0])):
        x, y, rx, ry = c[:4]
        k = n if len(c) < 5 else c[4]
        p = max(-1.0, min(1.0, ((x - mx) / hw * 0.6 + (y - my) / hh * 0.7)))
        tone = mix(col, shade(col, 0.9), p * tone_k) if p > 0 else mix(col, lit(col, 0.5), -p * tone_k)
        m = mass.sub()
        s.draw(m, fill=(255, 255, 255))
        body = mass.sub()
        s.draw(body, fill=deep)
        s.shift(-rx * 0.05, -ry * drop).draw(body, fill=tone)
        _scalloped(x - rx * 0.24, y - ry * 0.3 - ry * drop * 0.5, rx * cap, ry * cap * 0.72, n=max(4, k - 1),
                   depth=depth * 1.1, turn=0.9, pointed=pointed).draw(
            body, fill=mix(lit(tone, 0.85), lit_col, max(0.0, -p) * 0.6))
        mass.merge(body, clip=m)
        if seams:
            stroke(mass, s.pts[: len(s.pts) // 2 + 1], 0.6, seam)
    if extra:
        extra(mass)
    _ring(mass, line or ink(deep), lw)
    d.merge(mass)


def _trunk(d, x, foot, top, w, col, lean=0.0, limbs=(), roots=3, knot=None, lw=1.15, lit_k=0.45, bark=True):
    """A trunk with character: flaring into `roots` roots at its foot, narrowing and leaning `lean` to its top, lit
    down its left and in shade down its right, a few strokes of bark and a knot at `knot` (a height up it); `limbs`
    (x, y, width) are where branches it forks into end, up in the crown. Inked as one mass."""
    wt = w * 0.62
    tx = x + lean
    body = [Poly([(x - w * 1.18, foot + 0.6), (x - w * 0.92, foot - 3.5), (tx - wt, top), (tx + wt, top),
                  (x + w * 0.92, foot - 3.5), (x + w * 1.18, foot + 0.6), (x, foot + 1.6)])]
    spread = (-1.0, 1.0, -0.35, 0.45)[:roots]
    for k, s in enumerate(spread):
        rx = x + s * w * (2.3 if abs(s) > 0.5 else 1.6)
        body.append(Limb([(x + s * w * 0.5, foot - 4.0), (x + s * w * 1.3, foot - 0.6), (rx, foot + 1.4 - abs(s) * 0.6)],
                         [w * 0.42, w * 0.3, w * 0.16], cap=True))
    for (lx, ly, lw_) in limbs:
        sx = tx + (lx - tx) * 0.12
        body.append(Limb([(sx, top + (foot - top) * 0.18), ((sx + lx) / 2.0 + (lx - sx) * 0.08, (top + ly) / 2.0 + 1.5), (lx, ly)],
                         [lw_, lw_ * 0.8, lw_ * 0.5], cap=True))
    lay = d.sub()
    for s in body:
        s.draw(lay, fill=col)
    sh = lay.sub()
    for s in body:
        s.draw(sh, fill=shade(col, 1.0))
    for s in body:
        s.shift(-w * 0.62, 0.0).draw(sh, fill=CLEAR)
    lay.merge(sh)
    m = lay.sub()
    for s in body:
        s.draw(m, fill=(255, 255, 255))
    hl = lay.sub()
    stroke(hl, [(x - w * 0.5, foot - 2.0), (tx - wt * 0.45, top + 1.5)], w * 0.36, lit(col, lit_k))
    lay.merge(hl, clip=m)
    if bark:
        for (a, b, dx) in ((0.12, 0.45, -0.1), (0.4, 0.78, 0.32), (0.6, 0.9, -0.3)):
            ya, yb = foot - (foot - top) * a, foot - (foot - top) * b
            xa, xb = x + lean * a + dx * w, x + lean * b + dx * w * 0.8
            stroke(lay, [(xa, ya), ((xa + xb) / 2.0 + 0.4, (ya + yb) / 2.0), (xb, yb)], 0.55, shade(col, 1.7))
    if knot is not None:
        ky = foot - knot
        kx = x + lean * (knot / max(1.0, foot - top)) + w * 0.12
        Ell(kx, ky, w * 0.34, w * 0.42).draw(lay, fill=shade(col, 2.2))
        Ell(kx + w * 0.06, ky + w * 0.08, w * 0.2, w * 0.24).draw(lay, fill=shade(col, 3.0))
        stroke(lay, arc_pts(kx, ky, w * 0.4, w * 0.48, 200, 330, 6), 0.5, lit(col, 0.5))
    _ring(lay, ink(shade(col, 0.6)), lw)
    d.merge(lay)


def _facet_rock(d, cx, foot, w, h, col, seed, lw=1.2, moss=None, snow=None, lean=0.0, crack=True, top_k=0.55,
                tone=None):
    """A chunky rock in facets: a silhouette of a few straight runs `w` either side of `cx` and `h` tall standing on
    `foot`, its top facet lit, its left face its own tone, its right in shade, a ridge line between them and an
    edge down from where the ridge turns, a crack; moss or snow lying on its top. Returns (silhouette, top facet)."""
    rr = random.Random(seed)
    j = lambda a: rr.uniform(-a, a)
    # the silhouette, clockwise from the left foot: a squat polygon of eight to ten corners
    apex = (cx - w * 0.12 + lean + j(w * 0.12), foot - h)
    sil = [(cx - w, foot - 0.5), (cx - w * 1.02 + j(0.8), foot - h * (0.42 + j(0.08))),
           (cx - w * 0.64 + j(1.0), foot - h * (0.86 + j(0.06))), apex,
           (cx + w * 0.38 + lean * 0.6 + j(1.0), foot - h * (0.93 + j(0.05))),
           (cx + w * 0.88 + j(0.8), foot - h * (0.58 + j(0.08))), (cx + w, foot - 0.8),
           (cx + w * 0.5, foot + 1.2), (cx - w * 0.3, foot + 1.4)]
    shape = Poly(sil)
    # the ridge: where the top turns down into the faces; the edge between the lit face and the shaded one
    r0 = (cx - w * 0.98, foot - h * 0.44)
    turn = (cx + w * 0.06 + lean * 0.5 + j(w * 0.1), foot - h * (0.56 + j(0.06)))
    r1 = (cx + w * 0.9, foot - h * 0.56)
    top_f = Poly([sil[1], sil[2], sil[3], sil[4], sil[5], r1, turn, r0])
    right_f = Poly([turn, r1, sil[5], sil[6], sil[7], (turn[0] + w * 0.08, foot + 1.3)])
    lay = d.sub()
    tone = tone or col
    shape.draw(lay, fill=tone)
    m = lay.sub()
    shape.draw(m, fill=(255, 255, 255))
    fl = lay.sub()
    top_f.draw(fl, fill=lit(tone, top_k))
    right_f.draw(fl, fill=shade(tone, 1.0))
    # a smaller facet on the top, lit brighter (where the sun catches it), and one at the shaded face's foot
    fx, fy = (sil[2][0] + sil[3][0] + turn[0]) / 3.0, (sil[2][1] + sil[3][1] + turn[1]) / 3.0
    Poly([sil[2], sil[3], (fx + w * 0.1, fy + h * 0.06), (fx - w * 0.2, fy + h * 0.1)]).draw(fl, fill=lit(tone, top_k + 0.4))
    Poly([(turn[0] + w * 0.4, foot - h * 0.2), sil[6], sil[7], (turn[0] + w * 0.25, foot + 1.2)]).draw(fl, fill=shade(tone, 1.5))
    lay.merge(fl, clip=m)
    edge = shade(tone, 1.9)
    stroke(lay, [r0, turn, r1], 0.7, edge)
    stroke(lay, [turn, (turn[0] + w * 0.08, foot + 1.3)], 0.7, edge)
    if crack:
        a = (cx - w * 0.5 + j(2), foot - h * 0.36)
        stroke(lay, [a, (a[0] + w * 0.18, a[1] + h * 0.14), (a[0] + w * 0.1, a[1] + h * 0.3)], 0.55, edge)
    if moss or snow:
        lid = mass_on_top = Poly([(sil[1][0] + 0.6, sil[1][1] + 1.0), sil[2], sil[3], sil[4],
                                  (sil[4][0] + w * 0.12, sil[4][1] + h * 0.12)] +
                                 [(turn[0] + w * 0.2 * math.sin(k * 1.7), turn[1] - h * 0.18 + 1.6 * math.sin(k * 2.3))
                                  for k in range(3)] + [(cx - w * 0.62, foot - h * 0.58)])
        mo = lay.sub()
        c = moss or snow
        lid.draw(mo, fill=c)
        lid.shift(1.2, 1.4).draw(mo, fill=lit(c, 0.6) if snow else lit(c, 0.35))
        lay.merge(mo, clip=m)
    _ring(lay, ink(shade(tone, 0.8)), lw)
    d.merge(lay)
    return shape, top_f


def _shroom(d, x, foot, cap_rx, cap_ry, stem_w, stem_h, cap, spot_col, stem_col=(250, 236, 206), skirt=True,
            spots_at=((-0.42, -0.5, 0.2), (0.15, -0.72, 0.17), (0.5, -0.3, 0.14), (-0.08, -0.22, 0.12)),
            lean=0.0, lw=1.15):
    """A fat mushroom: a stem that swells toward its foot, a skirt round it under the cap, a domed cap `cap_rx`
    either side and `cap_ry` tall with its gills showing under its brim, big round spots (`spots_at`: where on the
    cap as fractions of its width and height, and how big), lit along its upper left. Inked as one mass."""
    cx = x + lean
    brim_y = foot - stem_h
    lay = d.sub()
    stem = Poly([(x - stem_w * 1.15, foot), (x - stem_w * 0.95, foot - stem_h * 0.4), (cx - stem_w * 0.78, brim_y + 1.0),
                 (cx + stem_w * 0.78, brim_y + 1.0), (x + stem_w * 0.95, foot - stem_h * 0.4), (x + stem_w * 1.15, foot),
                 (x, foot + 1.4)])
    cel(lay, stem, stem_col, sh=(stem_w * 0.7, 0.0), hi=(stem_w * 0.25, 0.0), hi_tone=lit(stem_col, 0.6), line=False)
    if skirt:
        sy = brim_y + stem_h * 0.3
        sk = Poly(arc_pts(cx - (cx - x) * 0.3, sy, stem_w * 1.55, stem_w * 0.55, 0, 180, 10) +
                  arc_pts(cx - (cx - x) * 0.3, sy - 1.6, stem_w * 1.05, stem_w * 0.4, 180, 0, 8))
        cel(lay, sk, stem_col, sh=(0.8, 0.8), tone=shade(stem_col, 0.9), line=True, line_color=shade(stem_col, 1.8), lw=0.5)
    # the gills: the underside of the cap, a band under its brim
    Ell(cx, brim_y + 0.5, cap_rx * 0.86, cap_ry * 0.2).draw(lay, fill=shade(stem_col, 1.3))
    for k in range(-3, 4):
        stroke(lay, [(cx + k * cap_rx * 0.11, brim_y - 0.2), (cx + k * cap_rx * 0.16, brim_y + cap_ry * 0.17)], 0.4,
               shade(stem_col, 2.0))
    dome = Poly(arc_pts(cx, brim_y, cap_rx, cap_ry, 180, 360, 26) + arc_pts(cx, brim_y, cap_rx, cap_ry * 0.17, 0, 180, 12)[1:-1])
    regions = [(Ell(cx + u * cap_rx, brim_y + v * cap_ry, s * cap_rx, s * cap_rx * 0.78), spot_col) for (u, v, s) in spots_at]
    cel(lay, dome, cap, sh=(cap_rx * 0.2, cap_ry * 0.16), hi=(cap_rx * 0.08, cap_ry * 0.08), hi_tone=lit(cap, 0.7),
        regions=regions, line=False)
    # a shine on the cap's upper left
    Ell(cx - cap_rx * 0.5, brim_y - cap_ry * 0.66, cap_rx * 0.14, cap_ry * 0.1).draw(lay, fill=lit(cap, 1.6))
    _ring(lay, ink(shade(cap, 0.6)), lw)
    d.merge(lay)


def _gem(d, x, y, ang, ln, w, col, lw=1.0, glint=False):
    """A crystal from its foot (x, y) along `ang`, `ln` long and `w` across: three long faces seen side on (lit, its
    own tone, dark), its tip a point of three facets, a lit edge down it, a glint at its tip."""
    hw = w * 0.5
    body = [(0.0, -hw), (ln * 0.74, -hw), (ln, -hw * 0.05), (ln * 0.74, hw), (0.0, hw)]
    lay = d.sub()
    Poly(xform(body, x, y, ang)).draw(lay, fill=col)
    Poly(xform([(0.0, -hw), (ln * 0.74, -hw), (ln * 0.84, -hw * 0.2), (0.0, -hw * 0.3)], x, y, ang)).draw(lay, fill=lit(col, 0.7))
    Poly(xform([(0.0, hw * 0.32), (ln * 0.8, hw * 0.24), (ln, -hw * 0.05), (ln * 0.74, hw), (0.0, hw)], x, y, ang)).draw(
        lay, fill=shade(col, 1.25))
    Poly(xform([(ln * 0.74, -hw), (ln, -hw * 0.05), (ln * 0.84, -hw * 0.2)], x, y, ang)).draw(lay, fill=lit(col, 1.5))
    stroke(lay, xform([(ln * 0.06, -hw * 0.62), (ln * 0.7, -hw * 0.62)], x, y, ang), max(0.6, w * 0.1), lit(col, 1.6))
    stroke(lay, xform([(0.0, hw * 0.3), (ln * 0.8, hw * 0.24)], x, y, ang), 0.45, shade(col, 0.6))
    _ring(lay, ink(shade(col, 0.5)), lw)
    d.merge(lay)
    if glint:
        tx, ty = xform([(ln * 0.86, -hw * 0.3)], x, y, ang)[0]
        sparkle(d, tx, ty, 2.6, (255, 255, 255))


# ---------------------------------------------------------------------------
# The built props' kit (2026-12-10): what the made things are drawn with (the towns' street furniture, the shops',
# taverns' and banks' insides, the wilds' camps and ruins, the zones' machines)
# ---------------------------------------------------------------------------
#
# A made thing is drawn as the natural props are, with volume, and inked heavier round its whole outline: its parts go on
# one layer, each in its own fills with at most a thin line inside, and `_done` inks the layer's whole silhouette once (as
# `_ring` does a crown), so a lamp of six parts reads as one thing at the figure's weight beside it. The light is from the
# upper left, so:
# - a box (`_vbox`) stands corner on, its top lit, its left face its own tone, its right in shade, a bevel of light along
#   its top's two front edges and down its front corner, and a band of shade at its foot;
# - a drum (`_vcyl`, a column, a barrel, a pot) is lit down its left, in shade down its right and deeper at its edge, a
#   line of shine on its lit side, its top an ellipse a step lighter;
# - stone is chipped at its edges (`_chip`) and cracked with the crack's far lip lit (`_crack2`); wood has grain
#   (`_grain`) and nails with a glint (`_nail`); metal a glint (`_glint`);
# - fire is three tones and a white heart, inked (`_blaze`), and what burns or glows lays its warmth on what is beside it
#   (`_warmth`, a soft light drawn over the inked thing, its rings too faint for the characters' contour to ring).
# These are new helpers beside the old (`_iso_box`, `_post`, `_barrel`, `_crate`, `_sack`...), which the blocks and a few
# props still draw with: changing those would move other families' cells.

def _done(d, lay, col, lw=1.2, rim=1.0):
    """Light a made thing's layer along its whole upper left edge and shade it along its lower right (`_rim`), ink it
    round its whole outline (`lw` before PROP_INK) and lay it on the cell."""
    if rim:
        _rim(lay, rim)
    _ring(lay, col, lw)
    d.merge(lay)


def _rim(lay, k=1.0, width=4.0):
    """The light along a made thing's edges, whatever its parts: a band `width` pixels in from its outline on the side
    toward the light (upper left) lifted toward a warm white, and on the side away from it (lower right) laid in a violet
    shade, as a cel-shaded figure's rim is; the ring of ink then covers the outer part of each. It is what makes a stack
    of parts read as one solid at the game's size."""
    a = lay._img.getchannel("A").point(lambda v: 255 if v > 96 else 0)
    w = max(1, int(round(width * lay._s)))
    lit_band = ImageChops.subtract(a, ImageChops.offset(a, w, w))
    dark_band = ImageChops.subtract(a, ImageChops.offset(a, -w, -w))
    img = lay._img
    hi = Image.new("RGBA", img.size, (255, 248, 226, 255))
    lo = Image.new("RGBA", img.size, (44, 26, 72, 255))
    img.paste(Image.blend(img, hi, min(0.85, 0.4 * k)), (0, 0), lit_band)
    img.paste(Image.blend(img, lo, min(0.7, 0.3 * k)), (0, 0), dark_band)


def _vbox(d, u0, u1, v0, v1, z0, z1, col, top=None, tones=(0.1, 1.5), bevel=0.75, foot=True, line=None, lw=0.5):
    """A box corner on with volume: its top lit (or `top`), its left face its tone, its right in shade, a bevel of light
    along the top's two front edges and down its front corner, a band of shade at the foot of each face, a thin line
    round its faces (`line`, or none). Returns (Tp, L, R) as `_iso_box` does: points on its top, left face and right
    face, each fn(s, t)."""
    A, B, C, D = iso(u0, v1, z1), iso(u1, v1, z1), iso(u1, v0, z1), iso(u0, v0, z1)
    A0, B0, C0 = iso(u0, v1, z0), iso(u1, v1, z0), iso(u1, v0, z0)
    lt, rt = [t if isinstance(t, tuple) else shade(col, t) for t in tones]
    tp = top or lit(col, 0.55)
    Poly([A, B, B0, A0]).draw(d, fill=lt)
    Poly([B, C, C0, B0]).draw(d, fill=rt)
    h = z1 - z0
    if foot and h > 5:
        k = min(0.32, 2.6 / h)
        Poly([iso(u0, v1, z0 + h * k), iso(u1, v1, z0 + h * k), B0, A0]).draw(d, fill=shade(lt, 0.55))
        Poly([iso(u1, v1, z0 + h * k), iso(u1, v0, z0 + h * k), C0, B0]).draw(d, fill=shade(rt, 0.45))
    Poly([A, B, C, D]).draw(d, fill=tp)
    if bevel:
        stroke(d, [A, B, C], 0.85, lit(tp, bevel))
        stroke(d, [B, (B0[0], B0[1] - 1.0)], 0.55, lit(lt, 0.5))
    if line:
        stroke(d, [B, B0], lw, line)
        stroke(d, [A, B, C], lw, line)

    def L(s, t):
        return iso(u0 + s * (u1 - u0), v1, z1 - t * (z1 - z0))

    def R(s, t):
        return iso(u1, v1 - s * (v1 - v0), z1 - t * (z1 - z0))

    def Tp(s, t):
        return iso(u0 + s * (u1 - u0), v0 + t * (v1 - v0), z1)
    return Tp, L, R


def _cyl_bands(d, shape, x, rx, col, lit_k=0.55, sh_k=1.4, shine=True, tones=None):
    """A drum's shading clipped to its shape: lit down its left, its own tone, in shade down its right and deeper at
    its edge, a line of shine on its lit side. `tones` (lit, shade, deep) gives the three outright (marble's shade is
    lilac, which `shade` of a near white isn't)."""
    lt, sh, dp = tones or (lit(col, lit_k), shade(col, sh_k), shade(col, sh_k + 0.8))

    def bands(layer):
        Poly([(x - rx - 2, -40), (x - rx * 0.42, -40), (x - rx * 0.42, 200), (x - rx - 2, 200)]).draw(layer, fill=lt)
        Poly([(x + rx * 0.12, -40), (x + rx + 2, -40), (x + rx + 2, 200), (x + rx * 0.12, 200)]).draw(layer, fill=sh)
        Poly([(x + rx * 0.64, -40), (x + rx + 2, -40), (x + rx + 2, 200), (x + rx * 0.64, 200)]).draw(layer, fill=dp)
        if shine:
            Poly([(x - rx * 0.7, -40), (x - rx * 0.56, -40), (x - rx * 0.56, 200), (x - rx * 0.7, 200)]).draw(
                layer, fill=lit(col, lit_k + 0.55))
    clipped(d, shape, bands)


def _vcyl(d, x, foot, rx, h, col, ry=None, top=None, lit_k=0.55, sh_k=1.4, shine=True, cap=True, tones=None):
    """A drum standing on (x, foot), `rx` either side and `h` tall, shaded as `_cyl_bands`, its top an ellipse a step
    lighter (or `top`) unless `cap` is off. Returns its outline."""
    ry = rx * 0.42 if ry is None else ry
    body = Poly([(x - rx, foot - h)] + arc_pts(x, foot, rx, ry, 180, 0, 20) + [(x + rx, foot - h)] +
                arc_pts(x, foot - h, rx, ry, 0, -180, 20)[1:-1])
    body.draw(d, fill=col)
    _cyl_bands(d, body, x, rx, col, lit_k, sh_k, shine, tones)
    if cap:
        Ell(x, foot - h, rx, ry).draw(d, fill=top or lit(col, 0.6))
    return body


def _chip(d, x, y, k, col, flip=1.0):
    """A chip knocked out of an edge of stone at (x, y): a notch in shade with its lower lip lit."""
    Poly([(x, y), (x + 2.4 * k * flip, y + 0.2 * k), (x + 1.0 * k * flip, y + 1.9 * k)]).draw(d, fill=shade(col, 1.35))
    stroke(d, [(x + 1.0 * k * flip, y + 1.9 * k), (x + 2.4 * k * flip, y + 0.2 * k)], 0.5 * k, lit(col, 0.7))


def _crack2(d, pts, col, w=0.7, lip=True):
    """A crack in stone: a dark line, its far lip lit a step below it."""
    stroke(d, pts, w, shade(col, 2.0))
    if lip:
        stroke(d, [(x + 0.55, y + 0.65) for (x, y) in pts], w * 0.6, lit(col, 0.65))


def _nail(d, x, y, k=1.0, col=(92, 88, 106)):
    """A nail's head with a glint."""
    Ell(x, y, 0.95 * k, 0.85 * k).draw(d, fill=col)
    Ell(x - 0.3 * k, y - 0.3 * k, 0.38 * k, 0.34 * k).draw(d, fill=lit(col, 1.6))


def _grain(d, p0, p1, col, wob=0.6, w=0.42, n=6, phase=0.0):
    """A line of wood's grain from p0 to p1, wavering a little."""
    (x0, y0), (x1, y1) = p0, p1
    ln = math.hypot(x1 - x0, y1 - y0) or 1.0
    nx, ny = -(y1 - y0) / ln, (x1 - x0) / ln
    pts = []
    for i in range(n + 1):
        t = i / float(n)
        o = wob * math.sin(t * math.pi * 2.0 + phase)
        pts.append((x0 + (x1 - x0) * t + nx * o, y0 + (y1 - y0) * t + ny * o))
    stroke(d, pts, w, col)


def _glint(d, x, y, k=1.0, col=(255, 255, 255)):
    """A glint on metal or glass: a small four-pointed star."""
    sparkle(d, x, y, 1.9 * k, col)


def _warmth(d, x, y, rad, col=None, strength=0.7, squash=0.85):
    """The warmth of a light on what is beside it: soft rings of its colour, drawn over the inked thing (after `_done`),
    faint enough that the characters' contour doesn't ring them."""
    glow(d, x, y, rad, col or WINDOW_WARM, strength=min(0.85, strength), squash=squash)


# Marble's tones: its lit side warm white, its shade lilac and its deep a violet grey, as a cartoon paints white stone
# (`shade` of a near white is a grey that left a column flat)
MARBLE_TONES = ((255, 252, 244), (192, 184, 214), (150, 142, 184))
BLAZE = ((240, 88, 42), (255, 160, 52), (255, 236, 140))


def _blaze(d, x, y, w, h, sway=0.0, flip=1.0, colors=BLAZE, lw=0.9, core=True, sparks=()):
    """A fire standing on (x, y), `w` across and `h` tall: an inked outer tongue, a hotter middle, a pale heart and a
    white core; `sparks` (dx, dy, size) flying off it."""
    outer, mid, hot = colors
    cel(d, Poly(flame_pts(x, y, w, h, sway, flip)), outer, sh=None, line_color=ink(outer), lw=lw)
    Poly(flame_pts(x, y - h * 0.02, w * 0.66, h * 0.7, sway * 0.7, -flip)).draw(d, fill=mid)
    Poly(flame_pts(x, y - h * 0.04, w * 0.38, h * 0.42, sway * 0.45, flip)).draw(d, fill=hot)
    if core:
        Ell(x + sway * 0.05, y - h * 0.12, w * 0.12, h * 0.1).draw(d, fill=(255, 252, 226))
    for (dx, dy, s) in sparks:
        Ell(x + dx, y - dy, s, s).draw(d, fill=hot)


def _smoke(d, x, y, n=3, col=(196, 190, 196), a=92, k=1.0, lean=1.0):
    """A wisp of smoke rising from (x, y): a few puffs, each fainter and further over, translucent (unringed)."""
    lay = d.sub()
    for i in range(n):
        t = i / max(1.0, n - 1.0)
        Ell(x + lean * (1.6 * i + 1.2 * math.sin(i * 1.7)) * k, y - (3.4 + 4.0 * i) * k, (2.0 + 0.9 * i) * k,
            (1.6 + 0.7 * i) * k).draw(lay, fill=tuple(col) + (int(a * (1.0 - 0.45 * t)),))
    d.merge(lay)


def _fluted(d, x, foot, rx, top, col, ry=None, flutes=7, broken=None, lit_k=0.55, sh_k=1.45, tones=None):
    """A fluted shaft of stone standing on (x, foot) up to `top`: shaded as a drum, its flutes grooves (each in shade on
    its left wall and lit on its right, crowding toward its edges as round things' do). `broken`, the heights of its
    front lip across it as fractions (left to right), breaks it off there, the fracture a lit face over it. Returns its
    outline."""
    ry = rx * 0.42 if ry is None else ry
    if broken:
        n = len(broken)
        lip = [(x - rx + 2 * rx * i / float(n - 1), top + broken[i]) for i in range(n)]
        body = Poly([(x - rx, lip[0][1])] + arc_pts(x, foot, rx, ry, 180, 0, 20) + list(reversed(lip)))
        # the fracture: the shaft's section, lit, showing over the lip
        sect = Ell(x, top + 0.5, rx, ry)
        cel(d, sect, lit(col, 0.75), sh=(-rx * 0.25, -ry * 0.4), tone=lit(col, 0.35), line=False)
        stroke(d, arc_pts(x, top + 0.5, rx * 0.55, ry * 0.5, 200, 330, 6), 0.5, shade(col, 0.6))
    else:
        body = Poly([(x - rx, top)] + arc_pts(x, foot, rx, ry, 180, 0, 20) + [(x + rx, top)])
    body.draw(d, fill=col)
    _cyl_bands(d, body, x, rx, col, lit_k, sh_k, shine=False, tones=tones)
    lt, sh, dp = tones or (lit(col, lit_k), shade(col, sh_k), shade(col, sh_k + 0.8))

    def grooves(layer):
        for i in range(1, flutes):
            a = math.pi * i / flutes
            fx = x - rx * math.cos(a)
            right = fx > x + rx * 0.1
            dark = shade(dp, 0.5) if right else mix(col, sh, 0.75)
            wd = 0.85 * (0.5 + 0.5 * math.sin(a))
            stroke(layer, [(fx, top - 4), (fx, foot + ry * math.sin(a) - 0.6)], wd, dark)
            if not right:
                stroke(layer, [(fx + wd * 0.5 + 0.3, top - 4), (fx + wd * 0.5 + 0.3, foot + ry * math.sin(a) - 0.6)], 0.5,
                       lit(lt, 0.4))
    clipped(d, body, grooves)
    return body


def _ivy(d, pts, leaves, col=(84, 160, 82)):
    """Ivy: its stem through `pts`, leaves (x, y, angle) on it, each lit on its upper half."""
    stroke(d, pts, 0.9, shade(col, 1.3))
    for (x, y, a) in leaves:
        leaf(d, x, y, a, 5.6, 3.6, col, vein=False)
        Ell(x + math.cos(math.radians(a)) * 2.0 - 0.4, y + math.sin(math.radians(a)) * 2.0 - 0.6, 1.0, 0.7).draw(
            d, fill=lit(col, 0.9))


def _moss_on(d, parts, col=(112, 170, 96)):
    """A cushion of moss: a blob of its parts, lit on top, inked lightly."""
    blob(d, parts, col, sh=(0.9, 0.9), lw=0.6, line_color=shade(col, 1.6))


def _tree(d, f, r):
    """A round Henesys tree with volume: a trunk flaring into roots and forking up into a crown of leafy clumps, each
    lit on its upper left and falling into deep green on its lower right (`_crown`). Four shapes: a broad round
    crown, a tall one in blossom, a wide low one hung with apples, and a lopsided one on a forked trunk."""
    shadow(d, 40, 94, 23, 8)
    if f == 0:
        _trunk(d, 40, 96, 60, 4.2, BARK, lean=0.5, limbs=((29, 50, 2.0), (52, 47, 2.0)), knot=18)
        clumps = [(40, 21, 15, 12, 7), (26, 35, 15, 13, 7), (54, 34, 15, 13, 7),
                  (23, 50, 13, 10, 6), (57, 49, 13, 10, 6), (40, 50, 18, 12, 8)]
    elif f == 1:
        _trunk(d, 40, 96, 62, 3.8, BARK, lean=-0.6, limbs=((32, 48, 1.8), (49, 45, 1.8)))
        clumps = [(40, 16, 11, 9, 6), (31, 28, 13, 11, 6), (50, 27, 13, 11, 6),
                  (27, 44, 13, 10, 6), (53, 43, 13, 10, 6), (40, 51, 15, 10, 7)]
    elif f == 2:
        _trunk(d, 40, 96, 64, 4.6, BARK, lean=0.3, limbs=((24, 56, 2.0), (56, 54, 2.0)), roots=4)
        clumps = [(36, 28, 15, 12, 7), (52, 29, 14, 11, 7), (21, 43, 14, 11, 6), (59, 43, 14, 11, 6),
                  (16, 55, 9, 7, 5), (64, 54, 9, 7, 5), (31, 54, 15, 10, 7), (50, 55, 15, 10, 7)]
    else:
        _trunk(d, 41, 96, 68, 4.0, BARK, lean=-2.0, limbs=((26, 44, 2.4), (55, 52, 2.0), (36, 36, 1.8)), knot=14)
        clumps = [(30, 18, 13, 11, 7), (19, 33, 12, 10, 6), (40, 31, 14, 11, 7), (27, 45, 15, 11, 7),
                  (58, 43, 12, 10, 6), (64, 53, 8, 7, 5), (52, 55, 12, 8, 6)]

    def fruit(L):
        if f == 1:      # blossom, a few clusters, white with a pink heart
            for (x, y) in ((30, 23), (48, 30), (24, 44), (56, 41), (38, 49), (44, 15)):
                for (dx, dy) in ((-1.4, 0.2), (1.2, -0.6), (0.2, 1.1)):
                    Ell(x + dx, y + dy, 1.3, 1.1).draw(L, fill=(255, 238, 244))
                Ell(x, y, 0.6, 0.55).draw(L, fill=(244, 132, 168))
        elif f == 2:    # apples, hanging under the clumps
            for (x, y) in ((27, 47), (50, 36), (42, 59), (60, 56), (18, 58)):
                cel(L, Ell(x, y, 2.5, 2.4), (226, 52, 58), sh=(0.7, 0.6), tone=(166, 30, 52), line=True,
                    line_color=(110, 22, 40), lw=0.5)
                Ell(x - 0.8, y - 0.8, 0.75, 0.6).draw(L, fill=(255, 214, 210))
                stroke(L, [(x + 0.2, y - 2.2), (x + 0.8, y - 3.6)], 0.5, (96, 62, 40))
    _crown(d, clumps, LEAF, extra=fruit if f in (1, 2) else None)


def _bush(d, f, r):
    """A shrub about knee high: a mound of a few big soft clumps with volume (`_crown`: each lit on its upper left, its
    underside deep where it lies over the one below), its edge only gently scalloped, since a thicket is a row of them
    and a busy edge made one a texture. A round mound in pink flower, a long low one in yellow flower, a tall one hung
    with red berries, and a lopsided one, plain."""
    col = mix(LEAF, (80, 176, 84), 0.5)
    if f == 0:
        shadow(d, 40, 94, 20, 7)
        clumps = [(40, 70, 14, 11, 7), (26, 79, 13, 10, 7), (54, 79, 13, 10, 7), (40, 85, 18, 9, 8)]
    elif f == 1:
        shadow(d, 40, 94, 23, 6.5)
        clumps = [(33, 75, 13, 9, 7), (48, 74, 13, 9, 7), (24, 83, 10, 8, 6), (56, 82, 10, 8, 6), (40, 86, 16, 8, 8)]
    elif f == 2:
        shadow(d, 40, 94, 18, 7)
        clumps = [(40, 62, 12, 10, 7), (30, 73, 13, 10, 7), (50, 72, 13, 10, 7), (40, 84, 17, 10, 8)]
    else:
        shadow(d, 40, 94, 20, 7)
        clumps = [(34, 71, 14, 11, 7), (51, 78, 12, 9, 7), (26, 83, 11, 8, 6), (42, 86, 17, 8, 8)]

    def flowers(L):
        if f == 0:
            for (x, y) in ((33, 68), (45, 72), (52, 80), (36, 83), (27, 77), (44, 87)):
                bloom(L, x, y, FLOWER_PINK, 0.95, center=(255, 232, 120))
        elif f == 1:
            for (x, y) in ((30, 73), (44, 71), (53, 77), (38, 82), (23, 81), (60, 82)):
                bloom(L, x, y, FLOWER_YELLOW, 0.95, center=(255, 150, 70))
        elif f == 2:
            for (x, y) in ((34, 62), (45, 61), (29, 72), (51, 70), (38, 76), (45, 82), (33, 86), (54, 86)):
                cel(L, Ell(x, y, 1.9, 1.8), (220, 46, 86), sh=(0.5, 0.5), tone=(158, 26, 70), line=True,
                    line_color=(104, 16, 50), lw=0.45)
                Ell(x - 0.6, y - 0.6, 0.6, 0.5).draw(L, fill=(255, 210, 220))
    _crown(d, clumps, col, depth=0.1, drop=0.2, seams=False, extra=flowers if f < 3 else None)


def _boulder(cx, cy, rx, ry, seed):
    rr = random.Random(seed)
    pts = []
    for i in range(14):
        a = math.radians(180 + i * 360.0 / 14)
        k = rr.uniform(0.9, 1.05)
        y = cy + math.sin(a) * ry * k
        pts.append((cx + math.cos(a) * rx * k, min(y, cy + ry * 0.55)))
    return Poly(pts)


def _rock(d, f, r):
    """Rocks in chunky facets (`_facet_rock`): a lit top, a face of its own grey and one in shade. One big boulder, one
    with moss on its top and a small one beside it, a tall slab leaning with a pebble at its foot, and a heap of
    three."""
    moss = mix(MOSS, LEAF, 0.45)
    if f == 0:
        shadow(d, 40, 94, 19, 6.5)
        _facet_rock(d, 40, 92.5, 15, 22, ROCK, 11)
    elif f == 1:
        shadow(d, 40, 94, 20, 6.5)
        _facet_rock(d, 36, 92, 13, 17, ROCK, 12, moss=moss)
        _facet_rock(d, 53, 94, 6.5, 8, ROCK, 13, crack=False)
    elif f == 2:
        shadow(d, 40, 94, 17, 6.5)
        _facet_rock(d, 42, 92.5, 10, 27, ROCK, 14, lean=3.0)
        _facet_rock(d, 27, 94.5, 5.5, 6.5, ROCK, 15, crack=False)
    else:
        shadow(d, 40, 94, 21, 7)
        _facet_rock(d, 33, 91, 9.5, 13, ROCK, 16)
        _facet_rock(d, 49, 92, 9, 11, ROCK, 17, crack=False)
        _facet_rock(d, 40, 95.5, 7.5, 8, ROCK, 18, crack=False)


def _mushroom(d, f, r):
    """A giant mushroom, fat and spotted (`_shroom`), a shape each: a fat one in orange, a red toadstool with white
    spots and a little one at its foot, a tall blue one with a smaller one leaning beside it, and a broad flat green
    cap. Their brims are smooth and they have no faces: the Wildwood's Sporeling is the one with a wavy violet brim,
    feet and a face."""
    stem = (250, 236, 206)
    if f == 0:
        shadow(d, 40, 94, 19, 7)
        _shroom(d, 40, 95, 25, 27, 7.0, 25, (255, 146, 52), (255, 226, 168))
    elif f == 1:
        shadow(d, 40, 94, 20, 7)
        _shroom(d, 57, 96.5, 9, 8.5, 3.0, 10, (236, 64, 64), (255, 250, 246), skirt=False,
                spots_at=((-0.4, -0.5, 0.24), (0.3, -0.6, 0.18)))
        _shroom(d, 36, 95, 22, 24, 6.2, 26, (236, 64, 64), (255, 250, 246),
                spots_at=((-0.48, -0.42, 0.2), (0.06, -0.78, 0.18), (0.5, -0.36, 0.17), (-0.1, -0.28, 0.12),
                          (0.3, -0.12, 0.1), (-0.66, -0.12, 0.1)))
    elif f == 2:
        shadow(d, 40, 94, 18, 7)
        _shroom(d, 26, 96, 11, 11, 3.2, 15, (96, 160, 255), (228, 240, 255), lean=-3.0, skirt=False,
                spots_at=((-0.4, -0.5, 0.22), (0.3, -0.62, 0.18)))
        _shroom(d, 44, 95, 18, 22, 5.4, 32, (96, 160, 255), (228, 240, 255),
                spots_at=((-0.42, -0.5, 0.2), (0.18, -0.74, 0.17), (0.5, -0.3, 0.15), (-0.08, -0.22, 0.12)))
    else:
        shadow(d, 40, 94, 22, 7)
        _shroom(d, 40, 95, 27, 17, 6.6, 19, (104, 196, 88), (232, 250, 196),
                spots_at=((-0.5, -0.46, 0.17), (0.0, -0.72, 0.16), (0.5, -0.42, 0.15), (-0.2, -0.2, 0.11),
                          (0.3, -0.16, 0.1)))


def _palm(d, f, r):
    """A palm on the beach: a ringed trunk curving up and over, a crown of broad fronds arching out and hanging at
    their tips (`_frond`), lit on top and in shade under, their lower edges cut into leaflets, coconuts in its heart.
    A tall one leaning right, another leaning left, a short one heavy with coconuts, and an old one, one of its fronds
    dead, brown and hanging."""
    lean = (1, -1, 1, -1)[f]
    tall = (1.0, 0.95, 0.74, 0.9)[f]
    bark = (190, 138, 86)
    top_y = 96 - 70 * tall
    top_x = 40 + lean * (10 if f != 2 else 7)
    shadow(d, 40 + lean * 6, 94, 22, 7)
    trunk_pts = [(40, 96)] + [(40 + (top_x - 40) * (t ** 1.7), 96 - (96 - top_y) * t) for t in (0.3, 0.55, 0.8, 1.0)]
    widths = [4.4, 4.0, 3.6, 3.2, 2.8]
    lay = d.sub()
    cel(lay, Limb(trunk_pts, widths, cap=False), bark, sh=(1.8, 0.0), line=False)
    for k in range(1, 10):
        t = k / 10.0
        i = min(3, int(t * 4))
        u = t * 4 - i
        x = trunk_pts[i][0] + (trunk_pts[i + 1][0] - trunk_pts[i][0]) * u
        y = trunk_pts[i][1] + (trunk_pts[i + 1][1] - trunk_pts[i][1]) * u
        w = widths[i] + (widths[i + 1] - widths[i]) * u
        stroke(lay, [(x - w * 0.9, y - 1.0), (x, y + 0.7), (x + w * 0.9, y - 1.0)], 0.7, shade(bark, 1.3))
        stroke(lay, [(x - w * 0.75, y - 1.9), (x - w * 0.15, y - 0.7)], 0.5, lit(bark, 0.6))
    _ring(lay, ink(bark), 1.1)
    d.merge(lay)
    frond = mix(LEAF, (80, 190, 80), 0.4)
    cy = top_y + 1
    sag = (1.0, 1.0, 1.0, 1.35)[f]
    for a in (-145, -100, -78, -38):
        _frond(d, top_x, cy, a, 26, shade(frond, 0.75), sag)
    front = (-165, -125, -58, -18, 20, 160, 40)
    for k, a in enumerate(front):
        dead = f == 3 and k == 5
        ln = 28 if abs(a) > 100 or abs(a) < 30 else 26
        col = (198, 162, 96) if dead else (frond if k % 2 == 0 else lit(frond, 0.25))
        _frond(d, top_x, cy, a, ln, col, sag * (2.2 if dead else 1.0))
    nuts = ((-3.0, 3.4), (3.2, 3.6), (0.0, 6.0)) + (((-5.8, 6.6), (5.8, 7.0), (0.2, 9.6)) if f == 2 else ())
    for (dx, dy) in sorted(nuts, key=lambda n: n[1]):
        cel(d, Ell(top_x + dx, cy + dy, 3.2, 3.1), (132, 86, 50), sh=(0.9, 0.8), hi=(0.6, 0.6), hi_tone=(184, 132, 86), lw=0.85)


def _frond(d, x, y, ang, ln, col, droop):
    """One palm frond from (x, y): a rib arching out along `ang` and hanging at its tip, a broad leaf along it with its
    lower edge cut into leaflets, the leaf above the rib lit and below it in shade, inked round."""
    a = math.radians(ang)
    n = 12
    rib = [(x + math.cos(a) * ln * t, y + math.sin(a) * ln * t + (t * t) * 9.0 * droop)
           for t in (i / float(n) for i in range(n + 1))]
    prof = (0.8, 2.6, 3.8, 4.6, 5.0, 5.0, 4.8, 4.4, 3.8, 3.0, 2.2, 1.3, 0.4)
    upper, lower = [], []
    for i in range(n + 1):
        p0, p1 = rib[max(0, i - 1)], rib[min(n, i + 1)]
        dx, dy = p1[0] - p0[0], p1[1] - p0[1]
        L = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / L, dx / L
        if ny > 0 or (ny == 0 and nx > 0):
            nx, ny = -nx, -ny
        w = prof[i]
        px, py = rib[i]
        upper.append((px + nx * w * 0.8, py + ny * w * 0.8))
        cut = 0.62 if (i % 2 == 1 and 1 < i < n - 1) else 1.0
        lower.append((px - nx * w * cut, py - ny * w * cut))
    lay = d.sub()
    Poly(upper + lower[::-1]).draw(lay, fill=shade(col, 0.7))
    Poly(upper + rib[::-1]).draw(lay, fill=col)
    stroke(lay, rib[1:-2], 0.55, lit(col, 0.7))
    _ring(lay, ink(shade(col, 0.6)), 0.85)
    d.merge(lay)


def _pine(d, f, r):
    """A snowy fir: tiers of boughs whose edges hang in points, each tier lit on its left and in shade on its right,
    snow lying heaped on its shoulders, blue in its shade. A tall one, one bowed under a heavy fall, a slender one
    with only a dusting, and a young one beside a smaller still."""
    def fir(cx, foot, tiers, snow_k, k=1.0, top_tuft=True):
        cel(d, Poly([(cx - 2.6 * k, foot + 1), (cx - 2.4 * k, foot - 9 * k), (cx + 2.4 * k, foot - 9 * k), (cx + 2.6 * k, foot + 1)]),
            BARK, sh=(1.6 * k, 0.0), lw=1.0)
        for i, (yb, hw, ht) in enumerate(tiers):
            yb = foot - (96 - yb) * k
            hw *= k
            ht *= k
            apex = (cx, yb - ht)
            nb = 5 if hw > 14 else 4
            edge = []
            for j in range(2 * nb + 1):
                s = j / float(2 * nb)
                x = cx + hw - 2 * hw * s
                y = yb + (2.8 * k if j % 2 == 0 else -0.6 * k) + 1.8 * k * math.sin(s * math.pi)
                edge.append((x, y))
            tier = Poly([apex] + edge)
            lay = d.sub()
            tier.draw(lay, fill=PINE)
            m = lay.sub()
            tier.draw(m, fill=(255, 255, 255))
            sh = lay.sub()
            Poly([(apex[0] + 0.5, apex[1]), (cx + hw * 0.18, yb - ht * 0.2), (cx + hw * 0.1, yb + 4), (cx + hw + 3, yb + 4),
                  (cx + hw + 3, apex[1])]).draw(sh, fill=shade(PINE, 1.1))
            Poly([(apex[0] - 0.6, apex[1] + 2), (cx - hw * 0.62, yb - 1.5), (cx - hw * 0.4, yb - 0.5), (apex[0] - 0.2, apex[1] + 5)]).draw(
                sh, fill=lit(PINE, 0.55))
            lay.merge(sh, clip=m)
            # needles: a few strokes down the tier toward its points
            for j in range(1, 2 * nb, 2):
                ex, ey = edge[j]
                stroke(lay, [(cx + (ex - cx) * 0.45, yb - ht * 0.42), (ex, ey - 1.6 * k)], 0.5, shade(PINE, 0.9 if ex < cx else 1.8))
            _ring(lay, ink(shade(PINE, 0.6)), 1.15)
            d.merge(lay)
            if snow_k > 0:
                cut = snow_k
                lx, rx = cx - hw * cut, cx + hw * cut
                yc = apex[1] + (yb - apex[1]) * cut
                lumps = [(apex[0], apex[1] - 0.8)]
                nl = 5
                for j in range(nl + 1):
                    s = j / float(nl)
                    lumps.append((rx - (rx - lx) * s, yc + (1.8 * k if j % 2 else -0.2) + 1.2 * k * math.sin(s * math.pi)))
                cap = Poly(lumps)
                cel(d, cap, SNOW, sh=(1.6 * k, 0.9 * k), tone=(196, 214, 244), hi=(0.6, 0.6), hi_tone=(255, 255, 255), lw=0.9)
    if f == 0:
        shadow(d, 40, 94, 19, 7)
        fir(40, 96, ((88, 26, 24), (70, 21, 22), (53, 16, 20), (37, 11, 21)), 0.48)
    elif f == 1:
        shadow(d, 40, 94, 21, 7)
        fir(40, 96, ((88, 28, 25), (68, 23, 24), (49, 17, 24), (32, 10, 18)), 0.66)
        cel(d, Poly(arc_pts(40, 94.5, 15, 3.4, 180, 360, 12) + arc_pts(40, 94.5, 15, 1.6, 0, 180, 8)[1:-1]), SNOW,
            sh=(1.4, 0.6), tone=(200, 216, 244), lw=0.8)
    elif f == 2:
        shadow(d, 40, 94, 15, 6)
        fir(40, 96, ((88, 20, 20), (74, 17, 19), (60, 14, 18), (46, 11, 17), (33, 8, 18)), 0.3)
    else:
        shadow(d, 40, 94, 22, 7)
        fir(46, 96, ((88, 24, 23), (70, 19, 21), (53, 14, 19), (38, 10, 19)), 0.5, k=0.95)
        fir(27, 98, ((88, 22, 20), (72, 17, 18), (57, 12, 17)), 0.55, k=0.62)


def _snowman(d, f, r):
    """A snowman of the snowfields: three balls of snow stacked upright, the head the smallest, shaded a cold blue on
    their right and lit along their left, two coal eyes (dark, unlit), a carrot nose, a coal smile, buttons of coal,
    twig arms and a scarf with its end hanging and a fringe. One wears mittens on its twigs, one a bucket for a hat, one
    holds a broom, one a top hat. Smaller than the Tundra's Snowman mob, upright where it leans, nothing lit in its
    eyes and no holly in its hat."""
    scarf = ((236, 64, 72), (72, 128, 236), (84, 190, 96), (255, 176, 60))[f]
    sn = (246, 250, 255)
    tone = (196, 214, 246)
    deep = (160, 182, 230)
    shadow(d, 40, 95, 17, 6)
    lay = d.sub()
    for (cx, cy, rx, ry) in ((40, 84, 15, 12), (40, 66, 11, 9), (40, 50, 9, 8)):
        cel(lay, Ell(cx, cy, rx, ry), sn, sh=(rx * 0.24, ry * 0.18), tone=tone, hi=(rx * 0.1, ry * 0.1), hi_tone=(255, 255, 255),
            line=False)
        stroke(lay, arc_pts(cx, cy, rx - 0.8, ry - 0.8, 20, 120, 8), 0.8, deep)
    for (x, y) in ((31.0, 90.0), (47.0, 76.5), (33.6, 60.0)):
        Ell(x, y, 1.0, 0.6).draw(lay, fill=tone)
    for y in (62.5, 68.5, 80.5):
        cel(lay, Ell(40, y, 1.4, 1.3), (62, 58, 72), sh=None, hi=(0.4, 0.4), hi_tone=(120, 116, 132), line=False)
    band = Poly(arc_pts(40, 57.2, 10.2, 3.2, 0, 180, 12) + arc_pts(40, 56.0, 10.2, 2.0, 180, 0, 12))
    cel(lay, band, scarf, sh=(1.2, 0.6), hi=(0.4, 0.0), hi_tone=lit(scarf, 0.6), line=False)
    for x in (33.0, 37.0, 41.0, 45.0):
        stroke(lay, [(x, 57.6), (x + 1.0, 59.6)], 0.5, shade(scarf, 0.9))
    cel(lay, Poly([(44, 58.4), (48.2, 58.2), (49.4, 68.4), (45, 69.2)]), scarf, sh=(0.9, 0.0), line=False)
    for x in (45.4, 46.8, 48.2):
        stroke(lay, [(x, 68.8), (x + 0.1, 71.0)], 0.55, scarf)
    stroke(lay, [(44.6, 62.0), (48.6, 61.6)], 0.7, lit(scarf, 0.8))
    for x in (36.6, 43.4):
        Ell(x, 48.2, 1.3, 1.5).draw(lay, fill=(52, 48, 62))
    for k in range(5):
        a = math.radians(30 + k * 30)
        Ell(40 + math.cos(a) * 4.0, 51.6 + math.sin(a) * 1.4, 0.55, 0.55).draw(lay, fill=(70, 64, 80))
    cel(lay, Poly([(39.4, 49.6), (41.2, 50.2), (47.6, 52.4), (40.0, 51.8)]), (255, 140, 50), sh=(0.0, 0.5), tone=(226, 104, 36),
        line=False)
    if f == 1:      # a bucket for a hat
        bucket = (120, 140, 176)
        cel(lay, Poly([(33.0, 43.2), (47.0, 43.2), (45.0, 34.0), (35.0, 34.0)]), bucket, sh=(1.8, 0.0), hi=(0.6, 0.0),
            hi_tone=lit(bucket, 0.7), line=False)
        Ell(40, 34.0, 5.0, 1.4).draw(lay, fill=lit(bucket, 0.5))
        stroke(lay, [(33.4, 41.6), (46.6, 41.6)], 0.8, shade(bucket, 1.2))
        _glint(lay, 36.0, 38.4, 0.6)
    elif f == 3:    # a top hat
        cel(lay, RRect(33, 40, 47, 42.5, 1.0), (52, 48, 64), sh=None, line=False)
        cel(lay, RRect(35.5, 31, 44.5, 41, 1.0), (52, 48, 64), sh=(1.4, 0.0), tone=(36, 32, 46), hi=(0.6, 0.0),
            hi_tone=(90, 86, 110), line=False)
        Poly([(35.5, 38), (44.5, 38), (44.5, 39.6), (35.5, 39.6)]).draw(lay, fill=scarf)
    _done(d, lay, (96, 116, 168), 1.1)
    lay = d.sub()
    if f == 2:      # a broom held in its twig hand
        stroke(lay, [(58.0, 34.0), (52.0, 90.0)], 1.4, (150, 104, 66))
        cel(lay, Poly([(51.6, 84.0), (55.4, 84.6), (57.6, 96.6), (46.4, 96.0)]), (224, 190, 100), sh=(1.0, 0.0), line=False)
        for x in (48.6, 51.0, 53.4, 55.6):
            stroke(lay, [(x + 0.6, 87.0), (x, 95.6)], 0.4, (180, 140, 70))
    twig = (128, 86, 52)
    stroke(lay, [(30, 64), (22, 58), (19, 54)], 1.2, twig)
    stroke(lay, [(22, 58), (18.6, 60)], 0.9, twig)
    stroke(lay, [(50, 64), (58, 57), (61, 52)], 1.2, twig)
    stroke(lay, [(58, 57), (61.6, 58.4)], 0.9, twig)
    if f == 0:      # mittens on its twigs
        for (x, y) in ((18.6, 53.2), (61.4, 51.2)):
            cel(lay, Ell(x, y, 2.6, 2.4), scarf, sh=(0.7, 0.6), line=False)
            cel(lay, Ell(x + (2.0 if x < 40 else -2.0), y + 0.8, 1.2, 1.1), scarf, sh=None, line=False)
    _done(d, lay, ink((128, 86, 52)), 0.8)


def _crystal(d, f, r):
    """An amethyst cluster growing out of a chunk of rock (`_facet_rock`): crystals in three faces each with a faceted
    point (`_gem`), lit along their left faces, a glint on the tallest. A tall spire with two shards beside it, a fan of
    five, one great crystal leaning over a small one, a ring of short points round a squat one. Violet to magenta, the
    Colony's crystals: its Shardling is the cyan one among them."""
    shadow(d, 40, 94, 18, 7)
    col = ((178, 128, 240), (204, 120, 226), (170, 120, 236), (192, 124, 232))[f]
    base = (150, 142, 150)
    if f == 3:
        _facet_rock(d, 40, 93.5, 15, 9, base, 240 + f, crack=False)
    else:
        _facet_rock(d, (40, 41, 37, 40)[f], 93.5, (13, 14, 11, 15)[f], 8, base, 240 + f, crack=False)
    sets = (
        [(31, 90, -122, 20, 7.5), (50, 90, -60, 22, 8), (40, 89, -91, 36, 10.5)],
        [(27, 91, -140, 16, 6.5), (54, 91, -42, 17, 6.5), (33, 89, -112, 25, 8.5), (48, 89, -70, 27, 8.5), (41, 90, -92, 31, 9.5)],
        [(52, 91, -66, 15, 7), (30, 91, -128, 13, 6), (37, 90, -76, 38, 12)],
        [(27, 91, -150, 12, 6), (53, 91, -30, 12, 6), (31, 88, -118, 15, 6.5), (49, 88, -64, 15, 6.5), (40, 90, -90, 21, 11.5)],
    )[f]
    for i, (x, y, ang, ln, w) in enumerate(sets):
        _gem(d, x, y, ang, ln, w, col, glint=(i == len(sets) - 1))


def _coral(d, f, r):
    """Coral on the sand, each a shape of its own: a pink staghorn of knobbly branches, an orange sea fan, a purple
    brain coral with tubes standing up behind it, a red sea anemone waving its tentacles; lit along their left, pores
    and folds on them."""
    col = ((255, 120, 150), (255, 150, 90), (200, 130, 240), (238, 86, 96))[f]
    shadow(d, 40, 94, 16, 6)
    lay = d.sub()
    if f == 0:      # staghorn: branches forking, knobs at their ends
        rr = random.Random(250)
        parts = []
        tips = []
        for k in range(5):
            a = math.radians(-90 + (k - 2) * 27 + rr.uniform(-6, 6))
            ln = (20, 28, 31, 27, 21)[k]
            mid = (40 + math.cos(a) * ln * 0.5, 92 + math.sin(a) * ln * 0.5)
            tip = (40 + math.cos(a) * ln, 92 + math.sin(a) * ln)
            parts.append(Limb([(40 + (k - 2) * 1.6, 93), mid, tip], [3.6, 2.9, 2.3]))
            tips.append(tip)
            b = a + (0.55 if k % 2 else -0.55)
            fork = (mid[0] + math.cos(b) * ln * 0.4, mid[1] + math.sin(b) * ln * 0.4)
            parts.append(Limb([mid, fork], [2.4, 1.8]))
            tips.append(fork)
        parts += [Ell(x, y, 3.2, 3.2) for (x, y) in tips]
        blob(lay, parts, col, sh=(1.8, 1.0), line=False, regions=[(p.shift(1.0, 0.6), col) for p in []])
        for (x, y) in tips:
            Ell(x - 1.0, y - 1.0, 1.2, 1.1).draw(lay, fill=lit(col, 0.8))
            Ell(x + 0.6, y + 0.4, 0.55, 0.55).draw(lay, fill=shade(col, 1.4))
    elif f == 1:    # a sea fan: a flat fan on a short stalk, a mesh of veins
        fan = Poly([(40, 93)] + arc_pts(40, 86, 25, 30, 200, 340, 16))
        cel(lay, fan, col, sh=(2.4, 1.4), line=False)
        for a in (210, 232, 254, 276, 298, 320):
            stroke(lay, [(40, 92), (40 + math.cos(math.radians(a)) * 23, 86 + math.sin(math.radians(a)) * 27)], 0.7,
                   shade(col, 1.0))
        for k in (0.4, 0.62, 0.84):
            stroke(lay, arc_pts(40, 88, 25 * k, 30 * k, 205, 335, 12), 0.6, shade(col, 0.9))
        stroke(lay, arc_pts(40, 86, 24, 29, 214, 250, 6), 0.8, lit(col, 0.7))
    elif f == 2:    # a brain coral, two tubes standing up behind it
        for (x, y, h, w) in ((47, 82, 17, 3.0), (31, 83, 12, 2.6)):
            cel(lay, Limb([(x, y), (x + 0.6, y - h)], [w, w * 1.15], cap=False), shade(col, 0.3), sh=(w * 0.6, 0.0), line=False)
            cel(lay, Ell(x + 0.6, y - h, w * 1.15, w * 0.6), lit(col, 0.2), sh=None, line=False)
            Ell(x + 0.6, y - h + 0.2, w * 0.7, w * 0.32).draw(lay, fill=shade(col, 2.0))
        dome = Poly(arc_pts(40, 93, 18, 15, 180, 360, 26) + [(58, 93.5), (40, 95.5), (22, 93.5)])
        cel(lay, dome, col, sh=(3.6, 2.6), hi=(1.4, 1.4), hi_tone=lit(col, 0.6), line=False)

        def folds(L):       # its folds: ridges meandering over it
            for k in range(6):
                y0 = 80 + k * 2.6
                pts = [(x, y0 + 1.3 * math.sin(x * 0.55 + k * 1.7) + 0.6 * math.sin(x * 1.3)) for x in range(20, 61, 1)]
                stroke(L, pts, 0.7, shade(col, 1.25))
                stroke(L, [(x, y - 0.9) for (x, y) in pts[::2]], 0.4, lit(col, 0.5))
        clipped(lay, dome, folds)
    else:           # a sea anemone: a squat red column, a crown of tentacles waving round its open middle
        col2 = (255, 190, 120)
        cel(lay, Poly([(31, 94), (32.5, 80), (47.5, 80), (49, 94), (40, 95.6)]), col, sh=(3.0, 0.0), hi=(1.0, 0.0),
            hi_tone=lit(col, 0.5), line=False)
        for k in range(3):
            stroke(lay, [(33 + k * 0.2, 84 + k * 3.4), (47 - k * 0.2, 84 + k * 3.4)], 0.5, shade(col, 1.1))
        for (a_, ln) in ((200, 13), (222, 15), (244, 16), (266, 15), (290, 16), (312, 15), (336, 13), (215, 11), (325, 11)):
            ar = math.radians(a_)
            x0, y0 = 40 + math.cos(ar) * 7.0, 80 + math.sin(ar) * 2.2
            wav = 2.4 if a_ % 44 else -2.4
            pts = [(x0 + math.cos(ar) * ln * t + wav * math.sin(t * 3.0), y0 + math.sin(ar) * ln * t * 0.9 + t * t * 3.0)
                   for t in (i / 5.0 for i in range(6))]
            cel(lay, Limb(pts, [1.6, 1.5, 1.3, 1.1, 0.9, 0.6], cap=True), col2, sh=(0.6, 0.0), line=False)
            Ell(pts[-1][0], pts[-1][1], 1.0, 1.0).draw(lay, fill=lit(col2, 0.8))
        cel(lay, Ell(40, 80, 7.4, 2.4), shade(col, 0.6), sh=None, line=False)
        Ell(40, 80.4, 4.6, 1.3).draw(lay, fill=shade(col, 2.2))
    _ring(lay, ink(shade(col, 0.5)), 1.1)
    d.merge(lay)


def _lying_drum(d, u0, u1, v, z, rad, col, end=None, k_lit=0.4):
    """A drum of stone lying on its side along world x, from u0 (its far end) to u1 (the end toward us, which shows),
    its axis at (v, z) of the cell and `rad` round: lit along its top, in shade along its foot, its near end a flat
    face (`end`, or a step lighter) with a darker ring."""
    def disc(u, n=24):
        return [iso(u, v + rad * math.cos(t) / 44.72, z + rad * math.sin(t))
                for t in [2.0 * math.pi * i / n for i in range(n)]]
    far, near = disc(u0), disc(u1)
    Poly(_hull(far + near)).draw(d, fill=col)
    top_half = [p for p, t in zip(far + near, list(range(24)) * 2) if 0 <= t <= 12]
    Poly(_hull(top_half)).draw(d, fill=lit(col, k_lit))
    low = [p for p, t in zip(far + near, list(range(24)) * 2) if t >= 15 or t == 0]
    Poly(_hull(low)).draw(d, fill=mix(shade(col, 0.9), MARBLE_TONES[1], 0.6))
    Poly(near).draw(d, fill=end or lit(col, 0.2))
    Poly([((a[0] - iso(u1, v, z)[0]) * 0.62 + iso(u1, v, z)[0], (a[1] - iso(u1, v, z)[1]) * 0.62 + iso(u1, v, z)[1])
          for a in near]).draw(d, fill=None, outline=shade(end or col, 0.8), width=0.4)
    return near


def _gravestone_slab(lay, face, col, right_x, side_top, base_y, dx=2.6, dy=-1.9):
    """A stone's thickness behind its face: copies of the face stepping back up and to the right, the top of it lit and
    its right side a straight strip in shade."""
    for i in range(7, 0, -1):
        t = i / 7.0
        face.shift(dx * t, dy * t).draw(lay, fill=lit(col, 0.3))
    Poly([(right_x, side_top), (right_x + dx, side_top + dy), (right_x + dx, base_y + dy), (right_x, base_y)]).draw(
        lay, fill=shade(col, 1.15))


def _obelisk_shaft(lay, yb, wb, yt, wt, col, apex=None, cap=None):
    """A square shaft corner on tapering from half-width `wb` at its foot (front corner at y `yb`) to `wt` at `yt`, its
    left face its tone, its right in shade, a lit arris down its front corner, and a pyramid on it (to `apex`) in `cap`
    or its own stone. Returns a function giving a point on its left face (s across from its left edge, at height y)."""
    Poly([(40 - wb, yb - wb * 0.5), (40, yb), (40, yt), (40 - wt, yt - wt * 0.5)]).draw(lay, fill=col)
    Poly([(40, yb), (40 + wb, yb - wb * 0.5), (40 + wt, yt - wt * 0.5), (40, yt)]).draw(lay, fill=shade(col, 1.5))
    Poly([(40 + wb * 0.62, yb - wb * 0.31), (40 + wb, yb - wb * 0.5), (40 + wt, yt - wt * 0.5), (40 + wt * 0.62, yt - wt * 0.31)]).draw(
        lay, fill=shade(col, 2.1))
    Poly([(40 - wb, yb - wb * 0.5), (40 - wb * 0.8, yb - wb * 0.4), (40 - wt * 0.8, yt - wt * 0.4), (40 - wt, yt - wt * 0.5)]).draw(
        lay, fill=lit(col, 0.5))
    stroke(lay, [(40, yb - 0.6), (40, yt + 0.4)], 0.6, lit(col, 0.7))
    if apex:
        c = cap or lit(col, 0.3)
        Poly([(40 - wt, yt - wt * 0.5), (40, yt), apex]).draw(lay, fill=lit(c, 0.25))
        Poly([(40, yt), (40 + wt, yt - wt * 0.5), apex]).draw(lay, fill=shade(c, 1.0))
        stroke(lay, [(40, yt), apex], 0.5, lit(c, 0.9))

    def LF(s, y):
        w = wt + (wb - wt) * (y - yt) / float(yb - yt)
        return (40 - w + s * w, y - 0.5 * w * (1 - s))
    return LF


def _glyph(lay, x, y, kind, col):
    """A glyph cut into sandstone: its groove dark, its lower lip lit."""
    if kind == 0:
        stroke(lay, arc_pts(x, y, 1.6, 1.6, 0, 360, 12), 0.65, shade(col, 2.0))
        stroke(lay, arc_pts(x + 0.4, y + 0.5, 1.6, 1.6, 20, 160, 6), 0.4, lit(col, 0.7))
        Ell(x, y, 0.5, 0.5).draw(lay, fill=shade(col, 2.0))
    elif kind == 1:
        _crack2(lay, [(x - 1.7, y - 1.9), (x + 1.7, y - 1.9)], col, 0.65)
        _crack2(lay, [(x, y - 1.9), (x, y + 2.3)], col, 0.65)
    elif kind == 2:
        _crack2(lay, [(x - 1.8, y + 1.6), (x, y - 1.9), (x + 1.8, y + 1.6)], col, 0.65)
    else:
        _crack2(lay, [(x - 1.8, y - 1.2), (x - 0.6, y + 1.4), (x + 0.6, y - 1.2), (x + 1.8, y + 1.4)], col, 0.6)


def _tbox(d, u0, u1, v0, v1, za, zb, th, col, tones=(0.1, 1.5)):
    """A box lying askew along world x (a fallen lintel): its underside `za` high at u0 and `zb` at u1, `th` thick; lit
    on top, its left face its tone, its right in shade, a bevel of light along its top's front edges."""
    A, B, C, D = iso(u0, v1, za + th), iso(u1, v1, zb + th), iso(u1, v0, zb + th), iso(u0, v0, za + th)
    A0, B0, C0 = iso(u0, v1, za), iso(u1, v1, zb), iso(u1, v0, zb)
    lt, rt = [t if isinstance(t, tuple) else shade(col, t) for t in tones]
    Poly([A, B, B0, A0]).draw(d, fill=lt)
    Poly([B, C, C0, B0]).draw(d, fill=rt)
    Poly([A, B, C, D]).draw(d, fill=lit(col, 0.55))
    stroke(d, [A, B, C], 0.85, lit(col, 1.2))


def _ruins(d, f, r):
    """What is left of a marble temple: a fluted column broken off high, ivy up it and a chunk of it at its foot; a
    stump of one, a drum of it fallen beside it and a poppy; a corner of wall, its blocks fallen away in steps, moss on
    them; a capital lying upturned before a broken shaft. Chipped, cracked and weathered, every fracture lit."""
    marble = (232, 226, 214)
    MB = (0.05, MARBLE_TONES[1])
    line = ink(shade(marble, 1.1))
    lay = d.sub()
    acc = d.sub()     # what is of another stuff (ivy), inked in its own colour over the ring
    if f == 0:
        shadow(d, 41, 95.5, 21, 7)
        _vbox(lay, 0.33, 0.67, 0.33, 0.67, 0, 4.5, shade(marble, 0.3), tones=MB)
        _vcyl(lay, 40, 88.2, 10.0, 3.0, marble, tones=MARBLE_TONES)
        body = _fluted(lay, 40, 86.0, 8.2, 51.0, marble, broken=(5, -1, 3, -6, -2, 4, 7), tones=MARBLE_TONES)
        for (x, y, fl) in ((31.9, 62, 1), (31.9, 76, 1), (48.1, 70, -1)):
            _chip(lay, x, y, 1.0, marble, fl)
        _crack2(lay, [(43.5, 56), (41.8, 61), (43.6, 66)], marble, 0.6)
        _facet_rock(lay, 56.5, 97.5, 6.2, 6.4, marble, 2601, lw=0.8, crack=False)
        _ivy(acc, [(33.5, 88), (36.5, 80), (33.4, 72), (36, 64), (34, 58)],
             ((36.6, 82, -15), (33.2, 75, 200), (36.4, 67, -25), (33.6, 61, 195), (37.8, 87, 20)))
    elif f == 1:
        shadow(d, 38, 95.5, 22, 7.5)
        _vbox(lay, 0.42, 0.74, 0.30, 0.62, 0, 4.5, shade(marble, 0.3), tones=MB)
        x, y = iso(0.58, 0.46, 4.5)
        _vcyl(lay, x, y + 1.0, 9.4, 2.8, marble, tones=MARBLE_TONES)
        _fluted(lay, x, y - 1.0, 7.8, 68.0, marble, broken=(2, -3, 1, -1, 4, 0, 3), tones=MARBLE_TONES)
        _chip(lay, x + 7.6, 74.5, 1.0, marble, -1)
        _lying_drum(lay, 0.22, 0.52, 0.74, 7.0, 7.0, marble)
        _crack2(lay, [(24.4, 83.6), (28.0, 86.0)], marble, 0.5)
        for (px, py) in ((54.5, 96.5),):
            stroke(lay, [(px, py + 2), (px - 0.6, py - 5)], 0.7, (84, 140, 70))
            leaf(lay, px - 0.4, py - 1.5, -30, 4.0, 2.4, (96, 160, 80), vein=False)
            blob(lay, [Ell(px - 1.4, py - 6.6, 2.0, 1.7), Ell(px + 0.8, py - 6.8, 1.9, 1.6), Ell(px - 0.2, py - 5.6, 2.2, 1.4)],
                 (226, 58, 52), sh=(0.5, 0.5), lw=0.5)
            Ell(px - 0.3, py - 6.2, 0.7, 0.6).draw(lay, fill=(52, 36, 40))
    elif f == 2:
        shadow(d, 40, 95, 23, 8)
        rr = random.Random(77)
        rows = ((0.0, 12.0, ((0.10, 0.36), (0.36, 0.64), (0.64, 0.90))),
                (12.0, 23.0, ((0.10, 0.48), (0.48, 0.72))),
                (23.0, 34.0, ((0.10, 0.34),)))
        for (z0, z1, blocks) in rows:
            for (u0, u1) in blocks:
                tone = mix(marble, shade(marble, 0.5), rr.uniform(0.0, 0.5))
                Tp, L, R = _vbox(lay, u0, u1, 0.36, 0.62, z0, z1, tone, foot=False, tones=MB)
                _chip(lay, *L(rr.uniform(0.2, 0.7), 0.04), 0.9, tone)
        _crack2(lay, [iso(0.58, 0.62, 10), iso(0.55, 0.62, 5), iso(0.6, 0.62, 1.5)], marble, 0.55)
        # the block that fell off the top, lying at the wall's foot
        _vbox(lay, 0.66, 0.92, 0.70, 0.94, 0.0, 7.0, shade(marble, 0.2), tones=MB)
        _moss_on(lay, [Ell(*iso(0.2, 0.47, 34.6), 5.5, 2.2), Ell(*iso(0.3, 0.47, 34.4), 3.8, 1.8)])
        _moss_on(lay, [Ell(*iso(0.55, 0.45, 23.4), 4.6, 1.9)])
        for (x, y, a) in ((22.0, 75.0, 110), (24.5, 70.0, 80)):
            leaf(lay, x, y, a, 4.4, 2.6, (92, 160, 80), vein=False)
    else:
        shadow(d, 41, 96, 24, 8)
        # a doorway: two posts, the near one broken short, the lintel fallen askew from one to the other
        Tp, L, R = _vbox(lay, 0.14, 0.30, 0.40, 0.56, 0.0, 29.0, marble, tones=MB)
        _chip(lay, *L(0.3, 0.35), 1.0, marble)
        _crack2(lay, [L(0.6, 0.55), L(0.45, 0.7), L(0.62, 0.86)], marble, 0.55)
        Tp, L, R = _vbox(lay, 0.70, 0.86, 0.40, 0.56, 0.0, 14.0, marble, tones=MB)
        Poly([Tp(0, 0), Tp(1, 0), Tp(1, 1), Tp(0, 1)]).draw(lay, fill=lit(marble, 0.75))
        _tbox(lay, 0.09, 0.90, 0.41, 0.55, 29.5, 14.0, 6.0, shade(marble, 0.15), tones=MB)
        _crack2(lay, [iso(0.5, 0.57, 26.0), iso(0.53, 0.57, 22.5), iso(0.5, 0.57, 20.0)], marble, 0.55)
        _moss_on(lay, [Ell(*iso(0.3, 0.48, 32.2), 4.4, 1.8), Ell(*iso(0.4, 0.48, 30.4), 3.0, 1.5)])
        _vbox(lay, 0.36, 0.54, 0.68, 0.86, 0.0, 5.5, shade(marble, 0.3), tones=MB)
        _moss_on(lay, [Ell(*iso(0.92, 0.66, 0.6), 4.0, 1.8)])
    _done(d, lay, line, 1.15)
    d.merge(acc)


def _thorns(d, f, r):
    """A bramble: a mound of small dark leaves in clumps (`_crown`) with thorny canes arching up out of it and over,
    blackberries in clusters. A dome heavy with berries, a long low one whose canes reach out along the ground, a tall
    tangle in white flower, and one turned for autumn, its leaves gone russet."""
    col = (82, 132, 70) if f != 3 else (150, 70, 60)
    cane = (150, 96, 70)
    shadow(d, 40, 94, (20, 23, 17, 19)[f], 7)
    clumps = (
        [(40, 72, 11, 8, 6), (28, 79, 10, 8, 6), (52, 79, 10, 8, 6), (40, 85, 15, 8, 7)],
        [(34, 78, 11, 7, 6), (48, 77, 11, 7, 6), (24, 85, 9, 6, 5), (57, 84, 9, 6, 5), (40, 86, 14, 7, 7)],
        [(40, 64, 9, 7, 6), (33, 72, 10, 8, 6), (48, 71, 10, 8, 6), (40, 82, 13, 9, 7), (29, 86, 7, 6, 5), (52, 86, 7, 6, 5)],
        [(35, 72, 10, 8, 6), (47, 76, 10, 8, 6), (27, 82, 9, 7, 5), (52, 85, 8, 6, 5), (40, 86, 13, 7, 7)],
    )[f]
    # each cane: where it leaves the mound, how far across it reaches, how high it arches and how far its end falls
    canes = (
        [(34, 76, -10, 18, -2), (46, 75, 9, 19, 0), (39, 80, -14, 11, 0), (43, 81, 13, 10, -1)],
        [(31, 81, -15, 12, -1), (49, 80, 14, 13, 0), (36, 83, -16, 7, 0), (45, 84, 15, 8, -1)],
        [(37, 68, -9, 17, 0), (43, 67, 9, 18, -2), (36, 77, -12, 11, 0), (45, 76, 12, 10, 1)],
        [(33, 76, -11, 17, -1), (46, 78, 10, 16, 0), (40, 79, 6, 20, -3), (49, 83, 13, 9, 0)],
    )[f]

    def cane_pts(x0, y0, dx, rise, fall):
        return [(x0 + dx * t, y0 - rise * 4 * t * (1 - t) * (1 - 0.3 * t) + fall * t * t) for t in (i / 6.0 for i in range(7))]

    def draw_canes(L, back):
        for k, c in enumerate(canes):
            if (k < 2) != back:
                continue
            pts = cane_pts(*c)
            cel(L, Limb(pts, [1.5, 1.4, 1.3, 1.1, 0.9, 0.7, 0.4], cap=True), cane, sh=None, line_color=ink(cane), lw=0.55)
            stroke(L, [(x - 0.3, y - 0.5) for (x, y) in pts[1:5]], 0.4, lit(cane, 0.7))
            for t in (2, 3, 4, 5):          # thorns, hooked along its back
                (x, y), (x2, y2) = pts[t], pts[t + 1]
                ax, ay = x2 - x, y2 - y
                L_ = math.hypot(ax, ay) or 1.0
                nx, ny = ay / L_, -ax / L_
                if ny > 0:
                    nx, ny = -nx, -ny
                Poly([(x - ax / L_ * 0.9, y - ay / L_ * 0.9), (x + ax / L_ * 0.9, y + ay / L_ * 0.9),
                      (x + nx * 2.6 - ax / L_ * 1.2, y + ny * 2.6 - ay / L_ * 1.2)]).draw(L, fill=lit(cane, 0.9))

    back = d.sub()
    draw_canes(back, True)
    d.merge(back)

    def fruit(L):
        if f in (0, 1, 3):
            for (x, y) in (((32, 74), (46, 70), (51, 81), (36, 84), (27, 82), (44, 86)),
                           ((30, 77), (44, 74), (53, 80), (37, 84), (22, 84), (58, 85)), (),
                           ((31, 70), (44, 74), (51, 84), (30, 82)))[f]:
                for (dx, dy) in ((-1.0, 0.0), (1.0, 0.0), (0.0, -0.9), (0.0, 0.9), (0.0, 0.0)):
                    Ell(x + dx, y + dy, 1.05, 1.0).draw(L, fill=(70, 34, 92))
                for (dx, dy) in ((-1.0, -0.2), (0.0, -1.1)):
                    Ell(x + dx - 0.2, y + dy - 0.2, 0.45, 0.4).draw(L, fill=(176, 140, 214))
            if f == 0:
                for (x, y) in ((42, 78), (29, 76)):     # one not yet ripe
                    cel(L, Ell(x, y, 1.6, 1.5), (220, 60, 70), sh=(0.4, 0.4), line=False)
        elif f == 2:
            for (x, y) in ((36, 63), (46, 66), (30, 72), (51, 74), (38, 79), (46, 84)):
                bloom(L, x, y, (252, 246, 250), 0.85, center=(255, 214, 90))
    _crown(d, clumps, col, depth=0.17, cap=0.6, extra=fruit)
    front = d.sub()
    draw_canes(front, False)
    d.merge(front)


# ---------------------------------------------------------------------------
# The volcano, the graveyard and the desert
# ---------------------------------------------------------------------------

CINDER = (150, 112, 108)
DEAD_GRASS = (104, 134, 122)
DUNE = (238, 196, 120)
EMBER = (255, 150, 60)
EMBER_HOT = (255, 226, 140)
CANDLE = (255, 214, 110)
GRAVE = (169, 168, 188)
BONE = (239, 232, 214)
CACTUS = (95, 174, 90)
SANDSTONE = (224, 188, 128)
RED_ROCK = (206, 124, 78)


def _cinder(d, f, r):
    """Scorched rock, the volcano's floor: dark and warm to its edge, a lay of it a shade deeper, flat scales of rock
    lying in it, each lit along its top edge, and a crack with its lip catching the light in two of the four. Nothing
    glows on it: the lava beside it is what glows."""
    ground_fill(d, CINDER)
    _lays(d, r, CINDER, 0, 1, deep_k=0.32)
    taken = []
    for (x, y) in spots(r, (2, 1, 2, 2)[f], 6.0, 2.6, 2.8, gap=14.0, lim=0.84, taken=taken):
        k = r.uniform(0.85, 1.15)
        scale = Poly([(x - 5.2 * k, y + 0.6 * k), (x - 2.6 * k, y - 1.8 * k), (x + 2.8 * k, y - 2.0 * k),
                      (x + 5.4 * k, y + 0.2 * k), (x + 2.2 * k, y + 2.0 * k), (x - 3.0 * k, y + 1.8 * k)])
        Poly([(px + 0.6, py + 0.9) for (px, py) in scale.pts]).draw(d, fill=shade(CINDER, 0.9))
        cel(d, scale, mix(CINDER, lit(CINDER, 1.0), 0.16), sh=(1.0 * k, 1.0 * k), tone=CINDER, line=False)
    if f in (1, 3):
        for (x, y) in spots(r, 1, 8.0, 2.6, 2.6, gap=12.0, lim=0.8, taken=taken):
            _crackline(d, r, x, y, 15.0, shade(CINDER, 1.3), lit(CINDER, 0.3), 0.9)


def _dead_grass(d, f, r):
    """The graveyard's grass, by moonlight: the meadow's tufts, grey-green."""
    _grass(d, f, r, base=DEAD_GRASS)


def _dune(d, f, r):
    """Deep desert sand: its gold to its edge, a lay of it paler where the wind has scoured it and one a shade deeper,
    and long ripples the wind left, each a lit crest over its lee, two or three a cell and each somewhere else."""
    ground_fill(d, DUNE)
    _lays(d, r, DUNE, 1, 1, lit_k=0.4, deep_k=0.3)
    for (x, y) in spots(r, (2, 3, 2, 3)[f], 10.0, 2.4, 2.2, gap=11.0, lim=0.84):
        _wind_ripple(d, x, y, r.uniform(17.0, 21.0), DUNE, r.uniform(0.95, 1.15), crest_k=0.6, lee_k=0.42)


def _skeleton_tree(f, tall):
    """A bare tree's trunk and branches, as point lists with half-widths: variant f of four, two of them the other two
    mirrored. `tall` 1 is a full crown, less a tree broken short. Each limb bends at its knee, as an old branch does,
    and its end forks into two twigs."""
    flip = -1 if f in (1, 3) else 1
    alt = f >= 2

    def P(pts):
        return [(40 + (x - 40) * flip, 96 - (96 - y) * (tall if y < 60 else 1.0)) for (x, y) in pts]
    trunk = (P([(40, 96), (38.6, 82), (41.8, 66), (39.6, 52)]), [5.6, 4.6, 3.7, 2.8])
    if not alt:
        main = [
            ([(41, 68), (48, 61), (51, 54), (57, 43)], [2.7, 2.2, 1.8, 1.0]),
            ([(40, 53), (35, 47), (32, 39), (26, 29)], [2.7, 2.1, 1.7, 0.9]),
            ([(40, 53), (44.5, 45), (42.5, 37), (44, 25)], [2.5, 1.9, 1.5, 0.8]),
            ([(39, 80), (32, 75), (27, 69), (21, 64)], [2.3, 1.8, 1.4, 0.8]),
        ]
        twigs = [([(51, 54), (59, 54)], [1.4, 0.6]), ([(32, 39), (24, 41)], [1.4, 0.6]),
                 ([(42.5, 37), (50, 31)], [1.3, 0.6])]
    else:
        main = [
            ([(41, 70), (47, 66), (53, 61), (60, 52)], [2.7, 2.1, 1.7, 0.9]),
            ([(40, 53), (34, 49), (29, 43), (23, 35)], [2.7, 2.1, 1.7, 0.9]),
            ([(40, 53), (40.5, 46), (43, 37), (46, 25)], [2.5, 1.9, 1.5, 0.8]),
            ([(39.5, 76), (33, 70), (30, 63), (27, 55)], [2.1, 1.7, 1.3, 0.8]),
        ]
        twigs = [([(53, 61), (55, 52)], [1.4, 0.6]), ([(29, 43), (28, 35)], [1.4, 0.6]),
                 ([(41.5, 41), (35, 31)], [1.3, 0.6])]
    limbs = [(P(pts), ws) for (pts, ws) in main]
    for (pts, ws) in main:      # each limb's end forks
        (x0, y0), (x1, y1) = pts[-2], pts[-1]
        a = math.atan2(y1 - y0, x1 - x0)
        for s in (-1, 1):
            b = a + s * 0.5
            twigs.append(([(x1 - math.cos(a) * 1.2, y1 - math.sin(a) * 1.2), (x1 + math.cos(b) * 5.0, y1 + math.sin(b) * 5.0)],
                          [0.8, 0.45]))
    limbs += [(P(pts), ws) for (pts, ws) in twigs]
    return trunk, limbs


def _bare_tree(d, f, col, tall=1.0, lit_k=0.5):
    """A bare tree drawn with character: roots flaring from its foot, a crooked trunk and limbs forking into twigs, as
    one mass inked round, lit down every left edge and in shade down every right, bark cracks up the trunk."""
    trunk, limbs = _skeleton_tree(f, tall)
    flip = -1 if f in (1, 3) else 1
    roots = [Poly([(31, 97.4), (35.8, 88), (44.2, 88), (49, 97.4), (40, 98.8)]),
             Limb([(37, 92), (33, 96), (28, 97.6)], [1.8, 1.2, 0.5]), Limb([(43, 92), (47.5, 95.5), (52.5, 97.4)], [1.8, 1.2, 0.5])]
    parts = roots + [Limb(trunk[0], trunk[1], cap=False)] + [Limb(pts, ws) for (pts, ws) in limbs]
    lay = d.sub()
    for p in parts:
        p.draw(lay, fill=col)
    m = lay.sub()
    for p in parts:
        p.draw(m, fill=(255, 255, 255))
    sh = lay.sub()
    for p in parts:
        p.draw(sh, fill=shade(col, 1.0))
    for p in parts:
        p.shift(-1.7, -0.5).draw(sh, fill=CLEAR)
    hi = lay.sub()
    for p in parts:
        p.draw(hi, fill=lit(col, lit_k))
    for p in parts:
        p.shift(1.1, 0.5).draw(hi, fill=CLEAR)
    lay.merge(sh, clip=m)
    lay.merge(hi, clip=m)
    for (y0, y1, dx) in ((94, 80, -1.4), (86, 70, 1.3), (74, 60, -0.6)):
        x0 = 40 + dx * flip
        stroke(lay, [(x0, y0), (x0 + 0.8 * flip, (y0 + y1) / 2.0), (x0 - 0.2 * flip, y1)], 0.55, shade(col, 1.9))
    _ring(lay, ink(col), 1.2)
    d.merge(lay)
    return trunk, limbs


def _charred_tree(d, f, r):
    """A tree the fire has been through: black, broken short, ash grey along its lit edges and embers still alight in
    the cracks of its bark. One with embers at the ends of its branches, one snapped off with its heart still glowing,
    one split down its middle, one burnt down to a smoking stump of a trunk with one limb left."""
    shadow(d, 40, 94, 18, 7)
    col = (72, 56, 64)
    flip = -1 if f in (1, 3) else 1
    if f == 3:
        stump = [Poly([(30.5, 97.4), (34.5, 89), (35.8, 70), (38, 66), (40.5, 69), (42.5, 64), (44.2, 70), (45.2, 89), (49.5, 97.4),
                       (40, 98.8)]), Limb([(43.5, 78), (50, 72), (55, 62), (53, 54)], [2.4, 2.0, 1.4, 0.8])]
        lay = d.sub()
        for p in stump:
            cel(lay, p, col, sh=(2.2, 0.0), hi=(0.9, 0.0), hi_tone=lit(col, 0.6), line=False)
        _ring(lay, ink(col), 1.2)
        d.merge(lay)
        cel(d, Ell(39.6, 67.6, 3.2, 1.4), EMBER, sh=None, line_color=shade(EMBER, 1.4), lw=0.5)
        Ell(39.2, 67.4, 1.5, 0.6).draw(d, fill=EMBER_HOT)
        wisp = d.sub()      # a wisp of smoke curling up off it
        Limb([(39.6, 65), (41.6, 59), (38.6, 53), (40.2, 48)], [1.1, 1.9, 2.1, 0.8], cap=True).draw(
            wisp, fill=(170, 160, 168, 110))
        Limb([(39.6, 64), (41.0, 59), (38.4, 54)], [0.5, 0.8, 0.5], cap=True).draw(wisp, fill=(214, 206, 210, 110))
        d.merge(wisp)
        cracks = [((40.5, 90), (39.4, 84), (41.2, 78)), ((36.8, 82), (37.6, 76))]
    else:
        trunk, limbs = _bare_tree(d, f, col, tall=(0.82, 0.62, 0.8, 0.0)[f], lit_k=0.9)
        cracks = [((40.5 + 0.6 * flip, 90), (39.6, 84), (41.0, 78)), ((40.2, 74), (39.4, 68), (40.6, 62))]
        if f == 1:          # snapped off at the top, its heart glowing in the break
            x, y = trunk[0][-1]
            cel(d, Ell(x, y + 0.5, 3.0, 1.3), EMBER, sh=None, line_color=shade(EMBER, 1.4), lw=0.5)
            Ell(x - 0.4, y + 0.3, 1.5, 0.6).draw(d, fill=EMBER_HOT)
        if f == 2:          # split down its middle, the split glowing
            cracks = [((40.5, 88), (39.6, 82), (40.8, 76)), ((40.0, 66), (39.2, 60), (40.4, 55))]
        for (pts, ws) in (limbs[0], limbs[1], limbs[2]) if f != 1 else (limbs[0], limbs[3]):
            x, y = pts[-1]
            cel(d, Ell(x, y, 1.9, 1.9), EMBER, sh=None, line_color=shade(EMBER, 1.4), lw=0.5)
            Ell(x - 0.4, y - 0.4, 0.9, 0.9).draw(d, fill=EMBER_HOT)
    for c in cracks:
        stroke(d, [(40 + (x - 40) * flip, y) for (x, y) in c], 2.0, EMBER)
        stroke(d, [(40 + (x - 40) * flip, y) for (x, y) in c], 0.8, EMBER_HOT)


def _dead_tree(d, f, r):
    """A bare tree in the graveyard, grey-violet in the moonlight, gnarled, its limbs forking into twigs, a hollow in its
    trunk; a crow on one, a last few leaves on another, an owl looking out of the hollow of a third."""
    shadow(d, 40, 94, 19, 7)
    col = (128, 114, 138)
    trunk, limbs = _bare_tree(d, f, col, tall=(1.0, 1.0, 0.9, 0.96)[f])
    flip = -1 if f in (1, 3) else 1
    hx = 40 + 0.4 * flip
    owl = f == 3
    cel(d, Ell(hx, 76, 2.9 if owl else 2.3, 3.8 if owl else 3.4), (46, 36, 58), sh=None, line_color=ink(col), lw=0.7)
    if owl:
        for s in (-1, 1):
            Ell(hx + s * 1.25, 75.4, 1.05, 1.1).draw(d, fill=(255, 214, 90))
            Ell(hx + s * 1.25, 75.6, 0.45, 0.6).draw(d, fill=(30, 20, 30))
        Poly([(hx - 0.5, 76.8), (hx + 0.5, 76.8), (hx, 78.0)]).draw(d, fill=(214, 170, 90))
    if f == 1:
        x, y = limbs[0][0][1]
        crow = (52, 48, 70)
        blob(d, [Ell(x, y - 4.2, 3.6, 2.8), Ell(x - 2.6 * flip, y - 6.4, 2.2, 2.0),
                 Poly([(x + 2.5 * flip, y - 4.5), (x + 7.5 * flip, y - 2.6), (x + 2.5 * flip, y - 2.4)])],
             crow, sh=(0.6, 0.6), lw=0.8)
        Poly([(x - 4.4 * flip, y - 6.6), (x - 7.2 * flip, y - 5.8), (x - 4.4 * flip, y - 5.4)]).draw(d, fill=(238, 186, 80))
        Ell(x - 3.0 * flip, y - 6.8, 0.5, 0.5).draw(d, fill=(255, 255, 255))
    elif f == 2:
        for (pts, ws) in limbs[:4]:
            x, y = pts[-1]
            leaf(d, x, y + 1, 70, 5.5, 3.0, (196, 120, 96), vein=False)
            leaf(d, x - 3, y + 4, 110, 4.5, 2.6, (214, 150, 92), vein=False)


def _magma_rock(d, f, r):
    """Boulders thrown out of the volcano, still hot inside: dark rock in chunky facets (`_facet_rock`), split by cracks
    that glow. One big boulder, a big one and a small, a spire of it standing up, a heap of three."""
    shadow(d, 40, 94, 20, 7)
    rock = (92, 72, 84)
    sets = (
        [(40, 92.5, 15, 19, 1)],
        [(35, 92, 13, 15, 2), (52, 94, 7, 8, 3)],
        [(41, 92.5, 9.5, 25, 4), (27, 94.5, 6, 6, 5)],
        [(33, 91, 9.5, 12, 6), (49, 92, 9, 11, 7), (40, 95.5, 7.5, 8, 8)],
    )[f]
    for (x, y, w, h, seed) in sets:
        shape, top_f = _facet_rock(d, x, y, w, h, rock, seed + 40 + 10 * f, crack=False, top_k=0.4)
        rr = random.Random(seed * 31 + f)
        cracks = [[(x - w * 0.3, y - h * 0.9), (x - w * 0.05, y - h * 0.55), (x + w * 0.1, y - h * 0.2), (x - w * 0.05, y + 0.5)],
                  [(x - w * 0.05, y - h * 0.55), (x + w * 0.45, y - h * 0.45), (x + w * 0.8, y - h * 0.6)]]
        if w > 10:
            cracks.append([(x + w * 0.1, y - h * 0.2), (x - w * 0.5, y - h * 0.12), (x - w * 0.9, y - h * 0.3)])
        cracks = [[(px + rr.uniform(-0.6, 0.6), py + rr.uniform(-0.6, 0.6)) for (px, py) in c] for c in cracks]

        def glow(layer, cracks=cracks, big=w > 10):
            for c in cracks:
                stroke(layer, c, 3.0 if big else 2.2, (190, 60, 30))
            for c in cracks:
                stroke(layer, c, 2.0 if big else 1.5, EMBER)
            for c in cracks:
                stroke(layer, c, 0.8 if big else 0.6, EMBER_HOT)
        clipped(d, shape, glow)
        shape.draw(d, fill=None, outline=ink(shade(rock, 0.8)), width=1.2)


def _headstone(x, top, w, base=94.0, pointed=False):
    """A headstone's face: straight sides and a round (or pointed) top."""
    if pointed:
        return Poly([(x - w, base), (x - w, top + w * 0.9), (x, top - w * 0.25), (x + w, top + w * 0.9), (x + w, base)])
    return Poly([(x - w, base)] + arc_pts(x, top + w, w, w, 180, 360, 12) + [(x + w, base)])


def _grave_tufts(d, pts):
    for (x, y) in pts:
        tuft(d, x, y, shade(DEAD_GRASS, 0.9), 1.3)


def _tombstone(d, f, r):
    """A grave's marker, a slab of stone with its thickness to it, on a base: a round headstone carved with a cross,
    flowers left at its foot; a ringed cross, moss at its foot; a leaning slab split by a crack, a skull before it; a
    pointed one grown with moss, a candle burning down at its foot. Each carving cut in with its lower lip lit."""
    stone = GRAVE
    moss = (108, 150, 112)
    line = ink(shade(stone, 0.9))
    shadow(d, 40, 95.5, 17, 6)
    lay = d.sub()

    def base(x0, x1):
        Poly([(x0, 91.0), (x1, 91.0), (x1 + 2.4, 89.2), (x0 + 2.4, 89.2)]).draw(lay, fill=lit(stone, 0.25))
        cel(lay, RRect(x0, 91.0, x1, 96.6, 1.0), shade(stone, 0.45), sh=(0.0, 1.4), tone=shade(stone, 0.9), line=False)
        Poly([(x1, 91.0), (x1 + 2.4, 89.2), (x1 + 2.4, 94.8), (x1, 96.6)]).draw(lay, fill=shade(stone, 1.2))
        stroke(lay, [(x0 + 0.6, 91.3), (x1 - 0.4, 91.3)], 0.5, lit(stone, 0.6))
    if f == 0:
        base(27.5, 51.5)
        face = _headstone(39.5, 65.5, 10.5, base=91.4)
        _gravestone_slab(lay, face, stone, 50.0, 76.1, 91.0)
        cel(lay, face, stone, sh=(1.8, 0.0), hi=(0.9, 0.9), hi_tone=lit(stone, 0.6), line=False)
        _crack2(lay, [(39.5, 69.5), (39.5, 78.0)], stone, 0.9)
        _crack2(lay, [(35.6, 72.4), (43.4, 72.4)], stone, 0.9)
        for (y, w) in ((81.0, 5.6), (85.0, 4.2)):
            _crack2(lay, [(39.5 - w, y), (39.5 + w, y)], stone, 0.6)
        _chip(lay, 47.6, 68.4, 0.9, stone, -1)
        # flowers left at its foot, tied, leaning on the base
        for (sx, ang) in ((44.6, -58), (45.6, -70), (46.6, -84)):
            stroke(lay, [(sx, 97.4), (sx + 6.2 * math.cos(math.radians(ang)), 97.4 + 6.2 * math.sin(math.radians(ang)))], 0.55,
                   (70, 128, 64))
        for (bx, by, c) in ((47.4, 92.0, (248, 246, 236)), (49.6, 91.2, (250, 214, 96)), (47.2, 89.4, (248, 246, 236))):
            bloom(lay, bx, by, c, 0.85)
        stroke(lay, [(45.2, 95.6), (46.8, 95.0)], 0.7, (200, 60, 70))
        _grave_tufts(lay, ((27.5, 97.4),))
    elif f == 1:
        base(29.0, 50.5)
        cross = Poly([(36.6, 91.4), (36.6, 74), (29.4, 74), (29.4, 67.6), (36.6, 67.6), (36.6, 60.5), (43.4, 60.5), (43.4, 67.6),
                      (50.6, 67.6), (50.6, 74), (43.4, 74), (43.4, 91.4)])
        ring = Poly(arc_pts(40, 70.8, 8.2, 8.2, 0, 360, 28)[:-1])
        hole = Poly(arc_pts(40, 70.8, 5.6, 5.6, 0, 360, 24)[:-1])
        for i in range(6, 0, -1):
            t = i / 6.0
            cross.shift(2.2 * t, -1.6 * t).draw(lay, fill=lit(stone, 0.3))
            ring.shift(2.2 * t, -1.6 * t).draw(lay, fill=lit(stone, 0.3))
        Poly([(50.6, 67.6), (52.8, 66.0), (52.8, 72.4), (50.6, 74)]).draw(lay, fill=shade(stone, 1.15))
        Poly([(43.4, 74), (45.6, 72.4), (45.6, 89.8), (43.4, 91.4)]).draw(lay, fill=shade(stone, 1.15))
        ring.draw(lay, fill=stone)
        hole.draw(lay, fill=shade(stone, 1.5))
        cel(lay, cross, stone, sh=(1.6, 0.0), hi=(0.8, 0.8), hi_tone=lit(stone, 0.6), line=False)
        stroke(lay, arc_pts(40, 70.8, 8.2, 8.2, 200, 290, 8), 0.7, lit(stone, 0.6))
        for (a, b) in (((40, 61.5), (40, 65)), ((40, 77), (40, 88))):
            _crack2(lay, [a, b], stone, 0.5)
        Ell(40, 70.8, 1.6, 1.6).draw(lay, fill=shade(stone, 0.9))
        _moss_on(lay, [Ell(31.0, 94.6, 4.6, 2.4), Ell(35.2, 92.6, 3.0, 1.8)], moss)
        _grave_tufts(lay, ((51.5, 97.2),))
    elif f == 2:
        base(29.0, 50.0)
        slab = Poly(xform([(-9.5, 0), (-9.5, -21.5), (-6, -25.5), (6, -25.5), (9.5, -21.5), (9.5, 0)], 41, 92.5, 9))
        for i in range(6, 0, -1):
            t = i / 6.0
            slab.shift(2.4 * t, -1.6 * t).draw(lay, fill=shade(stone, 0.9) if t > 0.0 else stone)
        stroke(lay, xform([(-6, -25.5), (6, -25.5), (9.5, -21.5)], 41 + 2.4, 92.5 - 1.6, 9), 1.2, lit(stone, 0.35))
        cel(lay, slab, stone, sh=(1.8, 0.0), hi=(0.9, 0.9), hi_tone=lit(stone, 0.6), line=False)
        _crack2(lay, [(43.2, 64.6), (40.8, 70.5), (44.4, 75.5), (42.0, 82.0), (43.4, 88.0)], stone, 0.85)
        _chip(lay, 49.2, 66.5, 1.1, stone, -1)
        # a skull before it, jaw in the grass
        cel(lay, Ell(30.6, 92.0, 4.8, 4.2), BONE, sh=(1.0, 0.8), hi=(0.6, 0.6), hi_tone=(255, 252, 244), line_color=ink(BONE),
            lw=0.7)
        cel(lay, RRect(28.2, 94.4, 33.0, 97.6, 0.8), shade(BONE, 0.3), sh=None, line_color=ink(BONE), lw=0.6)
        for ex in (28.8, 32.2):
            Ell(ex, 92.4, 1.2, 1.4).draw(lay, fill=(56, 46, 72))
        Poly([(30.4, 94.2), (31.0, 94.2), (30.7, 95.4)]).draw(lay, fill=(56, 46, 72))
        for tx in (29.4, 30.6, 31.8):
            stroke(lay, [(tx, 95.0), (tx, 96.6)], 0.35, shade(BONE, 1.3))
        _grave_tufts(lay, ((52.6, 97.0), (26.0, 97.6)))
    else:
        base(29.0, 50.0)
        face = _headstone(39.4, 63.5, 9.4, base=91.4, pointed=True)
        _gravestone_slab(lay, face, stone, 48.8, 72.0, 91.0)
        cel(lay, face, stone, sh=(1.8, 0.0), hi=(0.9, 0.9), hi_tone=lit(stone, 0.6), line=False)
        cel(lay, Ell(39.4, 72.6, 3.6, 3.6), shade(stone, 0.9), sh=(-0.8, -0.8), tone=shade(stone, 1.6), line=False)
        _crack2(lay, [(34.8, 82.0), (44.0, 82.0)], stone, 0.7)
        _crack2(lay, [(36.4, 85.6), (42.4, 85.6)], stone, 0.55)

        def growth(layer):
            blob(layer, [Ell(31.4, 70, 5, 4), Ell(33.6, 64, 4, 3.4), Ell(30.6, 77, 3, 3), Ell(46.6, 88.6, 3.2, 2.6)], moss,
                 sh=(0.8, 0.8), lw=0.6)
            for (x, y) in ((32.2, 66.6), (30.6, 72.0)):
                Ell(x, y, 1.4, 1.0).draw(layer, fill=lit(moss, 0.6))
        clipped(lay, face, growth)
        _moss_on(lay, [Ell(30.6, 95.0, 5, 2.6), Ell(48.6, 95.4, 3.6, 2.2)], moss)
        # a candle burning down at its foot, wax run down it
        wax = (244, 236, 214)
        cel(lay, RRect(44.4, 89.6, 47.6, 96.6, 0.8), wax, sh=(1.0, 0.0), line_color=ink(wax), lw=0.5)
        Ell(45.2, 91.4, 0.8, 1.4).draw(lay, fill=lit(wax, 0.5))
        stroke(lay, [(46.0, 89.4), (46.0, 88.2)], 0.4, (60, 50, 50))
    _done(d, lay, line, 1.15)
    if f == 3:
        _flame(d, 46.0, 86.8, 0.75)
        _warmth(d, 46.0, 86.6, 7.0, (255, 200, 110), 0.65)


def _flame(d, x, y, k=1.0):
    """A candle's flame: a teardrop of orange with a pale heart."""
    cel(d, Poly([(x, y - 5.2 * k), (x + 2.0 * k, y - 1.6 * k), (x + 1.5 * k, y + 0.6 * k), (x, y + 1.3 * k),
                 (x - 1.5 * k, y + 0.6 * k), (x - 2.0 * k, y - 1.6 * k)]), EMBER, sh=None, lw=0.7)
    Poly([(x, y - 2.8 * k), (x + 0.9 * k, y - 0.4 * k), (x, y + 0.6 * k), (x - 0.9 * k, y - 0.4 * k)]).draw(d, fill=EMBER_HOT)


def _lamp_head(lay, x, y, w, h, frame, glass=CANDLE, roof=True, sway=0.0):
    """A lantern's head hung or standing with its foot at (x, y): panes of lit glass in a frame, a flame in it, a cap of
    the frame's metal with a ring on top. Lit glass is warm, white where the flame is behind it."""
    hw = w / 2.0
    box = Poly([(x - hw * 0.86, y), (x - hw, y - h), (x + hw, y - h), (x + hw * 0.86, y)])
    box.draw(lay, fill=glass)
    clipped(lay, box, lambda layer: (Poly([(x + hw * 0.35, y - h - 2), (x + hw + 2, y - h - 2), (x + hw + 2, y + 2),
                                           (x + hw * 0.35, y + 2)]).draw(layer, fill=mix(glass, (255, 150, 70), 0.35)),
                                     Ell(x - hw * 0.2 + sway, y - h * 0.48, hw * 0.34, h * 0.28).draw(layer, fill=(255, 244, 196))))
    _flame(lay, x - hw * 0.15 + sway, y - h * 0.3, 0.6 * w / 12.0)
    for xx in (x - hw * 0.93, x + hw * 0.93):
        stroke(lay, [(xx, y - h + 0.3), (xx, y - 0.3)], 0.9, frame)
    stroke(lay, [(x + hw * 0.32, y - h + 0.3), (x + hw * 0.28, y - 0.3)], 0.6, frame)
    cel(lay, RRect(x - hw - 0.6, y - 0.4, x + hw + 0.6, y + 2.2, 0.8), frame, sh=(0.0, 0.8), hi=(0.5, 0.5),
        hi_tone=lit(frame, 0.9), line=False)
    if roof:
        cel(lay, Poly([(x - hw - 2.6, y - h + 0.8), (x - hw * 0.55, y - h - 4.6), (x + hw * 0.55, y - h - 4.6),
                       (x + hw + 2.6, y - h + 0.8)]), frame, sh=(1.6, 0.0), hi=(0.6, 0.6), hi_tone=lit(frame, 0.9), line=False)
        cel(lay, Poly([(x - hw * 0.3, y - h - 4.4), (x, y - h - 7.6), (x + hw * 0.3, y - h - 4.4)]), frame, sh=None, line=False)
        stroke(lay, arc_pts(x, y - h - 9.0, 1.4, 1.4, 0, 360, 10), 0.6, frame)
        _glint(lay, x - hw * 0.5, y - h - 2.0, 0.55)


def _fire_pit(lay, cx, y, rx, depth, col, rim=None):
    """A bowl of fire seen from a little above: the bowl lit down its left, its rim, coals glowing in it."""
    ry = rx * 0.32
    bowl = Poly(arc_pts(cx, y, rx, depth, 0, 180, 16))
    bowl.draw(lay, fill=col)
    _cyl_bands(lay, bowl, cx, rx, col)
    Ell(cx, y, rx, ry).draw(lay, fill=rim or lit(col, 0.5))
    Ell(cx, y + 0.3, rx - 2.0, ry - 1.0).draw(lay, fill=(104, 40, 40))
    for (dx, dy, k) in ((-0.5, 0.2, 1.0), (0.05, -0.35, 0.9), (0.5, 0.25, 1.0), (-0.15, 0.4, 0.8)):
        Ell(cx + dx * (rx - 3), y + 0.3 + dy * (ry - 1.4), 2.1 * k, 1.1 * k).draw(lay, fill=EMBER)
        Ell(cx + dx * (rx - 3) - 0.4, y + dy * (ry - 1.4), 0.9 * k, 0.5 * k).draw(lay, fill=EMBER_HOT)
    stroke(lay, arc_pts(cx, y, rx, ry, 190, 265, 6), 0.8, lit(col, 1.2))


def _sparks(d, x, y, sparks, col=EMBER_HOT):
    """Sparks flying off a fire standing on (x, y): (dx, up, size) each, drawn over the inked thing (a speck inside its
    ring was all ink)."""
    for (dx, dy, k) in sparks:
        Ell(x + dx, y - dy, 1.1 * k, 1.1 * k).draw(d, fill=col)
        Ell(x + dx - 0.25 * k, y - dy - 0.25 * k, 0.45 * k, 0.45 * k).draw(d, fill=(255, 252, 230))


def _lantern(d, f, r):
    """Light in the graveyard: an iron lamp on its post; a carved pumpkin with a friendly face lit from inside (not the
    Hollow's Lantern Jack, whose cut eyes slant over a jagged grin); a lamp hung from a crooked post; candles burnt
    down on a stone, wax run over it. The light is the game's (TerrainPainter); its warmth is on what is beside it."""
    iron = (74, 70, 96)
    lay = d.sub()
    if f == 0:
        shadow(d, 40, 95.5, 11, 5)
        _vbox(lay, 0.42, 0.58, 0.42, 0.58, 0, 4.0, shade(iron, 0.2))
        _vcyl(lay, 40, 87.0, 1.6, 25.0, iron, ry=0.7, cap=False)
        _vcyl(lay, 40, 66.0, 2.6, 2.0, iron, ry=1.0)
        _lamp_head(lay, 40, 63.0, 12.0, 12.6, iron)
        glow_at = (39, 56)
    elif f == 1:
        shadow(d, 40, 95.5, 15, 6)
        pumpkin = (240, 138, 52)
        body = [Ell(40, 86, 8.5, 9.5), Ell(32.5, 86.5, 7.0, 8.6), Ell(47.5, 86.5, 7.0, 8.6)]
        blob(lay, body, pumpkin, sh=(2.8, 1.8), tone=shade(pumpkin, 1.0), lw=0.0, line=False)
        for x in (35.2, 44.8):
            stroke(lay, arc_pts(x + (1.6 if x < 40 else -1.6), 86, 2.2, 8.0, 100 if x < 40 else -80, 260 if x < 40 else 80, 8),
                   0.7, shade(pumpkin, 1.4))
        Ell(31.0, 82.0, 2.2, 3.4).draw(lay, fill=lit(pumpkin, 0.7))
        cel(lay, Poly([(38.6, 77.5), (39.0, 72.0), (42.4, 71.0), (41.8, 77.5)]), (110, 150, 84), sh=(0.6, 0.0), line=False)
        leaf(lay, 43.0, 75.6, -20, 6.0, 3.6, (96, 156, 76), vein=False)
        stroke(lay, [(37.6, 76.4), (35.0, 74.0), (34.6, 71.2)], 0.6, (96, 156, 76))
        # a friendly face cut in it, lit from inside: round eyes, a smile with one tooth
        for ex in (35.4, 44.6):
            Ell(ex, 84.4, 2.3, 2.6).draw(lay, fill=(255, 220, 120))
            Ell(ex - 0.6, 83.6, 0.9, 1.0).draw(lay, fill=(255, 250, 222))
        mouth = Poly(arc_pts(40, 88.6, 6.4, 3.8, 0, 180, 12) + [(40 + 6.4, 88.6)])
        mouth.draw(lay, fill=(255, 210, 110))
        Poly([(38.6, 88.4), (41.4, 88.4), (40.0, 90.6)]).draw(lay, fill=pumpkin)
        glow_at = (40, 86)
    elif f == 2:
        shadow(d, 40, 95.5, 13, 5)
        wood = (120, 96, 82)
        _vbox(lay, 0.40, 0.56, 0.42, 0.58, 0, 4.0, shade(iron, 0.2))
        post = Poly([(35.6, 88), (36.2, 48), (38.6, 48), (39.2, 88)])
        post.draw(lay, fill=wood)
        _cyl_bands(lay, post, 37.4, 1.8, wood, tones=(lit(wood, 0.5), shade(wood, 0.6), shade(wood, 1.2)))
        _grain(lay, (37.0, 84), (37.4, 52), shade(wood, 1.2), 0.4, 0.35, 5)
        crook = [(37.4, 49.0), (38.6, 42.6), (43.6, 39.6), (48.8, 41.4), (50.2, 45.6)]
        stroke(lay, crook, 2.6, wood)
        stroke(lay, [(x - 0.4, y - 0.6) for (x, y) in crook[:4]], 0.7, lit(wood, 0.6))
        stroke(lay, [(50.2, 45.6), (50.2, 48.6)], 0.6, iron)
        _lamp_head(lay, 50.2, 62.0, 10.0, 10.4, iron, sway=0.6)
        glow_at = (49.6, 56)
    else:
        shadow(d, 40, 95.5, 16, 6)
        slab = _boulder(40, 91, 13, 6.5, 77)
        cel(lay, slab, shade(GRAVE, 0.6), sh=(3.0, 1.6), hi=(0.8, 0.8), hi_tone=lit(GRAVE, 0.1), line=False)
        wax = (244, 236, 216)
        Poly([(29.0, 89.0), (51.0, 89.0), (49.6, 91.4), (30.4, 91.6)]).draw(lay, fill=wax)
        for (x, top, w) in ((33.5, 78, 2.4), (40.5, 70, 2.6), (47, 80.5, 2.2)):
            cel(lay, Poly([(x - w, 89.6), (x - w, top), (x + w, top), (x + w, 89.6)]), wax, sh=(w * 0.5, 0.0), tone=(214, 204, 184),
                line=False)
            Ell(x, top, w, w * 0.4).draw(lay, fill=lit(wax, 0.6))
            stroke(lay, [(x - w * 0.5, top + 0.4), (x - w * 0.55, top + 4.6)], 0.9, lit(wax, 0.5))
            stroke(lay, [(x, top - 0.2), (x, top - 1.4)], 0.4, (60, 50, 50))
        glow_at = (40.5, 72)
    _done(d, lay, ink(shade(iron, 0.4)) if f != 1 else ink((240, 138, 52)), 1.15)
    if f == 3:
        for (x, top) in ((33.5, 78), (40.5, 70), (47, 80.5)):
            _flame(d, x, top - 2.6, 1.0)
    _warmth(d, glow_at[0], glow_at[1], 13 if f != 1 else 14, (255, 200, 110), 0.55)


def _cypress(d, f, r):
    """A cypress, the graveyard's tree: a tall dark flame on a short trunk, its edge in soft tufts, lit down its left
    in the moonlight and deep down its right, tufts of leaves marked up it in staggered rows of upturned strokes. One
    straight and tall, one bent over at its tip, a pair side by side, one short and fat."""
    col = (64, 112, 104)
    bark = (112, 88, 96)

    def flame_tree(x, top, w, foot=88.5, lean=0.0, bend=0.0, trunk_w=2.4):
        cel(d, Poly([(x - trunk_w * 1.15, 97), (x - trunk_w * 0.9, foot - 2), (x + trunk_w * 0.9, foot - 2),
                     (x + trunk_w * 1.15, 97)]), bark, sh=(1.2, 0.0), lw=1.0)
        span = foot - top
        prof = lambda t: (0.62 + 0.38 * math.sin(t / 0.2 * math.pi / 2.0)) if t < 0.2 else max(0.0, (1.0 - t) / 0.8) ** 0.5

        def at(t, side):
            k = prof(t)
            bump = 0.16 * abs(math.sin(t * span / 6.0 * math.pi + (0.0 if side < 0 else 1.3)))
            cx = x + lean * t * 4 + bend * t ** 3 * 9
            return (cx + side * w * k * (1.0 - bump), foot - span * t)
        n = 40
        left = [at(i / float(n), -1) for i in range(n + 1)]
        right = [at(i / float(n), 1) for i in range(n + 1)]
        body = Poly(left + [(x + lean * 4 + bend * 9, top - 0.6)] + right[::-1])
        lay = d.sub()
        body.draw(lay, fill=col)
        m = lay.sub()
        body.draw(m, fill=(255, 255, 255))
        tone = lay.sub()
        body.shift(-w * 0.42, 0.6).draw(tone, fill=shade(col, 1.0))
        body.draw(tone, fill=None)
        # deep down the right, lit down the left
        sh = lay.sub()
        body.draw(sh, fill=shade(col, 1.1))
        body.shift(-w * 0.45, -1.0).draw(sh, fill=CLEAR)
        lay.merge(sh, clip=m)
        hl = lay.sub()
        Poly([at(t, -1) for t in (0.04, 0.2, 0.4, 0.6, 0.78, 0.9)] +
             [(at(t, -1)[0] + w * prof(t) * 0.5, at(t, -1)[1]) for t in (0.9, 0.78, 0.6, 0.4, 0.2, 0.04)]).draw(
            hl, fill=lit(col, 0.55))
        lay.merge(hl, clip=m)
        # tufts: upturned strokes in staggered rows, deep on the body and lit on the left
        rows = int(span / 6.5)
        tufts = lay.sub()
        for j in range(1, rows):
            t = j / float(rows)
            k = prof(t)
            for s in ((-0.35, 0.3) if j % 2 else (0.0, 0.6) if k > 0.3 else (0.1,)):
                cx, cy = at(t, -1)[0] + w * k * (1.0 + s), foot - span * t
                ww = w * k * 0.32 + 1.2
                c = lit(col, 0.9) if s < 0 else shade(col, 1.7)
                stroke(tufts, [(cx - ww, cy - 1.6), (cx - ww * 0.3, cy + 0.3), (cx + ww * 0.4, cy + 0.2), (cx + ww, cy - 1.8)], 0.6, c)
        lay.merge(tufts, clip=m)
        _ring(lay, ink(shade(col, 1.2)), 1.3)
        d.merge(lay)
    if f == 0:
        shadow(d, 40, 94, 14, 5.5)
        flame_tree(40, 18, 10)
    elif f == 1:
        shadow(d, 40, 94, 14, 5.5)
        flame_tree(39, 20, 10, lean=0.3, bend=1.0)
    elif f == 2:
        shadow(d, 40, 94, 17, 6)
        flame_tree(48, 30, 7.5, foot=90, trunk_w=1.8)
        flame_tree(34, 18, 8.5, trunk_w=2.0)
    else:
        shadow(d, 40, 94, 16, 6)
        flame_tree(40, 26, 12.5, trunk_w=2.6)


def _cactus(d, f, r):
    """A cactus, a ribbed green column lit down its left and in shade down its right, pale spines along its ribs: a
    saguaro holding up two arms, a tall single one in flower, a pair of fat barrels in flower, and a prickly pear, its
    pads stacked one on another with red fruit on their rims. No faces: the Dunes' Saguaro is the one with a face."""
    col = CACTUS
    rib = shade(col, 1.3)
    flower_col = (255, 122, 164)
    spine = (250, 246, 220)

    def column(L, pts, w, cap=True):
        body = Limb(pts, w, cap=cap)
        cel(L, body, col, sh=(w[0] * 0.55, 0.0) if isinstance(w, list) else (w * 0.55, 0.0), hi=(0.9, 0.0),
            hi_tone=lit(col, 0.55), line=False)
        return body

    if f == 3:      # a prickly pear
        shadow(d, 40, 95, 17, 6)
        pads = ((40, 84, 9.5, 11.5, 0), (29, 70, 7.5, 9.0, -25), (50, 66, 7.0, 8.5, 20), (40, 56, 6.0, 7.5, -5),
                (57, 81, 6.0, 7.0, 30))
        lay = d.sub()
        for (x, y, rx, ry, a) in pads:
            pad = Poly(xform([(math.cos(t) * rx, math.sin(t) * ry) for t in (i * math.pi / 14 for i in range(28))], x, y, a))
            cel(lay, pad, col, sh=(rx * 0.32, ry * 0.12), hi=(0.8, 0.8), hi_tone=lit(col, 0.6), line=True,
                line_color=ink(col), lw=0.9)
            for (u, v) in ((-0.4, -0.3), (0.3, -0.5), (0.0, 0.1), (-0.3, 0.45), (0.4, 0.3)):
                px, py = xform([(u * rx, v * ry)], x, y, a)[0]
                stroke(lay, [(px - 0.7, py - 0.7), (px + 0.7, py + 0.7)], 0.45, spine)
                stroke(lay, [(px + 0.7, py - 0.7), (px - 0.7, py + 0.7)], 0.45, spine)
        for (x, y) in ((24.5, 62.5), (31.5, 61.0), (52.5, 58.0), (40.5, 48.5)):
            cel(lay, Ell(x, y, 2.2, 2.6), (214, 50, 86), sh=(0.6, 0.5), hi=(0.4, 0.4), hi_tone=(255, 150, 170), line=True,
                line_color=(120, 20, 50), lw=0.5)
        _ring(lay, ink(shade(col, 0.6)), 0.9)
        d.merge(lay)
        return
    if f == 2:      # two barrels
        shadow(d, 40, 95, 16, 6)
        lay = d.sub()
        for (x, y, rx, ry) in ((34, 85, 10, 11.5), (50, 89.5, 7, 7.5)):
            cel(lay, Ell(x, y, rx, ry), col, sh=(rx * 0.32, ry * 0.15), hi=(0.9, 0.9), hi_tone=lit(col, 0.6), line=False)
            for k in (-0.62, -0.25, 0.12, 0.5):
                xs = x + k * rx
                pts = [(x + k * rx * math.sin(math.pi * t) * 1.0 + (0 if False else 0), y - ry * 0.95 + 2 * ry * 0.95 * t)
                       for t in (i / 8.0 for i in range(9))]
                pts = [(x + k * rx * math.sin(math.pi * (0.06 + 0.88 * t)), y - ry * 0.92 + ry * 1.84 * t) for t in (i / 8.0 for i in range(9))]
                stroke(lay, pts, 0.55, rib)
                for t in (0.25, 0.5, 0.75):
                    px, py = x + k * rx * math.sin(math.pi * (0.06 + 0.88 * t)), y - ry * 0.92 + ry * 1.84 * t
                    stroke(lay, [(px - 1.0, py - 0.6), (px + 0.2, py - 0.2)], 0.4, spine)
        _ring(lay, ink(shade(col, 0.6)), 1.0)
        d.merge(lay)
        bloom(d, 34, 73.8, flower_col, 1.7)
        bloom(d, 50, 82.2, (255, 190, 80), 1.3)
        return
    shadow(d, 40, 95, 15, 6)
    flip = 1 if f == 0 else -1
    top = (46, 40)[f]

    def X(x):
        return 40 + (x - 40) * flip
    arms = [[(X(40), 77), (X(29), 76), (X(27.6), 66), (X(28.2), 58)]]
    if f == 0:
        arms.append([(X(40), 69), (X(51), 68.4), (X(52.6), 60), (X(52.2), 52)])
    lay = d.sub()
    parts = [Limb([(40, 96), (40, top + 2)], [6.4, 5.8], cap=True)] + [Limb(a, [3.6, 3.9, 3.8, 3.5]) for a in arms]
    for p in parts:
        p.draw(lay, fill=col)
    m = lay.sub()
    for p in parts:
        p.draw(m, fill=(255, 255, 255))
    sh = lay.sub()
    for p in parts:
        p.draw(sh, fill=shade(col, 1.0))
    for p in parts:
        p.shift(-2.6, 0.0).draw(sh, fill=CLEAR)
    hi = lay.sub()
    for p in parts:
        p.draw(hi, fill=lit(col, 0.6))
    for p in parts:
        p.shift(1.2, 0.6).draw(hi, fill=CLEAR)
    lay.merge(sh, clip=m)
    lay.merge(hi, clip=m)
    for dx in (-3.0, 0.2, 3.2):
        stroke(lay, [(40 + dx, top + 3), (40 + dx * 1.05, 94)], 0.6, rib)
        for y in range(int(top) + 6, 93, 6):
            stroke(lay, [(40 + dx - 0.2, y), (40 + dx - 1.6, y - 1.2)], 0.4, spine)
    for a in arms:
        x, y = a[-1]
        stroke(lay, [(x, y + 1), (a[1][0], a[1][1] - 1.5)], 0.55, rib)
        for t in range(3):
            stroke(lay, [(x - 1.2, y + 4 + t * 5), (x - 2.6, y + 2.8 + t * 5)], 0.4, spine)
    _ring(lay, ink(shade(col, 0.6)), 1.2)
    d.merge(lay)
    if f == 1:
        bloom(d, 40, top - 3.6, flower_col, 1.8)
        bloom(d, 34.5, top + 1.5, (255, 190, 80), 1.1)
        x, y = arms[0][-1]
        bloom(d, x, y - 3.4, flower_col, 1.3)


def _obelisk(d, f, r):
    """Carved sandstone in the desert: an obelisk on its steps, glyphs cut down its lit face, a sun disc at its head; one
    broken, its top lying in the sand beside it; one capped in gold that catches the sun; a pair of drums with an eye cut
    in them and a band of glyphs. Corner on, lit left and in shade right, chipped along its corners."""
    st = SANDSTONE
    line = ink(shade(st, 1.0))
    shadow(d, 40, 95.5, 15, 6)
    lay = d.sub()
    if f in (0, 2):
        _vbox(lay, 0.36, 0.64, 0.36, 0.64, 0.0, 3.6, shade(st, 0.35))
        _vbox(lay, 0.39, 0.61, 0.39, 0.61, 3.6, 6.6, shade(st, 0.2))
        gold = (255, 206, 80)
        LF = _obelisk_shaft(lay, 89.1, 7.4, 38.0, 4.3, st, apex=(40, 26.0), cap=gold if f == 2 else None)
        for (y, kind) in ((49, 0), (57, 1), (65, 2), (73, 3), (81, 1)):
            _glyph(lay, *LF(0.48, y), kind, st)
        if f == 0:
            x, y = LF(0.5, 42.6)
            stroke(lay, arc_pts(x, y, 2.4, 2.2, 0, 360, 14), 0.7, shade(st, 2.0))
            for a in range(0, 360, 60):
                stroke(lay, [(x + math.cos(math.radians(a)) * 2.9, y + math.sin(math.radians(a)) * 2.7),
                             (x + math.cos(math.radians(a)) * 3.9, y + math.sin(math.radians(a)) * 3.6)], 0.45, shade(st, 1.8))
        else:
            _glint(lay, 37.6, 31.0, 1.0)
            stroke(lay, [(36.4, 35.2), (39.0, 29.4)], 0.6, (255, 246, 200))
        for (y, fl) in ((60.0, 1), (77.0, 1)):
            _chip(lay, 39.6, y, 0.9, st, -fl)
    elif f == 1:
        _vbox(lay, 0.36, 0.64, 0.36, 0.64, 0.0, 3.6, shade(st, 0.35))
        LF = _obelisk_shaft(lay, 91.6, 7.6, 62.0, 6.2, st)
        # the break: a lit, jagged section
        top = Poly([(40 - 6.2, 58.9), (37.0, 56.0), (39.0, 59.4), (42.4, 55.0), (44.0, 58.0), (46.2, 58.9), (40, 62.2)])
        top.draw(lay, fill=lit(st, 0.65))
        stroke(lay, [(35.4, 59.6), (38.6, 61.4)], 0.5, shade(st, 0.6))
        for (y, kind) in ((64, 2), (72, 0), (80, 1)):
            _glyph(lay, *LF(0.5, y), kind, st)
        _chip(lay, 39.6, 68.0, 0.9, st, -1)
        # what broke off it, in chunks at its foot
        _facet_rock(lay, 54.0, 97.6, 6.0, 5.6, st, 5201, lw=0.8, crack=False)
        _facet_rock(lay, 27.6, 95.8, 4.2, 3.8, shade(st, 0.2), 5202, lw=0.8, crack=False)
    else:
        for (y0, y1, w) in ((78.0, 96.0, 11.5), (61.0, 78.0, 10.0)):
            _vcyl(lay, 40, y1 - 2.4, w, y1 - 2.4 - y0, st, ry=3.0, lit_k=0.35)
            Ell(40, y0, w - 1.0, 2.3).draw(lay, fill=lit(st, 0.55))
            stroke(lay, arc_pts(40, y0, w - 1.0, 2.3, 200, 340, 8), 0.5, lit(st, 0.9))
        eye = Poly(arc_pts(40, 87.5, 5.6, 3.2, 180, 360, 10) + arc_pts(40, 87.5, 5.6, 2.3, 0, 180, 10)[1:-1])
        eye.draw(lay, fill=lit(st, 0.9))
        stroke(lay, eye.pts + [eye.pts[0]], 0.7, shade(st, 2.0))
        cel(lay, Ell(40, 87.4, 2.0, 2.0), (64, 150, 196), sh=(0.5, 0.5), line=False)
        Ell(39.4, 86.8, 0.6, 0.6).draw(lay, fill=(240, 252, 255))
        _crack2(lay, [(37.0, 90.8), (35.6, 94.0)], st, 0.65)
        for i in range(5):
            _glyph(lay, 32.4 + i * 3.8, 70.0 + (0.4 if i % 2 else 0.0), (i * 3) % 4, st)
        _chip(lay, 49.6, 64.0, 1.0, st, -1)
    _done(d, lay, line, 1.15)


def _bones(d, f, r):
    """What the desert keeps, bleached and shaded: a great beast's ribs over its spine, its horned skull, its two tusks
    arching up out of the sand, a heap of bones with a small skull on it."""
    shadow(d, 40, 95, 19, 6)
    b = BONE
    hole = (70, 58, 80)

    def shaded(parts, sh=(0.9, 0.6), lw=1.0):
        """Bone, bleached: its own pale tone, a shade side, a rim of light along its upper left, inked round."""
        lay = d.sub()
        for p in parts:
            p.draw(lay, fill=b)
        m = lay.sub()
        for p in parts:
            p.draw(m, fill=(255, 255, 255))
        t = lay.sub()
        for p in parts:
            p.draw(t, fill=shade(b, 0.9))
        for p in parts:
            p.shift(-sh[0], -sh[1]).draw(t, fill=CLEAR)
        lay.merge(t, clip=m)
        h_ = lay.sub()
        for p in parts:
            p.draw(h_, fill=(255, 253, 244))
        for p in parts:
            p.shift(0.6, 0.6).draw(h_, fill=CLEAR)
        lay.merge(h_, clip=m)
        _ring(lay, ink(b), lw)
        d.merge(lay)
    if f == 0:
        spine = [(22, 93), (31, 88.5), (42, 87), (52, 88.5), (60, 92.5)]
        parts = [Limb(spine, [1.7, 2.1, 2.3, 2.1, 1.5])]
        for (x, hgt) in ((28, 15), (35, 21), (42, 23), (49, 20), (55, 14)):
            parts.append(Limb([(x, 90)] + [(x + 3.2 * math.sin(t * 1.4), 90 - hgt * t) for t in (0.35, 0.7, 1.0)],
                              [2.0, 1.8, 1.5, 1.0]))
        shaded(parts)
        for (x, y) in ((24, 96.5), (57, 97)):
            pebble(d, x, y, 2.6, 1.6, shade(b, 0.4))
    elif f == 1:
        skull = [Ell(40, 82, 11.5, 10), RRect(34, 86, 46, 96.5, 2.4)]
        horns = [Limb([(30.5, 79), (22, 75), (19, 64)], [3.2, 2.5, 0.8]), Limb([(49.5, 79), (58, 75), (61, 64)], [3.2, 2.5, 0.8])]
        blob(d, horns, shade(b, 0.7), sh=(0.9, 0.5), lw=1.0 * PROP_INK)
        for (h0, h1) in (((28, 77.5), (26, 75.5)), ((24, 74), (22, 71)), ((52, 77.5), (54, 75.5)), ((56, 74), (58, 71))):
            stroke(d, [h0, h1], 0.5, shade(b, 1.5))
        shaded(skull, sh=(2.6, 1.3), lw=1.1)
        for ex in (35.2, 44.8):
            cel(d, Ell(ex, 82.5, 3.0, 3.4), hole, sh=None, line=False)
            Ell(ex - 0.6, 81.6, 1.2, 1.0).draw(d, fill=shade(hole, 1.0))
        Poly([(40, 86.5), (38.4, 90.4), (41.6, 90.4)]).draw(d, fill=hole)
        stroke(d, [(43.5, 75.5), (45.5, 78.5), (44.6, 80.6)], 0.55, shade(b, 1.6))
        for x in (37, 40, 43):
            stroke(d, [(x, 93.2), (x, 96)], 0.6, shade(b, 1.6))
    elif f == 2:    # a great beast's two tusks arching up out of the sand, a jaw half buried between them
        shaded([Limb([(30, 94), (24, 84), (23, 72), (28, 62), (34, 58)], [3.4, 3.2, 2.7, 2.0, 0.8]),
                Limb([(50, 94), (57, 86), (59, 74), (56, 64), (50, 60)], [3.4, 3.2, 2.7, 2.0, 0.8])], sh=(1.4, 0.4), lw=1.05)
        shaded([Poly([(32, 96.5), (34, 91.5), (46, 91.5), (48, 96.5), (40, 97.6)])], sh=(1.2, 0.6))
        for x in (36.5, 40, 43.5):
            cel(d, Poly([(x - 1.3, 92), (x, 89.2), (x + 1.3, 92)]), b, sh=None, line_color=ink(b), lw=0.5)
        for (x, y) in ((25.5, 96.5), (55, 97)):
            pebble(d, x, y, 2.4, 1.5, shade(b, 0.4))
        for (y0, x0) in ((88, 26.4), (80, 24.2), (86, 54.2), (78, 56.6)):
            stroke(d, [(x0 - 1.2, y0), (x0 + 1.4, y0 - 0.6)], 0.5, shade(b, 1.3))
    else:
        bones = [Limb([(26, 93), (44, 87)], [1.8, 1.8]), Limb([(34, 96), (55, 91)], [1.8, 1.8]),
                 Limb([(40, 84), (52, 96)], [1.7, 1.7])]
        knobs = [Ell(x, y, 2.6, 2.4) for (x, y) in ((25.5, 92), (26.5, 94.5), (44.5, 86), (45, 88.5), (33.5, 95), (34.5, 97.5),
                                                    (55.5, 90), (56, 92.5), (39, 83.5), (41.5, 83), (51.5, 97), (53.5, 95.5))]
        shaded(bones + knobs, sh=(0.8, 0.6))
        shaded([Ell(30, 85, 5.4, 4.8), RRect(27.6, 87.6, 32.6, 91.4, 0.9)], sh=(1.1, 0.8))
        for ex in (28.2, 31.9):
            Ell(ex, 85.2, 1.3, 1.5).draw(d, fill=hole)


# ---------------------------------------------------------------------------
# The gatehouses between the MMO's zones (design/mmo.md, *The world*)
# ---------------------------------------------------------------------------

GATE_SLAB = (64, 58, 126)
RUNE = (130, 236, 255)
RUNE_HOT = (232, 252, 255)
GATE_STONE = (198, 206, 226)
BANNER = (196, 52, 70)
GOLD = (240, 198, 88)


def _rune(d, f):
    """One of four glyphs, lying on the ground in the middle of the tile, in lines of light."""
    def on(u, v):
        return iso(0.5 + u, 0.5 + v)
    if f == 0:
        ring = [on(0.2 * math.cos(math.radians(a)), 0.2 * math.sin(math.radians(a))) for a in range(0, 361, 15)]
        lines = [ring, [on(-0.07, -0.07), on(0.07, 0.07)], [on(-0.07, 0.07), on(0.07, -0.07)]]
    elif f == 1:
        lines = [[on(0.0, -0.24), on(0.24, 0.0), on(0.0, 0.24), on(-0.24, 0.0), on(0.0, -0.24)],
                 [on(-0.24, 0.0), on(0.24, 0.0)]]
    elif f == 2:
        lines = [[on(-0.2, 0.1), on(0.0, -0.12), on(0.2, 0.1)], [on(-0.2, 0.24), on(0.0, 0.02), on(0.2, 0.24)],
                 [on(0.0, -0.24), on(0.0, -0.2)]]
    else:
        tri = [on(0.22 * math.cos(math.radians(a)), 0.22 * math.sin(math.radians(a))) for a in (-90, 30, 150, 270)]
        lines = [tri, [on(0.0, 0.0), on(0.0, -0.22)]]
    for pts in lines:
        stroke(d, pts, 2.6, mix(GATE_SLAB, RUNE, 0.55))
    for pts in lines:
        stroke(d, pts, 1.3, RUNE)
    for pts in lines:
        stroke(d, pts, 0.5, RUNE_HOT)


def _gate_floor(d, f, r):
    """The way through a gatehouse, which is a zone's gate pad: a dark slab a cell, set with a rune
    in lines of light, one of four by where it lies, so the doorway reads as one from a screen away
    on any ground (snow, sand, ash, deck); the game lights it besides (TerrainPainter). Built in
    pieces, as flagstones are, so its edges are the tiles' own (GroundEdges takes no part)."""
    ground_fill(d, shade(GATE_SLAB, 1.1))
    g = 0.04
    Poly([iso(g, g), iso(1 - g, g), iso(1 - g, 1 - g), iso(g, 1 - g)]).draw(d, fill=GATE_SLAB)
    stroke(d, [iso(g + 0.03, 1 - g - 0.03), iso(g + 0.03, g + 0.03), iso(1 - g - 0.03, g + 0.03)], 0.8,
           lit(GATE_SLAB, 0.6))
    # the glow the rune casts on its slab
    x, y = iso(0.5, 0.5)
    Ell(x, y, 17, 8.5).draw(d, fill=mix(GATE_SLAB, RUNE, 0.16))
    Ell(x, y, 11, 5.5).draw(d, fill=mix(GATE_SLAB, RUNE, 0.28))
    _rune(d, f)


def _gatehouse(d, f, r):
    """A gatehouse's tower, either side of the way between two zones: pale, cool dressed stone,
    unlike any border's, a band of gold under its top and a red banner down each face, so a gate
    reads as a door through the border from a screen away."""
    h = 70
    stone = GATE_STONE
    box(d, h, lit(stone, 0.3), shade(stone, 0.3), shade(stone, 1.5))
    for (u0, u1) in ((0.0, 0.5), (0.5, 1.0)):
        Poly([iso(u0 + 0.05, 0.06, h), iso(u1 - 0.05, 0.06, h), iso(u1 - 0.05, 0.94, h),
              iso(u0 + 0.05, 0.94, h)]).draw(d, fill=lit(stone, 0.55))
    for fn, tone in ((lface, 0.3), (rface, 1.5)):
        face = shade(stone, tone)
        mortar = shade(face, 1.3)
        rows = 4
        for j in range(rows):
            t0, t1 = 0.12 + j * 0.22 + 0.02, 0.12 + (j + 1) * 0.22 - 0.02
            edges = (0.0, 0.5, 1.0) if j % 2 == 0 else (0.0, 0.25, 0.75, 1.0)
            for k in range(len(edges) - 1):
                s0, s1 = edges[k], edges[k + 1]
                g0 = 0.0 if s0 == 0.0 else 0.02
                g1 = 0.0 if s1 == 1.0 else 0.02
                col = mix(face, lit(face, 0.4) if (j + k) % 3 == 0 else shade(face, 0.25), 0.5)
                face_quad(fn, s0 + g0, s1 - g1, t0, min(t1, 1.0), h).draw(d, fill=col)
            stroke(d, [fn(0, min(t1 + 0.02, 1.0), h), fn(1, min(t1 + 0.02, 1.0), h)], 0.9, mortar)
        # the band of gold under the top
        gold = shade(GOLD, tone)
        face_quad(fn, 0.0, 1.0, 0.0, 0.1, h).draw(d, fill=gold)
        stroke(d, [fn(0, 0.1, h), fn(1, 0.1, h)], 1.0, ink(gold))
        # a banner, swallow-tailed, a gold diamond on it
        red = shade(BANNER, tone * 0.6)
        flag = Poly([fn(0.3, 0.1, h), fn(0.7, 0.1, h), fn(0.7, 0.78, h), fn(0.5, 0.66, h), fn(0.3, 0.78, h)])
        flag.draw(d, fill=red)
        flag.draw(d, fill=None, outline=ink(red), width=0.9)
        stroke(d, [fn(0.33, 0.14, h), fn(0.33, 0.7, h)], 0.8, lit(red, 0.5))
        Poly([fn(0.5, 0.26, h), fn(0.58, 0.36, h), fn(0.5, 0.46, h), fn(0.42, 0.36, h)]).draw(d, fill=gold)
    base_line(d, ink(shade(stone, 1.5)))


# ---------------------------------------------------------------------------
# A town's tiles (58-73): the MMO's Citadel and Acropolis, and what is built out in its wilds
#
# A building is a mass of blocks: a ring of its wall (house, hall, marble), one cell thick, round
# a core of its roof (roof, slate_roof) a storey higher; a cottage is all thatch, a keep all
# castle. So a wall's top is its roof's eaves, a roof's faces show only their top (24 pixels over
# a house, 18 over a hall, 16 over a temple), and what is on a face is seen only on the outside
# of a building. Each of the seven has four variants by where a cell is (VARIED_BLOCKS): what a
# face has in its middle (a window, a door), never what runs through it (courses, timbers, the
# eaves), which is at the same heights in all four so a wall of them is one wall.
# ---------------------------------------------------------------------------

PLASTER = (246, 232, 200)
TIMBER = (118, 78, 56)
CLAY = (208, 90, 62)
SLATE = (90, 124, 174)
STRAW = (228, 190, 96)
BOARD = (196, 144, 92)
HALL_STONE = (210, 203, 190)
CASTLE_STONE = (128, 138, 168)
MARBLE = (244, 240, 232)
PANE = (150, 208, 240)
IRON = (62, 62, 86)
DOOR = (168, 108, 64)


def _eaves_tone(col):
    """A roof's colour on the eaves: a little deeper than on the roof over them, so the two read
    as two slopes of one roof and not as one flat step on another."""
    return shade(col, 0.3)


# A town block's top is painted after its faces and this far past its own edge: a face under an
# eaves is darker than the roof over it, and resampled down it showed through along the edge of
# every cell of a roof, a dashed line between each pair of them
TOP_GROW = 1.6


def _face(fn, h):
    """A block's face in its own pixels: P(a, b) is the point a across it (0..40, the way lface
    and rface run) and b down from its top (0..h); Q is the quad between two of each."""
    def P(a, b):
        return fn(a / float(HW), b / float(h), h)

    def Q(a0, a1, b0, b1):
        return Poly([P(a0, b0), P(a1, b0), P(a1, b1), P(a0, b1)])
    return P, Q


def _faces(h, lit_tone, shade_tone):
    """Both faces of a block of height h: (P, Q, its clip, how far into shade it is)."""
    return ((_face(lface, h) + (left_face(h), lit_tone)), (_face(rface, h) + (right_face(h), shade_tone)))


def _covering(d, clip, P, a0, a1, b0, b1, col, kind, w, rh, rows=None, edge=None, special=None):
    """Courses of a roof's covering over one surface: clay tiles with round feet, slates cut to a
    blunt point (cut square they were a wall of blue bricks lying on its back), bundles of thatch
    with ragged feet (laid in long bands it was a straw mat, flat from a screen away). P(a, b) is the
    point a along a course and b down the slope; a tile is w along and rh down, every other course
    half a tile along. Each course lies over the one below it, a dark line under its feet. A
    course's tiles differ a little in tone, by a rule that comes round with the cell (two tiles
    along, two courses down), so a roof of many cells has no seam."""
    under = edge or shade(col, 1.4 if kind == "thatch" else 1.7)
    if kind == "slate":
        tones = (col, lit(col, 0.4), shade(col, 0.35), col, mix(col, (118, 122, 180), 0.4), col, lit(col, 0.2),
                 shade(col, 0.2))
    elif kind == "thatch":
        tones = (col, lit(col, 0.3), col, shade(col, 0.25), col, col, shade(col, 0.15), lit(col, 0.15))
    else:
        tones = (col, lit(col, 0.4), col, shade(col, 0.4), col, col, shade(col, 0.25), lit(col, 0.2))

    def tongue(xc, yb, drop=0.0, g=0.0):
        t = yb - rh - 2.0
        if kind == "clay":
            rad = rh * 0.46
            pts = [(xc - w / 2.0, t), (xc + w / 2.0, t)] + arc_pts(xc, yb - rad, w / 2.0, rad, 0, 180, 8)
        elif kind == "thatch":
            k = rh / 10.0
            pts = [(xc - w / 2.0, t), (xc + w / 2.0, t)] + [(xc + u * w, yb - v * k) for (u, v) in _STRAW_FOOT]
        else:
            cut = rh * 0.48
            pts = [(xc - w / 2.0 + g, t), (xc + w / 2.0 - g, t), (xc + w / 2.0 - g, yb - cut), (xc + w * 0.16, yb),
                   (xc - w * 0.16, yb), (xc - w / 2.0 + g, yb - cut)]
        return Poly([P(a, b + drop) for (a, b) in pts])

    def paint(layer):
        j0 = int(math.floor(b0 / rh)) if rows is None else rows[0]
        j1 = int(math.ceil(b1 / rh)) + 1 if rows is None else rows[1]
        for j in range(j1, j0 - 1, -1):
            yb = j * rh
            off = w / 2.0 if j % 2 else 0.0
            for i in range(int(math.floor((a0 - off) / w)) - 1, int(math.ceil((a1 - off) / w)) + 2):
                xc = i * w + off
                tongue(xc, yb, drop=1.3).draw(layer, fill=under)
                c = (special or {}).get((i, j), tones[((i - j) % 4) * 2 + j % 2])
                tongue(xc, yb, g=0.35 if kind == "slate" else 0.0).draw(layer, fill=c)
                if kind == "thatch":    # a few straws picked out in each bundle
                    for (u, v0, v1, tone) in ((-0.26, 0.74, 0.3, 0), (0.06, 0.66, 0.16, 1), (0.3, 0.78, 0.36, 0)):
                        stroke(layer, [P(xc + u * w, yb - rh * v0), P(xc + u * w + 0.4, yb - rh * v1)], 0.7,
                               shade(c, 0.7) if tone == 0 else lit(c, 0.6))
    clipped(d, clip, paint)


# A bundle of thatch's ragged foot: (how far along the bundle, how far up from its foot)
_STRAW_FOOT = ((0.5, 3.6), (0.38, 0.8), (0.27, 2.4), (0.13, 0.0), (0.0, 1.9), (-0.14, 0.3), (-0.28, 2.6), (-0.4, 1.0),
               (-0.5, 3.6))


def _roof_top(d, h, col, kind, f):
    """A roof's own top, or the eaves on a wall's: its covering in the picture's own rows (which
    reads as a slope coming down toward the eye; a tile is 20 by 10, so the rows come round with
    the cell, 40 across and 20 down, and every cell's meet its neighbours'), and in the middle of
    the cell, clear of its edges, what one variant has that the others don't: a new tile, a dark
    one, a little moss. All of it quiet: a variant lies on every fourth cell along a row, and a
    mark that can be seen from a screen away is a lattice of them over a roof."""
    cy = BASE_Y - h
    clip = top(h, grow=TOP_GROW)

    def P(a, b):
        return (CX + a, cy + b)
    special = None
    if f == 1:
        special = {(0, 0): lit(col, 0.95 if kind != "thatch" else 0.7)}
    elif f == 3:
        special = {(0, 0): shade(col, 1.0 if kind != "thatch" else 0.6)}
    _covering(d, clip, P, -HW - 2.0, HW + 2.0, -HH - 2.0, HH + 2.0, col, kind, 20.0, 10.0, special=special)
    if f == 2:      # moss along a tile's foot
        moss = mix(col, (112, 168, 88), 0.5)
        stroke(d, arc_pts(CX, cy - 4.6, 8.2, 3.6, 25, 120, 8), 1.7, moss)


def _roof_faces(d, h, col, kind, f, frame):
    """A roof's two slopes, where it stands over its eaves: its courses running down from a
    ridge of pale tiles, and in one cell of four a dormer (in the top of the slope: a hall's
    eaves leave eighteen pixels of it showing, a temple's sixteen)."""
    for (P, Q, clip, tone) in _faces(h, 0.6, 1.75):
        c = shade(col, tone)
        _covering(d, clip, P, 0.0, HW, 0.0, h, c, kind, 10.0, 8.0)
        Q(0, HW, 0, 2.6).draw(d, fill=lit(col, 0.9 - tone * 0.5))
        stroke(d, [P(0, 2.9), P(HW, 2.9)], 0.7, shade(c, 1.2))
        if f == 1:
            wall = shade(frame, tone * 0.8)
            Q(12, 28, 6.0, 15.4).draw(d, fill=wall)
            Q(14.2, 25.8, 8.0, 15.4).draw(d, fill=shade(PANE, 0.5 + tone * 0.5))
            Q(19.3, 20.7, 8.0, 15.4).draw(d, fill=wall)
            cap = Poly([P(9.5, 7.6), P(20, 1.6), P(30.5, 7.6), P(30.5, 9.8), P(20, 4.2), P(9.5, 9.8)])
            cap.draw(d, fill=lit(c, 0.6))
            stroke(d, [P(9.5, 10.0), P(20, 4.4), P(30.5, 10.0)], 0.8, ink(col))
            stroke(d, [P(12, 15.6), P(28, 15.6)], 0.8, ink(col))


def _eaves(d, P, clip, col, kind, tone, depth=7.0):
    """The foot of a roof hanging over its wall: one course of its covering down the top of a
    face, inked along its feet."""
    c = shade(col, 0.5 + tone * 0.85)
    _covering(d, clip, P, 0.0, HW, 0.0, depth, c, kind, 10.0, depth, rows=(1, 1), edge=ink(col))


def _pane(d, P, Q, a0, a1, b0, b1, frame, glass, bars=True, g=1.7):
    """A window in a face: glass in a frame, a bar each way, a glint across its corner."""
    Q(a0, a1, b0, b1).draw(d, fill=frame)
    Q(a0 + g, a1 - g, b0 + g, b1 - g).draw(d, fill=glass)
    wa, wb = a1 - a0 - 2 * g, b1 - b0 - 2 * g
    Poly([P(a0 + g, b0 + g + wb * 0.42), P(a0 + g + wa * 0.42, b0 + g), P(a0 + g + wa * 0.7, b0 + g),
          P(a0 + g, b0 + g + wb * 0.7)]).draw(d, fill=lit(glass, 1.1))
    if bars:
        am, bm = (a0 + a1) / 2.0, (b0 + b1) / 2.0
        Q(am - 0.65, am + 0.65, b0 + g, b1 - g).draw(d, fill=frame)
        Q(a0 + g, a1 - g, bm - 0.65, bm + 0.65).draw(d, fill=frame)


WINDOW_WARM = (255, 214, 120)     # a window lit from inside
WINDOW_WARM_HOT = (255, 244, 196)
CURTAIN = (196, 72, 72)


def _lit_window(d, P, Q, a0, a1, b0, b1, frame, curtains=None, tone=0.0):
    """A window lit from inside: warm glass in its frame, a cross of glazing bars, the light hottest low in it, and
    curtains drawn back to either side (a colour, or None)."""
    warm = shade(WINDOW_WARM, tone * 0.35) if tone > 0.05 else WINDOW_WARM
    Q(a0, a1, b0, b1).draw(d, fill=frame)
    g = 1.6
    Q(a0 + g, a1 - g, b0 + g, b1 - g).draw(d, fill=warm)
    Q(a0 + g, a1 - g, (b0 + b1) / 2.0 + 1.0, b1 - g).draw(d, fill=lit(warm, 0.6))
    if curtains is not None:
        cc = shade(curtains, tone * 0.6) if tone > 0.05 else curtains
        w = (a1 - a0 - 2 * g) * 0.22
        for (c0, c1, inward) in ((a0 + g, a0 + g + w, 1), (a1 - g - w, a1 - g, -1)):
            Poly([P(c0, b0 + g), P(c1, b0 + g), P(c1 - inward * w * 0.5, b1 - g), P(c0, b1 - g)]).draw(d, fill=cc)
            stroke(d, [P((c0 + c1) / 2.0, b0 + g + 0.6), P((c0 + c1) / 2.0 - inward * 0.6, b1 - g - 0.6)], 0.5,
                   shade(cc, 0.5))
    am, bm = (a0 + a1) / 2.0, (b0 + b1) / 2.0
    Q(am - 0.65, am + 0.65, b0 + g, b1 - g).draw(d, fill=frame)
    Q(a0 + g, a1 - g, bm - 0.65, bm + 0.65).draw(d, fill=frame)


def _house(d, f, r):
    """A town house's wall: plaster between dark timbers on a footing of stone, the eaves of its red tiled roof over it.
    A window lit warm with its curtains drawn back, a door with a lantern lit beside it, a braced panel, a shuttered
    window over a box of flowers, by where the cell is. The timbers' grain and the plaster's weathering are a shade off
    and no more: a street of them stays calm."""
    h = 48
    box(d, h, CLAY, shade(PLASTER, 0.1), shade(PLASTER, 1.2))
    for (P, Q, clip, tone) in _faces(h, 0.1, 1.2):
        def T(c, k=1.0):
            return shade(c, tone * k) if tone * k > 0.05 else c
        wood = T(TIMBER, 0.7)
        stone = T((190, 178, 170))
        plaster = shade(PLASTER, 0.1 + tone)
        # the plaster weathered a shade toward its foot, lit a little under the eaves
        Q(2.6, HW - 2.6, 30.0, 37.6).draw(d, fill=shade(plaster, 0.12))
        Q(2.6, HW - 2.6, 10.0, 13.0).draw(d, fill=lit(plaster, 0.25))
        # the footing: stones with their tops lit
        Q(0, HW, 41, h).draw(d, fill=stone)
        stroke(d, [P(0, 41.5), P(HW, 41.5)], 0.8, lit(stone, 0.6))
        for a in (8, 21, 33):
            stroke(d, [P(a, 42.4), P(a, 47.0)], 0.8, shade(stone, 1.3))
        stroke(d, [P(14.5, 44.6), P(27.0, 44.6)], 0.6, shade(stone, 0.6))
        # the frame: a plate under the eaves, a sill on the footing, a post where two cells meet
        Q(0, HW, 6, 10).draw(d, fill=wood)
        Q(0, HW, 37.6, 41).draw(d, fill=wood)
        Q(0, 2.6, 6, 41).draw(d, fill=wood)
        Q(HW - 2.6, HW, 6, 41).draw(d, fill=wood)
        for (pts, w_) in (([P(3.0, 8.0), P(37.0, 8.3)], 0.5), ([P(4.0, 39.4), P(36.0, 39.1)], 0.5),
                          ([P(1.3, 12.0), P(1.3, 30.0)], 0.45), ([P(HW - 1.3, 16.0), P(HW - 1.3, 36.0)], 0.45)):
            stroke(d, pts, w_, shade(wood, 0.45))
        if f == 0:
            _lit_window(d, P, Q, 11, 29, 14.5, 31.5, wood, CURTAIN, tone)
            Q(9.5, 30.5, 31.5, 33.6).draw(d, fill=lit(wood, 1.2))
        elif f == 1:
            Q(12.5, 29.5, 13.5, h).draw(d, fill=wood)
            door = T(DOOR, 0.8)
            Q(14.5, 27.5, 15.5, 45.6).draw(d, fill=door)
            for a in (18.8, 23.2):
                stroke(d, [P(a, 16), P(a, 45.2)], 0.7, shade(door, 1.3))
            Q(14.5, 27.5, 21.5, 23.2).draw(d, fill=T(IRON, 0.5))
            Q(14.5, 27.5, 38.0, 39.7).draw(d, fill=T(IRON, 0.5))
            x, y = P(25.2, 31)
            Ell(x, y, 1.3, 1.3).draw(d, fill=T((250, 208, 96), 0.6))
            Q(10.5, 31.5, 45.6, h).draw(d, fill=lit(stone, 0.7))
            # a lantern on a bracket beside the door, lit
            stroke(d, [P(4.6, 18.6), P(9.4, 18.6)], 0.9, T(IRON, 0.4))
            lx, ly = P(8.6, 24.0)
            glow(d, lx, ly, 9.0, WINDOW_WARM, strength=1.2)
            Poly([(lx - 2.0, ly - 3.0), (lx + 2.0, ly - 3.0), (lx + 1.6, ly + 3.0), (lx - 1.6, ly + 3.0)]).draw(
                d, fill=T(IRON, 0.4))
            Poly([(lx - 1.2, ly - 2.0), (lx + 1.2, ly - 2.0), (lx + 1.0, ly + 2.2), (lx - 1.0, ly + 2.2)]).draw(
                d, fill=WINDOW_WARM_HOT)
            Poly([(lx - 2.6, ly - 3.0), (lx, ly - 5.4), (lx + 2.6, ly - 3.0)]).draw(d, fill=T(IRON, 0.4))
        elif f == 2:
            for (a0, a1) in ((2.6, HW - 2.6), (HW - 2.6, 2.6)):
                Poly([P(a0, 10), P(a0 + (1.6 if a0 < a1 else -1.6), 10), P(a1, 37.6),
                      P(a1 - (1.6 if a0 < a1 else -1.6), 37.6)]).draw(d, fill=wood)
        else:
            green = T((92, 158, 104), 0.8)
            Q(7.5, 13.5, 13.5, 30).draw(d, fill=green)
            Q(26.5, 32.5, 13.5, 30).draw(d, fill=green)
            for b in (17.5, 21.5, 25.5):
                stroke(d, [P(8.4, b), P(12.6, b)], 0.6, shade(green, 1.4))
                stroke(d, [P(27.4, b), P(31.6, b)], 0.6, shade(green, 1.4))
            Q(7.5, 8.3, 13.5, 30).draw(d, fill=lit(green, 0.4))
            Q(26.5, 27.3, 13.5, 30).draw(d, fill=lit(green, 0.4))
            _pane(d, P, Q, 13, 27, 13.5, 30, wood, T(PANE, 0.8), g=1.5)
            # the flower box
            Q(9.5, 30.5, 31.5, 36).draw(d, fill=T((150, 96, 60), 0.7))
            Q(9.5, 30.5, 31.5, 32.4).draw(d, fill=T((176, 118, 76), 0.7))
            leafy = T((96, 176, 84), 0.7)
            for a in (12, 16.5, 21, 25.5, 29):
                x, y = P(a, 30.6)
                Ell(x, y, 2.6, 2.0).draw(d, fill=leafy)
            for (a, c) in ((12.5, FLOWER_PINK), (17, (255, 96, 96)), (21.5, FLOWER_YELLOW), (26, (255, 96, 96)),
                           (29, FLOWER_PINK)):
                x, y = P(a, 29.6)
                Ell(x, y, 1.6, 1.6).draw(d, fill=T(c, 0.5))
                Ell(x - 0.4, y - 0.4, 0.6, 0.6).draw(d, fill=T((255, 246, 220), 0.5))
        _eaves(d, P, clip, CLAY, "clay", tone)
    _roof_top(d, h, _eaves_tone(CLAY), "clay", f)
    base_line(d, ink(shade(PLASTER, 1.6)))


def _roof(d, f, r):
    """A roof of red clay tiles, a storey over the walls round it."""
    h = 72
    box(d, h, CLAY, shade(CLAY, 0.6), shade(CLAY, 1.7))
    _roof_faces(d, h, CLAY, "clay", f, PLASTER)
    _roof_top(d, h, CLAY, "clay", f)
    base_line(d, ink(shade(CLAY, 1.7)))


def _slate_roof(d, f, r):
    """A roof of blue slate, a storey over the walls round it."""
    h = 72
    box(d, h, SLATE, shade(SLATE, 0.6), shade(SLATE, 1.7))
    _roof_faces(d, h, SLATE, "slate", f, HALL_STONE)
    _roof_top(d, h, SLATE, "slate", f)
    base_line(d, ink(shade(SLATE, 1.7)))


def _ashlar(d, P, Q, face, rows, cuts, vary=0.5):
    """Courses of dressed stone down a face: `rows` the heights its courses lie between, `cuts`
    where each course's blocks are cut, course by course in turn. A block at the face's edge runs
    on into the next cell's, so no course has a joint where two cells meet."""
    Q(0, HW, rows[0], rows[-1]).draw(d, fill=shade(face, 1.5))
    for j in range(len(rows) - 1):
        b0, b1 = rows[j], rows[j + 1]
        edges = cuts[j % len(cuts)]
        for k in range(len(edges) - 1):
            a0, a1 = edges[k], edges[k + 1]
            at_edge = a0 <= 0.0 or a1 >= HW
            col = face if at_edge else mix(face, lit(face, 0.5) if (j + k) % 3 == 0 else shade(face, 0.3), vary)
            Q(a0 + (0.0 if a0 <= 0.0 else 0.45), a1 - (0.0 if a1 >= HW else 0.45), b0 + 0.45, b1 - 0.45).draw(d, fill=col)
            stroke(d, [P(a0 + (0.0 if a0 <= 0.0 else 0.6), b0 + 0.9), P(a1 - (0.0 if a1 >= HW else 0.6), b0 + 0.9)], 0.7,
                   lit(col, 0.5))


def _arch(P, a0, a1, b0, b1, pointed=False, n=8):
    """An arched opening in a face: straight sides from b1 up, a round (or pointed) head to b0."""
    am, rad = (a0 + a1) / 2.0, (a1 - a0) / 2.0
    if pointed:
        head = [(a0, b0 + rad * 1.3), (a0 + rad * 0.35, b0 + rad * 0.5), (am, b0), (a1 - rad * 0.35, b0 + rad * 0.5),
                (a1, b0 + rad * 1.3)]
    else:
        head = arc_pts(am, b0 + rad, rad, rad, 180, 360, n)
    return Poly([P(a, b) for (a, b) in [(a0, b1)] + head + [(a1, b1)]])


def _hall(d, f, r):
    """A hall's wall of dressed grey stone under the eaves of its slate roof: an arched window of
    coloured glass, a studded door, plain courses, a buttress, by where the cell is."""
    h = 54
    stone = HALL_STONE
    box(d, h, SLATE, shade(stone, 0.15), shade(stone, 1.3))
    rows = (10.0, 19.5, 29.0, 38.5, 48.0)
    for (P, Q, clip, tone) in _faces(h, 0.15, 1.3):
        def T(c, k=1.0):
            return shade(c, tone * k) if tone * k > 0.05 else c
        face = shade(stone, tone)
        _ashlar(d, P, Q, face, rows, ((0, 20, 40), (0, 9, 31, 40)))
        # a moulding under the eaves, a plinth at the foot
        Q(0, HW, 6, 10).draw(d, fill=lit(face, 0.7))
        stroke(d, [P(0, 10.2), P(HW, 10.2)], 0.8, shade(face, 1.5))
        Q(0, HW, 48, h).draw(d, fill=shade(face, 0.7))
        stroke(d, [P(0, 48.4), P(HW, 48.4)], 0.8, lit(face, 0.5))
        if f == 0:
            _arch(P, 12, 28, 13.5, 41, pointed=True).draw(d, fill=lit(face, 0.8))
            _arch(P, 14, 26, 16.5, 39, pointed=True).draw(d, fill=T((84, 136, 214), 0.7))
            # stained glass lit from within: panes of blue, red and gold between the leading
            Poly([P(14, 30), P(20, 16.5), P(23, 20), P(14, 37)]).draw(d, fill=T((140, 190, 244), 0.7))
            Poly([P(20, 31), P(26, 31), P(26, 39), P(20, 39)]).draw(d, fill=T((214, 84, 96), 0.6))
            Poly([P(14, 31), P(20, 31), P(20, 39), P(14, 39)]).draw(d, fill=T((120, 196, 132), 0.6))
            x, y = P(20, 23.5)
            glow(d, x, y, 6.0, (255, 226, 150), strength=0.9)
            Ell(x, y, 2.6, 2.6).draw(d, fill=T((255, 220, 120), 0.5))
            Ell(x - 0.5, y - 0.5, 1.0, 1.0).draw(d, fill=T((255, 248, 214), 0.5))
            stroke(d, [P(20, 26.5), P(20, 39)], 0.9, T(IRON, 0.5))
            stroke(d, [P(14, 31), P(26, 31)], 0.9, T(IRON, 0.5))
            Q(11, 29, 41, 43.4).draw(d, fill=lit(face, 0.8))
        elif f == 1:
            _arch(P, 9, 31, 17, h).draw(d, fill=lit(face, 0.8))
            door = T((150, 98, 62), 0.8)
            _arch(P, 11.4, 28.6, 19.6, 51.6).draw(d, fill=door)
            stroke(d, [P(20, 19.6), P(20, 51.4)], 0.8, shade(door, 1.6))
            for b in (30.5, 43.5):
                Q(11.4, 28.6, b, b + 1.8).draw(d, fill=T(IRON, 0.5))
            for a in (17.6, 22.4):
                x, y = P(a, 37.5)
                Ell(x, y, 1.2, 1.2).draw(d, fill=T((250, 208, 96), 0.6))
            Q(7, 33, 51.6, h).draw(d, fill=lit(face, 0.9))
        elif f == 3:
            # a buttress: two steps of it, a sloped cap on each, its shadow on the wall beside it
            pier = lit(face, 0.25)
            Q(26, 29, 17, 33).draw(d, fill=shade(face, 1.5))
            Q(28, 31, 33, h).draw(d, fill=shade(face, 1.5))
            Q(15, 26, 17, 33).draw(d, fill=pier)
            Q(12, 28, 33, h).draw(d, fill=pier)
            Poly([P(15, 17), P(26, 17), P(26, 14.5), P(15, 12)]).draw(d, fill=lit(face, 0.9))
            Poly([P(12, 33), P(15, 29.6), P(26, 29.6), P(28, 33)]).draw(d, fill=lit(face, 0.9))
            for b in (25, 41, 48):
                stroke(d, [P(12 if b > 33 else 15, b), P(28 if b > 33 else 26, b)], 0.8, shade(pier, 1.3))
        _eaves(d, P, clip, SLATE, "slate", tone)
    _roof_top(d, h, _eaves_tone(SLATE), "slate", f)
    base_line(d, ink(shade(stone, 1.6)))


def _thatch(d, f, r):
    """A cottage, a barn or a hut, all of it this one block: boards on a footing of fieldstones, a post of a log where
    two cells meet, under a deep roof of thatch that hangs shaggy over them. A little window lit warm with its shutters
    open, a plank door under a horseshoe, plain boards with a cart wheel leant against them, a stack of firewood, by
    where the cell is."""
    h = 46
    box(d, h, STRAW, shade(BOARD, 0.2), shade(BOARD, 1.4))
    for (P, Q, clip, tone) in _faces(h, 0.2, 1.4):
        def T(c, k=1.0):
            return shade(c, tone * k) if tone * k > 0.05 else c
        board = shade(BOARD, tone)
        gap = shade(board, 1.7)
        for k in range(5):
            Q(k * 8 + (0.5 if k else 0.0), k * 8 + 8 - (0.5 if k < 4 else 0.0), 8, h).draw(
                d, fill=board if k % 2 == 0 else lit(board, 0.3))
        for k in range(1, 5):
            stroke(d, [P(k * 8, 9), P(k * 8, h - 0.8)], 0.8, gap)
        for (a, b0) in ((3.6, 14.0), (19.2, 22.0), (27.6, 12.0), (12.0, 28.0)):       # the grain
            stroke(d, [P(a, b0), P(a + 0.4, b0 + 9.0)], 0.5, shade(board, 0.35))
        x, y = P(35.5, 24.0)
        Ell(x, y, 1.2, 1.6).draw(d, fill=shade(board, 0.6))                         # a knot
        # a footing of fieldstones
        stone = T((168, 160, 150))
        Q(0, HW, 40.5, h).draw(d, fill=shade(stone, 0.9))
        for (a0, a1) in ((0.0, 7.0), (7.6, 15.4), (16.0, 22.6), (23.2, 31.6), (32.2, 40.0)):
            Q(a0 + (0.0 if a0 == 0 else 0.3), a1 - (0.0 if a1 == HW else 0.3), 41.0, h - 0.4).draw(d, fill=stone)
            Q(a0 + (0.0 if a0 == 0 else 0.3), a1 - (0.0 if a1 == HW else 0.3), 41.0, 42.2).draw(d, fill=lit(stone, 0.5))
        # a post of a log where two cells meet, half of it in each
        log = T((150, 104, 66))
        Q(0, 2.8, 8, 41).draw(d, fill=log)
        Q(HW - 2.8, HW, 8, 41).draw(d, fill=log)
        Q(0, 1.0, 8, 41).draw(d, fill=lit(log, 0.4))
        Q(HW - 0.9, HW, 8, 41).draw(d, fill=shade(log, 0.5))
        if f == 0:
            # a window lit warm, its shutters open either side
            sh = T((112, 140, 96), 0.7)
            Q(6.0, 11.6, 15.0, 32.0).draw(d, fill=sh)
            Q(28.4, 34.0, 15.0, 32.0).draw(d, fill=sh)
            for b in (19.0, 23.5, 28.0):
                stroke(d, [P(6.6, b), P(11.0, b)], 0.6, shade(sh, 1.2))
                stroke(d, [P(29.0, b), P(33.4, b)], 0.6, shade(sh, 1.2))
            _lit_window(d, P, Q, 11.6, 28.4, 15.0, 32.0, T(TIMBER, 0.7), None, tone)
            Q(9.5, 30.5, 32.0, 34.0).draw(d, fill=lit(board, 0.9))
        elif f == 1:
            Q(10.5, 29.5, 15, h).draw(d, fill=T(TIMBER, 0.7))
            door = T((158, 104, 66), 0.8)
            Q(12.4, 27.6, 17, h - 0.8).draw(d, fill=door)
            for a in (17.4, 22.6):
                stroke(d, [P(a, 17.4), P(a, h - 1.2)], 0.7, shade(door, 1.4))
            for pts in ([P(12.4, 20.5), P(27.6, 20.5), P(27.6, 23), P(12.4, 23)],
                        [P(12.4, 38.5), P(27.6, 38.5), P(27.6, 41), P(12.4, 41)],
                        [P(12.4, 23), P(14.8, 23), P(27.6, 38.5), P(25.2, 38.5)]):
                Poly(pts).draw(d, fill=shade(door, 1.0))
            x, y = P(25, 31)
            Ell(x, y, 1.2, 1.2).draw(d, fill=T(IRON, 0.4))
            # a horseshoe over the door, for luck
            hx, hy = P(20.0, 11.0)
            stroke(d, sprite_arc(hx, hy, 2.4, 2.6, 15, 165), 1.2, T((168, 168, 184), 0.5))
        elif f == 2:
            # a cart wheel leant against the boards
            wood = T((128, 86, 56), 0.8)
            cx_, cy_ = 20.0, 31.0
            rim = [P(cx_ + 9.0 * math.cos(math.radians(t)), cy_ + 9.0 * math.sin(math.radians(t))) for t in range(0, 361, 15)]
            stroke(d, rim, 2.2, wood)
            stroke(d, rim, 0.7, lit(wood, 0.5))
            for t in range(0, 180, 45):
                ca, sa = math.cos(math.radians(t)), math.sin(math.radians(t))
                stroke(d, [P(cx_ - 8.0 * ca, cy_ - 8.0 * sa), P(cx_ + 8.0 * ca, cy_ + 8.0 * sa)], 1.0, wood)
            x, y = P(cx_, cy_)
            Ell(x, y, 2.0, 2.2).draw(d, fill=shade(wood, 0.5))
            Ell(x - 0.4, y - 0.5, 0.8, 0.8).draw(d, fill=lit(wood, 0.6))
        elif f == 3:
            # firewood stacked against it, the logs end on
            log = T((216, 176, 124), 0.8)
            for (a, b) in ((8, 37.5), (14.5, 37.5), (21, 37.5), (27.5, 37.5), (34, 37.5), (11, 32), (17.5, 32),
                           (24, 32), (30.5, 32), (14.5, 26.5), (21, 26.5), (27.5, 26.5)):
                x, y = P(a, b)
                Ell(x, y, 3.3, 3.1).draw(d, fill=shade(log, 1.9))
                Ell(x - 0.2, y - 0.2, 2.6, 2.4).draw(d, fill=log)
                Ell(x - 0.2, y - 0.2, 1.0, 0.9).draw(d, fill=shade(log, 0.9))
        _eaves(d, P, clip, STRAW, "thatch", tone, depth=10.0)
    _roof_top(d, h, STRAW, "thatch", f)
    base_line(d, ink(shade(BOARD, 1.6)))


def sprite_arc(x, y, rx, ry, a0, a1, n=10):
    """Points along an arc (degrees, y down), for a stroke."""
    return [(x + rx * math.cos(math.radians(a0 + (a1 - a0) * i / float(n))),
             y + ry * math.sin(math.radians(a0 + (a1 - a0) * i / float(n)))) for i in range(n + 1)]


def _flags(d, h, col, other, joint, g=0.025):
    """A block's flat top paved: flags two a cell each way, their joints the same where two cells
    meet as inside one. Painted after the faces, past the top's own edge (TOP_GROW)."""
    top(h, grow=TOP_GROW).draw(d, fill=joint)
    for i in range(2):
        for j in range(2):
            u0, v0 = i * 0.5, j * 0.5
            Poly([iso(u0 + g, v0 + g, h), iso(u0 + 0.5 - g, v0 + g, h), iso(u0 + 0.5 - g, v0 + 0.5 - g, h),
                  iso(u0 + g, v0 + 0.5 - g, h)]).draw(d, fill=col if (i + j) % 2 == 0 else other)


def _castle(d, f, r):
    """A castle's wall and its towers: big blocks of blue-grey stone, battlements along the head
    of each face (painted there: a block's top is seen on every cell of a mass of them, so merlons
    standing on it would be a grid of them over a keep). An arrow loop, plain courses, another
    bond, a pennant hung from a bracket, by where the cell is."""
    h = 66
    stone = CASTLE_STONE
    walk = lit(stone, 0.3)
    box(d, h, walk, shade(stone, 0.9), shade(stone, 2.0))
    rows = (13.5, 25.5, 37.5, 49.5, 60.0)
    bonds = (((0, 20, 40), (0, 9, 31, 40)), ((0, 13, 27, 40), (0, 20, 40)))
    gaps = []
    for (P, Q, clip, tone) in _faces(h, 0.9, 2.0):
        def T(c, k=1.0):
            return shade(c, tone * k) if tone * k > 0.05 else c
        face = shade(stone, tone)
        _ashlar(d, P, Q, face, rows, bonds[1 if f == 2 else 0], vary=0.6)
        # its foot spreads a little: a darker course, a lit lip
        Q(0, HW, 60, h).draw(d, fill=shade(face, 0.8))
        stroke(d, [P(0, 60.4), P(HW, 60.4)], 0.8, lit(face, 0.5))
        # battlements: a merlon where two cells meet and one between them, and through the gaps
        # the walk behind, so the wall's head is notched though the block's is straight
        Q(0, HW, 0, 12).draw(d, fill=face)
        Q(0, HW, 12, 13.5).draw(d, fill=shade(face, 1.6))
        for (a0, a1) in ((6.0, 14.0), (26.0, 34.0)):
            gaps.append((Q(a0, a1, 0, 8.5), shade(walk, tone * 0.2)))
            gaps.append((Q(a0, a0 + 2.0, 0, 8.5), shade(stone, 2.6)))
        if f == 0:
            dark = T((52, 54, 84), 0.4)
            Q(17.6, 22.4, 19.6, 48.4).draw(d, fill=lit(face, 0.45))         # the loop's dressed surround
            Q(18.5, 21.5, 21, 47).draw(d, fill=dark)
            Q(15, 25, 30.5, 33.2).draw(d, fill=dark)
            stroke(d, [P(22.0, 21), P(22.0, 47)], 0.7, lit(face, 0.8))
        elif f == 1:
            # a torch in an iron sconce, burning, its light warm on the stones round it
            tx, ty = P(20.0, 30.0)
            glow(d, tx, ty - 6.0, 13.0, (255, 176, 84), strength=1.1)
            Q(18.6, 21.4, 30.0, 37.0).draw(d, fill=T(IRON, 0.3))
            Q(17.0, 23.0, 29.0, 31.0).draw(d, fill=T(IRON, 0.3))
            flame(d, tx, ty - 0.6, 5.2, 9.0, line=False)
        elif f == 2:
            # moss at its foot, where the damp gathers
            moss = T((104, 150, 96), 0.7)
            for (a, b, rx, ry) in ((6.0, 58.0, 4.6, 2.2), (11.0, 59.6, 3.4, 1.6), (29.0, 58.8, 3.8, 1.8)):
                x, y = P(a, b)
                Ell(x, y, rx, ry).draw(d, fill=moss)
                Ell(x - 0.6, y - 0.6, rx * 0.5, ry * 0.5).draw(d, fill=lit(moss, 0.4))
        elif f == 3:
            # an iron bracket, a pennant hung from it
            Q(12, 28, 18.4, 20).draw(d, fill=T(IRON, 0.4))
            blue = T((60, 104, 204), 0.7)
            flag = Poly([P(13.5, 20), P(26.5, 20), P(26.5, 36), P(20, 44), P(13.5, 36)])
            flag.draw(d, fill=blue)
            flag.draw(d, fill=None, outline=ink(blue), width=0.8)
            Poly([P(20, 24.5), P(23.5, 29.5), P(20, 34.5), P(16.5, 29.5)]).draw(d, fill=T((236, 240, 250), 0.6))
    _flags(d, h, walk, mix(walk, (150, 158, 196), 0.6), shade(walk, 1.1))
    # the gaps go on over the top's rim, so each is the walk running out between two merlons
    for (quad, col) in gaps:
        quad.draw(d, fill=col)
    base_line(d, ink(shade(stone, 1.6)))


def _marble(d, f, r):
    """A temple's wall of white marble: a fluted half column where two cells meet (two of them make
    a column), a cornice over them, two steps under, and between them the wall in their shade: bare,
    a bronze door, a wreath, a niche with an urn in it, by where the cell is."""
    h = 56
    stone = MARBLE
    box(d, h, lit(stone, 0.2), shade(stone, 1.0), shade(stone, 1.9))
    for (P, Q, clip, tone) in _faces(h, 0.0, 1.0):
        def T(c, k=1.0):
            return shade(c, tone * k) if tone * k > 0.05 else c
        lite = T(stone, 0.7)
        wall = shade(stone, 1.0 + tone * 0.9)
        Q(0, HW, 9, 48).draw(d, fill=wall)
        # the marble's veins, grey and wandering, a different few in each slab
        vein = mix(shade(wall, 0.7), (150, 150, 170), 0.3)
        for pts in (((9.0, 13.0), (13.5, 17.0), (12.5, 22.0), (17.0, 27.0)), ((31.0, 25.0), (27.0, 29.5), (28.5, 34.0)),
                    ((10.0, 38.0), (14.0, 41.5), (19.0, 42.0), (23.0, 46.0)))[:(3, 2, 2, 3)[f]]:
            stroke(d, [P(a, b) for (a, b) in pts], 0.75, vein)
            a, b = pts[1]
            stroke(d, [P(a, b), P(a + 3.5, b - 1.4)], 0.55, vein)
        for b in (22, 35):
            stroke(d, [P(8, b), P(32, b)], 0.7, shade(wall, 0.7))
        if f == 1:
            Q(11.5, 28.5, 15, 48).draw(d, fill=lite)
            bronze = T((92, 150, 134), 0.8)
            Q(13.3, 26.7, 17, 48).draw(d, fill=bronze)
            stroke(d, [P(20, 17), P(20, 48)], 0.8, shade(bronze, 1.8))
            for (a, b) in ((16.6, 25), (23.4, 25), (16.6, 38.5), (23.4, 38.5)):
                Q(a - 1.9, a + 1.9, b - 4.5, b + 4.5).draw(d, fill=shade(bronze, 0.9))
            for a in (18.6, 21.4):
                x, y = P(a, 32)
                Ell(x, y, 1.0, 1.0).draw(d, fill=T((250, 208, 96), 0.6))
        elif f == 2:
            green = T((96, 164, 96), 0.8)
            for ang in range(0, 360, 30):
                px, py = P(20 + 5.6 * math.cos(math.radians(ang)), 26.5 + 5.6 * math.sin(math.radians(ang)))
                Ell(px, py, 1.9, 1.7).draw(d, fill=green)
            Poly([P(18.6, 31.5), P(21.4, 31.5), P(22.8, 37), P(20, 35.4), P(17.2, 37)]).draw(d, fill=T((214, 72, 72), 0.7))
        elif f == 3:
            _arch(P, 13, 27, 17.5, 44).draw(d, fill=shade(wall, 1.5))
            urn = T((226, 168, 96), 0.8)
            for (a, b, ra, rb) in ((20, 36.5, 4.0, 4.8), (20, 30.2, 2.2, 1.5), (20, 42.6, 2.8, 1.4)):
                x, y = P(a, b)
                Ell(x, y, ra, rb).draw(d, fill=urn)
            x, y = P(18.6, 35.5)
            Ell(x, y, 1.1, 2.3).draw(d, fill=lit(urn, 0.9))
        # the cornice: a lit lip, a frieze with its grooves, its shadow on the wall
        Q(0, HW, 0, 3.2).draw(d, fill=T(lit(stone, 0.4), 0.5))
        Q(0, HW, 3.2, 8.4).draw(d, fill=T(shade(stone, 0.45)))
        for a in (0, 10, 20, 30, 40):
            for da in (-1.4, 1.4):
                if 0 < a + da < HW:
                    stroke(d, [P(a + da, 4.4), P(a + da, 7.4)], 0.7, shade(lite, 2.2))
        stroke(d, [P(0, 3.3), P(HW, 3.3)], 0.6, shade(lite, 1.6))
        Q(0, HW, 8.4, 10.2).draw(d, fill=shade(wall, 1.3))
        # the half columns, their capitals and their feet: the one at the face's far edge is the
        # lit half of a column, the one at its near edge the half in shade
        for (a0, a1, far) in ((0.0, 8.0, False), (HW - 8.0, HW, True)):
            col = T(lit(stone, 0.3), 0.75) if far else shade(stone, 0.55 + tone * 0.8)
            Q(a0, a1, 12.6, 46).draw(d, fill=col)
            for a in ((HW - 5.6, HW - 2.6) if far else (2.6, 5.6)):
                stroke(d, [P(a, 13.6), P(a, 45)], 0.8, shade(col, 1.2))
            cap = T(lit(stone, 0.4), 0.7) if far else shade(stone, 0.4 + tone * 0.8)
            Q(a0 - (2.2 if far else 0.0), a1 + (0.0 if far else 2.2), 10.2, 13.0).draw(d, fill=cap)
            Q(a0 - (1.6 if far else 0.0), a1 + (0.0 if far else 1.6), 45.2, 48).draw(d, fill=cap)
            stroke(d, [P(a0 - (2.2 if far else 0.0), 13.2), P(a1 + (0.0 if far else 2.2), 13.2)], 0.6, shade(col, 1.6))
        # two steps
        Q(0, HW, 48, 52).draw(d, fill=T(lit(stone, 0.2), 0.8))
        Q(0, HW, 52, h).draw(d, fill=T(shade(stone, 0.5), 0.9))
        stroke(d, [P(0, 52.1), P(HW, 52.1)], 0.7, shade(lite, 1.8))
        stroke(d, [P(0, 48.1), P(HW, 48.1)], 0.7, shade(wall, 1.3))
    _flags(d, h, lit(stone, 0.5), mix(stone, (232, 232, 240), 0.6), shade(stone, 0.75), g=0.018)
    base_line(d, ink(shade(stone, 2.2)))


def _iso_box(d, u0, u1, v0, v1, z0, z1, col, lw=1.1, top_col=None, tones=(0.2, 1.3)):
    """A box standing on a prop's cell, seen as a block is (a lit top, its left face, its right
    face in shade) and inked all round as a prop is: a crate, a counter, a plinth, a bale. A box
    drawn square to the eye stood in a street like a card. Returns its top and its two faces, each
    fn(s, t): s across as lface and rface run, t down (on the top: toward the eye)."""
    A, B, C, D = iso(u0, v1, z1), iso(u1, v1, z1), iso(u1, v0, z1), iso(u0, v0, z1)
    A0, B0, C0 = iso(u0, v1, z0), iso(u1, v1, z0), iso(u1, v0, z0)
    Poly([A, B, B0, A0]).draw(d, fill=shade(col, tones[0]))
    Poly([B, C, C0, B0]).draw(d, fill=shade(col, tones[1]))
    Poly([A, B, C, D]).draw(d, fill=top_col or lit(col, 0.5))
    line = ink(col)
    for seg in ([A, B], [B, C], [B, B0]):
        stroke(d, seg, 0.8, line)
    Poly([A, D, C, C0, B0, A0]).draw(d, fill=None, outline=line, width=lw)

    def L(s, t):
        return iso(u0 + s * (u1 - u0), v1, z1 - t * (z1 - z0))

    def R(s, t):
        return iso(u1, v1 - s * (v1 - v0), z1 - t * (z1 - z0))

    def Tp(s, t):
        return iso(u0 + s * (u1 - u0), v0 + t * (v1 - v0), z1)
    return Tp, L, R


def _post(d, u, v, z0, z1, col, w=1.3, lw=0.9):
    """An upright standing at (u, v) of the cell, from z0 up to z1."""
    x, y0 = iso(u, v, z0)
    y1 = iso(u, v, z1)[1]
    cel(d, Poly([(x - w, y0), (x - w, y1), (x + w, y1), (x + w, y0)]), col, sh=(w * 0.7, 0.0), lw=lw)


def _urn_parts(d, f, r, sd):
    """`_urn`'s parts, each inked as before; it inks them round whole and finishes them. Its shadow goes on `sd`."""
    clay, darkc, cream = URN_CLAY, URN_DARK, URN_CREAM

    def key(cx, y, half, col, step=3.2):
        # a zigzag painted round a pot
        n = int(half * 2 / step) + 2
        return lambda layer: stroke(layer, [(cx - half - step + i * step, y + (1.5 if i % 2 else -1.5)) for i in range(n + 1)],
                                    0.8, col)

    def handles(cx, base, top, low, out, col, k=1.0):
        for sgn in (-1, 1):
            cel(d, Limb([(cx + sgn * 3.0 * k, base - top * k), (cx + sgn * out * k, base - (top - 1.5) * k),
                         (cx + sgn * (out + 0.6) * k, base - (low + 3) * k), (cx + sgn * (out - 2.4) * k, base - low * k)],
                        [1.1, 1.1, 1.1, 1.1]), shade(col, 0.4), sh=None, lw=0.9)
    if f == 0:
        shadow(sd, 40, 95, 13, 5)
        handles(40, 96, 35, 24, 9.4, clay)
        _vase(d, _turned(40, 96, AMPHORA), clay, bands=((71.2, 72.6, cream), (72.6, 80, darkc), (80, 81.4, cream)),
              paint=key(40, 76.3, 12, cream))
        cel(d, Ell(40, 56, 5.0, 1.7), lit(clay, 0.4), sh=None, lw=0.9)
        Ell(40, 56.1, 3.3, 0.9).draw(d, fill=darkc)
    elif f == 1:
        shadow(sd, 41, 96, 21, 6.5)
        _vase(d, _turned(33.5, 95, JAR), clay, bands=((80, 82, cream), (84.6, 86, darkc)))
        cel(d, Poly(arc_pts(33.5, 70.4, 7.8, 3.6, 180, 360, 10) + arc_pts(33.5, 70.4, 7.8, 1.6, 0, 180, 8)[1:-1]), shade(clay, 0.5),
            sh=(1.6, 0.0), lw=1.0)
        cel(d, Ell(33.5, 66.4, 1.9, 1.5), shade(clay, 0.5), sh=None, lw=0.8)
        cel(d, Limb([(55.2, 85), (59.6, 86.5), (58.6, 92), (55.6, 92.5)], [0.9, 0.9, 0.9, 0.9]), shade(cream, 0.6), sh=None, lw=0.8)
        _vase(d, _turned(51.5, 97.5, JUG), cream, bands=((88.1, 90.5, (84, 128, 190)),), lw=1.1)
        cel(d, Ell(51.5, 80, 4.2, 1.4), lit(cream, 0.3), sh=None, lw=0.8)
        Ell(51.5, 80.1, 2.7, 0.75).draw(d, fill=darkc)
    elif f == 2:
        shadow(sd, 40, 96, 20, 6.5)
        # the lower half of an amphora, broken off along a jagged edge
        low = [p for p in AMPHORA if p[0] <= 19]
        pts = [(40 - w, 96 - h) for (h, w) in low] + [(31.5, 72), (34.5, 75.5), (37.5, 70.5), (40.5, 75), (43.5, 69.5), (46.6, 74.5),
                                                       (49.6, 71.5)] + [(40 + w, 96 - h) for (h, w) in reversed(low)]
        # its far side, standing higher than the near one, and the dark inside it
        cel(d, Poly([(29.4, 77), (30.4, 68.5), (33.5, 71.5), (36.5, 66), (40, 70), (43.5, 65.5), (47, 70.5), (50, 68), (50.6, 77),
                     (40, 80)]), shade(clay, 1.2), sh=None, lw=1.0)
        Ell(40, 76.8, 9.6, 3.0).draw(d, fill=darkc)
        _vase(d, Poly(pts), clay, bands=((80, 81.4, cream), (81.4, 88.6, darkc), (88.6, 90, cream)), paint=key(40, 85, 12, cream))
        for (x, y, a, k) in ((24.5, 96.5, -18, 1.0), (56.5, 95, 24, 0.9), (60.5, 98.6, -8, 0.6), (30, 99.4, 10, 0.55)):
            cel(d, Poly(xform([(-4.4, 1.6), (-1.6, -2.4), (3.8, -1.2), (4.6, 1.8), (0.4, 2.6)], x, y, a, k)), clay if k > 0.7 else cream,
                sh=(0.8, 0.5), lw=0.9)
    else:
        shadow(sd, 40, 95, 16, 5.5)
        for sgn in (-1, 1):
            cel(d, Limb([(40 + sgn * 10.4, 77.5), (40 + sgn * 15.2, 75.5), (40 + sgn * 14.6, 71), (40 + sgn * 11.6, 71.6)],
                        [1.1, 1.1, 1.1, 1.1]), shade(darkc, 0.2), sh=None, lw=0.9)
        _vase(d, _turned(40, 96, KRATER), darkc, bands=((71.8, 73, cream), (73, 81.5, clay), (81.5, 82.7, cream)),
              paint=key(40, 77.2, 13.5, darkc, step=3.6))
        cel(d, Ell(40, 67, 12.8, 3.2), lit(darkc, 0.6), sh=None, lw=0.9)
        Ell(40, 67.3, 10.6, 2.2).draw(d, fill=shade(darkc, 1.0))


def _stall_parts(d, f, r, sd):
    """`_stall`'s parts, each inked as before; it inks them round whole and finishes them. Its shadow goes on `sd`."""
    stripe = ((222, 78, 70), (70, 132, 220), (84, 172, 98), (242, 178, 56))[f]
    canvas = (250, 244, 228)
    wood = (188, 134, 84)
    shadow(sd, 37, 97, 29, 11)
    # the cloth at its back, the far posts
    cel(d, Poly([iso(0.12, 0.42, 58), iso(0.88, 0.42, 58), iso(0.88, 0.42, 0), iso(0.12, 0.42, 0)]),
        shade(mix(canvas, stripe, 0.25), 1.6), sh=None, lw=1.0)
    _post(d, 0.12, 0.42, 0, 64, shade(wood, 0.9))
    _post(d, 0.88, 0.42, 0, 64, shade(wood, 0.9))
    # the counter
    Tp, L, R = _vbox(d, 0.12, 0.88, 0.44, 0.80, 0, 21, wood)
    for s in (0.2, 0.4, 0.6, 0.8):
        stroke(d, [L(s, 0.12), L(s, 0.9)], 0.6, shade(wood, 1.6))
    stroke(d, [R(0.5, 0.12), R(0.5, 0.9)], 0.6, shade(wood, 2.2))
    # its goods, in two rows along it
    spots = [(s, t) for t in (0.3, 0.72) for s in (0.1, 0.26, 0.42, 0.58, 0.74, 0.9)]
    for k, (s, t) in enumerate(spots):
        x, y = Tp(s + (0.04 if t > 0.5 else 0.0), t)
        if f == 0:      # apples and oranges
            col = ((226, 60, 60), (255, 150, 50), (150, 200, 70))[(k + k // 6) % 3]
            cel(d, Ell(x, y - 2.2, 2.7, 2.6), col, sh=(0.7, 0.6), lw=0.8)
            Ell(x - 0.9, y - 3.2, 0.8, 0.7).draw(d, fill=lit(col, 1.4))
        elif f == 1:    # bottles of something bright
            col = ((255, 120, 184), (90, 214, 232), (140, 226, 120), (176, 130, 250))[(k * 3 + k // 6) % 4]
            cel(d, Poly([(x - 0.9, y - 7.4), (x + 0.9, y - 7.4), (x + 0.9, y - 5.2), (x + 2.3, y - 3.6), (x + 2.3, y),
                         (x - 2.3, y), (x - 2.3, y - 3.6), (x - 0.9, y - 5.2)]), col, sh=(0.7, 0.0), lw=0.8)
            Poly([(x - 1.1, y - 8.6), (x + 1.1, y - 8.6), (x + 1.1, y - 7.2), (x - 1.1, y - 7.2)]).draw(d, fill=(176, 130, 90))
        elif f == 2:    # cabbages, pumpkins, a few carrots
            kind = (k + k // 6) % 3
            if kind == 0:
                cel(d, Ell(x, y - 2.6, 3.3, 3.0), (132, 204, 104), sh=(0.9, 0.7), lw=0.8)
                stroke(d, arc_pts(x, y - 2.6, 1.6, 1.5, 200, 340, 5), 0.5, (84, 156, 80))
            elif kind == 1:
                cel(d, Ell(x, y - 2.4, 3.5, 2.8), (244, 146, 52), sh=(0.9, 0.7), lw=0.8)
                Poly([(x - 0.6, y - 6.2), (x + 0.8, y - 6.4), (x + 0.5, y - 4.6), (x - 0.5, y - 4.6)]).draw(d, fill=(96, 150, 70))
            else:
                cel(d, Poly([(x - 3.4, y - 2.6), (x + 2.6, y - 1.4), (x + 3.6, y - 0.4), (x - 3.0, y - 0.2)]), (255, 136, 48),
                    sh=None, lw=0.7)
                Poly([(x - 3.2, y - 1.4), (x - 5.6, y - 3.0), (x - 5.2, y - 0.6)]).draw(d, fill=(104, 176, 84))
        else:           # loaves and cheeses
            if (k + k // 6) % 3 == 2:
                cel(d, Poly([(x - 3.2, y), (x - 3.2, y - 2.6), (x + 1.0, y - 4.6), (x + 3.4, y - 2.6), (x + 3.4, y)]),
                    (255, 214, 96), sh=(0.9, 0.0), lw=0.8)
                Ell(x + 0.6, y - 1.6, 0.7, 0.7).draw(d, fill=(226, 170, 60))
            else:
                cel(d, Ell(x, y - 2.0, 3.8, 2.4), (224, 164, 96), sh=(0.9, 0.7), lw=0.8)
                for dx in (-1.4, 0.2, 1.8):
                    stroke(d, [(x + dx - 0.5, y - 3.2), (x + dx + 0.4, y - 1.6)], 0.5, (250, 220, 160))
    # the near posts
    _post(d, 0.12, 0.80, 21, 52, wood)
    _post(d, 0.88, 0.80, 21, 52, wood)
    # the awning: high at the back, low over the street, a tab hanging under each stripe
    n = 6
    ub = [0.06 + 0.90 * i / n for i in range(n + 1)]
    v0, z0, v1, z1 = 0.30, 66.0, 0.92, 50.0
    xe, ye = iso(0.96, v1, z1)
    xb, yb = iso(0.96, v0, z0)
    for k in range(4):      # the tabs along its end
        p0 = (xe + (xb - xe) * k / 4.0, ye + (yb - ye) * k / 4.0)
        p1 = (xe + (xb - xe) * (k + 1) / 4.0, ye + (yb - ye) * (k + 1) / 4.0)
        cel(d, Poly([p0, p1, (p1[0], p1[1] + 4.0), ((p0[0] + p1[0]) / 2.0, (p0[1] + p1[1]) / 2.0 + 6.4), (p0[0], p0[1] + 4.0)]),
            shade(stripe if k % 2 else canvas, 1.5), sh=None, lw=0.9)
    for i in range(n):
        c = stripe if i % 2 == 0 else canvas
        p0, p1 = iso(ub[i], v1, z1), iso(ub[i + 1], v1, z1)
        cel(d, Poly([p0, p1, (p1[0], p1[1] + 4.2), ((p0[0] + p1[0]) / 2.0, (p0[1] + p1[1]) / 2.0 + 6.8), (p0[0], p0[1] + 4.2)]),
            shade(c, 0.6), sh=None, line_color=ink(stripe), lw=0.9)
    for i in range(n):
        c = stripe if i % 2 == 0 else canvas
        Poly([iso(ub[i], v0, z0), iso(ub[i + 1], v0, z0), iso(ub[i + 1], v1, z1), iso(ub[i], v1, z1)]).draw(d, fill=c)
    Poly([iso(ub[0], v0, z0), iso(ub[n], v0, z0), iso(ub[n], v1, z1), iso(ub[0], v1, z1)]).draw(
        d, fill=None, outline=ink(stripe), width=1.1)


def _well_parts(d, f, r, sd):
    """`_well`'s parts, each inked as before; it inks them round whole and finishes them. Its shadow goes on `sd`."""
    stone = WELL_STONE
    wood = (160, 110, 70)
    if f in (0, 3):
        shadow(sd, 40, 95, 22, 8)
        _drum(d, 40, 76, 18, 8.5, 15, stone)
        if f == 0:
            for x in (23.6, 56.4):
                cel(d, Poly([(x - 1.5, 77), (x - 1.5, 42), (x + 1.5, 42), (x + 1.5, 77)]), wood, sh=(0.9, 0.0), lw=1.0)
            cel(d, RRect(22, 55.6, 58, 58.6, 1.4), shade(wood, 0.6), sh=None, lw=1.0)
            stroke(d, [(40, 58.6), (40, 64.5)], 0.8, (226, 208, 168))
            stroke(d, arc_pts(40, 66.6, 3.6, 2.6, 180, 360, 6), 0.7, (104, 108, 132))
            _bucket(d, 40, 74.5)
            roof = Poly([(16, 46.5), (23.5, 30.5), (56.5, 30.5), (64, 46.5)])
            cel(d, roof, CLAY, sh=(3.4, 0.0), lw=1.2)
            for (y, x0, x1) in ((36, 21.5, 58.5), (41.4, 19, 61)):
                stroke(d, [(x0, y), (x1, y)], 0.7, shade(CLAY, 1.9))
            for x in (27, 33.5, 40, 46.5, 53):
                stroke(d, [(x, 31.5), (40 + (x - 40) * 1.16, 36)], 0.6, shade(CLAY, 1.9))
            for x in (23.5, 30.5, 37, 43, 49.5, 56.5):
                stroke(d, [(40 + (x - 40) * 1.16, 36), (40 + (x - 40) * 1.3, 41.4)], 0.6, shade(CLAY, 1.9))
            cel(d, RRect(22, 28.4, 58, 31.6, 1.4), lit(CLAY, 0.5), sh=None, lw=1.0)
        else:
            for x in (23.6, 56.4):
                cel(d, Poly([(x - 1.6, 77), (x - 1.6, 50), (x, 47.6), (x + 1.6, 50), (x + 1.6, 77)]), wood, sh=(0.9, 0.0), lw=1.0)
            cel(d, RRect(22, 54.4, 58, 59.6, 2.4), lit(wood, 0.5), sh=(0.0, 1.6), lw=1.0)
            for x in (34, 37, 40, 43, 46):
                stroke(d, [(x, 54.8), (x - 0.8, 59.2)], 0.8, (226, 208, 168))
            stroke(d, [(47, 59.2), (47, 69)], 0.8, (226, 208, 168))
            cel(d, Limb([(58, 57), (63, 57), (63, 64.5)], 1.0), IRON, sh=None, lw=0.9)
            cel(d, Ell(63, 65.6, 1.8, 1.8), wood, sh=None, lw=0.8)
            _bucket(d, 28.5, 76.5, 1.05)
            stroke(d, arc_pts(28.5, 68.2, 3.8, 3.4, 180, 360, 6), 0.7, (104, 108, 132))
    elif f == 1:
        shadow(sd, 40, 96, 27, 10)
        _drum(d, 40, 82, 24, 11, 9, stone, water=WATER, rows=1)
        for x in (31.5, 48.5):      # what falls from the upper bowl
            stroke(d, [(x, 61), (x + (0.8 if x > 40 else -0.8), 80)], 1.5, (190, 232, 255))
        cel(d, Poly([(36.8, 83), (37.8, 62), (42.2, 62), (43.2, 83)]), stone, sh=(1.4, 0.0), lw=1.0)
        bowl = Poly([(28.5, 58)] + arc_pts(40, 58, 11.5, 6.4, 180, 0, 12) + [(51.5, 58)] +
                    arc_pts(40, 58, 11.5, 3.6, 0, -180, 12)[1:-1])
        cel(d, bowl, stone, sh=(3.4, 0.0), lw=1.1)
        cel(d, Ell(40, 58, 11.5, 3.6), lit(stone, 0.6), sh=None, lw=1.0)
        Ell(40, 58.2, 9, 2.4).draw(d, fill=WATER)
        cel(d, Poly([(38.6, 58), (39, 49), (41, 49), (41.4, 58)]), stone, sh=(0.8, 0.0), lw=0.9)
        cel(d, Ell(40, 47.6, 2.6, 2.4), lit(stone, 0.5), sh=(0.8, 0.6), lw=0.9)
        for sgn in (-1, 1):
            stroke(d, [(40 + sgn * 1.5, 46.5), (40 + sgn * 5, 46.2), (40 + sgn * 7.4, 50), (40 + sgn * 8, 56)], 1.1,
                   (190, 232, 255))
        for (x, y, w) in ((27, 83.5, 5), (51, 86.5, 6), (36, 88.5, 4)):
            stroke(d, [(x - w / 2.0, y), (x + w / 2.0, y)], 0.8, (190, 232, 255))
    else:
        shadow(sd, 40, 97, 30, 9)
        _post(d, 0.14, 0.52, 0, 34, wood, w=1.8, lw=1.0)
        x, y = iso(0.14, 0.52, 30)
        cel(d, Limb([(x, y), (x + 8.5, y + 2.2)], [1.6, 1.3]), IRON, sh=None, lw=0.9)
        cel(d, Limb([(x - 1, y - 2), (x - 8, y - 7.5)], [1.0, 1.0]), IRON, sh=None, lw=0.9)
        stroke(d, [(x + 9, y + 3), (x + 9.4, y + 13)], 1.3, (190, 232, 255))
        Tp, L, R = _vbox(d, 0.1, 0.92, 0.36, 0.7, 0, 14, stone)
        cel(d, Poly([Tp(0.05, 0.16), Tp(0.95, 0.16), Tp(0.95, 0.84), Tp(0.05, 0.84)]), WATER, sh=None, line_color=ink(stone),
            lw=0.8)
        stroke(d, [Tp(0.3, 0.42), Tp(0.5, 0.42)], 0.8, (190, 232, 255))
        stroke(d, [Tp(0.6, 0.66), Tp(0.8, 0.66)], 0.8, (190, 232, 255))
        for s in (0.33, 0.67):
            stroke(d, [L(s, 0.12), L(s, 0.9)], 0.7, shade(stone, 1.7))
        _bucket(d, 62, 101, 0.95)


def _tent_parts(d, f, r, sd):
    """`_tent`'s parts, each inked as before; it inks them round whole and finishes them. Its shadow goes on `sd`."""
    trim = ((214, 70, 70), (64, 124, 214), (80, 164, 96), (236, 172, 56))[f]
    canvas = CANVAS
    if f in (0, 2):
        shadow(sd, 40, 97, 31, 10)
        zr, vf, vb = 41.0, 0.86, 0.14
        ft, bt = iso(0.5, vf, zr), iso(0.5, vb, zr)
        fl, fr, br = iso(0.06, vf, 0), iso(0.94, vf, 0), iso(0.94, vb, 0)
        # the long side, in shade
        side = Poly([ft, bt, br, fr])
        hem = Poly([(fr[0], fr[1]), (br[0], br[1]), (br[0] - (br[0] - bt[0]) * 0.14, br[1] - (br[1] - bt[1]) * 0.14),
                    (fr[0] - (fr[0] - ft[0]) * 0.14, fr[1] - (fr[1] - ft[1]) * 0.14)])
        cel(d, side, shade(canvas, 0.9), sh=None, regions=[(hem, shade(trim, 1.0))], lw=1.2)
        for k in (0.33, 0.66):
            stroke(d, [(ft[0] + (bt[0] - ft[0]) * k, ft[1] + (bt[1] - ft[1]) * k),
                       (fr[0] + (br[0] - fr[0]) * k, fr[1] + (br[1] - fr[1]) * k)], 0.6, shade(canvas, 2.0))
        # the end the door is in
        end = Poly([fl, fr, ft])
        cel(d, end, canvas, sh=None, lw=1.2)
        door = Poly([iso(0.5, vf, 30), iso(0.68, vf, 0), iso(0.34, vf, 0)])
        door.draw(d, fill=(76, 60, 70))
        cel(d, Poly([iso(0.5, vf, 30), iso(0.34, vf, 0), iso(0.24, vf, 0), iso(0.33, vf, 14)]), lit(canvas, 0.4), sh=None, lw=0.9)
        cel(d, Poly([iso(0.5, vf, 30), iso(0.68, vf, 0), iso(0.78, vf, 0), iso(0.68, vf, 14)]), shade(canvas, 0.5), sh=None,
            lw=0.9)
        stroke(d, [fl, ft], 1.6, trim)
        stroke(d, [ft, bt], 1.8, trim)
        stroke(d, [fl, ft, bt], 0.5, ink(trim))
        # the pole's head, a pennon on it
        cel(d, Poly([(ft[0] - 0.9, ft[1] + 1), (ft[0] - 0.9, ft[1] - 11), (ft[0] + 0.9, ft[1] - 11), (ft[0] + 0.9, ft[1] + 1)]),
            (150, 104, 66), sh=None, lw=0.9)
        cel(d, Poly([(ft[0] + 0.9, ft[1] - 11), (ft[0] + 10, ft[1] - 8.6), (ft[0] + 0.9, ft[1] - 5.6)]), trim, sh=None, lw=0.9)
        if f == 2:      # a patch, a stitch round it
            px, py = (ft[0] + bt[0] + fr[0] + br[0]) / 4.0 + 2, (ft[1] + bt[1] + fr[1] + br[1]) / 4.0 - 4
            cel(d, Poly([(px - 4, py - 1), (px + 3, py - 4.5), (px + 4.4, py + 1.5), (px - 2.6, py + 5)]), shade(canvas, 0.6),
                sh=None, lw=0.7)
    else:
        shadow(sd, 40, 97, 31, 12)
        cx, wy, wh = 40.0, 76.0, 15.0
        rx, ry = 27.0, 12.5
        # its wall
        wall = Poly([(cx - rx, wy)] + arc_pts(cx, wy + wh, rx, ry, 180, 0, 16) + [(cx + rx, wy)])
        cel(d, wall, canvas, sh=(rx * 0.42, 0.0), lw=1.2)
        for a in (150, 125, 100, 75, 50, 30):
            x = cx + rx * math.cos(math.radians(a))
            y = ry * math.sin(math.radians(a))
            stroke(d, [(x, wy + y + 2), (x, wy + wh + y - 1.2)], 0.6, shade(canvas, 1.8))
        door = [(cx + rx * math.cos(math.radians(a)), wy + wh + ry * math.sin(math.radians(a))) for a in (128, 118, 108, 98)]
        Poly(door + [(door[-1][0], door[-1][1] - 15), ((door[0][0] + door[-1][0]) / 2.0, door[0][1] - 19.5),
                     (door[0][0], door[0][1] - 13.4)]).draw(d, fill=(76, 60, 70))
        # its roof: a cone in stripes, a scalloped edge hanging round it
        apex = (cx, 31.0)
        ex, ey = rx + 2.6, ry + 1.2
        angs = [180 - i * 22.5 for i in range(9)]
        rim = [(cx + ex * math.cos(math.radians(a)), wy + ey * math.sin(math.radians(a))) for a in angs]
        for i in range(8):
            c = trim if i % 2 == 0 else canvas
            p0, p1 = rim[i], rim[i + 1]
            mid = ((p0[0] + p1[0]) / 2.0, (p0[1] + p1[1]) / 2.0)
            cel(d, Poly([p0, p1, (p1[0], p1[1] + 3.6), (mid[0], mid[1] + 6.2), (p0[0], p0[1] + 3.6)]),
                shade(c, 0.5 if i < 5 else 1.5), sh=None, line_color=ink(trim), lw=0.9)
        for i in range(8):
            c = trim if i % 2 == 0 else canvas
            Poly([apex, rim[i], rim[i + 1]]).draw(d, fill=c if i < 5 else shade(c, 1.2))
        Poly([apex] + rim).draw(d, fill=None, outline=ink(trim), width=1.2)
        cel(d, Poly([(cx - 0.9, 32), (cx - 0.9, 19), (cx + 0.9, 19), (cx + 0.9, 32)]), (150, 104, 66), sh=None, lw=0.9)
        cel(d, Poly([(cx + 0.9, 19), (cx + 11, 21.6), (cx + 0.9, 24.6)]), trim, sh=None, lw=0.9)
        cel(d, Ell(cx, 18.4, 1.7, 1.7), GOLD, sh=None, lw=0.8)


def _haystack_parts(d, f, r, sd):
    """`_haystack`'s parts, each inked as before; it inks them round whole and finishes them. Its shadow goes on `sd`."""
    hay = HAY
    lw = 1.2 * PROP_INK
    if f == 0:
        shadow(sd, 40, 95, 26, 8)
        fork = (150, 104, 66)
        cel(d, Limb([(62.5, 40), (52, 68)], 1.0), fork, sh=None, lw=0.9)
        cel(d, Poly([(59.6, 39), (62, 34), (66.6, 36.4), (64.6, 41)]), fork, sh=None, lw=0.9)
        blob(d, [Ell(40, 79, 25, 16), Ell(40, 67, 19.5, 14), Ell(40.5, 57, 12.5, 9.5), RRect(16, 80, 64, 95, 5)], hay,
             sh=(4.0, 2.0), lw=lw, regions=[(Ell(32, 58, 7, 4), lit(hay, 0.7)), (Ell(25, 74, 5, 4), lit(hay, 0.5))])
        _straws(d, ((30, 66, -1.0), (38, 62, -0.4), (46, 67, 0.6), (24, 79, -1.2), (34, 78, -0.5), (44, 80, 0.4),
                    (53, 78, 1.0), (40, 71, 0.0), (50, 88, 0.8), (29, 88, -0.8), (40, 88, 0.0)), shade(hay, 1.5))
        _straws(d, ((34, 70, -0.6), (48, 73, 0.7), (27, 84, -1.0), (57, 85, 1.2), (44, 60, 0.3)), lit(hay, 1.2))
    elif f == 1:
        shadow(sd, 40, 96, 30, 10)
        Tp, L, R = _vbox(d, 0.08, 0.92, 0.36, 0.76, 0, 19, hay)
        for s in (0.3, 0.7):
            stroke(d, [Tp(s, 0), Tp(s, 1), L(s, 1)], 0.8, (150, 104, 66))
        _straws(d, [L(s, t) + (0.4,) for (s, t) in ((0.1, 0.2), (0.2, 0.5), (0.45, 0.25), (0.55, 0.55), (0.85, 0.3), (0.9, 0.6))],
                shade(hay, 1.5), 0.8)
        Tp, L, R = _vbox(d, 0.3, 0.72, 0.18, 0.9, 19, 36, lit(hay, 0.25))
        for s in (0.3, 0.7):
            stroke(d, [Tp(0, 1 - s), Tp(1, 1 - s), R(s, 1)], 0.8, (150, 104, 66))
        _straws(d, [L(s, t) + (0.4,) for (s, t) in ((0.2, 0.2), (0.6, 0.4), (0.8, 0.15))] +
                [R(s, t) + (-0.4,) for (s, t) in ((0.1, 0.25), (0.45, 0.4), (0.55, 0.15), (0.9, 0.35))], shade(hay, 1.7), 0.8)
    elif f == 2:
        shadow(sd, 40, 95, 24, 8)
        ear = (240, 178, 66)

        def sheaf(x, y, lean, k=1.0):
            pts = [(x - 7 * k, y), (x - 2.6 * k + lean * 0.5, y - 17 * k), (x - 8 * k + lean, y - 29 * k),
                   (x - 4.5 * k + lean, y - 34 * k),
                   (x - 1.5 * k + lean, y - 30.5 * k), (x + 1.5 * k + lean, y - 35.5 * k), (x + 4.5 * k + lean, y - 31 * k),
                   (x + 8 * k + lean, y - 33 * k), (x + 2.6 * k + lean * 0.5, y - 17 * k), (x + 7 * k, y)]
            heads = Poly([(x - 10 * k + lean, y - 25 * k), (x + 10 * k + lean, y - 25 * k), (x + 10 * k + lean, y - 37 * k),
                          (x - 10 * k + lean, y - 37 * k)])
            cel(d, Poly(pts), hay, sh=(2.0 * k, 0.0), regions=[(heads, ear)], lw=1.2)
            for dx in (-2.6, 0.0, 2.6):
                stroke(d, [(x + dx * k, y - 2 * k), (x + dx * 0.4 * k + lean * 0.4, y - 13 * k)], 0.6, shade(hay, 1.5))
            stroke(d, [(x - 3.0 * k + lean * 0.5, y - 17 * k), (x + 3.0 * k + lean * 0.5, y - 17 * k)], 1.5, (150, 104, 66))
        sheaf(27, 92, 8.0, 1.15)
        sheaf(53, 92, -8.0, 1.15)
        sheaf(40, 97, 0.0, 1.25)
    else:
        shadow(sd, 40, 95, 14, 5)
        pole = (150, 104, 66)
        shirt = (206, 84, 70)
        cel(d, Poly([(38.6, 96), (38.8, 40), (41.2, 40), (41.4, 96)]), pole, sh=(0.9, 0.0), lw=1.0)
        cel(d, RRect(20, 50.6, 60, 53.4, 1.2), pole, sh=None, lw=1.0)
        for sgn in (-1, 1):     # straw at his cuffs
            x = 40 + sgn * 18.5
            cel(d, Poly([(x, 49.5), (x + sgn * 5.5, 47.5), (x + sgn * 3.6, 51), (x + sgn * 6.5, 52), (x + sgn * 3.6, 53.6),
                         (x + sgn * 5.5, 56.5), (x, 54.5)]), hay, sh=None, lw=0.9)
        cel(d, Poly([(31.5, 71), (33.5, 76.5), (36, 72), (38.5, 77.5), (41, 72.5), (43.5, 77.5), (46, 72), (48, 76), (49, 70)]),
            hay, sh=None, lw=0.9)
        patch = Poly([(42, 60), (47, 60), (47, 65.5), (42, 65.5)])
        blob(d, [Poly([(33.4, 48), (46.6, 48), (49, 72), (31, 72)]), Poly([(21.5, 48.4), (34, 47.6), (34, 57), (21.5, 55.6)]),
                 Poly([(46, 47.6), (58.5, 48.4), (58.5, 55.6), (46, 57)])], shirt, sh=(2.2, 0.6), lw=1.1 * PROP_INK,
             regions=[(patch, (246, 202, 90))])
        cel(d, Ell(40, 41, 7.2, 7.6), (232, 208, 156), sh=(1.8, 1.0), lw=1.1)
        for x in (37.2, 42.8):
            Ell(x, 40.4, 1.2, 1.3).draw(d, fill=(64, 52, 56))
        stroke(d, [(36.8, 44.2), (38.6, 45.4), (41.4, 45.4), (43.2, 44.2)], 0.7, (110, 76, 60))
        cel(d, Poly([(34.6, 35.4), (36, 26.4), (44, 26.4), (45.4, 35.4)]), (214, 172, 88), sh=(1.6, 0.0),
            regions=[(Poly([(34, 31.6), (46, 31.6), (46, 34.4), (34, 34.4)]), shirt)], lw=1.1)
        cel(d, Ell(40, 35.6, 11.6, 3.0), (214, 172, 88), sh=(2.0, 0.8), lw=1.1)


def _scarecrow_parts(d, f, r, sd):
    """`_scarecrow`'s parts, each inked as before; it inks them round whole and finishes them. Its shadow goes on `sd`."""
    coat = ((86, 122, 184), (158, 114, 84), (104, 158, 108), (146, 108, 170))[f]
    hat = (220, 178, 92)
    pole = (150, 104, 66)
    sack = (234, 212, 162)
    shadow(sd, 40, 95, 14, 5)
    cel(d, Poly([(38.6, 96.5), (38.8, 40), (41.2, 40), (41.4, 96.5)]), pole, sh=(0.9, 0.0), lw=1.0)
    cel(d, RRect(18.5, 50.4, 61.5, 53.2, 1.2), pole, sh=None, lw=1.0)
    for sgn in (-1, 1):     # straw at his cuffs
        x = 40 + sgn * 18.5
        cel(d, Poly([(x, 49.2), (x + sgn * 5.6, 47.2), (x + sgn * 3.6, 50.8), (x + sgn * 6.6, 52), (x + sgn * 3.6, 53.8),
                     (x + sgn * 5.6, 57), (x, 55)]), HAY, sh=None, lw=0.9)
    # and under his hem
    cel(d, Poly([(32.5, 72), (34, 82.5), (36.4, 77.5), (38.6, 84), (41, 78), (43.6, 83.5), (45.8, 77.5), (47.6, 81.5), (48.5, 72)]),
        HAY, sh=None, lw=0.9)
    # the coat: ragged along its hem and its sleeves
    body = Poly([(33.2, 47.6), (46.8, 47.6), (50.8, 72.5), (48.6, 79), (46, 74), (43.4, 79.6), (40.6, 74.6), (37.8, 79.2),
                 (35.2, 74), (32.4, 78.4), (29.2, 72.5)])
    left = Poly([(20.5, 48.2), (34, 47.4), (34.4, 58.2), (30.6, 56), (28, 60.6), (25, 56.2), (20.5, 58.6)])
    right = Poly([(59.5, 48.2), (46, 47.4), (45.6, 58.2), (49.4, 56), (52, 60.6), (55, 56.2), (59.5, 58.6)])
    patch = [(Poly([(42.2, 64), (47.4, 63.4), (47.8, 69), (42.6, 69.6)]), (246, 206, 96) if f != 1 else (206, 84, 70))]
    if f == 3:
        patch.append((Poly([(33.4, 55), (37.6, 55.6), (37, 60), (32.8, 59.4)]), (104, 170, 150)))
    blob(d, [body, left, right], coat, sh=(2.2, 0.6), lw=1.1 * PROP_INK, regions=patch)
    stroke(d, [(40, 49), (40, 73)], 0.7, shade(coat, 1.6))
    for y in (55, 61, 67):
        Ell(39.9, y, 1.0, 1.0).draw(d, fill=(246, 226, 150))
    stroke(d, [(31.6, 63.6), (48.4, 63.6)], 1.3, (120, 84, 56))
    # his head, and its face stitched on
    cel(d, Ell(40, 41, 7.2, 7.6), sack, sh=(1.8, 1.0), lw=1.1)
    if f == 2:
        for x in (37.2, 42.8):
            stroke(d, [(x - 1.1, 39.3), (x + 1.1, 41.5)], 0.7, (64, 52, 56))
            stroke(d, [(x + 1.1, 39.3), (x - 1.1, 41.5)], 0.7, (64, 52, 56))
    else:
        for x in (37.2, 42.8):
            Ell(x, 40.4, 1.2, 1.3).draw(d, fill=(64, 52, 56))
    stroke(d, [(36.8, 44.4), (38.6, 45.5), (41.4, 45.5), (43.2, 44.4)], 0.7, (110, 76, 60))
    for x in (38.4, 40, 41.6):
        stroke(d, [(x, 44.7), (x, 46.3)], 0.5, (110, 76, 60))
    if f == 2:      # a scarf
        cel(d, Poly([(33.4, 46.4), (46.6, 46.4), (46, 50.4), (34, 50.4)]), (214, 70, 70), sh=(0.0, 1.0), lw=0.9)
        cel(d, Poly([(43, 49.6), (46.8, 49.6), (48.4, 59.5), (44.6, 60.5)]), (214, 70, 70), sh=(0.9, 0.0), lw=0.9)
    # the hat
    band = ((206, 84, 70), (90, 76, 70), (246, 206, 96), (86, 122, 184))[f]
    if f == 3:      # a tall one, its point fallen over
        cel(d, Poly([(34.4, 35.6), (37.6, 25), (43.5, 21), (50, 24.5), (45, 26.5), (45.6, 35.6)]), hat, sh=(1.6, 0.0),
            regions=[(Poly([(33, 31.4), (47, 31.4), (47, 34.4), (33, 34.4)]), band)], lw=1.1)
    else:
        top = (26.4, 28.6, 25.4)[f]
        cel(d, Poly([(34.6, 35.4), (36, top), (44, top), (45.4, 35.4)]), hat, sh=(1.6, 0.0),
            regions=[(Poly([(34, 31.6), (46, 31.6), (46, 34.4), (34, 34.4)]), band)], lw=1.1)
    cel(d, Ell(40, 35.6, 11.8, 3.0), hat, sh=(2.0, 0.8), lw=1.1)
    if f == 0:      # a straw or two out through its brim
        stroke(d, [(49.5, 34.2), (54.4, 30.4)], 0.8, HAY)
        stroke(d, [(50, 35.4), (55.4, 34)], 0.8, HAY)
    if f == 1:      # a pie tin hung from its arm on a string, to rattle in the wind
        stroke(d, [(55.5, 53.2), (55.8, 60.4)], 0.4, (220, 210, 190))
        cel(d, Ell(56.0, 63.6, 3.6, 3.4), (190, 196, 214), sh=(0.9, 0.9), hi=(0.6, 0.6), hi_tone=(240, 244, 252), lw=0.7)
        Ell(56.0, 63.6, 1.8, 1.7).draw(d, fill=(160, 166, 186))


def _signpost_parts(d, f, r, sd):
    """`_signpost`'s parts, each inked as before; it inks them round whole and finishes them. Its shadow goes on `sd`."""
    post = (150, 104, 66)
    board = (214, 168, 110)
    shadow(sd, 40, 95, 11, 4.6)
    for (x, y, k) in ((34.6, 96.4, 1.0), (45.6, 97, 0.8)):
        pebble(d, x, y, 3.3 * k, 2.2 * k, (172, 166, 158))
    cel(d, Poly([(37.8, 96.5), (38.2, 35), (40, 31.5), (41.8, 35), (42.2, 96.5)]), post, sh=(1.2, 0.0), lw=1.0)
    boards = (
        ((45.5, 45, 15.0, 1, -3),),
        ((45.5, 42.5, 15.0, 1, -3), (34.5, 55.5, 13.5, -1, 3)),
        ((34.5, 46, 15.0, -1, 2),),
        ((34.5, 42, 14.0, -1, -2), (46, 54.5, 13.0, 1, 4)),
    )[f]
    for (cx, y, half, way, tilt) in boards:
        _sign_board(d, cx, y, half, 9.8, way, tilt, board if way > 0 else shade(board, 0.25))
        for dy in (-2.4, 2.4):
            Ell(40, y + dy + (40 - cx) * math.sin(math.radians(tilt)), 0.8, 0.8).draw(d, fill=shade(board, 2.6))


def _torii_parts(d, f, r, sd):
    """`_torii`'s parts, each inked as before; it inks them round whole and finishes them. Its shadow goes on `sd`."""
    shadow(sd, 40, 95, 24, 5.0)
    for px in (26.0, 54.0):
        cel(d, Poly([(px - 3.1, 96.5), (px - 2.6, 24), (px + 2.6, 24), (px + 3.1, 96.5)]), VERMILION, sh=(1.7, 0.0), lw=1.1)
        cel(d, Poly([(px - 3.6, 97.5), (px - 3.3, 88), (px + 3.3, 88), (px + 3.6, 97.5)]), TORII_BLACK, sh=(1.4, 0.0), lw=1.0)
        if f == 3:
            blob(d, [Ell(px - 1.6, 89.5, 2.6, 1.8), Ell(px + 1.4, 91.0, 2.2, 1.5)], (110, 150, 80), sh=(0.6, 0.6), lw=0.7)
    # the lower lintel, its ends standing out past the posts
    cel(d, RRect(16.5, 33.0, 63.5, 37.6, 0.8), VERMILION, sh=(0.0, 1.2), lw=1.0)
    # the strut between the lintels, or a plaque on it
    if f == 2:
        cel(d, RRect(34.5, 22.5, 45.5, 33.5, 0.8), TORII_BLACK, sh=None, lw=0.9)
        cel(d, RRect(36.2, 24.2, 43.8, 31.8, 0.5), (66, 52, 58), sh=None, line_color=GOLD, lw=0.8)
        for yy in (26.0, 28.2, 30.4):
            stroke(d, [(38.2, yy), (41.8, yy)], 0.8, GOLD)
    else:
        cel(d, RRect(37.6, 22.5, 42.4, 33.5, 0.5), VERMILION, sh=(1.0, 0.0), lw=0.9)
    # the upper lintel: a vermilion beam, and the black cap over it swept up at both ends
    cel(d, RRect(17.0, 19.8, 63.0, 24.6, 0.6), VERMILION, sh=(0.0, 1.2), lw=1.0)
    top_edge = [(8.5, 10.5), (14.0, 14.2), (22.0, 15.8), (40.0, 16.6), (58.0, 15.8), (66.0, 14.2), (71.5, 10.5)]
    low_edge = [(69.5, 15.0), (64.0, 18.4), (40.0, 20.4), (16.0, 18.4), (10.5, 15.0)]
    cel(d, Poly(top_edge + low_edge), TORII_BLACK, sh=None, lw=1.0)
    stroke(d, [(14.5, 15.0), (40.0, 17.4), (65.5, 15.0)], 0.7, lit(TORII_BLACK, 0.6))
    if f == 1:
        # a straw rope hung under the lower lintel, and its white paper zigzags
        rope = [(x, 39.4 + 3.4 * math.sin(math.pi * (x - 23.0) / 34.0)) for x in (23.0, 28.0, 34.0, 40.0, 46.0, 52.0, 57.0)]
        cel(d, Limb(rope, [1.8] * len(rope), cap=True, cap0=True), SHIMENAWA, sh=(0.0, 0.6), lw=0.8)
        for x in (31.0, 40.0, 49.0):
            y = 39.4 + 3.4 * math.sin(math.pi * (x - 23.0) / 34.0) + 1.4
            cel(d, Poly([(x - 1.4, y), (x + 1.2, y), (x - 0.2, y + 2.4), (x + 1.4, y + 2.4), (x - 0.4, y + 5.0), (x - 1.8, y + 5.0),
                         (x - 0.6, y + 2.6), (x - 2.0, y + 2.6)]), (250, 250, 246), sh=None, lw=0.6)


def _statue_parts(d, f, r, sd):
    """`_statue`'s parts, each inked as before; it inks them round whole and finishes them. Its shadow goes on `sd`."""
    shadow(sd, 40, 96, 23, 9)
    _plinth(d, (190, 192, 204))
    col = (STATUE_STONE, BRONZE, STATUE_STONE, BRONZE)[f]
    dark = shade(col, 1.2)
    lw = 1.1 * PROP_INK
    dy = 5.0    # the figures are drawn with their feet at 69.5; the plinth's top is this much lower

    def E(*a):
        return Ell(*a).shift(0, dy)

    def Pl(pts):
        return Poly(pts).shift(0, dy)

    def Lm(pts, w):
        return Limb(pts, w).shift(0, dy)

    def st(pts, w, c):
        stroke(d, [(x, y + dy) for (x, y) in pts], w, c)
    if f == 0:
        cel(d, Pl([(32.5, 45), (47.5, 45), (50, 67.5), (30, 67.5)]), dark, sh=None, lw=1.0)      # his cloak
        blob(d, [Pl([(35.5, 69.5), (36, 55), (44, 55), (44.5, 69.5)]), Pl([(34, 58), (33.6, 44), (46.4, 44), (46, 58)]),
                 E(33.2, 45, 4.3, 3.5), E(46.8, 45, 4.3, 3.5),
                 Lm([(33, 46), (33.4, 52), (39, 54.5)], [2.4, 2.2, 2.0]), Lm([(47, 46), (46.6, 52), (41, 54.5)], [2.4, 2.2, 2.0]),
                 E(40, 36, 5.5, 6.2), Pl([(39, 31), (37.6, 26), (41, 23.5), (45.5, 26.5), (43.5, 31)])],
             col, sh=(1.8, 0.6), lw=lw)
        st([(36.6, 35.6), (43.4, 35.6)], 1.3, ink(col))
        st([(40, 35.6), (40, 40)], 1.0, ink(col))
        st([(40, 61), (40, 69)], 0.7, ink(col))
        sword = lit(col, 0.9)
        cel(d, Pl([(38.9, 54), (41.1, 54), (40.9, 67.5), (40, 69.6), (39.1, 67.5)]), sword, sh=(0.8, 0.0), lw=0.8)
        cel(d, RRect(35.4, 52.6, 44.6, 54.8, 0.8).shift(0, dy), sword, sh=None, lw=0.8)
        cel(d, E(40, 50.4, 1.5, 1.5), sword, sh=None, lw=0.8)
    elif f == 1:
        cel(d, Lm([(52.5, 69.5), (52.5, 27)], 1.0), dark, sh=None, lw=0.9)                       # his staff
        blob(d, [Pl([(35, 45), (45, 45), (49.5, 69.5), (30.5, 69.5)]),
                 Lm([(35.4, 46.5), (32.6, 54), (34.4, 59)], [2.7, 2.7, 2.3]),
                 Lm([(44.6, 46.5), (49, 50.5), (52, 48.5)], [2.7, 2.5, 2.1]),
                 E(40, 40, 4.8, 5.2), E(40, 36.2, 8.2, 2.3), Pl([(34.8, 36), (45.2, 36), (43, 25), (46.4, 21.5), (41, 22.5)])],
             col, sh=(1.8, 0.6), lw=lw)
        cel(d, Pl([(36.4, 41.6), (43.6, 41.6), (42, 47), (40, 51.5), (38, 47)]), lit(col, 0.8), sh=(0.9, 0.0),
            lw=0.8)                                                                                 # his beard
        st([(33, 58.5), (47.6, 58.5)], 0.8, ink(col))
        st([(40, 59), (39.4, 69)], 0.6, ink(col))
        cel(d, E(52.5, 24.4, 3.3, 3.3), lit(col, 0.9), sh=(0.9, 0.9), lw=0.9)
    elif f == 2:
        cel(d, Pl([(44, 57), (49.5, 41), (57.5, 26), (56.4, 36.5), (61, 33), (57.6, 43), (61.6, 41.5), (56.6, 50.5),
                   (59.4, 50.6), (51, 61)]), dark, sh=None, lw=1.0)                              # the far wing
        blob(d, [E(42.4, 58, 7.6, 11), E(46.8, 64.4, 6.6, 5.6),
                 Lm([(38, 56), (36.8, 64), (36.4, 69)], [2.7, 2.3, 2.3]), Lm([(42, 59), (41.4, 65), (41, 69)], [2.3, 2.1, 2.1]),
                 Lm([(40.6, 51), (38, 44.5), (36.4, 40)], [4.6, 4.1, 3.7]), E(35.8, 38.4, 5.0, 4.4),
                 Pl([(36.4, 35), (38.2, 29.5), (40.2, 35.6)]), Pl([(32, 36.6), (26.6, 40.4), (31.6, 41.8)]),
                 Lm([(51.5, 67), (56, 66.4), (58, 62.5), (56, 59)], [1.4, 1.3, 1.2, 1.8])],
             col, sh=(1.8, 0.8), lw=lw)
        E(34.4, 37.6, 1.0, 1.0).draw(d, fill=ink(col))
        for (x0, y0, x1, y1) in ((38.6, 49, 42.4, 50.8), (39.4, 52.6, 43.2, 54.2)):                 # its ruff
            st([(x0, y0), (x1, y1)], 0.7, shade(col, 1.6))
        st([(48, 44.5), (52.5, 35.5)], 0.7, ink(col))
        st([(51, 47.5), (55.5, 41)], 0.7, ink(col))
    else:
        cel(d, Pl([(35, 45), (45, 45), (49.5, 65.5), (31.5, 66.5)]), dark, sh=None, lw=1.0)       # his cloak
        blob(d, [Lm([(37.4, 56), (35.4, 63), (34.8, 69.5)], [2.9, 2.6, 2.4]),
                 Lm([(42.6, 56), (44.6, 63), (45.2, 69.5)], [2.9, 2.6, 2.4]),
                 Pl([(35.2, 44), (44.8, 44), (45.6, 60.5), (34.4, 60.5)]),
                 Lm([(35.6, 45.5), (31, 41.5), (30, 35.5)], [2.5, 2.3, 2.1]), Lm([(44.4, 45.5), (47.6, 49)], [2.5, 2.3]),
                 E(40, 38.6, 4.7, 5.1), Pl([(36, 36.4), (37, 31.5), (41, 30.4), (45, 32.6), (44.4, 37)])],
             col, sh=(1.8, 0.6), lw=lw)
        st([(34.6, 55), (45.4, 55)], 0.9, ink(col))
        st([(36.2, 37.4), (43.8, 37.4)], 1.0, ink(col))                                           # his helm's brow
        st([(40, 37.4), (40, 41.5)], 0.8, ink(col))
        sword = lit(col, 0.9)
        cel(d, Poly(xform([(0, -1.2), (12.4, -0.9), (14.8, 0), (12.4, 0.9), (0, 1.2)], 29.8, 34.5 + dy, -98)), sword, sh=None,
            lw=0.8)
        cel(d, Poly(xform([(-0.9, -3.6), (0.9, -3.6), (0.9, 3.6), (-0.9, 3.6)], 29.8, 34.5 + dy, -98)), sword, sh=None, lw=0.8)
        cel(d, E(48, 52, 6.4, 7.4), lit(col, 0.4), sh=(1.6, 1.0), lw=1.1)                        # his shield
        cel(d, E(48, 52, 2.2, 2.5), lit(col, 1.0), sh=None, lw=0.8)


def _stall(d, f, r):
    """A market stall, set along the cell as a block's left face is so a row of them is a row of shops: a counter of
    boards with volume and its goods on it, a cloth at its back, an awning in stripes of one of four colours coming down
    toward the street on four posts, the whole inked round heavier; a chalkboard stood before it says what things cost."""
    lay = d.sub()
    _stall_parts(lay, f, r, d)
    # a little chalkboard on its legs before the counter
    x, y = 24.0, 99.0
    stroke(lay, [(x - 3.0, y), (x - 1.6, y - 11.0)], 0.8, (120, 84, 56))
    stroke(lay, [(x + 3.4, y + 0.4), (x + 1.8, y - 11.0)], 0.8, (120, 84, 56))
    cel(lay, Poly([(x - 4.4, y - 12.6), (x + 4.4, y - 12.6), (x + 4.0, y - 4.0), (x - 4.0, y - 4.0)]), (54, 62, 60), sh=None,
        line_color=(150, 104, 66), lw=0.7)
    for k in range(2):
        stroke(lay, [(x - 2.6, y - 10.4 + k * 3.0), (x + (1.4 if (k + f) % 2 else 2.4), y - 10.6 + k * 3.0)], 0.45,
               (236, 236, 226))
    Ell(x + 2.2, y - 6.4 + (f % 2), 0.7, 0.7).draw(lay, fill=(250, 214, 96))
    _done(d, lay, ink((150, 104, 66)), 1.05, rim=1.6)


def _crate(d, u0, u1, v0, v1, z0, z1, col):
    """A crate: a frame of boards on each face, a brace across it."""
    Tp, L, R = _iso_box(d, u0, u1, v0, v1, z0, z1, col)
    for fn, tone in ((L, 0.2), (R, 1.3)):
        c = shade(col, tone)
        panel = Poly([fn(0.17, 0.17), fn(0.83, 0.17), fn(0.83, 0.83), fn(0.17, 0.83)])
        panel.draw(d, fill=shade(c, 1.0))
        Poly([fn(0.17, 0.17), fn(0.34, 0.17), fn(0.83, 0.83), fn(0.66, 0.83)]).draw(d, fill=c)
        panel.draw(d, fill=None, outline=shade(c, 2.2), width=0.5)
    for t in (0.34, 0.67):
        stroke(d, [Tp(0.06, t), Tp(0.94, t)], 0.6, shade(col, 0.8))


def _barrel(d, x, y, rx, hh, col):
    """A barrel standing on (x, y): staves swelling between two iron hoops, its head seen from above."""
    ry = rx * 0.42
    n = 8

    def half(sgn, i):
        return (x + sgn * rx * (0.84 + 0.16 * math.sin(math.pi * i / n)), y - hh + hh * i / float(n))
    body = Poly([half(-1, i) for i in range(n + 1)] + arc_pts(x, y, rx * 0.84, ry * 0.84, 180, 0, 10)[1:-1] +
                [half(1, i) for i in range(n, -1, -1)] + arc_pts(x, y - hh, rx * 0.84, ry * 0.84, 0, -180, 10)[1:-1])
    cel(d, body, col, sh=(rx * 0.36, 0.0), lw=1.2)
    for k in (-0.52, -0.08, 0.38):
        stroke(d, [(x + k * rx * 0.84, y - hh + ry), (x + k * rx * 1.0, y - hh * 0.5), (x + k * rx * 0.84, y + ry * 0.6)], 0.5,
               shade(col, 1.5))
    hoop = (104, 108, 132)
    for t in (0.26, 0.76):
        rr = rx * (0.84 + 0.16 * math.sin(math.pi * t))
        stroke(d, arc_pts(x, y - hh + hh * t, rr - 0.3, ry * 0.9, 176, 4, 10), 1.6, hoop)
        stroke(d, arc_pts(x, y - hh + hh * t - 0.5, rr - 0.3, ry * 0.9, 170, 110, 5), 0.6, lit(hoop, 1.0))
    cel(d, Ell(x, y - hh, rx * 0.84, ry * 0.84), lit(col, 0.5), sh=None, lw=1.0)
    Ell(x, y - hh + 0.3, rx * 0.6, ry * 0.58).draw(d, fill=shade(col, 0.25))


def _sack(d, x, y, w, hh, col, lean=0.0):
    """A full sack standing on (x, y), tied at its neck."""
    blob(d, [Ell(x, y - hh * 0.42, w * 0.54, hh * 0.44), RRect(x - w * 0.46, y - hh * 0.4, x + w * 0.46, y, 2.4),
             Poly([(x - w * 0.16 + lean, y - hh * 0.78), (x + w * 0.16 + lean, y - hh * 0.78), (x + w * 0.3 + lean * 1.4, y - hh),
                   (x - w * 0.3 + lean * 1.4, y - hh)])],
         col, sh=(w * 0.16, 0.8), lw=1.1 * PROP_INK)
    stroke(d, [(x - w * 0.18 + lean, y - hh * 0.8), (x + w * 0.18 + lean, y - hh * 0.8)], 1.2, shade(col, 2.6))
    stroke(d, [(x - w * 0.2, y - hh * 0.36), (x - w * 0.06, y - hh * 0.28)], 0.6, shade(col, 1.6))


def _wheel(d, u, v, z, rad, col):
    """A cart's wheel standing in the plane a block's left face lies in, its hub at (u, v, z)."""
    def at(k, ang):
        a = math.radians(ang)
        return iso(u + k * rad / 44.7 * math.cos(a), v, z + k * rad * math.sin(a))
    cel(d, Poly([at(1.0, a) for a in range(0, 360, 15)]), col, sh=None, lw=1.1)
    Poly([at(0.72, a) for a in range(0, 360, 15)]).draw(d, fill=shade(col, 2.6))
    for a in (0, 45, 90, 135):
        stroke(d, [at(0.74, a), at(0.74, a + 180)], 1.1, col)
    Poly([at(0.2, a) for a in range(0, 360, 30)]).draw(d, fill=lit(col, 0.6))


def _crate2(d, u0, u1, v0, v1, z0, z1, col):
    """A crate with volume: its top lit, its faces boarded, a brace across each, a nail at each board's end."""
    Tp, L, R = _vbox(d, u0, u1, v0, v1, z0, z1, col)
    for fn, tone in ((L, shade(col, 0.1)), (R, shade(col, 1.5))):
        Poly([fn(0.0, 0.0), fn(1.0, 0.0), fn(1.0, 0.16), fn(0.0, 0.16)]).draw(d, fill=lit(tone, 0.25))
        Poly([fn(0.0, 0.84), fn(1.0, 0.84), fn(1.0, 1.0), fn(0.0, 1.0)]).draw(d, fill=shade(tone, 0.3))
        Poly([fn(0.06, 0.16), fn(0.24, 0.16), fn(0.94, 0.84), fn(0.76, 0.84)]).draw(d, fill=lit(tone, 0.2))
        for t in (0.38, 0.62):
            stroke(d, [fn(0.04, t), fn(0.96, t)], 0.5, shade(tone, 1.4))
        for (s, t) in ((0.08, 0.08), (0.92, 0.08), (0.08, 0.92), (0.92, 0.92)):
            _nail(d, *fn(s, t), 0.6)
    for t in (0.34, 0.67):
        stroke(d, [Tp(0.04, t), Tp(0.96, t)], 0.55, shade(col, 0.6))
    _grain(d, Tp(0.1, 0.18), Tp(0.9, 0.18), shade(col, 0.4), 0.3, 0.35, 5)


def _crates(d, f, r):
    """What is stacked in a yard: two barrels with a cat curled asleep on the big one; crates on one another, boarded
    and nailed; sacks, one open on its apples; a handcart with its load. The wood with grain and nails, the hoops' iron
    with a glint, the whole inked round heavier."""
    wood = (190, 136, 82)
    lay = d.sub()
    if f == 0:
        shadow(d, 41, 96, 25, 9)
        _barrel(lay, 33, 92, 13.5, 30, (180, 122, 72))
        _barrel(lay, 53.5, 97.5, 10.5, 22, (198, 144, 88))
        # a cat curled up asleep on the big barrel's head
        cat = (236, 150, 74)
        blob(lay, [Ell(34.0, 59.6, 9.4, 4.4), Ell(27.6, 57.6, 5.0, 4.2), Poly([(23.8, 55.2), (24.2, 50.8), (27.4, 53.8)]),
                   Poly([(28.6, 53.4), (31.2, 50.6), (32.0, 54.8)]), Limb([(42.4, 59.0), (44.6, 64.0), (44.0, 70.0)], [1.6, 1.5, 1.3])],
             cat, sh=(1.2, 1.0), tone=shade(cat, 0.8), lw=0.5)
        for x in (33.0, 36.4, 39.6):
            stroke(lay, [(x, 54.6), (x + 0.9, 58.4)], 0.7, shade(cat, 1.2))
        for (x, y) in ((25.0, 51.2), (29.6, 50.8)):
            Ell(x + 0.6, y + 1.2, 0.8, 1.0).draw(lay, fill=(240, 150, 150))
        stroke(lay, [(24.8, 56.4), (26.6, 57.0)], 0.5, (70, 40, 30))
        stroke(lay, [(28.4, 56.8), (30.2, 56.6)], 0.5, (70, 40, 30))
        Ell(27.4, 58.8, 0.8, 0.55).draw(lay, fill=(240, 130, 140))
        Ell(33.0, 61.4, 3.2, 1.2).draw(lay, fill=lit(cat, 0.6))
        for (x, y) in ((22.6, 79.0), (24.6, 72.0)):
            _glint(lay, x, y, 0.5)
    elif f == 1:
        shadow(d, 40, 96, 28, 9)
        _crate2(lay, 0.08, 0.56, 0.24, 0.72, 0, 26, wood)
        _crate2(lay, 0.14, 0.50, 0.30, 0.66, 26, 45, shade(wood, 0.4))
        _crate2(lay, 0.56, 0.92, 0.42, 0.78, 0, 21, lit(wood, 0.4))
        # a stencilled mark on the near one
        x, y = iso(0.74, 0.78, 10.5)
        stroke(lay, arc_pts(x, y, 2.6, 2.6, 0, 360, 12), 0.6, shade(wood, 1.8))
        stroke(lay, [(x - 1.6, y + 1.6), (x + 1.6, y - 1.6)], 0.6, shade(wood, 1.8))
    elif f == 2:
        shadow(d, 40, 96, 26, 9)
        burlap = (218, 190, 136)
        _sack(lay, 30, 93, 21, 27, burlap, lean=-1.0)
        _sack(lay, 51, 94, 20, 25, shade(burlap, 0.3), lean=1.5)
        _sack(lay, 40, 100, 22, 24, lit(burlap, 0.3))
        for (x, y) in ((36.5, 77.8), (40.5, 76.6), (44, 78)):
            cel(lay, Ell(x, y, 2.7, 2.6), (226, 60, 60), sh=(0.7, 0.7), hi=(0.4, 0.4), hi_tone=(255, 140, 140), lw=0.6)
            stroke(lay, [(x, y - 2.4), (x + 0.4, y - 3.6)], 0.4, (90, 60, 40))
        cel(lay, Ell(23.4, 99.0, 2.6, 2.5), (226, 60, 60), sh=(0.7, 0.7), lw=0.6)
        for (x, y) in ((24.6, 70.0), (26.2, 86.0)):
            stroke(lay, [(x, y), (x + 2.0, y + 1.0)], 0.45, shade(burlap, 1.4))
    else:
        shadow(d, 42, 97, 28, 9)
        dark = shade(wood, 0.9)
        cel(lay, Limb([iso(0.24, 0.44, 24), iso(0.0, 0.44, 13)], 1.2), dark, sh=None, lw=0.9)
        Tp, L, R = _vbox(lay, 0.22, 0.9, 0.38, 0.72, 13, 28, wood)
        for s in (0.25, 0.5, 0.75):
            stroke(lay, [L(s, 0.12), L(s, 0.9)], 0.6, shade(wood, 1.6))
        for s in (0.12, 0.62):
            _grain(lay, L(s, 0.5), L(s + 0.1, 0.5), shade(wood, 0.8), 0.2, 0.35, 3)
        x, y = Tp(0.3, 0.5)
        _sack(lay, x, y + 3, 15, 17, (218, 190, 136), lean=-0.8)
        for (s, t, col, k) in ((0.62, 0.36, (244, 146, 52), 1.0), (0.84, 0.5, (244, 146, 52), 0.85),
                               (0.66, 0.74, (132, 204, 104), 0.8)):
            x, y = Tp(s, t)
            cel(lay, Ell(x, y - 3.2 * k, 5.0 * k, 4.2 * k), col, sh=(1.2, 0.9), hi=(0.8, 0.8), hi_tone=lit(col, 0.6), lw=0.9)
        Poly([L(0, 0), L(1, 0), L(1, 0.22), L(0, 0.22)]).draw(lay, fill=shade(wood, 0.2))
        stroke(lay, [L(0, 0), L(1, 0)], 0.9, ink(wood))
        _wheel(lay, 0.58, 0.76, 11, 11.0, dark)
        cel(lay, Limb([iso(0.24, 0.72, 24), iso(0.0, 0.72, 13)], 1.2), dark, sh=None, lw=0.9)
        _post(lay, 0.27, 0.72, 0, 14, dark, w=1.1)
    _done(d, lay, ink(shade(wood, 0.9)), 1.15)


STATUE_STONE = (204, 208, 216)
BRONZE = (104, 172, 150)


def _plinth(d, col):
    """What a statue stands on: a foot, a die and a cap, each a box corner on with volume, the die's edges chipped and a
    bronze plaque on its lit face."""
    _vbox(d, 0.25, 0.75, 0.25, 0.75, 0, 4, shade(col, 0.4))
    Tp, L, R = _vbox(d, 0.31, 0.69, 0.31, 0.69, 4, 15, col)
    Poly([L(0.25, 0.25), L(0.75, 0.25), L(0.75, 0.75), L(0.25, 0.75)]).draw(d, fill=(176, 132, 70))
    stroke(d, [L(0.3, 0.45), L(0.7, 0.45)], 0.5, (110, 78, 40))
    stroke(d, [L(0.3, 0.6), L(0.6, 0.6)], 0.5, (110, 78, 40))
    stroke(d, [L(0.25, 0.25), L(0.75, 0.25)], 0.5, (226, 190, 120))
    _chip(d, *R(0.75, 0.3), 0.9, shade(col, 1.5), -1)
    _vbox(d, 0.27, 0.73, 0.27, 0.73, 15, 19, lit(col, 0.2))


def _statue(d, f, r):
    """A statue on its plinth: a knight leaning on his sword, a mage with his staff (a pigeon on his hat's brim), a
    griffin sitting, a hero with sword raised and shield (flowers left at his feet). Two in carved stone, two in bronze
    gone green, each one mass with one outline, as a statue is one piece, and the whole inked round heavier; the bronze
    ones streaked with green where the rain runs, the stone lit along its edges. Not the Acropolis's Colossus, who is
    marble cracked with gold and walks: these stand on their plinths."""
    lay = d.sub()
    _statue_parts(lay, f, r, d)
    col = (STATUE_STONE, BRONZE, STATUE_STONE, BRONZE)[f]
    if f in (1, 3):     # verdigris run down the bronze from the folds, and a shine on it
        for (x, y0, y1) in (((37.0, 52, 62), (43.0, 50, 58), (34.6, 62, 70)), (), (),
                            ((38.0, 50, 60), (42.6, 52, 62), (36.0, 63, 72)))[f]:
            stroke(lay, [(x, y0), (x + 0.3, y1)], 0.7, lit(col, 0.9))
        stroke(lay, [(36.4, 48.0), (35.8, 58.0)], 0.8, lit(col, 1.3))
    if f == 1:          # a pigeon on his hat's brim
        x, y = 47.2, 40.6
        pg = (150, 150, 170)
        blob(lay, [Ell(x, y - 2.6, 3.0, 2.2), Ell(x - 2.4, y - 4.4, 1.7, 1.6), Poly([(x + 2.0, y - 3.0), (x + 5.2, y - 1.4),
                                                                                         (x + 2.2, y - 1.2)])],
             pg, sh=(0.5, 0.5), lw=0.5)
        Ell(x - 0.4, y - 3.0, 1.6, 0.9).draw(lay, fill=(120, 170, 150))
        Poly([(x - 3.8, y - 4.6), (x - 5.4, y - 4.1), (x - 3.8, y - 3.6)]).draw(lay, fill=(236, 170, 90))
        Ell(x - 2.7, y - 4.8, 0.4, 0.4).draw(lay, fill=(30, 30, 40))
    elif f == 3:        # flowers left at his feet
        for (bx, by, c) in ((30.0, 99.0, (230, 70, 80)), (32.6, 100.4, (250, 214, 96)), (28.0, 100.6, (248, 246, 236))):
            stroke(lay, [(bx, by + 1.5), (bx + 2.0, by + 4.0)], 0.5, (70, 128, 64))
            bloom(lay, bx, by, c, 0.9)
    _done(d, lay, ink(shade(col, 1.4)), 1.1, rim=1.6)
    if f == 0:
        _glint(d, 40.6, 63.0, 0.8)
    elif f == 3:
        _glint(d, 31.0, 38.0, 0.8)


def _banner(d, f, r):
    """A banner hung from a yard on its pole: red and gold, blue and silver, green and gold, purple and white, each cut
    its own way at the foot and charged with its own device. The cloth drapes: it hangs in folds, each lit down its left
    and in shade down its right, a band of shadow under the yard, a gold fringe along its foot; the pole is turned wood
    on a stone foot, a gilt finial and the yard's knobs catching the light."""
    field, charge = (((206, 52, 66), (246, 202, 90)), ((58, 106, 208), (228, 234, 246)),
                     ((60, 152, 94), (246, 202, 90)), ((134, 78, 194), (248, 246, 252)))[f]
    wood = (150, 104, 66)
    shadow(d, 40, 95.5, 12, 5)
    lay = d.sub()
    _vbox(lay, 0.40, 0.60, 0.40, 0.60, 0, 4.5, (164, 166, 182))
    pole = Poly([(38.6, 90.5), (39.0, 14.0), (41.0, 14.0), (41.4, 90.5)])
    pole.draw(lay, fill=wood)
    _cyl_bands(lay, pole, 40, 1.5, wood, tones=(lit(wood, 0.6), shade(wood, 0.6), shade(wood, 1.1)))
    cel(lay, Poly([(40, 5.5), (42.8, 11), (40, 15.5), (37.2, 11)]), GOLD, sh=(1.0, 0.0), tone=shade(GOLD, 0.9), line=False)
    cel(lay, RRect(25.6, 16.8, 54.4, 19.8, 1.2), wood, sh=(0.0, 1.0), tone=shade(wood, 0.9), hi=(0.0, 0.5),
        hi_tone=lit(wood, 0.6), line=False)
    for x in (26.4, 53.6):
        cel(lay, Ell(x, 18.3, 2.0, 2.0), GOLD, sh=(0.6, 0.6), tone=shade(GOLD, 0.9), line=False)
    foot = ([(28.5, 65), (40, 56), (51.5, 65)], [(28.5, 54), (40, 67), (51.5, 54)],
            [(28.5, 63.5), (32.3, 58), (36.2, 63.5), (40, 58), (43.8, 63.5), (47.7, 58), (51.5, 63.5)],
            [(28.5, 58)] + arc_pts(40, 58, 11.5, 8.5, 180, 0, 10)[1:-1] + [(51.5, 58)])[f]
    cloth = Poly([(28.5, 19.6), (51.5, 19.6)] + list(reversed(foot)))
    cloth.draw(lay, fill=field)
    folds = (28.5, 34.25, 40.0, 45.75, 51.5)

    def drape(layer):
        for i in range(4):
            a, b = folds[i], folds[i + 1]
            Poly([(a, 18), (a + (b - a) * 0.32, 18), (a + (b - a) * 0.26, 80), (a, 80)]).draw(layer, fill=lit(field, 0.35))
            Poly([(a + (b - a) * 0.7, 18), (b, 18), (b, 80), (a + (b - a) * 0.76, 80)]).draw(layer, fill=shade(field, 0.55))
        Poly([(28, 19), (52, 19), (52, 22.4), (28, 22.4)]).draw(layer, fill=shade(field, 1.0))
        Poly([(46.0, 18), (52.0, 18), (52.0, 80), (47.0, 80)]).draw(layer, fill=shade(field, 0.95))
        if f == 0:
            Poly([(28, 46.5), (52, 46.5), (52, 49.5), (28, 49.5)]).draw(layer, fill=charge)
        elif f == 1:
            Poly([(28.5, 46), (40, 36), (51.5, 46), (51.5, 51), (40, 41), (28.5, 51)]).draw(layer, fill=charge)
        elif f == 2:
            Poly([(38.2, 28.5), (41.8, 28.5), (41.8, 34.5), (47, 34.5), (47, 38), (41.8, 38), (41.8, 50), (38.2, 50), (38.2, 38), (33, 38),
                  (33, 34.5), (38.2, 34.5)]).draw(layer, fill=charge)
            stroke(layer, [(38.6, 29.0), (38.6, 49.4)], 0.5, lit(charge, 0.6))
        Poly([(28, 23.0), (52, 23.0), (52, 25.4), (28, 25.4)]).draw(layer, fill=charge)
    clipped(lay, cloth, drape)
    if f == 0:
        star(lay, 40, 35.5, 6.8, charge, points=8, inner=0.52)
        Ell(40, 35.5, 2.7, 2.7).draw(lay, fill=charge)
        Ell(39.2, 34.8, 1.0, 1.0).draw(lay, fill=lit(charge, 1.0))
    elif f == 1:
        star(lay, 40, 31.5, 4.6, charge, points=5)
    elif f == 3:
        Ell(39, 38.5, 7.2, 7.2).draw(lay, fill=charge)
        Ell(42.2, 37, 6.0, 6.0).draw(lay, fill=field)
        star(lay, 44.8, 46.5, 2.9, charge, points=4, inner=0.4)
    # a gold fringe along its foot
    fringe = (246, 200, 90)
    for k in range(len(foot) - 1):
        (x0, y0), (x1, y1) = foot[k], foot[k + 1]
        n = max(2, int(abs(x1 - x0) / 2.0))
        for i in range(n + 1):
            t = i / float(n)
            x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
            stroke(lay, [(x, y - 0.4), (x, y + 2.6)], 0.8, fringe if i % 2 else shade(fringe, 0.5))
    _done(d, lay, ink(shade((150, 104, 66), 1.2)), 1.1)
    _glint(d, 38.8, 9.6, 0.7)


def _lamp(d, f, r):
    """A street lamp: an iron post on its foot, its shaft lit down its left, a ring half way, and a lantern of lit panes
    under an iron cap, its warmth on the cap and the post. One has a basket of flowers hung on it, one a pennon, one ivy
    up its post: a street of them isn't one lamp stamped along it, and none is anything but a lamp."""
    iron = IRON
    shadow(d, 40, 95.5, 12, 5)
    lay = d.sub()
    acc = d.sub()     # what is of another stuff (ivy), inked in its own colour over the ring
    _vbox(lay, 0.40, 0.60, 0.40, 0.60, 0, 4.5, shade(iron, 0.2), tones=(0.0, 0.8))
    _vcyl(lay, 40, 87.6, 3.8, 3.4, iron, ry=1.6, tones=(lit(iron, 1.0), shade(iron, 0.4), shade(iron, 0.9)))
    post = Poly([(38.2, 85.0), (38.8, 45.0), (41.2, 45.0), (41.8, 85.0)])
    post.draw(lay, fill=iron)
    _cyl_bands(lay, post, 40, 1.9, iron, tones=(lit(iron, 1.2), shade(iron, 0.3), shade(iron, 0.8)))
    _vcyl(lay, 40, 70.6, 2.9, 2.6, iron, ry=1.1, tones=(lit(iron, 1.2), shade(iron, 0.3), shade(iron, 0.8)))
    if f == 1:      # a basket of flowers on an arm
        stroke(lay, [(41, 56.6), (51.5, 56.6)], 1.3, iron)
        stroke(lay, arc_pts(44.0, 58.6, 2.0, 2.0, 180, 450, 8), 0.6, iron)
        stroke(lay, [(51, 57), (51, 61.5)], 0.7, iron)
        cel(lay, Poly([(46.4, 62), (55.6, 62), (53.6, 67.4), (48.4, 67.4)]), (176, 122, 78), sh=(1.4, 0.0), line=False)
        for k in range(3):
            stroke(lay, [(47.0 + k * 3.0, 62.4), (48.6 + k * 2.6, 67.0)], 0.4, shade((176, 122, 78), 1.2))
        blob(lay, [Ell(48.4, 61, 2.6, 2.2), Ell(51.2, 60, 2.8, 2.4), Ell(54, 61.2, 2.4, 2.0)], (100, 184, 92), sh=(0.8, 0.8),
             lw=0.4)
        for (x, y, c) in ((48, 59.8, FLOWER_PINK), (51.4, 58.6, (255, 100, 100)), (54.2, 60.4, FLOWER_YELLOW)):
            bloom(lay, x, y, c, 0.75)
    elif f == 2:    # a pennon
        cel(lay, Poly([(41.4, 51.6), (49.0, 52.6), (53.6, 55.0), (48.6, 56.4), (41.4, 58.8)]), (214, 60, 72), sh=(0.0, 1.0),
            tone=shade((214, 60, 72), 1.0), line=False)
        stroke(lay, [(42.4, 54.6), (49.4, 54.6)], 0.6, (246, 202, 90))
    elif f == 3:    # ivy
        _ivy(acc, [(38.6, 88), (41.6, 80), (38.4, 72), (41.4, 64)],
             ((41.4, 82, -20), (38.6, 76, 200), (41.4, 70, -20), (38.6, 65, 200), (41.6, 88, 10)), (92, 170, 92))
    _lamp_head(lay, 40, 44.6, 14.0, 16.0, iron)
    _done(d, lay, ink(shade(iron, 0.2)), 1.1)
    d.merge(acc)
    _warmth(d, 39, 37, 15, (255, 206, 120), 0.55)


HAY = (234, 200, 98)


def _straws(d, pts, col, k=1.0):
    """Loose straws: short strokes hanging the way hay lies."""
    for (x, y, lean) in pts:
        stroke(d, [(x, y), (x + lean * k, y + 4.2 * k)], 0.7, col)


def _haystack(d, f, r):
    """What stands in a farm's field: a haystack with a fork left in it, bales tied with twine, sheaves of wheat stood
    together, a scarecrow (as lifeless as the fields' own: dot eyes, no embers, no crow). The straw lit where the sun
    is on it, the whole inked round heavier."""
    lay = d.sub()
    _haystack_parts(lay, f, r, d)
    if f == 0:
        _glint(lay, 63.6, 37.4, 0.6)
    _done(d, lay, ink(shade(HAY, 1.2)), 1.05, rim=1.6)


CANVAS = (240, 228, 200)


def _tent(d, f, r):
    """A camp's tent: a ridge tent of plain canvas with its flap tied back, or a round pavilion striped in its lord's
    colour, each in two colours of trim; guy ropes run out to pegs in the ground, the whole inked round heavier. A lantern
    hangs lit by one's door, one is patched, a shield leans at one's door."""
    trim = ((214, 70, 70), (64, 124, 214), (80, 164, 96), (236, 172, 56))[f]
    lay = d.sub()
    rope = (200, 186, 150)
    if f in (0, 2):
        ft, fl, br = iso(0.5, 0.86, 41.0), iso(0.06, 0.86, 0), iso(0.94, 0.14, 0)
        stroke(lay, [ft, (8.0, 96.0)], 0.45, rope)
        stroke(lay, [iso(0.5, 0.14, 41.0), (72.0, 82.0)], 0.45, rope)
    _tent_parts(lay, f, r, d)
    if f in (1, 3):
        for (a, b) in (((14.0, 80.0), (9.0, 94.0)), ((66.0, 80.0), (71.0, 94.0))):
            stroke(lay, [a, b], 0.45, rope)
    for (x, y) in (((8.0, 96.0), (72.0, 82.0)), ((9.0, 94.0), (71.0, 94.0)), ((8.0, 96.0), (72.0, 82.0)),
                   ((9.0, 94.0), (71.0, 94.0)))[f]:
        cel(lay, Poly([(x - 0.8, y - 2.4), (x + 0.8, y - 2.4), (x + 0.3, y + 1.0), (x - 0.3, y + 1.0)]), (150, 104, 66), sh=None,
            line=False)
    if f == 0:      # a lantern hung lit by the door
        x, y = iso(0.2, 0.86, 18.0)
        stroke(lay, [(x, y - 6.0), (x, y - 3.4)], 0.4, (70, 66, 86))
        _lamp_head(lay, x, y + 3.4, 5.0, 6.0, (70, 66, 86), roof=False)
    elif f == 3:    # a shield leaning at the door
        x, y = 31.0, 93.0
        cel(lay, Poly([(x - 4.0, y - 9.0), (x + 4.0, y - 9.4), (x + 4.0, y - 3.0), (x, y + 1.6), (x - 4.0, y - 2.6)]), trim,
            sh=(1.0, 0.0), regions=[(Poly([(x - 1.0, y - 9.6), (x + 1.0, y - 9.6), (x + 1.0, y + 2), (x - 1.0, y + 2)]), GOLD)],
            line_color=shade(trim, 1.6), lw=0.6)
    _done(d, lay, ink(shade(CANVAS, 1.6)), 1.05, rim=1.6)
    if f == 0:
        x, y = iso(0.2, 0.86, 18.0)
        _warmth(d, x, y + 0.6, 7.0, (255, 200, 110), 0.55)


COLUMN_MARBLE = (238, 234, 226)


def _column(d, f, r):
    """A marble column standing whole (a broken one is the ruins'): a square plinth corner on, a round torus, a fluted
    shaft lit down its left and in shade down its right, a capital's bell under its abacus and its scrolls. Bare, ivy up
    it, a brazier of bronze burning on it (its light on the capital), cracked, a corner of its abacus gone and moss at
    its foot."""
    marble = COLUMN_MARBLE
    MB = (0.05, MARBLE_TONES[1])
    line = ink(shade(marble, 1.2))
    shadow(d, 40, 95, 16, 6)
    lay = d.sub()
    acc = d.sub()     # what is of another stuff (ivy), inked in its own colour over the ring
    _vbox(lay, 0.355, 0.645, 0.355, 0.645, 0, 5.0, shade(marble, 0.25), tones=MB)
    _vcyl(lay, 40, 88.6, 9.8, 3.4, marble, tones=MARBLE_TONES)
    _fluted(lay, 40, 85.8, 7.0, 40.0, marble, tones=MARBLE_TONES)
    # the bell of the capital, flaring to the abacus
    bell = Poly([(33.0, 40.6), (31.0, 36.6)] + arc_pts(40, 36.6, 9.0, 3.4, 180, 360, 14)[1:-1] + [(49.0, 36.6), (47.0, 40.6)] +
                arc_pts(40, 40.6, 7.0, 2.8, 0, 180, 12)[1:-1])
    cel(lay, bell, marble, sh=(2.4, 0.0), tone=MARBLE_TONES[1], hi=(0.7, 0.0), hi_tone=MARBLE_TONES[0], line=False)
    stroke(lay, arc_pts(40, 40.4, 7.0, 2.8, 15, 165, 10), 0.7, shade(marble, 0.9))
    if f == 3:
        Tp, L, R = _vbox(lay, 0.38, 0.62, 0.38, 0.62, 56.0, 61.0, lit(marble, 0.1), tones=MB)
        Poly([iso(0.38, 0.38, 61.2), iso(0.5, 0.38, 61.2), iso(0.38, 0.52, 55.6)]).draw(lay, fill=shade(marble, 1.1))
        _chip(lay, *L(0.55, 0.2), 1.1, marble)
    else:
        _vbox(lay, 0.38, 0.62, 0.38, 0.62, 56.0, 61.0, lit(marble, 0.1), tones=MB)
    for (vx, vy, fl) in ((31.2, 36.0, 1), (48.8, 36.0, -1)):
        cel(lay, Ell(vx, vy, 3.4, 3.4), marble, sh=(1.0 * fl, 0.9), tone=shade(marble, 1.4), line_color=shade(marble, 2.4), lw=0.55)
        stroke(lay, [(vx + fl * math.cos(a * 0.55) * (2.5 - a * 0.13), vy + math.sin(a * 0.55) * (2.5 - a * 0.13)) for a in range(18)],
               0.6, shade(marble, 2.6))
    if f == 1:
        _ivy(acc, [(34.5, 87), (40.5, 80), (45.6, 70), (41, 60), (35.4, 52), (39.6, 43)],
             ((36.8, 84, 200), (43.0, 75, -20), (46.0, 67, 30), (40.2, 58, 200), (35.6, 50, 180), (39.4, 44.4, -30),
              (42.8, 80, 10), (37.8, 63, 190)))
    elif f == 2:
        bronze = (210, 150, 76)
        _vcyl(lay, 40, 30.2, 3.2, 2.2, shade(bronze, 0.5), cap=False)
        bowl = Poly(arc_pts(40, 22.6, 8.4, 3.0, 180, 0, 14) + [(44.8, 28.6), (35.2, 28.6)])
        bowl = Poly([(31.6, 22.6), (35.0, 28.4), (40, 29.6), (45.0, 28.4), (48.4, 22.6)])
        cel(lay, bowl, bronze, sh=(2.4, 0.0), hi=(0.6, 0.0), hi_tone=lit(bronze, 0.7), line=False)
        Ell(40, 22.6, 8.4, 2.8).draw(lay, fill=shade(bronze, 1.8))
        stroke(lay, arc_pts(40, 22.6, 8.4, 2.8, 200, 340, 10), 0.8, lit(bronze, 0.9))
        _glint(lay, 34.0, 25.6, 0.7)
    elif f == 3:
        _crack2(lay, [(36, 50), (38.4, 55), (36.8, 60), (39.2, 65)], marble, 0.6)
        _crack2(lay, [(44.2, 69), (42.4, 74), (43.8, 79)], marble, 0.55)
        _moss_on(lay, [Ell(30.0, 93.6, 4.6, 2.4), Ell(34.2, 90.6, 3.4, 2.0), Ell(50.2, 94.6, 3.8, 2.0)])
        _moss_on(lay, [Ell(36.4, 84.6, 1.6, 2.6)])
    _done(d, lay, line, 1.15)
    d.merge(acc)
    if f == 2:
        _blaze(d, 40, 23.4, 11.0, 12.5, sway=0.8)
        _warmth(d, 40, 22, 15, (255, 196, 110), 0.6, 0.8)
        _sparks(d, 40, 23.4, ((-4.6, 15.0, 0.9),))


WELL_STONE = (168, 180, 198)
WELL_WATER = (60, 132, 204)


def _drum(d, cx, top_y, rx, ry, hh, stone, water=WELL_WATER, rows=2):
    """A round wall of stone standing on the ground: its courses, its rim, the water in it."""
    body = Poly([(cx - rx, top_y)] + arc_pts(cx, top_y + hh, rx, ry, 180, 0, 16) + [(cx + rx, top_y)] +
                arc_pts(cx, top_y, rx, ry, 0, -180, 16)[1:-1])
    cel(d, body, stone, sh=(rx * 0.38, 0.0), lw=1.2)
    joint = shade(stone, 1.7)
    for k in range(1, rows):
        stroke(d, arc_pts(cx, top_y + hh * k / float(rows), rx - 0.7, ry, 172, 8, 12), 0.7, joint)
    for k in range(rows):
        for a in ((150, 112, 74, 36) if k % 2 == 0 else (131, 93, 55, 20, 166)):
            x = cx + (rx - 0.5) * math.cos(math.radians(a))
            y = top_y + ry * math.sin(math.radians(a))
            stroke(d, [(x, y + hh * k / float(rows) + 0.8), (x, y + hh * (k + 1) / float(rows) - 0.8)], 0.7, joint)
    cel(d, Ell(cx, top_y, rx, ry), lit(stone, 0.6), sh=None, lw=1.1)
    if water:
        cel(d, Ell(cx, top_y + 0.4, rx - 4.2, ry - 2.4), water, sh=None, line_color=ink(stone), lw=0.8)
        stroke(d, arc_pts(cx - 1.5, top_y + 1.2, rx - 9, ry - 4.6, 205, 300, 6), 0.8, lit(water, 1.4))


def _bucket(d, x, y, k=1.0):
    wood = (176, 124, 76)
    cel(d, Poly([(x - 4.2 * k, y - 7.5 * k), (x + 4.2 * k, y - 7.5 * k), (x + 3.3 * k, y), (x - 3.3 * k, y)]), wood,
        sh=(1.2 * k, 0.0), lw=1.0)
    stroke(d, [(x - 3.7 * k, y - 3.4 * k), (x + 3.7 * k, y - 3.4 * k)], 1.1 * k, (104, 108, 132))
    Ell(x, y - 7.5 * k, 4.2 * k, 1.5 * k).draw(d, fill=shade(wood, 1.6))


def _well(d, f, r):
    """Water in a square: a well under its little tiled roof, its bucket on the rope; a fountain of two bowls; a trough
    with a pump at its end; a well with a windlass and a crank. Its stone with a shine on the water and moss at its foot,
    the whole inked round heavier."""
    lay = d.sub()
    _well_parts(lay, f, r, d)
    if f in (0, 3):
        _moss_on(lay, [Ell(26.0, 91.0, 4.6, 2.2), Ell(30.0, 92.4, 3.0, 1.6)])
        _glint(lay, 31.6, 75.6, 0.8)
    elif f == 1:
        _glint(lay, 35.0, 81.0, 0.8)
        Ell(45.0, 83.4, 1.1, 0.6).draw(lay, fill=(250, 210, 90))
    else:
        _moss_on(lay, [Ell(*iso(0.2, 0.7, 0.5), 4.0, 1.8)])
        _glint(lay, *iso(0.4, 0.5, 14), 0.8)
    _done(d, lay, ink(shade(WELL_STONE, 1.2)), 1.05, rim=1.6)


# ---------------------------------------------------------------------------
# The wilds (tiles 74-93, and marsh, moss and gravel: 23, 27 and 33)
#
# Detail grounds: a ground with a little something on it, as the flowers are grass in flower.
# Each shares its plain ground's layer (GroundEdges), so it is that ground's flat colour to its
# edge and the two lie side by side with nothing drawn between them: a map lays one in swathes
# over the plain ground, and what is seen is one ground with more on it here than there.
#
# What a swathe of them taught:
# - Every variant has the same few things, each somewhere else on it (spots). A thing one variant
#   alone had would stand every fourth cell along a row.
# - They lie anywhere on the diamond short of its edge, not round its middle: kept to the middle,
#   each cell's were a clump, and a swathe was a lattice of clumps with bare ground between.
# - Few, as big as a pebble or bigger, and near the ground's own tone. Five small leaves a cell
#   were confetti, pale cracks and snow on ice a flock of white birds (again), one bright bone a
#   cell a grid of white dots: what is seen from a screen away is whatever is brightest, once a cell.
# Then a farm's two fields, built in rows as a boardwalk is in boards, and things of each biome's
# own to stand in it.
# ---------------------------------------------------------------------------

LITTER = ((216, 178, 88), (200, 122, 76), (176, 134, 84))           # ochre, rust, brown
MOONLIT_LITTER = ((150, 142, 128), (160, 144, 118), (136, 126, 140))
DRY_GRASS = (204, 190, 146)
SNOW_BLUE = (208, 224, 249)
WHEAT = (238, 200, 96)
FURROW = (150, 104, 72)


def _twig(d, x, y, ang, ln, col):
    """A twig lying on the ground, one fork off it."""
    a = math.radians(ang)
    ux, uy = math.cos(a), math.sin(a) * 0.6
    p0 = (x - ux * ln / 2.0, y - uy * ln / 2.0)
    p1 = (x + ux * ln * 0.08, y + uy * ln * 0.08 - 0.7)
    p2 = (x + ux * ln / 2.0, y + uy * ln / 2.0)
    stroke(d, [p0, p1, p2], 1.1, col)
    b = math.radians(ang - 42)
    stroke(d, [p1, (p1[0] + math.cos(b) * ln * 0.34, p1[1] + math.sin(b) * 0.6 * ln * 0.34)], 0.9, col)


def _tall_grass(d, f, r):
    """Grass grown long: the meadow's own green to its edge, a lay of it a shade lusher, and clumps of longer blades,
    the ones behind darker, each with its shadow, four or five a cell."""
    ground_fill(d, GRASS)
    _lays(d, r, GRASS, 0, 1, deep_k=0.34)
    for i, (x, y) in enumerate(spots(r, (3, 4, 3, 4)[f], 6.0, 12.0, 1.8, gap=16.0, lim=0.9)):
        _clump(d, x, y, GRASS, r.uniform(0.9, 1.1), r.uniform(-1.2, 1.2), (1, -1)[i % 2], tall=1.45,
               back_k=0.95, front_k=0.55)


def _leaf_litter(d, f, r):
    """A wood's floor: grass with fallen leaves on it, ochre, rust and brown, each lying with its fold and its
    shadow, a twig and a clump of grass, and a lay of it a shade deeper under the trees."""
    ground_fill(d, GRASS)
    _lays(d, r, GRASS, 0, 1, deep_k=0.3)
    taken = []
    for i, (x, y) in enumerate(spots(r, 3, 5.4, 3.2, 3.4, gap=15.0, lim=0.86, taken=taken)):
        _leaf_lying(d, x, y, r.uniform(0, 180), r.uniform(8.6, 10.0), mix(LITTER[(i + f) % 3], GRASS, 0.12), GRASS)
    for (x, y) in spots(r, 1, 5.6, 3.0, 2.4, gap=11.0, lim=0.84, taken=taken):
        a = r.uniform(-30, 30)
        _twig(d, x + 0.6, y + 0.8, a, 8.6, mix(GRASS, shade(GRASS, 1.0), 0.5))
        _twig(d, x, y, a, 8.6, (150, 112, 68))
    for (x, y) in spots(r, 1, 6.0, 8.6, 1.8, gap=10.0, lim=0.84, taken=taken):
        _clump(d, x, y, GRASS, r.uniform(0.8, 0.95))


def _snow_drift(d, f, r):
    """Snow the wind has been over (a detail of the snow): long drifts each with its lee in pale blue, and a few dry
    blades standing through it."""
    ground_fill(d, SNOW)
    taken = []
    for (x, y) in spots(r, 3, 10.0, 2.6, 2.4, gap=13.0, lim=0.84, taken=taken):
        _wind_ripple(d, x, y, r.uniform(16.0, 20.0), SNOW, r.uniform(1.0, 1.25), amp=1.6, crest_k=0.0, lee_k=0.9)
    for (x, y) in spots(r, 1, 4.6, 8.0, 1.4, gap=7.0, lim=0.88, taken=taken):
        _dry_sprig(d, x, y, mix(DRY_GRASS, SNOW, 0.15), SNOW, r.uniform(0.9, 1.1))


def _cracked_ice(d, f, r):
    """Ice that has cracked (a detail of the ice): cracks across it, each a fine blue line with a pale lip, and a
    dusting of snow blown onto it. Pale on pale, and little of it: brighter, a pond of it was a flock of white birds."""
    ground_fill(d, ICE)
    blue, pale = shade(ICE, 0.6), mix(ICE, (255, 255, 255), 0.6)
    taken = []
    for (x, y) in spots(r, 1, 10.5, 4.6, 4.6, gap=10.0, lim=0.84, taken=taken):
        _crackline(d, r, x, y, r.uniform(18.0, 21.0), blue, pale, 0.75, forks=2)
    for (x, y) in spots(r, 1, 5.5, 3.0, 3.0, gap=13.0, lim=0.86, taken=taken):
        _crackline(d, r, x, y, r.uniform(9.0, 10.5), blue, pale, 0.65, a=r.uniform(0.8, 2.2))
    for (x, y) in spots(r, 1, 8.5, 2.6, 3.2, gap=13.0, lim=0.86, taken=taken):
        _lay(d, x, y, 7.6, 2.6, mix(ICE, SNOW, 0.6), r)


def _scallop(d, x, y, col, k=1.0, tilt=0.0):
    """A scallop's shell lying in the sand: a fan, its ribs, uninked."""
    Poly(xform(arc_pts(0, 0, 3.4 * k, 2.6 * k, 180, 360, 10) + [(1.1 * k, 1.5 * k), (-1.1 * k, 1.5 * k)], x, y, tilt)).draw(d, fill=col)
    Poly(xform(arc_pts(0, 0, 3.4 * k, 2.6 * k, 290, 360, 5) + [(1.1 * k, 1.5 * k), (0.0, 1.5 * k)], x, y, tilt)).draw(
        d, fill=shade(col, 0.6))
    for a in (215, 250, 290, 325):
        stroke(d, xform([(0, 1.0 * k), (math.cos(math.radians(a)) * 2.9 * k, math.sin(math.radians(a)) * 2.2 * k)], x, y, tilt),
               0.45, shade(col, 1.3))


def _sea_star(d, x, y, col, k=1.0, rot=0.0):
    pts = []
    for i in range(10):
        a = math.radians(rot - 90 + i * 36)
        rr = (3.6 if i % 2 == 0 else 1.5) * k
        pts.append((x + math.cos(a) * rr, y + math.sin(a) * rr * 0.72))
    Poly(pts).draw(d, fill=col)
    Ell(x, y, 0.9 * k, 0.65 * k).draw(d, fill=lit(col, 0.8))


def _dry_sprig(d, x, y, col, ground, k=1.0):
    """A few dry blades standing out of the ground, one bent over: a contact shadow, the blades behind a shade
    darker than the ones in front."""
    Ell(x + 0.6 * k, y + 0.5 * k, 4.2 * k, 1.3 * k).draw(d, fill=mix(ground, shade(ground, 1.0), 0.45))
    for (blades, c) in ((((-0.9, -3.8, 4.6), (0.9, 3.4, 5.8)), shade(col, 0.5)), (((0.0, 0.8, 7.6), (-0.3, -1.6, 6.0)), col)):
        for (bx, dx, h) in blades:
            Limb([(x + bx * k, y), (x + (bx + dx * 0.35) * k, y - h * 0.6 * k), (x + (bx + dx) * k, y - h * k)],
                 [0.75 * k, 0.6 * k, 0.15], cap=False).draw(d, fill=c)


def _shells(d, f, r):
    """A beach the tide has left things on: the sand's own colour to its edge, a damp lay, a ripple, a scallop's shell
    and a starfish or a second shell, each drawn whole with its shadow, and smooth pebbles."""
    ground_fill(d, SAND)
    _lays(d, r, SAND, 0, 1, deep_k=0.32)
    pink, lilac, star_col = (248, 190, 178), (226, 204, 214), (246, 166, 128)
    taken = []
    for (x, y) in spots(r, 1, 9.0, 2.2, 2.0, gap=11.0, lim=0.84, taken=taken):
        _wind_ripple(d, x, y, r.uniform(14.0, 17.0), SAND, 1.0, crest_k=0.75, lee_k=0.32)
    for i, (x, y) in enumerate(spots(r, 2, 4.8, 3.6, 3.4, gap=17.0, lim=0.86, taken=taken)):
        sh = mix(SAND, shade(SAND, 1.0), 0.55)
        if i == 0:
            k = r.uniform(1.1, 1.25)
            tilt = r.uniform(-30, 30)
            _scallop(d, x + 0.6, y + 0.8, sh, k, tilt)
            _scallop(d, x, y, pink if f % 2 == 0 else lilac, k, tilt)
        elif f % 2 == 0:
            k, rot = r.uniform(1.05, 1.2), r.uniform(0, 72)
            _sea_star(d, x + 0.6, y + 0.8, sh, k, rot)
            _sea_star(d, x, y, star_col, k, rot)
        else:
            k, tilt = r.uniform(0.9, 1.0), r.uniform(-30, 30)
            _scallop(d, x + 0.6, y + 0.8, sh, k, tilt)
            _scallop(d, x, y, pink, k, tilt)
    _pebbles(d, r, 1, taken, ((214, 198, 170), (200, 192, 184)))


def _ripples(d, f, r):
    """Deep sand the wind has combed: ripples close together across most of the cell, a small stone half buried, a dry
    tuft (a detail of the dune: GroundEdges.detailOf)."""
    ground_fill(d, DUNE)
    taken = []
    for (x, y) in spots(r, 4, 10.0, 2.4, 2.2, gap=12.0, lim=0.86, taken=taken):
        _wind_ripple(d, x, y, r.uniform(17.0, 21.0), DUNE, r.uniform(1.0, 1.2), crest_k=0.65, lee_k=0.5)
    _pebbles(d, r, 1, taken, ((206, 168, 118),))
    for (x, y) in spots(r, 1, 4.6, 8.0, 1.4, gap=7.0, lim=0.86, taken=taken):
        _dry_sprig(d, x, y, (196, 166, 100), DUNE, r.uniform(0.95, 1.1))


def _scoria(d, f, r):
    """The volcano's rock where it broke as it cooled (a detail of the cinder): cracks with their lips lit, clinker
    lying in them, and a film of pale ash. Nothing glowing: the lava beside it is what glows."""
    ground_fill(d, CINDER)
    dark = shade(CINDER, 1.4)
    taken = []
    for (x, y) in spots(r, 1, 9.0, 4.4, 4.4, gap=10.0, lim=0.84, taken=taken):
        _crackline(d, r, x, y, r.uniform(16.0, 18.0), dark, lit(CINDER, 0.3), 1.0, forks=2)
    for (x, y) in spots(r, 1, 5.0, 2.8, 2.8, gap=13.0, lim=0.86, taken=taken):
        _crackline(d, r, x, y, r.uniform(8.5, 10.0), dark, lit(CINDER, 0.3), 0.9, a=r.uniform(0.8, 2.2))
    _pebbles(d, r, 2, taken, (shade(CINDER, 0.5), mix(CINDER, (90, 70, 72), 0.5)), size=1.1)
    for (x, y) in spots(r, 1, 7.0, 2.4, 2.8, gap=12.0, lim=0.86, taken=taken):
        _lay(d, x, y, 6.6, 2.4, mix(CINDER, (196, 180, 176), 0.4), r)


def _rubble(d, f, r):
    """The graveyard's ground where nothing is tended, by moonlight: a lay of it a shade deeper, a root breaking the
    turf, dead leaves lying with their shadows, a chip of stone or of bone, and a tuft of its grey grass."""
    ground_fill(d, DEAD_GRASS)
    _lays(d, r, DEAD_GRASS, 0, 1, deep_k=0.3)
    taken = []
    for (x, y) in spots(r, 1, 7.0, 4.0, 2.4, gap=10.0, lim=0.84, taken=taken):
        a = r.uniform(-25, 25)
        col = mix(DEAD_GRASS, (112, 98, 96), 0.55)
        pts = xform([(-6.4, 0.7), (-2.0, -1.2), (2.0, 0.5), (6.4, -0.9)], x, y, a)
        Limb([(px + 0.5, py + 0.9) for (px, py) in pts], [1.4, 1.2, 1.1, 0.5]).draw(d, fill=shade(DEAD_GRASS, 0.7))
        Limb(pts, [1.4, 1.2, 1.1, 0.5]).draw(d, fill=col)
        Limb([(px - 0.3, py - 0.5) for (px, py) in pts[:3]], [0.5, 0.45, 0.4]).draw(d, fill=lit(col, 0.4))
    for i, (x, y) in enumerate(spots(r, 3, 4.8, 3.0, 3.2, gap=13.5, lim=0.86, taken=taken)):
        _leaf_lying(d, x, y, r.uniform(0, 180), r.uniform(7.4, 8.6), MOONLIT_LITTER[(i + f) % 3], DEAD_GRASS)
    for (x, y) in spots(r, 1, 3.6, 2.4, 2.8, gap=11.0, lim=0.86, taken=taken):
        if f % 2 == 0:
            _stone_lying(d, x, y, 2.9, 1.8, mix(GRAVE, DEAD_GRASS, 0.3))
        else:
            bone = mix(BONE, DEAD_GRASS, 0.42)
            a = r.uniform(-30, 30)
            ends = xform([(-2.7, -0.6), (-2.7, 0.6), (2.7, -0.6), (2.7, 0.6)], x, y, a)
            stroke(d, xform([(-2.4, 0.9), (2.4, 0.9)], x + 0.4, y, a), 1.3, shade(DEAD_GRASS, 0.7))
            stroke(d, xform([(-2.4, 0), (2.4, 0)], x, y, a), 1.3, bone)
            for (bx, by) in ends:
                Ell(bx, by, 1.0, 0.8).draw(d, fill=bone)
    for (x, y) in spots(r, 1, 6.0, 8.6, 1.8, gap=10.0, lim=0.84, taken=taken):
        _clump(d, x, y, DEAD_GRASS, r.uniform(0.8, 0.95))


def _cracked_earth(d, f, r):
    """Earth dried hard: a web of cracks across the mud, most of the cell wide, each crack's far lip lit, the plates
    between them a little paler than the dirt, a short crack or two beyond the web and a pebble. One web a cell: little
    ones were scratches."""
    ground_fill(d, DIRT)
    col, lip = shade(DIRT, 0.95), lit(DIRT, 0.3)
    x, y = CX + r.uniform(-6.0, 6.0), BASE_Y + r.uniform(-3.0, 3.0)
    _lay(d, x, y, 15.0, 6.0, mix(DIRT, lit(DIRT, 1.0), 0.22), r, lobes=3)
    a0 = r.uniform(0.0, math.pi * 2)
    lines = []
    for k in range(3):
        a = a0 + k * math.pi * 2 / 3 + r.uniform(-0.3, 0.3)
        l1 = r.uniform(9.0, 12.0)
        p1 = (x + math.cos(a) * l1, y + math.sin(a) * l1 * 0.5)
        mid = (x + math.cos(a + 0.25) * l1 * 0.5, y + math.sin(a + 0.25) * l1 * 0.25)
        lines.append(([(x, y), mid, p1], 1.2))
        for sgn in (-1, 1):
            b = a + sgn * r.uniform(0.5, 0.95)
            l2 = r.uniform(5.5, 8.5)
            p2 = (p1[0] + math.cos(b) * l2, p1[1] + math.sin(b) * l2 * 0.5)
            lines.append(([p1, p2], 1.0))
            if sgn == 1:
                c = b - r.uniform(0.7, 1.0)
                lines.append(([p2, (p2[0] + math.cos(c) * 3.4, p2[1] + math.sin(c) * 1.7)], 0.85))
    for (pts, w) in lines:
        stroke(d, [(px, py + 0.8) for (px, py) in pts], w * 0.9, lip)
    for (pts, w) in lines:
        stroke(d, pts, w, col)
    taken = [(x, y)]
    for (px, py) in spots(r, 2, 4.4, 2.4, 2.4, gap=19.0, lim=0.86, taken=taken):
        _crackline(d, r, px, py, r.uniform(7.0, 8.5), col, lip, 0.95, a=r.uniform(0.0, math.pi))
    _pebbles(d, r, 1, taken, (mix(DIRT, (150, 140, 132), 0.55),), lim=0.84, gap=9.0)


def _marsh(d, f, r):
    """Wet ground, the dirt's own colour to its edge: dark where it is sodden, a puddle in it catching the sky with a
    lit rim on its far side, and reed stubs standing in it, each with its shadow."""
    ground_fill(d, DIRT)
    wet = shade(DIRT, 0.5)
    taken = []
    for i, (x, y) in enumerate(spots(r, 3, 11.0, 3.6, 4.6, gap=17.0, lim=0.9, taken=taken)):
        k = r.uniform(0.9, 1.15)
        _lay(d, x, y, 9.6 * k, 3.6 * k, wet, r, lobes=3)
        if i == 0:      # the puddle lying in it
            water = mix(wet, (116, 180, 196), 0.62)
            Ell(x, y + 0.2, 5.4 * k, 2.0 * k).draw(d, fill=shade(water, 0.6))
            Ell(x + 0.3, y + 0.5 * k, 4.8 * k, 1.6 * k).draw(d, fill=water)
            stroke(d, [(x - 2.8 * k, y - 0.2 * k), (x + 0.6 * k, y - 0.7 * k)], 0.8, lit(water, 1.2))
    for (x, y) in spots(r, 1, 4.6, 8.0, 1.4, gap=6.0, lim=0.88, taken=taken):
        _dry_sprig(d, x, y, mix(MARSH, (110, 150, 70), 0.4), wet, r.uniform(1.0, 1.15))


def _moss(d, f, r):
    """Grass with moss in it: cushions of it a tone deeper than the grass, lit on their crowns, each with its shadow,
    and a patch of clover, three leaves to a stem."""
    ground_fill(d, GRASS)
    _lays(d, r, GRASS, 0, 1, deep_k=0.3)
    taken = []
    for (x, y) in spots(r, (2, 3, 3, 2)[f], 8.4, 3.6, 3.6, gap=16.0, lim=0.88, taken=taken):
        _cushion(d, x, y, MOSS, r.uniform(0.85, 1.1), r, ground=GRASS)
    for (x, y) in spots(r, 1, 6.4, 3.0, 3.0, gap=9.0, lim=0.86, taken=taken):
        for (cx, cy) in ((-3.0, 0.4), (1.6, -1.0), (2.8, 1.4)):
            for a in (-90, 30, 150):
                Ell(x + cx + math.cos(math.radians(a)) * 1.4, y + cy + math.sin(math.radians(a)) * 0.95, 1.35, 1.0).draw(
                    d, fill=shade(GRASS, 0.5))
            Ell(x + cx - 0.4, y + cy - 0.5, 0.8, 0.45).draw(d, fill=lit(shade(GRASS, 0.5), 0.5))


def _gravel(d, f, r):
    """Stony ground, the dirt's own colour to its edge: a lay of it a shade deeper and pebbles lying in it in greys and
    tans, each with its lit top and its shadow, none much lighter than the dirt (pale ones were a sprinkle of white
    dots)."""
    ground_fill(d, DIRT)
    _lays(d, r, DIRT, 0, 1, deep_k=0.3)
    tones = tuple(mix(t, DIRT, 0.42) for t in ((174, 162, 152), (202, 170, 130), (160, 142, 128), (190, 174, 150)))
    taken = []
    for i, (x, y) in enumerate(spots(r, (3, 3, 4, 3)[f], 4.0, 2.6, 3.0, gap=13.0, lim=0.88, taken=taken)):
        k = r.uniform(0.9, 1.2)
        _stone_lying(d, x, y, 2.9 * k, 1.8 * k, tones[(i + f) % 4], k)


# A field's rows run along world x, three to a cell and at the same places in every cell and every
# variant, and what stands along a row stands at steps that come round with the cell: a field of
# any shape is one field, as a boardwalk is one deck. (A cell's art is its neighbour's moved a
# whole number of pixels, so a mark that crosses an edge is drawn alike from both sides.) The
# variants differ by a mark or two in the middle and no more.
FIELD_ROWS = 3


def _row_pts(v, wob=None, j=0, u0=-0.2, u1=1.2, n=56):
    """A line along a field's row at v, right across the cell and past its edges; with `wob`, how
    far it wanders, by a rule that comes round with the cell."""
    out = []
    for i in range(n + 1):
        u = u0 + (u1 - u0) * i / float(n)
        dv = 0.0
        if wob:
            dv = wob * (math.sin(math.pi * 2 * (2 * u + j / 3.0)) + 0.6 * math.sin(math.pi * 2 * (5 * u + 0.4 + 2 * j / 3.0)))
        out.append(iso(u, v + dv))
    return out


def _wheat(d, f, r):
    """A field of wheat: gold, in rows, the ears of each row standing up in front of the dark
    between it and the row behind (a plain line there was a deck of yellow planks)."""
    ground_fill(d, WHEAT)
    gap = shade(WHEAT, 1.1)
    ear, stalk = lit(WHEAT, 0.75), shade(WHEAT, 0.45)
    n = 6
    odd = set((r.randrange(1, 3), r.randrange(1, 5)) for _ in range(3))
    for j in range(-1, FIELD_ROWS + 1):
        v0 = j / float(FIELD_ROWS)
        jj = j % FIELD_ROWS
        stroke(d, _row_pts(v0), 2.2, gap)
        for i in range(-2, n + 2):
            u = (i + 0.2 + jj / 3.0) / n
            x, y = iso(u, v0 + 0.03)
            # a stalk's shade down the row, and its ear standing over the dark behind it
            stroke(d, [(x + 1.3, y + 2.0), (x + 1.3, y + 4.8)], 0.7, stalk)
            col = shade(WHEAT, 0.3) if (jj, i % n) in odd else ear
            # an ear: its grains in two rows, the row away from the light a shade deeper, a notch between grains
            Poly([(x - 1.7, y + 1.5), (x - 1.4, y - 1.8), (x, y - 4.0), (x + 1.4, y - 1.8), (x + 1.7, y + 1.5)]).draw(d, fill=col)
            Poly([(x, y - 4.0), (x + 1.4, y - 1.8), (x + 1.7, y + 1.5), (x + 0.1, y + 1.5)]).draw(d, fill=shade(col, 0.35))
            stroke(d, [(x - 1.3, y - 0.6), (x - 0.2, y - 0.1)], 0.45, shade(col, 0.5))


def _furrows(d, f, r):
    """Ploughed earth: brown ridges in rows, darker than the bare dirt, the furrow between each
    two wandering a little and broken by the clods along it (straight and clean, it was a deck of
    dark boards)."""
    ground_fill(d, FURROW)
    furrow, back = shade(FURROW, 1.0), lit(FURROW, 0.4)
    extra = [(x, y) for (x, y) in spots(r, 2, 3.0, 1.8, 1.8, gap=16.0, lim=0.6)]
    for j in range(-1, FIELD_ROWS + 1):
        v0 = j / float(FIELD_ROWS)
        jj = j % FIELD_ROWS
        stroke(d, _row_pts(v0, 0.011, jj), 2.6, furrow)
        stroke(d, _row_pts(v0 + 0.085, 0.011, jj), 0.9, back)
        for i in range(-1, 5):
            u = (i + 0.15 + 0.4 * jj) / 4.0 + (0.03 if i % 2 else 0.0)
            k = 1.0 if (i + jj) % 2 else 0.78
            x, y = iso(u, v0 + 0.03)
            Ell(x + 0.5, y + 0.9, 2.9 * k, 1.2 * k).draw(d, fill=shade(FURROW, 0.7))
            Ell(x, y + 0.2, 2.9 * k, 1.5 * k).draw(d, fill=FURROW)
            Ell(x - 0.5, y - 0.3, 2.0 * k, 0.9 * k).draw(d, fill=back)
    for (x, y) in extra:
        _stone_lying(d, x, y, 2.7, 1.6, mix(FURROW, lit(FURROW, 1.0), 0.3))


# -- props ---------------------------------------------------------------------------------

REED = (124, 172, 90)
CATTAIL = (134, 88, 60)
STUMP_WOOD = (236, 200, 138)
TILE_FIRE = ((246, 112, 48), (255, 180, 66), (255, 240, 170))
PYLON_METAL = (190, 202, 218)
PYLON_DARK = (88, 96, 126)
URN_CLAY = (216, 130, 86)
URN_DARK = (86, 62, 74)
URN_CREAM = (244, 226, 188)
MENHIR = (160, 162, 174)


def _reeds(d, f, r):
    """A clump of reeds at the water's edge: long blades lit down one side and in shade down the other, cattails
    standing over them, fat and lit along their left, or the plumes of the tall reed. A clump of cattails, one bent by
    the wind with a dragonfly on a blade, a thick bed of them, and the tall reed in plume."""
    shadow(d, 40, 95, 17, 6)
    blades = (
        ((-10, -9, 34, 0), (-6, -4, 49, 0), (-2, -1, 57, 0), (3, 3, 52, 0), (7, 8, 43, 0), (11, 12, 30, 0)),
        ((-9, -4, 36, 1), (-5, 2, 47, 0), (-1, 6, 55, 0), (4, 9, 50, 0), (8, 12, 40, 1), (11, 15, 31, 1)),
        ((-13, -11, 29, 0), (-9, -7, 41, 0), (-5, -3, 47, 0), (-1, 0, 52, 0), (3, 3, 45, 0), (7, 6, 48, 0), (10, 10, 37, 0),
         (13, 14, 26, 0)),
        ((-9, -9, 37, 0), (-4, -3, 48, 0), (0, 1, 52, 0), (5, 5, 46, 0), (9, 11, 35, 1)),
    )[f]
    heads = (
        ((-3, -3, 67), (2, 4, 61), (7, 10, 50)),
        ((-1, 5, 64), (5, 11, 56)),
        ((-8, -9, 55), (-3, -3, 63), (1, 1, 58), (5, 6, 66), (10, 12, 49)),
        ((-6, -8, 60), (-1, -1, 68), (4, 6, 62)),
    )[f]
    parts = []
    lits = []
    for (x0, lean, h, bent) in blades:
        pts = [(40 + x0, 96.5), (40 + x0 + lean * 0.3, 96 - h * 0.55), (40 + x0 + lean, 96 - h)]
        widths = [2.3, 2.0, 0.5]
        if bent:
            sgn = 1 if lean > 0 else -1
            pts.append((40 + x0 + lean + sgn * 7.0, 96 - h * 0.84))
            widths = [2.3, 2.0, 1.5, 0.4]
        parts.append(Limb(pts, widths, cap=False))
        lits.append(pts)
    parts.append(Ell(40, 95.5, 13.5, 3.0))
    for (x0, lean, h) in heads:
        cel(d, Limb([(40 + x0, 95), (40 + x0 + lean, 96 - h)], [0.9, 0.7], cap=False), shade(REED, 0.9), sh=None, lw=0.8)
    lay = d.sub()
    for p in parts:
        p.draw(lay, fill=REED)
    m = lay.sub()
    for p in parts:
        p.draw(m, fill=(255, 255, 255))
    sh = lay.sub()
    for p in parts:
        p.draw(sh, fill=shade(REED, 1.0))
    for p in parts:
        p.shift(-1.1, 0.0).draw(sh, fill=CLEAR)
    lay.merge(sh, clip=m)
    hl = lay.sub()
    for pts in lits[::2]:
        stroke(hl, [(x - 0.9, y) for (x, y) in pts[:2]] + [((pts[1][0] + pts[2][0]) / 2.0 - 0.6, (pts[1][1] + pts[2][1]) / 2.0)], 0.55,
               lit(REED, 0.7))
    lay.merge(hl, clip=m)
    _ring(lay, ink(REED), 1.0)
    d.merge(lay)
    for (x0, lean, h) in heads:
        def on(t, x0=x0, lean=lean, h=h):
            return (40 + x0 + lean * t, 95 - (h - 1) * t)
        if f == 3:      # a plume: the tall reed's feathery head, hanging to one side
            sgn = 1 if lean >= 0 else -1
            tip = on(1.0)
            plume = Limb([on(0.72), on(0.88), (tip[0] + sgn * 3.5, tip[1] - 1.2), (tip[0] + sgn * 8.5, tip[1] + 4.0)],
                         [1.0, 3.0, 3.2, 0.6], cap=False)
            cel(d, plume, (230, 206, 150), sh=(1.0, 0.6), hi=(0.6, 0.6), hi_tone=(250, 236, 200), lw=0.9)
        else:           # a cattail: a fat brown head on its stalk, the stalk's tip standing out of it
            cel(d, Limb([on(0.68), on(0.93)], [2.9, 2.9], cap=True, cap0=True), CATTAIL, sh=(1.2, 0.0), hi=(0.6, 0.0),
                hi_tone=lit(CATTAIL, 0.7), lw=0.9)
            stroke(d, [on(0.94), on(1.0)], 0.7, shade(REED, 0.9))
    if f == 1:      # a dragonfly resting on the tallest blade
        x, y = 40 - 1 + 6 * 0.62, 96 - 55 * 0.62
        for s in (-1, 1):
            Ell(x + s * 3.2, y - 1.6, 3.0, 1.2).draw(d, fill=(214, 240, 255, 200))
            Ell(x + s * 2.8, y + 0.4, 2.6, 1.0).draw(d, fill=(214, 240, 255, 200))
        stroke(d, [(x, y - 3.0), (x + 0.4, y + 5.0)], 1.2, (54, 120, 196))
        Ell(x, y - 3.4, 1.1, 1.0).draw(d, fill=(40, 90, 160))


def _stump_body(d, cx, top_y, rx, ry, base=95.5, bark=BARK, wood=STUMP_WOOD):
    """A tree cut down: bark lit down its left and in shade down its right, in plates, flaring into roots at its foot,
    the pale cut top with its rings and a crack."""
    left = [(cx - rx, top_y), (cx - rx - 0.6, base - 9.0), (cx - rx - 5.5, base - 0.5)]
    feet = [(cx - rx - 2.0, base + 1.2), (cx - rx * 0.45, base - 1.6), (cx - 1.0, base + 2.2), (cx + rx * 0.5, base - 1.4),
            (cx + rx + 2.4, base + 1.2)]
    right = [(cx + rx + 5.5, base - 0.5), (cx + rx + 0.6, base - 9.0), (cx + rx, top_y)]
    body = Poly(left + feet + right + arc_pts(cx, top_y, rx, ry, 0, -180, 10)[1:-1])
    cel(d, body, bark, sh=(rx * 0.42, 0.0), hi=(rx * 0.16, 0.0), hi_tone=lit(bark, 0.45), lw=1.2)
    for dx in (-0.62, -0.2, 0.25, 0.62):
        stroke(d, [(cx + dx * rx, top_y + ry + 2.5), (cx + dx * rx * 1.08 + 0.6, (top_y + base) / 2.0), (cx + dx * rx * 1.15, base - 4.0)],
               0.7, shade(bark, 1.6))
    cel(d, Ell(cx, top_y, rx, ry), wood, sh=None, hi=(rx * 0.12, ry * 0.2), hi_tone=lit(wood, 0.4), lw=1.0)
    for k in (0.72, 0.46, 0.22):
        Ell(cx - 0.5, top_y, rx * k, ry * k).draw(d, fill=None, outline=shade(wood, 1.1), width=0.6)
    Ell(cx - 0.5, top_y, 1.1, 0.6).draw(d, fill=shade(wood, 1.6))
    stroke(d, [(cx + rx * 0.3, top_y + 0.4), (cx + rx * 0.82, top_y + ry * 0.3)], 0.6, shade(wood, 1.8))
    stroke(d, [(cx - rx * 0.96, top_y + 0.3), (cx - rx * 0.4, top_y - ry * 0.85)], 0.7, lit(wood, 0.6))


def _toadstool(d, x, y, k, cap):
    cel(d, Poly([(x - 1.3 * k, y), (x - 1.0 * k, y - 4.6 * k), (x + 1.0 * k, y - 4.6 * k), (x + 1.3 * k, y)]), (250, 236, 206),
        sh=(0.7 * k, 0.0), lw=0.8)
    dome = Poly(arc_pts(x, y - 4.4 * k, 4.3 * k, 4.2 * k, 180, 360, 12) + arc_pts(x, y - 4.4 * k, 4.3 * k, 1.1 * k, 0, 180, 8)[1:-1])
    cel(d, dome, cap, sh=(1.0 * k, 0.6 * k), lw=0.9)
    Ell(x - 1.3 * k, y - 6.3 * k, 0.95 * k, 0.75 * k).draw(d, fill=(255, 248, 236))
    Ell(x + 1.7 * k, y - 5.4 * k, 0.7 * k, 0.55 * k).draw(d, fill=(255, 248, 236))


def _stump(d, f, r):
    """What is left of a tree: a stump with its rings, a fallen log gone mossy, a stump with
    toadstools at its foot, a broken snag with one sprout still green."""
    moss = (120, 178, 92)
    if f == 0:
        shadow(d, 40, 95, 21, 7)
        _stump_body(d, 40, 75, 12.5, 5.2)
        stroke(d, [(31, 73.6), (35.5, 76.4)], 0.6, shade(STUMP_WOOD, 1.6))
        blob(d, [Ell(27, 95, 4.4, 2.4), Ell(30.5, 92.6, 3.0, 2.0)], moss, sh=(0.8, 0.6), lw=0.8 * PROP_INK)
    elif f == 1:
        shadow(d, 40, 94, 23, 7.5)
        ax, ay, bx, by, rad, ex = 24.0, 74.0, 54.0, 88.0, 8.6, 5.4
        body = Poly([(ax, ay - rad), (bx, by - rad)] + arc_pts(bx, by, ex, rad, -90, 90, 10)[1:-1] + [(bx, by + rad), (ax, ay + rad)] +
                    arc_pts(ax, ay, ex, rad, 90, 270, 10)[1:-1])
        # the stub of a branch, behind
        cel(d, Poly([(33, 71.5), (32.2, 63.5), (36.4, 62.5), (38.4, 73.5)]), BARK, sh=(1.2, 0.0), lw=1.0)
        cel(d, Ell(34.3, 63, 2.2, 1.2), STUMP_WOOD, sh=None, lw=0.8)
        cel(d, body, BARK, sh=(0.0, 3.4), lw=1.2)
        for (t0, t1, off) in ((0.08, 0.42, 0.25), (0.5, 0.8, 0.1), (0.2, 0.62, 0.62)):
            stroke(d, [(ax + (bx - ax) * t0, ay + (by - ay) * t0 - rad + 2 * rad * off),
                       (ax + (bx - ax) * t1, ay + (by - ay) * t1 - rad + 2 * rad * off)], 0.7, shade(BARK, 1.5))
        cel(d, Ell(bx, by, ex, rad), STUMP_WOOD, sh=None, lw=1.0)
        for k in (0.66, 0.34):
            Ell(bx - 0.3, by, ex * k, rad * k).draw(d, fill=None, outline=shade(STUMP_WOOD, 1.1), width=0.6)
        Ell(bx - 0.3, by, 0.7, 1.0).draw(d, fill=shade(STUMP_WOOD, 1.6))
        blob(d, [Ell(27.5, 67.6, 6.4, 3.4), Ell(35, 71.2, 4.6, 2.8), Ell(44.5, 75.6, 5.2, 3.0), Ell(21.5, 70, 3.4, 3.0)], moss,
             sh=(0.9, 0.8), lw=0.8 * PROP_INK)
        _toadstool(d, 23.5, 96.5, 0.8, (236, 84, 76))
    elif f == 2:
        shadow(d, 40, 95, 22, 7)
        _stump_body(d, 39, 77, 11.5, 4.8)
        for (x, y, k) in ((54.5, 95.5, 1.2), (60, 97.5, 0.85), (23.5, 96.5, 0.95)):
            _toadstool(d, x, y, k, (236, 84, 76))
        # a bracket of fungus on its side
        for (x, y, w) in ((46.5, 86.5, 4.2), (45.5, 82, 3.2)):
            cel(d, Poly(arc_pts(x, y, w, w * 0.5, 180, 360, 8) + arc_pts(x, y, w, w * 0.22, 0, 180, 6)[1:-1]), (236, 196, 130),
                sh=(0.6, 0.4), lw=0.8)
    else:
        shadow(d, 40, 95, 20, 7)
        snag = Poly([(29, 80), (28.6, 86.5), (23.5, 95), (27, 96.7), (33.5, 94), (39, 97.7), (45.5, 94.2), (52, 96.7),
                     (56, 95), (51.6, 86.5), (51, 62), (48.4, 55.5), (46.2, 61.5), (43.4, 50.5), (40.4, 59), (37.6, 53),
                     (35, 62), (31.8, 57), (29.6, 64)])
        cel(d, snag, BARK, sh=(4.0, 0.0), lw=1.2)
        for (x, y0, y1) in ((34, 66, 90), (39.4, 64, 78), (45, 68, 91)):
            stroke(d, [(x, y0), (x + 0.4, y1)], 0.7, shade(BARK, 1.5))
        cel(d, Ell(40.6, 84, 3.2, 4.4), (70, 48, 44), sh=None, lw=0.8)
        stroke(d, [(50.6, 74), (55, 70.5), (57.5, 65.5)], 0.9, shade(LEAF, 1.2))
        leaf(d, 57.2, 66, -70, 6.0, 3.6, LEAF, vein=False)
        leaf(d, 55.2, 70.4, 10, 5.4, 3.2, LEAF, vein=False)


def _scarecrow(d, f, r):
    """A scarecrow on its pole: a sack for a head under a straw hat, a ragged coat hung on a crossbar, straw at its cuffs
    and under its hem, the whole inked round heavier. Each field's has its own coat; one has a pie tin hung from its arm
    to rattle in the wind. Lifeless, apart from the Citadel's Scarecrow mob: stitched or dot eyes, never embers, and no
    crow on it."""
    lay = d.sub()
    _scarecrow_parts(lay, f, r, d)
    _grain(lay, (39.4, 92.0), (39.6, 76.0), shade((150, 104, 66), 1.2), 0.3, 0.35, 4)
    _done(d, lay, ink(shade((150, 104, 66), 0.8)), 1.05, rim=1.6)


def _sign_board(d, cx, y, half, hgt, way, tilt, col):
    """A board nailed to a signpost, cut to a point at the end it points with (way 1: right)."""
    local = [(-half, -hgt / 2.0), (half - hgt * 0.6, -hgt / 2.0), (half, 0.0), (half - hgt * 0.6, hgt / 2.0), (-half, hgt / 2.0)]
    cel(d, Poly(xform([(px * way, py) for (px, py) in local], cx, y, tilt)), col, sh=(0.0, 1.4), lw=1.1)
    for (a, b) in ((-0.66, -0.3), (-0.16, 0.1), (0.24, 0.46)):   # what is written on it
        stroke(d, xform([(a * half * way, -0.4), (b * half * way, -0.4)], cx, y, tilt), 0.9, shade(col, 2.2))


def _signpost(d, f, r):
    """A signpost where ways part: a wooden post, its grain and its pointed top, one board or two cut to a point, each
    pointing its own way and nailed on; one with a bird on it, one with ivy up its post; the whole inked round heavier."""
    lay = d.sub()
    _signpost_parts(lay, f, r, d)
    post = (150, 104, 66)
    _grain(lay, (39.0, 94.0), (39.2, 62.0), shade(post, 1.1), 0.35, 0.4, 5)
    _grain(lay, (40.8, 92.0), (40.6, 70.0), lit(post, 0.4), 0.3, 0.35, 4)
    _done(d, lay, ink(shade(post, 0.8)), 1.05, rim=1.6)
    # what is of another stuff goes over the post's ring, inked in its own colour
    if f == 2:      # a bird on it
        bird = (104, 160, 226)
        x, y = 40.5, 31.8
        blob(d, [Ell(x, y - 3.6, 3.6, 3.0), Ell(x - 2.6, y - 6.0, 2.3, 2.1), Poly([(x + 2.4, y - 4.4), (x + 7.4, y - 5.2), (x + 2.6, y - 2.0)])],
             bird, sh=(0.6, 0.6), lw=0.8 * PROP_INK)
        Poly([(x - 4.5, y - 6.3), (x - 7.0, y - 5.5), (x - 4.5, y - 5.0)]).draw(d, fill=(246, 190, 84))
        Ell(x - 3.0, y - 6.5, 0.5, 0.5).draw(d, fill=(40, 40, 60))
    elif f == 3:    # ivy up the post
        ivy = (92, 170, 92)
        stroke(d, [(38.6, 94), (41.6, 85), (38.4, 76), (41.4, 67)], 0.8, shade(ivy, 1.2))
        for (x, y, a) in ((41.4, 88, -20), (38.6, 80, 200), (41.4, 73, -20), (38.6, 68, 200)):
            leaf(d, x, y, a, 5.0, 3.2, ivy, vein=False)


def _fire_bowl(d, cx, y, rx, depth, col, fire=(15.0, 24.0), sway=0.0, flip=1.0):
    """A bowl of fire: the bowl seen from a little above, coals in it, the flame standing on them."""
    ry = rx * 0.3
    cel(d, Poly(arc_pts(cx, y, rx, depth, 0, 180, 14)), col, sh=(rx * 0.3, 0.0), lw=1.2)
    cel(d, Ell(cx, y, rx, ry), lit(col, 0.5), sh=None, lw=1.0)
    Ell(cx, y + 0.3, rx - 2.2, ry - 1.1).draw(d, fill=(104, 44, 48))
    for (dx, dy) in ((-0.5, 0.2), (0.1, -0.3), (0.55, 0.3)):
        Ell(cx + dx * (rx - 3), y + 0.3 + dy * (ry - 1.4), 1.9, 1.0).draw(d, fill=EMBER)
    flame(d, cx, y + 0.8, fire[0], fire[1], colors=TILE_FIRE, sway=sway, flip=flip)


def _brazier(d, f, r):
    """A bowl of fire on its stand, which lights the ground round it in the game: an iron bowl on three legs, a bronze one
    on a pedestal of stone, a basket of coals on a pole, a stone basin. Each a solid lit down its left, its coals glowing,
    its fire three tones and white at its heart, sparks going up, its light on its own rim."""
    iron = (84, 84, 112)
    bronze = (206, 150, 78)
    stone = (176, 178, 192)
    lay = d.sub()
    if f == 0:
        shadow(d, 40, 95.5, 15, 5.5)
        for (a, b, c) in (((40, 68), (40, 98.5), shade(iron, 0.6)), ((40, 68), (29.5, 96), iron), ((40, 68), (50.5, 96), iron)):
            cel(lay, Limb([a, ((a[0] + b[0]) / 2.0 + (b[0] - 40) * 0.1, 84), b], [1.5, 1.3, 1.4]), c, sh=(0.7, 0.0), line=False)
        stroke(lay, arc_pts(40, 85, 7.4, 2.6, 0, 180, 10), 1.2, shade(iron, 0.8))
        _fire_pit(lay, 40, 62, 13.5, 10.5, iron)
        fire = (40, 62.8, 15.0, 24.0, 1.5, 1.0)
    elif f == 1:
        shadow(d, 40, 96, 17, 6.5)
        _vbox(lay, 0.3, 0.7, 0.3, 0.7, 0, 5, shade(stone, 0.4))
        Tp, L, R = _vbox(lay, 0.36, 0.64, 0.36, 0.64, 5, 24, stone)
        _chip(lay, *L(0.3, 0.3), 0.8, stone)
        for s in (0.33, 0.66):
            stroke(lay, [L(s, 0.15), L(s, 0.85)], 0.5, shade(stone, 0.9))
        _vbox(lay, 0.32, 0.68, 0.32, 0.68, 24, 28, lit(stone, 0.2))
        _fire_pit(lay, 40, 58, 14.0, 8.5, bronze)
        fire = (40, 58.8, 15.0, 24.0, -1.5, -1.0)
    elif f == 2:
        shadow(d, 40, 95.5, 13, 5)
        _vbox(lay, 0.40, 0.60, 0.40, 0.60, 0, 4.0, shade(iron, 0.2))
        post = Poly([(38.4, 93), (38.9, 68), (41.1, 68), (41.6, 93)])
        post.draw(lay, fill=iron)
        _cyl_bands(lay, post, 40, 1.6, iron, tones=(lit(iron, 1.0), shade(iron, 0.4), shade(iron, 0.9)))
        basket = Poly([(28.5, 53.5), (51.5, 53.5), (47.4, 69), (32.6, 69)])
        basket.draw(lay, fill=(120, 44, 40))

        def coals(layer):
            for (x, y) in ((33.5, 58), (39, 62), (45, 57.5), (36, 65.5), (43.5, 65), (48, 62.5), (31, 62.5)):
                Ell(x, y, 3.0, 2.3).draw(layer, fill=EMBER)
                Ell(x - 0.5, y - 0.5, 1.4, 1.0).draw(layer, fill=EMBER_HOT)
        clipped(lay, basket, coals)
        for t in (0.2, 0.4, 0.6, 0.8):
            stroke(lay, [(28.5 + 23 * t, 53.5), (32.6 + 14.8 * t, 69)], 1.2, shade(iron, 0.6))
            stroke(lay, [(28.3 + 23 * t, 54.0), (32.4 + 14.8 * t, 68)], 0.4, lit(iron, 0.9))
        cel(lay, RRect(27.2, 51.6, 52.8, 54.6, 1.2), iron, sh=(0.0, 0.9), hi=(0.4, 0.4), hi_tone=lit(iron, 1.0), line=False)
        cel(lay, RRect(31.6, 68, 48.4, 70.6, 1.0), iron, sh=(0.0, 0.8), line=False)
        fire = (40, 53, 15.0, 23.0, 1.0, 1.0)
    else:
        shadow(d, 40, 96, 19, 7)
        _vcyl(lay, 40, 94.0, 10.5, 12.0, stone, ry=4.6)
        for y in (88.0, 82.5):
            stroke(lay, arc_pts(40, y, 10.5, 4.6, 10, 170, 12), 0.6, shade(stone, 1.0))
        _chip(lay, 31.0, 86.0, 0.9, stone)
        _fire_pit(lay, 40, 73, 16.5, 9.5, shade(stone, 0.3))
        fire = (40, 73.8, 17.0, 26.0, -1.0, -1.0)
    x, y, w, h, sway, flip = fire
    _done(d, lay, ink(shade(iron, 0.6)), 1.1)
    _blaze(d, x, y, w, h, sway, flip)
    _warmth(d, x, y - h * 0.3, 14, (255, 170, 90), 0.6, 0.8)
    _sparks(d, x, y, ((-5.0, h + 1.5, 1.0), (4.6, h - 3.0, 0.85)))


def _pylon(d, f, r):
    """A light mast, the space colony's own (and the Metropolis's street light): a mast of pale steel, lit down its left
    and in shade down its right, banded, on a bolted foot, a cable down it into the ground; its lamp a capsule of
    cyan-white light in a cage under a cap, white at its heart, its light on the cap and the mast. Bare with a red light
    blinking on its aerial; with a dish; with a panel to the sun; with a second light on an arm, and warning stripes."""
    metal, dark = PYLON_METAL, PYLON_DARK
    shadow(d, 40, 95.5, 12, 5)
    lay = d.sub()
    _vbox(lay, 0.36, 0.64, 0.36, 0.64, 0, 5.5, dark)
    for (u, v) in ((0.4, 0.62), (0.62, 0.4), (0.62, 0.62)):
        _nail(lay, *iso(u, v, 5.5), 0.8, (170, 178, 200))
    _vcyl(lay, 40, 87.8, 4.4, 4.2, metal, ry=1.8)
    body = Poly([(37.2, 85.0), (38.3, 32.0), (41.7, 32.0), (42.8, 85.0)])
    body.draw(lay, fill=metal)
    _cyl_bands(lay, body, 40, 2.8, metal, tones=(lit(metal, 0.6), shade(metal, 0.7), shade(metal, 1.3)))
    stroke(lay, [(39.2, 77), (39.4, 60)], 1.0, RUNE)
    stroke(lay, [(39.2, 77), (39.4, 60)], 0.4, RUNE_HOT)
    for y in (56.0, 78.0):
        _vcyl(lay, 40, y + 1.4, 3.2, 2.8, dark, ry=1.2)
    if f == 1:      # a dish
        stroke(lay, [(41, 46), (48, 44)], 1.3, dark)
        dish = Poly(xform(arc_pts(0, 0, 3.8, 8.0, -90, 90, 12), 51, 42.5, 140))
        cel(lay, dish, metal, sh=(1.0, 1.2), tone=shade(metal, 1.4), line_color=ink(dark), lw=0.7)
        stroke(lay, xform([(-0.6, 0), (-6.8, 0)], 51, 42.5, 140), 0.8, dark)
        Ell(*xform([(-7.2, 0)], 51, 42.5, 140)[0], 1.4, 1.4).draw(lay, fill=RUNE_HOT)
    elif f == 2:    # a panel to the sun
        stroke(lay, [(40, 44), (33, 41)], 1.3, dark)
        panel = Poly([(21.0, 39.5), (35, 32.2), (37.2, 43.6), (23.2, 50.9)])
        cel(lay, panel, (52, 84, 170), sh=None, line_color=ink(dark), lw=0.8)
        for t in (0.25, 0.5, 0.75):
            stroke(lay, [(21.0 + 14 * t, 39.5 - 7.3 * t), (23.2 + 14 * t, 50.9 - 7.3 * t)], 0.5, (126, 170, 240))
        for t in (0.33, 0.67):
            stroke(lay, [(21.0 + 2.2 * t, 39.5 + 11.4 * t), (35 + 2.2 * t, 32.2 + 11.4 * t)], 0.5, (126, 170, 240))
        Poly([(22.0, 40.0), (27.0, 37.4), (27.6, 40.6), (22.6, 43.2)]).draw(lay, fill=(190, 220, 255))
    elif f == 3:    # a second light on an arm, and warning stripes round the mast
        cel(lay, Limb([(41, 48), (49, 46)], [1.1, 1.0]), dark, sh=None, lw=0.7)
        cel(lay, RRect(47.4, 40.6, 53.4, 49.4, 2.6), RUNE, sh=(1.4, 0.0), tone=shade(RUNE, 0.5), line_color=ink(dark), lw=0.8)
        Ell(49.4, 44.4, 1.2, 2.0).draw(lay, fill=(255, 255, 255))
        clipped(lay, body, lambda layer: [Poly([(36, 64.5 + k * 3.4), (44, 62.6 + k * 3.4), (44, 64.4 + k * 3.4),
                                                (36, 66.3 + k * 3.4)]).draw(layer, fill=((246, 196, 70), (52, 50, 70))[k % 2])
                                          for k in range(3)])
    # the lamp at its head: a capsule of light in a cage, under a cap
    ly = 16.0
    _vcyl(lay, 40, ly + 19.4, 5.6, 3.2, dark, ry=2.2)
    lamp = Poly([(34.2, ly + 16.6)] + arc_pts(40, ly + 4.4, 5.8, 4.4, 180, 360, 12)[1:-1] + [(45.8, ly + 16.6)])
    lamp.draw(lay, fill=RUNE)
    clipped(lay, lamp, lambda layer: (Poly([(42.0, 0), (50, 0), (50, 60), (42.0, 60)]).draw(layer, fill=shade(RUNE, 0.6)),
                                      Ell(39.0, ly + 9.0, 2.6, 6.4).draw(layer, fill=RUNE_HOT),
                                      Ell(38.2, ly + 7.6, 1.0, 3.2).draw(layer, fill=(255, 255, 255))))
    for y in (ly + 6.4, ly + 11.6):
        stroke(lay, [(34.4, y), (45.6, y)], 0.7, dark)
    stroke(lay, [(40, ly + 0.4), (40, ly + 16.4)], 0.6, dark)
    cel(lay, Poly([(31.6, ly + 1.4), (35.6, ly - 3.4), (44.4, ly - 3.4), (48.4, ly + 1.4)]), dark, sh=(1.6, 0.0),
        hi=(0.6, 0.6), hi_tone=lit(dark, 0.8), line=False)
    stroke(lay, [(33.4, ly + 0.6), (36.2, ly - 2.6), (43.6, ly - 2.6)], 0.5, lit(dark, 1.3))
    stroke(lay, [(40, ly - 3.4), (40, ly - 8.6)], 0.9, dark)
    tip = (255, 90, 90) if f == 0 else RUNE_HOT
    Ell(40, ly - 9.2, 1.5, 1.5).draw(lay, fill=tip)
    _done(d, lay, ink(shade(dark, 0.6)), 0.95)
    _warmth(d, 40, ly + 9.0, 13, RUNE, 0.4, 1.1)
    if f == 0:
        _warmth(d, 40, ly - 9.2, 4.0, (255, 90, 90), 0.6, 1.0)


def _vase(d, shape, col, bands=(), paint=None, lw=1.2):
    """A painted pot: its shape filled, bands of paint round it ((top, bottom, colour), in cell
    pixels) and whatever `paint` draws on it, then its shadow side over the paint and its line."""
    xs = [x for (x, y) in shape.pts]
    regs = [(Poly([(0, y0), (CELL_W, y0), (CELL_W, y1), (0, y1)]), c) for (y0, y1, c) in bands]
    cel(d, shape, col, sh=None, regions=regs, line=False)
    if paint:
        clipped(d, shape, paint)
    s = d.sub()
    shape.draw(s, fill=(44, 26, 64, 92))
    shape.shift(-(max(xs) - min(xs)) * 0.17, 0).draw(s, fill=CLEAR)
    d.merge(s)
    shape.draw(d, fill=None, outline=ink(col), width=lw)


def _turned(cx, base, prof, k=1.0):
    """A pot turned on a wheel, from its profile: (height, half-width) from its foot up."""
    return Poly([(cx - w * k, base - h * k) for (h, w) in prof] + [(cx + w * k, base - h * k) for (h, w) in reversed(prof)])


AMPHORA = ((0, 3.2), (1.6, 3.6), (3.2, 2.6), (6, 4.6), (12, 9.2), (19, 10.8), (25, 9.6), (29, 6.0), (31, 3.6), (36, 3.3), (38, 5.0),
           (40, 5.0))
JAR = ((0, 5.4), (2, 7.6), (8, 10.8), (15, 11.4), (20, 9.4), (23, 6.4), (25, 7.4))
JUG = ((0, 3.4), (1.5, 4.6), (6, 6.4), (10, 6.0), (13, 3.4), (16, 3.0), (17.5, 4.2))
KRATER = ((0, 4.6), (2, 5.0), (4, 3.0), (7, 3.2), (10, 8.0), (16, 11.2), (22, 12.0), (26, 11.2), (27.5, 12.8), (29, 12.8))


def _urn(d, f, r):
    """Pots left standing: a clay amphora with a painted band, a pair of jars with their lids, a broken one with its
    sherds about it and a flower grown up out of it, a wide bowl for mixing wine, black on red; each with a shine down
    its lit side, the whole inked round heavier."""
    lay = d.sub()
    _urn_parts(lay, f, r, d)
    shine = (255, 236, 214)
    for (x, y0, y1, w) in (((33.4, 68.0, 84.0, 1.3),), ((26.8, 76.0, 86.0, 1.2), (48.2, 85.0, 91.0, 0.9)),
                           ((32.0, 82.0, 90.0, 1.1),), ((31.2, 70.0, 78.0, 1.1),))[f]:
        stroke(lay, [(x, y0), (x - 0.4, (y0 + y1) / 2.0), (x, y1)], w, shine)
    if f == 2:      # a flower grown up out of the broken one
        stroke(lay, [(41.0, 76.0), (42.4, 66.0), (41.6, 60.0)], 0.7, (84, 150, 70))
        leaf(lay, 42.0, 70.0, -30, 5.0, 2.8, (96, 166, 80), vein=False)
        bloom(lay, 41.6, 58.6, (255, 210, 70), 1.1, center=(200, 110, 40))
    _done(d, lay, ink(shade(URN_DARK, 0.4)), 1.05, rim=1.6)


def _campfire(d, f, r):
    """A camp's fire, which lights the ground round it in the game: logs alight in a ring of stones, the stones' sides
    toward it lit orange, the fire three tones and white at its heart (the light is never inside a prop's ink: it is
    drawn between what is behind it and what is in front), a curl of smoke, sparks. A pot hangs over one from three
    poles, a spit with a fish on it lies over another, one is built tall."""
    stone = (158, 154, 160)
    wood = (150, 100, 62)
    pole = (136, 96, 62)
    shadow(d, 40, 95.5, 21, 7.5)

    def stones(lay, angles):
        for a in angles:
            x = 40 + 16.5 * math.cos(math.radians(a))
            y = 91 + 6.2 * math.sin(math.radians(a))
            k = 0.85 + 0.3 * (((a * 7) % 5) / 4.0)
            col = stone if (a // 5) % 2 == 0 else shade(stone, 0.35)
            sh = _boulder(x, y, 4.4 * k, 3.4 * k, 500 + a + f)
            cel(lay, sh, col, sh=(1.2, 1.0), tone=shade(col, 1.3), hi=(0.7, 0.7), hi_tone=lit(col, 0.5), line=False)
            tx, ty = (40 - x) * 0.18, (89 - y) * 0.3
            warm = mix(col, (255, 168, 96), 0.38)
            clipped(lay, sh, lambda layer, sh=sh, tx=tx, ty=ty, warm=warm: (
                sh.draw(layer, fill=warm), sh.shift(-tx * 1.8, -ty * 1.8).draw(layer, fill=CLEAR)))
    back = d.sub()
    stones(back, (196, 232, 270, 308, 344))
    Ell(40, 91, 12.8, 4.6).draw(back, fill=(70, 56, 62))
    Ell(40, 91.6, 8.4, 2.6).draw(back, fill=(150, 70, 48))
    if f == 2:
        for x in (21, 59):
            cel(back, Poly([(x - 1.2, 97), (x - 1.2, 71), (x - 3.4, 66), (x - 1.6, 65.4), (x, 69), (x + 1.6, 65.4), (x + 3.4, 66),
                            (x + 1.2, 71), (x + 1.2, 97)]), pole, sh=(0.8, 0.0), tone=shade(pole, 1.1), line=False)
    elif f == 1:
        cel(back, Limb([(40, 47), (40.4, 86)], [1.0, 1.2]), pole, sh=None, line=False)
    _done(d, back, ink(shade(stone, 0.9)), 1.1)
    fire = d.sub()
    if f == 3:      # built tall: logs stood against each other, the flame up through them
        _blaze(fire, 40, 89, 22.0, 36.0, 1.5)
        for (a, b, c) in (((27, 94), (38.5, 75.5), wood), ((53, 94), (41.5, 75.5), shade(wood, 0.35)), ((39, 97), (40.6, 77), wood)):
            cel(fire, Limb([a, b], [2.6, 2.1], cap=True, cap0=True), c, sh=(1.1, 0.0), tone=shade(c, 1.2), hi=(0.5, 0.0),
                hi_tone=lit(c, 0.5), line_color=ink(c), lw=0.8)
            _grain(fire, a, b, shade(c, 1.4), 0.3, 0.4, 4)
        sparks, top = ((-6.0, 41.0, 1.1), (6.4, 46.0, 0.9)), 52.0
    else:           # logs laid across each other, their cut ends ringed
        for (a, b, c) in (((26.5, 93.8), (51.5, 87.2), wood), ((53.5, 94), (29.5, 87.6), shade(wood, 0.3))):
            cel(fire, Limb([a, b], [2.7, 2.7], cap=True, cap0=True), c, sh=(0.0, 1.3), tone=shade(c, 1.2), hi=(0.0, 0.5),
                hi_tone=lit(c, 0.5), line_color=ink(c), lw=0.8)
            _grain(fire, (a[0] + 2, a[1] - 0.6), (b[0] - 2, b[1] - 0.6), shade(c, 1.4), 0.3, 0.4, 5)
            cel(fire, Ell(a[0], a[1], 1.9, 2.5), STUMP_WOOD, sh=None, line_color=shade(c, 1.2), lw=0.5)
            stroke(fire, arc_pts(a[0], a[1], 1.0, 1.3, 0, 360, 8), 0.35, shade(STUMP_WOOD, 0.9))
        size = ((19.0, 30.0), (15.0, 22.0), (16.0, 24.0))[f]
        _blaze(fire, 40, 91.5, size[0], size[1], (1.5, -1.0, 1.0)[f], (1.0, -1.0, 1.0)[f])
        sparks = ((-5.0, size[1] + 5, 1.0), (5.4, size[1] + 10, 0.85)) if f == 0 else ()
        top = 91.5 - size[1]
    d.merge(fire)
    front = d.sub()
    if f == 1:      # a pot hung from three poles
        for (x, y) in ((22.5, 96), (57.5, 96)):
            cel(front, Limb([(40, 46.5), (x, y)], [1.0, 1.2]), pole, sh=None, line=False)
        cel(front, Ell(40, 46.5, 2.0, 1.6), (120, 84, 56), sh=None, line=False)
        stroke(front, [(40, 48), (40, 59)], 0.8, (80, 76, 96))
        pot = (78, 76, 100)
        stroke(front, arc_pts(40, 63, 6.6, 5.4, 190, 350, 8), 0.9, pot)
        belly = Poly(arc_pts(40, 63, 8.6, 8.4, 0, 180, 12))
        belly.draw(front, fill=pot)
        _cyl_bands(front, belly, 40, 8.6, pot)
        Ell(40, 63, 8.6, 2.6).draw(front, fill=lit(pot, 0.6))
        Ell(40, 63.2, 6.6, 1.6).draw(front, fill=(214, 160, 96))
        Ell(38.6, 62.8, 2.0, 0.6).draw(front, fill=(240, 200, 140))
        stroke(front, arc_pts(40, 63, 8.6, 2.6, 190, 260, 5), 0.7, lit(pot, 1.4))
        stroke(front, arc_pts(40, 66, 8.0, 5.0, 30, 150, 8), 0.6, (255, 170, 90))
        top = 46.0
    elif f == 2:    # a spit, a fish roasting on it
        cel(front, Limb([(18.5, 68.4), (61.5, 68.4)], [0.9, 0.9]), (120, 110, 120), sh=None, line=False)
        fish = (184, 120, 70)
        cel(front, Poly(arc_pts(40, 68.2, 8.0, 3.6, 0, 360, 18)[:-1]), fish, sh=(0.0, 1.4), tone=shade(fish, 1.1), hi=(0.0, 0.6),
            hi_tone=lit(fish, 0.6), line=False)
        Poly([(47.6, 68.2), (52.4, 64.8), (51.6, 68.2), (52.4, 71.6)]).draw(front, fill=shade(fish, 0.6))
        Ell(34.6, 67.2, 0.9, 0.9).draw(front, fill=(40, 30, 30))
        for k in range(3):
            stroke(front, [(38.4 + k * 2.6, 66.0), (39.6 + k * 2.6, 70.4)], 0.4, shade(fish, 1.2))
        stroke(front, arc_pts(40, 69.4, 7.0, 2.6, 20, 160, 8), 0.6, (255, 176, 100))
    stones(front, (16, 52, 90, 128, 164))
    _done(d, front, ink(shade(stone, 0.9)), 1.1)
    if f != 1:
        _smoke(d, 41, top + 3, 2, k=1.0, lean=(1.0, 1.0, -1.0, 1.0)[f])
    else:
        _smoke(d, 41.5, 58, 2, col=(236, 236, 240), a=80, k=0.8)
    _warmth(d, 40, 84, 19, (255, 160, 80), 0.55, 0.7)
    _sparks(d, 40, 91.5 if f != 3 else 89, sparks)


def _standing_stone(d, f, r):
    """A stone stood on end long ago, tall and rough: a slab of a few facets, its left plane lit, its right in shade
    with a ridge down between them, chipped and cracked by the weather, a little cairn of pebbles left at its foot. One
    leans, a stone that fell from it lying beside it; one is grown with lichen and moss; one is carved with a spiral, its
    groove's lip lit."""
    stone = MENHIR
    line = ink(shade(stone, 1.1))
    shadow(d, 40 + (3 if f == 1 else 0), 95.5, 17, 6)
    outline = (
        [(29.5, 96), (28.4, 80), (30, 60), (31.6, 42), (35, 30.5), (40.5, 26), (46, 29.5), (49, 44), (50.6, 64), (51.6, 82),
         (50.6, 96), (40, 98.6)],
        [(30, 96), (29, 80), (30.4, 62), (32, 46), (35.4, 36), (40, 32), (45, 35), (48, 48), (49.6, 66), (50.6, 82), (50, 96),
         (40, 98.6)],
        [(28, 96), (27.4, 78), (29.4, 58), (30.6, 41), (34, 32), (38.4, 28), (44.6, 31), (48.2, 39), (51, 58), (52.2, 80),
         (51.6, 96), (40, 98.6)],
        [(31, 96), (30.4, 76), (31.4, 52), (33, 33), (37, 23), (42, 22), (46, 29), (48, 50), (49.6, 74), (49.6, 96), (40, 98.6)],
    )[f]
    tilt = 10.0 if f == 1 else 0.0

    def T(pts):
        return xform([(x - 40, y - 97) for (x, y) in pts], 40, 97, tilt)
    lay = d.sub()
    if f == 1:      # the stone that lay beside it
        _facet_rock(lay, 21.0, 96.5, 8.4, 8.0, shade(stone, 0.2), 931, lw=0.8)
    body = Poly(T(outline))
    ridge_x = (41.6, 41.0, 40.2, 40.8)[f]
    top_y = min(y for (x, y) in outline)
    ridge = [(ridge_x - 1.4, top_y + 6), (ridge_x + 0.8, top_y + 22), (ridge_x - 0.4, top_y + 40), (ridge_x + 1.2, 99)]
    right = Poly(T(ridge + [(62, 99), (62, top_y - 4)]))
    top_f = Poly(T([(28, top_y - 4), (ridge_x - 1.4, top_y + 6), (ridge_x + 6, top_y + 10), (60, top_y - 4)]))
    body.draw(lay, fill=stone)

    def planes(layer):
        right.draw(layer, fill=shade(stone, 1.45))
        Poly(T([(ridge_x + 6.5, top_y + 14), (62, top_y + 8), (62, 99), (ridge_x + 7.5, 99)])).draw(layer, fill=shade(stone, 2.1))
        top_f.draw(layer, fill=lit(stone, 0.7))
        Poly(T([(27, top_y), (31.8, top_y + 10), (31.2, 99), (27, 99)])).draw(layer, fill=lit(stone, 0.45))
        Poly(T([(27, 90), (62, 90), (62, 99), (27, 99)])).draw(layer, fill=shade(stone, 0.6))
    clipped(lay, body, planes)
    stroke(lay, T(ridge[:3]), 0.6, shade(stone, 1.8))
    # what the weather has done to it
    cracks = (([(34, 52), (36, 58), (34.6, 64)], [(45.6, 70), (44, 76), (45.4, 82)]),
              ([(35, 54), (37, 60), (35.6, 66)], [(45.6, 74), (44.4, 80)]),
              ([(46.4, 50), (45, 56), (46.6, 62)],),
              ([(35.4, 78), (37, 84), (35.6, 90)],))[f]
    for pts in cracks:
        _crack2(lay, T(pts), stone, 0.7)
    for (x, y, fl) in (((31.0, 66, 1), (49.4, 56, -1)), ((31.6, 70, 1),), ((29.8, 50, 1), (50.6, 72, -1)), ((31.2, 62, 1),))[f]:
        _chip(lay, *T([(x, y)])[0], 1.0, stone, fl)
    if f == 2:      # lichen, and moss at its foot
        def growth(layer):
            for (x, y, k, col) in ((33.5, 45, 1.0, (222, 188, 96)), (44.5, 67, 1.0, (166, 194, 140)), (32.5, 74, 0.8, (166, 194, 140)),
                                   (43.5, 39, 0.7, (222, 188, 96))):
                blob(layer, [_scalloped(x, y, 4.4 * k, 4.8 * k, n=5, depth=0.25), _scalloped(x + 2.8 * k, y + 4.4 * k, 2.8 * k, 3.0 * k,
                                                                                            n=4, depth=0.25)],
                     col, sh=(0.6, 0.6), lw=0.45, line_color=shade(col, 1.4))
        clipped(lay, body, growth)
        _moss_on(lay, [Ell(30, 95.5, 5.4, 2.8), Ell(49.6, 96, 4.6, 2.5), Ell(35.4, 97.4, 3.4, 2.0)], (118, 176, 96))
    elif f == 3:    # a spiral cut into it
        cx, cy = 39.0, 46.0
        pts = [(cx + math.cos(i * 0.42) * (0.6 + i * 0.21), cy + math.sin(i * 0.42) * (0.6 + i * 0.21) * 1.08) for i in range(34)]
        stroke(lay, pts, 1.2, shade(stone, 2.0))
        stroke(lay, [(p[0] + 0.7, p[1] + 0.8) for p in pts[6:]], 0.55, lit(stone, 0.9))
    if f in (0, 3):     # a little cairn of pebbles left at its foot
        cx = (52.6, 26.6)[f == 3]
        for (dx, dy, rx, ry, c) in ((0, 0, 3.6, 2.4, shade(stone, 0.4)), (0.4, -3.2, 2.8, 1.9, lit(stone, 0.1)),
                                    (-0.2, -5.8, 1.9, 1.4, shade(stone, 0.2))):
            cel(lay, Ell(cx + dx, 96.4 + dy, rx, ry), c, sh=(0.6, 0.5), hi=(0.4, 0.4), hi_tone=lit(c, 0.6), line_color=ink(c), lw=0.5)
    _done(d, lay, line, 1.2)


# ---------------------------------------------------------------------------
# The MMO's buildings (94-105): the step before a marked building's door, which is where stepping
# in takes you inside; the floors inside (boards, a rug); the sign beside the door that says whose
# it is; and what stands inside a tavern, a shop and a bank
# ---------------------------------------------------------------------------

DOORSTEP = (230, 164, 104)
BRASS = (246, 198, 86)
OAK = (198, 136, 86)
RUG_RED = (190, 54, 62)
RUG_GOLD = (232, 178, 80)
RUG_BLUE = (54, 72, 146)
SIGN_POST = (112, 74, 50)
INN_GREEN = (52, 150, 84)
SHOP_BLUE = (58, 108, 214)
BANK_PURPLE = (130, 72, 190)
BEER = (250, 176, 52)
FOAM = (255, 252, 240)
COIN = (252, 204, 72)
PEWTER = (150, 156, 178)


def _quad(u0, u1, v0, v1, h=0.0):
    """A rectangle lying on the cell's square (or at height h), as a polygon."""
    return Poly([iso(u0, v0, h), iso(u1, v0, h), iso(u1, v1, h), iso(u0, v1, h)])


def _threshold(d, f, r):
    """The step before a marked building's door, which is where stepping in takes you inside: a
    worn slab of warm sandstone a cell, a strip of brass let into its edge and a red mat on it, so
    a few cells of it read as a doorway from a screen away on any ground (cobbles, snow, sand, a
    deck, boards); the game lights it warm besides (TerrainPainter). Built in pieces, as
    flagstones are (GroundEdges takes no part)."""
    stone = DOORSTEP
    ground_fill(d, shade(stone, 1.6))
    g = 0.035
    _quad(g, 1 - g, g, 1 - g).draw(d, fill=stone)
    stroke(d, [iso(g + 0.02, 1 - g - 0.02), iso(g + 0.02, g + 0.02), iso(1 - g - 0.02, g + 0.02)], 0.8, lit(stone, 0.7))
    b = 0.1
    stroke(d, [iso(b, b), iso(1 - b, b), iso(1 - b, 1 - b), iso(b, 1 - b), iso(b, b)], 1.5, BRASS)
    stroke(d, [iso(b + 0.02, 1 - b), iso(b + 0.02, b + 0.02), iso(1 - b, b + 0.02)], 0.5, lit(BRASS, 1.2))
    # the mat, its border woven in gold
    mat = (196, 58, 58)
    m = 0.24
    _quad(m, 1 - m, m, 1 - m).draw(d, fill=shade(mat, 0.4))
    _quad(m + 0.03, 1 - m - 0.03, m + 0.03, 1 - m - 0.03).draw(d, fill=mat)
    k = m + 0.07
    stroke(d, [iso(k, k), iso(1 - k, k), iso(1 - k, 1 - k), iso(k, 1 - k), iso(k, k)], 0.9, (250, 206, 96))
    for i in range(1, 5):
        u = k + (1 - 2 * k) * i / 5.0
        stroke(d, [iso(u, k + 0.04), iso(u, 1 - k - 0.04)], 0.5, shade(mat, 0.5))


def _floorboards(d, f, r):
    """The wooden floor inside a tavern or a shop: oak boards in the rows a farm's fields have, three to a cell along
    world x, butted tight end to end (a boardwalk's boards lie apart over the water, a dark gap between each two), so
    a floor of any shape is one floor. A row's line is the same in every cell; a board ends in one row of a cell in two,
    never in the same place; each board a tone of its own and its grain in long faint lines, a knot here and there.
    Nothing on it is much darker or lighter than the wood, so a floor of it stays quiet under the tables and everyone
    on it (an end in every row of every cell was a brick pavement)."""
    ground_fill(d, OAK)
    joint = shade(OAK, 0.95)
    ends = (((0, 0.62),), ((1, 0.3), (2, 0.82)), ((2, 0.45),), ((0, 0.2), (1, 0.7)))[f]
    # between two ends a board a shade off its row's
    for (j, u) in ends:
        v0, v1 = j / float(FIELD_ROWS) + 0.012, (j + 1) / float(FIELD_ROWS) - 0.012
        a, b = (u, 1.0) if (j + f) % 2 else (0.0, u)
        Poly([iso(a, v0), iso(b, v0), iso(b, v1), iso(a, v1)]).draw(d, fill=mix(OAK, shade(OAK, 1.0), 0.18))
    for j in range(FIELD_ROWS):
        v0, v1 = j / float(FIELD_ROWS), (j + 1) / float(FIELD_ROWS)
        for (gv, a0, a1) in ((0.34, 0.08 + 0.1 * ((j + f) % 3), 0.5), (0.66, 0.42, 0.9 - 0.08 * ((j + f) % 2))):
            vv = v0 + (v1 - v0) * gv
            stroke(d, [iso(a0, vv), iso((a0 + a1) / 2.0, vv + 0.01), iso(a1, vv)], 0.55, shade(OAK, 0.22))
    for j in range(-1, FIELD_ROWS + 1):
        v0 = j / float(FIELD_ROWS)
        stroke(d, _row_pts(v0), 0.85, joint)
        stroke(d, _row_pts(v0 + 0.028), 0.7, lit(OAK, 0.25))
    for (j, u) in ends:
        v0, v1 = j / float(FIELD_ROWS), (j + 1) / float(FIELD_ROWS)
        stroke(d, [iso(u, v0 + 0.012), iso(u, v1 - 0.012)], 0.75, joint)
    for (j, u) in (((1, 0.3),), ((0, 0.62),), ((0, 0.25),), ((2, 0.42),))[f]:
        x, y = iso(u, (j + 0.5) / float(FIELD_ROWS))
        Ell(x, y, 1.8, 0.85).draw(d, fill=shade(OAK, 0.35))
        Ell(x - 0.3, y - 0.1, 0.8, 0.4).draw(d, fill=shade(OAK, 0.7))


def _rug(d, f, r):
    """A woven carpet, deep red, for a bank's or a tavern's floor: each cell a panel of it, a band
    of gold on the cell's edge (half in each of two cells, so a rectangle of it is one rug in
    panels with its own gold border round it, where an inset border made each cell a mat of its
    own) and a medallion in the middle. All four variants are one panel: a carpet's pattern
    repeats."""
    ground_fill(d, RUG_GOLD)
    g = 0.045
    _quad(g, 1 - g, g, 1 - g).draw(d, fill=shade(RUG_RED, 0.6))
    g = 0.07
    _quad(g, 1 - g, g, 1 - g).draw(d, fill=RUG_RED)
    # the medallion: a square of blue edged in gold, square with the panel, a gold heart in it
    c = 0.5
    for (s_, col) in ((0.2, shade(RUG_GOLD, 0.3)), (0.175, RUG_BLUE), (0.075, RUG_GOLD), (0.035, RUG_RED)):
        _quad(c - s_, c + s_, c - s_, c + s_).draw(d, fill=col)
    for (du, dv) in ((0.125, 0.125), (-0.125, -0.125), (0.125, -0.125), (-0.125, 0.125)):
        x, y = iso(c + du, c + dv)
        Ell(x, y, 1.3, 0.75).draw(d, fill=RUG_GOLD)
    # quarter rosettes at the corners, which four cells make whole
    for (u, v) in ((0, 0), (1, 0), (0, 1), (1, 1)):
        for (s_, col) in ((0.1, RUG_GOLD), (0.06, RUG_BLUE)):
            _quad(u - s_, u + s_, v - s_, v + s_).draw(d, fill=col)


def _sign(d, f, board, icon):
    """A sign standing beside a marked building's door: a post on a stone foot, an iron arm from its head, and a big board
    hung from it, bright, rimmed in gold and painted with what is done inside (icon(d, cx, cy, k): the tavern's tankard,
    the shop's sack, the bank's coins), to be told from across the screen. The three are one family: only the board's
    colour and its picture differ. Two of the four stand the other way round; one has ivy up its post, one a lamp under
    its arm. The post's grain and the gold's glint, the whole inked round heavier."""
    lay = d.sub()
    _sign_parts(lay, f, board, icon, d)
    way = 1 if f in (0, 2) else -1
    px = 40 + (20.5 - 40) * way
    _grain(lay, (px - 0.6, 90.0), (px - 0.4, 30.0), shade(SIGN_POST, 0.8), 0.3, 0.4, 6)
    _grain(lay, (px + 0.9, 86.0), (px + 1.0, 40.0), lit(SIGN_POST, 0.4), 0.3, 0.35, 5)
    bx0 = 25.0 if way > 0 else 80 - 67.0
    _done(d, lay, ink(shade(SIGN_POST, 0.6)), 1.05, rim=1.6)
    if f == 2:      # ivy up the post
        ivy = (92, 170, 92)
        stroke(d, [(px - 1.4, 92), (px + 1.6, 84), (px - 1.4, 77), (px + 1.4, 71)], 0.8, shade(ivy, 1.2))
        for (dx, y, a) in ((1.4, 87, -20), (-1.4, 81, 200), (1.4, 76, -20), (-1.4, 72, 200)):
            leaf(d, px + dx, y, a if way > 0 else 180 - a, 5.0, 3.2, ivy, vein=False)
    _glint(d, bx0 + 3.0, 35.2, 0.8)
    if f == 3:
        lx = 40 + (71.5 - 40) * way
        _warmth(d, lx, 38.0, 7.0, (255, 200, 110), 0.55)


def _tankard_icon(d, cx, cy, k=1.0):
    """A tankard of beer, its foam heaped over the brim and running down the side."""
    def P(pts):
        return Poly([(cx + x * k, cy + y * k) for (x, y) in pts])

    def A(x, y, rx, ry, a0, a1, n=10):
        return arc_pts(cx + x * k, cy + y * k, rx * k, ry * k, a0, a1, n)
    stroke(d, A(4.6, 2.4, 5.2, 5.4, -80, 80), 3.4 * k, ink(BEER))
    stroke(d, A(4.6, 2.4, 5.2, 5.4, -80, 80), 1.8 * k, BEER)
    cel(d, P([(-7.2, -5), (4.8, -5), (4.2, 10), (-6.6, 10)]), BEER, sh=(2.2 * k, 0.0), lw=1.1)
    for y in (-1.0, 7.0):
        stroke(d, [(cx - 6.9 * k, cy + y * k), (cx + 4.5 * k, cy + y * k)], 1.0 * k, shade(BEER, 1.1))
    stroke(d, [(cx - 4.6 * k, cy - 0.2 * k), (cx - 4.6 * k, cy + 5.8 * k)], 1.0 * k, lit(BEER, 1.4))
    blob(d, [Poly(A(-5.6, -6.2, 3.4, 3.0, 0, 360, 16)[:-1]), Poly(A(-1.4, -8.0, 4.0, 3.6, 0, 360, 16)[:-1]),
             Poly(A(3.2, -6.4, 3.4, 3.0, 0, 360, 16)[:-1]), Poly(A(-6.0, -2.8, 1.8, 2.8, 0, 360, 12)[:-1])],
         FOAM, sh=(0.8 * k, 0.8 * k), tone=(222, 226, 236), lw=0.9)
    Ell(cx - 2.6 * k, cy - 9.0 * k, 1.2 * k, 0.9 * k).draw(d, fill=(255, 255, 255))


def _sack_icon(d, cx, cy, k=1.0):
    """A sack of goods, tied at the neck, a loaf and an apple standing out of its mouth: a shop's,
    not a purse (that would be the bank's)."""
    burlap = (236, 202, 140)

    def E(x, y, rx, ry):
        return Ell(cx + x * k, cy + y * k, rx * k, ry * k)

    def P(pts):
        return Poly([(cx + x * k, cy + y * k) for (x, y) in pts])
    # what stands out of it, behind its mouth: a long loaf, leaning, and an apple with its leaf
    cel(d, Poly(xform([(-2.2 * k, 0), (-2.0 * k, -9.0 * k), (0, -11.0 * k), (2.0 * k, -9.0 * k), (2.2 * k, 0)], cx - 2.4 * k,
                      cy - 3.0 * k, -14)), (232, 164, 84), sh=(0.8 * k, 0.0), lw=0.9)
    for t in (-4.0, -7.0):
        x0, y0 = xform([(-1.4 * k, t * k)], cx - 2.4 * k, cy - 3.0 * k, -14)[0]
        x1, y1 = xform([(1.4 * k, t * k - 1.0 * k)], cx - 2.4 * k, cy - 3.0 * k, -14)[0]
        stroke(d, [(x0, y0), (x1, y1)], 0.7 * k, (250, 214, 150))
    cel(d, E(3.2, -6.0, 3.2, 3.0), (226, 56, 60), sh=(0.8 * k, 0.6 * k), lw=0.9)
    Ell(cx + 2.2 * k, cy - 6.8 * k, 0.9 * k, 0.8 * k).draw(d, fill=(255, 150, 150))
    leaf(d, cx + 3.6 * k, cy - 8.6 * k, -40, 3.6 * k, 2.2 * k, (110, 190, 80), vein=False)
    blob(d, [E(0, 4.0, 9.6, 7.4), RRect(cx - 7.8 * k, cy + 1.5 * k, cx + 7.8 * k, cy + 10.8 * k, 3.2 * k),
             P([(-3.4, -3.4), (3.4, -3.4), (6.8, -6.4), (-6.8, -6.4)])],
         burlap, sh=(1.6 * k, 0.8 * k), lw=1.1 * PROP_INK)
    stroke(d, [(cx - 4.0 * k, cy - 3.2 * k), (cx + 4.0 * k, cy - 3.2 * k)], 1.6 * k, (204, 56, 56))
    stroke(d, [(cx + 3.6 * k, cy - 2.8 * k), (cx + 5.6 * k, cy - 0.2 * k)], 1.0 * k, (204, 56, 56))
    # a patch sewn on it
    cel(d, P([(-5.4, 3.2), (-1.0, 2.6), (-0.6, 7.0), (-5.0, 7.6)]), shade(burlap, 0.5), sh=None, line_color=shade(burlap, 1.6),
        lw=0.6)
    stroke(d, [(cx + 2.6 * k, cy + 3.0 * k), (cx + 4.4 * k, cy + 5.2 * k)], 0.7 * k, shade(burlap, 1.6))


def _coin_stack(d, x, y, n, rx=4.4, ry=1.7, step=2.3, col=COIN):
    """A stack of n gold coins standing on (x, y), its top coin's face showing."""
    for i in range(n):
        yy = y - i * step
        cel(d, Poly(arc_pts(x, yy, rx, ry, 0, 180, 10) + arc_pts(x, yy - step, rx, ry, 180, 0, 10)), shade(col, 0.5), sh=None,
            line_color=ink(col), lw=0.8)
        stroke(d, [(x - rx + 0.8, yy - step * 0.5), (x + rx - 0.8, yy - step * 0.5)], 0.4, shade(col, 1.2))
    top_y = y - n * step
    cel(d, Ell(x, top_y, rx, ry), col, sh=None, lw=0.8)
    Ell(x - rx * 0.3, top_y - ry * 0.2, rx * 0.4, ry * 0.4).draw(d, fill=lit(col, 1.0))


def _coins_icon(d, cx, cy, k=1.0):
    """Stacks of gold coins and one standing up in front of them, a glint on it."""
    _coin_stack(d, cx - 5.4 * k, cy + 7.2 * k, 4, rx=4.6 * k, ry=1.8 * k, step=2.3 * k)
    _coin_stack(d, cx + 4.6 * k, cy + 7.6 * k, 6, rx=4.6 * k, ry=1.8 * k, step=2.3 * k)
    cel(d, Ell(cx - 1.0 * k, cy + 4.0 * k, 5.4 * k, 5.6 * k), COIN, sh=(1.2 * k, 0.0), lw=1.0)
    cel(d, Ell(cx - 1.0 * k, cy + 4.0 * k, 3.4 * k, 3.6 * k), lit(COIN, 0.5), sh=None, line_color=shade(COIN, 1.2), lw=0.6)
    sparkle(d, cx + 6.2 * k, cy - 8.4 * k, 2.8 * k, (255, 255, 255))


def _tavern_sign(d, f, r):
    _sign(d, f, INN_GREEN, _tankard_icon)


def _shop_sign(d, f, r):
    _sign(d, f, SHOP_BLUE, lambda d_, x, y, k: _sack_icon(d_, x, y - 0.6, k * 0.86))


def _bank_sign(d, f, r):
    _sign(d, f, BANK_PURPLE, _coins_icon)


def _mug(d, x, y, k=1.0, col=PEWTER, beer=True):
    """A tankard standing on (x, y), its handle to the right."""
    stroke(d, arc_pts(x + 2.6 * k, y - 3.6 * k, 2.2 * k, 2.4 * k, -80, 80, 8), 1.0 * k, ink(col))
    cel(d, Poly([(x - 2.6 * k, y - 7 * k), (x + 2.6 * k, y - 7 * k), (x + 2.4 * k, y), (x - 2.4 * k, y)]), col, sh=(0.9 * k, 0.0),
        lw=0.8)
    if beer:
        blob(d, [Ell(x - 1.2 * k, y - 7.4 * k, 1.8 * k, 1.4 * k), Ell(x + 1.2 * k, y - 7.6 * k, 1.8 * k, 1.5 * k)], FOAM,
             sh=None, lw=0.6 * PROP_INK)


def _plate(d, x, y, k=1.0):
    cel(d, Ell(x, y, 4.4 * k, 1.9 * k), (240, 238, 246), sh=None, lw=0.7)
    Ell(x, y + 0.1, 2.8 * k, 1.1 * k).draw(d, fill=(214, 214, 228))


def _candle(d, x, y, k=1.0):
    cel(d, Ell(x, y, 2.6 * k, 1.1 * k), (196, 160, 90), sh=None, lw=0.7)
    cel(d, RRect(x - 1.1 * k, y - 6.4 * k, x + 1.1 * k, y, 0.4), (250, 240, 214), sh=(0.5, 0.0), lw=0.7)
    flame(d, x, y - 6.4 * k, 3.0 * k, 5.4 * k, colors=TILE_FIRE)


def _stool(d, x, y, col, k=1.0):
    """A three-legged stool standing on (x, y), its round seat seen from a little above."""
    for (dx, dy) in ((-3.4, 0.0), (3.4, 0.0), (0.0, 1.6)):
        stroke(d, [(x + dx * 0.55 * k, y - 9 * k), (x + dx * k, y + dy * k)], 1.3 * k, shade(col, 0.8))
    cel(d, Poly(arc_pts(x, y - 9 * k, 5.4 * k, 2.4 * k, 0, 180, 10) + arc_pts(x, y - 10.8 * k, 5.4 * k, 2.4 * k, 180, 0, 10)),
        shade(col, 0.6), sh=None, lw=0.9)
    cel(d, Ell(x, y - 10.8 * k, 5.4 * k, 2.4 * k), lit(col, 0.3), sh=None, lw=0.9)


def _round_table(d, cx, top_y, rx, ry, col, foot_y=95.0):
    """A round table on one turned leg and a cross of feet: its top, its edge, seen from a little above."""
    leg = shade(col, 0.5)
    cel(d, Limb([(cx - 9, foot_y + 0.5), (cx, foot_y - 3)], [1.6, 1.6]), leg, sh=None, lw=0.9)
    cel(d, Limb([(cx + 9, foot_y + 0.5), (cx, foot_y - 3)], [1.6, 1.6]), leg, sh=None, lw=0.9)
    cel(d, Poly([(cx - 2.4, foot_y - 1), (cx - 1.8, top_y + 3), (cx + 1.8, top_y + 3), (cx + 2.4, foot_y - 1)]), leg, sh=(1.0, 0.0),
        lw=0.9)
    cel(d, Ell(cx, foot_y - 12, 3.2, 1.6), leg, sh=None, lw=0.8)
    cel(d, Poly(arc_pts(cx, top_y, rx, ry, 0, 180, 18) + arc_pts(cx, top_y - 3, rx, ry, 180, 0, 18)), shade(col, 0.7), sh=None,
        lw=1.1)
    cel(d, Ell(cx, top_y - 3, rx, ry), lit(col, 0.2), sh=None, hi=None, lw=1.1)
    stroke(d, arc_pts(cx, top_y - 3, rx - 3.0, ry - 1.6, 200, 330, 10), 0.6, lit(col, 0.8))
    return top_y - 3


def _table_parts(d, f, r, sd):
    """`_table`'s parts, each inked as before; it inks them round whole and finishes them. Its shadow goes on `sd`."""
    wood = (184, 124, 76)
    seat = (170, 114, 70)
    if f == 3:
        shadow(sd, 40, 95, 26, 9)
        _stool(d, 15, 92.5, seat, 0.95)
        _stool(d, 40, 81, seat, 0.9)
        _stool(d, 65, 92.5, seat, 0.95)
        leg = shade(wood, 0.5)
        for (u, v) in ((0.66, 0.36), (0.36, 0.66), (0.66, 0.66)):
            x, y0 = iso(u, v, 0)
            y1 = iso(u, v, 23)[1]
            cel(d, Poly([(x - 1.2, y0 + 0.6), (x - 1.2, y1), (x + 1.2, y1), (x + 1.2, y0 + 0.6)]), leg, sh=(0.6, 0.0), lw=0.8)
        Tp, L, R = _vbox(d, 0.3, 0.7, 0.3, 0.7, 23, 27, wood)
        x, y = Tp(0.34, 0.42)
        _mug(d, x, y + 1, 0.9)
        x, y = Tp(0.72, 0.6)
        _plate(d, x, y, 0.8)
        cel(d, Ell(x, y - 0.4, 2.0, 1.1), (236, 170, 90), sh=None, lw=0.6)
        _stool(d, 30, 103, seat, 0.95)
        return
    shadow(sd, 40, 95, 26, 9)
    if f in (0, 2):
        _stool(d, 15, 92.5, seat, 0.95)
    top = _round_table(d, 40, 70.0, 22.0, 10.0, wood)
    if f == 0:
        _mug(d, 31, top + 1.5, 1.05)
        _mug(d, 44, top - 3.5, 1.0)
        _mug(d, 48, top + 4.0, 1.05, col=(196, 146, 86))
        stroke(d, arc_pts(36, top + 4.5, 3.0, 1.0, 20, 160, 6), 0.7, (232, 210, 150))
    elif f == 1:
        _plate(d, 30, top + 1.0)
        _plate(d, 50, top + 1.4)
        cel(d, Ell(30, top - 0.2, 2.4, 1.4), (226, 150, 76), sh=(0.5, 0.4), lw=0.7)   # a bun
        cel(d, Ell(50.6, top + 0.4, 2.8, 1.3), (232, 96, 80), sh=(0.5, 0.4), lw=0.7)  # an apple's half
        _candle(d, 40, top - 1.8, 1.1)
    elif f == 2:
        for (x, y, a, col) in ((33, top + 1, -14, (250, 248, 240)), (37.5, top + 3.2, 10, (250, 248, 240)), (45, top - 1.6, -4, (220, 72, 72))):
            cel(d, Poly(xform([(-2.4, -1.5), (2.4, -1.5), (2.4, 1.5), (-2.4, 1.5)], x, y, a)), col, sh=None, lw=0.6)
            Ell(x, y, 0.7, 0.6).draw(d, fill=(214, 58, 58) if col[1] > 200 else (250, 240, 230))
        _coin_stack(d, 50, top + 2.4, 3, rx=2.6, ry=1.0, step=1.3)
        _coin_stack(d, 27, top - 0.4, 2, rx=2.6, ry=1.0, step=1.3)
        cel(d, Ell(41.5, top + 5.2, 2.6, 1.0), COIN, sh=None, lw=0.6)
    if f in (0, 2):
        _stool(d, 65, 93, seat, 0.95)
    if f == 1:
        _stool(d, 62, 93.5, seat, 0.95)


def _barrel_prop_parts(d, f, r, sd):
    """`_barrel_prop`'s parts, each inked as before; it inks them round whole and finishes them. Its shadow goes on `sd`."""
    oak = (184, 124, 72)
    if f == 0:
        shadow(sd, 40, 95, 17, 6.5)
        _barrel(d, 40, 95, 15.5, 36, oak)
    elif f == 1:
        shadow(sd, 40, 96, 26, 8.5)
        _barrel(d, 31, 91, 13.0, 32, shade(oak, 0.2))
        _barrel(d, 50, 99, 12.0, 28, lit(oak, 0.2))
    elif f == 2:
        shadow(sd, 40, 96, 26, 8)
        trestle = (150, 104, 66)
        for x in (28, 54):
            stroke(d, [(x - 5, 97), (x + 4, 76)], 2.2, ink(trestle))
            stroke(d, [(x - 5, 97), (x + 4, 76)], 1.4, trestle)
            stroke(d, [(x + 5, 97), (x - 4, 76)], 2.2, ink(trestle))
            stroke(d, [(x + 5, 97), (x - 4, 76)], 1.4, trestle)
        _keg(d, 42, 68, 30.0, 12.5, 32.0, oak)
        # its tap, a mug under it
        cel(d, Poly([(24.6, 70.5), (20.6, 70.5), (20.6, 72.6), (24.6, 72.6)]), (200, 170, 90), sh=None, lw=0.8)
        cel(d, Poly([(20.0, 70.0), (21.8, 70.0), (21.8, 76.0), (20.0, 76.0)]), (200, 170, 90), sh=None, lw=0.8)
        cel(d, RRect(21.2, 66.4, 23.6, 70.6, 0.6), (200, 60, 60), sh=None, lw=0.7)
        _mug(d, 21.2, 92, 1.1, beer=False)
    else:
        shadow(sd, 40, 95, 17, 6.5)
        _barrel(d, 40, 95, 15.0, 33, oak)
        _mug(d, 37.5, 63.2, 1.15)
        cel(d, Ell(45.6, 62.6, 2.4, 1.0), (196, 150, 90), sh=None, lw=0.6)


def _shelf_parts(d, f, r, sd):
    """`_shelf`'s parts, each inked as before; it inks them round whole and finishes them. Its shadow goes on `sd`."""
    wood = (150, 100, 64)
    # as near its cell's edges as a prop may come: a pixel or two short of its diamond's corners
    u0, u1, v0, v1 = 0.085, 0.915, 0.085, 0.915
    z1 = SHELF_H
    Tp, L, R = _vbox(d, u0, u1, v0, v1, 0, z1, wood)
    shelves = (0.3, 0.55, 0.8, 0.985)
    for (fn, dim) in ((L, False), (R, True)):
        face = shade(wood, 0.2 if not dim else 1.3)
        # the back of the case, seen through its open front, and the posts at its ends
        Poly([fn(0.06, 0.07), fn(0.94, 0.07), fn(0.94, 0.985), fn(0.06, 0.985)]).draw(d, fill=shade(face, 1.0))
        for i, t in enumerate(shelves):
            stroke(d, [fn(0.06, t), fn(0.94, t)], 1.8, lit(face, 0.3))
            stroke(d, [fn(0.06, t + 0.012), fn(0.94, t + 0.012)], 0.5, shade(face, 0.7))
            for k in range(4):
                x, y = fn(0.16 + 0.68 * k / 3.0, t)
                _shelf_goods(d, f, x, y - 0.4, i, k, dim)
        for s_ in (0.0, 0.94):
            Poly([fn(s_, 0.0), fn(s_ + 0.06, 0.0), fn(s_ + 0.06, 1.0), fn(s_, 1.0)]).draw(d, fill=face)
        Poly([fn(0.0, 0.0), fn(1.0, 0.0), fn(1.0, 0.07), fn(0.0, 0.07)]).draw(d, fill=face)
        stroke(d, [fn(0.06, 0.07), fn(0.06, 0.985)], 0.6, shade(face, 1.2))
        stroke(d, [fn(0.0, 0.07), fn(1.0, 0.07)], 0.6, shade(face, 1.2))
    # a cornice round its top
    stroke(d, [Tp(0.03, 0.97), Tp(0.97, 0.97), Tp(0.97, 0.03)], 1.0, lit(wood, 0.9))
    line = ink(wood)
    A, B, C, D = iso(u0, v1, z1), iso(u1, v1, z1), iso(u1, v0, z1), iso(u0, v0, z1)
    A0, B0, C0 = iso(u0, v1, 0), iso(u1, v1, 0), iso(u1, v0, 0)
    Poly([A, D, C, C0, B0, A0]).draw(d, fill=None, outline=line, width=1.1)
    for seg in ([A, B], [B, C], [B, B0]):
        stroke(d, seg, 0.8, line)


def _strongbox_parts(d, f, r, sd):
    """`_strongbox`'s parts, each inked as before; it inks them round whole and finishes them. Its shadow goes on `sd`."""
    iron = (88, 92, 120)
    wood = (150, 92, 58)
    if f == 0:
        shadow(sd, 40, 95, 22, 7.5)
        Tp, L, R = _vbox(d, 0.2, 0.8, 0.3, 0.7, 0, 22, wood)
        # its lid, a little proud of it
        Tp, L2, R2 = _vbox(d, 0.18, 0.82, 0.28, 0.72, 22, 28, lit(wood, 0.2))
        for fn in (L, R):
            for s in (0.12, 0.88):
                Poly([fn(s - 0.05, 0.0), fn(s + 0.05, 0.0), fn(s + 0.05, 1.0), fn(s - 0.05, 1.0)]).draw(d, fill=iron)
        for fn in (L2, R2):
            for s in (0.12, 0.88):
                Poly([fn(s - 0.05, 0.0), fn(s + 0.05, 0.0), fn(s + 0.05, 1.0), fn(s - 0.05, 1.0)]).draw(d, fill=iron)
        for s in (0.12, 0.88):
            stroke(d, [Tp(s, 0.0), Tp(s, 1.0)], 1.6, lit(iron, 0.4))
        x, y = L(0.5, 0.0)
        cel(d, RRect(x - 3.2, y - 0.6, x + 3.2, y + 6.4, 1.2), GOLD, sh=(0.8, 0.0), lw=0.9)
        stroke(d, arc_pts(x, y - 0.6, 2.0, 2.6, 180, 360, 8), 1.0, ink(GOLD))
        Ell(x, y + 3.0, 0.8, 1.0).draw(d, fill=ink(GOLD))
    elif f == 1:
        shadow(sd, 40, 95, 21, 7.5)
        Tp, L, R = _vbox(d, 0.24, 0.76, 0.28, 0.72, 0, 48, iron, tones=(0.1, 1.3))
        Poly([L(0.12, 0.1), L(0.88, 0.1), L(0.88, 0.86), L(0.12, 0.86)]).draw(d, fill=lit(iron, 0.2))
        stroke(d, [L(0.12, 0.86), L(0.12, 0.1), L(0.88, 0.1)], 0.8, lit(iron, 0.8))
        stroke(d, [L(0.88, 0.1), L(0.88, 0.86), L(0.12, 0.86)], 0.8, shade(iron, 1.4))
        x, y = L(0.5, 0.42)
        cel(d, Ell(x, y, 5.0, 5.4), (200, 202, 216), sh=(1.0, 0.8), lw=0.9)
        for a in range(0, 360, 45):
            stroke(d, [(x + 3.0 * math.cos(math.radians(a)), y + 3.2 * math.sin(math.radians(a))),
                       (x + 4.2 * math.cos(math.radians(a)), y + 4.5 * math.sin(math.radians(a)))], 0.5, (90, 92, 110))
        cel(d, Ell(x, y, 1.6, 1.6), GOLD, sh=None, lw=0.7)
        x, y = L(0.78, 0.6)
        stroke(d, [(x, y - 3), (x, y + 4)], 1.6, GOLD)
        for s in (0.06, 0.94):
            x, y = L(s, 0.2)
            Ell(x, y, 0.9, 0.9).draw(d, fill=lit(iron, 1.0))
            x, y = L(s, 0.8)
            Ell(x, y, 0.9, 0.9).draw(d, fill=lit(iron, 1.0))
    elif f == 2:
        shadow(sd, 40, 96, 26, 8.5)
        burlap = (218, 190, 136)
        _sack(d, 30, 93, 21, 27, burlap, lean=-1.0)
        _sack(d, 50, 94, 19, 24, shade(burlap, 0.3), lean=1.5)
        for (x, y) in ((30, 83), (50, 85.5)):
            cel(d, Ell(x, y, 4.0, 4.0), COIN, sh=(0.9, 0.0), lw=0.8)
            cel(d, Ell(x, y, 2.2, 2.2), lit(COIN, 0.5), sh=None, line_color=shade(COIN, 1.2), lw=0.5)
        for (x, y, n) in ((40, 101, 3), (47, 100.5, 1), (33.5, 100, 2)):
            _coin_stack(d, x, y, n, rx=3.4, ry=1.3, step=1.6)
        cel(d, Ell(56.5, 101, 3.4, 1.3), COIN, sh=None, lw=0.6)
    else:
        shadow(sd, 40, 96, 24, 8)
        stone = (176, 178, 192)
        _vbox(d, 0.18, 0.82, 0.3, 0.74, 0, 6, shade(stone, 0.4))
        Tp, L, R = _vbox(d, 0.22, 0.78, 0.34, 0.7, 6, 50, stone)
        _stone_courses(d, L, 4, stone, seed=31)
        _stone_courses(d, R, 4, shade(stone, 1.3), seed=32)
        x, y = L(0.5, 0.48)
        door = (150, 154, 176)
        cel(d, Ell(x, y, 10.4, 11.4), shade(door, 0.6), sh=None, lw=1.1)
        cel(d, Ell(x - 0.6, y - 0.4, 9.0, 10.0), door, sh=(1.6, 1.2), lw=0.9)
        for a in range(0, 360, 60):
            stroke(d, [(x - 0.6, y - 0.4), (x - 0.6 + 6.2 * math.cos(math.radians(a)), y - 0.4 + 6.8 * math.sin(math.radians(a)))],
                   1.3, GOLD)
        cel(d, Ell(x - 0.6, y - 0.4, 2.2, 2.4), GOLD, sh=None, lw=0.8)
        for a in range(0, 360, 40):
            Ell(x - 0.6 + 8.0 * math.cos(math.radians(a)), y - 0.4 + 8.8 * math.sin(math.radians(a)), 0.7, 0.7).draw(
                d, fill=lit(door, 1.0))


def _sign_parts(d, f, board, icon, sd):
    """`_sign`'s parts, each inked as before; it inks them round whole and finishes them. Its shadow goes on `sd`."""
    way = 1 if f in (0, 2) else -1

    def X(x):
        return 40 + (x - 40) * way
    post = SIGN_POST
    iron = IRON
    shadow(sd, 40, 95, 17, 5.5)
    px = X(20.5)
    cel(d, RRect(px - 5.8, 91.5, px + 5.8, 97, 1.6), (164, 166, 182), sh=(1.4, 0.0), lw=1.0)
    cel(d, Poly([(px - 2.1, 93), (px - 1.8, 23), (px + 1.8, 23), (px + 2.1, 93)]), post, sh=(1.1, 0.0), lw=1.0)
    cel(d, Ell(px, 20.8, 2.6, 2.6), GOLD, sh=(0.8, 0.8), lw=0.9)
    # the arm, its brace and its curl
    ay = 28.0
    stroke(d, [(X(21), ay), (X(70), ay)], 2.0, iron)
    stroke(d, [(X(22), 44), (X(40), ay + 0.5)], 1.2, iron)
    stroke(d, arc_pts(X(26.5), ay + 5.0, 3.2, 3.2, 0, 300, 10) if way > 0 else arc_pts(X(26.5), ay + 5.0, 3.2, 3.2, 180, -120, 10),
           0.9, iron)
    cel(d, Ell(X(70), ay, 1.7, 1.7), iron, sh=None, lw=0.8)
    # the board on its two rings
    bx0, bx1, by0, by1 = 25.0, 67.0, 33.0, 71.0
    if way < 0:
        bx0, bx1 = 80 - bx1, 80 - bx0
    for x in (bx0 + 6, bx1 - 6):
        stroke(d, [(x, ay), (x, by0 + 1.5)], 0.8, iron)
        cel(d, Ell(x, by0 + 0.4, 1.5, 1.5), iron, sh=None, lw=0.7)
    # its thickness, then its face: a gold rim round the colour
    cel(d, RRect(bx0 + 1.8, by0 + 1.8, bx1 + 1.8, by1 + 1.8, 3.0), shade(board, 1.6), sh=None, lw=1.1)
    cel(d, RRect(bx0, by0, bx1, by1, 3.0), GOLD, sh=(1.2, 1.2), lw=1.2)
    cel(d, RRect(bx0 + 3.0, by0 + 3.0, bx1 - 3.0, by1 - 3.0, 1.6), board, sh=(2.0, 2.0), tone=shade(board, 0.5),
        line_color=shade(GOLD, 1.6), lw=0.7)
    stroke(d, [(bx0 + 4.6, by0 + 6.0), (bx0 + 4.6, by0 + 4.6), (bx0 + 9.0, by0 + 4.6)], 0.8, lit(board, 0.7))
    if f == 3:      # a lamp hung under the arm's end, past the board
        lx = X(71.5)
        stroke(d, [(X(70), ay + 1.0), (lx, ay + 6.0)], 0.7, iron)
        cel(d, Poly([(lx - 3, ay + 6.5), (lx + 3, ay + 6.5), (lx + 2.2, ay + 14), (lx - 2.2, ay + 14)]), CANDLE, sh=(1.0, 0.0),
            tone=(255, 176, 80), line_color=ink(iron), lw=0.9)
        cel(d, Poly([(lx - 4, ay + 7), (lx, ay + 4.2), (lx + 4, ay + 7)]), iron, sh=None, lw=0.8)
    icon(d, (bx0 + bx1) / 2.0 + 0.6, (by0 + by1) / 2.0 + 0.8, 1.4)


def _counter_parts(d, f, r):
    """`_counter`'s parts, each inked as before (a block's way: no ring round it whole)."""
    wood, top_col = COUNTER_WOOD, COUNTER_TOP
    v0, v1 = COUNTER_V
    z1 = COUNTER_H
    line = ink(wood)
    # the shadow it casts forward, a band the length of the cell
    Poly([iso(0, v1, 0), iso(1, v1, 0), iso(1, v1 + 0.08, 0), iso(0, v1 + 0.08, 0)]).draw(d, fill=SHADOW + (60,))
    A, B, C, D = iso(0, v1, z1), iso(1, v1, z1), iso(1, v0, z1), iso(0, v0, z1)
    A0, B0, C0 = iso(0, v1, 0), iso(1, v1, 0), iso(1, v0, 0)

    def L(s, t):
        return iso(s, v1, z1 - t * z1)

    def Tp(s, t):
        return iso(s, v0 + t * (v1 - v0), z1)
    Poly([A, B, B0, A0]).draw(d, fill=shade(wood, 0.2))
    Poly([B, C, C0, B0]).draw(d, fill=shade(wood, 1.3))
    # its panels: a rail under the top, a plinth along the floor, a stile every quarter cell
    face = shade(wood, 0.2)
    Poly([L(0, 0.0), L(1, 0.0), L(1, 0.16), L(0, 0.16)]).draw(d, fill=shade(face, 0.6))
    Poly([L(0, 0.86), L(1, 0.86), L(1, 1.0), L(0, 1.0)]).draw(d, fill=shade(face, 0.6))
    for k in range(4):
        s0, s1 = k / 4.0 + 0.045, (k + 1) / 4.0 - 0.045
        Poly([L(s0, 0.25), L(s1, 0.25), L(s1, 0.78), L(s0, 0.78)]).draw(d, fill=shade(face, 0.35))
        stroke(d, [L(s0, 0.78), L(s0, 0.25), L(s1, 0.25)], 0.6, shade(face, 1.2))
        stroke(d, [L(s1, 0.25), L(s1, 0.78), L(s0, 0.78)], 0.6, lit(face, 0.5))
    stroke(d, [L(0, 0.16), L(1, 0.16)], 0.7, shade(face, 1.4))
    stroke(d, [L(0, 0.86), L(1, 0.86)], 0.7, shade(face, 1.4))
    # the top, overhanging a little toward the eye
    T = Poly([iso(0, v0 - 0.02, z1), iso(1, v0 - 0.02, z1), iso(1, v1 + 0.04, z1), iso(0, v1 + 0.04, z1)])
    lip = Poly([iso(0, v1 + 0.04, z1), iso(1, v1 + 0.04, z1), iso(1, v1 + 0.04, z1 - 3), iso(0, v1 + 0.04, z1 - 3)])
    lip.draw(d, fill=shade(top_col, 0.6))
    Poly([iso(1, v1 + 0.04, z1), iso(1, v0 - 0.02, z1), iso(1, v0 - 0.02, z1 - 3), iso(1, v1 + 0.04, z1 - 3)]).draw(
        d, fill=shade(top_col, 1.3))
    T.draw(d, fill=top_col)
    stroke(d, [iso(0, v0 + 0.05, z1), iso(1, v0 + 0.05, z1)], 0.6, lit(top_col, 0.6))
    # inked as a block where it meets nothing but its neighbours: its long edges and its right end
    stroke(d, [iso(0, v0 - 0.02, z1), iso(1, v0 - 0.02, z1)], 1.0, line)
    stroke(d, [iso(0, v1 + 0.04, z1), iso(1, v1 + 0.04, z1)], 0.8, line)
    stroke(d, [iso(0, v1 + 0.04, z1 - 3), iso(1, v1 + 0.04, z1 - 3)], 0.7, line)
    stroke(d, [A0, B0, C0], 1.1, line)
    stroke(d, [iso(1, v1 + 0.04, z1), iso(1, v0 - 0.02, z1), iso(1, v0 - 0.02, z1 - 3)], 1.0, line)
    stroke(d, [iso(1, v1 + 0.04, z1 - 3), B0], 1.0, line)
    stroke(d, [iso(1, v0 - 0.02, z1 - 3), C0], 1.0, line)
    # where it meets the cell before it, a joint
    stroke(d, [iso(0, v0 - 0.02, z1), iso(0, v1 + 0.04, z1), iso(0, v1 + 0.04, z1 - 3), iso(0, v1, z1 - 3), A0], 0.6,
           shade(wood, 1.6))
    if f == 1:      # mugs and a tap
        x, y = Tp(0.5, 0.25)
        brass = (226, 180, 82)
        cel(d, Ell(x, y, 3.6, 1.4), shade(brass, 0.4), sh=None, lw=0.7)
        cel(d, RRect(x - 1.5, y - 15, x + 1.5, y, 0.6), brass, sh=(0.7, 0.0), lw=0.8)
        cel(d, RRect(x - 6.0, y - 15.6, x + 6.0, y - 12.8, 1.0), brass, sh=None, lw=0.8)
        for dx in (-4.6, 4.6):
            cel(d, Poly([(x + dx - 0.8, y - 12.8), (x + dx + 0.8, y - 12.8), (x + dx + 0.6, y - 9.6), (x + dx - 0.6, y - 9.6)]), brass,
                sh=None, lw=0.6)
            cel(d, RRect(x + dx - 1.0, y - 22, x + dx + 1.0, y - 15.4, 0.6), (210, 56, 56), sh=(0.5, 0.0), lw=0.7)
            Ell(x + dx, y - 22, 1.3, 1.0).draw(d, fill=(240, 236, 226))
        for (s_, t, col, beer) in ((0.18, 0.5, PEWTER, True), (0.3, 0.78, (196, 146, 86), True), (0.74, 0.62, PEWTER, True),
                                   (0.86, 0.4, PEWTER, False)):
            x, y = Tp(s_, t)
            _mug(d, x, y, 0.95, col=col, beer=beer)
    elif f == 2:    # goods and a pair of scales
        x, y = Tp(0.3, 0.45)
        brass = (222, 176, 80)
        cel(d, Ell(x, y, 3.2, 1.2), brass, sh=None, lw=0.7)
        stroke(d, [(x, y), (x, y - 13)], 1.0, ink(brass))
        stroke(d, [(x - 8, y - 12), (x + 8, y - 12)], 1.0, ink(brass))
        for dx in (-8, 8):
            stroke(d, [(x + dx, y - 12), (x + dx - 2.4, y - 6.4)], 0.5, ink(brass))
            stroke(d, [(x + dx, y - 12), (x + dx + 2.4, y - 6.4)], 0.5, ink(brass))
            cel(d, Poly(arc_pts(x + dx, y - 6.4, 3.4, 1.8, 0, 180, 8)), brass, sh=None, lw=0.7)
        cel(d, Ell(x - 8, y - 7.4, 1.6, 1.2), (226, 60, 60), sh=None, lw=0.6)
        cel(d, Ell(x, y - 13.4, 1.2, 1.2), brass, sh=None, lw=0.6)
        for (s, t, col, kind) in ((0.62, 0.35, (150, 206, 236), 0), (0.74, 0.62, (232, 120, 168), 0), (0.88, 0.4, (236, 170, 90), 1)):
            x, y = Tp(s, t)
            if kind == 0:
                cel(d, Poly([(x - 0.8, y - 7.4), (x + 0.8, y - 7.4), (x + 0.8, y - 5.4), (x + 2.4, y - 3.8), (x + 2.4, y),
                             (x - 2.4, y), (x - 2.4, y - 3.8), (x - 0.8, y - 5.4)]), col, sh=(0.7, 0.0), lw=0.8)
                Poly([(x - 1.0, y - 8.6), (x + 1.0, y - 8.6), (x + 1.0, y - 7.2), (x - 1.0, y - 7.2)]).draw(d, fill=(176, 130, 90))
            else:
                _sack(d, x, y + 0.6, 9, 10, (218, 190, 136))
    elif f == 3:    # a ledger and coins
        page = (250, 244, 226)
        cel(d, Poly([iso(0.2, 0.40, z1 + 0.6), iso(0.56, 0.40, z1 + 0.6), iso(0.56, 0.62, z1 + 0.6), iso(0.2, 0.62, z1 + 0.6)]),
            (150, 40, 52), sh=None, lw=0.8)
        cel(d, Poly([iso(0.22, 0.41, z1 + 1.4), iso(0.38, 0.41, z1 + 2.2), iso(0.38, 0.61, z1 + 2.2), iso(0.22, 0.61, z1 + 1.4)]),
            page, sh=None, lw=0.6)
        cel(d, Poly([iso(0.38, 0.41, z1 + 2.2), iso(0.54, 0.41, z1 + 1.4), iso(0.54, 0.61, z1 + 1.4), iso(0.38, 0.61, z1 + 2.2)]),
            shade(page, 0.3), sh=None, lw=0.6)
        for k in range(3):
            t = 0.45 + 0.05 * k
            stroke(d, [iso(0.25, t, z1 + 1.6), iso(0.35, t, z1 + 2.1)], 0.4, (120, 120, 150))
            stroke(d, [iso(0.41, t, z1 + 2.1), iso(0.51, t, z1 + 1.6)], 0.4, (120, 120, 150))
        x, y = Tp(0.5, 0.25)
        stroke(d, [(x + 2, y - 0.5), (x + 9, y - 7)], 0.9, (250, 250, 255))
        for (s, t, n) in ((0.72, 0.45, 4), (0.84, 0.62, 2), (0.66, 0.72, 3)):
            x, y = Tp(s, t)
            _coin_stack(d, x, y, n, rx=2.8, ry=1.1, step=1.4)
    else:           # bare: a cloth left on it
        x, y = Tp(0.62, 0.5)
        cel(d, Poly([(x - 5, y - 1.4), (x + 3, y - 2.6), (x + 6, y + 0.4), (x - 2, y + 1.8)]), (236, 232, 220), sh=None, lw=0.7)
        stroke(d, [(x - 2.6, y - 0.6), (x + 3.6, y - 1.4)], 0.5, (200, 196, 190))


def _table(d, f, r):
    """A tavern's table: a round one with mugs of beer on it, one with a candle and plates, one with cards and coins
    between two stools, and a small square one with stools round it. Its top polished, the grain running across it, the
    pewter catching the light, the whole inked round heavier."""
    wood = (184, 124, 76)
    lay = d.sub()
    _table_parts(lay, f, r, d)
    if f != 3:
        top = 67.0
        for (a, b) in (((24.0, 66.0), (46.0, 62.0)), ((30.0, 71.0), (56.0, 67.6))):
            _grain(lay, a, b, shade(lit(wood, 0.2), 0.45), 0.4, 0.4, 6)
        if f == 0:
            for (x, y) in ((29.6, top - 3.4), (42.6, top - 8.4), (46.6, top - 0.8)):
                _glint(lay, x, y, 0.5)
    _done(d, lay, ink(shade(wood, 0.8)), 1.0, rim=1.6)
    if f == 1:
        _warmth(d, 40, 56, 9, (255, 200, 110), 0.5)


def _keg(d, cx, cy, rx, ry, ln, col):
    """A barrel lying on its side along the screen, its head toward the left, at (cx, cy)."""
    hoop = (104, 108, 132)
    body = Poly(arc_pts(cx - ln / 2.0, cy, rx * 0.36, ry, 90, 270, 10) +
                [(cx - ln / 2.0 + ln * t, cy - ry * (1.0 + 0.1 * math.sin(math.pi * t))) for t in (0.25, 0.5, 0.75)] +
                arc_pts(cx + ln / 2.0, cy, rx * 0.36, ry, -90, 90, 10) +
                [(cx - ln / 2.0 + ln * t, cy + ry * (1.0 + 0.1 * math.sin(math.pi * t))) for t in (0.75, 0.5, 0.25)])
    cel(d, body, col, sh=(0.0, ry * 0.4), lw=1.2)
    for t in (0.22, 0.78):
        x = cx - ln / 2.0 + ln * t
        stroke(d, arc_pts(x, cy, rx * 0.36, ry * 1.06, -90, 90, 8), 1.6, hoop)
    cel(d, Ell(cx - ln / 2.0, cy, rx * 0.36, ry), lit(col, 0.5), sh=None, lw=1.0)
    Ell(cx - ln / 2.0, cy, rx * 0.22, ry * 0.7).draw(d, fill=shade(col, 0.25))


def _barrel_prop(d, f, r):
    """Barrels and kegs: one big barrel with the tally of what was drawn from it chalked on its side, two, a keg lying
    on a trestle with its tap, a barrel with a mug left on it. The staves' grain, the hoops' iron with a glint, the whole
    inked round heavier."""
    oak = (184, 124, 72)
    lay = d.sub()
    _barrel_prop_parts(lay, f, r, d)
    if f in (0, 3):
        for k in (-0.5, 0.1, 0.55):
            _grain(lay, (40 + k * 13.0, 64.0 if f == 0 else 66.0), (40 + k * 14.0, 90.0), shade(oak, 0.7), 0.4, 0.35, 5)
        _glint(lay, 30.6, 68.6 if f == 0 else 71.0, 0.6)
    if f == 0:      # a tally chalked on it
        for k in range(4):
            stroke(lay, [(33.0 + k * 1.6, 77.0), (33.4 + k * 1.6, 82.4)], 0.5, (244, 240, 228))
        stroke(lay, [(32.0, 81.4), (39.6, 77.4)], 0.5, (244, 240, 228))
    elif f == 1:
        _glint(lay, 22.6, 66.0, 0.55)
        _glint(lay, 42.2, 76.6, 0.5)
    elif f == 2:
        _glint(lay, 28.6, 60.0, 0.55)
    _done(d, lay, ink(shade(oak, 0.8)), 1.0, rim=1.6)


COUNTER_WOOD = (156, 98, 62)
COUNTER_TOP = (204, 150, 96)
# The counter's box on its cell: the whole of it along x, so cells side by side along x are one
# counter (TOUCHING_PROPS)
COUNTER_V = (0.30, 0.70)
COUNTER_H = 30.0


def _counter(d, f, r):
    """A counter (a tavern's bar, a shop's, a bank's), the whole length of its cell along world x, so counters side by side
    along x are one long counter, as stalls are a row of shops: dark panelled wood under a polished top, the grain
    running along the top and a shine on it. Inked as a block is where it runs on into its neighbour (TOUCHING_PROPS): a
    joint, not an outline, where one cell's meets the next's. Its top is bare, or has mugs and a tap, goods and a pair of
    scales, a ledger and coins. (Not ringed round whole as the other made things are: a ring across it at every cell was
    the dark line TOUCHING_PROPS keeps off.)"""
    _counter_parts(d, f, r)
    v0, v1 = COUNTER_V
    z1 = COUNTER_H
    for (t, k) in ((0.3, 0.5), (0.62, 0.45)):
        _grain(d, iso(0.02, v0 + t * (v1 - v0), z1), iso(0.98, v0 + t * (v1 - v0), z1), shade(COUNTER_TOP, 0.4), 0.35, 0.4, 8,
               phase=k * 4.0)
    stroke(d, [iso(0.12, v0 + 0.16 * (v1 - v0), z1), iso(0.42, v0 + 0.16 * (v1 - v0), z1)], 0.9, lit(COUNTER_TOP, 0.9))
    if f == 1:
        x, y = iso(0.5, v0 + 0.25 * (v1 - v0), z1)
        _glint(d, x - 4.6, y - 17.6, 0.55)
    elif f == 3:
        x, y = iso(0.72, v0 + 0.45 * (v1 - v0), z1)
        _glint(d, x - 1.0, y - 6.4, 0.55)


def _bottle(d, x, y, col, k=1.0):
    cel(d, Poly([(x - 0.8 * k, y - 7.4 * k), (x + 0.8 * k, y - 7.4 * k), (x + 0.8 * k, y - 5.4 * k), (x + 2.3 * k, y - 3.8 * k),
                 (x + 2.3 * k, y), (x - 2.3 * k, y), (x - 2.3 * k, y - 3.8 * k), (x - 0.8 * k, y - 5.4 * k)]), col, sh=(0.7 * k, 0.0),
        lw=0.8)
    Poly([(x - 1.0 * k, y - 8.6 * k), (x + 1.0 * k, y - 8.6 * k), (x + 1.0 * k, y - 7.2 * k), (x - 1.0 * k, y - 7.2 * k)]).draw(
        d, fill=(176, 130, 90))


def _jar(d, x, y, col, k=1.0):
    cel(d, Poly(arc_pts(x, y - 3.4 * k, 3.0 * k, 3.4 * k, -40, 220, 10) + [(x - 1.8 * k, y - 6.6 * k), (x + 1.8 * k, y - 6.6 * k)]),
        col, sh=(0.8 * k, 0.0), lw=0.8)
    cel(d, Ell(x, y - 6.8 * k, 2.0 * k, 0.8 * k), shade(col, 0.6), sh=None, lw=0.6)


SHELF_H = 66.0


def _shelf_goods(d, f, x, y, i, k, dim):
    """What stands on a shelf at (x, y): the i-th shelf's k-th, of the variant's kind. On the face
    in shade (dim) a step darker."""
    def c(col):
        return shade(col, 0.55) if dim else col
    if f == 0:      # potions
        col = ((236, 76, 96), (90, 170, 240), (130, 214, 100), (190, 120, 240), (250, 190, 70))[(i * 3 + k) % 5]
        _bottle(d, x, y, c(col), 1.05 if (i + k) % 2 else 0.9)
    elif f == 1:    # bolts of cloth, end on
        col = c(((214, 70, 80), (80, 120, 210), (236, 196, 90), (120, 180, 110), (200, 130, 200))[(i * 2 + k) % 5])
        cel(d, Ell(x, y - 3.4, 3.4, 3.4), col, sh=(0.9, 0.9), lw=0.8)
        cel(d, Ell(x - 0.4, y - 3.6, 1.0, 1.0), shade(col, 1.0), sh=None, lw=0.5)
    elif f == 2:    # tools: a hammer, a coil of rope, a pot of nails, a lantern
        kind = (i + k) % 4
        if kind == 0:
            stroke(d, [(x - 3.6, y - 1.0), (x + 3.0, y - 1.0)], 1.4, c((176, 124, 76)))
            cel(d, RRect(x + 1.8, y - 3.8, x + 4.4, y + 0.4, 0.4), c((120, 124, 146)), sh=None, lw=0.7)
        elif kind == 1:
            rope = c((210, 180, 120))
            cel(d, Ell(x, y - 2.4, 3.6, 2.4), rope, sh=(0.7, 0.6), lw=0.8)
            stroke(d, arc_pts(x, y - 2.4, 1.8, 1.1, 0, 300, 8), 0.5, shade(rope, 1.3))
        elif kind == 2:
            cel(d, Poly([(x - 2.4, y - 5), (x + 2.4, y - 5), (x + 2.0, y), (x - 2.0, y)]), c((130, 136, 160)), sh=(0.7, 0.0), lw=0.8)
        else:
            cel(d, Poly([(x - 1.8, y - 6), (x + 1.8, y - 6), (x + 1.4, y), (x - 1.4, y)]), c(CANDLE), sh=(0.6, 0.0),
                line_color=ink(IRON), lw=0.8)
            cel(d, Poly([(x - 2.4, y - 5.8), (x, y - 8), (x + 2.4, y - 5.8)]), IRON, sh=None, lw=0.6)
    else:           # jars and pots
        col = ((216, 130, 86), (236, 220, 180), (150, 110, 80), (120, 160, 140))[(i + 2 * k) % 4]
        _jar(d, x, y, c(col), 1.0 if (i + k) % 2 else 0.85)


def _shelf(d, f, r):
    """Tall shelves of goods, built to stand against a wall at the back of a room, whichever: a case near the size of its
    cell, open on both faces the camera sees, so a row of them along a back wall (the room's low y, open toward its high
    y) and a column of them down a side wall (its low x, open toward its high x) are each one wall of shelves, the next
    case covering the side of the last, and the one in the corner shows both. Potions, bolts of cloth, tools, jars and
    pots; the wood's grain up its posts, the potions' glass shining, the whole inked round heavier."""
    wood = (150, 100, 64)
    lay = d.sub()
    _shelf_parts(lay, f, r, d)
    u0, u1, v0, v1 = 0.085, 0.915, 0.085, 0.915
    for (u, v) in ((u0, v1), (u1, v1), (u1, v0)):
        _grain(lay, iso(u, v, 60.0), iso(u, v, 6.0), lit(wood, 0.4), 0.2, 0.4, 4)
    if f == 0:      # the potions' glass shines
        for (s, t) in ((0.16, 0.3), (0.62, 0.55), (0.39, 0.8), (0.84, 0.985)):
            x, y = iso(u0 + s * (u1 - u0), v1, SHELF_H - t * SHELF_H)
            Ell(x - 1.0, y - 3.4, 0.5, 1.2).draw(lay, fill=(255, 255, 255))
    _done(d, lay, ink(shade(wood, 0.8)), 1.0, rim=1.6)


def _stone_courses(d, fn, rows, col, s0=0.0, s1=1.0, t0=0.0, t1=1.0, seed=0):
    """Rough stone laid in courses over part of a face fn(s, t): each block a tone of its own."""
    mortar = shade(col, 1.4)
    Poly([fn(s0, t0), fn(s1, t0), fn(s1, t1), fn(s0, t1)]).draw(d, fill=mortar)
    rr = random.Random(seed)
    for j in range(rows):
        ta, tb = t0 + (t1 - t0) * j / rows, t0 + (t1 - t0) * (j + 1) / rows
        n = 3
        off = 0.5 / n if j % 2 else 0.0
        cuts = [s0] + [s0 + (s1 - s0) * ((k + off) / n) for k in range(1, n + 1) if s0 + (s1 - s0) * ((k + off) / n) < s1 - 0.02] + [s1]
        for k in range(len(cuts) - 1):
            a, b = cuts[k], cuts[k + 1]
            g = 0.012
            tone = mix(col, lit(col, 0.6) if rr.random() < 0.4 else shade(col, 0.4), rr.uniform(0.2, 0.6))
            Poly([fn(a + g, ta + 0.02), fn(b - g, ta + 0.02), fn(b - g, tb - 0.02), fn(a + g, tb - 0.02)]).draw(d, fill=tone)


HEARTH_V = (0.05, 0.42)
HEARTH_H = 66.0


def _hearth(d, f, r):
    """A stone fireplace standing against the wall at the back of the cell, a fire burning in it, which lights the ground
    round it in the game (TerrainPainter), so all four are alight: its stone in courses lit down its left face, the
    opening black with soot, the fire on its logs three tones and white at its heart and its light on the hearthstone
    and the opening's sides, a mantel of oak. A pot hung over one, candles and a kettle on another's mantel, logs
    stacked beside one, a shield over another's mantel."""
    stone = (178, 170, 166)
    v0, v1 = HEARTH_V
    u0, u1 = 0.1, 0.9
    z1 = HEARTH_H
    shadow(d, 40, 94, 31, 8, a=60)
    lay = d.sub()
    _vbox(lay, 0.14, 0.86, v1 - 0.02, v1 + 0.16, 0, 3, shade(stone, 0.3))
    Tp, L, R = _vbox(lay, u0, u1, v0, v1, 0, z1, stone, tones=(0.15, 1.3), foot=False)
    _stone_courses(lay, L, 6, shade(stone, 0.15), seed=11)
    _stone_courses(lay, R, 6, shade(stone, 1.3), seed=12)
    stroke(lay, [L(0, 0), L(1, 0), R(1, 0)], 0.9, lit(stone, 0.8))
    # the opening, soot black inside, the fire's glow on its floor and its sides
    a0, a1, tt = 0.24, 0.76, 0.5
    hole = Poly([L(a0, 1.0), L(a0, tt + 0.08)] + [L(0.5 + (a0 - 0.5) * math.cos(math.radians(a)), tt - 0.06 * math.sin(math.radians(a)))
                                                  for a in range(0, 181, 15)] + [L(a1, tt + 0.08), L(a1, 1.0)])
    hole.draw(lay, fill=(40, 30, 38))
    clipped(lay, hole, lambda layer: (Poly([L(a0, 0.86), L(a1, 0.86), L(a1, 1.0), L(a0, 1.0)]).draw(layer, fill=(170, 80, 44)),
                                      Poly([L(a0, 0.6), L(a0 + 0.08, 0.6), L(a0 + 0.08, 1.0), L(a0, 1.0)]).draw(layer, fill=(120, 60, 44)),
                                      Poly([L(a1 - 0.08, 0.6), L(a1, 0.6), L(a1, 1.0), L(a1 - 0.08, 1.0)]).draw(layer, fill=(96, 48, 40))))
    stroke(lay, [L(a0 - 0.02, 1.0), L(a0 - 0.02, tt + 0.08)], 0.9, shade(stone, 1.8))
    # soot climbing the face over the opening
    blob(lay, [Ell(*L(0.5, tt - 0.12), 5.0, 3.0), Ell(*L(0.44, tt - 0.2), 3.0, 2.2)], shade(stone, 1.2), sh=None, line=False)
    x, y = L(0.5, 1.0)
    y -= 2.5
    wood = (150, 100, 62)
    for (dx0, dx1, col) in ((-8, 6, wood), (8, -5, shade(wood, 0.3))):
        cel(lay, Limb([(x + dx0, y), (x + dx1, y - 2.4)], [2.1, 2.1], cap=True, cap0=True), col, sh=(0.0, 1.0), tone=shade(col, 1.2),
            line=False)
        cel(lay, Ell(x + dx0, y, 1.5, 2.0), STUMP_WOOD, sh=None, line=False)
    _blaze(lay, x, y + 0.5, 13.0, 21.0, (1.2, -1.0, 1.0, -1.2)[f], (1.0, -1.0, 1.0, -1.0)[f])
    # the mantel, oak, lit along its top
    m0 = 0.36
    oak = (150, 104, 66)
    Poly([L(-0.03, m0 - 0.07), L(1.03, m0 - 0.07), L(1.03, m0), L(-0.03, m0)]).draw(lay, fill=oak)
    stroke(lay, [L(-0.03, m0 - 0.07), L(1.03, m0 - 0.07)], 0.8, lit(oak, 0.8))
    stroke(lay, [L(-0.03, m0), L(1.03, m0)], 0.7, shade(oak, 1.4))
    _grain(lay, L(0.05, m0 - 0.035), L(0.95, m0 - 0.035), shade(oak, 0.8), 0.3, 0.35, 8)
    if f == 0:      # a pot on a hook over the fire
        hx, hy = L(0.5, tt + 0.02)
        stroke(lay, [(hx, hy), (hx, hy + 8)], 0.7, (70, 66, 86))
        pot = (78, 76, 100)
        belly = Poly(arc_pts(hx, hy + 9.5, 5.6, 5.4, 0, 180, 10))
        belly.draw(lay, fill=pot)
        _cyl_bands(lay, belly, hx, 5.6, pot)
        Ell(hx, hy + 9.5, 5.6, 1.8).draw(lay, fill=lit(pot, 0.6))
        stroke(lay, arc_pts(hx, hy + 9.5, 5.6, 1.8, 0, 180, 8), 0.5, (255, 170, 90))
    elif f == 1:    # candles and a kettle on the mantel
        for s in (0.12, 0.86):
            x2, y2 = L(s, m0 - 0.07)
            _candle(lay, x2, y2 - 0.4, 0.9)
        x2, y2 = L(0.5, m0 - 0.07)
        cel(lay, Ell(x2, y2 - 3.4, 4.4, 3.4), (90, 96, 120), sh=(1.0, 0.6), hi=(0.6, 0.6), hi_tone=lit((90, 96, 120), 1.0), line=False)
        stroke(lay, [(x2 + 4, y2 - 4), (x2 + 7, y2 - 6.4)], 1.0, (90, 96, 120))
        stroke(lay, arc_pts(x2, y2 - 6.4, 2.6, 2.0, 200, 340, 6), 0.6, (60, 64, 84))
    elif f == 2:    # logs stacked beside it
        for (u, v, z) in ((0.92, 0.62, 2.6), (0.98, 0.56, 2.6), (0.95, 0.59, 7.4)):
            x2, y2 = iso(u, v, z)
            cel(lay, Ell(x2, y2, 3.2, 2.8), STUMP_WOOD, sh=None, line_color=shade(wood, 1.0), lw=0.6)
            stroke(lay, arc_pts(x2, y2, 1.6, 1.4, 0, 360, 8), 0.35, shade(STUMP_WOOD, 0.8))
            Ell(x2, y2, 0.6, 0.5).draw(lay, fill=shade(STUMP_WOOD, 0.9))
    else:           # a shield over the mantel
        x2, y2 = L(0.5, 0.17)
        cel(lay, Poly([(x2 - 6, y2 - 7), (x2 + 6, y2 - 7), (x2 + 6, y2 + 1), (x2, y2 + 7), (x2 - 6, y2 + 1)]), (190, 52, 60),
            sh=(1.4, 0.0), regions=[(Poly([(x2 - 1.2, y2 - 7), (x2 + 1.2, y2 - 7), (x2 + 1.2, y2 + 7), (x2 - 1.2, y2 + 7)]), GOLD)],
            line_color=shade((190, 52, 60), 1.6), lw=0.6)
        _glint(lay, x2 - 3.6, y2 - 4.6, 0.6)
    _done(d, lay, ink(shade(stone, 1.0)), 1.15)
    _warmth(d, x, y - 7, 15, (255, 170, 90), 0.6, 0.9)


def _strongbox(d, f, r):
    """A bank's: an iron-bound strongbox and its padlock, a safe with its dial, sacks of coin and coin spilled from one, a
    little vault door on a stone plinth; each a solid lit on its left, the gold and steel catching the light, the whole
    inked round heavier."""
    lay = d.sub()
    _strongbox_parts(lay, f, r, d)
    _done(d, lay, ink((88, 92, 120)), 1.05, rim=1.6)
    for (x, y, k) in (((38.4, 74.4, 0.7), (24.0, 72.0, 0.55)), ((34.0, 60.6, 0.7), (26.0, 46.0, 0.6)),
                      ((28.4, 81.6, 0.7), (39.0, 94.0, 0.6)), ((30.8, 62.0, 0.7),))[f]:
        _glint(d, x, y, k)


# ---------------------------------------------------------------------------
# The Hollow (106-112: plans/mmo-zones-2-hollow.md): an autumn at dusk that never ends. Its turf gone
# to straw and the two drifts laid over it (fallen maple leaves, heather: each the turf with a little
# something on it, its colour to the edge), its maples, a field of pumpkins built in rows as the wheat
# is, black iron railings, and a witch's cauldron on its fire. The grade it is drawn under (`dusk`) is
# a dark one: what reads there is the maples' crowns and the lanterns' and the cauldrons' light.
# ---------------------------------------------------------------------------

AUTUMN = (156, 138, 74)          # the turf: Tile.AutumnGrass.color, its layer's in GroundEdges
AUTUMN_STRAW = (184, 160, 92)    # its tufts gone to straw
HEATHER = (140, 94, 134)
MAPLES = ((232, 131, 42), (196, 66, 40), (226, 179, 60))       # pumpkin orange, russet red, gold leaf
FALLEN_MAPLE = ((196, 72, 44), (222, 156, 58), (184, 100, 46))  # red over gold
PUMPKIN = (236, 128, 44)
PUMPKIN_SOIL = (94, 66, 50)      # Tile.Pumpkins.color
VINE = (82, 112, 56)
WROUGHT = (64, 60, 82)           # black iron, a little lifted so it reads in the dusk
BREW = (155, 232, 106)           # witch green


def _autumn_grass(d, f, r):
    """The Hollow's turf: the grass gone ochre and olive to its edge, a lay of it lit and one a shade deeper, clumps of
    its grass in olive, each with its shadow, and a sprig of straw. As quiet as the grass."""
    ground_fill(d, AUTUMN)
    _lays(d, r, AUTUMN, 1, 1, lit_k=0.32, deep_k=0.3)
    taken = []
    for i, (x, y) in enumerate(spots(r, (2, 2, 3, 2)[f], 6.0, 8.6, 1.8, gap=17.0, lim=0.86, taken=taken)):
        _clump(d, x, y, mix(AUTUMN, (120, 118, 52), 0.35), r.uniform(0.85, 1.05), r.uniform(-0.8, 0.8), (1, -1)[i % 2],
               back_k=0.8, front_k=0.45)
    for (x, y) in spots(r, 1, 4.6, 8.0, 1.4, gap=9.0, lim=0.84, taken=taken):
        _dry_sprig(d, x, y, mix(AUTUMN_STRAW, AUTUMN, 0.2), AUTUMN, r.uniform(0.9, 1.1))


def _maple_leaf(d, x, y, ang, ln, col, ground):
    """A fallen maple leaf lying on the ground: the shadow it casts, five pointed lobes, the half away from the light
    a shade darker, its stem. Uninked."""
    rad = ((-90, 1.0), (-54, 0.42), (-18, 0.88), (18, 0.4), (54, 0.62), (90, 0.26), (126, 0.62), (162, 0.4),
           (198, 0.88), (234, 0.42))
    a = math.radians(ang)

    def pt(t, rr, dx=0.0, dy=0.0):
        px, py = math.cos(math.radians(t)) * rr * ln / 2.0, math.sin(math.radians(t)) * rr * ln / 2.0
        return (x + dx + px * math.cos(a) - py * math.sin(a), y + dy + (px * math.sin(a) + py * math.cos(a)) * 0.62)
    Poly([pt(t, rr, 0.7, 0.8) for (t, rr) in rad]).draw(d, fill=mix(ground, shade(ground, 1.0), 0.5))
    Poly([pt(t, rr) for (t, rr) in rad]).draw(d, fill=col)
    Poly([pt(-90, 0.0)] + [pt(t, rr) for (t, rr) in rad if -90 <= t <= 90]).draw(d, fill=shade(col, 0.55))
    stroke(d, [pt(90, 0.0), pt(90, 0.62)], 0.55, shade(col, 1.0))


def _red_leaves(d, f, r):
    """Fallen maple leaves on the autumn turf (a detail of it): red over gold, three or four to a cell, each a maple's
    five lobes lying with its fold and its shadow, near the turf's tone, and a twig."""
    ground_fill(d, AUTUMN)
    _lays(d, r, AUTUMN, 0, 1, deep_k=0.28)
    taken = []
    for i, (x, y) in enumerate(spots(r, (3, 4, 3, 4)[f], 5.6, 3.6, 3.6, gap=14.0, lim=0.86, taken=taken)):
        _maple_leaf(d, x, y, r.uniform(-60, 60), r.uniform(9.6, 11.0), mix(FALLEN_MAPLE[(i + f) % 3], AUTUMN, 0.12), AUTUMN)
    for (x, y) in spots(r, 1, 5.6, 3.0, 2.4, gap=11.0, lim=0.84, taken=taken):
        a = r.uniform(-30, 30)
        _twig(d, x + 0.6, y + 0.8, a, 8.0, mix(AUTUMN, shade(AUTUMN, 1.0), 0.5))
        _twig(d, x, y, a, 8.0, (112, 80, 52))


def _heather(d, f, r):
    """The moors' heather on the autumn turf (a detail of it): low cushions of it, purple, their crowns a lighter purple
    where the flowers catch the last of the light, each with its shadow, and a sprig of straw. Judged by a swathe."""
    ground_fill(d, AUTUMN)
    taken = []
    for (x, y) in spots(r, 3, 8.6, 3.6, 3.6, gap=15.0, lim=0.9, taken=taken):
        _cushion(d, x, y, HEATHER, r.uniform(0.85, 1.1), r, lit_k=0.5, shade_k=0.55, ground=AUTUMN)
    for (x, y) in spots(r, 1, 4.6, 8.0, 1.4, gap=8.0, lim=0.86, taken=taken):
        _dry_sprig(d, x, y, mix(AUTUMN_STRAW, AUTUMN, 0.2), AUTUMN, r.uniform(0.9, 1.05))


def _maple(d, f, r):
    """A maple: the round tree in the Hollow's colours, the brightest thing on its ground, its crown in clumps whose
    edges run in points as a maple's leaves do (`_crown`, pointed). A broad crown of pumpkin orange, a tall one of
    russet red, a wide one of gold leaf, and one half bare, a clump of each colour left on the ends of its branches
    and a few leaves lying at its foot. The Shogunate's blossom groves take it too."""
    shadow(d, 40, 94, 22, 8)
    bark = mix(BARK, (110, 82, 70), 0.35)
    if f == 3:
        trunk, limbs = _bare_tree(d, 0, mix(BARK, (110, 82, 70), 0.4))
        for k, (pts, ws) in enumerate(limbs[:4]):
            x, y = pts[-1]
            rr = (8.6, 7.4, 7.8, 6.6)[k]
            col = (MAPLES[0], MAPLES[1], MAPLES[2], MAPLES[0])[k]
            _crown(d, [(x - rr * 0.35, y + rr * 0.25, rr * 0.75, rr * 0.6, 5), (x + rr * 0.4, y + rr * 0.3, rr * 0.7, rr * 0.55, 5),
                       (x, y - rr * 0.15, rr * 0.8, rr * 0.66, 5)], col, depth=0.24, pointed=True, lw=1.15)
        for (x, y, a, c) in ((26, 96, 20, MAPLES[1]), (53, 95, -30, MAPLES[2]), (47, 98, 60, MAPLES[0])):
            _maple_leaf(d, x, y, a, 4.4, c, AUTUMN)
        return
    col = MAPLES[f]
    if f == 0:
        _trunk(d, 40, 96, 62, 4.2, bark, lean=0.4, limbs=((28, 50, 2.0), (53, 48, 2.0)), knot=16)
        clumps = [(40, 19, 16, 12, 9), (24, 33, 16, 13, 9), (56, 32, 16, 13, 9), (40, 38, 18, 13, 9),
                  (20, 49, 13, 10, 7), (60, 48, 13, 10, 7), (40, 51, 20, 11, 10)]
    elif f == 1:
        _trunk(d, 40, 96, 63, 3.9, bark, lean=-0.8, limbs=((31, 48, 1.8), (50, 46, 1.8)))
        clumps = [(40, 13, 13, 10, 8), (29, 25, 15, 12, 8), (51, 24, 15, 12, 8), (40, 35, 17, 12, 9),
                  (24, 44, 13, 10, 7), (56, 43, 13, 10, 7), (40, 52, 18, 10, 9)]
    else:
        _trunk(d, 40, 96, 64, 4.5, bark, lean=0.3, limbs=((23, 55, 2.0), (57, 54, 2.0)), roots=4)
        clumps = [(36, 26, 15, 12, 8), (52, 27, 14, 12, 8), (20, 40, 14, 11, 7), (60, 40, 14, 11, 7),
                  (40, 41, 17, 12, 8), (14, 52, 9, 7, 6), (66, 52, 9, 7, 6), (30, 54, 16, 10, 8), (51, 55, 16, 10, 8)]
    _crown(d, clumps, col, deep=shade(col, 1.15), depth=0.2, drop=0.18, pointed=True)


def _pumpkins(d, f, r):
    """A field of pumpkins (the Hollow's wheat): dark soil in rows along world x, a vine down each row
    with its leaves, and the pumpkins on it at steps that come round with the cell (each row a third of
    a step further along than the last), so a field of any shape is one field. Walked over."""
    ground_fill(d, PUMPKIN_SOIL)
    furrow = shade(PUMPKIN_SOIL, 0.9)
    odd = set((r.randrange(0, 3), r.randrange(0, 2)) for _ in range(1))
    for j in range(-1, FIELD_ROWS + 1):
        v0 = j / float(FIELD_ROWS)
        jj = j % FIELD_ROWS
        stroke(d, _row_pts(v0 + 0.16, 0.008, jj), 2.0, furrow)
        stroke(d, _row_pts(v0, 0.012, jj), 1.1, VINE)
        for i in range(-2, 4):
            u = (i + 0.62 + jj / 3.0) / 2.0
            x, y = iso(u, v0 + 0.01)
            leaf(d, x - 1.0, y + 0.6, 205, 4.6, 3.2, mix(VINE, (120, 150, 70), 0.3), vein=False)
        for i in range(-2, 4):
            u = (i + 0.12 + jj / 3.0) / 2.0
            x, y = iso(u, v0 + 0.03)
            col = (226, 178, 66) if (jj, i % 2) in odd else PUMPKIN
            Ell(x + 0.6, y + 2.0, 4.6, 1.3).draw(d, fill=shade(PUMPKIN_SOIL, 0.6))
            body = [Ell(x, y, 3.3, 2.5), Ell(x - 2.2, y + 0.2, 2.2, 2.2), Ell(x + 2.2, y + 0.2, 2.2, 2.2)]
            blob(d, body, col, sh=(0.9, 0.7), lw=0.55)
            # its ribs and the shine on its lit lobe
            for (rx_, a0, a1) in ((1.2, 110, 250), (1.2, -70, 70)):
                stroke(d, arc_pts(x, y + 0.2, rx_, 2.0, a0, a1, 6), 0.4, shade(col, 0.7))
            Ell(x - 2.4, y - 0.7, 0.9, 0.55).draw(d, fill=lit(col, 0.9))
            stroke(d, [(x, y - 2.0), (x + 0.5, y - 3.4), (x + 1.4, y - 3.7)], 0.9, (98, 120, 60))


def _iron_fence(d, f, r):
    """Black wrought-iron railings on a stone foot, spear points along their top: built a cell at a
    time, as the wooden fence is, a box on the map as every block is (one that leaves its ground
    showing would leave the sky there). The bars stand light against the dark between them."""
    h = 40
    foot = (150, 146, 160)
    gap = (34, 30, 44)
    box(d, h, lit(WROUGHT, 0.25), gap, shade(gap, 0.4))
    # the top: the rail seen from above, a spear point's tip over each bar
    top(h, grow=0.6).draw(d, fill=lit(WROUGHT, 0.2))
    for k in range(1, 5):
        x, y = iso(k / 5.0, 0.5, h)
        Ell(x, y, 1.3, 0.9).draw(d, fill=lit(WROUGHT, 0.7))
    for fn, tone in ((lface, 0.0), (rface, 1.1)):
        iron = WROUGHT if tone == 0.0 else shade(WROUGHT, tone)
        # the stone foot
        face_quad(fn, 0.0, 1.0, 0.76, 1.0, h).draw(d, fill=foot if tone == 0.0 else shade(foot, tone))
        stroke(d, [fn(0, 0.76, h), fn(1, 0.76, h)], 0.8, lit(foot, 0.4) if tone == 0.0 else shade(foot, 0.5))
        # the rails, top and bottom
        for (t0, t1) in ((0.16, 0.24), (0.66, 0.74)):
            face_quad(fn, 0.0, 1.0, t0, t1, h).draw(d, fill=iron)
        # the bars, each with its spear point
        for k in range(5):
            s = (k + 0.5) / 5.0
            stroke(d, [fn(s, 0.06, h), fn(s, 0.76, h)], 1.5, iron)
            x, y = fn(s, 0.06, h)
            Poly([(x - 1.7, y + 2.2), (x, y - 2.0), (x + 1.7, y + 2.2)]).draw(d, fill=lit(iron, 0.35))
        stroke(d, [fn(0, 0.16, h), fn(1, 0.16, h)], 0.6, lit(iron, 0.6))
    base_line(d, ink(shade(foot, 1.2)))


def _cauldron(d, f, r):
    """A witch's cauldron on its fire, out in the Hollow's briars, which lights the ground round it green in the game
    (TerrainPainter): a pot of black iron, round and lit down its left, its rim catching the light, the brew in it
    glowing the green its light is, bubbles rising and steam curling off it. One stands on three legs, one hangs from a
    tripod, one sits on stones over its embers with a ladle in it, one boils over."""
    pot = (70, 66, 92)
    stone = (150, 146, 150)
    shadow(d, 40, 95.5, 20, 7)
    lay = d.sub()
    if f == 1:
        pole = (128, 92, 60)
        for (x, y) in ((22.5, 96.5), (57.5, 96.5)):
            cel(lay, Limb([(40, 50), (x, y)], [1.1, 1.3]), pole, sh=(0.6, 0.0), line=False)
    if f == 2:
        for a in (200, 250, 290, 340):
            x, y = 40 + 15.5 * math.cos(math.radians(a)), 92 + 5.6 * math.sin(math.radians(a))
            cel(lay, _boulder(x, y, 4.0, 3.0, 700 + a), stone, sh=(1.1, 0.9), tone=shade(stone, 1.2), hi=(0.5, 0.5),
                hi_tone=lit(stone, 0.5), line=False)
    if f in (1, 2):
        _done(d, lay, ink(shade(pot, 0.5)), 1.15)
    _blaze(d, 40, 94.5, 17.0, 14.0 if f != 3 else 18.0, (1.0, -1.0, 0.8, 1.4)[f], (1.0, -1.0, 1.0, -1.0)[f], lw=0.8)
    lay = d.sub()
    cy = (72.0, 66.0, 74.0, 70.0)[f]
    rx = (13.0, 11.5, 12.5, 14.0)[f]
    if f in (0, 3):
        for (x0, x1) in ((30.5, 27.0), (49.5, 53.0)):
            cel(lay, Limb([(x0, cy + 8), (x1, 95.5)], [1.5, 1.2]), pot, sh=(0.6, 0.0), line=False)
    if f == 1:
        stroke(lay, [(40, 51), (40, cy - 9)], 0.9, (60, 58, 70))
        stroke(lay, arc_pts(40, cy - 1.0, rx * 0.8, 7.5, 190, 350, 8), 0.9, pot)
    belly = Poly(arc_pts(40, cy, rx, rx * 0.95, 0, 180, 18))
    belly.draw(lay, fill=pot)
    _cyl_bands(lay, belly, 40, rx, pot, tones=(lit(pot, 1.0), shade(pot, 0.5), shade(pot, 1.0)))
    Ell(40 - rx * 0.45, cy + rx * 0.5, rx * 0.16, rx * 0.22).draw(lay, fill=lit(pot, 1.6))
    stroke(lay, arc_pts(40, cy + rx * 0.2, rx * 0.98, rx * 0.36, 15, 165, 12), 0.9, shade(pot, 0.9))
    Ell(40, cy, rx, rx * 0.32).draw(lay, fill=lit(pot, 0.5))
    stroke(lay, arc_pts(40, cy, rx, rx * 0.32, 185, 270, 6), 0.9, lit(pot, 1.6))
    Ell(40, cy + 0.3, rx - 2.2, rx * 0.32 - 1.0).draw(lay, fill=BREW)
    Ell(40 - rx * 0.22, cy - 0.1, (rx - 2.2) * 0.5, (rx * 0.32 - 1.0) * 0.55).draw(lay, fill=lit(BREW, 0.6))
    if f == 2:      # a ladle in it
        cel(lay, Limb([(45.0, cy + 0.5), (55.0, cy - 13.0)], [1.0, 0.9]), (150, 112, 72), sh=(0.4, 0.0), line=False)
    if f == 3:      # boiling over: brew down its side
        for x in (33.5, 45.0):
            cel(lay, Limb([(x, cy + 1.0), (x + 0.4, cy + 6.0)], [1.5, 1.1]), BREW, sh=None, line_color=shade(BREW, 1.0), lw=0.45)
    _done(d, lay, ink(shade(pot, 0.5)), 1.15)
    _smoke(d, 40, cy - 9, 2, col=(200, 236, 190), a=78, k=0.85, lean=(1.0, -1.0, 1.0, -1.0)[f])
    for (x, y, k) in (((35.0, cy - 4.0, 1.3), (43.5, cy - 7.5, 1.0), (39.0, cy - 11.0, 0.8)),
                      ((42.0, cy - 4.5, 1.2), (36.5, cy - 8.0, 0.9), (41.0, cy - 12.5, 0.7)),
                      ((37.0, cy - 3.6, 1.1), (44.0, cy - 6.5, 0.9), (40.0, cy - 10.5, 0.8)),
                      ((34.0, cy - 5.0, 1.5), (44.0, cy - 8.0, 1.2), (38.5, cy - 13.0, 1.0)))[f]:
        cel(d, Ell(x, y, 1.9 * k, 1.9 * k), BREW, sh=None, hi=(0.5, 0.5), hi_tone=lit(BREW, 0.9), line_color=shade(BREW, 1.1),
            lw=0.45)
        Ell(x - 0.6 * k, y - 0.6 * k, 0.5 * k, 0.5 * k).draw(d, fill=(240, 255, 230))
    _warmth(d, 40, cy + 1, 13, BREW, 0.55, 0.7)


# ---------------------------------------------------------------------------
# The Tangle (113-117: plans/mmo-zones-3-tangle.md): a jungle river's delta, green with no sky in it. The
# great tree its canopy is a wood of, the mangrove standing on its stilt roots in a pool's edge, the delta's
# black water (still: its frames are stillnesses picked by position, a lily pad on one and a lotus on
# another), the giant flowers of its glades (the zone's only warm colours, kept few), and the glowing
# toadstools that are its lamps. Drawn for a bright grade a shade under the sky's: what reads from a screen
# away is black water against bright moss, the flowers, and the glowcaps' cyan in the dark lands.
# ---------------------------------------------------------------------------

JUNGLE = (31, 138, 76)           # emerald: a great tree's crown
JUNGLE_DEEP = (20, 92, 58)       # deep jungle: the crown's underside
JUNGLE_LIME = (139, 203, 63)     # lime moss: the sun on the crown, moss on the buttresses
JUNGLE_BARK = (126, 106, 84)     # a great tree's grey-brown bark
BLACKWATER = (28, 75, 74)        # Tile.Blackwater.color, its layer's in GroundEdges
MANGROVE_LEAF = (92, 120, 52)    # a mangrove's olive crown
MANGROVE_ROOT = (122, 100, 80)
LILY = (78, 140, 70)
LOTUS = (242, 166, 200)
GLOWCAP = (124, 245, 200)        # Tile.Glowcap.color, and its light's in TerrainPainter
GLOWCAP_STEM = (226, 236, 214)
GIANT_FLOWERS = ((217, 79, 179), (240, 118, 46), (244, 180, 26), (92, 132, 238))   # orchid, hibiscus, gold, blue


def _vine(d, x, y, ln, sway, col, leaves=True):
    """A vine hanging from (x, y) a crown's underside, `ln` long, swaying `sway` to one side, a leaf or two on it."""
    pts = [(x, y), (x + sway * 0.4, y + ln * 0.35), (x + sway, y + ln * 0.7), (x + sway * 0.7, y + ln)]
    cel(d, Limb(pts, [1.3, 1.1, 0.9, 0.6], cap=True), col, sh=None, lw=0.7)
    if leaves:
        for t, a in ((0.45, 30 if sway >= 0 else 150), (0.8, 150 if sway >= 0 else 30)):
            lx, ly = x + sway * (0.4 + 0.6 * t), y + ln * t
            leaf(d, lx, ly, a, 5.0, 2.8, lit(col, 0.3), vein=False)


def _jungle_tree(d, f, r):
    """A great tree of the jungle, the canopy a wood of: a grey trunk on buttress roots that flare out to the ground,
    a crown of clumps (`_crown`) in deep green lit lime where the sun gets in, vines hanging from its underside. One
    has an orchid on its vine, one moss on its buttresses, one a parrot in its crown."""
    shadow(d, 40, 94, 25, 9)
    bark = JUNGLE_BARK
    flip = (1, -1, 1, -1)[f]
    trunk = Poly([(35.0, 95), (36.2, 80), (36.8, 58), (43.2, 58), (43.8, 80), (45.0, 95), (40, 96.5)])
    buttresses = [Poly([(37.0, 78), (26.0, 95.5), (31.5, 96.5), (38.5, 88)]),
                  Poly([(43.0, 78), (54.0, 95.5), (48.5, 96.5), (41.5, 88)]),
                  Poly([(39.0, 84), (38.0, 98.0), (42.5, 98.0), (41.0, 84)])]
    blob(d, [trunk] + buttresses, bark, sh=(2.2, 0.4), lw=1.15 * PROP_INK,
         regions=[(Poly([(37.6, 60), (39.2, 60), (38.8, 92), (37.0, 92)]), lit(bark, 0.5)),
                  (Poly([(28.5, 94.5), (37.6, 81), (38.4, 83), (30.5, 95.5)]), lit(bark, 0.35))])
    for (x0, y0, y1) in ((40.8, 62, 90), (38.6, 66, 84)):
        stroke(d, [(x0, y0), (x0 + 0.5, (y0 + y1) / 2.0), (x0 - 0.2, y1)], 0.55, shade(bark, 1.6))
    if f == 1:   # moss on the buttresses
        for (x, y) in ((29.5, 93.0), (50.5, 93.0), (36.0, 72.0)):
            blob(d, [Ell(x, y, 3.6, 1.8), Ell(x + 1.8 * flip, y - 1.0, 2.2, 1.4)], JUNGLE_LIME, sh=None, line=False)
    clumps = (
        [(40, 27, 14, 10), (26, 35, 13, 10), (54, 34, 13, 10), (40, 39, 16, 11), (19, 48, 9, 8), (61, 47, 9, 8),
         (30, 51, 13, 9), (50, 51, 13, 9)],
        [(41, 26, 14, 10), (27, 34, 13, 10), (55, 36, 13, 10), (41, 41, 15, 11), (19, 47, 9, 8), (61, 50, 9, 8),
         (29, 51, 12, 9), (52, 53, 12, 8)],
        [(38, 28, 14, 10), (25, 36, 13, 10), (53, 33, 14, 10), (39, 40, 16, 11), (18, 49, 9, 8), (62, 46, 9, 8),
         (28, 52, 13, 9), (52, 50, 13, 9)],
        [(42, 26, 14, 10), (28, 35, 13, 10), (55, 34, 13, 10), (41, 40, 15, 11), (20, 49, 9, 8), (61, 48, 9, 8),
         (31, 52, 13, 9), (53, 51, 12, 9)],
    )[f]

    def parrot(L):
        if f == 3:
            x, y = 28, 42
            body = (226, 52, 44)
            blob(L, [Ell(x, y, 3.2, 4.4), Ell(x + 0.4, y - 4.4, 2.6, 2.4)], body, sh=(0.6, 0.6), lw=0.8)
            cel(L, Limb([(x - 0.5, y + 3.0), (x - 1.5, y + 9.5)], [1.6, 0.8], cap=True), (40, 110, 210), sh=None, lw=0.6)
            Poly([(x + 2.6, y - 4.8), (x + 5.0, y - 3.8), (x + 2.6, y - 3.0)]).draw(L, fill=(250, 214, 80))
            Ell(x + 1.2, y - 5.2, 0.6, 0.6).draw(L, fill=(255, 255, 255))
            Ell(x - 1.4, y + 0.6, 1.8, 2.6).draw(L, fill=(244, 180, 26))
    _crown(d, clumps, JUNGLE, lit_col=JUNGLE_LIME, deep=JUNGLE_DEEP, depth=0.2, extra=parrot)
    vine = mix(JUNGLE_DEEP, (60, 120, 50), 0.4)
    for (x, y, ln, sway) in (((18, 54, 19, 2.5), (61, 54, 16, -2.0)), ((19, 53, 15, 2.0), (61, 57, 20, -3.0)),
                             ((18, 55, 20, 3.0), (62, 53, 13, -1.5)), ((20, 56, 17, 2.0), (60, 55, 18, -2.5)))[f]:
        _vine(d, x, y, ln, sway, vine)
    if f == 0:   # an orchid on the left vine
        x, y = 18 + 2.5 * 0.9, 54 + 19 * 0.62
        bloom(d, x, y, GIANT_FLOWERS[0], 1.35, center=(255, 236, 160))


def _mangrove(d, f, r):
    """A mangrove: a small round crown of clumps (`_crown`) on a short trunk raised on a cage of stilt roots, arching
    down to the mud or into a pool's edge, where it stands (the generator puts it there: realm_places._rim), the roots
    lit along their tops. One has aerial roots hanging from a limb, one a mud crab on a root, one is lopsided."""
    shadow(d, 40, 95, 19, 7)
    root = MANGROVE_ROOT
    flip = (1, -1, 1, -1)[f]
    spans = ((-19, 0.0), (-11, 1.0), (-4, 0.4), (5, 0.8), (12, 0.2), (19, 1.0))
    parts = [Poly([(37.6, 76), (38.3, 58), (41.7, 58), (42.4, 76)])]
    tops = []
    for (dx, lift) in spans:
        dx *= flip
        top = (40 + dx * 0.1, 75.5)
        knee = (40 + dx * 0.55, 72.0 - lift * 2.5)
        foot = (40 + dx, 95.5 - abs(dx) * 0.12)
        parts.append(Limb([top, knee, foot], [1.5, 1.3, 1.1], cap=True))
        tops.append((top, knee, foot))
    blob(d, parts, root, sh=(0.9, 0.4), lw=0.85 * PROP_INK)
    for (top, knee, foot) in tops:
        stroke(d, [(top[0], top[1] - 0.6), (knee[0], knee[1] - 0.7), ((knee[0] + foot[0]) / 2.0 - 0.4, (knee[1] + foot[1]) / 2.0)],
               0.5, lit(root, 0.6))
    col = MANGROVE_LEAF
    clumps = (((40, 33, 13, 10), (28, 44, 12, 9), (52, 43, 12, 9), (40, 50, 15, 8)),
              ((39, 35, 13, 10), (28, 45, 11, 9), (51, 46, 12, 9), (40, 51, 14, 8)),
              ((41, 34, 14, 10), (27, 44, 11, 9), (54, 44, 12, 9), (40, 51, 16, 8)),
              ((36, 32, 14, 10), (25, 44, 12, 9), (50, 43, 12, 9), (40, 51, 14, 8), (59, 50, 8, 6)))[f]
    _crown(d, [c + (7,) for c in clumps], col, depth=0.15)
    if f == 2:   # aerial roots hanging from a limb
        for (x, ln) in ((25.5, 14.0), (28.0, 18.0)):
            stroke(d, [(x, 55), (x + 0.4, 55 + ln * 0.5), (x - 0.2, 55 + ln)], 1.0, shade(root, 0.6))
    if f == 1:   # a mud crab on a root
        x, y = (40 + 11 * 0.55 * flip, 71.0 - 2.5)
        cel(d, Ell(x, y - 1.6, 2.8, 1.8), (200, 84, 60), sh=(0.6, 0.5), lw=0.6)
        for s in (-1, 1):
            stroke(d, [(x + s * 2.4, y - 2.4), (x + s * 3.8, y - 3.6)], 0.8, (200, 84, 60))
        Ell(x - 0.8, y - 3.2, 0.5, 0.5).draw(d, fill=(30, 20, 20))
        Ell(x + 0.8, y - 3.2, 0.5, 0.5).draw(d, fill=(30, 20, 20))


def _blackwater(d, f, r):
    """The delta's black water: still and teal-black to its edge, a sheen on it where the canopy lets light in. Its four
    frames are stillnesses, picked by position (Tile.Blackwater.variantAt): a lily pad on one, a lotus in flower on its
    pad on another (rare), the sheen alone on the others. Quiet, and nothing near its edges."""
    ground_fill(d, BLACKWATER)
    sheen = mix(BLACKWATER, (96, 150, 140), 0.32)
    deep = mix(BLACKWATER, (8, 30, 34), 0.5)
    for (x, y) in spots(r, 1, 14.0, 5.4, 5.4, gap=20.0, lim=0.8):
        _lay(d, x, y, 13.0, 5.0, deep, r, lobes=3)
    if f in (0, 2):
        x, y = iso(*((0.42, 0.58) if f == 0 else (0.6, 0.4)))
        _lay(d, x, y, 9.0, 2.6, mix(BLACKWATER, sheen, 0.45), r)
        stroke(d, [(x - 7.0, y + 0.6), (x - 2.0, y - 0.4), (x + 6.0, y + 0.2)], 1.1, sheen)
        stroke(d, [(x - 2.0, y + 3.2), (x + 2.5, y + 2.8)], 0.8, mix(BLACKWATER, sheen, 0.6))
    if f in (1, 3):
        x, y = iso(*((0.46, 0.5) if f == 1 else (0.55, 0.47)))
        Ell(x + 0.8, y + 1.0, 6.8, 3.2).draw(d, fill=deep)
        pad = Poly(arc_pts(x, y, 6.8, 3.4, 30, 360 - 6, 20) + [(x, y)])
        cel(d, pad, LILY, sh=(1.2, 0.8), tone=shade(LILY, 0.6), hi=(1.0, 0.6), hi_tone=lit(LILY, 0.35),
            line_color=shade(LILY, 1.3), lw=0.6)
        for a in (110, 160, 210, 250, 300, 340):
            stroke(d, [(x, y), (x + math.cos(math.radians(a)) * 5.0, y + math.sin(math.radians(a)) * 2.5)], 0.45, shade(LILY, 0.5))
        if f == 3:   # a lotus on it
            fx, fy = x - 1.0, y - 1.8
            for a in (200, 240, 280, 320, 0):
                ax, ay = fx + math.cos(math.radians(a)) * 2.0, fy + math.sin(math.radians(a)) * 1.2
                cel(d, Ell(ax, ay - 0.8, 1.6, 2.2), LOTUS if a in (240, 320) else lit(LOTUS, 0.4), sh=None,
                    line_color=shade(LOTUS, 1.1), lw=0.45)
            Ell(fx, fy - 1.2, 1.0, 0.8).draw(d, fill=(255, 226, 120))
        x2, y2 = iso(0.32, 0.36)
        Ell(x2, y2, 2.2, 1.1).draw(d, fill=mix(BLACKWATER, sheen, 0.5))


def _giant_flower(d, f, r):
    """A flower as tall as a character, in the Tangle's glades: a magenta orchid, an orange hibiscus, a gold one and a
    blue bell, each a big bloom on a stem with two broad leaves, its petals lit along their upper left and in shade
    toward the heart, veined; the brightest things in the zone, and few."""
    shadow(d, 40, 95, 15, 5)
    col = GIANT_FLOWERS[f]
    stem = (74, 150, 64)
    lean = (3.0, -2.5, 2.0, -3.0)[f]
    top_x, top_y = 40 + lean, 42.0
    cel(d, Limb([(40, 96), (40 + lean * 0.3, 78), (40 + lean * 0.8, 60), (top_x, top_y + 8)], [2.9, 2.6, 2.3, 2.1], cap=True),
        stem, sh=(1.1, 0.0), hi=(0.5, 0.0), hi_tone=lit(stem, 0.6), lw=0.9)
    leaf(d, 40 + lean * 0.3, 84, 205, 20.0, 9.5, mix(stem, JUNGLE, 0.3))
    leaf(d, 40 + lean * 0.5, 72, -25, 18.0, 8.5, mix(stem, JUNGLE_LIME, 0.25))
    vein = shade(col, 1.0)
    if f == 0:   # an orchid: three sepals behind, two broad petals, a lip with a pale throat
        sepals = [Ell(top_x + math.cos(math.radians(a)) * 10.5, top_y + math.sin(math.radians(a)) * 8.5, 7.4, 4.8)
                  for a in (215, 270, 325)]
        blob(d, sepals, shade(col, 0.3), sh=(1.2, 1.2), lw=1.0 * PROP_INK)
        petals = [Ell(top_x - 9.0, top_y + 1.0, 8.8, 6.8), Ell(top_x + 9.0, top_y + 1.0, 8.8, 6.8)]
        blob(d, petals, col, sh=(1.6, 1.6), regions=[(Ell(top_x - 10.6, top_y - 1.8, 4.4, 2.6), lit(col, 0.6)),
                                                        (Ell(top_x + 7.6, top_y - 1.8, 4.2, 2.4), lit(col, 0.5))],
             lw=1.0 * PROP_INK)
        for s in (-1, 1):
            for a in (-20, 0, 20):
                ar = math.radians(a)
                stroke(d, [(top_x + s * 3.0, top_y + 1.5), (top_x + s * (3.0 + 10 * math.cos(ar)), top_y + 1.5 + 6 * math.sin(ar))],
                       0.45, vein)
        lip = Poly(arc_pts(top_x, top_y + 3.0, 6.8, 8.0, 0, 180, 12) + [(top_x - 6.8, top_y + 3.0)])
        cel(d, lip, lit(col, 0.35), sh=(0.9, 0.9), regions=[(Ell(top_x, top_y + 5.8, 3.2, 2.6), (255, 236, 244)),
                                                           (Ell(top_x, top_y + 4.8, 1.6, 1.3), (255, 214, 90))], lw=0.9)
        for k in (-1.2, 0.0, 1.2):
            Ell(top_x + k, top_y + 7.4, 0.45, 0.45).draw(d, fill=shade(col, 0.6))
    elif f == 1:   # a hibiscus: five broad petals, a dark eye, a long stamen
        petals = [Ell(top_x + math.cos(math.radians(-90 + k * 72)) * 9.0, top_y + math.sin(math.radians(-90 + k * 72)) * 7.2,
                      8.4, 6.8) for k in range(5)]
        blob(d, petals, col, sh=(1.8, 1.8), regions=[(Ell(top_x, top_y, 5.0, 4.0), shade(col, 1.0)),
                                                    (Ell(top_x - 6.2, top_y - 5.4, 4.4, 2.6), lit(col, 0.6)),
                                                    (Ell(top_x - 9.0, top_y + 2.0, 3.0, 2.0), lit(col, 0.45))],
             lw=1.0 * PROP_INK)
        for k in range(5):
            a = math.radians(-90 + k * 72 + 36)
            stroke(d, [(top_x + math.cos(a) * 4.0, top_y + math.sin(a) * 3.2), (top_x + math.cos(a) * 12.5, top_y + math.sin(a) * 10.0)],
                   0.6, vein)
        cel(d, Limb([(top_x, top_y), (top_x + 6.0, top_y - 8.5)], [1.2, 0.9], cap=True), (255, 222, 120), sh=None, lw=0.6)
        for (dx, dy) in ((6.2, -9.0), (4.6, -9.6), (7.4, -7.8)):
            Ell(top_x + dx, top_y + dy, 1.2, 1.0).draw(d, fill=(255, 196, 60))
    elif f == 2:   # a gold one: a ring of round petals about a dark heart, as a sunflower's
        petals = [Ell(top_x + math.cos(math.radians(k * 30)) * 9.6, top_y + math.sin(math.radians(k * 30)) * 7.6, 4.4, 3.4)
                  for k in range(12)]
        blob(d, petals, col, sh=(1.3, 1.3), regions=[(Ell(top_x - 6.4, top_y - 5.0, 4.4, 2.6), lit(col, 0.6))],
             lw=1.0 * PROP_INK)
        for k in range(12):
            a = math.radians(k * 30)
            stroke(d, [(top_x + math.cos(a) * 6.6, top_y + math.sin(a) * 5.2), (top_x + math.cos(a) * 11.8, top_y + math.sin(a) * 9.4)],
                   0.45, vein)
        cel(d, Ell(top_x, top_y, 6.0, 4.8), (128, 74, 34), sh=(1.2, 1.2), regions=[(Ell(top_x - 1.6, top_y - 1.4, 2.2, 1.5),
                                                                                   (176, 112, 56))], lw=0.8)
        for (dx, dy) in ((-2, -1), (1.5, -2), (2.5, 1), (-1, 2), (0, 0)):
            Ell(top_x + dx, top_y + dy, 0.6, 0.5).draw(d, fill=(84, 46, 24))
    else:   # a blue bell, its mouth scalloped and its heart gold
        bell = Poly(arc_pts(top_x, top_y + 2.0, 10.8, 12.6, 180, 360, 16) +
                    [(top_x + 11.4, top_y + 3.6), (top_x + 6.8, top_y + 6.6), (top_x + 2.2, top_y + 4.0),
                     (top_x - 2.2, top_y + 6.6), (top_x - 6.8, top_y + 4.0), (top_x - 11.4, top_y + 5.8)])
        cel(d, bell, col, sh=(2.4, 1.6), hi=(1.3, 1.3), hi_tone=lit(col, 0.6),
            regions=[(Ell(top_x - 4.2, top_y - 5.4, 3.8, 2.8), lit(col, 0.8))], lw=1.0 * PROP_INK)
        for k in (-6.0, -2.0, 2.0, 6.0):
            stroke(d, [(top_x + k * 0.4, top_y - 9.0), (top_x + k * 0.9, top_y + 1.0), (top_x + k * 1.05, top_y + 4.5)], 0.5, vein)
        Ell(top_x + 1.2, top_y + 5.0, 1.9, 1.5).draw(d, fill=(255, 226, 120))
        cel(d, Ell(top_x - 3.4, top_y - 7.0, 1.3, 1.1), (226, 244, 255), sh=None, line_color=shade(col, 0.6), lw=0.4)


def _glowcap(d, f, r):
    """Glowing toadstools in a cluster, the Tangle's lamps: fat pale stems under domed caps of cyan-green (`_shroom`),
    their spots white light, a soft glow round them, which light the ground round them in the game (TerrainPainter).
    Three together, a fan of them on a rotten stump, two big and a little one, a ring. Smooth brims and no faces: the
    Sporeling is violet."""
    shadow(d, 40, 95, 15, 5)
    cap = GLOWCAP
    if f == 1:
        _stump_body(d, 40, 80.0, 9.5, 4.0)
    sets = (((32, 93, 5.8, 1.0), (43, 91, 7.6, 1.25), (51, 95, 4.6, 0.8)),
            ((34, 79, 4.8, 0.85), (41, 76, 5.8, 1.0), (47, 80, 4.4, 0.8)),
            ((35, 92, 7.8, 1.3), (47, 93, 6.6, 1.1), (54, 96, 3.8, 0.7)),
            ((30, 95, 4.2, 0.75), (38, 90, 5.2, 0.9), (46, 92, 4.8, 0.85), (52, 96, 3.8, 0.7)))[f]
    for (x, foot, rad, k) in sets:
        glow(d, x, foot - rad * 2.3, rad * 1.9, (150, 255, 220), strength=0.55, squash=0.85)
    for (x, foot, rad, k) in sorted(sets, key=lambda s: s[1]):
        _shroom(d, x, foot, rad, rad * 0.95, rad * 0.25, rad * 2.0, cap, (236, 255, 248), stem_col=GLOWCAP_STEM,
                skirt=rad > 5.5, spots_at=((-0.42, -0.5, 0.2), (0.25, -0.7, 0.15), (0.5, -0.28, 0.12)), lw=0.95)


# ---------------------------------------------------------------------------
# The Aerie (118-122: plans/mmo-zones-4-aerie.md): peaks above a sea of cloud, bright, cold and open. The cloud
# its peaks stand in (still: its frames are stillnesses picked by position, soft hollows and lit swells), the
# dark slate of its storm fields, the star court's midnight paving (a flag a cell, one in three set with a
# constellation in gold), a roc's nest of sticks in the eyries, and the lightning rods that are its lamps. Drawn
# for the sky's bright grade: what reads from a screen away is the edge, ground ending in a drop of bare rock
# (the game's: GroundEdges) and then white; the slate dark in a white zone; brass and blue in the town.
# ---------------------------------------------------------------------------

CLOUD = (232, 238, 248)          # Tile.Cloud.color, its layer's in GroundEdges: a step under white
CLOUD_HOLLOW = (222, 230, 245)   # a soft hollow in it
CLOUD_DEEP = (215, 225, 243)
CLOUD_LIT = (243, 247, 253)      # a swell lit from above
STORM_SLATE = (79, 88, 120)      # Tile.Slate.color, its layer's in GroundEdges (not SLATE, the towns' blue roofs:
                                 # a palette name is the module's, and a second SLATE repainted every slate roof)
STAR_SLAB = (47, 58, 107)        # Tile.StarPaving.color
STAR_GOLD = (242, 193, 78)
NEST_STICK = (150, 112, 70)      # Tile.Nest.color
NEST_DOWN = (214, 196, 166)
EGG = (240, 232, 210)
ROD_BRASS = (214, 170, 72)       # not BRASS, the threshold's strip
LIGHTNING = (191, 232, 255)      # Tile.LightningRod.color, and its light's in TerrainPainter
ROD_STONE = (168, 172, 186)


def _cloud(d, f, r):
    """The top of a cloud, the sea the Aerie's peaks stand in: a step under white to its edge, and on three of its four
    frames billows of it, each lit along its crown with a soft hollow of shade under its far side, as a cloud's top is;
    the fourth a faint swell alone. The frames are stillnesses picked by position (Tile.Cloud.variantAt, scattered),
    each with its billows somewhere else, and all of it a few levels off the cloud's colour: it is most of the zone, so
    it is as quiet as a ground (marked more, a sea of it was a sprinkle of grey dashes). Nothing inked, and nothing near
    its edges, which are its colour as every ground's are: the ground that meets it stands on a drop of bare rock the
    game draws (GroundEdges)."""
    ground_fill(d, CLOUD)
    for (x, y) in spots(r, (1, 2, 1, 1)[f], 15.0, 6.0, 6.0, gap=20.0, lim=0.8):
        k = r.uniform(0.85, 1.05)
        if f == 3:
            blob(d, [Ell(x - 3.0 * k, y - 1.4 * k, 9.0 * k, 3.2 * k), Ell(x + 4.0 * k, y - 1.8 * k, 6.0 * k, 2.6 * k)],
                 CLOUD_LIT, sh=None, line=False)
            continue
        Ell(x + 2.0 * k, y + 2.2 * k, 9.4 * k, 2.6 * k).draw(d, fill=CLOUD_HOLLOW)
        Ell(x + 3.2 * k, y + 2.4 * k, 5.6 * k, 1.5 * k).draw(d, fill=CLOUD_DEEP)
        blob(d, [Ell(x - 3.6 * k, y, 6.4 * k, 2.8 * k), Ell(x + 2.2 * k, y - 1.2 * k, 6.6 * k, 3.1 * k),
                 Ell(x + 7.0 * k, y + 0.4 * k, 4.4 * k, 2.2 * k)], CLOUD, sh=(1.4 * k, 1.2 * k), tone=CLOUD_HOLLOW, line=False)
        for (cx, cy, rx, ry) in ((-4.4, -0.9, 3.6, 1.2), (1.4, -2.4, 4.0, 1.3), (6.4, -0.6, 2.4, 0.9)):
            Ell(x + cx * k, y + cy * k, rx * k, ry * k).draw(d, fill=CLOUD_LIT)


def _slate(d, f, r):
    """The storm fields' ground: dark blue-grey rock lying flat to its edge, a lay of it a shade lighter, flakes of it
    lifted, each a plate lit along its broken far edge with its shadow under its near one, and a seam with its lip lit.
    Nothing near the tile's edges, which are its colour."""
    ground_fill(d, STORM_SLATE)
    _lays(d, r, STORM_SLATE, 1, 1, lit_k=0.3, deep_k=0.3)
    taken = []
    for (x, y) in spots(r, (2, 1, 2, 2)[f], 8.0, 3.0, 3.2, gap=14.0, lim=0.84, taken=taken):
        k = r.uniform(0.85, 1.1)
        flip = r.choice((-1, 1))
        flake = Poly([(x - flip * 7.0 * k, y + 0.6 * k), (x - flip * 2.4 * k, y - 2.4 * k), (x + flip * 5.6 * k, y - 1.6 * k),
                      (x + flip * 7.2 * k, y + 0.6 * k), (x + flip * 1.0 * k, y + 2.4 * k)])
        flake.shift(0.6, 1.1).draw(d, fill=shade(STORM_SLATE, 0.8))
        cel(d, flake, lit(STORM_SLATE, 0.22), sh=(1.1 * k, 1.2 * k), tone=STORM_SLATE, line=False)
        stroke(d, [flake.pts[0], flake.pts[1], flake.pts[2]], 0.7, lit(STORM_SLATE, 0.55))
    if f in (0, 2, 3):
        for (x, y) in spots(r, 1, 9.0, 2.6, 2.6, gap=12.0, lim=0.82, taken=taken):
            _crackline(d, r, x, y, 17.0, shade(STORM_SLATE, 0.9), lit(STORM_SLATE, 0.22), 0.9)


def _constellation(d, stars, k=1.0):
    """A small constellation in gold let into a flag: the line between its stars, then the stars."""
    pts = [iso(u, v) for (u, v, _) in stars]
    stroke(d, pts, 0.7 * k, mix(STAR_GOLD, STAR_SLAB, 0.35))
    for (x, y), (_, _, big) in zip(pts, stars):
        sparkle(d, x, y, (2.6 if big else 1.8) * k, STAR_GOLD, core=(255, 248, 214))


def _star_paving(d, f, r):
    """The star court's floors: a midnight-blue flag a cell, built in pieces as a gate's floor is (its joints the
    tiles' own edges: GroundEdges takes no part), lit along its two far edges and shaded along its near ones, a lay of
    it a shade off. The plain ones (0, 1) have that and no more; the others (2, 3) are set with a small constellation in
    gold line, which is a flag in three, picked by a hash of their own (Tile.StarPaving.variantAt) so a floor of them is
    no lattice of stars. Not lit."""
    ground_fill(d, shade(STAR_SLAB, 1.1))
    g = 0.04
    Poly([iso(g, g), iso(1 - g, g), iso(1 - g, 1 - g), iso(g, 1 - g)]).draw(d, fill=STAR_SLAB)
    stroke(d, [iso(1 - g - 0.03, g + 0.03), iso(1 - g - 0.03, 1 - g - 0.03), iso(g + 0.03, 1 - g - 0.03)], 0.9,
           shade(STAR_SLAB, 0.45))
    stroke(d, [iso(g + 0.03, 1 - g - 0.03), iso(g + 0.03, g + 0.03), iso(1 - g - 0.03, g + 0.03)], 0.9,
           lit(STAR_SLAB, 0.45))
    if f == 0:
        x, y = iso(0.42, 0.58)
        _lay(d, x, y, 12.0, 4.6, lit(STAR_SLAB, 0.1), r)
    elif f == 1:
        x, y = iso(0.6, 0.4)
        _lay(d, x, y, 11.0, 4.2, shade(STAR_SLAB, 0.25), r)
    elif f == 2:      # a plough of five
        _constellation(d, ((0.28, 0.62, True), (0.40, 0.58, False), (0.50, 0.48, False), (0.62, 0.44, True),
                           (0.70, 0.30, False)))
    else:             # a kite of four, a fifth beside it
        _constellation(d, ((0.36, 0.40, True), (0.54, 0.34, False), (0.62, 0.52, True), (0.42, 0.60, False),
                           (0.36, 0.40, True)))
        x, y = iso(0.70, 0.66)
        sparkle(d, x, y, 1.6, STAR_GOLD, core=(255, 248, 214))


def _nest(d, f, r):
    """A roc's nest on the eyries' earth, a cell across and low: a ring of sticks laid crossing one another round a
    hollow lined with down, each stick lit along its top; two great speckled eggs in it, broken shell, nothing but its
    down and a pebble, a feather or two caught in it. Drawn as sticks and hollow, so a nest never reads as a bush, and
    with no chick in it: the Aerie's Roc Hatchling is the one that has hatched."""
    shadow(d, 40, 94, 22, 7)
    stick = NEST_STICK
    cx, cy = 40.0, 88.0
    blob(d, [Ell(cx, cy, 19.5, 8.6), Ell(cx - 6.0, cy + 1.2, 10.5, 6.2), Ell(cx + 6.5, cy + 0.8, 10.5, 6.2)], stick,
         sh=(1.8, 1.6), tone=shade(stick, 0.7), lw=1.0 * PROP_INK)
    Ell(cx, cy - 1.2, 13.4, 5.0).draw(d, fill=shade(stick, 1.5))
    Ell(cx + 0.6, cy - 0.6, 11.4, 4.0).draw(d, fill=NEST_DOWN)
    Ell(cx - 2.0, cy - 1.6, 6.4, 1.9).draw(d, fill=lit(NEST_DOWN, 0.5))
    # the sticks along its back, behind what is in it
    for (a0, a1, rad) in ((200, 250, 1.0), (235, 285, 0.95), (275, 325, 1.0), (310, 355, 0.95)):
        p0 = (cx + math.cos(math.radians(a0)) * 17.5 * rad, cy + math.sin(math.radians(a0)) * 7.2 * rad)
        p1 = (cx + math.cos(math.radians(a1)) * 17.5 * rad, cy + math.sin(math.radians(a1)) * 7.2 * rad)
        stroke(d, [p0, p1], 1.3, shade(stick, 1.1))
        stroke(d, [(p0[0], p0[1] - 0.6), (p1[0], p1[1] - 0.6)], 0.6, lit(stick, 0.5))
    if f == 0:      # two great eggs, speckled
        for (x, y, rx, ry) in ((cx - 4.8, cy - 4.6, 5.0, 6.4), (cx + 4.4, cy - 3.6, 4.6, 5.8)):
            cel(d, Ell(x, y, rx, ry), EGG, sh=(1.2, 1.0), hi=(0.9, 0.9), hi_tone=(255, 252, 242), lw=0.85)
            for (ox, oy) in ((-1.2, -1.6), (1.1, 0.6), (-0.4, 2.0), (1.4, -2.2)):
                Ell(x + ox, y + oy, 0.6, 0.5).draw(d, fill=(170, 150, 120))
            Ell(x - rx * 0.4, y - ry * 0.5, rx * 0.22, ry * 0.18).draw(d, fill=(255, 255, 255))
    elif f == 1:    # broken shell
        for (x, y, flip) in ((cx - 4.0, cy - 2.4, 1), (cx + 4.6, cy - 1.8, -1)):
            shell = Poly([(x - 3.8 * flip, y + 1.2), (x - 3.6 * flip, y - 1.8), (x - 2.0 * flip, y - 0.4), (x - 0.8 * flip, y - 2.8),
                          (x + 0.6 * flip, y - 0.6), (x + 2.0 * flip, y - 2.4), (x + 3.4 * flip, y + 1.2), (x, y + 2.6)])
            cel(d, shell, EGG, sh=(0.7, 0.7), hi=(0.5, 0.5), hi_tone=(255, 252, 242), lw=0.75)
            Ell(x, y + 0.6, 2.2, 0.9).draw(d, fill=shade(EGG, 1.0))
    elif f == 2:    # nothing in it but its down and a pebble
        cel(d, Ell(cx + 3.0, cy - 1.8, 2.2, 1.6), (172, 166, 158), sh=(0.6, 0.5), hi=(0.4, 0.4), hi_tone=(214, 210, 204), lw=0.6)
        for (x, y) in ((cx - 5.0, cy - 2.2), (cx - 2.0, cy - 0.8)):
            Ell(x, y, 1.6, 0.9).draw(d, fill=(250, 246, 238))
    else:           # a feather or two
        for (x, y, a, ln) in ((cx - 3.0, cy - 2.6, -18, 12.0), (cx + 5.0, cy - 1.4, 200, 9.5)):
            leaf(d, x, y, a, ln, 3.0, (236, 236, 244), vein=True)
    # the sticks round its front, crossing one another
    for (a0, a1, rad) in ((345, 25, 1.0), (20, 70, 0.96), (55, 105, 1.0), (95, 140, 0.95), (130, 175, 1.0), (160, 210, 0.96)):
        p0 = (cx + math.cos(math.radians(a0)) * 17.5 * rad, cy + math.sin(math.radians(a0)) * 7.2 * rad)
        p1 = (cx + math.cos(math.radians(a1)) * 17.5 * rad, cy + math.sin(math.radians(a1)) * 7.2 * rad)
        stroke(d, [p0, p1], 1.4, shade(stick, 1.1))
        stroke(d, [(p0[0], p0[1] - 0.7), (p1[0], p1[1] - 0.7)], 0.6, lit(stick, 0.5))
    for (x0, y0, x1, y1) in (((21.5, 86.5, 16.5, 83.0), (58.0, 90.5, 63.5, 88.0)), ((22.0, 90.0, 17.0, 92.0),),
                             ((57.5, 85.5, 62.5, 82.0), (24.0, 92.5, 19.0, 94.5)), ((59.0, 89.0, 64.5, 90.5),))[f]:
        stroke(d, [(x0, y0), (x1, y1)], 1.3, shade(stick, 0.9))
        stroke(d, [(x0, y0 - 0.5), (x1, y1 - 0.5)], 0.5, lit(stick, 0.5))


def _lightning_rod(d, f, r):
    """A lightning rod, the Aerie's road light: a rod of brass, lit down its left, on a foot of stone corner on, a copper
    lead from its foot to a stake in the ground, a crackle of pale blue light jumping from its point, which lights the
    ground round it in the game (TerrainPainter), its glow laid on the rod. One has glass insulators on it, one a brass
    ball under its point, one a little vane; the crackle jumps another way from each."""
    brass = ROD_BRASS
    shadow(d, 40, 95.5, 12, 5)
    lay = d.sub()
    Tp, L, R = _vbox(lay, 0.34, 0.66, 0.34, 0.66, 0, 7.5, ROD_STONE)
    _chip(lay, *L(0.3, 0.1), 0.8, ROD_STONE)
    _chip(lay, *R(0.7, 0.15), 0.8, shade(ROD_STONE, 1.0), -1)
    _vcyl(lay, 40, 85.6, 3.8, 3.6, shade(brass, 0.3), ry=1.6)
    rod = Poly([(37.6, 83.0), (38.7, 30.5), (41.3, 30.5), (42.4, 83.0)])
    rod.draw(lay, fill=brass)
    _cyl_bands(lay, rod, 40, 2.4, brass, tones=(lit(brass, 0.9), lit(brass, 0.15), shade(brass, 0.8)))
    cel(lay, Poly([(38.9, 31.5), (40, 19.5), (41.1, 31.5)]), lit(brass, 0.35), sh=(0.5, 0.0), line=False)
    # the copper lead wound down it to a stake
    copper = (206, 112, 66)
    for y in (74.0, 77.0, 80.0):
        stroke(lay, arc_pts(40, y, 2.6, 1.0, 0, 180, 6), 0.8, copper)
    stroke(lay, [(42.4, 80.6), (46.0, 87.0), (52.0, 93.0)], 0.8, copper)
    stroke(lay, [(52.0, 93.0), (52.0, 96.4)], 1.4, (92, 88, 106))
    if f == 1:      # glass insulators
        for y in (50.0, 60.0, 70.0):
            cel(lay, Ell(40, y, 3.6, 1.5), (176, 222, 236), sh=(0.0, 0.6), tone=(110, 170, 196), line_color=(70, 110, 140), lw=0.4)
            Ell(38.6, y - 0.4, 0.9, 0.4).draw(lay, fill=(240, 252, 255))
    elif f == 2:    # a brass ball under its point
        cel(lay, Ell(40, 36.5, 3.8, 3.8), brass, sh=(1.2, 1.2), tone=shade(brass, 1.2), hi=(0.8, 0.8), hi_tone=lit(brass, 0.9),
            line=False)
        _glint(lay, 38.6, 35.0, 0.7)
    elif f == 3:    # a little vane
        cel(lay, Poly([(40.6, 44.0), (49.4, 41.5), (47.8, 44.6), (49.4, 47.8), (40.6, 46.6)]), shade(brass, 0.15), sh=(0.0, 0.8),
            tone=shade(brass, 1.0), line=False)
        stroke(lay, [(40.6, 45.3), (49.0, 44.6)], 0.4, shade(brass, 1.8))
    _done(d, lay, ink(shade(brass, 0.8)), 0.85)
    # the crackle at its point, and its glow on the rod
    _warmth(d, 40, 21, 14, LIGHTNING, 0.6, 1.0)
    Ell(40, 20, 6.0, 6.0).draw(d, fill=LIGHTNING + (96,))
    Ell(40, 20, 3.4, 3.4).draw(d, fill=LIGHTNING + (190,))
    arcs = (((40, 20), (44.5, 15.5), (42.5, 13.0), (47.5, 8.5)), ((40, 20), (35.5, 15.0), (37.5, 12.5), (33.0, 8.0)),
            ((40, 20), (43.5, 14.0), (39.5, 11.5), (42.0, 6.0)), ((40, 20), (36.0, 16.0), (39.0, 13.5), (35.5, 9.5)))[f]
    small = (((40, 20), (36.4, 17.2), (34.6, 18.6)), ((40, 20), (43.8, 17.8), (45.4, 19.0)),
             ((40, 20), (36.6, 17.6), (35.0, 15.2)), ((40, 20), (44.0, 17.0), (46.0, 18.4)))[f]
    stroke(d, list(arcs), 1.8, LIGHTNING)
    stroke(d, list(arcs), 0.7, (255, 255, 255))
    stroke(d, list(small), 1.1, LIGHTNING)
    stroke(d, list(small), 0.45, (255, 255, 255))
    Ell(40, 20, 1.8, 1.8).draw(d, fill=(255, 255, 255))


# ---------------------------------------------------------------------------
# The Shogunate (123-130: plans/mmo-zones-5-shogunate.md): the far east in spring. Its cherries in blossom and the
# petals fallen under them (a detail of the grass, its colour to the edge), its bamboo, its rice standing in water
# (built in rows, as the wheat is), the vermilion of its torii and its bridges, the stone lanterns that light its
# roads, and the white plaster walls of its town under blue-grey tiles. Its colours are named for it: a palette name
# is the module's, and a second binding of one repaints every tile that used the first (the Aerie's SLATE did).
# The maple (109, the Hollow's) stands on its shrine steps as it is.
# ---------------------------------------------------------------------------

SAKURA_PINKS = ((246, 183, 200), (231, 122, 155), (250, 208, 220), (252, 244, 246))   # sakura, deep pink, pale, white
SAKURA_BARK = (96, 60, 62)
PETAL_PINK = (246, 183, 200)
PETAL_DEEP = (234, 146, 172)
BAMBOO_CULM = (125, 181, 72)     # Tile.Bamboo.color
BAMBOO_NODE = (78, 120, 50)
BAMBOO_LEAF = (96, 156, 66)
PADDY_WATER = (124, 199, 180)    # Tile.Paddy.color
RICE_GREEN = (126, 192, 74)
VERMILION = (217, 66, 43)        # Tile.Torii.color
TORII_BLACK = (52, 44, 50)
SHIMENAWA = (222, 196, 128)      # a shrine's straw rope
LANTERN_STONE = (189, 185, 174)
LANTERN_GLOW = (255, 214, 140)   # Tile.StoneLantern.color, and its light's in TerrainPainter
SHOJI_WHITE = (243, 239, 230)    # not PLASTER, the town houses' cream
SHOJI_BEAM = (78, 56, 48)
SHOJI_PAPER = (250, 244, 224)
SHOJI_FOOT = (176, 172, 164)
RED_DECK = (196, 70, 50)         # Tile.RedPlanks.color


def _sakura(d, f, r):
    """A cherry in blossom: a dark trunk forking up into a crown of clumps (`_crown`) in sakura pink, in deep pink, in
    pale pink, the fourth white, inked as every tree is so that a crown as pale as that holds beside the green ones,
    blossom picked out over it in clusters a step off the crown's pink with a deeper heart. A round crown, one that
    spreads low at its sides, a broad low one, a tall one. Its four looks are scattered (Tile.Sakura.variantAt):
    by the usual rule an orchard of them was one colour."""
    col = SAKURA_PINKS[f]
    shadow(d, 40, 94, 22, 8)
    if f == 0:
        _trunk(d, 40, 96, 62, 4.0, SAKURA_BARK, lean=0.6, limbs=((28, 50, 2.0), (53, 47, 2.0)), knot=17)
        clumps = [(40, 21, 14, 11), (26, 34, 14, 12), (54, 33, 15, 12), (40, 38, 16, 12), (22, 50, 12, 9),
                  (58, 49, 12, 9), (40, 52, 17, 10)]
    elif f == 1:
        _trunk(d, 40, 96, 60, 4.0, SAKURA_BARK, lean=-0.8, limbs=((24, 46, 2.0), (56, 45, 2.0)))
        clumps = [(40, 20, 15, 11), (27, 31, 14, 11), (53, 31, 14, 11), (19, 46, 12, 10), (61, 45, 12, 10),
                  (40, 40, 17, 12), (27, 56, 12, 8), (53, 56, 12, 8)]
    elif f == 2:
        _trunk(d, 40, 96, 65, 4.4, SAKURA_BARK, lean=0.2, limbs=((22, 56, 2.0), (58, 55, 2.0)), roots=4)
        clumps = [(36, 29, 14, 11), (52, 30, 13, 11), (20, 42, 13, 11), (60, 42, 13, 11), (40, 42, 16, 12),
                  (14, 54, 9, 7), (66, 53, 9, 7), (30, 55, 15, 9), (51, 56, 15, 9)]
    else:
        _trunk(d, 40, 96, 63, 3.6, SAKURA_BARK, lean=-0.4, limbs=((32, 48, 1.8), (49, 45, 1.8)), knot=12)
        clumps = [(40, 13, 11, 9), (31, 25, 13, 11), (50, 24, 13, 11), (40, 35, 15, 11), (26, 45, 12, 10),
                  (54, 44, 12, 10), (40, 53, 15, 9)]
    bloom_col = mix(col, (255, 255, 255), 0.6) if f != 3 else (255, 255, 255)
    heart = shade(SAKURA_PINKS[1], 0.3)

    def blossom(L):
        rr = random.Random(5683 + f)
        for (x, y, rx, ry) in clumps:
            for _ in range(2):
                bx, by = x - rx * rr.uniform(0.1, 0.55), y - ry * rr.uniform(0.0, 0.5)
                flower(L, bx, by, bloom_col, 0.85, center=heart)
    _crown(d, clumps, col, deep=shade(col, 1.25), depth=0.18, extra=blossom)


def _petal(d, x, y, ang, k, col):
    """One fallen petal lying on the ground: a small notched oval, uninked."""
    a = math.radians(ang)
    ca, sa = math.cos(a), math.sin(a) * 0.5        # it lies on the ground: half as tall as it is across
    pts = []
    for (u, v) in ((-1.0, 0.0), (-0.6, -0.55), (0.1, -0.62), (0.75, -0.35), (1.0, -0.12), (0.82, 0.0),
                   (1.0, 0.12), (0.75, 0.35), (0.1, 0.62), (-0.6, 0.55)):
        px, py = u * 2.1 * k, v * 2.1 * k
        pts.append((x + px * ca - py * math.sin(a), y + px * sa + py * math.cos(a) * 0.5))
    Poly(pts).draw(d, fill=col)


def _petals(d, f, r):
    """Grass strewn with fallen cherry petals (a detail of the grass: GroundEdges.detailOf): the grass's own green to its
    edge and a clump of it, and over the rest of the cell the petals, lying in drifts of a soft pink with petals of two
    pinks heaped in each and loose ones between, a fifth to a quarter of the diamond pink, so a swathe of it is pink
    from a screen away (a drift or two a cell was a meadow with specks in it). Each mark is placed by what it really
    reaches (a drift's lobes and the petals tossed over it), no further out than 0.86 of the way to the edge: placed by
    its middle alone at 0.9, a petal came to two pixels of the diamond's top corner, and the grass's colour there was a
    level off what spills over an edge (GroundEdgesTest)."""
    ground_fill(d, GRASS)
    taken = []
    for (x, y) in spots(r, 1, 6.0, 8.6, 1.8, gap=14.0, lim=0.84, taken=taken):
        _clump(d, x, y, GRASS, r.uniform(0.85, 1.0))
    drift = mix(PETAL_PINK, GRASS, 0.12)
    for (x, y) in spots(r, (6, 7, 6, 7)[f], 9.4, 4.0, 4.0, gap=11.0, lim=0.86, taken=taken, tries=2400):
        k = r.uniform(0.8, 1.1)
        Ell(x + 0.8 * k, y + 1.2 * k, 6.8 * k, 2.4 * k).draw(d, fill=mix(GRASS, shade(GRASS, 1.0), 0.4))
        _lay(d, x, y, 8.6 * k, 3.2 * k, drift, r)
        for _ in range(6):
            _petal(d, x + r.uniform(-5.4, 5.4) * k, y + r.uniform(-1.6, 1.6) * k, r.uniform(0, 180), r.uniform(0.75, 0.95),
                   PETAL_DEEP if r.random() < 0.45 else lit(PETAL_PINK, 0.4))
    for (x, y) in spots(r, 12, 2.4, 1.8, 1.8, gap=6.0, lim=0.86, taken=taken):
        _petal(d, x, y, r.uniform(0, 180), r.uniform(0.85, 1.05), PETAL_PINK if r.random() < 0.6 else PETAL_DEEP)


def _bamboo(d, f, r):
    """Bamboo: three or four tall culms standing up out of the ground, jointed at their nodes, leaning a little apart,
    each lit down its left and in shade down its right, a swelling ring and a pale lip at every node; sprays of narrow
    leaves, two-toned and inked, hanging off their upper nodes and a crown of them at the top, the ground showing
    between them. One stand has a young shoot at its foot, one a culm broken off short. A culm is four pixels and more
    across at its foot: a stalk under two came out all ink, as the reeds' did."""
    shadow(d, 40, 94, 17, 5.5)
    culms = (
        ((-8, -4, 84, 4.6), (0, 1, 90, 5.0), (8, 6, 80, 4.4)),
        ((-11, -7, 78, 4.4), (-4, -1, 88, 4.8), (3, 3, 86, 4.8), (10, 9, 74, 4.2)),
        ((-7, -6, 86, 4.8), (1, 2, 82, 4.6), (9, 8, 88, 4.8)),
        ((-11, -9, 80, 4.4), (-4, -3, 90, 5.0), (4, 4, 52, 4.4), (11, 11, 84, 4.6)),
    )[f]

    def on(c, t):
        x0, lean, h, _ = c
        return (40 + x0 + lean * t * t, 95.5 - h * t)

    def sprays(front):
        for k, c in enumerate(culms):
            if f == 3 and k == 2:
                continue
            for (t, side, n) in ((0.62, -1, 3), (0.76, 1, 3), (0.9, -1, 4), (1.0, 1, 4)):
                if (k + int(t * 10)) % 2 == (1 if front else 0):
                    continue
                x, y = on(c, t)
                lay = d.sub()
                for j in range(n):
                    ang = (200 + j * 22 if side < 0 else -20 - j * 22) + (6 if front else -6)
                    col = BAMBOO_LEAF if (j + k) % 2 else lit(BAMBOO_LEAF, 0.3)
                    leaf(lay, x, y, ang, 11.0 - j * 0.8, 2.8, col if front else shade(col, 0.35), vein=False)
                _ring(lay, ink(BAMBOO_LEAF), 0.6)
                d.merge(lay)
    sprays(False)
    for k, c in enumerate(culms):
        w = c[3]
        broken = f == 3 and k == 2
        pts = [on(c, t) for t in (0.0, 0.35, 0.7, 1.0)]
        lay = d.sub()
        body = Limb(pts, [w, w * 0.9, w * 0.8, w * 0.65], cap=False)
        cel(lay, body, BAMBOO_CULM, sh=(w * 0.36, 0.0), hi=(w * 0.16, 0.0), hi_tone=lit(BAMBOO_CULM, 0.6), line=False)
        h = c[2]
        n = int(h / 12.5)
        for i in range(1, n + 1):
            t = i / (n + 0.6)
            x, y = on(c, t)
            ww = w * (1.0 - 0.35 * t) * 0.5
            stroke(lay, [(x - ww - 0.3, y), (x + ww + 0.3, y)], 1.3, BAMBOO_NODE)
            stroke(lay, [(x - ww, y - 1.2), (x + ww * 0.6, y - 1.2)], 0.7, lit(BAMBOO_CULM, 0.7))
        if broken:      # broken off short: the split end, pale inside
            x, y = pts[-1]
            ww = w * 0.65 * 0.5
            Poly([(x - ww, y + 1.5), (x - ww * 0.4, y - 2.4), (x + ww * 0.2, y + 0.2), (x + ww * 0.8, y - 1.6), (x + ww, y + 1.5)]).draw(
                lay, fill=(214, 220, 150))
        _ring(lay, ink(BAMBOO_CULM), 1.0)
        d.merge(lay)
    sprays(True)
    if f == 1:      # a young shoot at its foot, still in its sheath
        cel(d, Poly([(24.5, 96.5), (26.0, 86.0), (27.2, 80.5), (28.6, 86.0), (29.8, 96.5)]), (172, 150, 92), sh=(1.0, 0.0),
            hi=(0.5, 0.0), hi_tone=(214, 196, 132), lw=0.8)
        for y in (91.5, 86.5):
            stroke(d, [(25.0, y), (29.4, y - 0.6)], 0.5, (120, 100, 60))


def _paddy(d, f, r):
    """A rice paddy: standing water the colour of jade, the rice planted in it in rows along world x (three a cell, as a
    field's are), a tuft of young rice at steps along each row that come round with the cell (each row a third of a
    step further along than the last), its reflection under it, and a glint of the sky on the water between: walked
    through, as the wheat is (built in rows: GroundEdges takes no part)."""
    ground_fill(d, PADDY_WATER)
    n = 5
    glint = lit(PADDY_WATER, 0.45)
    for j in range(-1, FIELD_ROWS + 1):
        v0 = j / float(FIELD_ROWS)
        jj = j % FIELD_ROWS
        stroke(d, _row_pts(v0 + 0.17, 0.007, jj), 0.9, glint)
        for i in range(-2, n + 2):
            u = (i + 0.3 + jj / 3.0) / n
            x, y = iso(u, v0 + 0.03)
            stroke(d, [(x + 0.4, y + 1.0), (x + 0.4, y + 3.4)], 1.4, shade(PADDY_WATER, 0.3))
            Ell(x, y + 0.6, 2.6, 0.9).draw(d, fill=shade(PADDY_WATER, 0.18))
            k = 1.25 if (i + jj) % 2 else 1.1
            # the blades behind a shade deeper, then the tuft in front
            Poly([(x - 1.6 * k, y + 0.2), (x - 0.4 * k, y - 4.4 * k), (x + 0.6 * k, y - 0.6 * k), (x + 1.8 * k, y - 4.6 * k),
                  (x + 3.0 * k, y + 0.2)]).draw(d, fill=shade(RICE_GREEN, 0.55))
            Poly([(x - 2.6 * k, y + 0.4), (x - 2.2 * k, y - 3.6 * k), (x - 1.0 * k, y - 0.8 * k), (x - 0.1 * k, y - 5.2 * k),
                  (x + 0.9 * k, y - 0.8 * k), (x + 2.3 * k, y - 3.9 * k), (x + 2.7 * k, y + 0.4)]).draw(d, fill=RICE_GREEN)
            stroke(d, [(x - 0.1 * k, y - 0.2), (x - 0.1 * k, y - 4.4 * k)], 0.5, lit(RICE_GREEN, 0.5))


def _torii(d, f, r):
    """A torii, square to the eye, the tallest prop a cell allows: two vermilion posts on black feet, each lit down its
    left and in shade down its right, the lower lintel through them with its ends standing out, a strut between it and
    the upper lintel, which is a vermilion beam under a black cap swept up at both ends. One has a straw rope hung under
    its lower lintel with paper zigzags, one a plaque on its strut, one a little moss on its feet; all of them a gate from
    a screen away, inked round heavier."""
    lay = d.sub()
    _torii_parts(lay, f, r, d)
    for px in (26.0, 54.0):
        post = Poly([(px - 2.1, 87.5), (px - 1.6, 38.0), (px + 1.6, 38.0), (px + 2.1, 87.5)])
        clipped(lay, post, lambda layer, px=px: (
            Poly([(px + 0.4, 30), (px + 4, 30), (px + 4, 90), (px + 0.4, 90)]).draw(layer, fill=shade(VERMILION, 0.55)),
            Poly([(px - 1.4, 30), (px - 0.7, 30), (px - 0.7, 90), (px - 1.4, 90)]).draw(layer, fill=lit(VERMILION, 0.6))))
    stroke(lay, [(17.4, 33.6), (62.6, 33.6)], 0.6, lit(VERMILION, 0.6))
    stroke(lay, [(17.8, 20.4), (62.2, 20.4)], 0.6, lit(VERMILION, 0.6))
    _done(d, lay, ink(shade(TORII_BLACK, 0.4)), 1.05, rim=1.6)


def _stone_lantern(d, f, r):
    """A stone lantern on its post, the Shogunate's road light, each part a solid of grey stone lit on its left: a square
    foot corner on, a round post with its rings, a platform, the fire-box with its window lit warm on both faces we see,
    a roof like a broad hat, its corners turned up and its eaves in shade, and the jewel on top. It lights the ground round
    it in the game (TerrainPainter). One has moss on its roof, one a taller post, one a fire-box of two windows a face,
    one a little dish of offerings at its foot. Set out at even steps (Tile.StoneLantern.variantAt)."""
    stone = LANTERN_STONE
    shadow(d, 40, 95.5, 13, 5)
    lay = d.sub()
    tall = 6.0 if f == 2 else 0.0
    Tp, L, R = _vbox(lay, 0.35, 0.65, 0.35, 0.65, 0, 6, stone)
    _chip(lay, *L(0.7, 0.2), 0.8, stone)
    _vcyl(lay, 40, 85.4, 3.6, 21.0 + tall, stone)
    for y in (78.0, 70.0 - tall * 0.5):
        stroke(lay, arc_pts(40, y, 3.6, 1.4, 10, 170, 8), 0.7, shade(stone, 1.4))
    z = 30.5 + tall
    _vbox(lay, 0.31, 0.69, 0.31, 0.69, z, z + 4.0, stone)
    Tp, L, R = _vbox(lay, 0.35, 0.65, 0.35, 0.65, z + 4.0, z + 16.5, shade(stone, 0.1))
    wins = ((0.14, 0.44), (0.56, 0.86)) if f == 3 else ((0.22, 0.78),)
    for fn, dim in ((L, 0.0), (R, 0.45)):
        for (a, b) in wins:
            w = Poly([fn(a, 0.18), fn(b, 0.18), fn(b, 0.84), fn(a, 0.84)])
            w.draw(lay, fill=shade(LANTERN_GLOW, dim))
            if dim == 0.0:
                x, y = fn((a + b) / 2.0, 0.55)
                Ell(x - 0.4, y, (b - a) * 3.2, 2.8).draw(lay, fill=(255, 248, 220))
    # the roof: a broad hat with its corners turned up, its eaves in shade under it
    ry = 92.0 - (z + 16.5) + 0.5
    eave = Poly([(23.4, ry - 0.6), (28.5, ry + 2.6), (40.0, ry + 4.4), (51.5, ry + 2.6), (56.6, ry - 0.6), (40, ry + 1.2)])
    eave.draw(lay, fill=shade(stone, 1.6))
    roof = Poly([(23.4, ry - 1.0), (28.5, ry + 1.6), (40.0, ry + 2.8), (51.5, ry + 1.6), (56.6, ry - 1.0), (49.5, ry - 4.6),
                 (43.0, ry - 8.6), (37.0, ry - 8.6), (30.5, ry - 4.6)])
    roof.draw(lay, fill=stone)
    clipped(lay, roof, lambda layer: (Poly([(40, ry - 9), (60, ry - 9), (60, ry + 4), (40, ry + 4)]).draw(layer, fill=shade(stone, 1.1)),
                                      Poly([(22, ry - 1.4), (30.5, ry - 5.0), (37.0, ry - 9.0), (39.0, ry - 9.0), (31.5, ry - 3.4),
                                            (24.5, ry + 0.4)]).draw(layer, fill=lit(stone, 0.6))))
    stroke(lay, [(40, ry - 8.4), (40, ry + 2.6)], 0.5, shade(stone, 1.6))
    if f == 1:
        blob(lay, [Ell(33.5, ry - 4.2, 5.0, 2.0), Ell(40.0, ry - 6.8, 4.6, 1.8), Ell(46.5, ry - 3.4, 3.6, 1.5)], (112, 160, 84),
             sh=(0.6, 0.6), lw=0.5)
        for (x, y) in ((32.4, ry - 5.0), (38.6, ry - 7.6)):
            Ell(x, y, 1.6, 0.6).draw(lay, fill=lit((112, 160, 84), 0.7))
    cel(lay, Ell(40.0, ry - 11.0, 2.8, 2.6), stone, sh=(0.9, 0.9), tone=shade(stone, 1.2), hi=(0.5, 0.5), hi_tone=lit(stone, 0.8),
        line=False)
    cel(lay, Poly([(38.4, ry - 12.6), (40.0, ry - 16.2), (41.6, ry - 12.6)]), stone, sh=(0.6, 0.0), tone=shade(stone, 1.2),
        line=False)
    if f == 0:      # a little dish of offerings at its foot: two oranges and a coin
        x, y = iso(0.78, 0.62, 0)
        cel(lay, Ell(x, y, 4.6, 1.8), (196, 60, 52), sh=(0.0, 0.6), line=False)
        for (dx, c) in ((-1.4, (255, 160, 60)), (1.6, (255, 160, 60))):
            cel(lay, Ell(x + dx, y - 1.8, 1.8, 1.7), c, sh=(0.5, 0.5), hi=(0.4, 0.4), hi_tone=lit(c, 0.8), line=False)
    _done(d, lay, ink(shade(stone, 1.0)), 1.15)
    x, y = L(0.5, 0.5)
    _warmth(d, x + 2, y, 12, LANTERN_GLOW, 0.5)


def _shoji(d, f, r):
    """The Shogunate's wall (Tile.Shoji): white plaster between dark timbers on a footing of dressed stone, under the
    eaves of a blue-grey tiled roof, which is what it is from above. A paper screen in its lattice, a sliding door of
    dark boards, plain plaster with a beam across it, a window of upright slats, by where the cell is."""
    h = 50
    box(d, h, SLATE, shade(SHOJI_WHITE, 0.1), shade(SHOJI_WHITE, 1.2))
    for (P, Q, clip, tone) in _faces(h, 0.1, 1.2):
        def T(c, k=1.0):
            return shade(c, tone * k) if tone * k > 0.05 else c
        wood = T(SHOJI_BEAM, 0.7)
        foot = T(SHOJI_FOOT)
        Q(0, HW, 43, h).draw(d, fill=foot)
        stroke(d, [P(0, 43.5), P(HW, 43.5)], 0.8, lit(foot, 0.6))
        for a in (11, 26, 37):
            stroke(d, [P(a, 44.4), P(a, 49.2)], 0.8, shade(foot, 1.3))
        Q(0, HW, 6, 9.6).draw(d, fill=wood)
        Q(0, HW, 39.8, 43).draw(d, fill=wood)
        Q(0, 2.4, 6, 43).draw(d, fill=wood)
        Q(HW - 2.4, HW, 6, 43).draw(d, fill=wood)
        if f == 0:      # a paper screen in its lattice, lit warm from within
            Q(8.5, 31.5, 12.5, 38.0).draw(d, fill=wood)
            Q(10.0, 30.0, 14.0, 36.5).draw(d, fill=T(mix(SHOJI_PAPER, (255, 206, 128), 0.55), 0.6))
            Q(10.0, 30.0, 26.0, 36.5).draw(d, fill=T(mix(SHOJI_PAPER, (255, 226, 160), 0.4), 0.6))
            for a in (15.0, 20.0, 25.0):
                Q(a - 0.45, a + 0.45, 14.0, 36.5).draw(d, fill=wood)
            for b in (19.6, 25.2, 30.8):
                Q(10.0, 30.0, b - 0.45, b + 0.45).draw(d, fill=wood)
        elif f == 1:    # a sliding door of dark boards, a step of stone before it
            Q(9.5, 30.5, 11.5, 43).draw(d, fill=wood)
            door = T((120, 86, 66), 0.75)
            Q(11.5, 28.5, 13.5, 42.6).draw(d, fill=door)
            for a in (15.75, 20.0, 24.25):
                stroke(d, [P(a, 14.0), P(a, 42.2)], 0.7, shade(door, 1.2))
            stroke(d, [P(20.0, 13.5), P(20.0, 42.6)], 1.0, wood)
            Q(8.5, 31.5, 42.6, h).draw(d, fill=lit(foot, 0.5))
        elif f == 2:    # plain plaster, a beam across it, a red paper lantern hung from it
            Q(2.4, HW - 2.4, 22.0, 24.6).draw(d, fill=wood)
            lx, ly = P(20.0, 31.0)
            stroke(d, [P(20.0, 24.6), P(20.0, 26.4)], 0.6, T(SHOJI_BEAM, 0.6))
            red = T((214, 60, 52), 0.6)
            glow(d, lx, ly, 8.0, (255, 150, 90), strength=0.8)
            cel(d, Ell(lx, ly, 3.4, 4.4), red, sh=(1.0, 0.0), lw=0.8)
            for dy in (-2.0, 0.0, 2.0):
                stroke(d, sprite_arc(lx, ly + dy, 3.2, 0.8, 10, 170, 6), 0.4, shade(red, 0.6))
            Q(18.6, 21.4, 25.8, 26.9).draw(d, fill=T((40, 32, 36), 0.5))
            Q(18.6, 21.4, 35.2, 36.2).draw(d, fill=T((40, 32, 36), 0.5))
            Ell(lx - 1.0, ly - 1.2, 0.9, 1.6).draw(d, fill=lit(red, 0.7))
        else:           # a window of upright slats
            Q(9.0, 31.0, 15.0, 33.0).draw(d, fill=T((70, 54, 48), 0.6))
            for a in range(10, 31, 3):
                Q(a, a + 1.4, 15.0, 33.0).draw(d, fill=wood)
            Q(8.0, 32.0, 13.4, 15.0).draw(d, fill=wood)
            Q(8.0, 32.0, 33.0, 34.6).draw(d, fill=wood)
        _eaves(d, P, clip, SLATE, "slate", tone)
    _roof_top(d, h, _eaves_tone(SLATE), "slate", f)
    base_line(d, ink(shade(SHOJI_WHITE, 1.6)))


def _red_planks(d, f, r):
    """A bridge's deck of vermilion planks (the Shogunate's bridges, and its town's ways over its moat): the boardwalk's
    three boards to a cell, lacquered, their grain fainter. Built in pieces, as the boardwalk is."""
    _boards(d, f, r, RED_DECK, shade(RED_DECK, 1.5), lit_k=0.4)


# ---------------------------------------------------------------------------
# The Metropolis (131-138: plans/mmo-zones-6-metropolis.md): a night city on a grid of canals, dark, wet and
# saturated, lit by its own signs. Its asphalt the quietest and darkest ground in the game; its towers' walls dark
# glass between steel, their windows lit amber and cyan, the roofs a storey over them with a line of neon along their
# edge; the neon signs and vending machines that light the ground round them in the game; the stacks' server racks;
# the docks' containers in four colours; and the reactor's coolant, acid green, lit as lava is. Every colour here has a
# name of its own (a name is the module's: a second binding repaints every tile that read the first).
# ---------------------------------------------------------------------------

ASPHALT_TONE = (35, 42, 59)      # Tile.Asphalt.color, its layer's in GroundEdges
ASPHALT_SHEEN = (47, 56, 77)     # wet: a light lying on it
ASPHALT_SEAM = (27, 32, 46)
TOWER_GLASS = (52, 58, 84)       # Tile.Tower.color: dark glass
TOWER_STEEL = (98, 106, 132)     # its mullions, its spandrels, its parapet
TOWER_TOP = (70, 76, 100)        # the parapet's top
WINDOW_AMBER = (255, 210, 122)   # a window lit warm
WINDOW_CYAN = (124, 232, 246)    # ...and cold
ROOF_FELT = (84, 90, 112)        # Tile.Rooftop.color
NEON_SIGNS = ((255, 63, 164), (39, 224, 240), (255, 179, 71), (146, 232, 72))   # magenta, cyan, amber, green: their lights'
NEON_POST = (66, 70, 92)
VEND_BODY = (64, 80, 122)
VEND_GLOW = (220, 236, 255)      # Tile.Vending.color, and its light's in TerrainPainter
RACK_BODY = (30, 52, 60)         # Tile.ServerRack.color
CONTAINER_COLOURS = ((200, 70, 60), (60, 104, 176), (232, 184, 56), (36, 128, 124))   # red (Tile.Container.color), blue, yellow, teal
COOLANT_ACID = (146, 232, 72)    # Tile.Coolant.color, its layer's in GroundEdges
COOLANT_HOT = (222, 255, 146)
COOLANT_DEEP = (104, 196, 56)


def _asphalt(d, f, r):
    """Wet asphalt, near black, the Metropolis's ground, its own colour to its edge (its layer's, GroundEdges): a sheen
    lying on the wet where the sky's light falls (bluer than it), a puddle in two of the four catching a sign's colour
    faintly, a seam mended with a strip of tar. The quietest ground in the game and the darkest, so everything reads on
    it and the city's own lights are what colour it."""
    ground_fill(d, ASPHALT_TONE)
    taken = []
    for (x, y) in spots(r, 1, 14.0, 5.4, 5.4, gap=12.0, lim=0.8, taken=taken):
        _lay(d, x, y, 13.0, 5.0, mix(ASPHALT_TONE, ASPHALT_SHEEN, 0.6), r, lobes=3)
    if f in (1, 2):
        tint = ((176, 70, 150), (52, 170, 186))[f - 1]
        for (x, y) in spots(r, 1, 7.0, 2.6, 2.6, gap=14.0, lim=0.82, taken=taken):
            Ell(x, y, 6.4, 2.3).draw(d, fill=mix(ASPHALT_TONE, (18, 22, 32), 0.5))
            Ell(x - 0.4, y - 0.1, 5.4, 1.8).draw(d, fill=mix(ASPHALT_SHEEN, tint, 0.1))
            stroke(d, [(x - 3.2, y - 0.6), (x + 0.4, y - 1.0)], 0.7, mix(ASPHALT_SHEEN, (200, 210, 230), 0.25))
    if f in (0, 3):
        for (x, y) in spots(r, 1, 9.0, 2.4, 2.4, gap=12.0, lim=0.82, taken=taken):
            a, b = (x - 8.0, y + 1.6), (x + 8.0, y - 1.6)
            mid = ((a[0] + b[0]) / 2.0 + 1.2, (a[1] + b[1]) / 2.0 + 0.6)
            stroke(d, [a, mid, b], 2.2, ASPHALT_SEAM)
            stroke(d, [(a[0], a[1] - 0.9), (mid[0], mid[1] - 0.9), (b[0], b[1] - 0.9)], 0.6, ASPHALT_SHEEN)


def _glass_storeys(d, P, Q, tone, h, top_b, panes_lit, door=False):
    """A tower's face of dark glass between steel from `top_b` down to its foot: storeys of four panes between
    mullions, a spandrel of steel under each, a plinth at the foot. `panes_lit` says each pane's light, storey by
    storey from the top, four a storey: 0 dark (a glint on the glass), 1 amber, 2 cyan. With `door`, the lowest
    storey's middle two panes are a lit lobby door under a canopy. The spandrels, mullions and plinth are at the same
    heights in every variant and the faces of every height, so a wall of them is one wall."""
    def T(c, k=1.0):
        return shade(c, tone * k) if tone * k > 0.05 else c
    steel = T(TOWER_STEEL, 0.8)
    glass = T(TOWER_GLASS, 0.6)
    plinth = h - 6.0
    Q(0, HW, top_b, plinth).draw(d, fill=steel)
    Q(0, HW, plinth, h).draw(d, fill=T((58, 62, 82)))
    stroke(d, [P(0, plinth + 0.5), P(HW, plinth + 0.5)], 0.8, lit(steel, 0.4))
    rows, b = [], plinth
    while b - 13.5 >= top_b:          # storeys up from the plinth, so every face's line up with each other's
        rows.append((b - 11.0, b))
        b -= 13.5
    rows.reverse()
    for j, (b0, b1) in enumerate(rows):
        for i in range(4):
            a0, a1 = i * 10.0 + 0.8, (i + 1) * 10.0 - 0.8
            k = panes_lit[(j * 4 + i) % len(panes_lit)]
            if door and j == len(rows) - 1 and i in (1, 2):
                continue
            if k == 0:
                Q(a0, a1, b0, b1).draw(d, fill=glass)
                if (i + j) % 3 == 0:
                    Poly([P(a0 + 1.0, b0 + 6.0), P(a0 + 4.6, b0 + 1.0), P(a0 + 6.4, b0 + 1.0), P(a0 + 2.8, b0 + 6.0)]).draw(
                        d, fill=lit(glass, 0.45))
            else:
                col = WINDOW_AMBER if k == 1 else WINDOW_CYAN
                Q(a0, a1, b0, b1).draw(d, fill=shade(col, tone * 0.25) if tone > 0.05 else col)
                Q(a0, a1, b0, b0 + 1.6).draw(d, fill=lit(col, 0.6))     # its blind's lit edge
        if door and j == len(rows) - 1:
            Q(10.8, 29.2, b0 - 1.0, b1).draw(d, fill=T((40, 44, 62)))
            Q(12.0, 28.0, b0 + 1.2, b1).draw(d, fill=shade(WINDOW_AMBER, tone * 0.25) if tone > 0.05 else WINDOW_AMBER)
            stroke(d, [P(20.0, b0 + 1.2), P(20.0, b1)], 0.9, T((40, 44, 62)))
            Q(9.0, 31.0, b0 - 3.6, b0 - 1.4).draw(d, fill=lit(steel, 0.5))      # the canopy over it
            Q(9.0, 31.0, b0 - 1.4, b0 - 0.6).draw(d, fill=NEON_SIGNS[1] if tone < 0.5 else shade(NEON_SIGNS[1], 0.4))


# Which panes of a tower's face are lit, by its variant: amber, cyan, dark (only glints), and the door's
TOWER_PANES = ((1, 0, 1, 1, 0, 1, 0, 0, 1, 1, 0, 1),
               (0, 2, 2, 0, 2, 0, 0, 2, 2, 0, 2, 2),
               (0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0),
               (0, 1, 0, 0, 0, 0, 2, 0, 1, 0, 0, 0))


def _tower(d, f, r):
    """A tower's wall (Tile.Tower): dark glass between steel, its storeys' panes lit amber, lit cyan, dark but for a glint,
    or a lit lobby door at its foot under a canopy edged in neon, by where the cell is; a plinth of dark steel at its foot,
    a coping of steel along its top, and its top the parapet of the roof over it. A building's ring of wall round a roof a
    storey higher, and the face of the Metropolis's range of towers. Its windows are painted, not the game's lights."""
    h = 54
    box(d, h, TOWER_TOP, shade(TOWER_GLASS, 0.1), shade(TOWER_GLASS, 0.9))
    for (P, Q, clip, tone) in _faces(h, 0.1, 0.9):
        Q(0, HW, 0, 4.0).draw(d, fill=shade(TOWER_STEEL, tone * 0.8))      # the coping
        stroke(d, [P(0, 0.6), P(HW, 0.6)], 0.8, lit(TOWER_STEEL, 0.4))
        _glass_storeys(d, P, Q, tone, h, 4.0, TOWER_PANES[f], door=(f == 3))
        if f in (0, 2):     # an air conditioner hung under a window: a box, its grille, its fan
            unit = shade((176, 182, 196), tone * 0.8) if tone > 0.05 else (176, 182, 196)
            a0 = 22.0 if f == 0 else 12.0
            Q(a0, a0 + 7.0, 20.0, 25.0).draw(d, fill=unit)
            Q(a0, a0 + 7.0, 20.0, 21.0).draw(d, fill=lit(unit, 0.5))
            x, y = P(a0 + 4.6, 22.6)
            Ell(x, y, 1.7, 1.7).draw(d, fill=shade(unit, 0.9))
            stroke(d, [P(a0 + 1.0, 21.8), P(a0 + 1.0, 24.0)], 0.5, shade(unit, 0.7))
            stroke(d, [P(a0 + 2.2, 21.8), P(a0 + 2.2, 24.0)], 0.5, shade(unit, 0.7))
    x, y = iso(0.5, 0.5, h)
    stroke(d, [iso(0.06, 0.94, h), iso(0.94, 0.94, h)], 0.7, lit(TOWER_TOP, 0.3))
    base_line(d, ink(shade(TOWER_GLASS, 0.9)))


def _rooftop(d, f, r):
    """A tower's flat roof a storey over its walls (Tile.Rooftop): grey felt, a seam across it, and in the middle of the
    cell what one variant has that the others don't (a vent, a water tank's round lid, a skylight, nothing: anything more
    is a lattice from a screen away); its faces a parapet with a line of neon along its top (magenta on the lit face,
    cyan on the shaded one, in every variant, so the neon traces the roofline) over storeys of glass as a tower's. Only
    the top of a face shows over the walls round it, eighteen pixels over a tower's."""
    h = 72
    box(d, h, ROOF_FELT, shade(TOWER_GLASS, 0.1), shade(TOWER_GLASS, 0.9))
    for k, (P, Q, clip, tone) in enumerate(_faces(h, 0.1, 0.9)):
        Q(0, HW, 0, 5.0).draw(d, fill=shade(TOWER_STEEL, tone * 0.8))      # the parapet
        Q(0, HW, 1.4, 2.9).draw(d, fill=NEON_SIGNS[k])                     # its neon, which isn't shaded
        Q(0, HW, 2.9, 3.5).draw(d, fill=lit(NEON_SIGNS[k], 0.6))
        _glass_storeys(d, P, Q, tone, h, 5.0, TOWER_PANES[(f + 1) % 3])
    # the felt's seam, and its one thing
    stroke(d, [iso(0.5, 0.04, h), iso(0.5, 0.96, h)], 0.7, shade(ROOF_FELT, 0.25))
    x, y = iso(0.5, 0.5, h)
    if f == 0:      # a vent: a low box, louvred
        _iso_box(d, 0.36, 0.64, 0.38, 0.62, h, h + 5, shade(ROOF_FELT, 0.2))
        for t in (0.3, 0.55, 0.8):
            a, b = iso(0.36, 0.62, h + 5 - t * 5), iso(0.64, 0.62, h + 5 - t * 5)
            stroke(d, [a, b], 0.6, shade(ROOF_FELT, 1.0))
    elif f == 1:    # a water tank, seen from above: its round lid on its drum
        cel(d, Ell(x, y + 1.0, 8.6, 4.4), shade(ROOF_FELT, 0.5), sh=(1.4, 1.0), lw=0.9)
        cel(d, Ell(x, y - 2.0, 8.0, 4.0), lit(ROOF_FELT, 0.4), sh=(1.2, 0.8), lw=0.9)
        Ell(x, y - 2.0, 2.0, 1.0).draw(d, fill=shade(ROOF_FELT, 0.8))
    elif f == 2:    # a skylight, lit from below
        Poly([iso(0.36, 0.36, h), iso(0.64, 0.36, h), iso(0.64, 0.64, h), iso(0.36, 0.64, h)]).draw(d, fill=TOWER_STEEL)
        Poly([iso(0.40, 0.40, h), iso(0.60, 0.40, h), iso(0.60, 0.60, h), iso(0.40, 0.60, h)]).draw(d, fill=WINDOW_CYAN)
        stroke(d, [iso(0.5, 0.40, h), iso(0.5, 0.60, h)], 0.7, TOWER_STEEL)
    base_line(d, ink(shade(TOWER_GLASS, 0.9)))


def _neon_tube(d, pts, col, w=1.7, closed=False):
    """A tube of neon through `pts`: its colour, a white-hot core down it."""
    if closed:
        pts = list(pts) + [pts[0]]
    stroke(d, pts, w, col)
    stroke(d, pts, w * 0.36, mix(col, (255, 255, 255), 0.75))


def _neon_sign(d, f, r):
    """A neon sign on its post (Tile.NeonSign), magenta, cyan, amber or green by its variant, which is the colour of its
    light in the game too (TerrainPainter): a panel framed in dark steel, its face the tube's colour washes, square to
    the eye, the tube bent round its edge and into a picture (a cocktail glass, an arrow, a steaming cup, a cross), each tube
    white-hot down its middle; a slim post with a cable down it on a bolted foot. The green one's last letter is out. Set
    out at even steps (down a pass, against a shop's faces), so its variant is scattered."""
    col = NEON_SIGNS[f]
    post = NEON_POST
    shadow(d, 40, 95, 11, 4.6)
    lay = d.sub()
    _vbox(lay, 0.40, 0.60, 0.40, 0.60, 0, 4.5, shade(post, 0.2))
    for (u, v) in ((0.44, 0.58), (0.58, 0.44)):
        _nail(lay, *iso(u, v, 4.5), 0.8, (150, 156, 178))
    _vcyl(lay, 40, 88.0, 1.8, 33.0, post, ry=0.8, cap=False)
    stroke(lay, [(41.4, 87), (41.6, 58), (43.4, 55)], 0.6, (30, 30, 44))
    # the panel, square to the eye as a banner is, its thickness stepping back up and to the right
    x0, y0, x1, y1 = 28.5, 22.0, 51.5, 57.0
    frame = (40, 38, 60)
    Poly([(x0 + 1.0, y0), (x0 + 3.4, y0 - 2.0), (x1 + 2.4, y0 - 2.0), (x1, y0)]).draw(lay, fill=(96, 98, 130))
    Poly([(x1, y0), (x1 + 2.4, y0 - 2.0), (x1 + 2.4, y1 - 2.0), (x1, y1)]).draw(lay, fill=(24, 22, 38))
    cel(lay, RRect(x0, y0, x1, y1, 1.6), frame, sh=None, line=False)
    panel = RRect(x0 + 1.8, y0 + 1.8, x1 - 1.8, y1 - 1.8, 1.0)
    panel.draw(lay, fill=mix((24, 22, 40), col, 0.2))
    clipped(lay, panel, lambda layer: Poly([(x0, y0), (x0 + 12, y0), (x0 + 4, y1), (x0, y1)]).draw(
        layer, fill=mix((24, 22, 40), col, 0.32)))
    _neon_tube(lay, [(x0 + 3.2, y0 + 3.2), (x1 - 3.2, y0 + 3.2), (x1 - 3.2, y1 - 3.2), (x0 + 3.2, y1 - 3.2)], col, 1.5,
               closed=True)
    stroke(lay, [(x0 + 0.6, y0 + 0.5), (x1 - 0.6, y0 + 0.5)], 0.6, (110, 112, 148))

    def P(s, t):
        return (x0 + 6.0 + (x1 - x0 - 12.0) * s, y0 + 6.5 + (y1 - y0 - 13.0) * t)
    if f == 0:      # a cocktail glass, an olive in it
        _neon_tube(lay, [P(0.08, 0.05), P(0.92, 0.05), P(0.5, 0.55), P(0.08, 0.05)], col)
        _neon_tube(lay, [P(0.5, 0.55), P(0.5, 0.92)], col)
        _neon_tube(lay, [P(0.28, 0.95), P(0.72, 0.95)], col)
        Ell(*P(0.62, 0.22), 1.3, 1.3).draw(lay, fill=(160, 240, 120))
    elif f == 1:    # an arrow pointing in
        _neon_tube(lay, [P(0.05, 0.5), P(0.7, 0.5)], col)
        _neon_tube(lay, [P(0.42, 0.12), P(0.92, 0.5), P(0.42, 0.88)], col)
    elif f == 2:    # a cup, its steam rising
        _neon_tube(lay, [P(0.12, 0.42), P(0.2, 0.95), P(0.68, 0.95), P(0.76, 0.42), P(0.12, 0.42)], col)
        _neon_tube(lay, [P(0.76, 0.55), P(0.94, 0.62), P(0.74, 0.8)], col)
        for k in (0.3, 0.55):
            _neon_tube(lay, [P(k, 0.32), P(k + 0.08, 0.18), P(k - 0.02, 0.05)], col, 1.3)
    else:           # a cross, a word under it, its last letter gone dark
        _neon_tube(lay, [P(0.5, 0.0), P(0.5, 0.62)], col, 2.2)
        _neon_tube(lay, [P(0.28, 0.31), P(0.72, 0.31)], col, 2.2)
        for i in range(4):
            a, b = P(0.06 + i * 0.24, 0.84), P(0.2 + i * 0.24, 0.84)
            if i < 3:
                _neon_tube(lay, [a, b], col, 1.3)
            else:
                stroke(lay, [a, b], 1.3, shade(col, 1.9))
    for x in (x0 + 1.0, x1 - 1.0):
        _nail(lay, x, y0 + 1.0, 0.6, (120, 124, 150))
        _nail(lay, x, y1 - 1.0, 0.6, (120, 124, 150))
    _done(d, lay, ink(shade(post, 0.9)), 1.15)
    _warmth(d, 40, 40, 15, col, 0.3, 1.0)


def _vending(d, f, r):
    """A vending machine, corner on (Tile.Vending): a tall box of painted steel in its variant's colour, its front (the
    face toward +y, which the camera sees) a window lit from inside onto three shelves of cans and bottles, a band of
    light across its head, buttons lit beside the window and the dark mouth it drops a can into; a stripe swept down its
    side. One has a can left standing on top, one a dent and a sticker, one a crushed can at its foot, one a note taped
    to the glass. A small cold light of its own in the game."""
    body = (VEND_BODY, (168, 44, 62), (34, 122, 96), (110, 70, 160))[f]
    shadow(d, 40, 95.5, 17, 6.5)
    lay = d.sub()
    Tp, L, R = _vbox(lay, 0.30, 0.70, 0.36, 0.66, 0, 41, body, top=lit(body, 0.4))

    def Lq(s0, s1, t0, t1):
        return Poly([L(s0, t0), L(s1, t0), L(s1, t1), L(s0, t1)])

    def Rq(s0, s1, t0, t1):
        return Poly([R(s0, t0), R(s1, t0), R(s1, t1), R(s0, t1)])
    # the head: a band of light with a stripe of the body's colour through it
    Lq(0.04, 0.96, 0.04, 0.16).draw(lay, fill=lit(body, 1.3))
    Lq(0.04, 0.96, 0.08, 0.12).draw(lay, fill=body)
    # the window, lit, three shelves of cans
    win = Lq(0.08, 0.66, 0.2, 0.68)
    win.draw(lay, fill=VEND_GLOW)
    for i, t in enumerate((0.32, 0.46, 0.6)):
        stroke(lay, [L(0.08, t + 0.02), L(0.66, t + 0.02)], 0.8, shade(VEND_GLOW, 1.4))
        for j, s in enumerate((0.15, 0.27, 0.39, 0.51, 0.6)):
            x, y = L(s, t)
            c = NEON_SIGNS[(i * 2 + j + f) % 4] if (i + j) % 3 else (232, 236, 244)
            cel(lay, RRect(x - 1.3, y - 3.6, x + 1.3, y + 0.2, 0.6), c, sh=(0.6, 0.0), line=False)
            Ell(x - 0.4, y - 2.6, 0.4, 0.8).draw(lay, fill=lit(c, 1.2))
    clipped(lay, win, lambda layer: Poly([L(0.1, 0.2), L(0.2, 0.2), L(0.14, 0.68), L(0.04, 0.68)]).draw(
        layer, fill=(255, 255, 255, 150)))
    stroke(lay, [L(0.08, 0.2), L(0.66, 0.2), L(0.66, 0.68)], 0.7, shade(body, 1.6))
    # the buttons and the coin slot
    Lq(0.73, 0.93, 0.22, 0.56).draw(lay, fill=shade(body, 0.9))
    for k in range(4):
        x, y = L(0.83, 0.27 + k * 0.07)
        Ell(x, y, 1.0, 0.7).draw(lay, fill=((120, 240, 140), (255, 210, 90), (255, 255, 255), (255, 110, 130))[(k + f) % 4])
    x, y = L(0.83, 0.62)
    stroke(lay, [(x, y - 1.6), (x, y + 1.0)], 0.8, (24, 22, 30))
    # the mouth it drops a can into
    Lq(0.12, 0.62, 0.74, 0.86).draw(lay, fill=(22, 20, 30))
    stroke(lay, [L(0.12, 0.74), L(0.62, 0.74)], 0.6, lit(body, 0.8))
    # its side: a stripe swept down it, a vent
    stripe = lit(body, 0.9) if f != 1 else (250, 214, 92)
    Poly([R(0.0, 0.3), R(1.0, 0.12), R(1.0, 0.28), R(0.0, 0.48)]).draw(lay, fill=mix(shade(body, 1.5), stripe, 0.55))
    for k in range(4):
        stroke(lay, [R(0.35, 0.66 + k * 0.06), R(0.75, 0.66 + k * 0.06)], 0.6, shade(body, 2.4))
    if f == 0:      # a can left standing on top
        x, y = Tp(0.55, 0.5)
        _vcyl(lay, x, y, 1.9, 5.0, (232, 60, 70), ry=0.8, top=(220, 224, 232))
    elif f == 1:    # a dent in its side, and a sticker
        Ell(*R(0.6, 0.62), 2.6, 1.8).draw(lay, fill=shade(body, 2.0))
        stroke(lay, arc_pts(*R(0.6, 0.62), 2.6, 1.8, 200, 330, 6), 0.5, lit(body, 0.8))
        cel(lay, Ell(*R(0.3, 0.75), 2.4, 2.4), (255, 230, 90), sh=None, line_color=(160, 110, 40), lw=0.5)
        Ell(*R(0.3, 0.75), 0.8, 0.8).draw(lay, fill=(60, 40, 30))
    elif f == 3:    # a note taped to the glass
        x, y = L(0.46, 0.4)
        cel(lay, Poly([(x - 3.4, y - 3.6), (x + 3.0, y - 4.4), (x + 3.4, y + 2.6), (x - 3.0, y + 3.4)]), (252, 250, 236),
            sh=None, line_color=(150, 150, 170), lw=0.4)
        for k in range(3):
            stroke(lay, [(x - 2.2, y - 1.8 + k * 1.6), (x + 1.8, y - 2.3 + k * 1.6)], 0.4, (90, 90, 120))
    _done(d, lay, ink(shade(body, 0.9)), 1.2)
    if f == 2:      # a crushed can at its foot
        can = d.sub()
        cel(can, Poly([(23.0, 95.4), (27.6, 94.0), (28.8, 96.6), (24.4, 98.2)]), (60, 190, 120), sh=(0.8, 0.6),
            line_color=ink((60, 190, 120)), lw=0.6)
        Ell(28.2, 95.2, 1.0, 1.2).draw(can, fill=(210, 214, 224))
        d.merge(can)
    x, y = L(0.37, 0.44)
    _warmth(d, x, y, 11, VEND_GLOW, 0.3, 1.2)


def _server_rack(d, f, r):
    """A server rack (Tile.ServerRack): a tall cabinet of dark steel corner on, both faces the camera sees a door of mesh
    with rows of small lights behind it, green and cyan and a few amber, in a pattern by its variant (scattered: the
    stacks set them out in long rows), each light washing the mesh round it; a lit handle, a vent along its foot, a
    ribbed top. One has a red light, the alarm, one cables looped over its top, one a note stuck on its door, one a mug
    left on it. Not a light of the game's: rows of them would use the light pool up."""
    body = RACK_BODY
    shadow(d, 40, 95.5, 21, 7.5)
    lay = d.sub()
    h = 44.0      # its back corner sharp, as high as the old rounded cabinet's top
    Tp, L, R = _vbox(lay, 0.18, 0.82, 0.18, 0.82, 0, h, body, top=lit(body, 0.5), tones=(0.0, 0.7))
    for fn, faced in ((L, 0), (R, 1)):
        door = Poly([fn(0.08, 0.07), fn(0.92, 0.07), fn(0.92, 0.86), fn(0.08, 0.86)])
        door.draw(lay, fill=shade(body, 0.6 + 0.5 * faced))

        def mesh(layer, fn=fn, faced=faced):
            for j in range(7):
                t = 0.14 + j * 0.105
                stroke(layer, [fn(0.08, t + 0.04), fn(0.92, t + 0.04)], 0.4, shade(body, 1.6))
                for i in range(5):
                    s = 0.16 + i * 0.16
                    on = (i * 3 + j * 5 + f * 7 + faced * 2) % 7
                    if on < 4:
                        c = ((96, 238, 120), (80, 224, 240), (96, 238, 120), (255, 196, 90))[on if (i + j + f) % 5 else 3]
                        if f == 1 and (i, j) == (1, 1) and faced == 0:
                            c = (255, 70, 70)
                        x, y = fn(s, t)
                        Ell(x, y, 1.9, 1.3).draw(layer, fill=mix(shade(body, 0.6 + 0.5 * faced), c, 0.22))
                        Ell(x, y, 0.85, 0.65).draw(layer, fill=c if faced == 0 else shade(c, 0.3))
        clipped(lay, door, mesh)
        stroke(lay, [fn(0.86, 0.3), fn(0.86, 0.55)], 0.9, lit(body, 1.4) if faced == 0 else lit(body, 0.6))
        for k in range(5):
            stroke(lay, [fn(0.12 + k * 0.17, 0.9), fn(0.2 + k * 0.17, 0.9)], 0.7, shade(body, 1.8))
    for k in range(5):
        stroke(lay, [Tp(0.12, 0.15 + k * 0.17), Tp(0.88, 0.15 + k * 0.17)], 0.5, shade(lit(body, 0.5), 0.8))
    if f == 1:
        x, y = L(0.3, 0.97)
        cel(lay, Poly([(x - 2.4, y - 1.2), (x + 2.4, y - 2.4), (x + 2.4, y - 0.6), (x - 2.4, y + 0.6)]), (250, 210, 70), sh=None,
            line_color=(120, 90, 30), lw=0.4)
    elif f == 2:    # cables looped over its top, down its back
        for (a, b, c) in (((0.3, 0.2), (0.5, 0.0), (0.75, 0.15)), ((0.25, 0.4), (0.45, 0.25), (0.8, 0.35))):
            pts = [Tp(*a), (Tp(*b)[0], Tp(*b)[1] - 5.0), Tp(*c)]
            stroke(lay, pts, 1.3, ((60, 120, 220), (230, 200, 60))[a[1] > 0.3])
    elif f == 3:    # a note stuck on its door, and a mug left on top
        x, y = L(0.5, 0.42)
        cel(lay, Poly([(x - 2.6, y - 2.8), (x + 2.6, y - 3.6), (x + 2.6, y + 1.8), (x - 2.6, y + 2.6)]), (255, 236, 110), sh=None,
            line_color=(150, 120, 40), lw=0.4)
        stroke(lay, [(x - 1.6, y - 1.2), (x + 1.6, y - 1.8)], 0.4, (120, 90, 40))
        x, y = Tp(0.4, 0.55)
        _vcyl(lay, x, y, 2.2, 3.8, (236, 236, 244), ry=1.0, top=(110, 70, 50))
        stroke(lay, arc_pts(x + 2.2, y - 2.0, 1.2, 1.2, -80, 80, 6), 0.5, (200, 200, 214))
    _done(d, lay, ink(shade(body, 0.5)), 1.2)


RUST = (150, 82, 46)


def _container(d, f, r):
    """A shipping container (Tile.Container): a ribbed steel box lower than a wall, in red, blue, yellow or teal by its
    variant (scattered: stacked in clumps it is the docks' stack yard, and a clump of one colour read as a block of it).
    Its ribs lit down one side and shaded down the other, a corner casting at each corner, rust running down from its top
    rail and gathered at its foot; its doors on the face the camera sees lit, their locking bars and handles, and a
    stencilled code on the other; its top ribbed across, a rust stain on it in one of the four."""
    h = 34
    col = CONTAINER_COLOURS[f]
    box(d, h, lit(col, 0.2), shade(col, 0.1), shade(col, 1.0))
    rust_on = (0.55, 0.45, 0.7, 0.5)[f]
    for k, (P, Q, clip, tone) in enumerate(_faces(h, 0.1, 1.0)):
        face = shade(col, tone) if tone > 0.05 else shade(col, 0.1)
        rust = mix(face, shade(RUST, tone * 0.8) if tone > 0.05 else RUST, rust_on)

        def paint(layer):
            for a in range(2, 40, 4):           # the ribs: a pressed channel, lit on its left, its right in shade
                Q(a, a + 1.4, 3.0, h - 3.0).draw(layer, fill=lit(face, 0.3))
                Q(a + 1.4, a + 2.6, 3.0, h - 3.0).draw(layer, fill=shade(face, 0.4))
            # rust running down from the top rail, and gathered at the foot
            for (a, ln) in ((7.0, 9.0), (21.0, 5.0), (30.5, 12.0)):
                Poly([P(a - 1.2, 2.6), P(a + 1.2, 2.6), P(a + 0.5, 2.6 + ln), P(a, 2.6 + ln + 1.6), P(a - 0.5, 2.6 + ln)]
                     ).draw(layer, fill=rust)
            for (a0, a1, up) in ((3.0, 12.0, 4.0), (24.0, 33.0, 2.6)):
                Poly([P(a0, h - 2.6), P(a0 + 2.0, h - 2.6 - up), P((a0 + a1) / 2.0, h - 2.6 - up * 1.2),
                      P(a1 - 1.6, h - 2.6 - up * 0.6), P(a1, h - 2.6)]).draw(layer, fill=rust)
            Q(0, HW, 0, 2.6).draw(layer, fill=lit(face, 0.45))            # the top rail
            Q(0, HW, 2.6, 3.2).draw(layer, fill=shade(face, 0.6))
            Q(0, HW, h - 2.8, h).draw(layer, fill=shade(face, 0.75))      # the bottom rail
            for a0 in (0.0, HW - 3.6):                                     # a corner casting at each corner
                for (b0, b1) in ((0.0, 3.4), (h - 3.4, h)):
                    Q(a0, a0 + 3.6, b0, b1).draw(layer, fill=shade(face, 0.85))
                    Q(a0 + 1.1, a0 + 2.5, b0 + 0.9, b1 - 0.9).draw(layer, fill=shade(face, 1.6))
            if k == 0:                                                     # the doors: their bars, handles, the seam
                stroke(layer, [P(20.0, 3.2), P(20.0, h - 2.8)], 0.9, shade(face, 1.1))
                for a in (8.0, 15.5, 24.5, 32.0):
                    Q(a - 0.9, a + 0.9, 3.4, h - 3.0).draw(layer, fill=shade(face, 0.95))
                    Q(a - 0.9, a - 0.1, 3.4, h - 3.0).draw(layer, fill=lit(face, 0.2))
                    Q(a - 2.6, a + 0.9, 16.0, 17.8).draw(layer, fill=shade(face, 1.2))
                    Q(a - 2.6, a + 0.9, 16.0, 16.6).draw(layer, fill=lit(face, 0.35))
            else:                                                          # a code stencilled on, in white
                ink_c = mix((236, 236, 230), face, 0.25)
                for (a0, a1) in ((6.0, 9.0), (10.4, 13.0), (14.4, 18.4), (19.8, 22.4), (25.2, 28.0)):
                    Q(a0, a1, 9.0, 13.6).draw(layer, fill=ink_c)
                Q(6.0, 18.4, 15.6, 16.8).draw(layer, fill=ink_c)
        clipped(d, clip, paint)

    def top_paint(layer):
        top(h, grow=TOP_GROW).draw(layer, fill=lit(col, 0.2))
        for k in range(1, 6):                   # the top's ribs, across
            u = k / 6.0
            stroke(layer, [iso(u, 0.04, h), iso(u, 0.96, h)], 1.0, shade(col, 0.25))
            stroke(layer, [iso(u + 0.02, 0.04, h), iso(u + 0.02, 0.96, h)], 0.6, lit(col, 0.45))
        for (u, v) in ((0.06, 0.06), (0.94, 0.06), (0.06, 0.94), (0.94, 0.94)):
            x, y = iso(u, v, h)
            Ell(x, y, 2.6, 1.3).draw(layer, fill=shade(col, 0.8))
        if f == 2:
            x, y = iso(0.45, 0.55, h)
            gt_lay = [Ell(x, y, 7.0, 2.4), Ell(x + 4.0, y + 1.0, 4.0, 1.8), Ell(x - 4.0, y - 0.6, 3.6, 1.4)]
            for e_ in gt_lay:
                e_.draw(layer, fill=mix(lit(col, 0.2), RUST, 0.45))
    clipped(d, top(h, grow=TOP_GROW), top_paint)
    base_line(d, ink(shade(col, 1.0)))


def _coolant(d, f, r):
    """The reactor's coolant (Tile.Coolant): acid-green liquid, four frames of an animation, its own colour to its edge
    (its layer's, GroundEdges): two swirls of its brightest drifting and curling over their own shade, and a bubble
    rising, swelling and bursting; lit as lava is in the game."""
    ground_fill(d, COOLANT_ACID)
    swirls = spots(r, 2, 8.0, 3.0, 3.2, gap=16.0, lim=0.86, taken=[])
    for i, (x, y) in enumerate(swirls):
        s = (f + i * 2) % 4
        x2, y2 = x + (s - 1.5) * 0.9, y - (s - 1.5) * 0.4
        w = 12.0
        pts = [(x2 - w / 2.0 + w * j / 10.0, y2 + math.sin(j / 10.0 * math.pi * 2 + s * 0.6) * 1.0) for j in range(11)]
        taper = [0.2 + 0.8 * math.sin(math.pi * j / 10.0) for j in range(11)]
        Limb([(px, py + 1.2) for (px, py) in pts], [t * 0.8 for t in taper], cap=False).draw(d, fill=COOLANT_DEEP)
        Limb(pts, [t * 0.9 for t in taper], cap=False).draw(d, fill=COOLANT_HOT)
    bx, by = spots(r, 1, 3.6, 3.0, 2.0, gap=12.0, lim=0.74, taken=list(swirls))[0]
    if f < 3:
        rad = (1.3, 2.1, 2.9)[f]
        cel(d, Ell(bx, by - rad * 0.3, rad, rad * 0.75), lit(COOLANT_ACID, 0.3), sh=(0.4, 0.4), tone=COOLANT_DEEP, line=False)
        Ell(bx - rad * 0.3, by - rad * 0.55, rad * 0.38, rad * 0.26).draw(d, fill=(246, 255, 220))
    else:
        Ell(bx, by, 3.4, 1.5).draw(d, fill=mix(COOLANT_ACID, COOLANT_HOT, 0.6))
        for a in range(0, 360, 60):
            Ell(bx + math.cos(math.radians(a)) * 3.4, by + math.sin(math.radians(a)) * 1.6 - 0.5, 0.8, 0.6).draw(d, fill=COOLANT_HOT)


# ---------------------------------------------------------------------------
# The Arcanum (140-147; plans/mmo-bigger-world-zone-arcanum.md): a mages' country in a violet twilight, broken into
# shards over chasms of aether. Its violet grass, gloam, and the motes of light caught in it (a detail of it, its colour
# to the edge); the aether in its chasms, raw magic swirling (a pool, lit); the standing stones cut with runes that glow,
# which light its roads and stand in its fields; the library's shelves of books, and the pages blown over its
# flagstones (a detail of them); the alchemists' glassware, lit by its brew; the stargazers' brass. The grade it is
# drawn under (`arcane`) is a twilight: what reads there is the violet ground, the pale paving and the cyan light of
# the runes and the aether.
# ---------------------------------------------------------------------------

GLOAM = (124, 112, 184)          # Tile.Gloam.color, its layer's in GroundEdges
GLOAM_BLADE = (98, 86, 160)      # its clumps, a shade deeper and bluer
MOTE = (176, 244, 255)           # a mote of the aether's light, pale cyan
MOTE_GLOW = (120, 214, 246)
AETHER_DEEP = (62, 52, 120)      # Tile.Aether.color, its layer's in GroundEdges
AETHER_SWIRL = (118, 206, 240)
AETHER_VIOLET = (156, 118, 232)
AETHER_HOT = (226, 252, 255)
RUNE_ROCK = (122, 114, 152)      # a rune stone's grey violet
RUNE_GLOW = (110, 230, 255)
RUNE_WHITE = (232, 254, 255)
SHELF_WOOD = (128, 82, 52)
BOOK_SPINES = ((178, 52, 58), (54, 92, 168), (60, 132, 84), (196, 150, 64), (120, 64, 140), (150, 96, 60))
PAGE = (240, 232, 212)
ALEMBIC_GLASS = (196, 232, 236)
ALEMBIC_BREW = (160, 232, 150)
ALEMBIC_VIOLET = (190, 140, 250)
INSTRUMENT_BRASS = (214, 170, 72)


def _gloam(d, f, r):
    """The Arcanum's grass: short turf in a blue violet to its edge, a lay of it lit and one a shade deeper, two or three
    clumps of its blades in a deeper violet, each with its shadow. As quiet as the grass: everything has to read on it."""
    ground_fill(d, GLOAM)
    _lays(d, r, GLOAM, 1, 1, lit_k=0.3, deep_k=0.3)
    taken = []
    for i, (x, y) in enumerate(spots(r, (2, 3, 2, 2)[f], 6.0, 8.6, 1.8, gap=17.0, lim=0.86, taken=taken)):
        _clump(d, x, y, GLOAM_BLADE, r.uniform(0.85, 1.05), r.uniform(-0.8, 0.8), (1, -1)[i % 2], back_k=0.55, front_k=0.25)


def _mote(d, x, y, k=1.0):
    """A mote of the aether's light caught in the grass: a soft ring of its glow, a pale bead, a white heart."""
    Ell(x, y, 3.2 * k, 1.9 * k).draw(d, fill=MOTE_GLOW + (70,))
    Ell(x, y, 1.6 * k, 1.1 * k).draw(d, fill=MOTE)
    Ell(x - 0.3 * k, y - 0.2 * k, 0.7 * k, 0.5 * k).draw(d, fill=(255, 255, 255))


def _glimmer(d, f, r):
    """Gloam with the aether's light caught in it (a detail of the gloam, its colour to its edge): two or three motes of
    pale cyan in the turf, a clump of its blades; and on one variant, which the game puts on one cell in eleven
    (Tile.Glimmer), a rune scratched into the turf, glowing faintly."""
    ground_fill(d, GLOAM)
    _lays(d, r, GLOAM, 1, 0, lit_k=0.34)
    taken = []
    for i, (x, y) in enumerate(spots(r, 1, 6.0, 8.6, 1.8, gap=17.0, lim=0.84, taken=taken)):
        _clump(d, x, y, GLOAM_BLADE, r.uniform(0.85, 1.0), r.uniform(-0.8, 0.8), (1, -1)[i % 2], back_k=0.55, front_k=0.25)
    if f == 3:
        x, y = CX + r.uniform(-4, 4), BASE_Y + r.uniform(-2, 2)
        pts = [(x - 7, y - 1.0), (x - 2, y - 3.0), (x + 1, y + 2.0), (x + 7, y - 0.5)]
        stroke(d, [(px + 0.5, py + 0.6) for (px, py) in pts], 1.4, shade(GLOAM, 1.2))
        stroke(d, pts, 1.1, MOTE_GLOW)
        stroke(d, [(x - 2, y - 3.0), (x - 3.0, y + 1.6)], 1.0, MOTE_GLOW)
        stroke(d, pts, 0.45, MOTE)
    for (x, y) in spots(r, (3, 2, 3, 1)[f], 3.4, 2.0, 2.0, gap=12.0, lim=0.82, taken=taken):
        _mote(d, x, y, r.uniform(0.8, 1.1))


def _aether(d, f, r):
    """The aether in the Arcanum's chasms (Tile.Aether): raw magic, a deep violet to its edge (its layer's, GroundEdges),
    four frames of an animation: two ribbons of pale cyan and violet light drifting and curling over their own shade,
    and specks of light coming and going; lit here and there in the game, and a glow where anything meets it."""
    ground_fill(d, AETHER_DEEP)
    ribbons = spots(r, 2, 9.0, 3.0, 3.2, gap=17.0, lim=0.86, taken=[])
    for i, (x, y) in enumerate(ribbons):
        s = (f + i * 2) % 4
        x2, y2 = x + (s - 1.5) * 1.0, y - (s - 1.5) * 0.45
        w = 14.0
        col = AETHER_SWIRL if i == 0 else AETHER_VIOLET
        pts = [(x2 - w / 2.0 + w * j / 10.0, y2 + math.sin(j / 10.0 * math.pi * 2 + s * 0.7) * 1.1) for j in range(11)]
        taper = [0.2 + 0.8 * math.sin(math.pi * j / 10.0) for j in range(11)]
        Limb([(px, py + 1.0) for (px, py) in pts], [t * 1.0 for t in taper], cap=False).draw(d, fill=mix(AETHER_DEEP, col, 0.35))
        Limb(pts, [t * 0.75 for t in taper], cap=False).draw(d, fill=col)
        Limb(pts[3:8], [t * 0.28 for t in taper[3:8]], cap=False).draw(d, fill=AETHER_HOT)
    for j, (x, y) in enumerate(spots(r, 3, 1.6, 1.2, 1.2, gap=9.0, lim=0.84, taken=list(ribbons))):
        k = (0.6, 1.0, 0.75, 0.35)[(f + j) % 4]
        Ell(x, y, 1.5 * k + 0.3, 1.0 * k + 0.2).draw(d, fill=mix(AETHER_DEEP, AETHER_HOT, 0.4 + 0.4 * k))
        Ell(x, y, 0.6 * k + 0.1, 0.45 * k + 0.1).draw(d, fill=AETHER_HOT)


def _runes_on(d, pts, k=1.0):
    """Runes cut down a face and glowing: each a little mark of a few straight strokes, a cyan glow under it and a white
    heart down its middle."""
    shapes = ((-1.4, -1.6, 1.4, 1.6), (-1.4, 1.6, 1.4, -1.6), (0.0, -2.0, 0.0, 2.0), (-1.6, 0.0, 1.6, 0.0))
    for (x, y, kind) in pts:
        a = shapes[kind % 4]
        b = shapes[(kind + 1) % 4]
        for (x0, y0, x1, y1) in (a, (b[0] * 0.6, b[1] * 0.6 - 1.4, b[2] * 0.6, b[3] * 0.6 - 1.4)):
            seg = [(x + x0 * k, y + y0 * k), (x + x1 * k, y + y1 * k)]
            stroke(d, seg, 1.5 * k, RUNE_GLOW)
            stroke(d, seg, 0.55 * k, RUNE_WHITE)


def _rune_stone(d, f, r):
    """A standing stone of the Arcanum, grey violet, in a few facets (`_facet_rock` made tall), runes cut down its lit face
    and glowing cyan, the light pooled at its foot, which lights the ground round it in the game (TerrainPainter). A tall
    one; a broad one; one leaning, chipped; a pair, the second short beside it."""
    shadow(d, 40, 95.5, 15, 6)
    lay = d.sub()
    if f == 0:
        _facet_rock(lay, 40, 95.0, 8.6, 56, RUNE_ROCK, 4301, lw=1.1, crack=False, top_k=0.5)
        runes = [(37.0, 56, 0), (38.0, 66, 2), (37.0, 76, 1), (38.0, 86, 3)]
    elif f == 1:
        _facet_rock(lay, 40, 95.0, 12.0, 46, RUNE_ROCK, 4303, lw=1.1, crack=False, top_k=0.5)
        runes = [(35.5, 62, 1), (36.5, 72, 3), (35.5, 82, 0), (43.0, 66, 2)]
    elif f == 2:
        _facet_rock(lay, 41, 95.0, 9.4, 50, RUNE_ROCK, 4305, lw=1.1, crack=True, top_k=0.5, lean=5.0)
        runes = [(39.0, 64, 2), (38.0, 74, 0), (37.0, 84, 1)]
    else:
        _facet_rock(lay, 46, 95.5, 7.4, 30, shade(RUNE_ROCK, 0.2), 4307, lw=1.0, crack=False, top_k=0.5)
        _facet_rock(lay, 35, 95.0, 8.2, 50, RUNE_ROCK, 4309, lw=1.1, crack=False, top_k=0.5)
        runes = [(32.5, 60, 3), (33.5, 70, 1), (32.5, 80, 2), (45.5, 80, 0)]
    _done(d, lay, ink(shade(RUNE_ROCK, 1.1)), 1.0, rim=0.7)
    _warmth(d, 40, 92, 15, RUNE_GLOW, 0.55, 0.6)
    _runes_on(d, runes)


def _books(d, x0, x1, y_foot, h, r, lean=0.0):
    """A row of books standing on a shelf from x0 to x1 with their feet on y_foot: spines of a few colours, a gap now
    and then, one leaning; each a band lit down its left with a line of gilt across it."""
    x = x0
    while x < x1 - 1.0:
        w = r.uniform(1.6, 2.6)
        if r.random() < 0.12:
            x += w * 0.8
            continue
        col = BOOK_SPINES[int(r.random() * len(BOOK_SPINES))]
        hh = h * r.uniform(0.72, 1.0)
        sk = lean if r.random() < 0.15 else 0.0
        Poly([(x, y_foot), (x + w, y_foot), (x + w + sk, y_foot - hh), (x + sk, y_foot - hh)]).draw(d, fill=col)
        stroke(d, [(x + 0.4, y_foot - 0.4), (x + 0.4 + sk, y_foot - hh + 0.4)], 0.5, lit(col, 0.6))
        stroke(d, [(x + 0.2 + sk * 0.6, y_foot - hh * 0.62), (x + w - 0.2 + sk * 0.6, y_foot - hh * 0.62)], 0.45, (238, 206, 110))
        x += w + 0.25


def _bookshelf(d, f, r):
    """A library's shelf of books, of dark wood corner on (`_vbox`), its four shelves on its left face full of spines;
    leaning on a stone with its books spilling at its foot; fallen on its back, books strewn round it; or a heap of
    books by a lectern with one open on it. The library's ruins are full of them."""
    rr = random.Random(4401 + f)
    shadow(d, 40, 95.5, 17, 6)
    lay = d.sub()
    if f in (0, 1):
        tilt = 0.0 if f == 0 else 7.0
        sub = lay.sub()
        Tp, L, R = _vbox(sub, 0.30, 0.70, 0.40, 0.58, 0, 50, SHELF_WOOD, tones=(0.05, 1.4))
        # the shelves on its left face (the one the camera sees most of), and the books on them
        for k in range(4):
            t0 = 0.1 + k * 0.215
            a, b = L(0.06, t0), L(0.94, t0)
            a2, b2 = L(0.06, t0 + 0.19), L(0.94, t0 + 0.19)
            Poly([a, b, b2, a2]).draw(sub, fill=shade(SHELF_WOOD, 1.6))
            _books(sub, a2[0] + 0.6, b2[0] - 0.6, (a2[1] + b2[1]) * 0.5 - 0.4, (a2[1] - a[1]) * 0.86, rr, lean=1.4)
            stroke(sub, [a2, b2], 1.0, lit(SHELF_WOOD, 0.35))
        if f == 1:
            sub2 = lay.sub()
            sub2._img.paste(sub._img.rotate(-tilt, resample=Image.BICUBIC, center=(40 * sub._s, 95 * sub._s)), (0, 0))
            lay.merge(sub2)
            for (bx, by, col, ang) in ((52, 94, BOOK_SPINES[0], 20), (55, 90, BOOK_SPINES[2], -30), (48, 96, BOOK_SPINES[3], 60)):
                cel(lay, Poly(xform([(-3.6, -1.6), (3.6, -1.6), (3.6, 1.6), (-3.6, 1.6)], bx, by, ang)), col, sh=(0.4, 0.4), lw=0.5,
                    line_color=ink(col))
        else:
            lay.merge(sub)
    elif f == 2:
        # fallen on its back: a long low box, its shelves seen from above, books strewn round it
        Tp, L, R = _vbox(lay, 0.18, 0.82, 0.36, 0.66, 0, 9, SHELF_WOOD, tones=(0.1, 1.4))
        for k in range(4):
            a, b = Tp(0.08 + k * 0.23, 0.15), Tp(0.08 + k * 0.23, 0.85)
            stroke(lay, [a, b], 1.2, shade(SHELF_WOOD, 1.2))
        for (bx, by, col, ang) in ((24, 88, BOOK_SPINES[1], 30), (58, 94, BOOK_SPINES[4], -20), (30, 97, BOOK_SPINES[0], 80),
                                   (52, 84, BOOK_SPINES[5], 10)):
            cel(lay, Poly(xform([(-3.8, -1.7), (3.8, -1.7), (3.8, 1.7), (-3.8, 1.7)], bx, by, ang)), col, sh=(0.4, 0.4), lw=0.5,
                line_color=ink(col))
    else:
        # a heap of books, and a lectern beside it with one open on it
        for i, (bx, by, w, col) in enumerate(((34, 95, 9.0, BOOK_SPINES[1]), (35, 91, 8.4, BOOK_SPINES[0]), (33.5, 87.4, 7.6, BOOK_SPINES[3]),
                                              (35.5, 83.8, 7.0, BOOK_SPINES[2]), (34.5, 80.4, 6.0, BOOK_SPINES[4]))):
            cel(lay, Poly([(bx - w, by), (bx + w, by), (bx + w - 0.6, by - 3.4), (bx - w + 0.6, by - 3.4)]), col, sh=(0.6, 0.6), lw=0.6,
                line_color=ink(col))
            stroke(lay, [(bx - w + 1.0, by - 1.0), (bx + w - 1.4, by - 1.0)], 0.6, PAGE)
        stroke(lay, [(50, 96), (50, 70)], 2.6, shade(SHELF_WOOD, 0.3))
        stroke(lay, [(46, 96), (54, 96)], 2.2, shade(SHELF_WOOD, 0.6))
        cel(lay, Poly([(42, 70), (58, 70), (56, 64), (44, 64)]), SHELF_WOOD, sh=(0.6, 0.6), lw=0.6)
        cel(lay, Poly([(43.5, 66.5), (50, 64.0), (50, 60.0), (43.5, 62.5)]), PAGE, sh=(0.3, 0.3), lw=0.5, line_color=(150, 136, 110))
        cel(lay, Poly([(50, 64.0), (56.5, 66.5), (56.5, 62.5), (50, 60.0)]), lit(PAGE, 0.3), sh=(0.3, 0.3), lw=0.5, line_color=(150, 136, 110))
        for y in (62.2, 63.6):
            stroke(lay, [(45, y + 0.4), (48.6, y - 0.9)], 0.4, (120, 104, 90))
    _done(d, lay, ink(shade(SHELF_WOOD, 0.8)), 1.0)


def _pages(d, f, r):
    """Flagstones with loose pages blown over them (a detail of the flagstones, their colour to the edge): the stones as
    they are, two or three pages lying askew with their shadows and lines of writing, and on one a fallen book."""
    _stone(d, f, r)
    taken = []
    for (x, y) in spots(r, (2, 3, 2, 1)[f], 5.0, 3.0, 3.0, gap=14.0, lim=0.84, taken=taken):
        a = r.uniform(-50, 50)
        quad = [(-4.2, -2.6), (4.2, -2.6), (4.2, 2.6), (-4.2, 2.6)]
        sq = [(px, py * 0.62) for (px, py) in xform(quad, 0, 0, a)]
        Poly([(x + px + 0.8, y + py + 0.9) for (px, py) in sq]).draw(d, fill=shade(STONE, 1.6) + (200,))
        Poly([(x + px, y + py) for (px, py) in sq]).draw(d, fill=(252, 249, 238))
        stroke(d, [(x + px, y + py) for (px, py) in sq[1:3]], 0.5, (204, 190, 160))
        for k in (-1.2, 0.0, 1.2):
            ln = [(-2.8, k), (2.4, k)]
            stroke(d, [(x + px, y + py * 0.62) for (px, py) in xform(ln, 0, 0, a)], 0.45, (110, 98, 120))
    if f == 3:
        x, y = spots(r, 1, 6.0, 3.0, 3.0, gap=14.0, lim=0.8, taken=taken)[0]
        cel(d, Poly([(x - 5, y), (x + 1, y - 3), (x + 6, y - 1), (x, y + 2.2)]), BOOK_SPINES[0], sh=(0.4, 0.4), lw=0.5,
            line_color=ink(BOOK_SPINES[0]))
        stroke(d, [(x - 4.0, y - 0.6), (x + 1.2, y - 2.6)], 0.5, PAGE)


def _alembic(d, f, r):
    """An alchemist's glassware in the marsh, on a brass stand: a retort over a burner, its brew bubbling green; a round
    flask on a tripod over a flame, violet; a still, a pot with its coil of pipe dripping into a jar; a rack of vials.
    Its brew lights the ground round it in the game (TerrainPainter); a wisp of vapour rises off it."""
    shadow(d, 40, 95.5, 15, 6)
    lay = d.sub()
    brass = INSTRUMENT_BRASS
    glass_line = (70, 110, 120)
    brew = (ALEMBIC_BREW, ALEMBIC_VIOLET, ALEMBIC_BREW, ALEMBIC_VIOLET)[f]
    if f in (0, 1):
        # a tripod of brass over a burner, a vessel of glass on it
        for (x0, x1) in ((31, 36), (49, 44), (40, 40)):
            stroke(lay, [(x0, 96), (x1, 76)], 1.4, brass)
        stroke(lay, [(33, 77), (47, 77)], 1.6, shade(brass, 0.4))
        _vcyl(lay, 40, 95, 4.0, 4.0, (92, 86, 100), ry=1.7)
        if f == 0:
            cel(lay, Ell(40, 66, 9.4, 9.4), ALEMBIC_GLASS, sh=(1.0, 1.0), lw=0.8, line_color=glass_line)
            cel(lay, Poly([(36, 66), (44, 66), (44, 74), (36, 74)]), brew, sh=None, line=False)
            Poly([(32, 70), (48, 70), (46.5, 74.5), (33.5, 74.5)]).draw(lay, fill=brew)
            # its neck bent off to the side, the retort's
            stroke(lay, [(46, 60), (56, 52), (62, 56)], 3.0, glass_line)
            stroke(lay, [(46, 60), (56, 52), (62, 56)], 1.8, ALEMBIC_GLASS)
        else:
            cel(lay, Ell(40, 64, 10.0, 10.0), ALEMBIC_GLASS, sh=(1.0, 1.0), lw=0.8, line_color=glass_line)
            Poly([(31, 66), (49, 66), (47, 72.5), (33, 72.5)]).draw(lay, fill=brew)
            stroke(lay, [(40, 54), (40, 44)], 3.6, glass_line)
            stroke(lay, [(40, 54), (40, 44)], 2.4, ALEMBIC_GLASS)
        Ell(36, 61, 2.4, 1.6).draw(lay, fill=(255, 255, 255))
    elif f == 2:
        # a still: a pot of copper on its fire, a coil of pipe to a jar
        copper = (206, 112, 66)
        _vcyl(lay, 34, 95, 8.0, 18.0, copper, ry=3.4)
        cel(lay, Ell(34, 77, 8.0, 3.4), lit(copper, 0.4), sh=None, lw=0.5)
        stroke(lay, [(34, 77), (34, 66), (44, 62), (50, 66)], 2.2, shade(copper, 0.6))
        for y in (70.0, 75.0, 80.0):
            stroke(lay, arc_pts(51, y, 3.6, 1.4, 0, 360, 10), 1.2, shade(copper, 0.4))
        cel(lay, Poly([(46, 96), (56, 96), (55, 84), (47, 84)]), ALEMBIC_GLASS, sh=(0.6, 0.6), lw=0.6, line_color=glass_line)
        Poly([(46.8, 92), (55.2, 92), (55, 95.4), (47, 95.4)]).draw(lay, fill=brew)
    else:
        # a rack of vials
        _vbox(lay, 0.26, 0.74, 0.44, 0.56, 0, 6, shade(brass, 0.5), tones=(0.1, 1.2))
        for i, x in enumerate((30.5, 35.5, 40.5, 45.5, 50.5)):
            col = (ALEMBIC_BREW, ALEMBIC_VIOLET, (255, 190, 90), ALEMBIC_BREW, (110, 214, 255))[i]
            cel(lay, RRect(x - 2.0, 72 + (i % 2) * 2, x + 2.0, 90 + (i % 2) * 0.5, 1.6), ALEMBIC_GLASS, sh=(0.4, 0.4), lw=0.5,
                line_color=glass_line)
            Poly([(x - 1.6, 82 + (i % 2)), (x + 1.6, 82 + (i % 2)), (x + 1.6, 89.5), (x - 1.6, 89.5)]).draw(lay, fill=col)
            Ell(x, 71.6 + (i % 2) * 2, 2.2, 1.0).draw(lay, fill=(150, 100, 60))
    _done(d, lay, ink(shade(brass, 1.2)), 0.9, rim=0.6)
    if f in (0, 1):
        _blaze(d, 40, 94.0, 3.0, 6.0, colors=((96, 190, 255), (160, 230, 255), (240, 252, 255)), lw=0.5)
        for i, (bx, by) in enumerate(((38, 70), (42.5, 68.5))):
            k = (1.0, 0.7)[i]
            Ell(bx, by, 1.4 * k, 1.4 * k).draw(d, fill=lit(brew, 0.8))
        _smoke(d, 40 if f == 1 else 62, 44 if f == 1 else 54, 3, col=lit(brew, 0.5), a=80, k=0.8)
    elif f == 2:
        _blaze(d, 34, 95.0, 4.0, 7.0, lw=0.6)
        _smoke(d, 34, 60, 3, col=(210, 214, 220), a=70, k=0.8)
    _warmth(d, 40, 86, 14, brew, 0.5, 0.7)


def _telescope(d, f, r):
    """The observatory heights' brass: a telescope on a wooden tripod pointing at the sky; an armillary sphere of brass
    rings on a stand; a sundial on a plinth of stone, its gnomon's shadow on its face; a small dome of copper on a
    drum of stone, its slit open and a telescope looking out."""
    shadow(d, 40, 95.5, 16, 6)
    lay = d.sub()
    brass = INSTRUMENT_BRASS
    wood = (122, 82, 50)
    if f == 0:
        for (x0, x1) in ((29, 39), (51, 41), (41, 40)):
            stroke(lay, [(x0, 96), (x1, 66)], 1.8, wood)
        tube = [(30, 72), (34, 75), (58, 46), (54, 43)]
        cel(lay, Poly(tube), brass, sh=(0.8, 0.8), lw=0.7)
        cel(lay, Poly([(52, 45.5), (55.4, 48.5), (60.4, 43.2), (57.0, 40.2)]), shade(brass, 0.4), sh=(0.5, 0.5), lw=0.6)
        Ell(58.6, 41.6, 1.8, 1.6).draw(lay, fill=(140, 200, 230))
        for t in (0.3, 0.6):
            a, b = tube[0], tube[3]
            c_, d_ = tube[1], tube[2]
            p = (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
            q = (c_[0] + (d_[0] - c_[0]) * t, c_[1] + (d_[1] - c_[1]) * t)
            stroke(lay, [p, q], 0.8, shade(brass, 0.9))
    elif f == 1:
        stroke(lay, [(40, 96), (40, 72)], 2.4, shade(brass, 0.4))
        _vcyl(lay, 40, 96, 6.0, 3.0, (150, 142, 150), ry=2.4)
        for (rx, ry, ang, w) in ((13, 13, 0, 1.4), (13, 4.4, -24, 1.2), (4.4, 13, 0, 1.2), (13, 6.0, 30, 1.0)):
            pts = [(40 + math.cos(math.radians(t)) * rx, 58 + math.sin(math.radians(t)) * ry) for t in range(0, 361, 15)]
            pts = xform([(x - 40, y - 58) for (x, y) in pts], 40, 58, ang)
            stroke(lay, pts, w + 0.9, shade(brass, 1.2))
            stroke(lay, pts, w, brass)
        cel(lay, Ell(40, 58, 3.4, 3.4), (110, 170, 230), sh=(0.6, 0.6), lw=0.5)
    elif f == 2:
        # a sundial: a slim plinth of stone, a round dial of brass on it, its gnomon and the gnomon's shadow
        _vbox(lay, 0.43, 0.57, 0.43, 0.57, 0, 22, (176, 170, 186), tones=(0.1, 1.4))
        _vbox(lay, 0.38, 0.62, 0.38, 0.62, 0, 4, (150, 144, 160), tones=(0.1, 1.4))
        cx, cy = iso(0.5, 0.5, 23)
        cel(lay, Ell(cx, cy, 10.0, 5.0), brass, sh=(0.0, 1.0), lw=0.7)
        Ell(cx, cy - 0.4, 8.2, 3.9).draw(lay, fill=lit(brass, 0.45))
        for t in range(0, 360, 30):
            a = math.radians(t)
            stroke(lay, [(cx + math.cos(a) * 6.4, cy - 0.4 + math.sin(a) * 3.0), (cx + math.cos(a) * 7.8, cy - 0.4 + math.sin(a) * 3.7)],
                   0.4, shade(brass, 1.2))
        stroke(lay, [(cx, cy - 0.4), (cx + 6.0, cy + 1.6)], 0.9, shade(brass, 1.6))
        cel(lay, Poly([(cx - 0.6, cy - 0.4), (cx + 5.0, cy - 0.4), (cx - 0.6, cy - 7.0)]), shade(brass, 0.3), sh=(0.4, 0.0), lw=0.5)
    else:
        _vcyl(lay, 40, 96, 13.0, 16.0, (170, 164, 180), ry=5.4)
        dome = Poly([(27, 80.4)] + [(40 + math.cos(math.radians(t)) * 13.4, 80.4 - math.sin(math.radians(t)) * 15.0)
                                    for t in range(0, 181, 12)] + [(53.4, 80.4)])
        cel(lay, dome, (96, 160, 140), sh=(1.4, 1.0), lw=0.8)
        Poly([(37, 66), (43, 66), (44, 80), (36, 80)]).draw(lay, fill=(30, 26, 50))
        stroke(lay, [(40, 72), (47, 60)], 3.0, brass)
        Ell(32, 72, 2.4, 3.6).draw(lay, fill=lit((96, 160, 140), 0.6))
    _done(d, lay, ink(shade(brass, 1.2)), 0.9)
    if f in (0, 3):
        _glint(d, (57.0, 44.0)[f == 3], (43.0, 62.0)[f == 3], 0.7)


# ---------------------------------------------------------------------------
# The Carnival (148-155; plans/mmo-bigger-world-zone-carnival.md): a fair that never packs up, on seaside downs round a
# bay under a rose dusk. Its trodden seaside green, turf; the midway's path strewn with sawdust and straw (a detail of
# the path, its colour to its edge); the pier's weathered boards (a paving, with a layer of its own); the game booths
# under striped awnings; the festoons of lanterns that light its ways (lit); its painted circus wagons; the mirrors of
# its hedged gardens in gilt frames; and the ghost train's cars on their rails. The grade it is drawn under (`carnival`)
# is a warm dusk: what reads from a screen away is the green, the gold sawdust, the red and white stripes and the
# lanterns' warm light. Every colour here is FAIR_* (a name is the module's).
# ---------------------------------------------------------------------------

FAIR_TURF = (70, 150, 92)        # Tile.Turf.color, its layer's in GroundEdges
FAIR_BLADE = (52, 124, 78)       # its clumps, a shade deeper and bluer
FAIR_SAWDUST = (240, 204, 124)   # the sawdust strewn on the path
FAIR_STRAW = (246, 222, 140)     # wisps of straw
FAIR_BOARD = (168, 126, 84)      # Tile.Boards.color: weathered boards
FAIR_RED = (222, 58, 62)         # the stripes' red
FAIR_WHITE = (252, 246, 232)     # ...and their white
FAIR_GOLD = (246, 196, 76)       # gilt, brass, gold paint
FAIR_WOOD = (150, 98, 60)
FAIR_LANTERNS = ((255, 200, 84), (255, 108, 96), (255, 244, 214), (120, 220, 210))
FAIR_WAGON = (190, 40, 50)       # Tile.Wagon.color
FAIR_WAGON_TRIM = (60, 104, 168)
FAIR_GLASS = (190, 220, 240)     # Tile.Mirror.color
FAIR_GHOST = (126, 84, 160)      # Tile.GhostCar.color: its paint, a ghostly purple
FAIR_RAIL = (150, 152, 166)
FAIR_SLEEPER = (104, 76, 56)
FAIR_BONE = (240, 236, 220)


def _turf(d, f, r):
    """The Carnival's grass: a deep seaside green to its edge, trodden by crowds: a lay of it lit, one worn a shade deeper,
    and two or three clumps of its blades, bluer, each with its shadow. As quiet as the grass: everything has to read on
    it."""
    ground_fill(d, FAIR_TURF)
    _lays(d, r, FAIR_TURF, 1, 1, lit_k=0.28, deep_k=0.32)
    for i, (x, y) in enumerate(spots(r, (2, 3, 2, 2)[f], 6.0, 8.6, 1.8, gap=18.0, lim=0.86)):
        _clump(d, x, y, FAIR_BLADE, r.uniform(0.8, 1.05), r.uniform(-0.8, 0.8), (1, -1)[i % 2], back_k=0.5, front_k=0.2)


def _straw(d, x, y, ang, ln, k=1.0):
    """A wisp of straw lying on the ground: a pale stalk with its shadow under it, bent a little."""
    a = math.radians(ang)
    dx, dy = math.cos(a) * ln / 2.0, math.sin(a) * ln / 4.0
    mid = (x + dy * 0.5, y - dx * 0.12)
    stroke(d, [(x - dx + 0.4, y - dy + 0.7), (mid[0] + 0.4, mid[1] + 0.7), (x + dx + 0.4, y + dy + 0.7)], 1.0 * k, shade(PATH, 0.5))
    stroke(d, [(x - dx, y - dy), mid, (x + dx, y + dy)], 0.8 * k, FAIR_STRAW)


def _sawdust(d, f, r):
    """The midway's floor: the trodden path, its own colour to its edge (a detail of the path), strewn with drifts of
    golden sawdust (soft lays a few levels off it) and wisps of straw lying every way, a few each cell. Kept to the
    middle, and nothing loud: a ticket on a cell in four would stand in a lattice."""
    ground_fill(d, PATH)
    _lays(d, r, PATH, 1, 0, lit_k=0.34)
    taken = []
    for (x, y) in spots(r, 2, 11.0, 4.2, 4.2, gap=16.0, lim=0.8, taken=taken):
        _lay(d, x, y, 10.0 * r.uniform(0.8, 1.0), 4.0, mix(PATH, FAIR_SAWDUST, 0.55), r, lobes=3)
    for (x, y) in spots(r, (3, 4, 3, 4)[f], 4.0, 1.6, 1.6, gap=8.0, lim=0.82, taken=[]):
        _straw(d, x, y, r.uniform(-60, 60), r.uniform(6.0, 9.0))


def _fair_boards(d, f, r):
    """The pier's planking: the boardwalk's three boards to a cell along world x, weathered a grey brown, a board running
    on into the next cell, over the dark of the gaps between them (the sea under them). Laid as a paving: GroundEdges
    gives it a layer and a riser of dark piles where it meets the water."""
    _boards(d, f, r, FAIR_BOARD, shade(FAIR_BOARD, 1.7), lit_k=0.38)


def _stripes_on(d, quad_fn, n, c0, c1):
    """A face in `n` upright stripes of two colours: quad_fn(s0, s1) is the face between s0 and s1 across it."""
    for i in range(n):
        Poly(quad_fn(i / float(n), (i + 1) / float(n))).draw(d, fill=c0 if i % 2 == 0 else c1)


def _awning(d, v0, z0, v1, z1, n=6, u0=0.06, u1=0.96, c0=FAIR_RED, c1=FAIR_WHITE):
    """An awning of striped canvas over a booth, high at its back (v0, z0) and low over the front (v1, z1), its front's
    edge in scallops of the two colours, and a scalloped end down the side the camera sees."""
    ub = [u0 + (u1 - u0) * i / float(n) for i in range(n + 1)]
    xe, ye = iso(u1, v1, z1)
    xb, yb = iso(u1, v0, z0)
    for k in range(4):
        p0 = (xe + (xb - xe) * k / 4.0, ye + (yb - ye) * k / 4.0)
        p1 = (xe + (xb - xe) * (k + 1) / 4.0, ye + (yb - ye) * (k + 1) / 4.0)
        c = c0 if k % 2 else c1
        cel(d, Poly([p0, p1, (p1[0], p1[1] + 3.6)] + arc_pts((p0[0] + p1[0]) / 2.0, (p0[1] + p1[1]) / 2.0 + 3.6,
                                                               abs(p1[0] - p0[0]) / 2.0, 2.8, 0, 180, 8) + [(p0[0], p0[1] + 3.6)]),
            shade(c, 1.2), sh=None, line_color=ink(c0), lw=0.8)
    for i in range(n):
        c = c0 if i % 2 == 0 else c1
        q = [iso(ub[i], v0, z0), iso(ub[i + 1], v0, z0), iso(ub[i + 1], v1, z1), iso(ub[i], v1, z1)]
        Poly(q).draw(d, fill=c)
        Poly([q[0], q[1], ((q[1][0] + q[2][0]) / 2.0, (q[1][1] + q[2][1]) / 2.0),
              ((q[0][0] + q[3][0]) / 2.0, (q[0][1] + q[3][1]) / 2.0)]).draw(d, fill=lit(c, 0.25))
    for i in range(n):
        c = c0 if i % 2 == 0 else c1
        p0, p1 = iso(ub[i], v1, z1), iso(ub[i + 1], v1, z1)
        cel(d, Poly([p0, p1, (p1[0], p1[1] + 3.8)] + arc_pts((p0[0] + p1[0]) / 2.0, (p0[1] + p1[1]) / 2.0 + 3.8,
                                                               abs(p1[0] - p0[0]) / 2.0, 3.0, 0, 180, 8) + [(p0[0], p0[1] + 3.8)]),
            shade(c, 0.5), sh=None, line_color=ink(c0), lw=0.8)


def _teddy(d, x, y, col, k=1.0):
    """A prize bear sitting, seen from the front: round ears, a muzzle, two dot eyes."""
    cel(d, Ell(x, y, 3.2 * k, 3.4 * k), col, sh=(0.6 * k, 0.6 * k), lw=0.6)
    for sx in (-1, 1):
        cel(d, Ell(x + sx * 2.6 * k, y - 6.6 * k, 1.3 * k, 1.3 * k), col, sh=None, lw=0.5)
    cel(d, Ell(x, y - 5.0 * k, 2.8 * k, 2.6 * k), col, sh=(0.5 * k, 0.5 * k), lw=0.6)
    Ell(x, y - 4.2 * k, 1.3 * k, 0.9 * k).draw(d, fill=lit(col, 0.9))
    for sx in (-1, 1):
        Ell(x + sx * 1.0 * k, y - 5.6 * k, 0.4 * k, 0.45 * k).draw(d, fill=(30, 20, 20))
    Ell(x, y - 4.5 * k, 0.5 * k, 0.35 * k).draw(d, fill=(30, 20, 20))


def _booth(d, f, r):
    """A game booth of the midway: a counter painted red with a gold band, its back a cloth in red and white stripes, an
    awning of striped canvas over it, scalloped along its front, on two posts; and what is played at it: a ring toss of
    bottles with rings on them; a coconut shy, three coconuts on their stands and a bucket of balls; a prize stall with
    bears sitting along its counter and hanging under its awning; and the high striker, a tall striped post with its bell
    on top and its scale lit, its puck at the foot and the mallet leaning on its base."""
    shadow(d, 38, 97, 28, 11)
    lay = d.sub()
    wood = FAIR_WOOD
    if f == 3:
        # the high striker: a base, a tall post striped red and white, its scale, the bell on top, the mallet
        _vbox(lay, 0.32, 0.68, 0.40, 0.64, 0, 8, shade(FAIR_RED, 0.3), tones=(0.1, 1.3))
        x, y0 = iso(0.5, 0.52, 8)
        y1 = y0 - 76
        cel(lay, Poly([(x - 3.4, y0), (x - 2.6, y1), (x + 2.6, y1), (x + 3.4, y0)]), FAIR_WHITE, sh=(1.2, 0.0), lw=0.8)
        for k in range(9):
            ya, yb = y0 - (k + 0.15) * 8.4, y0 - (k + 0.85) * 8.4
            c = (FAIR_RED, (255, 150, 60), FAIR_GOLD, (120, 200, 90))[min(3, k // 2 if k < 6 else 3)]
            Poly([(x - 3.1, ya), (x + 3.1, ya), (x + 3.0, yb), (x - 3.0, yb)]).draw(lay, fill=c)
        cel(lay, Ell(x, y1 - 3.0, 5.6, 4.4), FAIR_GOLD, sh=(1.2, 1.0), lw=0.8)
        Ell(x - 1.6, y1 - 4.4, 1.6, 1.0).draw(lay, fill=lit(FAIR_GOLD, 1.0))
        cel(lay, Ell(x, y0 - 22, 3.2, 2.2), (70, 70, 84), sh=(0.5, 0.5), lw=0.6)
        # the mallet leaning against the base
        stroke(lay, [(52, 96), (60, 70)], 2.0, wood)
        cel(lay, Poly(xform([(-5.2, -2.6), (5.2, -2.6), (5.2, 2.6), (-5.2, 2.6)], 60.5, 68.5, -62)), shade(wood, 0.3), sh=(0.6, 0.6), lw=0.7)
        _done(d, lay, ink(FAIR_RED), 1.0, rim=0.8)
        _glint(d, x - 2.0, y1 - 4.0, 0.8)
        return
    # the cloth at its back and the far posts
    _stripes_on(lay, lambda s0, s1: [iso(0.10 + 0.80 * s0, 0.40, 56), iso(0.10 + 0.80 * s1, 0.40, 56),
                                     iso(0.10 + 0.80 * s1, 0.40, 0), iso(0.10 + 0.80 * s0, 0.40, 0)], 6,
                shade(FAIR_RED, 0.5), shade(FAIR_WHITE, 0.45))
    _post(lay, 0.10, 0.40, 0, 62, shade(wood, 0.8))
    _post(lay, 0.90, 0.40, 0, 62, shade(wood, 0.8))
    if f == 1:
        # the coconuts on their stands, behind the counter
        for (u, h) in ((0.28, 30), (0.5, 34), (0.72, 30)):
            _post(lay, u, 0.48, 18, h, shade(wood, 0.4), w=1.0, lw=0.7)
            x, y = iso(u, 0.48, h)
            cel(lay, Ell(x, y - 3.0, 3.6, 3.4), (130, 84, 52), sh=(0.8, 0.8), lw=0.8)
            for (dx, dy) in ((-1.2, -3.6), (0.8, -4.0), (-0.2, -2.2)):
                Ell(x + dx, y + dy, 0.5, 0.5).draw(lay, fill=(70, 44, 30))
    # the counter, red with a gold band
    Tp, L, R = _vbox(lay, 0.10, 0.90, 0.46, 0.80, 0, 20, FAIR_RED, tones=(0.05, 1.3))
    stroke(lay, [L(0.0, 0.25), L(1.0, 0.25)], 1.6, FAIR_GOLD)
    stroke(lay, [R(0.0, 0.25), R(1.0, 0.25)], 1.6, shade(FAIR_GOLD, 0.5))
    for s in (0.25, 0.5, 0.75):
        x, y = L(s, 0.62)
        cel(lay, Ell(x, y, 2.2, 2.2), FAIR_GOLD, sh=(0.4, 0.4), lw=0.5)
        Ell(x - 0.5, y - 0.6, 0.7, 0.6).draw(lay, fill=FAIR_WHITE)
    if f == 0:
        # a ring toss: bottles in rows on the counter, a ring or two over their necks
        k = 0
        for t in (0.3, 0.7):
            for s in (0.12, 0.3, 0.48, 0.66, 0.84):
                x, y = Tp(s, t)
                col = ((96, 180, 110), (90, 150, 220), (230, 170, 70))[(k + int(t * 3)) % 3]
                cel(lay, Poly([(x - 0.8, y - 7.6), (x + 0.8, y - 7.6), (x + 0.8, y - 5.0), (x + 2.0, y - 3.4), (x + 2.0, y),
                               (x - 2.0, y), (x - 2.0, y - 3.4), (x - 0.8, y - 5.0)]), col, sh=(0.6, 0.0), lw=0.6)
                if k in (2, 7):
                    stroke(lay, arc_pts(x, y - 5.2, 2.6, 1.1, 0, 360, 12), 0.9, FAIR_GOLD)
                k += 1
    elif f == 1:
        # a bucket of balls on the counter
        _vcyl(lay, Tp(0.78, 0.5)[0], Tp(0.78, 0.5)[1], 3.4, 4.6, (120, 124, 140), ry=1.4)
        for (dx, dy) in ((-1.4, -5.0), (1.2, -5.4), (0.0, -6.6)):
            x, y = Tp(0.78, 0.5)
            Ell(x + dx, y + dy, 1.3, 1.2).draw(lay, fill=FAIR_WHITE)
    elif f == 2:
        # bears sitting along the counter
        for i, s in enumerate((0.18, 0.42, 0.66, 0.88)):
            x, y = Tp(s, 0.55)
            _teddy(lay, x, y - 1.0, ((196, 140, 90), (236, 150, 186), (150, 190, 236), (250, 214, 120))[i], 0.85)
    # the near posts and the awning
    _post(lay, 0.10, 0.80, 20, 50, wood)
    _post(lay, 0.90, 0.80, 20, 50, wood)
    _awning(lay, 0.28, 66.0, 0.90, 50.0)
    if f == 2:
        # bears hanging under the awning's front
        for i, u in enumerate((0.3, 0.62)):
            x, y = iso(u, 0.88, 46)
            stroke(lay, [(x, y - 4.0), (x, y + 1.0)], 0.5, (90, 70, 60))
            _teddy(lay, x, y + 8.0, ((150, 190, 236), (236, 150, 186))[i], 0.8)
    _done(d, lay, ink(FAIR_RED), 1.0, rim=1.0)


def _paper_lantern(d, x, y, col, k=1.0):
    """A paper lantern hung on a string: a round body in its colour, ribbed, a cap and a tassel, and its glow."""
    glow(d, x, y, 7.0 * k, col, strength=0.5)
    cel(d, Ell(x, y, 2.6 * k, 2.2 * k), col, sh=(0.5 * k, 0.4 * k), lw=0.5, line_color=shade(col, 1.6))
    stroke(d, [(x, y - 2.2 * k), (x, y + 2.2 * k)], 0.35 * k, shade(col, 0.6))
    Ell(x - 0.8 * k, y - 0.7 * k, 0.8 * k, 0.6 * k).draw(d, fill=lit(col, 1.2))
    stroke(d, [(x - 1.2 * k, y - 2.4 * k), (x + 1.2 * k, y - 2.4 * k)], 0.8 * k, (60, 40, 40))


def _festoon(d, f, r):
    """A festoon of the Carnival, its road light: a pole striped red and white with a gilt knob on top, and a string of
    lanterns and bulbs swagged from it out over the cell, red, gold, white and teal; the game lights the ground round it
    warm gold (TerrainPainter). Swagged both ways; one way with a pennant flying from the top; a pole with paper lanterns
    hung down a crossbar; a pole with a star of bulbs on top."""
    shadow(d, 40, 95.5, 9, 4)
    lay = d.sub()
    x, y0 = 40.0, 95.0
    top_y = (30.0, 34.0, 32.0, 36.0)[f]
    cel(lay, Poly([(x - 1.9, y0), (x - 1.5, top_y), (x + 1.5, top_y), (x + 1.9, y0)]), FAIR_WHITE, sh=(0.9, 0.0), lw=0.7,
        line_color=ink(FAIR_RED))
    yy = y0 - 4.0
    while yy > top_y + 3:
        Poly([(x - 1.85, yy), (x + 1.85, yy - 3.0), (x + 1.8, yy - 6.0), (x - 1.8, yy - 3.0)]).draw(lay, fill=FAIR_RED)
        yy -= 8.0
    cel(lay, Ell(x, y0 - 1.0, 3.2, 1.6), shade(FAIR_WOOD, 0.3), sh=None, lw=0.6)
    cel(lay, Ell(x, top_y - 1.6, 2.6, 2.6), FAIR_GOLD, sh=(0.6, 0.6), lw=0.6)
    lamps = []
    if f in (0, 1):
        ends = ((8.0, top_y + 14.0), (72.0, top_y + 10.0)) if f == 0 else ((72.0, top_y + 12.0),)
        for (ex, ey) in ends:
            pts = []
            for i in range(9):
                t = i / 8.0
                px = x + (ex - x) * t
                py = top_y + 2.0 + (ey - top_y - 2.0) * t + 7.0 * math.sin(math.pi * t)
                pts.append((px, py))
            stroke(lay, pts, 0.6, (60, 44, 44))
            for i in range(1, 9, 2):
                lamps.append((pts[i][0], pts[i][1] + 2.6, FAIR_LANTERNS[(i // 2 + f) % 4]))
        if f == 1:
            cel(lay, Poly([(x + 1.4, top_y + 1.0), (x - 13.0, top_y + 4.6), (x + 1.4, top_y + 8.6)]), FAIR_RED, sh=(0.0, 1.0), lw=0.6)
    elif f == 2:
        stroke(lay, [(x - 13, top_y + 6), (x + 13, top_y + 6)], 1.4, FAIR_WOOD)
        for i, dx in enumerate((-11.0, -4.0, 4.0, 11.0)):
            stroke(lay, [(x + dx, top_y + 6), (x + dx, top_y + 10 + (i % 2) * 3)], 0.5, (60, 44, 44))
            lamps.append((x + dx, top_y + 13 + (i % 2) * 3, FAIR_LANTERNS[i]))
    else:
        for i in range(8):
            a = math.radians(i * 45.0)
            stroke(lay, [(x, top_y - 1.6), (x + math.cos(a) * 7.0, top_y - 1.6 + math.sin(a) * 7.0)], 0.6, FAIR_GOLD)
            lamps.append((x + math.cos(a) * 7.6, top_y - 1.6 + math.sin(a) * 7.6, FAIR_LANTERNS[(i % 2) * 2]))
    _done(d, lay, ink(shade(FAIR_RED, 0.6)), 0.9, rim=0.6)
    for (lx, ly, col) in lamps:
        if f == 3:
            glow(d, lx, ly, 4.0, col, strength=0.6)
            Ell(lx, ly, 1.3, 1.3).draw(d, fill=lit(col, 0.8))
        else:
            _paper_lantern(d, lx, ly, col, 0.9)
    _warmth(d, 40, top_y + 10, 18, FAIR_GOLD, 0.45, 0.8)


def _wagon(d, f, r):
    """A circus wagon corner on, painted red with gold scrolls and blue trim, on four spoked wheels: a cage wagon, bars down
    the face the camera sees and its door hanging open; a caravan with a curved roof, a window with a red curtain and a
    tin chimney smoking; a calliope wagon with its brass pipes along its top; a ticket wagon, its window open with a sign
    over it and a lamp."""
    shadow(d, 40, 97, 30, 11)
    lay = d.sub()
    body = FAIR_WAGON if f != 1 else (64, 120, 160)
    u0, u1, v0, v1 = 0.06, 0.94, 0.36, 0.66
    zb, zt = 11.0, 37.0 if f != 1 else 34.0
    # the shaft out of its front, and the far wheels' rims showing under it
    stroke(lay, [iso(u1, 0.51, 12), iso(1.02, 0.51, 6)], 1.6, FAIR_WOOD)
    for u in (0.22, 0.78):
        _wheel(lay, u, v0 - 0.01, 11.5, 11.0, shade(FAIR_GOLD, 0.7))
    Tp, L, R = _vbox(lay, u0, u1, v0, v1, zb, zt, body, tones=(0.05, 1.3))
    # gold trim along its foot and its top, a scroll in the middle of the long face
    stroke(lay, [L(0.0, 0.08), L(1.0, 0.08)], 1.2, FAIR_GOLD)
    stroke(lay, [L(0.0, 0.92), L(1.0, 0.92)], 1.2, FAIR_GOLD)
    stroke(lay, [R(0.0, 0.08), R(1.0, 0.08)], 1.0, shade(FAIR_GOLD, 0.5))
    if f == 0:
        # the cage: bars down the long face, the dark inside, its door open on the end
        Poly([L(0.06, 0.18), L(0.94, 0.18), L(0.94, 0.84), L(0.06, 0.84)]).draw(lay, fill=(40, 26, 40))
        for s in [0.08 + 0.084 * i for i in range(11)]:
            stroke(lay, [L(s, 0.17), L(s, 0.85)], 1.1, FAIR_GOLD)
        door = [R(0.18, 0.18), R(0.82, 0.18), R(0.82, 0.84), R(0.18, 0.84)]
        Poly(door).draw(lay, fill=(40, 26, 40))
        dx = -9.0
        cel(lay, Poly([door[1], (door[1][0] + dx + 6, door[1][1] + 7), (door[2][0] + dx + 6, door[2][1] + 7), door[2]]),
            shade(body, 0.4), sh=None, lw=0.6)
    elif f == 1:
        # a caravan: a curved roof over it, a window with its curtain, a chimney
        roof = [iso(u0 - 0.02, v1 + 0.02, zt), iso(u1 + 0.02, v1 + 0.02, zt)]
        a, b = roof
        hump = [(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t - 9.0 * math.sin(math.pi * t) - 3.0) for t in [i / 10.0 for i in range(11)]]
        cel(lay, Poly([a] + hump + [b, iso(u1 + 0.02, v0 - 0.02, zt), iso(u0 - 0.02, v0 - 0.02, zt)]), FAIR_RED, sh=(0.0, 2.0), lw=0.8)
        for t in (0.2, 0.4, 0.6, 0.8):
            p = (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t - 9.0 * math.sin(math.pi * t) - 3.0)
            stroke(lay, [p, (p[0] + 9, p[1] - 5)], 1.2, FAIR_WHITE)
        win = [L(0.36, 0.3), L(0.62, 0.3), L(0.62, 0.72), L(0.36, 0.72)]
        cel(lay, Poly(win), (255, 220, 140), sh=None, lw=0.7, line_color=FAIR_GOLD)
        Poly([win[0], L(0.44, 0.3), L(0.42, 0.72), win[3]]).draw(lay, fill=FAIR_RED)
        Poly([L(0.54, 0.3), win[1], win[2], L(0.56, 0.72)]).draw(lay, fill=FAIR_RED)
        _vcyl(lay, iso(0.7, 0.5, 0)[0], iso(0.7, 0.5, zt + 10)[1], 1.8, 10.0, (120, 120, 132), ry=0.8)
    elif f == 2:
        # a calliope: brass pipes in a row along its top, tallest in the middle
        for i in range(7):
            s = 0.12 + i * 0.125
            h = 10.0 + 8.0 * math.sin(math.pi * (i + 0.5) / 7.0)
            x, y = Tp(s, 0.5)
            cel(lay, Poly([(x - 1.6, y), (x - 1.6, y - h), (x + 1.6, y - h), (x + 1.6, y)]), FAIR_GOLD, sh=(0.6, 0.0), lw=0.6)
            Ell(x, y - h, 1.6, 0.7).draw(lay, fill=shade(FAIR_GOLD, 1.4))
        for s in (0.3, 0.7):
            x, y = L(s, 0.5)
            cel(lay, Ell(x, y, 4.0, 5.0), FAIR_GOLD, sh=(0.8, 0.8), lw=0.6)
            Ell(x, y, 2.0, 2.6).draw(lay, fill=body)
    else:
        # a ticket wagon: its window open, a sign over it, a lamp
        win = [L(0.3, 0.26), L(0.7, 0.26), L(0.7, 0.68), L(0.3, 0.68)]
        cel(lay, Poly(win), (60, 36, 30), sh=None, lw=0.7, line_color=FAIR_GOLD)
        stroke(lay, [L(0.28, 0.68), L(0.72, 0.68)], 2.0, FAIR_WOOD)
        cel(lay, Poly([iso(0.26, v1, zt + 12), iso(0.74, v1, zt + 12), iso(0.74, v1, zt + 2), iso(0.26, v1, zt + 2)]), FAIR_WHITE,
            sh=(0.0, 0.8), lw=0.7, line_color=FAIR_RED)
        for s in (0.33, 0.45, 0.57, 0.69):
            x, y = iso(s, v1, zt + 7)
            Ell(x, y, 1.2, 1.8).draw(lay, fill=FAIR_RED)
    # the near wheels, in the plane of the face the camera sees
    for u in (0.22, 0.78):
        _wheel(lay, u, v1 + 0.02, 11.5, 11.5, FAIR_GOLD)
    _done(d, lay, ink(shade(body, 0.8)), 1.05)
    if f == 1:
        x, y = iso(0.7, 0.5, zt + 10)
        _smoke(d, x, y - 4, 2, k=0.7)
    if f == 3:
        x, y = iso(0.78, v1, zt + 4)
        glow(d, x, y, 7.0, FAIR_GOLD, strength=0.6)
        Ell(x, y, 1.6, 1.6).draw(d, fill=(255, 246, 200))


def _mirror(d, f, r):
    """A tall mirror out in the hall of mirrors' gardens, in a gilt frame on two curled feet, the dusk's sky lying in its
    glass and a streak of shine across it: an oval; a funhouse mirror, its frame and glass wavy; a screen of three panels
    standing at angles; an oval cracked across, a star of cracks where something struck it."""
    shadow(d, 40, 96, 16, 6)
    lay = d.sub()
    gilt = FAIR_GOLD

    def glass_in(shape, x0, y0, x1, y1):
        def fill(layer):
            for i in range(8):
                t = i / 8.0
                col = mix((176, 150, 214), (240, 196, 186), t)
                Poly([(x0 - 20, y0 + (y1 - y0) * t), (x1 + 20, y0 + (y1 - y0) * t), (x1 + 20, y0 + (y1 - y0) * (t + 0.13)),
                      (x0 - 20, y0 + (y1 - y0) * (t + 0.13))]).draw(layer, fill=col)
            stroke(layer, [(x0 - 2, y0 + 16), (x1 + 2, y0 - 4)], 3.0, (255, 255, 255, 170))
            stroke(layer, [(x0 - 2, y0 + 24), (x1 + 2, y0 + 4)], 1.2, (255, 255, 255, 140))
        clipped(lay, shape, fill)
    for (fx, fy) in ((32, 96), (48, 96)):
        cel(lay, Poly([(fx - 3.4, fy), (fx + 3.4, fy), (fx + 1.6, fy - 8), (fx - 1.6, fy - 8)]), gilt, sh=(0.8, 0.0), lw=0.7)
    if f in (0, 3):
        cel(lay, Ell(40, 56, 15.0, 30.0), gilt, sh=(1.4, 1.4), lw=0.9)
        inner = Ell(40, 56, 11.6, 26.4)
        inner.draw(lay, fill=FAIR_GLASS)
        glass_in(inner, 28, 30, 52, 82)
        cel(lay, Ell(40, 25.0, 4.0, 3.4), gilt, sh=(0.6, 0.6), lw=0.7)
        if f == 3:
            for a in (20, 80, 140, 200, 260, 320):
                aa = math.radians(a)
                stroke(lay, [(44, 50), (44 + math.cos(aa) * 9.0, 50 + math.sin(aa) * 11.0)], 0.6, (90, 80, 110))
            stroke(lay, [(30, 72), (44, 50), (50, 34)], 0.6, (90, 80, 110))
    elif f == 1:
        outer = Poly([(25 + 2.4 * math.sin(t * 0.5), 88 - t) for t in range(0, 64, 2)] +
                     [(55 + 2.4 * math.sin(t * 0.5 + 2.0), 24 + t) for t in range(0, 64, 2)])
        cel(lay, outer, gilt, sh=(1.4, 1.4), lw=0.9)
        inner = Poly([(28.5 + 2.4 * math.sin(t * 0.5), 85 - t) for t in range(0, 58, 2)] +
                     [(51.5 + 2.4 * math.sin(t * 0.5 + 2.0), 27 + t) for t in range(0, 58, 2)])
        inner.draw(lay, fill=FAIR_GLASS)
        glass_in(inner, 28, 27, 52, 85)
        cel(lay, Poly([(34, 26), (46, 26), (43, 19), (37, 19)]), gilt, sh=(0.5, 0.5), lw=0.7)
    else:
        for (x0, y0, x1, y1, skew) in ((16, 44, 30, 92, 4.0), (32, 34, 48, 90, 0.0), (50, 44, 64, 92, -4.0)):
            panel = Poly([(x0, y0 + skew), (x1, y0 - skew), (x1, y1 - skew), (x0, y1 + skew)])
            cel(lay, panel, gilt, sh=(1.0, 1.0), lw=0.8)
            inner = Poly([(x0 + 2, y0 + skew + 2.5), (x1 - 2, y0 - skew + 2.5), (x1 - 2, y1 - skew - 2.5), (x0 + 2, y1 + skew - 2.5)])
            inner.draw(lay, fill=FAIR_GLASS)
            glass_in(inner, x0, y0, x1, y1)
    _done(d, lay, ink(shade(gilt, 1.0)), 1.0)
    _glint(d, 34, 38 if f != 2 else 46, 0.9)


def _rails(d, u0, u1, v):
    """A length of track along world x at v: sleepers under two steel rails, the rails lit along their tops."""
    for i in range(7):
        u = u0 + (u1 - u0) * (i + 0.5) / 7.0
        cel(d, Poly([iso(u - 0.035, v - 0.16), iso(u + 0.035, v - 0.16), iso(u + 0.035, v + 0.16), iso(u - 0.035, v + 0.16)]),
            FAIR_SLEEPER, sh=None, lw=0.5)
    for dv in (-0.09, 0.09):
        stroke(d, [iso(u0, v + dv, 1.2), iso(u1, v + dv, 1.2)], 1.6, shade(FAIR_RAIL, 0.8))
        stroke(d, [iso(u0, v + dv, 1.8), iso(u1, v + dv, 1.8)], 0.6, lit(FAIR_RAIL, 0.8))


def _skull_front(d, x, y, k=1.0):
    """The ghost train's figurehead: a grinning skull, its eyes lit a sickly green."""
    cel(d, Ell(x, y, 5.6 * k, 5.2 * k), FAIR_BONE, sh=(0.9 * k, 0.9 * k), lw=0.7)
    cel(d, RRect(x - 3.4 * k, y + 2.6 * k, x + 3.4 * k, y + 6.6 * k, 1.4 * k), FAIR_BONE, sh=(0.6 * k, 0.4 * k), lw=0.6)
    for sx in (-1, 1):
        Ell(x + sx * 2.2 * k, y - 0.4 * k, 1.6 * k, 1.8 * k).draw(d, fill=(40, 20, 40))
        Ell(x + sx * 2.2 * k, y - 0.2 * k, 0.7 * k, 0.8 * k).draw(d, fill=(150, 255, 150))
    Poly([(x - 0.7 * k, y + 2.0 * k), (x + 0.7 * k, y + 2.0 * k), (x, y + 0.6 * k)]).draw(d, fill=(40, 20, 40))
    for i in range(4):
        stroke(d, [(x - 2.4 * k + i * 1.6 * k, y + 3.4 * k), (x - 2.4 * k + i * 1.6 * k, y + 6.0 * k)], 0.4 * k, (120, 110, 100))


def _ghost_car(d, f, r):
    """The ghost train in its yards: a length of track along world x, and on it a little car painted purple with a grinning
    skull for its front and a bar across its seat; two smaller cars coupled; a buffer stop of timber with a red lamp; or a
    signal post, its arm down and its lamp lit green. Its lamps are drawn after the ring, with their glow."""
    shadow(d, 40, 97, 28, 10)
    lay = d.sub()
    _rails(lay, 0.05, 0.95, 0.55)
    lamp = None
    if f in (0, 1):
        cars = ((0.20, 0.80),) if f == 0 else ((0.08, 0.46), (0.54, 0.92))
        for i, (a, b) in enumerate(cars):
            Tp, L, R = _vbox(lay, a, b, 0.38, 0.72, 4, 24 if f == 0 else 19, FAIR_GHOST, tones=(0.05, 1.3))
            stroke(lay, [L(0.0, 0.2), L(1.0, 0.2)], 1.0, FAIR_GOLD)
            for s in (0.15, 0.85):
                x, y = L(s, 1.0)
                cel(lay, Ell(x, y - 1.0, 2.6, 2.6), (40, 36, 46), sh=None, lw=0.6)
            # its seat's back and the bar across it
            stroke(lay, [Tp(0.2, 0.2), Tp(0.8, 0.2)], 2.6, shade(FAIR_GHOST, 0.6))
            stroke(lay, [Tp(0.15, 0.7), Tp(0.85, 0.7)], 0.9, FAIR_RAIL)
            x, y = R(0.5, 0.35)
            _skull_front(lay, x + 1.5, y - 4.0, 1.15 if f == 0 else 0.9)
        if f == 1:
            stroke(lay, [iso(0.46, 0.55, 8), iso(0.54, 0.55, 8)], 1.4, (60, 56, 66))
    elif f == 2:
        # a buffer stop: two posts, a beam across them, a red lamp on it
        for v in (0.42, 0.68):
            _post(lay, 0.8, v, 0, 18, FAIR_SLEEPER, w=1.8, lw=0.8)
        Tp, L, R = _vbox(lay, 0.74, 0.84, 0.36, 0.74, 12, 18, (210, 60, 50), tones=(0.05, 1.3))
        for s in (0.2, 0.6):
            stroke(lay, [R(s, 0.0), R(s + 0.2, 1.0)], 1.2, FAIR_WHITE)
        lamp = (iso(0.8, 0.55, 26), (255, 80, 60))
        _post(lay, 0.8, 0.55, 18, 24, (70, 70, 80), w=0.9, lw=0.6)
    else:
        # a signal: a post, its arm down, a lamp lit green, a ladder up it
        _post(lay, 0.62, 0.32, 0, 66, (70, 70, 84), w=1.6, lw=0.8)
        x, y = iso(0.62, 0.32, 58)
        cel(lay, Poly(xform([(0, -2.2), (16, -2.2), (16, 2.2), (0, 2.2)], x, y, 30)), (220, 60, 50), sh=None, lw=0.7)
        stroke(lay, [(x + 6, y + 2.6), (x + 9, y + 4.4)], 1.0, FAIR_WHITE)
        cel(lay, Ell(x - 3.0, y + 4.0, 2.6, 2.6), (40, 40, 48), sh=None, lw=0.6)
        lamp = ((x - 3.0, y + 4.0), (110, 255, 140))
        for k in range(5):
            stroke(lay, [(x - 3.8, y + 12 + k * 6), (x - 0.8, y + 12 + k * 6)], 0.6, (100, 100, 114))
    _done(d, lay, ink(shade(FAIR_GHOST, 0.9)), 1.0)
    if lamp is not None:
        (lx, ly), col = lamp
        glow(d, lx, ly, 7.0, col, strength=0.7)
        Ell(lx, ly, 1.4, 1.4).draw(d, fill=lit(col, 0.8))


# ---------------------------------------------------------------------------
# The Ironpeaks (156-163; plans/mmo-bigger-world-zone-ironpeaks.md): mountains that are worked, under a cold overcast with
# smoke in it. The slag heaps' clinker (a layer of its own over the dirt); the pine steeps' needles (a detail of the dirt,
# its colour to its edge) and their firs, dark spruces with no snow on them; the giants' causeway's floor, the tops of
# basalt columns in rows that run on into the next cell (a paving, with a layer of its own); the forges that light its
# vale (lit); the smiths' anvils and troughs; the rusted iron of its scrap; the quarry's derricks and cut stone. What reads
# from a screen away is the iron grey, the rust, the pine green and the forges' orange. Every colour here is PEAK_* (a
# name is the module's: `IRON` is the iron fence's).
# ---------------------------------------------------------------------------

PEAK_SLAG = (74, 68, 64)         # Tile.Slag.color, its layer's in GroundEdges
PEAK_CLINKER = (58, 54, 54)      # lumps of it, a shade deeper and greyer
PEAK_RUST = (160, 80, 42)        # Tile.Scrap.color: iron gone to rust
PEAK_RUST_DEEP = (106, 50, 30)
PEAK_RUST_LIT = (212, 122, 62)
PEAK_NEEDLE = (150, 94, 50)      # fallen needles on the dirt
PEAK_SPRUCE = (46, 90, 60)       # Tile.Fir.color: a spruce's boughs, darker and bluer than the snowy fir's
PEAK_BASALT = (90, 96, 104)      # Tile.Hexstone.color: the columns' tops
PEAK_JOINT = (44, 46, 54)        # ...the joints between them
PEAK_FORGE = (255, 138, 48)      # Tile.Forge.color: the forge's mouth
PEAK_IRON = (80, 90, 100)        # Tile.Anvil.color: worked iron
PEAK_STONE = (150, 146, 140)     # a forge's and a trough's grey stone
PEAK_BRICK = (150, 82, 62)
PEAK_TIMBER = (128, 92, 60)
PEAK_LEATHER = (110, 70, 46)
PEAK_CUT = (180, 170, 160)       # Tile.Derrick.color: cut stone
PEAK_ROPE = (196, 170, 120)
PEAK_WATER = (64, 84, 98)        # quench water, dark


def _slag(d, f, r):
    """The slag heaps' floor: clinker from the furnaces, its own near black gone grey-brown to its edge, a lay of rust over
    it and one a shade deeper, lumps of clinker lying in it (each lit on top, its shadow under it), and on one variant a
    rusted bolt, on another a glassy cinder catching the light. As quiet as gravel: the rust and the lumps are only a few
    levels off the slag."""
    ground_fill(d, PEAK_SLAG)
    _lays(d, r, PEAK_SLAG, 0, 1, deep_k=0.3, lim=0.78)
    taken = []
    for (x, y) in spots(r, 1, 11.0, 4.0, 4.0, gap=16.0, lim=0.74, taken=taken):
        _lay(d, x, y, 10.0 * r.uniform(0.8, 1.0), 4.2, mix(PEAK_SLAG, PEAK_RUST, 0.26), r, lobes=3)
    tones = (PEAK_CLINKER, mix(PEAK_CLINKER, PEAK_RUST, 0.22), mix(PEAK_CLINKER, (96, 96, 104), 0.4))
    for i, (x, y) in enumerate(spots(r, (3, 2, 3, 3)[f], 3.6, 2.4, 2.8, gap=12.0, lim=0.84, taken=taken)):
        k = r.uniform(0.85, 1.2)
        _stone_lying(d, x, y, 2.8 * k, 1.8 * k, tones[(i + f) % 3], k)
    if f == 1:
        for (x, y) in spots(r, 1, 4.0, 1.6, 1.6, gap=10.0, lim=0.7, taken=taken):
            # a rusted bolt lying, its nut on it
            stroke(d, [(x - 3.0 + 0.4, y + 1.0 + 0.6), (x + 3.0 + 0.4, y - 0.6 + 0.6)], 1.3, shade(PEAK_SLAG, 0.6))
            stroke(d, [(x - 3.0, y + 1.0), (x + 3.0, y - 0.6)], 1.1, mix(PEAK_RUST, PEAK_SLAG, 0.35))
            Ell(x + 2.6, y - 0.5, 1.4, 1.0).draw(d, fill=mix(PEAK_RUST_DEEP, PEAK_SLAG, 0.3))
    elif f == 3:
        for (x, y) in spots(r, 1, 3.0, 1.8, 1.6, gap=10.0, lim=0.7, taken=taken):
            # a glassy cinder: dark, a lit facet
            Ell(x + 0.4, y + 0.6, 2.4, 1.3).draw(d, fill=shade(PEAK_SLAG, 0.5))
            Poly([(x - 2.2, y), (x - 0.4, y - 1.8), (x + 2.0, y - 0.6), (x + 1.0, y + 1.0), (x - 1.4, y + 0.9)]).draw(
                d, fill=mix(PEAK_SLAG, (70, 70, 96), 0.5))
            Poly([(x - 1.2, y - 0.4), (x - 0.3, y - 1.4), (x + 0.8, y - 0.8)]).draw(d, fill=mix(PEAK_SLAG, (150, 156, 190), 0.45))


def _needle_strew(d, x, y, n, r, k=1.0):
    """Fallen needles lying every way about (x, y): short dark strokes, in pairs as they fall, a few lit."""
    for i in range(n):
        a = r.uniform(0, math.pi)
        ln = r.uniform(2.6, 4.0) * k
        px, py = x + r.uniform(-4.0, 4.0) * k, y + r.uniform(-1.8, 1.8) * k
        dx, dy = math.cos(a) * ln / 2.0, math.sin(a) * ln / 4.0
        col = shade(PEAK_NEEDLE, 0.35) if i % 3 else lit(PEAK_NEEDLE, 0.3)
        stroke(d, [(px - dx, py - dy), (px + dx, py + dy)], 0.75 * k, col)


def _needles(d, f, r):
    """The pine steeps' floor: the dirt's own colour to its edge (a detail of the dirt), under drifts of fallen needles,
    each a lay of the needles' rusty brown with needles lying every way over it, a few loose ones between, and on two
    variants a fir cone with its scales. Kept off the edge, and nothing bright."""
    ground_fill(d, DIRT)
    _lays(d, r, DIRT, 0, 1, deep_k=0.3, lim=0.78)
    taken = []
    for (x, y) in spots(r, (2, 2, 3, 2)[f], 9.0, 3.6, 3.6, gap=15.0, lim=0.76, taken=taken):
        _lay(d, x, y, 9.5 * r.uniform(0.85, 1.0), 3.8, mix(DIRT, PEAK_NEEDLE, 0.62), r, lobes=3)
        _needle_strew(d, x, y, 12, r, 1.1)
    for (x, y) in spots(r, 3, 4.0, 1.6, 1.6, gap=8.0, lim=0.82, taken=[]):
        _needle_strew(d, x, y, 3, r, 1.0)
    if f in (0, 2):
        for (x, y) in spots(r, 1, 3.4, 2.4, 1.8, gap=10.0, lim=0.66, taken=taken):
            Ell(x + 0.5, y + 1.0, 3.2, 1.2).draw(d, fill=shade(DIRT, 0.5))
            cel(d, Ell(x, y, 3.0, 1.9), shade(PEAK_NEEDLE, 0.5), sh=(0.6, 0.4), line=False)
            for j in range(4):
                stroke(d, [(x - 2.0 + j * 1.3, y - 1.4), (x - 1.6 + j * 1.3, y + 1.4)], 0.45, shade(PEAK_NEEDLE, 1.2))
            Ell(x - 1.0, y - 0.8, 1.0, 0.5).draw(d, fill=lit(PEAK_NEEDLE, 0.4))


def _spruce(d, cx, foot, tiers, k=1.0, col=PEAK_SPRUCE, broken=False):
    """A spruce standing on (cx, foot): tiers of boughs whose edges hang in points, each lit on its left and in shade on
    its right, the snowy fir's drawing with no snow and a darker, bluer green; `broken`, its top snapped off by a storm, a
    splintered stub of trunk standing out of its highest tier."""
    cel(d, Poly([(cx - 2.6 * k, foot + 1), (cx - 2.4 * k, foot - 9 * k), (cx + 2.4 * k, foot - 9 * k), (cx + 2.6 * k, foot + 1)]),
        BARK, sh=(1.6 * k, 0.0), lw=1.0)
    for i, (yb, hw, ht) in enumerate(tiers):
        yb = foot - (96 - yb) * k
        hw *= k
        ht *= k
        apex = (cx, yb - ht)
        nb = 5 if hw > 14 else 4
        edge = []
        for j in range(2 * nb + 1):
            s = j / float(2 * nb)
            x = cx + hw - 2 * hw * s
            y = yb + (2.8 * k if j % 2 == 0 else -0.6 * k) + 1.8 * k * math.sin(s * math.pi)
            edge.append((x, y))
        if broken and i == len(tiers) - 1:
            # the stub of the trunk above the last tier, splintered pale where it broke
            sx, sy = cx, apex[1]
            cel(d, Poly([(sx - 2.0 * k, sy + 6 * k), (sx - 1.6 * k, sy - 9 * k), (sx - 0.4 * k, sy - 6 * k), (sx + 0.6 * k, sy - 11 * k),
                         (sx + 1.8 * k, sy - 7 * k), (sx + 2.0 * k, sy + 6 * k)]), BARK, sh=(1.0 * k, 0.0), lw=0.9)
            Poly([(sx - 1.6 * k, sy - 9 * k), (sx - 0.4 * k, sy - 6 * k), (sx + 0.6 * k, sy - 11 * k), (sx + 1.2 * k, sy - 8 * k),
                  (sx - 1.0 * k, sy - 7.6 * k)]).draw(d, fill=(236, 214, 170))
        tier = Poly([apex] + edge)
        lay = d.sub()
        tier.draw(lay, fill=col)
        m = lay.sub()
        tier.draw(m, fill=(255, 255, 255))
        sh = lay.sub()
        Poly([(apex[0] + 0.5, apex[1]), (cx + hw * 0.18, yb - ht * 0.2), (cx + hw * 0.1, yb + 4), (cx + hw + 3, yb + 4),
              (cx + hw + 3, apex[1])]).draw(sh, fill=shade(col, 1.1))
        Poly([(apex[0] - 0.6, apex[1] + 2), (cx - hw * 0.62, yb - 1.5), (cx - hw * 0.4, yb - 0.5), (apex[0] - 0.2, apex[1] + 5)]).draw(
            sh, fill=lit(col, 0.5))
        lay.merge(sh, clip=m)
        for j in range(1, 2 * nb, 2):
            ex, ey = edge[j]
            stroke(lay, [(cx + (ex - cx) * 0.45, yb - ht * 0.42), (ex, ey - 1.6 * k)], 0.5, shade(col, 0.9 if ex < cx else 1.8))
        _ring(lay, ink(shade(col, 0.5)), 1.15)
        d.merge(lay)


def _fir(d, f, r):
    """A dark green spruce of the pine steeps, no snow on it (the snowy fir is `pine`): a tall one; a broad one, a cone
    lying at its foot; two, a young one beside an older; and one a storm broke, its top snapped off and the stub of its
    trunk splintered pale. Drawn as the snowy fir is drawn, its boughs a darker, bluer green."""
    if f == 0:
        shadow(d, 40, 94, 18, 7)
        _spruce(d, 40, 96, ((88, 24, 22), (72, 20, 21), (56, 16, 20), (41, 12, 20), (28, 7, 17)))
    elif f == 1:
        shadow(d, 40, 94, 22, 7)
        _spruce(d, 40, 96, ((88, 28, 24), (69, 24, 23), (51, 18, 22), (35, 11, 19)), col=mix(PEAK_SPRUCE, (60, 104, 60), 0.3))
        cel(d, Ell(55, 95.5, 2.4, 1.4), shade(PEAK_NEEDLE, 0.5), sh=(0.5, 0.3), lw=0.6)
    elif f == 2:
        shadow(d, 40, 94, 22, 7)
        _spruce(d, 46, 96, ((88, 22, 21), (71, 18, 20), (55, 14, 19), (40, 10, 19), (28, 6, 15)), k=0.98)
        _spruce(d, 26, 98, ((88, 20, 18), (73, 15, 17), (59, 11, 16)), k=0.6, col=mix(PEAK_SPRUCE, (70, 116, 66), 0.35))
    else:
        shadow(d, 40, 94, 18, 7)
        _spruce(d, 40, 96, ((88, 25, 22), (71, 21, 21), (55, 16, 20)), broken=True)


# the causeway's columns: three across a cell along world x and four rows down it, each row a column's half along from
# the last, so the pattern comes round with the cell and a column at a cell's edge runs on into the next
HEX_ALONG, HEX_ROWS = 3, 4


def _hex_corners():
    """The corners of a column's top in the cell's own (u, v) about its middle: the cell of the lattice its neighbours
    leave it (each corner the point as far from three of them), a little in from the joint."""
    a = (1.0 / HEX_ALONG, 0.0)
    b = (0.5 / HEX_ALONG, 1.0 / HEX_ROWS)
    ring = [a, b, (b[0] - a[0], b[1]), (-a[0], 0.0), (-b[0], -b[1]), (a[0] - b[0], -b[1])]
    pts = []
    for i in range(6):
        p, q = ring[i], ring[(i + 1) % 6]
        # the point as far from the middle as from p and from q
        det = 2.0 * (p[0] * q[1] - p[1] * q[0])
        pp, qq = p[0] ** 2 + p[1] ** 2, q[0] ** 2 + q[1] ** 2
        pts.append(((pp * q[1] - qq * p[1]) / det, (qq * p[0] - pp * q[0]) / det))
    return pts


def _hexstone(d, f, r):
    """The giants' causeway's floor: the tops of basalt columns, three across a cell along world x and four rows down it,
    each row half a column along from the last, so a column at a cell's edge runs on into the next and is the same in all
    four variants (its tone by where it lies in the lattice) and only those wholly inside a cell change with the variant,
    as the cobbles' setts do. Each top a flat six-sided face, its own tone among four dark blue-greys, lit along its far
    edges and shaded along its near ones, in joints a step darker; one with a crack across it, one with a fleck of
    lichen. A paving: GroundEdges gives it a layer and a riser of dark column faces where it stands over lower ground."""
    ground_fill(d, PEAK_JOINT)
    corners = _hex_corners()
    tones = (PEAK_BASALT, mix(PEAK_BASALT, (110, 116, 120), 0.5), mix(PEAK_BASALT, (74, 80, 96), 0.5),
             mix(PEAK_BASALT, (100, 98, 96), 0.45))
    shrink = 0.86
    for j in range(-1, HEX_ROWS + 1):
        v = j / float(HEX_ROWS)
        off = 0.5 * (j % 2) / HEX_ALONG
        for i in range(-1, HEX_ALONG + 1):
            u = i / float(HEX_ALONG) + off
            pts = [(u + cu * shrink, v + cv * shrink) for (cu, cv) in corners]
            inside = all(0.0 < pu < 1.0 and 0.0 < pv < 1.0 for (pu, pv) in pts)
            pick = (((i % HEX_ALONG) * 7 + (j % HEX_ROWS) * 5) % 4) if not inside else ((i * 5 + j * 3 + f * 3 + r.randrange(2)) % 4)
            col = tones[pick]
            quad = [iso(pu, pv) for (pu, pv) in pts]
            Poly([(x + 0.4, y + 0.7) for (x, y) in quad]).draw(d, fill=shade(PEAK_JOINT, 0.3))
            cel(d, Poly(quad), col, sh=(1.0, 0.8), tone=shade(col, 0.4), hi=(0.8, 0.6), hi_tone=lit(col, 0.32), line=False)
            if inside and pick == f % 4:
                x, y = iso(u, v)
                if f == 2:
                    _crackline(d, r, x, y, 10.0, shade(col, 0.9), lit(col, 0.25), 0.8)
                elif f == 1:
                    Ell(x - 1.5, y + 0.4, 2.0, 1.0).draw(d, fill=mix(col, (150, 160, 110), 0.45))


def _forge(d, f, r):
    """The forge vale's light, which lights the ground round it a forge's orange in the game: a smith's forge, a hearth of
    grey stone under a hood with a chimney stub, its fire's mouth glowing on the face the camera sees and the leather
    bellows beside it; a smelter, a squat round furnace of brick, molten iron running from its tap into a mould; a
    charcoal clamp, a dome of turf smoking, a vent in it glowing, split logs stacked by it; and an open hearth with its
    fire and coals, the tongs and a hammer on its edge and a bucket by it. What burns is drawn after the ring, with its
    warmth on what is beside it."""
    lay = d.sub()
    fire = None
    smoke = None
    if f == 0:
        shadow(d, 40, 97, 27, 10)
        Tp, L, R = _vbox(lay, 0.16, 0.80, 0.30, 0.74, 0, 26, PEAK_STONE, tones=(0.1, 1.4))
        for s in (0.33, 0.66):
            stroke(lay, [L(s, 0.0), L(s, 1.0)], 0.5, shade(PEAK_STONE, 0.8))
        stroke(lay, [L(0.0, 0.5), L(1.0, 0.5)], 0.5, shade(PEAK_STONE, 0.8))
        _chip(lay, *L(0.18, 0.2), 0.8, PEAK_STONE)
        # the fire's mouth, an arch in the long face
        mouth = [L(0.32, 0.92), L(0.32, 0.45), L(0.40, 0.30), L(0.52, 0.27), L(0.62, 0.30), L(0.70, 0.45), L(0.70, 0.92)]
        cel(lay, Poly(mouth), (60, 30, 24), sh=None, lw=0.8, line_color=shade(PEAK_STONE, 1.6))
        # the hood over it and its chimney stub
        _vbox(lay, 0.24, 0.72, 0.36, 0.66, 26, 34, shade(PEAK_STONE, 0.3), tones=(0.1, 1.4))
        _vcyl(lay, iso(0.48, 0.5, 0)[0], iso(0.48, 0.5, 34)[1], 4.4, 18.0, PEAK_BRICK, ry=2.0)
        smoke = iso(0.48, 0.5, 52)
        # the bellows on the right face's end
        bx, by = R(0.5, 0.45)
        cel(lay, Poly([(bx + 1, by - 6), (bx + 13, by - 2), (bx + 13, by + 2), (bx + 1, by + 6)]), PEAK_LEATHER, sh=(0.8, 0.8), lw=0.8)
        stroke(lay, [(bx + 13, by), (bx + 19, by + 1)], 1.6, PEAK_TIMBER)
        for t in (0.35, 0.65):
            stroke(lay, [(bx + 1 + 12 * t, by - 6 + 4 * t), (bx + 1 + 12 * t, by + 6 - 4 * t)], 0.5, shade(PEAK_LEATHER, 0.8))
        fx, fy = L(0.51, 0.9)
        fire = (fx, fy, 9.0, 13.0, 0.5, 1.0)
    elif f == 1:
        shadow(d, 40, 97, 22, 9)
        out = _vcyl(lay, 40, 93.0, 15.0, 40.0, PEAK_BRICK, ry=6.0)
        for y in (84.0, 74.0, 64.0):
            stroke(lay, arc_pts(40, y, 15.0, 6.0, 10, 170, 12), 0.6, shade(PEAK_BRICK, 0.9))
        for (x, y) in ((33.0, 79.0), (45.0, 69.0), (37.0, 59.0)):
            stroke(lay, [(x, y), (x, y + 5)], 0.5, shade(PEAK_BRICK, 0.9))
        # its iron bands, its top's rim
        stroke(lay, arc_pts(40, 88.0, 15.2, 6.1, 0, 180, 14), 1.4, PEAK_IRON)
        stroke(lay, arc_pts(40, 58.0, 15.2, 6.1, 0, 180, 14), 1.4, PEAK_IRON)
        # the tap hole, and the iron running from it down a spout into its mould
        cel(lay, Ell(33.0, 82.0, 3.0, 2.4), (60, 30, 24), sh=None, lw=0.6)
        cel(lay, Poly([(31.0, 83.5), (35.0, 83.5), (29.5, 91.0), (26.0, 90.0)]), PEAK_STONE, sh=(0.6, 0.0), lw=0.6)
        _vbox(lay, 0.14, 0.34, 0.62, 0.82, 0, 4, shade(PEAK_STONE, 0.3), tones=(0.1, 1.4))
        fire = (40, 54.0, 13.0, 15.0, -0.8, -1.0)
        smoke = (40, 38.0)
    elif f == 2:
        shadow(d, 40, 96, 26, 9)
        # split logs stacked by it
        for (u, z) in ((0.70, 3.0), (0.70, 8.6), (0.70, 14.2)):
            _lying_drum(lay, 0.08, 0.30, u, z, 2.8, PEAK_TIMBER, end=(214, 176, 120))
        dome = Poly(arc_pts(44, 92, 24, 30, 180, 360, 20) + arc_pts(44, 92, 24, 6, 0, 180, 12)[1:-1])
        cel(lay, dome, (96, 104, 66), sh=(3.0, 2.0), tone=shade((96, 104, 66), 0.5), lw=0.9)
        for (x, y) in ((34, 76), (50, 70), (42, 84), (56, 82)):
            stroke(lay, [(x - 3, y), (x + 3, y - 1)], 0.6, shade((96, 104, 66), 0.9))
        cel(lay, Ell(44, 66, 4.0, 2.6), (60, 30, 24), sh=None, lw=0.6)
        fire = (44, 67.0, 6.0, 7.0, 0.3, 1.0)
        smoke = (44, 60.0)
    else:
        shadow(d, 40, 97, 26, 9)
        Tp, L, R = _vbox(lay, 0.12, 0.84, 0.28, 0.78, 0, 12, PEAK_STONE, tones=(0.1, 1.4))
        bed = [Tp(0.1, 0.15), Tp(0.9, 0.15), Tp(0.9, 0.85), Tp(0.1, 0.85)]
        Poly(bed).draw(lay, fill=(70, 40, 34))
        for (s, t) in ((0.3, 0.4), (0.5, 0.6), (0.62, 0.35), (0.42, 0.72), (0.75, 0.6)):
            x, y = Tp(s, t)
            Ell(x, y, 2.6, 1.4).draw(lay, fill=EMBER)
            Ell(x - 0.4, y - 0.3, 1.1, 0.6).draw(lay, fill=EMBER_HOT)
        # the tongs and a hammer laid on its near edge
        a, b = L(0.12, 0.05), L(0.62, 0.0)
        stroke(lay, [(a[0], a[1] - 1.5), (b[0], b[1] - 2.0)], 1.0, PEAK_IRON)
        stroke(lay, [(a[0], a[1] + 0.2), (b[0], b[1] - 0.6)], 1.0, PEAK_IRON)
        hx, hy = L(0.82, 0.0)
        stroke(lay, [(hx - 6, hy + 1.0), (hx + 2, hy - 2.0)], 1.4, PEAK_TIMBER)
        cel(lay, RRect(hx + 0.5, hy - 5.5, hx + 4.5, hy - 0.5, 0.8), PEAK_IRON, sh=(0.6, 0.4), lw=0.6)
        # a bucket by it
        _vcyl(lay, iso(0.94, 0.9, 0)[0], iso(0.94, 0.9, 0)[1], 4.4, 8.0, PEAK_TIMBER, ry=1.9, top=PEAK_WATER)
        x, y = Tp(0.5, 0.5)
        fire = (x, y + 1.0, 14.0, 16.0, 1.0, 1.0)
    _done(d, lay, ink(shade(PEAK_STONE, 0.9)), 1.05)
    if fire is not None:
        x, y, w, h, sway, flip = fire
        _blaze(d, x, y, w, h, sway, flip)
        _warmth(d, x, y - h * 0.3, 14, (255, 160, 80), 0.6, 0.8)
        _sparks(d, x, y, ((-3.0, h + 1.0, 0.9), (3.4, h - 2.0, 0.8)))
    if f == 1:
        # the iron running from the tap, white-hot, and glowing in its mould
        stroke(d, [(30.5, 85.5), (28.0, 90.0)], 1.6, (255, 196, 90))
        stroke(d, [(30.5, 85.5), (28.0, 90.0)], 0.6, (255, 244, 200))
        x, y = iso(0.24, 0.72, 4)
        Ell(x, y, 5.0, 2.2).draw(d, fill=(255, 150, 60))
        Ell(x - 0.6, y - 0.4, 2.4, 1.0).draw(d, fill=(255, 226, 150))
        _warmth(d, 30, 89, 10, (255, 150, 70), 0.5, 0.8)
    if smoke is not None:
        _smoke(d, smoke[0], smoke[1], 3, col=(150, 146, 150), a=110, k=0.8)


def _anvil_shape(cx, y, k=1.0):
    """An anvil's outline seen from the side, standing on (cx, y): its horn to the left, its heel to the right, its waist."""
    return Poly([(cx - 15 * k, y - 13 * k), (cx - 6 * k, y - 15.5 * k), (cx + 13 * k, y - 15.5 * k), (cx + 13 * k, y - 11.5 * k),
                 (cx + 6 * k, y - 10.5 * k), (cx + 4 * k, y - 5.5 * k), (cx + 7.5 * k, y), (cx - 7.5 * k, y), (cx - 4 * k, y - 5.5 * k),
                 (cx - 6 * k, y - 10.5 * k), (cx - 9 * k, y - 11.5 * k)])


def _anvil(d, f, r):
    """The smiths' gear, in the forge vale and Anvilgate's yards: an anvil on its block of oak, a hammer resting on it and a
    horseshoe cooling by it; a quench trough of stone, its water dark and the tongs standing in it; a grindstone in its
    frame with its crank and a drip tray; a rack of horseshoes and tongs hung on pegs."""
    lay = d.sub()
    steam = None
    if f == 0:
        shadow(d, 40, 96, 18, 7)
        _vcyl(lay, 40, 95.0, 11.0, 13.0, PEAK_TIMBER, ry=4.6, top=(196, 160, 110))
        for y in (89.0, 85.0):
            stroke(lay, arc_pts(40, y, 11.0, 4.6, 20, 160, 10), 0.5, shade(PEAK_TIMBER, 0.8))
        cel(lay, _anvil_shape(40, 83.0, 1.45), PEAK_IRON, sh=(1.8, 1.6), tone=shade(PEAK_IRON, 0.45), hi=(1.0, 1.0),
            hi_tone=lit(PEAK_IRON, 0.7), lw=1.0)
        stroke(lay, [(21, 63.4), (58, 61.3)], 1.1, lit(PEAK_IRON, 1.2))
        # the hammer resting on its face
        stroke(lay, [(41, 59.0), (56, 52.0)], 1.8, PEAK_TIMBER)
        cel(lay, RRect(35.0, 55.0, 42.5, 61.5, 1.0), shade(PEAK_IRON, 0.3), sh=(0.6, 0.5), lw=0.6)
        # a horseshoe on the block's rim, still glowing a little
        stroke(lay, arc_pts(49.0, 91.0, 3.4, 2.0, 200, 520, 12), 1.2, (210, 120, 70))
    elif f == 1:
        shadow(d, 40, 97, 26, 9)
        Tp, L, R = _vbox(lay, 0.10, 0.90, 0.38, 0.70, 0, 16, PEAK_STONE, tones=(0.1, 1.4))
        Poly([Tp(0.08, 0.15), Tp(0.92, 0.15), Tp(0.92, 0.85), Tp(0.08, 0.85)]).draw(lay, fill=PEAK_WATER)
        stroke(lay, [Tp(0.15, 0.3), Tp(0.6, 0.3)], 0.8, lit(PEAK_WATER, 0.6))
        _chip(lay, *L(0.7, 0.2), 0.8, PEAK_STONE)
        stroke(lay, [L(0.0, 0.5), L(1.0, 0.5)], 0.5, shade(PEAK_STONE, 0.8))
        # the tongs standing in it
        x, y = Tp(0.7, 0.5)
        stroke(lay, [(x - 1.2, y), (x - 3.0, y - 22)], 1.0, PEAK_IRON)
        stroke(lay, [(x + 1.2, y), (x + 0.6, y - 22)], 1.0, PEAK_IRON)
        stroke(lay, [(x - 3.0, y - 22), (x - 1.0, y - 25), (x + 0.6, y - 22)], 0.9, PEAK_IRON)
        steam = Tp(0.35, 0.5)
    elif f == 2:
        shadow(d, 40, 96, 22, 8)
        # its frame of timber, the stone wheel on its axle, the crank, the tray under it
        _vbox(lay, 0.20, 0.80, 0.42, 0.62, 0, 4, shade(PEAK_TIMBER, 0.3), tones=(0.1, 1.4))
        for u in (0.28, 0.72):
            _post(lay, u, 0.52, 4, 30, PEAK_TIMBER, w=1.6, lw=0.8)
        x, y = iso(0.5, 0.52, 34)
        cel(lay, Ell(x, y, 5.6, 15.0), PEAK_CUT, sh=(1.6, 1.0), tone=shade(PEAK_CUT, 0.5), lw=0.9)
        Ell(x, y, 1.6, 2.4).draw(lay, fill=PEAK_IRON)
        stroke(lay, arc_pts(x, y, 4.2, 12.0, 120, 240, 8), 0.5, shade(PEAK_CUT, 0.7))
        hx, hy = iso(0.80, 0.52, 34)
        stroke(lay, [(x, y), (hx + 4, hy)], 1.0, PEAK_IRON)
        stroke(lay, [(hx + 4, hy), (hx + 4, hy + 6)], 1.4, PEAK_TIMBER)
        _vbox(lay, 0.36, 0.64, 0.62, 0.78, 0, 3, PEAK_TIMBER, tones=(0.1, 1.4))
    else:
        shadow(d, 40, 96, 22, 7)
        for u in (0.18, 0.82):
            _post(lay, u, 0.5, 0, 58, PEAK_TIMBER, w=1.8, lw=0.9)
        a, b = iso(0.18, 0.5, 52), iso(0.82, 0.5, 52)
        stroke(lay, [a, b], 2.4, PEAK_TIMBER)
        stroke(lay, [iso(0.18, 0.5, 26), iso(0.82, 0.5, 26)], 2.0, PEAK_TIMBER)
        for i in range(5):
            t = 0.12 + 0.19 * i
            x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
            Ell(x, y + 1.6, 0.9, 0.9).draw(lay, fill=shade(PEAK_TIMBER, 0.8))
            stroke(lay, arc_pts(x, y + 7.0, 3.8, 4.2, 200, 520, 12), 2.0, lit(PEAK_IRON, 0.6))
        a2, b2 = iso(0.18, 0.5, 26), iso(0.82, 0.5, 26)
        for i, t in enumerate((0.25, 0.5, 0.75)):
            x, y = a2[0] + (b2[0] - a2[0]) * t, a2[1] + (b2[1] - a2[1]) * t
            stroke(lay, [(x - 1.0, y + 1), (x - 2.6, y + 20)], 1.3, lit(PEAK_IRON, 0.5))
            stroke(lay, [(x + 1.0, y + 1), (x + 2.2, y + 20)], 1.3, lit(PEAK_IRON, 0.5))
    _done(d, lay, ink(shade(PEAK_IRON, 0.6)), 1.05)
    if f == 0:
        _glint(d, 27.0, 62.5, 0.9)
    if steam is not None:
        _smoke(d, steam[0], steam[1] - 2, 3, col=(220, 224, 230), a=90, k=0.7, lean=-1.0)


def _scrap(d, f, r):
    """Rusted iron of the slag heaps, gone orange and brown, a streak of the old grey here and there: a boiler on its side
    with its rivets and a seam burst open; a heap of girders lying across one another; a great cogwheel leaning, a tooth
    broken; a length of rail bent up out of the slag and a spoked wheel against it. No cart: the Runaway Cart is the vale's
    mob."""
    lay = d.sub()
    if f == 0:
        shadow(d, 40, 97, 28, 9)
        _lying_drum(lay, 0.10, 0.86, 0.52, 13.0, 13.0, PEAK_RUST, end=PEAK_RUST_DEEP)
        for u in (0.25, 0.45, 0.65):
            for t in (0.25, 0.5, 0.75):
                x, y = iso(u, 0.52 + 0.28 * (t - 0.5), 13.0 + 13.0 * math.sin(math.pi * t))
                Ell(x, y, 0.8, 0.7).draw(lay, fill=PEAK_RUST_LIT)
        # its iron hoops, and a hatch on its top
        for u in (0.30, 0.62):
            stroke(lay, [iso(u, 0.52 - 0.28, 13.0), iso(u, 0.52 - 0.14, 24.0), iso(u, 0.52, 26.0), iso(u, 0.52 + 0.14, 24.0),
                         iso(u, 0.52 + 0.28, 13.0)], 1.6, PEAK_RUST_DEEP)
        x, y = iso(0.46, 0.52, 26.0)
        cel(lay, Ell(x, y - 1.0, 4.0, 2.0), PEAK_RUST_DEEP, sh=None, lw=0.6)
        # the burst seam, dark inside
        x, y = iso(0.55, 0.40, 20)
        Poly([(x - 6, y), (x - 2, y - 3), (x + 3, y - 1.5), (x + 6, y + 1), (x + 1, y + 2), (x - 3, y + 1.5)]).draw(lay, fill=(40, 26, 22))
        # its flue, a stub of pipe
        x, y = iso(0.86, 0.52, 13.0)
        cel(lay, Ell(x + 1, y, 4.0, 4.6), PEAK_RUST_DEEP, sh=None, lw=0.6)
        Ell(x + 1, y, 2.2, 2.6).draw(lay, fill=(40, 26, 22))
    elif f == 1:
        shadow(d, 40, 97, 28, 9)
        for (u0, u1, v0, v1, z0, z1, col) in ((0.10, 0.90, 0.46, 0.58, 0, 6, PEAK_RUST_DEEP), (0.16, 0.84, 0.30, 0.40, 6, 12, PEAK_RUST),
                                              (0.20, 0.30, 0.20, 0.86, 12, 18, mix(PEAK_RUST, PEAK_IRON, 0.35))):
            Tp, L, R = _vbox(lay, u0, u1, v0, v1, z0, z1, col, tones=(0.1, 1.5))
        # an I-beam's flange lying askew across the heap
        _tbox(lay, 0.36, 0.92, 0.60, 0.70, 14, 4, 4, PEAK_RUST)
        for s in (0.3, 0.6):
            x, y = iso(0.10 + 0.8 * s, 0.58, 3)
            Ell(x, y, 0.8, 0.7).draw(lay, fill=PEAK_RUST_LIT)
    elif f == 2:
        shadow(d, 40, 97, 22, 8)
        cx, cy = 40.0, 66.0
        rr = 24.0
        teeth = []
        for i in range(32):
            a = math.radians(i * 360.0 / 32)
            rad = rr + (4.0 if (i // 2) % 2 == 0 else 0.0)
            if i in (10, 11):
                rad = rr - 1.5
            teeth.append((cx + math.cos(a) * rad * 0.62, cy + math.sin(a) * rad))
        cel(lay, Poly(teeth), PEAK_RUST, sh=(1.6, 1.2), tone=shade(PEAK_RUST, 0.45), lw=0.9)
        cel(lay, Ell(cx, cy, rr * 0.62 * 0.62, rr * 0.62), shade(PEAK_RUST, 0.25), sh=(1.0, 1.0), lw=0.6)
        for i in range(5):
            a = math.radians(i * 72 + 15)
            Ell(cx + math.cos(a) * 6.4, cy + math.sin(a) * 10.0, 1.8, 3.0).draw(lay, fill=(40, 26, 22))
        cel(lay, Ell(cx, cy, 2.6, 4.0), PEAK_IRON, sh=(0.5, 0.5), lw=0.6)
        stroke(lay, [(cx + 8, cy - 18), (cx + 12, cy - 6)], 1.0, mix(PEAK_IRON, PEAK_RUST, 0.4))
    else:
        shadow(d, 40, 97, 26, 9)
        # a rail bent up out of the slag, its foot and its head, rusted
        for (x, y) in ((20, 93), (29, 90)):
            cel(lay, Poly([(x - 6, y - 1), (x + 4, y - 3), (x + 6, y), (x - 4, y + 2)]), shade(PEAK_TIMBER, 0.4), sh=(0.5, 0.4), lw=0.6)
        pts = [(15, 92), (27, 88), (37, 81), (45, 68), (49, 53), (48, 40)]
        stroke(lay, pts, 6.4, PEAK_RUST_DEEP)
        stroke(lay, [(x - 0.9, y - 0.9) for (x, y) in pts], 3.4, PEAK_RUST)
        stroke(lay, [(x - 1.8, y - 1.8) for (x, y) in pts], 1.1, PEAK_RUST_LIT)
        # a spoked wheel against it
        _wheel(lay, 0.62, 0.70, 11.0, 11.0, mix(PEAK_RUST, PEAK_IRON, 0.3))
    _done(d, lay, ink(PEAK_RUST_DEEP), 1.05)
    # a streak of the old grey showing through the rust
    if f == 0:
        x, y = iso(0.3, 0.45, 22)
        stroke(d, [(x, y), (x + 9, y - 3)], 0.8, (150, 150, 156))


def _derrick(d, f, r):
    """The quarry's: a timber derrick, its mast and its boom, a block of cut stone hanging from its hook by its rope and
    its winch at its foot; a stack of cut blocks, the chisel's marks on their faces; a great block half split, iron wedges
    driven along the split and chips round its foot; a windlass, its drum wound with rope and a crank on it, a coil of rope
    by it."""
    lay = d.sub()
    if f == 0:
        shadow(d, 40, 96, 22, 8)
        _vbox(lay, 0.26, 0.74, 0.40, 0.66, 0, 5, shade(PEAK_TIMBER, 0.3), tones=(0.1, 1.4))
        foot = iso(0.40, 0.53, 5)
        top = (foot[0], foot[1] - 80.0)
        cel(lay, Poly([(foot[0] - 2.2, foot[1]), (top[0] - 1.4, top[1]), (top[0] + 1.4, top[1]), (foot[0] + 2.2, foot[1])]),
            PEAK_TIMBER, sh=(1.0, 0.0), lw=0.8)
        # its boom out to the right and its stays
        tip = (top[0] + 30.0, top[1] + 14.0)
        stroke(lay, [(foot[0] + 1.0, foot[1] - 24.0), tip], 2.0, PEAK_TIMBER)
        stroke(lay, [top, tip], 0.7, shade(PEAK_ROPE, 0.6))
        stroke(lay, [top, (foot[0] - 16.0, foot[1] + 2.0)], 0.6, shade(PEAK_ROPE, 0.6))
        # the rope down from the boom's tip, the hook and the block on it
        stroke(lay, [tip, (tip[0], tip[1] + 30.0)], 0.7, PEAK_ROPE)
        stroke(lay, arc_pts(tip[0], tip[1] + 32.0, 1.8, 2.0, 0, 200, 8), 0.9, PEAK_IRON)
        bx, by = tip[0], tip[1] + 34.0
        for (sx, ex) in ((-1, -7.0), (1, 7.0)):
            stroke(lay, [(bx, by - 2.0), (bx + ex, by + 3.0)], 0.6, PEAK_ROPE)
        cel(lay, Poly([(bx - 8, by + 3), (bx + 8, by + 3), (bx + 8, by + 13), (bx - 8, by + 13)]), PEAK_CUT, sh=(1.0, 1.0), lw=0.7)
        Poly([(bx - 8, by + 3), (bx + 8, by + 3), (bx + 6, by + 1), (bx - 6, by + 1)]).draw(lay, fill=lit(PEAK_CUT, 0.4))
        # the winch at its foot
        x, y = iso(0.56, 0.62, 10)
        cel(lay, Ell(x, y, 3.2, 3.6), PEAK_TIMBER, sh=(0.6, 0.6), lw=0.6)
        stroke(lay, arc_pts(x, y, 2.2, 2.6, 0, 360, 10), 0.6, PEAK_ROPE)
    elif f == 1:
        shadow(d, 40, 97, 28, 10)
        for (u0, u1, v0, v1, z0, z1) in ((0.08, 0.50, 0.40, 0.74, 0, 15), (0.52, 0.92, 0.42, 0.76, 0, 15), (0.24, 0.72, 0.44, 0.74, 15, 30)):
            Tp, L, R = _vbox(lay, u0, u1, v0, v1, z0, z1, PEAK_CUT, tones=(0.1, 1.4))
            for s in (0.25, 0.5, 0.75):
                a, b = L(s, 0.15), L(s + 0.06, 0.4)
                stroke(lay, [a, b], 0.45, shade(PEAK_CUT, 0.7))
            _chip(lay, *L(0.85, 0.15), 0.7, PEAK_CUT)
    elif f == 2:
        shadow(d, 40, 97, 26, 10)
        Tp, L, R = _vbox(lay, 0.12, 0.86, 0.32, 0.74, 0, 30, PEAK_CUT, tones=(0.1, 1.4))
        # the split down its long face and over its top, wedges driven along it
        split = [Tp(0.52, 0.0), Tp(0.5, 0.5), Tp(0.53, 1.0), L(0.53, 0.3), L(0.5, 0.7), L(0.52, 1.0)]
        stroke(lay, split, 1.0, shade(PEAK_CUT, 1.6))
        for t in (0.25, 0.75):
            x, y = Tp(0.51, t)
            cel(lay, Poly([(x - 2.4, y - 5.0), (x + 2.4, y - 5.0), (x + 0.6, y + 0.6), (x - 0.6, y + 0.6)]), PEAK_IRON, sh=(0.5, 0.3), lw=0.6)
        # its quarry marks
        for s in (0.15, 0.3):
            stroke(lay, [L(s, 0.2), L(s, 0.8)], 0.45, shade(PEAK_CUT, 0.7))
        for (x, y) in ((24, 95), (58, 94), (62, 92)):
            cel(lay, Poly([(x - 2, y), (x, y - 2.2), (x + 2.4, y - 0.4), (x + 0.6, y + 1.0)]), PEAK_CUT, sh=(0.4, 0.3), lw=0.5)
    else:
        shadow(d, 40, 96, 24, 8)
        for u in (0.22, 0.78):
            _post(lay, u, 0.5, 0, 26, PEAK_TIMBER, w=1.8, lw=0.9)
        _lying_drum(lay, 0.24, 0.76, 0.5, 22.0, 5.0, PEAK_TIMBER, end=(196, 160, 110))
        for i in range(7):
            u = 0.28 + i * 0.07
            a, b = iso(u, 0.5 - 0.11, 22.0 + 5.0), iso(u + 0.02, 0.5 + 0.11, 22.0 - 5.0)
            stroke(lay, [a, b], 0.7, PEAK_ROPE)
        hx, hy = iso(0.80, 0.5, 22.0)
        stroke(lay, [(hx, hy), (hx + 5, hy + 2)], 1.4, PEAK_IRON)
        stroke(lay, [(hx + 5, hy + 2), (hx + 5, hy + 8)], 1.6, PEAK_TIMBER)
        # a coil of rope by it
        for k in range(3):
            stroke(lay, arc_pts(24.0, 92.0 - k * 1.4, 6.0 - k * 0.8, 2.6 - k * 0.3, 0, 360, 16), 1.0, PEAK_ROPE)
    _done(d, lay, ink(shade(PEAK_TIMBER, 0.9)), 1.05)


# ---------------------------------------------------------------------------
# The tileset
# ---------------------------------------------------------------------------

def _footing(d, f, r):
    """What a landmark stands on (Tile.Footing: the MMO's wonders, design/mmo.md): nothing. The game lays the
    ground round it under it and draws the landmark's own art over its cells (generate_landmarks.py)."""


# (id, name, form, draw function). Ids are atlas columns and must match Tile.scala.
# (a block with no function of its own is one of the cliffs': CLIFF_TILES, cliff_art.py)

# ---------------------------------------------------------------------------
# The Reef (164-171; plans/mmo-bigger-world-zone-reef.md): the sea's floor at the lowest tide there ever was, in full
# daylight. The dry seabed, a pearl sand with the water's ripples set in it (a layer of its own over the sand's); its pink
# grit of broken coral and its stranded weed (two details of the seabed, its colour to its edge); the drowned city's
# mosaics (a paving, with a layer of its own); branching coral standing as trees; tall kelp that sways; the wreck field's
# wrecks; and the lamps of great shells that light its ways (lit). What reads from a screen away is the pearl ground, the
# turquoise of the mosaics, the coral's pink and the kelp's brown-green. Every colour here is REEF_* (a name is the
# module's: `CORAL`, `SAND` and `SHELL` are other tiles' already).
# ---------------------------------------------------------------------------

REEF_SEABED = (220, 214, 196)    # Tile.Seabed.color, its layer's in GroundEdges
REEF_GRIT = (232, 166, 158)      # broken coral's grit lying on the seabed
REEF_PINK = (238, 116, 120)      # Tile.CoralTree.color: coral pink
REEF_ORANGE = (250, 146, 86)
REEF_VIOLET = (170, 118, 214)
REEF_PEARL = (238, 232, 220)     # pearl, and the mosaics' pale tesserae
REEF_WEED = (118, 108, 46)       # Tile.Kelp.color: the kelp's golden brown-green
REEF_WEED_GOLD = (176, 146, 62)  # ...its bladders and its young blades
REEF_TURQ = (92, 176, 180)       # Tile.Mosaic.color: the mosaics' turquoise
REEF_JOINT = (66, 92, 96)        # ...the joints between the tesserae
REEF_TIMBER = (108, 82, 60)      # Tile.Wreck.color: old timbers gone grey-brown
REEF_BARNACLE = (226, 222, 206)
REEF_IRON = (82, 78, 80)         # an anchor's and a cannon's iron gone dull
REEF_DRIFT = (182, 166, 140)     # driftwood
REEF_MARBLE = (222, 218, 224)
REEF_GLOW = (252, 206, 170)      # Tile.ShellLamp.color: its light
REEF_GLOW_HOT = (255, 244, 222)


def _reef_barnacles(d, x, y, n, k, r, col=REEF_BARNACLE):
    """A crust of barnacles about (x, y): little cones, each a pale ring with a dark mouth, lit on its left."""
    for i in range(n):
        px, py = x + r.uniform(-3.0, 3.0) * k, y + r.uniform(-1.6, 1.6) * k
        s = r.uniform(0.75, 1.1) * k
        Ell(px, py, 1.25 * s, 1.0 * s).draw(d, fill=shade(col, 0.7))
        Ell(px - 0.2 * s, py - 0.2 * s, 1.0 * s, 0.8 * s).draw(d, fill=col)
        Ell(px + 0.1 * s, py, 0.45 * s, 0.35 * s).draw(d, fill=shade(col, 2.4))


def _seabed(d, f, r):
    """The Reef's floor: the sea's bed dried pale in the sun, a pearl sand to its edge, a lay of it dried paler and one a
    shade deeper where it is still damp, the water's ripple marks set in it (a lit crest, a shaded lee), and in one of the
    four a small pale shell, in another a pebble. Cooler and paler than the beach's sand, as quiet."""
    ground_fill(d, REEF_SEABED)
    _lays(d, r, REEF_SEABED, 1, 1, lit_k=0.45, deep_k=0.3)
    taken = []
    for (x, y) in spots(r, 2, 9.0, 2.2, 2.0, gap=11.0, lim=0.84, taken=taken):
        _wind_ripple(d, x, y, r.uniform(14.0, 17.0), REEF_SEABED, r.uniform(0.9, 1.1), crest_k=0.7, lee_k=0.3)
    if f == 1:
        for (x, y) in spots(r, 1, 3.8, 3.0, 2.4, gap=10.0, lim=0.8, taken=taken):
            tilt = r.uniform(-25, 25)
            _scallop(d, x + 0.5, y + 0.7, mix(REEF_SEABED, shade(REEF_SEABED, 1.0), 0.5), 0.85, tilt)
            _scallop(d, x, y, mix(REEF_PEARL, (246, 210, 200), 0.4), 0.85, tilt)
    elif f == 3:
        _pebbles(d, r, 1, taken, ((202, 198, 188),))


def _coral_bit(d, x, y, col, k, rot):
    """A broken twig of branching coral lying on the sand: a knobbly piece and a stub off it, its shadow under it, lit
    along its top, uninked."""
    pts = xform([(-3.0, 0.4), (-0.6, -0.2), (1.6, 0.3), (3.4, -0.4)], x, y, rot, k)
    stub = xform([(-0.6, -0.2), (0.4, -1.9)], x, y, rot, k)
    stroke(d, [(px + 0.5 * k, py + 0.8 * k) for (px, py) in pts], 1.7 * k, mix(REEF_SEABED, shade(REEF_SEABED, 1.0), 0.6))
    stroke(d, pts, 1.6 * k, col)
    stroke(d, stub, 1.3 * k, col)
    for (px, py) in (pts[0], pts[-1], stub[-1]):
        Ell(px, py, 0.95 * k, 0.8 * k).draw(d, fill=col)
    stroke(d, [(px - 0.2 * k, py - 0.5 * k) for (px, py) in pts[1:3]], 0.6 * k, lit(col, 0.6))


def _coral_sand(d, f, r):
    """The coral forest's floor: the seabed's own colour to its edge (a detail of the seabed), under drifts of pink grit
    from the coral, each a lay of the grit's pink with broken twigs of coral lying on it, and on one variant a small shell.
    Pink from a screen away, nothing bright on any one cell."""
    ground_fill(d, REEF_SEABED)
    _lays(d, r, REEF_SEABED, 0, 1, deep_k=0.25)
    taken = []
    tones = (REEF_GRIT, mix(REEF_GRIT, REEF_ORANGE, 0.35), mix(REEF_GRIT, REEF_PEARL, 0.4))
    for (x, y) in spots(r, (2, 2, 3, 2)[f], 9.0, 3.6, 3.6, gap=15.0, lim=0.76, taken=taken):
        _lay(d, x, y, 9.5 * r.uniform(0.85, 1.0), 3.8, mix(REEF_SEABED, REEF_GRIT, 0.42), r, lobes=3)
        for j in range(2):
            _coral_bit(d, x + r.uniform(-4.0, 4.0), y + r.uniform(-1.2, 1.2), tones[(j + f) % 3], r.uniform(0.85, 1.05),
                       r.uniform(-30, 30))
    if f == 2:
        for (x, y) in spots(r, 1, 3.8, 3.0, 2.4, gap=10.0, lim=0.8, taken=taken):
            _sea_star(d, x + 0.6, y + 0.8, mix(REEF_SEABED, shade(REEF_SEABED, 1.0), 0.5), 0.95, r.uniform(0, 72))
            _sea_star(d, x, y, mix(REEF_ORANGE, REEF_GRIT, 0.3), 0.95, r.uniform(0, 72))


def _weed_strand(d, x, y, ln, k, r, flip=1.0):
    """A strand of weed stranded on the sand: a ribbon of the kelp's brown-green lying in a wave, its shadow under it, a
    lit edge along it and a bladder or two on it."""
    n = 8
    ph = r.uniform(0, math.pi * 2)
    pts = [(x + flip * (i / float(n) - 0.5) * ln, y + 1.3 * k * math.sin(ph + i * 0.9) - (i / float(n) - 0.5) * 2.0 * k)
           for i in range(n + 1)]
    wid = [(1.1 + 0.9 * math.sin(math.pi * i / float(n))) * k for i in range(n + 1)]
    Limb([(px + 0.6 * k, py + 0.9 * k) for (px, py) in pts], wid, cap=True).draw(d, fill=mix(REEF_SEABED, shade(REEF_SEABED, 1.0), 0.55))
    Limb(pts, wid, cap=True).draw(d, fill=REEF_WEED)
    stroke(d, [(px - 0.2 * k, py - 0.6 * k) for (px, py) in pts[1:-1]], 0.55 * k, lit(REEF_WEED, 0.55))
    for i in (2, 6):
        px, py = pts[i]
        Ell(px, py - 0.3 * k, 1.2 * k, 1.0 * k).draw(d, fill=REEF_WEED_GOLD)
        Ell(px - 0.4 * k, py - 0.6 * k, 0.45 * k, 0.35 * k).draw(d, fill=lit(REEF_WEED_GOLD, 0.7))


def _wrack(d, f, r):
    """The kelp woods' floor and the strand along every shore: the seabed's own colour to its edge (a detail of the
    seabed), a lay of it still damp, and weed the tide stranded lying on it in heaps of two or three ribbons, bladders
    on them; on one variant a pale pebble. Brown-green from a screen away, as quiet as the seabed under it."""
    ground_fill(d, REEF_SEABED)
    _lays(d, r, REEF_SEABED, 0, 1, deep_k=0.34)
    taken = []
    for (x, y) in spots(r, (2, 2, 2, 3)[f], 9.5, 3.4, 3.4, gap=15.0, lim=0.76, taken=taken):
        _lay(d, x, y, 9.0 * r.uniform(0.85, 1.0), 3.4, mix(REEF_SEABED, shade(REEF_SEABED, 1.0), 0.3), r, lobes=2)
        for j in range(2 if f % 2 else 3):
            _weed_strand(d, x + r.uniform(-2.0, 2.0), y + r.uniform(-1.2, 1.2) + j * 0.6, r.uniform(11.0, 15.0),
                         r.uniform(0.85, 1.05), r, (1.0, -1.0)[j % 2])
    if f == 1:
        _pebbles(d, r, 1, taken, ((206, 202, 192),))


MOSAIC_N = 8


def _mosaic(d, f, r):
    """The drowned city's paving: a mosaic of tesserae eight to a side of the cell along the world's axes, in a pattern
    that comes round with the cell (a band of pearl along two of its sides, so a floor of it is panels bordered in pearl,
    a ring of coral pink in each panel round a pearl heart, the rest the sea's turquoise), each tessera its own tone by
    where it lies, lit along its far edges, the joints a dark teal; one variant with a crust of barnacles on it, one
    with a tessera cracked across, one with a drift of sand over a corner. A paving: GroundEdges gives it a layer."""
    ground_fill(d, REEF_JOINT)
    tones = {"pearl": REEF_PEARL, "pink": mix(REEF_PINK, REEF_PEARL, 0.18), "turq": REEF_TURQ}
    gap = 0.011
    for j in range(MOSAIC_N):
        for i in range(MOSAIC_N):
            ring = abs(i - 3.5) + abs(j - 3.5)
            kind = "pearl" if (i == 0 or j == 0) else "pink" if 2.0 <= ring <= 3.0 else "pearl" if ring < 2.0 else "turq"
            col = tones[kind]
            # each tessera its own tone by where it lies, the same in every variant
            v = ((i * 7 + j * 13) % 5 - 2) * 0.035
            col = mix(col, lit(col, 1.0) if v > 0 else shade(col, 1.0), abs(v))
            u0, u1 = i / float(MOSAIC_N) + gap, (i + 1) / float(MOSAIC_N) - gap
            v0, v1 = j / float(MOSAIC_N) + gap, (j + 1) / float(MOSAIC_N) - gap
            quad = [iso(u0, v0), iso(u1, v0), iso(u1, v1), iso(u0, v1)]
            Poly(quad).draw(d, fill=col)
            stroke(d, [iso(u0, v1), iso(u0, v0), iso(u1, v0)], 0.45, lit(col, 0.45))
    if f == 1:
        x, y = iso(0.62, 0.30)
        _reef_barnacles(d, x, y, 6, 1.0, r)
    elif f == 2:
        x, y = iso(0.30, 0.62)
        _crackline(d, r, x, y, 8.0, shade(REEF_TURQ, 0.9), lit(REEF_TURQ, 0.3), 0.7)
    elif f == 3:
        x, y = iso(0.72, 0.72)
        _lay(d, x, y, 8.0, 3.2, REEF_SEABED, r, lobes=3)
        _wind_ripple(d, x, y, 10.0, REEF_SEABED, 0.9, crest_k=0.6, lee_k=0.3)


def _reef_branches(parts, tips, x, y, a, ln, w, depth, rr, spread=0.42):
    """A branch of coral from (x, y) at angle `a`, `ln` long and `w` thick, forking `depth` more times: its pieces
    (Limbs) into `parts`, its ends into `tips`."""
    ex, ey = x + math.cos(a) * ln, y + math.sin(a) * ln
    mx, my = (x + ex) / 2.0 + rr.uniform(-1.0, 1.0), (y + ey) / 2.0 + rr.uniform(-0.6, 0.6)
    parts.append(Limb([(x, y), (mx, my), (ex, ey)], [w, w * 0.9, w * 0.8]))
    if depth == 0:
        tips.append((ex, ey, w * 0.8))
        return
    for da in (-spread, spread * 0.9):
        _reef_branches(parts, tips, ex, ey, a + da + rr.uniform(-0.14, 0.14), ln * 0.74, w * 0.8, depth - 1, rr, spread)


def _coral_tree(d, f, r):
    """Branching coral standing as a tree, the coral forest's: a great staghorn of knobbly branches in coral pink, its
    tips paler; a sea fan as tall as a character on its stalk, orange, a mesh of veins across it; a table coral, a broad
    plate on a stout stalk and a smaller one under it, violet; and a tree of pearl-white coral, its tips pink. Each lit
    along its left and in shade along its right, polyps dotted over it, inked round as every tree is."""
    lay = d.sub()
    rr = random.Random(1640 + f)
    if f == 0:
        col = REEF_PINK
        shadow(d, 40, 95, 18, 7)
        parts, tips = [], []
        parts.append(Limb([(36, 96), (38, 84), (40, 72)], [5.6, 4.8, 4.2]))
        parts.append(Limb([(44, 96), (42, 86), (40, 72)], [4.2, 3.6, 4.0]))
        _reef_branches(parts, tips, 40, 72, -math.pi / 2 - 0.5, 15.0, 3.8, 2, rr, 0.5)
        _reef_branches(parts, tips, 40, 72, -math.pi / 2 + 0.45, 16.0, 3.8, 2, rr, 0.5)
        _reef_branches(parts, tips, 40, 74, -math.pi / 2, 14.0, 3.4, 1, rr, 0.45)
        parts += [Ell(x, y, w * 1.15, w * 1.1) for (x, y, w) in tips]
        blob(lay, parts, col, sh=(1.8, 1.0), line=False)
        for (x, y, w) in tips:
            Ell(x - 0.6, y - 0.7, w * 0.7, w * 0.6).draw(lay, fill=mix(col, REEF_PEARL, 0.55))
        for (x, y, w) in tips:
            Ell(x + 0.9, y + 2.4, 0.6, 0.5).draw(lay, fill=shade(col, 1.2))
    elif f == 1:
        col = REEF_ORANGE
        shadow(d, 40, 95, 15, 6)
        cel(lay, Limb([(40, 96), (40.5, 86), (40, 78)], [3.4, 3.0, 2.6]), shade(col, 0.4), sh=(1.0, 0.0), line=False)
        fan = Poly([(40, 80)] + arc_pts(40, 58, 25, 34, 196, 344, 18) + [(40, 80)])
        cel(lay, fan, col, sh=(2.6, 1.6), hi=(1.2, 1.2), hi_tone=lit(col, 0.45), line=False)

        def mesh(L):
            for a in (200, 220, 240, 260, 280, 300, 320, 340):
                ar = math.radians(a)
                stroke(L, [(40, 79), (40 + math.cos(ar) * 26, 58 + math.sin(ar) * 35)], 0.8, shade(col, 1.0))
            for kk in (0.35, 0.55, 0.75, 0.92):
                stroke(L, arc_pts(40, 62, 25 * kk, 34 * kk, 200, 340, 14), 0.6, shade(col, 0.8))
            stroke(L, arc_pts(40, 58, 24, 33, 214, 252, 8), 0.9, lit(col, 0.7))
        clipped(lay, fan, mesh)
    elif f == 2:
        col = REEF_VIOLET
        shadow(d, 40, 95, 21, 7)
        # its foot, a knot of branches spreading up under the plates
        for (x0, x1, y1, w) in ((40, 40, 50, 4.6), (38, 28, 66, 3.2), (42, 54, 72, 3.0), (39, 46, 58, 2.6)):
            cel(lay, Limb([(x0, 96), ((x0 + x1) / 2.0, (96 + y1) / 2.0 + 3), (x1, y1)], [w, w * 0.85, w * 0.7]), shade(col, 0.45),
                sh=(w * 0.3, 0.0), line=False)
        # the plates in tiers, flat and broad, their rims ragged and pale, their undersides in shade, pores in rows on them
        for (cx, cy, rx, ry) in ((55, 72, 13, 4.6), (28, 65, 14, 5.0), (41, 50, 25, 8.6)):
            plate = _scalloped(cx, cy, rx, ry, n=17, depth=0.12)
            _scalloped(cx + 0.5, cy + 2.4, rx * 0.98, ry * 0.96, n=17, depth=0.12).draw(lay, fill=shade(col, 1.0))
            cel(lay, plate, col, sh=(rx * 0.1, ry * 0.16), hi=(1.0, 0.8), hi_tone=lit(col, 0.45), line=False)
            for ring_k in (0.35, 0.62, 0.86):
                n = int(rx * ring_k * 1.1) + 4
                for i in range(n):
                    a = 2 * math.pi * (i + 0.5 * ring_k) / n
                    Ell(cx + math.cos(a) * rx * ring_k, cy + math.sin(a) * ry * ring_k, 0.55, 0.4).draw(lay, fill=shade(col, 0.7))
            stroke(lay, arc_pts(cx, cy, rx * 0.97, ry * 0.94, 190, 290, 10), 0.9, mix(col, REEF_PEARL, 0.6))
    else:
        col = REEF_PEARL
        tip_col = mix(REEF_PINK, REEF_PEARL, 0.3)
        shadow(d, 40, 95, 17, 6)
        parts, tips = [], []
        parts.append(Limb([(39, 96), (40, 84), (39, 74)], [4.4, 3.8, 3.4]))
        _reef_branches(parts, tips, 39, 74, -math.pi / 2 - 0.62, 13.0, 3.0, 2, rr, 0.55)
        _reef_branches(parts, tips, 39, 74, -math.pi / 2 + 0.5, 15.0, 3.2, 2, rr, 0.5)
        _reef_branches(parts, tips, 40, 84, -math.pi / 2 + 1.0, 10.0, 2.6, 1, rr, 0.5)
        parts += [Ell(x, y, w * 1.05, w * 1.0) for (x, y, w) in tips]
        blob(lay, parts, col, sh=(1.6, 1.0), tone=mix(col, (176, 160, 196), 0.55), line=False)
        for (x, y, w) in tips:
            Ell(x, y, w * 1.0, w * 0.95).draw(lay, fill=tip_col)
            Ell(x - 0.5, y - 0.5, w * 0.45, w * 0.4).draw(lay, fill=lit(tip_col, 0.6))
    _ring(lay, ink(shade(col, 0.5)), 1.1)
    d.merge(lay)


def _kelp_blade(lay, x, y, side, ln, w, col, droop=0.45):
    """A blade of kelp off its stalk at (x, y): a long ribbon out to `side` and rising, then drooping at its tip as wet
    weed does, its edges ruffled, `w` across at its widest; lit along its upper edge, in shade along its lower, a midrib
    down it."""
    n = 14
    cl = [(x + side * ln * t, y - ln * 0.42 * t + ln * droop * t * t) for t in (i / float(n) for i in range(n + 1))]
    upper, lower = [], []
    for i in range(n + 1):
        t = i / float(n)
        hw = w * 0.5 * (math.sin(math.pi * min(1.0, t * 1.1)) ** 0.7) + 0.25
        ruffle = 0.7 * math.sin(t * 17.0 + x) * (0.3 + t)
        if i < n:
            dx, dy = cl[i + 1][0] - cl[i][0], cl[i + 1][1] - cl[i][1]
        nl = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / nl, dx / nl
        if side * nx > 0:
            nx, ny = -nx, -ny
        upper.append((cl[i][0] - nx * (hw + ruffle), cl[i][1] - ny * (hw + ruffle)))
        lower.append((cl[i][0] + nx * (hw - ruffle * 0.5), cl[i][1] + ny * (hw - ruffle * 0.5)))
    blade = Poly(upper + lower[::-1])
    cel(lay, blade, col, sh=(0.0, 1.4), hi=(0.0, -0.9), hi_tone=lit(col, 0.5), line=False)
    stroke(lay, cl[1:-2], 0.55, shade(col, 0.8))


def _kelp_stem(lay, x, foot, h, lean, w, col, rr, blades=5, wide=1.0):
    """A stalk of kelp rising from its holdfast at (x, foot) `h` tall, leaning `lean` at its top, blades off it to
    either side by turns from a third of the way up (long lenses curving up and out, each lit along its upper edge and
    a vein down it), a gas bladder at the root of each, and a frond at its top. Its pieces drawn into `lay`."""
    def at(t):
        return (x + lean * t * t + 1.2 * math.sin(t * 5.0 + x), foot - h * t)
    pts = [at(i / 6.0) for i in range(7)]
    cel(lay, Limb(pts, [w, w * 0.92, w * 0.84, w * 0.76, w * 0.7, w * 0.64, w * 0.55]), shade(col, 0.25), sh=(w * 0.35, 0.0),
        line=False)
    for k in range(blades):
        t = 0.28 + 0.62 * k / max(1, blades - 1)
        bx, by = at(t)
        side = 1.0 if k % 2 == 0 else -1.0
        bcol = mix(col, REEF_WEED_GOLD, 0.15 * (k % 3))
        _kelp_blade(lay, bx, by, side, (22.0 + rr.uniform(-3.0, 3.0)) * wide, (5.4 + rr.uniform(-0.5, 0.5)) * wide, bcol,
                    0.62 + rr.uniform(-0.08, 0.1))
        Ell(bx + side * 1.0, by + 0.6, 2.0, 1.8).draw(lay, fill=REEF_WEED_GOLD)
        Ell(bx + side * 1.0 - 0.6, by + 0.1, 0.8, 0.65).draw(lay, fill=lit(REEF_WEED_GOLD, 0.7))
    tx, ty = at(1.0)
    _kelp_blade(lay, tx, ty + 2.0, 1.0 if lean >= 0 else -1.0, 18.0 * wide, 5.0 * wide, col, 0.85)


def _kelp(d, f, r):
    """Tall kelp standing as the sea left it, the kelp woods': three stalks from one holdfast, their blades of brown-green
    off them by turns and gold bladders at their roots; two clumps, a tall and a short; one tall stalk bending over with
    broad blades; and a short bushy clump of many blades. The wind sways it as it does a tree (render `Wind`)."""
    lay = d.sub()
    rr = random.Random(1690 + f)
    col = REEF_WEED
    if f == 0:
        shadow(d, 40, 95, 17, 6)
        _kelp_stem(lay, 34, 96, 58, -5.0, 3.4, col, rr, 3)
        _kelp_stem(lay, 46, 96, 50, 6.0, 3.2, mix(col, REEF_WEED_GOLD, 0.15), rr, 2)
        _kelp_stem(lay, 40, 97, 68, 1.0, 3.8, col, rr, 4)
    elif f == 1:
        shadow(d, 40, 95, 20, 6)
        _kelp_stem(lay, 31, 96, 60, -3.0, 4.0, col, rr, 4)
        _kelp_stem(lay, 51, 97, 38, 3.0, 3.4, mix(col, REEF_WEED_GOLD, 0.2), rr, 2, 0.85)
    elif f == 2:
        shadow(d, 40, 95, 17, 6)
        _kelp_stem(lay, 36, 96, 62, 12.0, 4.4, col, rr, 5, 1.15)
    else:
        shadow(d, 40, 95, 19, 7)
        for (x, h, lean) in ((32, 34, -5.0), (41, 42, 0.0), (49, 32, 5.0)):
            _kelp_stem(lay, x, 96, h, lean, 3.6, mix(col, REEF_WEED_GOLD, 0.12 * (x % 3)), rr, 3, 0.9)
    Ell(40, 95.5, 6.5, 2.2).draw(lay, fill=shade(col, 0.6))
    _ring(lay, ink(shade(col, 0.6)), 1.1)
    d.merge(lay)


def _wreck(d, f, r):
    """The wreck field's, its timbers gone grey-brown, barnacles on them and weed hanging off them: a hull's ribs standing
    out of the sand along its keel; a broken bow lying tilted on its side, its figurehead still on it; an anchor driven
    into the sand by a cannon lying on its side; and a sea chest burst open and empty, its lid off, between two barrels
    (scenery: nothing in it, and nothing like the MMO's chest of gold)."""
    lay = d.sub()
    rr = random.Random(1700 + f)
    wood, wood_lit = REEF_TIMBER, mix(REEF_TIMBER, (200, 176, 140), 0.45)
    if f == 0:
        shadow(d, 40, 96, 28, 9)
        # the keel lying along world x, half buried
        _lying_drum(lay, 0.10, 0.92, 0.5, 2.0, 2.4, wood, end=wood_lit)
        # the ribs, arches standing up across it, narrower toward the ends
        for k in range(6):
            u = 0.18 + 0.12 * k
            span = 0.38 * math.sin(math.pi * (u - 0.08) / 0.86)
            h = 42.0 * math.sin(math.pi * (u - 0.06) / 0.88)
            arch = [iso(u, 0.5 + span * math.cos(t), 2.0 + h * math.sin(t)) for t in (math.pi * i / 10.0 for i in range(11))]
            if k == 3:
                arch = arch[:6]                                     # one broken off short
            Limb(arch, [3.4, 3.1, 2.8, 2.6, 2.5, 2.5, 2.5, 2.6, 2.8, 3.1, 3.4][:len(arch)], cap=True).draw(lay, fill=wood)
            stroke(lay, [(x - 0.7, y - 0.4) for (x, y) in arch[1:-1]], 0.7, wood_lit)
            bx, by = arch[len(arch) // 2]
            _reef_barnacles(lay, bx, by + 1.0, 3, 0.8, rr)
        # weed hanging off a rib
        x, y = iso(0.42, 0.5 + 0.28, 22.0)
        stroke(lay, [(x, y), (x + 1.0, y + 6.0), (x - 0.5, y + 11.0)], 1.6, REEF_WEED)
    elif f == 1:
        shadow(d, 40, 96, 26, 9)
        # the bow: a hull's side as a curved wedge of planks, tilted, its stem rising to a point, a bowsprit and a figurehead
        side = Poly([(14, 94), (20, 74), (34, 60), (52, 50), (58, 54), (62, 70), (60, 92), (40, 97)])
        cel(lay, side, wood, sh=(3.0, 1.6), hi=(1.2, 1.0), hi_tone=wood_lit, line=False)

        def planks(L):
            for k in range(7):
                y0 = 58 + k * 6.0
                stroke(L, [(10, y0 + 18), (30, y0 + 4), (60, y0 - 6)], 0.7, shade(wood, 0.9))
            for (x, y) in ((24, 84), (44, 70), (52, 82), (30, 72)):
                _nail(L, x, y, 0.8)
        clipped(lay, side, planks)
        # the deck's broken edge along its top, dark inside
        Poly([(20, 74), (34, 60), (52, 50), (50, 56), (34, 66), (22, 78)]).draw(lay, fill=shade(wood, 1.6))
        # the bowsprit and the figurehead under it: a mermaid's carved head and shoulders, the paint gone
        stroke(lay, [(56, 52), (70, 38)], 2.6, wood)
        stroke(lay, [(56, 51), (69, 37.5)], 0.8, wood_lit)
        cel(lay, Ell(62, 56, 3.6, 4.4), mix(wood, (210, 190, 150), 0.5), sh=(1.0, 0.6), line=False)
        cel(lay, Ell(63, 50.5, 2.6, 2.8), mix(wood, (220, 200, 160), 0.55), sh=(0.8, 0.5), line=False)
        stroke(lay, [(61.5, 48.5), (60, 53), (61, 58)], 1.2, mix(wood, (90, 120, 70), 0.5))
        _reef_barnacles(lay, 30, 88, 6, 1.0, rr)
        _reef_barnacles(lay, 50, 76, 4, 0.9, rr)
        stroke(lay, [(36, 61), (37, 68), (35.5, 74)], 1.5, REEF_WEED)
    elif f == 2:
        shadow(d, 40, 96, 26, 8)
        # the cannon lying on its side, its muzzle toward us, a ball by it
        _lying_drum(lay, 0.36, 0.86, 0.62, 4.0, 4.6, REEF_IRON, end=shade(REEF_IRON, 0.4))
        x, y = iso(0.86, 0.62, 4.0)
        Ell(x, y, 2.4, 2.6).draw(lay, fill=(30, 28, 32))
        cel(lay, Ell(56, 93, 3.0, 2.8), REEF_IRON, sh=(0.9, 0.9), line=False)
        _reef_barnacles(lay, 46, 82, 4, 0.9, rr)
        # the anchor, driven into the sand: its shank, its stock across its top, its ring, its arms and flukes
        stroke(lay, [(30, 97), (30, 48)], 4.6, REEF_IRON)
        stroke(lay, [(28.9, 95), (28.9, 50)], 1.2, lit(REEF_IRON, 0.6))
        stroke(lay, [(17, 55), (43, 52)], 4.0, wood)
        stroke(lay, [(17, 54), (43, 51)], 1.1, wood_lit)
        Ell(30, 43, 4.6, 5.0).draw(lay, fill=None, outline=REEF_IRON, width=2.6)
        stroke(lay, arc_pts(30, 84, 13, 10, 12, 168, 16), 4.0, REEF_IRON)
        for (fx, flip) in ((17.5, 1.0), (42.5, -1.0)):
            cel(lay, Poly([(fx - flip * 1.5, 90), (fx + flip * 4.0, 79), (fx + flip * 5.5, 90)]), REEF_IRON, sh=(0.8, 0.0),
                line=False)
        # its chain from the ring trailing off over the sand, link touching link
        chain = [(33 + k * 2.6, 46 + k * 5.6 + 0.8 * k * k * 0.1) for k in range(9)]
        stroke(lay, chain, 1.8, shade(REEF_IRON, 0.4))
        for (cx, cy) in chain[::2]:
            Ell(cx, cy, 1.5, 1.2).draw(lay, fill=REEF_IRON)
        _reef_barnacles(lay, 30, 74, 4, 0.8, rr)
    else:
        shadow(d, 40, 96, 28, 9)
        # two barrels behind, one on its side
        _vcyl(lay, 58, 82, 7.0, 15.0, wood, top=mix(wood, wood_lit, 0.6))
        for y in (71.0, 78.0):
            stroke(lay, arc_pts(58, y, 7.1, 2.9, 0, 180, 12), 1.1, REEF_IRON)
        _lying_drum(lay, 0.06, 0.36, 0.16, 6.0, 6.0, wood, end=wood_lit)
        # the chest, burst open: its body corner on, iron at its corners, dark and empty inside
        Tp, L, R = _vbox(lay, 0.30, 0.70, 0.36, 0.66, 0, 15, wood, top=(36, 26, 22), tones=(0.1, 1.4))
        inner = [Tp(0.12, 0.14), Tp(0.88, 0.14), Tp(0.88, 0.86), Tp(0.12, 0.86)]
        Poly(inner).draw(lay, fill=(54, 40, 32))
        for s in (0.06, 0.94):
            stroke(lay, [L(s, 0.0), L(s, 1.0)], 1.2, REEF_IRON)
        stroke(lay, [R(0.5, 0.0), R(0.5, 1.0)], 1.2, REEF_IRON)
        # its lid off, lying askew against its front
        _tbox(lay, 0.62, 0.96, 0.70, 0.98, 0.0, 6.0, 3.0, wood)
        _reef_barnacles(lay, *L(0.4, 0.6), 4, 0.9, rr)
        x, y = L(0.8, 0.1)
        stroke(lay, [(x, y), (x + 1.0, y + 5.0), (x - 0.5, y + 9.0)], 1.5, REEF_WEED)
    _done(d, lay, ink(shade(REEF_TIMBER, 0.8)), 1.05)


def _shell_lamp(d, f, r):
    """The Reef's lamp, the light of its ways, which lights the ground round it a pearly pink in the game: a great spiral
    shell on a post of driftwood, lit from inside, its mouth glowing; a cluster of anemones glowing on a rock; a ship's
    lantern hung from a mast's stump; and a pearl in an open shell on a plinth of the drowned city's marble, glowing.
    What glows is drawn after the ring, with its warmth on what is beside it."""
    lay = d.sub()
    glow = None
    if f == 0:
        shadow(d, 40, 96, 12, 5)
        _vcyl(lay, 40, 95, 3.8, 24.0, REEF_DRIFT, top=lit(REEF_DRIFT, 0.5))
        _grain(lay, (39, 92), (39.5, 74), shade(REEF_DRIFT, 0.8))
        # the shell: a great conch of whorls, its spire up and to the right, knobs round its shoulder, its mouth down the
        # left, lit from inside
        shell_col = mix(REEF_PEARL, (246, 196, 176), 0.5)
        body = Poly([(22, 72), (24, 58), (32, 48), (44, 41), (58, 34), (62, 38), (58, 46), (56, 58), (48, 70), (36, 76),
                     (26, 77)])
        cel(lay, body, shell_col, sh=(2.6, 1.8), hi=(1.2, 1.0), hi_tone=lit(shell_col, 0.5), line=False)
        for (x0, y0, x1, y1) in ((30, 74, 44, 46), (38, 72, 50, 43), (46, 66, 56, 40), (52, 56, 60, 37)):
            stroke(lay, [(x0, y0), ((x0 + x1) / 2.0 + 3.0, (y0 + y1) / 2.0), (x1, y1)], 0.8, shade(shell_col, 0.9))
        for (x, y) in ((40, 46), (48, 43), (55, 39)):
            cel(lay, Ell(x, y, 2.2, 1.8), lit(shell_col, 0.3), sh=(0.6, 0.5), line=False)
        Ell(29, 64, 7.0, 9.0).draw(lay, fill=(176, 96, 88))
        glow = (29.0, 64.0, 6.0, 8.0)
    elif f == 1:
        shadow(d, 40, 96, 16, 6)
        _facet_rock(lay, 40, 96, 17, 18, (150, 146, 150), 1711, lw=1.0, crack=False)
        tips = []
        for (x, y, h) in ((30, 80, 12), (40, 76, 16), (50, 81, 11), (35, 84, 8), (46, 85, 9)):
            cel(lay, Limb([(x, y), (x + 0.5, y - h)], [2.8, 3.4], cap=False), mix(REEF_PINK, REEF_VIOLET, 0.4), sh=(1.0, 0.0),
                line=False)
            for a in (-0.9, -0.3, 0.3, 0.9):
                stroke(lay, [(x + 0.5, y - h), (x + 0.5 + math.sin(a) * 4.0, y - h - math.cos(a) * 3.0)], 1.0,
                       mix(REEF_PINK, REEF_GLOW, 0.4))
            tips.append((x + 0.5, y - h))
        glow = tips
    elif f == 2:
        shadow(d, 40, 96, 12, 5)
        # a mast's stump, a yard's stub across it, the lantern hung from the stub on a hook
        _vcyl(lay, 36, 95, 3.8, 50.0, REEF_TIMBER, top=lit(REEF_TIMBER, 0.4))
        stroke(lay, [(36, 50), (52, 46)], 2.6, REEF_TIMBER)
        stroke(lay, [(36, 49), (52, 45)], 0.8, lit(REEF_TIMBER, 0.5))
        stroke(lay, [(50, 46.5), (50, 54)], 0.8, REEF_IRON)
        _vbox(lay, 0.62, 0.78, 0.44, 0.60, 22.0, 34.0, REEF_IRON, top=shade(REEF_IRON, 0.3), tones=(0.1, 1.2))
        Poly([iso(0.64, 0.60, 24.0), iso(0.76, 0.60, 24.0), iso(0.76, 0.60, 32.0), iso(0.64, 0.60, 32.0)]).draw(
            lay, fill=(140, 96, 70))
        _reef_barnacles(lay, 36, 86, 5, 0.9, random.Random(1712))
        x, y = iso(0.70, 0.60, 28.0)
        glow = (x, y, 3.0, 4.0)
    else:
        shadow(d, 40, 96, 16, 6)
        Tp, L, R = _vbox(lay, 0.30, 0.70, 0.30, 0.70, 0, 9, REEF_MARBLE, tones=((200, 192, 210), (160, 150, 178)))
        _chip(lay, *L(0.2, 0.2), 0.8, REEF_MARBLE)
        _reef_barnacles(lay, *R(0.6, 0.7), 4, 0.9, random.Random(1713))
        # the shell open on it: its lower half a dish, its upper standing up behind
        x, y = Tp(0.5, 0.5)
        valve = mix(REEF_PINK, REEF_PEARL, 0.45)
        cel(lay, Poly(arc_pts(x, y - 8, 17, 18, 180, 360, 18)), valve, sh=(2.0, 1.2), line=False)
        for a in (195, 215, 235, 255, 275, 295, 315, 335):
            ar = math.radians(a)
            stroke(lay, [(x, y - 8), (x + math.cos(ar) * 16.5, y - 8 + math.sin(ar) * 17)], 0.8, shade(valve, 0.8))
        stroke(lay, arc_pts(x, y - 8, 16.5, 17.5, 200, 300, 10), 1.0, lit(valve, 0.6))
        cel(lay, Ell(x, y - 4, 16, 5.6), mix(valve, REEF_PEARL, 0.4), sh=(1.6, 1.0), line=False)
        glow = (x, y - 9.0, 5.6, 5.6)
    _done(d, lay, ink(shade(REEF_DRIFT, 0.9)), 1.05)
    if f == 1:
        for (x, y) in glow:
            _warmth(d, x, y, 7, REEF_GLOW, 0.5, 0.8)
            Ell(x, y, 2.4, 2.0).draw(d, fill=REEF_GLOW)
            Ell(x - 0.4, y - 0.4, 1.1, 0.9).draw(d, fill=REEF_GLOW_HOT)
    else:
        x, y, rx, ry = glow
        _warmth(d, x, y, 14, REEF_GLOW, 0.7, 0.85)
        Ell(x, y, rx, ry).draw(d, fill=REEF_GLOW)
        Ell(x - rx * 0.2, y - ry * 0.2, rx * 0.55, ry * 0.55).draw(d, fill=REEF_GLOW_HOT)


TILES = [
    (0, "grass", GROUND, _grass_tile),
    (1, "water", POOL, _water),
    (2, "sand", GROUND, _sand),
    (3, "stone", GROUND, _stone),
    (4, "wall", BLOCK, None),
    (5, "tree", PROP, _tree),
    (6, "path", GROUND, _path),
    (7, "deep_water", POOL, _deep_water),
    (8, "snow", GROUND, _snow),
    (9, "ice", GROUND, _ice),
    (10, "lava", POOL, _lava),
    (11, "mountain", BLOCK, None),
    (12, "fence", BLOCK, _fence),
    (13, "metal", GROUND, _metal),
    (14, "glass", GROUND, _glass),
    (15, "energy_field", BLOCK, _energy),
    (16, "circuit", GROUND, _circuit),
    (17, "void", POOL, _void),
    (18, "toxic", PROP, _toxic),
    (19, "plasma", PROP, _plasma),
    (20, "flowers", GROUND, _flowers),
    (21, "dirt", GROUND, _dirt),
    (22, "cobblestone", GROUND, _cobble),
    (23, "marsh", GROUND, _marsh),
    (24, "crystal", PROP, _crystal),
    (25, "coral", PROP, _coral),
    (26, "ruins", PROP, _ruins),
    (27, "moss", GROUND, _moss),
    (28, "obsidian", PROP, _obsidian),
    (29, "cliff", BLOCK, None),
    (30, "ash", GROUND, _ash),
    (31, "thorns", PROP, _thorns),
    (32, "basalt", BLOCK, None),
    (33, "gravel", GROUND, _gravel),
    (34, "bush", PROP, _bush),
    (35, "rock", PROP, _rock),
    (36, "mushroom", PROP, _mushroom),
    (37, "palm", PROP, _palm),
    (38, "pine", PROP, _pine),
    (39, "snowman", PROP, _snowman),
    (40, "planks", GROUND, _planks),
    (41, "ice_block", BLOCK, None),
    (42, "cinder", GROUND, _cinder),
    (43, "charred_tree", PROP, _charred_tree),
    (44, "magma_rock", PROP, _magma_rock),
    (45, "dead_grass", GROUND, _dead_grass),
    (46, "tombstone", PROP, _tombstone),
    (47, "dead_tree", PROP, _dead_tree),
    (48, "crypt", BLOCK, None),
    (49, "lantern", PROP, _lantern),
    (50, "dune", GROUND, _dune),
    (51, "cactus", PROP, _cactus),
    (52, "obelisk", PROP, _obelisk),
    (53, "mesa", BLOCK, None),
    (54, "bones", PROP, _bones),
    (55, "cypress", PROP, _cypress),
    (56, "gate_floor", GROUND, _gate_floor),
    (57, "gatehouse", BLOCK, _gatehouse),
    (58, "house", BLOCK, _house),
    (59, "roof", BLOCK, _roof),
    (60, "hall", BLOCK, _hall),
    (61, "slate_roof", BLOCK, _slate_roof),
    (62, "thatch", BLOCK, _thatch),
    (63, "castle", BLOCK, _castle),
    (64, "marble", BLOCK, _marble),
    (65, "stall", PROP, _stall),
    (66, "crates", PROP, _crates),
    (67, "statue", PROP, _statue),
    (68, "banner", PROP, _banner),
    (69, "lamp", PROP, _lamp),
    (70, "haystack", PROP, _haystack),
    (71, "tent", PROP, _tent),
    (72, "column", PROP, _column),
    (73, "well", PROP, _well),
    (74, "tall_grass", GROUND, _tall_grass),
    (75, "leaf_litter", GROUND, _leaf_litter),
    (76, "snow_drift", GROUND, _snow_drift),
    (77, "cracked_ice", GROUND, _cracked_ice),
    (78, "shells", GROUND, _shells),
    (79, "ripples", GROUND, _ripples),
    (80, "scoria", GROUND, _scoria),
    (81, "rubble", GROUND, _rubble),
    (82, "cracked_earth", GROUND, _cracked_earth),
    (83, "wheat", GROUND, _wheat),
    (84, "furrows", GROUND, _furrows),
    (85, "reeds", PROP, _reeds),
    (86, "stump", PROP, _stump),
    (87, "scarecrow", PROP, _scarecrow),
    (88, "signpost", PROP, _signpost),
    (89, "brazier", PROP, _brazier),
    (90, "pylon", PROP, _pylon),
    (91, "urn", PROP, _urn),
    (92, "campfire", PROP, _campfire),
    (93, "standing_stone", PROP, _standing_stone),
    (94, "threshold", GROUND, _threshold),
    (95, "floorboards", GROUND, _floorboards),
    (96, "rug", GROUND, _rug),
    (97, "tavern_sign", PROP, _tavern_sign),
    (98, "shop_sign", PROP, _shop_sign),
    (99, "bank_sign", PROP, _bank_sign),
    (100, "table", PROP, _table),
    (101, "barrel", PROP, _barrel_prop),
    (102, "counter", PROP, _counter),
    (103, "shelf", PROP, _shelf),
    (104, "hearth", PROP, _hearth),
    (105, "strongbox", PROP, _strongbox),
    (106, "autumn_grass", GROUND, _autumn_grass),
    (107, "red_leaves", GROUND, _red_leaves),
    (108, "heather", GROUND, _heather),
    (109, "maple", PROP, _maple),
    (110, "pumpkins", GROUND, _pumpkins),
    (111, "iron_fence", BLOCK, _iron_fence),
    (112, "cauldron", PROP, _cauldron),
    (113, "jungle_tree", PROP, _jungle_tree),
    (114, "mangrove", PROP, _mangrove),
    (115, "blackwater", POOL, _blackwater),
    (116, "giant_flower", PROP, _giant_flower),
    (117, "glowcap", PROP, _glowcap),
    (118, "cloud", POOL, _cloud),
    (119, "slate", GROUND, _slate),
    (120, "star_paving", GROUND, _star_paving),
    (121, "nest", PROP, _nest),
    (122, "lightning_rod", PROP, _lightning_rod),
    (123, "sakura", PROP, _sakura),
    (124, "petals", GROUND, _petals),
    (125, "bamboo", PROP, _bamboo),
    (126, "paddy", GROUND, _paddy),
    (127, "torii", PROP, _torii),
    (128, "stone_lantern", PROP, _stone_lantern),
    (129, "shoji", BLOCK, _shoji),
    (130, "red_planks", GROUND, _red_planks),
    (131, "asphalt", GROUND, _asphalt),
    (132, "tower", BLOCK, _tower),
    (133, "rooftop", BLOCK, _rooftop),
    (134, "neon_sign", PROP, _neon_sign),
    (135, "vending", PROP, _vending),
    (136, "server_rack", PROP, _server_rack),
    (137, "container", BLOCK, _container),
    (138, "coolant", POOL, _coolant),
    (139, "footing", PROP, _footing),
    (140, "gloam", GROUND, _gloam),
    (141, "glimmer", GROUND, _glimmer),
    (142, "aether", POOL, _aether),
    (143, "rune_stone", PROP, _rune_stone),
    (144, "bookshelf", PROP, _bookshelf),
    (145, "pages", GROUND, _pages),
    (146, "alembic", PROP, _alembic),
    (147, "telescope", PROP, _telescope),
    (148, "turf", GROUND, _turf),
    (149, "sawdust", GROUND, _sawdust),
    (150, "boards", GROUND, _fair_boards),
    (151, "booth", PROP, _booth),
    (152, "festoon", PROP, _festoon),
    (153, "wagon", PROP, _wagon),
    (154, "mirror", PROP, _mirror),
    (155, "ghost_car", PROP, _ghost_car),
    (156, "slag", GROUND, _slag),
    (157, "needles", GROUND, _needles),
    (158, "fir", PROP, _fir),
    (159, "hexstone", GROUND, _hexstone),
    (160, "forge", PROP, _forge),
    (161, "anvil", PROP, _anvil),
    (162, "scrap", PROP, _scrap),
    (163, "derrick", PROP, _derrick),
    (164, "seabed", GROUND, _seabed),
    (165, "coral_sand", GROUND, _coral_sand),
    (166, "wrack", GROUND, _wrack),
    (167, "mosaic", GROUND, _mosaic),
    (168, "coral_tree", PROP, _coral_tree),
    (169, "kelp", PROP, _kelp),
    (170, "wreck", PROP, _wreck),
    (171, "shell_lamp", PROP, _shell_lamp),
]

# The rock that stands in masses, and the two walls of built stone (Cliffs in common/model): the game
# draws a mass of one as one rounded solid, from the pieces after the tiles' own columns (cliff_art.py,
# which draws them, has how). A
# tile's own column is one cell of its rock alone and square, a block as any other, for whatever
# stands a cell's art in a cell (the map editor, the menus' map pictures). Each is its tile's id and
# its look in cliff_art.LOOKS; a mountain's higher ground is another look (its snow).
CLIFF_TILES = {4: 6, 11: 0, 29: 2, 32: 4, 41: 5, 48: 7, 53: 3}

# Height of each block's top above the ground, in atlas pixels (twice display pixels).
BLOCK_HEIGHTS = {12: 30, 15: 44, 57: 70,
                 58: 48, 59: 72, 60: 54, 61: 72, 62: 46, 63: 66, 64: 56,
                 111: 40, 129: 50, 132: 54, 133: 72, 137: 34}
BLOCK_HEIGHTS.update({tid: cliff_art.LOOKS[look].height for tid, look in CLIFF_TILES.items()})

# Blocks whose four frames are an animation (Tile.animates in Tile.scala)
ANIMATED_BLOCKS = {15}

# Blocks whose four frames are four variants of it, picked by position as a prop's are (a house's
# window, its door, a plain wall); every other block that doesn't animate draws one frame four times.
VARIED_BLOCKS = {58, 59, 60, 61, 62, 63, 64, 129, 132, 133, 137}

# Pools whose four frames are variants picked by position, as the ground's are, not an animation
# (Tile.animates in Tile.scala)
STILL_POOLS = {17, 115, 118}


# Props drawn bigger than they are authored, about their foot (PropDraw)
PROP_SCALE = {24: 1.25, 25: 1.3, 26: 1.2, 31: 1.25, 34: 1.3, 35: 1.45, 36: 1.1, 39: 1.2,
              43: 1.25, 44: 1.45, 46: 1.55, 47: 1.15, 49: 1.3, 51: 1.3, 52: 1.35, 54: 1.3, 55: 1.2,
              66: 1.15, 67: 1.3, 69: 1.1, 70: 1.15, 72: 1.15, 73: 1.15,
              85: 1.1, 86: 1.4, 87: 1.2, 88: 1.2, 89: 1.2, 91: 1.3, 92: 1.2, 93: 1.2,
              97: 1.1, 98: 1.1, 99: 1.1, 100: 1.15, 101: 1.1,
              112: 1.1, 113: 1.15, 116: 1.15, 117: 1.3, 128: 1.15, 134: 1.15, 135: 1.05, 136: 1.25,
              143: 1.1, 144: 1.1, 146: 1.15, 147: 1.1,
              151: 1.1, 152: 1.15, 153: 1.05, 154: 1.1, 155: 1.05,
              160: 1.1, 162: 1.05,
              168: 1.1, 170: 1.05, 171: 1.1}

# Props that run on into the next cell along world x, as a wall of blocks does (the counter, which
# spans its cell's whole length): the characters' ring round a prop is left off the end that meets
# the cell before it, where the next cell's counter is drawn over the last one's and the ring was a
# dark line across the counter at every cell. Each is (v0, v1, height) of the box that runs on.
TOUCHING_PROPS = {102: (COUNTER_V[0] - 0.02, COUNTER_V[1] + 0.04, COUNTER_H)}


def without_left_end(contoured, plain, tid):
    """The contoured cell with its ring taken off again where the prop meets the cell before it:
    the end at u = 0 of the box TOUCHING_PROPS names, a sliver of the cell before it deep."""
    v0, v1, h = TOUCHING_PROPS[tid]
    pts = [iso(u, v, z) for u in (-0.1, 0.0) for v in (v0 - 0.03, v1 + 0.05) for z in (-2.0, h + 2.0)]
    m = Image.new("L", contoured.size, 0)
    ImageDraw.Draw(m).polygon(_hull(pts), fill=255)
    return Image.composite(plain, contoured, m)


# Blocks whose two faces are resampled apart. Resampled as one picture, the column of a left face
# at the block's front corner takes a little of the right face's shade (and the right face's first
# column a little of the left's light), and along a wall, where only one face of each cell shows,
# that is a faint upright line at every cell: nothing on a wall of rough stone, a seam on a wall
# of dressed stone or plaster.
SPLIT_FACES = {58, 59, 60, 61, 62, 63, 64, 129, 132, 133}

_face_masks = {}


def faces_mask(h):
    """Where a block of height h shows its two faces: its silhouette less its top."""
    if h not in _face_masks:
        m = hard_mask(h).copy()
        px = m.load()
        for y in range(CELL_H):
            for x in range(CELL_W):
                if abs(x - CX) / HW + abs(y - (BASE_Y - h)) / HH <= 1.0:
                    px[x, y] = 0
        _face_masks[h] = m
    return _face_masks[h]


def split_faces(img):
    """The supersampled cell resampled down as two halves, left of the front corner and right of
    it, so neither face's edge takes any colour from the other."""
    half = CELL_W * SS // 2
    out = Image.new("RGBA", (CELL_W, CELL_H), CLEAR)
    for k in range(2):
        part = img.crop((k * half, 0, (k + 1) * half, CELL_H * SS)).resize((CELL_W // 2, CELL_H), Image.LANCZOS)
        out.paste(part, (k * CELL_W // 2, 0))
    return out


_cliff_cells = {}


def cliff_cell(tid):
    """A cell of rock alone, cut to a block's outline: the same in all four frames."""
    if tid not in _cliff_cells:
        cell = cliff_art.render_block(cliff_art.LOOKS[CLIFF_TILES[tid]])
        cell.putalpha(hard_mask(BLOCK_HEIGHTS[tid]))
        _cliff_cells[tid] = cell
    return _cliff_cells[tid]


def render_cell(tid, form, fn, frame):
    if tid in CLIFF_TILES:
        return cliff_cell(tid)
    img = Image.new("RGBA", (CELL_W * SS, CELL_H * SS), CLEAR)
    if form == PROP:
        d = PropDraw(ImageDraw.Draw(img), SS, img, PROP_SCALE.get(tid, 1.0))
    else:
        d = ScaledDraw(ImageDraw.Draw(img), SS, img)
    animated = (form == POOL and tid not in STILL_POOLS) or (form == BLOCK and tid in ANIMATED_BLOCKS)
    variant = frame if (form in (GROUND, PROP) or animated or tid in STILL_POOLS or tid in VARIED_BLOCKS) else 0
    rng = random.Random(tid * 7919 + (0 if animated else variant))
    fn(d, variant, rng)
    cell = img.resize((CELL_W, CELL_H), Image.LANCZOS)
    if form in (GROUND, POOL):
        cell.putalpha(hard_mask(0))
    elif form == BLOCK:
        if tid in SPLIT_FACES:
            cell.paste(split_faces(img), (0, 0), faces_mask(BLOCK_HEIGHTS[tid]))
        cell.putalpha(hard_mask(BLOCK_HEIGHTS[tid]))
    else:
        # the characters' own finish: a ring a shade darker than the edge it borders
        ringed = add_contour(cell)
        cell = without_left_end(ringed, cell, tid) if tid in TOUCHING_PROPS else ringed
    return cell


def build_atlas():
    """The tiles, an id a column, then the cliffs' pieces, seven columns a look (cliff_art.py)."""
    n = max(t[0] for t in TILES) + 1
    per_look = cliff_art.PIECE_COLUMNS * CELL_W
    atlas = Image.new("RGBA", (n * CELL_W + len(cliff_art.LOOKS) * per_look, CELL_H * FRAMES), CLEAR)
    for (tid, name, form, fn) in TILES:
        for frame in range(FRAMES):
            atlas.paste(render_cell(tid, form, fn, frame), (tid * CELL_W, frame * CELL_H))
    for k, sheet in enumerate(cliff_art.render_looks()):
        atlas.paste(sheet, (n * CELL_W + k * per_look, 0))
    return atlas


def main():
    ids = [t[0] for t in TILES]
    assert ids == list(range(len(ids))), "tile ids must run 0..n-1 without gaps: they are atlas columns"
    atlas = build_atlas()
    out = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "sprites")
    os.makedirs(out, exist_ok=True)
    p = os.path.join(out, "tiles.png")
    atlas.save(p, optimize=True)
    print(f"Generated {p} ({atlas.width}x{atlas.height}, {len(TILES)} tiles, {len(cliff_art.LOOKS)} cliffs)")


if __name__ == "__main__":
    main()
