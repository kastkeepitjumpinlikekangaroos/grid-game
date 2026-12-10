#!/usr/bin/env python3
"""The mobs of the Wildwood's sub-areas (design/mmo.md, *Mobs*): one for each of its lands besides the
zone's first, the Wild Boar, which is in generate_mobs_north.py.

A mob is a character nobody plays (common/model/roster/Mobs.scala): it has a sheet as every
character has, four facings by eight poses, drawn with the same kit and held to the same rules
(scripts/SPRITES.md), and is read at a glance as a creature of its ground and not as a player. These
four lay their poses out themselves (`mob_kit`: SPRITES.md, *A mob's own poses*): an idle of their own
and an attack drawn back and then thrown.

Four here, a family with the boar (animals of a forest, inked and shaded as it is, chibis with their
heads a size up) and none of them it: where the boar is low, dark brown and bristled, these are a red
deer under antlers, a violet toadstool, a green toad and a teal shell.

- the Stag, of the old wood, quick and light: a red-brown deer on long dark legs, taller than the
  boar, a white throat and rump, a shaggy ruff, a wide rack of pale antlers with a sprig of ivy
  caught in it, a dark wet nose. It flicks its tail and bellows standing, bounds, stamps with its
  head down and its brow tines forward, and lunges with the rack thrown forward;
- the Sporeling, of the glades, quick and small: a toadstool that walks, after MapleStory's mushroom
  mobs. A fat cream stalk with a cross little face on it, on two stubby feet, two stubby arms, a big
  violet cap with a wavy brim spotted cream (the glades' toadstools are red, blue, green and orange:
  it is not one of the scenery), spores drifting off the cap. Its cap puffs spores standing; drawn
  back it pulls the cap down over its eyes, cheeks puffed; then it springs up and blows them out;
- the Giant Toad, of the mire, slow and heavy: squat and as wide as its tile, olive over
  yellow-green flanks with dark blotches, warts on its outline and a natterjack's yellow stripe down
  its back, a mouth as wide as its head, a pale chin and a throat that swells, two amber eyes
  bulging on top under heavy lids, a lily pad with a flower worn on its crown. Its tongue shoots out
  to a fat pink club;
- the Snapping Turtle, of the lakes, slow and heavy: a domed deep-teal shell with three keels of
  spikes, a saw of a back edge and moss on it and hanging off it, thick khaki legs with claws, a big
  warty wedge of a head with a horn hook on its snout and a small mean eye, a spiked tail. It pulls
  its head in, beak open, and snaps it out.

None has the roster's big eye (`ms_eye`): a deer's dark eye, two dark ovals, an amber ball with a
slit, a yellow bead under a brow.

    python3 scripts/generate_mobs_wildwood.py      # -> sprites/mob_*.png for these (run from the repo's root)
    python3 scripts/generate_mobs.py            # every mob
"""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from sprite_base import (
    Ell, Limb, Poly, arc_pts, bez as _bez, cel, clipped, creature_setup as _setup, generate_character, lit, mix, shade,
    stroke, xform,
)
from mob_kit import Gait, bead, brow, dust, frame_at, lock, mass, oval, snap, spline


# ===================================================================
# STAG -- the old wood's mob: a red-brown deer on long dark legs, a white throat and rump, a shaggy
# ruff, a wide rack of pale antlers with ivy caught in it, a dark wet nose
# ===================================================================

# Taller than the boar and lighter: long legs under a barrel, a neck, and a head a size up under its
# rack. Red where the boar is dull brown, so the two are told apart by colour before shape, and the
# things seen first are the pale ones: the antlers over it, the white of the throat head-on and of
# the rump from behind. A chibi of a deer (2026-12-10, `mob_kit`): big leaf ears, a dark eye under a
# brow drawn down at whoever it watches, a darker ruff down its neck, and a sprig of the old wood's
# ivy hanging from one antler. It stands with its tail flicking and lifts its head to bellow; it
# bounds; drawn back, it drops its head with the brow tines forward and stamps; then it lunges with
# the rack thrown forward.
STAG = (204, 106, 58)
STAG_DK = (150, 72, 54)
STAG_RUFF = (128, 64, 50)
STAG_LEG = (86, 54, 56)
STAG_FAR = (66, 44, 52)
STAG_HOOF = (46, 34, 44)
STAG_WHITE = (252, 246, 230)
STAG_ANTLER = (244, 230, 188)
STAG_ANTLER_LINE = (140, 104, 82)
STAG_NOSE = (46, 32, 42)
STAG_EAR = (244, 176, 158)
STAG_EYE = (44, 28, 40)
STAG_MOUTH = (130, 44, 58)
STAG_IVY = (92, 172, 68)
STAG_K = 1.28       # the head a size up: a deer is read by its face and its rack


def _st_antler(draw, beams, far=False):
    """One antler: its beam and tines, each (points, half-width at its root, at its tip), as one mass, lined in a
    warm brown: bone this thin lined in the kit's ink is all line."""
    shapes = [Limb(p, [w0 + (w1 - w0) * i / float(max(1, len(p) - 1)) for i in range(len(p))]) for (p, w0, w1) in beams]
    col = shade(STAG_ANTLER, 1.3) if far else STAG_ANTLER
    mass(draw, shapes, col, sh=None if far else (0.4, 0.4), hi=None, lw=0.6, tone=shade(STAG_ANTLER, 0.8),
         line_col=mix(STAG_ANTLER_LINE, STAG_LEG, 0.4) if far else STAG_ANTLER_LINE)


def _st_ivy(draw, pts, k=1.0):
    """A sprig of ivy hanging off a tine along `pts`: a thin stem and three leaves."""
    stroke(draw, pts, 0.7 * k, (58, 110, 52))
    for i, (x, y) in enumerate(pts[1:]):
        s = 1 if i % 2 else -1
        leaf = Poly(oval(x + s * 1.0 * k, y + 0.4 * k, 1.5 * k, 1.1 * k, s * 30.0))
        mass(draw, leaf, STAG_IVY, sh=(0.4, 0.4), hi=None, lw=0.8)


def _st_rack_side(draw, at, far=False, ivy=False, k=1.0):
    """An antler seen from the side, in the head's frame (+u toward the nose): a beam up and back from the crown,
    a brow tine forward over the face, two more tines up off the beam, a fork at its end."""
    beam = _bez((-0.6, -3.6), (-5.4, -8.4), (-3.0, -15.0), 7)
    beams = [(at(beam), 1.8, 1.1), (at([(-1.6, -5.0), (2.8, -7.2), (4.8, -9.6)]), 1.4, 0.8), (at([(-4.2, -9.6), (-1.0, -13.4)]), 1.3, 0.8),
             (at([(-3.4, -13.6), (-7.6, -16.4)]), 1.2, 0.7)]
    if far:
        beams = [(at(_bez((2.0, -3.6), (0.4, -8.0), (3.0, -13.0), 6)), 1.3, 0.8), (at([(1.6, -6.4), (5.8, -8.6)]), 1.0, 0.7)]
    _st_antler(draw, beams, far)
    if ivy:
        _st_ivy(draw, at([(-4.2, -11.0), (-5.6, -8.4), (-6.4, -5.8), (-6.2, -3.6)]), k * 0.9)


def _st_rack_front(draw, hx, hy, k=1.0, reach=1.0, down=0.0, far=False, ivy=True):
    """Both antlers seen head-on or from behind: each beam out from the crown and up, three tines standing on it;
    `down` lowers the rack toward us (its tines then point at the camera and are drawn shorter)."""
    up = 1.0 - down * 0.45
    for s in (-1, 1):
        beam = _bez((hx + s * 2.6 * k, hy - 4.0 * k), (hx + s * 12.0 * reach * k, hy - 4.0 * k), (hx + s * 15.8 * reach * k, hy - 12.4 * up * k), 6)
        _st_antler(draw, [(beam, 1.8, 1.1),
                          ([(hx + s * 5.4 * reach * k, hy - 4.8 * k), (hx + s * 4.8 * reach * k, hy - 10.8 * up * k)], 1.4, 0.9),
                          ([(hx + s * 10.4 * reach * k, hy - 5.8 * k), (hx + s * 9.8 * reach * k, hy - 12.8 * up * k)], 1.4, 0.9),
                          ([(hx + s * 14.2 * reach * k, hy - 8.2 * up * k), (hx + s * 12.4 * reach * k, hy - 13.6 * up * k)], 1.2, 0.8)], far)
        if ivy and s < 0:
            _st_ivy(draw, [(hx - 10.2 * reach * k, hy - 5.8 * k), (hx - 10.8 * reach * k, hy - 3.4 * k), (hx - 10.6 * reach * k, hy - 1.0 * k),
                           (hx - 11.2 * reach * k, hy + 1.2 * k)], k * 0.9)


def _st_eye(draw, x, y, side, k=1.0, shut=0.0):
    """A deer's dark eye in a paler ring, a glint in it, under a brow drawn down toward the nose (`side`: which way
    the nose is from it). Not the roster's."""
    Ell(x, y, 1.9 * k, 2.0 * k * (1.0 - shut * 0.6)).draw(draw, fill=lit(STAG, 1.6))
    bead(draw, x, y, 1.35 * k, col=STAG_EYE, glint=(255, 255, 255), squash=1.15 * (1.0 - shut * 0.6))
    brow(draw, x - side * 2.4 * k, y - 2.8 * k, x + side * 2.2 * k, y - 1.4 * k, 1.1 * k, 0.4 * k, STAG_RUFF)


def _st_head_side(draw, hx, hy, d, tilt, gape, k, flick, ivy=True):
    """The head in profile about (hx, hy), the nose toward `d`: a round skull and a narrow muzzle to a dark nose, a
    white chin, the eye, a big leaf ear back over the neck (`flick` turns it), the far antler behind and the near
    one, with the ivy, in front."""
    at = frame_at(hx, hy, d * tilt, d, k)
    # the far ear and the far antler, behind the skull
    mass(draw, Poly(at(lock(-1.6, -3.4, -6.2, -3.4 - flick * 1.4, 2.0, 0.4))), shade(STAG_DK, 0.6), sh=None, hi=None, lw=1.0)
    _st_rack_side(draw, at, far=True)
    if gape > 0.3:
        Poly(at([(2.0, 2.2), (8.2, 2.0), (7.6, 3.0 + gape * 1.2), (2.4, 3.6 + gape * 0.8)])).draw(draw, fill=STAG_MOUTH)
        jaw = Poly(at([(-1.0, 3.0), (3.0, 3.4 + gape * 0.5), (7.6, 3.2 + gape * 1.3), (7.2, 4.6 + gape * 1.3), (2.0, 5.4 + gape * 0.6), (-1.0, 5.0)]))
        mass(draw, jaw, STAG, sh=(0.6, 0.6), hi=None, lw=1.0, patches=[(Poly(at([(0.0, 4.4 + gape), (9.0, 4.0 + gape * 1.3), (9.0, 9.0), (0.0, 9.0)])),
                                                                     STAG_WHITE, shade(STAG_WHITE, 1.2))])
    skull = [Poly(at(oval(0.0, 0.0, 5.0, 4.6))),
             Poly(at(spline([(0.6, -4.0), (5.0, -2.6), (8.4, -0.8), (9.2, 1.2), (8.2, 3.0), (4.0, 3.8), (0.0, 4.4)], closed=False, n=4)))]
    chin = Poly(at([(1.6, 2.4), (5.0, 2.2), (10.0, 2.4), (10.0, 6.0), (1.0, 6.0)]))
    (gx, gy), = at([(-1.4, -2.6)])
    mass(draw, skull, STAG, sh=(1.4, 1.4), hi=(0.8, 0.8), gloss=(gx, gy, 2.0 * k, 0.9 * k), patches=[(chin, STAG_WHITE, shade(STAG_WHITE, 1.2))])
    (nx_, ny_), = at([(8.6, 0.6)])
    mass(draw, Poly(oval(nx_, ny_, 1.4 * k, 1.5 * k)), STAG_NOSE, sh=None, hi=None, lw=0.8)
    Ell(nx_ - 0.4, ny_ - 0.5, 0.45, 0.4).draw(draw, fill=(210, 196, 206))
    (ex, ey), = at([(2.2, -0.8)])
    _st_eye(draw, ex, ey, d, k * 0.95)
    # the near ear, a big leaf, pink inside
    ear = Poly(at(lock(-1.4, -3.2, -7.0, -3.6 - flick * 1.8, 2.4, 0.45)))
    inner = Poly(at(lock(-2.0, -3.4, -5.2, -2.8 - flick * 1.4, 1.1, 0.4)))
    mass(draw, ear, STAG, sh=(0.8, 0.8), hi=None, lw=1.1, patches=[(inner, STAG_EAR, shade(STAG_EAR, 0.6))])
    _st_rack_side(draw, at, ivy=ivy, k=k)
    return at


