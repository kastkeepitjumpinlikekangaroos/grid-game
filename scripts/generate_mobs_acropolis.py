#!/usr/bin/env python3
"""The mobs of the Acropolis's sub-areas (design/mmo.md, *Mobs*): one for each of its lands besides the
zone's first, the Marble Colossus, which is in generate_mobs_south.py.

A mob is a character nobody plays (common/model/roster/Mobs.scala): it has a sheet as every
character has, four facings by eight poses, drawn with the same kit and held to the same rules
(scripts/SPRITES.md), and is read at a glance as a creature of its ground and not as a player.

Four here, the Marble Colossus's neighbours, each made to hold on the Acropolis's ground: bright
meadow green, the brown earth of its hills and terraces, the pale paving of its ruins. The two of
metal share the Colossus's bronze and verdigris, so the five are one country's. Each lays its poses
out itself (`mob_kit`, SPRITES.md, *A mob's own poses*), its head a size up:

- the Giant Bee, of the flower meadows, quick and light: a fat bee the size of a dog in the air
  over its shadow, a big round head with two great dark eyes cut flat by a scowl, a cream ruff, a
  tail banded gold and dark brown ending in a glossy sting, pollen packed on its hind legs, two pale
  wings drawn as the blur of their beat, up in one stride frame and down in the other. It rubs its
  feelers and waggles, curls its tail under itself to aim, and jabs the sting forward;
- the Satyr, of the vine terraces, quick and light: hunched and springy on shaggy goat legs bent
  back at the hock over cloven hooves, a bare ruddy trunk, a big head between two great curled
  ram's horns of pale bone, a goat's yellow eyes under brows drawn down in mischief, a grin of
  square teeth with one gone, a pointed beard, a vine wreath with grapes, panpipes at its hip. It
  prances, plays its pipes at idle, lowers its horns with a hoof scraping, and leaps into a butt;
- the Stymphalian Bird, of the fallen temples, quick and light: a crane of bronze, long dark legs
  and an S of a neck, a big helmed head with a blade of a beak and a red eye burning under a bronze
  brow, a crest of blade feathers, wings like fans of knives half open, one of Heracles's arrows
  still in its breast; flat hard tones, a pale edge on every blade and verdigris in the shadows.
  It stalks high-stepping, screeches, flings its wings open with every knife bristling, and whips
  the near one forward to throw one;
- the Bronze Bull, of the cypress hills, slow and heavy: a bull that was forged, as long and wide
  as its tile, plates of bronze with a seam gone green, a brass brow drawn down over eyes of fire,
  a gold ring through its nose, horns swept out and forward, a furnace grate glowing on its flank,
  a flame for its tail's tuft, smoke curling off its nose. It plods, snorts and bellows smoke,
  paws with fire welling in its jaws, and lunges with them wide on a gout of flame.

None has the roster's big eye (`ms_eye`): two dark compound eyes with no white in them, a yellow
eye with a bar for a pupil, a red eye burning in a socket, a slot of fire.

    python3 scripts/generate_mobs_acropolis.py      # -> sprites/mob_*.png for these (run from the repo's root)
    python3 scripts/generate_mobs.py            # every mob
"""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from sprite_base import (
    Ell, Limb, Poly, arc_pts, bez as _bez, burst, clipped, creature_setup as _setup, flame,
    generate_character, glow, lit, rot_pts as _rot, shade, stroke, xform,
)
from mob_kit import Gait, brow, dust, frame_at, lock, mass, oval, snap, spline

STILL = (0, 0, 0, 0)     # no bob of the setup's own: a mob that lays its poses out moves itself


# ===================================================================
# GIANT BEE -- the flower meadows' mob: a fat bee the size of a dog in the air, a big round head
# with two great dark eyes under a scowl, a fuzzy chest, a tail in bands of gold and dark brown, a
# sting, wings a pale blur
# ===================================================================

# Quick and light, five to a camp, and a flier as the Scrap Drone is one: it hangs ten units over
# where its shadow falls and never strides. What moves is the wings, level at a stand, up in one
# stride frame and down in the other, the body sinking under the upstroke and lifted by the
# downstroke, its tail wagging with them. Gold is a hue the meadow's green has none of, and the
# dark brown bands are darker than anything in the grass, so the stripes carry it at any size;
# the wings are the palest thing on the meadow. A wing is not drawn feather by feather as a
# bird's is: it is a lobe with a fainter one either side of it, where it was and where it will be.
# A chibi of a bee (2026-12-10, `mob_kit`): its head a size up (`BEE_K`) and round, two great
# compound eyes (dark, a sheen and a glint, no white: not the roster's) cut flat across their tops by
# a scowl, little mandibles, feelers that curl, a cream ruff, **pollen packed on its hind legs** in two
# orange balls (its meadow's); the tail ends in a glossy black sting. For idle it rubs its feelers,
# then waggles its tail up; it curls its tail under itself to aim the sting, and jabs it forward.
BEE = (255, 196, 40)
BEE_LT = (255, 236, 150)
BEE_DK = (84, 48, 40)
BEE_INK = (62, 34, 32)
BEE_LEG = (56, 36, 40)
BEE_EYE = (34, 22, 44)
BEE_SHEEN = (118, 92, 150)
BEE_WING = (236, 248, 255)
BEE_WING_FAR = (196, 224, 246)
BEE_WING_LINE = (84, 128, 184)
BEE_STING = (40, 30, 44)
BEE_POLLEN = (255, 150, 40)
BEE_POLLEN_DK = (214, 96, 30)
BEE_K = 1.12        # a size up: a bee is read by its stripes and its eyes


def _bee_lobe(x, y, s, ang, length, width):
    """A wing's outline from its root at (x, y), out to the side `s` and `ang` degrees below level
    (above, if negative): a point at the root, round at the tip."""
    pts = xform([(0.0, 0.0)] + arc_pts(length * 0.62, 0.0, length * 0.38, width, 236, 484, 18), 0.0, 0.0, ang)
    return Poly([(x + s * px, y + py) for (px, py) in pts])


def _bee_wing(draw, x, y, s, ang, length=15.6, width=5.8, far=False, blur=15.0):
    """One wing in the blur of its beat: the lobe where it is, and a fainter one either side."""
    for da in (-blur, blur):
        ghost = draw.sub()
        _bee_lobe(x, y, s, ang + da, length * 0.95, width * 0.86).draw(ghost, fill=(BEE_WING_FAR if far else BEE_WING) + (120,))
        draw.merge(ghost)
    wing = draw.sub()
    lobe = _bee_lobe(x, y, s, ang, length, width)
    mass(wing, lobe, BEE_WING_FAR if far else BEE_WING, sh=None, hi=None, line_col=BEE_WING_LINE, lw=0.9)
    if not far:
        tip = xform([(length * 0.78, 0.0)], 0.0, 0.0, ang)[0]
        stroke(wing, [(x + s * tip[0] * 0.2, y + tip[1] * 0.2), (x + s * tip[0], y + tip[1])], 0.7, BEE_WING_LINE)
        tip2 = xform([(length * 0.6, width * 0.45)], 0.0, 0.0, ang)[0]
        stroke(wing, [(x + s * tip[0] * 0.45, y + tip[1] * 0.45), (x + s * tip2[0], y + tip2[1])], 0.6, BEE_WING_LINE)
    draw.merge(wing)


def _bee_eye(draw, x, y, rx, ry, s, tilt=0.0, glare=1.0):
    """A great compound eye: a dark oval with a sheen along its upper edge and one glint, its top cut flat
    toward the middle of the face (`s` is its outer side) by a scowl."""
    eye = Poly(_rot(Ell(x, y, rx, ry).pts, x, y, tilt))
    mass(draw, eye, BEE_EYE, sh=None, hi=(0.8, 0.9), hi_tone=BEE_SHEEN, line_col=BEE_INK, lw=0.8)
    Ell(x - rx * 0.28 * s - rx * 0.1, y - ry * 0.3, rx * 0.34, ry * 0.26).draw(draw, fill=(255, 255, 255))
    Ell(x + rx * 0.3 * s, y + ry * 0.38, rx * 0.16, ry * 0.12).draw(draw, fill=(200, 190, 230))
    # the scowl: a wedge of the head's own gold over its inner top, lined
    cut = [(x + s * rx * 1.3, y - ry * 1.25 + glare * 0.1), (x - s * rx * 1.4, y - ry * 1.25), (x - s * rx * 1.4, y - ry * (0.3 + 0.2 * glare)),
           (x + s * rx * 1.1, y - ry * (1.0 - 0.1 * glare))]
    Poly(cut).draw(draw, fill=BEE)
    stroke(draw, [cut[3], cut[2]], 0.9, BEE_INK)
    brow(draw, x + s * rx * 1.15, y - ry * (1.05 - 0.1 * glare), x - s * rx * 1.25, y - ry * (0.45 + 0.15 * glare), 1.15, 0.45, BEE_INK)


def _bee_feeler(draw, root, bend, tip, curl=1.0, far=False):
    """A feeler: a thin dark stalk bent at its elbow, its tip curled into a knob."""
    col = shade(BEE_LEG, 0.6) if far else BEE_LEG
    mass(draw, [Limb([root, bend, tip], [0.9, 0.8, 0.75]), Ell(tip[0], tip[1], 1.4, 1.4)], col, sh=None, hi=None, line_col=BEE_INK, lw=0.5)


def _bee_leg(draw, pts, far=False, pollen=False):
    mass(draw, Limb(pts, [1.2, 1.0, 0.7]), shade(BEE_LEG, 0.6) if far else BEE_LEG, sh=None, hi=None, line_col=BEE_INK, lw=0.5)
    if pollen:
        (x, y) = pts[1]
        mass(draw, Poly(oval(x, y + 0.4, 2.3, 2.0)), BEE_POLLEN, sh=(0.7, 0.7), tone=BEE_POLLEN_DK, hi=(0.5, 0.5), hi_tone=(255, 214, 120),
             line_col=shade(BEE_POLLEN_DK, 1.6), lw=0.7)


def _bee_tail(draw, at, droop, k=1.0, sting=1.0):
    """Its tail in its own frame (`at`: +u toward the head, the root at the origin), banded, the sting at its end
    (`sting` how far out it is). Returns where the sting's point is."""
    def T(pts):
        return at([(u * k, v * k) for (u, v) in pts])

    tip = (-18.4 - sting * 2.6, 0.5)
    mass(draw, Poly(T([(-15.4, -1.5), tip, (-15.4, 2.2)])), BEE_STING, sh=None, hi=(0.4, 0.4), hi_tone=(120, 104, 130), line_col=BEE_INK, lw=0.7)
    body = Poly(T(oval(-8.6, 0.0, 8.8, 6.8, 0.0, 30)))
    bands = [(Poly(T([(-3.6, -9.0), (-5.6, 0.0), (-3.6, 9.0), (-6.4, 9.0), (-8.4, 0.0), (-6.4, -9.0)])), BEE_DK),
             (Poly(T([(-9.6, -9.0), (-11.4, 0.0), (-9.6, 9.0), (-12.6, 9.0), (-14.4, 0.0), (-12.6, -9.0)])), BEE_DK),
             (Poly(T([(-15.2, -9.0), (-16.6, 0.0), (-15.2, 9.0), (-20.0, 9.0), (-20.0, -9.0)])), BEE_DK)]
    (gx, gy), = T([(-7.0, -3.8)])
    mass(draw, body, BEE, patches=bands, sh=(1.5, 1.5), tone=shade(BEE, 1.3), hi=(0.9, 0.9), hi_tone=BEE_LT, line_col=BEE_INK, lw=1.2,
         gloss=(gx, gy, 2.4 * k, 1.0 * k))
    return T([tip])[0]


