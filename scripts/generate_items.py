#!/usr/bin/env python3
"""Generate sprites/items.png -- the pickups, drawn as the characters and the props are -- and
sprites/tavern.png, the MMO's taverns' mug of beer, drawn the same way.

    python3 scripts/generate_items.py                 # needs Pillow
    python3 scripts/generate_items.py --out /tmp/x    # somewhere else, to look at first
    python3 scripts/item_gallery.py /tmp/itemgallery  # then look at it (see that script)

Layout: a 4x5 grid of 128x128 cells, read left to right and top to bottom
(ItemSprites.scala reads the same numbers):

    0-7   the gem, turning: eight steps of the 45 degrees that bring an
          eight-sided stone back to where it began, so the eight loop
    8     the heart         9   the star
    10    the shield        11  the fence
    12    a twinkle, white, for the renderer to tint, turn and size
    13    a gold coin: the MMO's gold, on the HUD and rising from what paid it
    14    the MMO's chest of gold, shut       15   the same, its lid up
    16    the blood drop    17  the cross
    18    the arrow         (19 free)

The last row came with the three items of 2026-12-07; nothing above it moved.

and sprites/tavern.png, an atlas of its own (TAVERN_COLS x TAVERN_ROWS cells: ItemSprites.scala reads it
as `mug`), so that nothing already in items.png moves by a texel for it:

    0     a glass mug of beer, its head frothing over its rim: the tavern's sign for a drink, over a
          barkeep's plate, on their card, and in a drinker's hand as they drink it (design/mmo.md, *Taverns*)

A cell is 64 authoring units across, as a character's frame is, and is drawn
CELL_UNITS (40) world units across in a match: 3.2 texels a world unit, which
is a texel a pixel at High on a HiDPI screen. An item's art is about 44 units
of its cell's 64 (27 world units, a character's width), centred on (32, 32),
which is the point the renderer bobs, turns and swells it about.

Style -- the characters' own (sprite_base.py), because a pickup lying among
them has to look as if it belongs to them, pushed toward a treasure's shine
(the sprite quality pass, 2026-12-09):

- Cel shading in hard steps, no gradients: a flat colour, a shadow band on the
  side away from the light (upper left), a narrow band of light thrown back
  along the very edge inside that shadow, a rim of light along the lit edge,
  and a hard white shine on whatever is polished (`form`). What is cut or
  struck (the gem, the star, the coin's star, the cross's arms, the arrow's
  head) is faceted instead, each face one flat tone by how it faces the light
  (`facets`, `bevel_star`): that, more than anything, is what makes gold read
  as metal and a gem as cut.
- Outlines in a dark version of each part's own hue (`ink`), ITEM_INK times
  the kit's weight, one line round a whole mass (`form` finds it on the alpha),
  and the characters' contour ring round the whole (`add_contour`), so an item
  reads at the weight of the figure beside it and holds on snow as well as on
  the deck.
- Big simple shapes: at Low an item is under 30 pixels across. Each is one
  silhouette nobody else has and two or three areas of colour; the detail
  (grain, rivets, milling, bubbles) is a shade off the colour it sits in, so it
  enriches the picture at High and melts into it at Low without changing what
  the item is.
"""

import argparse
import math
import os
import sys

from PIL import Image, ImageChops, ImageDraw, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sprite_base import (CLEAR, Ell, Poly, RRect, ScaledDraw, add_contour, arc_pts, bez, clipped,  # noqa: E402
                         ink, lit, mix, shade, stroke)

CELL = 128          # a cell of the atlas, in texels
UNITS = 64          # the space a cell is authored in
COLS, ROWS = 4, 5
SS = 4              # supersampling: a cell is drawn at 4x and resampled down
# World units a cell is drawn across in a match (ItemPainter.CELL)
CELL_UNITS = 40

GEM_FRAMES = 8
GEM, HEART, STAR, SHIELD, FENCE, TWINKLE = 0, 8, 9, 10, 11, 12
# The MMO's gold (design/mmo.md, *Gold*): a coin, and the zone's chest shut and open
COIN, CHEST, CHEST_OPEN = 13, 14, 15
# The items of 2026-12-07 (design/combat.md, *Item Types*)
BLOOD_DROP, CROSS, ARROW = 16, 17, 18
# The tavern's atlas (design/mmo.md, *Taverns*): a mug of beer
TAVERN_COLS, TAVERN_ROWS = 1, 1
MUG = 0

# Lines are this much heavier than the kit draws them: a cell's unit is 0.625 of a world unit
# where a character's is 0.75, and a pickup wants the weight of the props (generate_tiles.PROP_INK)
ITEM_INK = 1.5

CX, CY = 32.0, 32.0

# ---------------------------------------------------------------------------
# Palette: each item's own colour (ItemType.colorRGB), a little lighter, so its
# shadow tone and its ink both have room under it
# ---------------------------------------------------------------------------
GEM_COL = (38, 204, 232)
HEART_COL = (246, 64, 112)
STAR_COL = (255, 214, 58)
SHIELD_COL = (164, 70, 214)
SHIELD_RIM = (226, 228, 244)
WOOD = (222, 162, 98)
GOLD = (252, 204, 84)
IRON = (92, 88, 104)
WHITE = (255, 255, 255)
# The chest: its boards, the iron-dark of its keyhole, the cloth it is lined with
CHEST_WOOD = (178, 104, 56)
CHEST_LID = (196, 120, 62)
CHEST_DARK = (58, 34, 30)
CHEST_LINING = (168, 40, 64)
RUBY = (236, 46, 82)
SAPPHIRE = (60, 132, 246)
PEARL = (250, 244, 236)
# The mug of beer: the beer, its glass where nothing is behind it, its head
BEER = (250, 176, 40)
GLASS = (212, 234, 240)
FOAM = (255, 251, 238)
FOAM_SHADE = (230, 214, 184)
# The blood drop, the cross (green as a heal is, in a rim of silver) and the arrow (steel, ash, its fletching)
BLOOD_COL = (214, 30, 50)
CROSS_COL = (80, 208, 124)
STEEL = (200, 210, 226)
ASH = (220, 172, 112)
FLETCH_COL = (255, 118, 62)
THREAD = (176, 48, 44)

# The light: from the upper left and in front (x right, y down, z toward us)
_L = (-0.52, -0.62, 0.58)


class ItemDraw(ScaledDraw):
    """A ScaledDraw that inks every outline ITEM_INK times heavier."""

    def _w(self, width):
        return max(1, int(round((width if width else 1) * self._s * ITEM_INK)))

    def sub(self):
        img = Image.new("RGBA", self._img.size, CLEAR)
        return ItemDraw(ImageDraw.Draw(img), self._s, img)


# ---------------------------------------------------------------------------
# The kit: a lit solid, a faceted one, a shine
# ---------------------------------------------------------------------------

def _shapes(shapes):
    return [shapes] if isinstance(shapes, Poly) else list(shapes)


def _band(d, shapes, tone, shift):
    """The part of `shapes` (as one mass) that the mass moved by `shift` doesn't cover: a band along the
    side of it away from where it was moved, in `tone`."""
    s = d.sub()
    for p in shapes:
        p.draw(s, fill=tone)
    for p in shapes:
        p.shift(shift[0], shift[1]).draw(s, fill=CLEAR)
    return s


def _erode(a, k):
    """`a` (an alpha) worn back `k` pixels all round, by turns with a square and a cross, so that the
    edge moves as far along a diagonal as along an axis: a square alone wore a slanting edge back
    half as far again, and an arrow's shaft was all line."""
    for i in range(k):
        if i % 2 == 0:
            a = ImageChops.darker(ImageChops.darker(a, ImageChops.offset(a, 1, 0)),
                                  ImageChops.darker(ImageChops.offset(a, -1, 0),
                                                    ImageChops.darker(ImageChops.offset(a, 0, 1),
                                                                      ImageChops.offset(a, 0, -1))))
        else:
            a = a.filter(ImageFilter.MinFilter(3))
    return a


def line_round(layer, colour, lw=1.0):
    """One line round everything drawn on `layer`, inside its edge, `lw` times the items' weight:
    worked out on the alpha, so several shapes drawn as one mass have one line round them and none
    across their seams."""
    img = layer._img
    a = img.getchannel("A")
    box = a.getbbox()
    if box is None:
        return
    k = max(1, int(round(lw * layer._s * ITEM_INK)))
    pad = k + 2
    box = (max(0, box[0] - pad), max(0, box[1] - pad), min(img.width, box[2] + pad), min(img.height, box[3] + pad))
    sub = a.crop(box).point(lambda v: 255 if v > 127 else 0)
    inner = _erode(sub, k)
    ring = ImageChops.subtract(sub, inner)
    img.paste(Image.new("RGBA", (box[2] - box[0], box[3] - box[1]), tuple(colour) + (255,)), box[:2], ring)


def form(d, shapes, col, sh=(2.4, 2.6), tone=None, bounce=(1.3, 1.3), bounce_tone=None, rim=(1.1, 1.1),
         rim_tone=None, regions=(), shine=None, line=True, line_col=None, lw=1.0):
    """A solid in the light: its colour flat; its shadow, a band down and right (`sh`, `tone`); a
    narrower band of light thrown back along its very edge inside the shadow (`bounce`), which is what
    makes a round thing round; a rim of light up and left (`rim`); `regions` (shape, colour) clipped to
    it, under the light; `shine(layer)` drawn clipped to it last (the hard white of a polish); and one
    line round the whole mass in its own hue. Any of them None to leave it out."""
    shapes = _shapes(shapes)
    m = d.sub()
    for p in shapes:
        p.draw(m, fill=col)
    for reg, rc in regions:
        layer = d.sub()
        reg.draw(layer, fill=rc)
        m.merge(layer, clip=m)
    dark = tone or shade(col, 1.2)
    if sh:
        m.merge(_band(d, shapes, dark, (-sh[0], -sh[1])))
    if bounce:
        m.merge(_band(d, shapes, bounce_tone or mix(dark, col, 0.55), (-bounce[0], -bounce[1])))
    if rim:
        m.merge(_band(d, shapes, rim_tone or lit(col, 1.0), (rim[0], rim[1])))
    if shine:
        layer = d.sub()
        shine(layer)
        m.merge(layer, clip=m)
    if line:
        line_round(m, line_col or ink(col), lw)
    d.merge(m)
    return m


