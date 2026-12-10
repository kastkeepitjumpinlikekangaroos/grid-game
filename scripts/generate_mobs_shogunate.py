#!/usr/bin/env python3
"""The mobs of the Shogunate (plans/mmo-zones-5-shogunate.md; design/mmo.md, *Mobs*): one for each of its five
lands, five yokai, each of its own place. It is a zone added since the nine, so all five of its mobs are here,
its first (the Kappa) among them.

A mob is a character nobody plays (common/model/roster/Mobs.scala): it has a sheet as every character has, four
facings by eight poses, drawn with the same kit and held to the same rules (scripts/SPRITES.md), and is read at a
glance as a creature of its ground and not as a player. The Shogunate is the far east in spring under the sky's
bright grade: jade paddies and green grass strewn pink, bamboo over pale fallen leaves, paving and moss, grey
gravel with old snow. Each of the five is drawn as a yokai of the folk tales, cute and fierce in MapleStory's
Zipangu way, made to hold on its own land's ground there, and lays its poses out itself (`mob_kit`: SPRITES.md,
*A mob's own poses*):

- the Kappa, of the paddies (the zone's first), slow and heavy: a sumo's crouch, moss green, a cream belly, a
  turtle's shell with a pale rim, a broad flat duck's bill, a ragged bob of dark hair round the dish of water on
  its head, an indigo wrestler's belt with its cords; on jade water and green it is the darker thing. Not the
  Mudslinger (a frog), the Snapping Turtle (on four legs) or the Giant Toad. It stomps, throws salt over the ring,
  sinks into the charge with its knuckles down and shoves with its palms, the dish slopping;
- the Karakasa, of the blossom groves, quick: an old paper umbrella half open, a cone of oxblood red with a ring
  of oiled-paper tan under its tip and a tear in its paper, one great eye under a brow drawn down, a long tongue
  out, hopping on one hairy leg in a wooden sandal; on pink and green its red is the dark thing. It hops,
  flutters and licks round its eye, snaps itself shut and pops open with its tongue lashed out;
- the Tanuki, of the bamboo forest, quick and many: low and round, brown, ruffs out from its cheeks, a dark mask
  drooping round amber eyes, dark legs, a belly like a drum, a ringed tail as big as itself, a leaf on its head
  and a sake flask on a red cord round its neck. Not the Badger (grey, a white stripe) nor the Giant Rat. It
  trots, sits up to drum its belly, bristles and bites;
- the Kitsune, of the shrine steps, quick, and it throws foxfire from a few cells off: a white fox of the shrines
  sitting up, a head a size up, narrow gold eyes under red marks, a red bib tied round its neck, three great tails
  fanned out each tipped in blue fire; white on stone and moss, so inked heavily. Not the Wolf or Fenrir (big,
  dark), nor the Jackal. It trots low with its tails streaming, fans them wide, sweeps them up over its back and
  whips them forward;
- the Oni, of the hot springs, slow and heavy: it fills the frame, red skin, a head a size up in a wild black
  mane, two horns, tusks, a bath towel folded on its head and steam coming off it, a tiger's skin at its waist, an
  iron club studded pale over its shoulder; on earth, grey gravel and snow. Not the Citadel's Ogre (grey-green, a
  small head, a tree for a club), nor the Cyclops or the Minotaur. It stomps, laughs, heaves its club up over
  its head and smashes it down.

None has the roster's big eye (`ms_eye`): a kappa's round yellow eye with a slit, the umbrella's one round eye, a
tanuki's amber bead in its mask, a fox's narrow gold slits, the oni's bulging yellow ones under its brows.

    python3 scripts/generate_mobs_shogunate.py     # -> sprites/mob_*.png for these (run from the repo's root)
    python3 scripts/generate_mobs.py               # every mob
"""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from sprite_base import (
    Ell, Limb, Poly, arc_pts, burst, creature_setup as _setup, flame, generate_character, glow, lit, shade, slash, stroke,
    xform,
)
from mob_kit import Gait, bead, dust, fang, frame_at, lock, mass, oval, snap, spline

STILL = (0, 0, 0, 0)


def _turn(pts, cu, cv, deg):
    """Points of a part's own frame turned `deg` degrees about (cu, cv) in it (positive swings its front down): a
    jaw dropped open about its hinge, a tongue flung out."""
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    return [(cu + (u - cu) * c - (v - cv) * s, cv + (u - cu) * s + (v - cv) * c) for (u, v) in pts]


def _lerp(a, b, t):
    return a + (b - a) * t


# ===================================================================
# KAPPA -- the paddies' mob and the zone's first: a river imp who wrestles, squat in a sumo's crouch, moss green,
# a cream belly, a turtle's shell with a pale rim, a duck's yellow bill, a ragged bob of hair round the dish of
# water on its head, a wrestler's indigo belt
# ===================================================================

# Slow and heavy, three to a camp: it stands up to its knees in the paddies and wrestles whoever passes. Wide rather
# than tall, its arms held out to grapple, the darker thing on the paddies' jade and the grass's green; the dish on
# its head the one bright thing about it, and its bill the warm one. A chibi of a kappa (2026-12-10, `mob_kit`): **a
# head as wide as its shoulders** under **a ragged bob of dark hair round the dish** (what says kappa and not turtle
# from a screen away), the dish a size up and brimming, **a broad flat duck's bill** across the bottom of its face
# (wide and flat, never a beak down the middle: that is an owl), round yellow eyes with a slit under brows drawn down,
# and **a sumo's indigo belt** (`mawashi`) with its cords hanging in front and its knot behind. It stomps along,
# its weight going over onto each foot; idles slapping its belly, then flings a handful of salt up over the ring as a
# sumo does; for "ready" sinks into the charge, knuckles to the ground, glaring up; and shoves, one webbed palm thrust
# out with the water slopping out of its dish.
KAPPA = (86, 140, 72)
KAPPA_DARK = (52, 94, 54)
KAPPA_LIT = (132, 182, 96)
KAPPA_FAR = (70, 116, 62)
KAPPA_INK = (26, 52, 34)
KAPPA_BELLY = (238, 224, 160)
KAPPA_BELLY_DK = (204, 186, 120)
KAPPA_SHELL = (128, 102, 58)
KAPPA_SCUTE = (86, 66, 40)
KAPPA_SHELL_INK = (58, 40, 24)
KAPPA_RIM = (232, 214, 150)
KAPPA_BEAK = (246, 196, 62)
KAPPA_BEAK_DK = (214, 148, 40)
KAPPA_BEAK_INK = (120, 70, 20)
KAPPA_HAIR = (34, 70, 52)
KAPPA_HAIR_LT = (60, 104, 76)
KAPPA_DISH = (236, 238, 228)
KAPPA_DISH_DK = (186, 192, 196)
KAPPA_WATER = (110, 200, 236)
KAPPA_WATER_DK = (60, 150, 206)
KAPPA_EYE = (255, 222, 76)
KAPPA_PUPIL = (24, 22, 18)
KAPPA_MOUTH = (120, 40, 40)
BELT = (64, 66, 150)
BELT_DK = (42, 42, 104)
BELT_LT = (102, 108, 190)
BELT_INK = (24, 22, 60)
SALT = (255, 255, 252)
SALT_INK = (150, 156, 170)
KAPPA_DUST = (226, 212, 170)


def _kp_drops(draw, pts):
    """Drops of the dish's water flying: blue, lined a deeper blue, a white glint."""
    for (x, y, r) in pts:
        Ell(x, y, r + 0.5, r + 0.5).draw(draw, fill=KAPPA_WATER_DK)
        Ell(x, y, r, r).draw(draw, fill=KAPPA_WATER)
        Ell(x - r * 0.35, y - r * 0.35, r * 0.4, r * 0.4).draw(draw, fill=(250, 255, 255))


def _kp_salt(draw, pts):
    """Grains of salt thrown over the ring: white, a grey rim so they hold on pale ground."""
    for (x, y, r) in pts:
        Ell(x, y, r + 0.45, r + 0.4).draw(draw, fill=SALT_INK)
        Ell(x, y, r, r * 0.9).draw(draw, fill=SALT)


def _kp_foot(draw, x, y, d=0, lift=0.0, far=False):
    """A webbed foot flat on the ground at (x, y): three long toes splayed (forward in profile), the web between."""
    y -= lift
    col = KAPPA_FAR if far else KAPPA
    if d:
        pts = [(x - d * 2.4, y - 2.6), (x + d * 2.6, y - 2.4), (x + d * 6.2, y - 1.0), (x + d * 6.6, y + 0.4), (x + d * 4.6, y + 0.2),
               (x + d * 4.2, y + 0.8), (x + d * 1.4, y + 0.6), (x - d * 2.8, y + 0.6)]
    else:
        pts = [(x - 3.0, y - 2.8), (x + 3.0, y - 2.8), (x + 5.0, y - 0.6), (x + 5.4, y + 0.8), (x + 3.4, y + 0.2), (x + 1.6, y + 1.2), (x, y + 0.4),
               (x - 1.6, y + 1.2), (x - 3.4, y + 0.2), (x - 5.4, y + 0.8), (x - 5.0, y - 0.6)]
    mass(draw, Poly(pts), col, sh=(0.6, 0.6), tone=KAPPA_DARK, hi=None, lw=1.0, line_col=KAPPA_INK)


def _kp_hand(draw, x, y, ang, k=1.0, far=False, fist=False, s=1):
    """A webbed hand at (x, y) pointing along `ang` (degrees, 0 to the right): a palm and three fingers splayed with
    the web between them, or balled into a fist; `s` mirrors it."""
    col = KAPPA_FAR if far else KAPPA

    def H(pts):
        return xform(pts, x, y, ang, k, s)

    if fist:
        shapes = [Poly(H(oval(0.4, 0.0, 3.0, 2.6))), Poly(H(oval(2.2, 0.6, 1.6, 1.8)))]
        mass(draw, shapes, col, sh=(0.6, 0.6), tone=KAPPA_DARK, hi=None, lw=1.0, line_col=KAPPA_INK)
        for i in (-1, 0, 1):
            stroke(draw, H([(2.0, i * 1.1), (3.0, i * 1.0)]), 0.5, KAPPA_INK)
        return
    web = Poly(H([(-1.4, -2.2), (3.4, -3.8), (5.6, -1.6), (5.8, 0.6), (5.0, 2.8), (2.6, 3.4), (-1.4, 2.2)]))
    fingers = [Limb(H([(1.0, -1.2), (4.0, -3.4), (5.6, -4.6)]), [1.4 * k, 1.1 * k, 0.8 * k], cap=True),
               Limb(H([(1.4, 0.0), (5.0, 0.2), (7.0, 0.4)]), [1.4 * k, 1.1 * k, 0.8 * k], cap=True),
               Limb(H([(1.0, 1.2), (4.0, 3.2), (5.4, 4.6)]), [1.4 * k, 1.1 * k, 0.8 * k], cap=True)]
    palm = Poly(H(oval(0.0, 0.0, 2.8, 2.6)))
    mass(draw, [web, palm] + fingers, col, sh=(0.6, 0.6), tone=KAPPA_DARK, hi=None, lw=1.0, line_col=KAPPA_INK,
         patches=[(Poly(H(oval(3.2, 0.0, 1.6, 1.6))), shade(col, 0.4))])


def _kp_dish(draw, x, y, w, tilt=0.0, brim=1.0):
    """The dish on its head, its one shine: a pale rim round brimming water, a glint on it, the water's edge a deeper
    blue."""
    def D(pts):
        return xform(pts, x, y, tilt)

    mass(draw, Poly(D(oval(0.0, 0.4, w, w * 0.4))), KAPPA_DISH, sh=(0.0, 0.8), tone=KAPPA_DISH_DK, hi=None, lw=1.0,
         line_col=shade(KAPPA_DISH_DK, 1.6))
    Poly(D(oval(0.0, 0.0, w * 0.8, w * 0.27 * brim))).draw(draw, fill=KAPPA_WATER_DK)
    Poly(D(oval(0.2, 0.2, w * 0.72, w * 0.2 * brim))).draw(draw, fill=KAPPA_WATER)
    Poly(D(oval(-w * 0.32, -0.1, w * 0.26, w * 0.07))).draw(draw, fill=(250, 255, 255))


def _kp_bill_front(draw, hx, hy, k, gape=0.0):
    """The bill head-on: broad and flat across the bottom of the face, wider than it is deep, its corners turned
    down; nostrils on its top; `gape` opens it on a dark mouth."""
    def H(u, v):
        return (hx + u * k, hy + v * k)

    if gape > 0.1:
        mass(draw, Poly([H(u, v) for (u, v) in oval(0.0, 3.6 + gape * 1.4, 5.0, 1.4 + gape * 1.6)]), KAPPA_MOUTH, sh=None, hi=None, lw=0.9,
             line_col=KAPPA_BEAK_INK, patches=[(Poly([H(u, v) for (u, v) in oval(0.0, 4.4 + gape * 2.2, 2.6, 0.9 + gape * 0.5)]), (226, 110, 120))])
        lower = [H(-5.4, 3.6 + gape * 2.8), H(-3.0, 6.0 + gape * 2.6), H(3.0, 6.0 + gape * 2.6), H(5.4, 3.6 + gape * 2.8),
                 H(3.4, 4.6 + gape * 2.6), H(-3.4, 4.6 + gape * 2.6)]
        mass(draw, Poly(lower), KAPPA_BEAK_DK, sh=None, hi=None, lw=0.9, line_col=KAPPA_BEAK_INK)
    upper = spline([H(-7.4, 2.6), H(-6.6, -0.8), H(-3.0, -2.6), H(0.0, -2.9), H(3.0, -2.6), H(6.6, -0.8), H(7.4, 2.6), H(5.4, 4.2 - gape * 0.4),
                    H(0.0, 4.6 - gape * 0.6), H(-5.4, 4.2 - gape * 0.4)], n=4)
    mass(draw, Poly(upper), KAPPA_BEAK, sh=(1.0, 1.2), tone=KAPPA_BEAK_DK, hi=(0.8, 0.8), hi_tone=(255, 236, 150), lw=1.2,
         line_col=KAPPA_BEAK_INK, gloss=H(-3.0, -1.0) + (2.0 * k, 0.7 * k))
    if gape <= 0.1:
        stroke(draw, [H(-6.8, 2.8), H(-3.6, 2.4), H(0.0, 2.2), H(3.6, 2.4), H(6.8, 2.8)], 0.8, KAPPA_BEAK_INK)
    for s in (-1, 1):
        Ell(*H(s * 1.7, -1.4), 0.6 * k, 0.4 * k).draw(draw, fill=KAPPA_BEAK_INK)


def _kp_eye(draw, x, y, k, toward, glare=1.0, shut=False):
    """A round yellow eye with a black slit (a reptile's, no roster eye), a brow of the head's dark green drawn down
    hard toward the bill."""
    if shut:
        stroke(draw, [(x - 2.0 * k, y + 0.4), (x, y - 0.8 * k), (x + 2.0 * k, y + 0.4)], 1.0, KAPPA_INK)
    else:
        Ell(x, y, 2.55 * k, 2.45 * k).draw(draw, fill=KAPPA_INK)
        Ell(x, y, 2.0 * k, 1.95 * k).draw(draw, fill=KAPPA_EYE)
        Ell(x + toward * 0.3 * k, y + 0.1, 0.6 * k, 1.5 * k).draw(draw, fill=KAPPA_PUPIL)
        Ell(x - 0.7 * k, y - 0.8 * k, 0.55 * k, 0.5 * k).draw(draw, fill=(255, 255, 255))
    bx0, by0 = x - toward * 3.0 * k, y - (3.4 + glare * 0.2) * k
    bx1, by1 = x + toward * 2.6 * k, y - (1.6 - glare * 0.9) * k
    mass(draw, Poly(lock(bx0, by0, bx1 - bx0, by1 - by0, 1.15 * k, 0.2)), KAPPA_HAIR, sh=None, hi=None, lw=0.8, line_col=KAPPA_INK)


def _kp_hair_front(draw, hx, hy, k, back=False, flare=0.0):
    """The ragged bob round the dish, head-on (or from behind, where it is the whole back of the head): a cap of dark
    hair over the crown ending in a fringe of locks over the brow and longer ones down past the cheeks."""
    def H(u, v):
        return (hx + u * k, hy + v * k)

    shapes = [Poly([H(u, v) for (u, v) in oval(0.0, -7.2, 11.6, 4.8)])]
    if back:
        shapes.append(Poly([H(u, v) for (u, v) in oval(0.0, -2.8, 11.4, 6.8)]))
        tips = [(-11.0, -1.0, -1.6, 6.0), (-8.2, 1.4, -0.8, 4.6), (-4.8, 2.6, -0.2, 3.8), (-1.6, 3.0, 0.2, 3.4), (1.6, 3.0, 0.4, 3.4),
                (4.8, 2.6, 0.6, 3.8), (8.2, 1.4, 0.8, 4.6), (11.0, -1.0, 1.6, 6.0)]
    else:
        tips = [(-11.0, -4.0, -1.4 - flare, 7.6), (-9.0, -5.6, -0.4, 3.4), (-6.0, -6.4, 0.4, 2.8), (-3.0, -6.8, 0.6, 2.4), (0.0, -7.0, 0.0, 2.6),
                (3.0, -6.8, -0.6, 2.4), (6.0, -6.4, -0.4, 2.8), (9.0, -5.6, 0.4, 3.4), (11.0, -4.0, 1.4 + flare, 7.6)]
    for (u, v, du, dv) in tips:
        shapes.append(Poly([H(a, b) for (a, b) in lock(u, v, du, dv, 1.9, 0.3)]))
    mass(draw, shapes, KAPPA_HAIR, sh=(1.0, 1.2), tone=shade(KAPPA_HAIR, 0.8), hi=(0.8, 0.8), hi_tone=KAPPA_HAIR_LT, lw=1.2,
         line_col=KAPPA_INK)


def _kp_head_front(draw, g, hx, hy, k, back=False, gape=0.0, glare=1.0, shut=False, slosh=0.0):
    """The head coming at the camera (or going away): as wide as its shoulders, the bob of hair round the dish on
    top, round eyes under a scowl, the bill across the bottom of it."""
    def H(u, v):
        return (hx + u * k, hy + v * k)

    head = [Poly([H(u, v) for (u, v) in oval(0.0, 0.0, 11.4, 9.8)])]
    mass(draw, head, KAPPA, sh=(1.8, 1.8), tone=KAPPA_DARK, hi=(1.0, 1.0), hi_tone=KAPPA_LIT, lw=1.3, line_col=KAPPA_INK,
         patches=[] if back else [(Poly([H(u, v) for (u, v) in oval(0.0, 5.8, 7.6, 3.6)]), KAPPA_LIT, KAPPA)])
    _kp_hair_front(draw, hx, hy, k, back=back, flare=g.k(0.0, 0.0, 0.6, ready=0.8, strike=1.6))
    _kp_dish(draw, *H(0.0, -10.4), 7.0 * k, tilt=g.k(0.0, 0.0, -4.0, walk=g.step * 4.0, ready=0.0, strike=6.0), brim=1.0 + slosh * 0.3)
    if back:
        return
    for s in (-1, 1):
        _kp_eye(draw, *H(s * 4.8, -0.8), k * 1.18, -s, glare=glare, shut=shut)
    _kp_bill_front(draw, hx, hy + 4.0 * k, k, gape)


