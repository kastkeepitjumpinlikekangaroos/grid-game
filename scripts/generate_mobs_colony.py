#!/usr/bin/env python3
"""The mobs of the Colony's sub-areas (design/mmo.md, *Mobs*): one for each of its lands besides the
zone's first, which is in generate_mobs_north.py, _middle.py or _south.py.

A mob is a character nobody plays (common/model/roster/Mobs.scala): it has a sheet as every
character has, four facings by four frames, drawn with the same kit and held to the same rules
(scripts/SPRITES.md), and is read at a glance as a creature of its ground and not as a player.

Four here, the Scrap Drone's neighbours (generate_mobs_middle.py), each made to hold on the
badlands' brown-orange earth under a cool, dim light: a mid tone on which brown, tan and orange are
gone and cool colours, dark things and saturated things stand:

- the Scrub Stalker, of the scrub, quick and light: low and long on six lean legs, the middle pair
  set close behind the front, a teal hide under a violet back barred with dark stripes, a narrow
  wedge of a head with four small yellow lights for eyes and no ears, a ridge of pink quills from
  its brow to its rump, a dark whip of a tail carried up over its back;
- the Shardling, of the crystal flats, quick and light: a living crystal half a player's height, a
  faceted gem bristling with shards, hopping on three shard legs, one hot facet for an eye and its
  core's fire showing under it. Cyan and white with deep blue shadow facets, since the flats'
  own crystals are magenta;
- the Drill Bot, of the canyons, slow and heavy: a mining machine nobody switched off, a squat
  boxy hull of chipped hazard yellow with black chevrons and rust on two short tracked feet, its
  right arm a great cone of grooved steel and its left a claw, one red lens in a dark slot, a
  stack puffing smoke, a cable hanging from under it. The Drone's kin (its red eye, its hazard
  marks, its claw, its rust) with its feet on the ground;
- the Dustworm, of the dust plain, slow and heavy: a fat ringed worm reared up out of a mound of
  broken earth as tall as the frame, grey-violet with dark plates down its back and a pale
  underside, a round mouth ringed with teeth and no eyes, a few bristles. The mound is under it in
  every frame; the body sways one way and then the other.

None has the roster's big eye (`ms_eye`): four yellow lights, a glowing facet, a lens, and no eye
at all.

    python3 scripts/generate_mobs_colony.py      # -> sprites/mob_*.png for these (run from the repo's root)
    python3 scripts/generate_mobs.py            # every mob
"""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from sprite_base import (
    TOOTH, Ell, Limb, Poly, RRect, arc_pts, bez as _bez, blob, cel, creature_setup as _setup,
    generate_character, ink, lit, mix, rot_pts as _rot, shade, sparkle, stroke, xform,
)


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


class _Clip(object):
    """A region: `region` where it crosses `mark` (a crease across a body, on its belly alone)."""

    def __init__(self, region, mark):
        self.region, self.mark = region, mark

    def draw(self, d, fill=None, outline=None, width=1):
        layer, clip = d.sub(), d.sub()
        self.region.draw(layer, fill=fill)
        self.mark.draw(clip, fill=fill)
        d.merge(layer, clip=clip)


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


def _marks(shapes, marks, sh=(1.2, 1.2)):
    """Regions for a mass of `shapes` shaded by `sh`: each (shape, colour) marking on it, and that
    colour's own shadow tone where the mass's shadow band crosses it (a region is laid flat over
    the shading, so a marking on the shadow side would otherwise come out unshaded)."""
    out = []
    for mark, col in marks:
        out += [(mark, col), (_MarkShade(shapes, sh, mark), shade(col))]
    return out


def _tuft(x, y, dx, dy, w):
    """A quill or a bristle: a spike rooted at (x, y), `w` either side of it, its point at
    (x + dx, y + dy)."""
    ln = math.hypot(dx, dy) or 1.0
    nx, ny = -dy / ln * w, dx / ln * w
    return Poly([(x + nx, y + ny), (x + dx, y + dy), (x - nx, y - ny)])


def _cubic(p0, p1, p2, p3, n=9):
    """Points along a curve from p0 to p3 pulled toward p1 and then p2: a tail with two bends in it."""
    out = []
    for i in range(n + 1):
        t = i / float(n)
        a, b, c, e = (1 - t) ** 3, 3 * (1 - t) ** 2 * t, 3 * (1 - t) * t * t, t ** 3
        out.append((a * p0[0] + b * p1[0] + c * p2[0] + e * p3[0], a * p0[1] + b * p1[1] + c * p2[1] + e * p3[1]))
    return out


def _oval(x, y, along, across, ang, n=22):
    """An ellipse centred on (x, y), `along` its half-length in the direction `ang` and `across`
    its half-width."""
    return Poly(xform(arc_pts(0.0, 0.0, along, across, 0.0, 360.0, n)[:-1], x, y, ang))


def _smooth(pts, n=8):
    """Points along a smooth curve through every one of `pts` (a Catmull-Rom spline), `n` to a span."""
    out, m = [], len(pts)
    for i in range(m - 1):
        p0, p1, p2, p3 = pts[max(i - 1, 0)], pts[i], pts[i + 1], pts[min(i + 2, m - 1)]
        for k in range(n):
            t = k / float(n)
            t2, t3 = t * t, t * t * t
            out.append(tuple(0.5 * (2 * p1[a] + (p2[a] - p0[a]) * t + (2 * p0[a] - 5 * p1[a] + 4 * p2[a] - p3[a]) * t2
                                    + (3 * p1[a] - p0[a] - 3 * p2[a] + p3[a]) * t3) for a in (0, 1)))
    out.append(pts[-1])
    return out


def _resample(pts, step):
    """Points every `step` along a polyline, its first among them."""
    out, need = [pts[0]], step
    for a, b in zip(pts, pts[1:]):
        seg, pos = math.hypot(b[0] - a[0], b[1] - a[1]), 0.0
        while seg - pos >= need:
            pos += need
            t = pos / seg
            out.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
            need = step
        need -= seg - pos
    return out


