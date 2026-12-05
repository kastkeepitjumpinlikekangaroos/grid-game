#!/usr/bin/env python3
"""Generate sprites/samurai.png -- the Samurai.

A wandering swordsman under an oversized straw kasa, in a fantasy MMO's dress:
indigo kimono over a white collar with his crest on its back, shoulder guards
of red lacquer in lapping plates (the top one rimmed in pale gold: his trim),
a red obi, pleated grey hakama over white tabi, his hair tied back in a tail
with a red cord, and a long drawn katana held low at his right side, its
lacquered scabbard on his left hip.

He is never still (sprite_base, "Poses"): standing, his sleeves and his hair's
tail stir, the sword's point lifts with the breath and a glint runs up its
blade. His attack is the rig's "swing" (`r.main`, `r.attack`, `r.long`, and
`weapon_angle` for the blade), finished by hand: the left hand comes to the
hilt under the right, the sword goes up beside his head ("ready") and cuts
down and across, the blade lit and its crescent hanging in the air in the
blue of moonlight ("strike").
"""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sprite_base import (
    SKIN, Ell, Limb, Poly, RRect, arc_pts, arm_pts, arm_to, bez, blade, blob, cel, generate_character, hand_at,
    head_face, head_skull, lit, rig, rig_arm_to, rig_arms, rig_belt, rig_hair, rig_hand_at, rig_legs, rig_torso,
    shade, shine, slash, sparkle, stroke, weapon_angle, weapon_scale,
)

INDIGO = (58, 72, 152)
COLLAR = (242, 242, 246)
OBI = (214, 52, 58)
HAKAMA = (78, 74, 94)
STRAW = (234, 204, 134)
HAIR = (42, 38, 52)
SAYA = (52, 42, 56)
IRIS = (64, 58, 84)
TABI = (240, 238, 232)
TSUBA = (224, 176, 70)
LACQUER = (188, 44, 52)     # the shoulder guards: the obi's red, a step deeper
TRIM = (255, 226, 132)      # the pale gold that rims them, the sword's guard and the scabbard's foot
EDGE = (232, 238, 250)      # the katana
ARC = (214, 228, 255)       # its crescent through the air: moonlight, rimmed in the kimono's indigo
ARC_RIM = (70, 92, 196)
SWORD = 16.5                # the blade's length
# his hair under the hat: the kit's "short", its fringe cut higher so the eyes are clear of it in profile
KAMI = dict(vol=1.5, fringe=((-0.74, 2.7), (-0.3, 3.7), (0.14, 3.9), (0.56, 3.2), (0.88, 1.9)), sweep=0.9, side=3.2, back=6.5)


def _kasa(r, draw):
    """The straw hat: a tall cone, wider than his shoulders."""
    hx, hy, rx, ry, d = r.hx, r.head_cy, r.head_rx, r.head_ry, r.d
    k = rx / 12.4
    cy = hy - 6.2 * k
    brim_rx = 16.6 * k if not d else 15.4 * k
    cx0 = hx - d * 0.8
    peak = (cx0, cy - 12.4 * k)
    # the cone's sides bow out a little on their way up to the peak
    left = bez((cx0 - brim_rx, cy + 0.4), (cx0 - brim_rx * 0.5, cy - 7.4 * k), peak, 6)
    right = bez(peak, (cx0 + brim_rx * 0.5, cy - 7.4 * k), (cx0 + brim_rx, cy + 0.4), 6)
    foot = arc_pts(cx0, cy, brim_rx, 3.4 * k, 0, 180, 18)
    cone = Poly(left + right[1:] + foot[1:-1])
    # the brim's bound edge: a darker band along its foot
    rim = Poly(foot + arc_pts(cx0, cy - 1.7, brim_rx - 0.5, 3.4 * k, 180, 0, 18))
    cel(draw, cone, STRAW, sh=(1.8, 1.2), regions=[(rim, shade(STRAW, 1.1))])
    # woven lines radiating from the peak, and one ring of binding
    for t in (-0.62, -0.3, 0.0, 0.3, 0.62):
        ex = cx0 + t * brim_rx
        ey = cy + 3.4 * k * (1 - t * t) ** 0.5 * 0.9
        stroke(draw, [(peak[0] + t * 0.8, peak[1] + 1.8), (ex, ey - 2.0)], 0.5, shade(STRAW, 1.2))
    # a red cord knotted at the peak
    cel(draw, Ell(peak[0], peak[1] + 1.0, 1.9, 1.4), OBI, sh=(0.4, 0.4), lw=0.6)


