#!/usr/bin/env python3
"""The mobs of the Tangle (plans/mmo-zones-3-tangle.md; design/mmo.md, *Mobs*): one for each of its five
lands. It is a zone added since the nine, so all five of its mobs are here, its first (the Caiman)
among them.

A mob is a character nobody plays (common/model/roster/Mobs.scala): it has a sheet as every character
has, four facings by eight poses, drawn with the same kit and held to the same rules (scripts/SPRITES.md),
and is read at a glance as a creature of its ground and not as a player. The Tangle is a jungle river's
delta under a bright grade a shade under the sky's: brown mud and black water, moss and flowers, dark leaf
litter under great trees, pale temple stone. Each of the five is made to hold on its own land's ground
there, and lays its poses out itself (`mob_kit`: SPRITES.md, *A mob's own poses*):

- the Caiman, of the mangroves (the zone's first), slow and heavy: low and long, an olive back in rows
  of scutes standing along its line, a saw of a crest down its tail, a big head that is mostly jaws with
  a grin of interlocking teeth, lazy amber eyes up on their bumps, a cream jaw and belly, and an egret
  riding on its back; on brown mud. Not the Monitor Lizard (grey-green, yellow speckle, the
  Archipelago's) nor the roster's Serpent or Hydra. It walks high in diagonal pairs, basks with its jaws
  open, hisses with them wide and lunges to snap them shut, the egret flung up;
- the Dart Frog, of the orchid glades, quick, and it spits from a few cells off: sitting up, cobalt blue
  blotched yellow, the brightest mob in the world on purpose, two great glossy black eyes under smug blue
  lids, a smirk, the poison frog's padded toes; on moss and flowers. Not the Mudslinger (the roster's
  brown-green swamp frog) nor the Giant Toad (big, warty, olive); drawn half again its size, as the
  Carrion Crow is (a frog's size is a pin from a screen away). It hops, licks its own eyeball, puffs its
  throat full of poison and spits;
- the Giant Sloth, of the canopy, slow and heavy: it fills the frame, shaggy grey-brown gone green with moss
  along its back and a fern growing out of it, a cream mask of a face with a dark stripe sloping down from
  each sleepy eye, a leaf in its mouth, arms to the ground ending in three hooks; on dark leaf litter its pale
  shag holds. Not the Gorilla, the Bear or the Yeti. It hauls itself arm over arm, nods off, heaves an arm
  up and swipes; from behind it has turned its head right round to look at us;
- the Bloodfly, of the blackwater, quick: a mosquito the size of a dog hovering over its shadow, two great
  red compound eyes under a scowl, feathery feelers, a needle with a drop of blood on its tip, a dark
  thorax with two pale stripes, legs banded white at their joints, an abdomen swollen glossy red with blood,
  blurred pale wings; on dark mud. Not the Giant Bee (round, gold and dark brown) nor the Mantis. It
  hovers, rubs its fore legs together, rears with its needle up and dives;
- the Army Ant, of the sunken temple, quick: low and long, glossy brick red, a big heart-shaped head under
  two great sickle jaws, beady eyes under a scowl, legs elbowed high, elbowed feelers with the left one
  snapped and bent; on pale stone and moss. Not the Scarab (round, lapis and gold), the Beetle or the
  Spider. It runs in two sets of three, combs a feeler and clacks its jaws, rears with them wide and lunges
  to snap them shut.

None has the roster's big eye (`ms_eye`): a reptile's slit on a bump, a frog's black bead, small dark
eyes in a mask, a fly's compound eye, an ant's bead.

    python3 scripts/generate_mobs_tangle.py      # -> sprites/mob_*.png for these (run from the repo's root)
    python3 scripts/generate_mobs.py             # every mob
"""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from sprite_base import (
    Ell, Limb, Poly, ScaledDraw, arc_pts, bez as _bez, burst, creature_setup as _setup, generate_character, glow, ink, lit,
    shade, slash, stroke, xform,
)
from mob_kit import Gait, bead, brow, dust, fang, frame_at, lock, mass, oval, snap, spline

STILL = (0, 0, 0, 0)


def _turn(pts, cu, cv, deg):
    """Points of a part's own frame turned `deg` degrees about (cu, cv) in it (positive swings its front down): a
    jaw dropped open about its hinge."""
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    return [(cu + (u - cu) * c - (v - cv) * s, cv + (u - cu) * s + (v - cv) * c) for (u, v) in pts]


def _pick(g, stand, idle=None, ready=None, strike=None, walk=None):
    """`Gait.k` for anything that isn't a number (a list of points, a tuple): `idle` is idle's peak, and its first
    step takes standing's."""
    if g.ready and ready is not None:
        return ready
    if g.strike and strike is not None:
        return strike
    if g.idle and g.t == 2 and idle is not None:
        return idle
    if g.walking and walk is not None:
        return walk
    return stand


# ===================================================================
# CAIMAN -- the mangroves' mob and the zone's first: low and long, an olive back in rows of scutes and a
# saw of a crest down its tail, a big head that is mostly jaws with its teeth showing, lazy eyes up on
# their bumps, and an egret riding on its back
# ===================================================================

# Slow and heavy, three to a camp: it lies along the ground the whole width of a tile, so it is long
# rather than tall. Olive, darker than the mangroves' mud is brown, a cream jaw and belly, dark bands
# across its back and tail. Not the Monitor Lizard (grey-green, yellow speckle, a wedge of a head, the
# Archipelago's) nor the roster's Serpent or Hydra. A chibi of a caiman (2026-12-10, `mob_kit`): its
# head a size up (`CAI_K`) and long in jaws, **a grin of interlocking teeth** along the shut mouth, its
# amber eyes up on bumps under heavy lazy lids, a saw of a double crest down its tail, the scutes of its
# back standing up along its line, and **a white egret riding on its back** (the river's tooth-picker:
# its touch, and what a camp of them is told by from a screen away). It walks high on its legs in
# diagonal pairs, the tail swinging; idles with its jaws open to bask, eyes shut, the egret stretching;
# draws its head back with its jaws wide to hiss, the egret's wings up in alarm; and lunges low, its
# jaws slammed shut on a snap, the egret flung up off its back.
CAI = (98, 118, 56)
CAI_DK = (64, 78, 40)
CAI_FAR = (78, 94, 46)
CAI_BAND = (56, 68, 34)
CAI_BELLY = (230, 214, 150)
CAI_EYE = (255, 196, 52)
CAI_MOUTH = (176, 56, 72)
CAI_TONGUE = (242, 160, 146)
CAI_CLAW = (44, 40, 34)
CAI_INK = ink(CAI_DK)
CAI_K = 1.3         # the head a size up: a caiman is its jaws and its grin
EGRET_K = 1.36      # the egret drawn bigger than it is: a bird its size is a pin from a screen away
EGRET = (250, 250, 246)
EGRET_DK = (226, 232, 242)
EGRET_INK = (122, 134, 166)
EGRET_BUFF = (255, 206, 120)
EGRET_BILL = (255, 178, 36)
EGRET_LEG = (42, 38, 44)


def _egret(draw, x, y, s, k=1.0, wings=0.0, peck=0.0, alarm=0.0):
    """The egret riding the caiman, its feet at (x, y), facing `s`: a white bird on black legs, a dagger of an
    orange bill, a black bead of an eye. `wings` lifts its wings from folded to up over its back, `peck` bends its
    head down, `alarm` stretches its neck up with its crest raised."""
    at = frame_at(x, y, 0.0, s, k)
    for du in (-0.5, 0.9):
        stroke(draw, at([(du, 0.0), (du - 0.3, -2.8)]), 0.7, EGRET_LEG)
    neck_top = (2.0 - peck * 0.4 + alarm * 0.2, -9.6 + peck * 3.6 - alarm * 1.4)
    if wings > 0.25:
        far = lock(0.2, -5.6, -3.0 + wings * 0.8, -5.8 * wings - 0.4, 1.5, 0.3)
        mass(draw, Poly(at(far)), EGRET_DK, sh=None, hi=None, line_col=EGRET_INK, lw=0.7)
    body = Poly(at(oval(-0.3, -4.6, 3.3, 2.3, -16.0)))
    tail = Poly(at([(-2.6, -5.6), (-5.2, -4.4), (-2.4, -3.4)]))
    neck = Limb(at([(1.8, -5.2), (2.6 - peck * 0.2, -7.2 + peck * 1.6 - alarm * 0.6), neck_top]), [1.4, 1.15, 1.1])
    head = Poly(at(oval(neck_top[0] + 0.5, neck_top[1] - 0.2, 1.55, 1.3, 0.0)))
    crest = Poly(at(lock(neck_top[0] - 0.4, neck_top[1] - 0.8, -2.0 - alarm * 0.6, -0.6 - alarm * 1.8, 0.5, 0.2)))
    mass(draw, [body, tail, neck, head], EGRET, sh=(0.6, 0.6), tone=EGRET_DK, hi=None, line_col=EGRET_INK, lw=0.6,
         patches=[(Poly(at(oval(neck_top[0] + 0.2, neck_top[1] - 1.0, 1.6, 0.9))), EGRET_BUFF)])
    mass(draw, crest, EGRET_BUFF, sh=None, hi=None, line_col=shade(EGRET_BUFF, 2.2), lw=0.6)
    near = lock(0.8, -5.4, -4.4 + wings * 1.2, 0.8 - wings * 7.0, 1.7, 0.35)
    mass(draw, Poly(at(near)), EGRET, sh=(0.4, 0.4), tone=EGRET_DK, hi=None, line_col=EGRET_INK, lw=0.55)
    hx, hy = neck_top[0] + 0.5, neck_top[1] - 0.2
    bill = at([(hx + 1.0, hy - 0.3), (hx + 4.6, hy + 0.6 + peck * 0.6), (hx + 1.0, hy + 0.6)])
    mass(draw, Poly(bill), EGRET_BILL, sh=None, hi=None, line_col=shade(EGRET_BILL, 2.4), lw=0.6)
    (ex, ey), = at([(hx + 0.4, hy - 0.3)])
    Ell(ex, ey, 0.5 * k, 0.5 * k).draw(draw, fill=(24, 20, 28))


def _cai_eye(draw, x, y, k, side, lid=0.5, glare=0.0):
    """An amber eye with a slit, up on its bump, under a heavy lid that comes down toward the snout (`side`: which
    way the snout is on the screen; 0 head-on, where the lid is level); `lid` 0 wide open to 1 shut. The lid is the
    head's own olive inside the eye's dark ring, its edge one line across it."""
    r = 1.3 * k
    rx, ry = r + 0.5, r * 0.92 + 0.5
    ring = Ell(x, y, rx, ry)
    ring.draw(draw, fill=shade(CAI_EYE, 2.8))
    Ell(x, y, r, r * 0.92).draw(draw, fill=CAI_EYE)
    Ell(x + side * 0.15 * k, y + 0.1 * k, 0.34 * k, 0.95 * k).draw(draw, fill=(32, 22, 20))
    Ell(x - 0.45 * k, y - 0.42 * k, 0.36 * k, 0.32 * k).draw(draw, fill=(255, 250, 232))
    sd = side if side else 1
    drop = 2.0 * ry * min(1.0, lid)
    slope = 0.0 if (side == 0 or lid >= 0.95) else ry * 0.7 * (1.0 - glare * 0.5)
    eb, ef = y - ry + drop - slope * 0.5, y - ry + drop + slope * 0.5      # the lid's edge at the back and the front

    def edge(xx):
        return eb + (ef - eb) * ((xx - (x - sd * rx)) / (2.0 * sd * rx))

    layer = draw.sub()
    Poly([(x - rx - 1, y - ry - 1), (x + rx + 1, y - ry - 1), (x + rx + 1, edge(x + rx + 1)), (x - rx - 1, edge(x - rx - 1))]).draw(layer, fill=CAI)
    clip = draw.sub()
    ring.draw(clip, fill=(255, 255, 255))
    draw.merge(layer, clip=clip)
    pts = []
    for i in range(9):
        xx = x - rx + 2.0 * rx * i / 8.0
        yy = edge(xx)
        t = (yy - y) / ry
        if abs(t) < 1.0 and abs(xx - x) <= rx * math.sqrt(1.0 - t * t) + 0.05:
            pts.append((xx, yy))
    if len(pts) > 1:
        stroke(draw, pts, 0.9, CAI_INK)
    if lid >= 0.95:
        stroke(draw, [(x - r * 0.8, y + 0.4), (x, y + 0.9), (x + r * 0.8, y + 0.4)], 0.7, CAI_INK)


def _cai_foot(draw, x, y, d=0, far=False, k=1.0, s=1):
    """A webbed foot flat on the ground and its dark claws, toward `d` in profile, or out and toward the camera on
    the side `s` head-on (d 0)."""
    col = CAI_FAR if far else CAI
    if d:
        tips = [(d * (4.4 - i * 1.0) * k, (0.3 + i * 0.5) * k) for i in range(3)]
        roots = [(d * (2.0 - i * 0.8) * k, (-0.2 + i * 0.4) * k) for i in range(3)]
    else:
        tips = [(s * (0.8 + i * 1.6) * k, (2.4 - i * 0.6) * k) for i in range(3)]
        roots = [(s * (0.4 + i * 1.0) * k, (0.6 - i * 0.2) * k) for i in range(3)]
    for (rx, ry), (tx, ty) in zip(roots, tips):
        fang(draw, x + rx, y + ry, tx - rx, ty - ry, 0.7 * k, CAI_CLAW)
    mass(draw, Ell(x + d * 0.8 * k, y, 3.0 * k, 1.5 * k), col, sh=(0.0, 0.6), hi=None, lw=1.0, line_col=CAI_INK)


def _cai_teeth(draw, at, pts, ln, w=0.62):
    """A row of teeth from each root in `pts` (the head's own frame) `ln` along v (negative points up)."""
    for (u, v) in pts:
        (rx, ry), (tx, ty) = at([(u, v), (u + 0.15, v + ln)])
        fang(draw, rx, ry, tx - rx, ty - ry, w)


def _cai_head_side(draw, g, hx, hy, d, tilt, k, gape=0.0, lid=0.5, glare=0.0):
    """The head in profile, its hinge at (hx, hy), the snout toward `d`: a broad skull with the eye up on its bump,
    a long flat snout to a knob of nostrils, the cream lower jaw under it, and along the shut mouth a grin of
    interlocking teeth, the line turned up at its back; `gape` lifts the upper jaw a little and drops the lower a
    lot (the red inside, a pale tongue, a row of teeth on each jaw). Returns the head's frame."""
    at = frame_at(hx, hy, d * tilt, d, k)
    hinge = (-2.6, 0.6)
    up, low = -gape * 8.0, gape * 22.0
    lower = _turn(spline([(-4.2, 0.4), (2.0, 1.0), (8.0, 1.2), (12.0, 1.0), (12.6, 2.2), (10.0, 3.1), (5.0, 3.9), (-0.6, 4.8), (-4.0, 3.8)], n=4),
                  hinge[0], hinge[1], low)
    if gape > 0.15:
        inside = _turn([(-2.8, 0.7), (6.0, 1.0), (12.4, 0.9)], hinge[0], hinge[1], up) + \
            _turn([(12.0, 1.1), (6.0, 1.3), (-2.8, 1.0)], hinge[0], hinge[1], low)
        mass(draw, Poly(at(inside)), CAI_MOUTH, sh=None, hi=None, lw=0.8)
        stroke(draw, at(_turn([(-1.4, 1.6), (4.0, 2.0), (8.4, 1.8)], hinge[0], hinge[1], low * 0.7)), 1.7, CAI_TONGUE)
    mass(draw, Poly(at(lower)), CAI, sh=(1.0, 1.0), hi=None, lw=1.1, line_col=CAI_INK,
         patches=[(Poly(at(_turn([(-5.0, 2.4), (14.0, 1.8), (14.0, 6.0), (-5.0, 6.0)], hinge[0], hinge[1], low))), CAI_BELLY)])
    upper = _turn(spline([(-3.8, 0.8), (-4.6, -2.4), (-3.0, -4.8), (0.4, -5.6), (4.0, -4.4), (7.0, -3.0), (9.6, -2.5), (11.6, -2.8),
                          (13.0, -1.6), (13.0, 0.2), (11.4, 1.1), (8.0, 1.2), (3.0, 1.0), (-1.2, 1.4)], n=4), hinge[0], hinge[1], up)
    bump = _turn(oval(1.2, -5.6, 2.9, 2.6), hinge[0], hinge[1], up)
    knob = _turn(oval(11.6, -2.6, 1.4, 1.1), hinge[0], hinge[1], up)
    (gx, gy), = at(_turn([(6.0, -2.6)], hinge[0], hinge[1], up))
    mass(draw, [Poly(at(upper)), Poly(at(bump)), Poly(at(knob))], CAI, sh=(1.4, 1.4), hi=(0.9, 0.9), gloss=(gx, gy, 2.6 * k, 0.8 * k),
         line_col=CAI_INK,
         patches=[(Poly(at(_turn(oval(-1.6, -1.6, 1.3, 1.0, 20.0), hinge[0], hinge[1], up))), CAI_BAND),
                  (Poly(at(_turn(oval(5.4, -2.6, 1.1, 0.7), hinge[0], hinge[1], up))), CAI_BAND),
                  (Poly(at(_turn(oval(8.6, -2.2, 0.9, 0.6), hinge[0], hinge[1], up))), CAI_BAND)])
    if gape > 0.15:
        _cai_teeth(draw, lambda p: at(_turn(p, hinge[0], hinge[1], up)), [(u, 0.9) for u in (11.4, 8.8, 6.2, 3.6)], 2.0, 0.7)
        _cai_teeth(draw, lambda p: at(_turn(p, hinge[0], hinge[1], low)), [(u, 1.1) for u in (10.4, 7.6, 4.8)], -1.9, 0.7)
    else:
        # the grin: the lower teeth standing up outside the upper lip, the upper hanging over the lower, the line
        # of the mouth turned up behind
        stroke(draw, at(_turn([(12.8, 0.6), (10.0, 1.1), (6.0, 1.1), (1.0, 1.0), (-1.6, 0.4), (-2.8, -0.8)], hinge[0], hinge[1], up)), 1.0,
               CAI_INK)
        _cai_teeth(draw, at, [(12.0, 1.3), (9.0, 1.4), (6.0, 1.3), (3.0, 1.2)], -2.0, 0.68)
        _cai_teeth(draw, at, [(10.5, 0.9), (7.5, 1.0), (4.5, 0.9)], 1.8, 0.68)
    for du in (-0.5, 0.5):
        (nx_, ny_), = at(_turn([(11.8 + du, -3.2)], hinge[0], hinge[1], up))
        Ell(nx_, ny_, 0.42 * k, 0.32 * k).draw(draw, fill=CAI_INK)
    (ex, ey), = at(_turn([(1.6, -5.8)], hinge[0], hinge[1], up))
    _cai_eye(draw, ex, ey, k * 1.05, d, lid, glare)
    return lambda p: at(_turn(p, hinge[0], hinge[1], up))


def _cai_top(u):
    """How high the back stands over the body's middle at `u` along it."""
    return -6.3 + 0.022 * (u - 1.0) ** 2