def _normal(a, b, c):
    (ax, ay, az), (bx, by, bz), (cx, cy, cz) = a, b, c
    ux, uy, uz = bx - ax, by - ay, bz - az
    vx, vy, vz = cx - ax, cy - ay, cz - az
    nx, ny, nz = uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx
    ln = math.sqrt(nx * nx + ny * ny + nz * nz) or 1.0
    nx, ny, nz = nx / ln, ny / ln, nz / ln
    if nz < 0:
        nx, ny, nz = -nx, -ny, -nz
    return nx, ny, nz


def _lightness(n):
    ll = math.sqrt(sum(c * c for c in _L))
    return (n[0] * _L[0] + n[1] * _L[1] + n[2] * _L[2]) / ll


def tones(k, steps):
    """The flat tone of a face catching `k` of the light: the first of `steps` ((least k, tone), ...)
    it reaches, the last if none."""
    for (least, t) in steps:
        if k >= least:
            return t
    return steps[-1][1]


def facets(d, ox, oy, rim_pts, h, steps):
    """A low pyramid seen from above: its apex (ox, oy) raised `h`, a triangle face from it to each edge
    of `rim_pts` (the ring round it, on the ground), each face one flat tone by how it faces the light."""
    n = len(rim_pts)
    for i in range(n):
        a, b = rim_pts[i], rim_pts[(i + 1) % n]
        k = _lightness(_normal((ox, oy, h), (a[0], a[1], 0.0), (b[0], b[1], 0.0)))
        Poly([(ox, oy), a, b]).draw(d, fill=tones(k, steps))


def bevel_star(d, ox, oy, rad, inner, round_r, col, h=9.0, lw=1.0, steps=None, line=True, line_col=None):
    """A fat five-pointed star, its points rounded, struck in facets: a face from its middle to each
    edge, lit as it faces the light, the ridges to its points and the creases to its notches showing
    as the tones change."""
    body = Poly(rounded(star_pts(rad, inner, ox=ox, oy=oy), round_r))
    reach = star_pts(rad * 1.6, inner, ox=ox, oy=oy)
    steps = steps or ((0.80, lit(col, 1.9)), (0.62, lit(col, 0.9)), (0.45, col), (0.25, shade(col, 0.7)),
                      (-2.0, shade(col, 1.5)))
    clipped(d, body, lambda m: facets(m, ox, oy, reach, h, steps))
    if line:
        outline_only(d, body, line_col or ink(col), lw)
    return body


def outline_only(d, shapes, colour, lw=1.0):
    """The line `form` puts round a mass, alone: for a mass whose faces were drawn some other way."""
    hole = d.sub()
    for p in _shapes(shapes):
        p.draw(hole, fill=WHITE)
    full = hole._img.getchannel("A").point(lambda v: 255 if v > 127 else 0)
    er = _erode(full, max(1, int(round(lw * d._s * ITEM_INK))))
    lay = d.sub()
    lay._img.paste(Image.new("RGBA", lay._img.size, tuple(colour) + (255,)), (0, 0), ImageChops.subtract(full, er))
    d.merge(lay)


def rounded(pts, rad, n=5):
    """A polygon grown by `rad` with every corner that sticks out rounded: the points of a
    star, the tip of a heart. Corners that point in are left as the crossing of their two
    edges moved out. `pts` runs clockwise on screen (y down)."""
    m = len(pts)
    out = []
    for i in range(m):
        p0, p1, p2 = pts[i - 1], pts[i], pts[(i + 1) % m]
        ax, ay = p1[0] - p0[0], p1[1] - p0[1]
        bx, by = p2[0] - p1[0], p2[1] - p1[1]
        la, lb = math.hypot(ax, ay) or 1.0, math.hypot(bx, by) or 1.0
        # outward normals of the two edges (clockwise on screen: outside is to the left of travel)
        n0 = (ay / la, -ax / la)
        n1 = (by / lb, -bx / lb)
        cross = ax * by - ay * bx
        if cross > 1e-9:  # sticks out: an arc from one normal round to the other
            a0 = math.atan2(n0[1], n0[0])
            a1 = math.atan2(n1[1], n1[0])
            while a1 < a0:
                a1 += 2 * math.pi
            for k in range(n + 1):
                a = a0 + (a1 - a0) * k / float(n)
                out.append((p1[0] + rad * math.cos(a), p1[1] + rad * math.sin(a)))
        else:  # points in: where the two moved edges cross
            d = 1.0 + n0[0] * n1[0] + n0[1] * n1[1]
            if d < 1e-6:
                out.append((p1[0] + n0[0] * rad, p1[1] + n0[1] * rad))
            else:
                out.append((p1[0] + (n0[0] + n1[0]) * rad / d, p1[1] + (n0[1] + n1[1]) * rad / d))
    return out


def gloss(d, pts, width, col=WHITE):
    """A streak of light along `pts`: a round-ended stroke, never inked."""
    stroke(d, pts, width, col)


def glint(d, x, y, rad, col=WHITE, thin=0.24):
    """A four-pointed glint, its sides drawn in: the light a polished thing catches."""
    pts = []
    for i in range(4):
        a = math.radians(-90 + i * 90)
        b = math.radians(-45 + i * 90)
        pts.append((x + rad * math.cos(a), y + rad * math.sin(a)))
        pts.append((x + rad * thin * math.cos(b), y + rad * thin * math.sin(b)))
    Poly(pts).draw(d, fill=col)


def _hull(pts):
    pts = sorted(set((round(x, 4), round(y, 4)) for x, y in pts))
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


# ---------------------------------------------------------------------------
# The gem: a brilliant, eight-sided, seen from a little above, turning
# ---------------------------------------------------------------------------

GEM_TABLE_R = 12.0    # its flat top
GEM_GIRDLE_R = 22.0   # its widest
GEM_CROWN_H = 9.0     # table above girdle
GEM_PAVILION_H = 26.5  # girdle above the point
GEM_PITCH = math.radians(29.0)  # how far down on it we look: enough to see its table lit
# The gem's own light: from the upper left and in front, in its frame (y up)
_GL = (-0.52, 0.66, 0.54)


def _gem_tone(col, part, k):
    """The flat tone of a facet of the table, the crown or the pavilion catching `k` of the light
    (-1..1). The table is the palest thing on it but the flash; the crown runs from a flash of near
    white, on the facet that faces the light, down through the stone's colour to a deep tone; the
    pavilion, which faces the ground, alternates deep and bright as light comes back up through the
    stone, which is what a brilliant's fire is."""
    if part == "table":
        return lit(col, 0.75)
    if part == "crown":
        return tones(k, ((0.97, lit(col, 2.4)), (0.88, lit(col, 1.0)), (0.75, lit(col, 0.2)), (0.55, shade(col, 0.45)),
                              (0.35, shade(col, 1.1)), (0.1, shade(col, 1.8)), (-2.0, shade(col, 2.5))))
    steps = (lit(col, 0.6), col, shade(col, 1.0), shade(col, 2.0), shade(col, 3.0))
    i = 0 if k > 0.3 else 1 if k > 0.1 else 2 if k > -0.12 else 3 if k > -0.4 else 4
    return steps[i]


