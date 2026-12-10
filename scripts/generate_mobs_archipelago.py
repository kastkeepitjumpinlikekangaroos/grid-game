#!/usr/bin/env python3
"""The mobs of the Archipelago's sub-areas (design/mmo.md, *Mobs*): one for each of its lands besides the
zone's first, the Reef Crab, which is in generate_mobs_north.py.

A mob is a character nobody plays (common/model/roster/Mobs.scala): it has a sheet as every
character has, four facings by eight poses, drawn with the same kit and held to the same rules
(scripts/SPRITES.md), and is read at a glance as a creature of its ground and not as a player.

Four here, each made to hold on the ground of its own land and to be nobody in the roster, nor
the red crab of the reef beside them, and each laying its poses out itself (`mob_kit`: SPRITES.md,
*A mob's own poses*):

- the Panther, of the jungle, fast and light: low and long, black with a blue-violet sheen along
  its back, a big round-eared head, two yellow eyes, a fang over its lip, a long tail held up in a
  hook. It lopes (stretched out, then gathered under an arched back), yawns standing, crouches
  with its ears flat to pounce, and pounces with a fore paw raking;
- the Mudskipper, of the tide flats, fast and light: an olive-brown fish out of the water, propped
  on two fins like arms, a big blunt head with two gold goggles standing on top of it (one always
  looking somewhere else), a thick-lipped frown, a tall teal sail of a fin spotted pale, its tail
  dragging behind. It skips, flares its sail and rolls an eye down standing, rears back with its
  cheeks full, and lunges spitting;
- the Monitor Lizard, of the grassy dunes, slow and heavy: as wide as its tile and flat to the
  ground, dark grey-green banded with yellow speckle, knobbly scutes along its spine, splayed legs
  with long dark claws, a thick tail curled round beside it, a big wedge of a head with a crooked
  grin, venom hanging off its lip, a loose throat, a forked tongue. It flicks its tongue standing,
  walks in diagonal pairs, rears its head up with its throat swollen to hiss, and lunges low;
- the Bull Seal, of the coves, slow and heavy: an elephant seal reared up on its fore-flippers, a
  slab of slate grey-brown blubber as tall as the frame tapering to its tail flippers, a paler
  chest, a scarred neck in rolls, a big head that is all drooping nose over two short tusks, a
  starfish stuck to its flank. It humps along, roars with its nose blown up, rears up roaring, and
  flops forward onto its chest with its jaws wide.

None of the four has the roster's big eye (`ms_eye`): a cat's slit in yellow, a gold ball in a
turret of skin, an amber bead under a brow, a small dark bead in a fold.

    python3 scripts/generate_mobs_archipelago.py      # -> sprites/mob_*.png for these (run from the repo's root)
    python3 scripts/generate_mobs.py            # every mob
"""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from sprite_base import (
    Ell, Limb, Poly, arc_pts, bez as _bez, burst, creature_setup as _setup, generate_character, ink, lit, mix,
    shade, slash, stroke,
)
from mob_kit import Gait, bead, brow, dust, fang, frame_at, lock, mass, oval, snap, spline

STILL = (0, 0, 0, 0)


def _turn(pts, cu, cv, deg):
    """Points of a part's own frame turned `deg` degrees about (cu, cv) in it (positive swings its front down): a
    jaw dropped open about its hinge."""
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    return [(cu + (u - cu) * c - (v - cv) * s, cv + (u - cu) * s + (v - cv) * c) for (u, v) in pts]


# ===================================================================
# PANTHER -- the Archipelago's jungle: a black panther, low and long, a blue-violet sheen along
# its back, a big round-eared head, burning yellow eyes, a fang over its lip, a long tail in a hook
# ===================================================================

# Black on bright grass is the easy part; the hard one is that three darks are one blob, so it is
# two tones and a light: the coat, its shadow side, and a sheen (the blue-violet a black coat
# throws back) as a hard rim along everything's upper edge and a crescent on the shoulder and the
# haunch. Kept apart from the Wolf and the Jackal by having no muzzle to speak of, round ears, a tail
# as long as its body. A chibi of a black panther (2026-12-10, `mob_kit`): its head a size up
# (`PAN_K`), yellow eyes with a slit under a scowl, a pink nose, pale whisker spots, **one fang
# always showing over its lip**, and its tail held up in a hook like a question mark over its back.
# It lopes (stretched out, gathered under an arched back), yawns standing (its jaws wide, the fangs
# out, its eyes shut), crouches to pounce with its rump up and its ears flat, snarling, and pounces
# off its hind legs with a fore paw raking.
PAN = (40, 38, 66)
PAN_DK = (25, 23, 44)
PAN_FAR = (30, 28, 52)
PAN_SHEEN = (108, 112, 198)
PAN_MUZZLE = (74, 70, 112)
PAN_NOSE = (214, 126, 158)
PAN_EAR_IN = (132, 98, 154)
PAN_EYE = (255, 222, 48)
PAN_PUPIL = (22, 18, 34)
PAN_MOUTH = (136, 36, 70)
PAN_TONGUE = (238, 120, 150)
PAN_CLAW = (236, 232, 244)
PAN_INK = ink(PAN)
PAN_K = 1.42        # the head a size up: a cat is read by its face and its ears


def _pan_eye(draw, ex, ey, s, k=1.0, shut=0.0, glare=0.0):
    """A cat's eye: a yellow almond, its outer corner (on the side `s`) the higher, a slit for a pupil, a scowl
    over it (`glare` pulls it down). Not the roster's big eye: this is an animal. `shut` closes it to a line."""
    if shut > 0.8:
        stroke(draw, [(ex - s * 2.2 * k, ey + 0.2 * k), (ex, ey + 0.8 * k), (ex + s * 2.2 * k, ey)], 0.9, PAN_EYE)
    else:
        o = 1.0 - shut
        Poly([(ex - s * 2.5 * k, ey + 0.9 * k * o), (ex - s * 1.0 * k, ey - 1.1 * k * o), (ex + s * 1.0 * k, ey - 1.7 * k * o),
              (ex + s * 2.7 * k, ey - 1.3 * k * o), (ex + s * 1.4 * k, ey + 1.0 * k * o), (ex - s * 0.6 * k, ey + 1.4 * k * o)]).draw(draw, fill=PAN_EYE)
        Ell(ex + s * 0.2 * k, ey - 0.1 * k, 0.55 * k, 1.35 * k * o).draw(draw, fill=PAN_PUPIL)
        Ell(ex - s * 0.9 * k, ey - 0.5 * k * o, 0.42 * k, 0.42 * k * o).draw(draw, fill=(255, 255, 240))
    brow(draw, ex + s * 2.9 * k, ey - (2.4 + glare * 0.2) * k, ex - s * 2.2 * k, ey - (1.2 - glare * 0.6) * k, 1.2 * k, 0.45 * k, PAN_DK)


def _pan_tail(draw, pts, w0=2.6, w1=1.7, col=PAN):
    """A long tail through `pts`, thick at its root and still thick at its tip: one mass, its rim the sheen."""
    tp = spline(pts, closed=False, n=4)
    mass(draw, Limb(tp, [w0 + (w1 - w0) * i / float(len(tp) - 1) for i in range(len(tp))]), col, sh=(0.8, 0.8), tone=PAN_DK, hi=(0.7, 0.9),
         hi_tone=PAN_SHEEN, lw=1.1)


def _pan_paw(draw, x, y, d=0, r=2.6, far=False, claws=False):
    """A round paw on the ground (toes toward `d`, 0 head-on); `claws` out, three pale hooks."""
    if claws:
        for i in range(3):
            if d:
                fang(draw, x + d * (r * 0.6), y - 1.0 + i * 0.9, d * 1.8, 0.6, 0.45, PAN_CLAW)
            else:
                fang(draw, x + (i - 1) * 1.2, y + r * 0.4, (i - 1) * 0.3, 1.6, 0.45, PAN_CLAW)
    mass(draw, Ell(x + d * 0.8, y, r, r * 0.68), PAN_FAR if far else PAN, sh=(0.0, 0.6), tone=PAN_DK, hi=None, lw=1.0)


def _pan_head_side(draw, g, hx, hy, d, tilt, k, gape=0.0, ears=0.0, shut=0.0, glare=0.0):
    """The head in profile about (hx, hy), the nose toward `d`: a round skull, a short muzzle, round ears (`ears` -1
    flattens them back), a yellow eye under a scowl, a pink nose, a fang over the lip; `gape` opens the jaw."""
    at = frame_at(hx, hy, d * tilt, d, k)
    hinge = (0.6, 2.0)
    jdeg = gape * 34.0
    # the far ear, beyond the skull
    mass(draw, Poly(at(oval(0.6 - ears * 1.2, -4.4 + ears * 0.4, 2.0, 2.3, -20.0 - ears * 40.0))), PAN_FAR, sh=None, hi=None, lw=1.0)
    if gape > 0.2:
        inside = Poly(at([(0.0, 1.0), (6.6, 1.6)]) + at(_turn([(6.0, 2.8), (2.0, 3.6), (0.0, 2.6)], hinge[0], hinge[1], jdeg)))
        mass(draw, inside, PAN_MOUTH, sh=None, hi=None, lw=0.8)
        (tx, ty), = at(_turn([(3.4, 2.8)], hinge[0], hinge[1], jdeg * 0.7))
        Ell(tx, ty, 1.8 * k, 0.8 * k).draw(draw, fill=PAN_TONGUE)
        jaw = Poly(at(_turn(spline([(0.0, 2.2), (5.8, 2.6), (5.6, 3.8), (1.6, 4.6), (-1.6, 4.0)], n=3), hinge[0], hinge[1], jdeg)))
        mass(draw, jaw, PAN, sh=(0.6, 0.6), tone=PAN_DK, hi=None, lw=1.0)
        for (u, ln) in ((5.2, 1.8), (2.6, 1.2)):
            (rx, ry), (tx, ty) = at([(u, 1.6), (u - 0.2, 1.6 + ln)])
            fang(draw, rx, ry, tx - rx, ty - ry, 0.55 * k, PAN_CLAW)
            (rx, ry), (tx, ty) = at(_turn([(u - 0.2, 2.8), (u - 0.1, 2.8 - ln * 0.8)], hinge[0], hinge[1], jdeg))
            fang(draw, rx, ry, tx - rx, ty - ry, 0.5 * k, PAN_CLAW)
    skull = [Poly(at(oval(0.0, 0.0, 5.6, 5.0))), Poly(at(oval(3.8, 1.6, 3.4, 2.5, -6.0))), Poly(at(oval(1.0, 2.6, 4.2, 2.4)))]
    (gx, gy), = at([(-1.4, -2.6)])
    mass(draw, skull, PAN, sh=(1.4, 1.4), tone=PAN_DK, hi=(1.0, 1.1), hi_tone=PAN_SHEEN, gloss=(gx, gy, 2.0 * k, 1.0 * k),
         patches=[(Poly(at(oval(5.0, 2.0, 2.6, 1.8))), PAN_MUZZLE, shade(PAN_MUZZLE, 0.6))])
    (nx_, ny_), = at([(7.0, 0.6)])
    mass(draw, Poly(oval(nx_, ny_, 1.2 * k, 0.95 * k)), PAN_NOSE, sh=None, hi=None, lw=0.7)
    for (u, v) in ((4.8, 1.8), (5.8, 2.4), (4.4, 2.8)):
        (px, py), = at([(u, v)])
        Ell(px, py, 0.3 * k, 0.3 * k).draw(draw, fill=(180, 176, 220))
    if gape <= 0.2:
        stroke(draw, at([(6.8, 1.6), (5.6, 2.8), (3.8, 3.0), (2.2, 2.6)]), 0.7, PAN_INK)
        # the fang over its lip
        (rx, ry), (tx, ty) = at([(5.0, 2.6), (5.2, 4.4)])
        fang(draw, rx, ry, tx - rx, ty - ry, 0.6 * k, PAN_CLAW)
    (ex, ey), = at([(2.4, -0.8)])
    _pan_eye(draw, ex, ey, -d, k, shut=shut, glare=glare)
    # the near ear, round, pink inside; laid flat back to pounce
    ear = Poly(at(oval(-2.4 - ears * 1.6, -4.2 + ears * 0.6, 2.6, 2.8, -20.0 - ears * 50.0)))
    mass(draw, ear, PAN, sh=(0.6, 0.6), tone=PAN_DK, hi=(0.5, 0.6), hi_tone=PAN_SHEEN, lw=1.0,
         patches=[(Poly(at(oval(-2.2 - ears * 1.6, -3.8 + ears * 0.6, 1.4, 1.6, -20.0 - ears * 50.0))), PAN_EAR_IN, shade(PAN_EAR_IN, 0.6))])
    return at


def _panther_side(draw, g, cx, base, d):
    step = g.step
    # the lope: stretched out (1), passing over its legs, arched (2), gathered under (3); crouched to pounce; off the
    # ground, stretched, to strike
    stretch = g.k(0.0, ready=-1.0, strike=2.6, walk=1.6 if step > 0 else (-1.4 if step < 0 else -0.4))
    arch = g.k(0.0, 0.0, 0.4, ready=0.0, strike=-0.6, walk=1.6 if g.passing else (1.2 if step < 0 else 0.0))
    rise = g.k(0.0, ready=-3.2, strike=2.6, walk=1.2 if g.passing else 0.0)
    lean = g.k(0.0, 0.0, -2.0, ready=7.0, strike=-6.0, walk=2.0 * step)
    bx = cx - d * (2.4 - (1.6 if g.strike else 0.0))
    by = base - 12.6 - rise
    at = frame_at(bx, by, d * lean, d, 1.12)
    # the tail: up in a hook over its back standing; lashing low and out behind as it crouches; streaming as it
    # pounces; swinging as it lopes
    flick = g.k(0.0, 1.0, -1.0, walk=step * 1.4)
    if g.ready:
        tail = [(-10.0, -2.0), (-15.0, -1.4), (-18.6, -3.2), (-19.4, -7.2), (-17.0, -9.0)]
    elif g.strike:
        tail = [(-10.0, -2.0), (-15.0, -3.4), (-18.0, -6.2), (-19.0, -10.0), (-17.4, -12.2)]
    else:
        tail = [(-10.0, -2.4), (-15.2, -4.4), (-17.6 - flick * 0.4, -10.0), (-16.6 - flick, -15.4), (-13.2 - flick * 1.4, -17.2),
                (-11.4 - flick * 1.2, -15.0)]
    _pan_tail(draw, at(tail))

    def leg(near, front):
        col = PAN if near else PAN_FAR
        u0 = (6.4 + stretch * 0.6 if front else -7.6 - stretch * 0.3) + (0.0 if near else 1.6)
        (hx0, hy0), = at([(u0, 2.4)])
        claws = False
        if g.strike:
            if front:
                fx, fy = hx0 + d * (6.6 if near else 5.0), by + (2.6 if near else 5.6)
                claws = True
            else:
                fx, fy = hx0 - d * (7.4 if near else 6.0), base - (0.6 if near else 1.2)
        elif g.ready:
            fx, fy = hx0 + d * (2.4 if front else -2.4), base
        else:
            sw = (stretch * 2.8 if front else -stretch * 2.6) + (0.8 if near else -0.8) * (1.0 if front else -1.0) * abs(step)
            fx = hx0 + d * sw
            lift = 2.0 if (g.passing and front != near) else 0.0
            fy = base - lift - (0.0 if near else 0.6)
        if front:
            knee = ((hx0 + fx) / 2.0 - d * 0.6, (hy0 + fy) / 2.0)
            mass(draw, Limb([(hx0, hy0), knee, (fx, fy - 1.8)], [3.2, 2.3, 2.0]), col, sh=(0.8, 0.0), tone=PAN_DK, hi=None, lw=1.0)
        else:
            knee = ((hx0 + fx) / 2.0 + d * 1.8, (hy0 + fy) / 2.0 - 0.6)
            hock = (fx - d * 1.6, fy - 3.4)
            mass(draw, Limb([(hx0, hy0), knee, hock, (fx, fy - 1.6)], [4.2, 2.8, 2.2, 2.0]), col, sh=(0.8, 0.0), tone=PAN_DK, hi=None, lw=1.0)
        _pan_paw(draw, fx, fy - 1.4, d, r=2.5 if near else 2.2, far=not near, claws=claws)

    leg(False, False)
    leg(False, True)
    breath = g.breath * 0.4
    body = [Poly(at(spline([(-11.4, 0.8), (-10.6, -3.6 - arch * 0.4), (-4.0, -5.2 - arch - breath), (3.0, -5.0 - arch * 0.6 - breath),
                            (8.4, -5.6), (11.0, -2.4), (10.0, 3.0), (5.0, 4.4), (-2.0, 3.4 - arch * 0.4), (-8.0, 4.4), (-11.0, 3.6)], n=4)))]
    blades = Poly(at(oval(5.4, -5.2 - arch * 0.4, 3.4, 2.2)))
    sheen = [(Poly(at(oval(-7.4, -1.4, 3.8, 3.6))), PAN, PAN_DK), (Poly(at(oval(5.0, -1.0, 3.6, 3.4))), PAN, PAN_DK)]
    crescents = [(Poly(at(arc_pts(u, -1.2, 4.2, 4.0, 200, 290, 8) + arc_pts(u, -1.2, 2.8, 2.6, 290, 200, 8))), PAN_SHEEN, shade(PAN_SHEEN, 0.8))
                 for u in (-7.4, 5.0)]
    mass(draw, body + [blades], PAN, sh=(1.6, 1.6), tone=PAN_DK, hi=(1.1, 1.3), hi_tone=PAN_SHEEN, patches=sheen + crescents)
    leg(True, False)
    leg(True, True)
    # the head, carried low before the shoulder; up and yawning; down and snarling to pounce; thrown forward
    hdx = 10.4 + stretch * 0.8
    hdy = g.k(-3.6, -4.4, -6.6, ready=-1.2, strike=-4.4) + (0.4 if g.walking and not g.passing else 0.0)
    tilt = g.k(0.0, -6.0, -26.0, ready=8.0, strike=-6.0, walk=2.0 * step) - lean
    gape = g.k(0.0, 0.2, 1.3, ready=0.6, strike=1.0)
    ears = g.k(0.0, 0.3, -0.2, ready=-1.0, strike=-0.6)
    (hx, hy), = at([(hdx, hdy)])
    _pan_head_side(draw, g, hx, hy, d, tilt + lean, PAN_K, gape, ears, shut=g.k(0.0, 0.0, 1.0), glare=g.k(0.0, ready=1.0, strike=1.0))
    if g.strike:
        # the near fore paw's rake: three claw marks ahead of it
        (px, py), = at([(14.6 + stretch * 0.4, 4.0)])
        slash(draw, px - d * 3.0, py - 2.0, 4.6, -70.0 if d > 0 else 250.0, 40.0 if d > 0 else 140.0, (236, 232, 255), width=2.0,
              rim=(70, 60, 140))
    if g.ready:
        dust(draw, bx - d * 10.0, base - 0.4, k=0.36, col=(196, 230, 150))