def _cai_tail(draw, at, pts, w0=4.8, w1=0.9, crest=1.0, far=False):
    """The tail along `pts` (the body's frame), tapering, a saw of a crest along its top, dark bands across it."""
    tp = spline(pts, closed=False, n=5)
    n = len(tp)
    widths = [w0 + (w1 - w0) * (i / float(n - 1)) ** 0.9 for i in range(n)]
    shapes = [Limb(at(tp), widths)]
    bands = []
    for i in range(2, int(n * 0.7), 3):
        (u0, v0), (u1, v1) = tp[i - 1], tp[i + 1]
        tu, tv = u1 - u0, v1 - v0
        ln = math.hypot(tu, tv) or 1.0
        nu, nv = tv / ln, -tu / ln            # toward the tail's top, in the body's frame
        if nv > 0:
            nu, nv = -nu, -nv
        w = widths[i]
        u, v = tp[i]
        shapes.append(Poly(at(lock(u + nu * w * 0.7, v + nv * w * 0.7, nu * (1.4 + w * 0.45) * crest - tu / ln * 1.0,
                                   nv * (1.4 + w * 0.45) * crest - tv / ln * 1.0, 0.9 + w * 0.12, 0.15))))
        if i % 2 == 0:
            bands.append((Poly(at([(u - tu / ln * 0.9 + nu * 6, v - tv / ln * 0.9 + nv * 6), (u + tu / ln * 0.9 + nu * 6, v + tv / ln * 0.9 + nv * 6),
                                   (u + tu / ln * 0.9 - nu * w * 0.3, v + tv / ln * 0.9 - nv * w * 0.3),
                                   (u - tu / ln * 0.9 - nu * w * 0.3, v - tv / ln * 0.9 - nv * w * 0.3)])), CAI_BAND))
    mass(draw, shapes, CAI_FAR if far else CAI, sh=(1.4, 1.4), hi=(0.8, 0.8), line_col=CAI_INK, patches=bands)


def _caiman_side(draw, g, cx, base, d):
    step = g.step
    high = g.k(0.0, 0.0, 0.4, ready=1.4, strike=0.2, walk=1.0) + (0.7 if g.passing else 0.0)    # the high walk
    lunge = g.k(0.0, ready=-1.0, strike=0.6)
    bx = cx + d * (-1.6 + lunge)
    by = base - 7.6 - high
    lean = g.k(0.0, 0.0, -1.0, ready=-3.0, strike=3.0, walk=step * 2.6)
    at = frame_at(bx, by, d * lean, d)

    def leg(near, front):
        col = CAI if near else CAI_FAR
        u0 = (6.6 if front else -7.4) + (0.0 if near else 1.6)
        (hx0, hy0), = at([(u0, 1.4)])
        pair = 1.0 if (front == near) else -1.0          # diagonal pairs: the near fore with the far hind
        if g.strike:
            fx, lift = hx0 + d * (3.8 if front else -3.4), 0.0
        elif g.ready:
            fx, lift = hx0 + d * (0.6 if front else -2.4), 0.0
        else:
            sw = pair * step * 4.4
            fx = hx0 + d * ((2.0 if front else -1.6) + sw)
            lift = 2.8 if (g.walking and pair * step > 0) else 0.0
        fy = base - 1.1 - lift - (0.0 if near else 0.7)
        if front:
            knee = ((hx0 + fx) / 2.0 + d * 1.8, (hy0 + fy) / 2.0 - 1.2)
        else:
            knee = ((hx0 + fx) / 2.0 - d * 2.6, (hy0 + fy) / 2.0 - 1.4)
        _cai_foot(draw, fx, fy, d, far=not near, k=1.0 if near else 0.9)
        mass(draw, Limb([(hx0, hy0), knee, (fx - d * 0.4, fy - 0.6)], [3.8 if front else 4.4, 3.0, 2.2]), col, sh=(1.0, 0.6),
             hi=(0.7, 0.7) if near else None, lw=1.1, line_col=CAI_INK)

    leg(False, False)
    leg(False, True)
    tw = g.k(0.0, 0.3, 0.6, walk=step * 1.8)
    tail = _pick(g, [(-9.6, -1.6), (-13.8, -1.6 + tw * 0.5), (-17.6, 0.2 + tw), (-20.0, 3.4 + tw * 0.6), (-20.2, 5.8), (-18.6, 6.8)],
                 ready=[(-9.6, -1.8), (-13.2, -3.8), (-16.6, -4.2), (-18.8, -2.0), (-19.0, 1.6), (-17.6, 3.8)],
                 strike=[(-9.6, -1.4), (-14.2, -0.6), (-18.0, 1.4), (-20.4, 4.4), (-20.8, 6.4)])
    _cai_tail(draw, at, tail, crest=g.k(1.0, ready=1.25, strike=1.1))
    breath = g.breath * 0.45
    body = [Poly(at(spline([(-11.0, -0.6), (-9.0, -4.4), (-4.0, -5.9 - breath), (2.0, -6.3 - breath), (7.0, -5.7), (10.8, -3.6), (11.6, 0.8),
                            (8.0, 3.6), (1.0, 4.6 + breath), (-6.0, 4.2), (-10.6, 2.6)], n=4)))]
    body += [Poly(at(lock(u, _cai_top(u) + 0.9, -0.3, -2.0, 1.25, 0.25))) for u in (-8.2, -5.0, -1.8, 1.4, 4.6, 7.6)]
    belly = Poly(at([(-13.0, 2.4), (-6.0, 2.8), (2.0, 3.2), (9.0, 2.4), (13.0, 1.0), (13.0, 9.0), (-13.0, 9.0)]))
    bands = [(Poly(at([(u - 1.3, -8.0), (u + 1.1, -8.0), (u + 0.5, -1.6), (u - 0.5, -0.4), (u - 1.6, -1.8)])), CAI_BAND) for u in (-6.6, -1.6, 3.4)]
    rows = [(Poly(at(oval(u, _cai_top(u) + 2.6, 1.2, 0.8))), CAI_DK) for u in (-6.6, -3.4, -0.2, 3.0, 6.0)]
    (gx, gy), = at([(-1.0, -4.4)])
    mass(draw, body, CAI, sh=(2.0, 2.0), hi=(1.1, 1.1), gloss=(gx, gy, 4.4, 1.1), line_col=CAI_INK,
         patches=[(belly, CAI_BELLY, shade(CAI_BELLY, 1.0))] + bands + rows)
    # the head on a thick neck before the shoulders: lazy and low standing, thrown up to bask, drawn back to hiss,
    # thrust out low to snap
    hdx = 9.8 + g.k(0.0, ready=-0.8, strike=0.0)
    hdy = -1.8 + g.k(0.0, -0.4, -1.0, ready=-2.2, strike=0.6)
    tilt = g.k(0.0, -5.0, -14.0, ready=-18.0, strike=4.0, walk=-3.4 * step)
    gape = g.k(0.0, 0.3, 0.95, ready=1.1, strike=0.12)
    lid = g.k(0.55, 0.7, 1.0, ready=0.1, strike=0.25, walk=0.5)
    (hx, hy), = at([(hdx, hdy)])
    leg(True, False)
    hat = _cai_head_side(draw, g, hx, hy, d, tilt, CAI_K, gape, lid, glare=g.k(0.0, ready=1.0, strike=1.0))
    leg(True, True)
    # the egret, riding on the shoulders
    (ex, ey), = at([(-0.6, _cai_top(-0.6) + 0.6)])
    hop = g.k(0.0, strike=8.0, ready=0.6)
    _egret(draw, ex - d * g.k(0.0, strike=1.6), ey - hop, d, EGRET_K, wings=g.k(0.0, 0.0, 0.7, ready=1.0, strike=1.0),
           peck=g.k(0.0, 0.9, 0.0, walk=0.3 * abs(step)), alarm=g.k(0.0, ready=1.0, strike=0.6))
    if g.strike:
        (sx, sy), = hat([(8.6, 0.8)])
        snap(draw, sx, sy, 0.0 if d > 0 else 180.0, r=2.8, col=(255, 252, 232), rim=CAI_DK)
    if g.ready:
        dust(draw, bx - d * 13.0, base - 0.6, k=0.34, col=(226, 196, 150))


def _cai_face(draw, g, hx, hy, k, gape=0.0, lid=0.5, glare=0.0):
    """The head coming at the camera, seen a little from above: a long snout down the screen from a broad skull to a
    knob of nostrils, nearest and lowest; the eyes up on their bumps either side of the skull at the back; the mouth's
    line round the snout's edge with a grin of teeth up and down along it, the cream lower jaw showing under its tip;
    `gape` drops the lower jaw on its red inside. (hx, hy) is the snout's tip."""
    def H(u, v):
        return (hx + u * k, hy + v * k)

    def P(pts):
        return Poly([H(u, v) for (u, v) in pts])

    jaw = gape * 2.8
    # the lower jaw: a cream U under the snout's edge, dropped open to bite
    chin = P(spline([(-5.2, -9.0), (-4.8, -3.0 + jaw * 0.5), (-3.0, 0.8 + jaw), (0.0, 2.0 + jaw), (3.0, 0.8 + jaw), (4.8, -3.0 + jaw * 0.5),
                     (5.2, -9.0), (0.0, -4.0)], n=4))
    mass(draw, chin, CAI, sh=(0.8, 1.0), hi=None, lw=1.1, line_col=CAI_INK,
         patches=[(P(spline([(-4.8, -3.6 + jaw * 0.5), (-2.8, 0.0 + jaw), (0.0, 1.0 + jaw), (2.8, 0.0 + jaw), (4.8, -3.6 + jaw * 0.5),
                             (4.8, 6.0 + jaw), (-4.8, 6.0 + jaw)], n=4)), CAI_BELLY)])
    if gape > 0.15:
        inside = P(spline([(-5.0, -7.0), (-4.2, -2.6), (-2.4, -0.4), (0.0, 0.2), (2.4, -0.4), (4.2, -2.6), (5.0, -7.0), (4.0, -2.8 + jaw * 0.5),
                           (2.4, -0.4 + jaw * 0.85), (0.0, 0.4 + jaw * 0.9), (-2.4, -0.4 + jaw * 0.85), (-4.0, -2.8 + jaw * 0.5)], n=4))
        mass(draw, inside, CAI_MOUTH, sh=None, hi=None, lw=0.9)
        Ell(*H(0.0, -0.8 + jaw * 0.6), 2.2 * k, 0.9 * k).draw(draw, fill=CAI_TONGUE)
        for s in (-1, 1):
            for (u, v) in ((1.6, -0.2), (3.4, -1.4), (4.6, -3.6)):
                (rx, ry) = H(s * u, v + jaw * (0.9 - u * 0.08))
                fang(draw, rx, ry, 0.0, -1.3 * k, 0.55 * k)
    # the head: the skull at the back, broad, the eyes up on bumps at its corners; the snout long and narrower down
    # the screen to its rounded tip and the knob of nostrils on it
    head = P(spline([(0.0, -18.0), (4.8, -17.4), (6.8, -15.0), (6.2, -11.6), (4.8, -9.0), (4.4, -5.0), (3.8, -1.4), (2.2, 0.4), (0.0, 0.8),
                     (-2.2, 0.4), (-3.8, -1.4), (-4.4, -5.0), (-4.8, -9.0), (-6.2, -11.6), (-6.8, -15.0), (-4.8, -17.4)], n=4))
    bumps = [P(oval(s * 4.6, -16.6, 2.7, 2.5)) for s in (-1, 1)]
    knob = P(oval(0.0, -1.4, 2.4, 1.6))
    mass(draw, [head, knob] + bumps, CAI, sh=(1.8, 1.6), hi=(1.0, 1.0), gloss=H(-2.4, -13.6) + (2.0 * k, 0.8 * k), line_col=CAI_INK,
         patches=[(P(oval(0.0, -12.4, 1.8, 1.1)), CAI_BAND), (P(oval(-2.6, -8.4, 0.9, 0.7, 30.0)), CAI_BAND),
                  (P(oval(2.6, -8.4, 0.9, 0.7, -30.0)), CAI_BAND), (P(spline([(-2.4, -10.0), (2.4, -10.0), (2.8, -3.0), (0.0, -2.2), (-2.8, -3.0)], n=3)),
                                                                     lit(CAI, 0.35), CAI)])
    if gape <= 0.15:
        # the grin round the snout's edge, a tooth up and a tooth down by turns along it
        lip = [H(-5.0, -9.4), H(-4.4, -4.6), H(-3.6, -1.0), H(-2.0, 0.4), H(0.0, 0.8), H(2.0, 0.4), H(3.6, -1.0), H(4.4, -4.6), H(5.0, -9.4)]
        stroke(draw, lip, 1.0, CAI_INK)
        for s in (-1, 1):
            for i, (u, v) in enumerate(((1.4, 0.6), (3.2, -0.6), (4.2, -3.0), (4.7, -6.2))):
                (rx, ry) = H(s * u, v)
                up_tooth = i % 2 == 1
                fang(draw, rx, ry, s * 0.2 * k, (-1.7 if up_tooth else 1.6) * k, 0.6 * k)
    for s in (-1, 1):
        Ell(*H(s * 0.9, -1.8), 0.5 * k, 0.4 * k).draw(draw, fill=CAI_INK)
        _cai_eye(draw, *H(s * 4.6, -16.8), k=k * 0.92, side=0, lid=lid, glare=glare)
        if lid < 0.95:
            # the scowl: a heavy brow over each, drawn down toward the middle
            brow(draw, *H(s * 7.0, -19.0), *H(s * 2.4, -17.4 + glare * 0.4), 0.9 * k, 0.35 * k, CAI_INK)


def _caiman_front(draw, g, cx, base):
    step = g.step
    sway = g.k(0.0, walk=step * 1.4)
    high = g.k(0.0, 0.0, 0.4, ready=1.6, strike=0.2, walk=1.0) + (0.7 if g.passing else 0.0)
    by = base - 9.0 - high
    # the tail beyond, out behind and round to one side to lie on the ground, its crest up
    tw = g.k(0.0, 0.4, 0.8, ready=1.4, strike=-0.6, walk=step * 1.2)
    at0 = frame_at(0.0, 0.0)
    _cai_tail(draw, at0, [(cx + 3.0, by - 6.4), (cx + 11.0, by - 7.6 - tw), (cx + 17.6, by - 4.4), (cx + 20.0 + tw * 0.6, by + 0.6),
                          (cx + 18.6, by + 4.4)], w0=4.0, w1=0.9, far=True)
    # the hind legs beyond, splayed, darker
    for s in (-1, 1):
        lift = 1.0 if step * s > 0 else 0.0
        fx, fy = cx + s * 14.0, by + 2.2 - lift
        _cai_foot(draw, fx, fy, 0, far=True, k=0.75, s=s)
        mass(draw, Limb([(cx + s * 7.0, by - 4.0), (cx + s * 12.6, by - 4.2 - lift), (fx, fy - 0.6)], [2.8, 2.4, 1.9]), CAI_FAR, sh=(0.8, 0.4),
             hi=None, lw=1.0, line_col=CAI_INK)
    # the back behind the head: a hump of rows of scutes standing up along its top
    breath = g.breath * 0.5
    hx0 = cx + sway * 0.3
    hump = [Poly(oval(hx0, by - 4.2, 12.4, 6.6 + breath))]
    hump += [Poly(lock(hx0 + u, by - 10.0 - breath + abs(u) * 0.16, 0.0, -2.0, 1.2, 0.2)) for u in (-7.0, -3.5, 0.0, 3.5, 7.0)]
    bands = [(Poly(oval(hx0 + u, by - 7.4 + abs(u) * 0.2, 1.4, 0.9)), CAI_DK) for u in (-8.6, -4.6, 4.6, 8.6)]
    bands += [(Poly([(hx0 - 12.0, by - 5.0), (hx0 + 12.0, by - 5.0), (hx0 + 12.0, by - 3.4), (hx0 - 12.0, by - 3.4)]), CAI_BAND)]
    mass(draw, hump, CAI, sh=(1.8, 1.8), hi=(1.0, 1.0), line_col=CAI_INK, patches=bands)
    # the egret on the back, beyond the head, turned to one side
    hop = g.k(0.0, strike=7.0, ready=0.6)
    _egret(draw, hx0 + 8.6, by - 8.4 - hop, -1, EGRET_K, wings=g.k(0.0, 0.0, 0.7, ready=1.0, strike=1.0), peck=g.k(0.0, 0.9, 0.0),
           alarm=g.k(0.0, ready=1.0, strike=0.6))
    # the fore legs, bowed out to the tile's edges
    for s in (-1, 1):
        lift = 1.6 if step * s < 0 else 0.0
        spread = g.k(16.2, ready=17.0, strike=16.6)
        fx, fy = cx + s * spread, base - 1.4 - lift
        _cai_foot(draw, fx, fy, 0, k=1.0, s=s)
        elbow = (cx + s * (spread - 1.0), by - 0.6 - lift)
        mass(draw, Limb([(cx + s * 7.0 + sway * 0.5, by + 1.0), elbow, (fx, fy - 0.8)], [3.8, 3.1, 2.3]), CAI, sh=(1.0, 0.6), hi=None, lw=1.1,
             line_col=CAI_INK)
    k = g.k(CAI_K * 0.92, ready=CAI_K * 0.92, strike=CAI_K)
    hx = cx + sway
    gape = g.k(0.0, 0.3, 0.95, ready=1.1, strike=0.1)
    hy = base - 5.4 - high * 0.5 - gape * 3.0 + g.k(0.0, -0.4, -0.8, ready=-0.6, strike=1.2)
    _cai_face(draw, g, hx, hy, k, gape=gape, lid=g.k(0.55, 0.7, 1.0, ready=0.1, strike=0.25, walk=0.5),
              glare=g.k(0.0, ready=1.0, strike=1.0))
    if g.strike:
        snap(draw, hx - 7.4, hy - 2.0, 160.0, r=2.6, col=(255, 252, 232), rim=CAI_DK)
        snap(draw, hx + 7.4, hy - 2.0, 20.0, r=2.6, col=(255, 252, 232), rim=CAI_DK)
    if g.ready:
        dust(draw, cx - 12.0, base - 0.4, k=0.34, col=(226, 196, 150))


