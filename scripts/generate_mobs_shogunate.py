#!/usr/bin/env python3
"""The mobs of the Shogunate (plans/mmo-zones-5-shogunate.md; design/mmo.md, *Mobs*): one for each of its five
lands, five yokai, each of its own place. It is a zone added since the nine, so all five of its mobs are here,
its first (the Kappa) among them.

A mob is a character nobody plays (common/model/roster/Mobs.scala): it has a sheet as every character has, four
facings by four frames, drawn with the same kit and held to the same rules (scripts/SPRITES.md), and is read at a
glance as a creature of its ground and not as a player. The Shogunate is the far east in spring under the sky's
bright grade: jade paddies and green grass strewn pink, bamboo over pale fallen leaves, paving and moss, grey
gravel with old snow. Each of the five is made to hold on its own land's ground there:

- the Kappa, of the paddies (the zone's first), slow and heavy: squat in a wrestler's crouch, moss green, a cream
  belly, a turtle's shell with a pale rim, a yellow beak, and the dish of water on its head, its one shine; on
  jade water and green it is the darker thing. Not the Mudslinger (a frog), the Snapping Turtle (on four legs) or
  the Giant Toad;
- the Karakasa, of the blossom groves, quick: an old paper umbrella shut, oxblood red and oiled-paper tan, its
  one eye in the middle, a long tongue out, hopping on one hairy leg in a wooden sandal. Small, however it is
  shaped; on pink and green its red is the dark thing;
- the Tanuki, of the bamboo forest, quick and many: low and round, brown, a dark mask and paws, a cream belly, a
  ringed tail, a leaf on its head; on the pale fallen leaves under the bamboo. Not the Badger (grey, a white
  stripe) nor the Giant Rat;
- the Kitsune, of the shrine steps, quick, and it throws foxfire from a few cells off: a white fox sitting up,
  red marks at its eyes and brow, three tails each tipped in blue fire; white on stone and moss, so inked
  heavily. Not the Wolf or Fenrir (big, dark), nor the Jackal;
- the Oni, of the hot springs, slow and heavy: it fills the frame, red skin, two horns, tusks, a tiger's skin at
  its waist, an iron club with studs; on grey gravel and snow. Not the Citadel's Ogre (grey-green, a tree for a
  club), nor the Cyclops or the Minotaur.

None has the roster's big eye (`ms_eye`): a beast's small eye for the kappa, the tanuki and the fox, the
umbrella's one round eye, the oni's small fierce ones under its brow.

    python3 scripts/generate_mobs_shogunate.py     # -> sprites/mob_*.png for these (run from the repo's root)
    python3 scripts/generate_mobs.py               # every mob
"""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from sprite_base import (
    Ell, Limb, Poly, RRect, arc_pts, blob, cel, creature_setup as _setup, flame, generate_character, ink, leaf, lit,
    mix, shade, sparkle, stroke,
)

STILL = (0, 0, 0, 0)


# ===================================================================
# KAPPA -- the paddies' mob and the zone's first: squat in a wrestler's crouch, moss green, a cream belly, a
# turtle's shell with a pale rim, a yellow beak, the dish of water on its head
# ===================================================================

# Slow and heavy, three to a camp: it stands up to its knees in the paddies and wrestles whoever passes. Wide
# rather than tall, its arms held out to grapple, the darker thing on the paddies' jade and the grass's green;
# the dish on its head the one bright thing about it.
KAPPA = (82, 132, 70)
KAPPA_DARK = (52, 90, 52)
KAPPA_LIT = (118, 168, 90)
KAPPA_BELLY = (232, 218, 160)
KAPPA_SHELL = (120, 98, 56)
KAPPA_SCUTE = (84, 66, 40)
KAPPA_RIM = (222, 206, 150)
KAPPA_BEAK = (226, 184, 66)
KAPPA_HAIR = (36, 68, 44)
KAPPA_DISH = (216, 222, 212)
KAPPA_WATER = (122, 206, 234)
KAPPA_EYE = (252, 222, 92)


def _kappa_foot(draw, x, y, s, lift, col):
    """A webbed foot flat on the ground: three toes splayed, the web between them."""
    y -= lift
    web = Poly([(x - 3.4, y), (x - 2.2, y - 2.0), (x + 2.2, y - 2.0), (x + 3.4, y), (x + 1.8, y + 0.8), (x, y + 0.2),
                (x - 1.8, y + 0.8)])
    cel(draw, web, col, sh=(0.6, 0.0), line_color=ink(col), lw=0.7)


def _kappa_hand(draw, x, y, s, col):
    """A webbed hand held out to grapple: a palm and three fingers, the web between."""
    pts = [(x - s * 1.6, y - 1.6), (x + s * 1.2, y - 2.4), (x + s * 3.2, y - 1.6), (x + s * 3.6, y + 0.2),
           (x + s * 2.4, y + 0.6), (x + s * 2.8, y + 2.2), (x + s * 1.0, y + 2.4), (x - s * 0.2, y + 3.0),
           (x - s * 1.6, y + 1.4)]
    cel(draw, Poly(pts), col, sh=None, line_color=ink(col), lw=0.7)


def _kappa_dish(draw, x, y, w):
    """The dish on its head, its one shine: a ring of pale rim with water in it and a glint, a fringe of dark hair
    round it."""
    fringe = []
    n = 11
    for i in range(n + 1):
        a = math.pi * i / n
        r = w + (1.6 if i % 2 else 0.4)
        fringe.append((x - math.cos(a) * r, y + 1.2 + math.sin(a) * r * 0.42))
    for i in range(n, -1, -1):
        a = math.pi * i / n
        fringe.append((x - math.cos(a) * (w - 0.4), y + 0.6 + math.sin(a) * (w - 0.4) * 0.3))
    cel(draw, Poly(fringe), KAPPA_HAIR, sh=None, line_color=ink(KAPPA_HAIR), lw=0.6)
    cel(draw, Ell(x, y, w, w * 0.34), KAPPA_DISH, sh=None, line_color=ink(KAPPA_DISH), lw=0.7)
    Ell(x, y + 0.2, w * 0.76, w * 0.22).draw(draw, fill=KAPPA_WATER)
    Ell(x - w * 0.3, y, w * 0.24, w * 0.08).draw(draw, fill=(240, 252, 255))


