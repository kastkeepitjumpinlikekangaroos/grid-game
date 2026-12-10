#!/usr/bin/env python3
"""The MMO's mobs of the middle row: the Necropolis's, the Citadel's and the Colony's (design/mmo.md, *Mobs*).

A mob is a character nobody plays (common/model/roster/Mobs.scala): it has a sheet as every
character has, four facings by four frames, drawn with the same kit and held to the same rules
(scripts/SPRITES.md), and is read at a glance as a creature of its zone and not as a player.

Three of them here, none on the humanoid rig and none with the roster's face:

- the Shambler, a risen corpse twice a player's width: a hump higher than its head, the big head
  hanging off its chest with its jaw open and its tongue out, stitches across its brow, arms to its
  knees, the top of a tombstone in its back; it lays its poses out itself (`mob_kit`), shuffling with
  one foot dragged, groaning as it stands, reaching to grab and lurching down with both hands;
- the Giant Rat, low and long: round pink ears (a bite out of one), a pink tail in the air, buck teeth,
  red eyes under a scowl, scruffy cheeks; it lays its poses out itself (`mob_kit`: SPRITES.md, *A mob's own
  poses*), sniffing and sitting up as it stands, bounding as it runs, and nipping with a lunge;
- the Scrap Drone, a ball of a hull hanging in the air under a rotor: one big red lens glaring from
  under a steel visor drawn down in a V, a hazard band, a plate of rust, a thruster pod either side, a
  claw dangling under it; it lays its poses out itself (`mob_kit`), bobbing and rocking as it flies, its
  lens looking about and its aerial's lamp blinking as it hangs, hunching to aim with its lens charging
  and kicked back nose up by its zap.

    python3 scripts/generate_mobs_middle.py      # -> sprites/mob_*.png for these three (run from the repo's root)
    python3 scripts/generate_mobs.py            # every mob
"""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from sprite_base import (
    TOOTH, Ell, Limb, Poly, RRect, arc_pts, bez as _bez, burst, cel, creature_setup as _setup, generate_character, glow,
    ink, mix, puff, shade, slash, stroke, xform,
)
from mob_kit import Gait, bead, brow, dust, fang, frame_at, lock, mass, oval, snap, spline

STILL = (0, 0, 0, 0)     # no bob of the setup's own: a mob that lays its poses out moves itself


# ===================================================================
# SHAMBLER (116) -- the Necropolis's mob: a great risen corpse, hunched under a hump higher
# than its head, the big head hanging off its chest slack-jawed with its tongue out, arms to its
# knees, burial rags, a broken chain on one wrist and the top of a tombstone stuck in its back
# ===================================================================

# Slow and heavy, and the one humanoid of the mobs, so it is built to be nobody's character: no
# rig, its head hung low on shoulders twice as wide, no eyes but a blank light in each socket. Its
# ground is the graveyard's grey-green grass by night, on which a grey-green corpse (the Ghoul's
# colour) is gone, and a pale teal one, tried first, was the grass's own hue a few steps lighter:
# the skin is a pale dead mauve, lighter than the grass and the lilac cobbles both and no colour
# that grows there, and the rags a dark brown, so the head, the arms and the feet are pale shapes
# on a dark one. The stone is the graveyard's own (the tiles' GRAVE, a little bluer to stand off
# the skin). A chibi of a zombie (2026-12-10, `mob_kit`), cute-creepy rather than gory: the head a
# size up and lolling, a big socket and a small one under brows drawn down to the nose, a sickly
# light in each with a halo, **stitches across its brow**, three lank hairs, the jaw hanging on a
# few teeth and **its tongue lolling out**. It shuffles, stepping with one foot and dragging the
# other with a scuff of dust; standing, its head lolls and it groans with its jaw dropped; it
# rears with both hands raised to grab, and lurches down on whoever is in front of it with both.
SH_SKIN = (206, 190, 228)
SH_SKIN_FAR = shade(SH_SKIN, 1.2)
SH_SKIN_SH = (150, 128, 184)
SH_SKIN_LT = (234, 224, 248)
SH_RAG = (92, 66, 60)
SH_RAG_LT = (134, 102, 86)
SH_SOCKET = (44, 32, 56)
SH_GLOW = (226, 255, 132)
SH_MAW = (74, 26, 52)
SH_TONGUE = (196, 96, 150)
SH_STITCH = (70, 48, 82)
SH_STONE = (158, 168, 190)
SH_IRON = (92, 94, 118)
SH_NAIL = (72, 60, 88)
SH_BONE = (236, 232, 212)
SH_ARC = (226, 255, 170)
SH_DUST = (198, 190, 176)
SH_K = 1.26         # the head a size up


def _sh_stone(draw, x, y, ang, k=1.0, w=5.0, cross=True):
    """The top of a headstone, standing out of its back along `ang` from where it went in at
    (x, y): a slab with a round top and a cross cut in it, and a crack."""
    length, hw = 15.0 * k, w * k
    local = [(0.0, -hw), (length - hw, -hw)]
    local += [(length - hw + hw * math.cos(math.radians(a)), hw * math.sin(math.radians(a))) for a in range(-70, 71, 20)]
    local += [(length - hw, hw), (0.0, hw)]
    mass(draw, Poly(xform(local, x, y, ang)), SH_STONE, sh=(1.4, 1.2), hi=(0.8, 0.8), lw=1.1)
    if cross:
        cut = shade(SH_STONE, 2.4)
        stroke(draw, xform([(length * 0.36, 0.0), (length * 0.84, 0.0)], x, y, ang), 1.2 * k, cut)
        stroke(draw, xform([(length * 0.66, -hw * 0.55), (length * 0.66, hw * 0.55)], x, y, ang), 1.2 * k, cut)
    stroke(draw, xform([(length * 0.2, hw * 0.9), (length * 0.3, hw * 0.3), (length * 0.24, -hw * 0.2)], x, y, ang), 0.6, shade(SH_STONE, 1.8))


def _sh_hand(draw, x, y, col, d=0, k=1.0, spread=0.0, up=False):
    """A hand as big as its face: a mitt and three thick fingers off it, dark-nailed, hanging (or raised
    `up`, the fingers to the sky), spread apart by `spread`."""
    sgn = -1.0 if up else 1.0
    shapes = [Ell(x, y, 4.0 * k, 3.6 * k)]
    tips = []
    for i in (-1, 0, 1):
        fx = x + (i * (2.5 + spread) + d * 1.0) * k
        tip = (fx + (i * (0.5 + spread) + d * 1.6) * k, y + sgn * 5.6 * k)
        shapes.append(Limb([(fx, y + sgn * 1.0 * k), tip], [1.55 * k, 1.3 * k]))
        tips.append(tip)
    mass(draw, shapes, col, sh=(1.0, 1.0), hi=None, lw=1.1, tone=SH_SKIN_SH if col == SH_SKIN else shade(col, 1.0))
    for (px, py) in tips:
        Ell(px, py + sgn * 0.6 * k, 0.95 * k, 0.8 * k).draw(draw, fill=SH_NAIL)


def _sh_chain(draw, x, y, swing, n=3):
    """The broken chain hanging from its cuff at (x, y): a few links, each big enough to be one."""
    for i in range(n):
        lx, ly = x + swing * (i + 1) * 0.5, y + 1.6 + i * 2.9
        cel(draw, Ell(lx, ly, 1.5, 1.9), SH_IRON, sh=None, lw=0.7)
        Ell(lx, ly, 0.5, 0.8).draw(draw, fill=ink(SH_IRON))


def _sh_manacle(draw, a, b, w):
    """The iron cuff on its right wrist: a band across the arm from `a` to `b` along it, a little
    wider than the arm is there."""
    mass(draw, Limb([a, b], [w, w], cap=False), SH_IRON, sh=(0.6, 0.6), hi=(0.5, 0.5), lw=0.9)


def _sh_socket(draw, x, y, r, s, glow_k=1.0, dim=False):
    """A socket: the lower part of a round hole under a lid that comes down toward the nose (`s`, the nose's
    side), and a blank light in it with a halo; `dim`, the light nearly out."""
    hole = [(x - s * r * 1.0, y - r * 0.1), (x + s * r * 1.0, y - r * 0.8)] + \
        arc_pts(x, y, r, r, 180.0 if s > 0 else 0.0, 0.0 if s > 0 else 180.0, 9)[1:-1]
    Poly(hole).draw(draw, fill=SH_SOCKET)
    col = mix(SH_GLOW, SH_SOCKET, 0.35) if dim else SH_GLOW
    gx, gy = x, y + r * 0.3
    glow(draw, gx, gy, r * 1.6 * glow_k, col, 0.8)
    Ell(gx, gy, r * 0.42 * glow_k, r * 0.42 * glow_k).draw(draw, fill=col)


def _sh_hair(draw, at, pts):
    for p in pts:
        stroke(draw, at(p), 0.7, SH_STITCH)