def _pan_face(draw, g, hx, hy, k, gape=0.0, ears=0.0, shut=0.0, glare=0.0, tip=0.0):
    """The face coming at the camera: a round head a size up, round ears out to the sides (`ears` -1 flat), yellow
    eyes under a scowl, a short muzzle, a pink nose, whisker spots, a fang showing; `gape` opens the jaws, `tip`
    tips the face up (the yawn)."""
    def H(u, v):
        return (hx + u * k, hy + v * k)

    def P(pts):
        return Poly([H(u, v) for (u, v) in pts])

    for s in (-1, 1):
        ear = P(oval(s * (5.4 - ears * 1.4), -4.8 + ears * 1.2 - tip * 0.6, 2.8, 3.0 + ears * 0.4, s * (20.0 - ears * 40.0)))
        mass(draw, ear, PAN, sh=(0.6, 0.6), tone=PAN_DK, hi=(0.5, 0.6), hi_tone=PAN_SHEEN, lw=1.0,
             patches=[(P(oval(s * (5.4 - ears * 1.4), -4.4 + ears * 1.2 - tip * 0.6, 1.5, 1.7, s * (20.0 - ears * 40.0))), PAN_EAR_IN,
                       shade(PAN_EAR_IN, 0.6))])
    jaw = gape * 3.0
    if gape > 0.2:
        mass(draw, P(spline([(-3.6, 2.4 - tip), (0.0, 2.8 - tip), (3.6, 2.4 - tip), (2.8, 3.8 + jaw - tip), (0.0, 4.6 + jaw - tip),
                             (-2.8, 3.8 + jaw - tip)], n=3)), PAN_MOUTH, sh=None, hi=None, lw=0.8)
        Ell(*H(0.0, 3.6 + jaw * 0.8 - tip), 1.8 * k, 0.9 * k).draw(draw, fill=PAN_TONGUE)
        mass(draw, P(oval(0.0, 5.2 + jaw - tip, 3.4, 1.4)), PAN, sh=(0.4, 0.6), tone=PAN_DK, hi=None, lw=1.0)
        for s in (-1, 1):
            (rx, ry) = H(s * 2.0, 2.4 - tip)
            fang(draw, rx, ry, 0.0, 1.8 * k, 0.55 * k, PAN_CLAW)
            (rx, ry) = H(s * 1.8, 4.6 + jaw - tip)
            fang(draw, rx, ry, 0.0, -1.3 * k, 0.5 * k, PAN_CLAW)
    head = [P(oval(0.0, -0.4 - tip * 0.6, 7.2, 6.2)), P(oval(-3.2, 2.6 - tip * 0.8, 3.4, 2.8)), P(oval(3.2, 2.6 - tip * 0.8, 3.4, 2.8))]
    mass(draw, head, PAN, sh=(1.4, 1.4), tone=PAN_DK, hi=(1.0, 1.1), hi_tone=PAN_SHEEN, gloss=(hx - 3.2 * k, hy - 3.8 * k - tip * k, 2.2 * k, 1.0 * k),
         patches=[(P(oval(s * 2.4, 2.8 - tip * 0.8, 2.4, 1.8)), PAN_MUZZLE, shade(PAN_MUZZLE, 0.6)) for s in (-1, 1)])
    for s in (-1, 1):
        for (u, v) in ((2.0, 2.6), (3.2, 3.0), (2.4, 3.6)):
            Ell(*H(s * u, v - tip * 0.8), 0.3 * k, 0.3 * k).draw(draw, fill=(180, 176, 220))
        _pan_eye(draw, *H(s * 3.2, -1.2 - tip * 0.9), s, k * 0.92, shut=shut, glare=glare)
    mass(draw, P([(-1.5, 0.8 - tip * 0.8), (1.5, 0.8 - tip * 0.8), (0.0, 2.4 - tip * 0.8)]), PAN_NOSE, sh=None, hi=None, lw=0.7)
    if gape <= 0.2:
        stroke(draw, [H(0.0, 2.4), H(0.0, 3.2)], 0.6, PAN_INK)
        stroke(draw, [H(-2.6, 3.6), H(-1.2, 4.0), H(0.0, 3.2), H(1.2, 4.0), H(2.6, 3.6)], 0.7, PAN_INK)
        (rx, ry) = H(-1.4, 3.8)
        fang(draw, rx, ry, 0.1, 1.7 * k, 0.6 * k, PAN_CLAW)


def _panther_front(draw, g, cx, base):
    step = g.step
    crouch = g.k(0.0, 0.0, -0.4, ready=3.2, strike=-1.4, walk=-1.0 if g.passing else 0.0)
    by = base - 12.0 + crouch
    sw = g.k(0.0, walk=step * 1.6)
    # the tail up behind, its hook over one shoulder
    flick = g.k(0.0, 1.6, -2.2, ready=2.0, strike=-1.0, walk=step * 2.6)
    _pan_tail(draw, [(cx + 3.0, by - 1.0), (cx + 11.0, by - 4.0), (cx + 14.6 + flick * 0.4, by - 11.0), (cx + 12.6 + flick, by - 17.4),
                     (cx + 8.4 + flick * 1.2, by - 18.6), (cx + 7.4 + flick * 1.2, by - 15.6)], col=PAN_FAR)
    # the haunches beyond, their paws showing either side
    for s in (-1, 1):
        lift = 2.0 if step * s > 0 else 0.0
        mass(draw, Poly(oval(cx + s * 7.6 + sw * 0.4, by - 0.6 - crouch * 0.6, 4.8, 5.4)), PAN_FAR, sh=None, hi=(0.5, 0.8), hi_tone=PAN, lw=1.0)
        _pan_paw(draw, cx + s * 9.6, base - 3.8 - lift, r=2.2, far=True)
    # the shoulders, the blades standing over them and working as it lopes; high as it crouches
    blades = g.k(0.0, ready=2.6, strike=-0.6)
    sho = [Poly(oval(cx + sw * 0.6, by - 1.6, 11.4, 7.0 + g.breath * 0.3))] + [Poly(oval(cx + sw * 0.6 + s * 6.8, by - 5.8 - blades + step * s * 1.8, 5.0, 3.8))
                                                                             for s in (-1, 1)]
    mass(draw, sho, PAN, sh=(1.6, 1.4), tone=PAN_DK, hi=(1.0, 1.3), hi_tone=PAN_SHEEN)
    # the fore legs; braced wide to pounce; thrown up either side of the head, claws out, as it strikes
    for s in (-1, 1):
        fwd = step * s
        lift = 2.6 if fwd < 0 else 0.0
        if g.strike:
            px, py = cx + s * 12.6, by - 4.6
            mass(draw, Limb([(cx + s * 6.0, by + 0.6), (cx + s * 10.4, by - 1.6), (px, py + 1.4)], [3.2, 2.6, 2.2]), PAN, sh=(0.8, 0.0), tone=PAN_DK,
                 hi=(0.6, 0.6), hi_tone=PAN_SHEEN, lw=1.0)
            for i in range(3):
                fang(draw, px + s * (0.6 + i * 0.4) + (i - 1) * 0.9, py - 1.4, (i - 1) * 0.4, -2.0, 0.5, PAN_CLAW)
            _pan_paw(draw, px, py, r=2.7)
            continue
        fx = cx + s * g.k(5.8, ready=8.0)
        fy = base - lift
        mass(draw, Limb([(cx + s * 5.6, by + 0.4), (fx, fy - 2.0)], [3.2, 2.6]), PAN, sh=(0.8, 0.0), tone=PAN_DK, hi=None, lw=1.0)
        _pan_paw(draw, fx, fy - 1.5, r=2.9)
    k = g.k(PAN_K * 1.12, ready=PAN_K * 1.12, strike=PAN_K * 1.2)
    hx = cx + sw
    hy = by + 1.4 + g.k(0.0, -0.4, -1.4, ready=-3.0, strike=-4.4) + (0.4 if g.walking and not g.passing else 0.0)
    _pan_face(draw, g, hx, hy, k, gape=g.k(0.0, 0.2, 1.3, ready=0.6, strike=1.0), ears=g.k(0.0, 0.3, -0.2, ready=-1.0, strike=-0.6),
              shut=g.k(0.0, 0.0, 1.0), glare=g.k(0.0, ready=1.0, strike=1.0), tip=g.k(0.0, 0.4, 1.4))
    if g.strike:
        slash(draw, cx - 4.0, by - 4.0, 9.0, 200.0, 280.0, (236, 232, 255), width=2.2, rim=(70, 60, 140))
    if g.ready:
        dust(draw, cx + 11.0, base - 0.4, k=0.36, col=(196, 230, 150))


def _panther_back(draw, g, cx, base):
    step = g.step
    crouch = g.k(0.0, 0.0, -0.4, ready=2.2, strike=-1.4, walk=-1.0 if g.passing else 0.0)
    by = base - 12.4 + crouch
    sw = g.k(0.0, walk=step * 1.6)
    # beyond: the head over the shoulders, ears up (laid flat as it crouches); the fore paws either side
    hx = cx + sw * 1.2
    hy = by - 10.4 - crouch * 0.6 + g.k(0.0, -1.0, -2.6, ready=2.2, strike=-1.8)
    ears = g.k(0.0, 0.3, -0.2, ready=-1.0, strike=-0.6)
    k = PAN_K
    if g.strike:
        # the paws thrown up beyond either side of the head, claws out, and the rake beyond
        for s in (-1, 1):
            px, py = hx + s * 9.6, hy - 2.6
            mass(draw, Limb([(cx + s * 5.6, by - 4.0), (px, py + 1.6)], [3.0, 2.4]), PAN_FAR, sh=None, hi=(0.5, 0.6), hi_tone=PAN_SHEEN, lw=1.0)
            _pan_paw(draw, px, py, r=2.4, far=True)
        slash(draw, hx + 6.0, hy - 6.0, 6.0, 200.0, 300.0, (236, 232, 255), width=2.0, rim=(70, 60, 140))
    for s in (-1, 1):
        mass(draw, Poly(oval(hx + s * (5.4 - ears * 1.4), hy - 4.6 + ears * 1.2, 2.7 * k / 1.3, 2.9 * k / 1.3, s * (20.0 - ears * 40.0))), PAN, sh=(0.6, 0.6),
             tone=PAN_DK, hi=(0.5, 0.6), hi_tone=PAN_SHEEN, lw=1.0)
    mass(draw, Poly(oval(hx, hy, 6.6 * k / 1.2, 5.4 * k / 1.2)), PAN, sh=(1.2, 1.2), tone=PAN_DK, hi=(0.9, 1.0), hi_tone=PAN_SHEEN)
    if not g.strike:
        for s in (-1, 1):
            lift = 2.2 if step * s > 0 else 0.0
            mass(draw, Limb([(cx + sw + s * 6.6, by - 4.0), (cx + sw + s * 7.8, base - 4.4 - lift)], [2.6, 2.2]), PAN_FAR, sh=None, hi=None, lw=1.0)
            _pan_paw(draw, cx + sw + s * 7.8, base - 3.6 - lift, r=2.3, far=True)
    # the back running away from us: the shoulder blades working, a sheen down the spine's sides
    sho = [Poly(oval(cx + sw * 0.8, by - 3.0, 9.0, 6.0))] + [Poly(oval(cx + sw * 0.8 + s * 5.4, by - 6.4 + step * s * 1.8 - crouch * 0.4, 4.4, 3.4))
                                                         for s in (-1, 1)]
    mass(draw, sho, PAN, sh=(1.4, 1.2), tone=PAN_DK, hi=(1.0, 1.3), hi_tone=PAN_SHEEN)
    # the hind legs, nearest, under the hams
    for s in (-1, 1):
        lift = 2.6 if step * s < 0 else 0.0
        fx = cx + sw * 0.4 + s * g.k(6.4, ready=7.4, strike=7.0)
        mass(draw, Limb([(cx + sw * 0.4 + s * 6.0, by + 1.0), (fx, base - 2.0 - lift)], [3.6, 2.8]), PAN, sh=(0.8, 0.0), tone=PAN_DK, hi=None, lw=1.0)
        _pan_paw(draw, fx, base - 1.5 - lift, r=3.0)
    breath = g.breath * 0.3
    rump = [Poly(oval(cx + sw * 0.4, by + 0.6, 10.2, 7.0 + breath)), Poly(oval(cx + sw * 0.4 - 5.6, by + 3.0 - step * 0.8, 5.2, 5.4)),
            Poly(oval(cx + sw * 0.4 + 5.6, by + 3.0 + step * 0.8, 5.2, 5.4))]
    crescents = [(Poly(arc_pts(cx + s * 5.6, by + 2.4, 5.0, 5.0, 200, 290, 8) + arc_pts(cx + s * 5.6, by + 2.4, 3.4, 3.4, 290, 200, 8)), PAN_SHEEN,
                  shade(PAN_SHEEN, 0.8)) for s in (-1, 1)]
    mass(draw, rump, PAN, sh=(1.6, 1.6), tone=PAN_DK, hi=(1.1, 1.3), hi_tone=PAN_SHEEN, patches=crescents)
    stroke(draw, [(cx, by + 4.6), (cx, by + 8.0)], 0.8, PAN_INK)
    # the tail, off the top of the rump to one side, up in its hook
    flick = g.k(0.0, 1.6, -2.2, ready=2.0, strike=-1.0, walk=step * 2.6)
    if g.ready:
        tail = [(cx + 2.0, by - 2.0), (cx + 9.0, by - 3.0), (cx + 14.0, by - 5.0), (cx + 16.6, by - 9.4), (cx + 14.6 + flick * 0.4, by - 12.0)]
    else:
        tail = [(cx + 2.0, by - 2.6), (cx + 9.6, by - 5.0), (cx + 13.4 + flick * 0.4, by - 11.6), (cx + 11.6 + flick, by - 18.0),
                (cx + 7.6 + flick * 1.2, by - 19.0), (cx + 6.6 + flick * 1.2, by - 16.2)]
    _pan_tail(draw, tail)
    if g.ready:
        dust(draw, cx - 9.0, base - 0.4, k=0.36, col=(196, 230, 150))


