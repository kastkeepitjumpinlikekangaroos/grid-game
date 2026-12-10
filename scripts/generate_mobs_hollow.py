#!/usr/bin/env python3
"""The mobs of the Hollow (plans/mmo-zones-2-hollow.md; design/mmo.md, *Mobs*): one for each of its five
lands. It is the first zone added since the nine, so all five of its mobs are here, its first (the
Werewolf) among them.

A mob is a character nobody plays (common/model/roster/Mobs.scala): it has a sheet as every character
has, four facings by eight columns, drawn with the same kit and held to the same rules
(scripts/SPRITES.md), and is read at a glance as a creature of its ground and not as a player. Since
2026-12-10 all five are drawn on `mob_kit` (SPRITES.md, *A mob's own poses*): chibi, each a head a size up
and one touch of its own, and each lays out its own walk, idle and attack (`Gait`), where before they were
the standing picture stretched and squashed. The
Hollow is an autumn at dusk: ochre turf, purple heather, dark soil under pumpkins, wet black mud,
drifts of red and gold leaves, all under a dark grade that lanterns and cauldrons light. Each of the
five is made to hold on its own land's ground there:

- the Werewolf, of the moors (the zone's first), quick: hunched on two legs, long-armed, a slate-grey
  coat with a pale ruff at the chest, white claws, yellow eyes burning; on heather and ochre; tall ears
  lined pink, a mane over its shoulders and the ragged breeches of the man it was. Not the roster's
  Wolf or Fenrir (four legs both), nor the Yeti (white, upright, broad);
- Lantern Jack, of the pumpkin fields, slow and heavy: a carved pumpkin for a head, lit from inside
  and the brightest thing on the sheet, a body of twisted vine in a tattered indigo coat, hands of corn
  husk, an iron lantern swinging from its right one. Not the Citadel's Scarecrow (straw, a pole, a sack
  for a head);
- the Carrion Crow, of the russet wood, quick: blue-black, a heavy grey beak, one red glint, a scruffy
  crest, and it hops; black holds on red and gold leaves. Not the bird on the dead tree's tile;
- the Haunted Armour, of the manor's grounds, slow and heavy: plate with nobody in it, tarnished
  steel-blue, violet light in the helm's slit and at every joint where a body would show, a plume of
  violet ghost-fire, a greatsword dragged behind it; it fills the frame. No cape, no face: not the Death
  Knight, the Crusader or the Paladin;
- the Mandrake, of the briars, quick, and it spits from a few cells off: a fat pale root on two stubby
  legs, leaves and a purple flower on top, a wide mouth; pale tan against the briars' dark mud. Not the
  Sporeling (a toadstool) nor the Treant.

None has the roster's big eye (`ms_eye`): yellow eyes under a brow, a candle's light through a carved
hole, a red point under a brow, violet slots in a helm, two dark pits.

    python3 scripts/generate_mobs_hollow.py      # -> sprites/mob_*.png for these (run from the repo's root)
    python3 scripts/generate_mobs.py             # every mob
"""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from sprite_base import (
    Ell, Limb, Poly, arc_pts, burst, creature_setup as _setup, flame, generate_character, glow, lit, mix, shade, slash,
    stroke,
)
from mob_kit import Gait, brow, dust, fang, frame_at, lock, mass, oval, snap, spline

STILL = (0, 0, 0, 0)     # no bob of the setup's own: a mob that lays its poses out moves itself


def _pick(g, stand, idle_in=None, idle_peak=None, ready=None, strike=None, walk=None):
    """`Gait.k` for a value that is not a number (a point): standing's unless the pose names its own."""
    if g.ready and ready is not None:
        return ready
    if g.strike and strike is not None:
        return strike
    if g.idle:
        v = idle_in if g.t == 1 else idle_peak
        if v is not None:
            return v
    if g.walking and walk is not None:
        return walk
    return stand


# ===================================================================
# WEREWOLF -- the moors' mob and the zone's first: a werewolf hunched on two legs, long-armed, a
# slate-grey coat with a pale ruff, white claws, a yellow glint for eyes
# ===================================================================

# Quick, and four to a camp. Upright, so it is built to be nobody's character: no taller than a
# player for all it is broader, because it goes bent double, its back the highest thing on it and its
# head thrust out ahead of its shoulders, its arms hanging to its knuckles. Slate grey with a blue
# cast, which neither the ochre turf nor the purple heather is; the pale ruff, the muzzle's underside
# and the claws are what catch the eye. Its legs are a wolf's, bent backward at the hock. A chibi of a
# werewolf (2026-12-10, `mob_kit`): its head a size up with tall ears lined pink, yellow eyes burning
# under a brow drawn down to the muzzle, a snarl on a hinged jaw with its fangs, a mane of locks over
# its shoulders, big white claws, and **the ragged brown breeches of the man it was**, on a rope belt,
# torn off at the knee with its tail out through them. It runs bent double, its arms swinging; idle: it
# sniffs, then throws its head back and howls; ready: crouched, both claws up and spread, its mane on
# end, snarling; strike: the rake, its near arm swept down before it, three claw marks in the air.
WW = (104, 112, 142)
WW_DK = (70, 74, 104)
WW_FAR = (82, 88, 118)
WW_LT = (172, 180, 208)
WW_INK = (28, 28, 48)
WW_RUFF = (228, 222, 210)
WW_RUFF_DK = (170, 162, 160)
WW_EYE = (255, 212, 60)
WW_EYE_HOT = (255, 250, 196)
WW_NOSE = (30, 26, 40)
WW_MOUTH = (140, 34, 58)
WW_EAR = (210, 132, 152)
WW_CLAW = (248, 244, 232)
WW_PANTS = (122, 84, 58)
WW_PANTS_DK = (84, 54, 40)
WW_PANTS_LT = (168, 124, 88)
WW_PANTS_INK = (48, 28, 20)
WW_ROPE = (214, 186, 120)
WW_K = 1.3          # the head a size up: a wolf is read by its head and its ears


def _ww_mass(draw, shapes, far=False, sh=(1.5, 1.5), lw=1.2, col=None):
    """Slate fur as one mass: its shadow band, a cold rim of light up its left."""
    mass(draw, shapes, col or (WW_FAR if far else WW), sh=sh, tone=WW_DK if not far else shade(WW_DK, 0.7), hi=None if far else (1.1, 1.1),
         hi_tone=WW_LT, line_col=WW_INK, lw=lw)


def _ww_ruff(draw, shapes, sh=(1.0, 1.0)):
    mass(draw, shapes, WW_RUFF, sh=sh, tone=WW_RUFF_DK, hi=None, line_col=WW_INK, lw=1.0)


def _ww_eye(draw, x, y, s, k=1.0, flare=1.0, shut=0.0):
    """A yellow eye burning (a halo a size wider), its inner corner (away from the outer side `s`) cut down by the brow:
    a glare. `shut` closes it to a line (a howl)."""
    if shut < 0.5:
        glow(draw, x, y, 2.8 * k * flare, WW_EYE, 0.6)
        Poly([(x + s * 1.9 * k, y - 1.1 * k), (x - s * 1.6 * k, y - 0.2 * k), (x - s * 1.3 * k, y + 0.9 * k), (x + s * 1.6 * k, y + 0.8 * k)]).draw(
            draw, fill=WW_EYE)
        Ell(x - s * 0.1 * k, y + 0.15 * k, 0.6 * k, 0.55 * k).draw(draw, fill=WW_EYE_HOT)
        Ell(x - s * 0.35 * k, y + 0.2 * k, 0.32 * k, 0.5 * k).draw(draw, fill=WW_INK)
    else:
        stroke(draw, [(x + s * 1.8 * k, y - 0.2 * k), (x, y + 0.5 * k), (x - s * 1.6 * k, y)], 0.7 * k, WW_INK)
    brow(draw, x + s * 2.4 * k, y - 2.0 * k, x - s * 2.2 * k, y - 0.3 * k, 1.05 * k, 0.4 * k, WW_INK)


def _ww_head_side(draw, hx, hy, d, tilt, k, gape=0.0, ears=0.0, flare=1.0, shut=0.0):
    """The head in profile about (hx, hy), the muzzle toward `d`: a round skull and a short wolf's muzzle, the jaw on a
    hinge opened by `gape` on a red mouth and its fangs, the pale under-jaw, the black nose, the eye under its brow, the
    tall ear lined pink (`ears` -1 laid flat), a ruff of cheek fur."""
    at = frame_at(hx, hy, d * tilt, d, k)
    hinge = (0.8, 1.8)
    a = math.radians(gape * 34.0)
    c, s = math.cos(a), math.sin(a)

    def turn(pts):
        return [(hinge[0] + (u - hinge[0]) * c - (v - hinge[1]) * s, hinge[1] + (u - hinge[0]) * s + (v - hinge[1]) * c) for (u, v) in pts]

    # the far ear, beyond the skull
    _ww_mass(draw, Poly(at(lock(-0.6, -3.4, -1.6 + ears * 2.6, -6.4 - ears * 3.0, 1.9, 0.2))), far=True, sh=None, lw=1.0)
    # the mouth and the jaw under it
    mass(draw, Poly(at([(0.8, 1.0), (8.4, 1.4)] + turn([(7.8, 2.4), (1.4, 3.0)]))), WW_MOUTH, sh=None, hi=None, lw=0.6, line_col=WW_INK)
    jaw = Poly(at(turn(spline([(-1.6, 1.8), (7.6, 2.2), (8.2, 3.0), (6.8, 4.0), (0.4, 4.6), (-2.4, 3.4)], n=3))))
    mass(draw, jaw, WW_RUFF, sh=(0.5, 0.8), tone=WW_RUFF_DK, hi=None, lw=1.1, line_col=WW_INK)
    for (u, ln) in ((6.8, 1.3), (3.8, 0.9)):
        (rx, ry), (tx, ty) = at(turn([(u, 2.3), (u + 0.2, 2.3 - ln)]))
        fang(draw, rx, ry, tx - rx, ty - ry, 0.5 * k, WW_CLAW)
    cheek = [lock(-3.6, 1.0, -2.6, 2.0, 1.6, 0.3), lock(-4.4, -1.0, -2.8, 0.6, 1.5, 0.3), lock(-1.8, 3.0, -1.0, 2.6, 1.5, 0.3)]
    skull = [Poly(at(oval(0.0, -0.4, 5.2, 4.8))), Poly(at(spline([(0.8, -3.4), (5.2, -2.6), (8.8, -1.4), (9.8, 0.2), (8.8, 1.8), (0.6, 2.0)], n=3)))]
    _ww_mass(draw, skull + [Poly(at(p)) for p in cheek], sh=(1.3, 1.3))
    mass(draw, Poly(at(spline([(3.0, 0.6), (8.8, 0.6), (9.6, 1.4), (8.4, 2.0), (3.0, 2.2)], n=2))), WW_RUFF, sh=None, hi=None, lw=0.7, line_col=WW_INK)
    for (u, ln) in ((7.6, 1.8), (4.8, 1.3)):
        (rx, ry), (tx, ty) = at([(u, 1.6), (u - 0.2, 1.6 + ln)])
        fang(draw, rx, ry, tx - rx, ty - ry, 0.6 * k, WW_CLAW)
    (nx, ny), = at([(9.4, -0.4)])
    Ell(nx, ny, 1.25 * k, 1.0 * k).draw(draw, fill=WW_NOSE)
    Ell(nx - d * 0.4 * k, ny - 0.4 * k, 0.4 * k, 0.3 * k).draw(draw, fill=WW_LT)
    (ex, ey), = at([(2.4, -1.2)])
    _ww_eye(draw, ex, ey, -d, k, flare, shut)
    ear = Poly(at(lock(-1.0, -3.6, -2.2 + ears * 3.0, -6.8 - ears * 3.2, 2.3, 0.2)))
    _ww_mass(draw, ear, sh=(0.6, 0.6), lw=1.0)
    Poly(at(lock(-1.2, -3.8, -1.6 + ears * 2.2, -5.0 - ears * 2.4, 1.1, 0.15))).draw(draw, fill=WW_EAR)
    return at


def _ww_face(draw, hx, hy, k, gape=0.0, ears=0.0, flare=1.0, shut=0.0, tilt=0.0):
    """The face coming at the camera about (hx, hy): a round skull, the tall ears lined pink (`ears` -1 laid out
    flat), cheek fur out either side, the pale muzzle foreshortened with its black nose on top, the mouth under it
    opening on its fangs (`gape`), the eyes burning under brows drawn down to the muzzle."""
    at = frame_at(hx, hy, tilt, 1.0, k)
    for s in (-1, 1):
        ear = Poly(at(lock(s * 3.6, -3.4, s * (2.4 + ears * 3.0), -6.8 - ears * 2.8, 2.4, 0.2)))
        _ww_mass(draw, ear, sh=(0.6, 0.6), lw=1.0)
        Poly(at(lock(s * 3.6, -3.6, s * (1.8 + ears * 2.4), -5.2 - ears * 2.2, 1.1, 0.15))).draw(draw, fill=WW_EAR)
    cheeks = [lock(s * 5.0, u, s * 2.8, 1.2 + u * 0.3, 1.6, 0.3) for s in (-1, 1) for u in (-0.6, 1.8)]
    _ww_mass(draw, [Poly(at(oval(0.0, 0.0, 5.8, 5.2)))] + [Poly(at(p)) for p in cheeks], sh=(1.3, 1.3))
    jaw = 1.0 + gape * 2.8
    mass(draw, Poly(at(spline([(-2.8, 3.0), (2.8, 3.0), (2.2, 3.6 + jaw), (0.0, 4.4 + jaw), (-2.2, 3.6 + jaw)], n=3))), WW_MOUTH, sh=None, hi=None,
         lw=0.7, line_col=WW_INK)
    _ww_ruff(draw, [Poly(at(oval(0.0, 4.4 + jaw, 2.6, 1.3)))], sh=(0.0, 0.6))
    for s in (-1, 1):
        (rx, ry), = at([(s * 1.5, 4.0 + jaw)])
        fang(draw, rx, ry, 0.0, -1.3 * k, 0.5 * k, WW_CLAW)
    _ww_ruff(draw, [Poly(at(spline([(-3.0, 0.4), (3.0, 0.4), (3.2, 2.6), (1.6, 3.6), (-1.6, 3.6), (-3.2, 2.6)], n=3)))])
    for s in (-1, 1):
        (rx, ry), = at([(s * 1.8, 3.2)])
        fang(draw, rx, ry, 0.0, 1.8 * k, 0.6 * k, WW_CLAW)
    (nx, ny), = at([(0.0, 0.9)])
    Ell(nx, ny, 1.5 * k, 1.05 * k).draw(draw, fill=WW_NOSE)
    Ell(nx - 0.5 * k, ny - 0.35 * k, 0.5 * k, 0.3 * k).draw(draw, fill=WW_LT)
    for s in (-1, 1):
        (ex, ey), = at([(s * 2.7, -1.6)])
        _ww_eye(draw, ex, ey, s, k * 0.95, flare, shut)
    return at


def _ww_claws(draw, x, y, ang, k=1.0, spread=1.0, far=False):
    """A big paw at (x, y), its four white claws hooked out along `ang` (degrees, y down), fanned by `spread`."""
    a0 = math.radians(ang)
    _ww_mass(draw, Poly(oval(x, y, 2.9 * k, 2.6 * k, ang)), far=far, sh=(0.8, 0.8), lw=1.0)
    for i in range(4):
        a = a0 + math.radians((i - 1.5) * 16.0 * spread)
        rx, ry = x + math.cos(a) * 2.2 * k, y + math.sin(a) * 2.2 * k
        tip = (rx + math.cos(a + 0.35) * 2.8 * k, ry + math.sin(a + 0.35) * 2.8 * k)
        mass(draw, Poly([(rx - math.sin(a) * 0.7, ry + math.cos(a) * 0.7), tip, (rx + math.sin(a) * 0.7, ry - math.cos(a) * 0.7)]),
             shade(WW_CLAW, 0.6) if far else WW_CLAW, sh=None, hi=None, line_col=WW_INK, lw=0.7)


def _ww_rake(draw, x, y, ang, k=1.0):
    """Three claw marks in the air ahead of a raking paw: short pale strokes on dark rims, along `ang`."""
    a = math.radians(ang)
    ux, uy = math.cos(a), math.sin(a)
    nx, ny = -uy, ux
    for i in (-1, 0, 1):
        x0, y0 = x + nx * i * 2.2 * k - ux * 3.0 * k, y + ny * i * 2.2 * k - uy * 3.0 * k
        pts = [(x0, y0), (x0 + ux * 3.2 * k + nx * 0.6, y0 + uy * 3.2 * k + ny * 0.6), (x0 + ux * 6.0 * k, y0 + uy * 6.0 * k)]
        stroke(draw, pts, 1.9, WW_INK)
        stroke(draw, pts, 0.9, (255, 250, 238))


# its legs in profile, from the hip in the body's frame (the toes on the ground): standing, the stride each way and
# passing; crouched; the strike's lunge
_WW_LEG = {"0": ((3.4, 6.4), (-1.2, 10.6), (2.6, 0.0)), "1": ((6.4, 4.4), (4.6, 9.8), (8.2, 0.0)), "-1": ((0.6, 7.6), (-5.8, 8.6), (-3.6, 0.0)),
           "pass": ((4.6, 4.2), (0.6, 8.0), (3.0, 1.6)), "ready": ((4.2, 4.6), (-1.6, 7.8), (3.2, 0.0)), "lunge": ((5.6, 5.4), (2.4, 10.2), (6.0, 0.0)),
           "back": ((1.2, 7.0), (-4.6, 9.2), (-3.0, 0.0))}