def _sh_head_front(draw, hx, hy, tilt, gape, k=SH_K, tongue=1.0, glow_k=1.0):
    """The head seen head-on, lolling to one side: a long skull with stitches across its brow and three lank
    hairs, a big socket and a small one under heavy lids, a blank light in each (one nearly out), a hole for a
    nose, the jaw hanging `gape` open on a few teeth and the tongue lolling out of it."""
    at = frame_at(hx, hy, tilt, 1, k)
    head = [Poly(at(oval(0.0, -1.8, 8.2, 6.8))), Poly(at(spline([(-6.6, -1.0), (-6.8, 5.0), (-4.6, 8.8 + gape), (4.6, 8.8 + gape), (6.8, 5.0),
                                                                  (6.6, -1.0)], n=4)))]
    mass(draw, head, SH_SKIN, sh=(1.8, 1.6), hi=(1.0, 1.0), tone=SH_SKIN_SH, hi_tone=SH_SKIN_LT)
    _sh_hair(draw, at, [[(-1.6, -8.2), (-2.6, -10.4), (-4.0, -10.6)], [(0.4, -8.6), (0.8, -11.0), (-0.2, -12.4)], [(2.4, -8.2), (4.0, -9.8)]])
    stroke(draw, at([(-5.4, -4.6), (-1.0, -5.6), (3.4, -4.8)]), 0.7, SH_STITCH)
    for u in (-4.2, -2.4, -0.6, 1.2, 2.8):
        stroke(draw, at([(u - 0.3, -6.4), (u + 0.3, -3.8)]), 0.55, SH_STITCH)
    for (u, v, r, s, dim) in ((-3.5, -1.6, 3.0, 1, False), (3.6, -1.2, 2.4, -1, True)):
        (ex, ey), = at([(u, v)])
        _sh_socket(draw, ex, ey, r * k, s, glow_k, dim)
        # the brow drawn down to the nose
        brow(draw, *at([(u - s * 3.6, v - 3.4)])[0], *at([(u + s * 2.4, v - 1.8)])[0], 1.0, 0.4, SH_STITCH)
    Poly(at([(-0.9, 2.3), (0.9, 2.3), (0.0, 0.7)])).draw(draw, fill=SH_SOCKET)
    Poly(at(spline([(-4.6, 3.4), (4.6, 3.4), (4.0, 6.0 + gape), (0.0, 7.6 + gape), (-4.0, 6.0 + gape)], n=3))).draw(draw, fill=SH_MAW)
    for (u, v, h) in ((-2.6, 3.4, 1.8), (1.4, 3.4, 1.5), (-0.6, 7.0 + gape, -1.6), (2.8, 6.4 + gape, -1.4)):
        Poly(at([(u - 0.9, v), (u + 0.9, v), (u + 0.6, v + h), (u - 0.6, v + h)])).draw(draw, fill=TOOTH)
    if tongue > 0:
        tl = 2.0 + tongue * 1.8
        mass(draw, Poly(at(spline([(-0.6, 5.0 + gape * 0.6), (2.8, 5.0 + gape * 0.6), (3.0, 5.0 + gape * 0.6 + tl), (1.2, 6.4 + gape * 0.6 + tl),
                                   (-0.6, 5.0 + gape * 0.6 + tl * 0.8)], n=3))), SH_TONGUE, sh=(0.6, 0.6), hi=None, lw=0.7)
        stroke(draw, at([(1.2, 5.6 + gape * 0.6), (1.2, 5.0 + gape * 0.6 + tl * 0.7)]), 0.45, shade(SH_TONGUE, 1.4))


def _sh_head_side(draw, hx, hy, d, gape, k=SH_K, tilt=0.0, tongue=1.0, glow_k=1.0):
    """The head in profile: thrust forward off the chest, stitches over a brow drawn down over a sunk socket,
    a blunt upper jaw and the lower one, shorter, hanging `gape` further open under it, the tongue lolling
    out over it."""
    at = frame_at(hx, hy, d * tilt, d, k)
    Poly(at([(-2.0, 2.0), (7.4, 2.4), (5.6, 8.0 + gape), (-2.0, 7.0)])).draw(draw, fill=SH_MAW)
    for u in (1.8, 4.2):
        Poly(at([(u - 0.8, 7.6 + gape), (u + 0.8, 7.6 + gape), (u + 0.5, 5.4 + gape), (u - 0.5, 5.4 + gape)])).draw(draw, fill=TOOTH)
    jaw = Poly(at([(-4.6, 1.5), (-0.6, 6.6 + gape * 0.6), (5.4, 7.0 + gape), (6.2, 9.0 + gape), (4.2, 10.8 + gape), (-2.4, 10.0 + gape * 0.6),
                   (-5.8, 5.6)]))
    mass(draw, jaw, shade(SH_SKIN, 0.6), sh=(0.8, 0.8), hi=None, lw=1.1, tone=SH_SKIN_SH)
    if tongue > 0:
        tl = 1.8 + tongue * 1.8
        mass(draw, Poly(at(spline([(3.0, 5.6 + gape * 0.8), (7.6, 6.0 + gape * 0.8), (8.2, 6.8 + gape * 0.8 + tl), (6.8, 7.6 + gape * 0.8 + tl),
                                   (5.6, 7.0 + gape * 0.8)], n=3))), SH_TONGUE, sh=(0.6, 0.6), hi=None, lw=0.7)
    skull = [Poly(at(oval(-0.6, -2.0, 7.6, 6.6))),
             Poly(at([(1.0, -6.6), (7.6, -4.4), (8.2, 1.4), (6.8, 2.9), (-2.0, 3.6)]))]
    mass(draw, skull, SH_SKIN, sh=(1.8, 1.6), hi=(1.0, 1.0), tone=SH_SKIN_SH, hi_tone=SH_SKIN_LT)
    _sh_hair(draw, at, [[(-2.6, -8.2), (-5.0, -9.4), (-6.6, -8.4)], [(-0.6, -8.6), (-2.4, -11.0), (-4.6, -11.4)], [(1.6, -8.2), (0.8, -10.4)]])
    stroke(draw, at([(-4.6, -5.6), (-1.6, -6.8), (1.8, -6.6)]), 0.7, SH_STITCH)
    for u in (-3.6, -1.8, 0.0):
        stroke(draw, at([(u - 0.4, -7.6), (u + 0.4, -4.8)]), 0.55, SH_STITCH)
    for u in (4.0, 6.4):
        Poly(at([(u - 0.8, 2.5), (u + 0.8, 2.5), (u + 0.5, 4.4), (u - 0.5, 4.4)])).draw(draw, fill=TOOTH)
    (ex, ey), = at([(3.9, -2.4)])
    _sh_socket(draw, ex, ey, 2.8 * k, d, glow_k)
    brow(draw, *at([(0.2, -6.0)])[0], *at([(7.8, -3.6)])[0], 1.2, 0.5, SH_STITCH)
    Ell(*at([(7.3, 0.3)])[0], 0.7, 0.6).draw(draw, fill=SH_SOCKET)


def _shambler_side(draw, g, cx, base, d):
    # lumbering in profile: bent double under its hump, the head hanging forward of the chest and lower than
    # the hump, both arms held out ahead of it, short thick legs shuffling, one stepping and the other dragging
    step = g.step
    lean = g.k(0.0, 0.0, 2.0, ready=-11.0, strike=8.0, walk=3.0 if step > 0 else 0.0)
    bx = cx - d * 2.0 + d * g.k(0.0, ready=0.6, strike=0.0)
    hip = (bx, base - 13.0)
    chained = d > 0          # the manacle is on its right wrist: the near one walking right
    gape = g.k(1.0, 1.8, 3.2, ready=3.4, strike=3.0, walk=1.9 if g.passing else 1.0)
    tongue = g.k(1.0, 1.2, 1.8, ready=0.0, strike=0.6)
    glow_k = g.k(1.0, ready=1.3, strike=1.3)

    def body(u, v):
        a = math.radians(lean)
        uu, vv = u * math.cos(a) - v * math.sin(a), u * math.sin(a) + v * math.cos(a)
        return (hip[0] + d * uu, hip[1] + vv)

    def leg(near):
        # the near leg steps, the far one drags: frame 1 the near foot comes up and forward, frame 3 the far one
        # trails behind, its toe on the ground
        if g.walking:
            sw = (3.4 if near else -3.0) * step
        else:
            sw = g.k(0.0, ready=(-1.6 if near else 1.4), strike=(3.0 if near else -2.6))
        lift = 1.6 if g.walking and near and step > 0 else 0.0
        drag = g.walking and not near and step < 0
        h = hip[0] - d * (2.0 if near else -1.5)
        fx = h + d * sw
        col = shade(SH_SKIN, 0.9 if near else 1.9)
        mass(draw, Limb([(h, base - 13.0), (h + d * (0.8 + sw * 0.4), base - 8.0), (fx, base - 3.6 - lift)], [4.4, 4.0, 3.6]), col, sh=(1.0, 0.0), hi=None,
             lw=1.1, tone=SH_SKIN_SH)
        if drag:
            # the dragged foot tipped onto its toes, a scuff of dust behind it
            mass(draw, Poly(oval(fx + d * 1.4, base - 2.6, 4.4, 2.2, d * 24.0)), SH_SKIN_FAR, sh=(0.0, 0.7), hi=None, lw=1.1)
            dust(draw, fx - d * 4.4, base - 0.6, 0.42, SH_DUST)
        else:
            mass(draw, Poly(oval(fx + d * 1.8, base - 2.0 - lift, 4.8, 2.3)), SH_SKIN if near else SH_SKIN_FAR, sh=(0.0, 0.7), hi=None, lw=1.1,
                 tone=SH_SKIN_SH)

    def arm(near):
        col = SH_SKIN if near else SH_SKIN_FAR
        sw = (-step * 1.6 if near else step * 1.2) if g.walking else 0.0
        twitch = g.k(0.0, 0.6, 1.2)
        if g.ready:
            sh_ = body(3.0 if near else 5.0, -19.0)
            # reached out ahead under its chin, the hands dangling (drawn behind the head, which it has thrown back)
            wx, wy = hip[0] + d * (15.0 if near else 16.6), base - (25.0 if near else 27.6)
            ctrl = (hip[0] + d * 8.0, base - (30.0 if near else 32.0))
            hand, up = (wx + d * 1.6, wy + 2.6), False
        elif g.strike:
            sh_ = body(3.0 if near else 5.0, -18.0)
            wx, wy = cx + d * (15.0 if near else 12.4), base - (11.0 if near else 13.0)
            ctrl = (bx + d * 12.0, base - 24.0)
            hand, up = (wx + d * 1.6, wy + 3.0), False
        elif near:
            # the near arm hangs, bent back at the elbow, its knuckles at its knees
            sh_ = body(-3.4, -19.0)
            wx, wy = bx + d * (3.2 + sw), base - 15.0 - twitch
            ctrl = body(-7.6, -8.0)
            hand, up = (wx + d * 0.8, wy + 3.0), False
        else:
            # the far one held out ahead of it, under the chin
            sh_ = body(5.0, -18.0)
            wx, wy = bx + d * (13.4 + sw), base - 13.6 - twitch
            ctrl = body(7.0, -2.0)
            hand, up = (wx + d * 2.6, wy + 1.4), False
        pts = _bez(sh_, ctrl, (wx, wy), 5)
        mass(draw, Limb(pts, [5.2, 5.1, 4.9, 4.5, 4.1, 3.8], cap0=True), col, sh=(1.4, 1.0), hi=(0.8, 0.8) if near else None, lw=1.2,
             tone=SH_SKIN_SH if near else shade(SH_SKIN_FAR, 1.0), hi_tone=SH_SKIN_LT)
        if near == chained:
            (ax, ay), (ex, ey) = pts[4], pts[5]
            if not up:
                _sh_chain(draw, wx - d * (3.6 if near else 1.0), wy + (-0.6 if near else 2.6), -d * (0.5 + abs(step) * 0.8), n=3 if near else 2)
            _sh_manacle(draw, (ax + (ex - ax) * 0.3, ay + (ey - ay) * 0.3), (ex, ey), 4.3)
        _sh_hand(draw, hand[0], hand[1], col, d, spread=0.6 if g.ready else 0.0, up=up)

    arm(False)
    leg(False)
    _sh_stone(draw, *body(-6.0, -23.0), -90.0 - d * 22.0 + d * lean, w=3.6)
    leg(True)
    hem = Poly([body(-10.5, -4.0), body(-11.0, 4.0), body(-8.0, 2.0), body(-5.5, 5.5), body(-2.5, 2.5), body(0.5, 6.0), body(3.5, 2.5), body(6.5, 5.0),
                body(8.0, -4.0)])
    trunk = [Poly(oval(*body(-3.0, -18.0), 11.5, 10.5)), Poly(oval(*body(2.5, -13.0), 9.5, 9.0)), Poly(oval(*body(-1.5, -4.0), 9.5, 7.5)), hem]
    sash = Poly([body(1.0, -30.0), body(6.5, -28.0), body(-6.0, 4.0), body(-11.5, 2.0)])
    mass(draw, trunk, SH_RAG, sh=(2.2, 2.0), hi=(1.0, 1.0), tone=shade(SH_RAG, 1.1), hi_tone=SH_RAG_LT,
         patches=[(sash, SH_RAG_LT, shade(SH_RAG_LT, 1.0))])
    head = body(13.0, -15.6 + (0.8 if g.passing else 0.0)) if not g.ready else body(9.4, -18.0)
    if g.strike:
        slash(draw, cx + d * 8.0, base - 20.0, 13.0, -60.0 if d > 0 else 240.0, 70.0 if d > 0 else 110.0, SH_ARC, width=3.2, rim=SH_STITCH)
    if g.ready:
        arm(True)
    _sh_head_side(draw, head[0], head[1], d, gape, tilt=g.k(0.0, 4.0, 10.0, ready=-12.0, strike=6.0), tongue=tongue, glow_k=glow_k)
    if not g.ready:
        arm(True)
    if g.strike:
        dust(draw, cx + d * 16.0, base - 0.6, 0.7, SH_DUST)