def _sleeve(r, draw, side, pts=None):
    """The hanging kimono sleeve under the arm, its hem stirring."""
    s, e, w, h = pts or arm_pts(r, side)
    col = INDIGO if r.near(side) else shade(INDIGO, 0.6)
    drop = 3.8
    out = side if not r.d else -r.d * 0.5
    sway = r.wind * 0.5 * (-(r.d or 0.0) if r.d else 1.0) if not r.act else 0.0
    pts = [(s[0], s[1] - 0.4), (w[0] + out * 1.4, w[1] - 1.8), (w[0] + out * 2.0 + sway, w[1] + drop * 0.4),
           (e[0] + out * 0.4 + sway, e[1] + drop), (s[0] - out * 1.4, s[1] + 2.0)]
    cel(draw, Poly(pts), col, sh=(0.8, 0.6))


def _sode(r, draw, side):
    """A shoulder guard: two lapping plates of red lacquer hung from the shoulder, the upper
    one rimmed in pale gold along its foot. Small, and out on the arm: three plates as wide as
    the chest hid the kimono under a red striped box."""
    sx, sy = r.shoulder(side)
    near = r.near(side)
    if r.d:
        ox, lap, w, tall = -r.d * 1.3, -r.d * 0.25, 3.0, 3.0
        sy += 1.0
    else:
        ox, lap, w, tall = side * 3.3, side * 0.6, 3.7, 3.3
    for i in (1, 0):
        x, top = sx + ox + lap * i, sy - 2.6 + i * (tall - 0.9)
        col = LACQUER if i == 0 else shade(LACQUER, 0.5)
        cel(draw, RRect(x - w + i * 0.2, top, x + w - i * 0.2, top + tall, 1.0), col if near else shade(col, 0.6),
            sh=(0.7, 0.5), hi=(0.6, 0.6) if (i == 0 and near) else None, lw=0.8)
    x, top = sx + ox, sy - 2.6
    cel(draw, RRect(x - w + 0.05, top + tall - 1.3, x + w - 0.05, top + tall + 0.1, 0.5), TRIM if near else shade(TRIM, 0.6),
        sh=None, lw=0.5)


def _scabbard(r, draw):
    """Through the obi on his left hip, its end out behind him."""
    cx, d = r.cx, r.d
    if d:
        pts = [(cx - d * 1.0, r.waist_y + 1.8), (cx - d * 12.0, r.waist_y - 2.6)]
    elif r.back:
        pts = [(cx - 3.0, r.waist_y + 1.8), (cx - 12.0, r.waist_y - 3.4)]
    else:
        pts = [(cx + 4.6, r.waist_y + 2.2), (cx + 13.0, r.waist_y + 6.2)]
    cel(draw, Limb(pts, [1.3, 1.2]), SAYA, sh=None)
    cel(draw, Ell(pts[1][0], pts[1][1], 1.5, 1.4), TRIM, sh=None, lw=0.5)       # its foot
    cel(draw, Ell(pts[0][0], pts[0][1], 1.6, 1.6), TSUBA, sh=None)


def _hakama(r, draw):
    """Wide pleated trousers from the obi down, a leg to each foot: the hem of
    each stops over its own instep, so the stride shows under them."""
    cx, d = r.cx, r.d
    top = r.waist_y + 0.6
    crease = shade(HAKAMA, 1.5)
    if d:
        for side in (-d, d):                      # the far leg first
            fx, fy = r.foot(side)
            near = r.near(side)
            hem = fy - 1.0
            leg = Poly([(cx - d * 4.4, top), (cx + d * 4.7, top), (fx + d * 5.0, hem), (fx - d * 5.8, hem)])
            cel(draw, leg, HAKAMA if near else shade(HAKAMA, 0.8), sh=(1.4, 0.0))
            if near:
                stroke(draw, [(cx + d * 1.2, top + 2.6), (fx + d * 1.6, hem - 0.9)], 0.6, crease)
        return
    legs, hems = [], {}
    for side in (-1, 1):
        fx, fy = r.foot(side)
        hems[side] = fy - 1.0
        legs.append(Poly([(cx - side * 0.8, top), (cx + side * (r.hip_w + 0.2), top),
                          (cx + side * (r.hip_w + 2.8), hems[side]), (cx - side * 0.4, hems[side])]))
    low = max(hems.values())
    split = Poly([(cx - 0.5, top + 2.4), (cx + 0.5, top + 2.4), (cx + 1.5, low + 1.0), (cx - 1.5, low + 1.0)])
    blob(draw, legs, HAKAMA, sh=(1.6, 0.0), regions=[(split, shade(HAKAMA, 1.8))])
    for side in (-1, 1):
        stroke(draw, [(cx + side * 3.7, top + 2.8), (cx + side * 4.9, hems[side] - 0.9)], 0.6, crease)


