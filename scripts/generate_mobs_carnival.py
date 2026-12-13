#!/usr/bin/env python3
"""The mobs of the Carnival (plans/mmo-bigger-world-zone-carnival.md; design/mmo.md, *Mobs*): one for each of its five
lands, five things a fair that never packs up made to amuse, and lost hold of. It is a zone added since the nine, so all
five of its mobs are here, its first (the Carousel Horse) among them.

A mob is a character nobody plays (common/model/roster/Mobs.scala): it has a sheet as every character has, four facings
by eight poses, drawn with the same kit and held to the same rules (scripts/SPRITES.md), and is read at a glance as a
creature of its ground and not as a player. The Carnival is a rose dusk lit by festoons of lanterns: the mirrors'
gardens' green turf and pale paving, the midway's golden sawdust, the pier's weathered boards, the ghost train's grey
gravel and bare earth, the big top grounds' turf and trodden earth. Each of the five lays its poses out itself
(`mob_kit`: SPRITES.md, *A mob's own poses*), and is coloured to hold on its own land's ground:

- the Carousel Horse, of the hall of mirrors' gardens (the zone's first), quick: a painted wooden horse off the
  carousel, white with dapples, a gilt mane and tail, a red saddle with a blue and gold blanket, a brass pole through
  its back snapped off above it, its legs thrown out fore and aft as on the carousel. It gallops, its pole bobbing;
  tosses its mane; rears; and lunges to butt with its head down, the pole's stub first;
- the Clockwork Monkey, of the midway round the town, quick and many: a tin monkey in a red bellhop's jacket with gold
  buttons and a fez, a big wind-up key in its back, round ears, a grin of tin teeth, brass cymbals in its hands. It
  scuttles, its key turning; claps once to itself; throws its cymbals wide; and claps them on whoever is in reach;
- the Fluff, of the pier, quick, and it throws from a few cells off: a puff of pink spun sugar on a paper cone striped
  blue and white, two big glossy eyes and a little mouth, wisps of floss trailing as it bobs. It puffs up, a ball of
  floss pulled out of its own top, and hurls it;
- the Jack-in-the-Box, of the ghost train's yards, slow and heavy: a painted box of red and gold panels with a crank on
  its side, a jester's grinning head on a spring out of its top (a white face, a red nose, a two-pointed hat with bells)
  and a boxing glove on a second spring. It hops box and all; the head sinks into the box as the spring winds down; and
  springs, the glove punching out at arm's length;
- the Strongman, of the big top grounds, slow and heavy: it fills the frame, an automaton of riveted iron in the
  strongman's leotard of red and white stripes, a tin face with a waxed moustache, a barbell of two black weights in its
  hands. It plods; lifts the barbell over its head; and brings it down, dust flying where it lands.

None has the roster's big eye (`ms_eye`): a mob's eyes are beads, slits and lenses.

    python3 scripts/generate_mobs_carnival.py    # -> sprites/mob_*.png for these (run from the repo's root)
    python3 scripts/generate_mobs.py             # every mob
"""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from sprite_base import (  # noqa: E402
    Ell, Limb, Poly, RRect, burst, creature_setup as _setup, generate_character, glow, ink, lit, mix, shade, stroke, xform,
)
from mob_kit import Gait, bead, brow, dust, frame_at, lock, mass, oval, snap, spline, streaks  # noqa: E402

STILL = (0, 0, 0, 0)     # no bob of the setup's own: a mob that lays its poses out moves itself
GOLD = (244, 196, 72)
GOLD_DK = (178, 122, 36)
GOLD_LT = (255, 236, 150)
RED = (214, 52, 60)
RED_DK = (150, 28, 44)
WHITE = (250, 244, 232)


# ===================================================================
# CAROUSEL HORSE -- the mirrors' gardens' mob and the zone's first: a painted horse off the carousel, a brass pole
# through its back snapped off above it
# ===================================================================

HORSE = (246, 240, 230)
HORSE_DK = (196, 184, 196)
HORSE_LT = (255, 255, 252)
HORSE_DAPPLE = (222, 214, 224)
HORSE_INK = (84, 56, 70)
HORSE_BLANKET = (70, 116, 196)
HOOF = (92, 72, 70)


def _hz_leg(draw, x, y, ang, ln, near=True):
    """A carousel horse's leg from its hip at (x, y), thrown out at `ang` degrees off straight down (positive forward
    in the frame's own u), a gilt band at its knee and a dark hoof."""
    a = math.radians(ang)
    kx, ky = x + math.sin(a) * ln * 0.55, y + math.cos(a) * ln * 0.55
    fx, fy = x + math.sin(a * 1.5) * ln, y + math.cos(a * 1.5) * ln
    col = HORSE if near else HORSE_DK
    mass(draw, Limb([(x, y), (kx, ky), (fx, fy)], [2.9, 2.2, 1.9]), col, sh=(0.6, 0.6), hi=None, lw=1.0, line_col=HORSE_INK,
         tone=HORSE_DK)
    stroke(draw, [(kx - 1.6, ky), (kx + 1.6, ky)], 1.0, GOLD if near else GOLD_DK)
    mass(draw, Poly(oval(fx, fy, 2.3, 1.7, math.degrees(a * 1.5))), HOOF, sh=None, hi=None, lw=0.6, line_col=HORSE_INK)


def _hz_pole(draw, x, top, foot, lean=0.0):
    """The brass pole through its back, snapped off above it: a gilt rod, twisted in bands, its top broken jagged."""
    pts = [(x - 1.5 + lean, top), (x + 1.5 + lean, top + 1.4), (x + 1.6, foot), (x - 1.6, foot)]
    mass(draw, Poly(pts), GOLD, sh=(0.8, 0.0), hi=(0.4, 0.0), lw=0.8, line_col=GOLD_DK, tone=GOLD_DK, hi_tone=GOLD_LT)
    for k in range(4):
        y = top + 3.0 + k * (foot - top - 3.0) / 4.0
        stroke(draw, [(x - 1.4 + lean * (1 - k / 4.0), y), (x + 1.4 + lean * (1 - k / 4.0), y + 1.2)], 0.6, GOLD_DK)
    Poly([(x - 1.5 + lean, top), (x - 0.4 + lean, top - 2.2), (x + 0.4 + lean, top + 0.2), (x + 1.2 + lean, top - 1.6),
          (x + 1.5 + lean, top + 1.4)]).draw(draw, fill=GOLD_LT)


