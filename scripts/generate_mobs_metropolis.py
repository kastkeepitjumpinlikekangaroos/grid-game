#!/usr/bin/env python3
"""The mobs of the Metropolis (plans/mmo-zones-6-metropolis.md; design/mmo.md, *Mobs*): one for each of its five
lands, five machines that slipped their jobs and are still doing them at people. It is a zone added since the nine, so
all five of its mobs are here, its first (the Bitmite) among them.

A mob is a character nobody plays (common/model/roster/Mobs.scala): it has a sheet as every character has, four
facings by four frames, drawn with the same kit and held to the same rules (scripts/SPRITES.md), and is read at a
glance as a creature of its ground and not as a player. The Metropolis is a city at night under a dark grade, lit by
its own signs: the stacks' teal deck, the strip's wet asphalt, the green belt's lawn, the reactor park's steel plate,
the docks' grey concrete. Each of the five is made to hold on its own land's ground there:

- the Bitmite, of the stacks (the zone's first), quick and many: low and long, a beetle built of blocks, hot magenta
  and black, one square red eye, six legs in angles; on the teal deck the magenta is the bright thing. Not the Dunes'
  Scarab (round, blue-black and gold);
- the Adbot, of the neon strip, quick, and it throws from a few cells off: a flat screen on a small hover-body,
  hovering over its shadow, its face amber with bars of writing in it, a cyan rim, two rotor nubs on top: the
  brightest thing on dark asphalt. Not the Colony's Scrap Drone (round, rusty);
- the Mowbot, of the green belt, quick: low, a safety-orange dome over a skirt of blades, a wheel on each side, a mast
  with a light that blinks, cut grass stuck to it; orange on the lawn's green. Not anything that lives;
- the Coolant Ooze, of the reactor park, slow and heavy: it fills the frame, a heap of glowing acid-green jelly with a
  valve wheel and a length of pipe sunk in it, darker at its rim, dripping; on steel plate. Not the space maps' toxic
  jelly (a neat block of the same stuff: this has no shape);
- the Crusher, of the docks, slow and heavy: it fills the frame, a press in hazard yellow and black stripes on two
  piston legs, its plate for a jaw; on grey concrete. Not the Colony's Drill Bot (a drill, on tracks) nor the Mech
  Pilot's mech (a cockpit, guns).

None has the roster's big eye (`ms_eye`): a square red light, a screen, a sensor slit, a valve, a visor.

    python3 scripts/generate_mobs_metropolis.py     # -> sprites/mob_*.png for these (run from the repo's root)
    python3 scripts/generate_mobs.py                # every mob
"""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from sprite_base import (
    Ell, Limb, Poly, RRect, arc_pts, blob, cel, creature_setup as _setup, generate_character, ink, lit, mix, shade,
    sparkle, stroke,
)

STILL = (0, 0, 0, 0)


# ===================================================================
# BITMITE -- the stacks' mob and the zone's first: low and long, a beetle built of blocks, hot magenta and black, one
# square red eye
# ===================================================================

# Quick, five to a camp: there are bugs in the stacks, the size of cats, and there is never one. Drawn bigger than a
# cat, as the Crow and the Tanuki are: a small thing's size is a speck from a screen away. Its magenta is the bright
# thing on the stacks' teal deck and on asphalt, its black the seams between its blocks and its legs.
BIT = (236, 52, 146)
BIT_DARK = (168, 26, 98)
BIT_LIT = (255, 132, 196)
BIT_BLACK = (36, 28, 46)
BIT_EYE = (232, 34, 44)
BIT_EYE_HOT = (255, 168, 132)
BIT_K = 1.25


def _bit_block(draw, at, u0, v0, u1, v1, col=BIT, lw=0.9):
    """One block of its body: magenta, its top lit, inked in its own dark."""
    (x0, y1), (x1, y0) = at(u0, v0), at(u1, v1)
    cel(draw, RRect(min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1), 1.2), col, sh=(1.0, 1.2), tone=BIT_DARK,
        line_color=ink(BIT_DARK), lw=lw,
        regions=[(RRect(min(x0, x1) + 0.8, min(y0, y1) + 0.6, max(x0, x1) - 0.8, min(y0, y1) + 2.2, 0.6), BIT_LIT)])


def _bit_leg(draw, at, u, lift, reach, far=False):
    """A leg in two angles, thin and black: out of the body's underside, up to a knee, down to its foot."""
    col = shade(BIT_BLACK, 0.5) if far else BIT_BLACK
    knee = at(u + reach * 0.45, 9.0 + lift)
    foot = at(u + reach, 0.4 + lift * 0.6)
    cel(draw, Limb([at(u, 7.4), knee, foot], [1.0, 0.9, 0.6], cap=True), col, sh=None, line_color=ink(col), lw=0.55)


