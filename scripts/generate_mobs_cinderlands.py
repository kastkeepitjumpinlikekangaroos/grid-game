#!/usr/bin/env python3
"""The mobs of the Cinderlands' sub-areas (design/mmo.md, *Mobs*): one for each of its lands besides the
zone's first, which is in generate_mobs_north.py, _middle.py or _south.py.

A mob is a character nobody plays (common/model/roster/Mobs.scala): it has a sheet as every
character has, four facings by four frames, drawn with the same kit and held to the same rules
(scripts/SPRITES.md), and is read at a glance as a creature of its ground and not as a player.

Four here, the Magma Brute's neighbours (generate_mobs_south.py), each made to hold on the volcano's
scorched rock and grey ash: a dull mid-dark ground on which hot colours and pale things stand, and
on which a dark thing needs something glowing in it and a light rim:

- the Salamander, of the lava fields, quick and light: a fire salamander, low and long, glossy
  black with big orange-yellow blotches down its back, sides and tail and an orange underside, a
  broad flat head with two glowing yellow eyes on top of it, splayed legs ending in round orange
  toes, its tail curled up over its rump, embers rising off its spine. Seen from above when it
  comes at the camera or goes from it, as a lizard is;
- the Ash Hound, of the burnt forest, quick and light: a gaunt hound of charcoal lined pale, as if
  in ash, with ash along its back, a greyhound's deep chest and tucked waist on long thin legs, its
  ribs three cracks of glowing ember, a long narrow head with small laid-back ears, an ember of an
  eye and a glowing maw with fangs, a mane of small flames down its neck and a flame for a tail
  that trails smoke. One head, and nothing shaggy on it (the roster's Wolf, Fenrir and Cerberus are);
- the Cinder Imp, of the ash dunes, quick and light, which throws embers: a pot-bellied imp two
  thirds of a character high, crimson with a paler belly, a big head with two small black horns and
  bat ears, yellow slit eyes and a wide grin of teeth, stubby legs, a black ridge of spines down its
  back, a pointed tail with a flame at its tip, and its right hand held out with a glowing ember
  over it;
- the Glasshorn, of the glass flats, slow and heavy: a rhinoceros of volcanic glass as long as its
  tile, a low head under one great horn of violet glass, a body of overlapping plates of black
  obsidian (a purple and teal sheen where the light takes them, pale along their sharp edges) with
  magma glowing in the seams between them and in its eyes, short pillar legs.

None has the roster's big eye (`ms_eye`): two yellow beads with a slit, an ember under a brow, two
slanted yellow slits, a light in a socket of glass.

    python3 scripts/generate_mobs_cinderlands.py      # -> sprites/mob_*.png for these (run from the repo's root)
    python3 scripts/generate_mobs.py            # every mob
"""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from sprite_base import (
    TOOTH, Ell, Limb, Poly, arc_pts, bez as _bez, blob, cel, creature_setup as _setup, flame, generate_character, shade,
    stroke, xform,
)

# No bob from the kit, which lifts the feet with the body: each of these moves its body over feet
# that stay on the ground.
STILL = (0, 0, 0, 0)


class _Band(object):
    """A region for `blob` and `cel`: the band of a mass that a copy of it moved by `by` no longer
    covers. By (1.6, 1.6) it is the lit rim along the upper left; by (0, -1.6) the strip along its
    lower edge."""

    def __init__(self, shapes, by):
        self.shapes, self.by = shapes, by

    def draw(self, d, fill=None, outline=None, width=1):
        band = d.sub()
        for s in self.shapes:
            s.draw(band, fill=fill)
        for s in self.shapes:
            s.shift(self.by[0], self.by[1]).draw(band, fill=(0, 0, 0, 0))
        d.merge(band)


class _MarkShade(object):
    """A region: the shadow band of a mass (what a copy moved up and left by `sh` leaves
    uncovered) where it crosses `mark`."""

    def __init__(self, shapes, sh, mark):
        self.shapes, self.sh, self.mark = shapes, sh, mark

    def draw(self, d, fill=None, outline=None, width=1):
        band, clip = d.sub(), d.sub()
        for s in self.shapes:
            s.draw(band, fill=fill)
        for s in self.shapes:
            s.shift(-self.sh[0], -self.sh[1]).draw(band, fill=(0, 0, 0, 0))
        self.mark.draw(clip, fill=fill)
        d.merge(band, clip=clip)


class _Group(object):
    """A region made of several shapes: a coat's blotches, a row of cracks."""

    def __init__(self, shapes):
        self.shapes = shapes

    def draw(self, d, fill=None, outline=None, width=1):
        for s in self.shapes:
            s.draw(d, fill=fill)


def _marks(shapes, marks, sh=(1.2, 1.2)):
    """Regions for a mass of `shapes` shaded by `sh`: each (shape, colour) marking on it, and that
    colour's own shadow tone where the mass's shadow band crosses it (a region is laid flat over
    the shading, so a marking on the shadow side would otherwise come out unshaded)."""
    out = []
    for mark, col in marks:
        out += [(mark, col), (_MarkShade(shapes, sh, mark), shade(col))]
    return out


def _taper(n, w0, w1):
    """`n` half-widths from `w0` to `w1`, for a Limb that thins along its length."""
    return [w0 + (w1 - w0) * i / float(max(1, n - 1)) for i in range(n)]


def _curve(pts, n=4):
    """A smooth line through `pts` (a Catmull-Rom spline, `n` points to a span): a tail's curl, a
    horn's sweep, drawn through the places it has to pass."""
    p = [pts[0]] + list(pts) + [pts[-1]]
    out = []
    for i in range(1, len(p) - 2):
        p0, p1, p2, p3 = p[i - 1], p[i], p[i + 1], p[i + 2]
        for j in range(n):
            t = j / float(n)
            out.append(tuple(0.5 * (2.0 * p1[k] + (p2[k] - p0[k]) * t + (2.0 * p0[k] - 5.0 * p1[k] + 4.0 * p2[k] - p3[k]) * t * t
                                    + (3.0 * p1[k] - p0[k] - 3.0 * p2[k] + p3[k]) * t ** 3) for k in (0, 1)))
    out.append(tuple(pts[-1]))
    return out


def _blots(spots):
    """One region of an ellipse for each (x, y, rx, ry)."""
    return _Group([Ell(x, y, a, b, 12) for (x, y, a, b) in spots])


def _spike(root, tip, w):
    """A fang, a claw, a horn's point: a triangle `w` either side of `root`, its point at `tip`."""
    dx, dy = tip[0] - root[0], tip[1] - root[1]
    ln = math.hypot(dx, dy) or 1.0
    nx, ny = -dy / ln * w, dx / ln * w
    return Poly([(root[0] + nx, root[1] + ny), tip, (root[0] - nx, root[1] - ny)])


# What glows in all four: an ember's orange, the yellow at its heart, the red it cools to.
EMBER = (255, 150, 44)
EMBER_HOT = (255, 236, 130)
EMBER_DEEP = (214, 66, 34)


def _ember(draw, x, y, r):
    """A spark in the air: a hot dot ringed in the red it cools to, so it holds on any ground."""
    cel(draw, Ell(x, y, r, r, 10), EMBER, sh=None, line_color=EMBER_DEEP, lw=0.5)
    Ell(x - r * 0.1, y - r * 0.1, r * 0.5, r * 0.5, 8).draw(draw, fill=EMBER_HOT)


# ===================================================================
# SALAMANDER -- the lava fields' mob: a fire salamander, glossy black blotched orange-yellow, a
# broad flat head with yellow eyes on top, splayed legs with round toes, a curled tail
# ===================================================================

# Its ground is dark rock beside lava, and it is black: so the blotches are big (two fifths of
# it), its underside and its toes are orange, its eyes the brightest thing on it, and a pale gloss
# runs along every upper edge. Low and long in profile, its tail curled up over its rump to stay
# inside the tile. Coming at the camera and going from it, it is seen from above, as a lizard has
# to be: dead-on it would be a head with no animal behind it, and the blotched back is the animal.
SAL = (40, 36, 60)
SAL_FAR = (28, 25, 44)
SAL_GLOSS = (128, 130, 182)
SAL_SPOT = (255, 176, 36)
SAL_UNDER = (242, 108, 38)
SAL_EYE = (255, 240, 104)
SAL_PUPIL = (46, 26, 44)
SAL_TOE = (255, 158, 48)


def _sal_leg(draw, pts, toes, near=True, w=(2.9, 2.6, 2.2)):
    """A splayed leg along `pts`, ending in three round toes at the offsets `toes` from its foot."""
    fx, fy = pts[-1]
    for (tx, ty) in toes:
        cel(draw, Ell(fx + tx, fy + ty, 1.45, 1.4, 10), SAL_TOE if near else shade(SAL_TOE, 1.4), sh=None, lw=0.6)
    if near:
        cel(draw, Limb(pts, list(w)), SAL, sh=(0.6, 0.5), hi=(0.8, 0.8), hi_tone=SAL_GLOSS)
    else:
        cel(draw, Limb(pts, list(w)), SAL_FAR, sh=None)


