#!/usr/bin/env python3
"""Medieval/Fantasy character sprite generators (IDs 42-56).

Fifteen classes out of a fantasy guild hall, in MapleStory's style: the
kingdom's knights (paladin, crusader, valkyrie), its wild warriors
(berserker, barbarian, monk), its casters (druid, cleric, enchantress,
warlock) and its rogues' gallery (ranger, bard, rogue, jester, inquisitor).
Every one is told apart by the thing on its head and the thing in its hand.
"""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from sprite_base import (
    DOWN, UP, LEFT, RIGHT, GOLD, LEATHER, STEEL, WOOD, SKIN, SKIN_TAN, SKIN_BROWN, HAIR_STYLES,
    Ell, Limb, Poly, RRect, arc_pts, blade, blob, bow, cel, flame, gem, generate_character, hand_at,
    head_face, head_skull, ink, leaf, lit, mix, ms_eye, ms_mouth, rig, rig_arms, rig_belt, rig_cape,
    rig_hair, rig_hand, rig_head, rig_hood, rig_legs, rig_robe, rig_torso, round_shield, shade,
    sparkle, spear, star, stroke, xform, arm_pts, face_anchor, torso_shape, ms_brow, LASH, clipped,
)


def _sides(r):
    return (-1, 1) if not r.d else (r.d,)


def _hold_side(r):
    return (1 if not r.back else -1) if not r.d else r.d


def _off_side(r):
    return -_hold_side(r) if not r.d else -r.d


def kite_shield(draw, x, y, w, h, face, rim=GOLD, emblem=None):
    pts = [(x - w, y - h * 0.5), (x - w * 0.8, y - h * 0.62), (x, y - h * 0.68), (x + w * 0.8, y - h * 0.62),
           (x + w, y - h * 0.5), (x + w * 0.8, y + h * 0.1), (x, y + h * 0.62), (x - w * 0.8, y + h * 0.1)]
    cel(draw, Poly(pts), rim, sh=(0.8, 0.8))
    inner = Poly(pts).scaled(0.78, x, y - h * 0.02)
    cel(draw, inner, face, sh=(1.0, 1.0), line=False)
    if emblem is not None:
        emblem(draw, x, y - h * 0.06)


def cross(draw, x, y, s, color):
    cel(draw, Poly([(x - s * 0.3, y - s), (x + s * 0.3, y - s), (x + s * 0.3, y - s * 0.3), (x + s * 0.8, y - s * 0.3),
                    (x + s * 0.8, y + s * 0.3), (x + s * 0.3, y + s * 0.3), (x + s * 0.3, y + s * 1.2),
                    (x - s * 0.3, y + s * 1.2), (x - s * 0.3, y + s * 0.3), (x - s * 0.8, y + s * 0.3),
                    (x - s * 0.8, y - s * 0.3), (x - s * 0.3, y - s * 0.3)]), color, sh=None, lw=0.6)


def axe(draw, x, y, ang, length=12.0, head=STEEL, haft=WOOD, flip=1.0, big=1.0, double=False):
    """An axe gripped at (x, y), haft along `ang`, the bit on the flip side."""
    cel(draw, Limb(xform([(-3.0, 0.0), (length, 0.0)], x, y, ang), [1.0, 1.0]), haft, sh=None)
    bit = [(length - 5.4 * big, 0.6), (length - 0.4, 0.6), (length + 0.6 * big, 5.6 * big), (length - 3.0 * big, 7.2 * big),
           (length - 6.4 * big, 4.2 * big)]
    faces = [bit] + ([[(u, -v) for (u, v) in bit]] if double else [])
    for pts in faces:
        p = xform(pts, x, y, ang, 1.0, flip)
        cel(draw, Poly(p), head, sh=None, regions=[(Poly(p[1:4]), shade(head, 0.8))])
        stroke(draw, [p[2], p[3]], 0.5, lit(head, 1.4))


def feather_wing(draw, x, y, side, span, color=(250, 250, 255), flap=0.0, tone=None):
    """A folded angel/valkyrie wing from (x, y) spreading to `side`."""
    tipx = x + side * span
    pts = [(x, y - 1.0), (x + side * span * 0.5, y - 8.0 - flap), (tipx, y - 9.0 - flap * 1.4), (tipx - side * 1.4, y - 5.0),
           (tipx + side * 0.4, y - 2.0), (tipx - side * 2.4, y + 0.8), (tipx - side * 1.2, y + 4.0),
           (x + side * span * 0.45, y + 5.4), (x + side * span * 0.2, y + 9.0), (x, y + 5.0)]
    cel(draw, Poly(pts), color, sh=(1.0, 1.0), tone=tone)
    for (a, b) in ((3, 5), (5, 6)):
        stroke(draw, [(x + side * span * 0.3, y), pts[a]], 0.45, shade(color, 1.3))


# ===================================================================
# PALADIN (42) -- winged gold helm, white tabard, a great hammer full of light
#
# A holy knight in a fantasy MMO's dress for one: gilded plate with great
# pauldrons rimmed in pale gold, a white tabard with the order's blue cross
# belted over the cuirass, blue mail at the joints, a white cape with the
# cross on it again, the winged helm, and a warhammer too big for one hand
# whose head holds a light. (He carried a kite shield as well, and was the
# Crusader in gold: the shield is the Crusader's, and his Aegis is conjured.)
# Standing, the helm's wings stir with his breath and the light in the hammer
# swells and dims. To attack he heaves the hammer up over his shoulder in both
# hands ("ready") and brings it down with a step, a crescent of holy gold
# behind it and a flash where it lands ("strike"): the game then flies his
# blow as a blade of that gold.
# ===================================================================

from sprite_base import (  # noqa: E402  (the kit's poses, light and motion: the file's import list is shared)
    arm_to, burst, glow, pauldron, rig_arm_to, rig_hand_at, second_grip, shine, slash,
)

PAL_GOLD = (248, 204, 84)
PAL_WHITE = (242, 244, 250)
PAL_BLUE = (74, 124, 216)
PAL_PLATE = (226, 164, 58)      # the body's plate, a tone under the helm's and the pauldrons'
PAL_TRIM = (255, 240, 168)      # the pale gold that rims the plates
PAL_MAIL = (98, 116, 172)       # blue mail at the thighs and the upper arms: he is not gold from head to foot
PAL_STEEL = (122, 142, 198)     # the hammer's head: blue steel, against the gold beside it and the white wing over it
PAL_HAFT = (120, 78, 56)
PAL_HAIR = (156, 100, 62)       # chestnut under the gold helm (it was blond: helm, fringe and plate were one yellow)
PAL_LIGHT = (255, 238, 150)     # the light in the hammer, and its arc through the air
PAL_ARC_RIM = (226, 146, 34)


def _pal_hammer(draw, x, y, ang, length=13.0, k=1.0, pulse=0.0, lit_up=False, butt=5.4):
    """The warhammer gripped at (x, y), its haft along `ang` and `butt` long behind the hand: a
    haft banded in gold, and a head of blue steel flaring to a gold face at either end, a light
    set in a boss in its middle. `pulse` (0 to 1) swells that light; `lit_up` washes the head in
    it, in the blow."""
    def at(pts):
        return xform(pts, x, y, ang, k)

    L = length
    cel(draw, Limb(at([(-butt, 0.0), (L + 2.0, 0.0)]), [1.1 * k, 1.1 * k], cap0=True), PAL_HAFT, sh=None)
    px, py = at([(-butt - 0.4, 0.0)])[0]
    cel(draw, Ell(px, py, 1.5 * k, 1.5 * k), PAL_GOLD, sh=(0.4, 0.4), lw=0.7)
    cel(draw, Poly(at([(L - 5.6, -1.5), (L - 3.8, -1.5), (L - 3.8, 1.5), (L - 5.6, 1.5)])), PAL_GOLD, sh=None, lw=0.6)
    c = at([(L, 0.0)])[0]
    glow(draw, c[0], c[1], (8.8 + pulse * 1.6) * k, PAL_LIGHT, 0.42 + pulse * 0.4)
    # a block of steel between two faces of gold that stand proud of it (waisted to the haft it
    # was a bow tie, and a plain slab with a lozenge on it a playing card)
    head = [(L - 4.4, -7.6), (L + 4.4, -7.6), (L + 4.4, -4.5), (L + 3.0, -4.1), (L + 3.0, 4.1), (L + 4.4, 4.5), (L + 4.4, 7.6),
            (L - 4.4, 7.6), (L - 4.4, 4.5), (L - 3.0, 4.1), (L - 3.0, -4.1), (L - 4.4, -4.5)]
    caps = [(Poly(at([(L - 5.0, j * 4.3), (L + 5.0, j * 4.3), (L + 5.0, j * 8.2), (L - 5.0, j * 8.2)])), PAL_GOLD) for j in (-1, 1)]
    cel(draw, Poly(at([(L + 2.6, -1.4), (L + 5.8, 0.0), (L + 2.6, 1.4)])), PAL_GOLD, sh=None, lw=0.6)
    cel(draw, Poly(at(head)), PAL_STEEL, sh=(0.8, 0.7), regions=caps)
    for j in (-1, 1):
        stroke(draw, at([(L - 4.0, j * 4.4), (L + 4.0, j * 4.4)]), 0.5, ink(PAL_GOLD))
    # the light in it: a round boss of pale gold with a white heart
    w = (2.3 + pulse * 0.6) * k
    Ell(c[0], c[1], w + 0.7, w + 0.7).draw(draw, fill=PAL_GOLD)
    Ell(c[0], c[1], w, w).draw(draw, fill=PAL_LIGHT)
    Ell(c[0] - 0.3, c[1] - 0.3, w * 0.5, w * 0.5).draw(draw, fill=(255, 255, 255))
    if lit_up:
        shine(draw, Poly(at(head)), (255, 250, 214), 0.12)


def _pal_helm(r, draw, flap=0.0):
    """The winged helm. Head-on a gold dome with a wing either side; in
    profile an open-faced helm with a guard over the ear to the nape and the
    wing on its side, sweeping back; from behind it covers the head to the
    neck, a ridge down it and a blue rim. `flap` lifts the wings' tips."""
    hx, hy, rx, ry, d = r.hx, r.head_cy, r.head_rx, r.head_ry, r.d
    if not d:
        for s in (-1, 1):
            feather_wing(draw, hx + s * (rx - 0.4), hy - 5.0, s, 8.8, PAL_WHITE, flap=flap)
    dome = arc_pts(-0.4 if d else 0.0, hy - 0.8, rx + 1.2, ry + 1.0, 182, 358, 26)
    if d:
        guard = [(rx + 1.3, hy - 1.4), (-1.0, hy - 1.4), (-2.2, hy + 5.6), (-(rx - 1.0), hy + 7.4), (-(rx + 1.6), hy + 5.0)]
        cel(draw, Poly([(hx + d * u, y) for (u, y) in dome + guard]), PAL_GOLD, sh=(1.4, 1.0), hi=(0.8, 0.8))
        stroke(draw, [(hx - d * 1.0, hy - 1.9), (hx + d * (rx - 0.2), hy - 1.9)], 1.3, PAL_TRIM)
        gem(draw, hx + d * 3.2, hy - 5.0, 1.6, PAL_BLUE)
        feather_wing(draw, hx - d * 2.0, hy - 3.6, -d, 9.8, PAL_WHITE, flap=flap)
    elif r.back:
        neck = [(rx + 1.3, hy - 1.4), (rx - 0.4, hy + 6.0), (rx + 0.8, hy + 9.6), (4.0, hy + 10.6), (0.0, hy + 11.4)]
        pts = [(hx + u, y) for (u, y) in dome + neck] + [(hx - u, y) for (u, y) in neck[-2::-1]]
        ridge = Poly([(hx - 1.3, hy - ry - 3.0), (hx + 1.3, hy - ry - 3.0), (hx + 1.3, hy + 12.0), (hx - 1.3, hy + 12.0)])
        rim = Poly([(hx - rx - 3.0, hy + 6.2), (hx - 4.0, hy + 7.2), (hx, hy + 7.8), (hx + 4.0, hy + 7.2), (hx + rx + 3.0, hy + 6.2),
                    (hx + rx + 3.0, hy + 13.0), (hx - rx - 3.0, hy + 13.0)])
        cel(draw, Poly(pts), PAL_GOLD, sh=(1.4, 1.0), hi=(0.8, 0.8), regions=[(ridge, lit(PAL_GOLD, 0.9)), (rim, PAL_BLUE)])
        stroke(draw, [(hx - rx - 0.6, hy - 1.6), (hx + rx + 0.6, hy - 1.6)], 0.9, shade(PAL_GOLD, 1.2))
    else:
        cel(draw, Poly([(hx + u, y) for (u, y) in dome] + [(hx + rx + 1.3, hy - 1.4), (hx - rx - 1.3, hy - 1.4)]), PAL_GOLD,
            sh=(1.4, 1.0), hi=(0.8, 0.8))
        stroke(draw, [(hx - rx + 0.2, hy - 1.9), (hx + rx - 0.2, hy - 1.9)], 1.3, PAL_TRIM)
        gem(draw, hx, hy - 5.2, 1.8, PAL_BLUE)


def _pal_greaves(r, draw):
    """A gold shin plate on each leg under a pale knee: the thighs over them are blue mail."""
    for side in ((-1, 1) if not r.d else (-r.d, r.d)):
        (hx0, hy0), (fx, fy) = r.hip(side), r.foot(side)
        near = r.near(side)
        a = (hx0 + (fx - hx0) * 0.42, hy0 + (fy - hy0) * 0.42)
        b = (hx0 + (fx - hx0) * 0.96, hy0 + (fy - hy0) * 0.96 - 1.0)
        cel(draw, Limb([a, b], [3.3, 2.8]), PAL_PLATE if near else shade(PAL_PLATE, 0.6), sh=(0.7, 0.0),
            hi=(0.6, 0.0) if near else None, lw=0.8)
        cel(draw, Ell(a[0] + r.d * 0.4, a[1] - 0.1, 2.1, 1.5), PAL_TRIM if near else shade(PAL_TRIM, 0.6), sh=None, lw=0.6)


def _pal_tabard(r, draw):
    """The order's tabard over the cuirass: white, a blue cross on the chest, cut to a point
    below the belt and hemmed in gold. Narrower than the plate, so the gold shows either side."""
    cx, d = r.cx, r.d
    top, bot = r.sh_y - 1.6, r.hip_y + 4.6
    sw = r.wind * 0.6
    ln = r.lean * 0.8
    if d:
        pts = [(cx - d * 0.4 + ln, top), (cx + d * 3.2 + ln, top + 0.3), (cx + d * 5.0, r.waist_y),
               (cx + d * 5.4 - d * sw, bot - 0.6), (cx + d * 2.6 - d * sw, bot + 1.2), (cx - d * 0.2 - d * sw, bot - 0.8),
               (cx - d * 0.6, r.waist_y)]
        hem = pts[3:6]
    else:
        pts = [(cx - 3.9, top), (cx + 3.9, top), (cx + 4.3, r.waist_y), (cx + 4.8 + sw, bot - 0.4), (cx + sw, bot + 1.8),
               (cx - 4.8 + sw, bot - 0.4), (cx - 4.3, r.waist_y)]
        hem = pts[3:6]
    cel(draw, Poly(pts), PAL_WHITE, sh=(0.9, 0.0))
    stroke(draw, [(x, y - 0.9) for (x, y) in hem], 1.1, PAL_GOLD)
    cross(draw, cx + d * 2.2 + ln, r.sh_y + 3.2, 2.1, PAL_BLUE)


def draw_paladin(draw, ox, oy, direction, frame):
    r = rig(ox, oy, direction, frame, build=1.2, head=0.96, main=0)       # he places his own arms
    p, d, cx = r.pose, r.d, r.cx
    t, b = p.t, r.breath
    s = _hold_side(r)                                                      # the hammer's hand
    f = -s
    pulse = (0.0, 0.5, 1.0)[t] if p.idle else (1.0 if p.acting else 0.0)

    # The hammer, always in both hands. Standing it is carried across him: level at his hips
    # with its head out past his side (head-on and from behind, where it is beyond him and only
    # the head shows), its head ahead of his chest in profile. (Head up in one hand it sat on the
    # pauldron under the helm's wing, three pale things in a heap.) To strike: heaved up over
    # the shoulder, then down and across with a step; from behind the blow lands beyond him and
    # the head ends out past his other side.
    length, k, arc, beyond, butt = 13.0, 1.0, None, False, 5.4
    if p.ready:
        if d:
            hand, ang = (cx - d * 7.0, r.sh_y - 3.0), -90 - d * 30
        else:
            hand, ang = (cx + s * (r.sh_w + 5.8), r.sh_y - 4.6), -90 + s * 10
    elif p.strike:
        if d:
            hand, ang = (cx + d * 7.0, r.sh_y + 2.6), (44 if d > 0 else 136)
            arc = (cx + d * 3.0, r.sh_y + 3.0, 18.5, 1.0) + ((306, 396) if d > 0 else (234, 144))
        elif r.back:
            hand, ang, beyond, k = (cx + f * 4.0, r.waist_y + 0.8), (166 if s > 0 else 14), True, 0.8
            arc = (cx + f * 2.0, r.sh_y + 4.0, 17.5, 1.0) + ((-72, 34) if f > 0 else (252, 146))   # over that shoulder, beyond him
        else:
            hand, ang, k = (cx - s * 1.0, r.waist_y + 1.0), 90 + s * 52, 0.8
            arc = (cx + s * 3.0, r.sh_y + 2.5, 18.0, 1.0) + ((-52, 122) if s > 0 else (232, 58))
    elif d:
        hand, ang = (cx + d * 5.6, r.hip_y - 2.6 - b * 0.5 - abs(r.ph) * 0.4), -90 + d * (70 - b * 4 + r.ph * 3)
    else:
        a = 8.0 - b * 4.0 + r.ph * 2.0
        hand, ang, length, butt, beyond = (cx + s * 5.0, r.hip_y - 2.6 - b * 0.5), (a if s > 0 else 180.0 - a), 12.5, 9.2, r.back
    grip2 = second_grip(hand, ang, 7.2 if butt > 6.0 else 3.4)

    def hammer():
        if arc:
            slash(draw, arc[0], arc[1], arc[2], arc[4], arc[5], PAL_LIGHT, width=5.0, rim=PAL_ARC_RIM, squash=arc[3])
        a = math.radians(ang)
        if p.strike:                                     # the flash where it lands, round the head
            burst(draw, hand[0] + math.cos(a) * (length - 0.5) * k, hand[1] + math.sin(a) * (length - 0.5) * k, 8.2, PAL_LIGHT,
                  points=6, rot=ang + 30, rim=PAL_ARC_RIM, fat=1.7)
        _pal_hammer(draw, hand[0], hand[1], ang, length, k, pulse, lit_up=p.strike, butt=butt)
        if p.idle and t == 2:
            sparkle(draw, hand[0] + math.cos(a) * length - 2.4, hand[1] + math.sin(a) * length - 3.0, 2.6, (255, 255, 255))

    def vambrace(side, pts):
        _, e, w, _ = pts
        cel(draw, Limb([((e[0] + w[0]) / 2.0, (e[1] + w[1]) / 2.0), (w[0], w[1])], [2.8, 2.6]),
            PAL_PLATE if r.near(side) else shade(PAL_PLATE, 0.6), sh=(0.5, 0.3), lw=0.8)

    def arm(side):
        """One arm, without its hand: to the hammer's grip, or to the haft behind it."""
        to = hand if side == s else grip2
        pts = arm_to(r, side, to[0], to[1])
        rig_arm_to(r, draw, side, to[0], to[1], PAL_MAIL, hand=False)
        vambrace(side, pts)
        return pts[3]

    def gauntlet(side, at):
        cel(draw, Ell(at[0], at[1], 2.5, 2.5), PAL_GOLD if r.near(side) else shade(PAL_GOLD, 0.6), sh=(0.6, 0.6))

    hands = {}
    rig_cape(r, draw, PAL_WHITE, layer="under", length=r.base_y - 4.6)
    if beyond:
        hammer()
        hands[s] = arm(s)                                        # across his front: behind him, from here
        hands[f] = arm(f)
    if d:
        hands[-d] = arm(-d)
        gauntlet(-d, hands[-d])
    rig_legs(r, draw, PAL_MAIL, shade(PAL_PLATE, 0.5), width=1.08)
    _pal_greaves(r, draw)
    rig_torso(r, draw, PAL_PLATE)
    if not r.back:
        _pal_tabard(r, draw)
    rig_belt(r, draw, PAL_BLUE, buckle=PAL_GOLD)
    for side in _sides(r):
        if side not in hands:
            hands[side] = arm(side)
    rig_cape(r, draw, PAL_WHITE, layer="over", length=r.base_y - 4.6)
    if r.back:
        # the order's cross on the cape, and a band of gold along its hem
        sway = r.wind * 1.2
        cross(draw, cx + sway * 0.5, r.sh_y + 6.2, 4.2, PAL_BLUE)
        w = r.sh_w + 1.6
        stroke(draw, [(cx - w + sway, r.base_y - 6.6), (cx + w + sway, r.base_y - 6.6)], 1.3, PAL_GOLD)
    for side in _sides(r):
        pauldron(r, draw, side, PAL_GOLD, trim=PAL_TRIM, size=1.2, out=1.6 if not d else None, drop=0.6 if not d else None)
    head_skull(r, draw, SKIN)
    if not r.back:
        head_face(r, draw, SKIN, iris=(70, 120, 200), mood="sharp" if p.acting else "bright",
                  mouth="open" if p.strike else ("set" if p.ready else "smile"), brows=False)
    rig_hair(r, draw, PAL_HAIR, "short", hat=True, skin=SKIN)
    _pal_helm(r, draw, flap=(b * 1.1 if p.idle else (2.0 if p.strike else (-0.6 if p.ready else abs(r.ph) * 0.8))))
    if not beyond:
        hammer()
        for side in _sides(r):
            gauntlet(side, hands[side])


# ===================================================================
# RANGER (43) -- feathered cap, hooded cloak, a big yew longbow
#
# A hunter in a fantasy MMO's dress for one: the peaked cap with its red
# feather, a hood worn down as a mantle over his shoulders and a pine-green
# cloak to the knee, a leather jerkin over a pale shirt, bracers, cuffed boots,
# a quiver of red-fletched arrows across his back, and a longbow of pale yew
# nearly his own height (it was brown on brown, and he was green from cap to
# hem: on grass, nothing).
# Standing, the feather and the cloak's hem stir and the bow's tips rise with
# his breath. To attack he draws: the bow levelled, the string back to his
# collar and an arrow on it ("ready"; head-on and from behind the bow lies
# across him, as an archer aiming up or down the screen is drawn); then looses,
# the string straight again, his hand thrown back off it and the arrow a little
# way along its aim with the air parted behind it ("strike"): the game flies
# the same arrow, red feathers on steel.
# ===================================================================

RNG_GREEN = (72, 142, 84)       # the cap and the hood
RNG_DARK = (44, 100, 72)        # the cloak: pine, a step under them
RNG_LEATHER = (146, 100, 64)
RNG_FEATHER = (226, 60, 56)
RNG_JERKIN = (178, 126, 78)
RNG_SHIRT = (238, 226, 198)
RNG_YEW = (228, 186, 112)       # the bow: pale, so it is told from the leather and the cloak behind it
RNG_LEG = (98, 86, 70)
RNG_BOOT = (112, 76, 52)
RNG_CUFF = (192, 154, 108)
RNG_HAIR = (170, 110, 64)
RNG_STRING = (246, 242, 228)
RNG_WAKE = (255, 250, 226)      # the air parted behind an arrow, on a rim that holds on snow and sand
RNG_WAKE_RIM = (160, 136, 84)


def _rng_bow(draw, x, y, aim, pull=0.0, h=12.0, belly=3.8):
    """The longbow gripped at (x, y) and aimed along `aim` (degrees): its back to the target, its
    tips `h` either side of the grip, swept `belly` back toward the archer and flicked forward at
    their ends, a leather grip. `pull` is how far the string is drawn back from between the tips
    (a drawn bow is given a smaller `h` and a deeper `belly`: its limbs bend). Says where the
    string is drawn to: the nock, where the string hand and the arrow's tail are."""
    def at(pts):
        return xform(pts, x, y, aim)

    b, hh = belly, h
    nock = (-b - pull, 0.0)
    line = at([(-b + 0.2, -hh), nock, (-b + 0.2, hh)])
    stroke(draw, line, 1.0, (88, 72, 62))                # a pale string on a dark one: it holds on snow and on the deck
    stroke(draw, line, 0.45, RNG_STRING)
    stave = [(-b + 1.7, -hh - 1.3), (-b, -hh), (-b * 0.42, -hh * 0.56), (0.0, 0.0), (-b * 0.42, hh * 0.56), (-b, hh),
             (-b + 1.7, hh + 1.3)]
    cel(draw, Limb(at(stave), [0.6, 0.95, 1.35, 1.6, 1.35, 0.95, 0.6], cap0=True), RNG_YEW, sh=None, lw=0.8)
    cel(draw, Limb(at([(-0.5, -2.4), (0.0, 0.0), (-0.5, 2.4)]), [1.75, 1.9, 1.75], cap0=True), RNG_LEATHER, sh=None, lw=0.7)
    return at([nock])[0]


def _rng_wake(draw, x, y, ang, length=7.5):
    """The air parted behind an arrow whose nock is at (x, y), flying along `ang`: one line off
    its tail and a thinner one off each side, as the game draws it."""
    for (v, a0, a1, w) in ((0.0, -length, -0.8, 1.0), (-2.1, -length * 0.62, 1.2, 0.6), (2.1, -length * 0.62, 1.2, 0.6)):
        line = xform([(a0, v), (a1, v)], x, y, ang)
        stroke(draw, line, w + 0.9, RNG_WAKE_RIM)
        stroke(draw, line, w, RNG_WAKE)


def _rng_arrow(draw, x, y, ang, length=14.0):
    """An arrow, its nock at (x, y) and its head along `ang`: a slim shaft, red feathers, a steel
    broadhead."""
    def at(pts):
        return xform(pts, x, y, ang)

    L = length
    stroke(draw, at([(0.0, 0.0), (L - 2.6, 0.0)]), 1.5, (92, 66, 50))
    stroke(draw, at([(0.2, 0.0), (L - 2.8, 0.0)]), 0.7, (214, 178, 124))
    for j in (-1, 1):
        cel(draw, Poly(at([(0.3, j * 0.3), (0.9, j * 2.0), (4.0, j * 2.0), (5.0, j * 0.3)])), RNG_FEATHER, sh=None, lw=0.5)
    cel(draw, Poly(at([(L - 3.8, -1.9), (L, 0.0), (L - 3.8, 1.9), (L - 2.8, 0.0)])), STEEL, sh=None, lw=0.6)


def _rng_quiver(draw, bx, by, tx, ty):
    """A leather quiver from its foot (bx, by) to its mouth (tx, ty), three
    red-fletched arrows standing out of it."""
    ang = math.degrees(math.atan2(ty - by, tx - bx))
    ln = math.hypot(tx - bx, ty - by)
    for k in (-1.3, 0.1, 1.5):
        stroke(draw, xform([(ln - 0.5, k), (ln + 2.6, k * 1.15)], bx, by, ang), 0.6, (226, 222, 210))
        cel(draw, Poly(xform([(ln + 1.6, k * 1.15 - 1.0), (ln + 5.0, k * 1.2 - 0.9), (ln + 5.6, k * 1.2), (ln + 5.0, k * 1.2 + 0.9),
                              (ln + 1.6, k * 1.15 + 1.0)], bx, by, ang)), RNG_FEATHER, sh=None, lw=0.5)
    cel(draw, Poly(xform([(0.0, -1.9), (ln, -2.4), (ln, 2.4), (0.0, 1.9)], bx, by, ang)), RNG_LEATHER, sh=(0.5, 0.5))
    cel(draw, Poly(xform([(ln - 2.0, -2.5), (ln, -2.5), (ln, 2.5), (ln - 2.0, 2.5)], bx, by, ang)), shade(RNG_LEATHER, 1.4),
        sh=None, lw=0.6)


def _rng_sleeve(r, draw, side, pts):
    """An arm through its shoulder, elbow and wrist (as arm_to gives them): the shirt's sleeve,
    and a leather bracer over the forearm."""
    s0, e, w = pts[0], pts[1], pts[2]
    near = r.near(side)
    cel(draw, Limb([s0, e, w], [2.1, 1.9, 1.7]), RNG_SHIRT if near else shade(RNG_SHIRT, 0.6), sh=(0.8, 0.4))
    cel(draw, Limb([((e[0] + w[0]) / 2.0, (e[1] + w[1]) / 2.0), w], [1.95, 1.8]),
        RNG_LEATHER if near else shade(RNG_LEATHER, 0.6), sh=(0.5, 0.3), lw=0.8)


def _rng_cloak(r, draw, layer):
    """The cloak, to the knee, its hem cut in two soft points: behind him head-on and in profile
    ("under"), over his back from behind ("over"). It stirs with the rig's wind."""
    if (layer == "under" and r.back) or (layer == "over" and not r.back):
        return
    cx, d, w = r.cx, r.d, r.sh_w
    sway = r.wind * 1.2
    bot = r.hip_y + 6.6
    if d:
        back = 8.4 + abs(r.wind) * 1.3
        pts = [(cx - d * 1.0, r.sh_y - 2.6), (cx - d * 4.6, r.sh_y - 1.0), (cx - d * back, bot), (cx - d * (back - 2.8), bot - 2.6),
               (cx - d * (back - 5.2), bot + 0.6), (cx - d * 1.4, bot - 2.2), (cx + d * 1.0, r.hip_y - 2.0)]
        cel(draw, Poly(pts), RNG_DARK, sh=(0.9, 0.0))
    elif r.back:
        pts = [(cx - w + 0.6, r.sh_y - 2.8), (cx + w - 0.6, r.sh_y - 2.8), (cx + w + 2.4 + sway, bot - 1.2),
               (cx + w - 1.4 + sway, bot + 1.2), (cx + 2.2 + sway, bot - 1.8), (cx + sway, bot + 2.0), (cx - 2.2 + sway, bot - 1.8),
               (cx - w + 1.4 + sway, bot + 1.2), (cx - w - 2.4 + sway, bot - 1.2)]
        fold = Poly([(cx - 0.8, r.sh_y), (cx + 0.8, r.sh_y), (cx + 1.4 + sway, bot + 2.0), (cx - 1.4 + sway, bot + 2.0)])
        cel(draw, Poly(pts), RNG_DARK, sh=(1.8, 0.0), regions=[(fold, shade(RNG_DARK, 0.8))])
    else:
        pts = [(cx - w + 0.4, r.sh_y - 2.8), (cx + w - 0.4, r.sh_y - 2.8), (cx + w + 3.2 + sway, bot - 1.0),
               (cx + w + 0.4 + sway, bot + 1.0), (cx + sway, bot - 1.6), (cx - w - 0.4 + sway, bot + 1.0), (cx - w - 3.2 + sway, bot - 1.0)]
        cel(draw, Poly(pts), shade(RNG_DARK, 1.2), sh=(1.2, 0.0))


def _rng_mantle(r, draw):
    """The hood, worn down: a mantle over his shoulders cut to a point on his chest and pinned
    there (head-on), bunched at his nape (profile), hanging in a point down his back (behind)."""
    cx, d, sy, w = r.cx, r.d, r.sh_y, r.sh_w
    ln = r.lean * 0.8
    if d:
        cel(draw, Ell(cx - d * 5.2 + ln, sy - 2.0, 3.5, 2.9), RNG_GREEN, sh=(0.6, 0.6))
        cel(draw, Poly([(cx - d * 3.8 + ln, sy - 2.6), (cx + d * 3.2 + ln, sy - 2.4), (cx + d * 4.6 + ln, sy + 1.0),
                        (cx + d * 2.2 + ln, sy + 3.6), (cx - d * 1.0 + ln, sy + 2.4), (cx - d * 4.6 + ln, sy + 3.2),
                        (cx - d * 5.6 + ln, sy + 0.4)]), RNG_GREEN, sh=(0.8, 0.6))
    elif r.back:
        cel(draw, Poly([(cx - 8.0, sy - 4.6), (cx - 4.0, sy - 5.6), (cx + 4.0, sy - 5.6), (cx + 8.0, sy - 4.6), (cx + 6.4, sy + 2.2),
                        (cx, sy + 5.8), (cx - 6.4, sy + 2.2)]), RNG_GREEN, sh=(0.8, 0.8))
    else:
        right = [(w + 1.4, sy - 1.9), (w + 2.6, sy + 2.0), (w - 0.4, sy + 3.2), (3.0, sy + 2.2)]
        cel(draw, Poly([(cx + u, y) for (u, y) in right] + [(cx, sy + 4.6)] + [(cx - u, y) for (u, y) in right[::-1]]),
            RNG_GREEN, sh=(0.8, 0.6))
        cel(draw, Ell(cx, sy + 1.6, 1.3, 1.3), GOLD, sh=None, lw=0.6)


def _rng_cap(r, draw):
    """The feathered cap: a peaked hunter's hat, which turns round when he does, its red feather
    stirring behind it."""
    hx, hy, rx, ry, d = r.hx, r.head_cy, r.head_rx, r.head_ry, r.d
    m = -1 if r.back else 1
    if d:
        cap = Poly([(hx + d * (rx + 3.0), hy - 3.4), (hx + d * rx, hy - 7.0), (hx, hy - ry - 1.4), (hx - d * (rx - 2.0), hy - ry + 0.6),
                    (hx - d * (rx + 2.4), hy - 4.0), (hx - d * (rx + 1.0), hy - 2.6)])
    else:
        cap = Poly([(hx + m * u, y) for (u, y) in ((-rx - 2.0, hy - 2.4), (-rx + 1.0, hy - 7.6), (-2.0, hy - ry - 1.2),
                                                    (5.0, hy - ry - 0.2), (rx + 3.4, hy - 4.2), (rx + 1.0, hy - 2.4))])
    cel(draw, cap, RNG_GREEN, sh=(1.4, 1.0))
    stroke(draw, [(hx - m * (rx + 1.0), hy - 3.0), (hx + m * (rx + 0.6), hy - 3.0)] if not d else
           [(hx - d * (rx + 0.6), hy - 3.4), (hx + d * (rx + 1.4), hy - 3.4)], 1.1, RNG_DARK)
    k = -d if d else -m
    fx = hx + k * 5.0
    blow = r.wind * 0.9
    cel(draw, Limb([(fx, hy - 4.4), (fx + k * 3.6, hy - 11.0), (fx + k * (8.6 + blow), hy - 15.8 + abs(blow) * 0.5)], [1.2, 2.5, 0.5]),
        RNG_FEATHER, sh=(0.6, 0.0))
    stroke(draw, [(fx + k * 0.6, hy - 5.6), (fx + k * 3.4, hy - 10.6), (fx + k * (7.4 + blow), hy - 14.6 + abs(blow) * 0.5)], 0.5,
           shade(RNG_FEATHER, 1.4))