def _caiman_back(draw, g, cx, base):
    step = g.step
    sway = g.k(0.0, walk=step * 2.2)
    high = g.k(0.0, 0.0, 0.4, ready=1.6, strike=0.2, walk=1.0) + (0.7 if g.passing else 0.0)
    by = base - 7.0 - high
    rear = g.k(0.0, 0.4, 1.6, ready=2.8, strike=-1.2)
    # beyond: the fore legs splayed out from under the shoulders, the head at the far end of a long back with its
    # snout pointing away up the screen, the eye bumps either side of the skull and a sliver of each amber eye
    hx = cx - sway * 0.6
    hy = by - 17.6 - rear
    for s in (-1, 1):
        lift = 1.2 if step * s > 0 else 0.0
        fx, fy = cx + s * 12.6, by - 9.0 - lift
        _cai_foot(draw, fx, fy, 0, far=True, k=0.72, s=s)
        mass(draw, Limb([(cx + s * 5.0, by - 12.4), (cx + s * 10.8, by - 13.0 - lift), (fx, fy - 0.6)], [2.5, 2.1, 1.7]), CAI_FAR, sh=(0.8, 0.4),
             hi=None, lw=1.0, line_col=CAI_INK)
    k = CAI_K * 0.8
    snout = Poly(spline([(hx - 3.8 * k, hy - 1.0 * k), (hx - 2.8 * k, hy - 7.0 * k - rear * 0.4), (hx, hy - 8.6 * k - rear * 0.6),
                         (hx + 2.8 * k, hy - 7.0 * k - rear * 0.4), (hx + 3.8 * k, hy - 1.0 * k)], n=4))
    skull = [snout, Poly(oval(hx, hy, 6.0 * k, 4.0 * k))] + [Poly(oval(hx + s * 4.8 * k, hy - 1.6 * k, 2.5 * k, 2.3 * k)) for s in (-1, 1)]
    mass(draw, skull, CAI, sh=(1.4, 1.4), hi=(0.9, 0.9), line_col=CAI_INK,
         patches=[(Poly(oval(hx, hy - 5.2 * k, 1.3 * k, 1.0 * k)), CAI_BAND)])
    if g.strike:
        snap(draw, hx, hy - 10.0 * k, -90.0, r=2.6, col=(255, 252, 232), rim=CAI_DK)
    # the back, long, running up the screen from the hips to the neck: a ridge of scutes down its spine in dark
    # chevrons, a row of them along each flank standing out from its line, a dark band across
    breath = g.breath * 0.5
    cb = cx + sway * 0.5
    body = [Poly(spline([(cb - 9.4, by + 4.6), (cb - 10.0, by + 0.0), (cb - 9.0, by - 6.0), (cb - 7.6, by - 11.4), (cb - 5.0, by - 15.4),
                         (cb - 3.0, by - 17.0), (cb + 3.0, by - 17.0), (cb + 5.0, by - 15.4), (cb + 7.6, by - 11.4), (cb + 9.0, by - 6.0),
                         (cb + 10.0, by + 0.0), (cb + 9.4, by + 4.6), (cb, by + 6.0 + breath)], n=4))]
    for s in (-1, 1):
        body += [Poly(lock(cb + s * (8.6 + v * 0.07), by + v, s * 1.9, -0.9, 1.0, 0.2)) for v in (-9.0, -4.6, -0.2, 3.6)]
    marks = []
    for i in range(6):
        v = by - 14.0 + i * 3.4
        w = 2.4 + min(i, 3) * 0.5
        x0 = cb
        marks.append((Poly([(x0 - w, v + 1.4), (x0, v - 0.4), (x0 + w, v + 1.4), (x0 + w * 0.6, v + 2.2), (x0, v + 1.0), (x0 - w * 0.6, v + 2.2)]),
                      CAI_DK))
    bands = [(Poly([(cb - 11.0, by + v), (cb + 11.0, by + v), (cb + 11.0, by + v + 1.4), (cb - 11.0, by + v + 1.4)]), CAI_BAND) for v in (-8.6, -1.4)]
    mass(draw, body, CAI, sh=(2.0, 2.0), hi=(1.1, 1.1), gloss=(cb - 5.0, by - 8.0, 1.6, 3.4), line_col=CAI_INK, patches=bands + marks)
    # the egret on the shoulders, turned to one side
    hop = g.k(0.0, strike=7.0, ready=0.6)
    _egret(draw, cx - 4.0 - sway * 0.3, by - 9.6 - hop, 1, EGRET_K, wings=g.k(0.0, 0.0, 0.7, ready=1.0, strike=1.0), peck=g.k(0.0, 0.9, 0.0),
           alarm=g.k(0.0, ready=1.0, strike=0.6))
    # the hind legs nearest, bowed out either side
    for s in (-1, 1):
        lift = 1.6 if step * s < 0 else 0.0
        fx, fy = cx + s * 14.6, base - 1.3 - lift
        _cai_foot(draw, fx, fy, 0, k=1.0, s=s)
        mass(draw, Limb([(cx + s * 7.2, by + 2.0), (cx + s * 13.8, by - 1.2 - lift), (fx, fy - 0.8)], [3.8, 3.0, 2.3]), CAI, sh=(1.0, 0.6),
             hi=None, lw=1.1, line_col=CAI_INK)
    # the tail, nearest of all: out from under the rump toward us and away to one side along the ground, its crest
    # along its top
    tw = g.k(0.0, 0.6, 1.2, ready=1.8, strike=-0.8, walk=step * 2.6)
    at0 = frame_at(0.0, 0.0)
    _cai_tail(draw, at0, [(cx + 1.0 + sway * 0.5, by + 3.4), (cx - 1.0 - tw * 0.4, base - 2.6), (cx - 6.6 - tw, base - 1.4), (cx - 12.4 - tw, base - 2.2),
                          (cx - 14.8 - tw * 0.6, base - 5.2)], w0=4.6, w1=0.9)
    if g.ready:
        dust(draw, cx + 12.0, base - 0.4, k=0.34, col=(226, 196, 150))


def draw_mob_caiman(draw, ox, oy, direction, frame):
    d, back, base, cx, _ = _setup(ox, oy, direction, frame, bob=STILL)
    g = Gait(frame)
    if d:
        _caiman_side(draw, g, cx, base, d)
    elif back:
        _caiman_back(draw, g, cx, base)
    else:
        _caiman_front(draw, g, cx, base)


# ===================================================================
# DART FROG -- the orchid glades' mob: small and sitting up, cobalt blue blotched yellow, the brightest
# mob in the world on purpose; it hops, and it spits poison from a few cells off
# ===================================================================

# Quick, four to a camp, and it shoots. Cobalt over the glades' green is the brightest thing on the ground,
# the yellow blotches bolder still. Not the Mudslinger (the roster's brown-green swamp frog) nor the Giant
# Toad (big, warty, olive, a lily pad on its crown). A chibi of a poison frog (2026-12-10, `mob_kit`): drawn
# half again its size (`FROG_K`: a frog's size is a pin from a screen away), its head and body one mass with
# the thigh folded into it under a crease, **two great glossy black eyes bulging on top under blue lids
# drawn down in a smug scowl**, a smirk turned up at one corner, bold yellow blotches lined dark, a wet gloss
# down its back, and the poison frog's toes, each ending in a round pad. It hops (crouched to spring,
# aloft stretched out, landing on its hands); idles with a blink and then **licks its own eyeball**; puffs its
# throat and cheeks full of poison to aim, a violet glow at its lips; and spits, its mouth wide.
FROG = (40, 98, 236)
FROG_DK = (24, 58, 160)
FROG_FAR = (30, 74, 190)
FROG_SPOT = (255, 216, 40)
FROG_SPOT_RIM = (22, 34, 92)
FROG_BELLY = (96, 150, 250)
FROG_THROAT = (150, 190, 255)
FROG_EYE = (16, 16, 30)
FROG_SHEEN = (92, 108, 170)
FROG_INK = (16, 26, 84)
FROG_TONGUE = (250, 120, 160)
FROG_MOUTH = (96, 28, 84)
FROG_VENOM = (200, 110, 255)
FROG_VENOM_RIM = (88, 30, 140)
FROG_K = 1.5        # drawn half again its size, about its feet: a frog's size is a pin


def _frog_pad_toes(draw, x, y, ang0, ang1, n, ln, k, col=FROG, far=False, pad=0.95):
    """Thin toes fanned from (x, y) between `ang0` and `ang1` degrees (0 to the right, 90 down), each ending in a
    round pad: the poison frog's sticky fingers."""
    c = FROG_FAR if far else col
    for i in range(n):
        a = math.radians(ang0 + (ang1 - ang0) * (i / float(max(1, n - 1))))
        tx, ty = x + math.cos(a) * ln * k, y + math.sin(a) * ln * k
        mass(draw, [Limb([(x, y), (tx, ty)], [0.55 * k, 0.4 * k]), Poly(oval(tx, ty, pad * k * 0.62, pad * k * 0.55))], c, sh=None, hi=None,
             line_col=FROG_INK, lw=0.6)


def _frog_eye(draw, x, y, r, side, lid=0.35, glare=0.0, shut=False):
    """A great glossy black bead (no white: not the roster's eye) on its bump, a sheen along its top and a glint,
    under a blue lid whose edge comes down toward the snout (`side`, 0 head-on where it slants to the middle
    by `glare`), `lid` how far down it is."""
    ring = Ell(x, y, r, r * 0.95)
    if shut:
        ring.draw(draw, fill=FROG)
        stroke(draw, [(x - r * 0.85, y - r * 0.05), (x, y + r * 0.45), (x + r * 0.85, y - r * 0.05)], 0.85, FROG_INK)
        return
    mass(draw, ring, FROG_EYE, sh=None, hi=(0.7, 0.8), hi_tone=FROG_SHEEN, line_col=FROG_INK, lw=0.7)
    Ell(x - r * 0.38, y - r * 0.36, r * 0.32, r * 0.28).draw(draw, fill=(255, 255, 255))
    Ell(x + r * 0.34, y + r * 0.4, r * 0.14, r * 0.12).draw(draw, fill=(200, 210, 255))
    # the lid, the body's own blue, its edge one line
    drop = 2.0 * r * lid
    slope = r * 0.9 * glare
    if side:
        eb, ef = y - r + drop - slope * 0.5, y - r + drop + slope * 0.5
        x0, x1 = x - side * (r + 0.5), x + side * (r + 0.5)
    else:
        eb = ef = y - r + drop
        x0, x1 = x - (r + 0.5), x + (r + 0.5)
    layer = draw.sub()
    Poly([(x0, y - r - 1.0), (x1, y - r - 1.0), (x1, ef), (x0, eb)]).draw(layer, fill=FROG)
    clip = draw.sub()
    Ell(x, y, r - 0.1, r * 0.95 - 0.1).draw(clip, fill=(255, 255, 255))
    draw.merge(layer, clip=clip)
    pts = []
    for i in range(11):
        t = i / 10.0
        xx, yy = x0 + (x1 - x0) * t, eb + (ef - eb) * t
        q = (yy - y) / (r * 0.95)
        if abs(q) < 1.0 and abs(xx - x) <= r * math.sqrt(1.0 - q * q):
            pts.append((xx, yy))
    if len(pts) > 1:
        stroke(draw, pts, 0.85, FROG_INK)


def _frog_spot(at, u, v, rx, ry, deg=0.0):
    return (Poly(at(oval(u, v, rx, ry, deg))), FROG_SPOT, shade(FROG_SPOT, 1.0))


def _frog_spit(draw, x, y, ang, k=1.0):
    """The poison leaving its lips at (x, y) along `ang`: a flash, a fat violet glob ahead of it and two drops flung
    either side."""
    a = math.radians(ang)
    ca, sa = math.cos(a), math.sin(a)
    burst(draw, x, y, 2.8 * k, FROG_VENOM, points=5, rot=ang + 18.0, strength=0.9, rim=FROG_VENOM_RIM, fat=1.4)
    for (t, side, r) in ((3.0, 0.0, 1.9), (1.8, 1.9, 0.8), (1.6, -1.8, 0.7)):
        px, py = x + (ca * t - sa * side) * k, y + (sa * t + ca * side) * k
        Ell(px, py, (r + 0.5) * k, (r + 0.5) * k).draw(draw, fill=FROG_VENOM_RIM)
        Ell(px, py, r * k, r * k).draw(draw, fill=FROG_VENOM)
        Ell(px - r * 0.35 * k, py - r * 0.35 * k, r * 0.38 * k, r * 0.32 * k).draw(draw, fill=(250, 232, 255))


def _frog_side(draw, g, cx, base, d):
    K = FROG_K
    step = g.step
    # the hop: crouched to spring (1), aloft (2, the highest), landing on its hands (3)
    hop = g.k(0.0, ready=0.0, strike=0.8, walk=(0.0, 1.6, 7.6, 2.2)[g.frame])
    lean = g.k(0.0, 0.0, -4.0, ready=4.0, strike=-10.0, walk=(0.0, -18.0, -2.0, 14.0)[g.frame])
    sq = g.k(1.0, 1.0, 1.04, ready=0.9, strike=1.06, walk=(1.0, 1.08, 1.02, 0.96)[g.frame])
    bx = cx + d * g.k(-0.6, ready=-1.4, strike=0.8, walk=(-0.6, -1.4, 0.0, 1.2)[g.frame])
    by = base - hop
    at0 = frame_at(bx, by, d * lean, d, K)

    def at(pts):
        return at0([(u, v * sq) for (u, v) in pts])

    air = g.walking and g.frame in (1, 2, 3) and hop > 1.6
    flying = g.walking and g.frame == 2
    puff = g.k(0.0, 0.0, 0.0, ready=1.0, strike=0.3)
    gape = g.k(0.0, 0.0, 0.25, ready=0.0, strike=1.0)
    lid = g.k(0.4, 0.75, 0.4, ready=0.55, strike=0.3, walk=0.35)
    glare = g.k(0.6, 0.4, 0.6, ready=1.0, strike=1.0)
    lick = g.idle and g.t == 2

    # the far arm and the far hind foot, behind the body
    if flying:
        fh = at([(-6.0, -3.0), (-10.6, -2.4), (-13.0, -1.6)])
    elif g.walking and g.frame == 1:
        fh = at([(-5.4, -3.6), (-8.4, -1.6), (-8.0, -0.6)])
    elif g.walking and g.frame == 3:
        fh = at([(-5.4, -3.6), (-9.4, -4.4), (-11.6, -3.8)])
    else:
        fh = at([(-4.0, -2.0), (-1.2, -0.9), (1.4, -0.6)])
    mass(draw, Limb(fh, [1.6 * K, 1.2 * K, 0.8 * K]), FROG_FAR, sh=None, hi=None, line_col=FROG_INK, lw=0.9)
    _frog_pad_toes(draw, fh[-1][0], fh[-1][1], (0 if d > 0 else 180) + d * 10.0, (0 if d > 0 else 180) - d * 20.0, 3, 2.2, K * 0.8, far=True)
    if flying:
        fa = at([(4.6, -4.6), (8.6, -4.2), (11.0, -4.8)])
    elif g.walking and g.frame == 3:
        fa = at([(4.8, -4.6), (7.4, -2.2), (8.2, -0.8)])
    else:
        fa = at([(4.8, -4.6), (6.8, -2.6), (7.4, -0.9)])
    mass(draw, Limb(fa, [1.0 * K, 0.8 * K, 0.6 * K]), FROG_FAR, sh=None, hi=None, line_col=FROG_INK, lw=0.8)
    _frog_pad_toes(draw, fa[-1][0], fa[-1][1], (0 if d > 0 else 180) - d * 30.0, (0 if d > 0 else 180) + d * 40.0, 3, 1.7, K * 0.8, far=True)

    # the body and the head as one mass, the thigh folded into it under a crease; the throat swelling under the
    # chin to aim
    body = spline([(-8.2, -1.6), (-9.0, -5.0), (-6.6, -8.6), (-2.0, -10.8), (2.6, -12.6), (7.2, -12.2), (10.4, -9.8), (11.0, -7.4),
                   (9.6, -5.4 - puff * 0.6), (6.0, -3.8), (0.0, -1.2), (-5.0, -0.6)], n=5)
    shapes = [Poly(at(body)), Poly(at(oval(3.4, -13.2, 3.4, 3.2)))]
    if flying:
        thigh = Poly(at(oval(-5.6, -4.0, 4.6, 2.6, -8.0)))
    else:
        thigh = Poly(at(oval(-3.2, -3.4, 5.0, 2.8, -6.0)))
    shapes.append(thigh)
    if puff > 0.05:
        shapes.append(Poly(at(oval(6.6, -3.6 + puff * 0.6, 3.8 * puff + 0.4, 2.8 * puff + 0.3))))
        shapes.append(Poly(at(oval(8.0, -7.6, 2.6 * puff, 2.0 * puff))))
    spots = [_frog_spot(at, -5.6, -6.4, 2.1, 1.5, -30.0), _frog_spot(at, -1.6, -9.0, 1.7, 1.2, -20.0), _frog_spot(at, 7.4, -10.6, 1.2, 0.9),
             _frog_spot(at, -4.4, -3.4, 1.4, 1.0)]
    belly = (Poly(at([(-9.0, -0.4), (0.0, -1.6), (6.0, -3.6), (10.0, -5.4), (12.0, 2.0), (-9.0, 2.0)])), FROG_BELLY)
    cheek = (Poly(at(oval(7.6, -7.6, 2.4, 1.6, -10.0))), lit(FROG, 0.45), FROG)
    throat = [(Poly(at(oval(6.6, -3.6 + puff * 0.6, 3.6 * puff + 0.3, 2.6 * puff + 0.2))), FROG_THROAT)] if puff > 0.05 else []
    (gx, gy), = at([(-2.6, -10.0)])
    mass(draw, shapes, FROG, sh=(1.6, 1.6), tone=FROG_DK, hi=(1.0, 1.0), line_col=FROG_INK, gloss=(gx, gy, 3.0 * K, 1.0 * K),
         patches=[belly, cheek] + spots + throat)
    # the crease where the thigh folds against the body
    stroke(draw, at(_bez((-7.6, -5.4), (-3.4, -6.6), (1.4, -3.4), 5)), 0.8, FROG_INK)
    # the near hind foot, its long toes forward on the ground (or trailing in the air)
    if flying:
        nh = at([(-8.6, -3.4), (-12.4, -2.2), (-14.2, -1.6)])
        _frog_pad_toes(draw, nh[-1][0], nh[-1][1], (0 if d > 0 else 180) + d * 160.0, (0 if d > 0 else 180) + d * 200.0, 3, 2.4, K * 0.85)
    elif g.walking and g.frame == 1:
        nh = at([(-7.2, -2.4), (-8.6, -1.0), (-6.0, -0.6)])
        _frog_pad_toes(draw, nh[-1][0], nh[-1][1], (0 if d > 0 else 180) - d * 4.0, (0 if d > 0 else 180) - d * 30.0, 3, 2.4, K * 0.85)
    elif g.walking and g.frame == 3:
        nh = at([(-8.0, -3.4), (-11.2, -4.6), (-13.0, -4.2)])
        _frog_pad_toes(draw, nh[-1][0], nh[-1][1], (0 if d > 0 else 180) + d * 170.0, (0 if d > 0 else 180) + d * 210.0, 3, 2.2, K * 0.85)
    else:
        nh = at([(-6.4, -1.0), (-2.0, -0.7), (1.6, -0.6)])
        _frog_pad_toes(draw, nh[-1][0], nh[-1][1], (0 if d > 0 else 180) + d * 6.0, (0 if d > 0 else 180) - d * 18.0, 3, 2.6, K * 0.85)
    mass(draw, Limb(nh, [1.5 * K, 1.1 * K, 0.7 * K]), FROG, sh=(0.6, 0.6), tone=FROG_DK, hi=None, line_col=FROG_INK, lw=0.9)
    # the mouth: a smirk turned up at its back; open on violet to spit
    if gape > 0.3:
        inside = at([(2.8, -6.8), (11.4, -8.8), (10.2, -4.0)])
        mass(draw, Poly(inside), FROG_MOUTH, sh=None, hi=None, line_col=FROG_INK, lw=0.9)
        (vx, vy), = at([(5.0, -6.2)])
        glow(draw, vx, vy, 2.6 * K, FROG_VENOM, strength=0.9)
    else:
        stroke(draw, at([(10.8, -6.8), (7.6, -6.2), (4.2, -6.4), (2.2, -7.4)]), 1.0, FROG_INK)
        stroke(draw, at([(2.2, -7.4), (1.8, -8.4)]), 0.75, FROG_INK)
    (nx_, ny_), = at([(10.0, -9.8)])
    Ell(nx_, ny_, 0.4 * K, 0.32 * K).draw(draw, fill=FROG_INK)
    if puff > 0.5:
        (vx, vy), = at([(10.6, -6.6)])
        glow(draw, vx, vy, 1.8 * K, FROG_VENOM, strength=0.8)
        Ell(vx, vy, 0.8 * K, 0.6 * K).draw(draw, fill=FROG_VENOM)
    # the near arm, its hand planted before it (reaching out to land, forward in the air)
    if flying:
        na = at([(4.2, -4.0), (8.0, -3.0), (10.6, -3.6)])
        ta = ((0 if d > 0 else 180) - d * 20.0, (0 if d > 0 else 180) + d * 30.0)
    elif g.walking and g.frame == 3:
        na = at([(4.2, -4.0), (6.8, -2.0), (7.6, -0.7)])
        ta = ((0 if d > 0 else 180) - d * 10.0, (0 if d > 0 else 180) + d * 50.0)
    elif g.strike:
        na = at([(4.2, -4.0), (5.4, -2.0), (5.6, -0.7)])
        ta = ((0 if d > 0 else 180) - d * 10.0, (0 if d > 0 else 180) + d * 50.0)
    else:
        na = at([(4.2, -4.0), (5.8, -2.2), (6.0, -0.8)])
        ta = ((0 if d > 0 else 180) - d * 10.0, (0 if d > 0 else 180) + d * 34.0)
    mass(draw, Limb(na, [1.1 * K, 0.85 * K, 0.6 * K]), FROG, sh=(0.5, 0.5), tone=FROG_DK, hi=None, line_col=FROG_INK, lw=0.85)
    _frog_pad_toes(draw, na[-1][0], na[-1][1], ta[0], ta[1], 3, 1.8, K * 0.85)
    # the eye, up on its bump: licked at idle's peak
    (ex, ey), = at([(3.6, -13.0)])
    _frog_eye(draw, ex, ey, 2.7 * K, d, lid=lid, glare=glare, shut=lick)
    if lick:
        tongue = at(spline([(10.4, -7.2), (12.4, -9.4), (10.4, -13.0), (5.8, -14.0)], closed=False, n=4))
        stroke(draw, tongue, 2.4 * K * 0.62, shade(FROG_TONGUE, 2.0))
        stroke(draw, tongue, 1.6 * K * 0.62, FROG_TONGUE)
        (tx, ty) = tongue[-1]
        Ell(tx, ty, 1.3 * K * 0.62, 1.1 * K * 0.62).draw(draw, fill=FROG_TONGUE)
    if g.strike:
        (sx, sy), = at([(12.0, -6.8)])
        _frog_spit(draw, sx, sy, 0.0 if d > 0 else 180.0, k=1.0)