def _stag_side(draw, g, cx, base, d):
    step = g.step
    K = STAG_K
    # the bound: stretched out (1), legs under it and up (2), gathered in (3); drawn back, then the lunge
    stretch = g.k(0.0, ready=-1.2, strike=2.0, walk=1.4 * step)
    crouch = g.k(0.0, 0.0, -0.4, ready=1.4, strike=0.0, walk=-1.6 if g.passing else (0.0 if step > 0 else 0.6))
    lean = g.k(0.0, 0.0, -2.0, ready=5.0, strike=3.0, walk=-3.0 * step)
    bx = cx - d * (4.6 + g.k(0.0, ready=1.8, strike=2.4))
    by = base - 18.6 + crouch
    at = frame_at(bx, by, d * lean, d)
    # the tail: a white flag under a dark top, flicked up standing and stiff drawn back
    flag = g.k(0.0, 1.0, 0.4, ready=1.6, strike=1.0, walk=0.6)
    (t0x, t0y), (t1x, t1y) = at([(-10.0, -3.2), (-13.4 - flag * 0.4, -3.0 - flag * 2.8)])
    under = Poly([(t0x, t0y + 3.0), (t0x - d * 0.4, t0y - 0.2), (t1x + d * 0.6, t1y + 0.6), (t1x - d * 4.0, t1y + 6.0)])
    mass(draw, Limb([(t0x, t0y), (t1x, t1y)], [1.9, 1.6]), STAG_DK, sh=None, hi=None, lw=1.0, patches=[(under, STAG_WHITE, STAG_WHITE)])

    def leg(near, front):
        col = STAG_LEG if near else STAG_FAR
        u0 = (6.0 + stretch * 0.6 if front else -6.6 - stretch * 0.3) + (0.0 if near else 1.8)
        (hx0, hy0), = at([(u0, 3.0)])
        if g.strike:
            if front:
                fx, fy = hx0 + d * (4.6 if near else 3.4), base - (3.4 if near else 2.0)
            else:
                fx, fy = hx0 - d * (6.4 if near else 4.8), base
        elif g.ready:
            if front and near:
                fx, fy = hx0 + d * 1.6, base - 4.0          # a fore hoof raised to stamp
            else:
                fx, fy = hx0 + d * (-0.4 if front else -2.4), base
        else:
            sw = (stretch * 3.0 if front else -stretch * 2.8) + (0.8 if near else -0.8) * (1.0 if front else -1.0) * abs(step)
            fx = hx0 + d * sw
            fy = base - (2.0 if (g.passing and front != near) else 0.0) - (0.0 if near else 0.8)
        if front:
            knee = ((hx0 + fx) / 2.0 + d * 0.4, (hy0 + fy) / 2.0 - 0.6)
            pts, w = [(hx0, hy0), knee, (fx, fy - 2.0)], [2.6, 1.6, 1.4]
        else:
            hock = ((hx0 + fx) / 2.0 - d * 2.6, (hy0 + fy) / 2.0 - 0.8)
            pts, w = [(hx0, hy0 - 0.6), ((hx0 + hock[0]) / 2.0 - d * 0.4, (hy0 + hock[1]) / 2.0), hock, (fx, fy - 2.0)], [3.6, 2.6, 1.6, 1.4]
        mass(draw, Limb(pts, w), col, sh=(0.6, 0.0), hi=None, lw=1.0)
        mass(draw, Poly(oval(fx + d * 0.4, fy - 1.2, 1.9, 1.4)), STAG_HOOF if near else shade(STAG_HOOF, 0.5), sh=None, hi=None, lw=0.8)

    leg(False, False)
    leg(False, True)
    breath = g.breath * 0.4
    body = [Poly(at(oval(-0.6 + stretch * 0.3, 0.0, 10.4 + stretch * 0.3, 6.4 + breath))), Poly(at(oval(5.6 + stretch * 0.5, -0.6, 5.8, 6.8 + breath))),
            Poly(at(oval(-6.8, -0.2, 5.6, 6.6)))]
    saddle = Poly(at([(-20.0, -14.0), (12.0, -14.0), (10.0, -4.0), (4.0, -4.6), (-4.0, -3.6), (-12.0, -2.4), (-20.0, -2.0)]))
    belly = Poly(at([(12.0, 4.0), (4.0, 4.4), (-4.0, 4.0), (-10.0, 3.6), (-10.0, 12.0), (12.0, 12.0)]))
    rump = Poly(at(oval(-10.4, -0.4, 2.8, 4.6)))
    (gx, gy), = at([(-3.0, -3.6)])
    mass(draw, body, STAG, sh=(1.8, 1.8), hi=(0.9, 1.0), gloss=(gx, gy, 3.4, 1.2),
         patches=[(saddle, STAG_DK, shade(STAG_DK, 0.8)), (belly, STAG_WHITE, shade(STAG_WHITE, 1.2)), (rump, STAG_WHITE, shade(STAG_WHITE, 1.2))])
    leg(True, False)
    leg(True, True)
    # the neck and its ruff, up to the head: the head up standing, raised to bellow, down with the rack forward to charge
    hu = g.k(10.6, 11.0, 10.2, ready=12.6, strike=13.6, walk=11.4 + stretch * 0.6) + stretch * 0.4
    hv = g.k(-11.6, -11.4, -13.6, ready=-4.4, strike=-5.0, walk=-9.6 + (0.6 if g.passing else 0.0))
    tilt = g.k(8.0, 10.0, -26.0, ready=46.0, strike=34.0, walk=18.0)
    gape = g.k(0.0, 0.0, 1.4)
    flick = g.k(0.0, 1.2, -0.4, ready=-0.8, strike=-1.0)
    (hx, hy), = at([(hu, hv)])
    (n0x, n0y), (n1x, n1y) = at([(6.0, -2.4), (hu - 2.0, hv + 2.0)])
    nmx, nmy = (n0x + n1x) / 2.0 + d * 1.0, (n0y + n1y) / 2.0
    neck = Limb([(n0x, n0y), (nmx, nmy), (n1x, n1y)], [5.4, 3.8, 3.4])
    throat = Poly([(n1x + d * 2.6, n1y + 1.4), (nmx + d * 3.4, nmy + 0.6), (n0x + d * 5.0, n0y + 2.4), (n0x + d * 1.4, n0y + 6.0)])
    ruff = [Poly(lock(nmx - d * (1.6 - i * 1.8), nmy + 1.8 + i * 0.4, -d * 1.6, 4.8 - i * 0.6, 1.9, 0.3)) for i in range(3)]
    mass(draw, [neck] + ruff, STAG, sh=(1.2, 1.2), hi=(0.8, 0.8), patches=[(throat, STAG_WHITE, shade(STAG_WHITE, 1.2)),
                                                                        (Poly([(nmx - d * 3.4, nmy - 6.0), (n1x, n1y - 4.0), (n1x - d * 1.6, n1y + 1.0),
                                                                               (nmx - d * 0.4, nmy + 2.0), (n0x - d * 2.0, n0y + 4.0),
                                                                               (n0x - d * 4.0, n0y)]), STAG_RUFF, shade(STAG_RUFF, 0.8))])
    hat = _st_head_side(draw, hx, hy, d, tilt + lean, gape, K, flick)
    if g.strike:
        (sx, sy), = hat([(4.2, -10.4)])
        snap(draw, sx, sy, 20.0 if d > 0 else 160.0, r=2.6, col=(255, 248, 228))
    if g.ready:
        dust(draw, bx + d * 10.6, base - 0.6, k=0.38, col=(226, 210, 170))


def _st_face(draw, g, hx, hy, k, gape, flick, down):
    """The face coming at the camera: a round brow and a narrow muzzle to the dark nose, a white chin and bib, big
    leaf ears out either side, two dark eyes under brows drawn down at us, and the rack over it (lowered at us)."""
    if down < 0.5:
        _st_rack_front(draw, hx, hy, k * 0.82, 1.0)
    for s in (-1, 1):
        f = flick if s > 0 else 0.0
        ear = Poly(lock(hx + s * 4.2 * k, hy - 1.8 * k, s * 7.4 * k, -(0.2 + f * 1.8) * k, 2.4 * k, 0.4))
        inner = Poly(lock(hx + s * 5.0 * k, hy - 1.8 * k, s * 5.4 * k, -(0.2 + f * 1.4) * k, 1.1 * k, 0.4))
        mass(draw, ear, STAG, sh=(0.8, 0.8), hi=None, lw=1.1, patches=[(inner, STAG_EAR, shade(STAG_EAR, 0.6))])
    skull = [Poly(oval(hx, hy - 0.6 * k, 5.6 * k, 5.0 * k)),
             Poly(spline([(hx - 4.4 * k, hy + 0.6 * k), (hx - 2.8 * k, hy + 6.6 * k), (hx, hy + 8.4 * k), (hx + 2.8 * k, hy + 6.6 * k),
                          (hx + 4.4 * k, hy + 0.6 * k)], closed=False, n=4))]
    blaze = Poly([(hx - 1.6 * k, hy - 6.0 * k), (hx + 1.6 * k, hy - 6.0 * k), (hx + 1.2 * k, hy + 3.6 * k), (hx - 1.2 * k, hy + 3.6 * k)])
    muzzle = Poly(oval(hx, hy + 7.0 * k, 3.6 * k, 2.8 * k))
    mass(draw, skull, STAG, sh=(1.4, 1.2), hi=(0.8, 0.8), gloss=(hx - 2.6 * k, hy - 3.4 * k, 1.8 * k, 0.9 * k),
         patches=[(blaze, STAG_DK, shade(STAG_DK, 0.8)), (muzzle, STAG_WHITE, shade(STAG_WHITE, 1.2))])
    mass(draw, Poly(oval(hx, hy + 6.0 * k, 2.2 * k, 1.5 * k)), STAG_NOSE, sh=None, hi=None, lw=0.8)
    Ell(hx - 0.7 * k, hy + 5.5 * k, 0.6 * k, 0.4 * k).draw(draw, fill=(210, 196, 206))
    if gape > 0.3:
        Poly(oval(hx, hy + 8.4 * k + gape * 0.4, 1.6 * k, 0.6 * k + gape * 0.7)).draw(draw, fill=STAG_MOUTH)
    for s in (-1, 1):
        _st_eye(draw, hx + s * 3.0 * k, hy - 0.4 * k, -s, k * 0.92)
    if down >= 0.5:
        # the rack lowered at us: the beams out over the brow, the tines pointing at the camera
        _st_rack_front(draw, hx, hy - 0.6 * k, k * 0.82, 1.08, down=1.0)


def _stag_front(draw, g, cx, base):
    step = g.step
    K = STAG_K
    crouch = g.k(0.0, 0.0, -0.4, ready=1.2, strike=0.6, walk=-1.4 if g.passing else 0.0)
    # the haunches beyond, darker, and their legs
    for s in (-1, 1):
        lift = 1.2 if step * s > 0 else 0.0
        mass(draw, Limb([(cx + s * 6.2, base - 13.0), (cx + s * 6.8, base - 2.4 - lift)], [1.9, 1.5]), STAG_FAR, sh=None, hi=None, lw=0.9)
        mass(draw, Poly(oval(cx + s * 6.8, base - 1.6 - lift, 1.8, 1.3)), shade(STAG_HOOF, 0.5), sh=None, hi=None, lw=0.8)
        mass(draw, Poly(oval(cx + s * 5.4, base - 16.0 + crouch, 4.6, 5.6)), shade(STAG, 1.0), sh=(0.8, 0.8), hi=None)
    # the fore legs, long and dark; one stamping; braced wide in the lunge
    for s in (-1, 1):
        fwd = step * s
        lift = 1.8 if fwd < 0 else 0.0
        fx = cx + s * g.k(4.0, ready=4.8, strike=5.6)
        if g.ready and s > 0:
            lift = 3.4
        fy = base - lift
        mass(draw, Limb([(cx + s * 3.8, base - 13.0 + crouch), (cx + s * 4.2, base - 7.0), (fx, fy - 2.0)], [2.4, 1.7, 1.5]), STAG_LEG,
             sh=(0.6, 0.0), hi=None, lw=1.0)
        mass(draw, Poly(oval(fx, fy - 1.3, 2.0, 1.4)), STAG_HOOF, sh=None, hi=None, lw=0.8)
    # the chest and the neck, the white bib down it, the ruff either side
    hy = base - g.k(27.6, 27.2, 29.0, ready=23.4, strike=22.6, walk=26.4 - (0.6 if g.passing else 0.0)) + crouch
    hx = cx + step * 0.6
    chest = [Poly(oval(cx, base - 16.6 + crouch, 7.2, 7.0 + g.breath * 0.4)), Limb([(cx, base - 18.0 + crouch), (hx, hy + 3.0)], [5.6, 4.4])]
    chest += [Poly(lock(cx + s * 4.6, base - 20.0 + crouch, s * 2.6, 3.6, 1.8, 0.3)) for s in (-1, 1)]
    bib = Poly([(hx - 3.6, hy + 2.0), (hx + 3.6, hy + 2.0), (cx + 3.8, base - 16.0 + crouch), (cx + 1.6, base - 11.6), (cx, base - 10.6),
                (cx - 1.6, base - 11.6), (cx - 3.8, base - 16.0 + crouch)])
    mass(draw, chest, STAG, sh=(1.6, 1.4), hi=(0.8, 0.8), patches=[(bib, STAG_WHITE, shade(STAG_WHITE, 1.2))])
    # the ruff: a stag's shaggy collar either side of the white throat, under the jaw
    ruff = [Poly(lock(hx + s * (2.6 + i * 1.5), hy + 4.4 + i * 0.6, s * (2.0 + i * 0.9), 4.4 - i * 0.6, 1.7, 0.35)) for s in (-1, 1) for i in range(3)]
    mass(draw, ruff, STAG_RUFF, sh=(0.8, 0.8), hi=(0.6, 0.6), hi_tone=lit(STAG_RUFF, 0.8))
    down = 1.0 if g.acting else 0.0
    k = g.k(K * 1.1, ready=K * 1.1, strike=K * 1.18)
    _st_face(draw, g, hx, hy, k, g.k(0.0, 0.0, 1.4), g.k(0.0, 1.2, -0.4, ready=-0.8, strike=-1.0), down)
    if g.strike:
        snap(draw, hx - 13.4, hy - 2.4, -150.0, r=2.6, col=(255, 248, 228))
    if g.ready:
        dust(draw, cx + 6.4, base - 0.4, k=0.36, col=(226, 210, 170))