def _sal_eye(draw, ex, ey, look=0.0, k=1.0):
    """A bead of yellow with an upright slit in it: a newt's eye, and the brightest thing on it."""
    cel(draw, Ell(ex, ey, 2.2 * k, 2.1 * k, 14), SAL_EYE, sh=None, line_color=SAL_FAR, lw=0.7)
    Ell(ex + look * 0.5, ey + 0.1, 0.7 * k, 1.45 * k, 10).draw(draw, fill=SAL_PUPIL)
    Ell(ex - 0.8 * k, ey - 0.8 * k, 0.5 * k, 0.5 * k, 8).draw(draw, fill=(255, 255, 255))


def _sal_coat(shapes, spots, under=True, sh=(1.2, 1.2)):
    """The regions of its skin: the gloss along the upper left, the orange underside, the blotches."""
    out = [(_Band(shapes, (1.0, 1.3)), SAL_GLOSS)]
    marks = [(_blots(spots), SAL_SPOT)]
    if under:
        marks.insert(0, (_Band(shapes, (0.0, -1.9)), SAL_UNDER))
    return out + _marks(shapes, marks, sh)


def _sal_embers(draw, x, y, at, flip=1.0):
    for (ex, ey, r) in at:
        _ember(draw, x + flip * ex, y + ey, r)


def _sal_side(draw, cx, base, d, step):
    # scuttling in profile: the belly just off the ground, the head as wide as the body and held
    # level, the legs out to the side in diagonal pairs, the tail curled up and forward
    out = abs(step)
    bx, by = cx - d * 0.6, base - 1.0 - out * 0.7
    wag = step * 0.8

    def leg(lx, phase, near):
        k = 1.0 if near else -1.0
        off, up = (0.0, 0.0) if near else (2.8, 1.1)
        sw = step * phase * k * 2.8
        lift = 1.3 if sw > 0 else 0.0
        x0 = bx + d * (lx + off)
        fx, fy = x0 + d * (2.2 + sw), base - 2.0 - up - lift
        toes = [(d * 2.4, -1.0), (d * 2.8, 0.6), (d * 1.2, 1.4)]
        _sal_leg(draw, [(x0, by - 6.8), (x0 + d * (3.0 + sw * 0.4), by - 4.8 - up), (fx, fy)], toes, near)

    leg(8.0, 1.0, False)
    leg(-8.6, -1.0, False)
    hx, hy = bx + d * 15.4, by - 8.8
    tail = _curve([(bx - d * 9.0, by - 7.4), (bx - d * 15.4, by - 6.4), (bx - d * 19.4, by - 8.8), (bx - d * 20.0, by - 13.6 - wag * 0.5),
                   (bx - d * 17.2, by - 17.6 - wag), (bx - d * 13.6, by - 17.0 - wag), (bx - d * 13.0, by - 14.6 - wag)], 4)
    shapes = [Limb(tail, _taper(len(tail), 4.0, 0.9)),
              Limb([(bx - d * 11.0, by - 7.6), (bx - d * 4.0, by - 8.5), (bx + d * 5.0, by - 8.5), (bx + d * 11.0, by - 8.4)], [4.2, 5.1, 5.1, 4.5], cap0=True),
              Ell(hx, hy, 7.0, 4.6), Ell(hx + d * 3.6, hy + 0.7, 4.6, 3.5), Ell(hx + d * 0.2, hy - 3.7, 3.0, 2.8)]
    spots = [(bx - d * 9.0, by - 10.6, 2.6, 1.8), (bx - d * 2.0, by - 11.0, 3.0, 2.0), (bx + d * 5.4, by - 10.8, 2.6, 1.8),
             (bx - d * 5.4, by - 6.2, 2.3, 1.5), (bx + d * 2.0, by - 6.0, 2.5, 1.6),
             (hx - d * 4.0, hy - 1.6, 2.3, 1.6), (hx + d * 4.8, hy - 1.2, 1.7, 1.1),
             (bx - d * 15.6, by - 7.0, 2.3, 1.6), (bx - d * 20.2, by - 12.6 - wag * 0.4, 1.7, 2.2), (bx - d * 15.6, by - 17.8 - wag, 2.1, 1.4)]
    jaw = Poly([(hx - d * 6.0, hy + 1.6), (hx + d * 2.0, hy + 2.3), (hx + d * 9.0, hy + 1.2), (hx + d * 9.0, hy + 6.0), (hx - d * 6.0, hy + 6.0)])
    blob(draw, shapes, SAL, sh=(1.2, 1.2), regions=_sal_coat(shapes, spots) + _marks(shapes, [(jaw, SAL_UNDER)]))
    stroke(draw, [(hx - d * 4.6, hy + 1.5), (hx + d * 2.0, hy + 2.2), (hx + d * 7.6, hy + 1.3)], 0.7, SAL_FAR)
    Ell(hx + d * 6.4, hy - 0.8, 0.6, 0.5, 8).draw(draw, fill=SAL_GLOSS)
    _sal_eye(draw, hx + d * 0.8, hy - 3.9, d)
    leg(8.0, 1.0, True)
    leg(-8.6, -1.0, True)
    _sal_embers(draw, bx, base, {0.0: ((-6.0, -19.4, 1.4), (3.0, -24.0, 1.2), (8.6, -17.8, 1.1)),
                                 1.0: ((-5.0, -22.0, 1.3), (4.0, -19.4, 1.4), (9.4, -21.0, 1.0)),
                                 -1.0: ((-7.0, -24.4, 1.1), (2.0, -19.0, 1.4), (7.8, -23.4, 1.2))}[step], d)