def draw_mob_panther(draw, ox, oy, direction, frame):
    d, back, base, cx, _ = _setup(ox, oy, direction, frame, bob=STILL)
    g = Gait(frame)
    if d:
        _panther_side(draw, g, cx, base, d)
    elif back:
        _panther_back(draw, g, cx, base)
    else:
        _panther_front(draw, g, cx, base)


# ===================================================================
# MUDSKIPPER -- the Archipelago's tide flats: a fish out of water, propped on two fins like arms,
# goggling gold eyes on top of a big blunt head, a wide sulking mouth, a tall spotted sail of a fin
# ===================================================================

# Its ground is pale sand, so the fish is the dark of wet mud (olive-brown, cream only underneath,
# inside its own line) and its fins are what is seen first: a sail of deep teal spotted pale, the
# same teal in the fans of its two arm-fins and its tail, and in spots along its flank. The eyes
# stand on the head in turrets of its own skin, gold with a round dark pupil: the Reef Crab's are
# white balls on red stalks, and nothing else of this is a crab's (long where that is wide, brown
# where it is red, a fin where it has claws). A chibi of a mudskipper (2026-12-10, `mob_kit`): the
# head a size up (`MUD_K`) and most of it, the goggles bigger, **one of them always looking off
# somewhere else**, a thick-lipped frown, cheeks that fill with water to spit. It skips (propped up on
# its arms, up off the mud, down with its arms reached out ahead), flares its sail and rolls an eye down
# to wet it standing, rears back on its tail with its cheeks full, and lunges spitting.
MUD = (106, 92, 58)
MUD_DK = (74, 62, 54)
MUD_FAR = (86, 74, 54)
MUD_BELLY = (238, 218, 164)
MUD_SPOT = (72, 210, 196)
MUD_FIN = (36, 132, 150)
MUD_FIN_DK = (26, 86, 116)
MUD_FIN_SPOT = (158, 244, 222)
MUD_EYE = (252, 206, 72)
MUD_PUPIL = (36, 26, 40)
MUD_MOUTH = (82, 36, 44)
MUD_LIP = (150, 118, 84)
MUD_WATER = (150, 220, 255)
MUD_WATER_RIM = (40, 110, 170)
MUD_K = 1.42        # the head a size up: a mudskipper is its goggles, its frown and its sail


def _mud_fan(draw, pts, rays, far=False, spots=()):
    """A fin's fan: one teal mass through `pts` (a smooth outline), its rays from the root (`rays` are (root, tip)
    pairs), pale `spots` (x, y, r) on it."""
    fin = Poly(spline(pts, n=3))
    mass(draw, fin, shade(MUD_FIN, 0.6) if far else MUD_FIN, sh=(0.8, 0.8), hi=(0.5, 0.5), lw=1.0,
         patches=[(Ell(x, y, r, r), MUD_FIN_SPOT, shade(MUD_FIN_SPOT, 0.8)) for (x, y, r) in spots])
    for a, b in rays:
        stroke(draw, [a, b], 0.55, MUD_FIN_DK)


def _mud_eye(draw, x, y, look=(0.0, 0.0), k=1.0, far=False, back=False, shut=0.0):
    """A goggle in its turret: a dome of the fish's own skin, a big gold ball looking out of it (`look` moves the
    pupil), a round dark pupil and a glint; `shut` rolls it down into its turret (a lid of skin over it). From
    behind, the dome alone."""
    col = MUD_FAR if far else MUD
    mass(draw, Ell(x, y + 0.6 * k, 3.4 * k, 3.0 * k), col, sh=(0.6, 0.6), hi=(0.4, 0.4), lw=1.0)
    if back:
        mass(draw, Ell(x, y - 0.6 * k, 3.0 * k, 2.8 * k), col, sh=(0.8, 0.8), hi=(0.5, 0.5), lw=1.0)
        return
    r = 2.7 * k
    ball = Ell(x, y - 0.4 * k, r, r)
    ball.draw(draw, fill=ink(MUD_EYE))
    Ell(x, y - 0.4 * k, r - 0.7, r - 0.7).draw(draw, fill=shade(MUD_EYE, 0.6) if far else MUD_EYE)
    if shut < 0.9:
        px, py = x + look[0] * 1.0 * k, y - 0.2 * k + look[1] * 0.8 * k
        Ell(px, py, 1.25 * k, 1.35 * k).draw(draw, fill=MUD_PUPIL)
        Ell(px - 0.5 * k, py - 0.6 * k, 0.45 * k, 0.45 * k).draw(draw, fill=(255, 255, 255))
    if shut > 0.05:
        # the turret's skin drawn up over the ball from below
        lid = Poly(arc_pts(x, y - 0.4 * k, r + 0.3, r + 0.3, 0, 180, 10) +
                   arc_pts(x, y - 0.4 * k + r * (1.0 - 2.0 * shut), r + 0.3, r * 0.5, 180, 0, 10))
        mass(draw, lid, col, sh=None, hi=None, lw=0.9)


def _mud_sail(draw, root0, root1, tips, spots, flare=1.0, far=False):
    """The first dorsal fin: its root from `root0` (front) to `root1`, its rays' ends `tips` from front to back,
    stood up by `flare` (0 laid down along the back, 1 standing): a rounded fan, each ray's spine standing a little
    past its edge; pale spots; a ray to each tip."""
    n = len(tips)
    roots = [(root0[0] + (root1[0] - root0[0]) * i / float(n - 1), root0[1] + (root1[1] - root0[1]) * i / float(n - 1)) for i in range(n)]
    tips = [(r[0] + (t[0] - r[0]) * (0.75 + 0.25 * flare), r[1] + (t[1] - r[1]) * flare) for t, r in zip(tips, roots)]
    edge = spline(tips, closed=False, n=4)
    shapes = [Poly([root0] + edge + [root1])]
    for t, r in zip(tips, roots):
        dx, dy = t[0] - r[0], t[1] - r[1]
        ln = math.hypot(dx, dy) or 1.0
        shapes.append(Poly(lock(t[0] - dx / ln * 1.2, t[1] - dy / ln * 1.2, dx / ln * 2.6, dy / ln * 2.6, 0.9, 0.1)))
    mass(draw, shapes, shade(MUD_FIN, 0.6) if far else MUD_FIN, sh=(1.0, 1.0), hi=(0.6, 0.6), lw=1.0,
         patches=[(Ell(x, y, r, r), MUD_FIN_SPOT, shade(MUD_FIN_SPOT, 0.8)) for (x, y, r) in spots])
    for t, r in zip(tips, roots):
        stroke(draw, [(r[0] + (t[0] - r[0]) * 0.2, r[1] + (t[1] - r[1]) * 0.2), (r[0] + (t[0] - r[0]) * 0.92, r[1] + (t[1] - r[1]) * 0.92)], 0.55,
               MUD_FIN_DK)


def _mud_splash(draw, x, y, ang, k=1.0):
    """The spit leaving its mouth at (x, y) along `ang`: a burst of water and two drops flung after it (the game
    draws the spit's flight)."""
    burst(draw, x, y, 3.0 * k, MUD_WATER, points=6, rot=ang, rim=MUD_WATER_RIM, fat=1.4)
    a = math.radians(ang)
    for (f, side, r) in ((2.4, 1.0, 0.9), (1.6, -1.0, 0.7)):
        px = x - math.cos(a) * f + math.sin(a) * side * 2.4
        py = y - math.sin(a) * f - math.cos(a) * side * 2.4
        Ell(px, py, r + 0.45, r + 0.5).draw(draw, fill=MUD_WATER_RIM)
        Ell(px, py, r, r * 1.1).draw(draw, fill=MUD_WATER)


def _mud_side(draw, g, cx, base, d):
    step = g.step
    # the skip: propped up on its arms (1), up off the mud (2), down with its arms reached out ahead (3)
    up = g.k(0.0, ready=0.0, strike=2.6, walk=2.8 if g.passing else (0.8 if step > 0 else 0.0))
    rear = g.k(0.0, 0.6, 1.2, ready=4.6, strike=0.4, walk=2.0 if step > 0 else (-1.0 if step < 0 else 1.2))
    lunge = g.k(0.0, ready=-1.6, strike=1.4, walk=-0.6 if step > 0 else (1.4 if step < 0 else 0.4))
    flick = g.k(0.0, 0.6, 1.2, ready=2.6, strike=-1.0, walk=2.4 if g.passing else (-0.6 if step < 0 else 0.6))
    flare = g.k(0.75, 0.9, 1.0, ready=1.0, strike=0.8, walk=0.7)
    bx = cx + d * (0.4 + lunge)
    by = base - 5.6 - up
    tilt = -rear * 2.4
    at = frame_at(bx, by, d * tilt, d, 1.12)

    def arm(far):
        off = 2.4 if far else 0.0
        (sx_, sy_), = at([(6.0 + off, 1.0)])
        reach_ = g.k(4.0, ready=5.6, strike=6.4, walk=2.2 if step > 0 else (7.2 if step < 0 else 5.0))
        hx_ = sx_ + d * (reach_ + off * 0.4)
        hy_ = base - 1.4 - (0.8 if far else 0.0) - (2.6 if (g.passing or g.strike) else 0.0)
        elbow = ((sx_ + hx_) / 2.0 + d * 0.6, (sy_ + hy_) / 2.0 + 1.2)
        mass(draw, Limb([(sx_, sy_), elbow, (hx_, hy_)], [2.6, 2.2, 1.8]), MUD_FAR if far else MUD, sh=(0.6, 0.4), hi=None, lw=1.0)
        fan = [(hx_ - d * 1.2, hy_ - 1.4), (hx_ + d * 2.6, hy_ - 2.2), (hx_ + d * 5.0, hy_ - 0.6), (hx_ + d * 4.6, hy_ + 1.2), (hx_ - d * 1.2, hy_ + 1.2)]
        _mud_fan(draw, fan, [((hx_, hy_ - 0.2), (hx_ + d * 3.8, hy_ - 1.0)), ((hx_, hy_ + 0.2), (hx_ + d * 4.0, hy_ + 0.4))], far)

    arm(True)
    # the tail's fan, and the second dorsal low along the tail
    t = flick
    tail_fan = at([(-14.0, -1.6 - t * 0.4), (-19.6, -5.4 - t * 1.4), (-21.4, -1.8 - t * 1.2), (-19.8, 1.8 - t * 0.6), (-14.0, 1.0 - t * 0.3)])
    _mud_fan(draw, tail_fan, [tuple(at([(-15.0, -0.6 - t * 0.4), (-19.4, -3.0 - t * 1.2)])), tuple(at([(-15.0, 0.0 - t * 0.3), (-19.6, 0.4 - t * 0.6)]))],
             spots=[tuple(at([(-18.6, -1.4 - t * 0.9)])[0]) + (0.9,)])
    _mud_fan(draw, at([(-5.6, -3.4), (-8.4, -7.2 - flare * 1.0), (-13.4, -4.6 - t * 0.4 - flare * 0.6), (-14.6, -1.6 - t * 0.4)]),
             [tuple(at([(-8.0, -3.6), (-9.0, -6.2 - flare)])), tuple(at([(-10.8, -2.8), (-12.4, -4.6 - flare * 0.6)]))])
    # the sail, standing along the back over the shoulders
    _mud_sail(draw, at([(5.0, -6.6)])[0], at([(-6.4, -3.6)])[0],
              at([(5.4, -16.6), (2.2, -19.4), (-1.6, -18.6), (-5.0, -15.2), (-8.0, -9.4)]),
              [tuple(at([(2.0, -12.6)])[0]) + (1.4,), tuple(at([(-1.6, -12.6)])[0]) + (1.5,), tuple(at([(-4.6, -9.8)])[0]) + (1.2,),
               tuple(at([(0.6, -16.4)])[0]) + (1.0,)], flare=flare)
    # the body, tapering back from under the head to the tail
    breath = g.breath * 0.4
    body = spline([(4.0, -6.4 - breath), (-2.0, -5.4), (-8.0, -3.6), (-14.4, -1.8 - t * 0.3), (-14.4, 1.0 - t * 0.2), (-6.0, 1.8), (2.0, 2.2),
                   (6.0, 1.6)], n=4)
    belly = [(-16.0, 0.0), (-6.0, 0.2), (2.0, 0.4), (8.0, -0.2), (8.0, 6.0), (-16.0, 6.0)]
    spots = [(Poly(at(oval(u, v, 1.2, 1.0))), MUD_SPOT, shade(MUD_SPOT, 1.0)) for (u, v) in ((-1.6, -3.4), (-6.0, -2.4), (-10.4, -1.2), (1.6, -1.2))]
    mass(draw, Poly(at(body)), MUD, sh=(1.4, 1.4), hi=(0.9, 0.9), patches=[(Poly(at(belly)), MUD_BELLY, shade(MUD_BELLY, 1.0))] + spots)
    # the head: big and blunt at the front, raised as it rears; the far goggle beyond, the near one on top
    k = MUD_K
    hat = frame_at(*at([(6.0, -3.4)])[0], ang=d * (tilt - g.k(0.0, -2.0, -6.0, ready=-12.0, strike=4.0)), d=d, k=k)
    puff = g.k(0.0, 0.0, 0.3, ready=1.0, strike=0.0)
    gape = g.k(0.0, ready=0.0, strike=1.0)
    look = g.k(1.0, 0.6, -0.4, ready=1.0, strike=1.0)
    (fx, fy), = hat([(1.8, -6.8)])
    _mud_eye(draw, fx, fy, look=(d * 0.8, -0.4), k=k * 0.86, far=True, shut=g.k(0.0, 0.0, 0.0))
    if gape > 0.2:
        inside = Poly(hat(oval(6.4, 1.8, 2.2, 1.6 + gape * 1.0)))
        mass(draw, inside, MUD_MOUTH, sh=None, hi=None, lw=0.9)
    skull = [Poly(hat(spline([(-5.6, -2.0), (-3.4, -5.8), (1.4, -7.0), (5.4, -5.4), (7.6, -1.8), (7.4, 2.4), (4.6, 4.8), (0.0, 5.2), (-4.6, 3.6)], n=4)))]
    cheek = Poly(hat(oval(2.6, 2.2, 3.6 + puff * 1.6, 2.6 + puff * 1.4)))
    (gx, gy), = hat([(-0.6, -3.6)])
    mass(draw, skull + ([cheek] if puff > 0.1 else []), MUD, sh=(1.6, 1.4), hi=(1.0, 1.0), gloss=(gx, gy, 2.2 * k, 1.0 * k),
         patches=[(Poly(hat([(-6.0, 2.4), (2.0, 3.2 + puff), (8.0, 1.6), (8.0, 8.0), (-6.0, 8.0)])), MUD_BELLY, shade(MUD_BELLY, 1.0)),
                  (Poly(hat(oval(-2.4, -1.0, 1.1, 0.9))), MUD_SPOT, shade(MUD_SPOT, 1.0))])
    if gape <= 0.2:
        # the frown: a thick lip, its corner drawn well down
        lip = hat([(7.4, 0.4), (6.6, 1.6), (4.6, 2.2), (2.0, 2.8), (0.6, 3.8)])
        stroke(draw, lip, 1.6, MUD_LIP)
        stroke(draw, lip, 0.8, MUD_MOUTH)
    else:
        stroke(draw, hat(arc_pts(6.4, 1.8, 2.4, 1.8 + gape * 1.0, 0, 360, 14)), 1.2, MUD_LIP)
    # the gill's line
    stroke(draw, hat(_bez((-2.8, -3.0), (-4.2, 0.0), (-2.4, 3.2), 5)), 0.6, ink(MUD))
    (ex, ey), = hat([(-0.4, -7.2)])
    _mud_eye(draw, ex, ey, look=(d * look, 0.0 if look > 0 else 0.6), k=k, shut=g.k(0.0, 0.3, 1.0))
    arm(False)
    if g.strike:
        (sx, sy), = hat([(8.6, 1.6)])
        _mud_splash(draw, sx, sy, 0.0 if d > 0 else 180.0)