def _stag_back(draw, g, cx, base):
    step = g.step
    K = STAG_K
    crouch = g.k(0.0, 0.0, -0.4, ready=1.0, strike=-0.4, walk=-1.4 if g.passing else 0.0)
    # beyond the rump: the rack and the ears over the shoulders, the head raised to bellow, lowered to charge
    hx = cx + step * 0.6
    hy = base - g.k(27.0, 27.0, 28.6, ready=22.4, strike=21.0, walk=26.0 - (0.6 if g.passing else 0.0)) + crouch
    _st_rack_front(draw, hx, hy, K * 0.82, 0.98, down=0.6 if g.acting else 0.0, ivy=False)
    flick = g.k(0.0, 1.2, -0.4, ready=-0.8, strike=-1.0)
    for s in (-1, 1):
        f = flick if s < 0 else 0.0
        mass(draw, Poly(lock(hx + s * 3.8, hy - 2.0, s * 7.0, -(1.4 + f * 1.8), 2.4, 0.4)), STAG_DK, sh=(0.8, 0.8), hi=None, lw=1.1)
    mass(draw, Poly(oval(hx, hy, 5.4, 4.8)), STAG, sh=(1.0, 1.0), hi=(0.6, 0.6), patches=[(Poly([(hx - 1.6, hy - 6.0), (hx + 1.6, hy - 6.0),
                                                                                                (hx + 2.2, hy + 6.0), (hx - 2.2, hy + 6.0)]),
                                                                                         STAG_RUFF, shade(STAG_RUFF, 0.8))])
    if g.strike:
        snap(draw, hx + 13.0, hy - 9.6, -60.0, r=2.6, col=(255, 248, 228))
    # the neck and shoulders, the ruff down the back of the neck
    by = base - 17.0 + crouch
    neck = [Limb([(cx, by - 2.0), (hx, hy + 2.0)], [5.2, 4.0])] + [Poly(lock(cx + s * 3.6, by - 4.0, s * 2.4, 3.0, 1.7, 0.3)) for s in (-1, 1)]
    mass(draw, neck, STAG_RUFF, sh=(1.0, 1.0), hi=(0.6, 0.6))
    # the fore legs beyond
    for s in (-1, 1):
        lift = 1.4 if step * s > 0 else 0.0
        mass(draw, Limb([(cx + s * 3.8, by + 2.0), (cx + s * 4.6, base - 2.4 - lift)], [1.9, 1.5]), STAG_FAR, sh=None, hi=None, lw=0.9)
        mass(draw, Poly(oval(cx + s * 4.6, base - 1.6 - lift, 1.8, 1.3)), shade(STAG_HOOF, 0.5), sh=None, hi=None, lw=0.8)
    # the hind legs, nearest
    for s in (-1, 1):
        lift = 1.8 if step * s < 0 else 0.0
        fx = cx + s * g.k(5.4, ready=6.4, strike=6.0)
        mass(draw, Limb([(cx + s * 4.8, by + 2.4), (cx + s * 5.8, base - 7.6), (fx, base - 2.2 - lift)], [3.0, 1.8, 1.5]), STAG_LEG,
             sh=(0.6, 0.0), hi=None, lw=1.0)
        mass(draw, Poly(oval(fx, base - 1.4 - lift, 2.0, 1.4)), STAG_HOOF, sh=None, hi=None, lw=0.8)
    rump = [Poly(oval(cx, by, 8.0, 7.0 + g.breath * 0.4)), Poly(oval(cx - 4.0, by + 3.0, 4.4, 4.8)), Poly(oval(cx + 4.0, by + 3.0, 4.4, 4.8))]
    spine = Poly([(cx - 2.2, by - 10.0), (cx + 2.2, by - 10.0), (cx + 1.6, by - 3.6), (cx - 1.6, by - 3.6)])
    patch = Poly(oval(cx, by + 2.4, 5.6, 5.4))
    mass(draw, rump, STAG, sh=(1.8, 1.6), hi=(0.9, 0.9), gloss=(cx - 4.0, by - 4.0, 2.8, 1.1),
         patches=[(spine, STAG_DK, shade(STAG_DK, 0.8)), (patch, STAG_WHITE, shade(STAG_WHITE, 1.2))])
    # the tail over the white: dark on top, flicked up and to the side
    flag = g.k(0.0, 1.0, 0.4, ready=1.6, strike=1.0, walk=0.6)
    tip = (cx + flag * 1.6, by - 1.6 - flag * 2.6)
    mass(draw, Limb([(cx, by - 3.4), tip], [1.8, 1.5]), STAG_DK, sh=(0.5, 0.5), hi=None, lw=1.0)
    if g.ready:
        dust(draw, cx - 6.4, base - 0.4, k=0.36, col=(226, 210, 170))


def draw_mob_stag(draw, ox, oy, direction, frame):
    d, back, base, cx, _ = _setup(ox, oy, direction, frame, bob=(0, 0, 0, 0))
    g = Gait(frame)
    if d:
        _stag_side(draw, g, cx, base, d)
    elif back:
        _stag_back(draw, g, cx, base)
    else:
        _stag_front(draw, g, cx, base)


# ===================================================================
# SPORELING -- the glades' mob: a toadstool that walks. A fat cream stalk on stubby feet, a big
# violet cap spotted cream, a cross little face under its brim, spores drifting off it
# ===================================================================

# The glades' own toadstools are red, blue, green and orange with white spots and stand still: this
# one is violet, a cap with a wavy brim where theirs is smooth, and it has feet, arms and a face, so
# it is never the scenery. A chibi of a toadstool (2026-12-10, `mob_kit`): the cap is half its height
# and wider than its body, the stalk is a body with a face on it (two dark eyes under brows drawn
# down cross, a small mouth, pink cheeks), and spores drift off its cap. It shoots: standing, its
# cap puffs up and lets out a little cloud of spores; drawn back, it squats and pulls its cap down
# over its eyes with both hands, cheeks puffed; then it springs up, arms flung out, and its cap blows
# a ring of spores out round its brim and a puff toward its aim.
SPORE_CAP = (138, 76, 214)
SPORE_CAP_TONE = (98, 50, 168)
SPORE_SPOT = (255, 242, 214)
SPORE_STALK = (252, 238, 210)
SPORE_STALK_TONE = (222, 196, 184)
SPORE_UNDER = (196, 164, 198)        # the cap's shadow on the top of the stalk, lilac
SPORE_FOOT = (220, 174, 130)
SPORE_EYE = (50, 26, 62)
SPORE_MOUTH = (132, 40, 84)
SPORE_TONGUE = (250, 136, 160)
SPORE_CHEEK = (255, 168, 186)
SPORE_DUST = (240, 222, 255)
SPORE_DUST_RIM = (150, 104, 206)
SPORE_K = 1.12      # the whole of it a size up: at its first size it was the smallest toadstool in its glade


def _sp_dome(squash=0.0, wave=0.0):
    """The cap in its own frame (its brim's middle at 0, 0; up is -v): a fat dome over a wavy brim, `squash`
    pushing it down and out, `wave` how far the brim's scallops ripple."""
    rx, ry = 16.4 * (1.0 + 0.10 * squash), 14.6 * (1.0 - 0.16 * squash)
    top = [(rx * math.cos(math.radians(a)), -ry * math.sin(math.radians(a)) ** 0.85) for a in range(0, 181, 12)]
    brim = []
    n = 6
    for i in range(1, n * 2):
        t = i / float(n * 2)
        x = -rx + 2.0 * rx * t
        dip = 3.4 * math.sqrt(max(0.0, 1.0 - (x / rx) ** 2))
        brim.append((x, dip + (1.1 + wave) * (0.5 + 0.5 * math.cos(math.pi * 2.0 * n * t))))
    return top + brim


def _sp_cap(draw, at, spots, squash=0.0, wave=0.0, k=1.0):
    """The cap through `at` (its frame), its spots (each (u, v, ru, rv) in that frame) shaded in its band, a gloss."""
    dome = Poly(at(_sp_dome(squash, wave)))
    sq = 1.0 - 0.16 * squash
    patches = [(Poly(at(oval(u * (1.0 + 0.1 * squash), v * sq, a, b * sq))), SPORE_SPOT, shade(SPORE_SPOT, 1.1)) for (u, v, a, b) in spots]
    (gx, gy), = at([(-6.6, -10.2 * sq)])
    mass(draw, dome, SPORE_CAP, sh=(2.2, 2.2), hi=(1.2, 1.2), tone=SPORE_CAP_TONE, patches=patches, gloss=(gx, gy, 3.6 * k, 1.8 * k))


def _sp_spore(draw, x, y, r):
    """One spore: a pale lilac mote on a deeper rim, so it holds on the meadow."""
    Ell(x, y, r + 0.55, r + 0.55).draw(draw, fill=SPORE_DUST_RIM)
    Ell(x, y, r, r).draw(draw, fill=SPORE_DUST)
    Ell(x - r * 0.3, y - r * 0.3, r * 0.4, r * 0.4).draw(draw, fill=(255, 255, 255))


def _sp_puff(draw, x, y, k=1.0):
    """A little cloud of spores blown out: three round puffs, lilac on a deeper rim, motes beside it."""
    layer = draw.sub()
    puffs = ((-1.6, 0.6, 1.9), (0.6, -0.8, 2.3), (2.2, 0.8, 1.7))
    for (u, v, r) in puffs:
        Ell(x + u * k, y + v * k, (r + 0.6) * k, (r + 0.6) * k).draw(layer, fill=SPORE_DUST_RIM + (230,))
    for (u, v, r) in puffs:
        Ell(x + u * k, y + v * k, r * k, r * k).draw(layer, fill=SPORE_DUST + (240,))
    Ell(x + 0.0, y - 1.4 * k, 1.0 * k, 0.7 * k).draw(layer, fill=(255, 255, 255, 240))
    draw.merge(layer)


def _sp_eye(draw, x, y, k=1.0, shut=0.0, side=0):
    """A dark little oval eye with a glint (no white: not the roster's), or shut tight as a '>' when it strains."""
    if shut > 0.5:
        s = side or 1
        stroke(draw, [(x - s * 1.4 * k, y - 1.2 * k), (x + s * 0.8 * k, y), (x - s * 1.4 * k, y + 1.2 * k)], 1.0 * k, SPORE_EYE)
        return
    Ell(x, y, 1.45 * k, 2.1 * k).draw(draw, fill=SPORE_EYE)
    Ell(x - 0.45 * k, y - 0.8 * k, 0.6 * k, 0.7 * k).draw(draw, fill=(255, 255, 255))


def _sp_foot(draw, x, y, d=0, far=False, k=1.0):
    col = shade(SPORE_FOOT, 0.7) if far else SPORE_FOOT
    mass(draw, Poly(oval(x + d * 0.8, y, 3.6 * k, 2.3 * k)), col, sh=(0.6, 0.8), hi=None, lw=1.0)


def _sp_arm(draw, x0, y0, x1, y1, far=False, k=1.0):
    col = shade(SPORE_STALK, 0.8) if far else SPORE_STALK
    mass(draw, Limb([(x0, y0), (x1, y1)], [1.9 * k, 1.8 * k]), col, sh=(0.6, 0.6), hi=None, lw=1.0, tone=SPORE_STALK_TONE)