def draw_mob_salamander(draw, ox, oy, direction, frame):
    d, back, base, cx, ph = _setup(ox, oy, direction, frame, bob=STILL)
    step = float(ph)
    if d:
        _sal_side(draw, cx, base, d, step)
        return
    # Coming at the camera and going from it, it is seen from above: the body a slow S that bends
    # the other way on each stride, the legs out either side (the fore ones reaching ahead, the hind
    # ones trailing), the tail swept round outside a hind foot.
    bend = step * 1.5
    if back:
        hip, mid, sh = (cx + bend * 0.5, base - 10.5), (cx - bend * 0.8, base - 15.5), (cx + bend * 0.4, base - 20.2)
        hx, hy = cx + bend * 0.6, base - 23.8
        for s in (-1, 1):
            fwd = step * s
            _sal_leg(draw, [(sh[0] + s * 4.6, sh[1] + 0.4), (sh[0] + s * 9.8, sh[1] + 0.8 - fwd * 0.8), (cx + s * 12.4, base - 23.4 - fwd * 1.8)],
                     [(s * 2.3, 0.4), (s * 1.8, -1.6), (s * 0.2, -2.3)], w=(2.8, 2.5, 2.1))
        head = [Ell(hx, hy, 7.4, 4.5), Ell(hx, hy - 2.5, 5.0, 3.4)]
        for s in (-1, 1):
            head.append(Ell(hx + s * 5.5, hy + 0.5, 2.7, 2.5))
        blob(draw, head, SAL, sh=(1.2, 1.2), regions=_sal_coat(head, [(hx - 2.8, hy - 1.4, 2.1, 1.5), (hx + 2.8, hy - 1.4, 2.1, 1.5)], under=False))
        for s in (-1, 1):
            Ell(hx + s * 6.8, hy - 0.2, 1.0, 1.5, 8).draw(draw, fill=SAL_EYE)
        for s in (-1, 1):
            fwd = -step * s
            _sal_leg(draw, [(hip[0] + s * 4.6, hip[1] - 0.2), (hip[0] + s * 10.4, hip[1] - 2.6 - fwd * 0.8), (cx + s * 13.2, base - 11.4 - fwd * 1.6)],
                     [(s * 2.3, -0.5), (s * 2.0, 1.5), (s * 0.3, 2.2)])
        tail = _curve([hip, (hip[0] - 0.4, base - 6.6), (cx + 3.6, base - 3.8), (cx + 10.5, base - 3.0), (cx + 16.5 + bend * 0.5, base - 4.6),
                       (cx + 19.6 + bend * 0.6, base - 9.0), (cx + 19.4 + bend * 0.6, base - 13.4)], 4)
        shapes = [Limb([hip, mid, sh], [6.6, 7.4, 6.2], cap0=True), Limb(tail, _taper(len(tail), 4.4, 0.9))]
        spots = [(sh[0] - 2.6, base - 18.8, 2.4, 1.9), (mid[0] + 2.8, base - 15.4, 2.7, 2.0), (hip[0] - 2.2, base - 11.8, 2.5, 1.9),
                 (hip[0], base - 6.8, 2.0, 1.6), (cx + 8.4, base - 3.1, 2.4, 1.3), (cx + 19.2 + bend * 0.6, base - 8.4, 1.3, 1.7)]
        blob(draw, shapes, SAL, sh=(1.3, 1.2), regions=_sal_coat(shapes, spots, under=False, sh=(1.3, 1.2)))
        _sal_embers(draw, cx, base, {0.0: ((-9.4, -28.6, 1.4), (9.6, -31.0, 1.1)), 1.0: ((-10.2, -31.0, 1.2), (10.4, -28.4, 1.4)),
                                     -1.0: ((-8.8, -33.0, 1.1), (9.0, -33.4, 1.2))}[step])
        return
    neck, mid, hip = (cx + bend * 0.3, base - 10.8), (cx - bend * 0.8, base - 15.4), (cx + bend * 0.5, base - 20.2)
    hx, hy = cx + bend * 0.2, base - 7.0
    for s in (-1, 1):
        fwd = -step * s
        _sal_leg(draw, [(hip[0] + s * 4.2, hip[1] + 0.4), (hip[0] + s * 9.8, hip[1] - 0.4 + fwd * 0.8), (cx + s * 12.5, base - 21.0 + fwd * 1.6)],
                 [(s * 2.3, 0.3), (s * 1.9, -1.6), (s * 0.2, -2.2)], w=(2.8, 2.5, 2.1))
    tail = _curve([hip, (hip[0] - 0.4, base - 24.2), (cx + 3.4, base - 27.6), (cx + 10.0, base - 28.6), (cx + 16.0 + bend * 0.5, base - 27.0),
                   (cx + 19.2 + bend * 0.6, base - 22.6), (cx + 19.0 + bend * 0.6, base - 18.2)], 4)
    shapes = [Limb(tail, _taper(len(tail), 4.4, 0.9)), Limb([neck, mid, hip], [6.2, 7.4, 6.2], cap0=True)]
    spots = [(mid[0] - 2.6, base - 17.8, 2.4, 1.9), (mid[0] + 2.8, base - 14.6, 2.6, 2.0), (hip[0] - 0.4, base - 21.6, 2.2, 1.7),
             (cx + 1.4, base - 26.2, 1.9, 1.5), (cx + 9.6, base - 28.8, 2.3, 1.3), (cx + 18.8 + bend * 0.6, base - 23.4, 1.3, 1.7)]
    blob(draw, shapes, SAL, sh=(1.3, 1.2), regions=_sal_coat(shapes, spots, under=False, sh=(1.3, 1.2)))
    for s in (-1, 1):
        fwd = step * s
        _sal_leg(draw, [(neck[0] + s * 5.0, neck[1] - 0.6), (neck[0] + s * 11.0, neck[1] - 1.2 + fwd * 0.8), (cx + s * 13.6, base - 6.2 + fwd * 1.8)],
                 [(s * 2.3, -0.5), (s * 2.0, 1.5), (s * 0.3, 2.3)])
    head = [Ell(hx, hy, 9.0, 5.4), Ell(hx, hy + 2.7, 6.4, 3.9)]
    for s in (-1, 1):
        head.append(Ell(hx + s * 5.9, hy - 4.1, 3.0, 2.8))
    blob(draw, head, SAL, sh=(1.2, 1.2), regions=_sal_coat(head, [(hx, hy - 2.4, 2.5, 1.6)]))
    for s in (-1, 1):
        Ell(hx + s * 2.3, hy + 2.5, 0.6, 0.5, 8).draw(draw, fill=SAL_GLOSS)
        _sal_eye(draw, hx + s * 5.9, hy - 4.0, 0.0, 1.05)
    _sal_embers(draw, cx, base, {0.0: ((-9.6, -24.6, 1.4), (-4.4, -29.6, 1.1)), 1.0: ((-10.4, -27.4, 1.3), (-5.2, -26.0, 1.4)),
                                 -1.0: ((-9.0, -30.0, 1.1), (-4.0, -32.4, 1.2))}[step])


# ===================================================================
# ASH HOUND -- the burnt forest's mob: a gaunt hound of charcoal dusted with ash, its ribs cracks of
# ember, a mane of small flames, a tail of flame and smoke, a glowing maw
# ===================================================================

# Charcoal on scorched rock is a dark thing on a dull one, so it is drawn darker than its ground
# and lined pale, as if in ash, with ash lying along every upper edge; what is seen first is what
# burns: three ribs of ember down each flank, the eye, the open maw, the flames along its neck. A
# greyhound's build, to be none of the roster's dogs: a deep narrow chest, a waist tucked up to
# nothing, long thin legs, a long narrow head with small ears laid back, and not a tuft on it (the
# Wolf is ruffed, Fenrir a mass of black shag, Cerberus three heads on a mastiff's body). It
# gallops: stretched out flat on one stride and gathered under itself on the other.
HND = (58, 54, 72)
HND_FAR = (42, 39, 56)
HND_LINE = (150, 142, 158)
HND_FAR_LINE = (104, 98, 116)
HND_ASH = (200, 192, 194)
HND_NOSE = (28, 24, 38)
SMOKE = (214, 208, 222)
SMOKE_DK = (146, 138, 164)
SMOKE_LINE = (100, 92, 122)


def _crack(draw, pts, w=1.5):
    """A crack with ember in it: wide enough to be a mark at game size, hot down its middle."""
    stroke(draw, pts, w + 0.9, EMBER_DEEP)
    stroke(draw, pts, w, EMBER)
    stroke(draw, pts, w * 0.4, EMBER_HOT)


def _smoke(draw, puffs):
    """Smoke: the first of `puffs` a little cloud of three lobes, the rest round wisps that have let
    go of it. (A row of round puffs one size after another was a chain of beads on a tail.)"""
    shapes = []
    for i, (x, y, r) in enumerate(puffs):
        shapes.append(Ell(x, y, r, r * 0.9, 14))
        if i == 0:
            shapes += [Ell(x - r * 0.85, y + r * 0.4, r * 0.62, r * 0.56, 12), Ell(x + r * 0.8, y + r * 0.35, r * 0.6, r * 0.54, 12)]
    blob(draw, shapes, SMOKE, sh=(0.8, 0.9), tone=SMOKE_DK, line_color=SMOKE_LINE, lw=0.7)


def _hnd_coat(shapes):
    return [(_Band(shapes, (1.1, 1.5)), HND_ASH)]


def _hnd_eye(draw, ex, ey, side, k=1.0):
    """An ember for an eye, under a brow that comes down toward the muzzle (`side` is the way the
    muzzle is from it)."""
    cel(draw, Ell(ex, ey, 1.7 * k, 1.35 * k, 12), EMBER, sh=None, line_color=EMBER_DEEP, lw=0.5)
    Ell(ex + side * 0.2, ey, 0.8 * k, 0.7 * k, 8).draw(draw, fill=EMBER_HOT)
    Poly([(ex + side * 2.6 * k, ey - 0.5 * k), (ex - side * 2.4 * k, ey - 2.4 * k), (ex - side * 2.2 * k, ey - 3.3 * k), (ex + side * 2.9 * k, ey - 1.5 * k)]).draw(
        draw, fill=HND_NOSE)


# The gallop in profile, each leg as its joints from the middle of the body (the last is the paw,
# measured from the ground): standing, stretched out, gathered.
_HND_FORE = {0.0: ((7.0, -11.5), (7.6, -6.2), (7.2, -1.6)), 1.0: ((7.4, -11.5), (11.6, -7.4), (15.6, -3.6)), -1.0: ((6.6, -11.5), (5.6, -6.0), (2.2, -2.8))}
_HND_HIND = {0.0: ((-9.4, -13.5), (-6.8, -9.0), (-11.6, -5.6), (-10.0, -1.6)), 1.0: ((-9.8, -13.5), (-11.0, -9.4), (-16.0, -7.0), (-19.0, -3.6)),
             -1.0: ((-9.0, -13.5), (-4.6, -9.4), (-6.6, -5.0), (-2.8, -1.6))}


