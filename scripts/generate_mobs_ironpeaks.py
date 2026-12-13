#!/usr/bin/env python3
"""The mobs of the Ironpeaks (plans/mmo-bigger-world-zone-ironpeaks.md; design/mmo.md, *Mobs*): one for each of its five
lands, five things that live where the mountains are worked, or that the working woke. It is a zone added since the nine,
so all five of its mobs are here, its first (the Kobold Miner) among them.

A mob is a character nobody plays (common/model/roster/Mobs.scala): it has a sheet as every character has, four facings
by eight poses, drawn with the same kit and held to the same rules (scripts/SPRITES.md), and is read at a glance as a
creature of its ground and not as a player. The Ironpeaks are a cold overcast lit by forges: the quarry's bare earth and
pale bedrock, the slag heaps' near-black clinker, the forge vale's cobbles and slag, the pine steeps' needles and dark
firs, the giants' causeway's dark hexagons. Each of the five lays its poses out itself (`mob_kit`: SPRITES.md, *A mob's
own poses*), and is coloured to hold on its own land's ground:

- the Kobold Miner, of the quarry (the zone's first), quick and many: a small rust-red kobold, a dog's snout and a
  lizard's tail, in a dented iron helmet with a candle stub burning on its brim, a sack of ore on its back, a pick in both
  hands. It scuttles; looks about with the candle guttering; swings the pick up over its head; and brings it down;
- the Rust Wasp, of the slag heaps, quick: a wasp of riveted iron plates gone orange with rust, banded dark, two sheets
  of tin for wings a-blur, lamp-yellow eyes, a drill for a sting. It hangs in the air over its shadow; curls its drill
  under; and drives it in;
- the Runaway Cart, of the forge vale, quick: an ore cart of iron bands on four wheels, heaped with ore, two lamps for
  eyes and a jagged iron lip for a mouth. It rocks as it rolls, its wheels' spokes turning; rears on its back wheels;
  and slams down and forward;
- the Cave Bear, of the pine steeps, slow and heavy: a huge grey-brown bear, a pale muzzle, a ridge of shaggy fur along
  its back, claws like picks. It lumbers on all fours; lifts its head to sniff; rears up on its hind legs; and swipes;
- the Rock Troll, of the giants' causeway, slow and heavy: it fills the frame, hunched, of grey stone gone mossy on its
  shoulders, a lumpy nose, small eyes under a ledge of brow, fists like boulders. It plods; scratches its head; lifts a
  fist; and brings it down, dust flying where it lands.

None has the roster's big eye (`ms_eye`): a mob's eyes are beads, slits and lamps.

    python3 scripts/generate_mobs_ironpeaks.py    # -> sprites/mob_*.png for these (run from the repo's root)
    python3 scripts/generate_mobs.py              # every mob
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
FLAME = (255, 196, 90)
FLAME_HOT = (255, 244, 200)
IRON = (96, 104, 116)
IRON_DK = (60, 64, 76)
IRON_LT = (150, 160, 172)


def _flame(draw, x, y, k=1.0, flick=0.0):
    """A candle's flame standing on (x, y): a soft glow, a teardrop of gold, a white heart."""
    glow(draw, x, y - 2.0 * k, 5.0 * k, FLAME, strength=0.7)
    Poly([(x - 1.3 * k, y), (x + 1.3 * k, y), (x + 0.6 * k + flick, y - 2.6 * k), (x + flick * 1.4, y - 4.6 * k),
          (x - 0.6 * k + flick, y - 2.6 * k)]).draw(draw, fill=FLAME)
    Ell(x + flick * 0.4, y - 1.4 * k, 0.6 * k, 0.9 * k).draw(draw, fill=FLAME_HOT)


# ===================================================================
# KOBOLD MINER -- the quarry's mob and the zone's first: a small rust-red kobold in a dented helmet with a candle on it,
# a sack of ore on its back, a pick in both hands
# ===================================================================

KOBOLD = (196, 92, 58)
KOBOLD_DK = (146, 58, 40)
KOBOLD_LT = (232, 138, 94)
KOBOLD_BELLY = (236, 196, 146)
KOBOLD_INK = (82, 34, 28)
SACK = (176, 146, 102)
SACK_DK = (132, 104, 70)
ORE = (120, 116, 124)
HAFT = (150, 104, 62)


def _pick(draw, x0, y0, ang, ln=13.0, k=1.0):
    """A miner's pick held at (x0, y0), its haft out at `ang` degrees (0 up, positive to the right), its iron head across
    the haft's end, one point long and one short."""
    a = math.radians(ang)
    ex, ey = x0 + math.sin(a) * ln * k, y0 - math.cos(a) * ln * k
    stroke(draw, [(x0, y0), (ex, ey)], 2.2 * k, KOBOLD_INK)
    stroke(draw, [(x0, y0), (ex, ey)], 1.4 * k, HAFT)
    head = xform([(-6.2, 0.0), (-4.0, -1.4), (0.0, -1.6), (4.6, -1.2), (6.6, 0.6), (4.0, 0.4), (0.0, 0.8), (-4.0, 0.8)], ex, ey, ang, k)
    mass(draw, Poly(head), IRON, sh=(0.6, 0.6), hi=(0.4, 0.4), lw=0.9, line_col=IRON_DK, tone=IRON_DK, hi_tone=IRON_LT)
    return ex, ey


