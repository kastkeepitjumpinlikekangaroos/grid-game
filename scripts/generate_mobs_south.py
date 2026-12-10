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
  flanks and a cream belly, so it is never one sand colour from nose to tail; its head a size up
  under great ears, amber eyes lined in black, a sly grin with a fang, a scrap of a pharaoh's gold
  collar. It lays its poses out itself (`mob_kit`): it lopes, cocks its head and grins with its
  tongue out, crouches snarling with its ears pinned and its hackles up, and lunges with jaws wide;
- the Marble Colossus, on the temple city's grass and pale paving: a statue walking, white marble
  with a statue's proportions (a small helmeted head on a slab of a trunk, boulders of fists at its
  knees), a strong blue-grey shadow side, bronze bands and a verdigris crest to carry it where the
  paving is as pale as it is, the gods' gold ichor glowing in its cracks and its eyes, an olive sprig
  growing out of its broken shoulder. It lays its poses out itself (`mob_kit`): it stamps, flexes
  like a hero's statue, heaves its right fist up over its head and hammers it down onto the ground.

    python3 scripts/generate_mobs_south.py      # -> sprites/mob_*.png for these three (run from the repo's root)
    python3 scripts/generate_mobs.py            # every mob
"""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from sprite_base import (
    Ell, Limb, Poly, arc_pts, bez as _bez, burst, creature_setup as _setup, flame, generate_character, glow, ink,
    lit, shade, stroke,
)
from mob_kit import Gait, brow, dust, fang, frame_at, lock, mass, oval, snap, spline

STILL = (0, 0, 0, 0)     # no bob of the setup's own: the three lay their poses out themselves (`mob_kit`)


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
# than the animal's: the saddle runs from the nape to the tip of the tail and half way down the
# flank, the darkest thing on the sand, frosted silver along its lower edge, with rust under it and
# cream only where the rust or the ink borders it. With less black it was a fox. Kept apart from
# the Wolf (grey, stocky, ruffed) by its build (a thin barrel on long legs, no ruff), its ears (half
# as tall again) and its lope: where the Wolf trots, this stretches out and gathers. A chibi of the
# tomb jackal (2026-12-10, `mob_kit`): its head a size up (`JK_K`) under ears nearly as tall again,
# amber eyes lined in black under a scowl, a sly grin with a fang over its lip, cream cheeks fluffed
# out, and **a scrap of a pharaoh's collar round its neck, gold and lapis** (Anubis's beast, out of the
# tombs). It lopes (stretched out, gathered under itself); for idle an ear turns, then it cocks its
# head and grins with its tongue out, its brush wagging; it crouches with its ears pinned and its
# hackles up, snarling, and lunges with its jaws wide.
JK_RUST = (210, 116, 54)
JK_RUST_DK = (156, 72, 40)
JK_FAR = (176, 92, 48)
JK_BACK = (50, 44, 60)
JK_BACK_DK = (30, 26, 38)
JK_SILVER = (214, 214, 224)
JK_CREAM = (252, 238, 206)
JK_EAR_IN = (250, 212, 188)
JK_NOSE = (34, 28, 40)
JK_EYE = (255, 200, 50)
JK_INK = (46, 26, 30)
JK_MOUTH = (150, 40, 52)
JK_TONGUE = (255, 128, 140)
JK_GOLD = (252, 204, 70)
JK_GOLD_DK = (176, 116, 30)
JK_LAPIS = (40, 84, 206)
JK_K = 1.42         # the head a size up: a jackal is read by its ears and its grin


def _jk_mass(draw, shapes, far=False, patches=(), sh=(1.4, 1.4), lw=1.2):
    """Rust as one mass, the jackal's own ink round it."""
    mass(draw, shapes, JK_FAR if far else JK_RUST, patches=patches, sh=sh, tone=JK_RUST_DK if not far else shade(JK_RUST_DK, 0.6),
         hi=None if far else (1.0, 1.0), line_col=JK_INK, lw=lw)


def _jk_eye(draw, x, y, s, k=1.0, shut=0.0):
    """An amber eye lined in black, its line running back and down from its outer corner (`s` the outer side), cut
    down toward the snout by a scowl; `shut` narrows it to a sly slit."""
    h = 1.25 * (1.0 - 0.6 * shut)
    stroke(draw, [(x + s * 1.2 * k, y + 0.2 * k), (x + s * 2.4 * k, y + 0.9 * k)], 0.55 * k, JK_NOSE)
    Ell(x, y, 1.55 * k, h * k).draw(draw, fill=JK_NOSE)
    Ell(x, y, 1.15 * k, (h - 0.35) * k).draw(draw, fill=JK_EYE)
    Ell(x - s * 0.15 * k, y + 0.05 * k, 0.45 * k, max(0.25, h - 0.45) * k).draw(draw, fill=JK_NOSE)
    Ell(x + s * 0.45 * k, y - 0.3 * k, 0.32 * k, 0.32 * k).draw(draw, fill=(255, 250, 230))
    brow(draw, x + s * 2.2 * k, y - 2.4 * k, x - s * 1.9 * k, y - 1.0 * k, 0.95 * k, 0.35 * k, JK_NOSE)


def _jk_collar(draw, pts, w=1.5, jewel=None):
    """The scrap of a pharaoh's collar along `pts`: a band of gold lit along its top, a drop of lapis hung from it at
    `jewel` (an index into `pts`)."""
    stroke(draw, pts, w + 1.1, JK_INK)
    stroke(draw, pts, w, JK_GOLD)
    stroke(draw, [(x, y - w * 0.3) for (x, y) in pts], w * 0.35, (255, 240, 170))
    if jewel is not None:
        x, y = pts[jewel]
        Ell(x, y + w * 0.9, w * 0.95, w * 1.1).draw(draw, fill=JK_INK)
        Ell(x, y + w * 0.9, w * 0.6, w * 0.75).draw(draw, fill=JK_LAPIS)
        Ell(x - w * 0.2, y + w * 0.6, w * 0.22, w * 0.22).draw(draw, fill=(180, 210, 255))


def _jk_tail(draw, root, bend, tip, far=False, z=1.0):
    """The brush: fullest past its middle, rust at its root, black over all its last half and along its top."""
    pts = _bez(root, bend, tip, 7)
    shape = Limb(pts, [1.6 * z, 2.6 * z, 3.4 * z, 3.8 * z, 3.8 * z, 3.2 * z, 2.0 * z, 0.4], cap=False)
    tx, ty = tip
    mx, my = pts[3]
    black = Poly([(mx + (mx - tx) * 0.2 - (ty - my) * 1.2, my + (my - ty) * 0.2 + (tx - mx) * 1.2),
                  (mx + (mx - tx) * 0.2 + (ty - my) * 1.2, my + (my - ty) * 0.2 - (tx - mx) * 1.2),
                  (tx + (tx - mx) * 0.6 + (ty - my) * 1.2, ty + (ty - my) * 0.6 - (tx - mx) * 1.2),
                  (tx + (tx - mx) * 0.6 - (ty - my) * 1.2, ty + (ty - my) * 0.6 + (tx - mx) * 1.2)])
    _jk_mass(draw, shape, far=far, patches=[(black, JK_BACK, JK_BACK_DK)], sh=(0.9, 0.9), lw=1.1)