def _hnd_side(draw, cx, base, d, step):
    bx = cx - d * 0.5
    by = base + {0.0: 0.0, 1.0: 0.9, -1.0: -1.0}[step]
    run = max(0.0, step)

    def at(u, v):
        return (bx + d * u, by + v)

    def leg(tbl, near):
        off, up = (0.0, 0.0) if near else (2.0, 0.9)
        joints = tbl[step]
        pts = [(bx + d * (x + off), (base if i == len(joints) - 1 else by) + y - up) for i, (x, y) in enumerate(joints)]
        px, py = pts[-1]
        w = [3.6, 2.5, 1.9, 1.7] if len(pts) == 4 else [2.6, 2.0, 1.7]
        blob(draw, [Limb(pts, w), Ell(px + d * 0.9, py + 0.2, 2.3, 1.5, 12)], HND if near else HND_FAR, sh=(0.6, 0.4),
             line_color=HND_LINE if near else HND_FAR_LINE, lw=0.8)

    # the tail: a stub, a flame on it, and the smoke it leaves, which streams out behind on the stretch
    tx, ty = at(-15.8, -19.6 + run * 1.0)
    _smoke(draw, [(tx - d * (2.8 + run * 1.2), ty - 10.4 + run * 2.8, 2.3), (tx - d * (5.0 + run * 1.2), ty - 14.4 + run * 4.2, 1.2)])
    cel(draw, Limb([at(-13.0, -17.2), (tx + d * 0.4, ty + 0.4)], [1.7, 1.4]), HND, sh=None, line_color=HND_LINE, lw=0.8)
    flame(draw, tx, ty + 0.6, 4.6, 7.4, sway=-d * (1.6 + run * 1.6) + step * 0.4, flip=d)
    leg(_HND_FORE, False)
    leg(_HND_HIND, False)
    # the mane: flames down the back of the neck, the tallest behind the skull
    hx, hy = at(14.2, -23.6 + run * 1.0)
    for i, (u, v, w, h) in enumerate(((11.0, -22.6, 4.0, 7.0), (7.8, -21.6, 3.8, 6.0), (4.4, -21.4, 3.4, 4.8))):
        fx, fy = at(u, v + run * 0.5)
        flame(draw, fx, fy, w, h, sway=-d * (1.4 + run * 1.2), flip=d if (i + (step != 0)) % 2 else -d)
    body = [Ell(bx + d * 6.0, by - 15.4, 6.6, 6.6), Limb([at(-10.0, -16.0), at(-3.0, -17.4), at(5.0, -16.4)], [4.6, 3.3, 6.0]),
            Ell(bx - d * 9.0, by - 15.6, 5.2, 5.2), Limb([at(8.5, -18.6), (hx - d * 1.8, hy + 1.4)], [4.4, 3.2])]
    blob(draw, body, HND, sh=(1.2, 1.2), regions=_hnd_coat(body), line_color=HND_LINE, lw=0.8)
    # the ribs, each a crack of ember bowed toward the tail, and one down the haunch
    for (u, top, low) in ((5.0, -19.8, -11.4), (2.0, -19.2, -12.4), (-1.0, -18.6, -14.6)):
        _crack(draw, _bez(at(u, top), at(u - 2.4, (top + low) * 0.5), at(u - 0.4, low), 5), 1.2)
    _crack(draw, _bez(at(-10.8, -18.4), at(-7.6, -16.0), at(-8.8, -12.8), 4), 1.1)
    leg(_HND_FORE, True)
    leg(_HND_HIND, True)
    # the head: long and narrow, the jaw hanging open on the glow in its throat
    gape = {0.0: 1.3, 1.0: 2.3, -1.0: 0.7}[step]

    def face(pts):
        return [(hx + d * u, hy + v) for (u, v) in pts]

    cel(draw, Poly(face([(-0.8, -3.0), (-5.6, -5.4), (-4.6, -2.6), (-2.8, -1.2)])), HND_FAR, sh=None, line_color=HND_LINE, lw=0.8)
    cel(draw, Poly(face([(0.4, 1.0), (9.0, 0.8), (8.0, 2.9 + gape), (0.4, 3.0)])), EMBER, sh=None, line_color=EMBER_DEEP, lw=0.6)
    Poly(face([(1.0, 1.4), (6.4, 1.3), (5.6, 2.3 + gape * 0.6), (1.0, 2.4)])).draw(draw, fill=EMBER_HOT)
    cel(draw, Poly(face([(-1.8, 1.6), (7.6, 2.5 + gape), (8.3, 3.3 + gape), (7.0, 4.3 + gape), (0.0, 4.4 + gape * 0.3), (-2.6, 2.8)])), HND, sh=(0.0, 0.8),
        line_color=HND_LINE, lw=0.8)
    _spike(face([(6.4, 2.8 + gape)])[0], face([(6.7, 0.6 + gape * 0.5)])[0], 0.75).draw(draw, fill=TOOTH)
    skull = [Poly(face(arc_pts(0.0, 0.0, 4.4, 3.9, 0, 360, 16)[:-1])), Poly(face([(0.6, -3.4), (5.0, -2.0), (9.5, -0.9), (10.0, 0.5), (8.8, 1.4), (0.6, 1.6)]))]
    blob(draw, skull, HND, sh=(1.0, 1.0), regions=_hnd_coat(skull), line_color=HND_LINE, lw=0.8)
    for (u, tip, w) in ((8.0, 3.5, 0.85), (5.2, 2.9, 0.7)):
        _spike(face([(u, 1.2)])[0], face([(u - 0.3, tip)])[0], w).draw(draw, fill=TOOTH)
    nx, ny = face([(9.5, -0.4)])[0]
    Ell(nx, ny, 1.2, 1.0, 10).draw(draw, fill=HND_NOSE)
    ex, ey = face([(2.2, -0.8)])[0]
    _hnd_eye(draw, ex, ey, d, 0.9)