def _kappa_side(draw, cx, base, d, frame):
    bob = (0.0, 0.7, 0.0, 0.7)[frame]

    def at(u, v):
        return (cx + d * u, base - v - bob)

    lift_near = (0.0, 2.2, 0.0, 0.0)[frame]
    lift_far = (0.0, 0.0, 0.0, 2.2)[frame]
    far = shade(KAPPA, 0.35)
    # the far leg, bent in the crouch
    cel(draw, Limb([at(-2.0, 13.0), at(3.0, 7.0), at(1.4, 1.6 + lift_far)], [3.4, 3.0, 2.4]), far, sh=None, line_color=ink(far), lw=0.75)
    _kappa_foot(draw, *at(2.4, 0.6), d, lift_far, far)
    # the shell on its back, its pale rim, its scutes
    shell = Ell(*at(-6.6, 20.0), 8.6, 10.6)
    cel(draw, shell, KAPPA_SHELL, sh=(1.4, 1.4), tone=KAPPA_SCUTE, line_color=ink(KAPPA_SHELL), lw=0.95,
        regions=[(Ell(*at(-8.4, 24.0), 3.6, 4.0), lit(KAPPA_SHELL, 0.3))])
    for (u0, v0, u1, v1) in ((-12.6, 16.0, -3.6, 18.0), (-12.4, 23.6, -3.2, 24.6), (-8.2, 11.6, -7.8, 29.4)):
        stroke(draw, [at(u0, v0), at(u1, v1)], 0.7, KAPPA_SCUTE)
    stroke(draw, arc_pts(*at(-6.6, 20.0), 8.6, 10.6, 60, 300, 14), 1.4, KAPPA_RIM)
    # the body, its belly toward where it goes
    body = [Ell(*at(0.6, 19.0), 8.6, 10.4), Ell(*at(-1.0, 12.4), 7.2, 4.6)]
    blob(draw, body, KAPPA, sh=(1.6, 1.6), tone=KAPPA_DARK, line_color=ink(KAPPA), lw=0.95,
         regions=[(Ell(*at(4.2, 17.0), 4.8, 8.0), KAPPA_BELLY)])
    # the near leg, bent
    cel(draw, Limb([at(-1.0, 13.0), at(5.0, 7.4), at(3.4, 1.8 + lift_near)], [3.8, 3.2, 2.6]), KAPPA, sh=(0.8, 0.0),
        tone=KAPPA_DARK, line_color=ink(KAPPA), lw=0.8)
    _kappa_foot(draw, *at(4.4, 0.6), d, lift_near, KAPPA)
    # the head, out ahead, its beak, its eye, the dish on top
    hx, hy = at(5.4, 32.0)
    cel(draw, Ell(hx, hy, 6.6, 6.0), KAPPA, sh=(1.0, 1.0), tone=KAPPA_DARK, line_color=ink(KAPPA), lw=0.9,
        regions=[(Ell(hx - d * 1.6, hy - 2.6, 3.0, 1.8), KAPPA_LIT)])
    beak = Poly([at(9.4, 33.0), at(14.6, 31.4), at(14.0, 29.4), at(9.6, 28.2)])
    cel(draw, beak, KAPPA_BEAK, sh=(0.0, 0.6), line_color=ink(KAPPA_BEAK), lw=0.75)
    stroke(draw, [at(9.8, 30.6), at(14.2, 30.4)], 0.6, shade(KAPPA_BEAK, 0.9))
    ex, ey = at(7.6, 34.0)
    Ell(ex, ey, 1.4, 1.3).draw(draw, fill=KAPPA_EYE)
    Ell(ex + d * 0.3, ey, 0.5, 1.1).draw(draw, fill=(30, 30, 24))
    _kappa_dish(draw, *at(4.6, 38.6), 4.8)
    # the near arm, held out ahead to grapple
    arm = [at(1.4, 24.0), at(7.4, 20.6), at(12.6, 22.8)]
    cel(draw, Limb(arm, [3.0, 2.6, 2.2]), KAPPA, sh=(0.6, 0.0), tone=KAPPA_DARK, line_color=ink(KAPPA), lw=0.8)
    _kappa_hand(draw, *at(13.6, 22.8), d, KAPPA)