def _crest(r, draw):
    """His mon, white on the back of the kimono."""
    x, y = r.cx, r.sh_y + 4.6
    cel(draw, Ell(x, y, 2.4, 2.4), COLLAR, sh=None, lw=0.6)
    Ell(x, y, 1.15, 1.15).draw(draw, fill=INDIGO)


def _tail(r, draw, stir):
    """His hair, tied back with a red cord: a tail behind the head in profile, down the nape
    from behind. Head-on it is behind him."""
    hx, hy, rx, ry, d = r.hx, r.head_cy, r.head_rx, r.head_ry, r.d
    if d:
        x0, y0 = hx - d * (rx - 1.0), hy + 0.6
        pts = [(x0, y0), (x0 - d * 4.2, y0 + 2.0 - stir * 0.5), (x0 - d * (3.6 - stir * 1.3), y0 + 9.6)]
    elif r.back:
        x0, y0 = hx, hy + 3.4
        pts = [(x0, y0), (x0 + 0.5 + stir * 0.4, y0 + 5.0), (x0 + stir * 1.3, y0 + 10.2)]
    else:
        return
    cel(draw, Limb(pts, [2.2, 2.5, 0.7]), lit(HAIR, 0.6), sh=(0.6, 0.6))
    cel(draw, Ell(pts[0][0], pts[0][1] + 0.4, 2.3, 1.5), OBI, sh=None, lw=0.6)


def _katana(draw, at, ang, flip, length=SWORD, glint=None, lit_up=False):
    """The katana gripped at `at`, pointing along `ang`: long, curved, a pale gold guard.
    `glint` (0 to 1) puts a twinkle that far up it; `lit_up` washes it white, in the cut."""
    blade(draw, at[0], at[1], ang, length=length, width=1.45, color=EDGE, curve=0.5, hilt=TRIM, grip=(48, 40, 60),
          guard=2.4, flip=flip)
    a = math.radians(ang)
    ca, sa = math.cos(a), math.sin(a)
    if lit_up:
        shine(draw, Limb([(at[0] + ca * 2.0, at[1] + sa * 2.0), (at[0] + ca * (length + 1.4), at[1] + sa * (length + 1.4))],
                         [1.3, 0.3]), (255, 255, 255), 0.6)
    if glint is not None:
        u = 2.4 + (length - 3.0) * glint
        sparkle(draw, at[0] + ca * u, at[1] + sa * u, 2.4, (255, 255, 255))