def _bit_eye(draw, x, y, w):
    """Its one eye: a square red light in a black socket, its middle hot, a glint."""
    cel(draw, RRect(x - w - 0.8, y - w - 0.8, x + w + 0.8, y + w + 0.8, 0.6), BIT_BLACK, sh=None, line=False)
    cel(draw, RRect(x - w, y - w, x + w, y + w, 0.4), BIT_EYE, sh=(0.5, 0.5), line=False)
    cel(draw, RRect(x - w * 0.45, y - w * 0.45, x + w * 0.45, y + w * 0.45, 0.2), BIT_EYE_HOT, sh=None, line=False)
    Ell(x - w * 0.55, y - w * 0.55, 0.45, 0.45).draw(draw, fill=(255, 250, 244))


def draw_mob_bitmite(draw, ox, oy, direction, frame):
    d, back, base, cx, ph = _setup(ox, oy, direction, frame, bob=STILL)
    K = BIT_K
    # a tripod gait: one set of three legs forward and lifted, then the other (frames 0 and 2 one standing picture)
    step = (0.0, 1.0, 0.0, -1.0)[frame]

    if d:
        def at(u, v):
            return (cx + d * u * K, base - v * K)
        # the far legs, behind the body and darker
        for k, u in enumerate((-7.0, -1.0, 5.0)):
            s = step if k % 2 else -step
            _bit_leg(draw, at, u + 1.0, max(0.0, s) * 1.6, -2.6 + k * 1.6 + s * 2.2, far=True)
        # its body raised on its legs: the abdomen behind, a wing-case's seam along it, the thorax, the head before
        _bit_block(draw, at, -13.0, 6.4, -2.6, 15.2)
        _bit_block(draw, at, -3.4, 7.0, 4.4, 13.4)
        _bit_block(draw, at, 3.8, 6.6, 10.4, 12.4)
        stroke(draw, [at(-12.4, 9.0), at(-3.2, 9.0)], 0.9, BIT_BLACK)
        stroke(draw, [at(-12.0, 14.6), at(-6.0, 11.2), at(-3.2, 11.2)], 0.6, BIT_DARK)
        # its mandibles, two blocky pincers, and its feelers
        for v, k in ((7.6, 1.0), (9.0, 0.8)):
            cel(draw, Poly([at(10.0, v + 0.6), at(13.4, v + 0.2), at(12.6, v - 1.2 * k), at(10.0, v - 0.6)]), BIT_BLACK, sh=None,
                line_color=ink(BIT_BLACK), lw=0.5)
        stroke(draw, [at(8.4, 12.2), at(11.0, 15.4), at(13.4, 15.8)], 0.6, BIT_BLACK)
        _bit_eye(draw, *at(8.0, 9.6), 1.5)
        # the near legs, out from under the body
        for k, u in enumerate((-7.0, -1.0, 5.0)):
            s = -step if k % 2 else step
            _bit_leg(draw, at, u, max(0.0, s) * 1.6, -2.6 + k * 1.6 + s * 2.2)
        return

    def at(u, v):
        return (cx + u * K, base - v * K)
    # head on (or from behind): three legs a side, each out from the body at its own angle, fanned
    for s in (-1, 1):
        for k, (u, v, kneeu, kneev, footu) in enumerate(((5.0, 8.4, 9.4, 12.0, 11.8), (6.0, 7.6, 12.2, 10.0, 15.6),
                                                         (5.4, 7.0, 10.0, 8.6, 13.2))):
            lift = max(0.0, step * (1 if (k % 2 == 0) == (s > 0) else -1)) * 1.4
            col = BIT_BLACK if k != 1 else shade(BIT_BLACK, 0.4)
            cel(draw, Limb([at(s * u, v), at(s * kneeu, kneev + lift), at(s * footu, 0.4 + lift * 0.6)], [1.0, 0.9, 0.6], cap=True),
                col, sh=None, line_color=ink(col), lw=0.55)
    if back:
        # the abdomen from behind: a wide block, its wing-case split down its middle
        _bit_block(draw, at, -8.4, 6.0, 8.4, 15.6)
        stroke(draw, [at(0.0, 15.0), at(0.0, 6.6)], 0.9, BIT_BLACK)
        stroke(draw, [at(-7.6, 9.0), at(7.6, 9.0)], 0.6, BIT_DARK)
        return
    # the abdomen behind and above, the head before it, its eye in the middle, the mandibles under, the feelers up
    _bit_block(draw, at, -8.0, 9.6, 8.0, 16.0, col=BIT_DARK)
    _bit_block(draw, at, -5.6, 5.6, 5.6, 12.4)
    for s in (-1, 1):
        cel(draw, Poly([at(s * 1.2, 6.4), at(s * 4.0, 5.2), at(s * 2.6, 3.4), at(s * 0.6, 5.0)]), BIT_BLACK, sh=None,
            line_color=ink(BIT_BLACK), lw=0.5)
        stroke(draw, [at(s * 3.0, 12.2), at(s * 5.4, 15.4), at(s * 7.0, 15.8)], 0.6, BIT_BLACK)
    _bit_eye(draw, *at(0.0, 9.2), 1.6)


