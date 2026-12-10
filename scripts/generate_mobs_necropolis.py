#!/usr/bin/env python3
"""The mobs of the Necropolis's sub-areas (design/mmo.md, *Mobs*): one for each of its lands besides the
zone's first, which is in generate_mobs_north.py, _middle.py or _south.py.

A mob is a character nobody plays (common/model/roster/Mobs.scala): it has a sheet as every
character has, four facings by four frames, drawn with the same kit and held to the same rules
(scripts/SPRITES.md), and is read at a glance as a creature of its ground and not as a player.

Four here, the Shambler's neighbours (generate_mobs_middle.py), each made to hold on the graveyard's
grey-green grass by moonlight, a mid tone on which pale things and saturated things stand and
grey-green ones are gone:

- the Giant Bat, of the dead wood, quick and light: a ball of plum-dark fur in the air over its
  shadow, great ears pink inside, red eyes under a scowl, a pink snout, two fangs, wings of magenta
  membrane between dark fingers that are up in one stride frame and down in the other, one torn;
- the Skeleton, of the burial fields, quick and light: hunched, a big cracked skull thrust forward
  with its jaw hanging and a cold light in each socket, a cage of ribs, arms held up ahead of it
  ending in claws of finger bone, bow legs, a scrap of plum shroud at its hips. Bone white; no
  crown, cape or weapon (those are the Skeleton King's);
- the Wisp, of the fen, quick and light: a little ghost of pale blue-green fire in the air over its
  shadow, a round head with a crest of flame, a hem of flame tongues, stubby arms, two dark hollows
  for eyes and a crooked little mouth, a hot heart, a few sparks;
- the Gargoyle, of the broken town, slow and heavy: a stone gargoyle that has climbed down,
  crouched on its knuckles, as wide and tall as its tile: a big horned head with a heavy brow and a
  fanged underbite, bat wings half open on its back, a short tail; blue-violet granite, cracked,
  patched with yellow lichen, two amber lights for eyes and the same light in a crack down its chest.

Each lays its poses out itself (`mob_kit`: SPRITES.md, *A mob's own poses*). None has the roster's big
eye (`ms_eye`): two small red eyes, a cold light in a socket, two dark hollows in a flame, two amber
lights under a brow.

    python3 scripts/generate_mobs_necropolis.py      # -> sprites/mob_*.png for these (run from the repo's root)
    python3 scripts/generate_mobs.py            # every mob
"""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from sprite_base import (
    CLEAR, Ell, Limb, Poly, arc_pts, bez as _bez, burst, cel, creature_setup as _setup, flare, generate_character, glow, ink,
    lit, mix, shade, slash, stroke,
)
from mob_kit import Gait, brow, dust, fang, frame_at, lock, mass, oval, snap, spline

STILL = (0, 0, 0, 0)     # no bob of the setup's own: a mob that lays its poses out moves itself


# ===================================================================
# GIANT BAT -- the dead wood's mob: a ball of plum-dark fur in the air, great ears, red eyes under a scowl,
# a pink snout, two fangs, wings of magenta membrane between dark fingers, one of them torn
# ===================================================================

# Quick and light, five to a camp, and a flier as the Scrap Drone is one: it hangs a dozen units over where
# its shadow falls and never strides, its wings level at a stand, up in one stride frame and down in the
# other, the body sinking under the upstroke and lifted by the downstroke. The fur is the darkest thing in the
# graveyard and the membranes a magenta nothing there has, so the wing's shape (an arm, a wrist, three fingers,
# a scalloped edge) is read off the grey-green grass and the dead wood's snow at any size; the ears' pink and
# the eyes' red are its two hot points. A chibi of a bat (2026-12-10, `mob_kit`): the ball of it a size up and
# fluffy at its edge, ears as tall as its head, a leaf of a pink snout, red eyes under brows drawn down to it,
# two fangs over its lip, a pale ruff on its chest, little clawed feet tucked under, and **a ragged hole torn in
# its left wing**. Standing it flutters and then licks its fangs; it rears back with its wings flung up and its
# mouth wide, and dives at its aim, wings swept back, jaws snapping.
BAT = (106, 60, 132)
BAT_DK = (58, 32, 82)
BAT_LT = (150, 100, 176)
BAT_RUFF = (176, 124, 192)
BAT_WING = (214, 108, 206)
BAT_WING_SH = (166, 70, 170)
BAT_WING_FAR = (160, 76, 160)
BAT_EAR = (250, 160, 202)
BAT_EYE = (255, 60, 52)
BAT_LID = (34, 16, 48)
BAT_NOSE = (240, 136, 176)
BAT_MOUTH = (96, 22, 54)
BAT_TONGUE = (255, 120, 150)
BAT_K = 1.24
BAT_WING_K = 1.12


# A wing by how far through the beat it is, from its shoulder, out to the side and down the page: the wrist,
# the three fingers' tips (the leading one first) and where the membrane comes back to the body.
_BW = {
    "level": ((8.6, -7.6), (19.4, -4.8), (18.4, 4.4), (11.0, 7.6), (0.0, 5.6)),
    "up": ((7.6, -13.4), (16.6, -19.0), (19.2, -8.6), (13.0, 0.2), (0.0, 4.8)),
    "down": ((9.0, -2.2), (18.4, 7.2), (12.8, 12.4), (5.4, 11.2), (0.0, 6.2)),
    "flung": ((6.4, -14.6), (12.6, -21.0), (19.0, -14.8), (17.4, -4.6), (0.4, 3.6)),
    "swept": ((7.4, -9.6), (11.6, -15.4), (16.2, -9.6), (13.4, -2.6), (0.4, 3.4)),
}
# The same in profile, seen from its root: over the back, and behind.
_BW_SIDE = {
    "level": ((6.0, -6.4), (16.4, -9.0), (18.0, -1.2), (12.0, 4.4), (2.0, 4.4)),
    "up": ((3.4, -11.4), (9.0, -19.6), (15.6, -12.4), (13.0, -3.2), (2.4, 3.8)),
    "down": ((6.4, -1.6), (15.6, 5.6), (10.6, 11.2), (4.6, 10.4), (-0.4, 5.0)),
    "flung": ((2.0, -12.0), (5.0, -20.6), (13.0, -17.0), (13.6, -6.4), (2.6, 3.6)),
    "swept": ((6.4, -6.0), (15.0, -6.6), (19.4, -0.4), (12.8, 3.8), (2.6, 3.6)),
}


def _bat_wing_pts(table, beat):
    """The wing's five points for `beat`: a name, or a number through the beat (1 up, 0 level, -1 down)."""
    if isinstance(beat, str):
        return table[beat]
    a, b, t = ("level", "up", beat) if beat >= 0 else ("level", "down", -beat)
    return tuple((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t) for p, q in zip(table[a], table[b]))


def _bat_wing(draw, sx, sy, s, beat, table=_BW, far=False, torn=False, k=BAT_WING_K):
    """One wing from its shoulder at (sx, sy), out to the side `s`: the membrane, scalloped between the
    fingers' tips, then the fingers and the arm over it, dark, and a thumb's claw at the wrist; `torn`, a ragged
    hole through it between the second and third fingers. The far wing of a profile is its membrane and its arm
    alone, a tone down: with its fingers too, the two wings' bones were one tangle."""
    w, t1, t2, t3, r = [(sx + s * u * k, sy + v * k) for (u, v) in _bat_wing_pts(table, beat)]

    def scallop(a, b):
        mx, my = (a[0] + b[0]) * 0.5, (a[1] + b[1]) * 0.5
        return _bez(a, (mx + (w[0] - mx) * 0.4, my + (w[1] - my) * 0.4), b, 6)

    memb = Poly([(sx, sy), w, t1] + scallop(t1, t2)[1:] + scallop(t2, t3)[1:] + scallop(t3, r)[1:])
    layer = draw.sub()
    if far:
        mass(layer, memb, BAT_WING_FAR, sh=(1.0, 1.0), hi=None, lw=1.0, tone=shade(BAT_WING_FAR, 0.9), line_col=ink(BAT_WING))
        draw.merge(layer)
        return
    mass(layer, memb, BAT_WING, sh=(1.6, 1.6), hi=(0.9, 0.9), tone=BAT_WING_SH, hi_tone=lit(BAT_WING, 0.6), lw=1.1, line_col=ink(BAT_WING))
    for tip in (t2, t3):
        stroke(layer, [w, (w[0] + (tip[0] - w[0]) * 0.96, w[1] + (tip[1] - w[1]) * 0.96)], 1.4, BAT_DK)
    if torn:
        hx, hy = (w[0] * 0.3 + t2[0] * 0.35 + t3[0] * 0.35), (w[1] * 0.3 + t2[1] * 0.35 + t3[1] * 0.35)
        hole = [(hx + 2.4 * math.cos(math.radians(a)) * (1.0 if i % 2 else 0.62), hy + 2.0 * math.sin(math.radians(a)) * (1.0 if i % 2 else 0.62))
                for i, a in enumerate(range(0, 360, 40))]
        Poly([(hx + (x - hx) * 1.45, hy + (y - hy) * 1.45) for (x, y) in hole]).draw(layer, fill=ink(BAT_WING))
        Poly(hole).draw(layer, fill=CLEAR)
    tw = (w[0] - s * 0.3, w[1] + 0.3)
    fang(layer, tw[0], tw[1], s * 0.8, -3.6, 1.0, BAT_DK)
    mass(layer, Limb([(sx, sy), w, t1], [2.0, 1.5, 0.6]), BAT_DK, sh=None, hi=None, lw=0.5)
    draw.merge(layer)


def _bat_eye(draw, x, y, s, k=1.0, squint=0.0):
    """A small red eye under a dark brow drawn down toward the snout (`s`: the snout's side): not the
    roster's."""
    Ell(x, y, 2.4 * k, 2.3 * k).draw(draw, fill=BAT_LID)
    Ell(x, y + 0.15 * k, 1.7 * k, 1.7 * k * (1.0 - squint * 0.4)).draw(draw, fill=BAT_EYE)
    Ell(x - 0.55 * k, y - 0.45 * k, 0.65 * k, 0.65 * k).draw(draw, fill=(255, 230, 220))
    brow(draw, x - s * 2.8 * k, y - (2.6 + squint * 0.4) * k, x + s * 2.4 * k, y - (0.6 - squint * 0.6) * k, 1.0 * k, 0.4 * k, BAT_LID)


def _bat_ear(draw, root_in, tip, root_out, inner=True, far=False):
    """A great pointed ear: dark fur, pink inside."""
    col = shade(BAT, 0.8) if far else BAT
    mid = ((root_in[0] + root_out[0]) * 0.5, (root_in[1] + root_out[1]) * 0.5)
    shape = Poly(_tongue(mid, tip, math.hypot(root_in[0] - root_out[0], root_in[1] - root_out[1]) * 0.5, 0.25))
    patches = []
    if inner:
        mx, my = (root_in[0] + root_out[0]) * 0.5, (root_in[1] + root_out[1]) * 0.5

        def inset(p, t):
            return (mx + (p[0] - mx) * t, my + (p[1] - my) * t)

        patches = [(Poly([inset(root_in, 0.5), (mx + (tip[0] - mx) * 0.74, my + (tip[1] - my) * 0.74), inset(root_out, 0.5)]),
                    shade(BAT_EAR, 1.0) if far else BAT_EAR, shade(BAT_EAR, 1.2))]
    mass(draw, shape, col, sh=(1.0, 1.0), hi=(0.6, 0.6), lw=1.1, tone=BAT_DK, hi_tone=BAT_LT, patches=patches)


def _bat_fur(cx, cy, rx, ry, d=0, back=False):
    """The ball of it: an oval with locks of fur round its edge (fluffier along its underside), as shapes."""
    shapes = [Ell(cx, cy, rx, ry)]
    for a in range(20, 170, 30):
        ang = math.radians(a)
        x, y = cx + rx * 0.92 * math.cos(ang), cy + ry * 0.92 * math.sin(ang)
        shapes.append(Poly(lock(x, y, math.cos(ang) * 2.6, math.sin(ang) * 2.8, 1.8, 0.3)))
    for a in (-30, 205):
        ang = math.radians(a)
        x, y = cx + rx * 0.95 * math.cos(ang), cy + ry * 0.95 * math.sin(ang)
        shapes.append(Poly(lock(x, y, math.cos(ang) * 2.0, math.sin(ang) * 2.0, 1.6, 0.3)))
    return shapes