def _frog_front(draw, g, cx, base, back):
    K = FROG_K
    step = g.step
    hop = g.k(0.0, ready=0.0, strike=0.8, walk=(0.0, 1.6, 7.6, 2.2)[g.frame])
    sq = g.k(1.0, 1.0, 1.04, ready=0.88, strike=1.08, walk=(1.0, 0.88, 1.1, 0.94)[g.frame])
    wide = g.k(1.0, 1.0, 1.0, ready=1.08, strike=0.96, walk=(1.0, 1.08, 0.94, 1.06)[g.frame])
    by = base - hop
    flying = g.walking and g.frame == 2
    puff = g.k(0.0, ready=1.0, strike=0.3)
    gape = g.k(0.0, 0.0, 0.25, ready=0.0, strike=1.0)
    lid = g.k(0.4, 0.75, 0.4, ready=0.55, strike=0.3, walk=0.35)
    glare = g.k(0.6, 0.4, 0.6, ready=1.0, strike=1.0)
    lick = g.idle and g.t == 2

    def H(u, v):
        return (cx + u * K * wide, by + v * K * sq)

    def P(pts):
        return Poly([H(u, v) for (u, v) in pts])

    # the hind legs: folded out either side, the feet splayed out at the sides; hanging under it in the air
    for s in (-1, 1):
        if flying:
            leg = [H(s * 5.4, -3.6), H(s * 8.4, -1.0), H(s * 7.6, 2.2)]
            toes = (90 + s * 10.0, 90 + s * 50.0)
        elif g.walking and g.frame == 1:
            leg = [H(s * 5.6, -3.0), H(s * 9.4, -1.8), H(s * 8.2, -0.8)]
            toes = (90 - s * 70.0, 90 - s * 10.0)
        else:
            leg = [H(s * 6.0, -3.2), H(s * 9.6, -3.6), H(s * 9.0, -0.9)]
            toes = (90 - s * 70.0, 90 - s * 10.0)
        mass(draw, Limb(leg, [1.8 * K, 1.4 * K, 0.9 * K]), FROG_FAR if back else FROG, sh=(0.6, 0.6), tone=FROG_DK, hi=None, line_col=FROG_INK,
             lw=0.9, patches=[] if back else [(Poly(oval(leg[1][0], leg[1][1] - 0.4, 1.4 * K, 1.0 * K)), FROG_SPOT)])
        _frog_pad_toes(draw, leg[-1][0], leg[-1][1], toes[0], toes[1], 3, 2.2, K * 0.8)
    if back:
        # from behind: the rump nearest, blotched off its spine, the eyes' black backs bulging at the top corners
        body = P(spline([(0.0, -12.6), (5.4, -11.6), (8.4, -7.6), (8.6, -3.4), (6.6, -0.6), (0.0, 0.4), (-6.6, -0.6), (-8.6, -3.4), (-8.4, -7.6),
                         (-5.4, -11.6)], n=5))
        bumps = [P(oval(s * 5.2, -12.2, 3.2, 3.0)) for s in (-1, 1)]
        spots = [(P(oval(-3.8, -6.0, 2.0, 1.4, 20.0)), FROG_SPOT, shade(FROG_SPOT)), (P(oval(4.2, -4.4, 1.8, 1.3, -20.0)), FROG_SPOT, shade(FROG_SPOT)),
                 (P(oval(2.6, -9.0, 1.4, 1.0)), FROG_SPOT, shade(FROG_SPOT)), (P(oval(-5.6, -2.6, 1.3, 0.9)), FROG_SPOT, shade(FROG_SPOT))]
        mass(draw, [body] + bumps, FROG, sh=(1.6, 1.6), tone=FROG_DK, hi=(1.0, 1.0), line_col=FROG_INK, gloss=H(-3.0, -9.4) + (2.2 * K, 0.9 * K),
             patches=spots)
        for s in (-1, 1):
            (ex, ey) = H(s * 6.2, -12.8)
            mass(draw, Poly(oval(ex, ey, 2.0 * K, 1.8 * K)), FROG_EYE, sh=None, hi=(0.6, 0.6), hi_tone=FROG_SHEEN, line_col=FROG_INK, lw=0.7)
        if lick:
            # the tongue curled up over its head to the eye it licks
            tongue = spline([H(4.4, -9.6), H(9.0, -12.0), H(9.6, -15.6), H(6.6, -16.2)], closed=False, n=4)
            stroke(draw, tongue, 2.4 * K * 0.62, shade(FROG_TONGUE, 2.0))
            stroke(draw, tongue, 1.6 * K * 0.62, FROG_TONGUE)
            (tx, ty) = tongue[-1]
            Ell(tx, ty, 1.3 * K * 0.62, 1.1 * K * 0.62).draw(draw, fill=FROG_TONGUE)
        # the hind feet nearest of all, toes splayed back toward us
        for s in (-1, 1):
            (fx, fy) = H(s * 4.4, -1.0)
            _frog_pad_toes(draw, fx, fy, 90 - s * 60.0, 90 + s * 10.0, 3, 1.6, K * 0.8)
        if g.strike:
            _frog_spit(draw, cx + 1.0, by - 15.0 * K, -90.0, k=0.9)
        return
    # the body and head as one: wide at the haunches, the head as wide again, the eyes bulging on top
    body = P(spline([(0.0, -11.6), (5.6, -11.0), (8.2, -8.4), (8.0, -5.0), (8.8, -2.0), (6.6, 0.0), (0.0, 0.6), (-6.6, 0.0), (-8.8, -2.0),
                     (-8.0, -5.0), (-8.2, -8.4), (-5.6, -11.0)], n=5))
    bumps = [P(oval(s * 5.0, -11.8, 3.3, 3.1)) for s in (-1, 1)]
    shapes = [body] + bumps
    if puff > 0.05:
        shapes.append(P(oval(0.0, -3.8, 4.4 * puff + 1.0, 2.6 * puff + 0.6)))
        shapes += [P(oval(s * 7.4, -6.4, 2.0 * puff, 1.8 * puff)) for s in (-1, 1)]
    spots = [(P(oval(-6.0, -5.6, 1.5, 1.1, 30.0)), FROG_SPOT, shade(FROG_SPOT)), (P(oval(6.2, -4.8, 1.4, 1.0, -30.0)), FROG_SPOT, shade(FROG_SPOT)),
             (P(oval(-2.6, -9.4, 1.0, 0.7)), FROG_SPOT, shade(FROG_SPOT)), (P(oval(3.0, -9.6, 1.1, 0.7)), FROG_SPOT, shade(FROG_SPOT))]
    chest = (P(spline([(-3.8, -5.6), (0.0, -6.0), (3.8, -5.6), (4.4, 1.0), (-4.4, 1.0)], n=3)), FROG_BELLY)
    throat = [(P(oval(0.0, -3.8, 4.4 * puff + 1.0, 2.6 * puff + 0.6)), FROG_THROAT)] if puff > 0.05 else []
    mass(draw, shapes, FROG, sh=(1.6, 1.6), tone=FROG_DK, hi=(1.0, 1.0), line_col=FROG_INK, gloss=H(-3.6, -8.6) + (2.2 * K, 0.9 * K),
         patches=[chest] + spots + throat)
    # the mouth: a wide smirk across the face, one corner turned up; open on violet to spit
    if gape > 0.3:
        mass(draw, P(spline([(-5.6, -6.8), (0.0, -6.2), (5.6, -6.8), (3.6, -3.6), (0.0, -2.8), (-3.6, -3.6)], n=3)), FROG_MOUTH, sh=None, hi=None,
             line_col=FROG_INK, lw=0.9)
        glow(draw, *H(0.0, -4.6), 2.6 * K, FROG_VENOM, strength=0.9)
    else:
        stroke(draw, [H(-6.4, -7.4), H(-3.4, -6.6), H(0.0, -6.4), H(3.6, -6.8), H(6.0, -7.8), H(6.6, -8.8)], 0.95, FROG_INK)
        stroke(draw, [H(-6.4, -7.4), H(-6.8, -6.8)], 0.7, FROG_INK)
    if puff > 0.5:
        for s in (-1, 1):
            glow(draw, *H(s * 5.6, -7.0), 1.6 * K, FROG_VENOM, strength=0.7)
    # the arms, their hands planted before it (or hanging in the air), the pads spread
    for s in (-1, 1):
        if flying:
            arm = [H(s * 4.4, -4.8), H(s * 6.0, -2.4), H(s * 5.4, 0.8)]
        else:
            arm = [H(s * 4.4, -4.8), H(s * 5.0, -2.6), H(s * 4.4, -1.0)]
        mass(draw, Limb(arm, [1.1 * K, 0.85 * K, 0.6 * K]), FROG, sh=(0.5, 0.5), tone=FROG_DK, hi=None, line_col=FROG_INK, lw=0.85)
        _frog_pad_toes(draw, arm[-1][0], arm[-1][1], 90 - s * 80.0, 90 + s * 10.0, 3, 1.5, K * 0.8)
    # the eyes on top, glossy beads under their lids; one licked at idle's peak
    for s in (-1, 1):
        (ex, ey) = H(s * 5.0, -12.0)
        _frog_eye(draw, ex, ey, 2.3 * K, 0, lid=lid, glare=0.0, shut=lick and s > 0)
        if lid < 0.95 and not (lick and s > 0):
            brow(draw, ex + s * 2.8 * K, ey - 2.0 * K - glare * 0.4, ex - s * 1.4 * K, ey - 1.0 * K + glare * 0.8, 0.9 * K, 0.35 * K, FROG_INK)
    if lick:
        tongue = spline([H(5.6, -7.8), H(8.8, -9.0), H(9.2, -12.8), H(6.6, -13.2)], closed=False, n=4)
        stroke(draw, tongue, 2.4 * K * 0.62, shade(FROG_TONGUE, 2.0))
        stroke(draw, tongue, 1.6 * K * 0.62, FROG_TONGUE)
        (tx, ty) = tongue[-1]
        Ell(tx, ty, 1.3 * K * 0.62, 1.1 * K * 0.62).draw(draw, fill=FROG_TONGUE)
    if g.strike:
        _frog_spit(draw, cx + 1.4, by - 3.0 * K, 70.0, k=0.9)


def draw_mob_dartfrog(draw, ox, oy, direction, frame):
    d, back, base, cx, _ = _setup(ox, oy, direction, frame, bob=STILL)
    g = Gait(frame)
    if d:
        _frog_side(draw, g, cx, base, d)
    else:
        _frog_front(draw, g, cx, base, back)


# ===================================================================
# GIANT SLOTH -- the canopy's mob: it fills the frame, shaggy grey-brown gone green along its back, a
# cream mask of a face with a dark stripe through each sleepy eye, arms to the ground ending in three hooks
# ===================================================================

# Slow and heavy, two to a camp, and the biggest thing in the canopy that walks: it fills the frame. Its
# pale shag holds on the dark leaf litter and against the great trees' grey trunks, its back gone green with
# the moss that grows on it. Not the Gorilla, the Bear or the Yeti (no bared chest, no ears to speak of, no
# horns). A chibi of a sloth (2026-12-10, `mob_kit`): its round head a size up (`SLOTH_K`) and set low before
# its shoulders, the cream mask with **the dark tear stripes sloping down from small sleepy eyes**, a dark
# nose, a slow smile and **a leaf it is chewing** in the corner of its mouth, shag in locks all round its
# outline, the green moss over its back with **a fern growing out of it**, long shaggy arms and three great
# hooks a hand. It hauls itself along arm over arm; idles by nodding off, eyes shut and a bubble at its nose;
# wakes for "ready" with its eyes open and its arm heaved up behind its head, the leaf dropped; and brings the
# hooks down in a great slow swipe. From behind it has turned its head right round to look at us, as a sloth
# can.
SLOTH = (162, 142, 112)
SLOTH_DK = (112, 94, 72)
SLOTH_FAR = (128, 110, 86)
SLOTH_LT = (204, 186, 150)
SLOTH_GREEN = (110, 150, 70)
SLOTH_GREEN_DK = (74, 110, 52)
SLOTH_MASK = (244, 232, 200)
SLOTH_STRIPE = (60, 42, 32)
SLOTH_NOSE = (52, 36, 30)
SLOTH_HOOK = (238, 228, 200)
SLOTH_HOOK_INK = (104, 84, 64)
SLOTH_MOUTH = (110, 44, 50)
SLOTH_LEAF = (96, 176, 64)
SLOTH_LEAF_DK = (52, 110, 44)
SLOTH_BUBBLE = (210, 236, 255)
SLOTH_INK = ink(SLOTH_DK)
SLOTH_K = 1.2       # the head a size up: a sloth is its face
SLOTH_GROW = 1.12   # and the whole of it an eighth bigger about its feet, its lines as they are: it fills the frame


class _Grown(ScaledDraw):
    """A draw whose shapes come out `k` times bigger about (ox, oy), their line weights as they are (the tiles'
    `PropDraw` does the same for a prop): a mob drawn a size up as a whole, its layers too."""

    def __init__(self, base, k, ox, oy):
        ScaledDraw.__init__(self, base._d, base._s, base._img)
        self._k, self._ox, self._oy = k, ox, oy

    def _pts(self, xy):
        k, ox, oy = self._k, self._ox, self._oy
        if len(xy) and isinstance(xy[0], (tuple, list)):
            xy = [(ox + (x - ox) * k, oy + (y - oy) * k) for (x, y) in xy]
        else:
            xy = [(ox + (v - ox) * k) if i % 2 == 0 else (oy + (v - oy) * k) for i, v in enumerate(xy)]
        return ScaledDraw._pts(self, xy)

    def sub(self):
        return _Grown(ScaledDraw.sub(self), self._k, self._ox, self._oy)


def _sl_hooks(draw, x, y, ang, spread=1.0, k=1.0, curl=1.0):
    """Three long hooks off a hand at (x, y), pointing along `ang` (degrees, 0 right, 90 down) and curling round at
    their tips (`curl` the way they curl: 1 clockwise on the screen), fanned by `spread`."""
    for i, off in enumerate((-1, 0, 1)):
        a = math.radians(ang + off * 16.0 * spread)
        ln = (5.6 - abs(off) * 0.8) * k
        ca, sa = math.cos(a), math.sin(a)
        nx, ny = -sa * curl, ca * curl
        pts = [(x + ca * 0.6 * k, y + sa * 0.6 * k), (x + ca * ln * 0.55 + nx * 0.5 * k, y + sa * ln * 0.55 + ny * 0.5 * k),
               (x + ca * ln + nx * 1.6 * k, y + sa * ln + ny * 1.6 * k), (x + ca * ln * 0.86 + nx * 2.9 * k, y + sa * ln * 0.86 + ny * 2.9 * k)]
        mass(draw, Limb(pts, [1.05 * k, 0.85 * k, 0.55 * k, 0.15 * k], cap=False), SLOTH_HOOK, sh=None, hi=None, line_col=SLOTH_HOOK_INK, lw=0.6)


def _sl_arm(draw, pts, widths, col, back_side, locks=True):
    """A long shaggy arm through `pts`: a limb with locks of shag hanging off its edge on the `back_side` (a unit
    vector on the screen), lined as one mass."""
    shapes = [Limb(pts, widths)]
    if locks:
        for i in range(len(pts) - 1):
            (x0, y0), (x1, y1) = pts[i], pts[i + 1]
            for t in (0.3, 0.75):
                x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
                w = widths[i] + (widths[i + 1] - widths[i]) * t
                bx, by = back_side
                shapes.append(Poly(lock(x + bx * w * 0.6, y + by * w * 0.6, bx * 2.4 + 0.3, by * 2.4 + 2.0, 1.2, 0.3)))
    mass(draw, shapes, col, sh=(1.2, 1.0), hi=(0.8, 0.8), tone=shade(col, 1.25), line_col=SLOTH_INK, lw=1.2)


def _sl_leaf(draw, x, y, ang, k=1.0, droop=0.0):
    """The leaf it chews: a stem from its lips at (x, y) along `ang` to a broad leaf with a midrib, drooping."""
    a = math.radians(ang + droop * 40.0)
    ca, sa = math.cos(a), math.sin(a)
    tip = (x + ca * 5.4 * k, y + sa * 5.4 * k)
    root = (x + ca * 1.4 * k, y + sa * 1.4 * k)
    nx, ny = -sa, ca
    leaf = [root, (root[0] + ca * 1.6 * k + nx * 1.9 * k, root[1] + sa * 1.6 * k + ny * 1.9 * k), tip,
            (root[0] + ca * 1.6 * k - nx * 1.6 * k, root[1] + sa * 1.6 * k - ny * 1.6 * k)]
    stroke(draw, [(x, y), root], 0.7, SLOTH_LEAF_DK)
    mass(draw, Poly(spline(leaf, n=4)), SLOTH_LEAF, sh=(0.5, 0.5), tone=SLOTH_LEAF_DK, hi=None, line_col=shade(SLOTH_LEAF_DK, 1.6), lw=0.7)
    stroke(draw, [root, (root[0] + ca * 3.4 * k, root[1] + sa * 3.4 * k)], 0.45, SLOTH_LEAF_DK)