# ===================================================================
# ADBOT -- the neon strip's mob: a flat screen on a small hover-body, hovering over its shadow, its face amber with bars
# of writing in it, a cyan rim, two rotor nubs on top
# ===================================================================

# Quick, four to a camp, and it keeps a few cells off and throws the crystal flats' shard (drawn in its screen's amber:
# GLProjectileRenderers.only). It has something to tell you about. The brightest thing on the strip's dark asphalt: its
# screen lit amber, its rim cyan, its casing dark. A flier: nothing of it on the foot line, and it bobs.
AD_CASE = (52, 56, 76)
AD_CASE_DARK = (32, 34, 50)
AD_SCREEN = (255, 196, 92)
AD_BARS = (178, 88, 22)
AD_RIM = (39, 224, 240)
AD_RIM_DARK = (20, 140, 164)
AD_JET = (150, 246, 255)


def _ad_rotor(draw, x, y, frame, k=1.0):
    """A rotor nub: a stub on top, its blades a blur, a stroke one way or the other by the frame."""
    cel(draw, RRect(x - 1.2 * k, y - 2.2, x + 1.2 * k, y + 0.4, 0.5), AD_CASE, sh=None, line_color=ink(AD_CASE), lw=0.5)
    w = (5.4, 4.2, 5.4, 3.0)[frame] * k
    Ell(x, y - 2.6, w, 0.9).draw(draw, fill=AD_CASE_DARK)
    stroke(draw, [(x - w * 0.9, y - 2.9), (x + w * 0.9, y - 2.3)], 0.5, (150, 156, 180))


def _ad_body(draw, x, y, w):
    """The hover-body under the screen: a little rounded pod, a ring of cyan light under it."""
    cel(draw, RRect(x - w, y - 3.0, x + w, y + 2.6, 2.2), AD_CASE, sh=(0.8, 0.8), tone=AD_CASE_DARK, line_color=ink(AD_CASE), lw=0.7)
    Ell(x, y + 3.0, w * 0.7, 1.0).draw(draw, fill=AD_JET)
    Ell(x, y + 3.0, w * 0.35, 0.5).draw(draw, fill=(240, 255, 255))