def draw_mob_kobold_miner(draw, ox, oy, direction, frame):
    d, back, base, cx, _ = _setup(ox, oy, direction, frame, bob=STILL)
    g = Gait(frame)
    step = g.step
    hot = g.ready or g.strike
    hop = g.k(0.0, -0.4, -1.0, ready=-1.2, strike=0.6, walk=(-2.2 if g.passing else -0.4))
    lean = g.k(0.0, 0.0, 4.0, ready=-10.0, strike=14.0, walk=10.0)
    bx = cx + (d * g.k(0.0, ready=-1.2, strike=2.6) if d else 0.0)
    at = frame_at(bx, base - 9.0 + hop, d * lean if d else 0.0, d or 1)
    flick = g.k(0.0, 0.6, -0.8, ready=-1.0, strike=1.6, walk=-step * 0.8)
    # its tail, out behind: a lizard's, tapering
    if d or back:
        tu = -d * 5.0 if d else 0.0
        tail = at([(tu, 0.0), (tu - (d * 6.0 if d else 0.0), 3.0 + step), (tu - (d * 10.0 if d else -1.0), 4.6),
                   (tu - (d * 13.0 if d else -2.6), 3.0 - step)])
        mass(draw, Limb(tail, [2.4, 2.0, 1.4, 0.7]), KOBOLD_DK, sh=None, hi=None, lw=0.9, line_col=KOBOLD_INK)
    # its legs: two short bent hind legs, scuttling, clawed feet
    for s in (-1, 1):
        fwd = (step * s * 3.2 if g.walking else 0.0)
        u = (s * 3.0 if not d else s * 1.4 + fwd)
        near = not (d and s == -1)
        leg = at([(u * 0.8, 0.0), (u + (d * 2.0 if d else s * 0.8), 4.0), (u + (d * 0.6 if d else s * 1.2), 8.2)])
        mass(draw, Limb(leg, [2.2, 1.9, 1.6]), KOBOLD if near else KOBOLD_DK, sh=(0.5, 0.5), hi=None, lw=0.9, line_col=KOBOLD_INK,
             tone=KOBOLD_DK)
        (fx, fy), = at([(u + (d * 1.6 if d else s * 1.4), 8.6)])
        mass(draw, Poly(oval(fx, fy, 2.4, 1.2)), KOBOLD_DK, sh=None, hi=None, lw=0.7, line_col=KOBOLD_INK)
    # the sack of ore on its back (seen over its shoulder from the front, whole from behind)
    if back or d:
        su = -d * 4.6 if d else 0.0
        sack = at(spline([(su - 4.6, -2.0), (su - 5.4, -9.0), (su - 2.0, -13.6), (su + 2.6, -13.0), (su + 5.0, -8.0), (su + 4.0, -1.6)], n=3))
        mass(draw, Poly(sack), SACK, sh=(1.0, 1.0), hi=(0.6, 0.6), lw=1.0, line_col=KOBOLD_INK, tone=SACK_DK)
        for (lu, lv) in ((su - 1.6, -13.6), (su + 1.4, -14.4)):
            (lx, ly), = at([(lu, lv)])
            mass(draw, Poly(oval(lx, ly, 1.8, 1.4)), ORE, sh=None, hi=(0.4, 0.4), lw=0.7, line_col=IRON_DK)
    # its body: a round belly, scaled back
    body = [(-5.0, 0.0), (-5.6, -6.0), (-4.2, -11.0), (4.2, -11.0), (5.6, -6.0), (5.0, 0.0), (0.0, 1.4)]
    belly = [] if back else [(Poly(at(spline([(-3.0, -1.0), (-3.4, -6.0), (-2.0, -9.0), (2.0, -9.0), (3.4, -6.0), (3.0, -1.0)], n=3))),
                              KOBOLD_BELLY)]
    mass(draw, Poly(at(spline(body, n=3))), KOBOLD, sh=(1.2, 1.2), hi=(0.8, 0.8), lw=1.1, line_col=KOBOLD_INK, tone=KOBOLD_DK,
         hi_tone=KOBOLD_LT, patches=belly)
    if not back and not d:
        stroke(draw, at([(-5.0, -10.0), (4.0, -1.0)]), 1.2, SACK_DK)     # the sack's strap across its chest
    # the pick, in both hands: held across it, raised over its head, swung down
    ang = g.k(30.0, 26.0, 40.0, ready=-150.0 if not d else -20.0, strike=100.0, walk=30.0 + step * 6.0)
    if d:
        ang = d * g.k(40.0, 36.0, 50.0, ready=-30.0, strike=120.0, walk=40.0 + step * 6.0)
    (hx, hy), = at([((d * 4.0 if d else 3.0), -7.0 + g.k(0.0, ready=-4.0, strike=1.0))])
    if not back:
        _pick(draw, hx, hy, ang, 12.0)
    for s in ((-1, 1) if not d else (1,)):
        (sx, sy), = at([((s * 4.4 if not d else d * 1.6), -9.6)])
        mass(draw, Limb([(sx, sy), ((sx + hx) / 2.0, (sy + hy) / 2.0 + 1.0), (hx, hy)], [1.6, 1.4, 1.3]), KOBOLD, sh=None, hi=None,
             lw=0.9, line_col=KOBOLD_INK)
        mass(draw, Poly(oval(hx, hy, 1.6, 1.4)), KOBOLD_LT, sh=None, hi=None, lw=0.7, line_col=KOBOLD_INK)
    if back:
        _pick(draw, hx, hy, ang, 12.0)
    # its head: a dog's snout, small horns, a dented iron helmet with a candle on its brim
    hd = (d * 2.6 if d else 0.0)
    (qx, qy), = at([(hd, -16.6)])
    snout = [] if back else [(Poly(oval(qx + (d * 5.0 if d else 0.0), qy + 1.8, 3.6 if d else 2.8, 2.4)), KOBOLD_LT)]
    mass(draw, Poly(oval(qx, qy, 5.6, 5.0)), KOBOLD, sh=(1.0, 1.0), hi=(0.6, 0.6), lw=1.0, line_col=KOBOLD_INK, tone=KOBOLD_DK,
         hi_tone=KOBOLD_LT, patches=snout)
    if not back:
        if d:
            mass(draw, Poly(oval(qx + d * 5.6, qy + 1.6, 3.8, 2.4)), KOBOLD_LT, sh=(0.4, 0.4), hi=None, lw=0.9, line_col=KOBOLD_INK)
            Ell(qx + d * 9.0, qy + 1.0, 0.7, 0.6).draw(draw, fill=KOBOLD_INK)
            bead(draw, qx + d * 1.8, qy - 0.8, 1.0, col=(36, 20, 14), ring=(255, 220, 120))
            if hot:
                brow(draw, qx + d * 0.4, qy - 2.8, qx + d * 3.2, qy - 2.0, w0=0.9, w1=0.4, col=KOBOLD_INK)
                fang(draw, qx + d * 6.6, qy + 3.6, 0.0, 1.2)
        else:
            for s in (-1, 1):
                bead(draw, qx + s * 2.2, qy - 1.0, 1.0, col=(36, 20, 14), ring=(255, 220, 120))
                if hot:
                    brow(draw, qx + s * 3.6, qy - 3.2, qx + s * 1.0, qy - 2.4, w0=0.9, w1=0.4, col=KOBOLD_INK)
            Ell(qx - 0.8, qy + 1.6, 0.6, 0.5).draw(draw, fill=KOBOLD_INK)
            Ell(qx + 0.8, qy + 1.6, 0.6, 0.5).draw(draw, fill=KOBOLD_INK)
            stroke(draw, [(qx - 1.8, qy + 3.4), (qx, qy + 3.8), (qx + 1.8, qy + 3.4)], 0.7, KOBOLD_INK)
            if hot:
                fang(draw, qx - 1.2, qy + 3.6, 0.0, 1.1)
                fang(draw, qx + 1.2, qy + 3.6, 0.0, 1.1)
    # the helmet: a dented iron bowl, its brim, the candle stub on its front with its flame
    tilt = (d * 8.0 if d else 4.0) + g.k(0.0, -4.0, 6.0, ready=-6.0, strike=8.0)
    helm = xform(spline([(-6.0, 0.0), (-5.4, -4.6), (-2.0, -7.0), (2.6, -7.0), (5.6, -4.4), (6.0, 0.0)], closed=True, n=3),
                 qx, qy - 2.4, tilt)
    mass(draw, Poly(helm), IRON, sh=(0.8, 0.8), hi=(0.6, 0.6), lw=1.0, line_col=IRON_DK, tone=IRON_DK, hi_tone=IRON_LT)
    stroke(draw, xform([(-7.0, 0.2), (7.0, 0.2)], qx, qy - 2.4, tilt), 1.6, IRON_DK)
    (dx_, dy_), = xform([(2.0, -4.6)], qx, qy - 2.4, tilt)
    stroke(draw, [(dx_ - 1.2, dy_), (dx_ + 0.6, dy_ + 1.0)], 0.6, IRON_DK)          # a dent
    if not back:
        cu = (d * 5.4 if d else 0.0)
        (kx, ky), = xform([(cu, -7.2)], qx, qy - 2.4, tilt)
        mass(draw, Poly([(kx - 1.1, ky), (kx + 1.1, ky), (kx + 1.0, ky - 3.0), (kx - 1.0, ky - 3.0)]), (246, 236, 210), sh=None, hi=None,
             lw=0.6, line_col=KOBOLD_INK)
        _flame(draw, kx, ky - 3.0, 0.9, flick)
    if g.strike:
        (px, py), = at([((d * 13.0 if d else 0.0), 7.0)])
        dust(draw, px, base - 0.6, k=0.7, col=(214, 196, 170))
        snap(draw, px, base - 3.0, -90.0, r=3.0, col=(255, 246, 220))
        if d:
            streaks(draw, bx - d * 8.0, base - 16.0, 0.0 if d > 0 else 180.0, length=3.0, n=3, gap=2.2, col=WHITE, rim=KOBOLD_DK)


