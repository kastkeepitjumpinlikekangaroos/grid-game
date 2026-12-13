#!/usr/bin/env python3
"""The mobs of the Reef (plans/mmo-bigger-world-zone-reef.md; design/mmo.md, *Mobs*): one for each of its five lands, five
things the sea left behind on its floor when it went out at the lowest tide there ever was. It is a zone added since the
nine, so all five of its mobs are here, its first (the Moray) among them.

A mob is a character nobody plays (common/model/roster/Mobs.scala): it has a sheet as every character has, four facings
by eight poses, drawn with the same kit and held to the same rules (scripts/SPRITES.md), and is read at a glance as a
creature of its ground and not as a player. The Reef is full daylight on a pale seabed: the coral forest's pink grit under
branching coral, the kelp woods' stranded weed under brown-green kelp, the drowned city's turquoise mosaics, the wreck
field's dark silt among old timbers, the tide flats' wet sand, mud and pools. Each of the five lays its poses out itself
(`mob_kit`: SPRITES.md, *A mob's own poses*), and is coloured to hold on its own land's ground:

- the Moray, of the coral forest (the zone's first), quick and many: a long eel, olive-green mottled with dark spots, a
  pale throat, a fin running down its back, jaws that hang open on a row of fangs. It slithers in an S along the ground,
  its head raised; sways its head, its jaws working; draws its head back into a coil; and lunges, jaws wide;
- the Sea Urchin, of the kelp woods, quick: a ball of spines, violet going to black, rolling, two bead eyes peering out
  between its spines, its tube feet under it. It rolls, its spines turning; bristles where it stands; draws in and
  bristles longer; and rolls into you spines first;
- the Pufferfish, of the drowned city, quick: a round fish puffed up and floating over its shadow as if the sea were still
  there, sand-yellow spotted brown, its spines out, round eyes, a little puckered mouth, fins fanning. It drifts and bobs;
  puffs up further; and spits a jet of water;
- the Anglerfish, of the wreck field, slow and heavy: a great dark fish out of the deep trench, hauling itself on its
  front fins, a mouth as wide as itself full of needle teeth, its lure on its rod glowing before it. It hauls itself
  along; its lure swings and glows; it rears back, mouth gaping; and lunges, the jaws shutting;
- the Giant Clam, of the tide flats, slow and heavy: a great clam of ridged pale shell on its fleshy foot, its mantle
  between its lips turquoise and spotted, two eyes on stalks. It humps along on its foot; gapes a little and shuts;
  gapes wide; and slams shut forward.

None has the roster's big eye (`ms_eye`): a mob's eyes are beads and lamps.

    python3 scripts/generate_mobs_reef.py    # -> sprites/mob_*.png for these (run from the repo's root)
    python3 scripts/generate_mobs.py         # every mob
"""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from sprite_base import (  # noqa: E402
    Ell, Limb, Poly, burst, creature_setup as _setup, generate_character, glow, mix, shade, stroke, xform,
)
from mob_kit import Gait, bead, brow, dust, fang, frame_at, mass, oval, snap, spline, streaks  # noqa: E402

STILL = (0, 0, 0, 0)     # no bob of the setup's own: a mob that lays its poses out moves itself
WHITE = (250, 246, 236)
WATER_JET = (150, 214, 240)


# ===================================================================
# MORAY -- the coral forest's mob and the zone's first: a long eel, olive-green mottled dark, jaws hanging open on fangs
# ===================================================================

MORAY = (132, 156, 62)
MORAY_DK = (88, 110, 40)
MORAY_LT = (184, 200, 104)
MORAY_SPOT = (58, 72, 30)
MORAY_THROAT = (222, 214, 140)
MORAY_INK = (40, 50, 22)
MOUTH = (120, 40, 50)