def draw_mob_kappa(draw, ox, oy, direction, frame):
    d, back, base, cx, ph = _setup(ox, oy, direction, frame, bob=STILL)
    if d:
        _kappa_side(draw, cx, base, d, frame)
        return
    bob = (0.0, 0.7, 0.0, 0.7)[frame]
    sway = (0.0, 0.8, 0.0, -0.8)[frame]

    def at(u, v):
        return (cx + u + sway * v / 30.0, base - v - bob)

    step = (0, 1, 0, -1)[frame]
    # the legs, wide apart and bent: the wrestler's crouch
    for s in (-1, 1):
        lift = 2.2 if step * s > 0 else 0.0
        cel(draw, Limb([at(s * 5.4, 13.0), at(s * 11.6, 7.6), at(s * 10.4, 1.8 + lift)], [4.0, 3.4, 2.8]), KAPPA,
            sh=(0.8, 0.0), tone=KAPPA_DARK, line_color=ink(KAPPA), lw=0.85)
        _kappa_foot(draw, *at(s * 10.8, 0.6), s, lift, KAPPA)
    # the shell, its pale rim showing round the body's sides (from behind: the shell is what is seen)
    if back:
        cel(draw, Ell(*at(0.0, 19.6), 12.6, 11.6), KAPPA_SHELL, sh=(1.6, 1.6), tone=KAPPA_SCUTE, line_color=ink(KAPPA_SHELL),
            lw=1.0, regions=[(Ell(*at(-3.0, 24.0), 4.0, 3.0), lit(KAPPA_SHELL, 0.3))])
        stroke(draw, arc_pts(*at(0.0, 19.6), 12.6, 11.6, 0, 360, 24), 1.5, KAPPA_RIM)
        cx0, cy0 = at(0.0, 19.6)
        hexes = [(0.0, -5.6), (-6.0, -2.4), (6.0, -2.4), (-6.0, 4.0), (6.0, 4.0), (0.0, 6.6), (0.0, 0.6)]
        for (dx, dy) in hexes:
            pts = [(cx0 + dx + 3.0 * math.cos(math.radians(a)), cy0 + dy + 2.6 * math.sin(math.radians(a))) for a in range(0, 361, 60)]
            stroke(draw, pts, 0.7, KAPPA_SCUTE)
    else:
        cel(draw, Ell(*at(0.0, 20.6), 13.0, 11.0), KAPPA_SHELL, sh=None, line_color=ink(KAPPA_SHELL), lw=0.95)
        stroke(draw, arc_pts(*at(0.0, 20.6), 13.0, 11.0, 150, 390, 18), 1.4, KAPPA_RIM)
        body = [Ell(*at(0.0, 18.4), 10.6, 10.0), Ell(*at(0.0, 12.8), 9.4, 5.0)]
        blob(draw, body, KAPPA, sh=(1.8, 1.8), tone=KAPPA_DARK, line_color=ink(KAPPA), lw=1.0,
             regions=[(Ell(*at(0.0, 16.6), 6.8, 7.4), KAPPA_BELLY)])
        for v in (13.0, 16.6, 20.2):
            stroke(draw, [at(-4.6, v), at(4.6, v)], 0.6, shade(KAPPA_BELLY, 0.5))
    # the arms, held out wide to grapple, the elbows bent
    for s in (-1, 1):
        arm = [at(s * 8.6, 24.0), at(s * 15.4, 21.0), at(s * 16.6, 15.2)]
        cel(draw, Limb(arm, [3.2, 2.8, 2.4]), KAPPA, sh=(0.6, 0.0), tone=KAPPA_DARK, line_color=ink(KAPPA), lw=0.85)
        _kappa_hand(draw, *at(s * 16.4, 13.6), s, KAPPA)
    # the head on its short neck: from behind, the green back of it and the hair round the dish
    hx, hy = at(0.0, 32.0)
    cel(draw, Ell(hx, hy, 7.0, 6.2), KAPPA, sh=(1.0, 1.0), tone=KAPPA_DARK, line_color=ink(KAPPA), lw=0.95,
        regions=[(Ell(hx - 2.4, hy - 2.8, 3.2, 1.8), KAPPA_LIT)])
    if not back:
        beak = Poly([at(-3.4, 31.0), at(3.4, 31.0), at(2.6, 27.0), at(0.0, 25.8), at(-2.6, 27.0)])
        cel(draw, beak, KAPPA_BEAK, sh=(0.4, 0.6), line_color=ink(KAPPA_BEAK), lw=0.75)
        stroke(draw, [at(-2.8, 28.8), at(2.8, 28.8)], 0.6, shade(KAPPA_BEAK, 0.9))
        for s in (-1, 1):
            ex, ey = at(s * 3.2, 34.0)
            Ell(ex, ey, 1.4, 1.3).draw(draw, fill=KAPPA_EYE)
            Ell(ex, ey, 0.5, 1.1).draw(draw, fill=(30, 30, 24))
    _kappa_dish(draw, *at(0.0, 38.6), 5.2)


# ===================================================================
# KARAKASA -- the blossom groves' mob: an old paper umbrella shut, standing on one leg in a wooden sandal, its one
# eye, a long tongue out; oxblood red and oiled-paper tan
# ===================================================================

# Quick, four to a camp, hopping after whoever comes. Small, as a quick mob is, however tall an umbrella is: its
# red is the dark thing among the groves' pink and green, the tan of its oiled paper banded across it, its
# tongue a brighter red.
KASA = (150, 42, 46)
KASA_DARK = (104, 26, 34)
KASA_LIT = (190, 74, 70)
KASA_PAPER = (222, 186, 124)
KASA_TONGUE = (236, 96, 112)
KASA_LEG = (226, 178, 138)
KASA_HAIR = (62, 40, 34)
KASA_GETA = (150, 110, 70)
KASA_EYE = (252, 248, 236)


def _kasa_canopy(at, sway):
    """The shut umbrella, folded: narrow at its tip, swelling where the folds bunch, gathered at its foot."""
    return Poly([at(0.0 + sway, 37.0), at(2.4 + sway * 0.9, 33.0), at(5.6 + sway * 0.6, 24.0), at(6.6 + sway * 0.4, 18.0),
                 at(5.4, 13.0), at(2.4, 10.4), at(-2.4, 10.4), at(-5.4, 13.0), at(-6.6 + sway * 0.4, 18.0),
                 at(-5.6 + sway * 0.6, 24.0), at(-2.4 + sway * 0.9, 33.0)])


def _kasa_body(draw, at, sway, face, d):
    cel(draw, _kasa_canopy(at, sway), KASA, sh=(1.6, 1.0), tone=KASA_DARK, line_color=ink(KASA), lw=1.0,
        regions=[(Poly([at(-2.0 + sway * 0.8, 31.0), at(-0.4 + sway * 0.8, 33.4), at(-3.4 + sway * 0.6, 22.0),
                        at(-4.4 + sway * 0.5, 19.0)]), KASA_LIT)])
    # the folds: ribs down it, and the bands of tan paper round it
    for (u0, u1) in ((-3.2, -1.6), (0.0, 0.0), (3.2, 1.6)):
        stroke(draw, [at(u0 * 0.5 + sway * 0.9, 33.0), at(u0 + sway * 0.4, 18.0), at(u1, 11.0)], 0.6, KASA_DARK)
    for (v, w) in ((28.0, 4.0), (16.0, 6.2)):
        stroke(draw, [at(-w + sway * 0.5, v), at(w + sway * 0.5, v)], 1.5, KASA_PAPER)
    # its tip, a knob of bamboo
    cel(draw, Ell(*at(sway * 1.0, 38.0), 1.2, 1.4), KASA_PAPER, sh=None, line_color=ink(KASA_PAPER), lw=0.6)
    if face:
        # its one eye in the middle, round, and its mouth a slit with the tongue lolling out of it
        ex, ey = at(sway * 0.6 + d * 1.6, 24.0)
        cel(draw, Ell(ex, ey, 2.6, 2.8), KASA_EYE, sh=None, line_color=(40, 16, 20), lw=0.7)
        Ell(ex + d * 0.6, ey + 0.3, 1.1, 1.5).draw(draw, fill=(34, 18, 22))
        Ell(ex - 0.7, ey - 0.8, 0.45, 0.45).draw(draw, fill=(255, 255, 255))
        mx, my = at(sway * 0.5 + d * 1.6, 19.6)
        stroke(draw, [(mx - 2.6, my), (mx + 2.6, my - 0.2)], 0.8, (40, 14, 18))
        tongue = Limb([(mx + d * 0.6, my + 0.2), (mx + d * 1.8, my + 3.6), (mx + d * 1.2, my + 6.4), (mx + d * 2.4, my + 8.4)],
                      [2.4, 2.2, 1.9, 1.4], cap=True)
        cel(draw, tongue, KASA_TONGUE, sh=None, line_color=ink(KASA_TONGUE), lw=0.7)