def draw_mob_adbot(draw, ox, oy, direction, frame):
    d, back, base, cx, ph = _setup(ox, oy, direction, frame, bob=(0.0, -1.6, 0.0, 1.2))
    hy = base - 26.0            # the screen's middle: its foot is fifteen units over the ground
    if d:
        # turned three-quarters toward the way it goes: the screen a narrow slab, its face lit, its back dark
        x = cx + d * 1.0
        _ad_body(draw, x - d * 1.0, hy + 12.0, 3.6)
        stroke(draw, [(x - d * 1.0, hy + 9.0), (x - d * 1.0, hy + 6.0)], 1.4, AD_CASE_DARK)
        face = Poly([(x - d * 3.0, hy - 10.0), (x + d * 5.0, hy - 8.0), (x + d * 5.0, hy + 8.0), (x - d * 3.0, hy + 6.0)])
        backside = Poly([(x - d * 5.4, hy - 9.4), (x - d * 3.0, hy - 10.0), (x - d * 3.0, hy + 6.0), (x - d * 5.4, hy + 5.4)])
        cel(draw, backside, AD_CASE, sh=None, line_color=ink(AD_CASE), lw=0.8)
        cel(draw, face, AD_RIM, sh=None, line_color=ink(AD_RIM_DARK), lw=0.9)
        inner = Poly([(x - d * 2.0, hy - 8.2), (x + d * 4.0, hy - 6.6), (x + d * 4.0, hy + 6.4), (x - d * 2.0, hy + 4.6)])
        inner.draw(draw, fill=AD_SCREEN)
        for k, t in enumerate((0.22, 0.48, 0.74)):
            y0 = hy - 7.6 + t * 13.0
            stroke(draw, [(x - d * 1.2, y0 + 0.1), (x + d * (1.0 + (k % 2) * 1.8), y0 + 0.6)], 1.2, AD_BARS)
        for k in (-1, 1):
            _ad_rotor(draw, x + d * 1.0 + k * 3.0, hy - 9.6 + (d * k) * 0.6, frame, 0.7)
        return
    _ad_body(draw, cx, hy + 13.0, 5.4)
    stroke(draw, [(cx, hy + 10.0), (cx, hy + 7.0)], 1.6, AD_CASE_DARK)
    if back:
        # its back: the dark casing, a vent's grille, the cyan rim round it
        cel(draw, RRect(cx - 12.0, hy - 10.0, cx + 12.0, hy + 8.0, 2.4), AD_RIM_DARK, sh=None, line_color=ink(AD_RIM_DARK), lw=0.9)
        cel(draw, RRect(cx - 10.6, hy - 8.6, cx + 10.6, hy + 6.6, 1.8), AD_CASE, sh=(1.2, 1.2), tone=AD_CASE_DARK,
            line_color=ink(AD_CASE), lw=0.7)
        for k in range(5):
            stroke(draw, [(cx - 5.0, hy - 4.0 + k * 2.4), (cx + 5.0, hy - 4.0 + k * 2.4)], 0.8, AD_CASE_DARK)
    else:
        # its face: a screen lit amber in a cyan rim, bars of writing on it (what it has to tell you), a line of it flickering
        cel(draw, RRect(cx - 12.0, hy - 10.0, cx + 12.0, hy + 8.0, 2.4), AD_RIM, sh=None, line_color=ink(AD_RIM_DARK), lw=0.9)
        cel(draw, RRect(cx - 10.4, hy - 8.4, cx + 10.4, hy + 6.4, 1.6), AD_SCREEN, sh=None, line=False)
        widths = ((7.6, 5.0, 8.4, 3.6), (7.6, 6.6, 8.4, 4.8), (7.6, 5.0, 8.4, 3.6), (7.6, 3.8, 8.4, 6.0))[frame]
        for k, w in enumerate(widths):
            y = hy - 5.6 + k * 3.6
            stroke(draw, [(cx - 7.6, y), (cx - 7.6 + w * 2.0, y)], 1.6 if k == 0 else 1.2, AD_BARS)
        # its glint
        stroke(draw, [(cx + 6.4, hy - 7.2), (cx + 9.0, hy - 7.2)], 0.7, (255, 246, 214))
    for k in (-1, 1):
        _ad_rotor(draw, cx + k * 8.0, hy - 10.2, frame)


# ===================================================================
# MOWBOT -- the green belt's mob: low, a safety-orange dome over a skirt of blades, a wheel on each side, a mast with a
# light that blinks, cut grass stuck to it
# ===================================================================

# Quick, four to a camp: it keeps the green belt's lawns to the millimetre, and you are standing on one. Low and wide, a
# safety orange no lawn has, its skirt of blades dark under it, grass caught on it; a sensor slit for a face.
MOW = (250, 122, 34)
MOW_DARK = (196, 78, 20)
MOW_LIT = (255, 176, 96)
MOW_SKIRT = (56, 60, 70)
MOW_BLADE = (226, 232, 240)
MOW_WHEEL = (38, 40, 48)
MOW_GRASS = (96, 186, 76)
MOW_SLIT = (30, 30, 40)
MOW_SENSOR = (110, 236, 250)
MOW_K = 1.18


def _mow_skirt(draw, at, frame, rx):
    """Its skirt of blades: a dark disc under the dome, blade tips catching the light out of it, turned by the frame."""
    x, y = at(0.0, 3.0)
    Ell(x, y, rx * MOW_K, 3.2 * MOW_K).draw(draw, fill=MOW_SKIRT)
    turn = (0, 1, 0, 2)[frame]
    for k in range(6):
        a = (k * 60 + turn * 20) * 3.14159 / 180.0
        bx, by = x + rx * 0.95 * MOW_K * math.cos(a), y + 2.6 * MOW_K * math.sin(a)
        if by >= y - 0.4:               # only the near half's tips show
            Poly([(bx - 1.4, by), (bx + 1.4, by - 0.4), (bx + 0.6, by + 0.8)]).draw(draw, fill=MOW_BLADE)


def _mow_grass(draw, at, pts):
    for (u, v) in pts:
        x, y = at(u, v)
        stroke(draw, [(x, y), (x + 1.2, y - 1.6)], 0.7, MOW_GRASS)
        stroke(draw, [(x + 0.6, y), (x - 0.6, y - 1.4)], 0.6, shade(MOW_GRASS, 0.4))


