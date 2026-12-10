"""A kit for the MMO's mobs that lay their poses out themselves (scripts/SPRITES.md, *The mobs*, *A mob's own
poses*). Everything here draws through `sprite_base`'s ScaledDraw in a character's 64-unit space, and nothing in
`sprite_base` is changed by it, so no sheet that doesn't import it moves.

- `Gait`: what a column of the sheet is, read once (`g = Gait(frame)`): the walk's stride (`g.step`, -1 to 1, and
  `g.passing`, the frame between two strides, which is drawn higher), the breath (`g.breath`, `g.t`), the attack
  (`g.ready`, `g.strike`) and `g.k(stand, idle_in, idle_peak, ready, strike)`, a value for each pose.
- `mass`: a part as one cel-shaded mass, several shapes with one line round them: its flat colour, a hard shadow
  band down and right, a rim of light up and left, patches clipped to it and shaded in its band, a gloss on what is
  round. The wildlife's and the pets' look, at a character's weights.
- `spline`, `oval`, `frame_at`: outlines through points (Catmull-Rom), a turned ellipse, a body's own frame to lay
  its points out in (leaned, turned, mirrored for the facing).
- `bead`, `brow`, `fang`: a beast's small eye (no roster eyes on a mob), a brow drawn down to the middle (a mob
  that scowls), a tooth with no line (a lined tooth this small is all line).
- `streaks`, `snap`, `dust`: what a strike leaves in the air: speed strokes behind a lunge, a bite closing, dust
  where a blow lands.
"""

import math

from PIL import Image, ImageChops, ImageFilter

from sprite_base import (CLEAR, TOOTH, Ell, Poly, burst, ink, lit, mix, pose, shade, stroke, xform)

LW = 1.3            # a mass's line, in units: bolder than the kit's `cel` and `blob` (1.0), which at the size a mob is
                    # seen left its masses outlined thinner than its contour ring
TONE = 1.25         # how many cel steps darker a mass's shadow band is than its colour (sprite_base's `shade` steps)


class Gait(object):
    """What the column being drawn is, for a function that draws its poses itself (asking says so: see
    sprite_base, *Poses*). `frame` is the walk's own frame the draw function is handed."""

    def __init__(self, frame):
        self.p = p = pose()
        self.kind = p.kind
        self.frame = frame if p.kind == "walk" else 0
        self.walking = p.kind == "walk" and frame != 0
        self.step = (0.0, 1.0, 0.0, -1.0)[self.frame]          # stride: one way, passing, the other
        self.passing = self.frame == 2
        self.breath = p.breath
        self.t = p.t if p.kind == "idle" else 0
        self.idle = p.kind == "idle"
        self.ready = p.kind == "ready"
        self.strike = p.kind == "strike"
        self.acting = self.ready or self.strike
        self.standing = p.kind == "walk" and frame == 0

    def k(self, stand=0.0, idle_in=None, idle_peak=None, ready=None, strike=None, walk=None):
        """One value for each pose: standing, idle's first step and its peak (between standing and the peak if
        not given), drawn back, the blow; and walking (`walk`, or standing's)."""
        if idle_peak is None:
            idle_peak = stand
        if idle_in is None:
            idle_in = (stand + idle_peak) / 2.0
        if self.ready:
            return stand if ready is None else ready
        if self.strike:
            return stand if strike is None else strike
        if self.idle:
            return idle_in if self.t == 1 else idle_peak
        if self.walking and walk is not None:
            return walk
        return stand


def spline(pts, closed=True, n=6):
    """Points along a smooth curve through every one of `pts` (Catmull-Rom), `n` to a span: an outline that
    reaches its points, where `bez` cuts its corners."""
    m = len(pts)
    out = []
    spans = m if closed else m - 1
    for i in range(spans):
        p0 = pts[(i - 1) % m] if closed else pts[max(0, i - 1)]
        p1, p2 = pts[i], pts[(i + 1) % m]
        p3 = pts[(i + 2) % m] if closed else pts[min(m - 1, i + 2)]
        for j in range(n):
            t = j / float(n)
            t2, t3 = t * t, t * t * t
            out.append(tuple(0.5 * ((2 * p1[k]) + (-p0[k] + p2[k]) * t + (2 * p0[k] - 5 * p1[k] + 4 * p2[k] - p3[k]) * t2
                                    + (-p0[k] + 3 * p1[k] - 3 * p2[k] + p3[k]) * t3) for k in (0, 1)))
    if not closed:
        out.append(pts[-1])
    return out


def oval(cx, cy, rx, ry, deg=0.0, n=28):
    """An ellipse turned `deg` degrees about its middle, as a polygon's points."""
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    pts = []
    for i in range(n):
        t = 2.0 * math.pi * i / n
        x, y = rx * math.cos(t), ry * math.sin(t)
        pts.append((cx + x * c - y * s, cy + x * s + y * c))
    return pts


