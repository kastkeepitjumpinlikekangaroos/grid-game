#!/usr/bin/env python3
"""The MMO's mobs of the south row: the Cinderlands', the Dunes' and the Acropolis's (design/mmo.md, *Mobs*).

A mob is a character nobody plays (common/model/roster/Mobs.scala): it has a sheet as every
character has, four facings by four frames, drawn with the same kit and held to the same rules
(scripts/SPRITES.md), and is read at a glance as a creature of its zone and not as a player.

Three of them here, each drawn against the ground it lives on:

- the Magma Brute, on the volcano's dark rock and grey ash: a hunched beast of slag, mostly molten
  (so it is the lightest thing on its ground), a few grey plates of crust on it;
- the Jackal, on the desert's tan sand: a black-backed jackal, a black and silver saddle over rust
  flanks and a cream belly, so it is never one sand colour from nose to tail;
- the Marble Colossus, on the temple city's grass and pale paving: a statue walking, white marble
  with a statue's proportions (a small head on a huge trunk, fists at its knees), bronze bands and
  a verdigris crest to carry it where the paving is as pale as it is.

    python3 scripts/generate_mobs_south.py      # -> sprites/mob_*.png for these three (run from the repo's root)
    python3 scripts/generate_mobs.py            # every mob
"""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from sprite_base import (
    DOWN, UP, LEFT, RIGHT, FIRE, TOOTH, Ell, Limb, Poly, RRect, arc_pts, bez as _bez, blob, bolt, cel, cloud,
    creature_setup as _setup, crystal, eye_pair as _eyes, flame, flame_pts, generate_character, ink,
    leaf, lit, mix, ms_eye, ms_mouth, draw_paw as _paw, quad_legs as _quad_legs, rot_pts as _rot, shade,
    sparkle, star, stroke, xform,
)

# No bob from the kit, which lifts the feet with the body: the two giants are too heavy to bounce and
# sink onto each stride instead, and the Jackal's paws stay on the ground under a body that rises.
STILL = (0, 0, 0, 0)


class _Band(object):
    """A region for `blob` and `cel`: the band of a mass that a copy of it moved by `by` no longer
    covers. By (1.6, 1.6) it is the lit rim along the upper left, by (0, -1.6) the strip along its
    lower edge, by (0, 1.6) the one along its top."""

    def __init__(self, shapes, by):
        self.shapes, self.by = shapes, by

    def draw(self, d, fill=None, outline=None, width=1):
        band = d.sub()
        for s in self.shapes:
            s.draw(band, fill=fill)
        for s in self.shapes:
            s.shift(self.by[0], self.by[1]).draw(band, fill=(0, 0, 0, 0))
        d.merge(band)


class _CoatShade(object):
    """A region for `blob` and `cel`: the shadow band of a mass (the part of `shapes` that a copy
    moved up and left by `sh` leaves uncovered) where it crosses `mark`."""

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


def _coat(shapes, marks, sh=(1.2, 1.0)):
    """Regions for a mass of `shapes` shaded by `sh`: each (shape, colour) marking of its coat, and
    that colour's own shadow tone where the mass's shadow band crosses it. (A region is laid flat
    over the shading, so a marking on the shadow side would otherwise come out unshaded.)"""
    out = []
    for mark, col in marks:
        out += [(mark, col), (_CoatShade(shapes, sh, mark), shade(col))]
    return out


def _at(pts, x, y, flip=1.0, k=1.0):
    """A shape authored round (0, 0), placed at (x, y), mirrored by `flip`."""
    return Poly([(x + px * flip * k, y + py * k) for (px, py) in pts])


# ===================================================================
# MAGMA BRUTE (118) -- the Cinderlands's mob: a hunched beast of slag, a molten body between a
# few plates of grey crust, boulders for shoulders and fists, a small head sunk between them
# ===================================================================

# Its ground is dark rock and grey ash, so it is drawn the other way round from a rock monster:
# the body is the molten part, wide and orange with a yellow chest, and the crust is a few
# mid-grey plates at its ends (shoulders, fists, feet, skull, hips). Cracks of light in a dark
# body would be hairlines at game size, and the body a dark lump on dark rock.
SLAG = (255, 142, 44)
SLAG_DEEP = (226, 80, 36)       # the molten body's shadow side
SLAG_HOT = (255, 210, 84)       # the chest, the eyes, the mouth
SLAG_CORE = (255, 246, 188)
CRUST = (126, 116, 132)
CRUST_LT = (172, 162, 172)
CRUST_DK = (90, 82, 100)

_BRU_SHOULDER = ((-8.0, 2.0), (-7.8, -3.0), (-5.2, -7.2), (-0.8, -8.2), (2.6, -10.6), (6.0, -6.4), (8.0, -1.4), (7.2, 4.6), (2.4, 7.2),
                 (-4.0, 6.4))
_BRU_FIST = ((-5.6, -1.0), (-4.2, -4.8), (-0.6, -5.8), (3.6, -4.6), (5.8, -1.0), (5.4, 3.2), (2.4, 5.4), (-2.6, 5.4), (-5.2, 3.0))
_BRU_FOOT = ((-5.0, 3.4), (-5.2, -0.8), (-3.0, -3.4), (2.6, -3.6), (5.0, -1.0), (5.2, 3.4))


def _crust(draw, shape, col=CRUST, sh=(1.4, 1.4), hi=(1.1, 1.1)):
    cel(draw, shape, col, sh=sh, hi=hi, hi_tone=CRUST_LT if col == CRUST else lit(col))


def _molten(draw, shape, near=True, sh=(1.2, 0.8)):
    if near:
        cel(draw, shape, SLAG, tone=SLAG_DEEP, sh=sh)
    else:
        cel(draw, shape, SLAG_DEEP, tone=shade(SLAG_DEEP, 1.2), sh=sh)