def draw_mob_carousel_horse(draw, ox, oy, direction, frame):
    d, back, base, cx, _ = _setup(ox, oy, direction, frame, bob=STILL)
    g = Gait(frame)
    step = g.step
    hot = g.ready or g.strike
    rear = g.k(0.0, 0.0, 0.0, ready=1.0, strike=-0.4, walk=0.0)
    lift = g.k(0.0, -0.4, -1.0, ready=-2.0, strike=0.0, walk=(-2.4 if g.passing else -0.6))
    toss = g.k(0.0, -4.0, 8.0, ready=-10.0, strike=12.0, walk=step * 4.0)
    if d:
        # in profile: a barrel of a body, the neck arched up in front, legs thrown out fore and aft
        bx = cx + d * g.k(0.0, ready=-1.4, strike=-3.6) - d * 1.4
        by = base - 17.0 + lift
        at = frame_at(bx, by, d * (-12.0 * rear + 4.0 * (1 if g.strike else 0)), d, 1.1)
        gallop = (1.0 if step > 0 else (-1.0 if step < 0 else 0.3))
        if g.ready:
            fore, hind = -60.0, 10.0
        elif g.strike:
            fore, hind = 34.0, -22.0
        elif g.walking:
            fore, hind = 36.0 * gallop, -36.0 * gallop
        else:
            fore, hind = 8.0, -6.0
        # the far legs
        (hx, hy), = at([(-7.0, 3.0)])
        (fx_, fy_), = at([(7.0, 3.0)])
        _hz_leg(draw, hx - d * 1.0, hy, (hind - 12.0) * d, 12.0, near=False)
        _hz_leg(draw, fx_ - d * 1.0, fy_, (fore - 12.0) * d, 12.0, near=False)
        # the tail: a gilt plume streaming back
        tail = [(-9.6, -3.0), (-13.6, -4.4 + step), (-16.0, 0.0 + step * 1.6), (-14.6, 4.6), (-12.0, 6.6), (-10.4, 2.0)]
        mass(draw, Poly(at(spline(tail, n=3))), GOLD, sh=(0.8, 0.8), hi=(0.5, 0.5), lw=1.0, line_col=GOLD_DK, tone=GOLD_DK, hi_tone=GOLD_LT)
        # its body and neck and head, one mass
        neck_a = toss
        body = [(-10.4, -2.0), (-8.0, -5.6), (0.0, -6.4), (6.0, -6.0), (9.0, -9.0 - neck_a * 0.05), (10.6, -16.0), (13.4, -19.0),
                (17.6, -18.0), (19.4, -15.0), (18.2, -13.0), (14.4, -13.2), (12.6, -10.0), (11.6, -4.0), (9.4, 3.0), (0.0, 4.8),
                (-9.0, 4.0)]
        head_at = frame_at(*at([(11.0, -10.0)])[0], d * (neck_a * 0.6 - 12.0 * rear), d, 1.3)
        head = [(-1.0, -9.0), (2.6, -10.0), (8.0, -8.6), (9.6, -6.0), (8.6, -4.0), (3.6, -3.6), (0.8, 0.0), (-2.0, 1.0)]
        mass(draw, [Poly(at(spline(body[:8] + body[12:], n=4))), Poly(head_at(spline(head, n=3)))], HORSE, sh=(1.8, 1.6),
             hi=(1.0, 1.0), lw=1.2, line_col=HORSE_INK, tone=HORSE_DK, hi_tone=HORSE_LT,
             patches=[(Poly(at(oval(-4.0, -1.0, 2.2, 1.6))), HORSE_DAPPLE), (Poly(at(oval(2.0, 1.4, 1.8, 1.3))), HORSE_DAPPLE)])
        # the blanket and the saddle, red trimmed gold, and the pole through it
        mass(draw, Poly(at([(-5.0, -6.6), (5.0, -6.6), (5.6, 1.0), (-5.6, 1.0)])), HORSE_BLANKET, sh=(0.6, 0.6), hi=None, lw=0.9,
             line_col=shade(HORSE_BLANKET, 2.0))
        stroke(draw, at([(-5.6, 0.6), (5.6, 0.6)]), 1.0, GOLD)
        mass(draw, Poly(at(spline([(-4.6, -6.4), (-3.0, -9.2), (0.0, -8.0), (3.0, -9.0), (4.6, -6.4)], closed=True, n=3))), RED,
             sh=(0.6, 0.6), hi=(0.4, 0.4), lw=0.9, line_col=RED_DK)
        (px, py), = at([(0.0, -7.4)])
        _hz_pole(draw, px, py - 11.0 + toss * 0.05, py + 2.0)
        # the mane: gilt locks down the arched neck
        mane = []
        for i in range(5):
            mane.append(head_at([(-0.4 - i * 0.2, -9.6 + i * 2.6)])[0])
        for i, (mx, my) in enumerate(mane):
            mass(draw, Poly(lock(mx, my, -d * (4.6 - i * 0.4), 1.4 + i * 0.4, 1.4)), GOLD, sh=(0.4, 0.4), hi=None, lw=0.7, line_col=GOLD_DK)
        # its face: a bead of an eye, a nostril, a red bridle with a gold rosette
        (ex, ey), = head_at([(4.0, -7.6)])
        bead(draw, ex, ey, 1.2, col=(40, 26, 50), squash=0.8 if hot else 1.0)
        if hot:
            brow(draw, ex - d * 1.6, ey - 2.4, ex + d * 1.6, ey - 1.2, w0=0.9, w1=0.4, col=HORSE_INK)
        (nx_, ny_), = head_at([(8.2, -5.6)])
        Ell(nx_, ny_, 0.6, 0.5).draw(draw, fill=HORSE_INK)
        stroke(draw, head_at([(1.6, -8.8), (2.4, -3.8), (8.6, -4.6)]), 0.9, RED)
        (rx_, ry_), = head_at([(2.0, -6.6)])
        Ell(rx_, ry_, 1.2, 1.2).draw(draw, fill=GOLD)
        # the near legs
        _hz_leg(draw, hx + d * 0.6, hy + 0.6, hind * d, 12.0)
        _hz_leg(draw, fx_ + d * 0.6, fy_ + 0.6, fore * d, 12.0)
        if g.strike:
            (sx, sy), = head_at([(10.0, -8.0)])
            snap(draw, sx - d * 1.6, sy, 0.0 if d > 0 else 180.0, r=2.6, col=(255, 246, 220))
            streaks(draw, bx - d * 11.0, by - 9.0, 0.0 if d > 0 else 180.0, length=3.0, n=3, gap=2.2, col=WHITE, rim=HORSE_DK)
        return
    # head-on and from behind: the chest (or the rump) between two legs, the head over it, the pole up through its back
    by = base - 20.0 + lift
    sway = g.k(0.0, -1.0, 1.0, ready=0.0, strike=0.0, walk=step * 1.6)
    for s in (-1, 1):
        lift_l = (2.6 if step * s > 0 else 0.0) if g.walking else (3.0 if g.ready else 0.0)
        _hz_leg(draw, cx + s * 4.6, by + 2.0, -s * 4.0, 16.0 - lift_l)
    if back:
        tail = [(-2.6, -2.0), (2.6, -2.0), (3.4 + sway, 8.0), (0.0, 12.0), (-3.4 + sway, 8.0)]
        mass(draw, Poly(spline([(cx + u, by + v) for (u, v) in tail], n=3)), GOLD, sh=(0.6, 0.6), hi=(0.4, 0.4), lw=1.0,
             line_col=GOLD_DK, tone=GOLD_DK)
    chest = Poly(oval(cx, by, 8.6, 9.0))
    mass(draw, chest, HORSE, sh=(1.6, 1.6), hi=(1.0, 1.0), lw=1.2, line_col=HORSE_INK, tone=HORSE_DK, hi_tone=HORSE_LT,
         patches=[(Poly(oval(cx - 3.6, by + 2.0, 2.0, 1.4)), HORSE_DAPPLE)])
    mass(draw, Poly([(cx - 8.6, by - 4.0), (cx + 8.6, by - 4.0), (cx + 8.2, by + 1.6), (cx - 8.2, by + 1.6)]), HORSE_BLANKET,
         sh=(0.6, 0.6), hi=None, lw=0.9, line_col=shade(HORSE_BLANKET, 2.0))
    stroke(draw, [(cx - 8.2, by + 1.2), (cx + 8.2, by + 1.2)], 1.0, GOLD)
    _hz_pole(draw, cx + (3.0 if not back else -3.0), by - 21.0, by - 6.0)
    if back:
        # from behind its head shows over its back, tossed as it butts
        mass(draw, Poly(oval(cx + toss * 0.1, by - 12.0 - g.k(0.0, strike=2.0), 4.2, 5.6)), HORSE, sh=(0.8, 0.8), hi=None, lw=1.0,
             line_col=HORSE_INK, tone=HORSE_DK)
        for s in (-1, 1):
            mass(draw, Poly(lock(cx + s * 2.0, by - 16.0, s * 4.4, 5.0 + sway, 1.6)), GOLD, sh=(0.4, 0.4), hi=None, lw=0.8, line_col=GOLD_DK)
        if g.strike:
            snap(draw, cx + 7.0, by - 22.0, -90.0, r=3.2, col=(255, 246, 220))
        return
    # the head, long, coming at us, a gilt mane either side and a forelock, a red bridle
    hy = by - 12.0 - g.k(0.0, -0.6, 1.0, ready=3.0, strike=-3.0)
    hk = 1.0 if not g.strike else 1.14
    for s in (-1, 1):
        mass(draw, Poly(lock(cx + s * 3.0, hy - 6.0, s * 5.0, 6.0 + sway, 1.6)), GOLD, sh=(0.4, 0.4), hi=None, lw=0.8, line_col=GOLD_DK)
        mass(draw, Poly(lock(cx + s * 2.6, hy - 10.6, s * 2.2, -3.0, 1.2)), HORSE, sh=None, hi=None, lw=0.8, line_col=HORSE_INK)
    face = [(-4.0 * hk, -10.0 * hk), (4.0 * hk, -10.0 * hk), (3.6 * hk, 0.0), (2.6 * hk, 5.0 * hk), (-2.6 * hk, 5.0 * hk), (-3.6 * hk, 0.0)]
    mass(draw, Poly(spline([(cx + u, hy + v) for (u, v) in face], n=3)), HORSE, sh=(1.0, 1.0), hi=(0.6, 0.6), lw=1.1,
         line_col=HORSE_INK, tone=HORSE_DK, hi_tone=HORSE_LT)
    mass(draw, Poly(lock(cx, hy - 11.0, 1.0, 5.0, 2.0)), GOLD, sh=None, hi=None, lw=0.7, line_col=GOLD_DK)
    for s in (-1, 1):
        bead(draw, cx + s * 3.2 * hk, hy - 4.0, 1.2, col=(40, 26, 50), squash=0.8 if hot else 1.0)
        if hot:
            brow(draw, cx + s * 4.6, hy - 6.6, cx + s * 1.6, hy - 5.4, w0=0.9, w1=0.4, col=HORSE_INK)
        Ell(cx + s * 1.4 * hk, hy + 3.4 * hk, 0.6, 0.5).draw(draw, fill=HORSE_INK)
    stroke(draw, [(cx - 3.8 * hk, hy - 1.6), (cx + 3.8 * hk, hy - 1.6)], 0.9, RED)
    Ell(cx, hy - 1.6, 1.1, 1.1).draw(draw, fill=GOLD)
    if g.strike:
        snap(draw, cx, hy + 8.0, 90.0, r=3.6, col=(255, 246, 220))


