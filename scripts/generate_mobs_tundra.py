#!/usr/bin/env python3
"""The mobs of the Tundra's sub-areas (design/mmo.md, *Mobs*): one for each of its lands besides the
zone's first, which is in generate_mobs_north.py, _middle.py or _south.py.

A mob is a character nobody plays: a sheet as every character has, four facings by eight poses,
drawn with the same kit and held to the same rules (scripts/SPRITES.md, *The mobs*). The Tundra's
first is the Yeti (generate_mobs_north.py), slate blue because it stands on snow. These four live
on the same snow and ice and are its family: nothing of any of them is white against the ground,
each has one hot colour the Yeti has not, and none has the roster's big eye. Since 2026-12-10 each
is a chibi drawn on `mob_kit` and lays its poses out itself (SPRITES.md, *A mob's own poses*):

- the Penguin, of the ice fields, quick and light: a rockhopper a character's waist high, its head
  as big as its body, blue-black with a white belly inside its own dark edge (shaded a cool blue),
  a fat orange beak and feet, long yellow plumes swept back from a scowl over red eyes, a crown of
  black spikes. It waddles, rocking from foot to foot with its flippers out; standing it shakes its
  flippers and squawks; it rears back with its crest flared, and pecks, its head thrust out;
- the Crag Ram, of the crags, quick and light: a cloud of grey-brown fleece in round lobes on short
  dark legs, a dark face under a mop of a forelock, and a great ridged curl of ochre horn either
  side of it, as wide as its head. It chews and bleats standing, trots, rears on its hind legs with
  its head tucked, and comes down into a butt;
- the Snow Monkey, of the hot springs, quick and light, and it throws: a macaque puffed up in
  grey-tan fur, its head as big as the rest of it, a heart of bare red face in a pale ruff under a
  scowl, a cheeky grin, a dollop of snow on its crown, going on three limbs with a snowball held up
  in its right hand. It tosses the ball and catches it standing, cocks it back behind its head
  baring its teeth, and throws it overarm;
- the Snowman, of the snowfields, slow and heavy: three great balls of snow as wide and tall as
  its tile, the head the biggest, leaning forward, coal-rimmed hollows for eyes with a cold light
  burning in them, a wide jagged coal grin, a carrot, arms of bare branches ending in twig claws, a
  battered hat with a sprig of holly and a red scarf. Its snow is pale blue with a strong blue
  shadow and a dark blue line, since snow is what it stands on. It lurches from stump to stump,
  throws both branches up over its head and brings them down in a frosty swipe.

    python3 scripts/generate_mobs_tundra.py      # -> sprites/mob_*.png for these (run from the repo's root)
    python3 scripts/generate_mobs.py            # every mob
"""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from sprite_base import (
    Ell, Fixed, Limb, Poly, arc_pts, bez as _bez, burst, clipped, creature_setup as _setup, generate_character, glow, ink, lit, shade,
    slash, stroke,
)
from mob_kit import Gait, bead, brow, dust, frame_at, lock, mass, oval, snap, spline


# ===================================================================
# PENGUIN -- the ice fields' mob: a rockhopper, small and upright, blue-black over a white belly,
# an orange beak and feet, angry yellow brow plumes over small red eyes
# ===================================================================

# It lives on pale ice with snow on it, so the white of it is all inside: the belly is a bib the
# dark coat goes round, head-on and from behind, and in profile its front edge is the coat's own
# dark line, and the white is shaded a cool blue on its shadow side so it holds on the ice.
# Blue-black where the Yeti is slate blue; the yellow plumes and the orange beak and feet are what
# is seen first. A chibi of a penguin (2026-12-10, `mob_kit`): a head as big as its body, a crown of
# black spikes, the plumes long and swept back from a scowl over red eyes, a fat beak. It waddles,
# rocking from foot to foot with its flippers out; standing it shakes its flippers and then throws
# its head back to squawk; it rears back with its crest flared and its beak open, and pecks, its
# head thrust out and down, its flippers flung back.
PEN = (40, 48, 88)
PEN_DK = (24, 28, 60)
PEN_LT = (86, 108, 166)
PEN_BELLY = (248, 250, 255)
PEN_BELLY_SH = (170, 192, 232)
PEN_BEAK = (255, 140, 40)
PEN_BEAK_DK = (204, 84, 40)
PEN_FOOT = (255, 152, 80)
PEN_BROW = (255, 222, 56)
PEN_EYE = (236, 44, 46)
PEN_PUPIL = (40, 12, 28)
PEN_MOUTH = (150, 40, 60)
PEN_K = 1.2         # the head a size up: a penguin this small is read by its face and its plumes


def _pen_eye(draw, x, y, k=1.0):
    bead(draw, x, y, 1.5 * k, col=PEN_EYE, ring=(255, 236, 214), glint=None)
    Ell(x, y + 0.1 * k, 0.75 * k, 0.85 * k).draw(draw, fill=PEN_PUPIL)
    Ell(x - 0.5 * k, y - 0.6 * k, 0.45 * k, 0.45 * k).draw(draw, fill=(255, 255, 255))


def _pen_foot(draw, x, y, d=0, far=False, k=1.0):
    col = shade(PEN_FOOT, 0.8) if far else PEN_FOOT
    if d:
        foot = Poly([(x - d * 2.4 * k, y), (x - d * 2.0 * k, y - 1.8 * k), (x + d * 1.8 * k, y - 1.6 * k), (x + d * 4.2 * k, y - 0.2 * k),
                     (x + d * 4.0 * k, y + 0.4 * k)])
    else:
        foot = Poly(arc_pts(x, y + 0.2, 3.4 * k, 2.4 * k, 180, 360, 10))
    mass(draw, foot, col, sh=(0.0, 0.7), hi=None, lw=0.9)
    if not d:
        for t in (-1.2, 1.2):
            stroke(draw, [(x + t * k, y - 0.9 * k), (x + t * 1.1 * k, y + 0.1)], 0.5, PEN_BEAK_DK)


def _pen_flipper(draw, at, root, tip, w=2.8, far=False):
    """A flipper from its root at the shoulder to its tip, flat and tapering, lit along its leading edge; `at` lays the
    points out."""
    mid = ((root[0] + tip[0]) / 2.0, (root[1] + tip[1]) / 2.0)
    pts = at([root, (mid[0] + (tip[1] - root[1]) * 0.08, mid[1] - (tip[0] - root[0]) * 0.08), tip])
    mass(draw, [Limb(pts, [w, w * 1.05, 0.6], cap0=True)], PEN_DK if far else PEN, sh=(1.0, 1.0), hi=None if far else (0.7, 0.7), hi_tone=PEN_LT,
         tone=PEN_DK if not far else shade(PEN_DK, 0.6), lw=1.0)


def _pen_plumes(at, side, flare=1.0, k=1.0):
    """The brow plumes on one side: three long yellow locks from over the eye, swept back and out (`side` +1 toward
    the head's back in profile, outward head-on), fanned wider by `flare`."""
    out = []
    for (ru, rv, du, dv, w) in ((0.0, 0.0, -7.6, -3.4, 1.4), (0.2, 0.6, -8.4, -0.4, 1.3), (0.0, 1.2, -6.0, 2.8, 1.1)):
        out.append(Poly(at(lock(ru, rv, du * side * (0.9 + 0.1 * flare), (dv - 1.6 * (flare - 1.0)) * flare, w, 0.5))))
    return out


def _pen_crown(at, flare=1.0):
    """The crown's black spikes, standing up as it flares."""
    return [Poly(at(lock(u, -6.6 + abs(u) * 0.2, u * 0.3 - 0.6, -(2.4 + 0.8 * (2 - abs(u) * 0.4)) * flare, 1.4, 0.4))) for u in (-3.0, -1.0, 1.0)]


def _pen_head_side(draw, g, hx, hy, d, tilt, k, gape, flare):
    """The head in profile about (hx, hy), the beak toward `d`: round and dark, spikes on its crown, a red eye under the
    plumes that sweep back from over it, a fat orange beak (open by `gape`)."""
    at = frame_at(hx, hy, d * tilt, d, k)
    # the far plumes, a little of them past the back of the head
    mass(draw, _pen_plumes(lambda pts: at([(u - 1.0, v - 0.6) for (u, v) in pts]), 1, flare * 0.9, k), shade(PEN_BROW, 0.8), sh=None, hi=None, lw=0.8)
    mass(draw, _pen_crown(at, flare), PEN_DK, sh=None, hi=(0.5, 0.5), hi_tone=PEN_LT, lw=0.9)
    skull = [Poly(at(oval(0.0, 0.0, 7.6, 7.0))), Poly(at(oval(3.0, 1.8, 5.4, 4.6)))]
    (gx, gy), = at([(-2.6, -4.0)])
    mass(draw, skull, PEN, sh=(1.8, 1.8), hi=(1.0, 1.0), hi_tone=PEN_LT, tone=PEN_DK, gloss=(gx, gy, 2.4, 1.1))
    # the beak: thick, hooked a little; open, the lower half dropped
    up = Poly(at([(5.8, -0.8), (9.0, -1.0), (12.4, 0.8), (12.0, 2.0), (9.0, 1.6), (6.0, 1.6)]))
    lo = Poly(at([(6.0, 2.0), (9.2, 2.0 + gape * 0.8), (11.4, 2.6 + gape * 1.6), (9.0, 3.6 + gape * 1.4), (6.0, 3.4)]))
    if gape > 0.3:
        Poly(at([(6.2, 1.4), (11.0, 1.8 + gape * 0.4), (10.6, 2.8 + gape * 1.4), (6.2, 3.0)])).draw(draw, fill=PEN_MOUTH)
    mass(draw, lo, PEN_BEAK_DK, sh=None, hi=None, lw=0.9)
    mass(draw, up, PEN_BEAK, sh=(0.0, 1.0), hi=(0.5, 0.5), lw=0.9)
    (ex, ey), = at([(3.4, -1.4)])
    _pen_eye(draw, ex, ey, k)
    (b0x, b0y), (b1x, b1y) = at([(1.0, -4.0), (6.4, -2.2)])
    brow(draw, b0x, b0y, b1x, b1y, 1.3 * k, 0.5 * k, PEN_DK)
    mass(draw, _pen_plumes(lambda pts: at([(u + 5.4, v - 3.6) for (u, v) in pts]), 1, flare, k), PEN_BROW, sh=(0.6, 0.6), hi=None, lw=0.9)
    return at