# spots on the cap, in its own frame (its brim's middle at 0, 0): seen from in front, from behind, and in profile (facing +u)
_SPORE_SPOTS = {
    "front": ((-8.0, -8.2, 3.3, 2.8), (2.6, -11.2, 3.6, 2.8), (10.2, -5.0, 2.6, 2.2), (-1.6, -3.8, 2.5, 1.9), (-13.0, -2.2, 1.7, 1.5),
              (6.8, -1.6, 1.6, 1.3)),
    "back": ((7.4, -8.6, 3.4, 2.8), (-3.6, -11.4, 3.2, 2.6), (-10.6, -4.4, 2.6, 2.2), (1.4, -4.0, 2.6, 1.9), (13.0, -2.0, 1.7, 1.5)),
    "side": ((-7.0, -8.6, 3.4, 2.8), (3.0, -11.6, 3.2, 2.6), (10.4, -5.0, 2.7, 2.2), (-0.8, -3.8, 2.5, 1.8), (-12.8, -2.4, 1.6, 1.4)),
}
# spores drifting off the cap (from its brim's middle, in units): standing, idle's two steps, and the walk's three
_SPORE_MOTES = {
    "stand": ((-14.0, -14.0, 1.1), (12.6, -18.0, 1.0), (17.0, -8.0, 1.1)),
    "idle1": ((-12.6, -17.0, 1.1), (11.6, -20.6, 1.0), (16.2, -11.0, 1.1), (-3.0, -20.0, 0.9)),
    "idle2": ((-10.0, -22.0, 1.2), (8.0, -24.6, 1.1), (14.6, -15.0, 1.2), (-2.0, -25.6, 1.0), (-15.6, -11.0, 1.0)),
    "walk1": ((-16.6, -12.0, 1.1), (-12.0, -19.0, 1.0), (14.0, -16.0, 1.0)),
    "walk2": ((-18.0, -15.0, 1.0), (-13.6, -21.6, 1.1), (12.0, -19.6, 0.9)),
    "walk3": ((-15.0, -17.4, 1.1), (-17.6, -8.6, 1.0), (13.6, -13.0, 1.0)),
}


def _sp_motes(draw, g, x, y, d=0):
    """The spores drifting off it: in profile, left behind it."""
    key = "idle%d" % g.t if g.idle else ("walk%d" % g.frame if g.walking else "stand")
    if g.acting:
        return
    for (u, v, r) in _SPORE_MOTES[key]:
        if d:
            u = -d * (abs(u) * 0.8 + 2.0)
        _sp_spore(draw, x + u, y + v, r)


def _sp_ring(draw, x, y, k=1.0):
    """The spores blown out round the brim as it springs up."""
    for (a, r, s) in ((200, 19.0, 1.3), (232, 17.0, 1.1), (270, 16.0, 1.4), (308, 17.6, 1.1), (340, 19.6, 1.3), (165, 18.0, 1.0), (15, 18.6, 1.0)):
        t = math.radians(a)
        _sp_spore(draw, x + math.cos(t) * r * k, y + math.sin(t) * r * 0.7 * k, s)


def _sporeling_body(draw, g, bx, base, d, back):
    """The stalk, its feet and arms, and its face, below a cap whose brim's middle it returns, for the facing `d`
    (0 head-on or from behind)."""
    K = SPORE_K
    step = g.step
    squat = g.k(0.0, 0.8, -0.8, ready=2.6, strike=-1.4, walk=-1.2 if g.passing else 0.0)
    lean = g.k(0.0, ready=4.0, strike=-6.0, walk=3.0) if d else g.k(0.0, 0.0, 0.0, walk=step * 4.0)
    top = base - (17.6 - squat) * K
    # the feet: a waddle, each stepping in turn and lifted as it passes
    for far in ((True, False) if d else (False,)):
        for s in ((-1, 1) if not d else (1 if far else -1,)):
            if d:
                sw = step * (1.0 if not far else -1.0) * 3.2
                fx = bx + d * (1.0 + sw) * K + (d * 1.6 if far else 0.0)
                lift = 1.6 if (g.walking and sw > 0) else 0.0
                if g.strike:
                    fx, lift = bx + d * (2.6 if not far else -1.6) * K, 1.2
                _sp_foot(draw, fx, base - 1.9 - lift - (0.5 if far else 0.0), d, far, K)
            else:
                lift = 1.6 if (g.walking and step * s > 0) else (1.4 if g.strike else 0.0)
                spread = g.k(4.6, ready=5.6, strike=5.4)
                _sp_foot(draw, bx + s * spread * K, base - 1.9 - lift, 0, False, K)
    # the stalk: fat at the foot, its top under the cap a little toward the lean
    lx = math.sin(math.radians(lean)) * 12.0 * (d if d else 1)
    w0, w1 = 8.6 * K, 7.4 * K
    left = spline([(bx - w1 + lx, top), (bx - w0 - 0.4 + lx * 0.4, base - 9.0 * K), (bx - w0 * 0.82, base - 3.2), (bx, base - 1.6),
                   (bx + w0 * 0.82, base - 3.2), (bx + w0 + 0.4 + lx * 0.4, base - 9.0 * K), (bx + w1 + lx, top)], closed=False, n=5)
    body = Poly(left + [(bx + w1 + lx, top - 3.0), (bx - w1 + lx, top - 3.0)])
    under = Poly([(bx - 12.0 + lx, top - 4.0), (bx + 12.0 + lx, top - 4.0), (bx + 12.0 + lx, top + 2.6 * K), (bx - 12.0 + lx, top + 2.6 * K)])
    arms = []
    # the arms: stubby, swinging against the walk; up at the brim as it strains; flung out as it shoots
    for s in (-1, 1):
        sy0 = base - 9.4 * K
        if d:
            near = s == d
            ax0 = bx + s * 5.6 * K + lx * 0.5
        else:
            near = True
            ax0 = bx + s * 6.8 * K + lx * 0.5
        if g.ready:
            ax1, ay1 = bx + s * 9.6 * K + lx, top - 0.6
        elif g.strike:
            ax1, ay1 = ax0 + s * 6.0 * K, sy0 - 4.6 * K
        else:
            sw = step * s * (-1.0 if back else 1.0) * (1.0 if not d else d)
            wave = g.k(0.0, 0.4, 1.4)
            ax1, ay1 = ax0 + s * 4.4 * K + (d * sw * 1.2 if d else 0.0), sy0 + 2.4 - sw * 1.6 - wave * (1.0 if s > 0 else 0.0)
        arms.append((s, near, ax0, sy0, ax1, ay1))
    for (s, near, ax0, sy0, ax1, ay1) in arms:
        if not near:
            _sp_arm(draw, ax0, sy0, ax1, ay1, far=True, k=K)
    mass(draw, body, SPORE_STALK, sh=(1.8, 1.6), hi=(1.0, 1.0), tone=SPORE_STALK_TONE,
         patches=[(under, SPORE_UNDER, shade(SPORE_UNDER, 0.8))])
    for (s, near, ax0, sy0, ax1, ay1) in arms:
        if near and not (g.ready and not back):
            _sp_arm(draw, ax0, sy0, ax1, ay1, k=K)
    # the face, low on the stalk in the cap's shadow: two dark eyes under cross brows, pink cheeks, a small mouth
    if not back:
        fy = base - 10.6 * K + squat * 0.3
        shut = 1.0 if g.ready else 0.0
        gape = g.k(0.0, 0.3, 1.0, ready=0.0, strike=1.6)
        if d:
            ex = bx + d * 4.0 * K + lx * 0.6
            Ell(ex + d * 0.6, fy + 2.6 * K, 1.5 * K, 0.9 * K).draw(draw, fill=SPORE_CHEEK)
            _sp_eye(draw, ex, fy, K, shut, -d)
            brow(draw, ex - d * 2.0 * K, fy - 3.4 * K, ex + d * 1.8 * K, fy - 2.4 * K, 0.9, 0.35, SPORE_EYE)
            mx = bx + d * 7.0 * K + lx * 0.6
            if gape > 0.3:
                Poly(oval(mx, fy + 3.6 * K, 1.2 * K * (0.6 + gape * 0.4), 1.0 * K * (0.6 + gape * 0.6))).draw(draw, fill=SPORE_MOUTH)
            else:
                stroke(draw, [(mx - d * 1.6 * K, fy + 3.6 * K), (mx, fy + 3.2 * K)], 0.8, SPORE_MOUTH)
        else:
            cx_ = bx + lx * 0.6
            for s in (-1, 1):
                Ell(cx_ + s * 5.0 * K, fy + 2.6 * K, 1.6 * K, 1.0 * K).draw(draw, fill=SPORE_CHEEK)
                _sp_eye(draw, cx_ + s * 3.0 * K, fy, K, shut, s)
                brow(draw, cx_ + s * 5.0 * K, fy - 3.6 * K, cx_ + s * 1.4 * K, fy - 2.4 * K, 0.9, 0.35, SPORE_EYE)
            if g.ready:
                # cheeks puffed, lips pressed
                for s in (-1, 1):
                    Ell(cx_ + s * 5.4 * K, fy + 2.4 * K, 2.2 * K, 1.6 * K).draw(draw, fill=SPORE_CHEEK)
                stroke(draw, [(cx_ - 1.0 * K, fy + 3.6 * K), (cx_ + 1.0 * K, fy + 3.6 * K)], 0.9, SPORE_MOUTH)
            elif gape > 0.3:
                Poly(oval(cx_, fy + 3.8 * K, 1.4 * K * (0.6 + gape * 0.4), 1.0 * K * (0.5 + gape * 0.6))).draw(draw, fill=SPORE_MOUTH)
                if gape > 1.2:
                    Ell(cx_, fy + 4.4 * K, 0.9 * K, 0.5 * K).draw(draw, fill=SPORE_TONGUE)
            else:
                stroke(draw, [(cx_ - 1.6 * K, fy + 3.8 * K), (cx_, fy + 3.3 * K), (cx_ + 1.6 * K, fy + 3.8 * K)], 0.8, SPORE_MOUTH)
    else:
        # from behind: a few fibres down the stalk, off to its sides (nothing round in its middle)
        for (u, v0, v1) in ((-4.6, 12.6, 8.0), (4.0, 11.4, 6.6), (5.8, 9.0, 5.4)):
            stroke(draw, [(bx + u * K, base - v0 * K), (bx + u * 1.06 * K, base - v1 * K)], 0.7, SPORE_STALK_TONE)
    return bx + lx, top, lean, squat


def draw_mob_sporeling(draw, ox, oy, direction, frame):
    d, back, base, cx, _ = _setup(ox, oy, direction, frame, bob=(0, 0, 0, 0))
    g = Gait(frame)
    K = SPORE_K
    bx = cx + (-d * 0.6 if d else g.step * 0.6)
    capx, top, lean, squat = _sporeling_body(draw, g, bx, base, d, back)
    # the cap, its brim just over the top of the stalk: it rocks with the waddle, puffs up standing, is pulled down
    # over the eyes drawn back and springs up as it shoots
    rise = g.k(0.0, 0.2, 1.4, ready=-0.6, strike=2.6, walk=0.6 if g.passing else 0.0)
    rock = d * (7.0 + lean * 0.8) if d else g.k(0.0, 2.0, -2.0, walk=g.step * 6.0)
    sq = g.k(0.0, 0.3, -0.4, ready=1.0, strike=-0.6)
    wave = g.k(0.0, 0.2, 0.5, ready=0.0, strike=0.8)
    cy = top + 1.0 * K - rise
    at = frame_at(capx, cy, rock if not d else rock, 1 if not d else d, K)
    which = "side" if d else ("back" if back else "front")
    spots = _SPORE_SPOTS[which]
    _sp_cap(draw, at, spots, sq, wave, K)
    if g.ready and not back:
        # both hands up on the brim, pulling it down
        for s in ((-1, 1) if not d else (d,)):
            (hx, hy), = at([(s * (9.4 if not d else 8.6) * (1 if not d else d), 2.4)])
            mass(draw, Poly(oval(hx, hy, 2.2 * K, 1.9 * K)), SPORE_STALK, sh=(0.6, 0.6), hi=None, lw=1.0, tone=SPORE_STALK_TONE)
    _sp_motes(draw, g, capx, cy, d)
    if g.strike:
        _sp_ring(draw, capx, cy - 4.0 * K, 0.92)
        if d:
            _sp_puff(draw, capx + d * 15.0, base - 13.0, 1.0)
        elif not back:
            _sp_puff(draw, capx + 8.6, base - 4.6, 0.9)


# ===================================================================
# GIANT TOAD -- the mire's mob: squat and as wide as its tile, olive over yellow-green, warty and
# blotched, a mouth as wide as its head, a pale throat that swells, amber eyes bulging on top
# ===================================================================

# Its ground is brown mud, with grass in patches: the back is an olive darker than either, the
# flanks and feet a yellow-green lighter than the mud, and what is seen first is neither: the pale
# throat, which swells as it breathes, and the two amber eyes. The roster's Chameleon is a slim
# bright-green lizard with a curled tail; this is a boulder with a mouth. A chibi of a toad
# (2026-12-10, `mob_kit`): all head, its eyes heavy-lidded and drawn down cross, its mouth a grumpy
# line from ear to ear, and a lily pad from its mire worn on its crown with a flower on it. It sits
# blowing its throat up; it crawls, heaving its weight from hand to hand; drawn back, it hunkers with
# its cheeks puffed and its lips pressed; then its mouth gapes and its tongue shoots out, a fat pink
# club on the end of it.
TOAD = (112, 138, 50)
TOAD_YG = (186, 204, 72)
TOAD_DK = (66, 88, 46)
TOAD_PALE = (250, 242, 192)
TOAD_EYE = (255, 182, 36)
TOAD_PUPIL = (40, 28, 40)
TOAD_MOUTH = (124, 40, 60)
TOAD_LIP = (40, 52, 34)
TOAD_STRIPE = (232, 226, 104)     # a natterjack's stripe down its back: what says toad and not frog, and nobody's but its
TOAD_TONGUE = (248, 122, 146)
TOAD_PAD = (96, 186, 92)
TOAD_PAD_DK = (54, 130, 72)
TOAD_PETAL = (255, 180, 214)
TOAD_HEART = (255, 226, 96)
TOAD_K = 1.0