# ===================================================================
# CLOCKWORK MONKEY -- the midway's mob: a tin monkey in a bellhop's jacket and fez, a wind-up key in its back, cymbals
# in its hands
# ===================================================================

TIN = (206, 164, 112)            # its face and hands, painted tin
TIN_DK = (150, 108, 70)
TIN_LT = (240, 206, 150)
FUR = (132, 86, 56)              # its painted brown body
FUR_DK = (90, 56, 38)
JACKET = (212, 46, 56)
JACKET_DK = (146, 24, 40)
CYMBAL = (246, 204, 92)
MONKEY_INK = (60, 30, 24)


def _cymbal(draw, x, y, k=1.0, tilt=0.0, edge=False):
    """A brass cymbal: seen face on, a disc with its boss and a ring; edge on, a flat lens."""
    if edge:
        mass(draw, Poly(oval(x, y, 1.2 * k, 4.4 * k, tilt)), CYMBAL, sh=None, hi=None, lw=0.7, line_col=GOLD_DK)
        return
    mass(draw, Poly(oval(x, y, 4.2 * k, 3.6 * k, tilt)), CYMBAL, sh=(0.8, 0.8), hi=(0.5, 0.5), lw=0.8, line_col=GOLD_DK, tone=GOLD_DK,
         hi_tone=GOLD_LT)
    Ell(x, y, 1.4 * k, 1.2 * k).draw(draw, fill=GOLD_DK)
    Ell(x - 1.4 * k, y - 1.2 * k, 1.0 * k, 0.6 * k).draw(draw, fill=GOLD_LT)


def _key(draw, x, y, turn, k=1.0):
    """The wind-up key in its back: a shaft and a bow of two loops, turning (`turn` 0..3)."""
    w = (4.0, 2.4, 0.6, 2.4)[turn % 4] * k
    stroke(draw, [(x, y), (x, y - 3.0 * k)], 1.2 * k, (160, 160, 176))
    for s in (-1, 1):
        mass(draw, Poly(oval(x + s * w * 0.5, y - 5.0 * k, max(0.6, w * 0.5), 2.0 * k)), (196, 198, 214), sh=None, hi=None, lw=0.7,
             line_col=(80, 80, 100))