def _bru_face(draw, hx, hy, d):
    """Eyes and a mouth of fire in the crust of the skull: wide shapes, since a slit is a hairline."""
    if d:
        cel(draw, Poly([(hx + d * 1.2, hy - 0.6), (hx + d * 5.2, hy - 2.4), (hx + d * 5.0, hy + 0.8), (hx + d * 2.4, hy + 1.2)]), SLAG_HOT,
            sh=None, line_color=SLAG_DEEP, lw=0.6)
        cel(draw, Poly([(hx + d * 1.6, hy + 3.0), (hx + d * 7.4, hy + 2.6), (hx + d * 7.0, hy + 5.4), (hx + d * 2.6, hy + 5.6)]), SLAG_HOT,
            sh=None, line_color=SLAG_DEEP, lw=0.6)
        for k in (3.4, 5.6):
            Poly([(hx + d * (k - 0.9), hy + 5.6), (hx + d * k, hy + 3.6), (hx + d * (k + 0.9), hy + 5.6)]).draw(draw, fill=CRUST_DK)
        return
    for s in (-1, 1):
        cel(draw, Poly([(hx + s * 1.0, hy - 0.4), (hx + s * 5.0, hy - 2.8), (hx + s * 4.8, hy + 0.6), (hx + s * 2.4, hy + 1.2)]), SLAG_HOT,
            sh=None, line_color=SLAG_DEEP, lw=0.6)
    cel(draw, Poly([(hx - 4.4, hy + 2.6), (hx + 4.4, hy + 2.6), (hx + 3.4, hy + 5.4), (hx - 3.4, hy + 5.4)]), SLAG_HOT, sh=None,
        line_color=SLAG_DEEP, lw=0.6)
    for s in (-1, 1):
        Poly([(hx + s * 2.2 - 0.9, hy + 5.4), (hx + s * 2.2, hy + 3.4), (hx + s * 2.2 + 0.9, hy + 5.4)]).draw(draw, fill=CRUST_DK)


def draw_mob_brute(draw, ox, oy, direction, frame):
    d, back, base, cx, ph = _setup(ox, oy, direction, frame, bob=STILL)
    by = base + abs(ph) * 0.8        # the body's own ground: it sinks onto the planted foot
    if d:
        # lumbering in profile: the hump of the shoulder highest and at the back, the head low and
        # forward of it over a chest that glows down its front, the near arm hanging from the
        # shoulder behind the legs to a fist by the ankle
        tx = cx + d * 0.5
        leg_sw, arm_sw = ph * 3.6, -ph * 3.0

        def leg(near):
            sw = leg_sw if near else -leg_sw
            lift = 1.8 if sw < 0 else 0.0
            hip = tx + d * (-2.0 if near else 3.0)
            fx = hip + d * sw
            _molten(draw, Limb([(hip, by - 15.0), (hip + d * sw * 0.5, by - 9.5), (fx, base - 4.4 - lift)], [5.2, 4.8, 4.4]), near)
            _crust(draw, _at(_BRU_FOOT, fx + d * 1.4, base - 3.7 - lift, flip=d, k=1.1), CRUST if near else CRUST_DK)

        def arm(near):
            sw = arm_sw if near else -arm_sw
            sx = tx + d * (-5.0 if near else 5.0)
            kx, ky = sx + d * (1.0 + sw), base - 9.8 - (1.0 if sw < 0 else 0.0)
            _molten(draw, Limb(_bez((sx, by - 33.0), (sx - d * (2.6 - sw * 0.3), by - 21.0), (kx, ky - 4.0), 5),
                               [4.8, 4.7, 4.6, 4.4, 4.2, 4.0]), near)
            _crust(draw, _at(_BRU_FIST, kx, ky, flip=d, k=1.1), CRUST if near else CRUST_DK)

        leg(False)
        arm(False)
        trunk = [Ell(tx - d * 1.0, by - 28.6, 13.4, 12.6), Ell(tx + d * 0.5, by - 17.0, 11.0, 7.8)]
        glow = [(Ell(tx + d * 6.6, by - 26.4, 6.6, 8.8), SLAG_HOT), (Ell(tx + d * 8.6, by - 26.4, 3.4, 5.2), SLAG_CORE)]
        blob(draw, trunk, SLAG, sh=(1.8, 1.6), tone=SLAG_DEEP, regions=glow)
        # the crust down the back, the molten body showing wide between its plates
        _crust(draw, Poly([(tx - d * 10.6, by - 33.6), (tx - d * 17.2, by - 35.4), (tx - d * 15.6, by - 27.4), (tx - d * 11.0, by - 25.6)]))
        _crust(draw, Poly([(tx - d * 11.2, by - 23.4), (tx - d * 16.6, by - 22.4), (tx - d * 14.2, by - 15.2), (tx - d * 10.0, by - 14.6)]))
        leg(True)
        hx, hy = tx + d * 11.4, by - 36.0
        _crust(draw, Poly([(hx - d * 6.0, hy + 1.0), (hx - d * 5.6, hy - 4.0), (hx - d * 2.2, hy - 6.4), (hx + d * 1.0, hy - 5.4),
                           (hx + d * 4.2, hy - 6.0), (hx + d * 6.6, hy - 2.6), (hx + d * 8.4, hy + 2.6), (hx + d * 8.0, hy + 6.4),
                           (hx + d * 2.0, hy + 7.0), (hx - d * 4.0, hy + 5.6)]), CRUST_DK)
        _bru_face(draw, hx, hy, d)
        arm(True)
        _crust(draw, _at(_BRU_SHOULDER, tx - d * 4.0, by - 39.0, flip=-d, k=1.1))
        return
    # head-on and from behind: as wide as it is tall, the shoulders higher than the skull between
    # them, the arms bowed out to fists that hang by the ankles
    sway = ph * 1.0
    tx = cx + sway
    for s in (-1, 1):
        lift = 1.8 if ph * s > 0 else 0.0
        fx = cx + s * 8.0
        _molten(draw, Limb([(cx + s * 6.2, by - 15.0), (fx, base - 4.4 - lift)], [5.0, 4.4]), sh=(1.0, 0.6))
        _crust(draw, _at(_BRU_FOOT, fx + s * 0.4, base - 3.4 - lift, flip=s))
    hx, hy = tx, by - 40.0
    skull = Poly([(hx - 6.4, hy + 1.0), (hx - 6.0, hy - 3.4), (hx - 3.0, hy - 6.2), (hx - 0.6, hy - 5.2), (hx + 2.6, hy - 6.6),
                  (hx + 6.0, hy - 3.2), (hx + 6.4, hy + 1.0), (hx + 5.2, hy + 5.2), (hx + 2.0, hy + 6.6), (hx - 2.0, hy + 6.6),
                  (hx - 5.2, hy + 5.2)])
    trunk = [Ell(tx, by - 29.0, 14.0, 11.5), Ell(cx + sway * 0.5, by - 17.0, 10.5, 7.5)]
    if back:
        _crust(draw, skull, CRUST_DK)
        # the back is where the crust is thickest, and still more light than rock: four plates
        # adrift on it, the hottest of the body showing in the seams where they meet
        seam = [(Ell(tx, by - 27.6, 8.0, 11.0), SLAG_HOT)]
        blob(draw, trunk, SLAG, sh=(1.8, 1.6), tone=SLAG_DEEP, regions=seam)
        for plate in (((-9.8, -36.0), (-3.4, -37.6), (-1.6, -31.0), (-2.8, -26.6), (-10.8, -27.8), (-11.8, -31.6)),
                      ((1.4, -37.8), (9.6, -35.6), (11.6, -30.4), (9.4, -28.0), (2.8, -29.6), (1.0, -32.6)),
                      ((-9.6, -25.0), (-1.4, -23.6), (-0.2, -19.4), (-7.6, -18.4)),
                      ((3.6, -26.8), (10.4, -25.4), (8.6, -19.2), (2.2, -20.4), (1.6, -23.4))):
            _crust(draw, _at(plate, tx, by))
        _crust(draw, Poly([(cx - 8.6, by - 16.4), (cx - 3.4, by - 17.2), (cx + 3.4, by - 17.2), (cx + 8.6, by - 16.4), (cx + 7.4, by - 11.0),
                           (cx, by - 9.2), (cx - 7.4, by - 11.0)]))
    else:
        glow = [(Poly([(tx - 8.8, by - 30.6), (tx - 4.4, by - 34.6), (tx + 4.4, by - 34.6), (tx + 8.8, by - 30.6), (tx + 6.8, by - 24.0),
                       (tx + 2.6, by - 20.4), (tx - 2.6, by - 20.4), (tx - 6.8, by - 24.0)]), SLAG_HOT),
                (Poly([(tx - 5.0, by - 30.2), (tx - 2.4, by - 32.4), (tx + 2.4, by - 32.4), (tx + 5.0, by - 30.2), (tx + 3.6, by - 25.8),
                       (tx, by - 23.6), (tx - 3.6, by - 25.8)]), SLAG_CORE)]
        blob(draw, trunk, SLAG, sh=(1.8, 1.6), tone=SLAG_DEEP, regions=glow)
        _crust(draw, Poly([(cx - 9.4, by - 15.4), (cx - 4.0, by - 17.2), (cx + 4.0, by - 17.2), (cx + 9.4, by - 15.4), (cx + 7.4, by - 10.6),
                           (cx, by - 8.8), (cx - 7.4, by - 10.6)]))
    for s in (-1, 1):
        fwd = -ph * s
        drop = 0.6 if fwd > 0 else (-1.6 if fwd < 0 else 0.0)
        kx, ky = cx + s * 16.8, base - 8.6 + drop
        _molten(draw, Limb(_bez((tx + s * 15.0, by - 32.0), (cx + s * 20.0, by - 22.0), (kx, ky - 4.0), 5), [4.6, 4.5, 4.4, 4.2, 4.0, 3.8]))
        _crust(draw, _at(_BRU_FIST, kx, ky, flip=s))
        _crust(draw, _at(_BRU_SHOULDER, tx + s * 14.4, by - 38.6, flip=-s))
    if not back:
        _crust(draw, skull, CRUST_DK)
        _bru_face(draw, hx, hy, 0)