# ===================================================================
# RUST WASP -- the slag heaps' mob: a wasp of riveted iron gone to rust, tin wings a-blur, a drill for a sting
# ===================================================================

RUST = (196, 104, 52)
RUST_DK = (122, 56, 32)
RUST_LT = (238, 156, 92)
BAND = (64, 48, 44)
WING = (214, 224, 232)
WASP_INK = (70, 34, 24)
LAMP = (255, 214, 90)


def _drill(draw, x, y, ang, ln, k=1.0):
    """A drill of a sting from (x, y) out at `ang` degrees (0 down, positive toward +x): a cone of steel with its thread."""
    a = math.radians(ang)
    ex, ey = x + math.sin(a) * ln, y + math.cos(a) * ln
    nx, ny = math.cos(a), -math.sin(a)
    w = 1.8 * k
    mass(draw, Poly([(x + nx * w, y + ny * w), (ex, ey), (x - nx * w, y - ny * w)]), IRON_LT, sh=(0.4, 0.4), hi=None, lw=0.8,
         line_col=IRON_DK, tone=IRON)
    for t in (0.25, 0.5, 0.75):
        px, py = x + (ex - x) * t, y + (ey - y) * t
        ww = w * (1.0 - t)
        stroke(draw, [(px + nx * ww, py + ny * ww - 0.4), (px - nx * ww, py - ny * ww + 0.4)], 0.5, IRON_DK)
    return ex, ey