def _bee_side(draw, g, cx, base, d):
    """In profile: the big head ahead with one great eye and its feelers, the fuzzy chest, the banded tail behind and
    under it with the sting at its end, the legs tucked; the near wing beats from the top of the chest, the far one
    beyond it. It curls its tail under itself to aim and jabs it forward."""
    step = g.step
    lift = g.k(0.0, 0.4, -0.6, ready=-1.4, strike=0.8, walk=(-1.2 if step > 0 else (1.0 if step < 0 else 0.0)))
    lean = g.k(0.0, 0.0, -4.0, ready=-14.0, strike=12.0, walk=step * 3.0)
    bx = cx + d * g.k(1.4, 1.6, 3.0, ready=0.0, strike=3.2)
    by = base - 23.0 + lift
    at = frame_at(bx, by, d * lean, d, BEE_K)
    flap = g.k(0.0, -0.5, 1.0, ready=1.0, strike=-1.0, walk=step)
    near_a = -36.0 - flap * 34.0
    far_a = -60.0 - flap * 34.0
    droop = g.k(24.0, 20.0, 8.0, ready=88.0, strike=128.0, walk=24.0 + step * 6.0)
    (rx, ry), = at([(1.4, -5.4)])
    _bee_wing(draw, rx, ry, -d, far_a, far=True)
    rub = g.k(0.0, 1.0, 0.0)
    _bee_feeler(draw, *at([(9.6, -4.4), (11.4, -9.6 + rub), (14.6, -11.0 + rub * 1.4)]), far=True)
    # the legs: the fore pair rubbing at idle, the hind with its pollen
    tuck = g.k(0.0, ready=1.0, strike=0.6)
    _bee_leg(draw, at([(-2.6, 4.4), (-4.4, 7.4 - tuck), (-6.8, 8.6 - tuck)]), far=True, pollen=True)
    (r0x, r0y), = at([(-4.4, 1.0)])
    tail_at = frame_at(r0x, r0y, d * (lean - droop), d, BEE_K)
    sting = g.k(0.6, 0.6, 1.0, ready=0.8, strike=1.5)
    tip = _bee_tail(draw, tail_at, droop, 1.0, sting)
    chest = [Poly(at(oval(0.0, 0.0, 6.8, 6.4)))]
    for (u, v, du, dv) in ((-5.6, -3.0, -2.4, -1.8), (-6.4, 1.0, -2.8, 0.6), (-4.4, 4.6, -1.8, 2.2), (-0.6, 6.0, -0.4, 2.6), (3.4, 5.2, 0.8, 2.4),
                           (-2.6, -5.8, -1.0, -2.4), (1.8, -6.2, 0.6, -2.4)):
        chest.append(Poly(at(lock(u, v, du, dv, 1.9, 0.3))))
    ruff = Poly(at([(3.6, -9.0), (10.0, -9.0), (10.0, 9.0), (3.2, 9.0), (4.8, 0.0)]))
    saddle = Poly(at([(-0.6, -10.0), (-1.2, -4.0), (-4.4, -0.6), (-12.0, -0.6), (-12.0, -10.0)]))
    mass(draw, chest, BEE, patches=[(ruff, BEE_LT), (saddle, BEE_DK)], sh=(1.4, 1.4), tone=shade(BEE, 1.3), hi=(0.9, 0.9), hi_tone=BEE_LT,
         line_col=BEE_INK, lw=1.2)
    _bee_leg(draw, at([(1.0, 5.4), (1.6, 8.6 - tuck), (-0.4, 10.2 - tuck)]))
    _bee_leg(draw, at([(-2.2, 5.0), (-3.8, 8.0 - tuck), (-6.6, 9.0 - tuck)]), pollen=True)
    # the head: big and round, a dark cap behind its eye, the eye great and scowling, mandibles under it
    hk = 1.0 + g.k(0.0, strike=0.05)
    hx, hy = 9.2, 0.4
    (hpx, hpy), = at([(hx, hy)])
    head = Poly(at(oval(hx, hy, 7.2 * hk, 7.2 * hk)))
    cap = Poly(at([(hx - 8.0, hy - 8.0), (hx + 0.6, hy - 8.0), (hx - 1.0, hy - 4.4), (hx - 3.6, hy - 2.0), (hx - 5.6, hy + 0.6), (hx - 8.0, hy + 1.0)]))
    (gx, gy), = at([(hx + 1.4, hy - 4.6)])
    mass(draw, head, BEE, patches=[(cap, BEE_DK)], sh=(1.2, 1.2), tone=shade(BEE, 1.3), hi=(0.9, 0.9), hi_tone=BEE_LT, line_col=BEE_INK, lw=1.2,
         gloss=(gx, gy, 1.6, 0.8))
    gape = g.k(0.0, ready=0.6, strike=1.0)
    for (u0, du) in ((4.0, 0.4), (5.6, 1.0)):
        (m0x, m0y), = at([(hx + u0, hy + 5.2)])
        (m1x, m1y), = at([(hx + u0 + du + gape * 1.0, hy + 7.6 + gape * 0.6)])
        mass(draw, Limb([(m0x, m0y), (m1x, m1y)], [1.0, 0.6]), BEE_LEG, sh=None, hi=None, line_col=BEE_INK, lw=0.5)
    (ex, ey), = at([(hx + 2.4, hy - 0.2)])
    _bee_eye(draw, ex, ey, 3.5 * BEE_K, 4.4 * BEE_K, -d, d * 12.0 + lean * 0.3 * d, glare=g.k(1.0, ready=1.6, strike=1.4))
    _bee_feeler(draw, *at([(hx + 1.2, hy - 5.6), (hx + 2.0 + rub * 0.6, hy - 11.4), (hx + 5.6, hy - 12.8 + rub)]))
    _bee_leg(draw, at([(4.2, 4.6), (6.4 + rub * 1.6, 7.6 - rub * 2.0 - tuck), (5.2 + rub * 2.6, 9.8 - rub * 3.4 - tuck)]))
    _bee_wing(draw, rx - d * 1.0, ry, -d, near_a)
    if g.strike:
        snap(draw, tip[0] + d * 0.6, tip[1], 0.0 if d > 0 else 180.0, r=2.6, col=(255, 250, 220), rim=BEE_DK)


def _bee_front(draw, g, cx, base, back):
    """Head-on: the face is the fuzzy ball of its head, two great eyes set wide under a scowl, the feelers over it; the
    banded tail hangs under it to the sting, the legs tucked before it with the pollen on the hind pair. From behind:
    the banded tail nearest with its sting toward us, the chest over it, the dark back of the head beyond."""
    step = g.step
    lift = g.k(0.0, 0.4, -0.6, ready=-1.4, strike=0.8, walk=(-1.2 if step > 0 else (1.0 if step < 0 else 0.0)))
    by = base - 26.0 + lift
    flap = g.k(0.0, -0.5, 1.0, ready=1.0, strike=-1.0, walk=step)
    ang = -14.0 - flap * 40.0
    wag = g.k(0.0, 0.6, 3.0, walk=step * 0.8)
    rub = g.k(0.0, 1.0, 0.0)
    k = BEE_K
    if back:
        for s in (-1, 1):
            _bee_feeler(draw, (cx + s * 2.6, by - 9.6), (cx + s * (4.0 + rub * 0.6), by - 14.0), (cx + s * 6.4, by - 15.0 + rub), far=True)
        mass(draw, Poly(oval(cx, by - 7.6, 7.2 * k, 6.0 * k)), BEE_DK, sh=(0.9, 0.9), hi=(0.8, 0.8), hi_tone=lit(BEE_DK, 0.8), line_col=BEE_INK,
             lw=1.1)
        chest = [Poly(oval(cx, by - 1.0, 8.4 * k, 6.8 * k))]
        for s in (-1, 1):
            chest += [Poly(lock(cx + s * 8.0, by - 3.4, s * 2.8, -1.4, 1.9, 0.3)), Poly(lock(cx + s * 8.6, by + 0.8, s * 2.8, 1.0, 1.9, 0.3)),
                      Poly(lock(cx + s * 3.6, by - 7.6, s * 1.2, -2.4, 1.8, 0.3))]
        mass(draw, chest, BEE, sh=(1.3, 1.3), tone=shade(BEE, 1.3), hi=(0.9, 0.9), hi_tone=BEE_LT, line_col=BEE_INK, lw=1.2)
        # the tail: tipped away to aim (ready), its top showing; at the strike the jab goes up the screen beyond
        curl = g.k(0.0, ready=1.0, strike=0.6)
        ty = by + 7.2 - curl * 2.4
        tx = cx + wag * 0.6
        tail = Poly(oval(tx, ty, 8.2 * k, (7.4 - curl * 1.6) * k))
        bands = []
        for (v0, v1) in ((-3.6, -1.0), (1.6, 4.2), (6.4, 12.0)):
            bands.append((Poly(_bez((tx - 12.0, ty + v0 - curl), (tx, ty + v0 + 2.6 - curl), (tx + 12.0, ty + v0 - curl), 8) +
                               _bez((tx + 12.0, ty + v1 - curl), (tx, ty + v1 + 2.6 - curl), (tx - 12.0, ty + v1 - curl), 8)), BEE_DK))
        mass(draw, tail, BEE, patches=bands, sh=(1.5, 1.5), tone=shade(BEE, 1.3), hi=(0.9, 0.9), hi_tone=BEE_LT, line_col=BEE_INK, lw=1.2,
             gloss=(tx - 3.6, ty - 3.0, 2.6, 1.0))
        if curl < 0.5:
            mass(draw, Poly([(tx - 1.6, ty + 7.6 * k - 1.0), (tx, ty + 7.6 * k + 2.6), (tx + 1.6, ty + 7.6 * k - 1.0)]), BEE_STING, sh=None, hi=None,
                 line_col=BEE_INK, lw=0.7)
        for s in (-1, 1):
            _bee_leg(draw, [(cx + s * 5.6, by + 3.4), (cx + s * 9.0, by + 6.6), (cx + s * 8.0, by + 9.4)], pollen=True)
            _bee_wing(draw, cx + s * 3.6, by - 4.0, s, ang)
        if g.strike:
            snap(draw, cx, by - 17.0, -90.0, r=2.4, col=(255, 250, 220), rim=BEE_DK)
        return
    for s in (-1, 1):
        _bee_wing(draw, cx + s * 4.8, by - 5.2, s, ang)
    # the tail hangs under the head, curled forward to aim (ready) and jabbed at us (strike)
    curl = g.k(0.0, ready=1.0, strike=1.0)
    ty = by + 8.2 + wag * 0.4 - curl * 1.6
    tx = cx + wag * 0.8
    tail = Poly(oval(tx, ty, 7.4 * k, 6.8 * k))
    bands = [(Poly(_bez((tx - 12.0, ty - 1.6), (tx, ty + 1.0), (tx + 12.0, ty - 1.6), 8) + _bez((tx + 12.0, ty + 1.4), (tx, ty + 4.0), (tx - 12.0, ty + 1.4), 8)),
              BEE_DK),
             (Poly(_bez((tx - 12.0, ty + 4.6), (tx, ty + 6.8), (tx + 12.0, ty + 4.6), 8) + [(tx + 12.0, ty + 14.0), (tx - 12.0, ty + 14.0)]), BEE_DK)]
    mass(draw, tail, BEE, patches=bands, sh=(1.5, 1.5), tone=shade(BEE, 1.3), hi=(0.9, 0.9), hi_tone=BEE_LT, line_col=BEE_INK, lw=1.2)
    sl = 3.2 + curl * 2.0 + g.k(0.0, strike=2.4)
    sy0 = ty + 6.6 * k
    mass(draw, Poly([(tx - 1.7 - curl * 0.6, sy0 - 1.4), (tx, sy0 + sl), (tx + 1.7 + curl * 0.6, sy0 - 1.4)]), BEE_STING, sh=None, hi=(0.4, 0.4),
         hi_tone=(120, 104, 130), line_col=BEE_INK, lw=0.7)
    tuck = g.k(0.0, ready=1.0, strike=0.6)
    for s in (-1, 1):
        _bee_leg(draw, [(cx + s * 7.0, by + 3.0), (cx + s * 10.4, by + 6.0 - tuck), (cx + s * 9.2, by + 8.8 - tuck)], pollen=True)
        _bee_leg(draw, [(cx + s * 4.6, by + 4.0), (cx + s * (6.8 - rub * 2.2), by + 7.2 - rub * 2.6), (cx + s * (5.4 - rub * 3.4), by + 9.0 - rub * 4.0)])
    # the ruff: a cream collar of fuzz under the head
    ruff = [Poly(oval(cx, by + 3.4, 10.2 * k, 3.8 * k))]
    for i in range(7):
        u = (i - 3) * 2.9 * k
        ruff.append(Poly(lock(cx + u, by + 5.6, u * 0.12, 2.4, 1.7, 0.3)))
    for s in (-1, 1):
        ruff.append(Poly(lock(cx + s * 10.0 * k, by + 3.0, s * 2.6, 0.6, 1.8, 0.3)))
    mass(draw, ruff, BEE_LT, sh=(1.0, 1.0), tone=shade(BEE_LT, 1.4), hi=None, line_col=BEE_INK, lw=1.1)
    # the head, big and round
    hk = k * g.k(1.0, strike=1.08)
    hy = by - 4.0 + g.k(0.0, strike=1.0)

    def H(u, v):
        return (cx + u * hk, hy + v * hk)

    face = Poly([H(u, v) for (u, v) in oval(0.0, 0.0, 9.0, 8.2, 0.0, 32)])
    cap = Poly([H(u, v) for (u, v) in _bez((-5.0, -9.4), (0.0, -4.0), (5.0, -9.4), 8)])
    mass(draw, face, BEE, patches=[(cap, BEE_DK)], sh=(1.5, 1.5), tone=shade(BEE, 1.3), hi=(1.0, 1.0), hi_tone=BEE_LT,
         line_col=BEE_INK, lw=1.2, gloss=H(-4.6, -4.8) + (1.8, 0.9))
    for s in (-1, 1):
        _bee_feeler(draw, H(s * 2.4, -7.4), H(s * (3.4 + rub * 0.8), -11.6), H(s * 6.4, -12.8 + rub))
    gape = g.k(0.0, ready=0.6, strike=1.0)
    for s in (-1, 1):
        mass(draw, Limb([H(s * 1.3, 5.2), H(s * (0.9 + gape * 0.7), 7.2 + gape * 0.6)], [1.0, 0.6]), BEE_LEG, sh=None, hi=None, line_col=BEE_INK, lw=0.5)
    glare = g.k(1.0, ready=1.6, strike=1.4)
    for s in (-1, 1):
        _bee_eye(draw, *H(s * 4.3, 0.0), rx=3.3 * hk, ry=4.1 * hk, s=s, tilt=s * 10.0, glare=glare)
    if g.strike:
        snap(draw, tx, sy0 + sl + 0.4, 90.0, r=2.6, col=(255, 250, 220), rim=BEE_DK)


def draw_mob_bee(draw, ox, oy, direction, frame):
    d, back, base, cx, _ = _setup(ox, oy, direction, frame, bob=STILL)
    g = Gait(frame)
    if d:
        _bee_side(draw, g, cx, base, d)
    else:
        _bee_front(draw, g, cx, base, back)


# ===================================================================
# SATYR -- the vine terraces' mob: hunched and springy on shaggy goat legs bent back at the hock, a
# bare tan trunk, a big head under two great curled horns, a sly grin and a pointed beard, a vine
# wreath, panpipes at its hip
# ===================================================================

# Quick and light, four to a camp. It walks upright, so it is built to be nobody's character: from the
# waist down a goat, the thigh a fat shaggy mass, the leg under it turning back at the hock and ending
# on a cloven hoof, and its head carried ahead of the shoulders. The horns are a ram's, a curl as big as
# the head either side of it, which is the shape nobody else has and the first thing seen. Three
# values, for the terraces' brown earth and the green between the vines: dark fur and darker hair and
# beard, a pale tan trunk and face, pale bone horns; the wreath's green is darker than the meadow's and
# has a bunch of grapes in it. Its eyes are a goat's, yellow with a bar across each. A chibi of a satyr
# (2026-12-10, `mob_kit`): its head a size up (`SAT_K`) and mostly grin: brows drawn down in mischief, a
# wide grin of square teeth with one gone, a snub nose, a goatee to a point; **panpipes hang at its hip**
# and **it plays them at idle**, a note rising. It prances, a knee up and then a hop; it lowers its head
# with its horns forward, a hoof scraping the ground, and butts with them, leaping.
SAT_SKIN = (244, 186, 134)
SAT_SKIN_DK = (206, 132, 96)
SAT_FUR = (118, 72, 50)
SAT_FUR_DK = (84, 50, 42)
SAT_FUR_LT = (176, 122, 80)
SAT_HAIR = (56, 36, 46)
SAT_INK = (50, 30, 36)
SAT_HORN = (248, 240, 214)
SAT_HORN_DK = (186, 164, 132)
SAT_HORN_INK = (92, 70, 58)
SAT_HOOF = (46, 36, 46)
SAT_LEAF = (54, 136, 62)
SAT_LEAF_LT = (130, 200, 80)
SAT_GRAPE = (146, 76, 178)
SAT_EYE = (255, 216, 56)
SAT_MOUTH = (124, 44, 56)
SAT_TOOTH = (255, 250, 236)
SAT_EAR = (232, 146, 128)
SAT_REED = (232, 196, 112)
SAT_REED_DK = (176, 128, 66)
SAT_NOTE = (96, 52, 120)
SAT_K = 1.18        # the head a size up: a satyr is read by its horns and its grin