def _werewolf_side(draw, g, cx, base, d):
    step = g.step
    hip_up = g.k(15.4, 15.2, 15.8, ready=12.8, strike=14.0, walk=(16.8 if g.passing else 15.2))
    lean = g.k(0.0, 4.0, -18.0, ready=8.0, strike=16.0, walk=10.0 + step * 2.0)
    bx = cx - d * g.k(3.0, strike=6.4)
    by = base - hip_up
    at = frame_at(bx, by, d * lean, d, 1.0)

    def P(u, v):
        return at([(u, v)])[0]

    flare = g.k(1.0, 1.0, 1.2, ready=1.35, strike=1.3)

    def leg(near):
        if g.walking:
            key = "pass" if g.passing else ("%d" % (step if near else -step))
        elif g.ready:
            key = "ready"
        elif g.strike:
            key = "lunge" if near else "back"
        else:
            key = "0"
        (ku, kv), (hu, hv), (tu, tv) = _WW_LEG[key]
        off = 0.0 if near else -1.6
        hip = P(off, 0.0)
        knee = P(ku + off, kv)
        toe = (bx + d * (tu + off + 3.0), base - tv)
        hock = (toe[0] - d * 3.6, toe[1] - 4.4 + (tv * 0.3))
        _ww_mass(draw, [Limb([hip, knee], [4.2, 2.8]), Limb([knee, hock], [2.6, 1.9]), Limb([hock, toe], [1.9, 1.8]),
                        Poly(oval(toe[0] + d * 0.6, toe[1] - 0.6, 2.6, 1.4))], far=not near, sh=(0.8, 0.6), lw=1.0)
        for i in range(3):
            fang(draw, toe[0] + d * (1.8 + i * 0.3), toe[1] - 1.2 + i * 0.5, d * 1.6, 0.6, 0.45, WW_CLAW)
        # the breeches over the thigh, torn off at the knee
        kx, ky = knee
        hem = [(kx - d * 2.6, ky - 2.4), (kx - d * 1.2, ky + 0.6), (kx, ky - 1.0), (kx + d * 1.4, ky + 0.8), (kx + d * 3.0, ky - 1.6)]
        pants = [Poly(spline([(hip[0] - d * 4.6, hip[1] - 2.4), (hip[0] + d * 4.0, hip[1] - 2.8)] + hem[::-1], closed=True, n=2))]
        mass(draw, pants, WW_PANTS_DK if not near else WW_PANTS, sh=(0.9, 0.9), tone=WW_PANTS_DK, hi=None if not near else (0.7, 0.7),
             hi_tone=WW_PANTS_LT, line_col=WW_PANTS_INK, lw=1.0)

    def arm(near, sh_, el, wr, ang, spread=1.0):
        _ww_mass(draw, [Limb([sh_, el], [3.4, 2.6]), Limb([el, wr], [2.6, 2.2]), Poly(oval(el[0], el[1], 2.2, 2.0))], far=not near, sh=(0.8, 0.6),
                 lw=1.0)
        _ww_claws(draw, wr[0], wr[1], ang, 1.0, spread, far=not near)

    # the arms' places, by pose: hanging and swinging; both up and spread; the near one raked down before it
    sw = step * 3.2 if g.walking else 0.0
    if g.ready:
        near_arm = (P(6.0, -12.8), P(4.0, -21.2), P(9.0, -24.6), -60.0 if d > 0 else -120.0, 1.4)
        far_arm = (P(5.0, -12.2), P(11.6, -11.0), P(15.6, -14.0), -30.0 if d > 0 else -150.0, 1.3)
    elif g.strike:
        near_arm = (P(6.4, -12.6), P(12.0, -8.4), P(17.0, -2.4), 50.0 if d > 0 else 130.0, 1.2)
        far_arm = (P(4.6, -12.0), P(2.6, -5.6), P(-0.6, -0.8), 100.0 if d > 0 else 80.0, 0.8)
    else:
        idle_lift = g.k(0.0, 0.0, -2.0)
        near_arm = (P(5.0, -12.6), P(7.0 - sw * 0.4, -5.4 + idle_lift), P(9.4 - sw, 1.4 + idle_lift), 80.0 if d > 0 else 100.0, 1.0)
        far_arm = (P(4.8, -12.0), P(7.4 + sw * 0.4, -5.0), P(9.4 + sw, 1.8), 80.0 if d > 0 else 100.0, 1.0)
    arm(False, *far_arm)
    leg(False)
    # the tail, out through the breeches, low behind it
    tw = g.k(0.0, 0.6, -1.0, ready=-3.0, strike=-1.0, walk=step * 1.6)
    tail = [Limb(at([(-4.6, -1.4), (-9.6, 2.4 + tw * 0.4), (-12.2, 7.6 + tw)]), [2.6, 3.4, 1.0])]
    tail += [Poly(at(lock(-9.4, 2.0 + tw * 0.4, -3.6, 1.2 + tw * 0.4, 1.8, 0.3))), Poly(at(lock(-10.6, 4.4 + tw * 0.7, -2.6, 3.4 + tw * 0.5, 1.6, 0.3)))]
    _ww_mass(draw, tail, sh=(1.0, 1.0))
    # the body: haunch, a hump of a back, the chest out ahead; the mane over its shoulders; the ruff down its front
    hackles = g.k(1.0, 1.0, 0.9, ready=1.6, strike=1.3)
    mane = [lock(u, v, -3.6 * hackles, -2.0 * hackles - 0.6, 2.0, 0.3) for (u, v) in ((-2.0, -10.2), (0.6, -13.2), (3.4, -15.4), (6.2, -16.4))]
    body = [Poly(at(oval(-1.0, -2.0, 5.8, 5.4))),
            Poly(at(spline([(-4.6, -4.2), (-2.2, -11.2), (3.4, -15.4), (8.4, -15.6), (11.0, -11.4), (9.4, -5.6), (5.0, -2.0), (1.6, 1.6)], n=3)))]
    _ww_mass(draw, body + [Poly(at(p)) for p in mane], sh=(1.7, 1.7))
    ruff = [Poly(at(lock(u, v, 2.2, 3.6, 2.2, 0.3))) for (u, v) in ((10.4, -14.6), (12.0, -11.4), (11.8, -8.0), (10.0, -5.2))]
    _ww_ruff(draw, ruff + [Poly(at(oval(10.6, -11.0, 3.4, 5.0, -18.0)))])
    leg(True)
    # the rope belt
    stroke(draw, at([(-5.2, -4.4), (0.0, -3.6), (5.2, -2.6)]), 1.8, WW_PANTS_INK)
    stroke(draw, at([(-5.2, -4.4), (0.0, -3.6), (5.2, -2.6)]), 1.0, WW_ROPE)
    stroke(draw, at([(4.6, -2.6), (5.6, 0.6)]), 1.0, WW_ROPE)
    # the head, out ahead of the shoulders
    hu, hv = _pick(g, (11.8, -16.4), (13.2, -14.6), (10.4, -18.4), (12.4, -15.0), (13.6, -15.6),
                   (12.4, -16.0) if not g.passing else (12.0, -16.8))
    tilt = g.k(0.0, 20.0, -46.0, ready=6.0, strike=-6.0, walk=4.0)
    gape = g.k(0.15, 0.1, 1.0, ready=0.75, strike=1.15, walk=0.35)
    ears = g.k(0.0, 0.3, -0.5, ready=-0.9, strike=-0.8, walk=-0.3)
    shut = 1.0 if (g.idle and g.t == 2) else 0.0
    if g.ready:
        arm(True, *near_arm)
    _ww_head_side(draw, *P(hu, hv), d, lean + tilt, WW_K, gape, ears, flare, shut)
    if not g.ready:
        arm(True, *near_arm)
    if g.strike:
        (rx, ry) = near_arm[2]
        _ww_rake(draw, rx + d * 4.0, ry - 1.0, 60.0 if d > 0 else 120.0)


def _werewolf_front(draw, g, cx, base, back):
    step = g.step
    m = -1.0 if back else 1.0
    crouch = g.k(0.0, 0.0, -0.6, ready=2.6, strike=1.0, walk=(-1.2 if g.passing else 0.4))
    sway = g.k(0.0, walk=step * 1.2)
    by = base - 15.0 + crouch
    at = frame_at(cx + sway, by, g.k(0.0, walk=step * 3.0), 1.0, 1.0)

    def P(u, v):
        return at([(u, v)])[0]

    flare = g.k(1.0, 1.0, 1.2, ready=1.35, strike=1.3)
    hackles = g.k(1.0, 1.0, 0.9, ready=1.6, strike=1.3)
    # the legs: bowed apart, bent back at the hock, the breeches torn off at the knee
    for s in (-1, 1):
        lift = 2.0 if (g.walking and step * s > 0) else 0.0
        spread = g.k(0.0, ready=1.6, strike=0.8)
        hip = P(s * 4.0, 0.0)
        foot = (cx + s * (6.0 + spread), base - 1.4 - lift)
        knee = (cx + sway + s * (7.4 + spread * 0.6), by + 6.4 - lift * 0.4)
        _ww_mass(draw, [Limb([hip, knee], [3.8, 2.8]), Limb([knee, foot], [2.4, 2.0]), Poly(oval(foot[0] + s * 0.4, foot[1] + 0.4, 2.8, 1.6))],
                 sh=(0.8, 0.6), lw=1.0, far=back)
        if not back:
            for i in (-1, 0, 1):
                fang(draw, foot[0] + s * 0.4 + i * 1.3, foot[1] + 1.0, i * 0.3, 1.3, 0.45, WW_CLAW)
        kx, ky = knee
        hem = [(kx + s * 2.6, ky - 1.6), (kx + s * 1.0, ky + 0.8), (kx - s * 0.4, ky - 0.6), (kx - s * 1.8, ky + 0.6), (kx - s * 2.8, ky - 2.0)]
        mass(draw, Poly(spline([P(s * 0.4, -3.4), P(s * 6.6, -3.8)] + hem, n=2)), WW_PANTS, sh=(0.9, 0.9), tone=WW_PANTS_DK, hi=(0.7, 0.7),
             hi_tone=WW_PANTS_LT, line_col=WW_PANTS_INK, lw=1.0)
    if back:
        # the tail, out through the breeches and off to one side
        tw = g.k(0.0, 0.6, -0.8, ready=-1.6, strike=-0.6, walk=step * 1.4)
        tail = [Limb([P(1.6, -2.4), P(5.6, 1.4 + tw * 0.3), P(8.2, 6.4 + tw)], [2.6, 3.4, 1.0]),
                Poly(at(lock(5.2, 1.0, 3.4, 0.8, 1.8, 0.3))), Poly(at(lock(6.4, 3.6, 2.8, 2.2, 1.6, 0.3)))]
        _ww_mass(draw, tail, sh=(1.0, 1.0))
    # the arms' places, by pose
    sw = step * 1.8 if g.walking else 0.0
    if g.ready:
        arms = {s: (P(s * 10.6, -10.4), P(s * 15.0, -14.6), P(s * 14.0, -21.4), -90.0 - s * 30.0, 1.4) for s in (-1, 1)}
    elif g.strike:
        ns = -m      # its right: the camera's left head-on
        arms = {ns: (P(ns * 10.6, -10.4), P(ns * 8.4, -4.0), P(ns * 2.4, 0.6), 90.0 + ns * 50.0, 1.2),
                -ns: (P(-ns * 10.6, -10.4), P(-ns * 15.0, -5.4), P(-ns * 15.6, 1.2), 90.0, 1.0)}
    else:
        lift = g.k(0.0, 0.0, -1.6)
        arms = {s: (P(s * 10.6, -10.4), P(s * 14.4, -4.0 + lift), P(s * 14.2, 3.0 + s * sw * m + lift), 90.0 - s * 10.0, 1.0) for s in (-1, 1)}
    # the body: the haunches, and over them the broad hunched shoulders, the mane over them; the ruff down its chest
    mane = [lock(s * u, v, s * 3.2 * hackles, -2.4 * hackles, 2.1, 0.3) for s in (-1, 1) for (u, v) in ((10.4, -9.6), (7.4, -12.0), (3.8, -13.2))]
    body = [Poly(at(oval(0.0, -3.0, 8.4, 6.6))), Poly(at(oval(0.0, -9.6, 12.0, 5.6)))]
    if back:
        mane += [lock(s * u, -4.0 + u * 0.2, s * 2.2, -0.6, 1.8, 0.3) for s in (-1, 1) for u in (8.0,)]
    _ww_mass(draw, body + [Poly(at(p)) for p in mane], sh=(1.7, 1.7))
    if not back:
        ruff = [Poly(at(lock(u, -7.6 + abs(u) * 0.3, u * 0.35, 4.4, 2.0, 0.3))) for u in (-4.6, -1.6, 1.6, 4.6)]
        ruff += [Poly(at(lock(s * 7.0, -12.0, s * 2.4, 2.6, 2.0, 0.3))) for s in (-1, 1)]
        _ww_ruff(draw, ruff + [Poly(at(spline([(-8.0, -13.4), (8.0, -13.4), (5.0, -5.0), (0.0, -2.4), (-5.0, -5.0)], n=3)))])
    else:
        stroke(draw, at([(-7.0, -10.6), (-3.6, -8.6)]), 0.8, WW_DK)
        stroke(draw, at([(7.0, -10.6), (3.6, -8.6)]), 0.8, WW_DK)
    stroke(draw, at([(-7.4, -1.6), (0.0, -0.4), (7.4, -1.6)]), 1.8, WW_PANTS_INK)
    stroke(draw, at([(-7.4, -1.6), (0.0, -0.4), (7.4, -1.6)]), 1.0, WW_ROPE)
    if not back:
        stroke(draw, at([(2.4, -0.6), (3.2, 2.6)]), 1.0, WW_ROPE)
    gape = g.k(0.15, 0.1, 1.0, ready=0.75, strike=1.1, walk=0.35)
    ears = g.k(0.0, 0.3, -0.5, ready=-0.9, strike=-0.8, walk=-0.3)
    shut = 1.0 if (g.idle and g.t == 2) else 0.0
    hy = by - 16.4 - (1.2 if back else 0.0) + g.k(0.0, 1.4, -2.4, ready=1.6, strike=2.4, walk=(0.4 if not g.passing else 0.0))
    hx = cx + sway * 1.4
    if back:
        for s in (-1, 1):
            arm = arms[s]
            _ww_mass(draw, [Limb([arm[0], arm[1]], [3.6, 2.8]), Limb([arm[1], arm[2]], [2.8, 2.3])], sh=(0.8, 0.6), lw=1.0)
            _ww_claws(draw, arm[2][0], arm[2][1], arm[3], 1.0, arm[4])
        # the head beyond, looking back over its shoulder: one eye and the muzzle's tip past its edge
        hat = frame_at(hx, hy, g.k(0.0, 6.0, -24.0), 1.0, WW_K)
        for s in (-1, 1):
            ear = Poly(hat(lock(s * 3.6, -3.4, s * (2.4 - 0.9 * 3.0 * (1 if g.ready else 0)), -6.8, 2.4, 0.2)))
            _ww_mass(draw, ear, sh=(0.6, 0.6), lw=1.0)
        mass(draw, Poly(hat(spline([(3.0, 0.0), (7.4, 0.4), (8.4, 1.6), (7.2, 2.6), (3.0, 2.6)], n=3))), WW, sh=None, hi=None, line_col=WW_INK,
             lw=1.0)
        Ell(*hat([(7.8, 0.8)])[0], 1.0 * WW_K, 0.8 * WW_K).draw(draw, fill=WW_NOSE)
        cheeks = [lock(s * 5.0, u, s * 2.8, 1.2 + u * 0.3, 1.6, 0.3) for s in (-1, 1) for u in (-0.6, 1.8)]
        _ww_mass(draw, [Poly(hat(oval(0.0, 0.0, 5.8, 5.2)))] + [Poly(hat(p)) for p in cheeks], sh=(1.3, 1.3))
        if not shut:
            (ex, ey), = hat([(4.4, -1.4)])
            glow(draw, ex, ey, 2.4 * WW_K, WW_EYE, 0.55)
            Ell(ex, ey, 1.0 * WW_K, 0.7 * WW_K).draw(draw, fill=WW_EYE)
            brow(draw, ex - 1.8 * WW_K, ey - 1.6 * WW_K, ex + 1.2 * WW_K, ey - 0.3 * WW_K, 0.9 * WW_K, 0.35 * WW_K, WW_INK)
        mane = [lock(s * u, v, s * (1.2 + u * 0.3) * hackles, -3.2 * hackles, 2.2, 0.3) for s in (-1, 1)
                for (u, v) in ((1.4, -10.4), (4.2, -10.2), (7.0, -9.4), (9.6, -8.2))]
        _ww_mass(draw, [Poly(at(p)) for p in mane], sh=(1.2, 1.2))
        if g.strike:
            _ww_rake(draw, cx - 9.0, base - 30.0, -60.0)
        return
    _ww_face(draw, hx, hy, WW_K * g.k(1.0, strike=1.1), gape, ears, flare, shut, tilt=g.k(0.0, 10.0, 0.0, walk=step * 4.0))
    for s in (-1, 1):
        arm = arms[s]
        _ww_mass(draw, [Limb([arm[0], arm[1]], [3.6, 2.8]), Limb([arm[1], arm[2]], [2.8, 2.3])], sh=(0.8, 0.6), lw=1.0)
        _ww_claws(draw, arm[2][0], arm[2][1], arm[3], 1.0, arm[4])
    if g.strike:
        x, y = arms[-m][2]
        _ww_rake(draw, x + m * 2.0, y + 2.6, 110.0 if m > 0 else 70.0)


def draw_mob_werewolf(draw, ox, oy, direction, frame):
    d, back, base, cx, _ = _setup(ox, oy, direction, frame, bob=STILL)
    g = Gait(frame)
    if d:
        _werewolf_side(draw, g, cx, base, d)
    else:
        _werewolf_front(draw, g, cx, base, back)