def _td_foot(draw, x, y, ang, col, k=1.0, flip=1.0, fan=2.8, far=False):
    """A webbed foot from its heel at (x, y): three fat toes fanned along `ang`, `fan` apart at their tips, each
    toe ending in a pale pad."""
    toes = [Limb(xform([(0.0, 0.0), (5.6, a)], x, y, ang, k, flip), [1.9 * k, 1.5 * k]) for a in (-fan, 0.0, fan)]
    mass(draw, [Poly(xform(oval(1.0, 0.0, 2.9, 2.7), x, y, ang, k, flip))] + toes, shade(col, 0.6) if far else col, sh=(0.6, 0.6), hi=None, lw=1.0)
    if not far:
        for a in (-fan, 0.0, fan):
            (tx, ty), = xform([(5.6, a)], x, y, ang, k, flip)
            Ell(tx, ty, 1.0 * k, 1.0 * k).draw(draw, fill=lit(col, 1.2))


def _td_eye(draw, ex, ey, side, k=1.0, look=0.0, lid=0.35):
    """An amber ball with a slit, a heavy lid down over its top toward the other eye (in profile, toward the
    snout): `lid` how far down it comes (1 shut)."""
    ball = Poly(oval(ex, ey, 4.2 * k, 4.0 * k))
    mass(draw, ball, TOAD, sh=(0.8, 0.8), hi=(0.6, 0.6), lw=1.2)
    eye = Poly(oval(ex, ey + 0.2 * k, 3.1 * k, 2.9 * k))
    eye.draw(draw, fill=TOAD_EYE)

    def inside(layer):
        Ell(ex + look * 0.7, ey + 0.4 * k, 0.9 * k, 2.4 * k).draw(layer, fill=TOAD_PUPIL)
        Ell(ex + look * 0.7 - 1.3 * k, ey - 0.6 * k, 0.75 * k, 0.75 * k).draw(layer, fill=(255, 255, 255))
        top = ey - 3.4 * k + lid * 5.0 * k
        Poly([(ex - side * 4.0 * k, top + 0.8 * k), (ex + side * 4.0 * k, top - 1.4 * k), (ex + side * 4.0 * k, ey - 5.0 * k),
              (ex - side * 4.0 * k, ey - 5.0 * k)]).draw(layer, fill=TOAD)
        stroke(layer, [(ex - side * 4.0 * k, top + 0.8 * k), (ex + side * 4.0 * k, top - 1.4 * k)], 1.1 * k, TOAD_DK)

    clipped(draw, eye, inside)


def _td_pad(draw, x, y, k=1.0, tip=0.0):
    """The lily pad worn on its crown: a round leaf with a notch, its rim a shade darker, a pink flower on it."""
    pts = oval(x, y, 6.4 * k, 2.6 * k, tip)
    pad = Poly(pts[:20] + [(x + 0.4 * k, y)] + pts[23:])
    mass(draw, pad, TOAD_PAD, sh=(0.6, 0.9), hi=(0.6, 0.6), tone=TOAD_PAD_DK, lw=1.1)
    fx, fy = x - 1.6 * k, y - 1.4 * k
    petals = [Poly(lock(fx, fy + 0.6 * k, math.cos(math.radians(a)) * 2.6 * k, math.sin(math.radians(a)) * 2.0 * k - 0.6 * k, 1.1 * k, 0.4))
              for a in (200, 240, 270, 300, 340)]
    mass(draw, petals, TOAD_PETAL, sh=(0.3, 0.4), hi=None, lw=0.8)
    Ell(fx, fy + 0.2 * k, 0.9 * k, 0.7 * k).draw(draw, fill=TOAD_HEART)


def _td_throat(draw, x, y, rx, ry, glossy=True):
    """The throat's bag, pale and glossy, lined in the toad's own green (a brown line made it a plate)."""
    mass(draw, Poly(oval(x, y, rx, ry)), TOAD_PALE, sh=(1.2, 1.4), hi=None, lw=1.1, tone=(222, 222, 160), line_col=TOAD_DK,
         gloss=(x - rx * 0.35, y - ry * 0.4, rx * 0.32, ry * 0.2) if glossy else None)


def _toad_side(draw, g, cx, base, d):
    step = g.step
    K = TOAD_K
    # the crawl: a hand reaching, the weight heaved after it, the body up a little as it passes
    heave = g.k(0.0, walk=step)
    up = g.k(0.0, 0.0, -0.4, ready=1.6, strike=-0.6, walk=-1.2 if g.passing else 0.0)
    lean = g.k(0.0, 0.0, -3.0, ready=5.0, strike=-4.0, walk=-1.6 * step)
    bx = cx - d * (1.8 + g.k(0.0, ready=1.2, strike=1.6))
    by = base - 11.4 + up
    at = frame_at(bx, by, d * lean, d, K)
    swell = g.k(0.4, 0.9, 1.6, ready=0.0, strike=0.0, walk=0.5)
    gape = g.k(0.0, 0.0, 0.0, ready=0.0, strike=1.0)

    def front(near):
        reach = heave * 2.6 * (1.0 if near else -1.0)
        (sx, sy), = at([(8.6 + (0.0 if near else 2.4), 1.0)])
        hx_ = sx + d * (2.0 + reach)
        hy_ = base - 3.4 - (1.6 if reach > 0 and g.walking else 0.0) - (0.0 if near else 0.7)
        if g.ready:
            hx_ -= d * 1.2
        mass(draw, Limb([(sx, sy), ((sx + hx_) / 2.0 + d * 0.6, (sy + hy_) / 2.0), (hx_, hy_)], [4.0, 3.6, 3.0]), TOAD if near else shade(TOAD, 0.9),
             sh=(1.0, 0.6), hi=None, lw=1.2, tone=TOAD_DK, patches=[(Poly([(hx_ - 8.0, hy_ - 3.0), (hx_ + 8.0, hy_ - 3.0), (hx_ + 8.0, hy_ + 6.0),
                                                                          (hx_ - 8.0, hy_ + 6.0)]), TOAD_YG, shade(TOAD_YG, 1.0))])
        _td_foot(draw, hx_, hy_ + 0.4, 12.0 if d > 0 else 168.0, TOAD_YG, 0.95, d, 1.3, far=not near)

    def hind(near):
        slide = -heave * 2.0 * (1.0 if near else -1.0)
        (tx, ty), = at([(-10.0 + (0.0 if near else 2.4), 2.6)])
        toe = (bx - d * (5.6 - slide - (0.0 if near else 2.0)), base - 2.8 - (1.0 if slide > 0 and g.walking else 0.0) - (0.0 if near else 0.6))
        heel = (bx - d * (14.4 - (0.0 if near else 2.4)), base - 4.4)
        mid = ((heel[0] + toe[0]) / 2.0, base - 2.4 - (0.0 if near else 0.6))
        mass(draw, Limb([heel, mid, toe], [3.2, 2.6, 2.2]), TOAD_YG if near else shade(TOAD_YG, 1.0), sh=(0.0, 0.8), hi=None, lw=1.1)
        _td_foot(draw, toe[0], toe[1] + 0.3, 6.0 if d > 0 else 174.0, TOAD_YG, 0.95, d, 1.3, far=not near)

    front(False)
    hind(False)
    # the body and the head as one boulder: the back falling to the rump, the head the highest thing but the eye
    body = [Poly(at(oval(-4.4, 0.6, 17.2, 10.4 + g.breath * 0.3))), Poly(at(oval(8.2, -3.4, 11.6, 10.8))), Poly(at(oval(9.0, -12.0, 5.6, 5.0)))]
    body += [Poly(at(oval(u, v, r, r * 0.8))) for (u, v, r) in ((-2.0, -10.0, 1.9), (-9.6, -8.6, 1.8), (-16.0, -5.4, 1.7))]
    # the near thigh, folded against the flank: one mass with the body (lined round on its own it was a wheel), its crease a line
    heave_h = -heave * 2.0 * 0.4
    thigh_c = at([(-10.4 + heave_h, 3.2)])[0]
    body.append(Poly(xform(oval(0.0, 0.0, 8.4, 6.2), thigh_c[0], thigh_c[1], 24.0 if d > 0 else 156.0, 1.0, 1.0 if d > 0 else -1.0)))
    flank = Poly(at([(-26.0, 2.0), (-8.0, -0.4), (2.0, 0.6), (8.0, -1.2), (24.0, -2.0), (24.0, 14.0), (-26.0, 14.0)]))
    belly = Poly(at([(-26.0, 6.4), (-6.0, 5.6), (4.0, 4.8), (8.0, 1.6), (24.0, 1.0), (24.0, 14.0), (-26.0, 14.0)]))
    blots = [(Poly(at(oval(u, v, a, b))), TOAD_DK, shade(TOAD_DK, 0.6)) for (u, v, a, b) in ((-5.0, -6.6, 3.8, 2.4), (-12.6, -2.6, 3.0, 2.4), (3.0, -10.4, 2.8, 2.0),
                                                                                           (0.6, -3.6, 2.2, 1.7), (14.0, -9.6, 2.2, 1.5))]
    warts = [(Poly(at(oval(u, v, 1.2, 1.0))), TOAD_YG, shade(TOAD_YG, 1.0)) for (u, v) in ((-9.0, -5.6), (-17.6, -0.6), (6.4, -6.8), (-1.6, -0.8), (11.6, -13.2))]
    stripe = Poly(at(spline([(-21.0, -2.6), (-12.0, -8.2), (-2.0, -11.2), (6.0, -14.0), (6.4, -12.4), (-2.0, -9.4), (-12.0, -6.6), (-21.0, -1.2)],
                            closed=True, n=3)))
    (gx, gy), = at([(-4.6, -7.6)])
    mass(draw, body, TOAD, sh=(2.2, 2.2), hi=(1.2, 1.2), tone=TOAD_DK, gloss=(gx, gy, 4.0, 1.6),
         patches=[(flank, TOAD_YG, shade(TOAD_YG, 1.0)), (belly, TOAD_PALE, shade(TOAD_PALE, 1.1))] + blots + warts
         + [(stripe, TOAD_STRIPE, shade(TOAD_STRIPE, 1.1))])
    # the throat: a pale bag under the jaw, swelling as it breathes
    # the crease over the near thigh, up its front edge
    crease = xform(arc_pts(0.0, 0.0, 8.4, 6.2, 200, 330, 10), thigh_c[0], thigh_c[1], 24.0 if d > 0 else 156.0, 1.0, 1.0 if d > 0 else -1.0)
    stroke(draw, crease, 1.1, TOAD_DK)
    (tx_, ty_), = at([(14.6 + swell * 0.6, 2.6 + swell * 0.6)])
    _td_throat(draw, tx_, ty_, 4.6 + swell * 2.2, 4.0 + swell * 2.2)
    # the mouth: a grumpy line from the snout back under the eye; agape, the tongue out to its fat tip
    if gape > 0.3:
        mouth = Poly(at(spline([(19.6, -4.6), (12.0, -2.6), (5.0, -2.4), (12.0, 0.6), (19.0, 2.6)], closed=False, n=4)))
        cel(draw, mouth, TOAD_MOUTH, sh=None, lw=1.0)
        (m0x, m0y), (m1x, m1y) = at([(9.0, -1.2), (17.6, -1.8)])
        tip = (cx + d * 21.4, m1y - 0.6)
        mass(draw, [Limb([(m0x, m0y), (m1x, m1y + 1.0), (tip[0] - d * 2.0, tip[1] + 0.6)], [2.0, 2.2, 1.9]), Poly(oval(tip[0], tip[1], 3.4, 3.2))],
             TOAD_TONGUE, sh=(0.8, 1.0), hi=None, lw=1.2, gloss=(tip[0] - 1.0, tip[1] - 1.2, 1.1, 0.7))
        snap(draw, tip[0] + d * 1.2, tip[1] - 1.6, 0.0 if d > 0 else 180.0, r=2.2, col=(255, 248, 228))
    else:
        press = g.k(0.0, ready=1.0)
        stroke(draw, at(_bez((19.4, -5.2 + press * 0.6), (11.6, -1.4), (4.8, -3.0), 8) + [(4.0, -1.0)]), 1.5, TOAD_LIP)
        if press:
            # cheeks puffed, lips pressed
            (px, py), = at([(10.6, 0.4)])
            mass(draw, Poly(oval(px, py, 4.4, 3.4)), TOAD_YG, sh=(0.8, 0.8), hi=None, lw=1.1)
    (nx_, ny_), = at([(18.0, -8.4)])
    Ell(nx_, ny_, 0.8, 0.7).draw(draw, fill=TOAD_DK)
    lid = g.k(0.35, 0.55, 0.15, ready=0.6, strike=0.1)
    (ex, ey), = at([(9.6, -13.2)])
    _td_eye(draw, ex, ey, -d, K * 1.14, d * 0.8, lid)
    (px_, py_), = at([(1.6, -11.6)])
    _td_pad(draw, px_, py_, 0.92, d * (lean - 8.0))
    hind(True)
    front(True)