# ===================================================================
# JACKAL (119) -- the Dunes's mob: a black-backed jackal, lean and long-legged, great upright
# ears, a narrow muzzle, a black and silver saddle over rust, a black brush
# ===================================================================

# A tan dog on tan sand is nothing at all, so it is the black-backed kind, and more of it black
# than the animal's: the saddle runs from between the ears to the tip of the tail and half way
# down the flank, the darkest thing on the sand, with rust under it and cream only where the
# rust or the ink borders it. With less black it was a fox. Kept apart from the Wolf (grey,
# stocky, ruffed) by its build (a thin barrel on long legs, no ruff), its ears (half as tall
# again) and its lope: where the Wolf trots, this stretches out and gathers.
JK_RUST = (210, 116, 54)
JK_BACK = (50, 44, 60)
JK_SILVER = (214, 214, 224)
JK_CREAM = (252, 238, 206)
JK_EAR_IN = (250, 212, 188)
JK_NOSE = (44, 38, 50)
JK_EYE = (255, 208, 60)
JK_LOW = 1.4     # how far the body is let down on its legs: it stands lower than the Wolf, and long


def _jk_ear(draw, ex, ey, lean, h, w, col=JK_RUST, inner=True):
    """A tall pointed ear standing on (ex, ey)."""
    shape = Poly([(ex - w, ey), (ex - w * 0.8, ey - h * 0.42), (ex + lean, ey - h), (ex + w * 0.8, ey - h * 0.42), (ex + w, ey)])
    cel(draw, shape, col, sh=(0.6, 0.4))
    if inner:
        Poly([(ex - w * 0.52, ey - h * 0.08), (ex + lean * 0.62, ey - h * 0.7), (ex + w * 0.52, ey - h * 0.08)]).draw(draw, fill=JK_EAR_IN)


def _jk_tail(draw, root, bend, tip, hang=False):
    """The brush: fullest past its middle, black along its top and all its last half."""
    pts = _bez(root, bend, tip, 7)
    shapes = [Limb(pts, [1.6, 2.4, 3.1, 3.5, 3.5, 3.0, 2.0, 0.4], cap=False)]
    mid = pts[4]
    marks = [(Ell((mid[0] + tip[0]) / 2.0, (mid[1] + tip[1]) / 2.0, 5.6, 5.6), JK_BACK)]
    if not hang:
        marks.append((_Band(shapes, (0.0, 2.2)), JK_BACK))
    blob(draw, shapes, JK_RUST, sh=(0.8, 0.8), regions=_coat(shapes, marks, (0.8, 0.8)))