# ===================================================================
# LANTERN JACK -- the pumpkin fields' mob: a pumpkin grown too big to carry in that got up, carved,
# a candle alight in it; a body of twisted vine in a tattered indigo coat, arms ending in flails of corn
# ===================================================================

# Slow and heavy, and three to a camp, so it fills the frame. The head is the brightest thing on the
# sheet: orange with its ribs, and through its carved eyes and its grin the candle's yellow. Its fields
# are dark soil and ochre turf, both warm, so the coat is a cold indigo, the vine a dark green, and the
# corn the only straw on it, at the ends of its arms. A chibi of a jack-o'-lantern (2026-12-10,
# `mob_kit`): the pumpkin as wide as its coat and half its height, its eyes cut slanting down to the
# middle over a jagged grin (an evil one: a jack-o'-lantern grins), the light in the cuts and a small deep
# halo round the face (a halo round the whole pumpkin washed it pale), **the lid's cut round the stem
# leaking light**, the coat a bell of tatters with a collar of leaves and a patch, and **an iron lantern
# swinging from its right hand**: its fist of fire. It lumbers rocking, the lantern swinging; idle: the
# candle gutters, then the face flares and it throws its head back cackling; ready: the lantern heaved up
# over its head, flaring; strike: smashed down onto the ground before it, a burst of fire and dust.
JACK = (240, 126, 38)
JACK_DK = (196, 82, 26)
JACK_LT = (255, 186, 92)
JACK_INK = (104, 36, 16)
JACK_FLESH = (255, 196, 96)
JACK_LIGHT = (255, 226, 110)
JACK_HOT = (255, 250, 214)
JACK_STEM = (104, 98, 50)
JACK_COAT = (70, 62, 140)
JACK_COAT_DK = (46, 40, 100)
JACK_COAT_LT = (118, 110, 190)
JACK_COAT_INK = (22, 18, 54)
JACK_PATCH = (118, 62, 70)
JACK_VINE = (66, 104, 54)
JACK_VINE_DK = (40, 70, 36)
JACK_LEAF = (96, 140, 60)
JACK_CORN = (230, 200, 112)
JACK_CORN_DK = (184, 148, 72)
JACK_IRON = (60, 56, 70)
JACK_IRON_LT = (128, 122, 140)
JACK_GLASS = (255, 210, 96)
JACK_HEAD = 1.0


def _jk_lantern(draw, x, y, ang=0.0, flare=1.0, far=False, k=1.3):
    """The lantern hung from the hand at (x, y), swung `ang` degrees about it: a ring, a little roof, an iron cage
    round its glowing panes and the flame in it, a foot; a warm halo round it (`flare` makes it burn up)."""
    at = frame_at(x, y, ang, 1.0, k)
    (gx, gy), = at([(0.0, 6.6)])
    glow(draw, gx, gy, 6.4 * flare * k, (255, 170, 60), 0.7 if not far else 0.4)
    stroke(draw, at(arc_pts(0.0, 0.6, 1.2, 1.2, 180, 360, 6)), 1.0, JACK_IRON)
    mass(draw, Poly(at([(-2.2, 2.6), (2.2, 2.6), (3.4, 4.2), (-3.4, 4.2)])), JACK_IRON, sh=None, hi=(0.5, 0.5), hi_tone=JACK_IRON_LT,
         line_col=shade(JACK_IRON, 1.4), lw=0.8)
    mass(draw, Poly(at([(-2.8, 4.0), (2.8, 4.0), (2.8, 9.4), (-2.8, 9.4)])), JACK_GLASS, sh=None, hi=None, line_col=JACK_IRON, lw=1.0,
         patches=[(Poly(at([(0.6, 3.8), (3.2, 3.8), (3.2, 9.8), (0.6, 9.8)])), (236, 150, 52))])
    flame(draw, *at([(0.0, 8.6)])[0], 2.6 * flare * k, 4.0 * flare * k, colors=((255, 120, 30), (255, 196, 70), JACK_HOT), line=False)
    for u in (-2.8, 0.0, 2.8):
        stroke(draw, at([(u, 4.0), (u, 9.4)]), 0.8, JACK_IRON)
    mass(draw, Poly(at([(-3.4, 9.2), (3.4, 9.2), (2.6, 10.8), (-2.6, 10.8)])), JACK_IRON, sh=None, hi=None, line_col=shade(JACK_IRON, 1.4), lw=0.8)


def _jk_hand(draw, x, y, ang, far=False):
    """A hand of dry corn husk: four straw fingers fanned from the wrist at (x, y) along `ang` (degrees, y down),
    bound with a twist of vine."""
    col = shade(JACK_CORN, 0.7) if far else JACK_CORN
    fingers = []
    for (da, ln) in ((-34.0, 4.6), (-11.0, 5.6), (12.0, 5.4), (34.0, 4.4)):
        a = math.radians(ang + da)
        fingers.append(Poly(lock(x, y, math.cos(a) * ln, math.sin(a) * ln, 0.95, 0.15)))
    mass(draw, fingers + [Ell(x, y, 2.0, 2.0)], col, sh=(0.6, 0.6), tone=JACK_CORN_DK, hi=None, line_col=shade(JACK_CORN_DK, 1.6), lw=0.8)
    Ell(x, y, 1.5, 1.5).draw(draw, fill=JACK_VINE_DK)


def _jk_cut(draw, pts, flare=1.0):
    """A hole carved in the pumpkin: its cut rim of pale flesh, and the candle's light in it, hot at its heart."""
    cx_ = sum(p[0] for p in pts) / len(pts)
    cy_ = sum(p[1] for p in pts) / len(pts)
    Poly(pts).draw(draw, fill=JACK_INK)
    Poly([(cx_ + (x - cx_) * 0.84, cy_ + (y - cy_) * 0.84 + 0.2) for (x, y) in pts]).draw(draw, fill=JACK_FLESH)
    Poly([(cx_ + (x - cx_) * 0.66, cy_ + (y - cy_) * 0.66 + 0.35) for (x, y) in pts]).draw(draw, fill=JACK_LIGHT)
    k = 0.34 * min(1.4, flare)
    Poly([(cx_ + (x - cx_) * k, cy_ + (y - cy_) * k + 0.45) for (x, y) in pts]).draw(draw, fill=JACK_HOT)


def _jk_head(draw, hx, hy, d, back, tilt=0.0, flare=1.0, grin=1.0, k=1.0):
    """The pumpkin about (hx, hy), tilted `tilt` degrees: five lobes with their ribs, its shadow side, a gloss, the
    stem curled with a leaf and a tendril, the lid's cut round it leaking light; head-on two eyes cut slanting down
    to the middle, a nose and a jagged grin (`grin` opens it), in profile the near eye and half the grin at its
    front, from behind nothing carved. A small deep halo round the face, the light in the cuts."""
    side = d if d else 1
    at = frame_at(hx, hy, side * tilt, side, k)
    if d:
        lobes = [oval(0.0, 0.0, 9.6, 9.4), oval(3.6, 0.4, 7.4, 9.0), oval(-4.2, 0.4, 6.6, 8.8), oval(6.6, 0.8, 4.6, 8.0)]
    else:
        lobes = [oval(0.0, 0.0, 7.0, 9.6), oval(4.8, 0.4, 6.4, 9.2), oval(-4.8, 0.4, 6.4, 9.2), oval(8.0, 1.0, 4.4, 8.2), oval(-8.0, 1.0, 4.4, 8.2)]
    if not back:
        (fx, fy), = at([(2.6 if d else 0.0, 1.6)])
        glow(draw, fx, fy, 11.6 * k * (0.9 + 0.1 * flare), (255, 150, 40), 0.42 * flare)
    # its shadow side, the screen's right (head-on and from behind: in profile the face is on that side, and lit)
    shade_side = [] if d else [(Poly(at(spline([(3.4, -10.0), (13.0, -10.0), (13.0, 11.0), (3.0, 11.0), (6.0, 0.0)], n=2))),
                                mix(JACK, JACK_DK, 0.45), JACK_DK)]
    mass(draw, [Poly(at(l)) for l in lobes], JACK, sh=(2.2, 2.0), tone=JACK_DK, hi=(1.4, 1.4), hi_tone=JACK_LT, line_col=JACK_INK, lw=1.4,
         patches=shade_side, gloss=at([(-4.6 if (d or 1) > 0 else 4.6, -5.4)])[0] + (2.8 * k, 1.5 * k))
    ribs = (-4.6, 4.6, -8.4, 8.4) if not d else (1.4, -3.8, 6.8)
    for u in ribs:
        stroke(draw, at([(u * 0.92, -8.4), (u * 1.08, 0.0), (u * 0.94, 8.6)]), 0.9, JACK_INK)
    # the lid's cut round the stem, its light leaking
    lid = at([(-3.8, -7.0), (-2.2, -8.2), (-0.8, -7.2), (0.8, -8.4), (2.2, -7.2), (3.8, -8.0)])
    stroke(draw, lid, 1.4, JACK_INK)
    stroke(draw, lid, 0.7, JACK_LIGHT)
    mass(draw, Limb(at([(0.0, -8.0), (0.6, -11.6), (2.8, -12.8), (4.2, -11.8)]), [1.9, 1.5, 1.0, 0.5]), JACK_STEM, sh=(0.5, 0.0), hi=None,
         line_col=shade(JACK_STEM, 1.6), lw=0.9)
    mass(draw, Poly(at(spline([(-0.6, -9.0), (-3.6, -12.0), (-7.2, -11.4), (-4.4, -9.0)], n=3))), JACK_LEAF, sh=(0.5, 0.5), hi=None,
         line_col=JACK_VINE_DK, lw=0.8)
    stroke(draw, at([(1.0, -9.2), (3.6, -9.6), (5.0, -11.0), (4.2, -12.4), (3.2, -11.6)]), 0.6, JACK_VINE)
    if back:
        return at
    if d:
        _jk_cut(draw, at([(1.6, -4.4), (6.6, -1.8), (2.6, -0.6)]), flare)
        _jk_cut(draw, at([(1.4, 2.6), (3.6, 3.4), (5.0, 2.6), (6.8, 3.4), (8.6, 2.0), (8.0, 5.0 + grin), (5.0, 6.2 + grin), (2.4, 5.4 + grin * 0.6)]),
                flare)
        return at
    for s in (-1, 1):
        _jk_cut(draw, at([(s * 7.4, -5.0), (s * 1.6, -2.2), (s * 5.4, -0.2)]), flare)
    _jk_cut(draw, at([(0.0, 0.2), (-1.3, 2.4), (1.3, 2.4)]), flare)
    g_ = grin
    _jk_cut(draw, at([(-8.4, 2.8), (-6.2, 3.8), (-4.8, 2.8), (-3.0, 4.0), (-1.0, 3.0), (1.0, 4.0), (3.0, 3.0), (4.8, 4.0), (6.2, 2.8), (8.4, 2.2),
                      (6.8, 6.0 + g_ * 0.8), (5.2, 5.2 + g_ * 0.6), (3.6, 7.0 + g_), (1.6, 6.2 + g_ * 0.8), (-0.4, 7.4 + g_), (-2.4, 6.4 + g_ * 0.8),
                      (-4.4, 7.0 + g_), (-6.0, 5.6 + g_ * 0.6)]), flare)
    return at


def _jk_coat(draw, at, back, flap=0.0, side=0):
    """The coat hung from its shoulders in its frame `at` (the neck at nought): a bell of indigo to its tattered hem,
    a patch, buttons, a collar of leaves; head-on open down its front on the dark vine of its body, in profile along
    its front edge (`side` the facing), from behind a seam of tatters."""
    w = 9.6
    hem = [(w + 2.2, 23.4), (w - 0.6, 26.4 + flap), (w - 2.8, 23.8), (w - 5.0, 26.8), (w - 7.2, 24.0), (1.8, 26.6 - flap), (-0.8, 23.8),
           (-3.0, 26.8 + flap), (-w + 5.6, 24.0), (-w + 3.2, 26.4), (-w + 0.8, 23.6), (-w - 2.2, 25.6 - flap)]
    outline = [(-6.6, 0.0), (6.6, 0.0), (w, 4.0), (w + 1.6, 14.0)] + hem + [(-w - 1.6, 14.0), (-w, 4.0)]
    shadow = Poly(at([(2.6, -2.0), (16.0, -2.0), (16.0, 30.0), (3.6, 30.0)]))
    patches = [(shadow, JACK_COAT_DK, shade(JACK_COAT_DK, 0.6))]
    if side:
        patches.append((Poly(at([(w - 2.4, -0.4), (w + 3.0, -0.4), (w + 4.0, 28.0), (w - 1.6, 28.0)])), JACK_VINE_DK))
        patches.append((Poly(at([(-6.8, 10.6), (-2.8, 9.0), (-1.6, 13.2), (-5.6, 14.8)])), JACK_PATCH))
    elif not back:
        patches.append((Poly(at([(-1.6, -0.4), (1.6, -0.4), (3.0, 28.0), (-3.0, 28.0)])), JACK_VINE_DK))
        patches.append((Poly(at([(-8.6, 13.6), (-4.6, 12.0), (-3.4, 16.2), (-7.4, 17.8)])), JACK_PATCH))
    else:
        patches.append((Poly(at([(1.4, 9.6), (5.6, 8.0), (6.8, 12.4), (2.6, 14.0)])), JACK_PATCH))
    mass(draw, Poly(at(outline)), JACK_COAT, sh=(1.8, 1.6), tone=JACK_COAT_DK, hi=(1.2, 1.2), hi_tone=JACK_COAT_LT, line_col=JACK_COAT_INK, lw=1.3,
         patches=patches)
    if not back:
        for v in (5.0, 10.6, 16.2):
            u = (w - 3.4) if side else -2.6
            (bx_, by_), = at([(u, v)])
            Ell(bx_, by_, 0.95, 0.95).draw(draw, fill=JACK_COAT_INK)
            Ell(bx_, by_, 0.6, 0.6).draw(draw, fill=(214, 186, 120))
    # the collar of leaves at its neck
    leaves = [lock(-1.0, 0.4, -6.4, -1.4, 2.0, 0.3), lock(1.0, 0.4, 6.4, -1.4, 2.0, 0.3), lock(-2.6, 0.8, -4.0, 3.2, 1.8, 0.3),
              lock(2.6, 0.8, 4.0, 3.2, 1.8, 0.3), lock(0.0, 1.0, 0.0, 3.8, 1.8, 0.3)]
    mass(draw, [Poly(at(l)) for l in leaves], JACK_LEAF, sh=(0.7, 0.7), tone=JACK_VINE, hi=None, line_col=JACK_VINE_DK, lw=0.9)


def _jk_vine(draw, pts, w0, w1, far=False):
    """A limb of twisted vine through `pts`: dark green, a lighter strand winding round it."""
    col = JACK_VINE if not far else JACK_VINE_DK
    mass(draw, Limb(pts, [w0, w1]), col, sh=(0.7, 0.0), tone=JACK_VINE_DK, hi=None, line_col=shade(JACK_VINE_DK, 1.4), lw=0.9)
    (x0, y0), (x1, y1) = pts[0], pts[-1]
    ln = math.hypot(x1 - x0, y1 - y0) or 1.0
    nx, ny = -(y1 - y0) / ln, (x1 - x0) / ln
    twist = []
    for i in range(7):
        t = i / 6.0
        off = (w0 * (1 - t) + w1 * t) * 0.6 * math.sin(t * math.pi * 3.0)
        twist.append((x0 + (x1 - x0) * t + nx * off, y0 + (y1 - y0) * t + ny * off))
    stroke(draw, twist, 0.7, lit(col, 0.5))


def _jk_feet(draw, x, y, d=0, far=False):
    """A foot of vine roots splayed on the ground at (x, y)."""
    col = JACK_VINE_DK if far else JACK_VINE
    toes = [Limb([(x, y - 0.6), (x + (d or 1) * 3.2, y + 0.4)], [1.3, 0.5]), Limb([(x, y - 0.6), (x - (d or 1) * 2.2, y + 0.4)], [1.2, 0.4])]
    if not d:
        toes.append(Limb([(x, y - 0.6), (x, y + 0.8)], [1.2, 0.4]))
    mass(draw, toes, col, sh=None, hi=None, line_col=shade(JACK_VINE_DK, 1.4), lw=0.8)


def _jk_arm(draw, sh_, hand, s, far=False):
    """A sleeve of the coat from the shoulder `sh_` to the wrist at `hand`, bent at the elbow out to side `s`."""
    el = ((sh_[0] + hand[0]) / 2.0 + s * 1.4, (sh_[1] + hand[1]) / 2.0)
    cuff = (hand[0] * 0.72 + el[0] * 0.28, hand[1] * 0.72 + el[1] * 0.28)
    mass(draw, [Limb([sh_, el], [3.4, 3.2]), Limb([el, cuff], [3.2, 3.6])], JACK_COAT_DK if far else JACK_COAT, sh=None if far else (1.0, 1.0),
         tone=JACK_COAT_DK, hi=None if far else (0.8, 0.8), hi_tone=JACK_COAT_LT, line_col=JACK_COAT_INK, lw=1.1)


def _jk_fire(draw, x, base):
    """The lantern smashed on the ground at x: tongues of fire, a burst, dust."""
    for (u, h, f) in ((-4.0, 6.4, 1), (3.6, 7.6, -1), (0.0, 9.0, 1)):
        flame(draw, x + u, base - 0.6, h * 0.6, h, sway=u * 0.2, flip=f)
    burst(draw, x, base - 4.0, 4.6, (255, 170, 60), rim=(170, 60, 20))
    dust(draw, x, base - 0.4, k=0.8, col=(206, 178, 140), rim=(120, 90, 64))


