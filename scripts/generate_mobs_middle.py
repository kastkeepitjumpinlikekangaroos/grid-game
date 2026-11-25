#!/usr/bin/env python3
"""The MMO's mobs of the middle row: the Necropolis's, the Citadel's and the Colony's (design/mmo.md, *Mobs*).

A mob is a character nobody plays (common/model/roster/Mobs.scala): it has a sheet as every
character has, four facings by four frames, drawn with the same kit and held to the same rules
(scripts/SPRITES.md), and is read at a glance as a creature of its zone and not as a player.

Three of them here, none on the humanoid rig and none with the roster's face:

- the Shambler, a risen corpse twice a player's width: a hump higher than its head, the head
  hanging off its chest with its jaw open, arms to its knees, the top of a tombstone in its back;
- the Giant Rat, low and long: round pink ears, a pink tail in the air, buck teeth, red eyes;
- the Scrap Drone, a hull the size of a head hanging in the air under a rotor: one red eye,
  a hazard stripe, a patch of rust, a claw dangling under it.

    python3 scripts/generate_mobs_middle.py      # -> sprites/mob_*.png for these three (run from the repo's root)
    python3 scripts/generate_mobs.py            # every mob
"""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from sprite_base import (
    DOWN, UP, LEFT, RIGHT, FIRE, TOOTH, Ell, Limb, Poly, RRect, arc_pts, bez as _bez, blob, bolt, cel, cloud,
    creature_setup as _setup, crystal, eye_pair as _eyes, flame, flame_pts, generate_character, ink,
    leaf, lit, mix, ms_eye, ms_mouth, draw_paw as _paw, quad_legs as _quad_legs, rot_pts as _rot, shade,
    sparkle, star, stroke, xform,
)


class _ShadeOf(object):
    """A region for `blob` and `cel`: the shadow band of a mass (what a copy of `shapes` moved up
    and left by `sh` leaves uncovered) where it crosses `mark`."""

    def __init__(self, shapes, sh, mark):
        self.shapes, self.sh, self.mark = shapes, sh, mark

    def draw(self, d, fill=None, outline=None, width=1):
        band, clip = d.sub(), d.sub()
        for s in self.shapes:
            s.draw(band, fill=fill)
        for s in self.shapes:
            s.shift(-self.sh[0], -self.sh[1]).draw(band, fill=(0, 0, 0, 0))
        self.mark.draw(clip, fill=fill)
        d.merge(band, clip=clip)


def _coat(shapes, marks, sh=(1.2, 1.0)):
    """Regions for a mass of `shapes` shaded by `sh`: each (shape, colour) marking on it, and that
    colour's own shadow tone where the mass's shadow band crosses it (a region is laid flat over
    the shading, so a marking on the shadow side would otherwise come out unshaded)."""
    out = []
    for mark, col in marks:
        out += [(mark, col), (_ShadeOf(shapes, sh, mark), shade(col))]
    return out


def _cubic(p0, p1, p2, p3, n=9):
    """Points along a curve from p0 to p3 pulled toward p1 and then p2: a tail with two bends in it."""
    out = []
    for i in range(n + 1):
        t = i / float(n)
        a, b, c, e = (1 - t) ** 3, 3 * (1 - t) ** 2 * t, 3 * (1 - t) * t * t, t ** 3
        out.append((a * p0[0] + b * p1[0] + c * p2[0] + e * p3[0], a * p0[1] + b * p1[1] + c * p2[1] + e * p3[1]))
    return out


# ===================================================================
# SHAMBLER (116) -- the Necropolis's mob: a great risen corpse, hunched under a hump higher
# than its head, the head hanging off its chest slack-jawed, arms to its knees, burial rags,
# a broken chain on one wrist and the top of a tombstone stuck in its back
# ===================================================================

# Slow and heavy, and the one humanoid of the mobs, so it is built to be nobody's character: no
# rig, a head half the size of a player's set low on shoulders twice as wide, no eyes but a blank
# light in each socket. Its ground is the graveyard's grey-green grass by night, on which a
# grey-green corpse (the Ghoul's colour) is gone, and a pale teal one, tried first, was the
# grass's own hue a few steps lighter: the skin is a pale dead mauve, lighter than the grass and
# the lilac cobbles both and no colour that grows there, and the rags a dark brown, so the head,
# the arms and the feet are pale shapes on a dark one. The stone is the graveyard's own (the
# tiles' GRAVE, a little bluer to stand off the skin).
SH_SKIN = (206, 190, 228)
SH_SKIN_FAR = shade(SH_SKIN, 1.2)
SH_RAG = (92, 66, 60)
SH_RAG_LT = (134, 102, 86)
SH_SOCKET = (44, 32, 56)
SH_GLOW = (226, 255, 132)
SH_MAW = (74, 26, 52)
SH_STONE = (158, 168, 190)
SH_IRON = (92, 94, 118)
SH_NAIL = (72, 60, 88)
SH_BONE = (236, 232, 212)


def _sh_stone(draw, x, y, ang, k=1.0, w=5.0, cross=True):
    """The top of a headstone, standing out of its back along `ang` from where it went in at
    (x, y): a slab with a round top and a cross cut in it."""
    length, hw = 15.0 * k, w * k
    local = [(0.0, -hw), (length - hw, -hw)]
    local += [(length - hw + hw * math.cos(math.radians(a)), hw * math.sin(math.radians(a))) for a in range(-70, 71, 20)]
    local += [(length - hw, hw), (0.0, hw)]
    cel(draw, Poly(xform(local, x, y, ang)), SH_STONE, sh=(1.0, 0.8), hi=(0.6, 0.6))
    if cross:
        cut = shade(SH_STONE, 2.4)
        stroke(draw, xform([(length * 0.36, 0.0), (length * 0.84, 0.0)], x, y, ang), 1.1 * k, cut)
        stroke(draw, xform([(length * 0.66, -hw * 0.55), (length * 0.66, hw * 0.55)], x, y, ang), 1.1 * k, cut)