def draw_ranger(draw, ox, oy, direction, frame):
    r = rig(ox, oy, direction, frame, build=0.98, main=0)                # he places his own arms
    p, d, cx = r.pose, r.d, r.cx
    b, sy = r.breath, r.sh_y
    bs = d if d else _hold_side(r)          # the bow arm: the near one in profile
    ss = -bs                                # the string hand's
    order = (-d, d) if d else (-1, 1)

    # Where the bow is gripped and how it is aimed, how far the string is drawn, the arrow on it
    # (`nocked`: its length) or just off it (`loosed`: tail, aim, length), and where the string
    # hand is flung once it lets go (`free`). `beyond`: seen from behind, it all happens past him.
    pull, h, belly, nocked, loosed, free, beyond = 0.0, 12.0, 3.8, None, None, None, False
    if d:
        def fwd(a):
            return a if d > 0 else 180.0 - a
        if p.ready:
            # low enough that the bent bow's upper tip clears his chin: the head is half of him
            grip, aim, pull, h, belly, nocked = (cx + d * 13.2, sy + 4.6), fwd(0.0), 8.4, 8.8, 6.5, 18.4
        elif p.strike:
            grip, aim, h, belly, free = (cx + d * 12.0, sy + 5.2), fwd(4.0), 10.6, 3.2, (cx - d * 6.4, sy + 1.4)
            loosed = ((cx + d * 14.4, sy + 4.6), fwd(0.0), 9.6)
        else:
            grip = (cx + d * (9.0 - r.ph * 0.6), r.hip_y - 2.2 - b * 0.5 - abs(r.ph) * 0.3)
            aim = fwd(22.0 - b * 3.0 + r.ph * 2.0)
    elif p.acting:
        # Up or down the screen the bow is canted across him, as an archer seen from above is
        # drawn (upright in front of him it would stand on his face); from behind it is beyond
        # him, and what shows is the limb and the arrow out past his head on the bow arm's side.
        beyond = r.back
        aim = (-90.0 + bs * 28.0) if r.back else (90.0 - bs * 28.0)
        a = math.radians(aim)
        if p.ready:
            grip = (cx + bs * 9.0, sy - 3.0) if r.back else (cx + bs * 5.0, r.waist_y + 3.0)
            pull, h, belly, nocked = 5.6, 9.6, 5.6, (15.4 if r.back else 13.6)
        else:
            grip = (cx + bs * 8.6, sy - 2.6) if r.back else (cx + bs * 5.0, r.waist_y + 2.6)
            h, belly = 11.0, 3.4
            free = (cx + ss * (r.sh_w + 5.2), sy + 0.8) if r.back else (cx + ss * (r.sh_w + 4.8), sy - 0.4)
            # (from behind it flies a little wide of the bow, or the head it passes hides it)
            off = (4.0, bs * 3.2) if r.back else (2.6, 0.0)
            loosed = ((grip[0] + math.cos(a) * off[0] + off[1], grip[1] + math.sin(a) * off[0]), aim, 10.4)
    else:
        a = 8.0 + b * 2.0 + r.ph * bs * 1.5
        grip, aim = (cx + bs * (r.sh_w + 6.2), r.hip_y - 3.0 - b * 0.6), (a if bs > 0 else 180.0 - a)
    a = math.radians(aim)
    nock = (grip[0] - math.cos(a) * (belly + pull), grip[1] - math.sin(a) * (belly + pull))

    state = {}

    def bow():
        if loosed:
            _rng_wake(draw, loosed[0][0], loosed[0][1], loosed[1])     # under the bow it left
        _rng_bow(draw, grip[0], grip[1], aim, pull, h, belly)

    def bow_arm():
        pts = arm_to(r, bs, grip[0], grip[1], stretch=1.6)
        _rng_sleeve(r, draw, bs, pts)

    def string_arm():
        """The other arm: hanging, drawn back to the nock with its elbow out, or flung off the string."""
        s0 = r.shoulder(ss)
        if free is not None:
            pts = arm_to(r, ss, free[0], free[1])
            state["hand"] = pts[3]
        elif p.ready:
            n = nock
            if d:
                pts = arm_to(r, ss, n[0], n[1])
            elif r.back:
                n = (cx + ss * 2.4, sy - 1.6)                    # at his chin, past his head: only the elbow shows
                e = (cx + ss * (r.sh_w + 4.8), sy + 1.6)
                pts = (s0, e, (n[0] + ss * 1.0, n[1] + 0.3), n)
            else:
                e = (cx + ss * (r.sh_w + 3.8), sy + 3.0)         # the elbow out, as an archer's is
                pts = (s0, e, (n[0] + ss * 1.0, n[1] + 0.2), n)
            state["hand"] = n
        else:
            pts = arm_pts(r, ss)
            state["hand"] = pts[3]
        _rng_sleeve(r, draw, ss, pts)

    def hands():
        if not beyond:
            rig_hand_at(r, draw, bs, grip, SKIN)
        if (beyond and p.ready) or (d and not p.acting):     # past his head; or the far hand, drawn behind him already
            return
        rig_hand_at(r, draw, ss, state["hand"], RNG_LEATHER)

    def arrows():
        if nocked:
            _rng_arrow(draw, nock[0], nock[1], aim, nocked)
        if loosed:
            _rng_arrow(draw, loosed[0][0], loosed[0][1], loosed[1], loosed[2])

    def legs():
        for side in order:
            rig_legs(r, draw, RNG_LEG, RNG_BOOT, sides=(side,))
            fx, fy = r.foot(side)
            cel(draw, Ell(fx + d * 0.3, fy - 2.7, 3.0, 1.4), RNG_CUFF if r.near(side) else shade(RNG_CUFF, 0.6), sh=(0.0, 0.5), lw=0.7)

    def head():
        rig_head(r, draw, SKIN, hair=RNG_HAIR, style="short", eye_color=(70, 130, 70), hat=True,
                 mood="sharp" if p.acting else "bright", expression="set" if p.ready else ("open" if p.strike else "smirk"))
        _rng_cap(r, draw)

    _rng_cloak(r, draw, "under")
    if r.back:
        if beyond:
            bow()
            arrows()                                    # what clears his head of them shows
            bow_arm()
            rig_hand_at(r, draw, bs, grip, SKIN)
            string_arm()
        legs()
        rig_torso(r, draw, RNG_JERKIN)
        rig_belt(r, draw, RNG_LEATHER, buckle=GOLD)
        if not beyond:
            bow()                                       # at his side, under the arm that holds it
            bow_arm()
            string_arm()
        _rng_cloak(r, draw, "over")
        _rng_mantle(r, draw)
        # the quiver and its strap over the cloak
        stroke(draw, [(cx + 6.4, sy - 2.6), (cx - 5.6, r.waist_y + 1.6)], 1.2, RNG_LEATHER)
        _rng_quiver(draw, cx + 2.8, r.waist_y + 2.4, cx + 6.6, sy - 2.6)
        head()
        hands()
        return
    # The quiver over his shoulder: its fletchings show past the shoulder head-on, the whole of
    # it in profile.
    if d:
        _rng_quiver(draw, cx - d * 2.6, r.hip_y + 0.5, cx - d * 7.0, sy + 0.6)
        string_arm()                                    # the far arm
        if not p.acting:
            rig_hand_at(r, draw, ss, state["hand"], RNG_LEATHER)
    else:
        _rng_quiver(draw, cx - 3.4, sy + 4.5, cx - 8.2, sy - 1.0)
    legs()
    rig_torso(r, draw, RNG_JERKIN)
    if not d:
        stroke(draw, [(cx - 5.0, sy - 1.6), (cx + 5.0, r.waist_y + 0.6)], 1.2, RNG_LEATHER)
    rig_belt(r, draw, RNG_LEATHER, buckle=GOLD)
    if d or not p.acting:
        bow()                                           # under the arm that holds it; in profile its tip behind his jaw
    bow_arm()
    if not d:
        string_arm()
    _rng_mantle(r, draw)
    head()
    if not d and p.acting:
        bow()                                           # across him, over everything
    arrows()
    hands()


# ===================================================================
# BERSERKER (44) -- a wolf pelt for a hood, warpaint, twin axes
# ===================================================================

from sprite_base import bez as _ber_bez  # this block's own: the file's import list is shared

BER_WOLF = (140, 142, 160)
BER_WOLF_DK = (92, 94, 118)
BER_WOLF_LT = (226, 222, 216)
BER_NOSE = (44, 38, 48)
BER_HAIR = (212, 72, 42)
BER_PAINT = (70, 110, 222)
BER_FUR = (170, 126, 82)
BER_STEEL = (214, 222, 236)
# his own hair under the pelt: the wild fringe and side locks, without the
# crown of spikes, which stood up round the wolf's head like a helmet's crest
BER_HAIR_STYLE = dict(HAIR_STYLES["wild"], spikes=None, vol=1.2)
# head-on the wolf's lip lies on his brow, and the fringe stays under it
BER_HAIR_FRONT = dict(BER_HAIR_STYLE, fringe=((-0.6, 2.0), (-0.2, 2.4), (0.2, 2.4), (0.6, 2.0)), sweep=0.0)
BER_CUFF = (214, 180, 132)
BER_EDGE = (250, 252, 255)      # the axes' ground edges
BER_AXE_K = 1.22                # his axes, against a hand axe's size: two weapons with presence
BER_ARC = (255, 176, 96)        # an axe's cut through the air: the game's orange, on a rim of ember
BER_ARC_RIM = (212, 70, 22)


def _ber_axe(draw, x, y, ang, flip, length=10.0, far=False, k=1.0):
    """A bearded hand axe gripped at (x, y): the haft along `ang`, the bit on
    the `flip` side, its beard swept back toward the hand and its edge ground
    bright. `k` is its size."""
    L = length
    steel = BER_STEEL if not far else shade(BER_STEEL, 0.8)
    wood = WOOD if not far else shade(WOOD, 0.6)

    def at(pts):
        return xform(pts, x, y, ang, k, flip)

    cel(draw, Limb(xform([(-2.8, 0.0), (L + 1.0, 0.0)], x, y, ang, k), [1.0 * k, 0.9 * k], cap0=True), wood, sh=None)
    poll = [(L - 4.0, -0.7), (L - 0.8, -0.7), (L - 1.2, -2.3), (L - 3.6, -2.3)]
    cel(draw, Poly(at(poll)), shade(steel, 0.9), sh=None)
    edge = _ber_bez((L + 1.8, 5.6), (L - 2.4, 8.8), (L - 6.8, 5.4), 8)
    bit = [(L - 4.4, 0.7), (L - 0.4, 0.7), (L + 0.5, 2.8)] + edge + [(L - 4.8, 3.0)]
    cheek = [(L - 4.4, 0.7), (L - 0.4, 0.7), (L + 0.5, 2.8), (L + 0.8, 4.0), (L - 2.4, 5.4), (L - 5.4, 4.0), (L - 4.8, 3.0)]
    ground = edge + _ber_bez((L - 5.6, 4.9), (L - 2.4, 7.2), (L + 1.0, 5.0), 8)
    cel(draw, Poly(at(bit)), steel, sh=None,
        regions=[(Poly(at(cheek)), shade(steel, 0.9)), (Poly(at(ground)), BER_EDGE if not far else shade(BER_EDGE, 0.5))])


def _ber_ear(draw, x, y, lean, inner=True, far=False):
    """One of the wolf's ears, standing on (x, y) and leaning `lean`: dark at
    the tip, and dark inside where its opening shows."""
    col = BER_WOLF if not far else shade(BER_WOLF, 0.6)
    tip = (x + lean * 2.4, y - 8.8)
    shape = Poly([(x - 3.1, y + 1.4), (x - 2.2 + lean * 0.9, y - 4.0), tip, (x + 2.4 + lean * 1.4, y - 3.6), (x + 3.1, y + 1.4)])
    regions = [(Poly([(tip[0] - 3.0, tip[1] - 1.0), (tip[0] + 3.0, tip[1] - 1.0), (tip[0] + 2.6, tip[1] + 3.2),
                      (tip[0] - 2.6, tip[1] + 3.2)]), BER_WOLF_DK)]
    if inner:
        regions.append((Poly([(x - 1.5, y + 1.0), (x + lean * 1.6, y - 5.6), (x + 1.7, y + 1.0)]), BER_WOLF_DK))
    cel(draw, shape, col, sh=(0.5, 0.4), regions=regions)


def _ber_hood_front(r, draw):
    """The wolf's head worn as a hood, seen head-on: ears up, its muzzle down
    over his brow with a fang either side, its cheek ruff over his temples."""
    hx, hy, rx, ry = r.hx, r.head_cy, r.head_rx, r.head_ry
    for s in (-1, 1):
        _ber_ear(draw, hx + s * 7.2, hy - 11.0, s * 1.0)
    right = [(rx + 3.8, hy + 1.6), (rx + 1.2, hy + 0.9), (rx + 1.6, hy + 3.4), (rx - 1.4, hy + 0.4),
             (7.4, hy - 2.9), (4.4, hy - 3.1), (3.4, hy - 1.9), (1.8, hy - 1.0)]
    pts = arc_pts(hx, hy - 1.6, rx + 2.0, ry + 1.6, 180, 360, 28)
    pts += [(hx + u, y) for (u, y) in right] + [(hx, hy - 0.8)] + [(hx - u, y) for (u, y) in right[::-1]]
    marks = [(Poly([(hx - 2.4, hy - 9.6), (hx + 2.4, hy - 9.6), (hx + 4.8, hy - 3.4), (hx + 3.8, hy + 1.0), (hx - 3.8, hy + 1.0),
                    (hx - 4.8, hy - 3.4)]), BER_WOLF_LT)]
    for s in (-1, 1):
        marks.append((Poly([(hx + s * (rx - 2.0), hy - 0.4), (hx + s * (rx + 6.0), hy - 2.0), (hx + s * (rx + 6.0), hy + 6.0),
                            (hx + s * (rx - 2.0), hy + 6.0)]), BER_WOLF_LT))
    marks.append((Poly([(hx - 3.0, hy - ry - 5.0), (hx + 3.0, hy - ry - 5.0), (hx + 2.0, hy - 9.6), (hx - 2.0, hy - 9.6)]), BER_WOLF_DK))
    cel(draw, Poly(pts), BER_WOLF, sh=(1.2, 1.0), regions=marks)
    for s in (-1, 1):
        Poly([(hx + s * 3.6, hy - 6.0), (hx + s * 8.0, hy - 8.2), (hx + s * 8.3, hy - 6.8), (hx + s * 4.2, hy - 5.0)]).draw(draw, fill=BER_NOSE)
        Ell(hx + s * 5.9, hy - 6.5, 0.8, 0.7).draw(draw, fill=(252, 214, 70))
        Poly([(hx + s * 3.9 - 0.8, hy - 2.9), (hx + s * 3.9 + 0.8, hy - 2.9), (hx + s * 3.9, hy - 0.4)]).draw(draw, fill=(252, 250, 240))
    cel(draw, Ell(hx, hy - 2.4, 2.1, 1.5), BER_NOSE, sh=None, line=False)
    Ell(hx - 0.7, hy - 2.9, 0.7, 0.45).draw(draw, fill=(150, 144, 160))


def _ber_hood_side(r, draw):
    """The same in profile: the snout out over his brow like a cap's peak,
    nose at its tip and a fang under it, the ruff down behind his cheek."""
    hx, hy, rx, ry, d = r.hx, r.head_cy, r.head_rx, r.head_ry, r.d

    def loc(pts):
        return [(hx + d * u, y) for (u, y) in pts]

    _ber_ear(draw, hx + d * 1.8, hy - 12.6, -d * 0.4, inner=False, far=True)
    _ber_ear(draw, hx - d * 3.2, hy - 12.2, -d * 0.8)
    top = arc_pts(-0.4, hy - 1.6, rx + 1.8, ry + 1.6, 176, 320, 26)
    snout = [(rx + 0.4, hy - 8.6), (rx + 5.8, hy - 6.8), (rx + 7.0, hy - 5.6), (rx + 7.0, hy - 3.6), (rx + 5.6, hy - 2.2),
             (rx + 2.6, hy - 2.4), (rx - 1.6, hy - 2.9), (6.4, hy - 2.6), (-1.0, hy - 2.2), (-1.8, hy + 0.5)]
    ruff = [(-0.6, hy + 3.4), (-3.0, hy + 2.4), (-2.6, hy + 5.8), (-5.4, hy + 3.6), (-6.6, hy + 6.6), (-8.8, hy + 3.6),
            (-(rx + 1.4), hy + 5.2), (-(rx + 1.2), hy + 1.4)]
    pale = Poly(loc([(3.0, hy - 4.0), (rx + 9.0, hy - 5.0), (rx + 9.0, hy + 1.0), (3.0, hy + 1.0)]))
    crown = Limb(loc([(rx + 1.6, hy - 8.4), (5.0, hy - ry - 2.2), (-4.0, hy - ry - 2.6), (-(rx + 0.2), hy - 6.0),
                      (-(rx + 1.6), hy + 1.0)]), 2.3)
    cel(draw, Poly(loc(top + snout + ruff)), BER_WOLF, sh=(1.2, 1.0), regions=[(pale, BER_WOLF_LT), (crown, BER_WOLF_DK)])
    Poly(loc([(3.6, hy - 7.6), (8.2, hy - 6.6), (7.8, hy - 5.5), (4.0, hy - 6.1)])).draw(draw, fill=BER_NOSE)
    Ell(hx + d * 6.4, hy - 6.5, 0.8, 0.7).draw(draw, fill=(252, 214, 70))
    cel(draw, Ell(hx + d * (rx + 6.5), hy - 5.3, 1.6, 1.5), BER_NOSE, sh=None, line=False)
    fx = hx + d * (rx + 3.6)
    Poly([(fx - 0.8, hy - 2.5), (fx + 0.8, hy - 2.5), (fx + d * 0.2, hy + 0.3)]).draw(draw, fill=(252, 250, 240))


def _ber_pelt_back(r, draw, sway):
    """The whole pelt from behind: the wolf's head capping his, its ruff at
    his nape, the hide down his back with a dark stripe along the spine, and
    the tail swinging under a ragged hem."""
    cx, hx, hy, rx, ry = r.cx, r.hx, r.head_cy, r.head_rx, r.head_ry
    sw, sy, py = r.sh_w, r.sh_y, r.hip_y
    for s in (-1, 1):
        _ber_ear(draw, hx + s * 7.2, hy - 11.0, s * 1.0, inner=False)
    tip = (cx + sway * 3.4, r.base_y - 3.4)
    cel(draw, Limb([(cx, py + 1.6), (cx + 0.4 + sway * 1.8, py + 5.8), tip], [2.2, 3.3, 1.2]), BER_WOLF, sh=(0.8, 0.5),
        regions=[(Ell(tip[0], tip[1] + 0.6, 3.6, 2.6), BER_WOLF_LT)])
    right = [(rx + 3.4, hy + 1.4), (rx - 0.4, hy + 0.8), (8.6, hy + 3.4), (6.4, hy + 2.0), (6.2, hy + 8.6),
             (sw + 3.2, sy + 0.4), (sw + 3.8, sy + 3.2), (sw + 1.8, sy + 3.6), (sw + 1.2, py + 0.2)]
    hem = [(7.6, py + 4.2), (5.4, py + 2.2), (3.2, py + 4.6), (1.2, py + 2.6)]
    pts = arc_pts(hx, hy - 1.6, rx + 2.0, ry + 1.6, 180, 360, 28)
    pts += [(cx + u, y) for (u, y) in right] + [(cx + u + sway, y) for (u, y) in hem]
    pts += [(cx - u + sway, y) for (u, y) in hem[::-1]] + [(cx - u, y) for (u, y) in right[::-1]]
    stripe = Poly([(hx - 3.0, hy - ry - 5.0), (hx + 3.0, hy - ry - 5.0), (cx + 2.0 + sway, py + 5.0), (cx - 2.0 + sway, py + 5.0)])
    cel(draw, Poly(pts), BER_WOLF, sh=(1.4, 1.0), regions=[(stripe, BER_WOLF_DK)])


def draw_berserker(draw, ox, oy, direction, frame):
    r = rig(ox, oy, direction, frame, build=1.24, head=0.96, main=0)      # he places his own arms
    p, d, cx = r.pose, r.d, r.cx
    b = r.breath
    hx, hy, rx = r.hx, r.head_cy, r.head_rx
    sway = r.wind * 0.9
    leg, boot = (96, 76, 66), (88, 62, 46)
    a = d if d else _hold_side(r)           # the axe that strikes: the near one in profile
    o = -a                                  # and the other, which is raised for the next blow as it lands

    # Where each hand is, how its axe lies and which side its bit is on, by pose. Standing they
    # are carried heads up at his sides (head-on) or one ahead and one low (profile). To strike,
    # one is heaved up and back while the other guards low ("ready"), then chopped down and
    # across with a step as the other goes up in its turn ("strike"): two axes, one after the other.
    K = BER_AXE_K
    axes, arc, reach = {}, None, {}
    if p.ready:
        if d:
            axes[a] = ((cx - d * 7.4, r.sh_y - 2.8), -90 - d * 32, d, K)
            axes[o] = ((cx + d * 6.4, r.hip_y - 3.6), -90 + d * 64, d, K)
        else:
            axes[a] = ((cx + a * (r.sh_w + 3.4), r.sh_y - 5.0), -90 + a * 8, a, K)
            axes[o] = ((cx + o * (r.sh_w + 1.0), r.hip_y - 3.6), (36 if o > 0 else 144), -o, K * 0.92)     # out low, its bit up
    elif p.strike:
        if d:
            axes[a] = ((cx + d * 8.6, r.sh_y + 4.4), (24 if d > 0 else 156), d, K)
            axes[o] = ((cx - d * 5.0, r.waist_y), (195 if d > 0 else -15), -d, K)        # flung out behind him
            arc = (cx + d * 4.5, r.sh_y + 3.0, 16.5) + ((298, 386) if d > 0 else (242, 154))
        elif r.back:
            # beyond him, the blow comes down on its own side: the bit ends low, out past his hip
            axes[a] = ((cx + a * (r.sh_w + 2.4), r.waist_y + 1.5), 90 - a * 24, -a, K * 0.85)
            axes[o] = ((cx + o * (r.sh_w + 3.4), r.sh_y - 3.6), -90 + o * 12, o, K)
            arc = (cx + a * 5.0, r.sh_y + 4.0, 15.0) + ((-80, 70) if a > 0 else (260, 110))
        else:
            axes[a] = ((cx + a * 1.0, r.waist_y + 1.5), 90 + a * 40, a, K * 0.85)
            axes[o] = ((cx + o * (r.sh_w + 3.4), r.sh_y - 3.6), -90 + o * 12, o, K)
            arc = (cx + a * 3.0, r.sh_y + 2.5, 16.5) + ((-52, 118) if a > 0 else (232, 62))
    elif d:
        reach = {d: (0.5, 0.0, 0.0), -d: (0.2, 1.8, 0.0)}
        axes[d] = (hand_at(r, d, 0.5), -90 + d * (50 - b * 5), d, K)
        axes[-d] = (hand_at(r, -d, 0.2, 1.8), 90 - d * 58, d, K)
    else:
        for s in (-1, 1):
            reach[s] = (0.0, 0.0, 1.2)
            axes[s] = (hand_at(r, s, 0.0, 0.0, 1.2), -90 + s * (18 + b * 4 + r.ph * s * 5), s, K)

    grip = {}

    def arm(side):
        """One arm to its axe, warpaint in a band across the forearm; says where the hand is."""
        to = axes[side][0]
        pts = arm_to(r, side, to[0], to[1], stretch=1.5) if p.acting else arm_pts(r, side, *reach[side])
        near = r.near(side)
        aw = 2.2 * min(r.build, 1.3)
        cel(draw, Limb([pts[0], pts[1], pts[2]], [aw, aw * 0.9, aw * 0.82]), SKIN_TAN if near else shade(SKIN_TAN, 0.6), sh=(0.8, 0.4))
        (ex, ey), (wx, wy) = pts[1], pts[2]
        ln = math.hypot(wx - ex, wy - ey) or 1.0
        nx, ny = -(wy - ey) / ln * 2.0, (wx - ex) / ln * 2.0
        mx, my = (ex + wx) / 2.0, (ey + wy) / 2.0
        if near:
            stroke(draw, [(mx - nx, my - ny), (mx + nx, my + ny)], 1.3, BER_PAINT)
        grip[side] = pts[3]

    def axe(side):
        _, ang, flip, k = axes[side]
        h = grip[side]
        _ber_axe(draw, h[0], h[1], ang, flip, far=not r.near(side), k=k)
        cel(draw, Ell(h[0], h[1], 2.2, 2.2), SKIN_TAN if r.near(side) else shade(SKIN_TAN, 0.5), sh=(0.6, 0.6))

    def cut():
        if arc:
            slash(draw, arc[0], arc[1], arc[2], arc[3], arc[4], BER_ARC, width=4.6, rim=BER_ARC_RIM)

    if d:
        # the far hand's axe
        arm(-d)
        axe(-d)
    elif r.back:
        cut()                                           # the blow lands beyond him
    # fur-topped boots
    for side in ((-d, d) if d else (-1, 1)):
        rig_legs(r, draw, leg, boot, sides=(side,))
        fx, fy = r.foot(side)
        cel(draw, Ell(fx + d * 0.3, fy - 2.5, 3.2, 1.5), BER_CUFF if r.near(side) else shade(BER_CUFF, 0.6), sh=(0.0, 0.5))
    rig_torso(r, draw, SKIN_TAN)
    if not r.back:
        stroke(draw, [(cx - 4.2 + d, r.waist_y - 2.4), (cx + 4.2 + d, r.waist_y - 2.4)], 1.5, BER_PAINT)
    # fur kilt, ragged at the hem
    if d:
        kilt = Poly([(cx - 5.0, r.waist_y + 0.6), (cx + 5.2, r.waist_y + 0.6), (cx + 6.0, r.hip_y + 2.6), (cx + 3.6, r.hip_y + 4.2),
                     (cx + 1.6, r.hip_y + 2.8), (cx - 0.6, r.hip_y + 4.4), (cx - 2.8, r.hip_y + 2.8), (cx - 4.8, r.hip_y + 4.2),
                     (cx - 6.0, r.hip_y + 2.6)])
    else:
        w = r.hip_w
        kilt = Poly([(cx - w - 0.6, r.waist_y + 0.6), (cx + w + 0.6, r.waist_y + 0.6), (cx + w + 1.8, r.hip_y + 2.6),
                     (cx + w - 1.4, r.hip_y + 4.2), (cx + 4.2, r.hip_y + 2.6), (cx + 2.2, r.hip_y + 4.4), (cx, r.hip_y + 2.8),
                     (cx - 2.2, r.hip_y + 4.4), (cx - 4.2, r.hip_y + 2.6), (cx - w + 1.4, r.hip_y + 4.2), (cx - w - 1.8, r.hip_y + 2.6)])
    cel(draw, kilt, BER_FUR, sh=(0.8, 0.6))
    rig_belt(r, draw, (84, 60, 44), buckle=(206, 206, 214))
    if d:
        # the hide down his back, the tail swinging at its hem
        def loc(pts):
            return [(hx + d * u, y) for (u, y) in pts]

        tip = loc([(-15.4 - sway * 1.6, r.hip_y + 7.0 - max(0.0, sway - 1.0) * 2.4)])[0]
        cel(draw, Limb(loc([(-8.6, r.hip_y - 0.8), (-12.6 - sway * 0.8, r.hip_y + 2.8)]) + [tip], [1.8, 2.9, 1.0]), BER_WOLF, sh=(0.6, 0.5),
            regions=[(Ell(tip[0], tip[1], 3.4, 3.0), BER_WOLF_DK)])
        hide = Poly(loc([(-3.2, hy + 6.0), (-3.4, r.sh_y + 2.0), (-4.6, r.hip_y - 2.4), (-4.0 - sway * 0.3, r.hip_y + 1.8),
                         (-5.8, r.hip_y - 0.2), (-7.2 - sway * 0.6, r.hip_y + 2.4), (-9.0, r.hip_y + 0.2), (-10.6 - sway, r.hip_y + 1.6),
                         (-11.6, r.waist_y - 0.6), (-12.6, r.sh_y + 1.0), (-(rx + 2.4), hy + 6.2), (-(rx + 1.8), hy + 2.0), (-6.0, hy + 2.0)]))
        stripe = Limb(loc([(-(rx + 2.6), hy + 1.0), (-13.0, r.sh_y + 1.0), (-12.0, r.waist_y - 0.6), (-11.0 - sway, r.hip_y + 2.0)]),
                      [2.4, 2.2, 2.0, 1.8])
        cel(draw, hide, BER_WOLF, sh=(1.0, 0.8), regions=[(stripe, BER_WOLF_DK)])
    for side in _sides(r):
        arm(side)
    if r.front:
        # the pelt's forepaws, over his shoulders and onto his chest
        for s in (-1, 1):
            paw = Limb([(cx + s * (r.sh_w - 0.8), r.sh_y - 2.2), (cx + s * 5.0, r.sh_y + 1.2), (cx + s * 3.6, r.sh_y + 4.4)], [2.1, 1.9, 2.2])
            cel(draw, paw, BER_WOLF, sh=(0.6, 0.5), regions=[(Ell(cx + s * 3.5, r.sh_y + 5.4, 3.0, 2.2), BER_WOLF_LT)])
    head_skull(r, draw, SKIN_TAN, ears=False)
    if not r.back:
        # he grins standing, bares his teeth as he winds up and roars as the blow lands
        head_face(r, draw, SKIN_TAN, iris=(90, 140, 220), mood="sharp", mouth="open" if p.strike else "grin", brows=False)
        e1, e2, ey, _, _ = face_anchor(r)
        for ex, s in (((e1, -1), (e2, 1)) if not d else ((e1, d),)):
            for k in (3.6, 5.2):
                stroke(draw, [(ex - s * 0.6, ey + k), (ex + s * 2.8, ey + k - 0.3)], 1.0, BER_PAINT)
    rig_hair(r, draw, BER_HAIR, BER_HAIR_STYLE if d else BER_HAIR_FRONT, hat=True, skin=SKIN_TAN)
    if r.back:
        _ber_pelt_back(r, draw, sway)
    elif d:
        _ber_hood_side(r, draw)
    else:
        _ber_hood_front(r, draw)
    if not r.back:
        cut()
    # twin hand axes, over everything: the near one alone in profile
    for side in _sides(r):
        axe(side)


# ===================================================================
# CRUSADER (45) -- great helm with a cross visor, red cross, kite shield
# ===================================================================

from sprite_base import bez as _cru_bez  # this block's own: the file's import list is shared

# Steel a clear step under the white of his surcoat and shield. It was nearly
# their white, and the snow's: a pale lump with red crosses on it, and a helm
# that only its line held on the Snowglobe.
CRU_STEEL = (160, 172, 198)
CRU_RED = (206, 44, 52)
CRU_WHITE = (244, 244, 248)
CRU_SLIT = (40, 38, 54)
CRU_WOOD = (150, 104, 70)
CRU_GOLD = (242, 198, 86)       # his trim: the helm's cross, the pauldrons' rims, the sword's hilt
CRU_BLADE = (228, 234, 246)
CRU_ARC = (255, 238, 160)       # the blade's cut through the air: the game's holy gold
CRU_ARC_RIM = (226, 146, 34)


def _cru_plume(draw, x, y, s, lift=0.0, back=0.0):
    """The red plume from its socket at (x, y) on the lid of the helm: up, and
    leaning over toward `s`. `back` lengthens it (in profile it streams behind
    him); `lift` is its tip riding the stride. One fluffy mass, fullest past
    its middle and round at its end, so that it is a feather and not a horn."""
    top = (x + s * (2.6 + back * 0.45), y - 7.4)
    tip = (x + s * (6.6 + back * 1.3), y - 5.2 + back * 0.45 + lift)
    path = _cru_bez((x, y + 0.8), (x + s * 0.2, y - 6.0), top, 4) + \
        _cru_bez(top, (x + s * (5.6 + back * 1.2), y - 8.8 + lift * 0.5), tip, 5)[1:]
    n = len(path) - 1
    parts = []
    for i, (px, py) in enumerate(path):
        t = i / float(n)
        rad = 1.8 + 1.2 * math.sin(math.pi * 0.5 * min(1.0, t / 0.55)) if t <= 0.55 else 3.0 - 1.5 * ((t - 0.55) / 0.45) ** 1.5
        parts.append(Ell(px, py, rad, rad * 0.92))
    blob(draw, parts, CRU_RED, sh=(0.7, 0.9))


def _cru_helm(r, draw):
    """The great helm: a flat-topped pot, its lid a lighter plane, a darker
    rim round its foot. In front the cross cut in it (eye slit and breathing
    slit), turned with his head in profile; behind, the strap the two halves
    are riveted along, which is not a cross: his back is not his face."""
    hx, hy, rx, ry, d = r.hx, r.head_cy, r.head_rx, r.head_ry, r.d
    top, foot, w = hy - ry + 0.2, hy + ry - 1.4, rx + 0.4
    helm = Poly([(hx - w, top + 4.4), (hx - rx * 0.6, top), (hx + rx * 0.6, top), (hx + w, top + 4.4),
                 (hx + w - 0.2, foot - 1.4), (hx + w - 1.5, foot), (hx - w + 1.5, foot), (hx - w + 0.2, foot - 1.4)])
    lid = Poly([(hx - w - 1, top - 1), (hx + w + 1, top - 1), (hx + w + 1, top + 2.9), (hx - w - 1, top + 2.9)])
    rim = Poly([(hx - w - 1, foot - 2.3), (hx + w + 1, foot - 2.3), (hx + w + 1, foot + 1), (hx - w - 1, foot + 1)])
    regions = [(lid, lit(CRU_STEEL, 0.7)), (rim, shade(CRU_STEEL, 0.9))]
    if r.back:
        regions.append((Poly([(hx - 1.4, top + 2.9), (hx + 1.4, top + 2.9), (hx + 1.4, foot - 2.3), (hx - 1.4, foot - 2.3)]),
                        shade(CRU_STEEL, 0.9)))
    cel(draw, helm, CRU_STEEL, sh=(1.8, 1.2), hi=(1.0, 1.0), regions=regions)
    line = ink(CRU_STEEL)
    clipped(draw, helm, lambda l: [stroke(l, [(hx - w, y), (hx + w, y)], 0.55, line) for y in (top + 2.9, foot - 2.3)])
    if r.back:
        for k in (-1, 1):
            stroke(draw, [(hx + k * 1.4, top + 3.2), (hx + k * 1.4, foot - 2.6)], 0.55, line)
        # the gilt band of the cross runs on round the back of the helm
        stroke(draw, [(hx - w + 2.2, hy + 0.6), (hx + w - 2.2, hy + 0.6)], 2.2, CRU_GOLD)
        return
    # The cross. Head-on it is centred; in profile its upright is near the
    # front edge and the eye slit runs back from that edge along his near side.
    vx, ey = hx + d * 7.0, hy + 0.6
    x0, x1 = (vx - (rx - 2.0), vx + (rx - 2.0)) if not d else (hx - d * 2.8, hx + d * (rx - 0.8))
    # the cross is a reinforce of gilt brass riveted over the slits
    band = [(x0 - d * 0.4, ey), (x1 - d * 0.6, ey)] if d else [(x0 + 0.6, ey), (x1 - 0.6, ey)]
    clipped(draw, helm, lambda l: [stroke(l, band, 3.3, CRU_GOLD), stroke(l, [(vx, top + 4.6), (vx, foot - 2.0)], 3.1, CRU_GOLD)])
    for u in ((-5.0, -2.6, 2.6, 5.0) if not d else (-d * 5.0, -d * 2.6, d * 2.4)):
        stroke(draw, [(vx + u, hy + 3.6), (vx + u, hy + 6.0)], 0.9, shade(CRU_STEEL, 2.0))
    stroke(draw, [(x0, ey), (x1, ey)], 1.5, CRU_SLIT)
    stroke(draw, [(vx, hy - 4.4), (vx, hy + 6.6)], 1.4, CRU_SLIT)
    for ex in ((vx - 3.6, vx + 3.6) if not d else (vx - d * 3.8, vx + d * 2.4)):
        Ell(ex, ey, 0.7, 0.5).draw(draw, fill=(255, 255, 255))


def _cru_sword(draw, at, ang, length, flip=1.0, glint=None, lit_up=False):
    """The knight's sword gripped at `at`, pointing along `ang`: a broad pale blade on a wide
    gold cross. `glint` (0 to 1) puts a twinkle that far up it; `lit_up` washes it in light, in
    the blow."""
    blade(draw, at[0], at[1], ang, length=length, width=2.1, color=CRU_BLADE, hilt=CRU_GOLD, guard=4.2, flip=flip)
    a = math.radians(ang)
    if lit_up:
        tip = (at[0] + math.cos(a) * (length + 2.2), at[1] + math.sin(a) * (length + 2.2))
        shine(draw, Limb([(at[0] + math.cos(a) * 2.0, at[1] + math.sin(a) * 2.0), tip], [1.9, 0.3]), (255, 250, 214), 0.5)
    if glint is not None:
        u = 2.0 + (length - 2.0) * glint
        sparkle(draw, at[0] + math.cos(a) * u, at[1] + math.sin(a) * u, 2.6, (255, 255, 255))


def _cru_knees(r, draw):
    """A paler cop on each knee: legs of plate, not two grey tubes."""
    for side in ((-1, 1) if not r.d else (-r.d, r.d)):
        (hx0, hy0), (fx, fy) = r.hip(side), r.foot(side)
        near = r.near(side)
        kx, ky = hx0 + (fx - hx0) * 0.44, hy0 + (fy - hy0) * 0.44
        cel(draw, Ell(kx + r.d * 0.5, ky, 2.3, 1.7), lit(CRU_STEEL, 0.8) if near else shade(CRU_STEEL, 0.5), sh=(0.4, 0.5), lw=0.7)


