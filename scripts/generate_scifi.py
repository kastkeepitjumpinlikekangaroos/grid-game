#!/usr/bin/env python3
"""Sci-Fi/Tech character sprite generators (IDs 57-71).

Fifteen characters from the future, in MapleStory's style: cute before they
are cold. The machines (android, mech, nanoswarm, sentinel) have faces made of
light; the people are told apart by their tech -- a cannon arm, headphones and
a holo-screen, a clock-face halo, orbiting spheres, a tesla coil, a railgun,
a bomb with a lit fuse, a leather flying cap -- and the two things that are
not quite people (voidwalker, photon, glitcher) by what they are made of.
"""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from sprite_base import (
    DOWN, UP, LEFT, RIGHT, GOLD, LEATHER, STEEL, WOOD, SKIN, SKIN_TAN, HAIR_STYLES,
    Ell, Limb, Poly, RRect, arc_pts, blade, blob, bolt, cel, cloud, crystal, flame, gem,
    generate_character, hand_at, head_face, head_skull, ink, lit, mix, ms_eye, ms_mouth, rig,
    rig_arms, rig_belt, rig_cape, rig_hair, rig_hand, rig_head, rig_hood, rig_legs, rig_robe,
    rig_torso, shade, sparkle, star, stroke, xform, arm_pts, face_anchor,
)
# what the pass of 2026-12 poses with (the Cyborg, the Hacker, the Mech Pilot, the Android, the Chronomancer)
from sprite_base import (
    arm_to, bez, burst, clipped, comet, flame_pts, flare, glow, gout, pauldron, pose, rig_arm_to, rig_hand_at, shine,
    torso_shape, zigzag,
)
# and what the last of them pose with (the Railgunner, the Bombardier, the Sentinel, the Pilot, the Glitcher)
from sprite_base import beside_head, puff


def _sides(r):
    return (-1, 1) if not r.d else (r.d,)


def _hold_side(r):
    return (1 if not r.back else -1) if not r.d else r.d


def _dir(direction):
    return {DOWN: 0, UP: 0, LEFT: -1, RIGHT: 1}[direction], direction == UP


def visor_eyes(draw, x, y, w, color, d=0, happy=False):
    """Two glowing eyes on a visor: bars, or ^ ^ when happy."""
    for s in ((-1, 1) if not d else (d, -d)):
        k = 1.0 if not d or s == d else 0.6
        ex = x + s * w * (1 if not d else 0.8)
        if happy:
            stroke(draw, [(ex - 1.6 * k, y + 0.6), (ex, y - 0.8), (ex + 1.6 * k, y + 0.6)], 0.9, color)
        else:
            cel(draw, RRect(ex - 1.5 * k, y - 1.3, ex + 1.5 * k, y + 1.3, 0.8), color, sh=None, line=False)
            Ell(ex - 0.4 * k, y - 0.4, 0.5, 0.5).draw(draw, fill=(255, 255, 255))


# ===================================================================
# CYBORG (57) -- a man rebuilt: half a metal face, a red eye, a cannon for an arm
#
# Flesh on his right and steel on his left, and nothing about him the same
# on both sides: a bare arm in a leather wrist strap against the cannon that
# is his other arm, under a steel shoulder unit rimmed in his orange; a leg
# in a brown boot against a steel one; his own eye against a red lens in half
# a face of plate. An armoured vest with his power core in its chest, and on
# his back the unit that feeds the cannon, a pipe off it that vents.
#
# He is never still (sprite_base, "Poses"). Standing, the man breathes and
# the machine runs: the cannon's coils light in turn, the lens swells and
# the core with it, the pipe puffs. He fires the cannon (the game flies a
# steel round on a cold blue tracer): levelled, the flesh hand under it, a
# blue-white flash at its mouth and the round leaving ("strike"), then kicked
# up by the shot with smoke where the flash was ("ready").
# ===================================================================

CYB_SUIT = (58, 60, 72)
CYB_METAL = (176, 184, 200)
CYB_RED = (255, 60, 56)
CYB_ORANGE = (252, 150, 60)
CYB_VEST = (98, 106, 132)       # the armour over the suit: between the dark suit and the pale steel
CYB_BOOT = (130, 90, 64)        # leather, on the side that is still a man
CYB_SHOT = (130, 212, 255)      # his round's tracer, cold blue (drawSteelRound)
CYB_SHOT_RIM = (40, 100, 190)
CYB_SHOT_COLS = ((70, 150, 240), (140, 214, 255), (244, 252, 255))
CYB_SMOKE = (226, 228, 234)


def _cyb_eye(draw, ex, ey, k=1.0, t=0, hot=False):
    """The cyber-eye: a red lens in a dark socket, its light swelling as he stands and flaring as
    he fires. `k` narrows it on the far side of the face."""
    glow(draw, ex, ey, 5.6 if hot else 3.7 + 0.5 * t, CYB_RED, 0.9)
    Ell(ex, ey, 2.6 * k, 2.6).draw(draw, fill=(40, 30, 40))
    rr = 1.9 if hot else 1.5 + 0.12 * t
    Ell(ex, ey, rr * k, rr).draw(draw, fill=CYB_RED)
    Ell(ex - 0.5 * k, ey - 0.5, 0.5, 0.5).draw(draw, fill=(255, 230, 230))


def _cyb_cannon(draw, sh, at, ang, t, near=True, kx=1.0, hot=False, end_on=False, mouth=False):
    """The cannon that is his left arm, from the shoulder `sh` to its elbow at `at` and on along
    `ang`: a housing with a lit cell in it, three coils that light in turn (`t`), a barrel and a
    flared mouth. `kx` foreshortens it; `end_on` shows its mouth, a ring with the charge in it.
    Its shaded half stays underneath whichever way it points. Says where its mouth is."""
    a = math.radians(ang)
    flip = 1.0 if math.cos(a) - math.sin(a) >= 0 else -1.0
    metal = CYB_METAL if near else shade(CYB_METAL, 0.7)
    orange = CYB_ORANGE if near else shade(CYB_ORANGE, 0.6)

    def P(pts):
        return xform([(u * kx, v) for (u, v) in pts], at[0], at[1], ang, 1.0, flip)

    cel(draw, Limb([sh, at], [2.5, 2.7]), shade(metal, 1.8), sh=None, lw=0.8)
    body = [(-2.4, -3.0), (4.4, -3.5), (5.0, -2.5), (8.0, -2.5), (8.5, -3.2), (11.0, -3.2), (11.5, -4.0), (13.2, -4.0),
            (13.2, 4.0), (11.5, 4.0), (11.0, 3.2), (8.5, 3.2), (8.0, 2.5), (5.0, 2.5), (4.4, 3.5), (-2.4, 3.0)]
    cel(draw, Poly(P(body)), metal, sh=None,
        regions=[(Poly(P([(-2.4, 0.6), (13.2, 0.6), (13.2, 4.0), (-2.4, 4.0)])), shade(metal, 0.9)),
                 (Poly(P([(5.0, -2.5), (8.0, -2.5), (8.0, 2.5), (5.0, 2.5)])), shade(metal, 2.4)),
                 (Poly(P([(11.5, -4.0), (13.2, -4.0), (13.2, 4.0), (11.5, 4.0)])), shade(metal, 1.5)),
                 (Poly(P([(-1.0, -2.1), (3.4, -2.2), (3.4, -0.9), (-1.0, -0.9)])), orange)])
    for i, u in enumerate((5.6, 6.5, 7.4)):
        on = hot or i == t % 3
        stroke(draw, P([(u, -2.1), (u, 2.1)]), 0.8, lit(orange, 1.3) if on else shade(orange, 1.4))
    mx, my = P([(13.2, 0.0)])[0]
    if end_on:
        cel(draw, Ell(mx, my, 4.3, 4.3), shade(metal, 0.7), sh=(0.6, 0.6), lw=0.9)
        Ell(mx, my, 3.0, 3.0).draw(draw, fill=(44, 40, 52))
        Ell(mx, my, 2.0, 2.0).draw(draw, fill=CYB_SHOT if hot else orange)
        Ell(mx - 0.5, my - 0.5, 0.7, 0.7).draw(draw, fill=(255, 250, 236))
    elif mouth:
        # hanging at his side, its mouth is seen a little from above: a dark oval with the charge in it
        cel(draw, Ell(mx, my - 0.2, 3.9, 1.9), shade(metal, 0.7), sh=None, lw=0.8)
        Ell(mx, my - 0.2, 2.7, 1.1).draw(draw, fill=(44, 40, 52))
        Ell(mx, my - 0.1, 1.7 + 0.2 * (t % 3), 0.7).draw(draw, fill=orange)
    else:
        stroke(draw, P([(13.0, -2.5), (13.0, 2.5)]), 0.9, lit(orange, 1.3) if hot else orange)
    return mx, my


def _cyb_shin(r, draw, side):
    """The steel leg's shin plate, a light in its knee."""
    hx0, hy0 = r.hip(side)
    fx, fy = r.foot(side)
    near = r.near(side)
    a = (hx0 + (fx - hx0) * 0.36, hy0 + (fy - hy0) * 0.36)
    b = (hx0 + (fx - hx0) * 0.94, hy0 + (fy - hy0) * 0.94 - 1.0)
    cel(draw, Limb([a, b], [3.0, 2.5]), CYB_METAL if near else shade(CYB_METAL, 0.6), sh=(0.7, 0.0),
        hi=(0.6, 0.0) if near else None, lw=0.8)
    Ell(a[0], a[1], 1.4, 1.2).draw(draw, fill=CYB_ORANGE if near else shade(CYB_ORANGE, 0.6))


def _cyb_vest(r, draw, cs, t, hot):
    """The armoured vest, and the power core in its chest: a light that swells, a lit seam from
    it to the machine's shoulder. From behind, the unit that feeds the cannon."""
    cx, d, sy, wy = r.cx, r.d, r.sh_y, r.waist_y
    ln = r.lean * 0.8
    if d:
        shape = Poly([(cx - d * 3.2 + ln, sy - 1.6), (cx + d * 3.0 + ln, sy - 1.2), (cx + d * 4.7 + ln, sy + 0.8),
                      (cx + d * 4.7, wy + 0.8), (cx - d * 4.4, wy + 0.8), (cx - d * 4.7 + ln, sy + 0.4)])
    else:
        w = r.sh_w - 0.3
        shape = Poly([(cx - w + 1.4, sy - 2.0), (cx + w - 1.4, sy - 2.0), (cx + w, sy - 0.4), (cx + w - 0.5, wy + 0.9),
                      (cx - w + 0.5, wy + 0.9), (cx - w, sy - 0.4)])
    cel(draw, shape, CYB_VEST, sh=(1.2, 0.8), hi=(0.7, 0.7))
    if r.back:
        cel(draw, RRect(cx - 4.9, sy - 0.4, cx + 4.9, wy + 0.2, 1.4), CYB_METAL, sh=(0.8, 0.8), hi=(0.5, 0.5))
        for k in range(3):
            y = sy + 1.2 + k * 1.5
            stroke(draw, [(cx + cs * 0.6, y), (cx + cs * 3.4, y)], 0.7, shade(CYB_METAL, 2.2))
        x0, x1 = sorted((cx - cs * 3.8, cx - cs * 1.0))
        cel(draw, RRect(x0, sy + 0.7, x1, sy + 4.9, 0.6), (44, 40, 52), sh=None, lw=0.6)
        for k in range(3):
            on = hot or k == t % 3
            Ell(cx - cs * 2.4, sy + 1.6 + k * 1.2, 0.75, 0.5).draw(draw, fill=lit(CYB_ORANGE, 1.3) if on else shade(CYB_ORANGE, 1.6))
        return
    px = cx + d * 2.3 + (ln if d else 0.0)
    if not d:
        stroke(draw, [(px + cs * 2.2, sy + 2.6), (px + cs * 4.4, sy + 2.6), (px + cs * 5.8, sy + 0.6)], 0.8, CYB_ORANGE)
    glow(draw, px, sy + 2.6, 4.6 if hot else 3.3 + 0.5 * t, CYB_ORANGE, 0.75)
    cel(draw, Ell(px, sy + 2.6, 2.3, 2.3), CYB_METAL, sh=(0.4, 0.4), lw=0.7)
    Ell(px, sy + 2.6, 1.45, 1.45).draw(draw, fill=lit(CYB_ORANGE, 1.3) if hot or t == 2 else CYB_ORANGE)
    Ell(px - 0.4, sy + 2.2, 0.45, 0.45).draw(draw, fill=(255, 246, 224))


def _cyb_smoke(draw, x, y, k=1.0):
    blob(draw, [Ell(x - 1.4 * k, y + 0.6 * k, 1.9 * k, 1.6 * k), Ell(x + 0.4 * k, y - 0.5 * k, 2.3 * k, 2.0 * k),
                Ell(x + 2.0 * k, y + 0.7 * k, 1.6 * k, 1.4 * k)], CYB_SMOKE, sh=(0.6, 0.6), line_color=(150, 152, 160), lw=0.7)


def _cyb_head(r, draw, cs, t, hot):
    """His head: his own face, and the half of it that is plate, with its red lens. The metal is
    on his left: the screen's right head-on, its left from behind, the near cheek walking left
    and the far strip of the face walking right."""
    d = r.d
    hx, hy, rx, ry = r.hx, r.head_cy, r.head_rx, r.head_ry
    mouth = "open" if hot else "set"
    head_skull(r, draw, SKIN)
    if not r.back:
        head_face(r, draw, SKIN, iris=(90, 110, 140), mood="sharp", mouth=mouth if not d else None, brows=True,
                  brow_color=(70, 60, 70), blush=d >= 0, tilt=0.5 if hot else 0.0)
        if not d:
            plate = Poly([(hx, hy - ry - 0.4), (hx + cs * (rx + 0.6), hy - 4.0), (hx + cs * (rx + 0.4), hy + 5.0),
                          (hx + cs * 7.0, hy + 10.0), (hx + cs * 0.8, hy + 9.0), (hx - cs * 0.6, hy + 3.0)])
            cel(draw, plate, CYB_METAL, sh=(0.8, 0.8), hi=(0.5, 0.5))
            for (u, v) in ((1.6, 7.4), (8.6, 6.6)):
                Ell(hx + cs * u, hy + v, 0.55, 0.55).draw(draw, fill=shade(CYB_METAL, 2.0))
            _cyb_eye(draw, hx + cs * 4.7, hy + 2.3, 1.0, t, hot)
        elif d < 0:
            # walking left: the metal cheek is the near one; his own eye and mouth are on the
            # strip of face beyond it
            plate = Poly([(hx + d * 0.2, hy - ry - 0.2), (hx + d * 5.8, hy - ry * 0.72), (hx + d * 5.2, hy + 2.0),
                          (hx + d * 6.0, hy + 8.9), (hx + d * 0.6, hy + 7.6), (hx - d * 1.8, hy + 1.0)])
            cel(draw, plate, CYB_METAL, sh=(0.8, 0.8), hi=(0.5, 0.5))
            _cyb_eye(draw, hx + d * 1.6, hy + 2.3, 1.0, t, hot)
            ms_mouth(draw, hx + d * 8.8, hy + 7.3, mouth, SKIN, 0.7)
            # a port where that ear was
            cel(draw, Ell(hx - d * 3.0, hy + 2.6, 2.1, 2.6), shade(CYB_METAL, 0.8), sh=None)
            Ell(hx - d * 3.0, hy + 2.6, 0.8, 0.8).draw(draw, fill=CYB_ORANGE)
        else:
            # walking right: his own face is nearest; the metal is the far strip, with its eye
            plate = Poly([(hx + d * 5.4, hy - ry * 0.75), (hx + d * (rx + 0.5), hy - 3.0), (hx + d * (rx + 0.3), hy + 4.6),
                          (hx + d * 8.2, hy + 9.7), (hx + d * 5.8, hy + 8.9), (hx + d * 5.0, hy + 2.0)])
            cel(draw, plate, CYB_METAL, sh=(0.8, 0.8), hi=(0.5, 0.5))
            _cyb_eye(draw, hx + d * 8.2, hy + 2.3, 0.72, t, hot)
            ms_mouth(draw, hx + d * 3.4, hy + 7.3, mouth, SKIN, 0.7)
    rig_hair(r, draw, (66, 60, 80), "spiky", skin=SKIN)
    if not d and not r.back:
        # the ear on the metal side is a port
        cel(draw, Ell(hx + cs * (rx + 0.2), hy + 2.2, 1.8, 2.5), shade(CYB_METAL, 0.8), sh=None)
        Ell(hx + cs * (rx + 0.2), hy + 2.2, 0.7, 0.7).draw(draw, fill=CYB_ORANGE)
    if r.back:
        # from behind: a plate round the rear of his skull on the machine's side, following the
        # head's outline, the hair standing over its top; three vents in it, lit in turn
        outer = [(hx + cs * (rx + 1.8) * math.cos(math.radians(a)), hy - 0.6 + (ry + 1.8) * math.sin(math.radians(a)))
                 for a in range(58, -22, -6)]
        plate = Poly(outer + [(hx + cs * 6.4, hy - 4.6), (hx + cs * 4.0, hy + 0.4), (hx + cs * 4.8, hy + 5.0),
                              (hx + cs * 3.0, hy + 9.4)])
        cel(draw, plate, CYB_METAL, sh=(0.8, 0.8), hi=(0.5, 0.5))
        for k in range(3):
            y = hy + 0.2 + k * 2.3
            on = hot or k == t % 3
            cel(draw, RRect(hx + cs * 9.4 - 1.7, y, hx + cs * 9.4 + 1.7, y + 1.3, 0.5),
                lit(CYB_ORANGE, 1.2) if on else shade(CYB_ORANGE, 1.6), sh=None, lw=0.5)


def draw_cyborg(draw, ox, oy, direction, frame):
    r = rig(ox, oy, direction, frame, build=1.15, main=0)       # he places his own arms
    p, d, cx, b = r.pose, r.d, r.cx, r.breath
    sy, wy = r.sh_y, r.waist_y
    ln = r.lean * 0.8
    walk = p.kind == "walk"
    t = frame if walk else p.t
    hot = p.strike
    # His left side is the machine: the cannon arm, the steel leg, the metal half of his head.
    # Head-on that is the screen's right and from behind its left; walking left it is the side
    # the camera sees, walking right the far one (his flesh arm and his own eye are nearest then).
    cs = (1 if not r.back else -1) if not d else -1
    fs = -cs
    near_gun = (not d) or r.near(cs)

    # The cannon: where its elbow is and how it points. It hangs at his side head-on and from
    # behind and is carried low ahead of him in profile; to fire it comes up level (at us, seen
    # end on; out past his head from behind), and the shot kicks it up. `brace` is where the
    # flesh hand steadies it.
    brace, kx, end_on = None, 1.0, False
    if d:
        fwd = lambda a: a if d > 0 else 180.0 - a
        if p.strike:
            at, ang, brace = (cx + d * 2.0 + ln, sy + 2.8), fwd(0.0), (cx + d * 8.0 + ln, sy + 6.4)
        elif p.ready:
            at, ang, brace = (cx + d * 1.0 + ln, sy + 3.6), fwd(-11.0), (cx + d * 6.6 + ln, sy + 6.2)
        else:
            at, ang = (cx + d * (1.4 - r.ph * 0.8), sy + 4.4 - b * 0.5), fwd(24.0 - b * 4.0 - r.ph * 3.0)
    elif r.back:
        if p.strike:
            at, ang, kx = (cx + cs * (r.sh_w + 4.6), sy + 3.0), -90.0 + cs * 40.0, 0.78
        elif p.ready:
            at, ang, kx = (cx + cs * (r.sh_w + 4.0), sy + 4.2), -90.0 + cs * 54.0, 0.82
        else:
            at, ang = (cx + cs * (r.sh_w + 1.6), sy + 3.0 - b * 0.4 - r.ph * cs * 0.6), 90.0 - cs * (9.0 + b * 2.0)
    else:
        if p.strike:
            at, ang, kx, end_on = (cx + cs * (r.sh_w + 0.8), sy + 3.4), 90.0 + cs * 10.0, 0.5, True
            brace = (cx + cs * 1.4, sy + 5.6)
        elif p.ready:
            at, ang, kx, end_on = (cx + cs * (r.sh_w + 2.0), sy + 1.4), 90.0 + cs * 6.0, 0.42, True
            brace = (cx + cs * 2.6, sy + 4.2)
        else:
            at, ang = (cx + cs * (r.sh_w + 1.6), sy + 3.0 - b * 0.4 - r.ph * cs * 0.6), 90.0 - cs * (9.0 + b * 2.0)

    def cannon():
        return _cyb_cannon(draw, r.shoulder(cs), at, ang, t, near=near_gun, kx=kx, hot=hot, end_on=end_on,
                           mouth=r.front and not p.acting)

    def flesh_arm():
        # a bare arm, a leather strap at its wrist
        if brace is not None:
            rig_arm_to(r, draw, fs, brace[0], brace[1], SKIN, SKIN, cuff=CYB_BOOT)
        else:
            rig_arms(r, draw, SKIN, SKIN, sides=(fs,), cuff=CYB_BOOT)

    def effects(m):
        if p.strike:
            if d:
                gout(draw, m[0] + d * 0.6, m[1], ang, 6.8, 2.2, CYB_SHOT_COLS, rim=CYB_SHOT_RIM)
                burst(draw, m[0], m[1], 5.0, CYB_SHOT, points=6, rot=ang, fat=1.3, rim=CYB_SHOT_RIM)
            elif r.back:
                burst(draw, m[0], m[1], 6.2, CYB_SHOT, points=6, rot=ang, fat=1.4, rim=CYB_SHOT_RIM)
            else:
                burst(draw, m[0], m[1], 8.8, CYB_SHOT, points=8, rot=22.0, fat=1.2, rim=CYB_SHOT_RIM)
                Ell(m[0], m[1], 2.0, 2.0).draw(draw, fill=(255, 255, 255))
        elif p.ready:
            if d:
                _cyb_smoke(draw, m[0] + d * 2.6, m[1] - 2.4)
            elif r.back:
                _cyb_smoke(draw, m[0] + cs * 0.6, m[1] - 2.8)
            else:
                _cyb_smoke(draw, m[0] + cs * 3.4, m[1] - 4.2)

    def pack_side():
        # the unit on his back, in profile: a steel box, a pipe off its top that vents
        x0, x1 = sorted((cx - d * 4.2 + ln, cx - d * 7.6 + ln))
        tip = (cx - d * 9.4 + ln, sy - 0.6)
        cel(draw, Limb([(cx - d * 6.6 + ln, sy + 1.8), tip], [1.7, 1.9], cap=False), shade(CYB_METAL, 1.7), sh=None, lw=0.7)
        cel(draw, Ell(tip[0], tip[1], 1.5, 2.1), (44, 40, 52), sh=None, lw=0.6)
        Ell(tip[0], tip[1], 0.7, 1.2).draw(draw, fill=lit(CYB_ORANGE, 1.2) if hot else shade(CYB_ORANGE, 0.8))
        cel(draw, RRect(x0, sy + 0.2, x1, wy + 0.6, 1.0), CYB_METAL, sh=(0.6, 0.6), hi=(0.4, 0.4), lw=0.9)
        Ell(cx - d * 6.4 + ln, sy + 3.6 + (t % 3) * 1.1, 0.7, 0.55).draw(draw, fill=lit(CYB_ORANGE, 1.2))
        if p.idle or p.acting:
            k = (1.0 if p.strike else 0.55 + 0.2 * p.t) if not p.ready else 0.6
            _cyb_smoke(draw, tip[0] - d * 1.4 * k, tip[1] - 2.2 * k, 0.62 * k + 0.2)

    m = None
    # --- behind the body ---
    if d:
        if near_gun:
            flesh_arm()                                 # the far arm
        else:
            m = cannon()
        pack_side()
    elif r.back and p.acting:
        m = cannon()                                    # the shot is on the far side of him
        effects(m)
    # --- legs and body ---
    for side in ((-d, d) if d else (-1, 1)):
        if side == cs:
            rig_legs(r, draw, shade(CYB_METAL, 1.5), CYB_METAL, sides=(side,))
            _cyb_shin(r, draw, side)
        else:
            rig_legs(r, draw, CYB_SUIT, CYB_BOOT, sides=(side,))
    rig_torso(r, draw, CYB_SUIT)
    _cyb_vest(r, draw, cs, t, hot)
    rig_belt(r, draw, (40, 40, 50), buckle=CYB_ORANGE)
    # --- arms, and the shoulder units: steel and big on the machine's side, a strap's cap on his own ---
    if d:
        if near_gun:
            m = cannon()
            if brace is not None:                       # the far hand, under the barrel
                rig_hand_at(r, draw, fs, (brace[0], brace[1] + 1.2), SKIN)
            pauldron(r, draw, cs, CYB_METAL, trim=CYB_ORANGE, size=1.15)
        else:
            flesh_arm()
            pauldron(r, draw, fs, CYB_VEST, size=0.8, tiers=1)
    else:
        flesh_arm()
        if m is None:
            m = cannon()
            if brace is not None:
                rig_hand_at(r, draw, fs, brace, SKIN)
        pauldron(r, draw, cs, CYB_METAL, trim=CYB_ORANGE, size=1.2, out=1.0, drop=0.8)
        pauldron(r, draw, fs, CYB_VEST, size=0.8, tiers=1, out=0.5, drop=0.8)
    _cyb_head(r, draw, cs, t, hot)
    if not (r.back and p.acting):
        effects(m)


# ===================================================================
# HACKER (58) -- hoodie, headphones, a holo-screen of green code
#
# The class whose weapon is a screen: a pane of green light he works at,
# big enough to be most of his front and glowing; red headphones over the
# hood, round glasses that catch the code; and on his back the rig that
# runs it all, a blue-grey box with its lights running and a prompt on its
# screen, a whip aerial off it that shows past his headphones from every
# side. The back of his hood has his data bolt on it, in pixels.
#
# He is never still (sprite_base, "Poses"). Standing, the code scrolls and
# a scan line runs down the pane and back, he taps at it, the rig's lights
# run and the aerial's tip blinks. His shot is the game's data bolt, an
# arrow of green pixels: a hand drawn back and the pane pulled in, full of
# code ("ready"), then the hand thrown out, the pane white with it and the
# arrow leaving, its point the way it flies ("strike").
# ===================================================================

HAK_HOOD = (54, 58, 72)
HAK_GREEN = (86, 255, 150)
HAK_PHONES = (220, 60, 90)
HAK_LEGS = (70, 76, 100)
HAK_HAIR = (86, 70, 110)
HAK_SCREEN = (26, 70, 50)
HAK_REACH = 0.6
HAK_PACK = (116, 126, 154)      # the rig on his back: a blue-grey a clear step off the hood
HAK_BOLT = (104, 252, 180)      # his data bolt (drawDataBolt): a paler green than any grass, inked dark
HAK_BOLT_INK = (10, 66, 50)
HAK_BOLT_HI = (214, 255, 232)
HAK_AERIAL = (156, 166, 190)
# The data bolt's arrow, in pixels: (along, across) of each. The game's own has a head of three rows
# on a tail a pixel wide, which at a sprite's size is a cross; this one's head is four rows and its
# tail three pixels wide, so it is an arrow from a screen away
_HAK_PIX = tuple((al, ac) for (al, w) in ((3, 0), (2, 1), (1, 2), (0, 3), (-1, 1), (-2, 1)) for ac in range(-w, w + 1))


def _hak_bolt(draw, tip, ang, step=1.25, inked=True, color=HAK_BOLT):
    """The data bolt: an arrow of pixels with its point at `tip`, flying along `ang`."""
    a = math.radians(ang)
    ux, uy = math.cos(a), math.sin(a)
    cells = [(tip[0] + ux * (al - 3) * step - uy * ac * step, tip[1] + uy * (al - 3) * step + ux * ac * step, al, ac)
             for (al, ac) in _HAK_PIX]

    def sq(x, y, h, col):
        Poly([(x - h, y - h), (x + h, y - h), (x + h, y + h), (x - h, y + h)]).draw(draw, fill=col)

    if inked:
        for (x, y, _, _) in cells:
            sq(x, y, step * 0.5 + 0.55, HAK_BOLT_INK)
    for (x, y, _, _) in cells:
        sq(x, y, step * 0.5 + 0.04, color)
    if inked:
        for (x, y, al, ac) in cells:
            if ac == 0 and -1 <= al <= 2:
                sq(x, y, step * 0.3, HAK_BOLT_HI)


def _hak_pane(draw, x, y, w, h, t, hot=False, far=0):
    """The holo-screen, centred on (x, y) and `w` by `h` either way: dark green glass edged in
    light, code scrolling up it (`t`), a scan line running down it and back, a glow behind it.
    `far` (-1 or 1) is the side further from us in profile, drawn shorter. `hot`: white with the
    bolt it has just sent."""
    hl, hr = h * (0.8 if far < 0 else 1.0), h * (0.8 if far > 0 else 1.0)
    shape = Poly([(x - w, y - hl), (x + w, y - hr), (x + w, y + hr), (x - w, y + hl)])
    glow(draw, x, y, max(w, h) + (4.2 if hot else 2.6), HAK_GREEN, 0.95 if hot else 0.55)
    cel(draw, shape, HAK_BOLT_HI if hot else HAK_SCREEN, sh=None, line_color=HAK_GREEN, lw=0.8)

    def marks(l):
        if not hot and t:
            ys = y - h * 0.45 if t == 1 else y + h * 0.4
            stroke(l, [(x - w, ys), (x + w, ys)], 1.5, (44, 122, 84))
        rows = int((2.0 * h - 2.6) / 2.4) + 1
        for i in range(rows):
            yy = y - h + 1.7 + i * 2.4
            ln = [0.62, 0.42, 0.76, 0.5][(t + i) % 4] * (2.0 * w - 2.8)
            if w > 2.0:
                stroke(l, [(x - w + 1.5, yy), (x - w + 1.5 + ln, yy)], 0.75, (40, 150, 100) if hot else HAK_GREEN)

    clipped(draw, shape, marks)


def _hak_arm(r, draw, side, to, stripe=True):
    """A hoodie sleeve to a hand at `to`, a green cuff on it and a green stripe down it (what lets
    a dark arm be seen against a dark hoodie). The hand is drawn later, over the screen."""
    s, e, w, h = arm_to(r, side, to[0], to[1])
    rig_arm_to(r, draw, side, to[0], to[1], HAK_HOOD, cuff=HAK_GREEN if r.near(side) else shade(HAK_GREEN, 0.6), hand=False)
    if stripe and r.near(side):
        k = side * 0.9 if not r.d else 0.0
        stroke(draw, [(s[0] + k, s[1] + 1.6), (e[0] + k, e[1]), (w[0] + k * 0.6, w[1] - 0.8)], 0.9, HAK_GREEN)
    return h


def _hak_aerial(draw, a0, a1, t):
    stroke(draw, [a0, a1], 1.0, HAK_AERIAL)
    cel(draw, Ell(a1[0], a1[1], 1.35, 1.35), HAK_GREEN if t != 1 else (236, 255, 244), sh=None, lw=0.6,
        line_color=HAK_BOLT_INK)


def _hak_rig(r, draw, t, hs):
    """The rig on his back: the box and its running lights in profile, and from behind its screen
    with a prompt on it. (Its aerial is drawn apart: it is behind his head.)"""
    cx, d, sy, wy = r.cx, r.d, r.sh_y, r.waist_y
    ln = r.lean * 0.8
    led = lambda k: HAK_GREEN if k == t % 3 else shade(HAK_GREEN, 2.4)
    if d:
        x0, x1 = sorted((cx - d * 4.0 + ln, cx - d * 9.6 + ln))
        cel(draw, RRect(x0, sy - 0.8, x1, wy + 2.6, 1.5), HAK_PACK, sh=(0.8, 0.8), hi=(0.5, 0.5))
        for k in range(3):
            Ell(cx - d * 7.6 + ln, sy + 1.4 + k * 1.9, 0.8, 0.65).draw(draw, fill=led(k))
        return
    cel(draw, RRect(cx - 6.0, sy - 0.6, cx + 6.0, wy + 2.8, 1.7), HAK_PACK, sh=(1.0, 0.9), hi=(0.6, 0.6))
    cel(draw, RRect(cx - 4.4, sy + 0.8, cx + 4.4, sy + 5.6, 0.8), (24, 34, 40), sh=None, lw=0.6)
    y = sy + 1.8
    stroke(draw, [(cx - 3.0, y), (cx - 1.2, y + 1.4), (cx - 3.0, y + 2.8)], 0.9, HAK_GREEN)
    if t != 1:
        stroke(draw, [(cx + 0.2, y + 2.8), (cx + 2.8, y + 2.8)], 0.9, HAK_GREEN)
    for k in range(3):
        Ell(cx - 2.6 + k * 2.6, wy + 1.3, 0.8, 0.65).draw(draw, fill=led(k))