def _mud_front(draw, g, cx, base):
    step = g.step
    up = g.k(0.0, ready=0.0, strike=2.0, walk=2.6 if g.passing else (0.8 if step > 0 else 0.0))
    rear = g.k(0.0, 0.4, 0.8, ready=3.6, strike=-0.6, walk=1.2 if step > 0 else (-0.8 if step < 0 else 0.6))
    flick = g.k(0.0, 0.6, 1.2, ready=2.0, strike=-1.0, walk=step * 1.4)
    flare = g.k(0.75, 0.9, 1.0, ready=1.0, strike=0.8, walk=0.7)
    hx = cx + step * 0.4
    hy = base - 10.4 - up - rear
    k = MUD_K * 1.12
    f = k / 1.42

    def S(x, y):
        """A point of the sail, laid out for a head of 1.42, scaled to this one about the head's middle."""
        return (hx + (x - hx) * f, hy + (y - hy) * f)

    # the tail trailing off to one side behind, its fan up
    w = flick
    _mud_fan(draw, [(cx + 8.6, base - 6.4 - up * 0.4), (cx + 15.4 + w, base - 10.2 - w * 0.6), (cx + 17.6 + w, base - 6.8 - w * 0.4),
                    (cx + 15.6 + w, base - 3.4), (cx + 8.6, base - 3.6)],
             [((cx + 10.2, base - 5.4), (cx + 15.0 + w, base - 8.4 - w * 0.4)), ((cx + 10.2, base - 4.8), (cx + 15.2 + w, base - 5.0))],
             spots=[(cx + 14.6 + w, base - 6.8 - w * 0.3, 0.9)])
    mass(draw, Limb([(cx, base - 8.0 - up), (cx + 5.6, base - 6.8 - up * 0.6), (cx + 10.0, base - 5.2)], [5.6, 4.2, 2.4], cap=False), MUD_FAR,
         sh=(0.8, 0.8), hi=None, lw=1.0)
    # the sail behind the head, turned a little so its spotted face shows, standing between the goggles
    sw = g.k(0.0, walk=-step * 0.8)
    _mud_sail(draw, S(hx - 3.6, hy - 6.0 * 1.42), S(hx + 4.6, hy - 5.0 * 1.42),
              [S(hx - 3.8 + sw, hy - 18.6), S(hx - 1.0 + sw, hy - 22.0), S(hx + 2.2 + sw, hy - 21.0), S(hx + 4.8 + sw, hy - 17.4), S(hx + 6.4 + sw, hy - 12.0)],
              [S(hx - 0.6 + sw, hy - 16.4) + (1.4,), S(hx + 2.8 + sw, hy - 14.6) + (1.4,), S(hx + 0.6 + sw, hy - 19.4) + (1.1,)], flare=flare)
    # the arm-fins, elbows out either side, fans on the mud; thrown forward as it skips, spread to rear back
    for s in (-1, 1):
        reach_ = g.k(12.0, ready=13.4, strike=13.8, walk=10.6 if step * s > 0 else 13.6)
        lift = 2.4 if (g.passing or g.strike) else (1.2 if step * s > 0 else 0.0)
        shx, shy = hx + s * 6.6 * f, hy + 3.0 * f
        hx_, hy_ = cx + s * reach_, base - 1.6 - lift
        mass(draw, Limb([(shx, shy), (cx + s * (reach_ - 1.2), hy_ - 3.4), (hx_, hy_)], [2.8, 2.4, 2.0]), MUD, sh=(0.6, 0.4), hi=None, lw=1.0)
        fan = [(hx_ - s * 1.4, hy_ - 1.4), (hx_ + s * 3.0, hy_ - 2.2), (hx_ + s * 5.2, hy_ - 0.6), (hx_ + s * 4.4, hy_ + 1.4), (hx_ - s * 1.4, hy_ + 1.4)]
        _mud_fan(draw, fan, [((hx_, hy_ - 0.2), (hx_ + s * 3.6, hy_ - 1.0)), ((hx_, hy_ + 0.3), (hx_ + s * 3.8, hy_ + 0.6))])
    # the head: a big blunt dome, cream under its frown, the goggles on top
    puff = g.k(0.0, 0.0, 0.3, ready=1.0, strike=0.0)
    gape = g.k(0.0, ready=0.0, strike=1.0)

    def H(u, v):
        return (hx + u * k, hy + v * k)

    head = [Poly(oval(hx, hy, 8.6 * k, 6.2 * k))]
    if puff > 0.1:
        head += [Poly(oval(hx + s * (6.4 + puff) * k, hy + 1.8 * k, (2.6 + puff * 1.6) * k, (2.6 + puff * 1.2) * k)) for s in (-1, 1)]
    frown = [H(-7.4, 1.6), H(-4.4, 2.6), H(0.0, 2.2), H(4.4, 2.6), H(7.4, 1.6)]
    belly = Poly([H(-12.0, 2.4), H(-4.4, 3.2), H(0.0, 2.8), H(4.4, 3.2), H(12.0, 2.4), H(12.0, 10.0), H(-12.0, 10.0)])
    spots = [(Poly(oval(*H(u, v), 1.2 * k, 1.0 * k)), MUD_SPOT, shade(MUD_SPOT, 1.0)) for (u, v) in ((-5.6, -2.6), (5.4, -3.0), (-7.2, 0.0), (7.2, -0.4))]
    mass(draw, head, MUD, sh=(1.8, 1.6), hi=(1.0, 1.0), gloss=(hx - 3.6 * k, hy - 3.2 * k, 2.4 * k, 1.0 * k),
         patches=[(belly, MUD_BELLY, shade(MUD_BELLY, 1.0))] + spots)
    if gape > 0.2:
        mass(draw, Poly(oval(*H(0.0, 2.6), 3.0 * k, (1.4 + gape) * k)), MUD_MOUTH, sh=None, hi=None, lw=0.9)
        stroke(draw, arc_pts(*H(0.0, 2.6), 3.2 * k, (1.6 + gape) * k, 0, 360, 16), 1.2, MUD_LIP)
    else:
        stroke(draw, frown, 1.7, MUD_LIP)
        stroke(draw, frown, 0.8, MUD_MOUTH)
        for s in (-1, 1):
            stroke(draw, [H(s * 7.4, 1.6), H(s * 8.2, 3.0)], 0.8, MUD_MOUTH)
    # the goggles on top: the left one looking at you, the right one off somewhere else
    look = g.k(1.0, 0.6, -0.4, ready=1.0, strike=1.0)
    _mud_eye(draw, *H(-3.8, -5.6), look=(0.2, 0.6), k=k * 0.98, shut=g.k(0.0, 0.0, 0.0))
    _mud_eye(draw, *H(3.8, -5.6), look=(0.8 * look, -0.6 if look > 0 else 0.4), k=k * 0.98, shut=g.k(0.0, 0.3, 1.0))
    if g.strike:
        _mud_splash(draw, hx - 3.4, hy + 6.6, 120.0)


def _mud_back(draw, g, cx, base):
    step = g.step
    up = g.k(0.0, ready=0.0, strike=2.0, walk=2.6 if g.passing else (0.8 if step > 0 else 0.0))
    rear = g.k(0.0, 0.4, 0.8, ready=3.6, strike=-0.6, walk=1.2 if step > 0 else (-0.8 if step < 0 else 0.6))
    flick = g.k(0.0, 0.6, 1.2, ready=2.0, strike=-1.0, walk=step * 1.6)
    flare = g.k(0.75, 0.9, 1.0, ready=1.0, strike=0.8, walk=0.7)
    hx = cx - step * 0.6
    hy = base - 12.6 - up - rear
    k = MUD_K * 1.12
    # beyond: the arm-fins out either side under the head
    for s in (-1, 1):
        reach_ = g.k(12.6, ready=13.6, strike=14.0, walk=11.0 if step * s < 0 else 13.6)
        lift = 2.0 if (g.passing or g.strike) else (1.0 if step * s < 0 else 0.0)
        hx_, hy_ = cx + s * reach_, base - 3.6 - lift
        mass(draw, Limb([(hx + s * 6.4, hy + 3.0), (cx + s * (reach_ - 1.0), hy_ - 3.0), (hx_, hy_)], [2.8, 2.4, 2.0]), MUD_FAR, sh=(0.6, 0.4),
             hi=None, lw=1.0)
        _mud_fan(draw, [(hx_ - s * 1.4, hy_ - 1.4), (hx_ + s * 3.0, hy_ - 2.0), (hx_ + s * 5.2, hy_ - 0.4), (hx_ + s * 4.4, hy_ + 1.4),
                        (hx_ - s * 1.4, hy_ + 1.4)], [((hx_, hy_), (hx_ + s * 3.8, hy_ - 0.4))], far=True)
    if g.strike:
        _mud_splash(draw, hx + 7.0, hy - 9.0, -60.0)
    # the back of the big head and the body narrowing down to the tail, which drags toward us
    w = flick
    head = Poly(oval(hx, hy - 0.6 * k, 8.0 * k, 5.6 * k))
    body = Limb([(hx, hy + 2.0), (cx + w * 0.4, base - 6.0 - up * 0.5), (cx + 2.4 + w, base - 2.8)], [7.0, 5.0, 2.6], cap=False)
    spots = [(Poly(oval(x, y, 1.3, 1.1)), MUD_SPOT, shade(MUD_SPOT, 1.0)) for (x, y) in ((hx - 5.4, hy - 1.4), (hx + 5.8, hy + 0.4), (cx - 3.0 + w * 0.3, base - 6.6),
                                                                                    (cx + 3.4 + w * 0.5, base - 5.0))]
    mass(draw, [head, body], MUD, sh=(1.6, 1.4), hi=(1.0, 1.0), gloss=(hx - 4.6 * k, hy - 2.8 * k, 2.4 * k, 1.0 * k), patches=spots)
    # the goggles' backs on top of the head, either side of the sail's root
    for s in (-1, 1):
        _mud_eye(draw, hx + s * 4.2 * k, hy - 4.6 * k, k=k, back=True)
    # the sail standing up the spine, turned a little to show its spotted face
    _mud_sail(draw, (hx - 0.6, hy - 3.6), (cx + 0.4, base - 8.4),
              [(hx - 6.4, hy - 11.6), (hx - 3.4, hy - 15.4), (hx + 1.0, hy - 15.6), (hx + 4.6, hy - 12.4), (cx + 6.0, base - 12.0)],
              [(hx - 2.4, hy - 10.6, 1.4), (hx + 1.6, hy - 9.6, 1.3), (hx + 3.6, hy - 6.4, 1.0)], flare=flare)
    # the tail's fan, nearest, flicking from side to side
    _mud_fan(draw, [(cx + 1.4 + w, base - 3.8), (cx + 9.2 + w * 1.4, base - 6.2), (cx + 11.8 + w * 1.4, base - 2.6), (cx + 9.4 + w * 1.4, base + 0.6),
                    (cx + 1.8 + w, base - 0.8)],
             [((cx + 3.0 + w, base - 2.6), (cx + 9.2 + w * 1.4, base - 4.2)), ((cx + 3.0 + w, base - 1.8), (cx + 9.2 + w * 1.4, base - 0.6))],
             spots=[(cx + 8.2 + w * 1.3, base - 2.6, 1.0)])


def draw_mob_mudskipper(draw, ox, oy, direction, frame):
    d, back, base, cx, _ = _setup(ox, oy, direction, frame, bob=STILL)
    g = Gait(frame)
    if d:
        _mud_side(draw, g, cx, base, d)
    elif back:
        _mud_back(draw, g, cx, base)
    else:
        _mud_front(draw, g, cx, base)


# ===================================================================
# MONITOR LIZARD -- the Archipelago's grassy dunes: a komodo as wide as its tile and flat to the
# ground, dark grey-green banded in yellow speckle, splayed legs with long claws, a thick tail
# curled round, a big flat head over a pale loose throat, a forked tongue, venom on its lip
# ===================================================================

# Grey before it is green, and dark: it lives on golden sand and on grass, and a green lizard on
# grass is the grass. The yellow is only its speckle, in bands across the back and down the tail;
# the claws are dark, since pale ones are lost on sand. Nothing of the roster's Chameleon in it:
# that one is bright green, tall on thin legs under a crest, with two great round eyes and its
# tail in a coil; this is a slab on bowed legs with an amber eye under a heavy brow. A chibi of a
# komodo (2026-12-10, `mob_kit`): its head a size up (`MON_K`), a wedge with a brow ridge over a
# scowl, a crooked grin of small teeth and **a string of green venom hanging from its lip** (its
# bite poisons), knobbly scutes along its spine for an edge to its back. It flicks its tongue
# standing, walks in diagonal pairs with its body swaying, rears its head up with its throat
# swollen to hiss, and lunges low with its jaws wide.
MON = (80, 96, 90)
MON_DK = (50, 60, 68)
MON_FAR = (60, 72, 74)
MON_BELLY = (206, 196, 148)
MON_SPECK = (240, 212, 92)
MON_TONGUE = (242, 96, 120)
MON_CLAW = (38, 36, 50)
MON_EYE = (255, 180, 60)
MON_MOUTH = (132, 38, 58)
MON_VENOM = (190, 236, 70)
MON_VENOM_RIM = (52, 92, 40)
MON_INK = ink(MON)
MON_K = 1.36        # the head a size up: a monitor is read by its wedge of a head and its grin


def _mon_tongue(draw, pts, fork):
    """The tongue along `pts`, splitting at its end into two points `fork` either side."""
    (ax, ay), (tx, ty) = pts[-2], pts[-1]
    ln = math.hypot(tx - ax, ty - ay) or 1.0
    ux, uy = (tx - ax) / ln, (ty - ay) / ln
    rim = shade(MON_TONGUE, 2.2)
    tips = [(tx + ux * fork * 1.3 - uy * s * fork, ty + uy * fork * 1.3 + ux * s * fork) for s in (-1, 1)]
    for w, col in ((2.2, rim), (1.3, MON_TONGUE)):
        stroke(draw, pts, w, col)
        for t in tips:
            stroke(draw, [(tx, ty), t], w * 0.7, col)


def _mon_drool(draw, x, y, ln, drop=1.0):
    """Venom hanging from the lip at (x, y): a string `ln` long and a drop on its end."""
    if ln <= 0.2:
        return
    stroke(draw, [(x, y), (x + 0.3, y + ln)], 1.2, MON_VENOM_RIM)
    stroke(draw, [(x, y), (x + 0.3, y + ln)], 0.55, MON_VENOM)
    Ell(x + 0.3, y + ln + 0.4 * drop, 1.15 * drop, 1.35 * drop).draw(draw, fill=MON_VENOM_RIM)
    Ell(x + 0.3, y + ln + 0.4 * drop, 0.75 * drop, 0.95 * drop).draw(draw, fill=MON_VENOM)
    Ell(x - 0.05, y + ln + 0.05 * drop, 0.3 * drop, 0.3 * drop).draw(draw, fill=(250, 255, 220))


def _mon_eye(draw, x, y, k=1.0, side=1, glare=0.0, shut=0.0):
    """An amber bead with a slit, under a heavy brow drawn down toward the snout (`side`: which way the snout
    is from it on screen). Not the roster's eye."""
    Ell(x, y, 1.75 * k, 1.6 * k * (1.0 - shut * 0.6)).draw(draw, fill=shade(MON_EYE, 2.6))
    Ell(x, y, 1.35 * k, 1.25 * k * (1.0 - shut * 0.6)).draw(draw, fill=MON_EYE)
    Ell(x + side * 0.15 * k, y, 0.45 * k, 1.05 * k * (1.0 - shut * 0.6)).draw(draw, fill=(30, 20, 24))
    Ell(x - 0.5 * k, y - 0.45 * k, 0.42 * k, 0.38 * k).draw(draw, fill=(255, 250, 230))
    brow(draw, x - side * 2.6 * k, y - (2.4 + glare * 0.3) * k, x + side * 2.4 * k, y - (0.7 - glare * 0.5) * k, 1.35 * k, 0.5 * k, MON_DK)


def _mon_foot(draw, x, y, d=0, far=False, k=1.0, s=1):
    """A splayed foot flat on the ground and its long dark claws, toward `d` in profile, or out and toward
    the camera on the side `s` head-on (d 0)."""
    col = MON_FAR if far else MON
    if d:
        tips = [(d * (4.8 - i * 0.9) * k, (0.4 + i * 0.5) * k) for i in range(3)]
        roots = [(d * (2.0 - i * 0.7) * k, (-0.4 + i * 0.4) * k) for i in range(3)]
    else:
        tips = [(s * (1.0 + i * 1.6) * k, (2.6 - i * 0.6) * k) for i in range(3)]
        roots = [(s * (0.4 + i * 1.0) * k, (0.6 - i * 0.2) * k) for i in range(3)]
    for (rx, ry), (tx, ty) in zip(roots, tips):
        fang(draw, x + rx, y + ry, tx - rx, ty - ry, 0.75 * k, MON_CLAW)
    mass(draw, Ell(x + d * 0.6 * k, y, 2.9 * k, 1.6 * k), col, sh=(0.0, 0.6), hi=None, lw=1.0)