def _sh_hand(draw, x, y, col, d=0, k=1.0):
    """A hand as big as its face: a mitt and three thick fingers hanging off it, dark-nailed."""
    shapes = [Ell(x, y, 4.0 * k, 3.5 * k)]
    tips = []
    for i in (-1, 0, 1):
        fx = x + (i * 2.5 + d * 1.0) * k
        tip = (fx + (i * 0.5 + d * 1.6) * k, y + 5.4 * k)
        shapes.append(Limb([(fx, y + 1.0 * k), tip], [1.5 * k, 1.25 * k]))
        tips.append(tip)
    blob(draw, shapes, col, sh=(0.8, 0.8))
    for (px, py) in tips:
        Ell(px, py + 0.6 * k, 0.95 * k, 0.8 * k).draw(draw, fill=SH_NAIL)


def _sh_chain(draw, x, y, swing, n=3):
    """The broken chain hanging from its cuff at (x, y): a few links, each big enough to be one."""
    for i in range(n):
        lx, ly = x + swing * (i + 1) * 0.5, y + 1.6 + i * 2.9
        cel(draw, Ell(lx, ly, 1.5, 1.9), SH_IRON, sh=None, lw=0.6)
        Ell(lx, ly, 0.5, 0.8).draw(draw, fill=ink(SH_IRON))


def _sh_head_front(draw, hx, hy, tilt):
    """The head seen head-on, lolling to one side: a long skull, a big socket and a small one
    under heavy lids, a blank light in each (one of them nearly out), a hole for a nose, the jaw
    hanging open on a few teeth."""
    def turned(shape):
        return Poly(_rot(shape.pts, hx, hy, tilt))

    blob(draw, [turned(Ell(hx, hy - 1.8, 8.2, 6.8)), turned(RRect(hx - 6.6, hy - 2.0, hx + 6.6, hy + 8.6, 3.2))], SH_SKIN, sh=(1.3, 1.1))
    # a socket is the lower part of a round hole: the lid is a straight edge across it, lower at
    # the outer corner, which is what keeps these from being a pair of round cartoon eyes
    for (u, v, r, g, glow, s) in ((-3.5, -2.2, 3.1, 1.25, SH_GLOW, -1.0), (3.7, -1.8, 2.5, 0.8, mix(SH_GLOW, SH_SOCKET, 0.35), 1.0)):
        hole = [(hx + u - s * r * 0.98, hy + v - r * 0.75), (hx + u + s * r * 0.98, hy + v - r * 0.05)] + \
            arc_pts(hx + u, hy + v, r, r, 0.0 if s > 0 else 180.0, 180.0 if s > 0 else 0.0, 8)[1:-1]
        turned(Poly(hole)).draw(draw, fill=SH_SOCKET)
        (ex, ey), = _rot([(hx + u, hy + v + r * 0.35)], hx, hy, tilt)
        Ell(ex, ey, g, g).draw(draw, fill=glow)
    turned(Poly([(hx - 0.9, hy + 2.1), (hx + 0.9, hy + 2.1), (hx, hy + 0.5)])).draw(draw, fill=SH_SOCKET)
    turned(RRect(hx - 4.4, hy + 3.2, hx + 4.4, hy + 7.8, 1.8)).draw(draw, fill=SH_MAW)
    for (u, v, h) in ((-2.6, 3.2, 1.9), (1.4, 3.2, 1.6), (-0.6, 7.8, -1.7), (2.8, 7.8, -1.5)):
        turned(Poly([(hx + u - 0.9, hy + v), (hx + u + 0.9, hy + v), (hx + u + 0.6, hy + v + h), (hx + u - 0.6, hy + v + h)])).draw(draw, fill=TOOTH)


def _sh_head_side(draw, hx, hy, d, gape):
    """The head in profile: thrust forward off the chest, a brow over a sunk socket, a blunt
    upper jaw and the lower one, shorter, hanging `gape` further open under it (level with the
    upper it was a grin)."""
    Poly([(hx - d * 2.0, hy + 2.0), (hx + d * 7.4, hy + 2.4), (hx + d * 5.6, hy + 8.0 + gape), (hx - d * 2.0, hy + 7.0)]).draw(draw, fill=SH_MAW)
    for u in (1.8, 4.2):
        Poly([(hx + d * (u - 0.8), hy + 7.6 + gape), (hx + d * (u + 0.8), hy + 7.6 + gape), (hx + d * (u + 0.5), hy + 5.4 + gape),
              (hx + d * (u - 0.5), hy + 5.4 + gape)]).draw(draw, fill=TOOTH)
    jaw = Poly([(hx - d * 4.6, hy + 1.5), (hx - d * 0.6, hy + 6.6 + gape * 0.6), (hx + d * 5.4, hy + 7.0 + gape), (hx + d * 6.2, hy + 9.0 + gape),
                (hx + d * 4.2, hy + 10.8 + gape), (hx - d * 2.4, hy + 10.0 + gape * 0.6), (hx - d * 5.8, hy + 5.6)])
    cel(draw, jaw, shade(SH_SKIN, 0.6), sh=(0.8, 0.8))
    skull = [Ell(hx - d * 0.6, hy - 2.0, 7.6, 6.6),
             Poly([(hx + d * 1.0, hy - 6.6), (hx + d * 7.6, hy - 4.4), (hx + d * 8.2, hy + 1.4), (hx + d * 6.8, hy + 2.9), (hx - d * 2.0, hy + 3.6)])]
    brow = Poly([(hx + d * 0.4, hy - 5.6), (hx + d * 8.4, hy - 4.6), (hx + d * 8.6, hy - 3.2), (hx + d * 1.0, hy - 3.6)])
    blob(draw, skull, SH_SKIN, sh=(1.2, 1.0), regions=[(brow, shade(SH_SKIN, 1.7))])
    for u in (4.0, 6.4):
        Poly([(hx + d * (u - 0.8), hy + 2.5), (hx + d * (u + 0.8), hy + 2.5), (hx + d * (u + 0.5), hy + 4.4), (hx + d * (u - 0.5), hy + 4.4)]).draw(draw, fill=TOOTH)
    Poly([(hx + d * 1.2, hy - 3.6), (hx + d * 6.6, hy - 3.2)] + arc_pts(hx + d * 3.9, hy - 3.0, 2.7, 2.9, 0.0, 180.0, 8)[1:-1]).draw(draw, fill=SH_SOCKET)
    Ell(hx + d * 4.2, hy - 1.7, 1.15, 1.15).draw(draw, fill=SH_GLOW)
    Ell(hx + d * 7.3, hy + 0.3, 0.7, 0.6).draw(draw, fill=SH_SOCKET)