def _pen_face(draw, g, hx, hy, k, gape, flare, back=False):
    """The head head-on (or from behind): round and dark, black spikes on its crown, the plumes out either side and
    swept back, two red eyes under a scowl, the fat beak between (open by `gape`, coming at us)."""
    for s in (-1, 1):
        def at(pts, s=s):
            return [(hx + s * u * k, hy + v * k) for (u, v) in pts]
        if back:
            mass(draw, _pen_plumes(lambda pts, s=s: at([(4.4 - u, v - 3.2) for (u, v) in pts]), 1, flare, k), PEN_BROW, sh=(0.6, 0.6), hi=None, lw=0.9)
    crown = [Poly([(hx + u * k, hy + v * k) for (u, v) in p]) for p in (lock(-3.0, -6.4, -1.6, -3.0 * flare, 1.5, 0.4), lock(0.0, -7.0, 0.0, -3.6 * flare, 1.5, 0.4),
                                                                          lock(3.0, -6.4, 1.6, -3.0 * flare, 1.5, 0.4))]
    mass(draw, crown, PEN_DK, sh=None, hi=(0.5, 0.5), hi_tone=PEN_LT, lw=0.9)
    skull = [Poly(oval(hx, hy, 8.4 * k, 7.6 * k))]
    mass(draw, skull, PEN, sh=(1.8, 1.8), hi=(1.0, 1.0), hi_tone=PEN_LT, tone=PEN_DK, gloss=(hx - 3.6 * k, hy - 3.6 * k, 2.6 * k, 1.2 * k))
    if back:
        return
    for s in (-1, 1):
        _pen_eye(draw, hx + s * 3.6 * k, hy - 0.4 * k, k)
        brow(draw, hx + s * 6.6 * k, hy - 3.4 * k, hx + s * 1.2 * k, hy - 1.6 * k, 1.3 * k, 0.5 * k, PEN_DK)
    # the beak, between and under the eyes; open, coming at us
    by = hy + 1.6 * k
    if gape > 0.3:
        Poly(oval(hx, by + 2.4 * k, 2.6 * k, (1.2 + gape * 0.9) * k)).draw(draw, fill=PEN_MOUTH)
        mass(draw, Poly([(hx - 2.8 * k, by + (2.6 + gape) * k), (hx + 2.8 * k, by + (2.6 + gape) * k), (hx, by + (5.0 + gape * 1.2) * k)]), PEN_BEAK_DK,
             sh=None, hi=None, lw=0.9)
        mass(draw, Poly([(hx - 3.0 * k, by), (hx, by - 1.2 * k), (hx + 3.0 * k, by), (hx + 1.6 * k, by + 2.4 * k), (hx - 1.6 * k, by + 2.4 * k)]), PEN_BEAK,
             sh=(0.6, 0.6), hi=(0.4, 0.4), lw=0.9)
    else:
        mass(draw, Poly([(hx - 2.8 * k, by), (hx, by - 1.2 * k), (hx + 2.8 * k, by), (hx + 0.8 * k, by + 4.2 * k), (hx - 0.8 * k, by + 4.2 * k)]),
             PEN_BEAK, sh=(0.7, 0.7), hi=(0.4, 0.4), lw=0.9)
        stroke(draw, [(hx - 1.8 * k, by + 1.6 * k), (hx + 1.8 * k, by + 1.6 * k)], 0.5, PEN_BEAK_DK)
    for s in (-1, 1):
        def at(pts, s=s):
            return [(hx + s * u * k, hy + v * k) for (u, v) in pts]
        mass(draw, _pen_plumes(lambda pts, s=s: at([(4.6 - u, v - 2.8) for (u, v) in pts]), 1, flare, k), PEN_BROW, sh=(0.6, 0.6), hi=None, lw=0.9)


def _penguin_side(draw, g, cx, base, d):
    """Waddling in profile: upright and leaning forward, the belly its front, the near flipper out behind beating
    against the stride; rearing back with the crest up, then the peck, its head thrust out and down."""
    step = g.step
    lean = g.k(4.0, 2.0, -10.0, ready=-14.0, strike=22.0, walk=9.0 + step * 5.0)
    rock = g.k(0.0, walk=(-1.0 if g.passing else 0.0)) + g.k(0.0, ready=1.0)
    px = cx - d * g.k(2.0, strike=5.4)
    at = frame_at(px, base - 1.0 + rock, d * lean, d)
    for near in (False, True):
        sw = step * (1.0 if near else -1.0)
        lift = 1.6 if (g.walking and sw > 0) else 0.0
        fx = px + d * ((0.6 if near else 2.6) + sw * 3.0 + g.k(0.0, strike=-1.6))
        _pen_foot(draw, fx, base - lift - (0.0 if near else 0.4), d, far=not near)
    flap = g.k(0.0, 1.6, -2.4, ready=-4.0, strike=-4.4, walk=step * 2.4)
    # the far flipper, before the belly
    _pen_flipper(draw, at, (3.4, -15.0), (9.4 + flap * 0.4, -9.4 + flap), 2.2, far=True)
    breath = g.breath * 0.4
    body = [Poly(at(oval(0.0, -10.0, 8.6, 10.0 + breath))), Poly(at(oval(1.2, -17.0, 7.2, 6.6)))]
    tail = Poly(at(lock(-6.4, -3.6, -4.0, 2.2, 1.8, 0.2)))
    belly = Poly(at(spline([(9.0, -18.0), (4.0, -17.0), (2.2, -11.0), (0.0, -4.6), (-3.6, -0.6), (-3.6, 4.0), (12.0, 4.0), (12.0, -18.0)],
                           closed=True, n=4)))
    (gx, gy), = at([(-3.4, -14.0)])
    mass(draw, [tail] + body, PEN, sh=(2.0, 2.0), hi=(1.0, 1.0), hi_tone=PEN_LT, tone=PEN_DK, gloss=(gx, gy, 2.4, 1.2),
         patches=[(belly, PEN_BELLY, PEN_BELLY_SH)])
    tilt = g.k(0.0, -4.0, -30.0, ready=-14.0, strike=6.0, walk=-4.0 + step * 3.0)
    (hx, hy), = at([(1.6, -23.6 + g.k(0.0, 0.6, -0.6, ready=1.2, strike=0.0))])
    hat = _pen_head_side(draw, g, hx, hy, d, tilt - lean * 0.4, PEN_K * g.k(1.0, strike=1.04),
                         g.k(0.0, 0.0, 1.4, ready=1.2, strike=1.8), g.k(1.0, 1.0, 1.25, ready=1.6, strike=1.3))
    # the near flipper: out behind the back, beating against the stride; flung back as it pecks
    _pen_flipper(draw, at, (-0.6, -16.0), (-10.4, -10.6 - flap), 2.8)
    if g.strike:
        (sx, sy), = hat([(13.2, 2.4)])
        snap(draw, sx, sy, 20.0 if d > 0 else 160.0, r=2.6, col=(255, 248, 228))


def _penguin_front(draw, g, cx, base, back):
    """Head-on and from behind: an egg under a head as wide as it is, rocking from foot to foot, the flippers out and
    going up and down in turn. Head-on it is the bib, the beak, the scowl and the plumes; from behind a dark back, the
    white showing low down each flank, the plumes out either side of the head."""
    step = g.step
    rock = g.k(0.0, ready=0.0, walk=step * 8.0)
    sink = g.k(0.0, 0.2, -0.6, ready=1.4, strike=0.8, walk=(-1.2 if g.passing else 0.0))
    p = frame_at(cx + step * 1.0, base - 0.6 + sink, rock, 1)
    for s in (-1, 1):
        lift = 1.8 if (g.walking and step * s < 0) else 0.0
        _pen_foot(draw, cx + s * 4.8 + step * 0.6, base - lift, 0, far=back)
    flap = g.k(0.0, 1.8, -2.6, ready=-5.0, strike=3.0)
    for s in (-1, 1):
        up = step * s * 2.6 + flap
        _pen_flipper(draw, p, (s * 7.0, -15.6), (s * 14.0, -8.6 - up), 2.6)
    breath = g.breath * 0.4
    body = [Poly(p(oval(0.0, -10.4, 9.4, 10.0 + breath))), Poly(p(oval(0.0, -17.0, 8.2, 6.4)))]
    if back:
        flanks = [Poly(p(oval(s * 8.6, -5.0, 3.4, 5.4))) for s in (-1, 1)]
        mass(draw, body, PEN, sh=(2.0, 2.0), hi=(1.0, 1.0), hi_tone=PEN_LT, tone=PEN_DK, gloss=(cx - 4.6, base - 17.0, 2.6, 1.2),
             patches=[(f, PEN_BELLY, PEN_BELLY_SH) for f in flanks])
        mass(draw, Poly(p(lock(0.0, -2.0, 0.0, 3.4, 2.0, 0.2))), PEN_DK, sh=None, hi=None, lw=0.9)
    else:
        belly = Poly(p(oval(0.0, -9.0, 6.8, 8.4)))
        mass(draw, body, PEN, sh=(2.0, 2.0), hi=(1.0, 1.0), hi_tone=PEN_LT, tone=PEN_DK, patches=[(belly, PEN_BELLY, PEN_BELLY_SH)])
    k = PEN_K * g.k(1.0, strike=1.12)
    (hx, hy), = p([(0.0, -24.4 + g.k(0.0, 0.6, -0.8, ready=1.4, strike=4.0))])
    _pen_face(draw, g, hx, hy, k, g.k(0.0, 0.0, 1.4, ready=1.2, strike=1.8), g.k(1.0, 1.0, 1.25, ready=1.6, strike=1.3), back)
    if g.strike:
        if back:
            snap(draw, hx + 4.0, hy - 10.6, -90.0, r=2.4, col=(255, 248, 228))
        else:
            snap(draw, hx + 3.6 * k, hy + 5.4 * k, 60.0, r=2.6, col=(255, 248, 228))


def draw_mob_penguin(draw, ox, oy, direction, frame):
    d, back, base, cx, _ = _setup(ox, oy, direction, frame, bob=(0, 0, 0, 0))
    g = Gait(frame)
    if d:
        _penguin_side(draw, g, cx, base, d)
    else:
        _penguin_front(draw, g, cx, base, back)


# ===================================================================
# CRAG RAM -- the crags' mob: a stocky cloud of grey-brown fleece on short dark legs, a dark face
# under a mop of a forelock, between two great ridged curls of ochre horn. It rears and butts.
# ===================================================================

# It lives on snow and on the crags' grey-brown gravel, so its fleece is a cool grey-brown darker
# than either, its face and legs darker again, and the horns (the Yeti's, grown into a full curl)
# the one warm thing on it: ochre deep enough to hold on snow, ridged dark enough to hold on
# gravel. Lower and rounder than the Boar, with no crest and no snout: the horns are the animal.
# A chibi of a ram (2026-12-10, `mob_kit`): its head a size up and the curls as wide as its head,
# the fleece a cloud of round lobes along its back and belly (a smooth barrel was a pig), a mop of
# a forelock over a scowl and two amber eyes with a bar of a pupil. It chews and then bleats
# standing, trots, rears up on its hind legs with its head tucked, and comes down into a butt
# with its horns thrust forward.
RAM = (124, 106, 108)
RAM_DK = (88, 72, 84)
RAM_FAR = (98, 82, 90)
RAM_LT = (190, 172, 156)
RAM_FACE = (56, 44, 60)
RAM_LEG = (74, 60, 74)
RAM_HOOF = (32, 26, 40)
RAM_HORN = (226, 176, 92)
RAM_RIDGE = (150, 98, 58)
RAM_EYE = (255, 206, 76)
RAM_NOSE = (204, 182, 172)
RAM_MOUTH = (110, 34, 54)
RAM_K = 1.22        # the head a size up: the horns are the animal
RAM_DUST = (226, 214, 196)


def _ram_horn(draw, at, k, cu, cv, a0, a1, r0, r1, w0=3.2, w1=0.9, far=False, n=22):
    """One horn about (cu, cv) of a head's frame `at` (scaled `k`): a spiral from the angle `a0` at its root (that far
    out, `w0` either side of its middle) round to `a1` at its point, ridged across, lit along its outer edge."""
    mid, ws, ridges = [], [], []
    for i in range(n + 1):
        t = i / float(n)
        a = math.radians(a0 + (a1 - a0) * t)
        r, w = r0 + (r1 - r0) * t, w0 + (w1 - w0) * t
        mid.append((cu + r * math.cos(a), cv + r * math.sin(a)))
        ws.append(w * k)
        if i % 2 == 1 and i < n - 2:
            ridges.append(at([(cu + (r - w * 1.1) * math.cos(a), cv + (r - w * 1.1) * math.sin(a)),
                              (cu + (r + w * 1.1) * math.cos(a), cv + (r + w * 1.1) * math.sin(a))]))
    col = shade(RAM_HORN, 1.4) if far else RAM_HORN
    horn = Limb(at(mid), ws, cap=False)
    mass(draw, horn, col, sh=(1.3, 1.3), hi=None if far else (0.9, 0.9), lw=1.1, line_col=ink(shade(RAM_HORN, 0.5)))
    clipped(draw, horn, lambda layer: [stroke(layer, r, 0.8, shade(RAM_RIDGE, 0.8) if far else RAM_RIDGE) for r in ridges])