def _kp_head_side(draw, g, hat, gape=0.0, glare=1.0, shut=False, d=1):
    """The head in profile in its own frame (`hat`: u forward, v down, from its middle): the round head, the bob of
    hair down its back, the dish tipped on the crown, the flat bill out before it on a hinge, the eye under a brow."""
    def P(pts):
        return Poly(hat(pts))

    # the bill: the lower half hinged at the back of the mouth, a dark mouth between
    if gape > 0.1:
        inside = _turn([(4.0, 3.4), (13.4, 3.0), (13.4, 5.0), (5.0, 5.6)], 5.0, 3.6, gape * 14.0)
        mass(draw, P(inside), KAPPA_MOUTH, sh=None, hi=None, lw=0.8, line_col=KAPPA_BEAK_INK,
             patches=[(P(_turn(oval(9.0, 4.6, 3.4, 0.9), 5.0, 3.6, gape * 10.0)), (226, 110, 120))])
    lower = _turn([(4.4, 3.2), (13.0, 3.4), (14.6, 4.4), (13.0, 6.0), (5.4, 6.0)], 5.0, 3.6, gape * 24.0)
    mass(draw, P(lower), KAPPA_BEAK_DK, sh=None, hi=None, lw=1.0, line_col=KAPPA_BEAK_INK)
    head = [P(oval(0.0, 0.0, 10.0, 9.4))]
    mass(draw, head, KAPPA, sh=(1.8, 1.8), tone=KAPPA_DARK, hi=(1.0, 1.0), hi_tone=KAPPA_LIT, lw=1.3, line_col=KAPPA_INK,
         patches=[(P(oval(4.6, 4.4, 5.4, 3.4)), KAPPA_LIT, KAPPA)])
    upper = spline([(4.0, -0.4), (9.4, -1.0), (13.6, 0.2), (15.6, 2.2), (15.0, 3.6), (12.4, 3.4), (5.0, 3.6), (3.6, 2.2)], n=4)
    mass(draw, P(upper), KAPPA_BEAK, sh=(0.8, 1.0), tone=KAPPA_BEAK_DK, hi=(0.7, 0.7), hi_tone=(255, 236, 150), lw=1.2,
         line_col=KAPPA_BEAK_INK)
    (nx_, ny_), = hat([(11.6, 0.4)])
    Ell(nx_, ny_, 0.7, 0.45).draw(draw, fill=KAPPA_BEAK_INK)
    if gape <= 0.1:
        stroke(draw, hat([(5.4, 3.0), (9.4, 3.2), (14.0, 3.4)]), 0.7, KAPPA_BEAK_INK)
    # the bob: a cap over the crown, locks down the back of the head to the neck and a short fringe over the brow
    flare = g.k(0.0, 0.0, 0.8, ready=1.0, strike=2.0)
    shapes = [P(oval(-2.4, -5.8, 9.0, 4.8))]
    for (u, v, du, dv) in ((-10.0, -3.0, -1.6 - flare, 8.0), (-8.6, -0.4, -0.8 - flare * 0.6, 7.6), (-6.0, 1.4, -0.2, 5.4),
                           (1.4, -6.4, 0.8, 3.0), (4.0, -6.0, 1.2, 2.8), (6.4, -5.2, 1.4, 2.4)):
        shapes.append(P(lock(u, v, du, dv, 1.9, 0.3)))
    mass(draw, shapes, KAPPA_HAIR, sh=(1.0, 1.2), tone=shade(KAPPA_HAIR, 0.8), hi=(0.8, 0.8), hi_tone=KAPPA_HAIR_LT, lw=1.2,
         line_col=KAPPA_INK)
    (ex, ey), = hat([(5.0, -0.4)])
    _kp_eye(draw, ex, ey, 1.0, d, glare=glare, shut=shut)
    (dx_, dy_), = hat([(-1.6, -9.6)])
    return dx_, dy_


def _kp_belt_front(draw, bx, y, w, back=False, swing=0.0, drop=0.0):
    """The mawashi head-on: an indigo band round the hips, its front flap down between the legs, its cords (`sagari`)
    hanging from it; from behind its knot."""
    band = Poly(spline([(bx - w, y - 2.4), (bx, y - 0.8), (bx + w, y - 2.4), (bx + w - 0.4, y + 1.6), (bx, y + 3.4), (bx - w + 0.4, y + 1.6)], n=4))
    shapes = [band]
    if not back:
        shapes.append(Poly([(bx - 3.6, y + 1.8), (bx + 3.6, y + 1.8), (bx + 2.4, y + 8.0), (bx - 2.4, y + 8.0)]))
    mass(draw, shapes, BELT, sh=(0.8, 1.2), tone=BELT_DK, hi=(0.7, 0.7), hi_tone=BELT_LT, lw=1.2, line_col=BELT_INK)
    if back:
        knot = [Poly(oval(bx, y - 0.4, 3.4, 3.0)), Poly([(bx - 2.0, y + 1.0), (bx + 2.0, y + 1.0), (bx + 1.4, y + 6.4), (bx - 1.4, y + 6.4)])]
        mass(draw, knot, BELT, sh=(0.6, 0.8), tone=BELT_DK, hi=(0.5, 0.5), hi_tone=BELT_LT, lw=1.1, line_col=BELT_INK)
        stroke(draw, [(bx - 1.6, y - 1.8), (bx + 1.4, y + 1.0)], 0.6, BELT_INK)
        return
    for i in range(5):
        u = (i - 2) * 1.5
        x0, y0 = bx + u * 1.1, y + 2.6
        x1, y1 = bx + u * 1.3 + swing, y + 8.6 - abs(i - 2) * 0.4 - drop
        stroke(draw, [(x0, y0), (x1, y1)], 1.5, BELT_INK)
        stroke(draw, [(x0, y0), (x1, y1 - 0.4)], 0.8, BELT_LT)


def _kappa_front(draw, g, cx, base, back):
    """Coming at the camera (or going away): the sumo's crouch, legs wide and bent, the shell's pale rim round the
    body, arms held out to grapple, the big head with its dish."""
    step = g.step
    sink = g.k(0.0, 0.6, 0.0, ready=4.4, strike=1.2, walk=0.0 if g.passing else 1.4) - (1.0 if g.passing else 0.0)
    sway = g.k(0.0, walk=step * 1.8, strike=0.0)
    bx = cx + sway
    by = base - 21.0 + sink
    breath = g.breath * 0.6
    m = -1.0 if back else 1.0            # its right: the camera's left head-on, the camera's right from behind
    # the legs, wide and bent; the weight goes over onto one, the other comes up
    for s in (-1, 1):
        lift = 2.6 if (g.walking and step * s > 0) else 0.0
        spread = g.k(0.0, ready=1.4, strike=0.6)
        hip = (bx + s * 6.4, by + 5.0)
        knee = (cx + s * (12.6 + spread), base - 9.4 - lift * 0.6 + sink * 0.3)
        foot = (cx + s * (11.4 + spread), base - 2.6 - lift)
        mass(draw, [Limb([hip, knee, foot], [5.0, 4.4, 3.6])], KAPPA_FAR if back else KAPPA, sh=(1.2, 0.6), tone=KAPPA_DARK, hi=None,
             lw=1.2, line_col=KAPPA_INK)
        _kp_foot(draw, cx + s * (11.8 + spread), base - 0.6, 0, lift, far=back)
    # the shell: behind the body, its pale rim round its sides; from behind it is the whole back
    if back:
        shell = [Poly(oval(bx, by - 1.6, 15.0, 13.4 + breath))]
        mass(draw, shell, KAPPA_SHELL, sh=(2.2, 2.2), tone=KAPPA_SCUTE, hi=(1.0, 1.0), hi_tone=lit(KAPPA_SHELL, 0.5), lw=1.3,
             line_col=KAPPA_SHELL_INK)
        stroke(draw, arc_pts(bx, by - 1.6, 13.6, 12.0 + breath, 0, 360, 30), 1.6, KAPPA_RIM)
        for (u, v) in ((0.0, -7.0), (-6.4, -3.4), (6.4, -3.4), (0.0, 0.0), (-6.4, 3.6), (6.4, 3.6), (0.0, 6.8)):
            pts = [(bx + u + 3.2 * math.cos(math.radians(a)), by - 1.6 + v + 2.9 * math.sin(math.radians(a))) for a in range(0, 361, 60)]
            stroke(draw, pts, 0.8, KAPPA_SHELL_INK)
        Ell(bx - 5.4, by - 9.6, 3.0, 1.1).draw(draw, fill=lit(KAPPA_SHELL, 0.9))
        _kp_belt_front(draw, bx, by + 9.6, 11.4, back=True)
    else:
        shell = [Poly(oval(bx, by - 1.2, 15.4, 12.6 + breath))]
        mass(draw, shell, KAPPA_SHELL, sh=None, hi=None, lw=1.2, line_col=KAPPA_SHELL_INK)
        stroke(draw, arc_pts(bx, by - 1.2, 14.4, 11.6 + breath, 150, 390, 22), 1.6, KAPPA_RIM)
        body = [Poly(oval(bx, by, 12.8, 11.4 + breath)), Poly(oval(bx, by + 5.6, 11.6, 6.0))]
        belly = Poly(oval(bx, by + 1.4, 8.8, 9.0 + breath))
        mass(draw, body, KAPPA, sh=(2.2, 2.2), tone=KAPPA_DARK, hi=(1.0, 1.0), hi_tone=KAPPA_LIT, lw=1.3, line_col=KAPPA_INK,
             patches=[(belly, KAPPA_BELLY, KAPPA_BELLY_DK)])
        for v in (-3.4, 0.4, 4.2):
            stroke(draw, arc_pts(bx, by + v - 3.0, 7.0, 3.0, 35, 145, 8), 0.7, KAPPA_BELLY_DK)
        _kp_belt_front(draw, bx, by + 9.4, 12.0, swing=g.k(0.0, walk=-step * 1.2, strike=1.4), drop=sink * 0.6)
    # the arms: out wide to grapple; the salt flung up over the ring; knuckles down for the charge; the shove
    sh_y = by - 8.0
    hy = by - 17.4 + g.k(0.0, -0.4, -0.2, ready=2.0, strike=-0.4)
    for s in (-1, 1):
        far = back
        shoulder = (bx + s * 10.6, sh_y)
        mine = s == m        # its right arm, the one that throws the salt and shoves
        if g.ready:
            elbow, hand, ang, fist = (bx + s * 15.6, by + 1.0), (bx + s * 10.6, base - 2.4), 90.0, True
        elif g.strike:
            elbow, hand, ang, fist = (bx + s * 16.6, by - 1.0), (bx + s * 12.4, by - 3.4), -90.0, False
        elif g.idle and mine:
            if g.t == 2:
                elbow, hand, ang, fist = (bx + s * 15.4, sh_y - 5.0), (bx + s * 17.0, sh_y - 13.0), -90.0 + s * 14.0, False
            else:
                elbow, hand, ang, fist = (bx + s * 14.4, sh_y + 4.0), (bx + s * 7.4, by + 1.6), 180.0 if s > 0 else 0.0, False
        else:
            swing = (step * s * 1.6) if g.walking else 0.0
            elbow = (bx + s * 16.0 - sway * 0.3, sh_y + 4.0)
            hand = (bx + s * 16.8 - sway * 0.4, sh_y + 10.6 + swing)
            ang, fist = 90.0 + s * -18.0, False
        mass(draw, [Limb([shoulder, elbow, hand], [4.2, 3.8, 3.2], cap0=True)], KAPPA_FAR if far else KAPPA, sh=(1.0, 1.0),
             tone=KAPPA_DARK, hi=None if far else (0.6, 0.6), hi_tone=KAPPA_LIT, lw=1.2, line_col=KAPPA_INK)
        if not (g.strike and not back):
            _kp_hand(draw, hand[0], hand[1], ang, 1.0, far=far, fist=fist, s=s if s > 0 else -1)
    if g.strike and not back:
        # the shove: both palms thrust out at the camera, big and open, the flash of the blow behind them
        for s in (-1, 1):
            burst(draw, bx + s * 14.0, by - 7.0, 5.6, (190, 236, 255), points=6, rot=12.0 + s * 20.0, strength=0.8, rim=KAPPA_WATER_DK)
    gape = g.k(0.0, 0.0, 0.8, ready=0.4, strike=1.0)
    glare = g.k(1.0, 0.8, 0.6, ready=1.6, strike=1.4)
    slosh = g.k(0.0, 0.4, 0.6, ready=0.0, strike=1.0, walk=0.6)
    _kp_head_front(draw, g, bx + g.k(0.0, strike=-m * 1.0), hy, g.k(1.0, strike=1.05), back=back, gape=gape, glare=glare,
                   shut=g.idle and g.t == 2, slosh=slosh)
    dish_y = hy - 10.4
    if g.strike and not back:
        for s in (-1, 1):
            _kp_hand(draw, bx + s * 12.4, by - 3.4, -90.0 + s * 16.0, 1.4, fist=False, s=-s)
        _kp_drops(draw, [(bx + 9.0, dish_y - 3.2, 1.3), (bx - 7.6, dish_y - 2.0, 1.1), (bx + 3.4, dish_y - 6.0, 1.0), (bx - 2.8, dish_y - 5.0, 0.9)])
    elif g.strike:
        _kp_drops(draw, [(bx + 8.0, dish_y - 2.6, 1.2), (bx - 6.0, dish_y - 3.4, 1.0)])
        for s in (-1, 1):
            snap(draw, bx + s * 14.0, sh_y - 8.0, -90.0, r=2.4, col=(220, 244, 255), rim=KAPPA_WATER_DK)
    if g.walking and not g.passing:
        _kp_drops(draw, [(bx - step * 9.0, dish_y - 1.6, 1.0)])
    if g.idle and g.t == 2:
        hx_ = bx + m * 17.0
        _kp_salt(draw, [(hx_ - m * 1.0, sh_y - 17.6, 0.9), (hx_ - m * 4.6, sh_y - 19.2, 0.8), (hx_ - m * 8.4, sh_y - 19.6, 0.9),
                        (hx_ - m * 12.0, sh_y - 18.4, 0.7), (hx_ + m * 1.6, sh_y - 20.6, 0.7), (hx_ - m * 6.6, sh_y - 22.4, 0.7)])
    if g.idle and g.t == 1 and not back:
        _kp_salt(draw, [(bx + m * 7.4, by + 0.4, 0.7), (bx + m * 8.6, by - 0.6, 0.6)])
    if g.ready:
        dust(draw, cx + m * 9.0, base - 0.4, k=0.36, col=KAPPA_DUST)


def _kappa_side(draw, g, cx, base, d):
    """In profile: the crouch, the shell big on its back with its pale rim, the head with its flat bill out before
    it, the near arm out to grapple."""
    f = g.frame
    step = g.step
    lean = g.k(4.0, 4.0, -4.0, ready=28.0, strike=10.0, walk=6.0 + step * 2.0)
    sink = g.k(0.0, 0.6, 0.0, ready=3.4, strike=0.8, walk=0.0 if g.passing else 1.2) - (1.0 if g.passing else 0.0)
    px = cx + d * g.k(-1.6, ready=-4.0, strike=1.0)
    py = base - 15.0 + sink
    at = frame_at(px, py, d * lean, d)
    breath = g.breath * 0.6
    lift_near = 2.6 if (g.walking and f == 1) else 0.0
    lift_far = 2.6 if (g.walking and f == 3) else 0.0
    fsw = g.k(0.0, ready=-1.4, strike=3.0, walk=step * 2.4)
    # the far leg and arm, a shade back
    hip_far = (px - d * 1.0, py - 1.0)
    mass(draw, [Limb([hip_far, (px + d * (5.6 - fsw * 0.4), base - 8.6 - lift_far), (px + d * (2.6 - fsw), base - 2.6 - lift_far)], [4.4, 3.8, 3.2])],
         KAPPA_FAR, sh=(1.0, 0.6), tone=KAPPA_DARK, hi=None, lw=1.2, line_col=KAPPA_INK)
    _kp_foot(draw, px + d * (2.6 - fsw), base - 0.6, d, lift_far, far=True)
    # the far arm: out ahead and higher, or down for the charge
    (fs_x, fs_y), = at([(3.0, -17.6)])
    if g.ready:
        fe, fh, fang_, ffist = at([(9.4, -9.0)])[0], (px + d * 15.4, base - 2.2), 90.0, True
    elif g.strike:
        fe, fh, fang_, ffist = at([(10.0, -11.0)])[0], (cx + d * 15.0, fs_y + 5.4), (0.0 if d > 0 else 180.0) - d * 10.0, False
    else:
        fe, fh, fang_, ffist = at([(10.0, -17.0)])[0], at([(15.6, -14.4)])[0], (0.0 if d > 0 else 180.0) + d * 20.0, False
    mass(draw, [Limb([(fs_x, fs_y), fe, fh], [3.8, 3.4, 2.9], cap0=True)], KAPPA_FAR, sh=(1.0, 1.0), tone=KAPPA_DARK, hi=None, lw=1.2,
         line_col=KAPPA_INK)
    _kp_hand(draw, fh[0], fh[1], fang_, 0.9, far=True, fist=ffist, s=d)
    # the shell on its back: domed, its pale rim, its scutes
    shell = [Poly(at(oval(-7.6, -10.0, 9.6, 12.4 + breath, 6.0)))]
    (gx, gy), = at([(-10.0, -17.0)])
    mass(draw, shell, KAPPA_SHELL, sh=(1.8, 1.8), tone=KAPPA_SCUTE, hi=(1.0, 1.0), hi_tone=lit(KAPPA_SHELL, 0.5), lw=1.3,
         line_col=KAPPA_SHELL_INK, gloss=(gx, gy, 2.4, 1.0))
    for (u0, v0, u1, v1) in ((-15.6, -13.6, -9.0, -12.4), (-15.4, -5.6, -8.6, -6.4), (-9.0, -21.6, -8.6, -0.4)):
        stroke(draw, at([(u0, v0), (u1, v1)]), 0.8, KAPPA_SHELL_INK)
    stroke(draw, at(arc_pts(-7.6, -10.0, 9.6, 12.4 + breath, 75, 285, 18)), 1.7, KAPPA_RIM)
    # the body, its belly toward where it goes, the belt round its hips
    body = [Poly(at(oval(1.0, -8.6, 9.4, 11.0 + breath))), Poly(at(oval(0.0, -1.4, 8.6, 5.0)))]
    belly = Poly(at(oval(6.0, -7.4, 4.8, 9.0 + breath)))
    mass(draw, body, KAPPA, sh=(2.0, 2.0), tone=KAPPA_DARK, hi=(1.0, 1.0), hi_tone=KAPPA_LIT, lw=1.3, line_col=KAPPA_INK,
         patches=[(belly, KAPPA_BELLY, KAPPA_BELLY_DK)])
    band = Poly(at([(-7.6, -1.4), (9.4, -3.2), (10.0, 0.2), (8.6, 3.0), (-7.0, 3.2)]))
    flap = Poly(at([(6.0, 1.0), (9.8, 0.6), (8.4, 7.4), (5.4, 7.2)]))
    mass(draw, [band, flap], BELT, sh=(0.8, 1.2), tone=BELT_DK, hi=(0.6, 0.6), hi_tone=BELT_LT, lw=1.2, line_col=BELT_INK)
    for i in range(3):
        a0 = at([(7.2 + i * 1.0, 2.6)])[0]
        a1 = at([(7.0 + i * 1.2 + g.k(0.0, walk=-step * 0.8, strike=-1.6) - lean * 0.06, 9.2 - i * 0.4)])[0]
        stroke(draw, [a0, a1], 1.4, BELT_INK)
        stroke(draw, [a0, (a1[0], a1[1] - 0.4)], 0.7, BELT_LT)
    # the near leg, bent, its foot flat
    hip = (px + d * 2.0, py - 0.4)
    mass(draw, [Limb([hip, (px + d * (8.2 + fsw * 0.4), base - 8.8 - lift_near), (px + d * (5.0 + fsw), base - 2.6 - lift_near)], [5.0, 4.4, 3.6])],
         KAPPA, sh=(1.2, 0.6), tone=KAPPA_DARK, hi=None, lw=1.2, line_col=KAPPA_INK)
    _kp_foot(draw, px + d * (5.0 + fsw), base - 0.6, d, lift_near)
    # the head, carried forward on a short neck
    tilt = g.k(0.0, 0.0, -14.0, ready=-24.0, strike=-14.0, walk=step * -2.0)
    (nx0, ny0), = at([(4.0, -20.0)])
    hx = nx0 + d * g.k(1.0, ready=-1.4, strike=0.6)
    hy = ny0 - 6.0 + g.k(0.0, -0.4, -0.4, ready=2.4, strike=0.4)
    hat = frame_at(hx, hy, d * (lean + tilt), d)
    gape = g.k(0.0, 0.0, 0.8, ready=0.5, strike=1.0)
    _kp_head_side(draw, g, hat, gape=gape, glare=g.k(1.0, 0.8, 0.6, ready=1.6, strike=1.4), shut=g.idle and g.t == 2, d=d)
    (dx_, dy_), = hat([(-1.4, -9.8)])
    _kp_dish(draw, dx_, dy_, 6.4, tilt=d * (lean + tilt) * 0.8 - d * 8.0, brim=1.0)
    # the near arm: out to grapple; the salt; knuckles to the ground; the shove
    (sx, sy), = at([(4.0, -16.0)])
    if g.ready:
        el, hd, ang, fist = at([(10.6, -7.4)])[0], (px + d * 17.4, base - 2.4), 90.0, True
    elif g.strike:
        el, hd, ang, fist = at([(11.0, -14.0)])[0], (cx + d * 16.4, sy + 2.6), (0.0 if d > 0 else 180.0), False
    elif g.idle and g.t == 2:
        el, hd, ang, fist = at([(3.6, -27.0)])[0], at([(9.0, -34.4)])[0], -90.0 + d * 30.0, False
    elif g.idle:
        el, hd, ang, fist = at([(9.6, -10.0)])[0], at([(9.4, -4.0)])[0], 90.0, False
    else:
        swing = step * 1.2 if g.walking else 0.0
        el, hd, ang, fist = at([(10.4 + swing, -12.8)])[0], at([(16.4 + swing, -10.6)])[0], (0.0 if d > 0 else 180.0) + d * 24.0, False
    mass(draw, [Limb([(sx, sy), el, hd], [4.2, 3.8, 3.2], cap0=True)], KAPPA, sh=(1.0, 1.0), tone=KAPPA_DARK, hi=(0.6, 0.6), hi_tone=KAPPA_LIT,
         lw=1.2, line_col=KAPPA_INK)
    _kp_hand(draw, hd[0], hd[1], ang, 1.15 if g.strike else 1.0, fist=fist, s=d)
    if g.strike:
        burst(draw, hd[0] + d * 3.4, hd[1], 3.8, (190, 236, 255), points=6, rot=10.0, strength=0.85, rim=KAPPA_WATER_DK)
        _kp_drops(draw, [(dx_ + d * 7.0, dy_ - 1.8, 1.3), (dx_ + d * 10.6, dy_ + 0.6, 1.1), (dx_ + d * 3.6, dy_ - 4.2, 1.0)])
    if g.walking and not g.passing:
        _kp_drops(draw, [(dx_ - d * 6.6, dy_ - 1.4, 1.0)])
    if g.idle and g.t == 2:
        hx_, hy_ = hd
        _kp_salt(draw, [(hx_ + d * 1.4, hy_ - 3.0, 0.9), (hx_ - d * 2.6, hy_ - 4.6, 0.8), (hx_ - d * 6.2, hy_ - 3.8, 0.9),
                        (hx_ + d * 4.6, hy_ - 1.0, 0.7), (hx_ - d * 9.4, hy_ - 1.6, 0.7)])
    if g.ready:
        dust(draw, px + d * 14.0, base - 0.4, k=0.36, col=KAPPA_DUST)