def draw_mob_hound(draw, ox, oy, direction, frame):
    d, back, base, cx, ph = _setup(ox, oy, direction, frame, bob=STILL)
    step = float(ph)
    if d:
        _hnd_side(draw, cx, base, d, step)
        return
    out = abs(step)
    by = base - out * 0.9
    lean = step * 0.6
    if back:
        # running away: the narrow rump and the long hind legs nearest, the ribs coming off the spine
        # in pairs up the back, the mane's flames over the shoulders, the tail's flame and smoke aside
        for s in (-1, 1):
            cel(draw, Poly([(cx + s * 3.4, by - 27.2), (cx + s * 8.2, by - 29.4), (cx + s * 5.8, by - 24.6)]), HND_FAR, sh=None, line_color=HND_LINE, lw=0.8)
        cel(draw, Ell(cx, by - 25.2, 5.2, 4.0), HND_FAR, sh=None, line_color=HND_LINE, lw=0.8)
        for i, (u, v, w, h) in enumerate(((-2.6, -24.2, 3.6, 5.4), (2.6, -24.2, 3.6, 5.4), (0.0, -24.8, 4.2, 7.6))):
            flame(draw, cx + u, by + v, w, h, sway=step * 0.9, flip=1 if (i + (step != 0)) % 2 else -1)
        for s in (-1, 1):
            lift = 1.3 if step * s > 0 else 0.0
            fx, fy = cx + s * 2.8, base - 3.8 - lift
            blob(draw, [Limb([(cx + s * 3.0, by - 11.0), (fx, fy)], [1.9, 1.6]), Ell(fx, fy + 0.3, 1.8, 1.2, 10)], HND_FAR, sh=None, line_color=HND_FAR_LINE, lw=0.8)
        cel(draw, Ell(cx + lean, by - 21.6, 7.0, 4.6), shade(HND, 0.6), sh=(1.0, 0.8), line_color=HND_LINE, lw=0.8)
        tx, ty = cx + 9.0 + step * 0.6, by - 16.8
        _smoke(draw, [(tx + 2.8, ty - 10.2, 2.3), (tx + 5.0, ty - 14.2, 1.2)])
        cel(draw, Limb([(cx + 3.0, by - 15.6), (tx - 0.4, ty + 0.6)], [1.7, 1.4]), HND, sh=None, line_color=HND_LINE, lw=0.8)
        flame(draw, tx, ty + 0.8, 4.4, 7.0, sway=1.6 + step * 0.8, flip=1 if step >= 0 else -1)
        for s in (-1, 1):
            lift = 1.5 if step * s < 0 else 0.0
            fx, fy = cx + s * 5.8, base - 1.8 - lift
            blob(draw, [Limb([(cx + s * 5.0, by - 10.5), (cx + s * 6.6, by - 5.6 - lift * 0.5), (fx, fy)], [3.3, 2.1, 1.8]), Ell(fx, fy + 0.3, 2.4, 1.5, 12)], HND,
                 sh=(0.6, 0.4), line_color=HND_LINE, lw=0.8)
        trunk = [Limb([(cx + lean, by - 21.0), (cx + lean * 0.5, by - 17.6), (cx, by - 14.4)], [6.0, 4.8, 7.0]), Ell(cx, by - 13.4, 7.6, 5.8)]
        blob(draw, trunk, HND, sh=(1.2, 1.2), regions=_hnd_coat(trunk), line_color=HND_LINE, lw=0.8)
        for (v, reach) in ((-21.6, 4.8), (-19.2, 3.9), (-16.8, 4.6)):
            for s in (-1, 1):
                mx = cx + lean * (0.9 if v < -20 else 0.5)
                _crack(draw, [(mx + s * 1.2, by + v), (mx + s * (reach - 0.8), by + v + 0.4), (mx + s * reach, by + v + 1.6)], 1.0)
        return
    # coming at the camera: the deep narrow chest high on two long forelegs set close, the haunches
    # between them beyond, the head carried low before the chest with its maw open on the glow, the
    # mane's flames over the shoulders
    _smoke(draw, [(cx + 10.2 + step * 0.6, by - 28.2, 2.3), (cx + 12.4 + step * 1.0, by - 32.2, 1.2)])
    for s in (-1, 1):
        lift = 1.2 if step * s < 0 else 0.0
        fx, fy = cx + s * 2.6, base - 3.8 - lift
        blob(draw, [Limb([(cx + s * 3.0, by - 11.0), (fx, fy)], [1.9, 1.6]), Ell(fx, fy + 0.3, 1.8, 1.2, 10)], HND_FAR, sh=None, line_color=HND_FAR_LINE, lw=0.8)
    for i, (u, v, w, h) in enumerate(((-4.2, -23.4, 3.8, 5.6), (4.2, -23.4, 3.8, 5.6), (0.0, -24.4, 4.4, 8.0))):
        flame(draw, cx + lean + u, by + v, w, h, sway=step * 0.9, flip=1 if (i + (step != 0)) % 2 else -1)
    chest = [Ell(cx + lean, by - 17.6, 8.6, 7.0)]
    blob(draw, chest, HND, sh=(1.3, 1.2), regions=_hnd_coat(chest), line_color=HND_LINE, lw=0.8)
    for s in (-1, 1):
        _crack(draw, _bez((cx + lean + s * 5.4, by - 22.2), (cx + lean + s * 8.4, by - 18.6), (cx + lean + s * 6.6, by - 14.0), 5), 1.2)
    for s in (-1, 1):
        fwd = step * s
        lift = 1.6 if fwd > 0 else 0.0
        fx, fy = cx + s * 6.0, base - 1.8 - lift
        blob(draw, [Limb([(cx + s * 5.8, by - 12.4), (cx + s * 6.4, by - 6.6 - lift * 0.5), (fx, fy)], [2.6, 2.0, 1.8]), Ell(fx + s * 0.2, fy + 0.3, 2.4, 1.5, 12)], HND,
             sh=(0.6, 0.4), line_color=HND_LINE, lw=0.8)
    hx, hy = cx + lean * 1.6, by - 19.6 + out * 0.8
    gape = 1.2 + out * 1.0
    for s in (-1, 1):
        cel(draw, Poly([(hx + s * 4.0, hy - 4.4), (hx + s * 9.4, hy - 3.8), (hx + s * 8.2, hy + 0.4), (hx + s * 5.4, hy - 0.8)]), HND_FAR, sh=None,
            line_color=HND_LINE, lw=0.8)
    cel(draw, Poly([(hx - 2.7, hy + 5.0), (hx + 2.7, hy + 5.0), (hx + 2.2, hy + 8.2 + gape), (hx - 2.2, hy + 8.2 + gape)]), EMBER, sh=None, line_color=EMBER_DEEP, lw=0.6)
    Poly([(hx - 1.5, hy + 5.6), (hx + 1.5, hy + 5.6), (hx + 1.2, hy + 7.6 + gape * 0.6), (hx - 1.2, hy + 7.6 + gape * 0.6)]).draw(draw, fill=EMBER_HOT)
    cel(draw, Ell(hx, hy + 8.7 + gape, 2.8, 1.5, 12), HND, sh=(0.0, 0.6), line_color=HND_LINE, lw=0.8)
    for s in (-1, 1):
        _spike((hx + s * 1.3, hy + 8.2 + gape), (hx + s * 1.4, hy + 6.6 + gape), 0.6).draw(draw, fill=TOOTH)
    skull = [Ell(hx, hy, 6.0, 5.0), Poly([(hx - 3.1, hy + 0.4), (hx + 3.1, hy + 0.4), (hx + 2.8, hy + 5.4), (hx, hy + 6.3), (hx - 2.8, hy + 5.4)])]
    blob(draw, skull, HND, sh=(1.1, 1.0), regions=_hnd_coat(skull), line_color=HND_LINE, lw=0.8)
    for s in (-1, 1):
        _spike((hx + s * 1.9, hy + 5.4), (hx + s * 1.8, hy + 7.9), 0.8).draw(draw, fill=TOOTH)
        _hnd_eye(draw, hx + s * 3.2, hy - 0.6, -s, 1.0)
    Ell(hx, hy + 4.5, 1.6, 1.1, 10).draw(draw, fill=HND_NOSE)


# ===================================================================
# CINDER IMP -- the ash dunes' mob: a pot-bellied crimson imp, small black horns, bat ears, yellow
# slit eyes over a wide grin, a tail with a flame at its tip, an ember held up in its right hand
# ===================================================================

# Its ground is grey ash, on which crimson is the loudest thing there can be: so it is one hot red
# from horn to heel, broken by a paler belly, the white of its grin, the black of its horns and the
# ridge down its back, and the two things that burn. Two thirds of a character high and most of that
# head, where the roster's fire is taller than a player and made of flame (Inferno, Ember) or a
# person holding it (the Pyromancer). The ember is in its own right hand in every facing: on the
# camera's left when it comes at us, on the right from behind, the near hand walking right and the
# far one walking left. It capers: a hop from one foot to the other.
IMP = (232, 60, 44)
IMP_FAR = (188, 40, 52)
IMP_BELLY = (255, 152, 74)
IMP_EAR_IN = (146, 28, 56)
IMP_HORN = (56, 44, 66)
IMP_HORN_LT = (140, 124, 160)
IMP_EYE = (255, 232, 76)
IMP_PUPIL = (44, 20, 38)
IMP_MOUTH = (96, 22, 46)

# a bat's ear from its root on the head (0, 0), pointing along +x: a point, a notch under it
_IMP_EAR = ((-0.6, -2.8), (7.6, -4.6), (5.6, -1.6), (6.0, 0.4), (0.8, 2.8))
_IMP_EAR_IN = ((0.8, -1.6), (6.0, -3.4), (4.4, -1.0), (1.4, 1.4))


def _imp_horn(draw, pts, far=False, w=(2.0, 1.6, 0.5)):
    cel(draw, Limb(pts, list(w), cap=False), shade(IMP_HORN, 0.8) if far else IMP_HORN, sh=None, hi=(0.7, 0.5), hi_tone=IMP_HORN_LT)


def _imp_ear(draw, x, y, side, tilt=16.0, inner=True):
    """An ear rooted at (x, y), out to the side `side` of the picture and `tilt` degrees up."""
    ang, flip = (-tilt, 1.0) if side > 0 else (180.0 + tilt, -1.0)
    cel(draw, Poly(xform(_IMP_EAR, x, y, ang, 1.0, flip)), IMP, sh=(0.6, 0.6))
    if inner:
        Poly(xform(_IMP_EAR_IN, x, y, ang, 1.0, flip)).draw(draw, fill=IMP_EAR_IN)


def _imp_eye(draw, ex, ey, s, k=1.0):
    """A slanted yellow eye with an upright slit in it, its outer corner (on the side `s`) the
    higher, under a black brow that comes down toward the other eye."""
    shape = Poly([(ex + s * u * k, ey + v * k) for (u, v) in ((-2.4, 0.8), (-0.8, -1.2), (2.6, -2.2), (2.8, -0.4), (0.6, 1.4))])
    cel(draw, shape, IMP_EYE, sh=None, line_color=IMP_MOUTH, lw=0.7)
    Ell(ex + s * 0.4 * k, ey - 0.4 * k, 0.65 * k, 1.5 * k, 8).draw(draw, fill=IMP_PUPIL)
    stroke(draw, [(ex - s * 2.5 * k, ey - 0.5 * k), (ex + s * 2.8 * k, ey - 2.9 * k)], 0.9 * k, IMP_HORN)


def _imp_grin(draw, x0, x1, y, drop, lift=0.4, ticks=(0.26, 0.5, 0.74)):
    """A grin from (x0, y) to (x1, y), sagging `drop` in the middle: a crescent of teeth, the lines
    between them."""
    shape = Poly(_bez((x0, y), ((x0 + x1) * 0.5, y + lift), (x1, y), 8) + _bez((x1, y), ((x0 + x1) * 0.5, y + drop), (x0, y), 8)[1:-1])
    cel(draw, shape, TOOTH, sh=None, line_color=IMP_MOUTH, lw=0.7)
    for t in ticks:
        x, k = x0 + (x1 - x0) * t, 2.0 * (1.0 - t) * t
        stroke(draw, [(x, y + k * lift), (x, y + k * drop)], 0.5, IMP_MOUTH)