def _mon_bands(at, us, top, n=3, r=1.3, spread=2.0):
    """Patches of speckle in bands across a back: at each of `us` a chevron of `n` blobs from the back's line
    `top(u)` down its flank."""
    out = []
    for i, u in enumerate(us):
        for j in range(n):
            v = top(u) + 1.4 + j * spread
            out.append((Poly(at(oval(u + (0.5 if j % 2 else -0.3), v, r * (1.0 - j * 0.12), r * 0.85, 20.0))), MON_SPECK))
    return out


def _mon_head_side(draw, g, hx, hy, d, tilt, k, gape=0.0, tongue=0.0, puff=0.0, drool=1.0):
    """The head in profile, its hinge at (hx, hy), the snout toward `d`: a long wedge over a heavy brow, an amber
    eye, a crooked grin with a few teeth, a pale dewlap hung under the jaw (`puff` swells it), the jaw opened by
    `gape`, the tongue flicked out by `tongue`, venom hanging off the lip."""
    at = frame_at(hx, hy, d * tilt, d, k)
    hinge = (-3.0, 1.2)
    jaw_deg = gape * 26.0
    lower = _turn(spline([(-5.6, 0.8), (2.0, 1.4), (8.0, 1.5), (11.8, 1.6), (11.4, 3.0), (6.0, 4.0), (0.0, 4.4), (-5.4, 3.8)], n=4),
                     hinge[0], hinge[1], jaw_deg)
    dew = _turn(spline([(-6.0, 2.6), (-1.0, 4.0), (4.6, 3.6), (3.4, 4.6 + puff * 1.6), (0.0, 5.4 + puff * 2.6), (-4.0, 5.2 + puff * 1.8),
                           (-6.8, 4.0)], n=4), hinge[0], hinge[1], jaw_deg * 0.6)
    if gape > 0.2:
        # the mouth's red inside, between the jaws, a pink tongue lying in it
        inside = Poly(at([(-3.4, 0.6), (12.0, 0.8)] + _turn([(11.6, 1.6), (2.0, 2.2), (-3.4, 1.6)], hinge[0], hinge[1], jaw_deg)))
        mass(draw, inside, MON_MOUTH, sh=None, hi=None, lw=0.8)
        stroke(draw, at(_turn([(-1.0, 1.6), (5.0, 2.0), (9.0, 1.8)], hinge[0], hinge[1], jaw_deg * 0.6)), 1.6, MON_TONGUE)
    mass(draw, Poly(at(dew)), MON, sh=(1.2, 1.4), hi=None, lw=1.1,
         patches=[(Poly(at(_turn([(-8.0, 4.6 + puff), (6.0, 3.8 + puff), (6.0, 12.0), (-8.0, 12.0)], hinge[0], hinge[1], jaw_deg * 0.6))),
                   MON_BELLY)])
    for (u0, v0, u1, v1) in ((-3.6, 3.6, 1.2, 4.2), (-4.4, 4.6 + puff * 0.8, -0.6, 5.0 + puff * 1.6)):
        stroke(draw, at(_turn(_bez((u0, v0), ((u0 + u1) / 2.0, v0 + 1.2), (u1, v1), 4), hinge[0], hinge[1], jaw_deg * 0.6)), 0.7,
               MON_INK)
    mass(draw, Poly(at(lower)), MON, sh=(1.0, 1.0), hi=None, lw=1.1,
         patches=[(Poly(at(_turn([(-6.0, 3.0), (12.0, 2.6), (12.0, 6.0), (-6.0, 6.0)], hinge[0], hinge[1], jaw_deg))), MON_BELLY)])
    if gape > 0.2:
        for u in (10.0, 7.0, 4.0):
            (rx, ry), (tx, ty) = at(_turn([(u, 1.8), (u + 0.2, 0.4)], hinge[0], hinge[1], jaw_deg))
            fang(draw, rx, ry, tx - rx, ty - ry, 0.55 * k)
    upper = spline([(-6.4, -1.6), (-2.6, -4.6), (1.8, -5.8), (4.6, -5.6), (8.0, -4.2), (11.6, -2.6), (13.4, -0.6), (12.8, 1.2), (8.0, 1.6),
                    (2.0, 1.8), (-3.0, 2.2), (-6.6, 1.2)], n=4)
    ridge = oval(3.6, -4.6, 3.4, 1.7, -8.0)          # the brow ridge, a bump on the head's line
    knobs = [oval(-4.6 + i * 2.6, -4.2 - (0.9 if i == 1 else 0.6), 1.3, 1.0) for i in range(2)]
    (gx, gy), = at([(0.6, -3.4)])
    mass(draw, [Poly(at(upper)), Poly(at(ridge))] + [Poly(at(kn)) for kn in knobs], MON, sh=(1.6, 1.6), hi=(1.0, 1.0),
         gloss=(gx, gy, 2.6 * k, 1.0 * k),
         patches=[(Poly(at(oval(-1.6, -2.2, 1.2, 0.9, 20.0))), MON_SPECK), (Poly(at(oval(-3.8, -0.6, 1.0, 0.8))), MON_SPECK),
                  (Poly(at(oval(8.2, -2.8, 1.1, 0.7, 20.0))), shade(MON, 0.6))])
    if gape <= 0.2:
        # the grin: the mouth's line turned up at its back, two teeth showing at the front
        stroke(draw, at([(12.8, 0.9), (9.0, 1.6), (4.0, 1.7), (0.0, 1.2), (-2.4, -0.2)]), 0.9, MON_INK)
        for u in (10.2, 7.2):
            (rx, ry), = at([(u, 1.5)])
            (tx, ty), = at([(u + 0.2, 2.9)])
            fang(draw, rx, ry, tx - rx, ty - ry, 0.6 * k)
    else:
        for u in (11.0, 8.0, 5.0):
            (rx, ry), (tx, ty) = at([(u, 1.4), (u - 0.2, 2.8)])
            fang(draw, rx, ry, tx - rx, ty - ry, 0.6 * k)
    (nx_, ny_), = at([(12.0, -1.6)])
    Ell(nx_, ny_, 0.55 * k, 0.45 * k).draw(draw, fill=MON_INK)
    (ex, ey), = at([(4.0, -2.4)])
    _mon_eye(draw, ex, ey, k, d, glare=g.k(0.0, ready=1.0, strike=1.0))
    if tongue > 0.05:
        # flicked down and a little out (nothing may reach past the tile): forked at its end
        ln = 1.0 + 3.4 * tongue
        pts = at([(12.4, 1.0), (13.4, 1.0 + ln * 0.5), (13.0 + tongue * 0.6, 1.0 + ln)])
        _mon_tongue(draw, pts, 0.7 + tongue * 0.4)
    if drool > 0:
        (vx, vy), = at(_turn([(8.6, 2.6)], hinge[0], hinge[1], jaw_deg))
        _mon_drool(draw, vx, vy, (2.0 + 2.2 * drool) * k * 0.8, 0.9)
    return at


def _mon_top(u):
    """How high the back is over the body's middle at `u` along it: highest over the hips and the shoulders."""
    return -5.4 - 0.8 * math.exp(-((u + 7.0) / 4.0) ** 2) - 0.6 * math.exp(-((u - 5.0) / 4.0) ** 2) + (0.18 * (-10.0 - u) if u < -10.0 else 0.0)


def _monitor_side(draw, g, cx, base, d):
    step = g.step
    sway = g.k(0.0, walk=step)
    rear = g.k(0.0, 1.0, 2.0, ready=9.0, strike=-3.0)       # the front lifted off the ground (rearing to hiss)
    lunge = g.k(0.0, ready=-0.6, strike=1.6)
    bx = cx - d * (4.6 - lunge)
    by = base - 10.0 - (0.6 if g.passing else 0.0)
    lean = g.k(0.0, ready=-rear * 1.0, strike=2.0, walk=step * 1.2)
    at = frame_at(bx, by, d * lean, d)

    # the tail: back from the rump and down to lie along the ground, its tip curled forward; raised in an S to
    # hiss, flung straight out behind as it lunges, swinging as it walks
    tw = g.k(0.0, 0.4, 0.8, ready=1.0, strike=-0.6, walk=step * 1.2)
    if g.ready:
        tail = [(-11.0, -1.2), (-14.2, -3.8), (-17.2, -3.6), (-18.4, -0.8), (-17.0, 2.2)]
    elif g.strike:
        tail = [(-11.0, -0.4), (-15.4, 0.4), (-19.0, 2.8), (-20.4, 6.2), (-19.8, 9.2)]
    else:
        tail = [(-11.0, -0.6), (-14.6, 0.6 - tw * 0.4), (-17.6, 4.2 - tw * 0.6), (-18.0, 8.2), (-15.6, 9.8 + tw * 0.2), (-13.2, 9.2 + tw * 0.4)]
    tp = spline(tail, closed=False, n=4)
    widths = [4.8 - 4.0 * i / float(len(tp) - 1) for i in range(len(tp))]

    def leg(near, front):
        col = MON if near else MON_FAR
        u0 = (5.0 if front else -8.0) + (0.0 if near else 1.8)
        (hx0, hy0), = at([(u0, 1.6)])
        pair = 1.0 if (front == near) else -1.0          # diagonal pairs: the near fore with the far hind
        if g.strike:
            fx = hx0 + d * (4.2 if front else -3.0)
            lift = 0.0
        elif g.ready:
            fx = hx0 + d * (1.4 if front else -1.6)
            lift = 0.0
        else:
            sw = pair * step * 3.6
            fx = hx0 + d * ((2.2 if front else -1.8) + sw)
            lift = 2.2 if (g.passing and pair > 0) else 0.0
        fy = base - 1.2 - lift - (0.0 if near else 0.7)
        if front:
            knee = ((hx0 + fx) / 2.0 + d * 1.6, (hy0 + fy) / 2.0 - 1.6)
        else:
            knee = ((hx0 + fx) / 2.0 - d * 2.4, (hy0 + fy) / 2.0 - 1.8)
        _mon_foot(draw, fx, fy, d, far=not near, k=1.0 if near else 0.9)
        mass(draw, Limb([(hx0, hy0), knee, (fx - d * 0.4, fy - 0.6)], [4.0 if front else 4.6, 3.2, 2.4]), col, sh=(1.0, 0.6),
             hi=(0.7, 0.7) if near else None, lw=1.1)

    leg(False, False)
    leg(False, True)
    tail_pts = at(tp)
    tail_mass = Limb(tail_pts, widths)
    tail_bands = [(Poly(at(oval(u, v - 0.8, 1.4, 1.1, 20.0))), MON_SPECK) for (u, v) in (tail[1], tail[2])]
    mass(draw, tail_mass, MON, sh=(1.4, 1.4), hi=(0.8, 0.8), patches=tail_bands)
    breath = g.breath * 0.4
    body = [Poly(at(spline([(-12.6, 0.4), (-10.0, -5.2), (-4.0, -5.8 - breath), (3.0, -6.2 - breath), (8.4, -5.4), (13.0, -4.4), (14.6, 1.6),
                            (9.0, 4.8), (0.0, 5.4 + breath), (-8.0, 4.8), (-12.6, 3.2)], n=4)))]
    scutes = [Poly(at(oval(u, _mon_top(u) + 0.1, 1.5, 1.2))) for u in (-10.6, -7.4, -4.2, -1.0, 2.2)]
    belly = Poly(at([(-14.0, 3.0), (-6.0, 3.8), (2.0, 4.2), (10.0, 3.4), (16.0, 1.8), (16.0, 9.0), (-14.0, 9.0)]))
    bands = _mon_bands(at, (-8.6, -3.0, 2.6), _mon_top, n=3, r=1.75, spread=1.7)
    (gx, gy), = at([(-3.0, -3.8)])
    mass(draw, body + scutes, MON, sh=(2.0, 2.0), hi=(1.1, 1.1), gloss=(gx, gy, 4.0, 1.2),
         patches=[(belly, MON_BELLY, shade(MON_BELLY, 1.0))] + bands)
    # the head: on a thick neck before the shoulders; up and tongue out standing, reared to hiss, thrust out low
    hdx = 9.2 + g.k(0.0, ready=-0.6, strike=0.0)
    hdy = -3.2 + g.k(0.0, -0.4, -0.8, ready=-1.4, strike=-1.6) + (0.4 if g.walking and not g.passing else 0.0)
    tilt = g.k(0.0, -3.0, -6.0, ready=-16.0, strike=4.0, walk=-1.4 * step) - lean
    gape = g.k(0.0, ready=0.55, strike=1.1)
    tongue = g.k(0.0, 0.45, 1.0)
    puff = g.k(0.0, 0.2, 0.5, ready=1.0, strike=0.2)
    drool = g.k(1.0, 1.2, 0.8, ready=0.6, strike=0.0, walk=1.0 + 0.2 * abs(step))
    (hx, hy), = at([(hdx, hdy)])
    leg(True, False)
    leg(True, True)
    hat = _mon_head_side(draw, g, hx, hy, d, tilt + lean, MON_K, gape, tongue, puff, drool)
    if g.strike:
        (sx, sy), = hat([(10.6, 0.6)])
        snap(draw, sx, sy, 0.0 if d > 0 else 180.0, r=2.8, col=(250, 255, 220), rim=MON_VENOM_RIM)
        for (u, v, r) in ((7.0, 5.6, 0.9), (4.6, 7.4, 0.7)):
            (px, py), = hat([(u, v)])
            Ell(px, py, r + 0.5, r + 0.6).draw(draw, fill=MON_VENOM_RIM)
            Ell(px, py, r, r * 1.1).draw(draw, fill=MON_VENOM)
    if g.ready:
        dust(draw, bx - d * 15.0, base - 0.6, k=0.36, col=(232, 220, 176))