def _ram_curls(draw, pts, k=1.0):
    """Curls in the fleece: a short cupped stroke at each point, a tone darker, so a coat of it reads as wool."""
    for (x, y) in pts:
        stroke(draw, arc_pts(x, y, 1.5 * k, 1.1 * k, 200.0, 340.0, 6), 0.75, shade(RAM, 0.9))


def _ram_hoof(draw, x, y, d=0, far=False, k=1.0):
    """A cloven hoof standing on (x, y): two toes side by side head-on, one with a notch in profile."""
    col = shade(RAM_HOOF, 0.4) if far else RAM_HOOF
    if d:
        pts = [(-2.2, 0.0), (-1.8, -2.4), (1.6, -2.4), (2.8, 0.0)]
        mass(draw, Poly([(x + d * u * k, y + v * k) for (u, v) in pts]), col, sh=None, hi=None, lw=0.8)
        stroke(draw, [(x + d * 1.0 * k, y - 0.2), (x + d * 0.6 * k, y - 1.4 * k)], 0.5, (98, 86, 104))
        return
    mass(draw, [Poly(arc_pts(x + t * 1.2 * k, y, 1.4 * k, 2.4 * k, 180, 360, 8)) for t in (-1, 1)], col, sh=None, hi=None, lw=0.8)


def _ram_eye(draw, x, y, toward, k=1.0, glare=0.0):
    """A small amber eye with a bar of a pupil, a heavy brow drawn down hard toward the nose (`toward`: which way
    that is on the page)."""
    bead(draw, x, y, 1.45 * k, col=RAM_EYE, ring=None, glint=None)
    Poly(oval(x + toward * 0.2 * k, y + 0.1 * k, 0.95 * k, 0.45 * k)).draw(draw, fill=RAM_HOOF)
    Ell(x - toward * 0.5 * k, y - 0.6 * k, 0.45 * k, 0.45 * k).draw(draw, fill=(255, 255, 240))
    brow(draw, x - toward * 2.6 * k, y - (2.4 + glare * 0.4) * k, x + toward * 2.4 * k, y - (0.7 - glare * 0.4) * k, 1.3 * k, 0.5 * k,
         shade(RAM_FACE, 1.2))


def _ram_lock(at, u, v, k, n=5, w=7.0, h=3.2, droop=1.0):
    """The forelock: a mop of round lobes of fleece on the crown, falling forward over the brow by `droop`."""
    out = []
    for i in range(n):
        t = i / float(n - 1)
        uu = u - w * 0.5 + w * t
        vv = v - h * math.sin(math.pi * t) * 0.6 + droop * t * t * 2.0
        r = 1.9 + 0.5 * math.sin(math.pi * t)
        out.append(Poly(at(oval(uu, vv, r, r, n=14))))
    return out


def _ram_head_side(draw, g, hx, hy, d, tilt, k, gape=0.0, chew=0.0):
    """The head in profile about (hx, hy), the nose toward `d`: the far horn's curl beyond it, a dark face running
    long to a pale nose, an amber eye under a scowl, a laid-back ear, the forelock over the brow and the near horn
    curled round the ear. `gape` opens the mouth (a bleat), `chew` works the jaw."""
    at = frame_at(hx, hy, d * tilt, d, k)
    _ram_horn(draw, frame_at(hx + d * 1.4, hy - 1.0, d * tilt, d, k * 0.92), k * 0.92, -2.6, -0.8, -40.0, -330.0, 5.6, 3.0, far=True)
    ear = Poly(at(lock(-3.0, 1.2, -4.6, 1.4, 1.5, 0.3)))
    mass(draw, ear, RAM_FACE, sh=None, hi=None, lw=0.9)
    face = [Poly(at(spline([(-3.4, -3.6), (1.4, -5.0), (5.6, -3.2), (8.8, 0.6), (9.4, 3.2), (7.8, 5.0 + chew * 0.6), (4.0, 5.2 + chew),
                            (0.0, 4.6), (-3.6, 2.6)], closed=True, n=5)))]
    nose = Poly(at(oval(7.6, 2.6, 2.3, 2.5)))
    (gx, gy), = at([(1.0, -3.2)])
    mass(draw, face, RAM_FACE, sh=(1.4, 1.4), hi=(0.8, 0.8), hi_tone=shade(RAM, 0.6), gloss=(gx, gy, 1.8, 0.8),
         patches=[(nose, RAM_NOSE, shade(RAM_NOSE, 0.9))])
    (nx_, ny_), = at([(8.8, 1.6)])
    Ell(nx_, ny_, 0.6 * k, 0.45 * k).draw(draw, fill=RAM_HOOF)
    if gape > 0.3:
        Poly(at([(8.6, 4.0), (4.6, 4.0), (5.2, 4.8 + gape * 1.2), (8.2, 5.0 + gape * 0.8)])).draw(draw, fill=RAM_MOUTH)
    else:
        stroke(draw, at([(8.4, 4.1), (6.6, 4.3 + chew * 0.4), (4.8, 4.0)]), 0.7, RAM_HOOF)
    (ex, ey), = at([(3.8, -1.0)])
    _ram_eye(draw, ex, ey, d, k * 0.95, glare=g.k(0.0, ready=1.0, strike=1.0))
    mass(draw, _ram_lock(at, 1.6, -4.8, k, droop=g.k(1.0, ready=1.6, strike=1.8)), RAM, sh=(0.8, 0.8), hi=(0.6, 0.6), lw=1.0)
    _ram_horn(draw, at, k, -2.4, -0.4, -40.0, -330.0, 5.6, 2.8)
    return at


def _ram_face(draw, g, hx, hy, k, gape=0.0, chew=0.0, tuck=0.0):
    """The face coming at the camera: a curl either side, out round the ears, a dark wedge of a face to a pale nose,
    amber eyes high on its sides under a scowl, the forelock over the brow. `tuck` drops the chin (rearing, butting):
    the face shorter, the forelock and the horns coming at us."""
    for s in (-1, 1):
        def at(pts, s=s):
            return [(hx + s * u * k, hy + v * k) for (u, v) in pts]
        _ram_horn(draw, at, k, 7.0, -0.8 - tuck * 0.6, -150.0, 150.0, 5.4, 2.6, w0=3.0)
        ear = Poly(at(lock(4.2, 2.4, 3.2, 1.6, 1.3, 0.3)))
        mass(draw, ear, RAM_FACE, sh=None, hi=None, lw=0.9)
    sq = 1.0 - tuck * 0.22
    face = Poly(spline([(hx - 4.4 * k, hy - 4.8 * k), (hx + 4.4 * k, hy - 4.8 * k), (hx + 5.0 * k, hy - 0.4 * k), (hx + 3.4 * k, hy + 5.6 * k * sq),
                        (hx, hy + 7.8 * k * sq), (hx - 3.4 * k, hy + 5.6 * k * sq), (hx - 5.0 * k, hy - 0.4 * k)], closed=True, n=5))
    nose = Poly(oval(hx, hy + 6.0 * k * sq, 3.4 * k, 2.4 * k * sq))
    mass(draw, face, RAM_FACE, sh=(1.4, 1.4), hi=(0.8, 0.8), hi_tone=shade(RAM, 0.6), gloss=(hx - 2.0 * k, hy - 2.4 * k, 1.6 * k, 0.8 * k),
         patches=[(nose, RAM_NOSE, shade(RAM_NOSE, 0.9))])
    for s in (-1, 1):
        stroke(draw, [(hx + s * 0.5 * k, hy + 5.6 * k * sq), (hx + s * 1.6 * k, hy + 4.9 * k * sq)], 0.7, RAM_HOOF)
        _ram_eye(draw, hx + s * 3.2 * k, hy - 0.6 * k, -s, k, glare=g.k(0.0, ready=1.0, strike=1.0))
    my = hy + 7.4 * k * sq
    if gape > 0.3:
        Poly(oval(hx, my + 0.2, 1.8 * k, (0.6 + gape * 0.5) * k)).draw(draw, fill=RAM_MOUTH)
    else:
        stroke(draw, [(hx - 1.4 * k, my - 0.2 * k + chew * 0.3), (hx, my + 0.3 * k), (hx + 1.4 * k, my - 0.2 * k - chew * 0.3)], 0.6, RAM_HOOF)
    lock_at = lambda pts: [(hx + u * k, hy + v * k) for (u, v) in pts]
    mass(draw, _ram_lock(lock_at, 0.0, -5.6 + tuck * 0.8, k, n=5, w=7.4, h=2.4, droop=g.k(0.6, ready=1.2, strike=1.4)), RAM, sh=(0.8, 0.8),
         hi=(0.6, 0.6), lw=1.0)


def _ram_side(draw, g, cx, base, d):
    """Trotting in profile: a cloud of fleece with the shoulder its highest point, the head carried before it, the
    near curl round the ear. It rears about its hips with its head tucked, then drops into a butt."""
    step = g.step
    rear = g.k(0.0, ready=1.0)
    lean = g.k(0.0, 2.0, -4.0, ready=-34.0, strike=10.0, walk=-2.0 * step)
    reach = g.k(0.0, strike=2.4)
    hipx, hipy = cx - d * (10.4 - reach), base - 12.4 + g.k(0.0, 0.2, -0.4, ready=0.6, strike=1.2, walk=(-1.4 if g.passing else 0.0))
    at = frame_at(hipx, hipy, d * lean, d)
    sw = step * 3.2

    def leg(near, front):
        col = RAM_LEG if near else shade(RAM_LEG, 0.9)
        u0 = (13.6 if front else 1.6) + (0.0 if near else 1.6)
        (x0, y0), = at([(u0, 4.4)])
        if g.ready:
            if front:
                # tucked up under the chest as it rears
                kx, ky = x0 + d * 2.8, y0 + 2.8
                fx, fy = x0 + d * (1.2 if near else 0.4), y0 + 6.4
                mass(draw, [Limb([(x0, y0), (kx, ky), (fx, fy)], [2.6, 2.1, 1.8])], col, sh=(0.7, 0.0), hi=None, lw=1.0)
                _ram_hoof(draw, fx + d * 0.4, fy + 1.4, d, not near)
                return
            fx, fy = x0 + d * (1.6 if near else 0.4), base
        elif g.strike:
            if front:
                fx, fy = x0 + d * (5.0 if near else 3.6), base - (1.6 if near else 0.6)
            else:
                fx, fy = x0 - d * (5.2 if near else 3.8), base
        else:
            s = (sw if front else -sw) * (1.0 if near else -1.0)
            fx = x0 + d * s
            lift = 1.6 if (g.passing and front != near) else 0.0
            fy = base - lift - (0.0 if near else 0.5)
        knee = ((x0 + fx) / 2.0 + d * (0.8 if front else -1.6), (y0 + fy) / 2.0)
        mass(draw, [Limb([(x0, y0), knee, (fx, fy - 2.2)], [2.8 if front else 3.4, 2.1, 1.8])], col, sh=(0.7, 0.0), hi=None, lw=1.0)
        _ram_hoof(draw, fx + d * 0.3, fy, d, not near)

    leg(False, False)
    leg(False, True)
    leg(True, False)
    leg(True, True)
    # the tail, a tuft of fleece off the rump
    wag = g.k(0.0, 0.8, -0.6, ready=1.4, strike=-1.0, walk=step * 0.8)
    mass(draw, Poly(at(lock(-4.4, -2.0, -3.4, 1.4 + wag, 1.9, 0.5))), RAM, sh=(0.6, 0.6), hi=None, lw=1.0)
    breath = g.breath * 0.5
    body = [Poly(at(oval(5.6, -0.6, 10.6, 7.2 + breath))), Poly(at(oval(12.2, -1.6, 6.8, 7.6 + breath))), Poly(at(oval(0.0, 0.0, 6.0, 6.4)))]
    body += _fluff(at, 5.8, -1.0, 10.0, 6.6, 6, 3.4, 195.0, 345.0)
    body += _fluff(at, 5.6, 1.0, 9.0, 6.0, 4, 3.0, 35.0, 145.0)
    body += _fluff(at, -0.2, 0.0, 5.6, 5.6, 2, 3.2, 145.0, 215.0)
    under = Poly(at([(-12.0, 3.2), (0.0, 4.0), (6.0, 4.6), (12.0, 4.0), (22.0, 2.0), (22.0, 14.0), (-12.0, 14.0)]))
    (gx, gy), = at([(3.0, -5.4)])
    mass(draw, body, RAM, sh=(2.0, 2.0), hi=(1.0, 1.0), gloss=(gx, gy, 3.6, 1.3), patches=[(under, RAM_DK, shade(RAM_DK, 0.8))])
    _ram_curls(draw, at([(1.0, -2.6), (6.6, -4.0), (12.0, -3.2), (3.8, 1.0), (9.4, 0.4)]))
    tilt = g.k(0.0, 14.0, -12.0, ready=30.0, strike=40.0, walk=3.0 * step) + lean
    (hx, hy), = at([(17.6, -5.8 + g.k(0.0, 1.4, -0.6, ready=1.0, strike=1.6))])
    hat = _ram_head_side(draw, g, hx, hy, d, tilt, RAM_K, gape=g.k(0.0, 0.0, 1.0), chew=g.k(0.0, 1.0, 0.0))
    if g.strike:
        (bxh, byh), = hat([(4.2, -7.4)])
        burst(draw, bxh + d * 0.4, byh, 3.0, (255, 236, 190), points=5, rot=-30.0 if d > 0 else 210.0)
        dust(draw, hipx - d * 4.0, base - 0.6, k=0.42, col=RAM_DUST)
    if g.ready:
        dust(draw, hipx + d * 2.0, base - 0.4, k=0.36, col=RAM_DUST)