def draw_mob_moray(draw, ox, oy, direction, frame):
    d, back, base, cx, _ = _setup(ox, oy, direction, frame, bob=STILL)
    g = Gait(frame)
    step = g.step
    hot = g.ready or g.strike
    wave = g.k(0.0, 0.6, -0.6, ready=0.0, strike=0.0, walk=step * 1.6)
    reach = g.k(0.0, 0.4, -0.4, ready=-5.0, strike=4.0, walk=0.0)
    rise = g.k(16.0, 16.6, 15.6, ready=18.0, strike=13.0, walk=15.0)
    if d:
        # its body along the ground in an S, from its tail behind to its neck rising up to the head before it
        pts = []
        for i in range(9):
            t = i / 8.0
            u = -18.0 + 26.0 * t + reach * t * t
            v = -(2.4 + 1.8 * math.sin(t * 6.0 + wave * 2.0)) if t < 0.62 else -(2.4 + (t - 0.62) / 0.38 * rise)
            pts.append((cx + d * u, base + v))
        wid = [1.0, 1.8, 2.6, 3.2, 3.6, 3.8, 3.8, 3.6, 3.4]
        body = Limb(pts, wid)
        fin = Limb([(x, y - w * 0.9) for (x, y), w in zip(pts[1:7], wid[1:7])], [0.6, 1.1, 1.4, 1.4, 1.1, 0.6])
        mass(draw, fin, MORAY_DK, sh=None, hi=None, lw=0.8, line_col=MORAY_INK)
        mass(draw, body, MORAY, sh=(0.8, 0.9), hi=(0.5, 0.5), lw=1.0, line_col=MORAY_INK, tone=MORAY_DK, hi_tone=MORAY_LT,
             patches=[(Limb([(x, y + w * 0.6) for (x, y), w in zip(pts[2:8], wid[2:8])], [1.0, 1.4, 1.6, 1.6, 1.6, 1.4]),
                       MORAY_THROAT)])
        for i in (2, 3, 4, 5, 6):
            x, y = pts[i]
            Ell(x - d * 0.8, y - 0.8, 0.9, 0.7).draw(draw, fill=MORAY_SPOT)
            Ell(x + d * 1.2, y + 0.6, 0.6, 0.5).draw(draw, fill=MORAY_SPOT)
        hx, hy = pts[-1]
        hx += d * 2.6
        gape = g.k(2.0, 2.6, 1.4, ready=3.4, strike=4.6, walk=2.0)
        head = frame_at(hx, hy, 0.0, d)
        skull = head(spline([(-3.0, -2.6), (2.0, -3.4), (6.6, -1.6), (7.2, 0.0), (2.0, 0.2), (-3.0, 1.0)], n=3))
        jaw = head(spline([(-2.4, 0.6), (2.4, 0.6 + gape * 0.3), (6.2, gape), (5.6, gape + 1.4), (0.0, 2.8)], n=3))
        mass(draw, Poly(head([(-1.6, 0.0), (6.6, 0.0), (6.0, gape + 0.4), (0.0, 1.8)])), MOUTH, sh=None, hi=None, lw=0.6,
             line_col=MORAY_INK)
        for k in range(3):
            fx, fy = head([(1.6 + k * 1.8, 0.0)])[0]
            fang(draw, fx, fy, d * 0.2, 1.1, w=0.5, col=WHITE)
        mass(draw, Poly(jaw), MORAY_THROAT, sh=(0.4, 0.4), hi=None, lw=0.8, line_col=MORAY_INK, tone=MORAY)
        mass(draw, Poly(skull), MORAY, sh=(0.6, 0.6), hi=(0.4, 0.4), lw=0.9, line_col=MORAY_INK, tone=MORAY_DK, hi_tone=MORAY_LT)
        (ex, ey), = head([(2.2, -1.4)])
        bead(draw, ex, ey, 0.9, col=(30, 26, 20), ring=(236, 210, 80))
        if hot:
            brow(draw, ex - d * 1.2, ey - 1.8, ex + d * 1.0, ey - 1.0, w0=0.7, w1=0.3, col=MORAY_INK)
        if g.strike:
            (sx, sy), = head([(7.0, gape * 0.5)])
            snap(draw, sx, sy, 0.0 if d > 0 else 180.0, r=2.6, col=(255, 250, 230))
            streaks(draw, cx - d * 6.0, base - 8.0, 0.0 if d > 0 else 180.0, length=4.0, n=3, gap=2.2, col=WHITE, rim=MORAY_DK)
        return
    # head-on and from behind: its coils on the ground and its neck rising out of them
    coil = [(cx - 9.0, base - 4.4), (cx - 4.0, base - 6.6), (cx + 5.0, base - 6.0), (cx + 9.4, base - 4.0), (cx + 4.0, base - 2.0),
            (cx - 6.0, base - 2.0)]
    mass(draw, Limb(coil + [coil[0]], [3.2] * 7), MORAY, sh=(0.6, 0.8), hi=(0.4, 0.4), lw=1.0, line_col=MORAY_INK,
         tone=MORAY_DK, hi_tone=MORAY_LT)
    for (x, y) in coil[1:5]:
        Ell(x, y - 0.8, 0.9, 0.7).draw(draw, fill=MORAY_SPOT)
    sway = g.k(0.0, 1.0, -1.0, ready=0.0, strike=0.0, walk=step * 1.4)
    up = g.k(0.0, -0.4, 0.4, ready=-2.6, strike=2.4, walk=0.0)
    neck = [(cx + 2.0, base - 5.0), (cx + 1.0 + sway * 0.5, base - 12.0), (cx + sway, base - 19.0 + up)]
    mass(draw, Limb(neck, [3.6, 3.4, 3.4]), MORAY, sh=(0.8, 0.6), hi=(0.5, 0.4), lw=1.0, line_col=MORAY_INK, tone=MORAY_DK,
         hi_tone=MORAY_LT, patches=[] if back else [(Limb([(x, y + 0.4) for (x, y) in neck], [1.6, 1.6, 1.6]), MORAY_THROAT)])
    if back:
        mass(draw, Limb([(x, y) for (x, y) in neck], [1.0, 1.4, 1.2]), MORAY_DK, sh=None, hi=None, lw=0.6, line_col=MORAY_INK)
    hx, hy = neck[-1]
    hy -= 3.0
    mass(draw, Poly(oval(hx, hy, 5.4, 4.8)), MORAY, sh=(0.8, 0.8), hi=(0.5, 0.5), lw=1.0, line_col=MORAY_INK, tone=MORAY_DK,
         hi_tone=MORAY_LT)
    for (u, v) in ((-1.0, -9.0), (1.4, -13.0), (-0.4, -6.0)):
        Ell(neck[0][0] + u + sway * 0.3, base + v - 2.0, 0.9, 0.7).draw(draw, fill=MORAY_SPOT)
    if not back:
        gape = g.k(1.6, 2.0, 1.2, ready=2.6, strike=3.6)
        mass(draw, Poly(oval(hx, hy + 2.6, 3.4, gape)), MOUTH, sh=None, hi=None, lw=0.7, line_col=MORAY_INK)
        for k in (-2.0, -0.7, 0.7, 2.0):
            fang(draw, hx + k, hy + 2.6 - gape + 0.4, 0.0, 1.1, w=0.45, col=WHITE)
        for s in (-1, 1):
            bead(draw, hx + s * 2.8, hy - 1.6, 0.95, col=(30, 26, 20), ring=(236, 210, 80))
        if g.strike:
            snap(draw, hx, hy + 5.0, 90.0, r=3.0, col=(255, 250, 230))
    else:
        Ell(hx - 1.2, hy - 1.4, 0.9, 0.7).draw(draw, fill=MORAY_SPOT)