def _jk_head_side(draw, g, hx, hy, d, tilt, k, gape=0.0, ears=0.0, tongue=0.0, shut=0.0, turned=0.0):
    """The head in profile about (hx, hy), the nose toward `d`: a round skull, the long narrow muzzle to a black nose,
    the cream jaw on a hinge (`gape`), a fang over the lip, the eye lined in black under its scowl, and the two great
    ears (`ears` -1 pinned flat back, `turned` the near one swung round); `tongue` lolls out of a grin."""
    at = frame_at(hx, hy, d * tilt, d, k)
    hinge = (0.4, 1.6)
    a = math.radians(gape * 30.0)
    c, s = math.cos(a), math.sin(a)

    def turn(pts):
        return [(hinge[0] + (u - hinge[0]) * c - (v - hinge[1]) * s, hinge[1] + (u - hinge[0]) * s + (v - hinge[1]) * c) for (u, v) in pts]

    # the far ear beyond the skull, a little ahead of the near one
    far_ear = Poly(at(lock(0.8, -3.2, -1.4 + ears * 5.0, -9.0 - ears * 5.0, 2.3, 0.2)))
    _jk_mass(draw, far_ear, far=True, sh=None, lw=1.0)
    if gape > 0.15 or tongue > 0.1:
        inside = Poly(at([(0.4, 0.8), (7.8, 1.0)] + turn([(7.2, 2.2), (1.0, 2.8)])))
        mass(draw, inside, JK_MOUTH, sh=None, hi=None, lw=0.6, line_col=JK_INK)
    if tongue > 0.1:
        tg = turn(spline([(3.0, 2.2), (6.6, 2.4), (7.6, 2.6 + 2.6 * tongue), (6.8, 4.0 + 2.8 * tongue), (5.6, 3.4 + 2.2 * tongue), (4.4, 3.0)], n=3))
        mass(draw, Poly(at(tg)), JK_TONGUE, sh=(0.0, 0.6), hi=None, lw=0.7, line_col=JK_MOUTH)
    jaw = Poly(at(turn(spline([(-2.4, 1.4), (7.2, 1.8), (7.8, 2.6), (6.4, 3.4), (0.4, 3.8), (-2.8, 2.8)], n=3))))
    mass(draw, jaw, JK_CREAM, sh=(0.6, 0.8), hi=None, lw=1.0, line_col=JK_INK)
    if gape > 0.3:
        for (u, ln) in ((7.0, 1.3), (4.4, 0.9)):
            (rx, ry), (tx, ty) = at(turn([(u, 1.8), (u + 0.2, 1.8 - ln)]))
            fang(draw, rx, ry, tx - rx, ty - ry, 0.5 * k)
    skull = [Poly(at(oval(0.0, -0.8, 4.8, 4.4))), Poly(at(spline([(0.4, -3.6), (4.4, -2.4), (8.2, -0.8), (8.8, 0.4), (7.8, 1.4), (0.6, 1.8)], n=3)))]
    cheek = Poly(at(spline([(-3.6, 1.0), (-1.0, 0.4), (3.4, 1.0), (8.4, 1.2), (8.6, 2.6), (1.0, 4.6), (-3.8, 3.6)], n=3)))
    tufts = [Poly(at(lock(-3.0, 2.0, -2.6, 1.6, 1.2, 0.2))), Poly(at(lock(-1.6, 2.6, -1.6, 2.4, 1.0, 0.2)))]
    nape = Poly(at([(-6.0, -6.4), (-1.6, -5.4), (-3.0, -2.0), (-6.0, 1.0)]))
    (gx, gy), = at([(-0.6, -3.0)])
    _jk_mass(draw, skull + tufts, sh=(1.2, 1.1), patches=[(cheek, JK_CREAM, shade(JK_CREAM, 1.0)), (nape, JK_BACK, JK_BACK_DK)])
    gl = draw.sub()
    Ell(gx, gy, 1.6 * k, 0.8 * k).draw(gl, fill=lit(JK_RUST, 1.6) + (150,))
    draw.merge(gl)
    stroke(draw, at([(8.6, 0.3), (6.6, 1.0)]), 0.5 * k, JK_INK)       # the lip's line under the nose
    if gape <= 0.3:
        # a sly grin: the mouth's line turned up at the cheek, a fang over the lip
        stroke(draw, at([(7.4, 1.6), (4.6, 1.9), (2.4, 1.4), (1.6, 0.6)]), 0.55 * k, JK_INK)
        (rx, ry), = at([(5.0, 1.8)])
        fang(draw, rx, ry, 0.0, 1.5 * k, 0.5 * k)
    (nx, ny), = at([(8.5, -0.3)])
    Ell(nx, ny, 1.3 * k, 1.05 * k).draw(draw, fill=JK_NOSE)
    Ell(nx - 0.4 * k, ny - 0.35 * k, 0.4 * k, 0.3 * k).draw(draw, fill=(150, 140, 160))
    (ex, ey), = at([(2.6, -1.4)])
    _jk_eye(draw, ex, ey, -d, k * 0.95, shut)
    sw = turned
    ear = Poly(at(lock(-1.2, -3.4, -2.2 + ears * 5.2 - sw * 1.6, -9.6 - ears * 5.4 + sw * 0.8, 2.7 - sw * 0.6, 0.25)))
    inner = Poly(at(lock(-1.0, -3.6, -1.8 + ears * 4.2 - sw * 1.2, -7.4 - ears * 4.2 + sw * 0.6, 1.4 - sw * 0.5, 0.2)))
    _jk_mass(draw, ear, sh=(0.8, 0.8), lw=1.1)
    inner.draw(draw, fill=JK_EAR_IN)
    return at


# the lope in profile, each leg as its joints from the middle of the body (the last is the paw, from the ground):
# standing, stretched out, gathered; crouched to spring; thrown out in the lunge
_JK_FORE = {"0": ((6.2, -11.0), (6.6, -6.0), (6.4, -1.6)), "1": ((6.6, -11.0), (10.8, -7.4), (14.0, -3.8)),
            "pass": ((6.2, -11.4), (9.2, -8.4), (6.4, -5.0)),
            "-1": ((5.8, -11.0), (5.0, -6.0), (1.8, -2.8)), "ready": ((6.0, -8.6), (9.2, -4.6), (10.4, -1.6)),
            "strike": ((6.8, -11.6), (11.6, -10.6), (15.0, -9.4))}
_JK_HIND = {"0": ((-8.8, -12.4), (-6.4, -8.6), (-10.4, -5.4), (-9.2, -1.6)), "1": ((-9.2, -12.4), (-10.6, -9.0), (-14.6, -6.8), (-16.6, -3.6)),
            "pass": ((-8.8, -12.4), (-4.6, -10.2), (-9.0, -7.6), (-6.0, -4.4)),
            "-1": ((-8.4, -12.4), (-4.2, -9.0), (-6.2, -5.0), (-2.4, -1.6)), "ready": ((-8.4, -10.4), (-4.6, -7.6), (-9.0, -4.6), (-7.2, -1.6)),
            "strike": ((-9.2, -12.4), (-11.8, -9.0), (-15.0, -5.6), (-16.4, -2.4))}


def _jackal_side(draw, g, cx, base, d):
    step = g.step
    key = "ready" if g.ready else ("strike" if g.strike else (("pass" if g.passing else "%d" % step) if g.walking else "0"))
    rise = g.k(0.0, ready=-2.6, strike=1.4, walk={0.0: 1.6, 1.0: 0.8, -1.0: -1.0}[step])
    lean = g.k(0.0, 0.0, 0.0, ready=5.0, strike=-3.0, walk=step * 1.6)
    bx = cx - d * 3.4
    by = base - rise
    at = frame_at(bx, by, d * lean, d)
    run = max(0.0, step) if g.walking else (0.3 if g.strike else 0.0)

    def leg(table, near):
        off, up = (0.0, 0.0) if near else (2.0, 0.9)
        joints = table[key]
        pts = []
        for i, (u, v) in enumerate(joints):
            if i == len(joints) - 1 and not g.strike:
                pts.append((bx + d * (u + off), base + v - up))
            else:
                (px, py), = at([(u + off, v - up)])
                pts.append((px, py))
        w = [3.2, 2.2, 1.7, 1.6] if len(pts) == 4 else [2.7, 1.9, 1.6]
        px, py = pts[-1]
        paw = Poly(oval(px + d * 0.9, py + 0.2, 2.3, 1.45))
        mass(draw, [Limb(pts, w), paw], JK_FAR if not near else JK_RUST, sh=(0.8, 0.4), tone=JK_RUST_DK, hi=None, line_col=JK_INK, lw=1.0,
             patches=[(Poly(oval(px + d * 0.9, py + 0.2, 2.6, 1.6)), JK_BACK if not near else shade(JK_BACK, 0.4), JK_BACK_DK)])

    # the brush: streaming back as it lopes; up and stiff as it crouches; swinging as it grins
    wag = g.k(0.0, 0.4, 1.0) * (1.0 if g.t == 2 else 0.0)
    (t0x, t0y), = at([(-12.4, -16.6)])
    if g.ready:
        mid, tip = (-17.6, -19.6), (-20.8, -19.6)
    elif g.strike:
        mid, tip = (-17.4, -17.4), (-21.0, -16.0)
    elif g.walking:
        mid, tip = (-17.4, -17.6 + run * 0.6), (-20.0 - run * 0.8, -14.6 + run * 1.0)
    else:
        mid, tip = (-17.8, -16.6 - wag * 2.6), (-19.6 + wag * 0.6, -9.6 - wag * 6.4)
    _jk_tail(draw, (t0x, t0y), at([mid])[0], at([tip])[0])
    leg(_JK_FORE, False)
    leg(_JK_HIND, False)
    # the head's place: high on the neck, lowered and thrust out to snarl, out ahead in the lunge
    hdx = g.k(12.6, 12.8, 12.2, ready=13.4, strike=14.2)
    hdy = g.k(-21.6, -21.4, -22.4, ready=-16.8, strike=-18.6) + (0.6 if g.walking and not g.passing else 0.0)
    breath = g.breath * 0.4
    hack = g.k(0.0, ready=1.0, strike=0.6)
    body = [Poly(at(oval(5.6, -15.4, 5.8, 6.2 + breath))), Limb(at([(-9.6, -15.6), (-2.6, -16.4 - breath * 0.5), (4.6, -16.0)]), [4.6, 3.6, 5.4]),
            Poly(at(oval(-9.0, -15.6, 5.0, 5.2))), Limb(at([(7.6, -18.0), (hdx - 1.6, hdy + 2.8)]), [4.4, 3.4])]
    # hackles: the saddle's fur standing up along the back as it crouches
    for i, u in enumerate((5.4, 2.0, -1.4, -4.8, -8.2)):
        if hack > 0.05:
            body.append(Poly(at(lock(u, -20.4 + abs(u) * 0.02, -1.6, -2.6 * hack - (0.6 if i % 2 else 0.0), 1.6, 0.2))))
    saddle = Poly(at([(hdx - 1.0, hdy - 6.0), (hdx + 0.4, hdy + 1.0), (9.6, -17.4), (6.0, -15.6), (1.0, -15.0), (-4.0, -15.2), (-9.0, -14.6),
                      (-15.0, -14.0), (-16.0, -28.0), (hdx - 1.0, -30.0)]))
    frost = Poly(at([(hdx + 1.4, hdy + 2.6), (10.4, -15.4), (7.6, -14.2), (5.0, -13.0), (2.6, -13.8), (0.0, -12.8), (-2.6, -13.8), (-5.2, -12.8),
                     (-8.0, -13.4), (-10.6, -12.4), (-14.0, -12.6), (-14.0, -28.0), (hdx + 1.4, -30.0)]))
    belly = Poly(at([(hdx + 2.0, hdy + 4.0), (10.6, -15.0), (8.6, -10.6), (4.0, -10.6), (-2.0, -12.2), (-6.0, -12.0), (-6.0, -4.0), (hdx + 2.0, -4.0)]))
    _jk_mass(draw, body, sh=(1.6, 1.6), patches=[(belly, JK_CREAM, shade(JK_CREAM, 1.0)), (frost, JK_SILVER, shade(JK_SILVER, 1.2)),
                                                 (saddle, JK_BACK, JK_BACK_DK)])
    # the collar, at the root of the neck
    _jk_collar(draw, at([(8.4, -20.6), (9.6, -18.4), (10.6, -16.2), (11.2, -14.0)]), 1.7, jewel=3)
    leg(_JK_FORE, True)
    leg(_JK_HIND, True)
    tilt = g.k(0.0, 4.0, -16.0, ready=10.0, strike=-6.0, walk=1.6 * step) + lean
    gape = g.k(0.0, 0.0, 0.5, ready=0.55, strike=1.2, walk=0.35 if step > 0 else 0.0)
    ears = g.k(0.0, 0.0, 0.0, ready=-1.0, strike=-0.7, walk=-0.25 * run)
    (hx, hy), = at([(hdx, hdy)])
    hat = _jk_head_side(draw, g, hx, hy, d, tilt, JK_K, gape, ears, tongue=g.k(0.0, 0.0, 1.0), shut=g.k(0.0, 0.0, 0.6),
                        turned=g.k(0.0, 1.0, 0.0))
    if g.ready:
        # the snarl: lips drawn back off the teeth
        for (u, ln) in ((6.8, 1.6), (4.6, 1.2)):
            (rx, ry), = hat([(u, 1.6)])
            fang(draw, rx, ry, 0.0, ln * JK_K, 0.55 * JK_K)
        dust(draw, bx + d * 10.6, base - 0.6, k=0.42, col=(240, 222, 168), rim=(186, 150, 90))
    if g.strike:
        (sx, sy), = hat([(8.2, 2.0)])
        snap(draw, sx, sy, 0.0 if d > 0 else 180.0, r=2.6, col=(255, 250, 236), rim=JK_RUST_DK)