def _imp_ember(draw, x, y, flick=1.0, sway=0.0):
    """The ember it throws: a coal white at its heart, a lick of flame standing on it."""
    flame(draw, x, y - 0.4, 4.2, 6.8, sway=sway, flip=flick)
    cel(draw, Ell(x, y, 2.6, 2.4, 14), EMBER, sh=None, line_color=EMBER_DEEP, lw=0.7)
    Ell(x - 0.2, y - 0.2, 1.6, 1.5, 12).draw(draw, fill=EMBER_HOT)
    Ell(x - 0.4, y - 0.4, 0.7, 0.7, 8).draw(draw, fill=(255, 253, 228))


def _imp_tail(draw, pts, flick=1.0, sway=0.0):
    """The tail along `pts`, thinning to a point, and the flame that burns on the end of it."""
    tip, prev = pts[-1], pts[-2]
    flame(draw, tip[0], tip[1] + 0.8, 4.4, 6.6, sway=sway, flip=flick)
    cel(draw, Limb(pts, _taper(len(pts), 1.9, 1.0)), IMP, sh=(0.5, 0.5))


def _imp_foot(draw, x, y, d=0, far=False):
    cel(draw, Ell(x + d * 1.0, y, 3.0, 1.7, 12), shade(IMP_FAR, 0.6) if far else IMP_FAR, sh=(0.0, 0.6))


def _imp_ridge(draw, pts, w=1.5):
    """The black ridge down its back, from the side: a row of small spines, each (root, tip)."""
    for root, tip in pts:
        cel(draw, _spike(root, tip, w), IMP_HORN, sh=None, lw=0.6)


def _imp_crest(draw, x, y0, y1, n, w=2.4):
    """The same ridge from behind: `n` spines one under another down the middle from `y0` to `y1`,
    each a barb pointing up, smaller toward the tail, all one black shape. (A spine a time, as
    triangles apart from each other, was a row of buttons down its back; a thin strip with small
    barbs, a zip.)"""
    left, right = [(x, y0)], []
    for i in range(n):
        k = 1.0 - 0.22 * i
        ya = y0 + (y1 - y0) * (i + 0.9) / float(n)
        left += [(x - w * k, ya), (x - 0.6, ya - 0.9)]
        right += [(x + w * k, ya), (x + 0.6, ya - 0.9)]
    cel(draw, Poly(left + [(x, y1)] + right[::-1]), IMP_HORN, sh=None, hi=(0.6, 0.4), hi_tone=IMP_HORN_LT, lw=0.6)


def _imp_side(draw, cx, base, d, step):
    out = abs(step)
    by = base - out * 1.6
    hx, hy = cx + d * (1.6 + out * 0.4), by - 19.6
    right_near = d > 0          # its right hand, the one with the ember, is the camera's side going right

    def leg(near):
        sw = step * (1.0 if near else -1.0)
        lift = 3.0 if sw > 0 else 0.0
        off = 0.0 if near else 1.6
        fx, fy = cx + d * (0.6 + off + sw * 2.6), base - 1.7 - lift
        cel(draw, Limb([(cx + d * (0.2 + off), by - 6.0), (fx - d * 0.6, fy - 0.6)], [2.8, 2.3]), IMP if near else IMP_FAR, sh=(0.6, 0.3))
        _imp_foot(draw, fx, fy, d, not near)

    def raised(near):
        hand = (cx + d * 14.2, by - 12.6 - out * 1.2)
        cel(draw, Limb([(cx + d * 1.4, by - 12.4), (cx + d * 7.6, by - 10.6 - out * 0.4), hand], [2.3, 2.0, 1.8]), IMP if near else IMP_FAR, sh=(0.5, 0.5))
        cel(draw, Ell(hand[0] + d * 0.6, hand[1] - 0.2, 2.5, 2.1, 12), IMP if near else IMP_FAR, sh=(0.5, 0.5))
        _imp_ember(draw, hand[0] + d * 1.0, hand[1] - 4.2, d if step >= 0 else -d, -d * out * 0.8)

    def hanging(near):
        sw = -step * (1.0 if near else -1.0)
        hand = (cx + d * (1.0 + sw * 2.4), by - 6.6 - (0.6 if sw > 0 else 0.0))
        cel(draw, Limb([(cx - d * 0.4, by - 12.2), (cx + d * (-1.2 + sw * 1.0), by - 9.0), hand], [2.3, 2.0, 1.8]), IMP if near else IMP_FAR, sh=(0.5, 0.5))
        cel(draw, Ell(hand[0], hand[1] + 0.3, 2.3, 2.0, 12), IMP if near else IMP_FAR, sh=(0.5, 0.5))

    tail = _curve([(cx - d * 4.6, by - 6.2), (cx - d * 10.4, by - 3.8 - out * 0.6), (cx - d * 15.0, by - 6.4), (cx - d * 16.0 + step * 0.8, by - 10.4)], 4)
    _imp_tail(draw, tail, -d if step >= 0 else d, -d * (0.8 + out * 0.8))
    leg(False)
    if right_near:
        hanging(False)
    else:
        raised(False)
    _imp_horn(draw, [(hx + d * 5.8, hy - 4.8), (hx + d * 6.0, hy - 7.4), (hx + d * 8.0, hy - 8.8)], far=True, w=(1.6, 1.3, 0.4))
    torso = Ell(cx + d * 0.8, by - 9.6, 6.6, 6.0)
    cel(draw, torso, IMP, sh=(1.2, 1.2), regions=_marks([torso], [(Ell(cx + d * 4.6, by - 8.6, 3.6, 4.4), IMP_BELLY)]))
    _imp_ridge(draw, [((cx - d * 5.0, by - 12.6), (cx - d * 7.8, by - 13.4)), ((cx - d * 5.6, by - 9.6), (cx - d * 8.4, by - 9.8))])
    leg(True)
    # the head: as big as the rest of it, a snub of a nose, one slit eye, the grin round the side
    head = [Ell(hx, hy, 8.0, 7.0), Poly([(hx + d * 6.6, hy - 1.6), (hx + d * 9.4, hy + 0.6), (hx + d * 6.6, hy + 2.6)])]
    blob(draw, head, IMP, sh=(1.3, 1.2))
    _imp_ridge(draw, [((hx - d * 5.6, hy - 4.6), (hx - d * 8.6, hy - 6.2)), ((hx - d * 7.2, hy - 0.6), (hx - d * 10.0, hy - 0.8))])
    _imp_grin(draw, hx + d * 0.8, hx + d * 8.0, hy + 3.2, 5.4, 0.2, (0.3, 0.56, 0.8))
    _imp_eye(draw, hx + d * 4.6, hy - 1.2, -d, 0.95)
    _imp_ear(draw, hx - d * 1.4, hy - 1.0, -d, 24.0)
    _imp_horn(draw, [(hx + d * 1.8, hy - 6.2), (hx + d * 1.2, hy - 9.6), (hx + d * 3.8, hy - 11.6)], w=(1.8, 1.4, 0.4))
    if right_near:
        raised(True)
    else:
        hanging(True)