def _shambler_front(draw, g, cx, base, back):
    # head-on and from behind: shoulders twice a player's width that roll from side to side as it steps, the
    # head hung in front of the chest (from behind, only its crown over the hump)
    step = g.step
    roll = g.k(0.0, walk=step * 1.5)
    tx = cx + roll
    rise = g.k(0.0, 0.0, 0.4, ready=-2.2, strike=1.6)
    m = -1.0 if back else 1.0       # its right shoulder is the camera's left head-on, the camera's right from behind
    gape = g.k(1.0, 1.8, 3.2, ready=3.4, strike=3.0, walk=1.9 if g.passing else 1.0)
    tongue = g.k(1.0, 1.2, 1.8, ready=0.0, strike=0.6)
    glow_k = g.k(1.0, ready=1.3, strike=1.3)
    tilt = g.k(13.0, 16.0, 20.0, ready=4.0, strike=6.0, walk=13.0 + step * 5.0)
    near = g.k(1.0, ready=1.0, strike=1.1)
    hy = base - 28.6 + (0.6 if g.passing else 0.0) + rise + g.k(0.0, strike=2.4)
    if back:
        # the back of its big head lolling over its left shoulder, the stitches round it and its three hairs
        at = frame_at(tx + 6.4, base - 43.2, tilt * 0.8, 1, SH_K)
        mass(draw, Poly(at(oval(0.0, 0.0, 7.6, 6.6))), shade(SH_SKIN, 0.4), sh=(1.6, 1.4), hi=(0.8, 0.8), lw=1.2, tone=SH_SKIN_SH, hi_tone=SH_SKIN_LT)
        stroke(draw, at([(-6.0, 0.4), (-1.0, 2.0), (5.0, 0.6)]), 0.7, SH_STITCH)
        for u in (-4.6, -2.6, -0.6, 1.4, 3.4):
            stroke(draw, at([(u - 0.3, -0.6 + abs(u) * 0.1), (u + 0.3, 2.4 - abs(u) * 0.1)]), 0.55, SH_STITCH)
        _sh_hair(draw, at, [[(-1.8, -6.0), (-3.0, -8.6), (-4.6, -8.8)], [(0.6, -6.4), (1.2, -9.2), (0.0, -10.6)], [(2.8, -5.8), (4.6, -7.6)]])
    else:
        _sh_stone(draw, tx + 7.5, base - 37.0 + rise, -76.0)
    for s in (-1, 1):
        # the leg that steps comes up off the ground; the other drags, its foot tipped on its toes
        lift = 2.0 if g.walking and step * s > 0 else 0.0
        drag = g.walking and step * s < 0
        lx = cx + s * 5.8
        mass(draw, Limb([(lx - s * 0.4, base - 13.0), (lx + s * 0.6, base - 3.6 - lift)], [4.4, 3.8]), shade(SH_SKIN, 0.9), sh=(1.0, 0.0), hi=None,
             lw=1.1, tone=SH_SKIN_SH)
        foot = Poly(oval(lx + s * 1.0, base - 2.0 - lift, 4.6, 2.3 if not drag else 1.7))
        mass(draw, foot, SH_SKIN if not back else shade(SH_SKIN, 0.6), sh=(0.0, 0.7), hi=None, lw=1.1, tone=SH_SKIN_SH)
        if drag and not back:
            dust(draw, lx + s * 3.0, base - 0.4, 0.4, SH_DUST)
    hem = Poly([(tx - 10.5, base - 15.0), (tx - 11.5, base - 8.0), (tx - 8.5, base - 10.5), (tx - 6.0, base - 7.0), (tx - 3.0, base - 10.0),
                (tx, base - 6.5), (tx + 3.0, base - 10.5), (tx + 6.0, base - 7.5), (tx + 8.5, base - 10.5), (tx + 11.0, base - 8.5), (tx + 10.5, base - 15.0)])
    trunk = [Poly(oval(tx, base - 33.0 + rise, 15.0, 10.5)), Poly(oval(tx, base - 22.0 + rise * 0.6, 13.0, 10.0)), Poly(oval(tx, base - 14.5, 10.5, 5.5)), hem]
    sash = Poly([(tx - m * 16.0, base - 40.0 + rise), (tx - m * 11.0, base - 45.0 + rise), (tx + m * 12.5, base - 15.0), (tx + m * 8.0, base - 11.0)])
    patches = [(sash, SH_RAG_LT, shade(SH_RAG_LT, 1.0))]
    if not back:
        # a tear over the ribs
        patches.append((Poly(oval(tx - 6.4, base - 17.0, 3.4, 3.9)), SH_MAW, SH_MAW))
    mass(draw, trunk, SH_RAG, sh=(2.2, 2.0), hi=(1.0, 1.0), tone=shade(SH_RAG, 1.1), hi_tone=SH_RAG_LT, patches=patches)
    if back:
        # the rags split down the spine, a tear over its ribs (as in front), a patch sewn on, the stone in the hump
        Poly([(tx + 1.0, base - 29.0), (tx + 3.0, base - 21.0), (tx + 1.6, base - 13.0), (tx - 0.6, base - 21.0)]).draw(draw, fill=shade(SH_SKIN, 1.6))
        for v in (26.0, 22.6, 19.2, 15.8):
            Ell(tx + 1.2, base - v, 1.25, 1.1).draw(draw, fill=SH_SKIN)
        Poly(oval(tx + 7.4, base - 18.0, 3.4, 3.9)).draw(draw, fill=SH_MAW)
        for v in (20.0, 18.0, 16.0):
            stroke(draw, [(tx + 5.0, base - v + 0.5), (tx + 7.4, base - v - 0.3), (tx + 9.6, base - v + 0.5)], 1.0, SH_BONE)
        patch = Poly([(tx - 10.6, base - 26.6), (tx - 4.6, base - 27.4), (tx - 4.0, base - 21.4), (tx - 10.0, base - 20.6)])
        mass(draw, patch, SH_RAG_LT, sh=(0.8, 0.8), hi=None, lw=0.9, tone=shade(SH_RAG_LT, 1.0))
        for (a, b) in (((tx - 10.4, base - 25.0), (tx - 9.0, base - 26.0)), ((tx - 4.6, base - 25.8), (tx - 6.0, base - 26.6)),
                       ((tx - 4.4, base - 22.4), (tx - 5.8, base - 21.4)), ((tx - 10.0, base - 22.0), (tx - 8.6, base - 21.0))):
            stroke(draw, [a, b], 0.5, SH_STITCH)
        _sh_stone(draw, tx - 6.0, base - 33.0 + rise, -102.0, k=1.1)
    else:
        for v in (19.0, 17.0, 15.0):
            stroke(draw, [(tx - 8.8, base - v + 0.5), (tx - 6.4, base - v - 0.3), (tx - 4.2, base - v + 0.5)], 1.0, SH_BONE)
    if g.strike and not back:
        slash(draw, tx, base - 22.0, 14.0, 200.0, 340.0, SH_ARC, width=3.0, rim=SH_STITCH, squash=0.6)

    def arms(head_drawn):
        for s in (-1, 1):
            sw = step * s * 1.0 if g.walking else 0.0
            twitch = g.k(0.0, 0.6, 1.2)
            reach = (s == -1) if back else (s == 1)      # its left arm is the one held out
            sx, sy = tx + s * 13.0, base - 35.0 + rise
            chained = s == -m
            if g.ready:
                # both raised up and out to grab, the hands spread beside its head
                wx, wy = tx + s * 15.6, base - 37.6 + rise
                pts = _bez((sx, sy), (tx + s * 21.0, base - 30.0), (wx, wy), 5)
                mass(draw, Limb(pts, [5.0, 4.9, 4.7, 4.4, 4.1, 3.8], cap0=True), SH_SKIN if not back else shade(SH_SKIN, 0.6), sh=(1.4, 1.0),
                     hi=(0.8, 0.8), lw=1.2, tone=SH_SKIN_SH, hi_tone=SH_SKIN_LT)
                if chained:
                    _sh_manacle(draw, pts[4], pts[5], 4.3)
                _sh_hand(draw, wx, wy + 2.4, SH_SKIN if not back else shade(SH_SKIN, 0.6), k=1.2 if not back else 1.0, spread=0.7)
                continue
            if g.strike:
                # brought down together before it, the hands slammed low
                wx, wy = tx + s * 8.6, base - 12.6
                pts = _bez((sx, sy), (tx + s * 20.0, base - 26.0), (wx, wy), 5)
                mass(draw, Limb(pts, [5.0, 5.0, 4.9, 4.8, 4.8, 4.9], cap0=True), SH_SKIN if not back else shade(SH_SKIN, 0.6), sh=(1.4, 1.0),
                     hi=(0.8, 0.8), lw=1.2, tone=SH_SKIN_SH, hi_tone=SH_SKIN_LT)
                if chained:
                    _sh_manacle(draw, pts[4], pts[5], 4.6)
                _sh_hand(draw, wx, wy + 3.0, SH_SKIN if not back else shade(SH_SKIN, 0.6), k=1.25 * near)
                continue
            if reach and not back:
                # toward the camera: the forearm foreshortened, the hand the biggest thing on it
                wx, wy = cx + s * 14.0, base - 21.0 + sw - twitch
                mass(draw, Limb(_bez((sx, sy), (cx + s * 20.5, base - 26.0), (wx, wy), 5), [5.0, 4.9, 4.8, 4.8, 4.9, 5.1], cap0=True), SH_SKIN,
                     sh=(1.4, 1.0), hi=(0.8, 0.8), lw=1.2, tone=SH_SKIN_SH, hi_tone=SH_SKIN_LT)
                _sh_hand(draw, wx - s * 0.5, wy + 3.0, SH_SKIN, k=1.25)
            elif reach:
                # away from the camera: the upper arm and the elbow, the rest beyond them
                mass(draw, Limb(_bez((sx, sy), (cx + s * 19.5, base - 30.0), (cx + s * 17.4, base - 21.0 + sw), 4), [5.0, 4.9, 4.8, 4.7, 4.6], cap0=True),
                     shade(SH_SKIN, 0.6), sh=(1.4, 1.0), hi=None, lw=1.2, tone=SH_SKIN_SH)
            else:
                wx, wy = cx + s * 16.0, base - 13.0 + sw - twitch
                mass(draw, Limb(_bez((sx, sy), (cx + s * 19.5, base - 24.0), (wx, wy), 5), [5.0, 4.9, 4.7, 4.4, 4.1, 3.8], cap0=True), SH_SKIN,
                     sh=(1.4, 1.0), hi=(0.8, 0.8), lw=1.2, tone=SH_SKIN_SH, hi_tone=SH_SKIN_LT)
                _sh_hand(draw, wx, wy + 3.2, SH_SKIN)
                _sh_chain(draw, wx + s * 2.4, wy - 0.4, step * 1.0)       # over the hand: beside it, the hand hid it
                _sh_manacle(draw, (wx + s * 0.5, wy - 3.2), (wx, wy), 4.6)

    if back:
        arms(False)
        return
    if g.ready:
        arms(False)
        _sh_head_front(draw, tx + 1.6, hy, tilt, gape, tongue=tongue, glow_k=glow_k)
        return
    _sh_head_front(draw, tx + 1.6, hy, tilt, gape, k=SH_K * near, tongue=tongue, glow_k=glow_k)
    arms(True)
    if g.strike:
        dust(draw, tx - 8.0, base - 0.4, 0.7, SH_DUST)
        dust(draw, tx + 8.0, base - 0.4, 0.7, SH_DUST)