def _kasa_leg(draw, at, hop, bend):
    """Its one leg, hairy, out of the umbrella's foot, in a wooden sandal on two teeth."""
    knee = at(0.6 + bend, 6.0 + hop * 0.5)
    foot = at(0.0, 1.6 + hop)
    cel(draw, Limb([at(0.0, 10.6), knee, foot], [2.0, 1.8, 1.5], cap=True), KASA_LEG, sh=(0.5, 0.0),
        line_color=ink(KASA_LEG), lw=0.7)
    for v in (8.6, 6.0):
        x, y = at(0.6 + bend * 0.6, v + hop * 0.4)
        stroke(draw, [(x - 1.2, y), (x - 1.8, y - 0.8)], 0.5, KASA_HAIR)
    gx, gy = foot
    cel(draw, RRect(gx - 3.0, gy + 0.2, gx + 3.0, gy + 1.4, 0.4), KASA_GETA, sh=None, line_color=ink(KASA_GETA), lw=0.6)
    for k in (-1.6, 1.6):
        cel(draw, RRect(gx + k - 0.5, gy + 1.4, gx + k + 0.5, gy + 2.6, 0.2), shade(KASA_GETA, 0.4), sh=None,
            line_color=ink(KASA_GETA), lw=0.5)
    stroke(draw, [(gx - 1.0, gy + 0.2), (gx, gy - 1.2), (gx + 1.0, gy + 0.2)], 0.6, (200, 40, 40))


def draw_mob_karakasa(draw, ox, oy, direction, frame):
    d, back, base, cx, ph = _setup(ox, oy, direction, frame, bob=STILL)
    # it hops: up off its foot, the umbrella leaning the way it goes, and down again (frames 0 and 2 one picture)
    hop = (0.0, 3.2, 0.0, 1.4)[frame]
    lean = (0.0, 1.6, 0.0, 0.8)[frame] * (d if d else 1)
    bend = (0.0, -1.4, 0.0, 0.6)[frame] * (d if d else 1)
    K = 1.12

    def at(u, v):
        return (cx + u * K, base - 2.6 - v * K)

    def high(u, v):
        return at(u, v + hop)

    # (the leg goes up with it: off the ground in the hop, its knee bending to push off and to land)
    _kasa_leg(draw, high, 0.0, bend)
    _kasa_body(draw, high, lean, not back, d)


# ===================================================================
# TANUKI -- the bamboo forest's mob: low and round, brown, a dark mask and paws, a cream belly, a ringed tail, a leaf
# on its head
# ===================================================================

# Quick, five to a camp: there is never one. Drawn bigger than a tanuki is, as the Crow and the Dart Frog are: a
# tanuki's size is a brown spot from a screen away. Brown on the bamboo's pale fallen leaves, its mask and paws
# near black, its belly cream, the leaf on its head the green of the bamboo.
TANUKI = (152, 106, 66)
TANUKI_DARK = (106, 72, 46)
TANUKI_LIT = (190, 146, 98)
TANUKI_MASK = (56, 42, 36)
TANUKI_BELLY = (236, 218, 176)
TANUKI_LEAF = (104, 168, 66)
TANUKI_EYE = (250, 236, 200)
TANUKI_K = 1.22


def _tanuki_leaf(draw, x, y, k, tilt=0.0):
    leaf(draw, x - 2.6 * k, y + 0.6 * k, -60 + tilt, 6.0 * k, 3.4 * k, TANUKI_LEAF, vein=True)


def _tanuki_tail(draw, at, k, sway):
    """Its tail: thick and bushy, ringed dark."""
    pts = [at(-8.6, 9.0), at(-12.4, 11.0 + sway), at(-14.6, 14.4 + sway * 1.4)]
    cel(draw, Limb(pts, [3.4 * k, 3.6 * k, 2.8 * k], cap=True), TANUKI, sh=(0.6, 0.6), tone=TANUKI_DARK,
        line_color=ink(TANUKI_DARK), lw=0.8)
    for t in (0.35, 0.7):
        (x0, y0), (x1, y1) = pts[0], pts[2]
        x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
        stroke(draw, [(x - 2.4 * k, y + 1.4 * k), (x + 2.4 * k, y - 1.4 * k)], 1.2 * k, TANUKI_MASK)


