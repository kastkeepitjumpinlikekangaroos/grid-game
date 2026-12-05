#!/usr/bin/env python3
"""Generate sprites/assassin.png -- the Assassin.

A MapleStory night lord in a fantasy MMO's rogue's dress: a ninja wrap over
the whole head with only a band of face and a pair of red eyes showing, a
steel brow plate on a pale headband knotted behind with two tails, a long red
scarf whose tails stream out behind, a dark violet gi with bound forearms and
shins, a short sword slung across his back (its hilt over his right shoulder,
its scabbard bound in pale cord: what his back carries), a big throwing star
in his left hand and a dagger held point down in his right.

He is never still (sprite_base, "Poses"): standing, the scarf's and the
headband's tails stir, and he turns the star in his fingers, a glint running
round its blades. To attack he throws it: the arm cocked back with the star by
his ear and the dagger across him on guard ("ready"), then flung right across
him, the star at his fingertips with its arc behind it, the dagger hand thrown
out the other way and his eyes alight ("strike").
"""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sprite_base import (
    SKIN, STEEL, Ell, Limb, Poly, RRect, arm_pts, arm_to, bez, blade, cel, clipped, face_anchor,
    generate_character, glow, hand_at, head_face, head_skull, ink, lit, rig, rig_arm_to, rig_arms, rig_belt,
    rig_hand, rig_hand_at, rig_legs, rig_torso, shade, slash, sparkle, stroke,
)

GI = (74, 58, 112)
WRAP = (172, 162, 194)
SCARF = (226, 52, 64)
IRIS = (214, 44, 64)
TABI = (46, 40, 58)
SAYA = (124, 106, 166)      # the scabbard: lighter than the gi it lies on, or his back is one dark shape
ARC = (228, 216, 255)       # the star's arc through the air: pale lilac, rimmed in violet
ARC_RIM = (112, 82, 196)


def _stir(r, p):
    """How far what hangs (the scarf's tails, the headband's) has swung: the stride walking, a
    slow stir with the breath standing, flung out in a throw."""
    if p.kind == "walk":
        return [0.0, 1.0, 0.0, -1.0][r.frame]
    if p.idle:
        return (0.0, 0.5, 1.0)[p.t]
    return -0.6 if p.strike else 0.4


def _scarf_tails(r, draw, wave, droop=0.0):
    """The two long tails, streaming away behind (or to one side head-on):
    broad ribbons, the under one shorter and in shade. `droop` lets them hang
    (drawn back to throw) or flies them straight out (in the throw)."""
    cx, d = r.cx, r.d
    y0 = r.sh_y - 2.0
    if d:
        s, bx = -d, cx - d * 3.0
    else:
        s = 1 if not r.back else -1
        bx = cx + s * 3.6
    under = [(bx, y0 + 1.4), (bx + s * 4.6, y0 + 3.6 - wave + droop * 0.5), (bx + s * 9.0, y0 + 5.6 + wave + droop),
             (bx + s * 11.8, y0 + 4.6 + wave * 0.5 + droop * 1.6)]
    over = [(bx, y0), (bx + s * 5.4, y0 - 0.4 + wave + droop * 0.4), (bx + s * 10.8, y0 + 0.8 - wave + droop),
            (bx + s * 15.2, y0 - 0.6 - wave * 0.4 + droop * 1.7)]
    cel(draw, Limb(under, [1.9, 2.1, 1.8, 0.6]), shade(SCARF, 0.7), sh=(0.0, 0.8))
    cel(draw, Limb(over, [2.0, 2.4, 2.1, 0.7]), SCARF, sh=(0.0, 0.9))


def _scarf_wrap(r, draw):
    cx, d, y = r.cx + r.lean * 0.8, r.d, r.sh_y - 2.0
    shape = RRect(cx - 7.2, y - 1.8, cx + 7.2, y + 2.0, 1.8) if not d else RRect(cx - 5.4, y - 1.8, cx + 5.8, y + 2.0, 1.8)
    cel(draw, shape, SCARF, sh=(0.8, 0.8))
    if not r.back:
        stroke(draw, [(cx - 5.0 if not d else cx - 3.6, y + 0.2), (cx + 5.0 if not d else cx + 4.0, y + 0.6)], 0.5,
               shade(SCARF, 1.2))