def _toad_front(draw, g, cx, base):
    step = g.step
    K = TOAD_K
    heave = g.k(0.0, walk=step)
    up = g.k(0.0, 0.0, -0.4, ready=1.4, strike=-0.4, walk=-1.2 if g.passing else 0.0)
    bx = cx + heave * 0.8
    by = base + up
    swell = g.k(0.3, 0.8, 1.5, ready=0.2, strike=0.0, walk=0.4)
    gape = g.k(0.0, ready=0.0, strike=1.0)
    # the hind feet turned out past the hands, the folded knees standing out either side
    for s in (-1, 1):
        _td_foot(draw, cx + s * 18.2, base - 5.2, 90.0 - s * 50.0, TOAD_YG, 0.85, s, far=True)
        mass(draw, Poly(oval(bx + s * 16.4, by - 10.2, 6.2, 7.6)), shade(TOAD, 0.6), sh=(1.0, 1.0), hi=None, lw=1.1, tone=TOAD_DK)
    body = [Poly(oval(bx, by - 12.6, 18.4, 11.4 + g.breath * 0.3)), Poly(oval(bx, by - 19.0, 14.6, 9.6))]
    # warts standing on its outline: a toad's knobbly skin, not a frog's smooth one
    body += [Poly(oval(bx + u, by + v, r, r * 0.85)) for (u, v, r) in ((-15.6, -19.4, 1.7), (15.8, -19.0, 1.6), (-18.6, -13.4, 1.6),
                                                                     (18.8, -12.6, 1.5), (-5.0, -28.0, 1.4), (5.2, -28.2, 1.4))]
    eyes_y = by - 27.6
    body += [Poly(oval(bx + s * 12.4, by - 21.4, 1.8, 1.5)) for s in (-1, 1)]
    jaw = Poly(_bez((bx - 19.0, by - 14.2), (bx, by - 17.4), (bx + 19.0, by - 14.2), 10) + [(bx + 24.0, by - 14.0), (bx + 24.0, by), (bx - 24.0, by),
                                                                                          (bx - 24.0, by - 14.0)])
    blots = [(Poly(oval(bx + u, by + v, a, b)), TOAD_DK, shade(TOAD_DK, 0.6)) for (u, v, a, b) in ((-6.4, -24.0, 2.6, 1.7), (-13.6, -17.6, 2.6, 2.0),
                                                                                                  (14.0, -17.2, 2.4, 1.9), (6.8, -23.6, 2.2, 1.5))]
    warts = [(Poly(oval(bx + u, by + v, 1.2, 1.0)), TOAD_YG, shade(TOAD_YG, 1.0)) for (u, v) in ((-3.8, -20.6), (4.2, -20.4), (-15.6, -12.6), (16.0, -12.2),
                                                                                                (9.6, -19.0), (-9.8, -19.6))]
    stripe = Poly([(bx - 1.3, by - 31.0), (bx + 1.3, by - 31.0), (bx + 1.7, by - 22.0), (bx + 1.0, by - 18.0), (bx - 1.0, by - 18.0), (bx - 1.7, by - 22.0)])
    glands = [(Poly(oval(bx + s_ * 13.2, by - 22.6, 3.4, 2.2, s_ * 24.0)), lit(TOAD, 0.6), TOAD) for s_ in (-1, 1)]
    chin = Poly(oval(bx, by - 8.4, 10.6, 6.0))
    mass(draw, body, TOAD, sh=(2.2, 2.0), hi=(1.2, 1.2), tone=TOAD_DK, gloss=(bx - 9.0, by - 22.0, 4.0, 1.6),
         patches=[(jaw, TOAD_YG, shade(TOAD_YG, 1.0)), (chin, TOAD_PALE, (222, 222, 160))] + blots + warts + glands
         + [(stripe, TOAD_STRIPE, shade(TOAD_STRIPE, 1.1))])
    # the hands planted either side of the throat; heaved forward in turn as it crawls
    for s in (-1, 1):
        fwd = heave * s
        lift = 1.6 if fwd > 0 else 0.0
        hx_ = bx + s * g.k(13.4, ready=14.4, strike=14.8)
        hy_ = base - 7.0 - lift
        mass(draw, Limb([(bx + s * 12.4, by - 13.6), (bx + s * 15.4, by - 10.2), (hx_, hy_)], [4.0, 3.6, 3.2]), TOAD, sh=(1.0, 0.6), hi=None,
             lw=1.2, tone=TOAD_DK)
        _td_foot(draw, hx_, hy_ + 0.3, 90.0 - s * 30.0, TOAD_YG, 1.0, s)
    # the throat, pale, swelling; the mouth from cheek to cheek over it
    if gape > 0.3:
        mouth = Poly(_bez((bx - 15.6, by - 15.6), (bx, by - 18.4), (bx + 15.6, by - 15.6), 10) +
                     _bez((bx + 14.0, by - 13.4), (bx, by - 4.0), (bx - 14.0, by - 13.4), 10))
        cel(draw, mouth, TOAD_MOUTH, sh=None, lw=1.1)
        # the tongue coming at us: its club a size up and low, over the throat
        mass(draw, [Limb([(bx, by - 13.0), (bx + 0.8, by - 9.0)], [3.0, 3.4]), Poly(oval(bx + 1.0, by - 7.0, 6.4, 5.4))], TOAD_TONGUE,
             sh=(1.0, 1.2), hi=None, lw=1.3, gloss=(bx - 1.6, by - 9.4, 2.0, 1.0))
        snap(draw, bx + 8.4, by - 9.6, 60.0, r=2.6, col=(255, 248, 228))
    else:
        if swell > 0.5:
            _td_throat(draw, bx, by - 9.0 + swell * 1.6, 7.0 + swell * 3.2, 3.6 + swell * 3.0)
        press = g.k(0.0, ready=1.0)
        stroke(draw, [(bx - 16.6, by - 12.6)] + _bez((bx - 15.6, by - 15.4 + press * 0.6), (bx, by - 17.6 + press * 1.2), (bx + 15.6, by - 15.4 + press * 0.6), 10)
               + [(bx + 16.6, by - 12.6)], 1.7, TOAD_LIP)
        if press:
            for s in (-1, 1):
                mass(draw, Poly(oval(bx + s * 13.0, by - 14.6, 4.0, 3.2)), TOAD_YG, sh=(0.8, 0.8), hi=None, lw=1.1)
    for s in (-1, 1):
        Ell(bx + s * 2.0, by - 21.0, 0.8, 0.7).draw(draw, fill=TOAD_DK)
    lid = g.k(0.35, 0.55, 0.15, ready=0.6, strike=0.1)
    _td_pad(draw, bx, eyes_y - 1.8, 1.0, -6.0)
    for s in (-1, 1):
        _td_eye(draw, bx + s * 9.0, eyes_y, s, K * 1.2, 0.0, lid)


def _toad_back(draw, g, cx, base):
    step = g.step
    heave = g.k(0.0, walk=step)
    up = g.k(0.0, 0.0, -0.4, ready=1.4, strike=-0.4, walk=-1.2 if g.passing else 0.0)
    bx = cx + heave * 0.6
    by = base + up
    # the hands beyond, out either side
    for s in (-1, 1):
        mass(draw, Poly(oval(bx + s * 17.6, by - 12.6, 4.6, 5.4)), shade(TOAD, 0.9), sh=(0.8, 0.8), hi=None, lw=1.1, tone=TOAD_DK)
    if g.strike:
        # the tongue's club up the screen beside the head
        mass(draw, [Limb([(bx + 4.0, by - 26.0), (bx + 10.0, by - 31.0)], [1.6, 1.5]), Poly(oval(bx + 11.4, by - 32.4, 2.8, 2.6))], TOAD_TONGUE,
             sh=(0.6, 0.8), hi=None, lw=1.1)
        snap(draw, bx + 13.0, by - 33.0, -60.0, r=2.4, col=(255, 248, 228))
    body = [Poly(oval(bx, by - 12.4, 18.6, 11.4 + g.breath * 0.3)), Poly(oval(bx, by - 19.4, 14.6, 9.6)), Poly(oval(bx - 8.6, by - 27.0, 5.4, 4.8)),
            Poly(oval(bx + 8.6, by - 27.0, 5.4, 4.8))]
    body += [Poly(oval(bx - 12.6, by - 22.6, 1.8, 1.5)), Poly(oval(bx + 13.0, by - 22.2, 1.8, 1.5))]
    blots = [(Poly(oval(bx + u, by + v, a, b)), TOAD_DK, shade(TOAD_DK, 0.6)) for (u, v, a, b) in ((-6.4, -19.6, 3.8, 2.8), (7.2, -17.0, 3.4, 2.6),
                                                                                                  (-1.0, -12.4, 3.0, 2.2), (2.4, -24.2, 2.6, 1.8),
                                                                                                  (-12.6, -12.6, 2.6, 2.2), (13.6, -10.6, 2.4, 2.0))]
    warts = [(Poly(oval(bx + u, by + v, 1.2, 1.0)), TOAD_YG, shade(TOAD_YG, 1.0)) for (u, v) in ((-0.6, -18.4), (3.6, -13.6), (-9.0, -14.8), (10.6, -21.6),
                                                                                                (-4.6, -25.0))]
    low = Poly([(bx - 22.0, by - 7.0), (bx, by - 5.4), (bx + 22.0, by - 7.0), (bx + 22.0, by), (bx - 22.0, by)])
    stripe = Poly([(bx - 1.4, by - 30.0), (bx + 1.4, by - 30.0), (bx + 2.0, by - 18.0), (bx + 1.6, by - 8.0), (bx, by - 6.0), (bx - 1.6, by - 8.0),
                   (bx - 2.0, by - 18.0)])
    mass(draw, body, TOAD, sh=(2.2, 2.0), hi=(1.2, 1.2), tone=TOAD_DK, gloss=(bx - 9.0, by - 20.0, 4.0, 1.6),
         patches=[(low, TOAD_YG, shade(TOAD_YG, 1.0))] + blots + warts + [(stripe, TOAD_STRIPE, shade(TOAD_STRIPE, 1.1))])
    _td_pad(draw, bx, by - 29.0, 1.0, 6.0)
    # the folded hind legs nearest, their feet turned out
    for s in (-1, 1):
        push = heave * s
        lift = 1.3 if push > 0 else 0.0
        thigh = Poly(xform(oval(0.0, 0.0, 7.2, 8.2), bx + s * 14.2, by - 8.6 - lift * 0.5, s * 14.0))
        fold = Poly([(bx + s * 6.0, by - 4.6), (bx + s * 24.0, by - 6.4), (bx + s * 24.0, by), (bx + s * 6.0, by)])
        mass(draw, thigh, TOAD, sh=(1.6, 1.6), hi=(0.9, 0.9), tone=TOAD_DK, patches=[(fold, TOAD_YG, shade(TOAD_YG, 1.0))])
        _td_foot(draw, cx + s * (15.0 + (0.8 if push < 0 else 0.0)), base - 5.6 - lift, 90.0 - s * 58.0, TOAD_YG, 1.0, s)


def draw_mob_toad(draw, ox, oy, direction, frame):
    d, back, base, cx, _ = _setup(ox, oy, direction, frame, bob=(0, 0, 0, 0))
    g = Gait(frame)
    if d:
        _toad_side(draw, g, cx, base, d)
    elif back:
        _toad_back(draw, g, cx, base)
    else:
        _toad_front(draw, g, cx, base)


# ===================================================================
# SNAPPING TURTLE -- the lakes' mob: a domed deep-teal shell, three keels of knobs and moss on it,
# thick khaki legs with claws, a big head with a hooked beak, a spiked tail
# ===================================================================

# It stands on grass and on the pale sand at the water, so the shell is a teal darker than either
# and the skin a khaki between them. Low and as wide as its tile: the shell is most of it, and the
# three keels of spikes and the saw of its back edge are what make it a snapper's and not a helmet.
# A chibi of a snapper (2026-12-10, `mob_kit`): a dome that fills the tile, its rim a band of plates,
# moss on it and hanging off it in drapes, and a head a size up on a thick neck, a hooked beak, one
# mean yellow eye under a heavy brow. It stands with its head out and hisses; it trudges in diagonal
# pairs, the shell rocking; drawn back, it pulls its head in, beak open, the shell's front raised;
# then its neck shoots out and the beak shuts.
TURT = (46, 96, 104)
TURT_LT = (118, 176, 160)
TURT_RIM = (34, 66, 86)
TURT_KEEL = (96, 150, 140)
TURT_MOSS = (152, 196, 64)
TURT_SKIN = (160, 146, 94)
TURT_SKIN_DK = (118, 104, 82)
TURT_PALE = (240, 224, 168)
TURT_BEAK = (196, 172, 110)
TURT_EYE = (255, 214, 60)
TURT_CLAW = (252, 246, 226)
TURT_MOUTH = (150, 48, 62)
TURT_TONGUE = (234, 118, 128)
TURT_LASH = (44, 34, 44)
TURT_K = 1.0