def draw_mob_kappa(draw, ox, oy, direction, frame):
    d, back, base, cx, _ = _setup(ox, oy, direction, frame, bob=STILL)
    g = Gait(frame)
    if d:
        _kappa_side(draw, g, cx, base, d)
    else:
        _kappa_front(draw, g, cx, base, back)


# ===================================================================
# KARAKASA -- the blossom groves' mob: an old paper umbrella come alive, half open, standing on one hairy leg in a
# wooden sandal, its one great eye, a long tongue lolling out; oxblood red and oiled-paper tan
# ===================================================================

# Quick, five to a camp, hopping after whoever comes. Small, as a quick mob is, however tall an umbrella is: its red
# is the dark thing among the groves' pink and green, the tan ring of its oiled paper (a snake's-eye umbrella's)
# round its top. Redrawn (2026-12-10, `mob_kit`) **half open, a cone wide at its hem** where it was a shut spindle,
# its pleats lit and shaded by turns, the ribs' tips under a scalloped hem, **a tear in its paper with a rib across
# it**, **one great eye** under a brow drawn down to its middle (a lid of its own paper clipped to it), a grin and **a
# tongue as long as it is**. It hops on its one leg (crouched, aloft and stretched, landing with its hem flaring);
# idles looking about, then flutters half open and licks up round its eye; for "ready" snaps itself shut and leans
# back, coiled on its leg, glaring; and at the strike **pops open** to twice its width, the tongue lashed out at its
# aim. From behind, its tongue's tip curls out past its hem.
KASA = (156, 40, 46)
KASA_DARK = (106, 24, 34)
KASA_LIT = (202, 80, 74)
KASA_INK = (58, 10, 20)
KASA_PAPER = (236, 198, 128)
KASA_PAPER_DK = (196, 150, 90)
KASA_RIB = (78, 46, 30)
KASA_HOLE = (40, 14, 18)
KASA_TONGUE = (240, 104, 124)
KASA_TONGUE_DK = (198, 62, 92)
KASA_TONGUE_INK = (120, 24, 50)
KASA_MOUTH = (60, 8, 18)
KASA_LEG = (236, 186, 146)
KASA_LEG_DK = (200, 144, 110)
KASA_LEG_INK = (110, 62, 46)
KASA_HAIR = (62, 40, 34)
KASA_GETA = (164, 120, 74)
KASA_GETA_DK = (118, 82, 50)
KASA_THONG = (214, 40, 46)
KASA_EYE = (254, 250, 238)
KASA_IRIS = (214, 120, 30)
KASA_PUPIL = (24, 12, 14)
KASA_DUST = (236, 214, 196)


def _ks_cone(open_, H):
    """The canopy in its own frame (its foot, where the leg comes out, at (0, 0); v down): a cone from its tip at
    (0, -H) to a hem `W` either side, the sides bowed out a little, the hem scalloped between the ribs' tips. Returns
    the outline, the hem's rib tips and W."""
    W = _lerp(6.8, 21.0, open_)
    hem = -3.6 - open_ * 3.4
    side = []
    for i in range(7):
        t = i / 6.0
        v = -H + (hem + H) * t
        bulge = math.sin(math.pi * t) * (1.6 + open_ * 1.4) * (1.0 - t * 0.3)
        side.append((W * t ** 0.92 + bulge, v))
    n = 6
    tips = []
    scallop = []
    for i in range(n + 1):
        u = W - 2.0 * W * i / n
        tips.append((u, hem + 0.6 + (1.0 - abs(u) / W) * 0.8))
    for i in range(n):
        a, b = tips[i], tips[i + 1]
        scallop.append(a)
        scallop.append(((a[0] + b[0]) / 2.0, (a[1] + b[1]) / 2.0 - 1.4 - open_ * 0.6))
    scallop.append(tips[-1])
    out = [(0.0, -H)] + side[1:] + scallop[1:-1] + [(-u, v) for (u, v) in side[::-1][:-1]]
    return out, tips, W, hem


def _ks_eye(draw, x, y, r, lid=0.0, look=(0.0, 0.0), shut=False, glare=1.0):
    """Its one great eye: a white disc, an amber iris looking `look`, a lid of its own paper clipped to it (`lid` 0 open
    to 1 shut) and a heavy brow over it drawn down to its middle."""
    if shut:
        stroke(draw, [(x - r * 1.0, y + 0.6), (x - r * 0.4, y - r * 0.5), (x + r * 0.4, y - r * 0.5), (x + r * 1.0, y + 0.6)], 1.3, KASA_INK)
    else:
        Ell(x, y, r + 0.7, r + 0.7).draw(draw, fill=KASA_INK)
        Ell(x, y, r, r).draw(draw, fill=KASA_EYE)
        ix, iy = x + look[0] * r * 0.34, y + look[1] * r * 0.3
        Ell(ix, iy, r * 0.56, r * 0.6).draw(draw, fill=KASA_IRIS)
        Ell(ix, iy, r * 0.3, r * 0.36).draw(draw, fill=KASA_PUPIL)
        Ell(ix - r * 0.24, iy - r * 0.28, r * 0.16, r * 0.16).draw(draw, fill=(255, 255, 255))
        if lid > 0.02:
            c = -r + 2.0 * r * min(0.96, lid)
            s = max(-1.0, min(1.0, c / r))
            a0 = 180.0 - math.degrees(math.asin(s))
            a1 = 360.0 + math.degrees(math.asin(s))
            pts = arc_pts(x, y, r + 0.3, r + 0.3, a0, a1, 16)
            Poly(pts).draw(draw, fill=KASA)
            stroke(draw, [pts[0], pts[-1]], 1.0, KASA_INK)
    # the brow: one heavy bar over the eye, drawn down hard at its middle
    g_ = glare
    Poly([(x - r * 1.5, y - r * 1.25 - 0.4 * g_), (x - r * 0.2, y - r * (0.95 - 0.25 * g_)), (x, y - r * (0.72 - 0.3 * g_)),
          (x + r * 0.2, y - r * (0.95 - 0.25 * g_)), (x + r * 1.5, y - r * 1.25 - 0.4 * g_), (x + r * 1.3, y - r * 1.6 - 0.4 * g_),
          (x, y - r * (1.25 - 0.3 * g_)), (x - r * 1.3, y - r * 1.6 - 0.4 * g_)]).draw(draw, fill=KASA_INK)


def _ks_tongue(draw, pts, k=1.0, snap_at=None):
    """The tongue along `pts` from its root: fat, pink, a darker groove down its middle, rounded at its tip."""
    n = len(pts)
    widths = [(2.6 - 0.9 * i / max(1, n - 1)) * k for i in range(n)]
    mass(draw, [Limb(pts, widths, cap=True)], KASA_TONGUE, sh=(0.6, 0.8), tone=KASA_TONGUE_DK, hi=(0.5, 0.5), hi_tone=(255, 168, 182),
         lw=1.0, line_col=KASA_TONGUE_INK)
    mid = pts[1:-1] if n > 3 else pts[:-1]
    if len(mid) >= 2:
        stroke(draw, mid, 0.55, KASA_TONGUE_DK)


def _ks_leg(draw, hip, foot, d, bend_dir, far=False):
    """Its one leg from the umbrella's foot to its sandal: bare and hairy, the knee bent toward `bend_dir`, the foot in
    a wooden sandal on two teeth with a red thong."""
    L = 13.2
    hx, hy = hip
    fx, fy = foot
    dx, dy = fx - hx, fy - hy
    D = math.hypot(dx, dy) or 1.0
    if D > L:
        fx, fy = hx + dx / D * L, hy + dy / D * L
        D = L
    off = math.sqrt(max(0.0, (L / 2.0) ** 2 - (D / 2.0) ** 2))
    nx, ny = -dy / D, dx / D
    if nx * bend_dir < 0:
        nx, ny = -nx, -ny
    knee = ((hx + fx) / 2.0 + nx * off, (hy + fy) / 2.0 + ny * off)
    fy -= 1.2
    leg = Limb([hip, knee, (fx, fy - 1.4)], [2.4, 2.1, 1.7], cap=True)
    mass(draw, [leg], KASA_LEG, sh=(0.8, 0.4), tone=KASA_LEG_DK, hi=None, lw=1.0, line_col=KASA_LEG_INK)
    sd = -1 if d >= 0 else 1
    for t in (0.3, 0.62, 0.84):
        if t < 0.5:
            ax, ay = hx + (knee[0] - hx) * t * 2.0, hy + (knee[1] - hy) * t * 2.0
        else:
            ax, ay = knee[0] + (fx - knee[0]) * (t - 0.5) * 2.0, knee[1] + (fy - knee[1]) * (t - 0.5) * 2.0
        stroke(draw, [(ax + sd * 1.4, ay), (ax + sd * 2.6, ay - 1.2)], 0.6, KASA_HAIR)
    # the sandal: a block of wood on two teeth, the thong between the toes
    if d:
        sole = Poly([(fx - 3.8, fy - 1.0), (fx + 4.2, fy - 1.0), (fx + 4.2, fy + 0.2), (fx - 3.8, fy + 0.2)])
        teeth = [Poly([(fx + u - 0.7, fy + 0.2), (fx + u + 0.7, fy + 0.2), (fx + u + 0.6, fy + 1.6), (fx + u - 0.6, fy + 1.6)]) for u in (-2.0, 2.4)]
    else:
        sole = Poly([(fx - 2.6, fy - 1.0), (fx + 2.6, fy - 1.0), (fx + 2.6, fy + 0.2), (fx - 2.6, fy + 0.2)])
        teeth = [Poly([(fx - 2.4, fy + 0.2), (fx + 2.4, fy + 0.2), (fx + 2.2, fy + 1.6), (fx - 2.2, fy + 1.6)])]
    mass(draw, teeth, KASA_GETA_DK, sh=None, hi=None, lw=0.8, line_col=shade(KASA_GETA_DK, 1.6))
    mass(draw, sole, KASA_GETA, sh=(0.0, 0.5), tone=KASA_GETA_DK, hi=None, lw=0.8, line_col=shade(KASA_GETA_DK, 1.6))
    stroke(draw, [(fx - 1.2, fy - 1.0), (fx + (d * 1.4 if d else 0.0), fy - 2.6), (fx + 1.2, fy - 1.0)], 0.8, KASA_THONG)


def _karakasa(draw, g, cx, base, d, back):
    f = g.frame
    walk = g.walking
    open_ = g.k(0.45, 0.5, 0.72, ready=0.06, strike=0.92, walk=(0.45, 0.6, 0.3, 0.66)[f])
    H = g.k(33.0, 33.0, 32.0, ready=36.0, strike=27.0, walk=(33.0, 29.6, 35.6, 31.6)[f])
    hop = g.k(0.0, 0.0, 0.6, ready=-3.2, strike=2.6, walk=(0.0, -1.6, 5.4, 1.0)[f])
    if d:
        lean = g.k(0.0, 0.0, -3.0, ready=-16.0, strike=14.0, walk=(0.0, 6.0, 12.0, -5.0)[f])
    else:
        lean = g.k(0.0, 0.0, 0.0, ready=0.0, strike=0.0, walk=(0.0, 5.0, 0.0, -5.0)[f])
    sd = d if d else 1
    px = cx + (d * g.k(0.0, ready=-1.6, strike=1.4, walk=(0.0, -1.0, 0.6, 1.4)[f]) if d else 0.0)
    py = base - 13.0 - hop
    at = frame_at(px, py, sd * lean if d else lean, sd)
    # the leg: from the canopy's foot to the ground (or off it aloft); crouched, trailing, reaching
    hip = at([(0.0, -0.6)])[0]
    if d:
        fdx = g.k(0.0, ready=-1.0, strike=-3.0, walk=(0.0, 1.4, -4.6, 3.2)[f])
    else:
        fdx = g.k(0.0, walk=(0.0, 1.2, 0.0, -1.2)[f])
    foot_lift = g.k(0.0, walk=(0.0, 0.0, 4.4, 0.6)[f], strike=1.8)
    foot = (px + d * fdx if d else px + fdx, base - foot_lift)
    if not back:
        _ks_leg(draw, hip, foot, d, d if d else 1)
    # the canopy
    pts, tips, W, hem = _ks_cone(open_, H)
    cone = Poly(at(pts))
    knob = Poly(at(oval(0.0, -H - 1.4, 1.5, 1.9)))
    mass(draw, knob, KASA_PAPER, sh=None, hi=None, lw=0.9, line_col=KASA_RIB)
    # the pleats: panels lit and shaded by turns across it, the ring of oiled paper under its tip
    nlines = 5
    pleats = []
    for i in range(nlines + 1):
        t0 = -1.0 + 2.0 * i / (nlines + 1)
        t1 = -1.0 + 2.0 * (i + 1) / (nlines + 1)
        if i % 2 == 1:
            pleats.append((Poly(at([(0.0, -H + 0.6), (W * t1 * 1.02, hem + 0.4), (W * t0 * 1.02, hem + 0.4)])), shade(KASA, 0.5)))
    band_v0, band_v1 = -H * 0.86, -H * 0.72
    wb0, wb1 = W * 0.16 + 0.8, W * 0.3 + 1.2

    def band(v0, v1, w0, w1):
        return Poly(at([(-w0, v0), (w0, v0), (w1, v1), (-w1, v1)]))

    patches = pleats + [(band(band_v0, band_v1, wb0, wb1), KASA_PAPER, KASA_PAPER_DK)]
    patches.append((band(hem - 2.6, hem + 1.0, W * 0.92, W * 1.05), KASA_DARK))
    (gx, gy), = at([(-W * 0.36, -H * 0.5)])
    mass(draw, cone, KASA, sh=(2.0, 1.4), tone=KASA_DARK, hi=(1.0, 0.8), hi_tone=KASA_LIT, lw=1.3, line_col=KASA_INK,
         patches=patches, gloss=(gx, gy, 1.2, 4.0))
    # the ribs down it, and their tips under the hem
    for i in range(nlines):
        t = -1.0 + 2.0 * (i + 1) / (nlines + 1)
        stroke(draw, at([(0.0, -H + 1.6), (W * t * 0.55 + t * 0.8, (hem - H) * 0.5), (W * t * 1.0, hem + 0.2)]), 0.6, KASA_INK)
    for (u, v) in tips:
        Poly(at([(u - 0.6, v - 0.4), (u + 0.6, v - 0.4), (u, v + 1.3)])).draw(draw, fill=KASA_RIB)
    # the tear in its paper, a rib across it: on its left side head-on, its back side in profile, behind on the right
    tu = (-0.46 if not back else 0.4) * W if not d else -0.42 * W
    tv = hem - (hem + H) * 0.3
    hole = Poly(at([(tu - 2.2, tv - 1.6), (tu - 0.4, tv - 2.6), (tu + 1.8, tv - 1.2), (tu + 1.2, tv + 0.4), (tu + 2.2, tv + 1.8),
                    (tu - 0.6, tv + 1.6), (tu - 2.4, tv + 0.6)]))
    mass(draw, hole, KASA_HOLE, sh=None, hi=None, lw=0.9, line_col=KASA_PAPER_DK)
    stroke(draw, at([(tu - 2.6, tv - 2.2), (tu + 2.4, tv + 2.0)]), 0.7, KASA_RIB)
    if back:
        _ks_leg(draw, hip, foot, d, 1)
        # its tongue's tip curls out past its hem
        tw = g.k(0.0, 0.6, 1.4, ready=-2.0, strike=2.4, walk=(0.0, 1.0, -1.0, 0.4)[f])
        if not g.ready:
            pts_t = at([(W * 0.7, hem - 1.0), (W * 0.9 + 2.4, hem + 1.4 + tw * 0.3), (W * 0.9 + 3.4 + tw, hem + 4.6), (W * 0.9 + 2.0 + tw, hem + 6.2)])
            _ks_tongue(draw, pts_t, 0.9)
        if g.strike:
            snap(draw, *at([(W * 0.4, -H - 2.0)])[0], -90.0, r=2.4, col=(255, 236, 240), rim=KASA_INK)
        return
    # the face: one great eye, a grin, the tongue
    fu = d * W * 0.2 if d else 0.0
    ev = -H * 0.47 - 0.6
    (ex, ey), = at([(fu, ev)])
    look = (d * 0.8 if d else g.k(0.0, -0.9, 0.7, walk=0.0) * 1.0, g.k(0.0, 0.2, -0.8, ready=0.2, strike=0.0))
    lid = g.k(0.18, 0.12, 0.0, ready=0.5, strike=0.0, walk=0.18)
    r_eye = 4.6 + open_ * 0.5
    shut = False
    _ks_eye(draw, ex, ey, r_eye, lid=lid, look=look, shut=shut, glare=g.k(1.0, 0.9, 0.4, ready=1.4, strike=1.2))
    mv = ev + r_eye + 3.0
    gape = g.k(0.6, 0.6, 1.2, ready=0.2, strike=1.4, walk=0.6)
    mw = 4.6 + open_ * 1.4
    mouth = Poly(at([(fu - mw, mv - 0.8), (fu - mw * 0.4, mv + 0.4 + gape * 0.6), (fu + mw * 0.4, mv + 0.6 + gape * 1.2),
                     (fu + mw, mv - 1.0), (fu + mw * 0.3, mv + 0.2), (fu - mw * 0.4, mv - 0.2)]))
    mass(draw, mouth, KASA_MOUTH, sh=None, hi=None, lw=0.8, line_col=KASA_INK)
    (fx_, fy_), = at([(fu - mw * 0.5, mv - 0.1)])
    fang(draw, fx_, fy_, 0.2, 1.4, 0.65, (252, 246, 230))
    # the tongue from its mouth's corner: lolling, licking up round the eye, drawn in, lashed out
    ru = fu + (d * mw * 0.6 if d else mw * 0.5)
    sdd = d if d else 1
    if g.strike:
        if d:
            tpts = at([(ru, mv), (ru + 5.4, mv - 0.6), (ru + 10.6, mv + 0.4), (17.8, mv + 1.4)])
            tip = tpts[-1]
        else:
            tpts = [at([(ru, mv)])[0], (ex + 3.4, ey + 12.0), (ex + 2.4, base - 6.0), (ex + 4.6, base - 2.0)]
            tip = tpts[-1]
        _ks_tongue(draw, tpts, 1.2 if not d else 1.0)
        snap(draw, tip[0] + (d * 1.6 if d else 0.0), tip[1] + (0.0 if d else 1.2), 0.0 if d > 0 else (180.0 if d < 0 else 90.0), r=2.6,
             col=(255, 236, 240), rim=KASA_INK)
    elif g.ready:
        _ks_tongue(draw, at([(ru, mv), (ru + sdd * 1.4, mv + 0.6), (ru + sdd * 1.8, mv + 1.4)]), 0.9)
    elif g.idle and g.t == 2:
        _ks_tongue(draw, at([(ru, mv), (ru + sdd * 3.4, mv - 1.6), (ru + sdd * 5.6, mv - 6.4), (ru + sdd * 5.0, mv - 11.4)]), 1.0)
    else:
        sw = g.k(0.0, 0.8, walk=(0.0, -1.4, 1.6, -0.6)[f])
        tpts = at([(ru, mv), (ru + sdd * 2.6, mv + 3.4), (ru + sdd * (2.2 + sw * 0.5), mv + 7.0), (ru + sdd * (3.8 + sw), mv + 10.4)])
        _ks_tongue(draw, tpts, 1.0)
    if g.walking and f == 3:
        dust(draw, foot[0], base - 0.4, k=0.3, col=KASA_DUST)
    if g.ready:
        dust(draw, foot[0], base - 0.4, k=0.28, col=KASA_DUST)