def draw_samurai(draw, ox, oy, direction, frame):
    r = rig(ox, oy, direction, frame, build=1.05)
    p, d, cx = r.pose, r.d, r.cx
    # right-handed: the katana in his right hand, the scabbard on his left hip. The rig swings it
    s = (-1 if not r.back else 1) if not d else d
    o = -s
    r.main, r.attack, r.long = s, "swing", SWORD + 2.0
    stir = [0.0, 1.0, 0.0, -1.0][frame] if p.kind == "walk" else ((0.0, 0.5, 1.0)[p.t] if p.idle else (1.6 if p.strike else -0.6))
    h = hand_at(r, s)
    if d:
        ang = weapon_angle(r, d, 90 + d * 52)                   # standing: trailed low behind him, edge up
        length, flip = SWORD, -d
    else:
        ang = weapon_angle(r, s, 90 - s * 52)                   # held low and out to his side, the tip just off the ground
        length, flip = SWORD * weapon_scale(r, s), -s
    a = math.radians(ang)
    # the left hand, on the hilt behind the right, for the cut
    grip = (h[0] - math.cos(a) * 2.9, h[1] - math.sin(a) * 2.9)

    def left_arm():
        if p.acting:
            pts = arm_to(r, o, grip[0], grip[1])
            _sleeve(r, draw, o, pts)
            rig_arm_to(r, draw, o, grip[0], grip[1], INDIGO, hand=False)
        else:
            _sleeve(r, draw, o)
            rig_arms(r, draw, INDIGO, SKIN, sides=(o,))

    def arc():
        if not p.strike:
            return
        if d:
            a0, a1 = (-50, 27) if d > 0 else (230, 153)
            slash(draw, cx + d * 4.5, r.sh_y + 3.0, 17.5, a0, a1, ARC, width=4.4, rim=ARC_RIM)
        elif r.back:
            a0, a1 = (72, -26) if s > 0 else (108, 206)
            slash(draw, cx + s * 4.0, r.sh_y + 3.0, 16.5, a0, a1, ARC, width=4.2, rim=ARC_RIM)
        else:
            a0, a1 = (232, 58) if s < 0 else (-52, 122)
            slash(draw, cx + s * 3.0, r.sh_y + 2.5, 16.5, a0, a1, ARC, width=4.2, rim=ARC_RIM)

    # --- behind the body ---
    if d:
        left_arm()
        _scabbard(r, draw)
    elif r.back:
        _scabbard(r, draw)
        arc()                                       # the cut is on the far side of him
        if p.acting:
            left_arm()                              # across his chest: the body hides it
    rig_legs(r, draw, HAKAMA, TABI)
    rig_torso(r, draw, INDIGO)
    if not r.back:
        vx = cx + d * 1.8 + r.lean * 0.8
        cel(draw, Poly([(vx - 3.2, r.sh_y - 2.2), (vx + 3.2, r.sh_y - 2.2), (vx + 0.4, r.waist_y + 0.4),
                        (vx - 0.4, r.waist_y + 0.4)]), COLLAR, sh=(0.6, 0.0))
        cel(draw, Poly([(vx - 1.6, r.sh_y - 2.2), (vx + 1.6, r.sh_y - 2.2), (vx + 0.2, r.sh_y + 1.8),
                        (vx - 0.2, r.sh_y + 1.8)]), INDIGO, sh=None, line=False)
    else:
        _crest(r, draw)
    _hakama(r, draw)
    rig_belt(r, draw, OBI, buckle=OBI)
    if r.front:
        # the obi's end, hanging from its knot
        sw = r.wind * 0.6
        cel(draw, Poly([(cx - 1.4, r.waist_y + 2.6), (cx + 0.6, r.waist_y + 2.6), (cx - 1.2 + sw, r.waist_y + 7.2),
                        (cx - 3.4 + sw, r.waist_y + 6.6)]), OBI, sh=(0.3, 0.3))
        _scabbard(r, draw)
    if not d and not (r.back and p.acting):
        left_arm()
    _sleeve(r, draw, s)
    rig_arms(r, draw, INDIGO, SKIN, sides=(s,), hands=False)
    for side in ((-1, 1) if not d else (d,)):
        _sode(r, draw, side)

    # --- head ---
    if r.back:
        head_skull(r, draw, SKIN)
        rig_hair(r, draw, HAIR, KAMI, hat=True, skin=SKIN)
        _tail(r, draw, stir)
    else:
        _tail(r, draw, stir)
        head_skull(r, draw, SKIN)
        head_face(r, draw, SKIN, iris=IRIS, mood="sharp" if p.acting else "calm", mouth="open" if p.strike else "set",
                  brows=True, brow_color=HAIR, tilt=0.8 if p.acting else 0.45)
        rig_hair(r, draw, HAIR, KAMI, hat=True, skin=SKIN)
    _kasa(r, draw)

    # --- in front of everything: the cut's crescent, the sword, the hands on it ---
    if not r.back:
        arc()
    _katana(draw, h, ang, flip, length, glint=(None, 0.3, 0.66)[p.t] if p.idle else None, lit_up=p.strike)
    if p.acting and not (r.back and p.ready):
        rig_hand_at(r, draw, o, grip, SKIN)
    rig_hand_at(r, draw, s, h, SKIN)


def main():
    generate_character("samurai", draw_func=draw_samurai)


if __name__ == "__main__":
    main()