def _ram_front(draw, g, cx, base):
    """Coming at the camera: the head is most of it, a curl out either side, the fleece of the shoulders round it and
    the haunches beyond, darker; it rears up on its hind legs with its forelegs tucked and its head tucked, and comes
    down at us head first."""
    step = g.step
    rise = g.k(0.0, 0.2, -0.4, ready=-6.0, strike=1.6, walk=(-1.4 if g.passing else 0.0))
    by = base - 14.6 + rise
    sway = g.k(0.0, walk=step * 1.3)              # the weight over the planted fore hoof
    bx = cx + sway
    for s in (-1, 1):
        lift = 0.6 if (g.walking and step * s > 0) else 0.0
        mass(draw, [Limb([(cx + s * 9.0, base - 9.0), (cx + s * 9.8, base - 2.4 - lift)], [1.9, 1.3])], shade(RAM_LEG, 0.9), sh=None, hi=None, lw=0.9)
        _ram_hoof(draw, cx + s * 9.8, base - lift, 0, True, 0.62)
    breath = g.breath * 0.5
    trunk = [Ell(bx, by, 11.4, 8.2 + breath)] + _puffs(bx, by - 0.4, 10.8, 7.4, 7, 3.4, 175.0, 365.0)
    mass(draw, trunk, RAM, sh=(2.0, 2.0), hi=(1.0, 1.0), gloss=(bx - 7.0, by - 5.6, 3.2, 1.2))
    _ram_curls(draw, [(bx - 9.0, by - 1.6), (bx + 9.0, by - 2.0), (bx - 8.4, by + 3.6), (bx + 8.6, by + 3.2)])
    for s in (-1, 1):
        if g.ready:
            # forelegs tucked up either side of the chest
            mass(draw, [Limb([(cx + s * 5.6, by + 3.0), (cx + s * 8.0, by + 6.6), (cx + s * 6.4, by + 9.6)], [2.8, 2.2, 1.9])], RAM_LEG,
                 sh=(0.7, 0.0), hi=None, lw=1.0)
            _ram_hoof(draw, cx + s * 6.4, by + 11.4, 0, False, 0.9)
            continue
        fwd = step * s
        lift = 2.4 if fwd < 0 else 0.0
        fx = cx + s * g.k(4.2, strike=5.6) + sway * (0.3 if fwd < 0 else 0.6)
        mass(draw, [Limb([(bx + s * 4.4, by + 4.0), (fx, base - 4.4 - lift), (fx, base - 2.0 - lift)], [2.4, 1.6, 1.5])], RAM_LEG, sh=(0.7, 0.0),
             hi=(0.6, 0.0), hi_tone=lit(RAM_LEG, 1.4), lw=0.9)
        _ram_hoof(draw, fx, base - lift, 0, False, 0.78)
    ruff = [Ell(bx, by + 3.0, 7.0, 4.4)] + _puffs(bx, by + 4.0, 6.0, 3.0, 5, 2.2, 20.0, 160.0)
    mass(draw, ruff, RAM_LT, sh=(1.2, 1.2), hi=None, lw=1.0)
    k = RAM_K * g.k(1.0, strike=1.12)
    hy = by - 3.6 + g.k(0.0, 1.2, -0.6, ready=-1.6, strike=4.6)
    _ram_face(draw, g, bx + sway * 0.5, hy + (0.6 if g.walking and not g.passing else 0.0), k, gape=g.k(0.0, 0.0, 1.0), chew=g.k(0.0, 1.0, 0.0), tuck=g.k(0.0, ready=1.0, strike=1.0))
    if g.strike:
        burst(draw, cx - 8.4, hy - 6.8 * k, 3.2, (255, 236, 190), points=5, rot=-60.0)
        dust(draw, cx + 9.6, base - 0.4, k=0.38, col=RAM_DUST)


def _ram_back(draw, g, cx, base):
    """Going away: the round woolly rump and the hind legs nearest, the backs of the two curls beyond the back with the
    ears under them, the tail a tuft off to one side; rearing, the back rises and the curls with it; butting, the head
    goes down out of sight and the blow lands beyond."""
    step = g.step
    rise = g.k(0.0, 0.2, -0.4, ready=-4.4, strike=1.0, walk=(-1.4 if g.passing else 0.0))
    hy = base - 22.4 + rise + g.k(0.0, 1.2, -0.6, ready=-2.0, strike=4.0)
    sway = g.k(0.0, walk=-step * 1.3)
    hx = cx + sway * 1.4
    k = RAM_K
    for s in (-1, 1):
        def at(pts, s=s):
            return [(hx + s * u * k, hy + v * k) for (u, v) in pts]
        _ram_horn(draw, at, k, 7.0, -0.8, -150.0, 150.0, 5.4, 2.6, w0=3.0)
    mass(draw, Poly(oval(hx, hy + 0.4, 5.6 * k, 5.2 * k)), RAM, sh=(1.2, 1.2), hi=(0.8, 0.8))
    for s in (-1, 1):
        lift = 0.6 if (g.walking and step * s < 0) else 0.0
        mass(draw, [Limb([(cx + s * 9.2, base - 9.0), (cx + s * 10.0, base - 2.4 - lift)], [1.9, 1.3])], shade(RAM_LEG, 0.9), sh=None, hi=None, lw=0.9)
        _ram_hoof(draw, cx + s * 10.0, base - lift, 0, True, 0.62)
    for s in (-1, 1):
        lift = 2.4 if (g.walking and step * s > 0) else 0.0
        fx = cx + s * g.k(4.6, strike=5.6) + sway * 0.5
        mass(draw, [Limb([(cx + s * 4.6, base - 9.0), (fx, base - 4.4 - lift), (fx, base - 2.0 - lift)], [2.8, 1.7, 1.5])], RAM_LEG, sh=(0.7, 0.0),
             hi=(0.6, 0.0), hi_tone=lit(RAM_LEG, 1.4), lw=0.9)
        _ram_hoof(draw, fx, base - lift, 0, False, 0.78)
    breath = g.breath * 0.5
    by = base - 13.4 + rise * 0.6
    rx = cx + sway
    rump = [Ell(rx, by, 12.6, 9.2 + breath), Ell(rx, by - 3.0 + rise * 0.4, 10.0, 8.0)]
    rump += _puffs(rx, by - 0.6 + rise * 0.2, 11.0, 8.0, 8, 3.4, 160.0, 380.0)
    mass(draw, rump, RAM, sh=(2.0, 2.0), hi=(1.0, 1.0), gloss=(rx - 6.4, by - 6.0, 3.4, 1.3))
    _ram_curls(draw, [(rx - 5.4, by - 3.0), (rx + 1.6, by - 5.4), (rx + 6.0, by - 1.0), (rx - 2.4, by + 2.6), (rx + 3.4, by + 4.4)])
    if g.strike:
        burst(draw, cx + 7.4, hy - 6.0, 3.0, (255, 236, 190), points=5, rot=-70.0)


def draw_mob_ram(draw, ox, oy, direction, frame):
    d, back, base, cx, _ = _setup(ox, oy, direction, frame, bob=(0, 0, 0, 0))
    g = Gait(frame)
    if d:
        _ram_side(draw, g, cx, base, d)
    elif back:
        _ram_back(draw, g, cx, base)
    else:
        _ram_front(draw, g, cx, base)


# ===================================================================
# SNOW MONKEY -- the hot springs' mob: a macaque puffed up in grey-tan fur, a big round head with a
# bare red face in a pale ruff, a cap of snow on its crown; it squats on three limbs and holds a
# snowball up in the fourth
# ===================================================================

# Not the roster's Gorilla (a smooth dark knuckle-walker, long-armed, silver-backed): small, pale,
# round and fluffy, and the face is the one red thing on the snow. The fur is a tan darker than
# snow and warmer than the springs' grass, darker again down the back, with a paler ruff only
# round the face, inside the coat's own line. Its edge is round lobes of fur, not locks: with
# spikes all round it was a hedgehog with a red nose. A chibi of a monkey (2026-12-10, `mob_kit`):
# its head as big as the rest of it, a heart of red face under a scowling brow, a cheeky grin, and
# a dollop of snow sat on its crown, as the springs' monkeys sit in the snow. It tosses its snowball
# up and catches it standing, bounds on three limbs, cocks the ball back behind its head baring its
# teeth, and throws it overarm (the game draws the ball's flight). The snowball is white, so it is
# shaded and lined in blue, and so is the snow on its head.
MK = (152, 128, 110)
MK_DK = (104, 84, 88)
MK_FAR = (118, 98, 96)
MK_LT = (226, 210, 184)
MK_FACE = (240, 92, 90)
MK_FACE_DK = (170, 52, 72)
MK_HAND = (150, 74, 82)
MK_EYE = (40, 24, 36)
MK_MOUTH = (110, 28, 50)
BALL = (240, 247, 255)
BALL_SH = (150, 178, 230)
BALL_LINE = Fixed(62, 88, 160)
MK_K = 1.26     # the head a size up: a monkey is read by its face


def _puffs(cu, cv, rx, ry, n, r, a0=0.0, a1=360.0):
    """Round lobes of fur along an ellipse's edge from the angle `a0` to `a1`: `n` of them, `r`
    across and a little less by turns. Shapes for a mass: a puffed coat's edge."""
    out = []
    for i in range(n):
        a = math.radians(a0 + (a1 - a0) * (i + 0.5) / n)
        u, v, k = cu + rx * math.cos(a), cv + ry * math.sin(a), r * (1.0 if i % 2 else 0.84)
        out.append(Ell(u, v, k, k))
    return out


