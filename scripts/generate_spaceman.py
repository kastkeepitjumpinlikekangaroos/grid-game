#!/usr/bin/env python3
"""Generate the Spaceman character sprite sheet (sprites/character.png).

A space explorer in a glass fishbowl helmet, with his face -- big eyes, a mop
of ginger hair -- visible inside it. The helmet, the tall white boots and
gloves and the life-support pack are the oversized gear; the suit keeps the
blue and cyan the character has always worn.

From behind he is the pack: a white box as wide as his back, from under the
bubble to his hips, with a dark panel of status lights. It is drawn over the
arms there (it is nearer the camera than they are) and behind the body in
profile, where it stands well out past his back.

His weapon is a ray gun of the old serials: a fat white body, an orange fin,
two orange coils round its barrel and a cyan emitter that glows. It is in his
right hand whichever way he faces (the near hand in profile). White shoulder
bells rimmed in orange show either side under the bubble.

He is never still (sprite_base, "Poses"). Standing, he breathes, the antenna's
lamp blinks and its stalk wobbles, the chest's lights run, the emitter's glow
swells and the glare slides round the glass. To attack he fires: the gun
levelled (at us head-on, out ahead in profile, up and out to his side from
behind) with a cyan flash at its muzzle ("strike"), then kicked up by the
shot, muzzle skyward and still glowing ("ready").
"""

import math

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sprite_base import (
    HAIR_STYLES, SKIN, Ell, Limb, Poly, RRect, arc_pts, blob, burst, cel, generate_character, glow, head_face,
    head_skull, ink, lit, rig, rig_arm_to, rig_arms, rig_hair, rig_hand, rig_hand_at,
    rig_legs, rig_torso, shade, sparkle, xform,
)

SUIT = (84, 132, 216)
TRIM = (238, 242, 250)
ACCENT = (98, 228, 226)
ORANGE = (252, 158, 66)
GLASS = (204, 238, 252)
HAIR = (206, 110, 60)
PACK = (212, 220, 236)
IRIS = (64, 118, 196)
BELT = shade(SUIT, 1.8)
PANEL = (44, 58, 104)       # the dark face of a panel of lights: the suit's blue, nearly night


def _tick(r):
    """What blinks and runs goes by this: the walk's frame, or standing idle its step (0, 1, 2)."""
    return r.frame if r.pose.kind == "walk" else r.pose.t


def _lights(r, draw, pts, rad=1.0):
    """Status lights, cyan and orange by turns; one of them is lit brighter each frame (all of
    them in an attack)."""
    for i, (x, y) in enumerate(pts):
        col = (ACCENT, ORANGE)[i % 2]
        Ell(x, y, rad, rad).draw(draw, fill=lit(col, 1.3) if (r.act or (_tick(r) + i) % 3 == 0) else col)


def _tank(draw, x0, x1, top, bot, near=True):
    """One air tank of the pack: a white cylinder with an orange band round it."""
    band = RRect(x0 - 1, top + 6.9, x1 + 1, top + 8.8, 0.1)
    col = PACK if near else shade(PACK, 0.6)
    cel(draw, RRect(x0, top, x1, bot, 3.0), col, sh=(1.2, 0.9), hi=(0.7, 0.6),
        regions=[(band, ORANGE if near else shade(ORANGE, 0.6))])


def _pack(r, draw):
    """The life-support pack: twin air tanks, from under the bubble to his hips."""
    cx, d = r.cx, r.d
    top, bot = r.sh_y - 3.0, r.hip_y + 1.0
    if d:
        # the near tank, standing well out past his back
        x0, x1 = cx - d * 3.6, cx - d * 10.3
        _tank(draw, min(x0, x1), max(x0, x1), top, bot)
        return
    if not r.back:
        return
    # the frame the two tanks are strapped to shows between them, with the regulator's light on it
    cel(draw, RRect(cx - 3.0, top, cx + 3.0, bot - 1.6, 1.0), shade(PACK, 1.9), sh=None, lw=0.7)
    _tank(draw, cx - 7.4, cx - 1.3, top, bot)
    _tank(draw, cx + 1.3, cx + 7.4, top, bot)
    on = r.act or _tick(r) % 2 == 0
    glow(draw, cx, top + 7.85, 2.6 if on else 1.8, ACCENT, 0.9)
    Ell(cx, top + 7.85, 1.1, 1.1).draw(draw, fill=lit(ACCENT, 1.5) if on else ACCENT)