def _jk_face(draw, g, hx, hy, k, gape=0.0, ears=0.0, tongue=0.0, shut=0.0, cock=0.0, turned=0.0):
    """The face coming at the camera: a round skull under two great ears, cream cheeks fluffed out to the sides, the
    muzzle foreshortened down the middle of it to a black nose, the amber eyes lined in black, the jaw under it
    opening (`gape`), a sly grin with a fang; `cock` tilts the whole head."""
    def H(u, v):
        a = math.radians(cock)
        c, s = math.cos(a), math.sin(a)
        return (hx + (u * c - v * s) * k, hy + (u * s + v * c) * k)

    def P(pts):
        return Poly([H(u, v) for (u, v) in pts])

    for sd in (-1, 1):
        tw = turned if sd > 0 else 0.0
        ear = P(lock(sd * 3.4, -3.0, sd * (2.4 - ears * 4.6 + tw * 1.4), -10.0 - ears * 5.0 + tw * 1.0, 2.9 - tw * 0.6, 0.25))
        _jk_mass(draw, ear, sh=(0.8, 0.8), lw=1.1)
        P(lock(sd * 3.5, -3.6, sd * (2.0 - ears * 3.6 + tw * 1.0), -7.6 - ears * 3.8 + tw * 0.8, 1.5 - tw * 0.5, 0.2)).draw(draw, fill=JK_EAR_IN)
    jaw = 0.4 + gape * 3.0
    if gape > 0.15 or tongue > 0.1:
        mass(draw, P(spline([(-2.6, 3.4), (2.6, 3.4), (2.2, 4.8 + jaw), (0.0, 5.6 + jaw), (-2.2, 4.8 + jaw)], n=3)), JK_MOUTH, sh=None, hi=None, lw=0.6,
             line_col=JK_INK)
    if tongue > 0.1:
        mass(draw, P(spline([(-1.4, 4.4), (1.4, 4.4), (1.5, 6.0 + tongue * 2.6), (0.0, 7.0 + tongue * 2.8), (-1.5, 6.0 + tongue * 2.6)], n=3)),
             JK_TONGUE, sh=(0.0, 0.6), hi=None, lw=0.7, line_col=JK_MOUTH)
    mass(draw, P(oval(0.0, 5.6 + jaw, 2.6, 1.4)), JK_CREAM, sh=(0.0, 0.8), hi=None, lw=1.0, line_col=JK_INK)
    if gape > 0.3:
        for sd in (-1, 1):
            rx, ry = H(sd * 1.4, 5.0 + jaw)
            fang(draw, rx, ry, 0.0, -1.4 * k, 0.5 * k)
    skull = [P(oval(0.0, -0.4, 5.4, 4.6))]
    tufts = [P(lock(sd * 4.0, 1.2, sd * 3.2, 1.8, 1.4, 0.2)) for sd in (-1, 1)] + [P(lock(sd * 3.4, 2.6, sd * 2.2, 2.4, 1.1, 0.2)) for sd in (-1, 1)]
    cheeks = P(spline([(-7.0, -0.8), (-3.2, -0.2), (0.0, 0.8), (3.2, -0.2), (7.0, -0.8), (7.0, 6.0), (0.0, 7.0), (-7.0, 6.0)], n=3))
    _jk_mass(draw, skull + tufts, sh=(1.2, 1.1), patches=[(cheeks, JK_CREAM, shade(JK_CREAM, 1.0))])
    muzzle = P(spline([(-2.2, -0.4), (2.2, -0.4), (2.4, 2.6), (1.4, 4.0), (0.0, 4.4), (-1.4, 4.0), (-2.4, 2.6)], n=3))
    mass(draw, muzzle, JK_CREAM, sh=(0.8, 0.8), tone=shade(JK_CREAM, 1.0), hi=None, lw=0.9, line_col=JK_INK,
         patches=[(P([(-1.1, -5.0), (1.1, -5.0), (0.9, 1.8), (-0.9, 1.8)]), JK_RUST, JK_RUST_DK)])
    Ell(*H(0.0, 2.7), 1.5 * k, 1.1 * k).draw(draw, fill=JK_NOSE)
    Ell(*H(-0.5, 2.3), 0.45 * k, 0.3 * k).draw(draw, fill=(150, 140, 160))
    if gape <= 0.3:
        stroke(draw, [H(-2.6, 3.6), H(-1.2, 4.4), H(0.0, 4.0), H(1.2, 4.4), H(2.8, 3.4)], 0.55 * k, JK_INK)
        rx, ry = H(1.3, 4.3)
        fang(draw, rx, ry, 0.0, 1.4 * k, 0.5 * k)
    for sd in (-1, 1):
        _jk_eye(draw, *H(sd * 2.7, -1.0), sd, k * 0.9, shut)