def draw_mob_karakasa(draw, ox, oy, direction, frame):
    d, back, base, cx, _ = _setup(ox, oy, direction, frame, bob=STILL)
    _karakasa(draw, Gait(frame), cx, base, d, back)


# ===================================================================
# TANUKI -- the bamboo forest's mob: low and round, brown, a dark mask drooping round its eyes, dark legs, a big
# cream belly, a ringed bushy tail, the leaf it changes its shape with on its head
# ===================================================================

# Quick, five to a camp: there is never one. Drawn bigger than a tanuki is, as the Crow and the Dart Frog are: a
# tanuki's size is a brown spot from a screen away. Brown on the bamboo's grass, its mask and legs near black, its
# belly cream, the leaf on its head the green of the bamboo. A chibi of the folk tale's rascal (2026-12-10,
# `mob_kit`): **a round head a size up with ruffs of fur out from its cheeks**, the dark mask drooping down round
# amber eyes under a cream brow drawn down in a scowl, a short cream muzzle with a black nose and a grin, small
# round dark ears, **a belly as round as a drum**, a tail as big as its body ringed dark, and **a white sake flask on
# a red cord round its neck** (the shop statues' tanuki always has one). It trots low, the tail streaming; idles
# sniffing, then **sits up and drums its belly**, eyes shut, grinning; for "ready" crouches, hackles and tail
# bristling, snarling under its scowl; and bites, thrown forward off its hind legs, jaws wide. Not the Badger
# (grey, a white stripe) nor the Giant Rat.
TANUKI = (166, 114, 66)
TANUKI_DARK = (118, 76, 44)
TANUKI_LIT = (208, 160, 104)
TANUKI_INK = (62, 36, 22)
TANUKI_MASK = (52, 40, 36)
TANUKI_MASK_LT = (92, 76, 68)
TANUKI_BELLY = (244, 228, 186)
TANUKI_BELLY_DK = (214, 188, 140)
TANUKI_LEAF = (110, 176, 64)
TANUKI_LEAF_DK = (70, 128, 44)
TANUKI_LEAF_INK = (34, 70, 26)
TANUKI_EYE = (255, 196, 64)
TANUKI_NOSE = (30, 22, 22)
TANUKI_MOUTH = (110, 30, 34)
TANUKI_TONGUE = (232, 110, 120)
SAKE = (248, 244, 232)
SAKE_DK = (204, 200, 200)
SAKE_BAND = (52, 84, 168)
SAKE_CORD = (210, 46, 46)
TANUKI_DUST = (230, 214, 170)

# the trot by tables (stand, stride, passing, stride): each leg's foot (u along the body, lift) and the body's
# own bob and pitch
_TN_FORE_NEAR = ((0.0, 0.0), (4.6, 0.0), (0.6, 2.4), (-3.6, 0.0))
_TN_FORE_FAR = ((0.0, 0.0), (-3.0, 0.0), (1.0, 0.0), (4.2, 1.6))
_TN_HIND_NEAR = ((0.0, 0.0), (-4.4, 0.0), (0.2, 0.0), (3.6, 1.8))
_TN_HIND_FAR = ((0.0, 0.0), (3.2, 0.0), (-0.6, 2.2), (-4.0, 0.0))


def _tn_leaf(draw, x, y, ang, k=1.0):
    """The leaf it changes its shape with: a broad green leaf on its crown, a vein down it and a stem."""
    pts = xform([(0.0, 0.0), (2.4, -2.4), (6.4, -2.8), (9.6, -1.0), (11.0, 0.0), (9.6, 1.0), (6.4, 2.8), (2.4, 2.4)], x, y, ang, k)
    half = xform([(0.0, 0.0), (11.0, 0.0), (9.6, 1.0), (6.4, 2.8), (2.4, 2.4)], x, y, ang, k)
    mass(draw, Poly(pts), TANUKI_LEAF, sh=None, hi=None, lw=1.0, line_col=TANUKI_LEAF_INK, patches=[(Poly(half), TANUKI_LEAF_DK)])
    stroke(draw, xform([(-1.6, 0.4), (0.6, 0.0), (9.0, 0.0)], x, y, ang, k), 0.6, TANUKI_LEAF_INK)


def _tn_tail(draw, pts, k=1.0, bristle=0.0, far=False):
    """The tail along `pts` from its root: as thick as a leg is long, bushy (a lock or two off its edge), ringed dark
    twice and dark at its tip."""
    n = len(pts)
    w = [(2.8 + 2.2 * math.sin(math.pi * min(1.0, (i + 0.6) / n))) * k * (1.0 + bristle * 0.15) for i in range(n)]
    w[-1] *= 0.8
    col = shade(TANUKI, 0.4) if far else TANUKI
    body = Limb(pts, w, cap=True)
    # the locks off its upper edge
    locks = []
    for i in range(1, n - 1):
        (x0, y0), (x1, y1) = pts[i - 1], pts[i + 1]
        tx, ty = x1 - x0, y1 - y0
        ln = math.hypot(tx, ty) or 1.0
        nx, ny = -ty / ln, tx / ln
        if ny > 0:
            nx, ny = -nx, -ny
        x, y = pts[i]
        locks.append(Poly(lock(x + nx * w[i] * 0.7, y + ny * w[i] * 0.7, nx * (1.8 + bristle * 1.6) - tx / ln * 1.4,
                               ny * (1.8 + bristle * 1.6) - ty / ln * 1.4, 1.6 * k, 0.3)))
    # rings: bands across it, the tip dark
    rings = []
    for t in (0.45, 0.72):
        i = t * (n - 1)
        j = min(n - 2, int(i))
        f = i - j
        x = pts[j][0] + (pts[j + 1][0] - pts[j][0]) * f
        y = pts[j][1] + (pts[j + 1][1] - pts[j][1]) * f
        r = (w[j] + (w[j + 1] - w[j]) * f) * 1.25
        ang = math.degrees(math.atan2(pts[j + 1][1] - pts[j][1], pts[j + 1][0] - pts[j][0]))
        rings.append((Poly(oval(x, y, r * 0.26, r, ang)), TANUKI_MASK))
    (xa, ya), (xb, yb) = pts[-2], pts[-1]
    rings.append((Poly(oval(xb, yb, w[-1] * 0.95, w[-1] * 0.95)), TANUKI_MASK))
    mass(draw, [body] + locks, col, sh=(1.2, 1.2), tone=TANUKI_DARK, hi=None if far else (0.8, 0.8), hi_tone=TANUKI_LIT, lw=1.2,
         line_col=TANUKI_INK, patches=rings)


def _tn_flask(draw, x, y, k=1.0, swing=0.0):
    """The sake flask hung from its neck on a red cord: a round white bottle, a narrow neck, a blue band."""
    bx, by = x + swing, y
    stroke(draw, [(x - 2.6 * k, y - 4.6 * k), (bx, by - 3.2 * k), (x + 2.6 * k, y - 4.6 * k)], 0.7, SAKE_CORD)
    shapes = [Poly(oval(bx, by + 1.0 * k, 2.4 * k, 2.6 * k)), Poly([(bx - 0.9 * k, by - 3.0 * k), (bx + 0.9 * k, by - 3.0 * k),
                                                                  (bx + 1.2 * k, by - 0.6 * k), (bx - 1.2 * k, by - 0.6 * k)])]
    mass(draw, shapes, SAKE, sh=(0.6, 0.6), tone=SAKE_DK, hi=None, lw=0.8, line_col=(96, 92, 110),
         patches=[(Poly([(bx - 2.6 * k, by + 0.4 * k), (bx + 2.6 * k, by + 0.4 * k), (bx + 2.6 * k, by + 1.4 * k), (bx - 2.6 * k, by + 1.4 * k)]), SAKE_BAND)])


def _tn_head_side(draw, g, hat, d, gape=0.0, glare=1.0, shut=False, grin=0.0, ears=0.0):
    """The head in profile in its own frame (`hat`: u forward, v down, from its middle): round, ruffs of fur out
    from its cheek, a small round ear, the dark mask drooping round an amber eye under a cream brow, a short cream
    muzzle with a black nose, a jaw on a hinge."""
    def P(pts):
        return Poly(hat(pts))

    # the far ear, the lower jaw (open), then the head
    mass(draw, P(oval(-4.6, -6.4 - ears * 0.6, 2.6, 2.8)), TANUKI_MASK, sh=None, hi=None, lw=1.0, line_col=TANUKI_INK)
    if gape > 0.15:
        inside = _turn([(3.0, 3.0), (10.0, 3.4), (9.4, 5.0), (3.4, 5.2)], 3.4, 3.2, gape * 18.0)
        mass(draw, P(inside), TANUKI_MOUTH, sh=None, hi=None, lw=0.8, line_col=TANUKI_INK,
             patches=[(P(_turn(oval(6.4, 4.6, 2.4, 0.9), 3.4, 3.2, gape * 12.0)), TANUKI_TONGUE)])
        jaw = _turn([(3.0, 3.4), (9.6, 3.8), (10.0, 5.4), (7.0, 6.6), (2.4, 6.0)], 3.4, 3.2, gape * 30.0)
        mass(draw, P(jaw), TANUKI_BELLY, sh=(0.0, 0.6), tone=TANUKI_BELLY_DK, hi=None, lw=1.0, line_col=TANUKI_INK)
        for (u, v) in ((8.4, 3.8), (6.0, 4.0)):
            (fx, fy), = hat(_turn([(u, v)], 3.4, 3.2, gape * 30.0))
            fang(draw, fx, fy, 0.0, -1.3, 0.55)
    head = [P(oval(0.0, 0.0, 7.8, 7.2))]
    ruff = [P(lock(-2.0, 4.8, -2.8, 3.2, 1.8, 0.3)), P(lock(-4.6, 3.2, -3.4, 2.0, 1.8, 0.3)), P(lock(0.6, 5.8, -1.2, 3.0, 1.7, 0.3))]
    muzzle = P(spline([(3.0, -1.6), (7.6, -0.8), (10.4, 0.6), (10.6, 2.6), (8.4, 3.8), (3.6, 4.2)], n=4))
    (gx, gy), = hat([(-2.8, -4.4)])
    mass(draw, head + ruff + [muzzle], TANUKI, sh=(1.4, 1.4), tone=TANUKI_DARK, hi=(0.9, 0.9), hi_tone=TANUKI_LIT, lw=1.3,
         line_col=TANUKI_INK, gloss=(gx, gy, 2.2, 0.9),
         patches=[(P(spline([(3.0, 0.6), (7.6, 0.2), (10.6, 1.2), (10.6, 2.6), (8.4, 3.8), (3.6, 4.2), (0.6, 5.0)], n=4)), TANUKI_BELLY,
                   TANUKI_BELLY_DK),
                  (P([(-0.6, -2.4), (2.8, -3.0), (6.4, -1.6), (7.0, 0.8), (5.2, 2.6), (2.6, 4.8), (0.4, 3.6), (-0.6, 0.6)]), TANUKI_MASK, TANUKI_MASK)])
    # the cream brow over the mask, drawn down toward the muzzle: the scowl
    (b0x, b0y), = hat([(0.4, -4.0 - glare * 0.2)])
    (b1x, b1y), = hat([(6.4, -2.2 + glare * 0.6)])
    mass(draw, Poly(lock(b0x, b0y, b1x - b0x, b1y - b0y, 1.25, 0.2)), TANUKI_BELLY, sh=None, hi=None, lw=0.8, line_col=TANUKI_INK)
    # the eye in the mask
    (ex, ey), = hat([(3.6, -0.4)])
    if shut:
        stroke(draw, [(ex - 1.6, ey + 0.4), (ex, ey - 0.9), (ex + 1.6, ey + 0.4)], 0.9, TANUKI_BELLY)
    else:
        bead(draw, ex, ey, 1.6, col=(26, 18, 14), ring=TANUKI_EYE)
    (nx_, ny_), = hat([(10.4, 0.8)])
    Ell(nx_, ny_, 1.5, 1.2).draw(draw, fill=TANUKI_NOSE)
    Ell(nx_ - d * 0.5, ny_ - 0.5, 0.5, 0.35).draw(draw, fill=(120, 110, 110))
    if gape <= 0.15:
        stroke(draw, hat([(10.0, 2.6), (8.0, 3.4 + grin * 0.2), (5.4, 3.0 - grin * 0.6)]), 0.8, TANUKI_INK)
        if grin > 0.4:
            (fx, fy), = hat([(7.4, 3.3)])
            fang(draw, fx, fy, 0.0, 1.2, 0.55)
    # the near ear
    mass(draw, P(oval(-2.4, -6.8 - ears, 2.8, 3.0)), TANUKI_MASK, sh=None, hi=None, lw=1.0, line_col=TANUKI_INK,
         patches=[(P(oval(-2.0, -6.4 - ears, 1.4, 1.6)), TANUKI_MASK_LT)])


def _tn_face_front(draw, g, hx, hy, k, back=False, gape=0.0, glare=1.0, shut=False, grin=0.0, ears=0.0):
    """The head coming at the camera (or going away): round, ruffs of fur out from both cheeks, round dark ears, the
    mask drooping round each eye, the cream brows drawn down to the middle, the muzzle and its black nose."""
    def H(u, v):
        return (hx + u * k, hy + v * k)

    def P(pts):
        return Poly([H(u, v) for (u, v) in pts])

    for s in (-1, 1):
        mass(draw, P(oval(s * 6.6, -7.6 - ears, 2.8, 3.0)), TANUKI_MASK, sh=None, hi=None, lw=1.0, line_col=TANUKI_INK,
             patches=[] if back else [(P(oval(s * 6.4, -7.2 - ears, 1.4, 1.6)), TANUKI_MASK_LT)])
    head = [P(oval(0.0, 0.0, 9.0, 8.0))]
    ruff = []
    for s in (-1, 1):
        ruff += [P(lock(s * 7.4, 1.0, s * 4.6, 1.4, 2.0, 0.3)), P(lock(s * 6.4, 4.2, s * 4.0, 2.6, 1.9, 0.3)),
                 P(lock(s * 4.4, 6.4, s * 2.2, 2.6, 1.7, 0.3))]
    patches = []
    if not back:
        patches.append((P(spline([(-3.6, 2.0), (-2.6, 0.8), (2.6, 0.8), (3.6, 2.0), (3.4, 5.4), (0.0, 6.8), (-3.4, 5.4)], n=4)), TANUKI_BELLY,
                        TANUKI_BELLY_DK))
        for s in (-1, 1):
            patches.append((P([(s * 1.0, -2.2), (s * 4.2, -3.0), (s * 7.0, -1.6), (s * 7.4, 1.4), (s * 6.0, 4.4), (s * 3.6, 3.4), (s * 1.4, 1.0)]),
                            TANUKI_MASK, TANUKI_MASK))
    mass(draw, head + ruff, TANUKI, sh=(1.6, 1.6), tone=TANUKI_DARK, hi=(1.0, 1.0), hi_tone=TANUKI_LIT, lw=1.3, line_col=TANUKI_INK,
         gloss=H(-3.4, -4.8) + (2.4 * k, 0.9 * k), patches=patches)
    if back:
        return
    for s in (-1, 1):
        ex, ey = H(s * 4.0, -0.4)
        if shut:
            stroke(draw, [(ex - 1.7 * k, ey + 0.4), (ex, ey - 0.9 * k), (ex + 1.7 * k, ey + 0.4)], 0.9, TANUKI_BELLY)
        else:
            bead(draw, ex, ey, 1.7 * k, col=(26, 18, 14), ring=TANUKI_EYE)
        (b0x, b0y), (b1x, b1y) = H(s * 7.2, -3.6 - glare * 0.3), H(s * 1.4, -2.4 + glare * 0.8)
        mass(draw, Poly(lock(b0x, b0y, b1x - b0x, b1y - b0y, 1.25 * k, 0.2)), TANUKI_BELLY, sh=None, hi=None, lw=0.8, line_col=TANUKI_INK)
    if gape > 0.15:
        mass(draw, P(oval(0.0, 5.2 + gape * 0.8, 3.0, 1.2 + gape * 1.4)), TANUKI_MOUTH, sh=None, hi=None, lw=0.8, line_col=TANUKI_INK,
             patches=[(P(oval(0.0, 6.0 + gape * 1.4, 1.8, 0.8 + gape * 0.4)), TANUKI_TONGUE)])
        for s in (-1, 1):
            fx, fy = H(s * 1.8, 4.4 + gape * 0.2)
            fang(draw, fx, fy, 0.0, 1.4 * k, 0.55)
    else:
        stroke(draw, [H(-2.8, 4.6 - grin * 0.6), H(-1.2, 5.2 + grin * 0.2), H(0.0, 4.6), H(1.2, 5.2 + grin * 0.2), H(2.8, 4.6 - grin * 0.6)], 0.8,
               TANUKI_INK)
    Ell(*H(0.0, 2.6), 1.7 * k, 1.3 * k).draw(draw, fill=TANUKI_NOSE)
    Ell(*H(-0.5, 2.1), 0.6 * k, 0.35 * k).draw(draw, fill=(120, 110, 110))