def _sat_spiral(c, r0, r1, a0, a1, n=16):
    """Points along a spiral about `c`, from radius `r0` at `a0` degrees to `r1` at `a1` (y down)."""
    out = []
    for i in range(n + 1):
        t = i / float(n)
        r, a = r0 + (r1 - r0) * t, math.radians(a0 + (a1 - a0) * t)
        out.append((c[0] + r * math.cos(a), c[1] + r * math.sin(a)))
    return out


def _sat_horn(draw, put, c, r0, r1, a0, a1, w0=2.9, far=False):
    """A ram's horn: a curl thick at its root and thin at its tip, ridged across, pale bone. `put` takes its own
    points to the page."""
    n = 16
    pts = _sat_spiral(c, r0, r1, a0, a1, n)
    widths = [w0 * (1.0 - 0.74 * (i / float(n)) ** 1.1) for i in range(n + 1)]
    col = shade(SAT_HORN, 1.2) if far else SAT_HORN
    mass(draw, Poly(put(Limb(pts, widths, cap=False).pts)), col, sh=(0.9, 0.9), tone=SAT_HORN_DK, hi=None, line_col=SAT_HORN_INK, lw=0.9)
    if far:
        return
    for i in (2, 4, 6, 8, 10):
        (x, y), w = pts[i], widths[i] * 0.8
        ln = math.hypot(x - c[0], y - c[1]) or 1.0
        nx, ny = (x - c[0]) / ln, (y - c[1]) / ln
        stroke(draw, put([(x - nx * w, y - ny * w), (x + nx * w, y + ny * w)]), 0.6, SAT_HORN_INK)


def _sat_leaf(draw, x, y, ang, col, length=4.8, width=3.2):
    w = width * 0.5
    local = [(0.0, 0.0), (length * 0.3, -w), (length * 0.72, -w * 0.75), (length, 0.0), (length * 0.72, w * 0.75), (length * 0.3, w)]
    mass(draw, Poly(xform(local, x, y, ang)), col, sh=None, hi=None, line_col=shade(SAT_LEAF, 1.8), lw=0.6)


def _sat_grapes(draw, x, y):
    berries = [(0.0, 0.0), (1.9, 0.2), (0.9, 1.8), (-0.3, 1.6)]
    mass(draw, [Ell(x + a, y + b, 1.3, 1.3) for (a, b) in berries], SAT_GRAPE, sh=(0.5, 0.5), hi=None, line_col=shade(SAT_GRAPE, 2.2), lw=0.6)
    Ell(x - 0.4, y - 0.4, 0.5, 0.5).draw(draw, fill=lit(SAT_GRAPE, 2.4))


def _sat_eye(draw, x, y, k=1.0, s=1, glare=1.0, shut=0.0):
    """A goat's eye: yellow, a dark bar across it for a pupil, its rim dark; a brow over it drawn down toward the nose
    (`s` its outer side) by `glare`. Shut, a curve."""
    if shut > 0.5:
        stroke(draw, [(x - 1.8 * k, y), (x, y + 0.9 * k), (x + 1.8 * k, y)], 0.8 * k, SAT_INK)
    else:
        Ell(x, y, 2.1 * k, 1.85 * k).draw(draw, fill=SAT_INK)
        Ell(x, y + 0.05 * k, 1.6 * k, 1.35 * k).draw(draw, fill=SAT_EYE)
        Poly([(x - 1.4 * k, y - 0.35 * k), (x + 1.4 * k, y - 0.35 * k), (x + 1.4 * k, y + 0.45 * k), (x - 1.4 * k, y + 0.45 * k)]).draw(draw, fill=SAT_INK)
        Ell(x - 0.7 * k, y - 0.7 * k, 0.45 * k, 0.4 * k).draw(draw, fill=(255, 255, 240))
    brow(draw, x + s * 2.2 * k, y - (2.6 + 0.2 * glare) * k, x - s * 2.0 * k, y - (1.4 - 0.5 * glare) * k, 1.05 * k, 0.45 * k, SAT_HAIR)


def _sat_pipes(draw, x, y, ang, k=1.0, far=False):
    """Panpipes: five reeds of falling length side by side, bound across with a dark cord, from (x, y) along `ang` (the
    way the row runs, degrees) and hanging down from it."""
    a = math.radians(ang)
    ca, sa = math.cos(a), math.sin(a)
    reeds = []
    for i in range(5):
        u = (i - 2) * 1.35 * k
        ln = (6.4 - i * 0.9) * k
        px, py = x + ca * u, y + sa * u
        reeds.append(Limb([(px, py), (px - sa * ln, py + ca * ln)], [0.75 * k, 0.75 * k], cap=False))
    col = shade(SAT_REED, 1.0) if far else SAT_REED
    mass(draw, reeds, col, sh=(0.5, 0.0), tone=SAT_REED_DK, hi=None, line_col=shade(SAT_REED_DK, 1.8), lw=0.6)
    for v in (1.4, 3.4):
        stroke(draw, [(x - ca * 3.4 * k - sa * v * k, y - sa * 3.4 * k + ca * v * k), (x + ca * 3.4 * k - sa * v * k, y + sa * 3.4 * k + ca * v * k)], 0.6,
               SAT_HAIR)


def _sat_note(draw, x, y, k=1.0):
    """A note rising from the pipes: a round head and a stem with a flag."""
    Ell(x, y, 1.25 * k, 0.95 * k).draw(draw, fill=lit(SAT_NOTE, 1.4))
    Ell(x, y, 0.95 * k, 0.7 * k).draw(draw, fill=SAT_NOTE)
    stroke(draw, [(x + 0.9 * k, y), (x + 0.9 * k, y - 4.0 * k), (x + 2.6 * k, y - 2.6 * k)], 0.7, SAT_NOTE)


def _sat_hoof(draw, x, y, d=0, far=False):
    """A cloven hoof, its sole at y: in profile a wedge, head-on two toes."""
    col = shade(SAT_HOOF, 0.6) if far else SAT_HOOF
    if d:
        mass(draw, Poly([(x - d * 1.8, y - 2.0), (x + d * 1.6, y - 2.4), (x + d * 3.4, y), (x - d * 2.0, y)]), col, sh=None, hi=None, line_col=SAT_INK,
             lw=0.6)
    else:
        mass(draw, [Poly([(x + s * 0.2, y - 2.4), (x + s * 2.4, y - 2.2), (x + s * 2.8, y), (x + s * 0.3, y)]) for s in (-1, 1)], col, sh=None, hi=None,
             line_col=SAT_INK, lw=0.6)


def _sat_fur(draw, shapes, far=False, lit_rim=True):
    mass(draw, shapes, SAT_FUR_DK if far else SAT_FUR, sh=(1.2, 1.0), tone=SAT_FUR_DK if not far else shade(SAT_FUR_DK, 0.6),
         hi=(1.0, 1.0) if (lit_rim and not far) else None, hi_tone=SAT_FUR_LT, line_col=SAT_INK, lw=1.1)


def _sat_skin(draw, shapes, far=False, sh=(1.2, 1.0), patches=()):
    mass(draw, shapes, SAT_SKIN_DK if far else SAT_SKIN, patches=patches, sh=sh, tone=SAT_SKIN_DK, hi=None, line_col=SAT_INK, lw=1.1)


def _sat_face(draw, g, hx, hy, k, back=False, nod=0.0, grin=1.0, pipes=False, glare=1.0):
    """The head from in front or behind: the horns' curls either side of it, the ears out from under them, the dark mop
    over its crown, the wreath round it. `nod` (0 to 1) is how far it is down, the face sliding down the skull and the
    horns' fronts coming at the camera."""
    def H(u, v):
        return (hx + u * k, hy + v * k)

    def P(pts):
        return [H(u, v) for (u, v) in pts]

    for s in (-1, 1):
        ear = Poly(P([(s * 5.4, 1.4), (s * 12.4, 3.0), (s * 11.0, 5.0), (s * 5.6, 4.6)]))
        _sat_skin(draw, ear, sh=(0.5, 0.5))
        if not back:
            Poly(P([(s * 6.4, 2.2), (s * 11.0, 3.4), (s * 6.6, 3.8)])).draw(draw, fill=SAT_EAR)
    f = nod * 2.2
    face = Poly(P(spline([(-6.6, -1.6), (-5.6, -5.4), (0.0, -7.0), (5.6, -5.4), (6.6, -1.6), (6.0, 3.4), (3.2, 6.4), (0.0, 7.0), (-3.2, 6.4), (-6.0, 3.4)],
                         n=3)))
    if back:
        mop = [face]
        for (u, v, du, dv) in ((-5.4, 3.0, -1.6, 3.0), (-2.6, 5.2, -0.6, 3.4), (0.4, 5.8, 0.2, 3.6), (3.2, 5.0, 0.8, 3.2), (5.6, 2.6, 1.6, 2.8),
                               (-3.6, -6.0, -1.2, -2.6), (0.0, -6.8, 0.2, -3.0), (3.6, -6.0, 1.4, -2.4)):
            mop.append(Poly(P(lock(u, v, du, dv, 2.0, 0.3))))
        mass(draw, mop, SAT_HAIR, sh=(1.0, 1.0), hi=(0.8, 0.8), hi_tone=lit(SAT_HAIR, 1.4), line_col=shade(SAT_HAIR, 1.6), lw=1.1)
    else:
        _sat_skin(draw, face, sh=(1.3, 1.1), patches=[(Poly(P(oval(-3.6, 2.4 + f, 1.6, 1.0))), (250, 170, 150)),
                                                     (Poly(P(oval(3.6, 2.4 + f, 1.6, 1.0))), (250, 170, 150))])
        # the mop: wild dark hair over the crown, a fringe of locks over the brow
        mop = [Poly(P([(-6.8, -1.4 + f), (-6.6, -5.0), (-3.4, -7.6), (3.4, -7.6), (6.6, -5.0), (6.8, -1.4 + f), (4.6, -2.6 + f), (2.4, -1.6 + f),
                       (0.0, -2.8 + f), (-2.4, -1.6 + f), (-4.6, -2.6 + f)]))]
        for (u, v, du, dv) in ((-4.4, -6.6, -1.4, -2.4), (-1.2, -7.6, -0.4, -2.8), (2.0, -7.4, 0.8, -2.8), (4.8, -6.0, 1.6, -2.2)):
            mop.append(Poly(P(lock(u, v, du, dv, 2.0, 0.3))))
        mass(draw, mop, SAT_HAIR, sh=(0.9, 0.9), hi=(0.8, 0.8), hi_tone=lit(SAT_HAIR, 1.4), line_col=shade(SAT_HAIR, 1.6), lw=1.0)
        shut = 1.0 if pipes else 0.0
        for s in (-1, 1):
            _sat_eye(draw, *H(s * 2.8, 0.4 + f), k=k, s=s, glare=glare, shut=shut)
        # the snub nose, the grin (square teeth, one gone), the goatee to a point
        Poly(P(oval(0.0, 2.6 + f, 1.3, 0.9))).draw(draw, fill=SAT_SKIN_DK)
        Ell(*H(-0.5, 2.9 + f), 0.3 * k, 0.3 * k).draw(draw, fill=SAT_INK)
        Ell(*H(0.5, 2.9 + f), 0.3 * k, 0.3 * k).draw(draw, fill=SAT_INK)
        beard = [Poly(P([(-3.6, 4.2 + f), (3.6, 4.2 + f), (2.8, 7.4 + f), (0.0, 11.4 + f + nod), (-2.8, 7.4 + f)]))]
        for s in (-1, 1):
            beard.append(Poly(P(lock(s * 2.4, 6.6 + f, s * 0.8, 3.0, 1.2, 0.3))))
        mass(draw, beard, SAT_HAIR, sh=(0.6, 0.6), hi=None, line_col=shade(SAT_HAIR, 1.6), lw=0.9)
        if not pipes:
            gw, gd = 3.6 + grin * 0.6, 0.8 + grin * 1.0
            mouth = Poly(P(_bez((-gw, 3.8 + f), (0.0, 4.4 + f), (gw, 3.8 + f), 6) + _bez((gw, 3.8 + f), (0.0, 4.4 + f + gd * 2.0), (-gw, 3.8 + f), 6)[1:-1]))
            mouth.draw(draw, fill=SAT_MOUTH)
            teeth = Poly(P([(-gw + 0.8, 4.0 + f), (gw - 0.8, 4.0 + f), (gw - 1.2, 4.6 + f + gd * 0.3), (-gw + 1.2, 4.6 + f + gd * 0.3)]))
            teeth.draw(draw, fill=SAT_TOOTH)
            Poly(P([(0.6, 3.9 + f), (1.6, 3.9 + f), (1.6, 4.9 + f), (0.6, 4.9 + f)])).draw(draw, fill=SAT_MOUTH)
            stroke(draw, P([(-0.4, 4.0 + f), (-0.4, 4.8 + f)]), 0.35, SAT_HORN_DK)
            stroke(draw, P(_bez((-gw - 0.4, 3.4 + f), (0.0, 4.2 + f), (gw + 0.4, 3.4 + f), 6)), 0.6, SAT_INK)
    # the horns: from the crown up and out over, round behind the ear and in under it
    for s in (-1, 1):
        def side(pts, s=s):
            return [H(s * u, v) for (u, v) in pts]

        c = (8.2 - nod * 0.8, -2.4 + nod * 1.2)
        _sat_horn(draw, side, c, 6.6, 1.9, 214.0, 560.0, w0=2.9 + nod * 0.3)
    # the wreath across the brow (round the back of the head from behind), the grapes at its left temple
    v = -4.8 if back else -5.6 + f * 0.6
    for (u, a, col) in ((-5.6, -170.0, SAT_LEAF_LT), (-3.2, -130.0, SAT_LEAF), (-0.6, -96.0, SAT_LEAF_LT), (2.0, -66.0, SAT_LEAF), (4.6, -24.0, SAT_LEAF_LT)):
        _sat_leaf(draw, *H(u, v + abs(u) * 0.24), a, col, 4.8 * k, 3.2 * k)
    m = -1.0 if back else 1.0
    _sat_grapes(draw, *H(m * 5.4 - 1.0, v + 2.0))