def _headband(r, draw, sway):
    """The band the brow plate is riveted to, round the head; from the side
    and behind, its knot and two tails."""
    hx, hy, rx, ry, d = r.hx, r.head_cy, r.head_rx, r.head_ry, r.d
    y0, y1 = hy - 6.0, hy - 2.7
    top = bez((hx - rx - 1, y0 + 0.9), (hx, y0 - 0.5), (hx + rx + 1, y0 + 0.9), 8)
    bottom = bez((hx + rx + 1, y1 + 0.9), (hx, y1 - 0.5), (hx - rx - 1, y1 + 0.9), 8)
    skull = Ell(hx, hy, rx - 0.5, ry - 0.5)

    def paint(l):
        Poly(top + bottom).draw(l, fill=WRAP)
        # its shadow side, then a line along each edge
        clipped(l, Poly(top + bottom), lambda m: Poly(
            [(hx + rx * 0.45, y0 - 2), (hx + rx + 2, y0 - 2), (hx + rx + 2, y1 + 3), (hx + rx * 0.62, y1 + 3)]).draw(
                m, fill=shade(WRAP)))
        stroke(l, top, 0.6, ink(WRAP))
        stroke(l, bottom, 0.6, ink(WRAP))

    clipped(draw, skull, paint)
    if r.front:
        return
    if d:
        kx, ky = hx - d * (rx - 0.2), hy - 3.9
        tails = [[(kx, ky), (kx - d * 3.6, ky + 1.6 + sway * 0.6), (kx - d * 6.2, ky + 4.8 + sway)],
                 [(kx, ky + 0.6), (kx - d * 2.2, ky + 3.4 - sway * 0.5), (kx - d * 3.6, ky + 7.0 - sway)]]
    else:
        kx, ky = hx, hy - 4.2
        tails = [[(kx - 0.6, ky), (kx - 2.6, ky + 3.4), (kx - 3.0 + sway, ky + 7.6)],
                 [(kx + 0.6, ky), (kx + 2.4, ky + 3.6), (kx + 3.4 + sway, ky + 6.6)]]
    for t in tails:
        cel(draw, Limb(t, [1.4, 1.3, 0.6]), WRAP, sh=(0.4, 0.5), lw=0.7)
    cel(draw, Ell(kx, ky + 0.2, 2.1, 1.9), WRAP, sh=(0.5, 0.5), lw=0.7)


def _head(r, draw, sway, fierce=False):
    hx, hy, rx, ry, d = r.hx, r.head_cy, r.head_rx, r.head_ry, r.d
    head_skull(r, draw, GI, ears=False)
    _headband(r, draw, sway)
    if r.back:
        return
    # the band of face the wrap leaves open
    if d:
        band = RRect(hx - d * 1.6 - 3.4, hy - 1.9, hx + d * rx + 0.4, hy + 5.4, 2.2) if d > 0 else \
            RRect(hx - rx - 0.4, hy - 1.9, hx + 1.6 + 3.4, hy + 5.4, 2.2)
    else:
        band = RRect(hx - rx + 1.4, hy - 1.9, hx + rx - 1.4, hy + 5.4, 2.6)
    cel(draw, band, SKIN, sh=(0.0, 0.8), line_color=ink(GI))
    head_face(r, draw, SKIN, iris=IRIS, mood="sharp", mouth=None, blush=False, brows=True,
              brow_color=shade(GI, 1.4), tilt=0.5 if fierce else 0.0)
    if fierce:
        # his eyes alight, in the throw
        e1, e2, ey, _, _ = face_anchor(r)
        for ex in (e1, e2):
            glow(draw, ex, ey + 0.6, 3.4, (255, 96, 110), 0.8, rings=2)
    # steel brow plate on the headband
    px = hx + d * 3.0
    cel(draw, RRect(px - 4.6, hy - 6.2, px + 4.6, hy - 2.5, 1.0), STEEL, sh=(0.0, 0.8), hi=(0.0, 0.5))
    stroke(draw, [(px - 1.6, hy - 4.4), (px + 1.6, hy - 4.4)], 0.5, shade(STEEL, 1.6))