def draw_mob_clockwork_monkey(draw, ox, oy, direction, frame):
    d, back, base, cx, _ = _setup(ox, oy, direction, frame, bob=STILL)
    g = Gait(frame)
    step = g.step
    hot = g.ready or g.strike
    hop = g.k(0.0, -0.6, -1.2, ready=-0.6, strike=0.0, walk=(-2.6 if g.passing else -0.6))
    lean = g.k(0.0, 0.0, -3.0, ready=-8.0, strike=10.0, walk=8.0)
    bx = cx + (d * g.k(0.0, ready=-1.2, strike=2.4) if d else 0.0)
    at = frame_at(bx, base - 8.0 + hop, d * lean if d else 0.0, d or 1)
    turn = frame + (2 if g.idle else 0) + (1 if hot else 0)
    # its legs: two short bent stubs, scuttling
    for s in (-1, 1):
        fwd = (step * s * 3.0 if g.walking else 0.0)
        u = (s * 3.2 if not d else s * 1.6 + fwd)
        mass(draw, Limb(at([(u * 0.8, -1.0), (u + (d * 1.4 if d else s * 0.6), 3.0), (u + (d * 2.6 if d else s * 1.0), 7.4)]), [1.9, 1.7, 1.6]),
             FUR if not (d and s == -1) else FUR_DK, sh=(0.5, 0.5), hi=None, lw=0.9, line_col=MONKEY_INK, tone=FUR_DK)
        (fx, fy), = at([(u + (d * 2.6 if d else s * 1.0), 7.6)])
        mass(draw, Poly(oval(fx + (d * 1.0 if d else 0.0), fy, 2.2, 1.2)), TIN, sh=None, hi=None, lw=0.7, line_col=MONKEY_INK)
    # a curled tail out of its back
    if d or back:
        tu = -d * 5.0 if d else 3.0
        tail = at([(tu, -3.0), (tu - (d * 5.0 if d else -4.0), -6.0 + step), (tu - (d * 6.0 if d else -5.0), -11.0), (tu - (d * 3.0 if d else -2.6), -12.4)])
        stroke(draw, tail, 2.4, MONKEY_INK)
        stroke(draw, tail, 1.4, FUR)
    # its body in its jacket, gold buttons
    body = [(-6.0, -1.0), (-6.6, -8.0), (-5.0, -13.0), (5.0, -13.0), (6.6, -8.0), (6.0, -1.0), (0.0, 0.6)]
    mass(draw, Poly(at(spline(body, n=3))), JACKET, sh=(1.4, 1.4), hi=(0.8, 0.8), lw=1.1, line_col=JACKET_DK, tone=JACKET_DK)
    if not back:
        for v in (-10.0, -6.6, -3.2):
            (bx_, by_), = at([((d * 3.2 if d else 0.0), v)])
            Ell(bx_, by_, 0.9, 0.9).draw(draw, fill=CYMBAL)
        stroke(draw, at([(-6.4, -1.6), (6.4, -1.6)]), 1.0, CYMBAL)
    else:
        (kx, ky), = at([(0.0, -9.0)])
        _key(draw, kx, ky - 1.0, turn, 1.2)
    # the arms and cymbals: held up before it, thrown wide, clapped together
    spread = g.k(4.4, 4.4, 6.0, ready=11.0, strike=1.4, walk=4.4 + step)
    arm_v = g.k(-8.0, -8.0, -9.0, ready=-13.0, strike=-9.0, walk=-8.0)
    if d:
        # in profile the near arm forward with its cymbal, the far one behind
        reach = g.k(5.0, 5.0, 6.0, ready=1.0, strike=11.0, walk=5.0 + step * 2.0)
        for (s, near) in ((-1, False), (1, True)):
            u = reach + (0.0 if near else -2.0) - (spread - 4.4) * (0.6 if not near else -0.2)
            (sx, sy), = at([(1.0, -11.0)])
            (hx, hy), = at([(u, arm_v + (0 if near else -1.0))])
            mass(draw, Limb([(sx, sy), ((sx + hx) / 2.0, (sy + hy) / 2.0 + 1.0), (hx, hy)], [1.7, 1.5, 1.4]), FUR if near else FUR_DK,
                 sh=None, hi=None, lw=0.9, line_col=MONKEY_INK)
            _cymbal(draw, hx + d * 0.6, hy, 0.9, edge=(g.strike or not near))
        if g.strike:
            (cx2, cy2), = at([(13.0, -9.0)])
            snap(draw, cx2, cy2, 0.0 if d > 0 else 180.0, r=4.0, col=(255, 246, 200))
            streaks(draw, bx - d * 9.0, base - 14.0, 0.0 if d > 0 else 180.0, length=3.6, n=3, gap=2.2, col=WHITE, rim=JACKET_DK)
    elif not back:
        for s in (-1, 1):
            (sx, sy), = at([(s * 5.4, -11.0)])
            (hx, hy), = at([(s * (spread + 3.0), arm_v)])
            mass(draw, Limb([(sx, sy), ((sx + hx) / 2.0 + s * 1.0, (sy + hy) / 2.0 + 1.6), (hx, hy)], [1.7, 1.5, 1.4]), FUR, sh=None,
                 hi=None, lw=0.9, line_col=MONKEY_INK)
        for s in (-1, 1):
            (hx, hy), = at([(s * (spread + 3.0), arm_v)])
            _cymbal(draw, hx, hy, 0.95, edge=g.strike)
        if g.strike:
            snap(draw, bx, base - 17.0, -90.0, r=4.2, col=(255, 246, 200))
    # its head, a size up: round ears, a tan face, a grin of tin teeth, a red fez with a gold tassel
    hx, hy = at([((d * 1.4 if d else 0.0), -18.6)])[0]
    hk = 1.18
    for s in ((-1, 1) if not d else (-d,)):
        ex = hx + s * 7.4 * hk if not d else hx - d * 6.0
        mass(draw, Poly(oval(ex, hy - 0.6, 2.6 * hk, 2.8 * hk)), FUR, sh=(0.5, 0.5), hi=None, lw=0.9, line_col=MONKEY_INK, tone=FUR_DK,
             patches=[(Poly(oval(ex, hy - 0.4, 1.4 * hk, 1.6 * hk)), TIN)])
    mass(draw, Poly(oval(hx, hy, 6.6 * hk, 6.0 * hk)), FUR, sh=(1.2, 1.2), hi=(0.7, 0.7), lw=1.1, line_col=MONKEY_INK, tone=FUR_DK)
    if not back:
        fxo = d * 1.8 if d else 0.0
        mass(draw, Poly(spline([(hx + fxo - 4.6, hy - 2.0), (hx + fxo, hy - 4.0), (hx + fxo + 4.6, hy - 2.0), (hx + fxo + 4.0, hy + 3.4),
                                (hx + fxo, hy + 5.0), (hx + fxo - 4.0, hy + 3.4)], n=3)), TIN, sh=(0.6, 0.6), hi=(0.4, 0.4), lw=0.8,
             line_col=TIN_DK, tone=TIN_DK, hi_tone=TIN_LT)
        for s in ((-1, 1) if not d else (1,)):
            exx = hx + fxo + (s * 2.0 if not d else d * 1.8)
            bead(draw, exx, hy - 1.4, 1.0, col=(30, 20, 20), ring=(255, 240, 200))
            if hot:
                brow(draw, exx - s * 1.6 if not d else exx - d * 1.6, hy - 3.6, exx + (s * 0.8 if not d else d * 0.8), hy - 2.8, w0=0.8, w1=0.3,
                     col=MONKEY_INK)
        gape = 1.6 if hot else 0.9
        mx = hx + fxo + (d * 1.2 if d else 0.0)
        mass(draw, Poly([(mx - 2.8, hy + 1.4), (mx + 2.8, hy + 1.4), (mx + 2.0, hy + 1.6 + gape), (mx - 2.0, hy + 1.6 + gape)]), (70, 26, 30),
             sh=None, hi=None, lw=0.6, line_col=MONKEY_INK)
        for i in range(4):
            u = mx - 2.0 + i * 1.33
            Poly([(u - 0.5, hy + 1.5), (u + 0.5, hy + 1.5), (u, hy + 2.4)]).draw(draw, fill=WHITE)
    # the fez
    tilt = (d * 10.0 if d else -8.0) + g.k(0.0, strike=(d * 8.0 if d else 8.0))
    fez = xform([(-3.0, 0.0), (-2.4, -5.0), (2.4, -5.0), (3.0, 0.0)], hx + (d * 0.6 if d else 0.6), hy - 5.0 * hk, tilt)
    mass(draw, Poly(fez), JACKET, sh=(0.6, 0.6), hi=(0.4, 0.4), lw=0.8, line_col=JACKET_DK, tone=JACKET_DK)
    (tx, ty), = xform([(1.0, -5.0)], hx + (d * 0.6 if d else 0.6), hy - 5.0 * hk, tilt)
    sw = g.k(2.0, 3.0, 1.0, ready=-1.0, strike=4.0, walk=2.0 - step * 1.4)
    stroke(draw, [(tx, ty), (tx + sw, ty + 2.4), (tx + sw * 1.2, ty + 4.0)], 0.7, CYMBAL)
    Ell(tx + sw * 1.2, ty + 4.2, 0.9, 1.0).draw(draw, fill=CYMBAL)
    if d:
        (kx, ky), = at([(-d * 6.6, -9.0)])
        _key(draw, kx - d * 1.4, ky + 2.0, turn, 1.0)