def draw_crusader(draw, ox, oy, direction, frame):
    r = rig(ox, oy, direction, frame, build=1.2, main=0)                 # he places his own arms
    p, d, cx = r.pose, r.d, r.cx
    sy, b = r.sh_y, r.breath
    # head-on and from behind the sword is in one hand and the shield on the other arm; in
    # profile the shield is on his near arm, its face to the camera, and the sword in his far hand
    sw = _hold_side(r) if not d else -d
    sh = -sw
    red_cross = lambda dr, x, y: cross(dr, x, y, 2.8, CRU_RED)
    glint = (None, 0.3, 0.7)[p.t] if p.idle else None

    # Where the sword hand is and how the blade lies, and where the shield is (x, y, half-width,
    # height), by pose. To strike he raises the sword behind the shield ("ready"), then punches
    # the shield forward and cuts down past it ("strike"): a shield warrior's blow.
    length, arc, pushed = 14.0, None, False
    if d:
        if p.ready:
            hand, ang = (cx + d * 12.2, sy + 2.2), -90 + d * 30
            shield = (cx - d * 0.2, sy + 6.8, 5.6, 13.4)
        elif p.strike:
            hand, ang, length = (cx + d * 9.8, sy + 3.2), (32 if d > 0 else 148), 13.0
            shield = (cx + d * 5.0, sy + 6.8, 6.2, 14.4)
            arc = (cx + d * 4.5, sy + 3.0, 16.5) + ((298, 390) if d > 0 else (242, 150))
        else:
            hand, ang = (cx + d * (9.6 + r.ph * 0.6), sy + 6.8 - abs(r.ph) * 0.4 - b * 0.5), -90 + d * (58 + r.ph * 3 - b * 5)
            shield = (cx + d * (1.6 - r.ph * 0.5), sy + 7.6 + abs(r.ph) * 0.4, 5.6, 13.4)
    elif p.ready:
        hand, ang = (cx + sw * (r.sh_w + 5.4), sy - 4.6), -90 + sw * 12
        shield = (cx + sh * (r.sh_w + 3.0), r.hip_y - 6.4, 5.6, 12.6)
    elif p.strike:
        hand, ang = (cx + sw * (r.sh_w + 2.0), sy + 3.6), 90 - sw * 52
        arc = (cx + sw * 6.0, sy + 2.0, 16.0) + ((-78, 40) if sw > 0 else (258, 140))
        pushed = True
        shield = (cx + sh * 4.6, r.waist_y - 1.6, 5.4, 12.6) if r.back else (cx + sh * 2.4, r.waist_y - 0.2, 6.8, 15.0)
    else:
        hand, ang = hand_at(r, sw, 0.0, 0.0, 1.4), -90 + sw * (26 + b * 4)
        h2 = hand_at(r, sh)
        shield = (h2[0] + sh * 1.6, h2[1] - 3.4, 5.6, 12.6)

    def shield_face():
        kite_shield(draw, shield[0], shield[1], shield[2], shield[3], CRU_WHITE, rim=CRU_STEEL, emblem=red_cross)

    def shield_arm():
        rig_arm_to(r, draw, sh, shield[0] - (d or sh) * 0.8, shield[1] + 0.6, CRU_STEEL, CRU_STEEL)

    def sword_arm():
        return rig_arm_to(r, draw, sw, hand[0], hand[1], CRU_STEEL, hand=False, stretch=1.45)

    def cut():
        if arc:
            slash(draw, arc[0], arc[1], arc[2], arc[3], arc[4], CRU_ARC, width=4.6, rim=CRU_ARC_RIM)

    def sword(at):
        _cru_sword(draw, at, ang, length, flip=(d or sw), glint=glint, lit_up=p.strike)
        cel(draw, Ell(at[0], at[1], 2.4, 2.4), CRU_STEEL if r.near(sw) else shade(CRU_STEEL, 0.5), sh=(0.6, 0.6))

    rig_cape(r, draw, CRU_RED, layer="under", length=r.base_y - 4.2)
    if d:
        cut()                                           # ahead of him, under the blade
        at = arm_to(r, sw, hand[0], hand[1], stretch=1.45)[3]
        _cru_sword(draw, at, ang, length, flip=d, glint=glint, lit_up=p.strike)
        sword_arm()
        cel(draw, Ell(at[0], at[1], 2.4, 2.4), shade(CRU_STEEL, 0.5), sh=(0.6, 0.6))
    elif r.back and pushed:
        cut()                                           # the blow and the shield are beyond him
        kite_shield(draw, shield[0], shield[1], shield[2], shield[3], CRU_WOOD, rim=CRU_STEEL)
        shield_arm()
    rig_legs(r, draw, CRU_STEEL, shade(CRU_STEEL, 1.0), width=1.08)
    _cru_knees(r, draw)
    rig_torso(r, draw, CRU_STEEL)
    # white surcoat with the red cross
    swy = r.wind * 0.5
    if d:
        ln = r.lean * 0.8
        sur = Poly([(cx - d * 2.6 + ln, sy - 1.6), (cx + d * 3.8 + ln, sy - 1.2), (cx + d * 4.8 - d * swy, r.hip_y + 3.6),
                    (cx - d * 3.6 - d * swy, r.hip_y + 3.6)])
    else:
        sur = Poly([(cx - 4.4, sy - 1.8), (cx + 4.4, sy - 1.8), (cx + 5.2 + swy, r.hip_y + 3.8), (cx - 5.2 + swy, r.hip_y + 3.8)])
    cel(draw, sur, CRU_WHITE, sh=(0.8, 0.6))
    cross(draw, cx + d * 1.6, sy + 2.6, 2.4, CRU_RED)
    rig_belt(r, draw, (100, 70, 50), buckle=CRU_GOLD)
    if d:
        shield_arm()
    elif not r.back:
        shield_arm()
        at = sword_arm()
    else:
        at = sword_arm()
    for side in _sides(r):
        pauldron(r, draw, side, CRU_STEEL, trim=CRU_GOLD, size=1.12, out=1.2 if not d else None, drop=0.9 if not d else None)
    if d:
        shield_face()
    head_skull(r, draw, CRU_STEEL, ears=False)
    _cru_helm(r, draw)
    # the plume: it falls to his left head-on (so to the other side of the picture from
    # behind) and streams back in profile; it rides the stride, lifts with his breath and is
    # thrown by the blow
    px, py = r.hx, r.head_cy - r.head_ry + 0.4
    lift = [0.0, 1.0, 0.0, -0.8][frame] if p.kind == "walk" else (b * 1.5 if p.idle else (-1.0 if p.ready else 1.8))
    if d:
        _cru_plume(draw, px - d * 2.0, py, -d, lift=lift, back=4.2 + (1.6 if p.strike else 0.0))
    else:
        _cru_plume(draw, px, py, 1 if r.back else -1, lift=lift)
    rig_cape(r, draw, CRU_RED, layer="over", length=r.base_y - 4.2)
    if d:
        return
    if r.back:
        # the order's cross on his cape, white on red: the Paladin's back is blue on white
        cross(draw, cx + r.wind * 0.6, sy + 5.4, 3.8, CRU_WHITE)
        sword(at)
        if not pushed:
            # the shield from behind: its boards, and his arm through the straps
            kite_shield(draw, shield[0], shield[1], shield[2], shield[3], CRU_WOOD, rim=CRU_STEEL)
            shield_arm()
        return
    cut()
    sword(at)
    shield_face()


# ===================================================================
# DRUID (46) -- antlers from a leaf circlet, moss cloak, living staff
# ===================================================================

from sprite_base import bez as _dru_bez  # this block's own: the file's import list is shared

DRU_CLOAK = (92, 138, 72)
DRU_ROBE = (62, 106, 72)        # moss green (it was brown, as her hair and her staff were: three browns, one shape)
DRU_HAIR = (184, 96, 54)        # russet
DRU_LEAF = (132, 180, 88)       # the mantle's leaves, the circlet's and the staff's: the brightest green on her
DRU_BARK = (136, 94, 60)
DRU_BELT = (128, 88, 56)
DRU_THORN = (158, 112, 62)      # her thorn, as the game flies it: a woody spike, its point wet green
DRU_THORN_TIP = (176, 228, 116)
DRU_WAKE = (226, 250, 190)      # the air parted behind it, on a rim that holds on snow and on grass
DRU_WAKE_RIM = (70, 130, 70)
DRU_ANTLER = (226, 204, 164)
DRU_GEM = (130, 255, 150)
# Long locks either side of her face head-on. In profile the kit's long hair
# is a slab deeper than her body, so there it is cut at the nape, and from the
# side and from behind it is gathered into one braid down her back.
DRU_HAIR_FRONT = dict(HAIR_STYLES["long"], back=9.5)
DRU_HAIR_SIDE = dict(HAIR_STYLES["long"], back=9.5, side=6.0)


def _dru_leaf(draw, x, y, ang, length, width, color):
    """A pointed leaf from its stem at (x, y), lined thinly enough to stay
    green: the kit's leaf, at this size, is nearly all ink."""
    w = width * 0.5
    upper = _dru_bez((0.0, 0.0), (length * 0.4, -w * 1.7), (length, 0.0), 6)
    lower = _dru_bez((length, 0.0), (length * 0.4, w * 1.7), (0.0, 0.0), 6)
    cel(draw, Poly(xform(upper + lower[1:-1], x, y, ang)), color, sh=None, lw=0.6,
        regions=[(Poly(xform(lower, x, y, ang)), shade(color, 0.8))])


def _dru_antler(draw, bx, by, s, far=False):
    """One antler rooted at (bx, by): a beam curving out to `s` and back in, a
    brow tine inside it and two tines outside. One mass, lined in a mid brown
    so that the bone colour survives (a dark line each side left none)."""
    col = DRU_ANTLER if not far else shade(DRU_ANTLER, 1.4)
    parts = [Limb([(bx, by + 0.6), (bx + s * 3.2, by - 4.2), (bx + s * 5.0, by - 8.6), (bx + s * 4.0, by - 12.6)], [1.5, 1.3, 1.1, 0.5]),
             Limb([(bx + s * 1.2, by - 1.6), (bx - s * 0.6, by - 5.8)], [1.0, 0.5]),
             Limb([(bx + s * 5.0, by - 8.6), (bx + s * 8.2, by - 11.2)], [0.9, 0.5])]
    if not far:
        parts.append(Limb([(bx + s * 3.2, by - 4.2), (bx + s * 7.0, by - 6.4)], [1.0, 0.5]))
    blob(draw, parts, col, sh=(0.5, 0.5), lw=0.6, line_color=shade(col, 2.6))


def _dru_braid(draw, x0, y0, x1, y1):
    """Her hair gathered into one thick braid: a single mass, bound near its
    end with a ring of antler bone."""
    n = 6
    parts = []
    for i in range(n):
        t = i / float(n - 1)
        parts.append(Ell(x0 + (x1 - x0) * t + (0.7 if i % 2 else -0.7), y0 + (y1 - y0) * t, 3.3 - 0.9 * t, 2.3))
    parts.append(Poly([(x1 - 2.0, y1 + 1.0), (x1 + 2.0, y1 + 1.0), (x1 + 0.4, y1 + 5.0)]))
    blob(draw, parts, DRU_HAIR, sh=(0.9, 0.7), lw=0.8)
    cel(draw, RRect(x1 - 1.7, y1 + 0.6, x1 + 2.5, y1 + 2.4, 0.8), DRU_ANTLER, sh=None, lw=0.6)


def _dru_staff(draw, foot, top, pulse=0.0, far=False):
    """The living staff from `foot` to `top`: gnarled, a vine bound round it and a leaf in bud
    half way up, curling at its head round a seed of green light with two leaves under the curl.
    `pulse` (0 and up) swells the seed's light."""
    dx, dy = top[0] - foot[0], top[1] - foot[1]
    ln = math.hypot(dx, dy)
    ux, uy = dx / ln, dy / ln
    wood = DRU_BARK if not far else shade(DRU_BARK, 0.5)
    leafc = DRU_LEAF if not far else shade(DRU_LEAF, 0.5)
    cel(draw, Limb([foot, (foot[0] + dx * 0.5 + uy * 0.7, foot[1] + dy * 0.5 - ux * 0.7), top], [1.5, 1.35, 1.1]), wood, sh=(0.5, 0.0))
    ang = math.degrees(math.atan2(uy, ux))
    for q in (0.3, 0.44, 0.74):                               # the vine's turns round it
        mx, my = foot[0] + dx * q, foot[1] + dy * q
        stroke(draw, xform([(-1.5, -1.5), (1.5, 1.5)], mx, my, ang), 1.0, leafc)
    _dru_leaf(draw, foot[0] + dx * 0.58, foot[1] + dy * 0.58, ang + 58, 4.0, 2.8, leafc)
    c = (top[0] + ux * 3.5, top[1] + uy * 3.5)
    glow(draw, c[0], c[1], 6.0 + pulse * 1.7, DRU_GEM, 0.7 + pulse * 0.2)
    a0 = math.degrees(math.atan2(-uy, -ux))
    cel(draw, Limb(arc_pts(c[0], c[1], 3.9, 3.9, a0 - 30, a0 + 290, 12), [1.2] * 11 + [0.9, 0.5]), wood, sh=None)
    for k in (-1, 1):
        _dru_leaf(draw, top[0] - ux * 2.4, top[1] - uy * 2.4, ang + k * (64 - pulse * 8), 5.0, 3.2, leafc)
    cel(draw, Ell(c[0], c[1], 2.4 + pulse * 0.3, 2.4 + pulse * 0.3), DRU_GEM, sh=None, lw=0.6)
    Ell(c[0] - 0.6, c[1] - 0.7, 0.9 + pulse * 0.25, 0.9 + pulse * 0.25).draw(draw, fill=(255, 255, 255))
    return c


def _dru_thorn(draw, x, y, ang, k=1.0, flying=False):
    """Her thorn, its butt at (x, y) and its point along `ang`: a woody spike with a barb either
    side, a leaf at its tail and its point wet green, as the game flies it. `flying` adds the air
    parted behind it and the leaves shaken loose."""
    def at(pts):
        return xform(pts, x, y, ang, k)

    if flying:
        for (v, a0, a1, w) in ((0.0, -7.0, -1.0, 1.0), (-2.4, -4.6, 0.6, 0.6), (2.4, -4.6, 0.6, 0.6)):
            stroke(draw, at([(a0, v), (a1, v)]), w + 0.9, DRU_WAKE_RIM)
            stroke(draw, at([(a0, v), (a1, v)]), w, DRU_WAKE)
        for (u, v, a) in ((-5.4, -3.6, 40.0), (-8.6, 2.8, -30.0)):
            m = at([(u, v)])[0]
            _dru_leaf(draw, m[0], m[1], ang + a, 3.2 * k, 2.2 * k, DRU_LEAF)
    _dru_leaf(draw, x, y, ang + 150, 4.6 * k, 3.0 * k, DRU_LEAF)
    body = [(0.0, -1.9), (2.0, -1.9), (3.2, -4.4), (4.8, -1.7), (7.0, -1.4), (11.0, 0.0), (7.0, 1.4), (5.8, 1.6), (4.6, 4.2), (3.0, 1.9),
            (0.0, 1.9)]
    cel(draw, Poly(at(body)), DRU_THORN, sh=None, lw=0.7,
        regions=[(Poly(at([(6.6, -1.8), (11.4, 0.0), (6.6, 1.8)])), DRU_THORN_TIP),
                 (Poly(at([(0.0, 0.0), (7.0, 0.0), (7.0, 2.0), (0.0, 2.0)])), shade(DRU_THORN, 0.8))])


def _dru_arm(r, draw, side, hand):
    """An arm from its shoulder to a hand placed for it (on the staff, or thrown out to cast),
    drawn as the rig draws its own, in the robe's sleeve."""
    sx, sy = r.shoulder(side)
    bend = (side if not r.d else -r.d * 0.4) * 0.7
    ex, ey = (sx + hand[0]) / 2.0 + bend, (sy + hand[1]) / 2.0 + 0.9
    cel(draw, Limb([(sx, sy), (ex, ey), (hand[0], hand[1] - 0.6)], [2.2, 2.0, 1.8]), DRU_ROBE if r.near(side) else shade(DRU_ROBE, 0.6),
        sh=(0.8, 0.4))


def _dru_cloak_back(r, draw, sway):
    """The moss cloak from behind, its hem cut in leaf points."""
    cx, w, b = r.cx, r.sh_w, r.base_y - 3.4
    pts = [(cx - w + 0.6, r.sh_y - 2.8), (cx + w - 0.6, r.sh_y - 2.8), (cx + w + 2.6 + sway, b - 2.6), (cx + w - 0.4 + sway, b + 0.4),
           (cx + 3.2 + sway, b - 2.0), (cx + sway, b + 1.4), (cx - 3.2 + sway, b - 2.0), (cx - w + 0.4 + sway, b + 0.4),
           (cx - w - 2.6 + sway, b - 2.6)]
    vein = Poly([(cx - 0.8, r.sh_y), (cx + 0.8, r.sh_y), (cx + 1.3 + sway, b + 1.4), (cx - 1.3 + sway, b + 1.4)])
    cel(draw, Poly(pts), DRU_CLOAK, sh=(1.8, 0.0), regions=[(vein, shade(DRU_CLOAK, 0.8))])


def draw_druid(draw, ox, oy, direction, frame):
    r = rig(ox, oy, direction, frame, head=0.95, main=0)                 # she places her own arms
    p, d, cx = r.pose, r.d, r.cx
    hx, hy, ry, sy = r.hx, r.head_cy, r.head_ry, r.sh_y
    hs = _hold_side(r)
    ss = hs if not d else -d                # the staff's hand: the far one in profile
    f = -ss                                 # the free hand, which throws
    sway = r.wind * 0.9
    pulse = (0.0, 0.5, 1.0)[p.t] if p.idle else (1.5 if p.acting else 0.0)

    # The staff: planted out to her side head-on and from behind; in profile ahead of her on
    # her far side and leaning forward, where one held upright up her middle stood its head on
    # her face. It is lifted as she gathers a blow and tipped after it as she throws.
    foot_y = r.base_y - 1.0
    if d:
        foot = (cx + d * (7.4 + r.ph * 1.0), foot_y)
        top = (cx + d * 16.4, hy - 9.5)
        hand_y = r.hip_y - 4.6
        if p.ready:
            foot, top = (cx + d * 8.6, foot_y - 1.8), (cx + d * 16.0, hy - 10.6)
    else:
        h0 = hand_at(r, hs, 0.0, 1.5, 4.6)
        foot = (h0[0] - hs * 0.8, foot_y)
        top = (h0[0] + hs * 2.4, hy - 7.0)
        hand_y = h0[1]
        if p.ready:
            foot, top = (foot[0], foot_y - 1.8), (top[0] - hs * 0.6, top[1] - 1.4)
        elif p.strike:
            top = (top[0] + hs * 1.8, top[1] + 3.6)
    q = (foot[1] - hand_y) / (foot[1] - top[1])
    hand = (foot[0] + (top[0] - foot[0]) * q, hand_y)

    # The free hand: hanging; raised (drawn back low, in profile) with a thorn growing over it;
    # thrown out after the thorn, which is a little way along its aim (up beside her head, from
    # behind: the one place a blow made away from us shows).
    free, thorn = None, None
    if p.ready:
        if d:
            free = (cx - d * 6.6, r.hip_y - 4.6)
            thorn = ((free[0] - d * 0.8, free[1] - 2.2), -90 - d * 28, 0.85, False)
        else:
            free = (cx + f * (r.sh_w + 5.6), sy - 1.2)
            thorn = ((free[0], free[1] - 2.4), -90 + f * 8, 0.85, False)
    elif p.strike:
        if d:
            free = (cx + d * 10.2, sy + 4.2)
            thorn = ((cx + d * 13.0, sy + 3.8), (0.0 if d > 0 else 180.0), 1.0, True)
        elif r.back:
            free = (hx + f * (r.head_rx + 4.2), sy - 3.0)
            thorn = ((free[0] + f * 0.4, free[1] - 3.8), -90.0, 0.92, True)
        else:
            free = (cx + f * (r.sh_w + 6.2), r.hip_y - 3.4)
            thorn = ((free[0] + f * 1.2, free[1] + 3.8), 90.0 - f * 10.0, 0.95, True)

    def free_arm():
        if free is None:
            rig_arms(r, draw, DRU_ROBE, SKIN, sides=(f,), hands=False)
            return hand_at(r, f)
        return rig_arm_to(r, draw, f, free[0], free[1], DRU_ROBE, hand=False, stretch=1.45)

    def cast(at):
        """The free hand, and what it holds or has thrown."""
        if thorn and not thorn[3]:
            glow(draw, thorn[0][0], thorn[0][1] - 1.0, 6.4, DRU_GEM, 1.0)
        elif thorn:                                           # the green flash it leaves her hand in
            burst(draw, at[0], at[1], 5.6, DRU_GEM, points=5, rot=thorn[1], rim=DRU_WAKE_RIM, fat=1.5)
        cel(draw, Ell(at[0], at[1], 2.2, 2.2), SKIN, sh=(0.6, 0.6))
        if thorn:
            _dru_thorn(draw, thorn[0][0], thorn[0][1], thorn[1], thorn[2], flying=thorn[3])

    rig_cape(r, draw, DRU_CLOAK, layer="under")
    if d:
        _dru_staff(draw, foot, top, pulse)                    # on her far side, ahead of her
        _dru_arm(r, draw, ss, hand)
        cel(draw, Ell(hand[0], hand[1], 2.2, 2.2), shade(SKIN, 0.5), sh=(0.6, 0.6))
    rig_legs(r, draw, shade(DRU_ROBE, 1.0), (96, 70, 50))
    rig_robe(r, draw, DRU_ROBE, trim=DRU_LEAF, flare=3.0)
    rig_belt(r, draw, DRU_BELT, buckle=DRU_GEM)
    at = free_arm()
    if not d:
        _dru_arm(r, draw, ss, hand)
    # the cloak's mantle over her shoulders, its edge cut in leaf points
    w = r.sh_w
    if d:
        ln = r.lean * 0.8
        cel(draw, Poly([(cx - d * 3.8 + ln, sy - 2.4), (cx + d * 3.4 + ln, sy - 2.2), (cx + d * 4.8 + ln, sy + 1.6),
                        (cx + d * 3.2 + ln, sy + 4.8), (cx + d * 1.4 + ln, sy + 3.0), (cx - d * 0.2 + ln, sy + 5.8),
                        (cx - d * 2.2 + ln, sy + 3.4), (cx - d * 4.2 + ln, sy + 5.2), (cx - d * 5.2 + ln, sy + 1.0)]), DRU_LEAF, sh=(0.8, 0.6))
    elif not r.back:
        right = [(w + 1.4, sy - 1.8), (w + 3.4, sy + 4.4), (w + 0.8, sy + 3.2), (w - 0.8, sy + 6.0), (3.6, sy + 3.4), (2.2, sy + 5.2)]
        cel(draw, Poly([(cx + u, y) for (u, y) in right] + [(cx, sy + 2.0)] + [(cx - u, y) for (u, y) in right[::-1]]),
            DRU_LEAF, sh=(0.8, 0.6))
    if d:
        _dru_braid(draw, hx - d * 10.2, hy + 5.0, hx - d * (10.0 + sway), sy + 9.5)
    rig_head(r, draw, SKIN, hair=DRU_HAIR, style=DRU_HAIR_SIDE if d else DRU_HAIR_FRONT, eye_color=(80, 150, 80),
             expression="open" if p.strike else ("set" if p.ready else "smile"), mood="sharp" if p.acting else "calm")
    # antlers: a pair, the far one a step ahead of the near one in profile
    by = hy - ry + 1.6
    if d:
        _dru_antler(draw, hx + d * 3.4, by + 0.6, -d, far=True)
        _dru_antler(draw, hx - d * 1.4, by, -d)
    else:
        for s in (-1, 1):
            _dru_antler(draw, hx + s * 4.6, by, s)
    # leaf circlet, over their roots
    for i, u in enumerate((-7.0, -3.4, 0.0, 3.4, 7.0) if not d else (-d * 3.4, d * 0.4, d * 4.2)):
        _dru_leaf(draw, hx + u, hy - ry + 3.8 - (abs(u) < 1) * 0.6, -90 + u * 8, 4.4, 3.0, DRU_LEAF if i % 2 == 0 else DRU_CLOAK)
    if r.back:
        _dru_cloak_back(r, draw, sway)
        _dru_braid(draw, cx, hy + 6.5, cx + sway * 1.2, sy + 9.5)
    if not d:
        _dru_staff(draw, foot, top, pulse)
        cel(draw, Ell(hand[0], hand[1], 2.2, 2.2), SKIN, sh=(0.6, 0.6))
    cast(at)


# ===================================================================
# BARD (47) -- plumed beret, a doublet with slashed sleeves, an oversized
# lute he is always playing, a lyre on the back of his cape; his notes
# are the game's own, gold on a ribbon of stave
# ===================================================================

from sprite_base import bez as _bard_bez, rot_pts as _bard_rot  # this block's own: the file's import list is shared

BARD_PURPLE = (150, 70, 180)
BARD_RED = (220, 60, 70)
BARD_HAIR = (230, 170, 80)
BARD_LUTE = (196, 130, 70)
# The lute's soundboard is pale spruce inside a rim of the bowl's wood, so that
# its round face reads against the purple doublet; its neck is dark and
# fretted (two white strings down a dark neck were a drawn sword at game size).
BARD_TOP = (246, 212, 140)
BARD_NECK = (122, 78, 54)
BARD_PLUME = (255, 236, 120)


def _bard_lute(draw, x, y, ang, flip=1.0, body=True):
    """The lute, its bowl centred on (x, y) and its neck along `ang`: a pear
    of a body, a fretted neck, and the pegbox bent back from its end (to the
    `flip` side), which is what makes it a lute and not a banjo. Without
    `body` only the neck is drawn (from behind the bowl is in front of him,
    and a sliver of it showed under the corner of his cape)."""
    def at(pts):
        return xform(pts, x, y, ang, 1.0, flip)
    nut = 15.0
    cel(draw, Limb(at([(nut - 0.4, 0.3), (nut + 2.0, 5.4)]), [1.5, 1.1], cap0=True), shade(BARD_LUTE, 1.3), sh=None)
    for u, v in ((nut + 0.5, 2.1), (nut + 1.4, 4.1)):
        px, py = at([(u, v)])[0]
        Ell(px, py, 0.45, 0.45).draw(draw, fill=GOLD)
    cel(draw, Limb(at([(5.4, 0.0), (nut, 0.0)]), [1.35, 1.1]), BARD_NECK, sh=None)
    for u in (9.0, 11.0, 13.0):
        stroke(draw, at([(u, -0.75), (u, 0.75)]), 0.5, GOLD)
    if not body:
        return
    rx, ry = 7.0, 6.2
    bowl = [(-0.9 + rx * math.cos(math.radians(a)), ry * math.sin(math.radians(a))) for a in range(50, 311, 10)]
    body = Poly(at(bowl + [(7.8, -1.4), (7.8, 1.4)]))
    c = at([(-0.4, 0.0)])[0]
    cel(draw, body, BARD_LUTE, sh=(1.0, 1.0))
    cel(draw, body.scaled(0.8, c[0], c[1]), BARD_TOP, sh=None, line=False)
    for v in (-0.55, 0.55):
        stroke(draw, at([(-4.0, v), (6.2, v * 0.8)]), 0.35, mix(BARD_TOP, BARD_NECK, 0.45))
    rose = at([(1.2, 0.0)])[0]
    Ell(rose[0], rose[1], 1.9, 1.9).draw(draw, fill=shade(BARD_NECK, 1.2))
    Poly(at([(-4.8, -2.2), (-3.7, -2.2), (-3.7, 2.2), (-4.8, 2.2)])).draw(draw, fill=BARD_NECK)


def _bard_arm(draw, sh, el, wr, far=False):
    """An arm bent at the elbow, from its shoulder to a wrist on the lute (the
    rig's arms hang to the hip): the sleeve as one mass, and its gold cuff."""
    col = BARD_PURPLE if not far else shade(BARD_PURPLE, 0.6)
    blob(draw, [Limb([sh, el], [2.2, 2.0], cap0=True), Limb([el, wr], [2.0, 1.8])], col, sh=(0.8, 0.4))
    cel(draw, Ell(wr[0], wr[1], 1.9, 1.4), GOLD if not far else shade(GOLD, 0.6), sh=None, lw=0.6)


def _bard_hand(draw, h, far=False):
    cel(draw, Ell(h[0], h[1], 2.2, 2.2), SKIN if not far else shade(SKIN, 0.5), sh=(0.6, 0.6))


def _bard_plume(draw, base, c1, peak, c2, tip):
    """The ostrich plume pinned to the band at `base`: up to `peak`, then
    arching over and drooping to `tip` (`c1` and `c2` pull the two curves).
    One soft mass, fullest at the top of its arch, with a brooch on its quill:
    the Ranger's cap in this file has the straight blade of a feather."""
    path = _bard_bez(base, c1, peak, 5) + _bard_bez(peak, c2, tip, 6)[1:]
    n = len(path) - 1
    wd = []
    for i in range(n + 1):
        t = i / float(n)
        wd.append(0.7 + 2.2 * math.sin(math.pi * 0.5 * min(1.0, t / 0.55)) if t <= 0.55 else 2.9 - 1.5 * ((t - 0.55) / 0.45) ** 1.6)
    cel(draw, Limb(path, wd, cap0=True), BARD_PLUME, sh=(0.7, 0.9), lw=0.7)
    stroke(draw, path[:9], 0.45, shade(BARD_PLUME, 1.6))
    cel(draw, Ell(base[0], base[1], 1.4, 1.4), GOLD, sh=None, lw=0.6)
    Ell(base[0] - 0.4, base[1] - 0.4, 0.45, 0.45).draw(draw, fill=(255, 255, 255))


def _bard_beret(r, draw, s):
    """The beret: its band round his head at the hairline, and over it a soft
    puff wider than the head that slouches down toward `s` (his right side
    head-on, the back of his head in profile). It was a flat red plate."""
    hx, top, rx = r.hx, r.head_cy - r.head_ry, r.head_rx
    if r.d:
        mc, mrx, lobe = (hx + s * 1.6, top - 0.4), rx + 1.2, Ell(hx + s * 10.2, top + 3.2, 5.6, 4.6)
        band = ((hx - s * 10.8, top + 3.8), (hx + s * 0.5, top + 6.6), (hx + s * 11.6, top + 6.8))
    else:
        mc, mrx, lobe = (hx + s * 0.8, top - 0.6), rx + 2.2, Ell(hx + s * 10.6, top + 3.2, 6.0, 4.8)
        band = ((hx - s * 11.0, top + 3.4), (hx + s * 0.5, top + 6.6), (hx + s * 12.0, top + 6.6))
    cel(draw, Limb(_bard_bez(band[0], band[1], band[2], 8), 1.15, cap0=True), shade(BARD_RED, 1.3), sh=None)
    main = Poly(_bard_rot(Ell(mc[0], mc[1], mrx, 5.6).pts, mc[0], mc[1], s * 7.0))
    blob(draw, [main, lobe], BARD_RED, sh=(1.2, 1.0))


BARD_SONG = (255, 214, 92)      # a note in the air: the game's gold quaver, on its violet ink
BARD_SONG_INK = (84, 36, 120)
BARD_STAVE = (196, 150, 252)    # the ribbon of stave the game flies it on: lilac, rimmed in violet
BARD_STAVE_RIM = (104, 58, 160)
BARD_HOSE = (90, 70, 110)
BARD_BOOT = (110, 70, 50)
BARD_CUFF = (184, 132, 88)
BARD_SLASH = (255, 226, 132)    # the pale gold in his sleeves' slashes


def _bard_quaver(draw, x, y, k=1.0, s=1.0):
    """One quaver in the air, its head on (x, y) and `k` its size, the stem and its flag on the
    `s` side: gold on violet ink, as the game flies his notes, and big enough to be a note at
    game size. (There were two purple specks stuck on the edge of his hat that changed places
    every frame, and then one purple note that never moved.)"""
    def parts(g):
        sx, top = x + s * 1.5 * k, y - 6.4 * k
        return (Poly(_bard_rot(Ell(x, y, 1.95 * k + g, 1.5 * k + g).pts, x, y, -22.0 * s)),
                Limb([(sx, y - 0.2 * k), (sx, top)], [0.5 * k + g, 0.5 * k + g]),
                Limb(_bard_bez((sx, top + 0.3 * k), (sx + s * 3.6 * k, top + 1.4 * k), (sx + s * 2.9 * k, top + 4.2 * k), 5),
                     [w * k + g for w in (0.8, 0.8, 0.7, 0.55, 0.4, 0.25)]))
    for shp in parts(0.85):
        shp.draw(draw, fill=BARD_SONG_INK)
    for shp in parts(0.0):
        shp.draw(draw, fill=BARD_SONG)
    Ell(x - 0.5 * k, y - 0.4 * k, 0.55 * k, 0.4 * k).draw(draw, fill=(255, 250, 222))


def _bard_song(draw, x, y, ang, length, k=1.0, s=1.0, wave=1.8):
    """What his strike sends, as the game then flies it: a gold quaver, its head on (x, y),
    flying along `ang` at the head of a rippling ribbon of stave that streams `length` back the
    way it came. The ribbon is a band with a square end and a slow wave, a line of the stave down
    it (tapered to a point and wriggling, it was a tendril hanging off the note)."""
    a = math.radians(ang + 180.0)
    ca, sa = math.cos(a), math.sin(a)
    pts, wd = [], []
    for i in range(9):
        t = i / 8.0
        off = math.sin(t * math.pi * 1.25) * wave * (0.3 + 0.7 * t)
        pts.append((x + ca * length * t - sa * off, y + sa * length * t + ca * off))
        wd.append((1.9 - 0.4 * t) * k)
    layer = draw.sub()
    Limb(pts, [w + 0.6 for w in wd], cap=False).draw(layer, fill=BARD_STAVE_RIM + (225,))
    Limb(pts[:-1] + [(pts[-1][0] - ca * 0.6, pts[-1][1] - sa * 0.6)], wd, cap=False).draw(layer, fill=BARD_STAVE + (245,))
    stroke(layer, pts[1:-1], 0.55, BARD_STAVE_RIM + (225,))
    draw.merge(layer)
    _bard_quaver(draw, x, y, 1.2 * k, s)


def _bard_puff(r, draw, side):
    """A puffed shoulder, slashed to show pale gold: his doublet's own pauldron."""
    sx, sy = r.shoulder(side)
    near = r.near(side)
    if r.d:
        c, rx, ry = (sx - r.d * 0.8, sy + 1.7), 3.3, 3.0
    else:
        c, rx, ry = (sx + side * 2.0, sy + 1.2), 3.9, 3.2
    col = BARD_PURPLE if near else shade(BARD_PURPLE, 0.6)
    gold = BARD_SLASH if near else shade(BARD_SLASH, 0.6)
    cuts = [(Limb([(c[0] + u, c[1] - ry + 0.9), (c[0] + u * 1.3, c[1] + ry - 0.7)], [0.5, 0.75]), gold) for u in (-1.2, 1.1)]
    cel(draw, Ell(c[0], c[1], rx, ry), col, sh=(0.8, 0.7), regions=cuts, lw=0.9)


def _bard_lyre(draw, x, y, k=1.0):
    """A lyre in gold, the device on the back of his cape: two arms curving up from a foot, a
    yoke across them, and its strings."""
    arms = []
    for s in (-1, 1):
        arms.append(Limb(_bard_bez((x + s * 1.0 * k, y + 3.0 * k), (x + s * 4.9 * k, y + 1.2 * k), (x + s * 2.7 * k, y - 3.4 * k), 6),
                         [0.75 * k] * 7))
    blob(draw, arms + [Ell(x, y + 3.1 * k, 2.0 * k, 1.2 * k), Limb([(x - 3.3 * k, y - 2.5 * k), (x + 3.3 * k, y - 2.5 * k)],
                                                                 [0.6 * k, 0.6 * k])], GOLD, sh=None, lw=0.5)
    for u in (-0.9, 0.0, 0.9):
        stroke(draw, [(x + u * k, y - 2.0 * k), (x + u * 0.8 * k, y + 2.2 * k)], 0.4, BARD_SLASH)