def _jackal_front(draw, g, cx, base):
    step = g.step
    crouch = g.k(0.0, 0.0, 0.0, ready=2.6, strike=-1.0, walk=(-1.0 if g.passing else 0.0))
    by = base + crouch
    lean = g.k(0.0, walk=step * 0.8)
    wag = g.k(0.0, 0.5, 1.0)
    # the brush beyond, out to one side, wagging up at idle's peak
    _jk_tail(draw, (cx + 4.0, by - 12.6), (cx + 11.0 + wag * 0.8, by - 13.6 - wag * 2.0), (cx + 13.4 + step * 0.8 + wag * 2.0, base - 3.0 - wag * 8.0),
             far=True, z=0.8)
    # the hind legs beyond, close under it
    for s in (-1, 1):
        lift = 1.2 if (g.walking and step * s < 0) else 0.0
        fx, fy = cx + s * 3.0, base - 3.8 - lift
        mass(draw, [Limb([(cx + s * 3.2, by - 11.0), (fx, fy)], [1.9, 1.6]), Poly(oval(fx, fy + 0.3, 1.8, 1.2))], JK_FAR, sh=None, hi=None, lw=0.9,
             line_col=JK_INK)
    chest = [Poly(oval(cx + lean, by - 15.4, 7.6, 6.8 + g.breath * 0.4))]
    hack = g.k(0.0, ready=1.0, strike=0.6)
    if hack > 0.05:
        chest += [Poly(lock(cx + lean + s * 6.0, by - 20.0, s * 1.6, -2.4 * hack, 1.5, 0.2)) for s in (-1, 1)]
    bib = Poly(oval(cx + lean, by - 13.0, 5.4, 6.4))
    patches = [(bib, JK_CREAM, shade(JK_CREAM, 1.0))]
    for s in (-1, 1):
        # the saddle's black shows only over each shoulder, frosted along its edge
        patches.append((Poly([(cx + s * 14.0, by - 26.0), (cx + s * 14.0, by - 14.0), (cx + s * 7.2, by - 16.2), (cx + s * 5.4, by - 26.0)]), JK_SILVER,
                        shade(JK_SILVER, 1.2)))
        patches.append((Poly([(cx + s * 14.0, by - 26.0), (cx + s * 14.0, by - 15.6), (cx + s * 8.0, by - 17.6), (cx + s * 6.4, by - 26.0)]), JK_BACK,
                        JK_BACK_DK))
    _jk_mass(draw, chest, sh=(1.6, 1.4), patches=patches)
    for s in (-1, 1):
        fwd = step * s
        lift = 1.6 if (g.walking and fwd > 0) else 0.0
        spread = g.k(0.0, ready=1.8, strike=-0.4)
        fx, fy = cx + s * (5.2 + spread), base - 1.8 - lift
        if g.strike:
            pts = [(cx + s * 5.0, by - 12.4), (cx + s * 8.6, by - 14.4), (cx + s * 10.4, by - 11.0)]
            fx, fy = pts[-1]
        else:
            pts = [(cx + s * 5.0, by - 12.4), (cx + s * (5.6 + spread * 0.5), by - 6.6 - lift * 0.5), (fx, fy)]
        mass(draw, [Limb(pts, [2.6, 2.0, 1.7]), Poly(oval(fx + s * 0.2, fy + 0.3, 2.4, 1.5))], JK_RUST, sh=(0.6, 0.4), tone=JK_RUST_DK, hi=None, lw=1.0,
             line_col=JK_INK, patches=[(Poly(oval(fx, fy + 0.2, 2.6, 1.4)), shade(JK_BACK, 0.4), JK_BACK_DK)])
    k = JK_K * g.k(1.0, strike=1.12)
    hx = cx + lean * 1.6
    hy = by - 21.0 + g.k(0.0, 0.0, 0.4, ready=3.8, strike=2.4) + (0.6 if g.walking and not g.passing else 0.0)
    _jk_collar(draw, [(hx - 5.0, hy + 5.6), (hx - 2.6, hy + 7.0), (hx, hy + 7.4), (hx + 2.6, hy + 7.0), (hx + 5.0, hy + 5.6)], 1.8, jewel=2)
    _jk_face(draw, g, hx, hy, k, gape=g.k(0.0, 0.0, 0.5, ready=0.5, strike=1.1, walk=0.3 if step > 0 else 0.0),
             ears=g.k(0.0, 0.0, 0.0, ready=-1.0, strike=-0.7), tongue=g.k(0.0, 0.0, 1.0), shut=g.k(0.0, 0.0, 0.6), cock=g.k(0.0, 0.0, -14.0),
             turned=g.k(0.0, 1.0, 0.0))
    if g.ready:
        for s in (-1, 1):
            rx, ry = hx + s * 1.6 * k, hy + 3.8 * k
            fang(draw, rx, ry, 0.0, 1.6 * k, 0.55 * k)
        dust(draw, cx + 9.0, base - 0.6, k=0.42, col=(240, 222, 168), rim=(186, 150, 90))
    if g.strike:
        snap(draw, hx, hy + 6.8 * k, 90.0, r=2.6, col=(255, 250, 236), rim=JK_RUST_DK)


def _jackal_back(draw, g, cx, base):
    step = g.step
    crouch = g.k(0.0, 0.0, 0.0, ready=2.4, strike=-1.0, walk=(-1.0 if g.passing else 0.0))
    by = base + crouch
    lean = g.k(0.0, walk=step * 0.6)
    hy = by - 25.0 + g.k(0.0, 0.0, 0.4, ready=3.4, strike=1.8)
    ears = g.k(0.0, 0.0, 0.0, ready=-1.0, strike=-0.8)
    turned = g.k(0.0, 1.0, 0.0)
    cock = g.k(0.0, 0.0, 14.0)
    # beyond: the head, the backs of its great ears, the nape's black and the collar's ring
    ca, sa = math.cos(math.radians(cock)), math.sin(math.radians(cock))

    def H(u, v):
        return (cx + lean + (u * ca - v * sa) * JK_K, hy + (u * sa + v * ca) * JK_K)

    for s in (-1, 1):
        tw = turned if s < 0 else 0.0
        ear = Poly([H(u, v) for (u, v) in lock(s * 3.4, -3.0, s * (2.4 - ears * 4.6 + tw * 1.6), -10.0 - ears * 5.0 + tw * 1.0, 2.9, 0.25)])
        _jk_mass(draw, ear, far=True, sh=(0.6, 0.6), lw=1.1)
        if tw > 0.5:
            Poly([H(u, v) for (u, v) in lock(s * 3.6, -3.6, s * (2.2 + tw * 1.4), -7.4 + tw * 0.8, 1.3, 0.2)]).draw(draw, fill=JK_EAR_IN)
    head = Poly([H(u, v) for (u, v) in oval(0.0, -0.4, 5.2, 4.4)])
    nape = Poly([H(u, v) for (u, v) in [(-2.6, -6.0), (2.6, -6.0), (3.4, 0.4), (5.8, 6.0), (-5.8, 6.0), (-3.4, 0.4)]])
    _jk_mass(draw, [head] + [Poly([H(u, v) for (u, v) in lock(s * 4.4, 1.6, s * 2.6, 1.4, 1.3, 0.2)]) for s in (-1, 1)], far=True, sh=(1.0, 1.0),
             patches=[(nape, JK_BACK, JK_BACK_DK)])
    if g.strike:
        snap(draw, cx + lean, hy - 7.0, -90.0, r=2.4, col=(255, 250, 236), rim=JK_RUST_DK)
    _jk_collar(draw, [(cx + lean - 5.2, hy + 4.4), (cx + lean - 2.6, hy + 5.4), (cx + lean, hy + 5.6), (cx + lean + 2.6, hy + 5.4),
                      (cx + lean + 5.2, hy + 4.4)], 1.6)
    for s in (-1, 1):
        lift = 1.3 if (g.walking and step * s > 0) else 0.0
        fx, fy = cx + s * 3.0, base - 3.8 - lift
        mass(draw, [Limb([(cx + s * 3.2, by - 11.0), (fx, fy)], [1.9, 1.6]), Poly(oval(fx, fy + 0.3, 1.8, 1.2))], JK_FAR, sh=None, hi=None, lw=0.9,
             line_col=JK_INK)
    # the back: the saddle broad down it from the nape to the root of the tail, frosted along its edges
    hack = g.k(0.0, ready=1.0, strike=0.6)
    back = [Poly(oval(cx + lean, by - 16.6, 7.4, 6.4)), Poly(oval(cx - 4.4, by - 11.6, 4.4, 5.2)), Poly(oval(cx + 4.4, by - 11.6, 4.4, 5.2))]
    if hack > 0.05:
        back += [Poly(lock(cx + lean + u, by - 22.0, u * 0.3, -2.6 * hack, 1.5, 0.2)) for u in (-3.6, 0.0, 3.6)]
    saddle = Poly([(cx + lean - 3.6, by - 26.0), (cx + lean + 3.6, by - 26.0), (cx + 4.2, by - 16.0), (cx + 2.6, by - 9.4), (cx - 2.6, by - 9.4),
                   (cx - 4.2, by - 16.0)])
    frost = Poly([(cx + lean - 5.4, by - 26.0), (cx + lean + 5.4, by - 26.0), (cx + 6.2, by - 16.0), (cx + 4.0, by - 8.0), (cx - 4.0, by - 8.0),
                  (cx - 6.2, by - 16.0)])
    _jk_mass(draw, back, sh=(1.4, 1.4), patches=[(frost, JK_SILVER, shade(JK_SILVER, 1.2)), (saddle, JK_BACK, JK_BACK_DK)])
    # the brush, off to one side and swinging (a tail out of the middle of a rump reads as something else)
    wag = g.k(0.0, 0.6, 1.0)
    side = 1.0 if g.k(0.0, 0.0, 1.0) < 0.5 else -1.0
    tx = cx + side * (9.0 + step * 0.6 + wag * 1.4)
    _jk_tail(draw, (cx + side * 2.6, by - 12.6), (cx + side * 7.4, by - 13.0 - wag * 2.0), (tx, base - 3.6 - wag * 7.0 - (5.0 if g.ready else 0.0)))
    for s in (-1, 1):
        lift = 1.5 if (g.walking and step * s < 0) else 0.0
        spread = g.k(0.0, ready=1.4, strike=0.8)
        fx, fy = cx + s * (5.6 + spread), base - 1.8 - lift
        mass(draw, [Limb([(cx + s * 4.8, by - 10.5), (cx + s * (6.2 + spread * 0.5), by - 5.6 - lift * 0.5), (fx, fy)], [3.2, 2.0, 1.7]),
                    Poly(oval(fx, fy + 0.3, 2.3, 1.5))], JK_RUST, sh=(0.6, 0.4), tone=JK_RUST_DK, hi=None, lw=1.0, line_col=JK_INK,
             patches=[(Poly(oval(fx, fy + 0.2, 2.6, 1.4)), shade(JK_BACK, 0.4), JK_BACK_DK)])
    if g.ready:
        dust(draw, cx - 9.0, base - 0.6, k=0.42, col=(240, 222, 168), rim=(186, 150, 90))