def draw_mob_mowbot(draw, ox, oy, direction, frame):
    d, back, base, cx, ph = _setup(ox, oy, direction, frame, bob=(0.0, -0.6, 0.0, -0.3))
    blink = frame in (1,)
    light = (255, 70, 60) if blink else (120, 255, 120)

    def at(u, v):
        return (cx + u * MOW_K, base - v * MOW_K)
    if d:
        def side(u, v):
            return at(d * u, v)
        # in profile: the skirt, the near side's wheels before and behind over it, the dome, the mast at its back, the
        # slit at its front
        x, y = side(0.0, 3.6)
        Ell(x, y, 12.6 * MOW_K, 2.4 * MOW_K).draw(draw, fill=MOW_SKIRT)
        for u in (-7.0, 7.0):
            x, y = side(u, 3.4)
            cel(draw, Ell(x, y, 3.4, 3.4), MOW_WHEEL, sh=None, line_color=ink(MOW_WHEEL), lw=0.7)
            Ell(x, y, 1.2, 1.2).draw(draw, fill=(120, 124, 136))
            spoke = (0.0, 1.0, 0.0, -1.0)[frame] * d
            stroke(draw, [(x - 2.2, y + spoke), (x + 2.2, y - spoke)], 0.6, (100, 104, 116))
        dome = Poly([side(-12.0, 4.4)] + [side(12.0 * c, 4.4 + 9.6 * s) for (c, s) in
                                          ((-0.96, 0.3), (-0.8, 0.62), (-0.5, 0.88), (0.0, 1.0), (0.5, 0.88), (0.8, 0.62),
                                           (0.96, 0.3))] + [side(12.0, 4.4)])
        cel(draw, dome, MOW, sh=(1.6, 1.0), tone=MOW_DARK, line_color=ink(MOW_DARK), lw=0.9,
            regions=[(Ell(*side(-3.0, 11.0), 4.6, 2.2), MOW_LIT)])
        stroke(draw, [side(-11.6, 5.6), side(11.6, 5.6)], 1.4, MOW_SKIRT)          # its bumper band
        cel(draw, Poly([side(7.0, 9.6), side(10.6, 7.6), side(10.0, 6.8), side(6.4, 8.6)]), MOW_SLIT, sh=None, line=False)
        x, y = side(9.0, 8.2)
        Ell(x, y, 0.8, 0.8).draw(draw, fill=MOW_SENSOR)
        stroke(draw, [side(-6.0, 12.4), side(-7.4, 19.0)], 0.8, MOW_WHEEL)          # the mast
        x, y = side(-7.4, 19.6)
        cel(draw, Ell(x, y, 1.5, 1.5), light, sh=None, line_color=ink(light), lw=0.5)
        _mow_grass(draw, side, ((-9.0, 4.6), (-3.0, 4.4), (4.0, 4.6), (10.0, 5.0)))
        return
    # head on, or from behind: both wheels either side, the dome over its skirt
    _mow_skirt(draw, at, frame, 12.4)
    for s in (-1, 1):
        x, y = at(s * 11.6, 3.6)
        cel(draw, RRect(x - 2.4, y - 3.6, x + 2.4, y + 3.4, 1.4), MOW_WHEEL, sh=None, line_color=ink(MOW_WHEEL), lw=0.7)
        stroke(draw, [(x - 1.6, y - 1.0 + (frame % 2)), (x + 1.6, y - 1.0 + (frame % 2))], 0.6, (100, 104, 116))
    dome = Poly([at(-11.0, 4.6)] + [at(11.0 * c, 4.6 + 10.0 * s) for (c, s) in
                                    ((-0.96, 0.3), (-0.8, 0.62), (-0.5, 0.88), (0.0, 1.0), (0.5, 0.88), (0.8, 0.62),
                                     (0.96, 0.3))] + [at(11.0, 4.6)])
    cel(draw, dome, MOW, sh=(1.6, 1.0), tone=MOW_DARK, line_color=ink(MOW_DARK), lw=0.9,
        regions=[(Ell(*at(-3.6, 11.6), 4.4, 2.0), MOW_LIT)])
    stroke(draw, [at(-10.6, 5.8), at(10.6, 5.8)], 1.4, MOW_SKIRT)
    m = -1.0 if back else 1.0
    stroke(draw, [at(m * 5.0, 13.4), at(m * 6.4, 20.0)], 0.8, MOW_WHEEL)
    x, y = at(m * 6.4, 20.6)
    cel(draw, Ell(x, y, 1.5, 1.5), light, sh=None, line_color=ink(light), lw=0.5)
    if not back:
        cel(draw, RRect(*at(-5.2, 10.4), *at(5.2, 8.0), 1.0), MOW_SLIT, sh=None, line=False)
        for s in (-2.6, 2.6):
            x, y = at(s, 9.2)
            Ell(x, y, 0.8, 0.8).draw(draw, fill=MOW_SENSOR)
    else:
        # its back: a hatch and the grille over its motor (two slots side by side were a face)
        cel(draw, RRect(*at(-4.6, 10.6), *at(4.6, 7.4), 0.8), MOW_DARK, sh=None, line_color=ink(MOW_DARK), lw=0.6)
        for v in (9.8, 9.0, 8.2):
            stroke(draw, [at(-3.6, v), at(3.6, v)], 0.5, MOW_SLIT)
    _mow_grass(draw, at, ((-8.0, 4.8), (-2.0, 4.6), (3.6, 4.8), (8.6, 5.2)))