def draw_hacker(draw, ox, oy, direction, frame):
    r = rig(ox, oy, direction, frame, build=0.96, main=0)        # his hands are on the screen, where it is
    p, d, cx, b = r.pose, r.d, r.cx, r.breath
    sy, wy = r.sh_y, r.waist_y
    ln = r.lean * 0.8
    walk = p.kind == "walk"
    t = frame if walk else p.t
    hot = p.strike
    hs = _hold_side(r)          # his left: the aerial's side, and the hand that keeps hold of the screen
    cs = d if d else -hs        # the hand he sends with
    hx, hy, rx, ry = r.hx, r.head_cy, r.head_rx, r.head_ry
    tap = 1.0 if (p.idle and p.t == 1) else 0.0

    # The screen (x, y, half-width, half-height), the hand that keeps it and the hand that sends,
    # and where the bolt's point is in the strike (and which way it flies)
    bolt = None
    if d:
        if p.strike:
            pane = (cx + d * 13.2, sy + 3.6, 1.5, 5.2)
            keep, send = (cx + d * 8.0, sy + 6.6), (cx + d * 9.6, sy + 3.4)
            bolt = ((cx + d * 23.7, sy + 3.6), 0.0 if d > 0 else 180.0)
        elif p.ready:
            pane = (cx + d * 9.4 + ln, sy + 2.8, 2.7, 5.2)
            keep, send = (cx + d * 7.4 + ln, sy + 5.6), (cx - d * 5.4, sy + 4.4)
        else:
            y = wy - 0.8 - b * 0.6
            pane = (cx + d * 9.6, y, 3.1, 5.4)
            keep, send = (cx + d * 7.6, y - 1.6), (cx + d * (6.8 + tap * 0.9), y + 1.6 - tap * 0.9)
    elif r.back:
        pane = (cx, wy + 0.6 - b * 0.5, 9.6, 4.0)
        keep = (cx + hs * (r.sh_w + 1.4), wy - 0.8 - b * 0.5)
        if p.strike:
            send = (hx + cs * (rx + 3.4), sy + 1.0)
            bolt = ((hx + cs * (rx + 7.0), sy - 13.6), -90.0)
        elif p.ready:
            send = (cx + cs * (r.sh_w + 6.8), sy - 2.6)
        else:
            send = (cx + cs * (r.sh_w + 1.4), wy - 0.8 - b * 0.5)
    else:
        if p.strike:
            pane = (cx + hs * 2.6, wy + 0.2, 6.2, 4.0)
            keep, send = (cx + hs * 9.0, wy + 0.6), (cx + cs * 9.6, wy + 1.2)
            bolt = ((cx + cs * 11.0, r.base_y + 0.4), 90.0)
        elif p.ready:
            pane = (cx + hs * 2.2, sy + 5.0, 6.4, 4.0)
            keep, send = (cx + hs * 8.8, sy + 5.4), (cx + cs * (r.sh_w + 6.8), sy - 2.8)
        else:
            y = wy + 0.8 - b * 0.6
            pane = (cx, y, 7.2, 4.2)
            keep, send = (cx + hs * 7.6, y), (cx + cs * (7.6 - tap * 1.6), y - tap * 0.7)

    def screen():
        if hot and not r.back:
            burst(draw, pane[0], pane[1], 9.0 if not d else 7.4, HAK_GREEN, points=4, rot=45.0, fat=1.7,
                  core=HAK_BOLT_HI, rim=(20, 150, 96))
        _hak_pane(draw, pane[0], pane[1], pane[2], pane[3], t, hot=hot, far=d)

    def head():
        rig_head(r, draw, SKIN, hair=HAK_HAIR, style="swept", eye_color=(60, 190, 120),
                 expression="open" if p.strike else ("grin" if p.ready else "smirk"), hat=True)
        # round glasses reflecting code: the lenses fill with it as he sends
        if not r.back:
            e1, e2, ey, _, _ = face_anchor(r)
            for ex in ((e1, e2) if not d else (e1,)):
                if p.acting:
                    shine(draw, Ell(ex, ey, 2.7, 2.5), HAK_BOLT_HI, 0.5 if p.strike else 0.3)
                layer = draw.sub()
                Ell(ex, ey, 3.0, 2.8).draw(layer, fill=None, outline=(40, 40, 50), width=0.8)
                draw.merge(layer)
                stroke(draw, [(ex - 1.8, ey - 1.0), (ex - 0.4, ey - 2.0)], 0.5, (230, 255, 240))
            if not d:
                stroke(draw, [(e1 + 3.0, ey - 0.4), (e2 - 3.0, ey - 0.4)], 0.7, (40, 40, 50))
        # hood up, its cloth carried down onto the shoulders (a hood without that closes its outline
        # with a line straight across the face), a little closer round the face in profile
        rig_hood(r, draw, HAK_HOOD, opening=1.12 if not d else 1.0, drape=True)
        if r.back:
            # his bolt on the back of the hood, point up
            _hak_bolt(draw, (hx, hy - 3.6), -90.0, step=1.3, inked=False, color=HAK_GREEN)
        # headphones over the hood: head-on and from behind a band from cup to cup, the cups seen
        # edge on; in profile the near cup face on, well back from the eye, its band going up over
        # the crown. The light in each cup swells
        band_col = shade(HAK_PHONES, 0.6)
        if not d:
            cel(draw, Limb(arc_pts(hx, hy + 0.8, rx + 1.9, ry + 2.5, 200, 340, 18), 0.9, cap0=True), band_col, sh=None)
            for s in (-1, 1):
                px = hx + s * (rx + 1.0)
                cel(draw, Ell(px, hy + 1.8, 2.9, 3.8), HAK_PHONES, sh=(0.6, 0.6), hi=(0.4, 0.4))
                Ell(px + s * 0.3, hy + 1.8, 0.9 + 0.12 * t, 1.6 + 0.25 * t).draw(draw, fill=HAK_GREEN if t < 2 else HAK_BOLT_HI)
        else:
            px, py = hx - d * 7.4, hy + 1.8
            cel(draw, Limb([(px, py - 2.0), (px + d * 0.8, hy - 7.0), (px + d * 3.4, hy - ry - 1.6)], 0.9), band_col, sh=None)
            cel(draw, Ell(px, py, 3.4, 3.9), HAK_PHONES, sh=(1.0, 1.0), hi=(0.6, 0.6))
            Ell(px - d * 1.0, py + 1.7, 0.75 + 0.12 * t, 0.75 + 0.12 * t).draw(draw, fill=HAK_GREEN if t < 2 else HAK_BOLT_HI)

    # --- behind him: the aerial, and in profile the far arm and the rig ---
    if d:
        _hak_aerial(draw, (cx - d * 8.2 + ln, sy + 0.4), (cx - d * 17.8 + ln, sy - 13.2), t)
        _hak_arm(r, draw, -d, keep)
        _hak_rig(r, draw, t, hs)
    else:
        _hak_aerial(draw, (cx + hs * 5.0, sy + 0.5), (cx + hs * 20.0, hy - 4.6), t)
        if r.back:
            # from behind his arms go forward round the screen, whose ends show either side of him
            _hak_pane(draw, pane[0], pane[1], pane[2], pane[3], t, hot=hot)
            _hak_arm(r, draw, hs, keep, stripe=False)
            if not p.acting:
                _hak_arm(r, draw, cs, send, stripe=False)
    rig_legs(r, draw, HAK_LEGS, (240, 240, 244))
    rig_torso(r, draw, HAK_HOOD, bottom=r.hip_y + 1.6)
    if d:
        cel(draw, RRect(cx - 3.6 + d * 1.6, wy - 1.0, cx + 3.6 + d * 1.6, wy + 2.6, 1.0), shade(HAK_HOOD, 0.7), sh=None)
    if r.back:
        _hak_rig(r, draw, t, hs)
        head()
        if p.acting:
            h = _hak_arm(r, draw, cs, send)
            rig_hand_at(r, draw, cs, h, SKIN)
            if p.ready:
                glow(draw, h[0], h[1] - 2.6, 3.4, HAK_GREEN, 0.9)
                sparkle(draw, h[0], h[1] - 2.8, 2.4, HAK_GREEN)
        if bolt:
            _hak_bolt(draw, bolt[0], bolt[1])
        return
    # --- his front: the arms, the head, then the screen in his hands ---
    if d:
        hk = None
        hsd = _hak_arm(r, draw, d, send)
        head()
    else:
        hk = _hak_arm(r, draw, hs, keep)
        if p.acting:
            head()
            hsd = _hak_arm(r, draw, cs, send)
        else:
            hsd = _hak_arm(r, draw, cs, send)
            head()
    screen()
    if hk is not None:
        rig_hand_at(r, draw, hs, hk, SKIN)
    elif not p.strike:
        rig_hand_at(r, draw, -d, keep, SKIN)             # the far hand, on the screen's top corner
    if p.ready:
        glow(draw, hsd[0], hsd[1], 3.8, HAK_GREEN, 0.9)
    rig_hand_at(r, draw, cs, hsd, SKIN)
    if p.ready:
        sparkle(draw, hsd[0] - (d * 2.6 if d else -cs * 0.6), hsd[1] - (0.6 if d else 2.8), 2.2, HAK_GREEN)
    if bolt:
        _hak_bolt(draw, bolt[0], bolt[1])


# ===================================================================
# MECH PILOT (59) -- a pilot under the glass bubble of a small walking mech
#
# A yellow walker with the mass of a machine that works for its living: a
# deep hull on two legs with knees (a thigh's housing, a joint, a piston
# down to a big foot), a minigun for its left arm and a steel fist for its
# right, a shoulder housing over each, a glass bubble on a steel collar with
# the pilot's head in it and an amber beacon on top, and on its back the
# engine, with a stack that smokes and the jump jets under it. Hazard
# stripes, a headlamp, a grille.
#
# It is never still (sprite_base, "Poses"): it lays itself out, so every
# pose is drawn here. Standing, the hull settles on its knees and comes up
# again, steam at the joints at the bottom of it, the stack puffs, the
# beacon blinks and the glare slides round the glass. It fires the minigun
# (the game flies a steel round on a cold blue tracer): crouched into the
# gun with the barrels spun up ("ready"), then the shot, a blue-white flash
# at the muzzles, casings in the air, the stack blowing and the whole hull
# kicked back and up on its legs, the gun with it ("strike").
# ===================================================================

MECH_Y = (242, 196, 62)
MECH_G = (104, 108, 122)
MECH_DARK = (60, 62, 74)
MECH_GLOW = (110, 220, 255)
MECH_HELM = (238, 240, 246)
MECH_JET = ((120, 200, 255), (190, 240, 255), (255, 255, 255))
MECH_STEEL = (172, 180, 198)        # pistons, barrels, the fist, the bubble's collar: its one pale metal
MECH_GLASS = (156, 210, 240)        # the bubble: blue enough to be glass round a white helmet
MECH_AMBER = (255, 172, 50)         # the beacon
MECH_SHOT = (130, 212, 255)         # its round's tracer, cold blue (drawSteelRound)
MECH_SHOT_RIM = (40, 100, 190)
MECH_SHOT_COLS = ((70, 150, 240), (140, 214, 255), (244, 252, 255))
MECH_SMOKE = (228, 230, 236)
MECH_BRASS = (238, 200, 104)        # spent casings


def _mech_jet(draw, x, y, w, h):
    """A jump jet's flame hanging from its nozzle at (x, y): the kit's flame stood on its head
    (`flame` only ever rises)."""
    outer, mid, core = MECH_JET

    def pts(ww, hh):
        return [(px, 2.0 * y - py) for (px, py) in flame_pts(x, y, ww, hh)]

    cel(draw, Poly(pts(w, h)), outer, sh=None)
    Poly(pts(w * 0.6, h * 0.62)).draw(draw, fill=mid)
    Poly(pts(w * 0.3, h * 0.32)).draw(draw, fill=core)


def _mech_puff(draw, x, y, k=1.0):
    """Smoke from the stack, steam at a joint: lined softly (in the kit's ink a pale puff is a dark ring)."""
    blob(draw, [Ell(x - 1.4 * k, y + 0.6 * k, 1.9 * k, 1.6 * k), Ell(x + 0.4 * k, y - 0.5 * k, 2.3 * k, 2.0 * k),
                Ell(x + 2.0 * k, y + 0.7 * k, 1.6 * k, 1.4 * k)], MECH_SMOKE, sh=(0.6, 0.6), line_color=(150, 152, 160), lw=0.7)


def _mech_foot(draw, fx, fy, d, near):
    """A big foot with its sole on fy: a yellow shoe on a dark tread, longer toward the toe in profile."""
    x0, x1 = sorted((fx - d * 4.0, fx + d * 5.8)) if d else (fx - 4.8, fx + 4.8)
    cel(draw, RRect(x0, fy - 4.6, x1, fy + 0.2, 1.5), MECH_Y if near else shade(MECH_Y, 0.6), sh=(0.0, 0.9),
        hi=(0.0, 0.8) if near else None,
        regions=[(RRect(x0 - 1.0, fy - 1.3, x1 + 1.0, fy + 1.0, 0.1), MECH_DARK if near else shade(MECH_DARK, 0.5))])


def _mech_leg(draw, hip, knee, ankle, near):
    """A leg: the piston from the knee down to the ankle, the thigh's yellow housing over it, and
    the knee's joint, a dark wheel with a steel bolt."""
    steel = MECH_STEEL if near else shade(MECH_STEEL, 0.6)
    cel(draw, Limb([knee, ankle], [2.5, 2.9]), steel, sh=(0.7, 0.0), hi=(0.5, 0.0) if near else None, lw=0.9)
    cel(draw, Limb([hip, knee], [3.7, 3.2]), MECH_Y if near else shade(MECH_Y, 0.6), sh=(0.9, 0.3), lw=0.9)
    cel(draw, Ell(knee[0], knee[1], 2.9, 2.9), MECH_DARK if near else shade(MECH_DARK, 0.5), sh=None, lw=0.8)
    Ell(knee[0], knee[1], 1.15, 1.15).draw(draw, fill=steel)


def _mech_gun(draw, piv, ang, near=True, spin=0, k=1.0):
    """The minigun that is its left arm, from its pivot at the shoulder along `ang`: a housing
    banded in yellow, an ammunition drum under it, three barrels in a collar (`spin`: turning,
    streaks of light between them). `k` foreshortens it. Says where the muzzles are."""
    a = math.radians(ang)
    flip = 1.0 if math.cos(a) - math.sin(a) >= 0 else -1.0
    g = MECH_G if near else shade(MECH_G, 0.6)
    st = MECH_STEEL if near else shade(MECH_STEEL, 0.6)
    dk = MECH_DARK if near else shade(MECH_DARK, 0.5)

    def P(pts):
        return xform([(u * k, v) for (u, v) in pts], piv[0], piv[1], ang, 1.0, flip)

    for v in (-2.0, 0.0, 2.0):
        cel(draw, Limb(P([(9.5, v), (18.6, v)]), [0.95, 0.95]), st, sh=None, lw=0.6)
    if spin:
        for v in (-1.0, 1.0):
            stroke(draw, P([(11.2 + spin * 0.8, v), (14.6 + spin * 0.8, v)]), 0.6, (250, 252, 255))
    cel(draw, Poly(P([(15.4, -3.1), (17.2, -3.1), (17.2, 3.1), (15.4, 3.1)])), dk, sh=None, lw=0.6)
    dx, dy = P([(5.4, 3.7)])[0]
    cel(draw, Ell(dx, dy, 3.0, 3.0), dk, sh=(0.5, 0.5), lw=0.8)
    Ell(dx, dy, 1.0, 1.0).draw(draw, fill=st)
    cel(draw, Poly(P([(0.4, -3.2), (9.0, -3.6), (10.4, -2.4), (10.4, 2.4), (9.0, 3.6), (0.4, 3.2)])), g, sh=None,
        regions=[(Poly(P([(0.4, 0.6), (10.4, 0.6), (10.4, 3.6), (0.4, 3.6)])), shade(g, 0.9)),
                 (Poly(P([(6.6, -3.6), (8.2, -3.6), (8.2, 3.6), (6.6, 3.6)])), MECH_Y if near else shade(MECH_Y, 0.6))])
    return P([(19.2, 0.0)])[0]


def _mech_gun_end(draw, x, y, spin=0, hot=False):
    """The minigun levelled at the camera: its housing, and the three muzzles in their ring."""
    cel(draw, RRect(x - 4.8, y - 4.6, x + 4.8, y + 4.6, 2.0), MECH_G, sh=(0.9, 0.9), hi=(0.6, 0.6),
        regions=[(RRect(x - 4.8, y - 4.6, x + 4.8, y - 3.0, 0.2), MECH_Y)])
    cel(draw, Ell(x, y + 0.4, 3.8, 3.8), MECH_DARK, sh=None, lw=0.7)
    for i in range(3):
        a = math.radians(-90 + i * 120 + spin * 40)
        mx, my = x + 2.1 * math.cos(a), y + 0.4 + 2.1 * math.sin(a)
        Ell(mx, my, 1.3, 1.3).draw(draw, fill=MECH_STEEL)
        Ell(mx, my, 0.65, 0.65).draw(draw, fill=MECH_SHOT if hot else (30, 28, 38))


def _mech_fist(draw, sh, el, fist, near=True):
    """Its right arm: a grey upper arm, a yellow gauntlet widening to a steel fist as big as a foot."""
    g = MECH_G if near else shade(MECH_G, 0.6)
    st = MECH_STEEL if near else shade(MECH_STEEL, 0.6)
    cel(draw, Limb([sh, el], [2.4, 2.3]), g, sh=(0.6, 0.0), lw=0.9)
    cel(draw, Limb([el, fist], [3.0, 3.9], cap=False), MECH_Y if near else shade(MECH_Y, 0.6), sh=(0.8, 0.3), lw=0.9)
    cel(draw, RRect(fist[0] - 4.0, fist[1] - 3.6, fist[0] + 4.0, fist[1] + 3.6, 1.9), st, sh=(0.9, 0.9),
        hi=(0.6, 0.6) if near else None, lw=0.9)
    for k in (-1.5, 0.3, 2.1):
        stroke(draw, [(fist[0] + k, fist[1] + 0.6), (fist[0] + k, fist[1] + 3.0)], 0.6, shade(st, 2.0))


def _mech_shoulder(draw, x, y, near=True):
    cel(draw, Ell(x, y, 4.8, 4.6), MECH_Y if near else shade(MECH_Y, 0.6), sh=(0.9, 0.9), hi=(0.6, 0.6) if near else None)
    cel(draw, Ell(x, y + 0.2, 1.6, 1.6), MECH_STEEL if near else shade(MECH_STEEL, 0.6), sh=None, lw=0.6)


def _mech_bubble(draw, x, y, rx, ry):
    """The glass, behind the pilot: a pale dome, the cockpit dark low inside it."""
    cel(draw, Ell(x, y, rx, ry), MECH_GLASS, sh=(1.6, 1.4), line_color=ink(shade(MECH_GLASS, 1.5)))
    clipped(draw, Ell(x, y, rx - 0.9, ry - 0.9),
            lambda l: RRect(x - rx, y + ry * 0.36, x + rx, y + ry + 1.0, 0.2).draw(l, fill=MECH_DARK))


def _mech_glare(draw, x, y, rx, ry, t):
    """The light on the glass, on the side it comes from; it slides round as the hull settles."""
    a0, a1 = 198 + t * 5, 244 + t * 5
    Poly(arc_pts(x, y, rx - 1.1, ry - 1.1, a0, a1, 10) + arc_pts(x, y, rx - 2.5, ry - 2.5, a1, a0, 10)).draw(
        draw, fill=(255, 255, 255))
    gx, gy = arc_pts(x, y, rx - 1.8, ry - 1.8, a1 + 14, a1 + 14, 1)[0]
    Ell(gx, gy, 0.9, 0.9).draw(draw, fill=(255, 255, 255))


def _mech_beacon(draw, x, y, on):
    """An amber beacon on the bubble's crown: it blinks."""
    if on:
        glow(draw, x, y - 2.2, 4.4, MECH_AMBER, 0.9)
    cel(draw, RRect(x - 2.4, y - 1.2, x + 2.4, y + 0.8, 0.6), MECH_STEEL, sh=(0.0, 0.5), lw=0.7)
    cel(draw, Poly(arc_pts(x, y - 1.0, 1.8, 2.6, 180, 360, 10)), lit(MECH_AMBER, 1.4) if on else shade(MECH_AMBER, 1.2),
        sh=None, lw=0.7)


def _mech_pilot(r, draw, mouth):
    """The pilot's head: a white flight helmet with a yellow stripe, goggles pushed up on it."""
    d = r.d
    hx, hy, rx, ry = r.hx, r.head_cy, r.head_rx, r.head_ry
    if r.back:
        cel(draw, Ell(hx, hy - 0.2, rx + 1.0, ry + 1.0), MECH_HELM, sh=(1.2, 1.0),
            regions=[(RRect(hx - 1.4, hy - ry - 2.0, hx + 1.4, hy + ry, 0.2), MECH_Y),
                     (RRect(hx - rx - 2.0, hy - 5.0, hx + rx + 2.0, hy - 3.2, 0.2), MECH_DARK)])
        return
    head_skull(r, draw, SKIN, ears=False)
    head_face(r, draw, SKIN, iris=(80, 120, 170), mood="bright", mouth=mouth, brows=False)
    if d:
        # over the crown and down the back of the head to the nape
        k = rx / 10.17
        cu, cv, hu, hv = -0.4 * k, -0.6 * k, rx + 1.0, ry + 0.8
        local = [(cu + hu * math.cos(math.radians(a)), cv - hv * math.sin(math.radians(a))) for a in range(5, 216, 7)]
        local += [(-5.4 * k, 6.6 * k), (-2.2 * k, 5.6 * k), (-1.0 * k, 1.2 * k), (2.4 * k, -1.4 * k)]
        cel(draw, Poly([(hx + d * u, hy + v) for (u, v) in local]), MECH_HELM, sh=(1.2, 0.8))
        stroke(draw, [(hx + d * 3.4 * k, hy - 4.4 * k), (hx - d * 4.0 * k, hy - 4.0 * k), (hx - d * (rx + 0.4), hy - 2.6 * k)],
               1.1, MECH_DARK)
        gx = hx + d * 5.0 * k
        cel(draw, Ell(gx, hy - 4.0 * k, 2.3, 2.0), MECH_DARK, sh=None)
        Ell(gx, hy - 4.0 * k, 1.45, 1.25).draw(draw, fill=MECH_GLOW)
        return
    dome = arc_pts(hx, hy - 0.6, rx + 1.0, ry + 0.8, 182, 358, 22)
    cel(draw, Poly(dome + [(hx + rx + 1.0, hy - 1.4), (hx - rx - 1.0, hy - 1.4)]), MECH_HELM, sh=(1.2, 0.8),
        regions=[(RRect(hx - 1.4, hy - ry - 2.0, hx + 1.4, hy, 0.2), MECH_Y)])
    for s in (-1, 1):
        gx = hx + s * 3.3
        cel(draw, Ell(gx, hy - 3.8, 2.1, 1.8), MECH_DARK, sh=None)
        Ell(gx, hy - 3.8, 1.35, 1.15).draw(draw, fill=MECH_GLOW)


def draw_mechpilot(draw, ox, oy, direction, frame):
    p = pose()                                              # it lays itself out: every pose is drawn here
    d, back = _dir(direction)
    walk = p.kind == "walk"
    t = frame if walk else p.t
    ph = [0, 1, 0, -1][frame]
    cx = ox + 32
    gy = oy + 54 + [0, -1, 0, -1][frame]                    # the ground under its feet (a hop on the strides)
    hot = p.strike
    mouth = "open" if hot else "grin"
    # How the hull is carried on its legs: it settles with the breath; crouched into the gun for
    # "ready"; kicked back and up by the shot for "strike" (`shove`: along the facing in profile,
    # up or down the screen head-on and from behind)
    if p.ready:
        sink, shove = 1.8, 1.0
    elif p.strike:
        sink, shove = -0.7, -2.0
    else:
        sink, shove = 1.0 * p.breath, 0.0
    hb = gy + sink - 1.6 + (0.0 if d else shove * (-0.5 if back else 0.5))     # the hull's foot: hb - v is v up it
    spin = 0 if not p.acting else (1 if p.ready else 2)
    puff = 1.15 if hot else (0.6 if p.ready else (0.45 + 0.22 * p.t if p.idle else 0.0))
    hiss = p.idle and p.t == 2
    # the pilot, for the head's layout
    r = rig(ox, oy, direction, frame, head=0.72)

    def effects(m, ang):
        if hot:
            if d:
                gout(draw, m[0] + d * 0.4, m[1], ang, 6.6, 2.3, MECH_SHOT_COLS, rim=MECH_SHOT_RIM)
                burst(draw, m[0], m[1], 4.8, MECH_SHOT, points=6, rot=ang, fat=1.4, rim=MECH_SHOT_RIM)
            elif back:
                burst(draw, m[0], m[1], 5.8, MECH_SHOT, points=6, rot=ang, fat=1.4, rim=MECH_SHOT_RIM)
            else:
                burst(draw, m[0], m[1], 8.8, MECH_SHOT, points=8, rot=22.0, fat=1.2, rim=MECH_SHOT_RIM)
                Ell(m[0], m[1], 2.1, 2.1).draw(draw, fill=(255, 255, 255))
        elif p.ready:
            _mech_puff(draw, m[0] + (d * 0.4 if d else 3.0), m[1] - (3.6 if d else (2.6 if back else 4.4)), 0.8)

    if d:
        # ---- profile: a deep hull on two legs, the bubble on its front, the engine on its back ----
        hcx = cx + d * shove
        H = lambda u, v: (hcx + d * u, hb - v)              # a point of the hull: u ahead of its middle, v up
        gun_near = d < 0                                    # the minigun is the mech's left arm
        ga = -7.0 if hot else (0.0 if p.ready else 7.0 - 2.0 * p.breath)
        ang = ga if d > 0 else 180.0 - ga
        m = None
        # the far arm
        if gun_near:
            _mech_fist(draw, H(-0.6, 24.5), H(5.4, 20.0), H(11.8, 16.4) if not hot else H(13.4, 17.4), near=False)
        else:
            m = _mech_gun(draw, H(0.0 if p.acting else 1.6, 26.6), ang, near=False, spin=spin)
        # the legs: the far one first. A knee each, forward of the hip
        for near in (False, True):
            fwd = ph if near else -ph
            if walk and ph:
                fu = fwd * 4.8
            elif hot:
                fu = 3.6 if near else -3.8                  # braced against the kick
            elif p.ready:
                fu = 2.8 if near else -3.0
            else:
                fu = 1.9 if near else -1.9
            fx, fy = cx + d * fu, gy - (1.6 if (walk and fwd < 0) else 0.0)
            hip = (hcx + d * (0.7 if near else -1.1), hb - 15.4)
            ankle = (fx - d * 0.7, fy - 4.2)
            knee = ((hip[0] + ankle[0]) / 2.0 + d * (3.3 + max(0.0, sink) * 0.7), (hip[1] + ankle[1]) / 2.0 + 0.3)
            _mech_leg(draw, hip, knee, ankle, near)
            _mech_foot(draw, fx, fy, d, near)
            if hiss and near:
                _mech_puff(draw, knee[0] - d * 4.4, knee[1] - 0.6, 0.5)
        # the engine on its back: its stack, its block, the jump jet under it
        s0, s1 = H(-14.0, 30.0), H(-15.0, 43.6)
        if puff:
            _mech_puff(draw, s1[0] - d * 1.6 * puff, s1[1] - 3.4 * puff, puff)
        cel(draw, Limb([s0, s1], [1.9, 1.7], cap=False), MECH_G, sh=(0.7, 0.0), lw=0.9)
        cel(draw, Poly([(s1[0] - 2.6, s1[1] + 0.6), (s1[0] + 2.6, s1[1] + 0.6), (s1[0] + 2.0, s1[1] - 1.2),
                        (s1[0] - 2.0, s1[1] - 1.2)]), MECH_DARK, sh=None, lw=0.8)
        jx, jy = H(-13.0, 14.2)
        _mech_jet(draw, jx, jy, 3.2, 3.4 + (t % 2) * 1.2 + (2.2 if hot else 0.0))
        cel(draw, Poly([H(-14.8, 17.6), H(-11.2, 17.6), H(-10.6, 14.2), H(-15.4, 14.2)]), MECH_DARK, sh=None, lw=0.8)
        x0, x1 = sorted((H(-16.2, 0)[0], H(-9.4, 0)[0]))
        cel(draw, RRect(x0, hb - 31.6, x1, hb - 17.0, 1.7), MECH_G, sh=(0.8, 0.8), hi=(0.5, 0.5))
        for k in range(3):
            y = hb - 28.4 + k * 2.4
            stroke(draw, [(x0 + 1.6, y), (x1 - 1.9, y)], 0.9, MECH_DARK)
        cel(draw, RRect(hcx - 5.6, hb - 17.4, hcx + 5.6, hb - 12.4, 2.0), MECH_G, sh=(0.7, 0.7))
        # the bubble and the pilot in it, his seat behind him
        bx, by, brx, bry = hcx + d * 1.6, hb - 36.0, 11.6, 11.6
        _mech_bubble(draw, bx, by, brx, bry)
        x0, x1 = sorted((H(-8.2, 0)[0], H(-4.2, 0)[0]))
        cel(draw, RRect(x0, hb - 42.6, x1, hb - 28.0, 1.6), MECH_Y, sh=(0.6, 0.6), lw=0.8)
        r.hx, r.head_cy = hcx + d * 3.0, hb - 36.9
        _mech_pilot(r, draw, mouth)
        _mech_glare(draw, bx, by, brx, bry, t)
        # the hull's near wall, over his chin
        hull = [H(u, v) for (u, v) in bez((-12.0, 26.5), (-12.0, 30.0), (-8.6, 30.0), 4) +
                bez((9.4, 30.0), (12.8, 29.6), (13.0, 25.0), 5) + bez((13.0, 21.0), (12.8, 15.0), (8.0, 14.2), 5) +
                bez((-8.6, 14.0), (-12.4, 14.2), (-12.4, 18.0), 4)]
        shape = Poly(hull if d > 0 else hull[::-1])
        cel(draw, shape, MECH_Y, sh=(1.8, 1.4), hi=(1.0, 1.0))

        def marks(l):
            for k in range(4):
                u = 1.6 + k * 3.0
                Poly([H(u, 18.2), H(u + 1.7, 18.2), H(u + 0.3, 14.0), H(u - 1.4, 14.0)]).draw(l, fill=MECH_DARK)
        clipped(draw, shape, marks)
        shape.draw(draw, fill=None, outline=ink(MECH_Y), width=1.0)
        for k in range(3):
            y = hb - 26.6 + k * 2.0
            stroke(draw, [H(-9.6, 0)[0:1] + (y,), H(-6.2, 0)[0:1] + (y,)], 0.9, shade(MECH_Y, 2.4))
        lx, ly = H(9.6, 23.0)
        glow(draw, lx, ly, 3.6 + 0.4 * t, MECH_GLOW, 0.7)
        cel(draw, Ell(lx, ly, 1.8, 1.8), MECH_GLOW, sh=None, line_color=MECH_DARK, lw=0.6)
        Ell(lx - 0.5, ly - 0.5, 0.5, 0.5).draw(draw, fill=(255, 255, 255))
        x0, x1 = sorted((H(-9.2, 0)[0], H(12.4, 0)[0]))
        cel(draw, RRect(x0, hb - 30.5, x1, hb - 28.3, 1.1), MECH_STEEL, sh=(0.0, 0.7), lw=0.8)
        _mech_beacon(draw, bx, by - bry, t % 2 == 1 or hot)
        # the near arm, and its shoulder housing
        sh = H(-2.4, 24.0)
        if gun_near:
            m = _mech_gun(draw, sh, ang, near=True, spin=spin)
            if hot:
                for (u, v, a) in ((3.0, 30.2, 30.0), (0.4, 32.4, -20.0)):
                    bx0, by0 = H(u, v)
                    cel(draw, Poly(xform([(-1.3, -0.6), (1.3, -0.6), (1.3, 0.6), (-1.3, 0.6)], bx0, by0, a)), MECH_BRASS,
                        sh=None, lw=0.5)
        elif hot:
            _mech_fist(draw, sh, H(-6.4, 20.6), H(-9.6, 15.4))          # thrown back against the kick
        elif p.ready:
            _mech_fist(draw, sh, H(2.6, 19.4), H(8.6, 16.6))
        else:
            _mech_fist(draw, sh, H(3.4, 19.6), H(10.4, 17.6 + 0.4 * p.breath))
        _mech_shoulder(draw, sh[0], sh[1])
        effects(m, ang)
        return

    # ---- head-on and from behind ----
    gs = -1 if back else 1                                  # the gun's side: the mech's left
    # the stack, behind its right shoulder
    sx0 = cx - gs * 15.6
    if puff:
        _mech_puff(draw, sx0 - gs * 0.6, hb - 43.6 - 3.2 * puff, puff)
    cel(draw, RRect(sx0 - 1.9, hb - 42.4, sx0 + 1.9, hb - 27.0, 0.8), MECH_G, sh=(0.7, 0.0), lw=0.9)
    cel(draw, Poly([(sx0 - 2.7, hb - 42.0), (sx0 + 2.7, hb - 42.0), (sx0 + 2.1, hb - 43.8), (sx0 - 2.1, hb - 43.8)]),
        MECH_DARK, sh=None, lw=0.8)
    for side in (-1, 1):
        fwd = ph * side
        lift = 2.2 if fwd < 0 else (-0.3 if fwd > 0 else 0.0)
        fx, fy = cx + side * 8.2, gy - lift
        hip = (cx + side * 6.4, hb - 15.2)
        knee = (cx + side * (10.2 + max(0.0, sink) * 0.6), (hip[1] + fy - 4.2) / 2.0 + 0.4)
        _mech_leg(draw, hip, knee, (fx, fy - 4.0), True)
        _mech_foot(draw, fx, fy, 0, True)
        if hiss:
            _mech_puff(draw, knee[0] + side * 4.2, knee[1] - 0.8, 0.5)
    cel(draw, RRect(cx - 8.4, hb - 17.6, cx + 8.4, hb - 12.4, 2.2), MECH_G, sh=(0.7, 0.7))
    hull = RRect(cx - 13.2, hb - 30.5, cx + 13.2, hb - 14.5, 4.6)
    cel(draw, hull, MECH_Y, sh=(1.8, 1.4), hi=(1.0, 1.0))
    bx, by, brx, bry = cx, hb - 35.6, 12.4, 11.6
    r.hx, r.head_cy = cx, hb - 35.8
    if not back:
        # hazard stripes along its foot, a grille, a headlamp
        def marks(l):
            for k in range(6):
                x = cx - 9.4 + k * 3.6
                Poly([(x, hb - 18.4), (x + 1.8, hb - 18.4), (x + 0.4, hb - 14.0), (x - 1.4, hb - 14.0)]).draw(l, fill=MECH_DARK)
        clipped(draw, hull, marks)
        hull.draw(draw, fill=None, outline=ink(MECH_Y), width=1.0)
        for k in range(3):
            y = hb - 23.6 + k * 1.8
            stroke(draw, [(cx - 10.0, y), (cx - 5.6, y)], 0.9, shade(MECH_Y, 2.4))
        lx, ly = cx + 7.6, hb - 21.6
        glow(draw, lx, ly, 3.8 + 0.4 * t, MECH_GLOW, 0.7)
        cel(draw, Ell(lx, ly, 2.0, 2.0), MECH_GLOW, sh=None, line_color=MECH_DARK, lw=0.6)
        Ell(lx - 0.6, ly - 0.6, 0.55, 0.55).draw(draw, fill=(255, 255, 255))
        _mech_bubble(draw, bx, by, brx, bry)
        _mech_pilot(r, draw, mouth)
    else:
        # from behind: the engine on its back with the two jump jets under it, and through the
        # glass the helmet's back over the seat's headrest
        for k in (-3.6, 3.6):
            _mech_jet(draw, cx + k, hb - 12.6, 3.4, 3.4 + (t % 2) * 1.2 + (2.2 if hot else 0.0))
            cel(draw, Poly([(cx + k - 1.9, hb - 16.6), (cx + k + 1.9, hb - 16.6), (cx + k + 2.5, hb - 12.8),
                            (cx + k - 2.5, hb - 12.8)]), MECH_DARK, sh=None, lw=0.8)
        cel(draw, RRect(cx - 7.6, hb - 29.0, cx + 7.6, hb - 16.0, 1.8), MECH_G, sh=(0.9, 0.9), hi=(0.6, 0.6))
        for k in range(3):
            y = hb - 25.6 + k * 2.6
            stroke(draw, [(cx - 4.6, y), (cx + 4.6, y)], 1.0, MECH_DARK)
        _mech_bubble(draw, bx, by, brx, bry)
        _mech_pilot(r, draw, mouth)
        cel(draw, RRect(cx - 6.2, hb - 38.6, cx + 6.2, hb - 27.0, 2.2), MECH_Y, sh=(0.8, 0.8))
        cel(draw, RRect(cx - 3.8, hb - 36.6, cx + 3.8, hb - 31.8, 1.4), shade(MECH_Y, 1.3), sh=None, lw=0.6)
    _mech_glare(draw, bx, by, brx, bry, t)
    # the bubble's steel collar, in front of his chin
    cel(draw, Poly(arc_pts(cx, hb - 34.4, 13.6, 11.2, 20, 160, 14) + arc_pts(cx, hb - 34.4, 11.4, 7.6, 160, 20, 14)),
        MECH_STEEL, sh=(0.0, 0.9))
    _mech_beacon(draw, bx, by - bry, t % 2 == 1 or hot)
    # the arms: the minigun and the fist, a housing over each shoulder
    gsh, fsh = (cx + gs * 16.2, hb - 24.2), (cx - gs * 16.2, hb - 24.2)
    m, ang = None, 90.0
    if hot:
        _mech_fist(draw, fsh, (cx - gs * 18.6, hb - 19.0), (cx - gs * 20.4, hb - 11.6))     # thrown out against the kick
    elif p.ready:
        _mech_fist(draw, fsh, (cx - gs * 18.2, hb - 20.0), (cx - gs * 17.4, hb - 14.4))
    else:
        _mech_fist(draw, fsh, (cx - gs * 17.0, hb - 18.6), (cx - gs * 17.2, hb - 9.8))
    if p.acting and not back:
        m = (cx + gs * (15.8 if hot else 16.6), hb - (19.4 if hot else 20.6))
        cel(draw, Limb([gsh, (m[0], m[1] - 2.0)], [2.4, 2.6]), MECH_G, sh=(0.6, 0.0), lw=0.9)
        _mech_gun_end(draw, m[0], m[1], spin=spin, hot=hot)
        m = (m[0], m[1] + 0.4)
    elif p.acting:
        ang = -90.0 + gs * (4.0 if hot else 9.0)            # up the screen, away from us, out past the bubble
        m = _mech_gun(draw, gsh, ang, spin=spin, k=0.64)
    else:
        m = _mech_gun(draw, gsh, 90.0 - gs * 9.0, k=0.9)
        if not back:
            # hanging, its muzzles are seen a little from above: three of them in their ring
            cel(draw, Ell(m[0], m[1] - 1.0, 3.7, 1.9), MECH_DARK, sh=None, lw=0.8)
            for k in (-1.9, 0.0, 1.9):
                Ell(m[0] + k, m[1] - 1.0 + (0.5 if k else -0.5), 0.85, 0.6).draw(draw, fill=MECH_STEEL)
    _mech_shoulder(draw, gsh[0] - gs * 0.2, gsh[1] - 1.8)
    _mech_shoulder(draw, fsh[0] + gs * 0.2, fsh[1] - 1.8)
    if p.acting:
        effects(m, ang)