def _jk_paw(draw, x, y, col, d=0, r=2.0):
    cel(draw, Ell(x + d * 0.8, y, r, r * 0.62), col, sh=(0.0, 0.5))


def _jk_head(draw, hx, hy, d, back=False):
    if d:
        # the far ear a little ahead of the near one
        _jk_ear(draw, hx + d * 1.4, hy - 2.6, d * 0.8, 10.0, 2.5, shade(JK_RUST, 0.8), inner=False)
        skull = [Ell(hx, hy, 5.4, 4.8), Poly([(hx + d * 1.0, hy - 2.6), (hx + d * 9.6, hy + 0.2), (hx + d * 10.2, hy + 1.8),
                                               (hx + d * 9.2, hy + 3.4), (hx + d * 1.0, hy + 4.6)])]
        jaw = Poly([(hx - d * 6.0, hy + 3.0), (hx + d * 2.0, hy + 2.0), (hx + d * 11.0, hy + 1.5), (hx + d * 11.0, hy + 8.0),
                    (hx - d * 6.0, hy + 8.0)])
        # the saddle's point: over the crown from the nape to the brow
        cap = Poly([(hx - d * 8.0, hy - 8.0), (hx + d * 3.4, hy - 8.0), (hx + d * 2.6, hy - 3.4), (hx - d * 1.0, hy - 2.6), (hx - d * 8.0, hy + 1.0)])
        blob(draw, skull, JK_RUST, sh=(1.0, 0.9), regions=_coat(skull, [(jaw, JK_CREAM), (cap, JK_BACK)], (1.0, 0.9)))
        cel(draw, Ell(hx + d * 9.7, hy + 1.3, 1.6, 1.4), JK_NOSE, sh=None, line=False)
        stroke(draw, [(hx + d * 4.4, hy + 3.2), (hx + d * 8.6, hy + 2.8)], 0.6, JK_NOSE)
        _eyes(draw, hx + d * 1.6, hx + d * 4.6, hy - 0.4, d, JK_EYE, skin=JK_RUST, w=3.2, h=3.8)
        _jk_ear(draw, hx - d * 1.8, hy - 2.4, -d * 0.6, 11.0, 2.8)
        return
    for s in (-1, 1):
        _jk_ear(draw, hx + s * 4.6, hy - 2.6, s * 1.8, 11.0 if back else 12.0, 3.3, inner=not back)
    skull = [Ell(hx, hy, 6.6, 5.8)]
    if back:
        cap = Poly([(hx - 2.6, hy - 8.0), (hx + 2.6, hy - 8.0), (hx + 3.0, hy + 0.5), (hx + 5.4, hy + 8.0), (hx - 5.4, hy + 8.0), (hx - 3.0, hy + 0.5)])
        blob(draw, skull, JK_RUST, sh=(1.1, 1.0), regions=_coat(skull, [(cap, JK_BACK)], (1.1, 1.0)))
        return
    cap = Poly([(hx - 3.4, hy - 8.0), (hx + 3.4, hy - 8.0), (hx + 3.0, hy - 4.0), (hx, hy - 1.8), (hx - 3.0, hy - 4.0)])
    cheeks = Poly([(hx - 10.0, hy + 1.8), (hx - 4.4, hy + 2.0), (hx - 2.0, hy - 0.2), (hx + 2.0, hy - 0.2), (hx + 4.4, hy + 2.0), (hx + 10.0, hy + 1.8),
                   (hx + 10.0, hy + 9.0), (hx - 10.0, hy + 9.0)])
    blob(draw, skull, JK_RUST, sh=(1.1, 1.0), regions=_coat(skull, [(cheeks, JK_CREAM), (cap, JK_BACK)], (1.1, 1.0)))
    cel(draw, Ell(hx, hy + 3.8, 3.2, 3.5), JK_CREAM, sh=(0.5, 0.6), line_color=mix(ink(JK_CREAM), JK_CREAM, 0.3))
    cel(draw, Ell(hx, hy + 2.3, 1.9, 1.5), JK_NOSE, sh=None, line=False)
    stroke(draw, [(hx - 1.8, hy + 5.2), (hx, hy + 5.8), (hx + 1.8, hy + 5.2)], 0.6, JK_NOSE)
    _eyes(draw, hx - 3.6, hx + 3.6, hy - 1.0, 0, JK_EYE, skin=JK_RUST, w=3.4, h=4.0)


def _jk_fringe(pts, drop):
    """The saddle's lower edge moved down by `drop`, hung with teeth: the silver under the black."""
    out = []
    for i, (x, y) in enumerate(pts):
        out.append((x, y + drop))
        if i + 1 < len(pts):
            nx, ny = pts[i + 1]
            out.append(((x + nx) / 2.0, (y + ny) / 2.0 + drop + 1.1))
    return out