def _mon_face(draw, g, hx, hy, k, gape=0.0, tongue=0.0, puff=0.0, drool=1.0, glare=0.0):
    """The head coming at the camera, seen a little from above: a long flat spade of a head, its snout nearest
    and lowest on the screen, the eyes bulging out of its sides at the back under heavy brows, the grin round the
    snout's edge over a pale chin, two nostrils at its tip."""
    def H(u, v):
        return (hx + u * k, hy + v * k)

    def P(pts):
        return Poly([H(u, v) for (u, v) in pts])

    jaw = gape * 3.0
    # the chin under the snout's edge: pale, the throat swelling under it to hiss; dropped open to bite
    chin = P(spline([(-6.6, -3.4), (0.0, 2.6 + jaw), (6.6, -3.4), (5.6, 0.8 + jaw * 0.8 + puff), (0.0, 4.6 + jaw + puff * 1.6),
                     (-5.6, 0.8 + jaw * 0.8 + puff)], n=4))
    mass(draw, chin, MON, sh=(0.8, 1.2), hi=None, lw=1.1,
         patches=[(P(oval(0.0, 3.2 + jaw + puff * 1.0, 3.6 + puff * 1.4, 1.6 + puff * 1.2)), MON_BELLY)])
    if puff > 0.3:
        stroke(draw, [H(-3.4, 2.6 + jaw + puff), H(0.0, 3.6 + jaw + puff * 1.4), H(3.4, 2.6 + jaw + puff)], 0.7, MON_INK)
    if gape > 0.2:
        inside = P(spline([(-6.8, -2.0), (0.0, 1.4), (6.8, -2.0), (5.4, 0.4 + jaw * 0.7), (0.0, 2.6 + jaw * 0.9), (-5.4, 0.4 + jaw * 0.7)], n=4))
        mass(draw, inside, MON_MOUTH, sh=None, hi=None, lw=0.9)
        Ell(*H(0.0, 1.6 + jaw * 0.7), 2.4 * k, 0.9 * k).draw(draw, fill=MON_TONGUE)
        for s in (-1, 1):
            for u in (1.6, 3.6, 5.4):
                (rx, ry) = H(s * u, 1.4 - u * 0.5)
                fang(draw, rx, ry, 0.0, 1.3 * k, 0.5 * k)
                (rx, ry) = H(s * u, 2.6 + jaw * 0.9 - u * 0.45)
                fang(draw, rx, ry, 0.0, -1.1 * k, 0.45 * k)
    head = P(spline([(0.0, -13.6), (4.2, -13.0), (6.6, -10.4), (7.0, -7.0), (5.6, -3.0), (3.6, 0.2), (0.0, 1.6), (-3.6, 0.2), (-5.6, -3.0),
                     (-7.0, -7.0), (-6.6, -10.4), (-4.2, -13.0)], n=4))
    bulges = [P(oval(s * 6.6, -8.4, 2.3, 2.1)) for s in (-1, 1)] + [P(oval(s * 5.2, -10.8, 2.3, 1.4, s * 24.0)) for s in (-1, 1)]
    snout = P(spline([(-3.2, -6.2), (0.0, -7.0), (3.2, -6.2), (3.0, -0.6), (0.0, 1.2), (-3.0, -0.6)], n=4))
    mass(draw, [head] + bulges, MON, sh=(1.8, 1.6), hi=(1.0, 1.0), gloss=(hx - 3.0 * k, hy - 10.0 * k, 2.4 * k, 1.0 * k),
         patches=[(snout, lit(MON, 0.4), MON), (P(oval(0.0, -10.4, 1.4, 1.0)), MON_SPECK), (P(oval(-2.8, -8.0, 1.1, 0.8, 20)), MON_SPECK),
                  (P(oval(2.8, -8.0, 1.1, 0.8, -20)), MON_SPECK)])
    if gape <= 0.2:
        # the grin along the snout's edge, turned up at its corners; two teeth at the front
        lip = [H(-6.8, -5.0), H(-5.6, -2.2), H(-3.4, 0.4), H(0.0, 1.6), H(3.4, 0.4), H(5.6, -2.2), H(6.8, -5.0)]
        stroke(draw, lip, 1.0, MON_INK)
        for s in (-1, 1):
            (rx, ry) = H(s * 2.2, 1.0)
            fang(draw, rx, ry, s * 0.2, 1.3 * k, 0.6 * k)
    for s in (-1, 1):
        Ell(*H(s * 1.5, -1.2), 0.55 * k, 0.45 * k).draw(draw, fill=MON_INK)
        _mon_eye(draw, *H(s * 6.4, -8.4), k=k * 0.95, side=-s, glare=glare)
    if tongue > 0.05:
        ln = 1.0 + 3.0 * tongue
        _mon_tongue(draw, [H(0.0, 1.2), H(0.4, 1.2 + ln * 0.5), H(0.0, 1.2 + ln)], (0.7 + tongue * 0.4) * k)
    if drool > 0 and gape <= 0.2:
        (vx, vy) = H(-4.0, 0.4)
        _mon_drool(draw, vx, vy, (1.6 + 1.8 * drool) * k * 0.8, 0.9)


def _monitor_front(draw, g, cx, base):
    step = g.step
    sway = g.k(0.0, walk=step * 1.4)
    rear = g.k(0.0, 0.4, 0.8, ready=3.6, strike=-1.2)
    by = base - 12.0 - (0.6 if g.passing else 0.0)
    # the tail beyond, out behind and curling round to one side to lie on the ground
    tw = g.k(0.0, 0.4, 0.8, ready=1.4, strike=-0.6, walk=step * 1.0)
    tail = spline([(cx + 4.0, by - 6.0), (cx + 13.0, by - 7.0 - tw), (cx + 19.6, by - 2.6), (cx + 20.6 + tw * 0.6, by + 3.4),
                   (cx + 18.0, by + 6.6)], closed=False, n=4)
    mass(draw, Limb(tail, [4.2 - 3.4 * i / float(len(tail) - 1) for i in range(len(tail))]), MON_FAR, sh=(1.2, 1.2), hi=(0.6, 0.6),
         patches=[(Poly(oval(cx + 19.4, by - 2.0, 1.4, 1.1)), MON_SPECK), (Poly(oval(cx + 12.4, by - 7.6, 1.3, 1.0)), MON_SPECK)])
    # the hind legs beyond, splayed, darker
    for s in (-1, 1):
        lift = 1.0 if step * s > 0 else 0.0
        fx, fy = cx + s * 14.4, by + 1.6 - lift
        _mon_foot(draw, fx, fy, 0, far=True, k=0.75, s=s)
        mass(draw, Limb([(cx + s * 7.0, by - 4.4), (cx + s * 13.0, by - 4.6 - lift), (fx, fy - 0.6)], [2.8, 2.4, 1.9]), MON_FAR, sh=(0.8, 0.4),
             hi=None, lw=1.0)
    # the back behind the head: a banded hump, its scutes along the top
    breath = g.breath * 0.5
    hump = [Poly(oval(cx + sway * 0.3, by - 4.0 - rear * 0.5, 12.0, 6.6 + breath))]
    hump += [Poly(oval(cx + sway * 0.3 + u, by - 10.2 - rear * 0.5 - breath + abs(u) * 0.14, 1.3, 1.0)) for u in (-6.4, -3.2, 0.0, 3.2, 6.4)]
    bands = []
    for (v, half, n) in ((-7.4, 8.6, 4), (-3.6, 10.6, 5)):
        for i in range(n):
            t = (2.0 * i / (n - 1.0)) - 1.0
            bands.append((Poly(oval(cx + sway * 0.3 + t * half, by + v - rear * 0.5 + 1.4 * (1.0 - t * t), 1.8, 1.3)), MON_SPECK))
    mass(draw, hump, MON, sh=(1.8, 1.8), hi=(1.0, 1.0), patches=bands)
    # the fore legs, bowed out to the tile's edges, claws spread; braced wide to hiss
    for s in (-1, 1):
        lift = 1.6 if step * s < 0 else 0.0
        spread = g.k(16.0, ready=17.0, strike=16.6)
        fx, fy = cx + s * spread, base - 1.6 - lift
        _mon_foot(draw, fx, fy, 0, k=1.0, s=s)
        elbow = (cx + s * (spread - 1.2), by - 1.4 - lift - rear * 0.4)
        mass(draw, Limb([(cx + s * 7.0 + sway * 0.5, by + 0.6 - rear * 0.6), elbow, (fx, fy - 0.8)], [3.8, 3.1, 2.3]), MON, sh=(1.0, 0.6),
             hi=None, lw=1.1)
    k = g.k(MON_K, ready=MON_K, strike=MON_K * 1.08)
    hx = cx + sway
    hy = by + 4.4 - rear + g.k(0.0, -0.4, -0.8, ready=-1.4, strike=-6.6) + (0.4 if g.walking and not g.passing else 0.0)
    _mon_face(draw, g, hx, hy, k, gape=g.k(0.0, ready=0.6, strike=1.2), tongue=g.k(0.0, 0.45, 1.0), puff=g.k(0.0, 0.2, 0.5, ready=1.0),
              drool=g.k(1.0, 1.2, 0.8, ready=0.0, strike=0.0), glare=g.k(0.0, ready=1.0, strike=1.0))
    if g.strike:
        snap(draw, hx - 9.6, hy - 1.0, -150.0, r=2.6, col=(250, 255, 220), rim=MON_VENOM_RIM)
        for (u, v, r) in ((8.4, 2.4, 0.9), (10.4, 0.0, 0.7)):
            Ell(hx + u, hy + v, r + 0.5, r + 0.6).draw(draw, fill=MON_VENOM_RIM)
            Ell(hx + u, hy + v, r, r * 1.1).draw(draw, fill=MON_VENOM)
    if g.ready:
        dust(draw, cx - 13.0, base - 0.4, k=0.36, col=(232, 220, 176))


def _monitor_back(draw, g, cx, base):
    step = g.step
    sway = g.k(0.0, walk=step * 1.4)
    rear = g.k(0.0, 0.4, 0.8, ready=3.6, strike=-1.0)
    by = base - 10.0 - (0.6 if g.passing else 0.0)
    # beyond: the fore legs splayed out from under the shoulders, the head on its neck at the far end, its snout
    # pointing away up the screen, the eyes' bumps either side
    hx = cx - sway * 0.8
    hy = by - 13.4 - rear * 1.4 + g.k(0.0, -0.4, -0.8, ready=0.0, strike=-1.4)
    for s in (-1, 1):
        lift = 1.2 if step * s > 0 else 0.0
        fx, fy = cx + s * 13.6, by - 4.0 - lift
        _mon_foot(draw, fx, fy, 0, far=True, k=0.72, s=s)
        mass(draw, Limb([(cx + s * 5.4, by - 8.4 - rear * 0.5), (cx + s * 11.8, by - 9.6 - lift), (fx, fy - 0.6)], [2.6, 2.2, 1.7]), MON_FAR,
             sh=(0.8, 0.4), hi=None, lw=1.0)
    if g.strike:
        snap(draw, hx + 7.0, hy - 7.6, -60.0, r=2.6, col=(250, 255, 220), rim=MON_VENOM_RIM)
    k = MON_K * 0.82
    if g.idle and g.t == 2:
        # the tongue flicked out beyond the snout
        _mon_tongue(draw, [(hx, hy - 8.4 * k), (hx + 0.4, hy - 10.0 * k), (hx, hy - 11.4 * k)], 0.8)
    # the hind legs nearest, bowed out either side, the knees up; drawn first, so the hips cover their tops
    for s in (-1, 1):
        lift = 1.6 if step * s < 0 else 0.0
        fx, fy = cx + s * 15.6, base - 1.4 - lift
        _mon_foot(draw, fx, fy, 0, k=1.0, s=s)
        mass(draw, Limb([(cx + s * 7.6, by + 2.0), (cx + s * 15.0, by - 1.8 - lift), (fx, fy - 0.8)], [3.8, 3.0, 2.3]), MON, sh=(1.0, 0.6),
             hi=None, lw=1.1)
    # the back, long and low, running up the screen from the hips to the shoulders and on up the neck to the head
    breath = g.breath * 0.5
    body = [Poly(spline([(cx - 10.6, by + 4.6), (cx - 11.4, by + 0.4), (cx - 9.0, by - 4.2 - rear * 0.6), (cx - 8.2, by - 8.0 - rear),
                         (cx - 4.0, by - 11.0 - rear), (cx + 4.0, by - 11.0 - rear), (cx + 8.2, by - 8.0 - rear), (cx + 9.0, by - 4.2 - rear * 0.6),
                         (cx + 11.4, by + 0.4), (cx + 10.6, by + 4.6), (cx, by + 6.4 + breath)], n=4))]
    body += [Poly(oval(cx + sway * 0.2, by - 7.6 - rear + i * 3.0, 1.1, 0.9)) for i in range(4)]
    head = [Poly(spline([(hx - 5.2 * k, hy + 2.6 * k), (hx - 5.6 * k, hy - 1.6 * k), (hx - 3.4 * k, hy - 6.0 * k), (hx, hy - 8.2 * k),
                         (hx + 3.4 * k, hy - 6.0 * k), (hx + 5.6 * k, hy - 1.6 * k), (hx + 5.2 * k, hy + 2.6 * k)], n=4))]
    head += [Poly(oval(hx + s * 5.4 * k, hy - 0.4 * k, 1.9 * k, 1.8 * k)) for s in (-1, 1)]
    bands = []
    for (v, half, n) in ((-6.2 - rear * 0.8, 6.8, 4), (-2.0 - rear * 0.3, 9.0, 5), (2.4, 9.4, 5)):
        for i in range(n):
            t = (2.0 * i / (n - 1.0)) - 1.0
            if abs(t) < 0.2:
                continue            # nothing on the spine itself: a mark in the middle of a back is a face
            bands.append((Poly(oval(cx + sway * 0.2 + t * half, by + v + 1.4 * (1.0 - t * t), 1.8, 1.3)), MON_SPECK))
    bands.append((Poly(oval(hx - 2.4 * k, hy - 1.2 * k, 1.2, 0.9, 30.0)), MON_SPECK))
    mass(draw, body + head, MON, sh=(2.0, 2.0), hi=(1.1, 1.1), gloss=(cx - 5.4, by - 5.0 - rear, 3.2, 1.2), patches=bands)
    # the tail, nearest of all: out from under the rump toward us and away to one side, its tip curling up
    tw = g.k(0.0, 0.6, 1.2, ready=1.8, strike=-0.8, walk=step * 1.6)
    tail = spline([(cx, by + 3.6), (cx - 1.4 - tw * 0.4, base - 2.6), (cx - 7.0 - tw, base - 0.8), (cx - 12.4 - tw, base - 1.8),
                   (cx - 14.0 - tw * 0.6, base - 5.0)], closed=False, n=4)
    mass(draw, Limb(tail, [4.6 - 3.8 * i / float(len(tail) - 1) for i in range(len(tail))]), MON, sh=(1.4, 1.4), hi=(0.8, 0.8),
         patches=[(Poly(oval(cx - 6.6 - tw, base - 1.6, 1.4, 1.1)), MON_SPECK), (Poly(oval(cx - 11.6 - tw, base - 2.6, 1.1, 0.9)), MON_SPECK)])
    if g.ready:
        dust(draw, cx + 12.0, base - 0.4, k=0.36, col=(232, 220, 176))


def draw_mob_monitor(draw, ox, oy, direction, frame):
    d, back, base, cx, _ = _setup(ox, oy, direction, frame, bob=STILL)
    g = Gait(frame)
    if d:
        _monitor_side(draw, g, cx, base, d)
    elif back:
        _monitor_back(draw, g, cx, base)
    else:
        _monitor_front(draw, g, cx, base)


# ===================================================================
# BULL SEAL -- the Archipelago's coves: an elephant seal reared up on its fore-flippers, a slab
# of slate grey-brown blubber as tall as the frame, a scarred neck in rolls, a drooping nose
# over two short tusks, a starfish stuck to its flank. It humps along, roaring.
# ===================================================================

# The widest and tallest thing a tile allows, and nothing of it pale but inside its own line: its
# ground is pale sand, so the hide is a dark slate with brown in it, the back darker still, and
# the chest only as light as wet sand. A chibi bull (2026-12-10, `mob_kit`): its head a size up
# (`SEAL_K`) and all nose, a fat pink-brown trunk hung over its mouth that swells as it roars,
# small black eyes in folds under a scowl, whisker pads, two tusks; the neck in rolls crossed by
# pink scars, and **a starfish stuck to its flank** (orange, the one bright thing on it). It moves as
# a seal does on land: the chest thrown forward and down, the back humped, the tail gathered up
# under it. It roars standing (the nose blown up, the head thrown back), rears up roaring to
# threaten, and flops forward onto its chest with its jaws wide.
SEAL = (100, 92, 106)
SEAL_DK = (70, 62, 82)
SEAL_FAR = (76, 68, 86)
SEAL_LT = (178, 158, 140)
SEAL_NOSE = (160, 112, 118)
SEAL_SCAR = (236, 168, 164)
SEAL_MAW = (150, 44, 70)
SEAL_TONGUE = (240, 128, 140)
SEAL_EYE = (28, 22, 34)
SEAL_WHISKER = (244, 234, 210)
SEAL_TUSK = (250, 244, 224)
SEAL_STAR = (250, 140, 60)
SEAL_STAR_RIM = (150, 60, 40)
SEAL_INK = ink(SEAL)
SEAL_K = 1.42       # the head a size up: a bull seal is read by its nose and its roar


def _seal_star(draw, x, y, r, rot=-90.0):
    """A starfish stuck to the hide: five fat arms, orange, a deeper rim, a few pale dots."""
    pts = []
    for i in range(10):
        a = math.radians(rot + i * 36.0)
        rr = r if i % 2 == 0 else r * 0.5
        pts.append((x + rr * math.cos(a), y + rr * math.sin(a)))
    mass(draw, Poly(spline(pts, n=3)), SEAL_STAR, sh=(0.6, 0.6), hi=(0.4, 0.4), lw=0.9, line_col=SEAL_STAR_RIM)
    for i in range(5):
        a = math.radians(rot + i * 72.0)
        Ell(x + r * 0.5 * math.cos(a), y + r * 0.5 * math.sin(a), 0.4, 0.4).draw(draw, fill=(255, 226, 180))


def _seal_scars(draw, at, cuts):
    """Pink scars across the hide: each a short cut (two points in the frame `at` lays out)."""
    for a, b in cuts:
        pts = at([a, b])
        stroke(draw, pts, 1.4, shade(SEAL_SCAR, 1.6))
        stroke(draw, pts, 0.8, SEAL_SCAR)