def _bat_feet(draw, x, y, s=0, d=0, far=False):
    """A little clawed foot tucked under it."""
    col = shade(BAT_DK, 0.6) if far else BAT_DK
    mass(draw, Limb([(x, y), (x + d * 1.4 + s * 0.6, y + 2.6)], [1.3, 1.0]), col, sh=None, hi=None, lw=0.5)
    for u in (-0.9, 0.9):
        fang(draw, x + d * 1.4 + s * 0.6 + u * 0.8, y + 2.6, u * 0.5 + d * 0.6, 1.4, 0.5, (236, 224, 236))


def _bat_mouth(draw, x, y, k, gape, s=0, d=0, tongue=0.0):
    """The mouth under the snout: shut, a dark line with two fangs over the lip; open (`gape`), a dark mouth,
    pink inside, the two fangs over it and two small ones under; `tongue` licking out."""
    if gape > 0.3:
        if d:
            Poly([(x - d * 2.2 * k, y - 0.4 * k), (x + d * 3.2 * k, y - 0.6 * k), (x + d * 2.6 * k, y + gape * 1.2 * k), (x - d * 1.6 * k, y + gape * 0.8 * k)]).draw(
                draw, fill=BAT_MOUTH)
            Ell(x + d * 0.4 * k, y + gape * 0.7 * k, 1.6 * k, 0.7 * k).draw(draw, fill=BAT_TONGUE)
            fang(draw, x + d * 2.2 * k, y - 0.4 * k, 0.0, 2.2 * k, 0.75 * k)
            fang(draw, x + d * 0.4 * k, y - 0.4 * k, 0.0, 1.6 * k, 0.6 * k)
            fang(draw, x + d * 1.6 * k, y + gape * 1.0 * k, 0.0, -1.3 * k, 0.5 * k)
            return
        Poly(oval(x, y + gape * 0.5 * k, 3.2 * k, (0.8 + gape * 0.55) * k)).draw(draw, fill=BAT_MOUTH)
        Ell(x, y + gape * 0.85 * k, 1.9 * k, 0.8 * k).draw(draw, fill=BAT_TONGUE)
        for u in (-1, 1):
            fang(draw, x + u * 1.6 * k, y - 0.3 * k, 0.0, 2.4 * k, 0.8 * k)
            fang(draw, x + u * 1.4 * k, y + gape * 1.05 * k, 0.0, -1.4 * k, 0.55 * k)
        return
    if d:
        stroke(draw, [(x - d * 1.8 * k, y - 0.2 * k), (x + d * 2.6 * k, y - 0.2 * k)], 0.7 * k, BAT_LID)
        if tongue:
            Poly(spline([(x + d * 1.4 * k, y), (x + d * 3.4 * k, y + 0.4 * k), (x + d * 3.6 * k, y + 1.8 * k), (x + d * 2.0 * k, y + 1.4 * k)], n=3)).draw(
                draw, fill=BAT_TONGUE)
        fang(draw, x + d * 2.0 * k, y, 0.0, 2.2 * k, 0.75 * k)
        return
    stroke(draw, [(x - 2.6 * k, y - 0.6 * k), (x - 1.2 * k, y), (x, y - 0.3 * k), (x + 1.2 * k, y), (x + 2.6 * k, y - 0.6 * k)], 0.7 * k, BAT_LID)
    if tongue:
        Poly(spline([(x + 0.2 * k, y), (x + 2.2 * k, y + 0.2 * k), (x + 2.6 * k, y + 1.8 * k), (x + 1.0 * k, y + 1.6 * k)], n=3)).draw(draw, fill=BAT_TONGUE)
    for u in (-1, 1):
        fang(draw, x + u * 1.4 * k, y - 0.1 * k, 0.0, 2.3 * k, 0.8 * k)


def draw_mob_bat(draw, ox, oy, direction, frame):
    d, back, base, cx, _ = _setup(ox, oy, direction, frame, bob=STILL)
    g = Gait(frame)
    step = g.step
    k = BAT_K
    beat = g.k(0.0, 0.35, 0.6, walk=step)
    if g.ready:
        beat = "flung"
    elif g.strike:
        beat = "swept"
    by = base - 23.6 + g.k(0.0, -0.4, -0.8, ready=-1.4, strike=2.2, walk=step * 1.6)
    gape = g.k(0.0, 0.0, 0.0, ready=2.6, strike=3.4)
    tongue = 1.0 if g.idle and g.t == 2 else 0.0
    squint = g.k(0.0, ready=0.8, strike=0.6)
    if d:
        # in profile: the head ahead with its snout, one eye and its fangs, both ears up; the near wing beats from
        # the middle of its back, over it or under it, and the far one shows ahead of it; the feet trail
        tilt = g.k(0.0, ready=-14.0, strike=20.0, walk=4.0)
        x = cx + d * 3.0 + d * g.k(0.0, ready=-2.0, strike=3.0)
        at = frame_at(x, by, d * tilt, d, k)
        far_beat = beat if isinstance(beat, str) else max(0.0, beat)
        (wx, wy), = at([(-0.6, -4.0)])
        _bat_wing(draw, wx, wy, -d, far_beat, _BW_SIDE, far=True)
        ear_back = g.k(0.0, ready=4.0, strike=6.0)
        for (u, v) in ((-6.0, 6.8), (-3.6, 7.6)):
            (fx, fy), = at([(u, v)])
            _bat_feet(draw, fx, fy, d=-d, far=u < -5)
        body = [Poly(at(s.pts)) for s in _bat_fur(0.0, 0.0, 8.4, 7.8)]
        body.append(Poly(at(oval(5.0, 0.4, 5.2, 4.6))))
        body += [Poly(at(lock(-1.0, -7.4, -1.6, -3.0, 1.5, 0.3))), Poly(at(lock(-3.6, -6.6, -2.6, -2.2, 1.4, 0.3)))]
        ruff = Poly(at([(9.6, 2.6), (3.0, 3.0), (-1.4, 4.6), (-3.4, 10.0), (9.6, 10.0)]))
        mass(draw, body, BAT, sh=(2.0, 2.0), hi=(1.1, 1.1), tone=BAT_DK, hi_tone=BAT_LT, line_col=ink(BAT),
             patches=[(ruff, BAT_RUFF, shade(BAT_RUFF, 0.9))])
        (nx, ny), = at([(9.6, 0.2)])
        mass(draw, Poly(oval(nx, ny, 1.9 * k, 1.6 * k)), BAT_NOSE, sh=(0.5, 0.5), hi=None, lw=0.7)
        Ell(nx + d * 0.6, ny + 0.1, 0.45, 0.6).draw(draw, fill=BAT_MOUTH)
        (mx, my), = at([(6.6, 3.2)])
        _bat_mouth(draw, mx, my, k * 0.9, gape, d=d, tongue=tongue)
        (ex2, ey2), = at([(4.4, -1.6)])
        _bat_eye(draw, ex2, ey2, d, k * 1.1, squint)
        (ex, ey), = at([(0.4, -5.4)])
        _bat_ear(draw, (ex + d * 3.6, ey + 0.8), at([(0.4 - ear_back, -16.4 + ear_back * 0.6)])[0], (ex - d * 4.0, ey + 1.6))
        (wx, wy), = at([(-4.8, -1.6)])
        _bat_wing(draw, wx, wy, -d, beat, _BW_SIDE, torn=d < 0)
        if g.strike:
            (sx, sy), = at([(11.4, 5.0)])
            snap(draw, sx, sy, d * 20.0 if d > 0 else 160.0, 2.8, rim=BAT_MOUTH)
        return
    near = g.k(1.0, ready=1.0, strike=1.14)
    kk = k * near
    m = -1.0 if back else 1.0
    torn_side = -m          # its left wing: the camera's right head-on, the camera's left from behind
    for s in (-1, 1):
        _bat_wing(draw, cx + s * 5.0 * kk, by - 1.6, s, beat, _BW, torn=(s == -torn_side), k=kk * 0.75)
    ear_out = g.k(0.0, 0.0, 0.0, ready=3.0, strike=4.0)
    for s in (-1, 1):
        _bat_feet(draw, cx + s * 2.6, by + 7.8 * kk, s=s)
        _bat_ear(draw, (cx + s * 1.4 * kk, by - 6.6 * kk), (cx + s * (8.2 + ear_out) * kk, by - (17.6 - ear_out * 0.8) * kk),
                 (cx + s * 8.0 * kk, by - 2.4 * kk), inner=not back)
    body = _bat_fur(cx, by, 8.8 * kk, 8.2 * kk, back=back)
    body += [Poly(lock(cx - 1.4, by - 7.6 * kk, -0.8, -3.0, 1.6, 0.3)), Poly(lock(cx + 1.4, by - 7.6 * kk, 1.0, -2.6, 1.6, 0.3))]
    if back:
        spine = Poly([(cx - 2.8, by - 11.0), (cx + 2.8, by - 11.0), (cx + 2.0, by + 1.0), (cx, by + 9.0), (cx - 2.0, by + 1.0)])
        mass(draw, body, BAT, sh=(2.0, 2.0), hi=(1.1, 1.1), tone=BAT_DK, hi_tone=BAT_LT, line_col=ink(BAT), patches=[(spine, BAT_DK, BAT_DK)])
        if g.strike:
            snap(draw, cx + 8.0, by - 12.0, -60.0, 2.6, rim=BAT_MOUTH)
        return
    ruff = Poly(arc_pts(cx, by + 3.0 * kk, 5.6 * kk, 3.0 * kk, 180, 360, 10) + [(cx + 9.4 * kk, by + 12.0 * kk), (cx - 9.4 * kk, by + 12.0 * kk)])
    mass(draw, body, BAT, sh=(2.0, 2.0), hi=(1.1, 1.1), tone=BAT_DK, hi_tone=BAT_LT, line_col=ink(BAT),
         patches=[(ruff, BAT_RUFF, shade(BAT_RUFF, 0.9))])
    for s in (-1, 1):
        _bat_eye(draw, cx + s * 3.8 * kk, by - 1.8 * kk, -s, 1.15 * kk, squint)
    _bat_mouth(draw, cx, by + 3.8 * kk, kk, gape, tongue=tongue)
    # a leaf of a snout: a pink pig's nose, two nostrils
    mass(draw, Poly(oval(cx, by + 1.0 * kk, 2.2 * kk, 1.7 * kk)), BAT_NOSE, sh=(0.6, 0.6), hi=None, lw=0.7)
    for s in (-1, 1):
        Ell(cx + s * 0.8 * kk, by + 1.2 * kk, 0.42 * kk, 0.6 * kk).draw(draw, fill=BAT_MOUTH)
    if g.strike:
        snap(draw, cx, by + 8.6 * kk, 90.0, 2.8, rim=BAT_MOUTH)


# ===================================================================
# SKELETON -- the burial fields' mob: hunched and quick, a big cracked skull thrust forward with its jaw
# hanging, cold lights in its sockets, a cage of ribs, long arms ending in claws of finger bone, bow legs
# ===================================================================

# Quick and light, four to a camp. It runs upright and so is built to be nobody's character, and above all
# not the Skeleton King (a player's round skull under a crown, a red cape, an axe): no rig, no crown, cape or
# weapon, hunched with the skull carried out ahead of the shoulders, hands that are three long curved finger
# bones each, knees bowed apart. Drawn as MapleStory draws its undead (2026-12-10, `mob_kit`): cute-creepy,
# the skull as big as the rest of it, sockets cut down toward the nose (a scowl) with a point of cold light
# burning in each (a `glow` round it), **a crack down its crown from a chip out of it**, a gap where a tooth
# was, the jaw hanging askew. Bone white is the palest thing on the grey-green grass; its shadow a cool lilac
# grey and its line a dark violet-brown, lighter and thinner than the kit's mass (a bone is narrow, and a
# narrow thing inked at full weight is all line). The hollows (sockets, between the ribs, the open jaw) are
# one dark plum and the scrap of shroud at its hips a dusty one: the one colour on it. It lopes, its arms
# swinging and its jaw clacking; standing, its jaw chatters and then it cackles with its head thrown back; it
# crouches with both claws drawn back and up, and rakes them down across in front of it.
BONE = (248, 242, 224)
BONE_SH = (184, 170, 184)
BONE_LT = (255, 255, 248)
BONE_FAR = (210, 198, 198)
BONE_FAR_SH = (160, 146, 162)
BONE_INK = (92, 72, 104)
SK_HOLLOW = (58, 36, 70)
SK_LIGHT = (150, 240, 255)
SK_LIGHT_HOT = (236, 255, 255)
SK_SHROUD = (136, 84, 132)
SK_SHROUD_LT = (184, 128, 178)
SK_ARC = (196, 250, 255)
SKULL_K = 1.22      # the skull a size and more up: a skeleton is its skull