def _sl_fern(draw, x, y, lean, k=1.0):
    """A fern growing out of the moss on its back at (x, y): two fronds curling up and over, leaflets either side."""
    for (dx, h, curl) in ((-1.0, 7.4, -1.0), (1.4, 6.0, 1.0)):
        pts = spline([(x + dx * k, y), (x + (dx + lean * 1.4) * k, y - h * 0.5 * k), (x + (dx + lean * 3.0 + curl * 1.6) * k, y - h * k),
                      (x + (dx + lean * 3.6 + curl * 3.2) * k, y - h * 0.8 * k)], closed=False, n=3)
        shapes = [Limb(pts, [0.6 * k] * len(pts))]
        for i in range(1, len(pts) - 1, 1):
            (px, py), (qx, qy) = pts[i - 1], pts[i + 1]
            tx, ty = qx - px, qy - py
            ln = math.hypot(tx, ty) or 1.0
            nx, ny = -ty / ln, tx / ln
            w = (1.0 - i / float(len(pts))) * 1.9 + 0.5
            for s in (-1, 1):
                shapes.append(Poly(lock(pts[i][0], pts[i][1], nx * s * w * k - tx / ln * 0.4, ny * s * w * k - ty / ln * 0.4, 0.45 * k, 0.2)))
        mass(draw, shapes, SLOTH_LEAF, sh=None, hi=None, line_col=SLOTH_LEAF_DK, lw=0.6)


def _sl_face_side(draw, at, d, k, lid=0.6, gape=0.0, asleep=False, leaf=1.0, droop=0.0, bubble=0.0, glare=0.0):
    """The face in profile, in the head's frame `at` (u forward, from the head's middle): the cream mask over the
    front of the head, a dark stripe from the small eye back along the side of the head, the dark nose at its tip,
    the smile under it (open on its dark mouth by `gape`), the leaf in its lips."""
    mask = Poly(at(spline([(-1.6, -3.0), (3.0, -4.6), (7.4, -2.8), (8.6, 0.4), (7.0, 3.6), (2.6, 4.4), (-1.0, 2.8)], n=4)))
    mass(draw, mask, SLOTH_MASK, sh=(0.8, 0.8), tone=shade(SLOTH_MASK, 0.8), hi=None, line_col=shade(SLOTH_MASK, 3.2), lw=0.8)
    stripe = Poly(at(spline([(-4.4, -0.8), (0.6, -2.3), (4.2, -1.9), (4.4, -0.6), (1.2, 0.0), (-3.6, 1.6)], n=4)))
    stripe.draw(draw, fill=SLOTH_STRIPE)
    (ex, ey), = at([(3.0, -1.2)])
    if asleep or lid >= 0.95:
        stroke(draw, at([(1.8, -1.4), (3.0, -0.8), (4.2, -1.4)]), 0.75, SLOTH_MASK)
    else:
        bead(draw, ex, ey, 0.95 * k, col=(20, 14, 12), glint=(255, 250, 236))
        # the lid: the stripe's dark coming down over the bead, drooping toward the back of the head
        r = 0.95 * k + 0.25
        drop = 2.0 * r * lid
        layer = draw.sub()
        Poly([(ex - 3, ey - r - 1), (ex + 3, ey - r - 1), (ex + 3, ey - r + drop - d * 0.4 * glare), (ex - 3, ey - r + drop + d * 0.4 * glare)]).draw(
            layer, fill=SLOTH_STRIPE)
        clip = draw.sub()
        Ell(ex, ey, r, r).draw(clip, fill=(255, 255, 255))
        draw.merge(layer, clip=clip)
    (nx_, ny_), = at([(7.8, -1.0)])
    mass(draw, Poly(oval(nx_, ny_, 1.5 * k, 1.1 * k)), SLOTH_NOSE, sh=None, hi=(0.3, 0.3), hi_tone=(120, 96, 86), line_col=SLOTH_NOSE, lw=0.5)
    if gape > 0.2:
        mouth = Poly(at(spline([(3.0, 1.8), (6.4, 1.4), (6.6, 2.6 + gape * 2.4), (4.0, 3.2 + gape * 2.0)], n=3)))
        mass(draw, mouth, SLOTH_MOUTH, sh=None, hi=None, line_col=SLOTH_STRIPE, lw=0.7)
        for u in (4.6, 5.8):
            (tx, ty), = at([(u, 1.8)])
            fang(draw, tx, ty, 0.0, 1.0 * k, 0.4 * k, SLOTH_HOOK)
    else:
        stroke(draw, at([(6.8, 1.6), (5.4, 2.6), (3.4, 2.4), (2.4, 1.6)]), 0.75, SLOTH_STRIPE)
    if leaf > 0.05:
        (lx, ly), = at([(3.0, 2.2)])
        _sl_leaf(draw, lx, ly, 160.0 if d > 0 else 20.0, k * leaf, droop)
    if bubble > 0.05:
        (bx_, by_), = at([(9.0, 0.6)])
        r = bubble * 2.0 * k
        Ell(bx_ + d * r * 0.6, by_ + r * 0.4, r, r).draw(draw, fill=(120, 150, 190, 220))
        Ell(bx_ + d * r * 0.6, by_ + r * 0.4, r - 0.45, r - 0.45).draw(draw, fill=SLOTH_BUBBLE + (200,))
        Ell(bx_ + d * r * 0.6 - r * 0.35, by_ + r * 0.1, r * 0.3, r * 0.25).draw(draw, fill=(255, 255, 255))


def _sl_face_front(draw, hx, hy, k, lid=0.6, gape=0.0, asleep=False, leaf=1.0, droop=0.0, bubble=0.0, glare=0.0, turn=0.0):
    """The face head-on at (hx, hy), the head's middle: the cream mask, the dark stripes sloping down and out from
    the small eyes (a sad-sweet look a sloth always has), the dark nose in the middle, a slow smile, the leaf in one
    corner. `turn` slides it toward one side of the head (the face looking over its shoulder from behind)."""
    def H(u, v):
        return (hx + (u + turn) * k, hy + v * k)

    mask = Poly([H(u, v) for (u, v) in spline([(0.0, -5.2), (4.6, -4.2), (6.6, -0.6), (5.0, 3.8), (0.0, 5.2), (-5.0, 3.8), (-6.6, -0.6),
                                                (-4.6, -4.2)], n=4)])
    mass(draw, mask, SLOTH_MASK, sh=(0.8, 0.8), tone=shade(SLOTH_MASK, 0.8), hi=None, line_col=shade(SLOTH_MASK, 3.2), lw=0.8)
    for s in (-1, 1):
        stripe = Poly([H(u * s, v) for (u, v) in spline([(1.2, -2.2), (3.4, -2.8), (5.2, -1.6), (6.2, 1.4), (5.4, 2.6), (3.6, 0.6), (1.4, -0.6)], n=3)])
        stripe.draw(draw, fill=SLOTH_STRIPE)
        (ex, ey) = H(s * 3.0, -1.4)
        if asleep or lid >= 0.95:
            stroke(draw, [H(s * 2.0, -1.6), H(s * 3.0, -1.0), H(s * 4.0, -1.6)], 0.75, SLOTH_MASK)
        else:
            bead(draw, ex, ey, 0.95 * k, col=(20, 14, 12), glint=(255, 250, 236))
            r = 0.95 * k + 0.25
            drop = 2.0 * r * lid
            layer = draw.sub()
            Poly([(ex - 3, ey - r - 1), (ex + 3, ey - r - 1), (ex + 3, ey - r + drop + s * 0.5 * glare), (ex - 3, ey - r + drop - s * 0.5 * glare)]).draw(
                layer, fill=SLOTH_STRIPE)
            clip = draw.sub()
            Ell(ex, ey, r, r).draw(clip, fill=(255, 255, 255))
            draw.merge(layer, clip=clip)
    mass(draw, Poly(oval(*H(0.0, 1.0), 1.8 * k, 1.3 * k)), SLOTH_NOSE, sh=None, hi=(0.3, 0.3), hi_tone=(120, 96, 86), line_col=SLOTH_NOSE, lw=0.5)
    if gape > 0.2:
        mouth = Poly([H(u, v) for (u, v) in spline([(-2.4, 2.8), (2.4, 2.8), (1.8, 3.6 + gape * 1.8), (-1.8, 3.6 + gape * 1.8)], n=3)])
        mass(draw, mouth, SLOTH_MOUTH, sh=None, hi=None, line_col=SLOTH_STRIPE, lw=0.7)
        for s in (-1, 1):
            (tx, ty) = H(s * 1.2, 2.9)
            fang(draw, tx, ty, 0.0, 1.0 * k, 0.4 * k, SLOTH_HOOK)
    else:
        stroke(draw, [H(-2.6, 2.6), H(-1.2, 3.4), H(0.0, 3.0), H(1.2, 3.4), H(2.6, 2.6)], 0.75, SLOTH_STRIPE)
    if leaf > 0.05:
        (lx, ly) = H(-2.4, 2.9)
        _sl_leaf(draw, lx, ly, 150.0, k * leaf, droop)
    if bubble > 0.05:
        (bx_, by_) = H(1.8, 1.6)
        r = bubble * 2.0 * k
        Ell(bx_ + r * 0.6, by_ + r * 0.3, r, r).draw(draw, fill=(120, 150, 190, 220))
        Ell(bx_ + r * 0.6, by_ + r * 0.3, r - 0.45, r - 0.45).draw(draw, fill=SLOTH_BUBBLE + (200,))
        Ell(bx_ + r * 0.25, by_, r * 0.3, r * 0.25).draw(draw, fill=(255, 255, 255))


def _sloth_side(draw, g, cx, base, d):
    step = g.step
    # it hauls itself along: the near arm reaching ahead to hook the ground (1), the arms passing (2), the far arm
    # ahead and the near hauled back under it (3); the body pitched toward the arm that pulls
    lean = g.k(0.0, 0.0, 4.0, ready=-8.0, strike=10.0, walk=step * 4.0)
    rise = g.k(0.0, 0.2, -0.6, ready=1.2, strike=-1.0) + (1.0 if g.passing else 0.0)
    bx = cx + d * g.k(-4.6, ready=-5.6, strike=-3.6, walk=-4.6 + step * 0.6)
    by = base - 14.0 - rise
    at = frame_at(bx, by, d * lean, d)
    breath = g.breath * 0.6
    # the far arm, behind: swinging opposite the near
    reach = g.k(0.0, walk=step)
    (fsx, fsy), = at([(5.6, -13.0)])
    if g.ready:
        fhand = (fsx + d * 9.0, base - 4.0)
    elif g.strike:
        fhand = (fsx + d * 8.0, base - 3.4)
    else:
        fhand = (fsx + d * (7.6 - reach * 5.2), base - 3.6 - (2.0 if (g.walking and step < 0) else 0.0))
    felbow = ((fsx + fhand[0]) / 2.0 + d * 2.0, (fsy + fhand[1]) / 2.0)
    _sl_arm(draw, [(fsx, fsy), felbow, fhand], [3.6, 3.0, 2.2], SLOTH_FAR, (-d * 0.4, 0.9))
    _sl_hooks(draw, fhand[0], fhand[1] - 0.6, 90.0 - d * 50.0, 0.9, 0.9, curl=-d)
    # the hind legs, short and bowed under the rump, shuffling
    for (u, col, ph) in ((-7.4, SLOTH_FAR, -1.0), (-3.0, SLOTH, 1.0)):
        (hx0, hy0), = at([(u, 2.0)])
        sw = g.k(0.0, walk=step * ph * 2.4)
        lift = 1.6 if (g.walking and step * ph > 0) else 0.0
        fx, fy = hx0 + d * (1.2 + sw), base - 1.4 - lift
        mass(draw, Limb([(hx0, hy0), (hx0 - d * 1.2, (hy0 + fy) / 2.0), (fx, fy)], [4.0, 3.4, 2.8]), col, sh=(0.8, 0.6), hi=None,
             line_col=SLOTH_INK, lw=1.1)
        mass(draw, Poly(oval(fx + d * 1.6, fy + 0.4, 3.2, 1.3)), shade(col, 0.5), sh=None, hi=None, line_col=SLOTH_INK, lw=0.9)
        for i in range(3):
            fang(draw, fx + d * (3.6 + i * 0.4), fy - 0.4 + i * 0.5, d * 1.4, 0.6, 0.4, SLOTH_HOOK)
    # the body: a great shaggy round hunched over, locks of shag all round its outline, moss along its back
    body = [Poly(at(spline([(-12.6, 1.0), (-13.4, -6.0), (-11.0, -13.6), (-5.0, -18.6 - breath), (2.0, -19.0 - breath), (7.4, -15.6),
                            (9.6, -9.0), (8.4, -2.0), (4.0, 3.6), (-4.0, 5.2), (-10.0, 4.4)], n=5)))]
    for (u, v, du, dv) in ((-13.2, -2.0, -2.4, 1.6), (-13.0, -7.6, -2.8, 0.6), (-11.6, -13.0, -2.6, -0.8), (-8.6, -17.0, -1.6, -2.2),
                           (-10.0, 3.6, -1.0, 2.8), (-6.0, 5.0, -0.6, 3.0), (-1.6, 5.2, 0.0, 3.2), (3.0, 4.0, 0.8, 3.0)):
        body.append(Poly(at(lock(u, v, du, dv, 1.8, 0.3))))
    moss = Poly(at(spline([(-13.0, -8.0), (-10.6, -14.6), (-4.6, -19.8), (2.4, -20.4), (6.6, -16.4), (4.4, -14.8), (0.6, -16.0), (-3.4, -15.0),
                           (-6.8, -12.0), (-9.6, -10.4), (-12.0, -5.6)], n=4)))
    tufts = [(Poly(at(oval(u, v, 1.6, 1.0, 20.0))), SLOTH_GREEN_DK) for (u, v) in ((-8.4, -14.4), (-2.6, -17.6), (2.8, -17.8))]
    belly = (Poly(at(spline([(-6.0, -4.0), (0.0, -6.6), (6.0, -4.6), (6.0, 2.0), (-6.0, 4.0)], n=3))), SLOTH_LT, SLOTH)
    strands = [(Poly(at([(u, v), (u + 0.6, v), (u - 0.4, v + 4.2), (u - 1.0, v + 4.2)])), SLOTH_DK) for (u, v) in ((-9.4, -6.0), (-6.6, -9.0), (-3.8, -10.0))]
    mass(draw, body, SLOTH, sh=(2.0, 2.0), hi=(1.2, 1.2), hi_tone=SLOTH_LT, line_col=SLOTH_INK,
         patches=[belly, (moss, SLOTH_GREEN, SLOTH_GREEN_DK)] + tufts + strands)
    (fx_, fy_), = at([(-3.0, -19.6 - breath)])
    _sl_fern(draw, fx_, fy_, -d * 0.4 + g.k(0.0, walk=-d * step * 0.5), k=1.0)
    # the near arm: reaching ahead to hook the ground, or heaved up behind its head (ready), or swept down
    # before it in the great swipe (strike)
    (sx, sy), = at([(3.6, -13.0)])
    if g.ready:
        hand = (sx - d * 6.0, sy - 14.6)
        elbow = (sx - d * 5.6, sy - 5.6)
        hook_ang, curl = (-90.0 - d * 40.0), d
    elif g.strike:
        hand = (sx + d * 15.0, base - 6.0)
        elbow = (sx + d * 9.6, sy + 1.4)
        hook_ang, curl = 90.0 - d * 30.0, -d
    else:
        hand = (sx + d * (9.6 + reach * 6.0), base - 3.6 - (2.2 if (g.walking and step < 0) else 0.0))
        elbow = ((sx + hand[0]) / 2.0 + d * 2.2, (sy + hand[1]) / 2.0)
        hook_ang, curl = 90.0 - d * 50.0, -d
    _sl_arm(draw, [(sx, sy), elbow, hand], [4.2, 3.4, 2.6], SLOTH, (-d * 0.4, 0.9))
    _sl_hooks(draw, hand[0], hand[1] - 0.6, hook_ang, 1.0 if not g.ready else 1.5, 1.0, curl=curl)
    # the head, big and round, low before the shoulders
    nod = g.k(0.0, 4.0, 12.0, ready=-14.0, strike=10.0, walk=step * -2.0)
    hk = SLOTH_K
    (hx, hy), = at([(9.6 + g.k(0.0, ready=-1.0, strike=1.0), -10.4 + g.k(0.0, 0.6, 1.6, ready=-1.4, strike=1.2))])
    hat = frame_at(hx, hy, d * (nod + lean), d, hk)
    head = [Poly(hat(oval(0.0, 0.0, 7.6, 7.0)))]
    for (u, v, du, dv) in ((-6.0, -4.8, -1.6, -1.4), (-2.0, -7.0, -0.4, -2.0), (2.2, -6.8, 0.8, -1.8), (-7.2, 0.4, -2.0, 0.4), (-5.4, 5.0, -1.2, 1.6)):
        head.append(Poly(hat(lock(u, v, du, dv, 1.5, 0.3))))
    mass(draw, head, SLOTH, sh=(1.4, 1.4), hi=(1.0, 1.0), hi_tone=SLOTH_LT, line_col=SLOTH_INK,
         patches=[(Poly(hat(oval(-3.0, -5.0, 3.6, 1.8, -20.0))), SLOTH_GREEN, SLOTH_GREEN_DK)])
    asleep = g.idle and g.t == 2
    _sl_face_side(draw, hat, d, hk, lid=g.k(0.62, 0.85, 1.0, ready=0.05, strike=0.15, walk=0.6), gape=g.k(0.0, ready=1.0, strike=0.6),
                  asleep=asleep, leaf=g.k(1.0, ready=0.0, strike=0.0), droop=g.k(0.0, 0.3, 0.9), bubble=g.k(0.0, 0.0, 1.0),
                  glare=g.k(0.0, ready=1.0, strike=1.0))
    if g.strike:
        slash(draw, hand[0] - d * 7.0, hand[1] - 9.0, 11.0, -70.0 if d > 0 else 250.0, 60.0 if d > 0 else 120.0,
              color=(255, 250, 230), width=3.0, strength=0.85, rim=SLOTH_DK)
        dust(draw, hand[0] - d * 1.0, base - 0.8, k=0.42, col=(206, 186, 150))