def gem(d, frame):
    """Frame `frame` of GEM_FRAMES: the stone turned that many eighths of 45 degrees."""
    turn = math.radians(45.0 * frame / GEM_FRAMES)
    cp, sp = math.cos(GEM_PITCH), math.sin(GEM_PITCH)
    # where its middle sits in the cell: the girdle a little above the cell's middle, so the
    # whole stone, table to point, is centred
    oy = CY - 5.5

    def ring(r, y, phase=0.0):
        return [(r * math.cos(turn + phase + i * math.pi / 4), y, r * math.sin(turn + phase + i * math.pi / 4))
                for i in range(8)]

    def proj(p):
        x, y, z = p
        return (CX + x, oy - (y * cp - z * sp))

    table = ring(GEM_TABLE_R, GEM_CROWN_H, math.pi / 8)
    girdle = ring(GEM_GIRDLE_R, 0.0)
    culet = (0.0, -GEM_PAVILION_H, 0.0)

    faces = [("table", list(reversed(table)))]
    for i in range(8):
        j = (i + 1) % 8
        # the crown: a triangle down from the table's edge to each of the girdle's corners, and
        # one up from the girdle's edge to each of the table's (which stand between the girdle's)
        faces.append(("crown", [table[i - 1], table[i], girdle[i]]))
        faces.append(("crown", [table[i], girdle[j], girdle[i]]))
        # the pavilion: a triangle from each edge of the girdle down to the point
        faces.append(("pavilion", [girdle[i], girdle[j], culet]))

    def normal(f):
        (ax, ay, az), (bx, by, bz), (cx, cy, cz) = f[0], f[1], f[2]
        ux, uy, uz = bx - ax, by - ay, bz - az
        vx, vy, vz = cx - ax, cy - ay, cz - az
        nx, ny, nz = uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx
        ln = math.sqrt(nx * nx + ny * ny + nz * nz) or 1.0
        nx, ny, nz = nx / ln, ny / ln, nz / ln
        # outward: away from the stone's axis point level with the girdle
        mx = sum(p[0] for p in f) / len(f)
        my = sum(p[1] for p in f) / len(f) - 1.0
        mz = sum(p[2] for p in f) / len(f)
        if nx * mx + ny * my + nz * mz < 0:
            nx, ny, nz = -nx, -ny, -nz
        return nx, ny, nz

    ll = math.sqrt(sum(c * c for c in _GL))
    lx, ly, lz = (c / ll for c in _GL)
    seen = []
    for n, (part, f) in enumerate(faces):
        nx, ny, nz = normal(f)
        # toward us: we look from in front and above
        if ny * sp + nz * cp <= 1e-6:
            continue
        k = nx * lx + ny * ly + nz * lz
        if part == "pavilion" and n % 2 == 0:
            # every other facet of the pavilion a step darker: light coming back up through the stone
            # by turns, which is a brilliant's fire, and what keeps it sparkling as it turns
            k -= 0.24
        seen.append((part, [proj(p) for p in f], k))

    # its outline is the hull of everything we see
    hull = Poly(_hull([p for _, pts, _ in seen for p in pts]))
    gpts = [proj(p) for p in girdle]

    def stone(m):
        # every facet a flat tone, with no line of its own
        for part, pts, k in seen:
            Poly(pts).draw(m, fill=_gem_tone(GEM_COL, part, k))
        # the light across the table: a broad band of white, fixed where the light is while the
        # stone turns under it, clipped to the table and the crown
        tpts = [proj(p) for p in table]
        clipped(m, Poly(tpts), lambda t: (
            Poly([(CX - 3.5, oy - 15), (CX + 3.0, oy - 15), (CX - 3.0, oy - 1), (CX - 9.5, oy - 1)]).draw(
                t, fill=lit(GEM_COL, 3.2)),
            Poly([(CX + 5.0, oy - 15), (CX + 7.0, oy - 15), (CX + 1.0, oy - 1), (CX - 1.0, oy - 1)]).draw(
                t, fill=lit(GEM_COL, 3.2))))
        # the edges between them, light and thin: what makes it cut rather than moulded
        edge = lit(GEM_COL, 2.3)
        for _, pts, _ in seen:
            for a in range(len(pts)):
                stroke(m, [pts[a], pts[(a + 1) % len(pts)]], 0.6, edge)
        # the girdle's front edge catching the light: a bright line where crown meets pavilion
        front = [p for p, q in zip(gpts, girdle) if q[2] > -GEM_GIRDLE_R * 0.35]
        front.sort()
        if len(front) >= 2:
            stroke(m, front, 1.1, lit(GEM_COL, 2.8))
        # the light it catches, fixed where the light is while the stone turns under it
        glint(m, CX - 8.6, oy - 4.4, 7.4)
        glint(m, CX + 9.6, oy + 6.4, 3.6)
        Ell(CX - 13.5, oy + 4.6, 1.2, 1.2).draw(m, fill=WHITE)

    clipped(d, hull, stone)
    outline_only(d, hull, ink(GEM_COL), 0.9)


# ---------------------------------------------------------------------------
# The heart
# ---------------------------------------------------------------------------

def heart_pts(k=1.0, n=72, ox=CX, oy=CY):
    """The heart everyone draws, `k` times its size: 32 units across at k = 1."""
    pts = []
    for i in range(n):
        t = 2 * math.pi * i / n
        x = 16 * math.sin(t) ** 3
        y = -(13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))
        pts.append((ox + x * k, oy + (y + 2.6) * k))
    return pts


def heart(d):
    """A plump glossy heart: its pink lit into a paler heart toward the light, a deep shadow down its
    right and under its point with the light thrown back along its edge, a fat shine on its left lobe."""
    k = 1.38
    # the curve's own middle is well above the middle of what it draws
    oy = CY - 7.2
    body = Poly(heart_pts(k, oy=oy))
    puff = Poly(heart_pts(k * 0.66, ox=CX - 3.6, oy=oy - 3.2))

    def shine(m):
        gloss(m, bez((CX - 16.5, oy - 4.0), (CX - 16.0, oy - 13.4), (CX - 8.0, oy - 15.0), 10), 4.6)
        Ell(CX - 16.4, oy + 2.4, 2.1, 2.3).draw(m, fill=WHITE)
        gloss(m, bez((CX + 7.5, oy - 13.6), (CX + 11.5, oy - 15.0), (CX + 14.5, oy - 12.6), 6), 2.0, lit(HEART_COL, 1.6))
        glint(m, CX + 11.2, oy + 9.5, 3.4, lit(HEART_COL, 1.9))
    dark = shade(HEART_COL, 1.7)
    form(d, body, HEART_COL, sh=(6.4, 6.0), tone=dark, bounce=(1.7, 1.6),
         bounce_tone=mix(dark, HEART_COL, 0.55), rim=(1.4, 1.3), rim_tone=lit(HEART_COL, 1.3),
         regions=[(puff, lit(HEART_COL, 0.6))], shine=shine)


# ---------------------------------------------------------------------------
# The star
# ---------------------------------------------------------------------------

def star_pts(rad, inner, rot=-90.0, ox=CX, oy=CY):
    pts = []
    for i in range(10):
        a = math.radians(rot + i * 36.0)
        r = rad if i % 2 == 0 else rad * inner
        pts.append((ox + r * math.cos(a), oy + r * math.sin(a)))
    return pts


def star(d):
    """A fat star with round points, struck in facets as a medal's is: each point a ridge, lit on the
    side toward the light and in shade on the other, gold-ringed in its own amber line."""
    oy = CY + 1.8
    body = bevel_star(d, CX, oy, 19.8, 0.52, 3.8, STAR_COL, h=8.5, lw=1.05,
                      steps=((0.86, lit(STAR_COL, 2.2)), (0.66, lit(STAR_COL, 1.15)), (0.48, STAR_COL),
                             (0.28, shade(STAR_COL, 0.75)), (-2.0, shade(STAR_COL, 1.6))))
    # the shine: on the lit ridge of its top point and a glint on its upper left
    clipped(d, body, lambda m: (
        gloss(m, [(CX - 1.6, oy - 15.2), (CX - 4.4, oy - 8.2)], 2.2),
        glint(m, CX - 9.8, oy - 4.8, 4.2),
        Ell(CX + 12.6, oy - 3.2, 1.1, 1.1).draw(m, fill=WHITE)))


# ---------------------------------------------------------------------------
# The shield
# ---------------------------------------------------------------------------

def shield_pts(w, top, tip, ox=CX, oy=CY, peak=1.4):
    """A heater shield: a top rising a little to its middle, its corners rounded off, straight
    sides, and two curves in to a point. `w` is half its width, `top` and `tip` how far over and
    under (ox, oy) its corners and its point are."""
    r = min(4.5, w * 0.3)
    right = (bez((ox, oy - top - peak), (ox + w * 0.5, oy - top - peak * 0.4), (ox + w - r, oy - top), 5) +
             bez((ox + w - r, oy - top), (ox + w, oy - top), (ox + w, oy - top + r), 4)[1:] +
             bez((ox + w, oy - 1.0), (ox + w * 0.96, oy + tip * 0.52), (ox, oy + tip), 9))
    left = [(2 * ox - x, y) for (x, y) in reversed(right[1:-1])]
    return right + left


def _rivet(d, x, y, r, col=STEEL):
    """A round-headed rivet: a dome, lit up and left, with a fleck of white."""
    Ell(x, y, r, r).draw(d, fill=ink(col))
    Ell(x, y, r * 0.72, r * 0.72).draw(d, fill=shade(col, 0.6))
    Ell(x - r * 0.18, y - r * 0.18, r * 0.5, r * 0.5).draw(d, fill=col)
    Ell(x - r * 0.3, y - r * 0.32, r * 0.22, r * 0.22).draw(d, fill=WHITE)


def shield(d):
    """A knight's heater shield: a rim of bright steel studded with rivets round a purple field lit
    down its left and shaded down its right, a lilac chevron across it, and a gold boss set with a
    stone of its own purple."""
    oy = CY - 0.5
    outer = Poly(shield_pts(18.8, 19.8, 22.6, oy=oy))
    face = Poly(shield_pts(14.0, 15.4, 17.2, oy=oy, peak=1.1))
    # the rim: pale steel, its lower right in shade, the light thrown back along its edge
    form(d, outer, SHIELD_RIM, sh=(2.2, 2.4), tone=shade(SHIELD_RIM, 1.3), bounce=(1.0, 1.0),
         rim=(1.0, 1.0), rim_tone=WHITE)
    # the field: the item's purple, the half away from the light darker, a chevron across it
    right_half = Poly([(CX, oy - 30), (CX + 30, oy - 30), (CX + 30, oy + 30), (CX, oy + 30)])
    chev = Poly([(CX - 16, oy + 8.5), (CX, oy - 1.0), (CX + 16, oy + 8.5), (CX + 16, oy + 15.5), (CX, oy + 6.0),
                 (CX - 16, oy + 15.5)])
    chev_r = Poly([(CX, oy - 1.0), (CX + 16, oy + 8.5), (CX + 16, oy + 15.5), (CX, oy + 6.0)])

    def shine(m):
        gloss(m, bez((CX - 11.6, oy + 2.0), (CX - 12.0, oy - 9.0), (CX - 4.5, oy - 13.2), 8), 3.0, lit(SHIELD_COL, 2.3))
        gloss(m, [(CX - 11.4, oy + 6.6), (CX - 11.0, oy + 4.6)], 2.0, lit(SHIELD_COL, 2.3))
    form(d, face, SHIELD_COL, sh=None, bounce=None, rim=None,
         regions=[(right_half, shade(SHIELD_COL, 1.05)), (chev, lit(SHIELD_COL, 1.25)),
                  (chev_r, lit(SHIELD_COL, 0.55))], shine=shine, lw=0.8)
    # the rivets round the rim
    for (x, y) in ((CX - 15.0, oy - 16.2), (CX + 15.0, oy - 16.2), (CX, oy - 19.4), (CX - 16.6, oy + 1.0),
                   (CX + 16.6, oy + 1.0), (CX, oy + 19.6), (CX - 10.4, oy + 12.6), (CX + 10.4, oy + 12.6)):
        _rivet(d, x, y, 1.45)
    # the boss: a gold ring, its stone faceted in the shield's purple
    by = oy - 2.2
    form(d, Ell(CX, by, 6.2, 6.2), GOLD, sh=(1.4, 1.5), tone=shade(GOLD, 1.3), bounce=(0.7, 0.7), rim=(0.8, 0.8),
         rim_tone=lit(GOLD, 1.6), lw=0.85)
    stone = Ell(CX, by, 3.6, 3.6, 16)
    ring = arc_pts(CX, by, 3.6, 3.6, -90, 270, 8)[:-1]
    clipped(d, stone, lambda m: facets(m, CX, by, ring, 2.4, ((0.6, lit(SHIELD_COL, 2.0)), (0.3, lit(SHIELD_COL, 0.8)),
                                                               (-2.0, shade(SHIELD_COL, 0.9)))))
    outline_only(d, stone, ink(SHIELD_COL), 0.55)
    glint(d, CX - 1.3, by - 1.4, 2.0)