def draw_mob_jackal(draw, ox, oy, direction, frame):
    d, back, base, cx, ph = _setup(ox, oy, direction, frame, bob=STILL)
    wag = [0.0, 1.0, 0.0, -1.0][frame]
    if d:
        # the lope in profile: stand, stretch out (forelegs reaching, hind legs kicked back, head
        # and brush level with the back), stand, gather (all four under an arched back)
        stretch, gather = ph > 0, ph < 0
        bx = cx - d * 2.5
        bb = base + JK_LOW
        arch = 1.2 if gather else (-0.5 if stretch else 0.0)
        if stretch:
            hx, hy = bx + d * 13.6, bb - 20.6
            _jk_tail(draw, (bx - d * 11.0, bb - 17.6), (bx - d * 16.0, bb - 19.8), (bx - d * 20.0, bb - 16.8))
        elif gather:
            hx, hy = bx + d * 12.6, bb - 23.4
            _jk_tail(draw, (bx - d * 10.6, bb - 17.8), (bx - d * 17.6, bb - 21.2), (bx - d * 18.6, bb - 12.0))
        else:
            hx, hy = bx + d * 13.0, bb - 22.2
            _jk_tail(draw, (bx - d * 11.0, bb - 17.2), (bx - d * 18.4, bb - 17.8), (bx - d * 18.6, base - 5.4))
        for near in (False, True):
            # the far pair stand a little ahead and higher up the screen, so all four show at a stand
            off, up = (0.0, 0.0) if near else (1.8, 0.8)
            col = JK_RUST if near else shade(JK_RUST, 0.9)
            paw = JK_CREAM if near else shade(JK_CREAM, 1.0)
            fx0, hx0 = bx + d * (6.4 + off), bx + d * (-8.2 + off)
            if stretch:
                fore = [(fx0, bb - 12.6), (fx0 + d * 3.6, base - 7.8 - up), (fx0 + d * 6.8, base - 3.8 - up)]
                hind = [(hx0, bb - 12.4), (hx0 - d * 4.0, base - 7.4 - up), (hx0 - d * 7.0, base - 2.0 - up)]
            elif gather:
                fore = [(fx0, bb - 12.4), (fx0 - d * 0.4, base - 6.6 - up), (fx0 - d * 3.4, base - 1.8 - up)]
                hind = [(hx0, bb - 12.0), (hx0 + d * 1.2, base - 7.0 - up), (hx0 + d * 5.4, base - 3.2 - up)]
            else:
                fore = [(fx0, bb - 12.6), (fx0, base - 6.2 - up), (fx0, base - 1.8 - up)]
                hind = [(hx0, bb - 12.2), (hx0 - d * 1.5, base - 6.0 - up), (hx0 - d * 0.2, base - 1.8 - up)]
            for pts, w in ((hind, [3.0, 2.1, 1.7]), (fore, [2.5, 2.0, 1.7])):
                cel(draw, Limb(pts, w), col, sh=(0.6, 0.0))
                _jk_paw(draw, pts[-1][0], pts[-1][1] + 0.7, paw, d, r=2.2)
        # barrel, chest, haunch and neck as one mass
        body = [Ell(bx, bb - 15.8 - arch, 10.2, 4.9), Ell(bx + d * 7.0, bb - 16.4, 5.2, 6.0), Ell(bx - d * 8.0, bb - 15.4, 4.9, 5.4),
                Limb([(bx + d * 7.6, bb - 17.6), (hx - d * 2.0, hy + 1.6)], [4.4, 3.3], cap=False)]
        edge = [(bx - d * 16.0, bb - 12.6), (bx - d * 10.0, bb - 15.0), (bx - d * 4.0, bb - 16.0 - arch), (bx + d * 3.0, bb - 16.4 - arch),
                (bx + d * 8.4, bb - 17.6), (hx - d * 1.4, hy + 1.6), (hx - d * 2.0, hy - 2.0)]
        top = [(hx - d * 2.0, bb - 40.0), (bx - d * 16.0, bb - 40.0)]
        under = Poly([(hx + d * 3.0, hy + 2.0), (bx + d * 10.4, bb - 15.6), (bx + d * 5.0, bb - 12.6), (bx - d * 4.0, bb - 12.4 - arch * 0.5),
                      (bx - d * 9.0, bb - 11.8), (bx - d * 9.0, bb - 5.0), (hx + d * 3.0, bb - 5.0)])
        blob(draw, body, JK_RUST, sh=(1.1, 1.1),
             regions=_coat(body, [(under, JK_CREAM), (Poly(_jk_fringe(edge, 1.2) + top), JK_SILVER), (Poly(edge + top), JK_BACK)], (1.1, 1.1)))
        _jk_head(draw, hx, hy, d)
        return
    by = base + JK_LOW - abs(ph) * 1.0   # head-on and from behind the body bounces on each stride; the planted paws stay down
    if back:
        # running away: the rump and the hanging brush nearest, the saddle broad down the back
        # from the crown to the root of the tail, the ears from behind
        for s in (-1, 1):
            lift = 2.0 if ph * s < 0 else 0.0
            cel(draw, Limb([(cx + s * 4.9, by - 9.0), (cx + s * 5.1, base - 2.0 - lift)], [2.5, 1.8]), JK_RUST, sh=(0.5, 0.0))
            _jk_paw(draw, cx + s * 5.1, base - 1.2 - lift, JK_CREAM, r=2.2)
        body = [Ell(cx, by - 13.6, 7.6, 7.2), Ell(cx - 4.9, by - 10.4, 4.0, 5.0), Ell(cx + 4.9, by - 10.4, 4.0, 5.0)]
        edge = [(cx - 6.2, by - 23.0), (cx - 5.8, by - 14.4), (cx - 3.0, by - 9.4), (cx + 3.0, by - 9.4), (cx + 5.8, by - 14.4),
                (cx + 6.2, by - 23.0)]
        silver = [(cx - 7.8, by - 23.0), (cx - 7.2, by - 16.0), (cx - 6.6, by - 12.6), (cx - 4.4, by - 11.2), (cx - 3.6, by - 7.8),
                  (cx + 3.6, by - 7.8), (cx + 4.4, by - 11.2), (cx + 6.6, by - 12.6), (cx + 7.2, by - 16.0), (cx + 7.8, by - 23.0)]
        blob(draw, body, JK_RUST, sh=(1.1, 1.1), regions=_coat(body, [(Poly(silver), JK_SILVER), (Poly(edge), JK_BACK)], (1.1, 1.1)))
        _jk_head(draw, cx, by - 22.8, 0, back=True)
        _jk_tail(draw, (cx, by - 12.6), (cx + wag * 1.2, by - 7.6), (cx + wag * 2.6, base - 1.4), hang=True)
        return
    # coming at the camera: the head and its ears biggest, the cream chest under it, the forelegs
    # close together; the shoulders of the saddle show black either side of the narrow jaw, the
    # haunches stand beyond, darker, and the brush hangs out to one side
    _jk_tail(draw, (cx + 4.6, by - 12.4), (cx + 13.6, by - 13.6), (cx + 12.8 + wag * 0.8, base - 2.8 + wag * 1.2))
    hind = shade(JK_RUST, 0.9)
    for s in (-1, 1):
        lift = 1.4 if ph * s > 0 else 0.0
        cel(draw, Limb([(cx + s * 6.6, by - 8.0), (cx + s * 7.0, base - 4.4 - lift)], [2.0, 1.7]), hind, sh=None)
        _jk_paw(draw, cx + s * 7.0, base - 3.8 - lift, shade(JK_CREAM, 1.0), r=2.0)
        cel(draw, Ell(cx + s * 6.0, by - 10.4, 3.4, 4.6), hind, sh=(0.6, 0.6))
    trunk = [Ell(cx, by - 13.4, 9.2, 6.6)]
    blob(draw, trunk, JK_RUST, sh=(1.1, 1.0),
         regions=_coat(trunk, [(Poly([(cx - 12.0, by - 22.0), (cx + 12.0, by - 22.0), (cx + 12.0, by - 12.0), (cx - 12.0, by - 12.0)]), JK_SILVER),
                               (Poly([(cx - 12.0, by - 22.0), (cx + 12.0, by - 22.0), (cx + 12.0, by - 13.4), (cx - 12.0, by - 13.4)]), JK_BACK)],
                       (1.1, 1.0)))
    for s in (-1, 1):
        fwd = ph * s
        fy = base - (2.2 if fwd < 0 else 0.0) + (0.4 if fwd > 0 else 0.0)
        cel(draw, Limb([(cx + s * 3.4, by - 12.0), (cx + s * 3.3, fy - 1.8)], [2.4, 1.9]), JK_RUST, sh=(0.5, 0.0))
        _jk_paw(draw, cx + s * 3.3, fy - 1.3, JK_CREAM, r=2.3)
    blob(draw, [Ell(cx, by - 14.4, 5.0, 4.0),
                Poly([(cx - 4.4, by - 13.6), (cx - 2.4, by - 9.6), (cx, by - 8.0), (cx + 2.4, by - 9.6), (cx + 4.4, by - 13.6)])],
         JK_CREAM, sh=(0.6, 0.8))
    _jk_head(draw, cx, by - 20.6, 0)