def _sh_manacle(draw, a, b, w):
    """The iron cuff on its right wrist: a band across the arm from `a` to `b` along it, a little
    wider than the arm is there."""
    cel(draw, Limb([a, b], [w, w], cap=False), SH_IRON, sh=(0.5, 0.5), hi=(0.5, 0.5))


def _shambler_side(draw, cx, base, d, ph):
    # lumbering in profile: bent double under its hump, the head hanging forward of the chest and
    # lower than the hump, both arms held out ahead of it, short thick legs shuffling
    bx = cx - d * 2.0
    sw = ph * 2.8
    chained = d > 0          # the manacle is on its right wrist: the near one walking right

    def leg(near):
        s = sw if near else -sw
        lift = 1.0 if s > 0 else 0.0
        hip = bx - d * (2.0 if near else -1.5)
        fx = hip + d * s
        cel(draw, Limb([(hip, base - 13.0), (hip + d * (0.8 + s * 0.4), base - 8.0), (fx, base - 3.6 - lift)], [4.2, 3.8, 3.4]),
            shade(SH_SKIN, 0.9 if near else 1.9), sh=(0.8, 0.0))
        cel(draw, Ell(fx + d * 1.8, base - 2.0 - lift, 4.8, 2.3), SH_SKIN if near else SH_SKIN_FAR, sh=(0.0, 0.7))

    def arm(near):
        col = SH_SKIN if near else SH_SKIN_FAR
        if near:
            # the near arm hangs, bent back at the elbow, its knuckles at its knees; the rags of
            # the chest are dark between it and the head
            s = -sw * 0.7
            wx, wy = bx + d * (3.2 + s), base - 15.0
            pts, w = _bez((bx - d * 3.4, base - 32.0), (bx - d * 7.6, base - 21.0), (wx, wy), 5), [5.2, 5.1, 4.9, 4.5, 4.1, 3.8]
            hand = (wx + d * 0.8, wy + 3.0)
        else:
            # the far one is held out ahead of it, under the chin
            s = sw * 0.5
            wx, wy = bx + d * (13.4 + s), base - 13.6
            pts, w = _bez((bx + d * 5.0, base - 31.0), (bx + d * 7.0, base - 15.0), (wx, wy), 5), [5.0, 4.8, 4.5, 4.2, 3.9, 3.7]
            hand = (wx + d * 2.6, wy + 1.4)
        cel(draw, Limb(pts, w, cap0=True), col, sh=(1.2, 0.8))
        if near == chained:
            (ax, ay), (ex, ey) = pts[4], pts[5]
            if near:
                _sh_chain(draw, wx - d * 3.6, wy - 0.6, -d * (0.5 + abs(ph) * 0.8))
            else:
                _sh_chain(draw, wx - d * 1.0, wy + 2.6, -d * (0.5 + abs(ph) * 0.8), n=2)
            _sh_manacle(draw, (ax + (ex - ax) * 0.3, ay + (ey - ay) * 0.3), (ex, ey), w[5] + 0.3)
        _sh_hand(draw, hand[0], hand[1], col, d)

    arm(False)
    leg(False)
    _sh_stone(draw, bx - d * 6.0, base - 36.0, -90.0 - d * 22.0, w=3.6)
    leg(True)
    hem = Poly([(bx - d * 10.5, base - 17.0), (bx - d * 11.0, base - 9.0), (bx - d * 8.0, base - 11.0), (bx - d * 5.5, base - 7.5),
                (bx - d * 2.5, base - 10.5), (bx + d * 0.5, base - 7.0), (bx + d * 3.5, base - 10.5), (bx + d * 6.5, base - 8.0), (bx + d * 8.0, base - 17.0)])
    trunk = [Ell(bx - d * 3.0, base - 31.0, 11.5, 10.5), Ell(bx + d * 2.5, base - 26.0, 9.5, 9.0), Ell(bx - d * 1.5, base - 17.0, 9.5, 7.5), hem]
    sash = Poly([(bx + d * 1.0, base - 43.0), (bx + d * 6.5, base - 41.0), (bx - d * 6.0, base - 9.0), (bx - d * 11.5, base - 11.0)])
    blob(draw, trunk, SH_RAG, sh=(1.6, 1.4), regions=_coat(trunk, [(sash, SH_RAG_LT)], (1.6, 1.4)))
    _sh_head_side(draw, bx + d * 13.0, base - 28.6 + (0.8 if ph else 0.0), d, 1.0 + (0.9 if ph else 0.0))
    arm(True)