def _jack_front(draw, g, cx, base, back):
    step = g.step
    m = -1.0 if back else 1.0
    rs = -m                 # its right side, which carries the lantern: the camera's left head-on
    crouch = g.k(0.0, 0.0, 0.0, ready=1.2, strike=2.2, walk=(-0.8 if g.passing else 0.4))
    rock = g.k(0.0, -1.0, 0.0, ready=0.0, strike=0.0, walk=step * 3.6)
    ny = base - 31.0 + crouch
    nx = cx + g.k(0.0, walk=step * 1.2)
    at = frame_at(nx, ny, rock, 1.0, 1.0)

    def P(u, v):
        return at([(u, v)])[0]

    # the legs, stubs of vine under the hem
    for s in (-1, 1):
        lift = 1.8 if (g.walking and step * s > 0) else 0.0
        fx = cx + s * (4.6 + g.k(0.0, ready=0.6, strike=1.2))
        _jk_vine(draw, [P(s * 3.6, 23.0), (fx, base - 1.4 - lift)], 2.6, 2.0, far=back)
        _jk_feet(draw, fx, base - 0.8 - lift, 0, far=back)
    # the lantern in its right hand, by pose: hanging and swinging; heaved up beside its head; smashed down before it
    swing = g.k(0.0, -0.6, 0.6, walk=-step * 1.0)
    if g.ready:
        lhand, lang = P(rs * 13.0, -9.4), 180.0 - rs * 24.0
        ohand, oang = P(-rs * 13.6, 6.0), 90.0 + rs * 40.0
    elif g.strike:
        lhand, lang = (cx + rs * 3.4, base - 15.4), 0.0
        ohand, oang = P(-rs * 12.6, 7.0), 90.0 + rs * 30.0
    else:
        lhand, lang = P(rs * 13.8, 12.0 + swing), rs * (8.0 + swing * 10.0)
        ohand, oang = P(-rs * 13.6, 12.4 - swing), 90.0 + rs * 24.0
    flare = g.k(1.0, 0.75, 1.4, ready=1.5, strike=1.6)
    _jk_coat(draw, at, back, flap=step * 0.8 if g.walking else g.k(0.0, ready=-0.6, strike=1.0))
    _jk_arm(draw, P(-rs * 8.4, 2.4), ohand, -rs)
    _jk_hand(draw, ohand[0], ohand[1], oang)
    if not g.ready:
        _jk_arm(draw, P(rs * 8.4, 2.4), lhand, rs)
        _jk_hand(draw, lhand[0], lhand[1], 90.0)
        _jk_lantern(draw, lhand[0], lhand[1] + 0.6, lang, flare)
    # the head
    tilt = g.k(0.0, 8.0, -14.0, ready=-6.0, strike=6.0, walk=step * 4.0) * m
    hy = ny - 8.6 + g.k(0.0, 0.4, -1.2, ready=0.4, strike=1.6, walk=(-0.8 if g.passing else 0.0))
    grin = g.k(1.0, 0.6, 2.2, ready=1.6, strike=2.4)
    _jk_head(draw, nx, hy, 0, back, tilt, flare, grin, 1.04)
    if g.ready:
        _jk_lantern(draw, lhand[0], lhand[1], lang, flare)
        _jk_arm(draw, P(rs * 8.4, 2.4), lhand, rs)
        _jk_hand(draw, lhand[0], lhand[1], -90.0)
    if g.strike:
        _jk_fire(draw, lhand[0], base)


def _jack_side(draw, g, cx, base, d):
    step = g.step
    crouch = g.k(0.0, 0.0, 0.0, ready=1.0, strike=2.0, walk=(-0.8 if g.passing else 0.4))
    lean = g.k(4.0, 4.0, 0.0, ready=-6.0, strike=12.0, walk=5.0 + step * 2.4)
    nx = cx - d * g.k(1.0, strike=3.0)
    ny = base - 31.0 + crouch
    at = frame_at(nx, ny, d * lean, d, 1.0)

    def P(u, v):
        return at([(u, v)])[0]

    flare = g.k(1.0, 0.75, 1.4, ready=1.5, strike=1.6)
    swing = g.k(0.0, 0.0, 0.0, walk=step * 1.0)
    # the near hand carries the lantern (whichever way it faces: as the Scarecrow's bar); by pose
    if g.ready:
        lhand, lang = P(-5.0, -9.6), d * 132.0
    elif g.strike:
        lhand, lang = (nx + d * 14.6, base - 15.6), d * -6.0
    else:
        lhand, lang = P(7.4 + swing * 2.6, 13.4), -d * (10.0 + swing * 18.0)
    ohand = P(-6.4 - swing * 2.6, 12.6) if not g.acting else P(-9.4, 8.0)

    def leg(near):
        sw = (step if near else -step) * 3.8 if g.walking else g.k(0.0, ready=(1.2 if near else -1.6), strike=(2.4 if near else -2.4))
        lift = 1.8 if (g.walking and sw > 0) else 0.0
        off = 0.0 if near else 1.8
        fx = nx + d * (sw - off * 0.4)
        _jk_vine(draw, [P(-off * 0.6, 22.6), (fx, base - 1.4 - lift)], 2.6, 2.0, far=not near)
        _jk_feet(draw, fx, base - 0.8 - lift, d, far=not near)

    # the far arm, behind the coat
    _jk_arm(draw, P(-2.0, 2.6), ohand, -d, far=True)
    _jk_hand(draw, ohand[0], ohand[1], 100.0 if d > 0 else 80.0, far=True)
    if g.ready:
        _jk_lantern(draw, lhand[0], lhand[1], lang, flare)
    leg(False)
    leg(True)
    _jk_coat(draw, at, False, flap=step * 0.8 if g.walking else g.k(0.0, ready=-0.6, strike=1.0), side=d)
    nsh = P(2.2, 2.6)
    if g.ready:
        _jk_arm(draw, nsh, lhand, -d)
        _jk_hand(draw, lhand[0], lhand[1], -90.0)
    tilt = g.k(0.0, 8.0, -16.0, ready=-8.0, strike=8.0, walk=step * 3.0)
    hy = ny - 8.4 + g.k(0.0, 0.4, -1.2, ready=0.4, strike=1.4, walk=(-0.8 if g.passing else 0.0))
    grin = g.k(1.0, 0.6, 2.2, ready=1.6, strike=2.4)
    _jk_head(draw, nx + d * 1.6, hy, d, False, tilt + lean * 0.5, flare, grin, 1.04)
    # the near arm: hanging with the lantern, or thrown down before it
    if not g.ready:
        _jk_arm(draw, nsh, lhand, d)
        _jk_hand(draw, lhand[0], lhand[1], 90.0)
        _jk_lantern(draw, lhand[0], lhand[1] + 0.6, lang, flare)
    if g.strike:
        _jk_fire(draw, lhand[0], base)
        slash(draw, nx + d * 5.0, ny + 8.0, 13.0, (-70.0 if d > 0 else -110.0), (60.0 if d > 0 else -240.0), color=(255, 196, 96), width=3.0,
              rim=(170, 60, 20))


def draw_mob_lanternjack(draw, ox, oy, direction, frame):
    d, back, base, cx, _ = _setup(ox, oy, direction, frame, bob=STILL)
    g = Gait(frame)
    if d:
        _jack_side(draw, g, cx, base, d)
    else:
        _jack_front(draw, g, cx, base, back)


# ===================================================================
# CARRION CROW -- the russet wood's mob: a big crow, low and long, blue-black with a sheen of blue on
# its back, a heavy grey beak and one red glint of an eye. It hops.
# ===================================================================

# Quick and light, and five to a camp: a murder of them. Black holds on the wood's red and gold
# leaves and on the turf, and a blue sheen along its every upper edge gives the black its planes. It
# never walks: it hops (crouched, in the air over its shadow with its wings up and its feet tucked,
# landing with them spread). The bird on the dead tree's tile is part of a tile, small, and still; this
# one is as long as a goose and drawn bigger than a crow is (`CROW_K`). A chibi of a crow (2026-12-10,
# `mob_kit`): its head a size up with **a scruffy crest of three feathers and shaggy hackles at its
# throat**, the heavy beak hooked at its tip (open on a red mouth to caw), its one red eye glowing under
# a brow drawn down toward the beak. Idle: it cocks its head, then caws, wings half out; ready: it
# mantles, wings flung up and open, crest raised, beak open; strike: the peck, its neck shot out and
# down, its wings swept back. From behind it looks over its shoulder, its beak and an eye past its head.
CROW = (46, 48, 74)
CROW_DK = (26, 26, 44)
CROW_FAR = (34, 34, 54)
CROW_FLIGHT = (32, 32, 52)
CROW_SHEEN = (104, 122, 190)
CROW_INK = (12, 12, 24)
CROW_BEAK = (172, 174, 188)
CROW_BEAK_DK = (112, 112, 132)
CROW_HOOK = (70, 68, 86)
CROW_EYE = (255, 58, 50)
CROW_EYE_HOT = (255, 206, 132)
CROW_MOUTH = (160, 40, 66)
CROW_LEG = (86, 82, 100)
CROW_K = 1.22       # it is drawn this much bigger than it is authored: as long as a goose, its head a size up besides


def _cw_mass(draw, shapes, far=False, sh=(1.4, 1.4), lw=1.2, col=None):
    """Blue-black as one mass: its shadow band near black, the sheen of blue along its upper left."""
    mass(draw, shapes, col or (CROW_FAR if far else CROW), sh=sh, tone=CROW_DK, hi=None if far else (1.0, 1.0), hi_tone=CROW_SHEEN,
         line_col=CROW_INK, lw=lw)


def _cw_wing(draw, at, shoulder, wa, hand, fan, sec, z=1.0, far=False, mirror=1.0):
    """A wing from `shoulder` (points of `at`'s frame) as one broad blade: its arm out along `wa` (degrees, y down)
    to the wrist, five fingered primaries fanned about `hand` by `fan`, the trailing edge of secondaries scalloped
    back to the shoulder along `sec`; the flight feathers near black, the coverts a band of the body's blue-black
    along its leading edge. `mirror` flips the angles across the upright (the left of a front view)."""
    def dirv(a):
        r = math.radians(a if mirror > 0 else 180.0 - a)
        return math.cos(r), math.sin(r)

    sx, sy = shoulder
    L = 5.4 * z
    ax, ay = dirv(wa)
    wx, wy = sx + ax * L, sy + ay * L
    angs = [hand + (i - 2) * fan / 4.0 for i in range(5)]
    angs.sort(key=lambda a: abs(((a - wa) + 180.0) % 360.0 - 180.0))
    lens = (9.4, 10.2, 9.8, 9.0, 8.2)
    pts, cov = [(sx, sy), (wx, wy)], [(sx, sy), (wx, wy)]
    for i, a in enumerate(angs):
        ux, uy = dirv(a)
        ln = lens[i] * z
        pts.append((wx + ux * ln, wy + uy * ln))
        cov.append((wx + ux * ln * 0.42, wy + uy * ln * 0.42))
        if i < 4:
            vx, vy = dirv((a + angs[i + 1]) / 2.0)
            pts.append((wx + vx * ln * 0.7, wy + vy * ln * 0.7))
    sx_, sy_ = dirv(sec)
    for (t, ln) in ((0.66, 7.2), (0.33, 6.4), (0.02, 4.6)):
        px, py = sx + (wx - sx) * t, sy + (wy - sy) * t
        pts.append((px + sx_ * ln * z, py + sy_ * ln * z))
        pts.append((px + sx_ * ln * z * 0.78 + (wx - sx) * 0.14, py + sy_ * ln * z * 0.78 + (wy - sy) * 0.14))
        cov.append((px + sx_ * ln * z * 0.45, py + sy_ * ln * z * 0.45))
    pts = pts[:-1]
    mass(draw, Poly(at(pts)), shade(CROW_FLIGHT, 0.6) if far else CROW_FLIGHT, sh=(1.0, 1.0), tone=shade(CROW_DK, 0.5),
         hi=None if far else (0.9, 0.9), hi_tone=mix(CROW_SHEEN, CROW_FLIGHT, 0.25), line_col=CROW_INK, lw=1.0,
         patches=[(Poly(at(cov)), CROW_FAR if far else CROW, CROW_DK)])


# the wing's angles in profile (degrees, y down, the bird facing right: 180 back, 270 up): arm, hand, fan,
# secondaries; by pose
_CW_SIDE = {"fold": (176.0, 168.0, 8.0, 166.0), "ruffle": (186.0, 174.0, 18.0, 168.0), "half": (212.0, 194.0, 28.0, 176.0),
            "lift": (226.0, 206.0, 26.0, 182.0), "up": (254.0, 236.0, 30.0, 198.0), "spread": (204.0, 182.0, 42.0, 160.0),
            "mantle": (240.0, 218.0, 44.0, 190.0), "back": (194.0, 180.0, 12.0, 172.0)}
# and head-on or from behind, the right wing's (the left mirrored): folded at its side, out, up over it
_CW_FRONT = {"fold": (16.0, 94.0, 10.0, 96.0), "ruffle": (4.0, 86.0, 20.0, 92.0), "half": (-16.0, 56.0, 30.0, 78.0),
             "lift": (-32.0, 28.0, 26.0, 70.0), "up": (-66.0, -52.0, 30.0, 22.0), "spread": (-8.0, 14.0, 40.0, 58.0),
             "mantle": (-48.0, -26.0, 44.0, 38.0), "back": (26.0, 104.0, 12.0, 100.0), "cross": (80.0, 100.0, 10.0, 150.0)}


def _cw_key(g):
    if g.walking:
        return "up" if g.passing else ("lift" if g.step > 0 else "spread")
    if g.ready:
        return "mantle"
    if g.strike:
        return "back"
    if g.idle:
        return "half" if g.t == 2 else "ruffle"
    return "fold"


def _cw_eye(draw, x, y, s, k=1.0):
    """The red eye, glowing (a tight halo: a wide one on a black head is goggles), its top cut by a brow drawn down
    toward the beak (`s` the beak's side), a ridge of sheen over the brow."""
    glow(draw, x, y, 2.3 * k, CROW_EYE, 0.5)
    Ell(x, y, 1.3 * k, 1.12 * k).draw(draw, fill=CROW_EYE)
    Ell(x + s * 0.15 * k, y + 0.15 * k, 0.55 * k, 0.5 * k).draw(draw, fill=CROW_EYE_HOT)
    x0, y0, x1, y1 = x - s * 2.3 * k, y - 2.0 * k, x + s * 1.9 * k, y - 0.15 * k
    brow(draw, x0, y0, x1, y1, 1.25 * k, 0.5 * k, CROW)
    stroke(draw, [(x0 - s * 0.2 * k, y0 - 1.15 * k), (x1 - s * 0.6 * k, y1 - 1.05 * k)], 0.55 * k, CROW_SHEEN)


def _cw_head_side(draw, g, hx, hy, d, tilt, k, gape=0.0, crest=1.0):
    """The head in profile about (hx, hy), the beak toward `d`: a big round head, the crest of three feathers swept
    back (`crest` stands them up), hackles at the throat, the heavy beak (the lower mandible on a hinge opened by
    `gape` on its red mouth), the red eye under its brow."""
    at = frame_at(hx, hy, d * tilt, d, k)
    hinge = (3.4, 0.9)
    a = math.radians(gape * 30.0)
    c, s = math.cos(a), math.sin(a)

    def turn(pts):
        return [(hinge[0] + (u - hinge[0]) * c - (v - hinge[1]) * s, hinge[1] + (u - hinge[0]) * s + (v - hinge[1]) * c) for (u, v) in pts]

    if gape > 0.1:
        mass(draw, Poly(at([(3.0, 0.6), (9.8, 1.0)] + turn([(9.2, 2.0), (3.6, 2.4)]))), CROW_MOUTH, sh=None, hi=None, lw=0.6, line_col=CROW_INK)
    lower = Poly(at(turn(spline([(3.2, 1.2), (8.2, 1.5), (10.4, 1.9), (8.2, 3.0), (3.6, 2.9)], n=3))))
    mass(draw, lower, CROW_BEAK_DK, sh=None, hi=None, lw=0.9, line_col=CROW_INK)
    upper = Poly(at(spline([(2.8, -1.9), (6.6, -2.0), (10.2, -0.8), (12.0, 1.0), (11.4, 2.8), (10.6, 1.4), (7.0, 1.2), (3.0, 1.4)], n=3)))
    hook = Poly(at([(9.6, -4.0), (14.0, -4.0), (14.0, 6.0), (9.0, 6.0)]))
    mass(draw, upper, CROW_BEAK, sh=(0.6, 0.7), tone=CROW_BEAK_DK, hi=None, lw=1.0, line_col=CROW_INK,
         patches=[(hook, CROW_HOOK, shade(CROW_HOOK, 0.8))])
    cr = [lock(-1.4, -4.4, -2.8 * crest, -3.6 * crest, 1.35, 0.3), lock(-3.2, -3.4, -3.8 * crest, -1.6 * crest, 1.2, 0.3),
          lock(0.6, -4.9, -0.9 * crest, -3.8 * crest, 1.15, 0.3)]
    hack = [lock(1.2, 4.0, 1.4, 2.8, 1.25, 0.3), lock(-0.8, 4.5, 0.2, 3.0, 1.25, 0.3), lock(-2.8, 3.8, -0.8, 2.4, 1.1, 0.3)]
    tuft = [lock(2.4, -1.6, 2.8, 0.5, 1.15, 0.2)]
    _cw_mass(draw, [Poly(at(oval(0.0, 0.0, 5.3, 5.0)))] + [Poly(at(p)) for p in cr + hack + tuft], sh=(1.3, 1.3), lw=1.15)
    (ex, ey), = at([(1.7, -0.9)])
    _cw_eye(draw, ex, ey, d, k)
    return at