# ===================================================================
# FLUFF -- the pier's mob: a puff of pink spun sugar on a paper cone, big eyes, wisps of floss
# ===================================================================

FLUFF = (252, 168, 206)
FLUFF_DK = (222, 118, 172)
FLUFF_LT = (255, 222, 238)
CONE = (246, 246, 252)
CONE_STRIPE = (96, 150, 226)
FLUFF_INK = (150, 56, 112)


def _floss_ball(draw, x, y, r):
    """A ball of floss pulled off it: a puff of lobes, lit on top, a wisp off it."""
    lobes = [Poly(oval(x + math.cos(a) * r * 0.5, y + math.sin(a) * r * 0.5, r * 0.62, r * 0.6)) for a in (0.0, 2.1, 4.2)]
    mass(draw, lobes, FLUFF, sh=(0.6, 0.6), hi=(0.4, 0.4), lw=0.8, line_col=FLUFF_INK, tone=FLUFF_DK, hi_tone=FLUFF_LT)


def draw_mob_fluff(draw, ox, oy, direction, frame):
    d, back, base, cx, _ = _setup(ox, oy, direction, frame, bob=STILL)
    g = Gait(frame)
    step = g.step
    hot = g.ready or g.strike
    bob = g.k(0.0, -0.8, -1.8, ready=-1.4, strike=0.6, walk=(-2.6 if g.passing else -0.4 + step * 0.4))
    puff = g.k(1.0, 1.02, 1.08, ready=1.16, strike=0.92, walk=1.0)
    lean = g.k(0.0, 0.0, 0.0, ready=-8.0, strike=10.0, walk=6.0)
    bx = cx + (d * g.k(0.0, ready=-1.4, strike=2.2) if d else 0.0)
    foot = base - 3.0 + bob
    at = frame_at(bx, foot, d * lean if d else 0.0, d or 1)
    # its shadow's glow of sugar dust, and the wisps trailing behind as it bobs
    wisp_u = -d * 9.0 if d else 0.0
    for i in range(3):
        (wx, wy), = at([(wisp_u + (d * -i * 2.4 if d else (i - 1) * 6.0), -16.0 + i * 3.0 + step)])
        stroke(draw, [(wx, wy), (wx - (d * 4.0 if d else (i - 1) * 2.0), wy + 2.0), (wx - (d * 6.0 if d else (i - 1) * 3.0), wy + 1.0)], 0.7,
               FLUFF_LT)
    # the paper cone, point down, striped blue and white
    cone = [(-4.6, -12.0), (4.6, -12.0), (0.6, -0.6), (-0.6, -0.6)]
    mass(draw, Poly(at(cone)), CONE, sh=(1.0, 0.0), hi=None, lw=0.9, line_col=shade(CONE_STRIPE, 1.6), tone=(214, 220, 236),
         patches=[(Poly(at([(-4.0, -10.6), (-1.6, -11.6), (0.4, -1.6), (-0.2, -1.4)])), CONE_STRIPE),
                  (Poly(at([(1.4, -11.8), (3.6, -11.0), (0.6, -2.0), (0.2, -2.4)])), CONE_STRIPE)])
    # the floss: a cloud of lobes, bigger than the cone, puffed up as it gathers itself
    k = puff
    lobes = [(0.0, -22.0, 10.0, 8.6), (-7.0, -18.0, 6.0, 5.4), (7.0, -18.6, 6.4, 5.6), (-4.6, -27.6, 6.0, 5.4), (5.0, -27.0, 6.4, 5.8),
             (0.0, -31.0, 5.0, 4.4), (-8.6, -23.6, 4.0, 3.6), (8.8, -23.8, 4.2, 3.8)]
    shapes = [Poly(at(oval(u * k, -12.0 + (v + 12.0) * k, rx * k, ry * k))) for (u, v, rx, ry) in lobes]
    mass(draw, shapes, FLUFF, sh=(1.6, 1.6), hi=(1.0, 1.0), lw=1.1, line_col=FLUFF_INK, tone=FLUFF_DK, hi_tone=FLUFF_LT,
         patches=[(Poly(at(oval(-3.0, -26.0 * k, 3.0, 1.8))), FLUFF_LT)])
    # swirls in the floss
    for (u, v) in ((-5.0, -16.0), (4.0, -29.0)):
        (sx, sy), = at([(u * k, v * k)])
        stroke(draw, [(sx - 2.0, sy), (sx, sy - 1.4), (sx + 2.0, sy - 0.2)], 0.6, FLUFF_DK)
    if not back:
        fx = d * 3.4 if d else 0.0
        for i, s in enumerate((-1, 1) if not d else (0, 1)):
            u = fx + (s * 3.4 if not d else d * (s * 4.2 - 1.0))
            (ex, ey), = at([(u * k, -22.0 * k)])
            r = 2.4 if not (d and s == 0) else 1.9
            Ell(ex, ey, r + 0.5, (r + 0.5) * 1.15).draw(draw, fill=FLUFF_INK)
            Ell(ex, ey, r, r * 1.15).draw(draw, fill=(46, 30, 60))
            Ell(ex - r * 0.35, ey - r * 0.45, r * 0.42, r * 0.42).draw(draw, fill=(255, 255, 255))
            Ell(ex + r * 0.3, ey + r * 0.45, r * 0.2, r * 0.2).draw(draw, fill=(255, 255, 255))
            if hot:
                brow(draw, ex - (s * 2.4 if not d else d * 2.0), ey - 3.8, ex + (s * 0.4 if not d else d * 1.2), ey - 3.0, w0=0.8, w1=0.3,
                     col=FLUFF_INK)
        (mx, my), = at([(fx * k + (d * 0.6 if d else 0.0), -17.4 * k)])
        if hot:
            mass(draw, Poly(oval(mx, my, 1.6, 1.4)), (120, 30, 70), sh=None, hi=None, lw=0.6, line_col=FLUFF_INK)
        else:
            stroke(draw, [(mx - 1.4, my - 0.3), (mx, my + 0.6), (mx + 1.4, my - 0.3)], 0.7, FLUFF_INK)
        for s in ((-1, 1) if not d else (1,)):
            (cx2, cy2), = at([((fx + (s * 6.0 if not d else d * 5.6)) * k, -19.6 * k)])
            Ell(cx2, cy2, 1.4, 0.8).draw(draw, fill=(255, 130, 170))
    if g.ready and not back:
        (tx, ty), = at([((-4.0 if not d else d * 4.0), -34.0 * k)])
        _floss_ball(draw, tx, ty, 3.4)
    if g.strike and not back:
        tx, ty = (bx + d * 13.0, base - 22.0) if d else (bx + 5.0, base - 36.0)
        _floss_ball(draw, tx, ty, 3.2)
        burst(draw, tx + (d * 2.6 if d else 0.0), ty, 3.2, FLUFF_LT, points=6, rot=14.0, rim=FLUFF_DK, fat=1.2)
        if d:
            streaks(draw, tx - d * 3.4, ty, 0.0 if d > 0 else 180.0, length=3.4, n=3, gap=2.0, col=WHITE, rim=FLUFF_DK)


# ===================================================================
# JACK-IN-THE-BOX -- the ghost train's yards' mob: a painted box, a jester's head on a spring out of it, a boxing glove
# on another
# ===================================================================