def draw_mob_shambler(draw, ox, oy, direction, frame):
    d, back, base, cx, ph = _setup(ox, oy, direction, frame)
    if d:
        _shambler_side(draw, cx, base, d, ph)
        return
    # head-on and from behind: shoulders twice a player's width that roll from side to side as it
    # steps, the head hung in front of the chest (from behind, only its crown over the hump)
    tx = cx + ph * 1.5
    if back:
        cel(draw, Ell(tx + 4.0, base - 41.4, 7.4, 6.4), shade(SH_SKIN, 0.6), sh=(1.0, 0.8))
    else:
        _sh_stone(draw, tx + 7.5, base - 37.0, -76.0)
    for s in (-1, 1):
        lift = 1.3 if ph * s > 0 else 0.0
        lx = cx + s * 5.8
        cel(draw, Limb([(lx - s * 0.4, base - 13.0), (lx + s * 0.6, base - 3.6 - lift)], [4.2, 3.6]), shade(SH_SKIN, 0.9), sh=(0.8, 0.0))
        cel(draw, Ell(lx + s * 1.0, base - 2.0 - lift, 4.6, 2.3), SH_SKIN if not back else shade(SH_SKIN, 0.6), sh=(0.0, 0.7))
    hem = Poly([(tx - 10.5, base - 15.0), (tx - 11.5, base - 8.0), (tx - 8.5, base - 10.5), (tx - 6.0, base - 7.0), (tx - 3.0, base - 10.0),
                (tx, base - 6.5), (tx + 3.0, base - 10.5), (tx + 6.0, base - 7.5), (tx + 8.5, base - 10.5), (tx + 11.0, base - 8.5), (tx + 10.5, base - 15.0)])
    trunk = [Ell(tx, base - 33.0, 15.0, 10.5), Ell(tx, base - 22.0, 13.0, 10.0), Ell(tx, base - 14.5, 10.5, 5.5), hem]
    m = -1.0 if back else 1.0       # its right shoulder is the camera's left head-on, the camera's right from behind
    sash = Poly([(tx - m * 16.0, base - 40.0), (tx - m * 11.0, base - 45.0), (tx + m * 12.5, base - 15.0), (tx + m * 8.0, base - 11.0)])
    blob(draw, trunk, SH_RAG, sh=(1.6, 1.4), regions=_coat(trunk, [(sash, SH_RAG_LT)], (1.6, 1.4)))
    if back:
        # the rags split down the spine, and the stone in the middle of the hump
        Poly([(tx + 1.0, base - 29.0), (tx + 3.0, base - 21.0), (tx + 1.6, base - 13.0), (tx - 0.6, base - 21.0)]).draw(draw, fill=shade(SH_SKIN, 1.6))
        for v in (26.0, 22.6, 19.2, 15.8):
            Ell(tx + 1.2, base - v, 1.25, 1.1).draw(draw, fill=SH_SKIN)
        Ell(tx - 5.6, base - 33.4, 6.2, 2.2).draw(draw, fill=shade(SH_RAG, 2.0))
        _sh_stone(draw, tx - 6.0, base - 33.0, -102.0, k=1.1)
    else:
        # a tear over the ribs
        Ell(tx - 6.4, base - 17.0, 3.4, 3.9).draw(draw, fill=SH_MAW)
        for v in (19.0, 17.0, 15.0):
            stroke(draw, [(tx - 8.8, base - v + 0.5), (tx - 6.4, base - v - 0.3), (tx - 4.2, base - v + 0.5)], 1.0, SH_BONE)
        _sh_head_front(draw, tx + 1.6, base - 29.0 + (0.6 if ph else 0.0), 13.0 + ph * 5.0)
    for s in (-1, 1):
        swing = ph * s * 1.0
        reach = (s == -1) if back else (s == 1)      # its left arm is the one held out
        sx, sy = tx + s * 13.0, base - 35.0
        if reach and not back:
            # toward the camera: the forearm foreshortened, the hand the biggest thing on it
            wx, wy = cx + s * 14.0, base - 21.0 + swing
            cel(draw, Limb(_bez((sx, sy), (cx + s * 20.5, base - 26.0), (wx, wy), 5), [5.0, 4.9, 4.8, 4.8, 4.9, 5.1], cap0=True), SH_SKIN, sh=(1.2, 0.8))
            _sh_hand(draw, wx - s * 0.5, wy + 3.0, SH_SKIN, k=1.25)
        elif reach:
            # away from the camera: the upper arm and the elbow, the rest beyond them
            cel(draw, Limb(_bez((sx, sy), (cx + s * 19.5, base - 30.0), (cx + s * 17.4, base - 21.0 + swing), 4), [5.0, 4.9, 4.8, 4.7, 4.6], cap0=True),
                shade(SH_SKIN, 0.6), sh=(1.2, 0.8))
        else:
            wx, wy = cx + s * 16.0, base - 13.0 + swing
            cel(draw, Limb(_bez((sx, sy), (cx + s * 19.5, base - 24.0), (wx, wy), 5), [5.0, 4.9, 4.7, 4.4, 4.1, 3.8], cap0=True), SH_SKIN, sh=(1.2, 0.8))
            _sh_hand(draw, wx, wy + 3.2, SH_SKIN)
            _sh_chain(draw, wx + s * 2.4, wy - 0.4, ph * 1.0)       # over the hand: beside it, the hand hid it
            _sh_manacle(draw, (wx + s * 0.5, wy - 3.2), (wx, wy), 4.6)


# ===================================================================
# GIANT RAT (112) -- the Citadel's mob: a fat grey rat as high as a player's waist, round
# pink ears, a long pink tail whipping behind it, buck teeth, red eyes, pink paws
# ===================================================================

# Fast and weak, the first thing a new player fights. A quadruped as the Wolf is one: scurrying
# in profile, and up and down the screen the animal coming at the camera (the head biggest and
# low, the rump beyond it and darker) and leaving it (the rump and the tail nearest, the ears
# over the back). A warm mid grey with a dark back and a pale belly holds on the Citadel's
# grass, its wheat and its ploughed earth; the pink of the ears, the tail and the paws is what
# says rat.
RAT = (146, 134, 140)
RAT_DK = (102, 92, 108)
RAT_BELLY = (234, 224, 216)
RAT_PINK = (248, 164, 176)
RAT_NOSE = (232, 96, 122)
RAT_EYE = (232, 40, 52)
RAT_LID = (52, 30, 46)


def _rat_tail(draw, pts, w0=2.0, w1=0.8):
    n = len(pts)
    cel(draw, Limb(pts, [w0 + (w1 - w0) * i / (n - 1.0) for i in range(n)]), RAT_PINK, sh=(0.5, 0.5), lw=0.7)