def frame_at(px, py, ang=0.0, d=1.0, k=1.0):
    """A body's own frame: local points (u forward, v down, from the pivot (px, py)) to the page, `u` mirrored
    for the facing (`d` -1 walking left), scaled by `k` and turned `ang` degrees about the pivot (positive tips
    the front down when `d` is 1; pass `d * ang` to tip the same way in both profiles)."""

    def at(pts):
        return xform([(u * d * k, v * k) for (u, v) in pts], px, py, ang)

    return at


def lock(x, y, dx, dy, w, bend=0.3):
    """A lock of fur, a feather's tip, a straw, a flame's tongue: rooted at (x, y), `w` either side of its root,
    its point at (x + dx, y + dy), its leading edge bowed out by `bend` of its width. Points, so a body's frame can
    lay them out (`frame_at`); one of a mass's shapes, so the mass's edge is ragged and its line unbroken."""
    ln = math.hypot(dx, dy) or 1.0
    nx, ny = -dy / ln, dx / ln
    return [(x + nx * w, y + ny * w), (x + dx * 0.5 + nx * w * (0.55 + bend), y + dy * 0.5 + ny * w * (0.55 + bend)),
            (x + dx, y + dy), (x + dx * 0.45 - nx * w * 0.35, y + dy * 0.45 - ny * w * 0.35), (x - nx * w, y - ny * w)]


def _ring(layer, colour, lw):
    """The line round a layer's whole silhouette, inside its edge (worked out on the alpha, so several shapes
    drawn as one mass have one line round them and none across their seams)."""
    img = layer._img
    a = img.getchannel("A")
    box = a.getbbox()
    if box is None:
        return
    k = max(1, int(round(lw * layer._s)))
    pad = k + 2
    box = (max(0, box[0] - pad), max(0, box[1] - pad), min(img.width, box[2] + pad), min(img.height, box[3] + pad))
    sub = a.crop(box)
    ring = ImageChops.subtract(sub, sub.filter(ImageFilter.MinFilter(2 * k + 1)))
    img.paste(Image.new("RGBA", (box[2] - box[0], box[3] - box[1]), tuple(colour) + (255,)), box[:2], ring)


def mass(d, shapes, col, patches=(), sh=(2.0, 2.0), hi=(1.2, 1.2), lw=LW, tone=None, hi_tone=None, gloss=None,
         line=True, line_col=None):
    """A part of a mob drawn as one mass: `shapes` (a shape or a list, drawn as one) in its flat colour, its
    shadow band down and right (what the mass less itself pushed `sh` toward the light leaves), a rim of light up
    and left `hi` deep (None for none), `patches` clipped to it, each (shape, colour) or (shape, colour, its own
    shadow tone), shaded in the band, a soft `gloss` (x, y, rx, ry) and one line round it all in its own hue."""
    if not isinstance(shapes, (list, tuple)):
        shapes = [shapes]
    m = d.sub()
    for s in shapes:
        s.draw(m, fill=col)
    band = None
    if sh:
        band = d.sub()
        for s in shapes:
            s.draw(band, fill=(255, 255, 255))
        for s in shapes:
            s.shift(-sh[0], -sh[1]).draw(band, fill=CLEAR)
        t = d.sub()
        for s in shapes:
            s.draw(t, fill=tone or shade(col, TONE))
        m.merge(t, clip=band)
    if hi:
        h = d.sub()
        for s in shapes:
            s.draw(h, fill=hi_tone or lit(col, 0.9))
        for s in shapes:
            s.shift(hi[0], hi[1]).draw(h, fill=CLEAR)
        m.merge(h, clip=m)
    for patch in patches:
        p, pc = patch[0], patch[1]
        layer = d.sub()
        p.draw(layer, fill=pc)
        if band is not None:
            dk = d.sub()
            p.draw(dk, fill=patch[2] if len(patch) > 2 else shade(pc, TONE))
            layer.merge(dk, clip=band)
        m.merge(layer, clip=m)
    if gloss:
        gx, gy, grx, gry = gloss
        g = d.sub()
        Ell(gx, gy, grx, gry).draw(g, fill=lit(col, 1.8) + (150,))
        m.merge(g, clip=m)
    if line:
        _ring(m, line_col or ink(col), lw)
    d.merge(m)


def bead(d, x, y, r, col=(40, 26, 36), ring=None, glint=(255, 255, 255), squash=1.0):
    """A beast's eye: a small round bead (no white, no lashes: the roster's eye is a player's), `ring` a coloured
    rim round it (a goose's orange, a rat's red), a catchlight up and left."""
    if ring:
        Ell(x, y, r + 0.55, (r + 0.55) * squash).draw(d, fill=ring)
    Ell(x, y, r, r * squash).draw(d, fill=col)
    if glint:
        Ell(x - r * 0.34, y - r * 0.36 * squash, r * 0.42, r * 0.42).draw(d, fill=glint)