def draw_bard(draw, ox, oy, direction, frame):
    """He fights with music, and is never still (see sprite_base, "Poses"). Standing he plays:
    the strumming hand drifts down the strings and back, his other hand shifts on the neck, the
    lute lifts with his breath, the plume stirs, and notes swell beside his head (behind it in
    profile: never across his face). To attack he throws the strumming hand up, the neck raised
    ("ready"), then drives it down through the strings as he swings the lute round at his
    target and belts the note out ("strike"): the gold quaver on its ribbon of stave that the
    game then flies."""
    r = rig(ox, oy, direction, frame, main=0)        # he places his own arms: both are on the lute
    p, d = r.pose, r.d
    cx, sy, wy, b = r.cx, r.sh_y, r.waist_y, r.breath
    walking = p.kind == "walk"
    # His left is the right of the picture head-on and its left from behind:
    # the lute's neck, the hand that frets it and the plume are on his left,
    # the beret slouches to his right. In profile the neck points ahead.
    m = -1 if r.back else 1
    k = d if d else m
    # the lute: where its bowl is, and how far its neck is tipped from upright
    if d:
        lx, ly, tilt = ((cx + d * 1.4, wy + 1.4, 44.0) if p.ready else (cx - d * 0.5, wy + 1.2, 84.0) if p.strike
                        else (cx + d * 2.4, wy + 2.0 - b * 0.4, 52.0 - b * 3.0))
    else:
        lx, ly, tilt = ((cx - m * 1.6, wy + 1.2, 42.0) if p.ready else (cx - m * 1.0, wy + 2.4, 70.0) if p.strike
                        else (cx - m * 1.6, wy + 1.8 - b * 0.4, 57.0 - b * 3.0))
    ang = -90 + k * tilt
    at = lambda u, v: xform([(u, v)], lx, ly, ang, 1.0, k)[0]
    strum = [0.0, 1.2, 0.0, -1.0][frame] if walking else p.t * 1.0
    fret = at(9.6 - (0.0 if walking else p.t * 0.7), 0.2)
    ss = d if d else -m                              # the side his strumming arm is on
    if d:
        f_sh, f_el = r.shoulder(-d), (cx + d * 4.4 + r.lean, sy + 5.8)
        s_sh, s_el = r.shoulder(d), (cx - d * 1.6 + r.lean * 0.5, wy + 0.8)
    else:
        f_sh, f_el = r.shoulder(m), (cx + m * 9.4, sy + 6.4)
        s_sh, s_el = r.shoulder(-m), (cx - m * 8.8, wy - 0.6)
    f_wr = (fret[0] + (f_el[0] - fret[0]) * 0.3, fret[1] + (f_el[1] - fret[1]) * 0.3)
    if p.ready:
        # the strumming hand thrown up for the chord: out past his jaw, behind his shoulder in profile
        up = (cx - d * 8.2, sy - 0.8) if d else (cx - m * (r.sh_w + 6.8), sy - 3.8)
        s_sh, s_el, s_wr, pluck = arm_to(r, ss, up[0], up[1])
    else:
        pluck = at(-2.2, 6.6) if p.strike else at(-1.9, 0.9 + strum)      # struck: right through the strings
        s_wr = (pluck[0] + (s_el[0] - pluck[0]) * 0.22, pluck[1] + (s_el[1] - pluck[1]) * 0.22)
    hx, hy, top = r.hx, r.head_cy, r.head_cy - r.head_ry

    rig_cape(r, draw, BARD_RED, layer="under", length=r.hip_y + 2.0)
    if r.back:
        if p.strike:
            # the note is sent up the screen, beyond him: it shows where it clears his head
            _bard_song(draw, hx + 18.6, sy - 9.0, -78.0, 13.0, 0.9)
        # from behind the lute is on the far side of him: its neck and pegbox
        # stand out past his shoulder, his elbows out either side
        _bard_lute(draw, lx, ly, ang, k, body=False)
        _bard_hand(draw, fret)
        _bard_arm(draw, f_sh, f_el, f_wr)
        _bard_arm(draw, s_sh, s_el, s_wr)
        if p.ready:
            _bard_hand(draw, pluck)
    elif d:
        _bard_arm(draw, f_sh, f_el, f_wr, far=True)
    for side in ((-d, d) if d else (-1, 1)):
        rig_legs(r, draw, BARD_HOSE, BARD_BOOT, sides=(side,))
        fx, fy = r.foot(side)                        # his boots' turned-down tops
        cel(draw, Ell(fx + d * 0.3, fy - 2.7, 3.0, 1.4), BARD_CUFF if r.near(side) else shade(BARD_CUFF, 0.6), sh=(0.0, 0.5), lw=0.7)
    rig_torso(r, draw, BARD_PURPLE)
    if not r.back:
        stroke(draw, [(cx - 5.0 + d, sy - 1.4), (cx + d * 2.0, wy - 1.0), (cx + 5.0 + d, sy - 1.4)], 1.0, GOLD)
    rig_belt(r, draw, (90, 60, 60), buckle=GOLD)
    if not r.back:
        # the lute across his front: one hand up on the neck, the other
        # strumming over the rose (they sat level either side of it: a tray)
        if not d:
            _bard_arm(draw, f_sh, f_el, f_wr)
        if d and p.strike:
            # the song, down the lute and off its head at whoever he faces (under the neck, which it ripples behind)
            _bard_song(draw, cx + d * 21.6, ly - 1.4, 0.0 if d > 0 else 180.0, 19.0, 0.9, -d, wave=2.3)
        _bard_lute(draw, lx, ly, ang, k)
        _bard_hand(draw, fret, far=bool(d))
        _bard_arm(draw, s_sh, s_el, s_wr)
        _bard_hand(draw, pluck)
    for side in ((d,) if d else (-1, 1)):
        _bard_puff(r, draw, side)
    rig_head(r, draw, SKIN, hair=BARD_HAIR, style="swept", eye_color=(110, 80, 160), hat=True,
             mood="sharp" if p.strike else "bright",
             expression="open" if p.strike or (p.idle and p.t == 2) else ("grin" if frame % 2 else "smile"))
    sway, lag = r.wind * 1.0, ((0.8 if frame % 2 else 0.0) if walking else b * 0.6)
    _bard_beret(r, draw, -k)
    if d:
        # in profile it springs from the band behind his ear and trails out
        # behind his head (arched over the beret it was a yellow stripe on it)
        back = abs(sway) * 0.8
        _bard_plume(draw, (hx - d * 2.0, top + 5.4), (hx - d * 4.0, top - 6.0), (hx - d * 10.5, top - 8.4),
                    (hx - d * (18.5 + back), top - 10.0 + lag * 0.5), (hx - d * (20.5 + back), top - 0.5 + lag))
    else:
        bx, by = hx + k * 9.2, top + 3.6
        _bard_plume(draw, (bx, by), (bx + k * 0.2, by - 9.2), (bx + k * 4.6, by - 11.2),
                    (bx + k * 10.4 + sway * 0.6, by - 12.6), (bx + k * 11.0 + sway, by - 5.6 + lag))
    rig_cape(r, draw, BARD_RED, layer="over", length=r.hip_y + 2.0)
    if r.back:
        # the short cape from behind: a gold hem, and his device on it, a lyre
        w, bottom, cs = r.sh_w, r.hip_y + 2.0, r.wind * 1.2
        t = 1.0 - 1.7 / (bottom - (sy - 2.8))
        cel(draw, Poly([(cx - w + 0.6 + (cs - 2.8) * t, bottom - 1.7), (cx + w - 0.6 + (cs + 2.8) * t, bottom - 1.7),
                        (cx + w + 2.2 + cs, bottom), (cx - w - 2.2 + cs, bottom)]), GOLD, sh=None, lw=0.6)
        _bard_lyre(draw, cx + cs * 0.4, sy + 5.6, 0.95)
    if p.strike:
        if r.front:
            # at the camera: the note big and low, out to the side his hand has swept from
            _bard_song(draw, cx - m * 14.6, wy + 9.4, 90.0 + m * 58.0, 9.5, 1.05)
        return
    if p.ready:
        return
    # notes in the air while he plays: by his ear head-on, left behind him in profile, one that
    # lifts with his breath and a smaller one over it that comes and goes
    t = 0 if walking else p.t
    if d:
        # (their flags fly back, away from his hair, and the big one is under its hem)
        _bard_quaver(draw, hx - d * 18.0, hy + 9.0 - t * 1.0, 1.0, -d)
        if t:
            _bard_quaver(draw, hx - d * 21.6, hy - 4.2 - t * 0.7, 0.45 + 0.1 * t, -d)
        return
    _bard_quaver(draw, hx - k * 19.6 - 1.2, hy + 5.0 - t * 1.1)
    if t:
        # the small one on his other side, under the plume and over the lute's head
        _bard_quaver(draw, hx + k * 19.0 - 1.0, hy + 3.4 - t * 0.7, 0.55 + 0.12 * t)


# ===================================================================
# MONK (48) -- a martial artist: shaven head and a long queue, saffron
# robe off one shoulder, prayer beads, wrapped fists held up in a stance,
# a red sash with long ends, a straw hat slung on his back
# ===================================================================

from sprite_base import (  # noqa: E402  (this block's own: the file's import list is shared)
    bez as _monk_bez, gout as _monk_gout, pose as _monk_pose, shoe as _monk_shoe,
)

MONK_ROBE = (244, 160, 56)
MONK_RED = (190, 50, 44)
MONK_BEAD = (134, 84, 50)
MONK_WRAP = (248, 238, 214)
# Linen is lined in a warm brown: in the kit's slate ink the fists were cold
# white orbs on a warm figure.
MONK_WRAP_LINE = (156, 118, 86)
MONK_SKIN = (236, 184, 140)     # a touch deeper than the kit's tan (deeper still and the head closes on the robe)
MONK_TROUSER = (112, 72, 62)    # dark under the saffron, so he is not one orange from collar to shoe
MONK_SHOE = (58, 48, 56)
MONK_HAIR = (54, 44, 54)        # his queue, his brows, the shadow of his shaven scalp
MONK_STRAW = (224, 190, 118)    # the travelling hat slung on his back
MONK_STRAW_DK = (170, 126, 70)
MONK_JADE = (112, 204, 156)     # the big bead of his string
MONK_CHI = ((255, 186, 56), (255, 230, 136), (255, 252, 228))   # his chi: the game flies his fist in this gold
MONK_CHI_RIM = (198, 92, 22)


def _monk_limb(r, draw, side, pts, big=1.0, palm=False):
    """A bare arm along `pts` (shoulder, elbow, wrist, hand), bound in linen from below the
    elbow to a big fist: the wraps are his weapon, and a white ball at the end of a bare arm
    was an orb. `palm` opens the hand, fingers up: his guard, held out."""
    s, e, w, h = pts
    near = r.near(side)
    skin = MONK_SKIN if near else shade(MONK_SKIN, 0.6)
    wrap = MONK_WRAP if near else shade(MONK_WRAP, 0.5)
    aw = 2.3 * min(r.build, 1.3)
    cel(draw, Limb([s, e, w], [aw, aw * 0.92, aw * 0.84]), skin, sh=(0.8, 0.4))
    e2 = (e[0] + (w[0] - e[0]) * 0.25, e[1] + (w[1] - e[1]) * 0.25)
    cel(draw, Limb([e2, w], [aw * 0.98, aw * 0.92]), wrap, sh=(0.5, 0.3), line_color=MONK_WRAP_LINE)
    if palm:
        fw = (1.5 if r.d else 2.3) * big
        cel(draw, RRect(h[0] - fw, h[1] - 4.6 * big, h[0] + fw, h[1] + 0.4, min(fw, 1.3)), skin, sh=(0.5, 0.4), lw=0.8)
        cel(draw, Ell(h[0], h[1] + 0.6, fw + 0.5, 2.2 * big), wrap, sh=(0.5, 0.5), line_color=MONK_WRAP_LINE)
        return
    fist = Ell(h[0], h[1] + 0.3, 2.9 * big, 2.7 * big)
    cel(draw, fist, wrap, sh=(0.6, 0.6), line_color=MONK_WRAP_LINE)
    band = mix(wrap, MONK_WRAP_LINE, 0.55)
    clipped(draw, fist, lambda l: [stroke(l, [(h[0] - 3.2 * big, h[1] + v * big - 0.9), (h[0] + 3.2 * big, h[1] + v * big + 0.7)],
                                          0.45 * big, band) for v in (-0.4, 1.4)])


def _monk_legs(r, draw, feet):
    """His legs to where each foot is planted (`feet`: a side's sole, as rig.foot gives it): baggy
    dark trousers gathered at the knee into bound shins, and cloth shoes. They are his own, not
    the rig's, because he stands and strikes in a stance: feet apart, and a lunge."""
    d = r.d
    for side in ((-d, d) if d else (-1, 1)):
        hx0, hy0 = r.hip(side)
        fx, fy = feet[side]
        near = r.near(side)
        tro = MONK_TROUSER if near else shade(MONK_TROUSER, 0.6)
        wrap = MONK_WRAP if near else shade(MONK_WRAP, 0.5)
        ahead = (fx - hx0) * d if d else 0.0
        bend = min(1.8, max(0.0, ahead) * 0.3) * d if d else side * 0.5      # a leading knee bends over its foot
        kx, ky = hx0 + (fx - hx0) * 0.5 + bend, hy0 + (fy - hy0) * 0.5
        w0 = 3.1 * min(r.build, 1.25)
        shin = Limb([(kx, ky + 1.2), (fx, fy - 1.6)], [2.4, 2.1])
        cel(draw, shin, wrap, sh=(0.6, 0.0), line_color=MONK_WRAP_LINE, lw=0.8)
        band = mix(wrap, MONK_WRAP_LINE, 0.55)
        clipped(draw, shin, lambda l: [stroke(l, [(kx - 3.4 + (fx - kx) * t, ky + (fy - ky) * t - 0.5),
                                                  (kx + 3.4 + (fx - kx) * t, ky + (fy - ky) * t + 0.7)], 0.45, band) for t in (0.45, 0.8)])
        cel(draw, Limb([(hx0, hy0), (kx, ky + 0.4)], [w0, w0 * 1.1]), tro, sh=(0.9, 0.0))
        _monk_shoe(r, draw, fx, fy, MONK_SHOE, near)


def _monk_mala(draw, pts, big=None):
    """The prayer beads along `pts`: big ones, one bumpy string, each with its own glint. `big`
    is the index of the guru bead, which is jade and has a red tassel under it."""
    parts = [Ell(x, y, 1.95, 1.95) for i, (x, y) in enumerate(pts) if i != big]
    blob(draw, parts, MONK_BEAD, sh=(0.5, 0.6), lw=0.7)
    for i, (x, y) in enumerate(pts):
        if i != big:
            Ell(x - 0.55, y - 0.6, 0.55, 0.55).draw(draw, fill=lit(MONK_BEAD, 2.4))
    if big is not None:
        x, y = pts[big]
        cel(draw, Limb([(x, y + 1.6), (x, y + 4.4)], [0.8, 1.2]), MONK_RED, sh=None, lw=0.6)
        cel(draw, Ell(x, y, 2.4, 2.4), MONK_JADE, sh=(0.6, 0.6), lw=0.7)
        Ell(x - 0.6, y - 0.7, 0.6, 0.6).draw(draw, fill=(240, 255, 244))


def _monk_hat(r, draw):
    """The straw hat of a man who walks from temple to temple, slung on his back: a ringed
    disc of spokes from behind (ringed, it was an archery target), a shallow cone edge on in
    profile, and out of sight head-on."""
    cx, d, y = r.cx, r.d, r.sh_y
    if r.back:
        c = (cx, y + 6.6)
        cel(draw, Ell(c[0], c[1], 9.6, 8.8), MONK_STRAW, sh=(1.5, 1.3))
        for a in range(0, 360, 30):
            ca, sa = math.cos(math.radians(a + 15)), math.sin(math.radians(a + 15))
            stroke(draw, [(c[0] + ca * 2.2, c[1] + sa * 2.0), (c[0] + ca * 8.4, c[1] + sa * 7.7)], 0.55, MONK_STRAW_DK)
        Ell(c[0], c[1], 8.6, 7.9).draw(draw, fill=None, outline=MONK_STRAW_DK, width=0.6)
        cel(draw, Ell(c[0], c[1], 1.6, 1.5), MONK_STRAW_DK, sh=None, lw=0.6)
    elif d:
        pts = [(cx - d * 3.4, y - 3.4), (cx - d * 6.4, y + 0.2), (cx - d * 10.6, y + 6.0), (cx - d * 6.8, y + 11.8),
               (cx - d * 3.4, y + 14.2)]
        cel(draw, Poly(pts), MONK_STRAW, sh=(0.0, 1.6))
        for v in (-1.2, 3.6, 8.4, 12.4):
            stroke(draw, [(cx - d * 9.6, y + 6.0), (cx - d * 3.8, y + v)], 0.55, MONK_STRAW_DK)


def _monk_sash(r, draw):
    cx, y = r.cx, r.waist_y + 0.4
    hw = 4.8 if r.d else r.hip_w + 0.7
    cel(draw, RRect(cx - hw, y, cx + hw, y + 3.0, 0.8), MONK_RED, sh=(0.0, 0.9))


def _monk_sash_ends(r, draw, m):
    """The sash's knot and its two long ends: at his left hip head-on, behind him in profile.
    Bands with square ends: they hang, stir as he breathes and fly out behind a blow."""
    cx, d, y = r.cx, r.d, r.waist_y + 1.9
    if d:
        kx, out = cx - d * 4.3, -d
        drift, lift = 0.6 + abs(r.wind) * 2.3, abs(r.wind) * 1.5
    else:
        kx, out = cx + m * (r.hip_w - 0.2), m
        drift, lift = 1.0 + r.wind * out * 1.1, abs(r.wind) * 0.5
    for (pts, w) in (([(kx, y), (kx + out * (0.5 + drift * 0.4), y + 3.8 - lift * 0.3), (kx + out * (0.3 + drift * 0.8), y + 7.4 - lift * 0.7)], 1.3),
                     ([(kx, y), (kx + out * (1.5 + drift * 0.5), y + 4.8 - lift * 0.4), (kx + out * (2.0 + drift), y + 9.8 - lift)], 1.5)):
        path = _monk_bez(pts[0], pts[1], pts[2], 6)
        cel(draw, Limb(path, [w] * len(path), cap=False), MONK_RED, sh=(0.6, 0.0), lw=0.8)
    cel(draw, Ell(kx, y, 2.1, 1.9), lit(MONK_RED, 0.5), sh=(0.5, 0.5), lw=0.8)


def _monk_queue(r, draw):
    """His hair: a knot bound in red on his crown, and from it (seen from the side and from
    behind) a long braided queue down his back, tied near its end, that swings as he moves."""
    hx, hy, rx, ry, d = r.hx, r.head_cy, r.head_rx, r.head_ry, r.d
    top = hy - ry
    path = None
    if d:
        bun, blow = (hx - d * 6.4, top + 0.9), abs(r.wind) * 2.2
        path = _monk_bez((bun[0] - d * 1.6, bun[1] + 1.6), (hx - d * (rx + 2.0), top + 4.6), (hx - d * (rx + 1.3 + blow * 0.3), hy + 4.0), 6) + \
            _monk_bez((hx - d * (rx + 1.3 + blow * 0.3), hy + 4.0), (hx - d * (rx + 0.9 + blow), hy + 9.6 - blow * 0.3),
                      (hx - d * (rx + 0.2 + blow * 1.7), hy + 14.6 - blow * 1.3), 5)[1:]
    elif r.back:
        bun = (hx, top + 2.2)
        path = _monk_bez((hx, top + 4.0), (hx + 0.8, hy + 6.0), (hx + r.wind * 0.9, hy + 12.0), 5) + \
            _monk_bez((hx + r.wind * 0.9, hy + 12.0), (hx + r.wind * 1.6, hy + 16.0), (hx + r.wind * 2.4, hy + 19.6), 4)[1:]
    else:
        bun = (hx, top - 0.6)
    if path is not None:
        n = len(path) - 1
        cel(draw, Limb(path, [1.25 - 0.35 * i / float(n) for i in range(n + 1)]), MONK_HAIR, sh=None, lw=0.7)
        for i in range(2, n - 1, 2):           # the plaits, a glint on every other
            Ell(path[i][0] - 0.2, path[i][1] - 0.2, 0.55, 0.45).draw(draw, fill=lit(MONK_HAIR, 2.6))
        (tx, ty), (ux, uy) = path[-1], path[-2]
        cel(draw, Ell(tx + (tx - ux) * 0.5, ty + (ty - uy) * 0.5, 1.4, 1.8), MONK_HAIR, sh=None, lw=0.7)    # the tuft at its end
        cel(draw, Ell(ux + (tx - ux) * 0.5, uy + (ty - uy) * 0.5, 1.4, 1.0), MONK_RED, sh=None, lw=0.6)     # tied in red
    cel(draw, Ell(bun[0], bun[1], 3.5, 3.0), MONK_HAIR, sh=(0.7, 0.8), hi=(0.6, 0.6), hi_tone=lit(MONK_HAIR, 2.0))
    cel(draw, RRect(bun[0] - 2.6, bun[1] + 1.5, bun[0] + 2.6, bun[1] + 3.1, 0.7), MONK_RED, sh=None, lw=0.6)


def _monk_head(r, draw, p):
    """The shaven head: a shadow of stubble back from a hairline, a hard shine on the scalp and
    a full shadow side, so it is a head from behind as well and not a peach disc; heavy black
    brows over eyes that are open (shut and smiling, he was a child)."""
    hx, hy, rx, ry, d = r.hx, r.head_cy, r.head_rx, r.head_ry, r.d
    stub = mix(MONK_SKIN, MONK_HAIR, 0.17)
    if not d:
        for side in (-1, 1):
            cel(draw, Ell(hx + side * (rx - 0.3), hy + 2.2, 1.9, 2.5), MONK_SKIN, sh=(0.5, 0.5))
    skull = Ell(hx, hy, rx, ry)
    cel(draw, skull, MONK_SKIN, sh=(1.7, 1.5), line=False)
    T, B = hy - ry - 2.0, hy + ry + 2.0
    if r.back:
        scalp = Poly([(hx - rx - 2, T), (hx + rx + 2, T), (hx + rx + 2, hy + 5.2)] +
                     _monk_bez((hx + rx + 2, hy + 5.2), (hx, hy + 9.4), (hx - rx - 2, hy + 5.2), 8)[1:])
    elif d:
        scalp = Poly([(hx + d * (rx + 2), T), (hx + d * (rx + 2), hy - 6.4), (hx + d * 2.6, hy - 5.6), (hx - d * 1.6, hy - 2.6),
                      (hx - d * 3.4, hy + 3.4), (hx - d * 5.6, hy + 6.8), (hx - d * (rx + 2), hy + 7.4), (hx - d * (rx + 2), T)])
    else:
        scalp = Poly([(hx - rx - 2, T), (hx + rx + 2, T), (hx + rx + 2, hy - 2.6), (hx + rx - 2.6, hy - 5.8), (hx + 4.4, hy - 6.9),
                      (hx, hy - 6.0), (hx - 4.4, hy - 6.9), (hx - rx + 2.6, hy - 5.8), (hx - rx - 2, hy - 2.6)])
    # the stubble, with the skull's own shadow side
    lay, lit_part, lit_mask, mask = draw.sub(), draw.sub(), draw.sub(), draw.sub()
    scalp.draw(lay, fill=shade(stub))
    scalp.draw(lit_part, fill=stub)
    skull.shift(-1.7, -1.5).draw(lit_mask, fill=(255, 255, 255))
    lay.merge(lit_part, clip=lit_mask)
    skull.draw(mask, fill=(255, 255, 255))
    draw.merge(lay, clip=mask)
    skull.draw(draw, fill=None, outline=ink(MONK_SKIN), width=1.0)
    Poly(arc_pts(hx, hy, rx * 0.8, ry * 0.8, 200, 258, 10) + arc_pts(hx, hy, rx * 0.66, ry * 0.64, 252, 206, 10)).draw(
        draw, fill=lit(stub, 1.3))
    if d:
        # the ear, a C well back from the face (the kit's ring ear sat by his eye as a monocle)
        ex, ey = hx - d * 6.4, hy + 2.4
        cel(draw, Ell(ex, ey, 2.0, 2.8), MONK_SKIN, sh=(0.4, 0.5))
        a0 = 90 if d > 0 else -90
        stroke(draw, arc_pts(ex + d * 0.5, ey + 0.1, 1.0, 1.6, a0, a0 + 180, 6), 0.6, shade(MONK_SKIN, 2.2))
    if r.back:
        return
    head_face(r, draw, MONK_SKIN, iris=(92, 60, 40), mood="sharp", blush=False, brows=False,
              mouth="open" if p.strike else "set")
    e1, e2, ey, _, _ = face_anchor(r)
    tilt = 0.85 if p.acting else 0.45
    if d:
        ms_brow(draw, e1, ey - 4.4, 4.0, MONK_HAIR, tilt, -d, thick=1.5)
        ms_brow(draw, e2, ey - 4.3, 2.6, MONK_HAIR, tilt, d, thick=1.4)
    else:
        for side, ex in ((-1, e1), (1, e2)):
            ms_brow(draw, ex, ey - 4.5, 4.0, MONK_HAIR, tilt, side, thick=1.6)


def draw_monk(draw, ox, oy, direction, frame):
    """A martial artist, and never still (see sprite_base, "Poses"). He stands in a fighting
    stance, feet apart and both wrapped fists up, breathing: the lead fist rides the breath with
    a little chi about it that swells and dims, and his sash's ends and his queue stir. To
    attack he sinks back, the guard hand opened and held out, the other fist drawn back to his
    hip with the chi gathering on it ("ready"), then drives that fist straight out off a long
    lunge, queue and sash flying, a tongue of gold chi off his knuckles ("strike"): the game
    then flies the fist itself, in that gold."""
    p = _monk_pose()
    r = rig(ox, oy, direction, frame, build=1.2, main=0,                 # he places his own arms, and his own legs
            bob=1.4 if p.strike else (0.7 if p.ready else None))         # sunk into the stance, deeper in the lunge
    d, cx, sy, wy, b = r.d, r.cx, r.sh_y, r.waist_y, r.breath
    m = -1 if r.back else 1        # his left is the right of the picture head-on, its left from behind
    ps = d if d else -m            # the side he strikes from: his right, and in profile the near arm
    gs = -ps                       # his guard's
    ground = oy + 54 - 1.3
    sw = r.ph * 0.7 if p.walking else 0.0
    palm = p.ready

    # --- where his feet are planted (the walk is the rig's own) ---
    if p.walking:
        feet = {-1: r.foot(-1), 1: r.foot(1)}
    elif d:
        lead, rear = (7.0, -6.6) if p.strike else ((3.8, -5.0) if p.ready else (4.6, -4.2))
        feet = {gs: (cx + d * lead, ground), ps: (cx + d * rear, ground)}
    else:
        w = 6.0 if p.strike else 5.6
        feet = {-1: (cx - w, ground), 1: (cx + w, ground)}
        if p.strike:               # the foot under his guard leads: a step toward us, or away
            feet[gs] = (cx + gs * w, ground + (1.1 if not r.back else -1.2))

    # --- where his hands are: the guard's, and the striking fist's ---
    if d:
        if p.ready:
            g_at, p_at = (cx + d * 10.2, sy + 1.2), (cx - d * 3.4, wy + 0.8)
        elif p.strike:
            g_at, p_at = (cx - d * 1.0, wy - 0.6), (cx + d * 11.0, sy + 2.4)
        else:
            g_at, p_at = (cx + d * 8.6, sy + 2.6 - b * 0.7 + sw), (cx + d * 3.4, wy - 1.4 - b * 0.3 - sw)
    elif p.ready:
        g_at = (cx + gs * 4.2, sy + 5.4) if not r.back else (cx + gs * (r.sh_w + 3.6), sy + 1.6)
        p_at = (cx + ps * (r.sh_w + 3.4), wy + 2.0)
    elif p.strike:
        p_at = (cx + ps * 2.0, wy + 1.2) if not r.back else (r.hx + ps * (r.head_rx + 3.0), sy - 0.6)
        g_at = (cx + gs * (r.sh_w + 2.6), wy + 1.8)
    else:
        g_at = (cx + gs * (r.sh_w + 2.4), sy + 3.8 - b * 0.7 + sw)
        p_at = (cx + ps * (r.sh_w + 0.6), wy - 0.4 - b * 0.3 - sw)
    g_pts, p_pts = arm_to(r, gs, g_at[0], g_at[1]), arm_to(r, ps, p_at[0], p_at[1])
    g_at, p_at = g_pts[3], p_pts[3]

    def guard():
        if not p.acting:           # a little chi about the lead fist, with his breath
            glow(draw, g_at[0], g_at[1], 4.8 + p.t * 0.9, MONK_CHI[1], 0.5 + p.t * 0.15)
        _monk_limb(r, draw, gs, g_pts, big=1.15, palm=palm)

    def fist(big=1.15):
        if p.ready:                # it gathers on the fist he has drawn back
            glow(draw, p_at[0], p_at[1], 6.2, MONK_CHI[0], 0.9)
        _monk_limb(r, draw, ps, p_pts, big=big)

    def body():
        _monk_legs(r, draw, feet)
        shape = torso_shape(r)
        t = shape.pts[0][1]
        regions = [(Ell(r.hx, t + 0.4, r.head_rx * 0.62, 2.3), shade(MONK_ROBE))]
        if not d:
            # the robe leaves his right shoulder bare, its edge bound in red
            q, w = -m, r.sh_w + 1.0
            a, c = (cx - q * 2.4, t - 1.0), (cx + q * w, sy + 6.6)
            regions += [(Poly([(cx + q * w, t - 1.0), a, c]), MONK_SKIN),
                        (Limb([a, c], [0.7, 0.7]), MONK_RED)]
        cel(draw, shape, MONK_ROBE, sh=(1.5, 0.9), regions=regions)
        rig_robe(r, draw, MONK_ROBE, top=wy + 0.6, hem=r.hip_y + 3.6, flare=2.0, split=True)
        _monk_sash(r, draw)

    def beads():
        if d:
            _monk_mala(draw, _monk_bez((cx - d * 3.6, sy - 1.6), (cx + d * 2.2, sy + 0.4), (cx + d * 4.6, sy + 3.4), 3), big=3)
        elif r.back:
            _monk_mala(draw, [(cx + 6.6 * math.cos(math.radians(a)), sy - 2.4 + 2.8 * math.sin(math.radians(a))) for a in range(8, 173, 27)])
        else:
            _monk_mala(draw, [(cx + 7.0 * math.cos(math.radians(a)), sy - 0.8 + 6.2 * math.sin(math.radians(a))) for a in range(-6, 187, 32)],
                       big=3)

    if r.back:
        # --- from behind: what he does with his hands is beyond him ---
        if p.strike:
            # (a flash past his head, where it can be seen: a tongue of chi standing up there was a torch in his hand)
            burst(draw, p_at[0] + ps * 0.4, p_at[1] - 3.2, 6.6, MONK_CHI[1], points=6, rot=-90.0, core=MONK_CHI[2], rim=MONK_CHI_RIM, fat=1.6)
            fist()
        elif not p.ready:
            guard()
            fist()
        else:
            guard()
        body()
        beads()
        _monk_hat(r, draw)
        _monk_sash_ends(r, draw, m)
        if p.ready:
            fist()                 # drawn back, it comes toward us: low at his hip
        elif p.strike:
            guard()
        _monk_head(r, draw, p)
        _monk_queue(r, draw)
        return
    if d:
        guard()                    # the far arm: his guard, out ahead of him
        _monk_hat(r, draw)
        body()
        _monk_sash_ends(r, draw, m)
        beads()
        fist()
        _monk_head(r, draw, p)
        _monk_queue(r, draw)
        if p.strike:
            _monk_gout(draw, p_at[0] + d * 2.6, p_at[1], 0.0 if d > 0 else 180.0, 8.6, 3.3, MONK_CHI, rim=MONK_CHI_RIM)
        return
    body()
    _monk_sash_ends(r, draw, m)
    beads()
    if p.strike:
        guard()
    else:
        fist()
        guard()
    _monk_head(r, draw, p)
    _monk_queue(r, draw)
    if p.strike:
        # at the camera: the fist is the blow, big and low in front of him, the chi bursting round it
        burst(draw, p_at[0], p_at[1], 9.4, MONK_CHI[1], points=8, rot=22.0, core=MONK_CHI[2], rim=MONK_CHI_RIM, fat=1.6)
        fist(big=1.5)


# ===================================================================
# CLERIC (49) -- a halo, long fair hair, white and gold robes under a
# blue mantle, a tall staff with a star alight in the ring at its head
# ===================================================================

from sprite_base import bez  # noqa: E402  (the kit's curve; not among the file's shared imports)

CLR_ROBE = (246, 246, 252)
CLR_BLUE = (110, 170, 240)
CLR_HAIR = (248, 212, 118)
CLR_HALO = (255, 230, 120)
CLR_WOOD = (176, 120, 70)
CLR_STAR = (255, 250, 206)


def _robe_band(draw, shape, y0, color, line):
    """A hem band wide enough to read as a colour: everything of `shape` (what
    rig_robe returns) below y0, with the robe's outline put back over it. The
    kit's own `trim` is 1.6 units, which comes out as its ink line. (The
    Enchantress, the Warlock and the Inquisitor use it too.)"""
    xs = [p[0] for p in shape.pts]
    ys = [p[1] for p in shape.pts]
    band = Poly([(min(xs) - 2, y0), (max(xs) + 2, y0), (max(xs) + 2, max(ys) + 2), (min(xs) - 2, max(ys) + 2)])
    clipped(draw, shape, lambda l: cel(l, band, color, sh=None))
    shape.draw(draw, fill=None, outline=line, width=1.0)


from sprite_base import comet as _clr_comet  # noqa: E402  (this block's own: the file's import list is shared)

CLR_HOLY = ((255, 198, 60), (255, 234, 146), (255, 255, 236))   # her bolt: the game's star of gold, and its light
CLR_HOLY_RIM = (156, 94, 22)


def _clr_rod(draw, butt, head, ring=3.6, light=0.0, flash=False, far=False):
    """Her staff from its butt to the middle of the gold ring at its head, a star in the ring:
    wherever the two are, so it can be planted, raised or levelled. The star is alight: `light`
    (0 to 2) swells the glow round the ring, and `flash` sets rays of it off behind the ring."""
    (bx, by), (x, y) = butt, head
    ln = math.hypot(x - bx, y - by) or 1.0
    ux, uy = (x - bx) / ln, (y - by) / ln
    neck = (x - ux * (ring + 0.5), y - uy * (ring + 0.5))
    wood, gold = (CLR_WOOD, GOLD) if not far else (shade(CLR_WOOD, 0.5), shade(GOLD, 0.4))
    cel(draw, Limb([butt, neck], [1.1, 1.0]), wood, sh=(0.5, 0.0))
    if flash:
        burst(draw, x, y, ring + 4.4, CLR_HALO, points=8, rot=22.5, core=CLR_STAR, rim=CLR_HOLY_RIM, fat=1.6)
    glow(draw, x, y, ring + 2.2 + light * 0.7, CLR_HALO, 0.6 + light * 0.2)
    cel(draw, Ell(neck[0], neck[1], 1.7, 1.5), gold, sh=None, lw=0.7)
    cel(draw, Ell(x, y, ring + 0.9, ring + 0.9), gold, sh=(0.6, 0.6))
    cel(draw, Ell(x, y, ring - 0.7, ring - 0.7), CLR_BLUE, sh=None, lw=0.6)
    star(draw, x, y, ring - 0.5, CLR_STAR, line=ink(GOLD))
    if light:
        sparkle(draw, x - ring * 0.55, y - ring * 0.6, 1.2 + light * 0.7, (255, 255, 255))


def _clr_bolt(draw, x, y, ang, k=1.0, tail=6.0):
    """Her holy bolt as the game flies it: an eight-pointed star of gold, upright, drawing a
    tail of its light behind it. At (x, y), flying along `ang`."""
    if tail:
        _clr_comet(draw, x, y, ang, tail + 3.0 * k, 2.5 * k, CLR_HOLY, rim=CLR_HOLY_RIM)
    star(draw, x, y, 4.3 * k + 0.8, CLR_HOLY_RIM, points=8, inner=0.52, rot=-90.0)
    star(draw, x, y, 4.3 * k, CLR_HOLY[0], points=8, inner=0.52, rot=-90.0)
    star(draw, x, y, 3.0 * k, CLR_HOLY[1], points=8, inner=0.5, rot=-90.0)
    Ell(x, y, 1.3 * k, 1.3 * k).draw(draw, fill=CLR_HOLY[2])


def _clr_arm(r, draw, side, pts):
    """A bell sleeve, widest at the wrist, and its gold cuff: the hand is drawn apart, over
    whatever it holds."""
    s, e, w, _ = pts
    near = r.near(side)
    cel(draw, Limb([s, e, w], [2.1, 2.4, 3.0]), CLR_ROBE if near else shade(CLR_ROBE, 0.6), sh=(0.8, 0.4))
    cel(draw, Ell(w[0], w[1] + 0.2, 2.9, 1.2), GOLD if near else shade(GOLD, 0.6), sh=None, lw=0.6)