def _sat_head_side(draw, g, hx, hy, d, tilt, k, grin=1.0, pipes=False, glare=1.0):
    """The head in profile about (hx, hy), facing `d`: the snub of a face forward under the brow, the goat's eye, the ear
    out behind, the dark mop over the crown, the horn's great curl on the side of the head, the goatee jutting forward."""
    at = frame_at(hx, hy, d * tilt, d, k)
    ear = Poly(at([(-3.4, 0.6), (-11.4, 2.2), (-9.6, 3.8), (-3.6, 3.6)]))
    _sat_skin(draw, ear, sh=(0.5, 0.5))
    Poly(at([(-4.2, 1.4), (-9.6, 2.6), (-4.4, 2.8)])).draw(draw, fill=SAT_EAR)
    _sat_horn(draw, at, (-2.2, -2.4), 5.4, 1.6, 296.0, -40.0, w0=2.6, far=True)
    head = Poly(at(spline([(-5.6, -2.4), (-4.0, -6.4), (1.0, -7.4), (6.0, -5.2), (7.6, -1.6), (8.8, 1.4), (7.8, 3.2), (6.0, 5.6), (1.4, 6.4), (-3.4, 4.6)], n=3)))
    _sat_skin(draw, head, sh=(1.2, 1.0), patches=[(Poly(at(oval(3.4, 2.6, 1.6, 1.0))), (250, 170, 150))])
    mop = [Poly(at([(-6.6, 3.6), (-6.4, -3.4), (-3.6, -7.0), (1.6, -7.8), (5.8, -5.8), (6.4, -3.4), (4.0, -3.0), (2.4, -3.8), (0.4, -2.2), (-1.6, 1.2),
                    (-3.6, 4.4)]))]
    for (u, v, du, dv) in ((-5.4, -4.6, -2.4, -1.8), (-2.4, -7.0, -1.2, -2.8), (1.4, -7.6, 0.6, -2.8), (4.4, -6.0, 1.8, -2.0), (-6.4, 0.6, -2.4, 0.4)):
        mop.append(Poly(at(lock(u, v, du, dv, 2.0, 0.3))))
    mass(draw, mop, SAT_HAIR, sh=(0.9, 0.9), hi=(0.8, 0.8), hi_tone=lit(SAT_HAIR, 1.4), line_col=shade(SAT_HAIR, 1.6), lw=1.0)
    # the snub nose at the front, the eye under its brow, the grin, the goatee
    (nx, ny), = at([(8.4, 1.2)])
    Ell(nx, ny, 0.35 * k, 0.35 * k).draw(draw, fill=SAT_INK)
    (ex, ey), = at([(4.4, -0.4)])
    _sat_eye(draw, ex, ey, k=k * 1.02, s=-d, glare=glare, shut=1.0 if pipes else 0.0)
    beard = [Poly(at([(1.6, 4.8), (7.2, 4.4), (7.6, 6.4), (8.6, 9.6), (4.6, 8.0), (1.6, 6.6)]))]
    mass(draw, beard, SAT_HAIR, sh=(0.6, 0.6), hi=None, line_col=shade(SAT_HAIR, 1.6), lw=0.9)
    if not pipes:
        gw = 0.8 + grin * 0.8
        mouth = Poly(at([(4.0 - gw, 3.4), (8.0, 3.0), (7.6, 3.8 + grin * 0.6), (4.6, 4.4 + grin * 0.6)]))
        mouth.draw(draw, fill=SAT_MOUTH)
        Poly(at([(4.6, 3.4), (7.8, 3.1), (7.6, 3.7), (4.8, 4.0)])).draw(draw, fill=SAT_TOOTH)
        stroke(draw, at([(3.4 - gw, 2.6), (4.4 - gw * 0.4, 3.6), (8.2, 2.9)]), 0.6, SAT_INK)
    _sat_horn(draw, at, (-2.6, -2.0), 5.8, 1.7, 290.0, -46.0, w0=3.0)
    for (u, vv, a, col) in ((4.0, -6.2, -20.0, SAT_LEAF_LT), (1.0, -7.4, -80.0, SAT_LEAF), (-6.0, -3.2, 170.0, SAT_LEAF_LT)):
        (lx, ly), = at([(u, vv)])
        _sat_leaf(draw, lx, ly, (a if d > 0 else 180.0 - a) + d * tilt, col, 4.8 * k, 3.2 * k)
    if d < 0:
        (gx, gy), = at([(2.4, -8.0)])
        _sat_grapes(draw, gx, gy)
    return at


def _sat_legs_front(draw, g, cx, base, by, hop, lifts, paw=0.0, far=False):
    """The goat's legs head-on: the shaggy haunch a mass with both thighs, knees out, hocks in, the hooves."""
    shag = [Poly(oval(cx, by - 15.0, 7.0, 3.8))]
    hooves = []
    for s in (-1, 1):
        lift = lifts[s]
        pw = paw if s > 0 else 0.0
        hip = (cx + s * 3.6, by - 14.6)
        knee = (cx + s * 7.4, base - 10.4 - lift * 0.6 - hop)
        hock = (cx + s * 4.0, base - 6.0 - lift - hop - pw)
        fet = (cx + s * 5.0, base - 2.4 - lift - hop - pw)
        shag += [Limb([hip, knee], [4.9, 3.5], cap0=True), Limb([knee, hock], [2.8, 1.8]), Limb([hock, fet], [1.5, 1.4]),
                 Poly(lock(knee[0] + s * 2.6, knee[1] - 2.4, s * 2.8, 1.8, 1.8, 0.3)), Poly(lock(knee[0] + s * 2.4, knee[1] + 0.6, s * 2.2, 2.6, 1.7, 0.3)),
                 Poly(lock(hock[0] + s * 1.4, hock[1] + 0.4, s * 2.0, 1.2, 1.3, 0.3))]
        hooves.append((fet[0], fet[1] + 2.4))
    for (x, y) in hooves:
        _sat_hoof(draw, x, y, far=far)
    _sat_fur(draw, shag, far=far)


def _sat_arm(draw, sh_, el, hand, far=False):
    _sat_skin(draw, [Limb([sh_, el, hand], [2.5, 2.2, 2.0], cap0=True), Ell(hand[0], hand[1] + 0.6, 2.5, 2.4)], far=far, sh=(0.8, 0.6))


def _satyr_front(draw, g, cx, base, back):
    """Head-on and from behind: the horns the widest thing on it, the big head over a small bare trunk, the arms hanging,
    the goat's legs bowed, knees out and hocks in. It prances (a knee up, then a hop), plays its pipes, lowers its horns at
    us with a hoof scraping, and butts, its head coming at us."""
    step = g.step
    m = -1.0 if back else 1.0
    hop = g.k(0.0, walk=(2.4 if g.passing else 0.0))
    crouch = g.k(0.0, 0.0, 0.0, ready=2.6, strike=1.4, walk=(0.8 if step else 0.0))
    sway = g.k(0.0, walk=step * 1.2)
    bx = cx + sway
    by = base - hop + crouch
    lifts = {s: (3.4 if (g.walking and step * s > 0) else 0.0) for s in (-1, 1)}
    _sat_legs_front(draw, g, cx, base, by, hop, lifts, paw=g.k(0.0, ready=2.2), far=back)
    if g.ready:
        dust(draw, cx + 6.0, base - 0.6, k=0.45, col=(232, 210, 170), rim=(170, 130, 90))
    k = SAT_K * g.k(1.0, strike=1.1)
    nod = g.k(0.0, 0.0, 0.0, ready=1.0, strike=0.8)
    hy = by - 32.0 + g.k(0.0, 0.4, -0.6, ready=3.4, strike=4.2)
    hx = bx + g.k(0.0, 0.6, 0.0)
    pipes = g.idle and g.t == 2
    trunk = [Poly(oval(bx, by - 23.6, 7.0, 4.4)), Poly(oval(bx, by - 19.4, 6.2, 5.2))]

    def arms():
        for s in (-1, 1):
            sh_ = (bx + s * 6.4, by - 25.0)
            if pipes and not back:
                _sat_arm(draw, sh_, (bx + s * 8.6, by - 22.0), (bx + s * 3.6, hy + 4.6 * k))
            elif g.ready:
                _sat_arm(draw, sh_, (bx + s * 10.6, by - 22.6), (bx + s * 12.4, by - 18.0))
            elif g.strike:
                _sat_arm(draw, sh_, (bx + s * 10.4, by - 26.6), (bx + s * 13.6, by - 28.0))
            else:
                sw = step * s * m
                _sat_arm(draw, sh_, (bx + s * 9.0, by - 19.0 + sw * 0.5), (bx + s * 8.6, by - 13.6 + sw * 1.4))

    if back:
        ridge = Poly([(bx - 1.6, by - 28.0), (bx + 1.6, by - 28.0), (bx + 1.0, by - 16.0), (bx - 1.0, by - 16.0)])
        _sat_skin(draw, trunk, sh=(1.4, 1.2), patches=[(ridge, SAT_HAIR)])
        wag = g.k(0.0, 1.0, -1.0, ready=1.6, strike=-1.0, walk=step * 1.4)
        mass(draw, [Poly(lock(bx, by - 14.0, wag * 1.4, -7.2, 2.8, 0.3)), Poly(lock(bx - 0.8, by - 14.0, -3.6 + wag, -4.6, 2.0, 0.3)),
                    Poly(lock(bx + 0.8, by - 14.0, 3.6 + wag, -4.6, 2.0, 0.3))], SAT_FUR, sh=None, hi=(0.6, 0.6), hi_tone=SAT_FUR_LT, line_col=SAT_INK, lw=0.9)
        _sat_pipes(draw, bx - 6.0, by - 15.4, 8.0, 0.9)
        arms()
        _sat_face(draw, g, hx, hy, k, back=True, nod=nod)
        if g.strike:
            burst(draw, hx, hy - 12.0, 3.2, SAT_HORN, points=6, rot=-90.0, rim=SAT_HORN_INK, fat=1.3)
        return
    _sat_skin(draw, trunk, sh=(1.4, 1.2))
    for s in (-1, 1):
        stroke(draw, _bez((bx + s * 1.0, by - 22.0), (bx + s * 3.4, by - 20.8), (bx + s * 5.0, by - 22.8), 5), 0.7, SAT_SKIN_DK)
    Ell(bx, by - 17.6, 0.7, 0.8).draw(draw, fill=SAT_SKIN_DK)
    if not pipes:
        _sat_pipes(draw, bx + 6.0, by - 15.4, -8.0, 0.9)
    arms()
    _sat_face(draw, g, hx, hy, k, nod=nod, grin=g.k(1.0, 1.4, 0.0, ready=0.6, strike=1.4), pipes=pipes, glare=g.k(1.0, ready=1.6, strike=1.6))
    if pipes:
        _sat_pipes(draw, hx, hy + 3.6 * k, 0.0, 1.0)
        for (u, v, kk) in ((8.6, -6.0, 1.0), (12.0, -11.0, 0.85)):
            _sat_note(draw, hx + u, hy + v, kk)
    if g.strike:
        burst(draw, hx, hy - 6.0 * k, 3.4, SAT_HORN, points=6, rot=-90.0, rim=SAT_HORN_INK, fat=1.3)


def _satyr_side(draw, g, cx, base, d):
    """In profile: bent forward from the hips, the big head out ahead of the chest, the long arms swinging, the legs
    folded like a goat's. It prances, plays its pipes with its head up, crouches with its horns down and a hoof scraping
    behind it, and leaps head first into the butt."""
    step = g.step
    hop = g.k(0.0, walk=(2.6 if g.passing else 0.0))
    crouch = g.k(0.0, 0.0, 0.0, ready=2.4, strike=0.0, walk=(0.8 if step else 0.0))
    lean = g.k(14.0, 12.0, 2.0, ready=34.0, strike=36.0, walk=18.0 + step * 2.0)
    hipx = cx - d * g.k(2.4, ready=4.0, strike=3.4)
    hipy = base - 15.2 - hop + crouch
    at = frame_at(hipx, hipy, d * lean, d)

    def leg(near):
        sw = (step if near else -step) * 3.8
        if g.ready:
            sw = 1.6 if near else -4.0
        if g.strike:
            sw = 4.0 if near else -5.6
        off = 0.0 if near else 1.8
        lift = 2.0 if (g.walking and sw > 0) else 0.0
        if g.strike and near:
            lift = 3.0
        hx_ = hipx + d * (-0.6 + off)
        knee = (hx_ + d * (3.4 + sw * 0.45), base - 10.0 - lift * 0.5 - hop)
        hock = (hx_ + d * (-2.6 + sw * 0.9), base - 5.8 - lift - hop)
        fet = (hx_ + d * (-0.4 + sw), base - 2.2 - lift - hop)
        shag = [Limb([(hx_, hipy + 0.6), knee], [5.2, 3.6], cap0=True), Limb([knee, hock], [3.0, 2.0]), Limb([hock, fet], [1.8, 1.5]),
                Poly(lock(hx_ - d * 4.4, hipy + 1.4, -d * 2.4, 2.8, 1.9, 0.3)), Poly(lock(hx_ - d * 2.6, hipy + 4.4, -d * 2.0, 2.6, 1.8, 0.3)),
                Poly(lock(hock[0] - d * 1.6, hock[1] - 0.4, -d * 2.2, 1.0, 1.4, 0.3)), Poly(lock(fet[0] - d * 1.0, fet[1] - 0.6, -d * 2.0, 0.8, 1.2, 0.3))]
        _sat_hoof(draw, fet[0], fet[1] + 2.2, d, far=not near)
        _sat_fur(draw, shag, far=not near)
        if g.ready and not near:
            dust(draw, fet[0] - d * 1.4, base - 0.6, k=0.42, col=(232, 210, 170), rim=(170, 130, 90))

    pipes = g.idle and g.t == 2
    (shx, shy), = at([(1.4, -11.4)])

    def arm(near):
        sw = (-step if near else step) * 3.0
        off = 0.0 if near else 1.4
        s0 = (shx + d * off, shy)
        if pipes:
            (hx2, hy2), = at([(9.4, -17.0)])
            return s0, (shx + d * (4.0 + off), shy + 4.8), (hx2 - d * 1.4 + d * off * 0.4, hy2 + 3.4)
        if g.ready:
            return s0, (shx - d * (1.6 - off), shy + 5.0), (shx + d * (1.0 + off), shy + 9.6)
        if g.strike:
            return s0, (shx - d * (4.6 - off), shy + 2.6), (shx - d * (9.0 - off), shy + 3.4)
        return s0, (shx + d * (1.6 + off + sw * 0.35), shy + 6.4), (shx + d * (3.6 + off + sw), shy + 12.0 + abs(sw) * 0.3)

    a = arm(False)
    _sat_arm(draw, *a, far=True)
    leg(False)
    # the tail: a short tuft, up off the rump
    wag = g.k(0.0, 1.0, -1.0, ready=1.6, strike=-1.4, walk=step * 1.2)
    (tx, ty), = at([(-5.6, -1.4)])
    mass(draw, [Poly(lock(tx, ty, -d * (4.4 - wag), -5.4, 2.4, 0.3)), Poly(lock(tx - d * 0.6, ty + 0.8, -d * 5.4, -2.2 - wag, 2.0, 0.3))], SAT_FUR, sh=None,
         hi=(0.6, 0.6), hi_tone=SAT_FUR_LT, line_col=SAT_INK, lw=0.9)
    trunk = [Poly(at(oval(0.6, -6.6, 5.2, 7.0))), Poly(at(oval(3.0, -4.0, 3.8, 3.8)))]
    ridge = [(Poly(at([(-6.0, -13.0), (-2.6, -13.0), (-4.0, -1.0), (-6.0, -1.0)])), SAT_HAIR)]
    _sat_skin(draw, trunk, sh=(1.6, 1.2), patches=ridge)
    if not pipes:
        (px, py), = at([(1.6, -0.8)])
        _sat_pipes(draw, px, py, -d * 10.0 + d * lean * 0.4, 0.9)
    leg(True)
    # the head, out ahead of the shoulders: up and back to pipe, down with the horns forward to butt
    (hx, hy), = at([(5.0 + g.k(0.0, ready=1.0, strike=2.0), -18.0 + g.k(0.0, 0.0, -0.6, ready=2.6, strike=2.4))])
    tilt = g.k(6.0, 2.0, -22.0, ready=34.0, strike=30.0, walk=8.0 + step * 2.0) - lean * 0.5
    k = SAT_K * g.k(1.0, strike=1.06)
    hat = _sat_head_side(draw, g, hx, hy, d, tilt, k, grin=g.k(1.0, 1.4, 0.0, ready=0.6, strike=1.4), pipes=pipes, glare=g.k(1.0, ready=1.6, strike=1.6))
    if pipes:
        (px, py), = hat([(7.6, 3.6)])
        _sat_pipes(draw, px, py, -d * 80.0, 1.0)
        for (u, v, kk) in ((6.0, -11.0, 1.0), (10.0, -16.0, 0.85)):
            _sat_note(draw, hx + d * u, hy + v, kk)
    a = arm(True)
    _sat_arm(draw, *a)
    if g.strike:
        (bx_, by_), = hat([(5.0, -7.4)])
        burst(draw, bx_ + d * 1.6, by_, 3.4, SAT_HORN, points=6, rot=0.0 if d > 0 else 180.0, rim=SAT_HORN_INK, fat=1.3)