def _tanuki_side(draw, g, cx, base, d):
    """In profile, low and long: the round body on short dark legs, the big head out before it, the tail streaming
    behind; sitting up to drum its belly."""
    f = g.frame
    step = g.step
    sit = g.k(0.0, 0.25, 1.0, ready=0.0, strike=0.0)
    lean = g.k(0.0, -8.0, -42.0, ready=8.0, strike=-6.0, walk=(0.0, -2.0, 1.0, 3.0)[f])
    sink = g.k(0.0, 0.4, 0.0, ready=2.6, strike=-1.6, walk=(0.0, 0.4, -1.6, 0.6)[f])
    px = cx - d * g.k(8.6, 8.8, 8.4, ready=9.8, strike=8.4)
    py = base - 9.6 + sink
    at = frame_at(px, py, d * lean, d)
    bristle = g.k(0.0, 0.2, 0.0, ready=1.0, strike=0.6)
    # the tail behind: streaming out level running, up and bristling for ready, curled round to the ground sitting
    if sit > 0.5:
        tail = [at([(-1.0, -1.0)])[0], (px - d * 4.4, base - 4.0), (px - d * 9.0, base - 3.0), (px - d * 12.8, base - 5.0)]
    else:
        wag = g.k(0.0, 2.0, walk=(0.0, -1.4, 1.6, -0.6)[f], ready=-5.0, strike=2.0)
        tail = at([(-1.2, -2.4), (-5.6, -5.0 + wag * 0.3), (-9.6, -8.6 + wag * 0.6), (-12.0, -13.2 + wag)])
    # the far legs
    shoulder_u = 13.4

    def leg(u_hip, table, near, fore):
        fu, lift = table[f] if g.walking else (0.0, 0.0)
        if g.ready:
            fu, lift = (2.4, 0.0) if fore else (-1.6, 0.0)
        if g.strike:
            fu, lift = (7.0, 3.6) if fore else (-6.0, 0.0)
        col = TANUKI_MASK if near else shade(TANUKI_MASK, -0.4)
        (hx_, hy_), = at([(u_hip, -1.0)])
        if fore and sit > 0.5:
            return
        footx = hx_ + d * fu
        footy = base - 1.4 - lift
        if not fore and sit > 0.5:
            footx = px + d * (3.6 if near else 1.6)
        kx, ky = (hx_ + footx) / 2.0 + d * (0.8 if fore else -1.0), (hy_ + footy) / 2.0
        mass(draw, [Limb([(hx_, hy_), (kx, ky), (footx, footy)], [2.6, 2.2, 1.9], cap0=True)], col, sh=None, hi=None, lw=1.0,
             line_col=TANUKI_INK)
        mass(draw, Poly(oval(footx + d * 1.0, footy + 0.4, 2.4, 1.3)), col, sh=None, hi=None, lw=1.0, line_col=TANUKI_INK)

    leg(shoulder_u - 1.0, _TN_FORE_FAR, False, True)
    leg(1.4, _TN_HIND_FAR, False, False)
    _tn_tail(draw, tail, 1.0, bristle, far=False)
    # the body: round, a cream belly like a drum, hackles along the back for "ready"
    body = [Poly(at(oval(6.4, -3.6, 10.6, 7.6 + g.breath * 0.4)))]
    for i in range(4):
        body.append(Poly(at(lock(1.0 + i * 3.4, -9.8 + abs(i - 1.5) * 0.4, -1.6, -1.6 - bristle * 1.6, 1.6, 0.3))))
    belly = Poly(at(oval(9.8 + sit * 1.4, 0.0 - sit * 2.6, 7.0 + sit * 0.8, 5.2 + sit * 1.8)))
    (gx, gy), = at([(2.0, -9.0)])
    mass(draw, body, TANUKI, sh=(2.0, 2.0), tone=TANUKI_DARK, hi=(1.0, 1.0), hi_tone=TANUKI_LIT, lw=1.3, line_col=TANUKI_INK,
         gloss=(gx, gy, 3.0, 1.1), patches=[(belly, TANUKI_BELLY, TANUKI_BELLY_DK)])
    leg(shoulder_u, _TN_FORE_NEAR, True, True)
    leg(2.6, _TN_HIND_NEAR, True, False)
    # the head on its short neck
    tilt = g.k(0.0, 10.0, 38.0, ready=12.0, strike=-8.0, walk=(0.0, 2.0, -3.0, 1.0)[f])
    (nx0, ny0), = at([(16.0, -6.0)])
    hx = nx0 + d * g.k(1.0, ready=0.4, strike=2.6)
    hy = ny0 - 3.6 + g.k(0.0, 0.6, 0.0, ready=1.6, strike=0.0)
    hat = frame_at(hx, hy, d * (lean + tilt), d, 1.08)
    _tn_flask(draw, *at([(16.0 + sit * 0.4, 1.4 - sit * 0.6)])[0], 1.0, swing=d * g.k(0.0, walk=(0.0, -1.0, 0.6, 1.2)[f], strike=-1.6))
    _tn_head_side(draw, g, hat, d, gape=g.k(0.0, 0.0, 0.5, ready=0.4, strike=1.0), glare=g.k(1.0, 0.6, 0.2, ready=1.6, strike=1.4),
                  shut=g.idle and g.t == 2, grin=g.k(0.5, 0.8, 1.0, ready=0.0, walk=0.5), ears=g.k(0.0, 0.6, 0.4, ready=-1.2, strike=-0.6))
    (lx, ly), = hat([(-1.4, -7.4)])
    _tn_leaf(draw, lx, ly, (180.0 if d < 0 else 0.0) + d * (-40.0 + lean * 0.5 + tilt * 0.6) + d * g.k(0.0, 0.0, -14.0, ready=-24.0, strike=10.0),
             0.95)
    # sitting up: both fore paws on its belly, drumming
    if sit > 0.5:
        for (u, v, near) in ((11.6, -1.4, False), (10.4, 1.2, True)):
            (sx, sy), = at([(shoulder_u + 1.0, -2.0)])
            (px_, py_), = at([(u, v)])
            col = TANUKI_MASK if near else shade(TANUKI_MASK, -0.4)
            mass(draw, [Limb([(sx, sy), (px_ + d * 2.4, py_ - 1.6), (px_, py_)], [2.4, 2.1, 1.9], cap0=True)], col, sh=None, hi=None, lw=1.0,
                 line_col=TANUKI_INK)
            mass(draw, Poly(oval(px_, py_, 1.8, 1.6)), col, sh=None, hi=None, lw=1.0, line_col=TANUKI_INK)
        (bx_, by_), = at([(14.6, 0.4)])
        for i, r in enumerate((3.6, 5.2)):
            stroke(draw, arc_pts(bx_ - d * 1.0, by_, r, r * 1.2, -40 if d > 0 else 140, 40 if d > 0 else 220, 8), 0.8, TANUKI_INK)
    if g.strike:
        (sx_, sy_), = hat([(11.6, 3.8)])
        snap(draw, sx_, sy_, 0.0 if d > 0 else 180.0, r=2.6, col=(255, 248, 230), rim=TANUKI_INK)
    if g.ready:
        dust(draw, px + d * 18.0, base - 0.4, k=0.3, col=TANUKI_DUST)


def _tanuki_front(draw, g, cx, base, back):
    """Coming at the camera (or going away): the round head over the round belly, dark fore legs either side of it,
    the ringed tail out to one side; sitting up, it drums its belly."""
    f = g.frame
    step = g.step
    sit = g.k(0.0, 0.25, 1.0, ready=0.0, strike=0.0)
    sway = g.k(0.0, walk=step * 1.6)
    sink = g.k(0.0, 0.4, -1.4, ready=2.8, strike=-0.6, walk=(0.0, 0.6, -1.8, 0.6)[f])
    bx = cx + sway
    by = base - 11.0 + sink - sit * 1.0
    bristle = g.k(0.0, 0.2, 0.0, ready=1.0, strike=0.6)
    side = 1 if not back else -1          # the tail goes out on the camera's right head-on, its left from behind
    wag = g.k(0.0, 1.6, walk=(0.0, -1.2, 1.4, -0.6)[f], ready=-2.0, strike=2.0)
    tail = [(bx + side * 6.0, by + 2.0), (bx + side * 11.0, by - 0.6 + wag * 0.2), (bx + side * 15.0, by - 5.6 + wag * 0.5),
            (bx + side * 16.0 + wag * 0.4, by - 11.6 + wag)]
    if not back:
        _tn_tail(draw, tail, 1.0, bristle, far=True)
    # the hind feet behind, the body, the fore legs before it (from behind: the fore legs hidden, the hind ones
    # before it)
    def fore_legs():
        for s in (-1, 1):
            if sit > 0.5:
                pts = [(bx + s * 8.0, by - 5.0), (bx + s * 9.4, by - 0.4), (bx + s * 4.4, by + 1.0)]
                foot = (bx + s * 4.0, by + 1.0)
                fr = (1.9, 1.7)
            else:
                lift = 2.0 if (g.walking and step * s > 0) else 0.0
                reach = g.k(0.0, ready=1.6, strike=-3.6)
                pts = [(bx + s * 7.0, by - 4.0), (bx + s * (8.0 - reach * 0.3), by + 3.6),
                       (cx + s * (6.6 - reach * 0.5), base - 1.4 - lift - (3.0 if g.strike else 0.0))]
                foot = pts[-1]
                fr = (2.4, 1.4)
            mass(draw, [Limb(pts, [2.8, 2.5, 2.1], cap0=True)], TANUKI_MASK, sh=None, hi=None, lw=1.0, line_col=TANUKI_INK)
            mass(draw, Poly(oval(foot[0], foot[1] + 0.4, fr[0], fr[1])), TANUKI_MASK, sh=None, hi=None, lw=1.0, line_col=TANUKI_INK)

    def hind_feet():
        for s in (-1, 1):
            lift = 1.8 if (g.walking and step * s < 0) else 0.0
            if back:
                mass(draw, [Limb([(bx + s * 6.4, by + 4.0), (cx + s * 7.4, base - 2.0 - lift)], [2.8, 2.4], cap0=True)], TANUKI_MASK, sh=None,
                     hi=None, lw=1.0, line_col=TANUKI_INK)
            mass(draw, Poly(oval(cx + s * (7.8 if back else 9.0), base - 1.6 - lift, 2.6, 1.6)), TANUKI_MASK, sh=None, hi=None, lw=1.0,
                 line_col=TANUKI_INK)

    if back:
        fore_legs()
    else:
        hind_feet()
    body = [Poly(oval(bx, by, 10.6, 9.0 + g.breath * 0.4 + sit * 1.0))]
    for s in (-1, 1):
        body.append(Poly(lock(bx + s * 8.4, by - 3.0, s * (2.0 + bristle * 1.4), -1.4 - bristle * 1.0, 1.8, 0.3)))
    patches = [] if back else [(Poly(oval(bx, by + 1.6 - sit * 0.6, 7.2 + sit * 0.8, 6.6 + sit * 1.0)), TANUKI_BELLY, TANUKI_BELLY_DK)]
    mass(draw, body, TANUKI, sh=(2.0, 2.0), tone=TANUKI_DARK, hi=(1.0, 1.0), hi_tone=TANUKI_LIT, lw=1.3, line_col=TANUKI_INK,
         gloss=(bx - 4.6, by - 5.0, 3.0, 1.1), patches=patches)
    if back:
        tail = [(bx + side * 5.0, by + 3.0), (bx + side * 10.4, by + 0.6 + wag * 0.2), (bx + side * 14.2, by - 5.0 + wag * 0.5),
                (bx + side * 14.6 + wag * 0.4, by - 12.6 + wag)]
        _tn_tail(draw, tail, 1.1, bristle)
        stroke(draw, arc_pts(bx, by - 7.4, 6.4, 2.0, 20, 160, 10), 0.9, SAKE_CORD)
    # the fore legs: down either side of the belly, a paw on the ground; or both paws on the belly, drumming
    if back:
        hind_feet()
    else:
        fore_legs()
    if not back:
        _tn_flask(draw, bx - 3.6, by - 4.0, 1.0, swing=g.k(0.0, walk=step * -0.8, strike=1.2))
    k = g.k(1.0, strike=1.08)
    hy = by - 13.2 + g.k(0.0, 0.6, -0.6, ready=2.2, strike=1.4)
    hx = bx + g.k(0.0, 0.0, 0.0, walk=sway * 0.2)
    if back:
        # going away it looks back over its shoulder: its muzzle, its nose and a mask's edge past its head's right
        hat = frame_at(hx + 5.4, hy + 0.6, g.k(-6.0, 0.0, 8.0, ready=10.0, strike=-10.0), 1, 0.96)
        _tn_head_side(draw, g, hat, 1, gape=g.k(0.0, 0.0, 0.5, ready=0.4, strike=1.0), glare=g.k(1.0, 0.6, 0.2, ready=1.6, strike=1.4),
                      shut=g.idle and g.t == 2, grin=g.k(0.5, 0.8, 1.0, ready=0.0, walk=0.5))
    _tn_face_front(draw, g, hx, hy, k, back=back, gape=g.k(0.0, 0.0, 0.5, ready=0.4, strike=1.0), glare=g.k(1.0, 0.6, 0.2, ready=1.6, strike=1.4),
                   shut=g.idle and g.t == 2, grin=g.k(0.5, 0.8, 1.0, ready=0.0, walk=0.5), ears=g.k(0.0, 0.6, 0.4, ready=-1.2, strike=-0.6))
    _tn_leaf(draw, hx - 3.0 * k, hy - 7.4 * k, -30.0 + g.k(0.0, 0.0, -10.0, ready=-20.0, strike=12.0), k)
    if sit > 0.5 and not back:
        for s in (-1, 1):
            for r in (3.2, 4.8):
                stroke(draw, arc_pts(bx + s * 8.4, by + 1.0, r * 0.7, r, (-50 if s > 0 else 130), (50 if s > 0 else 230), 8), 0.8, TANUKI_INK)
    if g.strike:
        if back:
            snap(draw, bx + 12.0, hy - 6.0, -60.0, r=2.4, col=(255, 248, 230), rim=TANUKI_INK)
        else:
            snap(draw, hx, hy + 9.6 * k, 90.0, r=2.8, col=(255, 248, 230), rim=TANUKI_INK)
    if g.ready:
        dust(draw, cx - 8.0, base - 0.4, k=0.3, col=TANUKI_DUST)


def draw_mob_tanuki(draw, ox, oy, direction, frame):
    d, back, base, cx, _ = _setup(ox, oy, direction, frame, bob=STILL)
    g = Gait(frame)
    if d:
        _tanuki_side(draw, g, cx, base, d)
    else:
        _tanuki_front(draw, g, cx, base, back)


# ===================================================================
# KITSUNE -- the shrine steps' mob: a white fox of the shrines sitting up, red marks at its eyes and brow, a red bib
# round its neck, three great tails each tipped in blue fire
# ===================================================================

# Quick, four to a camp, and it throws foxfire from a few cells off (its blow is the fen's ghost light, drawn in its
# tails' blue: GLProjectileRenderers). White on the steps' pale stone and moss, so inked heavily in a cool grey; its
# marks and the insides of its ears red, its fire blue with a white heart. Redrawn (2026-12-10, `mob_kit`) after the
# stone foxes at an Inari shrine's gate: **a head a size up**, ruffs of white fur out from its cheeks, tall ears,
# narrow gold eyes under red marks swept up from them and a red flame on its brow (a scowl drawn in the marks), a
# sly grin, **the red bib the shrine's foxes wear**, and **three plumes of tails fanned out behind it, fat in the
# middle, each tip a tongue of blue fire**. It sits up standing, and trots low and long, the tails streaming;
# idles with its tails swaying, then fans them wide with its fires flaring and a wisp of foxfire rising beside it;
# for "ready" sweeps all three up over its back, their fires swelling; and at the strike whips them forward, the
# foxfire flung from their tips in a blue flash. Not the Wolf or Fenrir (big, dark), nor the Jackal.
FOX = (250, 248, 244)
FOX_SHADE = (196, 204, 226)
FOX_LT = (255, 255, 255)
FOX_INK = (84, 90, 128)
FOX_FAR = (226, 228, 238)
FOX_RED = (222, 44, 56)
FOX_RED_DK = (164, 26, 40)
FOX_EAR_IN = (240, 120, 132)
FOX_EYE = (255, 196, 56)
FOX_PUPIL = (40, 24, 20)
FOX_NOSE = (46, 38, 50)
FOX_MOUTH = (130, 34, 50)
FOX_TONGUE = (238, 118, 136)
FOX_GOLD = (246, 196, 72)
FOX_TIP = (206, 226, 255)
FOX_FIRE = ((64, 132, 255), (130, 200, 255), (236, 248, 255))
FOX_FIRE_RIM = (36, 76, 190)


def _fx_tail(draw, root, tip, bend, k=1.0, fire=1.0, far=False, sway=0.0):
    """A great tail from its root out to its tip, bowed as a brush is (`bend` which way and how far), thick in its
    middle and drawn to its tip, the end of it washed pale blue, and a tongue of blue fire standing on the tip
    (`fire` its size)."""
    (x0, y0), (x1, y1) = root, tip
    dx, dy = x1 - x0, y1 - y0
    n = math.hypot(dx, dy) or 1.0
    px, py = -dy / n, dx / n
    pts = []
    for t in (0.0, 0.25, 0.5, 0.75, 1.0):
        bulge = math.sin(math.pi * t) * 3.6 * bend
        pts.append((x0 + dx * t + px * bulge, y0 + dy * t + py * bulge))
    widths = [1.9 * k, 4.6 * k, 5.8 * k, 4.9 * k, 2.4 * k]
    col = FOX_FAR if far else FOX
    tipwash = Limb(pts[3:], [3.6 * k, 2.6 * k], cap=True)
    streak = Limb(pts[1:4], [1.0 * k, 1.5 * k, 0.9 * k])
    mass(draw, [Limb(pts, widths, cap=True)], col, sh=(1.2, 1.2), tone=FOX_SHADE, hi=None, lw=1.2, line_col=FOX_INK,
         patches=[(tipwash, FOX_TIP, shade(FOX_TIP, 0.6))] + ([] if far else [(streak, FOX_LT)]))
    if fire > 0.05:
        fx, fy = pts[-1]
        glow(draw, fx, fy - 2.4 * fire, 5.0 * fire, FOX_FIRE[1], strength=0.8)
        flame(draw, fx, fy + 1.0, 5.0 * k * fire, 7.6 * k * fire, colors=FOX_FIRE, sway=sway)


def _fx_wisp(draw, x, y, r=1.0):
    """A wisp of foxfire, a tear of blue flame with a white heart, floating."""
    glow(draw, x, y - 1.0 * r, 4.6 * r, FOX_FIRE[1], strength=0.8)
    flame(draw, x, y + 2.0 * r, 3.8 * r, 6.0 * r, colors=FOX_FIRE, sway=0.3)


def _fx_head_side(draw, g, hat, d, gape=0.0, glare=1.0, sly=0.0, ears=0.0):
    """The head in profile in its own frame (`hat`: u forward, v down, from its middle): round, a ruff of white fur
    out from its cheek, two tall ears red inside, a long pointed muzzle with a black nose and a jaw on a hinge, a
    narrow gold eye with red marks swept up from it, a red flame on the brow."""
    def P(pts):
        return Poly(hat(pts))

    # the far ear, then the jaw (open), then the head and muzzle as one
    mass(draw, P([(-4.6, -4.0), (-5.6 - ears * 0.6, -13.6 + ears), (-0.6, -5.2)]), FOX_FAR, sh=None, hi=None, lw=1.1, line_col=FOX_INK)
    if gape > 0.15:
        inside = _turn([(3.0, 2.0), (12.6, 2.0), (12.0, 3.6), (3.6, 4.2)], 3.4, 2.4, gape * 16.0)
        mass(draw, P(inside), FOX_MOUTH, sh=None, hi=None, lw=0.8, line_col=FOX_INK,
             patches=[(P(_turn(oval(7.4, 3.4, 2.6, 0.9), 3.4, 2.4, gape * 10.0)), FOX_TONGUE)])
        jaw = _turn([(3.0, 2.4), (11.6, 2.4), (11.4, 3.6), (7.0, 5.0), (2.6, 4.6)], 3.4, 2.4, gape * 26.0)
        mass(draw, P(jaw), FOX, sh=(0.0, 0.6), tone=FOX_SHADE, hi=None, lw=1.0, line_col=FOX_INK)
        (fx, fy), = hat([(10.2, 2.2)])
        fang(draw, fx, fy, 0.0, 1.3, 0.55)
    head = [P(oval(0.0, 0.0, 7.4, 6.6))]
    ruff = [P(lock(-2.2, 4.2, -3.0, 3.6, 1.8, 0.3)), P(lock(-5.0, 2.4, -3.6, 2.4, 1.8, 0.3)), P(lock(0.6, 5.4, -1.0, 3.2, 1.7, 0.3))]
    muzzle = P(spline([(2.6, -2.8), (8.4, -1.2), (13.4, 0.6), (13.8, 1.6), (12.0, 2.4), (6.0, 3.6), (2.4, 3.6)], n=4))
    (gx, gy), = hat([(-2.6, -4.0)])
    mass(draw, head + ruff + [muzzle], FOX, sh=(1.4, 1.4), tone=FOX_SHADE, hi=None, lw=1.3, line_col=FOX_INK, gloss=(gx, gy, 2.2, 0.9))
    (nx_, ny_), = hat([(13.4, 0.9)])
    Ell(nx_, ny_, 1.2, 1.0).draw(draw, fill=FOX_NOSE)
    if gape <= 0.15:
        stroke(draw, hat([(12.6, 2.2), (9.6, 2.8), (6.4, 2.4 - sly * 0.9)]), 0.8, FOX_INK)
    # the eye: a narrow slanted gold slit, the red marks swept up and back from it, the flame on the brow
    (ex, ey), = hat([(3.6, -1.2)])
    e0 = hat([(1.4, -0.4 - glare * 0.3)])[0]
    e1 = hat([(5.6, -2.2 + glare * 0.4)])[0]
    if sly > 0.8:
        stroke(draw, [e0, hat([(3.6, -2.4)])[0], e1], 1.0, FOX_INK)
    else:
        Poly([e0, hat([(3.6, -3.0 + glare * 0.4)])[0], e1, hat([(3.4, 0.4)])[0]]).draw(draw, fill=FOX_INK)
        Poly([hat([(2.0, -0.6)])[0], hat([(3.6, -2.4 + glare * 0.4)])[0], hat([(5.0, -1.8 + glare * 0.3)])[0], hat([(3.4, -0.2)])[0]]).draw(
            draw, fill=FOX_EYE)
        Ell(*hat([(3.7, -1.2)])[0], 0.4, 0.9).draw(draw, fill=FOX_PUPIL)
    mass(draw, P([(5.0, -2.6), (2.0, -4.2), (-2.8, -6.0), (-1.0, -4.0), (2.4, -2.4)]), FOX_RED, sh=None, hi=None, lw=0.7, line_col=FOX_RED_DK)
    mass(draw, P([(1.4, 0.8), (-1.6, 1.4), (-4.6, 0.2), (-1.4, 0.0)]), FOX_RED, sh=None, hi=None, lw=0.7, line_col=FOX_RED_DK)
    mass(draw, P([(1.6, -6.4), (2.8, -4.6), (2.0, -3.8), (0.8, -4.6)]), FOX_RED, sh=None, hi=None, lw=0.6, line_col=FOX_RED_DK)
    # the near ear
    mass(draw, P([(-3.2, -4.6), (-3.4 - ears * 0.8, -15.0 + ears * 1.2), (1.4, -5.8)]), FOX, sh=(0.8, 0.0), tone=FOX_SHADE, hi=None, lw=1.2,
         line_col=FOX_INK, patches=[(P([(-2.4, -5.4), (-2.8 - ears * 0.8, -12.4 + ears * 1.2), (0.0, -6.0)]), FOX_EAR_IN, shade(FOX_EAR_IN, 0.4))])