def draw_mob_shambler(draw, ox, oy, direction, frame):
    d, back, base, cx, _ = _setup(ox, oy, direction, frame, bob=STILL)
    g = Gait(frame)
    if d:
        _shambler_side(draw, g, cx, base, d)
    else:
        _shambler_front(draw, g, cx, base, back)


# ===================================================================
# GIANT RAT (112) -- the Citadel's mob: a fat grey rat as high as a player's waist, round
# pink ears, a long pink tail whipping behind it, buck teeth, red eyes, pink paws
# ===================================================================

# Fast and weak, the first thing a new player fights. A quadruped as the Wolf is one: scurrying
# in profile, and up and down the screen the animal coming at the camera (the head biggest and
# low, the rump beyond it and darker) and leaving it (the rump and the tail nearest, the ears
# over the back). A warm mid grey with a dark back and a pale belly holds on the Citadel's
# grass, its wheat and its ploughed earth; the pink of the ears, the tail and the paws is what
# says rat. Drawn chibi: a head as big as its body, two great round ears (a bite out of the near
# one), a scowl over a red eye, two yellow buck teeth, its hackles a crest of tufts. It sniffs and
# sits up when it stands; it scurries in a bound, stretched out and gathered in turn; drawn back,
# it crouches with its hackles up, its ears flat and its teeth bared, its tail stiff in the air;
# and it nips with a lunge, jaws wide and fore paws thrown out.
RAT = (150, 138, 146)
RAT_DK = (86, 76, 98)
RAT_BELLY = (236, 226, 218)
RAT_PINK = (250, 166, 178)
RAT_PINK_DK = (214, 112, 134)
RAT_NOSE = (236, 92, 122)
RAT_EYE = (236, 36, 52)
RAT_LID = (52, 30, 46)
RAT_TOOTH = (252, 236, 186)
RAT_MOUTH = (124, 34, 56)


def _rat_tail(draw, pts, w0=2.2, w1=0.7):
    """The tail, pink, tapering, ringed with darker scales along it."""
    pts = spline(pts, closed=False, n=4)
    n = len(pts)
    ws = [w0 + (w1 - w0) * i / (n - 1.0) for i in range(n)]
    cel(draw, Limb(pts, ws), RAT_PINK, sh=(0.5, 0.6), lw=0.7)
    for i in range(2, n - 2, 2):
        (x0, y0), (x1, y1) = pts[i - 1], pts[i + 1]
        tx, ty = x1 - x0, y1 - y0
        ln = math.hypot(tx, ty) or 1.0
        nx, ny = -ty / ln * ws[i] * 0.9, tx / ln * ws[i] * 0.9
        x, y = pts[i]
        stroke(draw, [(x + nx, y + ny), (x - nx, y - ny)], 0.45, RAT_PINK_DK)


def _rat_ear(draw, x, y, k=1.0, far=False, back=False, notch=False, flat=0.0, d=1):
    """A great round ear, pink all through: darker in its cup, or the coat's grey on its back. `notch`: a bite
    out of its rim (it has been in fights). `flat` lays it back along the head (ready)."""
    rx, ry = 5.3 * k * (1.0 + flat * 0.25), 5.7 * k * (1.0 - flat * 0.35)
    pts = oval(x, y, rx, ry, d * flat * 30.0, n=28)
    if notch:
        i = 21 + (2 if d > 0 else -2)                    # a V bitten out of the rim, up and toward the face
        pts[i] = (x + (pts[i][0] - x) * 0.5, y + (pts[i][1] - y) * 0.5)
    shape = [Poly(pts)]
    if back:
        mass(draw, shape, mix(RAT_PINK, RAT, 0.5), sh=(1.28, 1.28), hi=None, line_col=ink(RAT), lw=1.04)
        return
    pink = RAT_PINK if not far else shade(RAT_PINK, 1.0)
    cup = Poly(oval(x + 0.4 * d, y + 0.6, rx * 0.62, ry * 0.66, d * flat * 30.0))
    mass(draw, shape, pink, sh=None, hi=None, lw=1.04, line_col=ink(RAT), patches=[(cup, RAT_PINK_DK, shade(RAT_PINK_DK))])


def _rat_eye(draw, x, y, r=1.6, side=1, glare=1.0):
    """A small red eye in a dark lid, a hot glint in it, and a brow drawn down over it toward the snout (`side`)."""
    bead(draw, x, y, r, RAT_EYE, ring=RAT_LID, glint=(255, 236, 236))
    Ell(x + r * 0.4, y + r * 0.4, r * 0.18, r * 0.18).draw(draw, fill=(255, 190, 190))
    brow(draw, x - side * 2.4, y - 2.8 * glare, x + side * 2.2, y - 1.0, 1.0, 0.35, RAT_LID)


def _rat_foot(draw, x, y, d=0, r=2.5, far=False):
    """A pink paw, its toes splayed."""
    col = RAT_PINK if not far else shade(RAT_PINK, 1.0)
    cel(draw, Ell(x + d * 1.0, y, r, r * 0.6), col, sh=(0.0, 0.5), lw=0.7)
    for k in ((-1, 0, 1) if not d else (0, 1)):
        tx = x + (k * r * 0.6 if not d else d * (r + 0.6 - k * 1.0))
        Ell(tx, y + r * 0.35, 0.55, 0.45).draw(draw, fill=shade(col, 1.2))