def _helmet_back(r, draw):
    hx, hy, rx, ry = r.hx, r.head_cy, r.head_rx, r.head_ry
    cel(draw, Ell(hx, hy + 0.4, rx + 2.9, ry + 3.0), GLASS, sh=(1.6, 1.4), line_color=ink(shade(GLASS, 1.5)))


def _helmet_front(r, draw):
    hx, hy, rx, ry = r.hx, r.head_cy, r.head_rx, r.head_ry
    ox, oy, orx, ory = hx, hy + 0.4, rx + 2.9, ry + 3.0
    # glare across the glass, on the side the light comes from (upper left) whichever way he
    # faces; it slides a little round the bubble as he breathes
    a0, a1 = (200, 250) if r.back else (196, 246)
    a0, a1 = a0 + r.pose.t * 5, a1 + r.pose.t * 5
    outer = arc_pts(ox, oy, orx - 1.1, ory - 1.1, a0, a1, 10)
    inner = arc_pts(ox, oy, orx - 2.6, ory - 2.6, a1, a0, 10)
    Poly(outer + inner).draw(draw, fill=(255, 255, 255))
    gx, gy = arc_pts(ox, oy, orx - 1.9, ory - 1.9, a1 + 14, a1 + 14, 1)[0]
    Ell(gx, gy, 0.9, 0.9).draw(draw, fill=(255, 255, 255))
    # metal collar where the bubble meets the suit
    cy = hy + ry + 2.2
    w = 8.6 if not r.d else 7.4
    cx0 = hx - r.d * 0.6
    cel(draw, RRect(cx0 - w, cy - 1.4, cx0 + w, cy + 1.7, 1.4), TRIM, sh=(0.0, 0.8))
    on = r.act or _tick(r) % 2 == 0
    if not r.back:
        lx = cx0 + r.d * 3.0
        Ell(lx, cy + 0.15, 1.0, 1.0).draw(draw, fill=lit(ACCENT, 1.3) if on else ACCENT)
    # antenna on the side of the bubble: its lamp blinks and its stalk wobbles
    side = 1 if not r.d else -r.d
    if r.back:
        side = -1
    base_a = 322 if side > 0 else 218
    ax, ay = arc_pts(ox, oy, orx - 0.2, ory - 0.2, base_a, base_a, 1)[0]
    cel(draw, Ell(ax, ay, 1.5, 1.2), TRIM, sh=(0.0, 0.5))
    tip = (ax + side * 2.6 + r.wind * 0.7, ay - 6.2)
    cel(draw, Limb([(ax, ay), (ax + side * 1.6 + r.wind * 0.2, ay - 3.4), tip], [0.7, 0.6, 0.5]), shade(TRIM, 1.2),
        sh=None)
    cel(draw, Ell(tip[0], tip[1], 1.6, 1.6), ORANGE if on else shade(ORANGE, 0.6), sh=None)
    if on:
        sparkle(draw, tip[0], tip[1], 2.6, lit(ORANGE, 1.4), core=(255, 250, 230))


def _chest(r, draw):
    cx, d = r.cx, r.d
    if r.back:
        return
    px = cx + d * 2.0 + r.lean * 0.6
    cel(draw, RRect(px - 3.4, r.sh_y + 0.2, px + 3.4, r.sh_y + 4.6, 1.0), TRIM, sh=(0.0, 0.6))
    n = 3 if not d else 2
    _lights(r, draw, [(px - 1.9 * (n - 1) / 2.0 + i * 1.9, r.sh_y + 2.4) for i in range(n)], 0.85)