def draw_mob_satyr(draw, ox, oy, direction, frame):
    d, back, base, cx, _ = _setup(ox, oy, direction, frame, bob=STILL)
    g = Gait(frame)
    if d:
        _satyr_side(draw, g, cx, base, d)
    else:
        _satyr_front(draw, g, cx, base, back)


# ===================================================================
# STYMPHALIAN BIRD -- the fallen temples' mob: a crane of bronze, long dark legs and an S of a neck,
# a big helmed head with a blade of a beak and a red eye burning under a bronze brow, a crest of blade
# feathers, wings like fans of knives, an old arrow still in its breast
# ===================================================================

# Quick and light, and it looses its feathers like darts from a few cells off. A crane's build, which no
# bird of the roster has (the Hawk is a round slate falcon, the Raptor an eagle, the Griffin four-legged
# and gold, the Harpy a girl in purple feathers): a body carried high on thin dark legs, an S of a neck,
# a head that is mostly beak. And made of metal, which is said three ways: every feather is a knife, one
# straight edge and one curved, drawn singly and never as a soft mass; every tone is flat and hard-edged,
# a pale edge along the top of each blade and of each plate where the light catches it; and the shadow
# side is not a darker brown but verdigris, the Colossus's green. The blades are dark bronze and dark
# copper by turns, far darker than the gravel, the plates (the breast, the wing's arm, the head) the
# Colossus's bronze, the pale edges nearly white. A chibi of the bird (2026-12-10, `mob_kit`): its head a
# size up (`STY_K`) and helmed, **its red eye burning in a halo under a bronze brow drawn down in a
# scowl**, the beak a long blade that opens; fewer, bigger knives in each wing; **one of Heracles's
# arrows still stuck in its breast**, red-fletched. It stalks, high-stepping, its head bobbing; for idle it
# cocks its head, then screeches with its neck up and its crest fanned; it rears with both wings flung up
# and open, every knife bristling, and whips its near wing forward to throw one (the game draws it).
STY = (214, 140, 56)
STY_DK = (110, 64, 44)
STY_CU = (150, 64, 50)
STY_HI = (255, 240, 180)
STY_VERD = (62, 168, 146)
STY_VERD_DK = (34, 106, 100)
STY_INK = (44, 30, 38)
STY_LEG = (56, 48, 66)
STY_BEAK = (252, 222, 128)
STY_BEAK_DK = (196, 146, 60)
STY_EYE = (255, 54, 40)
STY_EYE_HOT = (255, 214, 160)
STY_MOUTH = (120, 30, 40)
STY_ARROW = (96, 70, 56)
STY_FLETCH = (232, 52, 52)
STY_FLETCH_LT = (255, 236, 226)
STY_K = 1.3         # the head a size up: it is read by its beak, its crest and its burning eye


def _sty_blade(draw, root, tip, w, col=STY_DK, far=False):
    """A feather that is a knife, from `root` to its point at `tip`, `w` across: a straight spine along its upper side
    with the light on it, a curved edge below, verdigris at its root. A far one is one flat dark tone."""
    dx, dy = tip[0] - root[0], tip[1] - root[1]
    ln = math.hypot(dx, dy) or 1.0
    c, sn = dx / ln, dy / ln
    flip = (1.0 if c > 0 else -1.0) if abs(c) > 0.2 else (-1.0 if sn > 0 else 1.0)

    def put(pts):
        return Poly(xform(pts, root[0], root[1], math.degrees(math.atan2(dy, dx)), 1.0, flip))

    blade = put([(0.0, -0.5 * w), (0.6 * ln, -0.46 * w), (ln, 0.0), (0.74 * ln, 0.42 * w), (0.34 * ln, 0.62 * w), (0.0, 0.5 * w)])
    if far:
        mass(draw, blade, shade(col, 1.4), sh=None, hi=None, line_col=STY_INK, lw=0.8)
        return
    edge = put([(0.14 * ln, -0.5 * w), (0.6 * ln, -0.46 * w), (ln, 0.0), (0.6 * ln, -0.06 * w), (0.14 * ln, -0.14 * w)])
    green = put([(-1.0, -0.6 * w), (0.24 * ln, -0.6 * w), (0.32 * ln, 0.7 * w), (-1.0, 0.7 * w)])
    mass(draw, blade, col, patches=[(green, STY_VERD), (edge, STY_HI)], sh=None, hi=None, line_col=STY_INK, lw=0.9)


def _sty_plate(draw, shapes, col=STY, sh=(1.8, 1.8), patches=(), lw=1.2, gloss=None):
    """A plate of it: flat bronze, the pale edge where the light catches, verdigris in its shadow."""
    mass(draw, shapes, col, patches=patches, sh=sh, tone=STY_VERD, hi=(1.0, 1.0), hi_tone=STY_HI, line_col=STY_INK, lw=lw, gloss=gloss)


def _sty_eye(draw, x, y, s, k=1.0, flare=1.0):
    """The red eye burning in its dark socket with a halo, under a brow plate drawn down toward the beak (`s` the eye's
    outer side)."""
    glow(draw, x, y, 3.0 * k * flare, STY_EYE, 0.7)
    Ell(x, y, 1.8 * k, 1.7 * k).draw(draw, fill=STY_INK)
    Ell(x, y, 1.3 * k, 1.2 * k).draw(draw, fill=STY_EYE)
    Ell(x - 0.3 * k, y - 0.3 * k, 0.55 * k, 0.5 * k).draw(draw, fill=STY_EYE_HOT)
    brow(draw, x + s * 2.4 * k, y - 2.6 * k, x - s * 2.4 * k, y - 0.8 * k, 1.1 * k, 0.5 * k, STY_INK)


def _sty_leg(draw, hip, knee, foot, toes, far=False):
    """A long thin leg, bent back at the ankle, its toes clawed: each of `toes` is where one ends from the foot."""
    col = shade(STY_LEG, 0.7) if far else STY_LEG
    shapes = [Limb([hip, knee, foot], [1.3, 1.05, 1.0], cap0=True), Ell(knee[0], knee[1], 1.55, 1.45)]
    for (tx, ty) in toes:
        shapes.append(Limb([foot, (foot[0] + tx, foot[1] + ty)], [1.05, 0.55]))
    mass(draw, shapes, col, sh=None, hi=(0.5, 0.5), hi_tone=lit(STY_LEG, 1.4), line_col=STY_INK, lw=0.7)


def _sty_neck(draw, pts, widths):
    """Its neck, jointed: bronze rings, a dark green band across it at each joint."""
    limb = Limb(pts, widths, cap=False)
    mass(draw, limb, STY, sh=(1.0, 1.0), tone=STY_VERD, hi=(0.8, 0.8), hi_tone=STY_HI, line_col=STY_INK, lw=1.0)

    def bands(layer):
        for i in range(1, len(pts) - 1):
            (ax, ay), (bx, by), (x, y) = pts[i - 1], pts[i + 1], pts[i]
            ln = math.hypot(bx - ax, by - ay) or 1.0
            nx, ny = -(by - ay) / ln * 4.0, (bx - ax) / ln * 4.0
            stroke(layer, [(x - nx, y - ny), (x + nx, y + ny)], 1.1, STY_VERD_DK)

    clipped(draw, limb, bands)


def _sty_arrow(draw, root, ang, ln=7.0, k=1.0):
    """Heracles's arrow, still stuck in it: a dark shaft out of the bronze at `root` along `ang`, red fletching at its end."""
    a = math.radians(ang)
    ca, sa = math.cos(a), math.sin(a)
    end = (root[0] + ca * ln * k, root[1] + sa * ln * k)
    stroke(draw, [root, end], 1.5, STY_INK)
    stroke(draw, [root, end], 0.8, STY_ARROW)
    nx, ny = -sa, ca
    for s in (-1, 1):
        f = [(end[0] - ca * 3.2 * k, end[1] - sa * 3.2 * k), (end[0] + nx * s * 2.0 * k - ca * 0.6 * k, end[1] + ny * s * 2.0 * k - sa * 0.6 * k),
             (end[0] + nx * s * 1.4 * k + ca * 0.6 * k, end[1] + ny * s * 1.4 * k + sa * 0.6 * k), (end[0], end[1])]
        mass(draw, Poly(f), STY_FLETCH if s > 0 else STY_FLETCH_LT, sh=None, hi=None, line_col=STY_INK, lw=0.6)
    Ell(root[0], root[1], 1.1, 0.9).draw(draw, fill=STY_INK)


def _sty_head_side(draw, hx, hy, d, tilt, k, gape=0.0, flare=1.0, crest=0.0):
    """The head in profile about (hx, hy), facing `d`: the crest's three blades swept back (fanned up by `crest`), the
    helmed skull, the beak a long blade whose lower half opens on its hinge (`gape`), the eye burning under its brow."""
    at = frame_at(hx, hy, d * tilt, d, k)
    for (u, v, col) in ((-8.8, -2.6 - crest * 3.0, STY_DK), (-9.4, 1.6 - crest * 4.4, STY_CU), (-7.8, -6.8 - crest * 1.6, STY_DK)):
        _sty_blade(draw, at([(-0.6, -2.4)])[0], at([(u, v)])[0], 2.8 * k, col)
    hinge = (2.0, 1.2)
    a = math.radians(gape * 26.0)
    c, s = math.cos(a), math.sin(a)

    def turn(pts):
        return [(hinge[0] + (u - hinge[0]) * c - (v - hinge[1]) * s, hinge[1] + (u - hinge[0]) * s + (v - hinge[1]) * c) for (u, v) in pts]

    if gape > 0.1:
        Poly(at([(2.0, 0.8), (10.0, 1.4)] + turn([(9.6, 1.8), (2.0, 2.0)]))).draw(draw, fill=STY_MOUTH)
    lower = Poly(at(turn([(2.0, 1.0), (11.4, 1.6), (10.8, 2.6), (2.4, 3.0)])))
    mass(draw, lower, STY_BEAK_DK, sh=None, hi=None, line_col=STY_INK, lw=0.8)
    upper = Poly(at([(2.0, -2.4), (7.6, -1.6), (12.8, 1.0), (12.0, 1.6), (2.0, 1.2)]))
    mass(draw, upper, STY_BEAK, patches=[(Poly(at([(2.0, -2.4), (7.6, -1.6), (12.8, 1.0), (6.6, -0.4), (2.0, -1.0)])), (255, 252, 226))], sh=(0.0, 0.8),
         tone=STY_BEAK_DK, hi=None, line_col=STY_INK, lw=0.9)
    skull = Poly(at(spline([(-4.2, 0.6), (-3.6, -3.2), (0.0, -4.4), (3.6, -3.0), (4.4, 0.4), (2.4, 3.2), (-1.6, 3.6)], n=3)))
    _sty_plate(draw, skull, sh=(1.1, 1.0), lw=1.1)
    (ex, ey), = at([(1.6, -0.6)])
    _sty_eye(draw, ex, ey, -d, k * 0.9, flare)
    return at


def _sty_wing_side(draw, at, shoulder, wrist, blades, far=False, lose=-1):
    """A wing in the body's frame: the arm's plate from the shoulder to the wrist, and its knives fanned from along it,
    each (t along the arm, u, v of its point, colour); `lose` is the knife that has just been thrown, gone."""
    (sx, sy), (wx, wy) = shoulder, wrist
    for i, (t, u, v, col) in enumerate(blades):
        if i == lose:
            continue
        r = (sx + (wx - sx) * t, sy + (wy - sy) * t)
        _sty_blade(draw, at([r])[0], at([(u, v)])[0], 4.4, col, far=far)
    arm = Poly(at(Limb([shoulder, wrist], [3.2, 2.4], cap0=True).pts))
    if far:
        mass(draw, arm, shade(STY, 1.0), sh=None, hi=None, line_col=STY_INK, lw=1.0)
    else:
        _sty_plate(draw, arm, sh=(1.0, 1.0), lw=1.1)


# the near wing's knives in profile, by pose: (t along the arm, u, v of its point, colour), the bird facing +u
_STY_FOLD = ((0.1, -16.0, 4.6, STY_CU), (0.4, -18.4, 2.0, STY_DK), (0.7, -18.6, -1.0, STY_CU), (0.95, -17.0, -4.2, STY_DK))
_STY_OPEN = ((0.1, -15.4, -5.6, STY_CU), (0.4, -13.6, -13.2, STY_DK), (0.7, -8.6, -19.4, STY_CU), (0.95, -2.0, -22.0, STY_DK))
_STY_THROW = ((0.1, -12.4, 3.0, STY_CU), (0.4, -9.6, -3.4, STY_DK), (0.7, -3.6, -8.4, STY_CU), (0.95, 5.4, -10.4, STY_DK))