# ===================================================================
# COOLANT OOZE -- the reactor park's mob: a heap of glowing acid-green jelly with a valve wheel and a length of pipe sunk
# in it, darker at its rim, dripping
# ===================================================================

# Slow and heavy, three to a camp: what leaked out of the reactor park, gathered. It fills the frame and has no shape of
# its own: a heap, darker toward its rim and its foot, lighter where the light catches its top, bubbles in it, a pipe and
# a red valve wheel it took with it, drips hanging from it and a puddle under it. Bright on the reactor's grey steel.
OOZE = (146, 232, 72)
OOZE_RIM = (72, 160, 40)
OOZE_LIT = (214, 255, 150)
OOZE_PIPE = (150, 158, 172)
OOZE_VALVE = (214, 52, 48)


def _ooze_heap(at, sq):
    """The heap, as the union of three rounds, squashed (wider and lower) or stretched by `sq`."""
    w, h = 1.0 + sq, 1.0 - sq
    return [Ell(*at(0.0, 9.0 * h), 21.0 * w, 9.2 * h), Ell(*at(-2.4 * w, 19.0 * h), 16.4 * w, 11.0 * h),
            Ell(*at(1.8 * w, 28.0 * h), 10.6 * w, 8.4 * h)]


def _ooze_valve(draw, x, y):
    """The valve wheel stuck in its top: a red rim seen at a slant, four spokes, a hub."""
    cel(draw, Ell(x, y, 5.6, 2.6), OOZE_VALVE, sh=None, line_color=ink(OOZE_VALVE), lw=0.8)
    Ell(x, y, 4.0, 1.5).draw(draw, fill=OOZE)
    for (a, b) in (((-3.8, 0.0), (3.8, 0.0)), ((0.0, -1.4), (0.0, 1.4))):
        stroke(draw, [(x + a[0], y + a[1]), (x + b[0], y + b[1])], 0.9, OOZE_VALVE)
    Ell(x, y, 1.1, 0.7).draw(draw, fill=shade(OOZE_VALVE, 0.6))
    stroke(draw, [(x, y + 1.8), (x, y + 5.0)], 1.4, OOZE_PIPE)        # its stem, down into the jelly


def draw_mob_ooze(draw, ox, oy, direction, frame):
    d, back, base, cx, ph = _setup(ox, oy, direction, frame, bob=STILL)
    # it heaves: squashed, then itself, then drawn up, then itself (frames 0 and 2 one picture)
    sq = (0.0, 0.07, 0.0, -0.05)[frame]
    m = d if d else (-1 if back else 1)

    def at(u, v):
        return (cx + u, base - v)
    # the puddle under it, and the pipe behind it on its far side
    Ell(*at(0.0, 0.6), 22.6, 3.0).draw(draw, fill=OOZE_RIM)
    blob(draw, _ooze_heap(at, sq), OOZE, sh=(2.6, 2.2), tone=OOZE_RIM, line_color=ink(OOZE_RIM), lw=1.05,
         regions=[(Ell(*at(-5.0, 27.0 * (1 - sq)), 6.4, 3.0), OOZE_LIT), (Ell(*at(-9.0, 17.0 * (1 - sq)), 4.0, 2.2), OOZE_LIT)])
    # bubbles in it
    for (u, v, r) in ((6.0, 14.0, 1.6), (-8.0, 9.0, 1.2), (3.0, 22.0, 1.0), (-3.0, 6.0, 0.9)):
        y = v * (1 - sq)
        cel(draw, Ell(*at(u * (1 + sq), y), r, r), OOZE_LIT, sh=None, line_color=OOZE_RIM, lw=0.4)
    # the length of pipe sunk in its side, sticking out the way it faces (or to the camera's right)
    px, py = at(m * 13.0 * (1 + sq), 15.0 * (1 - sq))
    pipe = Poly([(px - m * 5.0, py - 2.2), (px + m * 6.4, py - 3.6), (px + m * 6.8, py + 0.8), (px - m * 5.0, py + 2.2)])
    cel(draw, pipe, OOZE_PIPE, sh=(0.0, 1.0), line_color=ink(OOZE_PIPE), lw=0.8)
    cel(draw, Ell(px + m * 6.6, py - 1.4, 1.4, 2.4), shade(OOZE_PIPE, 0.6), sh=None, line_color=ink(OOZE_PIPE), lw=0.6)
    if not back or d:
        _ooze_valve(draw, *at(-m * 2.0, 34.0 * (1 - sq)))
    else:
        _ooze_valve(draw, *at(2.0, 33.0 * (1 - sq)))
    # drips hanging from its rim
    for (u, v, k) in ((-15.0, 4.0, 1.0), (11.0, 3.6, 0.8), (-4.0, 1.6, 0.7)):
        x, y = at(u * (1 + sq), v)
        drop = Poly([(x - 1.2 * k, y), (x + 1.2 * k, y), (x + 0.9 * k, y + 2.4 * k), (x, y + 3.4 * k), (x - 0.9 * k, y + 2.4 * k)])
        cel(draw, drop, OOZE, sh=None, line_color=OOZE_RIM, lw=0.4)