def draw_mob_imp(draw, ox, oy, direction, frame):
    d, back, base, cx, ph = _setup(ox, oy, direction, frame, bob=STILL)
    step = float(ph)
    if d:
        _imp_side(draw, cx, base, d, step)
        return
    out = abs(step)
    by = base - out * 1.6
    hx, hy = cx + step * 0.7, by - 19.6
    rs = 1 if back else -1          # the side of the picture its right hand is on

    def legs():
        for s in (-1, 1):
            up = step * s > 0
            lift = 3.0 if up else 0.0
            fx, fy = cx + s * (4.2 + (1.4 if up else 0.0)), base - 1.7 - lift
            cel(draw, Limb([(cx + s * 3.2, by - 5.8), (fx - s * 0.5, fy - 0.6)], [2.8, 2.3]), IMP, sh=(0.6, 0.3))
            _imp_foot(draw, fx + s * 0.4, fy)

    def arms():
        hand = (cx + rs * 16.0, by - 12.6 - out * 1.2)
        cel(draw, Limb([(cx + rs * 5.0, by - 12.2), (cx + rs * 10.8, by - 10.8 - out * 0.4), hand], [2.3, 2.0, 1.8]), IMP, sh=(0.5, 0.5))
        cel(draw, Ell(hand[0] + rs * 0.4, hand[1] - 0.2, 2.5, 2.1, 12), IMP, sh=(0.5, 0.5))
        _imp_ember(draw, hand[0] + rs * 0.6, hand[1] - 4.2, 1.0 if step >= 0 else -1.0, step * 0.6)
        fist = (cx - rs * 8.2, by - 8.4 + out * 0.6)
        cel(draw, Limb([(cx - rs * 5.0, by - 12.2), (cx - rs * 10.0, by - 10.6), fist], [2.3, 2.0, 1.8]), IMP, sh=(0.5, 0.5))
        cel(draw, Ell(fist[0], fist[1] + 0.2, 2.3, 2.0, 12), IMP, sh=(0.5, 0.5))

    def tail():
        # it curls out to its own left: the camera's right from in front, the left from behind
        ts = -rs
        pts = _curve([(cx + ts * 2.6, by - 5.6), (cx + ts * 9.6, by - 3.4 - out * 0.6), (cx + ts * 14.6, by - 6.2), (cx + ts * 15.6 + step * 0.8, by - 10.2)], 4)
        _imp_tail(draw, pts, 1.0 if step >= 0 else -1.0, ts * 0.8 + step * 0.6)

    torso = Ell(cx, by - 9.6, 7.0, 6.0)
    for s in (-1, 1):
        _imp_ear(draw, hx + s * 7.0, hy - 0.4, s, 16.0, inner=not back)
    if back:
        # capering away: the back of its head between the ears, the black ridge down its skull and
        # its spine, the tail coming out of the middle of it
        legs()
        arms()
        cel(draw, torso, IMP, sh=(1.2, 1.2))
        _imp_crest(draw, cx, by - 13.2, by - 6.4, 2, 2.0)
        tail()
        for s in (-1, 1):
            _imp_horn(draw, [(hx + s * 3.8, hy - 5.6), (hx + s * 5.6, hy - 8.8), (hx + s * 4.4, hy - 11.2)])
        cel(draw, Ell(hx, hy, 8.4, 7.0), IMP, sh=(1.3, 1.2))
        _imp_crest(draw, hx, hy - 6.0, hy + 4.6, 3)
        return
    tail()
    legs()
    arms()
    cel(draw, torso, IMP, sh=(1.2, 1.2), regions=_marks([torso], [(Ell(cx, by - 8.6, 4.6, 4.3), IMP_BELLY)]))
    Ell(cx, by - 7.4, 0.7, 0.6, 8).draw(draw, fill=shade(IMP_BELLY, 2.4))
    for s in (-1, 1):
        _imp_horn(draw, [(hx + s * 3.8, hy - 5.6), (hx + s * 5.6, hy - 8.8), (hx + s * 4.4, hy - 11.2)])
    cel(draw, Ell(hx, hy, 8.4, 7.0), IMP, sh=(1.3, 1.2))
    _imp_grin(draw, hx - 5.6, hx + 5.6, hy + 2.4, 7.4)
    for s in (-1, 1):
        _imp_eye(draw, hx + s * 3.6, hy - 1.2, s)


# ===================================================================
# GLASSHORN -- the glass flats' mob: a rhinoceros of volcanic glass, plates of black obsidian over
# a body of magma that shows in the seams between them, one great horn of violet glass
# ===================================================================

# The Magma Brute is molten with a little crust on it; this is the other way round, crust all over
# and the fire only where two plates meet, so the two are one family and never one for the other.
# Black glass on dark rock is carried by three things: the seams (orange, two units wide, between
# every pair of plates and along the belly), the plates' lit side (the sheen of obsidian, purple,
# with a streak of teal across the big ones and a pale line along each sharp upper edge), and the
# horn, which is the lightest thing on it. As long as its tile and four fifths of a character high,
# its head carried at its knees. It lumbers: the body sinks onto each planted foot.
OBS = (36, 31, 58)
OBS_DK = (21, 18, 36)
OBS_FAR = (28, 24, 46)
OBS_SHEEN = (112, 84, 178)
OBS_TEAL = (72, 196, 192)
OBS_EDGE = (228, 220, 250)
OBS_LINE = (20, 16, 34)
GH_HORN = (190, 170, 240)
GH_HORN_DK = (120, 96, 198)


def _plate(draw, pts, far=False, glint=False, sh=(1.5, 1.5)):
    """A plate of obsidian: black glass, its lower right in shadow, its upper left taking the light
    as a band of purple with a pale line along the very edge; `glint` adds the streaks of teal a
    big flat face of glass shows."""
    shape = Poly(pts)
    if far:
        cel(draw, shape, OBS_FAR, sh=sh, tone=OBS_DK, hi=(0.9, 0.9), hi_tone=OBS_SHEEN, line_color=OBS_LINE)
        return
    regions = [(_Band([shape], (2.3, 2.7)), OBS_SHEEN)]
    if glint:
        xs, ys = [q[0] for q in pts], [q[1] for q in pts]
        mx, my = (min(xs) + max(xs)) * 0.5, (min(ys) + max(ys)) * 0.5
        a, b = (max(xs) - min(xs)) * 0.14, (max(ys) - min(ys)) * 0.24
        regions.append((_Group([Poly([(mx + a - 0.4, my - b), (mx + a + 1.3, my - b), (mx - a + 1.3, my + b), (mx - a - 0.4, my + b)]),
                                Poly([(mx + a * 0.6 + 2.8, my - b * 0.5), (mx + a * 0.6 + 3.8, my - b * 0.5), (mx - a * 0.6 + 3.8, my + b * 0.7),
                                      (mx - a * 0.6 + 2.8, my + b * 0.7)])]), OBS_TEAL))
    cel(draw, shape, OBS, sh=sh, tone=OBS_DK, hi=(1.0, 1.0), hi_tone=OBS_EDGE, regions=regions, line_color=OBS_LINE)


def _magma(draw, shapes):
    """What is under the plates, and shows between them."""
    blob(draw, shapes, EMBER, sh=(1.0, 1.0), tone=EMBER_DEEP, line_color=EMBER_DEEP, lw=0.8)


def _gh_eye(draw, x, y, k=1.0):
    cel(draw, Ell(x, y, 2.3 * k, 1.7 * k, 12), EMBER, sh=None, line_color=EMBER_DEEP, lw=0.6)
    Ell(x, y, 1.2 * k, 0.9 * k, 8).draw(draw, fill=EMBER_HOT)


def _gh_horn(draw, pts, split, far=False):
    """The horn: violet glass, the side away from the light (everything right of the line `split`
    runs down it) a tone deeper, a pale edge up its lit side."""
    shape = Poly(pts)
    xs = [q[0] for q in pts]
    dark = Poly(list(split) + [(max(xs) + 6.0, split[-1][1]), (max(xs) + 6.0, split[0][1])])
    cel(draw, shape, GH_HORN, sh=None, hi=(0.9, 0.5), hi_tone=OBS_EDGE, regions=[(dark, GH_HORN_DK)], line_color=OBS_LINE)


def _gh_leg(draw, x0, x1, top, foot, flip=1.0, far=False, toes=True):
    """A pillar of a leg from (x0, top) to a foot on (x1, foot): two plates, the seam between them
    at the knee, a row of pale nails along the foot's front."""
    kx, ky = (x0 + x1) * 0.5, (top + foot) * 0.5 - 0.6
    _magma(draw, [Limb([(x0, top), (kx, ky), (x1, foot - 1.6)], [4.0, 3.8, 4.0], cap=False)])
    _plate(draw, [(x0 - 4.7, top - 0.6), (x0 + 4.7, top - 0.6), (kx + 4.5, ky - 0.9), (kx - 4.5, ky - 0.9)], far)
    _plate(draw, [(kx - 4.5, ky + 0.9), (kx + 4.5, ky + 0.9), (x1 + 5.2, foot - 1.4), (x1 + 5.0, foot), (x1 - 5.0, foot), (x1 - 5.2, foot - 1.4)], far)
    if toes and not far:
        for k in ((-2.8, 0.0, 2.8) if not flip else (1.0, 3.6)):
            tx = x1 + (k if not flip else flip * k)
            Poly([(tx - 1.0, foot - 0.2), (tx, foot - 2.2), (tx + 1.0, foot - 0.2)]).draw(draw, fill=OBS_EDGE)