def _turn(pts, hx, hy, deg):
    """Points turned `deg` degrees about (hx, hy), in a frame of their own (before it is laid out)."""
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    return [(hx + (u - hx) * c - (v - hy) * s, hy + (u - hx) * s + (v - hy) * c) for (u, v) in pts]


def _bone(draw, pts, w, far=False, knob=1.35, lw=0.8):
    """A long bone through `pts`, `w` either side of its line, knuckled at both ends: one mass, a cool shadow
    along its underside."""
    pts = list(pts)
    if len(pts) == 2:
        (ax, ay), (bx, by) = pts
        pts = [(ax, ay), ((ax + bx) * 0.5, (ay + by) * 0.5), (bx, by)]
    n = len(pts)
    widths = [w * 0.8 if 0 < i < n - 1 else w for i in range(n)]
    shapes = [Limb(pts, widths, cap0=True)]
    for (x, y) in (pts[0], pts[-1]):
        shapes.append(Ell(x, y, w * knob, w * knob * 0.92))
    mass(draw, shapes, BONE_FAR if far else BONE, sh=(0.9, 0.9), hi=None, lw=lw, tone=BONE_FAR_SH if far else BONE_SH, line_col=BONE_INK)


def _sk_claws(draw, wx, wy, fingers, far=False, w=1.35):
    """A hand of finger bones from its wrist at (wx, wy): each of `fingers` is where one ends from there,
    each curving a little at its tip. One mass, so the knuckles are not lined across."""
    shapes = [Ell(wx, wy, 2.3, 2.1)]
    for (fx, fy) in fingers:
        ln = math.hypot(fx, fy) or 1.0
        nx, ny = -fy / ln, fx / ln
        bend = 0.9 if fx * fy >= 0 else -0.9
        shapes.append(Limb([(wx, wy), (wx + fx * 0.5 + nx * bend * 0.4, wy + fy * 0.5 + ny * bend * 0.4), (wx + fx, wy + fy)],
                           [w, w * 0.9, 0.3], cap=False))
    mass(draw, shapes, BONE_FAR if far else BONE, sh=(0.6, 0.6), hi=None, lw=0.7, tone=BONE_FAR_SH if far else BONE_SH, line_col=BONE_INK)


def _sk_socket(draw, x, y, rx, ry, s, squint=0.0, light=1.0):
    """An eye socket: a dark hole, its top cut down toward `s` (the nose's side), and in it a point of cold
    light burning with a halo (`light` how bright: it flares as it strikes)."""
    pts = []
    for (px, py) in oval(x, y, rx, ry, 0.0, 24):
        cut = y - ry * (0.55 - squint * 0.5) + (px - x) * s * 0.6
        pts.append((px, max(py, cut)))
    Poly(pts).draw(draw, fill=SK_HOLLOW)
    if light > 0:
        lx, ly = x + s * 0.2, y + ry * 0.25
        glow(draw, lx, ly, 3.4 * light, SK_LIGHT, 0.9)
        Ell(lx, ly, 1.05 * light, 1.05 * light).draw(draw, fill=SK_LIGHT)
        Ell(lx - 0.3, ly - 0.3, 0.45, 0.45).draw(draw, fill=SK_LIGHT_HOT)


def _sk_skull_front(draw, hx, hy, tilt, gape, k=SKULL_K, back=False, light=1.0, squint=0.0):
    """The skull head-on (or from behind), lolling `tilt` degrees: a big round cranium with a chip out of its
    crown and a crack down from it, cheekbones over a narrow upper jaw, two sockets with a cold light in each,
    a nose hole, a row of teeth with one gone, and the lower jaw hanging `gape` open, askew."""
    at = frame_at(hx, hy, tilt, 1, k)
    if not back:
        # the throat dark behind the hanging jaw, then the jaw
        Poly(at(oval(0.2, 6.6 + gape * 0.5, 4.4, 2.8 + gape * 0.5))).draw(draw, fill=SK_HOLLOW)
        jaw = _turn([(-4.6, 5.4), (4.6, 5.4), (4.8, 8.6), (2.6, 10.2), (-2.6, 10.2), (-4.8, 8.6)], 0.0, 5.0, 4.0)
        jaw = [(u, v + gape) for (u, v) in jaw]
        mass(draw, Poly(at(spline(jaw, n=3))), BONE, sh=(0.8, 0.8), hi=None, lw=0.8, tone=BONE_SH, line_col=BONE_INK)
        for u in (-2.4, -0.8, 2.4):
            Poly(at([(u - 0.6, 5.6 + gape), (u + 0.6, 5.6 + gape), (u + 0.5, 4.2 + gape), (u - 0.5, 4.2 + gape)])).draw(draw, fill=BONE)
    crown = [(-7.2, -2.0), (-6.4, -6.0), (-3.6, -8.4), (-1.4, -8.9), (-0.6, -7.4), (0.6, -8.0), (1.4, -9.0), (4.6, -8.2),
             (7.2, -5.2), (7.6, -1.0), (6.4, 2.4), (4.4, 4.0), (4.2, 5.8), (-4.2, 5.8), (-4.4, 4.0), (-6.6, 2.0)]
    if back:
        crown = [(-u, v) for (u, v) in crown]
    mass(draw, Poly(at(spline(crown, n=4))), BONE, sh=(1.6, 1.6), hi=(0.8, 0.8), tone=BONE_SH, hi_tone=BONE_LT, lw=1.0,
         line_col=BONE_INK, gloss=None)
    m = -1.0 if back else 1.0
    stroke(draw, at([(m * 0.2, -7.6), (m * -0.8, -5.0), (m * 0.8, -3.2), (m * -0.2, -1.6)]), 0.75, BONE_INK)
    if back:
        stroke(draw, at([(-5.0, 3.4), (0.0, 4.6), (5.0, 3.4)]), 0.7, BONE_SH)
        return
    for s in (-1, 1):
        (ex, ey), = at([(s * 3.2, -0.4)])
        _sk_socket(draw, ex, ey, 2.6 * k, 3.0 * k, -s, squint, light)
    Poly(at([(-1.0, 3.0), (1.0, 3.0), (0.0, 1.2)])).draw(draw, fill=SK_HOLLOW)
    Poly(at([(-3.8, 4.3), (3.8, 4.3), (3.6, 5.8), (-3.6, 5.8)])).draw(draw, fill=SK_HOLLOW)
    for u in (-2.6, -0.9, 2.5):          # a tooth gone, the right of the middle two
        Poly(at([(u - 0.65, 4.3), (u + 0.65, 4.3), (u + 0.55, 5.9), (u - 0.55, 5.9)])).draw(draw, fill=BONE)


def _sk_skull_side(draw, hx, hy, d, gape, tilt=0.0, k=SKULL_K, light=1.0, squint=0.0):
    """The skull in profile, carried ahead of the body: a big round cranium with the chip out of its crown, a
    blunt muzzle, one big socket under a brow cut down toward the nose, a row of teeth, and the lower jaw hinged
    at the back and hanging `gape` open."""
    at = frame_at(hx, hy, d * tilt, d, k)
    jaw = _turn([(-3.4, 2.2), (0.0, 5.0), (6.6, 5.0), (7.2, 7.0), (5.8, 8.6), (-1.4, 8.4), (-4.0, 5.0)], -2.6, 2.6, gape * 9.0)
    Poly(at(_turn([(-2.0, 3.0), (6.8, 3.6), (6.0, 6.0), (-1.0, 6.0)], -2.6, 2.6, gape * 4.5))).draw(draw, fill=SK_HOLLOW)
    mass(draw, Poly(at(spline(jaw, n=3))), BONE, sh=(0.8, 0.8), hi=None, lw=0.8, tone=BONE_SH, line_col=BONE_INK)
    for u in (1.6, 3.4, 5.2):
        Poly(at(_turn([(u - 0.6, 5.2), (u + 0.6, 5.2), (u + 0.5, 3.9), (u - 0.5, 3.9)], -2.6, 2.6, gape * 9.0))).draw(draw, fill=BONE)
    skull = [(-7.4, -1.0), (-6.6, -5.2), (-4.0, -7.8), (-2.4, -8.3), (-1.6, -6.8), (-0.4, -7.6), (0.4, -8.6), (3.6, -8.0), (6.4, -5.6),
             (8.4, -2.0), (8.8, 1.8), (7.8, 4.2), (1.0, 4.4), (-2.8, 3.6), (-6.0, 2.6)]
    mass(draw, Poly(at(spline(skull, n=4))), BONE, sh=(1.6, 1.6), hi=(0.8, 0.8), tone=BONE_SH, hi_tone=BONE_LT, lw=1.0, line_col=BONE_INK)
    stroke(draw, at([(-1.2, -7.2), (-2.4, -4.8), (-0.8, -3.0), (-1.8, -1.2)]), 0.75, BONE_INK)
    (ex, ey), = at([(3.4, -0.6)])
    _sk_socket(draw, ex, ey, 2.8 * k, 3.2 * k, d, squint, light)
    Poly(at([(7.2, 0.6), (8.6, 1.6), (7.4, 2.6)])).draw(draw, fill=SK_HOLLOW)
    Poly(at([(1.4, 3.6), (8.0, 3.8), (7.8, 4.6), (1.4, 4.6)])).draw(draw, fill=SK_HOLLOW)
    for u in (2.2, 4.0, 5.8, 7.4):
        if u != 4.0:
            Poly(at([(u - 0.6, 3.6), (u + 0.6, 3.6), (u + 0.5, 5.0), (u - 0.5, 5.0)])).draw(draw, fill=BONE)


def _sk_ribs(draw, x, y, tilt=0.0, d=0, back=False, k=1.0):
    """The cage of ribs, its middle at (x, y): a pale barrel with dark between the ribs. Head-on the
    breastbone runs down it and the arch is cut out under it; from behind it is the spine, knuckled; in
    profile the ribs run round it, down toward the front."""
    at = frame_at(x, y, tilt, d or 1, k)
    rx, ry = (5.8, 6.0) if d else (7.0, 6.0)
    cage = Poly(at(oval(0.0, 0.0, rx, ry)))
    gaps = []
    if d:
        for i in range(3):
            v = -3.0 + i * 2.7
            gaps.append(Limb(at([(-4.8, v - 0.6), (-0.6, v + 0.5), (3.6, v + 1.9)]), [0.65, 0.7, 0.5]))
        gaps.append(Poly(at([(1.0, ry + 0.6), (6.4, 1.8), (6.4, ry + 0.6)])))
    else:
        for s in (-1, 1):
            for i in range(3):
                v = -2.8 + i * 2.6
                gaps.append(Limb(at([(s * 1.8, v + (0.5 if back else 0.0)), (s * 5.8, v + (0.0 if back else 1.0))]), [0.65, 0.55]))
        if not back:
            gaps.append(Poly(at([(-3.2, ry + 0.4), (0.0, ry - 3.4), (3.2, ry + 0.4)])))
    mass(draw, cage, BONE, sh=(1.4, 1.4), hi=(0.7, 0.7), tone=BONE_SH, hi_tone=BONE_LT, lw=0.9, line_col=BONE_INK,
         patches=[(g, SK_HOLLOW, SK_HOLLOW) for g in gaps])
    if back:
        for i in range(4):
            (sx, sy), = at([(0.0, -4.0 + i * 2.7)])
            cel(draw, Ell(sx, sy, 1.5, 1.1), BONE_SH, sh=None, lw=0.5, line_color=BONE_INK)


def _sk_rag(draw, pts, col=SK_SHROUD):
    mass(draw, Poly(pts), col, sh=(1.0, 1.0), hi=None, lw=0.9, tone=shade(col, 1.1))