def _cw_tail(draw, at, root, ang_, k=1.0, z=1.0):
    """The tail: four long feathers fanned about `ang_` from `root`, the outer one short (a feather gone)."""
    feathers = []
    for (da, ln, w) in ((-11.0, 9.6, 1.9), (-3.5, 10.4, 2.0), (4.0, 10.0, 2.0), (11.5, 6.8, 1.8)):
        a = math.radians(ang_ + da)
        feathers.append(Poly(at(lock(root[0], root[1], math.cos(a) * ln * z, math.sin(a) * ln * z, w * z, 0.1))))
    _cw_mass(draw, feathers, sh=(1.0, 1.0), lw=1.0)


def _cw_foot(draw, x, y, d=0, far=False, tuck=0.0):
    """A foot from its ankle at (x, y): three toes forward, one back; `tuck` curls them under."""
    col = shade(CROW_LEG, 0.7) if far else CROW_LEG
    if d:
        toes = [Limb([(x, y), (x + d * (3.4 - tuck * 1.8), y + 1.0 - tuck * 0.2)], [0.75, 0.55]),
                Limb([(x, y), (x + d * (2.4 - tuck * 1.2), y + 1.6 - tuck * 0.4)], [0.75, 0.55]),
                Limb([(x, y), (x - d * (2.0 - tuck * 0.8), y + 1.2)], [0.7, 0.5])]
    else:
        toes = [Limb([(x, y), (x + kk * (2.0 - tuck * 0.8), y + 1.5 - abs(kk) * 0.4 - tuck * 0.5)], [0.75, 0.55]) for kk in (-1, 0, 1)]
    mass(draw, toes, col, sh=None, hi=None, line_col=CROW_INK, lw=0.6)


def _crow_side(draw, g, cx, base, d):
    K = CROW_K
    step = g.step
    if g.walking:
        air = 3.8 if g.passing else (0.0 if step > 0 else 0.9)
    else:
        air = g.k(0.0, strike=0.4)
    crouch = g.k(0.0, 0.0, -0.4, ready=1.0, strike=0.6, walk=(1.8 if step > 0 else (0.0 if g.passing else 0.5)))
    bx = cx - d * (1.4 + (5.4 if g.strike else 0.0))
    by = base - air + crouch
    lean = g.k(-6.0, -4.0, -10.0, ready=-16.0, strike=20.0, walk={1.0: 14.0, 0.0: -6.0, -1.0: -14.0}[step])
    at = frame_at(bx, by, d * lean, d, K)
    wa, hand, fan, sec = _CW_SIDE[_cw_key(g)]
    tail_a = g.k(156.0, 154.0, 150.0, ready=170.0, strike=194.0, walk={1.0: 172.0, 0.0: 164.0, -1.0: 190.0}[step])

    def leg(near):
        off = 0.0 if near else -1.5
        (hx_, hy_), = at([(0.8 + off, -5.2)])
        if g.walking and g.passing:
            (ax, ay), = at([(-1.6 + off, -3.2)])
            heel = ((hx_ + ax) / 2.0 - d * 0.6, (hy_ + ay) / 2.0 + 0.6)
            tuck = 1.0
        elif g.walking and step < 0:
            ax, ay = bx + d * (2.8 + off) * K, base - air - 1.0
            heel = ((hx_ + ax) / 2.0 - d * 0.8, (hy_ + ay) / 2.0)
            tuck = 0.0
        else:
            ax, ay = bx + d * (1.0 + off + (0.8 if g.strike else 0.0)) * K, base - air - 1.0
            heel = ((hx_ + ax) / 2.0 - d * (0.8 + crouch * 0.8), (hy_ + ay) / 2.0)
            tuck = 0.0
        mass(draw, Limb([(hx_, hy_), heel, (ax, ay)], [1.2, 0.9, 0.85]), CROW_LEG if near else shade(CROW_LEG, 0.7), sh=None, hi=None,
             line_col=CROW_INK, lw=0.6)
        _cw_foot(draw, ax, ay, d, far=not near, tuck=tuck)

    # the far wing, its feathers over the back when it is up
    _cw_wing(draw, at, (2.0, -12.6), wa - 8.0, hand - 8.0, fan, sec - 4.0, z=0.92, far=True)
    leg(False)
    _cw_tail(draw, at, (-7.0, -7.6), tail_a)
    body = [Poly(at(oval(-1.4, -9.0, 7.8, 5.0, -16.0))), Poly(at(lock(1.4, -4.8, 0.4, 1.8, 1.5, 0.3))),
            Poly(at(lock(-1.6, -4.6, -0.4, 1.6, 1.5, 0.3)))]
    _cw_mass(draw, body, sh=(1.5, 1.5))
    leg(True)
    _cw_wing(draw, at, (3.0, -11.8), wa, hand, fan, sec)
    hu, hv = _pick(g, (5.2, -15.6), (5.6, -15.0), (4.6, -16.6), (3.0, -16.2), (8.4, -13.4),
                   {1.0: (6.4, -14.4), 0.0: (5.0, -15.8), -1.0: (4.4, -16.2)}[step] if g.walking else None)
    (hx, hy), = at([(hu, hv)])
    tilt = g.k(0.0, 18.0, -38.0, ready=-14.0, strike=-6.0, walk={1.0: 6.0, 0.0: -4.0, -1.0: -2.0}[step]) + lean
    gape = g.k(0.05, 0.0, 1.1, ready=0.75, strike=1.15, walk=0.15 if g.passing else 0.0)
    crest = g.k(1.0, 1.0, 1.35, ready=1.6, strike=1.25, walk=1.2 if g.passing else 1.0)
    hat = _cw_head_side(draw, g, hx, hy, d, tilt, K, gape, crest)
    if g.strike:
        (sx, sy), = hat([(12.4, 1.8)])
        snap(draw, sx, sy, 20.0 if d > 0 else 160.0, r=2.6, col=(255, 238, 226), rim=CROW_MOUTH)


def _cw_face(draw, x, y, k, roll=0.0, gape=0.0, crest=1.0, side=1):
    """The head coming at the camera about (x, y), turned three-quarters toward `side` and rolled `roll` degrees: the
    round head, the crest, the shaggy chin, the heavy hooked beak out and down toward `side` (opened by `gape` on its
    red mouth), the near eye big and the far one by the beak's root, each under a brow drawn down toward the beak. (A
    beak down the middle of a round face between two eyes is an owl.)"""
    at = frame_at(x, y, roll * side, side, k)
    cr = [lock(-0.6, -4.6, -0.4 * crest, -3.9 * crest, 1.4, 0.3), lock(-2.4, -4.0, -2.4 * crest, -2.8 * crest, 1.2, 0.3),
          lock(1.2, -4.6, 1.4 * crest, -3.2 * crest, 1.05, 0.3)]
    hack = [lock(-3.6, 3.0, -1.2, 2.6, 1.3, 0.3), lock(-1.4, 4.2, -0.4, 2.9, 1.3, 0.3), lock(1.2, 4.2, 0.6, 2.6, 1.2, 0.3)]
    hinge = (1.4, 1.6)
    a = math.radians(gape * 30.0)
    c, s_ = math.cos(a), math.sin(a)

    def turn(pts):
        return [(hinge[0] + (u - hinge[0]) * c - (v - hinge[1]) * s_, hinge[1] + (u - hinge[0]) * s_ + (v - hinge[1]) * c) for (u, v) in pts]

    _cw_mass(draw, [Poly(at(oval(0.0, 0.0, 5.5, 5.1)))] + [Poly(at(p)) for p in cr + hack], sh=(1.3, 1.3), lw=1.15)
    (fx, fy), = at([(2.9, -1.9)])
    Ell(fx, fy, 0.8 * k, 0.75 * k).draw(draw, fill=CROW_EYE)
    brow(draw, fx - side * 1.6 * k, fy - 1.6 * k, fx + side * 1.2 * k, fy - 0.3 * k, 0.9 * k, 0.35 * k, CROW)
    if gape > 0.1:
        mass(draw, Poly(at([(1.0, 0.8), (6.4, 2.6)] + turn([(5.6, 3.8), (1.4, 2.6)]))), CROW_MOUTH, sh=None, hi=None, lw=0.6, line_col=CROW_INK)
    mass(draw, Poly(at(turn(spline([(1.2, 1.8), (4.4, 2.6), (6.4, 3.8), (4.6, 4.4), (1.6, 3.4)], n=3)))), CROW_BEAK_DK, sh=None, hi=None, lw=0.9,
         line_col=CROW_INK)
    upper = Poly(at(spline([(0.6, -1.0), (3.6, -0.4), (6.0, 1.4), (7.4, 3.8), (6.8, 5.2), (6.0, 3.6), (3.6, 2.4), (0.8, 2.0)], n=3)))
    hook = Poly(at([(5.6, 2.6), (9.0, 2.0), (9.0, 7.0), (5.2, 7.0)]))
    mass(draw, upper, CROW_BEAK, sh=(0.6, 0.7), tone=CROW_BEAK_DK, hi=None, lw=1.0, line_col=CROW_INK,
         patches=[(hook, CROW_HOOK, shade(CROW_HOOK, 0.8))])
    _cw_mass(draw, Poly(at(lock(-0.4, -1.4, 2.8, 0.8, 1.3, 0.2))), sh=(0.6, 0.6), lw=0.9)
    (ex, ey), = at([(-1.6, -1.3)])
    _cw_eye(draw, ex, ey, side, k)
    return at


def _crow_front(draw, g, cx, base):
    K = CROW_K
    step = g.step
    if g.walking:
        air = 3.8 if g.passing else (0.0 if step > 0 else 0.9)
    else:
        air = g.k(0.0, strike=0.4)
    crouch = g.k(0.0, 0.0, -0.4, ready=1.0, strike=0.6, walk=(1.6 if step > 0 else (0.0 if g.passing else 0.5)))
    by = base - air + crouch
    sway = g.k(0.0, walk=step * 0.8)
    at = frame_at(cx + sway, by, 0.0, 1.0, K)
    key = _cw_key(g)
    wa, hand, fan, sec = _CW_FRONT[key]
    for s in (-1, 1):
        if g.walking and g.passing:
            (ax, ay), = at([(s * 2.0, -3.4)])
            tuck = 1.0
        else:
            ax, ay = cx + s * 2.2 * K, base - air - 1.0
            tuck = 0.0
        (hx_, hy_), = at([(s * 2.0, -5.2)])
        mass(draw, Limb([(hx_, hy_), (ax, ay)], [1.2, 0.9]), CROW_LEG, sh=None, hi=None, line_col=CROW_INK, lw=0.6)
        _cw_foot(draw, ax, ay, 0, tuck=tuck)
    for s in (-1, 1):
        _cw_wing(draw, at, (s * 4.6, -12.0), wa, hand, fan, sec, z=0.82, mirror=s)
    _cw_mass(draw, [Poly(at(oval(0.0, -9.6, 6.6, 6.2))), Poly(at(lock(-1.8, -4.2, -0.4, 1.8, 1.6, 0.3))),
                    Poly(at(lock(1.8, -4.2, 0.4, 1.8, 1.6, 0.3)))], sh=(1.6, 1.6))
    k = K * g.k(1.0, strike=1.14)
    hv = g.k(-16.8, -16.6, -17.8, ready=-15.6, strike=-13.4, walk=(-16.2 if step > 0 else -16.8))
    roll = g.k(0.0, 14.0, -6.0, ready=0.0, strike=0.0, walk=-step * 4.0)
    (hx, hy), = at([(0.0, hv)])
    side = -1 if (g.walking and step < 0) else 1
    fat = _cw_face(draw, hx, hy, k, roll, g.k(0.05, 0.0, 1.0, ready=0.7, strike=1.2), g.k(1.0, 1.0, 1.35, ready=1.6, strike=1.25,
                                                                                         walk=1.2 if g.passing else 1.0), side)
    if g.strike:
        (sx, sy), = fat([(7.2, 5.6)])
        snap(draw, sx, sy, 70.0, r=2.6, col=(255, 238, 226), rim=CROW_MOUTH)


def _crow_back(draw, g, cx, base):
    K = CROW_K
    step = g.step
    if g.walking:
        air = 3.8 if g.passing else (0.0 if step > 0 else 0.9)
    else:
        air = g.k(0.0, strike=0.4)
    crouch = g.k(0.0, 0.0, -0.4, ready=1.0, strike=0.6, walk=(1.6 if step > 0 else (0.0 if g.passing else 0.5)))
    by = base - air + crouch
    sway = g.k(0.0, walk=-step * 0.8)
    at = frame_at(cx + sway, by, 0.0, 1.0, K)
    key = _cw_key(g)
    for s in (-1, 1):
        if g.walking and g.passing:
            (ax, ay), = at([(s * 2.0, -3.4)])
            tuck = 1.0
        else:
            ax, ay = cx + s * 2.2 * K, base - air - 1.0
            tuck = 0.0
        (hx_, hy_), = at([(s * 2.0, -5.2)])
        mass(draw, Limb([(hx_, hy_), (ax, ay)], [1.2, 0.9]), CROW_LEG, sh=None, hi=None, line_col=CROW_INK, lw=0.6)
        _cw_foot(draw, ax, ay, 0, far=True, tuck=tuck)
    # the head beyond, looking back over its shoulder: its beak and an eye past the edge of its head
    hv = g.k(-16.8, -16.6, -18.2, ready=-15.4, strike=-19.0, walk=(-16.2 if step > 0 else -16.8))
    k = K * g.k(1.0, strike=0.92)
    turn_ = g.k(1.0, 1.0, 1.0, ready=0.6, strike=0.0)
    (hx, hy), = at([(0.4, hv)])
    hat = frame_at(hx, hy, g.k(0.0, 10.0, -26.0, ready=-8.0, strike=0.0), 1.0, k)
    if turn_ > 0.3:
        gape = g.k(0.0, 0.0, 1.0, ready=0.6)
        hinge = (3.6, 0.8)
        a = math.radians(gape * 28.0)
        c, s_ = math.cos(a), math.sin(a)
        low = [(hinge[0] + (u - hinge[0]) * c - (v - hinge[1]) * s_, hinge[1] + (u - hinge[0]) * s_ + (v - hinge[1]) * c)
               for (u, v) in spline([(3.6, 1.0), (7.6, 1.4), (9.0, 1.8), (7.0, 2.6), (3.8, 2.6)], n=3)]
        if gape > 0.1:
            mass(draw, Poly(hat([(3.6, 0.6), (8.6, 1.0), (8.0, 2.2), (4.0, 2.4)])), CROW_MOUTH, sh=None, hi=None, lw=0.6, line_col=CROW_INK)
        mass(draw, Poly(hat(low)), CROW_BEAK_DK, sh=None, hi=None, lw=0.9, line_col=CROW_INK)
        mass(draw, Poly(hat(spline([(3.4, -1.6), (6.8, -1.4), (9.6, 0.0), (10.4, 1.6), (9.4, 2.0), (6.6, 1.2), (3.6, 1.2)], n=3))), CROW_BEAK,
             sh=(0.5, 0.5), tone=CROW_BEAK_DK, hi=None, lw=0.9, line_col=CROW_INK,
             patches=[(Poly(hat([(8.2, -3.0), (12.0, -3.0), (12.0, 4.0), (8.0, 4.0)])), CROW_HOOK)])
    crest = g.k(1.0, 1.0, 1.35, ready=1.6, strike=1.25, walk=1.2 if g.passing else 1.0)
    cr = [lock(0.0, -4.4, -0.6 * crest, -3.8 * crest, 1.4, 0.3), lock(-2.0, -3.8, -2.6 * crest, -2.6 * crest, 1.2, 0.3),
          lock(1.8, -4.2, 1.4 * crest, -3.2 * crest, 1.1, 0.3)]
    _cw_mass(draw, [Poly(hat(oval(0.0, 0.0, 5.4, 5.0)))] + [Poly(hat(p)) for p in cr], sh=(1.3, 1.3), lw=1.15)
    if turn_ > 0.3:
        (ex, ey), = hat([(3.5, -1.0)])
        glow(draw, ex, ey, 2.0 * k, CROW_EYE, 0.5)
        Ell(ex, ey, 0.95 * k, 0.95 * k).draw(draw, fill=CROW_EYE)
        brow(draw, ex - 2.0 * k, ey - 1.7 * k, ex + 1.0 * k, ey - 0.4 * k, 1.0 * k, 0.4 * k, CROW)
    if g.strike:
        snap(draw, hx + 3.0, hy - 7.6 * k, -70.0, r=2.4, col=(255, 238, 226), rim=CROW_MOUTH)
    _cw_mass(draw, [Poly(at(oval(0.0, -9.6, 6.6, 6.2)))], sh=(1.6, 1.6))
    tail_up = g.k(0.0, ready=-0.6, strike=-1.2, walk=(-1.0 if step < 0 else 0.0))
    _cw_tail(draw, at, (0.0, -7.6 + tail_up), 90.0, z=0.62)
    if key in ("fold", "ruffle", "back"):
        for s in (-1, 1):
            wa, hand, fan, sec = _CW_FRONT["cross" if key != "ruffle" else "fold"]
            _cw_wing(draw, at, (s * 5.6, -14.4), wa, hand if key != "ruffle" else 104.0, fan, sec, z=0.94, mirror=s)
    else:
        wa, hand, fan, sec = _CW_FRONT[key]
        for s in (-1, 1):
            _cw_wing(draw, at, (s * 4.6, -12.0), wa, hand, fan, sec, z=0.82, mirror=s)


def draw_mob_carrioncrow(draw, ox, oy, direction, frame):
    d, back, base, cx, _ = _setup(ox, oy, direction, frame, bob=STILL)
    g = Gait(frame)
    if d:
        _crow_side(draw, g, cx, base, d)
    elif back:
        _crow_back(draw, g, cx, base)
    else:
        _crow_front(draw, g, cx, base)