def _clr_mantle(r, draw):
    """A short blue mantle over her shoulders, edged in gold and clasped with a star: one piece
    with the stole down her front (a white robe alone was gone on snow)."""
    cx, d, y, w = r.cx, r.d, r.sh_y, r.sh_w + 2.6
    ln = r.lean * 0.8
    if d:
        pts = [(cx - d * 4.8 + ln, y - 3.0), (cx + d * 3.4 + ln, y - 3.0), (cx + d * 5.8 + ln, y - 0.2), (cx + d * 5.2 + ln, y + 3.0),
               (cx + d * 0.4 + ln, y + 4.8), (cx - d * 5.8 + ln, y + 3.2)]
        edge = pts[3:]
    else:
        pts = [(cx - 3.2, y - 3.0), (cx + 3.2, y - 3.0), (cx + w, y - 0.6), (cx + w + 0.6, y + 2.6), (cx + 4.2, y + 4.6),
               (cx, y + 3.4), (cx - 4.2, y + 4.6), (cx - w - 0.6, y + 2.6), (cx - w, y - 0.6)]
        edge = pts[3:8]
    shape = Poly(pts)
    cel(draw, shape, CLR_BLUE, sh=(1.0, 0.9), regions=[(Limb(edge, [1.7] * len(edge)), GOLD)])
    if r.front:
        star(draw, cx, y + 0.8, 2.3, GOLD, line=ink(GOLD))


def draw_cleric(draw, ox, oy, direction, frame):
    """A priestess of the light, and never still (see sprite_base, "Poses"). Standing, her halo
    rides her breath, the star in her staff's ring swells and dims and a glint turns on it, and
    her hem stirs. Her staff is as tall as the frame, so it is not swung: to attack she lifts it
    upright off the ground, a hand on her heart and her eyes shut, the ring ablaze ("ready"),
    then brings its head down level at her target and the star flies out of the ring
    ("strike"): the game's own holy bolt, a star of gold with a tail of light."""
    r = rig(ox, oy, direction, frame, build=0.96, main=0)       # she places her own arms
    p, d, cx = r.pose, r.d, r.cx
    b, sy, wy = r.breath, r.sh_y, r.waist_y
    hx, hy, ry = r.hx, r.head_cy, r.head_ry
    ss = -d if d else _hold_side(r)       # the staff's hand: her left, and in profile the far one
    fs = -ss                              # her free hand's
    foot_y = r.base_y - 0.8
    ring, free, bolt, hold = (3.2 if d else 3.6), None, None, None
    if d:
        if p.ready:
            # upright on her far side, lifted: its ring up over her brow, ahead of the halo
            grip = (cx + d * 6.4, sy + 6.4)
            butt, head = (cx + d * 5.2, foot_y - 3.4), (cx + d * 10.9, hy - ry - 4.8)
            free = (cx + d * 3.6, sy + 4.2)
        elif p.strike:
            # levelled like a lance, couched under her near arm: its butt low at her back, the ring
            # out ahead at her chest, with room beyond it for what it throws. (The shaft crosses
            # her, in view: passing behind her, the ring in her hand was a hand mirror.)
            butt, head, ring = (cx - d * 9.4, foot_y - 1.6), (cx + d * 11.5, sy + 3.2), 3.4
            t = 0.66
            grip = (cx + d * 1.0, wy + 2.0)
            hold = (butt[0] + (head[0] - butt[0]) * t, butt[1] + (head[1] - butt[1]) * t)
            bolt = (cx + d * 20.4, head[1] - 0.6, 0.0 if d > 0 else 180.0, 0.78, 2.0)
        else:
            # planted ahead of her and leaning away, so the shaft stands clear of her face
            grip = (cx + d * 7.6, r.hip_y - 1.8 - b * 0.4)
            top = hy - 8.8
            butt, head = (grip[0] - d * 0.4 * (foot_y - grip[1]), foot_y), (grip[0] + d * 0.4 * (grip[1] - top), top)
    elif p.ready:
        grip = (cx + ss * 9.0, sy + 5.2)
        butt, head = (cx + ss * 7.8, foot_y - 2.8), (cx + ss * 12.6, hy - 15.2)
        free = (cx - ss * 1.0, sy + 4.8)                        # a hand on her heart
    elif p.strike and r.back:
        # tipped away up the screen: its ring out past her hair, and the star gone on beyond it
        grip, ring = (cx + ss * 10.4, sy + 6.6), 3.2
        butt, head = (grip[0] - ss * 4.4, grip[1] + 5.6), (grip[0] + ss * 7.6, grip[1] - 9.6)
        bolt = (cx + ss * 20.2, sy - 15.0, -90.0 + ss * 6.0, 0.8, 4.0)
    elif p.strike:
        # tipped at us: seen end on, the ring low before her and the star bursting out of it
        butt, head, ring = (cx + ss * 11.4, sy - 0.6), (cx + ss * 4.4, wy + 5.0), 4.0
        grip = (butt[0] + (head[0] - butt[0]) * 0.58, butt[1] + (head[1] - butt[1]) * 0.58)
        free = (cx - ss * 4.6, wy + 1.4)
    else:
        grip = (cx + ss * 9.8, r.hip_y - 1.6 - b * 0.5)
        top = hy - 14.6
        butt, head = (grip[0] - ss * 0.25 * (foot_y - grip[1]), foot_y), (grip[0] + ss * 0.25 * (grip[1] - top), top)
    if r.back:
        free = None                       # (from behind her free arm hangs: what it does is beyond her)
    s_pts = arm_to(r, ss, grip[0], grip[1])
    f_at = hold or free
    f_pts = arm_to(r, fs, f_at[0], f_at[1]) if f_at else arm_pts(r, fs)

    def staff():
        _clr_rod(draw, butt, head, ring, light=(p.t if p.idle else 0.0) + (1.6 if p.acting else 0.0), flash=p.ready or (p.strike and r.front))

    def shot():
        if bolt:
            _clr_bolt(draw, bolt[0], bolt[1], bolt[2], bolt[3], bolt[4])

    rig_hair(r, draw, CLR_HAIR, "long", layer="back")
    if r.back:
        shot()
        staff()                                                 # beside her, and beyond her when it is tipped away
    elif d:
        if not p.strike:
            staff()                                             # on her far side: her robe and her head stand before it
        _clr_arm(r, draw, ss, s_pts)
        if not p.strike:
            rig_hand_at(r, draw, ss, s_pts[3], SKIN)
    rig_legs(r, draw, shade(CLR_ROBE, 1.0), (200, 170, 110))
    robe = rig_robe(r, draw, CLR_ROBE, flare=3.2)
    _robe_band(draw, robe, r.base_y - 5.6, GOLD, ink(CLR_ROBE))
    # the blue stole, down her front and down her back
    sx = cx + d * 1.8
    cel(draw, Poly([(sx - 1.8, sy - 1.6), (sx + 1.8, sy - 1.6), (sx + 2.6 + r.wind * 0.5, r.base_y - 3.2), (sx - 2.6 + r.wind * 0.5, r.base_y - 3.2)]),
        CLR_BLUE, sh=None)
    if not r.back:
        star(draw, sx + r.wind * 0.3, r.hip_y + 3.4, 1.9, GOLD)
    rig_belt(r, draw, CLR_BLUE, buckle=GOLD)
    if d and p.strike:
        staff()                                                 # across her, under the arm that couches it
    if not d:
        _clr_arm(r, draw, ss, s_pts)
    _clr_arm(r, draw, fs, f_pts)
    _clr_mantle(r, draw)
    rig_head(r, draw, SKIN, hair=CLR_HAIR, style="long", eye_color=(90, 150, 220),
             mood="closed" if p.ready else ("sharp" if p.strike else "bright"),
             expression="open" if p.strike else ("set" if p.ready else "smile"))
    if r.back:
        # her hair tied low with a blue bow, and the fall of it under the bow
        by = hy + 11.4
        for k in (-1, 1):
            stroke(draw, [(hx + k * 2.4, by + 2.6), (hx + k * 3.0, by + 6.4)], 0.6, ink(CLR_HAIR))
            cel(draw, Poly([(hx, by), (hx + k * 5.0, by - 2.4), (hx + k * 5.4, by + 2.6)]), CLR_BLUE, sh=(0.0, 0.6), lw=0.7)
        cel(draw, Ell(hx, by, 1.5, 1.5), lit(CLR_BLUE, 0.8), sh=None, lw=0.6)
    # the halo: it rides her breath, and blazes while she prays
    halo_y = hy - ry - 3.6 + [0, -0.6, 0, -0.6][frame] - b * 0.8
    glow(draw, hx - d * 0.6, halo_y, 10.5 if not d else 8.0, CLR_HALO, 1.3 if p.ready else 0.6 + b * 0.2, squash=0.42)
    outer = Ell(hx - d * 0.6, halo_y, 8.0 if not d else 5.6, 2.4)
    inner = Ell(hx - d * 0.6, halo_y, 5.8 if not d else 3.8, 1.2)
    layer = draw.sub()
    cel(layer, outer, CLR_HALO, sh=None, line_color=shade(CLR_HALO, 1.8))
    inner.draw(layer, fill=(0, 0, 0, 0))
    inner.draw(layer, fill=None, outline=shade(CLR_HALO, 1.8), width=0.6)
    draw.merge(layer)
    if r.front:
        staff()
        if p.strike:
            _clr_bolt(draw, head[0], head[1], 90.0, 1.12, 0.0)  # coming at us: the star itself, out of the ring
    if not d:
        rig_hand_at(r, draw, ss, s_pts[3], SKIN)
    rig_hand_at(r, draw, fs, f_pts[3], SKIN)
    if d:
        shot()


# ===================================================================
# ROGUE (50) -- a teal hood worn up, a domino mask and a grin under it,
# a strap of throwing stars, twin daggers (one held point down)
# ===================================================================

# He is dark, and stays dark: black hair, a dark vest and legs. What reads at
# game size is the pale face with the black mask across it, the teal of his
# hood and cloak (in every facing: the hood is up, where it hung down his back
# and left his head a ball of black hair), and the two blades.
ROG_CLOAK = (52, 126, 134)       # (a shade up from where it was: on the space maps' deck the hood was the deck's own teal)
ROG_LINING = (34, 76, 86)
ROG_VEST = (70, 64, 76)
ROG_LEG = (60, 56, 70)
ROG_BOOT = (80, 60, 48)
ROG_HAIR = (56, 50, 64)
ROG_MASK = (32, 30, 40)
ROG_EYE = (90, 200, 190)


ROG_STEEL = (206, 214, 230)
ROG_SILVER = (218, 222, 234)    # his trim: the buckle, the clasp, the hilts, the stars on his strap
ROG_STRAP = (140, 94, 62)
ROG_CAPE = (34, 84, 96)         # the cloak's back, a step under the hood: one teal from peak to hem was one shape
ROG_ARC = (182, 216, 255)       # a blade's cut through the air: the pale blue the game cuts his stars' flight in
ROG_ARC_RIM = (56, 100, 188)
# Under the hood his hair lies close: only its ragged fringe shows, over the mask.
ROG_HAIR_UNDER = dict(HAIR_STYLES["wild"], vol=0.9, spikes=None, side=2.4, back=6.0)


def _rog_hem(cx, w, flare, sway, top, bottom, inset):
    """The cloak seen flat: shoulders to a swallowtail hem."""
    return [(cx - w + inset, top), (cx + w - inset, top), (cx + w + flare + sway, bottom - 0.8),
            (cx + w * 0.5 + 1.2 + sway, bottom + 1.2), (cx + sway * 0.5, bottom - 2.4),
            (cx - w * 0.5 - 1.2 + sway, bottom + 1.2), (cx - w - flare + sway, bottom - 0.8)]


def _rog_cloak(r, draw, layer):
    """A short cloak: its lining behind him head-on, streaming out behind him in profile (a
    little as he breathes, a lot as he runs or lunges), over his back from behind."""
    cx, d = r.cx, r.d
    w = r.sh_w
    sway = r.wind * 1.2
    lift = min(1.3, abs(r.wind))
    bottom = r.hip_y + 4.6
    if layer == "under" and not r.back:
        if d:
            shape = Poly([(cx - d * 0.6, r.sh_y - 2.6), (cx - d * 4.8, r.sh_y - 1.2),
                          (cx - d * (8.8 + lift * 2.6), bottom - lift * 1.6),
                          (cx - d * (6.2 + lift * 1.6), bottom - 1.6 - lift),
                          (cx - d * (4.6 + lift), bottom + 0.8 - lift * 0.6),
                          (cx - d * 1.6, bottom - 1.2), (cx + d * 0.6, r.hip_y - 2.0)])
            cel(draw, shape, ROG_CLOAK, sh=(1.0, 0.6))
        else:
            cel(draw, Poly(_rog_hem(cx, w, 3.4, sway, r.sh_y - 2.8, bottom, 0.4)), ROG_LINING, sh=(1.2, 0.0))
    elif layer == "over" and r.back:
        cel(draw, Poly(_rog_hem(cx, w, 2.8, sway, r.sh_y - 2.8, bottom, 0.6)), ROG_CAPE, sh=(1.8, 0.0))
        # the strap of his throwing stars across it, two of them in their loops
        a, b = (cx - 5.6, r.sh_y - 0.4), (cx + 6.0 + sway * 0.6, bottom - 3.4)
        cel(draw, Limb([a, b], [1.0, 1.0]), ROG_STRAP, sh=None, lw=0.6)
        for t in (0.42, 0.66, 0.9):
            star(draw, a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, 2.2, ROG_SILVER, points=4, inner=0.42, rot=20.0, line=ink(ROG_STEEL))


def _rog_face(r, draw, p):
    """The domino mask, and his eyes in it: the lids are the mask's colour. Standing, his eyes
    slide off to one side and back: he is never not looking for a way out."""
    hx, hy, rx, ry, d = r.hx, r.head_cy, r.head_rx, r.head_ry, r.d
    e1, e2, ey, mx, my = face_anchor(r)
    if d:
        band = Poly([(hx + d * (rx + 1.0), ey - 3.8), (hx - d * 0.6, ey - 3.6), (hx - d * 4.2, ey - 1.5),
                     (hx - d * (rx + 1.0), ey - 1.1), (hx - d * (rx + 1.0), ey + 0.7), (hx - d * 4.2, ey + 0.9),
                     (hx - d * 1.2, ey + 3.0), (hx + d * 4.6, ey + 3.5), (hx + d * (rx + 1.0), ey + 3.0)])
    else:
        band = Poly([(hx - 10.0, ey - 3.9), (hx - 2.2, ey - 4.0), (hx, ey - 3.1), (hx + 2.2, ey - 4.0), (hx + 10.0, ey - 3.9),
                     (hx + 12.6, ey - 1.0), (hx + 9.4, ey + 3.0), (hx + 3.4, ey + 3.6), (hx + 1.3, ey + 1.5), (hx, ey + 0.9),
                     (hx - 1.3, ey + 1.5), (hx - 3.4, ey + 3.6), (hx - 9.4, ey + 3.0), (hx - 12.6, ey - 1.0)])
    clipped(draw, Ell(hx, hy, rx, ry), lambda l: cel(l, band, ROG_MASK, sh=None))
    mouth = "grin" if p.strike else ("set" if p.ready else "smirk")
    if d:
        ms_eye(draw, e2, ey, 3.0, 5.2, ROG_EYE, r.eye_look(), "sharp", None, ROG_MASK, d, ROG_MASK)
        ms_eye(draw, e1, ey, 4.2, 5.6, ROG_EYE, r.eye_look(), "sharp", None, ROG_MASK, -d, ROG_MASK)
        ms_mouth(draw, mx, my, mouth, SKIN, 0.8)
    else:
        look = (0.55 * p.t if p.idle else 0.0, 0.0)
        for side, ex in ((-1, e1), (1, e2)):
            ms_eye(draw, ex, ey, 4.2, 5.6, ROG_EYE, look, "sharp", None, ROG_MASK, side, ROG_MASK)
        ms_mouth(draw, mx, my, mouth, SKIN)


def _rog_arm(r, draw, side, pts):
    """A sleeve along `pts`, a leather bracer on its forearm (the hand goes on apart, over the hilt)."""
    s, e, w, _ = pts
    near = r.near(side)
    aw = 2.2
    cel(draw, Limb([s, e, w], [aw, aw * 0.9, aw * 0.82]), ROG_VEST if near else shade(ROG_VEST, 0.6), sh=(0.8, 0.4))
    mid = ((e[0] + w[0]) / 2.0, (e[1] + w[1]) / 2.0)
    cel(draw, Limb([mid, w], [aw * 0.98, aw * 0.9]), ROG_STRAP if near else shade(ROG_STRAP, 0.6), sh=(0.5, 0.3), lw=0.8)


def _rog_knife(r, draw, side, at, ang, k=1.0, glint=None):
    """A dagger in the fist at `at`, its blade along `ang`: broad for a dagger, a teal grip, and
    a ground edge that catches the light (`glint`, 0 to 1: how far up the blade a twinkle is)."""
    a = math.radians(ang)
    ca, sa = math.cos(a), math.sin(a)
    steel = ROG_STEEL if r.near(side) else shade(ROG_STEEL, 0.8)
    x, y = at[0] + ca * 1.8, at[1] + sa * 1.8
    blade(draw, x, y, ang, length=9.4 * k, width=1.9, guard=2.5, flip=1.0 if ca >= 0 else -1.0, color=steel,
          hilt=ROG_SILVER, grip=ROG_CLOAK)
    if glint is not None:
        u = 1.6 + 7.0 * k * glint
        sparkle(draw, x + ca * u, y + sa * u, 2.4, (255, 255, 255))
    rig_hand_at(r, draw, side, at, SKIN)


def draw_rogue(draw, ox, oy, direction, frame):
    """A cutpurse with his hood up, and never still (see sprite_base, "Poses"). He was the
    Assassin's neighbour with his hood down: a head of black hair, black from behind. Hooded in
    teal, masked, a strap of throwing stars across him, he is told from the ninja by a face that
    shows and grins, and by two daggers where the ninja has one star. Standing, one blade is up
    and the other held point down, turning in his fist; a glint runs up the first, his eyes
    slide off sideways and back, his cloak's hem stirs. To attack he crosses both blades before
    him ("ready") and tears them apart ("strike"): in profile one cuts down across with its
    crescent and the other is thrust in under it, cloak streaming."""
    r = rig(ox, oy, direction, frame, build=0.96, main=0)       # he places his own arms
    p, d, cx = r.pose, r.d, r.cx
    b, sy, wy = r.breath, r.sh_y, r.waist_y
    a = d if d else (-1 if not r.back else 1)     # the blade that leads: his right hand's, the near one in profile
    o = -a
    sw = r.ph * 0.8 if p.walking else 0.0
    glint = (None, 0.3, 0.75)[p.t] if p.idle else None
    k = 1.0
    arcs = []
    if d:
        def fwd(g):
            return g if d > 0 else 180.0 - g
        if p.ready:
            # coiled: the near blade cocked back behind him, the far one out ahead as a guard
            a_at, a_ang = (cx - d * 5.2, wy + 0.6), fwd(-130.0)
            o_at, o_ang = (cx + d * 5.6, wy - 0.4), fwd(-32.0)
        elif p.strike:
            a_at, a_ang = (cx + d * 9.6, sy + 5.0), fwd(24.0)
            o_at, o_ang = (cx + d * 7.6, wy + 2.8), fwd(4.0)
            arcs = [(cx + d * 6.2, sy + 3.4, 15.0) + ((304, 388) if d > 0 else (236, 152))]     # (ahead of his face, not across it)
        else:
            # he prowls like a knife fighter: the far blade up ahead of him as a guard, the near
            # one low at his hip, held point down and back (both out in front, crossing, were a pair of shears)
            a_at, a_ang = (cx + d * 1.6, r.hip_y - 3.6 - b * 0.3 + sw), fwd(112.0 + p.t * 6.0 if p.idle else 112.0)
            o_at, o_ang = (cx + d * 7.4, sy + 5.2 - b * 0.6 - sw), fwd(-40.0 - b * 4.0)
    elif p.ready:
        # crossed before him: each fist at the other hip, the blades up and apart
        a_at, a_ang = (cx + o * 4.5, wy - 0.4), -90.0 + o * 52.0
        o_at, o_ang = (cx + a * 4.5, wy + 0.5), -90.0 + a * 52.0
    elif p.strike:
        # torn apart: both arms flung wide and low, a crescent on either side of him
        a_at, a_ang = (cx + a * (r.sh_w + 5.2), wy + 1.0), 90.0 - a * 62.0
        o_at, o_ang = (cx + o * (r.sh_w + 5.2), wy + 0.2), 90.0 - o * 70.0
        k = 0.86
        arcs = [(cx - 3.0, sy + 2.5, 15.0, 225, 140), (cx + 3.0, sy + 2.5, 15.0, 315, 400)]
    else:
        # carried wide: the leading blade up and out, the other held point down
        a_at, a_ang = (cx + a * (r.sh_w + 3.2), r.hip_y - 2.6 - b * 0.5 - sw), -90.0 + a * (34.0 + p.t * 3.0 if p.idle else 34.0)
        o_at, o_ang = (cx + o * (r.sh_w + 3.0), r.hip_y - 3.2 - b * 0.4 + sw), 90.0 - o * (38.0 - p.t * 6.0 if p.idle else 38.0)
    a_pts, o_pts = arm_to(r, a, a_at[0], a_at[1]), arm_to(r, o, o_at[0], o_at[1])

    def lead():
        _rog_knife(r, draw, a, a_pts[3], a_ang, k, None if d else glint)

    def other():
        _rog_knife(r, draw, o, o_pts[3], o_ang, k, glint if d else None)     # (the glint runs up whichever blade is held up)

    def cut():
        for (x, y, rad, a0, a1) in arcs:
            slash(draw, x, y, rad, a0, a1, ROG_ARC, width=3.8, rim=ROG_ARC_RIM)

    def body():
        rig_legs(r, draw, ROG_LEG, ROG_BOOT)
        rig_torso(r, draw, ROG_VEST)
        if r.front:
            # the strap of his throwing stars, from his left shoulder to his right hip
            s0, s1 = (cx + 5.2, sy - 1.0), (cx - 5.8, wy + 0.4)
            cel(draw, Limb([s0, s1], [1.0, 1.0]), ROG_STRAP, sh=None, lw=0.6)
            star(draw, s0[0] + (s1[0] - s0[0]) * 0.62, s0[1] + (s1[1] - s0[1]) * 0.62, 2.1, ROG_SILVER, points=4, inner=0.42, rot=20.0,
                 line=ink(ROG_STEEL))
        rig_belt(r, draw, shade(LEATHER, 1.6), buckle=ROG_SILVER)
        if not r.back:
            px = cx + (3.6 if not d else d * 1.6)
            cel(draw, RRect(px - 1.7, wy + 2.4, px + 1.7, wy + 5.4, 0.7), LEATHER, sh=(0.4, 0.4))

    def head():
        hx, hy, rx, ry = r.hx, r.head_cy, r.head_rx, r.head_ry
        # no ear in profile: the kit's is a ring, and it lay on the mask's end
        head_skull(r, draw, SKIN, ears=False)
        if not r.back:
            _rog_face(r, draw, p)
            rig_hair(r, draw, ROG_HAIR, ROG_HAIR_UNDER, hat=True, skin=SKIN)
        rig_hood(r, draw, ROG_CLOAK, peak=2.4, lining=ROG_LINING)
        if r.back:
            # its seam, from the peak down to his nape, and the fold either side of it
            top = hy - ry - 3.4
            stroke(draw, [(hx, top + 1.0), (hx + 0.5, hy + 2.0), (hx, hy + 10.5)], 0.7, ink(ROG_CLOAK))
            for s in (-1, 1):
                stroke(draw, [(hx + s * 5.6, hy + 7.0), (hx + s * 3.4, hy + 11.6)], 0.6, ink(ROG_CLOAK))
        else:
            # the clasp at his throat
            bx = cx + d * 3.4
            cel(draw, Ell(bx, sy + 1.6, 1.5, 1.5), ROG_SILVER, sh=(0.4, 0.4), lw=0.6)

    _rog_cloak(r, draw, "under")
    if r.back:
        cut()                                   # the cuts are beyond him, out to either side
        if p.ready:
            _rog_arm(r, draw, a, a_pts)         # crossed before him: the points show past his shoulders
            _rog_arm(r, draw, o, o_pts)
            lead()
            other()
        body()
        if not p.ready:
            _rog_arm(r, draw, a, a_pts)
            _rog_arm(r, draw, o, o_pts)
        _rog_cloak(r, draw, "over")
        head()
        if not p.ready:
            lead()
            other()
        return
    if d:
        _rog_arm(r, draw, o, o_pts)             # the far arm and its blade
        other()
    body()
    if d:
        _rog_arm(r, draw, a, a_pts)
    else:
        _rog_arm(r, draw, o, o_pts)
        _rog_arm(r, draw, a, a_pts)
    head()
    cut()                                       # in front of everything but the blades
    if not d:
        other()
    lead()


# ===================================================================
# BARBARIAN (51) -- horned helmet, braided blond beard, bare chest and a
# red kilt under furs, and one great two-bitted axe he leans on and
# brings down with both hands
# ===================================================================

BAR_IRON = (152, 158, 174)
BAR_HAIR = (242, 202, 110)
BAR_FUR = (126, 86, 58)
BAR_HORN = (240, 230, 206)
BAR_BLADE = (184, 192, 210)
BAR_EDGE = (236, 240, 248)
BAR_KILT = (176, 66, 50)        # a rust-red war kilt under the fur: he was tan and brown from beard to boot
BAR_STRAP = (104, 70, 50)
BAR_LEG = (120, 90, 70)
BAR_BOOT = (100, 72, 52)
BAR_EARTH = (132, 96, 64)       # what his axe throws up where it lands
BAR_ARC = (255, 172, 86)        # the axe's cut through the air: the game's orange, on a rim of ember
BAR_ARC_RIM = (204, 70, 24)


def _bar_horn(draw, x, y, s, near=True, side_on=False):
    """A helmet horn from its iron socket. Head-on it goes out to side `s`
    and turns up; from the side it is on the side of the helm, a crescent
    bellying back (`s`) with its tip come forward again."""
    if side_on:
        path = bez((x, y), (x + s * 5.0, y - 4.2), (x - s * 0.8, y - 12.8), 9)
    else:
        path = bez((x, y), (x + s * 6.6, y + 0.8), (x + s * 6.8, y - 6.6), 6) + \
            bez((x + s * 6.8, y - 6.6), (x + s * 6.9, y - 10.2), (x + s * 5.0, y - 12.6), 4)[1:]
    n = len(path) - 1
    widths = [3.3 * (1.0 - i / float(n)) ** 0.75 + 0.35 for i in range(n + 1)]
    cel(draw, Limb(path, widths), BAR_HORN if near else shade(BAR_HORN, 0.9), sh=(0.8, 0.6))
    cel(draw, Limb(path[:2], [widths[0] + 0.4, widths[1] + 0.4], cap=False), shade(BAR_IRON, 1.3), sh=None)


def _bar_great(draw, x, y, ang, length, k=1.0, glint=None):
    """His great axe, gripped at (x, y): the haft along `ang`, `length` from the grip to its
    head and a quarter as much again behind it, and two broad crescent bits back to back, their
    edges ground bright. One weapon for both hands, where the Berserker has an axe in each.
    `glint` (0 to 1) is how far round one edge a twinkle has run."""
    L = length

    def at(pts, flip=1.0):
        return xform(pts, x, y, ang, 1.0, flip)

    cel(draw, Limb(at([(-L * 0.25 - 1.0, 0.0), (L + 1.4 * k, 0.0)]), [1.4, 1.3]), WOOD, sh=None)
    for u in (1.6, 3.2):                                                    # the grip's binding
        stroke(draw, at([(u, -1.3), (u + 0.5, 1.3)]), 0.6, BAR_STRAP)
    # (each bit a crescent on a narrow neck, its horns swept back: a fan from the haft was a bow tie)
    edge = bez((L - 8.4 * k, 6.0 * k), (L - 2.3 * k, 11.0 * k), (L + 3.8 * k, 6.0 * k), 8)
    body = bez((L - 3.7 * k, 0.5), (L - 3.6 * k, 5.0 * k), (L - 8.4 * k, 6.0 * k), 5) + edge[1:] + \
        bez((L + 3.8 * k, 6.0 * k), (L - 1.0 * k, 5.0 * k), (L - 0.9 * k, 0.5), 5)[1:]
    bevel = edge + bez((L + 2.8 * k, 5.6 * k), (L - 2.3 * k, 8.0 * k), (L - 7.4 * k, 5.6 * k), 8)
    for flip in (1.0, -1.0):
        cel(draw, Poly(at(body, flip)), BAR_BLADE, sh=None, regions=[(Poly(at(bevel, flip)), BAR_EDGE)])
    cel(draw, Poly(at([(L - 4.9 * k, -1.8), (L + 0.2 * k, -1.8), (L + 0.2 * k, 1.8), (L - 4.9 * k, 1.8)])), shade(BAR_IRON, 1.0), sh=None)
    bx, by = at([(-L * 0.25 - 1.0, 0.0)])[0]
    cel(draw, Ell(bx, by, 1.7, 1.7), shade(BAR_IRON, 0.8), sh=None, lw=0.7)
    if glint is not None:
        gx, gy = at([bez((L - 7.4 * k, 6.0 * k), (L - 2.3 * k, 9.8 * k), (L + 2.8 * k, 6.0 * k), 8)[int(round(glint * 8))]])[0]
        sparkle(draw, gx, gy, 2.6, (255, 255, 255))


def _bar_pelt(r, draw):
    """The fur: a mantle over the shoulders head-on, and from the side and
    from behind the whole pelt hanging down his back. It stirs with the rig's wind."""
    cx, d, y = r.cx, r.d, r.sh_y
    sway = r.wind * 0.8
    if r.back:
        parts = [Ell(cx - 6.6, y - 1.2, 5.2, 3.4), Ell(cx, y - 0.6, 5.6, 3.2), Ell(cx + 6.6, y - 1.2, 5.2, 3.4),
                 Poly([(cx - 9.2, y - 1.0), (cx + 9.2, y - 1.0), (cx + 9.6 + sway, y + 10.0), (cx - 9.6 + sway, y + 10.0)])]
        parts += [Ell(cx + u + sway, y + 10.2 + (0.9 if i % 2 else 0.0), 2.7, 2.3) for i, u in enumerate((-7.4, -3.7, 0.0, 3.7, 7.4))]
    elif d:
        parts = [Ell(cx, y - 1.2, 7.0, 3.2),
                 Poly([(cx - d * 0.6, y - 2.6), (cx - d * 6.0, y - 1.6), (cx - d * (7.8 + abs(sway)), y + 6.0),
                       (cx - d * (7.6 + abs(sway) * 1.6), y + 10.6), (cx - d * 3.4, y + 10.2), (cx - d * 2.4, y + 1.0)])]
        parts += [Ell(cx - d * (u + abs(sway) * 1.4), y + 10.8, 2.3, 2.0) for u in (3.6, 6.6)]
    else:
        parts = [Ell(cx - 6.8, y - 1.2, 5.4, 3.5), Ell(cx, y - 0.8, 5.4, 3.0), Ell(cx + 6.8, y - 1.2, 5.4, 3.5)]
    blob(draw, parts, BAR_FUR, sh=(0.8, 1.0))
    if r.back:
        # tufts down the pelt, so it is fur and not a brown board
        for (u, v) in ((-4.6, 3.0), (3.4, 2.2), (-1.0, 5.6), (5.4, 6.4), (-5.6, 7.6), (1.6, 8.6)):
            stroke(draw, [(cx + u + sway * v * 0.1 - 1.3, y + v), (cx + u + sway * v * 0.1, y + v + 1.3), (cx + u + sway * v * 0.1 + 1.3, y + v)], 0.6,
                   shade(BAR_FUR, 1.5))


def _bar_arm(r, draw, side, pts):
    """A bare arm along `pts`, an iron bracer on its forearm (the hand goes on apart)."""
    s, e, w, _ = pts
    near = r.near(side)
    aw = 2.2 * min(r.build, 1.3)
    cel(draw, Limb([s, e, w], [aw, aw * 0.9, aw * 0.82]), SKIN_TAN if near else shade(SKIN_TAN, 0.6), sh=(0.8, 0.4))
    mid = (e[0] + (w[0] - e[0]) * 0.3, e[1] + (w[1] - e[1]) * 0.3)
    cel(draw, Limb([mid, w], [aw * 1.02, aw * 0.94]), BAR_IRON if near else shade(BAR_IRON, 0.6), sh=(0.5, 0.3), hi=(0.4, 0.3) if near else None, lw=0.8)


def _bar_body(r, draw):
    """Legs in fur-topped boots, a bare chest crossed by a strap, and under a broad belt with a
    skull of bone for a buckle a red kilt hemmed in fur."""
    cx, d, wy = r.cx, r.d, r.waist_y
    for side in ((-d, d) if d else (-1, 1)):
        rig_legs(r, draw, BAR_LEG, BAR_BOOT, width=1.1, sides=(side,))
        fx, fy = r.foot(side)
        cel(draw, Ell(fx + d * 0.3, fy - 2.9, 3.4, 1.7), BAR_FUR if r.near(side) else shade(BAR_FUR, 0.6), sh=(0.0, 0.6), lw=0.8)
    shape = torso_shape(r)
    t = shape.pts[0][1]
    regions = [(Ell(r.hx, t + 0.4, r.head_rx * 0.62, 2.3), shade(SKIN_TAN))]
    if not d:
        q = 1 if not r.back else -1
        regions.append((Limb([(cx + q * (r.sh_w - 1.0), t), (cx - q * (r.hip_w - 0.6), wy + 0.6)], [1.3, 1.3]), BAR_STRAP))
    cel(draw, shape, SKIN_TAN, sh=(1.5, 0.9), regions=regions)
    # the kilt
    top, bot, swing = wy + 1.4, r.hip_y + 3.6, r.wind * 0.5
    if d:
        pts = [(cx - d * 4.8, top), (cx + d * 5.0, top), (cx + d * 6.0 - d * swing, bot), (cx - d * 5.8 - d * swing, bot)]
    else:
        w = r.hip_w + 0.2
        pts = [(cx - w, top), (cx + w, top), (cx + w + 1.6 + swing, bot), (cx - w - 1.6 + swing, bot)]
    cel(draw, Poly(pts), BAR_KILT, sh=(1.0, 0.6))
    x0, x1 = min(pts[3][0], pts[2][0]), max(pts[3][0], pts[2][0])
    blob(draw, [Ell(x0 + (x1 - x0) * (i + 0.5) / 5.0, bot + 0.3, (x1 - x0) / 9.0 + 0.5, 1.5) for i in range(5)], BAR_FUR, sh=(0.0, 0.6), lw=0.8)
    rig_belt(r, draw, BAR_STRAP, buckle=BAR_IRON, y=wy + 0.4)
    if not r.back:
        # the buckle: a little skull of bone
        bx, by = cx + d * 3.2, wy + 1.7
        cel(draw, Ell(bx, by - 0.2, 2.2, 2.0), BAR_HORN, sh=(0.5, 0.5), lw=0.7)
        for u in (-0.8, 0.8):
            Ell(bx + u, by - 0.2, 0.55, 0.65).draw(draw, fill=shade(BAR_STRAP, 1.0))