def _tanuki_side(draw, cx, base, d, frame):
    K = TANUKI_K
    bob = (0.0, 0.8, 0.0, 0.8)[frame]

    def at(u, v):
        return (cx + d * u * K, base - (v + bob) * K)

    a = (0.0, 1.8, 0.0, -1.8)[frame]
    far = TANUKI_MASK
    for (u, s) in ((-5.4, 1), (4.6, -1)):
        cel(draw, Limb([at(u, 5.0), at(u + s * a * 0.5, 1.4 + (1.4 if s * a > 0 else 0.0))], [1.6 * K, 1.3 * K]), far,
            sh=None, line_color=ink(far), lw=0.6)
    _tanuki_tail(draw, at, K, (0.0, 0.8, 0.0, -0.8)[frame])
    body = [Ell(*at(0.0, 8.6), 9.4 * K, 6.4 * K)]
    blob(draw, body, TANUKI, sh=(1.2, 1.2), tone=TANUKI_DARK, line_color=ink(TANUKI_DARK), lw=0.9,
         regions=[(Ell(*at(1.6, 5.6), 6.0 * K, 2.6 * K), TANUKI_BELLY), (Ell(*at(-2.0, 12.4), 4.6 * K, 1.8 * K), TANUKI_LIT)])
    # the head, ahead: round, the dark mask over its eyes, a pale muzzle, small round ears, the leaf on top
    hx, hy = at(8.8, 11.6)
    cel(draw, Ell(hx, hy, 4.6 * K, 4.2 * K), TANUKI, sh=(0.6, 0.6), tone=TANUKI_DARK, line_color=ink(TANUKI_DARK), lw=0.85)
    cel(draw, Ell(*at(9.6, 16.0), 1.6 * K, 1.4 * K), TANUKI_DARK, sh=None, line_color=ink(TANUKI_DARK), lw=0.6)
    mask = Poly([at(6.4, 13.6), at(10.6, 13.4), at(12.4, 11.6), at(10.2, 10.4), at(6.8, 11.0)])
    cel(draw, mask, TANUKI_MASK, sh=None, line=False)
    cel(draw, Ell(*at(12.4, 10.0), 2.2 * K, 1.6 * K), TANUKI_BELLY, sh=None, line_color=ink(TANUKI_DARK), lw=0.6)
    Ell(*at(14.0, 10.4), 0.8 * K, 0.6 * K).draw(draw, fill=TANUKI_MASK)
    ex, ey = at(9.8, 12.4)
    Ell(ex, ey, 0.8 * K, 0.8 * K).draw(draw, fill=TANUKI_EYE)
    Ell(ex + d * 0.2, ey, 0.4 * K, 0.6 * K).draw(draw, fill=(26, 20, 18))
    _tanuki_leaf(draw, *at(8.6, 16.6), K, tilt=20 * d)
    for (u, s) in ((-6.0, -1), (4.0, 1)):
        cel(draw, Limb([at(u, 5.0), at(u + s * a * 0.5, 1.4 + (1.4 if s * a > 0 else 0.0))], [1.8 * K, 1.5 * K]), TANUKI_MASK,
            sh=None, line_color=ink(TANUKI_MASK), lw=0.6)


def draw_mob_tanuki(draw, ox, oy, direction, frame):
    d, back, base, cx, ph = _setup(ox, oy, direction, frame, bob=STILL)
    if d:
        _tanuki_side(draw, cx, base, d, frame)
        return
    K = TANUKI_K
    bob = (0.0, 0.8, 0.0, 0.8)[frame]

    def at(u, v):
        return (cx + u * K, base - (v + bob) * K)

    step = (0, 1, 0, -1)[frame]
    for s in (-1, 1):
        lift = 1.4 if step * s > 0 else 0.0
        cel(draw, Limb([at(s * 4.4, 5.0), at(s * 4.6, 1.4 + lift)], [1.9 * K, 1.6 * K]), TANUKI_MASK, sh=None,
            line_color=ink(TANUKI_MASK), lw=0.6)
    body = [Ell(*at(0.0, 8.8), 8.0 * K, 6.8 * K)]
    blob(draw, body, TANUKI, sh=(1.2, 1.2), tone=TANUKI_DARK, line_color=ink(TANUKI_DARK), lw=0.9,
         regions=([] if back else [(Ell(*at(0.0, 7.0), 4.8 * K, 4.4 * K), TANUKI_BELLY)]) +
         [(Ell(*at(-2.4, 12.8), 3.6 * K, 1.6 * K), TANUKI_LIT)])
    hx, hy = at(0.0, 15.6)
    for s in (-1, 1):
        cel(draw, Ell(*at(s * 3.6, 19.4), 1.8 * K, 1.6 * K), TANUKI_DARK, sh=None, line_color=ink(TANUKI_DARK), lw=0.6)
    cel(draw, Ell(hx, hy, 5.0 * K, 4.4 * K), TANUKI, sh=(0.6, 0.6), tone=TANUKI_DARK, line_color=ink(TANUKI_DARK), lw=0.85)
    if not back:
        for s in (-1, 1):
            mask = Poly([at(s * 0.8, 16.4), at(s * 4.6, 17.2), at(s * 5.0, 14.6), at(s * 2.6, 13.6), at(s * 0.8, 14.4)])
            cel(draw, mask, TANUKI_MASK, sh=None, line=False)
            ex, ey = at(s * 2.4, 15.4)
            Ell(ex, ey, 0.8 * K, 0.8 * K).draw(draw, fill=TANUKI_EYE)
            Ell(ex, ey, 0.4 * K, 0.6 * K).draw(draw, fill=(26, 20, 18))
        cel(draw, Ell(*at(0.0, 13.2), 2.2 * K, 1.6 * K), TANUKI_BELLY, sh=None, line_color=ink(TANUKI_DARK), lw=0.6)
        Ell(*at(0.0, 13.8), 0.9 * K, 0.6 * K).draw(draw, fill=TANUKI_MASK)
    if back:
        # its tail toward us, hanging from its rump and curling out at the foot, ringed dark
        sw = (0.0, 0.8, 0.0, -0.8)[frame]
        pts = [at(0.0, 7.6), at(1.6 + sw, 4.0), at(4.4 + sw, 2.6)]
        cel(draw, Limb(pts, [3.2 * K, 3.4 * K, 2.6 * K], cap=True), TANUKI, sh=(0.6, 0.6), tone=TANUKI_DARK,
            line_color=ink(TANUKI_DARK), lw=0.8)
        for t in (0.4, 0.78):
            (x0, y0), (x1, y1) = pts[0], pts[2]
            x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
            stroke(draw, [(x - 1.6 * K, y - 2.2 * K), (x + 1.6 * K, y + 2.0 * K)], 1.2 * K, TANUKI_MASK)
    _tanuki_leaf(draw, *at(0.6, 20.0), K)


# ===================================================================
# KITSUNE -- the shrine steps' mob: a white fox sitting up, red marks at its eyes and brow, three tails each tipped
# in blue fire
# ===================================================================

# Quick, four to a camp, and it throws foxfire from a few cells off (its blow is the fen's ghost light, drawn in
# its tails' blue: GLProjectileRenderers). White on the steps' pale stone and moss, so inked heavily in a cool
# grey; its marks and the insides of its ears red, its fire blue with a white heart.
FOX = (248, 246, 242)
FOX_SHADE = (190, 196, 214)
FOX_INK = (92, 96, 124)
FOX_RED = (214, 46, 54)
FOX_FIRE = ((70, 138, 255), (124, 196, 255), (232, 246, 255))
FOX_EYE = (196, 40, 40)