# ===================================================================
# SEA URCHIN -- the kelp woods' mob: a rolling ball of violet spines, two bead eyes peering out between them
# ===================================================================

URCHIN = (112, 62, 138)
URCHIN_DK = (66, 34, 86)
URCHIN_LT = (176, 120, 206)
SPINE = (86, 44, 110)
SPINE_TIP = (214, 168, 236)
URCHIN_INK = (34, 16, 46)
TUBE = (232, 170, 196)


def draw_mob_sea_urchin(draw, ox, oy, direction, frame):
    d, back, base, cx, _ = _setup(ox, oy, direction, frame, bob=STILL)
    g = Gait(frame)
    step = g.step
    hot = g.ready or g.strike
    r = 7.0 + g.k(0.0, 0.2, -0.2, ready=-0.8, strike=0.4)
    bounce = g.k(0.0, -0.4, 0.0, ready=0.6, strike=-1.6, walk=(-1.4 if g.passing else 0.0))
    bx = cx + (d * g.k(0.0, ready=-1.6, strike=4.0, walk=step * 0.6) if d else step * 0.8)
    long = g.k(5.0, 5.4, 5.0, ready=7.6, strike=8.0, walk=4.6)
    by = base - r * 0.85 - long * 0.62 + bounce
    spin = g.k(0.0, 4.0, -4.0, ready=-8.0, strike=20.0, walk=frame * 15.0) * (d or 1)
    Ell(cx, base - 0.4, r + 1.6, 1.8).draw(draw, fill=(30, 22, 30, 90))
    # the spines behind, dark, then the ball, then the spines in front, lit at their tips
    spines = []
    for i in range(18):
        a = math.radians(spin + i * 20.0)
        ln = long * (0.85 + 0.3 * ((i * 7) % 5) / 4.0) * (1.0 - 0.45 * max(0.0, math.sin(a)))
        spines.append((a, ln))
    for (a, ln) in spines:
        if math.sin(a) < -0.2:
            x0, y0 = bx + math.cos(a) * r * 0.8, by + math.sin(a) * r * 0.8
            stroke(draw, [(x0, y0), (x0 + math.cos(a) * ln, y0 + math.sin(a) * ln)], 1.6, URCHIN_INK)
            stroke(draw, [(x0, y0), (x0 + math.cos(a) * ln, y0 + math.sin(a) * ln)], 0.8, SPINE)
    mass(draw, Poly(oval(bx, by, r, r * 0.92)), URCHIN, sh=(1.4, 1.4), hi=(0.8, 0.8), lw=1.0, line_col=URCHIN_INK,
         tone=URCHIN_DK, hi_tone=URCHIN_LT)
    for i in range(6):
        a = math.radians(spin * 0.5 + i * 60.0)
        stroke(draw, [(bx + math.cos(a) * r * 0.3, by + math.sin(a) * r * 0.3), (bx + math.cos(a) * r * 0.9, by + math.sin(a) * r * 0.85)],
               0.6, URCHIN_DK)
    for (a, ln) in spines:
        if math.sin(a) >= -0.2:
            x0, y0 = bx + math.cos(a) * r * 0.85, by + math.sin(a) * r * 0.85
            tip = (x0 + math.cos(a) * ln, y0 + math.sin(a) * ln * 0.9)
            stroke(draw, [(x0, y0), tip], 1.7, URCHIN_INK)
            stroke(draw, [(x0, y0), tip], 0.9, SPINE)
            Ell(tip[0], tip[1], 0.55, 0.55).draw(draw, fill=SPINE_TIP)
    if not back:
        ex = bx + (d * 3.0 if d else 0.0)
        for s in ((-1, 1) if not d else (1,)):
            x = ex + (s * 2.4 if not d else 0.0)
            bead(draw, x, by - 1.6, 1.1 if not hot else 0.9, col=(250, 230, 120), ring=URCHIN_INK, glint=WHITE)
            Ell(x, by - 1.6, 0.4, 0.7).draw(draw, fill=(30, 20, 30))
        if hot:
            for s in ((-1, 1) if not d else (1,)):
                x = ex + (s * 2.4 if not d else 0.0)
                brow(draw, x - (s * 1.6 if not d else d * 1.6), by - 4.0, x + (s * 0.8 if not d else d * 0.8), by - 3.0, w0=0.8,
                     w1=0.3, col=URCHIN_INK)
    if g.strike:
        tx = bx + (d * (r + long) if d else 0.0)
        ty = by + (0.0 if d else r + 2.0)
        snap(draw, tx, ty, (0.0 if d > 0 else 180.0) if d else 90.0, r=3.0, col=(255, 240, 250))
        if d:
            streaks(draw, bx - d * (r + 2.0), by, 0.0 if d > 0 else 180.0, length=3.6, n=3, gap=2.4, col=WHITE, rim=URCHIN_DK)