def _seal_tusk(draw, x, y, dx=0.0, ln=3.0, w=0.9):
    """A short tusk down from the upper jaw at (x, y), unlined, with a line of shadow down its back."""
    fang(draw, x, y, dx, ln, w * 1.3, shade(SEAL_TUSK, 2.2))
    fang(draw, x, y + 0.2, dx * 0.9, ln - 0.5, w, SEAL_TUSK)


def _seal_flipper(draw, at, shoulder, wrist, spread=1.0, far=False, lift=0.0):
    """A fore-flipper from the shoulder to the wrist, its fan of a hand flat on the ground ahead of it (lifted by
    `lift`), three dark claws at its fingers. Points in the body's frame `at`."""
    col = SEAL_FAR if far else SEAL
    wu, wv = wrist
    fan = [(wu - 2.0, wv - 1.6), (wu + 2.6, wv - 1.8 - lift * 0.4), (wu + 6.4 * spread, wv - 1.0 - lift), (wu + 7.6 * spread, wv + 0.2 - lift),
           (wu + 5.0 * spread, wv + 1.0 - lift * 0.6), (wu + 1.0, wv + 1.0), (wu - 2.2, wv + 0.8)]
    mass(draw, [Limb(at([shoulder, ((shoulder[0] + wu) / 2.0 + 2.0, (shoulder[1] + wv) / 2.0 + 0.6), wrist]), [4.4, 3.6, 2.8]),
                Poly(at(spline(fan, n=3)))], col, sh=(1.2, 1.0), hi=None if far else (0.6, 0.6), lw=1.1)
    for i in range(3):
        (rx, ry), (tx, ty) = at([(wu + (4.0 + i * 1.3) * spread, wv - 0.8 - lift * (0.6 + i * 0.15)),
                                 (wu + (5.4 + i * 1.3) * spread, wv - 0.1 - lift * (0.6 + i * 0.15))])
        fang(draw, rx, ry, tx - rx, ty - ry, 0.5, (40, 34, 44))


def _seal_head_side(draw, g, hx, hy, d, tilt, k, gape=0.0, swell=0.0):
    """The head in profile, its middle at (hx, hy), facing `d`: a big round skull, a whisker pad under the eye, the
    trunk of a nose hung forward and down over the mouth (`swell` blows it up), a scowl over a small black eye,
    two tusks; the jaw opened by `gape`."""
    at = frame_at(hx, hy, d * tilt, d, k)
    hinge = (0.0, 4.0)
    jdeg = gape * 30.0

    def jaw(pts):
        return at(_turn(pts, hinge[0], hinge[1], jdeg))

    if gape > 0.2:
        inside = Poly(at([(0.0, 3.0), (9.4, 3.4)]) + jaw([(9.0, 5.0), (3.0, 6.0), (0.0, 5.0)]))
        mass(draw, inside, SEAL_MAW, sh=None, hi=None, lw=0.9)
        Ell(*jaw([(4.8, 4.8)])[0], 2.4 * k, 1.0 * k).draw(draw, fill=SEAL_TONGUE)
    lower = Poly(jaw(spline([(-1.0, 3.6), (5.0, 4.6), (9.0, 4.8), (8.4, 6.6), (4.0, 7.4), (-1.0, 6.6)], n=3)))
    mass(draw, lower, SEAL_LT, sh=(0.8, 1.0), hi=None, lw=1.0)
    skull = [Poly(at(oval(0.0, 0.0, 6.8, 6.2))), Poly(at(oval(4.6, 2.6, 4.4, 3.4, -10.0)))]
    (gx, gy), = at([(-2.4, -3.6)])
    mass(draw, skull, SEAL, sh=(1.8, 1.6), hi=(1.0, 1.0), gloss=(gx, gy, 2.6 * k, 1.1 * k),
         patches=[(Poly(at(oval(5.0, 3.4, 3.8, 2.4, -10.0))), mix(SEAL, SEAL_LT, 0.5)),
                  (Poly(at([(-9.0, -9.0), (4.0, -9.0), (2.0, -4.6), (-3.0, -2.6), (-9.0, -1.4)])), SEAL_DK, shade(SEAL_DK, 0.6))])
    # the whiskers fanned back off the pad
    for (u0, v0, u1, v1) in ((5.0, 3.0, 1.6, 2.0), (5.4, 4.0, 1.8, 4.6)):
        stroke(draw, at([(u0, v0), (u1, v1)]), 0.6, SEAL_WHISKER)
    # the eye in its fold, under a scowl
    (ex, ey), = at([(1.6, -1.2)])
    bead(draw, ex, ey, 1.25 * k, col=SEAL_EYE, glint=(255, 255, 255))
    (b0x, b0y), (b1x, b1y) = at([(-1.4, -3.8), (3.8, -2.0)])
    brow(draw, b0x, b0y, b1x, b1y, 1.3 * k, 0.5 * k, SEAL_INK)
    stroke(draw, at([(-0.6, 0.6), (1.6, 1.4), (3.4, 0.8)]), 0.8, SEAL_INK)
    # the tusks, down from under the nose
    for u, ln in ((6.0, 2.8), (3.6, 2.2)):
        (tx, ty), = at([(u, 4.0)])
        _seal_tusk(draw, tx, ty, 0.0, ln * k * 0.9, 0.85)
    # the nose: a trunk from the brow, forward and down over the mouth, swelling as it roars
    sw = swell
    nose = spline([(3.0, -3.4), (6.6, -3.8 - sw * 0.6), (9.6 - sw * 0.2, -1.6 - sw * 0.4), (10.6 + sw * 0.6, 1.6), (9.8 + sw * 0.6, 4.6 + sw * 0.3),
                   (8.2, 4.4), (8.4, 1.8), (6.6, 0.0), (3.6, 0.0)], n=3)
    mass(draw, Poly(at(nose)), SEAL_NOSE, sh=(1.0, 1.0), hi=(0.6, 0.6), lw=1.0, gloss=tuple(at([(7.4, -2.4)])[0]) + (1.4 * k, 0.6 * k))
    for v in (-0.6, 1.4):
        stroke(draw, at([(7.4 + sw * 0.2, v), (9.4 + sw * 0.5, v + 0.4)]), 0.6, ink(SEAL_NOSE))
    (nx_, ny_), = at([(9.4 + sw * 0.6, 4.2 + sw * 0.3)])
    Ell(nx_, ny_, 0.6 * k, 0.45 * k).draw(draw, fill=ink(SEAL_NOSE))
    return at


def _seal_side(draw, g, cx, base, d):
    step = g.step
    # the hump: the chest thrown forward and down (1), the back arched up passing (2), the tail gathered up (3)
    reach = g.k(0.0, walk=2.6 if step > 0 else (-1.8 if step < 0 else 0.0), ready=-1.6, strike=2.4)
    hump = g.k(0.0, 0.0, 0.6, ready=0.0, strike=-1.0, walk=4.2 if g.passing else (1.4 if step < 0 else 0.0))
    rear = g.k(0.0, 0.6, 1.4, ready=5.0, strike=-6.0, walk=-3.0 if step > 0 else (2.4 if step < 0 else -0.8))
    gather = g.k(0.0, walk=3.6 if step < 0 else (1.4 if g.passing else 0.0), ready=1.2, strike=0.4)
    bx = cx - d * 0.6
    at = frame_at(bx, base, 0.0, d)
    breath = g.breath * 0.6
    tl = g.k(0.0, 0.4, 0.8, ready=1.6, strike=3.4, walk=0.8 if step > 0 else 0.0)     # the tail flippers lift
    # the far fore-flipper, a little ahead
    sh_u, sh_v = 6.0 + reach * 0.6, -12.6 - rear * 0.4
    _seal_flipper(draw, at, (sh_u + 1.6, sh_v + 1.0), (10.6 + reach * 1.2, -3.2 - (1.0 if g.strike else 0.0)), 0.9, far=True,
                  lift=1.2 if g.ready else 0.0)
    # the far tail flipper
    tf = [(-17.0 + gather, -2.4 - tl * 0.6), (-21.6 + gather, -3.6 - tl), (-24.0 + gather, -2.4 - tl * 1.4), (-23.0 + gather, -0.4 - tl * 1.2),
          (-19.6 + gather, -0.6 - tl * 0.6)]
    mass(draw, Poly(at(spline(tf, n=3))), SEAL_FAR, sh=(0.8, 0.8), hi=None, lw=1.0)
    body = spline([(-19.6 + gather, -1.6 - tl * 0.4), (-16.0 + gather, -6.0 - tl * 0.4), (-9.0 + gather * 0.6, -11.6 - hump),
                   (-2.6 + reach * 0.3, -18.4 - hump * 0.6 - rear * 0.4), (1.4 + reach * 0.6, -24.6 - rear * 0.8 - breath),
                   (4.2 + reach * 0.9, -29.0 - rear), (10.8 + reach * 1.1, -27.0 - rear), (12.8 + reach, -19.6 - rear * 0.6 - breath),
                   (11.4 + reach * 0.8, -9.6 - rear * 0.3), (7.0 + reach * 0.4, -2.6), (0.0, -0.4 - hump * 0.3), (-10.0 + gather * 0.6, -0.2),
                   (-17.0 + gather, -0.4)], n=4)
    chest = [(14.0 + reach, -30.0 - rear), (6.4 + reach * 0.8, -24.0 - rear), (5.4 + reach * 0.6, -14.0 - rear * 0.4), (1.6, -5.4),
             (-8.0, -3.4), (-18.0, -2.4), (-18.0, 2.0), (16.0, 2.0)]
    saddle = [(-24.0, -9.0), (-12.0, -11.0 - hump), (-4.0, -18.0 - hump - rear * 0.4), (1.0, -26.0 - rear), (1.0, -36.0), (-24.0, -36.0)]
    (gx, gy), = at([(-4.4 + reach * 0.3, -17.4 - hump - rear * 0.4)])
    rolls = [Poly(at(oval(1.4 + reach * 0.6 + i * 0.6, -21.6 - rear * 0.7 - i * 4.4 - hump * 0.3, 3.4, 2.4, -30.0))) for i in range(2)]
    mass(draw, [Poly(at(body))] + rolls, SEAL, sh=(2.2, 2.0), hi=(1.2, 1.2), gloss=(gx, gy, 3.6, 1.4),
         patches=[(Poly(at(chest)), SEAL_LT, shade(SEAL_LT, 1.0)), (Poly(at(saddle)), SEAL_DK, shade(SEAL_DK, 0.7))])
    # the neck's rolls and the scars across them; the starfish on the flank
    for (u0, v0, u1, v1, u2, v2) in ((3.0, -25.6, 7.4, -22.6, 11.8, -23.6), (2.0, -19.6, 6.6, -16.8, 11.6, -17.6)):
        stroke(draw, at([(u0 + reach * 0.7, v0 - rear * 0.8), (u1 + reach * 0.8, v1 - rear * 0.7), (u2 + reach, v2 - rear * 0.6)]), 0.9, SEAL_INK)
    _seal_scars(draw, at, [((4.4 + reach * 0.7, -21.4 - rear * 0.7), (7.4 + reach * 0.8, -24.0 - rear * 0.8)),
                           ((6.8 + reach * 0.8, -20.0 - rear * 0.7), (9.6 + reach * 0.9, -22.4 - rear * 0.8)),
                           ((-6.6, -12.0 - hump * 0.6), (-3.8, -14.4 - hump * 0.7))])
    (sx, sy), = at([(-10.2 + gather * 0.6, -6.6 - hump * 0.6)])
    _seal_star(draw, sx, sy, 4.0, -90.0 + d * 12.0)
    # the near tail flipper, lying back along the ground (thrown up as it flops onto its chest)
    tf = [(-16.6 + gather, -2.6 - tl * 0.5), (-21.0 + gather, -4.8 - tl), (-23.6 + gather, -4.0 - tl * 1.3), (-22.4 + gather, -1.6 - tl * 1.2),
          (-23.4 + gather, 0.4 - tl * 1.0), (-19.0 + gather, -0.2 - tl * 0.5)]
    mass(draw, Poly(at(spline(tf, n=3))), SEAL_DK, sh=(0.8, 0.8), hi=(0.5, 0.5), lw=1.0)
    stroke(draw, at([(-18.6 + gather, -2.0 - tl * 0.6), (-21.6 + gather, -2.2 - tl * 1.1)]), 0.6, ink(SEAL_DK))
    # the near fore-flipper, planted under the chest; braced up as it rears, splayed as it flops
    _seal_flipper(draw, at, (sh_u, sh_v), (9.4 + reach * 1.2, -3.0 - (1.0 if g.strike else 0.0)), 1.0, lift=1.6 if g.ready else 0.0)
    # the head on top of the neck: thrown back to roar, down and forward with the jaws wide as it flops
    hu = 6.8 + reach * 1.1 + g.k(0.0, -0.4, -1.2, ready=-1.4, strike=1.2)
    hv = -32.4 - rear + g.k(0.0, -0.2, -0.4, ready=-0.6, strike=0.4) + (0.6 if g.walking and not g.passing else 0.0)
    tilt = g.k(0.0, -10.0, -24.0, ready=-30.0, strike=14.0, walk=-3.0 * step)
    gape = g.k(0.0, 0.3, 1.0, ready=1.1, strike=1.3)
    swell = g.k(0.0, 0.6, 1.2, ready=1.4, strike=0.2)
    (hx, hy), = at([(hu, hv)])
    hat = _seal_head_side(draw, g, hx, hy, d, tilt, SEAL_K, gape, swell)
    if g.strike:
        (sx, sy), = hat([(7.4, 7.4)])
        snap(draw, sx, sy, 60.0 if d > 0 else 120.0, r=2.8, col=(255, 248, 228))
        dust(draw, bx + d * 9.0, base - 0.6, k=0.6, col=(236, 226, 186))
    if g.ready:
        dust(draw, bx - d * 18.0, base - 0.4, k=0.4, col=(236, 226, 186))


def _seal_face(draw, g, hx, hy, k, gape=0.0, swell=0.0, tilt=0.0):
    """The head coming at the camera: a round head, whisker pads either side of the trunk of a nose hung down the
    middle of the face over the mouth, small black eyes in folds under a scowl, two tusks, the jaw below; tipped
    back (`tilt` up to 1) the face goes up and the chin shows."""
    def H(u, v):
        return (hx + u * k, hy + v * k)

    def P(pts):
        return Poly([H(u, v) for (u, v) in pts])

    jaw = gape * 2.8
    up = tilt
    # the jaw under the pads, dropped open to roar
    if gape > 0.2:
        mass(draw, P(oval(0.0, 5.6 + jaw * 0.5 - up * 0.6, 4.6, 1.6 + jaw * 0.6)), SEAL_MAW, sh=None, hi=None, lw=0.9)
        Ell(*H(0.0, 6.4 + jaw * 0.7 - up * 0.6), 2.6 * k, 1.1 * k).draw(draw, fill=SEAL_TONGUE)
    mass(draw, P(spline([(-3.8, 5.6 + jaw - up * 0.6), (0.0, 7.0 + jaw - up * 0.6), (3.8, 5.6 + jaw - up * 0.6), (3.0, 8.0 + jaw - up * 0.4),
                         (0.0, 8.8 + jaw - up * 0.4), (-3.0, 8.0 + jaw - up * 0.4)], n=3)), mix(SEAL, SEAL_LT, 0.5), sh=(0.6, 0.8), hi=None, lw=1.0,
         line_col=SEAL_INK)
    head = [P(oval(0.0, -0.6 - up * 0.8, 7.8, 6.8)), P(oval(-3.8, 3.8 - up * 0.6, 4.4, 3.6)), P(oval(3.8, 3.8 - up * 0.6, 4.4, 3.6))]
    pads = [(P(oval(s * 4.0, 4.2 - up * 0.6, 3.6, 2.8)), mix(SEAL, SEAL_LT, 0.5)) for s in (-1, 1)]
    mass(draw, head, SEAL, sh=(1.8, 1.6), hi=(1.0, 1.0), gloss=(hx - 3.6 * k, hy - 4.6 * k - up * k, 2.4 * k, 1.0 * k),
         patches=pads + [(P([(-8.0, -9.0), (8.0, -9.0), (5.0, -5.0 - up), (0.0, -4.0 - up), (-5.0, -5.0 - up)]), SEAL_DK, shade(SEAL_DK, 0.6))])
    for s in (-1, 1):
        for (u0, v0, u1, v1) in ((5.6, 3.8, 9.6, 3.0), (5.6, 5.0, 9.4, 6.0)):
            stroke(draw, [H(s * u0, v0 - up * 0.6), H(s * u1, v1 - up * 0.6)], 0.6, SEAL_WHISKER)
        _seal_tusk(draw, *H(s * 3.0, 5.6 - up * 0.6), dx=s * 0.3, ln=2.8 * k * 0.9, w=0.85)
        ex, ey = H(s * 4.4, -2.0 - up * 1.2)
        bead(draw, ex, ey, 1.3 * k, col=SEAL_EYE)
        brow(draw, *(H(s * 7.0, -5.0 - up * 1.2) + H(s * 1.8, -3.4 - up * 1.2)), w0=1.3 * k, w1=0.5 * k, col=SEAL_INK)
    # the trunk of a nose down the middle of the face, over the mouth
    sw = swell
    nose = P(spline([(-1.8 - sw * 0.4, -3.4 - up), (1.8 + sw * 0.4, -3.4 - up), (2.4 + sw * 0.8, 1.0 - up * 0.8), (2.2 + sw * 0.9, 5.6 - up * 0.5),
                     (0.0, 6.8 + sw * 0.4 - up * 0.5), (-2.2 - sw * 0.9, 5.6 - up * 0.5), (-2.4 - sw * 0.8, 1.0 - up * 0.8)], n=3))
    mass(draw, nose, SEAL_NOSE, sh=(1.0, 1.0), hi=(0.6, 0.6), lw=1.0, gloss=(hx - 0.8 * k, hy - 1.6 * k - up * k, 0.8 * k, 1.4 * k))
    for v in (-2.0, -0.6):
        stroke(draw, [H(-1.4 - sw * 0.4, v + 0.5 - up * 0.8), H(0.0, v - up * 0.8), H(1.4 + sw * 0.4, v + 0.5 - up * 0.8)], 0.6, ink(SEAL_NOSE))
    for s in (-1, 1):
        Ell(*H(s * 1.1, 5.4 + sw * 0.3 - up * 0.5), 0.65 * k, 0.85 * k).draw(draw, fill=ink(SEAL_NOSE))