# ===================================================================
# HAUNTED ARMOUR -- the manor grounds' mob: a suit of plate walking with nobody in it, tarnished
# steel-blue, a violet light in the helm's slit and at every joint where a body would show, its
# greatsword dragged behind it
# ===================================================================

# Slow and heavy, and two to a camp, so it fills the frame: a great helm on a broad barrel of a
# breastplate between great round pauldrons, as nobody's body is built, and a sword nearly as long as it
# is tall. Steel-blue, a cold mid tone that neither the manor's gravel nor its dull lawn is, with
# patches of green tarnish; and where the plates part (the neck, the waist, the elbows, the knees)
# nothing but the violet light. No cape, no face, no crown, no trim of gold: those are the Death
# Knight's, the Crusader's and the Paladin's, who are somebody. A chibi of a haunted suit (2026-12-10,
# `mob_kit`): the helm a size up, its slit cut in a V that scowls with two hot points of violet in it,
# **a plume of violet ghost-fire curling up from its crown** where a knight's plume would be, the steel's
# shadow side painted in, **its left pauldron cracked with the light inside showing through**, wisps
# leaking at its neck. It clanks (stiff stamps, the helm rattling on its empty neck, the sword's point
# scraping sparks); idle: the helm turns to look, then **lifts clean off its neck**, the light pouring
# out under it; ready: the greatsword heaved up over its right shoulder in both gauntlets; strike:
# brought down onto the ground before it, an arc, dust and a flash of violet.
ARM = (128, 146, 182)
ARM_DK = (84, 94, 130)
ARM_FAR = (98, 110, 148)
ARM_LT = (210, 222, 242)
ARM_INK = (28, 30, 58)
ARM_TARNISH = (108, 146, 118)
ARM_GLOW = (190, 112, 255)
ARM_GLOW_HOT = (248, 226, 255)
ARM_GLOW_DK = (104, 48, 168)
GHOST = ((150, 82, 232), (204, 146, 255), (248, 230, 255))
ARM_BLADE = (192, 202, 220)
ARM_BLADE_DK = (124, 134, 160)
ARM_GRIP = (78, 58, 84)
ARM_GUARD = (136, 120, 96)


def _ar_plate(draw, shapes, far=False, sh=(1.5, 1.5), lw=1.2, patches=(), gloss=None):
    """Steel as one mass: its shadow band, a rim of light up its left, its line a deep slate."""
    mass(draw, shapes, ARM_FAR if far else ARM, sh=sh, tone=ARM_DK if not far else shade(ARM_DK, 0.7), hi=None if far else (1.0, 1.0),
         hi_tone=ARM_LT, line_col=ARM_INK, lw=lw, patches=patches, gloss=gloss)


def _ar_gap(draw, x, y, rx, ry, k=1.0):
    """Where plates part and a body would show: the violet light and nothing else, a halo round it."""
    glow(draw, x, y, max(rx, ry) * 1.9, ARM_GLOW, 0.6)
    Ell(x, y, rx, ry).draw(draw, fill=ARM_GLOW)
    Ell(x, y - ry * 0.1, rx * 0.55, ry * 0.45).draw(draw, fill=ARM_GLOW_HOT)


def _ar_wisp(draw, x, y, h, sway=0.0, flip=1.0):
    """A tongue of the violet ghost-fire, standing on (x, y)."""
    flame(draw, x, y, h * 0.62, h, colors=GHOST, sway=sway, flip=flip)


def _ar_sword(draw, hilt, tip, far=False, w=2.3):
    """The greatsword from its grip at `hilt` to its point at `tip`: a broad dull blade with its fuller, a
    crossguard of dull bronze, the grip and its pommel past the hand."""
    (hx, hy), (tx, ty) = hilt, tip
    ln = math.hypot(tx - hx, ty - hy) or 1.0
    ux, uy = (tx - hx) / ln, (ty - hy) / ln
    nx, ny = -uy, ux
    gx, gy = hx + ux * 2.8, hy + uy * 2.8
    blade = Poly([(gx + nx * w, gy + ny * w), (tx - ux * 3.4 + nx * w * 0.85, ty - uy * 3.4 + ny * w * 0.85), (tx, ty),
                  (tx - ux * 3.4 - nx * w * 0.85, ty - uy * 3.4 - ny * w * 0.85), (gx - nx * w, gy - ny * w)])
    half = Poly([(gx, gy), (tx, ty), (tx - ux * 3.4 - nx * w * 0.85, ty - uy * 3.4 - ny * w * 0.85), (gx - nx * w, gy - ny * w)])
    col = shade(ARM_BLADE, 0.6) if far else ARM_BLADE
    mass(draw, blade, col, sh=None, hi=None, line_col=ARM_INK, lw=1.0, patches=[(half, ARM_BLADE_DK if not far else shade(ARM_BLADE_DK, 0.6))])
    stroke(draw, [(gx + ux * 1.6, gy + uy * 1.6), (tx - ux * 5.4, ty - uy * 5.4)], 0.7, shade(col, 1.0))
    mass(draw, Limb([(gx + nx * 4.8, gy + ny * 4.8), (gx - nx * 4.8, gy - ny * 4.8)], [1.3, 1.3], cap0=True), ARM_GUARD, sh=None, hi=None,
         line_col=ARM_INK, lw=0.9)
    mass(draw, [Limb([(hx - ux * 3.8, hy - uy * 3.8), (gx, gy)], [1.0, 1.0]), Ell(hx - ux * 4.8, hy - uy * 4.8, 1.6, 1.6)], ARM_GRIP, sh=None, hi=None,
         line_col=ARM_INK, lw=0.8)


def _ar_gauntlet(draw, x, y, far=False, k=1.0):
    """A gauntlet: a big steel fist."""
    _ar_plate(draw, [Poly(oval(x, y, 3.0 * k, 2.8 * k))], far=far, sh=(0.8, 0.8), lw=1.0)
    stroke(draw, [(x - 1.8 * k, y - 0.6 * k), (x + 1.8 * k, y - 0.6 * k)], 0.6, ARM_DK)


def _ar_helm(draw, hx, hy, d, back, look=0.0, flare=1.0, plume=1.0, sway=0.0):
    """The great helm about (hx, hy): a bucket with a rounded top, a band of rivets, a ridge down its face, its slit
    cut in a V that scowls with two hot points of violet in it (in profile one, at its front), its breaths, a dent;
    from behind the plain back of it. On its crown the plume of ghost-fire (`plume` its height, `sway` its lean).
    `look` turns the face to one side (head-on: the slit slides over)."""
    # the plume first: it curls up from behind the crown
    _ar_wisp(draw, hx - (d or 1) * 1.0 + sway * 0.2, hy - 6.6, 7.6 * plume, sway=-(d or 1) * 1.4 + sway, flip=d or 1)
    _ar_wisp(draw, hx + (d or 1) * 2.8, hy - 7.0, 4.4 * plume, sway=-(d or 1) * 0.8 + sway * 0.6, flip=-(d or 1))
    if d:
        at = frame_at(hx, hy, 0.0, d, 1.0)
        shell = spline([(-6.4, -4.6), (-4.4, -7.8), (1.0, -8.4), (5.8, -7.0), (7.6, -3.4), (7.8, 2.0), (6.8, 6.6), (-0.4, 7.6), (-6.4, 6.4),
                        (-7.8, 1.0)], n=3)
        _ar_plate(draw, Poly(at(shell)), sh=(1.8, 1.6), lw=1.3, patches=[(Poly(at(oval(-6.4, 1.0, 3.0, 7.4))), ARM_DK, shade(ARM_DK, 0.6))],
                  gloss=at([(-1.6, -5.2)])[0] + (2.4, 1.2))
        for u in (-4.6, -1.6, 1.4, 4.4):
            (rx, ry), = at([(u, -4.0 - (0.4 if abs(u) < 2 else 0.0))])
            Ell(rx, ry, 0.55, 0.55).draw(draw, fill=ARM_LT)
        slit = at([(1.8, -3.8), (7.9, -2.0), (7.9, 0.4), (2.0, -1.4)])
        glow(draw, *at([(5.8, -1.4)])[0], 3.6 * flare, ARM_GLOW, 0.75)
        Poly(slit).draw(draw, fill=ARM_INK)
        Poly(at([(2.6, -3.0), (7.6, -1.5), (7.6, -0.3), (2.8, -1.8)])).draw(draw, fill=ARM_GLOW)
        Ell(*at([(5.8, -1.4)])[0], 1.25 * flare, 0.75 * flare).draw(draw, fill=ARM_GLOW_HOT)
        for (u, v) in ((5.4, 3.2), (6.8, 3.0), (5.6, 4.6), (7.0, 4.4)):
            Ell(*at([(u, v)])[0], 0.45, 0.45).draw(draw, fill=ARM_INK)
        return
    shell = spline([(0.0, -8.4), (5.6, -7.6), (7.7, -4.4), (7.9, 2.0), (7.0, 6.8), (0.0, 7.8), (-7.0, 6.8), (-7.9, 2.0), (-7.7, -4.4),
                    (-5.6, -7.6)], n=3)
    side = [(Poly([(hx + 3.4, hy - 9.0), (hx + 9.0, hy - 9.0), (hx + 9.0, hy + 9.0), (hx + 3.0, hy + 9.0)]), ARM_DK, shade(ARM_DK, 0.6))]
    _ar_plate(draw, Poly([(hx + u, hy + v) for (u, v) in shell]), sh=(1.8, 1.6), lw=1.3, patches=side if not back else
              [(Poly([(hx + 2.6, hy - 9.0), (hx + 9.0, hy - 9.0), (hx + 9.0, hy + 9.0), (hx + 2.2, hy + 9.0)]), ARM_DK, shade(ARM_DK, 0.6))],
              gloss=(hx - 3.2, hy - 5.2, 2.6, 1.3))
    for u in (-5.2, -2.6, 0.0, 2.6, 5.2):
        Ell(hx + u, hy - 4.2 - (0.3 if u == 0 else 0.0), 0.55, 0.55).draw(draw, fill=ARM_LT if u < 2 else lit(ARM_DK, 0.5))
    if back:
        stroke(draw, [(hx - 6.4, hy + 2.6), (hx + 6.4, hy + 2.6)], 0.8, ARM_DK)
        return
    lx = hx + look * 2.2
    # the ridge down its face, the dent
    stroke(draw, [(lx, hy - 7.6), (lx, hy - 2.6)], 1.6, ARM_INK)
    stroke(draw, [(lx - 0.3, hy - 7.4), (lx - 0.3, hy - 2.8)], 0.7, ARM_LT)
    stroke(draw, arc_pts(hx - 4.6, hy - 1.0, 1.4, 1.8, 100, 260, 6), 0.7, ARM_INK)
    # the slit: two slots slanting down toward the ridge between them (a scowl: a V band across is a grin), the light
    # in them and a hot point in each
    for s in (-1, 1):
        glow(draw, lx + s * 3.6, hy - 1.2, 3.2 * flare, ARM_GLOW, 0.7)
    for s in (-1, 1):
        Poly([(lx + s * 6.6, hy - 3.6), (lx + s * 1.1, hy - 1.4), (lx + s * 1.1, hy + 0.9), (lx + s * 6.6, hy - 1.2)]).draw(draw, fill=ARM_INK)
        Poly([(lx + s * 6.0, hy - 2.9), (lx + s * 1.6, hy - 1.0), (lx + s * 1.6, hy + 0.2), (lx + s * 6.0, hy - 1.7)]).draw(draw, fill=ARM_GLOW)
        Ell(lx + s * 3.6, hy - 1.3, 1.25 * flare, 0.8 * flare).draw(draw, fill=ARM_GLOW_HOT)
    for (u, v) in ((2.6, 3.8), (4.0, 3.6), (2.8, 5.2), (4.2, 5.0)):
        Ell(lx + u, hy + v, 0.45, 0.45).draw(draw, fill=ARM_INK)


def _ar_pauldron(draw, x, y, s, crack=False, far=False, k=1.0):
    """A great round pauldron at (x, y) on side `s`: two lames under its cap, (`crack`) split with the light in it."""
    _ar_plate(draw, [Poly(oval(x, y, 6.6 * k, 5.6 * k))], far=far, sh=(1.6, 1.4), lw=1.2,
              patches=[(Poly(oval(x + 2.6 * k, y + 1.4 * k, 5.0 * k, 5.0 * k)), ARM_DK, shade(ARM_DK, 0.6))] if not far else (),
              gloss=None if far else (x - 2.2 * k, y - 2.6 * k, 2.2 * k, 1.1 * k))
    for r in (3.4, 5.0):
        stroke(draw, arc_pts(x, y - 1.6 * k, (r + 0.4) * k, r * 0.82 * k, 30, 150, 8), 0.8, ARM_INK)
    if crack:
        pts = [(x - s * 1.0 * k, y - 5.0 * k), (x + s * 0.6 * k, y - 2.6 * k), (x - s * 0.8 * k, y - 0.4 * k), (x + s * 1.2 * k, y + 2.6 * k)]
        stroke(draw, pts, 2.2, ARM_INK)
        stroke(draw, pts, 1.3, ARM_GLOW)
        stroke(draw, pts, 0.5, ARM_GLOW_HOT)


def _ar_leg_front(draw, hip, foot, s, lift=0.0, far=False):
    """A leg head-on from `hip` to the sabaton at `foot`: thigh, the light at the knee under its cop, greave."""
    (hx, hy), (fx, fy) = hip, foot
    kx, ky = (hx + fx) / 2.0 + s * 0.8, (hy + fy) / 2.0 + 0.6
    _ar_plate(draw, Limb([(hx, hy), (kx, ky)], [3.8, 3.4]), far=far, sh=(1.2, 0.8))
    _ar_gap(draw, kx, ky - 1.8, 1.9, 1.0)
    _ar_plate(draw, Limb([(kx, ky), (fx, fy - 1.6)], [3.4, 3.1]), far=far, sh=(1.2, 0.6))
    _ar_plate(draw, [Poly(oval(kx, ky, 2.8, 2.4))], far=far, sh=(0.6, 0.6), lw=1.0)
    _ar_plate(draw, [Poly(spline([(fx - 3.6, fy - 2.4), (fx + 3.6, fy - 2.4), (fx + 3.8, fy + 0.4), (fx - 3.8, fy + 0.4)], n=2))], far=far,
              sh=(0.0, 0.8), lw=1.0)


