#!/usr/bin/env python3
"""Generate sprites/gladiator.png -- the Gladiator.

An arena champion in the dress of a fantasy MMO's plate wearer: a bronze galea
whose red horsehair crest is the silhouette (a tall plume head-on, a brush from
brow to nape in profile, its tail hanging down the back of the helmet), tiered
pauldrons rimmed in pale gold on both shoulders, a muscled cuirass over a red
tunic, a skirt of leather strips under a belt with a red stone in its buckle,
greaves, a short red cape, a big round shield with a sun on it, and a broad
gladius whose edge catches the light.

He is never still (see sprite_base, "Poses"). Standing, he breathes: the crest
and the cape's hem stir, the sword's point lifts with the breath and a glint
runs up its blade. To attack he draws the sword back over his shoulder, the
shield coming across him ("ready"), and cuts down and across with a step, the
shield swung clear and the blade's arc hanging in the air ("strike").

In profile the shield is up in front of him on the far arm and the sword in
the near hand; the helmet leaves the eye in an opening between its brow and a
cheek guard that follows the jaw (no hair is drawn under it there: a dark lock
beside the eye was a hole in his face).
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sprite_base import (
    SKIN_TAN, STEEL, GOLD, LEATHER, Ell, Limb, Poly, arc_pts, arm_to, bez, blade, cel, gem,
    generate_character, head_face, head_skull, lit, mix, pauldron, rig, rig_arm_to, rig_cape,
    rig_hair, rig_hand_at, rig_legs, rig_torso, round_shield, shade, shine, slash, sparkle, star, stroke,
)

BRONZE = (236, 176, 72)
PLATE = (206, 138, 58)      # the body's armour, a tone under the helmet's: the helmet is the bright thing
TRIM = (255, 226, 132)      # the pale gold that rims every plate
RED = (206, 48, 50)
RED_DEEP = (150, 30, 44)
HAIR = (92, 60, 44)
IRIS = (112, 70, 44)
BLADE = (226, 232, 244)
ARC = (255, 232, 170)       # the sword's arc through the air: pale gold, rimmed in its own amber


def _crest(r, draw):
    """The horsehair crest. Drawn before the dome head-on and in profile (the
    dome covers its root) and after it from behind, where its tail hangs down
    the back of the helmet."""
    hx, hy, rx, ry, d = r.hx, r.head_cy, r.head_rx, r.head_ry, r.d
    top = hy - ry
    sway = r.wind * 0.8
    if d:
        # a brush along the ridge, tallest behind the middle, falling to a tail
        pts = [(rx * 0.80, top + 1.8)] + bez((rx * 0.92, top - 1.8), (rx * 0.74, top - 7.6), (rx * 0.1, top - 9.2), 5) + \
            bez((rx * 0.1, top - 9.2), (-rx * 0.86, top - 11.4), (-rx - 2.4, top - 4.8), 6)[1:] + \
            bez((-rx - 2.4, top - 4.8), (-rx - 4.6, top + 1.6), (-rx - 4.0 - sway * 0.5, top + 7.4), 4)[1:] + \
            [(-rx - 3.0 - sway, top + 11.6), (-rx - 1.4 - sway * 0.4, top + 7.6), (-rx - 0.4, top + 2.0)]
        cel(draw, Poly([(hx + d * u, y) for (u, y) in pts]), RED, sh=(0.0, 1.4), hi=(0.0, 0.9))
        for (u0, y0, u1, y1) in ((rx * 0.56, -6.0, rx * 0.5, 0.0), (rx * 0.1, -8.0, rx * 0.16, -0.6),
                                 (-rx * 0.42, -8.6, -rx * 0.26, -0.8), (-rx * 0.92, -6.4, -rx * 0.74, 0.4)):
            stroke(draw, [(hx + d * u0, top + y0), (hx + d * u1, top + y1)], 0.6, shade(RED, 1.2))
        return
    lean = sway * 0.9                                        # the plume's tip stirs
    plume = [(-2.4 + lean, -10.2), (0.0 + lean, -11.4), (2.4 + lean, -10.2), (4.9 + lean * 0.5, -6.8), (4.0, -2.4)]
    if r.back:
        # seen from behind: the brush end on, and its tail down the helmet's back
        tail = [(3.0, 3.0), (2.4 + sway, 9.6), (0.2 + sway, 14.6), (-2.2 + sway * 0.5, 9.6), (-3.0, 3.0)]
        pts = plume + tail + [(-4.0, -2.4), (-4.9 + lean * 0.5, -6.8)]
    else:
        pts = plume + [(2.2, 1.4), (-2.2, 1.4), (-4.0, -2.4), (-4.9 + lean * 0.5, -6.8)]
    cel(draw, Poly([(hx + u, top + v) for (u, v) in pts]), RED, sh=(1.2, 0.8), hi=(0.9, 0.6))
    stroke(draw, [(hx - 1.4 + lean, top - 9.2), (hx - 1.7, top - 1.6)], 0.7, lit(RED, 1.0))
    stroke(draw, [(hx + 1.6 + lean, top - 8.8), (hx + 1.7, top + (7.0 if r.back else 0.2))], 0.6, shade(RED, 1.3))


def _dome(r, draw):
    """The bronze bowl, down to the brow, with its cheek guards, a band of pale gold along its brow."""
    hx, hy, rx, ry, d = r.hx, r.head_cy, r.head_rx, r.head_ry, r.d
    brow = hy - 2.6
    dome = arc_pts(hx, hy - 0.4, rx + 1.1, ry + 1.2, 182, 358, 30)
    if d:
        # the brow, then a cheek guard hinged behind the eye that follows the
        # jaw forward under it, then the neck guard flicking out at the nape
        low = [(rx + 0.8, brow + 0.2), (-1.6, brow + 0.6), (-2.2, hy + 3.2), (0.6, hy + 5.6), (2.6, hy + 8.0),
               (1.4, hy + 9.6), (-2.6, hy + 9.4), (-5.2, hy + 7.4), (-rx * 0.75, hy + 7.0), (-rx - 2.8, hy + 8.2),
               (-rx - 2.2, hy + 5.4), (-rx - 1.2, hy + 2.0)]
        low = [(hx + d * u, y) for (u, y) in low]
        shape = Poly(dome + (low if d > 0 else low[::-1]))
        cel(draw, shape, BRONZE, sh=(1.4, 1.1), hi=(0.9, 0.9))
        stroke(draw, [(hx - d * 1.0, brow - 0.2), (hx + d * (rx + 0.2), brow - 0.4)], 1.5, TRIM)
        stroke(draw, [(hx - d * (rx + 0.6), hy + 4.4), (hx - d * 6.0, hy + 5.6)], 0.9, shade(BRONZE, 1.3))
        Ell(hx - d * 3.6, hy + 1.6, 0.9, 0.9).draw(draw, fill=TRIM)
        return
    if r.back:
        # the bowl, flaring into a neck guard
        shape = Poly(dome + [(hx + rx + 1.3, hy + 4.0), (hx + rx + 3.0, hy + 7.6), (hx + rx + 2.2, hy + 9.4)] +
                     bez((hx + rx + 2.2, hy + 9.4), (hx, hy + 11.4), (hx - rx - 2.2, hy + 9.4), 8)[1:] +
                     [(hx - rx - 3.0, hy + 7.6), (hx - rx - 1.3, hy + 4.0)])
        cel(draw, shape, BRONZE, sh=(1.4, 1.1), hi=(0.9, 0.9))
        stroke(draw, bez((hx - rx - 1.6, hy + 5.6), (hx, hy + 8.2), (hx + rx + 1.6, hy + 5.6), 10), 1.3, TRIM)
        for s in (-1, 1):
            Ell(hx + s * (rx - 1.8), hy + 3.0, 0.9, 0.9).draw(draw, fill=TRIM)
        return
    shape = Poly(dome + [(hx + rx + 1.2, hy + 1.0), (hx + rx - 0.4, hy + 7.4), (hx + rx - 3.2, hy + 7.0),
                         (hx + rx - 3.6, brow + 1.4), (hx - rx + 3.6, brow + 1.4),
                         (hx - rx + 3.2, hy + 7.0), (hx - rx + 0.4, hy + 7.4), (hx - rx - 1.2, hy + 1.0)])
    cel(draw, shape, BRONZE, sh=(1.4, 1.1), hi=(0.9, 0.9))
    stroke(draw, [(hx - rx + 3.4, brow - 0.1), (hx + rx - 3.4, brow - 0.1)], 1.5, TRIM)
    gem(draw, hx, brow - 0.2, 1.5, RED)
    for x in (hx - rx + 1.6, hx + rx - 1.6):
        Ell(x, hy + 2.0, 0.8, 0.8).draw(draw, fill=TRIM)


def _skirt(r, draw):
    cx, d = r.cx, r.d
    top, bot = r.waist_y + 0.8, r.hip_y + 3.4
    swing = r.wind * 0.5
    if d:
        pts = [(cx - d * 4.6, top), (cx + d * 4.8, top), (cx + d * 5.8 - d * swing, bot), (cx - d * 5.6 - d * swing, bot)]
    else:
        w = r.hip_w + 0.2
        pts = [(cx - w, top), (cx + w, top), (cx + w + 1.4 + swing, bot), (cx - w - 1.4 + swing, bot)]
    # the red tunic's hem showing under the leather
    cel(draw, Poly([pts[0], pts[1], (pts[2][0], bot + 1.5), (pts[3][0], bot + 1.5)]), RED, sh=(1.0, 0.0))
    shape = Poly(pts)
    cel(draw, shape, LEATHER, sh=(1.0, 0.6))
    n = 5 if not d else 4
    x0, x1 = pts[3][0], pts[2][0]
    for i in range(1, n):
        t = i / float(n)
        xt = pts[0][0] + (pts[1][0] - pts[0][0]) * t
        xb = x0 + (x1 - x0) * t
        stroke(draw, [(xt, top + 0.6), (xb, bot - 0.4)], 0.6, shade(LEATHER, 1.6))
    for i in range(n):
        t = (i + 0.5) / float(n)
        xb = x0 + (x1 - x0) * t
        Ell(xb, bot - 1.0, 0.7, 0.7).draw(draw, fill=TRIM)
    # the belt over it, and its buckle
    if d:
        belt = Poly([(cx - d * 4.7, top - 0.9), (cx + d * 4.9, top - 0.9), (cx + d * 4.9, top + 1.1), (cx - d * 4.7, top + 1.1)])
    else:
        w = r.hip_w + 0.5
        belt = Poly([(cx - w, top - 0.9), (cx + w, top - 0.9), (cx + w, top + 1.1), (cx - w, top + 1.1)])
    cel(draw, belt, shade(LEATHER, 1.4), sh=(0.0, 0.5), lw=0.7)
    if not r.back:
        bx = cx + d * 3.4
        cel(draw, Ell(bx, top + 0.2, 2.1, 1.9), TRIM, sh=(0.4, 0.4), lw=0.7)
        gem(draw, bx, top + 0.2, 1.1, RED)


def _cuirass(r, draw):
    cx, d = r.cx, r.d
    top, bot = r.sh_y - 2.0, r.waist_y + 0.4
    ln = r.lean * 0.8
    if d:
        shape = Poly([(cx - d * 3.2 + ln, top), (cx + d * 2.8 + ln, top), (cx + d * 4.6 + ln, top + 2.0),
                      (cx + d * 4.4, bot), (cx - d * 4.2, bot), (cx - d * 4.6 + ln, top + 1.6)])
    else:
        w = r.sh_w - 0.4
        shape = Poly([(cx - w + 1.6, top), (cx + w - 1.6, top), (cx + w, top + 1.4), (cx + w - 0.6, bot),
                      (cx - w + 0.6, bot), (cx - w, top + 1.4)])
    cel(draw, shape, PLATE, sh=(1.3, 0.8), hi=(0.8, 0.8))
    line = shade(PLATE, 1.3)
    if r.back:
        # the back plate: a spine and the shoulder blades
        stroke(draw, [(cx, r.sh_y + 0.6), (cx, bot - 0.8)], 0.6, line)
        for s in (-1, 1):
            stroke(draw, [(cx + s * 4.4, r.sh_y + 1.2), (cx + s * 1.6, r.sh_y + 2.6)], 0.6, line)
    elif not d:
        # sculpted chest and abdomen, and a collar of pale gold
        stroke(draw, [(cx - 4.4, r.sh_y + 1.8), (cx - 1.0, r.sh_y + 2.9), (cx, r.sh_y + 1.6)], 0.7, line)
        stroke(draw, [(cx + 4.4, r.sh_y + 1.8), (cx + 1.0, r.sh_y + 2.9), (cx, r.sh_y + 1.6)], 0.7, line)
        stroke(draw, [(cx, r.sh_y + 3.4), (cx, bot - 0.8)], 0.6, line)
        stroke(draw, bez((cx - 3.6, top + 0.5), (cx, top + 2.4), (cx + 3.6, top + 0.5), 6), 0.9, TRIM)
    else:
        stroke(draw, [(cx + d * 2.6 + ln, top + 0.6), (cx + d * 4.2 + ln * 0.6, top + 2.6)], 0.9, TRIM)


def _greaves(r, draw):
    """A bronze shin plate on each leg, a pale knee on it."""
    for side in ((-1, 1) if not r.d else (-r.d, r.d)):
        hx0, hy0 = r.hip(side)
        fx, fy = r.foot(side)
        near = r.near(side)
        a = (hx0 + (fx - hx0) * 0.42, hy0 + (fy - hy0) * 0.42)
        b = (hx0 + (fx - hx0) * 0.96, hy0 + (fy - hy0) * 0.96 - 1.0)
        col = PLATE if near else shade(PLATE, 0.6)
        cel(draw, Limb([a, b], [3.1, 2.6]), col, sh=(0.7, 0.0), hi=(0.6, 0.0) if near else None, lw=0.8)
        Ell(a[0], a[1] - 0.1, 1.5, 1.2).draw(draw, fill=TRIM if near else shade(TRIM, 0.6))


def _vambrace(r, draw, side, pts):
    _, e, w, _ = pts
    cel(draw, Limb([((e[0] + w[0]) / 2.0, (e[1] + w[1]) / 2.0), (w[0], w[1])], [2.5, 2.4]),
        PLATE if r.near(side) else shade(PLATE, 0.6), sh=(0.5, 0.3), lw=0.8)


def _sun(dr, x, y, k=1.0):
    star(dr, x, y, 5.2 * k, TRIM, points=8, inner=0.52, rot=-90)


def _sword(r, draw, at, ang, length=13.5, width=2.2, glint=None, lit_up=False):
    """The gladius gripped at `at`, pointing along `ang`: broad, a pale gold hilt, its edge
    bright. `glint` (0 to 1) puts a twinkle that far up the blade; `lit_up` washes the blade
    white, in the blow."""
    import math
    blade(draw, at[0], at[1], ang, length=length, width=width, color=BLADE, hilt=TRIM, guard=3.4)
    a = math.radians(ang)
    if lit_up:
        tip = (at[0] + math.cos(a) * (length + 2.0), at[1] + math.sin(a) * (length + 2.0))
        shine(draw, Limb([(at[0] + math.cos(a) * 2.0, at[1] + math.sin(a) * 2.0), tip], [width * 0.9, 0.3]),
              (255, 255, 255), 0.55)
    if glint is not None:
        u = 2.0 + (length - 2.0) * glint
        sparkle(draw, at[0] + math.cos(a) * u, at[1] + math.sin(a) * u, 2.6, (255, 255, 255))


def draw_gladiator(draw, ox, oy, direction, frame):
    r = rig(ox, oy, direction, frame, build=1.2, head=0.95, main=0)     # he poses his own arms
    p, d, cx = r.pose, r.d, r.cx
    shield_side = (1 if not r.back else -1) if not d else -d
    s = -shield_side if not d else d                                     # the sword's side
    b = r.breath
    glint = (None, 0.25, 0.62)[p.t] if p.idle else None

    # --- where the sword hand is, how the blade lies, and where the shield is, by pose ---
    if d:
        if p.ready:
            hand, ang, length = (cx - d * 8.2, r.sh_y - 2.6), -90 - d * 32, 13.5
            sh_at, sh_rx = (cx + d * 8.4, r.sh_y + 4.8), 4.0
        elif p.strike:
            hand, ang, length = (cx + d * 9.4, r.sh_y + 4.6), (10 if d > 0 else 170), 12.5
            sh_at, sh_rx = (cx + d * 2.6, r.sh_y + 6.4), 5.4
        else:
            hand, ang, length = (cx + d * 4.8, r.waist_y - 0.6 - b * 0.6), -90 + d * (52 - b * 5), 13.5
            sh_at, sh_rx = (cx + d * 6.2, r.sh_y + 5.4 - b * 0.4), 4.6
    else:
        if p.ready:
            hand, ang, length = (cx + s * (r.sh_w + 5.6), r.sh_y - 5.0), -90 + s * 14, 13.5
            sh_at, sh_rx = (cx + shield_side * 3.2, r.waist_y - 1.6), 7.8
        elif p.strike:
            if r.back:
                hand, ang, length = (cx + s * (r.sh_w + 3.6), r.sh_y + 3.6), (-36 if s > 0 else 216), 10.5
            else:
                hand, ang, length = (cx + s * 1.8, r.waist_y + 1.2), 90 + s * 40, 11.0
            sh_at, sh_rx = (cx + shield_side * (r.sh_w + 6.4), r.hip_y - 3.4), 5.6
        else:
            hand, ang, length = (cx + s * (r.sh_w + 2.6), r.hip_y - 2.4 - b * 0.7), -90 + s * (30 + b * 5), 13.5
            sh_at, sh_rx = (cx + shield_side * (r.sh_w + 4.0), r.hip_y - 4.8 - b * 0.5), 8.0

    def shield():
        if r.back:
            round_shield(draw, sh_at[0], sh_at[1], sh_rx, 8.0, LEATHER, rim=BRONZE, boss=None)
        elif d:
            round_shield(draw, sh_at[0], sh_at[1], sh_rx, 7.6, RED, rim=BRONZE, boss=TRIM)
        else:
            round_shield(draw, sh_at[0], sh_at[1], sh_rx, 8.0, RED, rim=BRONZE, boss=BRONZE,
                         emblem=lambda dr, x, y: _sun(dr, x, y, sh_rx / 8.0))

    def sword_arm(hand_too=True):
        pts = arm_to(r, s, hand[0], hand[1])
        rig_arm_to(r, draw, s, hand[0], hand[1], SKIN_TAN, SKIN_TAN, hand=False)
        _vambrace(r, draw, s, pts)
        return pts[3]

    def shield_arm():
        tx, ty = (sh_at[0] - (d or shield_side) * 1.0, sh_at[1] + 1.0)
        pts = arm_to(r, shield_side, tx, ty)
        rig_arm_to(r, draw, shield_side, tx, ty, SKIN_TAN, SKIN_TAN)
        _vambrace(r, draw, shield_side, pts)

    def arc():
        if not p.strike:
            return
        if d:
            a0, a1 = (298, 386) if d > 0 else (242, 154)
            slash(draw, cx + d * 4.5, r.sh_y + 3.0, 16.5, a0, a1, ARC, width=4.4)
        elif r.back:
            a0, a1 = (190, 338) if s > 0 else (350, 202)
            slash(draw, cx, r.sh_y + 2.0, 18.0, a0, a1, ARC, width=4.2)
        else:
            a0, a1 = (232, 62) if s < 0 else (-52, 118)
            slash(draw, cx + s * 3.0, r.sh_y + 2.5, 16.5, a0, a1, ARC, width=4.2)

    # --- behind the body ---
    rig_cape(r, draw, RED, lining=RED_DEEP, layer="under", length=r.hip_y + 4.5)
    if d:
        shield_arm()
        shield()
    elif r.back:
        shield()
        if p.strike:                                    # the cut is on the far side of him
            arc()

    # --- legs and body ---
    rig_legs(r, draw, SKIN_TAN, LEATHER)
    _greaves(r, draw)
    rig_torso(r, draw, RED)
    _skirt(r, draw)
    _cuirass(r, draw)
    if d:
        hold = sword_arm()
        pauldron(r, draw, d, PLATE, trim=TRIM, size=1.1)
    else:
        if r.back:
            shield_arm()
            hold = sword_arm()
            rig_cape(r, draw, RED, lining=RED_DEEP, layer="over", length=r.hip_y + 4.5)
            if not p.acting:
                _sun(draw, cx + r.wind * 0.4, r.sh_y + 6.2, 0.62)
        else:
            shield_arm()
            hold = sword_arm()
        for side in (-1, 1):
            pauldron(r, draw, side, PLATE, trim=TRIM, size=1.1)

    # --- head ---
    if not r.back:
        _crest(r, draw)
    head_skull(r, draw, SKIN_TAN, ears=False)
    if not r.back:
        head_face(r, draw, SKIN_TAN, iris=IRIS, mood="sharp", mouth="open" if p.strike else "smirk", brows=True,
                  brow_color=shade(HAIR, 0.6), blush=not d)
        if not d:
            rig_hair(r, draw, HAIR, "crop", hat=True, skin=SKIN_TAN)
    _dome(r, draw)
    if r.back:
        _crest(r, draw)

    # --- in front of everything ---
    if not r.back:
        arc()
    if hold is not None:
        _sword(r, draw, hold, ang, length, glint=glint, lit_up=p.strike)
        rig_hand_at(r, draw, s, hold, SKIN_TAN)
    if not d and not r.back:
        shield()


def main():
    generate_character("gladiator", draw_func=draw_gladiator)


if __name__ == "__main__":
    main()