# ===================================================================
# PUFFERFISH -- the drowned city's mob: a round fish puffed up and floating over its shadow, spines out, spitting water
# ===================================================================

PUFF = (226, 196, 96)
PUFF_DK = (176, 140, 56)
PUFF_LT = (250, 232, 156)
PUFF_BELLY = (248, 240, 214)
PUFF_SPOT = (126, 92, 46)
PUFF_FIN = (238, 160, 90)
PUFF_INK = (86, 58, 26)


def draw_mob_pufferfish(draw, ox, oy, direction, frame):
    d, back, base, cx, _ = _setup(ox, oy, direction, frame, bob=STILL)
    g = Gait(frame)
    step = g.step
    hot = g.ready or g.strike
    r = g.k(7.2, 7.6, 7.0, ready=8.8, strike=7.6, walk=7.2)
    up = g.k(0.0, -0.8, 0.8, ready=-1.4, strike=0.6, walk=(-1.2 if g.passing else 0.6))
    bx = cx + (d * g.k(0.0, ready=-1.4, strike=1.4, walk=step * 0.6) if d else step * 1.0)
    by = base - 19.0 + up
    Ell(cx, base - 0.4, r + 0.6, 1.8).draw(draw, fill=(30, 22, 30, 90))
    fan = (frame % 2) * 1.6
    # its tail fin behind, fanning
    if d:
        tx = bx - d * (r + 1.0)
        tail = [(tx + d * 1.0, by - 1.0), (tx - d * (5.0 + fan * 0.5), by - 4.4), (tx - d * (4.0 + fan * 0.3), by), (tx - d * (5.0 + fan * 0.5), by + 4.4),
                (tx + d * 1.0, by + 1.0)]
        mass(draw, Poly(spline(tail, n=3)), PUFF_FIN, sh=None, hi=None, lw=0.8, line_col=PUFF_INK)
    elif back:
        tail = [(bx - 1.0, by + 2.0), (bx - 4.4, by + r + 2.6), (bx, by + r + 1.6), (bx + 4.4, by + r + 2.6), (bx + 1.0, by + 2.0)]
        mass(draw, Poly(spline(tail, n=3)), PUFF_FIN, sh=None, hi=None, lw=0.8, line_col=PUFF_INK)
    # the body, round, spines all over its rim
    for i in range(16):
        a = math.radians(i * 22.5 + 8.0)
        x0, y0 = bx + math.cos(a) * r * 0.9, by + math.sin(a) * r * 0.86
        ln = 2.0 + (1.4 if hot else 0.0)
        stroke(draw, [(x0, y0), (x0 + math.cos(a) * ln, y0 + math.sin(a) * ln)], 1.4, PUFF_INK)
        stroke(draw, [(x0, y0), (x0 + math.cos(a) * ln * 0.9, y0 + math.sin(a) * ln * 0.9)], 0.7, PUFF_LT)
    belly = [] if back else [(Poly(oval(bx + (d * 0.6 if d else 0.0), by + r * 0.42, r * 0.78, r * 0.5)), PUFF_BELLY)]
    mass(draw, Poly(oval(bx, by, r, r * 0.94)), PUFF, sh=(1.4, 1.4), hi=(0.9, 0.9), lw=1.1, line_col=PUFF_INK, tone=PUFF_DK,
         hi_tone=PUFF_LT, patches=belly, gloss=(bx - r * 0.35, by - r * 0.45, r * 0.32, r * 0.2))
    for (u, v) in ((-3.6, -3.0), (0.6, -4.6), (3.4, -2.0), (-1.4, -1.0), (2.0, 1.2) if back else (-4.6, 0.6)):
        Ell(bx + u * (r / 7.2) * (d or 1), by + v * (r / 7.2), 0.9, 0.75).draw(draw, fill=PUFF_SPOT)
    # its side fins, fanning
    for s in ((-1, 1) if not d else (1,)):
        fx = bx + (s * (r - 0.6) if not d else -d * 1.4)
        fy = by + 1.0
        fin = [(fx, fy - 1.4), (fx + (s * (3.0 + fan) if not d else -d * (2.4 + fan)), fy - 1.0), (fx + (s * (3.4 + fan) if not d else -d * (3.0 + fan)), fy + 1.8),
               (fx, fy + 1.4)]
        mass(draw, Poly(fin), PUFF_FIN, sh=None, hi=None, lw=0.7, line_col=PUFF_INK)
    if not back:
        ex = bx + (d * 2.8 if d else 0.0)
        for s in ((-1, 1) if not d else (1,)):
            x = ex + (s * 2.8 if not d else 0.0)
            bead(draw, x, by - 2.0, 1.5 if not hot else 1.2, col=(36, 30, 40), ring=WHITE)
            if hot:
                brow(draw, x - (s * 1.8 if not d else d * 1.8), by - 4.6, x + (s * 0.8 if not d else d * 0.8), by - 3.8, w0=0.8,
                     w1=0.3, col=PUFF_INK)
        mx, my = bx + (d * (r - 0.6) if d else 0.0), by + (1.6 if d else 2.4)
        pucker = g.k(1.0, 1.2, 0.8, ready=0.7, strike=1.6)
        mass(draw, Poly(oval(mx, my, 1.4 * pucker, 1.1 * pucker)), (196, 96, 80), sh=None, hi=None, lw=0.7, line_col=PUFF_INK)
        if g.strike:
            # a jet of water out of its mouth, beads of it flying
            jx = mx + (d * 7.0 if d else 0.0)
            jy = my + (0.0 if d else 7.0)
            stroke(draw, [(mx, my), (jx, jy)], 2.6, shade(WATER_JET, 1.6))
            stroke(draw, [(mx, my), (jx, jy)], 1.6, WATER_JET)
            for k in range(3):
                Ell(jx + (d * (1.2 + k * 1.4) if d else (k - 1) * 1.6), jy + (k - 1) * 1.4 if d else jy + 1.2 + k * 0.6, 0.8, 0.8).draw(
                    draw, fill=WATER_JET)
            snap(draw, jx, jy, (0.0 if d > 0 else 180.0) if d else 90.0, r=2.6, col=(230, 246, 255))