def _rat_ear(draw, x, y, k=1.0, far=False, back=False):
    """A round ear, pink all through: darker in its cup, or greyed on its back."""
    pink = RAT_PINK if not far else shade(RAT_PINK, 1.0)
    if back:
        cel(draw, Ell(x, y, 5.3 * k, 5.7 * k), mix(RAT_PINK, RAT, 0.45), sh=(0.8, 0.8))
        return
    cel(draw, Ell(x, y, 5.3 * k, 5.7 * k), pink, sh=None)
    Ell(x + 0.3, y + 0.5, 3.4 * k, 3.8 * k).draw(draw, fill=shade(pink, 1.1))


def _rat_eye(draw, x, y, r=1.6):
    Ell(x, y, r + 0.7, r + 0.7).draw(draw, fill=RAT_LID)
    Ell(x, y, r, r).draw(draw, fill=RAT_EYE)
    Ell(x - r * 0.35, y - r * 0.4, r * 0.4, r * 0.4).draw(draw, fill=(255, 236, 236))


def _rat_foot(draw, x, y, d=0, r=2.5, far=False):
    cel(draw, Ell(x + d * 1.0, y, r, r * 0.58), RAT_PINK if not far else shade(RAT_PINK, 1.0), sh=(0.0, 0.5), lw=0.7)


def _rat_hackles(pts):
    """Tufts of fur standing off its back, each (root, tip, root): a rat with its hackles up is
    not a pet mouse."""
    return [Poly(list(t)) for t in pts]