def _tu_dome(rx, ry, rim=3.0, saw=0):
    """A shell's outline in its own frame (u forward, v down; the middle of its foot at 0, 0): a dome over a rim
    that bulges a little under it; with `saw` the back of the rim (toward -u) is cut in that many teeth."""
    top = [(-rx * math.cos(math.radians(a)), -ry * math.sin(math.radians(a))) for a in range(0, 181, 10)]
    foot = []
    n = 10
    for i in range(1, n):
        t = i / float(n)
        u = rx - 2.0 * rx * t
        v = rim * math.sqrt(max(0.0, 1.0 - (u / rx) ** 2))
        foot.append((u, v))
    if saw:
        teeth = []
        for i in range(saw):
            u0 = -rx + i * 2.6
            teeth += [(u0 + 1.3, rim * 0.5 + 0.6), (u0 + 0.2, rim * 0.5 + 2.6)]
        foot = [p for p in foot if p[0] > -rx + saw * 2.6] + teeth[::-1]
    return top + foot


def _tu_knob(x, y, w, h, lean=0.0):
    """One spike of a keel standing at (x, y), as points."""
    return [(x - w, y + 0.6), (x - w * 0.35 + lean, y - h * 0.8), (x + lean * 1.2, y - h), (x + w * 0.4 + lean, y - h * 0.72), (x + w, y + 0.6)]


def _tu_keels(draw, at, knobs):
    """The keels' spikes (each (u, v, w, h, lean) in the shell's frame) as one mass, lit on their left."""
    mass(draw, [Poly(at(_tu_knob(*k))) for k in knobs], TURT_KEEL, sh=(0.9, 0.5), hi=(0.5, 0.5), tone=shade(TURT_KEEL, 1.6),
         line_col=TURT_RIM, lw=1.0)


def _tu_moss_drapes(draw, at, drapes):
    """Moss hanging off the rim: each (u, v, length) a lock down from the rim."""
    mass(draw, [Poly(at(lock(u, v, 0.4, ln, 1.6, 0.3))) for (u, v, ln) in drapes], TURT_MOSS, sh=(0.6, 0.6), hi=None, lw=1.0)


def _tu_claws(draw, x, y, ang, n=3, ln=2.6, spread=1.5):
    """Pale claws out of a foot at (x, y) along `ang` (degrees, 0 right, 90 down); unlined (all line this thin)."""
    a = math.radians(ang)
    ca, sa = math.cos(a), math.sin(a)
    nx, ny = -sa, ca
    for i in range(n):
        o = (i - (n - 1) / 2.0) * spread
        rx, ry = x + nx * o, y + ny * o
        Poly([(rx + nx * 0.75, ry + ny * 0.75), (rx + ca * ln, ry + sa * ln + 0.3), (rx - nx * 0.75, ry - ny * 0.75)]).draw(draw, fill=TURT_CLAW)


def _tu_leg(draw, top, foot, w=4.4, far=False, claws=None):
    """A thick stumpy leg from `top` to `foot`, scales across it, claws pointing `claws` degrees (None: no claws)."""
    col = shade(TURT_SKIN, 0.9) if far else TURT_SKIN
    mid = ((top[0] + foot[0]) / 2.0, (top[1] + foot[1]) / 2.0)
    mass(draw, Limb([top, mid, foot], [w, w * 0.92, w * 0.86]), col, sh=(1.0, 0.6), hi=None, lw=1.1, tone=TURT_SKIN_DK)
    if not far:
        for t in (0.55, 0.8):
            mx, my = top[0] + (foot[0] - top[0]) * t, top[1] + (foot[1] - top[1]) * t
            stroke(draw, [(mx - w * 0.5, my - 0.2), (mx + w * 0.45, my + 0.3)], 0.7, TURT_SKIN_DK)
    if claws is not None:
        _tu_claws(draw, foot[0], foot[1] + w * 0.55, claws)


def _tu_eye(draw, x, y, side, k=1.0, lid=0.0):
    """A small mean eye: a yellow bead, a dark slit, a heavy brow down toward the beak (`side` is the way the beak
    is from it on screen); `lid` narrows it."""
    bead(draw, x, y, 1.6 * k, col=TURT_EYE, ring=TURT_LASH, glint=(255, 255, 230), squash=1.0 - lid * 0.5)
    Ell(x + side * 0.2 * k, y + 0.1, 0.5 * k, 1.1 * k * (1.0 - lid * 0.5)).draw(draw, fill=TURT_LASH)
    brow(draw, x - side * 2.6 * k, y - 2.6 * k, x + side * 2.8 * k, y - (0.6 + lid * 0.6) * k, 1.4 * k, 0.5 * k, TURT_LASH)


def _tu_head_side(draw, hx, hy, d, tilt, gape, k=1.0, lid=0.0):
    """The head in profile about (hx, hy), the snout toward `d`: a big warty wedge, flat on top, narrowing to a horn
    hook over a lower jaw that `gape` drops, a mouth line back to under the eye, the eye high under its brow."""
    at = frame_at(hx, hy, d * tilt, d, k)

    def jaw(pts):
        return at(xform(pts, -2.6, 2.0, gape * 15.0))

    if gape > 0.2:
        Poly(at([(-2.0, 1.6), (9.0, 1.0)]) + jaw([(8.4, 2.6), (-1.0, 3.6)])).draw(draw, fill=TURT_MOUTH)
        Poly(jaw([(0.0, 2.8), (6.4, 2.6), (5.4, 3.6), (0.6, 3.8)])).draw(draw, fill=TURT_TONGUE)
    lower = Poly(jaw([(-4.6, 1.8), (4.0, 2.0), (9.0, 2.4), (8.4, 4.4), (3.0, 5.8), (-4.6, 5.2)]))
    mass(draw, lower, TURT_PALE, sh=(0.6, 1.0), hi=None, lw=1.1, tone=shade(TURT_PALE, 1.2))
    skull = [Poly(at(oval(-1.0, -0.2, 7.4, 5.8))),
             Poly(at(spline([(-2.0, -5.8), (4.0, -4.8), (8.6, -3.0), (11.0, -0.8), (10.8, 1.6), (6.0, 2.4), (-2.0, 2.4)], closed=False, n=4)))]
    warts = [(Poly(at(oval(u, v, r, r))), TURT_SKIN_DK) for (u, v, r) in ((-4.4, -3.0, 0.9), (-1.6, -4.4, 0.7), (-5.6, 0.6, 0.8), (-3.0, 2.0, 0.7),
                                                                         (1.4, -3.8, 0.6))]
    (gx, gy), = at([(-3.4, -3.4)])
    mass(draw, skull, TURT_SKIN, sh=(1.6, 1.6), hi=(0.9, 0.9), tone=TURT_SKIN_DK, gloss=(gx, gy, 2.6 * k, 1.1 * k), patches=warts)
    # the horn hook at the snout's tip, over the jaw
    beak = Poly(at([(7.6, -2.6), (10.2, -1.6), (11.6, 0.6), (11.0, 3.8), (9.8, 2.0), (7.4, 1.8)]))
    mass(draw, beak, TURT_BEAK, sh=(0.8, 0.8), hi=None, lw=1.1)
    if gape <= 0.2:
        stroke(draw, at([(7.6, 2.0), (3.0, 2.4), (-1.0, 1.4)]), 0.9, TURT_SKIN_DK)
    (nx_, ny_), = at([(9.8, -1.6)])
    Ell(nx_, ny_, 0.55 * k, 0.45 * k).draw(draw, fill=TURT_SKIN_DK)
    (ex, ey), = at([(3.0, -2.8)])
    _tu_eye(draw, ex, ey, d, k * 0.95, lid)
    return at


def _turtle_side(draw, g, cx, base, d):
    step = g.step
    # the head: out standing, in and out as it hisses, pulled in drawn back, shot out to snap
    reach = g.k(0.0, -1.6, 1.2, ready=-4.6, strike=4.6, walk=0.6 * abs(step))
    lift = g.k(0.0, 0.4, -1.2, ready=-1.0, strike=-0.4)
    gape = g.k(0.0, 0.0, 0.7, ready=1.8, strike=0.0)
    rock = g.k(0.0, 0.0, 0.0, ready=-4.0, strike=3.0, walk=1.6 * step)
    K = TURT_K
    sx, sy = cx - d * (3.8 + g.k(0.0, ready=-1.0, strike=2.6)), base - 7.4
    at = frame_at(sx, sy, d * rock, d, K)
    # the tail, spiked, dragging behind
    wag = g.k(0.0, 0.4, 0.8, walk=step * 1.0)
    tail = at(_bez((-13.0, -0.6), (-17.6, -0.2 + wag), (-19.6 + (2.0 if g.strike else 0.0), 3.6), 6))
    mass(draw, Limb(tail, [3.2, 2.8, 2.4, 2.0, 1.6, 1.2, 0.8]), TURT_SKIN, sh=(0.8, 0.8), hi=None, lw=1.0, tone=TURT_SKIN_DK)
    mass(draw, [Poly(_tu_knob(tail[i][0], tail[i][1] - 1.6, 1.6 - i * 0.12, 2.4 - i * 0.2, -d * 0.4)) for i in (2, 3, 4)], TURT_KEEL,
         sh=(0.6, 0.4), hi=None, tone=shade(TURT_KEEL, 1.6), line_col=TURT_RIM, lw=0.9)

    def leg(u, phase, near):
        sw = step * phase * (1.0 if near else -1.0) * 2.8
        up = 1.4 if (sw > 0 and g.walking) else 0.0
        off = 0.0 if near else 2.6
        (tx_, ty_), = at([(u + off, -1.0)])
        fx = tx_ + d * (0.8 + sw)
        fy = base - 3.0 - up - (0.0 if near else 0.7)
        if g.strike and u > 0:
            fx += d * 1.4
        if g.ready and u > 0:
            fy -= 0.8
        _tu_leg(draw, (tx_, ty_), (fx, fy), 4.6 if u < 0 else 4.2, far=not near,
                claws=(None if not near else (0.0 if d > 0 else 180.0) + d * 30.0))

    leg(9.0, 1.0, False)
    leg(-9.6, -1.0, False)
    # the neck, from under the shell's lip, and the plastron's pale edge under the rim
    hu, hv = 14.6 + reach, -3.6 + lift
    (nx0, ny0), (nx1, ny1) = at([(10.0, -2.6), (hu - 3.0, hv + 0.6)])
    mass(draw, Limb([(nx0, ny0), ((nx0 + nx1) / 2.0, (ny0 + ny1) / 2.0 + 0.4), (nx1, ny1)], [5.0, 4.6, 4.2]), TURT_SKIN, sh=(1.2, 1.2),
         hi=None, tone=TURT_SKIN_DK, lw=1.1, patches=[(Poly(at([(8.0, -1.0), (30.0, -1.0), (30.0, 9.0), (8.0, 9.0)])), TURT_PALE, shade(TURT_PALE, 1.2))])
    mass(draw, Poly(at([(-13.0, 0.6), (13.0, 0.6), (11.0, 3.6), (-11.0, 3.6)])), TURT_PALE, sh=(0.0, 1.0), hi=None, lw=1.0)
    leg(9.0, 1.0, True)
    leg(-9.6, -1.0, True)
    # the shell: a dome over a band of plates, its back edge a saw, moss on it and hanging off it
    dome = Poly(at(_tu_dome(15.6, 15.4 + g.breath * 0.3, 2.6, saw=3)))
    rim = Poly(at([(-20.0, -1.8)] + [(u, -1.8 - 0.6 * math.cos(u / 16.0 * 1.4)) for u in range(-16, 18, 4)] + [(20.0, -1.8), (20.0, 6.0), (-20.0, 6.0)]))
    moss = [(Poly(at(oval(u, v, a, b))), TURT_MOSS, shade(TURT_MOSS, 1.2)) for (u, v, a, b) in ((-5.6, -14.0, 4.8, 2.0), (-9.2, -11.6, 2.8, 1.8),
                                                                                                 (4.0, -14.4, 3.0, 1.4), (8.6, -6.0, 2.4, 1.4))]
    (gx, gy), = at([(-6.4, -10.0)])
    mass(draw, dome, TURT, sh=(2.4, 2.4), hi=(1.4, 1.4), hi_tone=TURT_LT, gloss=(gx, gy, 4.0, 1.6),
         patches=[(rim, TURT_RIM, shade(TURT_RIM, 0.8))] + moss)
    for u in (-11.0, -5.6, 0.0, 5.6, 11.0):
        stroke(draw, at([(u, -1.4), (u * 1.03, 1.2)]), 0.8, (70, 120, 124))
    # the keels: the top one along the dome's crest, the near one along its flank
    knobs = []
    for i, u in enumerate((-10.6, -5.0, 0.8, 6.6)):
        v = -15.4 * math.sqrt(max(0.0, 1.0 - (u / 15.6) ** 2))
        knobs.append((u, v + 1.4, 2.9, 4.4 + (0.5 if i == 1 else 0.0), -0.7))
    for u in (-8.6, -2.8, 3.2, 8.6):
        v = -8.8 * math.sqrt(max(0.0, 1.0 - (u / 15.6) ** 2))
        knobs.append((u, v + 0.6, 2.4, 3.2, -0.5))
    _tu_keels(draw, at, knobs)
    _tu_moss_drapes(draw, at, ((-12.6, -2.4, 3.4), (-7.4, -1.6, 4.2), (9.6, -1.8, 3.0)))
    (hx, hy), = at([(hu, hv)])
    hat = _tu_head_side(draw, hx, hy, d, g.k(0.0, 4.0, -8.0, ready=-14.0, strike=6.0) + rock, gape, 1.14, lid=g.k(0.0, 0.6, 0.0, ready=0.0))
    if g.strike:
        (px, py), = hat([(7.4, 2.2)])
        snap(draw, px, py, 0.0 if d > 0 else 180.0, r=2.8, col=(255, 248, 228))