# ===================================================================
# ANGLERFISH -- the wreck field's mob: a great dark fish hauling itself on its fins, its lure glowing before it
# ===================================================================

ANGLER = (92, 70, 96)
ANGLER_DK = (58, 42, 64)
ANGLER_LT = (138, 112, 140)
ANGLER_BELLY = (150, 128, 140)
ANGLER_INK = (28, 18, 32)
LURE = (170, 255, 214)
LURE_HOT = (236, 255, 246)
GULLET = (110, 30, 50)
NEEDLE = (236, 232, 214)


def draw_mob_anglerfish(draw, ox, oy, direction, frame):
    d, back, base, cx, _ = _setup(ox, oy, direction, frame, bob=STILL)
    g = Gait(frame)
    step = g.step
    hot = g.ready or g.strike
    lunge = g.k(0.0, 0.0, 0.6, ready=-3.0, strike=2.4, walk=step * 0.8)
    rear = g.k(0.0, -0.4, 0.4, ready=-3.6, strike=1.6, walk=(-1.2 if g.passing else 0.0))
    gape = g.k(3.0, 3.6, 2.4, ready=7.0, strike=1.2, walk=3.0)
    sway = g.k(0.0, 2.0, -2.0, ready=-3.0, strike=0.0, walk=step * 2.0)
    bx = cx + (d * lunge if d else 0.0)
    by = base - 11.0 + rear
    w, h = 15.0, 10.0
    # its tail behind, a ragged fan
    if d:
        tx = bx - d * w
        tail = [(tx + d * 2.0, by - 3.0), (tx - d * 7.0, by - 8.0), (tx - d * 5.0, by - 1.0), (tx - d * 7.4, by + 5.0), (tx + d * 2.0, by + 3.0)]
        mass(draw, Poly(spline(tail, n=3)), ANGLER_DK, sh=None, hi=None, lw=0.9, line_col=ANGLER_INK)
    # the front fins it hauls itself on, planted on the ground
    for s in ((-1, 1) if not d else (-1, 1)):
        near = not d or s == 1
        fx = bx + (s * (w - 3.0) if not d else d * (2.0 + s * 3.0 + step * s * 2.0))
        fin = [(fx, by + 2.0), (fx + (s * 4.0 if not d else d * 4.4), base - 0.4), (fx - (s * 2.0 if not d else d * 1.0), base),
               (fx - (s * 1.0 if not d else d * 2.0), by + 4.0)]
        mass(draw, Poly(fin), ANGLER if near else ANGLER_DK, sh=(0.6, 0.6), hi=None, lw=0.9, line_col=ANGLER_INK, tone=ANGLER_DK)
    # its body: a great round head that is mostly mouth, warty, a pale belly
    if d:
        body = spline([(-w, -3.0), (-w + 4.0, -9.0), (0.0, -11.0), (w - 2.0, -8.0), (w + 1.0, -1.0), (w - 2.0, 6.0), (0.0, 9.0),
                       (-w + 4.0, 6.0)], n=4)
        body = [(bx + d * u, by + v) for (u, v) in body]
    else:
        body = oval(bx, by - 1.0, w, h)
    belly = [] if back else [(Poly(oval(bx - (d * 2.0 if d else 0.0), by + 5.0, w * 0.7, 3.6)), ANGLER_BELLY)]
    mass(draw, Poly(body), ANGLER, sh=(1.6, 1.6), hi=(1.0, 1.0), lw=1.2, line_col=ANGLER_INK, tone=ANGLER_DK, hi_tone=ANGLER_LT,
         patches=belly)
    for (u, v) in ((-8.0, -6.0), (-2.0, -9.0), (5.0, -7.0), (-10.0, 1.0)):
        Ell(bx + (d * u if d else u), by + v, 0.9, 0.7).draw(draw, fill=ANGLER_LT)
    # the lure on its rod, out over its brow and before it, glowing
    rx0, ry0 = bx + (d * 4.0 if d else 0.0), by - 10.0
    lx = rx0 + (d * (11.0 + sway) if d else sway)
    ly = ry0 - (6.0 if d else 9.0) + (abs(sway) * 0.4)
    stroke(draw, [(rx0, ry0), (rx0 + (d * 4.0 if d else sway * 0.3), ry0 - 8.0), (lx, ly)], 1.6, ANGLER_INK)
    stroke(draw, [(rx0, ry0), (rx0 + (d * 4.0 if d else sway * 0.3), ry0 - 8.0), (lx, ly)], 0.8, ANGLER_LT)
    pulse = g.k(1.0, 1.15, 0.9, ready=1.25, strike=1.3)
    glow(draw, lx, ly + 1.6, 5.0 * pulse, LURE, strength=0.75)
    mass(draw, Poly(oval(lx, ly + 1.6, 2.0 * pulse, 2.2 * pulse)), LURE, sh=None, hi=None, lw=0.8, line_col=(60, 130, 110))
    Ell(lx - 0.5, ly + 1.0, 0.8, 0.8).draw(draw, fill=LURE_HOT)
    if back:
        return
    # the mouth: a wide gape across its front, needle teeth top and bottom, its gullet dark
    if d:
        mx, my = bx + d * (w - 1.0), by + 0.6
        mouth = [(mx - d * 9.0, my - 0.4), (mx + d * 1.4, my - gape * 0.5 - 0.6), (mx + d * 1.0, my + gape * 0.5 + 0.6), (mx - d * 7.0, my + 1.6)]
        mass(draw, Poly(mouth), GULLET, sh=None, hi=None, lw=0.9, line_col=ANGLER_INK)
        for k in range(4):
            x = mx - d * (1.0 + k * 2.0)
            fang(draw, x, my - gape * 0.5 + 0.2 + k * 0.2, d * 0.3, 1.8, w=0.55, col=NEEDLE)
            fang(draw, x - d * 1.0, my + gape * 0.5 - 0.2, -d * 0.2, -1.6, w=0.5, col=NEEDLE)
        ex, ey = bx + d * 6.0, by - 5.0
        bead(draw, ex, ey, 1.2, col=(30, 26, 30), ring=(200, 220, 120))
        if hot:
            brow(draw, ex - d * 1.6, ey - 2.4, ex + d * 1.2, ey - 1.4, w0=0.9, w1=0.4, col=ANGLER_INK)
        if g.strike:
            snap(draw, mx + d * 1.0, my, 0.0 if d > 0 else 180.0, r=3.2, col=(255, 250, 236), lines=True)
            streaks(draw, bx - d * (w + 2.0), by - 4.0, 0.0 if d > 0 else 180.0, length=4.4, n=3, gap=2.6, col=WHITE, rim=ANGLER_DK)
    else:
        mx, my = bx, by + 2.0
        mass(draw, Poly(oval(mx, my, 10.0, gape * 0.7 + 0.8)), GULLET, sh=None, hi=None, lw=0.9, line_col=ANGLER_INK)
        for k in range(-4, 5):
            fang(draw, mx + k * 2.1, my - gape * 0.7 - 0.2, 0.0, 2.0 - abs(k) * 0.15, w=0.5, col=NEEDLE)
            fang(draw, mx + k * 2.1 + 1.0, my + gape * 0.7 + 0.2, 0.0, -1.6 + abs(k) * 0.12, w=0.45, col=NEEDLE)
        for s in (-1, 1):
            bead(draw, bx + s * 6.0, by - 6.0, 1.2, col=(30, 26, 30), ring=(200, 220, 120))
            if hot:
                brow(draw, bx + s * 7.6, by - 8.6, bx + s * 4.6, by - 7.4, w0=0.9, w1=0.4, col=ANGLER_INK)
        if g.strike:
            snap(draw, mx, my + 4.0, 90.0, r=4.0, col=(255, 250, 236), lines=True)