# ===================================================================
# ANDROID (60) -- white plating, a visor that is its face, jet thrusters
#
# It was never a man, and it is the same on both sides: a smooth white dome
# with one aerial on its crown, a dark visor whose lights are its face, a
# shell on each shoulder, a flared shell on each forearm ringed in light, a
# lit core in its chest, a dark waist with a light running round it, and on
# its back two thruster pods with a swept fin each, which show past its
# shoulders from the front. (The Cyborg is the one made of a man: flesh and
# steel, nothing alike on his two sides.)
#
# It is never still (sprite_base, "Poses"). Standing, its eyes look aside
# and back, the light runs round its waist, the aerial's bead and the core
# swell, the thrusters flicker. Its lights are cyan until it fights, and
# then every one of them is the red of the laser it fires (the game's laser
# bolt): the visor narrowed and a palm drawn back with the charge in it
# ("ready"), then the palm thrown out and the bolt leaving, the eyes slanted
# and the thrusters flaring behind it ("strike").
# ===================================================================

AND_WHITE = (242, 246, 252)
AND_CYAN = (80, 222, 255)
AND_JOINT = (70, 76, 96)
AND_POD = (150, 160, 186)
AND_JET = ((110, 200, 255), (180, 236, 255), (255, 255, 255))
AND_RED = (255, 76, 62)             # its lights in a fight: its laser's red (laserBolt)
AND_LASER = ((232, 48, 44), (255, 134, 110), (255, 240, 230))
AND_LASER_RIM = (138, 18, 34)
AND_VISOR = (30, 36, 56)


def _and_jet(draw, x, y, w, h):
    """A thruster's flame hanging from its nozzle at (x, y) (the kit's `flame` only rises)."""
    outer, mid, core = AND_JET

    def pts(ww, hh):
        return [(px, 2.0 * y - py) for (px, py) in flame_pts(x, y, ww, hh)]

    cel(draw, Poly(pts(w, h)), outer, sh=None)
    Poly(pts(w * 0.6, h * 0.62)).draw(draw, fill=mid)
    Poly(pts(w * 0.3, h * 0.32)).draw(draw, fill=core)


def _and_face(draw, x, y, w, d, col=AND_CYAN, mood="calm", look=0.0):
    """The visor's face: two lit eyes and a mouth. "calm": round-cornered eyes and a small smile,
    looking `look` aside; "aim": narrowed to bars over a flat mouth; "fire": slanted, the inner
    ends low, over a small open one. In profile the narrow eye is the one on the far side of the
    face, toward where it looks (the shared `visor_eyes` narrows the other one, which turns the
    head away from the camera)."""
    for s in ((-1, 1) if not d else (d, -d)):
        k = 1.0 if not d or s == -d else 0.62
        ex = x + s * w + look * k
        if mood == "calm":
            cel(draw, RRect(ex - 1.5 * k, y - 1.3, ex + 1.5 * k, y + 1.3, 0.8), col, sh=None, line=False)
            Ell(ex - 0.4 * k, y - 0.4, 0.5, 0.5).draw(draw, fill=(255, 255, 255))
        elif mood == "aim":
            cel(draw, RRect(ex - 1.8 * k, y - 0.3, ex + 1.8 * k, y + 1.1, 0.5), col, sh=None, line=False)
        else:
            out_x, in_x = ex + s * 1.8 * k, ex - s * 1.8 * k
            Poly([(out_x, y - 1.9), (in_x, y - 0.2), (in_x, y + 1.4), (out_x, y - 0.3)]).draw(draw, fill=col)
    mx = x + d * 1.4
    if mood == "calm":
        stroke(draw, [(mx - 1.5, y + 2.5), (mx, y + 3.2), (mx + 1.5, y + 2.5)], 0.7, col)
    elif mood == "aim":
        stroke(draw, [(mx - 1.3, y + 3.0), (mx + 1.3, y + 3.0)], 0.7, col)
    else:
        cel(draw, RRect(mx - 1.1, y + 2.3, mx + 1.1, y + 3.9, 0.6), col, sh=None, line=False)


def _and_arm(r, draw, side, to, lamp):
    """An arm: a dark frame, a white shell on the shoulder, a flared white shell on the forearm
    with a ring of light at its wrist, a white hand. To a point, or hanging if `to` is None. Says
    where the hand is."""
    s, e, w, h = arm_pts(r, side) if to is None else arm_to(r, side, to[0], to[1])
    near = r.near(side)
    col = AND_WHITE if near else shade(AND_WHITE, 0.6)
    cel(draw, Limb([s, e, w], [2.0, 1.9, 1.8]), AND_JOINT if near else shade(AND_JOINT, 0.6), sh=(0.6, 0.3))
    cel(draw, Limb([(e[0] * 0.8 + s[0] * 0.2, e[1] * 0.8 + s[1] * 0.2), w], [2.3, 3.0], cap=False), col, sh=(0.6, 0.3))
    ux, uy = w[0] - e[0], w[1] - e[1]
    ln = math.hypot(ux, uy) or 1.0
    ux, uy = ux / ln, uy / ln
    ring = lamp if near else shade(lamp, 0.6)
    if to is None:
        cel(draw, Ell(w[0], w[1] + 0.3, 2.4, 0.9), ring, sh=None, lw=0.5)       # hanging: the ring lies level
    else:
        stroke(draw, [(w[0] + uy * 2.4 - ux * 0.4, w[1] - ux * 2.4 - uy * 0.4), (w[0] - uy * 2.4 - ux * 0.4, w[1] + ux * 2.4 - uy * 0.4)],
               1.0, ring)
    cel(draw, Ell(h[0] + ux * 0.9, h[1] + uy * 0.9, 2.2, 2.2), col, sh=(0.6, 0.6))
    # the shoulder's shell: small and well out on the arm (two big ones either side of the core were a bust)
    cel(draw, Ell(s[0] + (side * 2.0 if not r.d else 0.0), s[1] - 0.2, 2.7, 2.5), col, sh=(0.7, 0.6), hi=(0.4, 0.4) if near else None,
        lw=0.9)
    return (h[0] + ux * 0.9, h[1] + uy * 0.9)


def draw_android(draw, ox, oy, direction, frame):
    r = rig(ox, oy, direction, frame, build=0.96, main=0)       # it places its own arms
    p, d, cx, b = r.pose, r.d, r.cx, r.breath
    sy, wy = r.sh_y, r.waist_y
    ln = r.lean * 0.8
    walk = p.kind == "walk"
    t = frame if walk else p.t
    lamp = AND_RED if p.acting else AND_CYAN                    # every light on it, by what it is doing
    mood = "fire" if p.strike else ("aim" if p.ready else "calm")
    flick = (0.0, 1.2, 0.0, 1.2)[frame] if walk else (2.6 if p.strike else 0.6 * p.t)
    fs = d if d else (1 if r.back else -1)                      # the arm it fires with: its right, the near one in profile
    hx, hy, rx, ry = r.hx, r.head_cy, r.head_rx, r.head_ry

    # where the firing hand is, and the other
    fire_to = other_to = None
    if d:
        if p.ready:
            fire_to, other_to = (cx - d * 3.4 + ln, sy + 6.2), (cx + d * 6.4 + ln, sy + 5.6)
        elif p.strike:
            fire_to, other_to = (cx + d * 9.6 + ln, sy + 3.2), (cx - d * 5.6, sy + 7.2)
    elif p.ready:
        fire_to = (cx + fs * (r.sh_w + 6.6), sy - 3.0)
    elif p.strike and r.back:
        fire_to = (hx + fs * (rx + 3.4), sy - 0.6)
    elif p.strike:
        fire_to = (cx + fs * 4.8, wy + 0.4)

    def jets():
        # two thruster pods on its back, a swept fin on each: behind the body head-on and in
        # profile (the fins showing past its shoulders), over it from behind
        for k in ((-1, 1) if not d else (0,)):
            jx = cx + k * 3.3 - d * 6.3 + (ln if d else 0.0)
            out = k if not d else -d
            fin = [(jx + out * 1.6, sy - 0.4), (jx + out * 10.0, sy - 5.6 - 0.6 * b), (jx + out * 9.4, sy - 0.6 - 0.6 * b),
                   (jx + out * 1.6, sy + 4.6)]
            cel(draw, Poly(fin), AND_WHITE, sh=(0.6, 0.8),
                regions=[(Poly([(jx + out * 7.4, sy - 8.0), (jx + out * 11.0, sy - 8.0), (jx + out * 11.0, sy + 4.0),
                                (jx + out * 6.6, sy + 4.0)]), lamp)])
            cel(draw, RRect(jx - 2.3, sy - 2.2, jx + 2.3, wy + 1.2, 1.2), AND_POD, sh=(0.5, 0.5))
            cel(draw, Poly([(jx - 1.6, wy + 0.8), (jx + 1.6, wy + 0.8), (jx + 2.1, wy + 2.6), (jx - 2.1, wy + 2.6)]),
                AND_JOINT, sh=None)
            _and_jet(draw, jx, wy + 2.8, 3.0, 4.0 + flick)

    def charge(h):
        # the charge in its palm, and the bolt leaving it
        if p.ready:
            glow(draw, h[0], h[1], 4.6, AND_RED, 1.0)
            Ell(h[0], h[1], 1.5, 1.5).draw(draw, fill=AND_LASER[2])
            sparkle(draw, h[0], h[1], 3.0, AND_LASER[1])
        elif p.strike and d:
            burst(draw, h[0] + d * 2.0, h[1], 4.2, AND_LASER[1], points=6, fat=1.5, rim=AND_LASER_RIM, core=AND_LASER[2])
            comet(draw, cx + d * 24.0, h[1], 0.0 if d > 0 else 180.0, 9.4, 1.9, AND_LASER, rim=AND_LASER_RIM)
        elif p.strike and r.back:
            burst(draw, h[0], h[1] - 2.6, 4.4, AND_LASER[1], points=6, rot=-90.0, fat=1.5, rim=AND_LASER_RIM, core=AND_LASER[2])
            comet(draw, h[0], h[1] - 13.4, -90.0, 8.0, 1.7, AND_LASER, rim=AND_LASER_RIM)
        elif p.strike:
            burst(draw, h[0], h[1] + 2.4, 8.4, AND_LASER[1], points=8, rot=22.0, fat=1.2, rim=AND_LASER_RIM, core=AND_LASER[2])
            flare(draw, h[0], h[1] + 2.4, 4.0, AND_LASER, rim=AND_LASER_RIM)

    # --- behind the body ---
    if d:
        jets()
        _and_arm(r, draw, -d, other_to, lamp)
    elif not r.back:
        jets()
    # --- legs and body: a dark frame under white shells ---
    rig_legs(r, draw, AND_JOINT, AND_WHITE)
    for side in ((-1, 1) if not d else (-d, d)):
        hx0, hy0 = r.hip(side)
        fx, fy = r.foot(side)
        cel(draw, Limb([(hx0 * 0.4 + fx * 0.6, hy0 * 0.4 + fy * 0.6 - 1.0), (fx, fy - 2.6)], [2.4, 2.4]),
            AND_WHITE if r.near(side) else shade(AND_WHITE, 0.6), sh=(0.4, 0.0))
    rig_torso(r, draw, AND_WHITE)
    # a dark waist between the chest and hip shells, its light running round it
    shell = torso_shape(r)
    clipped(draw, shell, lambda l: RRect(cx - 12.0, wy - 0.2, cx + 12.0, wy + 2.4, 0.1).draw(l, fill=AND_JOINT))
    clipped(draw, shell, lambda l: stroke(l, [(cx - 12.0, wy + 1.1), (cx + 12.0, wy + 1.1)], 0.7, shade(lamp, 1.0)))
    run = cx + ((t % 3) - 1) * 3.4 * (1 if not d else 0.7)
    clipped(draw, shell, lambda l: stroke(l, [(run - 1.5, wy + 1.1), (run + 1.5, wy + 1.1)], 1.1, lit(lamp, 1.6)))
    shell.draw(draw, fill=None, outline=ink(AND_WHITE), width=1.0)
    if not r.back:
        # the core in its chest, a seam from each shoulder down to it
        px = cx + d * 1.8 + (ln if d else 0.0)
        if not d:
            for s in (-1, 1):
                stroke(draw, [(cx + s * (r.sh_w - 1.6), sy - 1.2), (cx + s * 2.4, sy + 1.6)], 0.6, shade(AND_WHITE, 1.6))
        glow(draw, px, sy + 2.4, 3.4 + 0.5 * (t % 3), lamp, 0.6)
        cel(draw, Ell(px, sy + 2.4, 2.3, 2.3), AND_JOINT, sh=None)
        Ell(px, sy + 2.4, 1.3 + 0.15 * (t % 3), 1.3 + 0.15 * (t % 3)).draw(draw, fill=lit(lamp, 1.3) if t % 3 == 2 or p.strike else lamp)
    else:
        jets()
    # --- arms ---
    h = None
    if d:
        h = _and_arm(r, draw, d, fire_to, lamp)
    else:
        _and_arm(r, draw, -fs, None, lamp)
        if not p.acting:
            _and_arm(r, draw, fs, None, lamp)
        elif r.back and p.strike:
            pass                                            # raised beyond its head: after the head, below
        else:
            h = _and_arm(r, draw, fs, fire_to, lamp)
    # --- the head: a smooth dome with a visor band that is its face, an aerial on its crown ---
    ax = hx - d * 1.0
    cel(draw, Limb([(ax, hy - ry + 0.6), (ax, hy - ry - 3.6)], [0.7, 0.55]), AND_JOINT, sh=None)
    glow(draw, ax, hy - ry - 4.4, 2.9 + 0.5 * (t % 3), lamp, 0.8)
    cel(draw, Ell(ax, hy - ry - 4.4, 1.3, 1.3), lit(lamp, 1.3) if t % 3 == 2 else lamp, sh=None, lw=0.6)
    cel(draw, Ell(hx, hy, rx, ry), AND_WHITE, sh=(1.4, 1.2), hi=(0.8, 0.8))
    for s in ((-1, 1) if not d else (-d,)):
        ex = hx + s * (rx - 0.2) if not d else hx - d * 3.2
        cel(draw, Ell(ex, hy + 1.0, 2.0, 3.2), AND_JOINT, sh=None)
        Ell(ex, hy + 1.0, 0.8, 1.6).draw(draw, fill=lamp)
    if not r.back:
        vx = hx + d * 3.0
        w = rx - 1.6 if not d else rx * 0.66
        cel(draw, RRect(vx - w, hy - 2.2, vx + w, hy + 4.8, 2.6), AND_VISOR, sh=None)
        look = (0.0, 0.8, 1.6)[p.t] if p.idle else 0.0
        if d:
            _and_face(draw, hx + d * 4.1, hy + 0.8, 2.9, d, lamp, mood, look * d * 0.5)
        else:
            _and_face(draw, vx, hy + 0.8, 4.0, 0, lamp, mood, look)
        # a glint along the visor's upper edge
        stroke(draw, [(vx - w + 2.2, hy - 1.3), (vx - w + 4.4, hy - 1.3)], 0.5, (150, 170, 210))
    else:
        # the back of the dome: one upright seam with a light in it (anything level with the
        # eyes and wider than it is tall reads as a second face)
        cel(draw, RRect(hx - 1.3, hy - ry + 3.4, hx + 1.3, hy + ry - 2.6, 1.2), AND_VISOR, sh=None)
        stroke(draw, [(hx, hy - ry + 5.2), (hx, hy + ry - 4.6)], 0.7, lamp)
    if r.back and p.strike:
        h = _and_arm(r, draw, fs, fire_to, lamp)
    if h is not None and p.acting:
        charge(h)


# ===================================================================
# CHRONOMANCER (61) -- a clock for a halo, a robe trimmed in brass, an hourglass staff
#
# A master of time in a fantasy MMO's dress: the great clock behind his head
# is his silhouette, a dial in a ring of brass cut with a gear's teeth, its
# hands at ten past ten where they show over his hair; from behind, where all
# of it is seen, a pendulum hangs from it down his back (in profile its top is
# behind his head, and a bob on a rod with nothing over it was a cane). A navy robe banded in brass at the hem, a paler mantle on
# his shoulders, a cream stole down his front marked off like a dial, a sash
# clasped with a gear, silver hair, a monocle on its chain, and a brass staff
# with an hourglass for its head.
#
# He is never still (sprite_base, "Poses"), and what moves is time: standing,
# the minute hand runs on and comes back, the pendulum swings, the sand runs
# down the glass and up again, the gear on his sash turns. His bolt is the
# game's lightning, gold: both hands of the clock go to midnight and it
# lights, the staff drawn up and a spark gathered in his free hand ("ready"),
# then that hand is thrown out like a hand of the clock and the bolt leaps
# from it, the staff set down hard and tipped after it, the dial's hands
# whirled round ("strike").
# ===================================================================

CHR_ROBE = (54, 64, 138)
CHR_BRASS = (232, 184, 84)
CHR_FACE = (246, 240, 222)
CHR_HAIR = (220, 222, 236)
CHR_INK = (70, 58, 60)
CHR_GLASS = (214, 236, 250)
CHR_SAND = (250, 214, 110)
CHR_MANTLE = (92, 110, 196)         # the mantle: a paler blue than the robe, so his shoulders are a shape
CHR_BOLT = (255, 234, 104)          # his bolt, the game's gold lightning (lightningBolt)
CHR_BOLT_LINE = (212, 136, 18)
CHR_BOLT_CORE = (255, 252, 220)


def _clock(draw, x, y, rad, hour, minute, squash=1.0, lit_up=0.0, whirl=False):
    """The halo: a dial in a ring of brass cut with a gear's twelve teeth, its hands at `hour` and
    `minute` (degrees, 0 at three o'clock, -90 at twelve). `squash` narrows it for the profile,
    where it is seen at an angle. `lit_up` puts a light behind it; `whirl` is the strike, the
    hands gone round in a sweep of gold."""
    if lit_up:
        glow(draw, x, y, rad + 2.6, CHR_BOLT, lit_up)
    teeth = []
    for i in range(12):
        for (da, k) in ((-7.0, rad + 1.2), (7.0, rad + 1.2), (9.5, rad - 0.2), (20.5, rad - 0.2)):
            a = math.radians(i * 30.0 + da)
            teeth.append((x + math.cos(a) * k * squash, y + math.sin(a) * k))
    cel(draw, Poly(teeth), CHR_BRASS, sh=(0.8, 0.8), lw=0.8)
    rx = rad * squash
    fx = max(rx - 1.6, rx * 0.66)
    cel(draw, Ell(x, y, fx, rad - 1.6), mix(CHR_FACE, CHR_BOLT, 0.35) if (lit_up or whirl) else CHR_FACE, sh=None, lw=0.6,
        line_color=ink(CHR_BRASS))
    k = fx / (rad - 1.6)
    rr = rad - 2.2
    for i in range(12):
        a = math.radians(i * 30)
        t = 0.8 if i % 3 else 0.68
        stroke(draw, [(x + math.cos(a) * rr * k, y + math.sin(a) * rr), (x + math.cos(a) * rr * t * k, y + math.sin(a) * rr * t)],
               0.6 if i % 3 else 1.0, CHR_INK)
    if whirl:
        arc = arc_pts(x, y, (rad - 4.4) * k, rad - 4.4, minute - 250.0, minute - 14.0, 16)
        cel(draw, Limb(arc, [0.2 + 1.5 * i / 16.0 for i in range(17)], cap=False), CHR_BOLT, sh=None, lw=0.4,
            line_color=CHR_BOLT_LINE)
    for ang, ln, wd in ((hour, 0.46, 1.3), (minute, 0.7, 1.0)):
        a = math.radians(ang)
        stroke(draw, [(x, y), (x + math.cos(a) * rad * ln * k, y + math.sin(a) * rad * ln)], wd, CHR_INK)
    Ell(x, y, 1.0, 1.0).draw(draw, fill=CHR_BRASS)


def _chr_gear(draw, gx, gy, rad, turn=0.0):
    pts = []
    for i in range(16):
        a = math.radians(i * 22.5 + turn)
        k = rad if i % 2 == 0 else rad * 0.74
        pts.append((gx + math.cos(a) * k, gy + math.sin(a) * k))
    cel(draw, Poly(pts), CHR_BRASS, sh=None, lw=0.6)
    Ell(gx, gy, rad * 0.34, rad * 0.34).draw(draw, fill=ink(CHR_BRASS))


def _chr_staff(draw, bx, by, tx, ty, t=0, k=1.2, lit_up=0.0):
    """A brass staff from its foot at (bx, by) to (tx, ty), an hourglass set on its end and leaning
    as it leans, `k` its size. The sand runs with `t`: most of it above, then less, then most of
    it below (and back, as standing is played: time turned round). `lit_up` is the light in the
    glass. Says where the middle of the glass is."""
    cel(draw, Limb([(bx, by), (tx, ty)], [1.5, 1.4]), CHR_BRASS, sh=(0.6, 0.0), lw=0.7)
    ang = math.degrees(math.atan2(ty - by, tx - bx))

    def at(pts):
        return xform(pts, tx, ty, ang, k)

    mid = at([(4.5, 0.0)])[0]
    if lit_up:
        glow(draw, mid[0], mid[1], 6.6 * k, CHR_BOLT, lit_up)
    cel(draw, Poly(at([(1.0, -3.0), (4.5, -0.5), (8.0, -3.0), (8.0, 3.0), (4.5, 0.5), (1.0, 3.0)])), CHR_GLASS, sh=None,
        line_color=shade(CHR_GLASS, 2.0))
    # what sand is left above, the heap below, and the thread between
    up = (1.9, 1.3, 0.6)[t % 3]
    lo = (1.2, 2.0, 2.8)[t % 3]
    Poly(at([(4.7, -0.45), (4.7 + up, -0.45 - up * 0.7), (4.7 + up, 0.45 + up * 0.7), (4.7, 0.45)])).draw(draw, fill=CHR_SAND)
    Poly(at([(1.2, -2.5), (1.2 + lo, 0.0), (1.2, 2.5)])).draw(draw, fill=CHR_SAND)
    stroke(draw, at([(1.4, 0.0), (4.8, 0.0)]), 0.5, CHR_SAND)
    stroke(draw, at([(5.4, -1.5), (7.4, -2.5)]), 0.5, (255, 255, 255))
    for u in (-0.4, 7.8):
        cel(draw, Poly(at([(u, -3.9), (u + 1.9, -3.9), (u + 1.9, 3.9), (u, 3.9)])), CHR_BRASS, sh=None, lw=0.6)
    kx, ky = at([(10.9, 0.0)])[0]
    cel(draw, Ell(kx, ky, 1.4 * k, 1.4 * k), CHR_BRASS, sh=None, lw=0.6)
    return mid


def _chr_bolt(draw, a, b, kinks=4, amp=2.0, width=2.3):
    """His bolt: gold, fat where it leaves him, a white heart down most of it."""
    pts = zigzag(a, b, kinks, amp)
    n = len(pts)
    cel(draw, Limb(pts, [width * (1.0 - 0.8 * i / (n - 1.0)) for i in range(n)], cap=False), CHR_BOLT, sh=None,
        line_color=CHR_BOLT_LINE, lw=0.5)
    stroke(draw, pts[:-1], 0.8, CHR_BOLT_CORE)


def _chr_pendulum(draw, top, length, swing):
    """The clock's pendulum, hanging from `top`: a rod and a brass bob, `swing` units aside."""
    bob = (top[0] + swing, top[1] + length)
    stroke(draw, [top, bob], 0.9, shade(CHR_BRASS, 1.3))
    cel(draw, Ell(bob[0], bob[1], 2.5, 2.5), CHR_BRASS, sh=(0.6, 0.6), hi=(0.4, 0.4), lw=0.7)
    Ell(bob[0], bob[1], 0.9, 0.9).draw(draw, fill=ink(CHR_BRASS))


def draw_chronomancer(draw, ox, oy, direction, frame):
    r = rig(ox, oy, direction, frame, head=0.94, main=0)        # he places his own arms
    p, d, cx, b = r.pose, r.d, r.cx, r.breath
    sy, wy = r.sh_y, r.waist_y
    ln = r.lean * 0.8
    walk = p.kind == "walk"
    t = frame if walk else p.t
    hx, hy, rx, ry = r.hx, r.head_cy, r.head_rx, r.head_ry
    # the staff is in his left hand: the screen's right head-on, its left from behind, the far hand
    # in profile. He casts with the other
    hs = _hold_side(r) if not d else -d
    free = -hs
    by = r.base_y - 1.0

    # The clock's hands: ten past ten, the minute hand ticking as he walks and running on and back
    # as he stands; both at midnight for "ready"; whirled round for "strike"
    hour, minute = -150.0, -35.0 + ((0.0, 7.0, 0.0, -7.0)[frame] if walk else 15.0 * p.t)
    lit_up, whirl = 0.0, False
    if p.ready:
        hour, minute, lit_up = -97.0, -88.0, 0.9
    elif p.strike:
        hour, minute, lit_up, whirl = -60.0, 24.0, 0.5, True
    hour += 3.0 * p.t if p.idle else 0.0
    clock_y = r.base_y - 45.6
    swing = ((0.0, 2.2, 0.0, -2.2)[frame] if walk else (-2.2, 0.0, 2.2)[p.t]) if not p.acting else (-1.0 if p.ready else 2.6)

    # The staff (its foot and the top of its shaft), how big its hourglass is drawn, and where his
    # free hand is. Planted at his side; drawn up off the ground for "ready"; tipped after the bolt
    # for "strike", its head dropped. `aim` is where the bolt starts and ends
    hand, aim, sk, glass = None, None, 1.2, 0.35 + 0.15 * p.t if p.idle else 0.3
    if d:
        if p.ready:
            foot, top, hand, glass = (cx + d * 8.2, by - 2.6), (cx + d * 15.4, hy + 1.6), (cx - d * 7.6 + ln, sy + 3.4), 1.0
        elif p.strike:
            foot, top, hand, glass = (cx + d * 3.6, by), (cx + d * 15.2, hy + 3.0), (cx + d * 9.6 + ln, sy + 3.6), 0.8
            aim = ((cx + d * 12.4, sy + 3.4), (cx + d * 24.0, sy + 4.2))
        else:
            foot, top = (cx + d * 3.0, by), (cx + d * 15.4, hy + 0.8)
    else:
        if p.ready:
            foot, top, hand, glass = (cx + hs * 12.8, by - 3.0), (cx + hs * 16.6, hy + 1.2), (cx + free * (r.sh_w + 6.2), sy - 3.0), 1.0
        elif p.strike and r.back:
            foot, top, sk, glass = (cx + hs * 9.0, by), (cx + hs * 15.6, sy - 6.6), 1.0, 0.8
            hand = (hx + free * (rx + 3.2), sy - 0.6)
            aim = ((hand[0] + free * 0.4, hand[1] - 3.4), (hand[0] + free * 3.6, r.base_y - 49.0))
        elif p.strike:
            foot, top, sk, glass = (cx + hs * 8.8, by), (cx + hs * 16.6, sy - 5.6), 1.0, 0.8
            hand = (cx + free * 5.2, wy + 1.2)
            aim = ((hand[0] + free * 0.6, hand[1] + 3.0), (hand[0] + free * 4.4, r.base_y - 0.2))
        else:
            foot, top = (cx + hs * 8.5, by), (cx + hs * 16.0, hy + 3.2)
    grip = (foot[0] + (top[0] - foot[0]) * 0.38, foot[1] + (top[1] - foot[1]) * 0.38)

    def staff():
        _chr_staff(draw, foot[0], foot[1], top[0], top[1], t, sk, glass)
        rig_hand_at(r, draw, hs, grip, SKIN)

    def free_arm():
        if hand is None:
            rig_arms(r, draw, CHR_ROBE, SKIN, sides=(free,), cuff=CHR_BRASS)
            return
        h = rig_arm_to(r, draw, free, hand[0], hand[1], CHR_ROBE, SKIN, cuff=CHR_BRASS, hand=False)
        if p.ready:
            glow(draw, h[0], h[1] - (0.0 if d else 2.4), 4.2, CHR_BOLT, 1.0)
        rig_hand_at(r, draw, free, h, SKIN)
        if p.ready:
            sparkle(draw, h[0] - (d * 2.4 if d else 0.0), h[1] - (0.4 if d else 2.8), 2.8, CHR_BOLT, CHR_BOLT_CORE)

    def bolt():
        if aim is None:
            return
        burst(draw, aim[0][0], aim[0][1], 5.6 if r.front else 4.6, CHR_BOLT, points=6, fat=1.5, core=CHR_BOLT_CORE,
              rim=CHR_BOLT_LINE)
        _chr_bolt(draw, aim[0], aim[1], 4 if d else 3, 2.0)

    def body():
        rig_legs(r, draw, shade(CHR_ROBE, 1.0), (60, 50, 70))
        robe = rig_robe(r, draw, CHR_ROBE, flare=3.2)
        # the hem's brass band, wide enough to be brass (the kit's 1.6 is all ink)
        hem = r.base_y - 2.6
        clipped(draw, robe, lambda l: RRect(cx - 20.0, hem - 2.9, cx + 20.0, hem + 1.0, 0.1).draw(l, fill=CHR_BRASS))
        clipped(draw, robe, lambda l: stroke(l, [(cx - 20.0, hem - 2.9), (cx + 20.0, hem - 2.9)], 0.6, ink(CHR_BRASS)))
        if not r.back:
            # the stole down his front, marked off like a dial (in profile, a strip of it at his front edge)
            sx0 = cx + d * 3.6 + r.wind * 0.3
            w = 2.3 if not d else 1.3
            clipped(draw, robe, lambda l: Poly([(sx0 - w, wy), (sx0 + w, wy), (sx0 + w + 0.5, hem - 2.9),
                                                (sx0 - w - 0.5, hem - 2.9)]).draw(l, fill=CHR_FACE))
            # (its marks are brass studs: lines across it were the rungs of a ladder)
            for i in range(3 if not d else 0):
                Ell(sx0, wy + 3.3 + i * 2.6, 0.85, 0.85).draw(draw, fill=shade(CHR_BRASS, 0.6))
        robe.draw(draw, fill=None, outline=ink(CHR_ROBE), width=1.0)
        # a sash worn high, clear of the hands, with a gear for its clasp, which turns
        sy0 = wy - 2.4
        hw = 4.65 if d else r.hip_w + 0.3
        cel(draw, RRect(cx - hw, sy0, cx + hw, sy0 + 2.8, 0.6), CHR_BRASS, sh=(0.0, 0.7))
        if not r.back:
            _chr_gear(draw, cx + d * 3.2, sy0 + 1.4, 2.9 if not d else 2.5, 11.0 * (t % 3))
        # the mantle on his shoulders, edged in brass
        if d:
            m = [(cx - d * 3.8 + ln, sy - 2.2), (cx + d * 3.2 + ln, sy - 2.0), (cx + d * 5.4 + ln, sy + 2.6),
                 (cx + d * 0.6 + ln, sy + 4.2), (cx - d * 5.6 + ln, sy + 2.4)]
        else:
            w = r.sh_w
            m = [(cx - w + 1.2, sy - 2.6), (cx + w - 1.2, sy - 2.6), (cx + w + 1.6, sy + 2.4), (cx + 3.0, sy + 3.2),
                 (cx, sy + (4.8 if r.back else 2.0)), (cx - 3.0, sy + 3.2), (cx - w - 1.6, sy + 2.4)]
        cel(draw, Poly(m), CHR_MANTLE, sh=(1.0, 0.8))
        edge = m[2:] if not d else m[2:]
        stroke(draw, edge, 0.9, CHR_BRASS)

    # --- behind him: the clock (head-on and in profile), its pendulum, and in profile the staff ---
    if d:
        _clock(draw, hx - d * 7.8, clock_y + 0.6, 11.0, hour, minute, squash=0.7, lit_up=lit_up, whirl=whirl)
        rig_arm_to(r, draw, hs, grip[0], grip[1], CHR_ROBE, SKIN, cuff=CHR_BRASS, hand=False)
        staff()
    elif not r.back:
        _clock(draw, hx, clock_y, 11.0, hour, minute, lit_up=lit_up, whirl=whirl)
    body()
    if d:
        free_arm()
    else:
        rig_arm_to(r, draw, hs, grip[0], grip[1], CHR_ROBE, SKIN, cuff=CHR_BRASS, hand=False)
        if hand is None or p.strike and not r.back:
            free_arm()
    rig_head(r, draw, SKIN, hair=CHR_HAIR, style="swept", eye_color=(210, 160, 60),
             expression="open" if p.strike else "set", mood="sharp" if p.acting else "calm")
    if not r.back:
        # a monocle on its chain
        e1, e2, ey, _, _ = face_anchor(r)
        ex = e2 if not d else e1
        layer = draw.sub()
        Ell(ex, ey, 3.2, 3.0).draw(layer, fill=None, outline=CHR_BRASS, width=0.8)
        draw.merge(layer)
        stroke(draw, [(ex + 2.6, ey + 2.0), (ex + 3.6, ey + 7.0)], 0.4, CHR_BRASS)
    else:
        # from behind the clock is nearer than his head, and its pendulum hangs down his back
        _chr_pendulum(draw, (hx, clock_y + 10.0), sy + 3.0 - (clock_y + 10.0), swing)
        _clock(draw, hx, clock_y, 11.0, hour, minute, lit_up=lit_up, whirl=whirl)
    if not d:
        if hand is not None and not (p.strike and not r.back):
            free_arm()                                      # raised beside his head: over the hair
        staff()
    bolt()