def _seal_front(draw, g, cx, base):
    step = g.step
    lean = g.k(0.0, walk=step * 1.6)
    hump = g.k(0.0, 0.0, 0.4, walk=2.0 if g.passing else 0.0)
    rear = g.k(0.0, 0.6, 1.4, ready=4.4, strike=-7.0, walk=-1.0 if g.passing else 0.0)
    breath = g.breath * 0.6
    # the tail flippers beyond, out either side at the foot
    for s in (-1, 1):
        mass(draw, Poly(spline([(cx + s * 9.0, base - 5.4), (cx + s * 15.4, base - 6.4), (cx + s * 18.6, base - 4.0), (cx + s * 15.6, base - 2.4),
                                (cx + s * 10.0, base - 2.8)], n=3)), SEAL_FAR, sh=(0.6, 0.6), hi=None, lw=1.0)
    # the fore-flippers, planted out either side; heaved in turn as it humps along, braced as it rears, flung out
    # as it flops onto its chest
    for s in (-1, 1):
        lift = 2.0 if step * s > 0 else 0.0
        if g.ready:
            lift = 1.6
        out = g.k(16.4, ready=17.4, strike=18.6)
        sx_, sy_ = cx + s * 12.0 + lean * 0.4, base - 15.0 - rear * 0.4
        wx, wy = cx + s * out, base - 3.6 - lift
        fan = [(wx - s * 2.6, wy - 0.6), (wx + s * 2.6, wy - 1.4), (wx + s * 6.2, wy + 0.6), (wx + s * 5.6, wy + 2.6), (wx + s * 1.4, wy + 2.6),
               (wx - s * 2.4, wy + 2.0)]
        mass(draw, [Limb([(sx_, sy_), (cx + s * (out - 1.6), base - 9.6 - lift), (wx, wy)], [4.8, 4.0, 3.2]), Poly(spline(fan, n=3))], SEAL_DK,
             sh=(1.2, 1.0), hi=(0.6, 0.6), lw=1.1)
        for i in range(3):
            fang(draw, wx + s * (2.0 + i * 1.4), wy + 2.0 - i * 0.5, s * 0.6, 1.4, 0.5, (40, 34, 44))
    # the body: a pear of blubber as wide as the tile at the ground, the chest paler down its front, the neck in rolls
    body = [Poly(spline([(cx - 15.6 + lean * 0.2, base - 1.0), (cx - 16.4 + lean * 0.3, base - 9.0 - hump), (cx - 12.6 + lean * 0.6, base - 20.0 - rear * 0.6),
                         (cx - 9.0 + lean, base - 28.6 - rear - breath), (cx + lean, base - 33.0 - rear - breath),
                         (cx + 9.0 + lean, base - 28.6 - rear - breath), (cx + 12.6 + lean * 0.6, base - 20.0 - rear * 0.6),
                         (cx + 16.4 + lean * 0.3, base - 9.0 - hump), (cx + 15.6 + lean * 0.2, base - 1.0), (cx, base + 0.4)], n=4))]
    body += [Poly(oval(cx + s * (10.6 - i * 1.6) + lean * (0.8 - i * 0.1), base - 20.0 - i * 6.0 - rear * (0.6 + i * 0.2), 4.4, 3.0, s * 20.0))
             for s in (-1, 1) for i in range(2)]
    chest = Poly(spline([(cx - 7.6 + lean * 0.6, base - 2.0), (cx - 9.0 + lean * 0.6, base - 11.0), (cx - 5.6 + lean, base - 23.0 - rear),
                         (cx + 5.6 + lean, base - 23.0 - rear), (cx + 9.0 + lean * 0.6, base - 11.0), (cx + 7.6 + lean * 0.6, base - 2.0)], n=4))
    mass(draw, body, SEAL, sh=(2.2, 2.0), hi=(1.2, 1.2), gloss=(cx - 9.0 + lean * 0.6, base - 16.0 - rear * 0.6, 2.4, 3.4),
         patches=[(chest, SEAL_LT, shade(SEAL_LT, 1.0))])
    for (v, w) in ((25.0, 8.0), (19.0, 10.2)):
        stroke(draw, [(cx - w + lean * 0.8, base - v - rear * 0.8), (cx + lean, base - v + 2.4 - rear * 0.8), (cx + w + lean * 0.8, base - v - rear * 0.8)],
               0.9, SEAL_INK)
    _seal_scars(draw, lambda pts: [(cx + u + lean, base + v - rear * 0.8) for (u, v) in pts],
                [((3.4, -21.0), (7.0, -24.0)), ((5.4, -19.6), (8.8, -22.4)), ((-9.6, -14.6), (-6.6, -17.0))])
    _seal_star(draw, cx - 12.0 + lean * 0.4, base - 9.6 - hump * 0.6, 3.8, -100.0)
    k = g.k(SEAL_K, ready=SEAL_K, strike=SEAL_K * 1.1)
    hx = cx + lean * 1.3
    hy = base - 36.6 - rear + g.k(0.0, -0.4, -0.8, ready=-1.0, strike=1.2) + (0.6 if g.walking and not g.passing else 0.0)
    _seal_face(draw, g, hx, hy, k, gape=g.k(0.0, 0.3, 1.0, ready=1.1, strike=1.3), swell=g.k(0.0, 0.6, 1.2, ready=1.4, strike=0.2),
               tilt=g.k(0.0, 0.6, 1.4, ready=1.6, strike=0.0))
    if g.strike:
        snap(draw, hx + 10.0, hy + 8.0, 40.0, r=2.8, col=(255, 248, 228))
        dust(draw, cx, base - 0.4, k=0.7, col=(236, 226, 186), spread=1.4)
    if g.ready:
        dust(draw, cx - 14.0, base - 0.4, k=0.4, col=(236, 226, 186))


def _seal_back(draw, g, cx, base):
    step = g.step
    lean = g.k(0.0, walk=step * 1.6)
    hump = g.k(0.0, 0.0, 0.4, walk=2.0 if g.passing else 0.0)
    rear = g.k(0.0, 0.6, 1.4, ready=4.4, strike=-7.0, walk=-1.0 if g.passing else 0.0)
    breath = g.breath * 0.6
    # beyond: the head over the shoulders, the back of a round skull, the nose's sides past it; thrown back to roar
    hx = cx + lean * 1.3
    hy = base - 36.4 - rear + g.k(0.0, -0.4, -1.0, ready=-1.4, strike=2.0)
    k = SEAL_K
    up = g.k(0.0, 0.6, 1.4, ready=1.6, strike=-0.6)
    if g.strike:
        snap(draw, hx + 10.4, hy - 6.0, -60.0, r=2.8, col=(255, 248, 228))
    # it looks back over its shoulder: the trunk of its nose and its whisker pad past the right of its head, one eye
    # in its fold showing at the head's edge
    tip = g.k(0.0, 0.4, 1.0, ready=1.2, strike=0.0)
    nose = [(hx + 4.0 * k, hy - 1.6 * k - up), (hx + 9.0 * k + tip * 0.6, hy - 0.6 * k - up), (hx + 10.6 * k + tip, hy + 2.6 * k - up * 0.8),
            (hx + 9.6 * k + tip, hy + 5.0 * k - up * 0.6), (hx + 8.0 * k, hy + 4.6 * k - up * 0.6), (hx + 7.8 * k, hy + 2.0 * k - up * 0.8),
            (hx + 4.6 * k, hy + 1.6 * k - up)]
    mass(draw, Poly(oval(hx + 6.4 * k, hy + 3.8 * k - up * 0.7, 3.2 * k, 2.4 * k, -10.0)), mix(SEAL, SEAL_LT, 0.5), sh=(0.6, 0.6), hi=None, lw=1.0)
    for (v0, v1) in ((3.0, 2.0), (4.2, 5.2)):
        stroke(draw, [(hx + 8.6 * k, hy + v0 * k - up * 0.7), (hx + 12.0 * k, hy + v1 * k - up * 0.7)], 0.7, SEAL_WHISKER)
    mass(draw, Poly(spline(nose, n=3)), SEAL_NOSE, sh=(0.8, 0.8), hi=(0.5, 0.5), lw=1.0)
    mass(draw, Poly(oval(hx, hy - 0.4 * k - up * 0.6, 7.6 * k, 6.6 * k)), SEAL, sh=(1.6, 1.6), hi=(1.0, 1.0),
         patches=[(Poly(oval(hx - 0.8 * k, hy - 2.0 * k - up * 0.6, 5.6 * k, 4.6 * k)), SEAL_DK, shade(SEAL_DK, 0.6))])
    bead(draw, hx + 6.0 * k, hy - 1.4 * k - up * 0.8, 1.05 * k, col=SEAL_EYE)
    brow(draw, hx + 3.6 * k, hy - 3.8 * k - up * 0.8, hx + 7.4 * k, hy - 2.6 * k - up * 0.8, 1.1 * k, 0.4 * k, SEAL_INK)
    # the fore-flippers out either side
    for s in (-1, 1):
        lift = 2.0 if step * s < 0 else 0.0
        out = g.k(16.4, ready=17.0, strike=18.4)
        wx, wy = cx + s * out, base - 4.6 - lift
        fan = [(wx - s * 2.4, wy - 0.6), (wx + s * 2.4, wy - 1.6), (wx + s * 5.8, wy - 0.4), (wx + s * 5.0, wy + 1.8), (wx - s * 2.2, wy + 1.4)]
        mass(draw, [Limb([(cx + s * 11.0 + lean * 0.4, base - 15.6 - rear * 0.4), (cx + s * (out - 1.6), base - 10.0 - lift), (wx, wy)],
                         [4.6, 3.8, 3.0]), Poly(spline(fan, n=3))], SEAL_DK, sh=(1.2, 1.0), hi=(0.6, 0.6), lw=1.1)
    # the back, a great slab tapering down to the tail, darker down its spine, the neck's rolls across it
    body = [Poly(spline([(cx - 15.0 + lean * 0.2, base - 4.0), (cx - 16.0 + lean * 0.3, base - 11.0 - hump), (cx - 12.6 + lean * 0.6, base - 21.0 - rear * 0.6),
                         (cx - 8.6 + lean, base - 29.0 - rear - breath), (cx + lean, base - 32.4 - rear - breath),
                         (cx + 8.6 + lean, base - 29.0 - rear - breath), (cx + 12.6 + lean * 0.6, base - 21.0 - rear * 0.6),
                         (cx + 16.0 + lean * 0.3, base - 11.0 - hump), (cx + 15.0 + lean * 0.2, base - 4.0), (cx + 6.0, base - 1.4), (cx - 6.0, base - 1.4)],
                        n=4))]
    body += [Poly(oval(cx + s * (10.6 - i * 1.6) + lean * (0.8 - i * 0.1), base - 21.0 - i * 6.0 - rear * (0.6 + i * 0.2), 4.4, 3.0, s * 20.0))
             for s in (-1, 1) for i in range(2)]
    saddle = Poly([(cx - 20.0, base - 40.0), (cx + 20.0, base - 40.0), (cx + 20.0, base - 24.0 - rear * 0.8), (cx + lean, base - 21.0 - rear * 0.8),
                   (cx - 20.0, base - 24.0 - rear * 0.8)])
    mass(draw, body, SEAL, sh=(2.2, 2.0), hi=(1.2, 1.2), gloss=(cx - 9.6 + lean * 0.6, base - 17.0 - rear * 0.6, 2.4, 3.4),
         patches=[(saddle, SEAL_DK, shade(SEAL_DK, 0.7))])
    for (v, w) in ((27.4, 8.6), (21.4, 11.0)):
        stroke(draw, [(cx - w + lean * 0.8, base - v - rear * 0.8), (cx + lean, base - v - 2.6 - rear * 0.8), (cx + w + lean * 0.8, base - v - rear * 0.8)],
               0.9, SEAL_INK)
    _seal_scars(draw, lambda pts: [(cx + u + lean, base + v - rear * 0.8) for (u, v) in pts],
                [((-7.6, -23.6), (-4.2, -26.4)), ((-5.6, -22.0), (-2.2, -24.8)), ((6.6, -15.0), (9.6, -17.6))])
    _seal_star(draw, cx + 9.0 + lean * 0.5, base - 13.0 - rear * 0.4, 3.8, -70.0)
    # the tail flippers, nearest, fanned out on the ground either side of the tail; lifted as it flops forward
    tw = g.k(0.0, walk=step * 1.0)
    tl = g.k(0.0, 0.3, 0.6, ready=1.0, strike=2.4)
    for s in (-1, 1):
        fl = [(cx + s * 1.4 + tw, base - 4.2 - tl), (cx + s * 7.0 + tw, base - 4.6 - tl * 1.2), (cx + s * 11.6 + tw * 1.2, base - 2.8 - tl * 1.4),
              (cx + s * 10.6 + tw * 1.2, base - 0.6 - tl * 1.2), (cx + s * 6.4 + tw, base - 0.4 - tl), (cx + s * 2.0 + tw, base - 1.4 - tl)]
        mass(draw, Poly(spline(fl, n=3)), SEAL_DK, sh=(0.8, 0.8), hi=(0.5, 0.5), lw=1.0)
        stroke(draw, [(cx + s * 4.0 + tw, base - 2.6 - tl), (cx + s * 8.6 + tw * 1.1, base - 2.4 - tl * 1.2)], 0.6, ink(SEAL_DK))
    if g.ready:
        dust(draw, cx + 14.0, base - 0.4, k=0.4, col=(236, 226, 186))
    if g.strike:
        dust(draw, cx, base - 0.2, k=0.6, col=(236, 226, 186), spread=1.4)


def draw_mob_seal(draw, ox, oy, direction, frame):
    d, back, base, cx, _ = _setup(ox, oy, direction, frame, bob=STILL)
    g = Gait(frame)
    if d:
        _seal_side(draw, g, cx, base, d)
    elif back:
        _seal_back(draw, g, cx, base)
    else:
        _seal_front(draw, g, cx, base)


MOB_ARCHIPELAGO_DRAW_FUNCTIONS = {
    'mob_panther': draw_mob_panther,
    'mob_mudskipper': draw_mob_mudskipper,
    'mob_monitor': draw_mob_monitor,
    'mob_seal': draw_mob_seal,
}


def main():
    for name, draw_func in MOB_ARCHIPELAGO_DRAW_FUNCTIONS.items():
        generate_character(name, draw_func=draw_func)


if __name__ == "__main__":
    main()