def _fx_face_front(draw, g, hx, hy, k, back=False, gape=0.0, glare=1.0, sly=0.0, ears=0.0):
    """The head coming at the camera (or going away): round, ruffs of white fur out from both cheeks, two tall ears
    red inside, the muzzle a short point at us with a black nose, narrow gold eyes with red marks swept up from them
    (drawn down at their inner ends: the scowl), a red flame on the brow."""
    def H(u, v):
        return (hx + u * k, hy + v * k)

    def P(pts):
        return Poly([H(u, v) for (u, v) in pts])

    for s in (-1, 1):
        ear = P([(s * 2.2, -4.8), (s * (6.6 + ears * 1.0), -15.0 + ears * 1.4), (s * 7.6, -3.2)])
        inner = P([(s * 3.4, -5.0), (s * (6.4 + ears * 1.0), -12.4 + ears * 1.4), (s * 6.6, -4.0)])
        mass(draw, ear, FOX, sh=(0.8, 0.0), tone=FOX_SHADE, hi=None, lw=1.2, line_col=FOX_INK,
             patches=[] if back else [(inner, FOX_EAR_IN, shade(FOX_EAR_IN, 0.4))])
    head = [P(oval(0.0, 0.0, 8.0, 6.8))]
    ruff = []
    for s in (-1, 1):
        ruff += [P(lock(s * 6.6, 1.6, s * 4.6, 2.0, 2.0, 0.3)), P(lock(s * 5.0, 4.4, s * 3.4, 3.0, 1.9, 0.3)), P(lock(s * 2.4, 5.8, s * 1.2, 3.0, 1.6, 0.3))]
    muzzle = [P(spline([(-3.0, 0.6), (0.0, -0.4), (3.0, 0.6), (2.4, 4.4), (0.0, 5.8), (-2.4, 4.4)], n=4))]
    mass(draw, head + ruff + ([] if back else muzzle), FOX, sh=(1.4, 1.4), tone=FOX_SHADE, hi=None, lw=1.3, line_col=FOX_INK,
         gloss=H(-3.4, -3.8) + (2.2 * k, 0.9 * k))
    if back:
        return
    for s in (-1, 1):
        # the marks: swept up and out from each eye's outer corner, and a stroke under it
        mass(draw, P([(s * 5.6, -2.2), (s * 7.4, -5.4), (s * 8.0, -3.4), (s * 6.4, -1.0)]), FOX_RED, sh=None, hi=None, lw=0.7, line_col=FOX_RED_DK)
        mass(draw, P([(s * 4.8, 0.6), (s * 7.2, 1.0), (s * 6.4, 2.2), (s * 4.2, 1.6)]), FOX_RED, sh=None, hi=None, lw=0.6, line_col=FOX_RED_DK)
        # the eye: a narrow gold slit slanted down to the muzzle
        o = (s * 5.8, -2.4 - glare * 0.2)
        i = (s * 1.4, -0.6 + glare * 0.5)
        if sly > 0.8:
            stroke(draw, [H(*o), H(s * 3.4, -2.6), H(*i)], 1.0, FOX_INK)
        else:
            Poly([H(*o), H(s * 3.6, -3.6 + glare * 0.5), H(*i), H(s * 3.4, 0.4)]).draw(draw, fill=FOX_INK)
            Poly([H(s * 5.0, -2.2), H(s * 3.6, -2.9 + glare * 0.5), H(s * 2.0, -0.8 + glare * 0.4), H(s * 3.4, -0.4)]).draw(draw, fill=FOX_EYE)
            Ell(*H(s * 3.5, -1.4 + glare * 0.15), 0.42 * k, 0.9 * k).draw(draw, fill=FOX_PUPIL)
    mass(draw, P([(0.0, -6.4), (1.4, -4.4), (0.0, -3.0), (-1.4, -4.4)]), FOX_RED, sh=None, hi=None, lw=0.6, line_col=FOX_RED_DK)
    Ell(*H(0.0, 3.8), 1.4 * k, 1.0 * k).draw(draw, fill=FOX_NOSE)
    if gape > 0.15:
        mass(draw, P(oval(0.0, 6.4 + gape * 0.6, 2.6, 0.9 + gape * 1.2)), FOX_MOUTH, sh=None, hi=None, lw=0.8, line_col=FOX_INK,
             patches=[(P(oval(0.0, 7.0 + gape * 1.0, 1.4, 0.6 + gape * 0.4)), FOX_TONGUE)])
        for s in (-1, 1):
            fx, fy = H(s * 1.6, 5.8)
            fang(draw, fx, fy, 0.0, 1.2 * k, 0.5)
    else:
        stroke(draw, [H(-3.0, 5.6 - sly * 0.8), H(-1.2, 6.2), H(0.0, 5.4), H(1.2, 6.2), H(3.0, 5.6 - sly * 0.8)], 0.8, FOX_INK)


def _fx_bib(draw, pts_at, w, h, swing=0.0):
    """The red bib the shrine's foxes wear, tied round its neck: a band of red cloth and its point hanging down the
    chest, a gold hem along the point's edges. (A half-moon of red under the muzzle was an open mouth.)"""
    out = pts_at([(-w, -1.0), (0.0, 0.2), (w, -1.0), (w * 0.9, 0.8), (w * 0.45 + swing * 0.5, h * 0.55), (swing, h),
                  (-w * 0.45 + swing * 0.5, h * 0.55), (-w * 0.9, 0.8)])
    mass(draw, Poly(out), FOX_RED, sh=(0.8, 1.0), tone=FOX_RED_DK, hi=(0.6, 0.6), hi_tone=(250, 104, 100), lw=1.1, line_col=(110, 16, 30))
    stroke(draw, pts_at([(w * 0.78, 1.0), (w * 0.4 + swing * 0.5, h * 0.52), (swing, h - 0.9), (-w * 0.4 + swing * 0.5, h * 0.52),
                         (-w * 0.78, 1.0)]), 0.8, FOX_GOLD)


def _kitsune_side(draw, g, cx, base, d):
    """In profile: sitting up on its haunch, the tails fanned up behind it; trotting low and long, the tails
    streaming."""
    f = g.frame
    trot = g.walking

    def W(u, v):
        return (cx + d * u, base + v)

    sway = g.k(0.0, 1.2, -1.0, walk=(0.0, 1.2, 0.0, -1.2)[f])
    fan = g.k(0.0, 0.3, 1.0, ready=0.0, strike=0.0)
    fire = g.k(0.9, 1.0, 1.25, ready=1.35, strike=1.1, walk=0.85)
    if trot:
        bob = (0.0, 0.0, -1.4, 0.4)[f]
        bxo = -1.8
        hip = W(-5.4 + bxo, -11.4 + bob)
        chest = W(3.8 + bxo, -12.6 + bob)
        tails = [((-8.2 + bxo, -12.6 + bob), (-19.0 + bxo, -16.4 + sway), -1.0),
                 ((-8.4 + bxo, -13.4 + bob), (-17.4 + bxo, -26.0 + sway), -0.9),
                 ((-8.0 + bxo, -14.0 + bob), (-9.6 + bxo, -32.0 + sway), -0.6)]
    elif g.ready:
        tails = [((-7.4, -6.6), (-15.6, -30.2), -0.8), ((-7.6, -7.4), (-7.2, -36.0), -0.9), ((-7.0, -8.0), (1.4, -37.0), -1.0)]
    elif g.strike:
        tails = [((-7.4, -6.6), (-18.6, -14.0), 0.6), ((-7.6, -7.4), (2.0, -33.6), 1.2), ((-7.0, -8.0), (12.6, -30.0), 1.4)]
    else:
        tails = [((-7.4, -6.6), (-19.0 - fan * 1.0, -13.8 + fan * 1.6 + sway), -1.0),
                 ((-7.6, -7.4), (-17.4 - fan * 1.4, -25.2 - fan * 0.6 + sway), -0.9),
                 ((-7.0, -8.0), (-8.8 - fan * 1.6, -32.8 - fan * 0.8 + sway), -0.6)]
    # the far tails first (behind it), the nearest last of the three
    for i, (root, tip, bend) in enumerate(tails[::-1]):
        _fx_tail(draw, W(*root), W(*tip), bend * d, 1.0, fire=fire, far=i < 2, sway=sway * 0.06 * d)
    if trot:
        # trotting: four legs in diagonal pairs, the body level
        def leg(x0, y0, fx, lift, near):
            col = FOX if near else FOX_FAR
            pts = [(x0, y0), ((x0 + fx) / 2.0 + d * 0.6, (y0 + base - lift) / 2.0), (fx, base - 1.4 - lift)]
            mass(draw, [Limb(pts, [2.4, 1.9, 1.6], cap=True)], col, sh=(0.6, 0.0), tone=FOX_SHADE, hi=None, lw=1.1, line_col=FOX_INK)
        a = (0.0, 1.0, 0.0, -1.0)[f]
        leg(hip[0] - d * 0.6, hip[1], hip[0] + d * (-3.0 * a + 0.6), 2.2 if a < 0 else 0.0, False)
        leg(chest[0] + d * 0.6, chest[1], chest[0] + d * (3.4 * a + 1.0), 2.2 if a > 0 else 0.0, False)
        body = [Poly(oval(hip[0], hip[1], 6.6, 5.6)), Poly(oval(chest[0], chest[1], 6.6, 6.2)),
                Poly(oval((hip[0] + chest[0]) / 2.0, (hip[1] + chest[1]) / 2.0 - 0.6, 6.0, 5.0))]
        mass(draw, body, FOX, sh=(1.6, 1.6), tone=FOX_SHADE, hi=None, lw=1.3, line_col=FOX_INK, gloss=(hip[0] + d * 3.0, hip[1] - 4.0, 3.0, 1.0))
        leg(hip[0] + d * 0.4, hip[1] + 1.0, hip[0] + d * (3.2 * a - 0.4), 2.2 if a > 0 else 0.0, True)
        leg(chest[0] - d * 0.2, chest[1] + 1.0, chest[0] + d * (-3.6 * a + 0.4), 2.2 if a < 0 else 0.0, True)
        _fx_bib(draw, frame_at(chest[0] + d * 3.6, chest[1] - 3.4, d * 70.0, d), 4.4, 4.6, swing=a * 0.8)
        hat = frame_at(chest[0] + d * 5.6, chest[1] - 7.6 + (0.0, 0.4, -0.6, 0.2)[f], d * 6.0, d, 1.16)
        _fx_head_side(draw, g, hat, d, gape=0.0, glare=1.0, sly=0.0, ears=0.4)
        return
    # sitting: the far foreleg, the haunch, the chest, the near foreleg
    lift = g.k(0.0, 0.0, 0.0, ready=0.0, strike=2.4)
    lean = g.k(0.0, 0.0, -2.0, ready=-6.0, strike=8.0)
    for (u, near) in ((4.6, False), (2.8, True)):
        if not near:
            col = FOX_FAR
            pts = [W(u - 1.0, -13.0), W(u + lean * 0.1, -6.0), W(u + 0.6 + lean * 0.14, -1.4)]
            mass(draw, [Limb(pts, [2.2, 1.9, 1.6], cap=True)], col, sh=(0.6, 0.0), tone=FOX_SHADE, hi=None, lw=1.1, line_col=FOX_INK)
    mass(draw, Poly(oval(*W(-0.4, -1.6), 4.6, 1.8)), FOX_FAR, sh=None, hi=None, lw=1.1, line_col=FOX_INK)
    haunch = Poly(oval(*W(-4.2, -7.4), 7.6, 6.8 + g.breath * 0.3))
    chest = Poly(oval(*W(1.8 + lean * 0.12, -15.4), 5.8, 9.2, d * (-12.0 + lean)))
    mass(draw, [haunch, chest], FOX, sh=(1.8, 1.8), tone=FOX_SHADE, hi=None, lw=1.3, line_col=FOX_INK,
         gloss=W(-7.0, -11.6) + (3.0, 1.1))
    stroke(draw, [W(-0.6, -3.4), W(1.4, -6.8), W(0.6, -10.4)], 0.8, FOX_SHADE)
    mass(draw, Poly(oval(*W(0.6, -1.6), 4.4, 1.8)), FOX, sh=(0.0, 0.6), tone=FOX_SHADE, hi=None, lw=1.1, line_col=FOX_INK)
    pts = [W(2.8 + lean * 0.1, -13.0), W(3.2 + lean * 0.16, -6.0), W(3.6 + lean * 0.24 + lift * 0.6, -1.4 - lift)]
    mass(draw, [Limb(pts, [2.4, 2.0, 1.7], cap=True)], FOX, sh=(0.6, 0.0), tone=FOX_SHADE, hi=None, lw=1.1, line_col=FOX_INK)
    mass(draw, Poly(oval(pts[-1][0] + d * 0.8, pts[-1][1] + 0.4, 2.2, 1.2)), FOX, sh=None, hi=None, lw=1.0, line_col=FOX_INK)
    _fx_bib(draw, frame_at(*W(4.6 + lean * 0.16, -21.0), d * (78.0 - lean), d), 4.6, 5.0, swing=g.k(0.0, 0.4, -0.4, strike=-1.2))
    tilt = g.k(0.0, 6.0, -10.0, ready=-12.0, strike=6.0)
    (hx, hy) = W(4.2 + lean * 0.3, -27.4 + g.k(0.0, 0.0, -0.6, ready=-0.6, strike=0.6))
    hat = frame_at(hx, hy, d * tilt, d, 1.2)
    _fx_head_side(draw, g, hat, d, gape=g.k(0.0, 0.0, 0.0, ready=0.3, strike=1.0), glare=g.k(1.0, 0.6, 0.2, ready=1.6, strike=1.4),
                  sly=g.k(0.0, 0.0, 1.0), ears=g.k(0.0, 0.6, 0.0, ready=-0.4, strike=0.8))
    if g.idle and g.t == 2:
        _fx_wisp(draw, *W(12.6, -32.0), 0.9)
    if g.strike:
        burst(draw, *W(18.4, -22.4), 4.4, FOX_FIRE[1], points=6, rot=8.0, strength=0.9, core=FOX_FIRE[2], rim=FOX_FIRE_RIM)
        _fx_wisp(draw, *W(19.2, -24.6), 0.7)


def _kitsune_front(draw, g, cx, base, back):
    """Coming at the camera (or going away): sitting up, the three tails fanned behind it (before it, from behind);
    trotting, its fore legs by turns."""
    f = g.frame
    trot = g.walking
    step = g.step
    sway = g.k(0.0, 1.0, -0.8, walk=(0.0, 1.4, 0.0, -1.4)[f])
    fan = g.k(0.0, 0.3, 1.0, ready=0.0, strike=0.0)
    fire = g.k(0.9, 1.0, 1.25, ready=1.35, strike=1.1, walk=0.85)
    bx = cx + g.k(0.0, walk=step * 1.0)
    low = (0.0, 2.6, 1.4, 2.6)[f] if trot else 0.0
    if g.ready:
        tails = [((-2.4, -8.0), (-14.0, -33.0), 1.0), ((2.4, -8.0), (14.0, -33.0), -1.0), ((0.0, -9.0), (-3.0, -37.4), 0.6)]
    elif g.strike:
        tails = [((-2.4, -8.0), (-17.4, -22.0), 0.6), ((2.4, -8.0), (17.4, -22.0), -0.6), ((0.0, -9.0), (7.4, -35.0), -0.6)]
    else:
        tails = [((-2.4, -7.0 + low), (-16.4 - fan * 1.6, -24.6 - fan * 1.6 + sway), 1.0),
                 ((2.4, -7.0 + low), (16.4 + fan * 1.6, -24.6 - fan * 1.6 - sway), -1.0),
                 ((0.0, -8.0 + low), (-9.6 - fan * 0.8 + sway, -36.0 - fan * 0.6), 0.8)]

    if back:
        # from behind they come off its rump before it, fanned out past its head on either side and the third up its
        # right, so its head and ears show between them
        rise = g.k(0.0, 0.6, 2.4, ready=8.0, strike=-3.0, walk=0.0)
        tails = [((-3.0, -4.6 + low), (-17.4 - fan * 1.2, -22.0 - rise + sway), -0.8),
                 ((4.2, -6.0 + low), (12.6 + sway * 0.6, -34.0 - rise * 0.4), 0.5),
                 ((2.8, -4.6 + low), (17.6 + fan * 1.2, -19.0 - rise - sway), 0.8)]

    def draw_tails(far):
        for (root, tip, bend) in tails:
            _fx_tail(draw, (bx + root[0], base + root[1]), (bx + tip[0], base + tip[1]), bend, 1.0, fire=fire, far=far, sway=sway * 0.06)

    if not back:
        draw_tails(True)
    # the haunches either side (sitting), or the hind legs (trotting)
    if trot:
        for s in (-1, 1):
            up = step * s < 0
            mass(draw, [Limb([(bx + s * 4.4, base - 10.0), (cx + s * 6.0, base - 1.4 - (2.0 if up else 0.0))], [2.4, 1.8], cap=True)], FOX_FAR, sh=None,
                 hi=None, lw=1.1, line_col=FOX_INK)
    else:
        for s in (-1, 1):
            mass(draw, [Poly(oval(bx + s * 6.4, base - 6.6, 5.6, 5.2)), Poly(oval(bx + s * 7.6, base - 1.6, 3.6, 1.7))], FOX, sh=(1.2, 1.2),
                 tone=FOX_SHADE, hi=None, lw=1.2, line_col=FOX_INK)
    cy = base - 14.6 + low
    mass(draw, [Poly(oval(bx, cy, 7.0 + (0.6 if back else 0.0), 9.0 + g.breath * 0.3))], FOX, sh=(1.8, 1.8), tone=FOX_SHADE, hi=None, lw=1.3,
         line_col=FOX_INK, gloss=(bx - 3.0, cy - 5.0, 2.4, 1.0))
    # the fore legs, straight down; one lifted trotting, or at the strike
    if not back:
        for s in (-1, 1):
            lift = (2.4 if step * s > 0 else 0.0) if trot else (g.k(0.0, strike=2.0) if s > 0 else 0.0)
            pts = [(bx + s * 2.8, cy + 2.0), (bx + s * 3.0, base - 6.0 - lift * 0.5), (bx + s * 3.0, base - 1.4 - lift)]
            mass(draw, [Limb(pts, [2.4, 2.0, 1.7], cap=True)], FOX, sh=(0.6, 0.0), tone=FOX_SHADE, hi=None, lw=1.1, line_col=FOX_INK)
            mass(draw, Poly(oval(bx + s * 3.2, base - 1.2 - lift, 2.0, 1.2)), FOX, sh=None, hi=None, lw=1.0, line_col=FOX_INK)
        _fx_bib(draw, frame_at(bx, cy - 4.8, 0.0, 1), 5.4, 7.6, swing=g.k(0.0, walk=step * -0.8, strike=1.0))
    k = g.k(1.18, strike=1.22)
    hy = cy - 13.2 + g.k(0.0, 0.0, -0.6, ready=-0.4, strike=0.8, walk=0.6)
    _fx_face_front(draw, g, bx, hy, k, back=back, gape=g.k(0.0, 0.0, 0.0, ready=0.3, strike=1.0), glare=g.k(1.0, 0.6, 0.2, ready=1.6, strike=1.4),
                   sly=g.k(0.0, 0.0, 1.0), ears=g.k(0.0, 0.6, 0.0, ready=-0.4, strike=0.8))
    if back:
        # the bib's knot at the nape, its two ends hanging
        ny = cy - 6.2
        stroke(draw, arc_pts(bx, ny - 0.4, 5.6, 1.6, 10, 170, 10), 1.3, FOX_RED)
        knot = [Poly(oval(bx, ny + 1.0, 1.6, 1.3)), Poly([(bx - 0.8, ny + 1.6), (bx - 3.0, ny + 5.4), (bx - 1.2, ny + 5.0)]),
                Poly([(bx + 0.8, ny + 1.6), (bx + 2.6, ny + 5.6), (bx + 0.8, ny + 5.0)])]
        mass(draw, knot, FOX_RED, sh=(0.5, 0.5), tone=FOX_RED_DK, hi=None, lw=0.9, line_col=(110, 16, 30))
        draw_tails(False)
        if g.strike:
            burst(draw, bx + 9.0, hy - 12.0, 4.0, FOX_FIRE[1], points=6, rot=8.0, strength=0.9, core=FOX_FIRE[2], rim=FOX_FIRE_RIM)
        return
    if g.idle and g.t == 2:
        _fx_wisp(draw, bx + 13.6, hy - 2.0, 0.9)
    if g.strike:
        burst(draw, bx, cy - 1.0, 6.0, FOX_FIRE[1], points=7, rot=8.0, strength=0.9, core=FOX_FIRE[2], rim=FOX_FIRE_RIM)
        _fx_wisp(draw, bx - 0.4, cy - 0.6, 0.8)