def draw_mob_rat(draw, ox, oy, direction, frame):
    d, back, base, cx, ph = _setup(ox, oy, direction, frame)
    wag = [0.0, 1.0, 0.0, -1.0][frame]
    if d:
        # scurrying in profile: a fat rump and a low back with its hackles up, the head held low
        # and reaching, the tail up behind in a whip, the diagonal pairs of legs moving together
        bx = cx - d * 2.5
        _rat_tail(draw, _cubic((bx - d * 11.0, base - 10.0), (bx - d * 19.5, base - 6.0 + wag * 1.5), (bx - d * 20.5, base - 18.0 + wag),
                               (bx - d * 14.0, base - 24.0 - wag * 2.0)))
        for near in (False, True):
            off, up = (0.0, 0.0) if near else (1.6, 0.7)
            for (lx, phase, hind) in ((6.8, 1.0, False), (-6.6, -1.0, True)):
                sw = ph * phase * (1.0 if near else -1.0) * 2.8
                lift = 1.0 if sw > 0 else 0.0
                x0 = bx + d * (lx + off)
                x1 = x0 + d * sw
                fy = base - up - lift
                if hind:
                    pts, w = [(x0, base - 7.8), (x0 - d * (1.2 - sw * 0.3), base - 4.4 - up), (x1, fy - 1.6)], [2.6, 2.0, 1.6]
                else:
                    pts, w = [(x0, base - 8.0), (x1, fy - 1.6)], [2.1, 1.7]
                cel(draw, Limb(pts, w), RAT if near else shade(RAT, 0.9), sh=(0.6, 0.0))
                _rat_foot(draw, x1, fy - 1.1, d, r=3.0 if hind else 2.5, far=not near)
        body = [Ell(bx - d * 3.6, base - 11.8, 10.2, 8.6), Ell(bx + d * 5.0, base - 10.6, 7.8, 6.8)]
        body += _rat_hackles((((bx - d * 9.4, base - 16.6), (bx - d * 11.2, base - 21.6), (bx - d * 6.2, base - 19.6)),
                              ((bx - d * 5.4, base - 19.4), (bx - d * 5.8, base - 23.6), (bx - d * 1.6, base - 20.2)),
                              ((bx - d * 0.6, base - 19.6), (bx + d * 0.2, base - 22.8), (bx + d * 3.4, base - 18.2))))
        saddle = Poly([(bx - d * 16.0, base - 32.0), (bx + d * 14.0, base - 32.0), (bx + d * 14.0, base - 14.4), (bx + d * 4.0, base - 14.6),
                       (bx - d * 6.0, base - 15.4), (bx - d * 16.0, base - 11.6)])
        under = Poly([(bx + d * 13.0, base - 8.4), (bx + d * 4.0, base - 6.6), (bx - d * 6.0, base - 6.0), (bx - d * 10.6, base - 7.0),
                      (bx - d * 10.6, base), (bx + d * 13.0, base)])
        blob(draw, body, RAT, sh=(1.2, 1.2), regions=_coat(body, [(saddle, RAT_DK), (under, RAT_BELLY)], (1.2, 1.2)))
        hx, hy = bx + d * 11.6, base - 11.6 + (0.6 if ph else 0.0)
        _rat_ear(draw, hx + d * 0.8, hy - 6.4, 0.9, far=True)
        skull = [Ell(hx, hy, 6.8, 6.2), Poly([(hx + d * 2.0, hy - 5.0), (hx + d * 10.6, hy + 0.9), (hx + d * 10.2, hy + 3.4), (hx + d * 2.0, hy + 5.8)])]
        cap = Poly([(hx - d * 8.0, hy - 10.0), (hx + d * 12.0, hy - 10.0), (hx + d * 12.0, hy + 0.2), (hx + d * 4.0, hy - 2.4), (hx - d * 8.0, hy - 3.2)])
        jaw = Poly([(hx - d * 3.0, hy + 3.4), (hx + d * 4.0, hy + 2.4), (hx + d * 12.0, hy + 2.2), (hx + d * 12.0, hy + 9.0), (hx - d * 3.0, hy + 9.0)])
        # the buck teeth hang under the tip of the snout
        cel(draw, Poly([(hx + d * 7.6, hy + 2.8), (hx + d * 9.8, hy + 2.8), (hx + d * 9.3, hy + 6.2), (hx + d * 7.9, hy + 6.2)]), TOOTH, sh=None, lw=0.6)
        blob(draw, skull, RAT, sh=(1.0, 1.0), regions=_coat(skull, [(cap, RAT_DK), (jaw, RAT_BELLY)], (1.0, 1.0)))
        for (u, v) in ((-1.0, 6.4), (0.4, 8.0)):
            stroke(draw, [(hx + d * 7.4, hy + 2.2), (hx + d * u, hy + v)], 0.45, RAT_LID)
        cel(draw, Ell(hx + d * 10.6, hy + 1.7, 1.8, 1.6), RAT_NOSE, sh=None, lw=0.6)
        _rat_eye(draw, hx + d * 3.4, hy - 1.0)
        stroke(draw, [(hx + d * 0.8, hy - 3.6), (hx + d * 5.4, hy - 2.2)], 0.9, RAT_LID)
        _rat_ear(draw, hx - d * 2.8, hy - 6.8)
        return
    if back:
        # running away: the round rump and the tail nearest, the hackles down its back, the head
        # and the ears beyond the top of it
        for s in (-1, 1):
            _rat_ear(draw, cx + s * 7.6, base - 23.4, 0.92, back=True)
        cel(draw, Ell(cx, base - 20.6, 7.4, 5.8), RAT_DK, sh=(1.0, 0.8))
        for s in (-1, 1):
            lift = 1.2 if ph * s < 0 else 0.0
            _rat_foot(draw, cx + s * 10.6, base - 1.3 - lift, r=3.2)
        body = [Ell(cx, base - 12.0, 12.0, 9.6), Ell(cx - 7.4, base - 7.2, 5.4, 5.8), Ell(cx + 7.4, base - 7.2, 5.4, 5.8)]
        body += _rat_hackles((((cx - 4.6, base - 20.0), (cx - 3.6, base - 24.6), (cx - 0.8, base - 21.0)),
                              ((cx - 0.6, base - 21.2), (cx + 1.4, base - 25.4), (cx + 3.8, base - 20.4))))
        saddle = Poly([(cx - 7.0, base - 27.0), (cx + 7.0, base - 27.0), (cx + 5.4, base - 14.0), (cx + 2.4, base - 8.0), (cx - 2.4, base - 8.0),
                       (cx - 5.4, base - 14.0)])
        blob(draw, body, RAT, sh=(1.2, 1.2), regions=_coat(body, [(saddle, RAT_DK)], (1.2, 1.2)))
        _rat_tail(draw, _cubic((cx, base - 9.0), (cx + wag * 2.0, base - 0.6), (cx + 12.0, base + 1.0), (cx + 17.5 + wag, base - 8.0 - wag * 2.0)), w0=2.2)
        return
    # coming at the camera: the head low and biggest, ears wide either side of it, the snout
    # pointing down at the lens with the teeth under it; the back rises beyond it, darker, its
    # hackles up, the haunches either side, and the tail whips in the air over it all
    _rat_tail(draw, _cubic((cx + 5.0, base - 21.0), (cx + 15.0, base - 16.0), (cx + 19.0, base - 25.0 + wag), (cx + 12.0 + wag * 1.5, base - 31.0 - wag)))
    rump = [Ell(cx, base - 17.0, 11.2, 9.6)]
    rump += _rat_hackles((((cx - 5.4, base - 24.4), (cx - 4.6, base - 29.0), (cx - 1.6, base - 26.0)),
                          ((cx - 1.4, base - 26.0), (cx + 0.6, base - 30.2), (cx + 2.8, base - 25.6))))
    blob(draw, rump, RAT_DK, sh=(1.2, 1.0))
    for s in (-1, 1):
        _rat_foot(draw, cx + s * 11.4, base - 3.9, r=2.7, far=True)
        cel(draw, Ell(cx + s * 9.0, base - 8.6, 4.6, 5.6), shade(RAT, 0.7), sh=(0.6, 0.6))
    cel(draw, Ell(cx, base - 7.4, 8.2, 6.0), RAT, sh=(1.0, 1.0), regions=[(Ell(cx, base - 5.6, 5.4, 4.8), RAT_BELLY)])
    for s in (-1, 1):
        fwd = ph * s
        fy = base - (1.3 if fwd < 0 else 0.0) + (0.4 if fwd > 0 else 0.0)
        _rat_foot(draw, cx + s * 5.8, fy - 1.5, r=2.8)
    hx, hy = cx, base - 12.4 + (0.6 if ph else 0.0)
    for s in (-1, 1):
        _rat_ear(draw, hx + s * 8.4, hy - 6.4)
    skull = [Ell(hx, hy, 9.4, 7.4), Poly([(hx - 6.4, hy + 2.0), (hx + 6.4, hy + 2.0), (hx + 2.8, hy + 8.4), (hx - 2.8, hy + 8.4)])]
    stripe = Poly([(hx - 4.4, hy - 9.0), (hx + 4.4, hy - 9.0), (hx + 2.4, hy - 2.4), (hx + 1.0, hy + 3.4), (hx - 1.0, hy + 3.4), (hx - 2.4, hy - 2.4)])
    muzzle = Poly([(hx - 12.0, hy + 3.4), (hx - 4.4, hy + 2.8), (hx, hy + 4.0), (hx + 4.4, hy + 2.8), (hx + 12.0, hy + 3.4), (hx + 12.0, hy + 12.0), (hx - 12.0, hy + 12.0)])
    cel(draw, Poly([(hx - 1.8, hy + 7.2), (hx + 1.8, hy + 7.2), (hx + 1.6, hy + 10.8), (hx - 1.6, hy + 10.8)]), TOOTH, sh=None, lw=0.6)
    blob(draw, skull, RAT, sh=(1.2, 1.0), regions=_coat(skull, [(stripe, RAT_DK), (muzzle, RAT_BELLY)], (1.2, 1.0)))
    stroke(draw, [(hx, hy + 7.4), (hx, hy + 10.6)], 0.4, ink(TOOTH))
    for s in (-1, 1):
        for (u, v) in ((11.6, 3.6), (11.0, 7.4)):
            stroke(draw, [(hx + s * 3.0, hy + 5.6), (hx + s * u, hy + v)], 0.45, RAT_LID)
    cel(draw, Ell(hx, hy + 6.2, 2.1, 1.7), RAT_NOSE, sh=None, lw=0.6)
    for s in (-1, 1):
        _rat_eye(draw, hx + s * 4.6, hy - 0.4)
        stroke(draw, [(hx + s * 7.2, hy - 3.8), (hx + s * 2.4, hy - 2.0)], 0.9, RAT_LID)