# ===================================================================
# CRUSHER -- the docks' mob: a press in hazard yellow and black stripes on two piston legs, its plate for a jaw
# ===================================================================

# Slow and heavy, two to a camp: built to flatten scrap on the docks, and it has stopped asking what is scrap. It fills
# the frame: a box of a press, hazard yellow banded in black, a visor of red light, the heavy plate it presses with
# hanging under it for a jaw, on two legs of chrome pistons. Yellow is the bright thing on the docks' grey concrete.
CR = (246, 196, 44)
CR_DARK = (196, 140, 24)
CR_LIT = (255, 226, 120)
CR_BLACK = (40, 38, 44)
CR_STEEL = (118, 124, 138)
CR_CHROME = (206, 214, 226)
CR_EYE = (255, 60, 48)


def _cr_hazard(x0, x1, y0, y1, k=4.0):
    """Black stripes slanting across a band, as regions of the shape they lie on."""
    out = []
    x = x0 - (y1 - y0)
    while x < x1:
        out.append((Poly([(x, y1), (x + k * 0.5, y1), (x + k * 0.5 + (y1 - y0), y0), (x + (y1 - y0), y0)]), CR_BLACK))
        x += k
    return out


def _cr_leg(draw, x, base, lift, far=False):
    """A piston leg: its housing in the body's yellow, a chrome ram, a heavy foot."""
    tone = 0.4 if far else 0.0
    y = base - lift
    cel(draw, RRect(x - 3.4, y - 21.0, x + 3.4, y - 12.0, 1.4), shade(CR, tone), sh=(0.8, 0.0), tone=CR_DARK,
        line_color=ink(CR_DARK), lw=0.9)
    cel(draw, RRect(x - 2.0, y - 13.0, x + 2.0, y - 4.0 + lift * 0.5, 0.8), shade(CR_CHROME, tone), sh=(0.6, 0.0),
        line_color=ink(CR_STEEL), lw=0.7)
    stroke(draw, [(x - 0.8, y - 12.4), (x - 0.8, y - 5.0 + lift * 0.5)], 0.6, (246, 250, 255))
    cel(draw, RRect(x - 4.6, y - 4.4, x + 4.6, y, 1.0), shade(CR_STEEL, tone), sh=(0.8, 0.8), line_color=ink(CR_STEEL), lw=0.8)