# ---------------------------------------------------------------------------
# The fence
# ---------------------------------------------------------------------------

def _turn(pts, ox, oy, deg):
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    return [(ox + (x - ox) * c - (y - oy) * s, oy + (x - ox) * s + (y - oy) * c) for (x, y) in pts]


def fence(d):
    """What the item puts down: three pointed boards nailed to two rails, a little askew as a fence
    hammered up in a hurry is, each board lit down its left and shaded down its right, its grain and a
    knot a shade off the wood, iron nails where it crosses each rail."""
    oy = CY + 1.5
    top, shoulder, bottom = oy - 20.5, oy - 14.0, oy + 19.5
    half = 5.6
    rail = shade(WOOD, 1.55)
    rails = (oy - 7.6, oy + 8.6)
    boards = ((CX - 14.8, -3.5, 0.0), (CX, 0.0, 2.6), (CX + 14.8, 2.5, 0.6))
    # the rails, behind the boards
    for ry in rails:
        r = Poly(_turn([(CX - 23.0, ry - 3.0), (CX + 23.0, ry - 2.2), (CX + 23.0, ry + 3.4), (CX - 23.0, ry + 2.6)],
                       CX, ry, 0.0))

        def rail_shine(m, ry=ry):
            # the boards' shadows on the rail, and its grain
            for (bx, tilt, lift) in boards:
                Poly([(bx + half - 0.8, ry - 4), (bx + half + 2.6, ry - 4), (bx + half + 2.6, ry + 4),
                      (bx + half - 0.8, ry + 4)]).draw(m, fill=shade(rail, 1.1))
            stroke(m, [(CX - 20, ry + 0.6), (CX - 9, ry + 0.2)], 0.5, shade(rail, 0.6))
            stroke(m, [(CX + 5, ry + 0.9), (CX + 17, ry + 0.5)], 0.5, shade(rail, 0.6))
        form(d, r, rail, sh=(0.0, 1.8), tone=shade(rail, 0.9), bounce=None, rim=(0.0, 0.9), rim_tone=lit(rail, 0.6),
             shine=rail_shine, lw=0.85)
    # three boards, the middle one a little taller, each leaning its own way
    for i, (bx, tilt, lift) in enumerate(boards):
        pts = rounded([(bx, top - lift + 1.0), (bx + half - 0.6, shoulder - lift), (bx + half - 0.6, bottom - 0.6),
                       (bx - half + 0.6, bottom - 0.6), (bx - half + 0.6, shoulder - lift)], 0.6, 3)
        foot = (bx, bottom)
        board = Poly(_turn(pts, foot[0], foot[1], tilt))

        def grain(m, bx=bx, tilt=tilt, lift=lift, i=i):
            g = shade(WOOD, 0.55)
            lines = [[(bx - 2.0, shoulder - lift + 2), (bx - 1.4, oy - 2), (bx - 2.2, oy + 6), (bx - 1.6, bottom - 3)],
                     [(bx + 1.8, shoulder - lift + 5), (bx + 2.4, oy + 1), (bx + 1.6, oy + 12)]]
            for ln in lines:
                stroke(m, _turn(ln, foot[0], foot[1], tilt), 0.5, g)
            if i == 1:
                kx, ky = _turn([(bx + 0.8, oy + 13.2)], foot[0], foot[1], tilt)[0]
                Ell(kx, ky, 1.6, 2.2).draw(m, fill=shade(WOOD, 1.0))
                Ell(kx + 0.2, ky + 0.3, 0.8, 1.2).draw(m, fill=shade(WOOD, 1.8))
            # the cut end of its point, paler: the end grain
            tip = _turn([(bx, top - lift + 1.0)], foot[0], foot[1], tilt)[0]
            Ell(tip[0], tip[1] + 1.2, 2.2, 1.6).draw(m, fill=lit(WOOD, 0.9))
        form(d, board, WOOD, sh=(2.4, 0.0), tone=shade(WOOD, 1.15), bounce=(1.0, 0.0),
             bounce_tone=mix(shade(WOOD, 1.15), WOOD, 0.5), rim=(1.4, 0.0), rim_tone=lit(WOOD, 1.0), shine=grain)
        # a nail where it crosses each rail
        for ry in rails:
            nx, ny = _turn([(bx - 0.3, ry)], foot[0], foot[1], tilt)[0]
            _rivet(d, nx, ny, 1.55, IRON)


# ---------------------------------------------------------------------------
# The blood drop
# ---------------------------------------------------------------------------

def drop_pts(a, kx, n=72, ox=CX, oy=CY, curl=0.0):
    """A teardrop `2a` tall, its point up and its belly round, `kx` across the widest of a unit one;
    `curl` bends its point over to the right, as a drop's does when it is falling."""
    pts = []
    for i in range(n):
        t = 2 * math.pi * i / n
        y = -a * math.cos(t)
        up = max(0.0, -y / a)
        pts.append((ox + kx * math.sin(t) * math.sin(t / 2.0) + curl * up ** 2.4, oy + y))
    return pts


def blood_drop(d):
    """A fat drop of blood, its point up and curling a little, glossy: deep crimson, its belly darker
    where it is deepest, the light thrown back pink along its lower edge, a long shine down its upper
    left; a little drop of its own falling beside it."""
    oy = CY + 0.8
    ox = CX - 2.2
    body = Poly(drop_pts(21.2, 22.0, ox=ox, oy=oy, curl=2.6))
    dark = shade(BLOOD_COL, 1.45)

    def shine(m):
        Ell(ox + 2.8, oy + 12.0, 13.0, 8.0).draw(m, fill=shade(BLOOD_COL, 0.75))
        gloss(m, bez((ox - 11.0, oy + 8.0), (ox - 12.6, oy - 2.0), (ox - 3.6, oy - 13.4), 10), 4.2)
        Ell(ox - 9.4, oy + 12.8, 2.0, 2.0).draw(m, fill=WHITE)
        gloss(m, bez((ox + 4.0, oy + 15.6), (ox + 9.0, oy + 14.6), (ox + 12.4, oy + 8.6), 6), 1.6, lit(BLOOD_COL, 1.3))
    form(d, body, BLOOD_COL, sh=(6.0, 5.0), tone=dark, bounce=(1.7, 1.6), bounce_tone=mix(dark, BLOOD_COL, 0.6),
         rim=(1.3, 1.1), rim_tone=lit(BLOOD_COL, 1.0), shine=shine)
    # the little one, falling off to its right
    small = Poly(drop_pts(4.6, 4.8, ox=CX + 17.6, oy=CY + 15.0, curl=0.6))
    form(d, small, BLOOD_COL, sh=(1.3, 1.2), tone=dark, bounce=None, rim=None,
         shine=lambda m: Ell(CX + 16.2, CY + 15.4, 0.9, 1.3).draw(m, fill=WHITE), lw=0.8)


# ---------------------------------------------------------------------------
# The cross
# ---------------------------------------------------------------------------

def cross_pts(w, top, bottom, arm, bar_top, bar_bottom, ox=CX, oy=CY, flare=0.0):
    """A cross, clockwise on screen: its upright `w` either side of `ox` from `top` to `bottom`, its bar
    out to `arm` either side between `bar_top` and `bar_bottom` (each from `oy`); `flare` widens each
    arm toward its end, as a cross pattee's do."""
    f = flare
    return [(ox - w - f, oy + top), (ox + w + f, oy + top), (ox + w, oy + bar_top), (ox + arm, oy + bar_top - f),
            (ox + arm, oy + bar_bottom + f), (ox + w, oy + bar_bottom), (ox + w + f, oy + bottom),
            (ox - w - f, oy + bottom), (ox - w, oy + bar_bottom), (ox - arm, oy + bar_bottom + f),
            (ox - arm, oy + bar_top - f), (ox - w, oy + bar_top)]