def _sty_mix(a, b, t):
    return tuple((p[0], p[1] + (q[1] - p[1]) * t, p[2] + (q[2] - p[2]) * t, p[3]) for p, q in zip(a, b))


def _stymphalian_side(draw, g, cx, base, d):
    """Stalking in profile: the body carried level and high on its legs, the neck an S over it, the head bobbing forward
    on one stride and back on the other, the near wing's arm along its side with the knives fanned out behind, the far
    wing's points over its back. It screeches with its neck up, rears with both wings flung open, and whips the near one
    forward to throw a knife."""
    step = g.step
    sink = g.k(0.0, walk=(-1.0 if g.passing else 0.6), ready=1.2, strike=0.4)
    lean = g.k(-6.0, -4.0, -10.0, ready=-14.0, strike=10.0, walk=-4.0 + step * 2.0)
    bx = cx - d * g.k(2.2, ready=3.4, strike=1.0)
    by = base - 20.8 + sink
    at = frame_at(bx, by, d * lean, d)
    flare = g.k(1.0, 1.1, 1.5, ready=1.5, strike=1.3)

    def leg(near):
        sw = (step if near else -step) * 3.6
        off = 0.0 if near else 1.8
        lift = 3.4 if (g.walking and sw > 0) else 0.0
        if g.ready:
            sw = -1.2 if near else 1.6
        if g.strike:
            sw = 3.2 if near else -2.8
        (hx, hy), = at([(-0.4 + off * 0.5, 4.0)])
        knee = (bx + d * (-2.2 + off + sw * 0.2 + lift * 0.8), base - 9.4 - lift * 1.1)
        foot = (bx + d * (0.6 + off + sw), base - 1.0 - lift)
        _sty_leg(draw, (hx, hy), knee, foot, [(d * 3.6, 0.4), (d * 2.6, -1.0), (-d * 1.9, 0.4)] if not lift else [(d * 2.6, 2.0), (d * 1.6, 2.6)],
                 far=not near)

    # the far wing's points over the back
    far_open = g.k(0.35, 0.35, 0.7, ready=1.0, strike=0.5, walk=0.3 + abs(step) * 0.2)
    far_bl = _sty_mix(_STY_FOLD, _STY_OPEN, far_open)
    _sty_wing_side(draw, at, (1.6, -4.0), (-5.6, -7.0), [(t, u + 2.6, v - 2.4, c) for (t, u, v, c) in far_bl], far=True)
    leg(False)
    # the tail: three long knives back and down
    for (u, v, col) in ((-17.0, 5.6, STY_DK), (-18.6, 1.6, STY_CU), (-16.6, -2.4, STY_DK)):
        _sty_blade(draw, at([(-6.4, 0.0)])[0], at([(u, v - step * 0.6)])[0], 3.4, col)
    # the neck, from the breast up and round to the back of the head; drawn back to rear, thrust out to throw
    hu = g.k(8.0, 9.0, 5.6, ready=4.0, strike=8.6, walk=7.6 + step * 2.4)
    hv = g.k(-15.6, -15.0, -19.6, ready=-17.6, strike=-12.6, walk=-15.6 + abs(step) * 0.8)
    mid = (g.k(7.6, ready=6.6, strike=8.6, walk=7.6 + step * 0.8), g.k(-8.6, ready=-9.6, strike=-7.6))
    (n0,), (n1,), (n2,), (n3,) = at([(4.6, -2.6)]), at([mid]), at([(hu * 0.62, hv + 4.2)]), at([(hu - 1.2, hv + 1.4)])
    _sty_neck(draw, [n0, n1, n2, n3], [3.4, 2.6, 2.2, 2.0])
    leg(True)
    body = Poly(at(oval(0.0, 0.0, 8.8, 6.2, -8.0)))
    under = Poly(at([(-12.0, 1.6), (-2.0, 3.4), (9.0, 0.8), (9.0, 9.0), (-12.0, 9.0)]))
    scales = []
    for (u, v) in ((3.6, -2.4), (6.4, -0.2), (3.0, 1.6), (0.2, -0.6)):
        scales.append((Poly(at(_bez((u - 1.8, v), (u, v + 1.8), (u + 1.8, v), 5) + _bez((u + 1.8, v + 0.7), (u, v + 2.3), (u - 1.8, v + 0.7), 5))), STY_DK))
    (gx, gy), = at([(-2.0, -3.6)])
    _sty_plate(draw, body, patches=[(under, STY_DK)] + scales, gloss=(gx, gy, 2.6, 1.0))
    # Heracles's arrow in its breast, angled back and up out of it
    (ax, ay), = at([(4.4, -1.6)])
    _sty_arrow(draw, (ax, ay), -150.0 if d > 0 else -30.0, 7.4)
    # the head: up and back to screech, cocked at idle's first step, out at the throw
    tilt = g.k(0.0, 12.0, -30.0, ready=-12.0, strike=10.0, walk=step * 4.0) + lean
    (hx, hy), = at([(hu, hv)])
    _sty_head_side(draw, hx, hy, d, tilt, STY_K, gape=g.k(0.0, 0.0, 1.2, ready=0.8, strike=0.6), flare=flare, crest=g.k(0.0, 0.2, 1.0, ready=1.0, strike=0.4))
    # the near wing: folded along the side, flung up open, whipped forward
    if g.strike:
        bl, lose = _STY_THROW, 3
        shoulder, wrist = (2.4, -4.2), (6.4, -8.4)
    else:
        op = g.k(0.3, 0.3, 0.65, ready=1.0, walk=0.25 + abs(step) * 0.15)
        bl, lose = _sty_mix(_STY_FOLD, _STY_OPEN, op), -1
        shoulder, wrist = (2.0, -3.6), (-4.6 + op * 2.0, -6.8 - op * 6.0)
    _sty_wing_side(draw, at, shoulder, wrist, bl, lose=lose)
    if g.strike:
        (fx, fy), = at([(13.0, -10.6)])
        burst(draw, fx, fy, 3.2, STY_HI, points=6, rot=0.0, rim=STY_DK, fat=1.3)


def _sty_wing_front(draw, cx, by, s, spread, fwd=0.0, far=False):
    """A wing head-on or from behind, on side `s`: the arm out from the shoulder to the wrist, five knives hanging and
    fanning from it; `spread` (0 to 1) flings it up and open, `fwd` sweeps its tips forward and down (the throw)."""
    sh_ = (cx + s * 3.8, by - 4.0)
    wr = (cx + s * (10.4 + spread * 2.0 - fwd * 1.6), by - 6.4 - spread * 6.4 + fwd * 3.0)
    for i, col in enumerate((STY_CU, STY_DK, STY_CU, STY_DK)):
        t = 0.1 + i * 0.28
        r = (sh_[0] + (wr[0] - sh_[0]) * t, sh_[1] + (wr[1] - sh_[1]) * t)
        fold = (s * (1.6 + i * 2.0), 14.6 - i * 2.6)
        a = math.radians(-26.0 + i * 36.0)
        opn = (s * math.cos(a) * (11.4 - i * 0.6), -math.sin(a) * (11.4 - i * 0.6))
        u = fold[0] + (opn[0] - fold[0]) * spread
        v = fold[1] + (opn[1] - fold[1]) * spread + fwd * 2.4
        _sty_blade(draw, r, (r[0] + u, r[1] + v), 4.2, col, far=far)
    arm = Limb([sh_, wr], [3.0, 2.3], cap0=True)
    if far:
        mass(draw, arm, shade(STY, 1.0), sh=None, hi=None, line_col=STY_INK, lw=1.0)
    else:
        _sty_plate(draw, arm, sh=(1.0, 1.0), lw=1.1)


def _stymphalian_front(draw, g, cx, base, back):
    """Head-on and from behind: a small upright body high on its legs, the wings held out from it half open, each an arm
    with five knives hanging from it, the head over it on its neck with the crest standing; head-on the beak comes down
    the neck toward the camera, the red eyes either side; from behind the tail's three knives hang over the legs."""
    step = g.step
    sink = g.k(0.0, walk=(-1.0 if g.passing else 0.6), ready=1.2, strike=0.4)
    by = base - 21.0 + sink
    sway = g.k(0.0, walk=step * 1.0)
    bx = cx + sway
    spread = g.k(0.3, 0.3, 0.6, ready=1.0, strike=0.3, walk=0.25 + abs(step) * 0.15)
    fwd = g.k(0.0, strike=1.0)
    flare = g.k(1.0, 1.1, 1.5, ready=1.5, strike=1.3)
    for s in (-1, 1):
        lift = 3.0 if (g.walking and step * s > 0) else 0.0
        foot = (cx + s * 3.4, base - 1.2 - lift)
        toes = [(-2.4, 1.0), (0.0, 1.6), (2.4, 1.0)] if not back else [(-2.0, -0.3), (2.0, -0.3)]
        _sty_leg(draw, (cx + s * 2.6, by + 5.0), (cx + s * (3.0 + lift * 0.3), base - 9.6 - lift * 0.8), foot, toes)
    nod = g.k(0.0, 0.0, -3.0, ready=-1.0, strike=2.6, walk=abs(step) * 0.6)
    look = g.k(0.0, 1.6, 0.0)
    k = STY_K * g.k(1.0, strike=1.08)
    hx, hy = bx + look, by - 15.4 + nod
    neck = [(bx, by - 4.4), (bx + 0.3, by - 8.4), (bx + look * 0.6, by - 11.6), (hx, hy + 1.6)]
    body = Poly(oval(bx, by, 6.6, 7.4))

    def crest(cr):
        for (u, v, col) in ((-5.6 - cr * 1.6, -6.4 - cr * 0.6, STY_DK), (5.6 + cr * 1.6, -6.4 - cr * 0.6, STY_DK), (0.0, -8.6 - cr * 1.4, STY_CU)):
            _sty_blade(draw, (hx, hy - 2.4 * k), (hx + u * k, hy + v * k), 2.8 * k, col)

    cr = g.k(0.0, 0.2, 1.0, ready=1.0, strike=0.4)
    if back:
        _sty_plate(draw, body, patches=[(Poly([(bx - 0.8, by - 8.0), (bx + 0.8, by - 8.0), (bx + 0.8, by + 8.0), (bx - 0.8, by + 8.0)]), STY_DK)])
        for (u, v, col) in ((-4.8, 13.6, STY_DK), (4.8, 13.6, STY_DK), (0.0, 15.4 - step * 0.6, STY_CU)):
            _sty_blade(draw, (bx, by + 3.6), (bx + u, by + v), 3.4, col)
        for s in (-1, 1):
            _sty_wing_front(draw, bx, by, s, spread, fwd)
        _sty_neck(draw, neck, [3.0, 2.4, 2.2, 2.2])
        _sty_plate(draw, Poly(oval(hx, hy, 4.2 * k, 3.8 * k)), sh=(1.0, 1.0), lw=1.1)
        crest(cr)
        if g.strike:
            burst(draw, bx, by - 30.0, 3.2, STY_HI, points=6, rot=-90.0, rim=STY_DK, fat=1.3)
        return
    for s in (-1, 1):
        _sty_wing_front(draw, bx, by, s, spread, fwd)
    under = Poly([(bx - 9.0, by + 2.0), (bx, by + 3.6), (bx + 9.0, by + 2.0), (bx + 9.0, by + 9.0), (bx - 9.0, by + 9.0)])
    scales = []
    for (u, v) in ((-2.6, -2.0), (2.6, -2.0), (0.0, 0.6), (-3.6, 1.8), (3.6, 1.8)):
        scales.append((Poly(_bez((bx + u - 1.8, by + v), (bx + u, by + v + 1.8), (bx + u + 1.8, by + v), 5) +
                            _bez((bx + u + 1.8, by + v + 0.7), (bx + u, by + v + 2.3), (bx + u - 1.8, by + v + 0.7), 5)), STY_DK))
    _sty_plate(draw, body, patches=[(under, STY_DK)] + scales, gloss=(bx - 2.4, by - 4.0, 2.2, 1.0))
    _sty_arrow(draw, (bx - 3.4, by - 1.0), -130.0, 6.8)
    _sty_neck(draw, neck, [3.0, 2.4, 2.2, 2.2])
    crest(cr)
    _sty_plate(draw, Poly(oval(hx, hy, 4.6 * k, 4.0 * k)), sh=(1.0, 1.0), lw=1.1)
    for s in (-1, 1):
        _sty_eye(draw, hx + s * 2.8 * k, hy - 0.2 * k, s, 0.95 * k, flare)
    # the beak, down the neck toward the camera, its ridge catching the light; opening to screech
    gape = g.k(0.0, 0.0, 1.0, ready=0.7, strike=0.5)
    tip = (hx + step * 1.2, hy + 9.6 * k * 0.8)
    if gape > 0.1:
        Poly([(hx - 1.6 * k, hy + 1.6 * k), (hx + 1.6 * k, hy + 1.6 * k), (tip[0] + gape * 1.6, tip[1] - 1.0), (tip[0] - gape * 1.6, tip[1] - 1.0)]).draw(
            draw, fill=STY_MOUTH)
    for s in ((-1, 1) if gape > 0.1 else (0,)):
        off = s * gape * 1.4
        beak = Poly([(hx - 2.0 * k + off, hy + 0.6 * k), (hx + off, hy - 0.6 * k), (hx + 2.0 * k + off, hy + 0.6 * k), (tip[0] + 0.6 + off * 1.6, tip[1] - 2.0),
                     (tip[0] + off * 1.6, tip[1]), (tip[0] - 0.6 + off * 1.6, tip[1] - 2.0)])
        mass(draw, beak, STY_BEAK, patches=[(Poly([(hx + off, hy - 0.6 * k), (hx + 2.0 * k + off, hy + 0.6 * k), (tip[0] + 0.6 + off * 1.6, tip[1] - 2.0),
                                                  (tip[0] + off * 1.6, tip[1])]), STY_BEAK_DK)], sh=None, hi=None, line_col=STY_INK, lw=0.8)
    if g.strike:
        burst(draw, bx, by + 6.0, 3.4, STY_HI, points=6, rot=90.0, rim=STY_DK, fat=1.3)


def draw_mob_stymphalian(draw, ox, oy, direction, frame):
    d, back, base, cx, _ = _setup(ox, oy, direction, frame, bob=STILL)
    g = Gait(frame)
    if d:
        _stymphalian_side(draw, g, cx, base, d)
    else:
        _stymphalian_front(draw, g, cx, base, back)