def draw_mob_jackal(draw, ox, oy, direction, frame):
    d, back, base, cx, _ = _setup(ox, oy, direction, frame, bob=STILL)
    g = Gait(frame)
    if d:
        _jackal_side(draw, g, cx, base, d)
    elif back:
        _jackal_back(draw, g, cx, base)
    else:
        _jackal_front(draw, g, cx, base)


# ===================================================================
# MARBLE COLOSSUS (120) -- the Acropolis's mob: a temple statue walking, white marble cracked and
# chipped with the gods' gold ichor glowing in its cracks, a crested helmet carved in one with its
# head, blank eyes of gold light
# ===================================================================

# A humanoid, so it is kept from reading as a player by its build: the roster is two heads tall with the
# head the biggest thing on it, and this is over four with the head the smallest, the trunk a slab as
# wide as the tile, fists like boulders at its knees. One stone from crest to foot would be one white
# shape, and on the temple's paving not even that: its shadow side is a strong blue-grey (the engine
# closes up the pale end, so it is darker here than it looks in the game), lined in a deep slate; its
# belt, wrists and greaves are bronze, its crest a great plume of verdigris, the slot of its helmet dark
# with the eyes alight in it. A chibi of a living statue (2026-12-10, `mob_kit`): **the gods' ichor
# glows gold in its cracks** (a crack across its chest from the broken shoulder, one down its back), the
# same gold as its eyes, which burn with a halo; **an olive sprig grows out of its broken shoulder**, its
# grove's. It stamps, sinking onto each stride; for idle it turns its head, then **flexes both arms like a
# statue of a hero showing off**, the ichor flaring; it heaves its right fist up over its head, the
# other braced before it, and hammers it down onto the ground before it, dust and chips flying.
MARBLE = (234, 236, 248)
MARBLE_LT = (255, 255, 255)
MARBLE_SH = (136, 146, 196)      # the shadow side: a strong blue-grey
MARBLE_FAR = (198, 204, 226)     # the far arm and leg
MARBLE_INK = (56, 60, 104)       # its line, a deep slate: on pale paving the white needs it
MARBLE_LINE = (110, 118, 166)    # carved lines
ICHOR = (255, 196, 48)           # the gold in its cracks and its eyes
ICHOR_HOT = (255, 248, 200)
ICHOR_DK = (168, 96, 28)
BRONZE = (206, 136, 58)
BRONZE_LT = (250, 200, 104)
BRONZE_DK = (140, 80, 40)
BRONZE_INK = (90, 46, 34)
VERDIGRIS = (62, 178, 156)
VERD_DK = (34, 122, 116)
VERD_LT = (150, 230, 204)
VERD_INK = (20, 72, 78)
HELM_DARK = (36, 36, 62)
OLIVE = (98, 146, 64)
OLIVE_DK = (60, 102, 52)
OLIVE_FRUIT = (72, 52, 96)
COL_DUST = (232, 230, 226)
COL_DUST_RIM = (150, 156, 186)
COL_HEAD = 1.0       # the head stays small: a statue's proportions no player has


def _marble(draw, shapes, far=False, patches=(), sh=(1.8, 1.6), lw=1.3, gloss=None):
    """A mass of marble: white, its shadow band the strong blue-grey, a rim of pure white, lined in slate."""
    mass(draw, shapes, MARBLE_FAR if far else MARBLE, patches=patches, sh=sh, tone=MARBLE_SH if not far else shade(MARBLE_SH, 0.6),
         hi=None if far else (1.0, 1.0), hi_tone=MARBLE_LT, line_col=MARBLE_INK, lw=lw, gloss=gloss)


def _bronze(draw, shapes, far=False, sh=(0.0, 1.2), lw=1.0):
    mass(draw, shapes, BRONZE_DK if far else BRONZE, sh=sh, tone=BRONZE_DK if not far else shade(BRONZE_DK, 0.6), hi=None if far else (0.8, 0.8),
         hi_tone=BRONZE_LT, line_col=BRONZE_INK, lw=lw)