def draw_mob_crusher(draw, ox, oy, direction, frame):
    d, back, base, cx, ph = _setup(ox, oy, direction, frame, bob=(0.0, -0.8, 0.0, -0.8))
    # it walks a leg at a time, heavily: one foot up, both down, the other up (frames 0 and 2 one standing picture)
    lifts = ((0.0, 0.0), (2.8, 0.0), (0.0, 0.0), (0.0, 2.8))[frame]
    top, bottom = base - 50.0, base - 22.0
    if d:
        x = cx - d * 1.0
        _cr_leg(draw, x + d * 4.4, base - 0.0, lifts[1], far=True)
        _cr_leg(draw, x - d * 4.6, base - 0.0, lifts[0])
        body = RRect(x - 11.0, top + 2.0, x + 11.0, bottom + 2.0, 2.2)
        cel(draw, body, CR, sh=(2.0, 1.0), tone=CR_DARK, line_color=ink(CR_DARK), lw=1.05,
            regions=_cr_hazard(x - 11.0, x + 11.0, bottom - 5.0, bottom + 2.0) + [(RRect(x - 10.0, top + 3.0, x + 10.0, top + 6.0, 1.0), CR_LIT)])
        # the plate it presses with, hung under it toward the way it goes: its jaw, and the rams that drive it
        for u in (0.0, 6.0):
            stroke(draw, [(x + d * u, bottom + 1.0), (x + d * u, bottom + 4.4)], 2.0, CR_CHROME)
        cel(draw, Poly([(x - d * 4.0, bottom + 4.0), (x + d * 13.0, bottom + 4.0), (x + d * 14.0, bottom + 9.0), (x - d * 4.0, bottom + 9.0)]),
            CR_STEEL, sh=(0.0, 1.2), line_color=ink(CR_STEEL), lw=0.9)
        for u in (0.0, 4.0, 8.0):
            stroke(draw, [(x + d * u, bottom + 8.4), (x + d * (u + 1.6), bottom + 8.4)], 0.8, shade(CR_STEEL, 0.6))
        # its visor at its front, a red light along it
        cel(draw, RRect(x + d * 3.0 - 6.0, top + 9.0, x + d * 3.0 + 6.0, top + 13.4, 1.2), CR_BLACK, sh=None, line=False)
        stroke(draw, [(x + d * 3.0 - 3.6 + d * 1.0, top + 11.2), (x + d * 3.0 + 3.6 + d * 1.0, top + 11.2)], 1.6, CR_EYE)
        stroke(draw, [(x - d * 8.0, top + 2.0), (x - d * 9.6, top - 3.0)], 1.0, CR_BLACK)        # its aerial
        return
    xs = (cx - 7.6, cx + 7.6)
    _cr_leg(draw, xs[0], base, lifts[0])
    _cr_leg(draw, xs[1], base, lifts[1])
    body = RRect(cx - 15.0, top, cx + 15.0, bottom, 2.6)
    cel(draw, body, CR, sh=(2.4, 1.2), tone=CR_DARK, line_color=ink(CR_DARK), lw=1.1,
        regions=_cr_hazard(cx - 15.0, cx + 15.0, bottom - 6.0, bottom) + [(RRect(cx - 13.6, top + 1.2, cx + 13.6, top + 4.4, 1.0), CR_LIT)])
    if back:
        # its back: an exhaust's grille and a cable
        cel(draw, RRect(cx - 8.0, top + 8.0, cx + 8.0, top + 17.0, 1.2), CR_BLACK, sh=None, line=False)
        for k in range(4):
            stroke(draw, [(cx - 6.4, top + 9.8 + k * 2.0), (cx + 6.4, top + 9.8 + k * 2.0)], 0.8, CR_STEEL)
        stroke(draw, [(cx + 10.0, top + 2.0), (cx + 11.6, top - 3.4)], 1.0, CR_BLACK)
        return
    # the plate it presses with, hung under it: its jaw, on two chrome rams, its edge toothed
    for u in (-6.0, 6.0):
        stroke(draw, [(cx + u, bottom - 0.6), (cx + u, bottom + 3.6)], 2.2, CR_CHROME)
    cel(draw, RRect(cx - 15.6, bottom + 3.0, cx + 15.6, bottom + 8.4, 1.0), CR_STEEL, sh=(0.0, 1.4), line_color=ink(CR_STEEL), lw=1.0)
    for k in range(7):
        x = cx - 13.2 + k * 4.4
        Poly([(x - 1.4, bottom + 8.0), (x + 1.4, bottom + 8.0), (x, bottom + 10.2)]).draw(draw, fill=shade(CR_STEEL, 0.5))
    # its visor: a slot of black across its front, a red light along it
    cel(draw, RRect(cx - 10.0, top + 8.0, cx + 10.0, top + 13.0, 1.4), CR_BLACK, sh=None, line=False)
    stroke(draw, [(cx - 7.0, top + 10.5), (cx + 7.0, top + 10.5)], 1.8, CR_EYE)
    Ell(cx - 4.0, top + 10.0, 1.2, 0.5).draw(draw, fill=(255, 200, 180))
    stroke(draw, [(cx - 10.0, top + 2.0), (cx - 11.6, top - 3.4)], 1.0, CR_BLACK)


MOB_METROPOLIS_DRAW_FUNCTIONS = {
    "mob_bitmite": draw_mob_bitmite,
    "mob_adbot": draw_mob_adbot,
    "mob_mowbot": draw_mob_mowbot,
    "mob_ooze": draw_mob_ooze,
    "mob_crusher": draw_mob_crusher,
}


def main():
    for name, draw_func in MOB_METROPOLIS_DRAW_FUNCTIONS.items():
        generate_character(name, draw_func=draw_func)
    print(f"\nGenerated {len(MOB_METROPOLIS_DRAW_FUNCTIONS)} mob sprites.")


if __name__ == "__main__":
    main()