def _fox_tail(draw, root, tip, k, sway, bend=1.0):
    """A great white tail from its root out to its tip, curving as a brush does, thick in its middle and narrowing to
    its tip, which is a tongue of blue fire."""
    (x0, y0), (x1, y1) = root, tip
    x1 += sway
    dx, dy = x1 - x0, y1 - y0
    n = math.hypot(dx, dy) or 1.0
    px, py = -dy / n, dx / n
    pts = []
    for t in (0.0, 0.25, 0.5, 0.75, 1.0):
        bulge = math.sin(math.pi * t) * 3.4 * bend
        pts.append((x0 + dx * t + px * bulge, y0 + dy * t + py * bulge))
    cel(draw, Limb(pts, [2.4 * k, 4.6 * k, 5.4 * k, 4.4 * k, 2.2 * k], cap=True), FOX, sh=(0.8, 0.8), tone=FOX_SHADE,
        line_color=FOX_INK, lw=1.0, regions=[(Limb(pts[1:4], [1.2 * k, 1.6 * k, 1.0 * k]), (255, 255, 255))])
    flame(draw, x1, y1 + 1.4, 5.0 * k, 7.0 * k, colors=FOX_FIRE, sway=sway * 0.05)


def _fox_head(draw, hx, hy, d, back):
    """A fox's head: pointed ears red inside, a long muzzle, small slanted eyes with red marks over them."""
    for s in (-1, 1):
        if d and s == d:
            continue
        ear = Poly([(hx + s * 1.4 - d * 1.0, hy - 3.6), (hx + s * 4.6 - d * 1.6, hy - 10.6), (hx + s * 5.4 - d * 1.0, hy - 2.4)])
        cel(draw, ear, FOX, sh=None, line_color=FOX_INK, lw=0.9)
        if not back:
            Poly([(hx + s * 2.6 - d * 1.0, hy - 3.6), (hx + s * 4.6 - d * 1.6, hy - 8.4), (hx + s * 4.8 - d * 1.0, hy - 3.2)]).draw(
                draw, fill=FOX_RED)
    if d:
        head = [Ell(hx, hy, 4.6, 4.0), Poly([(hx + d * 2.4, hy - 2.0), (hx + d * 9.0, hy + 0.8), (hx + d * 8.6, hy + 2.0),
                                            (hx + d * 2.0, hy + 3.2)])]
        blob(draw, head, FOX, sh=(0.6, 0.6), tone=FOX_SHADE, line_color=FOX_INK, lw=1.0)
        Ell(hx + d * 8.8, hy + 1.0, 0.9, 0.8).draw(draw, fill=(40, 34, 40))
        ex, ey = hx + d * 2.4, hy - 0.8
        stroke(draw, [(ex - d * 1.4, ey + 0.4), (ex + d * 1.4, ey - 0.4)], 1.0, (40, 30, 36))
        stroke(draw, [(ex - d * 1.6, ey - 1.6), (ex + d * 1.8, ey - 2.8)], 1.1, FOX_RED)
        stroke(draw, [(ex + d * 1.6, ey + 0.2), (ex + d * 3.6, ey + 0.6)], 0.9, FOX_RED)
        return
    head = [Ell(hx, hy, 5.8, 4.8), Poly([(hx - 2.6, hy + 1.0), (hx + 2.6, hy + 1.0), (hx, hy + 6.0)])]
    blob(draw, head, FOX, sh=(0.6, 0.6), tone=FOX_SHADE, line_color=FOX_INK, lw=1.0)
    if back:
        return
    Ell(hx, hy + 5.0, 0.9, 0.8).draw(draw, fill=(40, 34, 40))
    for s in (-1, 1):
        ex, ey = hx + s * 2.2, hy - 0.2
        stroke(draw, [(ex - s * 1.2, ey + 0.4), (ex + s * 1.3, ey - 0.6)], 1.0, (40, 30, 36))
        stroke(draw, [(ex + s * 0.4, ey - 1.6), (ex + s * 1.8, ey - 2.8)], 1.1, FOX_RED)
        stroke(draw, [(ex + s * 1.6, ey + 0.4), (ex + s * 3.0, ey + 1.0)], 0.9, FOX_RED)
    stroke(draw, [(hx, hy - 4.2), (hx, hy - 2.0)], 1.2, FOX_RED)


def draw_mob_kitsune(draw, ox, oy, direction, frame):
    d, back, base, cx, ph = _setup(ox, oy, direction, frame, bob=STILL)
    # it sits up; going, it lifts a forepaw and its tails sway (frames 0 and 2 one sitting picture)
    paw = (0.0, 1.8, 0.0, 1.8)[frame]
    sway = (0.0, 1.4, 0.0, -1.4)[frame]

    def at(u, v):
        return (cx + (d * u if d else u), base - v)

    # the three tails, fanned out behind it, curving, their tips alight: (root, tip, which way each bends)
    if d:
        tails = (((-5.0, 6.0), (-16.6, 16.0), -1.0), ((-5.4, 7.0), (-15.0, 27.0), -1.0), ((-4.6, 7.4), (-7.4, 33.4), -0.6))
    else:
        tails = (((-2.0, 6.0), (-15.6, 17.4), 1.0), ((2.0, 6.0), (15.6, 17.4), -1.0), ((-1.0, 7.0), (-9.8, 31.0), 1.0))
    if not back:
        for (root, tip, bend) in tails:
            _fox_tail(draw, at(*root), at(*tip), 1.0, sway, bend * (d if d else 1))
    if d:
        # sitting, seen from the side: the haunch, the chest, the forelegs straight down
        body = [Ell(*at(-2.6, 8.4), 7.4, 7.2), Ell(*at(2.2, 15.6), 5.2, 7.6)]
        blob(draw, body, FOX, sh=(1.0, 1.0), tone=FOX_SHADE, line_color=FOX_INK, lw=1.1,
             regions=[(Ell(*at(5.0, 14.0), 2.2, 4.4), (255, 255, 255))])
        for (u, lift) in ((2.8, paw), (4.8, 0.0)):
            cel(draw, Limb([at(u, 13.0), at(u + 0.4, 1.2 + lift)], [1.9, 1.5], cap=True), FOX, sh=(0.4, 0.0),
                tone=FOX_SHADE, line_color=FOX_INK, lw=0.9)
        cel(draw, Ell(*at(-5.4, 1.6), 3.8, 1.5), FOX, sh=None, tone=FOX_SHADE, line_color=FOX_INK, lw=0.9)
        _fox_head(draw, *at(3.6, 25.4), d, False)
        return
    body = [Ell(*at(0.0, 8.6), 8.0, 7.2), Ell(*at(0.0, 15.8), 5.8, 7.6)]
    blob(draw, body, FOX, sh=(1.0, 1.0), tone=FOX_SHADE, line_color=FOX_INK, lw=1.1,
         regions=[] if back else [(Ell(*at(0.0, 14.4), 3.2, 5.0), (255, 255, 255))])
    if not back:
        for s in (-1, 1):
            lift = paw if s == 1 else 0.0
            cel(draw, Limb([at(s * 2.6, 13.0), at(s * 2.8, 1.2 + lift)], [1.9, 1.5], cap=True), FOX, sh=(0.4, 0.0),
                tone=FOX_SHADE, line_color=FOX_INK, lw=0.9)
    _fox_head(draw, *at(0.0, 25.0), 0, back)
    if back:
        for (root, tip, bend) in tails:
            _fox_tail(draw, at(*root), at(*tip), 1.0, sway, bend)