def _armour_front(draw, g, cx, base, back):
    step = g.step
    m = -1.0 if back else 1.0
    rs = -m                 # its right side: the camera's left head-on, the camera's right from behind
    crouch = g.k(0.0, 0.0, 0.0, ready=1.4, strike=2.4, walk=(-1.0 if g.passing else 0.6))
    rock = g.k(0.0, walk=step * 2.6)
    shift = g.k(0.0, walk=step * 1.0)
    wy = base - 20.6 + crouch
    at = frame_at(cx + shift, wy, rock, 1.0, 1.0)

    def P(u, v):
        return at([(u, v)])[0]

    # the sword's place and the hands', by pose: both gauntlets on it heaved up over the right shoulder, or brought
    # down before it; else in the right hand, dragged
    if g.ready:
        hands = (P(rs * 8.6, -15.4), P(rs * 5.6, -13.6))
        hilt, tip = P(rs * 7.6, -14.4), P(rs * 13.0, -31.0)
    elif g.strike:
        hands = (P(rs * 1.6, 1.6), P(-rs * 1.4, 1.2))
        hilt, tip = P(0.0, 1.0), (cx + rs * 1.6, base + 0.4)
    else:
        sw = g.k(0.0, 0.3, 0.6, walk=step * rs * 1.2)
        hands = (P(rs * 14.6, 4.8 + sw), P(-rs * 14.4, 5.0 - sw))
        hilt, tip = P(rs * 14.6, 4.6 + sw), (cx + rs * 21.4 + step * 0.6, base - 0.8)
    # the sword behind it, as it drags (head-on) or raised beyond its shoulder
    if not back and not g.strike:
        _ar_sword(draw, hilt, tip)
    if back and g.ready:
        _ar_sword(draw, hilt, tip)
    for s in (-1, 1):
        lift = 2.0 if (g.walking and step * s > 0) else 0.0
        spread = g.k(0.0, ready=0.8, strike=1.4)
        _ar_leg_front(draw, P(s * 4.4, 4.6), (cx + s * (5.8 + spread), base - 1.0 - lift), s, lift)
    # the waist's light, the tassets
    (wx, wy_), = at([(0.0, -0.6)])
    _ar_gap(draw, wx, wy_, 7.0, 1.8)
    tass = Poly(at(spline([(-8.2, -0.4), (8.2, -0.4), (9.0, 6.4), (4.8, 8.0), (1.4, 6.6), (-1.4, 6.6), (-4.8, 8.0), (-9.0, 6.4)], n=2)))
    _ar_plate(draw, tass, sh=(1.2, 1.2), patches=[(Poly(at([(m * 2.8, -2.0), (m * 10.0, -2.0), (m * 10.0, 9.0), (m * 2.8, 9.0)])), ARM_DK,
                                                     shade(ARM_DK, 0.6))])
    stroke(draw, at([(-8.4, 3.2), (8.4, 3.2)]), 0.7, ARM_INK)
    # the neck's light and its wisps, under where the helm sits
    (nx, ny), = at([(0.0, -13.6)])
    lifted = g.k(0.0, 0.5, 3.0, ready=-0.4, strike=0.6, walk=(1.2 if g.passing else 0.0))
    _ar_gap(draw, nx, ny, 4.6, 1.8 + lifted * 0.3)
    if lifted > 1.6:
        for (u, h, f) in ((-2.0, 4.6, 1), (1.6, 6.0, -1), (0.0, 3.6, 1)):
            _ar_wisp(draw, nx + u, ny + 0.6, h, sway=u * 0.3, flip=f)
    # the breastplate: a barrel, its shadow side painted in, a ridge, a patch of tarnish
    chest = Poly(at(spline([(-9.6, -12.8), (9.6, -12.8), (10.4, -6.6), (8.0, -0.4), (-8.0, -0.4), (-10.4, -6.6)], n=3)))
    tarnish = (Poly(at(oval(-m * 4.2, -7.6, 2.8, 2.2, 20.0))), ARM_TARNISH)
    shadow = (Poly(at(spline([(m * 3.6, -14.0), (m * 12.0, -14.0), (m * 12.0, 1.0), (m * 3.0, 1.0), (m * 4.6, -6.0)], n=2))), ARM_DK, shade(ARM_DK, 0.6))
    _ar_plate(draw, chest, sh=(1.8, 1.6), lw=1.3, patches=[tarnish, shadow] if not back else [shadow],
              gloss=None if back else (P(-3.6 * m, -9.6)[0], P(0, -9.6)[1], 2.6, 1.4))
    if not back:
        stroke(draw, at([(0.0, -12.4), (0.0, -1.0)]), 1.5, ARM_INK)
        stroke(draw, at([(-0.4, -12.0), (-0.4, -1.4)]), 0.6, ARM_LT)
    else:
        stroke(draw, at([(-6.4, -6.0), (6.4, -6.0)]), 0.7, ARM_INK)
    # the arms: upper arm, the light at the elbow, forearm, gauntlet; the pauldrons over them
    for s in (-1, 1):
        sh_ = P(s * 11.6, -10.0)
        hx_, hy_ = hands[0] if s == rs else hands[1]
        el = ((sh_[0] + hx_) / 2.0 + s * 2.2, (sh_[1] + hy_) / 2.0)
        _ar_plate(draw, Limb([sh_, el], [3.0, 2.8]), sh=(1.0, 0.8))
        _ar_gap(draw, el[0], el[1], 1.6, 1.4)
        _ar_plate(draw, Limb([el, (hx_, hy_)], [2.8, 3.0]), sh=(1.0, 0.8))
        _ar_gauntlet(draw, hx_, hy_)
    for s in (-1, 1):
        px, py = P(s * 11.2, -12.4)
        _ar_pauldron(draw, px, py, s, crack=(s == -rs), far=False)
    if not back and not g.ready and not g.strike:
        _ar_gauntlet(draw, *hands[0])
    if g.strike:
        slash(draw, cx + rs * 2.0, wy - 8.0, 15.0, (-120.0 if rs < 0 else -60.0), (-250.0 if rs < 0 else 70.0), color=(226, 200, 255), width=3.0,
              squash=0.7, rim=ARM_GLOW_DK)
        _ar_sword(draw, hilt, tip)
        for (x, y) in hands:
            _ar_gauntlet(draw, x, y)
        dust(draw, tip[0], base - 0.6, k=0.7, col=(214, 200, 176), rim=(120, 104, 90))
        burst(draw, tip[0], base - 2.0, 3.4, ARM_GLOW, rim=ARM_GLOW_DK)
    if back and not g.ready and not g.strike:
        _ar_sword(draw, hilt, (tip[0], base + 0.6))
        _ar_gauntlet(draw, *hands[0])
    if g.walking and g.passing:
        burst(draw, tip[0], base - 1.0, 2.2, (255, 226, 160), points=4, rim=(150, 90, 40))
    # the helm: rattling on its empty neck, turning to look, lifted clean off it
    look = g.k(0.0, -1.0, 0.0, walk=0.0) * m
    hy = ny - 8.0 - lifted + g.k(0.0, ready=0.6, strike=1.0)
    hx = nx + g.k(0.0, 0.0, 0.0, walk=step * 0.6)
    flare = g.k(1.0, 1.0, 1.3, ready=1.35, strike=1.25)
    plume = g.k(1.0, 1.0, 0.95, ready=1.1, strike=0.85, walk=(0.95 if g.passing else 1.0))
    _ar_helm(draw, hx, hy, 0, back, look, flare, plume, sway=g.k(0.0, 0.6, 1.4, ready=-1.0, strike=2.0, walk=-step * 1.2))


def _ar_leg_side(draw, at, hip, knee, foot, d, far=False):
    """A leg in profile: thigh, knee cop with the light behind it, greave, the sabaton flat on the ground."""
    _ar_plate(draw, Limb([hip, knee], [3.9, 3.3]), far=far, sh=(1.2, 0.6))
    _ar_gap(draw, knee[0] - d * 1.8, knee[1], 1.2, 1.6)
    _ar_plate(draw, Limb([knee, (foot[0], foot[1] - 2.0)], [3.2, 2.9]), far=far, sh=(1.2, 0.4))
    _ar_plate(draw, [Poly(oval(knee[0] + d * 1.2, knee[1], 2.6, 2.4))], far=far, sh=(0.6, 0.6), lw=1.0)
    fx, fy = foot
    _ar_plate(draw, [Poly(spline([(fx - d * 3.2, fy - 2.8), (fx + d * 2.0, fy - 2.6), (fx + d * 5.4, fy - 0.4), (fx + d * 5.0, fy + 0.4),
                                  (fx - d * 3.4, fy + 0.4)], n=2))], far=far, sh=(0.0, 0.8), lw=1.0)


def _armour_side(draw, g, cx, base, d):
    step = g.step
    crouch = g.k(0.0, 0.0, 0.0, ready=1.0, strike=2.4, walk=(-1.0 if g.passing else 0.6))
    lean = g.k(3.0, 3.0, 2.0, ready=-6.0, strike=12.0, walk=4.0 + step * 2.0)
    bx = cx - d * g.k(1.6, strike=3.4)
    wy = base - 20.6 + crouch
    at = frame_at(bx, wy, d * lean, d, 1.0)

    def P(u, v):
        return at([(u, v)])[0]

    # the sword's place, by pose: dragged behind from the near hand at its hip; heaved up behind its head; brought
    # down before it onto the ground
    if g.ready:
        hilt, tip = P(-3.6, -15.0), P(-17.0, -30.0)
        hands = (P(-3.4, -14.0), P(-1.2, -15.6))
    elif g.strike:
        hilt, tip = P(9.6, 1.6), (bx + d * 23.0, base - 0.6)
        hands = (P(9.0, 1.4), P(7.4, 0.4))
    else:
        sw = g.k(0.0, 0.2, 0.5, walk=-step * 0.8)
        hilt, tip = P(4.6, 4.4 + sw), (bx - d * (22.0 + step * 1.0), base - 0.6)
        hands = (P(4.4, 4.6 + sw), P(-2.6, 3.8 - sw))
    if g.ready:
        _ar_sword(draw, hilt, tip, far=False)
    elif not g.strike:
        _ar_sword(draw, hilt, tip)
        if g.walking and g.passing:
            burst(draw, tip[0], base - 1.0, 2.2, (255, 226, 160), points=4, rim=(150, 90, 40))

    def leg(near):
        sw = (step if near else -step) * 3.6 if g.walking else g.k(0.0, ready=(1.6 if near else -2.4), strike=(3.0 if near else -3.4))
        lift = 1.8 if (g.walking and sw > 0) else 0.0
        off = 0.0 if near else 2.0
        hip = P(-0.6 + off, 4.4)
        foot = (bx + d * (-0.6 + off * 0.6 + sw), base - lift)
        knee = ((hip[0] + foot[0]) / 2.0 + d * 1.2, (hip[1] + foot[1]) / 2.0 + 0.4)
        _ar_leg_side(draw, at, hip, knee, foot, d, far=not near)

    leg(False)
    # the far arm, behind the body
    fh = hands[1]
    fsh = P(-1.6, -10.6)
    fel = ((fsh[0] + fh[0]) / 2.0 - d * 1.6, (fsh[1] + fh[1]) / 2.0)
    _ar_plate(draw, Limb([fsh, fel], [2.8, 2.6]), far=True, sh=None)
    _ar_gap(draw, fel[0], fel[1], 1.3, 1.3)
    _ar_plate(draw, Limb([fel, fh], [2.6, 2.6]), far=True, sh=None)
    _ar_gauntlet(draw, fh[0], fh[1], far=True)
    leg(True)
    (wx, wy_), = at([(0.4, -0.6)])
    _ar_gap(draw, wx, wy_, 5.6, 1.8)
    tass = Poly(at(spline([(-6.0, -0.6), (6.2, -0.6), (7.4, 6.6), (3.6, 8.0), (0.0, 6.8), (-3.6, 8.0), (-6.8, 6.4)], n=2)))
    _ar_plate(draw, tass, sh=(1.2, 1.2), patches=[(Poly(at([(-1.0, -2.0), (-9.0, -2.0), (-9.0, 9.0), (-1.0, 9.0)])), ARM_DK, shade(ARM_DK, 0.6))])
    (nx, ny), = at([(1.0, -13.8)])
    lifted = g.k(0.0, 0.5, 3.0, ready=-0.4, strike=0.6, walk=(1.2 if g.passing else 0.0))
    _ar_gap(draw, nx, ny, 3.6, 1.8 + lifted * 0.3)
    if lifted > 1.6:
        for (u, h, f) in ((-1.6, 4.4, 1), (1.4, 5.8, -1)):
            _ar_wisp(draw, nx + u, ny + 0.6, h, sway=u * 0.3, flip=f)
    chest = Poly(at(spline([(-7.0, -13.2), (4.0, -13.6), (9.2, -9.4), (9.0, -3.6), (6.0, -0.4), (-6.4, -0.4), (-7.8, -6.6)], n=3)))
    shadow = (Poly(at([(-1.2, -15.0), (-10.0, -15.0), (-10.0, 1.0), (-1.6, 1.0)])), ARM_DK, shade(ARM_DK, 0.6))
    tarnish = (Poly(at(oval(3.4, -6.6, 2.4, 2.0, 20.0))), ARM_TARNISH)
    _ar_plate(draw, chest, sh=(1.8, 1.6), lw=1.3, patches=[shadow, tarnish], gloss=P(3.2, -10.0) + (2.2, 1.2))
    stroke(draw, at([(6.6, -12.0), (9.0, -6.8), (6.6, -1.6)]), 0.9, ARM_LT)
    # the helm, rattling, lifted; then the near arm and its pauldron
    hy = ny - 8.0 - lifted + g.k(0.0, ready=0.6, strike=0.8)
    hx = nx + d * g.k(0.6, 0.6, 0.0, ready=-0.6, strike=1.2)
    flare = g.k(1.0, 1.0, 1.3, ready=1.35, strike=1.25)
    plume = g.k(1.0, 1.0, 0.95, ready=1.1, strike=0.85, walk=(0.95 if g.passing else 1.0))
    _ar_helm(draw, hx, hy, d, False, 0.0, flare, plume, sway=g.k(0.0, 0.6, 1.2, ready=1.6, strike=-2.0, walk=-1.0 - step * 0.6) * -d)
    nh = hands[0]
    nsh = P(1.4, -10.0)
    nel = ((nsh[0] + nh[0]) / 2.0 - d * (1.4 if not g.acting else -0.6), (nsh[1] + nh[1]) / 2.0 + 0.6)
    _ar_plate(draw, Limb([nsh, nel], [3.0, 2.8]), sh=(1.0, 0.8))
    _ar_gap(draw, nel[0], nel[1], 1.4, 1.4)
    _ar_plate(draw, Limb([nel, nh], [2.8, 3.0]), sh=(1.0, 0.8))
    px, py = P(0.6, -11.8)
    _ar_pauldron(draw, px, py, d, crack=(d < 0), k=1.0)
    if g.strike:
        slash(draw, bx + d * 6.0, wy - 6.0, 16.0, (-100.0 if d > 0 else -80.0), (40.0 if d > 0 else -220.0), color=(226, 200, 255), width=3.0,
              rim=ARM_GLOW_DK)
        _ar_sword(draw, hilt, tip)
        dust(draw, tip[0] - d * 2.0, base - 0.6, k=0.7, col=(214, 200, 176), rim=(120, 104, 90))
        burst(draw, tip[0] - d * 1.0, base - 2.0, 3.0, ARM_GLOW, rim=ARM_GLOW_DK)
    _ar_gauntlet(draw, nh[0], nh[1])


def draw_mob_hauntedarmour(draw, ox, oy, direction, frame):
    d, back, base, cx, _ = _setup(ox, oy, direction, frame, bob=STILL)
    g = Gait(frame)
    if d:
        _armour_side(draw, g, cx, base, d)
    else:
        _armour_front(draw, g, cx, base, back)


# ===================================================================
# MANDRAKE -- the briars' mob: a mandrake root that pulled itself up: a forked pale root on two stubby
# legs, a tuft of leaves on its crown, root hairs all over it, a wide screaming mouth. It spits.
# ===================================================================

# Quick, four to a camp, and it keeps a few cells off and spits. Small, and pale tan: the briars are
# wet black mud and dark thorns, and pale is what holds there. Its mouth is the face, wide and dark,
# its eyes only two pits over it; the leaves on its crown sway with each step. Not the Sporeling (a
# toadstool, a cap over a stem) nor the Treant (a tree that walks). A chibi of a mandrake (2026-12-10,
# `mob_kit`): it is all head, a fat root a size up, two dark pits under brows drawn down to the middle,
# pink cheeks and the mouth wide on a pink tongue and two little teeth; broad wavy leaves and **the
# mandrake's own purple flower in its crown** (the spores' violet), root arms ending in forks, a taproot
# curled behind it. It waddles rocking on its root legs; idle: it squints and droops, then stretches
# with its leaves up and its flower open, yawning; ready: squashed, cheeks puffed, mouth clamped shut,
# leaves pulled back; strike: it screams, stretched tall, leaves and arms flung out, a puff of violet
# spores at its mouth (the game draws the spores' flight).
ROOT = (232, 206, 162)
ROOT_DK = (188, 150, 110)
ROOT_LT = (252, 238, 204)
ROOT_INK = (92, 58, 40)
ROOT_HAIR = (146, 112, 82)
ROOT_PIT = (50, 28, 40)
ROOT_MOUTH = (90, 24, 46)
ROOT_TONGUE = (232, 104, 122)
ROOT_CHEEK = (240, 136, 130)
LEAF = (92, 156, 62)
LEAF_DK = (60, 108, 46)
LEAF_LT = (150, 204, 86)
LEAF_INK = (30, 58, 28)
BLOOM = (152, 88, 200)
BLOOM_LT = (210, 156, 240)
BLOOM_DK = (98, 52, 146)
BLOOM_EYE = (255, 222, 96)
SPORE = (158, 107, 219)
SPORE_LT = (214, 186, 246)

# the bulb in its own frame (the middle of it at nought, u to its front or its right, v down): a fat root,
# its shoulders high and round, tapering into the fork of its legs
_MD_BULB = [(0.0, -8.2), (5.6, -7.2), (8.7, -2.8), (8.9, 1.8), (7.0, 5.6), (3.8, 7.7), (1.3, 7.3), (0.0, 6.6), (-1.3, 7.3),
            (-3.8, 7.7), (-7.0, 5.6), (-8.9, 1.8), (-8.7, -2.8), (-5.6, -7.2)]


def _md_leaf(root, ang, ln, w):
    """A broad leaf with a wavy edge, from `root` along `ang` (degrees, y down), `w` either side at its widest."""
    a = math.radians(ang)
    ux, uy = math.cos(a), math.sin(a)
    nx, ny = -uy, ux
    rx, ry = root
    pts = [(rx, ry)]
    for (t, s) in ((0.25, 0.72), (0.5, 1.0), (0.72, 0.82), (1.0, 0.0), (0.72, -0.82), (0.5, -1.0), (0.25, -0.72)):
        pts.append((rx + ux * ln * t + nx * w * s, ry + uy * ln * t + ny * w * s))
    return spline(pts, n=3)


def _md_crown(draw, x, y, k, spread=1.0, lift=1.0, sway=0.0, bloom=1.0, back=False):
    """The crown at (x, y): six broad leaves fanned up from it (`spread` fans them, `lift` stands them up, `sway`
    leans them all), and the purple flower on its stalk among them (`bloom` opens it)."""
    angs = (-72.0, -44.0, -16.0, 14.0, 42.0, 70.0)
    lens = (9.2, 11.6, 12.6, 12.4, 11.2, 8.8)
    outer, inner = [], []
    for i, (a0, ln) in enumerate(zip(angs, lens)):
        a = -90.0 + a0 * spread + sway
        a = -90.0 + (a + 90.0) * (2.0 - lift) if lift < 1.0 else a
        shape = Poly([(x + (u - x) * k, y + (v - y) * k) for (u, v) in _md_leaf((x, y), a, ln * (0.85 + 0.15 * lift), 3.9 - abs(a0) * 0.012)])
        (outer if abs(a0) > 30 else inner).append((shape, a, ln))
    for (shape, a, ln) in outer:
        mass(draw, shape, LEAF_DK, sh=(0.8, 0.8), tone=shade(LEAF_DK, 0.9), hi=(0.6, 0.6), hi_tone=LEAF, line_col=LEAF_INK, lw=1.0)
    # the flower on its stalk, over the leaves behind it
    sx, sy = x + sway * 0.06 * k, y - 11.0 * k * (0.9 + 0.1 * lift)
    stroke(draw, [(x, y), (x + sway * 0.03 * k, y - 5.0 * k), (sx, sy)], 1.9 * k, LEAF_INK)
    stroke(draw, [(x, y), (x + sway * 0.03 * k, y - 5.0 * k), (sx, sy)], 1.0 * k, LEAF)
    for (shape, a, ln) in inner:
        mass(draw, shape, LEAF, sh=(0.9, 0.9), tone=LEAF_DK, hi=(0.7, 0.7), hi_tone=LEAF_LT, line_col=LEAF_INK, lw=1.0)
    for (shape, a, ln) in outer + inner:
        r = math.radians(a)
        stroke(draw, [(x + math.cos(r) * 2.0 * k, y + math.sin(r) * 2.0 * k), (x + math.cos(r) * ln * 0.7 * k, y + math.sin(r) * ln * 0.7 * k)],
               0.5 * k, LEAF_DK)
    ro, ri = 3.7 * k * bloom, 1.8 * k * bloom
    pts = []
    for i in range(10):
        a = math.radians(-90.0 + i * 36.0)
        r = ro if i % 2 == 0 else ri
        pts.append((sx + math.cos(a) * r, sy - 0.6 * k + math.sin(a) * r * 0.9))
    mass(draw, Poly(spline(pts, n=2)), BLOOM, sh=(0.7, 0.7), tone=BLOOM_DK, hi=(0.6, 0.6), hi_tone=BLOOM_LT, line_col=shade(BLOOM_DK, 1.4), lw=0.9)
    Ell(sx, sy - 0.6 * k, 1.2 * k * bloom, 1.05 * k * bloom).draw(draw, fill=BLOOM_EYE)