def _tu_face(draw, g, hx, hy, k, gape, lid):
    """The head coming at the camera: a wide, flat, warty wedge, two mean eyes at its top corners under heavy
    brows, the snout coming at us in its middle with the horn's hook under it, and a mouth across the whole head,
    its corners down."""
    if gape > 0.2:
        mouth = Poly(oval(hx, hy + 3.4 * k + gape * 1.0, 7.0 * k, 1.2 * k + gape * 1.5))
        cel(draw, mouth, TURT_MOUTH, sh=None, lw=0.9)
        Ell(hx, hy + 4.4 * k + gape * 1.9, 3.4 * k, 0.8 * k + gape * 0.5).draw(draw, fill=TURT_TONGUE)
    drop = gape * 2.6
    jaw = Poly(spline([(hx - 8.6 * k, hy + 1.0 * k + drop * 0.6), (hx - 5.4 * k, hy + 5.0 * k + drop), (hx, hy + 6.2 * k + drop),
                       (hx + 5.4 * k, hy + 5.0 * k + drop), (hx + 8.6 * k, hy + 1.0 * k + drop * 0.6)], closed=False, n=4))
    mass(draw, jaw, TURT_PALE, sh=(0.8, 1.0), hi=None, lw=1.1, tone=shade(TURT_PALE, 1.2))
    skull = [Poly(oval(hx, hy - 0.4 * k, 10.4 * k, 5.6 * k)), Poly(oval(hx, hy + 1.4 * k, 6.4 * k, 4.2 * k))]
    warts = [(Poly(oval(hx + u * k, hy + v * k, r * k, r * k)), TURT_SKIN_DK) for (u, v, r) in ((-7.0, -1.6, 0.9), (-3.6, -4.0, 0.8), (7.2, -1.2, 0.8),
                                                                                                 (3.4, -4.2, 0.7), (-8.6, 1.4, 0.7), (8.8, 1.6, 0.7),
                                                                                                 (0.2, -4.6, 0.6))]
    mass(draw, skull, TURT_SKIN, sh=(1.8, 1.6), hi=(0.9, 0.9), tone=TURT_SKIN_DK, gloss=(hx - 4.4 * k, hy - 3.0 * k, 2.6 * k, 1.0 * k), patches=warts)
    if gape <= 0.2:
        stroke(draw, [(hx - 9.4 * k, hy + 2.8 * k), (hx - 6.0 * k, hy + 1.6 * k), (hx - 2.2 * k, hy + 2.6 * k)], 0.9, TURT_SKIN_DK)
        stroke(draw, [(hx + 9.4 * k, hy + 2.8 * k), (hx + 6.0 * k, hy + 1.6 * k), (hx + 2.2 * k, hy + 2.6 * k)], 0.9, TURT_SKIN_DK)
    # the snout's end, nostrils on it, and the horn's hook under it
    beak = Poly([(hx - 2.4 * k, hy + 0.0 * k), (hx + 2.4 * k, hy + 0.0 * k), (hx + 2.6 * k, hy + 2.4 * k), (hx + 1.0 * k, hy + 3.6 * k),
                 (hx, hy + 5.4 * k + drop * 0.2), (hx - 1.0 * k, hy + 3.6 * k), (hx - 2.6 * k, hy + 2.4 * k)])
    mass(draw, beak, TURT_BEAK, sh=(0.8, 0.6), hi=None, lw=1.1)
    for s in (-1, 1):
        Ell(hx + s * 1.1 * k, hy - 1.2 * k, 0.5 * k, 0.45 * k).draw(draw, fill=TURT_SKIN_DK)
        _tu_eye(draw, hx + s * 6.8 * k, hy - 2.4 * k, -s, k * 0.95, lid)


def _turtle_front(draw, g, cx, base):
    step = g.step
    rock = g.k(0.0, walk=step * 2.4)
    K = TURT_K
    sx, sy = cx - step * 0.5, base - 9.4 + g.k(0.0, ready=-1.0, strike=0.6)

    def place(pts):
        return xform(pts, sx, sy, rock)

    # the shell behind and over everything, its rim's plates toward us
    dome = Poly(place(_tu_dome(21.6, 17.0 + g.breath * 0.3, 4.6)))
    rim = Poly(place([(-24.0, -3.0)] + [(u, -2.4 - 1.0 * math.cos(u / 21.6 * 1.4)) for u in range(-21, 23, 3)] + [(24.0, -3.0), (24.0, 8.0), (-24.0, 8.0)]))
    moss = [(Poly(place(oval(u, v, a, b))), TURT_MOSS, shade(TURT_MOSS, 1.2)) for (u, v, a, b) in ((-8.6, -12.6, 5.0, 2.2), (-13.0, -9.0, 3.0, 1.8),
                                                                                                    (9.6, -11.6, 3.6, 1.6))]
    mass(draw, dome, TURT, sh=(2.4, 2.2), hi=(1.4, 1.4), hi_tone=TURT_LT, gloss=(sx - 9.0, sy - 11.0, 4.4, 1.6),
         patches=[(rim, TURT_RIM, shade(TURT_RIM, 0.8))] + moss)
    for u in (-17.0, -11.4, -5.6, 5.6, 11.4, 17.0):
        y = 3.6 * math.sqrt(max(0.0, 1.0 - (u / 21.6) ** 2))
        stroke(draw, place([(u, -2.0 - 0.8 * math.cos(u / 21.6 * 1.4)), (u * 1.03, y + 0.6)]), 0.8, (70, 120, 124))
    knobs = [(0.0, -16.4, 3.4, 5.4, 0.0), (0.0, -10.4, 3.4, 4.6, 0.0)]
    for s in (-1, 1):
        knobs += [(s * 8.6, -13.6, 2.8, 4.2, s * 0.7), (s * 13.2, -9.2, 2.9, 4.2, s * 0.9), (s * 17.0, -3.8, 2.8, 3.8, s * 1.0)]
    _tu_keels(draw, place, knobs)
    _tu_moss_drapes(draw, place, ((-15.0, -0.6, 4.4), (-9.4, 1.4, 5.0), (13.0, 0.4, 4.2)))
    # the fore legs out to the tile's edges, claws forward
    for s in (-1, 1):
        fwd = step * s
        up = 1.4 if fwd > 0 else 0.0
        fx = cx + s * g.k(18.0, ready=19.4, strike=17.4)
        _tu_leg(draw, (cx + s * 12.0, base - 7.4), (fx, base - 3.4 - up), 4.4, claws=90.0 - s * 12.0)
    # the head under the rim, nearest: pulled in and up drawn back, thrown at us (a size up, low) to snap
    k = g.k(1.3, 1.24, 1.34, ready=1.14, strike=1.44)
    hx = cx + step * 0.6
    hy = base - 9.6 + g.k(0.0, -0.6, 0.4, ready=-2.6, strike=1.6) + (0.4 if g.walking and not g.passing else 0.0)
    _tu_face(draw, g, hx, hy, k, g.k(0.0, 0.0, 0.6, ready=1.8, strike=0.0), g.k(0.0, 0.6, 0.0))
    if g.strike:
        snap(draw, hx + 9.6, hy + 4.6, 60.0, r=2.8, col=(255, 248, 228))


def _turtle_back(draw, g, cx, base):
    step = g.step
    rock = g.k(0.0, walk=step * 2.4)
    K = TURT_K
    sx, sy = cx - step * 0.5, base - 6.8

    def place(pts):
        return xform(pts, sx, sy, rock)

    # the head beyond, ducked out of sight; its snap up the screen beside the shell
    if g.strike:
        snap(draw, cx + 14.0, base - 28.6, -60.0, r=2.8, col=(255, 248, 228))
    # the fore legs beyond, then the hind legs nearest
    for s in (-1, 1):
        mass(draw, Poly(oval(sx + s * 19.6, base - 9.0, 3.4, 3.8)), shade(TURT_SKIN, 0.9), sh=(0.6, 0.6), hi=None, lw=1.0, tone=TURT_SKIN_DK)
    for s in (-1, 1):
        up = 1.4 if step * s > 0 else 0.0
        _tu_leg(draw, (cx + s * 11.6, base - 6.4), (cx + s * 17.0, base - 3.0 - up), 4.6, claws=None)
    dome = Poly(place(_tu_dome(21.0, 17.6 + g.breath * 0.3, 5.0)))
    # the back of the rim, a saw of plates nearest us
    rim = Poly(place([(-24.0, -3.4)] + [(u, -2.8 - 1.0 * math.cos(u / 21.0 * 1.4)) for u in range(-21, 23, 3)] + [(24.0, -3.4), (24.0, 9.0), (-24.0, 9.0)]))
    moss = [(Poly(place(oval(u, v, a, b))), TURT_MOSS, shade(TURT_MOSS, 1.2)) for (u, v, a, b) in ((9.0, -13.0, 5.0, 2.2), (13.4, -9.4, 3.0, 1.8),
                                                                                                    (-9.4, -11.2, 3.4, 1.6))]
    mass(draw, dome, TURT, sh=(2.4, 2.2), hi=(1.4, 1.4), hi_tone=TURT_LT, gloss=(sx - 8.6, sy - 11.6, 4.4, 1.6),
         patches=[(rim, TURT_RIM, shade(TURT_RIM, 0.8))] + moss)
    teeth = []
    for i in range(-3, 4):
        u = i * 5.6
        y = 5.0 * math.sqrt(max(0.0, 1.0 - (u / 21.0) ** 2))
        teeth.append(Poly(place([(u - 2.6, y - 0.6), (u, y + 2.2), (u + 2.6, y - 0.6)])))
    mass(draw, teeth, TURT_RIM, sh=None, hi=None, lw=1.0)
    knobs = [(0.0, -17.0, 3.2, 5.0, 0.0), (0.0, -11.2, 3.4, 4.6, 0.0), (0.0, -5.2, 3.6, 4.6, 0.0)]
    for s in (-1, 1):
        knobs += [(s * 8.2, -13.2, 2.6, 4.0, s * 0.6), (s * 12.2, -8.0, 2.8, 4.0, s * 0.8), (s * 15.6, -2.4, 2.8, 3.8, s * 0.9)]
    _tu_keels(draw, place, knobs)
    _tu_moss_drapes(draw, place, ((-13.0, 1.6, 3.0), (15.6, 0.0, 3.6)))
    # the tail, spiked, swept round on the ground to one side
    swing = g.k(0.0, 0.6, 1.2, ready=-1.0, strike=1.6, walk=step * 1.4)
    tail = _bez((cx + 1.0, base - 3.4), (cx + 4.0 + swing, base + 0.6), (cx + 9.0 + swing * 1.4, base - 0.6), 6)
    mass(draw, Limb(tail, [3.0, 2.8, 2.4, 2.0, 1.6, 1.2, 0.8]), TURT_SKIN, sh=(0.8, 0.8), hi=None, lw=1.0, tone=TURT_SKIN_DK)
    mass(draw, [Poly(_tu_knob(tail[i][0], tail[i][1] - 1.4, 1.5 - i * 0.12, 2.2 - i * 0.2, 0.3)) for i in (1, 3)], TURT_KEEL,
         sh=(0.6, 0.4), hi=None, tone=shade(TURT_KEEL, 1.6), line_col=TURT_RIM, lw=0.9)


def draw_mob_turtle(draw, ox, oy, direction, frame):
    d, back, base, cx, _ = _setup(ox, oy, direction, frame, bob=(0, 0, 0, 0))
    g = Gait(frame)
    if d:
        _turtle_side(draw, g, cx, base, d)
    elif back:
        _turtle_back(draw, g, cx, base)
    else:
        _turtle_front(draw, g, cx, base)


MOB_WILDWOOD_DRAW_FUNCTIONS = {
    'mob_stag': draw_mob_stag,
    'mob_sporeling': draw_mob_sporeling,
    'mob_toad': draw_mob_toad,
    'mob_turtle': draw_mob_turtle,
}


def main():
    for name, draw_func in MOB_WILDWOOD_DRAW_FUNCTIONS.items():
        generate_character(name, draw_func=draw_func)


if __name__ == "__main__":
    main()