# ===================================================================
# SCRAP DRONE (117) -- the Colony's mob: a round hull of salvage hanging in the air under a
# rotor, one red eye in a dark bezel, a hazard stripe, a plate of rust, a claw dangling
# ===================================================================

# Fast and weak, and not a robot with arms and legs as the roster's machines are: a hull about
# the size of a player's head, its underside a dozen units over the ground, which rides up and
# down through the four frames instead of striding while the rotor turns and the claw sways.
# Pale steel on the Colony's brown earth, a white panel and a plate of rust bolted on where
# its own were lost, the eye its one hot colour; from behind there is no eye but the plate of
# rust and the thruster's grille, three bars of blue fire, and in profile the eye is a lens
# bulging off the nose and the thruster's flame trails off the tail.
DR_HULL = (204, 212, 228)
DR_WHITE = (244, 246, 250)
DR_DARK = (66, 72, 96)
DR_BLADE = (232, 236, 244)
DR_CLAW = (150, 158, 182)
DR_RUST = (198, 112, 70)
DR_HAZ = (252, 204, 48)
DR_EYE = (255, 88, 40)
DR_EYE_HOT = (255, 226, 124)
DR_JET = ((84, 184, 255), (170, 232, 255), (255, 255, 255))


def _dr_rotor(draw, x, top, frame):
    """The rotor on its mast over the hull's top: two blades seen edge on, long when they lie
    across the view and short a quarter turn later."""
    by = top - 4.6
    cel(draw, RRect(x - 1.1, by, x + 1.1, top + 1.0, 0.4), DR_DARK, sh=None, lw=0.6)
    span = 12.0 if frame % 2 == 0 else 5.2
    for s in (-1, 1):
        cel(draw, Ell(x + s * (span * 0.5 + 0.6), by, span * 0.5, 1.5), DR_BLADE, sh=(0.0, 0.5), lw=0.6)
    cel(draw, Ell(x, by, 1.8, 1.5), DR_DARK, sh=None, lw=0.6)


def _dr_claw(draw, x, y, sway):
    """The claw under the hull: a jointed arm and two hooked fingers, swaying as it flies."""
    jx, jy = x + sway * 0.7, y + 2.8
    px, py = x + sway * 1.6, y + 4.8
    cel(draw, Limb([(x, y - 1.2), (jx, jy), (px, py)], [1.3, 1.1, 1.0]), DR_DARK, sh=None, lw=0.6)
    for s in (-1, 1):
        cel(draw, Limb(_bez((px + s * 0.4, py), (px + s * 3.8, py + 1.0), (px + s * 1.2, py + 3.8), 4), [1.1, 1.1, 1.0, 0.8, 0.45], cap=False),
            DR_CLAW, sh=None, lw=0.6)
    cel(draw, Ell(px, py, 1.4, 1.3), DR_DARK, sh=None, lw=0.6)


def _dr_aerial(draw, x, y, lean, frame, rise=4.6):
    """A bent aerial off the hull's shoulder, a lamp on its tip that is lit while the drone is
    level and out as it rides up or down: clear of the rotor, or the blades hide the lamp."""
    tip = (x + lean, y - rise)
    stroke(draw, [(x, y), (x + lean * 0.3, y - rise * 0.55), tip], 0.9, DR_DARK)
    cel(draw, Ell(tip[0], tip[1], 1.3, 1.3), DR_EYE if frame % 2 == 0 else shade(DR_EYE, 2.5), sh=None, lw=0.5)


def _dr_jet(draw, x, y, dirn, length, w=4.8):
    """A thruster's flame from its nozzle at (x, y), blown along `dirn` (-1 left, 1 right): the
    kit's flame laid on its side."""
    outer, mid, core = DR_JET

    def pts(ww, hh):
        return [(x + dirn * (y - py), y + (px - x)) for (px, py) in flame_pts(x, y, ww, hh)]

    cel(draw, Poly(pts(w, length)), outer, sh=None, lw=0.6)
    Poly(pts(w * 0.6, length * 0.62)).draw(draw, fill=mid)
    Poly(pts(w * 0.3, length * 0.32)).draw(draw, fill=core)


def _dr_hazard(x0, x1, y0, y1, step=4.8, slant=1.6):
    """Regions for a hazard stripe: a yellow band and the dark bars slanting across it."""
    out = [(Poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)]), DR_HAZ)]
    x = x0
    while x < x1 + slant:
        out.append((Poly([(x, y0), (x + step * 0.5, y0), (x + step * 0.5 - slant, y1), (x - slant, y1)]), DR_DARK))
        x += step
    return out


def _dr_rivets(draw, pts, col=DR_RUST):
    for (x, y) in pts:
        Ell(x, y, 0.6, 0.6).draw(draw, fill=shade(col, 2.6))