def _belt(r, draw):
    """The suit's belt. Its light is on the front: in profile a buckle is a dark block poking
    out from behind the glove."""
    cx, y = r.cx, r.waist_y + 1.0
    w = r.hip_w + 0.6 if not r.d else 4.55
    cel(draw, RRect(cx - w, y, cx + w, y + 2.2, 0.6), BELT, sh=(0.0, 0.6))
    if r.front:
        cel(draw, RRect(cx - 1.8, y - 0.5, cx + 1.8, y + 2.7, 0.9), ACCENT, sh=None, line_color=ink(BELT), lw=0.5)
        Ell(cx - 0.3, y + 0.8, 0.8, 0.6).draw(draw, fill=lit(ACCENT, 2.2))


def _legs(r, draw):
    """Suit legs in tall white boots: the kit's shoe with a shaft up the shin, one mass."""
    for side in ((-r.d, r.d) if r.d else (-1, 1)):
        rig_legs(r, draw, SUIT, TRIM, sides=(side,), width=1.05)
        (hx0, hy0), (fx, fy) = r.hip(side), r.foot(side)
        t = 0.6
        shaft = Limb([(hx0 + (fx - hx0) * t, hy0 + (fy - 1.2 - hy0) * t), (fx, fy - 1.2)], [2.8, 2.6], cap=False)
        if r.d:
            x0, x1 = fx - r.d * 2.4, fx + r.d * 3.7
            foot = RRect(min(x0, x1), fy - 2.1, max(x0, x1), fy + 1.4, 1.6)
        else:
            foot = RRect(fx - 2.9, fy - 2.0, fx + 2.9, fy + 1.4, 1.6)
        blob(draw, [shaft, foot], TRIM if r.near(side) else shade(TRIM, 0.5), sh=(0.0, 0.7))


GUN_K = 1.18        # the ray gun is drawn this much bigger than it is authored
GUN = (250, 138, 58)        # its body: the suit's orange, a shade hotter, so it is told from the glove holding it


def _raygun(draw, at, ang, k=1.0, charge=1.0):
    """The ray gun gripped at `at`, pointing along `ang` (0 ahead to the right, 90 down the
    screen), its grip always under it: a fat body drawn out to a barrel, coils round the barrel,
    a ball of light at its end. `k` scales its length (seen end on, it is shorter); `charge` is
    how hard the emitter glows. Says where its muzzle is."""
    flip = 1.0 if math.cos(math.radians(ang)) >= -1e-6 else -1.0
    kk = GUN_K

    def P(pts):
        return Poly(xform([(x * k, y) for (x, y) in pts], at[0], at[1], ang, kk, flip))

    def E(x, y, rx, ry):
        return P(arc_pts(x, y, rx, ry, 0, 360, 14)[:-1])

    cel(draw, P([(-1.0, -0.4), (1.3, -0.4), (0.1, 4.4), (-2.6, 4.4)]), PANEL, sh=None, lw=0.7)           # the grip
    cel(draw, P([(3.6, -3.0), (9.6, -2.8), (9.6, -1.2), (3.6, -1.0)]), PACK, sh=(0.0, 0.7), lw=0.7)      # the barrel
    body = arc_pts(-1.6, -2.0, 2.9, 2.9, 62, 298, 14) + [(2.6, -4.3), (5.0, -3.4), (5.0, -0.6), (2.6, 0.3)]
    cel(draw, P(body), GUN, sh=(0.9, 0.9), hi=(0.6, 0.6))
    cel(draw, P([(-2.9, -4.4), (-5.6, -6.6), (-1.0, -5.0)]), TRIM, sh=None, lw=0.7)                      # its fin
    cel(draw, E(-2.0, -2.3, 1.25, 1.25), ACCENT, sh=None, lw=0.5)                                        # its dial
    for (x, ry) in ((6.3, 2.2), (8.2, 1.9)):                                                             # the coils
        cel(draw, E(x, -2.0, 0.85, ry), TRIM, sh=(0.0, 0.6), lw=0.6)
    mx, my = xform([(10.6 * k, -2.0)], at[0], at[1], ang, kk, flip)[0]
    glow(draw, mx, my, 2.8 + 1.2 * charge, ACCENT, min(1.6, 0.7 + 0.5 * charge))
    cel(draw, Ell(mx, my, 1.9, 1.9), lit(ACCENT, 0.6 * charge), sh=None, lw=0.6)
    Ell(mx - 0.6, my - 0.6, 0.6, 0.6).draw(draw, fill=(255, 255, 255))
    return (mx, my)


