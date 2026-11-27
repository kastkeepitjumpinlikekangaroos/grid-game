#!/usr/bin/env python3
"""The mobs of the Tundra's sub-areas (design/mmo.md, *Mobs*): one for each of its lands besides the
zone's first, which is in generate_mobs_north.py, _middle.py or _south.py.

A mob is a character nobody plays: a sheet as every character has, four facings by four frames,
drawn with the same kit and held to the same rules (scripts/SPRITES.md, *The mobs*). The Tundra's
first is the Yeti (generate_mobs_north.py), slate blue because it stands on snow. These four live
on the same snow and ice and are its family: nothing of any of them is white against the ground,
each has one hot colour the Yeti has not, and none has the roster's big eye.

- the Penguin, of the ice fields, quick and light: a rockhopper a character's waist high,
  blue-black with a white belly inside its own dark edge, an orange beak and feet, yellow brow
  tufts slanted down over small red eyes. It waddles leaning forward with its flippers held out;
- the Crag Ram, of the crags, quick and light: a stocky ball of grey-brown shag on short dark
  legs, a dark face, and a great ridged curl of ochre horn either side of it. Its head goes down
  to butt on every stride;
- the Snow Monkey, of the hot springs, quick and light, and it throws: a small macaque puffed up
  in grey-tan fur, a bare red face under a heavy brow, a stub of a tail, going on three limbs
  with a snowball held up in its right hand;
- the Snowman, of the snowfields, slow and heavy: three great balls of snow as wide and tall as
  its tile, leaning forward, coal-rimmed hollows for eyes with a cold light in them, a jagged
  coal mouth, a carrot, arms of bare branches ending in twig claws, a battered hat and a red
  scarf. Its snow is pale blue with a strong blue shadow and a dark blue line, since snow is
  what it stands on.

    python3 scripts/generate_mobs_tundra.py      # -> sprites/mob_*.png for these (run from the repo's root)
    python3 scripts/generate_mobs.py            # every mob
"""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from sprite_base import (
    Ell, Fixed, Limb, Poly, arc_pts, bez as _bez, blob, cel, clipped, creature_setup as _setup, generate_character, ink, shade, stroke,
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
    """Regions for a mass of `shapes` shaded by `sh`: each marking on it, (shape, colour) or
    (shape, colour, its shadow tone), and its shadow tone where the mass's shadow band crosses it
    (a region is laid flat over the shading, so a marking on the shadow side would otherwise come
    out unshaded)."""
    out = []
    for m in marks:
        mark, col = m[0], m[1]
        out += [(mark, col), (_MarkShade(shapes, sh, mark), m[2] if len(m) > 2 else shade(col))]
    return out


def _tuft(x, y, dx, dy, w):
    """A lock of fur or a feather: a spike rooted at (x, y), `w` either side of it, its point at
    (x + dx, y + dy). One of a mass's shapes, so a coat's edge is ragged and its line unbroken."""
    ln = math.hypot(dx, dy) or 1.0
    nx, ny = -dy / ln * w, dx / ln * w
    return Poly([(x + nx, y + ny), (x + dx, y + dy), (x - nx, y - ny)])


class _Pose(object):
    """A body's own frame on the page: its origin at (x, y), `u` forward (toward `d`; to the
    right when d is 1) and `v` down, the whole turned by `ang` degrees so that its top goes
    forward. What rocks, leans or bows is drawn through one of these and moved as a piece."""

    def __init__(self, x, y, d=1, ang=0.0):
        a = math.radians(ang)
        self.x, self.y, self.d, self.ang, self.c, self.s = x, y, (d or 1), ang, math.cos(a), math.sin(a)

    def at(self, u, v):
        return (self.x + self.d * (u * self.c - v * self.s), self.y + u * self.s + v * self.c)

    def pts(self, pts):
        return [self.at(u, v) for (u, v) in pts]

    def poly(self, pts):
        return Poly(self.pts(pts))

    def ell(self, u, v, rx, ry, n=None):
        return Poly(self.pts(arc_pts(u, v, rx, ry, 0.0, 360.0, n)[:-1]))

    def limb(self, pts, widths, cap=True, cap0=False):
        return Limb(self.pts(pts), widths, cap=cap, cap0=cap0)

    def tuft(self, u, v, du, dv, w):
        (x, y), (tx, ty) = self.at(u, v), self.at(u + du, v + dv)
        return _tuft(x, y, tx - x, ty - y, w)

    def sub(self, u, v, ang=0.0):
        """A frame of its own for something carried at (u, v): a head, a hat."""
        x, y = self.at(u, v)
        return _Pose(x, y, self.d, self.ang + ang)


# ===================================================================
# PENGUIN -- the ice fields' mob: a rockhopper, small and upright, blue-black over a white belly,
# an orange beak and feet, angry yellow brow tufts over small red eyes
# ===================================================================

# It lives on pale ice with snow on it, so the white of it is all inside: the belly is a bib the
# dark coat goes round, head-on and from behind, and in profile its front edge is the coat's own
# dark line. Blue-black where the Yeti is slate blue; the yellow tufts and the orange beak and
# feet are what is seen first. A head as big as its body, as everything here has.
PEN = (38, 46, 84)
PEN_DK = (24, 28, 58)
PEN_LT = (78, 98, 152)
PEN_BELLY = (246, 248, 252)
PEN_BELLY_SH = (164, 186, 226)
PEN_BEAK = (255, 136, 40)
PEN_FOOT = (255, 150, 84)
PEN_BROW = (255, 220, 60)
PEN_EYE = (236, 50, 46)
PEN_PUPIL = (36, 14, 30)


def _pen_eye(draw, xy, r=1.6):
    x, y = xy
    Ell(x, y, r, r * 0.95).draw(draw, fill=PEN_EYE)
    Ell(x + 0.1, y + 0.15, r * 0.5, r * 0.55).draw(draw, fill=PEN_PUPIL)
    Ell(x - r * 0.4, y - r * 0.35, 0.45, 0.45).draw(draw, fill=(255, 226, 214))


def _pen_foot(draw, x, y, d=0, far=False):
    col = shade(PEN_FOOT, 0.9) if far else PEN_FOOT
    cel(draw, Poly(arc_pts(x + d * 1.4, y + 1.5, 4.0, 3.0, 180, 360, 10)), col, sh=(0.0, 0.7))
    for k in (-1.3, 1.3):
        stroke(draw, [(x + d * 1.4 + k, y - 0.1), (x + d * 1.4 + k * 1.2, y + 1.1)], 0.5, shade(PEN_FOOT, 2.6))


def _pen_brows(draw, shapes):
    blob(draw, shapes, PEN_BROW, sh=(0.5, 0.6), lw=0.5)


def _penguin_side(draw, cx, base, d, step):
    # waddling in profile: leaning forward, the beak out before it, the white belly its front, the
    # near flipper held out behind the back and beating, the far one's tip showing before the belly
    p = _Pose(cx - d * 2.4, base - (0.5 if step else 0.0), d, 9.0 + abs(step) * 3.0)
    for near in (False, True):
        sw = step * (1.0 if near else -1.0)
        lift = 1.5 if sw > 0 else 0.0
        _pen_foot(draw, p.x + d * ((0.2 if near else 2.0) + sw * 2.6), base - 1.5 - lift, d, far=not near)
    # the far flipper, before the belly
    cel(draw, p.limb([(2.4, -16.4), (6.6, -13.6), (10.6, -10.6 + step * 2.2)], [2.2, 2.4, 0.7], cap=False), PEN_DK, sh=None)
    body = [p.ell(-0.5, -10.8, 7.8, 10.2), p.ell(1.6, -20.6, 7.2, 6.6), p.tuft(-6.0, -4.8, -3.8, 2.6, 2.5),
            p.tuft(0.8, -26.4, -2.2, -3.8, 1.9), p.tuft(-2.2, -25.4, -3.8, -2.8, 1.9)]
    belly = p.poly(_bez((7.4, -18.6), (2.6, -17.6), (1.2, -12.0), 5) + _bez((1.2, -12.0), (0.6, -5.0), (-3.6, -0.6), 5)[1:] + [(-3.6, 3.0), (14.0, 3.0), (14.0, -18.6)])
    blob(draw, body, PEN, sh=(1.2, 1.2), tone=PEN_DK,
         regions=[(_Band(body, (1.3, 1.3)), PEN_LT)] + _marks(body, [(belly, PEN_BELLY, PEN_BELLY_SH)], (1.6, 1.4)))
    # the beak: thick, a little hooked
    cel(draw, p.poly([(7.2, -22.4), (10.6, -22.0), (13.2, -19.8), (10.6, -18.6), (7.0, -18.8)]), PEN_BEAK, sh=(0.0, 1.1))
    stroke(draw, p.pts([(7.8, -20.5), (11.6, -20.1)]), 0.5, shade(PEN_BEAK, 3.0))
    _pen_eye(draw, p.at(4.5, -21.4))
    _pen_brows(draw, [p.limb([(7.6, -22.8), (4.4, -24.2), (0.6, -25.0)], [0.9, 1.2, 1.3], cap=False),
                      p.tuft(0.8, -25.0, -5.0, -1.8, 1.5), p.tuft(0.4, -24.2, -5.4, 1.8, 1.5), p.tuft(0.6, -23.6, -3.6, 4.0, 1.3)])
    # the near flipper: out behind the back, beating against the stride
    tip = (-11.2, -10.6 - step * 2.6)
    cel(draw, p.limb([(0.4, -16.8), (-4.6, -13.8 - step * 0.8), (-8.6, -11.8 - step * 1.8), tip], [2.5, 3.0, 2.2, 0.7], cap=False), PEN, sh=(0.8, 0.8), tone=PEN_DK,
        hi=(0.7, 0.7), hi_tone=PEN_LT)


def draw_mob_penguin(draw, ox, oy, direction, frame):
    d, back, base, cx, ph = _setup(ox, oy, direction, frame, bob=[0, 0, 0, 0])
    step = float(ph)
    if d:
        _penguin_side(draw, cx, base, d, step)
        return
    # head-on and from behind: an egg under a head as wide as it is, rocking from foot to foot, the
    # flippers held out and going up and down in turn. Head-on it is the bib, the beak and the
    # brows; from behind, a dark back with the white showing down each flank, the tail, and the
    # tufts standing out either side of the head.
    p = _Pose(cx + step * 1.0, base - (0.5 if step else 0.0), 1, step * 6.0)
    for s in (-1, 1):
        lift = 1.6 if step * s < 0 else 0.0
        _pen_foot(draw, cx + s * 4.6 + step * 0.5, base - 1.5 - lift)
    for s in (-1, 1):
        up = step * s          # the side it rocks toward: that flipper goes down, the other up
        tip = (s * (14.6 - up * 0.4), -9.6 + up * 2.6)
        cel(draw, p.limb([(s * 6.8, -16.6), (s * 10.4, -14.2 + up * 1.0), (s * (12.8 - up * 0.2), -11.6 + up * 2.0), tip], [2.4, 2.9, 2.2, 0.7], cap=False), PEN, sh=(0.8, 0.8),
            tone=PEN_DK, hi=(0.7, 0.7), hi_tone=PEN_LT)
    body = [p.ell(0.0, -10.6, 8.8, 9.9), p.ell(0.0, -20.4, 7.8, 6.6),
            p.tuft(-2.4, -26.0, -1.6, -3.4, 1.8), p.tuft(0.2, -26.6, 0.2, -3.9, 1.9), p.tuft(2.6, -26.0, 1.8, -3.2, 1.8)]
    if back:
        body.append(p.poly([(-3.4, -3.6), (3.4, -3.6), (0.0, 1.0)]))
        flanks = p.poly([(-12.0, -11.0), (12.0, -11.0), (12.0, 2.0), (-12.0, 2.0)])
        spine = p.ell(0.0, -10.6, 6.2, 11.6)
        blob(draw, body, PEN, sh=(1.2, 1.2), tone=PEN_DK,
             regions=_marks(body, [(flanks, PEN_BELLY, PEN_BELLY_SH), (spine, PEN, PEN_DK)], (1.2, 1.2)) + [(_Band(body, (1.3, 1.3)), PEN_LT)])
        for s in (-1, 1):
            _pen_brows(draw, [p.tuft(s * 5.2, -23.0, s * 6.0, -2.8, 1.5), p.tuft(s * 5.6, -22.2, s * 6.4, 1.0, 1.5), p.tuft(s * 5.6, -21.4, s * 4.6, 3.8, 1.3)])
        return
    belly = p.poly(arc_pts(0.0, -9.4, 6.3, 8.6, 0, 360, 20))
    blob(draw, body, PEN, sh=(1.2, 1.2), tone=PEN_DK,
         regions=[(_Band(body, (1.3, 1.3)), PEN_LT)] + _marks(body, [(belly, PEN_BELLY, PEN_BELLY_SH)], (1.6, 1.4)))
    cel(draw, p.poly([(-2.3, -19.8), (0.0, -21.0), (2.3, -19.8), (0.0, -15.6)]), PEN_BEAK, sh=(0.7, 0.7))
    for s in (-1, 1):
        _pen_eye(draw, p.at(s * 3.7, -21.0))
        _pen_brows(draw, [p.limb([(s * 1.2, -21.9), (s * 4.0, -23.4), (s * 6.6, -24.4)], [0.8, 1.2, 1.3], cap=False),
                          p.tuft(s * 6.2, -24.4, s * 5.0, -2.8, 1.5), p.tuft(s * 6.6, -23.6, s * 5.4, 0.8, 1.5), p.tuft(s * 6.6, -23.0, s * 3.8, 3.6, 1.3)])


# ===================================================================
# CRAG RAM -- the crags' mob: a stocky ball of grey-brown shag on short dark legs, a dark face
# between two great ridged curls of ochre horn. Its head goes down to butt on every stride.
# ===================================================================

# It lives on snow and on the crags' grey-brown gravel, so its coat is a cool grey-brown darker
# than either, its face and legs darker again, and the horns (the Yeti's, grown into a full curl)
# the one warm thing on it: ochre deep enough to hold on snow, ridged dark enough to hold on
# gravel. Lower and rounder than the Boar, with no crest and no snout: the horns are the animal.
RAM = (120, 102, 106)
RAM_DK = (82, 66, 80)
RAM_LT = (184, 164, 148)
RAM_FACE = (54, 42, 58)
RAM_LEG = (68, 54, 68)
RAM_HOOF = (32, 26, 40)
RAM_HORN = (222, 174, 92)
RAM_RIDGE = (150, 100, 60)
RAM_EYE = (255, 210, 80)
RAM_NOSE = (200, 180, 172)


def _ram_horn(draw, pose, cu, cv, a0, a1, r0, r1, w0=2.6, w1=0.6, far=False, n=18):
    """One horn: a spiral round (cu, cv) of `pose`'s frame, from the angle `a0` at its root (that
    far out, `w0` either side of its middle) round to `a1` at its point, ridged across."""
    mid, ws, ridges = [], [], []
    for i in range(n + 1):
        t = i / float(n)
        a = math.radians(a0 + (a1 - a0) * t)
        r, w = r0 + (r1 - r0) * t, w0 + (w1 - w0) * t
        mid.append((cu + r * math.cos(a), cv + r * math.sin(a)))
        ws.append(w)
        if i % 2 == 1 and i < n - 2:
            ridges.append(pose.pts([(cu + (r - w) * math.cos(a), cv + (r - w) * math.sin(a)), (cu + (r + w) * math.cos(a), cv + (r + w) * math.sin(a))]))
    col = shade(RAM_HORN, 1.3) if far else RAM_HORN
    horn = pose.limb(mid, ws, cap=False)
    cel(draw, horn, col, sh=(0.7, 0.6), line=False)
    clipped(draw, horn, lambda layer: [stroke(layer, r, 0.7, shade(RAM_RIDGE, 1.0) if far else RAM_RIDGE) for r in ridges])
    horn.draw(draw, fill=None, outline=ink(RAM_HORN), width=1.0)


def _ram_hoof(draw, xy, d=0, near=True, k=1.0):
    """A cloven hoof standing on `xy`: two toes side by side head-on, one with a notch in profile."""
    x, y = xy
    col = RAM_HOOF if near else shade(RAM_HOOF, 0.6)
    if d:
        pts = [(-2.3, 0.0), (-1.9, -2.6), (1.5, -2.6), (2.7, 0.0), (0.9, 0.0), (0.5, -1.2), (0.1, 0.0)]
        cel(draw, Poly([(x + d * u * k, y + v * k) for (u, v) in pts]), col, sh=None)
        return
    for t in (-1, 1):
        cel(draw, Poly(arc_pts(x + t * 1.25 * k, y, 1.5 * k, 2.6 * k, 180, 360, 8)), col, sh=None, lw=0.6)


def _ram_eye(draw, xy, toward):
    """A small amber eye, its lid coming down hard toward the nose (`toward` is which way that is
    on the page). A ram's pupil is a slot, and a slot under a lid was an eye half asleep."""
    x, y = xy
    Ell(x, y, 1.9, 1.7).draw(draw, fill=RAM_EYE)
    Ell(x + toward * 0.5, y + 0.3, 0.8, 0.9).draw(draw, fill=RAM_HOOF)
    Poly([(x - toward * 2.6, y - 2.6), (x + toward * 2.8, y - 2.6), (x + toward * 2.8, y + 0.5), (x - toward * 2.6, y - 1.7)]).draw(draw, fill=RAM_FACE)


def _ram_side(draw, cx, base, d, step):
    # trotting in profile: a barrel of shag with the shoulder its highest point, the head carried
    # before it and dropped to butt on each stride, the near horn a full curl round the ear
    low = abs(step)
    b = _Pose(cx - d * 3.0, base, d)
    for near in (False, True):
        # the far pair stand a little ahead and higher up the screen, so all four show at a stand
        off, up = (0.0, 0.0) if near else (2.0, 0.7)
        for (lx, phase) in ((6.0, 1.0), (-9.4, -1.0)):
            sw = step * phase * (1.0 if near else -1.0) * 3.4
            lift = 1.4 if sw < 0 else 0.0
            x0 = lx + off
            x1, fy = x0 + sw, -up - lift
            cel(draw, b.limb([(x0, -10.5), (x0 + sw * 0.45, -6.0 - up), (x1, fy - 2.2)], [3.0, 2.4, 2.0]), RAM_LEG if near else shade(RAM_LEG, 0.8), sh=(0.6, 0.0))
            _ram_hoof(draw, b.at(x1 + 0.4, fy), d, near)
    body = [b.ell(-2.5, -13.6, 11.5, 7.8), b.ell(4.0, -15.6, 8.4, 8.6), b.ell(-10.0, -13.2, 6.2, 7.0)]
    body += [b.tuft(u, v, -0.8, 4.2, 2.5) for (u, v) in ((-11.0, -8.0), (-6.5, -7.0), (-2.0, -6.6), (2.5, -7.0), (7.0, -8.4))]
    body += [b.tuft(-15.4, -15.6, -3.2, 1.6, 2.2), b.tuft(-15.0, -11.4, -2.8, 2.8, 2.2), b.tuft(10.8, -11.6, 1.8, 4.6, 2.4)]
    body += [b.tuft(u, v, -2.4, -2.4, 2.0) for (u, v) in ((-9.0, -19.0), (-3.0, -20.6), (3.0, -23.4))]
    saddle = b.poly([(-20.0, -32.0), (14.0, -32.0), (12.6, -19.6), (9.0, -21.6), (6.0, -18.6), (2.6, -21.0), (-0.6, -17.4), (-4.0, -19.4), (-7.0, -16.0),
                     (-10.4, -17.6), (-13.0, -14.6), (-20.0, -15.0)])
    under = b.poly([(-20.0, -9.0), (-12.0, -9.6), (-8.0, -8.0), (-3.0, -9.2), (1.0, -8.2), (5.0, -10.0), (8.0, -12.4), (10.0, -17.0), (16.0, -17.0), (16.0, 0.0), (-20.0, 0.0)])
    blob(draw, body, RAM, sh=(1.3, 1.2), regions=_marks(body, [(saddle, RAM_DK), (under, RAM_LT)], (1.3, 1.2)))
    h = _Pose(*b.at(10.2, -15.6 + low * 1.4), d=d, ang=low * 26.0 - 4.0)
    _ram_horn(draw, _Pose(h.x + d * 2.2, h.y - 0.8, d, low * 26.0 - 4.0), -0.6, -3.0, -50.0, -250.0, 6.2, 4.6, far=True)
    face = h.poly([(0.6, -4.6), (4.2, -6.4), (7.6, -5.4), (10.6, -1.6), (12.4, 1.6), (12.2, 3.8), (10.0, 4.9), (6.0, 4.0), (2.4, 4.6), (-0.4, 1.0)])
    nose = h.poly([(9.4, -3.0), (15.0, -3.0), (15.0, 7.0), (8.4, 7.0), (9.6, 1.4)])
    cel(draw, face, RAM_FACE, sh=(0.9, 0.9), regions=[(nose, RAM_NOSE)])
    Ell(*(h.at(11.5, 1.5) + (0.7, 0.6))).draw(draw, fill=RAM_HOOF)
    stroke(draw, h.pts([(12.0, 3.5), (9.8, 3.5)]), 0.5, RAM_HOOF)
    _ram_eye(draw, h.at(6.9, -2.0), d)
    blob(draw, [h.ell(2.4, -5.4, 3.6, 2.4), h.tuft(4.6, -5.8, 2.6, 1.0, 1.5)], RAM, sh=(0.7, 0.7))
    cel(draw, h.ell(-0.4, -2.6, 2.6, 1.9), RAM_DK, sh=(0.5, 0.5))
    _ram_horn(draw, h, -0.6, -3.0, -50.0, -350.0, 6.2, 3.8)


def draw_mob_ram(draw, ox, oy, direction, frame):
    d, back, base, cx, ph = _setup(ox, oy, direction, frame)
    step = float(ph)
    low = abs(step)
    if d:
        _ram_side(draw, cx, base, d, step)
        return
    if back:
        # going away: the round woolly rump and the hind legs nearest, the darker saddle running up
        # the spine to the shoulders, and past them the backs of the two curls
        hy = base - 19.6 + low * 1.8
        for s in (-1, 1):
            _ram_horn(draw, _Pose(cx, hy, s), 9.0, -1.4, -150.0, 150.0, 6.0, 3.6)
            lift = 1.0 if step * s < 0 else 0.0
            cel(draw, Limb([(cx + s * 9.6, base - 9.0), (cx + s * 10.0, base - 5.6 - lift)], [2.3, 2.0]), shade(RAM_LEG, 0.8), sh=None)
            _ram_hoof(draw, (cx + s * 10.0, base - 3.0 - lift), 0, False, 0.8)
        hump = [Ell(cx, base - 19.0, 10.2, 7.2)] + [_tuft(cx + k * 3.6, base - 25.0 + abs(k) * 0.7, k * 0.9, -3.0, 2.0) for k in (-2, -1, 0, 1, 2)]
        blob(draw, hump, shade(RAM_DK, 0.3), sh=(1.0, 1.0))
        for s in (-1, 1):
            lift = 1.4 if step * s > 0 else 0.0
            cel(draw, Limb([(cx + s * 6.4, base - 8.0), (cx + s * 6.6, base - 2.4 - lift)], [3.0, 2.5]), RAM_LEG, sh=(0.6, 0.0))
            _ram_hoof(draw, (cx + s * 6.6, base - lift), 0, True)
        rump = [Ell(cx, base - 12.8, 12.8, 9.2)]
        rump += [_tuft(cx + k, base - 5.4 - abs(k) * 0.16, k * 0.06, 4.0, 2.5) for k in (-9.0, -4.5, 0.0, 4.5, 9.0)]
        for s in (-1, 1):
            rump += [_tuft(cx + s * 11.6, base - 15.6, s * 3.2, 1.2, 2.2), _tuft(cx + s * 11.8, base - 11.0, s * 3.0, 2.4, 2.2)]
        saddle = Poly([(cx - 6.4, base - 26.0), (cx + 6.4, base - 26.0), (cx + 5.4, base - 18.6), (cx + 3.4, base - 15.6), (cx + 2.6, base - 17.6), (cx, base - 13.4),
                       (cx - 2.6, base - 17.6), (cx - 3.4, base - 15.6), (cx - 5.4, base - 18.6)])
        blob(draw, rump, RAM, sh=(1.3, 1.2), regions=_marks(rump, [(saddle, RAM_DK)], (1.3, 1.2)))
        cel(draw, _tuft(cx, base - 12.6, step * 0.8, 5.6, 2.3), RAM_LT, sh=(0.6, 0.4), line_color=shade(RAM, 1.8), lw=0.7)
        return
    # coming at the camera: the head is most of it, a dark wedge of a face between the two curls,
    # the pale ruff of the chest under it; the shoulders stand over it and the haunches beyond are
    # darker. On a stride the head drops and the horns come first.
    for s in (-1, 1):
        lift = 1.0 if step * s > 0 else 0.0
        cel(draw, Limb([(cx + s * 9.8, base - 8.0), (cx + s * 10.4, base - 5.4 - lift)], [2.3, 2.0]), shade(RAM_LEG, 0.8), sh=None)
        _ram_hoof(draw, (cx + s * 10.4, base - 2.8 - lift), 0, False, 0.8)
    trunk = [Ell(cx, base - 15.2, 12.6, 9.2)] + [_tuft(cx + k * 3.8, base - 23.4 + abs(k) * 0.9, k * 0.9, -3.2, 2.1) for k in (-2, -1, 0, 1, 2)]
    for s in (-1, 1):
        trunk += [_tuft(cx + s * 11.6, base - 17.6, s * 3.2, 1.0, 2.2), _tuft(cx + s * 11.8, base - 13.0, s * 3.0, 2.4, 2.2)]
    saddle = Poly([(cx - 16.0, base - 30.0), (cx + 16.0, base - 30.0), (cx + 12.0, base - 20.6), (cx + 8.0, base - 22.6), (cx + 4.0, base - 21.0), (cx, base - 23.0),
                   (cx - 4.0, base - 21.0), (cx - 8.0, base - 22.6), (cx - 12.0, base - 20.6)])
    blob(draw, trunk, shade(RAM, 0.4), sh=(1.3, 1.2), regions=_marks(trunk, [(saddle, RAM_DK)], (1.3, 1.2)))
    for s in (-1, 1):
        fwd = step * s
        fy = base - (1.5 if fwd < 0 else 0.0)
        cel(draw, Limb([(cx + s * 5.8, base - 9.0), (cx + s * 5.8, fy - 2.4)], [3.0, 2.5]), RAM_LEG, sh=(0.6, 0.0))
        _ram_hoof(draw, (cx + s * 5.8, fy), 0, True)
    ruff = [Ell(cx, base - 9.6, 7.6, 4.4)] + [_tuft(cx + k * 2.6, base - 6.6, k * 0.5, 4.2 - abs(k) * 0.7, 2.1) for k in (-2, -1, 0, 1, 2)]
    blob(draw, ruff, RAM_LT, sh=(1.0, 1.0), line_color=ink(RAM))
    hy = base - 15.4 + low * 2.6
    squash = 1.0 - low * 0.16
    for s in (-1, 1):
        _ram_horn(draw, _Pose(cx, hy, s), 9.4, -2.6 - low * 0.8, -152.0, 160.0, 6.4, 3.4)
    face = Poly([(cx - 4.4, hy - 6.4), (cx + 4.4, hy - 6.4), (cx + 5.5, hy - 2.0), (cx + 3.8, hy + 4.4 * squash), (cx + 2.7, hy + 7.2 * squash), (cx, hy + 8.0 * squash),
                 (cx - 2.7, hy + 7.2 * squash), (cx - 3.8, hy + 4.4 * squash), (cx - 5.5, hy - 2.0)])
    nose = Poly([(cx - 6.0, hy + 3.8 * squash), (cx, hy + 2.6 * squash), (cx + 6.0, hy + 3.8 * squash), (cx + 6.0, hy + 10.0), (cx - 6.0, hy + 10.0)])
    cel(draw, face, RAM_FACE, sh=(0.9, 0.9), regions=[(nose, RAM_NOSE)])
    for s in (-1, 1):
        stroke(draw, [(cx + s * 0.5, hy + 5.6 * squash), (cx + s * 1.6, hy + 4.7 * squash)], 0.7, RAM_HOOF)
        _ram_eye(draw, (cx + s * 2.9, hy - 1.2), -s)
    stroke(draw, [(cx, hy + 5.8 * squash), (cx, hy + 7.0 * squash)], 0.5, RAM_HOOF)
    blob(draw, [Ell(cx, hy - 6.4, 4.4, 2.6), _tuft(cx - 1.6, hy - 5.4, -0.4, 2.8, 1.5), _tuft(cx + 1.4, hy - 5.4, 0.6, 2.4, 1.4)], RAM, sh=(0.7, 0.7))


# ===================================================================
# SNOW MONKEY -- the hot springs' mob: a small macaque puffed up in grey-tan fur, a bare red face
# under a heavy brow, a stub of a tail; it goes on three limbs and holds a snowball up in the fourth
# ===================================================================

# Not the roster's Gorilla (a smooth dark knuckle-walker, long-armed, silver-backed): small, pale,
# round and fluffy, and the face is the one red thing on the snow. The fur is a tan darker than
# snow and warmer than the springs' grass, darker again down the back, with a paler ruff only
# round the face, inside the coat's own line. Its edge is round lobes of fur, not locks: with
# spikes all round it was a hedgehog with a red nose. The snowball is always in its own right
# hand: on the camera's left head-on, on its right from behind, the near hand going right and the
# far one going left. It is white, so it is shaded and lined in blue.
MK = (150, 130, 114)
MK_DK = (106, 88, 90)
MK_LT = (214, 196, 170)
MK_FACE = (238, 94, 90)
MK_HAND = (146, 74, 82)
MK_EYE = (40, 26, 40)
BALL = (240, 247, 255)
BALL_SH = (150, 178, 230)
BALL_LINE = Fixed(70, 98, 168)


def _puffs(cu, cv, rx, ry, n, r, a0=0.0, a1=360.0, pose=None):
    """Round lobes of fur along an ellipse's edge from the angle `a0` to `a1`: `n` of them, `r`
    across and a little less by turns. Shapes for a mass, as `_tuft` is: a puffed coat's edge."""
    out = []
    for i in range(n):
        a = math.radians(a0 + (a1 - a0) * (i + 0.5) / n)
        u, v, k = cu + rx * math.cos(a), cv + ry * math.sin(a), r * (1.0 if i % 2 else 0.84)
        out.append(pose.ell(u, v, k, k) if pose else Ell(u, v, k, k))
    return out


def _snowball(draw, xy, r=3.7):
    x, y = xy
    cel(draw, Ell(x, y, r, r), BALL, sh=(1.3, 1.3), tone=BALL_SH, line_color=BALL_LINE)
    stroke(draw, _bez((x - r * 0.5, y + r * 0.1), (x - r * 0.1, y + r * 0.45), (x + r * 0.35, y + r * 0.2), 4), 0.5, BALL_SH)


def _mk_hand(draw, xy, rx=2.7, ry=1.7, far=False):
    cel(draw, Ell(xy[0], xy[1], rx, ry), shade(MK_HAND, 0.8) if far else MK_HAND, sh=(0.0, 0.6))


def _mk_throw(draw, shoulder, elbow, hand, far=False, lift=0.0):
    """The raised arm and what it holds: the ball sits in the fingers, over the hand."""
    hx, hy = hand[0], hand[1] - lift
    cel(draw, Limb([shoulder, (elbow[0], elbow[1] - lift * 0.5), (hx, hy + 1.6)], [3.3, 2.9, 2.3]), shade(MK, 0.9) if far else MK, sh=(0.8, 0.6))
    _snowball(draw, (hx + 0.2, hy - 3.4))
    _mk_hand(draw, (hx, hy), 2.6, 1.8, far)


def _mk_ear(draw, x, y):
    cel(draw, Ell(x, y, 1.9, 2.2), shade(MK_FACE, 0.6), sh=None)


def _monkey_side(draw, cx, base, d, step):
    # on three limbs in profile: a round back, long limbs under it, the head a ball of fur carried
    # higher than the back with the flat red face at its front, the throwing arm cocked back
    b = _Pose(cx - d * 1.5, base, d)
    right_near = d > 0

    def hind(near):
        sw = step * (1.0 if near else -1.0) * 2.6
        lift = 1.3 if sw > 0 else 0.0
        off = 0.0 if near else 2.2
        cel(draw, b.limb([(-6.2 + off, -9.6), (-3.2 + off + sw * 0.5, -5.8), (-6.2 + off + sw, -2.6 - lift)], [3.6, 2.8, 2.2]), MK if near else shade(MK, 1.0), sh=(0.7, 0.4))
        _mk_hand(draw, b.at(-4.4 + off + sw, -1.5 - lift), 3.6, 1.6, not near)

    def prop(near):
        sw = -step * 2.4
        lift = 1.2 if sw > 0 else 0.0
        off = 0.0 if near else 1.8
        cel(draw, b.limb([(5.4 + off, -13.6), (6.4 + off + sw * 0.4, -7.6), (6.8 + off + sw, -3.0 - lift)], [3.2, 2.7, 2.3]), MK if near else shade(MK, 1.0), sh=(0.7, 0.4))
        _mk_hand(draw, b.at(7.4 + off + sw, -1.6 - lift), 2.8, 1.7, not near)

    def throw(near):
        off = 0.0 if near else 1.4
        _mk_throw(draw, b.at(3.6 + off, -17.0), b.at(-1.4 + off, -22.4), b.at(-2.4 + off, -26.6), not near, step * 1.2)

    hind(False)
    if right_near:
        prop(False)
    else:
        throw(False)
    body = [b.ell(-6.0, -11.8, 6.6, 6.8), b.ell(-0.5, -14.8, 8.6, 6.8), b.ell(4.4, -15.2, 6.0, 6.6), b.tuft(-11.6, -15.0, -3.6, -2.8, 1.9)]
    body += _puffs(-1.5, -14.0, 10.0, 6.6, 6, 2.5, 140.0, 300.0, b) + _puffs(-1.0, -13.0, 9.0, 5.6, 3, 2.2, 50.0, 120.0, b)
    saddle = b.poly([(-20.0, -34.0), (10.0, -34.0), (9.4, -19.6), (5.0, -17.4), (0.0, -17.0), (-5.0, -15.6), (-10.0, -13.0), (-20.0, -11.0)])
    blob(draw, body, MK, sh=(1.2, 1.2), regions=_marks(body, [(saddle, MK_DK)], (1.2, 1.2)))
    hind(True)
    if not right_near:
        prop(True)
    h = _Pose(*b.at(8.6, -19.4 - abs(step) * 0.6), d=d, ang=abs(step) * 5.0)
    hood = [h.ell(0.0, 0.0, 7.0, 6.8)] + _puffs(-0.4, 0.0, 6.4, 6.2, 8, 2.5, 55.0, 305.0, h)
    ruff = h.ell(3.6, 0.8, 4.6, 6.2)
    blob(draw, hood, MK, sh=(1.1, 1.1), regions=_marks(hood, [(ruff, MK_LT)], (1.1, 1.1)))
    blob(draw, [h.ell(4.6, 0.0, 2.9, 4.0), h.ell(6.3, 2.1, 2.5, 2.2)], MK_FACE, sh=(0.7, 0.8))
    cel(draw, h.poly([(1.6, -2.2), (2.8, -4.4), (6.2, -4.3), (7.9, -2.7), (7.0, -1.4), (4.4, -2.0)]), MK_DK, sh=None)
    Ell(*(h.at(5.2, -0.2) + (1.1, 1.2))).draw(draw, fill=MK_EYE)
    Ell(*(h.at(8.0, 1.5) + (0.55, 0.5))).draw(draw, fill=shade(MK_FACE, 3.0))
    stroke(draw, h.pts([(8.3, 3.2), (6.0, 3.6)]), 0.6, shade(MK_FACE, 3.0))
    if right_near:
        throw(True)


def draw_mob_monkey(draw, ox, oy, direction, frame):
    d, back, base, cx, ph = _setup(ox, oy, direction, frame)
    step = float(ph)
    if d:
        _monkey_side(draw, cx, base, d, step)
        return
    arm = 1 if back else -1         # the side of the page its right arm is on
    shoulder, elbow, hand = (cx + arm * 7.0, base - 15.0), (cx + arm * 12.4, base - 17.6), (cx + arm * 13.2, base - 23.0)
    if back:
        # going away: the back of the head, round and eared, beyond a round back; the dark saddle
        # down the spine, the stub of a tail over a patch of bare red, the throwing arm
        hy = base - 21.0 + abs(step) * 0.6
        for s in (-1, 1):
            _mk_ear(draw, cx + s * 8.6, hy + 0.4)
        hood = [Ell(cx, hy, 7.6, 6.6)] + _puffs(cx, hy, 7.0, 6.0, 9, 2.5, 150.0, 390.0)
        blob(draw, hood, MK, sh=(1.1, 1.1))
        for s in (-1, 1):
            lift = 1.3 if step * s > 0 else 0.0
            _mk_hand(draw, (cx + s * 9.0, base - 1.5 - lift), 3.6, 1.7)
        trunk = [Ell(cx, base - 12.8, 10.6, 8.4), Ell(cx - 7.2, base - 8.0, 5.8, 6.2), Ell(cx + 7.2, base - 8.0, 5.8, 6.2)]
        trunk += _puffs(cx, base - 12.4, 11.0, 8.0, 9, 2.5, 150.0, 390.0)
        saddle = Poly([(cx - 9.0, base - 26.0), (cx + 9.0, base - 26.0), (cx + 6.6, base - 16.6), (cx + 3.4, base - 12.4), (cx, base - 10.6), (cx - 3.4, base - 12.4),
                       (cx - 6.6, base - 16.6)])
        blob(draw, trunk, MK, sh=(1.2, 1.2), regions=_marks(trunk, [(saddle, MK_DK)], (1.2, 1.2)))
        cel(draw, Ell(cx, base - 5.2, 2.5, 1.7), MK_FACE, sh=(0.5, 0.6))
        cel(draw, _tuft(cx, base - 6.4, 2.4 + step * 0.8, -4.4, 1.9), MK, sh=(0.6, 0.4))
        _mk_throw(draw, shoulder, elbow, hand, lift=step * 1.2)
        return
    # coming at the camera: the head is most of it, a ball of fur with the bare face in a paler
    # ruff, the shoulders behind it; its left hand planted before it, its right up beside the head
    for s in (-1, 1):
        lift = 1.3 if step * s > 0 else 0.0
        cel(draw, Ell(cx + s * 8.6, base - 8.6, 5.0, 6.0), shade(MK, 1.0), sh=(0.6, 0.6))
        _mk_hand(draw, (cx + s * 10.0, base - 1.5 - lift), 3.6, 1.7, True)
    trunk = [Ell(cx, base - 14.6, 10.4, 8.0)] + _puffs(cx, base - 14.4, 10.6, 7.6, 7, 2.5, 190.0, 350.0)
    blob(draw, trunk, MK_DK, sh=(1.2, 1.2))
    plant = step * 1.0
    lift = 1.2 if step < 0 else 0.0
    cel(draw, Limb([(cx + 6.6, base - 12.0), (cx + 7.0 + plant * 0.3, base - 3.0 - lift)], [3.3, 2.7]), MK, sh=(0.8, 0.0))
    _mk_hand(draw, (cx + 7.0 + plant * 0.3, base - 1.6 - lift), 2.9, 1.7)
    hx, hy = cx, base - 13.4 + abs(step) * 0.8
    for s in (-1, 1):
        _mk_ear(draw, hx + s * 9.0, hy - 1.0)
    hood = [Ell(hx, hy, 7.8, 7.2)] + _puffs(hx, hy, 7.2, 6.6, 11, 2.5)
    blob(draw, hood, MK, sh=(1.2, 1.2), regions=_marks(hood, [(Ell(hx, hy + 1.0, 6.4, 5.8), MK_LT)], (1.2, 1.2)))
    blob(draw, [Ell(hx - 2.3, hy - 0.2, 2.9, 3.2), Ell(hx + 2.3, hy - 0.2, 2.9, 3.2), Ell(hx, hy + 2.6, 3.5, 3.2)], MK_FACE, sh=(0.7, 0.8))
    cel(draw, Poly([(hx - 5.6, hy - 2.4), (hx - 2.4, hy - 4.0), (hx, hy - 2.9), (hx + 2.4, hy - 4.0), (hx + 5.6, hy - 2.4), (hx + 5.0, hy - 1.0), (hx + 2.2, hy - 1.9),
                    (hx, hy - 1.0), (hx - 2.2, hy - 1.9), (hx - 5.0, hy - 1.0)]), MK_DK, sh=None)
    for s in (-1, 1):
        Ell(hx + s * 2.2, hy - 0.2, 1.1, 1.2).draw(draw, fill=MK_EYE)
        Ell(hx + s * 0.8, hy + 2.3, 0.5, 0.6).draw(draw, fill=shade(MK_FACE, 3.0))
    stroke(draw, [(hx - 1.8, hy + 4.3), (hx, hy + 3.9), (hx + 1.8, hy + 4.3)], 0.6, shade(MK_FACE, 3.0))
    _mk_throw(draw, shoulder, elbow, hand, lift=step * 1.2)


# ===================================================================
# SNOWMAN -- the snowfields' mob: three great balls of snow leaning forward, coal-rimmed hollows
# for eyes with a cold light in them, a jagged coal mouth, a carrot, arms of bare branches ending
# in twig claws, a battered hat and a red scarf
# ===================================================================

# It stands on white snow, so none of it is white: its snow is a pale blue a tone under the
# ground's, lit to near white only in a rim along the upper left, with a strong blue shadow and a
# dark blue line, each ball lined for itself so it reads as three. What carries it from a screen
# away is what is not snow: the dark hat, the red scarf, the coal, the carrot and the branches.
# The scenery's snowman is small, upright and friendly; this one fills its tile, leans at whoever
# it is after with its hat pulled down over a scowl, and has claws. Its eyes are the Yeti's cold
# lights; nothing else of it is the Yeti's.
SN = (182, 204, 240)
SN_LT = (238, 246, 255)
SN_SH = (124, 152, 214)
SN_LINE = Fixed(46, 66, 130)
COAL = (40, 36, 54)
COAL_LT = (92, 88, 118)
SN_EYE = (120, 228, 255)
CARROT = (255, 138, 40)
HAT = (62, 54, 82)
HAT_DK = (40, 34, 58)
HAT_BAND = (150, 50, 70)
HAT_PATCH = (120, 106, 144)
SCARF = (224, 48, 56)
SCARF_DK = (164, 28, 56)
WOOD = (116, 80, 62)


def _sn_ball(draw, shape, under=None, far=False):
    """One ball of it: pale blue, a lit rim, a wide blue shadow, and the shadow of whatever sits
    on it (`under`: that shape, moved down)."""
    cel(draw, shape, SN_SH if far else SN, sh=(2.4, 2.2), tone=shade(SN_SH, 1.0) if far else SN_SH, hi=None if far else (1.5, 1.5), hi_tone=SN_LT,
        regions=[(under, SN_SH)] if under is not None else (), line_color=SN_LINE, lw=1.1)


def _sn_coal(draw, xy, r):
    x, y = xy
    Poly([(x - r, y - r * 0.2), (x - r * 0.4, y - r), (x + r * 0.6, y - r * 0.8), (x + r, y + r * 0.1), (x + r * 0.3, y + r), (x - r * 0.7, y + r * 0.7)]).draw(draw, fill=COAL)
    Poly([(x - r * 0.5, y - r * 0.5), (x + r * 0.2, y - r * 0.6), (x - r * 0.2, y - r * 0.05)]).draw(draw, fill=COAL_LT)


def _sn_eye(draw, socket, light):
    """A hollow rimmed in coal, a cold light deep in it."""
    socket.draw(draw, fill=COAL)
    x, y = light
    Ell(x, y, 1.3, 1.15).draw(draw, fill=SN_EYE)
    Ell(x - 0.2, y - 0.1, 0.5, 0.45).draw(draw, fill=(255, 255, 255))


def _sn_mouth(draw, pose, lumps, r=1.4):
    """A mouth of coal: lumps in a line that goes up and down, its ends turned down."""
    for i, (u, v) in enumerate(lumps):
        _sn_coal(draw, pose.at(u, v + (0.55 if i % 2 else -0.55)), r)


def _sn_arm(draw, pts, claws, twig, far=False):
    """A bare branch through `pts`, a twig off it, and at its end three twig claws to `claws`."""
    shapes = [Limb(pts, [2.1, 1.9, 1.6], cap0=True), Limb(twig, [1.2, 0.5], cap=False)]
    shapes += [Limb([pts[-1], tip], [1.5, 0.5], cap=False) for tip in claws]
    blob(draw, shapes, shade(WOOD, 1.0) if far else WOOD, sh=(0.6, 0.6), lw=0.7)


def _sn_tail(root, tip, w):
    """One hanging end of the scarf, from `root` to `tip`, `w` either side, its end notched."""
    dx, dy = tip[0] - root[0], tip[1] - root[1]
    ln = math.hypot(dx, dy) or 1.0
    tx, ty, nx, ny = dx / ln, dy / ln, -dy / ln * w, dx / ln * w
    return Poly([(root[0] + nx, root[1] + ny), (tip[0] + nx, tip[1] + ny), (tip[0] + nx * 0.4 - tx * 1.5, tip[1] + ny * 0.4 - ty * 1.5), tip,
                 (tip[0] - nx * 0.4 - tx * 1.5, tip[1] - ny * 0.4 - ty * 1.5), (tip[0] - nx, tip[1] - ny), (root[0] - nx, root[1] - ny)])


def _sn_hat(draw, h, patch=1, k=1.12):
    """A battered top hat, the middle of its brim at `h`'s origin: a crumpled crown with a band
    and a patch (on the side `patch` of the page; 0, turned away), a bent brim. The patch is on
    the snowman's own left: the camera's right head-on, its left from behind, and in profile seen
    only when it goes left."""
    def sc(pts):
        return h.poly([(u * k, v * k) for (u, v) in pts])
    cel(draw, sc([(-10.6, 0.4), (-8.0, -1.9), (0.0, -2.5), (8.0, -1.7), (10.8, 0.9), (7.0, 2.6), (0.0, 2.9), (-7.4, 2.3)]), HAT, sh=(0.8, 1.0), tone=HAT_DK)
    crown = sc([(-6.2, -0.4), (-6.6, -6.6), (-3.6, -8.4), (0.4, -7.0), (3.4, -8.6), (6.8, -6.4), (6.2, -0.4), (3.2, 0.8), (0.0, 1.1), (-3.2, 0.8)])
    band = sc([(-8.0, -3.4), (0.0, -2.4), (8.0, -3.4), (8.0, 2.0), (-8.0, 2.0)])
    mend = sc([(patch * 1.6, -6.2), (patch * 4.8, -6.6), (patch * 5.0, -4.2), (patch * 1.8, -3.8)])
    cel(draw, crown, HAT, sh=(1.4, 1.0), tone=HAT_DK, regions=[(band, HAT_BAND)] + ([(mend, HAT_PATCH)] if patch else []))
    stroke(draw, h.pts([(0.4 * k, -7.0 * k), (-0.2 * k, -4.6 * k)]), 0.6, HAT_DK)


def _snowman_side(draw, cx, base, d, step):
    # lurching in profile: each ball further forward than the one under it, the hat tipped over
    # the brow, the carrot before it and both claws reaching out under it, one over the other, the
    # scarf's ends streaming behind
    b = _Pose(cx - d * 5.2, base, d, 4.0 + abs(step) * 2.5)
    sw = step * 2.0
    _sn_arm(draw, b.pts([(6.0, -29.6), (13.6, -31.8 + sw * 0.5), (19.0, -29.8 + sw)]), b.pts([(23.4, -31.8 + sw), (23.2, -27.6 + sw), (20.4, -25.2 + sw)]),
            b.pts([(13.6, -31.8 + sw * 0.5), (15.6, -35.2 + sw * 0.5)]), far=True)
    _sn_ball(draw, Ell(b.x + d * (5.4 - step * 3.0), base - 2.9 - (1.3 if step < 0 else 0.0), 6.4, 3.1), far=True)
    low, mid, head = b.ell(-0.5, -12.6, 16.2, 11.8), b.ell(3.4, -27.0, 12.4, 9.6), b.ell(8.6, -40.0, 10.6, 10.0)
    _sn_ball(draw, low, b.ell(3.8, -24.6, 12.4, 9.6))
    _sn_ball(draw, Ell(b.x + d * (-4.6 + step * 3.0), base - 2.9 - (1.3 if step > 0 else 0.0), 6.4, 3.1))
    _sn_ball(draw, mid, b.ell(8.6, -36.6, 10.6, 10.0))
    for (u, v, r) in ((14.2, -24.6, 1.7), (13.8, -15.4, 1.9), (12.6, -8.0, 1.8)):
        _sn_coal(draw, b.at(u, v), r)
    flap = step * 1.4
    for (tip, w) in (((-11.6, -29.4 - flap), 2.0), ((-10.4, -24.8 + flap), 1.9)):
        cel(draw, _sn_tail(b.at(-1.6, -31.8), b.at(*tip), w), SCARF, sh=(0.0, 0.9), tone=SCARF_DK)
    cel(draw, b.ell(6.0, -30.8, 10.6, 3.9), SCARF, sh=(1.0, 1.2), tone=SCARF_DK)
    cel(draw, b.ell(-3.0, -32.0, 2.2, 2.1), SCARF, sh=(0.6, 0.8), tone=SCARF_DK)
    _sn_ball(draw, head)
    hu, hv = 8.6, -40.0
    _sn_eye(draw, b.poly([(hu + 2.2, hv - 4.6), (hu + 8.8, hv - 1.4), (hu + 8.4, hv + 0.9), (hu + 4.2, hv + 0.9), (hu + 2.0, hv - 1.4)]), b.at(hu + 5.8, hv - 0.8))
    _sn_mouth(draw, b, [(hu + 7.8, hv + 5.2), (hu + 5.5, hv + 5.9), (hu + 3.2, hv + 6.5), (hu + 0.9, hv + 7.0)])
    cel(draw, b.poly([(hu + 8.8, hv + 0.6), (hu + 10.2, hv + 0.0), (hu + 15.4, hv + 4.2), (hu + 9.8, hv + 4.8), (hu + 8.6, hv + 3.6)]), CARROT, sh=(0.0, 1.2))
    _sn_hat(draw, b.sub(9.4, -47.0, 7.0), patch=-1 if d < 0 else 0)
    _sn_arm(draw, b.pts([(2.6, -27.4), (10.0, -23.2 - sw * 0.5), (16.2, -24.4 - sw)]), b.pts([(20.8, -26.8 - sw), (21.0, -22.6 - sw), (18.2, -19.8 - sw)]),
            b.pts([(10.0, -23.2 - sw * 0.5), (11.8, -19.6 - sw * 0.5)]))


def draw_mob_snowman(draw, ox, oy, direction, frame):
    d, back, base, cx, ph = _setup(ox, oy, direction, frame, bob=[0, 0, 0, 0])
    step = float(ph)
    if d:
        _snowman_side(draw, cx, base, d, step)
        return
    # head-on and from behind: as wide and tall as its tile, rocking from one stump of snow to
    # the other, its elbows up and its claws hanging either side, going up and down in turn.
    # Head-on it is the scowl under the hat's brim, the carrot, the coal mouth, the scarf's ends
    # and the coal down its front; from behind, the hat's patch and the scarf's ends down its back.
    p = _Pose(cx + step * 0.7, base, 1, step * 2.5)
    for s in (-1, 1):
        up = -step * s * 2.2
        _sn_arm(draw, p.pts([(s * 11.6, -29.0), (s * 18.6, -34.6 + up * 0.5), (s * 21.2, -27.6 + up)]),
                p.pts([(s * 22.6, -21.6 + up), (s * 19.6, -21.2 + up), (s * 17.4, -23.6 + up)]), p.pts([(s * 18.6, -34.6 + up * 0.5), (s * 21.2, -38.6 + up * 0.5)]))
    low, mid, head = p.ell(0.0, -12.6, 18.4, 11.8), p.ell(0.0, -27.0, 14.0, 9.6), p.ell(0.0, -40.0, 11.4, 10.2)
    _sn_ball(draw, low, p.ell(0.6, -24.6, 14.0, 9.6))
    for s in (-1, 1):
        lift = 1.4 if step * s < 0 else 0.0
        _sn_ball(draw, Ell(cx + s * 9.4 + step * 0.5, base - 2.9 - lift, 6.2, 3.1))
    _sn_ball(draw, mid, p.ell(0.5, -36.6, 11.4, 10.2))
    flap = step * 1.2
    if back:
        _sn_ball(draw, head)
        cel(draw, p.ell(0.0, -30.8, 12.4, 3.6), SCARF, sh=(1.0, 1.2), tone=SCARF_DK)
        for (tip, w) in (((-4.4 + flap, -16.8), 2.1), ((2.8 + flap * 0.6, -19.4), 2.0)):
            cel(draw, _sn_tail(p.at(-0.4, -30.0), p.at(*tip), w), SCARF, sh=(0.9, 0.0), tone=SCARF_DK)
        cel(draw, p.poly([(-2.6, -31.8), (1.6, -32.0), (2.2, -28.8), (-2.2, -28.4)]), SCARF, sh=(0.6, 0.8), tone=SCARF_DK)
        for pts in (_bez((-10.0, -9.6), (-4.0, -5.0), (4.0, -5.4), 5), _bez((5.0, -13.6), (10.0, -12.0), (12.4, -8.4), 4)):
            stroke(draw, p.pts(pts), 0.8, SN_SH)
        _sn_hat(draw, p.sub(-0.5, -47.0, -7.0), patch=-1)
        return
    for (v, r) in ((-21.4, 1.7), (-13.2, 1.9), (-6.6, 1.9)):
        _sn_coal(draw, p.at(0.0, v), r)
    cel(draw, p.ell(0.0, -29.6, 12.8, 4.2), SCARF, sh=(1.0, 1.2), tone=SCARF_DK)
    for (tip, w) in (((12.2 + flap, -16.4), 2.1), ((7.8 + flap * 0.6, -18.6), 2.0)):
        cel(draw, _sn_tail(p.at(8.8, -28.0), p.at(*tip), w), SCARF, sh=(0.9, 0.0), tone=SCARF_DK)
    cel(draw, p.poly([(6.6, -29.6), (10.8, -29.4), (11.2, -26.2), (7.0, -25.8)]), SCARF, sh=(0.6, 0.8), tone=SCARF_DK)
    _sn_ball(draw, head)
    hv = -40.0
    for s in (-1, 1):
        _sn_eye(draw, p.poly([(s * 1.6, hv - 2.4), (s * 7.8, hv - 6.0), (s * 8.6, hv - 1.8), (s * 5.0, hv + 0.8), (s * 2.0, hv - 0.2)]), p.at(s * 4.9, hv - 1.7))
    _sn_mouth(draw, p, [(u, hv + 5.6 + (abs(u) / 6.4) ** 1.5 * 1.8) for u in (-6.4, -3.9, -1.4, 1.4, 3.9, 6.4)])
    cel(draw, p.poly([(-2.3, hv + 0.8), (-1.5, hv - 0.8), (1.5, hv - 0.8), (2.3, hv + 0.8), (0.6, hv + 4.6)]), CARROT, sh=(0.9, 0.3))
    _sn_hat(draw, p.sub(0.5, -47.0, 7.0))


MOB_TUNDRA_DRAW_FUNCTIONS = {
    'mob_penguin': draw_mob_penguin,
    'mob_ram': draw_mob_ram,
    'mob_monkey': draw_mob_monkey,
    'mob_snowman': draw_mob_snowman,
}


def main():
    for name, draw_func in MOB_TUNDRA_DRAW_FUNCTIONS.items():
        generate_character(name, draw_func=draw_func)


if __name__ == "__main__":
    main()