def _sk_pelvis(draw, x, y, far=False):
    cel(draw, Poly(spline([(x - 4.4, y - 1.6), (x, y - 0.6), (x + 4.4, y - 1.6), (x + 3.6, y + 1.8), (x, y + 2.6), (x - 3.6, y + 1.8)], n=3)),
        BONE_FAR if far else BONE, sh=(0.6, 0.6), tone=BONE_SH, line_color=BONE_INK, lw=0.8)


def _skeleton_side(draw, g, cx, base, d):
    step = g.step
    crouch = g.k(0.0, 0.0, -0.4, ready=3.2, strike=0.6, walk=0.0 if g.passing else 1.0)
    lean = g.k(0.0, 0.0, -6.0, ready=8.0, strike=16.0, walk=6.0)
    bx = cx - d * 3.0 + d * g.k(0.0, ready=-1.6, strike=2.4)
    hip = (bx - d * 1.6, base - 13.6 + crouch)

    def body(u, v):
        """A point of the trunk, leaned forward about the hips."""
        a = math.radians(lean)
        uu, vv = u * math.cos(a) - v * math.sin(a), u * math.sin(a) + v * math.cos(a)
        return (hip[0] + d * uu, hip[1] + vv)

    shoulder = body(3.6, -11.0)
    gape = g.k(0.8, 2.2, 3.4, ready=2.6, strike=3.2, walk=1.8 if g.passing else 0.6)
    tilt = g.k(0.0, 4.0, -14.0, ready=8.0, strike=10.0, walk=-3.0 if g.passing else step * 5.0)
    light = g.k(1.0, ready=1.3, strike=1.5)
    head = body(9.2, -17.8)

    def leg(near):
        if g.walking:
            sw = (step if near else -step) * 5.4
        else:
            sw = g.k(0.0, ready=(-2.6 if near else 2.0), strike=(3.4 if near else -4.4))
        off = 0.0 if near else 1.4
        lift = 2.4 if (g.walking and sw > 0) or (g.strike and not near) else 0.0
        knee = (hip[0] + d * (3.0 + off + sw * 0.5), base - 7.4 + crouch * 0.6 - lift * 0.4)
        ankle = (hip[0] + d * (-0.6 + off + sw), base - 2.2 - lift)
        _bone(draw, [knee, ankle], 1.3, far=not near)
        _bone(draw, [(hip[0] + d * off * 0.5, hip[1]), knee], 1.5, far=not near)
        mass(draw, Limb([ankle, (ankle[0] + d * 3.2, ankle[1] + 1.0)], [1.7, 1.3]), BONE_FAR if not near else BONE, sh=(0.0, 0.6), hi=None,
             lw=0.7, tone=BONE_FAR_SH if not near else BONE_SH, line_col=BONE_INK)

    def arm(near):
        if g.ready:
            el = body(1.0 if near else 3.0, -17.4)
            wr = body(-4.6 if near else -2.0, -21.6)
            fingers = [(-d * 2.0, -5.4), (-d * 4.4, -3.6), (-d * 5.2, -0.8)]
        elif g.strike:
            el = body(9.0 if near else 7.0, -8.4)
            wr = (cx + d * (16.4 if near else 13.0), base - (13.0 if near else 17.0))
            fingers = [(d * 5.2, 2.6), (d * 3.6, 4.8), (d * 1.2, 5.6)]
        else:
            sw = (step if near else -step) * 4.2 if g.walking else g.k(0.0, 0.6, 1.4)
            el = body(6.4 if near else 8.0, -5.4 + (0.0 if near else 1.0))
            wr = (el[0] + d * (5.4 + sw), el[1] + 5.6 - sw * 0.5)
            fingers = [(d * 4.8, 1.0), (d * 4.2, 3.4), (d * 2.2, 5.0)]
        sh_ = shoulder if near else (shoulder[0] + d * 1.6, shoulder[1] + 0.4)
        _sk_claws(draw, wr[0], wr[1], fingers, far=not near)
        _bone(draw, [el, wr], 1.2, far=not near)
        _bone(draw, [sh_, el], 1.4, far=not near)

    leg(False)
    arm(False)
    flut = g.k(0.0, 0.6, 1.2, ready=-0.6, strike=2.0, walk=step * 1.6)
    _sk_rag(draw, [body(-2.6, 0.8), (hip[0] - d * 6.4, hip[1] + 1.4 + flut), (hip[0] - d * 10.4, hip[1] + 6.6 + flut),
                   (hip[0] - d * 7.4, hip[1] + 5.4 + flut), (hip[0] - d * 6.6, hip[1] + 8.8 + flut * 0.5), (hip[0] - d * 3.6, hip[1] + 5.0)],
            shade(SK_SHROUD, 0.8))
    # the spine, from the hips up and forward to the neck
    _bone(draw, [hip, body(-0.4, -5.0), body(2.6, -10.4)], 1.25, far=True, knob=1.0)
    _sk_pelvis(draw, hip[0], hip[1])
    leg(True)
    _sk_rag(draw, [(hip[0] - d * 5.6, hip[1] - 1.0), (hip[0] + d * 3.0, hip[1] - 1.4), (hip[0] + d * 3.4, hip[1] + 2.8),
                   (hip[0] + d * 1.6, hip[1] + 5.2 + flut * 0.4), (hip[0] + d * 0.2, hip[1] + 3.0), (hip[0] - d * 1.6, hip[1] + 6.4 + flut * 0.6),
                   (hip[0] - d * 3.2, hip[1] + 3.4), (hip[0] - d * 5.0, hip[1] + 5.4 + flut), (hip[0] - d * 6.4, hip[1] + 1.8)])
    stroke(draw, [(hip[0] - d * 5.2, hip[1] - 0.2), (hip[0] + d * 2.8, hip[1] - 0.6)], 0.9, SK_SHROUD_LT)
    _sk_ribs(draw, *body(1.8, -7.6), tilt=d * (24.0 + lean), d=d)
    _bone(draw, [body(2.8, -11.2), body(5.0, -14.4), (head[0] - d * 2.0, head[1] + 3.0)], 1.2, knob=1.0)
    _sk_skull_side(draw, head[0], head[1], d, gape, tilt, light=light, squint=g.k(0.0, ready=0.6, strike=0.4))
    arm(True)
    if g.strike:
        slash(draw, cx + d * 8.0, base - 24.0, 11.0, -40.0 if d > 0 else 220.0, 80.0 if d > 0 else 100.0, SK_ARC, width=3.0,
              rim=BONE_INK)


def _skeleton_front(draw, g, cx, base, back):
    step = g.step
    m = -1.0 if back else 1.0
    crouch = g.k(0.0, 0.0, -0.4, ready=2.4, strike=1.2, walk=0.0 if g.passing else 0.9)
    tx = cx + g.k(0.0, walk=step * 0.8)
    gape = g.k(0.8, 2.2, 3.6, ready=2.6, strike=3.4, walk=1.8 if g.passing else 0.6)
    tilt = g.k(0.0, 4.0, -10.0, ready=0.0, strike=0.0, walk=step * 6.0)
    near = g.k(1.0, ready=1.0, strike=1.1)
    hy = base - 34.4 + crouch + g.k(0.0, 0.0, -0.6, strike=1.4)
    light = g.k(1.0, ready=1.3, strike=1.5)

    def legs():
        for s in (-1, 1):
            lift = 2.6 if g.walking and step * s > 0 else 0.0
            hip, knee, ankle = (cx + s * 2.8, base - 12.4 + crouch), (cx + s * (6.8 + crouch * 0.4), base - 7.0 + crouch * 0.5 - lift * 0.6), \
                (cx + s * 4.8, base - 2.2 - lift)
            _bone(draw, [knee, ankle], 1.35, far=back)
            _bone(draw, [hip, knee], 1.55, far=back)
            mass(draw, Ell(ankle[0] + s * 0.9, ankle[1] + 0.6, 3.2, 1.6), BONE if not back else BONE_FAR, sh=(0.0, 0.6), hi=None, lw=0.7,
                 tone=BONE_SH, line_col=BONE_INK)

    def arm(s, part):
        rake = step * s * m if g.walking else 0.0
        sh_ = (tx + s * 8.4, base - 26.4 + crouch)
        if g.ready:
            # both claws drawn back up beside the skull, the fingers spread
            el, wr = (tx + s * 14.2, base - 24.0 + crouch), (tx + s * 15.4, base - 33.0 + crouch)
            fingers = [(s * 1.4, -5.4), (s * 3.8, -4.2), (s * 5.0, -1.6)]
        elif g.strike:
            # raked down across in front of the ribs, crossing
            el, wr = (tx + s * 12.6, base - 20.6 + crouch), (tx - s * 3.6, base - 15.0 + crouch)
            fingers = [(-s * 4.6, 2.4), (-s * 3.4, 4.6), (-s * 1.0, 5.4)]
        else:
            # held up ahead of it, the elbows out and the claws dangling before the ribs
            flex = g.k(0.0, 0.8, 1.6)
            el = (tx + s * 12.6, base - 21.0 + rake * 0.6 + crouch)
            wr = (tx + s * 7.8, base - 18.6 + rake * 2.4 + crouch - flex)
            fingers = [(s * 1.6, 5.2 - flex), (-s * 0.6, 5.6 - flex), (-s * 2.6, 4.4 - flex)] if not back else [(s * 2.4, 3.4), (s * 0.6, 4.6)]
        if part == "fore":
            _sk_claws(draw, wr[0], wr[1], fingers, far=back)
            _bone(draw, [el, wr], 1.25, far=back)
        else:
            _bone(draw, [sh_, el], 1.45)

    flut = g.k(0.0, 0.6, 1.2, ready=-0.6, strike=1.6, walk=step * 1.0)
    rag = [(cx - 5.0, base - 13.8 + crouch), (cx + 5.0, base - 13.8 + crouch), (cx + 5.6, base - 9.6 + crouch), (cx + 3.8, base - 7.2 + crouch),
           (cx + 2.6, base - 9.4 + crouch), (cx + 0.4, base - 8.2 + crouch), (cx - 1.0, base - 4.4 + flut + crouch), (cx - 2.6, base - 7.6 + crouch),
           (cx - 4.2, base - 5.4 - flut + crouch), (cx - 5.6, base - 9.4 + crouch)]
    if back:
        # going away: the back of the skull over the shoulders, the spine down the cage, the shoulder blades
        _sk_skull_front(draw, tx, hy, tilt, gape, back=True)
        if g.strike:
            slash(draw, tx + 9.0, base - 30.0, 7.4, -120.0, 20.0, SK_ARC, width=2.4, rim=BONE_INK)
        for s in (-1, 1):
            arm(s, "fore")
        legs()
        _sk_pelvis(draw, cx, base - 12.2 + crouch, far=True)
        _bone(draw, [(tx - 8.4, base - 26.4 + crouch), (tx + 8.4, base - 26.4 + crouch)], 1.4)
        _sk_ribs(draw, tx, base - 19.8 + crouch, back=True)
        for s in (-1, 1):
            cel(draw, Poly([(tx + s * 2.6, base - 25.4 + crouch), (tx + s * 7.4, base - 26.0 + crouch), (tx + s * 5.8, base - 20.2 + crouch)]), BONE,
                sh=(0.6, 0.6), tone=BONE_SH, line_color=BONE_INK, lw=0.6)
        _sk_rag(draw, rag)
        for s in (-1, 1):
            arm(s, "upper")
        return
    legs()
    _sk_pelvis(draw, cx, base - 12.2 + crouch)
    _bone(draw, [(tx, base - 14.0 + crouch), (cx, base - 12.0 + crouch)], 1.1, far=True, knob=1.0)
    _sk_rag(draw, rag)
    stroke(draw, [(cx - 4.2, base - 12.6 + crouch), (cx + 4.2, base - 12.6 + crouch)], 0.9, SK_SHROUD_LT)
    _bone(draw, [(tx - 8.4, base - 26.6 + crouch), (tx, base - 25.0 + crouch), (tx + 8.4, base - 26.6 + crouch)], 1.35)
    for s in (-1, 1):
        arm(s, "upper")
    _sk_ribs(draw, tx, base - 19.2 + crouch)
    _sk_skull_front(draw, tx, hy, tilt, gape, k=SKULL_K * near, light=light, squint=g.k(0.0, ready=0.6, strike=0.3))
    if g.strike:
        # two rakes crossing before its belly, under the skull
        for s in (-1, 1):
            slash(draw, tx + s * 6.0, base - 22.0, 8.4, 40.0 if s > 0 else 140.0, 150.0 if s > 0 else 30.0, SK_ARC, width=2.6, rim=BONE_INK)
    for s in (-1, 1):
        arm(s, "fore")