# ===================================================================
# BRONZE BULL -- the cypress hills' mob: a bull that was forged, plates of bronze riveted along seams
# gone green, a furnace alight in its eyes, its nostrils, its mouth and a grate on its flank, horns
# swept forward, a ring of gold through its nose
# ===================================================================

# Slow and heavy, and its breath is a furnace: as long as its tile in profile and as wide as it head-on,
# the shoulder the highest thing on it, the head hung low before it. Four legs, and plainly metal, where
# the roster's Minotaur is a brown man with a bull's head: nothing on it is fur. It is built of a few big
# plates (the shoulder, the barrel, the haunch, the brow), each seam between two of them a dark joint in a
# band of verdigris with pale rivets along it, and every plate has three flat tones: brass where it faces
# the sky, bronze down its side, dark under it. The bronze is darker than the Colossus's trim, since the
# hills' gravel is a mid brown and a mid-brown bull on it would be a shape and no more. What is seen first
# is what is alight: the eyes, the nostrils, the mouth, orange with a hot yellow core, and the grey smoke
# curling off its nose. A chibi of a bronze bull (2026-12-10, `mob_kit`): its head a size up (`BULL_K`)
# with a brass brow plate drawn down in a V over **eyes of fire burning in a halo**, a deep square muzzle,
# **a gold ring through its nose**, horns that sweep out and forward; **a round furnace grate on its
# flank**, glowing. It plods in diagonal pairs, swaying; for idle it snorts smoke, then throws its head up
# and bellows a plume of it; it lowers its head and paws with fire welling in its jaws, and lunges with
# them wide on a gout of flame (the game draws the breath).
BULL = (160, 96, 46)
BULL_LT = (228, 164, 72)
BULL_HI = (255, 236, 160)
BULL_DK = (106, 64, 48)
BULL_FAR = (128, 76, 44)
BULL_INK = (58, 34, 38)
BULL_VERD = (70, 170, 150)
BULL_HORN = (252, 228, 150)
BULL_HORN_DK = (198, 160, 90)
BULL_HOOF = (52, 42, 58)
BULL_FIRE = (255, 120, 30)
BULL_HOT = (255, 238, 128)
BULL_CORE = (255, 252, 214)
BULL_GOLD = (255, 214, 80)
BULL_GOLD_DK = (186, 128, 30)
BULL_SMOKE = (206, 204, 218)
BULL_SMOKE_LINE = (118, 114, 142)
BULL_K = 1.26       # the head a size up: a bull is read by its horns and its face of fire


def _bull_plate(draw, shapes, far=False, patches=(), sh=(1.8, 1.6), lw=1.3, gloss=None):
    """A mass of bronze plate: brass on its lit rim, a dark shadow band, lined in a dark brown."""
    mass(draw, shapes, BULL_FAR if far else BULL, patches=patches, sh=sh, tone=BULL_DK, hi=None if far else (1.2, 1.2), hi_tone=BULL_LT,
         line_col=BULL_INK, lw=lw, gloss=gloss)


def _bull_seam(draw, pts, rivets=True):
    """A seam between two plates: a band of verdigris, a dark joint down it, pale rivets beside it."""
    stroke(draw, pts, 2.4, BULL_VERD)
    stroke(draw, pts, 0.9, BULL_INK)
    if rivets:
        for i in range(1, len(pts) - 1, 2):
            (x, y) = pts[i]
            Ell(x + 1.9, y + 0.3, 0.95, 0.95).draw(draw, fill=BULL_INK)
            Ell(x + 1.7, y + 0.1, 0.75, 0.75).draw(draw, fill=BULL_HI)


def _bull_fire(draw, pts, k=0.5, halo=0.0):
    """Something alight: `pts` in orange, dark round it, its hot core the same shape smaller; a halo round it."""
    cx_ = sum(x for (x, _) in pts) / len(pts)
    cy_ = sum(y for (_, y) in pts) / len(pts)
    if halo > 0.0:
        glow(draw, cx_, cy_, halo, BULL_FIRE, 0.75)
    Poly([(cx_ + (x - cx_) * 1.3, cy_ + (y - cy_) * 1.5) for (x, y) in pts]).draw(draw, fill=BULL_INK)
    Poly(pts).draw(draw, fill=BULL_FIRE)
    Poly([(cx_ + (x - cx_) * k, cy_ + (y - cy_) * k) for (x, y) in pts]).draw(draw, fill=BULL_HOT)


def _bull_puffs(draw, puffs):
    """Smoke: loose round puffs, each apart from the next, pale and thinly lined."""
    for (x, y, r) in puffs:
        if r > 0.5:
            mass(draw, Ell(x, y, r, r * 0.92), BULL_SMOKE, sh=(0.5, 0.5), hi=None, line_col=BULL_SMOKE_LINE, lw=0.6)


def _bull_tail(draw, pts, sway=0.0, far=False):
    """Its tail: a jointed cable of bronze through `pts`, a flame for its tuft (there is a furnace in it)."""
    (ex, ey) = pts[-1]
    mass(draw, Limb(pts, 1.5, cap=False), BULL_DK, sh=None, hi=None, line_col=BULL_INK, lw=0.9)
    flame(draw, ex, ey + 3.0, 4.8, 7.6, colors=(BULL_FIRE, BULL_HOT, BULL_CORE), sway=sway * 0.3)


def _bull_horn(draw, pts, far=False, k=1.0):
    n = len(pts)
    widths = [(3.1 - 2.6 * (i / float(n - 1)) ** 1.4) * k for i in range(n)]
    mass(draw, Limb(pts, widths, cap=False), shade(BULL_HORN, 1.5) if far else BULL_HORN, sh=(0.9, 0.6), tone=BULL_HORN_DK, hi=None,
         line_col=BULL_INK, lw=0.9)


def _bull_leg(draw, top, foot, w, far=False, stamp=0.0):
    """A short thick leg from under the body to its hoof, whose sole is at `foot`: a pillar of plate, a brass band round
    its ankle, a dark hoof wider than the leg."""
    fx, fy = foot
    col = BULL_FAR if far else BULL
    band = Poly([(fx - w - 2.0, fy - 6.6), (fx + w + 2.0, fy - 6.6), (fx + w + 2.0, fy - 4.4), (fx - w - 2.0, fy - 4.4)])
    mass(draw, Limb([top, (fx, fy - 3.2)], [w + 0.5, w], cap=False), col, patches=[] if far else [(band, BULL_LT)], sh=(1.4, 0.0), tone=BULL_DK,
         hi=None, line_col=BULL_INK, lw=1.2)
    mass(draw, Poly([(fx - w - 0.3, fy - 4.0), (fx + w + 0.3, fy - 4.0), (fx + w + 1.0, fy), (fx - w - 1.0, fy)]), shade(BULL_HOOF, 0.6) if far else BULL_HOOF,
         sh=None, hi=None, line_col=BULL_INK, lw=0.8)


def _bull_grate(draw, x, y, r, flare=1.0):
    """The furnace's grate on its flank: a round hatch of brass, its bars dark across a glow of fire."""
    glow(draw, x, y, r * 1.6 * flare, BULL_FIRE, 0.55)
    mass(draw, Ell(x, y, r + 1.2, r + 1.0), BULL_LT, sh=(0.6, 0.6), tone=BULL, hi=None, line_col=BULL_INK, lw=0.9)
    Ell(x, y, r, r * 0.86).draw(draw, fill=BULL_FIRE)
    Ell(x - 0.3, y - 0.2, r * 0.6, r * 0.5).draw(draw, fill=BULL_HOT)
    for i in (-1, 0, 1):
        stroke(draw, [(x + i * r * 0.5, y - r * 0.8), (x + i * r * 0.5, y + r * 0.8)], 0.8, BULL_INK)


def _bull_ring(draw, x, y, k=1.0, swing=0.0):
    """The gold ring through its nose: hanging under the nostrils, swinging by `swing`."""
    ring = Poly(oval(x + swing * 0.8, y + 2.6 * k, 2.8 * k, 2.6 * k, 0.0, 20))
    hole = Poly(oval(x + swing * 0.8, y + 2.9 * k, 1.3 * k, 1.1 * k, 0.0, 16))
    layer = draw.sub()
    mass(layer, ring, BULL_GOLD, sh=(0.6, 0.6), tone=BULL_GOLD_DK, hi=(0.5, 0.5), hi_tone=(255, 246, 190), line_col=BULL_INK, lw=0.8)
    hole.draw(layer, fill=(0, 0, 0, 0))
    stroke(layer, hole.pts + hole.pts[:1], 0.6, BULL_INK)
    draw.merge(layer)


def _bull_head_side(draw, g, hx, hy, d, tilt, k, gape=0.0, flare=1.0, swing=0.0):
    """The head in profile, its jaw's hinge at (hx, hy), facing `d`: the deep skull with a brass brow plate over the eye's
    slot of fire, the square muzzle with its nostril alight and the gold ring under it, the lower jaw on the hinge (`gape`
    opens it on the furnace), the ear back, the horns from the crown sweeping out and forward."""
    up = frame_at(hx, hy, d * (tilt - gape * 10.0), d, k)
    low = frame_at(hx, hy, d * (tilt + gape * 22.0), d, k)
    _bull_horn(draw, up([(-0.6, -9.6), (2.0, -14.6), (6.6, -16.4)]), far=True, k=k)
    if gape > 0.1:
        Poly(up([(0.0, 0.6), (10.2, 1.6)]) + low([(9.6, 1.8), (0.0, 1.4)])).draw(draw, fill=BULL_INK)
        Poly(up([(1.6, 1.0), (9.0, 1.6)]) + low([(8.4, 1.6), (1.6, 1.2)])).draw(draw, fill=BULL_FIRE)
        Poly(up([(2.6, 1.2), (8.0, 1.6)]) + low([(7.6, 1.5), (2.6, 1.3)])).draw(draw, fill=BULL_HOT)
    jaw = Poly(low(spline([(-3.0, 0.8), (6.0, 1.6), (9.8, 1.6), (10.4, 3.6), (8.0, 5.6), (1.0, 5.6), (-3.4, 3.6)], n=3)))
    _bull_plate(draw, jaw, sh=(0.0, 1.4), lw=1.2)
    ear = Poly(up([(-3.6, -7.4), (-9.0, -8.6), (-8.2, -6.0), (-3.8, -4.8)]))
    _bull_plate(draw, ear, sh=(0.6, 0.6), lw=1.0)
    skull = [Poly(up(spline([(-4.6, 0.8), (-5.0, -5.6), (-1.6, -9.8), (4.6, -9.6), (8.0, -6.6), (10.6, -3.4), (11.6, 0.4), (10.8, 2.0), (4.0, 2.0)], n=3)))]
    brow = Poly(up([(-6.0, -12.0), (10.0, -12.0), (9.0, -6.0), (6.4, -4.6), (2.6, -4.6), (-1.0, -6.6), (-6.0, -6.6)]))
    seam = up([(-1.6, -9.2), (-2.4, -4.0), (-1.4, 1.4)])
    (gx, gy), = up([(1.6, -8.4)])
    _bull_plate(draw, skull, patches=[(brow, BULL_LT)], sh=(1.4, 1.4), gloss=(gx, gy, 2.4, 1.0))
    _bull_seam(draw, seam)
    # the eye of fire in its slot under the brow, the nostril alight, the ring
    _bull_fire(draw, up([(2.6, -4.0), (7.4, -4.8), (7.0, -2.6), (3.0, -2.2)]), halo=3.6 * flare)
    stroke(draw, up([(1.6, -5.0), (8.2, -6.0)]), 1.2, BULL_INK)
    _bull_fire(draw, up(oval(9.8, -1.2, 1.2, 0.9, 0.0, 10)), 0.5)
    if gape <= 0.1:
        stroke(draw, up([(1.0, 1.4), (6.0, 1.8), (10.4, 1.4)]), 1.0, BULL_INK)
        _bull_fire(draw, up([(4.6, 1.0), (9.0, 1.0), (9.0, 1.9), (4.6, 2.1)]), 0.45)
    (rx, ry), = up([(10.4, 0.2)])
    _bull_ring(draw, rx, ry, k * 0.9, swing * d)
    _bull_horn(draw, up([(0.2, -9.2), (3.0, -15.0), (7.8, -17.0)]), k=k)
    return up, low