def _shuriken(draw, x, y, rad, spin, glint=None):
    """A four-pointed throwing star: broad bright blades, so it is steel and
    not an outline at the size the game shows it. `glint` is which blade (0 to
    3) the light is on."""
    pts = []
    for i in range(8):
        a = math.radians(spin + i * 45.0)
        rr = rad if i % 2 == 0 else rad * 0.4
        pts.append((x + rr * math.cos(a), y + rr * math.sin(a)))
    cel(draw, Poly(pts), STEEL, sh=None, lw=0.65,
        regions=[(Poly([(x, y)] + pts[0:3]), shade(STEEL, 0.9)), (Poly([(x, y)] + pts[4:7]), shade(STEEL, 0.9))])
    cel(draw, Ell(x, y, rad * 0.2, rad * 0.2), shade(STEEL, 2.2), sh=None, lw=0.5)
    if glint is not None:
        a = math.radians(spin + glint * 90.0)
        sparkle(draw, x + rad * 0.7 * math.cos(a), y + rad * 0.7 * math.sin(a), 2.4, (255, 255, 255))


def _dagger(draw, at, ang, near=True):
    """The dagger in his right hand, gripped at `at`: a short broad blade, a red grip."""
    blade(draw, at[0], at[1], ang, length=7.4, width=1.6, color=STEEL if near else shade(STEEL, 0.5),
          hilt=shade(STEEL, 1.4), grip=SCARF if near else shade(SCARF, 0.6), guard=2.0, k=0.95, pommel=False)


def _sword_on_back(r, draw):
    """The short sword slung across his back, its hilt over his right shoulder: a scabbard
    bound in pale cord with a steel foot, a square steel guard, a pale grip."""
    cx, d = r.cx + r.lean * 0.6, r.d
    if d:
        hilt, tip = (cx - d * 15.4, r.sh_y - 7.0), (cx + d * 0.5, r.hip_y + 4.0)
    else:
        k = 1 if r.back else -1                      # his right: the camera's left head-on
        hilt, tip = (cx + k * 16.4, r.sh_y - 7.2), (cx - k * 9.6, r.waist_y + 3.6)
    ln = math.hypot(tip[0] - hilt[0], tip[1] - hilt[1])
    ux, uy = (tip[0] - hilt[0]) / ln, (tip[1] - hilt[1]) / ln

    def at(t, off=0.0):
        return (hilt[0] + ux * t - uy * off, hilt[1] + uy * t + ux * off)

    g = 6.4                                          # the grip's length
    cel(draw, Limb([at(g), at(ln)], [1.7, 1.5]), SAYA, sh=(0.5, 0.5))
    for t in (g + (ln - g) * 0.3, g + (ln - g) * 0.56):
        stroke(draw, [at(t, -1.5), at(t, 1.5)], 1.0, WRAP)
    cel(draw, Limb([at(ln - 2.4), at(ln)], [1.6, 1.5]), STEEL, sh=None, lw=0.6)
    cel(draw, Limb([at(0.6), at(g)], [1.25, 1.25]), WRAP, sh=None, lw=0.7)
    for t in (2.2, 4.2):
        stroke(draw, [at(t, -1.1), at(t + 0.8, 1.1)], 0.7, SCARF)
    cel(draw, Poly([at(g - 0.4, -2.5), at(g + 0.7, -2.5), at(g + 0.7, 2.5), at(g - 0.4, 2.5)]), STEEL, sh=None, lw=0.6)
    cel(draw, Ell(hilt[0], hilt[1], 1.5, 1.5), STEEL, sh=(0.4, 0.4), lw=0.6)