# ===================================================================
# MARBLE COLOSSUS (120) -- the Acropolis's mob: a temple statue walking, white marble cracked
# and chipped, a crested helmet carved in one with its head, blank eyes of gold light
# ===================================================================

# A humanoid, so it is kept from reading as a player by its build: the roster is two heads tall
# with the head the biggest thing on it, and this is over four with the head the smallest, the
# trunk as wide as the tile, fists at the knees. One stone from crest to foot would be one white shape, and on the temple's
# paving not even that: its shadow side is a strong blue-grey (the engine closes up the pale end,
# so it is darker here than it looks in the game), its belt and wrists are bronze, its crest
# verdigris, the slots of its helmet dark with the eyes alight in them.
MARBLE = (240, 240, 246)
MARBLE_SH = (148, 158, 192)
MARBLE_DK = (110, 120, 160)
MARBLE_LINE = (84, 90, 126)      # carved lines and cracks
BRONZE = (196, 130, 60)
BRONZE_LT = (240, 190, 96)
VERDIGRIS = (70, 168, 148)
HELM_DARK = (44, 46, 70)
EYE_GOLD = (255, 222, 84)

_COL_PAULDRON = ((-5.6, 3.6), (-5.2, -2.0), (-2.4, -4.2), (3.2, -3.6), (6.0, 0.0), (5.8, 4.8), (-4.0, 5.4))
# the same with a piece broken out of its top: the break's two faces, and the shard of shadow in it
_COL_BROKEN = ((-5.6, 3.6), (-5.2, -2.0), (-2.4, -4.2), (-0.2, -1.0), (2.2, -1.8), (2.8, 1.0), (6.0, 1.6), (5.8, 4.8), (-4.0, 5.4))
_COL_BREAK = ((-2.4, -4.2), (-0.2, -1.0), (2.2, -1.8), (2.8, 1.0), (6.0, 1.6), (1.0, 2.2), (-1.8, -0.4))


def _stone(draw, shape, near=True, sh=(1.6, 1.6)):
    if near:
        cel(draw, shape, MARBLE, tone=MARBLE_SH, sh=sh)
    else:
        cel(draw, shape, MARBLE_SH, tone=MARBLE_DK, sh=sh, line_color=ink(MARBLE))


def _crack(draw, pts, w=1.0):
    stroke(draw, pts, w, MARBLE_LINE)


def _col_skirt(draw, x0, x1, top, bottom, tabs):
    """The carved kilt: a row of long tabs, in the trunk's shadow."""
    step = (x1 - x0) / float(tabs)
    pts = [(x0 + 0.8, top), (x0, bottom - 1.0)]
    for i in range(tabs):
        a, b = x0 + i * step, x0 + (i + 1) * step
        pts += [(a + 0.5, bottom), (b - 0.5, bottom)] + ([(b, bottom - 1.6)] if i + 1 < tabs else [])
    pts += [(x1, bottom - 1.0), (x1 - 0.8, top)]
    cel(draw, Poly(pts), MARBLE_SH, tone=MARBLE_DK, sh=(1.4, 0.0), line_color=ink(MARBLE))
    for i in range(1, tabs):
        stroke(draw, [(x0 + i * step, top + 3.0), (x0 + i * step, bottom - 1.8)], 0.7, MARBLE_LINE)


def _col_shoulder(draw, sx, sy, flip, broken, k=1.0):
    if broken:
        _stone(draw, _at(_COL_BROKEN, sx, sy, flip=flip, k=k), sh=(1.6, 1.6))
        cel(draw, _at(_COL_BREAK, sx, sy, flip=flip, k=k), MARBLE_DK, sh=None, line_color=ink(MARBLE), lw=0.7)
    else:
        _stone(draw, _at(_COL_PAULDRON, sx, sy, flip=flip, k=k), sh=(1.6, 1.6))