def draw_mob_skeleton(draw, ox, oy, direction, frame):
    d, back, base, cx, _ = _setup(ox, oy, direction, frame, bob=STILL)
    g = Gait(frame)
    if d:
        _skeleton_side(draw, g, cx, base, d)
    else:
        _skeleton_front(draw, g, cx, base, back)


# ===================================================================
# WISP -- the fen's mob: a little ghost of pale blue-green fire in the air, a round head with tongues
# of flame for a crest, a hem of flame tongues, stubby arms, two dark hollows for eyes
# ===================================================================

# Quick and light, and it throws its light from a few cells off. A will-o'-the-wisp drawn as MapleStory
# draws its little ghosts (2026-12-10, `mob_kit`): a round head as big as the rest of it, a crest of three
# tongues of flame off its crown, the big one curling, a skirt that ends in a hem of tongues (a teardrop
# with eyes is a map pin: a round top and a hem of scallops is a ghost), two stubby arms of flame, for a
# face two dark hollows cut down toward the middle (a scowl) with a glint low in each and a crooked little
# mouth with one fang, a hot heart under it, and a halo of its own light round it all. No hood (the
# Wraith), no sheet (the Poltergeist), no legs: it hangs over its shadow and never strides. What moves is
# the fire: walking, its arms flap up in one stride frame and down in the other and its hem is thrown one
# way and then the other; standing, its crest flickers up and it pokes its tongue out; it gathers a ball
# of ghost-light in its hands, squashed down and grinning, and flings it with a wail, its arms out.
WISP = (136, 238, 210)
WISP_SH = (58, 184, 176)
WISP_LT = (222, 255, 242)
WISP_CORE = (250, 255, 244)
WISP_FAR = (88, 204, 188)
WISP_EYE = (18, 40, 70)
WISP_INK = (14, 76, 112)
WISP_GLOW = (120, 255, 214)
WISP_TONGUE = (255, 132, 186)
WISP_LIGHT = ((96, 240, 206), (196, 255, 236), (255, 255, 255))     # the ghost-light it throws (MOB_WISP's mint)
WISP_K = 1.18


def _wisp_spark(draw, x, y, k=1.0):
    cel(draw, Poly([(x, y - 2.6 * k), (x + 1.7 * k, y), (x, y + 2.2 * k), (x - 1.7 * k, y)]), WISP_LT, sh=None, line_color=WISP_INK, lw=0.5)


def _wisp_hollow(draw, x, y, s, k=1.0, squint=0.0, look=0.0):
    """An eye: a tall dark hollow, its top cut down toward the middle of the face (`s`: which side the
    face's middle is, -1 or 1), lower the more it `squint`s; a glint of the fire low in it."""
    rx, ry = 2.3 * k, 3.4 * k
    pts = []
    for (px, py) in oval(x, y, rx, ry, 0.0, 24):
        cut = y - ry * (0.62 - squint * 0.55) + (px - x) * s * (0.55 + squint * 0.2)
        pts.append((px, max(py, cut)))
    Poly(pts).draw(draw, fill=WISP_EYE)
    Ell(x - s * 0.5 * k + look, y + ry * 0.45, 0.75 * k, 0.75 * k).draw(draw, fill=WISP_LT)


def _wisp_mouth(draw, x, y, k, kind, s=1):
    """The mouth: a crooked smirk with a fang (standing), the tongue out (idle's peak), teeth gritted in a
    grin (ready), or a wide wail (strike)."""
    if kind == "wail":
        Poly(oval(x, y + 0.6 * k, 2.4 * k, 3.0 * k)).draw(draw, fill=WISP_EYE)
        Ell(x, y + 2.0 * k, 1.4 * k, 1.0 * k).draw(draw, fill=shade(WISP_TONGUE, 0.6))
        return
    if kind == "grin":
        pts = [(x - 4.0 * k, y - 0.8 * k), (x, y + 0.2 * k), (x + 4.0 * k, y - 0.8 * k), (x + 3.0 * k, y + 1.6 * k), (x, y + 2.6 * k), (x - 3.0 * k, y + 1.6 * k)]
        Poly(pts).draw(draw, fill=WISP_EYE)
        for u in (-2.0, 0.0, 2.0):
            fang(draw, x + u * k, y - 0.1 * k + abs(u) * -0.15 * k, 0.0, 1.2 * k, 0.6 * k, WISP_CORE)
        return
    # a crooked smirk, up at one corner
    pts = [(x - 2.8 * k, y - 0.2 * k), (x + 0.4 * k, y + 0.4 * k), (x + 3.0 * k * s, y - 1.0 * k)]
    if s < 0:
        pts = [(x - 3.0 * k, y - 1.0 * k), (x - 0.4 * k, y + 0.4 * k), (x + 2.8 * k, y - 0.2 * k)]
    lower = [(pts[2][0] - 0.6 * k * s, pts[2][1] + 0.6 * k), (x, y + 1.9 * k), (pts[0][0] + 0.4 * k * s, pts[0][1] + 0.9 * k)]
    Poly(pts + lower).draw(draw, fill=WISP_EYE)
    if kind == "tongue":
        Poly(spline([(x - 0.4 * k, y + 1.0 * k), (x + 1.6 * k, y + 1.0 * k), (x + 1.4 * k, y + 3.4 * k), (x + 0.2 * k, y + 3.6 * k)], n=4)).draw(
            draw, fill=WISP_TONGUE)
    fang(draw, x - 1.4 * k * s, y + 0.2 * k, 0.0, 1.3 * k, 0.55 * k, WISP_CORE)


def _tongue(root, tip, w, bend=0.35):
    """A tongue of flame (or a stubby arm of it) from its root at `root`, `w` either side, to a sharp `tip`:
    its two edges smooth curves, the leading one bowed out by `bend`. Points, in whatever frame `root` is."""
    (rx, ry), (tx, ty) = root, tip
    dx, dy = tx - rx, ty - ry
    ln = math.hypot(dx, dy) or 1.0
    nx, ny = -dy / ln, dx / ln
    a, b = (rx + nx * w, ry + ny * w), (rx - nx * w, ry - ny * w)
    ma = (rx + dx * 0.5 + nx * w * (0.7 + bend), ry + dy * 0.5 + ny * w * (0.7 + bend))
    mb = (rx + dx * 0.5 - nx * w * (0.55 - bend * 0.6), ry + dy * 0.5 - ny * w * (0.55 - bend * 0.6))
    return spline([a, ma, tip], closed=False, n=5) + spline([tip, mb, b], closed=False, n=5)[1:]


def _wisp_body(sway, flare, hem, side=False):
    """The shapes of its body in its own frame (points): the round head, the skirt ending in a hem of
    round-pointed scallops (thrown `hem` to one side), the crest of three tongues, the big one in the middle
    curling (`flare` taller, swept by `sway`). In profile (`side`) the skirt streams back behind the head into
    a tail, its hem along its underside, and the crest is swept back."""
    shapes = [oval(0.0, 0.0, 10.4, 9.8)]
    if side:
        shapes.append(spline([(6.0, 6.0), (2.6, 10.6), (0.2 + hem * 0.2, 14.8), (-3.0, 12.0), (-6.4 + hem * 0.4, 15.4), (-9.4, 11.6),
                              (-16.4 + hem, 13.0), (-14.0, 6.0), (-9.6, 0.4), (-6.0, -4.0)], n=5))
        crest = (((-0.8, -8.8), (-5.6 + sway, -18.0 - flare), 3.4, 0.9), ((3.6, -8.2), (3.2 + sway * 0.5, -12.4 - flare * 0.5), 1.8, 0.5))
    else:
        shapes.append(spline([(9.8, 0.0), (10.9, 6.0), (10.8, 10.4), (8.8 + hem, 14.8), (5.6, 12.4), (2.8 + hem, 15.8), (0.0, 12.9),
                              (-2.8 + hem, 15.8), (-5.6, 12.4), (-8.8 + hem, 14.8), (-10.8, 10.4), (-10.9, 6.0), (-9.8, 0.0)], n=5))
        crest = (((0.8, -9.0), (2.4 + sway, -18.6 - flare), 3.4, 0.9), ((-4.4, -7.8), (-5.6 + sway * 0.6, -12.0 - flare * 0.5), 1.9, 0.5))
    for (root, tip, w, bend) in crest:
        shapes.append(_tongue(root, tip, w, bend))
    return shapes


def _wisp_arm(draw, at, root, tip, w=2.4, far=False):
    """A stubby arm of flame from `root` to `tip` (its own frame), a mass of its own, lined."""
    mass(draw, Limb(at([root, ((root[0] * 0.4 + tip[0] * 0.6), (root[1] * 0.4 + tip[1] * 0.6)), tip]), [w * 1.05, w * 0.95, w * 0.78]),
         WISP_FAR if far else WISP,
         sh=(1.0, 1.0), hi=(0.6, 0.6), lw=1.0, tone=shade(WISP_FAR, 0.8) if far else WISP_SH, line_col=WISP_INK)


def _wisp_light(draw, x, y, r):
    """The ball of ghost-light gathering in its hands."""
    glow(draw, x, y, r * 2.2, WISP_GLOW, 0.9)
    flare(draw, x, y, r, WISP_LIGHT, rim=WISP_INK)


def _pick(g, stand, idle=None, ready=None, strike=None, walk=None):
    """`Gait.k` for a value that is not a number (a point, a pair of points): standing's unless the pose
    names its own (idle's for both its steps)."""
    if g.ready and ready is not None:
        return ready
    if g.strike and strike is not None:
        return strike
    if g.idle and idle is not None:
        return idle
    if g.walking and walk is not None:
        return walk
    return stand