def _bar_head(r, draw, p):
    """The blond beard in its braids, the iron helm with its nasal, and the horns."""
    hx, hy, rx, ry, d = r.hx, r.head_cy, r.head_rx, r.head_ry, r.d
    head_skull(r, draw, SKIN_TAN, ears=False)
    if not r.back:
        head_face(r, draw, SKIN_TAN, iris=(70, 110, 190), mood="sharp", mouth=None, brows=True, brow_color=shade(BAR_HAIR, 1.4),
                  tilt=0.7 if p.acting else 0.0)
        sway = r.wind * 0.5
        if d:
            parts = [Ell(hx + d * 4.4, hy + 9.0, 5.4, 5.4), Ell(hx + d * 1.4, hy + 6.8, 3.8, 3.8)]
            braids = [(hx + d * 4.0, hy + 13.0)]
        else:
            parts = [Ell(hx, hy + 9.0, 7.6, 6.0), Ell(hx - 7.0, hy + 6.4, 3.6, 3.6), Ell(hx + 7.0, hy + 6.4, 3.6, 3.6)]
            braids = [(hx - 2.8, hy + 13.4), (hx + 2.8, hy + 13.4)]
        blob(draw, parts, BAR_HAIR, sh=(1.0, 1.2))
        for (bx, by) in braids:
            ex = bx - (d * abs(sway) if d else -sway)
            cel(draw, Limb([(bx, by - 1.0), (ex, by + 4.0)], [1.5, 1.0]), BAR_HAIR, sh=(0.4, 0.0))
            mx0 = bx + (ex - bx) * 0.56
            cel(draw, RRect(mx0 - 1.4, by + 1.6, mx0 + 1.4, by + 2.8, 0.4), BAR_IRON, sh=None)
        mcx = hx + d * 5.6
        if p.strike:
            # a roar: his mouth open in the beard
            cel(draw, Ell(mcx, hy + 7.6, 2.4 if not d else 1.9, 2.0), (150, 44, 52), sh=None, lw=0.6)
        stroke(draw, [(mcx - 3.6, hy + 6.6), (mcx, hy + 5.8), (mcx + 3.6, hy + 6.6)], 1.3, shade(BAR_HAIR, 1.3))
    # hair that lies close, so the helm covers it
    rig_hair(r, draw, BAR_HAIR, dict(HAIR_STYLES["long"], vol=1.0, side=8.0, back=12.0), hat=True, skin=SKIN_TAN)
    if r.back:
        # two war braids down his back, ringed in iron
        sway = r.wind * 0.7
        for s in (-1, 1):
            x0, y0 = hx + s * 4.2, hy + 10.0
            cel(draw, Limb([(x0, y0), (x0 + s * 0.6 + sway * 0.5, y0 + 5.0), (x0 + s * 0.4 + sway, y0 + 9.4)], [1.6, 1.4, 0.9]), BAR_HAIR, sh=(0.5, 0.0), lw=0.8)
            cel(draw, RRect(x0 + s * 0.5 + sway * 0.7 - 1.6, y0 + 6.2, x0 + s * 0.5 + sway * 0.7 + 1.6, y0 + 7.6, 0.4), BAR_IRON, sh=None, lw=0.6)
    # the horned helmet: an iron dome with a riveted band and a nasal
    kx = hx - d * 0.4
    if d:
        _bar_horn(draw, kx + d * 4.4, hy - 7.0, -d, near=False, side_on=True)
    dome = arc_pts(kx, hy - 1.0, rx + 2.0, ry + 1.8, 182, 358, 26)
    cel(draw, Poly(dome + [(kx + rx + 2.1, hy - 2.0), (kx - rx - 2.1, hy - 2.0)]), BAR_IRON, sh=(1.4, 1.0), hi=(0.8, 0.8))
    cel(draw, RRect(kx - rx - 2.3, hy - 4.6, kx + rx + 2.3, hy - 1.8, 0.8), shade(BAR_IRON, 1.5), sh=None)
    for u in ((-8.0, 0.0, 8.0) if not d else (-7.0, 0.0, 7.0)):
        if r.back or abs(u - d * 3.0) > 2.0:
            Ell(kx + u, hy - 3.2, 0.8, 0.8).draw(draw, fill=lit(BAR_IRON, 1.6))
    if not r.back:
        cel(draw, RRect(hx + d * 3.0 - 1.0, hy - 4.6, hx + d * 3.0 + 1.0, hy + 3.0, 0.6), BAR_IRON, sh=(0.5, 0.0))
    if d:
        _bar_horn(draw, kx - d * 2.0, hy - 5.6, -d, side_on=True)
    else:
        for s in (-1, 1):
            _bar_horn(draw, kx + s * (rx + 1.2), hy - 5.4, s)


def _bar_earth(draw, x, y, k=1.0):
    """Where the axe lands: a flash of its orange along the ground, the earth thrown up in clods."""
    ground = y + 2.6
    clipped(draw, Poly([(x - 16, y - 16), (x + 16, y - 16), (x + 16, ground), (x - 16, ground)]),
            lambda l: burst(l, x, y + 1.0, 8.6 * k, BAR_ARC, points=7, rot=-90.0, rim=BAR_ARC_RIM, fat=1.6))
    for (u, v, s) in ((-7.6, -4.6, 1.5), (-3.8, -8.0, 1.1), (5.4, -7.2, 1.3), (8.4, -3.6, 1.6), (1.2, -10.4, 0.9)):
        cel(draw, Poly([(x + (u - s) * k, y + v * k + s * 0.5), (x + u * k - s * 0.2, y + v * k - s), (x + (u + s) * k, y + v * k - s * 0.2),
                        (x + u * k + s * 0.5, y + v * k + s)]), BAR_EARTH, sh=(0.3, 0.3), lw=0.7)


def draw_barbarian(draw, ox, oy, direction, frame):
    """A northman, and never still (see sprite_base, "Poses"). He was a second Berserker: an axe
    on the shoulder, its head in a heap with his helm's horn. He leans on one great axe now, two
    bits on a long haft, its head on the ground beside him and a fist on his hip: breathing, the
    axe rocking under his hand, a glint running round its edge, his braids and his furs stirring.
    To attack he heaves it back to his shoulder in both hands ("ready") and brings it down into
    the ground in front of him, the earth flying ("strike"): the Earthsplitter's own blow."""
    r = rig(ox, oy, direction, frame, build=1.32, head=0.96, main=0)     # he places his own arms
    p, d, cx = r.pose, r.d, r.cx
    b, sy, wy = r.breath, r.sh_y, r.waist_y
    hs = d if d else _hold_side(r)          # the hand on the axe: the near one in profile
    fs = -hs
    ground = oy + 54.4
    glint = (None, 0.25, 0.7)[p.t] if p.idle else None
    walk = 1.0 if p.walking else 0.0
    k, arc, earth, two = 1.0, None, None, p.acting
    if d:
        def fwd(g):
            return g if d > 0 else 180.0 - g
        if p.ready:
            # heaved up behind his head, both fists at his nape: the head of it out past his helm
            grip, ang, L = (cx - d * 6.4, sy + 0.6), fwd(-130.0), 14.6
        elif p.strike:
            grip, ang, L = (cx + d * 8.2, wy + 0.6), fwd(52.0), 11.5
            arc = (cx + d * 4.5, sy + 3.0, 16.0) + ((298, 402) if d > 0 else (242, 138))
            earth = (cx + d * 14.0, ground - 2.0)
        else:
            # its head on the ground ahead of him, his fist on the haft: lifted and tipped forward as he walks
            grip = (cx + d * 7.8, sy + 5.0 - b * 0.5 - walk * 1.6)
            ang, L = fwd(82.0 - walk * 12.0 + p.t * 1.5), ground - 3.4 - (sy + 5.0)
    elif p.ready:
        # wound back level at his shoulder, the head out to the side where his horn is not
        grip, ang, L = (cx + hs * 8.0, sy + 3.2), (-10.0 if hs > 0 else 190.0), 12.0
    elif p.strike and r.back:
        # beyond him and off to the side, where it shows
        grip, ang, L = (cx + hs * 8.6, sy + 4.6), (30.0 if hs > 0 else 150.0), 9.0
        arc = (cx + hs * 3.0, sy + 2.0, 15.0) + ((282, 386) if hs > 0 else (258, 154))
        earth = (cx + hs * 15.0, wy + 4.0)
    elif p.strike:
        # into the ground in front of him: seen end on, the haft short and the head big at his feet
        grip, ang, L, k = (cx + hs * 1.4, wy + 2.6), 90.0, 8.4, 1.15
        arc = (cx + hs * 2.0, sy + 4.0, 15.0) + ((330, 458) if hs > 0 else (210, 82))
        earth = (cx + hs * 1.4, ground - 2.2)
    else:
        grip = (cx + hs * 12.6, sy + 2.0 - b * 0.5 - walk * 1.6)
        ang, L = 90.0 - hs * (walk * 7.0 + p.t * 1.5), ground - 3.4 - (sy + 2.0)
    h_pts = arm_to(r, hs, grip[0], grip[1])
    grip = h_pts[3]
    if two:
        f_at = second_grip(grip, ang, 3.4)
    elif d:
        f_at = None
    else:
        f_at = (cx + fs * (r.hip_w - 0.2), wy + 1.6)                       # a fist on his hip
    f_pts = arm_to(r, fs, f_at[0], f_at[1]) if f_at else arm_pts(r, fs)

    def axe():
        _bar_great(draw, grip[0], grip[1], ang, L, k, glint)

    def cut():
        if arc:
            slash(draw, arc[0], arc[1], arc[2], arc[3], arc[4], BAR_ARC, width=4.6, rim=BAR_ARC_RIM)

    def hands():
        rig_hand_at(r, draw, hs, grip, SKIN_TAN)
        if two or not d:
            rig_hand_at(r, draw, fs, f_pts[3], SKIN_TAN)

    if r.back:
        cut()                                        # the blow is beyond him
        if p.strike:
            if earth:
                _bar_earth(draw, earth[0], earth[1], 0.8)
            axe()
            _bar_arm(r, draw, hs, h_pts)
            _bar_arm(r, draw, fs, f_pts)
            hands()
        _bar_body(r, draw)
        if not p.strike:
            _bar_arm(r, draw, fs, f_pts)
            _bar_arm(r, draw, hs, h_pts)
        _bar_pelt(r, draw)
        if p.ready:
            axe()
            hands()
        _bar_head(r, draw, p)
        if not p.acting:
            axe()                                    # at his side, on the ground
            hands()
        return
    if d:
        _bar_arm(r, draw, fs, f_pts)                 # the far arm
        if not two:
            rig_hand_at(r, draw, fs, f_pts[3], SKIN_TAN)
    _bar_body(r, draw)
    if not d:
        _bar_arm(r, draw, fs, f_pts)
        if p.ready:
            axe()                                    # across his chest, under his beard
    if d and not p.acting:
        axe()                                        # ahead of him, its butt under his beard
    _bar_arm(r, draw, hs, h_pts)
    _bar_pelt(r, draw)
    _bar_head(r, draw, p)
    cut()
    if earth:
        _bar_earth(draw, earth[0], earth[1])
    if p.strike or (not d and not p.acting) or (d and p.ready):
        axe()                                        # (raised behind his head in profile, it is on our side of him)
    hands()


# ===================================================================
# ENCHANTRESS (52) -- violet twin tails, a jewelled tiara, a heart sceptre
#
# The charmer of a fantasy MMO's court: an orchid gown open down its front
# over a pale silk underskirt and hemmed in gold, a rose mantle on her
# shoulders cut like a heart and edged in gold (a gold heart on its back),
# bell sleeves with gold cuffs, a pink sash tied behind in a great bow, the
# tiara, the twin tails (hers since the first pass), and a sceptre: a heart
# of rose crystal in a gold setting, with a light in it.
# Standing, the light in the heart swells and dims, a twinkle turns beside it,
# and her tails and the bow's ribbons stir. To attack she draws the sceptre
# back low at her hip, the heart ablaze, her free hand out at her target
# ("ready"), and whips it up at them: the game's own Charm leaves it, a heart
# of hot pink on a tail of its light ("strike").
# ===================================================================

from sprite_base import bez as _enc_bez  # this block's own: the file's import list is shared
from sprite_base import comet as _enc_comet  # noqa: E402

# Her hair is a deep violet and her gown a lighter, pinker orchid: at one
# purple they were a single bell with a face in it from every side.
ENC_GOWN = (176, 102, 218)
ENC_PINK = (255, 132, 194)
ENC_HAIR = (84, 52, 146)
ENC_ROD = (250, 212, 104)
ENC_MANTLE = (210, 68, 148)     # the mantle: rose, between the violet of her hair and the orchid of her gown
ENC_SILK = (255, 222, 236)      # the underskirt
ENC_TRIM = (255, 232, 150)      # the pale gold that hems the gown, edges the mantle and cuffs the sleeves
ENC_HEART = (255, 104, 170)     # the sceptre's crystal
ENC_CHARM = ((255, 97, 158), (255, 168, 206), (255, 240, 246))   # her Charm as the game flies it: a heart of hot pink
ENC_CHARM_RIM = (168, 26, 92)
# On her head a fringe and a bob to the jaw; the length of her hair is in the
# two tails, which hang clear of her body. (The kit's long hair behind her
# joined them, her head and her gown into one cloak, and in profile was a
# slab behind her head.)
ENC_STYLE = dict(HAIR_STYLES["long"], side=8.6, back=8.6)
# In profile it is cut higher over her cheek and her fringe swept back off her brow: the bob's
# side lock came down over her near eye, and she was a slab of hair with a chin.
ENC_STYLE_SIDE = dict(ENC_STYLE, side=6.0, fringe=((0.18, 3.4), (0.62, 2.6)), sweep=-0.6)


def _enc_tail(draw, x, y, s, sway=0.0, far=False, length=15.0, out=6.2):
    """One of her twin tails from where it is tied at (x, y): out to side `s`
    as it leaves the head and then falling (hair that rises reads as a horn),
    fullest a third of the way down, curling in at its tip."""
    col = ENC_HAIR if not far else shade(ENC_HAIR, 0.9)
    path = _enc_bez((x, y), (x + s * out, y + length * 0.3), (x + s * 2.4 + sway, y + length), 8)
    cel(draw, Limb(path, [1.9, 2.7, 3.1, 3.3, 3.2, 2.9, 2.4, 1.6, 0.6]), col, sh=(0.9, 0.7))


def _enc_bow(draw, x, y, k=1.0, tails=0.0, sway=0.0):
    """A pink ribbon bow knotted at (x, y); `tails` is how far its ends hang."""
    if tails:
        for s in (-1, 1):
            cel(draw, Limb([(x + s * 0.6, y + 0.4), (x + s * 1.8 + sway * 0.5, y + tails * 0.6), (x + s * 2.6 + sway, y + tails)],
                           [1.2, 1.2, 0.7]), shade(ENC_PINK, 0.7), sh=None, lw=0.7)
    for s in (-1, 1):
        cel(draw, Poly([(x, y), (x + s * 3.4 * k, y - 2.3 * k), (x + s * 3.7 * k, y + 2.3 * k)]), ENC_PINK, sh=(0.0, 0.6), lw=0.7)
    cel(draw, Ell(x, y, 1.1 * k, 1.1 * k), lit(ENC_PINK, 0.8), sh=None, lw=0.6)


def _enc_tiara(draw, x, top, wb, wf, s=1):
    """The tiara across her fringe, centred on (x, top): a gold band with
    three points, a pink stone under the tallest. `wb` and `wf` are its two
    half-widths (equal head-on; in profile the half nearer the camera is the
    longer, running back toward `-s`)."""
    def at(u, v):
        return (x + s * u * (wf if u > 0 else wb), top + v)
    low = _enc_bez(at(-1, 4.8), at(0, 2.0), at(1, 4.8), 8)
    crest = [at(1, 3.0), at(0.62, -0.4), at(0.36, 1.5), at(0, -3.4), at(-0.36, 1.5), at(-0.62, -0.4), at(-1, 3.0)]
    cel(draw, Poly(low + crest), GOLD, sh=(0.5, 0.5), lw=0.7)
    gem(draw, x, top + 0.5, 1.5, ENC_PINK)


def _enc_heart_pts(x, y, k, n=30):
    """A heart about (x, y), `k` its half-width (and nearly its half-height), upright."""
    pts = []
    for i in range(n):
        t = 2.0 * math.pi * i / n
        u = 16.0 * math.sin(t) ** 3
        v = 13.0 * math.cos(t) - 5.0 * math.cos(2 * t) - 2.0 * math.cos(3 * t) - math.cos(4 * t)
        pts.append((x + u / 16.0 * k, y - (v + 2.0) / 16.0 * k))
    return pts


def _enc_charm(draw, x, y, ang, k=3.5, tail=6.0, part="all"):
    """Her Charm as the game flies it: a heart of hot pink, upright, a paler heart in it, on a
    tail of its own light. At (x, y), flying along `ang`. `part` draws the tail alone or the heart
    alone, for whatever has to lie between them."""
    if tail and part != "head":
        _enc_comet(draw, x, y, ang, tail + 0.8 * k, 0.6 * k, ENC_CHARM, rim=ENC_CHARM_RIM)
    if part == "tail":
        return
    Poly(_enc_heart_pts(x, y, k + 0.8)).draw(draw, fill=ENC_CHARM_RIM)
    Poly(_enc_heart_pts(x, y, k)).draw(draw, fill=ENC_CHARM[0])
    Poly(_enc_heart_pts(x - k * 0.06, y - k * 0.1, k * 0.62)).draw(draw, fill=ENC_CHARM[1])
    Poly(_enc_heart_pts(x - k * 0.12, y - k * 0.18, k * 0.3)).draw(draw, fill=ENC_CHARM[2])


def _enc_sceptre(draw, h, tip, k=4.2, light=0.0, flash=False, spent=False, tw=0, s=1):
    """The heart sceptre through the hand at `h`: a gold rod to a heart of rose crystal about
    `tip` (`k` its half-width), two gold leaves for its setting, a pink bead on its butt. The heart
    holds a light: `light` (0 to 2 and more) swells its glow, `flash` sets rays off behind it, and
    `spent` is the crystal the instant its charm has left it, dimmer and with no twinkle. `tw` is
    which of its two twinkles shows, on side `s`."""
    dx, dy = tip[0] - h[0], tip[1] - h[1]
    ln = math.hypot(dx, dy) or 1.0
    ux, uy = dx / ln, dy / ln
    x, y = tip
    neck = (x - ux * k * 0.7, y - uy * k * 0.7)
    butt = (h[0] - ux * 3.0, h[1] - uy * 3.0)
    if flash:
        burst(draw, x, y, k + 4.6, ENC_CHARM[1], points=8, rot=22.5, core=ENC_CHARM[2], rim=ENC_CHARM_RIM, fat=1.6)
    if not spent:
        glow(draw, x, y, k + 2.6 + light * 0.8, ENC_PINK, 0.55 + light * 0.2)
    cel(draw, Limb([butt, neck], [1.05, 0.95], cap0=True), ENC_ROD, sh=None, lw=0.6)
    cel(draw, Ell(butt[0], butt[1], 1.3, 1.3), ENC_PINK, sh=None, lw=0.5)
    for w in (-1, 1):
        cel(draw, Poly([(neck[0] - ux * 1.8, neck[1] - uy * 1.8),
                        (neck[0] - uy * w * 3.3 + ux * 1.4, neck[1] + ux * w * 3.3 + uy * 1.4),
                        (neck[0] + ux * 1.0, neck[1] + uy * 1.0)]), ENC_ROD, sh=None, lw=0.5)
    cel(draw, Poly(_enc_heart_pts(x, y, k)), ENC_HEART if not spent else shade(ENC_HEART, 0.8), sh=(0.9, 0.9), lw=0.8)
    Ell(x - k * 0.44, y - k * 0.36, k * 0.24, k * 0.17).draw(draw, fill=(255, 255, 255))
    if not spent:
        big = tw % 2 == 0
        sparkle(draw, x + s * (k * 0.7 if big else k * 1.0), y - (k * 1.45 if big else k * 1.0), 2.4 if big else 1.5,
                (255, 246, 196))


def _enc_arm(r, draw, side, pts):
    """A bell sleeve, widest at the wrist, and its gold cuff: the hand is drawn apart, over
    whatever it holds."""
    s, e, w, _ = pts
    near = r.near(side)
    cel(draw, Limb([s, e, w], [2.0, 2.2, 2.8]), ENC_GOWN if near else shade(ENC_GOWN, 0.6), sh=(0.8, 0.4))
    cel(draw, Ell(w[0], w[1] + 0.2, 2.7, 1.15), ENC_TRIM if near else shade(ENC_TRIM, 0.6), sh=None, lw=0.6)


def _enc_mantle(r, draw):
    """The rose mantle over her shoulders, cut like a heart: a point down her front and down her
    back, edged in gold, a gold heart for its clasp and a bigger one on its back."""
    cx, d, y, w = r.cx, r.d, r.sh_y, r.sh_w + 2.8
    ln = r.lean * 0.8
    if d:
        pts = [(cx - d * 4.8 + ln, y - 3.0), (cx + d * 3.4 + ln, y - 3.0), (cx + d * 5.8 + ln, y - 0.4), (cx + d * 5.6 + ln, y + 2.4),
               (cx + d * 2.6 + ln, y + 5.2), (cx - d * 2.2 + ln, y + 3.4), (cx - d * 5.8 + ln, y + 3.0)]
        edge = pts[3:]
    else:
        low = 5.2 if not r.back else 4.6
        pts = [(cx - 3.2, y - 3.0), (cx + 3.2, y - 3.0), (cx + w, y - 0.8), (cx + w + 0.6, y + 1.8), (cx + 4.6, y + 3.0),
               (cx, y + low), (cx - 4.6, y + 3.0), (cx - w - 0.6, y + 1.8), (cx - w, y - 0.8)]
        edge = pts[3:8]
    cel(draw, Poly(pts), ENC_MANTLE, sh=(1.0, 0.9), regions=[(Limb(edge, [1.5] * len(edge)), ENC_TRIM)])
    if r.front:
        cel(draw, Poly(_enc_heart_pts(cx, y + 1.3, 1.9)), ENC_TRIM, sh=None, lw=0.5)
    elif r.back:
        cel(draw, Poly(_enc_heart_pts(cx, y + 0.6, 2.7)), ENC_TRIM, sh=None, lw=0.6)


def _enc_skirt(r, draw, robe):
    """What makes the gown a gown: the pale silk of her underskirt where it opens down the
    front, and a hem of gold wide enough to be a colour."""
    cx, d = r.cx, r.d
    top, hem = r.waist_y + 1.0, r.base_y - 1.4
    sway = r.wind * 0.8
    panel = None
    if d:
        panel = Poly([(cx + d * 3.0, top), (cx + d * 8.0, top), (cx + d * 10.0 + sway * d, hem), (cx + d * 2.6 + sway * d, hem)])
    elif not r.back:
        panel = Poly([(cx - 1.0, top), (cx + 1.0, top), (cx + 5.2 + sway, hem), (cx - 5.2 + sway, hem)])
    if panel is not None:
        clipped(draw, robe, lambda l: cel(l, panel, ENC_SILK, sh=(0.9, 0.0), lw=0.7))
    _robe_band(draw, robe, r.base_y - 5.4, ENC_TRIM, ink(ENC_GOWN))


def draw_enchantress(draw, ox, oy, direction, frame):
    r = rig(ox, oy, direction, frame, build=0.92, main=0)       # she places her own arms
    p, d, cx = r.pose, r.d, r.cx
    b, base, sy = r.breath, r.base_y, r.sh_y
    hx, hy, rx, ry = r.hx, r.head_cy, r.head_rx, r.head_ry
    hs = _hold_side(r)                    # the sceptre's hand: her right, and in profile the near one
    fs = -hs
    k, free, charm, spent, at_us = 4.2, None, None, False, False
    if d:
        if p.ready:
            # drawn back low behind her, the heart ablaze at her knee; her far hand out at her target
            hand, tip = (cx - d * 5.4, base - 13.6), (cx - d * 14.6, base - 9.0)
            free = (cx + d * 10.4, base - 18.6)
        elif p.strike:
            # whipped up level at them: the charm gone on ahead at her chest's height, the crystal spent
            hand, tip, k, spent = (cx + d * 8.0, base - 14.6), (cx + d * 13.2, base - 16.6), 2.9, True
            charm = (cx + d * 20.0, base - 19.6, 0.0 if d > 0 else 180.0, 3.8, 7.0)
            free = (cx - d * 8.6, base - 15.4)
        else:
            # ahead of her and low: the heart out past her chin, not on her mouth
            hand, tip = (cx + d * 7.4, base - 12.6 - b * 0.4), (cx + d * 17.2, base - 18.6 - b * 0.9)
    elif p.ready:
        hand, tip = (cx + hs * 9.0, base - 9.8), (cx + hs * 16.0, base - 7.4)
        free = (cx - hs * 3.4, base - 15.6)
    elif p.strike and r.back:
        # thrust away up the screen: the sceptre out past her side, the charm flown on beside her head
        hand, tip, k, spent = (cx + hs * 11.4, base - 16.6), (cx + hs * 19.4, base - 19.4), 3.6, True
        charm = (cx + hs * 20.2, base - 44.4, -90.0 - hs * 8.0, 3.5, 4.5)
        free = (cx - hs * 11.0, base - 13.0)
    elif p.strike:
        # thrust at us: seen end on, the heart low before her and coming, big
        hand, tip, k, at_us = (cx + hs * 6.6, base - 12.6), (cx + hs * 8.2, base - 9.6), 5.4, True
        free = (cx - hs * 11.6, base - 15.0)
    else:
        # out to her side, the heart standing clear of her hair
        hand, tip = (cx + hs * 10.8, base - 12.2 - b * 0.4), (cx + hs * 19.0, base - 19.0 - b * 0.9)
    w_pts = arm_to(r, hs, hand[0], hand[1])
    f_pts = arm_to(r, fs, free[0], free[1]) if free else arm_pts(r, fs)
    tw = frame if p.kind == "walk" else p.t
    stir = (0.0, 0.9, 1.6)[p.t] if p.idle else abs(r.wind) * 1.4       # how far what hangs is blown

    def sceptre():
        _enc_sceptre(draw, w_pts[3], tip, k, light=(p.t if p.idle else 0.0) + (2.0 if p.ready else 0.0), flash=p.ready,
                     spent=spent, tw=tw, s=(d or hs))

    # --- behind her ---
    if r.back:
        if charm:
            _enc_charm(draw, charm[0], charm[1], charm[2], charm[3], charm[4])
        if p.ready:
            _enc_arm(r, draw, fs, f_pts)                        # her free hand is out beyond her
    elif d:
        _enc_arm(r, draw, fs, f_pts)
        rig_hand_at(r, draw, fs, f_pts[3], SKIN)
    # --- the gown ---
    rig_legs(r, draw, shade(ENC_GOWN, 1.0), ENC_PINK)
    robe = rig_robe(r, draw, ENC_GOWN, flare=4.2)
    _enc_skirt(r, draw, robe)
    # a pink sash, its bow at her waist; tied behind, where it is the big one, its ends hanging
    rig_belt(r, draw, ENC_PINK, buckle=ENC_PINK, y=r.waist_y + 0.4)
    if r.back:
        _enc_bow(draw, cx, r.waist_y + 1.6, 1.5, tails=6.6, sway=stir if not p.walking else r.ph * 1.2)
    else:
        _enc_bow(draw, cx + d * 1.8, r.waist_y + 1.6)
    if not d and not (r.back and p.ready):
        _enc_arm(r, draw, fs, f_pts)
    _enc_arm(r, draw, hs, w_pts)
    _enc_mantle(r, draw)
    # --- her head, the tiara and the tails ---
    rig_head(r, draw, SKIN, hair=ENC_HAIR, style=ENC_STYLE_SIDE if d else ENC_STYLE, eye_color=(200, 80, 170),
             expression="open" if p.strike else "smile", ears=not d)
    top = hy - ry
    tie = hy - 6.4
    if d:
        # in profile the one tail, tied at the back of her head and hanging
        # clear behind it, trailing as she strides
        _enc_tiara(draw, hx + d * 5.4, top, 5.4, 3.8, s=d)
        _enc_tail(draw, hx - d * (rx + 1.2), hy - 3.2, -d, sway=-d * stir, length=15.0, out=7.0)
        _enc_bow(draw, hx - d * (rx + 1.4), hy - 3.0, 0.8)
    else:
        if not r.back:
            _enc_tiara(draw, hx, top, 6.8, 6.8)
        else:
            # her parting, down the back of her head
            stroke(draw, [(hx, top - 1.0), (hx, hy + 6.4)], 0.8, lit(ENC_HAIR, 1.0))
        for s in (-1, 1):
            # (they fly out as she strikes, and swing with her stride)
            sway = s * 2.0 if p.strike else (r.ph * 1.2 if p.walking else (-s * 0.6 if p.ready else stir))
            if p.strike and r.back and s == hs:
                sway = 0.0                                      # (the charm is passing that one)
            _enc_tail(draw, hx + s * (rx + 0.2), tie, s, sway=sway)
            _enc_bow(draw, hx + s * (rx + 0.6), tie + 0.2, 0.8)
    # --- in her hands ---
    if at_us:
        rig_hand_at(r, draw, hs, w_pts[3], SKIN)
        burst(draw, tip[0], tip[1], k + 4.4, ENC_CHARM[1], points=8, rot=22.5, core=ENC_CHARM[2], rim=ENC_CHARM_RIM, fat=1.6)
        _enc_charm(draw, tip[0], tip[1], 90.0, k, 0.0)
    else:
        if charm and d:
            _enc_charm(draw, charm[0], charm[1], charm[2], charm[3], charm[4], part="tail")
        sceptre()
        rig_hand_at(r, draw, hs, w_pts[3], SKIN)
        if charm and d:
            _enc_charm(draw, charm[0], charm[1], charm[2], charm[3], charm[4], part="head")
    if not d and not (r.back and p.ready):
        rig_hand_at(r, draw, fs, f_pts[3], SKIN, hand_r=2.7 if (p.ready and r.front) else 2.2)


# ===================================================================
# JESTER (53) -- a floppy three-pointed cap with a bell on every point,
# a wink and a grin, a pointed collar, red and purple motley, curly
# shoes, and playing cards
#
# The court's trickster as a fantasy MMO would dress one: motley that is
# counter-changed (each sleeve and each leg the other colour from the half of
# him it hangs beside, so his arms show against his body), gold at his cuffs,
# his belt and his bells, a fan of big cards in his left hand and one more
# pinched in the fingers of his right, which is the one he throws.
# Standing, the cap's points nod and their bells swing, the fan opens and
# closes a little, and he turns the loose card over in his fingers. To attack
# he cocks that card back beside his ear, the fan brought across him
# ("ready"), and flicks it: the wink is gone, the fan is swept out wide, and
# the card is in the air, turning, with the whoosh of its spin behind it
# ("strike"): the game then flies a white card with a red pip.
# ===================================================================

JES_RED = (228, 52, 76)
JES_PURPLE = (128, 78, 200)
JES_GOLD = (252, 206, 72)
JES_HAIR = (156, 92, 56)
JES_CARD = (252, 252, 250)
JES_GLOVE = (250, 250, 250)
JES_INK = (52, 44, 70)          # the black suits' pips
JES_WHOOSH = (255, 224, 232)    # the air a flicked card turns in: pale, rimmed in the red of its pips
JES_WHOOSH_RIM = (212, 46, 78)


def _jes_bell(draw, x, y, k=1.0):
    cel(draw, Ell(x, y, 1.8 * k, 1.7 * k), JES_GOLD, sh=(0.4, 0.4), hi=(0.3, 0.3), lw=0.7)
    stroke(draw, [(x - 0.9 * k, y + 0.5 * k), (x + 0.9 * k, y + 0.5 * k)], 0.4, shade(JES_GOLD, 2.2))


def _jes_cap(r, draw, flop):
    """The cap and bells: a snug two-tone cap down to a gold band (at his brow, and lower behind,
    where it covers the back of his head), with three fat floppy points, a bell swinging from
    each. `flop` is how far the points have nodded: the stride's phase walking, a little with his
    breath, back and then hard over as he throws."""
    hx, hy, rx, ry, d = r.hx, r.head_cy, r.head_rx, r.head_ry, r.d
    wob = flop
    band_y = hy - 2.6 if not r.back else hy + 2.6
    near_col, far_col = (JES_RED, JES_PURPLE) if d > 0 else (JES_PURPLE, JES_RED)
    # The gold point stands up off the crown and flops over at its tip (it was
    # drawn for a frame with no room over the head, and lay flat along the cap).
    if d:
        # a point trailing behind and one standing up and flopping back
        k = -d
        points = [
            ([(hx + k * 4.0, hy - 6.6), (hx + k * 11.0, hy - 9.6 + wob * 0.6), (hx + k * 16.0, hy - 6.6 + wob), (hx + k * 17.2, hy - 1.6 + wob)],
             far_col),
            ([(hx - k * 1.0, hy - 9.6), (hx - k * 0.6, hy - 15.6), (hx + k * 3.0, hy - 19.8 - wob * 0.4), (hx + k * 8.4, hy - 18.6 + wob * 0.4)],
             JES_GOLD),
        ]
    else:
        points = [
            ([(hx - 5.4, hy - 7.4), (hx - 11.6, hy - 11.6 - wob * 0.6), (hx - 17.0, hy - 9.4 - wob), (hx - 18.4, hy - 3.6 - wob)], JES_RED),
            ([(hx + 5.4, hy - 7.4), (hx + 11.6, hy - 11.6 + wob * 0.6), (hx + 17.0, hy - 9.4 + wob), (hx + 18.4, hy - 3.6 + wob)], JES_PURPLE),
            ([(hx - 0.2, hy - 9.4), (hx + 1.0, hy - 15.6), (hx - 1.6, hy - 20.0), (hx - 6.8, hy - 19.4 + wob * 0.5)], JES_GOLD),
        ]
        if r.back:
            points = [(pts, JES_PURPLE if col == JES_RED else JES_RED if col == JES_PURPLE else col) for (pts, col) in points]
    for pts, col in points:
        cel(draw, Limb(pts, [4.0, 3.4, 2.2, 0.6]), col, sh=(0.9, 0.9))
    cap = arc_pts(hx - d * 0.4, hy - 1.0, rx + 1.2, ry + 0.6, 180, 360, 26)
    shape = Poly(cap + [(hx + rx + 1.2, band_y), (hx - rx - 1.2, band_y)])
    if d:
        cel(draw, shape, near_col, sh=(1.2, 0.8))
    else:
        left, right = (JES_RED, JES_PURPLE) if not r.back else (JES_PURPLE, JES_RED)
        cel(draw, shape, left, sh=(1.2, 0.8), regions=[(Poly([(hx, hy - 30), (hx + 30, hy - 30), (hx + 30, hy + 8), (hx, hy + 8)]), right)])
    # the gold band, with diamonds on it
    band = RRect(hx - rx - 1.2, band_y - 1.6, hx + rx + 1.2, band_y + 1.0, 1.0)
    cel(draw, band, JES_GOLD, sh=(0.0, 0.5))
    for u in ((-6.0, 0.0, 6.0) if not d else (d * 2.0, d * 7.6)):
        x = hx + u
        other = abs(u) < 1 or u * (d or 1) > 4
        cel(draw, Poly([(x, band_y - 1.5), (x + 1.0, band_y - 0.3), (x, band_y + 0.9), (x - 1.0, band_y - 0.3)]),
            JES_RED if other else JES_PURPLE, sh=None, lw=0.4)
    for i, (pts, col) in enumerate(points):
        # (a bell hangs a little behind its point as the point nods)
        _jes_bell(draw, pts[-1][0] - (wob * 0.5 if not d else -d * abs(wob) * 0.4), pts[-1][1] + 1.6)


def _jes_shoe(r, draw, side, color, near):
    fx, fy = r.foot(side)
    col = color if near else shade(color, 0.5)
    t = side if not r.d else r.d
    toe = (fx + t * 4.8, fy - 2.6)
    shape = Poly([(fx - t * 2.4, fy + 1.3), (fx - t * 2.6, fy - 0.6), (fx - t * 1.2, fy - 2.0), (fx + t * 1.4, fy - 1.6),
                  (fx + t * 3.6, fy - 1.0), toe, (fx + t * 4.4, fy - 0.2), (fx + t * 2.6, fy + 1.3)])
    cel(draw, shape, col, sh=(0.0, 0.7))
    if near:
        cel(draw, Ell(toe[0], toe[1] - 0.6, 1.1, 1.0), JES_GOLD, sh=None, lw=0.5)


def _jes_collar(r, draw):
    """Five long floppy points round the neck, red and purple by turns, a gold bobble on each."""
    cx, d = r.cx + r.lean * 0.8, r.d
    y = r.sh_y - 1.4
    if d:
        angles = (34, 90, 146)
        ccx = cx + d * 1.2
        sx = 0.74
    else:
        angles = (6, 46, 90, 134, 174)
        ccx = cx
        sx = 1.0
    for i, a in enumerate(angles):
        ra = math.radians(a)
        tip = (ccx + math.cos(ra) * 9.6 * sx, y + math.sin(ra) * 5.4 + 1.0)
        l = (ccx + math.cos(ra - 0.44) * 3.8 * sx, y + math.sin(ra - 0.44) * 2.0)
        rr = (ccx + math.cos(ra + 0.44) * 3.8 * sx, y + math.sin(ra + 0.44) * 2.0)
        col = (JES_RED, JES_PURPLE)[i % 2] if not r.back else (JES_PURPLE, JES_RED)[i % 2]
        cel(draw, Poly([l, tip, rr, (ccx, y - 0.6)]), col, sh=(0.0, 0.5), lw=0.7)
        cel(draw, Ell(tip[0], tip[1] + 0.4, 1.0, 1.0), JES_GOLD, sh=None, lw=0.45)