# ===================================================================
# ONI -- the hot springs' mob: it fills the frame, red skin, two horns, tusks, a tiger's skin at its waist, an
# iron club with studs
# ===================================================================

# Slow and heavy, two to a camp: it has been in the hot spring a week and means to stay. The widest and tallest
# a tile allows, red on the springs' grey gravel and white snow; its hair and brows near black, its horns and
# tusks bone, the tiger's skin gold and black, its club dark iron studded pale.
ONI = (206, 64, 52)
ONI_DARK = (146, 38, 34)
ONI_LIT = (236, 108, 86)
ONI_HAIR = (42, 32, 36)
ONI_BONE = (240, 230, 196)
ONI_TIGER = (238, 170, 56)
ONI_STRIPE = (44, 34, 30)
ONI_IRON = (82, 86, 100)
ONI_STUD = (188, 192, 204)
ONI_EYE = (255, 226, 96)


def _oni_club(draw, x0, y0, x1, y1):
    """Its iron club: a bar thickening toward its end, studs along it."""
    cel(draw, Limb([(x0, y0), (x1, y1)], [2.2, 4.4], cap=True, cap0=True), ONI_IRON, sh=(0.8, 0.8), line_color=ink(ONI_IRON),
        lw=0.9, regions=[(Limb([(x0 + (x1 - x0) * 0.3, y0 + (y1 - y0) * 0.3 - 0.8), (x1, y1 - 1.6)], [0.6, 1.2]), lit(ONI_IRON, 0.5))])
    for t in (0.45, 0.62, 0.79, 0.95):
        x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
        for k in (-1, 1):
            nx, ny = -(y1 - y0), (x1 - x0)
            n = math.hypot(nx, ny) or 1.0
            px, py = x + k * nx / n * (1.6 + 2.0 * t), y + k * ny / n * (1.6 + 2.0 * t)
            cel(draw, Ell(px, py, 0.9, 0.9), ONI_STUD, sh=None, line_color=ink(ONI_STUD), lw=0.5)


def _oni_skirt(draw, at, w):
    """The tiger's skin at its waist: gold, black stripes, ragged at its hem."""
    hem = [at(-w, 14.0)]
    for i in range(7):
        u = -w + (2 * w) * (i + 0.5) / 7.0
        hem.append(at(u, 9.6 if i % 2 else 11.4))
    hem.append(at(w, 14.0))
    pts = [at(-w + 0.6, 19.4), at(w - 0.6, 19.4)] + hem[::-1]
    cel(draw, Poly(pts), ONI_TIGER, sh=(1.0, 0.6), line_color=ink(ONI_TIGER), lw=0.85)
    for u in (-w * 0.6, -w * 0.15, w * 0.3, w * 0.7):
        stroke(draw, [at(u - 0.8, 18.6), at(u + 0.4, 15.4), at(u - 0.4, 12.4)], 1.1, ONI_STRIPE)


def _oni_head(draw, hx, hy, d, back):
    """Its head: broad, wild black hair, two horns of bone, small fierce eyes under a heavy brow, tusks up out of its
    jaw."""
    for s in (-1, 1):
        if d and s == -d:
            hxh = hx - d * 2.0
        else:
            hxh = hx + (s * 3.4 if not d else d * 1.0)
        horn = Limb([(hxh, hy - 5.0), (hxh + (s if not d else -d) * 1.6, hy - 9.6), (hxh + (s if not d else -d) * 0.8, hy - 12.6)],
                    [2.0, 1.4, 0.4], cap=False)
        cel(draw, horn, ONI_BONE, sh=(0.4, 0.0), line_color=ink(ONI_BONE), lw=0.8)
        if d:
            break
    hair = [Ell(hx - d * 1.2, hy - 2.4, 7.0, 5.0)]
    for i in range(7):
        a = math.radians(200 + i * 23)
        hair.append(Ell(hx - d * 1.2 + math.cos(a) * 6.4, hy - 2.4 + math.sin(a) * 4.6, 2.2, 2.0))
    blob(draw, hair, ONI_HAIR, sh=(0.6, 0.6), line_color=ink(ONI_HAIR), lw=0.8)
    if back:
        return
    face = Ell(hx + d * 1.4, hy + 0.6, 5.6 if not d else 5.0, 5.4)
    cel(draw, face, ONI, sh=(0.8, 0.8), tone=ONI_DARK, line_color=ink(ONI), lw=0.9,
        regions=[(Ell(hx + d * 1.4 - 1.6, hy - 1.8, 2.4, 1.4), ONI_LIT)])
    if d:
        ex, ey = hx + d * 3.6, hy - 0.4
        stroke(draw, [(ex - d * 2.4, ey - 1.2), (ex + d * 1.6, ey - 0.2)], 1.4, ONI_HAIR)
        Ell(ex, ey + 0.4, 1.0, 0.8).draw(draw, fill=ONI_EYE)
        Ell(ex + d * 0.3, ey + 0.4, 0.4, 0.6).draw(draw, fill=(30, 20, 20))
        stroke(draw, [(hx + d * 2.0, hy + 3.6), (hx + d * 6.0, hy + 3.2)], 0.9, (80, 20, 24))
        cel(draw, Poly([(hx + d * 4.6, hy + 3.6), (hx + d * 5.6, hy + 0.8), (hx + d * 6.0, hy + 3.4)]), ONI_BONE, sh=None,
            line_color=ink(ONI_BONE), lw=0.5)
        return
    for s in (-1, 1):
        ex, ey = hx + s * 2.2, hy - 0.2
        stroke(draw, [(ex - s * 1.8, ey - 2.4), (ex + s * 1.6, ey - 1.0)], 1.5, ONI_HAIR)
        Ell(ex, ey + 0.4, 1.1, 0.8).draw(draw, fill=ONI_EYE)
        Ell(ex, ey + 0.4, 0.45, 0.65).draw(draw, fill=(30, 20, 20))
    Ell(hx, hy + 1.8, 1.2, 0.8).draw(draw, fill=ONI_DARK)
    stroke(draw, [(hx - 2.6, hy + 3.8), (hx + 2.6, hy + 3.8)], 0.9, (80, 20, 24))
    for s in (-1, 1):
        cel(draw, Poly([(hx + s * 1.6, hy + 3.8), (hx + s * 2.2, hy + 1.2), (hx + s * 2.8, hy + 3.8)]), ONI_BONE, sh=None,
            line_color=ink(ONI_BONE), lw=0.5)