def draw_mob_wisp(draw, ox, oy, direction, frame):
    d, back, base, cx, _ = _setup(ox, oy, direction, frame, bob=STILL)
    g = Gait(frame)
    step = g.step
    bob = g.k(0.0, -0.4, -1.0, ready=1.6, strike=-1.4, walk=-step * 1.4)
    hy = base - 27.4 + bob
    flare_ = g.k(0.0, 1.6, 3.4, ready=-2.6, strike=4.2, walk=0.8 if g.passing else 0.0)
    sway = g.k(0.0, 0.8, 1.6, ready=0.0, strike=0.0, walk=-step * 2.4)
    hem = g.k(0.0, 0.6, -0.8, ready=0.0, strike=0.0, walk=step * 2.6)
    squash = g.k(1.0, 1.02, 1.05, ready=0.9, strike=1.06)
    k = WISP_K
    mouth = "wail" if g.strike else ("grin" if g.ready else ("tongue" if g.idle and g.t == 2 else "smirk"))
    squint = g.k(0.0, 0.0, 0.3, ready=0.7, strike=0.0)
    if d:
        x = cx + d * 3.0
        lean = g.k(0.0, ready=-12.0, strike=14.0, walk=8.0)
        at = frame_at(x, hy, d * lean, d, k)

        def sq(pts):
            return [(u, v * squash) for (u, v) in pts]

        def a2(pts):
            return at(sq(pts))

        pass  # no halo
        # the far arm, behind
        arm_far = _pick(g, ((4.0, 5.4), (6.4, 9.6)), ready=((4.0, 5.4), (8.4, 6.6)), strike=((4.0, 5.0), (12.4, 2.6)),
                        walk=((4.0, 5.4), (4.6 + step * 0.6, 9.4 + step * 2.6)))
        _wisp_arm(draw, a2, arm_far[0], arm_far[1], 2.6, far=True)
        arm_near = _pick(g, ((1.4, 6.0), (4.6, 11.4)), ((1.4, 6.0), (5.0, 10.8)), ready=((1.4, 8.0), (5.8, 10.4)), strike=((1.4, 8.0), (11.8, 9.0)),
                         walk=((1.4, 6.0), (4.0 - step * 2.4, 11.6 - step * 1.6)))
        body = [Poly(a2(s)) for s in _wisp_body(sway, flare_, hem, True)]
        if not g.acting:
            # its near arm a nub of the body's own mass, one line round both
            body.append(Limb(a2([arm_near[0], arm_near[1]]), [2.9, 2.3], cap0=True))
        mass(draw, body, WISP, sh=(2.0, 2.0), hi=(1.1, 1.1),
             tone=WISP_SH, hi_tone=WISP_LT, line_col=WISP_INK,
             patches=[(Poly(a2(oval(4.6, 2.8, 4.4, 3.8))), WISP_CORE, WISP_LT)], gloss=None)
        (ex, ey), = a2([(3.4, 0.2)])
        _wisp_hollow(draw, ex, ey, d, k, squint, look=d * 0.4)
        (fx, fy), = a2([(7.8, 0.0)])
        Poly(oval(fx, fy + 0.4, 1.1 * k, 2.8 * k)).draw(draw, fill=WISP_EYE)
        (mx, my), = a2([(5.8, 5.6)])
        _wisp_mouth(draw, mx, my, k * 0.85, mouth, d)
        if g.ready:
            (lx, ly), = a2([(8.4, 9.6)])
            _wisp_light(draw, lx, ly, 2.4)
        if g.acting:
            mass(draw, Limb(a2([arm_near[0], arm_near[1]]), [2.6, 2.4], cap0=True), WISP, sh=(1.0, 1.0), hi=(0.6, 0.6), lw=1.0, tone=WISP_SH,
                 line_col=WISP_INK)
        if g.strike:
            (lx, ly), = a2([(15.4, 9.0)])
            burst(draw, lx, ly, 4.6, WISP_LIGHT[0], points=6, rot=d * 15.0, rim=WISP_INK, fat=1.4)
        for i, (u, v) in enumerate(((-17.0, -6.0), (-21.0, 2.0), (-12.0, -14.0))):
            off = g.k(0.0, -1.0, -2.4, ready=1.6, strike=-2.0, walk=step * 1.6)
            _wisp_spark(draw, x + d * u * (0.9 if i else 1.0), hy + v + off * (1 if i % 2 else -1), 0.95 - i * 0.16)
        return
    m = -1.0 if back else 1.0
    x = cx + g.k(0.0, walk=step * 0.8)
    at = frame_at(x, hy, g.k(0.0, walk=-step * 4.0), 1, k)

    def a2(pts):
        return at([(u, v * squash) for (u, v) in pts])

    pass  # no halo
    near = g.k(1.0, ready=1.0, strike=1.25)
    if back:
        # going away: its arms out at its sides, the crest and the hem; the light it throws goes up beside
        # its head
        for s in (-1, 1):
            tip = _pick(g, (s * 13.6, 9.8), ready=(s * 11.6, 3.0), strike=(s * 15.4, -1.0), walk=(s * 14.0, 9.4 - step * s * 4.0))
            _wisp_arm(draw, a2, (s * 9.2, 5.4), tip, 2.8, far=True)
        mass(draw, [Poly(a2(s)) for s in _wisp_body(sway * m, flare_, hem * m)], WISP, sh=(2.0, 2.0), hi=(1.1, 1.1),
             tone=WISP_SH, hi_tone=WISP_LT, line_col=WISP_INK)
        if g.strike:
            (lx, ly), = a2([(12.0, -12.0)])
            burst(draw, lx, ly, 4.2, WISP_LIGHT[0], points=6, rot=10.0, rim=WISP_INK, fat=1.4)
        if g.ready:
            (lx, ly), = a2([(0.0, -1.0)])
            glow(draw, lx, ly, 8.0, WISP_GLOW, 0.8)
    else:
        mass(draw, [Poly(a2(s)) for s in _wisp_body(sway, flare_, hem)], WISP, sh=(2.0, 2.0), hi=(1.1, 1.1),
             tone=WISP_SH, hi_tone=WISP_LT, line_col=WISP_INK, patches=[(Poly(a2(oval(0.0, 4.0, 6.4, 4.8))), WISP_CORE, WISP_LT)])
        for s in (-1, 1):
            (ex, ey), = a2([(s * 4.2, 0.4)])
            _wisp_hollow(draw, ex, ey, -s, k * near, squint)
        (mx, my), = a2([(0.4, 6.0)])
        _wisp_mouth(draw, mx, my, k * near, mouth, 1)
        if g.ready:
            (lx, ly), = a2([(0.0, 12.6)])
            _wisp_light(draw, lx, ly, 2.8)
        for s in (-1, 1):
            tip = _pick(g, (s * 13.6, 9.8), ready=(s * 4.0, 11.6), strike=(s * 15.4, 0.6), walk=(s * 14.0, 9.4 - step * s * 4.4))
            _wisp_arm(draw, a2, (s * 9.2, 5.4), tip, 2.8)
        if g.strike:
            (lx, ly), = a2([(0.0, 13.0)])
            flare(draw, lx, ly, 4.0, WISP_LIGHT, rim=WISP_INK)
            burst(draw, lx, ly, 6.0, WISP_LIGHT[0], points=6, rot=-90.0, rim=WISP_INK, fat=1.2, strength=0.7)
    for i, (u, v) in enumerate(((-15.0, -8.0), (16.0, -2.0), (12.0, -17.0))):
        off = g.k(0.0, -1.0, -2.4, ready=1.6, strike=-2.0, walk=step * 1.6)
        _wisp_spark(draw, x + m * u, hy + v + off * (1 if i % 2 else -1), 0.95 - i * 0.16)


# ===================================================================
# GARGOYLE -- the broken town's mob: a stone gargoyle climbed down off its roof, crouched on its knuckles,
# great horns, a heavy brow over amber lights, a fanged underbite, bat wings half open on its back, a short
# tail, a crack in its chest with the light inside showing through
# ===================================================================

# Slow and heavy, so it fills its tile: its wings stand open over its shoulders to near the top of the frame
# and its fists are planted as wide as the tile is. Blue-violet granite, a colour the graveyard has nowhere
# (its stone is lilac-grey, its grass grey-green), the wings' membranes a darker indigo so the horns, the brow
# and the arms are pale shapes before a dark one; the eyes are two amber lights under the brow, burning (a
# `glow` round each), and the lichen a yellow that is the warmest thing on it. A crouched knuckle-walker with
# wings and horns, where the Colossus is a white statue standing upright, the Golem a grey man of blocks and
# the Gorilla has neither horn nor wing nor colour. A chibi of it (2026-12-10, `mob_kit`): the head a size up
# between the shoulders, horns that sweep out and up past it, the brow drawn down to the snout, a tusk up from
# each corner of the underbite, the wings half open so its outline is a demon's, and **a crack down its chest
# with the same amber light glowing in it** (the stone came alive). It stomps from fist to fist, a puff of grit
# under the one coming down; standing, its wings stretch and it growls; it rears up on its hind legs with both
# fists heaved over its head and its wings flung open, and smashes them down on the ground.
GAR = (134, 138, 222)
GAR_DK = (90, 88, 170)
GAR_LT = (196, 202, 248)
GAR_FAR = (104, 104, 186)
GAR_WING = (70, 56, 128)
GAR_WING_DK = (48, 36, 96)
GAR_INK = ink(GAR)
GAR_CRACK = (54, 46, 108)
GAR_LICHEN = (226, 204, 80)
GAR_EYE = (255, 178, 56)
GAR_EYE_HOT = (255, 238, 164)
GAR_MAW = (40, 30, 78)
GAR_FANG = (238, 240, 252)
GAR_GRIT = (196, 196, 214)
GAR_HORN = (170, 162, 214)
GAR_K = 1.24        # the head a size up


def _lichen(x, y, k=1.0, flip=1.0):
    """A patch of lichen about (x, y): a few lobes run together, ragged, and a stray one off it."""
    lobes = ((-2.2, 0.3, 2.2, 1.6), (0.6, -0.7, 2.5, 1.8), (2.9, 0.8, 1.7, 1.3), (0.2, 1.5, 1.9, 1.1), (5.4, -1.6, 1.1, 0.9), (-3.6, 2.9, 1.0, 0.8))
    return [(Ell(x + flip * u * k, y + v * k, a * k, b * k), GAR_LICHEN, shade(GAR_LICHEN, 1.0)) for (u, v, a, b) in lobes]