def _jes_card(draw, x, y, ang, back=False, pip=0, k=1.0, turn=1.0):
    """One playing card about (x, y), its long side along `ang`: 6.6 by 4.6, `k` times that. Its
    face is white with one big pip (0 a red diamond, 1 a black spade, 2 a red heart), its back red
    inside a white border. `turn` is how much of its breadth shows (a card turned in the fingers)."""
    hl, hw = 3.3 * k, 2.3 * k * turn
    cel(draw, Poly(xform([(-hl, -hw), (hl, -hw), (hl, hw), (-hl, hw)], x, y, ang)), JES_CARD, sh=None, lw=0.7)
    if turn < 0.35:
        return
    if back:
        Poly(xform([(-hl + 0.9 * k, -hw + 0.9 * k * turn), (hl - 0.9 * k, -hw + 0.9 * k * turn), (hl - 0.9 * k, hw - 0.9 * k * turn),
                    (-hl + 0.9 * k, hw - 0.9 * k * turn)], x, y, ang)).draw(draw, fill=JES_RED)
        return
    s = 1.5 * k
    if pip == 1:
        Ell(x, y - 0.25 * s, 0.66 * s, 0.66 * s * max(turn, 0.6)).draw(draw, fill=JES_INK)
        Poly([(x - 0.3 * s * turn, y + 0.1 * s), (x + 0.3 * s * turn, y + 0.1 * s), (x, y + 0.95 * s)]).draw(draw, fill=JES_INK)
    else:
        Poly([(x, y - s), (x + 0.72 * s * turn, y), (x, y + s), (x - 0.72 * s * turn, y)]).draw(draw, fill=JES_RED)


def _jes_fan(draw, h, ang, spread=28.0, backs=False, k=1.0):
    """The fan of three cards held at `h`, its middle card along `ang`, the others `spread` degrees
    either side: big enough to read as cards. `backs` is the fan seen from behind him."""
    for j, a in enumerate((-spread, spread, 0.0)):
        c = xform([(5.2 * k, 0.0)], h[0], h[1] - 0.4, ang + a)[0]
        _jes_card(draw, c[0], c[1], ang + a, back=backs, pip=(0, 0, 1)[j], k=k)


def _jes_arm(r, draw, side, pts, col):
    """A sleeve in the colour its half of him is not, puffed at the shoulder, a gold cuff at the
    wrist: the gloved hand is drawn apart, over whatever it holds."""
    s, e, w, _ = pts
    near = r.near(side)
    cel(draw, Limb([s, e, w], [2.5, 2.0, 1.75]), col if near else shade(col, 0.6), sh=(0.8, 0.4))
    cel(draw, Ell(w[0], w[1] + 0.1, 2.0, 1.0), JES_GOLD if near else shade(JES_GOLD, 0.6), sh=None, lw=0.55)


def _jes_face(r, draw, p):
    """A wink and a grin: his right eye shut, the other bright, a painted diamond under it. In
    profile the eye nearer us is the open one. As he throws, both are open and so is his mouth."""
    hx, hy, d = r.hx, r.head_cy, r.d
    e1, e2, ey, mx, my = face_anchor(r)
    k = r.head_rx / 12.4
    iris = (110, 60, 150)
    wink = "bright" if p.strike else "closed"
    mouth = "open" if p.strike else "grin"
    blush = mix(SKIN, (255, 128, 128), 0.4)
    if d:
        ms_eye(draw, e2, ey, 3.0 * k, 5.2 * k, iris, r.eye_look(), wink, skin=SKIN, side=d)
        ms_eye(draw, e1, ey, 4.2 * k, 5.6 * k, iris, r.eye_look(), "bright", skin=SKIN, side=-d)
        Ell(e1 - d * 1.6, ey + 3.4, 1.8, 0.8).draw(draw, fill=blush)
        ms_brow(draw, e1, ey - 4.5, 3.4, mix(LASH, SKIN, 0.25), 0.0, -d)
        ms_mouth(draw, mx, my, mouth, SKIN, 0.8)
        return
    ms_eye(draw, e1, ey, 4.2 * k, 5.6 * k, iris, (0.0, 0.0), wink, skin=SKIN, side=-1)
    ms_eye(draw, e2, ey, 4.2 * k, 5.6 * k, iris, (0.0, 0.0), "bright", skin=SKIN, side=1)
    for s in (-1, 1):
        Ell(hx + s * 7.4 * k, ey + 3.4, 1.9, 0.85).draw(draw, fill=blush)
    ms_brow(draw, e1, ey - 4.2 - (0.5 if p.strike else 0.0), 3.4, mix(LASH, SKIN, 0.25), -0.4 if not p.strike else 0.0, -1)
    ms_brow(draw, e2, ey - 4.6, 3.4, mix(LASH, SKIN, 0.25), 0.0, 1)
    ms_mouth(draw, mx, my, mouth, SKIN)
    # a painted diamond under the open eye
    cel(draw, Poly([(e2, ey + 3.6), (e2 + 0.9, ey + 4.9), (e2, ey + 6.2), (e2 - 0.9, ey + 4.9)]), JES_PURPLE, sh=None, line=False)


def _jes_hair(r, draw):
    """Curls of hair out from under the cap: beside his ears from the front, at his temple in
    profile, and from behind a row of them along his nape under the cap's band."""
    hx, hy, d = r.hx, r.head_cy, r.d
    if d:
        blob(draw, [Ell(hx - d * 7.8, hy - 1.0, 3.8, 2.6), Ell(hx - d * 9.6, hy + 1.6, 2.2, 2.2), Ell(hx - d * 5.6, hy + 0.2, 1.8, 2.0)],
             JES_HAIR, sh=(0.4, 0.4))
    elif not r.back:
        for s in (-1, 1):
            bx = hx + s * (r.head_rx - 0.6)
            blob(draw, [Ell(bx, hy - 0.6, 2.0, 2.4), Ell(bx + s * 1.0, hy + 1.6, 1.4, 1.8)], JES_HAIR, sh=(0.4, 0.4))
    else:
        # From behind his hair covers the back of his head down to the nape, in
        # curls, the same curls out past his ears as from the front. (It used
        # to stop at a wavy line across the middle of the skull, and with an
        # ear either side the bare half under it was a face in a blindfold.)
        rx_, ry_ = r.head_rx, r.head_ry
        clipped(draw, Ell(hx, hy, rx_ - 0.5, ry_ - 0.5),
                lambda l: Poly([(hx - rx_, hy - 3.0), (hx + rx_, hy - 3.0), (hx + rx_, hy + ry_ + 1), (hx - rx_, hy + ry_ + 1)]).draw(
                    l, fill=shade(JES_HAIR)))
        curls = [Ell(hx, hy + 1.4, rx_ + 0.2, 6.6)]
        for s in (-1, 1):
            bx = hx + s * (rx_ - 0.6)
            curls += [Ell(bx, hy + 2.4, 2.0, 2.4), Ell(bx + s * 0.6, hy + 4.6, 1.5, 1.9)]
        for u in (-8.8, -4.4, 0.0, 4.4, 8.8):
            curls.append(Ell(hx + u, hy + 8.2 - (u / 8.8) ** 2 * 3.6, 2.7, 2.4))
        blob(draw, curls, JES_HAIR, sh=(0.8, 0.9))


def draw_jester(draw, ox, oy, direction, frame):
    r = rig(ox, oy, direction, frame, build=0.94, head=0.98, main=0)     # he places his own arms
    p, d, cx = r.pose, r.d, r.cx
    b, base, sy = r.breath, r.base_y, r.sh_y
    fa = (1 if not r.back else -1) if not d else -d      # the fan's hand: his left, and in profile the far one
    th = -fa                                             # the hand that throws: his right, in profile the near one
    # motley, which keeps to its side of him as he turns: his right half red
    # and his left purple, each leg and each sleeve the other colour from the
    # half above or beside it

    def his_right(side):
        return (side == d) == (d > 0) if d else ((side < 0) != r.back)

    def limb_col(side):
        return JES_PURPLE if his_right(side) else JES_RED

    spread = 28.0 + (p.t * 3.0 if p.idle else 0.0)
    turn = (1.0, 0.5, 0.94)[p.t] if p.idle else 1.0       # the loose card, turned over in his fingers:
    flipped = p.idle and p.t == 2                         # ...edge on, and then its other side
    flop = r.ph if p.kind == "walk" else (p.t * 0.6 if p.idle else (-1.0 if p.ready else 1.7))
    t_hand, t_ang, fly, whoosh, arc, fk = None, 0.0, None, None, None, 1.0
    if d:
        if p.ready:
            # the card cocked back behind his nape; the fan held out before him
            f_hand, f_ang = (cx + d * 9.4, base - 14.4), -90 + d * 22
            t_hand, t_ang = (cx - d * 7.2, base - 23.0), -90 - d * 42
        elif p.strike:
            # flicked level from the shoulder: the fan thrown back behind him for balance
            f_hand, f_ang = (cx - d * 6.4, base - 13.4), -90 - d * 58
            t_hand = (cx + d * 8.6, base - 18.0)
            fly = (cx + d * 19.6, base - 19.8, -22.0 * d, 1.0)
            whoosh = (fly[0] - d * 1.0, fly[1] + 0.2, 5.8, (246, 114) if d > 0 else (-66, 66))
        else:
            f_hand, f_ang = (cx + d * 8.8, base - 12.6 - b * 0.5), -90 + d * 30
            t_ang = 90 + d * 38
    elif p.ready:
        # the card up beside his ear; the fan brought across him
        f_hand, f_ang = (cx + fa * 6.4, base - 14.2), -90 + fa * 8
        t_hand, t_ang = (cx + th * 13.4, base - 24.0), -90 + th * 10
    elif p.strike and r.back:
        f_hand, f_ang = (cx + fa * 11.2, base - 15.8), -90 + fa * 44
        t_hand = (cx + th * 10.6, base - 19.4)
        fly = (cx + th * 18.2, base - 27.8, -90 + th * 24, 0.92)
        whoosh = (fly[0], fly[1], 5.8, (22, 158))
    elif p.strike:
        # flicked at us: the card big and low before him, the sweep of his arm hanging over it
        f_hand, f_ang = (cx + fa * 11.6, base - 16.4), -90 + fa * 44
        t_hand = (cx + th * 3.4, base - 12.2)
        fly = (cx + th * 7.2, base - 8.6, -90 + th * 18, 1.5)
        arc = (232, 108) if th < 0 else (-52, 72)
    else:
        # (walking, his hands go up and down by turns with his stride)
        f_hand, f_ang = (cx + fa * 9.6, base - 14.2 - b * 0.5 - r.ph * fa * 0.9), -90 + fa * 18
        t_hand, t_ang = (cx + th * 10.2, base - 12.4 - b * 0.3 - r.ph * th * 0.9), -90 + th * 30
    f_pts = arm_to(r, fa, f_hand[0], f_hand[1])
    t_pts = arm_to(r, th, t_hand[0], t_hand[1]) if t_hand else arm_pts(r, th)

    def fan():
        _jes_fan(draw, f_pts[3], f_ang, spread, backs=r.back, k=fk)
        if p.idle and p.t == 2 and not r.back:
            tip = xform([(9.6, 0.0)], f_pts[3][0], f_pts[3][1], f_ang + spread * (fa if not d else d))[0]
            sparkle(draw, tip[0], tip[1], 2.2, (255, 246, 196))
        rig_hand_at(r, draw, fa, f_pts[3], JES_GLOVE)

    def loose():
        h = t_pts[3]
        if not fly:
            c = xform([(4.4, 0.0)], h[0], h[1], t_ang)[0]
            _jes_card(draw, c[0], c[1], t_ang, back=r.back != flipped, pip=2, turn=turn)
        rig_hand_at(r, draw, th, h, JES_GLOVE)

    def thrown():
        if not fly:
            return
        if whoosh:
            slash(draw, whoosh[0], whoosh[1], whoosh[2], whoosh[3][0], whoosh[3][1], JES_WHOOSH, width=2.6, rim=JES_WHOOSH_RIM)
        _jes_card(draw, fly[0], fly[1], fly[2], back=r.back, pip=2, k=fly[3])

    # --- behind him ---
    if r.back:
        thrown()                                                # flown on up the screen, beyond him
    elif d:
        _jes_arm(r, draw, fa, f_pts, limb_col(fa))
        fan()
    # --- legs and body ---
    for side in ((-1, 1) if not d else (-d, d)):
        col = limb_col(side)
        rig_legs(r, draw, col, col, sides=(side,), width=0.9, bare=True)
        _jes_shoe(r, draw, side, col, r.near(side))
    left, right = (JES_RED, JES_PURPLE) if not r.back else (JES_PURPLE, JES_RED)
    near_col = JES_RED if d > 0 else JES_PURPLE
    shape = torso_shape(r, None, r.hip_y + 1.6)
    if d:
        cel(draw, shape, near_col, sh=(1.5, 0.9), regions=[(Ell(r.hx, shape.pts[0][1] + 0.4, r.head_rx * 0.62, 2.3), shade(near_col))])
    else:
        cel(draw, shape, left, sh=(1.5, 0.9),
            regions=[(Poly([(cx, 0), (cx + 30, 0), (cx + 30, 64), (cx, 64)]), right),
                     (Ell(r.hx, shape.pts[0][1] + 0.4, r.head_rx * 0.62, 2.3), shade(left))])
    # a zigzag hem, and gold buttons down the front
    hem_y = r.hip_y + 1.6
    if not d:
        for i in range(5):
            x = cx - r.hip_w + (2 * r.hip_w) * (i + 0.5) / 5.0
            cel(draw, Poly([(x - 1.4, hem_y - 0.6), (x + 1.4, hem_y - 0.6), (x, hem_y + 1.6)]),
                (left if x < cx else right) if i != 2 else JES_GOLD, sh=None, lw=0.5)
    if r.front:
        for y in (sy + 2.6, sy + 5.6):
            cel(draw, Ell(cx, y, 0.9, 0.9), JES_GOLD, sh=None, lw=0.45)
    rig_belt(r, draw, JES_GOLD, buckle=JES_RED, y=r.waist_y + 0.6)
    if not d:
        _jes_arm(r, draw, fa, f_pts, limb_col(fa))
    _jes_arm(r, draw, th, t_pts, limb_col(th))
    _jes_collar(r, draw)
    # --- head --- (no ear in profile: beside the wink it reads as a monocle)
    head_skull(r, draw, SKIN, ears=not d)
    if not r.back:
        _jes_face(r, draw, p)
    _jes_hair(r, draw)
    _jes_cap(r, draw, flop)
    # --- in his hands, and in the air ---
    if arc:
        slash(draw, cx + th * 2.5, base - 18.5, 11.5, arc[0], arc[1], JES_WHOOSH, width=3.6, rim=JES_WHOOSH_RIM)
    if not d:
        fan()
    loose()
    if not r.back:
        thrown()


# ===================================================================
# VALKYRIE (54) -- winged helm, blond braid, feather wings, a spear
#
# A chooser of the slain in a fantasy MMO's dress for one: silver plate over
# blue (a cuirass, pauldrons rimmed in pale gold, bracers and greaves, a blue
# battle skirt hemmed in the same gold), the winged helm over her braid, and
# on her back a pair of real wings, which are her outline from every side and
# what tells her from the Paladin (gold plate, a white cape, a hammer in both
# hands, his helm's wings out sideways): hers are folded behind her standing
# and thrown open when she strikes. Her spear is taller than she is: an ash
# shaft, a winged collar of gold and a long leaf of steel.
# Standing, her wings lift and settle with her breath, the helm's feathers
# with them, and a glint runs up the spear's blade. To attack she draws the
# spear back level at her shoulder, her wings raised ("ready"), and drives it
# out to the full length of her arm with a step, her wings beaten wide and
# the game's gold flare on its point ("strike"). The roster's thrust.
# ===================================================================

from sprite_base import bez as _val_bez  # noqa: E402  (this block's own: the file's import list is shared)

# Steel a clear step darker than the feathers: the engine flattens the light
# end, and white wings on near-white armour were one pale shape.
VAL_STEEL = (164, 178, 206)
VAL_BLUE = (72, 122, 212)
VAL_HAIR = (250, 214, 120)
VAL_WING = (250, 250, 255)
VAL_POINT = (232, 238, 250)
VAL_BRAID = (240, 184, 84)
VAL_TRIM = (255, 234, 160)      # the pale gold that rims her plate and hems her skirt
VAL_PRIMARY = (196, 212, 244)   # the long feathers of her wings: blue-white under the white of the coverts
VAL_ASH = (170, 122, 82)        # the spear's shaft
VAL_EDGE = (150, 168, 208)      # the shaded face of its blade (a blade all of one white was lost on the helm's wing)
VAL_FLARE = (255, 232, 140)     # the flare the game flies its point in, and the air its thrust parts
VAL_FLARE_RIM = (214, 138, 30)
# hair that lies close, so the helm covers it; cut higher over her cheek in
# profile, where the long style's side lock came down over her near eye
VAL_STYLE = dict(HAIR_STYLES["long"], vol=1.2, back=12.0, side=10.0)
VAL_STYLE_SIDE = dict(VAL_STYLE, side=6.0)


def _val_helm_wing(draw, x, y, s, k=1.0, lean=0.0):
    """One wing of the helm: feathers standing up from its side and fanning
    out to `s`, leaning that way by `lean` degrees."""
    pts = [(0.0, -2.0), (0.4, 4.0), (1.6, 12.6), (3.2, 7.8), (5.2, 10.8), (5.6, 5.8), (8.0, 7.6), (7.0, 2.8), (5.0, -0.6),
           (2.4, -2.4)]
    c, sn = math.cos(math.radians(lean)), math.sin(math.radians(lean))
    cel(draw, Poly([(x + s * (u * c + v * sn) * k, y - (v * c - u * sn) * k) for (u, v) in pts]), VAL_WING, sh=(0.8, 0.8))


def _val_braid(draw, x0, y0, x1, y1, sway=0.0):
    """Her braid from (x0, y0) down to (x1, y1): the plaits as one bumpy mass a
    shade deeper than her loose hair, a blue bow on its end."""
    n = 6
    parts, mids = [], []
    for i in range(n):
        t = i / float(n - 1)
        x, y = x0 + (x1 - x0) * t + sway * t * t, y0 + (y1 - y0) * t
        parts.append(Ell(x + (0.5 if i % 2 else -0.5), y, 2.7 - 0.9 * t, 2.5 - 0.5 * t))
        mids.append((x, y))
    blob(draw, parts, VAL_BRAID, sh=(0.9, 0.9))
    for i in range(1, n):
        (ax, ay), (bx, by) = mids[i - 1], mids[i]
        mx, my, k = (ax + bx) / 2.0, (ay + by) / 2.0, (1 if i % 2 else -1)
        stroke(draw, [(mx - 1.3, my - 0.5 * k), (mx + 1.3, my + 0.5 * k)], 0.5, ink(VAL_BRAID))
    bx, by = x1 + sway, y1 + 2.0
    for k in (-1, 1):
        cel(draw, Poly([(bx, by), (bx + k * 3.0, by - 1.6), (bx + k * 3.0, by + 1.8)]), VAL_BLUE, sh=None, lw=0.6)
    cel(draw, Ell(bx, by, 1.1, 1.1), lit(VAL_BLUE, 0.8), sh=None, lw=0.5)


# A wing in a frame of its own (u out to its side, v up from its root on her shoulder blade): the
# leading edge from the root over the elbow to the wrist, five long feathers' tips from the outermost
# round to the innermost, and the trailing edge back to the root. Folded, and thrown open.
# (Its wrist stands as high as her cheek and out past her head: lower and closer in, all that
# showed of a folded wing head-on was its feathers' tips beside her hips, a skirt of leaves.)
_VAL_FOLDED = ((0.0, 2.0), (6.4, 9.6), (13.2, 13.4),
               (16.8, 6.6), (17.8, -2.0), (16.6, -10.4), (13.4, -16.6), (8.6, -19.4),
               (3.4, -10.0), (0.0, -5.0))
# how deep the edge is cut between two feathers' tips, folded (down its outer edge they lie close,
# and the edge is nearly smooth: cut as deep as an open wing's it was a ruff of spikes round her)
_VAL_NOTCH = (0.04, 0.06, 0.13, 0.19)
_VAL_OPEN = ((0.0, 2.0), (7.0, 9.6), (13.6, 13.6),
             (20.6, 15.4), (21.4, 8.6), (20.6, 1.8), (17.0, -4.4), (11.6, -8.4),
             (4.4, -6.0), (0.0, -5.0))


def _val_wing(draw, x, y, s, spread=0.0, beat=0.0, k=1.0, far=False):
    """One of her wings from its root at (x, y), out to side `s`: `spread` from 0 (folded down her
    back, its long feathers hanging) to 1 (thrown open), `beat` turning the whole of it about its
    root (below nought raised, above it brought down). White, shaded blue-white, a tier of coverts
    over the long feathers, their tips a scalloped edge with a line up between each pair."""
    a = math.radians(beat * 20.0)
    ca, sa = math.cos(a), math.sin(a)

    def at(u, v):
        u, v = u * k, v * k
        return (x + s * (u * ca + v * sa), y - (v * ca - u * sa))

    pts = [(f[0] + (o[0] - f[0]) * spread, f[1] + (o[1] - f[1]) * spread) for (f, o) in zip(_VAL_FOLDED, _VAL_OPEN)]
    root, elbow, wrist, tips, inner, foot = pts[0], pts[1], pts[2], pts[3:8], pts[8], pts[9]
    mid = ((wrist[0] + inner[0]) / 2.0, (wrist[1] + inner[1]) / 2.0)
    outline, notches = [root, elbow, wrist], []
    for i, t in enumerate(tips):
        outline.append(t)
        if i < len(tips) - 1:
            n = tips[i + 1]
            w = _VAL_NOTCH[i] + (0.2 - _VAL_NOTCH[i]) * spread
            notch = ((t[0] + n[0]) / 2.0 * (1.0 - w) + mid[0] * w, (t[1] + n[1]) / 2.0 * (1.0 - w) + mid[1] * w)
            outline.append(notch)
            notches.append(notch)
    outline += [inner, foot]
    white, blue = (VAL_WING, VAL_PRIMARY) if not far else (shade(VAL_WING, 0.7), shade(VAL_PRIMARY, 0.7))
    line = ink(blue)
    cel(draw, Poly([at(*q) for q in outline]), white, sh=(1.3, 1.3), tone=blue, line_color=line)
    for n in notches:
        stroke(draw, [at(*n), at(n[0] * 0.45 + mid[0] * 0.55, n[1] * 0.45 + mid[1] * 0.55)], 0.5, line)
    # the coverts: the wing's own shape again, smaller, along its leading edge, in white
    hub = (root[0] * 0.4 + wrist[0] * 0.6, root[1] * 0.4 + wrist[1] * 0.6)
    cov = [root, elbow, wrist] + [(hub[0] + (q[0] - hub[0]) * 0.56, hub[1] + (q[1] - hub[1]) * 0.56) for q in outline[3:-2]] + \
        [(inner[0] * 0.7 + foot[0] * 0.3, inner[1] * 0.6 + root[1] * 0.4), (foot[0], (foot[1] + root[1]) / 2.0)]
    cel(draw, Poly([at(*q) for q in cov]), white, sh=(0.7, 0.7), tone=blue, lw=0.6, line_color=line)


def _val_spear(draw, butt, tip, k=1.0, glint=None):
    """Her spear from its butt to the very point of its blade, wherever the two are: an ash shaft
    with a gold spike on its butt, a winged collar of gold, and a long leaf of steel (`k` its
    size: it is bigger coming at us, and the shaft is whatever length is left). `glint` (0 to 1)
    puts a twinkle that far up the blade."""
    (bx, by), (tx, ty) = butt, tip
    ln = math.hypot(tx - bx, ty - by) or 1.0
    ang = math.degrees(math.atan2(ty - by, tx - bx))

    def at(pts):
        return xform(pts, bx, by, ang)

    hl, w = 8.6 * k, 2.7 * k
    L = ln - hl
    if L > 2.0:
        cel(draw, Limb(at([(0.0, 0.0), (L + 0.6, 0.0)]), [1.15, 1.15], cap0=True), VAL_ASH, sh=None, lw=0.7)
        cel(draw, Poly(at([(-2.4, 0.0), (0.8, -1.4), (0.8, 1.4)])), VAL_TRIM, sh=None, lw=0.5)
    # which face of the blade is away from the light (upper left)
    (n0x, n0y), (n1x, n1y) = at([(0.0, 0.0), (0.0, 1.0)])
    j = 1.0 if (n1x - n0x) + (n1y - n0y) >= 0 else -1.0
    leaf = [(L, -0.9 * k), (L + hl * 0.4, -w), (L + hl, 0.0), (L + hl * 0.4, w), (L, 0.9 * k)]
    dark = [(L, 0.0), (L + hl, 0.0), (L + hl * 0.4, j * w), (L, j * 0.9 * k)]
    cel(draw, Poly(at(leaf)), VAL_POINT, sh=None, lw=0.8, regions=[(Poly(at(dark)), VAL_EDGE)])
    for q in (-1, 1):
        cel(draw, Poly(at([(L - 2.6 * k, q * 1.0), (L - 1.0 * k, q * 4.0 * k), (L + 1.0 * k, q * 1.0)])), GOLD, sh=None, lw=0.5)
    cel(draw, Poly(at([(L - 2.8 * k, -1.5 * k), (L + 0.7 * k, -1.5 * k), (L + 0.7 * k, 1.5 * k), (L - 2.8 * k, 1.5 * k)])), VAL_TRIM,
        sh=None, lw=0.6)
    if glint is not None:
        g = at([(L + hl * (0.22 + 0.5 * glint), -j * w * 0.3)])[0]
        sparkle(draw, g[0], g[1], 2.3, (255, 255, 255))


def _val_thrust(draw, foot, ang, length=9.0):
    """The air a thrust parts, behind the blade whose foot is at `foot`, driven along `ang`: a
    line down either side of the shaft, in the gold of the game's flare, rimmed to hold on snow."""
    for v in (-3.4, 3.4):
        line = xform([(-length, v), (-1.0, v * 0.85)], foot[0], foot[1], ang)
        stroke(draw, line, 1.9, VAL_FLARE_RIM)
        stroke(draw, line, 1.0, VAL_FLARE)


def _val_greaves(r, draw):
    """A steel shin plate on each leg, a pale knee on it: the thighs over them are blue."""
    for side in ((-1, 1) if not r.d else (-r.d, r.d)):
        (hx0, hy0), (fx, fy) = r.hip(side), r.foot(side)
        near = r.near(side)
        a = (hx0 + (fx - hx0) * 0.44, hy0 + (fy - hy0) * 0.44)
        b = (hx0 + (fx - hx0) * 0.96, hy0 + (fy - hy0) * 0.96 - 1.0)
        cel(draw, Limb([a, b], [2.9, 2.5]), VAL_STEEL if near else shade(VAL_STEEL, 0.6), sh=(0.7, 0.0),
            hi=(0.6, 0.0) if near else None, lw=0.8)
        cel(draw, Ell(a[0] + r.d * 0.4, a[1] - 0.1, 1.8, 1.3), VAL_TRIM if near else shade(VAL_TRIM, 0.6), sh=None, lw=0.6)


def _val_arm(r, draw, side, pts):
    """A blue sleeve and a steel bracer from the elbow to the wrist: the gauntlet is drawn apart,
    over whatever it holds."""
    s, e, w, _ = pts
    near = r.near(side)
    cel(draw, Limb([s, e, w], [2.3, 2.1, 1.9]), VAL_BLUE if near else shade(VAL_BLUE, 0.6), sh=(0.8, 0.4))
    cel(draw, Limb([((e[0] + w[0]) / 2.0, (e[1] + w[1]) / 2.0), w], [2.5, 2.3]), VAL_STEEL if near else shade(VAL_STEEL, 0.6),
        sh=(0.5, 0.3), lw=0.8)


def _val_helm(r, draw, lift=0.0):
    """The winged helm: a steel cap with a gold ridge and a band of gold along its brow, a blue
    stone in the band, and a wing of white feathers standing off each side (in profile the near
    one, swept back). `lift` raises the feathers' tips, with her breath."""
    hx, hy, rx, ry, d = r.hx, r.head_cy, r.head_rx, r.head_ry, r.d
    kx = hx - d * 0.4
    if not d:
        for s in (-1, 1):
            _val_helm_wing(draw, hx + s * (rx + 0.4), hy - 6.0 - lift * 0.3, s, 1.08, lean=-lift * 3.0)
    dome = arc_pts(kx, hy - 0.8, rx + 2.0, ry + 1.9, 182, 358, 26)
    cel(draw, Poly(dome + [(kx + rx + 2.1, hy - 2.2), (kx - rx - 2.1, hy - 2.2)]), VAL_STEEL, sh=(1.4, 1.0), hi=(0.8, 0.8))
    if not r.back:
        stroke(draw, [(hx + d * 3.0, hy - ry - 1.0), (hx + d * 3.0, hy - 3.6)], 1.5, GOLD)
    cel(draw, RRect(kx - rx - 2.3, hy - 4.4, kx + rx + 2.3, hy - 1.9, 0.8), GOLD, sh=(0.0, 0.7))
    if not r.back:
        gem(draw, hx + d * 3.0, hy - 3.2, 1.7, VAL_BLUE)
    if d:
        # in profile the near wing, on the side of the helm and swept back
        _val_helm_wing(draw, hx - d * 2.6, hy - 3.4 - lift * 0.3, -d, 1.12, lean=32.0 - lift * 3.0)


def draw_valkyrie(draw, ox, oy, direction, frame):
    r = rig(ox, oy, direction, frame, build=1.06, head=0.96, main=0)     # she places her own arms
    p, d, cx = r.pose, r.d, r.cx
    b, base, sy = r.breath, r.base_y, r.sh_y
    hx, hy, rx, ry = r.hx, r.head_cy, r.head_rx, r.head_ry
    hs = _hold_side(r)                    # the spear's hand: her right, and in profile the near one
    fs = -hs
    # her wings: folded, stirring as she breathes and beating a little as she walks; raised to
    # strike, and beaten wide and down in the blow
    if p.ready:
        spread, beat = 0.6, -0.55
    elif p.strike:
        spread, beat = 1.0, 0.3
    elif p.idle:
        spread, beat = 0.05 * p.t, -0.1 * p.t
    else:
        spread, beat = (0.0, 0.16, 0.0, 0.16)[frame], (0.0, -0.2, 0.0, -0.2)[frame]
    glint = (None, 0.2, 0.75)[p.t] if p.idle else None
    k, free, flare, thrust, level = 1.0, None, None, None, None
    if d:
        if p.ready:
            # drawn back level at her shoulder, most of it behind her; her far hand out along the shaft
            y0 = base - 19.4
            butt, tip = (cx - d * 22.0, y0 + 0.5), (cx + d * 12.0, y0 - 0.3)
            hand, free = (cx - d * 5.6, y0 + 0.3), (cx + d * 5.8, y0 + 0.2)
        elif p.strike:
            # driven out to the length of her arm: the same grip, the point at the tile's edge
            y1 = base - 18.6
            butt, tip = (cx - d * 9.6, y1 + 0.4), (cx + d * 24.2, y1)
            hand, free = (cx + d * 8.8, y1 + 0.1), (cx - d * 8.4, base - 15.2)
            flare = (cx + d * 17.6, y1, 5.6)
        else:
            # carried at her hip, its point up ahead of her (that hand keeps still as she walks)
            butt, tip = (cx - d * 13.6, base - 5.0), (cx + d * 18.2, base - 19.6 - b * 0.8)
            hand = ((butt[0] + tip[0]) / 2.0, (butt[1] + tip[1]) / 2.0)
    elif p.ready:
        # couched over her shoulder like a javelin, its point at us (or away) and a little down
        if r.back:
            butt, tip, k = (cx + hs * 12.0, base - 10.0), (cx + hs * 15.0, base - 47.0), 0.9
            hand = (cx + hs * 12.9, base - 23.4)
        else:
            butt, tip, k = (cx + hs * 17.0, base - 44.0), (cx + hs * 8.4, base - 8.5), 1.2
            hand = (cx + hs * 12.3, base - 24.6)
        free = (cx - hs * 10.8, base - 14.2)
    elif p.strike and r.back:
        # thrust away up the screen: what shows is its point out past her head, and the flare on it
        butt, tip, k = (cx + hs * 9.8, base - 13.0), (cx + hs * 16.6, base - 42.0), 0.86
        hand, free = (cx + hs * 11.4, base - 20.4), (cx - hs * 11.4, base - 15.4)
        flare = (cx + hs * 15.2, base - 35.4, 5.4)
    elif p.strike:
        # thrust at us: seen end on, the blade big and low before her
        butt, tip, k = (cx + hs * 8.8, base - 25.0), (cx + hs * 4.4, base - 1.6), 1.45
        hand, free = (cx + hs * 6.6, base - 14.6), (cx - hs * 11.6, base - 16.4)
        flare = (cx + hs * 5.8, base - 12.6, 8.0)
    else:
        # upright beside her, its butt on the ground and its blade over her head
        butt, tip = (cx + hs * 13.4, base - 2.6), (cx + hs * 16.0, base - 55.6 - b * 0.6)
        t = 0.21 + b * 0.008
        hand = (butt[0] + (tip[0] - butt[0]) * t, butt[1] + (tip[1] - butt[1]) * t)
    s_pts = arm_to(r, hs, hand[0], hand[1])
    f_pts = arm_to(r, fs, free[0], free[1]) if free else arm_pts(r, fs)

    def wings(sides):
        for s in sides:
            if d:
                _val_wing(draw, cx - d * (3.0 if s == -d else 1.2), sy + (1.0 if s == -d else -0.4), -d, spread, beat,
                          k=0.95 if s == -d else 0.9, far=s != -d)
            else:
                _val_wing(draw, cx + s * 3.0, sy + 1.0, s, spread, beat)

    def weapon():
        if flare:
            burst(draw, flare[0], flare[1], flare[2], VAL_FLARE, points=8, rot=22.5, rim=VAL_FLARE_RIM, fat=1.6)
        if thrust:
            _val_thrust(draw, thrust[0], thrust[1])
        _val_spear(draw, butt, tip, k, glint=glint)
        rig_hand_at(r, draw, hs, s_pts[3], VAL_STEEL)

    # --- behind her ---
    if not r.back:
        wings((d, -d) if d else (-1, 1))
    rig_hair(r, draw, VAL_HAIR, VAL_STYLE, layer="back")
    if d:
        _val_arm(r, draw, fs, f_pts)
        rig_hand_at(r, draw, fs, f_pts[3], VAL_STEEL)
    # --- legs and body ---
    rig_legs(r, draw, VAL_BLUE, VAL_STEEL)
    _val_greaves(r, draw)
    rig_torso(r, draw, VAL_STEEL)
    skirt = rig_robe(r, draw, VAL_BLUE, top=r.waist_y + 0.6, hem=r.hip_y + 4.6, flare=2.6, split=True)
    _robe_band(draw, skirt, r.hip_y + 2.4, VAL_TRIM, ink(VAL_BLUE))
    if r.front:
        # the cuirass's collar, in the trim, and a line down its middle
        stroke(draw, _val_bez((cx - 3.8, sy - 0.2), (cx, sy + 2.6), (cx + 3.8, sy - 0.2), 6), 1.0, VAL_TRIM)
        stroke(draw, [(cx, sy + 3.4), (cx, r.waist_y)], 0.6, shade(VAL_STEEL, 1.3))
    rig_belt(r, draw, GOLD, buckle=VAL_BLUE)
    if not d:
        _val_arm(r, draw, fs, f_pts)
    _val_arm(r, draw, hs, s_pts)
    if d:
        pauldron(r, draw, d, VAL_STEEL, trim=VAL_TRIM, size=0.95)
    else:
        for side in (-1, 1):
            pauldron(r, draw, side, VAL_STEEL, trim=VAL_TRIM, size=0.95, drop=1.0, out=1.4)
    if r.back:
        wings((-1, 1))                                          # ...and over her back and arms from behind
    # --- head ---
    rig_head(r, draw, SKIN, hair=VAL_HAIR, style=VAL_STYLE_SIDE if d else VAL_STYLE, eye_color=(70, 130, 210),
             expression="open" if p.strike else "set", mood="sharp", hat=True, ears=not d)
    _val_helm(r, draw, lift=(p.t if p.idle else (1.5 if p.acting else 0.0)))
    # the braid, down her back
    if r.back:
        _val_braid(draw, hx, hy + 1.4, hx + 0.4, hy + 15.6, sway=r.ph * 1.4 if p.kind == "walk" else r.wind * 1.2)
    elif d:
        _val_braid(draw, hx - d * (rx - 0.2), hy + 2.6, cx - d * 8.0, sy + 5.4, sway=-d * abs(r.wind) * 1.6)
    # --- in her hands ---
    weapon()
    if not d:
        rig_hand_at(r, draw, fs, f_pts[3], VAL_STEEL)