BOX = (198, 44, 58)
BOX_DK = (132, 22, 40)
BOX_PANEL = (60, 96, 176)
JACK_FACE = (248, 240, 230)
JACK_FACE_DK = (206, 194, 196)
JACK_HAT = (120, 64, 170)
JACK_HAT2 = (250, 200, 70)
GLOVE = (226, 50, 48)
SPRING = (196, 198, 214)
JACK_INK = (70, 22, 40)


def _spring(draw, x0, y0, x1, y1, coils=5, w=2.6):
    """A coiled spring from (x0, y0) to (x1, y1): a zigzag of steel, lit on its turns."""
    dx, dy = x1 - x0, y1 - y0
    ln = math.hypot(dx, dy) or 1.0
    nx, ny = -dy / ln, dx / ln
    pts = [(x0, y0)]
    for i in range(1, coils * 2):
        t = i / float(coils * 2)
        s = w if i % 2 else -w
        pts.append((x0 + dx * t + nx * s, y0 + dy * t + ny * s))
    pts.append((x1, y1))
    stroke(draw, pts, 1.8, (80, 82, 100))
    stroke(draw, pts, 1.0, SPRING)


def _glove(draw, x, y, k=1.0, ang=0.0):
    """A boxing glove: a fat red fist with its thumb, a white cuff, a shine."""
    fist = [Poly(oval(x, y, 4.0 * k, 3.4 * k, ang)), Poly(oval(*xform([(-1.4 * k, -2.6 * k)], x, y, ang)[0], 1.8 * k, 1.4 * k, ang))]
    mass(draw, fist, GLOVE, sh=(0.8, 0.8), hi=(0.6, 0.6), lw=0.9, line_col=JACK_INK, tone=shade(GLOVE, 1.2), gloss=(x - 1.4 * k, y - 1.2 * k, 1.2, 0.8))
    (cx_, cy_), = xform([(-4.2 * k, 0.0)], x, y, ang)
    mass(draw, Poly(oval(cx_, cy_, 1.4 * k, 2.6 * k, ang)), WHITE, sh=None, hi=None, lw=0.7, line_col=JACK_INK)


def _jack_head(draw, x, y, d, hot, k=1.0, back=False):
    """The jester's head: a white face with rosy cheeks, a red nose, a wide grin, a collar of ruff, a two-pointed hat
    of violet and gold with a bell at each point."""
    ruff = [Poly(oval(x + math.cos(a) * 5.4 * k, y + 5.6 * k + math.sin(a) * 1.4 * k, 2.2 * k, 1.8 * k)) for a in
            [i * math.pi / 3.0 for i in range(6)]]
    mass(draw, ruff, WHITE, sh=(0.4, 0.6), hi=None, lw=0.8, line_col=JACK_INK, tone=JACK_FACE_DK)
    mass(draw, Poly(oval(x, y, 5.6 * k, 5.8 * k)), JACK_FACE, sh=(1.0, 1.0), hi=(0.6, 0.6), lw=1.0, line_col=JACK_INK, tone=JACK_FACE_DK)
    # the hat's two points, flopping out either side, a bell at each
    for s in (-1, 1):
        col = JACK_HAT if s < 0 else JACK_HAT2
        pts = [(x + s * 0.6, y - 4.4 * k), (x + s * 5.8 * k, y - 4.6 * k), (x + s * 11.0 * k, y - 10.0 * k), (x + s * 9.6 * k, y - 3.6 * k),
               (x + s * 5.0 * k, y - 2.6 * k)]
        mass(draw, Poly(spline(pts, n=3)), col, sh=(0.6, 0.6), hi=(0.4, 0.4), lw=0.9, line_col=JACK_INK)
        mass(draw, Poly(oval(x + s * 11.2 * k, y - 9.0 * k, 1.5 * k, 1.5 * k)), GOLD, sh=None, hi=None, lw=0.6, line_col=GOLD_DK)
    mass(draw, Poly(oval(x, y - 4.6 * k, 5.6 * k, 2.0 * k)), JACK_HAT2, sh=None, hi=None, lw=0.8, line_col=JACK_INK)
    if back:
        return
    fx = d * 1.6 * k if d else 0.0
    for s in ((-1, 1) if not d else (1,)):
        ex = x + fx + (s * 2.2 * k if not d else d * 1.6 * k)
        if hot:
            stroke(draw, [(ex - 1.4, y - 1.6), (ex + 1.4, y - 0.8)] if s > 0 else [(ex - 1.4, y - 0.8), (ex + 1.4, y - 1.6)], 1.0, JACK_INK)
        else:
            bead(draw, ex, y - 1.0, 1.0, col=(40, 20, 40))
        Ell(ex + (s * 1.4 if not d else d * 1.0), y + 1.6 * k, 1.2, 0.8).draw(draw, fill=(255, 150, 160))
    mass(draw, Poly(oval(x + fx * 1.4, y + 0.8 * k, 1.5 * k, 1.4 * k)), (232, 40, 50), sh=None, hi=None, lw=0.6, line_col=JACK_INK,
         gloss=(x + fx * 1.4 - 0.5, y + 0.3, 0.5, 0.4))
    gape = 2.0 if hot else 1.0
    mx = x + fx * 1.2
    Poly([(mx - 3.6 * k, y + 2.6 * k), (mx + 3.6 * k, y + 2.6 * k), (mx + 2.0 * k, y + 3.4 * k + gape), (mx - 2.0 * k, y + 3.4 * k + gape)]).draw(
        draw, fill=(90, 20, 40))
    stroke(draw, [(mx - 3.6 * k, y + 2.6 * k), (mx + 3.6 * k, y + 2.6 * k)], 0.6, JACK_INK)