def _fluff(at, cu, cv, rx, ry, n, r, a0=0.0, a1=360.0):
    """`_puffs` laid out in a body's frame (`frame_at`): round lobes along an ellipse's edge."""
    out = []
    for i in range(n):
        a = math.radians(a0 + (a1 - a0) * (i + 0.5) / n)
        k = r * (1.0 if i % 2 else 0.82)
        out.append(Poly(at(oval(cu + rx * math.cos(a), cv + ry * math.sin(a), k, k, n=14))))
    return out


def _snowball(draw, xy, r=3.7):
    x, y = xy
    mass(draw, Ell(x, y, r, r), BALL, sh=(1.5, 1.5), hi=None, tone=BALL_SH, line_col=BALL_LINE, lw=1.0,
         gloss=(x - r * 0.35, y - r * 0.4, r * 0.32, r * 0.24))
    stroke(draw, _bez((x - r * 0.55, y + r * 0.05), (x - r * 0.1, y + r * 0.5), (x + r * 0.4, y + r * 0.2), 4), 0.5, BALL_SH)


def _mk_snowcap(draw, x, y, k=1.0, tilt=0.0):
    """The dollop of snow sat on its crown: a lumpy cap, shaded and lined in blue as the snowball is."""
    at = frame_at(x, y, tilt, 1, k)
    cap = [Poly(at(oval(0.0, 0.0, 5.0, 2.1))), Poly(at(oval(-1.8, -1.1, 2.4, 1.7))), Poly(at(oval(1.2, -1.5, 2.6, 1.9)))]
    mass(draw, cap, BALL, sh=(1.0, 1.2), hi=None, tone=BALL_SH, line_col=BALL_LINE, lw=0.9)


def _mk_hand(draw, x, y, rx=2.8, ry=1.9, far=False, ang=0.0):
    mass(draw, Poly(oval(x, y, rx, ry, ang)), shade(MK_HAND, 0.8) if far else MK_HAND, sh=(0.0, 0.8), hi=None, lw=1.0)


def _mk_arm(draw, shoulder, elbow, hand, far=False, w=(3.6, 3.0, 2.5)):
    col = MK_FAR if far else MK
    mass(draw, [Limb([shoulder, elbow, hand], list(w), cap0=True)], col, sh=(1.2, 1.0), hi=None if far else (0.7, 0.7), lw=1.1)


def _mk_throw_arm(draw, g, sx, sy, d, far=False, face=0):
    """Its right arm and the snowball: held up over its shoulder standing (tossed up at idle's peak), cocked back
    behind it ready, flung out ahead at the strike with the hand open and the ball gone. `d` the way it faces in
    profile (0 head-on, where `face` is the side of the page the arm is on: -1 head-on, 1 from behind)."""
    if d:
        if g.ready:
            el, hd = (sx - d * 4.6, sy - 3.0), (sx - d * 10.6, sy - 3.4)
        elif g.strike:
            el, hd = (sx + d * 3.6, sy - 17.4), (sx + d * 15.6, sy - 14.4)
        else:
            dip = g.k(0.0, 2.6, -0.8, walk=(-0.8 if g.passing else 0.6))
            el, hd = (sx - d * 5.4, sy + 0.4 + dip * 0.2), (sx - d * 8.8, sy - 6.8 + dip)
    else:
        s = face
        if g.ready:
            el, hd = (sx + s * 6.4, sy - 7.0), (sx + s * 3.0, sy - 15.4)
        elif g.strike:
            if s < 0:
                el, hd = (sx + s * 4.4, sy + 2.0), (sx + s * 6.6, sy - 2.4)
            else:
                el, hd = (sx + s * 3.6, sy - 9.4), (sx + s * 0.6, sy - 18.0)
        else:
            dip = g.k(0.0, 2.6, -0.8, walk=(-0.8 if g.passing else 0.6))
            el, hd = (sx + s * 6.0, sy - 2.0 + dip * 0.3), (sx + s * 8.6, sy - 8.0 + dip)
    _mk_arm(draw, (sx, sy), el, hd, far)
    toss = g.k(0.0, 0.0, 8.0)
    if g.strike:
        k = 1.3 if (not d and face < 0) else 1.0            # head-on the open hand comes at the camera, nearer
        _mk_hand(draw, hd[0], hd[1], 3.0 * k, 2.3 * k, far, ang=20.0)
        for i in (-1, 0, 1):           # the fingers spread as it lets go
            ux = (d or 0) * 2.6 * k
            fx, fy = hd[0] + ux + i * (1.6 * k if not d else 0.4), hd[1] + (i * 1.5 if d else -2.0 * k + abs(i) * 0.8 * k)
            Ell(fx, fy, 1.1 * k, 0.8 * k).draw(draw, fill=shade(MK_HAND, 0.8) if far else MK_HAND)
        return hd
    _snowball(draw, (hd[0], hd[1] - 3.7 - toss), 4.0)
    _mk_hand(draw, hd[0], hd[1], 2.8, 2.0, far)
    return hd


def _mk_head_side(draw, g, hx, hy, d, k, tilt, gape):
    """The head in profile about (hx, hy), the face toward `d`: a ball of fur with lobes round its back and crown, the
    pale ruff round a flat red face with a muzzle, a heavy brow over a small dark eye, a grin (teeth bared when
    `gape`), a small red ear in the fur, the snow on its crown."""
    at = frame_at(hx, hy, d * tilt, d, k)
    fur = [Poly(at(oval(0.0, 0.0, 8.6, 8.2)))] + _fluff(at, -0.6, -0.2, 8.0, 7.8, 9, 2.6, 110.0, 330.0)
    ruff = Poly(at(oval(4.6, 1.2, 5.6, 7.2)))
    (gx, gy), = at([(-2.6, -4.6)])
    mass(draw, fur, MK, sh=(2.0, 2.0), hi=(1.0, 1.0), gloss=(gx, gy, 2.6, 1.2), patches=[(ruff, MK_LT, shade(MK_LT, 0.9))])
    face = [Poly(at(oval(6.4, -0.6, 3.6, 4.4))), Poly(at(oval(8.0, 2.8, 3.2, 2.6)))]
    mass(draw, face, MK_FACE, sh=(1.0, 1.0), hi=(0.6, 0.6), lw=1.1)
    (ex, ey), = at([(6.8, -0.8)])
    bead(draw, ex, ey, 1.35 * k, col=MK_EYE, ring=(255, 214, 150))
    (b0x, b0y), (b1x, b1y) = at([(3.4, -4.2), (10.0, -1.8)])
    brow(draw, b0x, b0y, b1x, b1y, 1.4 * k, 0.6 * k, MK_FACE_DK)
    (nx_, ny_), = at([(10.6, 1.8)])
    Ell(nx_, ny_, 0.6 * k, 0.5 * k).draw(draw, fill=MK_FACE_DK)
    if gape > 0.3:
        mouth = Poly(at([(10.4, 3.4), (6.2, 3.6), (5.6, 4.6 + gape), (9.6, 4.8 + gape * 0.8)]))
        mouth.draw(draw, fill=MK_MOUTH)
        Poly(at([(10.0, 3.4), (6.6, 3.6), (6.8, 4.3), (9.8, 4.2)])).draw(draw, fill=(255, 250, 240))
        Poly(at([(9.4, 4.6 + gape * 0.8), (6.2, 4.4 + gape), (6.4, 3.9 + gape), (9.2, 4.0 + gape * 0.8)])).draw(draw, fill=(255, 250, 240))
    else:
        stroke(draw, at([(10.4, 3.6), (8.4, 4.4), (6.0, 3.4)]), 0.8, MK_MOUTH)
    _mk_snowcap(draw, *at([(1.6, -8.0)])[0], k=k, tilt=d * tilt + d * 6.0)
    return at


def _mk_face(draw, g, hx, hy, k, gape, look=0.0):
    """The face coming at the camera: a round head of fur, lobes round its edge, a pale ruff round a heart of red
    face, a heavy red brow drawn down to the middle over two dark eyes, a nose, a grin (teeth bared when `gape`), red
    ears in the fur, the snow on its crown. `look` lifts the eyes (watching the ball go up)."""
    for s in (-1, 1):
        ear = Poly(oval(hx + s * 9.2 * k, hy + 0.4 * k, 2.4 * k, 2.9 * k))
        mass(draw, ear, MK_FACE, sh=(0.6, 0.6), hi=None, lw=0.9, patches=[(Poly(oval(hx + s * 9.4 * k, hy + 0.6 * k, 1.1 * k, 1.6 * k)), MK_FACE_DK)])
    fur = [Ell(hx, hy, 9.0 * k, 8.4 * k)] + _puffs(hx, hy - 0.4 * k, 8.2 * k, 7.8 * k, 13, 2.6 * k, 180.0, 540.0)
    ruff = Poly(oval(hx, hy + 1.6 * k, 7.4 * k, 6.8 * k))
    mass(draw, fur, MK, sh=(2.0, 2.0), hi=(1.0, 1.0), gloss=(hx - 4.6 * k, hy - 5.0 * k, 2.6 * k, 1.2 * k),
         patches=[(ruff, MK_LT, shade(MK_LT, 0.9))])
    face = [Poly(oval(hx - 2.7 * k, hy + 0.4 * k, 3.4 * k, 3.6 * k)), Poly(oval(hx + 2.7 * k, hy + 0.4 * k, 3.4 * k, 3.6 * k)),
            Poly(oval(hx, hy + 3.4 * k, 4.0 * k, 3.6 * k))]
    mass(draw, face, MK_FACE, sh=(1.0, 1.0), hi=(0.6, 0.6), lw=1.1)
    for s in (-1, 1):
        bead(draw, hx + s * 2.5 * k, hy + (0.6 - look) * k, 1.3 * k, col=MK_EYE, ring=(255, 214, 150))
        brow(draw, hx + s * 5.8 * k, hy - (2.4 + look * 0.4) * k, hx + s * 0.6 * k, hy - 0.8 * k, 1.4 * k, 0.6 * k, MK_FACE_DK)
        Ell(hx + s * 0.7 * k, hy + 3.2 * k, 0.5 * k, 0.45 * k).draw(draw, fill=MK_FACE_DK)
    my = hy + 5.0 * k
    if gape > 0.3:
        Poly(oval(hx, my + 0.4 * k, 3.4 * k, (0.9 + gape * 0.6) * k)).draw(draw, fill=MK_MOUTH)
        Poly([(hx - 3.0 * k, my - 0.2 * k), (hx + 3.0 * k, my - 0.2 * k), (hx + 2.4 * k, my + 0.6 * k), (hx - 2.4 * k, my + 0.6 * k)]).draw(
            draw, fill=(255, 250, 240))
        Poly([(hx - 2.4 * k, my + (0.4 + gape * 0.9) * k), (hx + 2.4 * k, my + (0.4 + gape * 0.9) * k), (hx + 1.6 * k, my + (1.0 + gape * 0.9) * k),
              (hx - 1.6 * k, my + (1.0 + gape * 0.9) * k)]).draw(draw, fill=(255, 250, 240))
    else:
        stroke(draw, [(hx - 2.8 * k, my - 0.4 * k), (hx - 1.2 * k, my + 0.5 * k), (hx + 1.2 * k, my + 0.5 * k), (hx + 2.8 * k, my - 0.6 * k)], 0.8, MK_MOUTH)
    _mk_snowcap(draw, hx + 0.6 * k, hy - 8.0 * k, k)


