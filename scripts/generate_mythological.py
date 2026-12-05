#!/usr/bin/env python3
"""Mythological character sprite generators (IDs 87-101).

Fifteen creatures of legend, in MapleStory's style. Many are made of parts of
other things -- a bull's head on a man, a woman on a snake, a man on a horse,
a lion with a pharaoh's head, an eagle's head on a lion, a lion with a goat
and a snake growing out of it -- and each is drawn so the parts read at 77px:
the thing that makes it itself is the biggest shape in the frame.
"""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from sprite_base import (
    DOWN, UP, LEFT, RIGHT, FIRE, GOLD, LEATHER, STEEL, WOOD, SKIN, SKIN_TAN, SKIN_BROWN, TOOTH,
    HAIR_STYLES, Ell, Limb, Poly, RRect, arc_pts, blade, blob, bolt, bow, cel, cloud, creature_setup,
    crystal, draw_paw, eye_pair, flame, flame_pts, gem, generate_character, hand_at, head_face,
    head_skull, ink, leaf, lit, mix, ms_eye, ms_mouth, quad_legs, rig, rig_arms, rig_belt, rig_cape,
    rig_hair, rig_hand, rig_head, rig_hood, rig_legs, rig_robe, rig_torso, rot_pts, shade, sparkle,
    spear, star, stroke, xform, arm_pts, face_anchor, bez, clipped, EYE_WHITE,
)

VOID = (34, 26, 40)


def _sides(r):
    return (-1, 1) if not r.d else (r.d,)


def _hold_side(r):
    return (1 if not r.back else -1) if not r.d else r.d


def _horn(draw, base, side, color, length=1.0, curl=1.0, width=2.4):
    """A horn curving out from `base` to `side`, then up."""
    x, y = base
    pts = [(x, y), (x + side * 4.4 * length, y - 1.4 * curl), (x + side * 7.4 * length, y - 4.6 * curl),
           (x + side * 7.6 * length, y - 8.4 * curl)]
    cel(draw, Limb(pts, [width, width * 0.8, width * 0.5, 0.3]), color, sh=(0.4, 0.6))
    for t in (1, 2):
        p = pts[t]
        stroke(draw, [(p[0] - 1.2, p[1] + side * 0.4), (p[0] + 1.2, p[1] - side * 0.4)], 0.4, shade(color, 1.3))


# ===================================================================
# MINOTAUR (87) -- a bull's head, great horns, a nose ring, a labrys
#
# The labyrinth's lord, dressed as a fantasy MMO's boss: a dark bay bull-man in a red kilt
# hemmed in gold, a great labrys with a labyrinth burning in each cheek of it, a pauldron of
# blued iron on his right shoulder (a horn for its spike) with the baldric from it across his
# chest, iron vambraces rimmed in gold, gold rings on his horns and the ring through his nose.
# Standing he breathes, snorting steam, his tail's tuft swinging and the labyrinths in the axe
# burning up and down. To attack he lowers his horns and heaves the labrys up in both hands
# ("ready"), and cleaves down across in front of him with a step and a bellow, the blow's arc
# hanging in the air in his ember ("strike").
# ===================================================================

import sprite_base as _sb  # noqa: E402  (the kit's newer pieces, by their own names: the import list above is shared)
from sprite_base import torso_shape as _mino_kit_torso  # noqa: E402  (the baldric is clipped to it)

MINO_FUR = (128, 78, 56)        # a dark bay: (152, 96, 62) was the boardwalk's own brown, and the Centaur's horse
MINO_DK = (76, 46, 44)          # the mane down the back of his neck, the forelock, the tuft on his tail, the baldric
MINO_LT = (214, 170, 124)
MINO_HORN = (242, 232, 208)
MINO_KILT = (182, 48, 50)
MINO_HOOF = (70, 60, 66)
MINO_STEEL = (172, 180, 202)    # the axe's cheeks, a step under its bright edge: pale steel all over was the snow's colour
MINO_EDGE = (240, 243, 250)
MINO_IRON = (108, 116, 150)     # his plate: blued iron, told from the brown fur under it by its hue, rimmed in gold
MINO_HAFT = (150, 100, 64)
MINO_RUNE = (255, 120, 52)      # the labyrinth burning in each cheek of the axe
MINO_RUNE_HOT = (255, 222, 146)
MINO_ARC = (255, 132, 88)       # the cleave through the air: an ember, on a rim of blood red, which holds on snow and sand
MINO_ARC_RIM = (150, 24, 34)
MINO_STEAM = (238, 236, 242)
MINO_MAW = (120, 30, 44)


def _mino_axe(draw, gx, gy, ang, up, down, turn=1.0, burn=0.6):
    """The great labrys gripped at (gx, gy): `down` of its haft behind the grip and the middle of
    its head `up` along `ang`. Two crescent bits back to back on narrow necks, their horns swept,
    each a cheek of steel with a labyrinth burning in it (`burn`, 0 to 1) inside a bright ground
    edge; a gold collar between them, a spike over them, a gold pommel. `turn` narrows the bits
    across the haft, for an axe turned from the camera. Drawn before the hands that hold it."""
    c = up

    def X(pts):
        return xform([(u, v * turn) for (u, v) in pts], gx, gy, ang)

    def P(pts):
        return Poly(X(pts))
    cel(draw, P([(c + 1.0, -1.3), (c + 7.4, 0.0), (c + 1.0, 1.3)]), MINO_STEEL, sh=None, lw=0.6)
    cel(draw, Limb(xform([(-down, 0.0), (c + 1.2, 0.0)], gx, gy, ang), [1.15, 1.15], cap=False), MINO_HAFT, sh=None, lw=0.7)
    for u in (-down * 0.45, 2.6):
        cel(draw, Poly(xform([(u - 0.7, -1.5), (u + 0.7, -1.5), (u + 0.7, 1.5), (u - 0.7, 1.5)], gx, gy, ang)), GOLD, sh=None, lw=0.5)
    for sgn in (1, -1):
        edge = bez((c + 7.4, 5.4 * sgn), (c, 12.8 * sgn), (c - 7.4, 5.4 * sgn), 9)
        inner = bez((c + 6.2, 4.8 * sgn), (c, 9.6 * sgn), (c - 6.2, 4.8 * sgn), 9)
        bit = bez((c + 1.8, 0.6 * sgn), (c + 2.2, 4.0 * sgn), (c + 7.4, 5.4 * sgn), 4) + edge[1:] + \
            bez((c - 7.4, 5.4 * sgn), (c - 2.2, 4.0 * sgn), (c - 1.8, 0.6 * sgn), 4)[1:]
        cel(draw, P(bit), MINO_STEEL, sh=(0.7, 0.7), regions=[(P(edge + inner[::-1]), MINO_EDGE)])
        # the labyrinth: a square spiral of fire let into the cheek
        mx, my = X([(c, 4.6 * sgn)])[0]
        _sb.glow(draw, mx, my, 4.2, MINO_RUNE, 0.35 + 0.65 * burn)
        spiral = [(-1.8, -1.6), (1.8, -1.6), (1.8, 1.6), (-1.0, 1.6), (-1.0, -0.6), (0.8, -0.6), (0.8, 0.5)]
        stroke(draw, X([(c + v, 4.6 * sgn + uu * 0.85) for (uu, v) in spiral]), 0.75, mix(MINO_RUNE, MINO_RUNE_HOT, burn))
    cel(draw, P([(c - 2.4, -2.0), (c + 2.4, -2.0), (c + 2.4, 2.0), (c - 2.4, 2.0)]), GOLD, sh=None, lw=0.6)
    bx, by = xform([(-down, 0.0)], gx, gy, ang)[0]
    cel(draw, Ell(bx, by, 1.5, 1.5), GOLD, sh=None, lw=0.6)


def _mino_arm(r, draw, side, pts):
    """An arm of fur from its shoulder to its wrist, an iron vambrace rimmed in gold on the forearm."""
    s, e, w, _ = pts
    near = r.near(side)
    aw = 2.2 * 1.3
    cel(draw, Limb([s, e, w], [aw, aw * 0.9, aw * 0.82]), MINO_FUR if near else shade(MINO_FUR, 0.6), sh=(0.8, 0.4))
    m = ((e[0] + w[0]) / 2.0, (e[1] + w[1]) / 2.0)
    cel(draw, Limb([(e[0] + (w[0] - e[0]) * 0.2, e[1] + (w[1] - e[1]) * 0.2), w], [2.9, 2.7]),
        MINO_IRON if near else shade(MINO_IRON, 0.6), sh=(0.5, 0.3), lw=0.8)
    for q in ((e[0] + (w[0] - e[0]) * 0.22, e[1] + (w[1] - e[1]) * 0.22), w):
        ln = math.hypot(w[0] - e[0], w[1] - e[1]) or 1.0
        nx, ny = -(w[1] - e[1]) / ln, (w[0] - e[0]) / ln
        stroke(draw, [(q[0] + nx * 2.6, q[1] + ny * 2.6), (q[0] - nx * 2.6, q[1] - ny * 2.6)], 1.0, GOLD if near else shade(GOLD, 0.6))
    if near:
        Ell(m[0] - 0.6, m[1] - 0.4, 0.7, 0.5).draw(draw, fill=lit(MINO_IRON, 1.6))


def _mino_hand(r, draw, side, at):
    cel(draw, Ell(at[0], at[1], 2.5, 2.5), MINO_FUR if r.near(side) else shade(MINO_FUR, 0.6), sh=(0.6, 0.6))


def _mino_chest(r):
    """His torso in profile. The kit's is one depth whatever the build, and under a bull's head
    that was a stick: this one is a barrel chest, deepest under the shoulder, in to the belt."""
    cx, d = r.cx, r.d
    top, bot = r.sh_y - 2.4, r.hip_y + 0.5
    return Poly([(cx - d * 4.4, top), (cx + d * 3.4, top), (cx + d * 6.4, top + 2.4), (cx + d * 7.0, top + 5.2),
                 (cx + d * 5.0, r.waist_y + 0.8), (cx + d * 4.5, bot), (cx - d * 4.3, bot), (cx - d * 4.8, r.waist_y + 0.8),
                 (cx - d * 6.0, top + 4.6), (cx - d * 5.6, top + 1.6)])


def _mino_horn_front(draw, base, side, far=False):
    """A horn head-on: out from the temple and up to its point, ringed in gold near its root."""
    x, y = base
    pts = [(x, y), (x + side * 4.8, y - 1.4), (x + side * 8.0, y - 4.8), (x + side * 8.3, y - 8.8)]
    cel(draw, Limb(pts, [3.0, 2.5, 1.5, 0.3]), MINO_HORN, sh=(0.4, 0.6))
    for t in (1, 2):
        q = pts[t]
        stroke(draw, [(q[0] - 1.2, q[1] + side * 0.4), (q[0] + 1.2, q[1] - side * 0.4)], 0.45, shade(MINO_HORN, 1.3))
    gx, gy = x + side * 2.4, y - 0.7
    cel(draw, Poly([(gx - side * 0.8, gy - 2.9), (gx + side * 0.9, gy - 3.0), (gx + side * 1.1, gy + 2.6), (gx - side * 0.7, gy + 2.7)]),
        GOLD, sh=None, lw=0.6)


def _mino_horn_side(draw, hx, hy, ry, d, far=False):
    """A horn in profile: up out of the temple and hooked forward to its point, as a bull's is.
    Both sweep the way he faces (the far one shows ahead of the near): one forward and one back
    was a V of antlers on top of his head. A gold ring round each near its root."""
    if far:
        pts = bez((3.4, hy - ry + 3.0), (2.4, hy - ry - 5.0), (12.0, hy - ry - 5.2), 6)
    else:
        pts = bez((-4.2, hy - ry + 6.0), (-5.6, hy - ry - 5.4), (5.4, hy - ry - 6.8), 6)
    q = [(hx + d * u, y) for (u, y) in pts]
    col = shade(MINO_HORN, 0.9) if far else MINO_HORN
    cel(draw, Limb(q, [2.5, 2.4, 2.2, 1.9, 1.4, 0.9, 0.3], cap0=True), col, sh=(0.4, 0.6))
    (ax, ay), (bx, by) = q[1], q[2]
    ln = math.hypot(bx - ax, by - ay) or 1.0
    nx, ny = -(by - ay) / ln, (bx - ax) / ln
    m = ((ax + bx) / 2.0, (ay + by) / 2.0)
    cel(draw, Limb([(m[0] + nx * 2.9, m[1] + ny * 2.9), (m[0] - nx * 2.9, m[1] - ny * 2.9)], [1.0, 1.0]),
        GOLD if not far else shade(GOLD, 0.8), sh=None, lw=0.6)


def _mino_tuft(draw, x, y, ang):
    """The dark tuft on the end of his tail, pointing along `ang`."""
    pts = [(-1.0, -0.9), (1.2, -1.9), (3.2, -1.5), (5.2, 0.0), (3.2, 1.5), (1.2, 1.9), (-1.0, 0.9)]
    cel(draw, Poly(xform(pts, x, y, ang)), MINO_DK, sh=(0.4, 0.4))


def _mino_head(r, draw, p, t):
    """The bull's head: the horns first (the head covers their roots), the ears, the skull, its mane
    or forelock, the broad pale muzzle with the ring through it, the red eyes under a brow drawn
    down; snorting steam standing, bellowing in the strike."""
    hx, hy, rx, ry, d = r.hx, r.head_cy, r.head_rx, r.head_ry, r.d
    if d:
        _mino_horn_side(draw, hx, hy, ry, d, far=True)
    else:
        for s in (-1, 1):
            _mino_horn_front(draw, (hx + s * (rx - 2.4), hy - ry + 4.4), s)
        # ears, sideways under the horns
        for s in (-1, 1):
            ex = hx + s * (rx + 0.6)
            ear = Poly([(ex - s * 1.0, hy - 3.0), (ex + s * 4.4, hy - 4.2), (ex + s * 3.4, hy - 1.0), (ex - s * 1.0, hy + 0.4)])
            cel(draw, ear, MINO_FUR, sh=(0.4, 0.4),
                regions=[] if r.back else [(Poly([(ex, hy - 2.4), (ex + s * 3.4, hy - 3.4), (ex + s * 2.6, hy - 1.4), (ex, hy - 0.6)]), MINO_LT)])
    cel(draw, Ell(hx, hy, rx, ry), MINO_FUR, sh=(1.2, 1.0), hi=(0.6, 0.6))
    if r.back:
        # a dark mane from between the horns down the back of his neck, ragged over the shoulders
        mane = [(-3.0, -ry - 0.2), (-1.6, -ry - 2.3), (0.0, -ry - 0.8), (1.6, -ry - 2.3), (3.0, -ry - 0.2), (3.3, -4.0), (2.7, 1.0),
                (3.5, 5.0), (5.6, 8.4), (4.7, 11.6), (2.8, 9.6), (1.0, 13.2), (-0.8, 9.8), (-2.9, 12.4), (-4.7, 9.2), (-5.6, 8.0), (-3.5, 5.0),
                (-2.7, 1.0), (-3.3, -4.0)]
        cel(draw, Poly([(hx + u, hy + v) for (u, v) in mane]), MINO_DK, sh=(0.9, 0.9))
        return
    if d:
        # a ragged ridge of mane down the back of the skull and the forelock on his brow, then the near ear and the near horn
        ridge = [(a, 1.1 if i % 2 else 0.2) for i, a in enumerate(range(258, 137, -10))]
        mane = [(math.cos(math.radians(a)) * (rx + 0.5 + k), math.sin(math.radians(a)) * (ry + 0.4 + k)) for (a, k) in ridge] + \
            [(-8.6, ry + 0.4), (-6.8, ry - 1.2), (-5.8, ry + 2.6), (-4.0, ry - 1.4)] + \
            [(math.cos(math.radians(a)) * (rx - 1.4 - (236 - a) * 0.022), math.sin(math.radians(a)) * (ry - 1.2 - (236 - a) * 0.018))
             for a in range(126, 259, 12)]
        cel(draw, Poly([(hx + d * u, hy + v) for (u, v) in mane]), MINO_DK, sh=(0.6, 0.7))
        lock = [(-3.0, -ry - 0.5), (0.4, -ry - 1.7), (3.4, -ry - 0.2), (6.4, -ry + 3.4), (3.8, -ry + 2.8), (2.6, -ry + 5.2), (0.6, -ry + 3.4),
                (-1.2, -ry + 4.6), (-2.6, -ry + 2.2)]
        cel(draw, Poly([(hx + d * u, hy + v) for (u, v) in lock]), MINO_DK, sh=(0.6, 0.6))
        ear = Poly([(hx - d * 5.0, hy - 2.6), (hx - d * 9.4, hy - 3.2), (hx - d * 11.6, hy - 0.8), (hx - d * 8.6, hy + 0.9), (hx - d * 5.2, hy + 0.6)])
        cel(draw, ear, MINO_FUR, sh=(0.4, 0.5),
            regions=[(Poly([(hx - d * 6.0, hy - 1.7), (hx - d * 9.2, hy - 2.1), (hx - d * 10.3, hy - 0.8), (hx - d * 8.4, hy + 0.1), (hx - d * 6.0, hy - 0.2)]), MINO_LT)])
        _mino_horn_side(draw, hx, hy, ry, d)
        # the muzzle, the bellow, the ring
        cel(draw, Ell(hx + d * 7.4, hy + 4.2, 6.0, 4.9), MINO_LT, sh=(0.0, 0.8))
        if p.strike:
            cel(draw, Poly([(hx + d * 5.0, hy + 6.8), (hx + d * 13.2, hy + 5.6), (hx + d * 12.6, hy + 9.6), (hx + d * 7.0, hy + 9.0)]),
                MINO_MAW, sh=None, lw=0.6)
        Ell(hx + d * 11.2, hy + 3.0, 0.95, 0.85).draw(draw, fill=VOID)
        layer = draw.sub()
        Ell(hx + d * 11.4, hy + 6.2, 1.9, 2.1).draw(layer, fill=None, outline=GOLD, width=1.0)
        draw.merge(layer)
        eye_pair(draw, hx + d * 1.8, hx + d * 6.4, hy - 2.4, d, (220, 50, 40), skin=MINO_FUR, w=4.2, h=4.8)
        stroke(draw, [(hx - d * 0.6, hy - 6.6), (hx + d * 2.4, hy - 5.6), (hx + d * 4.6, hy - 4.2)], 1.3, MINO_DK)
        steam = [((hx + d * 13.6, hy + 4.0), d)]
    else:
        lock = [(-4.4, -ry + 0.4), (-2.2, -ry - 1.8), (0.0, -ry - 0.6), (2.2, -ry - 1.8), (4.4, -ry + 0.4), (3.8, -ry + 3.6), (1.9, -ry + 2.6),
                (0.0, -ry + 5.2), (-1.9, -ry + 2.6), (-3.8, -ry + 3.6)]
        cel(draw, Poly([(hx + u, hy + v) for (u, v) in lock]), MINO_DK, sh=(0.6, 0.6))
        cel(draw, Ell(hx, hy + 5.0, 7.4, 5.4), MINO_LT, sh=(0.8, 0.8))
        if p.strike:
            cel(draw, Ell(hx, hy + 8.4, 3.8, 1.9), MINO_MAW, sh=None, lw=0.6)
        for s in (-1, 1):
            Ell(hx + s * 2.6, hy + 4.4, 1.15, 0.85).draw(draw, fill=VOID)
        layer = draw.sub()
        Ell(hx, hy + 7.6, 2.2, 2.2).draw(layer, fill=None, outline=GOLD, width=1.0)
        draw.merge(layer)
        eye_pair(draw, hx - 5.0, hx + 5.0, hy - 2.6, 0, (220, 50, 40), skin=MINO_FUR, w=4.2, h=4.8)
        for s in (-1, 1):
            stroke(draw, [(hx + s * 1.8, hy - 4.6), (hx + s * 4.8, hy - 5.8), (hx + s * 7.8, hy - 6.6)], 1.3, MINO_DK)
        steam = [((hx - 7.2, hy + 6.4), -1), ((hx + 7.2, hy + 6.4), 1)]
    # the snort: steam from the nostrils as he breathes, a blast of it as he bellows
    rad = (0.0, 1.5, 2.1)[t] if p.idle else (2.6 if p.strike and not d else 0.0)   # (in profile the cut passes there)
    if rad:
        for (sx, sy), s in steam:
            _sb.puff(draw, sx + s * rad * 0.5, sy + rad * 0.4, rad, MINO_STEAM, 0.8, drift=s * 0.8)


def draw_minotaur(draw, ox, oy, direction, frame):
    r = rig(ox, oy, direction, frame, build=1.36, head=1.0, main=0)     # he poses his own arms
    p, d, cx = r.pose, r.d, r.cx
    b = r.breath
    t = p.t if p.idle else 0
    walk = 1.0 if p.walking else 0.0
    hs = d if d else _hold_side(r)            # the axe's hand: his left head-on, the near one in profile
    fs = -hs
    sy, wy = r.sh_y, r.waist_y
    sway = [0.0, 1.0, 0.0, -1.0][frame] if p.kind == "walk" else (0.0, 0.5, 1.0)[t] - (0.8 if p.ready else 0.0) + (1.4 if p.strike else 0.0)
    burn = (0.45, 0.75, 1.0)[t] if p.idle else (1.0 if p.acting else 0.55)
    if p.ready:
        r.head_cy += 1.4                      # the horns lowered to charge
        r.hx += d * 1.2
    elif p.strike:
        r.hx += d * 1.0
    hx, rx = r.hx, r.head_rx
    two, turn, arc = p.acting, 1.0, None
    if d:
        def fwd(g):
            return g if d > 0 else 180.0 - g
        if p.ready:
            # heaved up behind his head, both fists at his nape
            grip, ang, up, down = (cx - d * 5.0, sy - 0.8), fwd(-142.0), 12.0, 9.0
        elif p.strike:
            grip, ang, up, down = (cx + d * 8.6, wy + 0.8), fwd(46.0), 10.0, 8.0
            arc = (cx + d * 6.0, sy + 2.0, 18.0) + ((300, 400) if d > 0 else (240, 140))
        else:
            # carried low at his side, the axe ahead of his chest and the haft back past his hip
            grip = (cx + d * 5.8, r.base_y - 12.2 - b * 0.4 - walk * 0.8)
            ang, up, down = fwd(-32.0 - t * 1.5), 12.0, 9.0
    elif r.back:
        if p.ready:
            # drawn back at his hip toward us, both hands on it
            grip, ang, up, down, turn = (cx + hs * 11.0, wy + 1.2), 90.0 - hs * 40.0, 8.5, 8.0, 0.8
        elif p.strike:
            # beyond him and off to the side, where it shows
            grip, ang, up, down, turn = (cx + hs * 9.0, sy + 3.4), (150.0 if hs < 0 else 30.0), 8.0, 7.0, 0.75
            arc = (cx + hs * 2.0, sy + 4.0, 19.0) + ((290, 390) if hs > 0 else (250, 150))
        else:
            grip = (cx + hs * 14.4, sy + 9.8 - b * 0.5 - walk)
            ang, up, down, turn = -90.0 + hs * (2.0 + t * 1.2), 9.0, r.base_y - 1.4 - (sy + 9.8 - b * 0.5 - walk), 0.86
    else:
        if p.ready:
            # up past his cheek in both hands, the head of it turned
            grip, ang, up, down, turn = (cx + hs * 14.0, sy - 3.0), -90.0 + hs * 18.0, 8.0, 10.0, 0.75
        elif p.strike:
            grip, ang, up, down, turn = (cx - hs * 2.0, wy - 0.4), 90.0 + hs * 50.0, 8.0, 8.0, 0.8
            arc = (cx + hs * 3.0, sy + 2.5, 16.5) + ((-52, 118) if hs > 0 else (232, 62))
        else:
            grip = (cx + hs * 14.4, sy + 9.8 - b * 0.5 - walk)
            ang, up, down, turn = -90.0 + hs * (2.0 + t * 1.2), 9.0, r.base_y - 1.4 - (sy + 9.8 - b * 0.5 - walk), 0.86
    h_pts = _sb.arm_to(r, hs, grip[0], grip[1], 1.5)
    grip = h_pts[3]
    if two:
        f_at = _sb.second_grip(grip, ang, 3.8)
        f_pts = _sb.arm_to(r, fs, f_at[0], f_at[1], 1.6)
    else:
        f_pts = arm_pts(r, fs)

    def axe():
        _mino_axe(draw, grip[0], grip[1], ang, up, down, turn, burn)

    def cut():
        if arc:
            _sb.slash(draw, arc[0], arc[1], arc[2], arc[3], arc[4], MINO_ARC, width=4.6, rim=MINO_ARC_RIM)

    def hands():
        if two:
            _mino_hand(r, draw, fs, f_pts[3])
        _mino_hand(r, draw, hs, grip)

    if r.back:
        cut()                                   # the blow lands beyond him
        if p.strike:
            axe()
            _mino_arm(r, draw, hs, h_pts)
            _mino_arm(r, draw, fs, f_pts)
            hands()
    if d:
        # a bull's tail behind him, and the far arm
        tail = bez((cx - d * 4.2, r.hip_y - 2.0), (cx - d * (12.0 + sway * 0.6), r.hip_y - 3.4), (cx - d * (10.2 + sway), r.base_y - 7.4), 6)
        cel(draw, Limb(tail, [1.3, 1.2, 1.1, 1.0, 1.0, 0.9, 0.9]), MINO_FUR, sh=(0.4, 0.3))
        _mino_tuft(draw, tail[-1][0], tail[-1][1] - 0.6, 90 + d * (8 + sway * 8))
        _mino_arm(r, draw, fs, f_pts)
        if not two:
            _mino_hand(r, draw, fs, f_pts[3])
    rig_legs(r, draw, MINO_FUR, MINO_HOOF, width=1.14)
    # the torso, a pale patch on the chest, and the baldric over his right shoulder
    if d:
        chest = _mino_chest(r)
        cel(draw, chest, MINO_FUR, sh=(1.5, 0.9),
            regions=[(Ell(cx + d * 5.4, sy + 3.4, 3.0, 4.4), MINO_LT), (Ell(hx, chest.pts[0][1] + 0.4, rx * 0.62, 2.3), shade(MINO_FUR))])
        strap = [(cx - d * 5.6, sy - 1.6), (cx + d * 6.6, wy + 0.2)]
    else:
        chest = _mino_kit_torso(r)
        rig_torso(r, draw, MINO_FUR)
        if not r.back:
            cel(draw, Ell(cx, sy + 3.4, 4.6, 4.0), MINO_LT, sh=None, line=False)
        k = -1 if not r.back else 1             # his right shoulder, whichever way he faces
        strap = [(cx + k * (r.sh_w - 1.2), sy - 2.6), (cx - k * (r.hip_w - 0.4), wy + 0.8)]
    clipped(draw, chest, lambda l: stroke(l, strap, 2.0, MINO_DK))
    if not r.back:
        # a gold ring on the baldric over his heart
        mx, my = strap[0][0] + (strap[1][0] - strap[0][0]) * 0.34, strap[0][1] + (strap[1][1] - strap[0][1]) * 0.34
        layer = draw.sub()
        Ell(mx, my, 1.5, 1.5).draw(layer, fill=None, outline=GOLD, width=0.9)
        draw.merge(layer)
    rig_robe(r, draw, MINO_KILT, top=wy + 0.6, hem=r.hip_y + 4.0, flare=2.0, split=True, trim=GOLD)
    rig_belt(r, draw, LEATHER, buckle=GOLD)
    if r.back:
        # the tail, out from under the belt and down over the kilt
        tail = bez((cx, wy + 3.0), (cx + sway * 1.4, r.hip_y + 2.0), (cx + sway * 2.6, r.base_y - 6.6), 5)
        cel(draw, Limb(tail, [1.2, 1.1, 1.0, 1.0, 0.9, 0.9]), MINO_FUR, sh=(0.4, 0.3))
        _mino_tuft(draw, tail[-1][0], tail[-1][1] - 0.6, 90 - sway * 14)
    if d:
        if p.ready:
            axe()                               # behind his head, over his back
        _mino_arm(r, draw, hs, h_pts)
        _sb.pauldron(r, draw, hs, MINO_IRON, trim=GOLD, size=1.15, spike=MINO_HORN)
    elif not (r.back and p.strike):
        _mino_arm(r, draw, fs, f_pts)
        if not two:
            _mino_hand(r, draw, fs, f_pts[3])
        _mino_arm(r, draw, hs, h_pts)
        if r.back and not p.acting:
            axe()
            _mino_hand(r, draw, hs, grip)
        _sb.pauldron(r, draw, fs, MINO_IRON, trim=GOLD, size=1.15, spike=MINO_HORN)
    else:
        _sb.pauldron(r, draw, fs, MINO_IRON, trim=GOLD, size=1.15, spike=MINO_HORN)
    _mino_head(r, draw, p, t)
    if r.back:
        if p.ready:
            axe()
            hands()
        return
    cut()
    if not (d and p.ready):
        axe()
    hands()


# ===================================================================
# MEDUSA (88) -- snakes for hair, a serpent's tail, eyes that petrify
#
# The gorgon as a fantasy MMO's huntress: a serpent's tail under a purple chiton belted in gold,
# snakes for hair, a gold tiara set with a gorgon's eye that burns, a bow of gold whose limbs end
# in serpents' heads, a quiver of snake-headed arrows at her right hip. Standing, her snakes are
# never still, each swaying its own way and back, her tail's tip curling and the eye in her tiara
# burning up and down. To attack she draws the bow, her snakes drawn back with it ("ready"), and
# looses: what flies is the game's own venom bolt, one of her snakes curled into a ring with its
# tail in its mouth, shedding flakes of stone, while her snakes hiss at her target ("strike").
# ===================================================================

MED_SKIN = (216, 234, 204)
MED_SNAKE = (60, 150, 88)       # a deep emerald: (96,174,92) was the grass's own colour, and the Serpent's
MED_CAP = (40, 104, 70)         # the scalp the snakes grow from, darker, so they show against it
MED_BELLY = (236, 222, 136)
MED_ROBE = (132, 70, 160)
MED_EYE = (255, 210, 40)
MED_BOW = (238, 186, 84)        # the bow's gold: not her green, nor her purple
MED_GRIP = (84, 46, 92)
MED_STRING = (246, 240, 222)
MED_QUIVER = (110, 62, 58)
MED_GAZE = (190, 255, 120)      # the gorgon's eye in her tiara, and the light it throws
MED_VENOM = (150, 236, 110)     # the air the loosed snake parts, on a rim of deep green that holds on snow
MED_VENOM_RIM = (30, 96, 52)
MED_STONE = (150, 152, 158)     # the flakes of stone it sheds
MED_MOUTH = (176, 36, 56)


def _med_spline(pts, n=4):
    """A smooth curve through the given points (Catmull-Rom), n steps a span."""
    ext = [pts[0]] + list(pts) + [pts[-1]]
    out = []
    for i in range(1, len(ext) - 2):
        p0, p1, p2, p3 = ext[i - 1], ext[i], ext[i + 1], ext[i + 2]
        for k in range(n):
            t = k / float(n)
            out.append(tuple(0.5 * (2 * p1[j] + (p2[j] - p0[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t * t +
                                    (3 * p1[j] - p0[j] - 3 * p2[j] + p3[j]) * t * t * t) for j in (0, 1)))
    out.append(tuple(pts[-1]))
    return out


def _med_tube(pts, widths, n=4):
    """The curve through `pts` and a half-width for each of its points."""
    w = []
    for i in range(len(pts) - 1):
        w += [widths[i] + (widths[i + 1] - widths[i]) * k / float(n) for k in range(n)]
    return _med_spline(pts, n), w + [widths[-1]]


class _MedBelly(object):
    """The pale belly of a snake's body, as a region for `blob`: the band of `shapes` along the
    side that `off` points to (her front and the ground, in profile)."""

    def __init__(self, shapes, off):
        self.shapes, self.off = shapes, off

    def draw(self, layer, fill=None, outline=None, width=1):
        for shp in self.shapes:
            shp.draw(layer, fill=fill)
        for shp in self.shapes:
            shp.shift(-self.off[0], -self.off[1]).draw(layer, fill=(0, 0, 0, 0))


def _med_snake(draw, pts, w=2.4, hiss=0.0):
    """One snake of her hair: a thick body through `pts` ending in a head wider than its neck,
    with a red eye; `hiss` (0 to 1) puts its forked tongue out. One mass, so there is no seam where
    the head begins. Nine straight stubs with a bead on the end were a pincushion at 77px; a snake
    needs its curve and its head."""
    c = _med_spline(pts)
    n = len(c) - 1
    (x1, y1), (x2, y2) = c[-2], c[-1]
    ang = math.degrees(math.atan2(y2 - y1, x2 - x1))
    k = w / 1.9
    if hiss:
        # the tongue out ahead of its snout, forked (open jaws in red were a red flower at 77px)
        fork = xform([(4.0, 0.0), (4.0 + 1.8 * hiss, 0.0), (4.8 + 2.2 * hiss, -0.9), (4.0 + 1.8 * hiss, 0.0), (4.8 + 2.2 * hiss, 0.9)], x2, y2, ang, k)
        stroke(draw, fork[:3], 0.7, MED_MOUTH)
        stroke(draw, fork[3:] + [fork[1]], 0.7, MED_MOUTH)
    head = Poly(xform([(-1.8, -1.3), (0.4, -2.3), (2.8, -1.7), (4.4, 0.0), (2.8, 1.7), (0.4, 2.3), (-1.8, 1.3)], x2, y2, ang, k))
    blob(draw, [Limb(c, [w * (1.0 - 0.2 * i / n) for i in range(n + 1)], cap=False), head], MED_SNAKE, sh=(0.5, 0.6))
    e1, e2 = xform([(1.5, -0.9), (1.5, 0.9)], x2, y2, ang, k)
    ex, ey = e1 if e1[1] <= e2[1] else e2
    Ell(ex, ey, 0.85 * k, 0.85 * k).draw(draw, fill=(250, 70, 60))


def _med_bow(draw, x, y, aim, pull=0.0, h=12.0, belly=3.8):
    """Her bow gripped at (x, y) and aimed along `aim`: a gold recurve, each limb ending in a
    serpent's head turned back toward her, a dark leather grip, its string drawn `pull` back from
    between the tips. Says where the string is drawn to."""
    def at(pts):
        return xform(pts, x, y, aim)

    b, hh = belly, h
    nock = (-b - pull, 0.0)
    line = at([(-b + 0.4, -hh), nock, (-b + 0.4, hh)])
    stroke(draw, line, 1.0, (70, 56, 70))
    stroke(draw, line, 0.45, MED_STRING)
    stave = [(-b + 1.0, -hh - 0.4), (-b, -hh), (-b * 0.42, -hh * 0.56), (0.0, 0.0), (-b * 0.42, hh * 0.56), (-b, hh), (-b + 1.0, hh + 0.4)]
    cel(draw, Limb(at(stave), [0.7, 1.0, 1.4, 1.65, 1.4, 1.0, 0.7], cap0=True), MED_BOW, sh=None, lw=0.8)
    for j in (-1, 1):
        # the serpent's head at the tip, its snout toward the string
        hx, hy = at([(-b + 1.6, j * (hh + 0.9))])[0]
        cel(draw, Poly(at([(-b + 0.4, j * (hh - 0.4)), (-b + 2.6, j * (hh + 0.2)), (-b + 2.0, j * (hh + 2.0)), (-b - 0.2, j * (hh + 1.6))])),
            MED_BOW, sh=None, lw=0.6)
        Ell(hx, hy, 0.45, 0.45).draw(draw, fill=(210, 40, 50))
    cel(draw, Limb(at([(-0.5, -2.4), (0.0, 0.0), (-0.5, 2.4)]), [1.75, 1.9, 1.75], cap0=True), MED_GRIP, sh=None, lw=0.7)
    return at([nock])[0]


def _med_arrow(draw, x, y, ang, length=14.0):
    """One of her arrows, its nock at (x, y) and its head along `ang`: a dark shaft fletched in
    green, a snake's head for its point."""
    def at(pts):
        return xform(pts, x, y, ang)

    L = length
    stroke(draw, at([(0.0, 0.0), (L - 2.4, 0.0)]), 1.5, (70, 50, 58))
    stroke(draw, at([(0.2, 0.0), (L - 2.6, 0.0)]), 0.7, (182, 150, 118))
    for j in (-1, 1):
        cel(draw, Poly(at([(0.3, j * 0.3), (0.9, j * 2.0), (4.0, j * 2.0), (5.0, j * 0.3)])), MED_SNAKE, sh=None, lw=0.5)
    cel(draw, Poly(at([(L - 3.8, -1.2), (L - 2.2, -1.9), (L, -0.6), (L + 0.4, 0.0), (L, 0.6), (L - 2.2, 1.9), (L - 3.8, 1.2)])),
        MED_SNAKE, sh=None, lw=0.6)
    ex, ey = at([(L - 1.8, -0.9)])[0]
    Ell(ex, ey, 0.5, 0.5).draw(draw, fill=(250, 70, 60))


def _med_ouroboros(draw, x, y, ang, k=1.0):
    """What the game flies for her: one of her snakes curled into a ring with its tail in its mouth,
    a pale belly round its inside, a gold eye, flying along `ang` with the air it parts and flakes of
    stone shed behind it."""
    a = math.radians(ang)
    tx, ty = math.cos(a), math.sin(a)
    nx, ny = -ty, tx
    R = 3.4 * k
    for (v, a0, a1, w) in ((0.0, -R - 7.0 * k, -R - 0.6, 1.1), (-2.6 * k, -R - 4.2 * k, -R + 0.6, 0.65), (2.6 * k, -R - 4.2 * k, -R + 0.6, 0.65)):
        line = [(x + tx * a0 + nx * v, y + ty * a0 + ny * v), (x + tx * a1 + nx * v, y + ty * a1 + ny * v)]
        stroke(draw, line, w + 0.9, MED_VENOM_RIM)
        stroke(draw, line, w, MED_VENOM)
    for (u, v, s) in ((-R - 2.8, -2.0, 0.9), (-R - 5.2, 1.4, 0.75), (-R - 7.4, -0.6, 0.6)):
        px, py = x + tx * u * k + nx * v * k, y + ty * u * k + ny * v * k
        cel(draw, Poly([(px, py - s * 1.3), (px + s * 1.1, py), (px, py + s * 1.1), (px - s, py)]), MED_STONE, sh=None, lw=0.5)
    ring = arc_pts(x, y, R, R * 0.92, ang - 150.0, ang + 175.0, 22)
    cel(draw, Limb(ring, [1.55 * k * (1.0 - 0.45 * i / float(len(ring) - 1)) for i in range(len(ring))]), MED_SNAKE, sh=None, lw=0.8)
    stroke(draw, arc_pts(x, y, R - 0.9 * k, (R - 0.9 * k) * 0.92, ang - 140.0, ang + 120.0, 16), 0.7 * k, MED_BELLY)
    hx, hy = x + math.cos(math.radians(ang - 150.0)) * R, y + math.sin(math.radians(ang - 150.0)) * R * 0.92
    cel(draw, Ell(hx, hy, 2.0 * k, 1.7 * k), MED_SNAKE, sh=(0.3, 0.3), lw=0.7)
    Ell(hx - 0.4 * k, hy - 0.5 * k, 0.6 * k, 0.6 * k).draw(draw, fill=MED_EYE)


def _med_quiver(draw, x, y, s, far=False):
    """The quiver at her right hip, its mouth at (x, y) by her belt, leaning out to side `s`:
    leather banded in gold, three green-fletched arrows standing out of it."""
    ang = 90.0 - s * 26.0
    for (k, ln) in ((-1.2, 3.4), (0.1, 4.6), (1.3, 3.0)):
        stroke(draw, xform([(0.5, k * 0.7), (-ln, k)], x, y, ang), 0.6, (182, 150, 118))
        cel(draw, Poly(xform([(-ln - 0.6, k - 0.9), (-ln + 2.0, k - 0.9), (-ln + 2.6, k), (-ln + 2.0, k + 0.9), (-ln - 0.6, k + 0.9)], x, y, ang)),
            MED_SNAKE if not far else shade(MED_SNAKE, 0.7), sh=None, lw=0.5)
    col = MED_QUIVER if not far else shade(MED_QUIVER, 0.7)
    cel(draw, Poly(xform([(0.0, -2.2), (9.0, -1.7), (10.0, 0.0), (9.0, 1.7), (0.0, 2.2)], x, y, ang)), col, sh=(0.5, 0.5))
    for u in (0.0, 6.4):
        cel(draw, Poly(xform([(u - 0.6, -2.3), (u + 0.9, -2.2), (u + 0.9, 2.2), (u - 0.6, 2.3)], x, y, ang)), GOLD, sh=None, lw=0.5)


def _med_arm(r, draw, side, pts):
    s0, e, w = pts[0], pts[1], pts[2]
    near = r.near(side)
    cel(draw, Limb([s0, e, w], [2.0, 1.8, 1.6]), MED_SKIN if near else shade(MED_SKIN, 0.6), sh=(0.8, 0.4))
    cel(draw, Ell(e[0], e[1], 2.3, 1.2), GOLD if near else shade(GOLD, 0.6), sh=None, lw=0.6)
    cel(draw, Ell(w[0], w[1] + 0.1, 1.9, 0.9), GOLD if near else shade(GOLD, 0.6), sh=None, lw=0.5)


def draw_medusa(draw, ox, oy, direction, frame):
    r = rig(ox, oy, direction, frame, build=0.94, bob=0, main=0)      # she places her own arms
    p, d, cx = r.pose, r.d, r.cx
    b, sy = r.breath, r.sh_y
    t = p.t if p.idle else 0
    walk = p.kind == "walk"
    sway = [0.0, 1.0, 0.0, -1.0][frame] if walk else 0.0
    curl = (0.0, 0.7, 1.3)[t]
    base = r.base_y
    top = r.waist_y + 2.4       # under the belt, where woman turns to serpent
    bs = d if d else _hold_side(r)          # the bow hand: the near one in profile
    ss = -bs
    qs = d if d else (-1 if not r.back else 1)      # her right hip, whichever way she faces

    # --- the bow: where it is gripped, how it is aimed and drawn, what is on it or has left it ---
    pull, h, belly, nocked, loosed, free, beyond = 0.0, 11.0, 3.6, None, None, None, False
    if d:
        def fwd(a):
            return a if d > 0 else 180.0 - a
        if p.ready:
            grip, aim, pull, h, belly, nocked = (cx + d * 13.6, sy + 5.2), fwd(0.0), 8.0, 8.6, 6.2, 17.6
        elif p.strike:
            grip, aim, h, belly, free = (cx + d * 12.4, sy + 5.6), fwd(4.0), 10.0, 3.2, (cx - d * 6.0, sy + 1.6)
            loosed = ((cx + d * 20.6, sy + 4.4), fwd(0.0))
        else:
            grip = (cx + d * 9.4, r.hip_y - 2.0 - b * 0.5 - abs(sway) * 0.3)
            aim = fwd(24.0 - b * 3.0 + sway * 2.0)
    elif p.acting:
        beyond = r.back
        aim = (-90.0 + bs * 28.0) if r.back else (90.0 - bs * 28.0)
        a = math.radians(aim)
        if p.ready:
            grip = (cx + bs * 9.4, sy - 3.0) if r.back else (cx + bs * 5.0, r.waist_y + 3.2)
            pull, h, belly, nocked = 5.4, 9.4, 5.4, (14.6 if r.back else 13.2)
        else:
            grip = (cx + bs * 9.0, sy - 2.6) if r.back else (cx + bs * 5.0, r.waist_y + 2.8)
            h, belly = 10.6, 3.2
            free = (cx + ss * (r.sh_w + 5.0), sy + 0.8) if r.back else (cx + ss * (r.sh_w + 4.6), sy - 0.4)
            loosed = ((cx + bs * 18.4, sy - 6.0), -90.0 + bs * 30.0) if r.back else ((cx + bs * 14.6, sy + 3.4), 90.0 - bs * 30.0)
    else:
        a = 8.0 + b * 2.0 + sway * bs * 1.5
        grip, aim = (cx + bs * (r.sh_w + 6.0), r.hip_y - 2.6 - b * 0.6), (a if bs > 0 else 180.0 - a)
    a = math.radians(aim)
    nock = (grip[0] - math.cos(a) * (belly + pull), grip[1] - math.sin(a) * (belly + pull))
    state = {}

    def bow():
        _med_bow(draw, grip[0], grip[1], aim, pull, h, belly)

    def bow_arm():
        pts = _sb.arm_to(r, bs, grip[0], grip[1], stretch=1.6)
        _med_arm(r, draw, bs, pts)

    def string_arm():
        s0 = r.shoulder(ss)
        if free is not None:
            pts = _sb.arm_to(r, ss, free[0], free[1])
            state["hand"] = pts[3]
        elif p.ready:
            n = nock
            if d:
                pts = _sb.arm_to(r, ss, n[0], n[1])
            elif r.back:
                n = (cx + ss * 2.4, sy - 1.6)
                e = (cx + ss * (r.sh_w + 4.6), sy + 1.6)
                pts = (s0, e, (n[0] + ss * 1.0, n[1] + 0.3), n)
            else:
                e = (cx + ss * (r.sh_w + 3.6), sy + 3.0)
                pts = (s0, e, (n[0] + ss * 1.0, n[1] + 0.2), n)
            state["hand"] = n
        else:
            pts = arm_pts(r, ss)
            state["hand"] = pts[3]
        _med_arm(r, draw, ss, pts)

    def hands():
        if not beyond:
            _sb.rig_hand_at(r, draw, bs, grip, MED_SKIN)
        if (beyond and p.ready) or (d and not p.acting):
            return
        _sb.rig_hand_at(r, draw, ss, state["hand"], MED_SKIN)

    def arrows():
        if nocked:
            _med_arrow(draw, nock[0], nock[1], aim, nocked)
        if loosed:
            _med_ouroboros(draw, loosed[0][0], loosed[0][1], loosed[1], 1.0)

    # --- the serpent's body ---
    if d:
        # in profile she stands on the bend of her tail and the rest of it trails behind her,
        # a hump travelling down it as she goes, its tip curling as she stands
        h1, h2 = [0.5, 1.9, 0.5, 0.0][frame], [0.5, 0.0, 0.5, 1.9][frame]

        def P(u, v):
            return (cx + d * u, base - v)
        tail, tw = _med_tube([P(0.6, 4.4), P(-3.6, 4.0), P(-9.0, 3.4 + h1), P(-14.6, 2.7 + h2), P(-19.2, 2.0 + curl * 0.6),
                              P(-21.4 + curl * 0.8, 5.6 + sway * 0.8 + curl * 1.6)],
                             [4.4, 4.0, 3.4, 2.7, 1.8, 0.5])
        shapes = [Limb([(cx + d * 0.2, top), P(1.0, 7.6), P(0.8, 4.8)], [5.0, 4.8, 4.6]), Ell(cx + d * 0.7, base - 4.6, 4.6, 4.6),
                  Limb(tail, tw)]
        blob(draw, shapes, MED_SNAKE, sh=(1.0, 0.8), regions=[(_MedBelly(shapes, (d * 2.2, 1.9)), MED_BELLY)])
    else:
        # head-on she rises out of one coil, its tip curled up beside her (on her own left)
        k = 1 if not r.back else -1
        tx = cx + k * 10.6
        tip, tw = _med_tube([(tx - k * 3.0, base - 3.2), (tx + k * 3.6, base - 3.8), (tx + k * (5.8 - curl * 0.5), base - 8.6 + sway * 0.5),
                             (tx + k * (3.4 - curl * 1.4) + sway * 0.9, base - 13.4 + curl * 0.6)], [2.9, 2.5, 1.8, 0.5])
        cel(draw, Limb(tip, tw), MED_SNAKE, sh=(0.5, 0.5))
        ccx = cx + sway * 0.7
        regs = []
        if not r.back:
            regs = [(Poly(arc_pts(ccx, base - 3.6, 11.0, 2.7, 15, 165, 12)), MED_BELLY),
                    (Limb([(cx, top), (cx + sway * 0.4, base - 4.6)], [3.3, 3.0], cap=False), MED_BELLY)]
        blob(draw, [Ell(ccx, base - 3.6, 12.4, 3.9), Limb([(cx, top), (cx + sway * 0.4, base - 4.6)], [r.hip_w - 0.5, 5.4], cap=False)],
             MED_SNAKE, sh=(1.0, 0.9), regions=regs)
        if not r.back:
            for v in (7.2, 9.4):
                stroke(draw, [(cx - 2.6, base - v), (cx + 2.6, base - v)], 0.5, shade(MED_BELLY, 1.6))

    # --- her snakes: where each grows from and lies (head-on, in profile), each swaying its own way ---
    hx, hy, rx, ry = r.hx, r.head_cy, r.head_rx, r.head_ry
    m = -1 if d < 0 else 1
    reach = 0.88 if p.ready else 1.0
    hiss = 1.0 if p.strike else 0.0

    def snake(pts, i):
        g = math.sin(frame * math.pi / 2.0 + i * 1.9) if walk else math.sin(i * 1.9)
        wa = i * 2.4 + 0.6                       # which way this one sways standing
        q = [(u * (reach if j else 1.0), v * (reach if j else 1.0)) for j, (u, v) in enumerate(pts)]
        q = [(hx + m * u, hy + v) for (u, v) in q]
        q = [q[0]] + [(x + g * (0.9 if j % 2 == 0 else -0.9) + math.cos(wa) * curl * 0.9 * (j + 1) / len(q),
                       y + math.sin(wa) * curl * 0.7 * (j + 1) / len(q)) for j, (x, y) in enumerate(q[1:-1])] + \
            [(q[-1][0] - g * 0.7 + math.cos(wa) * curl * 1.3, q[-1][1] + math.sin(wa) * curl * 1.0)]
        _med_snake(draw, q, hiss=hiss)

    if d:
        behind = ([(-1.0, -9.5), (1.2, -13.6), (4.6, -15.4), (7.6, -14.2)],
                  [(-9.0, -6.0), (-14.0, -8.4), (-17.2, -6.0), (-16.6, -2.4)],
                  [(-10.0, 1.0), (-14.6, 3.5), (-15.0, 8.0), (-12.4, 11.4)])
        over = ([(-4.0, -3.5), (-7.0, 1.5), (-5.0, 6.6), (-7.6, 9.6)],)
    else:
        behind = ([(0.5, -9.5), (2.2, -12.4), (-0.4, -14.4), (0.6, -16.6)],
                  [(-7.0, -8.0), (-11.8, -10.2), (-14.8, -12.6), (-16.4, -15.6)],
                  [(7.0, -8.0), (11.8, -10.6), (15.4, -12.2), (17.6, -14.6)],
                  [(-11.0, -2.0), (-15.4, 0.5), (-16.2, 5.0), (-14.2, 8.6), (-16.6, 10.8)],
                  [(11.0, -2.0), (15.4, 0.5), (16.2, 5.0), (14.2, 8.6), (16.6, 10.8)])
        over = () if not r.back else ([(-3.5, -4.0), (-6.5, 2.0), (-3.6, 7.6), (-6.4, 11.6)], [(5.0, -1.0), (8.0, 3.6), (6.2, 8.2)])

    def head():
        for i, pts in enumerate(behind):
            snake(pts, i)
        head_skull(r, draw, MED_SKIN, ears=False)
        if r.back:
            # the whole back of her head is scalp: a hairline here left a row of pale teeth on her nape
            cel(draw, Ell(hx, hy - 0.2, rx + 1.0, ry + 1.0), MED_CAP, sh=(1.1, 1.3))
        else:
            head_face(r, draw, MED_SKIN, iris=MED_EYE, mood="sharp", mouth="open" if p.strike else ("set" if p.ready else "smirk"),
                      blush=False, brows=True, brow_color=MED_CAP, tilt=0.6 if p.acting else 0.0)
            rig_hair(r, draw, MED_CAP, dict(vol=1.2, fringe=((-0.6, 3.6), (-0.2, 4.4), (0.2, 4.4), (0.6, 3.6)), sweep=0.0, side=4.0, back=7.0),
                     skin=MED_SKIN)
            # a gold tiara on the brow, set with the gorgon's eye
            gaze = (0.55, 0.8, 1.0)[t] if p.idle else (1.3 if p.strike else (0.9 if p.ready else 0.6))
            if d:
                cel(draw, Poly([(hx + d * 11.6, hy - 3.2), (hx + d * 8.8, hy - 9.0), (hx + d * 3.6, hy - 8.4), (hx + d * 3.6, hy - 6.4),
                                (hx + d * 7.8, hy - 6.8), (hx + d * 9.6, hy - 3.0)]), GOLD, sh=(0.4, 0.4), lw=0.8)
                ex, ey, ew = hx + d * 8.2, hy - 7.6, 1.6
            else:
                cel(draw, Poly([(hx - 7.2, hy - ry + 4.6), (hx - 3.4, hy - ry + 1.8), (hx, hy - ry - 3.4), (hx + 3.4, hy - ry + 1.8),
                                (hx + 7.2, hy - ry + 4.6), (hx, hy - ry + 3.0)]), GOLD, sh=(0.4, 0.4), lw=0.8)
                ex, ey, ew = hx, hy - ry + 0.6, 2.2
            _sb.glow(draw, ex, ey, 3.2 + 1.6 * gaze, MED_GAZE, 0.5 + 0.4 * gaze)
            cel(draw, Ell(ex, ey, ew, ew * 0.62), (248, 250, 236), sh=None, lw=0.6, line_color=(120, 84, 30))
            Ell(ex, ey, ew * 0.62, ew * 0.56).draw(draw, fill=mix((90, 200, 80), MED_GAZE, min(1.0, gaze * 0.6)))
            Ell(ex, ey, 0.32, ew * 0.48).draw(draw, fill=(30, 40, 30))
            if p.strike:
                _sb.burst(draw, ex, ey, 4.2, MED_GAZE, points=4, rot=45.0, strength=0.8)
        for i, pts in enumerate(over):
            snake(pts, i + 5)

    # --- drawn back to front ---
    if r.back:
        if beyond:
            bow()
            if nocked:
                _med_arrow(draw, nock[0], nock[1], aim, nocked)
            bow_arm()
            _sb.rig_hand_at(r, draw, bs, grip, MED_SKIN)
            string_arm()
        _med_quiver(draw, cx + qs * 6.6, r.waist_y + 1.6, qs)
        rig_torso(r, draw, MED_ROBE, bottom=r.waist_y + 3.0)
        rig_belt(r, draw, GOLD, buckle=MED_SNAKE)
        if not beyond:
            bow()
            bow_arm()
            string_arm()
        head()
        hands()
        if loosed:
            # gone beyond her: the flash of its going and the snake flying, out past her hair where it shows
            _sb.burst(draw, loosed[0][0] - bs * 1.6, loosed[0][1] + 3.0, 5.0, MED_VENOM, points=5, rot=-90.0, rim=MED_VENOM_RIM, fat=1.4)
            _med_ouroboros(draw, loosed[0][0], loosed[0][1], loosed[1], 0.9)
        return
    if d:
        _med_quiver(draw, cx - d * 3.4, r.waist_y + 1.8, -d, far=False)
        string_arm()                            # the far arm
        if not p.acting:
            _sb.rig_hand_at(r, draw, ss, state["hand"], MED_SKIN)
    rig_torso(r, draw, MED_ROBE, bottom=r.waist_y + 3.0)
    rig_belt(r, draw, GOLD, buckle=MED_SNAKE)
    if not d:
        _med_quiver(draw, cx + qs * 7.0, r.waist_y + 1.6, qs)
    if d or not p.acting:
        bow()
    bow_arm()
    if not d:
        string_arm()
    head()
    if not d and p.acting:
        bow()
    arrows()
    hands()


# ===================================================================
# CERBERUS (89) -- three heads, spiked collars, fire in its fur
#
# The hound at the gate, as a fantasy MMO's boss: a near-black hound marked in tan as a guard
# dog is (its muzzles, its chest, its paws), three heads on three necks, each in a spiked collar
# of steel (the middle one set with a coal from the gate that glows), a mane of fire down its
# back, fire showing through cracks in its hide and burning at its tail's tip, eyes like coals.
# It lays itself out (`pose()`), and its three heads each have a job in every pose. Standing,
# one looks about, one pants, one keeps its nose to the ground, its flames lick and its tail
# swings. To attack it crouches, one head snarling, one with fire gathering in its jaws, one
# with its ears laid back ("ready"); then one spits the magma ball the game flies, one snaps
# and one bays ("strike").
# ===================================================================

CER = (108, 70, 84)
CER_DK = (78, 50, 66)           # the far legs and the far neck: a tone under the body, so the near ones stand off them
CER_LT = (196, 142, 124)        # the tan of its muzzles, its chest and its paws
CER_LAVA = (255, 118, 44)
CER_EYE = (255, 206, 70)
CER_COLLAR = (176, 182, 200)    # steel: a dark collar on dark fur was no collar
CER_SPIKE = (236, 238, 244)
CER_FIRE = (CER_LAVA, (255, 190, 80), (255, 240, 170))
CER_NOSE = (40, 28, 38)
CER_GUM = (150, 30, 44)
CER_TONGUE = (236, 110, 124)
CER_COAL = (255, 92, 40)        # the stone in the middle collar
CER_BALL = ((236, 70, 20), (255, 150, 44), (255, 238, 160))     # the magma ball as the game flies it


def _cer_frame(x, y, d, k, tilt):
    """Local (u ahead, v down) to the frame, for a head at (x, y) facing d, scaled k, its nose
    raised `tilt` degrees."""
    s, c = math.sin(math.radians(tilt)), math.cos(math.radians(tilt))

    def P(u, v):
        a, b = u * c + v * s, -u * s + v * c
        return (x + d * a * k, y + b * k)
    return P


def _cer_head_side(draw, x, y, d, k=1.0, tilt=0.0, gape=0.0, snarl=False, fire=0.0, ears=0.0, far=False, tongue=0.0):
    """One head in profile, centred on (x, y) facing d: a hound's long skull, tall ears (laid back
    by `ears`), a tan muzzle with a black nose, an eye like a coal under a brow; `gape` drops its
    jaw, `snarl` draws its lip off its fangs, `fire` lights its open mouth, `tongue` hangs one out."""
    P = _cer_frame(x, y, d, k, tilt)

    def PP(pts):
        return Poly([P(u, v) for (u, v) in pts])
    col = CER if not far else CER_DK
    tan = CER_LT if not far else shade(CER_LT, 0.6)
    for (off, cl) in (((2.0, -0.3), shade(col, 0.7)), ((0.0, 0.0), col)):
        cel(draw, PP([(-3.8 + off[0], -2.4 + off[1]), (-5.4 - 2.8 * ears + off[0], -10.6 + 3.0 * ears + off[1]),
                      (0.4 + off[0], -4.4 + off[1])]), cl, sh=(0.5, 0.5), lw=0.8)
    if gape:
        # the jaw dropped from its hinge under the eye, the mouth open behind the fangs
        a = math.radians(-34.0 * gape)
        sa, ca = math.sin(a), math.cos(a)

        def J(u, v):
            du, dv = u - 2.4, v - 2.4
            return (2.4 + du * ca + dv * sa, 2.4 - du * sa + dv * ca)
        jt = J(10.2, 2.6)
        PP([(2.0, 1.6), (11.0, 1.6), (jt[0] + 0.3, jt[1] - 0.5), J(3.0, 4.2)]).draw(draw, fill=CER_GUM)
        if fire:
            _sb.glow(draw, *P(8.6, 2.6 + 1.6 * gape), 3.6 + 2.0 * fire, CER_LAVA, 0.6 + 0.4 * fire)
            PP([J(3.4, 3.0), (10.4, 2.0), jt]).draw(draw, fill=mix(CER_LAVA, (255, 230, 150), 0.4))
        else:
            PP([J(4.4, 3.2), J(9.0, 3.0), J(8.6, 3.8), J(4.8, 4.0)]).draw(draw, fill=CER_TONGUE)
        cel(draw, Limb([P(*J(2.6, 3.4)), P(*J(6.6, 3.6)), P(*J(10.4, 3.2))], [2.0 * k, 1.7 * k, 1.2 * k]), tan, sh=(0.0, 0.5))
        Poly([P(*J(9.0, 2.6)), P(*J(10.0, 2.6)), P(*J(9.4, 1.0))]).draw(draw, fill=TOOTH)
    skull = [Poly([P(5.6 * math.cos(2 * math.pi * i / 22), 5.0 * math.sin(2 * math.pi * i / 22)) for i in range(22)]),
             Limb([P(2.0, 0.2), P(10.4, 0.6)], [3.5 * k, 2.4 * k])]
    if not gape:
        skull.append(Limb([P(2.6, 2.6), P(9.6, 2.4)], [1.8 * k, 1.3 * k]))
    lips = PP([(2.4, 0.9 if not gape else 1.0), (12.0, 0.4), (12.0, 6.0), (2.4, 6.0)])
    brow = PP([(-0.4, -4.2), (2.0, -4.8), (3.4, -3.6), (1.2, -3.0)])
    blob(draw, skull, col, sh=(1.0, 0.9), regions=_cer_coat(skull, [(lips, tan), (brow, tan)], (1.0, 0.9)))
    cel(draw, PP([(9.6 + 1.6 * math.cos(2 * math.pi * i / 14), -0.2 + 1.2 * math.sin(2 * math.pi * i / 14)) for i in range(14)]),
        CER_NOSE, sh=None, line=False)
    if gape:
        Poly([P(9.6, 1.4), P(10.4, 1.4), P(10.0, 3.2)]).draw(draw, fill=TOOTH)
    elif snarl:
        # the lip drawn back: the gum, the fangs bared over it, the muzzle wrinkled
        PP([(4.6, 1.4), (10.0, 1.0), (10.0, 2.4), (5.0, 2.6)]).draw(draw, fill=CER_GUM)
        for (u0, v1) in ((9.2, 3.4), (6.4, 3.0)):
            PP([(u0 - 0.6, 1.4), (u0 + 0.6, 1.4), (u0, v1)]).draw(draw, fill=TOOTH)
        for u0 in (5.2, 6.8):
            stroke(draw, [P(u0, -1.8), P(u0 + 0.7, -0.8)], 0.55, shade(CER, 1.5))
    else:
        stroke(draw, [P(4.8, 2.2), P(7.6, 2.4), P(10.0, 1.8)], 0.7, CER_NOSE)
        Poly([P(8.6, 2.0), P(9.4, 2.0), P(9.0, 3.4)]).draw(draw, fill=TOOTH)
        if tongue:
            cel(draw, PP([(6.0, 2.4), (8.8, 2.2), (9.0, 2.6 + 2.6 * tongue), (7.4, 3.2 + 2.8 * tongue), (6.4, 2.8 + 1.6 * tongue)]),
                CER_TONGUE, sh=None, lw=0.5)
    # the eye: a coal under a heavy brow
    ex, ey = P(2.6, -1.4)
    _sb.glow(draw, ex, ey, 2.6 * k, CER_EYE, 0.7)
    PP([(1.0, -0.9), (2.4, -2.4), (4.6, -2.0), (4.2, -0.7)]).draw(draw, fill=CER_EYE if not far else shade(CER_EYE, 0.6))
    Ell(*P(3.0, -1.4), 0.45 * k, 0.6 * k).draw(draw, fill=(120, 30, 30))
    stroke(draw, [P(0.2, -3.0 + (0.4 if snarl or gape else 0.0)), P(4.8, -2.4 - (0.2 if snarl or gape else 0.0))], 1.0 * k, shade(col, 1.6))


def _cer_head_front(draw, x, y, k=1.0, tilt=0.0, gape=0.0, snarl=False, fire=0.0, ears=0.0, far=False, back=False, tongue=0.0):
    """One head seen head-on (or from behind), centred on (x, y), cocked `tilt` degrees: tall ears
    lit inside like a forge, a broad skull, a tan muzzle under a black nose, eyes like coals under
    brows drawn down; `gape`, `snarl`, `fire` and `tongue` as in profile."""
    s0, c0 = math.sin(math.radians(tilt)), math.cos(math.radians(tilt))

    def P(u, v):
        return (x + (u * c0 - v * s0) * k, y + (u * s0 + v * c0) * k)

    def PP(pts):
        return Poly([P(u, v) for (u, v) in pts])

    def E(u, v, rx, ry, n=22):
        return PP([(u + rx * math.cos(2 * math.pi * i / n), v + ry * math.sin(2 * math.pi * i / n)) for i in range(n)])
    col = CER if not far else CER_DK
    tan = CER_LT if not far else shade(CER_LT, 0.6)
    for s in (-1, 1):
        cel(draw, PP([(s * 1.8, -4.6), (s * (6.8 + 1.8 * ears), -11.4 + 3.0 * ears), (s * 6.4, -2.0)]), col, sh=(0.5, 0.5), lw=0.8)
        if not back:
            PP([(s * 3.0, -4.6), (s * (6.2 + 1.6 * ears), -9.8 + 2.6 * ears), (s * 5.6, -3.8)]).draw(draw, fill=shade(CER_LAVA, 1.2))
    skull = [E(0.0, 0.0, 6.4, 5.6), E(0.0, 3.2, 5.2, 3.6)]
    if back:
        blob(draw, skull, col, sh=(1.0, 0.9))
        stroke(draw, [P(0.0, -5.0), P(0.0, 5.2)], 1.1, shade(col, 1.4))
        return
    blob(draw, skull, col, sh=(1.0, 0.9), regions=_cer_coat(skull, [(E(0.0, 3.6, 3.8, 3.4), tan)] +
                                                         [(E(s * 2.8, -4.2, 1.1, 0.8), tan) for s in (-1, 1)], (1.0, 0.9)))
    if gape:
        cel(draw, E(0.0, 5.6, 2.8, 1.0 + 2.2 * gape), CER_GUM, sh=None, lw=0.6)
        if fire:
            _sb.glow(draw, *P(0.0, 5.8), 3.6 + 2.0 * fire, CER_LAVA, 0.6 + 0.4 * fire)
            E(0.0, 5.8, 1.8, 0.6 + 1.4 * gape).draw(draw, fill=mix(CER_LAVA, (255, 230, 150), 0.4))
        else:
            E(0.0, 6.4 + gape, 1.6, 0.8 + 0.6 * gape).draw(draw, fill=CER_TONGUE)
        for s in (-1, 1):
            PP([(s * 1.9 - 0.5, 4.6), (s * 1.9 + 0.5, 4.6), (s * 1.8, 6.2)]).draw(draw, fill=TOOTH)
            PP([(s * 1.6 - 0.45, 6.4 + 2.2 * gape), (s * 1.6 + 0.45, 6.4 + 2.2 * gape), (s * 1.6, 5.2 + 2.0 * gape)]).draw(draw, fill=TOOTH)
    elif snarl:
        PP([(-3.0, 4.6), (0.0, 5.4), (3.0, 4.6), (2.4, 6.2), (0.0, 6.8), (-2.4, 6.2)]).draw(draw, fill=CER_GUM)
        for s in (-1, 1):
            PP([(s * 1.8 - 0.55, 4.8), (s * 1.8 + 0.55, 4.8), (s * 1.8, 6.6)]).draw(draw, fill=TOOTH)
            stroke(draw, [P(s * 1.4, 1.6), P(s * 2.8, 2.4)], 0.55, shade(CER_LT, 1.6))
    else:
        stroke(draw, [P(-2.4, 4.8), P(0.0, 5.6), P(2.4, 4.8)], 0.7, CER_NOSE)
        for s in (-1, 1):
            PP([(s * 1.7 - 0.45, 5.0), (s * 1.7 + 0.45, 5.0), (s * 1.7, 6.3)]).draw(draw, fill=TOOTH)
        if tongue:
            cel(draw, E(0.6, 6.6 + 1.2 * tongue, 1.4, 1.0 + 1.4 * tongue), CER_TONGUE, sh=None, lw=0.5)
    cel(draw, E(0.0, 1.8, 2.2, 1.5), CER_NOSE, sh=None, line=False)
    Ell(*P(-0.8, 1.3), 0.6 * k, 0.4 * k).draw(draw, fill=(130, 120, 140))
    for s in (-1, 1):
        ex, ey = P(s * 3.0, -1.4)
        _sb.glow(draw, ex, ey, 2.4 * k, CER_EYE, 0.7)
        PP([(s * 1.2, -0.7), (s * 2.4, -2.0), (s * 4.8, -2.2), (s * 4.4, -0.6)]).draw(draw, fill=CER_EYE if not far else shade(CER_EYE, 0.6))
        Ell(*P(s * 3.0, -1.4), 0.4 * k, 0.55 * k).draw(draw, fill=(120, 30, 30))
        drop = 0.5 if (snarl or gape) else 0.0
        stroke(draw, [P(s * 0.8, -2.6 + drop), P(s * 5.2, -3.6 - drop)], 1.0 * k, shade(col, 1.6))


class _CerShade(object):
    """A region for `blob`: the shadow band of a mass where it crosses a marking (as the Wolf's coat)."""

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


def _cer_coat(shapes, marks, sh=(1.2, 1.0)):
    out = []
    for mark, col in marks:
        out += [(mark, col), (_CerShade(shapes, sh, mark), shade(col))]
    return out


def _cer_collar(draw, a, b, w, t=0.55, far=False, coal=0.0):
    """A spiked steel collar round the neck from `a` (its root) to `b` (the head), `t` of the way
    along it (mid-neck: right under the head it was a muzzle), a spike out of each side; `coal` lights
    a stone in it."""
    ln = math.hypot(b[0] - a[0], b[1] - a[1]) or 1.0
    ux, uy = (b[0] - a[0]) / ln, (b[1] - a[1]) / ln
    px, py = -uy, ux
    mx, my = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
    for sgn in (-1, 1):
        bx, by = mx + px * sgn * (w + 0.2), my + py * sgn * (w + 0.2)
        Poly([(bx - ux * 0.8, by - uy * 0.8), (bx + ux * 0.8, by + uy * 0.8), (bx + px * sgn * 1.7, by + py * sgn * 1.7)]).draw(
            draw, fill=CER_SPIKE if not far else shade(CER_SPIKE, 0.7))
    cel(draw, Poly([(mx + ux * aa + px * bb, my + uy * aa + py * bb) for (aa, bb) in
                    ((-1.1, -w - 0.3), (1.1, -w - 0.3), (1.1, w + 0.3), (-1.1, w + 0.3))]),
        CER_COLLAR if not far else shade(CER_COLLAR, 0.8), sh=None, lw=0.7)
    for sgn in (-0.5, 0.5):
        Ell(mx + px * sgn * w, my + py * sgn * w, 0.55, 0.55).draw(draw, fill=CER_SPIKE)
    if coal:
        _sb.glow(draw, mx, my, 2.6 + coal, CER_COAL, 0.6 + 0.3 * coal)
        cel(draw, Ell(mx, my, 1.2, 1.2), CER_COAL, sh=None, lw=0.5, line_color=(120, 30, 20))
        Ell(mx - 0.35, my - 0.35, 0.4, 0.4).draw(draw, fill=(255, 236, 170))


def _cer_collar_front(draw, x, y, w, coal=0.0):
    """A spiked collar seen head-on, round the neck under a head: a band of steel bowed down at the
    throat (a straight bar across was a bone held in the jaws), three spikes out of it, `coal` lighting
    a stone at its front."""
    band = bez((x - w, y - 0.8), (x, y + 2.2), (x + w, y - 0.8), 8)
    for t in (0.12, 0.5, 0.88):
        i = int(round(t * 8))
        bx, by = band[i]
        out = (t - 0.5) * 2.0
        Poly([(bx - 0.8, by + 0.2), (bx + 0.8, by + 0.2), (bx + out * 1.4, by + 2.2 - abs(out) * 0.4)]).draw(draw, fill=CER_SPIKE)
    cel(draw, Limb(band, [1.2] * len(band), cap=True, cap0=True), CER_COLLAR, sh=(0.0, 0.5), lw=0.7)
    if coal:
        mx, my = band[4]
        _sb.glow(draw, mx, my, 2.6 + coal, CER_COAL, 0.6 + 0.3 * coal)
        cel(draw, Ell(mx, my, 1.2, 1.2), CER_COAL, sh=None, lw=0.5, line_color=(120, 30, 20))
        Ell(mx - 0.35, my - 0.35, 0.4, 0.4).draw(draw, fill=(255, 236, 170))


def _cer_paw(draw, x, y, d=0, far=False):
    """A tan paw flat on the ground, its sole 1.6 under (x, y), two dark claws at its front."""
    col = CER_LT if not far else shade(CER_LT, 0.6)
    if d:
        for q in (-0.6, 0.6):
            Poly([(x + d * 2.0, y + q - 0.4), (x + d * 2.0, y + q + 0.4), (x + d * 3.6, y + q + 0.5)]).draw(draw, fill=CER_NOSE)
    cel(draw, Ell(x + d * 0.8, y, 2.6, 1.6), col, sh=(0.0, 0.6))
    if not d and not far:
        for q in (-0.9, 0.9):
            stroke(draw, [(x + q, y - 0.2), (x + q, y + 1.0)], 0.5, ink(col))


def _cer_crack(draw, pts):
    """Fire showing through the fur: wide enough to see (the hairlines were not), hot in the middle."""
    stroke(draw, pts, 1.6, CER_LAVA)
    stroke(draw, pts, 0.6, (255, 226, 130))


def _cer_tail(draw, root, bend, tip, sway=0.0, flare=1.0):
    """The tail, from the rump to a tip that burns."""
    pts = bez(root, bend, tip, 6)
    cel(draw, Limb(pts, [2.0, 1.9, 1.7, 1.5, 1.3, 1.1, 0.9]), CER, sh=(0.5, 0.5))
    flame(draw, tip[0], tip[1] + 2.0, 4.6 * flare, 7.4 * flare, CER_FIRE, sway=sway)


def _cer_mane(draw, pts, h, sway=0.0, lick=0.0):
    """The mane of fire along its back: a tongue standing at each point, every other one leaning the
    other way, each licking up and down by `lick` in its own time."""
    for i, (x, y) in enumerate(pts):
        hh = h[i] + (lick if i % 2 else -lick) * 0.8
        flame(draw, x, y, 4.2, hh, CER_FIRE, sway=sway + (0.6 if i % 2 else -0.6), flip=1.0 if i % 2 else -1.0)


def _cer_side(draw, p, cx, base, d, ph, frame):
    b = p.breath
    t = p.t if p.idle else 0
    walk = p.kind == "walk"
    sw = [0.0, 1.0, 0.0, -1.0][frame] if walk else 0.0
    crouch = 1.8 if p.ready else 0.0
    lunge = 1.6 if p.strike else (-0.8 if p.ready else 0.0)
    bx, by = cx + d * lunge, base + crouch
    lick = (0.0, 0.8, 1.6)[t] if p.idle else (sw * 0.8 if walk else 1.0)
    # each head's job: (u ahead, v up from the ground, size, tilt, gape, snarl, fire, ears, tongue)
    if p.ready:
        heads = dict(far=(0.0, -33.8, 0.86, -6.0, 0.4, False, 1.0, 0.0, 0.0),
                     mid=(9.4, -25.6, 0.92, -8.0, 0.0, True, 0.0, 1.0, 0.0),
                     near=(10.6, -13.2, 0.9, -4.0, 0.0, True, 0.0, 1.0, 0.0))
    elif p.strike:
        heads = dict(far=(3.0, -35.6, 0.86, 6.0, 1.0, False, 1.0, 0.4, 0.0),
                     mid=(11.6, -26.4, 0.92, 18.0, 0.8, False, 0.0, 0.3, 0.0),
                     near=(12.2, -14.6, 0.9, -6.0, 1.0, False, 0.0, 0.5, 0.0))
    else:
        heads = dict(far=(1.6 + 0.4 * t, -35.0 - 0.6 * b + sw * 0.4, 0.86, (0.0, 5.0, 10.0)[t], 0.0, False, 0.0, 0.0, 0.0),
                     mid=(11.2, -26.4 - 0.6 * b - sw * 0.5, 0.92, 0.0, 0.0, False, 0.0, 0.0, (0.5, 0.8, 1.0)[t]),
                     near=(12.0, -14.8 + sw * 0.5, 0.9, (0.0, -4.0, -8.0)[t], 0.0, False, 0.0, (0.0, 0.4, 0.0)[t], 0.0))

    def G(u, v):
        return (bx + d * u, by + v)

    # the tail and its fire, and the mane of fire along its back, behind the body
    tw = (0.0, 0.7, 1.4)[t]
    if p.strike:
        _cer_tail(draw, G(-9.4, -16.2), G(-15.2, -18.6), G(-18.6, -17.8), sway=-d * 2.0, flare=1.1)
    elif p.ready:
        _cer_tail(draw, G(-9.4, -16.2), G(-14.6, -18.8), G(-16.4, -22.6), sway=-d * 0.6)
    else:
        _cer_tail(draw, G(-9.4, -16.2), G(-15.0, -18.4 + sw * 0.6), G(-15.4 - sw * 0.6 - tw * 0.4, -24.2 - tw * 0.3), sway=sw - d * tw * 0.4)
    _cer_mane(draw, [G(-7.4, -19.6), G(-3.8, -21.2), G(-0.2, -21.6)], (6.0, 7.6, 6.6), sway=-d * (1.6 if p.strike else 0.6), lick=lick)
    # legs: the far pair a little ahead and up the screen, darker
    legs = []
    for near in (False, True):
        off, up = (0.0, 0.0) if near else (1.6, 0.8)
        for (lx, phase, hind) in ((5.2, 1.0, False), (-6.8, -1.0, True)):
            s_ = ph * phase * (1.0 if near else -1.0) * 2.8 if walk else 0.0
            if p.strike:
                s_ = (1.4 if not hind else -1.2) * (1.0 if near else 0.6)
            elif p.ready:
                s_ = (0.6 if not hind else -0.4)
            lift = 1.2 if s_ < 0 and walk else 0.0
            x0 = lx + off
            top = G(x0, -10.6 if not hind else -10.0)
            foot = (cx + d * (x0 + s_ + lunge * (0.4 if not hind else 0.0)), base - 1.6 - up - lift)
            knee = ((top[0] + foot[0]) / 2.0 + d * (-1.8 if hind else 0.4), (top[1] + foot[1]) / 2.0 + (0.6 if hind else -0.2))
            legs.append((near, hind, [top, knee, foot]))
    for near, hind, j in legs:
        if not near:
            cel(draw, Limb(j, [2.4, 1.9, 1.7]), CER_DK, sh=None)
            _cer_paw(draw, j[-1][0], j[-1][1], d, far=True)
    root = G(4.6, -18.4)
    fh = heads["far"]
    far_at = (cx + d * fh[0], base + fh[1])
    fneck = [root, ((root[0] + far_at[0]) / 2.0 - d * 1.0, (root[1] + far_at[1]) / 2.0), (far_at[0] - d * 2.0, far_at[1] + 3.2)]
    cel(draw, Limb(fneck, [3.2, 3.0, 2.8]), CER_DK, sh=(0.6, 0.5))
    _cer_collar(draw, fneck[0], fneck[-1], 2.5, far=True)
    _cer_head_side(draw, far_at[0], far_at[1], d, fh[2], fh[3], fh[4], fh[5], fh[6], fh[7], far=True, tongue=fh[8])
    # barrel, chest, haunch, the near legs and the two nearer necks, as one mass
    necks = []
    for key in ("mid", "near"):
        hh = heads[key]
        at = (cx + d * hh[0], base + hh[1])
        necks.append([root, ((root[0] + at[0]) / 2.0 + d * 0.6, (root[1] + at[1]) / 2.0 + (1.0 if key == "mid" else -0.6)),
                      (at[0] - d * 2.2, at[1] + 2.6)])
    mass = [Poly(rot_pts(arc_pts(bx - d * 1.2, by - 14.0, 10.6, 6.4, 0, 360)[:-1], bx - d * 1.2, by - 14.0, -d * 6)),
            Ell(bx + d * 5.2, by - 14.8, 5.6, 6.8 + 0.4 * b), Ell(bx - d * 7.4, by - 13.4, 5.2, 6.4)] + \
        [Limb(j, [2.8, 2.3, 2.0]) for near, hind, j in legs if near] + [Limb(q, [3.6, 3.2, 3.0]) for q in necks]
    chest = Poly([G(11.0, -24.0), G(11.0, -6.0), G(4.4, -6.0), G(5.4, -12.0), G(8.0, -18.0)])
    blob(draw, mass, CER, sh=(1.2, 1.2), regions=_cer_coat(mass, [(chest, CER_LT)], (1.2, 1.2)))
    for near, hind, j in legs:
        if near:
            _cer_paw(draw, j[-1][0], j[-1][1], d)
    _cer_crack(draw, [G(-7.2, -17.0), G(-5.0, -14.4), G(-6.0, -12.2), G(-3.8, -10.2)])
    _cer_crack(draw, [G(-0.4, -17.6), G(1.4, -15.0), G(0.2, -12.8)])
    for i, q in enumerate(necks):
        _cer_collar(draw, q[0], q[-1], 2.8, t=0.6, coal=(1.0 if p.acting else (0.3, 0.6, 1.0)[t]) if i == 0 else 0.0)
    for key in ("mid", "near"):
        hh = heads[key]
        _cer_head_side(draw, cx + d * hh[0], base + hh[1], d, hh[2], hh[3], hh[4], hh[5], hh[6], hh[7], tongue=hh[8])
    if p.strike:
        # the top head's spit: the magma ball flying on, its fire streaming back, a gap from the jaws
        mx, my = cx + d * (fh[0] + 9.2 * fh[2]), base + fh[1] + 1.4
        _sb.burst(draw, mx, my, 3.0, CER_LAVA, points=5, rot=0.0, strength=0.8)
        _sb.comet(draw, mx + d * 7.0, my - 0.6, 0.0 if d > 0 else 180.0, 5.0, 2.8, CER_BALL)


def _cer_front(draw, p, cx, base, ph, frame):
    b = p.breath
    t = p.t if p.idle else 0
    walk = p.kind == "walk"
    sw = [0.0, 1.0, 0.0, -1.0][frame] if walk else 0.0
    crouch = 1.8 if p.ready else 0.0
    by = base + crouch
    lick = (0.0, 0.8, 1.6)[t] if p.idle else (sw * 0.8 if walk else 1.0)
    # (x, y, size, tilt, gape, snarl, fire, ears, tongue): the camera's left looks about, the middle
    # pants, the right keeps its nose down; then the left snarls, the middle gathers fire, the right
    # lays its ears back; then the middle spits, the left snaps at the camera, the right bays
    if p.ready:
        heads = [(-12.2, -21.4, 0.86, -8.0, 0.0, True, 0.0, 1.0, 0.0), (12.2, -21.4, 0.86, 8.0, 0.0, True, 0.0, 1.0, 0.0),
                 (0.0, -29.4, 1.0, 0.0, 0.45, False, 1.0, 0.6, 0.0)]
    elif p.strike:
        heads = [(12.4, -26.4, 0.86, 16.0, 0.9, False, 0.0, 0.3, 0.0), (0.0, -32.8, 1.0, 0.0, 1.0, False, 1.0, 0.2, 0.0),
                 (-11.4, -20.6, 1.02, -6.0, 1.0, False, 0.0, 0.6, 0.0)]
    else:
        heads = [(-12.4 + 0.4 * t, -23.4 + sw * 0.6, 0.86, (0.0, -6.0, -12.0)[t], 0.0, False, 0.0, 0.0, 0.0),
                 (12.4, -22.6 - sw * 0.6 + 0.4 * t, 0.86, (0.0, 3.0, 6.0)[t], 0.0, False, 0.0, (0.0, 0.5, 0.0)[t], 0.0),
                 (0.0, -32.0 - 0.6 * b, 1.0, 0.0, 0.0, False, 0.0, 0.0, (0.5, 0.8, 1.0)[t])]
    # the tail out to one side, its tip burning; the hind legs and the barrel beyond, higher and darker
    tw = (0.0, 0.7, 1.4)[t]
    _cer_tail(draw, (cx + 6.0, by - 12.0), (cx + 15.0, by - 13.0 + sw * 0.6), (cx + 17.6 + sw * 0.6 + tw * 0.3, by - 19.4 - tw * 0.4),
              sway=sw + tw * 0.4)
    for s in (-1, 1):
        lift = 1.0 if ph * s < 0 and walk else 0.0
        cel(draw, Limb([(cx + s * 6.4, by - 9.0), (cx + s * 7.6, base - 5.0 - lift)], [2.2, 1.8]), CER_DK, sh=None)
        _cer_paw(draw, cx + s * 7.8, base - 4.4 - lift, far=True)
    cel(draw, Ell(cx, by - 14.6, 9.4, 6.4), CER_DK, sh=(1.0, 1.0))
    # the mane of fire standing up between the heads
    _cer_mane(draw, [(cx - 6.2, by - 20.6), (cx + 6.2, by - 20.6), (cx - 2.8, by - 23.6), (cx + 2.8, by - 23.6)], (7.0, 7.0, 6.0, 6.0),
              sway=0.0, lick=lick)
    # the chest, the forelegs and the three necks, one mass
    roots = {-1: (cx - 3.8, by - 15.6), 1: (cx + 3.8, by - 15.6), 0: (cx, by - 17.0)}
    necks = []
    for (hx_, hy_, k, *_rest) in heads:
        s = 0 if hx_ == 0.0 else (1 if hx_ > 0 else -1)
        r0 = roots[s]
        at = (cx + hx_, base + hy_ + 3.6 * k)
        necks.append([r0, ((r0[0] + at[0]) / 2.0 + s * 1.2, (r0[1] + at[1]) / 2.0), at])
    shapes = [Ell(cx, by - 12.4, 8.0, 6.2 + 0.3 * b)]
    feet = []
    for s in (-1, 1):
        fwd = ph * s if walk else 0.0
        fy = base - 1.6 - (1.2 if fwd < 0 else 0.0)
        fx = cx + s * (4.6 if not p.ready else 5.8)
        feet.append((fx, fy))
        shapes.append(Limb([(cx + s * 4.2, by - 11.0), (fx, fy - 0.4)], [2.8, 2.3]))
    shapes += [Limb(q, [3.4, 3.1, 2.9]) for q in necks]
    bib = Poly([(cx - 3.0, by - 16.0), (cx + 3.0, by - 16.0), (cx + 2.0, by - 11.6), (cx, by - 9.6), (cx - 2.0, by - 11.6)])
    blob(draw, shapes, CER, sh=(1.2, 1.0), regions=_cer_coat(shapes, [(bib, CER_LT)], (1.2, 1.0)))
    for (fx, fy) in feet:
        _cer_paw(draw, fx, fy)
    _cer_crack(draw, [(cx - 6.4, by - 13.0), (cx - 5.0, by - 10.8), (cx - 6.0, by - 9.0)])
    _cer_crack(draw, [(cx + 6.2, by - 13.6), (cx + 5.0, by - 11.4), (cx + 5.8, by - 9.6)])
    for i, q in enumerate(necks):
        # a band across the neck where it leaves the head, a gap of fur under the jaw (right under it, a muzzle)
        hx_, hy_, k = heads[i][0], heads[i][1], heads[i][2]
        coal = (1.0 if p.acting else (0.3, 0.6, 1.0)[t]) if hx_ == 0.0 else 0.0
        _cer_collar_front(draw, cx + hx_ * 0.95, base + hy_ + 7.6 * k, 3.6 * k, coal=coal)
    order = sorted(range(3), key=lambda i: (heads[i][2], heads[i][1]))
    for i in order:
        hx_, hy_, k, tl, g, sn, fi, ea, tg = heads[i]
        _cer_head_front(draw, cx + hx_, base + hy_, k, tl, g, sn, fi, ea, tongue=tg)
    if p.strike:
        # spat at the camera: the magma ball seen end on, low in front of it and off to the side
        _sb.flare(draw, cx - 3.0, base - 7.2, 4.2, CER_BALL)


def _cer_back(draw, p, cx, base, ph, frame):
    b = p.breath
    t = p.t if p.idle else 0
    walk = p.kind == "walk"
    sw = [0.0, 1.0, 0.0, -1.0][frame] if walk else 0.0
    crouch = 1.8 if p.ready else 0.0
    by = base + crouch
    lick = (0.0, 0.8, 1.6)[t] if p.idle else (sw * 0.8 if walk else 1.0)
    if p.ready:
        heads = [(-1, -11.0, -24.4, 0.84, -6.0, 0.0, True, 1.0), (1, 11.0, -24.4, 0.84, -6.0, 0.0, True, 1.0), (0, 0.0, -30.6, 1.0, 0.0, 0.0, False, 1.0)]
    elif p.strike:
        heads = [(-1, -12.0, -28.0, 0.84, 18.0, 0.9, False, 0.3), (1, 11.6, -24.6, 0.84, -4.0, 1.0, False, 0.5), (0, 0.0, -32.6, 1.0, 0.0, 0.0, False, 0.2)]
    else:
        heads = [(-1, -11.4, -25.4 + sw * 0.5, 0.84, (0.0, 4.0, 8.0)[t], 0.0, False, 0.0),
                 (1, 11.4, -24.4 - sw * 0.5, 0.84, (0.0, -3.0, -6.0)[t], 0.0, False, 0.0),
                 (0, 0.0, -31.4 - 0.6 * b, 1.0, 0.0, 0.0, False, (0.0, 0.4, 0.0)[t])]
    if p.strike:
        # the middle head's spit is beyond it: up past its ears, where it shows, a gap from them
        _sb.comet(draw, cx + 3.4, base - 51.6, -84.0, 8.0, 2.6, CER_BALL)
    # the heads beyond the rump: the sides turned out, in profile; the middle one's back
    for (s, hx_, hy_, k, tl, g, sn, ea) in heads:
        at = (cx + hx_, base + hy_)
        r0 = (cx + s * 3.6, by - 16.0)
        q = [r0, ((r0[0] + at[0]) / 2.0, (r0[1] + at[1]) / 2.0 + 1.0), (at[0] - s * 1.6, at[1] + 3.4 * k)]
        cel(draw, Limb(q, [3.4, 3.1, 2.9]), CER, sh=(0.6, 0.5))
        _cer_collar(draw, q[0], q[-1], 2.6, t=0.55)
        if s:
            _cer_head_side(draw, at[0], at[1], s, k, tl, g, sn, 0.0, ea)
        else:
            _cer_head_front(draw, at[0], at[1], k, 0.0, ears=ea, back=True)
    # the mane of fire down the back, then the rump, the hind legs and the tail nearest
    _cer_mane(draw, [(cx - 3.0, by - 19.4), (cx + 3.0, by - 19.4), (cx, by - 22.0)], (6.4, 6.4, 7.2), lick=lick)
    shapes = [Ell(cx, by - 13.6, 9.6, 7.2 + 0.3 * b)]
    feet = []
    for s in (-1, 1):
        lift = 1.0 if ph * s < 0 and walk else 0.0
        fx = cx + s * (6.0 if not p.ready else 7.0)
        feet.append((fx, base - 1.6 - lift))
        shapes.append(Limb([(cx + s * 5.6, by - 10.0), (fx, base - 2.0 - lift)], [2.8, 2.3]))
    blob(draw, shapes, CER, sh=(1.2, 1.2))
    for (fx, fy) in feet:
        _cer_paw(draw, fx, fy)
    _cer_crack(draw, [(cx - 5.4, by - 17.4), (cx - 3.6, by - 15.0), (cx - 4.8, by - 12.6)])
    _cer_crack(draw, [(cx + 5.6, by - 13.4), (cx + 4.0, by - 11.2), (cx + 5.0, by - 9.4)])
    tw = (0.0, 0.7, 1.4)[t]
    if p.strike:
        _cer_tail(draw, (cx, by - 14.0), (cx + 3.0, by - 18.6), (cx + 1.2, by - 24.6), sway=0.6)
    else:
        _cer_tail(draw, (cx, by - 13.0), (cx + 3.6 + sw, by - 18.4), (cx + 5.2 + sw * 1.6 + tw * 0.5, by - 23.4 - tw * 0.3), sway=sw + tw * 0.4)


def draw_cerberus(draw, ox, oy, direction, frame):
    p = _sb.pose()                                  # it lays itself out: every column is its own to draw
    d, back, base, cx, ph = creature_setup(ox, oy, direction, frame)
    if d:
        _cer_side(draw, p, cx, base, d, ph, frame)
    elif back:
        _cer_back(draw, p, cx, base, ph, frame)
    else:
        _cer_front(draw, p, cx, base, ph, frame)


# ===================================================================
# CENTAUR (90) -- a chestnut horse body, a ranger's torso, a bow
#
# The archer of the steppe as a fantasy MMO's hunter: a liver chestnut horse with white socks,
# a war harness on it (a caparison of blue edged in gold over its back, a breast-collar across its
# chest with a gold medallion), and on it a huntress with raven hair tied back under a laurel of
# gold, a green tunic under a leather pauldron and a strap, a quiver on her back, and a bow of pale
# yew with a star set in its grip that burns (Sagittarius'). Her hair, the horse and the bow are
# three hues: three browns were one shape. Head-on the horse's chest and forelegs are in front and
# its haunches behind, higher, narrower and a tone darker (it was a girl sitting in a box).
# Standing, she breathes, the tails of horse and hair swing and the star in her bow twinkles. To
# attack she draws (the bow canted across her up and down the screen: upright it stands on her face)
# ("ready"), and looses, her string hand flung back and the arrow flying as the game draws it, hawk
# fletched with a bronze head ("strike").
# ===================================================================

from sprite_base import torso_shape as _cen_torso  # noqa: E402  (the strap is clipped to it)

HORSE = (160, 92, 56)           # a liver chestnut: darker and redder than the boardwalk she stands on
HORSE_DK = (98, 58, 42)         # the horse's tail
HORSE_SOCK = (246, 240, 228)
HORSE_HOOF = (70, 54, 56)
CEN_HAIR_C = (56, 50, 84)       # her own hair: raven, blue-black, so hair, horse and bow are three hues
CEN_TUNIC = (88, 150, 94)
CEN_BOW = (240, 208, 132)       # pale yew: a brown bow was lost against a brown horse
CEN_LAUREL = (250, 206, 92)     # a laurel of gold: her trim
CEN_FLETCH = (236, 84, 72)
CEN_CLOTH = (58, 88, 170)       # the caparison over the horse's back
CEN_STRAP = (92, 58, 50)
CEN_STAR = (170, 220, 255)      # the star in her bow's grip
CEN_SHAFT = (92, 64, 41)        # the arrow as the game flies it: a dark shaft, hawk feathers barred brown and cream, a bronze head
CEN_HAWK = (158, 107, 51)
CEN_HAWK_LT = (237, 219, 173)
CEN_HEAD = (230, 168, 76)
CEN_WAKE = (255, 250, 226)
CEN_WAKE_RIM = (160, 120, 70)
CEN_HAIR = dict(vol=1.9, fringe=((-0.72, 4.0), (-0.28, 5.2), (0.18, 5.0), (0.62, 4.2)), sweep=0.7, side=8.0, back=8.6, lock=3.4)


def _cen_leg(x0, y0, base, d, swing, hind=False):
    """Joints of one leg in profile, from its top at (x0, y0) to the fetlock: the hoof swung
    `swing` (-1 back .. +1 forward) and lifted as it comes forward, over a knee that folds
    forward or a hock that sits back."""
    lift = 2.2 * max(0.0, swing)
    fx = x0 + d * (swing * 3.6 + (-0.4 if hind else 0.3))
    fy = base - lift - 1.8
    if hind:
        kx, ky = x0 + d * (swing * 1.2 - 1.9), (y0 + fy) / 2.0 + 0.6
    else:
        kx, ky = x0 + d * (swing * 2.6 + 0.4 + 0.9 * max(0.0, swing)), (y0 + fy) / 2.0 - 0.6
    return [(x0, y0), (kx, ky), (fx, fy)]


def _cen_foot(draw, joints, d=0, far=False, sock=True):
    """A white sock and a dark hoof on the end of a leg, the sole 2 units under its last joint."""
    (kx, ky), (fx, fy) = joints[-2], joints[-1]
    t = min(1.0, 3.4 / (math.hypot(fx - kx, fy - ky) or 1.0))
    top = (fx + (kx - fx) * t, fy + (ky - fy) * t)
    if sock:
        cel(draw, Limb([top, (fx, fy)], [1.9, 1.8], cap=False), HORSE_SOCK if not far else shade(HORSE_SOCK, 1.2), sh=(0.6, 0.0), lw=0.7)
    cel(draw, Poly([(fx - 1.8 - d * 0.1, fy - 1.1), (fx + 1.8 + d * 0.2, fy - 1.1), (fx + 2.3 + d * 0.8, fy + 2.0), (fx - 2.3 + d * 0.2, fy + 2.0)]),
        HORSE_HOOF if not far else shade(HORSE_HOOF, 0.6), sh=None, lw=0.7)


def _cen_bow(draw, x, y, aim, pull=0.0, h=12.0, belly=3.8, twinkle=0.0):
    """Her bow gripped at (x, y) and aimed along `aim` (as the Ranger's: its back to the target, its
    tips swept back toward her and flicked forward), pale yew with a leather grip and a star set in it
    that burns (`twinkle`, 0 to 1). Says where the string is drawn to."""
    def at(pts):
        return xform(pts, x, y, aim)

    b, hh = belly, h
    nock = (-b - pull, 0.0)
    line = at([(-b + 0.2, -hh), nock, (-b + 0.2, hh)])
    stroke(draw, line, 1.0, (88, 72, 62))
    stroke(draw, line, 0.45, (242, 242, 234))
    stave = [(-b + 1.7, -hh - 1.3), (-b, -hh), (-b * 0.42, -hh * 0.56), (0.0, 0.0), (-b * 0.42, hh * 0.56), (-b, hh), (-b + 1.7, hh + 1.3)]
    cel(draw, Limb(at(stave), [0.6, 1.0, 1.4, 1.7, 1.4, 1.0, 0.6], cap0=True), CEN_BOW, sh=None, lw=0.8)
    cel(draw, Limb(at([(-0.5, -2.4), (0.0, 0.0), (-0.5, 2.4)]), [1.75, 1.95, 1.75], cap0=True), LEATHER, sh=None, lw=0.7)
    sx, sy = at([(0.6, 0.0)])[0]
    _sb.glow(draw, sx, sy, 2.6 + 1.4 * twinkle, CEN_STAR, 0.55 + 0.45 * twinkle)
    star(draw, sx, sy, 1.3 + 0.5 * twinkle, (236, 248, 255), points=4, inner=0.4, rot=-90.0 + 20.0 * twinkle)
    return at([nock])[0]


def _cen_arrow(draw, x, y, ang, length=14.0):
    """An arrow as the game flies hers, its nock at (x, y) and its head along `ang`: a dark shaft,
    hawk feathers barred brown and cream, a bronze broadhead."""
    def at(pts):
        return xform(pts, x, y, ang)

    L = length
    stroke(draw, at([(0.0, 0.0), (L - 2.6, 0.0)]), 1.5, shade(CEN_SHAFT, 1.2))
    stroke(draw, at([(0.2, 0.0), (L - 2.8, 0.0)]), 0.7, (176, 132, 92))
    for j in (-1, 1):
        cel(draw, Poly(at([(0.3, j * 0.3), (0.9, j * 2.0), (4.2, j * 2.0), (5.2, j * 0.3)])), CEN_HAWK_LT, sh=None, lw=0.5)
        stroke(draw, at([(2.0, j * 0.6), (2.4, j * 1.9)]), 0.6, CEN_HAWK)
    cel(draw, Poly(at([(L - 3.8, -1.9), (L, 0.0), (L - 3.8, 1.9), (L - 2.8, 0.0)])), CEN_HEAD, sh=None, lw=0.6)


def _cen_wake(draw, x, y, ang, length=6.0):
    """The air parted behind an arrow whose nock is at (x, y): a line off its tail, a thinner one off
    each side, as the game draws it."""
    for (v, a0, a1, w) in ((0.0, -length, -0.8, 1.0), (-2.1, -length * 0.62, 1.2, 0.6), (2.1, -length * 0.62, 1.2, 0.6)):
        line = xform([(a0, v), (a1, v)], x, y, ang)
        stroke(draw, line, w + 0.9, CEN_WAKE_RIM)
        stroke(draw, line, w, CEN_WAKE)


def _cen_leaf(x, y, ang, length=5.6, width=3.4):
    w = width * 0.5
    local = bez((0.0, 0.0), (length * 0.3, -w * 1.7), (length, 0.0), 5) + bez((length, 0.0), (length * 0.3, w * 1.7), (0.0, 0.0), 5)[1:-1]
    return Poly(xform(local, x, y, ang))


def _cen_wreath(r, draw):
    """The laurel, in gold: two sprays of leaves round the head, their tips toward the brow (from
    behind, toward where it is tied), drawn as one mass so it is a band and not five specks."""
    hx, hy, ry, d = r.hx, r.head_cy, r.head_ry, r.d
    leaves = []
    if d:
        for i, u in enumerate((-8.8, -5.0, -1.2, 2.6)):
            leaves.append(_cen_leaf(hx + d * u, hy - ry + 4.6 - i * 0.5, -12.0 if d > 0 else 192.0))
    else:
        y0 = hy - ry + (3.0 if not r.back else 5.0)
        for s in (-1, 1):
            for u in (10.6, 6.8, 3.0):
                leaves.append(_cen_leaf(hx + s * u, y0 + (1.0 - (u / 10.6) ** 2) * 1.2, 200.0 if s > 0 else -20.0))
    blob(draw, leaves, CEN_LAUREL, sh=(0.5, 0.7), lw=0.6, line_color=(150, 104, 30))


def _cen_quiver(draw, x, y, ang, k=1.0):
    """A leather quiver, its mouth at (x, y) and its foot along `ang`, banded in gold, three hawk
    fletched arrows in it."""
    for off, ln in ((-1.3, 4.2), (0.0, 5.4), (1.3, 3.8)):
        stroke(draw, xform([(0.5, off * 0.8), (-ln, off)], x, y, ang, k), 0.6, CEN_SHAFT)
        cel(draw, Poly(xform([(-ln - 0.8, off - 1.0), (-ln + 1.8, off - 1.0), (-ln + 2.6, off), (-ln + 1.8, off + 1.0), (-ln - 0.8, off + 1.0)],
                             x, y, ang, k)), CEN_HAWK_LT, sh=None, lw=0.5)
    cel(draw, Poly(xform([(0.0, -2.4), (9.0, -1.8), (10.0, 0.0), (9.0, 1.8), (0.0, 2.4)], x, y, ang, k)), LEATHER, sh=(0.6, 0.6))
    for u in (0.0, 6.6):
        cel(draw, Poly(xform([(u - 0.5, -2.6), (u + 1.1, -2.5), (u + 1.1, 2.5), (u - 0.5, 2.6)], x, y, ang, k)), GOLD, sh=None, lw=0.6)


def _cen_sleeve(r, draw, side, pts):
    """An arm: bare to the elbow, a leather bracer on the forearm."""
    s0, e, w = pts[0], pts[1], pts[2]
    near = r.near(side)
    cel(draw, Limb([s0, e, w], [2.0, 1.8, 1.6]), SKIN_TAN if near else shade(SKIN_TAN, 0.6), sh=(0.8, 0.4))
    cel(draw, Limb([((e[0] + w[0]) / 2.0, (e[1] + w[1]) / 2.0), w], [1.9, 1.75]), LEATHER if near else shade(LEATHER, 0.6), sh=(0.5, 0.3), lw=0.8)


def draw_centaur(draw, ox, oy, direction, frame):
    d, back, base, cx, ph = creature_setup(ox, oy, direction, frame)
    # the rider's torso rises from the horse's withers: a rig raised to meet it
    r = rig(ox + (d * 7.0 if d else 0.0), oy - 7.0, direction, frame, build=0.96, head=0.92, step=0, main=0)
    p = r.pose
    t = p.t if p.idle else 0
    walk = p.kind == "walk"
    b, sy = r.breath, r.sh_y
    sway = [0.0, 1.0, 0.0, -1.0][frame] if walk else 0.0
    swish = (0.0, 0.8, 1.5)[t] if p.idle else (-0.6 if p.ready else (1.4 if p.strike else 0.0))
    twinkle = (0.2, 0.6, 1.0)[t] if p.idle else (1.0 if p.acting else 0.3)
    hx, hy, rx, ry = r.hx, r.head_cy, r.head_rx, r.head_ry
    rc = r.cx                                       # the rider's middle
    bs = d if d else _hold_side(r)                  # the bow hand: the near one in profile
    ss = -bs
    far_coat = shade(HORSE, 1.1)
    t_bot = r.waist_y + 2.8                         # the tunic ends in the belt, where woman turns to horse

    # --- the bow: where it is gripped and aimed, how far drawn, what is on it or has left it ---
    pull, h, belly, nocked, loosed, free, beyond = 0.0, 11.4, 3.8, None, None, None, False
    if d:
        def fwd(a):
            return a if d > 0 else 180.0 - a
        if p.ready:
            grip, aim, pull, h, belly, nocked = (rc + d * 10.8, sy + 4.6), fwd(0.0), 7.6, 8.4, 6.2, 15.6
        elif p.strike:
            grip, aim, h, belly, free = (rc + d * 10.0, sy + 5.0), fwd(3.0), 10.0, 3.2, (rc - d * 6.0, sy + 1.6)
            loosed = ((rc + d * 11.2, sy + 4.0), fwd(0.0), 7.0)
        else:
            grip = (rc + d * 7.4, r.hip_y - 1.6 - b * 0.5 - abs(sway) * 0.3)
            aim = fwd(22.0 - b * 3.0 + sway * 2.0)
    elif p.acting:
        beyond = back
        aim = (-90.0 + bs * 28.0) if back else (90.0 - bs * 28.0)
        a = math.radians(aim)
        if p.ready:
            grip = (rc + bs * 9.0, sy - 3.0) if back else (rc + bs * 5.0, r.waist_y + 2.4)
            pull, h, belly, nocked = 5.6, 9.6, 5.6, (15.0 if back else 13.4)
        else:
            grip = (rc + bs * 8.6, sy - 2.6) if back else (rc + bs * 5.0, r.waist_y + 2.0)
            h, belly = 11.0, 3.4
            free = (rc + ss * (r.sh_w + 5.0), sy + 0.8) if back else (rc + ss * (r.sh_w + 4.6), sy - 0.4)
            off = (4.0, bs * 3.2) if back else (2.6, 0.0)
            loosed = ((grip[0] + math.cos(a) * off[0] + off[1], grip[1] + math.sin(a) * off[0]), aim, 10.0)
    else:
        a = 8.0 + b * 2.0 + sway * bs * 1.5
        grip, aim = (rc + bs * (r.sh_w + 6.0), r.hip_y - 3.0 - b * 0.6), (a if bs > 0 else 180.0 - a)
    a = math.radians(aim)
    nock = (grip[0] - math.cos(a) * (belly + pull), grip[1] - math.sin(a) * (belly + pull))
    state = {}

    def bow():
        if loosed:
            _cen_wake(draw, loosed[0][0], loosed[0][1], loosed[1])
        _cen_bow(draw, grip[0], grip[1], aim, pull, h, belly, twinkle)

    def bow_arm():
        pts = _sb.arm_to(r, bs, grip[0], grip[1], stretch=1.6)
        _cen_sleeve(r, draw, bs, pts)

    def string_arm():
        s0 = r.shoulder(ss)
        if free is not None:
            pts = _sb.arm_to(r, ss, free[0], free[1])
            state["hand"] = pts[3]
        elif p.ready:
            n = nock
            if d:
                pts = _sb.arm_to(r, ss, n[0], n[1])
            elif back:
                n = (rc + ss * 2.4, sy - 1.6)
                e = (rc + ss * (r.sh_w + 4.8), sy + 1.6)
                pts = (s0, e, (n[0] + ss * 1.0, n[1] + 0.3), n)
            else:
                e = (rc + ss * (r.sh_w + 3.8), sy + 3.0)
                pts = (s0, e, (n[0] + ss * 1.0, n[1] + 0.2), n)
            state["hand"] = n
        else:
            pts = arm_pts(r, ss)
            state["hand"] = pts[3]
        _cen_sleeve(r, draw, ss, pts)

    def hands():
        if not beyond:
            _sb.rig_hand_at(r, draw, bs, grip, SKIN_TAN)
        if (beyond and p.ready) or (d and not p.acting):
            return
        _sb.rig_hand_at(r, draw, ss, state["hand"], LEATHER)

    def arrows():
        if nocked:
            _cen_arrow(draw, nock[0], nock[1], aim, nocked)
        if loosed:
            _cen_arrow(draw, loosed[0][0], loosed[0][1], loosed[1], loosed[2])

    def tunic():
        rig_torso(r, draw, CEN_TUNIC, bottom=t_bot)
        if d:
            strap = [(rc - d * 4.6, sy - 1.6), (rc + d * 5.0, r.waist_y + 0.4)]
        else:
            k = -1 if not back else 1               # over her right shoulder, whichever way she faces
            strap = [(rc + k * (r.sh_w - 1.4), sy - 2.2), (rc - k * (r.hip_w - 0.4), r.waist_y + 0.8)]
        clipped(draw, _cen_torso(r, bottom=t_bot), lambda l: stroke(l, strap, 1.6, LEATHER))
        rig_belt(r, draw, LEATHER, buckle=GOLD)

    def pauldron():
        # a hunter's leather pauldron rimmed in gold on her right (the string arm's) shoulder
        side = ss if not d else d
        _sb.pauldron(r, draw, side, (150, 96, 60), trim=GOLD, size=0.82, tiers=2)

    def head():
        rig_head(r, draw, SKIN_TAN, hair=CEN_HAIR_C, style=CEN_HAIR, eye_color=(76, 140, 70), mood="sharp",
                 expression="open" if p.strike else ("set" if p.ready else "smirk"))
        if back:
            # her tail of hair down her back, over the quiver's strap
            cel(draw, Limb(bez((hx, hy - ry * 0.3), (hx + sway * 1.0 + swish * 0.5, hy + 6.0), (hx + sway * 2.2 + swish, hy + 15.0), 5),
                           [2.4, 3.0, 3.2, 2.8, 1.8, 0.6]), CEN_HAIR_C, sh=(0.7, 0.7))
        _cen_wreath(r, draw)

    # --- the horse ---
    if d:
        tail = Limb(bez((cx - d * 12.6, base - 19.4), (cx - d * (21.0 - swish * 0.6), base - 21.0 + sway), (cx - d * (17.6 + sway * 0.8 + swish * 0.8), base - 5.6 - swish * 0.6), 7),
                    [1.6, 2.2, 2.8, 3.2, 3.2, 2.6, 1.8, 0.6])
        cel(draw, tail, HORSE_DK, sh=(0.6, 0.6))
        # a trot: the diagonal pairs swing together
        far_f = _cen_leg(cx + d * 3.6, base - 12.0, base, d, -ph)
        far_h = _cen_leg(cx - d * 5.4, base - 12.6, base, d, ph, hind=True)
        for j in (far_h, far_f):
            cel(draw, Limb(j, [2.4, 1.9, 1.6]), far_coat, sh=None)
            _cen_foot(draw, j, d, far=True)
        # her ponytail, raven, out behind her head
        cel(draw, Limb(bez((hx - d * (rx - 1.0), hy - ry * 0.3), (hx - d * (rx + 8.5), hy - 2.0 + sway * 0.6 + r.wind * 0.5),
                           (hx - d * (rx + 5.0 + r.wind * 0.6), hy + 11.0 - sway), 6), [2.2, 2.8, 3.2, 3.2, 2.6, 1.8, 0.6]), CEN_HAIR_C, sh=(0.6, 0.6))
        # chest, barrel, rump and the near legs: one mass
        near_f = _cen_leg(cx + d * 7.2, base - 12.6, base, d, ph)
        near_h = _cen_leg(cx - d * 9.4, base - 13.0, base, d, -ph, hind=True)
        blob(draw, [Ell(cx - d * 1.5, base - 15.2, 10.2, 6.0), Ell(cx + d * 6.6, base - 16.4, 5.0, 6.8), Ell(cx - d * 8.6, base - 16.2, 5.4, 6.4),
                    Limb(near_f, [2.7, 2.0, 1.7]), Limb(near_h, [3.1, 2.2, 1.7])], HORSE, sh=(1.2, 1.2))
        for j in (near_h, near_f):
            _cen_foot(draw, j, d)
        # the caparison over its back, behind her, edged in gold and scalloped at its hem
        top = [(cx - d * 12.8, base - 19.6), (cx - d * 8.0, base - 21.8), (cx - d * 2.0, base - 21.6), (cx + d * 2.4, base - 20.8)]
        hem = [(cx + d * 2.0, base - 13.2), (cx - d * 1.6, base - 12.2), (cx - d * 4.8, base - 13.0), (cx - d * 8.2, base - 12.2),
               (cx - d * 11.6, base - 13.4), (cx - d * 13.4, base - 16.0)]
        cel(draw, Poly(top + hem), CEN_CLOTH, sh=(0.8, 0.8))
        stroke(draw, hem, 1.3, GOLD)
        Ell(cx - d * 5.0, base - 17.0, 1.5, 1.5).draw(draw, fill=GOLD)
        # the breast-collar across its chest, its medallion
        stroke(draw, [(cx + d * 2.6, base - 21.4), (cx + d * 8.4, base - 18.4), (cx + d * 10.8, base - 15.2)], 1.5, CEN_STRAP)
        cel(draw, Ell(cx + d * 9.4, base - 17.4, 1.5, 1.5), GOLD, sh=None, lw=0.6)
        # the quiver on her back, its feathers out past her shoulder
        _cen_quiver(draw, rc - d * 6.2, sy - 1.6, 90.0 + d * 62.0, 0.9)
        string_arm()                                # the far arm, behind her
        if not p.acting:
            _sb.rig_hand_at(r, draw, ss, state["hand"], LEATHER)
        tunic()
        bow()
        bow_arm()
        pauldron()
        head()
        arrows()
        hands()
        return
    if back:
        # leaving: the forelegs far off between the hind ones, the rider beyond the rump
        if beyond:
            bow()
            if nocked:
                _cen_arrow(draw, nock[0], nock[1], aim, nocked)
            bow_arm()
            _sb.rig_hand_at(r, draw, bs, grip, SKIN_TAN)
            string_arm()
        for s in (-1, 1):
            j = [(cx + s * 3.0, base - 12.0), (cx + s * 3.2, base - 5.6 - (1.4 if ph * s > 0 else 0.0))]
            cel(draw, Limb(j, [2.0, 1.6]), far_coat, sh=None)
            _cen_foot(draw, j, far=True, sock=False)
        tunic()
        shapes = [Ell(cx, base - 13.8, 10.6, 7.4), Poly([(cx - 5.6, base - 22.6), (cx + 5.6, base - 22.6), (cx + 9.8, base - 16.0), (cx - 9.8, base - 16.0)])]
        feet = []
        for s in (-1, 1):
            lift = 2.2 if ph * s < 0 else 0.0
            feet.append([(cx + s * 6.8, base - 11.0), (cx + s * 7.6, base - 6.4 - lift * 0.5), (cx + s * 7.0, base - 1.8 - lift)])
            shapes.append(Limb(feet[-1], [2.9, 2.1, 1.8]))
        blob(draw, shapes, HORSE, sh=(1.2, 1.2))
        for j in feet:
            _cen_foot(draw, j)
        # the caparison over the rump, gold-edged, and the tail out from under it
        cloth = [(cx - 9.6, base - 21.0), (cx + 9.6, base - 21.0), (cx + 10.4, base - 14.6), (cx + 6.0, base - 13.2), (cx + 2.0, base - 14.4),
                 (cx - 2.0, base - 13.2), (cx - 6.0, base - 14.4), (cx - 10.4, base - 13.4)]
        cel(draw, Poly(cloth), CEN_CLOTH, sh=(0.8, 0.8))
        stroke(draw, cloth[2:] + [cloth[0]], 1.2, GOLD)
        cel(draw, Limb(bez((cx, base - 19.5), (cx + sway * 2.6 + swish * 1.2, base - 13.0), (cx + sway * 3.4 + swish * 1.8, base - 4.4), 6),
                       [1.8, 2.6, 3.2, 3.2, 2.8, 2.0, 0.7]), HORSE_DK, sh=(0.6, 0.6))
        if not beyond:
            bow()
            bow_arm()
            string_arm()
        pauldron()
        # on her back, so nearer than her hair: the quiver over her right shoulder
        _cen_quiver(draw, rc + 7.0, sy - 4.4, 122.0)
        head()
        hands()
        if loosed:
            _cen_arrow(draw, loosed[0][0], loosed[0][1], loosed[1], loosed[2])
        return
    # coming on: the tail out to one side; the haunches beyond, higher, narrower and a tone darker,
    # the hind legs showing between the forelegs; the chest and the forelegs in front
    cel(draw, Limb(bez((cx - 7.0, base - 19.0), (cx - 15.6 - swish * 0.4, base - 19.0 + sway), (cx - 13.2 - sway * 0.6 - swish * 0.8, base - 6.6 - swish * 0.4), 6),
                   [1.6, 2.2, 2.8, 3.0, 2.6, 1.8, 0.6]), HORSE_DK, sh=(0.6, 0.6))
    # the barrel and the haunches beyond her, wider than her and a tone darker, the caparison over them
    cel(draw, Ell(cx, base - 18.6, 12.4, 5.6), far_coat, sh=(1.0, 1.0))
    cloth = [(cx - 12.0, base - 21.0), (cx + 12.0, base - 21.0), (cx + 12.8, base - 17.2), (cx + 8.4, base - 15.8), (cx + 4.2, base - 17.0),
             (cx, base - 15.8), (cx - 4.2, base - 17.0), (cx - 8.4, base - 15.8), (cx - 12.8, base - 17.2)]
    cel(draw, Poly(cloth), shade(CEN_CLOTH, 1.1), sh=(0.8, 0.8))
    stroke(draw, cloth[2:] + [cloth[0]], 1.1, shade(GOLD, 0.8))
    # the hind legs beyond, between the forelegs and higher up the screen: four legs say horse,
    # two under a waist were a pair of trousers
    for s in (-1, 1):
        j = [(cx + s * 2.4, base - 14.0), (cx + s * 2.2, base - 9.4), (cx + s * 2.0, base - 5.0 - (1.4 if ph * s < 0 else 0.0))]
        cel(draw, Limb(j, [1.9, 1.6, 1.4]), far_coat, sh=None)
        _cen_foot(draw, j, far=True)
    shapes = [Ell(cx, base - 15.4, 9.4, 6.4)]
    feet = []
    for s in (-1, 1):
        lift = 2.6 if ph * s > 0 else 0.0
        feet.append([(cx + s * 6.2, base - 14.0), (cx + s * 7.0, base - 9.0), (cx + s * 6.8, base - 6.6 - lift * 0.4), (cx + s * 6.6, base - 1.8 - lift)])
        shapes.append(Limb(feet[-1], [2.7, 2.1, 2.2, 1.7]))
    blob(draw, shapes, HORSE, sh=(1.2, 1.0))
    for j in feet:
        _cen_foot(draw, j)
    # the breast-collar across the chest, its gold medallion, the star of her bow's kind in it
    collar = bez((cx - 7.4, base - 17.2), (cx, base - 11.4), (cx + 7.4, base - 17.2), 8)
    cel(draw, Limb(collar, [1.0] * len(collar), cap=True, cap0=True), CEN_STRAP, sh=None, lw=0.7)
    cel(draw, Ell(cx, base - 13.6, 2.0, 2.0), GOLD, sh=(0.4, 0.4), lw=0.6)
    gem(draw, cx, base - 13.6, 1.1, (90, 150, 230))
    tunic()
    if not p.acting:
        bow()
    bow_arm()
    string_arm()
    pauldron()
    head()
    if p.acting:
        bow()
    arrows()
    hands()


# ===================================================================
# KRAKEN (91) -- a bulbous mantle, big fierce eyes, a mass of tentacles
#
# The thing from the deep, as a fantasy MMO's boss: a navy mantle crusted with barnacles and
# spotted pale, a row of lights burning cold along its flanks (the deep sea's own glow), goat's
# eyes of gold with a bar for a pupil under a heavy fold of brow, a sea-king's gold ring round
# one of its arms, eight arms with pink undersides lying on the ground. It lays itself out
# (`pose()`). Standing, its mantle swells and settles, every arm's tip curls its own way and back
# and its lights pulse. To attack it squats and coils its ringed arm back over itself ("ready"),
# then lashes it out along its aim, suckers bared, its tip curled to catch, the air it cut hanging
# after it: the game's own tentacle, navy and spotted white ("strike").
# ===================================================================

KRAK = (64, 86, 176)
KRAK_LT = (120, 150, 226)
KRAK_UNDER = (236, 184, 212)    # the undersides of its arms, where the suckers are: with the eyes, the one thing on it that is not blue
KRAK_ARM_W = (3.2, 3.0, 2.6, 2.0, 1.5, 1.0, 0.5)
KRAK_EYE = (250, 206, 52)
KRAK_BROW = (26, 34, 84)        # the fold of each lid: the mantle's ink
KRAK_BARNACLE = (214, 208, 190)
KRAK_GLOW = (110, 236, 255)     # the lights along its flanks
KRAK_GOLD = (246, 200, 84)
KRAK_LASH = (176, 222, 255)     # the air its lash cuts, on a rim of the deep's own navy
KRAK_LASH_RIM = (30, 46, 120)

# Its arms, as (out from the middle, up from the ground) for the arm on one side; the other side's is
# the mirror. They leave from under the mantle and lie ON the ground, tips curled up off it: the
# sprite stood on its tentacles' tips before, 3.5 units over its own shadow.
KRAK_WIDE = ((5.5, -13.5), (10.4, -9.0), (13.6, -3.8), (17.0, -2.0), (19.4, -3.6), (19.2, -6.4), (17.4, -6.6))
KRAK_NEAR = ((2.2, -12.5), (4.6, -6.0), (6.4, -2.0), (9.6, -0.6), (12.0, -1.8), (12.2, -4.2), (10.8, -4.8))
KRAK_UP = ((8.0, -16.0), (13.6, -14.2), (17.0, -18.0), (17.2, -23.8), (19.0, -28.2), (21.8, -28.2), (21.8, -25.6))
# The ringed arm coiled back over the mantle to strike, and lashed out along the aim, head-on and in profile
KRAK_COIL = ((8.0, -16.0), (13.4, -21.0), (15.6, -30.0), (14.0, -38.6), (9.6, -43.6), (6.2, -42.4), (7.6, -39.6))
KRAK_LASH_OUT = ((8.0, -17.0), (12.8, -19.0), (17.0, -19.4), (20.8, -18.0), (22.8, -15.2), (22.2, -12.4), (20.2, -12.6))
KRAK_COIL_SIDE = ((3.0, -20.0), (2.4, -32.0), (-2.0, -41.6), (-8.4, -44.4), (-13.0, -41.0), (-12.6, -37.0), (-10.0, -38.0))
KRAK_LASH_SIDE = ((5.0, -12.6), (10.4, -14.8), (15.4, -16.2), (20.2, -16.0), (23.0, -13.6), (22.4, -10.6), (20.0, -11.0))


def _krak_spline(pts, n=4, closed=False):
    """Points along a smooth curve through `pts` (Catmull-Rom, n steps a span)."""
    if closed:
        ext, spans = [pts[-1]] + list(pts) + [pts[0], pts[1]], len(pts)
    else:
        ext, spans = [pts[0]] + list(pts) + [pts[-1]], len(pts) - 1
    out = []
    for i in range(1, spans + 1):
        p0, p1, p2, p3 = ext[i - 1], ext[i], ext[i + 1], ext[i + 2]
        for k in range(n):
            t = k / float(n)
            out.append(tuple(0.5 * (2 * p1[j] + (p2[j] - p0[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t * t +
                                    (3 * p1[j] - p0[j] - 3 * p2[j] + p3[j]) * t * t * t) for j in (0, 1)))
    return out if closed else out + [tuple(pts[-1])]


def _krak_arm(draw, pts, s, col=KRAK, under=4, n=4, suckers=False, spots=False, ring=None):
    """One arm: a thick tapering curve through `pts`, round at the tip. Its underside, pale, shows
    along the `s` side of its outer part (the last `under` spans): the side that lies on the
    ground, turned out where the tip curls up. `suckers` rings it with them, bared, `spots` puts the
    tether's white spots along its top, and `ring` (a span) a gold ring round it."""
    c = _krak_spline(pts, n)
    w = []
    for i in range(len(pts) - 1):
        w += [KRAK_ARM_W[i] + (KRAK_ARM_W[i + 1] - KRAK_ARM_W[i]) * k / float(n) for k in range(n)]
    w.append(KRAK_ARM_W[len(pts) - 1])
    band, bw, normals = [], [], []
    for i in range(max(0, len(c) - 1 - under * n), len(c)):
        a, b = c[max(i - 1, 0)], c[min(i + 1, len(c) - 1)]
        ln = math.hypot(b[0] - a[0], b[1] - a[1]) or 1.0
        nx, ny = -s * (b[1] - a[1]) / ln, s * (b[0] - a[0]) / ln
        band.append((c[i][0] + nx * w[i] * 0.62, c[i][1] + ny * w[i] * 0.62))
        bw.append(w[i] * 0.62)
        normals.append((i, nx, ny))
    cel(draw, Limb(c, w), col, sh=(0.5, 0.5), regions=[(Limb(band, bw, cap0=True), KRAK_UNDER)] if under else ())
    if suckers:
        for (i, nx, ny) in normals[1:-3:2]:
            rr = w[i] * 0.3 + 0.35
            sx, sy = c[i][0] + nx * w[i] * 0.55, c[i][1] + ny * w[i] * 0.55
            Ell(sx, sy, rr + 0.35, rr + 0.35).draw(draw, fill=shade(KRAK_UNDER, 1.4))
            Ell(sx, sy, rr, rr).draw(draw, fill=lit(KRAK_UNDER, 0.8))
            Ell(sx, sy + rr * 0.1, rr * 0.45, rr * 0.4).draw(draw, fill=shade(KRAK_UNDER, 0.8))
    if spots:
        for (i, nx, ny) in normals[::3]:
            if w[i] > 1.2:
                Ell(c[i][0] - nx * w[i] * 0.3, c[i][1] - ny * w[i] * 0.3, 0.55, 0.5).draw(draw, fill=(240, 244, 255))
    if ring is not None:
        i = min(len(c) - 2, ring * n)
        a, b = c[max(i - 1, 0)], c[i + 1]
        ln = math.hypot(b[0] - a[0], b[1] - a[1]) or 1.0
        nx, ny = -(b[1] - a[1]) / ln, (b[0] - a[0]) / ln
        tx, ty = (b[0] - a[0]) / ln, (b[1] - a[1]) / ln
        ww = w[i] + 0.4
        cel(draw, Poly([(c[i][0] + nx * ww - tx * 0.9, c[i][1] + ny * ww - ty * 0.9), (c[i][0] + nx * ww + tx * 0.9, c[i][1] + ny * ww + ty * 0.9),
                        (c[i][0] - nx * ww + tx * 0.9, c[i][1] - ny * ww + ty * 0.9), (c[i][0] - nx * ww - tx * 0.9, c[i][1] - ny * ww - ty * 0.9)]),
            KRAK_GOLD, sh=None, lw=0.6)
        gem(draw, c[i][0], c[i][1], 0.9, (60, 200, 190))


def _krak_eye(draw, x, y, w, h, look=0.0, side=1, narrow=0.0):
    """A goat's eye of gold with a bar for a pupil, under a heavy fold of brow that slants down to
    the middle (`narrow` brings it lower): a kraken's, not a cartoon's."""
    Ell(x, y, w / 2.0, h / 2.0).draw(draw, fill=(250, 246, 224))
    cel(draw, Ell(x + look * 0.4, y + 0.2, w * 0.44, h * 0.42), KRAK_EYE, sh=None, line_color=(150, 96, 20), lw=0.6)
    cel(draw, RRect(x + look * 0.5 - w * 0.3, y - 0.45, x + look * 0.5 + w * 0.3, y + 0.75, 0.5), (24, 20, 40), sh=None, line=False)
    Ell(x - w * 0.16, y - h * 0.18, 0.7, 0.6).draw(draw, fill=(255, 255, 255))
    # the lid, in the mantle's own blue: low at the inner corner and up and away at the outer, its edge
    # a dark fold that flicks up past the eye, a scowl (a level lid, or a slab of brow over it, was sleepy)
    rx, ry = w / 2.0 + 0.7, h / 2.0 + 0.7
    inner, outer = y - h * (0.02 - narrow * 0.14), y - h * (0.5 - narrow * 0.1)
    xi, xo = x - side * rx, x + side * rx
    yl, yr = (inner, outer) if side > 0 else (outer, inner)
    Poly(arc_pts(x, y, rx, ry, 180, 360, 12) + [(x + rx, yr), (x - rx, yl)]).draw(draw, fill=KRAK)
    stroke(draw, [(xi - side * 0.4, inner + 0.3), (xo, outer), (xo + side * 1.4, outer - 1.3)], 1.3, KRAK_BROW)


def _krak_barnacles(draw, x, y, k=1.0):
    """A crust of barnacles: three little cones, each with its dark mouth."""
    for (u, v, s) in ((0.0, 0.0, 1.2), (1.9, 0.6, 0.9), (-1.6, 0.8, 0.8)):
        cel(draw, Ell(x + u * k, y + v * k, s * k, s * 0.8 * k), KRAK_BARNACLE, sh=(0.3, 0.3), lw=0.6, line_color=(120, 112, 100))
        Ell(x + u * k, y + v * k - 0.1, s * 0.4 * k, s * 0.3 * k).draw(draw, fill=(70, 66, 80))


def _krak_lights(draw, pts, pulse):
    """The row of cold lights along its flank."""
    for (x, y) in pts:
        _sb.glow(draw, x, y, 2.0 + 1.0 * pulse, KRAK_GLOW, 0.45 + 0.45 * pulse)
        Ell(x, y, 0.75, 0.7).draw(draw, fill=mix(KRAK_GLOW, (255, 255, 255), 0.3 + 0.4 * pulse))


def draw_kraken(draw, ox, oy, direction, frame):
    # planted: the arms stay on the ground and it is the mantle that rises and sinks, a slow pulse
    # over the four frames, while the arms reach and gather under it
    p = _sb.pose()                                  # it lays itself out: every column is its own to draw
    d, back, base, cx, ph = creature_setup(ox, oy, direction, frame, bob=[0, 0, 0, 0])
    walk = p.kind == "walk"
    t = p.t if p.idle else 0
    curl = (0.0, 0.7, 1.3)[t]
    pulse = (0.3, 0.65, 1.0)[t] if p.idle else (1.0 if p.acting else 0.45)
    up = [0.0, 1.0, 1.0, 0.0][frame] if walk else 0.6 * p.breath
    squash = 1.6 if p.ready else 0.0
    shove = (2.0 if p.strike else (-1.0 if p.ready else 0.0))
    wave = frame * math.pi / 2.0
    ls = d if d else (1 if not back else -1)       # the ringed arm's side: the one that lashes
    mx_ = cx + (d * shove if d else ls * shove * 0.5)
    my = base - 21.5 + squash                     # the mantle sits down on its arms: they are a skirt under it, not four legs

    def arm(pts, k, reach=0.0, i=0):
        """An arm from the tables on the ground toward k (-1 the camera's left, +1 its right): its
        outer part pushed `reach` further out, the tip lifted as it reaches, and curling its own way
        and back as it stands."""
        lift = max(0.0, reach) * 0.6
        cw = curl * (1.0 if i % 2 else -0.7)
        q = [(cx + k * (u + (reach if j >= 2 else 0.0) - (cw * (j - 4) * 0.9 if j >= 5 else 0.0)),
              base + v - (lift if j >= 4 else 0.0) - (abs(cw) * (j - 4) * 0.7 if j >= 5 else 0.0)) for j, (u, v) in enumerate(pts)]
        _krak_arm(draw, q, k, under=2)

    def raised(pts, k, a, ring=None, lash=False, bend=0.0):
        """A raised arm from the tables toward k, waving by `a`."""
        q = [(cx + k * (u + (a * 1.0 if j >= 3 else 0.0)) + (bend if j >= 4 else 0.0),
              base + v - (a * 0.6 if j >= 3 else 0.0) + (squash if j == 0 else 0.0)) for j, (u, v) in enumerate(pts)]
        _krak_arm(draw, q, k, suckers=lash, spots=lash, ring=ring)
        return q

    def cut(c0, rad, a0, a1):
        _sb.slash(draw, c0[0], c0[1], rad, a0, a1, KRAK_LASH, width=3.6, rim=KRAK_LASH_RIM)

    if d:
        # the raised arms: one ahead, one behind and a little lower; the one ahead coils back and lashes
        k = -d
        a = math.sin(wave + 0.0) if walk else curl * 0.6
        _krak_arm(draw, [(cx + k * (u + 0.6 + (a * 1.0 if i >= 3 else 0.0)), base + v + (1.8 if i >= 2 else 0.0) - (a * 0.6 if i >= 3 else 0.0))
                         for i, (u, v) in enumerate(KRAK_UP)], k)
        if p.ready:
            raised(KRAK_COIL_SIDE, d, 0.0, ring=2)
        elif not p.strike:
            a = math.sin(wave + 2.0) if walk else -curl * 0.5
            raised(KRAK_UP, d, a, ring=2)
        # ahead and behind on the ground, stretching out and gathering in, and the two nearest the camera
        arm(KRAK_WIDE, d, ph * 2.2 + (1.0 if p.strike else 0.0), 0)
        arm(KRAK_WIDE, -d, ph * 2.2 + 1.4, 1)
        arm(KRAK_NEAR, d, -ph * 1.6, 2)
        arm(KRAK_NEAR, -d, -ph * 1.6, 3)
        # the mantle leans back: a sac swelling up and behind, the face low on its front
        lean = 1.4 if p.ready else (-1.6 if p.strike else 0.0)
        sac = [(8.0, 8.0), (11.6, 3.0), (9.8, -4.8 - up * 0.5), (3.6 - lean, -12.6 - up), (-4.0 - lean, -15.6 - up + squash * 0.6),
               (-10.8 - lean, -12.2 - up), (-14.4, -4.6 - up * 0.5), (-12.6, 3.0), (-6.6, 7.6), (1.0, 9.0)]
        mantle = Poly(_krak_spline([(mx_ + d * u, my + v) for (u, v) in sac], 5, closed=True))
        spots = ((-8.6, -8.2, 2.3), (-2.4, -12.0, 1.6), (-11.0, -1.4, 1.5), (2.6, -9.6, 1.2))
        crust = ((-5.2, -14.2), (-11.0, -9.8))
        lights = [(mx_ + d * u, my + v) for (u, v) in ((-11.6, 1.6), (-8.6, 4.4), (-5.0, 6.2))]
    else:
        side_a = [math.sin(wave + (s > 0) * 2.0) if walk else curl * 0.6 * (1 if s > 0 else -1) for s in (-1, 1)]
        if back and p.strike:
            # its lash goes beyond it, up past the mantle, where it shows
            raised(((8.0, -16.0), (12.6, -21.0), (14.6, -29.0), (15.4, -37.6), (17.4, -44.2), (20.4, -45.6), (20.8, -42.6)), ls, 0.0,
                   ring=2, lash=False)
            cut((cx + ls * 6.0, base - 30.0), 16.0, (-60.0 if ls > 0 else 240.0), (-10.0 if ls > 0 else 190.0))
        for s in (-1, 1):
            if s == ls and p.acting:
                continue
            raised(KRAK_UP, s, side_a[s > 0], ring=2 if s == ls else None)
        if p.ready:
            raised(KRAK_COIL, ls, 0.0, ring=2)
        for i, s in enumerate((-1, 1)):
            arm(KRAK_WIDE, s, s * ph * 2.2, i)
        for i, s in enumerate((-1, 1)):
            arm(KRAK_NEAR, s, -s * ph * 1.6, i + 2)
        top = my - 4.4 - up + squash * 0.6 - (1.4 if p.strike else 0.0)
        wide = 1.2 if p.ready else (-0.6 if p.strike else 0.0)
        mantle = Poly(arc_pts(mx_, top, 12.0 + wide, 11.4 - squash * 0.5 + (1.0 if p.strike else 0.0), 172, 368, 40) +
                      arc_pts(mx_, my + 1.8, 10.4 + wide, 7.2, 12, 168, 24))
        if back:
            spots = ((-2.0, -10.6, 2.6), (5.6, -6.4, 2.1), (-6.6, -4.4, 1.8), (0.6, -1.0, 1.5), (6.4, 2.6, 1.2), (-4.6, 3.6, 1.3))    # a scatter: a pair of them side by side was a pair of eyes
            crust = ((3.4, -13.2), (-7.4, -8.6))
        else:
            spots = ((-5.2, -10.6, 2.2), (4.4, -12.2, 1.5), (7.8, -7.4, 1.2))
            crust = ((-1.0, -14.6),)
        lights = [(mx_ + s * u, my + v) for s in (-1, 1) for (u, v) in ((10.8, 1.4), (8.4, 4.4))]
    cel(draw, mantle, KRAK, sh=(1.6, 1.4), hi=(1.0, 1.0))
    sx_ = d if d else 1
    for (u, v, k) in spots:
        Ell(mx_ + sx_ * u, my + v - up * 0.7, k, k * 0.85).draw(draw, fill=KRAK_LT)
    for (u, v) in crust:
        _krak_barnacles(draw, mx_ + sx_ * u, my + v - up * 0.7, 1.45)
    _krak_lights(draw, lights, pulse)
    if back:
        return
    fy = my + 1.0 - up * 0.4
    narrow = 1.0 if p.acting else 0.0
    if d:
        _krak_eye(draw, mx_ + d * 8.8, fy, 3.4, 5.0, look=d * 0.6, side=d, narrow=narrow)
        _krak_eye(draw, mx_ + d * 3.4, fy, 5.0, 6.0, look=d * 0.8, side=-d, narrow=narrow)
        if p.strike:
            # its beak, bared between its arms
            cel(draw, Poly([(mx_ + d * 5.0, fy + 5.0), (mx_ + d * 9.4, fy + 4.6), (mx_ + d * 7.6, fy + 8.2)]), (52, 40, 56), sh=None, lw=0.6)
        else:
            stroke(draw, [(mx_ + d * 5.0, fy + 5.9), (mx_ + d * 7.2, fy + 5.3), (mx_ + d * 9.4, fy + 5.9)], 0.9, shade(KRAK, 1.8))
    else:
        for s in (-1, 1):
            _krak_eye(draw, mx_ + s * 5.2, fy, 5.0, 6.0, look=0.0, side=s, narrow=narrow)
        if p.strike:
            cel(draw, Poly([(mx_ - 1.8, fy + 5.0), (mx_ + 1.8, fy + 5.0), (mx_, fy + 8.6)]), (52, 40, 56), sh=None, lw=0.6)
        else:
            stroke(draw, [(mx_ - 2.4, fy + 5.9), (mx_, fy + 5.3), (mx_ + 2.4, fy + 5.9)], 0.9, shade(KRAK, 1.8))
    # the lash, last: the ringed arm out along the aim, suckers bared, the air it cut behind it
    if p.strike:
        if d:
            cut((cx + d * 4.0, base - 22.0), 15.0, (250.0 if d > 0 else 290.0), (352.0 if d > 0 else 188.0))
            raised(KRAK_LASH_SIDE, d, 0.0, ring=2, lash=True)
        else:
            cut((cx + ls * 6.0, base - 22.0), 15.0, (-80.0 if ls > 0 else 260.0), (8.0 if ls > 0 else 172.0))
            raised(KRAK_LASH_OUT, ls, 0.0, ring=2, lash=True)


# ===================================================================
# SPHINX (92) -- a seated lion with a woman's head in the striped nemes
#
# The riddler at the gate, as a fantasy MMO's boss: a sandy gold lion who sits as the statues do,
# with a woman's head (kohl-winged eyes, rose lips) in a nemes of gold and lapis, the gold cobra
# reared on her brow with a carnelian burning in its hood, a broad collar of gold, lapis and
# carnelian on her chest, gold cuffs on her forelegs, and a saddle-cloth of lapis edged in gold
# on her back with a winged sun on it, which is what her back carries. She lays herself out
# (`pose()`). Sitting, she breathes, her chest swelling, her tail's tip curling and the stone in
# the cobra's hood burning up and down; she walks on all fours. To attack she crouches, one
# forepaw lifted and a charm gathering pink at it ("ready"), then rises and swats the paw out
# along her aim, the charm flying off it as the game flies it, a pink heart ("strike").
# ===================================================================

SPX = (230, 182, 100)           # the lion's coat: a sandy gold, yellower and paler than the Griffin's tawny
SPX_DK = (132, 82, 50)          # the tuft on its tail
SPX_BELLY = (246, 222, 164)     # its chest
NEMES_BLUE = (56, 90, 180)
SPX_SKIN = (226, 164, 118)      # bronze, a clear step under the gold round it: skin, gold and coat in one tan were one mass
SPX_IRIS = (44, 112, 204)
SPX_KOHL = (40, 26, 34)
SPX_LIP = (192, 58, 82)
SPX_CARNELIAN = (210, 66, 50)
SPX_STONE = (255, 104, 70)      # the carnelian in the cobra's hood, burning
SPX_CLOTH = (46, 72, 160)       # the saddle-cloth: the nemes' lapis a step deeper, so its gold edge stands off it
SPX_SUN = (220, 52, 44)
SPX_PAD = (196, 112, 108)       # the pads of a paw turned to us
SPX_HEART = (255, 100, 160)     # the charm, the game's own pink, on a rim of deep berry that holds on snow and sand
SPX_HEART_LT = (255, 206, 228)
SPX_HEART_RIM = (138, 22, 78)
SPX_TRAIL = ((232, 62, 132), (255, 140, 190), (255, 226, 238))


def _spx_curve(pts, widths, n=4):
    """A smooth curve through `pts` (Catmull-Rom, n steps a span) and a half-width for each of its points."""
    ext = [pts[0]] + list(pts) + [pts[-1]]
    out, w = [], []
    for i in range(1, len(ext) - 2):
        p0, p1, p2, p3 = ext[i - 1], ext[i], ext[i + 1], ext[i + 2]
        for k in range(n):
            t = k / float(n)
            out.append(tuple(0.5 * (2 * p1[j] + (p2[j] - p0[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t * t +
                                    (3 * p1[j] - p0[j] - 3 * p2[j] + p3[j]) * t * t * t) for j in (0, 1)))
            w.append(widths[i - 1] + (widths[i] - widths[i - 1]) * t)
    return out + [tuple(pts[-1])], w + [widths[-1]]


def _spx_cloth(draw, cloth, hx, y0, y1):
    """One piece of the nemes: gold, striped in blue from y0 down to y1. Few stripes and broad: at
    1.2 units on a 2.6 pitch they were a grey-blue moire at 77px, the blue and the gold averaged to mud."""
    cel(draw, cloth, GOLD, sh=(1.2, 1.0), line=False)

    def stripes(l):
        y = y0
        while y < y1:
            Poly([(hx - 30, y), (hx + 30, y), (hx + 30, y + 2.0), (hx - 30, y + 2.0)]).draw(l, fill=NEMES_BLUE)
            y += 4.4
    clipped(draw, cloth, stripes)
    cloth.draw(draw, fill=None, outline=ink(GOLD), width=1.0)


def _spx_nemes(draw, hx, hy, rx, ry, d, back=False):
    """The striped headcloth. Its own shape, not a dome: the cloth stands out from the temples in
    two wings, their points level with the jaw, and falls from under them in two lappets to the
    chest; behind, it is gathered into a queue. It sits on the brow, clear of the eyes."""
    y0, y1 = hy - 10.2, hy + 11.0
    if d:
        dome = arc_pts(-0.6, hy - 0.6, rx + 1.4, ry + 1.4, 180, 332, 22)
        rest = [(rx - 1.8, hy - 4.5), (-1.4, hy - 4.2), (-2.2, hy + 2.6), (-1.2, hy + 6.6), (0.8, hy + 11.8), (-3.8, hy + 12.2),
                (-5.6, hy + 7.6), (-10.4, hy + 8.8), (-rx - 2.4, hy + 3.4)]
        _spx_cloth(draw, Poly([(hx + d * u, y) for (u, y) in dome + rest]), hx, y0, y1)
        cel(draw, Poly([(hx + d * (rx - 1.2), hy - 6.5), (hx + d * (rx - 1.6), hy - 4.3), (hx - d * 1.6, hy - 4.0), (hx - d * 1.8, hy - 6.3)]),
            GOLD, sh=None, lw=0.7)
        return
    dome = arc_pts(hx, hy - 0.6, rx + 1.4, ry + 1.4, 180, 360, 26)
    if back:
        side = [(rx + 2.8, 2.6), (rx + 5.0, 6.6), (rx + 0.6, 8.6), (4.0, 11.0)]
        _spx_cloth(draw, Poly(dome + [(hx + u, hy + v) for (u, v) in side] + [(hx - u, hy + v) for (u, v) in reversed(side)]), hx, y0, y1)
        return
    side = [(rx + 2.8, 2.6), (rx + 5.0, 6.6), (rx + 0.6, 7.4), (rx + 0.2, 11.8), (rx - 4.6, 11.8), (rx - 4.6, 7.0), (rx - 1.4, 3.0),
            (rx - 1.0, -1.6), (rx - 2.4, -4.9)]
    _spx_cloth(draw, Poly(dome + [(hx + u, hy + v) for (u, v) in side] + [(hx, hy - 5.5)] +
                          [(hx - u, hy + v) for (u, v) in reversed(side)]), hx, y0, y1)
    # the gold band on the brow
    cel(draw, Poly([(hx - rx + 2.2, hy - 4.5), (hx - rx + 2.9, hy - 7.0), (hx, hy - 7.9), (hx + rx - 2.9, hy - 7.0), (hx + rx - 2.2, hy - 4.5),
                    (hx, hy - 5.3)]), GOLD, sh=None, lw=0.7)


def _spx_tail(draw, pts, ang, col=SPX):
    """A lion's tail through `pts`, the dark tuft on its end pointing along `ang`."""
    c, w = _spx_curve(pts, [1.7, 1.5, 1.3, 1.1])
    cel(draw, Limb(c, w), col, sh=(0.4, 0.4))
    x, y = pts[-1]
    tuft = [(-1.2, -1.1), (1.2, -2.4), (3.6, -1.9), (6.0, 0.0), (3.6, 1.9), (1.2, 2.4), (-1.2, 1.1)]
    cel(draw, Poly(xform(tuft, x, y, ang)), SPX_DK, sh=(0.4, 0.4))


def _spx_leg(x0, y0, base, d, swing, hind=False):
    """Joints of one leg in profile, from its top to the paw, trotting: the paw swung `swing`
    (-1 back .. +1 forward) and lifted as it comes forward; a hind leg's hock sits back."""
    fx = x0 + d * (swing * 2.8 + (0.0 if hind else 0.4))
    fy = base - 1.6 * max(0.0, swing) - 1.8
    if hind:
        return [(x0, y0), (x0 + d * (swing * 1.0 - 1.8), (y0 + fy) / 2.0 + 0.6), (fx, fy)]
    return [(x0, y0), (x0 + d * (swing * 1.6 + 0.3), (y0 + fy) / 2.0), (fx, fy)]


def _spx_paw(draw, x, y, d=0, col=SPX, toes=True, r=3.2):
    """A big round paw, its sole on the ground 1.9 under (x, y). Toes, not claws: the kit's claws
    hang two units under the ground line."""
    cel(draw, Ell(x + d * 1.1, y, r, 1.9), col, sh=(0.0, 0.6))
    if toes:
        for k in ((-1.1, 1.1) if not d else (d * 1.4, d * 2.8)):
            stroke(draw, [(x + k, y + 0.2), (x + k, y + 1.5)], 0.5, ink(col))


def _spx_pad(draw, x, y, k=1.0, col=SPX):
    """A paw turned to us, raised to swat: round, its pads showing, a big one and four toes."""
    cel(draw, Ell(x, y, 3.3 * k, 3.0 * k), col, sh=(0.6, 0.6))
    Ell(x, y + 0.9 * k, 1.5 * k, 1.1 * k).draw(draw, fill=SPX_PAD)
    for (u, v) in ((-1.9, -0.9), (-0.7, -1.7), (0.7, -1.7), (1.9, -0.9)):
        Ell(x + u * k, y + v * k, 0.62 * k, 0.62 * k).draw(draw, fill=SPX_PAD)


def _spx_cuff(draw, a, b, w=2.8, far=False):
    """A gold cuff round a foreleg, between two points down it."""
    cel(draw, Limb([a, b], [w, w], cap=False), GOLD if not far else shade(GOLD, 0.6), sh=(0.0, 0.5), lw=0.6)


def _spx_heart_pts(x, y, k):
    """A heart `k` units across each way from its middle, the charm the game flies."""
    pts = []
    for i in range(28):
        t = 2.0 * math.pi * i / 28.0
        u = 16.0 * math.sin(t) ** 3
        v = -(13.0 * math.cos(t) - 5.0 * math.cos(2 * t) - 2.0 * math.cos(3 * t) - math.cos(4 * t))
        pts.append((x + u / 16.0 * k, y + (v / 16.0 - 0.15) * k))
    return pts


def _spx_heart(draw, x, y, k, strength=1.0):
    """The charm: a pink heart, inked in deep berry, a pale shine up on its left lobe."""
    layer = draw.sub()
    Poly(_spx_heart_pts(x, y + 0.1, k + 1.0)).draw(layer, fill=SPX_HEART_RIM + (int(235 * strength),))
    Poly(_spx_heart_pts(x, y, k)).draw(layer, fill=SPX_HEART + (int(245 * strength),))
    Ell(x - k * 0.42, y - k * 0.42, k * 0.26, k * 0.2).draw(layer, fill=SPX_HEART_LT + (int(250 * strength),))
    draw.merge(layer)


def _spx_collar_side(draw, X, base, cy, d):
    """The broad collar seen side on: its bands lie round the front of the chest under the chin."""
    for col, k in ((GOLD, 1.0), (NEMES_BLUE, 0.82), (SPX_CARNELIAN, 0.64)):
        o = arc_pts(0.0, 0.0, 7.4 * k + 1.2, 6.6 * k + 1.2, -10, 104, 12)
        n = arc_pts(0.0, 0.0, 7.4 * k - 0.6, 6.6 * k - 0.6, 104, -10, 12)
        cel(draw, Poly([(X(3.0 + u), base + cy + v) for (u, v) in o + n]), col, sh=None, lw=0.6)


def _spx_collar_front(draw, x, y, w):
    """The broad collar head-on: crescents of gold, lapis and carnelian under the chin, beads along its hem."""
    for col, k in ((GOLD, 1.0), (NEMES_BLUE, 0.8), (SPX_CARNELIAN, 0.6), (GOLD, 0.42)):
        cel(draw, Poly(arc_pts(x, y, w * k + 0.8, w * k * 0.62 + 0.8, 0, 180, 18)), col, sh=None, lw=0.6)
    for a in (28, 54, 80, 100, 126, 152):
        q = (x + math.cos(math.radians(a)) * (w + 1.4), y + math.sin(math.radians(a)) * (w * 0.62 + 1.4))
        Ell(q[0], q[1], 0.75, 0.75).draw(draw, fill=GOLD)


def _spx_sun(draw, x, y, k=1.0, far=False):
    """The winged sun on her saddle-cloth: a red disc between two gold wings."""
    gold = GOLD if not far else shade(GOLD, 0.7)
    for s in (-1, 1):
        cel(draw, Poly([(x + s * 1.2 * k, y - 0.9 * k), (x + s * 6.4 * k, y - 1.7 * k), (x + s * 5.4 * k, y - 0.3 * k),
                        (x + s * 6.0 * k, y + 0.5 * k), (x + s * 3.6 * k, y + 0.9 * k), (x + s * 1.2 * k, y + 0.9 * k)]), gold, sh=None, lw=0.5)
    cel(draw, Ell(x, y, 1.7 * k, 1.7 * k), SPX_SUN if not far else shade(SPX_SUN, 0.7), sh=(0.3, 0.3), lw=0.5)


def _spx_saddle_side(draw, X, base, top_pts, hem, d):
    """The saddle-cloth over her back in profile: lapis, its hem edged in gold, the winged sun on it."""
    pts = [(X(u), base + v) for (u, v) in top_pts + hem]
    cloth = Poly(pts)
    cel(draw, cloth, SPX_CLOTH, sh=(0.6, 0.9))
    stroke(draw, [(X(u), base + v) for (u, v) in hem], 1.3, GOLD)
    mu = sum(u for (u, v) in top_pts + hem) / float(len(top_pts + hem))
    mv = sum(v for (u, v) in top_pts + hem) / float(len(top_pts + hem))
    _spx_sun(draw, X(mu), base + mv + 0.4, 0.62)


def _spx_face(draw, r, p, d):
    """Her face: the kit's eyes lined in kohl with a wing at the outer corner, and rose lips."""
    mood = "sharp" if p.acting else "bright"
    head_face(r, draw, SPX_SKIN, iris=SPX_IRIS, mood=mood, mouth=None, blush=False, brows=True,
              brow_color=(70, 40, 36), lash=SPX_KOHL, tilt=0.5 if p.acting else 0.0)
    e1, e2, ey, mx, my = face_anchor(r)
    k = r.head_rx / 12.4
    if d:
        stroke(draw, [(e1 - d * 1.8 * k, ey + 0.4), (e1 - d * 3.8 * k, ey - 0.6)], 0.8, SPX_KOHL)
        if p.strike:
            Ell(mx, my + 0.4, 0.9, 1.3).draw(draw, fill=(120, 30, 44))
            Poly([(mx - d * 0.9, my - 0.8), (mx + d * 1.0, my - 0.5), (mx + d * 0.8, my - 0.1), (mx - d * 0.9, my - 0.2)]).draw(draw, fill=SPX_LIP)
        else:
            Poly([(mx - d * 1.2, my - 0.1), (mx + d * 0.2, my - 0.6), (mx + d * 1.1, my - 0.2), (mx + d * 0.2, my + 0.9)]).draw(draw, fill=SPX_LIP)
        return
    for s, ex in ((-1, e1), (1, e2)):
        stroke(draw, [(ex + s * 2.0 * k, ey - 1.0), (ex + s * 3.9 * k, ey - 2.4)], 0.9, SPX_KOHL)
    if p.strike:
        Ell(mx, my + 0.5, 1.3, 1.5).draw(draw, fill=(120, 30, 44))
        stroke(draw, [(mx - 1.4, my - 0.6), (mx, my - 1.0), (mx + 1.4, my - 0.6)], 0.8, SPX_LIP)
    else:
        Poly([(mx - 1.8, my), (mx - 0.6, my - 0.7), (mx, my - 0.4), (mx + 0.6, my - 0.7), (mx + 1.8, my), (mx, my + 1.1)]).draw(
            draw, fill=SPX_LIP)


def _spx_uraeus(draw, hx, hy, rx, d, burn):
    """The gold cobra reared on her brow, the carnelian in its hood burning by `burn` (0 to 1)."""
    if d:
        # small and set into the brow band: standing up off it, a cobra in profile was a cat's ear
        ux, uy = hx + d * (rx - 1.8), hy - 5.4
        cel(draw, Poly([(ux - d * 0.8, uy + 0.8), (ux + d * 1.6, uy + 0.4), (ux + d * 1.9, uy - 1.4), (ux + d * 0.9, uy - 2.6),
                        (ux - d * 0.4, uy - 1.8)]), GOLD, sh=(0.3, 0.3), lw=0.6)
        gx, gy = ux + d * 0.6, uy - 0.8
    else:
        cel(draw, Poly([(hx - 0.9, hy - 5.6), (hx - 2.1, hy - 9.6), (hx - 1.3, hy - 12.2), (hx, hy - 13.6), (hx + 1.3, hy - 12.2),
                        (hx + 2.1, hy - 9.6), (hx + 0.9, hy - 5.6)]), GOLD, sh=(0.5, 0.4), lw=0.7)
        gx, gy = hx, hy - 9.8
    _sb.glow(draw, gx, gy, 2.4 + 1.6 * burn, SPX_STONE, 0.4 + 0.6 * burn)
    Ell(gx, gy, 0.85, 1.2).draw(draw, fill=mix(SPX_CARNELIAN, (255, 214, 160), 0.5 * burn))


def _spx_head(draw, r, p, hx, hy, d, burn):
    rx, ry = r.head_rx, r.head_ry
    r.hx, r.head_cy = hx, hy
    head_skull(r, draw, SPX_SKIN, ears=False)
    _spx_face(draw, r, p, d)
    _spx_nemes(draw, hx, hy, rx, ry, d)
    _spx_uraeus(draw, hx, hy, rx, d, burn)


def _spx_side(draw, r, p, cx, base, d, ph, frame):
    """In profile: a trot on all fours, or sitting up as the statues do, to breathe and to strike."""
    b = p.breath
    t = p.t if p.idle else 0
    burn = (0.3, 0.65, 1.0)[t] if p.idle else (1.0 if p.acting else 0.4)
    far = shade(SPX, 0.7)

    def X(u):
        return cx + d * u
    if p.walking:
        sway = [0.0, 1.0, 0.0, -1.0][frame]
        _spx_tail(draw, [(X(-13.4), base - 15.6), (X(-18.6), base - 13.4 + sway * 0.5), (X(-21.2), base - 18.4 + sway),
                         (X(-19.4), base - 23.6 + sway)], -90 + d * 18)
        far_f = _spx_leg(X(4.6), base - 11.0, base, d, -ph)
        far_h = _spx_leg(X(-7.6), base - 11.6, base, d, ph, hind=True)
        for j in (far_h, far_f):
            cel(draw, Limb(j, [2.7, 2.2, 2.0]), far, sh=None)
            _spx_paw(draw, j[-1][0], j[-1][1], d, far, toes=False, r=2.9)
        _spx_cuff(draw, (far_f[1][0], far_f[1][1] + 0.6), (far_f[1][0], far_f[1][1] + 2.4), 2.3, far=True)
        near_f = _spx_leg(X(7.0), base - 11.4, base, d, ph)
        near_h = _spx_leg(X(-9.8), base - 12.0, base, d, -ph, hind=True)
        blob(draw, [Ell(X(5.4), base - 14.6, 5.8, 6.6), Ell(X(-1.8), base - 14.2, 9.6, 5.6), Ell(X(-9.0), base - 14.4, 5.8, 6.4),
                    Limb(near_f, [3.0, 2.4, 2.1]), Limb(near_h, [3.4, 2.5, 2.1])], SPX, sh=(1.2, 1.2),
             regions=[(Ell(X(8.6), base - 12.4, 4.2, 5.6), SPX_BELLY)])
        for j in (near_h, near_f):
            _spx_paw(draw, j[-1][0], j[-1][1], d)
        _spx_cuff(draw, (near_f[1][0], near_f[1][1] + 0.6), (near_f[1][0] + d * 0.2, near_f[1][1] + 2.4))
        _spx_saddle_side(draw, X, base, [(-9.4, -18.4), (-4.0, -20.2), (1.6, -20.0)], [(2.6, -14.6), (-2.4, -12.8), (-8.0, -13.6)], d)
        _spx_collar_side(draw, X, base, -19.4, d)
        hx, hy = X(8.0), base - 25.4 - (0.6 if frame in (1, 3) else 0.0)
        _spx_cloth(draw, Limb([(hx - d * 10.6, hy + 5.4), (hx - d * 13.6, hy + 6.2), (hx - d * 15.8, hy + 8.0)], [2.1, 1.9, 1.4]),
                   hx, hy - 10.2, hy + 12.0)
        _spx_head(draw, r, p, hx, hy, d, burn)
        return
    # sitting up: where the chest and the head are, and the near forepaw, by pose
    curl = (0.0, 1.0, 2.0)[t]
    if p.ready:
        chest, hd = (2.4, -14.2), (4.8, -28.6)
        arm = [(3.6, -13.6), (7.6, -11.6), (9.0, -8.6)]
        paw = (9.6, -7.8)
    elif p.strike:
        chest, hd = (4.4, -16.6), (6.8, -31.6)
        arm = [(5.0, -15.6), (9.2, -16.0), (12.4, -16.6)]
        paw = (13.6, -16.8)
    else:
        chest, hd = (3.4, -15.8), (5.6, -30.8 - 0.6 * b)
        arm, paw = None, None
    # the tail on the ground behind her, its tip curling up
    tip_up = 6.4 + curl * 0.8 + (1.6 if p.strike else 0.0)
    _spx_tail(draw, [(X(-11.6), base - 3.6), (X(-15.6), base - 2.4), (X(-19.2), base - 3.4), (X(-20.4), base - tip_up)],
              -90 + d * (34 + curl * 10))
    # the far foreleg, a step behind the near one, darker
    fl = [(X(chest[0] - 1.4), base - 13.0), (X(chest[0] - 1.0), base - 7.0), (X(chest[0] - 0.6), base - 2.8)]
    cel(draw, Limb(fl, [2.7, 2.3, 2.0]), far, sh=None)
    _spx_paw(draw, fl[-1][0], fl[-1][1] + 0.9, d, far, toes=False, r=2.9)
    _spx_cuff(draw, (fl[1][0], fl[1][1] + 0.6), (fl[1][0], fl[1][1] + 2.4), 2.3, far=True)
    # the haunch on the ground, the barrel rising to the chest, the near foreleg: one mass
    barrel = Poly(rot_pts(arc_pts(X(-2.4), base - 12.2, 7.4, 5.2, 0, 360)[:-1], X(-2.4), base - 12.2, -d * 30))
    near_leg = [(X(chest[0] + 1.2), base - 13.0), (X(chest[0] + 2.0), base - 7.2), (X(chest[0] + 2.4), base - 2.9)] if arm is None else \
        [(X(u), base + v) for (u, v) in arm]
    shapes = [Ell(X(-6.2), base - 7.4, 7.6, 7.0), barrel, Ell(X(chest[0]), base + chest[1], 5.4, 7.4 + 0.4 * b),
              Ell(X(-1.0), base - 2.0, 4.0, 1.9), Limb(near_leg, [3.1, 2.6, 2.3])]
    blob(draw, shapes, SPX, sh=(1.2, 1.2), regions=[(Ell(X(chest[0] + 3.4), base + chest[1] + 1.4, 3.4, 6.0), SPX_BELLY)])
    stroke(draw, [(X(-3.2), base - 3.0), (X(-1.4), base - 4.2), (X(1.6), base - 3.4)], 0.6, ink(SPX))      # the hind foot under the haunch
    _spx_saddle_side(draw, X, base, [(-10.2, -12.6), (-5.0, -17.6), (chest[0] - 2.4, chest[1] - 5.6)],
                     [(chest[0] - 0.6, chest[1] + 1.8), (-2.6, -10.2), (-7.6, -8.4)], d)
    if paw is None:
        _spx_paw(draw, near_leg[-1][0], near_leg[-1][1] + 1.0, d)
        _spx_cuff(draw, (near_leg[1][0], near_leg[1][1] + 0.6), (near_leg[1][0] + d * 0.2, near_leg[1][1] + 2.4))
    _spx_collar_side(draw, X, base, chest[1] - 4.0, d)
    hx, hy = X(hd[0]), base + hd[1]
    _spx_cloth(draw, Limb([(hx - d * 9.8, hy + 5.6), (hx - d * 11.8, hy + 8.0), (hx - d * 12.6, hy + 11.0)], [2.1, 1.9, 1.5]),
               hx, hy - 10.2, hy + 12.0)
    _spx_head(draw, r, p, hx, hy, d, burn)
    if paw is not None:
        # the lifted paw, then what it throws
        px, py = X(paw[0]), base + paw[1]
        _spx_cuff(draw, (X(arm[1][0] - 0.4), base + arm[1][1]), (X(arm[1][0] + 1.4), base + arm[1][1] - 0.2), 2.6)
        if p.ready:
            _sb.glow(draw, px + d * 2.4, py - 2.0, 4.6, SPX_HEART, 0.8)
            cel(draw, Ell(px, py, 3.0, 2.4), SPX, sh=(0.4, 0.6))
            for k in (0.0, 1.3):
                stroke(draw, [(px + d * (1.2 + k * 0.4), py - 1.4 + k * 1.2), (px + d * (2.6 + k * 0.2), py - 0.6 + k * 1.2)], 0.5, ink(SPX))
            _spx_heart(draw, px + d * 3.2, py - 4.6, 1.7, 0.85)
        else:
            _sb.comet(draw, X(20.0), base - 18.2, 0.0 if d > 0 else 180.0, 6.6, 2.6, SPX_TRAIL)
            _spx_heart(draw, X(20.0), base - 18.2, 2.9)
            cel(draw, Ell(px, py, 2.6, 3.0), SPX, sh=(0.4, 0.6))
            for v in (-1.4, 0.0, 1.4):
                stroke(draw, [(px + d * 1.6, py + v), (px + d * 2.6, py + v)], 0.5, ink(SPX))


def _spx_front(draw, r, p, cx, base, ph, frame):
    b = p.breath
    t = p.t if p.idle else 0
    walk = p.walking
    sway = [0.0, 1.0, 0.0, -1.0][frame] if walk else 0.0
    burn = (0.3, 0.65, 1.0)[t] if p.idle else (1.0 if p.acting else 0.4)
    far = shade(SPX, 0.7)
    curl = (0.0, 1.0, 2.0)[t]
    sink = 1.4 if p.ready else (-0.8 if p.strike else 0.0)
    s = 1                       # the paw she strikes with: her left, the screen's right
    # the tail out to one side, its tip curling up; the haunches and hind paws behind, darker
    _spx_tail(draw, [(cx - 8.6, base - 7.6), (cx - 15.0, base - 4.6), (cx - 19.4, base - 7.2 + sway * 0.5),
                     (cx - 18.8 + sway * 0.8 + curl * 0.5, base - 11.8 - curl * 0.6)], -88 + sway * 8 + curl * 6, far)
    for k in (-1, 1):
        lift = 1.0 if walk and ph * k > 0 else 0.0
        cel(draw, Ell(cx + k * 8.8, base - 8.8 + sink * 0.5, 4.8, 6.4), far, sh=(0.6, 0.6))
        _spx_paw(draw, cx + k * 10.0, base - 1.9 - lift, 0, far, toes=False, r=2.9)
    chest_y = base - 12.4 + sink
    shapes = [Ell(cx, chest_y, 8.0, 6.4 + 0.4 * b)]
    feet, legs = [], []
    for k in (-1, 1):
        if p.acting and k == s:
            continue
        lift = 1.8 if walk and ph * k < 0 else 0.0
        feet.append((cx + k * 4.3, base - 1.9 - lift))
        legs.append([(cx + k * 4.3, chest_y + 1.4), (cx + k * 4.3, base - 2.9 - lift)])
        shapes.append(Limb(legs[-1], [3.0, 2.8]))
    if p.ready:
        arm = [(cx + s * 4.6, chest_y + 0.6), (cx + s * 9.8, chest_y - 0.6), (cx + s * 12.8, chest_y - 4.6)]
        shapes.append(Limb(arm, [3.0, 2.7, 2.5]))
    elif p.strike:
        arm = [(cx + s * 4.6, chest_y + 1.0), (cx + s * 8.0, chest_y + 1.6), (cx + s * 9.8, chest_y + 2.2)]
        shapes.append(Limb(arm, [3.0, 2.8, 2.8]))
    blob(draw, shapes, SPX, sh=(1.2, 1.0), regions=[(Ell(cx, chest_y - 1.2, 4.6, 5.6), SPX_BELLY)])
    for (fx, fy) in feet:
        _spx_paw(draw, fx, fy)
    for leg in legs:
        x0 = leg[0][0]
        _spx_cuff(draw, (x0, base - 7.4), (x0, base - 5.6), 3.1)
    _spx_collar_front(draw, cx, base - 17.4 + sink, 8.2)
    hx, hy = cx, base - 26.0 - 0.6 * b + sink * 1.1
    _spx_head(draw, r, p, hx, hy, 0, burn)
    if p.ready:
        px, py = arm[-1]
        _spx_cuff(draw, (arm[1][0] - 1.0, arm[1][1] + 0.2), (arm[1][0] + 0.8, arm[1][1] - 0.4), 2.8)
        _sb.glow(draw, px + 1.4, py - 4.4, 5.0, SPX_HEART, 0.8)
        _spx_pad(draw, px, py - 1.0, 0.9)
        _spx_heart(draw, px + 2.2, py - 6.6, 1.8, 0.85)
    elif p.strike:
        px, py = arm[-1]
        _sb.burst(draw, cx + 15.6, base - 15.4, 5.6, SPX_HEART, points=6, rot=12.0, rim=SPX_HEART_RIM, fat=1.4)
        _spx_heart(draw, cx + 15.6, base - 15.4, 3.4)
        _spx_cuff(draw, (arm[1][0] - 1.0, arm[1][1]), (arm[1][0] + 0.8, arm[1][1] + 0.2), 3.0)
        _spx_pad(draw, px + 0.6, py + 1.6, 1.15)


def _spx_back(draw, r, p, cx, base, ph, frame):
    b = p.breath
    t = p.t if p.idle else 0
    walk = p.walking
    sway = [0.0, 1.0, 0.0, -1.0][frame] if walk else 0.0
    curl = (0.0, 1.0, 2.0)[t]
    s = -1                      # her left paw, the screen's left from behind
    if walk:
        # leaving: the headcloth beyond the shoulders, then the rump and the hind legs, the tail nearest
        hx, hy = cx, base - 26.0
        _spx_nemes(draw, hx, hy, r.head_rx, r.head_ry, 0, back=True)
        shapes = [Ell(cx, base - 13.4, 10.4, 7.4), Ell(cx, base - 18.6, 8.0, 4.8)]
        feet = []
        for k in (-1, 1):
            lift = 1.6 if ph * k < 0 else 0.0
            feet.append((cx + k * 6.0, base - 1.9 - lift))
            shapes.append(Limb([(cx + k * 5.6, base - 10.6), (cx + k * 6.0, base - 2.9 - lift)], [3.1, 2.8]))
        blob(draw, shapes, SPX, sh=(1.2, 1.2))
        for (fx, fy) in feet:
            _spx_paw(draw, fx, fy, toes=False)
        cloth = Poly([(cx - 6.4, base - 21.6), (cx + 6.4, base - 21.6), (cx + 8.6, base - 12.6), (cx + 4.0, base - 11.0),
                      (cx - 4.0, base - 11.0), (cx - 8.6, base - 12.6)])
        cel(draw, cloth, SPX_CLOTH, sh=(0.6, 0.9))
        stroke(draw, [(cx + 8.6, base - 12.6), (cx + 4.0, base - 11.0), (cx - 4.0, base - 11.0), (cx - 8.6, base - 12.6)], 1.3, GOLD)
        _spx_sun(draw, cx, base - 16.4, 0.95)
        _spx_cloth(draw, Limb([(hx, hy + 4.6), (hx, hy + 9.6)], [2.2, 1.7]), hx, hy - 10.2, hy + 11.0)
        _spx_tail(draw, [(cx + 0.6, base - 11.4), (cx - 5.6, base - 7.4), (cx - 12.6, base - 7.6 + sway * 0.5),
                         (cx - 16.4 - sway * 0.6, base - 10.6)], -90 - sway * 8)
        return
    sink = 1.4 if p.ready else (-0.8 if p.strike else 0.0)
    hx, hy = cx, base - 28.0 - 0.6 * b + sink
    if p.strike:
        # the charm flies on beyond her, up past the head where it shows, its trail outward
        _sb.comet(draw, cx + s * 16.8, base - 36.0, -90.0 - s * 30.0, 5.0, 2.2, SPX_TRAIL)
        _spx_heart(draw, cx + s * 16.8, base - 36.0, 2.6)
    _spx_nemes(draw, hx, hy, r.head_rx, r.head_ry, 0, back=True)
    # the lifted forepaw shows out past her shoulder
    if p.acting:
        if p.ready:
            arm = [(cx + s * 5.0, base - 14.0 + sink), (cx + s * 10.4, base - 13.0 + sink), (cx + s * 13.0, base - 16.0 + sink)]
        else:
            arm = [(cx + s * 5.0, base - 16.0), (cx + s * 10.6, base - 19.6), (cx + s * 13.2, base - 23.4)]
        cel(draw, Limb(arm, [3.0, 2.7, 2.5]), SPX, sh=(0.8, 0.6))
        _spx_cuff(draw, (arm[1][0] - s * 1.0, arm[1][1] + 0.4), (arm[1][0] + s * 0.8, arm[1][1] - 0.6), 2.8)
        cel(draw, Ell(arm[-1][0], arm[-1][1] - 0.6, 3.0, 2.8), SPX, sh=(0.6, 0.6))
        if p.ready:
            _sb.glow(draw, arm[-1][0] + s * 1.6, arm[-1][1] - 4.2, 4.4, SPX_HEART, 0.8)
            _spx_heart(draw, arm[-1][0] + s * 2.0, arm[-1][1] - 5.6, 1.7, 0.85)
    # her back, sitting: the haunches wide on the ground, the hind paws out past them
    for k in (-1, 1):
        _spx_paw(draw, cx + k * 11.2, base - 1.9, 0, shade(SPX, 0.85), toes=False, r=2.8)
    # one pear of a back, broad where she sits on it: two round haunches side by side were a rump
    shapes = [Ell(cx, base - 14.6 + sink * 0.6, 8.6, 8.8), Ell(cx, base - 6.8, 11.4, 6.6)]
    blob(draw, shapes, SPX, sh=(1.2, 1.2))
    # the saddle-cloth over her flanks, its hem dipping, edged in gold, the winged sun across it
    hem = [(cx + 10.8, base - 10.8), (cx + 5.6, base - 8.6), (cx, base - 8.0), (cx - 5.6, base - 8.6), (cx - 10.8, base - 10.8)]
    cloth = Poly([(cx - 7.2, base - 21.2 + sink * 0.8), (cx + 7.2, base - 21.2 + sink * 0.8)] + hem)
    cel(draw, cloth, SPX_CLOTH, sh=(0.6, 0.9))
    stroke(draw, hem, 1.4, GOLD)
    _spx_sun(draw, cx, base - 14.2 + sink * 0.5, 1.15)
    # the tail round her on the ground, its tip curling up
    _spx_tail(draw, [(cx + 2.0, base - 3.2), (cx + 7.6, base - 1.8), (cx + 14.0, base - 2.4), (cx + 16.8 - curl * 0.4, base - 6.4 - curl * 0.8)],
              -80 - curl * 8)


def draw_sphinx(draw, ox, oy, direction, frame):
    p = _sb.pose()                                  # she lays herself out: every column is her own to draw
    d, back, base, cx, ph = creature_setup(ox, oy, direction, frame)
    r = rig(ox, oy, direction, frame, head=0.9)     # the woman's head: the rig gives its size and its face
    if d:
        _spx_side(draw, r, p, cx, base, d, ph, frame)
    elif back:
        _spx_back(draw, r, p, cx, base, ph, frame)
    else:
        _spx_front(draw, r, p, cx, base, ph, frame)


# ===================================================================
# CYCLOPS (93) -- one enormous eye under a single bushy brow, a stubby
# horn, an underbite with two tusks, a spotted pelt and a big club
# resting on its shoulder
#
# The one-eyed giant as a fantasy MMO's boss: warm peach skin and a belly, a leopard pelt over
# one shoulder, round his waist and down his back with its tail hanging, a great club on his
# shoulder bound in iron with a rune burning in its head, a pauldron of blued iron rimmed in
# bronze on the arm he throws with and a bracer to match, a broad belt with an iron boss. His
# one eye is drawn by hand with a heavy lid and no lash flick (a flick on an eye with no partner
# is a wink), and there is no ear by it in profile (a ring by an eye is a second eye). Standing he
# breathes, his eye looking about and the rune in his club burning up and down. To attack he
# hefts a boulder in his free hand (raised beside his head, or wound back low at his hip in
# profile) ("ready"), and hurls it with a roar, the rock flying as the game flies it, a lumpy
# warm grey stone kicking dust off behind it ("strike").
# ===================================================================

CYC_SKIN = (238, 180, 132)
CYC_PELT = (236, 168, 76)
CYC_SPOT = (138, 84, 44)
CYC_IRIS = (40, 150, 206)
CYC_BROW = (92, 56, 40)
CYC_HORN = (242, 232, 208)
CYC_CLUB = (150, 88, 56)       # a dark red oak: in the peach of his arms' tone, the club in profile was a raised arm
CYC_GRIP = (92, 62, 48)
CYC_IRON = (106, 112, 140)      # his plate: blued iron, a cold step off the warm skin and pelt round it
CYC_TRIM = (240, 202, 120)      # the bronze rim of every plate
CYC_RUNE = (255, 116, 52)       # the rune in his club, the colour of his eye's beam
CYC_RUNE_HOT = (255, 226, 150)
CYC_ROCK = (142, 126, 106)      # the boulder as the game flies it: warm grey, shaded brown, lit pale
CYC_ROCK_DK = (88, 74, 62)
CYC_ROCK_LT = (186, 170, 146)
CYC_DUST = (204, 186, 150)
CYC_ROCK_R = (1.0, 0.84, 0.97, 0.88, 1.02, 0.86, 0.95, 0.9)


def _spots(draw, shape, pts, k=1.0):
    def paint(l):
        for (x, y) in pts:
            Ell(x, y, 1.1 * k, 0.9 * k).draw(l, fill=CYC_SPOT)
    clipped(draw, shape, paint)


def _cyclops_eye(draw, x, y, rx, ry, look):
    """The one great eye: a white nearly filled by a blue iris, two
    catchlights, and a heavy lid sagging over the top of it -- no lash flick,
    which on an eye with no partner reads as a wink."""
    Ell(x, y, rx, ry).draw(draw, fill=EYE_WHITE)
    ix = x + look * rx * 0.22
    cel(draw, Ell(ix, y + ry * 0.12, rx * 0.66, ry * 0.7), CYC_IRIS, sh=None, line=False)
    Ell(ix, y - ry * 0.06, rx * 0.46, ry * 0.42).draw(draw, fill=shade(CYC_IRIS, 2.8))
    Ell(ix + rx * 0.06, y + ry * 0.46, rx * 0.36, ry * 0.18).draw(draw, fill=lit(CYC_IRIS, 1.4))
    Ell(ix - rx * 0.26, y - ry * 0.22, rx * 0.2, ry * 0.2).draw(draw, fill=(255, 255, 255))
    Ell(ix + rx * 0.28, y + ry * 0.3, rx * 0.09, ry * 0.09).draw(draw, fill=(255, 255, 255))
    lid_y = y - ry * 0.34
    lid = Poly(arc_pts(x, y, rx + 0.4, ry + 0.5, 180, 360, 16) + [(x + rx + 0.4, lid_y + 0.6), (x, lid_y + 1.0), (x - rx - 0.4, lid_y + 0.6)])
    cel(draw, lid, CYC_SKIN, sh=None, line=False)
    stroke(draw, [(x - rx - 0.3, lid_y + 0.9), (x, lid_y + 1.2), (x + rx + 0.3, lid_y + 0.9)], 1.0, (90, 48, 44))
    Ell(x, y, rx, ry).draw(draw, fill=None, outline=(90, 48, 44), width=0.8)


def _club(draw, x0, y0, x1, y1, near=True, burn=0.5):
    """His club: a grip widening to a knobbly head, bound in iron below the head, a rune burning
    in it (`burn`, 0 to 1), studs of iron in the knobs."""
    col = CYC_CLUB if near else shade(CYC_CLUB, 0.5)
    ang = math.atan2(y1 - y0, x1 - x0)
    ux, uy = math.cos(ang), math.sin(ang)
    px, py = -uy, ux
    cel(draw, Limb([(x0, y0), (x0 + (x1 - x0) * 0.6, y0 + (y1 - y0) * 0.6), (x1, y1)], [1.2, 2.0, 3.4]), col, sh=(0.6, 0.0))
    # a grip of leather wound round its foot
    g0, g1 = (x0 + (x1 - x0) * 0.06, y0 + (y1 - y0) * 0.06), (x0 + (x1 - x0) * 0.3, y0 + (y1 - y0) * 0.3)
    cel(draw, Limb([g0, g1], [1.7, 1.9], cap=False), CYC_GRIP if near else shade(CYC_GRIP, 0.6), sh=None, lw=0.6)
    head = [Ell(x1, y1, 4.6, 4.6), Ell(x1 + px * 3.3 - ux * 1.6, y1 + py * 3.3 - uy * 1.6, 2.1, 2.1),
            Ell(x1 - px * 3.5 - ux * 0.4, y1 - py * 3.5 - uy * 0.4, 2.0, 2.0), Ell(x1 + ux * 3.1, y1 + uy * 3.1, 2.5, 2.5)]
    blob(draw, head, col, sh=(0.8, 0.8))
    # iron studs in the knobs (a band of iron round its neck was a cuff, and the club a raised fist)
    iron = CYC_IRON if near else shade(CYC_IRON, 0.6)
    for (u, v) in ((3.1 + 2.3, 0.0), (-1.6, 3.3 + 1.9), (-0.4, -3.5 - 1.8)):
        q = (x1 + ux * u + px * v, y1 + uy * u + py * v)
        cel(draw, Poly([(q[0] - px * 0.9, q[1] - py * 0.9), (q[0] + ux * 1.6, q[1] + uy * 1.6) if u > 1 else
                        (q[0] + (px if v > 0 else -px) * 1.6, q[1] + (py if v > 0 else -py) * 1.6), (q[0] + px * 0.9, q[1] + py * 0.9)]),
            iron, sh=None, lw=0.5)
    if near:
        # the rune: a burning glyph in the face of the head, a hot core
        _sb.glow(draw, x1, y1, 3.6 + 1.4 * burn, CYC_RUNE, 0.35 + 0.55 * burn)
        hot = mix(CYC_RUNE, CYC_RUNE_HOT, burn)
        _sb.rune(draw, x1, y1, 1.8, hot, kind=3, width=0.9)
        Ell(x1, y1, 0.5, 0.5).draw(draw, fill=hot)


def _cyc_boulder(draw, x, y, rad, rot=0.0):
    """The boulder as the game flies it: a lumpy rock, shaded on its far side, lit up on its left, a
    crack across it and a glint."""
    pts = [(x + math.cos(math.radians(rot + i * 45)) * rad * CYC_ROCK_R[i], y + math.sin(math.radians(rot + i * 45)) * rad * 0.9 * CYC_ROCK_R[i])
           for i in range(8)]
    rock = Poly(pts)
    cel(draw, rock, CYC_ROCK, sh=(rad * 0.22, rad * 0.24), tone=CYC_ROCK_DK, hi=(rad * 0.3, rad * 0.32), hi_tone=CYC_ROCK_LT,
        line_color=(60, 46, 38), lw=0.9)
    stroke(draw, [(x - rad * 0.1, y - rad * 0.5), (x + rad * 0.12, y - rad * 0.06), (x - rad * 0.05, y + rad * 0.3),
                  (x + rad * 0.28, y + rad * 0.56)], 0.55, CYC_ROCK_DK)
    Ell(x - rad * 0.42, y - rad * 0.4, rad * 0.16, rad * 0.1).draw(draw, fill=(250, 244, 226))


def _cyc_chest(r):
    """His trunk in profile: a giant's barrel chest over a round belly, deeper than the kit's."""
    cx, d = r.cx, r.d
    ln = r.lean * 0.8
    top, bot = r.sh_y - 2.6, r.hip_y + 0.5
    return Poly([(cx - d * 4.6 + ln, top), (cx + d * 3.0 + ln, top), (cx + d * 6.0 + ln, top + 2.6), (cx + d * 6.6 + ln * 0.6, r.waist_y - 2.0),
                 (cx + d * 7.0, r.waist_y + 1.4), (cx + d * 5.6, bot), (cx - d * 4.6, bot), (cx - d * 5.4, r.waist_y + 0.6),
                 (cx - d * 6.0 + ln, top + 4.6), (cx - d * 5.8 + ln, top + 1.6)])


def _cyc_arm(r, draw, side, pts, bracer=False):
    """A giant's bare arm, a leather cuff at the wrist, or a bracer of iron rimmed in bronze."""
    s, e, w, _ = pts
    near = r.near(side)
    aw = 2.2 * 1.3
    cel(draw, Limb([s, e, w], [aw, aw * 0.92, aw * 0.84]), CYC_SKIN if near else shade(CYC_SKIN, 0.6), sh=(0.8, 0.4))
    if bracer:
        a = (e[0] + (w[0] - e[0]) * 0.25, e[1] + (w[1] - e[1]) * 0.25)
        cel(draw, Limb([a, w], [2.9, 2.7]), CYC_IRON if near else shade(CYC_IRON, 0.6), sh=(0.5, 0.3), lw=0.8)
        ln = math.hypot(w[0] - a[0], w[1] - a[1]) or 1.0
        nx, ny = -(w[1] - a[1]) / ln, (w[0] - a[0]) / ln
        stroke(draw, [(w[0] + nx * 2.7, w[1] + ny * 2.7), (w[0] - nx * 2.7, w[1] - ny * 2.7)], 1.0, CYC_TRIM if near else shade(CYC_TRIM, 0.6))
    else:
        cel(draw, Ell(w[0], w[1] + 0.2, aw * 0.95, 1.0), shade(LEATHER, 0.4), sh=None)


def _cyc_hand(r, draw, side, at):
    cel(draw, Ell(at[0], at[1], 2.7, 2.7), CYC_SKIN if r.near(side) else shade(CYC_SKIN, 0.6), sh=(0.6, 0.6))


def _cyc_cape(r, draw, wind):
    """The leopard pelt down his back, seen from behind: ragged along its hem, a paw hanging at each
    corner, spotted, its tail hanging from the middle of the hem and swinging."""
    cx, sy = r.cx, r.sh_y
    w, hw = r.sh_w + 0.6, r.hip_w + 1.8
    hem = r.waist_y + 2.6
    pts = [(cx - w + 1.4, sy - 2.4), (cx + w - 1.4, sy - 2.4), (cx + w + 0.6, sy + 1.4), (cx + hw, hem - 1.0), (cx + hw - 0.6, hem + 3.2),
           (cx + hw - 2.4, hem + 0.6), (cx + 4.6, hem + 1.6), (cx + 2.0, hem + 0.4), (cx, hem + 1.8), (cx - 2.0, hem + 0.4),
           (cx - 4.6, hem + 1.6), (cx - hw + 2.4, hem + 0.6), (cx - hw + 0.6, hem + 3.2), (cx - hw, hem - 1.0), (cx - w - 0.6, sy + 1.4)]
    cape = Poly(pts)
    cel(draw, cape, CYC_PELT, sh=(0.8, 0.8))
    _spots(draw, cape, [(cx + u, sy + v) for (u, v) in ((-5.6, 1.4), (-1.6, 3.6), (2.6, 1.0), (5.8, 4.4), (-4.0, 7.4), (0.8, 8.0),
                                                       (4.6, 9.6), (-7.0, 11.4), (-1.8, 12.4), (7.6, 12.6), (2.4, 13.8))], 1.25)
    tail = bez((cx, hem + 1.2), (cx + wind * 1.6, hem + 5.0), (cx + wind * 3.0 - 0.6, r.base_y - 7.0), 6)
    cel(draw, Limb(tail, [1.5, 1.4, 1.35, 1.3, 1.2, 1.1, 1.0]), CYC_PELT, sh=(0.4, 0.3))
    for t in (2, 4):
        q = tail[t]
        stroke(draw, [(q[0] - 1.2, q[1]), (q[0] + 1.2, q[1] + 0.2)], 0.9, CYC_SPOT)
    Ell(tail[-1][0], tail[-1][1] + 0.4, 1.3, 1.2).draw(draw, fill=CYC_SPOT)


def draw_cyclops(draw, ox, oy, direction, frame):
    r = rig(ox, oy, direction, frame, build=1.32, head=1.04, main=0)     # he poses his own arms
    p, d, cx = r.pose, r.d, r.cx
    t = p.t if p.idle else 0
    # the club on one shoulder, the boulder in the other hand. In profile the club is in the near
    # hand, its grip in front of his chest: carried on the far shoulder, all that showed of it was
    # its head behind his skull and its haft, which read as a raised arm with a fist
    cl_side = _hold_side(r)
    ts = -cl_side
    hx, hy, rx, ry = r.hx, r.head_cy, r.head_rx, r.head_ry
    burn = (0.35, 0.7, 1.0)[t] if p.idle else (1.0 if p.acting else 0.5)
    # the club rests on the shoulder: the grip in a hand at the chest, the
    # knobbly end up behind the shoulder. The arm that carries it does not swing
    # with the walk: the club rode the swinging hand, and in profile its head
    # slid out from behind his skull on one stride and was gone on the other
    ph, r.ph = r.ph, 0.0
    c_pts = arm_pts(r, cl_side, 0.2, 5.4)
    r.ph = ph
    h = c_pts[3]
    if d:
        # back over the shoulder far enough that all of its head is clear of
        # his: three units of it peeping round the skull were a second ear
        top = (h[0] - d * 17.0, h[1] - 13.4)
    else:
        top = (h[0] + cl_side * 5.2, h[1] - 20.6)
    # the throwing hand, and the boulder in it or flying, by pose
    rock, rock_r, fly = None, 4.6, None
    if p.ready:
        if d:
            # wound back low behind his hip, where it is clear of him and of the club
            at = (cx - d * 8.6, r.waist_y + 0.6)
            rock = (cx - d * 11.6, r.waist_y - 1.6)
        else:
            at = (cx + ts * (r.sh_w + 5.2), r.sh_y - 4.6)
            rock = (cx + ts * (r.sh_w + 7.6), r.sh_y - 9.6)
    elif p.strike:
        if d:
            at = (cx + d * 10.4, r.sh_y + 2.4)
            fly = (cx + d * 20.0, r.sh_y + 0.8)
        elif r.back:
            at = (cx + ts * (r.sh_w + 4.4), r.sh_y - 6.4)
            fly = (cx + ts * 16.4, r.sh_y - 16.6)
        else:
            at = (cx + ts * (r.sh_w + 1.4), r.sh_y + 6.6)
            fly = (cx + ts * 17.8, r.sh_y - 0.6)
    else:
        at = arm_pts(r, ts)[3]
    t_pts = _sb.arm_to(r, ts, at[0], at[1], 1.6 if d else 1.45)
    at = t_pts[3]

    def boulder():
        if rock is not None:
            _cyc_boulder(draw, rock[0], rock[1], rock_r, 10.0)
            _cyc_hand(r, draw, ts, at)

    def hurled():
        if fly is None:
            return
        dust = (CYC_ROCK_DK, CYC_DUST, (238, 228, 206))
        if d:
            # flying on along his aim, dust streaming off it, a gap from the hand
            _sb.comet(draw, fly[0], fly[1], 0.0 if d > 0 else 180.0, 7.0, 2.8, dust, strength=0.7)
            _cyc_boulder(draw, fly[0], fly[1], 4.3, 30.0)
        elif r.back:
            _sb.comet(draw, fly[0], fly[1], -90.0 - ts * 25.0, 4.0, 2.0, dust, strength=0.7)
            _cyc_boulder(draw, fly[0], fly[1], 3.4, 30.0)
        else:
            # at the camera: big, off to his side, the dust of the throw puffing off its back
            for (u, v, k) in ((-ts * 4.6, -3.6, 2.6), (ts * 1.4, -5.4, 2.2), (-ts * 5.6, 1.0, 2.0)):
                _sb.puff(draw, fly[0] + u, fly[1] + v, k, CYC_DUST, 0.8, drift=-ts * 0.6)
            _cyc_boulder(draw, fly[0], fly[1], 5.2, 20.0)

    # --- behind the body ---
    if r.front:
        _club(draw, h[0] - cl_side * 0.4, h[1] + 2.4, top[0], top[1], burn=burn)
    if d:
        # the throwing arm is the far one: behind him, its hand and the rock out past his back or his chest
        _cyc_arm(r, draw, ts, t_pts, bracer=True)
        if p.ready:
            boulder()
        else:
            _cyc_hand(r, draw, ts, at)
    if r.back and p.strike:
        hurled()
    # --- legs and body ---
    rig_legs(r, draw, CYC_SKIN, CYC_SKIN, bare=True, width=1.12)
    if d:
        chest = _cyc_chest(r)
        cel(draw, chest, CYC_SKIN, sh=(1.5, 0.9), regions=[(Ell(cx + d * 4.0, r.waist_y - 0.2, 3.6, 4.2), lit(CYC_SKIN, 0.5))])
        stroke(draw, [(cx + d * 5.0, r.waist_y + 0.8), (cx + d * 5.8, r.waist_y + 0.6)], 0.5, shade(CYC_SKIN, 1.6))
    else:
        rig_torso(r, draw, CYC_SKIN)
        if not r.back:
            # a round belly
            cel(draw, Ell(cx, r.waist_y - 0.6, 5.6, 4.6), lit(CYC_SKIN, 0.5), sh=None, line=False)
            stroke(draw, [(cx - 0.6, r.waist_y + 0.6), (cx + 0.6, r.waist_y + 0.6)], 0.5, shade(CYC_SKIN, 1.6))
    # the pelt: over one shoulder and round the waist, spotted like a leopard
    if d:
        sash = Poly([(cx - d * 3.6, r.sh_y - 2.6), (cx + d * 1.6, r.sh_y - 2.6), (cx + d * 6.4, r.waist_y - 1.2), (cx + d * 6.6, r.waist_y + 1.4),
                     (cx - d * 5.0, r.waist_y + 1.0)])
    else:
        s = -cl_side                             # his right shoulder, from in front and from behind
        sash = Poly([(cx + s * (r.sh_w - 0.6), r.sh_y - 2.6), (cx + s * (r.sh_w - 4.6), r.sh_y - 2.8), (cx - s * 4.6, r.waist_y - 0.6),
                     (cx - s * (r.hip_w + 0.6), r.waist_y + 0.4), (cx - s * (r.hip_w + 0.2), r.waist_y + 2.0), (cx + s * (r.hip_w - 0.6), r.waist_y + 0.6),
                     (cx + s * (r.sh_w + 0.6), r.sh_y + 1.6)])
    cel(draw, sash, CYC_PELT, sh=(0.8, 0.6))
    _spots(draw, sash, [(cx + u, r.sh_y + v) for (u, v) in ((-5.0, 0.6), (-2.0, 3.2), (1.4, 5.6), (4.6, 2.4), (-3.6, 6.4), (2.6, 0.0))], 1.2)
    hem = r.hip_y + 3.4
    if d:
        kilt = Poly([(cx - 5.6, r.waist_y + 0.8), (cx + 6.2, r.waist_y + 0.8), (cx + 6.8, hem - 0.6), (cx + 3.4, hem + 0.6), (cx + 0.6, hem - 0.8),
                     (cx - 2.4, hem + 0.6), (cx - 6.4, hem - 0.4)])
        kilt = Poly([(cx + d * (x - cx), y) for (x, y) in kilt.pts])
    else:
        kilt = Poly([(cx - r.hip_w - 0.6, r.waist_y + 0.8), (cx + r.hip_w + 0.6, r.waist_y + 0.8), (cx + r.hip_w + 1.6, hem - 0.6),
                     (cx + 5.0, hem + 0.8), (cx + 2.0, hem - 0.6), (cx - 0.8, hem + 1.0), (cx - 3.8, hem - 0.4), (cx - 6.6, hem + 0.8),
                     (cx - r.hip_w - 1.6, hem - 0.4)])
    cel(draw, kilt, CYC_PELT, sh=(1.0, 0.6))
    _spots(draw, kilt, [(cx + u, r.waist_y + v) for (u, v) in ((-6.0, 3.0), (-2.4, 5.6), (1.2, 3.0), (4.8, 5.4), (7.4, 2.4))], 1.2)
    # a broad belt, an iron boss in it
    bw = r.hip_w + 0.8
    belt = Poly([(cx - bw, r.waist_y - 0.4), (cx + bw, r.waist_y - 0.4), (cx + bw, r.waist_y + 2.0), (cx - bw, r.waist_y + 2.0)]) if not d else \
        Poly([(cx - d * 5.6, r.waist_y - 0.4), (cx + d * 6.8, r.waist_y - 0.8), (cx + d * 7.0, r.waist_y + 1.8), (cx - d * 5.6, r.waist_y + 2.0)])
    cel(draw, belt, (110, 72, 52), sh=(0.0, 0.6), lw=0.8)
    if not r.back:
        bx = cx + d * 4.6
        cel(draw, Ell(bx, r.waist_y + 0.8, 2.3, 2.0), CYC_IRON, sh=(0.4, 0.4), hi=(0.4, 0.4), lw=0.7)
        Ell(bx, r.waist_y + 0.8, 0.8, 0.7).draw(draw, fill=CYC_TRIM)
    if r.back:
        _cyc_cape(r, draw, r.wind)
    # --- arms: the club's, the club in it, and head-on and from behind the throwing arm and its plate ---
    _cyc_arm(r, draw, cl_side, c_pts)
    if d:
        _club(draw, h[0] + d * 0.2, h[1] + 2.4, top[0], top[1], burn=burn)
    else:
        _cyc_arm(r, draw, ts, t_pts, bracer=True)
        if rock is None and not (r.front and p.strike):
            _cyc_hand(r, draw, ts, at)
        _sb.pauldron(r, draw, ts, CYC_IRON, trim=CYC_TRIM, size=1.15, spike=CYC_HORN)
    # --- head: big ears, the skull, a stubby horn, the one eye ---
    if not d:
        for s in (-1, 1):
            cel(draw, Ell(hx + s * (rx + 0.4), hy + 1.6, 3.0, 3.8), CYC_SKIN, sh=(0.5, 0.5))
            if not r.back:
                Ell(hx + s * (rx + 0.6), hy + 1.8, 1.4, 2.2).draw(draw, fill=shade(CYC_SKIN, 1.2))
    head_skull(r, draw, CYC_SKIN, ears=False)
    if d:
        # the ear well back from the eye, a C and not a ring: a round one beside it reads as a
        # second eye, which a cyclops cannot have
        ex_ = hx - d * 7.4
        cel(draw, Ell(ex_, hy + 2.2, 2.4, 3.3), CYC_SKIN, sh=(0.4, 0.4))
        stroke(draw, [(ex_ + d * 0.6, hy + 0.4), (ex_ - d * 0.8, hy + 1.6), (ex_ - d * 0.6, hy + 3.8)], 0.7, shade(CYC_SKIN, 1.4))
    hb = (hx - d * 1.4, hy - ry + 1.6)
    horn = Limb([(hb[0], hb[1] + 1.6), (hb[0] - d * 0.6, hb[1] - 2.4), (hb[0] - d * 2.2 + 0.4, hb[1] - 5.4)], [2.6, 1.8, 0.4])
    cel(draw, horn, CYC_HORN, sh=(0.4, 0.4))
    stroke(draw, [(hb[0] - 1.6, hb[1] - 0.4), (hb[0] + 1.6, hb[1] - 0.8)], 0.45, shade(CYC_HORN, 1.4))
    if not r.back:
        # the one great eye, under a single bushy brow: it looks about standing
        ex = hx + d * 4.2
        ey = hy + 0.4
        w = 10.6 if not d else 7.0
        look = float(d) if d else (0.0, -0.7, 0.7)[t]
        _cyclops_eye(draw, ex, ey, w / 2.0, 5.4, look)
        # one bushy brow, knitted down in the middle, further in a fight
        bw = w * 0.6
        knit = 1.4 if p.acting else 0.0
        cel(draw, Limb([(ex - bw - 1.2, ey - 7.6), (ex - bw * 0.4, ey - 7.4 + knit * 0.4), (ex, ey - 6.2 + knit), (ex + bw * 0.4, ey - 7.4 + knit * 0.4),
                        (ex + bw + 1.2, ey - 7.6)], [1.1, 1.5, 1.4, 1.5, 1.1]), CYC_BROW, sh=None, lw=0.6)
        for s in ((-1, 1) if not d else (-d,)):
            Ell(hx + s * 8.2 + d * 1.6, hy + 5.6, 2.0, 1.0).draw(draw, fill=mix(CYC_SKIN, (255, 110, 110), 0.4))
        # an underbite, two tusks up out of it; a roar as he throws
        mx, my = hx + d * 5.2, hy + 7.8
        mw = 5.0 if not d else 3.2
        gape = 2.0 if p.strike else 0.0
        Poly([(mx - mw, my - 0.4)] + bez((mx - mw * 0.4, my + 1.0 + gape), (mx, my + 1.2 + gape), (mx + mw, my - 0.4), 3)[1:] +
             [(mx + mw * 0.8, my + 1.4 + gape), (mx, my + 2.2 + gape), (mx - mw * 0.8, my + 1.4 + gape)]).draw(draw, fill=(130, 54, 52))
        for s in ((-1, 1) if not d else (d,)):
            tx = mx + s * mw * 0.66 if not d else mx + d * mw * 0.5
            cel(draw, Poly([(tx - 1.1, my + 1.4 + gape), (tx + 1.1, my + 1.4 + gape), (tx + s * 0.4, my - 2.2 + gape * 0.5)]), TOOTH, sh=None, lw=0.55)
    if r.back:
        # he is bald, and the back of his head was a blank ball: the nape, a step darker where
        # the skull overhangs the neck. A tone, not lines: two creases there were a mouth
        nape = [(hx - 8.4, hy + ry + 1), (hx - 6.4, hy + 8.0), (hx - 3.4, hy + 6.4), (hx + 3.4, hy + 6.4), (hx + 6.4, hy + 8.0), (hx + 8.4, hy + ry + 1)]
        clipped(draw, Ell(hx, hy, rx - 0.7, ry - 0.7), lambda l: Poly(nape).draw(l, fill=shade(CYC_SKIN, 1.0)))
        _club(draw, h[0] - cl_side * 0.4, h[1] + 2.4, top[0], top[1], burn=burn)
        _cyc_hand(r, draw, cl_side, h)
        boulder()
    else:
        _cyc_hand(r, draw, cl_side, h)
        if r.front:
            boulder()
            if p.strike:
                _cyc_hand(r, draw, ts, at)
        hurled()


# ===================================================================
# HARPY (94) -- wild feathered hair and a crest, wings for arms, a tail
# of feathers, a bird's legs; she never quite lands
#
# The storm's screamer as a fantasy MMO's boss: wings of violet for arms, deep violet flight
# feathers tipped in pale lilac, a gold cuff and a gold hook of a claw at each wrist; a mane of
# crimson hair (a third hue: violet hair over violet wings was one ball) under a crest of three
# violet feathers, a bodice of plum feathers under a harness of leather straps crossed on a gold
# medallion with a magenta stone that burns, a skirt of feathers, a fan of tail feathers, a bird's
# gold legs with dark talons hanging under her. She hovers, never quite landing. Standing, her
# wings beat slowly, she rises and sinks with them and the stone burns up and down. To attack she
# throws her wings up and back and draws breath ("ready"), and screams, her wings beaten down:
# what flies is the game's own screech, a volley of her razor feathers point first, the magenta
# wake of a sound torn off behind them ("strike").
# ===================================================================

HARPY = (156, 84, 178)
HARPY_DK = (108, 56, 136)      # the bodice, a step darker: the wings are not its sleeves
HARPY_TIP = (238, 180, 240)
HARPY_SKIN = (250, 222, 214)
HARPY_TALON = (250, 196, 70)
HARPY_CLAW = (70, 48, 80)
HARPY_FLIGHT = (118, 62, 152)   # the long feathers, a step under the coverts
HARPY_HAIR = (200, 46, 76)      # crimson
HARPY_STRAP = (96, 58, 52)
HARPY_STONE = (255, 70, 196)    # the stone in her medallion, the screech's own magenta
HARPY_SCREECH = (250, 92, 224)  # the wake of the screech, on a rim of the deepest plum, which holds on snow
HARPY_SCREECH_RIM = (60, 12, 64)
HARPY_STYLE = dict(vol=2.4, fringe=((-0.76, 4.0), (-0.34, 5.0), (0.08, 4.0), (0.5, 5.0), (0.86, 3.6)),
                   sweep=0.4, side=6.0, back=8.6, spikes=(8, 4.0), lock=3.6)
# in profile the fringe stays up off her eye: the kit's falls across it
HARPY_STYLE_SIDE = dict(vol=2.4, fringe=((-0.76, 1.8), (-0.34, 2.6), (0.08, 2.0), (0.5, 2.4), (0.86, 1.6)),
                        sweep=0.4, side=6.0, back=8.6, spikes=(8, 4.0), lock=3.6)

# Her wing, as (out from the shoulder, up) for the wing on one side: folded (its long feathers hanging,
# its wrist out at the cheek) and open; drawn between the two by how far it is spread. Out of the
# Valkyrie's (generate_medieval.py), which a winged character starts from.
HPY_FOLDED = ((0.0, 2.0), (6.4, 9.6), (13.2, 13.4),
              (16.8, 6.6), (17.8, -2.0), (16.6, -10.4), (13.4, -16.6), (8.6, -19.4),
              (3.4, -10.0), (0.0, -5.0))
HPY_NOTCH = (0.04, 0.06, 0.13, 0.19)
HPY_OPEN = ((0.0, 2.0), (7.0, 9.6), (13.6, 13.6),
            (20.6, 15.4), (21.4, 8.6), (20.6, 1.8), (17.0, -4.4), (11.6, -8.4),
            (4.4, -6.0), (0.0, -5.0))


def _hpy_wing(draw, x, y, s, spread=0.0, beat=0.0, k=1.0, far=False):
    """One of her wings from its root at her shoulder (x, y), out to side `s`: `spread` 0 folded to 1
    thrown open, `beat` turning it about its root (below nought raised, above it brought down). Deep
    violet flight feathers with pale tips, the coverts over them in violet, a gold cuff at the wrist
    and the gold hook of a claw off it."""
    a = math.radians(beat * 20.0)
    ca, sa = math.cos(a), math.sin(a)

    def at(u, v):
        u, v = u * k, v * k
        return (x + s * (u * ca + v * sa), y - (v * ca - u * sa))

    pts = [(f[0] + (o[0] - f[0]) * spread, f[1] + (o[1] - f[1]) * spread) for (f, o) in zip(HPY_FOLDED, HPY_OPEN)]
    root, elbow, wrist, tips, inner, foot = pts[0], pts[1], pts[2], pts[3:8], pts[8], pts[9]
    mid = ((wrist[0] + inner[0]) / 2.0, (wrist[1] + inner[1]) / 2.0)
    outline, notches = [root, elbow, wrist], []
    for i, t in enumerate(tips):
        outline.append(t)
        if i < len(tips) - 1:
            n = tips[i + 1]
            w = HPY_NOTCH[i] + (0.2 - HPY_NOTCH[i]) * spread
            notch = ((t[0] + n[0]) / 2.0 * (1.0 - w) + mid[0] * w, (t[1] + n[1]) / 2.0 * (1.0 - w) + mid[1] * w)
            outline.append(notch)
            notches.append(notch)
    outline += [inner, foot]

    def tone(c):
        return shade(c, 0.7) if far else c
    # the pale band along the feathers' tips: the trailing edge, and the same pulled toward the middle
    edge = outline[3:-2]
    band = edge + [(q[0] * 0.62 + mid[0] * 0.38, q[1] * 0.62 + mid[1] * 0.38) for q in reversed(edge)]
    cel(draw, Poly([at(*q) for q in outline]), tone(HARPY_FLIGHT), sh=(1.2, 1.2), regions=[(Poly([at(*q) for q in band]), tone(HARPY_TIP))])
    line = ink(HARPY_FLIGHT)
    for n in notches:
        stroke(draw, [at(*n), at(n[0] * 0.45 + mid[0] * 0.55, n[1] * 0.45 + mid[1] * 0.55)], 0.5, line)
    # the coverts: the wing's own shape again, smaller, along its leading edge
    hub = (root[0] * 0.4 + wrist[0] * 0.6, root[1] * 0.4 + wrist[1] * 0.6)
    cov = [root, elbow, wrist] + [(hub[0] + (q[0] - hub[0]) * 0.52, hub[1] + (q[1] - hub[1]) * 0.52) for q in outline[3:-2]] + \
        [(inner[0] * 0.7 + foot[0] * 0.3, inner[1] * 0.6 + root[1] * 0.4), (foot[0], (foot[1] + root[1]) / 2.0)]
    cel(draw, Poly([at(*q) for q in cov]), tone(HARPY), sh=(0.8, 0.8), lw=0.7)
    # the cuff at the wrist, and her claw hooking off it
    wx, wy = at(*wrist)
    ex, ey = at(*elbow)
    ln = math.hypot(wx - ex, wy - ey) or 1.0
    ux, uy = (wx - ex) / ln, (wy - ey) / ln
    c0 = (wx - ux * 2.6, wy - uy * 2.6)
    cel(draw, Limb([c0, (wx - ux * 0.6, wy - uy * 0.6)], [1.8, 1.8], cap=False), tone(GOLD), sh=None, lw=0.6)
    hook = [(wx - uy * 0.9 * s, wy + ux * 0.9 * s), (wx + ux * 2.6, wy + uy * 2.6), (wx + ux * 1.6 + uy * 1.4 * s, wy + uy * 1.6 - ux * 1.4 * s)]
    cel(draw, Poly(hook), tone(HARPY_TALON), sh=None, lw=0.6)


def _hpy_leg(draw, x, hip, foot_y, d, near, lift=0.0, clutch=0.0):
    """A bird's leg: a feathered thigh, a bare gold shank, three toes with dark claws (in profile, two
    forward and one back); `clutch` curls them, as she screams."""
    col = HARPY_TALON if near else shade(HARPY_TALON, 0.6)
    fy = foot_y - 2.0 - lift
    cel(draw, Limb([(x, hip), (x + (d * 1.2 if d else 0.0), (hip + fy) / 2.0 + 0.6), (x, fy)], [1.5, 1.2, 1.2], cap=False), col, sh=(0.4, 0.0), lw=0.7)
    toes = ((-2.2, 1.0), (0.0, 1.4), (2.2, 1.0)) if not d else ((d * 3.2, 0.9), (d * 1.8, 1.4), (-d * 1.8, 1.0))
    for (tx, ty) in toes:
        tx, ty = tx * (1.0 - 0.35 * clutch), ty + 0.6 * clutch
        cel(draw, Limb([(x, fy), (x + tx, fy + ty)], [1.0, 0.8]), col, sh=None, lw=0.6)
        k = (1 if tx > 0 else -1) if abs(tx) > 0.1 else 0
        Poly([(x + tx - 0.6, fy + ty - 0.2), (x + tx + 0.6, fy + ty - 0.2), (x + tx + k * 0.7, fy + ty + 1.0)]).draw(draw, fill=HARPY_CLAW)


def _hpy_tail(draw, x, y, ang, spread, sway=0.0):
    """A fan of three tail feathers from (x, y) along `ang`, pale at the tips."""
    feathers, tips = [], []
    for k in (-1, 0, 1):
        a = math.radians(ang + k * spread + sway * 4.0)
        ln = 10.4 if k == 0 else 8.8
        mid = (x + math.cos(a) * ln * 0.55, y + math.sin(a) * ln * 0.55)
        end = (x + math.cos(a) * ln, y + math.sin(a) * ln)
        feathers.append(Limb([(x, y), mid, end], [1.2, 2.3, 0.7]))
        tips.append(Ell(end[0] - math.cos(a) * 1.4, end[1] - math.sin(a) * 1.4, 2.6, 2.6))
    blob(draw, feathers, HARPY_FLIGHT, sh=(0.6, 0.6), regions=[(t, HARPY_TIP) for t in tips])


def _hpy_feather(draw, x, y, ang, ln=7.0, w=1.9):
    """One of her razor feathers in flight, point first at (x, y) along `ang`: violet, its point pale."""
    pts = xform([(0.0, 0.0), (-ln * 0.3, -w), (-ln * 0.8, -w * 0.7), (-ln, 0.0), (-ln * 0.8, w * 0.7), (-ln * 0.3, w)], x, y, ang)
    cel(draw, Poly(pts), HARPY, sh=None, lw=0.6, regions=[(Poly(xform([(0.4, 0.0), (-ln * 0.3, -w - 0.4), (-ln * 0.3, w + 0.4)], x, y, ang)), HARPY_TIP)])
    stroke(draw, xform([(-ln * 0.15, 0.0), (-ln - 1.2, 0.0)], x, y, ang), 0.45, ink(HARPY))


def _hpy_wake(draw, x, y, ang, back=11.0, open_=5.0, kinks=4):
    """The screech torn off behind a feather: two jagged magenta lines opening back from (x, y) along
    `ang`, on rims of plum."""
    a = math.radians(ang)
    for side in (-1, 1):
        pts = []
        for i in range(kinks + 1):
            t = i / float(kinks)
            jag = 0.0 if i == 0 else (1.0 if i % 2 else -1.0) * 0.9
            u, v = -back * t, side * (open_ * t + jag)
            pts.append((x + u * math.cos(a) - v * math.sin(a), y + u * math.sin(a) + v * math.cos(a)))
        layer = draw.sub()
        Poly(_sb.limb_pts(pts, [1.5 - 0.8 * i / kinks for i in range(kinks + 1)])).draw(layer, fill=HARPY_SCREECH_RIM + (210,))
        Poly(_sb.limb_pts(pts, [0.9 - 0.5 * i / kinks for i in range(kinks + 1)])).draw(layer, fill=HARPY_SCREECH + (245,))
        draw.merge(layer)


def _hpy_volley(draw, x, y, ang, k=1.0):
    """The screech as the game flies it: three razor feathers point first, the lead at (x, y) and two
    splayed behind it, the wake of the sound opening back off them."""
    a = math.radians(ang)
    fx, fy = math.cos(a), math.sin(a)
    px, py = -fy, fx
    _hpy_wake(draw, x - fx * 4.4 * k, y - fy * 4.4 * k, ang, 6.4 * k, 4.6 * k, kinks=3)
    for (u, v, ln) in ((-3.6, -3.4, 5.6), (-3.6, 3.4, 5.6), (0.0, 0.0, 6.8)):
        _hpy_feather(draw, x + (fx * u + px * v) * k, y + (fy * u + py * v) * k, ang, ln * k, 1.7 * k)


def _hpy_harness(r, draw, glow_k):
    """Leather straps from her shoulders crossed on a gold medallion with its stone burning (`glow_k`, 0 to 1);
    behind, crossed on her back on a plain gold ring."""
    cx, sy, wy, d = r.cx, r.sh_y, r.waist_y, r.d
    shape = _sb.torso_shape(r)
    if d:
        strap = [(cx - d * 3.2, sy - 2.0), (cx + d * 4.4, wy + 0.4)]
        clipped(draw, shape, lambda l: stroke(l, strap, 1.6, HARPY_STRAP))
        mx, my = cx + d * 2.4, sy + 2.8
        _sb.glow(draw, mx + d * 0.6, my, 2.4 + 1.4 * glow_k, HARPY_STONE, 0.3 + 0.6 * glow_k)
        cel(draw, Ell(mx, my, 1.4, 1.8), GOLD, sh=(0.3, 0.3), lw=0.6)
        Ell(mx + d * 0.2, my, 0.7, 1.0).draw(draw, fill=mix(HARPY_STONE, (255, 230, 250), 0.45 * glow_k))
        return
    for k in (-1, 1):
        strap = [(cx + k * (r.sh_w - 1.4), sy - 2.2), (cx - k * (r.hip_w - 1.2), wy + 1.0)]
        clipped(draw, shape, lambda l, strap=strap: stroke(l, strap, 1.6, HARPY_STRAP))
    my = sy + 3.0
    if r.back:
        layer = draw.sub()
        Ell(cx, my, 1.5, 1.5).draw(layer, fill=None, outline=GOLD, width=0.9)
        draw.merge(layer)
        return
    _sb.glow(draw, cx, my, 3.0 + 1.8 * glow_k, HARPY_STONE, 0.35 + 0.6 * glow_k)
    cel(draw, Ell(cx, my, 2.3, 2.3), GOLD, sh=(0.4, 0.4), hi=(0.4, 0.4), lw=0.6)
    Ell(cx, my + 0.1, 1.1, 1.3).draw(draw, fill=mix(HARPY_STONE, (255, 230, 250), 0.45 * glow_k))


def _hpy_crest(r, draw, sway):
    """A crest of three long violet feathers off the crown, pale at the tips, swaying."""
    hx, hy, ry, d = r.hx, r.head_cy, r.head_ry, r.d
    bx, by = hx - d * 2.0, hy - ry + 1.0
    crest = (-116, -90, -64) if not d else ((-128, -106, -84) if d > 0 else (-52, -74, -96))
    for i, a in enumerate(crest):
        ang = math.radians(a + sway * 4.0)
        ln = 10.6 if i == 1 else 9.0
        mid = (bx + math.cos(ang) * ln * 0.5, by + math.sin(ang) * ln * 0.5)
        end = (bx + math.cos(ang) * ln, by + math.sin(ang) * ln)
        cel(draw, Limb([(bx, by), mid, end], [1.2, 2.0, 0.4]), HARPY, sh=None, regions=[(Ell(end[0], end[1], 4.2, 4.2), HARPY_TIP)])


def draw_harpy(draw, ox, oy, direction, frame):
    p = _sb.pose()
    walk = p.kind == "walk"
    b = p.breath
    t = p.t if p.idle else 0
    # she never quite lands: hovering, she rises and sinks with her wings' beat
    if walk:
        bob = (-2.2, -3.6, -2.6, -3.6)[frame]
    elif p.ready:
        bob = -3.4
    elif p.strike:
        bob = -1.8
    else:
        bob = -2.2 - 1.0 * b
    r = rig(ox, oy, direction, frame, build=0.9, bob=bob, step=0, main=0)
    d, cx = r.d, r.cx
    hx, hy, ry = r.hx, r.head_cy, r.head_ry
    sy = r.sh_y + 0.2
    sway = [0.0, 1.0, 0.0, -1.0][frame] if walk else (r.wind * 0.8)
    glow_k = (0.3, 0.65, 1.0)[t] if p.idle else (1.0 if p.acting else 0.45)
    # her wings: half open and beating as she hovers; thrown up and back to scream, and beaten down in it
    if p.ready:
        spread, beat = 1.0, -1.2
    elif p.strike:
        spread, beat = 1.0, 1.7
    elif p.idle:
        spread, beat = 0.8, (0.3, 0.05, -0.2)[t]
    else:
        spread, beat = (0.8, 0.95, 0.66, 0.95)[frame], (0.3, -0.7, 1.0, -0.7)[frame]

    def wings(sides):
        for s in sides:
            if d:
                # in profile they reach back off her: raised as high as head-on, they were behind her head
                near = s == d
                _hpy_wing(draw, cx - d * (2.6 if near else 1.0), sy + (0.6 if near else -0.6), -d, spread, beat + 0.9,
                          k=0.92 if near else 0.86, far=not near)
            else:
                _hpy_wing(draw, cx + s * 3.2, sy + 0.6, s, spread, beat, k=0.88 if p.strike else 0.94)

    # --- the screech beyond her, from behind ---
    if r.back and p.strike:
        # one volley, off to a side: one either side of her head was a pair of horns
        _hpy_volley(draw, cx + 16.6, hy - 4.0, -90.0 - 22.0, 0.85)
    # --- behind her ---
    if d:
        wings((-d,))
        _hpy_tail(draw, cx - d * 3.0, r.hip_y - 0.6, 90 + d * 52, 16, sway)
    elif not r.back:
        wings((-1, 1))
    rig_hair(r, draw, HARPY_HAIR, HARPY_STYLE_SIDE if d else HARPY_STYLE, layer="back")
    # a bird's legs, dangling: she tucks one, then the other, as she beats; clutched as she screams
    for i, s in enumerate((-1, 1) if not d else (-d, d)):
        near = not d or s == d
        lx = cx + s * 3.1 if not d else cx + s * 1.5
        lift = 1.3 if walk and ((frame == 1 and i == 0) or (frame == 3 and i == 1)) else (1.0 if p.ready and i == 0 else 0.0)
        _hpy_leg(draw, lx, r.hip_y + 1.0, r.base_y, d, near, lift, clutch=1.0 if p.acting else 0.0)
    rig_torso(r, draw, HARPY_DK)
    _hpy_harness(r, draw, glow_k)
    # a skirt of feathers, pale at the tips
    skirt = [(cx - r.hip_w - 0.4, r.waist_y + 0.6), (cx + r.hip_w + 0.4, r.waist_y + 0.6)]
    n = 5
    for i in range(n + 1):
        tt = i / float(n)
        skirt.append((cx + r.hip_w + 2.0 - (2 * r.hip_w + 4.0) * tt + sway * 0.4, r.hip_y + (4.4 if i % 2 == 0 else 1.6)))
    cel(draw, Poly(skirt), HARPY, sh=(0.8, 0.6), regions=[(Poly([(cx - 20, r.hip_y + 1.0), (cx + 20, r.hip_y + 1.0), (cx + 20, r.hip_y + 6),
                                                                  (cx - 20, r.hip_y + 6)]), HARPY_TIP)])
    rig_belt(r, draw, HARPY_STRAP, buckle=GOLD)
    if r.back:
        _hpy_tail(draw, cx, r.waist_y + 1.0, 90, 24, sway)
        wings((-1, 1))
    if d:
        wings((d,))
    # --- head ---
    head_skull(r, draw, HARPY_SKIN, ears=False)
    if not r.back:
        mood = "sharp"
        mouth = "open" if p.strike else ("set" if p.ready else "fangs")
        head_face(r, draw, HARPY_SKIN, iris=(230, 60, 120), mood=mood, mouth=None, blush=False, brows=True,
                  brow_color=shade(HARPY_HAIR, 1.2), tilt=0.8 if p.acting else 0.4)
        e1, e2, ey, mx, my = face_anchor(r)
        if p.strike:
            # the scream: a mouth thrown wide, a tongue in it
            w_, h_ = (1.4, 2.0) if d else (2.0, 2.4)
            Ell(mx, my + 0.8, w_, h_).draw(draw, fill=(120, 26, 52))
            Ell(mx, my + 0.8 + h_ * 0.45, w_ * 0.7, h_ * 0.42).draw(draw, fill=(236, 110, 130))
            for s in ((-1, 1) if not d else (d,)):
                Poly([(mx + s * w_ * 0.5 - 0.4, my - 1.0), (mx + s * w_ * 0.5 + 0.4, my - 1.0), (mx + s * w_ * 0.5, my + 0.4)]).draw(draw, fill=(255, 255, 255))
        else:
            ms_mouth(draw, mx, my, mouth, HARPY_SKIN, 0.8 if d else 1.0)
    rig_hair(r, draw, HARPY_HAIR, HARPY_STYLE_SIDE if d else HARPY_STYLE, skin=HARPY_SKIN)
    _hpy_crest(r, draw, sway if walk else (-1.0 if p.ready else (1.4 if p.strike else 0.5 * t)))
    # --- the screech ---
    if p.strike and not r.back:
        if d:
            _hpy_volley(draw, cx + d * 19.6, r.sh_y + 0.4, 0.0 if d > 0 else 180.0, 1.15)
        else:
            # at the camera: a flash of it low before her, the feathers splaying out of it toward us
            _sb.burst(draw, cx, r.waist_y + 1.0, 6.4, HARPY_SCREECH, points=6, rot=0.0, rim=HARPY_SCREECH_RIM, fat=1.5)
            for (u, v, a) in ((-7.6, 2.6, 128.0), (7.6, 2.6, 52.0), (0.0, 6.4, 90.0)):
                _hpy_feather(draw, cx + u, r.waist_y + 1.0 + v, a, 5.6, 1.9)


# ===================================================================
# GRIFFIN (95) -- an eagle's head, breast, talons and great raised
# wings on a lion's body, hind legs and tufted tail
#
# The king of the beasts and of the birds as a fantasy MMO's boss: a gold eagle-lion (a pale gold
# head, a tawny lion's body, a cream breast, brown wings tipped in teal: three areas, not the
# yellow chick it was once), a torc of teal enamel and gold round its neck with a stone in it that burns, gold
# cuffs round its eagle's shanks. It lays itself out (`pose()`), and stands apart from the birds
# (the Raptor rakes with its talons off the ground, the Hawk stoops) as a beast on four legs:
# standing, it breathes, its wings stirring, its tail's tip swinging and the stone burning up and
# down. To attack it rears, its wings thrown up and open, a foretalon lifted ("ready"), then
# lunges and rakes the talon out along its aim with a scream, the claw marks it leaves in the
# air the gold of its kick as the game flies it ("strike").
# ===================================================================

GRF_BODY = (208, 140, 72)      # the lion half: tawny, a clear step under the head's gold
GRF_HEAD = (246, 196, 84)      # the eagle half: gold feathers
GRF_CHEST = (252, 232, 184)    # cream breast feathers, between the two
GRF_WING = (132, 80, 52)
GRF_COVERT = (192, 130, 70)
GRF_BEAK = (74, 72, 86)
GRF_TIP = (70, 176, 190)
GRF_TALON = (250, 206, 90)
GRF_CLAW = (62, 54, 70)
GRF_TUFT = (104, 60, 40)
GRF_EYE = (236, 120, 30)
GRF_GOLD = (255, 222, 120)     # the torc and the cuffs: a paler gold than its feathers, so it shows on them
GRF_STONE = (90, 236, 224)
GRF_RAKE = (255, 206, 92)      # the claw marks, the gold of its kick, round a white heart on a deep amber rim
GRF_RAKE_RIM = (128, 66, 18)
GRF_MAW = (120, 40, 50)


def _grf_wing(draw, place, flap, far=False):
    """One raised wing, authored in its own frame (a out from the shoulder, b up) and put on
    the canvas by `place(a, b)`, so the same wing serves head-on, from behind and in profile.
    A leading edge up through the wrist to the top tip, then the flight feathers' tips down
    the trailing edge with a notch between each pair. Three colour areas, so it is a wing at
    77px and not a plank: light coverts along the arm, dark flight feathers, teal tips."""
    f = flap
    lead = [(0.0, 0.0), (4.6, 9.5 + f), (9.0, 19.5 + 2.4 * f), (14.6, 25.0 + 3.4 * f)]
    tips = [(17.6, 20.6 + 2.8 * f), (18.6, 14.6 + 2.2 * f), (17.6, 8.8 + 1.6 * f), (15.0, 4.4 + 1.0 * f),
            (11.4, 1.2 + 0.5 * f), (7.2, -1.2)]
    core = (8.0, 9.0 + f)

    def toward(p, k):
        ln = math.hypot(core[0] - p[0], core[1] - p[1]) or 1.0
        return (p[0] + (core[0] - p[0]) / ln * k, p[1] + (core[1] - p[1]) / ln * k)

    def placed(pts):
        return Poly([place(a, b) for (a, b) in pts])

    def tone(c):
        return shade(c, 0.6) if far else c

    edge, notches, prev = [], [], lead[-1]
    for t in tips:
        n = toward(((prev[0] + t[0]) / 2.0, (prev[1] + t[1]) / 2.0), 1.7)
        notches.append(n)
        edge += [n, t]
        prev = t
    wing = placed(lead + edge + [(2.8, -3.0)])
    coverts = placed(lead + [(12.0, 19.6 + 2.6 * f), (8.8, 11.6 + 1.4 * f), (6.0, 3.0), (2.8, -3.0)])
    tip_edge = [lead[-1]] + edge[:8]
    teal = placed(tip_edge + [toward(p, 4.2) for p in reversed(tip_edge)])
    cel(draw, wing, tone(GRF_WING), sh=(0.9, 0.9), regions=[(teal, tone(GRF_TIP)), (coverts, tone(GRF_COVERT))])
    # the gaps between the flight feathers, from each notch in toward the wrist
    for n in notches[:5]:
        stroke(draw, [place(*n), place(*toward(n, 4.6))], 0.5, ink(GRF_WING))


def _grf_tuft(draw, x, y, ang, color=GRF_TUFT):
    """The dark tuft on the end of the lion's tail, pointing along `ang`."""
    pts = [(-1.0, -1.0), (1.2, -2.2), (3.4, -1.7), (5.6, 0.0), (3.4, 1.7), (1.2, 2.2), (-1.0, 1.0)]
    cel(draw, Poly(xform(pts, x, y, ang)), color, sh=(0.4, 0.4))


def _grf_thigh(x, top, lean=0.0):
    """The feathered top of an eagle's leg: a round drumstick of breast feathers ending in two
    points over the bare shank. Shapes for a blob, so it can be one mass with the breast."""
    return [Ell(x, top + 2.8, 3.0, 3.3),
            Poly([(x - 2.7, top + 3.4), (x + 2.7, top + 3.4), (x + 1.4 + lean, top + 7.6), (x + lean * 0.6, top + 5.9),
                  (x - 1.2 + lean, top + 7.6)])]


def _grf_cuff(draw, a, b, far=False):
    cel(draw, Limb([a, b], [1.9, 1.9], cap=False), GRF_GOLD if not far else shade(GRF_GOLD, 0.7), sh=(0.0, 0.4), lw=0.6)


def _grf_talon_front(draw, x, base, lift):
    """An eagle's foreleg coming at the camera: a bare yellow shank, three toes spread on the
    ground, a dark claw on each, a gold cuff round it."""
    fy = base - 2.2 - lift
    cel(draw, Limb([(x, base - 8.0), (x, fy)], [1.6, 1.4], cap=False), GRF_TALON, sh=(0.5, 0.0), lw=0.7)
    _grf_cuff(draw, (x, base - 7.0), (x, base - 5.6))
    for k in (-1, 0, 1):
        tx, ty = x + k * 2.3, fy + 1.3 - abs(k) * 0.3
        cel(draw, Limb([(x, fy), (tx, ty)], [1.1, 0.9]), GRF_TALON, sh=None, lw=0.6)
        Poly([(tx - 0.7, ty - 0.1), (tx + 0.7, ty - 0.1), (tx + k * 0.5, ty + 1.1)]).draw(draw, fill=GRF_CLAW)


def _grf_talon_side(draw, x0, x1, base, d, lift, near):
    """The same leg in profile: toes forward, one back."""
    col = GRF_TALON if near else shade(GRF_TALON, 0.7)
    fy = base - 2.0 - lift
    cel(draw, Limb([(x0, base - 8.0), ((x0 + x1) / 2.0 + d * 0.4, (base - 8.0 + fy) / 2.0), (x1, fy)], [1.5, 1.3, 1.2], cap=False),
        col, sh=(0.4, 0.0), lw=0.7)
    _grf_cuff(draw, (x0 + (x1 - x0) * 0.15, base - 7.2), (x0 + (x1 - x0) * 0.3, base - 5.8 - lift * 0.3), far=not near)
    cel(draw, Limb([(x1, fy), (x1 - d * 1.9, fy + 1.1)], [1.0, 0.7]), col, sh=None, lw=0.6)
    for (tx, ty) in ((3.5, 0.8), (2.0, 1.2)):
        cel(draw, Limb([(x1, fy), (x1 + d * tx, fy + ty)], [1.1, 0.8]), col, sh=None, lw=0.6)
        Poly([(x1 + d * (tx - 0.2), fy + ty - 0.8), (x1 + d * (tx + 1.6), fy + ty + 0.4),
              (x1 + d * (tx - 0.4), fy + ty + 0.7)]).draw(draw, fill=GRF_CLAW)
    blob(draw, _grf_thigh(x0 + (x1 - x0) * 0.2, base - 14.0, (x1 - x0) * 0.4), GRF_CHEST if near else shade(GRF_CHEST, 0.7),
         sh=(0.6, 0.4))


def _grf_talon_raised(draw, top, foot, ang, spread=1.0, k=1.0):
    """A foretalon lifted to strike: the feathered thigh at `top`, the bare shank to the foot, three
    toes spread toward `ang` and the hind one back, each hooked in a dark claw; a gold cuff."""
    blob(draw, _grf_thigh(top[0], top[1] - 3.0), GRF_CHEST, sh=(0.6, 0.4))
    cel(draw, Limb([top, foot], [1.6 * k, 1.3 * k], cap=False), GRF_TALON, sh=(0.4, 0.0), lw=0.7)
    _grf_cuff(draw, (top[0] + (foot[0] - top[0]) * 0.3, top[1] + (foot[1] - top[1]) * 0.3),
              (top[0] + (foot[0] - top[0]) * 0.5, top[1] + (foot[1] - top[1]) * 0.5))
    a0 = math.radians(ang)
    for j, off in enumerate((-34.0 * spread, 0.0, 34.0 * spread, 180.0)):
        a = a0 + math.radians(off)
        ln = (2.6 if j == 3 else 3.6) * k
        tx, ty = foot[0] + math.cos(a) * ln, foot[1] + math.sin(a) * ln
        cel(draw, Limb([foot, (tx, ty)], [1.1 * k, 0.8 * k]), GRF_TALON, sh=None, lw=0.6)
        # the claw hooks on round from the toe's end
        ca, sa = math.cos(a), math.sin(a)
        Poly([(tx - sa * 0.7, ty + ca * 0.7), (tx + sa * 0.7, ty - ca * 0.7), (tx + ca * 1.8 + sa * 0.9, ty + sa * 1.8 - ca * 0.9)]).draw(
            draw, fill=GRF_CLAW)


def _grf_rake(draw, x, y, ang, length, gap, n=3):
    """Claw marks raked through the air side by side across `ang`, each pointed at both ends and a
    little bowed, each a beat along from the last: gold round a white heart on a deep amber rim."""
    a = math.radians(ang)
    tx, ty = math.cos(a), math.sin(a)
    nx, ny = -ty, tx

    def mark(i, hw, ext):
        off = (i - (n - 1) / 2.0) * gap
        lead = (i - (n - 1) / 2.0) * length * 0.16
        span = length + 2.0 * ext
        left, right = [], []
        for j in range(13):
            t = j / 12.0
            along = lead + (t - 0.5) * span
            bend = 0.12 * length * math.sin(math.pi * t)
            w = hw * math.sin(math.pi * t) ** 0.7
            px, py = x + tx * along + nx * (off + bend), y + ty * along + ny * (off + bend)
            left.append((px + nx * w, py + ny * w))
            right.append((px - nx * w, py - ny * w))
        return Poly(left + right[::-1])

    layer = draw.sub()
    for i in range(n):
        mark(i, 2.15, 0.7).draw(layer, fill=GRF_RAKE_RIM + (215,))
    for i in range(n):
        mark(i, 1.45, 0.0).draw(layer, fill=GRF_RAKE + (238,))
    for i in range(n):
        mark(i, 0.55, -length * 0.16).draw(layer, fill=(255, 255, 255, 250))
    draw.merge(layer)


def _grf_lion_side(draw, x0, x1, base, d, lift, near, top=12.0):
    """A lion's hind leg in profile: a heavy thigh, the hock bent back, a round paw."""
    col = GRF_BODY if near else shade(GRF_BODY, 0.6)
    fy = base - 1.9 - lift
    hock = ((x0 + x1) / 2.0 - d * 1.7, base - 6.0 - lift * 0.5)
    cel(draw, Limb([(x0, base - top), hock, (x1, fy)], [2.9, 1.8, 1.6]), col, sh=(0.6, 0.0))
    cel(draw, Ell(x1 + d * 1.0, fy + 0.5, 2.7, 1.6), col, sh=(0.0, 0.5))


def _grf_torc(draw, pts, gem, burn, w=1.3):
    """The gold torc round its neck along `pts`, a teal stone set in it at `gem` that burns (`burn`, 0 to 1)."""
    # teal enamel between rims of gold: pale gold on its gold feathers was no torc at all
    stroke(draw, pts, w + 1.6, ink(GRF_TIP))
    stroke(draw, pts, w + 0.9, GRF_GOLD)
    stroke(draw, pts, w * 0.55, shade(GRF_TIP, 0.6))
    if gem is not None:
        _sb.glow(draw, gem[0], gem[1], 2.4 + 1.4 * burn, GRF_STONE, 0.35 + 0.6 * burn)
        cel(draw, Ell(gem[0], gem[1], 1.3, 1.5), GRF_GOLD, sh=None, lw=0.5)
        Ell(gem[0], gem[1], 0.75, 0.95).draw(draw, fill=mix(GRF_TIP, (220, 255, 250), 0.3 + 0.5 * burn))


def _grf_head_front(draw, hx, hy, back=False, gape=0.0):
    """The eagle's head coming at the camera (or going away): pointed ear tufts, cheek
    feathers, a heavy brow, and a hooked beak that hangs past the chin. From behind, rows of
    feathers down the nape: a darker stripe down it between the ear tufts was a fox's face."""
    parts = [Ell(hx, hy, 9.6, 8.6)]
    for s in (-1, 1):
        parts.append(Poly([(hx + s * 7.8, hy - 4.0), (hx + s * 10.6, hy - 12.4), (hx + s * 3.4, hy - 7.6)]))
        parts.append(Poly([(hx + s * 8.8, hy + 0.2), (hx + s * 12.4, hy + 4.0), (hx + s * 7.6, hy + 5.4)]))
    blob(draw, parts, GRF_HEAD, sh=(1.0, 0.9))
    if back:
        for (y0, w0) in ((hy + 1.0, 6.4), (hy + 4.6, 5.2)):
            for i in range(4):
                u = -w0 + (i + 0.5) * (2 * w0 / 4.0)
                stroke(draw, arc_pts(hx + u, y0, w0 / 4.0, 1.4, 10, 170, 6), 0.6, shade(GRF_HEAD, 1.2))
        return
    for s in (-1, 1):
        Poly([(hx + s * 7.4, hy - 5.4), (hx + s * 9.6, hy - 10.6), (hx + s * 5.0, hy - 7.4)]).draw(draw, fill=shade(GRF_HEAD, 1.2))
        stroke(draw, [(hx + s * 8.2, hy - 5.6), (hx + s * 4.6, hy - 4.9), (hx + s * 1.5, hy - 2.6)], 1.3, ink(GRF_HEAD))
    eye_pair(draw, hx - 4.9, hx + 4.9, hy - 0.4, 0, GRF_EYE, mood="sharp", skin=GRF_HEAD, w=4.2, h=4.8)
    if gape:
        # the scream: the lower beak dropped, a dark maw between
        cel(draw, Poly([(hx - 2.6, hy + 3.4), (hx + 2.6, hy + 3.4), (hx + 1.8, hy + 8.0 + gape), (hx, hy + 9.0 + gape), (hx - 1.8, hy + 8.0 + gape)]),
            GRF_MAW, sh=None, lw=0.6)
    beak = Poly([(hx - 2.9, hy + 1.2), (hx - 1.6, hy + 0.2), (hx + 1.6, hy + 0.2), (hx + 2.9, hy + 1.2), (hx + 2.5, hy + 4.8),
                 (hx + 0.9, hy + 8.0 - gape * 0.8), (hx, hy + 9.6 - gape), (hx - 0.9, hy + 8.0 - gape * 0.8), (hx - 2.5, hy + 4.8)])
    cel(draw, beak, GRF_BEAK, sh=(0.7, 0.5),
        regions=[(Poly([(hx - 4.0, hy - 1.0), (hx + 4.0, hy - 1.0), (hx + 4.0, hy + 2.4), (hx - 4.0, hy + 2.4)]), GRF_TALON)])
    stroke(draw, [(hx - 1.3, hy + 3.4), (hx - 0.6, hy + 6.6)], 0.7, lit(GRF_BEAK, 2.6))
    for s in (-1, 1):
        Ell(hx + s * 1.1, hy + 1.5, 0.45, 0.4).draw(draw, fill=ink(GRF_TALON))


def _grf_head_side(draw, hx, hy, d, gape=0.0):
    """The eagle's head in profile: a crest swept back, one fierce eye, the great hooked beak;
    `gape` drops the lower beak for its scream."""
    def X(u):
        return hx + d * u
    parts = [Ell(hx, hy, 7.8, 7.4),
             Poly([(X(-2.0), hy - 6.6), (X(-9.6), hy - 10.8), (X(-6.8), hy - 3.0)]),
             Poly([(X(-5.6), hy - 2.0), (X(-10.8), hy - 1.2), (X(-6.2), hy + 3.2)])]
    blob(draw, parts, GRF_HEAD, sh=(0.9, 0.9))
    if gape:
        cel(draw, Poly([(X(4.6), hy + 1.6), (X(10.6), hy + 2.2), (X(9.6), hy + 2.6 + gape * 1.6), (X(5.0), hy + 3.4 + gape * 0.6)]),
            GRF_MAW, sh=None, lw=0.6)
    lower = Poly([(X(5.2), hy + 1.8 + gape * 0.6), (X(10.0), hy + 2.4 + gape * 1.8), (X(8.8), hy + 4.5 + gape * 1.8), (X(5.4), hy + 4.3 + gape * 0.6)])
    cel(draw, lower, shade(GRF_BEAK, 0.8), sh=None, lw=0.7)
    upper = Poly([(X(4.8), hy - 3.0), (X(9.4), hy - 2.6), (X(12.0), hy - 0.2), (X(12.6), hy + 2.8), (X(11.8), hy + 5.4),
                  (X(10.4), hy + 2.6), (X(5.2), hy + 2.2)])
    cel(draw, upper, GRF_BEAK, sh=(0.0, 0.7),
        regions=[(Poly([(X(3.6), hy - 4.0), (X(7.4), hy - 4.0), (X(7.0), hy + 3.0), (X(3.6), hy + 3.0)]), GRF_TALON)])
    stroke(draw, [(X(8.0), hy - 1.9), (X(10.4), hy - 0.8), (X(11.5), hy + 1.4)], 0.7, lit(GRF_BEAK, 2.6))
    Ell(X(6.1), hy - 0.9, 0.5, 0.4).draw(draw, fill=ink(GRF_TALON))
    stroke(draw, [(X(-1.2), hy - 4.6), (X(2.4), hy - 4.4), (X(5.0), hy - 2.8)], 1.3, ink(GRF_HEAD))
    # round and open under the heavy brow: "sharp" in profile, its lid half shut, looked sleepy
    ms_eye(draw, X(2.2), hy - 0.4, 4.0, 4.6, GRF_EYE, (float(d), 0.0), "bright", skin=GRF_HEAD, side=-d, lash=(40, 30, 40))
    stroke(draw, [(X(-1.0), hy - 3.6), (X(2.4), hy - 3.0), (X(4.8), hy - 1.6)], 1.2, ink(GRF_HEAD))


def _grf_side(draw, p, cx, base, d, ph, frame):
    b = p.breath
    t = p.t if p.idle else 0
    walk = p.kind == "walk"
    sway = [0.0, 1.0, 0.0, -1.0][frame] if walk else (0.0, 0.6, 1.2)[t]
    burn = (0.3, 0.65, 1.0)[t] if p.idle else (1.0 if p.acting else 0.45)
    # how it is carried: reared back for the ready, lunging low for the strike
    if p.ready:
        lunge, rear, flap, head_dx, head_dy = -1.2, 3.6, 2.4, -1.0, -3.4
    elif p.strike:
        lunge, rear, flap, head_dx, head_dy = 2.2, -1.0, -1.4, 1.6, 2.2
    else:
        lunge, rear, flap, head_dx, head_dy = 0.0, 0.0, ([0.0, 1.0, 0.0, 1.0][frame] if walk else 0.3 * t), 0.0, -0.6 * b

    def X(u):
        return cx + d * (u + lunge)

    def Y(u, v):
        # the front of it rises as it rears: a point's height lifted by how far forward it is
        return base + v - rear * max(0.0, (u + 8.0) / 16.0)
    sx, sy = X(1.0), Y(1.0, -19.5)          # where the wings leave the back

    def place(a, b_, fwd=0.0, up=0.0):
        return (sx + d * fwd - d * (a * 0.92 + b_ * 0.13), sy - up - (b_ - a * 0.1))
    _grf_wing(draw, lambda a, b_: place(a, b_, 3.4, 1.0), flap * 0.7, far=True)
    # the lion's tail, a dark tuft on the end
    tail = [(X(-11.0), Y(-11.0, -15.0)), (X(-16.0), base - 12.6 + sway * 0.5), (X(-19.2), base - 16.0 + sway),
            (X(-18.2 + (2.0 if p.strike else 0.0)), base - 21.0 + sway - (1.6 if p.ready else 0.0))]
    cel(draw, Limb(tail, [1.6, 1.4, 1.2, 1.0]), GRF_BODY, sh=(0.4, 0.4))
    _grf_tuft(draw, tail[-1][0], tail[-1][1] + 0.6, -90 + d * 14)

    def leg(kind, u, phase, near):
        swing = ph * phase * 2.6 if walk else 0.0
        lift = 1.2 if walk and ph * phase < 0 else 0.0
        if kind == "talon":
            _grf_talon_side(draw, X(u), X(u + swing), Y(u, 0.0) if not p.acting else base - rear * 0.2, d, lift, near)
        else:
            _grf_lion_side(draw, X(u), cx + d * (u + swing + (lunge * 0.3 if p.strike else 0.0)), base, d, lift, near,
                           top=12.0 + (1.6 if p.ready else 0.0))
    leg("talon", 5.8, 1, False)
    leg("lion", -7.8, -1, False)
    # one body: a deep eagle's chest, a lion's barrel and haunch, the breast feathers in front
    chest_y = Y(4.4, -15.4)
    blob(draw, [Ell(X(4.4), chest_y, 6.0, 6.4 + 0.3 * b), Poly(rot_pts(arc_pts(X(-1.2), Y(-1.2, -14.4), 9.6, 5.4, 0, 360)[:-1],
                                                                     X(-1.2), Y(-1.2, -14.4), -d * rear * 3.0)),
                Ell(X(-7.6), base - 14.4 + (1.0 if p.ready else 0.0), 5.8, 6.2)],
         GRF_BODY, sh=(1.2, 1.2), regions=[(Ell(X(8.0), Y(8.0, -13.0), 4.8, 5.8), GRF_CHEST)])
    leg("lion", -7.8, 1, True)
    if not p.acting:
        leg("talon", 5.8, -1, True)
    _grf_wing(draw, place, flap)
    # the ruff: gold neck feathers hanging in points over the shoulder
    ruff = [(0.6, -27.0), (-0.6, -21.0), (0.8, -17.0), (2.4, -19.4), (3.8, -15.2), (5.4, -18.0), (7.2, -14.0), (8.8, -17.0),
            (10.6, -14.8), (12.2, -19.0), (13.0, -24.0)]
    cel(draw, Poly([(X(u), Y(u, v)) for (u, v) in ruff]), GRF_HEAD, sh=(0.8, 0.8))
    _grf_torc(draw, [(X(2.4), Y(2.4, -24.0)), (X(5.6), Y(5.6, -20.6)), (X(9.6), Y(9.6, -18.8)), (X(11.6), Y(11.6, -19.4))],
              (X(10.2), Y(10.2, -18.6)), burn)
    hx, hy = X(8.5 + head_dx), Y(8.5, -26.0 + head_dy)
    if p.ready:
        # the near foretalon lifted under its breast, claws open
        _grf_talon_raised(draw, (X(6.6), Y(6.6, -11.6)), (X(9.6), Y(9.6, -6.6)), 60.0 if d > 0 else 120.0, 0.8)
    _grf_head_side(draw, hx, hy, d, gape=1.6 if p.strike else 0.0)
    if p.strike:
        # raked out along its aim at the length of the leg, the marks it leaves beyond the claws
        _grf_rake(draw, cx + d * 18.4, base - 11.6, 104.0 if d > 0 else 76.0, 11.0, 3.4)
        _grf_talon_raised(draw, (X(6.6), Y(6.6, -12.0)), (X(12.6), base - 12.6), 18.0 if d > 0 else 162.0, 1.0)


def _grf_front(draw, p, cx, base, ph, frame):
    b = p.breath
    t = p.t if p.idle else 0
    walk = p.kind == "walk"
    sway = [0.0, 1.0, 0.0, -1.0][frame] if walk else (0.0, 0.6, 1.2)[t]
    burn = (0.3, 0.65, 1.0)[t] if p.idle else (1.0 if p.acting else 0.45)
    if p.ready:
        flap, up, spread = 3.0, 2.2, 1.12
    elif p.strike:
        flap, up, spread = -1.6, -1.0, 1.04
    else:
        flap, up, spread = ([0.0, 1.0, 0.0, 1.0][frame] if walk else 0.3 * t), 0.6 * b, 1.0
    s = 1                         # the talon it rakes with: the screen's right
    for k in (-1, 1):
        _grf_wing(draw, lambda a, b_, k=k: (cx + k * (4.6 + a * spread), base - 18.0 - up - b_), flap)
    # the lion half shows either side of the breast: the tail, the haunches, the hind paws
    far = shade(GRF_BODY, 0.5)
    tail = [(cx - 8.0, base - 7.0), (cx - 14.0, base - 5.4), (cx - 17.6 - sway * 0.5, base - 8.6), (cx - 17.0 - sway, base - 12.4)]
    cel(draw, Limb(tail, [1.5, 1.4, 1.2, 1.0]), far, sh=None)
    _grf_tuft(draw, tail[-1][0], tail[-1][1] + 0.6, -84 - sway * 8)
    for k in (-1, 1):
        cel(draw, Ell(cx + k * 8.4, base - 9.2, 4.6, 6.6), far, sh=(0.6, 0.6))
        cel(draw, Ell(cx + k * 9.6, base - 1.5, 2.9, 1.6), far, sh=(0.0, 0.5))
    for k in (-1, 1):
        if p.acting and k == s:
            continue
        _grf_talon_front(draw, cx + k * 4.2, base, 1.6 if walk and ph * k < 0 else 0.0)
    # the breast and the feathered tops of the forelegs, one mass
    blob(draw, [Ell(cx, base - 12.6 - up * 0.5, 7.8, 6.4 + 0.3 * b)] + _grf_thigh(cx - 4.2, base - 13.4) + _grf_thigh(cx + 4.2, base - 13.4),
         GRF_CHEST, sh=(1.0, 0.8))
    # the ruff: gold neck feathers hanging in points over the breast, the torc round it
    ruff = [(-8.6, -21.0), (8.6, -21.0), (9.2, -16.4), (6.4, -17.6), (4.6, -13.4), (2.2, -16.4), (0.0, -12.4), (-2.2, -16.4),
            (-4.6, -13.4), (-6.4, -17.6), (-9.2, -16.4)]
    cel(draw, Poly([(cx + u, base + v - up) for (u, v) in ruff]), GRF_HEAD, sh=(0.8, 0.8))
    _grf_torc(draw, bez((cx - 7.8, base - 18.8 - up), (cx, base - 14.2 - up), (cx + 7.8, base - 18.8 - up), 8), (cx, base - 16.2 - up), burn)
    if p.ready:
        # the talon lifted out to its side, claws open
        _grf_talon_raised(draw, (cx + s * 7.4, base - 12.0), (cx + s * 12.6, base - 15.6), -60.0, 0.9)
    _grf_head_front(draw, cx, base - 26.5 - up, gape=1.4 if p.strike else 0.0)
    if p.strike:
        # raked at us: the talon thrown out low before it, the marks across its front, off to its side
        _grf_rake(draw, cx + s * 12.6, base - 12.0, 62.0, 11.0, 3.3)
        _grf_talon_raised(draw, (cx + s * 5.2, base - 11.6), (cx + s * 8.4, base - 6.8), 70.0, 1.0, 1.15)


def _grf_back(draw, p, cx, base, ph, frame):
    b = p.breath
    t = p.t if p.idle else 0
    walk = p.kind == "walk"
    sway = [0.0, 1.0, 0.0, -1.0][frame] if walk else (0.0, 0.6, 1.2)[t]
    if p.ready:
        flap, up, spread = 3.0, 2.2, 1.12
    elif p.strike:
        flap, up, spread = -1.6, -1.0, 1.04
    else:
        flap, up, spread = ([0.0, 1.0, 0.0, 1.0][frame] if walk else 0.3 * t), 0.6 * b, 1.0
    s = -1
    if p.strike:
        # the rake lands beyond it, off past its shoulder where it shows
        _grf_rake(draw, cx + s * 15.4, base - 31.0, 66.0, 10.0, 3.2)
    # nearest the camera last: the head, the wings in front of it, then the lion's rump and tail
    _grf_head_front(draw, cx, base - 26.5 - up, back=True)
    for k in (-1, 1):
        _grf_wing(draw, lambda a, b_, k=k: (cx + k * (4.6 + a * spread), base - 18.0 - up - b_), flap)
    if p.ready:
        _grf_talon_raised(draw, (cx + s * 7.6, base - 13.0), (cx + s * 12.2, base - 16.4), -110.0, 0.8, 0.9)
    elif p.strike:
        _grf_talon_raised(draw, (cx + s * 7.0, base - 16.0), (cx + s * 10.6, base - 22.4), -100.0, 1.0, 0.9)
    for k in (-1, 1):
        lift = 1.4 if walk and ph * k < 0 else 0.0
        cel(draw, Limb([(cx + k * 5.4, base - 10.0), (cx + k * 5.8, base - 2.0 - lift)], [2.8, 2.3]), GRF_BODY, sh=(0.6, 0.0))
        cel(draw, Ell(cx + k * 5.8, base - 1.3 - lift, 2.9, 1.7), GRF_BODY, sh=(0.0, 0.5))
    cel(draw, Ell(cx, base - 13.0, 10.0, 7.6 + 0.3 * b), GRF_BODY, sh=(1.2, 1.2))
    # the mantle: where the feathers end and the fur begins, in rounded feathers, not points
    hem = []
    for i in range(7):
        u = -8.4 + i * 2.8
        hem += arc_pts(cx + u, base - 17.6 - up * 0.5 + (0.0 if i % 2 else 0.8), 1.4, 1.9, 180, 0, 5)
    mantle = Poly([(cx - 8.6, base - 22.6 - up), (cx + 8.6, base - 22.6 - up)] + list(reversed(hem)))
    cel(draw, mantle, GRF_HEAD, sh=(0.8, 0.8))
    tail = [(cx - 1.0, base - 10.4), (cx - 7.0, base - 6.0), (cx - 13.6, base - 6.2 + sway * 0.5), (cx - 15.4 - sway * 0.6, base - 10.6 - (1.4 if p.ready else 0.0))]
    cel(draw, Limb(tail, [1.6, 1.5, 1.3, 1.0]), GRF_BODY, sh=(0.4, 0.4))
    _grf_tuft(draw, tail[-1][0], tail[-1][1] + 0.6, -90 - sway * 8)
    # the torc's back, a gold band across the nape under the head
    _grf_torc(draw, bez((cx - 7.4, base - 21.6 - up), (cx, base - 23.4 - up), (cx + 7.4, base - 21.6 - up), 8), None, 0.0)


def draw_griffin(draw, ox, oy, direction, frame):
    p = _sb.pose()                                  # it lays itself out: every column is its own to draw
    d, back, base, cx, ph = creature_setup(ox, oy, direction, frame)
    if d:
        _grf_side(draw, p, cx, base, d, ph, frame)
    elif back:
        _grf_back(draw, p, cx, base, ph, frame)
    else:
        _grf_front(draw, p, cx, base, ph, frame)


# ===================================================================
# ANUBIS (96) -- a black jackal's head with tall ears, out of a lapis
# and gold wig; a gold collar, a white kilt, a was-sceptre
#
# The weigher of hearts as a fantasy MMO's boss: a blue-black jackal's head with tall ears lined
# in gold and eyes of gold, rising out of a striped headcloth of lapis banded in gold (the Sphinx's
# is gold banded in lapis, and she is a lion: his outline is a man's, his ears and his staff);
# a broad gold collar, pauldrons of lapis rimmed in gold, gold bracers, a white kilt with a gold
# apron, a half cape of night blue edged in gold with a gold ankh on it (what his back carries),
# and the was-sceptre taller than he is, its beast's eye burning green. Standing he breathes, the
# eye in the sceptre burning up and down and his ears turning. To attack he raises his free hand
# and an ankh of gold kindles over his palm ("ready"), and he flings it: the game's own death
# bolt, a golden ankh inlaid with lapis, turning as it flies and shedding gold dust ("strike").
# The Sphinx swats a pink heart off a paw; he throws gold from an open hand.
# ===================================================================

ANU_SKIN = (46, 46, 70)
ANU_GOLD = (244, 198, 80)
ANU_LAPIS = (64, 110, 206)
ANU_KILT = (246, 244, 236)
ANU_CAPE = (34, 46, 104)        # night blue, a step under the lapis so the headcloth stands off it
ANU_EYE = (120, 255, 150)       # the sceptre's beast's eye, burning: the underworld's green
ANU_ANKH_LAPIS = (34, 70, 174)  # the ankh as the game flies it: gold, lapis let into it
ANU_DUST = ((214, 150, 40), (255, 210, 100), (255, 244, 196))


def _anu_wig(draw, r, short=False):
    """The wig the jackal's head rises out of: lapis banded in gold, from the crown to the
    shoulders. Behind the head from the front and in profile, all of the head from behind."""
    hx, hy, rx, ry, d = r.hx, r.head_cy, r.head_rx, r.head_ry, r.d
    bottom = r.sh_y + 0.8 if not short else r.sh_y - 0.6
    if d:
        pts = arc_pts(hx - 2.0, hy - 0.4, rx + 0.4, ry + 1.2, 180, 360, 26) + \
            [(hx + 2.0, hy + 4.0), (hx - 1.0, bottom), (hx - rx + 0.6, bottom)]
        pts = [(hx + d * (x - hx), y) for (x, y) in pts]
    elif r.back:
        # gathered in behind the jaw: square to the shoulders it was a striped box from his crown to
        # his waist (a queue of it down his back over the cape was a striped necktie)
        pts = arc_pts(hx, hy - 0.4, rx + 1.5, ry + 1.3, 180, 360, 26) + \
            [(hx + rx + 1.2, hy + 3.6), (hx + 6.6, bottom - 2.4), (hx + 3.6, bottom - 0.6), (hx - 3.6, bottom - 0.6), (hx - 6.6, bottom - 2.4),
             (hx - rx - 1.2, hy + 3.6)]
    else:
        pts = arc_pts(hx, hy - 0.4, rx + 1.5, ry + 1.3, 180, 360, 26) + \
            [(hx + rx + 1.2, hy + 6.0), (hx + rx - 1.4, bottom), (hx - rx + 1.4, bottom), (hx - rx - 1.2, hy + 6.0)]
    shape = Poly(pts)

    def bands(l):
        y = hy - ry + 2.4
        while y < bottom + 7.0:
            Poly([(hx - 20, y), (hx + 20, y), (hx + 20, y + 1.1), (hx - 20, y + 1.1)]).draw(l, fill=ANU_GOLD)
            y += 3.7
        Poly([(hx - 20, bottom - 2.0), (hx + 20, bottom - 2.0), (hx + 20, bottom + 1), (hx - 20, bottom + 1)]).draw(l, fill=ANU_GOLD)
    cel(draw, shape, ANU_LAPIS, sh=(1.2, 1.0), line=False)
    clipped(draw, shape, bands)
    shape.draw(draw, fill=None, outline=ink(ANU_LAPIS), width=1.0)


def _anu_sceptre(draw, x, foot, top, k, burn=0.5, lean=0.0):
    """The was-sceptre: a gold staff taller than he is, forked at the foot, the long-snouted
    head of the Set beast at the top looking the way `k` points, its eye burning (`burn`, 0 to 1).
    `lean` tips its top that many units along k."""
    tx = x + k * lean
    cel(draw, Poly([(x - 1.9, foot), (x, foot - 3.4), (x + 1.9, foot), (x + 0.8, foot), (x, foot - 1.4), (x - 0.8, foot)]),
        ANU_GOLD, sh=None, lw=0.5)
    cel(draw, Limb([(x, foot - 2.4), (tx, top + 1.0)], [1.1, 1.1], cap=False), ANU_GOLD, sh=(0.5, 0.0), lw=0.5)
    x = tx
    cel(draw, Poly([(x - k * 1.3, top + 2.2), (x - k * 1.5, top - 1.4), (x - k * 0.2, top - 3.8), (x + k * 1.0, top - 1.8),
                    (x + k * 5.6, top + 0.4), (x + k * 5.0, top + 2.2), (x + k * 1.3, top + 0.9), (x + k * 1.3, top + 2.2)]),
        ANU_GOLD, sh=(0.4, 0.5), lw=0.5)
    ex, ey = x + k * 1.6, top - 0.6
    _sb.glow(draw, ex, ey, 2.2 + 1.6 * burn, ANU_EYE, 0.35 + 0.6 * burn)
    Ell(ex, ey, 0.7, 0.55).draw(draw, fill=mix(ANU_EYE, (240, 255, 240), 0.5 * burn))


def _anu_ankh(draw, x, y, k=1.0, tilt=0.0):
    """The ankh as the game flies it: a gold loop over a crossbar and a flared shaft, inked dark, lapis
    let into it, its middle at (x, y). `tilt` turns it (degrees)."""
    def X(pts):
        return xform(pts, x, y, 90.0 + tilt, k)
    # authored pointing along +x = down the ankh (xform's 90 turns +x down the screen)
    # thick gold and a small eye to the loop: thinner, with a lapis line along the bar too, it was a key
    loop_o = [(-3.2 + 2.9 * math.cos(a), 2.3 * math.sin(a)) for a in [i * math.pi / 9 for i in range(18)]]
    loop_i = [(-3.3 + 1.4 * math.cos(a), 0.85 * math.sin(a)) for a in [i * math.pi / 9 for i in range(18)]]
    bar = [(-1.0, -4.6), (1.0, -4.6), (1.0, 4.6), (-1.0, 4.6)]
    shaft = [(-0.4, -1.1), (5.8, -1.9), (5.8, 1.9), (-0.4, 1.1)]
    for shp in (bar, shaft):
        cel(draw, Poly(X(shp)), ANU_GOLD, sh=None, line_color=(70, 40, 20), lw=0.8)
    ring = draw.sub()
    Poly(X(loop_o)).draw(ring, fill=ANU_GOLD)
    Poly(X(loop_i)).draw(ring, fill=(0, 0, 0, 0))
    draw.merge(ring)
    Poly(X(loop_o)).draw(draw, fill=None, outline=(70, 40, 20), width=0.8)
    Poly(X(loop_i)).draw(draw, fill=None, outline=(70, 40, 20), width=0.6)
    stroke(draw, X([(1.2, 0.0), (5.0, 0.0)]), 0.8, ANU_ANKH_LAPIS)


def _anu_cape(r, draw, wind):
    """His half cape seen from behind: night blue from his shoulders to his knees, its hem cut in two
    points and edged in gold, a gold ankh on it."""
    cx, sy = r.cx, r.sh_y
    w = r.sh_w + 0.4
    hem = r.hip_y + 4.4
    sw = wind * 0.8
    pts = [(cx - w + 1.2, sy - 2.6), (cx + w - 1.2, sy - 2.6), (cx + w + 1.2, sy + 1.2), (cx + w + 2.2 + sw, hem - 1.6),
           (cx + 3.6 + sw, hem + 0.4), (cx + sw, hem - 1.2), (cx - 3.6 + sw, hem + 0.4), (cx - w - 2.2 + sw, hem - 1.6), (cx - w - 1.2, sy + 1.2)]
    cape = Poly(pts)
    cel(draw, cape, ANU_CAPE, sh=(1.4, 0.0))
    stroke(draw, pts[3:8], 1.2, ANU_GOLD)
    _anu_ankh(draw, cx + sw * 0.4, (sy + hem) / 2.0 + 2.0, 0.95)


def _anu_arm(r, draw, side, pts):
    """A bare dark arm, a gold bracer on the forearm."""
    s, e, w, _ = pts
    near = r.near(side)
    aw = 2.2 * 1.06
    cel(draw, Limb([s, e, w], [aw, aw * 0.9, aw * 0.82]), ANU_SKIN if near else shade(ANU_SKIN, 0.6), sh=(0.8, 0.4))
    cel(draw, Limb([((e[0] + w[0]) / 2, (e[1] + w[1]) / 2), w], [2.3, 2.3]), ANU_GOLD if near else shade(ANU_GOLD, 0.6), sh=(0.4, 0.3))


def _anu_hand(r, draw, side, at):
    cel(draw, Ell(at[0], at[1], 2.2, 2.2), ANU_SKIN if r.near(side) else shade(ANU_SKIN, 0.5), sh=(0.6, 0.6))


def draw_anubis(draw, ox, oy, direction, frame):
    r = rig(ox, oy, direction, frame, build=1.06, head=0.94, main=0)     # he places his own arms
    p, d, cx = r.pose, r.d, r.cx
    t = p.t if p.idle else 0
    st_side = _hold_side(r)
    fs = -st_side if not d else d                 # the free hand: in profile the near one, the sceptre in the far
    out = 2.6
    hx, hy, rx, ry = r.hx, r.head_cy, r.head_rx, r.head_ry
    top = hy - ry - 4.4
    burn = (0.3, 0.65, 1.0)[t] if p.idle else (1.0 if p.acting else 0.45)
    # the free hand, and the ankh over it or flying, by pose
    ankh, fly = None, None
    if p.ready:
        if d:
            at = (cx - d * 7.4, r.waist_y - 0.4)
            ankh = (cx - d * 9.6, r.waist_y - 6.0)
        else:
            at = (cx + fs * (r.sh_w + 4.8), r.sh_y - 4.8)
            ankh = (cx + fs * (r.sh_w + 6.4), r.sh_y - 11.6)
    elif p.strike:
        if d:
            at = (cx + d * 10.2, r.sh_y + 1.4)
            fly = (cx + d * 20.2, r.sh_y - 0.4)
        elif r.back:
            at = (cx + fs * (r.sh_w + 4.4), r.sh_y - 6.2)
            fly = (cx + fs * 16.6, r.sh_y - 16.8)
        else:
            at = (cx + fs * (r.sh_w + 1.6), r.sh_y + 5.8)
            fly = (cx + fs * 16.8, r.sh_y - 1.4)
    else:
        at = arm_pts(r, fs)[3]
    f_pts = _sb.arm_to(r, fs, at[0], at[1], 1.5)
    at = f_pts[3]
    s_pts = arm_pts(r, st_side if not d else -d, 0.0, 0.0, out if not d else 0.0)

    def gathered():
        if ankh is None:
            return
        _sb.glow(draw, ankh[0], ankh[1], 6.0, ANU_GOLD, 0.9)
        _anu_ankh(draw, ankh[0], ankh[1], 0.82)
        for (u, v) in ((-3.6, 2.2), (3.4, -1.6), (2.6, 3.6)):
            _sb.sparkle(draw, ankh[0] + u, ankh[1] + v, 1.2, (255, 236, 160))

    def flung():
        if fly is None:
            return
        if d:
            _sb.comet(draw, fly[0], fly[1], 0.0 if d > 0 else 180.0, 7.4, 2.6, ANU_DUST, strength=0.85)
            _anu_ankh(draw, fly[0], fly[1], 0.9)
        elif r.back:
            _sb.comet(draw, fly[0], fly[1], -90.0 - fs * 25.0, 4.4, 2.0, ANU_DUST, strength=0.85)
            _anu_ankh(draw, fly[0], fly[1], 0.68)
        else:
            _sb.burst(draw, fly[0], fly[1], 7.0, ANU_GOLD, points=8, rot=22.5, strength=0.85, fat=1.5)
            _anu_ankh(draw, fly[0], fly[1], 0.95)

    # --- behind him ---
    if r.back and p.strike:
        flung()
    if d:
        # in profile the sceptre is in the far hand, held out ahead of him: it stands behind
        # the head and never crosses the face
        sx = cx + d * 7.0
        grip = (sx, r.hip_y - 3.8)
        _anu_sceptre(draw, sx, r.base_y, top, d, burn)
        s0 = r.shoulder(-d)
        el = ((s0[0] + grip[0]) / 2.0, (s0[1] + grip[1]) / 2.0 + 1.2)
        _anu_arm(r, draw, -d, (s0, el, grip, grip))
        _anu_hand(r, draw, -d, grip)
    elif not r.back:
        _anu_wig(draw, r)
    rig_legs(r, draw, ANU_SKIN, ANU_GOLD, bare=True)
    rig_torso(r, draw, ANU_SKIN)
    rig_robe(r, draw, ANU_KILT, top=r.waist_y + 0.6, hem=r.hip_y + 4.2, flare=2.0, split=True)
    if not r.back and not d:
        cel(draw, Poly([(cx - 2.0, r.waist_y + 1.4), (cx + 2.0, r.waist_y + 1.4), (cx + 1.6, r.hip_y + 4.0), (cx - 1.6, r.hip_y + 4.0)]), ANU_GOLD, sh=None)
    rig_belt(r, draw, ANU_GOLD, buckle=ANU_LAPIS)
    if not d:
        # the sceptre stands at his side, its head beside his own; it tips at his aim as he throws
        sx = cx + st_side * (r.sh_w + 2.1 + out)
        lean = (-1.6 if p.ready else (1.4 if p.strike else 0.0))
        _anu_sceptre(draw, sx, r.base_y, top, st_side, burn, lean)
    if r.back:
        _anu_cape(r, draw, r.wind)
    # the usekh: a broad collar in gold and lapis bands
    cy0 = r.sh_y - 2.2
    if not r.back:
        for i, (col, k) in enumerate(((ANU_GOLD, 1.0), (ANU_LAPIS, 0.78), (ANU_GOLD, 0.56))):
            if d:
                shape = Poly(arc_pts(cx + d * 0.6, cy0, 6.0 * k + 1.0, 5.0 * k + 0.8, 0, 180, 14))
            else:
                shape = Poly(arc_pts(cx, cy0, 9.4 * k + 1.0, 6.4 * k + 1.0, 0, 180, 18))
            cel(draw, shape, col, sh=None, lw=0.7)
    # the arms: the sceptre's, then the free one
    if not d:
        _anu_arm(r, draw, st_side, s_pts)
    _anu_arm(r, draw, fs, f_pts)
    if not (ankh is not None and not d):
        _anu_hand(r, draw, fs, at)
    for side in ((-1, 1) if not d else (d,)):
        _sb.pauldron(r, draw, side, ANU_LAPIS, trim=ANU_GOLD, size=0.95, drop=1.4, out=1.0)
    if d:
        _anu_wig(draw, r)
    head_skull(r, draw, ANU_SKIN, ears=False)
    if r.back:
        _anu_wig(draw, r)
    # tall jackal ears, gold inside, up out of the wig; they turn as he listens
    turn = (0.0, 0.8, -0.6)[t] if p.idle else (-1.0 if p.ready else 0.0)
    for s in ((-1, 1) if not d else (-d, d)):
        near = not d or s == -d
        ex = hx + s * 5.8 if not d else hx - d * 2.4 + s * 2.4
        lean = (s * 1.8 if not d else -d * 2.0) + turn * (s if not d else 1.0)
        cel(draw, Poly([(ex - 3.5, hy - 6.0), (ex + lean, hy - 21.4), (ex + 3.5, hy - 6.0)]),
            ANU_SKIN if near else shade(ANU_SKIN, 0.4), sh=(0.5, 0.5))
        if not r.back and near:
            Poly([(ex - 1.7, hy - 7.2), (ex + lean * 0.86, hy - 17.4), (ex + 1.7, hy - 7.2)]).draw(draw, fill=ANU_GOLD)
    if not r.back:
        # the skull again over the ears' roots, then the long jackal snout
        cel(draw, Ell(hx, hy, rx, ry), ANU_SKIN, sh=(0.9, 0.8), hi=(0.7, 0.6))
    if not r.back and d:
        snout = Poly([(hx + d * 3.0, hy - 1.4), (hx + d * 13.0, hy + 1.8), (hx + d * 13.6, hy + 4.2), (hx + d * 12.6, hy + 5.2), (hx + d * 4.0, hy + 6.4)])
        cel(draw, snout, ANU_SKIN, sh=(0.0, 0.9), hi=(0.0, 0.7))
        if p.strike:
            # jaws parted as he flings it
            cel(draw, Poly([(hx + d * 5.0, hy + 5.0), (hx + d * 12.2, hy + 4.4), (hx + d * 11.4, hy + 6.4), (hx + d * 5.4, hy + 7.0)]),
                (110, 30, 50), sh=None, lw=0.5)
        cel(draw, Ell(hx + d * 13.1, hy + 2.8, 1.3, 1.1), VOID, sh=None, line=False)
        Ell(hx + d * 12.8, hy + 2.3, 0.5, 0.35).draw(draw, fill=(150, 152, 190))
        stroke(draw, [(hx + d * 5.0, hy + 4.9), (hx + d * 12.0, hy + 4.3)], 0.6, ANU_GOLD)
        e_x = hx + d * 2.6
        Poly([(e_x - d * 2.4, hy - 1.6), (e_x + d * 2.8, hy - 2.8), (e_x + d * 2.4, hy + 0.0), (e_x - d * 1.8, hy + 0.4)]).draw(draw, fill=ANU_GOLD)
        Ell(e_x + d * 0.8, hy - 1.1, 1.0, 0.9).draw(draw, fill=(40, 30, 20))
        stroke(draw, [(e_x - d * 2.2, hy - 0.4), (e_x - d * 4.6, hy + 0.8)], 0.8, ANU_GOLD)
    elif not r.back:
        snout = Poly([(hx - 3.8, hy + 0.6), (hx + 3.8, hy + 0.6), (hx + 2.6, hy + 9.2), (hx, hy + 11.0), (hx - 2.6, hy + 9.2)])
        cel(draw, snout, ANU_SKIN, sh=(0.8, 0.6), hi=(0.7, 0.4))
        cel(draw, Ell(hx, hy + 8.9, 1.7, 1.2), VOID, sh=None, line=False)
        Ell(hx - 0.5, hy + 8.4, 0.6, 0.4).draw(draw, fill=(150, 152, 190))
        for s in (-1, 1):
            ex = hx + s * 5.6
            Poly([(ex - s * 2.9, hy - 0.2), (ex - s * 0.6, hy - 2.6), (ex + s * 3.0, hy - 2.8), (ex + s * 2.3, hy + 0.5), (ex - s * 1.6, hy + 0.8)]).draw(
                draw, fill=ANU_GOLD)
            Ell(ex, hy - 0.9, 1.0, 1.0).draw(draw, fill=(40, 30, 20))
            stroke(draw, [(ex + s * 2.6, hy - 1.0), (ex + s * 5.0, hy + 0.8)], 0.8, ANU_GOLD)
            if p.acting:
                # brows drawn down over the gold
                stroke(draw, [(ex - s * 2.8, hy - 2.4), (ex + s * 2.4, hy - 3.6)], 0.9, shade(ANU_SKIN, 1.4))
    # the sceptre's hand over its staff, and what the free hand holds or has thrown
    if not d:
        _anu_hand(r, draw, st_side, s_pts[3])
    if r.back:
        gathered()
        if ankh is not None:
            _anu_hand(r, draw, fs, at)
    elif not d:
        gathered()
        if ankh is not None:
            _anu_hand(r, draw, fs, at)
        flung()
    else:
        gathered()
        flung()


# ===================================================================
# YOKAI (97) -- a kitsune: fox ears, a fox mask, three tails, foxfire
# ===================================================================

YK_WHITE = (250, 248, 250)
YK_RED = (216, 50, 60)
YK_FOX = (242, 132, 52)         # her fur: the tails, the ears and her hair. White hair on a white kosode under a white
                                # mask was one pale mass with no fox in it, and gone on the snow
YK_TIP = (92, 54, 48)           # the ears' dark tips
YK_INNER = (255, 236, 222)      # inside the ears
YK_EYE = (58, 146, 246)         # the foxfire's blue
YK_FIRE = ((80, 160, 255), (140, 210, 255), (230, 246, 255))
# cut at the jaw, so it ends above the shoulders and the tails are not behind a curtain of it
YK_GOLD = (252, 204, 92)        # the hem of her hakama: her one trim metal
YK_PAPER = (246, 234, 200)      # the talisman's paper
YK_CHARM = (46, 30, 40)
YK_JEWEL = (110, 186, 255)      # the magatama at her collar, lit with the foxfire's blue
YK_THROWN = ((62, 128, 248), (138, 204, 255), (236, 248, 255))   # the foxfire she throws, as the game flies it
YK_STYLE = dict(vol=1.9, fringe=((-0.72, 4.0), (-0.28, 5.2), (0.18, 5.0), (0.62, 4.2)), sweep=0.7, side=9.6, back=9.6, lock=3.4)


def _yk_curve(pts, widths, n=5):
    """A smooth curve through `pts` (Catmull-Rom, n steps a span) and a half-width for each of its points."""
    ext = [pts[0]] + list(pts) + [pts[-1]]
    out, w = [], []
    for i in range(1, len(ext) - 2):
        p0, p1, p2, p3 = ext[i - 1], ext[i], ext[i + 1], ext[i + 2]
        for k in range(n):
            t = k / float(n)
            out.append(tuple(0.5 * (2 * p1[j] + (p2[j] - p0[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t * t +
                                    (3 * p1[j] - p0[j] - 3 * p2[j] + p3[j]) * t * t * t) for j in (0, 1)))
            w.append(widths[i - 1] + (widths[i] - widths[i - 1]) * t)
    return out + [tuple(pts[-1])], w + [widths[-1]]


def _yk_tail(draw, pts):
    """One fox tail from its root through `pts`: a fat brush coming to a point, its last third white."""
    c, w = _yk_curve(pts, [1.7, 3.9, 3.8, 0.7])
    tip = pts[-1]
    cel(draw, Limb(c, w), YK_FOX, sh=(0.8, 0.8), regions=[(Ell(tip[0], tip[1], 5.6, 5.6), YK_WHITE)])


def _yk_ear(draw, ex, by, lean, k=1.0, inner=True, far=False):
    """A fox's ear standing on (ex, by): tall, broad at the foot, its tip dark and its inside pale.
    The old ones were 6 units of orange spike on white hair: an oni's horns."""
    col = YK_FOX if not far else shade(YK_FOX, 0.7)
    tip = (ex + lean, by - 11.6)
    pts = bez((ex - 3.8 * k, by + 1.0), (ex - 3.4 * k + lean * 0.3, by - 7.0), tip, 5) + \
        bez(tip, (ex + 3.4 * k + lean * 0.5, by - 7.0), (ex + 3.8 * k, by + 1.0), 5)[1:]
    cel(draw, Poly(pts), col, sh=(0.5, 0.5),
        regions=[(Poly([(ex - 9, by - 7.0), (ex + 9, by - 7.0), (ex + 9, by - 14), (ex - 9, by - 14)]), YK_TIP if not far else shade(YK_TIP, 0.6))])
    if inner:
        Poly([(ex - 2.0 * k, by - 0.4), (ex + lean * 0.5, by - 6.4), (ex + 2.0 * k, by - 0.4)]).draw(draw, fill=YK_INNER)


def _yk_mask(draw, mx, my, ang):
    """The fox mask pushed up on the side of her head: white, its eyes, nose and ear tips in red."""
    def T(pts):
        return xform(pts, mx, my, ang)
    cel(draw, Poly(T([(-3.9, -2.6), (-3.0, -6.2), (-1.3, -3.4), (1.3, -3.4), (3.0, -6.2), (3.9, -2.6), (3.3, 1.6), (0.0, 5.0), (-3.3, 1.6)])),
        YK_WHITE, sh=(0.5, 0.5), lw=0.8)
    for s in (-1, 1):
        Poly(T([(s * 3.0, -6.0), (s * 3.6, -3.6), (s * 2.0, -4.4)])).draw(draw, fill=YK_RED)
        stroke(draw, T([(s * 2.7, -1.2), (s * 0.9, -0.3)]), 1.0, YK_RED)
    Poly(T(arc_pts(0.0, 3.3, 0.9, 0.8, 0, 360)[:-1])).draw(draw, fill=YK_RED)


def _yk_sleeve(r, draw, side, pts=None, hand=True):
    """A kosode's sleeve: wide from the shoulder, the hand at its mouth and a pouch of cloth hanging
    behind the wrist, a red cord through the hem. `pts` (arm_to's) for an arm placed by hand: the
    sleeve then runs along the arm and its pouch hangs from the forearm's underside, wherever it is.
    With `hand=False` the hand is left for after what it holds; the hand's centre is returned."""
    near = r.near(side)
    col = YK_WHITE if near else shade(YK_WHITE, 0.8)
    red = YK_RED if near else shade(YK_RED, 0.8)
    k = r.d if r.d else side            # which way the mouth of the sleeve faces: forward in profile, outward head-on
    if pts is None:
        s, _, w, h = arm_pts(r, side)
        pts = [(s[0] - k * 2.2, s[1] - 1.5), (s[0] + k * 2.0, s[1] - 1.4), (w[0] + k * 2.6, w[1] - 0.2), (w[0] + k * 1.4, w[1] + 1.5),
               (w[0] - k * 3.4, w[1] + 5.0), (w[0] - k * 3.8, w[1] - 1.4)]
        cord = Poly([(w[0] + k * 2.2, w[1] + 0.2), (w[0] - k * 4.4, w[1] + 4.6), (w[0] - k * 4.4, w[1] + 3.2), (w[0] + k * 2.2, w[1] - 1.2)])
        cel(draw, Poly(pts), col, sh=(0.9, 0.6), regions=[(cord, red)])
        if hand:
            rig_hand(r, draw, side, SKIN, hand_r=2.0)
        return h
    s, _, w, h = pts
    ln = math.hypot(w[0] - s[0], w[1] - s[1]) or 1.0
    ux, uy = (w[0] - s[0]) / ln, (w[1] - s[1]) / ln
    nx, ny = -uy, ux                    # the underside: whichever side of the arm is down the screen
    if ny < -0.05 or (abs(ny) <= 0.05 and nx * k < 0):
        nx, ny = -nx, -ny
    m = (w[0] + ux * 1.0, w[1] + uy * 1.0)
    out = [(s[0] - nx * 2.0, s[1] - ny * 2.0), (m[0] - nx * 2.6, m[1] - ny * 2.6), (m[0] + nx * 2.4, m[1] + ny * 2.4),
           (w[0] + nx * 2.6 - ux * 3.0, w[1] + ny * 2.6 - uy * 3.0 + 3.6), (s[0] + nx * 1.8 - ux * 0.4, s[1] + ny * 1.8)]
    a, b = (m[0] - ux * 1.0, m[1] - uy * 1.0), (m[0] - ux * 2.2, m[1] - uy * 2.2)
    cord = Poly([(a[0] - nx * 4, a[1] - ny * 4), (a[0] + nx * 4, a[1] + ny * 4), (b[0] + nx * 4, b[1] + ny * 4), (b[0] - nx * 4, b[1] - ny * 4)])
    cel(draw, Poly(out), col, sh=(0.9, 0.6), regions=[(cord, red)])
    if hand:
        _sb.rig_hand_at(r, draw, side, h, SKIN, hand_r=2.0)
    return h


def _yk_ofuda(draw, x, y, ang, k=1.0):
    """A paper talisman pinched at its foot at (x, y), its length along `ang`, as the game flies it:
    cream (white paper on a white sleeve was nothing), bordered in red, a charm brushed down it in
    black and a red seal at its foot."""
    L, W = 8.6 * k, 2.4 * k
    cel(draw, Poly(xform([(-0.6, -W), (L, -W), (L, W), (-0.6, W)], x, y, ang)), YK_RED, sh=None, lw=0.6)
    Poly(xform([(0.4, -W + 0.75), (L - 0.8, -W + 0.75), (L - 0.8, W - 0.75), (0.4, W - 0.75)], x, y, ang)).draw(draw, fill=YK_PAPER)
    stroke(draw, xform([(2.6, 0.0), (L - 2.0, 0.2), (L - 2.6, 0.9)], x, y, ang), 0.8, YK_CHARM)
    cx, cy = xform([(1.5, 0.0)], x, y, ang)[0]
    Ell(cx, cy, 0.9 * k, 0.9 * k).draw(draw, fill=YK_RED)


def _yk_magatama(draw, x, y, t):
    """The comma-shaped jewel at her collar, lit with the foxfire's blue, its light swelling."""
    _sb.glow(draw, x, y, 3.2 + 0.5 * t, YK_JEWEL, strength=0.8)
    cel(draw, Poly(arc_pts(x, y, 1.5, 1.5, -40, 250, 12) + [(x - 0.4, y + 2.9)]), YK_JEWEL, sh=(0.3, 0.3), lw=0.6)
    Ell(x - 0.4, y - 0.4, 0.5, 0.5).draw(draw, fill=(240, 250, 255))


def draw_yokai(draw, ox, oy, direction, frame):
    r = rig(ox, oy, direction, frame, build=0.94, main=0)          # she places her own arms
    p, d, b = r.pose, r.d, r.breath
    walk = p.kind == "walk"
    # the tails swing with the stride, sway with the breath, stream back as she throws
    wag = r.wind * (1.0 if walk else 1.5)
    cx, hip = r.cx, r.hip_y
    hx, hy = r.hx, r.head_cy
    fs = d if d else (1 if r.back else -1)                         # the hand the foxfire is thrown from
    of = -fs if not d else -d                                       # the hand with the talisman
    # Where the hands are. Standing they hang in her sleeves. For "ready" the foxfire is drawn into the
    # throwing hand (past the cheek head-on, behind the nape in profile, low toward the camera from
    # behind) and a talisman held up in the other; for "strike" the throwing hand is out at the mark and
    # the flame gone from it, flown.
    fire_at = ofuda_at = None
    if p.ready:
        if d:
            fire_at, ofuda_at, oang = (cx - d * 10.6, r.sh_y - 1.4), (cx + d * 10.0, r.sh_y + 3.2), -90 + d * 16
        elif r.back:
            fire_at, ofuda_at, oang = (cx + fs * 11.0, hip + 0.6), (cx + of * 13.0, r.sh_y - 2.2), -90 + of * 18
        else:
            fire_at, ofuda_at, oang = (cx + fs * 14.4, r.sh_y - 4.4), (cx + of * 12.0, r.sh_y + 3.2), -90 + of * 24
    elif p.strike:
        if d:
            fire_at, ofuda_at, oang = (cx + d * 9.6, r.sh_y + 1.6), (cx - d * 6.4, r.sh_y + 6.6), 90 + d * 60
        elif r.back:
            fire_at, ofuda_at, oang = (cx + fs * 10.4, r.sh_y + 2.4), (cx + of * 13.0, r.sh_y - 1.4), -90 + of * 26
        else:
            fire_at, ofuda_at, oang = (cx + fs * 7.4, r.sh_y + 2.8), (cx + of * 13.4, r.sh_y + 1.8), -90 + of * 62

    def arm(side, at, ofuda=False):
        if at is None:
            return _yk_sleeve(r, draw, side)
        h = _yk_sleeve(r, draw, side, _sb.arm_to(r, side, at[0], at[1], stretch=1.5), hand=not ofuda)
        if ofuda:
            _yk_ofuda(draw, h[0], h[1], oang)
            _sb.rig_hand_at(r, draw, side, h, SKIN, hand_r=2.0)
        return h

    def tails():
        # three, each big enough to be a tail, fanned so that every one of them shows
        if d:
            def P(u, v):
                return (cx - d * u, hip - v)
            _yk_tail(draw, [P(3.0, -1.0), P(8.0, -4.0), P(14.0, -5.6 - wag * 0.5), P(19.6, -3.6 - wag)])
            _yk_tail(draw, [P(3.0, 1.0), P(8.0, 4.4), P(14.4, 8.4 + wag * 0.6), P(18.4, 14.6 + wag)])
            _yk_tail(draw, [P(3.0, 0.0), P(9.4, 0.4), P(16.4, 1.6 - wag * 0.6), P(21.6, 5.6 - wag)])
        elif r.back:
            # from behind they are the nearest thing to the camera: a fan of three over her back
            for s in (-1, 1):
                _yk_tail(draw, [(cx + s * 1.0, hip + 0.6), (cx + s * 9.0, hip - 2.0), (cx + s * (16.2 + wag * 0.6 * s), hip - 7.4),
                                (cx + s * 19.4 + wag, hip - 14.4)])
            _yk_tail(draw, [(cx, hip + 1.6), (cx + wag * 0.4, hip - 4.0), (cx + wag * 1.0, hip - 9.0), (cx + wag * 1.8, hip - 13.6)])
        else:
            _yk_tail(draw, [(cx - 1.0, hip + 1.0), (cx - 9.0, hip + 3.4), (cx - 16.0, hip + 3.6 + wag * 0.5), (cx - 21.0, hip - 0.4 + wag)])
            _yk_tail(draw, [(cx - 1.0, hip), (cx - 9.6, hip - 2.6), (cx - 16.6, hip - 8.0 - wag * 0.6), (cx - 19.4, hip - 15.0 - wag)])
            _yk_tail(draw, [(cx + 1.0, hip), (cx + 9.6, hip - 1.6), (cx + 16.8, hip - 6.4 + wag * 0.6), (cx + 20.0, hip - 13.0 + wag)])

    def held_fire():
        """The foxfire drawn into her palm for the throw, swollen, standing on her fingers."""
        x, y = fire_at[0] + (0 if d else fs * 0.6), fire_at[1] - 1.6
        _sb.glow(draw, x, y - 4.0, 7.0, YK_FIRE[1], strength=0.7)
        flame(draw, x, y, 7.0, 10.6, YK_FIRE, sway=-(d or fs) * 1.4)

    def thrown():
        """The foxfire flown from her hand, as the game flies it: a teardrop of blue flame, its tail
        behind it and rising."""
        if d:
            x, y = cx + d * 20.6, r.sh_y + 1.4
            _sb.burst(draw, fire_at[0] + d * 1.4, fire_at[1], 4.0, YK_FIRE[1], points=5, rot=d * 12)
            _sb.comet(draw, x - d * 1.4, y - 0.6, 20 if d > 0 else 160, 7.6, 3.0, YK_THROWN)
            _sb.flare(draw, x, y, 3.3, YK_THROWN)
        elif r.back:
            x, y = _sb.beside_head(r, fs, up=7.6, out=0.8)
            _sb.comet(draw, x, y, -90 - fs * 26, 6.0, 2.6, YK_THROWN)
            _sb.flare(draw, x, y, 3.2, YK_THROWN)
        else:
            # coming at the camera, off to her side clear of the body: a ball of blue fire, its tongue
            # of flame licking up behind it
            x, y = cx + fs * 14.0, r.sh_y + 6.6
            _sb.burst(draw, fire_at[0] + fs * 0.6, fire_at[1] + 0.4, 5.0, YK_FIRE[1], points=5, rot=-90)
            flame(draw, x - fs * 0.6, y - 1.0, 6.0, 9.6, YK_THROWN, sway=fs * 1.6)
            _sb.flare(draw, x, y, 3.8, YK_THROWN)

    if r.back and p.strike:
        thrown()                                                    # the throw is beyond her
    if d:
        arm(-d, ofuda_at, ofuda=ofuda_at is not None)
    if not r.back:
        tails()
    # a shrine maiden's white kosode and red hakama, hemmed in gold
    rig_legs(r, draw, YK_RED, (60, 50, 60))
    rig_torso(r, draw, YK_WHITE)
    rig_robe(r, draw, YK_RED, trim=YK_GOLD, top=r.waist_y + 0.4, hem=r.base_y - 2.6, flare=3.0, split=True)
    rig_belt(r, draw, shade(YK_RED, 0.9), buckle=GOLD)
    if not r.back:
        cel(draw, Poly([(cx - 2.8 + d * 1.6, r.sh_y - 2.2), (cx + 2.8 + d * 1.6, r.sh_y - 2.2), (cx + d * 1.6, r.sh_y + 3.0)]), YK_RED, sh=None, lw=0.6)
        _yk_magatama(draw, cx + d * 1.8, r.sh_y + 4.6, p.t if not walk else 0)
    if d:
        arm(d, fire_at)
    else:
        arm(of, ofuda_at, ofuda=ofuda_at is not None)
        if not (r.back and p.ready):
            arm(fs, fire_at)
    if r.back:
        tails()
        if p.ready:
            arm(fs, fire_at)                                        # drawn back toward the camera, over the tails
    by = hy - 10.2
    # an ear turns as she listens, at the breath's peak
    flick = (0.0, 0.6, 1.6)[p.t] if p.idle else 0.0
    if d:
        _yk_ear(draw, hx + d * 4.2, by, -d * 1.2, 0.8, inner=False, far=True)
    rig_head(r, draw, SKIN, hair=YK_FOX, style=YK_STYLE, eye_color=YK_EYE,
             expression="fangs" if p.strike else "smirk", mood="sharp")
    if d:
        _yk_ear(draw, hx - d * 1.6, by, -d * (1.8 - flick), 0.82)
    else:
        for s in (-1, 1):
            _yk_ear(draw, hx + s * 6.8, by, s * (2.0 + (flick if s > 0 else 0.0)), inner=not r.back)
    if r.back:
        # the mask's red cord round the back of her head, tied in a bow: what she has behind her
        clipped(draw, Ell(hx, hy - 0.6, r.head_rx + 1.7, r.head_ry + 1.7),
                lambda l: stroke(l, bez((hx - 15.0, hy - 3.4), (hx, hy + 6.2), (hx + 15.0, hy - 3.4), 8), 1.4, YK_RED))
        by2 = hy + 1.6
        for s in (-1, 1):
            cel(draw, Poly([(hx + s * 0.6, by2 + 0.6), (hx + s * 3.0, by2 + 6.0), (hx + s * 0.8, by2 + 5.0)]), YK_RED, sh=None, lw=0.6)
            cel(draw, Poly([(hx, by2), (hx + s * 4.6, by2 - 2.8), (hx + s * 5.0, by2 + 2.0)]), YK_RED, sh=(0.4, 0.4), lw=0.6)
        cel(draw, Ell(hx, by2, 1.4, 1.4), YK_RED, sh=None, lw=0.6)
    elif d:
        stroke(draw, [(hx - d * 8.6, hy - 3.4), (hx - d * 14.0, hy - 2.6)], 1.2, YK_RED)
        _yk_mask(draw, hx - d * 5.8, hy - 3.6, -d * 8.0)
    else:
        _yk_mask(draw, hx + 9.4, hy - 4.6, 16.0)
    # foxfire: two flames that hover either side of her (ahead and behind, in profile) and bob in
    # turn. They used to circle her, and on every stride both sat on her mouth and chest. Standing
    # they bob with the breath, one up as the other sinks, and flicker; for an attack the one on her
    # throwing side is in her hand, then flown
    if walk:
        bob, sway = [0.0, 1.4, 0.0, -1.4][frame], wag
    else:
        bob, sway = 1.3 * b, (0.0, 0.9, -0.7)[p.t]
    if d:
        spots = ((cx + d * 14.6, r.sh_y + 3.0 + bob), (cx - d * 19.6, hip - 21.0 - bob))
        taken = 0
    else:
        spots = ((cx - 19.2, hy + 5.0 + bob), (cx + 19.2, hy + 5.0 - bob))
        taken = 0 if fs < 0 else 1
    for i, (fx, fy) in enumerate(spots):
        if p.acting and i == taken:
            continue
        flame(draw, fx, fy, 5.4, 8.0, YK_FIRE, sway=sway * (1 if i else -1))
    if p.ready:
        held_fire()
    elif p.strike and not r.back:
        thrown()


# ===================================================================
# GOLEM (98) -- stacked stone, glowing runes, boulder fists
# ===================================================================

GOL = (150, 146, 140)
GOL_MID = (126, 122, 120)       # the block under the chest and the forearms: three tones of stone, so the stack reads as a stack
GOL_DK = (100, 96, 98)
GOL_RUNE = (110, 230, 240)
GOL_MOSS = (110, 164, 82)
GOL_GROOVE = (58, 62, 80)       # what the runes are cut into the stone with

# The runes, as strokes about their middle: one on the chest, one on the back, one on each shoulder
# (which is the one a profile shows). Few strokes and wide ones: at 0.7 they were hairlines in game,
# and the chest's ring with a fork in it was a peace sign.
GOL_CHEST = (((-2.7, 4.4), (3.1, -0.7), (0.0, -3.7), (-3.1, -0.7), (2.7, 4.4)),)
GOL_BACK = (((0.0, -4.4), (0.0, 4.5)), ((-3.3, -4.2), (0.0, -0.4), (3.3, -4.2)))
GOL_SHOULDER = (((0.0, -2.1), (1.9, 0.0), (0.0, 2.1), (-1.9, 0.0), (0.0, -2.1)),)


def _stone(draw, x, y, rx, ry, color=GOL, jitter=(1.0, 0.92, 1.06, 0.96, 1.02, 0.9), n=8, moss=False):
    pts = []
    for i in range(n):
        a = math.radians(i * 360.0 / n + 20)
        k = jitter[i % len(jitter)]
        pts.append((x + rx * k * math.cos(a), y + ry * k * math.sin(a)))
    cel(draw, Poly(pts), color, sh=(1.0, 1.0), hi=(0.6, 0.6))
    if moss:
        cel(draw, Poly([(x - rx * 0.8, y - ry * 0.5), (x - rx * 0.2, y - ry * 0.96), (x + rx * 0.5, y - ry * 0.8), (x, y - ry * 0.4)]),
            GOL_MOSS, sh=None, line=False)


def _gol_rune(draw, x, y, strokes, color, w=1.2):
    """A rune about (x, y): each stroke a dark groove in the stone with the light lying in it."""
    for pts in strokes:
        stroke(draw, [(x + u, y + v) for (u, v) in pts], w + 1.2, GOL_GROOVE)
    for pts in strokes:
        stroke(draw, [(x + u, y + v) for (u, v) in pts], w, color)


GOL_IRON = (92, 102, 140)       # the bands round its forearms: blued iron, a cold step off the warm grey stone
GOL_RIVET = (238, 190, 104)     # bronze: its one trim metal
GOL_HOT = (216, 255, 255)       # a rune at its brightest, as the light runs through it
GOL_ROCK = (140, 125, 105)      # the boulder it bowls, as the game flies it: warm grey, shaded brown, lit pale
GOL_ROCK_DK = (82, 68, 56)
GOL_ROCK_LT = (184, 168, 144)
GOL_DUST = (206, 190, 158)
GOL_ARC = (120, 232, 244)       # the swing's wake, in rune-light


def _gol_boulder(draw, x, y, rad, rot=0.0):
    """The boulder it bowls, as the game draws it: a lumpy warm-grey rock lit from the upper left, a crack across it."""
    pts = []
    for i, k in enumerate((1.0, 0.86, 0.98, 0.9, 1.04, 0.84, 0.96, 0.9)):
        a = math.radians(rot + i * 45.0 + 10.0)
        pts.append((x + rad * k * math.cos(a), y + rad * k * 0.92 * math.sin(a)))
    cel(draw, Poly(pts), GOL_ROCK, sh=(rad * 0.26, rad * 0.26), tone=GOL_ROCK_DK, hi=(rad * 0.12, rad * 0.12), hi_tone=GOL_ROCK_LT)
    stroke(draw, [(x - rad * 0.34, y - rad * 0.6), (x + rad * 0.04, y - rad * 0.12), (x - rad * 0.12, y + rad * 0.4)], 0.7, GOL_ROCK_DK)


def _gol_arm(draw, sh, fist, far=False, light=None, k=1.0):
    """An arm of stones from the shoulder `sh` to the fist: an upper stone, a forearm bound in an iron
    band riveted in bronze, and a great dark fist with a seam of rune-light across its knuckles."""
    tone = (lambda c: c) if not far else (lambda c: shade(c, 0.6))
    (sx, sy), (fx, fy) = sh, fist
    ln = math.hypot(fx - sx, fy - sy) or 1.0
    ux, uy = (fx - sx) / ln, (fy - sy) / ln
    a = (sx + (fx - sx) * 0.3, sy + (fy - sy) * 0.3)
    b = (sx + (fx - sx) * 0.64, sy + (fy - sy) * 0.64)
    _stone(draw, a[0], a[1], 3.6 * k, 3.4 * k, tone(GOL_MID))
    _stone(draw, b[0], b[1], 4.5 * k, 4.1 * k, tone(GOL))
    nx, ny = -uy, ux
    w, h = 4.0 * k, 1.3 * k
    c = (b[0] + ux * 0.6, b[1] + uy * 0.6)
    band = Poly([(c[0] + nx * w - ux * h, c[1] + ny * w - uy * h), (c[0] + nx * w + ux * h, c[1] + ny * w + uy * h),
                 (c[0] - nx * w + ux * h, c[1] - ny * w + uy * h), (c[0] - nx * w - ux * h, c[1] - ny * w - uy * h)])
    cel(draw, band, tone(GOL_IRON), sh=(0.4, 0.4), lw=0.8)
    if not far:
        for t in (-1, 1):
            Ell(c[0] + nx * t * 2.4, c[1] + ny * t * 2.4, 0.65, 0.65).draw(draw, fill=GOL_RIVET)
    if light == GOL_HOT and not far:
        _sb.glow(draw, fx, fy, 8.0 * k, GOL_RUNE, strength=0.6)
    _stone(draw, fx, fy, 5.8 * k, 5.3 * k, tone(GOL_DK))
    # the curled fingers: grooves across its knuckles, which face the way the arm hangs
    for t in (-1, 0, 1):
        gx, gy = fx + ux * 2.0 * k + nx * t * 2.1 * k, fy + uy * 2.0 * k + ny * t * 2.1 * k
        stroke(draw, [(gx - ux * 1.4 * k, gy - uy * 1.4 * k), (gx + ux * 1.2 * k, gy + uy * 1.2 * k)], 0.7, shade(tone(GOL_DK), 1.5))


def _gol_pauldron(draw, x, y, light, far=False, k=1.0):
    """A shoulder of one great stone, a diamond rune cut in it and moss on its top: the golem's pauldron."""
    _stone(draw, x, y, 6.2 * k, 5.4 * k, GOL if not far else shade(GOL, 0.6), jitter=(1.0, 0.94, 1.04, 0.98, 1.02, 0.92))
    blob(draw, [Ell(x - 1.4 * k, y - 4.6 * k, 3.6 * k, 1.5 * k), Ell(x + 2.2 * k, y - 4.2 * k, 2.4 * k, 1.2 * k)],
         GOL_MOSS if not far else shade(GOL_MOSS, 0.6), sh=(0.0, 0.6))
    if not far:
        if light == GOL_HOT:
            _sb.glow(draw, x + 0.4, y + 0.6, 5.0 * k, GOL_RUNE, strength=0.7)
        _gol_rune(draw, x + 0.4, y + 0.6, GOL_SHOULDER, light, 1.1)


def _gol_runes(p, frame):
    """The light in its runes, part by part (the core in its chest, its shoulders, its fists). Walking they
    flicker as it stomps; standing the light runs out from the core to the shoulders to the fists and back
    (idle plays 0, 4, 5, 4), and for an attack every rune burns."""
    if p.kind == "walk":
        on = (0, 1, 0, 1)[frame]
        return {"core": GOL_RUNE, "shoulder": GOL_RUNE if on else lit(GOL_RUNE, 0.5), "fist": lit(GOL_RUNE, 0.5) if on else GOL_RUNE}, 0
    if p.acting:
        return {"core": GOL_HOT, "shoulder": GOL_HOT, "fist": GOL_HOT}, 3
    hot = ("core", "shoulder", "fist")[p.t]
    return dict((k, GOL_HOT if k == hot else GOL_RUNE) for k in ("core", "shoulder", "fist")), p.t


def _gol_head(draw, hx, hy, d, back, mood, eye):
    """A squarish stone head with a heavy brow ledge, eyes of rune-light glowing out from under it, moss
    and a sprout on its crown. `mood`: "calm", "set" (the brow lowered), "roar" (a mouth opened on light)."""
    head = Poly([(hx - 7.8, hy - 5.6), (hx - 5.8, hy - 8.0), (hx + 5.8, hy - 8.0), (hx + 7.8, hy - 5.6), (hx + 8.2, hy + 3.2),
                 (hx + 6.0, hy + 6.0), (hx - 6.0, hy + 6.0), (hx - 8.2, hy + 3.2)])
    cel(draw, head, GOL, sh=(1.4, 1.2), hi=(0.8, 0.8))
    if back:
        cap = [(-8.0, -5.4), (-5.8, -8.6), (-2.0, -9.6), (3.4, -9.2), (6.2, -8.2), (8.0, -5.4), (8.0, -3.6), (-8.0, -3.6)]
        blob(draw, [Poly([(hx + u, hy + v) for (u, v) in cap]), Ell(hx - 4.8, hy - 3.2, 3.3, 2.7), Ell(hx + 0.8, hy - 2.4, 3.0, 3.5),
                    Ell(hx + 5.6, hy - 3.6, 2.6, 2.1)], GOL_MOSS, sh=(0.8, 1.0))
        stroke(draw, [(hx + 4.4, hy + 1.6), (hx + 2.8, hy + 3.4), (hx + 4.2, hy + 5.2)], 0.9, shade(GOL, 1.8))
    else:
        blob(draw, [Ell(hx - 2.0, hy - 7.6, 5.2, 2.2), Ell(hx + 3.4, hy - 7.4, 3.4, 1.8)], GOL_MOSS, sh=(0.0, 0.6))
    sx0 = hx + 1.4 - d * 1.0
    stroke(draw, [(sx0, hy - 8.8), (sx0 + 0.4, hy - 12.0)], 0.6, shade(GOL_MOSS, 1.2))
    leaf(draw, sx0 + 0.4, hy - 11.6, -30, 3.6, 2.2, lit(GOL_MOSS, 0.6), vein=False)
    leaf(draw, sx0 + 0.2, hy - 11.2, -150, 3.0, 2.0, GOL_MOSS, vein=False)
    if back:
        return
    bx0 = hx + d * 2.0
    bw2 = 7.2 if not d else 5.4
    tilt = 0.0 if mood == "calm" else 1.3
    # the brow ledge, lowered toward the middle when it means it
    if d:
        brow = Poly([(bx0 - d * bw2, hy - 3.8), (bx0 + d * bw2, hy - 3.8 + tilt), (bx0 + d * bw2, hy - 1.2 + tilt), (bx0 - d * bw2, hy - 1.4)])
    else:
        brow = Poly([(bx0 - bw2, hy - 3.8), (bx0 - 1.0, hy - 3.6 + tilt), (bx0 + 1.0, hy - 3.6 + tilt), (bx0 + bw2, hy - 3.8),
                     (bx0 + bw2, hy - 1.4), (bx0 + 1.0, hy - 1.2 + tilt), (bx0 - 1.0, hy - 1.2 + tilt), (bx0 - bw2, hy - 1.4)])
    cel(draw, brow, GOL_DK, sh=None)
    Poly([(bx0 - bw2 + 0.6, hy - 1.4), (bx0 + bw2 - 0.6, hy - 1.4), (bx0 + bw2 - 1.4, hy + 1.8), (bx0 - bw2 + 1.4, hy + 1.8)]).draw(
        draw, fill=shade(GOL, 1.6))
    for s in ((-1, 1) if not d else (d, -d)):
        kk = 1.0 if not d or s == d else 0.6
        ex = bx0 + s * 3.4 * (1 if not d else 0.9)
        if eye == GOL_HOT:
            _sb.glow(draw, ex, hy + 0.2, 3.4 * kk, GOL_RUNE, strength=0.8)
        cel(draw, Ell(ex, hy + 0.2, 1.9 * kk, 1.4), eye if eye != GOL_HOT else GOL_RUNE, sh=None, line=False)
        Ell(ex - 0.4 * kk, hy - 0.1, 0.7 * kk, 0.55).draw(draw, fill=(240, 255, 255))
    mx = bx0 + (d * 0.6 if d else 0.0)
    if mood == "roar":
        cel(draw, RRect(mx - 2.8, hy + 2.8, mx + 2.8, hy + 5.4, 0.8), GOL_GROOVE, sh=None, lw=0.6)
        Poly([(mx - 2.0, hy + 4.4), (mx + 2.0, hy + 4.4), (mx + 1.4, hy + 5.0), (mx - 1.4, hy + 5.0)]).draw(draw, fill=GOL_RUNE)
    else:
        stroke(draw, [(mx - 2.4, hy + 4.0), (mx + 2.4, hy + 4.0)], 1.0, shade(GOL, 1.8))


def draw_golem(draw, ox, oy, direction, frame):
    """The Golem: a fortress of stone the size of a doorway, its head sunk between two great shoulder
    stones, arms of stones bound in iron and riveted in bronze, fists that hang to its knees, moss on its
    shoulders and a sprout on its crown, and runes cut through it that burn in the light of the stone wall
    it raises. It lays itself out. Standing it breathes, its chest and head riding up on its legs, and the
    light runs through its runes, out from the core in its chest to its shoulders and its fists and back.
    It attacks by bowling its boulder along the ground, as the game rolls it: the rock swung up behind it
    in one fist, crouched ("ready"), then swung through underarm and let go to roll at the mark, dust
    kicked up off its back, the swing's wake in rune-light and its brow down over a mouth opened on light
    ("strike"). Not the Earthshaker's heave over the head, nor the Cyclops's throw from beside his head,
    nor the Glacier's punch."""
    m = _sb.carry(direction)
    p, d = m.p, m.d
    _, back, base, cx, ph = creature_setup(ox, oy, direction, frame)
    walk = p.kind == "walk"
    runes, step = _gol_runes(p, frame)
    # the upper body's carriage: down on its legs as it breathes in and up at the peak, crouched for the
    # backswing, thrown forward into the bowl
    if p.idle:
        Y, L, U = -0.9 * m.breath, 0.0, 0.0
    elif p.ready:
        Y, L, U = 1.8, 1.2, 0.0
    elif p.strike:
        Y, L, U = 1.6, 2.2, 1.8
    else:
        Y, L, U = 0.0, 0.0, 0.0
    s = (1 if back else -1) if not d else d                 # the arm it bowls with
    bx = cx + (ph * 1.0 if not d else 0.0)
    mood = "roar" if p.strike else ("set" if p.ready else "calm")
    eye = GOL_HOT if p.acting else (runes["core"] if not walk else GOL_RUNE)

    def legs():
        for side in ((-1, 1) if not d else (-d, d)):
            near = not d or side == d
            fwd = ph * side if not d else (ph if near else -ph)
            if d:
                lx, ly = cx + d * fwd * 2.8 + side * 1.0, base - (1.8 if fwd > 0 else 0.0)
                if p.strike and near:
                    lx += d * 3.2                           # a step into the bowl
            else:
                lx, ly = cx + side * 5.6, base - (2.4 if fwd < 0 else 0.0)
            col = GOL_DK if near else shade(GOL_DK, 0.6)
            cel(draw, RRect(lx - 4.4, ly - 8.6, lx + 4.4, ly + 0.2, 1.8), col, sh=(0.6, 0.6))
            cel(draw, RRect(lx - 4.6, ly - 2.6, lx + 4.6, ly + 0.2, 1.0), shade(col, 0.6), sh=None, lw=0.8)

    def boulder_rolling(x, y, rad, ang):
        """Let go, on the ground and rolling, dust kicked up off its back."""
        bk = -math.cos(math.radians(ang)), -math.sin(math.radians(ang))
        _sb.puff(draw, x + bk[0] * (rad + 2.4), y + rad * 0.5 + bk[1] * 2.0, 2.6, GOL_DUST, drift=bk[0])
        _sb.puff(draw, x + bk[0] * (rad + 5.6), y + rad * 0.3 + bk[1] * 3.6, 2.0, GOL_DUST, drift=bk[0] * 1.4)
        _gol_boulder(draw, x, y, rad, rot=ang + 30)

    if d:
        def X(u):
            return cx + d * u
        top = base + Y
        # hunched: a deep chest with a hump of moss over its back, the head thrust forward and low off its front
        sh_far, sh_near = (X(-2.8 + L + U), top - 28.0), (X(-1.0 + L + U), top - 28.2)
        fwd = ph
        # where each fist is
        far_fist = (X(-0.6 - fwd * 3.2 + U * 0.6), base - 10.4 - abs(fwd) * 0.6)
        near_fist = (X(2.2 + fwd * 3.4), base - 10.6 - abs(fwd) * 0.6)
        held = None
        if p.idle:
            far_fist, near_fist = (X(-0.6), base - 10.6 - m.breath * 0.3), (X(2.2), base - 10.8 - m.breath * 0.3)
        elif p.ready:
            far_fist, near_fist = (X(11.6), base - 13.6), (X(-12.4 + L), top - 32.0)
            held = (X(-14.0 + L), top - 39.4)
        elif p.strike:
            far_fist, near_fist = (X(-7.0 + U), base - 15.0), (X(10.4 + L + U), base - 15.4)
        _gol_arm(draw, sh_far, far_fist, far=True)
        legs()
        belly = [(-8.0, -17.6), (7.6, -17.8), (8.8, -12.4), (7.2, -7.8), (-7.0, -7.8), (-8.6, -12.4)]
        cel(draw, Poly([(X(u + U + L * 0.3), base + v + Y * 0.4) for (u, v) in belly]), GOL_MID, sh=(1.2, 1.0))
        chest = [(-9.6, -30.6), (-4.0, -33.4), (3.0, -33.0), (9.6, -29.4), (11.0, -23.0), (9.4, -16.6), (-6.4, -15.6), (-9.6, -20.6),
                 (-10.6, -26.6)]
        cel(draw, Poly([(X(u + L + U), top + v) for (u, v) in chest]), GOL, sh=(1.8, 1.4), hi=(1.0, 1.0))
        # a seam of light from the shoulder to the core at its breastbone
        _gol_rune(draw, 0, 0, (((X(3.4 + L + U), top - 27.0), (X(6.4 + L + U), top - 23.6), (X(9.6 + L + U), top - 22.6)),), runes["core"], 1.0)
        stroke(draw, [(X(-7.6 + L + U), top - 22.6), (X(-5.6 + L + U), top - 20.4), (X(-6.6 + L + U), top - 18.0)], 0.9, shade(GOL, 1.8))
        blob(draw, [Ell(X(-6.0 + L + U), top - 31.4, 4.6, 1.9), Ell(X(-1.4 + L + U), top - 33.2, 3.4, 1.5)], GOL_MOSS, sh=(0.0, 0.6))
        _gol_head(draw, X(7.6 + L * 1.3 + U), top - 33.6, d, False, mood, eye)
        if held is not None:
            _gol_boulder(draw, held[0], held[1], 4.8, rot=20)
        _gol_arm(draw, sh_near, near_fist, light=runes["fist"])
        _gol_pauldron(draw, X(-1.2 + L + U), top - 30.0, runes["shoulder"])
        if p.strike:
            a0, a1 = (215, 28) if d > 0 else (-35, 152)
            _sb.slash(draw, X(-0.8 + L + U), top - 27.6, 13.6, a0, a1, GOL_ARC, width=4.2)
            boulder_rolling(X(18.8 + U * 0.3), base - 4.4, 4.2, 0 if d > 0 else 180)
        return

    top = base + Y
    sh_l, sh_r = (bx - 15.0, top - 28.4), (bx + 15.0, top - 28.4)
    fists = {}
    for side in (-1, 1):
        fwd = -ph * side
        fists[side] = (bx + side * 17.4, base - 11.6 - fwd * 1.6)
        if p.idle:
            fists[side] = (bx + side * 17.4, base - 11.8 - m.breath * 0.3)
    held = None
    near_k = 1.0
    if p.ready:
        if back:
            fists[s], held = (bx + s * 17.8, base - 16.0), (bx + s * 18.2, base - 23.4)
        else:
            fists[s], held = (bx + s * 18.4, top - 38.4), (bx + s * 17.2, top - 45.6)
        fists[-s] = (bx - s * 8.6, base - 14.4) if not back else (bx - s * 17.4, base - 12.0)
    elif p.strike:
        if back:
            fists[s] = (bx + s * 16.4, top - 40.0)
        else:
            fists[s], near_k = (bx + s * 6.4, base - 10.4), 1.12
        fists[-s] = (bx - s * 17.6, base - 13.6)
    behind = []                                             # what is drawn before the body: beyond it, from behind
    if back and p.strike:
        a0, a1 = (122, -58) if s > 0 else (58, 238)
        _sb.slash(draw, bx + s * 10.8, top - 24.0, 11.6, a0, a1, GOL_ARC, width=4.0)
        boulder_rolling(bx + s * 19.6, base - 7.0, 3.6, -90 + s * 30)
        _gol_arm(draw, (sh_r if s > 0 else sh_l), fists[s], light=runes["fist"])
        behind.append(s)
    legs()
    belly = [(-9.6, -18.0), (9.6, -18.0), (10.6, -12.6), (9.0, -7.8), (-9.0, -7.8), (-10.6, -12.6)]
    cel(draw, Poly([(bx + u, base + v + Y * 0.4) for (u, v) in belly]), GOL_MID, sh=(1.4, 1.0),
        regions=[(Poly([(bx - 20, base - 18.4 + Y * 0.4), (bx + 20, base - 18.4 + Y * 0.4), (bx + 20, base - 14.8 + Y * 0.4),
                        (bx - 20, base - 14.8 + Y * 0.4)]), shade(GOL_MID))])
    chest = [(-12.4, -34.0), (12.4, -34.0), (13.4, -29.0), (10.6, -18.0), (8.4, -15.6), (-8.4, -15.6), (-10.6, -18.0), (-13.4, -29.0)]
    cel(draw, Poly([(bx + u, top + v) for (u, v) in chest]), GOL, sh=(1.8, 1.4), hi=(1.0, 1.0))
    core = (bx, top - 24.4)
    if back:
        _sb.glow(draw, core[0], core[1], 6.0 + 1.2 * (step == 0) + (1.6 if p.acting else 0.0), GOL_RUNE, strength=0.55)
        _gol_rune(draw, core[0], core[1], GOL_BACK, runes["core"], 1.4)
        stroke(draw, [(bx + 9.4, top - 23.6), (bx + 7.2, top - 21.6), (bx + 8.2, top - 19.4)], 0.9, shade(GOL, 1.8))
    else:
        _sb.glow(draw, core[0], core[1], 6.0 + 1.2 * (step == 0) + (1.6 if p.acting else 0.0), GOL_RUNE, strength=0.55)
        for side in (-1, 1):                                # seams of light out to the shoulders
            _gol_rune(draw, 0, 0, (((core[0] + side * 4.6, core[1] - 3.4), (core[0] + side * 7.6, top - 30.0)),), runes["shoulder"], 0.8)
        _gol_rune(draw, core[0], core[1], GOL_CHEST, runes["core"], 1.4)
        stroke(draw, [(bx - 9.4, top - 23.6), (bx - 7.2, top - 21.6), (bx - 8.2, top - 19.4)], 0.9, shade(GOL, 1.8))
    _gol_head(draw, bx, top - 37.0, 0, back, mood, eye)
    for side in (-1, 1):
        if side in behind:
            continue
        if not back and p.ready and side == s:
            _gol_boulder(draw, held[0], held[1], 4.6, rot=10)
        if not back and side == -s and p.ready:
            continue                                        # the other fist is across in front of it: drawn after
        if not back and side == s and p.strike:
            continue                                        # swung through toward us: drawn after
        _gol_arm(draw, (sh_r if side > 0 else sh_l), fists[side], light=runes["fist"])
    for side in (-1, 1):
        _gol_pauldron(draw, bx + side * 14.2, top - 31.0, runes["shoulder"])
    if not back and p.ready:
        _gol_arm(draw, (sh_r if -s > 0 else sh_l), fists[-s], light=runes["fist"])
    if not back and p.strike:
        a0, a1 = (-70, 104) if s > 0 else (250, 76)
        _sb.slash(draw, bx + s * 8.6, top - 23.0, 12.0, a0, a1, GOL_ARC, width=4.2)
        boulder_rolling(bx + s * 18.2, base - 4.8, 4.8, 90 - s * 10)
        _gol_arm(draw, (sh_r if s > 0 else sh_l), fists[s], light=runes["fist"], k=near_k)
    if back and p.ready:
        _gol_boulder(draw, held[0], held[1], 4.6, rot=10)
        _gol_arm(draw, (sh_r if s > 0 else sh_l), fists[s], light=runes["fist"])


# ===================================================================
# DJINN (99) -- blue skin, a topknot, gold bangles, a smoke tail from a lamp
# ===================================================================

from sprite_base import torso_shape as _dj_torso  # noqa: E402  (the vest is cut to it)

DJ_SKIN = (100, 146, 230)
DJ_VEST = (130, 60, 150)
DJ_SMOKE = (160, 146, 232)      # deeper than it was: (186, 176, 240) is the snow's own value in the engine
DJ_HAIR = (40, 36, 60)
DJ_SASH = (220, 60, 80)


def _dj_lamp(draw, x, g, k):
    """The lamp, standing on the ground at g: its spout comes up to a mouth just the -k side of x,
    where the smoke pours out of it (the smoke is drawn first, the spout's tip over its end); the
    bowl, the lid and the handle lie out toward k. One shape for every facing, mirrored by k."""
    bx = x + k * 5.4
    a0, a1 = (-112, 112) if k > 0 else (292, 68)
    cel(draw, Limb(arc_pts(bx + k * 5.3, g - 2.9, 2.1, 2.1, a0, a1, 10), 0.8, cap=False), GOLD, sh=None, lw=0.6)
    cel(draw, Poly([(bx - 2.2, g - 0.9), (bx + 2.2, g - 0.9), (bx + 2.9, g + 0.5), (bx - 2.9, g + 0.5)]), shade(GOLD, 0.9), sh=None, lw=0.7)
    blob(draw, [Ell(bx, g - 2.6, 5.2, 2.5), Limb([(x + k * 1.6, g - 2.6), (x - k * 1.6, g - 3.2), (x - k * 4.0, g - 4.7)], [1.9, 1.5, 1.0])],
         GOLD, sh=(0.6, 0.9))
    stroke(draw, [(bx - 2.6, g - 3.7), (bx - 0.2, g - 4.3)], 0.7, lit(GOLD, 1.8))
    cel(draw, Ell(bx + k * 0.2, g - 4.9, 2.7, 1.1), shade(GOLD, 0.9), sh=None, lw=0.7)
    cel(draw, Ell(bx + k * 0.2, g - 6.2, 0.9, 0.8), GOLD, sh=None, lw=0.6)


def _dj_tail(draw, x, y0, g, k, wave):
    """Where his legs would be: smoke, as wide as his waist under the sash at (x, y0) and
    narrowing in one curl down into the lamp's mouth. One plain shape: there are nine units
    between his sash and the lamp, and puffs that size are a ragged edge (the two it had beside
    the lamp, drawn as outlined circles, were a pair of chain links)."""
    # a gentle curve, and narrow by the time it turns: a wide stroke round a tight bend folds over itself
    pts = bez((x, y0), (x + k * (1.8 + wave * 1.1), y0 + 5.0), (x - k * 3.4, g - 5.1), 8)
    w = [6.6, 6.3, 5.6, 4.7, 3.8, 2.9, 2.1, 1.5, 1.0]
    core = Limb([(px - 0.9, py - 0.2) for (px, py) in pts[:7]], [3.0, 2.9, 2.5, 2.0, 1.5, 1.0, 0.4])
    cel(draw, Limb(pts, w, cap=True, cap0=True), DJ_SMOKE, sh=(1.2, 1.0), regions=[(core, lit(DJ_SMOKE, 1.0))])


DJ_RUBY = (226, 42, 84)         # the stone in his topknot's band and in his bracers, lit
DJ_TRAIL = ((92, 86, 222), (150, 150, 255), (226, 228, 255))   # the lamp's smoke as the game pours it: the Djinn's blue
DJ_CONJURE = (140, 128, 255)    # the light a lamp is conjured in (the game's glow round it)
DJ_SPARK = (255, 238, 150)


def _dj_bracer(draw, e, w, near, aw):
    """A broad gold cuff over the forearm from elbow `e` to wrist `w`, a ruby set in it."""
    a = (e[0] + (w[0] - e[0]) * 0.34, e[1] + (w[1] - e[1]) * 0.34)
    b = (e[0] + (w[0] - e[0]) * 0.9, e[1] + (w[1] - e[1]) * 0.9)
    col = GOLD if near else shade(GOLD, 0.6)
    cel(draw, Limb([a, b], [aw * 1.12, aw * 1.06], cap=False), col, sh=(0.4, 0.3), hi=(0.3, 0.3) if near else None, lw=0.7)
    if near:
        m = ((a[0] + b[0]) / 2.0, (a[1] + b[1]) / 2.0)
        gem(draw, m[0], m[1], 1.1, DJ_RUBY)


def _dj_smoke(draw, x, y, ux, uy, curl, n=3, k=1.0):
    """The blue smoke pouring from a lamp's spout at (x, y), billowing away along (ux, uy) in puffs that
    grow paler and smaller, curling to one side (`curl`) as they go. Puffs, not a tongue: drawn as a
    tapering jet it was a blade, an axe's head in his fist."""
    for i in range(n):
        t = i + 1.0
        px = x + ux * 3.0 * t * k - uy * curl * i * i * 0.5
        py = y + uy * 3.0 * t * k + ux * curl * i * i * 0.5
        _sb.puff(draw, px, py, (2.7 - 0.5 * i) * k, mix(DJ_TRAIL[1], DJ_TRAIL[2], i * 0.3), drift=ux * 0.6)
    sparkle(draw, x + ux * 5.4 * k - uy * 2.4, y + uy * 5.4 * k + ux * 2.4 - 1.0, 1.5, DJ_SPARK)


def _dj_lamp_small(draw, x, y, k, sc=1.0):
    """A lamp as the game flies it, in the hand or in the air: a gold bowl on a foot, its handle toward
    `k` (the front), its spout to the back, a ruby on its lid. Returns where the spout's mouth is."""
    def P(u, v):
        return (x + k * u * sc, y + v * sc)
    spout = [P(-3.4, -0.8), P(-7.6, -3.4), P(-8.2, -2.4), P(-3.6, 1.2)]
    cel(draw, Poly(spout), GOLD, sh=None, lw=0.7)
    cel(draw, Poly([P(-1.8, 1.6), P(1.8, 1.6), P(2.4, 3.0), P(-2.4, 3.0)]), shade(GOLD, 0.9), sh=None, lw=0.6)
    layer = draw.sub()
    Ell(x + k * 5.0 * sc, y - 0.2 * sc, 1.8 * sc, 1.9 * sc).draw(layer, fill=None, outline=GOLD, width=0.9 * sc)
    draw.merge(layer)
    cel(draw, Ell(x, y, 4.6 * sc, 2.5 * sc), GOLD, sh=(0.5 * sc, 0.8 * sc), hi=(0.3, 0.3))
    cel(draw, Poly([P(-1.8, -1.8), P(1.8, -1.8), P(1.0, -3.4), P(-1.0, -3.4)]), shade(GOLD, 0.9), sh=None, lw=0.6)
    Ell(x, y - 3.8 * sc, 0.9 * sc, 0.8 * sc).draw(draw, fill=DJ_RUBY)
    return P(-8.0, -3.0)


def draw_djinn(draw, ox, oy, direction, frame):
    """The Djinn: a genie lord out of his lamp, blue and broad, in an open purple vest edged in gold, a
    red sash, broad gold cuffs with rubies, pointed ears with hoops in them, a topknot of black hair in a
    gold band with a ruby, and where his legs would be a tail of smoke curling down into the lamp on the
    ground. Standing he floats, arms akimbo, rising and sinking a unit over the lamp with his breath, the
    smoke swaying and his topknot with it, the ruby in its band brightening and a glint on the lamp. He
    attacks as the game shows it, with a lamp: one conjured in his palm in a violet light, raised by his
    cheek, smoke curling off it ("ready"), then flung, his arm out at the mark and the lamp flying with
    the blue smoke pouring from its spout behind it, gold sparkling in it, his head thrown back laughing
    ("strike"). The other hand stays on his hip."""
    p = _sb.pose()
    walk = p.kind == "walk"
    float_up = p.breath * 1.0 if p.idle else (0.6 if p.ready else 0.0)
    r = rig(ox, oy, direction, frame, build=1.22, bob=[-1, -2, -2, -1][frame] - float_up, step=0, main=0)
    d = r.d
    if walk:
        wave = [0.0, 1.0, 0.0, -1.0][frame]
    else:
        wave = (0.0, 0.7, 1.2)[p.t] if p.idle else (-0.8 if p.ready else 1.6)
    cx = r.cx
    g = r.base_y - r.bob                         # the ground: he bobs over it, the lamp does not
    k = -d if d else (-1 if r.back else 1)      # which way the lamp lies: behind him in profile
    hx, hy, rx, ry = r.hx, r.head_cy, r.head_rx, r.head_ry
    aw = 2.9                                     # arms like a wrestler's
    waist = r.waist_y + 2.4
    fs = d if d else -k                          # the hand he throws with: away from the lamp head-on
    at = None
    if p.ready:
        if d:
            at = (cx - d * 11.0, r.sh_y + 0.6)
        elif r.back:
            at = (cx + fs * 12.6, r.waist_y + 1.0)
        else:
            at = (cx + fs * 14.6, r.sh_y - 5.2)
    elif p.strike:
        if d:
            at = (cx + d * 8.0, r.sh_y + 3.0)
        elif r.back:
            at = (cx + fs * 12.0, r.sh_y - 2.6)
        else:
            at = (cx + fs * 7.2, r.sh_y + 3.6)

    def flung():
        """The lamp in flight, as the game flies it: its handle ahead, the smoke pouring from its spout
        behind it, gold sparkling in the smoke."""
        if d:
            # its smoke rises off the spout and curls ahead: trailed back, it lay over his face
            x, y = cx + d * 18.8, r.sh_y + 4.2
            _sb.glow(draw, x, y, 6.6, DJ_CONJURE, strength=0.7)
            mouth = (x - d * 8.0 * 0.8, y - 3.0 * 0.8)
            _dj_smoke(draw, mouth[0] + d * 0.4, mouth[1] - 0.4, d * 0.36, -0.93, d * 0.7, n=3, k=0.85)
            _dj_lamp_small(draw, x, y, d, 0.8)
        elif r.back:
            x, y = _sb.beside_head(r, fs, up=5.0, out=1.0)
            _sb.glow(draw, x, y, 5.0, DJ_CONJURE, strength=0.7)
            _dj_smoke(draw, x + fs * 3.4, y - 1.4, fs * 0.6, 0.8, -fs * 0.6, n=2, k=0.8)
            _dj_lamp_small(draw, x, y, -fs, 0.6)
        else:
            # coming at the camera, off to his side: the lamp low, the smoke it pours rising behind it
            x, y = cx + fs * 13.2, r.sh_y + 7.6
            _sb.glow(draw, x, y, 7.0, DJ_CONJURE, strength=0.7)
            _dj_smoke(draw, x + fs * 5.8, y - 3.2, fs * 0.25, -0.96, -fs * 0.7, n=3, k=0.95)
            _dj_lamp_small(draw, x, y, -fs, 0.9)

    def conjured():
        """A lamp conjured on his palm in a violet light, smoke curling off its spout."""
        x, y = at[0], at[1] - 3.4
        kk = d if d else -fs
        _sb.glow(draw, x, y, 7.0, DJ_CONJURE, strength=0.8)
        mouth = _dj_lamp_small(draw, x, y, kk, 0.86)
        _sb.puff(draw, mouth[0] - kk * 0.6, mouth[1] - 2.4, 2.0, lit(DJ_SMOKE, 0.4), drift=-kk)
        sparkle(draw, x + kk * 3.6, y - 3.8, 1.7, DJ_SPARK)

    # smoke out of the lamp, and him out of the smoke
    if r.back and p.strike:
        flung()                                  # beyond him
    _dj_tail(draw, cx, waist - 0.6, g, k, wave)
    _dj_lamp(draw, cx, g, k)
    if (frame % 2 == 0) if walk else (p.t != 1):
        sparkle(draw, cx + k * 8.4, g - 5.4, 1.9 + (0.5 if p.t == 2 else 0.0), (255, 250, 214))

    def arm(s, col, to=None):
        """An arm akimbo: the elbow out, the fist on the hip, a broad gold cuff on the forearm; or with
        its hand at `to`, for the throw."""
        near = col == DJ_SKIN
        if to is not None:
            sh_, el, wr, h = _sb.arm_to(r, s, to[0], to[1], stretch=1.5)
            cel(draw, Limb([sh_, el, wr], [aw, aw * 0.92, aw * 0.82]), col, sh=(0.8, 0.4))
            _dj_bracer(draw, el, wr, near, aw)
            return h
        if d:
            sh_, el = r.shoulder(s), (cx - d * (4.4 if near else 5.8), r.sh_y + (5.0 if near else 4.4))
            wr = (cx + d * (1.0 if near else 0.0), r.waist_y + 0.4)
        else:
            sh_, el, wr = (cx + s * (r.sh_w - 1.3), r.sh_y + 0.4), (cx + s * (r.sh_w + 5.2), r.sh_y + 4.8), (cx + s * (r.hip_w + 0.6), r.waist_y + 0.2)
        cel(draw, Limb([sh_, el, wr], [aw, aw * 0.92, aw * 0.82]), col, sh=(0.8, 0.4))
        _dj_bracer(draw, el, wr, near, aw)
        cel(draw, Ell(wr[0] - (0.0 if d else s * 0.5), wr[1] + 0.9, 2.6, 2.6), col, sh=(0.6, 0.6))
        return None

    if d:
        arm(-d, shade(DJ_SKIN, 0.6))
    # a bare chest in an open vest, gold along its edges
    torso = _dj_torso(r, bottom=waist)
    top = torso.pts[0][1]
    if r.back:
        cel(draw, torso, DJ_VEST, sh=(1.5, 0.9))
        stroke(draw, [(cx - r.hip_w + 0.8, waist - 2.4), (cx + r.hip_w - 0.8, waist - 2.4)], 0.9, GOLD)
        # a gold crescent and star worked on the vest's back
        cel(draw, Poly(arc_pts(cx, r.sh_y + 4.4, 3.4, 3.4, 60, 300, 12) + arc_pts(cx + 1.6, r.sh_y + 4.0, 2.6, 2.8, 290, 70, 10)),
            GOLD, sh=None, lw=0.6)
        star(draw, cx + 2.8, r.sh_y + 3.6, 1.5, GOLD, points=4, inner=0.4)
    else:
        cel(draw, torso, DJ_SKIN, sh=(1.5, 0.9), regions=[(Ell(hx, top + 0.4, rx * 0.62, 2.3), shade(DJ_SKIN))], line=False)
        if d:
            panels = [Poly([(cx - d * 8.0, top - 1.0), (cx + d * 1.4, top - 1.0), (cx + d * 2.8, waist + 1.0), (cx - d * 8.0, waist + 1.0)])]
            trims = [[(cx + d * 1.4, top), (cx + d * 2.8, waist)]]
        else:
            panels = [Poly([(cx + s * 12.0, top - 1.0), (cx + s * 4.4, top - 1.0), (cx + s * 1.5, waist + 1.0), (cx + s * 12.0, waist + 1.0)]) for s in (-1, 1)]
            trims = [[(cx + s * 4.4, top), (cx + s * 1.5, waist)] for s in (-1, 1)]

        def vest(l):
            for pn in panels:
                cel(l, pn, DJ_VEST, sh=(1.3, 0.8), line=False)
            for t in trims:
                stroke(l, t, 1.1, GOLD)
        clipped(draw, torso, vest)
        torso.draw(draw, fill=None, outline=ink(DJ_VEST), width=1.0)
    rig_belt(r, draw, DJ_SASH, buckle=GOLD)
    hand = None
    for s in _sides(r):
        if at is not None and s == fs:
            hand = arm(s, DJ_SKIN, at)
        else:
            arm(s, DJ_SKIN)
    # pointed ears with a gold hoop in each, the head, a little goatee
    if not d:
        for s in (-1, 1):
            cel(draw, Poly([(hx + s * (rx - 2.2), hy - 1.4), (hx + s * (rx + 3.9), hy - 3.2), (hx + s * (rx - 0.8), hy + 4.4)]), DJ_SKIN, sh=(0.4, 0.5),
                regions=[] if r.back else [(Poly([(hx + s * (rx - 0.6), hy - 0.6), (hx + s * (rx + 2.3), hy - 1.9), (hx + s * (rx - 0.2), hy + 2.4)]), shade(DJ_SKIN, 1.2))])
    rig_head(r, draw, DJ_SKIN, hair=None, eye_color=(250, 214, 80), expression="open" if p.strike else ("smirk" if p.ready else "grin"),
             mood="sharp", blush=False, ears=False)
    if d:
        # well back from the eye, and plain: nearer and dark inside it was an arrowhead pointing at his eye
        ear = bez((hx - d * 4.6, hy + 0.2), (hx - d * 3.2, hy + 4.0), (hx - d * 6.2, hy + 4.6), 4) + [(hx - d * 10.2, hy - 1.2)]
        cel(draw, Poly(ear), DJ_SKIN, sh=(0.4, 0.5))
    if not r.back:
        bx = hx + d * 5.6
        by = hy + ry - (2.4 if not d else 3.0)
        cel(draw, Poly([(bx - 1.5, by), (bx + 1.5, by - (0.4 if d else 0.0)), (bx + d * 0.8, by + 4.0)]), DJ_HAIR, sh=None, lw=0.6)
    for s in ((-1, 1) if not d else (-d,)):
        ex = hx + s * (rx + 0.2) if not d else hx - d * 5.4
        layer = draw.sub()
        Ell(ex, hy + (5.8 if not d else 6.8), 1.5, 1.7).draw(layer, fill=None, outline=GOLD, width=0.8)
        draw.merge(layer)
    # the topknot: a gold band on his crown and a plume of black hair out of it, which stands over
    # his brow from the front and from behind, and arcs back over his head in profile. It sways with
    # the smoke; the ruby in its band brightens with his breath
    y0 = hy - ry - 0.2
    sway = wave * 0.9
    if d:
        pts = bez((hx - d * 0.8, y0 - 0.4), (hx - d * 3.0, y0 - 9.4), (hx - d * 10.8, y0 - 2.6), 5) + \
            bez((hx - d * 10.8, y0 - 2.6), (hx - d * 15.8, y0 + 2.4), (hx - d * (13.6 + wave), hy + 4.0), 5)[1:]
        cel(draw, Limb(pts, [1.9, 2.4, 2.8, 3.0, 3.0, 2.9, 2.8, 2.6, 2.2, 1.5, 0.5]), DJ_HAIR, sh=(0.7, 0.8))
        cel(draw, Ell(hx - d * 0.9, y0 + 0.3, 2.7, 1.4), GOLD, sh=(0.4, 0.4), lw=0.7)
        gem_at = (hx + d * 0.6, y0 + 0.3)
    else:
        tip = (hx + 0.6 + sway, y0 - 8.8)
        plume = bez((hx - 1.8, y0 - 0.4), (hx - 4.8, y0 - 4.6), tip, 6) + bez(tip, (hx + 4.6, y0 - 4.0), (hx + 1.8, y0 - 0.4), 6)[1:]
        cel(draw, Poly(plume), DJ_HAIR, sh=(0.8, 0.8))
        if r.back:
            # a short lock falls from the band to one side and curls out (to his nape it split his head in two)
            lock = bez((hx - 1.0, y0 + 0.4), (hx - 6.0 - sway, y0 + 2.4), (hx - 7.4 - sway * 1.2, y0 + 7.4), 5)
            cel(draw, Limb(lock, [1.8, 2.0, 1.9, 1.5, 0.9, 0.3]), DJ_HAIR, sh=(0.5, 0.5))
        cel(draw, Ell(hx, y0, 2.9, 1.4), GOLD, sh=(0.4, 0.4), lw=0.7)
        gem_at = None if r.back else (hx, y0 + 0.1)
    if gem_at is not None:
        _sb.glow(draw, gem_at[0], gem_at[1], 2.4 + 0.6 * (p.t if p.idle else 2 if p.acting else 0), DJ_RUBY, strength=0.6)
        gem(draw, gem_at[0], gem_at[1], 1.1, DJ_RUBY)
    if hand is not None:
        cel(draw, Ell(hand[0], hand[1], 2.6, 2.6), DJ_SKIN, sh=(0.6, 0.6))
        if p.ready:
            conjured()
        elif not r.back:
            flung()


# ===================================================================
# FENRIR (100) -- the monstrous wolf: a dark hide under a ragged mane and
# hackles, burning red eyes, a maw of fangs, broken shackles on its forelegs
# ===================================================================

FEN = (74, 68, 88)              # its hide: a charcoal near black, the night it was bound in
FEN_FAR = (52, 48, 64)          # the far legs and the haunches behind, head-on
FEN_TOP = (108, 100, 122)       # the snout's top plane
FEN_ASH = (184, 176, 180)       # the mane: ash silver, so the wolf is two values and not one dark lump
FEN_ASH_SH = (138, 128, 146)
FEN_EYE = (255, 60, 60)
FEN_SOCKET = (150, 28, 48)
FEN_MAW = (150, 30, 40)
FEN_CHAIN = (176, 182, 200)
FEN_CLAW = (236, 230, 220)
FEN_RUNE = (255, 86, 50)        # the runes burnt into its hide, and the light in them
FEN_RUNE_HOT = (255, 214, 170)
FEN_RAKE = (232, 40, 48)        # its claws through the air as the game rakes them: blood red round a pale heart
FEN_RAKE_RIM = (96, 10, 26)
# runes of the elder futhark as strokes, a unit tall each way: thurisaz, sowilo, hagalaz, othala (algiz and
# tiwaz in a row on his flank read as arrows pointing up)
FEN_RUNES = ((((-0.4, -1.0), (-0.4, 1.0)), ((-0.4, -0.5), (0.5, 0.0), (-0.4, 0.5))),
             (((0.5, -1.0), (-0.5, -0.2), (0.5, 0.2), (-0.5, 1.0)),),
             (((-0.5, -1.0), (-0.5, 1.0)), ((0.5, -1.0), (0.5, 1.0)), ((-0.5, -0.3), (0.5, 0.3))),
             (((-0.7, 1.0), (0.5, -0.1), (0.0, -0.9), (-0.5, -0.1), (0.7, 1.0)),))


def _fnr_rot(pt, pivot, ang):
    """(u, v) turned about `pivot` by `ang` degrees, the front going up for a positive angle."""
    a = math.radians(ang)
    du, dv = pt[0] - pivot[0], pt[1] - pivot[1]
    return (pivot[0] + du * math.cos(a) + dv * math.sin(a), pivot[1] - du * math.sin(a) + dv * math.cos(a))


def _fnr_rune(draw, x, y, k, kind, burn):
    """A rune burnt into the hide: a glow that swells with `burn` (0 to 1), dark-edged strokes of
    ember light, a hot core."""
    _sb.glow(draw, x, y, k * (2.2 + 1.2 * burn), FEN_RUNE, strength=0.5 + 0.4 * burn)
    for line in FEN_RUNES[kind % 4]:
        stroke(draw, [(x + u * k, y + v * k) for (u, v) in line], 1.5, FEN_SOCKET)
    for line in FEN_RUNES[kind % 4]:
        stroke(draw, [(x + u * k, y + v * k) for (u, v) in line], 0.9, FEN_RUNE if burn < 0.7 else FEN_RUNE_HOT)


def _fnr_link(draw, x, y, rx, ry, near=True):
    """One link of iron: a ring, its middle open."""
    col = FEN_CHAIN if near else shade(FEN_CHAIN, 0.7)
    layer = draw.sub()
    Ell(x, y, rx, ry).draw(layer, fill=ink(col))
    Ell(x, y, rx - 0.45, ry - 0.45).draw(layer, fill=col)
    Ell(x, y, max(0.3, rx - 1.05), max(0.3, ry - 1.0)).draw(layer, fill=_sb.CLEAR)
    draw.merge(layer)


def _fnr_chain(draw, pts, near=True, step=1.9):
    """The broken chain along a path: links turned this way and that, the last of them split open."""
    out, acc = [pts[0]], 0.0
    for (a, b) in zip(pts, pts[1:]):
        seg = math.hypot(b[0] - a[0], b[1] - a[1])
        t = step - acc
        while t <= seg:
            out.append((a[0] + (b[0] - a[0]) * t / seg, a[1] + (b[1] - a[1]) * t / seg))
            t += step
        acc = (acc + seg) % step
    for i, (x, y) in enumerate(out[1:]):
        if i == len(out) - 2:
            col = FEN_CHAIN if near else shade(FEN_CHAIN, 0.7)
            stroke(draw, arc_pts(x, y, 1.3, 1.0, 50, 310, 8), 0.9, ink(col))
            stroke(draw, arc_pts(x, y, 1.3, 1.0, 50, 310, 8), 0.5, col)
        elif i % 2:
            _fnr_link(draw, x, y, 1.6, 1.1, near)
        else:
            _fnr_link(draw, x, y, 1.0, 1.5, near)


def _fnr_shackle(draw, x, y, w, near=True):
    col = FEN_CHAIN if near else shade(FEN_CHAIN, 0.7)
    cel(draw, RRect(x - w - 0.8, y - 1.5, x + w + 0.8, y + 1.5, 0.8), col, sh=(0.0, 0.6), hi=(0.0, 0.5), lw=0.7)
    if near:
        Ell(x - w * 0.4, y - 0.5, 0.5, 0.4).draw(draw, fill=lit(col, 1.4))


def _fnr_paw(draw, x, y, d, col, near=True, out=False):
    """A great paw on the ground at (x, y), or raised with its claws spread (`out`)."""
    if out:
        cel(draw, Ell(x, y, 3.2, 2.8), col, sh=(0.6, 0.6))
        for k in (-1, 0, 1):
            a = math.radians(-90 + k * 38 + (d * 40 if d else 0))
            bx, by = x + math.cos(a) * 2.4, y + math.sin(a) * 2.4
            Poly([(bx - math.sin(a) * 0.7, by + math.cos(a) * 0.7), (bx + math.sin(a) * 0.7, by - math.cos(a) * 0.7),
                  (bx + math.cos(a) * 2.6, by + math.sin(a) * 2.6)]).draw(draw, fill=FEN_CLAW if near else shade(FEN_CLAW, 0.7))
        return
    cel(draw, Ell(x + d * 1.0, y - 1.2, 3.6, 2.2), col, sh=(0.0, 0.6))
    if near:
        for k in ((-1, 0, 1) if not d else (0, 1)):
            cx_ = x + (k * 1.6 if not d else d * (3.6 + 0.6 - k * 1.4))
            Poly([(cx_ - 0.6, y - 0.8), (cx_ + 0.6, y - 0.8), (cx_ + d * 0.8, y + 0.4)]).draw(draw, fill=FEN_CLAW)


def _fnr_leg(draw, top, paw, d, near, hind, out=False, col=None):
    """One heavy leg from `top` to its paw, the knee bent the way a wolf's bends."""
    col = col or (FEN if near else FEN_FAR)
    kx = (top[0] + paw[0]) / 2.0 - d * (1.8 if hind else -0.6)
    ky = (top[1] + paw[1]) / 2.0 + (0.8 if hind else 0.0)
    end = (paw[0], paw[1] - (0.0 if out else 1.6))
    cel(draw, Limb([top, (kx, ky), end], [3.8 if hind else 3.4, 2.9, 2.6]), col, sh=(0.7, 0.0))
    _fnr_paw(draw, paw[0], paw[1], d, col, near, out)


def _fnr_rake(draw, x, y, ang, length, gap, n=3):
    """The rake: claw marks side by side across `ang` (the way each runs), each pointed at both ends
    and a little bowed, each a beat further along than the last; blood red round a pale heart on a
    deep rim, as the game rakes them (the Wolf's helper, in Fenrir's colours)."""
    a = math.radians(ang)
    tx, ty = math.cos(a), math.sin(a)
    nx, ny = -ty, tx

    def mark(i, hw, ext):
        off = (i - (n - 1) / 2.0) * gap
        lead = (i - (n - 1) / 2.0) * length * 0.16
        span = length + 2.0 * ext
        left, right = [], []
        for j in range(13):
            t = j / 12.0
            along = lead + (t - 0.5) * span
            bend = 0.12 * length * math.sin(math.pi * t)
            w = hw * math.sin(math.pi * t) ** 0.7
            px, py = x + tx * along + nx * (off + bend), y + ty * along + ny * (off + bend)
            left.append((px + nx * w, py + ny * w))
            right.append((px - nx * w, py - ny * w))
        return Poly(left + right[::-1])

    layer = draw.sub()
    for i in range(n):
        mark(i, 2.15, 0.7).draw(layer, fill=tuple(FEN_RAKE_RIM) + (215,))
    for i in range(n):
        mark(i, 1.45, 0.0).draw(layer, fill=tuple(FEN_RAKE) + (238,))
    for i in range(n):
        mark(i, 0.55, -length * 0.16).draw(layer, fill=(255, 226, 210, 250))
    draw.merge(layer)


def _fnr_spikes(cx, cy, r0, tips, half=0.34):
    """Tufts of fur as fat triangles round (cx, cy): `tips` are (angle in degrees, reach)."""
    out = []
    for (a, r1) in tips:
        t = math.radians(a)
        out.append(Poly([(cx + math.cos(t - half) * r0, cy + math.sin(t - half) * r0),
                         (cx + math.cos(t) * r1, cy + math.sin(t) * r1),
                         (cx + math.cos(t + half) * r0, cy + math.sin(t + half) * r0)]))
    return out


def _fnr_head_side(draw, hx, hy, d, tilt, gape, snarl=0.0, k=1.0):
    """The head in profile, laid out along a line turned `tilt` degrees nose up: ears laid back, a long
    snout whose top plane is a step lighter, the jaw dropped open by `gape` (0 to 1), fangs, an eye that
    burns under a heavy brow."""
    c, sn = math.cos(math.radians(tilt)), math.sin(math.radians(tilt))

    def T(a, b):
        a, b = a * k, b * k
        return (hx + d * (a * c + b * sn), hy + (-a * sn + b * c))
    g = math.radians(gape * 30.0)

    def J(a, b):
        da, db = a - 0.8, b - 2.6
        return T(0.8 + da * math.cos(g) - db * math.sin(g), 2.6 + da * math.sin(g) + db * math.cos(g))
    cel(draw, Poly([T(-1.0, -5.2), T(-3.0, -12.0), T(1.6, -6.0)]), FEN_FAR, sh=(0.4, 0.4))
    cel(draw, Poly([J(0.6, 2.4), J(3.2, 2.2), J(9.4, 3.0), J(9.2, 5.0), J(3.0, 5.8), J(0.2, 4.6)]), FEN, sh=(0.0, 0.7))
    Poly([T(2.0, 2.4), T(10.0, 1.8), J(9.2, 3.2), J(2.4, 3.4)]).draw(draw, fill=FEN_MAW)
    Poly([J(7.6, 3.2), J(8.8, 3.2), J(8.2, 1.4)]).draw(draw, fill=TOOTH)
    # the skull, its brow running down into the snout: round all over, it was a ball with a beak on it
    cel(draw, Poly([T(-6.8, 0.6), T(-6.0, -3.6), T(-2.6, -6.4), T(2.2, -6.2), T(6.2, -4.0), T(7.4, 1.6), T(4.6, 5.2), T(-0.6, 6.4),
                    T(-4.8, 4.6)]), FEN, sh=(1.0, 1.0))
    snout = [T(1.6, -3.8), T(7.4, -3.0), T(10.4, -1.8), T(11.2, 0.0), T(10.6, 1.9), T(3.6, 2.8), T(1.4, 2.6)]
    cel(draw, Poly(snout), FEN, sh=None, regions=[(Poly([T(1.0, -4.2), T(12.0, -2.0), T(12.0, -0.6), T(1.0, -1.0)]), FEN_TOP)])
    if snarl > 0:
        for i in range(2):
            stroke(draw, [T(4.4 + i * 1.6, -3.4 + i * 0.2), T(5.2 + i * 1.6, -1.6 - snarl * 0.4)], 0.6, ink(FEN))
    for (a0, a1, b0, b1, w) in ((8.6, 9.6, 1.6, 4.4 + snarl * 0.6, 0.6), (5.6, 6.4, 2.4, 3.8, 0.4)):
        Poly([T(a0, b0), T(a1, b0 - 0.1), T((a0 + a1) / 2.0, b1)]).draw(draw, fill=TOOTH)
    nose = T(10.9, -0.6)
    cel(draw, Ell(nose[0], nose[1], 1.6 * k, 1.2 * k), VOID, sh=None, line=False)
    Ell(nose[0] - d * 0.4, nose[1] - 0.5, 0.5, 0.35).draw(draw, fill=(150, 150, 176))
    Poly([T(-0.4, -3.2), T(4.8, -2.0), T(4.4, 0.4), T(0.0, 0.2)]).draw(draw, fill=FEN_SOCKET)
    Poly([T(0.4, -2.5), T(4.2, -1.6), T(3.8, -0.1), T(0.6, -0.4)]).draw(draw, fill=FEN_EYE)
    e = T(2.6, -1.2)
    Ell(e[0], e[1], 0.8, 0.6).draw(draw, fill=(255, 236, 200))
    stroke(draw, [T(-1.8, -4.4), T(2.4, -4.2), T(6.0, -2.6)], 1.4, ink(FEN))
    # the near ear, upright and a little back (laid flat and long, it was a horn)
    cel(draw, Poly([T(-4.6, -4.4), T(-4.4, -12.6), T(0.2, -5.8)]), FEN, sh=(0.4, 0.4),
        regions=[(Poly([T(-3.6, -5.4), T(-3.8, -10.6), T(-1.0, -5.8)]), FEN_TOP)])


def _fnr_head_front(draw, hx, hy, gape, snarl=0.0, k=1.0, back=False):
    """The head coming at the camera (or going from it): tall ears, the skull, a muzzle a step lighter
    with a black nose, the maw open on four fangs by `gape`, eyes that burn under knitted brows."""
    for s in (-1, 1):
        ex = hx + s * 5.4 * k
        ear = [(ex - 3.2 * k, hy - 4.6 * k), (ex + s * 2.0 * k, hy - 14.6 * k), (ex + 3.2 * k, hy - 4.6 * k)]
        cel(draw, Poly(ear), FEN, sh=(0.5, 0.5))
        if not back:
            Poly([(ex - 1.5 * k, hy - 5.6 * k), (ex + s * 1.4 * k, hy - 11.2 * k), (ex + 1.5 * k, hy - 5.6 * k)]).draw(draw, fill=FEN_TOP)
    cel(draw, Ell(hx, hy, 8.4 * k, 7.6 * k), FEN, sh=(1.0, 1.0))
    if back:
        return
    my = hy + 4.0 * k
    open_ = 1.6 + 3.0 * gape
    cel(draw, Poly([(hx - 4.4 * k, my), (hx + 4.4 * k, my), (hx + 3.4 * k, my + open_ * k + 1.4), (hx - 3.4 * k, my + open_ * k + 1.4)]),
        FEN_MAW, sh=None, lw=0.6)
    cel(draw, Ell(hx, my - 0.6 * k, 5.4 * k, 3.6 * k), FEN_TOP, sh=(0.6, 0.6))
    cel(draw, Ell(hx, my - 2.0 * k, 2.4 * k, 1.6 * k), VOID, sh=None, line=False)
    Ell(hx - 0.7, my - 2.5 * k, 0.7, 0.4).draw(draw, fill=(150, 150, 176))
    for s in (-1, 1):
        Poly([(hx + s * 3.0 * k - 0.9, my + 1.8 * k), (hx + s * 3.0 * k + 0.9, my + 1.8 * k), (hx + s * 2.8 * k, my + (4.4 + snarl) * k)]).draw(draw, fill=TOOTH)
        lb = my + open_ * k + 1.4
        Poly([(hx + s * 1.6 * k - 0.6, lb), (hx + s * 1.6 * k + 0.6, lb), (hx + s * 1.6 * k, lb - 1.8 * k)]).draw(draw, fill=TOOTH)
        ex = hx + s * 4.4 * k
        ey = hy - 0.6 * k
        Poly([(ex - s * 2.9 * k, ey), (ex - s * 0.9 * k, ey - 3.2 * k), (ex + s * 3.2 * k, ey - 3.6 * k), (ex + s * 2.9 * k, ey - 0.2 * k),
              (ex - s * 1.2 * k, ey + 1.2 * k)]).draw(draw, fill=FEN_SOCKET)
        Poly([(ex - s * 2.2 * k, ey - 0.3 * k), (ex - s * 0.6 * k, ey - 2.5 * k), (ex + s * 2.5 * k, ey - 2.8 * k), (ex + s * 2.2 * k, ey - 0.5 * k),
              (ex - s * 1.0 * k, ey + 0.5 * k)]).draw(draw, fill=FEN_EYE)
        Ell(ex + s * 0.3, ey - 1.3 * k, 0.8, 0.7).draw(draw, fill=(255, 236, 200))
        stroke(draw, [(ex + s * 3.8 * k, ey - 5.0 * k), (ex + s * 0.4 * k, ey - 4.2 * k), (ex - s * 3.2 * k, ey - 1.0 * k)], 1.4, ink(FEN))


def _fnr_mane(draw, x, y, tips, r0=8.6, lumps=()):
    """The mane: one shaggy mass of ash silver, tufts at `tips` (angle, reach) round (x, y)."""
    blob(draw, _fnr_spikes(x, y, r0, tips, 0.3) + [Ell(x, y, r0 + 0.8, r0 * 0.94)] + list(lumps), FEN_ASH, sh=(1.2, 1.0),
         tone=FEN_ASH_SH)


def _fnr_mane_side(draw, head, withers, d, hackle, stream):
    """The mane in profile: shaggy locks from behind his jaw along his neck to his withers, tufts
    standing up off its crest (higher with his hackles) and hanging off its throat, the longest
    streaming back over his shoulders. Locks along the neck, not a ruff round one point: as a disc
    of spikes it was a frilled lizard's collar."""
    hx, hy = head[0] - d * 3.4, head[1] + 0.6
    wx, wy = withers
    lumps = []
    tufts = []
    for i in range(4):
        f = i / 3.0
        x, y = hx + (wx - hx) * f, hy + (wy - hy) * f
        lumps.append(Ell(x, y, 7.0 - f * 0.6, 7.6 - f * 1.6))
        # up off the crest and back, and down off the throat and back
        for (ux, uy, ln, side) in ((-d * (0.55 + stream * 0.25), -0.84, 5.6 + hackle + f * 1.4, -1),
                                   (-d * 0.5, 0.86, 4.6 + (1.0 - f) * 1.6, 1)):
            r0 = 6.4 - f * 0.6 if side < 0 else 6.8 - f * 1.6
            bx, by = x + ux * r0 * 0.8, y + uy * r0 * 0.8
            nx, ny = -uy, ux
            tufts.append(Poly([(bx + nx * 2.4, by + ny * 2.4), (bx + ux * ln, by + uy * ln), (bx - nx * 2.4, by - ny * 2.4)]))
    for (ang, ln) in ((-0.3, 7.6), (0.25, 6.6)):
        ux, uy = -d * math.cos(ang), math.sin(ang) - stream * 0.2
        bx, by = wx - d * 5.0, wy + 1.0
        nx, ny = -uy, ux
        tufts.append(Poly([(bx + nx * 2.6, by + ny * 2.6), (bx + ux * ln, by + uy * ln), (bx - nx * 2.6, by - ny * 2.6)]))
    blob(draw, lumps + tufts, FEN_ASH, sh=(1.2, 1.0), tone=FEN_ASH_SH)
    for i in range(3):
        f = (i + 0.6) / 3.4
        x, y = hx + (wx - hx) * f, hy + (wy - hy) * f
        stroke(draw, [(x - d * 0.6, y - 2.4), (x - d * 3.0, y + 0.4)], 0.6, FEN_ASH_SH)


def draw_fenrir(draw, ox, oy, direction, frame):
    """Fenrir, the great wolf of the end of the world, as a fantasy MMO's boss: a charcoal giant of a
    wolf with a shaggy mane of ash silver over his head and shoulders, eyes that burn, runes burnt
    into his hide in ember light, and on his forelegs the irons he was bound in, broken, their chain
    dragging behind him. Not the Wolf again: twice his bulk, maned like a lion, his tail carried low,
    no collar. He lays himself out. Standing he growls: his hackles rise with his breath, his lip
    curls off his fangs at its peak, the runes on his flank burn up and down and the broken chain
    sways. To attack he rears ("ready": up on his haunches, forepaws raised with the claws out, his
    jaws open in a roar), and comes down on his mark with both forepaws, raking, three marks of blood
    in the air as the game draws his claws ("strike"), his chain flung back. The Wolf pounces with one
    paw; Fenrir rears and mauls."""
    m = _sb.carry(direction)
    p, d = m.p, m.d
    _, back, base, cx, ph = creature_setup(ox, oy, direction, frame)
    walk = p.kind == "walk"
    b = m.breath
    t = p.t if p.idle else 0
    sw = [0.0, 1.0, 0.0, -1.0][frame] if walk else 0.0
    burn = (0.2, 0.6, 1.0)[t] if p.idle else (1.0 if p.acting else (0.4 if sw else 0.6))
    hackle = (1.2 * b) if p.idle else (2.4 if p.ready else (1.0 if p.strike else 0.0))
    snarl = (0.0, 0.5, 1.0)[t] if p.idle else (1.0 if p.acting else 0.0)

    if d:
        def X(u):
            return cx + d * u

        def G(pt):
            return (X(pt[0]), base + pt[1])
        # the body's points (u ahead, v up from the ground), by pose
        if p.ready:
            piv, rot, lift = (-9.0, -12.6), 24.0, 1.4
        elif p.strike:
            piv, rot, lift = (-7.0, -14.0), -8.0, 0.0
        else:
            piv, rot, lift = (-9.0, -14.0), 0.0, -0.8 * b
        U = 2.0 if p.strike else 0.0

        def F(u, v):
            """A point of the forequarters, carried with the pose."""
            return G(_fnr_rot((u + U, v + lift), piv, rot))
        chest, barrel, haunch = F(4.0, -19.0), F(-3.0, -17.4), G((-9.4 + U, -16.4 + (1.4 if p.ready else 0.0) - (0.4 if p.strike else 0.0)))
        withers = F(5.4, -25.8)
        if p.ready:
            head, tilt, gape = F(13.0, -26.4), 22.0, 1.0
            fore = ((F(6.8, -12.0), G((13.8, -21.0)), True), (F(4.6, -12.4), G((11.4, -18.6)), True))
            hind = ((G((-9.6, -10.6)), G((-8.4, 0.0))), (G((-11.4, -10.8)), G((-11.4, 0.0))))
            tail = [(-14.0, -16.0), (-18.6, -13.0), (-21.2, -9.0), (-21.8, -5.0)]
        elif p.strike:
            head, tilt, gape = G((12.0, -19.4)), -14.0, 1.0
            fore = ((F(8.0, -10.0), G((13.8, 0.0)), False), (F(5.8, -10.4), G((11.0, -0.4)), False))
            hind = ((G((-8.6, -12.4)), G((-13.2, 0.0))), (G((-10.6, -12.6)), G((-10.4, 0.0))))
            tail = [(-12.4, -19.8), (-16.8, -21.8), (-20.4, -24.6), (-22.6, -28.0)]
        else:
            head, tilt, gape = F(12.4, -26.4), 0.0, 0.25 + 0.2 * snarl
            st = ph * 2.6
            fore = ((F(6.8, -12.0), G((7.4 - st, -(1.2 if ph < 0 else 0.0))), False), (F(4.6, -12.4), G((5.0 + st, -(1.2 if ph > 0 else 0.0))), False))
            hind = ((G((-9.6, -12.0)), G((-9.4 + st, -(1.2 if ph > 0 else 0.0)))), (G((-11.4, -12.4)), G((-11.2 - st, -(1.2 if ph < 0 else 0.0)))))
            tail = [(-14.0, -19.0), (-18.4, -17.6 + sw * 0.4), (-21.4, -14.0 + sw * 0.8), (-22.6, -9.8 + sw)]
        tail = [G(pt) for pt in tail]
        # the tail, carried low; then the far legs
        cel(draw, Limb(tail, [2.6, 4.0, 3.6, 0.4]), FEN, sh=(0.9, 0.9),
            regions=[(Ell(tail[-1][0], tail[-1][1], 4.4, 4.4), FEN_ASH_SH)])
        _fnr_leg(draw, hind[1][0], hind[1][1], d, False, True)
        (ft, fp, fo) = fore[1]
        _fnr_leg(draw, ft, fp, d, False, False, out=fo)
        _fnr_shackle(draw, ft[0] + (fp[0] - ft[0]) * 0.62, ft[1] + (fp[1] - ft[1]) * 0.62, 2.4, near=False)
        # the body: a mountain of shoulder falling away to the hips
        blob(draw, [Ell(chest[0], chest[1], 9.4, 8.6), Ell(barrel[0], barrel[1], 8.8, 6.4), Ell(haunch[0], haunch[1], 6.4, 6.4)],
             FEN, sh=(1.4, 1.2))
        # a line of runes burnt along his flank
        for i, (u, kind) in enumerate(((0.6, 0), (-3.4, 1), (-7.4, 2))):
            rx_, ry_ = _fnr_rot((u + U, -16.6 + lift), piv, rot * 0.4)
            _fnr_rune(draw, X(rx_), base + ry_, 1.7, kind, burn)
        _fnr_leg(draw, hind[0][0], hind[0][1], d, True, True)
        # the mane, streaming back off his neck and shoulders, his hackles up with his breath
        _fnr_mane_side(draw, head, withers, d, hackle, 1.0 if p.strike else (-0.6 if p.ready else 0.0))
        # the near foreleg in its irons, the broken chain dragging behind, flung back in the blow
        (ft, fp, fo) = fore[0]
        sh_at = (ft[0] + (fp[0] - ft[0]) * 0.62, ft[1] + (fp[1] - ft[1]) * 0.62)
        if p.strike:
            path = [sh_at, (sh_at[0] - d * 4.0, sh_at[1] - 2.6), (sh_at[0] - d * 8.0, sh_at[1] - 3.4), (sh_at[0] - d * 11.6, sh_at[1] - 2.2)]
        elif p.ready:
            path = [sh_at, (sh_at[0] - d * 1.0, sh_at[1] + 4.0), (sh_at[0] - d * 3.0, sh_at[1] + 8.0), (sh_at[0] - d * 5.6, sh_at[1] + 10.6)]
        else:
            sway = sw * 0.8 + (0.0, 0.5, 0.9)[t]
            path = [sh_at, (sh_at[0] - d * (1.6 - sway * 0.3), base - 2.0), (sh_at[0] - d * (5.2 + sway * 0.4), base - 0.8),
                    (sh_at[0] - d * (8.6 + sway * 0.6), base - 0.8)]
        _fnr_chain(draw, path)
        _fnr_leg(draw, ft, fp, d, True, False, out=fo)
        _fnr_shackle(draw, sh_at[0], sh_at[1], 2.6)
        _fnr_head_side(draw, head[0], head[1], d, tilt, gape, snarl)
        if p.strike:
            _fnr_rake(draw, X(18.0), base - 9.4, 90 - d * 18, 11.0, 3.0)
        return

    # head-on and from behind: (x out from the middle, v up from the ground) by pose
    if p.ready:
        hy, hk, gape = -34.2, 1.0, 1.0
        mane_y, chest = -33.0, (0.0, -21.0, 9.0, 8.6)
        fore = [((s * 7.0, -22.0), (s * 14.4, -31.0), True) for s in (-1, 1)]
        hind = [((s * 7.0, -9.6), (s * 7.6, 0.0)) for s in (-1, 1)]
    elif p.strike:
        hy, hk, gape = -22.4, 1.08, 1.0
        mane_y, chest = -22.8, (0.0, -13.2, 10.0, 6.6)
        fore = [((s * 7.0, -10.0), (s * 12.4, 0.0), False) for s in (-1, 1)]
        hind = [((s * 8.4, -10.0), (s * 9.0, 0.0)) for s in (-1, 1)]
    else:
        lift = -0.8 * b
        hy, hk, gape = -27.4 + lift, 1.0, 0.25 + 0.2 * snarl
        mane_y, chest = -26.6 + lift, (0.0, -15.6 + lift * 0.5, 9.6, 7.8)
        fore = [((s * 5.8, -12.0), (s * 6.2, -(1.4 if ph * s < 0 else 0.0)), False) for s in (-1, 1)]
        hind = [((s * 8.6, -10.0), (s * 9.2, 0.0)) for s in (-1, 1)]

    def P(pt):
        return (cx + pt[0], base + pt[1])
    tips = [(a, r + hackle * 0.8) for (a, r) in ((140, 15.4), (160, 16.6), (180, 15.6), (200, 16.4), (222, 15.0), (244, 14.4), (264, 13.4),
                                                 (276, 13.4), (296, 14.4), (318, 15.0), (340, 16.4), (0, 15.6), (20, 16.6), (40, 15.4),
                                                 (62, 15.2), (80, 16.6), (100, 16.6), (118, 15.2))]
    if back:
        # the hind legs and haunches, one pear-shaped mass; the chain dragging beyond them; the mane over
        # the shoulders, the back of his head and his ears; a rune between his shoulders; the tail low
        trail = [P((-2.0, -2.4)), P((-6.0, -1.0)), P((-10.0, -0.6)), P((-13.6, -1.2 + sw * 0.4))]
        _fnr_chain(draw, trail, near=False)
        if p.strike:
            _fnr_rake(draw, cx + 16.4, base - 22.0, 76, 11.0, 3.0)
        if p.ready:
            for (tp, pw, _) in fore:
                _fnr_leg(draw, P((tp[0] * 0.8, tp[1] - 4.0)), P((pw[0], pw[1] - 3.0)), 0, False, False, out=True, col=FEN_FAR)
        for (tp, pw) in hind:
            _fnr_leg(draw, P(tp), P((pw[0] * (0.74 if not p.strike else 0.92), pw[1] - (1.2 if ph * tp[0] < 0 else 0.0))), 0, True, True)
        rump = -15.4 + (1.2 if p.ready else 0.0)
        top = mane_y + 6.0
        blob(draw, [Ell(cx, base + rump, 10.6, 8.6), Ell(cx, base + (rump + top) / 2.0, 11.4, 7.0)], FEN, sh=(1.4, 1.2))
        _fnr_rune(draw, cx - 6.2, base + rump - 1.0, 1.9, 2, burn)
        _fnr_head_front(draw, cx, base + hy, gape, k=hk, back=True)
        # the mane from behind: shaggy over his shoulders and the nape of his neck, the back of his head
        # and his ears standing out of it, its locks hanging in uneven points (an even hem was a bowl cut)
        my_ = base + mane_y + 2.6
        locks = [Ell(cx + u, my_ + v, rx_, ry_) for (u, v, rx_, ry_) in ((0.0, -1.0, 8.4, 5.6), (-6.6, 1.0, 5.8, 5.0), (6.6, 1.0, 5.8, 5.0))]
        for (u, ln, a) in ((-12.4, 6.0, 168), (-11.0, 7.6, 132), (-7.8, 9.4, 108), (-3.8, 6.6, 96), (0.6, 9.0, 88), (4.4, 6.2, 82),
                           (8.0, 8.8, 72), (11.0, 6.8, 50), (12.4, 5.8, 14), (-1.6, 5.0, 268), (2.4, 5.4, 280)):
            ux, uy = math.cos(math.radians(a)), math.sin(math.radians(a))
            bx, by = cx + u * 0.8, my_ + (2.0 if uy > 0 else -3.0)
            ln += hackle * 0.6
            locks.append(Poly([(bx - uy * 2.4, by + ux * 2.4), (bx + ux * ln, by + uy * ln), (bx + uy * 2.4, by - ux * 2.4)]))
        blob(draw, locks, FEN_ASH, sh=(1.2, 1.0), tone=FEN_ASH_SH)
        for u in (-5.6, 0.4, 5.8):
            stroke(draw, [(cx + u, my_ + 1.0), (cx + u * 1.12, my_ + 5.2)], 0.6, FEN_ASH_SH)
        # the tail hangs down the middle, bushy, swinging with his stride
        sway = sw * 1.2 + (0.0, 0.4, 0.8)[t] + (2.4 if p.strike else 0.0)
        tl = [P((0.0, rump - 2.4)), P((0.4 + sway * 0.3, rump + 3.6)), P((0.8 + sway * 0.7, rump + 9.6)), P((0.6 + sway, rump + 14.2))]
        blob(draw, [Limb(tl, [2.6, 4.4, 4.0, 0.5]),
                    Poly([tl[1], (tl[2][0] - 4.8, tl[2][1] - 0.4), tl[2]]), Poly([tl[1], (tl[2][0] + 4.8, tl[2][1] - 0.4), tl[2]])],
             mix(FEN, FEN_ASH, 0.22), sh=(0.8, 0.8))     # a step paler than the haunches it hangs over
        clipped(draw, Limb(tl, [2.6, 4.4, 4.0, 0.5]), lambda l: Ell(tl[-1][0], tl[-1][1], 4.2, 4.6).draw(l, fill=FEN_ASH_SH))
        return
    # head-on: the haunches behind and the hind legs either side, the chest, the forelegs in irons with
    # the broken chains dragging out to the sides, the mane round the head, the head
    for (tp, pw) in hind:
        _fnr_leg(draw, P(tp), P(pw), 0, p.ready, True, col=FEN_FAR if not p.ready else FEN)
    if not p.ready:
        cel(draw, Ell(cx, base - 17.6 - (2.0 if p.strike else 0.0), 11.4, 6.6), FEN_FAR, sh=(1.0, 0.8))
    cel(draw, Ell(cx + chest[0], base + chest[1], chest[2], chest[3]), FEN, sh=(1.4, 1.0))
    _fnr_rune(draw, cx, base + chest[1] + 2.6, 1.9, 1, burn)
    for (tp, pw, out) in fore:
        s = 1 if tp[0] > 0 else -1
        if not out:
            sh_at = P((tp[0] + (pw[0] - tp[0]) * 0.62, tp[1] + (pw[1] - tp[1]) * 0.62))
            fl = (1.6 if p.strike else 0.0)
            sway = sw * s * 0.5 + (0.0, 0.4, 0.8)[t]
            _fnr_chain(draw, [sh_at, (sh_at[0] + s * (1.6 + fl), base - 1.6 - fl * 2.0), (sh_at[0] + s * (4.4 + sway + fl * 2), base - 0.8 - fl * 2.6),
                              (sh_at[0] + s * (7.4 + sway * 1.4 + fl * 2.6), base - 1.0 - fl * 3.0)])
    _fnr_mane(draw, cx, base + mane_y, tips, 9.0)
    for (tp, pw, out) in fore:
        _fnr_leg(draw, P(tp), P(pw), 0, True, False, out=out)
        sh_at = P((tp[0] + (pw[0] - tp[0]) * 0.62, tp[1] + (pw[1] - tp[1]) * 0.62))
        _fnr_shackle(draw, sh_at[0], sh_at[1], 2.8)
    _fnr_head_front(draw, cx, base + hy, gape, snarl, k=hk)
    if p.strike:
        _fnr_rake(draw, cx - 15.0, base - 12.6, 64, 12.0, 3.2)


# ===================================================================
# CHIMERA (101) -- a lion with a mane of fire, a goat's head rising from
# its back, a snake for a tail: the lion in front, the goat above and
# behind it, the snake last, each clear of the others
# ===================================================================

CHI_LION = (232, 170, 84)
CHI_MUZZLE = (250, 214, 152)
CHI_MANE = ((226, 70, 40), (255, 140, 50), (255, 214, 100))
CHI_GOAT = (104, 86, 92)        # the goat: a dark umber, its face paler (a white goat head with a pink nose was a cow's)
CHI_GOAT_FACE = (170, 150, 146)
CHI_HORN = (232, 220, 192)      # ivory horns, ridged: what says goat from a screen away
CHI_GOAT_EYE = (250, 206, 60)
CHI_SERPENT = (44, 120, 104)    # the tail: a deep teal, darker than any grass, banded in the venom's amber
CHI_BAND = (236, 170, 66)
CHI_STRAP = (98, 58, 50)        # its war harness: dark leather, studs and a boss of gold, a fire opal that glows
CHI_GOLD = (252, 206, 96)
CHI_OPAL = (255, 104, 44)
CHI_BOLT = ((236, 80, 30), (255, 150, 52), (255, 238, 150))   # the fire bolt as the game flies it


def _chi_curve(pts, n=4):
    """A smooth curve through `pts` (Catmull-Rom)."""
    ext = [pts[0]] + list(pts) + [pts[-1]]
    out = []
    for i in range(1, len(ext) - 2):
        p0, p1, p2, p3 = ext[i - 1], ext[i], ext[i + 1], ext[i + 2]
        for k in range(n):
            t = k / float(n)
            out.append(tuple(0.5 * (2 * p1[j] + (p2[j] - p0[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t * t +
                                    (3 * p1[j] - p0[j] - 3 * p2[j] + p3[j]) * t * t * t) for j in (0, 1)))
    return out + [tuple(pts[-1])]


def _chi_serpent(draw, pts, gape=0.0, k=1.0, tongue=False):
    """The tail: a serpent from the lion's rump through `pts`, banded in amber, its head at the end
    pointing on along the path, jaws opened by `gape` on two fangs, a forked tongue."""
    c = _chi_curve(pts)
    n = len(c)
    w = [2.6 - 1.0 * i / float(n - 1) for i in range(n)]
    cel(draw, Limb(c, w), CHI_SERPENT, sh=(0.5, 0.5))
    for f in (0.3, 0.52, 0.74):
        i = int(f * (n - 1))
        (x0, y0), (x1, y1) = c[i], c[i + 1]
        ln = math.hypot(x1 - x0, y1 - y0) or 1.0
        nx, ny = -(y1 - y0) / ln, (x1 - x0) / ln
        ww = w[i] * 0.95
        stroke(draw, [(x0 + nx * ww, y0 + ny * ww), (x0 - nx * ww, y0 - ny * ww)], 1.0, CHI_BAND)
    (ax, ay), (hx, hy) = c[-2], c[-1]
    ln = math.hypot(hx - ax, hy - ay) or 1.0
    ux, uy = (hx - ax) / ln, (hy - ay) / ln
    sg = 1.0 if ux >= 0 else -1.0

    def P(a, b):
        a, b = a * k, b * k
        return (hx + ux * a - uy * b * sg, hy + uy * a + ux * b * sg)
    g = math.radians(gape * 28.0)

    def R(a, b, sgn):
        da, db = a - 0.2, b
        return P(0.2 + da * math.cos(g) - db * math.sin(g) * sgn, db * math.cos(g) + da * math.sin(g) * sgn)
    if gape > 0:
        Poly([R(0.4, 0.0, -1), R(4.4, -0.4, -1), R(4.2, 0.4, 1), R(0.4, 0.0, 1)]).draw(draw, fill=(150, 30, 44))
        cel(draw, Poly([R(-1.6, 0.2, 1), R(1.0, 0.0, 1), R(4.2, 0.4, 1), R(1.8, 1.9, 1), R(-1.4, 1.9, 1)]), CHI_SERPENT, sh=(0.3, 0.3), lw=0.8)
    if tongue or gape > 0:
        tip = P(6.4 + gape * 1.6, 0.2)
        stroke(draw, [P(3.6, 0.2), tip], 0.5, (230, 60, 80))
        stroke(draw, [tip, (tip[0] + ux * 1.2 - uy * 0.8 * sg, tip[1] + uy * 1.2 + ux * 0.8 * sg)], 0.4, (230, 60, 80))
        stroke(draw, [tip, (tip[0] + ux * 1.2 + uy * 0.8 * sg, tip[1] + uy * 1.2 - ux * 0.8 * sg)], 0.4, (230, 60, 80))
    if gape > 0:
        upper = [R(-1.6, -2.2, -1), R(1.8, -2.6, -1), R(4.8, -0.8, -1), R(4.4, 0.0, -1), R(-1.6, 0.4, -1)]
        cel(draw, Poly(upper), CHI_SERPENT, sh=(0.3, 0.3), lw=0.8)
        for (a, ln_) in ((3.6, 1.6), (2.2, 1.2)):
            f0, f1, f2 = R(a - 0.4, -0.1, -1), R(a + 0.4, -0.1, -1), R(a, ln_, -1)
            Poly([f0, f1, f2]).draw(draw, fill=TOOTH)
        e = R(0.6, -1.2, -1)
    else:
        cel(draw, Poly([P(-1.6, -2.2), P(1.8, -2.6), P(4.8, -0.6), P(4.8, 0.6), P(1.8, 2.2), P(-1.6, 1.8)]), CHI_SERPENT, sh=(0.3, 0.3), lw=0.8)
        e = P(0.8, -1.0)
    Ell(e[0], e[1], 0.9 * k, 0.9 * k).draw(draw, fill=CHI_GOAT_EYE)
    Ell(e[0] + ux * 0.1, e[1], 0.3, 0.7).draw(draw, fill=VOID)


def _chi_goat(draw, x, y, d, tilt=0.0, bleat=0.0, back=False, k=1.0):
    """The goat's head on its neck at (x, y), in profile turned `tilt` degrees nose up (negative: its
    horns lowered to ram), head-on or from behind (`d` 0): a long umber face paler down its front,
    ridged ivory horns swept back, ears out sideways, yellow eyes with a goat's bar of a pupil, a
    beard, its mouth opened to bleat by `bleat`."""
    if d:
        c, sn = math.cos(math.radians(tilt)), math.sin(math.radians(tilt))

        def T(a, b):
            a, b = a * k, b * k
            return (x + d * (a * c + b * sn), y + (-a * sn + b * c))
        horn = [T(-0.2, -3.4), T(-2.6, -7.6), T(-6.6, -8.4), T(-9.0, -5.8), T(-9.0, -3.0)]
        cel(draw, Limb([T(0.8, -3.0), T(-1.8, -7.0), T(-5.8, -8.0), T(-8.2, -5.6), T(-8.2, -3.4)], [1.6, 1.4, 1.1, 0.7, 0.3]),
            shade(CHI_HORN, 0.7), sh=None, lw=0.7)
        cel(draw, Poly([T(-1.2, -0.6), T(-6.4, 0.8), T(-1.6, 1.8)]), CHI_GOAT, sh=(0.3, 0.3), lw=0.8)
        cel(draw, Poly([T(0.6, 3.4), T(4.4, 3.6 + bleat * 2.0), T(5.6, 4.6 + bleat * 2.6), T(3.4, 5.6 + bleat * 2.4), T(1.2, 5.0)]),
            CHI_GOAT_FACE, sh=None, lw=0.7)
        cel(draw, Poly([T(-4.2, 0.4), T(-3.6, -3.4), T(-0.4, -4.4), T(2.6, -2.4), T(6.4, 1.6), T(6.6, 3.2), T(4.8, 3.8), T(0.6, 4.2),
                        T(-3.0, 3.4)]), CHI_GOAT, sh=(0.6, 0.6), regions=[(Poly([T(1.0, -3.6), T(7.4, 1.2), T(7.4, 4.6), T(1.6, 1.0)]), CHI_GOAT_FACE)])
        if bleat > 0:
            Poly([T(4.6, 3.6), T(6.6, 3.2), T(5.4, 4.0 + bleat * 2.2)]).draw(draw, fill=(120, 40, 50))
        cel(draw, Poly([T(1.8, 4.2), T(3.6, 4.4), T(2.0, 8.2)]), shade(CHI_GOAT, 1.3), sh=None, lw=0.6)
        Ell(*T(6.0, 1.6), 0.6, 0.5).draw(draw, fill=VOID)
        e = T(0.2, -1.4)
        Ell(e[0], e[1], 1.3, 1.0).draw(draw, fill=CHI_GOAT_EYE)
        stroke(draw, [(e[0] - 0.8, e[1]), (e[0] + 0.8, e[1])], 0.6, VOID)
        cel(draw, Limb(horn, [1.8, 1.6, 1.3, 0.8, 0.3]), CHI_HORN, sh=(0.4, 0.5), lw=0.8)
        for i in (1, 2):
            a, b = horn[i]
            stroke(draw, [(a - 0.9, b - 0.6), (a + 0.9, b + 0.6)], 0.5, shade(CHI_HORN, 1.4))
        return
    # head-on or from behind: lowering it to ram brings the horns forward over the face
    drop = -tilt / 30.0                     # 1: lowered to ram; -1: thrown back to bleat
    for s in (-1, 1):
        h = [(x + s * 1.8 * k, y - 3.6 * k), (x + s * 4.2 * k, y - (8.4 - drop * 1.6) * k), (x + s * 7.0 * k, y - (8.8 - drop * 2.2) * k),
             (x + s * 8.2 * k, y - (6.0 - drop * 2.6) * k)]
        cel(draw, Limb(h, [1.8, 1.5, 1.1, 0.3]), CHI_HORN if not back else shade(CHI_HORN, 0.9), sh=(0.4, 0.5), lw=0.8)
        stroke(draw, [(h[1][0] - 0.6, h[1][1] - 0.9), (h[1][0] + 0.6, h[1][1] + 0.9)], 0.5, shade(CHI_HORN, 1.4))
        cel(draw, Poly([(x + s * 3.0 * k, y - 0.8 * k), (x + s * 7.8 * k, y + 0.6 * k), (x + s * 3.4 * k, y + 2.0 * k)]), CHI_GOAT, sh=(0.3, 0.3),
            lw=0.8)
    long_ = (1.0 - 0.35 * abs(drop)) * k
    face = Poly([(x - 4.0 * k, y - 1.6 * k), (x - 2.8 * k, y - 4.4 * k), (x + 2.8 * k, y - 4.4 * k), (x + 4.0 * k, y - 1.6 * k),
                 (x + 2.4 * k, y + 4.4 * long_), (x, y + 6.0 * long_), (x - 2.4 * k, y + 4.4 * long_)])
    if back:
        cel(draw, face, CHI_GOAT, sh=(0.6, 0.6))
        return
    cel(draw, face, CHI_GOAT, sh=(0.6, 0.6), regions=[(Poly([(x - 1.6 * k, y - 4.4 * k), (x + 1.6 * k, y - 4.4 * k), (x + 2.0 * k, y + 6.4 * long_),
                                                             (x - 2.0 * k, y + 6.4 * long_)]), CHI_GOAT_FACE)])
    cel(draw, Poly([(x - 1.4 * k, y + 5.2 * long_), (x + 1.4 * k, y + 5.2 * long_), (x, y + 9.2 * long_)]), shade(CHI_GOAT, 1.3), sh=None, lw=0.6)
    if bleat > 0:
        cel(draw, Ell(x, y + 5.0 * long_, 1.3 * k, 1.2 * k + bleat * 0.6), (120, 40, 50), sh=None, lw=0.6)
    for s in (-1, 1):
        ex, ey = x + s * 2.6 * k, y - 1.2 * k
        Ell(ex, ey, 1.2 * k, 1.0 * k).draw(draw, fill=CHI_GOAT_EYE)
        stroke(draw, [(ex - 0.7 * k, ey), (ex + 0.7 * k, ey)], 0.6, VOID)


def _chi_lion_side(draw, hx, hy, d, gape=0.0, glow=0.0):
    """The lion's head in profile: a round ear, a skull whose brow runs down a broad nose bridge to a
    big dark nose on a square muzzle, the jaw dropped by `gape` on its fangs, an amber eye under a
    heavy brow. `glow` lights fire in its jaws. Not the roster's eyes: with them it was a teddy bear."""
    def X(u):
        return hx + d * u
    # no ear: a round ear on a round head in profile was a bear's, and a lion's is lost in its mane
    jaw = Poly([(X(1.4), hy + 3.8), (X(8.0), hy + 3.6 + gape * 2.6), (X(7.4), hy + 6.0 + gape * 3.2), (X(2.0), hy + 6.8)])
    cel(draw, jaw, CHI_MUZZLE, sh=(0.0, 0.5))
    if gape > 0:
        Poly([(X(2.0), hy + 3.6), (X(8.6), hy + 3.0), (X(8.0), hy + 3.8 + gape * 2.6), (X(2.4), hy + 4.6)]).draw(draw, fill=(150, 30, 40))
        if glow:
            _sb.glow(draw, X(7.0), hy + 3.8 + gape, 4.0, CHI_MANE[1], strength=0.8 * glow)
            Ell(X(6.0), hy + 3.8 + gape * 0.8, 2.0, 0.6 + gape).draw(draw, fill=CHI_MANE[2])
    cel(draw, Poly([(X(-6.6), hy + 1.0), (X(-5.6), hy - 3.8), (X(-1.8), hy - 6.2), (X(3.2), hy - 5.4), (X(6.2), hy - 2.6), (X(6.4), hy + 3.6),
                    (X(2.6), hy + 6.2), (X(-3.6), hy + 5.6)]), CHI_LION, sh=(0.8, 0.8), hi=(0.5, 0.5))
    muzzle = Poly([(X(2.0), hy - 2.8), (X(8.0), hy - 2.2), (X(9.6), hy - 0.6), (X(9.4), hy + 3.6), (X(7.6), hy + 4.4), (X(3.0), hy + 4.2),
                   (X(1.4), hy + 2.6)])
    cel(draw, muzzle, CHI_MUZZLE, sh=(0.0, 0.5))
    stroke(draw, [(X(-0.4), hy - 4.6), (X(7.4), hy - 2.4)], 1.4, lit(CHI_LION, 0.6))
    cel(draw, Poly([(X(7.4), hy - 2.2), (X(9.6), hy - 1.2), (X(9.6), hy + 0.8), (X(8.2), hy + 0.6)]), VOID, sh=None, line=False)
    if gape > 0.3:
        Poly([(X(7.2), hy + 3.4), (X(8.2), hy + 3.4), (X(7.6), hy + 5.6)]).draw(draw, fill=TOOTH)
    for i in range(3):
        Ell(X(5.0 + i * 1.1), hy + 2.0 - (i % 2) * 0.7, 0.3, 0.3).draw(draw, fill=shade(CHI_MUZZLE, 1.4))
    e = (X(2.0), hy - 1.4)
    Poly([(e[0] - d * 1.6, e[1] - 0.6), (e[0] + d * 1.4, e[1] - 1.2), (e[0] + d * 1.6, e[1] + 0.6), (e[0] - d * 1.2, e[1] + 0.8)]).draw(draw, fill=(250, 196, 60))
    Ell(e[0] + d * 0.4, e[1] - 0.1, 0.5, 0.8).draw(draw, fill=VOID)
    stroke(draw, [(X(-1.8), hy - 3.2), (X(1.8), hy - 3.6), (X(4.6), hy - 2.4)], 1.2, shade(CHI_LION, 1.6))


def _chi_lion_front(draw, hx, hy, gape=0.0, glow=0.0, back=False):
    """The lion's head head-on (or its back): round ears, a broad face, amber eyes under knitted brows,
    a pale nose bridge to a big dark nose over two whisker pads, the jaw dropped by `gape` on its fangs."""
    for s in (-1, 1):
        cel(draw, Ell(hx + s * 6.2, hy - 6.2, 2.5, 2.5), CHI_LION, sh=(0.4, 0.4),
            regions=[] if back else [(Ell(hx + s * 6.2, hy - 5.9, 1.2, 1.2), shade(CHI_LION, 1.4))])
    cel(draw, Ell(hx, hy, 8.2, 7.4), CHI_LION, sh=(1.0, 1.0), hi=(0.6, 0.6))
    if back:
        return
    my = hy + 4.4
    if gape > 0:
        cel(draw, Poly([(hx - 3.0, my), (hx + 3.0, my), (hx + 2.2, my + 1.6 + gape * 3.0), (hx - 2.2, my + 1.6 + gape * 3.0)]), (150, 30, 40),
            sh=None, lw=0.6)
        if glow:
            _sb.glow(draw, hx, my + 1.8 + gape, 4.4, CHI_MANE[1], strength=0.8 * glow)
            Ell(hx, my + 1.4 + gape * 1.2, 1.8, 0.6 + gape).draw(draw, fill=CHI_MANE[2])
        cel(draw, Ell(hx, my + 2.6 + gape * 3.0, 2.8, 1.4), CHI_MUZZLE, sh=None, lw=0.6)
    cel(draw, Poly([(hx - 1.6, hy - 4.4), (hx + 1.6, hy - 4.4), (hx + 2.2, hy + 1.0), (hx - 2.2, hy + 1.0)]), lit(CHI_LION, 0.6), sh=None, line=False)
    for s in (-1, 1):
        cel(draw, Ell(hx + s * 2.2, hy + 3.4, 2.8, 2.1), CHI_MUZZLE, sh=(0.0, 0.4))
        for i in range(2):
            Ell(hx + s * (1.6 + i * 1.3), hy + 3.2 + i * 0.6, 0.3, 0.3).draw(draw, fill=shade(CHI_MUZZLE, 1.4))
        if gape > 0.3:
            Poly([(hx + s * 1.6 - 0.6, hy + 4.8), (hx + s * 1.6 + 0.6, hy + 4.8), (hx + s * 1.6, hy + 6.8 + gape * 0.6)]).draw(draw, fill=TOOTH)
        ex, ey = hx + s * 3.8, hy - 1.6
        Poly([(ex - s * 1.8, ey - 0.4), (ex + s * 1.6, ey - 1.2), (ex + s * 1.8, ey + 0.6), (ex - s * 1.2, ey + 0.9)]).draw(draw, fill=(250, 196, 60))
        Ell(ex, ey - 0.1, 0.55, 0.8).draw(draw, fill=VOID)
        stroke(draw, [(ex + s * 2.6, ey - 3.0), (ex - s * 0.4, ey - 2.4), (ex - s * 2.2, ey - 1.0)], 1.2, shade(CHI_LION, 1.6))
    cel(draw, Poly([(hx - 2.0, hy + 0.8), (hx + 2.0, hy + 0.8), (hx, hy + 2.8)]), VOID, sh=None, line=False)


def _chi_legs(draw, cx, base, d, ph, far, step=(0.0, 0.0), crouch=0.0):
    """The lion's legs in profile, trotting: diagonal pairs together. `step` moves the fore and the hind
    paws along for a pose; `crouch` sinks the body on them."""
    for (lx, phase, near, fore) in ((6.0, 1, False, True), (-7.4, -1, False, False), (6.0, -1, True, True), (-7.4, 1, True, False)):
        if near == far:
            continue
        swing = ph * phase * 2.6
        lift = 1.2 if ph * phase < 0 else 0.0
        col = CHI_LION if near else shade(CHI_LION, 0.6)
        x0 = cx + d * lx
        x1 = x0 + d * (swing + (step[0] if fore else step[1]))
        top = base - 12.0 + crouch
        cel(draw, Limb([(x0, top), ((x0 + x1) / 2.0 - d * (0.0 if fore else 1.0), (top + base) / 2.0), (x1, base - 1.9 - lift)], [3.0, 2.5, 2.2]),
            col, sh=(0.6, 0.0))
        cel(draw, Ell(x1 + d * 1.0, base - 1.4 - lift, 2.9, 1.8), col, sh=(0.0, 0.6))


def _chi_stud(draw, x, y):
    Ell(x, y, 0.75, 0.75).draw(draw, fill=CHI_GOLD)


def _chi_opal(draw, x, y, burn):
    """The fire opal in the harness's gold boss: the mark that glows."""
    cel(draw, Ell(x, y, 2.4, 2.4), CHI_GOLD, sh=(0.4, 0.4), lw=0.7)
    _sb.glow(draw, x, y, 3.0 + 1.2 * burn, CHI_OPAL, strength=0.7)
    cel(draw, Ell(x, y, 1.3, 1.3), CHI_OPAL, sh=None, lw=0.5)
    Ell(x - 0.4, y - 0.4, 0.45, 0.45).draw(draw, fill=(255, 236, 200))


def draw_chimera(draw, ox, oy, direction, frame):
    """The Chimera, three beasts in one as a fantasy MMO's boss: a lion with a mane of fire, a goat
    rising from its back (umber, ridged ivory horns, a goat's yellow eyes), and for its tail a serpent
    banded in amber, the lion girt in a war harness of dark leather studded in gold, a fire opal
    burning in its boss. It lays itself out, and each head has its job. Standing it breathes, the mane
    flickering, the serpent looking about and flicking its tongue, the goat lifting its head, the opal
    burning up and down. For "ready" the lion crouches with fire welling in its jaws, the goat throws
    its head up and bleats, and the serpent rears back coiled; in the "strike" the lion roars a bolt of
    fire at the mark as the game flies it, the goat lowers its horns to ram, and the serpent strikes
    over its back, jaws wide."""
    m = _sb.carry(direction)
    p, d = m.p, m.d
    _, back, base, cx, ph = creature_setup(ox, oy, direction, frame)
    walk = p.kind == "walk"
    b = m.breath
    t = p.t if p.idle else 0
    sw = [0.0, 1.0, 0.0, -1.0][frame] if walk else 0.0
    flick = sw if walk else ((0.0, 0.9, -0.7)[t] if p.idle else (-1.0 if p.ready else 2.0))
    burn = (0.2, 0.6, 1.0)[t] if p.idle else (1.0 if p.acting else 0.5)
    rise = 0.8 * b
    crouch = 1.6 if p.ready else 0.0
    goat_tilt = (0.0, 6.0, 12.0)[t] if p.idle else (34.0 if p.ready else (-34.0 if p.strike else 0.0))
    bleat = 1.0 if p.ready else 0.0
    lion_gape = 0.4 if p.ready else (1.0 if p.strike else 0.15 * b)
    look = (0.0, 0.8, 1.6)[t]

    if d:
        def X(u):
            return cx + d * u
        U = 2.2 if p.strike else (-0.8 if p.ready else 0.0)
        by = base + crouch - rise * 0.4
        if p.ready:
            snake = [(-11.0, -14.0), (-16.4, -15.0), (-19.6, -21.4), (-18.4, -28.4), (-20.0, -32.8)]
            sg = 0.0
        elif p.strike:
            snake = [(-11.0, -14.0), (-16.6, -18.6), (-18.6, -27.0), (-17.6, -34.0), (-13.6, -38.2)]
            sg = 1.0
        else:
            snake = [(-11.0, -14.0), (-15.6, -15.6), (-17.6, -21.0 + sw), (-16.2, -26.0 + sw * 0.6 - rise), (-13.6 + look, -28.4 - rise - look * 0.4)]
            sg = 0.0
        _chi_serpent(draw, [(X(u + U), by + v) for (u, v) in snake], gape=sg, tongue=(t == 2) or (walk and frame == 1))
        _chi_legs(draw, X(U), base, d, ph, far=True, step=(2.6, -1.6) if p.strike else (0.0, 0.0), crouch=crouch)
        body = Poly(rot_pts(arc_pts(X(-1.4 + U), by - 15.0, 12.2, 7.4, 0, 360)[:-1], X(-1.4 + U), by - 15.0, -d * (4 + (3 if p.strike else 0))))
        cel(draw, body, CHI_LION, sh=(1.2, 1.2))
        # the harness: a girth strap round it behind the forelegs, studded, and a gold boss with the opal
        gx = X(0.6 + U)
        cel(draw, Poly([(gx - 1.4, by - 22.0), (gx + 1.4, by - 22.0), (gx + 1.6 + d * 0.4, by - 7.8), (gx - 1.4 + d * 0.4, by - 7.8)]), CHI_STRAP,
            sh=(0.4, 0.0), lw=0.8)
        for v in (-19.0, -12.6):
            _chi_stud(draw, gx + d * 0.1, by + v)
        _chi_opal(draw, gx + d * 0.2, by - 15.8, burn)
        _chi_legs(draw, X(U), base, d, ph, far=False, step=(2.6, -1.6) if p.strike else (0.0, 0.0), crouch=crouch)
        # the goat rises from the middle of its back, behind the mane
        gb = (X(-4.4 + U), by - 20.0)
        if p.strike:
            gh = (X(-0.6 + U), by - 29.0)
        elif p.ready:
            gh = (X(-6.0 + U), by - 33.6)
        else:
            gh = (X(-4.4 + U), by - 31.4 - rise)
        cel(draw, Limb([gb, ((gb[0] + gh[0]) / 2.0 - d * 0.8, (gb[1] + gh[1]) / 2.0), (gh[0], gh[1] + 2.4)], [3.2, 2.7, 2.4]), CHI_GOAT, sh=(0.6, 0.0))
        _chi_goat(draw, gh[0], gh[1], d, goat_tilt, bleat)
        # the lion's head in its mane of fire, which burns back along the neck
        if p.strike:
            hx, hy = X(8.6 + U * 0.4), by - 22.0
        elif p.ready:
            hx, hy = X(8.0 + U), by - 20.4
        else:
            hx, hy = X(9.4), by - 23.4 - rise * 0.5
        flame(draw, hx - d * 2.6, hy + 8.4, 21.0, 21.0 + (1.0 if p.idle and t == 2 else 0.0), CHI_MANE, sway=flick - d * 3.4)
        _chi_lion_side(draw, hx, hy, d, lion_gape, glow=1.0 if p.acting else 0.0)
        # the mane wraps the back of its head and its cheek, so the face looks out of the fire (with the
        # fire all behind it, the head in profile was a bear's or a dog's)
        flame(draw, hx - d * 5.4, hy + 6.8, 8.0, 13.0, CHI_MANE, sway=flick * 0.6 - d * 2.0, flip=-d)
        if p.strike:
            fx, fy = X(21.6), hy + 4.4
            _sb.comet(draw, fx - d * 1.4, fy, 0 if d > 0 else 180, 5.0, 2.6, CHI_BOLT)
            _sb.flare(draw, fx, fy, 2.4, CHI_BOLT)
        return

    def P(u, v):
        return (cx + u, base + v)
    by = crouch - rise * 0.5
    if back:
        # furthest first: the fire bolt beyond, the mane burning behind the shoulders (no pale heart from
        # behind: with one it was a campfire on its back), the lion's back and its harness, the goat, and
        # the serpent off its rump, nearest
        if p.strike:
            fx, fy = P(-13.4, -22.0)
            _sb.flare(draw, fx, fy, 3.0, CHI_BOLT)
        flame(draw, cx + 1.0, base - 13.0 + by, 21.0, 21.0, (CHI_MANE[0], CHI_MANE[1], CHI_MANE[1]), sway=flick)
        for s in (-1, 1):
            lift = 1.4 if ph * s < 0 else 0.0
            cel(draw, Limb([P(s * 5.2, -10.0 + by), P(s * 5.6, -2.0 - lift)], [3.0, 2.6]), CHI_LION, sh=(0.6, 0.0))
            cel(draw, Ell(cx + s * 5.6, base - 1.4 - lift, 2.9, 1.8), CHI_LION, sh=(0.0, 0.6))
        cel(draw, Ell(cx, base - 14.4 + by, 10.6, 7.8), CHI_LION, sh=(1.2, 1.2))
        cel(draw, Poly([P(-10.4, -18.6 + by), P(10.4, -18.6 + by), P(10.6, -16.2 + by), P(-10.6, -16.2 + by)]), CHI_STRAP, sh=(0.0, 0.4), lw=0.8)
        for u in (-7.6, -3.0, 3.0, 7.6):
            _chi_stud(draw, cx + u, base - 17.4 + by)
        if p.strike:
            gh = P(-5.6, -26.4 + by)
        elif p.ready:
            gh = P(-7.0, -32.0 + by)
        else:
            gh = P(-6.4, -29.6 + by - rise * 0.5)
        cel(draw, Limb([P(-3.6, -17.6 + by), P(-5.4, -22.0 + by), (gh[0], gh[1] + 3.0)], [3.2, 2.7, 2.4]), CHI_GOAT, sh=(0.6, 0.0))
        _chi_goat(draw, gh[0], gh[1], 0, goat_tilt, bleat, back=True)
        if p.ready:
            snake = [(1.0, -11.0), (6.4, -14.6), (10.4, -21.6), (11.2, -29.4), (13.6, -33.4)]
        elif p.strike:
            snake = [(1.0, -11.0), (6.0, -16.0), (8.2, -24.0), (6.4, -31.0), (3.4, -35.0)]
        else:
            snake = [(1.0, -11.0), (5.6 + sw, -15.0), (8.6 + sw, -21.6), (7.0 + sw * 0.6, -27.4 - rise), (5.0 - look, -29.4 - rise)]
        _chi_serpent(draw, [P(u, v + by) for (u, v) in snake], gape=1.0 if p.strike else 0.0, tongue=(t == 2))
        return
    # head-on: the goat rises behind its left shoulder and the serpent rears over its right; the hind legs
    # behind, the chest and the harness's breast strap with its opal, the forelegs, the mane, the face
    if p.ready:
        snake = [(6.0, -12.0), (13.0, -16.0), (15.6, -25.0), (14.4, -33.6), (16.2, -38.0)]
    elif p.strike:
        snake = [(6.0, -12.0), (13.4, -17.0), (16.2, -25.0), (16.8, -31.0), (14.4, -27.2)]
    else:
        snake = [(6.0, -12.0), (12.6, -15.6 + sw), (14.6, -23.0), (13.0, -29.6 + sw * 0.6 - rise), (11.0 - look, -31.6 - rise)]
    if not p.strike:
        _chi_serpent(draw, [P(u, v + by) for (u, v) in snake], gape=0.0, tongue=(t == 2))
    if p.strike:
        gh = P(-6.8, -31.0 + by)
    elif p.ready:
        gh = P(-8.6, -37.6 + by)
    else:
        gh = P(-7.6, -35.4 + by - rise)
    cel(draw, Limb([P(-4.0, -20.0 + by), P(-6.6, -27.0 + by), (gh[0], gh[1] + 3.4)], [3.2, 2.7, 2.4]), CHI_GOAT, sh=(0.6, 0.0))
    _chi_goat(draw, gh[0], gh[1], 0, goat_tilt, bleat, k=1.1 if p.strike else 1.0)
    for s in (-1, 1):
        cel(draw, Limb([P(s * 8.2, -9.0 + by), P(s * 8.4, -2.0)], [2.6, 2.3]), shade(CHI_LION, 0.6), sh=None)
        cel(draw, Ell(cx + s * 8.4, base - 1.4, 2.6, 1.6), shade(CHI_LION, 0.6), sh=(0.0, 0.6))
    hx, hy = cx, base - 23.4 + by - (0.0 if not p.strike else -1.6)
    flame(draw, hx, hy + 10.6, 27.0, 25.0 + (1.0 if t == 2 else 0.0), CHI_MANE, sway=flick)
    cel(draw, Ell(cx, base - 11.6 + by, 9.4, 6.6), CHI_LION, sh=(1.2, 1.0))
    for s in (-1, 1):
        lift = 1.6 if ph * s < 0 else 0.0
        spread = 1.6 if p.strike else 0.0
        cel(draw, Limb([P(s * 4.4, -10.0 + by), P(s * (4.6 + spread), -2.0 - lift)], [3.0, 2.6]), CHI_LION, sh=(0.6, 0.0))
        cel(draw, Ell(cx + s * (4.6 + spread), base - 1.4 - lift, 2.9, 1.8), CHI_LION, sh=(0.0, 0.6))
    strap = bez(P(-8.2, -15.6 + by), P(0.0, -10.4 + by), P(8.2, -15.6 + by), 8)
    cel(draw, Limb(strap, [1.3] * len(strap), cap=False), CHI_STRAP, sh=None, lw=0.8)
    for i in (2, 6):
        _chi_stud(draw, strap[i][0], strap[i][1])
    _chi_opal(draw, cx, base - 13.0 + by, burn)
    _chi_lion_front(draw, hx, hy, lion_gape, glow=1.0 if p.acting else 0.0)
    if p.strike:
        fx, fy = P(-13.6, -12.6)
        _sb.flare(draw, fx, fy, 3.6, CHI_BOLT)
        flame(draw, fx + 0.6, fy - 1.4, 4.4, 6.0, CHI_BOLT, sway=1.2)
        _sb.flare(draw, fx, fy, 3.0, CHI_BOLT)
        # the serpent lunging at the camera over its shoulder, the nearest thing in the frame
        _chi_serpent(draw, [P(u, v + by) for (u, v) in snake], gape=1.0, k=1.15)


MYTHOLOGICAL_DRAW_FUNCTIONS = {
    'minotaur': draw_minotaur,
    'medusa': draw_medusa,
    'cerberus': draw_cerberus,
    'centaur': draw_centaur,
    'kraken': draw_kraken,
    'sphinx': draw_sphinx,
    'cyclops': draw_cyclops,
    'harpy': draw_harpy,
    'griffin': draw_griffin,
    'anubis': draw_anubis,
    'yokai': draw_yokai,
    'golem': draw_golem,
    'djinn': draw_djinn,
    'fenrir': draw_fenrir,
    'chimera': draw_chimera,
}


def main():
    for name, draw_func in MYTHOLOGICAL_DRAW_FUNCTIONS.items():
        generate_character(name, draw_func=draw_func)
    print(f"\nGenerated {len(MYTHOLOGICAL_DRAW_FUNCTIONS)} mythological character sprites.")


if __name__ == "__main__":
    main()