def _ichor(draw, pts, w=1.1, flare=1.0):
    """A crack with the gods' gold glowing in it: a dark lip, the gold, a hot thread; a tight halo when it flares."""
    if flare > 1.15:
        (mx, my) = pts[len(pts) // 2]
        glow(draw, mx, my, 3.4 * flare, ICHOR, 0.45)
    stroke(draw, pts, w + 1.0, ICHOR_DK)
    stroke(draw, pts, w, ICHOR)
    stroke(draw, pts, w * 0.42, ICHOR_HOT)


def _col_eye(draw, x, y, flare=1.0, k=1.0):
    """An eye of gold light in the helmet's dark slot: a halo, a bar of gold, a hot core (no pupil: a statue's)."""
    glow(draw, x, y, 3.0 * k * flare, ICHOR, 0.85)
    Ell(x, y, 1.9 * k, 1.15 * k).draw(draw, fill=ICHOR)
    Ell(x, y - 0.1 * k, 1.0 * k, 0.55 * k).draw(draw, fill=ICHOR_HOT)


def _col_fist(draw, x, y, s=1, k=1.0, far=False, d=0, down=False):
    """A fist like a boulder: a squared ball of marble, its knuckles carved across it (toward the camera head-on,
    along its front in profile), a bronze cuff over the wrist."""
    shape = Poly(spline([(x - 5.2 * k, y - 1.6 * k), (x - 3.6 * k, y - 4.6 * k), (x + 3.6 * k, y - 4.6 * k), (x + 5.2 * k, y - 1.6 * k),
                         (x + 4.8 * k, y + 3.4 * k), (x, y + 4.8 * k), (x - 4.8 * k, y + 3.4 * k)], n=3))
    _marble(draw, shape, far=far, sh=(2.8, 2.2), lw=1.2)
    if far:
        return
    if d:
        for i in (-1, 0, 1):
            stroke(draw, [(x + d * 2.6 * k, y + i * 1.9 * k - 0.6 * k), (x + d * 4.4 * k, y + i * 1.9 * k - 0.6 * k)], 0.7 * k, MARBLE_LINE)
    else:
        for i in (-1, 0, 1):
            stroke(draw, [(x + i * 2.2 * k, y + (0.6 if down else 1.0) * k), (x + i * 2.2 * k, y + (2.8 if down else 3.4) * k)], 0.7 * k, MARBLE_LINE)


def _col_arm(draw, pts, far=False):
    """An arm of marble from the shoulder through `pts` to the wrist, a bronze cuff round the wrist."""
    _marble(draw, Limb(pts, [5.2] + [5.0] * (len(pts) - 2) + [4.6], cap=False), far=far, sh=(3.4, 1.0), lw=1.2)
    (ax, ay), (bx, by) = pts[-2], pts[-1]
    ln = math.hypot(bx - ax, by - ay) or 1.0
    a = (bx - (bx - ax) / ln * 3.0, by - (by - ay) / ln * 3.0)
    _bronze(draw, Limb([a, (bx, by)], [4.9, 4.7], cap=False), far=far, sh=(0.8, 0.8))


def _col_crest(draw, pts, locks, far=False):
    """The helmet's crest of horsehair, verdigris: a mass through `pts` with locks along its top edge."""
    shapes = [Poly(pts)] + [Poly(lk) for lk in locks]
    mass(draw, shapes, VERD_DK if far else VERDIGRIS, sh=(1.2, 1.0), tone=VERD_DK if not far else shade(VERD_DK, 0.6), hi=None if far else (0.9, 0.9),
         hi_tone=VERD_LT, line_col=VERD_INK, lw=1.1)


def _col_sprig(draw, x, y, s, sway=0.0):
    """The olive sprig growing out of the broken shoulder: a twig, four leaves, two olives."""
    tip = (x + s * (3.4 + sway), y - 6.6)
    stroke(draw, [(x, y), (x + s * (1.6 + sway * 0.5), y - 3.4), tip], 0.8, OLIVE_DK)
    for (t, side, ln) in ((0.35, 1, 3.6), (0.55, -1, 3.8), (0.8, 1, 3.4), (1.0, 0, 3.2)):
        px = x + (tip[0] - x) * t
        py = y + (tip[1] - y) * t
        a = math.radians(-90.0 + s * side * 52.0 + s * 14.0)
        mass(draw, Poly(lock(px, py, math.cos(a) * ln, math.sin(a) * ln, 0.95, 0.2)), OLIVE, sh=None, hi=None, line_col=OLIVE_DK, lw=0.6)
    for (u, v) in ((0.4, 0.6), (-0.6, 1.2)):
        px, py = x + (tip[0] - x) * 0.5 + s * u * 2.0, y + (tip[1] - y) * 0.5 + v
        Ell(px, py, 0.95, 1.05).draw(draw, fill=OLIVE_FRUIT)
        Ell(px - 0.3, py - 0.35, 0.3, 0.3).draw(draw, fill=(200, 180, 220))


def _col_pauldron(draw, x, y, s, broken=False, far=False, sprig=0.0, k=1.0):
    """A shoulder of stone, round and heavy; the broken one has a piece knocked out of its top, the break's faces in
    shadow, and the olive sprig growing out of it."""
    def P(pts):
        return [(x + s * u * k, y + v * k) for (u, v) in pts]

    _marble(draw, Poly(spline(P([(-6.6, 3.0), (-6.2, -2.6), (-2.4, -5.4), (3.0, -5.0), (6.8, -1.0), (6.8, 4.4), (1.0, 6.2), (-4.6, 5.6)]), n=3)),
            far=far, sh=(3.0, 2.6), lw=1.2)
    if broken and not far:
        mass(draw, Poly(P([(-1.6, -5.6), (-0.2, -2.0), (2.2, -2.8), (2.6, -0.2), (6.4, 0.6), (6.9, -1.4), (3.0, -5.4)])), MARBLE_SH, sh=None, hi=None,
             line_col=MARBLE_INK, lw=0.8)
        stroke(draw, P([(0.4, -1.6), (2.2, -2.0)]), 0.6, MARBLE_INK)
        (sx, sy), = P([(1.4, -2.4)])
        _col_sprig(draw, sx, sy, s, sprig)


def _col_helm_front(draw, hx, hy, back, flare=1.0, k=1.0, locks_up=0.0):
    """The helmet, which is the head, head-on or from behind: a dome with cheek pieces to the chin and a T of a slot
    with the eyes alight in it; the crest standing over it edge on, its locks along its top."""
    def H(u, v):
        return (hx + u * k, hy + v * k)

    crest = [H(-2.6, -4.6), H(-4.2, -7.6), H(-4.4, -9.8), H(-2.0, -10.8), H(2.0, -10.8), H(4.4, -9.8), H(4.2, -7.6), H(2.6, -4.6)]
    locks = [lock(*H(u, v), du * k, dv * k - locks_up, 1.3 * k, 0.2) for (u, v, du, dv) in ((-3.6, -9.2, -2.0, -1.2), (-1.4, -10.2, -0.6, -2.0), (1.4, -10.2, 0.6, -2.0),
                                                                                      (3.6, -9.2, 2.0, -1.2))]
    if back:
        dome = [Poly([H(u, v) for (u, v) in [(-7.0, 6.4), (-6.6, 0.8)] + arc_pts(0.0, -0.4, 6.6, 6.4, 180, 360, 12)[1:-1] + [(6.6, 0.8), (7.0, 6.4)]])]
        _marble(draw, dome, sh=(1.2, 1.2), lw=1.2)
        stroke(draw, [H(-6.0, 3.0), H(0.0, 4.2), H(6.0, 3.0)], 0.8, MARBLE_LINE)
        _col_crest(draw, crest + [H(2.8, 4.4), H(0.0, 6.4), H(-2.8, 4.4)], locks)
        return
    _col_crest(draw, crest, locks)
    dome = Poly([H(u, v) for (u, v) in [(-5.4, 6.8), (-6.6, 0.6)] + arc_pts(0.0, -0.4, 6.6, 6.4, 180, 360, 12)[1:-1] + [(6.6, 0.6), (5.4, 6.8)]])
    _marble(draw, dome, sh=(1.3, 1.2), lw=1.2)
    # the crest's foot runs down the front of the dome to the brow
    mass(draw, Poly([H(-2.2, -5.4), H(2.2, -5.4), H(1.4, -2.6), H(-1.4, -2.6)]), VERDIGRIS, sh=None, hi=None, line_col=VERD_INK, lw=0.8)
    # the slot: an eye either side of the nose guard, the gap between the cheek pieces under it
    for s in (-1, 1):
        Poly([H(s * 5.4, -2.0), H(s * 1.1, -1.0), H(s * 1.1, 1.8), H(s * 5.0, 1.4)]).draw(draw, fill=HELM_DARK)
    Poly([H(-1.3, 2.6), H(1.3, 2.6), H(1.8, 6.9), H(-1.8, 6.9)]).draw(draw, fill=HELM_DARK)
    for s in (-1, 1):
        _col_eye(draw, *H(s * 3.1, 0.2), flare=flare, k=k)


def _col_helm_side(draw, hx, hy, d, flare=1.0, k=1.0, tilt=0.0, locks_up=0.0):
    """The helmet in profile, facing `d`: the crest an arc from over the brow to behind the nape, its locks along its
    top, the dome, the cheek piece forward to the chin, the slot with its eye of gold."""
    at = frame_at(hx, hy, d * tilt, d, k)
    outer = arc_pts(-0.8, -0.2, 10.2, 10.6, 306, 168, 18)
    inner = arc_pts(-0.8, -0.6, 5.8, 5.6, 168, 306, 10)
    crest = at(outer + [(-11.0, 5.6), (-7.0, 5.0)] + inner)
    locks = []
    for a in (290, 262, 234, 206, 186):
        r = math.radians(a)
        px, py = -0.8 + 9.8 * math.cos(r), -0.2 + 10.0 * math.sin(r)
        locks.append(at(lock(px, py, math.cos(r) * (2.2 + locks_up), math.sin(r) * (2.2 + locks_up) - 0.4, 1.3, 0.2)))
    _col_crest(draw, crest, locks)
    helm = Poly(at([(6.4, 1.2), (5.4, 6.6), (-1.0, 6.8), (-5.0, 5.2), (-7.6, 6.2), (-6.8, 0.6)] + arc_pts(0.0, -0.4, 6.6, 6.4, 190, 350, 12)))
    _marble(draw, helm, sh=(1.2, 1.2), lw=1.2)
    stroke(draw, at([(-5.0, 1.2), (-2.4, 3.0), (-3.4, 6.4)]), 0.7, MARBLE_LINE)
    Poly(at([(1.0, -2.0), (6.5, -1.6), (6.5, 1.4), (4.2, 1.6), (3.8, 6.4), (2.2, 6.4), (2.0, 1.6), (1.0, 1.4)])).draw(draw, fill=HELM_DARK)
    (ex, ey), = at([(4.0, -0.2)])
    _col_eye(draw, ex, ey, flare=flare, k=k)


def _col_skirt(draw, x0, x1, top, bottom, tabs, far=False, flap=0.0):
    """The carved kilt of straps (pteruges): a row of long tabs under the belt, in the trunk's shadow, swinging by `flap`."""
    step = (x1 - x0) / float(tabs)
    shapes = [Poly([(x0 + 0.8, top), (x1 - 0.8, top), (x1, top + 3.0), (x0, top + 3.0)])]
    for i in range(tabs):
        a, b = x0 + i * step + 0.3, x0 + (i + 1) * step - 0.3
        sw = flap * (i - (tabs - 1) / 2.0) * 0.25
        tab = Poly([(a, top + 1.0), (b, top + 1.0), (b + sw * 0.5, bottom - 0.6), (b - 0.6 + sw, bottom), (a + 0.6 + sw, bottom), (a + sw * 0.5, bottom - 0.6)])
        mass(draw, tab, shade(MARBLE, 0.6) if not far else MARBLE_FAR, sh=(1.6, 0.0), tone=MARBLE_SH, hi=None, line_col=MARBLE_INK, lw=1.0)
    mass(draw, shapes[:1], shade(MARBLE, 0.7) if not far else MARBLE_FAR, sh=(1.4, 0.0), tone=MARBLE_SH, hi=None, line_col=MARBLE_INK, lw=1.1)


def _col_leg(draw, hip, ankle, foot, d=0, far=False):
    """A leg like a column, a carved knee, a squared foot like a plinth's with a sandal's bronze strap over it."""
    (hx, hy), (ax, ay) = hip, ankle
    _marble(draw, Limb([hip, ankle], [5.6, 4.8], cap=False), far=far, sh=(3.6, 0.0), lw=1.2)
    if not far:
        ky = hy + (ay - hy) * 0.5
        kx = hx + (ax - hx) * 0.5
        stroke(draw, [(kx - 2.6, ky - 0.4), (kx, ky + 0.8), (kx + 2.6, ky - 0.4)], 0.8, MARBLE_LINE)
    fx, fy = foot
    if d:
        shape = Poly([(fx - d * 4.8, fy), (fx - d * 4.8, fy - 4.8), (fx + d * 3.0, fy - 5.2), (fx + d * 7.2, fy - 2.8), (fx + d * 7.4, fy)])
    else:
        shape = Poly(spline([(fx - 5.8, fy), (fx - 5.6, fy - 4.4), (fx, fy - 5.6), (fx + 5.6, fy - 4.4), (fx + 5.8, fy)], n=3))
    _marble(draw, shape, far=far, sh=(1.2, 1.0), lw=1.1)
    _bronze(draw, Limb([(ax - 4.6, fy - 4.4), (ax + 4.6, fy - 4.4)] if not d else [(ax - d * 3.6, fy - 4.6), (ax + d * 3.4, fy - 4.6)], [1.0, 1.0], cap=False),
            far=far, sh=None, lw=0.7)


def _colossus_front(draw, g, cx, base, back):
    """Head-on and from behind: a slab of a trunk as wide as the tile on two columns of legs, the small helmeted head
    between shoulders each as big as it is, the arms hanging to boulders of fists at its knees."""
    step = g.step
    m = -1.0 if back else 1.0           # its left: the camera's right head-on, its left from behind
    hit = -m                             # its right arm strikes
    sway = g.k(0.0, walk=-step * 1.0, strike=hit * 1.2)
    sink = g.k(0.0, 0.0, -0.6, ready=-0.8, strike=2.6, walk=(-1.0 if g.passing else 0.8))
    bx = cx + sway
    by = base + sink
    breath = g.breath + g.k(0.0, 0.4, 1.2, ready=0.6)
    flare = g.k(1.0, 1.15, 1.7, ready=1.6, strike=1.4)
    flex = g.k(0.0, 0.25, 1.0)
    hy = by - 45.4 + g.k(0.0, 0.0, 0.0, ready=0.0, strike=2.0)
    hxo = g.k(0.0, m * 0.8, 0.0, strike=hit * 0.8)
    for s in (-1, 1):
        lift = 2.0 if (g.walking and step * s > 0) else 0.0
        lx = cx + s * 7.8
        _col_leg(draw, (lx + sway * 0.5 - s * 1.2, by - 17.0), (lx, base - 4.4 - lift), (lx, base - lift), far=back)
    _col_skirt(draw, bx - 12.2, bx + 12.2, by - 28.6, by - 15.6, 4, flap=g.k(0.0, walk=step * 2.0, strike=hit * 2.0))
    if back:
        _col_helm_front(draw, bx + hxo, hy, True, flare, COL_HEAD, locks_up=g.k(0.0, 0.0, 0.3, ready=0.2))
    trunk = Poly(spline([(-18.0, -41.4 - breath * 0.4), (-9.0, -44.4 - breath * 0.5), (9.0, -44.4 - breath * 0.5), (18.0, -41.4 - breath * 0.4),
                         (17.6, -36.0), (11.2, -28.6), (0.0, -27.6), (-11.2, -28.6), (-17.6, -36.0)], n=4))
    trunk = Poly([(bx + u, by + v) for (u, v) in trunk.pts])
    carve = []
    if back:
        # the shoulder blades and the groove of the spine, in shadow
        for t in (-1, 1):
            carve.append((Poly(_bez((bx + t * 2.2, by - 36.4), (bx + t * 8.0, by - 32.0), (bx + t * 13.6, by - 37.0), 6) +
                               _bez((bx + t * 12.6, by - 35.0), (bx + t * 8.0, by - 34.0), (bx + t * 3.0, by - 37.6), 6)), MARBLE_SH))
        carve.append((Poly([(bx - 1.0, by - 43.0), (bx + 1.0, by - 43.0), (bx + 0.8, by - 29.0), (bx - 0.8, by - 29.0)]), MARBLE_SH))
    else:
        # the pecs, each a mass with its shadow under it, and the shadow of the ribs at the flank
        for t in (-1, 1):
            carve.append((Poly(_bez((bx + t * 0.8, by - 35.4), (bx + t * 6.4, by - 29.4), (bx + t * 13.2, by - 36.4), 7) +
                               _bez((bx + t * 12.0, by - 35.0), (bx + t * 6.4, by - 32.6), (bx + t * 1.2, by - 37.2), 7)), MARBLE_SH))
        carve.append((Poly([(bx - 0.9, by - 43.6), (bx + 0.9, by - 43.6), (bx + 0.7, by - 36.0), (bx - 0.7, by - 36.0)]), MARBLE_SH))
    side = Poly(_bez((bx + 9.6, by - 46.0), (bx + 4.4, by - 37.0), (bx + 6.4, by - 27.0), 8) + [(bx + 20.0, by - 27.0), (bx + 20.0, by - 46.0)])
    _marble(draw, trunk, sh=(3.0, 2.6), patches=[(side, MARBLE_SH)] + carve)
    if back:
        _ichor(draw, [(bx + m * 13.0, by - 40.4), (bx + m * 8.4, by - 37.0), (bx + m * 9.6, by - 34.0), (bx + m * 4.4, by - 31.0), (bx + m * 5.4, by - 28.8)],
               1.1, flare)
        _ichor(draw, [(bx + m * 9.4, by - 34.6), (bx + m * 12.8, by - 32.4)], 0.8, 1.0)
    else:
        # the gold crack from the broken shoulder down across the chest to the other hip
        _ichor(draw, [(bx + m * 14.4, by - 41.6), (bx + m * 9.6, by - 38.6), (bx + m * 10.4, by - 35.6), (bx + m * 4.0, by - 33.0), (bx + m * 3.4, by - 30.4)],
               1.3, flare)
        _ichor(draw, [(bx + m * 10.2, by - 36.6), (bx + m * 14.0, by - 33.6)], 0.9, 1.0)
    belt = Poly([(bx - 12.8, by - 30.4), (bx + 12.8, by - 30.4), (bx + 12.4, by - 26.8), (bx - 12.4, by - 26.8)])
    _bronze(draw, belt)
    if not back:
        mass(draw, Ell(bx, by - 28.6, 2.6, 2.4), BRONZE_LT, sh=(0.6, 0.6), tone=BRONZE, hi=None, line_col=BRONZE_INK, lw=0.8)
        Ell(bx, by - 28.6, 1.0, 0.9).draw(draw, fill=ICHOR_HOT)

    def arm(s):
        """An arm by pose: hanging (swinging against the stride), flexed, heaved up, hammered down."""
        sh_ = (bx + s * 17.2, by - 38.2 - breath * 0.4)
        if g.ready and s == hit:
            pts = [sh_, (bx + s * 21.0, by - 44.6), (bx + s * 17.6, by - 50.4)]
            fist = (bx + s * 15.6, by - 52.4)
            return pts, fist, 0.98, True
        if g.ready:
            pts = [sh_, (bx + s * 19.4, by - 30.0), (bx + s * 13.6, by - 24.0)]
            return pts, (bx + s * 11.8, by - 21.6), 1.0, False
        if g.strike and s == hit:
            pts = [sh_, (bx + s * 16.0, by - 26.0), (bx + s * 9.6, base - 10.6)]
            return pts, (bx + s * 8.6, base - 6.2), 1.12, False
        if g.strike:
            pts = [sh_, (bx + s * 20.4, by - 29.0), (bx + s * 20.6, by - 20.6)]
            return pts, (bx + s * 20.6, by - 16.2), 1.0, False
        sw = -step * s * m
        drop = 1.0 if sw > 0 else (-1.4 if sw < 0 else 0.0)
        hang_el, hang_wr = (bx + s * 20.0, by - 29.4 + drop * 0.5), (bx + s * 19.6, by - 20.4 + drop)
        flex_el, flex_wr = (bx + s * 21.2, by - 35.6), (bx + s * 19.8, by - 42.6)
        el = (hang_el[0] + (flex_el[0] - hang_el[0]) * flex, hang_el[1] + (flex_el[1] - hang_el[1]) * flex)
        wr = (hang_wr[0] + (flex_wr[0] - hang_wr[0]) * flex, hang_wr[1] + (flex_wr[1] - hang_wr[1]) * flex)
        fist = (wr[0], wr[1] + 4.0 * (1.0 - flex) - 2.2 * flex)
        return [sh_, el, wr], fist, 1.0 - 0.06 * flex, False

    for s in (-1, 1):
        pts, fist, kf, over = arm(s)
        down = g.strike and s == hit
        if down:
            continue
        _col_arm(draw, pts, far=False)
        _col_fist(draw, fist[0], fist[1], s, kf, far=False, down=over or back)
    for s in (-1, 1):
        _col_pauldron(draw, bx + s * 16.4, by - 40.4 - breath * 0.4, s, broken=(s == m), sprig=g.k(0.0, walk=step * 0.6, idle_peak=0.6, strike=-0.8))
    if not back:
        _col_helm_front(draw, bx + hxo, hy, False, flare, COL_HEAD, locks_up=g.k(0.0, 0.0, 0.3, ready=0.2))
    if g.strike:
        pts, fist, kf, _ = arm(hit)
        _col_arm(draw, pts)
        dust(draw, fist[0], base - 1.4, k=0.8, col=COL_DUST, rim=COL_DUST_RIM, spread=1.2)
        _col_fist(draw, fist[0], fist[1], hit, kf, down=True)
        burst(draw, fist[0], base - 3.0, 4.6, ICHOR, points=7, rot=-90.0, rim=ICHOR_DK, fat=1.4)
        for (u, v, r) in ((-6.0, -8.6, 1.2), (5.4, -9.6, 1.0), (8.6, -5.2, 0.9)):
            mass(draw, Poly(oval(fist[0] + u, base + v, r * 1.3, r, 30.0)), MARBLE, sh=None, hi=None, line_col=MARBLE_INK, lw=0.7)


def _colossus_side(draw, g, cx, base, d):
    """In profile: a barrel of a chest standing out over a skirt of straps, the small head forward of the shoulders
    under the arc of its crest, the near arm hanging before the legs to a fist at the knee. It flexes its near arm
    with its fist up before its face; heaves it up behind its head; hammers it down onto the ground ahead."""
    step = g.step
    lean = g.k(7.0, 6.0, 1.0, ready=-8.0, strike=15.0, walk=8.0)
    sink = g.k(0.0, 0.0, -0.6, ready=-0.6, strike=2.2, walk=(-1.0 if g.passing else 0.8))
    tx = cx - d * g.k(1.0, ready=2.2, strike=-0.6)
    by = base + sink
    at = frame_at(tx, by - 17.0, d * lean, d)
    flare = g.k(1.0, 1.15, 1.7, ready=1.6, strike=1.4)
    flex = g.k(0.0, 0.25, 1.0)
    breath = g.breath + g.k(0.0, 0.4, 1.2, ready=0.6)
    leg_sw = -step * 3.6

    def leg(near):
        sw = leg_sw if near else -leg_sw
        if g.strike:
            sw = 3.4 if near else -3.6
        if g.ready:
            sw = -1.6 if near else 2.6
        lift = 1.8 if (g.walking and sw < 0) else 0.0
        (hx, hy), = at([(-1.4 if near else 1.6, 0.0)])
        ax = tx + d * (sw + (-0.6 if near else 1.6))
        _col_leg(draw, (hx, hy), (ax, base - 4.4 - lift), (ax, base - lift), d=d, far=not near)

    def arm(near):
        (sx, sy), = at([(1.6 if near else 3.6, -22.4 - breath * 0.4)])
        sw = (step if near else -step) * 3.0
        if g.ready and near:
            pts = [(sx, sy), (sx - d * 7.0, sy + 1.4), (sx - d * 9.4, sy - 5.6)]
            return pts, (sx - d * 9.6, sy - 8.4), 1.0, True
        if g.strike and near:
            pts = [(sx, sy), (sx + d * 7.6, sy + 7.0), (sx + d * 10.4, base - 11.0)]
            return pts, (sx + d * 10.8, base - 6.2), 1.1, False
        if g.ready or g.strike:
            pts = [(sx, sy), (sx - d * 2.0, sy + 8.6), (sx + d * 2.4, sy + 16.0)]
            return pts, (sx + d * 3.0, sy + 19.6), 0.96, False
        hang = [(sx + d * sw * 0.4, sy + 9.6), (sx + d * (sw + 1.0), sy + 18.6)]
        flexd = [(sx + d * 2.6, sy + 3.0), (sx + d * 1.6, sy - 6.0)]
        el = (hang[0][0] + (flexd[0][0] - hang[0][0]) * flex, hang[0][1] + (flexd[0][1] - hang[0][1]) * flex)
        wr = (hang[1][0] + (flexd[1][0] - hang[1][0]) * flex, hang[1][1] + (flexd[1][1] - hang[1][1]) * flex)
        return [(sx, sy), el, wr], (wr[0] + d * 0.2, wr[1] + 4.0 * (1.0 - flex) - 2.4 * flex), 1.0 - 0.06 * flex, False

    pts, fist, kf, _ = arm(False)
    _col_arm(draw, pts, far=True)
    _col_fist(draw, fist[0], fist[1], d, kf, far=True, d=d)
    leg(False)
    leg(True)
    (s0x, s0y), (s1x, _) = at([(-10.6, -11.8), (11.2, -11.8)])
    lo, hi = sorted((s0x, s1x))
    _col_skirt(draw, lo, hi, s0y - 0.6, by - 15.4, 4, flap=g.k(0.0, walk=step * 2.0, strike=d * 2.0))
    trunk = Poly(at(spline([(-10.4, -11.0), (-12.0, -18.0), (-9.8, -25.0), (-2.0, -28.0), (8.4, -27.4), (14.4, -22.4 - breath * 0.6), (14.0, -16.0),
                            (9.8, -11.0)], n=4)))
    pec = Poly(at(_bez((14.6, -19.0), (9.0, -14.4), (4.2, -18.6), 6) + _bez((5.4, -20.0), (9.6, -17.4), (14.6, -21.2), 6)))
    # its shadow side is the screen's right: its chest facing right, its back facing left
    if d > 0:
        side = Poly(at([(16.0, -30.0), (7.0, -30.0)] + _bez((7.0, -28.4), (3.4, -19.0), (6.0, -10.0), 8) + [(16.0, -10.0)]))
    else:
        side = Poly(at([(-16.0, -30.0), (-4.0, -30.0)] + _bez((-4.0, -28.4), (-8.4, -20.0), (-4.0, -10.0), 8) + [(-16.0, -10.0)]))
    _marble(draw, trunk, sh=(3.0, 2.6), patches=[(side, MARBLE_SH), (pec, MARBLE_SH)])
    if d > 0:
        _ichor(draw, at([(-2.0, -27.6), (1.0, -24.0), (-0.4, -20.6), (3.6, -17.6), (2.6, -14.0)]), 1.1, flare)
    else:
        _ichor(draw, at([(12.0, -24.4), (8.0, -22.0), (9.2, -19.0), (5.0, -16.0), (6.0, -13.0)]), 1.1, flare)
    belt = Poly(at([(-10.8, -14.0), (11.0, -14.0), (10.4, -10.6), (-10.2, -10.6)]))
    _bronze(draw, belt)
    (hx, hy), = at([(6.6, -28.6 + g.k(0.0, 0.0, 0.0, ready=0.6, strike=1.6))])
    tilt = g.k(0.0, 0.0, -3.0, ready=-6.0, strike=8.0, walk=step * 1.5) - lean * 0.5
    pts, fist, kf, over = arm(True)
    over = over or (flex > 0.5 and not g.walking)
    if over:
        # heaved up behind its head, or flexed beside it: drawn before it
        _col_arm(draw, pts)
        _col_fist(draw, fist[0], fist[1], d, kf, d=d)
    (px, py), = at([(-0.6, -22.4 - breath * 0.4)])
    _col_helm_side(draw, hx, hy, d, flare, COL_HEAD, tilt, locks_up=g.k(0.0, 0.0, 0.3, ready=0.2))
    sprig = g.k(0.0, walk=step * 0.6, idle_peak=0.6, strike=-0.8)
    if over:
        _col_pauldron(draw, px, py, -d, broken=d < 0, sprig=sprig, k=0.86)
        return
    if g.strike:
        dust(draw, fist[0] - d * 1.4, base - 1.4, k=0.66, col=COL_DUST, rim=COL_DUST_RIM)
    _col_arm(draw, pts)
    # its left shoulder is the broken one: the near one walking left; over the arm's root
    _col_pauldron(draw, px, py, -d, broken=d < 0, sprig=sprig, k=0.86)
    _col_fist(draw, fist[0], fist[1], d, kf, d=d)
    if g.strike:
        burst(draw, fist[0] + d * 1.0, base - 3.0, 4.2, ICHOR, points=7, rot=-90.0, rim=ICHOR_DK, fat=1.4)
        for (u, v, r) in ((-6.0, -8.0, 1.1), (6.0, -9.0, 1.0)):
            mass(draw, Poly(oval(fist[0] + d * u, base + v, r * 1.3, r, 30.0)), MARBLE, sh=None, hi=None, line_col=MARBLE_INK, lw=0.7)


def draw_mob_colossus(draw, ox, oy, direction, frame):
    d, back, base, cx, _ = _setup(ox, oy, direction, frame, bob=STILL)
    g = Gait(frame)
    if d:
        _colossus_side(draw, g, cx, base, d)
    else:
        _colossus_front(draw, g, cx, base, back)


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