def _monkey_side(draw, g, cx, base, d):
    """On three limbs in profile, its back round and its head as big as its body carried before the shoulder, its
    right arm (the near one, whichever way it faces) holding the ball up over its back; it bounds, the hind feet and
    the free hand by turns."""
    step = g.step
    lean = g.k(0.0, -1.0, -5.0, ready=-12.0, strike=12.0, walk=3.0 * step)
    rise = g.k(0.0, 0.3, -0.8, ready=0.6, strike=0.4, walk=(-1.6 if g.passing else 0.0))
    bx, by = cx - d * 5.4, base - 8.8 + rise
    at = frame_at(bx, by, d * lean, d)
    sw = step * 3.0

    def hind(near):
        (hx0, hy0), = at([(-4.0 + (0.0 if near else 1.6), -0.6)])
        s = sw if near else -sw
        if g.ready:
            s = -1.0
        if g.strike:
            s = -3.6 if near else -2.4
        fx = hx0 + d * (2.6 + s)
        lift = 1.6 if (g.passing and near) else 0.0
        fy = base - lift - (0.0 if near else 0.4)
        knee = ((hx0 + fx) / 2.0 + d * 3.8, (hy0 + fy) / 2.0 - 1.6)
        col = MK if near else MK_FAR
        mass(draw, [Limb([(hx0, hy0), knee, (fx, fy - 1.8)], [4.8, 3.4, 2.4], cap0=True)], col, sh=(1.2, 1.0), hi=None, lw=1.1)
        _mk_hand(draw, fx + d * 1.4, fy - 1.3, 3.4, 1.5, not near)

    def prop():
        (sx0, sy0), = at([(6.6, -7.6)])
        s = -sw
        if g.ready:
            s = 2.2
        if g.strike:
            s = -1.2
        fx = sx0 + d * (3.0 + s)
        lift = 1.4 if g.passing else 0.0
        fy = base - lift - 0.4
        el = ((sx0 + fx) / 2.0 - d * 0.8, (sy0 + fy) / 2.0)
        _mk_arm(draw, (sx0, sy0), el, (fx, fy - 1.6), True, w=(3.4, 2.8, 2.3))
        _mk_hand(draw, fx + d * 0.8, fy - 1.3, 2.8, 1.6, True)

    hind(False)
    prop()
    # the tail: a stub off its rump, flicking
    flick = g.k(0.0, 0.6, 1.2, ready=1.6, strike=-0.8, walk=step * 0.8)
    mass(draw, Poly(at(oval(-10.8, -5.4 - flick, 2.0, 2.6, -30.0 - flick * 10.0))), MK_DK, sh=None, hi=None, lw=1.0)
    breath = g.breath * 0.4
    body = [Poly(at(oval(0.0, -4.4, 9.4, 6.8 + breath, -14.0))), Poly(at(oval(-5.4, -2.4, 6.0, 6.0)))]
    body += _fluff(at, -0.6, -4.6, 9.4, 6.4, 7, 2.4, 160.0, 300.0)
    saddle = Poly(at([(-16.0, -20.0), (10.0, -20.0), (8.0, -9.6), (3.0, -8.0), (-3.0, -6.8), (-8.0, -4.8), (-16.0, -3.0)]))
    belly = Poly(at([(14.0, -4.0), (8.0, -3.0), (2.0, 0.6), (-3.0, 1.8), (-3.0, 12.0), (14.0, 12.0)]))
    (gx, gy), = at([(-3.0, -8.6)])
    mass(draw, body, MK, sh=(2.0, 2.0), hi=(1.0, 1.0), gloss=(gx, gy, 2.8, 1.2),
         patches=[(saddle, MK_DK, shade(MK_DK, 0.8)), (belly, MK_LT, shade(MK_LT, 0.9))])
    hind(True)
    tilt = g.k(0.0, 4.0, -14.0, ready=-6.0, strike=10.0, walk=-3.0 * step)
    (hx, hy), = at([(10.6, -12.2 + g.k(0.0, 0.6, -0.4, ready=0.6, strike=1.6))])
    (sx, sy), = at([(3.6, -8.6)])
    if g.ready:
        _mk_throw_arm(draw, g, sx, sy, d)
    _mk_head_side(draw, g, hx, hy, d, MK_K * g.k(1.0, strike=1.04), tilt - lean * 0.5, g.k(0.0, 0.0, 0.6, ready=1.4, strike=0.9))
    if not g.ready:
        hd = _mk_throw_arm(draw, g, sx, sy, d)
    if g.strike:
        burst(draw, hd[0] + d * 4.6, hd[1] + 0.4, 3.2, BALL, points=5, rot=10.0, rim=BALL_SH)


def _monkey_front(draw, g, cx, base):
    """Coming at the camera: the head is most of it, the round body squatting behind it, its left hand planted
    before it (the camera's right) and its right up beside its head with the ball (the camera's left)."""
    step = g.step
    sway = g.k(0.0, walk=step * 0.8, ready=1.4, strike=-1.4)
    rise = g.k(0.0, 0.3, -0.6, ready=0.6, strike=1.4, walk=(-1.6 if g.passing else 0.0))
    bx = cx + sway
    # the feet, squatting wide, the far haunches round behind them
    for s in (-1, 1):
        lift = 1.6 if (g.walking and step * s > 0) else 0.0
        mass(draw, Poly(oval(cx + s * 7.8, base - 6.6 + rise * 0.5 - lift, 5.0, 5.2)), MK_FAR, sh=(1.0, 1.0), hi=None, lw=1.1)
        _mk_hand(draw, cx + s * 9.2, base - 1.6 - lift, 3.6, 1.8)
    breath = g.breath * 0.4
    trunk = [Ell(bx, base - 12.0 + rise, 10.4, 8.0 + breath)] + _puffs(bx, base - 12.0 + rise, 10.6, 7.6, 7, 2.6, 190.0, 350.0)
    mass(draw, trunk, MK_DK, sh=(1.6, 1.6), hi=(0.8, 0.8))
    # its left hand planted before it, lifted on a stride
    lift = 1.4 if (g.walking and step < 0) else 0.0
    px = bx + 8.0 + g.k(0.0, ready=1.6, strike=-0.6)
    _mk_arm(draw, (bx + 6.4, base - 14.0 + rise), (px + 1.2, base - 8.0), (px, base - 3.0 - lift))
    _mk_hand(draw, px, base - 1.8 - lift, 3.0, 1.8)
    k = MK_K * g.k(1.0, strike=1.08)
    hx, hy = bx - g.k(0.0, ready=0.6, strike=-0.4), base - 19.6 + rise + g.k(0.0, 0.4, -0.6, ready=-0.4, strike=1.8)
    if g.strike:
        # the arm comes at the camera: the head first, then the hand thrown out beside it, open, the ball gone
        _mk_face(draw, g, hx, hy, k, 0.9)
        hd = _mk_throw_arm(draw, g, bx - 7.0, base - 14.6 + rise, 0, face=-1)
        burst(draw, hd[0] + 2.4, hd[1] - 3.6, 3.4, BALL, points=5, rot=-20.0, rim=BALL_SH)
        return
    if g.ready:
        # cocked back over its shoulder, behind the head
        _mk_throw_arm(draw, g, bx - 7.4, base - 14.0 + rise, 0, face=-1)
        _mk_face(draw, g, hx, hy, k, 1.4)
        return
    _mk_throw_arm(draw, g, bx - 7.4, base - 14.0 + rise, 0, face=-1)
    _mk_face(draw, g, hx, hy, k, g.k(0.0, 0.0, 0.6, ready=1.4), look=g.k(0.0, 0.4, 1.0))


def _monkey_back(draw, g, cx, base):
    """Going away: the back of its head, round, eared, the snow on its crown; a round back with the dark saddle down
    it, the stub of a tail off to one side; its right arm (the camera's right) up with the ball, its left down."""
    step = g.step
    sway = g.k(0.0, walk=step * 0.8, ready=-1.4, strike=1.0)
    rise = g.k(0.0, 0.3, -0.6, ready=0.6, strike=-0.6, walk=(-1.6 if g.passing else 0.0))
    bx = cx + sway
    hx, hy = bx, base - 20.6 + rise + g.k(0.0, 0.4, -0.6, ready=0.4, strike=-0.8)
    if g.strike:
        # the throw goes away up the screen, beyond the head
        _mk_throw_arm(draw, g, bx + 7.0, base - 15.0 + rise, 0, face=1)
    k = MK_K
    for s in (-1, 1):
        ear = Poly(oval(hx + s * 8.8 * k, hy + 0.6 * k, 2.2 * k, 2.6 * k))
        mass(draw, ear, MK_FACE, sh=(0.6, 0.6), hi=None, lw=0.9)
    head = [Ell(hx, hy, 8.8 * k, 8.2 * k)] + _puffs(hx, hy - 0.4 * k, 8.0 * k, 7.6 * k, 13, 2.6 * k, 180.0, 540.0)
    nape = Poly(oval(hx, hy + 5.4 * k, 4.6 * k, 3.4 * k))
    mass(draw, head, MK, sh=(2.0, 2.0), hi=(1.0, 1.0), gloss=(hx - 4.0 * k, hy - 4.6 * k, 2.6 * k, 1.2 * k), patches=[(nape, MK_DK, shade(MK_DK, 0.8))])
    _mk_snowcap(draw, hx - 0.4, hy - 7.8 * k, k)
    # its left hand down on the ground, its feet either side
    for s in (-1, 1):
        lift = 1.6 if (g.walking and step * s < 0) else 0.0
        _mk_hand(draw, cx + s * 9.0, base - 1.6 - lift, 3.6, 1.8)
    lift = 1.4 if (g.walking and step > 0) else 0.0
    _mk_arm(draw, (bx - 7.0, base - 15.0 + rise), (bx - 10.0, base - 9.0), (bx - 9.6, base - 3.2 - lift))
    _mk_hand(draw, bx - 9.6, base - 1.8 - lift, 3.0, 1.8)
    breath = g.breath * 0.4
    trunk = [Ell(bx, base - 11.4 + rise, 10.6, 8.4 + breath), Ell(bx - 6.6, base - 7.6 + rise, 5.8, 6.0), Ell(bx + 6.6, base - 7.6 + rise, 5.8, 6.0)]
    trunk += _puffs(bx, base - 11.0 + rise, 11.0, 8.0, 9, 2.6, 150.0, 390.0)
    saddle = Poly([(bx - 5.4, base - 26.0), (bx + 5.4, base - 26.0), (bx + 4.4, base - 18.6), (bx + 2.4, base - 15.4), (bx, base - 14.0),
                   (bx - 2.4, base - 15.4), (bx - 4.4, base - 18.6)])
    flick = g.k(0.0, 0.6, 1.2, ready=1.6, strike=-0.8, walk=step * 0.8)
    mass(draw, Poly(lock(bx - 9.6, base - 9.4 + rise, -4.8, -2.6 - flick, 2.0, 0.5)), MK, sh=(0.8, 0.8), hi=None, lw=1.0)
    mass(draw, trunk, MK, sh=(2.0, 2.0), hi=(1.0, 1.0), gloss=(bx - 6.0, base - 16.0 + rise, 2.6, 1.2))
    if not g.strike:
        _mk_throw_arm(draw, g, bx + 7.4, base - 15.0 + rise, 0, face=1)
    else:
        burst(draw, bx + 8.4, base - 37.4, 3.0, BALL, points=5, rot=-60.0, rim=BALL_SH)


def draw_mob_monkey(draw, ox, oy, direction, frame):
    d, back, base, cx, _ = _setup(ox, oy, direction, frame, bob=(0, 0, 0, 0))
    g = Gait(frame)
    if d:
        _monkey_side(draw, g, cx, base, d)
    elif back:
        _monkey_back(draw, g, cx, base)
    else:
        _monkey_front(draw, g, cx, base)


# ===================================================================
# SNOWMAN -- the snowfields' mob: three great balls of snow leaning forward, the head the biggest,
# coal-rimmed hollows for eyes with a cold light burning in them, a jagged coal grin, a carrot, arms
# of bare branches ending in twig claws, a battered hat with a sprig of holly and a red scarf
# ===================================================================