def _gh_side(draw, cx, base, d, step):
    out = abs(step)
    bx, by = cx - d * 0.6, base + out * 0.8
    nod = out * 1.2

    def at(u, v):
        return (bx + d * u, by - v)

    def pl(pts, dy=0.0):
        return [(bx + d * u, by - v + dy) for (u, v) in pts]

    def leg(u, phase, near):
        sw = step * phase * (1.0 if near else -1.0) * 3.2
        lift = 1.8 if sw > 0 else 0.0
        off, up = (0.0, 0.0) if near else (3.4, 1.0)
        _gh_leg(draw, bx + d * (u + off), bx + d * (u + off + sw), by - 13.0, base - 0.4 - up - lift, flip=d, far=not near)

    leg(8.2, 1.0, False)
    leg(-15.0, -1.0, False)
    # the tail: a short rope of glass down the rump, a shard at its end
    tail = [at(-20.6, 30.4), at(-22.0, 26.0 + step * 0.4), at(-21.6 - step * 0.5, 21.0)]
    cel(draw, Limb(tail, [1.6, 1.3, 1.0]), OBS_FAR, sh=None, hi=(0.7, 0.4), hi_tone=OBS_SHEEN, line_color=OBS_LINE)
    _gh_horn(draw, [(tail[2][0] - 1.3, tail[2][1] + 0.4), (tail[2][0] + 1.3, tail[2][1] + 0.4), (tail[2][0] + 0.2, tail[2][1] + 4.6)],
             [(tail[2][0], tail[2][1]), (tail[2][0] + 0.2, tail[2][1] + 4.6)])
    _plate(draw, pl([(17.0, 28.0), (16.8, 33.0), (19.8, 28.6)], nod), far=True)
    _magma(draw, [Ell(bx - d * 12.5, by - 23.0, 9.4, 12.6), Ell(bx - d * 3.0, by - 24.6, 11.0, 12.6), Ell(bx + d * 7.6, by - 24.4, 6.8, 13.6),
                  Limb([at(9.0, 24.0), at(17.0, 18.0 - nod)], [8.4, 6.2]), Ell(bx + d * 18.6, by - 16.4 + nod, 5.2, 6.4)])
    _plate(draw, pl([(-9.4, 36.4), (-15.4, 35.6), (-20.2, 31.6), (-22.4, 24.0), (-21.6, 15.6), (-18.0, 11.0), (-10.6, 10.2), (-8.8, 16.0), (-10.2, 26.0)]), glint=True)
    _plate(draw, pl([(-7.6, 37.6), (-2.0, 39.0), (2.2, 38.4), (1.2, 28.0), (2.0, 16.8), (-2.6, 14.6), (-7.0, 15.2), (-8.4, 26.0)]))
    _plate(draw, pl([(4.0, 39.4), (8.8, 38.6), (12.6, 34.4), (14.2, 26.6), (13.2, 16.6), (10.4, 10.6), (5.0, 10.2), (3.6, 16.6), (3.0, 28.0)]), glint=True)
    leg(8.2, 1.0, True)
    leg(-15.0, -1.0, True)
    # the head: one long plate from the poll to the lip, the mouth a seam in it, an eye of magma;
    # the ear a blade of glass, the horn standing on the nose
    _plate(draw, pl([(15.4, 28.6), (19.4, 27.0), (22.2, 22.4), (24.0, 16.6), (24.2, 12.2), (22.6, 9.8), (17.6, 9.6), (15.4, 12.8), (14.8, 20.0)], nod))
    _crack(draw, pl([(17.0, 12.8), (20.4, 12.2), (23.6, 12.8)], nod), 1.0)
    ex, ey = pl([(19.2, 21.2)], nod)[0]
    _gh_eye(draw, ex, ey)
    _plate(draw, pl([(15.4, 27.6), (14.8, 33.6), (18.2, 28.2)], nod))
    horn = pl([(20.2, 21.2), (21.2, 27.4), (24.0, 34.2), (24.4, 26.4), (24.3, 15.8)], nod)
    _gh_horn(draw, horn, pl([(24.0, 34.2), (23.0, 26.6), (22.4, 18.0)] if d > 0 else [(24.0, 34.2), (22.6, 27.0), (21.4, 22.0), (20.0, 21.0)], nod))


def draw_mob_glasshorn(draw, ox, oy, direction, frame):
    d, back, base, cx, ph = _setup(ox, oy, direction, frame, bob=STILL)
    step = float(ph)
    if d:
        _gh_side(draw, cx, base, d, step)
        return
    out = abs(step)
    by = base + out * 0.8
    tx = cx + step * 1.0

    def pl(pts, s=1.0, x=None, dy=0.0):
        x = tx if x is None else x
        pts = [(x + s * u, by + v + dy) for (u, v) in pts]
        return pts if s > 0 else pts[::-1]

    def legs(far_side):
        for s in (-1, 1):
            lift = 1.8 if step * s * (-1.0 if far_side else 1.0) > 0 else 0.0
            _gh_leg(draw, cx + s * 12.6, cx + s * 13.0, by - 14.0, base - 0.4 - lift, flip=0.0)

    if back:
        # lumbering away: a hip plate and a thigh plate either side of the seam of its spine, one
        # plate across the shoulders beyond them, the tail hanging down the seam; the horn's point
        # and the ears over the top of it. (One round plate a haunch, a glint on each, was a pair
        # of dark glasses: the glint is on the lit side's hip alone.)
        _gh_horn(draw, [(tx - 2.0, by - 37.6), (tx + 0.6, by - 43.6), (tx + 2.4, by - 37.6)], [(tx + 0.6, by - 43.6), (tx + 0.4, by - 37.6)])
        for s in (-1, 1):
            _plate(draw, pl([(5.0, -38.0), (8.8, -43.0), (10.2, -36.6)], s), far=True)
        legs(True)
        _magma(draw, [Ell(tx, by - 24.5, 21.0, 15.0)])
        _plate(draw, pl([(-19.6, -30.6), (-16.4, -35.6), (-9.0, -39.6), (0.0, -40.4), (9.0, -39.6), (16.4, -35.6), (19.6, -30.6), (9.0, -32.8), (0.0, -31.4),
                         (-9.0, -32.8)]))
        for s in (-1, 1):
            _plate(draw, pl([(1.0, -28.6), (9.0, -30.6), (19.8, -28.4), (22.4, -22.0), (12.0, -20.2), (1.0, -21.8)], s), glint=s < 0)
            _plate(draw, pl([(1.0, -19.6), (12.0, -18.0), (22.6, -19.8), (21.2, -11.6), (12.6, -9.2), (3.6, -10.0), (1.0, -12.6)], s))
        tail = [(tx, by - 26.0), (tx + step * 0.8, by - 19.6), (tx + step * 1.8, by - 13.6)]
        cel(draw, Limb(tail, [1.9, 1.5, 1.1]), OBS_FAR, sh=None, hi=(0.7, 0.4), hi_tone=OBS_EDGE, line_color=OBS_LINE)
        ex, ey = tail[2]
        _gh_horn(draw, [(ex - 1.8, ey - 0.4), (ex, ey - 1.8), (ex + 1.8, ey - 0.4), (ex + 0.2, ey + 4.8)], [(ex, ey - 1.8), (ex + 0.2, ey + 4.8)])
        return
    # lumbering at the camera: the shoulders' two plates as wide as the tile with the seam of its
    # spine between them, the head hung low before them (a brow plate and a face plate, the eyes in
    # the seam between), the horn standing up the middle of it, two pillars of forelegs
    _magma(draw, [Ell(tx, by - 24.6, 21.0, 14.8)])
    for s in (-1, 1):
        _plate(draw, pl([(1.2, -39.4), (9.0, -40.2), (16.6, -36.4), (21.4, -29.0), (22.4, -20.0), (20.4, -12.6), (14.0, -9.8), (12.6, -17.0), (9.0, -25.4),
                         (1.6, -29.6)], s), glint=True)
    _plate(draw, pl([(-8.0, -28.2), (8.0, -28.2), (10.8, -21.0), (-10.8, -21.0)]))
    legs(False)
    hx, nod = cx + step * 1.6, out * 1.2
    hy = -15.0 + nod

    def hp(pts, s=1.0):
        pts = [(hx + s * u, by + hy + v) for (u, v) in pts]
        return pts if s > 0 else pts[::-1]

    for s in (-1, 1):
        _plate(draw, hp([(6.2, -7.6), (10.0, -14.8), (11.8, -5.8)], s))
    _magma(draw, [Poly(hp([(-8.4, -8.0), (8.4, -8.0), (10.2, -2.0), (9.0, 5.4), (6.0, 10.0), (-6.0, 10.0), (-9.0, 5.4), (-10.2, -2.0)]))])
    _plate(draw, hp([(-8.8, -8.4), (8.8, -8.4), (10.6, -3.8), (8.2, -2.6), (0.0, -3.6), (-8.2, -2.6), (-10.6, -3.8)]))
    _plate(draw, hp([(-10.4, -0.2), (-7.6, -0.2), (0.0, -1.4), (7.6, -0.2), (10.4, -0.2), (9.4, 5.6), (6.4, 10.4), (-6.4, 10.4), (-9.4, 5.6)]))
    for s in (-1, 1):
        _gh_eye(draw, hx + s * 7.4, by + hy - 1.4)
        cel(draw, Ell(hx + s * 3.9, by + hy + 8.0, 1.3, 0.9, 10), EMBER, sh=None, line_color=EMBER_DEEP, lw=0.5)
    _gh_horn(draw, hp([(-3.6, 6.6), (-2.8, -3.0), (0.8, -16.6), (2.8, -3.0), (3.6, 6.6), (0.0, 8.0)]), hp([(0.8, -16.6), (0.2, -3.0), (0.0, 8.0)]))


MOB_CINDERLANDS_DRAW_FUNCTIONS = {
    'mob_salamander': draw_mob_salamander,
    'mob_hound': draw_mob_hound,
    'mob_imp': draw_mob_imp,
    'mob_glasshorn': draw_mob_glasshorn,
}


def main():
    for name, draw_func in MOB_CINDERLANDS_DRAW_FUNCTIONS.items():
        generate_character(name, draw_func=draw_func)


if __name__ == "__main__":
    main()