def _gar_crack_lit(draw, pts, w=1.5):
    """A crack with the amber light inside it: dark lips, the light down its middle, a glow."""
    stroke(draw, pts, w + 0.9, GAR_CRACK)
    stroke(draw, pts, w * 0.55, GAR_EYE)
    mx, my = pts[len(pts) // 2]
    glow(draw, mx, my, 4.0, GAR_EYE, 0.6)


def _gar_horn(draw, root, tip, bend, w=3.4, far=False):
    """A great horn from its root to its tip, curving by `bend` (a point it bows toward), ridged."""
    pts = _bez(root, bend, tip, 7)
    col = shade(GAR_HORN, 0.8) if far else GAR_HORN
    mass(draw, Limb(pts, [w, w * 0.96, w * 0.86, w * 0.72, w * 0.56, w * 0.36, w * 0.18, 0.2], cap=False), col, sh=(1.0, 0.6), hi=None, lw=1.0,
         tone=shade(col, 1.4), line_col=GAR_INK)
    for i in (2, 4):
        (ax, ay), (bx, by) = pts[i], pts[i + 1]
        dx, dy = bx - ax, by - ay
        ln = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / ln, dx / ln
        ww = w * (0.86 if i == 2 else 0.56)
        stroke(draw, [(ax + nx * ww * 0.8, ay + ny * ww * 0.8), (ax - nx * ww * 0.8, ay - ny * ww * 0.8)], 0.55, shade(col, 1.8))


def _gar_fist(draw, x, y, col=GAR, d=0, k=1.0, up=False):
    """A fist bigger than its face: on the ground, the knuckles toward where it is going; `up`, held up, the
    knuckles to the sky."""
    mass(draw, Poly(oval(x, y, 6.2 * k, 4.6 * k)), col, sh=(1.4, 1.4), hi=(0.8, 0.8), lw=1.2, tone=shade(col, 1.6), hi_tone=GAR_LT, line_col=GAR_INK)
    for kk in (-1, 0, 1):
        if up:
            u = kk * 2.2 * k
            stroke(draw, [(x + u, y - 3.0 * k), (x + u, y - 1.0 * k)], 0.7, shade(col, 2.2))
        else:
            u = kk * 2.0 * k if not d else d * (2.4 + kk * 1.5) * k
            stroke(draw, [(x + u, y + 1.2 * k), (x + u + d * 0.3, y + 3.6 * k)], 0.7, shade(col, 2.2))
    if not up:
        for kk in ((-1, 0, 1) if not d else (0, 1)):
            cx_ = x + (kk * 2.6 * k if not d else d * (4.6 + kk * 1.4) * k)
            fang(draw, cx_, y + 3.4 * k, d * 1.0, 2.0, 0.7, GAR_FANG)


def _gar_tail(draw, pts, col):
    """The tail, ending in a blunt spade pointing the way its end runs."""
    mass(draw, Limb(pts, [3.0 - i * 1.4 / len(pts) for i in range(len(pts))], cap=False), col, sh=(0.8, 0.8), hi=None, lw=1.1, line_col=GAR_INK)
    tip, prev = pts[-1], pts[-2]
    dx, dy = tip[0] - prev[0], tip[1] - prev[1]
    ln = math.hypot(dx, dy) or 1.0
    tx, ty = dx / ln, dy / ln
    nx, ny = -ty, tx
    mass(draw, Poly([(tip[0] - tx * 1.0 + nx * 3.0, tip[1] - ty * 1.0 + ny * 3.0), (tip[0] + tx * 4.8, tip[1] + ty * 4.8),
                     (tip[0] - tx * 1.0 - nx * 3.0, tip[1] - ty * 1.0 - ny * 3.0), (tip[0] + tx * 0.4, tip[1] + ty * 0.4)]), col, sh=(0.6, 0.6), hi=None,
         lw=1.0, line_col=GAR_INK)


# A wing by how far open it is, from its root: the wrist (its peak), the three fingers' tips and where the
# membrane meets the back, folded (0) and flung open (1); head-on, out to the side `s`.
_GW_FOLD = ((8.6, -19.0), (15.0, -3.0), (13.0, 9.0), (5.0, 10.0), (1.0, 2.0))
_GW_OPEN = ((12.0, -15.0), (20.4, -19.0), (21.0, -6.0), (16.0, 5.0), (1.0, 4.0))
# In profile, over the back, from the shoulder backward.
_GW_SIDE_FOLD = ((4.0, -17.0), (11.0, -8.0), (13.0, 4.0), (6.0, 8.0), (0.0, 2.0))
_GW_SIDE_OPEN = ((7.0, -21.0), (15.0, -22.0), (18.4, -11.0), (14.0, 1.0), (0.0, 3.0))


def _gar_wing(draw, rx, ry, s, spread, fold=_GW_FOLD, open_=_GW_OPEN, far=False, k=1.0, lichen=False):
    """A wing from its root at (rx, ry): the arm from the root up to the wrist's peak, and from the peak the
    fingers out to their tips, the membrane hanging in scallops between them; `spread` 0 folded to 1 open."""
    pts = [(rx + s * (a[0] + (b[0] - a[0]) * spread) * k, ry + (a[1] + (b[1] - a[1]) * spread) * k) for a, b in zip(fold, open_)]
    w, t1, t2, t3, r = pts

    def scallop(a, b):
        mx, my = (a[0] + b[0]) * 0.5, (a[1] + b[1]) * 0.5
        return _bez(a, (mx + (w[0] - mx) * 0.32, my + (w[1] - my) * 0.32), b, 6)

    memb = Poly([(rx, ry), w, t1] + scallop(t1, t2)[1:] + scallop(t2, t3)[1:] + scallop(t3, r)[1:])
    col = shade(GAR_WING, 0.7) if far else GAR_WING
    mass(draw, memb, col, sh=(1.6, 1.6), hi=(0.8, 0.8), tone=GAR_WING_DK, hi_tone=lit(col, 0.5), lw=1.1, line_col=ink(GAR_WING))
    rib = GAR_FAR if not far else shade(GAR_FAR, 0.8)
    for tip in (t2, t3):
        stroke(draw, [w, (w[0] + (tip[0] - w[0]) * 0.94, w[1] + (tip[1] - w[1]) * 0.94)], 1.6, rib)
    arm = Limb([(rx, ry), ((rx + w[0]) * 0.5 - s * 0.6, (ry + w[1]) * 0.5), w, t1], [3.0, 2.6, 2.0, 0.9])
    mass(draw, arm, GAR_FAR if not far else shade(GAR_FAR, 0.8), sh=(0.8, 0.6), hi=None, lw=1.0, line_col=GAR_INK,
         patches=_lichen((rx + w[0]) * 0.5, (ry + w[1]) * 0.5, 0.6, s) if lichen else ())
    fang(draw, w[0], w[1] + 0.6, s * 1.4, -4.0, 1.2, GAR_LT if not far else shade(GAR_LT, 1.3))


def _gar_head_front(draw, hx, hy, k=GAR_K, growl=0.0, back=False, light=1.0):
    """Head-on: horns out and up from the temples, a shelf of brow drawn down to the snout over two amber lights,
    a flat snout, the lower jaw wider than the upper with a tusk up from each corner of it; `growl` opens it. No
    ears: with the horns and the wings they made it a bear."""
    at = frame_at(hx, hy, 0.0, 1, k)
    for s in (-1, 1):
        (r0,), (b0,), (t0,) = at([(s * 5.4, -4.4)]), at([(s * 15.0, -6.0)]), at([(s * 13.4, -17.6)])
        _gar_horn(draw, r0, t0, b0, 3.6 * k)
    skull = [Poly(at(oval(0.0, -0.8, 8.8, 7.4))), Poly(at(spline([(-8.2, 0.4), (-9.6, 6.0), (-7.6, 10.0), (7.6, 10.0), (9.6, 6.0), (8.2, 0.4)], n=4)))]
    if back:
        mass(draw, skull, GAR_FAR, sh=(2.0, 2.0), hi=(1.0, 1.0), tone=GAR_DK, hi_tone=GAR, line_col=GAR_INK)
        stroke(draw, at([(-2.6, -6.0), (-0.8, -3.2), (-2.4, -0.8), (-1.4, 1.6)]), 0.8, GAR_CRACK)
        return
    jaw = Poly(at([(-9.8, 4.6 + growl), (9.8, 4.6 + growl), (9.8, 11.0 + growl), (-9.8, 11.0 + growl)]))
    if growl > 0.3:
        Poly(at(oval(0.0, 5.6 + growl * 0.5, 6.0, 1.6 + growl * 0.7))).draw(draw, fill=GAR_MAW)
    mass(draw, skull, GAR, sh=(2.0, 2.0), hi=(1.0, 1.0), tone=GAR_DK, hi_tone=GAR_LT, line_col=GAR_INK,
         patches=[(jaw, mix(GAR, GAR_LT, 0.5), mix(GAR, GAR_DK, 0.4))])
    if growl > 0.3:
        Poly(at(oval(0.0, 5.4 + growl * 0.6, 5.4, 1.0 + growl * 0.7))).draw(draw, fill=GAR_MAW)
        for u in (-3.0, -1.0, 1.0, 3.0):
            fang(draw, *at([(u, 4.6)])[0], 0.0, 1.2, 0.55, GAR_FANG)
    # the eyes: one band of shadow under the brow, an amber light in it at each side, burning
    Poly(at([(-7.4, -2.6), (0.0, -0.4), (7.4, -2.6), (6.8, 1.6), (1.8, 2.0), (0.0, 1.0), (-1.8, 2.0), (-6.8, 1.6)])).draw(draw, fill=GAR_MAW)
    for s in (-1, 1):
        (ex, ey), = at([(s * 4.0, 0.3)])
        glow(draw, ex, ey, 4.4 * light, GAR_EYE, 0.8)
        Ell(ex, ey, 2.2 * k * 0.9, 1.4 * k * 0.9).draw(draw, fill=GAR_EYE)
        Ell(ex - s * 0.3, ey + 0.1, 0.95, 0.75).draw(draw, fill=GAR_EYE_HOT)
        Ell(*at([(s * 1.3, 3.2)])[0], 0.75, 0.9).draw(draw, fill=GAR_CRACK)
    mass(draw, Poly(at([(-9.6, -5.4), (-4.6, -7.0), (0.0, -3.0), (4.6, -7.0), (9.6, -5.4), (8.8, -2.0), (3.8, -1.4), (0.0, 1.4), (-3.8, -1.4),
                        (-8.8, -2.0)])), GAR_LT, sh=(0.8, 0.8), hi=None, lw=1.0, tone=mix(GAR_LT, GAR, 0.5), line_col=GAR_INK)
    stroke(draw, at([(-6.4, 4.8 + growl), (-3.2, 4.4 + growl), (0.0, 5.4 + growl), (3.2, 4.4 + growl), (6.4, 4.8 + growl)]), 0.9, GAR_MAW)
    for s in (-1, 1):
        r0, = at([(s * 5.0, 5.2 + growl)])
        fang(draw, r0[0], r0[1], s * 0.6 * k, -5.2 * k, 1.5 * k, GAR_FANG)


def _gar_head_side(draw, hx, hy, d, k=GAR_K, growl=0.0, tilt=0.0, light=1.0):
    """In profile: carried low and ahead of the shoulders, the horns swept back and up, the brow a shelf drawn
    down over the eye, and the lower jaw out past the snout with its tusk up over the lip."""
    at = frame_at(hx, hy, d * tilt, d, k)
    r0, b0, t0 = at([(1.4, -5.0)])[0], at([(-6.4, -7.6)])[0], at([(-6.0, -17.4)])[0]
    _gar_horn(draw, r0, t0, b0, 3.4 * k, far=True)
    jaw = Poly(at(_turn([(-5.0, 2.0), (4.0, 3.4), (10.0, 2.0), (10.8, 4.8), (8.8, 8.0), (-1.0, 8.6), (-6.0, 5.8)], -4.0, 3.0, growl * 7.0)))
    if growl > 0.3:
        Poly(at([(-1.0, 2.6), (9.6, 2.4), (9.0, 4.4 + growl * 1.2), (-1.0, 5.0)])).draw(draw, fill=GAR_MAW)
    mass(draw, jaw, mix(GAR, GAR_LT, 0.5), sh=(1.0, 1.0), hi=None, lw=1.1, tone=mix(GAR, GAR_DK, 0.4), line_col=GAR_INK)
    skull = [Poly(at(oval(-0.6, -1.0, 7.6, 7.0))), Poly(at([(2.0, -5.4), (9.0, -2.0), (8.8, 2.6), (-1.0, 3.6)]))]
    mass(draw, skull, GAR, sh=(2.0, 2.0), hi=(1.0, 1.0), tone=GAR_DK, hi_tone=GAR_LT, line_col=GAR_INK)
    Poly(at([(1.2, -2.8), (7.8, -1.4), (7.0, 1.0), (2.0, 1.0)])).draw(draw, fill=GAR_MAW)
    (ex, ey), = at([(4.8, -0.4)])
    glow(draw, ex, ey, 4.2 * light, GAR_EYE, 0.8)
    Ell(ex, ey, 2.0 * k * 0.9, 1.3 * k * 0.9).draw(draw, fill=GAR_EYE)
    Ell(ex + d * 0.3, ey + 0.1, 0.9, 0.75).draw(draw, fill=GAR_EYE_HOT)
    mass(draw, Poly(at([(-1.6, -5.6), (5.0, -6.4), (9.8, -3.0), (9.0, -1.0), (4.4, -2.2), (-1.0, -2.4)])), GAR_LT, sh=(0.8, 0.8), hi=None, lw=1.0,
         tone=mix(GAR_LT, GAR, 0.5), line_col=GAR_INK)
    Ell(*at([(8.2, 1.0)])[0], 0.75, 0.65).draw(draw, fill=GAR_CRACK)
    t, = at(_turn([(8.2, 3.6)], -4.0, 3.0, growl * 7.0))
    fang(draw, t[0], t[1], d * 0.5 * k, -5.0 * k, 1.4 * k, GAR_FANG)
    r0, b0, t0 = at([(-0.8, -5.6)])[0], at([(-10.6, -7.6)])[0], at([(-10.0, -19.0)])[0]
    _gar_horn(draw, r0, t0, b0, 3.6 * k)


def _gargoyle_side(draw, g, cx, base, d):
    step = g.step
    right = d > 0           # which side of it the camera sees
    rear = g.k(0.0, ready=1.0, strike=0.0)
    lean = g.k(0.0, 0.0, -3.0, ready=-12.0, strike=12.0, walk=-abs(step) * 2.0)
    bx = cx - d * 3.0 + d * g.k(0.0, ready=0.4, strike=0.0)
    hip = (bx - d * 6.4, base - 12.6 + g.k(0.0, ready=-0.6, strike=0.8))

    def body(u, v):
        a = math.radians(lean)
        uu, vv = u * math.cos(a) - v * math.sin(a), u * math.sin(a) + v * math.cos(a)
        return (hip[0] + d * uu, hip[1] + vv)

    spread = g.k(0.55, 0.65, 0.8, ready=0.7, strike=0.85, walk=0.55 - step * 0.15)
    growl = g.k(0.0, 0.0, 1.6, ready=2.2, strike=2.0)
    light = g.k(1.0, 1.0, 1.25, ready=1.4, strike=1.4)
    far_col = GAR_FAR

    def leg(near):
        sw = (-step if near else step) * 3.4 if g.walking else g.k(0.0, ready=(2.0 if near else -1.6), strike=(-1.0 if near else 1.6))
        off = 0.0 if near else 3.4
        lift = 1.6 if g.walking and sw > 0 else 0.0
        col = GAR if near else far_col
        fx, fy = hip[0] + d * (1.4 + off + sw), base - 2.6 - lift
        for kk in (0, 1):
            fang(draw, fx + d * (3.6 - kk * 2.0), fy + 1.6, d * 1.6, 1.2, 0.7, GAR_FANG if near else shade(GAR_FANG, 1.4))
        mass(draw, Limb([(hip[0] + d * (off - 1.0), hip[1] + 3.0), (fx - d * 0.4, fy - 2.6)], [4.2, 3.4], cap=False), shade(col, 0.5), sh=(1.0, 0.0),
             hi=None, lw=1.1, line_col=GAR_INK)
        mass(draw, Poly(oval(fx + d * 1.4, fy, 5.4, 2.6)), col, sh=(0.0, 1.0), hi=None, lw=1.1, tone=shade(col, 1.6), line_col=GAR_INK)
        if near:
            mass(draw, Poly(oval(hip[0] + d * 0.6, hip[1] + 0.4, 7.0, 7.6)), GAR, sh=(1.6, 1.6), hi=(1.0, 1.0), tone=GAR_DK, hi_tone=GAR_LT,
                 line_col=GAR_INK, patches=[] if right else _lichen(hip[0] + d * 0.2, hip[1] - 3.6, 0.9, d))
        else:
            mass(draw, Poly(oval(hip[0] + d * 3.6, hip[1], 6.4, 7.0)), far_col, sh=(1.4, 1.4), hi=None, line_col=GAR_INK)

    def arm(near):
        off = 0.0 if near else 3.0
        col = GAR if near else far_col
        sh_ = body(10.6 + off * 0.6, -15.6)
        if g.ready:
            fx, fy = body(7.0 + off * 1.6, -30.0 + off * 0.6)
            up = True
        elif g.strike:
            fx, fy = cx + d * (14.4 - off * 1.2), base - 5.2
            up = False
        else:
            sw = (step if near else -step) * 3.6 if g.walking else 0.0
            lift = 2.0 if g.walking and sw > 0 else 0.0
            fx, fy = hip[0] + d * (16.0 + off + sw), base - 5.4 - lift
            up = False
        elb = ((sh_[0] + fx) * 0.5 + d * (3.0 if not g.ready else -2.4), (sh_[1] + fy) * 0.5 + (0.0 if not g.ready else 2.0))
        shape = Limb(_bez(sh_, elb, (fx, fy + (2.6 if up else -2.6)), 5), [6.0, 5.8, 5.6, 5.6, 5.8, 6.0], cap0=True)
        if near:
            mass(draw, shape, col, sh=(1.8, 1.4), hi=(1.0, 1.0), tone=GAR_DK, hi_tone=GAR_LT, line_col=GAR_INK,
                 patches=_lichen(elb[0] - d * 1.4, elb[1] - 2.0, 1.0, d) if right else ())
        else:
            mass(draw, shape, col, sh=(1.6, 1.2), hi=None, line_col=GAR_INK)
        _gar_fist(draw, fx, fy, col, 0 if up else d, up=up)
        if g.walking and near and lift == 0.0 and step:
            dust(draw, fx + d * 1.0, base - 0.6, 0.42, GAR_GRIT)

    tail = _bez((hip[0] - d * 5.0, hip[1] + 1.0), (hip[0] - d * 13.0, hip[1] - 2.0 + rear * 6.0), (hip[0] - d * 11.6, hip[1] - 10.0 - step * 0.8 + rear * 8.0), 6)
    _gar_tail(draw, tail, GAR_DK)
    (wx, wy) = body(5.4, -18.0)
    _gar_wing(draw, wx + d * 1.6, wy - 0.6, -d, spread * 0.9, _GW_SIDE_FOLD, _GW_SIDE_OPEN, far=True, k=0.94)
    leg(False)
    arm(False)
    trunk = [Poly(spline([body(-6.4, 4.0), body(-8.0, -3.0), body(-4.0, -12.0), body(4.0, -19.2), body(12.0, -20.4), body(16.0, -15.0),
                          body(14.6, -6.0), body(6.0, -0.6), body(0.0, 4.0)], n=4))]
    belly = Poly([body(-4.0, 6.0), body(0.0, 0.4), body(6.0, -3.0), body(12.0, -6.6), body(18.0, -8.0), body(18.0, 8.0)])
    crack = [body(13.4, -12.0), body(11.6, -9.4), body(12.6, -7.0), body(10.8, -4.4)]
    mass(draw, trunk, GAR, sh=(2.4, 2.2), hi=(1.2, 1.2), tone=GAR_DK, hi_tone=GAR_LT, line_col=GAR_INK,
         patches=[(belly, mix(GAR, GAR_LT, 0.35), mix(GAR, GAR_DK, 0.3))])
    _gar_crack_lit(draw, crack, 1.2)
    leg(True)
    _gar_wing(draw, wx, wy, -d, spread, _GW_SIDE_FOLD, _GW_SIDE_OPEN, lichen=not right)
    head = body(19.6, -16.4) if not g.acting else body(18.4, -14.4)
    if g.strike:
        slash(draw, cx + d * 8.0, base - 14.0, 13.0, -70.0 if d > 0 else 250.0, 40.0 if d > 0 else 140.0, GAR_LT, width=3.2, rim=GAR_INK)
    arm(True)
    _gar_head_side(draw, head[0], head[1] + g.k(0.0, walk=abs(step) * 0.8), d, growl=growl, tilt=g.k(0.0, 0.0, -6.0, ready=8.0, strike=-8.0),
                   light=light)
    if g.strike:
        dust(draw, cx + d * 12.6, base - 0.8, 0.7, GAR_GRIT)
        for (u, v, r) in ((18.4, -8.0, 1.2), (9.4, -9.6, 1.0), (20.6, -4.4, 0.9)):
            mass(draw, Poly(oval(cx + d * u, base + v, r * 1.3, r)), GAR, sh=None, hi=None, lw=0.6, line_col=GAR_INK)


def _gargoyle_front(draw, g, cx, base, back):
    step = g.step
    m = -1.0 if back else 1.0       # its left: the camera's right head-on, the camera's left from behind
    rear = g.k(0.0, ready=1.0)
    bx = cx + g.k(0.0, walk=-step * 1.0)
    ty = base - 19.6 + g.k(0.0, -0.2, -0.6, ready=-1.8, strike=1.6, walk=0.0 if g.passing else 0.8)
    spread = g.k(0.45, 0.58, 0.75, ready=1.0, strike=0.9, walk=0.45 + (0.12 if step > 0 else -0.1 if step < 0 else 0.0))
    growl = g.k(0.0, 0.0, 1.6, ready=2.4, strike=2.0)
    light = g.k(1.0, 1.0, 1.25, ready=1.4, strike=1.4)
    hy = ty - 14.4 + g.k(0.0, walk=abs(step) * 0.6, ready=1.6, strike=4.0)

    def wings():
        for s in (-1, 1):
            _gar_wing(draw, bx + s * 6.0, ty - 9.0, s, spread + (step * s * m * 0.08 if g.walking else 0.0), k=0.88, lichen=s == m)

    def haunches(col):
        for s in (-1, 1):
            lift = 1.6 if g.walking and step * s * m < 0 else 0.0
            fx, fy = cx + s * (6.2 + rear * 1.6), base - 2.6 - lift
            if not back:
                for kk in (-1, 1):
                    fang(draw, fx + kk * 2.0 + s * 0.4, fy + 1.4, s * 0.4, 1.6, 0.7, shade(GAR_FANG, 1.2))
            mass(draw, Poly(oval(cx + s * 7.6, base - 9.6 - lift * 0.4 - rear * 1.4, 6.2, 6.8)), col, sh=(1.4, 1.4), hi=None, line_col=GAR_INK)
            mass(draw, Poly(oval(fx, fy, 4.8, 2.5)), col, sh=(0.0, 0.9), hi=None, lw=1.1, line_col=GAR_INK)

    def arms(col, front=True):
        for s in (-1, 1):
            sh_ = (bx + s * 11.0, ty - 5.4)
            sw = step * s * m if g.walking else 0.0
            if g.ready:
                # heaved up beside its horns, the knuckles to the sky
                fx, fy, up = bx + s * 14.4, hy - 5.4, True
                elb = (bx + s * 17.8, ty - 2.4)
            elif g.strike:
                # brought down together on the ground before it
                fx, fy, up = bx + s * 6.6, base - 5.4, False
                elb = (bx + s * 17.0, ty + 2.0)
            else:
                lift = 2.0 if sw > 0 else 0.0
                fx, fy, up = bx + s * 15.0, base - 5.8 - lift, False
                elb = (bx + s * 18.6, (sh_[1] + fy) * 0.5)
            shape = Limb(_bez(sh_, elb, (fx, fy + (2.6 if up else -2.6)), 5), [5.8, 5.7, 5.5, 5.5, 5.7, 5.9], cap0=True)
            mass(draw, shape, col, sh=(1.8, 1.4), hi=(1.0, 1.0) if col == GAR else None, tone=shade(col, 1.6), hi_tone=GAR_LT, line_col=GAR_INK,
                 patches=_lichen(elb[0] - s * 1.2, elb[1] - 2.4, 1.0, s) if s == -m else ())
            if s == m and not g.ready:
                stroke(draw, [(elb[0] - s * 2.6, elb[1] - 1.0), (elb[0] + s * 0.4, elb[1] + 1.0), (elb[0] - s * 1.2, elb[1] + 3.4)], 0.8, GAR_CRACK)
            _gar_fist(draw, fx, fy, col, up=up)
            if g.walking and sw < 0 and front:
                dust(draw, fx, base - 0.6, 0.42, GAR_GRIT)

    def torso(regions=(), lit_=True, col=GAR):
        trunk = [Poly(oval(bx, ty, 11.6, 11.0)), Poly(oval(bx - 9.4, ty - 5.4, 6.8, 6.2)), Poly(oval(bx + 9.4, ty - 5.4, 6.8, 6.2))]
        mass(draw, trunk, col, sh=(2.4, 2.2), hi=(1.2, 1.2) if lit_ else None, tone=GAR_DK, hi_tone=GAR_LT, line_col=GAR_INK, patches=list(regions))

    if back:
        # going away: the wings are most of it, open on its back, the crown and horns over its shoulders, a ridge
        # of spikes down its spine, the tail to the ground between the haunches
        _gar_head_front(draw, bx, hy, back=True)
        arms(GAR_DK, front=False)
        haunches(GAR)
        torso(col=GAR_FAR, regions=[(Poly([(bx - 1.2, ty - 10.0), (bx + 1.2, ty - 10.0), (bx + 0.8, ty + 9.0), (bx - 0.8, ty + 9.0)]), GAR_DK, GAR_DK)])
        wings()
        tail = _bez((bx, ty + 8.0), (bx + m * 1.0, base + 0.6), (bx + m * (10.0 + step * 1.0), base - 2.6), 6)
        _gar_tail(draw, tail, GAR)
        if g.strike:
            dust(draw, bx, base - 0.4, 1.0, GAR_GRIT)
        return
    tail = _bez((bx + m * 6.0, base - 9.0), (bx + m * 19.0, base - 1.6), (bx + m * 20.4, base - 11.0 - step * 0.8 + rear * 4.0), 6)
    _gar_tail(draw, tail, GAR_DK)
    wings()
    haunches(GAR_DK)
    chest = Poly(arc_pts(bx, ty + 1.0, 8.0, 6.0, 0, 180, 12) + [(bx - 8.0, ty - 4.6), (bx + 8.0, ty - 4.6)])
    torso([(chest, mix(GAR, GAR_LT, 0.4), mix(GAR, GAR_DK, 0.2))])
    _gar_crack_lit(draw, [(bx - m * 1.0, ty - 4.0), (bx + m * 1.6, ty - 0.8), (bx - m * 0.6, ty + 2.4), (bx + m * 1.4, ty + 5.6), (bx + m * 0.4, ty + 8.4)])
    if g.strike:
        slash(draw, bx, ty - 2.0, 14.0, 200.0, 340.0, GAR_LT, width=3.0, rim=GAR_INK, squash=0.6)
    if g.ready:
        # the fists up before the horns
        _gar_head_front(draw, bx, hy, growl=growl, light=light)
        arms(GAR)
        return
    arms(GAR)
    _gar_head_front(draw, bx, hy, growl=growl, light=light)
    if g.strike:
        dust(draw, bx - 7.0, base - 0.6, 0.8, GAR_GRIT)
        dust(draw, bx + 7.0, base - 0.6, 0.8, GAR_GRIT)


def draw_mob_gargoyle(draw, ox, oy, direction, frame):
    d, back, base, cx, _ = _setup(ox, oy, direction, frame, bob=STILL)
    g = Gait(frame)
    if d:
        _gargoyle_side(draw, g, cx, base, d)
    else:
        _gargoyle_front(draw, g, cx, base, back)


MOB_NECROPOLIS_DRAW_FUNCTIONS = {
    'mob_bat': draw_mob_bat,
    'mob_skeleton': draw_mob_skeleton,
    'mob_wisp': draw_mob_wisp,
    'mob_gargoyle': draw_mob_gargoyle,
}


def main():
    for name, draw_func in MOB_NECROPOLIS_DRAW_FUNCTIONS.items():
        generate_character(name, draw_func=draw_func)


if __name__ == "__main__":
    main()