def draw_mob_jack_in_the_box(draw, ox, oy, direction, frame):
    d, back, base, cx, _ = _setup(ox, oy, direction, frame, bob=STILL)
    g = Gait(frame)
    step = g.step
    hot = g.ready or g.strike
    hop = g.k(0.0, 0.0, -0.6, ready=0.0, strike=-1.0, walk=(-3.6 if g.passing else (0.0 if step == 0 else -1.0)))
    tip = g.k(0.0, 0.0, 0.0, ready=-4.0, strike=6.0, walk=step * 4.0)
    out = g.k(9.0, 10.0, 12.0, ready=3.0, strike=12.0, walk=9.0 + abs(step) * 1.0)
    bx = cx + (d * g.k(0.0, ready=-1.0, strike=2.0) if d else 0.0)
    foot = base + hop
    # the box: corner on, red with gold edges and blue panels, the crank on its side
    w, h = 10.0, 15.0
    top = foot - h
    if not d:
        front = Poly([(bx - w, top), (bx + w, top), (bx + w, foot), (bx - w, foot)])
        mass(draw, front, BOX, sh=(1.6, 1.0), hi=(0.8, 0.8), lw=1.2, line_col=JACK_INK, tone=BOX_DK,
             patches=[(Poly([(bx - w + 2.4, top + 2.4), (bx + w - 2.4, top + 2.4), (bx + w - 2.4, foot - 2.4), (bx - w + 2.4, foot - 2.4)]),
                       BOX_PANEL)])
        if not back:
            for (u, v, c) in ((0.0, 7.0, GOLD), (-4.0, 4.4, WHITE), (4.0, 10.2, WHITE)):
                Ell(bx + u, top + v, 1.6, 1.6).draw(draw, fill=c)
        lid = [(bx - w - 0.6, top + 0.4), (bx + w + 0.6, top + 0.4), (bx + w + 2.0, top - 3.0 - (2.0 if hot else 0.0)), (bx - w - 2.6, top - 4.6)]
        mass(draw, Poly(lid), BOX_DK, sh=None, hi=(0.4, 0.4), lw=0.9, line_col=JACK_INK)
        stroke(draw, [(bx - w, top), (bx + w, top)], 1.2, GOLD)
        stroke(draw, [(bx - w, foot - 0.4), (bx + w, foot - 0.4)], 1.0, GOLD)
    else:
        face = Poly([(bx - w * 0.8, top), (bx + w * 0.8, top), (bx + w * 0.8, foot), (bx - w * 0.8, foot)])
        mass(draw, face, BOX, sh=(1.4, 1.0), hi=(0.8, 0.8), lw=1.2, line_col=JACK_INK, tone=BOX_DK,
             patches=[(Poly([(bx - w * 0.8 + 2.2, top + 2.4), (bx + w * 0.8 - 2.2, top + 2.4), (bx + w * 0.8 - 2.2, foot - 2.4),
                             (bx - w * 0.8 + 2.2, foot - 2.4)]), BOX_PANEL)])
        stroke(draw, [(bx - w * 0.8, top), (bx + w * 0.8, top)], 1.2, GOLD)
        # the crank on its side, turning
        turn = (frame % 4) * 90.0 + (45.0 if hot else 0.0)
        (kx, ky) = (bx - d * 1.0, top + 7.0)
        a = math.radians(turn)
        ex, ey = kx + math.cos(a) * 3.6, ky + math.sin(a) * 3.6
        stroke(draw, [(kx, ky), (ex, ey)], 1.2, (150, 150, 168))
        mass(draw, Poly(oval(ex, ey, 1.3, 1.3)), GOLD, sh=None, hi=None, lw=0.6, line_col=GOLD_DK)
        Ell(kx, ky, 1.2, 1.2).draw(draw, fill=(120, 120, 136))
        lid = [(bx - w * 0.8 - 0.6, top + 0.4), (bx + w * 0.8 + 0.6, top + 0.4), (bx - d * (w * 0.8 + 2.0), top - 6.0 - (2.0 if hot else 0.0))]
        mass(draw, Poly(lid), BOX_DK, sh=None, hi=(0.4, 0.4), lw=0.9, line_col=JACK_INK)
    # the spring and the head on it, swaying; the glove on its own spring
    hx = bx + (d * tip * 0.4 if d else tip * 0.3)
    hy = top - out
    if back:
        _spring(draw, bx, top, hx, hy + 6.0, coils=4)
        _jack_head(draw, hx, hy, 0, hot, back=True)
        return
    if d:
        reach = g.k(5.0, 5.0, 6.0, ready=-2.0, strike=13.0, walk=5.0)
        gx, gy = bx + d * reach, top - 2.0 - (2.0 if g.strike else 0.0)
        _spring(draw, bx + d * 1.4, top + 1.0, gx - d * 3.4, gy, coils=4 if not g.strike else 6, w=2.0)
        _spring(draw, bx, top, hx, hy + 6.0, coils=4)
        _jack_head(draw, hx, hy, d, hot)
        _glove(draw, gx, gy, 1.0 if not g.strike else 1.15, ang=0.0 if d > 0 else 180.0)
        if g.strike:
            burst(draw, gx + d * 3.4, gy, 3.4, (255, 240, 200), points=6, rot=10.0, rim=GLOVE, fat=1.3)
            streaks(draw, gx - d * 6.0, gy, 0.0 if d > 0 else 180.0, length=4.0, n=3, gap=2.2, col=WHITE, rim=BOX_DK)
    else:
        _spring(draw, bx, top, hx, hy + 6.0, coils=4)
        _jack_head(draw, hx, hy, 0, hot)
        gu = g.k(9.0, 9.0, 10.0, ready=12.0, strike=3.0, walk=9.0)
        gv = g.k(-4.0, -4.0, -5.0, ready=-2.0, strike=4.0, walk=-4.0)
        gk = 1.0 if not g.strike else 1.3
        _spring(draw, bx + 4.0, top, bx + gu, top + gv, coils=3, w=1.6)
        _glove(draw, bx + gu, top + gv, gk, ang=-30.0 if not g.strike else 90.0)
        if g.strike:
            burst(draw, bx + gu, top + gv + 5.0, 4.0, (255, 240, 200), points=6, rot=10.0, rim=GLOVE, fat=1.3)
    if g.strike and d:
        dust(draw, bx, foot - 0.4, k=0.6, col=(206, 192, 178))


# ===================================================================
# STRONGMAN -- the big top grounds' mob: an automaton of riveted iron in the strongman's striped leotard, a waxed
# moustache on a tin face, a barbell
# ===================================================================

IRON = (150, 154, 176)
IRON_DK = (96, 98, 122)
IRON_LT = (204, 208, 226)
TINFACE = (226, 208, 186)
TINFACE_DK = (176, 150, 132)
STRIPE = (220, 54, 60)
STACHE = (60, 36, 30)
WEIGHT = (52, 50, 64)
WEIGHT_LT = (110, 108, 130)
SM_INK = (40, 34, 52)


def _barbell(draw, x0, y0, x1, y1, r=4.6, end_on=False):
    """A barbell: a steel bar between two black weights, each lit on its upper left, a rivet in its middle; `end_on`,
    seen from the end, one weight round and the bar a stub."""
    if end_on:
        mass(draw, Poly(oval(x0, y0, r, r)), WEIGHT, sh=(1.0, 1.0), hi=(0.8, 0.8), lw=1.0, line_col=SM_INK, hi_tone=WEIGHT_LT)
        Ell(x0, y0, 1.2, 1.2).draw(draw, fill=IRON_LT)
        return
    stroke(draw, [(x0, y0), (x1, y1)], 2.2, SM_INK)
    stroke(draw, [(x0, y0), (x1, y1)], 1.2, IRON_LT)
    for (x, y) in ((x0, y0), (x1, y1)):
        mass(draw, Poly(oval(x, y, r * 0.66, r)), WEIGHT, sh=(1.0, 0.8), hi=(0.6, 0.6), lw=1.0, line_col=SM_INK, hi_tone=WEIGHT_LT)
        Ell(x, y, 0.9, 1.2).draw(draw, fill=IRON_LT)