def draw_mob_kitsune(draw, ox, oy, direction, frame):
    d, back, base, cx, _ = _setup(ox, oy, direction, frame, bob=STILL)
    g = Gait(frame)
    if d:
        _kitsune_side(draw, g, cx, base, d)
    else:
        _kitsune_front(draw, g, cx, base, back)


# ===================================================================
# ONI -- the hot springs' mob: it fills the frame, red skin, a wild black mane, two horns, tusks, a tiger's skin at
# its waist, an iron club studded pale over its shoulder, and a bath towel folded on its head
# ===================================================================

# Slow and heavy, two to a camp: it has been in the hot spring a week and means to stay. The widest and tallest a
# tile allows, red on the springs' earth, grey gravel and white snow; its mane near black, its horns and tusks bone,
# the tiger's skin gold and black, its club dark iron studded pale. A chibi of the folk tale's ogre (2026-12-10,
# `mob_kit`): **a head a size up in a wild black mane**, horns curving up out of it, yellow eyes bulging under brows
# drawn down hard, a broad nose, an underbite with two tusks, **a white bath towel folded on its head and steam coming
# off it**, a chest and belly as wide as the tile with their shadow side painted in, the kanabo over its right
# shoulder. It stomps along, its weight going over onto each foot; idles with the steam rising off it, then throws
# its head back in a great laugh, the club bounced on its shoulder; for "ready" heaves the club up over its head in
# both fists, roaring; and brings it down onto the ground before it, the dust flying. Not the Citadel's Ogre
# (grey-green, a small head, a tree for a club), nor the Cyclops or the Minotaur.
ONI = (216, 62, 50)
ONI_DARK = (156, 34, 34)
ONI_LIT = (246, 120, 92)
ONI_FAR = (186, 48, 42)
ONI_INK = (86, 14, 20)
ONI_HAIR = (40, 30, 38)
ONI_HAIR_LT = (86, 70, 84)
ONI_HAIR_INK = (16, 10, 16)
ONI_BONE = (246, 234, 198)
ONI_BONE_DK = (208, 186, 136)
ONI_BONE_INK = (112, 84, 50)
ONI_TIGER = (246, 176, 56)
ONI_TIGER_DK = (206, 130, 36)
ONI_STRIPE = (40, 28, 26)
ONI_IRON = (86, 92, 112)
ONI_IRON_LT = (146, 154, 178)
ONI_IRON_INK = (28, 30, 42)
ONI_STUD = (220, 224, 234)
ONI_EYE = (255, 226, 72)
ONI_PUPIL = (36, 16, 16)
ONI_MAW = (92, 18, 30)
ONI_TONGUE = (232, 104, 110)
TOWEL = (250, 250, 246)
TOWEL_DK = (206, 212, 226)
TOWEL_STRIPE = (76, 120, 204)
STEAM = (250, 252, 255)
ONI_DUST = (226, 204, 168)
ONI_ARC = (255, 232, 170)


def _oni_steam(draw, pts, a=170):
    """Steam coming off it: soft white puffs, see-through, a faint grey rim so they hold on snow."""
    layer = draw.sub()
    for (x, y, r) in pts:
        Ell(x, y, r + 0.5, r * 0.9 + 0.5).draw(layer, fill=(170, 176, 196, int(a * 0.5)))
    for (x, y, r) in pts:
        Ell(x, y, r, r * 0.9).draw(layer, fill=STEAM + (a,))
        Ell(x - r * 0.3, y - r * 0.3, r * 0.45, r * 0.35).draw(layer, fill=(255, 255, 255, min(255, a + 60)))
    draw.merge(layer)


def _oni_club(draw, grip, tip, w0=2.0, w1=4.6, far=False):
    """The kanabo from its grip to its head: an iron bar thickening toward its end, a lit edge along it, rows of pale
    studs over its head and a ring at its butt."""
    (ax, ay), (ex, ey) = grip, tip
    ln = math.hypot(ex - ax, ey - ay) or 1.0
    tx, ty = (ex - ax) / ln, (ey - ay) / ln
    nx, ny = -ty, tx
    col = shade(ONI_IRON, 0.4) if far else ONI_IRON
    butt = (ax - tx * 3.4, ay - ty * 3.4)
    bar = Limb([butt, (ax + (ex - ax) * 0.35, ay + (ey - ay) * 0.35), (ex, ey)], [w0 * 0.9, w0 + (w1 - w0) * 0.3, w1], cap=True, cap0=True)
    lit_edge = Limb([(ax + (ex - ax) * 0.4 - nx * w0 * 0.4, ay + (ey - ay) * 0.4 - ny * w0 * 0.4), (ex - tx * 1.6 - nx * w1 * 0.55, ey - ty * 1.6 - ny * w1 * 0.55)],
                    [0.5, 0.9])
    mass(draw, [bar], col, sh=(1.2, 1.2), tone=ONI_IRON_INK if far else shade(ONI_IRON, 1.0), hi=None, lw=1.2, line_col=ONI_IRON_INK,
         patches=[(lit_edge, ONI_IRON_LT)])
    ring = (ax - tx * 2.6, ay - ty * 2.6)
    stroke(draw, [(ring[0] - nx * w0 * 1.1, ring[1] - ny * w0 * 1.1), (ring[0] + nx * w0 * 1.1, ring[1] + ny * w0 * 1.1)], 1.1, ONI_STUD)
    for t in (0.5, 0.64, 0.78, 0.92):
        w = w0 + (w1 - w0) * t
        mx, my = ax + (ex - ax) * t, ay + (ey - ay) * t
        for o in (-0.62, 0.0, 0.62):
            sx, sy = mx + nx * o * w, my + ny * o * w
            Ell(sx, sy, 0.95, 0.95).draw(draw, fill=ONI_IRON_INK)
            Ell(sx - 0.15, sy - 0.15, 0.65, 0.65).draw(draw, fill=ONI_STUD)


def _oni_fist(draw, x, y, k=1.0, far=False, knuckles=True):
    col = ONI_FAR if far else ONI
    mass(draw, [Poly(oval(x, y, 3.8 * k, 3.4 * k))], col, sh=(0.8, 0.8), tone=ONI_DARK, hi=None, lw=1.1, line_col=ONI_INK)
    if knuckles:
        for i in (-1, 0, 1):
            stroke(draw, [(x + i * 1.5 * k, y + 1.0 * k), (x + i * 1.5 * k, y + 2.4 * k)], 0.5, ONI_INK)


def _oni_arm(draw, shoulder, elbow, wrist, far=False, w=(5.2, 4.8, 4.2)):
    col = ONI_FAR if far else ONI
    mass(draw, [Limb([shoulder, elbow, wrist], list(w), cap0=True)], col, sh=(1.6, 1.4), tone=ONI_DARK, hi=None if far else (0.8, 0.8),
         hi_tone=ONI_LIT, lw=1.2, line_col=ONI_INK)
    # a gold cuff at the wrist
    (ex, ey), (wx, wy) = elbow, wrist
    t = 0.7
    cx_, cy_ = ex + (wx - ex) * t, ey + (wy - ey) * t
    ln = math.hypot(wx - ex, wy - ey) or 1.0
    nx, ny = -(wy - ey) / ln, (wx - ex) / ln
    stroke(draw, [(cx_ + nx * w[2] * 0.9, cy_ + ny * w[2] * 0.9), (cx_ - nx * w[2] * 0.9, cy_ - ny * w[2] * 0.9)], 1.6, ONI_IRON_INK)
    stroke(draw, [(cx_ + nx * w[2] * 0.8, cy_ + ny * w[2] * 0.8), (cx_ - nx * w[2] * 0.8, cy_ - ny * w[2] * 0.8)], 0.9, ONI_TIGER)


def _oni_foot(draw, x, y, d=0, lift=0.0, far=False):
    y -= lift
    col = ONI_FAR if far else ONI
    if d:
        shape = Poly(spline([(x - d * 3.0, y - 2.6), (x + d * 3.6, y - 2.4), (x + d * 6.4, y - 0.6), (x + d * 6.0, y + 0.6), (x - d * 3.4, y + 0.6)], n=4))
    else:
        shape = Poly(oval(x, y - 0.8, 4.6, 2.4))
    mass(draw, shape, col, sh=(0.6, 0.6), tone=ONI_DARK, hi=None, lw=1.1, line_col=ONI_INK)
    for i in ((0, 1, 2) if d else (-1, 0, 1)):
        tx = x + (d * (4.4 + i * 0.8) if d else i * 2.2)
        Ell(tx, y - 0.2, 0.8, 0.7).draw(draw, fill=ONI_BONE)


def _oni_towel(draw, x, y, w=4.6, tilt=0.0, lift=0.0):
    """The bath towel folded on its head: a white cloth folded flat, blue stripes across it, its ends hanging."""
    def T(pts):
        return xform(pts, x, y - lift, tilt)

    shapes = [Poly(T([(-w, 0.0), (-w * 0.8, -2.6), (w * 0.8, -2.8), (w, 0.0), (w * 0.4, 0.8), (-w * 0.4, 0.8)]))]
    mass(draw, shapes, TOWEL, sh=(0.6, 0.8), tone=TOWEL_DK, hi=None, lw=1.0, line_col=(90, 100, 130),
         patches=[(Poly(T([(-w * 0.34 + o, -2.8), (-w * 0.2 + o, -2.8), (-w * 0.1 + o, 0.8), (-w * 0.24 + o, 0.8)])), TOWEL_STRIPE)
                  for o in (0.0, w * 0.5)])


def _oni_mane(draw, hx, hy, k, back=False, wild=0.0, d=0):
    """Its wild black mane: a mass behind the face with spikes out all round its top and sides (head-on, from
    behind: all of the back of its head; in profile, down the back of its head to its shoulders)."""
    def H(u, v):
        return (hx + u * k, hy + v * k)

    shapes = [Poly([H(u, v) for (u, v) in oval(-d * 1.6, -1.6, 11.0, 10.0)])]
    if d:
        spikes = [(-10.4, -4.0, -4.4, -2.4), (-9.6, 1.2, -4.6, 1.6), (-7.4, 5.6, -3.6, 4.0), (-5.0, 8.0, -1.6, 4.6),
                  (-7.0, -8.6, -3.6, -4.2), (-2.6, -10.4, -1.2, -4.6), (2.0, -10.0, 1.6, -4.2), (5.4, -8.6, 3.2, -3.0)]
        spikes = [(d * u, v, d * du, dv) for (u, v, du, dv) in spikes]
    else:
        spikes = [(-10.4, -4.0, -4.6, -1.8), (-10.6, 1.6, -4.6, 1.8), (-8.8, 6.4, -3.6, 3.4), (-7.0, -8.4, -3.4, -4.0),
                  (-2.6, -10.4, -1.0, -4.8), (2.6, -10.4, 1.0, -4.8), (7.0, -8.4, 3.4, -4.0), (10.4, -4.0, 4.6, -1.8),
                  (10.6, 1.6, 4.6, 1.8), (8.8, 6.4, 3.6, 3.4)]
        if back:
            spikes += [(-4.0, 8.6, -1.2, 4.4), (0.0, 9.2, 0.0, 4.6), (4.0, 8.6, 1.2, 4.4)]
    for (u, v, du, dv) in spikes:
        shapes.append(Poly([H(a, b) for (a, b) in lock(u, v, du * (1.0 + wild * 0.25), dv * (1.0 + wild * 0.25), 2.4, 0.3)]))
    mass(draw, shapes, ONI_HAIR, sh=(1.2, 1.2), tone=shade(ONI_HAIR, 0.7), hi=(0.9, 0.9), hi_tone=ONI_HAIR_LT, lw=1.2, line_col=ONI_HAIR_INK)


def _oni_horn(draw, root, s, k=1.0, far=False):
    """A horn curving up and out of its brow from `root`, `s` the side it leans to."""
    x, y = root
    pts = [(x, y), (x + s * 2.4 * k, y - 4.0 * k), (x + s * 2.8 * k, y - 7.6 * k), (x + s * 1.6 * k, y - 9.8 * k)]
    col = shade(ONI_BONE, 0.4) if far else ONI_BONE
    mass(draw, [Limb(pts, [2.4 * k, 2.0 * k, 1.3 * k, 0.4 * k], cap=False)], col, sh=(0.7, 0.4), tone=ONI_BONE_DK, hi=None, lw=1.0,
         line_col=ONI_BONE_INK)
    for t in (0.3, 0.55):
        i = int(t * 3)
        (ax, ay), (bx, by) = pts[i], pts[i + 1]
        f = t * 3 - i
        mx, my = ax + (bx - ax) * f, ay + (by - ay) * f
        stroke(draw, [(mx - 1.4 * k, my + 0.3), (mx + 1.4 * k, my - 0.3)], 0.5, ONI_BONE_INK)


def _oni_face_front(draw, g, hx, hy, k, roar=0.0, laugh=False, glare=1.0):
    """The face coming at the camera: broad, a jaw wider than its brow, yellow eyes bulging under brows drawn down
    hard, a broad nose, the underbite with a tusk up from each corner; `roar` opens it, `laugh` shuts its eyes."""
    def H(u, v):
        return (hx + u * k, hy + v * k)

    def P(pts):
        return Poly([H(u, v) for (u, v) in pts])

    face = [P(oval(0.0, 0.0, 8.4, 7.6)), P(spline([(-8.6, 1.4), (-8.8, 6.0), (-5.6, 9.0), (5.6, 9.0), (8.8, 6.0), (8.6, 1.4)], closed=True, n=4))]
    mass(draw, face, ONI, sh=(1.6, 1.4), tone=ONI_DARK, hi=(0.8, 0.8), hi_tone=ONI_LIT, lw=1.3, line_col=ONI_INK,
         gloss=H(-3.4, -4.0) + (2.2 * k, 0.8 * k))
    my = 5.6
    if roar > 0.3:
        mass(draw, P(oval(0.0, my + roar * 0.8, 5.4, 1.4 + roar * 1.4)), ONI_MAW, sh=None, hi=None, lw=1.0, line_col=ONI_INK,
             patches=[(P(oval(0.0, my + roar * 1.6 + 0.6, 3.0, 0.9 + roar * 0.4)), ONI_TONGUE)])
        for s in (-1, 1):
            fang(draw, *H(s * 2.2, my - 0.4 + roar * 0.2), 0.0, 1.3 * k, 0.6)
    else:
        stroke(draw, [H(-5.8, my - 0.4), H(-2.6, my + 0.6), H(2.6, my + 0.6), H(5.8, my - 0.4)], 1.0, ONI_MAW)
    for s in (-1, 1):
        tusk = P([(s * 3.2, my + 1.2 + roar), (s * 5.4, my + 0.8 + roar), (s * 4.8, my - 3.6 + roar * 0.4)])
        mass(draw, tusk, ONI_BONE, sh=None, hi=None, lw=0.8, line_col=ONI_BONE_INK)
    # the nose: broad, two nostrils
    mass(draw, P(spline([(-2.6, 2.8), (-1.4, 0.4), (1.4, 0.4), (2.6, 2.8), (0.0, 3.6)], n=4)), shade(ONI, 0.4), sh=None, hi=None, lw=0.9,
         line_col=ONI_INK)
    for s in (-1, 1):
        Ell(*H(s * 1.2, 2.8), 0.6 * k, 0.45 * k).draw(draw, fill=ONI_INK)
    # the eyes, under the brows drawn down hard
    for s in (-1, 1):
        ex, ey = H(s * 3.8, -1.4)
        if laugh:
            stroke(draw, [(ex - 2.0 * k, ey + 0.6), (ex, ey - 1.0 * k), (ex + 2.0 * k, ey + 0.6)], 1.1, ONI_INK)
        else:
            Ell(ex, ey, 2.5 * k, 2.3 * k).draw(draw, fill=ONI_INK)
            Ell(ex, ey, 2.0 * k, 1.85 * k).draw(draw, fill=ONI_EYE)
            Ell(ex + s * -0.3 * k, ey + 0.2, 0.7 * k, 0.8 * k).draw(draw, fill=ONI_PUPIL)
        b0 = H(s * 7.6, -4.6 - glare * 0.3)
        b1 = H(s * 0.8, -2.2 + glare * 0.8)
        mass(draw, Poly(lock(b0[0], b0[1], b1[0] - b0[0], b1[1] - b0[1], 1.7 * k, 0.2)), ONI_HAIR, sh=None, hi=None, lw=0.8,
             line_col=ONI_HAIR_INK)


def _oni_head_side(draw, g, hat, d, roar=0.0, laugh=False, glare=1.0):
    """The head in profile in its own frame (`hat`: u forward, v down, from the face's middle): a jutting jaw with a
    tusk up from its corner, a broad nose, a yellow eye under a heavy brow."""
    def P(pts):
        return Poly(hat(pts))

    face = [P(oval(0.0, 0.0, 7.6, 7.4)), P([(0.0, 1.4), (8.6, 2.8), (9.6, 6.0 + roar * 0.8), (7.4, 9.0 + roar), (-1.0, 8.4)]),
            P(spline([(5.6, -2.6), (9.4, -0.6), (9.8, 2.2), (7.4, 2.8)], n=3))]
    if roar > 0.3:
        mass(draw, P([(1.6, 3.6), (9.0, 4.0), (9.0, 4.8 + roar * 1.6), (1.6, 5.8 + roar)]), ONI_MAW, sh=None, hi=None, lw=1.0, line_col=ONI_INK)
    mass(draw, face, ONI, sh=(1.4, 1.4), tone=ONI_DARK, hi=(0.8, 0.8), hi_tone=ONI_LIT, lw=1.3, line_col=ONI_INK)
    if roar > 0.3:
        mass(draw, P([(1.6, 3.8), (8.8, 4.2), (8.6, 4.6 + roar * 1.4), (1.8, 5.4 + roar * 0.9)]), ONI_MAW, sh=None, hi=None, lw=0.8,
             line_col=ONI_INK, patches=[(P(oval(5.0, 5.0 + roar * 1.0, 2.6, 0.8)), ONI_TONGUE)])
    else:
        stroke(draw, hat([(9.2, 4.4), (5.0, 4.8), (1.6, 4.0)]), 1.0, ONI_MAW)
    mass(draw, P([(6.0, 5.0 + roar * 1.2), (8.6, 4.8 + roar * 1.2), (7.8, 0.4 + roar * 0.8)]), ONI_BONE, sh=None, hi=None, lw=0.8,
         line_col=ONI_BONE_INK)
    (nx_, ny_), = hat([(8.6, 1.4)])
    Ell(nx_, ny_, 0.7, 0.55).draw(draw, fill=ONI_INK)
    (ex, ey), = hat([(4.4, -1.6)])
    if laugh:
        stroke(draw, [(ex - 1.8, ey + 0.6), (ex, ey - 0.9), (ex + 1.8, ey + 0.6)], 1.1, ONI_INK)
    else:
        Ell(ex, ey, 2.3, 2.2).draw(draw, fill=ONI_INK)
        Ell(ex, ey, 1.85, 1.75).draw(draw, fill=ONI_EYE)
        Ell(ex + d * 0.5, ey + 0.2, 0.7, 0.8).draw(draw, fill=ONI_PUPIL)
    b0 = hat([(0.6, -4.6 - glare * 0.3)])[0]
    b1 = hat([(7.4, -2.0 + glare * 0.7)])[0]
    mass(draw, Poly(lock(b0[0], b0[1], b1[0] - b0[0], b1[1] - b0[1], 1.7, 0.2)), ONI_HAIR, sh=None, hi=None, lw=0.8, line_col=ONI_HAIR_INK)