# ===================================================================
# WARLOCK (55) -- pact horns, a fire nobody else's is, a floating grimoire
#
# The fel caster of a fantasy MMO: curling horns, black hair and a pale
# smirk, a long coat near black with a wine tabard down its front and a sigil
# alight on its back, shoulder pads of wine leather rimmed in gold with a
# gold spike off each, and his two foci: a grimoire that floats open beside
# him, its pages lit, and a tongue of violet fire cupped in his other hand
# (the Necromancer's is a green soul on a staff under a hood, the
# Pyromancer's his own hair: this one is violet, and held).
# Standing, the fire leans and gutters, the book rides his breath and a leaf
# of it lifts and turns, and the sigils on him swell and dim. To attack he
# draws the fire back and up, where it gathers into a ball in a ring, the
# book ablaze under his other hand ("ready"), and hurls it: the game's own
# death bolt, an orb of violet in the ring it passes through, on a tail of
# his fire, his hand empty behind it ("strike").
# ===================================================================

from sprite_base import comet as _wlk_comet  # noqa: E402  (this block's own: the file's import list is shared)

# He stays dark: black hair, a near-black violet coat. The horns are a dark
# wine so they are horn and not hair, and so are the tabard and the shoulder
# pads, which is what tells his purple from the Necromancer's; the trim is
# wide enough to stay gold.
WLK_COAT = (66, 44, 88)
WLK_LINING = (128, 72, 184)
WLK_TRIM = (232, 188, 84)
WLK_FIRE = ((140, 60, 220), (190, 110, 255), (240, 214, 255))
WLK_HORN = (112, 44, 62)
WLK_HAIR = (40, 34, 54)
WLK_SKIN = (226, 214, 228)
WLK_WINE = (150, 40, 68)        # the tabard and the shoulder pads
WLK_RIM = (62, 20, 122)         # the line round his fire's flashes, and the orb's dark rim
WLK_RING = (224, 196, 255)      # the ring the bolt flies in
WLK_COVER = (120, 38, 62)       # the grimoire's boards
WLK_PAGE = (248, 238, 212)
WLK_PAGE_SH = (226, 212, 188)
WLK_WRIT = (150, 126, 110)
# his hair in profile: the swept style's long lock came down over the eye nearer us
WLK_STYLE_SIDE = dict(HAIR_STYLES["swept"], fringe=((0.02, 3.0), (0.42, 3.6), (0.84, 2.6)), sweep=0.5)


def _wlk_horn(draw, x, y, s, near=True, side_on=False):
    """A pact horn from its root. Head-on it goes out to side `s`, up, and
    curls back in over the head; from the side that curl is seen edge-on, a
    tall spike swept back (`s` is then the way back)."""
    if side_on:
        path = bez((x, y), (x + s * 6.4, y - 4.6), (x + s * 1.6, y - 12.6), 9)
    else:
        path = bez((x, y), (x + s * 5.6, y - 1.6), (x + s * 5.2, y - 8.0), 5) + \
            bez((x + s * 5.2, y - 8.0), (x + s * 4.9, y - 12.8), (x + s * 1.0, y - 12.6), 5)[1:]
    n = len(path) - 1
    widths = [3.0 * (1.0 - i / float(n)) ** 0.8 + 0.35 for i in range(n + 1)]
    col = WLK_HORN if near else shade(WLK_HORN, 1.0)
    cel(draw, Limb(path, widths), col, sh=(0.7, 0.5))
    if near:
        # two ridges across it
        for i in (n * 3 // 10, n * 6 // 10):
            (ax, ay), (bx, by) = path[i - 1], path[i + 1]
            ln = math.hypot(bx - ax, by - ay) or 1.0
            nx, ny = -(by - ay) / ln * widths[i] * 0.85, (bx - ax) / ln * widths[i] * 0.85
            px, py = path[i]
            stroke(draw, [(px - nx, py - ny), (px + nx, py + ny)], 0.6, shade(col, 1.6))


def _wlk_collar(r, draw):
    """The coat's high collar, lined in the violet of his fire: one fin out behind the neck in
    profile, and from behind a band standing round his nape, edged in gold. (Head-on it is behind
    his cheeks: the fins it had there are the shoulder spikes' now.)"""
    hx, hy, d, y, cx = r.hx, r.head_cy, r.d, r.sh_y, r.cx
    if r.back:
        top = [(hx - 12.8, hy + 3.4), (hx - 9.6, hy + 6.2), (hx - 4.8, hy + 8.0), (hx, hy + 8.6), (hx + 4.8, hy + 8.0),
               (hx + 9.6, hy + 6.2), (hx + 12.8, hy + 3.4)]
        wall = Poly(top + [(hx + 12.2, hy + 8.4), (hx + 8.6, y + 1.2), (hx + 6.0, y + 1.8), (hx - 6.0, y + 1.8), (hx - 8.6, y + 1.2),
                           (hx - 12.2, hy + 8.4)])
        cel(draw, wall, WLK_COAT, sh=(1.2, 1.0))
        stroke(draw, [(x, yy + 0.7) for (x, yy) in top], 0.9, WLK_TRIM)
    elif d:
        fin = Poly([(cx + d * 3.0, y - 0.2), (cx - d * 1.8, y - 3.0), (hx - d * 8.6, hy + 6.4), (hx - d * 13.0, hy + 4.4),
                    (hx - d * 12.2, hy + 8.6), (cx - d * 5.8, y + 1.0), (cx - d * 1.0, y + 1.6)])
        cel(draw, fin, WLK_COAT, sh=(1.0, 0.8), regions=[(Poly([(hx - d * 8.6, hy + 6.4), (hx - d * 13.0, hy + 4.4),
                                                                (hx - d * 12.2, hy + 8.6), (hx - d * 9.0, hy + 8.2)]), WLK_LINING)])


def _wlk_book(draw, x, y, k=1.0, light=0.0, leaf=0, flash=False):
    """The grimoire, floating open about (x, y): wine boards, two pages, his sign on one and
    writing on the other, in a light of its own. `light` (0 to 2) swells that light, `flash` sets
    rays off behind it (the page being read out), and `leaf` lifts a page off the spine: 1 one
    way, 2 the other (it turns as he stands)."""
    def P(pts):
        return Poly([(x + u * k, y + v * k) for (u, v) in pts])

    if flash:
        burst(draw, x, y - 0.6 * k, 9.4 * k, WLK_FIRE[1], points=8, rot=22.5, core=WLK_FIRE[2], rim=WLK_RIM, fat=1.5)
    glow(draw, x, y, (8.4 + light * 1.1) * k, WLK_FIRE[1], 0.5 + light * 0.2)
    cel(draw, P([(-6.6, -3.9), (0.0, -2.7), (6.6, -3.9), (6.6, 3.4), (0.0, 4.6), (-6.6, 3.4)]), WLK_COVER, sh=(0.5, 0.5))
    cel(draw, P([(-5.6, -3.5), (0.0, -2.3), (5.6, -3.5), (5.6, 2.4), (0.0, 3.6), (-5.6, 2.4)]), WLK_PAGE, sh=None, lw=0.5,
        regions=[(P([(0.0, -2.3), (5.6, -3.5), (5.6, 2.4), (0.0, 3.6)]), WLK_PAGE_SH)])
    stroke(draw, [(x, y - 2.0 * k), (x, y + 3.3 * k)], 0.5, WLK_WRIT)
    star(draw, x + 2.9 * k, y - 0.1 * k, 2.0 * k, WLK_FIRE[0], points=5)
    for v in (-1.0, 0.7):
        stroke(draw, [(x - 4.4 * k, y + (v - 0.6) * k), (x - 1.4 * k, y + v * k)], 0.5, WLK_WRIT)
    if leaf:
        a = 1.0 if leaf == 1 else -1.0
        cel(draw, P([(0.0, -2.3), (a * 3.0, -6.0), (a * 4.2, -0.6), (0.0, 3.4)]), WLK_PAGE, sh=None, lw=0.5)
    # a ribbon out of its foot, in the violet of his fire
    cel(draw, P([(-0.7, 4.2), (0.7, 4.2), (1.0, 7.2), (0.0, 6.2), (-1.0, 7.2)]), WLK_LINING, sh=None, lw=0.5)


def _wlk_orb(draw, x, y, rad, tail=None, crown=None, flash=False):
    """His death bolt as the game flies it: an orb of violet, dark at its rim and hot at its
    heart, in a tilted ring it passes through. `tail` is (heading, length): the fire it trails,
    flying. `crown` is the lean of the tongues of fire still standing off it, while it gathers
    over his palm. `flash` sets rays off behind it."""
    if flash:
        burst(draw, x, y, rad + 4.6, WLK_FIRE[1], points=8, rot=22.5, core=WLK_FIRE[2], rim=WLK_RIM, fat=1.5)
    if tail:
        _wlk_comet(draw, x, y, tail[0], tail[1] + rad, rad * 0.82, WLK_FIRE, rim=WLK_RIM)
    if crown is not None:
        flame(draw, x, y + rad * 0.6, rad * 2.2, rad * 3.0, WLK_FIRE, sway=crown)
    ring = xform(arc_pts(0.0, 0.0, rad * 1.42, rad * 0.5, 0, 360, 28), x, y, -22.0)
    far, near = ring[14:], ring[:15]
    stroke(draw, far, 1.5, WLK_RIM)
    stroke(draw, far, 0.8, WLK_RING)
    Ell(x, y, rad + 0.7, rad + 0.7).draw(draw, fill=WLK_RIM)
    Ell(x, y, rad, rad).draw(draw, fill=WLK_FIRE[0])
    Ell(x - rad * 0.1, y - rad * 0.1, rad * 0.66, rad * 0.66).draw(draw, fill=WLK_FIRE[1])
    Ell(x - rad * 0.2, y - rad * 0.22, rad * 0.32, rad * 0.32).draw(draw, fill=WLK_FIRE[2])
    stroke(draw, near, 1.5, WLK_RIM)
    stroke(draw, near, 0.8, WLK_RING)


def _wlk_sigil(draw, x, y, k=1.0, light=0.0):
    """His sign in lines of light: a ring and a point down through it. On the back of his coat."""
    glow(draw, x, y, (5.2 + light * 0.9) * k, WLK_FIRE[1], 0.55 + light * 0.2)
    col = mix(WLK_FIRE[1], WLK_FIRE[2], 0.25 + light * 0.2)
    stroke(draw, arc_pts(x, y, 3.3 * k, 3.3 * k, 0, 360, 18), 0.9, col)
    stroke(draw, [(x - 2.9 * k, y - 1.7 * k), (x + 2.9 * k, y - 1.7 * k), (x, y + 3.3 * k), (x - 2.9 * k, y - 1.7 * k)], 0.8, col)


def _wlk_arm(r, draw, side, pts):
    """A coat sleeve, wide at the wrist, and its gold cuff: the hand is drawn apart."""
    s, e, w, _ = pts
    near = r.near(side)
    cel(draw, Limb([s, e, w], [2.2, 2.3, 2.7]), WLK_COAT if near else shade(WLK_COAT, 0.6), sh=(0.8, 0.4))
    cel(draw, Ell(w[0], w[1] + 0.2, 2.6, 1.1), WLK_TRIM if near else shade(WLK_TRIM, 0.6), sh=None, lw=0.6)


def _wlk_pad(r, draw, side):
    """A shoulder pad of wine leather rimmed in gold, and the gold spike that stands off it."""
    sx, sy = r.shoulder(side)
    d = r.d
    if d:
        px, py, out = sx - d * 0.8, sy + 0.8, -d
    else:
        px, py, out = sx + side * 3.4, sy - 0.8, side
    spike = bez((px - out * 0.6, py - 1.0), (px + out * 4.6, py - 2.0), (px + out * 6.4, py - 10.2), 5)
    cel(draw, Limb(spike, [2.4, 2.3, 2.0, 1.5, 0.9, 0.3]), WLK_TRIM if r.near(side) else shade(WLK_TRIM, 0.6), sh=(0.5, 0.3), lw=0.7)
    pauldron(r, draw, side, WLK_WINE, trim=WLK_TRIM, size=1.02, tiers=1, drop=0.8 if not d else None, out=1.5 if not d else None)


def draw_warlock(draw, ox, oy, direction, frame):
    r = rig(ox, oy, direction, frame, build=1.06, main=0)       # he places his own arms
    p, d, cx = r.pose, r.d, r.cx
    b, base, sy = r.breath, r.base_y, r.sh_y
    hx, hy, rx, ry = r.hx, r.head_cy, r.head_rx, r.head_ry
    hs = _hold_side(r)                    # the hand with the fire: his right, and in profile the near one
    fs = -hs
    walk = p.kind == "walk"
    bob = (0.0, -0.6, -1.0, -0.6)[frame] if walk else -b * 1.3     # the book rides his stride, and his breath
    lean = (0.0, 1.0, 0.0, -1.0)[frame] if walk else (0.0, 0.9, -0.7)[p.t]     # the way the fire leans
    tall = (0.0, 1.0, 0.0, 1.0)[frame] if walk else (0.0, 0.8, 1.7)[p.t]
    leaf = 0 if not p.idle else p.t
    light = float(p.t) if p.idle else (2.0 if p.ready else (1.2 if p.strike else 0.0))
    orb, bolt, at_us = None, None, None
    if d:
        # in profile the book floats before him, under his far hand, and the fire is in the hand behind
        book = (cx + d * 13.8, base - 14.4 + bob)
        if p.ready:
            hand, orb = (cx - d * 8.8, base - 14.2), (cx - d * 11.4, base - 20.0, 4.3)
            free, book = (cx + d * 9.2, base - 20.4), (cx + d * 14.2, base - 16.2)
        elif p.strike:
            hand, bolt = (cx + d * 9.4, base - 20.2), (cx + d * 19.6, base - 20.6, 0.0 if d > 0 else 180.0, 3.4, 6.5)
            free, book = (cx + d * 6.4, base - 13.4), (cx + d * 11.6, base - 9.2)
        else:
            hand = (cx - d * 8.6, base - 13.2 - b * 0.4)
            free = (cx + d * 8.6, base - 18.6 - b * 0.4)
    else:
        book = (cx + fs * 14.4, base - 19.0 + bob)
        if p.ready:
            hand, orb = (cx + hs * 12.4, base - 23.6), (cx + hs * 15.8, base - 30.6, 4.3)
            free, book = (cx + fs * 10.0, base - 15.2), (cx + fs * 14.2, base - 22.0)
        elif p.strike and r.back:
            # thrown away up the screen: the bolt gone on past his head
            hand, bolt = (cx + hs * 10.8, base - 20.0), (cx + hs * 19.8, base - 38.8, -90.0 - hs * 8.0, 3.3, 5.0)
            free, book = (cx + fs * 10.8, base - 13.6), (cx + fs * 15.2, base - 16.0)
        elif p.strike:
            # thrown at us: seen end on, low before him and big
            hand, at_us = (cx + hs * 6.4, base - 13.8), (cx + hs * 8.0, base - 10.2, 5.4)
            free, book = (cx + fs * 11.2, base - 15.0), (cx + fs * 15.2, base - 16.0)
        else:
            hand = (cx + hs * 12.6, base - 13.0 - b * 0.4)
            free = (cx + fs * 10.4, base - 13.2 - b * 0.3)
    h_pts = arm_to(r, hs, hand[0], hand[1])
    f_pts = arm_to(r, fs, free[0], free[1])

    def grimoire():
        _wlk_book(draw, book[0], book[1], 1.0, light=light, leaf=leaf, flash=p.ready)

    def fire():
        h = h_pts[3]
        if orb:
            _wlk_orb(draw, orb[0], orb[1], orb[2], crown=-0.8 * (d or hs), flash=True)
        elif not p.strike:
            glow(draw, h[0], h[1] - 5.0, 6.4 + tall * 0.5, WLK_FIRE[1], 0.55)
            flame(draw, h[0] + (hs * 0.4 if not d else -d * 0.4), h[1] - 1.6, 8.0, 11.2 + tall, WLK_FIRE, sway=lean)
        rig_hand_at(r, draw, hs, h, WLK_SKIN)

    # --- behind him ---
    if r.back and bolt:
        _wlk_orb(draw, bolt[0], bolt[1], bolt[3], tail=(bolt[2], bolt[4]))
    if d:
        _wlk_horn(draw, hx + d * 3.6, hy - ry + 2.8, -d, near=False, side_on=True)
        _wlk_arm(r, draw, fs, f_pts)
        rig_hand_at(r, draw, fs, f_pts[3], WLK_SKIN)
    # --- the coat ---
    rig_legs(r, draw, shade(WLK_COAT, 1.0), (40, 34, 50))
    robe = rig_robe(r, draw, WLK_COAT, flare=2.8)
    sway = r.wind * 0.8
    hem = base - 2.6
    if d:
        tab = Poly([(cx + d * 2.2 + r.lean * 0.8, sy - 1.0), (cx + d * 8.0, sy - 1.0), (cx + d * 9.6 + sway * d, hem + 1.0),
                    (cx + d * 2.4 + sway * d, hem + 1.0)])
        clipped(draw, robe, lambda l: cel(l, tab, WLK_WINE, sh=(0.8, 0.0), lw=0.7))
    elif not r.back:
        tab = Poly([(cx - 2.3, sy - 1.6), (cx + 2.3, sy - 1.6), (cx + 3.6 + sway, hem + 1.0), (cx - 3.6 + sway, hem + 1.0)])
        clipped(draw, robe, lambda l: cel(l, tab, WLK_WINE, sh=(0.8, 0.0), lw=0.7))
    _robe_band(draw, robe, base - 5.6, WLK_TRIM, ink(WLK_COAT))
    rig_belt(r, draw, shade(WLK_COAT, 1.6), buckle=WLK_TRIM)
    if r.back:
        _wlk_sigil(draw, cx + sway * 0.4, sy + 8.2, 1.0, light=light)
    if not d:
        _wlk_arm(r, draw, fs, f_pts)
    _wlk_arm(r, draw, hs, h_pts)
    for side in ((-1, 1) if not d else (d,)):
        _wlk_pad(r, draw, side)
    # --- his head, and the horns ---
    rig_head(r, draw, WLK_SKIN, hair=WLK_HAIR, style=WLK_STYLE_SIDE if d else "swept", eye_color=(190, 90, 255),
             expression="open" if p.strike else "smirk",
             mood="sharp", blush=False, ears=not d)
    # curling pact horns: one either side head-on; in profile the near one, on the side of his head
    if d:
        _wlk_horn(draw, hx - d * 1.0, hy - ry + 3.8, -d, side_on=True)
    else:
        for s in (-1, 1):
            _wlk_horn(draw, hx + s * (rx - 3.6), hy - ry + 2.8, s)
    _wlk_collar(r, draw)
    # --- his book and his fire ---
    grimoire()
    if not d:
        rig_hand_at(r, draw, fs, f_pts[3], WLK_SKIN)
    if at_us:
        rig_hand_at(r, draw, hs, h_pts[3], WLK_SKIN)
        _wlk_orb(draw, at_us[0], at_us[1], at_us[2], flash=True)
    else:
        fire()
    if bolt and not r.back:
        _wlk_orb(draw, bolt[0], bolt[1], bolt[3], tail=(bolt[2], bolt[4]))


# ===================================================================
# INQUISITOR (56) -- a tall buckled hat, a long coat, a holy chain
#
# The church's hunter, as a fantasy MMO dresses one: the tall capotain with
# its gold buckle (his outline, and half again as tall as the Plague Doctor's
# hat), a long grey coat hemmed in red, and over its shoulders now a short
# crimson mantle edged in gold, the order's gold cross on its back, the white
# falling collar lying on it; a little book of the law hangs from his belt.
# In his fist is the chain, a gold cross on its end.
# Standing, the cross swings on its chain and catches the light, and the book
# at his hip stirs. To attack he whirls the chain up and back, his free hand
# thrown out at the accused ("ready"), and lashes it out taut, the cross on
# its end ablaze: the star of gold the game then flies as his holy bolt, and
# the chain his other two attacks are ("strike").
# ===================================================================

# He is the grey one and stays grey: what reads at game size is the hat, and
# then the things that are not grey, each drawn big enough to be a colour and
# not a line: the crimson mantle and the red of his belt and hem, the white
# falling collar, and the chain in his fist with its gold cross.
INQ_COAT = (84, 78, 92)
INQ_RED = (178, 40, 48)
INQ_COLLAR = (246, 246, 250)
INQ_CHAIN = (176, 182, 202)
INQ_HAT = (48, 44, 54)
INQ_HAIR = (104, 82, 68)
INQ_BOOT = (92, 64, 50)
INQ_TRIM = (244, 204, 96)       # the gold of the mantle's edge and its cross, the buckles, the cross on the chain
INQ_HOLY = (255, 234, 132)      # the cross ablaze: the game's holy gold, on a rim that holds on snow and sand
INQ_HOLY_RIM = (160, 96, 22)
INQ_BOOK = (128, 84, 58)        # the book at his belt
# his hair in profile: under a hat the kit's short style drops its fringe over the eye nearer us
INQ_STYLE_SIDE = dict(HAIR_STYLES["short"], fringe=((0.14, 2.6), (0.56, 2.4), (0.88, 1.8)), sweep=0.4)


def _inq_cross(draw, x, y, s, ang=90.0):
    """The gold cross about (x, y), where its arms meet, its foot along `ang` (90 hanging down):
    wherever the chain's end has swung it."""
    pts = [(-1.0, -0.3), (-0.3, -0.3), (-0.3, -0.8), (0.3, -0.8), (0.3, -0.3), (1.25, -0.3), (1.25, 0.3), (0.3, 0.3), (0.3, 0.8),
           (-0.3, 0.8), (-0.3, 0.3), (-1.0, 0.3)]
    cel(draw, Poly(xform([(u * s, v * s) for (u, v) in pts], x, y, ang)), INQ_TRIM, sh=None, lw=0.6)


def _inq_chain(draw, pts, s=2.3, blaze=0.0, glint=False):
    """The chain from his fist along `pts` (the fist first), a gold cross on its end, lying the
    way the chain's end runs: links a hand could count, by turns a ring seen flat and a ring seen
    on edge. `s` is the cross's size; `blaze` (a radius) sets the star of his holy bolt alight
    behind it; `glint` is the light catching it as it hangs."""
    pitch = 1.9
    # walk the line, a link every `pitch`
    links, carry = [], pitch * 0.6
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        ln = math.hypot(bx - ax, by - ay) or 1.0
        ux, uy = (bx - ax) / ln, (by - ay) / ln
        at = carry
        while at <= ln:
            links.append((ax + ux * at, ay + uy * at, ux, uy))
            at += pitch
        carry = at - ln
    (ax, ay), (bx, by) = pts[-2], pts[-1]
    ln = math.hypot(bx - ax, by - ay) or 1.0
    ux, uy = (bx - ax) / ln, (by - ay) / ln
    cx_, cy_ = bx + ux * (s * 1.0 + 0.6), by + uy * (s * 1.0 + 0.6)
    if blaze:
        burst(draw, cx_ + ux * s * 0.1, cy_ + uy * s * 0.1, blaze, INQ_HOLY, points=8, rot=22.5, rim=INQ_HOLY_RIM, fat=1.6)
    for i, (lx, ly, tx, ty) in enumerate(links):
        if i % 2:
            cel(draw, Limb([(lx - tx * 0.9, ly - ty * 0.9), (lx + tx * 0.9, ly + ty * 0.9)], [0.75, 0.75], cap0=True), INQ_CHAIN,
                sh=None, lw=0.5)
        else:
            cel(draw, Ell(lx, ly, 1.45, 1.45), INQ_CHAIN, sh=None, lw=0.55)
            Ell(lx, ly, 0.5, 0.5).draw(draw, fill=ink(INQ_CHAIN))
    _inq_cross(draw, cx_, cy_, s, math.degrees(math.atan2(uy, ux)))
    if glint:
        sparkle(draw, cx_ - 0.9, cy_ - 0.9, 2.2, (255, 255, 255))


def _inq_sleeve(r, draw, side, pts):
    """A coat sleeve and the white cuff at its wrist: the bare hand is drawn apart. (Bare hands at
    white cuffs: in dark gloves the fist that holds the chain was a black ball on the end of it.)"""
    s, e, w, _ = pts
    near = r.near(side)
    cel(draw, Limb([s, e, w], [2.2, 2.0, 1.8]), INQ_COAT if near else shade(INQ_COAT, 0.6), sh=(0.8, 0.4))
    ln = math.hypot(w[0] - e[0], w[1] - e[1]) or 1.0
    ux, uy = (w[0] - e[0]) / ln, (w[1] - e[1]) / ln
    cel(draw, Limb([(w[0] - ux * 1.9, w[1] - uy * 1.9), (w[0] - ux * 0.5, w[1] - uy * 0.5)], [1.95, 1.95], cap=False),
        INQ_COLLAR if near else shade(INQ_COLLAR, 0.5), sh=None, lw=0.6)


def _inq_mantle(r, draw):
    """The short crimson mantle over his shoulders, edged in gold: open down his front, where the
    collar's tabs lie on it, whole behind, with the order's gold cross."""
    cx, d, y, w = r.cx, r.d, r.sh_y, r.sh_w + 2.9
    ln = r.lean * 0.8
    if d:
        pts = [(cx - d * 4.8 + ln, y - 3.0), (cx + d * 3.4 + ln, y - 3.0), (cx + d * 5.8 + ln, y - 0.2), (cx + d * 5.6 + ln, y + 3.8),
               (cx + d * 0.4 + ln, y + 5.8), (cx - d * 6.0 + ln, y + 4.0)]
        edge = pts[3:]
    elif r.back:
        pts = [(cx - 3.2, y - 3.0), (cx + 3.2, y - 3.0), (cx + w, y - 0.6), (cx + w + 0.8, y + 3.4), (cx + 5.0, y + 6.4),
               (cx, y + 7.6), (cx - 5.0, y + 6.4), (cx - w - 0.8, y + 3.4), (cx - w, y - 0.6)]
        edge = pts[3:8]
    else:
        pts = [(cx - 3.2, y - 3.0), (cx + 3.2, y - 3.0), (cx + w, y - 0.6), (cx + w + 0.8, y + 3.4), (cx + 5.0, y + 6.0),
               (cx + 1.2, y + 5.4), (cx, y + 1.0), (cx - 1.2, y + 5.4), (cx - 5.0, y + 6.0), (cx - w - 0.8, y + 3.4), (cx - w, y - 0.6)]
        edge = None
    shape = Poly(pts)
    if edge is None:
        regions = [(Limb(pts[3:6], [1.5] * 3), INQ_TRIM), (Limb(pts[7:10], [1.5] * 3), INQ_TRIM)]
    else:
        regions = [(Limb(edge, [1.5] * len(edge)), INQ_TRIM)]
    cel(draw, shape, INQ_RED, sh=(1.0, 0.9), regions=regions)
    if r.back:
        _inq_cross(draw, cx, y + 1.6, 2.5)


def _inq_collar(r, draw):
    """The white falling collar: two square tabs in front, a narrow band behind."""
    cx, d, sy = r.cx + r.lean * 0.8, r.d, r.sh_y
    if d:
        band = Poly([(cx + d * 4.9, sy - 2.4), (cx + d * 5.4, sy + 1.8), (cx - d * 0.2, sy + 2.6), (cx - d * 4.9, sy + 1.2),
                     (cx - d * 4.4, sy - 2.4)])
    elif r.back:
        band = Poly([(cx - 6.4, sy - 2.6), (cx + 6.4, sy - 2.6), (cx + 5.8, sy + 0.2), (cx, sy + 0.8), (cx - 5.8, sy + 0.2)])
    else:
        band = Poly([(cx - 6.4, sy - 2.6), (cx + 6.4, sy - 2.6), (cx + 6.0, sy + 2.2), (cx + 1.7, sy + 3.0), (cx, sy - 0.4),
                     (cx - 1.7, sy + 3.0), (cx - 6.0, sy + 2.2)])
    cel(draw, band, INQ_COLLAR, sh=(0.6, 0.5))


def _inq_hat(r, draw):
    """The capotain: a tall, slightly tapered crown on a wide brim, a red band and a gold buckle."""
    hx, hy, d = r.hx, r.head_cy, r.d
    cx0 = hx - d * 0.6
    brim = Ell(cx0 + d * 1.0, hy - 6.2, 15.0 if not d else 13.8, 4.0)
    cel(draw, brim, INQ_HAT, sh=(0.0, 1.2))
    crown = Poly([(cx0 - 7.4, hy - 6.4), (cx0 - 6.0, hy - 20.2), (cx0 + 6.0, hy - 20.2), (cx0 + 7.4, hy - 6.4)])
    cel(draw, crown, INQ_HAT, sh=(1.4, 0.6), hi=(0.6, 0.6))
    cel(draw, Poly([(cx0 - 7.4, hy - 6.4), (cx0 + 7.4, hy - 6.4), (cx0 + 7.1, hy - 9.0), (cx0 - 7.1, hy - 9.0)]), INQ_RED, sh=None)
    if not r.back:
        bx = cx0 + d * 3.0
        layer = draw.sub()
        cel(layer, RRect(bx - 2.3, hy - 9.9, bx + 2.3, hy - 5.5, 0.5), INQ_TRIM, sh=None)
        RRect(bx - 1.1, hy - 8.8, bx + 1.1, hy - 6.6, 0.3).draw(layer, fill=(0, 0, 0, 0))
        draw.merge(layer)


def _inq_book(r, draw, x, y, sway=0.0):
    """The little book of the law that hangs from his belt on a strap: leather boards, a gold
    cross on the cover, the white of its pages along its foot."""
    stroke(draw, [(x, y - 3.4), (x + sway * 0.4, y - 1.0)], 0.8, shade(INQ_BOOK, 1.4))
    x += sway
    cel(draw, RRect(x - 2.2, y - 1.4, x + 2.2, y + 3.6, 0.5), INQ_BOOK, sh=(0.5, 0.5), lw=0.7)
    stroke(draw, [(x - 1.6, y + 3.0), (x + 1.6, y + 3.0)], 0.6, INQ_COLLAR)
    stroke(draw, [(x, y - 0.6), (x, y + 2.0)], 0.7, INQ_TRIM)
    stroke(draw, [(x - 1.0, y + 0.3), (x + 1.0, y + 0.3)], 0.7, INQ_TRIM)


def draw_inquisitor(draw, ox, oy, direction, frame):
    r = rig(ox, oy, direction, frame, head=0.95, main=0)        # he places his own arms
    p, d, cx = r.pose, r.d, r.cx
    b, base, sy = r.breath, r.base_y, r.sh_y
    hs = _hold_side(r)                    # the chain's hand
    fs = -hs
    walk = p.kind == "walk"
    swing = (0.0, 1.5, 0.0, -1.5)[frame] if walk else (0.0, 0.9, 1.6)[p.t]
    free, blaze, big = None, 0.0, 2.3
    if d:
        if p.ready:
            # whirled up and back: the chain streaming out behind his head, under the brim
            hand = (cx - d * 6.8, base - 23.0)
            chain = [(hand[0] - d * 1.0, hand[1] - 0.6), (cx - d * 11.4, base - 26.2), (cx - d * 15.6, base - 26.0),
                     (cx - d * 18.6, base - 24.4)]
            free = (cx + d * 9.8, base - 20.2)
        elif p.strike:
            # lashed out taut, the cross on its end ablaze at the tile's edge
            hand = (cx + d * 7.0, base - 19.4)
            chain = [(hand[0] + d * 1.6, hand[1]), (cx + d * 15.0, base - 19.6)]
            free, blaze, big = (cx - d * 8.4, base - 15.4), 5.6, 2.5
        else:
            # held up at arm's length ahead of him, where it hangs clear of his coat (that hand
            # keeps still while the other swings)
            hand = (cx + d * 8.2, base - 16.4 - b * 0.4)
            chain = [(hand[0], hand[1] + 1.2), (hand[0] + swing * 0.5, hand[1] + 6.0), (hand[0] + swing, hand[1] + 10.4)]
    elif p.ready:
        # whirled up beside his head, out past the brim: a crook of chain, the cross flying on its end
        hand = (cx + hs * 12.6, base - 24.4)
        chain = [(hand[0] + hs * 0.6, hand[1] - 1.2), (hand[0] + hs * 2.8, hand[1] - 7.2), (hand[0] + hs * 6.2, hand[1] - 8.6),
                 (hand[0] + hs * 8.2, hand[1] - 5.6)]
        free = (cx + fs * 4.4, base - 15.6)
    elif p.strike and r.back:
        # lashed away up the screen: the cross ablaze out past his head, under the brim
        hand = (cx + hs * 10.6, base - 20.4)
        chain = [(hand[0] + hs * 0.8, hand[1] - 1.2), (cx + hs * 15.6, base - 27.0)]
        free, blaze, big = (cx + fs * 11.2, base - 15.0), 5.4, 2.2
    elif p.strike:
        # lashed at us: seen end on, the cross big and low before him, ablaze
        hand = (cx + hs * 6.6, base - 15.0)
        chain = [(hand[0] + hs * 0.2, hand[1] + 1.2), (hand[0] + hs * 0.8, hand[1] + 3.6)]
        free, blaze, big = (cx + fs * 11.4, base - 16.0), 8.4, 3.5
    else:
        # held up and out to his side, where it hangs clear of his coat against the ground
        hand = (cx + hs * 11.2, base - 16.6 - b * 0.4)
        chain = [(hand[0], hand[1] + 1.2), (hand[0] + swing * 0.5, hand[1] + 6.0), (hand[0] + swing, hand[1] + 10.4)]
    c_pts = arm_to(r, hs, hand[0], hand[1])
    f_pts = arm_to(r, fs, free[0], free[1]) if free else arm_pts(r, fs)

    if d:
        _inq_sleeve(r, draw, fs, f_pts)
        rig_hand_at(r, draw, fs, f_pts[3], SKIN)
    # the coat stops short of his boots, so that he is seen to walk
    rig_legs(r, draw, (60, 56, 66), INQ_BOOT)
    hem = base - 5.0
    coat = rig_robe(r, draw, INQ_COAT, flare=3.0, split=True, hem=hem)
    _robe_band(draw, coat, hem - 2.6, INQ_RED, ink(INQ_COAT))
    if r.back:
        # the vent up the back of the coat
        stroke(draw, [(cx + r.ph * 0.4, r.waist_y + 3.4), (cx + r.ph * 0.8, hem - 2.8)], 0.9, shade(INQ_COAT, 1.8))
    rig_belt(r, draw, INQ_RED, buckle=INQ_TRIM)
    # the book at his belt: on the hip away from the chain (in profile, the one toward us)
    stir = r.ph * 0.8 if walk else (0.0, 0.4, 0.8)[p.t] if p.idle else r.wind * 0.5
    _inq_book(r, draw, cx + (fs * 5.2 if not d else -d * 1.6), r.waist_y + 5.6, sway=stir)
    if not d:
        _inq_sleeve(r, draw, fs, f_pts)
    _inq_sleeve(r, draw, hs, c_pts)
    _inq_mantle(r, draw)
    _inq_collar(r, draw)
    head_skull(r, draw, SKIN)
    if not r.back:
        head_face(r, draw, SKIN, iris=(64, 100, 164), mood="sharp", mouth="open" if p.strike else "set", brows=True,
                  brow_color=(70, 60, 60), blush=False)
    rig_hair(r, draw, INQ_HAIR, INQ_STYLE_SIDE if d else "short", hat=True, skin=SKIN)
    _inq_hat(r, draw)
    _inq_chain(draw, chain, s=big, blaze=blaze, glint=p.idle and p.t == 2)
    rig_hand_at(r, draw, hs, c_pts[3], SKIN)
    if not d:
        rig_hand_at(r, draw, fs, f_pts[3], SKIN, hand_r=2.6 if (p.ready and r.front) else 2.2)


MEDIEVAL_DRAW_FUNCTIONS = {
    'paladin': draw_paladin,
    'ranger': draw_ranger,
    'berserker': draw_berserker,
    'crusader': draw_crusader,
    'druid': draw_druid,
    'bard': draw_bard,
    'monk': draw_monk,
    'cleric': draw_cleric,
    'rogue': draw_rogue,
    'barbarian': draw_barbarian,
    'enchantress': draw_enchantress,
    'jester': draw_jester,
    'valkyrie': draw_valkyrie,
    'warlock': draw_warlock,
    'inquisitor': draw_inquisitor,
}


def main():
    for name, draw_func in MEDIEVAL_DRAW_FUNCTIONS.items():
        generate_character(name, draw_func=draw_func)
    print(f"\nGenerated {len(MEDIEVAL_DRAW_FUNCTIONS)} medieval character sprites.")


if __name__ == "__main__":
    main()