def brow(d, x0, y0, x1, y1, w0=1.3, w1=0.5, col=(40, 26, 36)):
    """A brow from (x0, y0), its heavy end (`w0` either side), to (x1, y1), its point. Drawn down toward the
    middle of the face it is a scowl; level it is worry."""
    dx, dy = x1 - x0, y1 - y0
    ln = math.hypot(dx, dy) or 1.0
    nx, ny = -dy / ln, dx / ln
    Poly([(x0 + nx * w0, y0 + ny * w0), (x0 + dx * 0.55 + nx * (w0 + w1) * 0.6, y0 + dy * 0.55 + ny * (w0 + w1) * 0.6),
          (x1, y1), (x0 + dx * 0.5 - nx * w1 * 0.5, y0 + dy * 0.5 - ny * w1 * 0.5), (x0 - nx * w0 * 0.6, y0 - ny * w0 * 0.6)]).draw(
        d, fill=col)


def fang(d, x, y, dx, dy, w=0.8, col=TOOTH):
    """A tooth from its root at (x, y) to its point (x + dx, y + dy), `w` either side at the root, unlined."""
    ln = math.hypot(dx, dy) or 1.0
    nx, ny = -dy / ln * w, dx / ln * w
    Poly([(x + nx, y + ny), (x + dx, y + dy), (x - nx, y - ny)]).draw(d, fill=col)


def streaks(d, x, y, ang, length=5.0, n=3, gap=2.2, col=(255, 255, 255), rim=None, w=0.9):
    """Speed strokes trailing a lunge: `n` short strokes back from (x, y) along `ang` (the way the thing
    went, degrees, 0 to the right, 90 down), side by side `gap` apart, the middle one longest; each on a
    rim of a deeper tone so it holds on pale ground."""
    a = math.radians(ang)
    ca, sa = math.cos(a), math.sin(a)
    nx, ny = -sa, ca
    rim = rim or shade(col, 2.4)
    for i in range(n):
        o = (i - (n - 1) / 2.0) * gap
        ln = length * (1.0 if i == (n - 1) // 2 else 0.68)
        x0, y0 = x + nx * o - ca * 1.0, y + ny * o - sa * 1.0
        pts = [(x0, y0), (x0 - ca * ln, y0 - sa * ln)]
        stroke(d, pts, w + 0.8, rim)
        stroke(d, pts, w, col)


def snap(d, x, y, ang, r=4.0, col=(255, 250, 236), rim=None, strength=0.95, lines=False):
    """A bite closing at (x, y), the jaws having come along `ang`: a flash, and with `lines` two curved marks
    either side of it bowed back toward the biter, like the lines of a cartoon chomp (under a radius of about
    four they are a smudge at the game's size: the open jaws say bite)."""
    burst(d, x, y, r, col, points=5, rot=ang + 18.0, strength=strength, rim=rim, fat=1.3)
    if not lines:
        return
    a = math.radians(ang)
    ca, sa = math.cos(a), math.sin(a)
    nx, ny = -sa, ca
    rim = rim or shade(col, 3.0)
    for s in (-1, 1):
        cxm, cym = x + nx * s * (r + 1.2) - ca * 0.6, y + ny * s * (r + 1.2) - sa * 0.6
        pts = [(cxm - ca * 1.8 - nx * s * 0.9, cym - sa * 1.8 - ny * s * 0.9), (cxm, cym),
               (cxm + ca * 1.8 - nx * s * 0.9, cym + sa * 1.8 - ny * s * 0.9)]
        stroke(d, pts, 1.7, rim)
        stroke(d, pts, 0.9, col)


def dust(d, x, y, k=1.0, col=(226, 214, 190), rim=None, spread=1.0):
    """Dust kicked up where a blow or a foot lands at (x, y): a low bank of round puffs either side of it, lined
    in a deeper tone so it holds on pale ground, and two chips flying."""
    rim = rim or shade(col, 1.8)
    layer = d.sub()
    puffs = ((-5.2, -0.6, 2.2), (-2.4, -1.8, 2.8), (1.0, -2.0, 3.0), (4.4, -1.0, 2.4), (6.6, 0.0, 1.6))
    for (u, v, r) in puffs:
        Ell(x + u * k * spread, y + v * k, (r + 0.6) * k, (r + 0.6) * k * 0.82).draw(layer, fill=rim + (220,))
    for (u, v, r) in puffs:
        Ell(x + u * k * spread, y + v * k, r * k, r * k * 0.82).draw(layer, fill=col + (235,))
    for (u, v, r) in puffs[1:4]:
        Ell(x + (u - 0.6) * k * spread, y + (v - 0.7) * k, r * 0.5 * k, r * 0.4 * k).draw(layer, fill=lit(col, 0.8) + (235,))
    d.merge(layer)
    for (u, v) in ((-7.6, -4.6), (8.2, -3.8)):
        Ell(x + u * k * spread, y + v * k, 0.9 * k, 0.8 * k).draw(d, fill=rim)


__all__ = ["Gait", "LW", "spline", "oval", "frame_at", "lock", "mass", "bead", "brow", "fang", "streaks", "snap", "dust",
           "mix", "ink", "lit", "shade"]