def _bell(r, draw, side):
    """A shoulder bell of the suit: a white dome on the upper arm, rimmed in orange, outside the
    bubble (which is drawn after it and hides whatever of it is behind the glass)."""
    near = r.near(side)
    sx, sy = r.shoulder(side)
    if r.d:
        x, y, w, h = sx - r.d * 0.6, sy + 3.4, 3.9, 3.6
    else:
        x, y, w, h = sx + side * 3.1, sy + 2.0, 4.3, 3.9
    white, orange = (TRIM, ORANGE) if near else (shade(TRIM, 0.6), shade(ORANGE, 0.6))
    rim = Poly([(x - w, y - 0.5), (x + w, y - 0.5), (x + w * 0.94, y + 1.5), (x - w * 0.94, y + 1.5)])
    cel(draw, Poly(arc_pts(x, y, w, h, 180, 360, 14) + [(x + w * 0.94, y + 1.5), (x - w * 0.94, y + 1.5)]),
        white, sh=(1.0, 0.8), regions=[(rim, orange)])
    Ell(x - w * 0.34, y - h * 0.56, w * 0.22, h * 0.14).draw(draw, fill=(255, 255, 255))


def _raygun_end_on(draw, x, y):
    """The ray gun pointed at us: its body a disc, the fin over it, the coils a ring, and the
    emitter in the middle of that."""
    cel(draw, Poly([(x - 1.5, y - 3.0), (x, y - 6.6), (x + 1.5, y - 3.0)]), TRIM, sh=(0.5, 0.0), lw=0.7)
    cel(draw, Ell(x, y, 4.3, 4.3), GUN, sh=(0.9, 0.9), hi=(0.6, 0.6))
    cel(draw, Ell(x, y + 0.5, 3.1, 3.1), TRIM, sh=(0.0, 0.6), lw=0.6)
    cel(draw, Ell(x, y + 0.8, 2.1, 2.1), lit(ACCENT, 1.0), sh=None, lw=0.6)
    return (x, y + 0.8)