# ===================================================================
# GRAVITON (62) -- weightless hair, a harness of light, two cubes that float
#
# Someone gravity has let go of: white hair drifting up off a lavender face,
# feet hanging a little over a ring of light that lies on the ground under
# them, and a cube floating over each open hand, pink on the right and blue on
# the left (the game's gravity ball is those cubes, tumbling round a pinprick
# of black). A dark violet suit under a lighter yoke with a lit seam to the
# core in the chest, a plate on each shoulder rimmed in pale lilac metal,
# flared bracers ringed in light, pale gloves so the hands are seen, and from
# behind a plate between the shoulder blades, square and set on its corner
# like a face of one of the cubes, lit down its middle.
#
# Never still (sprite_base, "Poses"): standing, the figure rises and sinks
# with the breath, the cubes bob one against the other and turn, the ring
# under the feet swells, the hair drifts. The attack is the gravity ball: both
# cubes are drawn in over the lifted palm of the right hand, round a point of
# black, the figure rising and the ring pulled in tight ("ready"); then the
# hand is thrown out and the ball goes, the body dropping onto the ring, which
# flares wide, and nothing left floating ("strike").
# ===================================================================

# White hair over a lavender face (the old skin was the hair's own white: one pale ball), a dark
# suit under a lighter yoke with the glow lines drawn wide enough to be there, and gloves and boots
# lighter than the suit so that hands and feet are not lost in it.
GRV_SUIT = (64, 44, 106)
GRV_TRIM = (112, 84, 178)
GRV_GLOW = (190, 130, 255)
GRV_HAIR = (240, 236, 252)
GRV_SKIN = (200, 178, 230)
GRV_EYE = (118, 60, 218)
GRV_RING = (112, 66, 200)
GRV_VOL = 1.8
GRV_STYLE = dict(vol=GRV_VOL, fringe=((-0.7, 3.4), (-0.25, 4.2), (0.2, 4.0), (0.62, 3.2)), sweep=0.0, side=2.0, back=6.0)
# The locks that float up off the crown: where on the crown each is rooted (degrees, 270 the top),
# how far it rises, how it leans.
_GRV_LOCKS = ((230, 5.4, -1.8), (256, 7.4, -0.6), (283, 6.6, 0.7), (309, 4.8, 1.9))
GRV_PLATE = (216, 208, 246)         # the one pale metal: the shoulders' rims, the gloves
GRV_VOID = (20, 10, 38)             # the point of black the ball is drawn round
GRV_CUBE_A = (244, 114, 208)        # the right hand's cube, and the left's (the game's gravity cubes)
GRV_CUBE_B = (104, 180, 255)
GRV_SHOT = ((120, 72, 224), (184, 136, 255), (240, 226, 255))
GRV_SHOT_RIM = (66, 34, 146)


def _grv_locks(r, wave, rise=1.0, blow=0.0):
    """Hair with no weight to it: four fat locks drifting up off the crown like weed under water,
    each one a slow wave with a blunt tip (straight and pointed they were spikes, and thin they
    were all outline), the wave (`wave`, radians) running up them; walking sideways, they trail.
    `rise` is how tall they stand of their own height, `blow` how far their tips are swept aside."""
    hx, hy = r.hx - r.d * 0.9, r.head_cy - GRV_VOL * 0.35
    orx, ory = r.head_rx + GRV_VOL, r.head_ry + GRV_VOL
    k = r.d if r.d else 1
    locks = []
    for i, (ang, h, lean) in enumerate(_GRV_LOCKS):
        h *= rise
        a = math.radians(ang)
        x0, y0 = hx + k * math.cos(a) * (orx - 2.4), hy + math.sin(a) * (ory - 2.4)
        top = hy + math.sin(a) * ory - h
        pts = []
        for j in range(7):
            t = j / 6.0
            pts.append((x0 + k * lean * t + math.sin(wave + i * 1.9 + t * 3.2) * 1.4 * t - (r.d * 0.3 * h + blow) * t * t,
                        y0 + (top - y0) * t))
        locks.append(Limb(pts, [3.6, 3.5, 3.3, 3.0, 2.6, 2.2, 1.8]))
    return locks


def _grv_join(r, draw, locks):
    """Paint out the crown's line where a lock crosses it, so that hair and locks are one mass
    (the locks are drawn before the head, and the kit's hair is lined all the way round): a band
    along the crown, kept a line's width inside the locks so that their own line stays."""
    from PIL import ImageFilter
    hx, hy = r.hx - r.d * 0.9, r.head_cy - GRV_VOL * 0.35
    orx, ory = r.head_rx + GRV_VOL, r.head_ry + GRV_VOL
    mask = draw.sub()
    for s in locks:
        s.draw(mask, fill=(255, 255, 255, 255))
    k = int(round(0.8 * mask._s))
    mask._img.putalpha(mask._img.getchannel("A").filter(ImageFilter.MinFilter(2 * k + 1)))
    layer = draw.sub()
    Poly(arc_pts(hx, hy, orx + 1.0, ory + 1.0, 200, 340, 24) + arc_pts(hx, hy, orx - 1.2, ory - 1.2, 340, 200, 24)).draw(layer, fill=GRV_HAIR)
    draw.merge(layer, clip=mask)


def _grv_cube(draw, x, y, s, col, turn=0.0):
    """One of the cubes, `s` its half-side, tumbled `turn` degrees: seen from a little above and to
    one side, its front the colour, its top a step lighter and its side a step darker (drawn corner
    on, three faces round a point, it was a hexagon, which is the Nanoswarm's shape)."""
    dp = s * 0.62

    def pt(u, v, back=False):
        return (u - dp / 2.0 + (dp if back else 0.0), v + dp / 2.0 - (dp if back else 0.0))

    tl, tr, br, bl = pt(-s, -s), pt(s, -s), pt(s, s), pt(-s, s)
    tlb, trb, brb = pt(-s, -s, True), pt(s, -s, True), pt(s, s, True)
    q = lambda pts: Poly(xform(pts, x, y, turn))
    cel(draw, q([bl, tl, tlb, trb, brb, br]), col, sh=None, lw=0.8 if s >= 2.4 else 0.6,
        regions=[(q([tl, tlb, trb, tr]), lit(col, 1.5)), (q([tr, trb, brb, br]), shade(col, 1.2))])
    if s >= 2.4:
        stroke(draw, xform([tl, tr, br], x, y, turn), 0.4, ink(col))
        stroke(draw, xform([tr, trb], x, y, turn), 0.4, ink(col))
        gx, gy = xform([(tl[0] + s * 0.5, tl[1] + s * 0.5)], x, y, turn)[0]
        Ell(gx, gy, s * 0.2, s * 0.2).draw(draw, fill=(255, 255, 255))


def _grv_ball(draw, x, y, k=1.0, turn=90.0):
    """The gravity ball as the game flies it: a point of black ringed in violet light, the two
    cubes drawn in tight on either side of it (`turn`: where round it, degrees). No glint on the
    black: with one it was an eyeball."""
    a = math.radians(turn)
    ux, uy = math.cos(a) * 4.2 * k, math.sin(a) * 3.9 * k
    glow(draw, x, y, 5.2 * k, GRV_GLOW, 1.0)
    _grv_cube(draw, x - ux, y - uy, 1.8 * k, GRV_CUBE_B, turn * 0.5 - 24.0)
    cel(draw, Ell(x, y, 3.5 * k, 3.5 * k), GRV_GLOW, sh=None, lw=0.6)
    Ell(x, y, 2.4 * k, 2.4 * k).draw(draw, fill=GRV_VOID)
    _grv_cube(draw, x + ux, y + uy, 1.9 * k, GRV_CUBE_A, 28.0 - turn * 0.5)


def _grv_arm(r, draw, side, to=None, lift=0.0, out=0.0):
    """An arm of the suit, to a point or hanging (held `out` from the hip and `lift` up it): a
    flared bracer on the forearm with a ring of light at the wrist, a pale glove. Says where the
    hand is."""
    s, e, w, h = arm_pts(r, side, 0.0, lift, out) if to is None else arm_to(r, side, to[0], to[1])
    near = r.near(side)
    tone = (lambda c: c) if near else (lambda c: shade(c, 0.6))
    cel(draw, Limb([s, e, w], [2.3, 2.1, 1.9]), tone(GRV_SUIT), sh=(0.8, 0.4))
    ux, uy = w[0] - e[0], w[1] - e[1]
    ln = math.hypot(ux, uy) or 1.0
    ux, uy = ux / ln, uy / ln
    cel(draw, Limb([((e[0] + w[0]) / 2.0, (e[1] + w[1]) / 2.0), w], [2.2, 2.9], cap=False), tone(GRV_TRIM), sh=(0.6, 0.3), lw=0.8)
    stroke(draw, [(w[0] + uy * 2.7, w[1] - ux * 2.7), (w[0] - uy * 2.7, w[1] + ux * 2.7)], 1.1, tone(GRV_GLOW))
    hand = (h[0] + ux * 0.7, h[1] + uy * 0.7)
    cel(draw, Ell(hand[0], hand[1], 2.2, 2.2), tone(GRV_PLATE), sh=(0.6, 0.6))
    return hand


def draw_graviton(draw, ox, oy, direction, frame):
    p = pose()
    walk = p.walking                                # (standing is the walk's frame 0: it is laid out as idle is)
    b = p.breath
    # how far over the ground the feet hang: up and down with the breath, up as the ball is
    # gathered, down onto the ring as it is thrown
    hang = (1.0, 2.0, 2.0, 1.0)[frame] if walk else (1.0 + b if p.idle else (2.2 if p.ready else 0.2))
    r = rig(ox, oy, direction, frame, build=1.05, bob=-hang, main=0)        # the arms are placed by hand
    d, cx = r.d, r.cx
    t = frame if walk else p.t
    sy, wy = r.sh_y, r.waist_y
    ln = r.lean * 0.8
    hx, rx = r.hx, r.head_rx
    fs = d if d else (1 if r.back else -1)          # the hand that throws: the right, the near one in profile

    # --- the gravity ring: on the ground, where it stays while the figure hangs over it; the boots
    # hide the back of it and the front of it lies clear below them. Pulled in tight as the ball is
    # gathered, thrown wide as it goes
    gy = oy + 53.4
    rr = 11.2 + ((0.0, 0.9, 0.3, 0.9)[frame] if walk else (0.6 * p.t if p.idle else (-2.6 if p.ready else 2.4)))
    layer = draw.sub()
    Ell(cx, gy, rr, 2.4).draw(layer, fill=None, outline=GRV_RING, width=1.7)
    Ell(cx, gy, rr, 2.4).draw(layer, fill=None, outline=GRV_SHOT[2] if p.acting else GRV_GLOW, width=0.8)
    if p.strike:
        Ell(cx, gy, rr - 4.6, 1.5).draw(layer, fill=None, outline=GRV_GLOW, width=0.8)
    draw.merge(layer)

    # --- where the hands are (None: held out from the hip, open to the cubes), and the ball: where
    # it is gathered or where it has got to, how big, and where round it the cubes are
    throw_to = other_to = ball = None
    if d:
        if p.ready:
            throw_to, other_to = (cx - d * 8.0 + ln, wy + 2.6), (cx + d * 8.4 + ln, sy + 4.2)
            ball = (cx - d * 15.2, wy - 5.6, 1.15, 20.0 if d > 0 else 160.0)
        elif p.strike:
            throw_to, other_to = (cx + d * 6.6 + ln, sy + 4.2), (cx - d * 6.6, wy + 1.2)
            ball = (cx + d * 20.4, sy + 4.0, 1.0, 90.0)
        elif not walk:
            throw_to, other_to = (cx + d * 7.2, wy + 1.4 - 0.5 * b), (cx - d * 6.4, wy + 0.6 - 0.5 * b)
    elif p.ready:
        throw_to, other_to = (cx + fs * (r.sh_w + 7.4), sy - 3.6), (cx - fs * (r.sh_w + 4.8), r.hip_y - 0.4)
        ball = (cx + fs * 19.0, sy - 14.0, 1.15, 80.0 if fs > 0 else 100.0)
    elif p.strike and r.back:
        throw_to, other_to = (hx + fs * (rx + 3.4), sy - 0.6), (cx - fs * (r.sh_w + 5.2), r.hip_y - 1.6)
        ball = (hx + fs * (rx + 6.0), sy - 13.0, 0.8, 90.0)
    elif p.strike:
        throw_to, other_to = (cx + fs * 6.0, wy + 0.6), (cx - fs * (r.sh_w + 6.8), sy + 1.2)
        ball = (cx + fs * 14.0, r.hip_y - 0.4, 1.1, 90.0)

    def arm(side):
        to = throw_to if side == fs else other_to
        if to is None:
            return _grv_arm(r, draw, side, None, 0.8 if not walk else 0.0, 2.6 if not d else 0.0)
        return _grv_arm(r, draw, side, to)

    def cubes():
        # one over each open hand, bobbing against each other and turning; gone into the ball in an attack
        if p.acting:
            return
        up = (0.0, -1.0, 0.0, 1.0)[frame] if walk else (0.0, -0.8, -1.6)[p.t]
        tw = (0.0, 12.0, 0.0, -12.0)[frame] if walk else 9.0 * p.t
        if d:
            _grv_cube(draw, cx - d * 16.2, wy - 4.6 - up, 2.9, GRV_CUBE_B, -14.0 - tw)
            _grv_cube(draw, cx + d * 16.4, wy + 0.4 + up, 3.1, GRV_CUBE_A, 10.0 + tw)
        else:
            _grv_cube(draw, cx - fs * 17.6, wy - 3.6 - up, 3.1, GRV_CUBE_B, -14.0 - tw)
            _grv_cube(draw, cx + fs * 17.6, wy - 3.6 + up, 3.1, GRV_CUBE_A, 10.0 + tw)

    def thrown():
        if ball is None:
            return
        x, y, k, turn = ball
        if p.ready:
            _grv_ball(draw, x, y, k, turn)
        elif d:
            comet(draw, x - d * 1.0, y, 0.0 if d > 0 else 180.0, 7.6, 1.4, GRV_SHOT, rim=GRV_SHOT_RIM)
            _grv_ball(draw, x, y, k, turn)
        elif r.back:
            comet(draw, x - fs * 0.3, y + 1.0, -90.0 + fs * 14.0, 6.6, 1.3, GRV_SHOT, rim=GRV_SHOT_RIM)
            _grv_ball(draw, x, y, k, turn)
        else:
            burst(draw, x, y, 7.4, GRV_SHOT[1], points=8, rot=22.0, fat=1.3, rim=GRV_SHOT_RIM, core=GRV_SHOT[2])
            _grv_ball(draw, x, y, k, turn)

    # --- behind the body ---
    if d:
        arm(-d)
    # --- legs and body ---
    rig_legs(r, draw, GRV_SUIT, GRV_TRIM)
    for side in ((-1, 1) if not d else (-d, d)):
        # a line of light under each sole: what holds the boots off the ground
        fx, fy = r.foot(side)
        x0, x1 = (fx - 2.4, fx + 2.4) if not d else (fx - d * 1.8, fx + d * 3.2)
        stroke(draw, [(x0, fy + 2.2), (x1, fy + 2.2)], 0.9, GRV_GLOW if r.near(side) else shade(GRV_GLOW, 0.6))
    rig_torso(r, draw, GRV_SUIT)
    # a lighter yoke across the shoulders, cut to a V; the glow runs along its edge to the core on
    # the chest (from behind, to the plate between the shoulder blades)
    shell = torso_shape(r)
    top = sy - 2.4
    vx, vy = cx + d * 1.6 + (ln if d else 0.0), sy + 4.4
    yoke = Poly([(cx - 9.6, top - 1.0), (cx + 9.6, top - 1.0), (cx + 9.6, sy + 0.8), (vx, vy), (cx - 9.6, sy + 0.8)])
    clipped(draw, shell, lambda l: yoke.draw(l, fill=GRV_TRIM))
    clipped(draw, shell, lambda l: stroke(l, [(cx - 9.6, sy + 0.8), (vx, vy), (cx + 9.6, sy + 0.8)], 1.3, GRV_GLOW))
    shell.draw(draw, fill=None, outline=ink(GRV_SUIT), width=1.0)
    swell = 0.3 * (t % 3) if not p.acting else 0.7
    if r.back:
        # (a black disc ringed in light, with a glint, was an eye in the middle of the back: a square
        # plate set on its corner, a face of one of the cubes, lit down its middle)
        glow(draw, vx, vy, 5.2 + swell, GRV_GLOW, 0.7)
        cel(draw, Poly([(vx, vy - 4.0), (vx + 3.6, vy), (vx, vy + 4.0), (vx - 3.6, vy)]), GRV_PLATE, sh=(0.8, 0.8), lw=0.8)
        cel(draw, Poly([(vx, vy - 2.2), (vx + 1.9, vy), (vx, vy + 2.2), (vx - 1.9, vy)]), GRV_GLOW, sh=None, lw=0.6)
        Ell(vx, vy, 0.8 + swell * 0.4, 0.8 + swell * 0.4).draw(draw, fill=(255, 255, 255))
    else:
        glow(draw, vx, vy, 3.6 + swell, GRV_GLOW, 0.7)
        cel(draw, Ell(vx, vy, 2.3, 2.3), GRV_GLOW, sh=None)
        Ell(vx, vy, 1.0 + swell * 0.4, 1.0 + swell * 0.4).draw(draw, fill=(255, 255, 255))
    rig_belt(r, draw, shade(GRV_SUIT, 1.6), buckle=GRV_GLOW)
    # --- arms, and a plate on each shoulder ---
    if d:
        arm(d)
        pauldron(r, draw, d, GRV_TRIM, trim=GRV_PLATE, size=0.9, tiers=1)
    else:
        for side in (-fs, fs):
            arm(side)
        for side in (-1, 1):
            pauldron(r, draw, side, GRV_TRIM, trim=GRV_PLATE, size=0.86, tiers=1, drop=1.0, out=1.5)
    # --- the head, and the hair drifting up off it ---
    wave = frame * math.pi / 2.0 if walk else 0.55 * p.t
    locks = _grv_locks(r, wave, 1.0 if not p.strike else 0.8, (1.4 * d if d else 0.0) if p.strike else 0.0)
    blob(draw, locks, GRV_HAIR, sh=(0.9, 0.6))
    rig_head(r, draw, GRV_SKIN, hair=GRV_HAIR, style=GRV_STYLE, eye_color=GRV_EYE, expression="open" if p.strike else "set",
             mood="sharp" if p.acting else "bright", blush=False, brows=p.acting, brow_color=(124, 98, 168))
    _grv_join(r, draw, locks)
    # --- in front of everything: the cubes, and the ball ---
    cubes()
    thrown()


# ===================================================================
# TESLA (63) -- wild white hair, goggles, a lab coat, twin coils on his back
#
# The inventor as his own experiment: two copper coil towers on a pack on
# his back, standing up past his head with an arc jumping between the steel
# balls at their tips, which is his silhouette from every side. A white lab
# coat belted in leather over a blue shirt, the pack's straps down its front,
# goggles pushed up on his forehead, and a lineman's rubber gauntlets in
# orange, which are how the hands are seen and why he is still alive. From
# behind the pack is the picture: its copper band, and a dial whose needle
# swings.
#
# He is never still (sprite_base, "Poses"): standing, the arc between the
# tips jumps about and spits, and the needle on the pack swings. His lightning
# is the game's, gold. He takes the charge first: head-on he grips a tower in
# each fist, the arc overhead doubled and his hair on end, and in profile
# draws a spark out between his two gloves ("ready"); then both gloves are
# thrown out together and the bolt forks from them, the towers gone dark with
# all of it spent ("strike").
# ===================================================================

TES_COAT = (244, 246, 250)
TES_COPPER = (222, 140, 82)
TES_SPARK = (130, 214, 255)         # the goggles' glass
TES_STEEL = (210, 214, 226)
TES_PACK = (110, 110, 126)
TES_BOLT = (255, 236, 110)          # his lightning, the game's gold (lightningBolt): the arc on the coils is the same
TES_BOLT_LINE = (212, 136, 18)
TES_BOLT_CORE = (255, 253, 226)
TES_GLOVE = (238, 128, 50)          # rubber gauntlets
TES_CUFF = (74, 72, 86)
TES_HAIR = (248, 248, 252)
TES_BELT = (104, 76, 60)
# his hair with a charge in it: every spike on end
TES_BRISTLE = dict(HAIR_STYLES["wild"], spikes=(8, 5.2))


def _tes_coil(draw, x, y0, y1, live=0.0):
    """One tower of the coil: copper windings from y0 up to y1 on a dark foot, a steel ball on
    top (in a halo of the charge, with `live`). Returns the ball's centre."""
    cel(draw, RRect(x - 2.6, y0 - 0.8, x + 2.6, y0 + 1.2, 0.6), TES_PACK, sh=None)
    turns = []
    y = y1 + 0.2
    while y < y0:
        turns.append((Poly([(x - 2.4, y + 0.9), (x + 2.4, y), (x + 2.4, y + 1.3), (x - 2.4, y + 2.2)]), shade(TES_COPPER, 1.6)))
        y += 2.6
    cel(draw, RRect(x - 1.8, y1, x + 1.8, y0, 0.6), TES_COPPER, sh=None, regions=turns)
    by = y1 - 1.9
    if live:
        glow(draw, x, by, 4.6, TES_BOLT, live)
    cel(draw, Ell(x, by, 2.7, 2.7), TES_STEEL, sh=(0.7, 0.7), hi=(0.5, 0.5))
    return (x, by)


def _tes_arc(draw, pts, w=0.85):
    """An arc of current: one width along its length (the kit's `bolt` tapers to a point)."""
    cel(draw, Limb(pts, w, cap0=True), TES_BOLT, sh=None, line_color=TES_BOLT_LINE, lw=0.6)
    stroke(draw, pts, w * 0.6, TES_BOLT_CORE)


def _tes_bolt(draw, a, b, kinks=4, amp=2.2, width=2.4, lead=1.0):
    """The bolt thrown: fat where it leaves his gloves, to a point, a white heart down most of it.
    Returns its corners, for a fork to leave one of them."""
    pts = zigzag(a, b, kinks, amp, lead)
    n = len(pts)
    cel(draw, Limb(pts, [width * (1.0 - 0.8 * i / (n - 1.0)) for i in range(n)], cap=False), TES_BOLT, sh=None,
        line_color=TES_BOLT_LINE, lw=0.5)
    stroke(draw, pts[:-1], 0.8, TES_BOLT_CORE)
    return pts