def _rat_head_side(draw, hx, hy, d, tilt, gape, k=1.0):
    """The head in profile about (hx, hy): a big round skull and a long snout, the dark cap down its back, its
    jaw pale; the buck teeth under the tip of the snout and the lower jaw swung open `gape`."""
    at = frame_at(hx, hy, d * tilt, d, k)
    if gape > 0.3:
        Poly(at([(2.6, 2.6), (9.4, 2.8), (9.0, 4.2 + gape * 1.4), (2.6, 5.0 + gape)])).draw(draw, fill=RAT_MOUTH)
        jaw = Poly(at([(-2.0, 3.6), (4.0, 3.8 + gape * 0.6), (8.6, 3.6 + gape * 1.6), (8.4, 5.2 + gape * 1.8), (2.6, 6.8 + gape * 0.8),
                       (-2.4, 6.0)]))
        mass(draw, jaw, RAT_BELLY, sh=(0.96, 0.96), hi=None, lw=1.04, line_col=ink(RAT))
        (fx, fy), (tx, ty) = at([(7.6, 3.6 + gape * 1.6), (7.8, 1.4 + gape * 1.6)])
        fang(draw, fx, fy, tx - fx, ty - fy, 0.75, RAT_TOOTH)
    skull = [Poly(at(oval(0.0, 0.0, 7.0, 6.2))),
             Poly(at(spline([(0.6, -5.8), (5.6, -3.8), (9.2, -1.2), (10.6, 1.0), (9.8, 2.8), (6.0, 3.6), (0.0, 5.8)], closed=False, n=4))),
             Poly(at(lock(-3.6, 3.0, -3.6, 2.4, 1.9, 0.3))), Poly(at(lock(-1.0, 4.6, -2.6, 3.4, 1.7, 0.3)))]
    cap = Poly(at([(-8.0, -9.0), (12.0, -9.0), (12.0, -0.6), (6.0, -2.6), (0.0, -2.8), (-8.0, -1.6)]))
    cheek = Poly(at([(-3.0, 2.6), (4.0, 2.0), (12.0, 2.0), (12.0, 9.0), (-3.0, 9.0)]))
    (gx, gy), = at([(-1.8, -3.6)])
    mass(draw, skull, RAT, sh=(1.6, 1.6), hi=(0.84, 0.84), gloss=(gx, gy, 2.4, 1.2),
         patches=[(cap, RAT_DK, shade(RAT_DK, 0.8)), (cheek, RAT_BELLY, shade(RAT_BELLY, 0.9))])
    # the buck teeth, two long yellow chisels under the snout's tip
    (rx, ry), (tx, ty) = at([(8.2, 2.8), (8.3, 5.2 + gape * 0.2)])
    cel(draw, Limb([(rx, ry), (tx, ty)], [1.3, 1.15]), RAT_TOOTH, sh=None, lw=0.5)
    stroke(draw, [((rx + tx) / 2.0 + 0.1, ry + 0.4), ((rx + tx) / 2.0 + 0.1, ty - 0.2)], 0.35, shade(RAT_TOOTH, 1.6))
    for (u, v) in ((-1.0, 6.0), (0.8, 7.8), (-2.4, 3.4)):
        (w0x, w0y), (w1x, w1y) = at([(7.6, 1.8), (u, v)])
        stroke(draw, [(w0x, w0y), (w1x + (w0x - w1x) * 0.0, w1y)], 0.45, RAT_LID)
    (nx_, ny_), = at([(10.4, 0.8)])
    cel(draw, Ell(nx_, ny_, 1.8 * k, 1.5 * k), RAT_NOSE, sh=None, lw=0.6)
    Ell(nx_ - 0.5, ny_ - 0.5, 0.6, 0.4).draw(draw, fill=(255, 210, 220))
    (ex, ey), = at([(3.4, -1.0)])
    _rat_eye(draw, ex, ey, 1.85 * k, d)


def _rat_side(draw, g, cx, base, d):
    step = g.step
    # the bound: stretched out (frame 1), passing over (2, up), gathered in (3); crouched to nip, then thrown out
    stretch = g.k(0.0, 0.0, -0.8, ready=-2.2, strike=1.8, walk=1.8 * step)
    crouch = g.k(0.0, 0.0, -0.4, ready=2.2, strike=-0.6, walk=-1.0 if g.passing else (0.4 if step < 0 else 0.0))
    lean = g.k(0.0, -4.0, -12.0, ready=5.0, strike=-6.0, walk=-4.0 * step)       # rearing up to sniff at idle's peak
    arch = g.k(1.0, 1.0, 1.1, ready=1.9, strike=1.3, walk=1.0 - 0.5 * step)
    bx = cx - d * (3.0 + (1.0 if g.strike else 0.0))
    by = base - 10.6 + crouch
    at = frame_at(bx, by, d * lean, d)
    # the tail, up behind in a whip: stiff and high drawn back, lashed flat in the strike
    whip = g.k(0.0, 0.6, 1.2, ready=-1.0, strike=1.6, walk=step)
    if g.ready:
        tail = [(-12.0, -1.0), (-16.6, -6.0), (-17.4, -13.0), (-15.6, -19.0 - whip), (-12.6, -22.0)]
    elif g.strike:
        tail = [(-12.0, 0.0), (-15.6, -2.0), (-17.6, -6.4), (-17.6, -11.0), (-15.4, -15.2)]
    else:
        tail = [(-12.0, 0.0), (-16.4, 1.4 + whip), (-18.4, -4.0), (-17.4, -10.2 + whip), (-14.0 - whip, -15.4)]
    _rat_tail(draw, at(tail))

    def leg(near, front):
        col = RAT if near else shade(RAT, 0.9)
        u0 = (6.0 + stretch * 0.6 if front else -6.8 - stretch * 0.3) + (0.0 if near else 1.6)
        (hx0, hy0), = at([(u0, 3.0)])
        if g.strike and front:
            fx, fy = hx0 + d * (5.6 if near else 4.0), base - (5.6 if near else 4.4)
        elif g.strike:
            fx, fy = hx0 - d * (5.0 if near else 3.6), base
        elif g.ready:
            fx, fy = hx0 + d * (1.2 if front else -1.8), base
        elif g.idle and front and g.t == 2:
            fx, fy = hx0 + d * 2.0, base - (3.4 if near else 2.8)          # sat up, its fore paws lifted
        else:
            sw = (stretch * 1.6 if front else -stretch * 1.4) + (0.6 * step if near else -0.6 * step)
            fx = hx0 + d * sw
            fy = base - (1.2 if (g.passing and front == near) else 0.0) - (0.0 if near else 0.6)
        if front:
            cel(draw, Limb([(hx0, hy0), (fx, fy - 1.6)], [2.4, 1.8]), col, sh=(0.6, 0.0), lw=0.8)
            _rat_foot(draw, fx, fy - 1.0, d, r=2.5, far=not near)
        else:
            knee = (hx0 - d * 1.6, (hy0 + fy) / 2.0 + 0.4)
            cel(draw, Limb([(hx0, hy0 - 1.0), knee, (fx, fy - 1.6)], [3.4, 2.4, 1.8]), col, sh=(0.6, 0.0), lw=0.8)
            _rat_foot(draw, fx, fy - 1.0, d, r=3.0, far=not near)

    leg(False, False)
    leg(False, True)
    body = [Poly(at(oval(-5.4, 0.4, 9.4 + stretch * 0.3, 8.0 + g.breath * 0.3))), Poly(at(oval(4.0 + stretch * 0.6, 1.4, 7.4, 6.6)))]
    for (u, h) in ((-9.0, 2.6), (-4.6, 3.6), (-0.4, 3.0)):
        top = -7.6 if u < -2.0 else -6.6
        body.append(Poly(at(lock(u, top + 1.4, -1.6 - h * 0.3 * arch, -h * arch, 1.9, 0.4))))
    saddle = Poly(at([(-18.0, -24.0), (16.0, -24.0), (16.0, -3.6), (6.0, -4.2), (-4.0, -4.6), (-12.0, -2.4), (-18.0, 0.0)]))
    under = Poly(at([(14.0, 3.6), (4.0, 4.6), (-6.0, 4.8), (-11.0, 4.0), (-11.0, 14.0), (14.0, 14.0)]))
    (gx, gy), = at([(-7.6, -4.4)])
    mass(draw, body, RAT, sh=(1.92, 2.08), hi=(0.84, 1.12), gloss=(gx, gy, 3.6, 1.4),
         patches=[(saddle, RAT_DK, shade(RAT_DK, 0.8)), (under, RAT_BELLY, shade(RAT_BELLY, 0.9))])
    leg(True, False)
    leg(True, True)
    hdx = 11.2 + stretch * 1.1
    hdy = g.k(-1.4, -2.0, -3.0, ready=0.4, strike=-0.6) + (0.6 if g.walking and not g.passing else 0.0)
    tilt = g.k(0.0, -6.0, -8.0, ready=6.0, strike=-4.0)
    gape = g.k(0.0, ready=1.0, strike=2.2)
    (hx, hy), = at([(hdx, hdy)])
    flat = g.k(0.0, ready=1.0, strike=0.6)
    perk = g.k(0.0, -0.4, -1.0)
    hat = frame_at(hx, hy, d * (tilt + lean), d)
    (fx_, fy_), (nx_, ny_) = hat([(-0.8 - flat * 2.4, -7.4 + perk + flat * 2.0), (-5.0 - flat * 3.0, -6.8 + perk + flat * 2.4)])
    _rat_ear(draw, fx_, fy_, 0.96, far=True, flat=flat, d=d)
    _rat_head_side(draw, hx, hy, d, tilt + lean, gape, 1.12)
    _rat_ear(draw, nx_, ny_, 1.12, notch=True, flat=flat, d=d)
    if g.strike:
        (sx, sy), = hat([(10.2, 4.2)])
        snap(draw, sx, sy, 0.0 if d > 0 else 180.0, r=2.6, col=(255, 244, 226))