def cross(d):
    """A cross pattee of green stone in a rim of bright silver, its upright longer below the bar, each
    arm flaring to its end and bevelled along its length, lit on one side and shaded on the other, a
    pale gem where the two cross: the heal's own colour, so it reads as a heal on the ground and in a
    slot (a rim of gold was half of it, and the slot's green light was round a golden thing)."""
    oy = CY - 1.0
    bt, bb = -8.4, 2.4
    outer = Poly(rounded(cross_pts(4.8, -17.6, 19.6, 16.2, bt - 0.4, bb + 0.4, oy=oy, flare=2.2), 2.2, 3))
    face = Poly(rounded(cross_pts(2.6, -15.2, 17.2, 13.8, bt + 2.0, bb - 2.0, oy=oy, flare=1.6), 1.0, 3))
    form(d, outer, SHIELD_RIM, sh=(2.2, 2.4), tone=shade(SHIELD_RIM, 1.35), bounce=(1.0, 1.0), rim=(1.0, 1.0),
         rim_tone=WHITE)
    # the face: each arm bevelled along its middle, the half toward the light lit
    mid_y = oy + (bt + bb) / 2.0
    lit_g, mid_g, dark_g = lit(CROSS_COL, 1.25), lit(CROSS_COL, 0.3), shade(CROSS_COL, 0.55)

    def bevels(m):
        # the upright: its left half lit, right half in shade
        Poly([(CX - 8, oy - 20), (CX, oy - 20), (CX, oy + 22), (CX - 8, oy + 22)]).draw(m, fill=lit_g)
        Poly([(CX, oy - 20), (CX + 8, oy - 20), (CX + 8, oy + 22), (CX, oy + 22)]).draw(m, fill=dark_g)
        # the bar: its top half lit, bottom in the stone's own colour
        Poly([(CX - 18, oy + bt - 1), (CX - 2.6, oy + bt - 1), (CX - 2.6, mid_y), (CX - 18, mid_y)]).draw(m, fill=lit_g)
        Poly([(CX + 2.6, oy + bt - 1), (CX + 18, oy + bt - 1), (CX + 18, mid_y), (CX + 2.6, mid_y)]).draw(m, fill=mid_g)
        Poly([(CX - 18, mid_y), (CX - 2.6, mid_y), (CX - 2.6, oy + bb + 1), (CX - 18, oy + bb + 1)]).draw(m, fill=mid_g)
        Poly([(CX + 2.6, mid_y), (CX + 18, mid_y), (CX + 18, oy + bb + 1), (CX + 2.6, oy + bb + 1)]).draw(m, fill=dark_g)
        # where the arms meet the crossing: mitred, as cut stone is
        Poly([(CX - 2.6, oy + bt - 1), (CX, mid_y), (CX - 2.6, oy + bb + 1)]).draw(m, fill=lit_g)
        Poly([(CX + 2.6, oy + bt - 1), (CX, mid_y), (CX + 2.6, oy + bb + 1)]).draw(m, fill=dark_g)
        gloss(m, [(CX - 1.4, oy - 12.6), (CX - 1.4, oy - 7.0)], 1.3, lit(CROSS_COL, 2.2))
        gloss(m, [(CX - 1.4, oy + 5.4), (CX - 1.4, oy + 13.0)], 1.3, lit(CROSS_COL, 2.2))
        gloss(m, [(CX - 11.6, mid_y - 1.6), (CX - 6.4, mid_y - 1.6)], 1.2, lit(CROSS_COL, 2.2))
    clipped(d, face, bevels)
    outline_only(d, face, ink(CROSS_COL), 0.75)
    # studs at the end of each arm, on the silver
    for (x, y) in ((CX, oy - 16.0), (CX, oy + 18.0), (CX - 14.8, mid_y), (CX + 14.8, mid_y)):
        _rivet(d, x, y, 1.05, STEEL)
    # the gem where they cross: round, faceted, pale
    gy = mid_y
    gemc = (236, 252, 240)
    stone = Ell(CX, gy, 4.6, 4.6, 24)
    ring = arc_pts(CX, gy, 4.6, 4.6, -90, 270, 8)[:-1]
    clipped(d, stone, lambda m: facets(m, CX, gy, ring, 3.0, ((0.62, WHITE), (0.36, gemc), (0.05, (186, 238, 206)),
                                                               (-2.0, (128, 208, 160)))))
    outline_only(d, stone, shade(CROSS_COL, 1.6), 0.6)
    glint(d, CX - 1.5, gy - 1.6, 2.6)


# ---------------------------------------------------------------------------
# The arrow
# ---------------------------------------------------------------------------

def arrow(d):
    """An arrow flying up to the right: a steel broadhead with a ridge down its middle, lashed to an
    ash shaft with red thread, its fletching in the item's orange with a white band and the feathers'
    notches, and a nock at its tail."""
    al = (math.sqrt(0.5), -math.sqrt(0.5))   # along it, tail to point
    ac = (math.sqrt(0.5), math.sqrt(0.5))    # across it (down and right: the shaded side)
    sx = 2.2                                 # so the whole of it is centred on the cell

    def at(u, v):
        u += sx
        return (CX + u * al[0] + v * ac[0], CY + u * al[1] + v * ac[1])

    def part(pts):
        return Poly([at(u, v) for (u, v) in pts])

    # the fletching, either side of the shaft's tail, each vane swept back, notched along its edge
    vanes = [part([(-21.0, 1.6), (-7.0, 1.6), (-9.0, 5.4), (-11.4, 9.6), (-15.6, 9.8), (-17.2, 7.6), (-19.0, 10.4),
                   (-23.8, 10.6)]),
             part([(-21.0, -1.6), (-7.0, -1.6), (-9.0, -5.4), (-11.4, -9.6), (-15.6, -9.8), (-17.2, -7.6),
                   (-19.0, -10.4), (-23.8, -10.6)])]
    for k, vane in enumerate(vanes):
        sign = 1 if k == 0 else -1

        def band(m, sign=sign):
            part([(-17.0, -12.0), (-14.2, -12.0), (-14.2, 12.0), (-17.0, 12.0)]).draw(m, fill=WHITE)
            # the barbs: fine lines swept back from the shaft
            for u0 in (-10.4, -13.0, -19.8, -22.2):
                stroke(m, [at(u0, sign * 2.2), at(u0 - 2.4, sign * 7.6)], 0.45, shade(FLETCH_COL, 0.8))
        form(d, vane, FLETCH_COL, sh=(1.2, 1.2) if k == 0 else (0.0, 0.0), tone=shade(FLETCH_COL, 1.25),
             bounce=None, rim=(0.9, 0.9) if k == 1 else None, rim_tone=lit(FLETCH_COL, 0.9),
             regions=[] if k == 1 else [(vane, shade(FLETCH_COL, 0.45))], shine=band, lw=0.85)
    # the shaft, and its nock
    shaft = part([(-23.0, -2.3), (14.0, -2.3), (14.0, 2.3), (-23.0, 2.3)])

    def grain(m):
        stroke(m, [at(-20, -1.0), at(10, -1.0)], 0.8, lit(ASH, 0.9))
        stroke(m, [at(-14, 0.6), at(-4, 0.4)], 0.4, shade(ASH, 0.8))
        stroke(m, [at(0, 0.9), at(8, 0.7)], 0.4, shade(ASH, 0.8))
        # the red thread lashing the head on
        for u0 in (5.6, 7.6, 9.6):
            part([(u0, -3), (u0 + 1.2, -3), (u0 + 1.2, 3), (u0, 3)]).draw(m, fill=THREAD)
            part([(u0, -3), (u0 + 0.5, -3), (u0 + 0.5, 3), (u0, 3)]).draw(m, fill=lit(THREAD, 1.3))
    form(d, shaft, ASH, sh=(0.0, 1.2), tone=shade(ASH, 1.2), bounce=None, rim=None, shine=grain, lw=0.85)
    nock = part([(-26.6, -3.0), (-22.6, -3.0), (-22.6, 3.0), (-26.6, 3.0)])
    form(d, nock, shade(ASH, 1.8), sh=None, bounce=None, rim=None,
         shine=lambda m: part([(-28, -0.7), (-24.4, -0.7), (-24.4, 0.7), (-28, 0.7)]).draw(m, fill=ink(ASH)), lw=0.7)
    # the broadhead: barbs swept back from its point, a ridge down its middle, lit on the light's side
    head = part([(9.4, -8.4), (28.0, 0.0), (9.4, 8.4), (13.6, 0.0)])
    lit_half = part([(9.4, -8.4), (28.0, 0.0), (13.6, 0.0)])

    def steel(m):
        lit_half.draw(m, fill=lit(STEEL, 0.8))
        gloss(m, [at(15.0, -2.4), at(24.8, -0.4)], 1.4, WHITE)
        stroke(m, [at(13.6, 0.0), at(27.0, 0.0)], 0.6, shade(STEEL, 1.6))
    form(d, head, STEEL, sh=None, tone=shade(STEEL, 1.3), bounce=None, rim=None,
         regions=[(part([(9.4, 0.0), (28.0, 0.0), (9.4, 8.4)]), shade(STEEL, 1.25))], shine=steel, lw=0.9)
    glint(d, *at(21.0, -2.6), rad=2.6)


# ---------------------------------------------------------------------------
# The MMO's gold: a coin, and the chest it is found in
# ---------------------------------------------------------------------------

def coin(d):
    """A fat gold coin, seen a little from above so that its milled edge shows under its face: a raised
    rim lit on its upper left, the field inside it sunk a little, and a star struck in facets in the
    middle of it. The sign for gold on the HUD, what rises from a mob that dropped some, and (lying
    flat) the gold on the ground."""
    oy = CY - 1.8
    rx, ry = 19.6, 18.6
    depth = 4.0
    # its edge, a rim's depth under the face, milled
    edge = Poly(arc_pts(CX, oy + depth, rx, ry, 0, 180, 30) + list(reversed(arc_pts(CX, oy, rx, ry, 0, 180, 30))))
    side = shade(GOLD, 1.35)

    def milling(m):
        for i in range(1, 24):
            a = math.radians(180.0 * i / 24)
            x = CX + rx * math.cos(a)
            y0 = oy + ry * math.sin(a)
            stroke(m, [(x, y0 + 0.6), (x, y0 + depth - 0.2)], 0.55, shade(side, 0.9))
        stroke(m, arc_pts(CX, oy + depth * 0.45, rx, ry, 20, 160, 20), 0.5, lit(side, 0.5))
    form(d, Ell(CX, oy + depth, rx, ry), side, sh=None, bounce=None, rim=None, line=False)
    clipped(d, edge, milling)
    face = Ell(CX, oy, rx, ry)
    field = Ell(CX, oy, 14.6, 13.8)

    def face_light(m):
        # the raised rim's bevel: its outer upper left bright
        Poly(arc_pts(CX, oy, rx, ry, 150, 330, 20) + list(reversed(arc_pts(CX - 1.2, oy - 1.2, rx, ry, 150, 330, 20)))
             ).draw(m, fill=lit(GOLD, 1.4))
        # the field, sunk: in shade under the rim on its upper left, lit along its lower right
        field.draw(m, fill=shade(GOLD, 0.2))
        f2 = m.sub()
        field.draw(f2, fill=shade(GOLD, 1.25))
        field.shift(1.2, 1.3).draw(f2, fill=CLEAR)
        m.merge(f2)
        f3 = m.sub()
        field.draw(f3, fill=lit(GOLD, 0.8))
        field.shift(-1.0, -1.0).draw(f3, fill=CLEAR)
        m.merge(f3)
        # a ring of beads inside the rim
        for i in range(16):
            a = math.radians(i * 22.5 + 11.25)
            Ell(CX + 16.9 * math.cos(a), oy + 16.0 * math.sin(a), 0.75, 0.75).draw(m, fill=shade(GOLD, 0.7))
        # the shine: a hard white arc over the rim's upper left
        gloss(m, arc_pts(CX, oy, rx - 1.4, ry - 1.4, 200, 248, 10), 1.9)
    form(d, face, GOLD, sh=(2.0, 2.2), tone=shade(GOLD, 1.2), bounce=(0.9, 0.9), rim=None, shine=face_light,
         line_col=ink(GOLD), lw=1.0)
    # the star struck in the middle of it
    bevel_star(d, CX, oy + 0.4, 8.8, 0.5, 1.4, GOLD, h=5.0, lw=0.6, line_col=shade(GOLD, 1.9),
               steps=((0.82, lit(GOLD, 2.2)), (0.62, lit(GOLD, 1.1)), (0.42, GOLD), (0.2, shade(GOLD, 0.8)),
                      (-2.0, shade(GOLD, 1.5))))
    # the outline round coin and edge together
    outline_only(d, [face, Ell(CX, oy + depth, rx, ry), edge], ink(GOLD), 1.0)
    glint(d, CX - 11.8, oy - 10.2, 4.4)