def draw_mob_rust_wasp(draw, ox, oy, direction, frame):
    d, back, base, cx, _ = _setup(ox, oy, direction, frame, bob=STILL)
    g = Gait(frame)
    step = g.step
    hot = g.ready or g.strike
    up = g.k(0.0, -1.0, 1.0, ready=-3.0, strike=3.0, walk=(-1.6 if g.passing else 0.8))
    bx = cx + (d * g.k(0.0, ready=-1.6, strike=3.0, walk=step * 0.8) if d else step * 1.2)
    by = base - 22.0 + up
    # its shadow on the ground under it
    Ell(cx, base - 0.6, 7.0, 1.8).draw(draw, fill=(30, 22, 30, 90))
    beat = (frame % 2)
    # the wings, behind: two sheets of tin a-blur, pale, a rim
    for s in ((-1, 1) if not d else (-1,)):
        wx = bx + (s * 3.0 if not d else -d * 1.0)
        spread = (9.0 if beat else 6.4) + (2.0 if hot else 0.0)
        wing = [(wx, by - 6.0), (wx + (s * spread if not d else -d * 4.0), by - 15.0 - (2.0 if beat else 0.0)),
                (wx + (s * (spread + 4.0) if not d else -d * 9.0), by - 10.0), (wx + (s * 3.0 if not d else -d * 3.0), by - 4.0)]
        mass(draw, Poly(spline(wing, n=3)), WING, sh=None, hi=None, lw=0.8, line_col=(120, 132, 150))
        stroke(draw, [wing[0], wing[1]], 0.5, (150, 160, 176))
    # its abdomen: rusted plates in bands, curled under as it readies, the drill at its end
    curl = g.k(0.0, 4.0, -4.0, ready=50.0 if d else 0.0, strike=20.0 if d else 0.0, walk=step * 4.0)
    if d:
        ab = frame_at(bx - d * 3.0, by + 1.0, d * (curl + 20.0), d)
        segs = [(-0.0, 0.0, 3.6, 3.2), (-4.0, 1.4, 4.2, 3.6), (-8.2, 2.4, 3.6, 3.0), (-11.4, 3.2, 2.4, 2.0)]
        for i, (u, v, rx, ry) in reversed(list(enumerate(segs))):
            (sx, sy), = ab([(u, v)])
            mass(draw, Poly(oval(sx, sy, rx, ry)), RUST if i % 2 == 0 else BAND, sh=(0.6, 0.6), hi=(0.4, 0.4), lw=0.9,
                 line_col=WASP_INK, tone=RUST_DK, hi_tone=RUST_LT)
            if i % 2 == 0:
                Ell(sx - 0.6, sy - ry + 1.0, 0.5, 0.5).draw(draw, fill=RUST_LT)
        (tx, ty), = ab([(-13.4, 3.6)])
        reach = g.k(5.0, ready=4.0, strike=9.0, walk=5.0)
        tip = _drill(draw, tx, ty, -d * (90.0 + curl * 0.8), reach)
        if g.strike:
            snap(draw, tip[0], tip[1], (180.0 if d > 0 else 0.0) - 30.0 * d, r=2.6, col=(255, 240, 200))
            streaks(draw, bx + d * 8.0, by, 180.0 if d > 0 else 0.0, length=3.0, n=3, gap=2.0, col=WHITE, rim=RUST_DK)
    else:
        for i, (v, rx) in enumerate(((2.0, 3.4), (5.2, 4.0), (8.8, 3.4), (11.6, 2.2))):
            if back or i == 0:
                mass(draw, Poly(oval(bx, by + v, rx, 2.4)), RUST if i % 2 == 0 else BAND, sh=(0.6, 0.6), hi=(0.4, 0.4), lw=0.9,
                     line_col=WASP_INK, tone=RUST_DK, hi_tone=RUST_LT)
        if back:
            _drill(draw, bx, by + 13.0, 0.0, g.k(4.0, ready=3.0, strike=7.0))
    # its thorax: a riveted barrel
    mass(draw, Poly(oval(bx, by - 2.6, 4.6, 4.0)), RUST, sh=(0.8, 0.8), hi=(0.6, 0.6), lw=1.0, line_col=WASP_INK, tone=RUST_DK,
         hi_tone=RUST_LT)
    for (u, v) in ((-2.6, -4.0), (0.0, -5.6), (2.6, -4.0)):
        Ell(bx + u, by + v, 0.5, 0.5).draw(draw, fill=RUST_LT)
    # its legs: three thin pairs hanging
    for s in ((-1, 1) if not d else (1,)):
        for i in range(3):
            x0 = bx + (s * 2.0 if not d else d * (1.0 - i * 1.6))
            x1 = x0 + (s * (2.4 + i * 0.6) if not d else d * (-1.0 + i * 0.4))
            stroke(draw, [(x0, by + 0.6), (x1, by + 4.0 + i * 0.6), (x1 + (s * 0.4 if not d else 0.0), by + 6.6 + i * 0.4)], 0.7, BAND)
    # its head: rounder, two big lamp eyes, mandibles; from behind, its back
    hx = bx + (d * 5.4 if d else 0.0)
    hy = by - 7.8 + g.k(0.0, strike=1.0)
    mass(draw, Poly(oval(hx, hy, 4.4, 3.8)), RUST, sh=(0.8, 0.8), hi=(0.6, 0.6), lw=1.0, line_col=WASP_INK, tone=RUST_DK, hi_tone=RUST_LT)
    if not back:
        for s in ((-1, 1) if not d else (1,)):
            ex = hx + (s * 2.2 if not d else d * 1.8)
            glow(draw, ex, hy - 0.6, 3.0, LAMP, strength=0.5)
            mass(draw, Poly(oval(ex, hy - 0.6, 1.7, 1.9 if not hot else 1.3)), LAMP, sh=None, hi=None, lw=0.7, line_col=WASP_INK)
            Ell(ex - 0.5, hy - 1.2, 0.5, 0.5).draw(draw, fill=WHITE)
        for s in ((-1, 1) if not d else (1,)):
            mx = hx + (s * 1.2 if not d else d * 3.6)
            snapk = 0.6 if hot else 1.0
            stroke(draw, [(mx, hy + 2.8), (mx + (s * 1.4 * snapk if not d else d * 1.6), hy + 4.4)], 0.9, BAND)
    # its feelers
    for s in ((-1, 1) if not d else (1,)):
        fx = hx + (s * 1.6 if not d else d * 0.6)
        stroke(draw, [(fx, hy - 3.4), (fx + (s * 2.6 if not d else d * 3.0), hy - 7.0), (fx + (s * 4.0 if not d else d * 5.0), hy - 7.6)],
               0.7, BAND)
    if not d and not back:
        _drill(draw, bx, by + 4.0, 0.0, g.k(4.0, ready=3.0, strike=7.0))
        if g.strike:
            snap(draw, bx, by + 12.0, 90.0, r=2.6, col=(255, 240, 200))


# ===================================================================
# RUNAWAY CART -- the forge vale's mob: an ore cart of iron bands on four wheels, heaped with ore, lamps for eyes
# ===================================================================

CART = (110, 104, 112)
CART_DK = (70, 64, 74)
CART_LT = (160, 156, 166)
CART_BAND = (150, 84, 52)
CART_INK = (40, 32, 40)
ORE_GOLD = (240, 196, 92)
WHEEL = (60, 58, 66)


def _wheel(draw, x, y, r, turn, k=1.0):
    """A cart's wheel on its side, facing us: a dark rim, a hub, four spokes turned `turn` degrees."""
    mass(draw, Poly(oval(x, y, r, r)), WHEEL, sh=(0.4, 0.4), hi=None, lw=0.9, line_col=CART_INK)
    for i in range(4):
        a = math.radians(turn + i * 45.0)
        stroke(draw, [(x - math.cos(a) * (r - 0.8), y - math.sin(a) * (r - 0.8)), (x + math.cos(a) * (r - 0.8), y + math.sin(a) * (r - 0.8))],
               0.6, IRON_LT)
    Ell(x, y, 0.9 * k, 0.9 * k).draw(draw, fill=IRON_LT)


def _ore_heap(draw, x, y, w, k=1.0):
    """The ore heaped in the cart: lumps of grey rock, a glint of gold in one."""
    for (u, v, r) in ((-0.6, 0.0, 0.34), (0.0, -0.4, 0.38), (0.6, 0.0, 0.32), (-0.25, -0.15, 0.3), (0.3, -0.2, 0.3)):
        mass(draw, Poly(oval(x + u * w, y + v * 4.0 * k, r * w * 0.8, r * w * 0.6)), ORE, sh=(0.4, 0.4), hi=(0.4, 0.4), lw=0.7,
             line_col=CART_INK)
    Ell(x + 0.1 * w, y - 2.0 * k, 0.9, 0.7).draw(draw, fill=ORE_GOLD)