def draw_mob_oni(draw, ox, oy, direction, frame):
    d, back, base, cx, ph = _setup(ox, oy, direction, frame, bob=STILL)
    bob = (0.0, 0.8, 0.0, 0.8)[frame]
    step = (0, 1, 0, -1)[frame]

    def at(u, v):
        return (cx + (d * u if d else u), base - v - bob)

    if d:
        lift_near, lift_far = (0.0, 2.4, 0.0, 0.0)[frame], (0.0, 0.0, 0.0, 2.4)[frame]
        far = shade(ONI, 0.4)
        cel(draw, Limb([at(-2.0, 16.0), at(-2.4, 8.0), at(-2.2, 3.6 + lift_far)], [4.2, 3.6, 3.2]), far, sh=None,
            line_color=ink(far), lw=0.85)
        cel(draw, Ell(*at(-1.4, 1.4 + lift_far), 3.2, 1.4), shade(far, 0.4), sh=None, line_color=ink(far), lw=0.7)
        # the club, held down behind it, its head on the ground's side
        _oni_club(draw, *at(-3.0, 23.0), *at(-12.6, 8.0))
        body = [Ell(*at(0.0, 27.0), 9.0, 11.0), Ell(*at(1.4, 19.4), 7.4, 6.0)]
        blob(draw, body, ONI, sh=(1.8, 1.8), tone=ONI_DARK, line_color=ink(ONI), lw=1.0,
             regions=[(Ell(*at(3.4, 28.0), 3.6, 4.6), ONI_LIT)])
        _oni_skirt(draw, at, 7.6)
        cel(draw, Limb([at(1.6, 16.0), at(2.6, 8.0), at(2.0, 3.6 + lift_near)], [4.6, 4.0, 3.4]), ONI, sh=(0.8, 0.0),
            tone=ONI_DARK, line_color=ink(ONI), lw=0.9)
        cel(draw, Ell(*at(3.0, 1.4 + lift_near), 3.6, 1.5), ONI_DARK, sh=None, line_color=ink(ONI), lw=0.7)
        _oni_head(draw, *at(2.6, 41.4), d, False)
        # the near arm, its fist
        cel(draw, Limb([at(0.6, 33.0), at(3.4, 25.0), at(5.6, 18.6)], [4.0, 3.6, 3.0]), ONI, sh=(0.8, 0.0), tone=ONI_DARK,
            line_color=ink(ONI), lw=0.9)
        cel(draw, Ell(*at(6.0, 17.4), 2.8, 2.6), ONI, sh=(0.6, 0.6), tone=ONI_DARK, line_color=ink(ONI), lw=0.85)
        return
    # the legs, planted wide, a stomp in the stride
    for s in (-1, 1):
        lift = 2.4 if step * s > 0 else 0.0
        cel(draw, Limb([at(s * 5.0, 16.0), at(s * 6.6, 8.0), at(s * 6.4, 3.8 + lift)], [4.8, 4.2, 3.6]), ONI, sh=(0.8, 0.0),
            tone=ONI_DARK, line_color=ink(ONI), lw=0.9)
        cel(draw, Ell(*at(s * 6.6, 1.4 + lift), 3.6, 1.5), ONI_DARK, sh=None, line_color=ink(ONI), lw=0.7)
    # the club, held in its right hand, its head down by its leg (behind it, seen from the back)
    club = (at(-15.0, 25.0), at(-17.4, 6.0)) if not back else (at(15.0, 25.0), at(17.4, 6.0))
    if back:
        _oni_club(draw, *club[0], *club[1])
    body = [Ell(*at(0.0, 27.4), 12.4, 11.6), Ell(*at(0.0, 18.4), 9.6, 6.0)]
    blob(draw, body, ONI, sh=(2.0, 2.0), tone=ONI_DARK, line_color=ink(ONI), lw=1.05,
         regions=[(Ell(*at(-4.0, 30.0), 4.4, 3.6), ONI_LIT)] + ([] if back else [(Ell(*at(0.0, 22.6), 5.0, 3.4), ONI_LIT)]))
    if not back:
        for s in (-1, 1):
            stroke(draw, arc_pts(*at(s * 4.4, 30.0), 3.8, 2.4, 20, 160, 6), 0.8, ONI_DARK)
        stroke(draw, [at(0.0, 26.0), at(0.0, 20.0)], 0.7, ONI_DARK)
    _oni_skirt(draw, at, 10.0)
    # the arms, huge, hanging, fists balled; the club in one
    for s in (-1, 1):
        cel(draw, Limb([at(s * 11.4, 34.0), at(s * 14.8, 26.0), at(s * 15.0, 19.6)], [4.6, 4.0, 3.4]), ONI, sh=(0.8, 0.0),
            tone=ONI_DARK, line_color=ink(ONI), lw=0.95)
        cel(draw, Ell(*at(s * 15.0, 18.2), 3.2, 3.0), ONI, sh=(0.6, 0.6), tone=ONI_DARK, line_color=ink(ONI), lw=0.9)
    if not back:
        _oni_club(draw, *club[0], *club[1])
    _oni_head(draw, *at(0.0, 41.6), 0, back)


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