# ===================================================================
# GIANT CLAM -- the tide flats' mob: a great ridged clam on its fleshy foot, its mantle turquoise and spotted
# ===================================================================

SHELL = (200, 196, 210)
SHELL_DK = (150, 144, 168)
SHELL_LT = (236, 234, 242)
SHELL_INK = (64, 58, 80)
MANTLE = (52, 172, 188)
MANTLE_DK = (30, 120, 140)
MANTLE_SPOT = (180, 240, 236)
FOOT = (232, 176, 160)
FOOT_DK = (196, 130, 118)


def _clam_valve(draw, x, y, w, hgt, up, d, col, dk, lt, ink):
    """One valve of the clam: a fan of ridges, its lip waved, `up` the upper one (its lip down) or the lower (its lip
    up); returns its outline."""
    s = -1.0 if up else 1.0
    pts = []
    n = 14
    for i in range(n + 1):
        t = i / float(n)
        a = math.pi * t
        rx = x - w + 2.0 * w * t
        wav = 1.0 * math.sin(t * math.pi * 7.0)
        ry = y + s * (hgt * math.sin(a)) * -1.0
        pts.append((rx, ry + wav * (0.0 if i in (0, n) else 1.0)))
    hinge = (x - (d * w * 0.7 if d else 0.0), y + s * hgt * 1.1)
    shape = Poly(spline(pts + [hinge], n=2))
    mass(draw, shape, col, sh=(1.2, 1.2), hi=(0.8, 0.8), lw=1.1, line_col=ink, tone=dk, hi_tone=lt)
    for k in range(5):
        t = (k + 1) / 6.0
        px, py = x - w + 2.0 * w * t, y + s * (hgt * math.sin(math.pi * t)) * -1.0
        stroke(draw, [hinge, (px * 0.15 + hinge[0] * 0.85, py * 0.15 + hinge[1] * 0.85), (px, py)], 0.6, dk)
    return shape