def _rat_face(draw, g, hx, hy, k, gape, flat):
    """The head coming at the camera: a big round skull with the dark stripe down its crown, a pale muzzle tapering
    down at us, the pink nose on its tip and the buck teeth under it, red eyes scowling either side."""
    for s in (-1, 1):
        _rat_ear(draw, hx + s * (8.2 + flat * 2.6) * k, hy - (6.2 - flat * 2.4) * k, k, notch=(s < 0), flat=flat, d=s)
    skull = [Poly(oval(hx, hy, 9.4 * k, 7.6 * k)),
             Poly(spline([(hx - 6.6 * k, hy + 1.6 * k), (hx - 3.0 * k, hy + 7.4 * k), (hx, hy + 8.8 * k), (hx + 3.0 * k, hy + 7.4 * k),
                          (hx + 6.6 * k, hy + 1.6 * k)], closed=False, n=4))]
    # scruffy cheeks: tufts of fur standing out either side of the jaw, which widen the face
    for s in (-1, 1):
        for (v, dx, dy) in ((0.8, 4.0, 0.6), (3.4, 3.4, 2.4)):
            skull.append(Poly(lock(hx + s * 8.0 * k, hy + v * k, s * dx * k, dy * k, 1.8 * k, 0.3)))
    stripe = Poly([(hx - 4.4 * k, hy - 9.0 * k), (hx + 4.4 * k, hy - 9.0 * k), (hx + 2.4 * k, hy - 2.6 * k), (hx + 1.0 * k, hy + 2.6 * k),
                   (hx - 1.0 * k, hy + 2.6 * k), (hx - 2.4 * k, hy - 2.6 * k)])
    muzzle = Poly([(hx - 12.0 * k, hy + 3.2 * k), (hx - 4.4 * k, hy + 2.6 * k), (hx, hy + 3.8 * k), (hx + 4.4 * k, hy + 2.6 * k),
                   (hx + 12.0 * k, hy + 3.2 * k), (hx + 12.0 * k, hy + 12.0 * k), (hx - 12.0 * k, hy + 12.0 * k)])
    if gape > 0.3:
        Poly(oval(hx, hy + 8.6 * k + gape * 0.8, 2.8 * k, 1.4 * k + gape * 0.9)).draw(draw, fill=RAT_MOUTH)
        fang(draw, hx - 1.4 * k, hy + 9.6 * k + gape * 1.6, 0.1, -1.6, 0.6, RAT_TOOTH)
        fang(draw, hx + 1.4 * k, hy + 9.6 * k + gape * 1.6, -0.1, -1.6, 0.6, RAT_TOOTH)
    mass(draw, skull, RAT, sh=(1.92, 1.6), hi=(0.84, 0.84), gloss=(hx - 4.0 * k, hy - 3.6 * k, 2.6 * k, 1.2 * k),
         patches=[(stripe, RAT_DK, shade(RAT_DK, 0.8)), (muzzle, RAT_BELLY, shade(RAT_BELLY, 0.9))])
    teeth = Poly([(hx - 2.0 * k, hy + 7.0 * k), (hx + 2.0 * k, hy + 7.0 * k), (hx + 1.8 * k, hy + 10.0 * k + gape * 0.3),
                  (hx - 1.8 * k, hy + 10.0 * k + gape * 0.3)])
    cel(draw, teeth, RAT_TOOTH, sh=None, lw=0.5)
    stroke(draw, [(hx, hy + 7.6 * k), (hx, hy + 9.6 * k + gape * 0.3)], 0.4, shade(RAT_TOOTH, 1.8))
    for s in (-1, 1):
        for (u, v) in ((11.8, 3.4), (11.4, 7.0), (9.4, 9.6)):
            stroke(draw, [(hx + s * 3.0 * k, hy + 5.6 * k), (hx + s * u * k, hy + v * k)], 0.45, RAT_LID)
    cel(draw, Ell(hx, hy + 6.2 * k, 2.2 * k, 1.7 * k), RAT_NOSE, sh=None, lw=0.6)
    Ell(hx - 0.6 * k, hy + 5.6 * k, 0.7 * k, 0.45 * k).draw(draw, fill=(255, 210, 220))
    for s in (-1, 1):
        _rat_eye(draw, hx + s * 4.6 * k, hy - 0.4 * k, 1.8 * k, -s)


def _rat_front(draw, g, cx, base):
    step = g.step
    crouch = g.k(0.0, 0.0, -0.6, ready=1.6, strike=-0.4, walk=-0.8 if g.passing else 0.0)
    arch = g.k(1.0, 1.0, 1.1, ready=1.9, strike=1.3)
    # the tail whipping in the air over it all, beyond the back
    whip = g.k(0.0, 0.8, 1.6, ready=-2.0, strike=2.0, walk=step * 1.4)
    _rat_tail(draw, [(cx + 5.0, base - 20.0), (cx + 13.0, base - 17.4), (cx + 18.0, base - 23.0 + whip), (cx + 14.6 + whip, base - 30.0 - whip * 0.5),
                     (cx + 9.0 + whip, base - 33.0 + abs(whip) * 0.4)])
    by = base - 17.0 + crouch
    rump = [Poly(oval(cx, by, 11.4, 9.4))]
    rump += [Poly(lock(cx + u, by - 7.4 + abs(u) * 0.12, u * 0.12, -h * arch, 1.9, 0.3)) for (u, h) in ((-5.0, 2.8), (-0.6, 3.6), (3.8, 2.8))]
    mass(draw, rump, RAT_DK, sh=(1.92, 1.6), hi=(0.84, 0.84))
    for s in (-1, 1):
        _rat_foot(draw, cx + s * 11.4, base - 3.9, r=2.7, far=True)
        cel(draw, Ell(cx + s * 9.0, base - 8.4 + crouch * 0.5, 4.8, 5.8), shade(RAT, 0.7), sh=(0.6, 0.6))
    mass(draw, [Poly(oval(cx, base - 7.4 + crouch * 0.5, 8.4, 6.2))], RAT, sh=(1.6, 1.6), hi=None,
         patches=[(Poly(oval(cx, base - 5.6 + crouch * 0.5, 5.6, 4.8)), RAT_BELLY)])
    for s in (-1, 1):
        if g.strike:
            px, py = cx + s * 13.4, base - 15.4
            cel(draw, Limb([(cx + s * 6.4, base - 8.0), (cx + s * 11.0, base - 11.0), (px, py)], [2.6, 2.4, 2.1]), RAT, sh=None, lw=0.8)
            _rat_foot(draw, px + s * 0.4, py - 0.8, r=3.0)
            for kk in (-1, 0, 1):
                fang(draw, px + s * 0.4 + kk * 1.3, py - 1.6, kk * 0.4, -1.6, 0.4, RAT_TOOTH)
            continue
        fwd = step * s
        lift = 1.4 if fwd < 0 else 0.0
        if g.idle and g.t == 2:
            lift = 2.4
        _rat_foot(draw, cx + s * 5.8, base - 1.5 - lift, r=2.8)
    k = g.k(1.08, ready=1.08, strike=1.2)
    hx = cx + step * 0.6
    hy = base - 12.6 + g.k(0.0, -0.6, -1.4, ready=1.6, strike=-1.6) + (0.6 if g.walking and not g.passing else 0.0)
    _rat_face(draw, g, hx, hy, k, g.k(0.0, ready=1.2, strike=2.6), g.k(0.0, ready=1.0, strike=0.5))
    if g.strike:
        snap(draw, hx + 6.4, hy + 11.4, 70.0, r=2.6, col=(255, 244, 226))


def _rat_back(draw, g, cx, base):
    step = g.step
    crouch = g.k(0.0, 0.0, -0.4, ready=1.4, strike=-0.4, walk=-0.8 if g.passing else 0.0)
    arch = g.k(1.0, 1.0, 1.1, ready=1.9, strike=1.3)
    # beyond the back: the head's crown and its two great ears, laid back to nip and down to bite
    flat = g.k(0.0, ready=1.0, strike=0.6)
    hy = base - 21.2 + g.k(0.0, -0.4, -1.0, ready=1.8, strike=3.2) + (0.4 if g.walking and not g.passing else 0.0)
    hx = cx + step * 0.6
    for s in (-1, 1):
        _rat_ear(draw, hx + s * (7.6 + flat * 2.4), hy - 2.4 + flat * 2.0, 0.94, back=True, flat=flat, d=s)
    mass(draw, [Poly(oval(hx, hy, 7.6, 6.0))], RAT_DK, sh=(1.6, 1.28), hi=None)
    if g.strike:
        snap(draw, cx + 12.4, base - 30.6, -70.0, r=2.6, col=(255, 244, 226))
    for s in (-1, 1):
        lift = 1.4 if step * s < 0 else 0.0
        if g.strike:
            lift = 2.2
        _rat_foot(draw, cx + s * 10.6, base - 1.3 - lift, r=3.2)
    by = base - 12.0 + crouch
    body = [Poly(oval(cx, by, 12.2, 9.6 + g.breath * 0.3))]
    body += [Poly(lock(cx + u, by - 8.6 + abs(u) * 0.14, u * 0.1, -h * arch, 1.9, 0.3)) for (u, h) in ((-4.4, 2.8), (0.0, 3.6), (4.4, 2.8))]
    saddle = Poly(spline([(cx - 7.0, by - 12.0), (cx + 7.0, by - 12.0), (cx + 5.4, by - 2.0), (cx + 2.4, by + 4.0), (cx - 2.4, by + 4.0),
                          (cx - 5.4, by - 2.0)], n=4))
    mass(draw, body, RAT, sh=(1.92, 1.92), hi=(0.84, 0.84), gloss=(cx - 5.0, by - 5.0, 3.0, 1.2), patches=[(saddle, RAT_DK, shade(RAT_DK, 0.8))])
    # the tail nearest, out from under the rump and along the ground, lashing; stiff in the air drawn back
    whip = g.k(0.0, 0.8, 1.6, strike=2.0, walk=step * 1.6)
    if g.ready:
        tail = [(cx, by + 6.0), (cx + 4.0, by + 7.4), (cx + 9.0, by + 2.0), (cx + 9.6, by - 6.0), (cx + 7.0, by - 12.0)]
    else:
        tail = [(cx, by + 6.0), (cx + whip * 1.4, base - 1.4), (cx + 8.0, base - 0.8), (cx + 14.0 + whip, base - 3.2),
                (cx + 17.4 + whip, base - 8.0 - whip)]
    _rat_tail(draw, tail, w0=2.4)


def draw_mob_rat(draw, ox, oy, direction, frame):
    d, back, base, cx, _ = _setup(ox, oy, direction, frame, bob=(0, 0, 0, 0))
    g = Gait(frame)
    if d:
        _rat_side(draw, g, cx, base, d)
    elif back:
        _rat_back(draw, g, cx, base)
    else:
        _rat_front(draw, g, cx, base)


# ===================================================================
# SCRAP DRONE (117) -- the Colony's mob: a round hull of salvage hanging in the air under a
# rotor, one big red lens in a dark bezel glaring from under a visor, a hazard band, a plate of
# rust, a thruster pod either side, a claw dangling
# ===================================================================

# Fast and weak, and not a robot with arms and legs as the roster's machines are: a ball of a hull
# (2026-12-10, `mob_kit`: drawn a size up, as big as a player's head and shoulders), its underside a
# dozen units over the ground, riding up and down through the walk instead of striding while the rotor
# turns (a blur of a disc and two blades) and the claw swings. Pale steel on the Colony's brown earth, a
# white panel and a plate of rust bolted on where its own were lost, a dent, a bent aerial with a lamp
# on its tip; the eye is its face and its one hot colour, a red lens in a dark bezel with a steel visor
# drawn down over it in a V (a machine can still glare). Two stubby thruster pods off its sides, each
# with a little blue jet under it, make its outline a drone's and not an egg's. From behind there is no
# eye but the plate of rust and the thruster's grille, three bars of blue fire; in profile the lens
# bulges off its nose under the visor's peak and the thruster's flame trails off its tail.
# A machine's idle is its lights: the lens looks one way and then the other and the aerial's lamp
# blinks. It hunches forward to aim, its lens charging white-hot in a halo, and the zap kicks it back,
# nose up, with a flash at the lens (the game draws the zap).
DR_HULL = (204, 212, 228)
DR_HULL_SH = (140, 148, 182)
DR_WHITE = (246, 248, 252)
DR_DARK = (66, 72, 96)
DR_DARK_LT = (112, 120, 150)
DR_BLADE = (232, 236, 244)
DR_CLAW = (150, 158, 182)
DR_RUST = (204, 114, 66)
DR_HAZ = (252, 204, 48)
DR_EYE = (255, 74, 44)
DR_EYE_HOT = (255, 226, 124)
DR_EYE_RING = (255, 150, 70)
DR_INK = (40, 44, 72)
DR_JET = ((84, 184, 255), (170, 232, 255), (255, 255, 255))
DR_ZAP = (255, 96, 64)
DR_K = 1.08        # the hull a size up
DR_VISOR = (150, 158, 190)