def _col_helm(draw, hx, hy, d, back):
    """The helmet, which is the head: a dome with cheek pieces to the chin, the eyes alight in its
    slot (blank: a light and nothing in it), and a crest fore and aft over it."""
    if d:
        # the crest first: an arc from over the brow to behind the head, tallest over the crown
        ax, ay = hx - d * 0.6, hy - 0.4
        outer = arc_pts(ax, ay, 10.0, 12.0, 306, 168, 16)
        inner = arc_pts(ax, ay, 5.6, 5.4, 168, 306, 10)
        pts = [(ax + (x - ax) * d, y) for (x, y) in outer] + [(ax - d * 10.2, hy + 5.6), (ax - d * 6.4, hy + 5.0)] + \
              [(ax + (x - ax) * d, y) for (x, y) in inner]
        cel(draw, Poly(pts), VERDIGRIS, sh=(1.2, 1.0))
        helm = Poly([(hx + d * 6.2, hy + 1.2), (hx + d * 5.2, hy + 6.4), (hx - d * 1.0, hy + 6.6), (hx - d * 5.0, hy + 5.0), (hx - d * 7.6, hy + 6.0),
                     (hx - d * 6.8, hy + 0.6)] + [(hx + (x - hx) * d, y) for (x, y) in arc_pts(hx, hy - 0.4, 6.4, 6.2, 190, 350, 10)])
        _stone(draw, helm, sh=(1.2, 1.2))
        Poly([(hx + d * 1.0, hy - 2.0), (hx + d * 6.3, hy - 1.6), (hx + d * 6.3, hy + 1.4), (hx + d * 4.2, hy + 1.6), (hx + d * 3.8, hy + 6.2),
              (hx + d * 2.2, hy + 6.2), (hx + d * 2.0, hy + 1.6), (hx + d * 1.0, hy + 1.4)]).draw(draw, fill=HELM_DARK)
        Ell(hx + d * 3.8, hy - 0.2, 1.9, 1.3).draw(draw, fill=EYE_GOLD)
        return
    crest = Poly([(hx - 2.6, hy - 4.6), (hx - 3.2, hy - 8.0), (hx - 3.4, hy - 10.8), (hx - 1.8, hy - 12.4), (hx + 1.8, hy - 12.4), (hx + 3.4, hy - 10.8),
                  (hx + 3.2, hy - 8.0), (hx + 2.6, hy - 4.6)])
    if back:
        helm = Poly([(hx - 7.2, hy + 6.2), (hx - 6.4, hy + 0.6)] + arc_pts(hx, hy - 0.4, 6.4, 6.2, 180, 360, 10) + [(hx + 6.4, hy + 0.6), (hx + 7.2, hy + 6.2)])
        _stone(draw, helm, sh=(1.2, 1.2))
        # from behind the crest comes down the back of the helmet to its rim
        cel(draw, Poly(crest.pts[1:-1] + [(hx + 2.8, hy + 5.4), (hx, hy + 6.8), (hx - 2.8, hy + 5.4)]), VERDIGRIS, sh=(1.0, 0.9))
        return
    helm = Poly([(hx - 5.4, hy + 6.6), (hx - 6.4, hy + 0.6)] + arc_pts(hx, hy - 0.4, 6.4, 6.2, 180, 360, 10) + [(hx + 6.4, hy + 0.6), (hx + 5.4, hy + 6.6)])
    _stone(draw, helm, sh=(1.2, 1.2))
    # the crest comes down the front of the dome to the brow
    cel(draw, Poly(crest.pts[1:-1] + [(hx + 2.2, hy - 4.0), (hx + 1.2, hy - 2.2), (hx - 1.2, hy - 2.2), (hx - 2.2, hy - 4.0)]), VERDIGRIS, sh=(1.0, 0.9))
    # the slot: an eye either side of the nose guard, the gap between the cheek pieces under it
    for s in (-1, 1):
        Poly([(hx + s * 5.2, hy - 2.2), (hx + s * 1.0, hy - 1.2), (hx + s * 1.0, hy + 1.8), (hx + s * 4.8, hy + 1.6)]).draw(draw, fill=HELM_DARK)
    Poly([(hx - 1.2, hy + 2.8), (hx + 1.2, hy + 2.8), (hx + 1.7, hy + 6.6), (hx - 1.7, hy + 6.6)]).draw(draw, fill=HELM_DARK)
    for s in (-1, 1):
        Ell(hx + s * 3.0, hy + 0.1, 1.8, 1.3).draw(draw, fill=EYE_GOLD)