def draw_mob_giant_clam(draw, ox, oy, direction, frame):
    d, back, base, cx, _ = _setup(ox, oy, direction, frame, bob=STILL)
    g = Gait(frame)
    step = g.step
    hot = g.ready or g.strike
    hump = g.k(0.0, 0.0, -0.4, ready=-1.6, strike=1.6, walk=(-2.4 if g.passing else 0.0))
    gape = g.k(2.6, 3.6, 1.4, ready=8.0, strike=0.4, walk=2.0)
    bx = cx + (d * g.k(0.0, ready=-1.4, strike=2.4, walk=step * 1.0) if d else step * 1.0)
    by = base - 12.0 + hump
    w = 15.0
    # its foot, out under it on the sand, humped as it goes
    if d:
        foot = [(bx - d * 10.0, base - 0.6), (bx - d * 4.0, base - 4.0 + hump * 0.5), (bx + d * 8.0, base - 3.0), (bx + d * 13.0, base - 0.4),
                (bx, base + 1.0)]
    else:
        foot = [(bx - 11.0, base - 0.4), (bx - 6.0, base - 3.6 + hump * 0.4), (bx + 6.0, base - 3.6 + hump * 0.4), (bx + 11.0, base - 0.4),
                (bx, base + 1.2)]
    mass(draw, Poly(spline(foot, n=3)), FOOT, sh=(0.8, 0.8), hi=(0.5, 0.5), lw=1.0, line_col=SHELL_INK, tone=FOOT_DK)
    # the lower valve, the mantle in the gape, the upper valve over it
    lower = _clam_valve(draw, bx, by + 1.0, w, 7.0, False, d, SHELL_DK if back else SHELL, SHELL_DK, SHELL_LT, SHELL_INK)
    if not back and gape > 0.6:
        mantle = Poly(spline([(bx - w + 2.0, by + 0.6), (bx - w * 0.5, by - gape * 0.7), (bx, by - gape), (bx + w * 0.5, by - gape * 0.7),
                              (bx + w - 2.0, by + 0.6), (bx, by + 1.6)], n=3))
        mass(draw, mantle, MANTLE, sh=(0.6, 0.6), hi=None, lw=0.9, line_col=MANTLE_DK, tone=MANTLE_DK)
        for k in range(-3, 4):
            Ell(bx + k * 3.6, by - gape * 0.4 + (k % 2) * 0.8, 0.8, 0.6).draw(draw, fill=MANTLE_SPOT)
        # two eyes on stalks peering out over the lip
        for s in (-1, 1):
            ex = bx + s * 4.0 + (d * 2.0 if d else 0.0)
            ey = by - gape - 2.0
            stroke(draw, [(ex, by - gape * 0.6), (ex, ey)], 1.2, MANTLE_DK)
            bead(draw, ex, ey, 1.2, col=(30, 26, 30), ring=(250, 236, 140))
            if hot:
                brow(draw, ex - s * 1.4, ey - 2.4, ex + s * 0.8, ey - 1.8, w0=0.8, w1=0.3, col=SHELL_INK)
    upper = _clam_valve(draw, bx, by - gape, w, 9.0, True, d, SHELL, SHELL_DK, SHELL_LT, SHELL_INK)
    for (u, v) in ((-7.0, -5.0), (5.0, -7.0), (0.0, -9.0)):
        Ell(bx + u, by - gape + v, 1.0, 0.7).draw(draw, fill=(214, 206, 180))
    if g.strike:
        sx = bx + (d * (w + 0.6) if d else 0.0)
        sy = by - 1.0 + (0.0 if d else 4.0)
        snap(draw, sx, sy, (0.0 if d > 0 else 180.0) if d else 90.0, r=3.4, col=(255, 250, 236), lines=True)
        dust(draw, bx, base - 0.6, k=0.9, col=(226, 214, 190), spread=1.1)


MOB_REEF_DRAW_FUNCTIONS = {
    "mob_moray": draw_mob_moray,
    "mob_sea_urchin": draw_mob_sea_urchin,
    "mob_pufferfish": draw_mob_pufferfish,
    "mob_anglerfish": draw_mob_anglerfish,
    "mob_giant_clam": draw_mob_giant_clam,
}


def main():
    for name, draw_func in MOB_REEF_DRAW_FUNCTIONS.items():
        generate_character(name, draw_func=draw_func)
    print(f"\nGenerated {len(MOB_REEF_DRAW_FUNCTIONS)} mob sprites.")


if __name__ == "__main__":
    main()