def _md_arm(draw, at, sh, el, hand, far=False):
    """A root arm from the shoulder `sh` through `el` to `hand` (points of `at`'s frame), ending in a fork."""
    (sx, sy), (ex, ey), (hx, hy) = at([sh, el, hand])
    col = ROOT_DK if far else ROOT
    dx, dy = hx - ex, hy - ey
    ln = math.hypot(dx, dy) or 1.0
    ux, uy = dx / ln, dy / ln
    fingers = [Limb([(hx, hy), (hx + (ux * 0.9 - uy * 0.8) * 2.4, hy + (uy * 0.9 + ux * 0.8) * 2.4)], [0.8, 0.4]),
               Limb([(hx, hy), (hx + (ux * 0.9 + uy * 0.8) * 2.4, hy + (uy * 0.9 - ux * 0.8) * 2.4)], [0.8, 0.4])]
    mass(draw, [Limb([(sx, sy), (ex, ey), (hx, hy)], [1.7, 1.25, 0.9])] + fingers, col, sh=None, hi=None if far else (0.5, 0.5), hi_tone=ROOT_LT,
         line_col=ROOT_INK, lw=0.8)


def _md_leg(draw, hip, foot, d=0, far=False, lift=0.0):
    """A stubby root leg from `hip` to the ground at `foot`, its end splayed in root toes."""
    (hx, hy), (fx, fy) = hip, foot
    col = ROOT_DK if far else ROOT
    toes = [Limb([(fx, fy), (fx + (d or 1) * 2.6, fy + 1.0)], [0.9, 0.35]), Limb([(fx, fy), (fx - (d or 1) * 1.6, fy + 1.0)], [0.8, 0.3])]
    if not d:
        toes.append(Limb([(fx, fy), (fx, fy + 1.4)], [0.8, 0.3]))
    mass(draw, [Limb([(hx, hy), (fx, fy)], [2.6, 1.6])] + toes, col, sh=(0.6, 0.0), tone=ROOT_DK if not far else shade(ROOT_DK, 0.6), hi=None,
         line_col=ROOT_INK, lw=0.9)


def _md_hairs(draw, at, side=0):
    """Root hairs: thin wisps off the bulb's sides (on one side only in profile)."""
    for (u, v, du, dv) in ((-8.8, -1.0, -2.4, -0.6), (-8.4, 3.0, -2.2, 0.8), (-6.6, 5.8, -1.8, 1.6), (8.8, -0.4, 2.4, -0.4), (8.2, 3.6, 2.2, 1.0)):
        if side and ((u > 0) != (side > 0)):
            continue
        stroke(draw, at([(u, v), (u + du * 0.6, v + dv * 0.4 - 0.3), (u + du, v + dv)]), 0.55, ROOT_HAIR)


def _md_tail(draw, at, far=True):
    """The taproot, curled up behind it."""
    pts = at([(-1.4, 6.8), (-4.6, 9.4), (-8.2, 9.2), (-9.8, 6.8), (-9.2, 4.8)])
    mass(draw, Limb(pts, [1.5, 1.2, 0.9, 0.6, 0.3]), ROOT_DK if far else ROOT, sh=None, hi=None, line_col=ROOT_INK, lw=0.8)


def _md_eye(draw, x, y, s, k=1.0, shut=0.0, glare=1.0):
    """A dark pit of an eye (no white, no lashes), a glint in it, and a brow over it drawn down toward the middle
    (`s` the face's outer side); `shut` squints it to a line."""
    h = 1.35 * k * (1.0 - shut * 0.8)
    Ell(x, y, 1.2 * k, h).draw(draw, fill=ROOT_PIT)
    if shut < 0.5:
        Ell(x - 0.35 * k, y - h * 0.4, 0.42 * k, 0.42 * k).draw(draw, fill=(255, 250, 236))
    brow(draw, x + s * 2.2 * k, y - 2.6 * k * glare + shut * 0.6, x - s * 1.6 * k, y - 1.0 * k, 0.95 * k, 0.4 * k, ROOT_INK)


def _md_mouth_front(draw, x, y, k, gape, clamp=0.0):
    """The mouth head-on at (x, y): wide and screaming by `gape` (a pink tongue, two little teeth), or clamped shut
    in a wavy line by `clamp`."""
    if clamp > 0.5:
        stroke(draw, [(x - 3.6 * k, y + 0.4 * k), (x - 1.8 * k, y - 0.2 * k), (x, y + 0.5 * k), (x + 1.8 * k, y - 0.2 * k), (x + 3.6 * k, y + 0.4 * k)],
               1.1 * k, ROOT_INK)
        return
    w, h = (3.0 + gape * 1.4) * k, (1.6 + gape * 4.0) * k
    shape = Poly(spline([(x - w, y - 0.4 * k), (x - w * 0.4, y - 0.8 * k), (x + w * 0.4, y - 0.8 * k), (x + w, y - 0.4 * k), (x + w * 0.62, y + h * 0.7),
                         (x, y + h), (x - w * 0.62, y + h * 0.7)], n=3))
    mass(draw, shape, ROOT_MOUTH, sh=None, hi=None, line_col=ROOT_INK, lw=0.9,
         patches=[(Poly(oval(x, y + h * 0.82, w * 0.52, h * 0.34)), ROOT_TONGUE, ROOT_TONGUE)])
    for s in (-1, 1):
        fang(draw, x + s * w * 0.42, y - 0.6 * k, 0.0, 1.3 * k, 0.55 * k)


def _mandrake_body(draw, g, x, y, d, sx, sy, lean, gape, clamp, shut, glare, back=False):
    """The bulb about (x, y) in profile (`d`) or head-on (`d` 0), stretched `sx`, `sy`, leaned `lean`: its shading,
    wrinkles and hairs, its cheeks and its face."""
    side = d if d else 1
    at = frame_at(x, y, side * lean, side, 1.0)

    def S(pts):
        return at([(u * sx, v * sy) for (u, v) in pts])

    bulb = Poly(S(spline(_MD_BULB, n=3)))
    cheeks = [] if back else ([(Poly(S(oval(4.4, 2.4, 2.0, 1.3))), ROOT_CHEEK)] if d else
                              [(Poly(S(oval(s * 5.4, 2.2, 1.9, 1.3))), ROOT_CHEEK) for s in (-1, 1)])
    mass(draw, bulb, ROOT, sh=(2.0, 1.8), tone=ROOT_DK, hi=(1.2, 1.2), hi_tone=ROOT_LT, line_col=ROOT_INK, lw=1.3, patches=cheeks,
         gloss=None if back else (at([(-3.6 * sx, -4.6 * sy)])[0] + (2.2, 1.2)))
    for (v, rx, a0, a1) in ((5.0, 6.0, 30, 150), (-6.0, 4.2, 210, 330)) if not back else ((5.0, 6.0, 30, 150), (0.0, 7.4, 30, 150)):
        if d and v < 0:
            continue
        stroke(draw, S(arc_pts(-0.6 if d else 0.0, v, rx, 1.3, a0, a1, 8)), 0.6, ROOT_DK)
    _md_hairs(draw, lambda pts: S(pts), side=-d if d else 0)
    if back:
        return at, S
    if d:
        (ex, ey), = S([(3.8, -1.8)])
        _md_eye(draw, ex, ey, -1 if d > 0 else 1, 1.0, shut, glare)
        if clamp > 0.5:
            stroke(draw, S([(3.4, 3.0), (5.4, 2.6), (7.0, 3.2), (8.6, 2.6)]), 1.1, ROOT_INK)
        else:
            h = 1.0 + gape * 3.0
            shape = Poly(S(spline([(3.4, 1.8), (6.6, 0.9), (8.9, 0.5), (8.9, 2.0 + h * 0.7), (7.6, 2.2 + h), (4.6, 2.8 + h * 0.5)], n=3)))
            mass(draw, shape, ROOT_MOUTH, sh=None, hi=None, line_col=ROOT_INK, lw=0.9,
                 patches=[(Poly(S(oval(6.4, 2.4 + h * 0.85, 1.9, 0.9))), ROOT_TONGUE, ROOT_TONGUE)])
            (tx, ty), = S([(7.4, 0.9)])
            fang(draw, tx, ty, 0.0, 1.2, 0.5)
        return at, S
    for s in (-1, 1):
        (ex, ey), = S([(s * 3.2, -1.8)])
        _md_eye(draw, ex, ey, s, 1.0, shut, glare)
    (mx, my), = S([(0.0, 2.2)])
    _md_mouth_front(draw, mx, my, 1.0, gape, clamp)
    return at, S


def _md_puff(draw, x, y, ang, k=1.0):
    """The scream's puff of violet spores at the mouth, thrown along `ang`."""
    a = math.radians(ang)
    ux, uy = math.cos(a), math.sin(a)
    layer = draw.sub()
    for (t, r) in ((1.6, 2.4), (3.6, 2.0), (5.2, 1.4), (2.6, 1.2)):
        off = (-uy, ux) if t == 2.6 else (0.0, 0.0)
        Ell(x + ux * t * k + off[0] * 2.2, y + uy * t * k + off[1] * 2.2, (r + 0.7) * k, (r + 0.7) * k).draw(layer, fill=shade(SPORE, 1.6) + (210,))
    for (t, r) in ((1.6, 2.4), (3.6, 2.0), (5.2, 1.4), (2.6, 1.2)):
        off = (-uy, ux) if t == 2.6 else (0.0, 0.0)
        Ell(x + ux * t * k + off[0] * 2.2, y + uy * t * k + off[1] * 2.2, r * k, r * k).draw(layer, fill=SPORE + (230,))
        Ell(x + ux * t * k + off[0] * 2.2 - 0.5, y + uy * t * k + off[1] * 2.2 - 0.5, r * 0.45 * k, r * 0.45 * k).draw(layer, fill=SPORE_LT + (240,))
    draw.merge(layer)


def _md_shout(draw, x, y, ang, k=1.0):
    """Two short arcs of the scream either side of where it goes."""
    for s in (-1, 1):
        a0 = ang + s * 30.0
        pts = arc_pts(x, y, 7.0 * k, 7.0 * k, a0 - 12.0, a0 + 12.0, 5)
        stroke(draw, pts, 1.5, ROOT_INK)
        stroke(draw, pts, 0.7, ROOT_LT)


def draw_mob_mandrake(draw, ox, oy, direction, frame):
    d, back, base, cx, _ = _setup(ox, oy, direction, frame, bob=STILL)
    g = Gait(frame)
    step = g.step
    sy = g.k(1.0, 0.95, 1.06, ready=0.88, strike=1.1, walk=(1.04 if g.passing else 0.97))
    sx = g.k(1.0, 1.04, 0.97, ready=1.1, strike=0.94, walk=(0.98 if g.passing else 1.02))
    hop = 1.6 if g.passing else 0.0
    leg = 5.8
    by = base - hop - leg - 7.6 * sy
    lean = g.k(0.0, 0.0, -3.0, ready=6.0, strike=-6.0, walk=step * 7.0) if d else g.k(0.0, walk=step * 5.0)
    sway = g.k(0.0, walk=step * 0.8) if not d else 0.0
    bx = cx + sway - (d * 0.6 if d else 0.0)
    gape = g.k(0.5, 0.3, 0.9, ready=0.0, strike=1.25, walk=0.45)
    clamp = 1.0 if g.ready else 0.0
    shut = g.k(0.0, 0.7, 0.0, ready=0.4, strike=0.0)
    glare = g.k(1.0, 0.8, 0.9, ready=1.25, strike=1.1)
    side = d if d else 1
    at = frame_at(bx, by, side * lean, side, 1.0)
    # the legs: the root's fork, waddling
    for s in (-1, 1):
        lift = 1.6 if (g.walking and step * s > 0) else 0.0
        if d:
            near = s > 0
            fwd = (step if near else -step) * 2.8 + (0.6 if g.strike else 0.0)
            (hx, hy), = at([((0.8 if near else -1.4) * sx, 6.4 * sy)])
            foot = (bx + d * (fwd + (0.4 if near else -1.4)), base - 0.8 - lift - hop)
            if not near:
                _md_leg(draw, (hx, hy), foot, d, far=True, lift=lift)
        else:
            spread = g.k(0.0, ready=1.2, strike=0.6)
            (hx, hy), = at([(s * 3.2 * sx, 6.4 * sy)])
            foot = (cx + s * (4.2 + spread), base - 0.8 - lift - hop)
            _md_leg(draw, (hx, hy), foot, 0, far=back)
    if d:
        _md_tail(draw, at)
    # the arms: up and back to draw breath, flung out to scream
    arm = _pick(g, ((10.6, -0.6), (12.0, 2.2)), ((10.2, 0.6), (11.2, 3.4)), ((10.8, -3.6), (12.4, -6.2)), ((9.8, -4.2), (8.6, -7.4)),
                ((12.0, -3.4), (14.4, -5.2)))
    swing = step * 1.6 if g.walking else 0.0
    if d:
        (eu, ev), (hu, hv) = arm
        _md_arm(draw, at, (-6.6 * sx, 0.6 * sy), (-eu + 2.0, ev + swing), (-hu + 2.6, hv + swing * 1.4), far=True)
    elif back:
        for s in (-1, 1):
            (eu, ev), (hu, hv) = arm
            _md_arm(draw, at, (s * 7.4 * sx, 0.6 * sy), (s * eu, ev - s * swing), (s * hu, hv - s * swing * 1.4))
    spread = g.k(1.0, 1.15, 1.25, ready=0.7, strike=1.35, walk=1.0 + abs(step) * 0.08)
    lift = g.k(1.0, 0.8, 1.15, ready=0.75, strike=1.2, walk=1.0)
    lsway = g.k(0.0, 0.0, 0.0, ready=d * 14.0 if d else 0.0, strike=-d * 10.0 if d else 0.0, walk=-step * 10.0)
    bloom = g.k(1.0, 0.8, 1.35, ready=0.85, strike=1.2)
    (crx, cry), = at([(0.0, -7.4 * sy)])
    if back:
        _mandrake_body(draw, g, bx, by, 0, sx, sy, lean, gape, clamp, shut, glare, back=True)
        tail = at([(1.2, 6.8), (4.2, 9.4), (7.6, 9.4), (9.0, 7.0), (8.4, 5.0)])
        mass(draw, Limb(tail, [1.5, 1.2, 0.9, 0.6, 0.3]), ROOT, sh=None, hi=None, line_col=ROOT_INK, lw=0.8)
        _md_crown(draw, crx, cry, 1.0, spread, lift, lsway, bloom)
        if g.strike:
            _md_puff(draw, bx, by - 22.0, -90.0)
        return
    _md_crown(draw, crx, cry, 1.0, spread, lift, lsway - (d * 6.0 if d else 0.0), bloom)
    _mandrake_body(draw, g, bx, by, d, sx, sy, lean, gape, clamp, shut, glare)
    if d:
        (s0, s1) = (0.8, 6.4)
        (hx, hy), = at([(s0 * sx, s1 * sy)])
        fwd = step * 2.8 + (0.6 if g.strike else 0.0)
        lift_ = 1.6 if (g.walking and step > 0) else 0.0
        _md_leg(draw, (hx, hy), (bx + d * (fwd + 0.4), base - 0.8 - lift_ - hop), d)
        (eu, ev), (hu, hv) = arm
        _md_arm(draw, at, (2.2 * sx, 1.6 * sy), (eu - 2.4, ev - swing + 1.0), (hu - 2.2, hv - swing * 1.4 + 1.0))
    else:
        for s in (-1, 1):
            (eu, ev), (hu, hv) = arm
            _md_arm(draw, at, (s * 7.4 * sx, 0.6 * sy), (s * eu, ev + s * swing), (s * hu, hv + s * swing * 1.4))
    if g.strike:
        if d:
            (mx, my), = at([(9.6 * sx, 3.0 * sy)])
            _md_puff(draw, mx, my, 0.0 if d > 0 else 180.0)
            _md_shout(draw, mx - d * 1.0, my, 0.0 if d > 0 else 180.0)
        else:
            (mx, my), = at([(0.0, 9.6 * sy)])
            _md_puff(draw, mx - 1.2, my - 1.0, 90.0, 0.7)
            (mx, my), = at([(0.0, 3.4 * sy)])
            _md_shout(draw, mx, my, 90.0, 1.3)


MOB_HOLLOW_DRAW_FUNCTIONS = {
    "mob_werewolf": draw_mob_werewolf,
    "mob_lanternjack": draw_mob_lanternjack,
    "mob_crow": draw_mob_carrioncrow,
    "mob_armour": draw_mob_hauntedarmour,
    "mob_mandrake": draw_mob_mandrake,
}


def main():
    for name, draw_func in MOB_HOLLOW_DRAW_FUNCTIONS.items():
        generate_character(name, draw_func=draw_func)
    print(f"\nGenerated {len(MOB_HOLLOW_DRAW_FUNCTIONS)} mob sprites.")


if __name__ == "__main__":
    main()