def _oni_loin(draw, bx, y0, y1, w, flap=0.0, back=False):
    """The tiger's skin at its waist: gold, black stripes, ragged at its hem, a knotted rope belt over it."""
    hem = []
    n = 9
    for i in range(n + 1):
        t = i / float(n)
        x = bx - w + 2.0 * w * t + flap * math.sin(math.pi * t)
        hem.append((x, y1 + (2.4 if i % 2 else 0.0) - abs(t - 0.5) * 1.6))
    pts = [(bx - w - 0.6, y0), (bx + w + 0.6, y0)] + hem[::-1]
    stripes = []
    for u in (-0.7, -0.3, 0.1, 0.5, 0.86):
        x = bx + u * w + flap * 0.5
        stripes.append((Poly([(x - 1.0, y0 + 1.6), (x + 0.4, y0 + 1.2), (x + 1.2, (y0 + y1) / 2.0), (x - 0.2, y1 + 0.6), (x - 0.4, (y0 + y1) / 2.0)]),
                        ONI_STRIPE, ONI_STRIPE))
    mass(draw, Poly(pts), ONI_TIGER, sh=(1.2, 1.0), tone=ONI_TIGER_DK, hi=(0.7, 0.7), hi_tone=(255, 214, 120), lw=1.2,
         line_col=shade(ONI_TIGER_DK, 1.6), patches=stripes)
    belt = Limb([(bx - w - 0.4, y0 + 0.4), (bx, y0 + 1.4), (bx + w + 0.4, y0 + 0.4)], [1.6, 1.8, 1.6])
    mass(draw, [belt], ONI_BONE, sh=(0.0, 0.6), tone=ONI_BONE_DK, hi=None, lw=1.0, line_col=ONI_BONE_INK)
    kx = bx + (-3.0 if not back else 3.0)
    mass(draw, [Poly(oval(kx, y0 + 1.6, 1.8, 1.5)), Limb([(kx, y0 + 2.4), (kx - 0.6, y0 + 6.6)], [1.0, 0.8], cap=True),
                Limb([(kx + 0.6, y0 + 2.4), (kx + 1.6, y0 + 6.0)], [1.0, 0.8], cap=True)], ONI_BONE, sh=None, hi=None, lw=0.9,
         line_col=ONI_BONE_INK)


def _oni_trunk_front(draw, bx, ty, breath, back):
    """Its chest and belly head-on or from behind, as wide as the tile, its shadow side painted in down its right."""
    shapes = [Poly(oval(bx, ty, 13.6, 9.6 + breath * 0.4)), Poly(oval(bx, ty + 6.6, 11.8, 7.6 + breath * 0.6)),
              Poly(oval(bx - 10.6, ty - 4.6, 6.6, 5.6)), Poly(oval(bx + 10.6, ty - 4.6, 6.6, 5.6))]
    side = Poly(spline([(bx + 6.0, ty - 9.0), (bx + 17.4, ty - 6.0), (bx + 14.6, ty + 6.0), (bx + 8.0, ty + 13.6), (bx + 6.4, ty + 6.0)], n=4))
    patches = [(side, ONI_DARK, ONI_DARK)]
    if back:
        for s in (-1, 1):
            patches.append((Poly(oval(bx + s * 5.6, ty - 1.4, 4.4, 3.4, s * 20.0)), ONI_DARK, ONI_DARK))
        patches.append((Poly([(bx - 0.6, ty - 8.0), (bx + 0.6, ty - 8.0), (bx + 0.8, ty + 10.0), (bx - 0.8, ty + 10.0)]), ONI_DARK, ONI_DARK))
    else:
        patches.append((Poly(oval(bx - 1.0, ty + 6.4, 7.6, 5.8 + breath * 0.5)), ONI_LIT, ONI))
        for s in (-1, 1):
            patches.append((Poly(oval(bx + s * 5.4, ty + 0.6, 4.6, 1.6, s * -8.0)), ONI_DARK, ONI_DARK))
    mass(draw, shapes, ONI, sh=(2.4, 2.0), tone=ONI_DARK, hi=(1.2, 1.2), hi_tone=ONI_LIT, lw=1.3, line_col=ONI_INK,
         gloss=(bx - 10.0, ty - 8.4, 3.0, 1.2), patches=patches)
    if not back:
        Ell(bx - 0.6, ty + 8.6 + breath * 0.3, 0.8, 1.1).draw(draw, fill=ONI_INK)


def _oni_front(draw, g, cx, base, back):
    step = g.step
    m = 1.0 if back else -1.0           # its right: the camera's left head-on, the camera's right from behind
    sink = g.k(0.0, 0.4, 0.0, ready=0.6, strike=2.0, walk=0.0 if g.passing else 1.4) - (1.0 if g.passing else 0.0)
    lean_x = g.k(0.0, walk=-step * 1.0, strike=m * 1.6)
    bx = cx + lean_x
    ty = base - 27.2 + sink
    breath = g.breath
    # the legs, planted wide; the weight goes over onto one, the other comes up
    for s in (-1, 1):
        lift = 2.6 if (g.walking and step * s > 0) else 0.0
        lx = cx + s * 8.4
        mass(draw, [Limb([(bx + s * 6.2, ty + 15.0), (lx + s * 0.6 + lean_x * 0.3, base - 8.4 - lift * 0.6), (lx, base - 3.4 - lift)], [5.6, 5.0, 4.4],
                         cap0=True)], ONI_FAR if back else ONI, sh=(1.4, 0.6), tone=ONI_DARK, hi=None, lw=1.2, line_col=ONI_INK)
        _oni_foot(draw, lx, base - 1.4, 0, lift, far=back)
    roar = g.k(0.0, 0.0, 1.6, ready=1.6, strike=2.0)
    laugh = g.idle and g.t == 2
    hy = ty - 12.8 + g.k(0.0, 0.0, -1.0, ready=-0.6, strike=2.0)
    hk = 1.06
    club_side = m
    sh_c = (bx + club_side * 13.4, ty - 4.4)
    sh_f = (bx - club_side * 13.4, ty - 4.4)
    if g.ready:
        # the club heaved up over its head in both fists
        fists = [(bx + club_side * 6.0, hy - 12.0), (bx - club_side * 4.0, hy - 11.6)]
        if back:
            _oni_club(draw, (bx - club_side * 6.0, hy - 12.0), (bx + club_side * 20.0, hy - 13.0), 2.2, 4.6)
        _oni_trunk_front(draw, bx, ty, breath, back)
        _oni_loin(draw, bx, ty + 9.6, ty + 17.6, 12.4, back=back)
        _oni_mane(draw, bx, hy, hk, back=back, wild=1.0)
        for s in (-1, 1):
            _oni_horn(draw, (bx + s * 4.6 * hk, hy - 6.8 * hk), s, 1.0)
        if not back:
            _oni_face_front(draw, g, bx, hy, hk, roar=roar, glare=1.6)
        _oni_towel(draw, bx + 0.6, hy - 10.6 * hk, 4.6, tilt=-8.0, lift=1.4)
        if not back:
            _oni_club(draw, (bx - club_side * 6.0, hy - 12.0), (bx + club_side * 20.0, hy - 13.0), 2.2, 4.6)
        for s, f in ((club_side, fists[0]), (-club_side, fists[1])):
            sh_ = sh_c if s == club_side else sh_f
            _oni_arm(draw, sh_, (bx + s * 17.4, ty - 11.6), f, far=back)
            _oni_fist(draw, f[0], f[1], 0.96, far=back, knuckles=not back)
        _oni_steam(draw, [(bx - club_side * 13.0, hy - 6.0, 1.6)])
        return
    if g.strike:
        grip = (bx + club_side * 7.6, ty + 1.0)
        tip = (cx + club_side * 17.4, base - 5.0)
        if not back:
            slash(draw, bx + club_side * 2.0, ty - 2.0, 18.4, -110.0 if club_side < 0 else -70.0, -200.0 if club_side < 0 else 20.0, ONI_ARC,
                  width=3.4, rim=ONI_INK)
        _oni_trunk_front(draw, bx, ty, breath, back)
        _oni_loin(draw, bx, ty + 9.6, ty + 17.6, 12.4, flap=club_side * 1.6, back=back)
        _oni_arm(draw, sh_f, (bx - club_side * 19.0, ty + 0.4), (bx - club_side * 17.6, ty + 9.6), far=back)
        _oni_fist(draw, bx - club_side * 17.8, ty + 12.4, 1.0, far=back, knuckles=not back)
        _oni_mane(draw, bx, hy, hk, back=back, wild=1.0)
        for s in (-1, 1):
            _oni_horn(draw, (bx + s * 4.6 * hk, hy - 6.8 * hk), s, 1.0)
        if not back:
            _oni_face_front(draw, g, bx, hy, hk, roar=roar, glare=1.4)
        _oni_towel(draw, bx - 0.4, hy - 10.6 * hk, 4.6, tilt=10.0, lift=1.6)
        _oni_arm(draw, sh_c, (bx + club_side * 15.4, ty + 0.4), grip, far=back)
        _oni_club(draw, grip, tip, 2.2, 4.8)
        _oni_fist(draw, grip[0], grip[1], 1.0, far=back, knuckles=not back)
        dust(draw, tip[0] - club_side * 1.4, base - 1.0, 0.9, ONI_DUST)
        burst(draw, tip[0], base - 4.0, 3.0, ONI_ARC, points=5, rot=10.0, strength=0.9, rim=ONI_INK)
        return
    # standing or walking: the club over its right shoulder, the free arm hanging, its fist swinging against the stride
    tap = g.k(0.0, 0.8, 2.6)
    a = -step * (1.0 if club_side < 0 else -1.0)
    fist_c = (bx + club_side * 11.0, ty - 0.6 - tap * 0.3)
    club_tip = (bx + club_side * (19.6 - tap * 0.3), hy - 10.0 + tap * 0.4)
    if back:
        _oni_club(draw, (fist_c[0], fist_c[1] + 1.6), club_tip, 2.0, 4.6)
    _oni_trunk_front(draw, bx, ty, breath, back)
    _oni_loin(draw, bx, ty + 9.6, ty + 17.6, 12.4, flap=g.k(0.0, walk=step * 1.4), back=back)
    drop = 1.0 if a > 0 else (-1.4 if a < 0 else 0.0)
    _oni_arm(draw, sh_f, (bx - club_side * 18.6, ty + 2.0 + drop * 0.4), (bx - club_side * 17.6, ty + 10.4 + drop), far=back)
    _oni_fist(draw, bx - club_side * 17.8, ty + 13.2 + drop, 1.0, far=back, knuckles=not back)
    _oni_arm(draw, sh_c, (bx + club_side * 18.6, ty + 3.4), fist_c, far=back)
    _oni_mane(draw, bx, hy, hk, back=back, wild=g.k(0.0, 0.0, 0.6))
    for s in (-1, 1):
        _oni_horn(draw, (bx + s * 4.6 * hk, hy - 6.8 * hk), s, 1.0)
    if not back:
        _oni_face_front(draw, g, bx, hy, hk, roar=roar, laugh=laugh, glare=g.k(1.0, 0.9, 0.0))
    _oni_towel(draw, bx + 0.4, hy - 10.6 * hk, 4.6, tilt=g.k(-6.0, -4.0, -14.0, walk=-6.0 + step * 4.0), lift=g.k(0.0, 0.0, 1.6))
    if not back:
        _oni_club(draw, (fist_c[0], fist_c[1] + 1.6), club_tip, 2.0, 4.6)
    _oni_fist(draw, fist_c[0], fist_c[1], 0.96, far=back, knuckles=not back)
    if g.idle:
        rise = 2.0 if g.t == 2 else 0.0
        _oni_steam(draw, [(bx - club_side * 12.0, hy - 4.0 - rise, 1.6), (bx - club_side * 9.4, hy - 7.4 - rise * 1.4, 1.2),
                          (bx + 3.0, hy - 12.8 - rise * 0.5, 1.4 + rise * 0.3)])
    elif not g.walking:
        _oni_steam(draw, [(bx - club_side * 12.0, hy - 4.6, 1.4), (bx + 3.0, hy - 13.0, 1.1)], a=130)


def _oni_side(draw, g, cx, base, d):
    step = g.step
    sink = g.k(0.0, 0.4, 0.0, ready=-0.4, strike=2.0, walk=0.0 if g.passing else 1.2) - (1.0 if g.passing else 0.0)
    lean = g.k(0.0, 0.0, -1.4, ready=-2.0, strike=2.6, walk=step * 1.2)
    bx = cx - d * 0.8 + d * lean
    ty = base - 27.0 + sink
    breath = g.breath
    sw = step * 4.8

    def leg(near):
        s = (sw if near else -sw)
        lift = 2.2 if (g.walking and s > 0) else 0.0
        if g.strike:
            s = 3.4 if near else -2.8
        hipx = bx + d * (1.4 if near else -2.2)
        fx = hipx + d * s
        col = ONI if near else ONI_FAR
        mass(draw, [Limb([(hipx, ty + 14.6), (hipx + d * (s * 0.5 + 1.0), base - 8.6 - lift * 0.5), (fx, base - 3.4 - lift)], [5.4, 4.8, 4.2],
                         cap0=True)], col, sh=(1.4, 0.6), tone=ONI_DARK, hi=None, lw=1.2, line_col=ONI_INK)
        _oni_foot(draw, fx, base - 1.0, d, lift, far=not near)

    def trunk():
        shapes = [Poly(oval(bx + d * 1.4, ty, 10.6, 9.8 + breath * 0.4)), Poly(oval(bx + d * 3.0, ty + 6.4, 10.0, 7.6 + breath * 0.6)),
                  Poly(oval(bx - d * 3.4, ty - 4.6, 8.4, 6.6))]
        belly = Poly(oval(bx + d * 6.4, ty + 6.0, 6.0, 6.4 + breath * 0.5))
        mass(draw, shapes, ONI, sh=(2.2, 2.0), tone=ONI_DARK, hi=(1.2, 1.2), hi_tone=ONI_LIT, lw=1.3, line_col=ONI_INK,
             gloss=(bx - d * 5.0, ty - 8.6, 3.0, 1.2), patches=[(belly, ONI_LIT, ONI)])
        _oni_loin(draw, bx + d * 2.0, ty + 9.4, ty + 17.4, 10.6, flap=d * g.k(0.0, walk=step * 1.4, strike=1.6))

    roar = g.k(0.0, 0.0, 1.6, ready=1.6, strike=2.0)
    laugh = g.idle and g.t == 2
    tilt = g.k(0.0, 0.0, -18.0, ready=-8.0, strike=10.0, walk=step * -2.0)
    hx = bx + d * 6.6
    hy = ty - 12.8 + g.k(0.0, 0.0, -0.6, ready=-0.4, strike=2.4)
    hat = frame_at(hx, hy, d * tilt, d, 1.14)

    def head():
        (mx, my), = hat([(-2.6, -0.6)])
        _oni_mane(draw, mx, my, 1.08, d=d, wild=g.k(0.0, 0.0, 0.6, ready=1.0, strike=1.0))
        (rx, ry), = hat([(2.4, -6.6)])
        _oni_horn(draw, (rx - d * 2.4, ry + 0.4), -d, 0.9, far=True)
        _oni_head_side(draw, g, hat, d, roar=roar, laugh=laugh, glare=g.k(1.0, 0.9, 0.0, ready=1.6, strike=1.4))
        _oni_horn(draw, (rx, ry), d, 1.0)
        (tx, ty_), = hat([(-1.4, -10.4)])
        _oni_towel(draw, tx, ty_, 4.4, tilt=d * (tilt - 6.0) + g.k(0.0, ready=-6.0 * d, strike=8.0 * d), lift=g.k(0.0, 0.0, 1.6, ready=1.2, strike=1.6))

    if g.ready or g.strike:
        if g.ready:
            grip = (bx - d * 3.0, hy - 11.6)
            tip = (bx - d * 17.4, hy - 12.6)
        else:
            grip = (bx + d * 10.6, ty + 2.0)
            tip = (cx + d * 19.0, base - 5.0)
        if g.strike:
            slash(draw, bx + d * 1.0, ty - 2.0, 18.0, -140.0 if d > 0 else -40.0, 30.0 if d > 0 else -210.0, ONI_ARC, width=3.4, rim=ONI_INK)
        _oni_arm(draw, (bx + d * 2.0, ty - 6.0), (bx + d * (7.0 if g.strike else -3.0), ty - (1.0 if g.strike else 12.0)), grip, far=True)
        leg(False)
        leg(True)
        trunk()
        if g.ready:
            # the wind-up goes behind the head: the club, the near arm, then the head over them, the fist over it
            _oni_club(draw, grip, tip, 2.2, 4.6)
            _oni_arm(draw, (bx - d * 1.6, ty - 5.4), (bx - d * 4.0, ty - 12.4), grip)
            head()
            _oni_fist(draw, grip[0], grip[1], 1.0)
            return
        head()
        _oni_arm(draw, (bx - d * 1.6, ty - 5.4), (bx + d * 8.6, ty - 0.0), grip)
        if g.strike:
            _oni_club(draw, grip, tip, 2.2, 4.8)
            dust(draw, tip[0] - d * 2.0, base - 1.0, 0.8, ONI_DUST)
            burst(draw, tip[0], base - 4.0, 3.0, ONI_ARC, points=5, rot=10.0, strength=0.9, rim=ONI_INK)
        _oni_fist(draw, grip[0], grip[1], 1.0)
        return
    tap = g.k(0.0, 0.8, 2.6)
    # the free arm (the far one), swinging against the stride
    a = -sw
    _oni_arm(draw, (bx + d * 1.0, ty - 5.4), (bx + d * (2.0 + a * 0.4), ty + 3.0), (bx + d * (4.0 + a), ty + 11.0), far=True)
    _oni_fist(draw, bx + d * (4.4 + a), ty + 13.4, 0.9, far=True)
    leg(False)
    leg(True)
    trunk()
    head()
    # the club over its near shoulder, its fist before its chest
    bounce = g.k(0.0, walk=step * 1.6)
    fist = (bx + d * 6.4, ty - 4.6 - tap * 0.3 + bounce * 0.4)
    _oni_club(draw, (fist[0] + d * 0.6, fist[1] + 1.8), (bx - d * (13.4 - tap * 0.4 + bounce), hy - 12.6 + tap * 0.6 + bounce * 0.6), 2.0, 4.6)
    _oni_arm(draw, (bx - d * 1.6, ty - 5.6), (bx + d * 2.6, ty + 4.0), fist)
    _oni_fist(draw, fist[0], fist[1], 0.96)
    if g.idle:
        rise = 2.0 if g.t == 2 else 0.0
        _oni_steam(draw, [(bx - d * 7.0, ty - 10.0 - rise, 1.6), (bx - d * 5.0, hy - 12.4 - rise * 0.5, 1.3 + rise * 0.3)])
    elif not g.walking:
        _oni_steam(draw, [(bx - d * 7.0, ty - 10.6, 1.4)], a=130)


def draw_mob_oni(draw, ox, oy, direction, frame):
    d, back, base, cx, _ = _setup(ox, oy, direction, frame, bob=STILL)
    g = Gait(frame)
    if d:
        _oni_side(draw, g, cx, base, d)
    else:
        _oni_front(draw, g, cx, base, back)


MOB_SHOGUNATE_DRAW_FUNCTIONS = {
    "mob_kappa": draw_mob_kappa,
    "mob_karakasa": draw_mob_karakasa,
    "mob_tanuki": draw_mob_tanuki,
    "mob_kitsune": draw_mob_kitsune,
    "mob_oni": draw_mob_oni,
}


def main():
    for name, draw_func in MOB_SHOGUNATE_DRAW_FUNCTIONS.items():
        generate_character(name, draw_func=draw_func)
    print(f"\nGenerated {len(MOB_SHOGUNATE_DRAW_FUNCTIONS)} mob sprites.")


if __name__ == "__main__":
    main()
