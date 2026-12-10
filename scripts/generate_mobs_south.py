#!/usr/bin/env python3
"""The MMO's mobs of the south row: the Cinderlands', the Dunes' and the Acropolis's (design/mmo.md, *Mobs*).

A mob is a character nobody plays (common/model/roster/Mobs.scala): it has a sheet as every
character has, four facings by eight poses, drawn with the same kit and held to the same rules
(scripts/SPRITES.md), and is read at a glance as a creature of its zone and not as a player.

Three of them here, each drawn against the ground it lives on:

- the Magma Brute, on the volcano's dark rock and grey ash: a hunched beast of slag, mostly molten
  (so it is the lightest thing on its ground), a few grey plates of crust on it split by glowing
  cracks, a big skull of darker crust with eyes and a jagged mouth of fire, and a little volcano for
  a hump, smoking. It lays its poses out itself (`mob_kit`): its chest swells and its vent puffs
  standing, it stamps, heaves both fists up beside its head wreathed in fire, and slams them down;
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
    sparkle, star, stroke, xform, glow, burst,
)
from mob_kit import Gait, dust, fang, frame_at, lock, mass, oval, spline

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
# few plates of grey crust split by glowing cracks, boulders for shoulders and fists, a big skull of
# crust with eyes and a mouth of fire, a vent smoking on its hump
# ===================================================================

# Its ground is dark rock and grey ash, so it is drawn the other way round from a rock monster:
# the body is the molten part, wide and orange with a furnace of a chest, and the crust is a few
# mid-grey plates at its ends (shoulders, fists, feet, skull, hips), each split by a crack with the
# fire showing in it. A chibi of a magma golem (2026-12-10, `mob_kit`): its skull of crust a size up
# (`BRU_K`) under a jagged brow, two eyes of fire burning with a halo, a jagged mouth of fire with
# crust for teeth, a crack of fire up its forehead, and **a little volcano for a hump, its crater
# glowing and smoking** (the stands' boulders are cracked rock, never a vent). Standing, its chest
# swells and the vent puffs; it stamps from foot to foot; it heaves both fists up beside its head,
# flames wreathing them, roaring; and slams them down onto the ground before it, fire bursting.
SLAG = (255, 142, 44)
SLAG_DEEP = (226, 80, 36)       # the molten body's shadow side
SLAG_HOT = (255, 210, 84)       # the chest, the eyes, the mouth
SLAG_CORE = (255, 246, 188)
SLAG_INK = (126, 38, 30)
CRUST = (126, 116, 132)
CRUST_LT = (182, 172, 184)
CRUST_DK = (84, 76, 96)
CRUST_INK = (44, 36, 54)
BRU_SMOKE = (200, 192, 204)
BRU_SMOKE_RIM = (104, 94, 116)
BRU_SKULL = (104, 94, 116)      # its skull a crust a shade darker than its plates, so its eyes of fire burn in it
BRU_K = 1.24        # the skull a size up: a brute is read by its face


def _bru_crack(draw, pts, w=1.3):
    """A crack in the crust with the fire showing: a dark lip, the fire, a hot thread."""
    stroke(draw, pts, w + 0.9, CRUST_INK)
    stroke(draw, pts, w, SLAG)
    stroke(draw, pts, w * 0.4, SLAG_CORE)


def _bru_plate(draw, shape, far=False, cracks=(), col=CRUST):
    """A plate of crust: grey, its lit rim pale, its shadow band deep, the cracks across it glowing."""
    c = shade(col, 0.6) if far else col
    mass(draw, shape, c, sh=(1.6, 1.6), tone=CRUST_DK if not far else shade(CRUST_DK, 0.5), hi=None if far else (1.0, 1.0), hi_tone=CRUST_LT,
         line_col=CRUST_INK, lw=1.2)
    for pts in cracks:
        _bru_crack(draw, pts, 1.0 if far else 1.3)


def _bru_molten(draw, shapes, far=False, patches=(), sh=(2.0, 1.8)):
    """The molten body as one mass: orange, its shadow side deep red, a rim of yellow light."""
    mass(draw, shapes, SLAG_DEEP if far else SLAG, sh=sh, tone=shade(SLAG_DEEP, 1.0) if far else SLAG_DEEP, hi=None if far else (1.2, 1.2),
         hi_tone=SLAG_HOT, line_col=SLAG_INK, patches=patches)


def _bru_smoke(draw, x, y, k=1.0, drift=1.0):
    """Smoke from the vent: a puff and two wisps above it, drifting to one side."""
    puffs = ((0.0, 0.0, 2.0), (-1.9, 0.9, 1.4), (2.0, 0.7, 1.5), (drift * 2.4, -3.0, 1.4), (drift * 3.8, -5.2, 0.9))
    for (u, v, r) in puffs:
        Ell(x + u * k, y + v * k, (r + 0.6) * k, (r * 0.9 + 0.6) * k).draw(draw, fill=BRU_SMOKE_RIM)
    for (u, v, r) in puffs:
        Ell(x + u * k, y + v * k, r * k, r * 0.9 * k).draw(draw, fill=BRU_SMOKE)
    Ell(x - 0.6 * k, y - 0.6 * k, 1.1 * k, 0.8 * k).draw(draw, fill=(236, 232, 240))


def _bru_vent(draw, x, y, k=1.0, puff=0.0, sparks=False, far=False, aside=0.0):
    """The little volcano on its hump: a cone of crust, its crater glowing, smoke over it (`puff` 0 to 1)."""
    cone = Poly([(x - 5.6 * k, y + 2.6 * k), (x - 2.6 * k, y - 3.2 * k), (x + 2.6 * k, y - 3.2 * k), (x + 5.6 * k, y + 2.6 * k)])
    _bru_plate(draw, cone, far=far, cracks=[[(x - 3.4 * k, y + 1.8 * k), (x - 1.8 * k, y - 0.2 * k), (x - 2.2 * k, y - 2.4 * k)]])
    Ell(x, y - 3.2 * k, 2.6 * k, 0.9 * k).draw(draw, fill=SLAG_INK)
    Ell(x, y - 3.1 * k, 2.0 * k, 0.6 * k).draw(draw, fill=SLAG_HOT)
    if puff > 0.0:
        _bru_smoke(draw, x + (0.4 + aside) * k, y - 6.0 * k - puff * 1.6, (0.7 + 0.4 * puff) * k, drift=1.0 + aside * 0.2)
    if sparks:
        for (u, v, r) in ((-2.6, -7.0, 0.9), (1.8, -9.4, 0.8), (3.6, -6.0, 0.7)):
            Ell(x + u * k, y + v * k, r + 0.4, r + 0.4).draw(draw, fill=SLAG_DEEP)
            Ell(x + u * k, y + v * k, r, r).draw(draw, fill=SLAG_CORE)


def _bru_eye(draw, x, y, s, k=1.0, flare=1.0):
    """An eye of fire in its socket of crust, its inner corner (away from `s`) cut down by the brow, a halo."""
    glow(draw, x, y, 3.4 * k * flare, SLAG_HOT, 0.85)
    Poly([(x + s * 2.4 * k, y - 1.7 * k), (x - s * 2.0 * k, y - 0.2 * k), (x - s * 1.6 * k, y + 1.3 * k), (x + s * 2.2 * k, y + 1.1 * k)]).draw(
        draw, fill=SLAG_HOT)
    Ell(x + s * 0.3 * k, y + 0.2 * k, 1.0 * k, 0.75 * k).draw(draw, fill=SLAG_CORE)


def _bru_mouth(draw, pts_top, pts_bot):
    """A jagged mouth of fire between two rows of crust teeth (the rows' points)."""
    Poly(pts_top + pts_bot[::-1]).draw(draw, fill=SLAG_INK)
    inner = [(x, y + 0.5) for (x, y) in pts_top[1:-1]] + [(x, y - 0.5) for (x, y) in pts_bot[1:-1]][::-1]
    if len(inner) >= 3:
        Poly(inner).draw(draw, fill=SLAG_HOT)


def _bru_fist(draw, x, y, s=1, k=1.0, far=False, fire=0.0, d=0):
    """A fist of crust, a boulder with knuckles, a crack of fire across it; `fire` > 0 flames licking up off it."""
    if fire > 0.0 and not far:
        flame(draw, x - s * 1.6 * k, y - 2.4 * k, 4.0 * k * fire, 7.0 * k * fire, sway=-s * 0.8, flip=s)
        flame(draw, x + s * 1.8 * k, y - 2.0 * k, 3.4 * k * fire, 5.6 * k * fire, sway=s * 0.8, flip=-s)
    shape = Poly(oval(x, y, 5.6 * k, 4.9 * k, s * 8.0))
    _bru_plate(draw, shape, far=far, cracks=[[(x - s * 3.6 * k, y - 0.6 * k), (x - s * 0.8 * k, y + 0.8 * k), (x + s * 1.6 * k, y - 0.4 * k),
                                              (x + s * 3.4 * k, y + 1.4 * k)]])
    if not far:
        for i in (-1, 0, 1):
            ux = x + (d * 3.0 * k if d else i * 2.2 * k)
            uy = y + (i * 1.9 * k if d else 2.6 * k)
            Ell(ux, uy, 1.3 * k, 0.9 * k).draw(draw, fill=CRUST_LT)


def _bru_face(draw, g, hx, hy, k, roar=0.0, flare=1.0, back=False):
    """The skull of crust coming at the camera (or going away): a jagged brow drawn down in a V, the eyes of fire
    under it, a crack of fire up the forehead, a jaw of crust with a jagged mouth of fire (`roar` opens it)."""
    def H(u, v):
        return (hx + u * k, hy + v * k)

    def P(pts):
        return Poly([H(u, v) for (u, v) in pts])

    skull = [P(spline([(-8.4, 0.0), (-8.0, -5.0), (-4.6, -8.6), (-1.6, -8.0), (0.0, -9.6), (2.0, -8.0), (4.6, -8.6), (8.0, -5.0), (8.4, 0.0),
                       (7.4, 4.4 + roar), (4.0, 7.6 + roar), (0.0, 8.4 + roar), (-4.0, 7.6 + roar), (-7.4, 4.4 + roar)], n=3))]
    for (u, v, du, dv, w) in ((-6.0, -6.2, -1.4, -2.4, 1.6), (-2.6, -8.4, -0.6, -3.0, 1.7), (1.4, -9.0, 0.4, -3.4, 1.8), (5.2, -7.2, 1.4, -2.6, 1.6)):
        skull.append(P(lock(u, v, du, dv, w, 0.2)))
    if back:
        _bru_plate(draw, skull, col=BRU_SKULL, cracks=[[H(0.0, -9.0), H(-1.2, -5.0), H(0.6, -1.0), H(-0.4, 3.0)], [H(-1.2, -5.0), H(-4.6, -3.6)]])
        return
    _bru_plate(draw, skull, col=BRU_SKULL, cracks=[[H(0.2, -9.2), H(-0.8, -6.4), H(0.6, -4.4)], [H(-6.6, 2.6), H(-7.6, 5.0)]])
    my = 4.2 + roar * 0.4
    top = [H(-5.2, my - 0.6), H(-3.6, my + 0.6), H(-2.0, my - 0.2), H(0.0, my + 0.8), H(2.0, my - 0.2), H(3.6, my + 0.6), H(5.2, my - 0.6)]
    bot = [H(-5.0, my + 0.4), H(-3.4, my + 0.8 + roar * 1.6), H(-1.8, my + 0.2 + roar * 2.4), H(0.0, my + 1.0 + roar * 2.6),
           H(1.8, my + 0.2 + roar * 2.4), H(3.4, my + 0.8 + roar * 1.6), H(5.0, my + 0.4)]
    _bru_mouth(draw, top, bot)
    for s in (-1, 1):
        ridge = P([(s * 8.6, -5.4), (s * 4.6, -4.6), (s * 1.0, -2.0), (s * 1.4, -0.6), (s * 4.8, -2.4), (s * 8.4, -2.8)])
        mass(draw, ridge, CRUST_DK, sh=None, hi=(0.7, 0.7), hi_tone=CRUST_LT, lw=0.9, line_col=CRUST_INK)
        _bru_eye(draw, *H(s * 4.4, -0.2), s, k, flare)


def _bru_head_side(draw, g, hx, hy, d, tilt, k, roar=0.0, flare=1.0):
    """The skull in profile about (hx, hy), the face toward `d`: a jutting brow, an eye of fire under it, a jaw of crust
    thrust out with a jagged mouth of fire (`roar` drops it), a crack of fire over the crown."""
    at = frame_at(hx, hy, d * tilt, d, k)
    hinge = (-2.0, 2.4)
    a = math.radians(roar * 22.0)
    c, s = math.cos(a), math.sin(a)

    def turn(pts):
        return [(hinge[0] + (u - hinge[0]) * c - (v - hinge[1]) * s, hinge[1] + (u - hinge[0]) * s + (v - hinge[1]) * c) for (u, v) in pts]

    inside = Poly(at([(-1.0, 2.0), (7.6, 2.4)] + turn([(7.6, 3.2), (-1.0, 3.6)])))
    inside.draw(draw, fill=SLAG_INK)
    if roar > 0.2:
        Poly(at([(0.0, 2.6), (6.6, 2.8)] + turn([(6.4, 3.0), (0.0, 3.2)]))).draw(draw, fill=SLAG_HOT)
    jaw = Poly(at(turn(spline([(-4.4, 2.0), (7.6, 2.6), (8.4, 4.6), (6.0, 7.0), (-1.0, 7.2), (-4.6, 5.0)], n=3))))
    _bru_plate(draw, jaw, col=BRU_SKULL, cracks=[at(turn([(0.4, 5.6), (2.6, 4.4), (4.6, 5.6)]))])
    for (u, up) in ((6.6, True), (3.8, True), (5.2, False)):
        if up:
            (rx, ry), = at(turn([(u, 2.8)]))
            fang(draw, rx, ry, 0.0, -1.6 * k, 0.8 * k, CRUST_LT)
        else:
            (rx, ry), = at([(u, 2.0)])
            fang(draw, rx, ry, 0.0, 1.6 * k, 0.8 * k, CRUST_LT)
    skull = [Poly(at(spline([(-6.4, 1.6), (-6.4, -3.6), (-3.4, -7.4), (1.0, -8.2), (5.0, -6.4), (8.0, -3.0), (8.6, 0.4), (7.0, 2.4), (-4.0, 3.0)], n=3)))]
    for (u, v, du, dv, w) in ((-5.0, -5.2, -2.6, -2.2, 1.6), (-1.6, -7.6, -1.4, -3.2, 1.8), (2.2, -7.8, -0.2, -3.2, 1.7), (5.6, -5.6, 0.6, -2.4, 1.5)):
        skull.append(Poly(at(lock(u, v, du, dv, w, 0.2))))
    _bru_plate(draw, skull, col=BRU_SKULL, cracks=[at([(-2.6, -7.6), (-1.6, -4.4), (-3.4, -1.6)]), at([(-1.6, -4.4), (1.0, -3.8)])])
    if roar <= 0.2:
        Poly(at([(1.0, 2.2), (2.4, 3.0), (3.8, 2.2), (5.2, 3.0), (6.8, 2.2), (6.6, 3.0), (1.0, 3.0)])).draw(draw, fill=SLAG_HOT)
    ridge = Poly(at([(0.4, -4.6), (5.0, -4.2), (9.0, -1.6), (8.4, -0.4), (4.6, -2.2), (0.6, -2.4)]))
    mass(draw, ridge, CRUST_DK, sh=None, hi=(0.7, 0.7), hi_tone=CRUST_LT, lw=0.9, line_col=CRUST_INK)
    (ex, ey), = at([(4.6, -0.6)])
    _bru_eye(draw, ex, ey, -d, k, flare)
    return at


def _brute_front(draw, g, cx, base, back):
    """Head-on and from behind: as wide as its tile, the boulders of its shoulders higher than the skull's crown, the
    arms bowed out to fists that hang by its knees; each stride the weight goes over onto the planted foot. Head-on
    the chest is a furnace; from behind the vent on its hump smokes between the shoulders. Ready, both fists heave up
    beside its head, wreathed in fire; at the strike they come down on the ground before it."""
    step = g.step
    sway = g.k(0.0, walk=-step * 0.9)
    sink = g.k(0.0, 0.0, -0.6, ready=-1.0, strike=2.4, walk=(-1.0 if g.passing else 0.6))
    bx = cx + sway
    breath = g.breath
    flare = g.k(1.0, 1.1, 1.35, ready=1.4, strike=1.4)
    ty = base - 24.0 + sink
    puff = g.k(0.4, 0.6, 1.0, ready=0.0, strike=0.0, walk=0.4)
    if not back and g.idle:
        # the vent's smoke drifting up past its shoulder, beyond the head
        _bru_smoke(draw, bx + 12.0, base - 45.0 + sink - puff * 1.6, 0.6 + 0.3 * puff, drift=1.4)
    for s in (-1, 1):
        lift = 2.0 if (g.walking and step * s > 0) else 0.0
        lx = cx + s * 7.8
        _bru_molten(draw, Limb([(lx - s * 0.8 + sway * 0.5, base - 15.0), (lx, base - 4.4 - lift)], [5.4, 4.8], cap=False), far=back, sh=(1.2, 0.4))
        _bru_plate(draw, Poly(oval(lx + s * 0.8, base - 2.6 - lift, 6.0, 3.0)))
    trunk = [Poly(oval(bx, ty, 14.6, 12.4 + breath * 0.6)), Poly(oval(bx - 10.0, ty - 7.6 - breath * 0.4, 8.6, 7.6)),
             Poly(oval(bx + 10.0, ty - 7.6 - breath * 0.4, 8.6, 7.6))]
    k = BRU_K * g.k(1.0, strike=1.06)
    hy = base - 37.4 + sink + g.k(0.0, -0.4, -1.2, ready=1.0, strike=3.0)
    roar = g.k(0.0, 0.2, 0.7, ready=1.2, strike=1.4)
    fire = g.k(0.0, 0.4, 0.8, ready=1.2, strike=0.0)
    if back:
        _bru_face(draw, g, bx, hy, k, roar, flare, back)
        spine = [(Poly([(bx - 2.2, ty - 12.0), (bx + 2.2, ty - 12.0), (bx + 3.4, ty - 4.0), (bx + 1.6, ty + 4.0), (bx, ty + 11.0), (bx - 1.6, ty + 4.0),
                        (bx - 3.4, ty - 4.0)]), SLAG_HOT, SLAG)]
        _bru_molten(draw, trunk, patches=spine)
        for (pts, cracks) in ((((-12.6, -8.4), (-5.0, -11.0), (-3.4, -3.6), (-5.4, 2.6), (-11.4, 1.6), (-13.6, -3.4)),
                               [((-10.0, -8.6), (-8.0, -4.6), (-9.6, -1.0))]),
                              (((3.4, -10.6), (11.6, -8.4), (13.6, -3.0), (11.0, 1.8), (5.0, 2.4), (3.2, -3.6)),
                               [((7.0, -9.4), (8.6, -5.0), (7.0, -1.0))])):
            _bru_plate(draw, Poly([(bx + u, ty + v) for (u, v) in pts]), cracks=[[(bx + u, ty + v) for (u, v) in c] for c in cracks])
        _bru_vent(draw, bx, ty - 9.0, 1.15, puff=puff if g.idle else 0.0, sparks=g.ready, aside=6.0)
    else:
        core = [(Poly(spline([(bx - 8.6, ty - 6.6), (bx - 4.4, ty - 10.6), (bx + 4.4, ty - 10.6), (bx + 8.6, ty - 6.6), (bx + 6.6, ty + 0.4),
                              (bx, ty + 4.0), (bx - 6.6, ty + 0.4)], n=3)), SLAG_HOT, SLAG),
                (Poly(spline([(bx - 4.8, ty - 6.4), (bx, ty - 8.6), (bx + 4.8, ty - 6.4), (bx + 3.4, ty - 1.4), (bx, ty + 0.8), (bx - 3.4, ty - 1.4)], n=3)),
                 SLAG_CORE, SLAG_HOT)]
        _bru_molten(draw, trunk, patches=core)
        glow(draw, bx, ty - 4.0, 6.0 * flare, SLAG_CORE, 0.35)
    _bru_plate(draw, Poly([(cx - 9.4, base - 16.0), (cx - 4.0, base - 17.6), (cx + 4.0, base - 17.6), (cx + 9.4, base - 16.0), (cx + 7.6, base - 11.0),
                           (cx, base - 9.2), (cx - 7.6, base - 11.0)]), cracks=[[(cx - 2.0, base - 17.0), (cx - 0.6, base - 14.0), (cx - 2.4, base - 11.6)]])
    def shoulders():
        for s in (-1, 1):
            sx, sy = bx + s * 14.2, ty - 10.8 - breath * 0.4
            _bru_plate(draw, Poly(spline([(sx - s * 7.6, sy + 2.6), (sx - s * 7.0, sy - 3.0), (sx - s * 2.6, sy - 6.6), (sx + s * 2.6, sy - 7.0),
                                          (sx + s * 6.8, sy - 3.0), (sx + s * 7.6, sy + 2.6), (sx + s * 3.0, sy + 6.0), (sx - s * 3.6, sy + 5.0)], n=3)),
                       cracks=[[(sx - s * 2.0, sy - 6.0), (sx - s * 0.4, sy - 2.4), (sx + s * 2.4, sy - 1.0), (sx + s * 2.0, sy + 2.8)]])

    if g.ready:
        if not back:
            _bru_face(draw, g, bx, hy, k, roar, flare, back)
        shoulders()
        for s in (-1, 1):
            pts = _bez((bx + s * 13.0, ty - 8.0), (bx + s * 22.0, ty - 20.0), (bx + s * 14.4, base - 45.0), 5)
            _bru_molten(draw, Limb(pts, [5.0, 4.9, 4.8, 4.7, 4.6, 4.4]))
            _bru_fist(draw, bx + s * 14.4, base - 44.4, s, 1.0, fire=fire)
        return
    if g.strike:
        if not back:
            _bru_face(draw, g, bx, hy, k, roar, flare, back)
        shoulders()
        for s in (-1, 1):
            pts = _bez((bx + s * 13.0, ty - 8.0), (bx + s * 18.0, ty + 4.0), (bx + s * 7.0, base - 7.6), 5)
            _bru_molten(draw, Limb(pts, [5.0, 4.9, 4.8, 4.7, 4.6, 4.4]))
            if not back:
                _bru_fist(draw, bx + s * 6.4, base - 5.4, s, 1.08)
        if back:
            burst(draw, bx, base - 46.0, 4.4, SLAG_HOT, points=6, rot=-90.0, rim=SLAG_INK, fat=1.3)
        else:
            dust(draw, bx, base - 1.6, k=0.85, col=(150, 140, 146), rim=(84, 76, 92), spread=1.3)
            burst(draw, bx, base - 5.0, 5.2, SLAG_HOT, points=7, rot=-90.0, rim=SLAG_INK, fat=1.4)
        return
    shoulders()
    for s in (-1, 1):
        sw = -step * s * (-1.0 if back else 1.0)
        drop = 1.0 if sw > 0 else (-1.4 if sw < 0 else 0.0)
        heave = g.k(0.0, 0.4, 1.0)
        kx, ky = bx + s * 17.4, base - 10.2 + drop - heave
        pts = _bez((bx + s * 13.0, ty - 8.4 - heave), (bx + s * 21.0, ty + 2.4 + drop * 0.5), (kx, ky - 3.0), 5)
        _bru_molten(draw, Limb(pts, [5.0, 4.9, 4.8, 4.7, 4.6, 4.4]))
        _bru_fist(draw, kx, ky, s, fire=fire * 0.7)
    if not back:
        _bru_face(draw, g, bx, hy, k, roar, flare, back)


def _brute_side(draw, g, cx, base, d):
    """Lumbering in profile: the hump with its vent highest and at the back, the big skull low and forward of it over
    a chest that glows down its front, the near arm hanging before the legs to a fist by the ankle. Ready, both fists
    heaved up behind its head; at the strike they come down onto the ground before it."""
    step = g.step
    lean = g.k(6.0, 6.0, 3.0, ready=-6.0, strike=14.0, walk=7.0)
    sink = g.k(0.0, 0.0, -0.6, ready=-0.8, strike=2.0, walk=(-1.0 if g.passing else 0.6))
    bx = cx - d * g.k(3.4, ready=2.2, strike=5.0)
    at = frame_at(bx, base - 22.0 + sink, d * lean, d)
    flare = g.k(1.0, 1.1, 1.35, ready=1.4, strike=1.4)
    puff = g.k(0.25, 0.6, 1.0, ready=0.0, strike=0.0, walk=0.25)
    fire = g.k(0.0, 0.4, 0.8, ready=1.2, strike=0.0)
    arm_sw, leg_sw = step * 3.4, -step * 3.4

    def leg(near):
        sw = leg_sw if near else -leg_sw
        if g.strike:
            sw = 2.4 if near else -3.0
        off = 0.0 if near else 3.0
        lift = 1.8 if (g.walking and sw < 0) else 0.0
        hipx = bx - d * (3.4 - off)
        fx = hipx + d * sw
        knee = (hipx + d * (sw * 0.5 + 1.6), base - 8.6)
        _bru_molten(draw, Limb([(hipx, base - 15.0), knee, (fx, base - 4.0 - lift)], [5.6, 5.0, 4.6], cap=False), far=not near, sh=(1.2, 0.4))
        _bru_plate(draw, Poly(oval(fx + d * 1.6, base - 2.6 - lift, 6.2, 3.0)), far=not near)

    def arm(near):
        sw = arm_sw if near else -arm_sw
        off = 0.0 if near else 3.0
        (sx, sy), = at([(2.0 + off * 0.4, -8.4)])
        if g.ready:
            pts = _bez((sx, sy), (sx - d * (6.0 - off * 0.6), sy - 9.0), (sx - d * (2.0 - off), sy - 15.6), 5)
            fist = (pts[-1][0], pts[-1][1] - 1.4)
        elif g.strike:
            pts = _bez((sx, sy), (sx + d * (12.0 - off * 0.4), sy + 2.0), (sx + d * (15.0 - off), base - 8.6), 5)
            fist = (pts[-1][0] + d * 0.6, base - 5.4)
        else:
            lift = 1.2 if sw < 0 else 0.0
            heave = g.k(0.0, 0.4, 1.0)
            kx, ky = bx + d * (13.4 + off * 0.4 + sw), base - 10.0 - lift - heave
            pts = _bez((sx, sy - heave), (bx + d * (17.0 + off * 0.4 + sw * 0.3), base - 22.0), (kx - d * 0.4, ky - 2.8), 5)
            fist = (kx, ky)
        _bru_molten(draw, Limb(pts, [5.0, 4.9, 4.8, 4.7, 4.6, 4.4]), far=not near)
        _bru_fist(draw, fist[0], fist[1], d, 1.0, far=not near, fire=fire if near else 0.0, d=d)
        if near:
            ex, ey = pts[2]
            _bru_plate(draw, Poly(oval(ex, ey, 4.6, 3.6, 20.0 * d)), cracks=[[(ex - 2.4, ey - 1.0), (ex, ey + 0.6), (ex + 2.4, ey - 0.4)]])

    leg(False)
    arm(False)
    trunk = [Poly(at(oval(-3.0, -1.0, 11.8, 14.0))), Poly(at(oval(-5.6, -9.0, 10.0, 8.8))), Poly(at(oval(0.0, 5.0, 10.2, 8.4)))]
    belly = Poly(at([(2.6, -6.0), (14.0, -6.0), (14.0, 14.0), (4.0, 14.0), (5.4, 6.0), (3.0, 1.0)]))
    core = Poly(at([(6.4, -4.0), (14.0, -4.0), (14.0, 8.0), (7.2, 8.0), (8.0, 2.4)]))
    _bru_molten(draw, trunk, patches=[(belly, SLAG_HOT, SLAG), (core, SLAG_CORE, SLAG_HOT)])
    # the crust down its back, the molten body showing wide between its plates, the vent on its hump
    for (pts, cr) in ((((-11.0, -14.4), (-16.6, -10.8), (-16.0, -3.4), (-11.0, -2.4), (-9.0, -8.0)), ((-13.4, -12.0), (-12.0, -8.4), (-13.6, -5.0))),
                      (((-11.6, 0.6), (-15.6, 2.0), (-14.0, 9.0), (-9.4, 9.6), (-8.4, 4.4)), ((-12.6, 2.6), (-11.0, 5.4), (-12.0, 8.0)))):
        _bru_plate(draw, Poly(at(pts)), cracks=[at(cr)])
    (vx, vy), = at([(-6.0, -17.0)])
    _bru_vent(draw, vx, vy, 1.0, puff=puff, sparks=g.ready)
    leg(True)
    roar = g.k(0.0, 0.2, 0.7, ready=1.2, strike=1.4)
    tilt = g.k(0.0, 0.0, -8.0, ready=-14.0, strike=12.0, walk=2.0 * step) + lean * 0.5
    (hx, hy), = at([(10.6, -10.0 + g.k(0.0, -0.4, -1.0, ready=0.0, strike=2.0))])
    arm(True)
    _bru_head_side(draw, g, hx, hy, d, tilt, BRU_K * g.k(1.08, strike=1.12), roar, flare)
    if g.strike:
        dust(draw, bx + d * 14.4, base - 1.6, k=0.66, col=(150, 140, 146), rim=(84, 76, 92))
        burst(draw, bx + d * 14.4, base - 5.0, 4.4, SLAG_HOT, points=7, rot=-90.0, rim=SLAG_INK, fat=1.4)


def draw_mob_brute(draw, ox, oy, direction, frame):
    d, back, base, cx, _ = _setup(ox, oy, direction, frame, bob=STILL)
    g = Gait(frame)
    if d:
        _brute_side(draw, g, cx, base, d)
    else:
        _brute_front(draw, g, cx, base, back)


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