def draw_mob_runaway_cart(draw, ox, oy, direction, frame):
    d, back, base, cx, _ = _setup(ox, oy, direction, frame, bob=STILL)
    g = Gait(frame)
    step = g.step
    hot = g.ready or g.strike
    rock = g.k(0.0, -2.0, 2.0, ready=-16.0, strike=8.0, walk=step * 4.0)
    turn = frame * 22.0 + (11.0 if g.idle else 0.0)
    bx = cx + (d * g.k(0.0, ready=-1.6, strike=3.4) if d else 0.0)
    lift = g.k(0.0, -0.3, 0.0, ready=0.0, strike=0.6, walk=(-1.2 if g.passing else 0.0))
    if d:
        # in profile: its box a trapezoid over two wheels, rearing on the back one, its front a face
        pivot = (bx - d * 8.0, base - 4.0)
        tilt = d * rock
        box = xform([(-11.0, -15.0), (11.0, -15.0), (9.0, -2.0), (-9.0, -2.0)], bx, base - 4.0 + lift, tilt)
        for (u, near) in ((-6.0, False), (6.0, False)):
            (wx, wy), = xform([(u + d * 0.8, 0.0)], bx, base - 4.0 + lift, tilt)
            _wheel(draw, wx, wy, 3.6, turn)
        _ore_heap(draw, *xform([(0.0, -15.4)], bx, base - 4.0 + lift, tilt)[0], 14.0)
        mass(draw, Poly(box), CART, sh=(1.4, 1.2), hi=(0.8, 0.8), lw=1.2, line_col=CART_INK, tone=CART_DK, hi_tone=CART_LT)
        for v in (-12.4, -5.0):
            stroke(draw, xform([(-10.4, v), (10.4, v)], bx, base - 4.0 + lift, tilt), 1.6, CART_BAND)
        for u in (-7.0, 0.0, 7.0):
            for v in (-12.4, -5.0):
                (rx, ry), = xform([(u, v)], bx, base - 4.0 + lift, tilt)
                Ell(rx, ry, 0.5, 0.5).draw(draw, fill=CART_LT)
        # its face on its front end: a lamp of an eye and a jagged lip
        (fx, fy), = xform([(d * 9.6, -10.4)], bx, base - 4.0 + lift, tilt)
        glow(draw, fx + d * 1.0, fy, 4.0, (255, 220, 120), strength=0.55)
        mass(draw, Poly(oval(fx + d * 0.6, fy, 2.0, 2.2 if not hot else 1.5)), (255, 226, 130), sh=None, hi=None, lw=0.8, line_col=CART_INK)
        Ell(fx + d * 0.3, fy - 0.6, 0.6, 0.6).draw(draw, fill=WHITE)
        if hot:
            brow(draw, fx - d * 1.6, fy - 3.4, fx + d * 1.8, fy - 2.4, w0=1.0, w1=0.5, col=CART_INK)
        lip = xform([(d * 10.2, -6.2), (d * 12.4, -5.0), (d * 10.6, -4.2), (d * 12.4, -3.2), (d * 10.0, -2.6)], bx, base - 4.0 + lift, tilt)
        stroke(draw, lip, 1.2, CART_INK)
        for (u, near) in ((-6.0, True), (6.0, True)):
            (wx, wy), = xform([(u, 0.4)], bx, base - 4.0 + lift, tilt)
            _wheel(draw, wx, wy, 4.0, turn)
        if g.strike:
            dust(draw, bx + d * 10.0, base - 0.6, k=0.9, col=(200, 186, 170))
            snap(draw, bx + d * 14.0, base - 9.0, 0.0 if d > 0 else 180.0, r=3.0, col=(255, 240, 200))
            streaks(draw, bx - d * 13.0, base - 10.0, 0.0 if d > 0 else 180.0, length=3.4, n=3, gap=2.2, col=WHITE, rim=CART_DK)
        _ = pivot
        return
    # head-on and from behind: its end a trapezoid between two wheels, the ore heaped over it, the face on its front
    by = base - 4.0 + lift + g.k(0.0, ready=-3.0, strike=1.0)
    sway = g.k(0.0, -0.6, 0.6, ready=0.0, strike=0.0, walk=step * 1.0)
    for s in (-1, 1):
        mass(draw, Poly(oval(cx + s * 9.0 + sway, by + 0.6, 2.0, 3.8)), WHEEL, sh=(0.4, 0.4), hi=None, lw=0.9, line_col=CART_INK)
    _ore_heap(draw, cx + sway, by - 15.4, 15.0)
    end = [(cx - 10.0 + sway, by - 15.0), (cx + 10.0 + sway, by - 15.0), (cx + 8.0 + sway, by - 1.0), (cx - 8.0 + sway, by - 1.0)]
    mass(draw, Poly(end), CART, sh=(1.4, 1.2), hi=(0.8, 0.8), lw=1.2, line_col=CART_INK, tone=CART_DK, hi_tone=CART_LT)
    for v in (-12.4, -4.6):
        stroke(draw, [(cx - 9.6 + sway, by + v), (cx + 9.6 + sway, by + v)], 1.6, CART_BAND)
    if not back:
        for s in (-1, 1):
            ex, ey = cx + s * 4.0 + sway, by - 9.4
            glow(draw, ex, ey, 4.0, (255, 220, 120), strength=0.5)
            mass(draw, Poly(oval(ex, ey, 2.2, 2.4 if not hot else 1.6)), (255, 226, 130), sh=None, hi=None, lw=0.8, line_col=CART_INK)
            Ell(ex - 0.6, ey - 0.6, 0.6, 0.6).draw(draw, fill=WHITE)
            if hot:
                brow(draw, ex + s * 2.6, ey - 3.6, ex - s * 1.0, ey - 2.4, w0=1.0, w1=0.5, col=CART_INK)
        lip = [(cx - 5.0 + sway, by - 4.0)]
        for i in range(1, 6):
            lip.append((cx - 5.0 + i * 2.0 + sway, by - (2.6 if i % 2 else 4.0)))
        stroke(draw, lip, 1.2, CART_INK)
        if g.strike:
            dust(draw, cx, base - 0.4, k=1.0, col=(200, 186, 170), spread=1.3)
    for s in (-1, 1):
        mass(draw, Poly(oval(cx + s * 9.6 + sway, by + 1.2, 2.2, 4.0)), WHEEL, sh=(0.4, 0.4), hi=None, lw=0.9, line_col=CART_INK)
        Ell(cx + s * 9.6 + sway, by + 1.2, 0.8, 0.8).draw(draw, fill=IRON_LT)


# ===================================================================
# CAVE BEAR -- the pine steeps' mob: a huge grey-brown bear with a pale muzzle and a shaggy ridge, claws like picks
# ===================================================================