# It stands on white snow, so none of it is white: its snow is a pale blue a tone under the
# ground's, lit to near white only in a rim along the upper left, with a strong blue shadow and a
# dark blue line, each ball lined for itself so it reads as three. What carries it from a screen
# away is what is not snow: the dark hat, the red scarf, the coal, the carrot and the branches.
# The scenery's snowman is small, upright and friendly; this one fills its tile, leans at whoever
# it is after with its hat pulled down over a scowl, and has claws. Its eyes are the Yeti's cold
# lights; nothing else of it is the Yeti's. A chibi of a snowman (2026-12-10, `mob_kit`): its head
# the biggest of the three balls, the cold light in each eye burning with a halo, a wide grin of
# coal, a sprig of holly in its hatband. Standing, its grin widens and its eyes flare; it lurches
# from one stump of snow to the other; it throws both branches up over its head, its mouth open,
# and brings them down in a frosty swipe, its hat jumping.
SN = (182, 204, 240)
SN_LT = (240, 247, 255)
SN_SH = (122, 150, 212)
SN_LINE = Fixed(44, 62, 128)
COAL = (40, 36, 54)
COAL_LT = (96, 92, 124)
SN_EYE = (120, 232, 255)
CARROT = (255, 138, 40)
HAT = (62, 54, 82)
HAT_DK = (40, 34, 58)
HAT_BAND = (150, 50, 70)
HAT_PATCH = (122, 108, 146)
HOLLY = (54, 150, 84)
HOLLY_BERRY = (236, 40, 52)
SCARF = (226, 46, 56)
SCARF_DK = (164, 28, 56)
WOOD = (120, 82, 62)
FROST = (214, 244, 255)
FROST_RIM = (70, 120, 196)


def _sn_ball(draw, shapes, under=None, far=False, gloss=None):
    """One ball of it: pale blue, a lit rim, a wide blue shadow, its own dark blue line, and the shadow of whatever
    sits on it (`under`: that shape, moved down)."""
    mass(draw, shapes, SN_SH if far else SN, sh=(3.4, 3.0), hi=None if far else (1.6, 1.6), hi_tone=SN_LT, tone=shade(SN_SH, 0.9) if far else SN_SH,
         patches=[(under, SN_SH, shade(SN_SH, 0.9))] if under is not None else (), line_col=SN_LINE, lw=1.35, gloss=gloss)


def _sn_coal(draw, xy, r):
    x, y = xy
    Poly([(x - r, y - r * 0.2), (x - r * 0.4, y - r), (x + r * 0.6, y - r * 0.8), (x + r, y + r * 0.1), (x + r * 0.3, y + r), (x - r * 0.7, y + r * 0.7)]).draw(draw, fill=COAL)
    Poly([(x - r * 0.5, y - r * 0.5), (x + r * 0.2, y - r * 0.6), (x - r * 0.2, y - r * 0.05)]).draw(draw, fill=COAL_LT)


def _sn_eye(draw, socket, light, flare=1.0):
    """A hollow rimmed in coal, a cold light burning deep in it, its halo spilling out over the snow."""
    socket.draw(draw, fill=COAL)
    x, y = light
    glow(draw, x, y, 4.6 * flare, SN_EYE, strength=1.0, rings=3)
    Ell(x, y, 1.8 * flare, 1.55 * flare).draw(draw, fill=SN_EYE)
    Ell(x - 0.25, y - 0.2, 0.75 * flare, 0.7 * flare).draw(draw, fill=(255, 255, 255))


def _sn_grin(draw, pts, gape=0.0, r=1.5):
    """The mouth: lumps of coal along a curve; open (`gape`), a dark hollow under them with lumps along its lower
    edge too, a jagged maw."""
    if gape > 0.3:
        lower = [(x, y + gape * (1.0 - abs(i - (len(pts) - 1) / 2.0) / len(pts) * 1.4) * 2.2) for i, (x, y) in enumerate(pts)]
        Poly(pts + lower[::-1]).draw(draw, fill=(30, 26, 46))
        for i, xy in enumerate(lower[1:-1]):
            _sn_coal(draw, xy, r * 0.9)
    for i, (x, y) in enumerate(pts):
        _sn_coal(draw, (x, y + (0.5 if i % 2 else -0.5)), r)


def _sn_arm(draw, pts, claws, twig, far=False):
    """A bare branch through `pts`, a twig off it, and at its end three twig claws to `claws`."""
    shapes = [Limb(pts, [2.8, 2.4, 2.0], cap0=True), Limb(twig, [1.4, 0.5], cap=False)]
    shapes += [Limb([pts[-1], tip], [1.8, 0.5], cap=False) for tip in claws]
    mass(draw, shapes, shade(WOOD, 1.0) if far else WOOD, sh=(0.8, 0.8), hi=None if far else (0.6, 0.6), lw=0.9)


def _sn_tail(root, tip, w):
    """One hanging end of the scarf, from `root` to `tip`, `w` either side, its end notched."""
    dx, dy = tip[0] - root[0], tip[1] - root[1]
    ln = math.hypot(dx, dy) or 1.0
    tx, ty, nx, ny = dx / ln, dy / ln, -dy / ln * w, dx / ln * w
    return Poly([(root[0] + nx, root[1] + ny), (tip[0] + nx, tip[1] + ny), (tip[0] + nx * 0.4 - tx * 1.5, tip[1] + ny * 0.4 - ty * 1.5), tip,
                 (tip[0] - nx * 0.4 - tx * 1.5, tip[1] - ny * 0.4 - ty * 1.5), (tip[0] - nx, tip[1] - ny), (root[0] - nx, root[1] - ny)])


def _sn_hat(draw, at, patch=1, holly=1, k=1.12):
    """A battered top hat, the middle of its brim at the frame's origin (`at`): a crumpled crown with a band and a
    patch (on the side `patch` of the page; 0, turned away), a bent brim, and a sprig of holly stuck in its band (on the
    side `holly`; 0, none)."""
    def sc(pts):
        return Poly(at([(u * k, v * k) for (u, v) in pts]))
    mass(draw, sc([(-10.8, 0.4), (-8.0, -1.9), (0.0, -2.5), (8.0, -1.7), (11.0, 0.9), (7.0, 2.8), (0.0, 3.1), (-7.4, 2.4)]), HAT, sh=(0.8, 1.0),
         tone=HAT_DK, hi=None, lw=1.1)
    crown = sc([(-6.2, -0.4), (-6.8, -6.8), (-3.6, -8.4), (0.4, -7.0), (3.4, -8.6), (6.8, -6.4), (6.2, -0.4), (3.2, 0.8), (0.0, 1.1), (-3.2, 0.8)])
    band = sc([(-8.0, -3.4), (0.0, -2.4), (8.0, -3.4), (8.0, 2.0), (-8.0, 2.0)])
    mend = sc([(patch * 1.6, -6.2), (patch * 4.8, -6.6), (patch * 5.0, -4.2), (patch * 1.8, -3.8)])
    mass(draw, crown, HAT, sh=(1.6, 1.2), tone=HAT_DK, hi=(0.8, 0.8), hi_tone=lit(HAT, 1.4), lw=1.1,
         patches=[(band, HAT_BAND, shade(HAT_BAND, 0.8))] + ([(mend, HAT_PATCH, shade(HAT_PATCH, 0.8))] if patch else []))
    stroke(draw, at([(0.4 * k, -7.0 * k), (-0.2 * k, -4.6 * k)]), 0.6, HAT_DK)
    if holly:
        h = holly
        for (u, v, du, dv) in ((h * 4.2, -1.6, h * 4.4, -2.6), (h * 4.6, -1.0, h * 3.6, 1.8)):
            leaf = Poly(at(lock(u * k, v * k, du * k, dv * k, 1.4 * k, 0.5)))
            mass(draw, leaf, HOLLY, sh=(0.4, 0.4), hi=None, lw=0.8)
        for (u, v) in ((h * 3.6, -1.0), (h * 4.8, -0.2), (h * 3.4, 0.4)):
            (bx, by), = at([(u * k, v * k)])
            Ell(bx, by, 1.1 * k, 1.1 * k).draw(draw, fill=shade(HOLLY_BERRY, 1.4))
            Ell(bx - 0.1, by - 0.1, 0.85 * k, 0.85 * k).draw(draw, fill=HOLLY_BERRY)
            Ell(bx - 0.35 * k, by - 0.35 * k, 0.3 * k, 0.3 * k).draw(draw, fill=(255, 220, 220))


def _sn_feet(draw, g, cx, base, d=0, back=False):
    """Two stumps of snow it lurches on, the one it lifts a little off the ground."""
    step = g.step
    for s in (-1, 1):
        if d:
            lift = 1.4 if (g.walking and step * s > 0) else 0.0
            x = cx + d * (s * 4.6 + step * s * 2.6)
            _sn_ball(draw, Ell(x, base - 3.0 - lift, 6.4, 3.1), far=s < 0)
        else:
            lift = 1.6 if (g.walking and step * s < 0) else 0.0
            _sn_ball(draw, Ell(cx + s * 9.4 + step * 0.5, base - 3.0 - lift, 6.4, 3.1))