def draw_mob_drone(draw, ox, oy, direction, frame):
    d, back, base, cx, ph = _setup(ox, oy, direction, frame, bob=[0.0, -1.4, 0.0, 1.4])
    rx, ry = 11.4, 8.8
    hy = base - 21.4        # the hull's middle: its underside is a dozen units over the ground
    seam = shade(DR_HULL, 2.4)
    if d:
        # in profile: the eye a lens on its nose, the thruster and its flame at its tail, the
        # claw trailing behind as it goes
        x = cx - d * 0.5
        _dr_jet(draw, x - d * 13.6, hy + 0.2, -d, 4.4 + (1.4 if frame % 2 else 0.0))
        cel(draw, Poly([(x - d * 9.0, hy - 3.2), (x - d * 14.0, hy - 4.2), (x - d * 14.0, hy + 4.4), (x - d * 9.0, hy + 3.4)]), DR_DARK, sh=(0.0, 0.8))
        _dr_aerial(draw, x - d * 7.4, hy - 6.0, -d * 3.4, frame)
        _dr_claw(draw, x - d * 1.0, hy + ry - 0.6, -d * (1.0 + abs(ph) * 1.0))
        hull = Ell(x, hy, rx - 0.4, ry - 0.2)
        belly = Poly([(x - 13.0, hy + 6.4), (x + 13.0, hy + 6.4), (x + 13.0, hy + 11.0), (x - 13.0, hy + 11.0)])
        nose = Poly([(x + d * 2.6, hy - 11.0), (x + d * 13.0, hy - 11.0), (x + d * 13.0, hy + 11.0), (x + d * 1.4, hy + 11.0)])
        plate = Poly(_rot(RRect(x - d * 3.6 - 3.6, hy - 6.4, x - d * 3.6 + 3.6, hy - 0.8, 1.0).pts, x - d * 3.6, hy - 3.6, d * 8.0))
        cel(draw, hull, DR_HULL, sh=(1.5, 1.5),
            regions=_coat([hull], [(nose, DR_WHITE)], (1.5, 1.5)) + [(belly, DR_DARK)] + _dr_hazard(x - 13.0, x + 13.0, hy + 3.2, hy + 6.4) + [(plate, DR_RUST)])
        stroke(draw, [(x + d * 2.6, hy - ry + 0.9), (x + d * 1.7, hy + 3.0)], 0.5, seam)
        _dr_rivets(draw, [(x - d * 3.6 + u, hy - 3.6 + v) for (u, v) in ((-2.6, -1.8), (2.6, -1.8), (-2.6, 1.8), (2.6, 1.8))])
        cel(draw, Ell(x + d * 8.2, hy - 0.6, 3.8, 6.0), DR_DARK, sh=None)
        cel(draw, Ell(x + d * 10.0, hy - 0.6, 2.8, 4.6), DR_EYE, sh=(0.5, 0.5), lw=0.6)
        Ell(x + d * 10.7, hy - 0.9, 1.4, 2.6).draw(draw, fill=DR_EYE_HOT)
        _dr_rotor(draw, x, hy - ry + 0.4, frame)
        return
    m = -1.0 if back else 1.0       # its left side: the camera's right head-on, the camera's left from behind
    _dr_aerial(draw, cx + m * 8.8, hy - 5.0, m * 3.6, frame)
    _dr_claw(draw, cx, hy + ry - 0.6, ph * 1.2)
    hull = Ell(cx, hy, rx, ry)
    belly = Poly([(cx - 13.0, hy + 6.4), (cx + 13.0, hy + 6.4), (cx + 13.0, hy + 11.0), (cx - 13.0, hy + 11.0)])
    hazard = _dr_hazard(cx - 13.0, cx + 13.0, hy + 3.2, hy + 6.4)
    # a panel off some whiter machine down its right side, and a plate of rust on its left
    white = Poly([(cx - m * 13.0, hy - 11.0), (cx - m * 4.2, hy - 11.0), (cx - m * 5.6, hy + 11.0), (cx - m * 13.0, hy + 11.0)])
    if back:
        # the back plate: a sheet of rust riveted on askew, and beside it the thruster's grille,
        # three bars of its blue fire (round, the thruster's mouth was a second eye, a blue one)
        px, py = cx - 3.4, hy - 2.4
        plate = Poly(_rot(RRect(px - 5.0, py - 3.8, px + 5.0, py + 3.8, 1.2).pts, px, py, -5.0))
        cel(draw, hull, DR_HULL, sh=(1.5, 1.5), regions=_coat([hull], [(white, DR_WHITE)], (1.5, 1.5)) + [(belly, DR_DARK)] + hazard + [(plate, DR_RUST)])
        _dr_rivets(draw, _rot([(px + u, py + v) for (u, v) in ((-3.8, -2.6), (3.8, -2.6), (-3.8, 2.6), (3.8, 2.6))], px, py, -5.0))
        stroke(draw, _rot([(px - 2.2, py + 1.2), (px + 0.2, py - 1.4), (px + 2.0, py + 0.2)], px, py, -5.0), 0.6, shade(DR_RUST, 2.2))
        cel(draw, RRect(cx + 2.8, hy - 6.0, cx + 8.8, hy + 1.4, 1.0), DR_DARK, sh=None)
        for i, v in enumerate((-4.2, -2.3, -0.4)):
            hot = (i + frame) % 2 == 0
            stroke(draw, [(cx + 4.3, hy + v), (cx + 7.3, hy + v)], 1.1, DR_JET[2] if hot else DR_JET[0])
    else:
        px, py = cx + 6.9, hy - 4.9
        plate = Poly(_rot(RRect(px - 3.3, py - 2.4, px + 3.3, py + 2.4, 1.0).pts, px, py, 14.0))
        cel(draw, hull, DR_HULL, sh=(1.5, 1.5), regions=_coat([hull], [(white, DR_WHITE)], (1.5, 1.5)) + [(belly, DR_DARK)] + hazard + [(plate, DR_RUST)])
        _dr_rivets(draw, _rot([(px + u, py + v) for (u, v) in ((-2.2, -1.3), (2.2, -1.3), (2.2, 1.3))], px, py, 14.0))
        # the eye: a red lens in a dark bezel, a hot middle, a glint
        ey = hy - 1.2
        cel(draw, Ell(cx, ey, 6.1, 6.1), DR_DARK, sh=None)
        cel(draw, Ell(cx, ey, 4.5, 4.5), DR_EYE, sh=(0.7, 0.7), lw=0.6)
        Ell(cx, ey, 2.4, 2.4).draw(draw, fill=DR_EYE_HOT)
        Ell(cx - 1.8, ey - 1.9, 1.05, 0.85).draw(draw, fill=(255, 250, 240))
    stroke(draw, [(cx - m * 4.3, hy - ry + 0.8), (cx - m * 5.1, hy + 3.0)], 0.5, seam)
    _dr_rotor(draw, cx, hy - ry + 0.2, frame)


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