def _sloth_front(draw, g, cx, base):
    step = g.step
    sway = g.k(0.0, walk=step * 1.6)
    rise = g.k(0.0, 0.2, -0.8, ready=1.6, strike=-1.4) + (1.0 if g.passing else 0.0)
    by = base - 18.0 - rise
    x = cx + sway
    breath = g.breath * 0.6
    # the hind legs, short and bowed, the feet under it
    for s in (-1, 1):
        lift = 1.4 if (g.walking and step * s > 0) else 0.0
        fx, fy = cx + s * 6.4 + sway * 0.4, base - 1.4 - lift
        mass(draw, Limb([(x + s * 6.0, by + 6.0), (x + s * 7.4, by + 11.0), (fx, fy)], [4.2, 3.6, 3.0]), SLOTH_FAR, sh=(0.8, 0.6), hi=None,
             line_col=SLOTH_INK, lw=1.1)
        mass(draw, Poly(oval(fx, fy + 0.2, 3.4, 1.5)), shade(SLOTH_FAR, 0.5), sh=None, hi=None, line_col=SLOTH_INK, lw=0.9)
    # the body: a great shaggy round, the pale belly, locks all round
    body = [Poly(oval(x, by - 3.0, 12.6, 12.4 + breath))]
    for (u, v, du, dv) in ((-12.4, -6.0, -2.4, -0.6), (-12.8, 0.0, -2.6, 1.0), (-11.0, 5.6, -1.8, 2.4), (12.4, -6.0, 2.4, -0.6),
                           (12.8, 0.0, 2.6, 1.0), (11.0, 5.6, 1.8, 2.4), (-5.0, 8.6, -0.6, 2.8), (0.0, 9.2, 0.0, 3.0), (5.0, 8.6, 0.6, 2.8)):
        body.append(Poly(lock(x + u, by + v, du, dv, 2.0, 0.3)))
    belly = (Poly(oval(x, by + 1.6, 7.4, 7.6)), SLOTH_LT, SLOTH)
    moss = (Poly(spline([(x - 11.4, by - 9.0), (x - 6.0, by - 15.4), (x + 6.0, by - 15.4), (x + 11.4, by - 9.0), (x + 6.0, by - 10.4),
                         (x - 6.0, by - 10.4)], n=4)), SLOTH_GREEN, SLOTH_GREEN_DK)
    mass(draw, body, SLOTH, sh=(2.0, 2.0), hi=(1.2, 1.2), hi_tone=SLOTH_LT, line_col=SLOTH_INK, patches=[belly, moss])
    _sl_fern(draw, x + 7.4, by - 13.8, 0.5, k=1.0)
    # the arms: hanging to the ground either side, the hooks curled on it; both heaved up beside the head to
    # strike (ready), and swept down crossing before the belly (strike)
    hk = SLOTH_K
    hy = by - 11.0 + g.k(0.0, 0.8, 2.0, ready=-1.0, strike=2.4)
    hx = x + g.k(0.0, 0.0, 0.8)
    arms = []
    for s in (-1, 1):
        sh_ = (x + s * 10.6, by - 6.4)
        sw = g.k(0.0, walk=step * s * 2.0)
        if g.ready:
            hand, elbow = (x + s * 17.0, by - 22.0), (x + s * 17.6, by - 10.0)
            ang = -90.0 - s * 20.0
        elif g.strike and s > 0:
            hand, elbow = (x - 9.0, by + 13.0), (x + 9.0, by + 9.0)
            ang = 120.0
        elif g.strike:
            hand, elbow = (x - 17.6, base - 5.0), (x - 17.0, by + 1.0)
            ang = 100.0
        else:
            hand = (x + s * 17.0 + sw * 0.4, base - 4.0 - max(0.0, sw) * 0.8)
            elbow = (x + s * 16.6, by + 2.0)
            ang = 90.0 + s * 10.0
        arms.append((s, sh_, elbow, hand, ang))
    if not g.ready:
        for (s, sh_, elbow, hand, ang) in arms:
            _sl_arm(draw, [sh_, elbow, hand], [4.6, 3.8, 2.8], SLOTH, (s * 0.7, 0.7))
            _sl_hooks(draw, hand[0], hand[1] - 0.6, ang, 1.0, 1.0, curl=-s)
    # the head, big and round, a shag of locks round it, moss on its crown
    head = [Poly(oval(hx, hy, 8.6 * hk, 7.8 * hk))]
    for (u, v, du, dv) in ((-8.2, -2.0, -2.0, -0.6), (-7.0, 3.6, -1.8, 1.6), (8.2, -2.0, 2.0, -0.6), (7.0, 3.6, 1.8, 1.6), (-3.4, -7.4, -0.6, -2.0),
                           (2.6, -7.4, 0.8, -2.0)):
        head.append(Poly(lock(hx + u * hk, hy + v * hk, du, dv, 1.6, 0.3)))
    mass(draw, head, SLOTH, sh=(1.6, 1.6), hi=(1.0, 1.0), hi_tone=SLOTH_LT, line_col=SLOTH_INK,
         patches=[(Poly(oval(hx - 1.0 * hk, hy - 6.4 * hk, 5.0 * hk, 1.8 * hk)), SLOTH_GREEN, SLOTH_GREEN_DK)])
    asleep = g.idle and g.t == 2
    _sl_face_front(draw, hx, hy + 0.6 * hk, hk, lid=g.k(0.62, 0.85, 1.0, ready=0.05, strike=0.15, walk=0.6), gape=g.k(0.0, ready=1.0, strike=0.6),
                   asleep=asleep, leaf=g.k(1.0, ready=0.0, strike=0.0), droop=g.k(0.0, 0.3, 0.9), bubble=g.k(0.0, 0.0, 1.0),
                   glare=g.k(0.0, ready=1.0, strike=1.0))
    if g.ready:
        for (s, sh_, elbow, hand, ang) in arms:
            _sl_arm(draw, [sh_, elbow, hand], [4.2, 3.4, 2.6], SLOTH, (s * 0.8, 0.5))
            _sl_hooks(draw, hand[0], hand[1] + 0.6, ang, 1.5, 1.0, curl=s)
    if g.strike:
        slash(draw, x + 2.0, by + 2.0, 13.0, -40.0, 130.0, color=(255, 250, 230), width=3.2, strength=0.85, squash=0.8, rim=SLOTH_DK)
        dust(draw, x - 9.0, base - 0.8, k=0.42, col=(206, 186, 150))


def _sloth_back(draw, g, cx, base):
    step = g.step
    sway = g.k(0.0, walk=step * 1.6)
    rise = g.k(0.0, 0.2, -0.8, ready=1.6, strike=-1.4) + (1.0 if g.passing else 0.0)
    by = base - 18.0 - rise
    x = cx + sway
    breath = g.breath * 0.6
    hk = SLOTH_K
    # beyond: the arms, reaching ahead up the screen to the ground either side (heaved up over its head to strike)
    for s in (-1, 1):
        sw = g.k(0.0, walk=-step * s * 2.0)
        if g.ready:
            hand, elbow = (x + s * 16.0, by - 26.0), (x + s * 16.6, by - 14.0)
            ang = -90.0 - s * 20.0
        elif g.strike:
            hand, elbow = (x + s * 6.0, by - 20.0), (x + s * 13.0, by - 12.0)
            ang = -90.0 - s * 30.0
        else:
            hand = (x + s * 16.2 + sw * 0.4, by - 4.0 - max(0.0, sw) * 0.8)
            elbow = (x + s * 16.0, by - 8.0)
            ang = 90.0 + s * 20.0
        _sl_arm(draw, [(x + s * 10.0, by - 9.0), elbow, hand], [4.2, 3.4, 2.6], SLOTH_FAR, (s * 0.7, 0.7))
        _sl_hooks(draw, hand[0], hand[1] - 0.6, ang, 1.0, 0.95, curl=-s)
    if g.strike:
        slash(draw, x, by - 16.0, 10.0, 200.0, 340.0, color=(255, 250, 230), width=2.6, strength=0.8, squash=0.6, rim=SLOTH_DK)
    # the head over the shoulders, turned right round to look back at us over one shoulder
    turn = g.k(7.6, 7.6, 7.0, ready=6.6, walk=7.6)
    hy = by - 12.0 + g.k(0.0, 0.8, 2.0, ready=-0.6, strike=-1.0)
    hx = x - 1.0
    # the back: the great shaggy round, its back green with moss, the fern growing out of it
    body = [Poly(oval(x, by - 2.0, 12.8, 12.6 + breath))]
    for (u, v, du, dv) in ((-12.6, -6.0, -2.4, -0.6), (-13.0, 0.0, -2.6, 1.0), (-11.2, 5.6, -1.8, 2.4), (12.6, -6.0, 2.4, -0.6),
                           (13.0, 0.0, 2.6, 1.0), (11.2, 5.6, 1.8, 2.4), (-5.0, 9.6, -0.6, 2.8), (0.0, 10.2, 0.0, 3.0), (5.0, 9.6, 0.6, 2.8)):
        body.append(Poly(lock(x + u, by + v, du, dv, 2.0, 0.3)))
    moss = (Poly(spline([(x - 12.4, by - 4.0), (x - 9.0, by - 12.6), (x, by - 15.6), (x + 9.0, by - 12.6), (x + 12.4, by - 4.0), (x + 10.0, by + 3.0),
                         (x + 4.0, by - 1.0), (x - 3.0, by + 2.0), (x - 9.6, by + 1.0)], n=4)), SLOTH_GREEN, SLOTH_GREEN_DK)
    tufts = [(Poly(oval(x + u, by + v, 1.8, 1.1, 20.0)), SLOTH_GREEN_DK) for (u, v) in ((-6.4, -6.0), (5.6, -3.4), (-2.0, -10.0))]
    strands = [(Poly([(x + u, by + 4.0), (x + u + 0.7, by + 4.0), (x + u + 0.3, by + 9.4), (x + u - 0.4, by + 9.4)]), SLOTH_DK) for u in (-6.0, -1.0, 4.0)]
    mass(draw, body, SLOTH, sh=(2.0, 2.0), hi=(1.2, 1.2), hi_tone=SLOTH_LT, line_col=SLOTH_INK, patches=[moss] + tufts + strands)
    _sl_fern(draw, x - 4.0, by - 10.4, -0.5, k=1.1)
    # the hind legs and feet nearest, under the rump
    for s in (-1, 1):
        lift = 1.4 if (g.walking and step * s < 0) else 0.0
        fx, fy = cx + s * 7.0 + sway * 0.4, base - 1.4 - lift
        mass(draw, Limb([(x + s * 6.0, by + 7.0), (x + s * 7.6, by + 11.6), (fx, fy)], [4.2, 3.6, 3.0]), SLOTH, sh=(0.8, 0.6), hi=None,
             line_col=SLOTH_INK, lw=1.1)
        mass(draw, Poly(oval(fx, fy + 0.2, 3.4, 1.4)), shade(SLOTH, 0.5), sh=None, hi=None, line_col=SLOTH_INK, lw=0.9)
    head = [Poly(oval(hx, hy, 8.2 * hk, 7.4 * hk))]
    for (u, v, du, dv) in ((-7.8, -2.0, -2.0, -0.6), (-6.6, 3.6, -1.8, 1.6), (7.8, -2.0, 2.0, -0.6), (6.6, 3.6, 1.8, 1.6), (-3.4, -7.0, -0.6, -2.0),
                           (2.6, -7.0, 0.8, -2.0)):
        head.append(Poly(lock(hx + u * hk, hy + v * hk, du, dv, 1.6, 0.3)))
    mass(draw, head, SLOTH, sh=(1.6, 1.6), hi=(1.0, 1.0), hi_tone=SLOTH_LT, line_col=SLOTH_INK,
         patches=[(Poly(oval(hx - 1.0 * hk, hy - 6.0 * hk, 5.0 * hk, 1.8 * hk)), SLOTH_GREEN, SLOTH_GREEN_DK)])
    asleep = g.idle and g.t == 2
    if not g.strike:
        # the face, slid round to one side of the head: it has turned its head to look back at us
        layer = draw.sub()
        _sl_face_front(layer, hx, hy + 0.8 * hk, hk * 0.9, lid=g.k(0.62, 0.85, 1.0, ready=0.05, walk=0.6), gape=g.k(0.0, ready=1.0),
                       asleep=asleep, leaf=g.k(1.0, ready=0.0), droop=g.k(0.0, 0.3, 0.9), bubble=g.k(0.0, 0.0, 1.0), glare=g.k(0.0, ready=1.0),
                       turn=turn)
        clip = draw.sub()
        Poly(oval(hx, hy, 8.2 * hk - 0.6, 7.4 * hk - 0.6)).draw(clip, fill=(255, 255, 255))
        draw.merge(layer, clip=clip)


def draw_mob_giantsloth(draw, ox, oy, direction, frame):
    d, back, base, cx, _ = _setup(ox, oy, direction, frame, bob=STILL)
    g = Gait(frame)
    draw = _Grown(draw, SLOTH_GROW, cx, base)
    if d:
        _sloth_side(draw, g, cx, base, d)
    elif back:
        _sloth_back(draw, g, cx, base)
    else:
        _sloth_front(draw, g, cx, base)


# ===================================================================
# BLOODFLY -- the blackwater's mob: a mosquito the size of a dog, hovering over its shadow: a dark
# thorax, an abdomen swollen red with blood, blurred pale wings, a needle
# ===================================================================

# Quick and light, five to a camp, and a flier as the Giant Bee is one: it hangs over where its shadow falls
# and never touches the ground. What moves is its wings, up in one stride frame and down in the other, the
# body lifted by the downstroke, the legs trailing. On the bog's brown mud its dark thorax and its blood-red
# belly read, the wings the palest thing on it. Not the Giant Bee (round, gold and dark brown, a sting) nor
# the roster's Mantis. A chibi of a mosquito (2026-12-10, `mob_kit`): drawn a size up (`FLY_K`), its head
# bigger again (`FLY_HEAD_K`) and nearly all **two great red compound eyes under a scowl**, **feathery
# antennae**, a long needle with **a drop of blood hanging off its tip**, two pale stripes down its thorax,
# long legs banded black and white trailing under it, and **an abdomen swollen glossy red with the blood it
# has drunk**, lit from within. It hovers with its wings up and then down; idles rubbing its fore legs
# together and then licking (a drop gathering at the needle); rears back with its needle raised to aim; and
# dives, the needle stabbed out ahead. Head-on its head is turned three-quarters: a needle down the middle of a
# round face between two eyes is an owl's beak.
FLY = (60, 52, 70)
FLY_DK = (38, 32, 46)
FLY_FAR = (48, 42, 58)
FLY_LT = (124, 116, 140)
FLY_STRIPE = (226, 222, 236)
FLY_RED = (210, 38, 56)
FLY_RED_LT = (255, 110, 110)
FLY_BAND = (110, 20, 40)
FLY_EYE = (180, 28, 44)
FLY_EYE_DK = (96, 14, 30)
FLY_EYE_SHEEN = (255, 140, 140)
FLY_NEEDLE = (40, 30, 40)
FLY_BLOOD = (220, 20, 40)
FLY_WING = (232, 244, 252)
FLY_WING_FAR = (200, 222, 240)
FLY_WING_LINE = (96, 128, 170)
FLY_INK = (24, 18, 30)
FLY_K = 1.18        # a size up: a mosquito is a few thin lines from a screen away
FLY_HEAD_K = 1.42   # and its head bigger again: it is read by its eyes and its needle


def _fly_lobe(x, y, s, ang, length, width):
    """A wing's outline from its root at (x, y), out to the side `s` and `ang` degrees below level (above, if
    negative): narrow at the root, round at the tip."""
    pts = xform([(0.0, 0.0)] + arc_pts(length * 0.6, 0.0, length * 0.42, width, 236, 484, 18), 0.0, 0.0, ang)
    return Poly([(x + s * px, y + py) for (px, py) in pts])