def draw_spaceman(draw, ox, oy, direction, frame):
    r = rig(ox, oy, direction, frame, build=1.1, head=0.92, main=0)       # he poses his own gun arm
    p, d, cx, b = r.pose, r.d, r.cx, r.breath
    s = d if d else (1 if r.back else -1)                                  # the gun is in his right hand
    o = -s

    # --- where the gun hand is, how the gun lies and how long it looks, by pose ---
    k, charge, flash = 1.0, (0.5, 0.9, 1.3)[p.t], None
    if d:
        if p.ready:
            hand, tilt, charge = (cx + d * 5.4, r.sh_y + 6.4), -56, 2.0
        elif p.strike:
            hand, tilt, flash = (cx + d * 6.4, r.sh_y + 4.6), -2, 4.4
        else:
            hand, tilt = (cx + d * (3.4 - r.ph * 1.4), r.hip_y - 3.4 - b * 0.7), 20 - b * 7
        ang = tilt if d > 0 else 180 - tilt
    elif p.ready:
        hand, ang, charge = (cx + s * 12.6, r.sh_y + 0.6), -90 + s * 10, 2.0
    elif p.strike and r.back:
        hand, ang, k, flash = (cx + s * 11.6, r.sh_y + 3.0), -90 + s * 42, 0.84, 4.6
    elif p.strike:
        hand, ang, flash = (cx + s * 3.4, r.sh_y + 6.6), 90, 7.0
    else:
        hand, ang = (cx + s * (r.sh_w + 3.6), r.hip_y - 3.0 - b * 0.7 + r.ph * s * 0.6), -90 + s * (32 + b * 5)
    end_on = p.strike and r.front

    def gun_arm():
        return rig_arm_to(r, draw, s, hand[0], hand[1], SUIT, TRIM, cuff=TRIM, hand=False)

    def gun(at):
        if end_on:
            muzzle = _raygun_end_on(draw, cx, at[1] - 0.6)
        else:
            muzzle = _raygun(draw, at, ang, k, charge)
        rig_hand_at(r, draw, s, at, TRIM, hand_r=2.5)
        if end_on:
            rig_hand_at(r, draw, o, (cx - s * 3.4, at[1]), TRIM, hand_r=2.5)
        if flash:
            burst(draw, muzzle[0], muzzle[1], flash, ACCENT, points=6, rot=ang + (30 if end_on else 0))
        elif p.ready:
            sparkle(draw, muzzle[0], muzzle[1], 3.2, lit(ACCENT, 1.2))

    def off_arm(hands=True):
        if end_on:
            # the other hand on the gun too, steadying it
            rig_arm_to(r, draw, o, cx - s * 3.4, hand[1], SUIT, TRIM, cuff=TRIM, hand=False)
        else:
            rig_arms(r, draw, SUIT, TRIM, sides=(o,), hand_r=2.5, cuff=TRIM, hands=hands)

    if d:
        rig_arms(r, draw, SUIT, TRIM, layer="far", hand_r=2.5, cuff=TRIM)
        _pack(r, draw)
    _legs(r, draw)
    rig_torso(r, draw, SUIT)
    # white suit panels down the sides
    if r.front:
        for side in (-1, 1):
            cel(draw, Poly([(cx + side * (r.sh_w - 1.2), r.sh_y - 1.4), (cx + side * (r.sh_w - 0.1), r.sh_y + 0.6),
                            (cx + side * (r.hip_w - 0.2), r.hip_y - 0.2), (cx + side * (r.hip_w - 2.2), r.hip_y - 0.2),
                            (cx + side * (r.sh_w - 2.6), r.sh_y + 0.8)]), TRIM, sh=None, line=False)
    _chest(r, draw)
    _belt(r, draw)
    held = None
    if r.back:
        # the pack lies over the arms, and the gloves over its corners
        off_arm(hands=False)
        held = gun_arm()
        _pack(r, draw)
        rig_hand(r, draw, o, TRIM, hand_r=2.5)
        if p.strike:
            gun(held)                               # fired away from us: the bubble is nearer than the gun
            held = None
    elif d:
        held = gun_arm()
    else:
        off_arm()
        held = gun_arm()
    for side in ((s,) if d else (-1, 1)):
        _bell(r, draw, side)
    _helmet_back(r, draw)
    head_skull(r, draw, SKIN)
    if not r.back:
        head_face(r, draw, SKIN, iris=IRIS, mood="sharp" if p.acting else "bright",
                  mouth="open" if p.strike else "set" if p.ready else "o" if frame in (1, 3) else "smile")
    rig_hair(r, draw, HAIR, dict(HAIR_STYLES["short"], vol=1.2), skin=SKIN)
    _helmet_front(r, draw)
    if held is not None:
        gun(held)


def main():
    generate_character("character", draw_func=draw_spaceman)


if __name__ == "__main__":
    main()