def draw_tesla(draw, ox, oy, direction, frame):
    r = rig(ox, oy, direction, frame, main=0)                   # he places his own arms
    p, d, cx = r.pose, r.d, r.cx
    walk = p.walking
    hx, hy, rx, ry = r.hx, r.head_cy, r.head_rx, r.head_ry
    sy, wy = r.sh_y, r.waist_y
    ln = r.lean * 0.8
    fs = d if d else (1 if r.back else -1)                      # his right hand: the near one in profile
    # how the arc between the tips is thrown about: by the stride walking, by the idle's step standing
    jag = (-1.6, 0.0, 1.6, 0.0)[frame] if walk else (0.0, 1.5, -1.2)[p.t]
    spit = (frame % 2 == 1) if walk else p.t == 2

    # --- where the gloves are (None: hanging) ---
    to = {-1: None, 1: None}
    if d:
        if p.ready:
            to[d], to[-d] = (cx + d * 10.0 + ln, sy - 0.6), (cx + d * 8.6 + ln, sy + 9.2)
        elif p.strike:
            to[d], to[-d] = (cx + d * 9.4 + ln, sy + 3.0), (cx + d * 8.0 + ln, sy + 5.8)
    elif p.ready:
        to[-1], to[1] = (cx - 15.0, sy - 6.6), (cx + 15.0, sy - 6.6)
    elif p.strike and r.back:
        to[-1], to[1] = (cx - 9.6, sy - 3.6), (cx + 9.6, sy - 3.6)
    elif p.strike:
        to[-1], to[1] = (cx - 3.8, wy - 1.4), (cx + 3.8, wy - 1.4)

    def arm(side):
        if to[side] is None:
            rig_arms(r, draw, TES_COAT, TES_GLOVE, sides=(side,), cuff=TES_CUFF, hand_r=2.5)
            return hand_at(r, side)
        return rig_arm_to(r, draw, side, to[side][0], to[side][1], TES_COAT, TES_GLOVE, cuff=TES_CUFF, hand_r=2.5)

    def apparatus():
        # the coil pack: two copper towers on a yoke, standing up past his head with an arc
        # jumping between their tips. Head-on it is behind him; from behind it is the whole
        # picture; in profile the towers stand behind his head, one hiding the other.
        y0, y1 = sy - 2.5, hy - 13.0
        live = 1.0 if p.ready else 0.0
        if d:
            tx = cx - d * 16.2
            cel(draw, Limb([(cx - d * 8.0, sy - 1.4), (tx, y0 + 0.4)], [1.3, 1.3]), TES_PACK, sh=None)
            (bx, by) = _tes_coil(draw, tx, y0, y1, live)
            px = cx - d * 6.8
            cel(draw, RRect(px - 3.0, sy - 3.0, px + 3.0, wy + 2.0, 1.2), TES_PACK, sh=(0.6, 0.6))
            cel(draw, RRect(px - 3.0, sy + 0.6, px + 3.0, sy + 3.0, 0.3), TES_COPPER, sh=None, lw=0.6)
            if p.strike:
                sparkle(draw, bx + d * 2.6, by - 3.0, 1.5, TES_BOLT, TES_BOLT_CORE)
            elif spit and walk:
                sparkle(draw, bx - d * 0.6, by - 4.2, 1.8, TES_BOLT, TES_BOLT_CORE)
                sparkle(draw, bx + d * 3.4, by - 1.6, 1.3, TES_BOLT, TES_BOLT_CORE)
            else:
                _tes_arc(draw, [(bx + d * 2.2, by - 1.4), (bx + d * 4.4, by - 5.2 + jag), (bx + d * 7.4, by - 3.6 - jag),
                                (bx + d * 10.4, by - 7.0)], 1.2 if p.ready else 0.85)
                if spit or p.ready:
                    sparkle(draw, bx - d * 0.4, by - 4.4, 1.9, TES_BOLT, TES_BOLT_CORE)
            return
        tips = []
        for s in (-1, 1):
            tx = cx + s * 16.0
            cel(draw, Limb([(cx + s * 4.0, sy - 1.0), (tx, y0 + 0.4)], [1.3, 1.3]), TES_PACK, sh=None)
            tips.append(_tes_coil(draw, tx, y0, y1, live))
        if r.back:
            cel(draw, RRect(cx - 5.4, sy - 2.6, cx + 5.4, wy + 2.2, 1.4), TES_PACK, sh=(0.8, 0.8))
            cel(draw, RRect(cx - 5.4, sy + 0.2, cx + 5.4, sy + 2.4, 0.3), TES_COPPER, sh=None, lw=0.6)
            # the dial: its needle swings as he stands, hard over with the charge, dropped when it is spent
            gx, gy = cx, wy - 0.4
            cel(draw, Ell(gx, gy, 2.5, 2.5), TES_STEEL, sh=None, line_color=ink(TES_PACK), lw=0.7)
            na = math.radians(-90.0 + (70.0 if p.ready else (-70.0 if p.strike else (-36.0, 0.0, 36.0)[p.t if not walk else frame % 3])))
            stroke(draw, [(gx, gy + 0.9), (gx + math.cos(na) * 2.0, gy + 0.9 + math.sin(na) * 2.0)], 0.6, (196, 50, 50))
        (x0, yb), (x1, _) = tips
        if p.strike:
            for (x, k) in ((x0, 1), (x1, -1)):
                sparkle(draw, x + k * 1.4, yb - 3.6, 1.4, TES_BOLT, TES_BOLT_CORE)
        elif spit and walk:
            k = 1 if frame == 1 else -1
            sparkle(draw, x0 + 1.0 * k, yb - 4.2, 1.8, TES_BOLT, TES_BOLT_CORE)
            sparkle(draw, x1 + 1.6 * k, yb - 3.8, 1.5, TES_BOLT, TES_BOLT_CORE)
        else:
            peak = yb - 6.0
            _tes_arc(draw, [(x0 + 2.2, yb - 1.4), (x0 + 6.0, peak + 2.0 + jag), (cx - 4.0, peak - jag), (cx + 3.0, peak + 1.4 + jag),
                            (x1 - 6.0, peak + 0.6 - jag), (x1 - 2.2, yb - 1.4)], 1.25 if p.ready else 0.85)
            if spit or p.ready:
                sparkle(draw, x0 - 0.6, yb - 4.4, 1.9, TES_BOLT, TES_BOLT_CORE)
                sparkle(draw, x1 + 0.8, yb - 4.0, 1.6, TES_BOLT, TES_BOLT_CORE)

    def body():
        rig_legs(r, draw, (70, 72, 88), (90, 70, 56))
        rig_robe(r, draw, TES_COAT, flare=2.4, split=True, hem=r.hip_y + 4.0)
        if not r.back:
            sx = cx + d * 1.8 + (ln if d else 0.0)
            cel(draw, Poly([(sx - 2.2, sy - 2.2), (sx + 2.2, sy - 2.2), (sx + 1.4, wy + 1.0), (sx - 1.4, wy + 1.0)]), (90, 120, 170), sh=None)
            if not d:
                # the pack's straps
                for s in (-1, 1):
                    cel(draw, Limb([(cx + s * 4.0, sy - 1.8), (cx + s * 4.8, wy + 1.6)], [0.75, 0.75], cap=False),
                        (136, 92, 64), sh=None, lw=0.5)
        # a leather belt over the coat, a copper buckle on it
        hw = 4.6 if d else r.hip_w - 0.2
        cel(draw, RRect(cx - hw, wy + 0.8, cx + hw, wy + 2.9, 0.5), TES_BELT, sh=(0.0, 0.6), lw=0.8)
        if not r.back:
            bx = cx + d * 3.4
            cel(draw, RRect(bx - 1.5, wy + 0.5, bx + 1.5, wy + 3.2, 0.5), TES_COPPER, sh=(0.4, 0.4), lw=0.7)

    def head():
        rig_head(r, draw, SKIN, hair=TES_HAIR, style=TES_BRISTLE if p.ready else "wild", eye_color=(80, 150, 220),
                 expression="open" if p.strike else "grin", hat=True, mood="sharp" if p.strike else "bright")
        if r.back:
            return
        # goggles up on the forehead, the lightning in their glass when there is any
        glass = TES_BOLT if p.acting else TES_SPARK
        stroke(draw, [(hx - rx - 0.4, hy - 4.6), (hx + rx + 0.4, hy - 4.6)] if not d else [(hx - d * 3.0, hy - 4.6), (hx + d * (rx + 0.4), hy - 4.8)],
               1.0, (70, 60, 60))
        for k in ((-3.0, 3.0) if not d else (d * 4.0,)):
            gx = hx + k + d * 1.4
            cel(draw, Ell(gx, hy - 5.0, 2.6, 2.2), TES_COPPER, sh=None)
            cel(draw, Ell(gx, hy - 5.0, 1.6, 1.3), glass, sh=None, line=False)
            Ell(gx - 0.5, hy - 5.5, 0.5, 0.5).draw(draw, fill=(255, 255, 255))

    def crackle(h):
        # the charge taken: a spark at a glove
        glow(draw, h[0], h[1], 4.2, TES_BOLT, 0.9)
        sparkle(draw, h[0], h[1] - 2.6, 2.4, TES_BOLT, TES_BOLT_CORE)

    # --- profile: the towers behind him, the far arm, the body, the near arm ---
    if d:
        apparatus()
        hf = arm(-d)
        body()
        hn = arm(d)
        head()
        if p.ready:
            # a spark drawn out between his two gloves
            a, c = (hn[0] + d * 2.0, hn[1] + 1.4), (hf[0] + d * 2.4, hf[1] - 1.2)
            _tes_arc(draw, [a, (a[0] + d * 3.4, a[1] + 1.6), (a[0] + d * 0.8, (a[1] + c[1]) / 2.0 - 0.4),
                            (c[0] + d * 3.2, c[1] - 2.2), c], 1.3)
            sparkle(draw, a[0] + d * 0.4, a[1] - 2.2, 2.2, TES_BOLT, TES_BOLT_CORE)
            sparkle(draw, c[0] + d * 0.6, c[1] + 2.0, 1.7, TES_BOLT, TES_BOLT_CORE)
        elif p.strike:
            a = (cx + d * 12.6, sy + 4.4)
            burst(draw, a[0], a[1], 4.6, TES_BOLT, points=6, fat=1.5, core=TES_BOLT_CORE, rim=TES_BOLT_LINE)
            pts = _tes_bolt(draw, a, (cx + d * 24.4, sy + 5.6), 3, 2.4, 2.7, -1.0)
            _tes_bolt(draw, pts[1], (cx + d * 21.6, sy - 2.4), 1, 1.0, 1.4)
        return
    # --- head-on: the towers behind everything; from behind, over everything ---
    if not r.back:
        apparatus()
    body()
    hands = None
    if not (r.back and p.ready):
        hands = (arm(-1), arm(1))
    if r.back and p.strike:
        # the bolt goes away up the screen: what shows of it is beyond his head, between the towers
        a = (hx + fs * 1.6, hy - ry - 1.0)
        burst(draw, a[0], a[1], 6.0, TES_BOLT, points=6, rot=-90.0, fat=1.5, core=TES_BOLT_CORE, rim=TES_BOLT_LINE)
        _tes_bolt(draw, (a[0], a[1] - 3.0), (hx + fs * 4.6, r.base_y - 57.6), 3, 1.8, 2.2)
    head()
    if r.back:
        apparatus()
        if p.ready:
            hands = (arm(-1), arm(1))
    if p.ready:
        for h in hands:
            crackle(h)
    elif p.strike and not r.back:
        # both gloves thrown out at the camera: a flash low in front of him, and the bolt forking down from it
        a = (cx, wy + 2.4)
        _tes_bolt(draw, a, (cx - 12.6, r.hip_y + 6.4), 3, 1.9, 2.5)
        _tes_bolt(draw, a, (cx + 11.6, r.hip_y + 2.6), 2, 1.6, 2.0, -1.0)
        burst(draw, a[0], a[1], 5.6, TES_BOLT, points=8, rot=22.0, fat=1.4, core=TES_BOLT_CORE, rim=TES_BOLT_LINE)
        for s in (-1, 1):
            rig_hand_at(r, draw, s, hands[(s + 1) // 2], TES_GLOVE, 2.5)


# ===================================================================
# NANOSWARM (64) -- a hex-headed machine made of its own swarm
#
# One clear mass and a few big motes: a head that is a hexagon of bright
# green shell, a dark visor across it whose two lights are its face, an
# aerial with a cell of light on its tip; a darker chest with three lit cells
# of the honeycomb on it, a hexagonal plate on each shoulder, and everything
# else of it loose: arms that are chains of cells ending in a fat one for a
# fist, no legs but a stream of cells running down to the ground, and five
# big cells adrift round it. Every part is a hexagon, and nobody else's is.
#
# It is never still (sprite_base, "Poses"): standing, it rises and sinks on
# its stream, the loose cells drift round their places and back, the fists
# bob, the lights on its chest take turns and it smiles at the top of the
# breath. Its shot is the game's nano bolt, a knot of nanites round a bright
# core, and the knot is made of itself: every loose cell and half of its
# other arm are drawn in to one fist, held back, the visor narrowed
# ("ready"); then that arm is shot out, stretched to a stream, with the knot
# at the end of it ("strike").
# ===================================================================

# Three greens and a line: the head's bright shell, a deeper one for the cells in between, and the
# glow of the eyes, the lit cells and half the swarm. Every part is lined in navy rather than in
# the shell's own dark teal, which is the space maps' deck to a shade: the bot had no edge there.
NANO_BODY = (52, 188, 150)
NANO_MID = (32, 140, 134)
NANO_DARK = (22, 46, 66)
NANO_GLOW = (160, 255, 214)
NANO_LINE = (20, 42, 84)
NANO_HULL = (26, 98, 118)           # the chest: a dark blue-green, so the head and the lit cells are what is bright
NANO_CORE = (222, 255, 240)         # a cell alight: the knot's heart, the chest's cell whose turn it is

# The cloud: where each loose nanite hangs about the bot (from its middle, on the ground), its
# size, which green it is and where on its little round it starts. Five, each big enough to be a
# hexagon at game size (the old ten were crumbs), and none of them before the face.
_NANO_CLOUD = ((-17.6, -37.0, 3.0, 2, 0.0), (17.8, -30.0, 2.7, 0, 4.0), (-19.4, -27.0, 2.1, 0, 2.2), (18.6, -4.4, 2.4, 2, 5.2),
               (-17.8, -4.6, 2.0, 0, 3.2))


def _hexagon(draw, x, y, rad, color, line=True, rot=30.0):
    pts = [(x + rad * math.cos(math.radians(a + rot)), y + rad * math.sin(math.radians(a + rot))) for a in range(0, 360, 60)]
    cel(draw, Poly(pts), color, sh=(0.5, 0.5) if rad >= 1.9 else None, line=line, line_color=NANO_LINE, lw=0.6)


def _nano_cells(draw, x, y, rad, color, lit_one=None):
    """Three cells of the honeycomb, one over two: the bot's emblem, lit on its chest (`lit_one`
    the brightest of them just now) and dark on the back of its head."""
    for i, (u, v) in enumerate(((0.0, -0.75), (-0.866, 0.75), (0.866, 0.75))):
        _hexagon(draw, x + u * rad, y + v * rad, rad, NANO_CORE if lit_one == i else color)


def _nano_chain(draw, a, b, cells):
    """An arm, or a stream: cells set out from `a` to `b`, each (how far along, its size, its
    green, and how far off to one side of the line: a cell shaken loose)."""
    ln = math.hypot(b[0] - a[0], b[1] - a[1]) or 1.0
    nx, ny = -(b[1] - a[1]) / ln, (b[0] - a[0]) / ln
    for cell in cells:
        t, rad, tone = cell[:3]
        off = cell[3] if len(cell) > 3 else 0.0
        _hexagon(draw, a[0] + (b[0] - a[0]) * t + nx * off, a[1] + (b[1] - a[1]) * t + ny * off, rad, tone)


def _nano_knot(draw, x, y, k=1.0, lit_one=None):
    """The swarm drawn in to one knot, which is the game's nano bolt, a cloud of nanites round a
    bright core: one big cell, the three cells of the emblem alight in it. (A small core with
    three cells round it was a flower with a pale heart, and seven cells in a ring a daisy: one
    outline, and what is inside it lit.)"""
    glow(draw, x, y, 7.0 * k, NANO_GLOW, 0.6)
    pts = [(x + 5.2 * k * math.cos(math.radians(a + 30.0)), y + 5.2 * k * math.sin(math.radians(a + 30.0))) for a in range(0, 360, 60)]
    cel(draw, Poly(pts), NANO_BODY, sh=(0.9, 0.8), hi=(0.6, 0.6), line_color=NANO_LINE, lw=0.9)
    _nano_cells(draw, x, y + 0.3 * k, 2.2 * k, NANO_GLOW, lit_one)


def _nano_face(draw, x, y, w, d, mood):
    """The visor's two lights. "calm": round-cornered bars; "happy": ^ ^; "aim": narrowed to
    slits; "fire": slanted, the inner ends low. In profile the narrow one is the far one, toward
    where it looks (the shared `visor_eyes` narrows the near one, which turns the head away)."""
    for s in ((-1, 1) if not d else (d, -d)):
        k = 1.0 if not d or s == -d else 0.62
        ex = x + s * w * (1.0 if not d else 0.8)
        if mood == "happy":
            stroke(draw, [(ex - 1.7 * k, y + 0.7), (ex, y - 0.9), (ex + 1.7 * k, y + 0.7)], 0.9, NANO_GLOW)
        elif mood == "aim":
            cel(draw, RRect(ex - 1.9 * k, y - 0.4, ex + 1.9 * k, y + 1.1, 0.5), NANO_GLOW, sh=None, line=False)
        elif mood == "fire":
            out_x, in_x = ex + s * 1.9 * k, ex - s * 1.9 * k
            Poly([(out_x, y - 2.0), (in_x, y - 0.2), (in_x, y + 1.5), (out_x, y - 0.2)]).draw(draw, fill=NANO_GLOW)
        else:
            cel(draw, RRect(ex - 1.6 * k, y - 1.4, ex + 1.6 * k, y + 1.4, 0.8), NANO_GLOW, sh=None, line=False)
            Ell(ex - 0.4 * k, y - 0.4, 0.5, 0.5).draw(draw, fill=(255, 255, 255))


def draw_nanoswarm(draw, ox, oy, direction, frame):
    p = pose()                                      # it lays itself out, every column
    d, back = _dir(direction)
    walk = p.walking
    ground = oy + 54
    cx = ox + 32
    fs = d if d else (1 if back else -1)            # the arm it strikes with: its right, the near one in profile
    # how it is carried: up and down on its stream as it goes and as it breathes, sunk and leaning
    # back with the knot gathered, thrown after it as it goes
    lift = (0.0, 1.0, 2.0, 1.0)[frame] if walk else (1.2 * p.breath if p.idle else (-1.0 if p.ready else (0.6 if d else -0.6)))
    lean, shove = (-1.2 * d, -1.4 * d) if p.ready else ((1.6 * d, 2.4 * d) if p.strike else (0.0, 0.0))
    base = ground - lift
    bx = cx + shove
    wave = (0.0, 1.0, 0.0, -1.0)[frame] if walk else (0.0, 0.6, 1.2)[p.t]
    tones = (NANO_BODY, NANO_MID, NANO_GLOW)
    turn = frame if walk else p.t
    mood = "fire" if p.strike else ("aim" if p.ready else ("happy" if (frame % 2 == 1 if walk else p.t == 2) else "calm"))
    hx, hy = bx + d * 2.2 + lean * 1.4, base - 33.4

    # --- the cloud: each loose cell goes round a little circle of its own as it walks, and a part
    # of the way round and back as it stands; all of them keep the one way up, as tiles of the same
    # honeycomb (tumbling, a hexagon this small is a ball). Gone into the knot in an attack
    if not p.acting:
        for (u, v, k, tone, at) in _NANO_CLOUD:
            a = at + (frame * math.pi / 2.0 if walk else p.t * 0.8)
            rad = 1.8 if walk else 1.3
            _hexagon(draw, cx + (u * d if d else u) + math.cos(a) * rad, ground + v + math.sin(a) * rad, k, tones[tone])

    # --- no legs: the core floats, and under it the body comes apart into cells, a row of three
    # that rides with it and two on the ground that do not, so the stream stretches as it bobs
    sw = 3.9 if d else 4.6
    for i, (u, v, k, y0) in enumerate(((-1.0, -5.5, 2.3, base), (1.0, -5.5, 2.3, base), (0.0, -5.0, 2.5, base),
                                       (-0.55, -1.9, 1.7, ground), (0.55, -1.7, 1.6, ground))):
        _hexagon(draw, (bx if y0 == base else cx + shove * 0.4) + u * sw - d * 0.8 + ((i + turn) % 2 - 0.5) * 0.7, y0 + v, k,
                 tones[(i + turn) % 3])
    # --- the chest: a dark hull, the three lit cells on it (from behind, the hatch the swarm comes out of)
    bw = 7.0 if d else 8.8
    body = Poly([(bx - bw + lean, base - 22.0), (bx + bw + lean, base - 22.0), (bx + bw + 1.0 + lean * 0.5, base - 15.4),
                 (bx + bw * 0.62, base - 8.6), (bx - bw * 0.62, base - 8.6), (bx - bw - 1.0 + lean * 0.5, base - 15.4)])
    cel(draw, body, NANO_HULL, sh=(1.2, 1.0), hi=(0.6, 0.6), line_color=NANO_LINE)
    if back:
        _hexagon(draw, bx, base - 15.6, 3.3, NANO_MID)
        _hexagon(draw, bx, base - 15.6, 1.7, NANO_GLOW if not p.strike else NANO_CORE)
    elif not d:
        # (in profile the arm hangs across the chest: the cells under it were one heap with it)
        _nano_cells(draw, bx, base - 15.4, 2.8, NANO_MID if p.strike else NANO_GLOW, None if walk or p.acting else turn % 3)

    # --- the arms: a plate on the shoulder, a chain of cells, a fat one for the fist. In an attack
    # the striking arm is the knot's and the other is half gone into it
    def plate(side, k=1.0):
        if d:
            at = (bx + d * 1.0 + lean, base - 19.6)
        else:
            at = (bx + side * 11.4, base - 20.4)
        _hexagon(draw, at[0], at[1], (3.2 if d else 3.5) * k, NANO_BODY)
        return at

    knot = None
    for side in ((-fs, fs) if not d else (d,)):
        strikes = side == fs
        bob = wave * (1 if side > 0 else -1)
        if d:
            sh = (bx + d * 1.0 + lean, base - 19.6)
            hand = (bx + d * 9.6, base - 12.0 + bob * 1.2)
        else:
            sh = (bx + side * 11.4, base - 20.4)
            hand = (bx + side * 15.4, base - 11.4 + bob * 1.4)
        cells = ((0.6, 2.3, NANO_BODY), (1.0, 2.9, NANO_GLOW))
        if p.ready and strikes:
            hand = (cx - d * 15.4, base - 22.4) if d else (cx + fs * 18.0, base - 30.0)
            cells = ((0.4, 2.2, NANO_BODY),)
            knot = (hand[0], hand[1], 1.0, None)
        elif p.strike and strikes:
            if d:
                hand = (cx + d * 19.4, base - 17.4)
                cells = ((0.3, 2.4, NANO_BODY), (0.52, 1.9, NANO_MID), (0.62, 1.4, NANO_GLOW, -3.6), (0.4, 1.2, NANO_GLOW, 3.4))
                knot = (hand[0], hand[1], 1.02, 0)
            elif back:
                hand = (hx + fs * 17.6, base - 37.0)
                cells = ((0.34, 2.3, NANO_BODY), (0.62, 1.9, NANO_MID), (0.66, 1.3, NANO_GLOW, -3.4))
                knot = (hand[0], hand[1], 0.85, 0)
            else:
                hand = (cx + fs * 12.6, base - 8.6)
                cells = ((0.4, 2.4, NANO_BODY),)
                knot = (hand[0], hand[1], 1.22, 0)
        elif p.ready:
            cells = ((0.6, 1.8, NANO_MID),)             # the other arm: most of it has gone across
        elif p.strike:
            hand = (bx - fs * 18.4, base - 23.4) if not d else hand
            cells = ((0.5, 2.0, NANO_MID), (1.0, 1.7, NANO_BODY))
        _nano_chain(draw, sh, hand, cells)
        plate(side)

    # --- the head: a rounded hex with a big visor, an aerial with a lit cell on it ---
    cel(draw, Limb([(hx - d * 2.2, hy - 9.4), (hx - d * 3.2, hy - 14.2)], [0.95, 0.8]), NANO_DARK, sh=None, line_color=NANO_LINE, lw=0.6)
    swell = (0.35 if turn % 3 == 2 else 0.0) if not p.acting else 0.6
    if p.acting:
        glow(draw, hx - d * 3.2, hy - 15.2, 4.2, NANO_GLOW, 0.8)
    _hexagon(draw, hx - d * 3.2, hy - 15.2, 2.3 + swell, NANO_GLOW)
    head = Poly([(hx + 11.4 * math.cos(math.radians(a)), hy + 10.4 * math.sin(math.radians(a))) for a in range(0, 360, 60)])
    cel(draw, head, NANO_BODY, sh=(1.2, 1.0), hi=(0.8, 0.8), line_color=NANO_LINE)
    if back:
        _nano_cells(draw, hx, hy + 0.2, 3.0, NANO_MID)
    else:
        vx = hx + d * 3.2
        vw = 7.0 if not d else 4.8
        cel(draw, RRect(vx - vw, hy - 2.9, vx + vw, hy + 3.7, 2.6), NANO_DARK, sh=None, line_color=NANO_LINE)
        _nano_face(draw, vx, hy + 0.4, 3.5, d, mood)
    # --- in front of everything: the knot ---
    if knot is not None:
        x, y, k, hot = knot
        if p.strike and not d and not back:
            burst(draw, x, y, 9.0, NANO_GLOW, points=8, rot=22.0, fat=1.3, rim=(18, 104, 112))
        _nano_knot(draw, x, y, k, hot)


# ===================================================================
# VOIDWALKER (65) -- a piece of the night sky walking about, a void lance
#
# A figure cut out of space: a dark body with stars in it, every part edged
# in a rim of violet light, two slanted eyes of magenta and a crown of void
# flame burning to a white-hot heart. A cloak frayed into the dark at its hem
# with a band of nebula across it, a mantle of that nebula on the shoulders
# clasped with a burning stone (on its back, a ring of light: an eclipse),
# and the lance, taller than its bearer, a long crystal blade lit from
# within on a violet shaft.
#
# It is never still (sprite_base, "Poses"): it hangs a little over the
# ground, its stars come out and go in by turns, the flame leans and the hem
# stirs, the blade's light swells. Its shot is the game's void bolt, a ball
# of the same dark it is made of in a rim of magenta, and it is made on the
# lance: drawn back in both hands with the ball swelling on its point
# ("ready"), then thrust, the ball going from the point on a tail of violet
# ("strike").
# ===================================================================

# A dark body is what it is: the engine shows these darks as darks. What parts it into planes
# is the violet line every part is edged in (the cloak always was; now the head and arms too),
# a nebula band a step lighter across the cloak, and stars big enough to be there at 77px.
VOID_BODY = (36, 24, 58)
VOID_DEEP = (24, 15, 42)
VOID_NEB = (70, 38, 118)
VOID_EDGE = (110, 60, 170)
VOID_RIM = VOID_EDGE
VOID_GLOW = (236, 90, 255)
VOID_HOT = (255, 228, 255)
VOID_HAND = (156, 100, 222)         # hands and the mantle's edge: a step lighter than the rim, so a grip is seen
VOID_PIT = (12, 6, 24)              # the heart of the ball: blacker than the body
VOID_SHOT = ((70, 38, 118), (110, 60, 170), (164, 104, 232))     # its tail: violet, as the game's void bolt trails (in the blade's magenta the ball was a knob on the lance's end)
VOID_SHOT_RIM = (40, 20, 76)


def _void_star(draw, x, y, big, on):
    """One star: a four-point twinkle when `big`, a dot otherwise; `on` is its bright frame."""
    if big:
        sparkle(draw, x, y, 2.6 if on else 2.0, (255, 255, 255))
    else:
        rad = 1.0 if on else 0.8
        Ell(x, y, rad, rad).draw(draw, fill=(255, 255, 255) if on else (212, 196, 255))


def _void_arm(r, draw, side, to=None, reach=0.0, lift=0.0, out=0.0):
    """An arm as dark as the cloak, lined in the rim of light (rig_arms would ink it in a
    near-black and lose it against the body), hanging or to a point. Returns where the hand goes."""
    s, e, w, h = arm_pts(r, side, reach, lift, out) if to is None else arm_to(r, side, to[0], to[1])
    cel(draw, Limb([s, e, w], [2.3, 2.1, 1.9]), VOID_BODY if r.near(side) else VOID_DEEP, sh=(0.8, 0.4), tone=VOID_DEEP,
        line_color=VOID_RIM)
    return h


def _void_hand(r, draw, side, at):
    cel(draw, Ell(at[0], at[1], 2.2, 2.2), VOID_HAND if r.near(side) else shade(VOID_HAND, 0.6), sh=(0.6, 0.6))


def _void_lance(draw, x0, y0, x1, y1, k=1.0, hot=0.0):
    """The void lance: a shaft from its butt at (x0, y0) to the foot of its head at (x1, y1), and
    the head beyond, a long crystal blade lit from within (`hot`: how bright the light round it).
    Says where its point is."""
    ln = math.hypot(x1 - x0, y1 - y0) or 1.0
    ax, ay = (x1 - x0) / ln, (y1 - y0) / ln
    ang = math.degrees(math.atan2(ay, ax))
    cel(draw, Limb([(x0, y0), (x1, y1)], [1.05, 1.05]), VOID_EDGE, sh=None, lw=0.7)
    cel(draw, Ell(x0, y0, 1.5, 1.5), VOID_HAND, sh=None, lw=0.6)
    length, wid = 9.0 * k, 3.0 * k
    if hot:
        glow(draw, x1 + ax * length * 0.5, y1 + ay * length * 0.5, 5.4 * k, VOID_GLOW, hot)
    leaf = [(0.0, -wid * 0.55), (length * 0.45, -wid), (length, 0.0), (length * 0.45, wid), (0.0, wid * 0.55)]
    cel(draw, Poly(xform(leaf, x1, y1, ang)), VOID_GLOW, sh=None,
        regions=[(Poly(xform([(0.0, 0.0), (length, 0.0), (length * 0.45, wid), (0.0, wid * 0.55)], x1, y1, ang)), shade(VOID_GLOW, 0.9))])
    cel(draw, Poly(xform([(-1.5, -1.5), (0.3, -1.5), (0.3, 1.5), (-1.5, 1.5)], x1, y1, ang)), VOID_HOT, sh=None, lw=0.6)
    stroke(draw, [(x1 + ax * 1.8 * k, y1 + ay * 1.8 * k), (x1 + ax * length * 0.62, y1 + ay * length * 0.62)], 1.0, VOID_HOT)
    return (x1 + ax * length, y1 + ay * length)


def _void_orb(draw, x, y, rad, halo=1.0):
    """The void bolt: a ball of the dark the Voidwalker is made of, blacker at its heart, in a rim
    of magenta light, a star or two in it (a glint on it instead, and it was an eye)."""
    if halo:
        glow(draw, x, y, rad + 2.8, VOID_GLOW, halo)
    cel(draw, Ell(x, y, rad + 0.9, rad + 0.9), VOID_GLOW, sh=None, lw=0.5)
    Ell(x, y, rad, rad).draw(draw, fill=VOID_DEEP)
    Ell(x + rad * 0.12, y + rad * 0.1, rad * 0.62, rad * 0.62).draw(draw, fill=VOID_PIT)
    if rad >= 2.4:
        sparkle(draw, x + rad * 0.34, y - rad * 0.3, 1.5, (255, 255, 255))
        Ell(x - rad * 0.44, y + rad * 0.36, 0.5, 0.5).draw(draw, fill=(212, 196, 255))


def draw_voidwalker(draw, ox, oy, direction, frame):
    p = pose()
    walk = p.walking
    # how far over the ground it hangs (its flame stands as tall as the frame: the breath lifts
    # its head, not all of it)
    hang = (1.0, 2.0, 2.0, 1.0)[frame] if walk else (1.6 if p.ready else (0.4 if p.strike else 1.0))
    r = rig(ox, oy, direction, frame, bob=-hang, step=0, main=0)        # no stride under a cloak; arms placed by hand
    d = r.d
    hs = _hold_side(r)
    cx, base = r.cx, r.base_y
    sy, wy = r.sh_y, r.waist_y
    ln = r.lean * 0.8
    t = frame if walk else p.t
    wave = (0.0, 1.0, 0.0, -1.0)[frame] if walk else ((0.0, 0.5, 1.0)[p.t] if not p.acting else (-0.8 if p.ready else 1.6))
    top = sy - 2.4
    w = r.sh_w
    hx, hy, rx, ry = r.hx, r.head_cy, r.head_rx, r.head_ry

    def on(i):
        return p.acting or (i + t) % 2 == 0       # the stars come out by turns; all of them in a fight

    # --- the lance (butt, foot of its head), the hand that grips it and the other, and the ball ---
    grip = other = orb = None
    blade_k, hot = 1.0, 0.45 + 0.2 * (t % 3) if not p.acting else 1.0
    if d:
        if p.ready:
            grip = (cx - d * 7.0 + ln, sy + 6.0)
            ux, uy = d * math.cos(math.radians(14.0)), -math.sin(math.radians(14.0))
            butt, foot = (grip[0] - ux * 11.0, grip[1] - uy * 11.0), (grip[0] + ux * 9.0, grip[1] + uy * 9.0)
            other = (grip[0] + ux * 6.0, grip[1] + uy * 6.0)
            orb = (foot[0] + ux * 9.6, foot[1] + uy * 9.6 - 0.3, 2.1)
        elif p.strike:
            grip = (cx + d * 3.0 + ln, sy + 4.4)
            ux, uy = d * math.cos(math.radians(3.0)), math.sin(math.radians(3.0))
            butt, foot = (grip[0] - ux * 15.0, grip[1] - uy * 15.0), (grip[0] + ux * 1.2, grip[1] + uy * 1.2)
            other = (grip[0] - ux * 5.0, grip[1] - uy * 5.0)
            orb = (cx + d * 21.0, grip[1] + 0.9, 2.8)
        else:
            grip = hand_at(r, d, 0.9)
            ux, uy = d * math.cos(math.radians(40.0)), -math.sin(math.radians(40.0))
            butt, foot = (grip[0] - ux * 11.0, grip[1] - uy * 11.0), (grip[0] + ux * 13.0, grip[1] + uy * 13.0)
    elif p.ready:
        # lifted off the ground and its head tipped in, the ball swelling on the point; the other hand raised to it
        grip = (cx + hs * (w + 7.2), sy + 3.6)
        butt, foot = (grip[0] + hs * 0.6, base - 6.0), (grip[0] - hs * 0.6, hy - 7.6)
        other = (cx - hs * (w + 5.6), sy - 1.6)
        orb = (foot[0] - hs * 0.4, foot[1] - 10.6, 3.2)
    elif p.strike and r.back:
        # thrust away up the screen: its point beside the head, its butt come down toward us
        grip = (cx + hs * 9.2, sy + 2.0)
        butt, foot = (cx + hs * 6.2, wy + 6.4), (cx + hs * 13.2, hy - 2.6)
        other = (cx + hs * 7.6, wy + 2.0)
        blade_k = 0.82
        orb = (cx + hs * 15.8, hy - 17.0, 2.5)
    elif p.strike:
        # thrust at the camera, which is down the screen: from behind its head down past its hip, the
        # ball off the point beside the hem (in front of the cloak, dark on dark, it was nothing)
        grip = (cx + hs * 6.4, sy + 2.6)
        butt, foot = (cx + hs * 2.6, sy - 4.0), (cx + hs * 7.6, sy + 4.6)
        other = (cx + hs * 4.4, sy - 0.8)
        orb = (cx + hs * 14.4, base - 4.6, 3.4)
    else:
        grip = hand_at(r, hs, 0.0, 3.0, 5.4)
        tilt = hs * 0.09
        y0, y1 = base - 0.8, hy - 9.5
        butt, foot = (grip[0] + tilt * (grip[1] - y0), y0), (grip[0] + tilt * (grip[1] - y1), y1)

    # --- a cloak of void, frayed into the dark below; walking, it trails behind ---
    if d:
        cloak = Poly([(cx - d * 3.4 + ln, top), (cx + d * 3.0 + ln, top), (cx + d * 5.4 + ln * 0.5, r.hip_y - 1.0),
                      (cx + d * (4.4 + wave * 0.5), base - 1.2), (cx + d * 1.2, base - 4.4),
                      (cx - d * (2.4 - wave * 0.8), base - 0.6), (cx - d * 5.4, base - 4.6),
                      (cx - d * (10.0 - wave * 1.2), base - 1.6), (cx - d * 7.6, r.hip_y + 0.6),
                      (cx - d * 5.4 + ln, sy + 1.6)])
        neb = Limb([(cx - d * 8.5, base - 4.5), (cx - d * 4.5, base - 8.0), (cx - d * 0.5, base - 11.5), (cx + d * 3.0, base - 15.0),
                    (cx + d * 6.0, base - 19.0)], [0.2, 2.0, 2.8, 2.0, 0.2], cap=False)
        stars = ((-3.6, 7.5, True), (-5.8, 14.2, False), (3.0, 14.0, False))
    else:
        cloak = Poly([(cx - w + 1.8, top), (cx + w - 1.8, top), (cx + w, sy + 0.6),
                      (cx + w + 4.8, base - 1.0 + wave * 0.6), (cx + 7.6, base - 4.6), (cx + 4.4 + wave * 0.6, base - 1.4),
                      (cx + 2.0, base - 5.0), (cx + wave * 0.5, base - 0.4), (cx - 2.0, base - 5.0),
                      (cx - 4.4 + wave * 0.6, base - 1.4), (cx - 7.6, base - 4.6), (cx - w - 4.8, base - 1.0 - wave * 0.6),
                      (cx - w, sy + 0.6)])
        k = -1 if r.back else 1      # the same band, seen from the other side
        neb = Limb([(cx - k * 10.0, base - 4.0), (cx - k * 5.5, base - 7.5), (cx - k * 0.5, base - 11.0), (cx + k * 4.0, base - 15.0),
                    (cx + k * 8.0, base - 20.0)], [0.2, 2.2, 3.2, 2.2, 0.2], cap=False)
        stars = ((-3.4 * k, 8.4, True), (5.2 * k, 12.6, True), (-6.4 * k, 13.4, False), (0.6 * k, 13.6, False))

    def mantle():
        # the nebula on its shoulders, edged in light: a clasp that burns at the throat, a ring of light on the back
        if d:
            m = [(cx - d * 3.8 + ln, sy - 2.3), (cx + d * 3.2 + ln, sy - 2.1), (cx + d * 6.0 + ln, sy + 2.6),
                 (cx + d * 0.8 + ln, sy + 4.6), (cx - d * 6.4 + ln, sy + 2.8)]
        else:
            m = [(cx - w + 1.2, sy - 2.6), (cx + w - 1.2, sy - 2.6), (cx + w + 3.0, sy + 2.6), (cx + 3.4, sy + 3.8),
                 (cx, sy + (7.4 if r.back else 2.6)), (cx - 3.4, sy + 3.8), (cx - w - 3.0, sy + 2.6)]
        cel(draw, Poly(m), VOID_NEB, sh=(1.0, 0.8), tone=shade(VOID_NEB, 0.8), line_color=VOID_RIM)
        stroke(draw, m[2:], 0.9, VOID_HAND)
        if r.back:
            ring = draw.sub()
            Ell(cx, sy + 2.2, 2.5, 2.5).draw(ring, fill=None, outline=VOID_GLOW, width=1.0)
            draw.merge(ring)
            Ell(cx + 1.7, sy + 0.6, 0.9, 0.9).draw(draw, fill=VOID_HOT)
        else:
            gx = cx + d * 3.6 + (ln if d else 0.0)
            glow(draw, gx, sy + 1.4, 3.0 + 0.3 * (t % 3), VOID_GLOW, 0.7)
            gem(draw, gx, sy + 1.4, 1.7, VOID_GLOW)

    # --- the body ---
    if d:
        far = _void_arm(r, draw, -d, other)
    cel(draw, cloak, VOID_BODY, sh=(1.8, 1.0), tone=VOID_DEEP, regions=[(neb, VOID_NEB)], line_color=VOID_RIM)
    for i, (u, v, big) in enumerate(stars):
        _void_star(draw, cx + (u * d if d else u), sy + v, big, on(i))
    mantle()
    if d:
        near = _void_arm(r, draw, d, grip)
    else:
        far = _void_arm(r, draw, -hs, other)
        near = _void_arm(r, draw, hs, grip)
    down = p.strike and r.front                 # the lance's butt is behind the head: it goes on first
    if down:
        _void_lance(draw, butt[0], butt[1], foot[0], foot[1], blade_k, hot)
    # --- the head: a dark world with a rim of light ---
    cel(draw, Ell(hx, hy, rx, ry), VOID_BODY, sh=(1.4, 1.2), tone=VOID_DEEP, line_color=VOID_RIM)
    if r.back:
        hstars = ((-4.6, 0.6, True), (6.0, 5.6, True), (5.6, -3.6, False), (-7.4, 6.4, False), (0.4, 8.2, False))
    elif d:
        hstars = ((-6.6 * d, -1.6, True), (-8.4 * d, 4.8, False), (-2.4 * d, 7.8, False))
    else:
        hstars = ((8.2, -3.2, True), (-8.6, -2.2, False), (-6.6, 7.0, False), (3.2, 8.4, False))
    for i, (u, v, big) in enumerate(hstars):
        _void_star(draw, hx + u, hy + v, big, on(i + 1))
    if not r.back:
        e1, e2, ey, _, _ = face_anchor(r)
        wide = 1.18 if p.strike else 1.0
        for side, ex in (((-1, e1), (1, e2)) if not d else ((-d, e1), (d, e2))):
            k = (1.0 if not d or side == -d else 0.62) * wide
            if p.acting:
                glow(draw, ex, ey, 3.6 * k, VOID_GLOW, 0.6)
            Poly([(ex - side * 3.0 * k, ey + 1.0), (ex - side * 0.8 * k, ey - 1.9 * wide), (ex + side * 2.9 * k, ey - 2.3 * wide),
                  (ex + side * 2.1 * k, ey + 1.8), (ex - side * 1.0 * k, ey + 2.6)]).draw(draw, fill=VOID_GLOW)
            Ell(ex + side * 0.2 * k, ey + 0.1, 1.1 * k, 0.9).draw(draw, fill=VOID_HOT)
    # a crown of void flame: violet, burning to a white-hot core; it leans as the figure moves and flickers as it stands
    flame(draw, hx - d * 1.4, hy - ry + 4.0, 19.0, 15.0 + (0.3 * (t % 3) if not walk else 0.0), (VOID_EDGE, VOID_GLOW, VOID_HOT),
          sway=wave * 1.2 - d * 2.4)
    # --- in front: the lance, the hands on it, the ball ---
    if not down:
        _void_lance(draw, butt[0], butt[1], foot[0], foot[1], blade_k, hot)
    if other is not None:
        _void_hand(r, draw, -hs if not d else -d, far)
    elif not d:
        _void_hand(r, draw, -hs, far)
    _void_hand(r, draw, hs if not d else d, near)
    if orb is not None:
        x, y, rad = orb
        if p.ready:
            _void_orb(draw, x, y, rad)
        elif d:
            comet(draw, x - d * 1.6, y, 0.0 if d > 0 else 180.0, 3.2, 1.7, VOID_SHOT, rim=VOID_SHOT_RIM)
            _void_orb(draw, x, y, rad)
        elif r.back:
            comet(draw, x - hs * 0.3, y + 1.4, -90.0 + hs * 10.0, 5.6, 1.6, VOID_SHOT, rim=VOID_SHOT_RIM)
            _void_orb(draw, x, y, rad, 0.7)
        else:
            burst(draw, x, y, 6.6, VOID_GLOW, points=8, rot=22.0, fat=1.3, rim=VOID_SHOT_RIM, core=VOID_HOT)
            _void_orb(draw, x, y, rad)


# ===================================================================
# PHOTON (66) -- a being of light, and the prism that splits it
#
# Light, told the way a prism tells it: white above, the glass, the colours
# below. A sunburst of rays behind a head of radiant gold hair, which is the
# silhouette; a white tunic with a collar and shoulder plates of deep gold,
# belted in gold with a little prism for a buckle, and under the buckle the
# tunic's skirt is the spectrum fanned out from it, red on the right hand
# round to violet on the left (so each colour stays on its own side as the
# figure turns); gold bracers and boots; and the great prism of glass that
# floats over the head.
#
# Never still (sprite_base, "Poses"): standing, the figure hangs a little
# over the ground, the rays behind the head lengthen and shorten by turns,
# the prism bobs and a glint crosses it, and three sparks of colour beside
# the body twinkle. The shot is the game's prismatic bolt, cream with a red
# and a blue fringe, and it is made by the prism: the right hand is put out
# and the prism comes down before its palm, filling with light, the rays
# drawn in ("ready"); then the light goes through it and leaves as the bolt,
# split at its edges, every ray thrown out long ("strike").
# ===================================================================

PHO_BODY = (255, 246, 196)
PHO_GOLD = (255, 214, 96)
PHO_RAY = (255, 238, 150)
PHO_RAY_EDGE = (244, 160, 44)
PHO_GLASS = (226, 248, 255)
PRISM = ((255, 110, 120), (255, 200, 90), (120, 230, 140), (110, 180, 255), (190, 130, 255))
# hair as radiant as it was, a little lower on top: the prism floats over it
PHO_HAIR = dict(vol=1.0, fringe=((-0.74, 4.2), (-0.3, 5.3), (0.12, 4.6), (0.54, 5.3), (0.88, 3.4)),
                sweep=0.6, side=2.4, back=6.0, spikes=(7, 1.6))
PHO_WHITE = (255, 253, 244)         # the tunic: white, where the old one was the hair's own yellow a shade paler
PHO_SHADE = (208, 214, 242)         # its shadow: cool, so the white reads as white beside the gold
PHO_PLATE = (244, 176, 52)          # collar, shoulders, bracers, belt, boots: a deeper gold than the hair
PHO_PALE = (255, 240, 176)          # the plates' rim
PHO_SKIN = (255, 250, 232)
PHO_SHOT = ((255, 196, 84), (255, 236, 150), (255, 255, 244))        # the bolt: the game's cream-gold, white at its heart
PHO_SHOT_RIM = (204, 122, 22)
PHO_RED = ((232, 56, 84), (255, 110, 120), (255, 176, 176))          # and its two fringes
PHO_BLUE = ((58, 108, 238), (110, 170, 255), (184, 216, 255))
PHO_RING = (255, 252, 236)          # the corona: a disc of white light between the hair and the rays
PHO_RAY_DEEP = (250, 170, 46)       # the rays: a deeper, warmer gold than the hair, so they are a shape of their own
PHO_RAY_LINE = (206, 116, 26)


def _pho_halo(r, draw, t, grow=1.0, over=False):
    """The sunburst behind the head: a disc of white light (the corona) with twelve rays of a
    deeper gold than the hair standing out of it, the long ones and the short changing places as
    `t` goes. The white disc is what keeps the hair and the rays two shapes: gold on gold they
    were one ball. In profile the disc is turned with the head (narrower, set back behind it), the
    rays that would cross the face left short; from behind it is nearer us than the head, so
    `over` draws its rim over the hair as a ring. The gap at the top is where the prism floats.
    `grow` draws the rays in or throws them out."""
    d = r.d
    if d:
        ox, oy, crx, cry = r.hx - d * 5.0, r.head_cy - 0.8, 10.6, 17.0
    else:
        ox, oy, crx, cry = r.hx, r.head_cy - 0.8, 17.2, 16.6
    kx = crx / cry
    if not over:
        pts = []
        for i in range(12):
            a = 15.0 + i * 30.0
            ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
            tip = (22.4 if (i + t) % 2 == 0 else 20.2) * grow
            if d and ca * d > 0.3:
                tip = cry
            for (da, rad, k) in ((-13.0, cry - 1.0, kx), (0.0, tip, (kx * 0.5 + 0.5) if d else 1.0)):
                q = math.radians(a + da)
                pts.append((ox + rad * k * math.cos(q), oy + rad * math.sin(q)))
        cel(draw, Poly(pts), PHO_RAY_DEEP, sh=None, line_color=PHO_RAY_LINE, lw=0.8)
        cel(draw, Ell(ox, oy, crx, cry), PHO_RING, sh=None, line=False)
        return
    ring = Poly(arc_pts(ox, oy, crx, cry, 0, 360, 40) + arc_pts(ox, oy, crx - 3.0, cry - 3.0, 360, 0, 40))
    cel(draw, ring, PHO_RING, sh=None, line_color=PHO_RAY_LINE, lw=0.8)


def _pho_prism(draw, x, y, k=1.0, lit=0.0, glint=0.0):
    """A glass prism: pale faces, a hard glint (`glint`: how far across it has got), a line the
    colour of sky and not of slate; full of light with `lit`."""
    tri = Poly([(x, y - 3.4 * k), (x + 3.3 * k, y + 2.6 * k), (x - 3.3 * k, y + 2.6 * k)])
    if lit:
        glow(draw, x, y + 0.4 * k, 6.0 * k, PHO_RAY, lit)
    cel(draw, tri, PHO_GLASS if not lit else (252, 255, 255), sh=None, line_color=(64, 142, 226), lw=0.9,
        regions=[(Poly([(x, y - 3.4 * k), (x + 3.3 * k, y + 2.6 * k), (x + 0.3 * k, y + 2.6 * k)]), (168, 216, 255) if not lit else (214, 238, 255))])
    stroke(draw, [(x - 0.5 * k + glint, y - 1.5 * k), (x - 1.6 * k + glint, y + 1.2 * k)], 0.7, (255, 255, 255))


def _pho_bolt(draw, x, y, ang, length=6.0, width=1.7):
    """The bolt as the game flies it, its head at (x, y): a cream capsule drawn to a point behind,
    white at its heart, and the light splitting off it, a red fringe along one side and a blue
    along the other."""
    a = math.radians(ang)
    nx, ny = -math.sin(a), math.cos(a)
    bx, by = -math.cos(a), -math.sin(a)
    for k, cols, rim in ((-1.0, PHO_RED, (150, 28, 60)), (1.0, PHO_BLUE, (30, 60, 164))):
        comet(draw, x + bx * 1.2 + nx * k * width * 0.9, y + by * 1.2 + ny * k * width * 0.9, ang, length * 0.82, width * 0.7, cols, rim=rim)
    comet(draw, x, y, ang, length, width, PHO_SHOT, rim=PHO_SHOT_RIM)


def _pho_arm(r, draw, side, to=None, reach=0.0):
    """A white sleeve, a gold bracer, a hand of light: to a point, or hanging. Says where the hand is."""
    s, e, w, h = arm_pts(r, side, reach) if to is None else arm_to(r, side, to[0], to[1])
    near = r.near(side)
    cel(draw, Limb([s, e, w], [2.2, 2.0, 1.8]), PHO_WHITE if near else PHO_SHADE, sh=(0.8, 0.4), tone=PHO_SHADE if near else shade(PHO_SHADE, 0.6))
    cel(draw, Limb([((e[0] + w[0]) / 2.0, (e[1] + w[1]) / 2.0), w], [2.2, 2.6], cap=False), PHO_PLATE if near else shade(PHO_PLATE, 0.6),
        sh=(0.5, 0.3), lw=0.8)
    cel(draw, Ell(h[0], h[1], 2.1, 2.1), PHO_SKIN if near else shade(PHO_SKIN, 0.5), sh=(0.6, 0.6))
    return h


def draw_photon(draw, ox, oy, direction, frame):
    p = pose()
    walk = p.walking
    hang = (1.0, 2.0, 2.0, 1.0)[frame] if walk else (0.4 if p.strike else 1.0)       # it hangs a little over the ground
    r = rig(ox, oy, direction, frame, bob=-hang, head=0.95, main=0)                   # (headroom for the prism; arms by hand)
    d, cx = r.d, r.cx
    t = frame if walk else p.t
    sy, wy = r.sh_y, r.waist_y
    ln = r.lean * 0.8
    hx, hy, rx, ry = r.hx, r.head_cy, r.head_rx, r.head_ry
    fs = d if d else (1 if r.back else -1)          # the hand the prism comes down to: the right, the near one in profile

    # --- where that hand is, and the prism: over the head, or before the palm ---
    fire_to = None
    at = (hx - d * 2.0, hy - ry - 6.4 - ((0.0, 0.4, 0.8, 0.4)[frame] if walk else 0.4 * p.t))
    pk, lit = 1.2, 0.0
    if d:
        if p.ready:
            fire_to, at, pk, lit = (cx + d * 9.0 + ln, sy + 3.4), (cx + d * 14.6, sy + 3.0), 1.15, 0.9
        elif p.strike:
            fire_to, at, pk, lit = (cx + d * 8.2 + ln, sy + 3.4), (cx + d * 13.8, sy + 3.2), 1.1, 1.0
    elif p.acting and r.back:
        fire_to, at, pk, lit = (hx + fs * (rx + 3.2), sy - 0.6), (hx + fs * (rx + 5.4), sy - 8.4), 1.0, 0.9
    elif p.ready:
        fire_to, at, pk, lit = (cx + fs * 6.0, sy + 3.6), (cx + fs * 8.6, sy + 7.8), 1.25, 0.9
    elif p.strike:
        fire_to, at, pk, lit = (cx + fs * 10.2, sy + 1.6), (cx + fs * 13.4, sy + 0.8), 1.3, 1.0

    # --- behind everything: the sunburst ---
    _pho_halo(r, draw, t, 0.93 if p.ready else (1.07 if p.strike else 1.0))
    if d:
        _pho_arm(r, draw, -d)
    rig_legs(r, draw, (236, 238, 250), PHO_PLATE)
    # --- the tunic: white light, and under the buckle the spectrum fanned out, red on the right
    # hand round to violet on the left, so the same colours stay on the same side as the figure turns
    hem = r.hip_y + 4.6
    robe = rig_robe(r, draw, PHO_WHITE, flare=3.4, hem=hem, dark=PHO_SHADE)
    if r.back:
        band = PRISM[::-1]
    elif d:
        band = (PRISM[2], PRISM[1], PRISM[0], PRISM[1], PRISM[2]) if d > 0 else (PRISM[2], PRISM[3], PRISM[4], PRISM[3], PRISM[2])
    else:
        band = PRISM
    xs = [q[0] for q in robe.pts]
    x0, x1 = min(xs) - 1.0, max(xs) + 1.0
    apex = (cx + d * 3.4 + (ln * 0.4 if d else 0.0), wy + 1.6)

    def fan(l):
        n = len(band)
        for i, col in enumerate(band):
            Poly([apex, (x0 + (x1 - x0) * i / n, hem + 1.0), (x0 + (x1 - x0) * (i + 1) / n + 0.2, hem + 1.0)]).draw(l, fill=col)
        for i in range(1, n):
            stroke(l, [apex, (x0 + (x1 - x0) * i / n, hem + 1.0)], 0.45, PHO_WHITE)
        # the collar: a plate of deep gold round the neck, a pale rim to it
        cel(l, Ell(r.hx, sy - 2.6, r.sh_w + 3.0, 3.9), PHO_PLATE, sh=None, lw=0.7)
        stroke(l, arc_pts(r.hx, sy - 2.6, r.sh_w + 2.0, 2.9, 20, 160, 10), 0.7, PHO_PALE)
    clipped(draw, robe, fan)
    robe.draw(draw, fill=None, outline=ink(PHO_WHITE), width=1.0)
    hw = 4.6 if d else r.hip_w - 0.6
    cel(draw, RRect(cx - hw, wy + 0.1, cx + hw, wy + 2.0, 0.5), PHO_PLATE, sh=(0.0, 0.5), lw=0.7)
    if r.back:
        star(draw, cx, sy + 3.0, 2.9, PHO_PLATE, points=8, inner=0.5, line=ink(PHO_PLATE))
    else:
        bx = cx + d * 3.4 + (ln * 0.4 if d else 0.0)
        cel(draw, Poly([(bx, wy - 1.3), (bx + 2.3, wy + 2.5), (bx - 2.3, wy + 2.5)]), PHO_GLASS, sh=None, line_color=(64, 142, 226), lw=0.7)
    # --- arms, and a plate on each shoulder ---
    hand = None
    if d:
        hand = _pho_arm(r, draw, d, fire_to, 0.3)
        pauldron(r, draw, d, PHO_PLATE, trim=PHO_PALE, size=0.86, tiers=1)
    else:
        _pho_arm(r, draw, -fs, None, 0.3)
        hand = _pho_arm(r, draw, fs, fire_to, 0.3)
        for side in (-1, 1):
            pauldron(r, draw, side, PHO_PLATE, trim=PHO_PALE, size=0.84, tiers=1, drop=1.0, out=1.4)
    # --- the head ---
    rig_head(r, draw, PHO_SKIN, hair=PHO_GOLD, style=PHO_HAIR, eye_color=(250, 170, 40),
             expression="open" if p.strike else ("set" if p.ready else "smile"), mood="sharp" if p.acting else "bright", blush=True)
    # --- in front: sparks of colour beside the body, each in its own place, twinkling by turns;
    # none while the light is all in the prism
    if not p.acting:
        spots = ((-13.4, -4.6), (13.2, -6.6), (11.6, 4.6))
        for i, ((u, v), col) in enumerate(zip(spots, (PRISM[0], PRISM[2], PRISM[3]))):
            big = (i + t) % 2 == 0
            sparkle(draw, cx + u, wy + v + (0.5 if big else -0.5), 2.6 if big else 1.8, col)
    # --- the prism, and what leaves it ---
    if p.strike and r.front:
        # the bolt leaving the prism toward us and out to its side, split at its edges as the game flies it
        a = 90.0 - fs * 30.0
        _pho_bolt(draw, at[0] + math.cos(math.radians(a)) * 13.0, at[1] + math.sin(math.radians(a)) * 13.0, a, 8.6, 2.3)
    if p.strike:
        burst(draw, at[0], at[1] + 0.3, 6.6 * pk, PHO_RAY, points=8, rot=22.0, fat=1.5, rim=PHO_SHOT_RIM)
    _pho_prism(draw, at[0], at[1], pk, lit, (0.0, 0.7, 1.4)[p.t] if p.idle else 0.0)
    if p.strike and d:
        _pho_bolt(draw, cx + d * 24.0, at[1] + 0.4, 0.0 if d > 0 else 180.0, 6.2, 1.7)
    elif p.strike and r.back:
        _pho_bolt(draw, at[0] + fs * 0.4, sy - 17.6, -90.0 + fs * 8.0, 4.6, 1.4)


# ===================================================================
# RAILGUNNER (67) -- a red visor and the roster's longest gun
#
# A marksman in a hardsuit: slate undersuit, plates of a cool teal steel
# rimmed in pale steel, a big plate on each shoulder, and a helmet that is
# all his own: a fin from brow to nape, a comms disc over each ear with an
# aerial off one, and the red visor band across his eyes that is the first
# thing seen of him. On his back the capacitor that feeds the rifle, three
# cells in a row. And the rail rifle: a stock, a receiver with a scope, and
# two pale rails as long again with four blue coils between them.
#
# He is never still (sprite_base, "Poses"). Standing, he breathes, a light
# runs up the coils and back, a spot of light sweeps the visor and the
# aerial blinks. The rifle rests at the low ready (across him head-on, ahead
# of him and down in profile). To fire he levels it at the shoulder while
# the rails charge, every coil lit and the capacitor with them ("ready");
# the shot (the game flies a slug shedding coil rings, blue) is a flash at
# the muzzle and rings thrown off the rails as the rifle kicks up and he is
# rocked back ("strike"). Head-on the rifle comes round at us and is seen
# end on, the coils a tunnel of rings; from behind its barrel shows past
# his helmet, his elbow out.
# ===================================================================

RGN_SUIT = (54, 60, 78)             # the undersuit: dark slate
RGN_PLATE = (100, 134, 140)         # the hardsuit's plates and the helmet: a cool teal steel, not the Soldier's olive
RGN_TRIM = (222, 232, 238)          # the one pale metal: plates' rims, rails, the discs over his ears
RGN_VISOR = (255, 66, 66)
RGN_VISOR_HOT = (255, 226, 210)
RGN_GUN = (96, 102, 130)            # the rifle: gunmetal, a clear step paler than the suit it crosses
RGN_GUN_DARK = (58, 60, 82)
RGN_COIL = (80, 196, 255)
RGN_COIL_DIM = (46, 104, 168)
RGN_COIL_HOT = (214, 248, 255)
RGN_GLOVE = (72, 76, 96)
RGN_BOOT = (60, 62, 78)
RGN_SHOT = ((70, 150, 240), (140, 214, 255), (244, 252, 255))      # the slug's blue (railSlug 0.40, 0.70, 1.0)
RGN_SHOT_RIM = (30, 70, 170)
RGN_SMOKE = (220, 226, 236)


def _rgn_oval(cx0, ry, rx, n=14):
    """A ring round the barrel at `cx0` along it, in the rifle's own frame."""
    return [(cx0 + rx * math.cos(a), ry * math.sin(a)) for a in (2 * math.pi * i / n for i in range(n))]


def _rgn_rifle(draw, g, ang, flip, coils=(0, 0, 0, 0), near=True, rings=0.0, kx=1.0):
    """The rail rifle seen side on, its grip at `g` and pointing along `ang`: a stock, a
    receiver with a scope and a lit cell under it, a dark core with four coils (`coils`: each 0 dim,
    1 lit, 2 white-hot) between two pale rails that run on past the muzzle's brace as prongs.
    `rings` throws rings of the shot off the front of the rails; `kx` is how much of its length
    shows, pointed toward us. Says where the muzzle is."""
    def at(pts):
        return xform([(u * kx, v) for (u, v) in pts], g[0], g[1], ang, 1.0, flip)
    gun = RGN_GUN if near else shade(RGN_GUN, 0.5)
    dark = RGN_GUN_DARK
    line = shade(RGN_GUN, 2.0)
    L = 19.0
    cel(draw, Poly(at([(-7.6, -1.0), (-2.4, -1.8), (-2.4, 2.0), (-4.2, 2.2), (-7.0, 3.6), (-7.9, 2.8)])), gun, sh=None,
        line_color=line, regions=[(Poly(at([(-8.0, 1.6), (-2.4, 0.9), (-2.4, 2.4), (-8.0, 3.8)])), shade(gun, 0.7))])
    stroke(draw, at([(-7.2, -0.4), (-2.8, -1.0)]), 0.6, RGN_TRIM)
    cel(draw, Poly(at([(-1.2, 1.4), (0.9, 1.4), (0.5, 4.4), (-1.4, 4.2)])), dark, sh=None, line_color=line, lw=0.7)
    cel(draw, Poly(at([(2.2, 1.2), (5.6, 1.2), (5.3, 4.0), (2.5, 4.0)])), dark, sh=None, line_color=line, lw=0.7)
    cel(draw, Poly(at([(2.9, 2.0), (4.8, 2.0), (4.6, 3.2), (3.1, 3.2)])), RGN_COIL if any(coils) else RGN_COIL_DIM, sh=None, line=False)
    # the core, then the coils on it, then the rails over them
    cel(draw, Limb(at([(5.4, 0.0), (L - 0.4, 0.0)]), [1.0, 1.0]), dark, sh=None, line_color=line, lw=0.7)
    for k, u in enumerate((8.2, 10.9, 13.6, 16.3)):
        col = (RGN_COIL_DIM, RGN_COIL, RGN_COIL_HOT)[coils[k]]
        cel(draw, Poly(at(_rgn_oval(u, 2.5, 1.05))), col, sh=None, line_color=shade(RGN_COIL, 1.8), lw=0.7)
    cel(draw, Poly(at([(-2.8, -2.4), (6.4, -2.2), (6.4, 1.4), (-2.8, 1.9)])), gun, sh=None, line_color=line,
        regions=[(Poly(at([(-2.8, 0.4), (6.4, 0.3), (6.4, 1.6), (-2.8, 2.0)])), shade(gun, 0.7))])
    for v in (-1.85, 1.7):
        cel(draw, Poly(at([(5.6, v - 0.7), (L + 1.2, v - 0.7), (L + 1.2, v + 0.7), (5.6, v + 0.7)])),
            RGN_TRIM if near else shade(RGN_TRIM, 0.6), sh=None, line_color=shade(RGN_GUN, 1.4), lw=0.6)
    cel(draw, Poly(at([(L - 0.9, -2.6), (L + 0.3, -2.6), (L + 0.3, 2.4), (L - 0.9, 2.4)])), gun, sh=None, line_color=line, lw=0.7)
    cel(draw, Poly(at([(-1.4, -2.4), (3.6, -2.4), (3.6, -4.6), (-1.4, -4.6)])), dark, sh=None, line_color=line, lw=0.7)
    lens = at([(3.9, -3.5)])[0]
    Ell(lens[0], lens[1], 0.9, 0.9).draw(draw, fill=RGN_VISOR)
    stroke(draw, at([(-1.8, -1.6), (5.6, -1.5)]), 0.5, lit(gun, 1.4))
    muzzle = at([(L + 1.0, 0.0)])[0]
    if rings:
        layer = draw.sub()
        for k, (u, rx, ry) in enumerate(((L - 3.0, 1.4, 4.0), (L - 0.4, 1.3, 5.2))):
            pts = at(_rgn_oval(u, ry * rings, rx))
            Poly(pts).draw(layer, fill=None, outline=RGN_SHOT_RIM + (200,), width=1.9)
            Poly(pts).draw(layer, fill=None, outline=RGN_SHOT[1] + (235,), width=1.0)
        draw.merge(layer)
    return muzzle


def _rgn_rifle_end(draw, back, front, coils=(0, 0, 0, 0), rings=0.0):
    """The rail rifle pointing at us, seen end on: the receiver at `back` (at his shoulder),
    the coils a tunnel of rings coming nearer and wider toward the muzzle at `front`, the rails
    a pale prong either side, the muzzle an oval with the bore lit in it. Says where the bore is."""
    (bx, by), (fx, fy) = back, front
    cel(draw, RRect(bx - 3.0, by - 3.2, bx + 3.0, by + 1.4, 0.8), RGN_GUN, sh=(0.0, 0.6), line_color=shade(RGN_GUN, 2.0))
    cel(draw, RRect(bx - 1.6, by - 5.2, bx + 1.6, by - 3.0, 0.4), RGN_GUN_DARK, sh=None, line_color=shade(RGN_GUN, 2.0), lw=0.7)
    for v in (-1, 1):
        cel(draw, Limb([(bx + v * 2.2, by - 0.6), (fx + v * 3.2, fy - 0.2)], [0.7, 0.85]), RGN_TRIM, sh=None,
            line_color=shade(RGN_GUN, 1.4), lw=0.6)
    for k in range(4):
        t = (k + 1) / 5.0
        x, y = bx + (fx - bx) * t, by + (fy - by) * t
        rx, ry = 2.0 + 1.0 * t, 1.2 + 0.7 * t
        col = (RGN_COIL_DIM, RGN_COIL, RGN_COIL_HOT)[coils[k]]
        cel(draw, Ell(x, y, rx, ry), col, sh=None, line_color=shade(RGN_COIL, 1.8), lw=0.7)
        Ell(x, y + 0.1, rx * 0.5, ry * 0.45).draw(draw, fill=RGN_GUN_DARK)
    cel(draw, Ell(fx, fy, 3.3, 2.3), RGN_GUN, sh=None, line_color=shade(RGN_GUN, 2.0), lw=0.8)
    bore = (fx, fy + 0.1)
    Ell(bore[0], bore[1], 1.5, 1.0).draw(draw, fill=RGN_COIL_HOT if any(coils) else RGN_GUN_DARK)
    for v in (-1, 1):
        cel(draw, Ell(fx + v * 3.2, fy - 0.2, 0.9, 1.1), RGN_TRIM, sh=None, line_color=shade(RGN_GUN, 1.4), lw=0.6)
    if rings:
        layer = draw.sub()
        for (rx, ry) in ((4.6, 3.2), (6.4, 4.4)):
            Ell(fx, fy, rx * rings, ry * rings).draw(layer, fill=None, outline=RGN_SHOT_RIM + (200,), width=1.9)
            Ell(fx, fy, rx * rings, ry * rings).draw(layer, fill=None, outline=RGN_SHOT[1] + (235,), width=1.0)
        draw.merge(layer)
    return bore


def _rgn_pack(r, draw, t, charged):
    """The capacitor on his back: a plate box rimmed in pale steel, three cells lit in turn (all of
    them, white-hot, while the rails charge). From behind it is most of his back; in profile its
    edge stands off his back."""
    cx, sy, d = r.cx, r.sh_y, r.d
    if d:
        x0 = cx - d * 3.4
        box = Poly([(x0, sy - 0.6), (x0 - d * 4.2, sy + 0.2), (x0 - d * 4.4, r.waist_y + 1.0), (x0, r.waist_y + 1.4)])
        cel(draw, box, RGN_PLATE, sh=(0.9 * d, 0.6), lw=0.9)
        stroke(draw, [(x0 - d * 4.2, sy + 0.4), (x0 - d * 4.3, r.waist_y + 0.6)], 0.8, RGN_TRIM)
        for k in range(3):
            y = sy + 2.0 + k * 2.2
            on = charged or k == 2 - t
            Ell(x0 - d * 2.2, y, 0.9, 0.9).draw(draw, fill=RGN_COIL_HOT if charged else (RGN_COIL if on else RGN_COIL_DIM))
        return
    cel(draw, RRect(cx - 4.8, sy + 0.8, cx + 4.8, r.waist_y + 2.6, 1.4), RGN_GUN, sh=(1.0, 0.8), hi=(0.6, 0.6))
    cel(draw, RRect(cx - 4.8, sy + 0.8, cx + 4.8, sy + 2.4, 0.8), RGN_TRIM, sh=None, lw=0.6)
    for k in range(3):
        x = cx + (k - 1) * 2.8
        on = charged or k == t
        cel(draw, Ell(x, sy + 5.6, 1.2, 1.2), RGN_COIL_HOT if charged else (RGN_COIL if on else RGN_COIL_DIM), sh=None,
            line_color=RGN_GUN_DARK, lw=0.6)


def _rgn_plate(r, draw):
    """The breastplate over the undersuit, its collar rimmed in pale steel, a small light at its heart;
    from behind, the back plate's edges either side of the capacitor."""
    cx, d, sy, wy = r.cx, r.d, r.sh_y, r.waist_y
    ln = r.lean * 0.8
    if d:
        shape = Poly([(cx - d * 3.0 + ln, sy - 1.6), (cx + d * 3.0 + ln, sy - 1.4), (cx + d * 4.6 + ln, sy + 1.6),
                      (cx + d * 4.2, wy + 0.8), (cx - d * 3.6, wy + 0.8), (cx - d * 4.0 + ln, sy + 1.0)])
        cel(draw, shape, RGN_PLATE, sh=(1.0, 0.8), hi=(0.6, 0.6))
        stroke(draw, [(cx + d * 2.4 + ln, sy - 1.0), (cx + d * 4.2 + ln, sy + 1.4)], 0.9, RGN_TRIM)
        return
    w = r.sh_w - 0.2
    if r.back:
        shape = Poly([(cx - w + 1.4, sy - 1.8), (cx + w - 1.4, sy - 1.8), (cx + w, sy), (cx + w - 0.6, wy + 0.8),
                      (cx - w + 0.6, wy + 0.8), (cx - w, sy)])
        cel(draw, shape, RGN_PLATE, sh=(1.0, 0.8))
        return
    shape = Poly([(cx - w + 1.4, sy - 1.8), (cx - 2.0, sy - 1.8), (cx, sy - 0.4), (cx + 2.0, sy - 1.8), (cx + w - 1.4, sy - 1.8),
                  (cx + w, sy), (cx + w - 0.8, wy + 0.8), (cx - w + 0.8, wy + 0.8), (cx - w, sy)])
    cel(draw, shape, RGN_PLATE, sh=(1.0, 0.8), hi=(0.6, 0.6))
    stroke(draw, [(cx - 3.6, sy - 1.2), (cx, sy + 0.4), (cx + 3.6, sy - 1.2)], 0.9, RGN_TRIM)
    stroke(draw, [(cx, sy + 1.6), (cx, wy - 0.2)], 0.6, shade(RGN_PLATE, 1.2))


def _rgn_shin(r, draw):
    """A plate over each knee and shin."""
    for side in ((-1, 1) if not r.d else (-r.d, r.d)):
        hx0, hy0 = r.hip(side)
        fx, fy = r.foot(side)
        near = r.near(side)
        a = (hx0 + (fx - hx0) * 0.42, hy0 + (fy - hy0) * 0.42)
        b = (hx0 + (fx - hx0) * 0.92, hy0 + (fy - hy0) * 0.92 - 0.8)
        col = RGN_PLATE if near else shade(RGN_PLATE, 0.6)
        cel(draw, Limb([a, b], [2.9, 2.5]), col, sh=(0.7, 0.0), lw=0.8)
        Ell(a[0], a[1] - 0.2, 1.4, 1.1).draw(draw, fill=RGN_TRIM if near else shade(RGN_TRIM, 0.6))


def _rgn_helmet(r, draw, t, hot=False):
    """The helmet: a dome of the plates' steel down over the ears and the nape, a fin from brow to
    nape, a pale disc over each ear with a light in it, an aerial off the far one blinking, and the
    red visor across his eyes with a spot of light sweeping it (`t`); all lit in the blow (`hot`)."""
    d = r.d
    hx, hy, rx, ry = r.hx, r.head_cy, r.head_rx, r.head_ry
    ocx, ocy, orx, ory = hx - d * 0.4, hy - 0.8, rx + 1.3, ry + 0.9
    top = ocy - ory
    # the aerial off the far ear, behind the dome: only what stands over it shows
    s = 1 if not d else -d
    ax = hx + s * (orx - 1.6) if not d else hx - d * 4.6
    tip = (ax + s * 1.4, top - 3.6)
    cel(draw, Limb([(ax, hy - 1.6), tip], [0.7, 0.5]), RGN_GUN_DARK, sh=None, lw=0.6)
    on = hot or t == 2
    if on:
        glow(draw, tip[0], tip[1], 2.6, (255, 120, 100), 0.8)
    Ell(tip[0], tip[1], 1.1, 1.1).draw(draw, fill=(255, 150, 130) if on else shade(RGN_VISOR, 1.0))
    if r.back:
        # the back of the shell: plain but for a seam and a pale rim along the neck guard (a band with
        # a light or a stud in the middle of a head from behind is a face)
        shell = Poly(arc_pts(ocx, ocy, orx, ory, 150, 390, 34) + [(hx + 7.8, hy + 9.6), (hx - 7.8, hy + 9.6)])
        cel(draw, shell, RGN_PLATE, sh=(1.4, 1.0), hi=(0.8, 0.8))
        stroke(draw, [(hx, top + 1.2), (hx, hy + 5.0)], 0.9, shade(RGN_PLATE, 0.8))
        stroke(draw, bez((hx - 7.0, hy + 8.4), (hx, hy + 6.8), (hx + 7.0, hy + 8.4), 8), 0.9, RGN_TRIM)
    elif d:
        dome = arc_pts(0.0, 0.0, orx, ory, 180, 360, 26)
        local = [(u - 0.4, v) for (u, v) in dome] + [(orx - 0.4, 0.6), (-2.4, 0.6), (-2.8, 6.6), (-5.4, 10.4),
                                                     (-8.8, 10.4), (-12.2, 7.6), (-14.0, 3.6)]
        cel(draw, Poly([(hx + d * u, ocy + v) for (u, v) in local]), RGN_PLATE, sh=(1.4, 1.0), hi=(0.8, 0.8))
    else:
        dome = arc_pts(ocx, ocy, orx, ory, 180, 360, 26)
        cel(draw, Poly(dome + [(hx + orx, hy + 3.0), (hx + rx + 0.4, hy + 6.8), (hx + rx - 2.2, hy + 7.6),
                               (hx + rx - 2.6, hy - 1.0), (hx - rx + 2.6, hy - 1.0), (hx - rx + 2.2, hy + 7.6),
                               (hx - rx - 0.4, hy + 6.8), (hx - orx, hy + 3.0)]),
            RGN_PLATE, sh=(1.4, 1.0), hi=(0.8, 0.8))
    if not r.back:
        if d:
            x0, x1 = sorted((hx - d * 6.0, hx + d * (rx + 3.0)))
        else:
            x0, x1 = hx - rx + 0.8, hx + rx - 0.8
        band = RRect(x0, hy - 1.6, x1, hy + 5.0, 1.8)

        def paint(l):
            cel(l, band, RGN_VISOR if not hot else lit(RGN_VISOR, 0.6), sh=None, line_color=shade(RGN_PLATE, 1.8), lw=1.0,
                regions=[(RRect(x0, hy + 3.1, x1, hy + 5.4, 0.2), shade(RGN_VISOR, 0.9))])
            # the spot that sweeps it: there and back across it as he stands, at the front in profile
            if d:
                sx0 = hx + d * (5.0 + 1.6 * t)
            else:
                sx0 = hx + (t - 1) * 4.6
            Ell(sx0, hy + 1.2, 1.5, 1.2).draw(l, fill=RGN_VISOR_HOT)
            stroke(l, [(x0 + 1.4, hy - 0.2), (x0 + 4.4, hy - 0.2)] if d >= 0 else [(x1 - 4.4, hy - 0.2), (x1 - 1.4, hy - 0.2)],
                   0.8, (255, 206, 200))
        clipped(draw, Ell(hx, hy, rx + 1.2, ry + 1.2), paint)
        stroke(draw, [(x0 + 1.2, hy - 2.6), (x1 - 1.2, hy - 2.6)], 0.8, RGN_TRIM)
    # the discs over the ears, and the aerial off the far one
    ears = ((-1, 1) if not d else (-d,))
    for s in ears:
        ex = hx + s * (orx - 0.6) if not d else hx - d * 2.8
        ey = hy + 2.2
        cel(draw, Ell(ex, ey, 2.4 if not d else 3.0, 3.0), RGN_TRIM, sh=(0.6, 0.6), lw=0.8)
        if not r.back:
            Ell(ex, ey, 1.0, 1.0).draw(draw, fill=RGN_COIL_HOT if hot else RGN_COIL)


def draw_railgunner(draw, ox, oy, direction, frame):
    p = pose()
    r = rig(ox, oy, direction, frame, build=1.08, main=0)       # his hands are on the rifle, wherever it is
    d, cx, sy, wy, b = r.d, r.cx, r.sh_y, r.waist_y, r.breath
    t = frame if p.kind == "walk" else p.t
    if p.strike:
        # the shot rocks him back: drawn in his lean, against the step the game throws him forward with
        r.lean = -0.9 * d
        r.hx = cx + d * 1.0 + r.lean
    ln = r.lean * 0.8
    charged = p.ready
    # a light running up the coils and back as he stands (0, 2, 3, 2), along them as he walks
    run = (0, 2, 3)[t] if not p.walking else frame
    lit_c = (2, 2, 2, 2) if p.ready else ((0, 0, 0, 0) if p.strike else tuple(1 if k == run else 0 for k in range(4)))
    s = -1 if not r.back else 1                                     # his right hand, at the grip, head-on and from behind

    def arm(side, hand, show_hand=True, stretch=1.3):
        rig_arm_to(r, draw, side, hand[0], hand[1], RGN_SUIT, RGN_GLOVE, hand=show_hand, stretch=stretch)

    def hand(side, at):
        rig_hand_at(r, draw, side, at, RGN_GLOVE)

    def body():
        rig_legs(r, draw, RGN_SUIT, RGN_BOOT)
        _rgn_shin(r, draw)
        rig_torso(r, draw, RGN_SUIT)
        _rgn_plate(r, draw)
        rig_belt(r, draw, RGN_GUN_DARK, buckle=RGN_COIL)

    def face():
        head_skull(r, draw, SKIN, ears=False)
        if not r.back:
            e1, e2, ey, mx, my = face_anchor(r)
            for bx in ((r.hx - 7.4, r.hx + 7.4) if not d else (e1 - d * 1.6,)):
                Ell(bx, ey + 3.6, 1.9, 0.85).draw(draw, fill=mix(SKIN, (255, 128, 128), 0.32))
            ms_mouth(draw, mx, my, "open" if p.strike else "set", SKIN, 1.0 if not d else 0.8)
        _rgn_helmet(r, draw, t if not p.acting else 1, hot=p.acting)

    if d:
        # --- in profile: at the low ready, ahead of him and down; levelled at the shoulder; kicked up ---
        if p.strike:
            g, tilt = (cx + d * 1.8 + ln, sy + 2.4), -13.0
        elif p.ready:
            g, tilt = (cx + d * 4.2 + ln, sy + 2.8), 0.0
        else:
            g, tilt = (cx + d * 2.2, r.hip_y - 3.6 - b * 0.5), 24.0 - b * 3.0
        ang, flip = (tilt, 1.0) if d > 0 else (180.0 - tilt, -1.0)
        fore = xform([(9.6, 1.4)], g[0], g[1], ang, 1.0, flip)[0]
        arm(-d, fore)                                               # the far hand under the rails, behind him
        _rgn_pack(r, draw, t, charged)
        body()
        muzzle = _rgn_rifle(draw, g, ang, flip, lit_c, rings=1.0 if p.strike else 0.0)
        arm(d, g, show_hand=False)
        hand(d, g)
        pauldron(r, draw, d, RGN_PLATE, trim=RGN_TRIM, size=1.0, tiers=2, drop=0.6, out=0.6)
        face()
        if p.strike:
            burst(draw, muzzle[0] - d * 0.4, muzzle[1], 3.6, RGN_SHOT[1], points=6, rot=ang, rim=RGN_SHOT_RIM, fat=1.3)
        elif p.ready:
            glow(draw, muzzle[0] - d * 6.0, muzzle[1], 5.0, RGN_COIL, 0.7)
        return

    if r.back:
        # --- from behind: the rifle beyond him, its ends either side; shouldered, its barrel past his helmet ---
        if p.acting:
            kick = 6.0 if p.strike else 0.0
            bx0, by0 = cx + 4.4, sy + 2.0
            tip = (r.hx + r.head_rx + 3.0 + kick * 0.2, sy - 6.0 - kick)
            # the barrel, going away from us past his right ear: dark, its rails pale, the coils on it
            ang = math.degrees(math.atan2(tip[1] - by0, tip[0] - bx0))
            muzzle = _rgn_rifle(draw, (bx0 - math.cos(math.radians(ang)) * 6.0, by0 - math.sin(math.radians(ang)) * 6.0),
                                ang, 1.0, lit_c, rings=0.0)
            arm(-s, (cx - 1.0, sy + 6.4), show_hand=False)                 # his left reaching under the rails, beyond him
            body()
            arm(s, (cx + 11.0, sy + 3.0), show_hand=False)                  # his right elbow out
            for side in (-1, 1):
                pauldron(r, draw, side, RGN_PLATE, trim=RGN_TRIM, size=1.0, tiers=2, drop=0.8, out=0.8)
            _rgn_pack(r, draw, t, charged)
            face()
            if p.strike:
                burst(draw, muzzle[0], muzzle[1], 4.4, RGN_SHOT[1], points=6, rot=ang, rim=RGN_SHOT_RIM, fat=1.3)
                layer = draw.sub()
                for (k, rr) in ((0.6, 2.6), (1.0, 3.8)):
                    q = (tip[0] - (tip[0] - bx0) * 0.12 * k, tip[1] - (tip[1] - by0) * 0.12 * k)
                    Ell(q[0], q[1], rr, rr * 0.6).draw(layer, fill=None, outline=RGN_SHOT_RIM + (200,), width=1.8)
                    Ell(q[0], q[1], rr, rr * 0.6).draw(layer, fill=None, outline=RGN_SHOT[1] + (235,), width=0.9)
                draw.merge(layer)
            else:
                glow(draw, muzzle[0], muzzle[1], 4.0, RGN_COIL, 0.6)
            return
        g, ang = (cx + 3.6, r.hip_y - 3.4 - b * 0.5), 200.0 + b * 3.0
        _rgn_rifle(draw, g, ang, -1.0, lit_c)
        body()
        fore = xform([(8.4, 1.4)], g[0], g[1], ang, 1.0, -1.0)[0]
        arm(-s, fore, show_hand=False)
        arm(s, g, show_hand=False)
        for side in (-1, 1):
            pauldron(r, draw, side, RGN_PLATE, trim=RGN_TRIM, size=1.0, tiers=2, drop=0.8, out=0.8)
        _rgn_pack(r, draw, t, charged)
        face()
        return

    # --- head-on ---
    if p.acting:
        # brought up to his right shoulder and aimed at us and out past him: seen short, the coils a row of
        # rings along it; the shot kicks it up, the flash and the slug's rings at its muzzle, clear of him
        kx = 0.62
        g = (cx - 6.6, sy - 0.2 + (0.6 if p.strike else 0.0))
        ang = 136.0 + (16.0 if p.strike else 0.0)
        fore = xform([(5.0 * kx, 1.4)], g[0], g[1], ang, 1.0, -1.0)[0]
        body()
        arm(-s, fore, show_hand=False, stretch=1.7)                      # his left across him, under it
        arm(s, g, show_hand=False)
        for side in (-1, 1):
            pauldron(r, draw, side, RGN_PLATE, trim=RGN_TRIM, size=1.0, tiers=2, drop=0.8, out=0.8)
        face()
        muzzle = _rgn_rifle(draw, g, ang, -1.0, lit_c, rings=1.0 if p.strike else 0.0, kx=kx)
        hand(s, g)
        hand(-s, fore)
        if p.strike:
            burst(draw, muzzle[0], muzzle[1], 4.8, RGN_SHOT[1], points=8, rot=ang, rim=RGN_SHOT_RIM, fat=1.4)
        else:
            glow(draw, muzzle[0] + 3.0, muzzle[1] - 2.4, 5.0, RGN_COIL, 0.6)
        return
    # standing: across him, the stock at his right hip and the rails up past his left shoulder
    g, ang = (cx - 4.8, r.hip_y - 3.0 - b * 0.5), -36.0 - b * 3.0
    fore = xform([(8.6, 1.4)], g[0], g[1], ang, 1.0, 1.0)[0]
    body()
    arm(-s, fore, show_hand=False)
    arm(s, g, show_hand=False)
    for side in (-1, 1):
        pauldron(r, draw, side, RGN_PLATE, trim=RGN_TRIM, size=1.0, tiers=2, drop=0.8, out=0.8)
    face()
    _rgn_rifle(draw, g, ang, 1.0, lit_c)
    hand(s, g)
    hand(-s, fore)


# ===================================================================
# BOMBARDIER (68) -- a shock of orange hair, goggles, and a lit bomb
#
# A sapper in a padded blast vest: a sooty cap with brass goggles on its
# brow and his orange hair standing out all round it, a brown leather
# jacket under an olive vest quilted in rows, padded plates on his
# shoulders rimmed in brass, a bandolier of grenades whose little lights
# blink in turn, and on his back a rack of three more bombs, fuses up. In
# his hand the bomb the game throws: black iron, a band round it, a collar
# and a fuse eating its way down in sparks.
#
# He is never still (sprite_base, "Poses"). Standing, he tosses the bomb a
# little off his palm and catches it, its fuse spitting, and the grenades'
# lights blink. He throws it: wound back over his shoulder ("ready": behind
# his head in profile, up past his cheek head-on and from behind), then
# flung, his arm let go low in front and the bomb in the air beyond it with
# a gap, an arc of sparks where his arm went ("strike"; from behind, the bomb
# going away up past his cap).
# ===================================================================

BMB_JACKET = (150, 102, 64)         # brown leather: his sleeves and his collar
BMB_VEST = (122, 134, 76)           # the blast vest and the shoulder pads: olive, quilted
BMB_PANTS = (88, 78, 70)            # a dark drab: the vest's olive and the jacket's brown stay two shapes over it
BMB_BOOT = (70, 54, 44)
BMB_TRIM = (234, 196, 108)          # brass: the pads' rims, the goggles, the buckle
BMB_HAIR = (232, 120, 44)
BMB_CAP = (70, 64, 82)              # sooty black, like his bombs: the Pilot's cap is the brown leather one
BMB_GLOVE = (82, 70, 62)
BMB_IRON = (52, 50, 64)
BMB_SACK = (186, 154, 104)
BMB_LENS = (250, 160, 60)
BMB_SPARK = (255, 176, 64)          # the fuse's spark, and the arc of sparks his arm leaves
BMB_SPARK_RIM = (178, 70, 20)
BMB_LED = (255, 70, 60)


def _bmb_bomb(draw, x, y, rad, t=0, lean=1, lit_fuse=True, short=0.0):
    """The bomb as the game throws it: a black iron ball with a highlight, a band round it, a
    collar, and a fuse curling off it with a spark that flares and dies by turns (`t`). `short`
    is how much of the fuse has burnt."""
    cel(draw, Ell(x, y, rad, rad * 0.94), BMB_IRON, sh=(0.9, 0.9), hi=(0.5, 0.5))
    stroke(draw, arc_pts(x, y + rad * 0.12, rad * 0.86, rad * 0.5, 10, 170, 10), 0.7, (110, 112, 128))
    Ell(x - rad * 0.36, y - rad * 0.38, rad * 0.26, rad * 0.2).draw(draw, fill=(176, 178, 198))
    cel(draw, RRect(x - rad * 0.34, y - rad - 1.2, x + rad * 0.34, y - rad + 0.5, 0.4), (146, 148, 160), sh=None, lw=0.7)
    k = 1.0 - short
    fuse = [(x, y - rad - 1.0), (x + lean * 1.3 * k, y - rad - 2.6 * k), (x + lean * 2.6 * k, y - rad - 3.0 * k)]
    stroke(draw, fuse, 0.8, (232, 212, 164))
    if lit_fuse:
        fx, fy = fuse[-1][0] + lean * 0.4, fuse[-1][1] - 0.4
        big = t % 2 == 0
        sparkle(draw, fx, fy, 3.2 if big else 2.3, BMB_SPARK, core=(255, 250, 220))
        if big:
            Ell(fx + lean * 1.8, fy - 1.6, 0.5, 0.5).draw(draw, fill=(255, 226, 120))


def _bmb_rack(r, draw):
    """The rack on his back: a canvas sack on a frame, three bombs standing in it fuses up."""
    cx, d, sy = r.cx, r.d, r.sh_y
    top = sy + (1.2 if d else 2.0)
    if d:
        x0, x1 = sorted((cx - d * 3.2, cx - d * 9.0))
        for k, u in enumerate((5.0, 7.6)):
            _bmb_bomb(draw, cx - d * u, top + 0.6 - k * 0.6, 2.5, lean=-d, lit_fuse=False)
        cel(draw, RRect(x0, top, x1, top + 9.4, 1.6), BMB_SACK, sh=(0.8, 0.8))
        stroke(draw, [(x0 + 0.6, top + 3.0), (x1 - 0.6, top + 3.0)], 0.8, shade(BMB_SACK, 1.6))
        return
    for u, lift in ((-3.6, 0.0), (0.0, -1.2), (3.6, 0.0)):
        _bmb_bomb(draw, cx + u, top + 0.6 + lift, 2.6, lean=1 if u >= 0 else -1, lit_fuse=False)
    cel(draw, RRect(cx - 6.4, top + 0.4, cx + 6.4, top + 9.0, 1.8), BMB_SACK, sh=(1.0, 1.0))
    stroke(draw, [(cx - 5.8, top + 3.4), (cx + 5.8, top + 3.4)], 0.8, shade(BMB_SACK, 1.6))
    cel(draw, RRect(cx - 1.4, top + 2.4, cx + 1.4, top + 5.0, 0.5), BMB_TRIM, sh=(0.4, 0.4), lw=0.7)


def _bmb_vest(r, draw, t):
    """The quilted blast vest over the jacket, the bandolier across it with three grenades on it,
    their lights blinking in turn (`t`)."""
    cx, d, sy, wy = r.cx, r.d, r.sh_y, r.waist_y
    ln = r.lean * 0.8
    if d:
        shape = Poly([(cx - d * 3.0 + ln, sy - 1.2), (cx + d * 3.2 + ln, sy - 1.0), (cx + d * 4.8 + ln, sy + 1.8),
                      (cx + d * 4.6, wy + 1.4), (cx - d * 4.0, wy + 1.4), (cx - d * 4.2 + ln, sy + 1.0)])
    else:
        w = r.sh_w - 0.4
        shape = Poly([(cx - w + 1.2, sy - 1.6), (cx - 2.2, sy - 1.6), (cx, sy + 1.4), (cx + 2.2, sy - 1.6),
                      (cx + w - 1.2, sy - 1.6), (cx + w + 0.4, wy + 1.4), (cx - w - 0.4, wy + 1.4)]) if not r.back else \
            Poly([(cx - w + 1.2, sy - 1.6), (cx + w - 1.2, sy - 1.6), (cx + w + 0.4, wy + 1.4), (cx - w - 0.4, wy + 1.4)])
    cel(draw, shape, BMB_VEST, sh=(1.2, 0.8))
    q = shade(BMB_VEST, 1.0)
    for k in range(3):
        y = sy + 1.6 + k * 2.4
        x0, x1 = (cx - r.sh_w + 0.6, cx + r.sh_w - 0.6) if not d else sorted((cx - d * 3.6, cx + d * 4.2))
        stroke(draw, [(x0, y), (x1, y)], 0.55, q)
    if r.back:
        return
    if d:
        s0, s1 = (cx - d * 3.4 + ln, sy - 1.0), (cx + d * 4.2, wy + 1.2)
    else:
        s0, s1 = (cx - r.sh_w + 1.0, sy - 1.4), (cx + r.hip_w - 0.6, wy + 1.0)
    stroke(draw, [s0, s1], 1.8, (96, 72, 52))
    for k, u in enumerate((0.2, 0.47, 0.74) if not d else (0.3, 0.68)):
        gx, gy = s0[0] + (s1[0] - s0[0]) * u, s0[1] + (s1[1] - s0[1]) * u
        cel(draw, Ell(gx, gy, 1.9, 2.1), BMB_IRON, sh=(0.5, 0.5), lw=0.6)
        stroke(draw, [(gx - 0.8, gy - 1.9), (gx + 0.8, gy - 1.9)], 0.7, (196, 196, 206))
        Ell(gx + 0.3, gy + 0.2, 0.75, 0.75).draw(draw, fill=BMB_LED if k == t else shade(BMB_LED, 1.6))


def _bmb_cap(r, draw):
    """The cap down to his brow, its ear flaps, brass goggles on it; his hair stands out round it
    and hangs out from under it behind, where the cap is only the crown and the goggles' strap."""
    d = r.d
    hx, hy, rx, ry = r.hx, r.head_cy, r.head_rx, r.head_ry
    ocx, ocy, orx, ory = hx - d * 0.4, hy - 0.8, rx + 1.2, ry + 0.8
    if r.back:
        # the hair under it, a round shaggy mass to the nape (the kit's wild hair, its spikes standing
        # out round the cap), and the cap only the crown over it
        rig_hair(r, draw, BMB_HAIR, "wild", hat=True, skin=SKIN)
        cel(draw, Poly(arc_pts(ocx, ocy, orx - 0.6, ory - 0.4, 180, 360, 30) +
                       bez((hx + orx - 0.6, hy - 1.2), (hx, hy + 4.2), (hx - orx + 0.6, hy - 1.2), 10)[1:-1]),
            BMB_CAP, sh=(1.4, 1.0), hi=(0.6, 0.6))
    elif d:
        tuft = [(-4.0, 6.0), (-5.0, 12.6), (-7.2, 9.6), (-9.6, 13.0), (-10.8, 8.8), (-14.4, 10.6), (-13.0, 4.0)]
        cel(draw, Poly([(hx + d * u, hy + v) for (u, v) in tuft]), BMB_HAIR, sh=(0.6, 0.8))
        dome = arc_pts(0.0, 0.0, orx, ory, 180, 360, 26)
        local = [(u - 0.4, v) for (u, v) in dome] + [(orx - 0.4, -1.2), (-0.6, -1.2), (-1.0, 6.0), (-4.2, 9.6), (-8.4, 9.8),
                                                     (-11.9, 7.4), (-13.7, 3.6)]
        cel(draw, Poly([(hx + d * u, ocy + v) for (u, v) in local]), BMB_CAP, sh=(1.4, 1.0), hi=(0.6, 0.6))
    else:
        dome = arc_pts(ocx, ocy, orx, ory, 182, 358, 26)
        cel(draw, Poly(dome + [(hx + rx + 1.3, hy - 2.0), (hx - rx - 1.3, hy - 2.0)]), BMB_CAP, sh=(1.4, 1.0), hi=(0.6, 0.6))
    if not r.back:
        for s in ((-1, 1) if not d else (-d,)):
            fx = hx + s * (rx + 0.4) if not d else hx - d * 3.8
            cel(draw, RRect(fx - 2.0, hy - 3.0, fx + 2.0, hy + 4.4, 1.6), BMB_CAP, sh=(0.5, 0.5))
    band = (176, 124, 72)               # the goggles' leather strap, right round the cap
    if d:
        stroke(draw, [(hx - d * (rx + 0.2), hy - 3.4), (hx + d * (rx + 0.6), hy - 4.4)], 1.4, band)
    elif r.back:
        stroke(draw, bez((hx - orx, hy - 2.2), (hx, hy - 3.8), (hx + orx, hy - 2.2), 8), 1.4, band)
        cel(draw, RRect(hx - 1.6, hy - 4.6, hx + 1.6, hy - 2.0, 0.5), BMB_TRIM, sh=(0.4, 0.4), lw=0.7)
        return
    else:
        stroke(draw, [(hx - rx - 0.6, hy - 4.0), (hx + rx + 0.6, hy - 4.0)], 1.4, band)
    for k in ((-3.3, 3.3) if not d else (d * 4.4,)):
        gx = hx + k + d * 1.4
        cel(draw, Ell(gx, hy - 4.6, 3.0, 2.6), BMB_TRIM, sh=(0.4, 0.4), lw=0.8)
        cel(draw, Ell(gx, hy - 4.6, 1.9, 1.6), BMB_LENS, sh=None, line=False)
        Ell(gx - 0.6, hy - 5.1, 0.6, 0.6).draw(draw, fill=(255, 244, 214))


def draw_bombardier(draw, ox, oy, direction, frame):
    p = pose()
    r = rig(ox, oy, direction, frame, build=1.12, main=0)       # he places his own arms
    d, cx, sy, b = r.d, r.cx, r.sh_y, r.breath
    hs = _hold_side(r)                                          # the throwing hand: the near one in profile
    os_ = -hs                                                   # the other
    t = frame if p.kind == "walk" else p.t
    toss = (0.0, 0.9, 1.9)[p.t] if p.idle else 0.0             # tossed a little off his palm and caught

    # --- where the throwing hand is, and the bomb, by pose ---
    flown = None
    if d:
        if p.ready:
            palm, other = (cx - d * 8.6, sy - 2.6), (cx + d * 8.4, sy + 1.6)
            bomb = (cx - d * 10.6, sy - 6.2)
        elif p.strike:
            palm, other = (cx + d * 9.4, sy + 7.0), (cx - d * 6.0, sy + 6.4)
            bomb, flown = None, (cx + d * 18.6, sy - 0.8)
        else:
            palm, other = (cx + d * 7.6, sy + 5.0 - b * 0.6), None
            bomb = (palm[0] + d * 0.8, palm[1] - 4.4 - toss)
    else:
        if p.ready:
            palm, other = (cx + hs * (r.sh_w + 6.4), sy - 6.2), (cx + os_ * (r.sh_w + 4.4), sy + 3.4)
            bomb = (palm[0] + hs * 0.6, palm[1] - 4.4)
        elif p.strike and r.back:
            palm, other = (cx + hs * (r.sh_w + 4.0), sy - 3.6), (cx + os_ * (r.sh_w + 3.6), sy + 5.4)
            bomb, flown = None, (r.hx + hs * (r.head_rx + 3.4), sy - 15.2)
        elif p.strike:
            palm, other = (cx + hs * 6.2, sy + 8.4), (cx + os_ * (r.sh_w + 4.8), sy + 1.4)
            bomb, flown = None, (cx + hs * 16.6, sy + 3.0)
        else:
            palm, other = (cx + hs * (r.sh_w + 4.4), sy + 3.0 - b * 0.6), None
            bomb = (palm[0] + hs * 0.6, palm[1] - 4.4 - toss)

    def trail():
        """The bomb's flight: lobbed up from his low hand, three strokes of its speed behind it, back
        toward the hand with a gap from it (an arc ending in the hand was a bow held in it; a tail of
        fire behind it a jet from his palm, or at his mouth, fire breathed)."""
        if flown is None or r.back:
            return
        ang = math.atan2(palm[1] - flown[1], palm[0] - flown[0])
        ux, uy = math.cos(ang), math.sin(ang)
        for k, (off, ln) in enumerate(((-2.2, 3.6), (0.0, 5.0), (2.2, 3.6))):
            x0, y0 = flown[0] + ux * 4.8 - uy * off, flown[1] + uy * 4.8 + ux * off
            pts = [(x0, y0), (x0 + ux * ln, y0 + uy * ln)]
            stroke(draw, pts, 1.7, BMB_SPARK_RIM)
            stroke(draw, pts, 0.9, (255, 232, 170))

    def throw_arm():
        rig_arm_to(r, draw, hs, palm[0], palm[1], BMB_JACKET, BMB_GLOVE, hand=False, stretch=1.4)

    def other_arm():
        if other is None:
            rig_arm_to(r, draw, os_, *hand_at(r, os_), sleeve=BMB_JACKET, glove=BMB_GLOVE)
        else:
            rig_arm_to(r, draw, os_, other[0], other[1], BMB_JACKET, BMB_GLOVE, stretch=1.4)

    def palm_hand():
        cel(draw, Ell(palm[0], palm[1], 2.3, 2.1), BMB_GLOVE if r.near(hs) else shade(BMB_GLOVE, 0.5), sh=(0.6, 0.6))

    def face():
        head_skull(r, draw, SKIN)
        hx, hy = r.hx, r.head_cy
        if not r.back:
            head_face(r, draw, SKIN, iris=(120, 90, 60), mood="sharp" if p.acting else "bright",
                      mouth="open" if p.strike else ("set" if p.ready else "grin"), brows=True, brow_color=(110, 56, 30))
            for (u, v) in ((-6.4, 5.4), (5.6, 6.6)) if not d else ((d * 5.0, 6.6),):
                blob(draw, [Ell(hx + u, hy + v, 1.6, 0.9), Ell(hx + u + 0.8, hy + v + 0.5, 0.9, 0.6)], (150, 120, 110),
                     sh=None, line=False)
            rig_hair(r, draw, BMB_HAIR, "wild", hat=True, skin=SKIN)
        _bmb_cap(r, draw)

    def bomb_now():
        if bomb is not None:
            _bmb_bomb(draw, bomb[0], bomb[1], 4.0, t, lean=hs if not (d and p.ready) else -d)
        if flown is not None:
            k = 2.9 if r.back else 3.6
            if r.back:
                # going away up past his cap: smaller, a short trail of sparks back toward his hand
                comet(draw, flown[0] + hs * 0.6, flown[1] + 3.4, -100.0 + hs * 22.0, 6.0, 1.3,
                      (BMB_SPARK_RIM, BMB_SPARK, (255, 240, 190)), rim=BMB_SPARK_RIM, strength=0.8)
            _bmb_bomb(draw, flown[0], flown[1], k, 0, lean=hs, short=0.4)

    # --- behind the body ---
    if d:
        _bmb_rack(r, draw)
        other_arm()
    elif r.back:
        other_arm()
    rig_legs(r, draw, BMB_PANTS, BMB_BOOT)
    rig_torso(r, draw, BMB_JACKET)
    _bmb_vest(r, draw, t)
    rig_belt(r, draw, (96, 72, 52), buckle=BMB_TRIM)
    if d:
        throw_arm()
        pauldron(r, draw, d, BMB_VEST, trim=BMB_TRIM, size=0.95, tiers=2)
        if p.ready:
            face()
            bomb_now()
            palm_hand()
        else:
            face()
            trail()
            bomb_now()
            palm_hand()
        return
    if r.back:
        throw_arm()
        for side in (-1, 1):
            pauldron(r, draw, side, BMB_VEST, trim=BMB_TRIM, size=0.95, tiers=2)
        _bmb_rack(r, draw)
        face()
        bomb_now()
        palm_hand()
        return
    other_arm()
    throw_arm()
    for side in (-1, 1):
        pauldron(r, draw, side, BMB_VEST, trim=BMB_TRIM, size=0.95, tiers=2)
    face()
    trail()
    bomb_now()
    palm_hand()


# ===================================================================
# SENTINEL (69) -- a steel helm with a T of light, and a shield that shoots
#
# A guardian in plate: a steel helm with a blue fin from brow to nape and a
# dark T for a visor with his eyes alight in it, plate of a deep blue rimmed
# in pale steel, a big plate on each shoulder, a skirt of tassets, a steel
# breastplate with a diamond of light at its heart and on his back the pack
# that powers it all. On his arm the hex shield, a pane of light with an
# emitter at its heart: it is his weapon as well as his guard. The game's
# laser that ricochets (a short teal bolt) is fired through it.
#
# He is never still (sprite_base, "Poses"). Standing, a sheen crosses the
# shield and back, the diamond on his chest and the emitter pulse, and he
# breathes. To fire he braces the shield up before him, its emitter
# charging ("ready"), and punches it forward as the laser leaves its face
# ("strike"; at us, a ball of the light on the shield; from behind, the bolt
# going away past his helm).
# ===================================================================

SEN_ARMOR = (60, 82, 142)
SEN_STEEL = (196, 206, 226)
SEN_GLOW = (100, 210, 255)
SEN_DARK = (26, 32, 56)
SEN_PANE = (132, 214, 255)
SEN_HOT = (236, 252, 255)
SEN_TASSET = (48, 66, 118)          # the plate skirt: a step under the armour, so it is a shape and not a stripe
SEN_SHOT = ((40, 196, 204), (128, 250, 240), (236, 255, 252))     # his laser, the game's teal (laserBolt 0.3, 0.95, 0.9)
SEN_SHOT_RIM = (18, 104, 124)


def _sen_shield(draw, x, y, rx, ry, t=None, core=0.0):
    """The hex shield, point up: a pane of light with a paler heart and a hard bright rim, an
    emitter at its heart (`core`: 0 idle, up to 1 charged), and a sheen that crosses it from one
    side to the other as he stands (`t`, 0 to 2: played 0, 1, 2, 1, it goes and comes back).
    Seen edge on (in profile) it is the same with a small rx."""
    def hexagon(k, dx=0.0, dy=0.0):
        return Poly([(x + dx + rx * k * math.cos(math.radians(a)), y + dy + ry * k * math.sin(math.radians(a)))
                     for a in range(30, 390, 60)])
    layer = draw.sub()
    cel(layer, hexagon(1.0), SEN_PANE, sh=None, line_color=(44, 150, 226), lw=1.1)
    hexagon(0.62).draw(layer, fill=(202, 242, 255))
    if t is not None:
        u = (-0.5, 0.0, 0.5)[t]
        band = Poly([(x + rx * (u - 0.22), y + ry), (x + rx * (u + 0.04), y + ry), (x + rx * (u + 0.34), y - ry),
                     (x + rx * (u + 0.08), y - ry)])
        m = draw.sub()
        hexagon(0.94).draw(m, fill=(255, 255, 255))
        sheen = draw.sub()
        band.draw(sheen, fill=(246, 254, 255))
        layer.merge(sheen, clip=m)
    # light, not plate: a little of what is behind it shows through
    layer._img.putalpha(layer._img.getchannel("A").point(lambda v: v * 236 // 255))
    draw.merge(layer)
    k = min(rx, ry) / 8.0
    if core:
        glow(draw, x, y, 6.5 * k + 3.0 * core, SEN_GLOW, 0.6 + 0.4 * core)
    cel(draw, hexagon(0.26), SEN_HOT if core else SEN_GLOW, sh=None, line_color=(44, 150, 226), lw=0.8)


def _sen_tassets(r, draw):
    """A skirt of plates under the belt: plain, the belt's rim the only line of steel there."""
    cx, d, wy, hy = r.cx, r.d, r.waist_y, r.hip_y
    top, bot = wy + 2.2, hy + 1.8
    if d:
        for k, (u0, u1) in enumerate(((-4.4, 0.2), (0.0, 4.8))):
            sw = r.wind * 0.3
            cel(draw, Poly([(cx + d * u0, top), (cx + d * u1, top), (cx + d * (u1 + 0.8) - d * sw, bot),
                            (cx + d * (u0 - 0.4) - d * sw, bot - 0.6)]), SEN_TASSET if k else shade(SEN_TASSET, 0.7),
                sh=(0.6, 0.4), lw=0.8)
        return
    w = r.hip_w + 0.4
    for u0, u1 in ((-w, -w / 3.0), (-w / 3.0 - 0.2, w / 3.0 + 0.2), (w / 3.0, w)):
        cel(draw, Poly([(cx + u0, top), (cx + u1, top), (cx + u1 + (0.8 if u1 > 0 else 0.0), bot - (0.8 if abs(u0) < 1 else 0.0)),
                        (cx + u0 - (0.8 if u0 < 0 else 0.0), bot - (0.8 if abs(u0) < 1 else 0.0))]),
            SEN_TASSET, sh=(0.8, 0.4), lw=0.8)


def _sen_helm(r, draw):
    """A steel helm that is plainly a helm: a blue crest fin from brow to nape, a blue jaw
    and neck guard, and a wide dark T with the eyes alight in it."""
    from sprite_base import clipped
    d = r.d
    hx, hy, rx, ry = r.hx, r.head_cy, r.head_rx, r.head_ry
    sx, srx, sry = hx - d * 0.4, rx + 0.8, ry + 0.8
    shell = Ell(sx, hy, srx, sry)
    if d:
        # the fin in profile: a blade behind the dome, rising from the brow to its height over
        # the back of the crown and cut off short above the nape
        outer, inner = [], []
        for a, k in ((326, 0.0), (312, 1.5), (296, 3.2), (278, 4.7), (260, 5.7), (244, 5.9), (230, 5.2), (218, 3.6), (211, 0.0)):
            a = math.radians(a if d > 0 else 180 - a)
            outer.append((sx + (srx + k) * math.cos(a), hy + (sry + k) * math.sin(a)))
            inner.append((sx + (srx - 1.0) * math.cos(a), hy + (sry - 1.0) * math.sin(a)))
        cel(draw, Poly(outer + inner[::-1]), SEN_ARMOR, sh=(0.7, 0.0), hi=(0.0, 0.8))
    jaw = Poly([(sx - 20, hy + 4.8), (sx + 20, hy + 4.8), (sx + 20, hy + 20), (sx - 20, hy + 20)])
    jaw_dark = Poly(arc_pts(sx, hy, srx + 1, sry + 1, 22, 120, 16) + arc_pts(sx - 1.8, hy - 1.4, srx, sry, 120, 31, 16))
    cel(draw, shell, SEN_STEEL, sh=(1.6, 1.2), hi=(0.9, 0.9),
        regions=[(jaw, SEN_ARMOR), (jaw_dark, shade(SEN_ARMOR))])
    stroke(draw, [(sx - srx * 0.72, hy + 4.8), (sx + srx * 0.72, hy + 4.8)], 0.7, ink(SEN_ARMOR))
    if not d:
        # the fin head-on and from behind: edge-on, a blade over the crown (and down the back)
        low = hy + 1.0 if r.back else hy - 3.4
        cel(draw, Poly([(hx - 1.8, low), (hx + 1.8, low), (hx + 2.9, hy - ry - 4.0), (hx + 1.9, hy - ry - 5.0),
                        (hx - 1.9, hy - ry - 5.0), (hx - 2.9, hy - ry - 4.0)]), SEN_ARMOR, sh=(0.8, 0.0), hi=(0.7, 0.0))
    if r.back:
        return

    def visor(l):
        if d:
            x0, x1 = sorted((hx - d * 3.4, hx + d * (rx + 3.0)))
            RRect(x0, hy - 1.3, x1, hy + 3.5, 1.4).draw(l, fill=SEN_DARK)
            RRect(hx + d * 5.8 - 1.6, hy + 2.6, hx + d * 5.8 + 1.6, hy + 9.0, 0.8).draw(l, fill=SEN_DARK)
        else:
            RRect(hx - rx + 1.2, hy - 1.3, hx + rx - 1.2, hy + 3.5, 1.4).draw(l, fill=SEN_DARK)
            RRect(hx - 1.9, hy + 2.6, hx + 1.9, hy + 9.0, 0.8).draw(l, fill=SEN_DARK)
    clipped(draw, shell, visor)
    for ex, w in (((hx - 4.7, 2.0), (hx + 4.7, 2.0)) if not d else ((hx + d * 1.6, 2.0), (hx + d * 9.2, 1.3))):
        RRect(ex - w, hy - 0.4, ex + w, hy + 2.6, 1.0).draw(draw, fill=SEN_GLOW)
        Ell(ex - w * 0.3, hy + 0.5, 0.65, 0.65).draw(draw, fill=(255, 255, 255))


def draw_sentinel(draw, ox, oy, direction, frame):
    p = pose()
    r = rig(ox, oy, direction, frame, build=1.26, main=0)          # he places his own arms
    d, cx, sy, b = r.d, r.cx, r.sh_y, r.breath
    t = frame if p.kind == "walk" else p.t
    ss = (-1 if not r.back else 1) if not d else d                  # the shield arm
    free = -ss
    sheen = None if p.acting else (t if not p.walking else None)
    core = 1.0 if p.acting else 0.0

    # --- where the shield is, by pose: (x, y, rx, ry), and the hand that holds it ---
    shot = None
    if d:
        if p.ready:
            pane, grip = (cx + d * 10.4, sy + 3.0, 6.4, 10.2), (cx + d * 6.4, sy + 3.6)
        elif p.strike:
            pane, grip = (cx + d * 11.6, sy + 3.2, 6.6, 10.4), (cx + d * 8.0, sy + 3.8)
            shot = "ahead"
        else:
            pane, grip = (cx + d * 9.4, r.hip_y - 5.6 - b * 0.4, 6.0, 9.6), (cx + d * 4.8, r.hip_y - 4.6 - b * 0.4)
        other = None
    elif r.back:
        if p.acting:
            pane, grip = (cx + ss * 12.0, sy - 2.4, 7.2, 8.6), (cx + ss * 9.0, sy + 1.8)
            other = (cx + free * (r.sh_w + 3.2), sy + 4.4)
            shot = "away" if p.strike else None
        else:
            pane = (cx + ss * (r.sh_w + 4.8), r.hip_y - 5.4 - b * 0.4, 7.6, 8.8)
            grip, other = (cx + ss * (r.sh_w + 2.6), r.hip_y - 2.8 - b * 0.4), None
    else:
        if p.ready:
            pane, grip = (cx + ss * 4.4, sy + 3.8, 8.0, 9.2), (cx + ss * 3.4, sy + 5.0)
            other = (cx + free * (r.sh_w + 3.6), sy + 5.0)
        elif p.strike:
            pane, grip = (cx + ss * 4.0, sy + 3.0, 8.8, 10.0), (cx + ss * 3.0, sy + 4.0)
            other = (cx + free * (r.sh_w + 4.6), sy + 1.6)
            shot = "at us"
        else:
            pane = (cx + ss * (r.sh_w + 4.8), r.hip_y - 5.4 - b * 0.4, 7.6, 8.8)
            grip, other = (cx + ss * (r.sh_w + 2.6), r.hip_y - 2.8 - b * 0.4), None

    def shield():
        _sen_shield(draw, pane[0], pane[1], pane[2], pane[3], sheen, core)

    def shield_arm():
        rig_arm_to(r, draw, ss, grip[0], grip[1], SEN_ARMOR, SEN_STEEL, hand=False, hand_r=2.5, stretch=1.5)

    def free_arm():
        if other is None:
            h = hand_at(r, free)
            rig_arm_to(r, draw, free, h[0], h[1], SEN_ARMOR, SEN_STEEL, hand_r=2.5)
        else:
            rig_arm_to(r, draw, free, other[0], other[1], SEN_ARMOR, SEN_STEEL, hand_r=2.5, stretch=1.5)

    def plates(sides):
        for side in sides:
            pauldron(r, draw, side, SEN_ARMOR, trim=SEN_STEEL, size=1.12, tiers=2, drop=1.2 if not d else 0.6,
                     out=1.6 if not d else 0.4)

    def chest():
        if r.back:
            cel(draw, RRect(cx - 5.2, sy - 0.6, cx + 5.2, sy + 6.6, 1.4), SEN_STEEL, sh=(0.8, 0.8), hi=(0.5, 0.5))
            hexa = [(cx + 2.9 * math.cos(math.radians(a)), sy + 3.0 + 2.9 * math.sin(math.radians(a))) for a in range(30, 390, 60)]
            cel(draw, Poly(hexa), SEN_HOT if (p.acting or t == 2) else SEN_GLOW, sh=None, line_color=ink(SEN_ARMOR), lw=0.7)
            return
        px = cx + d * 1.6
        cel(draw, RRect(px - 5.0, sy - 0.8, px + 5.0, sy + 5.6, 1.4), SEN_STEEL, sh=(0.8, 0.8), hi=(0.5, 0.5))
        if t == 2 or p.acting:
            glow(draw, px, sy + 2.4, 4.4, SEN_GLOW, 0.7)
        cel(draw, Poly([(px, sy + 0.2), (px + 2.9, sy + 2.4), (px, sy + 4.6), (px - 2.9, sy + 2.4)]),
            SEN_HOT if (t == 2 or p.acting) else SEN_GLOW, sh=None, lw=0.6)
        Ell(px - 0.5, sy + 1.9, 0.7, 0.7).draw(draw, fill=(255, 255, 255))

    def the_shot():
        if shot == "ahead":
            x0 = pane[0] + d * 1.0
            burst(draw, pane[0], pane[1], 6.4, SEN_SHOT[1], points=6, rot=0.0, rim=SEN_SHOT_RIM, fat=1.5)
            gout(draw, x0, pane[1], 0.0 if d > 0 else 180.0, 10.0, 2.5, SEN_SHOT, rim=SEN_SHOT_RIM)
        elif shot == "at us":
            burst(draw, pane[0], pane[1] + 0.6, 9.0, SEN_SHOT[1], points=8, rot=22.0, rim=SEN_SHOT_RIM, fat=1.5)
            flare(draw, pane[0] + 0.6, pane[1] + 0.8, 3.6, SEN_SHOT, rim=SEN_SHOT_RIM)
        elif shot == "away":
            q = beside_head(r, ss, up=7.0, out=2.6)
            comet(draw, q[0], q[1] - 2.0, -90.0 + ss * 14.0, 7.0, 1.8, SEN_SHOT, rim=SEN_SHOT_RIM)
            burst(draw, pane[0] + ss * 2.0, pane[1] - pane[3] + 1.0, 4.8, SEN_SHOT[1], points=6, rim=SEN_SHOT_RIM, fat=1.4)

    # --- behind the body ---
    if r.back:
        shield()                                    # held before him: his own arm and side are in its way
        if p.acting:
            shield_arm()
    if d:
        free_arm()
    rig_legs(r, draw, SEN_ARMOR, SEN_STEEL, width=1.15)
    _sen_tassets(r, draw)
    rig_torso(r, draw, SEN_ARMOR)
    chest()
    rig_belt(r, draw, shade(SEN_ARMOR, 1.6), buckle=SEN_GLOW)
    if d:
        shield_arm()
        plates((d,))
        _sen_helm(r, draw)
        rig_hand_at(r, draw, ss, grip, SEN_STEEL, hand_r=2.5)
        shield()
        the_shot()
        return
    if r.back:
        if not p.acting:
            shield_arm()
        free_arm()
        plates((-1, 1))
        _sen_helm(r, draw)
        if not p.acting:
            rig_hand_at(r, draw, ss, grip, SEN_STEEL, hand_r=2.5)
        the_shot()
        return
    free_arm()
    shield_arm()
    plates((-1, 1))
    _sen_helm(r, draw)
    rig_hand_at(r, draw, ss, grip, SEN_STEEL, hand_r=2.5)
    shield()
    the_shot()


# ===================================================================
# PILOT (70) -- a leather flying cap, a white scarf, wings and twin guns
#
# The flyer whose red biplane makes the strafing run, on foot: a leather
# flying helmet with goggles on its brow, fleece at its ear flaps and his
# collar, a brown flying jacket, the white scarf wound at his throat with
# its two tails streaming, and strapped to his back a wing pack, a pair of
# little red biplane wings with struts between them and a propeller at the
# hub. In each hand a pistol: the game's twin tracers are his two guns
# fired together, yellow.
#
# He is never still (sprite_base, "Poses"). Standing, his guns are held low
# and out, the scarf's tails flutter, the propeller turns and a glint crosses
# his goggles. He fires both guns together, levelled (at us head-on, seen end
# on), a yellow flash at each muzzle ("strike"), then kicks them up with the
# shot, smoke where the flashes were ("ready"). From behind his flashes show
# past his shoulders, over the wings.
# ===================================================================

PIL_JACKET = (166, 112, 66)
PIL_CAP = (122, 78, 50)             # the helmet a darker leather than the jacket, so head and body are two shapes
PIL_FUR = (238, 214, 168)
PIL_SCARF = (250, 250, 252)
PIL_SCARF_SH = (198, 212, 236)
PIL_PANTS = (124, 118, 94)
PIL_GLOVE = (100, 70, 52)
PIL_RED = (214, 58, 52)             # the wing pack: the biplane's red
PIL_STRUT = (92, 64, 48)
PIL_GUN = (74, 78, 96)
PIL_BRASS = (226, 186, 96)
PIL_FLASH = (255, 214, 72)          # his tracers' yellow (drawTwinTracers, 0xFFD23F)
PIL_FLASH_RIM = (186, 104, 18)
PIL_SMOKE = (228, 226, 232)


def _pil_tail(draw, pts, widths, lit_side=True):
    """One tail of the scarf: a ribbon wide enough to be white cloth and not its own ink
    line, ending in a swallow's fork."""
    from sprite_base import limb_pts
    edge = limb_pts(pts, widths, cap=False)
    n = len(pts)
    (x1, y1), (x0, y0) = pts[-1], pts[-2]
    ln = math.hypot(x1 - x0, y1 - y0) or 1.0
    notch = (x1 - (x1 - x0) / ln * 2.4, y1 - (y1 - y0) / ln * 2.4)
    shape = Poly(edge[:n] + [notch] + edge[n:])
    cel(draw, shape, PIL_SCARF if lit_side else PIL_SCARF_SH, sh=(0.0, 1.0), tone=PIL_SCARF_SH if lit_side else shade(PIL_SCARF_SH, 0.6))


def _pil_cap(r, draw):
    """The leather flying helmet: over the ears and down the back of the head to the collar,
    an ear flap tipped with fleece each side, a seam over the crown."""
    d = r.d
    hx, hy, rx, ry = r.hx, r.head_cy, r.head_rx, r.head_ry
    ocx, ocy, orx, ory = hx - d * 0.4, hy - 0.8, rx + 1.2, ry + 0.8
    seam = shade(PIL_CAP, 1.4)
    if r.back:
        cel(draw, Poly(arc_pts(ocx, ocy, orx, ory, 150, 390, 34) + [(hx + 7.4, hy + 9.6), (hx - 7.4, hy + 9.6)]), PIL_CAP,
            sh=(1.4, 1.0), hi=(0.6, 0.6))
        stroke(draw, [(hx, hy - ry - 0.2), (hx, hy + 8.6)], 0.7, seam)
    elif d:
        dome = arc_pts(0.0, 0.0, orx, ory, 180, 360, 26)
        local = [(u - 0.4, v) for (u, v) in dome] + [(orx - 0.4, -0.8), (-0.6, -0.8), (-1.0, 6.2), (-4.2, 10.0), (-8.4, 10.2),
                                                     (-11.9, 7.6), (-13.7, 3.8)]
        cel(draw, Poly([(hx + d * u, ocy + v) for (u, v) in local]), PIL_CAP, sh=(1.4, 1.0), hi=(0.6, 0.6))
        stroke(draw, [(hx - d * 0.4, hy - ry - 0.4), (hx - d * 3.4, hy - 2.0)], 0.7, seam)
    else:
        dome = arc_pts(ocx, ocy, orx, ory, 182, 358, 26)
        cel(draw, Poly(dome + [(hx + rx + 1.3, hy - 1.6), (hx - rx - 1.3, hy - 1.6)]), PIL_CAP, sh=(1.4, 1.0), hi=(0.6, 0.6))
        stroke(draw, [(hx, hy - ry - 0.4), (hx, hy - 2.0)], 0.7, seam)
    for s2 in ((-1, 1) if not d else (-d,)):
        fx = hx + s2 * (rx + 0.2) if not d else hx - d * 3.8
        cel(draw, RRect(fx - 2.3, hy - 3.0, fx + 2.3, hy + 5.8, 1.8), PIL_CAP, sh=(0.5, 0.5))
        cel(draw, Ell(fx, hy + 6.2, 2.3, 1.5), PIL_FUR, sh=(0.0, 0.5), lw=0.6)
    # the goggles on the brow, their strap right round the cap
    band = (70, 60, 56)
    if d:
        stroke(draw, [(hx - d * (rx + 0.2), hy - 3.6), (hx + d * (rx + 0.6), hy - 4.6)], 1.1, band)
    else:
        stroke(draw, [(hx - rx - 0.6, hy - 4.2), (hx + rx + 0.6, hy - 4.2)], 1.1, band)
    if r.back:
        return
    for k in ((-3.2, 3.2) if not d else (d * 4.4,)):
        gx = hx + k + d * 1.4
        cel(draw, Ell(gx, hy - 4.6, 2.8, 2.4), (214, 200, 150), sh=None)
        cel(draw, Ell(gx, hy - 4.6, 1.8, 1.5), (140, 210, 240), sh=None, line=False)
        Ell(gx - 0.6, hy - 5.1, 0.6, 0.6).draw(draw, fill=(255, 255, 255))


def _pil_gun(draw, at, ang, near=True, end_on=False):
    """A pistol gripped at `at` and pointing along `ang`: a dark barrel and slide, a brass band at
    its muzzle, a wooden grip. End on (pointing at us) it is its muzzle, an oval with the bore
    dark in it, over the top of the slide. Says where its muzzle is."""
    gun = PIL_GUN if near else shade(PIL_GUN, 0.5)
    line = shade(PIL_GUN, 2.0)
    if end_on:
        x, y = at
        cel(draw, RRect(x - 1.6, y - 2.6, x + 1.6, y + 0.4, 0.8), gun, sh=None, line_color=line, lw=0.8)
        cel(draw, Ell(x, y + 0.8, 1.9, 1.5), PIL_BRASS, sh=None, line_color=line, lw=0.8)
        Ell(x, y + 0.9, 0.9, 0.7).draw(draw, fill=(30, 28, 36))
        return (x, y + 0.8)
    flip = 1.0 if math.cos(math.radians(ang)) >= 0 else -1.0

    def on(pts):
        return xform(pts, at[0], at[1], ang, 1.0, flip)
    cel(draw, Poly(on([(-0.8, 0.2), (1.0, 0.2), (0.4, 3.8), (-1.6, 3.4)])), (122, 84, 56) if near else shade((122, 84, 56), 0.5),
        sh=None, line_color=line, lw=0.8)
    cel(draw, Poly(on([(-1.4, -1.4), (6.2, -1.4), (6.2, 0.4), (-1.4, 0.7)])), gun, sh=None, line_color=line, lw=0.8)
    cel(draw, Poly(on([(5.0, -1.6), (6.6, -1.6), (6.6, 0.6), (5.0, 0.6)])), PIL_BRASS if near else shade(PIL_BRASS, 0.6),
        sh=None, line_color=line, lw=0.6)
    stroke(draw, on([(-0.8, -0.9), (4.6, -0.9)]), 0.5, lit(gun, 1.4))
    return on([(6.8, -0.5)])[0]


def _pil_wings(r, draw, t):
    """The wing pack: a broad red wing either side of a hub, its tip rounded and lifted, swept back a
    little, a pale roundel near the tip. Head-on and from behind they stand out past his shoulders;
    in profile one comes at us and one goes away, and what shows is the near one's root at his back.
    From behind the hub has its propeller, turning (`t`)."""
    cx, sy, d = r.cx, r.sh_y, r.d
    if d:
        # the near wing coming at us from his back: its root, and its tip foreshortened low and behind
        bx = cx - d * 3.6
        wing = Poly([(bx + d * 1.4, sy - 1.6), (bx - d * 5.4, sy - 3.4), (bx - d * 10.6, sy - 1.0), (bx - d * 11.4, sy + 2.6),
                     (bx - d * 8.0, sy + 5.0), (bx + d * 1.2, sy + 3.6)])
        cel(draw, wing, PIL_RED, sh=(0.0, 1.0), hi=(0.0, 0.6))
        cel(draw, Ell(bx - d * 7.4, sy + 1.0, 1.9, 1.4), PIL_SCARF, sh=None, lw=0.6)
        Ell(bx - d * 7.4, sy + 1.0, 0.8, 0.6).draw(draw, fill=(60, 96, 190))
        return
    for s in (-1, 1):
        root, tip = cx + s * 3.0, cx + s * 20.0
        pts = [(root, sy - 2.6), (cx + s * 12.0, sy - 4.0), (cx + s * 18.0, sy - 5.0), (tip, sy - 3.6), (cx + s * 19.8, sy - 1.2),
               (cx + s * 17.0, sy + 0.4), (cx + s * 10.0, sy + 2.2), (root, sy + 3.6)]
        cel(draw, Poly(pts), PIL_RED, sh=(0.0, 1.1), hi=(0.0, 0.7))
        stroke(draw, [(cx + s * 9.0, sy - 3.2), (cx + s * 9.4, sy + 2.0)], 0.6, shade(PIL_RED, 1.4))
        rx_, ry_ = cx + s * 15.4, sy - 2.0
        cel(draw, Ell(rx_, ry_, 1.9, 1.4), PIL_SCARF, sh=None, lw=0.6)
        Ell(rx_, ry_, 0.8, 0.6).draw(draw, fill=(60, 96, 190))
    if r.back:
        hub = (cx, sy + 2.6)
        cel(draw, Ell(hub[0], hub[1], 3.8, 3.6), PIL_CAP, sh=(0.6, 0.6), hi=(0.4, 0.4))
        layer = draw.sub()
        Ell(hub[0], hub[1], 6.8, 6.4).draw(layer, fill=(236, 236, 240, 70))
        for k in range(2):
            a = math.radians(t * 30.0 + k * 180.0 + 20.0)
            Poly([(hub[0] + math.cos(a + 0.22) * 1.2, hub[1] + math.sin(a + 0.22) * 1.2),
                  (hub[0] + math.cos(a + 0.14) * 6.6, hub[1] + math.sin(a + 0.14) * 6.2),
                  (hub[0] + math.cos(a - 0.14) * 6.6, hub[1] + math.sin(a - 0.14) * 6.2),
                  (hub[0] + math.cos(a - 0.22) * 1.2, hub[1] + math.sin(a - 0.22) * 1.2)]).draw(layer, fill=(122, 84, 56, 235))
        draw.merge(layer)
        cel(draw, Ell(hub[0], hub[1], 1.5, 1.5), PIL_BRASS, sh=None, lw=0.7)


def _pil_scarf(r, draw, wind):
    """The two tails of the scarf, streaming out behind him (to the side head-on; down his back,
    blown aside, when he walks away), flapping with `wind`."""
    cx, d = r.cx, r.d
    y0 = r.sh_y - 1.8
    w = wind
    if r.back:
        _pil_tail(draw, [(cx + 1.6, y0 + 1.0), (cx + 5.6 + w * 0.6, y0 + 4.0), (cx + 9.4 - w * 0.8, y0 + 8.4)],
                  [1.9, 2.2, 2.0], lit_side=False)
        _pil_tail(draw, [(cx - 0.6, y0 + 1.0), (cx + 4.4 + w * 0.9, y0 + 6.2), (cx + 7.4 - w * 0.9, y0 + 12.2)], [2.2, 2.6, 2.3])
        cel(draw, Ell(cx, y0 + 0.8, 2.6, 2.0), PIL_SCARF, sh=(0.0, 0.6), tone=PIL_SCARF_SH)
        return
    s = -1 if not d else -d
    bx = cx + s * (4.2 if not d else 2.6)
    _pil_tail(draw, [(bx, y0 + 2.0), (bx + s * 4.6, y0 + 4.2 - w * 0.9), (bx + s * 9.4, y0 + 3.6 + w * 0.9)],
              [1.9, 2.2, 2.0], lit_side=False)
    _pil_tail(draw, [(bx, y0 + 0.2), (bx + s * 5.0, y0 - 1.6 + w), (bx + s * 10.4, y0 + 0.8 - w),
                     (bx + s * 15.0, y0 - 1.2 + w * 0.6)], [2.2, 2.7, 2.7, 2.4])


def draw_pilot(draw, ox, oy, direction, frame):
    p = pose()
    r = rig(ox, oy, direction, frame, build=1.05, main=0)         # a gun in each hand, placed by hand
    d, cx, sy, b = r.d, r.cx, r.sh_y, r.breath
    t = frame if p.kind == "walk" else p.t
    wind = (0.0, 1.0, 0.0, -1.0)[frame] if p.walking else ((-0.6, 0.4, 1.0)[p.t] if p.idle else (1.0 if p.strike else -0.6))
    kick = -16.0 if p.ready else 0.0

    # --- where each hand is and how its gun lies, by pose: (hand, angle, end on) for each side ---
    guns = {}
    flashes = "muzzle" if p.strike else ("smoke" if p.ready else None)
    if d:
        for side in (d, -d):
            near = side == d
            if p.acting:
                hand = (cx + d * (8.8 if near else 7.6), sy + (3.4 if near else 1.0) - (1.4 if p.ready else 0.0))
                ang = kick if d > 0 else 180.0 - kick
            else:
                hand = (cx + d * (3.0 if near else 1.6), r.hip_y - 2.4 - b * 0.5 - (0.0 if near else 0.8))
                ang = 66.0 if d > 0 else 114.0
            guns[side] = (hand, ang, False)
    elif r.back:
        for side in (-1, 1):
            if p.acting:
                guns[side] = ((cx + side * 6.4, sy + 4.0), None, None)
            else:
                guns[side] = ((cx + side * (r.sh_w + 3.0), r.hip_y - 2.6 - b * 0.5), 90.0 - side * 34.0, False)
    else:
        for side in (-1, 1):
            if p.strike:
                guns[side] = ((cx + side * 5.4, sy + 5.0), None, True)
            elif p.ready:
                guns[side] = ((cx + side * (r.sh_w + 3.0), sy + 1.4), -90.0 + side * 30.0, False)
            else:
                guns[side] = ((cx + side * (r.sh_w + 3.0), r.hip_y - 2.6 - b * 0.5), 90.0 - side * 34.0, False)

    def arm(side):
        hand = guns[side][0]
        rig_arm_to(r, draw, side, hand[0], hand[1], PIL_JACKET, PIL_GLOVE, hand=False, stretch=1.4)

    def gun(side):
        hand, ang, end = guns[side]
        if ang is None and end is None:
            return None
        m = _pil_gun(draw, hand, ang if ang is not None else 90.0, near=r.near(side), end_on=bool(end))
        rig_hand_at(r, draw, side, (hand[0], hand[1] + (1.2 if end else 0.0)), PIL_GLOVE)
        return m

    def mark(m, big=4.6):
        if flashes == "muzzle":
            burst(draw, m[0], m[1], big, PIL_FLASH, points=6, rot=22.0, rim=PIL_FLASH_RIM, fat=1.3)
        elif flashes == "smoke":
            puff(draw, m[0] + (d * 0.6 if d else 0.0), m[1] - 2.2, 2.4, PIL_SMOKE, drift=1.0)

    def collar():
        blob(draw, [Ell(cx - 5.2, sy - 1.0, 4.6, 2.7), Ell(cx + 5.2, sy - 1.0, 4.6, 2.7), Ell(cx, sy - 0.4, 3.0, 2.2)] if not d else
             [Ell(cx - d * 1.2, sy - 1.0, 5.4, 2.6)], PIL_FUR, sh=(0.5, 0.8), tone=shade(PIL_FUR, 0.9))
        y0 = sy - 1.8
        cel(draw, RRect(cx - 5.0, y0 - 1.4, cx + 5.0, y0 + 2.0, 1.5) if not d else RRect(cx - 3.8, y0 - 1.4, cx + 4.2, y0 + 2.0, 1.5),
            PIL_SCARF, sh=(0.0, 0.8), tone=PIL_SCARF_SH)

    def straps():
        """The wing pack's harness: two leather straps down his front, a brass buckle where they meet."""
        if d:
            stroke(draw, [(cx - d * 0.6, sy - 0.6), (cx + d * 2.4, r.waist_y + 0.4)], 1.3, PIL_STRUT)
            return
        if r.back:
            return
        for side in (-1, 1):
            stroke(draw, [(cx + side * 3.6, sy - 0.8), (cx + side * 1.2, sy + 4.8)], 1.3, PIL_STRUT)
        cel(draw, RRect(cx - 1.5, sy + 4.0, cx + 1.5, sy + 6.2, 0.5), PIL_BRASS, sh=(0.3, 0.3), lw=0.7)

    def face():
        head_skull(r, draw, SKIN)
        if not r.back:
            head_face(r, draw, SKIN, iris=(90, 130, 180), mood="sharp" if p.acting else "bright",
                      mouth="open" if p.strike else ("set" if p.ready else "smile"), brows=True, brow_color=(110, 70, 40))
            rig_hair(r, draw, (170, 104, 56), "short", hat=True, skin=SKIN)
        _pil_cap(r, draw)
        if not r.back and not p.acting:
            # a glint across the goggles, one lens then the other
            hx, hy = r.hx, r.head_cy
            g = p.t
            gx = (hx - 3.2, hx, hx + 3.2)[g] if not d else hx + d * (4.4 + 1.4) + (g - 1) * 0.8
            sparkle(draw, gx + 0.6, hy - 5.4, 1.5 if g != 1 else 1.1, (255, 255, 255))

    # --- behind the body ---
    if not r.back:
        if d:
            _pil_scarf(r, draw, wind)
            _pil_wings(r, draw, t)
        else:
            _pil_wings(r, draw, t)
            _pil_scarf(r, draw, wind)
    if d:
        arm(-d)
        mark(gun(-d), 3.6)
    elif r.back and p.acting:
        for side in (-1, 1):
            arm(side)
    rig_legs(r, draw, PIL_PANTS, (80, 60, 46))
    rig_torso(r, draw, PIL_JACKET)
    if not r.back:
        stroke(draw, [(cx + d * 1.6, sy - 1.0), (cx + d * 1.6, r.hip_y)], 0.6, shade(PIL_JACKET, 1.4))
    rig_belt(r, draw, (90, 64, 44), buckle=PIL_BRASS)
    straps()
    if d:
        arm(d)
        collar()
        face()
        mark(gun(d))
        return
    if r.back:
        if not p.acting:
            for side in (-1, 1):
                arm(side)
        collar()
        _pil_wings(r, draw, t)
        face()
        _pil_scarf(r, draw, wind)
        if not p.acting:
            for side in (-1, 1):
                gun(side)
        else:
            for side in (-1, 1):
                q = (cx + side * 13.2, sy - 6.4)
                if flashes == "muzzle":
                    burst(draw, q[0], q[1], 3.8, PIL_FLASH, points=6, rot=22.0, rim=PIL_FLASH_RIM, fat=1.3)
                else:
                    puff(draw, q[0], q[1] - 1.0, 2.3, PIL_SMOKE, drift=side * 0.6)
        return
    for side in (-1, 1):
        arm(side)
    collar()
    face()
    for side in (-1, 1):
        m = gun(side)
        if flashes:
            mark(m, 5.0)


# ===================================================================
# GLITCHER (71) -- chromatic ghosting, a slice of him slid loose, an X for an eye
#
# A kid in a purple hoodie who is a fault in the picture: his colours come
# apart at his edges (a cyan ghost on one side, a magenta on the other), a
# strip of him is torn loose and slid sideways with a block of colour where
# it tore, and one of his eyes is a magenta X that sits over his hair, as a
# fault on the screen and not a thing on his face. The hoodie carries the
# broken signal's two bars, and from behind the hood carries his X.
#
# He is never still (sprite_base, "Poses"): standing, the slip in him drifts
# further out and back and his ghosts with it, and the bars on his chest
# flicker by turns, one bold slip and never noise. He throws the game's data
# bolt, an arrow of green pixels, and it is made of him: his hand comes apart
# into pixels gathered by his cheek (behind him in profile) as a strip of his
# chest tears ("ready"), then his arm is flung out and the arrow flies from
# it, the hand still blocks, the top of his hood slid the other way
# ("strike"; from behind, the arrow going away past his hood).
# ===================================================================

GLI_HOOD = (138, 92, 222)
GLI_CYAN = (70, 240, 255)
GLI_MAG = (255, 60, 200)
GLI_HAIR = (60, 50, 90)
GLI_EYE = (120, 60, 200)
GLI_LEGS = (70, 60, 110)
GLI_BOLT = (104, 252, 180)          # his data bolt (drawDataBolt): the Hacker's green, paler than any grass, inked dark
# How far the two colour ghosts stand off him each frame of the walk, and how much one rides above
# the other: never nothing (they used to blink off on both strides)
_GLI_GHOST = ((2.6, 0.0), (1.9, 0.5), (3.0, -0.4), (2.1, -0.5))
# and standing, by the idle's step, and drawn back and thrown in the attack
_GLI_GHOST_IDLE = ((2.6, 0.0), (2.2, 0.3), (1.8, -0.3))
_GLI_GHOST_ACT = {"ready": (1.8, 0.0), "strike": (3.6, 0.5)}


def _gli_pixels(draw, x, y, k, t=0, spread=1.0):
    """A hand come apart into pixels: a few blocks of green, cyan and magenta about (x, y), each
    inked, set out a little differently by `t`. Big, few and square: a figure first, not noise."""
    cells = ((0.0, 0.0, GLI_BOLT), (1.6, -1.4, GLI_CYAN), (-1.5, 1.3, GLI_MAG), (1.4, 1.6, GLI_BOLT),
             (-1.7, -1.5, GLI_BOLT), (3.0, 0.2, GLI_CYAN))
    for i, (u, v, col) in enumerate(cells):
        if i == 5 and t % 2:
            u, v = -3.0, -0.2
        h = (1.05 if i == 0 else 0.8) * k
        px, py = x + u * spread * k, y + v * spread * k
        Poly([(px - h - 0.5, py - h - 0.5), (px + h + 0.5, py - h - 0.5), (px + h + 0.5, py + h + 0.5),
              (px - h - 0.5, py + h + 0.5)]).draw(draw, fill=HAK_BOLT_INK)
        Poly([(px - h, py - h), (px + h, py - h), (px + h, py + h), (px - h, py + h)]).draw(draw, fill=col)


def _gli_x(draw, x, y, k, w, ghost=1.0):
    """His mark: a magenta X with its cyan ghost a little to the left."""
    for col, dx in ((GLI_CYAN, -ghost), (GLI_MAG, 0.0)):
        stroke(draw, [(x + dx - k, y - k), (x + dx + k, y + k)], w, col)
        stroke(draw, [(x + dx + k, y - k), (x + dx - k, y + k)], w, col)


def _gli_tear(draw, y0, y1, dx):
    """Tear a strip of the picture loose and slide it sideways: everything drawn so far between
    y0 and y1 moves over by dx, which leaves a notch in one side of him and a step out of the other."""
    img, s = draw._img, draw._s
    top, bot = int(round(y0 * s)), int(round(y1 * s))
    strip = img.crop((0, top, img.size[0], bot))
    img.paste((0, 0, 0, 0), (0, top, img.size[0], bot))
    img.paste(strip, (int(round(dx * s)), top))


def _gli_bolt(draw, tip, ang, step=1.3):
    """The data bolt as the game flies it: the Hacker's arrow of pixels (`_HAK_PIX`), but each pixel a
    square turned with the arrow, as the game turns them (square to the screen, an arrow on a slant
    was a scatter of boxes, a green blob), on squares of ink."""
    a = math.radians(ang)
    ux, uy = math.cos(a), math.sin(a)

    def sq(al, ac, h, col):
        x = tip[0] + ux * (al - 3) * step - uy * ac * step
        y = tip[1] + uy * (al - 3) * step + ux * ac * step
        Poly([(x + (ux * i - uy * j) * h, y + (uy * i + ux * j) * h) for (i, j) in ((1, 1), (-1, 1), (-1, -1), (1, -1))]).draw(
            draw, fill=col)
    for (al, ac) in _HAK_PIX:
        sq(al, ac, step * 0.5 + 0.55, HAK_BOLT_INK)
    for (al, ac) in _HAK_PIX:
        sq(al, ac, step * 0.5 + 0.04, GLI_BOLT)
    for (al, ac) in _HAK_PIX:
        if ac == 0 and -1 <= al <= 2:
            sq(al, ac, step * 0.3, HAK_BOLT_HI)


def draw_glitcher(draw, ox, oy, direction, frame):
    from sprite_base import hood_shape, torso_shape
    p = pose()
    r = rig(ox, oy, direction, frame, build=0.96, main=0)         # the throwing arm is placed by hand
    d, cx, sy = r.d, r.cx, r.sh_y
    hy = r.head_cy
    t = frame if p.kind == "walk" else p.t
    hs = _hold_side(r)                                            # the hand that comes apart: the near one in profile
    if p.walking:
        gdx, gdy = _GLI_GHOST[frame]
    elif p.acting:
        gdx, gdy = _GLI_GHOST_ACT[p.kind]
    else:
        gdx, gdy = _GLI_GHOST_IDLE[p.t]

    # --- where the throwing hand is, by pose (None: it hangs as the rig has it) ---
    throw = None
    if p.ready:
        if d:
            throw = (cx - d * 7.2, sy + 1.4)
        else:
            throw = (cx + hs * (r.sh_w + 5.6), sy - 4.6)
    elif p.strike:
        if d:
            throw = (cx + d * 9.4, sy + 2.6)
        elif r.back:
            throw = (cx + hs * (r.sh_w + 4.0), sy - 3.0)
        else:
            throw = (cx + hs * (r.sh_w + 4.2), sy + 1.6)

    def arms(dr, rr, sleeve, glove, layer=None):
        for side in ((-1, 1) if not rr.d else (-rr.d, rr.d)):
            near = rr.near(side)
            if layer == "far" and (not rr.d or near):
                continue
            if layer == "near" and rr.d and not near:
                continue
            if side == hs and throw is not None:
                tx, ty = throw[0] + (rr.cx - cx), throw[1] + (rr.base_y - r.base_y)
                rig_arm_to(rr, dr, side, tx, ty, sleeve, glove, hand=False, stretch=1.5)
            else:
                h = hand_at(rr, side)
                rig_arm_to(rr, dr, side, h[0], h[1], sleeve, glove)

    def body(dr, rr, tint):
        rig_legs(rr, dr, tint, tint)
        rig_torso(rr, dr, tint)
        arms(dr, rr, tint, tint, layer="near" if rr.d else None)
        cel(dr, hood_shape(rr, drape=True), tint, sh=None)

    # the colour-separated ghosts, offset to either side
    for tint, (dx, dy) in ((GLI_CYAN, (-gdx, gdy)), (GLI_MAG, (gdx, -gdy))):
        layer = draw.sub()
        body(layer, rig(ox + dx, oy + dy, direction, frame, build=0.96, main=0), tint)
        layer._img.putalpha(layer._img.getchannel("A").point(lambda v: v * 150 // 255))
        draw.merge(layer)
    if d:
        arms(draw, r, GLI_HOOD, SKIN, layer="far")
    rig_legs(r, draw, GLI_LEGS, (240, 240, 250))
    rig_torso(r, draw, GLI_HOOD)
    # the print on his hoodie: two bars of a broken signal, on the chest and on the back, lit by turns
    shell = torso_shape(r)
    x0 = cx - 3.4 + d * 1.4
    for k, (w, col) in enumerate(((6.8, GLI_CYAN), (4.0, GLI_MAG))):
        y = sy + 3.3 + k * 2.7
        c = lit(col, 0.5) if (not p.walking and k == t % 2) else col
        clipped(draw, shell, lambda l, k=k, w=w, y=y, c=c: RRect(x0 + k * 1.2, y, x0 + k * 1.2 + w, y + 1.5, 0.2).draw(l, fill=c))
    arms(draw, r, GLI_HOOD, SKIN, layer="near" if d else None)
    head_skull(r, draw, SKIN)
    mark = None
    if not r.back:
        # the face by hand: his left eye is the X, and stays his left as he turns (head-on the
        # camera's right, the near eye walking left, the far one walking right). The X is a fault
        # in the picture, not a thing on his face, so it goes on over his hair.
        e1, e2, ey, mx, my = face_anchor(r)
        look = r.eye_look()
        mood = "sharp" if p.acting else "bright"
        if d > 0:
            ms_eye(draw, e1 + 1.1, ey, 4.2, 5.6, GLI_EYE, look, mood, None, SKIN, -d)
            mark = (e2 - 0.2, ey + 0.2, 1.6, 1.0, 0.7)
        elif d:
            ms_eye(draw, e2, ey, 3.0, 5.2, GLI_EYE, look, mood, None, SKIN, d)
            mark = (e1, ey + 0.2, 2.1, 1.2, 1.0)
        else:
            ms_eye(draw, e1, ey, 4.2, 5.6, GLI_EYE, look, mood, None, SKIN, -1)
            mark = (e2, ey + 0.2, 2.1, 1.2, 1.0)
        ms_mouth(draw, mx, my, "open" if p.strike else ("grin" if p.ready else "smirk"), SKIN, 0.8 if d else 1.0)
    rig_hair(r, draw, GLI_HAIR, "short", skin=SKIN)
    if mark:
        _gli_x(draw, *mark)
    rig_hood(r, draw, GLI_HOOD, opening=1.1)
    if r.back:
        # from behind the hood carries his mark
        _gli_x(draw, r.hx, hy - 0.6, 4.0, 1.7)
    # the glitch: a strip of him torn loose and slid sideways (one standing, drifting further out
    # and back as he idles; two on the move; one across his chest as he gathers the bolt, the top of
    # his hood the other way as it flies; never across his eyes, nor his legs, which torn are a
    # smudge). The first trails a block of the colour it tore toward, set against the end of the
    # strip (`reach` is how wide he is there), not loose beside him
    if p.walking:
        tears = (((hy - 10.0, hy - 7.2, 2.4, 10.7),),
                 ((sy + 1.4, sy + 4.4, -2.6, 8.2), (hy - 12.4, hy - 10.2, 1.8, 7.0)),
                 ((hy - 8.4, hy - 5.8, -2.4, 11.8), (r.waist_y + 0.2, r.waist_y + 3.0, 2.4, 8.0)),
                 ((r.waist_y - 1.6, r.waist_y + 1.2, 2.4, 8.0), (hy - 11.0, hy - 8.6, -2.0, 9.6)))[frame]
    elif p.ready:
        tears = ((sy + 1.6, sy + 4.6, -3.0, 8.2),)
    elif p.strike:
        tears = ((hy - 12.2, hy - 9.4, -3.0, 7.2),)
    else:
        tears = ((hy - 10.0, hy - 7.2, (2.4, 3.0, 3.6)[p.t], 10.7),)
    for i, (y0, y1, dx, reach) in enumerate(tears):
        _gli_tear(draw, y0, y1, dx)
        if i == 0:
            k = 1 if dx > 0 else -1
            bx = r.hx + k * (reach + abs(dx) - 0.4)
            cel(draw, RRect(min(bx, bx + k * 3.8), y0, max(bx, bx + k * 3.8), y1, 0.1), GLI_MAG if k > 0 else GLI_CYAN, sh=None, line=False)

    # --- the hand that comes apart, and the bolt it throws ---
    if throw is None:
        return
    if p.ready:
        _gli_pixels(draw, throw[0], throw[1], 1.0, t=1, spread=1.0)
        return
    _gli_pixels(draw, throw[0], throw[1], 0.9, t=0, spread=1.3)
    if d:
        tip = (cx + d * 23.2, sy + 1.6)
        _gli_bolt(draw, tip, 0.0 if d > 0 else 180.0, step=1.3)
        for k, u in enumerate((14.4, 16.6)):
            q = (cx + d * u, sy + 1.6 + (0.9 if k else -1.1))
            Poly([(q[0] - 0.7, q[1] - 0.7), (q[0] + 0.7, q[1] - 0.7), (q[0] + 0.7, q[1] + 0.7), (q[0] - 0.7, q[1] + 0.7)]).draw(
                draw, fill=GLI_BOLT)
    elif r.back:
        q = beside_head(r, hs, up=9.0, out=1.6)
        _gli_bolt(draw, (q[0] + hs * 0.6, q[1] - 5.0), -90.0, step=1.1)
    else:
        ang = 90.0 - hs * 80.0
        a = math.radians(ang)
        tip = (throw[0] + math.cos(a) * 11.6, throw[1] + math.sin(a) * 11.6)
        _gli_bolt(draw, tip, ang, step=1.3)


SCIFI_DRAW_FUNCTIONS = {
    'cyborg': draw_cyborg,
    'hacker': draw_hacker,
    'mechpilot': draw_mechpilot,
    'android': draw_android,
    'chronomancer': draw_chronomancer,
    'graviton': draw_graviton,
    'tesla': draw_tesla,
    'nanoswarm': draw_nanoswarm,
    'voidwalker': draw_voidwalker,
    'photon': draw_photon,
    'railgunner': draw_railgunner,
    'bombardier': draw_bombardier,
    'sentinel': draw_sentinel,
    'pilot': draw_pilot,
    'glitcher': draw_glitcher,
}


def main():
    for name, draw_func in SCIFI_DRAW_FUNCTIONS.items():
        generate_character(name, draw_func=draw_func)
    print(f"\nGenerated {len(SCIFI_DRAW_FUNCTIONS)} sci-fi character sprites.")


if __name__ == "__main__":
    main()