def _dr_hazard(at, u0, u1, v0, v1, step=4.4, slant=1.7):
    """Patches for a hazard band across the hull from u0 to u1 between v0 and v1: yellow, and dark bars
    slanting across it."""
    out = [(Poly(at([(u0, v0), (u1, v0), (u1, v1), (u0, v1)])), DR_HAZ)]
    u = u0 - step
    while u < u1 + slant:
        out.append((Poly(at([(u, v0), (u + step * 0.5, v0), (u + step * 0.5 - slant, v1), (u - slant, v1)])), DR_DARK))
        u += step
    return out


def _dr_rivets(draw, at, pts, col=DR_RUST):
    for (x, y) in at(pts):
        Ell(x, y, 0.65, 0.65).draw(draw, fill=shade(col, 2.6))


def _dr_rotor(draw, at, top, frame, k=1.0):
    """The rotor on its mast over the hull: a pale blur of a disc (its blades going round), and two blades
    across it, long one frame and short the next."""
    hub = at([(0.0, top - 4.8)])[0]
    mast = Poly(at([(-1.3, top - 4.8), (1.3, top - 4.8), (1.5, top + 1.2), (-1.5, top + 1.2)]))
    cel(draw, mast, DR_DARK, sh=None, lw=0.6, line_color=DR_INK)
    disc = draw.sub()
    Poly(oval(hub[0], hub[1], 16.0 * k, 3.0 * k)).draw(disc, fill=DR_BLADE + (84,))
    Poly(oval(hub[0], hub[1], 16.0 * k, 3.0 * k)).draw(disc, fill=None, outline=DR_HULL_SH + (150,), width=0.5)
    draw.merge(disc)
    span = (15.2 if frame % 2 == 0 else 7.0) * k
    for s in (-1, 1):
        mass(draw, Poly(oval(hub[0] + s * (span * 0.5 + 0.8), hub[1] + s * 0.25, span * 0.5, 1.45 * k, s * 2.0)), DR_BLADE,
             sh=(0.0, 0.6), hi=None, lw=0.6, line_col=DR_INK)
    mass(draw, Poly(oval(hub[0], hub[1], 2.4 * k, 1.9 * k)), DR_RUST, sh=(0.4, 0.5), hi=None, lw=0.6, line_col=DR_INK)


def _dr_aerial(draw, at, root, lean, lamp_on, rise=6.0):
    """A bent aerial off the hull's shoulder, a lamp on its tip that blinks."""
    pts = at([root, (root[0] + lean * 0.25, root[1] - rise * 0.55), (root[0] + lean, root[1] - rise * 0.8),
              (root[0] + lean * 1.25, root[1] - rise)])
    stroke(draw, pts, 1.5, DR_INK)
    stroke(draw, pts, 0.7, DR_DARK_LT)
    tx, ty = pts[-1]
    if lamp_on:
        glow(draw, tx, ty, 3.6, DR_EYE, 0.8)
    cel(draw, Ell(tx, ty, 1.5, 1.5), DR_EYE if lamp_on else shade(DR_EYE, 2.4), sh=None, lw=0.5, line_color=DR_INK)
    if lamp_on:
        Ell(tx - 0.45, ty - 0.45, 0.55, 0.55).draw(draw, fill=(255, 240, 220))


def _dr_jet(draw, x, y, ang, length, w=2.6):
    """A thruster's little flame from its nozzle at (x, y) along `ang` (degrees, 90 straight down)."""
    outer, mid, core = DR_JET
    layer = draw.sub()
    for kk, col in ((1.0, outer), (0.62, mid), (0.32, core)):
        ln, ww = length * (0.4 + 0.6 * kk), w * kk
        Poly(xform([(0.0, -ww), (ln * 0.45, -ww * 0.85), (ln, 0.0), (ln * 0.45, ww * 0.85), (0.0, ww)], x, y, ang)).draw(layer, fill=col + (235,))
    draw.merge(layer)


def _dr_pod(draw, at, u, v, frame, jet=1.0, far=False, side=False):
    """A stubby thruster pod off the hull's side at (u, v): a dark can, a band of the hazard's yellow round
    its middle, a lamp, its jet under it."""
    x, y = at([(u, v + 4.6)])[0]
    _dr_jet(draw, x, y, 90.0, (3.6 + (1.0 if frame % 2 else 0.0)) * jet, 2.0)
    rx, ry = (3.6, 4.6) if not side else (3.2, 4.4)
    body = Poly(at(oval(u, v, rx, ry)))
    band = Poly(at([(u - 6.0, v - 1.2), (u + 6.0, v - 1.2), (u + 6.0, v + 0.8), (u - 6.0, v + 0.8)]))
    mass(draw, body, shade(DR_DARK, 0.4) if far else DR_DARK_LT, patches=[(band, shade(DR_HAZ, 0.8) if far else DR_HAZ)],
         sh=(1.2, 1.2), hi=(0.7, 0.7), lw=1.0, line_col=DR_INK, tone=DR_DARK)


def _dr_claw(draw, at, root, sway, gape, reach=1.0, up=0.0):
    """The claw under the hull: a jointed arm from `root` and two hooked prongs, swinging by `sway` and
    `up` (raised toward the hull's front), opening by `gape`."""
    ru, rv = root
    ju, jv = ru + sway * 0.6 + up * 0.5, rv + 3.2 * reach - up * 0.4
    pu, pv = ru + sway * 1.4 + up * 1.6, rv + 6.0 * reach - up * 1.6
    arm = Limb(at([(ru, rv - 1.0), (ju, jv), (pu, pv)]), [1.5, 1.3, 1.2])
    cel(draw, arm, DR_DARK, sh=None, lw=0.6, line_color=DR_INK)
    ang = math.degrees(math.atan2(pv - jv, pu - ju))
    for s in (-1, 1):
        pts = xform(spline([(0.0, s * 0.6), (2.6, s * (2.8 + gape)), (5.2, s * (1.6 + gape * 0.6)), (5.8, s * (0.2 + gape * 0.2))], closed=False, n=3),
                    0.0, 0.0, ang)
        cel(draw, Limb(at([(pu + a, pv + b) for (a, b) in pts]), [1.25, 1.2, 1.05, 0.8, 0.5, 0.35, 0.3, 0.3, 0.3, 0.3][:len(pts)], cap=False),
            DR_CLAW, sh=None, lw=0.6, line_color=DR_INK)
    x, y = at([(pu, pv)])[0]
    cel(draw, Ell(x, y, 1.6, 1.5), DR_DARK, sh=None, lw=0.6, line_color=DR_INK)
    return at([(pu + math.cos(math.radians(ang)) * 5.6, pv + math.sin(math.radians(ang)) * 5.6)])[0]


def _dr_eye_front(draw, at, look, charge, brow, k=1.0):
    """The eye head-on: a dark bezel ringed in steel, the red lens in it (its hot middle `look`ing aside),
    a glint, and the visor drawn down over its top in a V (`brow` lower is angrier). `charge` lights it
    white-hot in a halo, drawing back to fire."""
    ex, ey = at([(0.0, -0.4)])[0]
    if charge:
        glow(draw, ex, ey, 11.0 * k, DR_EYE_RING, 0.55 + 0.35 * charge)
    mass(draw, Poly(oval(ex, ey, 8.2 * k, 8.0 * k)), DR_DARK_LT, sh=(1.0, 1.0), hi=(0.7, 0.7), lw=1.0, line_col=DR_INK, tone=DR_DARK)
    Poly(oval(ex, ey, 6.6 * k, 6.4 * k)).draw(draw, fill=DR_INK)
    lens = mix(DR_EYE, DR_EYE_HOT, 0.35 * charge)
    Poly(oval(ex, ey, 5.4 * k, 5.2 * k)).draw(draw, fill=lens)
    Poly(oval(ex + 1.0 * k, ey + 1.0 * k, 5.0 * k, 4.8 * k)).draw(draw, fill=shade(lens, 0.9))
    Poly(oval(ex - 0.2 * k, ey - 0.2 * k, 4.6 * k, 4.4 * k)).draw(draw, fill=lens)
    hx, hy = ex + look * 1.6 * k, ey + 0.3 * k
    Poly(oval(hx, hy, (2.6 + charge * 1.0) * k, (2.6 + charge * 1.0) * k)).draw(draw, fill=mix(DR_EYE_HOT, (255, 255, 255), charge * 0.7))
    Poly(oval(hx, hy, (1.2 + charge * 0.8) * k, (1.2 + charge * 0.8) * k)).draw(draw, fill=(255, 252, 236))
    Ell(ex - 2.6 * k, ey - 2.4 * k, 1.3 * k, 1.0 * k).draw(draw, fill=(255, 250, 240))
    # the visor: a steel plate over the bezel's top, drawn down to a V in the middle
    vis = [(-9.6, -8.6), (-4.0, -9.4), (0.0, -8.4), (4.0, -9.4), (9.6, -8.6), (9.0, -6.2 + brow * 0.3), (0.0, -3.6 + brow), (-9.0, -6.2 + brow * 0.3)]
    mass(draw, Poly(at([(u * k, v * k) for (u, v) in vis])), DR_VISOR, sh=(0.0, 1.4), hi=(0.0, 0.9), lw=1.0, line_col=DR_INK, tone=DR_DARK_LT,
         hi_tone=DR_WHITE)