def _fly_wing(draw, x, y, s, ang, length=14.0, width=3.4, far=False, blur=14.0):
    """One wing in the blur of its beat: the lobe where it is, a fainter one either side, veins along it."""
    for da in (-blur, blur):
        ghost = draw.sub()
        _fly_lobe(x, y, s, ang + da, length * 0.95, width * 0.85).draw(ghost, fill=(FLY_WING_FAR if far else FLY_WING) + (110,))
        draw.merge(ghost)
    wing = draw.sub()
    lobe = _fly_lobe(x, y, s, ang, length, width)
    mass(wing, lobe, FLY_WING_FAR if far else FLY_WING, sh=None, hi=None, line_col=FLY_WING_LINE, lw=0.8)
    if not far:
        for (t, off) in ((0.9, 0.0), (0.7, 0.45)):
            tip = xform([(length * t, width * off)], 0.0, 0.0, ang)[0]
            stroke(wing, [(x + s * tip[0] * 0.15, y + tip[1] * 0.15), (x + s * tip[0], y + tip[1])], 0.55, FLY_WING_LINE)
    # seen through: laid over what is under it at four fifths
    a = wing._img.getchannel("A").point(lambda v: v * 205 // 255)
    wing._img.putalpha(a)
    draw.merge(wing)


def _fly_leg(draw, pts, far=False):
    """A long thin leg through `pts`, banded black and white along it (the mosquito's stockings)."""
    col = FLY_FAR if far else FLY_DK
    mass(draw, Limb(pts, [0.75, 0.6, 0.45, 0.35][:len(pts)]), col, sh=None, hi=None, line_col=FLY_INK, lw=0.4)
    if far:
        return
    for i in range(1, len(pts)):
        (x0, y0), (x1, y1) = pts[i - 1], pts[i]
        for t in (0.88,):
            x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
            ln = math.hypot(x1 - x0, y1 - y0) or 1.0
            ux, uy = (x1 - x0) / ln, (y1 - y0) / ln
            stroke(draw, [(x - ux * 0.45, y - uy * 0.45), (x + ux * 0.45, y + uy * 0.45)], 0.9, FLY_STRIPE)


def _fly_feeler(draw, root, mid, tip, k=1.0, far=False):
    """A feathery antenna: a thin dark stalk from root to tip with a plume of short bristles either side."""
    pts = spline([root, mid, tip], closed=False, n=4)
    col = FLY_FAR if far else FLY_DK
    shapes = [Limb(pts, [0.5 * k] * len(pts))]
    for i in range(1, len(pts) - 1):
        (px, py), (qx, qy) = pts[i - 1], pts[i + 1]
        tx, ty = qx - px, qy - py
        ln = math.hypot(tx, ty) or 1.0
        nx, ny = -ty / ln, tx / ln
        w = 1.8 * k * (1.0 - abs(i - len(pts) * 0.45) / len(pts))
        for s in (-1, 1):
            shapes.append(Poly(lock(pts[i][0], pts[i][1], nx * s * w + tx / ln * 0.6, ny * s * w + ty / ln * 0.6, 0.32 * k, 0.1)))
    mass(draw, shapes, col, sh=None, hi=None, line_col=FLY_INK, lw=0.4)


def _fly_eye(draw, x, y, rx, ry, s, tilt=0.0, glare=1.0):
    """A great compound eye: a red dome with a darker rim, a sheen along its top and a glint, a few facets, and its
    top cut flat toward the middle of the face (`s` its outer side) by a scowl."""
    eye = Poly(oval(x, y, rx, ry, tilt))
    mass(draw, eye, FLY_EYE, sh=(0.8, 0.8), tone=FLY_EYE_DK, hi=(0.7, 0.7), hi_tone=FLY_EYE_SHEEN, line_col=FLY_INK, lw=0.8)
    for (u, v) in ((0.1, 0.25), (-0.35, 0.45), (0.45, -0.05)):
        Ell(x + rx * u * s, y + ry * v, rx * 0.12, ry * 0.1).draw(draw, fill=FLY_EYE_DK)
    Ell(x - rx * 0.3 * s - rx * 0.05, y - ry * 0.34, rx * 0.3, ry * 0.24).draw(draw, fill=(255, 236, 236))
    brow(draw, x + s * rx * 1.1, y - ry * (1.02 - 0.06 * glare), x - s * rx * 1.15, y - ry * (0.42 + 0.2 * glare), 1.35, 0.5, FLY_INK)


def _fly_drop(draw, x, y, r=1.0):
    """A drop of blood hanging from (x, y): a teardrop, its point up."""
    pts = [(x, y - r * 0.4)] + arc_pts(x, y + r * 1.4, r, r * 1.05, -30, 210, 12)
    Poly([(px + (0.0 if i == 0 else 0.0), py) for i, (px, py) in enumerate(pts)]).draw(draw, fill=FLY_BAND)
    inner = [(x, y + r * 0.1)] + arc_pts(x, y + r * 1.4, r - 0.4, r * 1.05 - 0.4, -30, 210, 12)
    Poly(inner).draw(draw, fill=FLY_BLOOD)
    Ell(x - r * 0.3, y + r * 1.1, r * 0.28, r * 0.24).draw(draw, fill=(255, 210, 210))


def _fly_belly(draw, at, k, swell=1.0):
    """The abdomen in the body's frame `at`, from its root at the waist back: swollen red with blood, dark bands
    across it, a light inside it and a gloss along its top."""
    L = 13.0 * k
    W = 4.6 * k * swell
    body = Poly(at(oval(-L * 0.5, 0.4, L * 0.55, W, 0.0)))
    bands = [(Poly(at([(u - 0.9 * k, -8.0), (u + 0.5 * k, -8.0), (u + 0.9 * k, 8.0), (u - 0.5 * k, 8.0)])), FLY_BAND) for u in
             (-2.6 * k, -6.2 * k, -9.8 * k)]
    core = (Poly(at(oval(-L * 0.48, 1.2, L * 0.32, W * 0.46))), FLY_RED_LT, FLY_RED)
    (gx, gy), = at([(-L * 0.45, -W * 0.55)])
    mass(draw, body, FLY_RED, sh=(1.4, 1.4), tone=shade(FLY_RED, 1.2), hi=(0.8, 0.8), hi_tone=FLY_RED_LT, line_col=FLY_INK, lw=1.1,
         patches=[core] + bands, gloss=(gx, gy, L * 0.24, 0.9 * k))
    (tx, ty), = at([(-L * 1.04, 0.6)])
    return tx, ty


def _fly_side(draw, g, cx, base, d):
    K = FLY_K
    step = g.step
    flap = g.k(0.0, -0.5, 0.4, ready=1.0, strike=-1.0, walk=step)
    lift = g.k(0.0, 0.0, -0.8, ready=-1.4, strike=1.2, walk=(-1.4 if step > 0 else (1.2 if step < 0 else 0.0)))
    lean = g.k(0.0, 0.0, -6.0, ready=-20.0, strike=18.0, walk=step * 3.0)
    bx = cx + d * g.k(-0.6, -0.6, -1.0, ready=-2.0, strike=-1.4)
    by = base - 25.0 + lift
    at = frame_at(bx, by, d * lean, d, K)
    rub = g.k(0.0, 1.0, 0.0)
    # the far wing and the far legs, beyond everything
    (rx, ry), = at([(0.6, -3.6)])
    _fly_wing(draw, rx, ry, -d, -60.0 - flap * 36.0, length=13.0 * K, width=3.2 * K, far=True)
    trail = g.k(0.0, walk=step * 0.8)
    for (u, legs) in ((2.4, [(2.6, 2.6), (6.0, 6.0 - rub * 2.0), (5.4 + rub * 2.0, 11.4 - rub * 3.0)]),
                      (0.0, [(-0.4, 2.8), (1.6 + trail, 7.6), (0.4 + trail, 13.0)]),
                      (-2.0, [(-2.6, 2.4), (-6.4 + trail, 7.0), (-8.4 + trail, 12.4)])):
        _fly_leg(draw, at([(u, 1.4)] + [(a + 1.0, b) for (a, b) in legs]), far=True)
    # the abdomen, back and down from the waist; curled under to aim (ready), straight out behind the dive
    droop = g.k(18.0, 16.0, 10.0, ready=40.0, strike=-6.0, walk=18.0 + step * 6.0)
    swell = g.k(1.0, 1.0, 1.08)
    (wx, wy), = at([(-2.8, 0.6)])
    bat = frame_at(wx, wy, d * (lean + droop), d, 1.0)
    _fly_belly(draw, bat, K, swell)
    # the thorax: a dark hunched oval, its two pale stripes
    thorax = [Poly(at(oval(0.0, 0.0, 4.8, 4.2, -10.0)))]
    stripes = [(Poly(at([(-3.6, -2.6), (2.6, -4.2), (3.0, -3.4), (-3.4, -1.8)])), FLY_STRIPE),
               (Poly(at([(-3.2, -0.6), (3.4, -2.2), (3.6, -1.4), (-3.0, 0.2)])), FLY_STRIPE)]
    (gx, gy), = at([(-1.0, -2.8)])
    mass(draw, thorax, FLY, sh=(1.2, 1.2), tone=FLY_DK, hi=(0.8, 0.8), hi_tone=FLY_LT, line_col=FLY_INK, lw=1.1, patches=stripes)
    # the near legs: the fore pair rubbing together at idle, the others trailing
    for (u, legs) in ((2.4, [(2.6, 2.6), (6.2 - rub * 1.0, 5.6 - rub * 2.4), (5.0 + rub * 1.4, 10.6 - rub * 4.0)]),
                      (0.0, [(-0.6, 3.0), (1.0 + trail, 8.0), (-0.4 + trail, 13.4)]),
                      (-2.0, [(-2.8, 2.6), (-7.0 + trail, 7.2), (-9.4 + trail, 12.6)])):
        _fly_leg(draw, at([(u, 1.4)] + legs))
    # the head: big, nearly all eye, the feathery antenna, the needle down and ahead with its drop of blood;
    # raised to aim (ready), thrust out with the dive (strike)
    hk = FLY_HEAD_K
    tilt = g.k(0.0, 4.0, -10.0, ready=-26.0, strike=-14.0, walk=step * -2.0)
    (hx, hy), = at([(5.0, 0.2)])
    hat = frame_at(hx, hy, d * (lean + tilt), d, hk)
    head = Poly(hat(oval(1.6, -0.2, 3.9, 3.7)))
    mass(draw, head, FLY, sh=(0.8, 0.8), tone=FLY_DK, hi=(0.6, 0.6), hi_tone=FLY_LT, line_col=FLY_INK, lw=1.0)
    nl = g.k(9.0, 9.0, 9.0, ready=8.6, strike=10.0)
    needle = hat([(4.2, 2.0), (4.2 + nl * 0.5, 2.0 + nl * 0.28), (4.2 + nl * 0.86, 2.0 + nl * 0.5)])
    mass(draw, Limb(needle, [0.75, 0.5, 0.25], cap=False), FLY_NEEDLE, sh=None, hi=None, line_col=FLY_INK, lw=0.4)
    stroke(draw, hat([(3.4, 2.6), (5.4, 4.6)]), 0.7, FLY_DK)
    drip = g.k(1.0, 1.0, 1.4, ready=0.0, strike=0.0)
    if drip > 0:
        (tx, ty) = needle[-1]
        _fly_drop(draw, tx, ty, 0.62 * drip * hk)
    _fly_feeler(draw, *hat([(2.8, -3.2), (4.6, -6.8 + rub * 0.6), (7.6, -8.2 + rub)]), k=hk * 0.8)
    (ex, ey), = hat([(2.0, -0.6)])
    _fly_eye(draw, ex, ey, 2.9 * hk, 3.1 * hk, -d, glare=g.k(1.0, ready=1.6, strike=1.4))
    # the near wing over it all
    _fly_wing(draw, rx - d * 0.6, ry, -d, -34.0 - flap * 36.0, length=14.0 * K, width=3.6 * K)
    if g.strike:
        (sx, sy) = needle[-1]
        snap(draw, sx + d * 0.4, sy + 0.4, 50.0 if d > 0 else 130.0, r=2.6, col=(255, 236, 236), rim=FLY_BAND)


def _fly_front(draw, g, cx, base, back):
    K = FLY_K
    step = g.step
    flap = g.k(0.0, -0.5, 0.4, ready=1.0, strike=-1.0, walk=step)
    lift = g.k(0.0, 0.0, -0.8, ready=-1.4, strike=1.2, walk=(-1.4 if step > 0 else (1.2 if step < 0 else 0.0)))
    by = base - 27.0 + lift
    ang = -12.0 - flap * 40.0
    rub = g.k(0.0, 1.0, 0.0)
    hk = FLY_HEAD_K
    trail = g.k(0.0, walk=step * 0.6)
    if back:
        # going away: the swollen abdomen nearest, its bands across it and its tip toward us to one side; the
        # thorax beyond with its stripes, the head and the plumes of its antennae beyond that; wings out wide
        for s in (-1, 1):
            _fly_feeler(draw, (cx + s * 1.6, by - 10.0), (cx + s * 4.6, by - 14.6), (cx + s * 8.4, by - 15.4), k=hk * 0.8, far=True)
        mass(draw, Poly(oval(cx, by - 8.6, 4.0 * hk, 3.0 * hk)), FLY, sh=(0.6, 0.6), tone=FLY_DK, hi=None, line_col=FLY_INK, lw=1.0,
             patches=[(Poly(oval(cx + s * 3.2 * hk, by - 8.6, 1.6, 2.0)), FLY_EYE) for s in (-1, 1)])
        for s in (-1, 1):
            for (u, ln) in ((2.4, 12.0), (4.6, 10.6), (1.0, 12.8)):
                _fly_leg(draw, [(cx + s * u * 0.6, by + 1.0), (cx + s * (u + 2.6), by + 5.4), (cx + s * (u + 3.4 + trail * s), by + 3.0 + ln * 0.7)],
                         far=(u == 1.0))
        thorax = Poly(oval(cx, by - 3.2, 5.6 * K, 4.6 * K))
        stripes = [(Poly([(cx + s * 1.4, by - 8.0), (cx + s * 2.6, by - 8.0), (cx + s * 2.2, by + 0.6), (cx + s * 1.2, by + 0.6)]), FLY_STRIPE)
                   for s in (-1, 1)]
        mass(draw, thorax, FLY, sh=(1.2, 1.2), tone=FLY_DK, hi=(0.8, 0.8), hi_tone=FLY_LT, line_col=FLY_INK, lw=1.1, patches=stripes)
        for s in (-1, 1):
            _fly_wing(draw, cx + s * 3.0, by - 5.0, s, ang, length=14.6 * K, width=3.6 * K)
        curl = g.k(0.0, ready=1.0, strike=-0.6)
        swell = g.k(1.0, 1.0, 1.08)
        tx, ty = cx + 1.4, by + 6.4 - curl * 2.6
        belly = Poly(oval(tx, ty, 6.2 * K * swell, (6.4 - curl * 1.4) * K * swell, 12.0))
        bands = []
        for v0 in (-3.6, 0.8, 5.0):
            bands.append((Poly(_bez((tx - 12.0, ty + v0 - curl), (tx, ty + v0 + 2.4 - curl), (tx + 12.0, ty + v0 - curl), 8) +
                               _bez((tx + 12.0, ty + v0 + 1.6 - curl), (tx, ty + v0 + 4.0 - curl), (tx - 12.0, ty + v0 + 1.6 - curl), 8)), FLY_BAND))
        mass(draw, belly, FLY_RED, sh=(1.4, 1.4), tone=shade(FLY_RED, 1.2), hi=(0.8, 0.8), hi_tone=FLY_RED_LT, line_col=FLY_INK, lw=1.1,
             patches=[(Poly(oval(tx - 1.0, ty - 0.4, 3.4 * K, 3.0 * K)), FLY_RED_LT, FLY_RED)] + bands, gloss=(tx - 3.6, ty - 3.4, 2.2, 0.9))
        if g.strike:
            snap(draw, cx + 3.0, by - 16.6, -70.0, r=2.4, col=(255, 236, 236), rim=FLY_BAND)
        return
    # head-on: the wings out wide, the abdomen beyond (up the screen) swollen red, the thorax with its stripes,
    # the head nearest and lowest, turned three-quarters: its near eye big, the far one small, the needle down and
    # out to the side, the drop on its tip; the legs dangling either side
    curl = g.k(0.0, ready=1.0, strike=0.4)
    swell = g.k(1.0, 1.0, 1.08)
    # the abdomen hangs low behind: its swollen red end shows under the thorax, between the legs
    bly = by + 4.4 - curl * 3.0
    belly = Poly(oval(cx + 2.6, bly, 4.4 * K * swell, 4.6 * K * swell, 10.0))
    bands = [(Poly([(cx - 9.0, bly + v), (cx + 9.0, bly + v - 1.0), (cx + 9.0, bly + v + 0.4), (cx - 9.0, bly + v + 1.4)]), FLY_BAND)
             for v in (0.2, 3.4)]
    mass(draw, belly, FLY_RED, sh=(1.2, 1.2), tone=shade(FLY_RED, 1.2), hi=(0.8, 0.8), hi_tone=FLY_RED_LT, line_col=FLY_INK, lw=1.1,
         patches=bands + [(Poly(oval(cx + 1.6, bly + 1.6, 2.2, 2.0)), FLY_RED_LT, FLY_RED)], gloss=(cx + 4.4, bly - 0.8, 1.4, 0.7))
    for s in (-1, 1):
        _fly_wing(draw, cx + s * 3.6, by - 6.0, s, ang, length=14.6 * K, width=3.6 * K, far=s < 0)
    for s in (-1, 1):
        for (u, ln) in ((2.4, 12.0), (4.6, 10.6), (1.0, 12.8)):
            r = rub if (s > 0 and u == 4.6) else 0.0
            _fly_leg(draw, [(cx + s * u * 0.6, by - 1.0), (cx + s * (u + 2.6 - r * 3.0), by + 3.6 - r * 3.0),
                            (cx + s * (u + 3.4 + trail * s - r * 5.0), by + 1.0 + ln * 0.7 - r * 4.0)], far=(u == 1.0))
    thorax = Poly(oval(cx, by - 3.6, 5.4 * K, 4.4 * K))
    stripes = [(Poly([(cx + s * 1.4, by - 8.0), (cx + s * 2.6, by - 8.0), (cx + s * 2.2, by - 0.6), (cx + s * 1.2, by - 0.6)]), FLY_STRIPE) for s in (-1, 1)]
    mass(draw, thorax, FLY, sh=(1.2, 1.2), tone=FLY_DK, hi=(0.8, 0.8), hi_tone=FLY_LT, line_col=FLY_INK, lw=1.1, patches=stripes)
    # the head, turned three-quarters to the left of the screen
    hx = cx - 1.2
    hy = by + 1.6 + g.k(0.0, ready=-1.6, strike=1.6)
    hk2 = hk * g.k(1.0, strike=1.08)
    mass(draw, Poly(oval(hx, hy, 4.2 * hk2, 3.8 * hk2)), FLY, sh=(0.8, 0.8), tone=FLY_DK, hi=(0.6, 0.6), hi_tone=FLY_LT, line_col=FLY_INK, lw=1.0)
    _fly_feeler(draw, (hx + 1.6, hy - 3.6 * hk2), (hx + 4.4, hy - 8.6 + rub), (hx + 8.4, hy - 9.4 + rub * 1.4), k=hk * 0.8, far=True)
    _fly_feeler(draw, (hx - 1.4, hy - 3.6 * hk2), (hx - 4.6, hy - 8.6 + rub), (hx - 8.6, hy - 9.0 + rub * 1.4), k=hk * 0.85)
    nl = g.k(10.0, ready=9.0, strike=11.4)
    na = g.k(112.0, ready=150.0, strike=100.0)
    a = math.radians(na)
    needle = [(hx - 1.0, hy + 2.8 * hk2), (hx - 1.0 + math.cos(a) * nl * 0.55, hy + 2.8 * hk2 + math.sin(a) * nl * 0.55),
              (hx - 1.0 + math.cos(a) * nl, hy + 2.8 * hk2 + math.sin(a) * nl)]
    mass(draw, Limb(needle, [0.75, 0.5, 0.25], cap=False), FLY_NEEDLE, sh=None, hi=None, line_col=FLY_INK, lw=0.4)
    drip = g.k(1.0, 1.0, 1.4, ready=0.0, strike=0.0)
    if drip > 0:
        (tx, ty) = needle[-1]
        _fly_drop(draw, tx, ty, 0.62 * drip * hk)
    glare = g.k(1.0, ready=1.6, strike=1.4)
    _fly_eye(draw, hx + 2.6 * hk2, hy - 0.6, 1.9 * hk2, 2.4 * hk2, 1, tilt=-10.0, glare=glare)
    _fly_eye(draw, hx - 2.2 * hk2, hy - 0.2, 2.6 * hk2, 2.9 * hk2, -1, tilt=10.0, glare=glare)
    if g.strike:
        (sx, sy) = needle[-1]
        snap(draw, sx, sy + 0.4, na, r=2.6, col=(255, 236, 236), rim=FLY_BAND)


def draw_mob_bloodfly(draw, ox, oy, direction, frame):
    d, back, base, cx, _ = _setup(ox, oy, direction, frame, bob=STILL)
    g = Gait(frame)
    if d:
        _fly_side(draw, g, cx, base, d)
    else:
        _fly_front(draw, g, cx, base, back)


# ===================================================================
# ARMY ANT -- the sunken temple's mob: low and long, glossy brick red, a big head under great sickle
# jaws, six legs and elbowed feelers
# ===================================================================

# Quick and light, five to a camp. Brick red and glossy, which holds on the temple's pale flagstones, its
# mauve earth and the moss alike. Not the Scarab (round, lapis and gold), the Beetle or the Spider. A chibi of
# a soldier ant (2026-12-10, `mob_kit`): drawn a size up (`ANT_K`), its head bigger again (`ANT_HEAD_K`) and
# heart-shaped, **two great sickle jaws** curving in to crossed points with teeth along their insides, small
# black beads of eyes under a scowling ridge, a glossy gaster and the two knots of its waist, thin legs
# elbowed high over its back, and elbowed feelers, **the left one snapped and bent at its tip** (a veteran of
# the temple's wars: its touch, and asymmetry reads where detail does not). It runs on six legs in two sets of
# three; idles combing a feeler with a fore leg and then raising its gaster and clacking its jaws; rears up with
# its jaws flung wide to aim; and lunges, the jaws snapped shut on a snap.
ANT = (190, 56, 34)
ANT_DK = (116, 30, 22)
ANT_FAR = (140, 40, 28)
ANT_LT = (236, 110, 80)
ANT_GLOSS = (255, 176, 140)
ANT_JAW = (96, 30, 22)
ANT_JAW_TIP = (238, 196, 150)
ANT_EYE = (20, 12, 12)
ANT_INK = (54, 14, 12)
ANT_K = 1.2         # drawn a size up, about its feet: an ant the size of a dog, low and long
ANT_HEAD_K = 1.42   # its head bigger again: a soldier ant is its jaws


def _ant_leg(draw, hip, knee, foot, far=False):
    """A thin leg from its hip up to a knee over its back and down to a foot, a claw at its tip."""
    col = ANT_FAR if far else ANT
    mass(draw, Limb([hip, knee, foot], [1.35, 0.95, 0.55]), col, sh=None, hi=None, line_col=ANT_INK, lw=0.6)


def _ant_feeler(draw, root, elbow, tip, broken=False, k=1.0, far=False):
    """An elbowed feeler: a long stalk up from its root, a joint, and a whip forward to a club; `broken` snaps
    the whip partway and bends what is left of it down."""
    col = ANT_FAR if far else ANT_DK
    if broken:
        mx, my = elbow[0] + (tip[0] - elbow[0]) * 0.55, elbow[1] + (tip[1] - elbow[1]) * 0.55
        bend = (mx + (tip[0] - elbow[0]) * 0.18, my + 2.4 * k)
        mass(draw, Limb([root, elbow, (mx, my)], [0.55 * k, 0.5 * k, 0.45 * k]), col, sh=None, hi=None, line_col=ANT_INK, lw=0.45)
        mass(draw, Limb([(mx, my), bend], [0.45 * k, 0.4 * k]), col, sh=None, hi=None, line_col=ANT_INK, lw=0.45)
        Ell(bend[0], bend[1], 0.65 * k, 0.55 * k).draw(draw, fill=col)
        return
    mass(draw, [Limb([root, elbow, tip], [0.55 * k, 0.5 * k, 0.55 * k]), Poly(oval(tip[0], tip[1], 0.95 * k, 0.75 * k))], col, sh=None, hi=None,
         line_col=ANT_INK, lw=0.45)


def _ant_jaw(draw, root, tip, bow, k=1.0, far=False):
    """A sickle jaw from its root at the head to its point, bowed out by `bow` (a unit vector on the screen: which
    way the curve swells), dark with a pale point and two teeth along its inside."""
    (x0, y0), (x1, y1) = root, tip
    mx, my = (x0 + x1) / 2.0 + bow[0] * 2.4 * k, (y0 + y1) / 2.0 + bow[1] * 2.4 * k
    pts = _bez((x0, y0), (mx, my), (x1, y1), 8)
    col = shade(ANT_JAW, 0.5) if far else ANT_JAW
    mass(draw, Limb(pts, [1.5 * k - (1.25 * k) * i / 8.0 for i in range(9)], cap=False), col, sh=None, hi=(0.4, 0.4), hi_tone=lit(ANT_JAW, 0.8),
         line_col=ANT_INK, lw=0.6)
    # the pale point
    stroke(draw, pts[-3:], 0.7 * k, ANT_JAW_TIP)
    # two teeth along its inside (away from the bow)
    for i in (3, 5):
        (px, py), (qx, qy) = pts[i - 1], pts[i + 1]
        tx, ty = qx - px, qy - py
        ln = math.hypot(tx, ty) or 1.0
        nx, ny = -ty / ln, tx / ln
        if nx * bow[0] + ny * bow[1] > 0:
            nx, ny = -nx, -ny
        fang(draw, pts[i][0] + nx * 0.6 * k, pts[i][1] + ny * 0.6 * k, nx * 1.3 * k + tx / ln * 0.4, ny * 1.3 * k + ty / ln * 0.4, 0.45 * k,
             ANT_JAW_TIP)


def _ant_side(draw, g, cx, base, d):
    K = ANT_K
    step = g.step
    rear = g.k(0.0, 0.0, 0.0, ready=1.0, strike=-0.3)       # the front lifted off the ground
    lean = g.k(0.0, 0.0, 0.0, ready=-14.0, strike=6.0, walk=step * 1.5)
    bx = cx + d * g.k(-3.4, ready=-4.4, strike=-2.4, walk=-3.4)
    by = base - 8.6 - (0.8 if g.passing else 0.0) - rear * 1.6
    at = frame_at(bx, by, d * lean, d, K)
    gaster_up = g.k(0.0, 0.0, 1.0, ready=0.4, strike=0.0)
    gape = g.k(0.55, 0.55, 1.2, ready=1.35, strike=0.0, walk=0.5 + 0.25 * step)
    rub = g.k(0.0, 1.0, 0.0)

    def leg(u, phase, kind, near):
        """A leg from its hip at `u` along the thorax: fore, middle or hind, in step by `phase`: up from the hip to
        a knee high over the back, and down and out to its foot."""
        off = 0.0 if near else 1.2
        sw = step * phase * (1.0 if near else -1.0) * 3.2
        lift = 2.4 if sw > 0 else 0.0
        (hx0, hy0), = at([(u + off * 0.4, -5.0)])
        reach, ku, kv = {"fore": (8.6, 4.6, -3.6), "mid": (3.0, 1.6, -1.0), "hind": (-9.6, -5.4, -0.6)}[kind]
        fx = bx + d * K * (u + reach + sw)
        fy = base - 0.6 - lift - (0.0 if near else 0.6)
        if g.ready:
            if kind == "fore":
                fx, fy = bx + d * K * (u + 8.4), base - 10.0 - (0.0 if near else 1.0)
            elif kind == "hind":
                fx -= d * 1.6
        if g.strike:
            fx += d * {"fore": 2.4, "mid": 1.0, "hind": -2.0}[kind]
        if g.idle and g.t == 1 and kind == "fore" and near:
            (fx, fy), = at([(u + 8.6, -12.6)])     # combing its feeler
        (kx, ky), = at([(u + ku + sw * 0.4, kv - lift * 0.3 - (0.0 if near else 0.4))])
        _ant_leg(draw, (hx0, hy0), (kx, ky), (fx, fy), far=not near)

    # the far legs, the far feeler and the far jaw behind everything
    for (u, phase, kind) in ((3.0, 1.0, "fore"), (0.8, -1.0, "mid"), (-1.4, 1.0, "hind")):
        leg(u, phase, kind, False)
    # the head's frame
    hk = ANT_HEAD_K
    tilt = g.k(0.0, -4.0, -6.0, ready=-12.0, strike=10.0, walk=step * -2.0)
    (hx, hy), = at([(6.6, -6.8)])
    hat = frame_at(hx, hy, d * (lean + tilt), d, hk * K)
    wave = g.k(0.0, walk=step)
    _ant_feeler(draw, *hat([(1.6, -3.2), (2.0 - rub * 0.6, -6.8), (5.6, -6.8 + wave * 0.8)]), k=hk * 0.9, far=True)
    jaw_root = hat([(3.2, 0.8)])[0]
    jaw_tip_far = hat([(9.6 + gape * 0.3, 0.4 - gape * 2.2)])[0]
    _ant_jaw(draw, jaw_root, jaw_tip_far, (0.0, -1.0), k=hk, far=True)
    # the gaster, raised at idle's peak; the waist's two knots; the thorax
    (wx, wy), = at([(-3.0, -5.4)])
    gat = frame_at(wx, wy, d * (lean - gaster_up * 22.0), d, K)
    breath = g.breath * 0.3
    gaster = Poly(gat(oval(-6.4, -0.2, 6.2 + breath, 4.4 + breath)))
    (ggx, ggy), = gat([(-6.8, -2.6)])
    mass(draw, gaster, ANT, sh=(1.6, 1.6), tone=ANT_DK, hi=(0.9, 0.9), hi_tone=ANT_LT, line_col=ANT_INK, gloss=(ggx, ggy, 3.0 * K, 1.0 * K),
         patches=[(Poly(gat([(-9.6, -6.0), (-8.6, -6.0), (-9.0, 6.0), (-10.0, 6.0)])), ANT_DK), (Poly(gat([(-5.0, -6.0), (-4.0, -6.0), (-4.4, 6.0),
                                                                                                         (-5.4, 6.0)])), ANT_DK)])
    knots = [Poly(at(oval(-2.4, -5.6, 1.3, 1.5))), Poly(at(oval(-0.6, -6.0, 1.2, 1.4)))]
    thorax = [Poly(at(spline([(0.0, -5.2), (1.2, -8.0), (3.6, -8.4), (5.6, -7.6), (6.2, -5.6), (4.4, -4.2), (1.4, -4.2)], n=4)))]
    (tgx, tgy), = at([(2.6, -7.4)])
    mass(draw, knots + thorax, ANT, sh=(1.0, 1.0), tone=ANT_DK, hi=(0.7, 0.7), hi_tone=ANT_LT, line_col=ANT_INK, gloss=(tgx, tgy, 1.6 * K, 0.6 * K))
    # the near legs
    for (u, phase, kind) in ((3.0, -1.0, "fore"), (0.8, 1.0, "mid"), (-1.4, -1.0, "hind")):
        leg(u, phase, kind, True)
    # the head: heart-shaped, glossy, the eye a black bead under a ridge, the near jaw over all
    head = Poly(hat(spline([(-2.6, -0.4), (-2.2, -3.4), (0.4, -4.8), (3.2, -4.4), (4.6, -2.2), (4.4, 0.8), (2.6, 2.6), (-0.4, 2.8), (-2.4, 1.6)], n=4)))
    (hgx, hgy), = hat([(0.6, -3.2)])
    mass(draw, head, ANT, sh=(1.3, 1.3), tone=ANT_DK, hi=(0.9, 0.9), hi_tone=ANT_LT, line_col=ANT_INK, gloss=(hgx, hgy, 1.8 * K, 0.7 * K),
         patches=[(Poly(hat(oval(1.6, 1.4, 2.4, 1.0))), ANT_DK)])
    (ex, ey), = hat([(2.4, -1.4)])
    bead(draw, ex, ey, 0.85 * hk, col=ANT_EYE, glint=(255, 236, 220))
    (b0x, b0y), (b1x, b1y) = hat([(0.4, -3.0), (3.8, -2.0 + g.k(0.0, ready=0.4, strike=0.4))])
    brow(draw, b0x, b0y, b1x, b1y, 0.9 * hk, 0.35 * hk, ANT_INK)
    jaw_tip = hat([(10.0 + gape * 0.3, 1.8 + gape * 2.6)])[0]
    _ant_jaw(draw, hat([(3.6, 1.4)])[0], jaw_tip, (0.0, 1.0), k=hk)
    _ant_feeler(draw, *hat([(2.4, -3.4), (3.0 + rub * 0.8, -7.2 + rub * 0.6), (6.6, -7.0 + wave)]), broken=True, k=hk * 0.9)
    if g.strike:
        (sx, sy), = hat([(8.6, 1.0)])
        snap(draw, sx, sy, 0.0 if d > 0 else 180.0, r=2.6, col=(255, 244, 228), rim=ANT_DK)
    if g.ready:
        dust(draw, bx - d * 9.0, base - 0.4, k=0.32, col=(222, 206, 186))


def _ant_front(draw, g, cx, base, back):
    K = ANT_K
    step = g.step
    sway = g.k(0.0, walk=step * 1.4)
    rear = g.k(0.0, 0.0, 0.0, ready=1.0, strike=-0.3)
    by = base - 8.4 - (0.8 if g.passing else 0.0) - rear * 2.6
    x = cx + sway
    gape = g.k(0.55, 0.55, 1.2, ready=1.35, strike=0.0, walk=0.5 + 0.25 * step)
    rub = g.k(0.0, 1.0, 0.0)
    wave = g.k(0.0, walk=step)
    gaster_up = g.k(0.0, 0.0, 1.0, ready=0.4, strike=0.0)
    hk = ANT_HEAD_K * K

    def legs(far):
        """Head-on the fore legs come forward beside the head, the middle ones out to the sides and the hind ones out
        and back beyond; from behind the other way about. Each up to a knee and down and out to its foot."""
        for s in (-1, 1):
            for k_ in range(3):
                fore = k_ == 0
                near = (s > 0) == (k_ != 1)     # the tripods: the fore and hind of one side with the middle of the other
                nearest = k_ == 0 if not back else k_ == 2
                if far != (not nearest and k_ != 1):
                    continue
                moving = (g.walking and ((step > 0) == near) and step != 0)
                lift = 2.0 if moving else 0.0
                if nearest:
                    foot_x, foot_y, knee_x, knee_y = 9.6, base - 0.4, 12.0, by - 7.6
                elif k_ == 1:
                    foot_x, foot_y, knee_x, knee_y = 16.4, base - 1.6, 10.6, by - 12.4
                else:
                    foot_x, foot_y, knee_x, knee_y = 14.6, base - 3.6, 8.4, by - 14.4
                foot = (x + s * (foot_x + (1.0 if moving else 0.0)) + sway * 0.3, foot_y - lift)
                if g.ready and fore:
                    foot = (x + s * 12.0, by - 13.0)
                if g.idle and g.t == 1 and fore and s > 0 and not back:
                    foot = (x + s * 6.0, by - 14.0)
                hip = (x + s * 2.6, by - 4.0)
                knee = (x + s * knee_x, knee_y - lift * 0.5)
                _ant_leg(draw, hip, knee, foot, far=far)

    if back:
        # going away: beyond, the head with its jaws spread past its sides and the feelers up; the thorax; the
        # glossy gaster nearest, its point toward us and a little to one side
        hx, hy = x - sway * 0.4, by - 12.6
        for s in (-1, 1):
            _ant_feeler(draw, (hx + s * 1.6, hy - 3.6), (hx + s * (3.6 + rub * 0.6), hy - 9.4), (hx + s * 7.6, hy - 10.0 + wave * s),
                        broken=s < 0, k=hk * 0.85, far=True)
        legs(True)
        for s in (-1, 1):
            _ant_jaw(draw, (hx + s * 2.6, hy - 3.0), (hx + s * (6.6 + gape * 1.4), hy - 8.4 + gape * 0.4), (s * 1.0, 0.0), k=hk * 0.85, far=True)
        head = Poly(oval(hx, hy, 4.8 * hk * 0.9, 3.8 * hk * 0.9))
        mass(draw, head, ANT_FAR, sh=(1.0, 1.0), tone=ANT_DK, hi=(0.7, 0.7), hi_tone=ANT_LT, line_col=ANT_INK)
        thorax = [Poly(oval(x, by - 7.6, 3.4 * K, 3.0 * K)), Poly(oval(x, by - 3.8, 1.6 * K, 1.4 * K))]
        mass(draw, thorax, ANT, sh=(1.0, 1.0), tone=ANT_DK, hi=(0.7, 0.7), hi_tone=ANT_LT, line_col=ANT_INK, gloss=(x - 1.6, by - 8.6, 1.4, 0.6))
        legs(False)
        gy = by + 2.4 - gaster_up * 2.4
        gaster = Poly(spline([(x + 1.0, gy - 6.6), (x + 6.8, gy - 3.6), (x + 7.6, gy + 1.4), (x + 4.4, gy + 5.4), (x + 1.6, gy + 6.6),
                              (x - 2.4, gy + 5.2), (x - 6.6, gy + 1.6), (x - 6.4, gy - 3.4)], n=4))
        mass(draw, gaster, ANT, sh=(1.6, 1.6), tone=ANT_DK, hi=(0.9, 0.9), hi_tone=ANT_LT, line_col=ANT_INK, gloss=(x - 3.0, gy - 2.6, 2.4, 1.2),
             patches=[(Poly([(x - 9.0, gy - 1.4), (x + 9.0, gy - 2.4), (x + 9.0, gy - 1.2), (x - 9.0, gy - 0.2)]), ANT_DK),
                      (Poly([(x - 9.0, gy + 2.6), (x + 9.0, gy + 1.6), (x + 9.0, gy + 2.8), (x - 9.0, gy + 3.8)]), ANT_DK)])
        if g.strike:
            snap(draw, hx, hy - 9.6, -90.0, r=2.4, col=(255, 244, 228), rim=ANT_DK)
        return
    # head-on: the thorax and gaster beyond (up the screen), the legs out either side, the head nearest, its jaws
    # curving in below it to crossed points
    legs(True)
    gy = by - 12.4 - gaster_up * 2.6
    mass(draw, Poly(oval(x + 0.6, gy, 5.0 * K, 3.6 * K)), ANT_FAR, sh=(1.2, 1.2), tone=ANT_DK, hi=(0.7, 0.7), hi_tone=ANT_LT, line_col=ANT_INK,
         gloss=(x - 1.6, gy - 1.6, 2.0, 0.8))
    mass(draw, [Poly(oval(x, by - 5.0, 3.2 * K, 2.6 * K))], ANT, sh=(1.0, 1.0), tone=ANT_DK, hi=(0.7, 0.7), hi_tone=ANT_LT, line_col=ANT_INK)
    legs(False)
    hx = x
    hy = by - 2.6 + g.k(0.0, ready=-1.6, strike=0.8)
    hk2 = hk * g.k(1.0, strike=1.06)
    for s in (-1, 1):
        _ant_feeler(draw, (hx + s * 2.0, hy - 3.6 * hk2), (hx + s * (4.6 + (rub * 0.8 if s > 0 else 0.0)), hy - 13.4),
                    (hx + s * 10.0, hy - 14.0 + wave * s), broken=s < 0, k=hk2 * 0.8)
    head = Poly(spline([(hx, hy - 4.6 * hk2), (hx + 3.4 * hk2, hy - 4.4 * hk2), (hx + 4.8 * hk2, hy - 1.6 * hk2), (hx + 3.8 * hk2, hy + 2.2 * hk2),
                        (hx, hy + 3.2 * hk2), (hx - 3.8 * hk2, hy + 2.2 * hk2), (hx - 4.8 * hk2, hy - 1.6 * hk2), (hx - 3.4 * hk2, hy - 4.4 * hk2)], n=4))
    mass(draw, head, ANT, sh=(1.3, 1.3), tone=ANT_DK, hi=(0.9, 0.9), hi_tone=ANT_LT, line_col=ANT_INK, gloss=(hx - 2.0 * hk2, hy - 2.6 * hk2, 1.6, 0.7),
         patches=[(Poly([(hx - 0.4, hy - 4.6 * hk2), (hx + 0.4, hy - 4.6 * hk2), (hx + 0.3, hy - 1.0 * hk2), (hx - 0.3, hy - 1.0 * hk2)]), ANT_DK)])
    for s in (-1, 1):
        (ex, ey) = (hx + s * 3.2 * hk2, hy - 1.0 * hk2)
        bead(draw, ex, ey, 0.85 * hk2 / K, col=ANT_EYE, glint=(255, 236, 220))
        brow(draw, ex + s * 1.4 * hk2, ey - 1.3 * hk2, ex - s * 1.4 * hk2, ey - 0.4 * hk2 + g.k(0.0, ready=0.3, strike=0.3), 0.8 * hk2 / K,
             0.32 * hk2 / K, ANT_INK)
    for s in (-1, 1):
        root = (hx + s * 2.2 * hk2, hy + 2.0 * hk2)
        tip = (hx - s * (0.4 - gape * 3.0), hy + 4.8 * hk2 - gape * 0.8)
        _ant_jaw(draw, root, tip, (s * 1.3, 0.3), k=hk2 / K * 1.15)
    if g.strike:
        snap(draw, hx, hy + 4.6 * hk2, 90.0, r=2.6, col=(255, 244, 228), rim=ANT_DK)
    if g.ready:
        dust(draw, cx - 9.0, base - 0.4, k=0.32, col=(222, 206, 186))


def draw_mob_armyant(draw, ox, oy, direction, frame):
    d, back, base, cx, _ = _setup(ox, oy, direction, frame, bob=STILL)
    g = Gait(frame)
    if d:
        _ant_side(draw, g, cx, base, d)
    else:
        _ant_front(draw, g, cx, base, back)


MOB_TANGLE_DRAW_FUNCTIONS = {
    "mob_caiman": draw_mob_caiman,
    "mob_dartfrog": draw_mob_dartfrog,
    "mob_sloth": draw_mob_giantsloth,
    "mob_bloodfly": draw_mob_bloodfly,
    "mob_ant": draw_mob_armyant,
}


def main():
    for name, draw_func in MOB_TANGLE_DRAW_FUNCTIONS.items():
        generate_character(name, draw_func=draw_func)
    print(f"\nGenerated {len(MOB_TANGLE_DRAW_FUNCTIONS)} mob sprites.")


if __name__ == "__main__":
    main()