def draw_mob_strongman(draw, ox, oy, direction, frame):
    d, back, base, cx, _ = _setup(ox, oy, direction, frame, bob=STILL)
    g = Gait(frame)
    step = g.step
    hot = g.ready or g.strike
    sink = g.k(0.0, 0.4, 1.0, ready=-1.4, strike=2.4, walk=(-1.6 if g.passing else 0.6))
    bx = cx + (d * g.k(0.0, ready=-1.0, strike=2.4) if d else 0.0)
    waist = base - 13.0 + sink
    # its legs: short and thick, iron, stepping heavily
    for s in (-1, 1):
        lift = (2.4 if step * s > 0 else 0.0) if g.walking else 0.0
        fx = bx + (s * 5.4 if not d else s * 2.6 + d * step * s * 2.0)
        near = not (d and s == -1)
        mass(draw, Limb([(fx - (d * 0.6 if d else s * 0.4), waist + 1.0), (fx, waist + 7.0 - lift), (fx, base - 1.6 - lift)], [3.2, 3.0, 2.8]),
             IRON if near else IRON_DK, sh=(0.8, 0.8), hi=None, lw=1.1, line_col=SM_INK, tone=IRON_DK)
        mass(draw, Poly(oval(fx + (d * 1.2 if d else 0.0), base - 1.2 - lift, 3.6, 1.8)), WEIGHT, sh=None, hi=(0.4, 0.4), lw=0.9, line_col=SM_INK)
    # its barrel chest in the striped leotard, rivets, a belt
    chest_w = 11.0 if not d else 8.6
    chest = [(-chest_w * 0.8, 0.0), (-chest_w, -8.0), (-chest_w * 0.9, -17.0), (0.0, -19.6), (chest_w * 0.9, -17.0), (chest_w, -8.0),
             (chest_w * 0.8, 0.0)]
    pts = [(bx + u, waist + v) for (u, v) in spline(chest, n=3)]
    stripes = []
    for i in range(4):
        y0 = waist - 4.0 - i * 4.4
        stripes.append((Poly([(bx - 14, y0), (bx + 14, y0 - 1.0), (bx + 14, y0 - 3.0), (bx - 14, y0 - 2.0)]), STRIPE))
    mass(draw, Poly(pts), WHITE, sh=(2.0, 1.6), hi=(1.0, 1.0), lw=1.3, line_col=SM_INK, tone=(206, 200, 210), patches=stripes)
    stroke(draw, [(bx - chest_w * 0.82, waist - 1.0), (bx + chest_w * 0.82, waist - 1.0)], 2.0, (70, 52, 40))
    Ell(bx + (d * 2.0 if d else 0.0), waist - 1.0, 1.4, 1.2).draw(draw, fill=GOLD)
    # its iron shoulders and the riveted plate at its neck
    for s in ((-1, 1) if not d else (-d, d)):
        sx = bx + s * (chest_w - 1.0)
        mass(draw, Poly(oval(sx, waist - 16.0, 4.0, 3.4)), IRON, sh=(0.8, 0.8), hi=(0.6, 0.6), lw=1.0, line_col=SM_INK, tone=IRON_DK,
             hi_tone=IRON_LT)
        Ell(sx - 1.0, waist - 16.6, 0.6, 0.6).draw(draw, fill=IRON_LT)
    # its head: a round tin face, a waxed moustache, a small bowler of iron
    hy = waist - 25.0 - g.k(0.0, -0.3, 0.6, ready=-1.0, strike=2.0)
    hx = bx + (d * 2.0 if d else 0.0)
    mass(draw, Poly(oval(hx, hy, 6.0, 6.2)), TINFACE if not back else IRON, sh=(1.0, 1.0), hi=(0.6, 0.6), lw=1.1, line_col=SM_INK,
         tone=TINFACE_DK if not back else IRON_DK)
    mass(draw, Poly([(hx - 5.0, hy - 4.4), (hx + 5.0, hy - 4.4), (hx + 4.0, hy - 9.0), (hx - 4.0, hy - 9.0)]), IRON_DK, sh=None,
         hi=(0.4, 0.4), lw=0.9, line_col=SM_INK)
    stroke(draw, [(hx - 7.0, hy - 4.4), (hx + 7.0, hy - 4.4)], 1.4, IRON_DK)
    if not back:
        fx = d * 2.0 if d else 0.0
        for s in ((-1, 1) if not d else (1,)):
            ex = hx + fx + (s * 2.4 if not d else d * 1.6)
            Ell(ex, hy - 1.4, 1.3, 1.0 if not hot else 0.6).draw(draw, fill=(250, 220, 120) if hot else (40, 30, 40))
            if hot:
                brow(draw, ex - (s * 1.8 if not d else d * 1.8), hy - 3.6, ex + (s * 0.8 if not d else d * 0.8), hy - 2.8, w0=0.9, w1=0.4,
                     col=SM_INK)
        # the moustache: two waxed curls
        my = hy + 2.2
        for s in ((-1, 1) if not d else (d,)):
            curl = [(hx + fx, my), (hx + fx + s * 2.6, my + 0.6), (hx + fx + s * 4.6, my - 0.4), (hx + fx + s * 4.8, my - 2.0),
                    (hx + fx + s * 3.6, my - 2.0)]
            stroke(draw, curl, 1.8, STACHE)
        if hot:
            stroke(draw, [(hx + fx - 1.6, my + 2.2), (hx + fx + 1.6, my + 2.2)], 0.9, SM_INK)
    # the barbell and the arms that hold it
    if d:
        bar_y = g.k(waist - 8.0, waist - 8.0, waist - 9.0, ready=hy - 9.0, strike=base - 3.0, walk=waist - 8.0 + step * 0.6)
        bar_x = bx + d * g.k(9.0, 9.0, 9.0, ready=1.0, strike=13.0, walk=9.0)
        (sx, sy) = (bx + d * 2.0, waist - 15.0)
        mass(draw, Limb([(sx, sy), ((sx + bar_x) / 2.0, (sy + bar_y) / 2.0 + 2.0), (bar_x, bar_y)], [3.0, 2.6, 2.4]), IRON, sh=(0.6, 0.6),
             hi=None, lw=1.0, line_col=SM_INK, tone=IRON_DK)
        _barbell(draw, bar_x, bar_y, 0, 0, r=5.0, end_on=True)
        if g.strike:
            dust(draw, bar_x, base - 0.6, k=0.9, col=(214, 196, 160))
            burst(draw, bar_x, base - 4.0, 4.4, (255, 240, 200), points=6, rot=6.0, rim=(180, 140, 90), fat=1.3)
    else:
        bar_y = g.k(waist - 8.0, waist - 8.0, waist - 9.6, ready=hy - 11.0, strike=base - 6.0, walk=waist - 8.0 + step * 0.6)
        span = 15.0
        for s in (-1, 1):
            (sx, sy) = (bx + s * (chest_w - 1.0), waist - 15.0)
            hxx = bx + s * 7.0
            mass(draw, Limb([(sx, sy), (sx + s * 3.0, (sy + bar_y) / 2.0), (hxx, bar_y)], [3.0, 2.6, 2.4]), IRON, sh=(0.6, 0.6), hi=None,
                 lw=1.0, line_col=SM_INK, tone=IRON_DK)
        _barbell(draw, bx - span, bar_y, bx + span, bar_y, r=5.0)
        for s in (-1, 1):
            Ell(bx + s * 7.0, bar_y, 2.4, 2.4).draw(draw, fill=IRON_LT)
        if g.strike:
            dust(draw, bx, base - 0.4, k=1.0, col=(214, 196, 160), spread=1.4)


MOB_CARNIVAL_DRAW_FUNCTIONS = {
    "mob_carousel_horse": draw_mob_carousel_horse,
    "mob_clockwork_monkey": draw_mob_clockwork_monkey,
    "mob_fluff": draw_mob_fluff,
    "mob_jack_in_the_box": draw_mob_jack_in_the_box,
    "mob_strongman": draw_mob_strongman,
}


def main():
    for name, draw_func in MOB_CARNIVAL_DRAW_FUNCTIONS.items():
        generate_character(name, draw_func=draw_func)
    print(f"\nGenerated {len(MOB_CARNIVAL_DRAW_FUNCTIONS)} mob sprites.")


if __name__ == "__main__":
    main()