# Where the chest's box sits in its cell, shut or open, so that it doesn't move as its lid goes up:
# its sides, the line its lid closes on, and its foot (ChestPainter.Foot is this, of the cell's 64)
_BOX_L, _BOX_R = 10.0, 54.0
_BOX_TOP, _BOX_FOOT = 30.0, 51.0
_LID_TOP = 13.0
_STRAPS = (17.0, 47.0)


def _planks(m, x0, x1, ys, col):
    """The joins between boards across x0..x1 at each of `ys`, and a little grain between them."""
    for y in ys:
        stroke(m, [(x0, y), (x1, y)], 1.2, shade(col, 1.8))
        stroke(m, [(x0, y + 0.9), (x1, y + 0.9)], 0.5, lit(col, 0.6))


def _corner(d, x, y, sx, sy, leg=7.0):
    """An iron cap over a corner of the chest at (x, y), reaching `leg` in along both edges toward +x if
    `sx` is 1 and toward +y if `sy` is 1, its inner edge scalloped in; a rivet in it."""
    inner = bez((x + sx * leg, y), (x + sx * leg * 0.35, y + sy * leg * 0.35), (x, y + sy * leg), 8)
    pts = [(x, y)] + inner
    form(d, Poly(pts if sx * sy < 0 else list(reversed(pts))), IRON, sh=(1.0, 1.0), tone=shade(IRON, 0.9),
         bounce=None, rim=(0.7, 0.7), rim_tone=lit(IRON, 1.5), lw=0.6)
    _rivet(d, x + sx * leg * 0.3, y + sy * leg * 0.3, 0.9, STEEL)


def _chest_box(d):
    """The chest's box: two boards bound by gold straps near each end, iron at its corners, a shadow
    under the lid's lip, grain a shade off the wood."""
    box = RRect(_BOX_L, _BOX_TOP, _BOX_R, _BOX_FOOT, 2.0)

    def detail(m):
        # under the lid: its lip's shadow on the top of the box
        Poly([(_BOX_L, _BOX_TOP), (_BOX_R, _BOX_TOP), (_BOX_R, _BOX_TOP + 3.0), (_BOX_L, _BOX_TOP + 3.0)]).draw(
            m, fill=shade(CHEST_WOOD, 1.7))
        _planks(m, _BOX_L, _BOX_R, (41.0,), CHEST_WOOD)
        g = shade(CHEST_WOOD, 0.6)
        for (x0, x1, y) in ((22, 30, 36.4), (35, 42, 37.6), (13, 20, 46.2), (29, 39, 45.4), (44, 51, 47.2)):
            stroke(m, bez((x0, y), ((x0 + x1) / 2.0, y - 0.8), (x1, y), 4), 0.5, g)
        # the straps, gold, with a rivet top and bottom
        for bx in _STRAPS:
            strap = Poly([(bx - 3.0, _BOX_TOP), (bx + 3.0, _BOX_TOP), (bx + 3.0, _BOX_FOOT), (bx - 3.0, _BOX_FOOT)])
            strap.draw(m, fill=GOLD)
            Poly([(bx + 1.2, _BOX_TOP), (bx + 3.0, _BOX_TOP), (bx + 3.0, _BOX_FOOT), (bx + 1.2, _BOX_FOOT)]).draw(
                m, fill=shade(GOLD, 1.3))
            Poly([(bx - 3.0, _BOX_TOP), (bx - 2.0, _BOX_TOP), (bx - 2.0, _BOX_FOOT), (bx - 3.0, _BOX_FOOT)]).draw(
                m, fill=lit(GOLD, 1.3))
            stroke(m, [(bx - 3.0, _BOX_TOP), (bx - 3.0, _BOX_FOOT)], 0.6, ink(GOLD))
            stroke(m, [(bx + 3.0, _BOX_TOP), (bx + 3.0, _BOX_FOOT)], 0.6, ink(GOLD))
            Poly([(bx - 3.0, _BOX_TOP), (bx + 3.0, _BOX_TOP), (bx + 3.0, _BOX_TOP + 2.2), (bx - 3.0, _BOX_TOP + 2.2)]
                 ).draw(m, fill=shade(GOLD, 1.9))
            for ry in (36.2, 46.8):
                _rivet(m, bx, ry, 1.1, GOLD)
    form(d, box, CHEST_WOOD, sh=(4.4, 2.0), tone=shade(CHEST_WOOD, 1.2), bounce=(1.2, 0.8), rim=(1.0, 0.0),
         rim_tone=lit(CHEST_WOOD, 0.7), shine=detail, lw=1.0)
    # iron capping its foot's corners
    for sgn, x0 in ((1, _BOX_L - 0.4), (-1, _BOX_R + 0.4)):
        _corner(d, x0, _BOX_FOOT, sgn, -1)


def _lock(d, y):
    """The lock: a gold plate shaped like a little shield, its keyhole dark in it, a ruby over the
    keyhole; its middle at height `y`."""
    plate = Poly(shield_pts(5.6, 5.4, 7.0, ox=CX, oy=y, peak=0.8))

    def face(m):
        Ell(CX, y + 0.2, 1.8, 1.8).draw(m, fill=CHEST_DARK)
        Poly([(CX - 0.9, y + 0.8), (CX + 0.9, y + 0.8), (CX + 1.5, y + 4.4), (CX - 1.5, y + 4.4)]).draw(m, fill=CHEST_DARK)
    form(d, plate, GOLD, sh=(1.4, 1.4), tone=shade(GOLD, 1.3), bounce=(0.7, 0.7), rim=(0.8, 0.8),
         rim_tone=lit(GOLD, 1.6), shine=face, lw=0.85)
    form(d, Ell(CX, y - 3.0, 1.5, 1.4), RUBY, sh=(0.6, 0.6), bounce=None, rim=None, lw=0.5,
         shine=lambda m: Ell(CX - 0.5, y - 3.5, 0.5, 0.5).draw(m, fill=WHITE))


def _lid_pts(top, bottom, left=_BOX_L - 1.2, right=_BOX_R + 1.2):
    """A barrel lid from the front: straight sides up from `bottom`, an arch over to `top`."""
    rise = (bottom - top) * 0.52
    arch = bez((left, bottom - rise), (left + 1.5, top), (CX, top), 10) + \
        bez((CX, top), (right - 1.5, top), (right, bottom - rise), 10)[1:]
    return [(left, bottom)] + arch + [(right, bottom)]


def chest(d):
    """The zone's chest of gold, shut: a barrel-lidded box of boards bound in gold, the lid's curve lit
    along its crown, iron at its corners, a shield of a lock on its front with a ruby in it."""
    _chest_box(d)
    lid = Poly(_lid_pts(_LID_TOP, _BOX_TOP + 1.2))

    def detail(m):
        # the boards of the lid run round its curve: the joins, as arcs
        for t in (0.38, 0.70):
            y = _LID_TOP + (_BOX_TOP - _LID_TOP) * t
            stroke(m, bez((_BOX_L - 2, y + 3.6 * (1 - t)), (CX, y - 3.0 * (1 - t)), (_BOX_R + 2, y + 3.6 * (1 - t)), 10),
                   1.1, shade(CHEST_LID, 1.7))
        # the light along the crown of its curve
        stroke(m, bez((_BOX_L + 3.0, _LID_TOP + 6.0), (CX, _LID_TOP + 0.2), (_BOX_R - 3.0, _LID_TOP + 6.0), 12), 2.2,
               lit(CHEST_LID, 1.0))
        gloss(m, bez((_BOX_L + 4.0, _LID_TOP + 6.4), (_BOX_L + 7.0, _LID_TOP + 2.2), (_BOX_L + 14.0, _LID_TOP + 1.6), 8),
              1.6, lit(CHEST_LID, 2.2))
        # the straps carried over the lid, gold
        for bx in _STRAPS:
            Poly([(bx - 3.0, _LID_TOP - 2), (bx + 3.0, _LID_TOP - 2), (bx + 3.0, _BOX_TOP + 2), (bx - 3.0, _BOX_TOP + 2)]
                 ).draw(m, fill=GOLD)
            Poly([(bx + 1.2, _LID_TOP - 2), (bx + 3.0, _LID_TOP - 2), (bx + 3.0, _BOX_TOP + 2), (bx + 1.2, _BOX_TOP + 2)]
                 ).draw(m, fill=shade(GOLD, 1.3))
            Poly([(bx - 3.0, _LID_TOP - 2), (bx - 2.0, _LID_TOP - 2), (bx - 2.0, _BOX_TOP + 2), (bx - 3.0, _BOX_TOP + 2)]
                 ).draw(m, fill=lit(GOLD, 1.3))
            stroke(m, [(bx - 3.0, _LID_TOP - 2), (bx - 3.0, _BOX_TOP + 2)], 0.6, ink(GOLD))
            stroke(m, [(bx + 3.0, _LID_TOP - 2), (bx + 3.0, _BOX_TOP + 2)], 0.6, ink(GOLD))
            _rivet(m, bx, _LID_TOP + 9.0, 1.1, GOLD)
    form(d, lid, CHEST_LID, sh=(2.2, 2.4), tone=shade(CHEST_LID, 1.2), bounce=(1.0, 1.0), rim=(1.0, 1.0),
         rim_tone=lit(CHEST_LID, 1.1), shine=detail, lw=1.0)
    # the gold lip it closes on
    form(d, RRect(_BOX_L - 1.4, _BOX_TOP - 2.4, _BOX_R + 1.4, _BOX_TOP + 1.8, 1.2), GOLD, sh=(0.0, 1.6),
         tone=shade(GOLD, 1.3), bounce=None, rim=(0.0, 0.9), rim_tone=lit(GOLD, 1.5), lw=0.85,
         shine=lambda m: gloss(m, [(_BOX_L + 1.0, _BOX_TOP - 1.4), (_BOX_L + 9.0, _BOX_TOP - 1.4)], 0.9))
    _lock(d, _BOX_TOP + 3.6)