def _bull_side(draw, g, cx, base, d):
    """Lumbering in profile: the shoulder's hump the highest point, the back falling to a smaller rump, the big head hung
    low and out before the chest, both horns swept forward; diagonal pairs of legs, a short step each, the body rocking.
    It snorts and bellows a plume of smoke, paws with its head down and fire in its jaws, and lunges on a gout of flame."""
    step = g.step
    rock = g.k(0.0, walk=step * 1.4, ready=-1.8, strike=2.0)
    sink = g.k(0.0, walk=(-0.8 if g.passing else 0.4), ready=0.8, strike=0.4)
    lean = g.k(0.0, 0.0, -3.0, ready=3.0, strike=4.0, walk=step * 1.2)
    bx = cx - d * g.k(2.6, ready=3.0, strike=2.4)
    by = base - 20.0 + sink
    at = frame_at(bx, by, d * lean, d)
    flare = g.k(1.0, 1.15, 1.4, ready=1.6, strike=1.6)

    def leg(u, phase, near):
        sw = (step * phase * (1.0 if near else -1.0) * 2.8) if g.walking else 0.0
        lift = 1.8 if sw > 0 else 0.0
        stamp = 3.0 if (g.ready and near and u > 0) else 0.0
        off, rise = (0.0, 0.0) if near else (2.8, 1.0)
        (x0, y0), = at([(u + off, 6.0)])
        x1 = bx + d * (u + off + sw + (1.4 if g.strike and u > 0 else 0.0))
        _bull_leg(draw, (x0, y0), (x1, base - rise - lift - stamp), 3.7, far=not near)
        if stamp:
            dust(draw, x1 + d * 1.6, base - 0.6, k=0.5, col=(226, 196, 150), rim=(160, 118, 80))

    leg(6.6, 1.0, False)
    leg(-11.0, -1.0, False)
    # the tail, a jointed cable of bronze ending in a spade, swinging
    sway = g.k(0.0, 1.0, -0.6, ready=1.6, strike=-1.0, walk=step * 1.2)
    _bull_tail(draw, _bez(at([(-16.8, -7.6)])[0], at([(-19.8, -4.0)])[0], at([(-18.6 + sway, 2.4)])[0], 5), -d * sway)
    leg(6.6, 1.0, True)
    leg(-11.0, -1.0, True)
    trunk = [Poly(at(oval(4.4, -4.6, 11.0, 12.4))), Poly(at(oval(-4.0, -1.6, 12.8, 10.2))), Poly(at(oval(-11.4, -1.4, 7.4, 9.8)))]
    top = Poly(at([(-26.0, -24.0), (26.0, -24.0), (26.0, -10.0)] + _bez((16.0, -11.0), (6.0, -16.0), (-4.0, -9.4), 6) + _bez((-4.0, -9.4), (-12.0, -7.0), (-26.0, -8.0), 6)[1:]))
    belly = Poly(at(_bez((-20.0, 4.2), (-4.0, 6.6), (12.0, 4.0), 8) + [(26.0, 4.0), (26.0, 20.0), (-26.0, 20.0)]))
    (gx, gy), = at([(2.0, -14.0)])
    _bull_plate(draw, trunk, patches=[(top, BULL_LT), (belly, BULL_DK)], sh=(2.0, 1.8), gloss=(gx, gy, 4.0, 1.4))
    _bull_seam(draw, at(_bez((1.0, -16.4), (-3.4, -4.0), (2.2, 8.6), 6)))
    (grx, gry), = at([(-4.4, -0.8)])
    _bull_grate(draw, grx, gry, 3.0, flare)
    # the smoke: puffs off the nostril at idle and as it paws; a plume thrown up as it bellows
    up, low = None, None
    hux = g.k(11.0, 11.2, 10.4, ready=10.6, strike=11.0)
    hvy = g.k(-2.4, -2.6, -8.6, ready=1.4, strike=0.0) + rock * 0.2
    tilt = g.k(14.0, 12.0, -26.0, ready=24.0, strike=12.0, walk=14.0 + step * 2.0) + lean
    gape = g.k(0.0, 0.0, 0.9, ready=0.35, strike=1.3)
    (hx, hy), = at([(hux, hvy)])
    up, low = _bull_head_side(draw, g, hx, hy, d, tilt, BULL_K, gape, flare, swing=g.k(0.0, 0.6, -0.6, walk=-step, strike=-1.0))
    (nx, ny), = up([(10.4, -1.4)])
    if g.idle:
        if g.t == 2:
            _bull_puffs(draw, [(nx + d * 0.6, ny - 4.0, 1.6), (nx - d * 0.6, ny - 8.6, 2.2), (nx + d * 0.8, ny - 13.6, 1.8)])
        else:
            _bull_puffs(draw, [(nx + d * 1.2, ny - 3.0, 1.4), (nx + d * 2.0, ny - 6.6, 1.8)])
    elif g.ready:
        _bull_puffs(draw, [(nx + d * 1.0, ny - 3.0, 1.3), (nx + d * 1.4, ny - 6.4, 1.6)])
    elif not g.strike:
        rise = (0.0, 1.4, 0.0, 2.6)[g.frame]
        _bull_puffs(draw, [(nx + d * 0.8, ny - 3.0 - rise * 0.5, 1.2), (nx - d * 0.4, ny - 6.6 - rise, 1.6)])
    if g.strike:
        (fx, fy), = up([(11.0, 2.6)])
        burst(draw, fx, fy, 3.2, BULL_HOT, points=7, rot=0.0 if d > 0 else 180.0, rim=BULL_FIRE, fat=1.4)


def _bull_face(draw, g, hx, hy, k, gape=0.0, flare=1.0, swing=0.0, look=0.0):
    """The head coming at the camera, a size up: the horns out and forward over the shoulders, the brass brow plate
    drawn down in a V over two slots of fire, the long square muzzle with its nostrils alight and the gold ring under
    them, the mouth's slot glowing (`gape` opens the jaw on the furnace)."""
    def H(u, v):
        return (hx + u * k, hy + v * k)

    def P(pts):
        return Poly([H(u, v) for (u, v) in pts])

    for s in (-1, 1):
        _bull_horn(draw, [H(s * 6.8, -8.6), H(s * 15.4, -10.0), H(s * 17.4, -15.4), H(s * 13.6, -19.0)], k=k)
        ear = P([(s * 7.4, -6.6), (s * 13.6, -5.2), (s * 12.8, -2.4), (s * 7.6, -3.2)])
        _bull_plate(draw, ear, sh=(0.6, 0.6), lw=1.0)
    jl = gape * 3.6
    if gape > 0.1:
        P([(-6.0, 7.2), (6.0, 7.2), (6.4, 10.6 + jl), (-6.4, 10.6 + jl)]).draw(draw, fill=BULL_INK)
        P([(-4.8, 8.0), (4.8, 8.0), (5.0, 10.0 + jl), (-5.0, 10.0 + jl)]).draw(draw, fill=BULL_FIRE)
        P([(-3.0, 8.4), (3.0, 8.4), (3.2, 9.4 + jl), (-3.2, 9.4 + jl)]).draw(draw, fill=BULL_HOT)
        _bull_plate(draw, P(spline([(-6.6, 9.8 + jl), (6.6, 9.8 + jl), (5.6, 13.0 + jl), (0.0, 14.0 + jl), (-5.6, 13.0 + jl)], n=3)), sh=(0.0, 1.2), lw=1.1)
    skull = P(spline([(-8.6, -8.4), (0.0, -10.4), (8.6, -8.4), (9.4, -2.0), (7.6, 4.0), (7.4, 9.0), (4.6, 11.6), (0.0, 12.2), (-4.6, 11.6), (-7.4, 9.0),
                      (-7.6, 4.0), (-9.4, -2.0)], n=3))
    brow = P([(-12.0, -12.0), (12.0, -12.0), (12.0, -3.0), (5.0, -2.4), (0.0, 0.6), (-5.0, -2.4), (-12.0, -3.0)])
    muzzle = P([(-12.0, 4.6), (12.0, 4.6), (12.0, 16.0), (-12.0, 16.0)])
    _bull_plate(draw, skull, patches=[(brow, BULL_LT), (muzzle, BULL_LT)], sh=(1.6, 1.6), gloss=H(-3.6, -7.4) + (2.4, 1.0))
    for s in (-1, 1):
        _bull_fire(draw, [H(s * 1.8 + look, -1.4), H(s * 7.0 + look, -2.8), H(s * 6.6, 0.0), H(s * 2.2, 0.8)], halo=3.6 * flare * k)
    stroke(draw, [H(-8.4, -3.4), H(-4.6, -2.6), H(0.0, 0.2), H(4.6, -2.6), H(8.4, -3.4)], 1.3, BULL_INK)
    for s in (-1, 1):
        _bull_fire(draw, [(x, y) for (x, y) in Poly(oval(0.0, 0.0, 1.5, 1.2, 0.0, 10)).shift(*H(s * 2.8, 8.4)).pts], 0.5)
    if gape <= 0.1:
        stroke(draw, [H(-5.4, 10.6), H(0.0, 11.2), H(5.4, 10.6)], 1.0, BULL_INK)
    _bull_ring(draw, *H(0.0, 9.4), k=k * 0.9, swing=swing)


def _bull_front(draw, g, cx, base):
    step = g.step
    sway = g.k(0.0, walk=step * 1.4)
    sink = g.k(0.0, walk=(-0.8 if g.passing else 0.4), ready=0.8, strike=0.4)
    bx = cx + sway * 0.6
    by = base - 20.0 + sink
    flare = g.k(1.0, 1.15, 1.4, ready=1.6, strike=1.6)
    # the rump beyond, darker, and the hind legs under it
    mass(draw, Poly(oval(bx, by - 9.8, 14.4, 8.4)), BULL_FAR, sh=(1.4, 1.2), tone=BULL_DK, hi=None, line_col=BULL_INK, lw=1.2)
    for s in (-1, 1):
        lift = 1.4 if (g.walking and step * s < 0) else 0.0
        _bull_leg(draw, (bx + s * 7.6, by + 8.0), (cx + s * 7.6, base - 1.2 - lift), 3.0, far=True)
    # the shoulders' hump as wide as the tile, the forelegs out at its sides
    trunk = [Poly(oval(bx, by - 5.6, 21.0, 11.6)), Poly(oval(bx, by + 1.6, 17.4, 9.4))]
    top = Poly(_bez((bx - 26.0, by - 6.4), (bx, by - 14.0), (bx + 26.0, by - 6.4), 10) + [(bx + 26.0, by - 24.0), (bx - 26.0, by - 24.0)])
    _bull_plate(draw, trunk, patches=[(top, BULL_LT)], sh=(2.0, 1.8), gloss=(bx - 9.0, by - 12.0, 3.6, 1.2))
    for s in (-1, 1):
        _bull_seam(draw, _bez((bx + s * 17.0, by - 13.0), (bx + s * 20.6, by - 4.0), (bx + s * 17.6, by + 7.0), 6), rivets=False)
    for s in (-1, 1):
        lift = 1.6 if (g.walking and step * s > 0) else 0.0
        stamp = 3.0 if (g.ready and s > 0) else 0.0
        _bull_leg(draw, (bx + s * 13.6, by + 6.0), (cx + s * 13.6, base - lift - stamp), 4.1)
        if stamp:
            dust(draw, cx + s * 15.0, base - 0.6, k=0.5, col=(226, 196, 150), rim=(160, 118, 80))
    k = BULL_K * g.k(1.0, strike=1.08)
    hy = by - 2.4 + g.k(0.0, 0.0, -4.4, ready=2.4, strike=0.0, walk=(0.6 if step else 0.0))
    hx = bx + g.k(0.0, 1.0, 0.0, walk=step * 0.6)
    gape = g.k(0.0, 0.0, 0.9, ready=0.35, strike=0.9)
    _bull_face(draw, g, hx, hy, k, gape, flare, swing=g.k(0.0, 0.8, -0.6, walk=-step, strike=-1.0))
    for s in (-1, 1):
        nx, ny = hx + s * 2.8 * k, hy + 8.4 * k
        if g.idle and g.t == 2:
            _bull_puffs(draw, [(nx + s * 1.6, ny - 20.0, 2.2), (nx + s * 3.4, ny - 25.4, 2.6)])
        elif g.idle or g.ready:
            _bull_puffs(draw, [(nx + s * 4.6, ny + 0.6, 1.6), (nx + s * 7.6, ny - 2.0, 2.1)])
        elif g.walking and s == (1 if g.step > 0 else -1):
            _bull_puffs(draw, [(nx + s * 3.6, ny - 1.6, 1.3), (nx + s * 6.0, ny - 4.6, 1.6)])
    if g.strike:
        burst(draw, hx, hy + 10.4 * k, 3.4, BULL_HOT, points=7, rot=90.0, rim=BULL_FIRE, fat=1.4)


def _bull_back(draw, g, cx, base):
    step = g.step
    sway = g.k(0.0, walk=step * 2.0)
    sink = g.k(0.0, walk=(-0.8 if g.passing else 0.4), ready=0.8, strike=0.4)
    bx = cx + sway * 0.6
    by = base - 20.0 + sink
    lift_h = g.k(0.0, 0.0, -4.0, ready=3.0, strike=1.0)
    # beyond: the horns and the top of the head over the hump, a plume of smoke as it bellows
    hy = by - 16.0 + lift_h
    for s in (-1, 1):
        _bull_horn(draw, [(bx + s * 7.0, hy + 1.0), (bx + s * 16.6, hy - 0.6), (bx + s * 18.4, hy - 6.4), (bx + s * 14.6, hy - 9.6)], k=BULL_K)
    mass(draw, Poly(oval(bx, hy + 1.6, 9.0, 5.4)), BULL_FAR, sh=(1.0, 1.0), tone=BULL_DK, hi=None, line_col=BULL_INK, lw=1.1)
    # the smoke off its nose rising beyond its head, always: from behind it is what says the furnace is lit
    rise = g.k(0.0, 1.0, 3.0, ready=-1.0, walk=(0.0, 1.0, 0.0, 2.0)[g.frame])
    _bull_puffs(draw, [(bx + 2.4, hy - 4.6 - rise * 0.5, 1.6 + rise * 0.1), (bx - 0.6, hy - 8.6 - rise, 2.0 + rise * 0.1)])
    if g.strike:
        burst(draw, bx, hy - 6.0, 4.0, BULL_HOT, points=7, rot=-90.0, rim=BULL_FIRE, fat=1.4)
    mass(draw, Poly(oval(bx, by - 9.0, 16.4, 8.6)), BULL_FAR, sh=(1.4, 1.2), tone=BULL_DK, hi=(1.0, 1.0), hi_tone=BULL, line_col=BULL_INK, lw=1.2)
    for s in (-1, 1):
        _bull_leg(draw, (bx + s * 7.0, by + 6.0), (cx + s * 7.0, base - 1.2 - (1.3 if (g.walking and step * s < 0) else 0.0)), 2.9, far=True)
    for s in (-1, 1):
        lift = 1.6 if (g.walking and step * s > 0) else 0.0
        _bull_leg(draw, (bx + s * 13.0, by + 6.0), (cx + s * 13.0, base - lift), 4.0)
    rump = [Poly(oval(bx, by + 0.4, 20.6, 12.6))]
    top = Poly(_bez((bx - 26.0, by - 4.0), (bx, by - 8.0), (bx + 26.0, by - 4.0), 10) + [(bx + 26.0, by - 22.0), (bx - 26.0, by - 22.0)])
    under = Poly(_bez((bx - 21.0, by + 7.6), (bx, by + 10.4), (bx + 21.0, by + 7.6), 8) + [(bx + 26.0, by + 20.0), (bx - 26.0, by + 20.0)])
    _bull_plate(draw, rump, patches=[(top, BULL_LT), (under, BULL_DK)], sh=(2.0, 1.8), gloss=(bx - 9.0, by - 6.0, 3.6, 1.2))
    # the tail, a jointed cable of bronze, hung from the top of the rump and swung out past its side, its spade beside it
    tsw = g.k(0.0, 1.0, -1.0, ready=1.4, strike=-1.0, walk=step)
    _bull_tail(draw, _bez((bx + 1.0, by - 10.4), (bx + 14.0 + tsw, by - 8.0), (bx + 20.4 + tsw * 0.6, by + 0.6), 6), tsw)


def draw_mob_bull(draw, ox, oy, direction, frame):
    d, back, base, cx, _ = _setup(ox, oy, direction, frame, bob=STILL)
    g = Gait(frame)
    if d:
        _bull_side(draw, g, cx, base, d)
    elif back:
        _bull_back(draw, g, cx, base)
    else:
        _bull_front(draw, g, cx, base)


MOB_ACROPOLIS_DRAW_FUNCTIONS = {
    'mob_bee': draw_mob_bee,
    'mob_satyr': draw_mob_satyr,
    'mob_stymphalian': draw_mob_stymphalian,
    'mob_bull': draw_mob_bull,
}


def main():
    for name, draw_func in MOB_ACROPOLIS_DRAW_FUNCTIONS.items():
        generate_character(name, draw_func=draw_func)


if __name__ == "__main__":
    main()