def _drone_body(draw, g, cx, base, d, back, frame):
    step = g.step
    ch = g.k(0.0, 0.0, 0.0, ready=1.0, strike=0.0)                              # the lens charging
    bob = g.k(0.0, -0.4, -0.9, ready=0.8, strike=-1.6, walk=-1.8 * step + (-0.8 if g.passing else 0.0))
    hy = base - 28.4 + bob                                                        # the hull's middle
    rx, ry = 12.6, 11.2
    look = g.k(0.0, -1.0, 1.0, ready=0.0, strike=0.0)
    lamp = (frame % 2 == 0) if not g.idle else g.t == 2
    brow = g.k(0.0, 0.0, 0.6, ready=1.6, strike=0.8)
    sway = g.k(0.0, 0.6, -0.4, ready=-1.4, strike=2.2, walk=-step * 1.6)
    gape = g.k(0.6, 0.6, 1.0, ready=0.2, strike=1.8, walk=0.6 + step * 0.3)
    if d:
        lean = g.k(0.0, 0.0, 2.0, ready=12.0, strike=-16.0, walk=7.0 + step * 3.0)
        x = cx - d * 0.6
        at = frame_at(x, hy, d * lean, d, DR_K)
        # its tail: the thruster's nozzle and flame, behind everything
        tail = at([(-14.6, 0.6)])[0]
        jl = g.k(3.8, 3.8, 4.4, ready=3.0, strike=7.0, walk=5.6 + (1.4 if frame % 2 else 0.0))
        _dr_jet(draw, tail[0], tail[1], (180.0 if d > 0 else 0.0) + d * lean, jl, 3.0)
        _dr_aerial(draw, at, (-7.6, -7.6), -3.6, lamp)
        _dr_claw(draw, at, (-1.0, ry - 1.2), -1.2 + sway, gape, up=g.k(0.0, ready=-1.0, strike=4.0))
        hull = [Poly(at(oval(0.0, 0.0, rx + 0.8, ry - 0.6))),
                Poly(at([(-11.0, -4.4), (-15.2, -4.0), (-15.2, 5.0), (-11.0, 5.6)]))]
        white = Poly(at([(3.4, -14.0), (16.0, -14.0), (16.0, 14.0), (2.0, 14.0)]))
        plate = Poly(at(xform(RRect(-3.4, -2.6, 3.4, 2.6, 0.9).pts, -6.4, -6.6, -24.0)))
        belly = Poly(at([(-16.0, 6.6), (16.0, 6.6), (16.0, 14.0), (-16.0, 14.0)]))
        mass(draw, hull, DR_HULL, tone=DR_HULL_SH, line_col=DR_INK, gloss=None,
             patches=[(white, DR_WHITE, DR_HULL)] + _dr_hazard(at, -17.0, 17.0, 3.4, 6.6) + [(belly, DR_DARK), (plate, DR_RUST)])
        _dr_rivets(draw, at, [xform([(a, b)], -6.4, -6.6, -24.0)[0] for (a, b) in ((-2.4, -1.4), (2.4, 1.4))])
        stroke(draw, at([(-1.0, -9.2), (0.2, -6.6), (-1.2, -5.4)]), 0.6, shade(DR_HULL, 2.4))          # the dent
        # the near pod on its side
        _dr_pod(draw, at, -1.6, 3.6, frame, jet=g.k(1.0, ready=0.7, strike=1.6), side=True)
        # the lens bulging off its nose: a short barrel of bezel, the red lens on its end, the visor's peak
        bez = Poly(at(oval(10.8, -0.6, 3.6, 6.6)))
        mass(draw, bez, DR_DARK_LT, sh=(0.8, 1.0), hi=(0.6, 0.6), lw=1.0, line_col=DR_INK, tone=DR_DARK)
        ex, ey = at([(13.0, -0.6)])[0]
        if ch:
            glow(draw, ex, ey, 10.0, DR_EYE_RING, 0.9)
        lens = mix(DR_EYE, DR_EYE_HOT, 0.35 * ch)
        cel(draw, Poly(at(oval(13.0, -0.6, 2.6, 5.4))), lens, sh=(0.5, 0.5), lw=0.7, line_color=DR_INK)
        Poly(at(oval(13.6 + look * 0.3, -0.8 + look * 1.2, 1.3 + ch * 0.4, 2.6 + ch * 0.6))).draw(draw, fill=mix(DR_EYE_HOT, (255, 255, 255), ch * 0.7))
        Ell(*at([(12.6, -3.2)])[0], 0.7, 0.9).draw(draw, fill=(255, 250, 240))
        visor = [(4.0, -11.6), (12.4, -9.8), (16.6, -6.6 + brow * 0.6), (14.8, -5.4 + brow * 0.6), (9.0, -6.4), (4.6, -6.8)]
        mass(draw, Poly(at(visor)), DR_VISOR, sh=(0.0, 1.4), hi=(0.0, 0.9), lw=1.0, line_col=DR_INK, tone=DR_DARK_LT, hi_tone=DR_WHITE)
        _dr_rotor(draw, at, -ry + 1.0, frame)
        if g.strike:
            (fx, fy), = at([(19.6, -0.4)])
            burst(draw, fx, fy, 4.8, DR_ZAP, points=6, rot=d * -lean, rim=DR_INK, fat=1.4)
            puff(draw, *at([(-17.0, -2.0)])[0], 2.6, (214, 214, 226), drift=-d * 1.0)
        return
    m = -1.0 if back else 1.0           # its left side: the camera's right head-on, the camera's left from behind
    rock = g.k(0.0, walk=step * 5.0, ready=0.0, strike=0.0)
    kk = g.k(1.0, ready=1.04, strike=1.0)
    x = cx + g.k(0.0, walk=step * 0.6)
    at = frame_at(x, hy, rock, m, DR_K * kk)
    _dr_aerial(draw, at, (8.6, -8.0), 3.6, lamp)
    jet = g.k(1.0, ready=0.7, strike=1.7)
    for s in (-1, 1):
        _dr_pod(draw, at, s * 13.2, 3.4, frame + (1 if s > 0 else 0), jet=jet, far=back)
    up = g.k(0.0, ready=-1.2, strike=3.0)
    _dr_claw(draw, at, (0.0, ry - 1.2), sway * (0.6 if not g.acting else 0.0), gape, reach=g.k(1.0, ready=0.7, strike=1.25), up=0.0)
    hull = Poly(at(oval(0.0, 0.0, rx, ry)))
    white = Poly(at([(-14.0, -13.0), (-4.6, -13.0), (-6.2, 13.0), (-14.0, 13.0)]))
    belly = Poly(at([(-14.0, 6.8), (14.0, 6.8), (14.0, 13.0), (-14.0, 13.0)]))
    haz = _dr_hazard(at, -14.0, 14.0, 3.6, 6.8)
    if back:
        # going away: no eye, no face. A plate of rust bolted on askew over its back, a dent, and the
        # thruster's nozzle under its belly with its blue jet (a grille or a round mouth on the back was a
        # second eye, a slot a visor)
        plate = Poly(at(xform(RRect(-5.6, -4.0, 5.6, 4.0, 1.0).pts, -2.4, -3.6, -12.0)))
        noz = at([(-3.6, 9.4), (3.6, 9.4), (2.6, 13.4), (-2.6, 13.4)])
        nx, ny = at([(0.0, 13.0)])[0]
        _dr_jet(draw, nx, ny, 90.0, g.k(4.6, ready=3.4, strike=7.6, walk=5.6 + (1.2 if frame % 2 else 0.0)), 2.6)
        cel(draw, Poly(noz), DR_DARK, sh=None, lw=0.7, line_color=DR_INK)
        mass(draw, hull, DR_HULL, tone=DR_HULL_SH, line_col=DR_INK,
             patches=[(white, DR_WHITE, DR_HULL)] + haz + [(belly, DR_DARK), (plate, DR_RUST)])
        _dr_rivets(draw, at, [xform([(a, b)], -2.4, -3.6, -12.0)[0] for (a, b) in ((-4.5, -2.9), (4.5, -2.9), (-4.5, 2.9), (4.5, 2.9))])
        stroke(draw, at(xform([(-1.6, -0.6), (0.6, 1.2)], -2.4, -3.6, -12.0)), 0.7, shade(DR_RUST, 2.0))
        stroke(draw, at([(7.0, -6.6), (8.6, -4.6), (7.6, -2.8)]), 0.6, shade(DR_HULL, 2.4))      # a dent
        _dr_rotor(draw, at, -ry + 0.6, frame)
        if g.strike:
            (fx, fy), = at([(-15.0, -15.0)])
            burst(draw, fx, fy, 4.4, DR_ZAP, points=6, rot=-60.0, rim=DR_INK, fat=1.4)
        return
    plate = Poly(at(xform(RRect(-3.6, -2.6, 3.6, 2.6, 1.0).pts, 7.8, -6.4, 16.0)))
    mass(draw, hull, DR_HULL, tone=DR_HULL_SH, line_col=DR_INK,
         patches=[(white, DR_WHITE, DR_HULL)] + haz + [(belly, DR_DARK), (plate, DR_RUST)])
    _dr_rivets(draw, at, [xform([(a, b)], 7.8, -6.4, 16.0)[0] for (a, b) in ((-2.5, -1.5), (2.5, -1.5), (2.5, 1.5))])
    stroke(draw, at([(-10.2, 1.6), (-9.0, 3.2), (-10.0, 4.6)]), 0.6, shade(DR_HULL, 2.4))      # the dent
    _dr_eye_front(draw, at, look, ch, brow)
    _dr_rotor(draw, at, -ry + 0.6, frame)
    if g.strike:
        (fx, fy), = at([(0.0, 0.6)])
        burst(draw, fx, fy, 8.6, DR_ZAP, points=8, rot=-90.0, rim=DR_INK, fat=1.5)


def draw_mob_drone(draw, ox, oy, direction, frame):
    d, back, base, cx, _ = _setup(ox, oy, direction, frame, bob=STILL)
    g = Gait(frame)
    _drone_body(draw, g, cx, base, d, back, g.frame)


MOB_MIDDLE_DRAW_FUNCTIONS = {
    'mob_shambler': draw_mob_shambler,
    'mob_rat': draw_mob_rat,
    'mob_drone': draw_mob_drone,
}


def main():
    for name, draw_func in MOB_MIDDLE_DRAW_FUNCTIONS.items():
        generate_character(name, draw_func=draw_func)


if __name__ == "__main__":
    main()