def _coin_flat(d, x, y, r, tilt=0.6, col=GOLD):
    """A coin lying in the heap: an oval of gold, its edge under it, a star's glint on it."""
    form(d, Ell(x, y + r * 0.22, r, r * tilt), shade(col, 1.5), sh=None, bounce=None, rim=None, lw=0.6)
    form(d, Ell(x, y, r, r * tilt), col, sh=(0.8, 0.8), tone=shade(col, 1.1), bounce=None, rim=(0.5, 0.5),
         rim_tone=lit(col, 1.4), lw=0.6,
         shine=lambda m: Ell(x, y, r * 0.62, r * 0.62 * tilt).draw(m, fill=None, outline=shade(col, 0.8), width=0.35))


def _coin_standing(d, x, y, r, deg):
    """A coin stood on its edge in the heap, leaning `deg`: its face, edge on a little, and its star."""
    a = math.radians(deg)
    pts = [(x + r * 0.62 * math.cos(t) * math.cos(a) - r * math.sin(t) * math.sin(a),
            y + r * 0.62 * math.cos(t) * math.sin(a) + r * math.sin(t) * math.cos(a))
           for t in (2 * math.pi * i / 24 for i in range(24))]
    face = Poly(pts)
    form(d, face.shift(0.9, 0.2), shade(GOLD, 1.5), sh=None, bounce=None, rim=None, lw=0.6)
    form(d, face, GOLD, sh=(0.9, 0.9), tone=shade(GOLD, 1.15), bounce=None, rim=(0.6, 0.6), rim_tone=lit(GOLD, 1.5),
         lw=0.6, shine=lambda m: glint(m, x - 0.6, y - 0.4, 1.8, lit(GOLD, 2.0)))


def chest_open(d):
    """The chest with its lid thrown back: the lid's lined inside over the box, gold heaped over its
    brim, coins on the heap, a ruby, a sapphire and a string of pearls spilling over the front. Shown
    for a moment as the chest is opened."""
    # the lid, standing open behind the box: its inside, lined, in the frame of its boards
    lid = Poly(_lid_pts(_LID_TOP, _BOX_TOP + 1.0, _BOX_L + 0.4, _BOX_R - 0.4))
    form(d, lid, shade(CHEST_LID, 1.15), sh=None, bounce=None, rim=(0.9, 0.9), rim_tone=CHEST_LID, lw=1.0)
    inner = Poly(_lid_pts(_LID_TOP + 3.2, _BOX_TOP + 1.0, _BOX_L + 4.0, _BOX_R - 4.0))
    form(d, inner, CHEST_LINING, sh=(0.0, -2.6), tone=shade(CHEST_LINING, 1.4), bounce=None, rim=None, lw=0.75,
         shine=lambda m: [stroke(m, bez((x, _BOX_TOP), (x + 0.6 * (x - CX) / 10.0, _LID_TOP + 9), (x * 0.9 + CX * 0.1,
                                                                                                     _LID_TOP + 4), 6),
                                 0.6, shade(CHEST_LINING, 0.8)) for x in (20.0, 26.0, 38.0, 44.0)])
    # the gold heaped over its brim: a mound and the coins lying on it, gems among them
    heap = Poly(bez((_BOX_L + 2.4, _BOX_TOP + 2.0), (CX - 10.0, _BOX_TOP - 14.0), (CX, _BOX_TOP - 12.0), 10) +
                bez((CX, _BOX_TOP - 12.0), (CX + 11.0, _BOX_TOP - 13.5), (_BOX_R - 2.4, _BOX_TOP + 2.0), 10)[1:])
    form(d, heap, GOLD, sh=(1.8, 2.0), tone=shade(GOLD, 1.25), bounce=None, rim=(0.9, 0.9), rim_tone=lit(GOLD, 1.3),
         lw=0.9)
    # coins lying on it every way, back to front, and two stood on their edges
    for (x, y, r, t) in ((CX - 2.0, _BOX_TOP - 10.6, 3.2, 0.55), (CX + 7.6, _BOX_TOP - 9.4, 3.0, 0.6),
                         (CX - 10.4, _BOX_TOP - 6.6, 3.2, 0.6), (CX + 3.6, _BOX_TOP - 6.4, 3.4, 0.55),
                         (CX - 4.8, _BOX_TOP - 4.6, 3.4, 0.6), (CX + 13.6, _BOX_TOP - 3.0, 3.2, 0.6),
                         (CX - 15.2, _BOX_TOP - 1.4, 3.0, 0.6), (CX + 8.4, _BOX_TOP - 1.8, 3.4, 0.55),
                         (CX - 0.6, _BOX_TOP - 0.6, 3.4, 0.6)):
        _coin_flat(d, x, y, r, t)
    for (x, y, deg) in ((CX - 7.6, _BOX_TOP - 9.6, -18.0), (CX + 11.2, _BOX_TOP - 6.6, 14.0)):
        _coin_standing(d, x, y, 3.2, deg)
    form(d, Poly([(CX - 9.0, _BOX_TOP - 9.6), (CX - 6.2, _BOX_TOP - 12.2), (CX - 3.4, _BOX_TOP - 9.6),
                   (CX - 6.2, _BOX_TOP - 6.4)]), SAPPHIRE, sh=(0.8, 0.8), bounce=None, rim=(0.5, 0.5), lw=0.6,
         shine=lambda m: glint(m, CX - 6.8, _BOX_TOP - 10.0, 1.6))
    form(d, Ell(CX + 9.0, _BOX_TOP - 9.4, 2.4, 2.2), RUBY, sh=(0.8, 0.8), bounce=None, rim=(0.5, 0.5), lw=0.6,
         shine=lambda m: Ell(CX + 8.2, _BOX_TOP - 10.2, 0.7, 0.7).draw(m, fill=WHITE))
    Ell(CX - 1.6, _BOX_TOP - 11.4, 1.3, 1.0).draw(d, fill=WHITE)
    glint(d, CX + 3.0, _BOX_TOP - 13.6, 2.8)
    _chest_box(d)
    # its brim, and the lock hanging open on its front
    form(d, RRect(_BOX_L - 1.4, _BOX_TOP - 1.2, _BOX_R + 1.4, _BOX_TOP + 2.4, 1.2), GOLD, sh=(0.0, 1.3),
         tone=shade(GOLD, 1.3), bounce=None, rim=(0.0, 0.8), rim_tone=lit(GOLD, 1.5), lw=0.85)
    # a string of pearls hung over the front
    for i in range(9):
        t = i / 8.0
        x = _BOX_L + 6.0 + t * 16.0
        y = _BOX_TOP + 1.6 + 5.0 * math.sin(math.pi * t)
        Ell(x, y, 1.25, 1.25).draw(d, fill=shade(PEARL, 1.6))
        Ell(x - 0.15, y - 0.15, 1.0, 1.0).draw(d, fill=PEARL)
        Ell(x - 0.4, y - 0.45, 0.35, 0.35).draw(d, fill=WHITE)
    _lock(d, _BOX_TOP + 7.4)


# ---------------------------------------------------------------------------
# The tavern's: a mug of beer
# ---------------------------------------------------------------------------