def _snowman_side(draw, g, cx, base, d):
    """Lurching in profile: each ball further forward than the one under it, the hat tipped over the brow, the carrot
    before it; standing both claws reach out under it, one over the other, the scarf's ends streaming behind. Ready,
    both branches go up behind its head; at the strike they come down before it in a frosty swipe."""
    step = g.step
    lean = g.k(9.0, 10.0, 7.0, ready=-4.0, strike=13.0, walk=10.0 + step * 3.5)
    bx = cx - d * g.k(6.4, ready=5.0, strike=9.6)
    hop = g.k(0.0, walk=(-1.2 if g.passing else 0.0))
    b = frame_at(bx, base + hop, d * lean, d)
    sw = step * 2.0
    # the far branch: behind the balls
    if g.ready:
        _sn_arm(draw, b([(0.0, -29.0), (-5.6, -39.0), (-9.6, -45.0)]), b([(-14.4, -47.0), (-11.4, -50.4), (-8.0, -49.8)]),
                b([(-5.6, -40.0), (-9.4, -38.6)]), far=True)
    elif g.strike:
        _sn_arm(draw, b([(5.4, -28.0), (13.0, -22.0), (17.6, -15.0)]), b([(21.4, -14.6), (20.2, -10.6), (16.4, -9.4)]), b([(13.0, -22.0), (15.6, -25.4)]),
                far=True)
    else:
        _sn_arm(draw, b([(6.0, -29.6), (13.6, -31.8 + sw * 0.5), (18.6, -29.8 + sw)]), b([(22.6, -31.6 + sw), (22.4, -27.4 + sw), (19.6, -25.0 + sw)]),
                b([(13.6, -31.8 + sw * 0.5), (15.6, -35.2 + sw * 0.5)]), far=True)
    _sn_feet(draw, g, bx + d * 2.0, base, d)
    breath = g.breath * 0.4
    low, mid = Poly(b(oval(0.0, -10.6, 16.0, 10.4 + breath))), Poly(b(oval(3.0, -24.4, 11.2, 8.0)))
    head = Poly(b(oval(6.4, -39.2, 12.8, 11.8)))
    (gx, gy), = b([(-6.0, -17.0)])
    _sn_ball(draw, low, Poly(b(oval(3.4, -22.4, 11.2, 8.0))), gloss=(gx, gy, 3.4, 1.4))
    _sn_ball(draw, mid, Poly(b(oval(7.4, -35.8, 12.8, 11.8))))
    for (u, v, r) in ((13.8, -24.6, 1.7), (14.6, -15.6, 1.9), (13.4, -7.6, 1.8)):
        _sn_coal(draw, b([(u, v)])[0], r)
    flap = g.k(0.0, 0.8, 1.6, ready=2.4, strike=-2.0, walk=step * 1.6)
    for (tip, w) in (((-11.6, -29.0 - flap), 2.1), ((-10.6, -24.2 + flap), 2.0)):
        mass(draw, _sn_tail(b([(-2.0, -31.6)])[0], b([tip])[0], w), SCARF, sh=(0.0, 1.0), tone=SCARF_DK, hi=None, lw=1.0)
    mass(draw, Poly(b(oval(5.6, -31.0, 11.0, 4.0))), SCARF, sh=(1.2, 1.4), tone=SCARF_DK, hi=(0.6, 0.6), lw=1.1)
    mass(draw, Poly(b(oval(-3.2, -32.0, 2.4, 2.3))), SCARF, sh=(0.6, 0.8), tone=SCARF_DK, hi=None, lw=1.0)
    _sn_ball(draw, head, gloss=b([(0.8, -45.0)])[0] + (3.2, 1.4))
    hu, hv = 6.8, -39.2
    flare = g.k(1.0, 1.15, 1.35, ready=1.3, strike=1.2)
    _sn_eye(draw, Poly(b([(hu + 1.2, hv - 6.2), (hu + 10.2, hv - 2.0), (hu + 9.8, hv + 1.6), (hu + 4.0, hv + 1.8), (hu + 0.8, hv - 1.8)])),
            b([(hu + 5.8, hv - 0.6)])[0], flare)
    gape = g.k(0.0, 0.0, 0.6, ready=1.6, strike=1.2)
    _sn_grin(draw, b([(hu + 9.6, hv + 4.6), (hu + 7.6, hv + 6.2), (hu + 5.2, hv + 7.2), (hu + 2.6, hv + 7.4), (hu + 0.0, hv + 6.6),
                      (hu - 2.0, hv + 5.0)]), gape, r=1.6)
    mass(draw, Poly(b([(hu + 9.0, hv + 0.6), (hu + 10.6, hv - 0.2), (hu + 16.0, hv + 4.0), (hu + 10.2, hv + 4.8), (hu + 8.8, hv + 3.6)])), CARROT,
         sh=(0.0, 1.2), hi=None, lw=1.0)
    for v in (1.2, 2.6):
        stroke(draw, b([(hu + 11.4, hv + v), (hu + 12.6, hv + v + 0.4)]), 0.45, shade(CARROT, 2.0))
    jump = g.k(0.0, 0.0, -0.8, ready=-0.4, strike=-1.6)
    hat = frame_at(*b([(7.0, -47.4 + jump)])[0], ang=d * (lean * 0.3 + g.k(7.0, ready=-4.0, strike=14.0)), d=d)
    _sn_hat(draw, hat, patch=1 if d < 0 else 0, holly=-1 if d > 0 else 1, k=1.0)
    # the near branch
    if g.ready:
        _sn_arm(draw, b([(-1.0, -28.0), (-4.0, -39.0), (-6.4, -46.6)]), b([(-11.0, -49.6), (-7.6, -52.4), (-4.2, -51.4)]),
                b([(-4.0, -40.0), (-8.0, -39.0)]))
    elif g.strike:
        (ax, ay), = b([(12.0, -21.0)])
        slash(draw, ax, ay, 11.6, -80.0 if d > 0 else -100.0, 60.0 if d > 0 else 120.0, FROST, width=4.2, rim=FROST_RIM)
        _sn_arm(draw, b([(2.6, -27.4), (12.6, -22.4), (19.4, -14.6)]), b([(23.8, -14.8), (23.2, -10.6), (19.8, -8.8)]), b([(12.6, -22.4), (15.0, -26.0)]))
        dust(draw, *b([(20.0, -3.0)])[0], k=0.5, col=FROST, rim=FROST_RIM)
    else:
        _sn_arm(draw, b([(2.6, -27.4), (10.0, -23.2 - sw * 0.5), (15.6, -24.4 - sw)]), b([(20.0, -26.8 - sw), (20.2, -22.6 - sw), (17.4, -19.8 - sw)]),
                b([(10.0, -23.2 - sw * 0.5), (11.8, -19.6 - sw * 0.5)]))


def _snowman_front(draw, g, cx, base, back):
    """Head-on and from behind: as wide and tall as its tile, rocking from one stump of snow to the other, its elbows up
    and its claws hanging either side, going up and down in turn. Head-on it is the scowl under the hat's brim, the
    burning eyes, the carrot, the coal grin, the scarf's ends and the coal down its front; from behind, the hat's patch
    and the scarf's ends down its back. Ready, both branches go up over its head; at the strike they come down before it,
    a frosty swipe either side."""
    step = g.step
    rock = g.k(0.0, -1.0, 1.4, ready=0.0, strike=0.0, walk=step * 2.6)
    sink = g.k(0.0, 0.0, -0.4, ready=-1.0, strike=1.6, walk=(-1.2 if g.passing else 0.0))
    p = frame_at(cx + step * 0.7, base + sink, rock, 1)

    def arms(s):
        up = -step * s * 2.2
        if g.ready:
            _sn_arm(draw, p([(s * 11.0, -30.0), (s * 15.6, -39.6), (s * 15.4, -47.6)]),
                    p([(s * 18.8, -51.4), (s * 15.2, -53.6), (s * 12.0, -51.4)]), p([(s * 15.6, -39.6), (s * 19.4, -41.6)]))
        elif g.strike:
            _sn_arm(draw, p([(s * 11.0, -28.0), (s * 15.4, -19.6), (s * 11.6, -11.6)]),
                    p([(s * 13.4, -6.6), (s * 9.6, -5.4), (s * 6.8, -7.6)]), p([(s * 15.4, -19.6), (s * 19.0, -21.4)]))
        else:
            lift = g.k(0.0, 1.0, 2.4)
            _sn_arm(draw, p([(s * 11.6, -29.0), (s * 18.6, -34.6 + up * 0.5 - lift), (s * 21.0, -27.6 + up - lift)]),
                    p([(s * 22.4, -21.6 + up - lift), (s * 19.4, -21.2 + up - lift), (s * 17.2, -23.6 + up - lift)]),
                    p([(s * 18.6, -34.6 + up * 0.5 - lift), (s * 21.0, -38.6 + up * 0.5 - lift)]))

    if not g.strike or back:
        for s in (-1, 1):
            arms(s)
    breath = g.breath * 0.4
    low, mid, head = Poly(p(oval(0.0, -10.6, 17.6, 10.6 + breath))), Poly(p(oval(0.0, -24.4, 12.0, 8.0))), Poly(p(oval(0.0, -39.2, 13.2, 11.8)))
    _sn_ball(draw, low, Poly(p(oval(0.6, -22.4, 12.0, 8.0))), gloss=p([(-8.6, -15.4)])[0] + (3.6, 1.4))
    _sn_feet(draw, g, cx, base, 0, back)
    _sn_ball(draw, mid, Poly(p(oval(0.5, -35.8, 13.2, 11.8))))
    flap = g.k(0.0, 0.8, 1.6, ready=2.0, strike=-1.6, walk=step * 1.2)
    jump = g.k(0.0, 0.0, -0.8, ready=-0.4, strike=-1.6)
    if back:
        _sn_ball(draw, head, gloss=p([(-5.4, -45.4)])[0] + (3.2, 1.4))
        mass(draw, Poly(p(oval(0.0, -30.8, 12.6, 3.8))), SCARF, sh=(1.2, 1.4), tone=SCARF_DK, hi=(0.6, 0.6), lw=1.1)
        for (tip, w) in (((-4.4 + flap, -16.8), 2.2), ((2.8 + flap * 0.6, -19.4), 2.1)):
            mass(draw, _sn_tail(p([(-0.4, -30.4)])[0], p([tip])[0], w), SCARF, sh=(1.0, 0.0), tone=SCARF_DK, hi=None, lw=1.0)
        mass(draw, Poly(p([(-2.6, -32.2), (1.6, -32.4), (2.2, -29.0), (-2.2, -28.6)])), SCARF, sh=(0.6, 0.8), tone=SCARF_DK, hi=None, lw=1.0)
        _sn_hat(draw, frame_at(*p([(-0.5, -48.4 + jump)])[0], ang=-7.0 + g.k(0.0, ready=4.0, strike=-6.0), d=1), patch=-1, holly=1, k=0.98)
        if g.strike:
            for s in (-1, 1):
                burst(draw, cx + s * 15.0, base - 40.0, 3.0, FROST, points=5, rot=-90.0 + s * 30.0, rim=FROST_RIM)
        return
    for (v, r) in ((-21.8, 1.7), (-13.4, 2.0), (-6.4, 1.9)):
        _sn_coal(draw, p([(0.0, v)])[0], r)
    mass(draw, Poly(p(oval(0.0, -29.4, 13.4, 4.4))), SCARF, sh=(1.2, 1.4), tone=SCARF_DK, hi=(0.6, 0.6), lw=1.1)
    for (tip, w) in (((12.4 + flap, -16.4), 2.2), ((8.0 + flap * 0.6, -18.4), 2.1)):
        mass(draw, _sn_tail(p([(9.0, -28.2)])[0], p([tip])[0], w), SCARF, sh=(1.0, 0.0), tone=SCARF_DK, hi=None, lw=1.0)
    mass(draw, Poly(p([(6.6, -30.0), (11.0, -29.8), (11.4, -26.4), (7.0, -26.0)])), SCARF, sh=(0.6, 0.8), tone=SCARF_DK, hi=None, lw=1.0)
    _sn_ball(draw, head, gloss=p([(-5.6, -45.6)])[0] + (3.2, 1.4))
    hv = -38.8
    flare = g.k(1.0, 1.15, 1.35, ready=1.3, strike=1.2)
    for s in (-1, 1):
        _sn_eye(draw, Poly(p([(s * 1.4, hv - 2.8), (s * 8.8, hv - 7.0), (s * 9.8, hv - 2.0), (s * 5.6, hv + 1.0), (s * 2.0, hv - 0.2)])),
                p([(s * 5.4, hv - 1.8)])[0], flare)
    gape = g.k(0.0, 0.0, 0.6, ready=1.6, strike=1.2)
    _sn_grin(draw, p([(u, hv + 5.6 + (abs(u) / 8.0) ** 1.6 * -2.6 + 2.4) for u in (-8.0, -4.8, -1.6, 1.6, 4.8, 8.0)]), gape)
    mass(draw, Poly(p([(-2.4, hv + 0.8), (-1.6, hv - 0.8), (1.6, hv - 0.8), (2.4, hv + 0.8), (0.6, hv + 5.0)])), CARROT, sh=(0.9, 0.3), hi=None, lw=1.0)
    _sn_hat(draw, frame_at(*p([(0.5, -48.4 + jump)])[0], ang=7.0 + g.k(0.0, ready=-4.0, strike=8.0), d=1), patch=1, holly=-1, k=0.98)
    if g.strike:
        for s in (-1, 1):
            arms(s)
            burst(draw, cx + s * 13.0, base - 7.0, 3.2, FROST, points=5, rot=90.0 + s * 30.0, rim=FROST_RIM)
        dust(draw, cx, base - 3.0, k=0.6, col=FROST, rim=FROST_RIM, spread=1.3)


def draw_mob_snowman(draw, ox, oy, direction, frame):
    d, back, base, cx, _ = _setup(ox, oy, direction, frame, bob=(0, 0, 0, 0))
    g = Gait(frame)
    if d:
        _snowman_side(draw, g, cx, base, d)
    else:
        _snowman_front(draw, g, cx, base, back)


MOB_TUNDRA_DRAW_FUNCTIONS = {
    'mob_penguin': draw_mob_penguin,
    'mob_ram': draw_mob_ram,
    'mob_monkey': draw_mob_monkey,
    'mob_snowman': draw_mob_snowman,
}


def main():
    for name, draw_func in MOB_TUNDRA_DRAW_FUNCTIONS.items():
        generate_character(name, draw_func=draw_func)


if __name__ == "__main__":
    main()