BEAR = (124, 104, 92)
BEAR_DK = (86, 70, 64)
BEAR_LT = (164, 142, 124)
MUZZLE = (214, 192, 160)
BEAR_INK = (44, 30, 30)
CLAW = (236, 228, 214)


def _claws(draw, x, y, d, k=1.0):
    """Three pale claws curving out of a paw at (x, y), toward `d` (0 down)."""
    for i in range(3):
        u = (i - 1) * 1.4 * k
        if d:
            stroke(draw, [(x + d * 1.6 * k, y - 0.6 + u * 0.5), (x + d * 3.6 * k, y + 0.4 + u * 0.5)], 0.8 * k, CLAW)
        else:
            stroke(draw, [(x + u, y + 1.0 * k), (x + u * 1.1, y + 2.8 * k)], 0.8 * k, CLAW)


def draw_mob_cave_bear(draw, ox, oy, direction, frame):
    d, back, base, cx, _ = _setup(ox, oy, direction, frame, bob=STILL)
    g = Gait(frame)
    step = g.step
    hot = g.ready or g.strike
    rear = g.k(0.0, 0.0, 0.0, ready=1.0, strike=0.35, walk=0.0) if not d else 0.0
    sniff = g.k(0.0, -1.0, -3.0, ready=0.0, strike=0.0, walk=0.0)
    if d:
        # in profile: on all fours, a long heavy body, the shaggy ridge over its shoulders, the head low and forward;
        # rearing, it stands up on its hind legs, its fore legs up
        bx = cx - d * 2.0 + d * g.k(0.0, ready=-1.0, strike=3.0)
        by = base - 11.0 + g.k(0.0, -0.3, -0.6, ready=0.0, strike=0.6, walk=(-1.0 if g.passing else 0.0))
        tilt = d * (-62.0 * rear)
        at = frame_at(bx - d * 6.0 * rear, by - 4.0 * rear, tilt, d)
        # far legs
        for (u, phase, near) in ((-8.0, 1, False), (7.0, -1, False)):
            sw = step * phase * 3.0 if g.walking else 0.0
            leg = at([(u, 0.0), (u + sw * 0.5, 5.0), (u + sw, 10.0)])
            mass(draw, Limb(leg, [3.4, 3.0, 2.8]), BEAR_DK, sh=None, hi=None, lw=1.0, line_col=BEAR_INK)
        # the body, the hump of its shoulders, the rump
        body = [(-12.0, 1.0), (-13.4, -4.0), (-10.0, -8.6), (-2.0, -10.0), (5.0, -12.6), (9.6, -10.0), (11.0, -4.0), (9.0, 3.0),
                (0.0, 4.0), (-10.0, 4.0)]
        mass(draw, Poly(at(spline(body, n=3))), BEAR, sh=(2.0, 1.8), hi=(1.0, 1.0), lw=1.3, line_col=BEAR_INK, tone=BEAR_DK,
             hi_tone=BEAR_LT)
        for i in range(5):
            (rx, ry), = at([(-4.0 + i * 2.6, -10.6 - (1.6 if i in (2, 3) else 0.6))])
            mass(draw, Poly(oval(rx, ry, 1.8, 1.4, -d * 30.0)), BEAR_DK, sh=None, hi=None, lw=0.7, line_col=BEAR_INK)
        # the head, low and forward, the muzzle pale; up and roaring as it rears
        ha = d * (sniff * 4.0 + (-20.0 if hot else 0.0))
        (nx, ny), = at([(11.0, -7.0)])
        head = frame_at(nx, ny, ha, d)
        mass(draw, Poly(head(spline([(-2.0, -4.6), (3.0, -5.6), (7.6, -3.0), (10.4, -0.6), (9.6, 2.0), (4.0, 3.0), (-1.6, 2.6)], n=3))),
             BEAR, sh=(1.0, 1.0), hi=(0.6, 0.6), lw=1.1, line_col=BEAR_INK, tone=BEAR_DK,
             patches=[(Poly(head(oval(8.0, 0.4, 3.0, 2.0))), MUZZLE)])
        (ex, ey), = head([(0.4, -5.0)])
        mass(draw, Poly(oval(ex, ey, 1.8, 1.6)), BEAR_DK, sh=None, hi=None, lw=0.8, line_col=BEAR_INK)
        (ex, ey), = head([(4.6, -2.0)])
        bead(draw, ex, ey, 0.9, col=(30, 16, 14), squash=0.7 if hot else 1.0)
        if hot:
            brow(draw, ex - d * 1.4, ey - 2.0, ex + d * 1.4, ey - 1.2, w0=0.9, w1=0.4, col=BEAR_INK)
        (sx, sy), = head([(10.6, -0.4)])
        Ell(sx, sy, 0.9, 0.7).draw(draw, fill=BEAR_INK)
        if hot:
            (mx, my), = head([(7.6, 2.0)])
            mass(draw, Poly([(mx - 2.4, my - 0.4), (mx + 2.4, my - 0.8), (mx + 1.6, my + 1.8), (mx - 1.6, my + 1.6)]), (110, 40, 40),
                 sh=None, hi=None, lw=0.6, line_col=BEAR_INK)
            fang(draw, mx + d * 1.0, my - 0.4, 0.0, 1.2)
        # near legs, with claws
        for (u, phase) in ((-9.0, -1), (6.0, 1)):
            sw = step * phase * 3.0 if g.walking else 0.0
            if hot and u > 0:
                # the near fore paw raised high and forward, then brought down in the swipe
                leg = at([(u, 0.0), (u + 5.0, -6.0), (u + 9.0, -10.0)]) if g.ready else at([(u, 0.0), (u + 7.0, 3.0), (u + 12.0, 8.0)])
            else:
                leg = at([(u, 1.0), (u + sw * 0.5, 6.0), (u + sw, 10.6)])
            mass(draw, Limb(leg, [3.6, 3.2, 3.0]), BEAR, sh=(0.6, 0.6), hi=None, lw=1.1, line_col=BEAR_INK, tone=BEAR_DK)
            _claws(draw, leg[-1][0], leg[-1][1], d)
        if g.strike:
            (px, py), = at([(18.0, 2.0)])
            snap(draw, px, py, 60.0 if d > 0 else 120.0, r=3.4, col=(255, 240, 220))
            streaks(draw, px - d * 3.0, py - 6.0, 70.0 if d > 0 else 110.0, length=4.0, n=3, gap=2.0, col=WHITE, rim=BEAR_DK)
        return
    # head-on and from behind: the bulk of it, the head low before it; rearing, standing up, its arms up and wide
    up = rear
    by = base - 4.0 - up * 10.0 + g.k(0.0, -0.2, -0.6, walk=(-0.8 if g.passing else 0.0))
    sway = g.k(0.0, -0.6, 0.6, walk=step * 1.4)
    for s in (-1, 1):
        lift = (2.2 if step * s > 0 else 0.0) if g.walking else 0.0
        mass(draw, Limb([(cx + s * 7.4 + sway, by - 8.0), (cx + s * 8.6 + sway, by - 2.0 - lift), (cx + s * 8.6, base - 1.6 - lift)],
                        [4.6, 4.2, 4.0]), BEAR_DK, sh=None, hi=None, lw=1.1, line_col=BEAR_INK)
        if not back:
            _claws(draw, cx + s * 8.6, base - 1.8 - lift, 0, 1.2)
    body = [(-13.4, 0.0), (-15.0, -9.0), (-11.0, -18.0), (0.0, -20.6), (11.0, -18.0), (15.0, -9.0), (13.4, 0.0), (0.0, 2.4)]
    mass(draw, Poly([(cx + sway + u, by - 4.0 + v * (1.0 + 0.3 * up)) for (u, v) in spline(body, n=3)]), BEAR, sh=(2.0, 1.8),
         hi=(1.0, 1.0), lw=1.3, line_col=BEAR_INK, tone=BEAR_DK, hi_tone=BEAR_LT)
    # the arms: hanging, or up and wide as it rears, coming down in the swipe
    if up > 0.2:
        for s in (-1, 1):
            hy = by - 24.0 + g.k(0.0, ready=-2.0, strike=10.0)
            arm = [(cx + s * 11.0 + sway, by - 20.0), (cx + s * 16.0, hy + 2.0), (cx + s * 16.6, hy - 3.0)]
            mass(draw, Limb(arm, [4.2, 3.8, 3.6]), BEAR, sh=(0.6, 0.6), hi=None, lw=1.1, line_col=BEAR_INK, tone=BEAR_DK)
            _claws(draw, cx + s * 16.6, hy - 3.6, 0, 1.2)
    # the head on top of the bulk, small ears, the pale muzzle and its nose
    # the shaggy ridge over its shoulders
    for i in range(5):
        mass(draw, Poly(oval(cx + sway + (i - 2) * 4.4, by - 23.0 - up * 2.0 - (1.4 if i in (1, 2, 3) else 0.0), 2.6, 2.0)), BEAR_DK,
             sh=None, hi=None, lw=0.8, line_col=BEAR_INK)
    hy = by - 22.0 - up * 4.0 + sniff
    hx = cx + sway
    mass(draw, Poly(oval(hx, hy, 7.8, 6.8)), BEAR, sh=(1.2, 1.2), hi=(0.6, 0.6), lw=1.1, line_col=BEAR_INK, tone=BEAR_DK,
         patches=[] if back else [(Poly(oval(hx, hy + 2.8, 4.0, 3.0)), MUZZLE)])
    for s in (-1, 1):
        mass(draw, Poly(oval(hx + s * 6.0, hy - 5.4, 2.2, 2.0)), BEAR_DK, sh=None, hi=None, lw=0.8, line_col=BEAR_INK)
    if not back:
        for s in (-1, 1):
            bead(draw, hx + s * 2.4, hy - 1.2, 0.9, col=(30, 16, 14), squash=0.7 if hot else 1.0)
            if hot:
                brow(draw, hx + s * 3.8, hy - 3.2, hx + s * 1.0, hy - 2.2, w0=0.9, w1=0.4, col=BEAR_INK)
        Ell(hx, hy + 1.4, 1.2, 0.8).draw(draw, fill=BEAR_INK)
        if hot:
            mass(draw, Poly([(hx - 2.4, hy + 3.4), (hx + 2.4, hy + 3.4), (hx + 1.4, hy + 5.4), (hx - 1.4, hy + 5.4)]), (110, 40, 40),
                 sh=None, hi=None, lw=0.6, line_col=BEAR_INK)
            fang(draw, hx - 1.4, hy + 3.4, 0.0, 1.1)
            fang(draw, hx + 1.4, hy + 3.4, 0.0, 1.1)
    else:
        for i in range(3):
            mass(draw, Poly(oval(cx + sway + (i - 1) * 3.4, by - 16.6, 2.0, 1.4)), BEAR_DK, sh=None, hi=None, lw=0.7, line_col=BEAR_INK)
    if g.strike:
        dust(draw, cx, base - 0.6, k=0.8, col=(196, 176, 150))
        snap(draw, cx + 13.0, by - 10.0, 90.0, r=3.0, col=(255, 240, 220))