def beer_mug(d):
    """A dimpled glass mug of beer seen a little from above, its thick handle on the right, its head of
    foam heaped high over the rim and running down its front, bubbles rising through the amber and the
    glass's dimples catching the light: the tavern's sign for a drink. Two colours that carry at any
    size (the beer's amber, the foam's white) and the glass round them."""
    ox = 29.5            # the art's middle is a little left of the cell's, the handle being on the right
    top, foot = 24.0, 52.5
    # the handle: a thick loop of glass, its inside open
    # (its ends run on into the mug, which is drawn over them)
    loop = Poly(arc_pts(ox + 8.0, 37.5, 12.6, 11.0, -100.0, 100.0, 24) +
                list(reversed(arc_pts(ox + 8.0, 37.5, 6.6, 5.2, -96.0, 96.0, 20))))
    form(d, loop, GLASS, sh=(1.6, 1.8), tone=shade(GLASS, 1.3), bounce=(0.8, 0.8), rim=(0.9, 0.9), rim_tone=WHITE,
         shine=lambda m: gloss(m, arc_pts(ox + 8.0, 37.5, 10.4, 8.8, -60.0, -10.0, 8), 1.2), lw=1.0)
    # the body: a mug a little narrower at its foot, the beer in it
    body = Poly([(ox - 13.2, top), (ox + 11.2, top), (ox + 9.8, foot), (ox - 11.8, foot)])

    def inside(m):
        # the beer lighter toward its top, where the light comes through the foam
        Poly([(ox - 14, top), (ox + 12, top), (ox + 12, top + 7), (ox - 14, top + 7)]).draw(m, fill=lit(BEER, 0.7))
        # the dimples: rows of hollows in the glass, each lit on its lower right and dark on its upper left
        for row, y in enumerate((31.5, 38.0, 44.5)):
            for col, x in enumerate((ox - 7.6, ox - 1.2, ox + 5.2)):
                dim = RRect(x - 2.4, y - 2.6, x + 2.4, y + 2.6, 2.2)
                dim.draw(m, fill=shade(BEER, 0.55))
                dim.shift(0.9, 0.9).draw(m, fill=lit(BEER, 0.8))
                dim.scaled(0.62, x + 0.6, y + 0.6).draw(m, fill=BEER)
        # bubbles rising through it, toward the light
        for (bx, by, r) in ((ox - 10.0, 46.0, 1.0), (ox - 9.6, 40.8, 0.8), (ox - 10.4, 35.0, 0.7), (ox + 2.0, 48.0, 0.8),
                            (ox - 4.0, 28.4, 0.7)):
            Ell(bx, by, r, r).draw(m, fill=lit(BEER, 2.0))
        # its thick glass foot, and the glass's wall at its right, lighter than the beer behind it
        Poly([(ox - 14.0, foot - 5.2), (ox + 12.0, foot - 5.2), (ox + 12.0, foot + 2.0), (ox - 14.0, foot + 2.0)]).draw(
            m, fill=GLASS)
        Poly([(ox - 14.0, foot - 5.6), (ox + 12.0, foot - 5.6), (ox + 12.0, foot - 4.6), (ox - 14.0, foot - 4.6)]).draw(
            m, fill=shade(GLASS, 1.4))
        Poly([(ox - 14.0, foot - 2.4), (ox + 12.0, foot - 2.4), (ox + 12.0, foot + 2.0), (ox - 14.0, foot + 2.0)]).draw(
            m, fill=shade(GLASS, 0.6))
        Poly([(ox - 14.0, top), (ox - 11.4, top), (ox - 10.2, foot), (ox - 14.0, foot)]).draw(m, fill=lit(GLASS, 0.3))
        Poly([(ox + 7.8, top), (ox + 12.0, top), (ox + 12.0, foot), (ox + 6.6, foot)]).draw(m, fill=shade(GLASS, 0.5))
        Poly([(ox + 10.0, top), (ox + 12.0, top), (ox + 12.0, foot), (ox + 8.6, foot)]).draw(m, fill=shade(GLASS, 1.2))
        # the shine down the glass on the side of the light
        gloss(m, [(ox - 10.2, top + 4.0), (ox - 9.2, foot - 8.4)], 2.4, WHITE)
        gloss(m, [(ox - 6.6, foot - 3.6), (ox + 2.0, foot - 3.6)], 0.9, WHITE)
    form(d, body, BEER, sh=(3.2, 0.0), tone=shade(BEER, 1.35), bounce=None, rim=None, shine=inside, lw=1.0)
    # the head: foam heaped over the rim, runs of it down the front
    head = [Ell(ox - 9.4, top - 1.8, 6.6, 5.8), Ell(ox - 1.8, top - 5.2, 7.8, 7.0), Ell(ox + 6.8, top - 2.6, 6.4, 5.6),
            Ell(ox + 1.0, top + 0.8, 9.6, 4.4), Ell(ox - 11.6, top + 4.6, 3.0, 5.4), Ell(ox + 4.6, top + 3.6, 2.2, 3.6),
            Ell(ox - 4.4, top - 9.6, 3.4, 3.0)]

    def froth(m):
        # bubbles in it, and the light on its crown
        for (bx, by, r) in ((ox + 4.4, top - 1.2, 1.2), (ox - 8.0, top + 0.6, 0.9), (ox + 8.2, top - 4.2, 0.8),
                            (ox - 1.0, top - 1.4, 0.7), (ox - 11.0, top + 6.6, 0.8)):
            Ell(bx, by, r, r).draw(m, fill=FOAM_SHADE)
            Ell(bx - r * 0.3, by - r * 0.3, r * 0.35, r * 0.35).draw(m, fill=WHITE)
        Ell(ox - 4.4, top - 9.4, 2.4, 1.6).draw(m, fill=WHITE)
        Ell(ox - 9.8, top - 3.6, 2.2, 1.4).draw(m, fill=WHITE)
    form(d, head, FOAM, sh=(1.8, 2.0), tone=FOAM_SHADE, bounce=(0.8, 0.8), bounce_tone=mix(FOAM_SHADE, FOAM, 0.5),
         rim=None, shine=froth, lw=0.75)


# ---------------------------------------------------------------------------
# The twinkle
# ---------------------------------------------------------------------------

def twinkle(d):
    """A four-pointed glint, its sides drawn in to needle points, white, a shorter cross of rays
    between them and a thin line round it so that it shows on snow: the renderer tints it its item's
    colour, and turns and sizes it as it comes and goes."""
    rad = 21.5
    small = Poly([p for i in range(4) for p in (
        (CX + 9.0 * math.cos(math.radians(-45 + i * 90)), CY + 9.0 * math.sin(math.radians(-45 + i * 90))),
        (CX + 2.2 * math.cos(math.radians(i * 90)), CY + 2.2 * math.sin(math.radians(i * 90))))])
    pts = []
    for i in range(4):
        a = math.radians(-90 + i * 90)
        pts.append((CX + rad * math.cos(a), CY + rad * math.sin(a)))
        for t in (0.3, 0.55):
            # the side drawn in: a curve from this point to the next, close to the middle
            b = math.radians(-90 + i * 90 + 90 * t)
            r = rad * (0.42 - 0.17 * math.sin(math.pi * t))
            pts.append((CX + r * math.cos(b), CY + r * math.sin(b)))
    line = (92, 104, 148)
    small.draw(d, fill=WHITE, outline=line, width=0.6)
    Poly(pts).draw(d, fill=WHITE, outline=line, width=0.7)
    Ell(CX, CY, 3.0, 3.0).draw(d, fill=WHITE)


# ---------------------------------------------------------------------------
# The atlas
# ---------------------------------------------------------------------------

def cells():
    """(index, draw function) for every cell that holds something."""
    out = [(GEM + f, (lambda d, f=f: gem(d, f))) for f in range(GEM_FRAMES)]
    out += [(HEART, heart), (STAR, star), (SHIELD, shield), (FENCE, fence), (TWINKLE, twinkle)]
    out += [(COIN, coin), (CHEST, chest), (CHEST_OPEN, chest_open)]
    out += [(BLOOD_DROP, blood_drop), (CROSS, cross), (ARROW, arrow)]
    return out


def render_cell(fn, contour=True):
    img = Image.new("RGBA", (CELL * SS, CELL * SS), CLEAR)
    fn(ItemDraw(ImageDraw.Draw(img), CELL * SS // UNITS, img))
    cell = img.resize((CELL, CELL), Image.LANCZOS)
    # the characters' own finish: a ring a shade darker than the edge it borders
    return add_contour(cell) if contour else cell


MARGIN = 6          # texels of every cell's edge nothing may be drawn in (ItemSpritesTest)


def check(i, cell):
    """What the renderer counts on: an item's art is centred on its cell's middle, which is what it
    is turned and swollen about and what floats over the item's shadow, and stays clear of the
    cell's edge, where the texture's halvings would mix it with its neighbour's."""
    box = cell.getchannel("A").point(lambda v: 255 if v > 16 else 0).getbbox()
    assert box is not None, "cell %d is empty" % i
    mx, my = (box[0] + box[2]) / 2.0, (box[1] + box[3]) / 2.0
    assert abs(mx - CELL / 2.0) <= 2.0 and abs(my - CELL / 2.0) <= 2.0, \
        "cell %d's art is centred on (%.1f, %.1f), not its cell's middle" % (i, mx, my)
    assert box[0] >= MARGIN and box[1] >= MARGIN and box[2] <= CELL - MARGIN and box[3] <= CELL - MARGIN, \
        "cell %d's art %r runs into its cell's margin" % (i, box)


def build_atlas():
    atlas = Image.new("RGBA", (COLS * CELL, ROWS * CELL), CLEAR)
    for (i, fn) in cells():
        cell = render_cell(fn, contour=(i != TWINKLE))
        check(i, cell)
        atlas.paste(cell, ((i % COLS) * CELL, (i // COLS) * CELL))
    return atlas


def tavern_cells():
    """(index, draw function) for every cell of the tavern's atlas."""
    return [(MUG, beer_mug)]


def build_tavern_atlas():
    atlas = Image.new("RGBA", (TAVERN_COLS * CELL, TAVERN_ROWS * CELL), CLEAR)
    for (i, fn) in tavern_cells():
        cell = render_cell(fn)
        check(i, cell)
        atlas.paste(cell, ((i % TAVERN_COLS) * CELL, (i // TAVERN_COLS) * CELL))
    return atlas


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--out", help="directory to write items.png to (default: sprites/)")
    args = ap.parse_args()
    out = args.out or os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "sprites")
    os.makedirs(out, exist_ok=True)
    atlas = build_atlas()
    p = os.path.join(out, "items.png")
    atlas.save(p, optimize=True)
    print(f"Generated {p} ({atlas.width}x{atlas.height}, {len(cells())} cells)")
    tavern = build_tavern_atlas()
    p = os.path.join(out, "tavern.png")
    tavern.save(p, optimize=True)
    print(f"Generated {p} ({tavern.width}x{tavern.height}, {len(tavern_cells())} cells)")


if __name__ == "__main__":
    main()