def _wraps(r, draw, side, pts=None):
    """The forearm's binding, elbow to wrist."""
    _, e, w, h = pts or arm_pts(r, side)
    col = WRAP if r.near(side) else shade(WRAP, 0.6)
    # the forearm is short and the hand hides the wrist: start just above the elbow
    top = (e[0] - (w[0] - e[0]) * 0.3, e[1] - (w[1] - e[1]) * 0.3)
    cel(draw, Limb([top, w], [2.4, 2.2]), col, sh=(0.4, 0.3))
    mx, my = (top[0] + e[0]) / 2.0, (top[1] + e[1]) / 2.0 + 1.0
    stroke(draw, [(mx - 2.0, my - 0.3), (mx + 2.0, my + 0.3)], 0.5, shade(col, 1.5))


def draw_assassin(draw, ox, oy, direction, frame):
    r = rig(ox, oy, direction, frame, build=0.95, main=0)          # he places his own arms
    p, d, cx = r.pose, r.d, r.cx
    s = (1 if not r.back else -1) if not d else d                  # the star's side: his left hand, the near one in profile
    o = -s                                                         # the dagger's
    stir = _stir(r, p)
    droop = 2.4 if p.ready else (-1.4 if p.strike else 0.0)

    # --- a throw: where each hand is, the star, how the dagger lies, the arc ---
    star_hand = dag_hand = arc = None
    star_at, star_rad, spin, dag_ang = None, 6.0, 22.5, 90.0
    if p.acting and d:
        if p.ready:
            star_hand, star_at = (cx - d * 8.0, r.sh_y - 3.2), (cx - d * 10.4, r.sh_y - 8.0)
            dag_hand, dag_ang = (cx + d * 9.0, r.sh_y + 2.6), (18 if d > 0 else 162)
        else:
            star_hand, star_at, spin = (cx + d * 10.6, r.sh_y + 3.0), (cx + d * 15.6, r.sh_y + 2.4), 0.0
            dag_hand, dag_ang = (cx - d * 7.6, r.sh_y + 5.2), 90 + d * 42
            arc = (cx + d * 3.0, r.sh_y + 3.4, 15.4) + ((-52, 12) if d > 0 else (232, 168))
    elif p.acting:
        if p.ready and r.back:
            # seen from behind, the arm is drawn back toward us: low, the star at his hip
            star_hand, star_at = (cx + s * (r.sh_w + 4.4), r.waist_y + 0.6), (cx + s * (r.sh_w + 7.6), r.waist_y + 3.6)
            dag_hand, dag_ang = (cx + o * (r.sh_w + 3.0), r.sh_y + 1.6), -90 + o * 34
        elif p.ready:
            star_hand, star_at = (cx + s * (r.sh_w + 6.0), r.sh_y - 5.2), (cx + s * (r.sh_w + 7.6), r.sh_y - 9.6)
            dag_hand, dag_ang = (cx + o * 3.2, r.waist_y - 2.4), -90 + o * 56
        elif r.back:
            # thrown away from us: the arm up and out beyond him, the star small past it
            star_hand, star_at, star_rad = (cx + s * (r.sh_w + 5.0), r.sh_y - 6.6), (cx + s * (r.sh_w + 6.4), r.sh_y - 11.2), 5.2
            dag_hand, dag_ang = (cx + o * (r.sh_w + 4.4), r.hip_y - 0.6), 90 - o * 34
            arc = (cx + s * 2.0, r.sh_y + 2.0, 15.0) + ((26, -66) if s > 0 else (154, 246))
            spin = 0.0
        else:
            # thrown at us: across him and down, the star big in front of his hip
            star_hand, star_at, star_rad = (cx + o * 2.6, r.waist_y + 2.6), (cx + o * 7.0, r.waist_y + 5.4), 6.8
            dag_hand, dag_ang = (cx + o * (r.sh_w + 5.2), r.sh_y + 2.4), 90 - o * 52
            arc = (cx + s * 1.0, r.sh_y + 1.0, 15.2) + ((-54, 138) if s > 0 else (234, 42))
            spin = 0.0

    def star_arm():
        pts = arm_to(r, s, star_hand[0], star_hand[1])
        rig_arm_to(r, draw, s, star_hand[0], star_hand[1], GI, hand=False)
        _wraps(r, draw, s, pts)

    def dag_arm():
        pts = arm_to(r, o, dag_hand[0], dag_hand[1])
        rig_arm_to(r, draw, o, dag_hand[0], dag_hand[1], GI, hand=False)
        _wraps(r, draw, o, pts)
        _dagger(draw, pts[3], dag_ang, near=r.near(o))
        rig_hand_at(r, draw, o, pts[3], SKIN)

    def star(glint=None):
        if star_at is not None:
            _shuriken(draw, star_at[0], star_at[1], star_rad, spin)
            rig_hand_at(r, draw, s, star_hand, SKIN)
        else:
            # held still by one blade, and turned in his fingers as he stands
            h = hand_at(r, s)
            out = s if not d else d
            turn = (0, 12, 24)[p.t] if p.idle else 0
            _shuriken(draw, h[0] + out * 3.2, h[1] - 2.7, 6.0, (22.5 if out > 0 else 67.5) + out * turn,
                      glint=(None, 3, 0)[p.t] if p.idle else None)
            rig_hand(r, draw, s, SKIN)

    # --- behind the body ---
    if not r.back:
        _sword_on_back(r, draw)
        _scarf_tails(r, draw, stir, droop)
    if r.back and arc:
        slash(draw, arc[0], arc[1], arc[2], arc[3], arc[4], ARC, width=3.6, rim=ARC_RIM)       # the throw is beyond him
    if d:
        if p.acting:
            dag_arm()
        else:
            rig_arms(r, draw, GI, SKIN, layer="far", hands=False)
            h = hand_at(r, o)
            _dagger(draw, h, 90 + d * 30, near=False)
            rig_hand(r, draw, o, SKIN)

    # --- legs and body ---
    rig_legs(r, draw, GI, TABI)
    for side in ((-1, 1) if not d else (-d, d)):
        fx, fy = r.foot(side)
        col = WRAP if r.near(side) else shade(WRAP, 0.6)
        cel(draw, RRect(fx - 2.5, fy - 6.6, fx + 2.5, fy - 2.3, 0.8), col, sh=(0.3, 0.0))
        stroke(draw, [(fx - 2.0, fy - 4.6), (fx + 2.0, fy - 4.2)], 0.5, shade(col, 1.5))
    rig_torso(r, draw, GI)
    if not r.back:
        vx = cx + d * 1.6 + r.lean * 0.8
        cel(draw, Poly([(vx - 3.6, r.sh_y - 2.0), (vx + 3.6, r.sh_y - 2.0), (vx + 0.6, r.waist_y + 0.6),
                        (vx - 0.6, r.waist_y + 0.6)]), lit(GI, 0.8), sh=None, line=False)
    rig_belt(r, draw, shade(GI, 2.0), buckle=SCARF)
    if r.back:
        _sword_on_back(r, draw)

    # --- arms ---
    if p.acting:
        if not d:
            dag_arm()
        star_arm()
    else:
        rig_arms(r, draw, GI, SKIN, layer="near", hands=False)
        for side in ((-1, 1) if not d else (d,)):
            _wraps(r, draw, side)
        if not d:
            h = hand_at(r, o)
            _dagger(draw, h, 90 + o * 16)
            rig_hand(r, draw, o, SKIN)

    _head(r, draw, stir, fierce=p.strike)
    _scarf_wrap(r, draw)
    if r.back:
        _scarf_tails(r, draw, stir, droop)
    if arc and not r.back:
        slash(draw, arc[0], arc[1], arc[2], arc[3], arc[4], ARC, width=3.2, rim=ARC_RIM)
    star()


def main():
    generate_character("assassin", draw_func=draw_assassin)


if __name__ == "__main__":
    main()