def draw_mob_colossus(draw, ox, oy, direction, frame):
    d, back, base, cx, ph = _setup(ox, oy, direction, frame, bob=STILL)
    by = base + abs(ph) * 0.6        # the body's own ground: it settles onto each step
    if d:
        # in profile: a barrel of a chest standing out in front of an arm that hangs straight to
        # the knee, the head small over it, its crest an arc from brow to nape
        tx = cx - d * 0.5
        leg_sw, arm_sw = ph * 3.4, -ph * 2.6

        def leg(near):
            sw = leg_sw if near else -leg_sw
            lift = 1.5 if sw < 0 else 0.0
            hip = tx + d * (-2.4 if near else 2.2)
            ax = hip + d * sw
            _stone(draw, Limb([(hip, by - 18.0), (hip + d * sw * 0.5, by - 11.0), (ax, base - 3.6 - lift)], [5.6, 5.0, 4.4], cap=False), near,
                   sh=(2.0, 0.0))
            _stone(draw, Poly([(ax - d * 4.4, base - lift), (ax - d * 4.6, base - 4.8 - lift), (ax + d * 3.4, base - 5.2 - lift),
                               (ax + d * 7.2, base - 2.8 - lift), (ax + d * 7.4, base - lift)]), near, sh=(1.0, 1.0))

        def arm(near):
            sw = arm_sw if near else -arm_sw
            sx = tx + d * (-1.6 if near else 3.0)
            el = (sx + d * sw * 0.4, by - 28.4)
            wr = (sx + d * sw, by - 18.0)
            _stone(draw, Limb([(sx, by - 38.0), el, wr], [4.6, 4.4, 4.2], cap=False), near, sh=(1.8, 0.6))
            a = (el[0] + (wr[0] - el[0]) * 0.52, el[1] + (wr[1] - el[1]) * 0.52)
            cel(draw, Limb([a, (wr[0], wr[1] + 0.4)], [5.0, 4.9], cap=False), BRONZE if near else shade(BRONZE, 1.4), sh=(1.4, 0.6))
            _stone(draw, RRect(wr[0] - 5.0, wr[1] + 0.2, wr[0] + 5.0, wr[1] + 8.8, 2.2), near, sh=(1.4, 1.4))

        arm(False)
        leg(False)
        leg(True)
        lo, hi = sorted((tx - d * 10.2, tx + d * 10.8))
        _col_skirt(draw, lo, hi, by - 27.6, by - 14.4, 4)
        trunk = Poly([(tx - d * 10.5, by - 40.4), (tx + d * 8.0, by - 41.6), (tx + d * 12.6, by - 37.6), (tx + d * 13.2, by - 33.0),
                      (tx + d * 10.4, by - 27.0), (tx - d * 9.4, by - 27.0), (tx - d * 11.6, by - 34.0)])
        _stone(draw, trunk, sh=(3.0, 2.4))
        stroke(draw, [(tx + d * 12.8, by - 33.4), (tx + d * 8.6, by - 32.2), (tx + d * 5.4, by - 33.6)], 0.7, MARBLE_LINE)
        _crack(draw, [(tx + d * 12.0, by - 38.4), (tx + d * 8.2, by - 36.6), (tx + d * 9.2, by - 34.4)])
        cel(draw, Poly([(tx - d * 9.8, by - 30.0), (tx + d * 11.0, by - 30.0), (tx + d * 10.8, by - 26.4), (tx - d * 9.6, by - 26.4)]), BRONZE,
            sh=(0.0, 1.2))
        _col_helm(draw, tx + d * 3.4, by - 44.6, d, False)
        arm(True)
        # its left shoulder is the broken one, and the near one walking left
        _col_shoulder(draw, tx - d * 1.6, by - 39.8, -d, d < 0, k=1.2)
        return
    # head-on and from behind: a slab of a trunk on two columns of legs, the head small between
    # shoulders each as big as it is
    sway = ph * 0.8
    tx = cx + sway
    chip_side = -1 if back else 1    # its left shoulder is the broken one: the camera's right head-on
    for s in (-1, 1):
        lift = 1.6 if ph * s > 0 else 0.0
        lx = cx + s * 6.4
        _stone(draw, Poly([(lx - 4.8, by - 17.0), (lx + 4.8, by - 17.0), (lx + 4.0, base - 3.6 - lift), (lx - 4.0, base - 3.6 - lift)]), sh=(2.4, 0.0))
        stroke(draw, [(lx - 3.4, base - 10.8 - lift), (lx, base - 11.8 - lift), (lx + 3.4, base - 10.8 - lift)], 0.7, MARBLE_LINE)
        if s == -chip_side:
            _crack(draw, [(lx + 3.8, base - 9.6 - lift), (lx + 0.8, base - 8.2 - lift), (lx + 1.8, base - 6.2 - lift)])
        _stone(draw, RRect(lx - 5.2, base - 5.0 - lift, lx + 5.2, base - lift, 1.6), sh=(1.0, 1.0))
    _col_skirt(draw, tx - 12.0, tx + 12.0, by - 27.6, by - 14.2, 5)
    trunk = Poly([(tx - 14.6, by - 41.6), (tx + 14.6, by - 41.6), (tx + 16.0, by - 37.4), (tx + 11.4, by - 27.0), (tx - 11.4, by - 27.0),
                  (tx - 16.0, by - 37.4)])
    _stone(draw, trunk, sh=(3.6, 2.6))
    if back:
        _crack(draw, [(tx, by - 39.0), (tx, by - 31.0)], 0.7)
        _crack(draw, [(tx - 12.4, by - 36.6), (tx - 7.4, by - 34.6), (tx - 8.4, by - 31.6), (tx - 4.6, by - 30.4)], 1.2)
        _crack(draw, [(tx - 8.0, by - 33.4), (tx - 11.2, by - 31.4)], 0.9)
    else:
        # the chest, carved: a line under each breast, and the crack from the broken shoulder
        for s in (-1, 1):
            stroke(draw, [(tx + s * 1.2, by - 33.6), (tx + s * 5.6, by - 32.4), (tx + s * 10.4, by - 34.2)], 0.7, MARBLE_LINE)
        _crack(draw, [(tx + 12.6, by - 37.6), (tx + 8.0, by - 35.8), (tx + 8.8, by - 32.8), (tx + 5.0, by - 30.6)], 1.2)
        _crack(draw, [(tx + 8.4, by - 34.4), (tx + 11.4, by - 32.0)], 0.9)
    cel(draw, RRect(tx - 11.8, by - 30.0, tx + 11.8, by - 26.4, 0.8), BRONZE, sh=(0.0, 1.2))
    if not back:
        cel(draw, Ell(tx, by - 28.2, 2.7, 2.7), BRONZE_LT, sh=(0.6, 0.6), line_color=ink(BRONZE))
    for s in (-1, 1):
        fwd = -ph * s
        drop = 0.6 if fwd > 0 else (-1.4 if fwd < 0 else 0.0)
        ax = cx + s * 17.4
        _stone(draw, Limb([(tx + s * 16.0, by - 38.0), (ax + s * 0.5, by - 28.4 + drop * 0.5), (ax, by - 18.0 + drop)], [4.5, 4.3, 4.1], cap=False),
               sh=(2.0, 0.6))
        cel(draw, RRect(ax - 4.8, by - 23.2 + drop * 0.9, ax + 4.8, by - 18.4 + drop, 0.8), BRONZE, sh=(1.2, 0.8))
        _stone(draw, RRect(ax - 4.7, by - 17.8 + drop, ax + 4.7, by - 9.4 + drop, 2.2), sh=(1.2, 1.2))
        if not back:
            for k in (-1.5, 1.5):
                stroke(draw, [(ax + k, by - 12.2 + drop), (ax + k, by - 9.8 + drop)], 0.6, MARBLE_LINE)
        _col_shoulder(draw, tx + s * 15.6, by - 39.6, s, s == chip_side)
    _col_helm(draw, tx, by - 44.6, 0, back)


MOB_SOUTH_DRAW_FUNCTIONS = {
    'mob_brute': draw_mob_brute,
    'mob_jackal': draw_mob_jackal,
    'mob_colossus': draw_mob_colossus,
}


def main():
    for name, draw_func in MOB_SOUTH_DRAW_FUNCTIONS.items():
        generate_character(name, draw_func=draw_func)


if __name__ == "__main__":
    main()