def _frames(pts):
    """For each point of a polyline, the unit direction it runs in there and the unit normal on
    its right hand (screen right, for a line running up the screen)."""
    out, n = [], len(pts)
    for i in range(n):
        a, b = pts[max(i - 1, 0)], pts[min(i + 1, n - 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]
        ln = math.hypot(dx, dy) or 1.0
        out.append(((dx / ln, dy / ln), (-dy / ln, dx / ln)))
    return out


def _ribbon(pts, widths, lo, hi):
    """The strip of a limb along `pts` (half-widths `widths`) between `lo` and `hi` of the way
    across it: -1 is its left-hand edge, 1 its right-hand one."""
    a, b = [], []
    for (x, y), w, (_, (nx, ny)) in zip(pts, widths, _frames(pts)):
        a.append((x + nx * w * lo, y + ny * w * lo))
        b.append((x + nx * w * hi, y + ny * w * hi))
    return Poly(a + b[::-1])


# ===================================================================
# SCRUB STALKER (144) -- the Colony's scrub: a lean six-legged predator, low and long, teal
# under a violet back barred dark, a narrow wedge of a head with four yellow lights for eyes, a
# ridge of pink quills, a dark whip of a tail
# ===================================================================

# Fast and light, four to a camp. Its ground is brown earth with patches of green grass, on
# which teal is neither: the hide is teal, the back violet, the bars and the feet a dark indigo,
# the belly and jaw a pale aqua, and the two things seen first are the quills (pink, which nothing
# else in the zone is) and the eyes. It is no Wolf (grey, eared, bushy-tailed), no Panther (black,
# sleek) and no Monitor (splayed, spotted): six legs, the middle pair a second pair of forelegs
# close behind the first and a half step out of time with them, a head with no ears and no brow,
# quills where a mane would be.
ST_HIDE = (46, 152, 160)
ST_BACK = (96, 86, 184)
ST_STRIPE = (46, 36, 98)
ST_BELLY = (176, 232, 214)
ST_QUILL = (255, 118, 186)
ST_EYE = (255, 232, 84)
ST_EYE_HOT = (255, 252, 214)
ST_CLAW = (236, 246, 238)


def _st_eye(draw, x, y, r):
    """One of its four eyes: a small yellow light in a dark socket."""
    Ell(x, y, r + 0.9, r + 0.9).draw(draw, fill=ST_STRIPE)
    Ell(x, y, r, r).draw(draw, fill=ST_EYE)
    Ell(x - r * 0.2, y - r * 0.25, r * 0.45, r * 0.45).draw(draw, fill=ST_EYE_HOT)


def _st_foot(draw, x, y, d=0, r=2.3, far=False, claws=True):
    """A dark two-toed foot, its claws pale."""
    if claws and not far:
        for k in ((0, 1) if d else (-1, 1)):
            if d:
                rx = x + d * (r + 0.3 - k * 1.5)
                Poly([(rx - d * 0.7, y - 0.3), (rx + d * 1.5, y + r * 0.62), (rx - d * 0.7, y + r * 0.62)]).draw(draw, fill=ST_CLAW)
            else:
                rx = x + k * r * 0.5
                Poly([(rx - 0.7, y + 0.2), (rx + 0.7, y + 0.2), (rx + k * 0.3, y + r * 0.62 + 0.9)]).draw(draw, fill=ST_CLAW)
    cel(draw, Ell(x + d * 0.6, y, r, r * 0.62), shade(ST_STRIPE, 0.7) if far else ST_STRIPE, sh=None, lw=0.7)


def _st_tail(draw, pts, col=ST_STRIPE, w0=1.6, w1=0.8):
    """The whip: a thin dark tail, a pink barb at its tip."""
    n = len(pts)
    (ax, ay), (ex, ey) = pts[-2], pts[-1]
    ln = math.hypot(ex - ax, ey - ay) or 1.0
    tx, ty = (ex - ax) / ln, (ey - ay) / ln
    cel(draw, _tuft(ex - tx * 0.8, ey - ty * 0.8, tx * 4.4, ty * 4.4, 1.8), ST_QUILL, sh=None, lw=0.45)
    cel(draw, Limb(pts, [w0 + (w1 - w0) * i / (n - 1.0) for i in range(n)], cap=True), col, sh=None, lw=0.6)


def _stalker_side(draw, cx, base, d, step):
    # loping in profile: the shoulders the highest of it, the head carried low and ahead of
    # them, a long barrel to a lean haunch, the tail up over the rump; the front and middle legs
    # together under the shoulders, the hind pair alone
    bx = cx - d * 0.6
    by = base - (0.8 if step else 0.0)          # the body rides the stride; the feet stay down
    _st_tail(draw, _cubic((bx - d * 14.5, by - 15.0), (bx - d * 23.4, by - 11.5), (bx - d * 24.6, by - 24.0),
                          (bx - d * (17.0 - step * 1.2), by - 27.5), 9))

    def leg(lx, phase, hind, near):
        # the far three stand a little ahead and higher up the screen, so all six show at a stand
        off, up = (0.0, 0.0) if near else (2.0, 0.9)
        col = shade(ST_HIDE, 0.5) if near else shade(ST_HIDE, 1.8)
        sw = step * phase * (1.0 if near else -1.0) * 3.4
        lift = 1.5 if sw < 0 else 0.0
        x0 = bx + d * (lx + off)
        x1 = x0 + d * sw
        fy = base - up - lift
        if hind:
            pts, w = [(x0, by - 12.0), (x0 + d * (2.6 + sw * 0.3), by - 7.4), (x1 - d * 1.9, fy - 4.6), (x1, fy - 1.9)], [3.3, 2.5, 1.8, 1.6]
        else:
            pts, w = [(x0, by - 11.5), (x0 - d * (1.4 - sw * 0.35), by - 6.4), (x1, fy - 1.9)], [2.6, 2.0, 1.7]
        cel(draw, Limb(pts, w), col, sh=(0.6, 0.0))
        _st_foot(draw, x1, fy - 1.6, d, 2.2, far=not near)

    for near in (False, True):
        leg(-10.0, 1.0, True, near)
        leg(3.4, -1.0, False, near)
        leg(9.0, 1.0, False, near)
    crest = ((14.6, -16.8, 3.4), (11.2, -19.0, 4.8), (7.6, -20.2, 6.2), (3.8, -19.4, 6.6), (0.0, -18.4, 5.8), (-3.8, -18.0, 5.0), (-7.6, -18.6, 4.2),
             (-11.2, -19.2, 3.4))
    quills = [_tuft(bx + d * rx, by + ry + 1.8, -d * h * 0.5, -h - 1.8 + (0.5 * step if i % 2 else -0.5 * step), 1.9) for i, (rx, ry, h) in enumerate(crest)]
    blob(draw, quills, ST_QUILL, sh=None, lw=0.45)
    body = [Ell(bx + d * 7.6, by - 14.2, 7.6, 6.2), Ell(bx - d * 1.5, by - 14.3, 10.5, 4.3), Ell(bx - d * 10.4, by - 14.0, 6.6, 6.0),
            Poly([(bx + d * 9.0, by - 19.0), (bx + d * 16.0, by - 16.4), (bx + d * 16.0, by - 8.2), (bx + d * 9.0, by - 8.6)]),
            Poly([(bx + d * 13.0, by - 17.2), (bx + d * 18.4, by - 15.8), (bx + d * 24.6, by - 11.0), (bx + d * 24.4, by - 9.2), (bx + d * 19.5, by - 7.0),
                  (bx + d * 14.0, by - 7.4)])]
    saddle = Poly([(bx - d * 22.0, by - 30.0), (bx + d * 21.4, by - 30.0), (bx + d * 21.4, by - 13.6), (bx + d * 15.0, by - 12.6), (bx + d * 10.0, by - 15.4),
                   (bx + d * 3.0, by - 16.4), (bx - d * 4.0, by - 15.2), (bx - d * 11.0, by - 16.0), (bx - d * 22.0, by - 12.6)])
    stripes = [Poly([(bx + d * (x - 1.7), by - 21.5), (bx + d * (x + 1.7), by - 21.5), (bx + d * (x - 1.4), by - 11.4)]) for x in (11.4, 7.2, 3.0, -1.2, -5.4, -9.6, -13.6)]
    stripes += [Poly([(bx + d * (x - 1.2), by - 18.4), (bx + d * (x + 1.2), by - 18.4), (bx + d * (x - 0.6), by - 12.8)]) for x in (15.4, 18.6)]
    under = Poly([(bx - d * 18.0, by - 11.0), (bx - d * 8.0, by - 10.4), (bx - d * 1.0, by - 11.8), (bx + d * 5.0, by - 10.8), (bx + d * 12.0, by - 9.6), (bx + d * 18.5, by - 9.8),
                  (bx + d * 26.0, by - 9.8), (bx + d * 26.0, by), (bx - d * 18.0, by)])
    blob(draw, body, ST_HIDE, sh=(1.1, 1.1), regions=_marks(body, [(saddle, ST_BACK)] + [(s, ST_STRIPE) for s in stripes] + [(under, ST_BELLY)], (1.1, 1.1)))
    stroke(draw, _bez((bx + d * 5.4, by - 16.4), (bx + d * 2.8, by - 12.6), (bx + d * 5.2, by - 9.6), 6), 0.7, ink(ST_HIDE))
    stroke(draw, _bez((bx - d * 7.0, by - 15.6), (bx - d * 4.6, by - 12.6), (bx - d * 7.0, by - 9.8), 6), 0.7, ink(ST_HIDE))
    stroke(draw, [(bx + d * 24.0, by - 9.5), (bx + d * 20.5, by - 9.0), (bx + d * 17.0, by - 9.6)], 0.7, ST_STRIPE)
    for x in (22.4, 20.2):
        Poly([(bx + d * (x - 0.7), by - 9.4), (bx + d * (x + 0.7), by - 9.4), (bx + d * x, by - 7.7)]).draw(draw, fill=TOOTH)
    _st_eye(draw, bx + d * 17.6, by - 12.9, 1.5)
    _st_eye(draw, bx + d * 21.2, by - 11.4, 1.1)


def draw_mob_stalker(draw, ox, oy, direction, frame):
    d, back, base, cx, ph = _setup(ox, oy, direction, frame, bob=[0, 0, 0, 0])
    step = float(ph)
    if d:
        _stalker_side(draw, cx, base, d, step)
        return
    by = base - (0.8 if step else 0.0)
    if back:
        # going away: the lean haunches and the hind legs nearest, the violet back barred from
        # the spine and the quills up it to the shoulders and a small head beyond, the middle
        # legs out past the rump, the tail whipping up to one side
        cel(draw, Poly([(cx - 4.6, by - 21.0), (cx - 3.0, by - 26.0), (cx, by - 27.6), (cx + 3.0, by - 26.0), (cx + 4.6, by - 21.0)]), shade(ST_BACK, 0.8), sh=(0.8, 0.6))
        for s in (-1, 1):
            lift = 1.2 if step * s > 0 else 0.0
            cel(draw, Limb([(cx + s * 6.6, by - 18.0), (cx + s * 12.0, by - 14.4), (cx + s * 12.2, base - 7.0 - lift)], [2.4, 1.9, 1.6]), shade(ST_HIDE, 1.6), sh=None)
            _st_foot(draw, cx + s * 12.4, base - 6.5 - lift, 0, 1.9, far=True)
        shoulders = Ell(cx, by - 19.6, 8.2, 5.0)
        cel(draw, shoulders, shade(ST_HIDE, 1.0), sh=(1.0, 0.8),
            regions=[(Poly([(cx - 5.0, by - 26.0), (cx + 5.0, by - 26.0), (cx + 5.0, by - 12.0), (cx - 5.0, by - 12.0)]), shade(ST_BACK, 0.9))]
            + [(Poly([(cx, by - 23.4), (cx, by - 20.8), (cx + s * 9.0, by - 19.4)]), ST_STRIPE) for s in (-1, 1)])
        for s in (-1, 1):
            lift = 1.5 if step * s < 0 else 0.0
            cel(draw, Limb([(cx + s * 7.0, by - 11.0), (cx + s * 10.2, by - 6.6), (cx + s * 8.6, base - 2.2 - lift)], [3.2, 2.5, 2.0]), shade(ST_HIDE, 0.5), sh=(0.6, 0.0))
            _st_foot(draw, cx + s * 8.8, base - 1.7 - lift, 0, 2.5, claws=False)
        rump = [Ell(cx, by - 14.6, 9.4, 6.6), Ell(cx - 6.0, by - 11.8, 4.8, 5.2), Ell(cx + 6.0, by - 11.8, 4.8, 5.2)]
        saddle = Poly([(cx - 6.2, by - 24.0), (cx + 6.2, by - 24.0), (cx + 5.2, by - 15.5), (cx + 2.4, by - 9.6), (cx - 2.4, by - 9.6), (cx - 5.2, by - 15.5)])
        bars = [Poly([(cx, y - 1.4), (cx, y + 1.6), (cx + s * 9.6, y + 3.4)]) for y in (by - 19.6, by - 15.6, by - 11.8) for s in (-1, 1)]
        blob(draw, rump, ST_HIDE, sh=(1.2, 1.2), regions=_marks(rump, [(saddle, ST_BACK)] + [(b, ST_STRIPE) for b in bars], (1.2, 1.2)))
        spine = [_tuft(cx, by + y, (1.7 if i % 2 else -1.7) + step * 0.4, -4.2, 1.9) for i, y in enumerate((-12.4, -16.0, -19.6, -23.0))]
        blob(draw, spine, ST_QUILL, sh=None, lw=0.45)
        _st_tail(draw, _cubic((cx + 0.4, by - 9.8), (cx + 5.0, by - 1.0), (cx + 21.5, by - 2.0), (cx + 17.0 + step * 1.6, by - 20.0), 10), w0=1.7, w1=0.9)
        return
    # coming at the camera: the wedge of the head lowest and nearest, four lights in it; the
    # shoulders over it and the quills over them; the front legs straight down either side of
    # the head, the middle pair out beside them, the hind pair and the haunches beyond
    _st_tail(draw, _cubic((cx + 1.0, by - 18.0), (cx + 3.0, by - 26.0), (cx + 12.0 + step * 1.4, by - 22.0), (cx + 9.5 + step * 2.0, by - 30.5), 9))
    for s in (-1, 1):
        lift = 1.2 if step * s > 0 else 0.0
        cel(draw, Limb([(cx + s * 7.2, by - 14.0), (cx + s * 10.6, by - 9.6), (cx + s * 10.0, base - 6.2 - lift)], [2.4, 1.9, 1.6]), shade(ST_HIDE, 1.8), sh=None)
        _st_foot(draw, cx + s * 10.2, base - 5.7 - lift, 0, 1.9, far=True)
    cel(draw, Ell(cx, by - 17.6, 8.0, 5.2), shade(ST_BACK, 1.2), sh=(1.0, 0.8))
    quills = [_tuft(cx + k * 2.7, by - 20.2 + abs(k) * 0.7, k * 1.5, -(6.6 - abs(k) * 1.1) + step * (0.5 if k % 2 else -0.5), 1.9) for k in (-2, -1, 0, 1, 2)]
    blob(draw, quills, ST_QUILL, sh=None, lw=0.45)
    for s in (-1, 1):
        lift = 1.4 if step * s < 0 else 0.0
        cel(draw, Limb([(cx + s * 7.0, by - 14.5), (cx + s * 11.8, by - 10.0), (cx + s * 11.6, base - 3.8 - lift)], [2.6, 2.1, 1.7]), shade(ST_HIDE, 1.0), sh=(0.6, 0.0))
        _st_foot(draw, cx + s * 11.8, base - 3.3 - lift, 0, 2.2)
    chest = Ell(cx, by - 15.6, 9.6, 6.2)
    cel(draw, chest, shade(ST_HIDE, 0.8), sh=(1.2, 1.0),
        regions=_marks([chest], [(Poly([(cx - 12.0, by - 24.0), (cx + 12.0, by - 24.0), (cx + 12.0, by - 16.8), (cx - 12.0, by - 16.8)]), shade(ST_BACK, 0.6))]
                       + [(Poly([(cx + s * 6.2, by - 23.0), (cx + s * 9.0, by - 23.0), (cx + s * 7.4, by - 13.4)]), ST_STRIPE) for s in (-1, 1)], (1.2, 1.0)))
    for s in (-1, 1):
        fy = base - (1.5 if step * s < 0 else 0.0)
        cel(draw, Limb([(cx + s * 5.6, by - 10.6), (cx + s * 6.6, by - 6.0), (cx + s * 6.2, fy - 2.4)], [2.6, 2.2, 1.9]), shade(ST_HIDE, 0.4), sh=(0.6, 0.0))
        _st_foot(draw, cx + s * 6.3, fy - 1.9, 0, 2.5)
    # the head: a long narrow wedge from a brow no wider than the neck to the point of the snout
    hx, hy = cx + step * 0.5, by - 12.4
    skull = Poly([(hx - 5.6, hy - 5.0), (hx - 2.4, hy - 6.4), (hx, hy - 6.0), (hx + 2.4, hy - 6.4), (hx + 5.6, hy - 5.0), (hx + 5.0, hy - 0.6), (hx + 2.2, hy + 6.4),
                  (hx, hy + 8.0), (hx - 2.2, hy + 6.4), (hx - 5.0, hy - 0.6)])
    crown = Poly([(hx - 2.6, hy - 8.0), (hx + 2.6, hy - 8.0), (hx + 2.0, hy - 1.0), (hx, hy + 3.4), (hx - 2.0, hy - 1.0)])
    bars = [Poly([(hx + s * 2.2, hy - 5.0), (hx + s * 2.2, hy - 2.8), (hx + s * 7.0, hy - 5.6)]) for s in (-1, 1)]
    chin = Poly([(hx - 4.0, hy + 5.0), (hx + 4.0, hy + 5.0), (hx + 4.0, hy + 9.0), (hx - 4.0, hy + 9.0)])
    cel(draw, skull, ST_HIDE, sh=(1.0, 1.0), regions=_marks([skull], [(crown, ST_BACK)] + [(b, ST_STRIPE) for b in bars] + [(chin, ST_BELLY)], (1.0, 1.0)))
    for s in (-1, 1):
        _st_eye(draw, hx + s * 3.7, hy - 1.6, 1.5)
        _st_eye(draw, hx + s * 2.3, hy + 2.6, 1.1)
        Ell(hx + s * 0.9, hy + 6.2, 0.5, 0.6).draw(draw, fill=ST_STRIPE)


# ===================================================================
# SHARDLING (145) -- the Colony's crystal flats: a living crystal half a player's height, a
# faceted gem bristling with shards on three shard legs, one hot facet for an eye
# ===================================================================

# Fast and light: it hops (both stride frames are off the ground, leaning one way and then the
# other) and flings slivers from a few cells off. The flats' own crystals are magenta and violet
# and they are scenery, so this is cyan and white with deep blue shadow facets, which is also
# what holds on brown earth. Every facet is one flat tone picked by which way it faces the light
# (upper left), so it reads as cut stone and not as ice (the Glacier is a rounded, snow-capped
# man of pale ice). Its eye is the one warm thing on it, with the core's glow under the gem.
SL_WHITE = (238, 252, 255)
SL_CYAN = (116, 218, 246)
SL_BLUE = (52, 112, 210)
SL_DEEP = (30, 54, 142)
SL_INK = (24, 36, 102)
SL_HOT = ((246, 120, 52), (255, 204, 84), (255, 250, 206))
_SL_A, _SL_B, _SL_C = (SL_WHITE, SL_CYAN), (SL_CYAN, SL_BLUE), (SL_BLUE, SL_DEEP)


def _sl_shard(draw, x, y, ang, length, width, light, dark, waist=0.3, lw=0.9):
    """One shard from its root at (x, y) along `ang`: a long pointed crystal, widest `waist` of the
    way along, split down its spine into the facet toward the light and the one away from it."""
    w = width * 0.5
    a = math.radians(ang)
    lit_first = math.cos(a) - math.sin(a) > 0       # is the half on the local -y side the one toward the upper left?
    whole = [(0.0, -w * 0.55), (length * waist, -w), (length, 0.0), (length * waist, w), (0.0, w * 0.55)]
    half = [(0.0, 0.0), (length, 0.0), (length * waist, w), (0.0, w * 0.55)]
    cel(draw, Poly(xform(whole, x, y, ang)), light if lit_first else dark, sh=None,
        regions=[(Poly(xform(half, x, y, ang)), dark if lit_first else light)], line_color=SL_INK, lw=lw)


def _sl_eye(draw, x, y, w, h, tilt=0.0):
    """The eye: one facet lit from inside, a kite `w` by `h` either side of its middle."""
    def kite(k):
        return Poly(xform([(0.0, -h * k), (w * k, 0.0), (0.0, h * k), (-w * k, 0.0)], x, y, tilt))

    cel(draw, kite(1.0), SL_HOT[0], sh=None, line_color=SL_INK, lw=0.8)
    kite(0.7).draw(draw, fill=SL_HOT[1])
    kite(0.38).draw(draw, fill=SL_HOT[2])


def draw_mob_shardling(draw, ox, oy, direction, frame):
    d, back, base, cx, ph = _setup(ox, oy, direction, frame, bob=[0, 0, 0, 0])
    hop = 4.2 if ph else 0.0
    up = 15.0                       # the core over the ground, standing
    k = 1.12
    m = -1.0 if d < 0 else 1.0
    if d:
        tilt = m * (9.0 if ph > 0 else (-6.0 if ph < 0 else 0.0))
        x0 = cx - d * 1.0
    else:
        tilt = ph * 7.0
        x0 = cx + ph * 0.8
    y0 = base - up - hop

    def at(u, v):
        """A point of the crystal's own frame (its core at 0, 0; +u the way it faces, in profile) on the page."""
        return xform([(m * u, v)], x0, y0, tilt, k)[0]

    def shard(u, v, a, length, width, pair, waist=0.3):
        x, y = at(u, v)
        _sl_shard(draw, x, y, (a if m > 0 else 180.0 - a) + tilt, length * k, width * k, pair[0], pair[1], waist)

    def leg(u, v, fu, over, width, pair):
        """A leg from its root in the crystal to its point on the ground `fu` out from the middle
        (`over` up the screen from the foot line, for one that stands behind), or hanging
        under it in the air, drawn in."""
        rx, ry = at(u, v)
        fx, fy = x0 + m * fu, base - over
        if hop:
            fx, fy = x0 + m * fu * 0.7 + tilt * 0.25, base - over - 2.8
        _sl_shard(draw, rx, ry, math.degrees(math.atan2(fy - ry, fx - rx)), math.hypot(fx - rx, fy - ry), width * k, pair[0], pair[1], 0.26)

    def gem(outer, hub, dim=0):
        """The body: a cut stone, a facet from `hub` to each of its edges, each one tone by how it
        faces the light."""
        pts = [at(u, v) for (u, v) in outer]
        h = at(*hub)
        tones = (SL_WHITE, SL_CYAN, SL_BLUE, SL_DEEP)
        facets = []
        for i in range(len(pts)):
            a, b = pts[i], pts[(i + 1) % len(pts)]
            mx, my = (a[0] + b[0]) * 0.5 - h[0], (a[1] + b[1]) * 0.5 - h[1]
            light = (-mx - my) / (math.hypot(mx, my) or 1.0) / 1.4142
            t = (0 if light > 0.55 else 1 if light > -0.05 else 2 if light > -0.7 else 3) + dim
            facets.append((Poly([h, a, b]), tones[min(3, t)]))
        cel(draw, Poly(pts), SL_CYAN, sh=None, regions=facets, line_color=SL_INK, lw=0.9)

    def glow(u, v, rx, ry):
        x, y = at(u, v)
        cel(draw, Ell(x, y, rx * k, ry * k), SL_HOT[0], sh=None, line_color=SL_INK, lw=0.7)
        Ell(x, y - 0.3, rx * k * 0.62, ry * k * 0.6).draw(draw, fill=SL_HOT[1])

    front = [(-0.5, -8.0), (5.8, -4.6), (7.4, 1.6), (3.6, 7.0), (-3.4, 7.2), (-7.6, 2.0), (-6.2, -4.4)]
    if d:
        # in profile: the eye on the side it is going, the tall shards raked back behind it, a
        # prow under the eye; two legs before and one behind
        leg(3.4, 2.6, 8.4, 1.4, 4.4, _SL_C)
        shard(-1.0, -2.5, -106.0, 13.5, 7.2, _SL_B)
        shard(-3.0, -1.5, -140.0, 12.0, 6.0, _SL_C)
        shard(-3.6, 0.6, -164.0, 10.5, 5.2, _SL_C)
        shard(2.0, -3.6, -64.0, 8.6, 5.0, _SL_B)
        glow(0.4, 6.4, 4.2, 2.6)
        leg(-3.0, 3.0, -6.4, 0.0, 4.8, _SL_B)
        gem([(0.0, -7.8), (5.4, -5.0), (7.6, 0.6), (4.6, 6.6), (-2.6, 7.2), (-6.8, 2.6), (-5.8, -4.0)], (1.6, -0.4))
        leg(1.6, 3.4, 4.2, 0.0, 5.0, _SL_A)
        shard(4.8, 2.6, 16.0, 6.4, 4.2, _SL_A)
        ex, ey = at(3.9, -1.4)
        _sl_eye(draw, ex, ey, 2.5 * k, 4.0 * k, tilt)
    elif back:
        # from behind: no eye; the gem's back a tone darker, a hot seam either side of the tall
        # shard that stands up its middle, the third leg nearest and the pair beyond
        leg(-3.4, 2.6, -7.0, 2.8, 4.4, _SL_B)
        leg(3.4, 2.6, 7.0, 2.8, 4.4, _SL_C)
        shard(-2.6, -2.0, -114.0, 10.5, 6.0, _SL_B)
        shard(3.5, -1.0, -40.0, 11.5, 6.0, _SL_C)
        shard(-4.2, 0.4, -156.0, 10.5, 5.4, _SL_B)
        shard(4.2, 0.6, -8.0, 8.0, 5.0, _SL_C)
        glow(0.0, 6.6, 4.4, 2.8)
        gem(front, (0.0, -0.6), dim=1)
        for s in (-1, 1):
            seam = [at(s * 2.4, -4.6), at(s * 4.4, -1.2), at(s * 3.0, 1.4), at(s * 4.4, 4.6)]
            stroke(draw, seam, 2.0, SL_HOT[0])
            stroke(draw, seam, 0.9, SL_HOT[2])
        shard(1.0, 1.0, -82.0, 16.5, 7.4, _SL_B)
        leg(0.3, 3.0, 0.6, 0.0, 5.0, _SL_A)
    else:
        # head-on: the gem and its eye, shards standing off it all round and the tallest behind,
        # the core's glow under it between the two legs in front, the third leg behind
        shard(-1.0, -2.5, -98.0, 14.0, 7.4, _SL_B)
        shard(2.6, -2.0, -66.0, 10.5, 6.0, _SL_B)
        shard(-3.5, -1.0, -140.0, 11.5, 6.0, _SL_C)
        shard(-4.2, 0.6, -172.0, 8.0, 5.0, _SL_B)
        shard(4.2, 0.4, -24.0, 10.5, 5.4, _SL_C)
        leg(0.6, 2.5, 1.6, 2.0, 4.4, _SL_C)
        glow(0.0, 6.5, 4.2, 2.3)
        leg(-3.4, 3.0, -7.0, 0.0, 5.0, _SL_A)
        leg(3.4, 3.0, 7.0, 0.0, 5.0, _SL_B)
        gem(front, (0.0, -0.6))
        shard(-3.8, -4.4, -122.0, 7.0, 4.4, _SL_A)
        shard(4.4, -3.6, -40.0, 6.0, 4.0, _SL_A)
        ex, ey = at(0.0, -0.4)
        _sl_eye(draw, ex, ey, 3.0 * k, 4.3 * k, tilt)
    # a glint off one facet or another
    gx, gy = at(-5.4 if frame % 2 else 5.0, -11.6 if frame % 2 else -10.4)
    sparkle(draw, gx, gy, 2.2, (255, 255, 255))


# ===================================================================
# DRILL BOT (146) -- the Colony's canyons: an old mining machine nobody switched off, a squat
# hull of chipped hazard yellow on two tracked feet, one arm a great drill and the other a claw,
# a red lens in a slot, a stack puffing smoke
# ===================================================================

# Slow and heavy: as wide as its tile from the drill's collar to the claw. The Scrap Drone's kin
# (its red eye in a dark bezel, its hazard marks, its dangling claw, its plate of rust), but a
# box on the ground where that is a ball in the air. Not the Mech Pilot (a yellow suit with
# shoulders, legs and a pilot's face in a dome) nor the Sentinel (a blue-steel knight): a hull
# with no head, no legs but two treads, a slot for a face. The yellow is close to the canyons'
# brown gravel in value, so what carries it is what is on it: the dark slot, chevrons, skirt and
# treads, the pale steel of the drill, the red of the lens. The drill is its own right arm in
# every facing: the camera's left head-on, its right from behind, the near arm going right and
# the far one (seen past the hull's front) going left.
DB_YEL = (248, 198, 44)
DB_YEL_LT = (255, 230, 120)
DB_DARK = (58, 62, 92)
DB_STEEL = (208, 216, 232)
DB_CLAW = (150, 158, 182)
DB_RUST = (190, 102, 66)
DB_EYE = (255, 72, 44)
DB_EYE_HOT = (255, 226, 124)
DB_SMOKE = (214, 208, 222)
DB_CABLE = (44, 44, 72)
DB_COPPER = (236, 150, 80)
DB_INK = mix(ink(DB_YEL), DB_DARK, 0.45)


def _db_chevrons(x0, x1, y0, y1, point=1.0, step=5.0):
    """Regions: dark chevrons side by side along a band, pointing along `point`."""
    out, ym, x = [], (y0 + y1) * 0.5, x0 - step
    while x < x1 + step:
        out.append((Poly([(x, y0), (x + 2.2, y0), (x + 2.2 + 2.4 * point, ym), (x + 2.2, y1), (x, y1), (x + 2.4 * point, ym)]), DB_DARK))
        x += step
    return out


def _db_cone(draw, x, y, ang, length, w, frame, far=False, flip=1.0):
    """The drill: a cone of steel from the middle of its wide end at (x, y) along `ang`, dark
    grooves winding round it (a step along on every other frame: it turns), a dark collar behind."""
    steel = shade(DB_STEEL, 1.3) if far else DB_STEEL
    dark = shade(DB_DARK, 0.8) if far else DB_DARK
    cone = Poly(xform([(0.0, -w), (length, -0.6), (length + 0.8, 0.0), (length, 0.6), (0.0, w)], x, y, ang, 1.0, flip))
    grooves, xs = [], -2.4 + (1.75 if frame % 2 else 0.0)
    while xs < length:
        grooves.append((Poly(xform([(xs, -w - 1.0), (xs + 1.5, -w - 1.0), (xs + 4.3, w + 1.0), (xs + 2.8, w + 1.0)], x, y, ang, 1.0, flip)), shade(steel, 2.8)))
        xs += 3.5
    cel(draw, cone, steel, sh=(1.3, 1.3), regions=grooves, line_color=ink(DB_DARK))
    collar = Poly(xform(RRect(-3.6, -w - 0.5, 0.5, w + 0.5, 0.9).pts, x, y, ang, 1.0, flip))
    band = Poly(xform([(-2.4, -w - 2.0), (-1.2, -w - 2.0), (-1.2, w + 2.0), (-2.4, w + 2.0)], x, y, ang, 1.0, flip))
    cel(draw, collar, dark, sh=(0.8, 0.8), regions=[(band, shade(DB_YEL, 1.6) if far else DB_YEL)])


def _db_claw(draw, x, y, ang, gape, far=False, flip=1.0, k=1.0):
    """The claw: a wrist at (x, y) and two hooked fingers along `ang`, `gape` wider at their points."""
    col = shade(DB_CLAW, 1.2) if far else lit(DB_CLAW, 0.8)
    for s in (-1, 1):
        pts = _bez((0.4, s * 0.8), (5.0, s * (4.4 + gape)), (8.8, s * (0.6 + gape * 0.5)), 5)
        cel(draw, Limb(xform(pts, x, y, ang, k, flip), [w * k for w in (1.9, 1.9, 1.8, 1.6, 1.2, 0.6)], cap=False), col, sh=(0.6, 0.6), lw=0.8)
    cel(draw, Ell(x, y, 2.7 * k, 2.7 * k), shade(DB_DARK, 0.8) if far else DB_DARK, sh=None)


def _db_smoke(draw, x, y, frame, drift=0.0):
    """Puffs off the stack's mouth at (x, y): one as it stands, two as it strides, `drift` the
    way they are blown."""
    puffs = (((0.6, -2.8, 2.9), (-1.5, -5.2, 2.2)), ((0.8, -3.2, 3.4), (3.0, -6.4, 2.6)), ((0.6, -2.8, 2.9), (-1.5, -5.2, 2.2)),
             ((-0.6, -3.4, 3.0), (-2.6, -6.8, 2.7), (0.6, -7.4, 2.0)))[frame]
    blob(draw, [Ell(x + u + drift * -v, y + v, r, r * 0.9) for (u, v, r) in puffs], DB_SMOKE, sh=(0.8, 0.9))


def _db_stack(draw, x, top, foot, frame, drift=0.0):
    """The exhaust stack: a dark pipe from `foot` up to `top`, a flared cap, smoke off it."""
    _db_smoke(draw, x, top - 1.4, frame, drift)
    cel(draw, RRect(x - 2.9, top, x + 2.9, foot, 0.5), DB_DARK, sh=(1.3, 0.0),
        regions=[(Poly([(x - 4.0, top + 2.8), (x + 4.0, top + 2.8), (x + 4.0, top + 4.6), (x - 4.0, top + 4.6)]), DB_YEL)])
    cel(draw, Poly([(x - 4.2, top - 1.8), (x + 4.2, top - 1.8), (x + 3.2, top + 0.9), (x - 3.2, top + 0.9)]), DB_CLAW, sh=(1.0, 0.0), lw=0.8)


def _db_cable(draw, pts):
    """The cable hanging from under it: dark, a frayed copper end."""
    stroke(draw, pts, 2.4, ink(DB_CABLE))
    stroke(draw, pts, 1.3, lit(DB_CABLE, 1.6))
    ex, ey = pts[-1]
    cel(draw, Ell(ex, ey + 0.4, 1.3, 1.3), DB_COPPER, sh=None, lw=0.5)


def _db_tread_front(draw, x, base, lift, frame):
    """A tracked foot seen end on: a pod of tread, its cleats across it."""
    top = base - 10.4 - lift
    cleats, y = [], top + 1.4 + (1.4 if frame % 2 else 0.0)
    while y < base - lift - 1.0:
        cleats.append((Poly([(x - 7.0, y), (x + 7.0, y), (x + 7.0, y + 1.3), (x - 7.0, y + 1.3)]), lit(DB_DARK, 2.0)))
        y += 2.8
    cel(draw, RRect(x - 5.7, top, x + 5.7, base - lift, 2.4), DB_DARK, sh=(1.0, 0.0), regions=cleats)


def _db_tread_side(draw, x, base, lift, frame, far=False, half=10.4):
    """A tracked foot seen from the side: a short loop of tread round three wheels."""
    col = shade(DB_DARK, 0.9) if far else DB_DARK
    y0, y1 = base - 9.8 - lift, base - lift
    cleats, cx0 = [], x - half - 1.0 + (1.5 if frame % 2 else 0.0)
    while cx0 < x + half + 1.0:
        cleats += [(Poly([(cx0, y0 - 1.0), (cx0 + 1.4, y0 - 1.0), (cx0 + 1.4, y0 + 1.5), (cx0, y0 + 1.5)]), lit(col, 2.0)),
                   (Poly([(cx0, y1 - 1.5), (cx0 + 1.4, y1 - 1.5), (cx0 + 1.4, y1 + 1.0), (cx0, y1 + 1.0)]), lit(col, 2.0))]
        cx0 += 3.0
    cel(draw, RRect(x - half, y0, x + half, y1, 4.7), col, sh=(0.0, 0.9), regions=cleats)
    for k in (-1, 0, 1):
        cel(draw, Ell(x + k * (half - 4.2), base - 4.9 - lift, 2.4, 2.4), lit(col, 2.6), sh=(0.5, 0.5), lw=0.6)
        Ell(x + k * (half - 4.2), base - 4.9 - lift, 0.8, 0.8).draw(draw, fill=col)


_DB_TOP, _DB_BOT = 38.0, 9.5        # the hull's top and its foot over the ground


def _drillbot_side(draw, cx, base, d, step, frame):
    # in profile: the hull a box on its two treads, one ahead of the other in a stride; the lens
    # bulging off the front of the slot, the stack and the cable at its back; the drill reaching
    # ahead and low, the claw held up over the hull's front corner, clear of the lens, whichever
    # of the two is the near arm
    bx = cx - d * 2.5
    hb = -1.0 if step else 0.0
    top, bot = base - _DB_TOP + hb, base - _DB_BOT + hb
    flip = float(d)

    def X(u):
        return bx + d * u

    def A(a):
        return a if d > 0 else 180.0 - a

    def tread(near):
        sw = step * (1.0 if near else -1.0) * 2.2
        lift = 1.6 if sw > 0 else 0.0
        fx = X(sw + (-0.8 if near else 1.0))
        fb = base - (0.0 if near else 0.9)
        cel(draw, RRect(fx - 3.0, bot - 2.0, fx + 3.0, fb - 6.0 - lift, 1.0), shade(DB_DARK, 0.8), sh=None)
        _db_tread_side(draw, fx, fb, lift, frame, far=not near)

    def shoulder(elbow):
        cel(draw, Ell(X(1.0), top + 10.6, 4.3, 4.3), DB_DARK, sh=(0.7, 0.7))
        cel(draw, Limb([(X(1.0), top + 10.6), elbow], [3.0, 2.9], cap=True, cap0=True), DB_CLAW, sh=(0.8, 0.8))

    def drill(near):
        ey = top + (18.6 if near else 20.8) + step * 0.8
        if near:
            shoulder((X(6.8), ey - 1.8))
        _db_cone(draw, X(9.4), ey, A(13.0), 16.0, 6.0, frame, far=not near, flip=flip)

    def claw(near):
        gape = 0.9 + step * 0.9
        if near:
            elbow, wrist = (X(5.6), top + 4.4), (X(12.6), top + 0.6 - step * 1.2)
            cel(draw, Limb([elbow, wrist], [1.9, 1.7]), DB_DARK, sh=None)
            shoulder(elbow)
            cel(draw, Ell(elbow[0], elbow[1], 2.5, 2.5), DB_DARK, sh=None)
            _db_claw(draw, wrist[0], wrist[1], A(-30.0), gape, flip=flip, k=1.15)
        else:
            wrist = (X(13.4), top - 2.8 - step * 1.2)
            cel(draw, Limb([(X(6.4), top + 3.0), wrist], [1.9, 1.7]), shade(DB_DARK, 0.8), sh=None)
            _db_claw(draw, wrist[0], wrist[1], A(-30.0), gape, far=True, flip=flip)

    tread(False)
    if d > 0:
        claw(False)
        _db_stack(draw, X(-8.6), top - 6.4, top + 1.0, frame, -d * 0.3)
    else:
        drill(False)
    _db_cable(draw, _bez((X(-13.0), bot - 1.4), (X(-17.6), bot + 1.0), (X(-16.0 - step * 1.2), base - 3.4), 6))
    tread(True)
    hull = Poly([(X(-14.2), top + 1.8), (X(-12.4), top), (X(9.0), top), (X(12.2), top + 3.2), (X(12.5), bot - 2.2), (X(10.8), bot), (X(-13.0), bot),
                 (X(-14.4), bot - 1.8)])
    lid = Poly([(bx - 18.0, top - 1.0), (bx + 18.0, top - 1.0), (bx + 18.0, top + 3.4), (bx - 18.0, top + 3.4)])
    slot = Poly([(X(4.6), top + 7.0), (X(13.5), top + 7.0), (X(13.5), top + 14.6), (X(4.6), top + 14.6), (X(3.2), top + 13.0), (X(3.2), top + 8.6)])
    skirt = Poly([(bx - 18.0, bot - 3.0), (bx + 18.0, bot - 3.0), (bx + 18.0, bot + 1.0), (bx - 18.0, bot + 1.0)])
    rust = Poly([(X(-16.0), bot - 19.2), (X(-9.6), bot - 18.0), (X(-7.0), bot - 14.2), (X(-9.8), bot - 10.6), (X(-16.0), bot - 10.6)])
    dent = Poly([(X(-4.4), top - 1.0), (X(1.6), top - 1.0), (X(0.2), top + 4.6), (X(-1.6), top + 5.6), (X(-3.6), top + 4.2)])
    chip = Poly([(X(6.4), top - 1.0), (X(9.6), top - 1.0), (X(13.5), top + 3.2), (X(13.5), top + 6.4), (X(10.6), top + 3.0)])
    slats = [Poly([(X(-11.6), top + y), (X(-5.0), top + y), (X(-5.0), top + y + 1.6), (X(-11.6), top + y + 1.6)]) for y in (7.2, 9.9, 12.6)]
    cel(draw, hull, DB_YEL, sh=(1.5, 1.3), line_color=DB_INK,
        regions=_marks([hull], [(lid, DB_YEL_LT)], (1.5, 1.3)) + _db_chevrons(bx - 17.0, bx + 17.0, bot - 10.2, bot - 4.2, d, 5.4)
        + [(skirt, DB_DARK), (rust, DB_RUST), (chip, DB_CLAW), (slot, DB_DARK), (dent, shade(DB_YEL, 1.3))] + [(s, DB_DARK) for s in slats])
    stroke(draw, [(X(2.4), top + 15.6), (X(2.4), bot - 11.0)], 0.6, shade(DB_YEL, 2.6))
    for (u, v) in ((-13.2, bot - 16.6), (-10.2, bot - 12.4)):
        Ell(X(u), v, 0.7, 0.7).draw(draw, fill=shade(DB_RUST, 2.6))
    cel(draw, Ell(X(12.2), top + 10.8, 2.6, 3.4), DB_EYE, sh=(0.5, 0.5), lw=0.6, line_color=ink(DB_DARK))
    Ell(X(13.0), top + 10.4, 1.2, 2.0).draw(draw, fill=DB_EYE_HOT)
    if d > 0:
        drill(True)
    else:
        _db_stack(draw, X(-8.6), top - 6.4, top + 2.8, frame, -d * 0.3)
        claw(True)


def draw_mob_drillbot(draw, ox, oy, direction, frame):
    d, back, base, cx, ph = _setup(ox, oy, direction, frame, bob=[0, 0, 0, 0])
    step = float(ph)
    if d:
        _drillbot_side(draw, cx, base, d, step, frame)
        return
    # head-on and from behind: the hull between its two arms, the weight going over onto the
    # planted tread each stride. Head-on it is the slot and the lens, which looks the way the
    # weight goes; from behind a grille, a plate of rust bolted on and the stack before the hull
    m = -1.0 if back else 1.0           # its left side: the camera's right head-on, the camera's left from behind
    hx = cx + step * 0.5
    hb = -1.0 if step else 0.0
    top, bot = base - _DB_TOP + hb, base - _DB_BOT + hb
    _db_cable(draw, _bez((hx - m * 2.0, bot - 1.0), (hx - m * 3.6, base - 6.0), (hx - m * 3.0 + step * 1.2, base - 3.2), 6))
    for s in (-1, 1):
        lift = 1.6 if step * s > 0 else 0.0
        fx = cx + s * 10.2
        cel(draw, RRect(fx - 3.0, bot - 2.0, fx + 3.0, base - 7.0 - lift, 1.0), shade(DB_DARK, 0.8), sh=None)
        _db_tread_front(draw, fx, base, lift, frame)
    for s in (-1, 1):
        cel(draw, Ell(hx + s * 17.0, top + 9.8, 3.6, 4.4), DB_DARK, sh=(0.7, 0.7))
    if not back:
        _db_stack(draw, hx + m * 9.6, top - 6.4, top + 1.0, frame)
    hull = Poly([(hx - 14.2, top), (hx + 14.2, top), (hx + 16.4, top + 2.6), (hx + 16.6, bot - 2.2), (hx + 14.6, bot), (hx - 14.6, bot), (hx - 16.6, bot - 2.2),
                 (hx - 16.4, top + 2.6)])
    lid = Poly([(hx - 18.0, top - 1.0), (hx + 18.0, top - 1.0), (hx + 18.0, top + 3.4), (hx - 18.0, top + 3.4)])
    skirt = Poly([(hx - 18.0, bot - 3.0), (hx + 18.0, bot - 3.0), (hx + 18.0, bot + 1.0), (hx - 18.0, bot + 1.0)])
    rust = Poly([(hx + m * 8.0, bot - 17.6), (hx + m * 13.0, bot - 19.4), (hx + m * 18.0, bot - 15.4), (hx + m * 18.0, bot - 10.8), (hx + m * 10.6, bot - 10.8),
                 (hx + m * 7.2, bot - 13.6)])
    dent = Poly([(hx - m * 10.6, top - 1.0), (hx - m * 4.6, top - 1.0), (hx - m * 6.0, top + 4.6), (hx - m * 7.8, top + 5.6), (hx - m * 9.8, top + 4.2)])
    chips = [Poly([(hx + m * 11.0, top - 1.0), (hx + m * 17.0, top - 1.0), (hx + m * 17.0, top + 6.4), (hx + m * 13.8, top + 3.4)]),
             Poly([(hx - m * 18.0, top + 11.0), (hx - m * 14.8, top + 12.6), (hx - m * 15.4, top + 15.4), (hx - m * 18.0, top + 16.2)])]
    cel(draw, hull, DB_YEL, sh=(1.5, 1.3), line_color=DB_INK,
        regions=_marks([hull], [(lid, DB_YEL_LT)], (1.5, 1.3)) + _db_chevrons(hx - 17.0, hx + 17.0, bot - 10.2, bot - 4.2, 1.0, 5.4)
        + [(skirt, DB_DARK), (rust, DB_RUST), (dent, shade(DB_YEL, 1.3))] + [(c, DB_CLAW) for c in chips])
    for (u, v) in ((9.4, bot - 15.8), (14.4, bot - 12.6)):
        Ell(hx + m * u, v, 0.7, 0.7).draw(draw, fill=shade(DB_RUST, 2.6))
    if back:
        # the back: a grille on its right, a plate of rust riveted on askew on its left, the stack
        gx0, gx1 = hx + 2.6, hx + 12.0
        cel(draw, RRect(gx0, top + 7.0, gx1, top + 16.0, 1.2), DB_DARK, sh=None)
        for v in (9.0, 11.5, 14.0):
            stroke(draw, [(gx0 + 1.8, top + v), (gx1 - 1.8, top + v)], 1.2, lit(DB_DARK, 2.6))
        px, py = hx - 5.0, top + 13.6
        plate = Poly(_rot(RRect(px - 5.0, py - 3.8, px + 5.0, py + 3.8, 1.0).pts, px, py, -7.0))
        cel(draw, plate, DB_RUST, sh=(0.7, 0.7))
        for (u, v) in _rot([(px + a, py + b) for (a, b) in ((-3.7, -2.6), (3.7, -2.6), (-3.7, 2.6), (3.7, 2.6))], px, py, -7.0):
            Ell(u, v, 0.7, 0.7).draw(draw, fill=shade(DB_RUST, 2.6))
        _db_stack(draw, hx + m * 9.6, top - 6.4, top + 3.0, frame)
    else:
        # the face: a dark slot across the hull and one red lens in it
        cel(draw, RRect(hx - 11.6, top + 7.0, hx + 11.6, top + 14.6, 1.8), DB_DARK, sh=None)
        lx, ly = hx + step * 4.4, top + 10.8
        cel(draw, Ell(lx, ly, 3.2, 3.2), DB_EYE, sh=(0.7, 0.7), lw=0.6)
        Ell(lx, ly, 1.7, 1.7).draw(draw, fill=DB_EYE_HOT)
        Ell(lx - 1.3, ly - 1.4, 0.8, 0.7).draw(draw, fill=(255, 250, 240))
        stroke(draw, [(hx - m * 4.0, top + 15.6), (hx - m * 4.0, bot - 11.0)], 0.6, shade(DB_YEL, 2.6))
    # the arms, hung off the hull's shoulders before its lower corners: the drill on its right,
    # the claw on its left
    sd, sc = -m, m
    ey = top + 15.6 + step * sd * 0.8
    cel(draw, Limb([(hx + sd * 17.6, top + 10.4), (hx + sd * 17.6, ey)], [3.0, 2.8], cap=True, cap0=True), DB_CLAW, sh=(0.8, 0.6))
    _db_cone(draw, hx + sd * 17.4, ey + 3.8, 90.0 + sd * 2.0, 16.6, 5.6, frame)
    elbow = (hx + sc * 18.6, top + 15.6)
    wrist = (hx + sc * 18.6, top + 21.8 - step * sc * 1.0)
    cel(draw, Limb([elbow, wrist], [1.9, 1.7]), DB_DARK, sh=None)
    cel(draw, Limb([(hx + sc * 17.6, top + 10.4), elbow], [3.0, 2.8], cap=True, cap0=True), DB_CLAW, sh=(0.8, 0.6))
    cel(draw, Ell(elbow[0], elbow[1] + 0.8, 2.6, 2.6), DB_DARK, sh=None)
    _db_claw(draw, wrist[0], wrist[1], 90.0, 0.4 + step * sc * 0.8, k=1.15)


# ===================================================================
# DUSTWORM (147) -- the Colony's dust plain: a fat ringed worm reared up out of a mound of
# broken earth, grey-violet, dark plates down its back, a pale underside, a round mouth ringed
# with teeth and no eyes
# ===================================================================

# Slow and heavy, as tall as the frame. It never leaves the ground: the mound is on the foot
# line in every frame and facing, a heap of clods a tone darker than the plain it broke, and
# the body sways over it, one way in one stride frame and the other in the next, with a clod
# thrown up on the side it goes. Head-on it leans at the camera, so the mouth is a ring of
# teeth looking at you over the pale belly; from behind it is the plates and no mouth; in
# profile a question mark, the mouth turned a little to the camera so its teeth still show.
# Nothing like the Serpent (a green cobra, hooded and eyed): fat, ringed, blind.
DW_BODY = (132, 116, 184)
DW_PLATE = (66, 56, 112)
DW_BELLY = (236, 224, 238)
DW_LIP = (232, 124, 154)
DW_MAW = (74, 24, 56)
DW_THROAT = (36, 12, 34)
DW_BRISTLE = (50, 40, 88)
DW_EARTH = (128, 86, 68)
DW_EARTH_LT = (176, 126, 92)


def _dw_mouth(draw, x, y, ang, along, across, n=10):
    """The mouth: a fleshy ring `along` by `across` (its long way square to `ang`), dark inside,
    teeth all round it pointing at its middle."""
    cel(draw, _oval(x, y, along, across, ang), DW_LIP, sh=(0.9, 0.9))
    ix, iy = along * 0.74, across * 0.74
    cel(draw, _oval(x, y, ix, iy, ang), DW_MAW, sh=None, lw=0.7)
    _oval(x, y, ix * 0.42, iy * 0.42, ang).draw(draw, fill=DW_THROAT)
    for k in range(n):
        a = math.radians(360.0 * k / n + 18.0)
        ca, sa = math.cos(a), math.sin(a)
        root, tip = (ix * ca, iy * sa), (ix * 0.6 * ca, iy * 0.6 * sa)
        # a tooth's root lies along the rim, so it is narrower where the rim is seen edge on
        tx, ty = -sa * ix, ca * iy
        ln = math.hypot(tx, ty) or 1.0
        w = 0.95 * ln / max(ix, iy)
        tx, ty = tx / ln * w, ty / ln * w
        Poly(xform([(root[0] + tx, root[1] + ty), tip, (root[0] - tx, root[1] - ty)], x, y, ang)).draw(draw, fill=TOOTH)


def _dw_clod(x, y, w, h, lean=0.0):
    """One clod of broken earth: an angular lump `w` across and `h` high, standing on (x, y)."""
    return Poly([(x - w * 0.5, y), (x - w * 0.42 + lean, y - h * 0.62), (x - w * 0.08 + lean, y - h), (x + w * 0.34 + lean, y - h * 0.78), (x + w * 0.5, y - h * 0.2),
                 (x + w * 0.44, y)])


def _dw_mound(draw, cx, base, f, step, layer):
    """The mound it stands in: clods of the plain's earth, a tone darker than the plain, heaved
    up round it. "back" is the far rim, drawn before the worm; "front" the near one, drawn over
    its foot, and the clods lying loose either side (one thrown up on the side the body sways
    to). `f` is the side its biggest clods are on."""
    if layer == "back":
        for (u, w, h, lean) in ((-15.0, 8.0, 6.4, 0.8), (14.6, 8.6, 7.0, -0.8), (-7.4, 9.0, 7.6, 0.4), (7.0, 9.0, 7.2, -0.4), (0.0, 9.0, 6.6, 0.0)):
            cel(draw, _dw_clod(cx + f * u, base - 3.4, w, h, f * lean), shade(DW_EARTH, 1.2), sh=(0.8, 0.6))
        return
    cel(draw, Ell(cx, base - 2.4, 17.6, 2.8), shade(DW_EARTH, 0.7), sh=None)
    lumps = ((-16.4, 8.0, 5.4, 0.9, 1), (15.0, 9.0, 6.0, -0.6, 0), (-9.6, 9.4, 7.2, 0.5, 0), (-1.8, 8.4, 5.4, -0.3, 1), (6.4, 9.8, 7.6, 0.4, 1), (20.2, 5.0, 3.6, -0.3, 1))
    for (u, w, h, lean, k) in lumps:
        clod = _dw_clod(cx + f * u, base + 0.3, w, h, f * lean)
        col = DW_EARTH if k else mix(DW_EARTH, DW_EARTH_LT, 0.35)
        cel(draw, clod, col, sh=(0.9, 0.7), regions=[(_Band([clod], (0.6, 1.4)), lit(col, 1.5))])
    for s in (-1, 1):
        fly = 4.2 if step * s > 0 else 0.0
        x, y = cx + s * (22.0 + (0.4 if fly else 0.0)), base - 1.7 - fly
        cel(draw, Poly([(x - 1.8, y + 0.9), (x - 1.3, y - 1.3), (x + 0.7, y - 1.8), (x + 1.9, y - 0.2), (x + 1.3, y + 1.4)]), DW_EARTH, sh=(0.6, 0.6), lw=0.8)


def _dustworm_side(draw, cx, base, d, step):
    bx = cx - d * 1.5
    key = ((-1.4, -7.0), (-4.5, -13.5), (-5.6, -22.5), (-3.6, -31.5), (1.6, -38.4), (7.6, -41.6), (11.6, -40.4))
    path = []
    for i, (u, v) in enumerate(key):
        t = i / 6.0
        path.append((bx + d * (u + step * 2.4 * t ** 1.5), base + v + step * 1.2 * t * t))
    spine = _resample(_smooth(path), 5.5)
    fr = _frames(spine)
    n = len(spine)
    widths = [10.8 - 2.0 * j / (n - 1.0) for j in range(n)]
    _dw_mound(draw, cx, base, d, step, "back")
    rings = [_oval(x, y, 4.9, w, math.degrees(math.atan2(ty, tx))) for (x, y), w, ((tx, ty), _) in zip(spine, widths, fr)]
    # the plates: one to a ring down the side away from the way it faces, standing a little proud
    plates = []
    for j in range(1, n):
        (x, y), w, ((tx, ty), (nx, ny)) = spine[j], widths[j], fr[j]
        bxn, byn = -d * nx, -d * ny
        plates.append(Poly([(x + tx * t + bxn * b, y + ty * t + byn * b) for (t, b) in
                            ((-2.9, w * 0.34), (-3.3, w + 0.2), (-1.0, w + 1.7), (2.3, w + 1.4), (3.5, w - 0.8), (2.9, w * 0.34))]))
    for j in (2, 4, 6):
        if j < n:
            (x, y), w, ((tx, ty), (nx, ny)) = spine[j], widths[j], fr[j]
            cel(draw, _tuft(x - d * nx * (w - 0.6) - tx * 2.6, y - d * ny * (w - 0.6) - ty * 2.6, -d * nx * 4.6 - tx * 1.6, -d * ny * 4.6 - ty * 1.6, 1.2), DW_BRISTLE,
                sh=None, lw=0.5)
    belly = _ribbon(spine, widths, 0.2 * d, 1.4 * d)
    shapes = rings + plates
    creases = [(_Band([rings[j]], (fr[j][0][0] * 1.4, fr[j][0][1] * 1.4)), shade(DW_BODY, 1.7)) for j in range(1, n)]
    bcreases = [(_Clip(_Band([rings[j]], (fr[j][0][0] * 1.4, fr[j][0][1] * 1.4)), belly), shade(DW_BELLY, 2.0)) for j in range(1, n)]
    blob(draw, shapes, DW_BODY, sh=(1.3, 1.1), regions=creases + _marks(shapes, [(belly, DW_BELLY)], (1.3, 1.1)) + bcreases
         + _marks(shapes, [(p, DW_PLATE) for p in plates], (1.3, 1.1)))
    (ex, ey), ((tx, ty), (nx, ny)) = spine[-1], fr[-1]
    for b in (0.5, 0.86):
        cel(draw, _tuft(ex + d * nx * widths[-1] * b - tx * 1.0, ey + d * ny * widths[-1] * b - ty * 1.0, d * nx * 3.6 + tx * 1.0, d * ny * 3.6 + ty * 1.0, 1.1), DW_BRISTLE,
            sh=None, lw=0.5)
    _dw_mouth(draw, ex + tx * 3.4, ey + ty * 3.4, math.degrees(math.atan2(ty, tx)), 5.4, 8.6)
    _dw_mound(draw, cx, base, d, step, "front")


def draw_mob_dustworm(draw, ox, oy, direction, frame):
    d, back, base, cx, ph = _setup(ox, oy, direction, frame, bob=[0, 0, 0, 0])
    step = float(ph)
    if d:
        _dustworm_side(draw, cx, base, d, step)
        return
    sway = step
    n = 7
    segs = []
    for i in range(n):
        t = i / (n - 1.0)
        segs.append((cx + sway * 4.4 * t ** 1.6, base - 5.0 - 36.0 * t, 12.6 - 1.4 * t + (0.5 if i % 2 == 0 else 0.0)))
    rings = [Ell(x, y, rx, 5.0) for (x, y, rx) in segs]
    hx, hy = segs[-1][0] + sway * 0.6, segs[-1][1] - 2.0
    head = Ell(hx, hy, 11.2, 8.8)
    shapes = rings + [head]
    _dw_mound(draw, cx, base, 1, step, "back")
    for (i, s) in ((1, -1), (2, 1), (3, -1), (5, 1)):
        x, y, rx = segs[i]
        cel(draw, _tuft(x + s * (rx - 0.8), y + 0.6, s * 4.6, -1.8, 1.2), DW_BRISTLE, sh=None, lw=0.5)
    if back:
        # from behind: a plate to a ring down the back, each lapping the one under it, and a
        # bigger one over the head; the rings show either side of them
        creases = [(_Band([rings[i]], (0.0, 1.4)), shade(DW_BODY, 1.7)) for i in range(n)]
        plates, rims = [], []
        for (x, y, rx) in segs:
            p = Poly([(x - 8.2, y - 2.6), (x - 4.0, y - 4.4), (x, y - 4.9), (x + 4.0, y - 4.4), (x + 8.2, y - 2.6), (x + 7.0, y + 1.8), (x, y + 3.6), (x - 7.0, y + 1.8)])
            plates += _marks(shapes, [(p, DW_PLATE)], (1.4, 1.2)) + [(_Band([p], (0.0, -1.2)), lit(DW_PLATE, 2.2))]
        cap = Poly([(hx - 9.4, hy + 1.6), (hx - 8.0, hy - 5.6), (hx, hy - 10.0), (hx + 8.0, hy - 5.6), (hx + 9.4, hy + 1.6), (hx, hy + 5.0)])
        plates += _marks(shapes, [(cap, DW_PLATE)], (1.4, 1.2)) + [(_Band([cap], (0.0, -1.2)), lit(DW_PLATE, 2.2))]
        blob(draw, shapes, DW_BODY, sh=(1.4, 1.2), regions=creases + plates)
    else:
        # head-on: leaning at the camera, the mouth over the pale belly, the back's plates a
        # dark hood over the top of the head
        belly = Limb([(x, y) for (x, y, rx) in segs] + [(hx, hy + 2.0)], [7.0] * n + [6.2], cap=False)
        creases = [(_Band([rings[i]], (0.0, -1.4)), shade(DW_BODY, 1.7)) for i in range(1, n)]
        bcreases = [(_Clip(_Band([rings[i]], (0.0, -1.4)), belly), shade(DW_BELLY, 2.0)) for i in range(1, n)]
        hood = Poly([(hx - 13.0, hy - 12.0), (hx + 13.0, hy - 12.0), (hx + 13.0, hy - 1.6), (hx + 9.0, hy - 3.4), (hx - 9.0, hy - 3.4), (hx - 13.0, hy - 1.6)])
        blob(draw, shapes, DW_BODY, sh=(1.4, 1.2), regions=creases + _marks(shapes, [(belly, DW_BELLY)], (1.4, 1.2)) + bcreases + _marks(shapes, [(hood, DW_PLATE)], (1.4, 1.2)))
        _dw_mouth(draw, hx, hy + 1.8, 0.0, 8.3, 7.9)
    _dw_mound(draw, cx, base, 1, step, "front")


MOB_COLONY_DRAW_FUNCTIONS = {
    'mob_stalker': draw_mob_stalker,
    'mob_shardling': draw_mob_shardling,
    'mob_drillbot': draw_mob_drillbot,
    'mob_dustworm': draw_mob_dustworm,
}


def main():
    for name, draw_func in MOB_COLONY_DRAW_FUNCTIONS.items():
        generate_character(name, draw_func=draw_func)


if __name__ == "__main__":
    main()