# ===================================================================
# ROCK TROLL -- the giants' causeway's mob: a hunched troll of grey stone, moss on its shoulders, fists like boulders
# ===================================================================

STONE = (140, 144, 150)
STONE_DK = (94, 98, 108)
STONE_LT = (184, 188, 192)
MOSS = (112, 156, 74)
TROLL_INK = (44, 44, 54)


def _fist(draw, x, y, k=1.0):
    """A troll's fist: a boulder with knuckles."""
    mass(draw, Poly(oval(x, y, 4.2 * k, 3.8 * k)), STONE, sh=(0.8, 0.8), hi=(0.6, 0.6), lw=1.0, line_col=TROLL_INK, tone=STONE_DK,
         hi_tone=STONE_LT)
    for i in range(3):
        stroke(draw, [(x - 2.0 * k + i * 2.0 * k, y - 2.0 * k), (x - 1.6 * k + i * 2.0 * k, y - 0.6 * k)], 0.6, STONE_DK)


def draw_mob_rock_troll(draw, ox, oy, direction, frame):
    d, back, base, cx, _ = _setup(ox, oy, direction, frame, bob=STILL)
    g = Gait(frame)
    step = g.step
    hot = g.ready or g.strike
    sink = g.k(0.0, 0.4, 1.0, ready=-1.4, strike=2.6, walk=(-1.6 if g.passing else 0.6))
    bx = cx + (d * g.k(0.0, ready=-1.0, strike=2.6) if d else 0.0)
    hip = base - 11.0 + sink
    # its legs: short, thick stone columns, stepping heavily
    for s in (-1, 1):
        lift = (2.4 if step * s > 0 else 0.0) if g.walking else 0.0
        fx = bx + (s * 5.6 if not d else s * 2.8 + d * step * s * 2.2)
        near = not (d and s == -1)
        mass(draw, Limb([(fx, hip), (fx + (d * 0.6 if d else 0.0), hip + 5.0 - lift), (fx, base - 2.0 - lift)], [3.8, 3.6, 3.4]),
             STONE if near else STONE_DK, sh=(0.8, 0.8), hi=None, lw=1.1, line_col=TROLL_INK, tone=STONE_DK)
        mass(draw, Poly(oval(fx + (d * 1.4 if d else 0.0), base - 1.6 - lift, 4.0, 2.0)), STONE_DK, sh=None, hi=(0.4, 0.4), lw=0.9,
             line_col=TROLL_INK)
    # its body: a great hunched boulder, cracks over it, moss on its shoulders
    w = 12.0 if not d else 9.6
    lean = d * 3.0 if d else 0.0
    body = [(-w * 0.8, 0.0), (-w, -7.0), (-w * 0.9 + lean, -18.0), (-w * 0.3 + lean, -23.0), (w * 0.3 + lean, -23.0),
            (w * 0.9 + lean, -18.0), (w, -7.0), (w * 0.8, 0.0)]
    pts = [(bx + u, hip + v) for (u, v) in spline(body, n=3)]
    moss = [(Poly([(bx + u, hip + v) for (u, v) in spline([(-w * 0.95 + lean, -15.0), (-w * 0.6 + lean, -21.6), (lean, -23.6),
                                                         (w * 0.6 + lean, -21.6), (w * 0.95 + lean, -15.0), (w * 0.3 + lean, -18.4),
                                                         (lean, -16.6), (-w * 0.3 + lean, -18.4)], n=3)]), MOSS)]
    mass(draw, Poly(pts), STONE, sh=(2.0, 1.8), hi=(1.0, 1.0), lw=1.3, line_col=TROLL_INK, tone=STONE_DK, hi_tone=STONE_LT, patches=moss)
    stroke(draw, [(bx - 4.0, hip - 8.0), (bx - 2.0, hip - 5.0), (bx - 3.0, hip - 2.0)], 0.7, STONE_DK)
    stroke(draw, [(bx + 5.0, hip - 11.0), (bx + 3.6, hip - 7.6)], 0.7, STONE_DK)
    # its head, low between its shoulders, a ledge of brow, a lumpy nose, small eyes; from behind, moss on its crown
    hy = hip - 15.0 - g.k(0.0, -0.4, 0.6, ready=-1.4, strike=2.0)
    hx = bx + (d * 8.0 if d else 0.0)
    if back:
        hy -= 6.0
    mass(draw, Poly(oval(hx, hy, 6.4, 5.8)), STONE, sh=(1.0, 1.0), hi=(0.6, 0.6), lw=1.1, line_col=TROLL_INK, tone=STONE_DK,
         hi_tone=STONE_LT, patches=[(Poly(oval(hx - (d * 1.0 if d else 0.0), hy - 4.0, 3.6, 1.4)), MOSS)])
    if not back:
        fx = d * 2.6 if d else 0.0
        stroke(draw, [(hx + fx - 4.0, hy - 1.6), (hx + fx + 4.0, hy - 1.6)], 1.6, STONE_DK)     # the brow's ledge
        for s in ((-1, 1) if not d else (1,)):
            ex = hx + fx + (s * 2.0 if not d else d * 1.0)
            Ell(ex, hy - 0.2, 0.9, 0.7 if not hot else 0.5).draw(draw, fill=(255, 196, 90) if hot else (34, 30, 40))
            if hot:
                brow(draw, ex - (s * 1.4 if not d else d * 1.4), hy - 2.4, ex + (s * 0.6 if not d else d * 0.6), hy - 1.6, w0=0.9, w1=0.4,
                     col=TROLL_INK)
        mass(draw, Poly(oval(hx + fx + (d * 3.0 if d else 0.0), hy + 1.6, 3.0 if d else 2.6, 2.6)), STONE_LT, sh=(0.6, 0.6), hi=None,
             lw=0.9, line_col=TROLL_INK)
        gape = 1.6 if hot else 0.6
        stroke(draw, [(hx + fx - 2.6, hy + 3.8), (hx + fx, hy + 3.8 + gape), (hx + fx + 2.6, hy + 3.8)], 0.9, TROLL_INK)
        if hot:
            fang(draw, hx + fx - 1.6, hy + 3.6, 0.0, 1.2)
    # its arms: long, hanging, the fists on the ground; one up and brought down in the blow
    for s in ((-1, 1) if not d else (-d, d)):
        near = not d or s == d
        sx, sy = bx + s * (w - 1.0), hip - 15.0
        raised = (near if d else s == 1) and hot
        if raised:
            fy = g.k(0.0, ready=hy - 9.0, strike=base - 4.0)
            fxx = bx + (s * 9.0 if not d else d * g.k(0.0, ready=3.0, strike=9.0))
        else:
            fy = hip + 6.0 + (step * s * 1.0 if g.walking else 0.0)
            fxx = bx + s * (w + 3.0) if not d else bx + s * 6.0
        wd = 1.0 if near else 0.7
        mass(draw, Limb([(sx, sy), ((sx + fxx) / 2.0 + s * 1.0, (sy + fy) / 2.0), (fxx, fy)], [3.6 * wd, 3.2 * wd, 3.0 * wd]),
             STONE if near else STONE_DK, sh=(0.6, 0.6), hi=None, lw=1.1, line_col=TROLL_INK, tone=STONE_DK)
        _fist(draw, fxx, fy, 1.0 if near else 0.8)
        if raised and g.strike:
            dust(draw, fxx, base - 0.6, k=1.0, col=(200, 196, 186), spread=1.2)
            burst(draw, fxx, base - 4.0, 4.4, (255, 240, 210), points=6, rot=6.0, rim=(150, 140, 130), fat=1.3)


MOB_IRONPEAKS_DRAW_FUNCTIONS = {
    "mob_kobold_miner": draw_mob_kobold_miner,
    "mob_rust_wasp": draw_mob_rust_wasp,
    "mob_runaway_cart": draw_mob_runaway_cart,
    "mob_cave_bear": draw_mob_cave_bear,
    "mob_rock_troll": draw_mob_rock_troll,
}


def main():
    for name, draw_func in MOB_IRONPEAKS_DRAW_FUNCTIONS.items():
        generate_character(name, draw_func=draw_func)
    print(f"\nGenerated {len(MOB_IRONPEAKS_DRAW_FUNCTIONS)} mob sprites.")


if __name__ == "__main__":
    main()
