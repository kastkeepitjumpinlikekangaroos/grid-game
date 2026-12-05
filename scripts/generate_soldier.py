#!/usr/bin/env python3
"""Generate sprites/soldier.png -- the Soldier.

A cute army grunt: a round green steel helmet with goggles strapped to it,
olive drab fatigues under a tactical vest with chest pouches, big brown boots,
and a chunky wooden rifle held at the ready.

He is kitted out as the class he is, the one with a rifle, grenades and a
rocket: a plate of helmet-green steel rimmed in brass on each shoulder, a
brass badge on the helmet, a red neckerchief (the one colour on him that is
not a green or a brown; its tails hang down his back and blow about), two
grenades on his belt, and across his back the rocket's tube, its red nose
past his shoulder. From behind that tube is most of him; the rifle is still
in his hands in front, its butt and its muzzle showing either side of him.

He is never still (sprite_base, "Poses"). Standing, he breathes and the rifle
rides up with the breath, the neckerchief stirs and a glint crosses his
goggles. He attacks by firing the rifle: brought up and levelled (at us
head-on, seen end on; from the shoulder in profile; up and out past his
helmet from behind) with a flash at its muzzle ("strike"), then kicked by the
shot, a puff of smoke where the flash was ("ready").
"""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sprite_base import (
    SKIN, Ell, Limb, Poly, RRect, arc_pts, arm_pts, arm_to, blob, burst, cel, generate_character, hand_at,
    head_face, head_skull, ink, lit, pauldron, pose, rig, rig_arms, rig_belt, rig_hair, rig_hand, rig_legs,
    rig_torso, shade, star, stroke, xform,
)

# Three greens a clear step apart: the helmet a deep, full green (on the grass
# it was close to the lawn's own), the fatigues a paler, yellower drab, the
# vest the darkest of the three. Helmet and uniform were one olive.
HELMET = (92, 126, 68)
OLIVE = (146, 150, 92)
VEST = (90, 104, 62)
KHAKI = (210, 188, 134)
BOOT = (98, 72, 52)
# The rifle is mostly wood, a warm brown a step lighter than anything it lies
# across, with its steel light enough to be seen on the vest (dark steel on the
# dark vest, the whole rifle was lost head-on but for its stock).
GUN = (128, 136, 158)
WOOD = (186, 124, 70)
HAIR = (116, 78, 52)
LENS = (140, 214, 236)
IRIS = (92, 76, 58)
PLASTER = (240, 200, 156)
BRASS = (232, 196, 100)     # his trim: the rim of a shoulder plate, the helmet's badge, a grenade's cap
SCARF = (204, 64, 54)       # the neckerchief
TUBE = (62, 84, 92)         # the rocket's tube: a dark blue-green steel, unlike any green he wears
GRENADE = (62, 92, 58)
MUZZLE = (255, 170, 52)     # the rifle's flash: orange enough to hold on sand and snow, a pale heart
SMOKE = (226, 226, 220)


def _helmet(r, draw):
    hx, hy, rx, ry, d = r.hx, r.head_cy, r.head_rx, r.head_ry, r.d
    cx0 = hx - d * 0.6
    dome = arc_pts(cx0, hy - 1.2, rx + 1.6, ry + 0.8, 180, 360, 30)
    lip = [(cx0 + rx + 2.4, hy - 0.4), (cx0 - rx - 2.4, hy - 0.4)]
    cel(draw, Poly(dome + lip), HELMET, sh=(1.5, 1.0), hi=(0.9, 0.9))
    # the rim, a band of shadow under the dome
    cel(draw, RRect(cx0 - rx - 2.6, hy - 2.0, cx0 + rx + 2.6, hy + 0.2, 1.0), shade(HELMET, 1.0), sh=None)
    # the goggles' strap goes all the way round the helmet
    strap = shade(HELMET, 2.2)
    stroke(draw, [(cx0 - rx - 0.6, hy - 4.2), (cx0 + rx + 0.6, hy - 4.2)] if not d else
           [(cx0 - d * (rx + 0.8), hy - 4.0), (cx0 + d * (rx + 0.4), hy - 4.6)], 1.1, strap)
    if r.back:
        # ...to its buckle at the back
        cel(draw, RRect(cx0 - 1.7, hy - 5.4, cx0 + 1.7, hy - 3.0, 0.5), (196, 200, 212), sh=(0.4, 0.4), lw=0.7)
        return
    # goggles pushed up onto the helmet
    gx = cx0 + d * 3.6
    glint = (-0.5, 0.0, 0.5)[r.pose.t]           # a glint crosses the lenses as he breathes
    for k in ((-2.4, 2.4) if not d else (0.6,)):
        lx = gx + k * (1 if not d else d)
        cel(draw, Ell(lx, hy - 4.6, 2.3, 2.0), (70, 74, 88), sh=None)
        cel(draw, Ell(lx, hy - 4.6, 1.5, 1.3), LENS, sh=None, line=False)
        Ell(lx + glint, hy - 5.1 + abs(glint) * 0.4, 0.5 + 0.12 * r.pose.t, 0.5 + 0.12 * r.pose.t).draw(
            draw, fill=(255, 255, 255))
    # a brass badge on the front of the dome
    star(draw, gx, hy - 9.4, 2.3, ink(BRASS))
    star(draw, gx, hy - 9.4, 1.7, BRASS)
    # the chin strap, down the edge of each cheek. Not in profile: there it
    # stopped in mid cheek behind the eye, a green tear streak.
    if not d:
        for s in (-1, 1):
            x = cx0 + s * (rx - 0.6)
            stroke(draw, [(x, hy - 0.2), (x - s * 1.2, hy + 6.6)], 0.7, strap)


def _rifle(draw, x, y, ang, flip=1.0, kx=1.0):
    """A chunky wooden rifle gripped at (x, y), pointing along `ang`: a deep
    stock, a steel receiver with a box magazine, a long wooden fore-end and
    the barrel's end past it, 26 units from butt to muzzle (`kx` of that, seen
    end on)."""
    def at(pts):
        return xform([(u * kx, v) for (u, v) in pts], x, y, ang, 1.0, flip)
    # steel is lined a step softer than the kit's ink, or its small parts are all line
    steel_dk, line = shade(GUN, 1.2), shade(GUN, 2.6)
    cel(draw, Limb(at([(12.0, -0.3), (17.2, -0.3)]), [1.05, 1.05]), GUN, sh=None, line_color=line)
    cel(draw, Poly(at([(15.2, -1.2), (16.2, -1.2), (16.0, -2.5), (15.4, -2.5)])), steel_dk, sh=None, lw=0.6, line_color=line)
    cel(draw, Poly(at([(1.2, 0.6), (3.5, 0.6), (4.0, 3.8), (1.9, 4.0)])), steel_dk, sh=None, line_color=line)
    cel(draw, Poly(at([(-8.4, -1.0), (-1.6, -1.8), (-0.6, 1.2), (-2.6, 1.7), (-8.4, 3.2)])), WOOD, sh=None,
        regions=[(Poly(at([(-8.4, 1.4), (-0.6, 0.2), (-0.6, 3.4), (-8.4, 3.4)])), shade(WOOD, 0.8))])
    cel(draw, Poly(at([(4.6, -1.6), (12.6, -1.4), (12.6, 1.0), (4.6, 1.3)])), WOOD, sh=None,
        regions=[(Poly(at([(4.6, 0.1), (12.6, 0.0), (12.6, 1.4), (4.6, 1.4)])), shade(WOOD, 0.8))])
    cel(draw, Poly(at([(-1.9, -2.0), (5.0, -2.0), (5.0, 1.0), (-1.9, 1.0)])), GUN, sh=None, line_color=line,
        regions=[(Poly(at([(-1.9, -0.1), (5.0, -0.1), (5.0, 1.0), (-1.9, 1.0)])), shade(GUN, 0.8))])
    cel(draw, Poly(at([(0.8, -1.9), (2.6, -1.9), (2.4, -3.0), (1.0, -3.0)])), steel_dk, sh=None, lw=0.6, line_color=line)
    stroke(draw, at([(-1.2, -1.3), (4.4, -1.3)]), 0.5, lit(GUN, 1.6))


def _arm(r, draw, sh, el, hand, far=False):
    """A sleeve from its shoulder to a hand placed on the rifle (the rig's arms
    hang to the hip, and swing: the rifle went back and forth with every
    stride)."""
    wr = (hand[0] + (el[0] - hand[0]) * 0.22, hand[1] + (el[1] - hand[1]) * 0.22)
    aw = 2.2 * min(r.build, 1.3)
    cel(draw, Limb([sh, el, wr], [aw, aw * 0.9, aw * 0.82]), OLIVE if not far else shade(OLIVE, 0.6), sh=(0.8, 0.4))


def _hand(draw, h, far=False):
    cel(draw, Ell(h[0], h[1], 2.2, 2.2), SKIN if not far else shade(SKIN, 0.5), sh=(0.6, 0.6))


def _tube(r, draw, foot, nose, hw=2.3):
    """The rocket's tube, slung on his back from `foot` up to `nose`, `hw` either side of its
    middle: dark steel, a brass band, a canvas strap round it, the rocket's red nose out of its top."""
    ux, uy = nose[0] - foot[0], nose[1] - foot[1]
    ln = math.hypot(ux, uy)
    ux, uy = ux / ln, uy / ln
    px, py = -uy, ux
    at = lambda t, w: (foot[0] + ux * t + px * w, foot[1] + uy * t + py * w)
    k = hw / 2.3
    cel(draw, Poly([at(ln - 0.6, -1.6 * k), at(ln + 3.6 * k, 0.0), at(ln - 0.6, 1.6 * k)]), SCARF, sh=(0.5, 0.3), lw=0.8)
    cel(draw, Poly([at(-0.8, -hw - 0.6), at(1.6, -hw), at(ln, -hw), at(ln, hw), at(1.6, hw), at(-0.8, hw + 0.6)]), TUBE,
        sh=(1.0, 0.6), hi=(0.6, 0.4))
    for (t, col, w) in ((ln - 3.4, BRASS, 1.5), (ln * 0.45, KHAKI, 2.0)):
        cel(draw, Poly([at(t, -hw - 0.2), at(t + w, -hw - 0.2), at(t + w, hw + 0.2), at(t, hw + 0.2)]), col,
            sh=(0.0, 0.5), lw=0.6)


def _smoke(draw, x, y):
    """A puff of gun smoke, lined softly: in the kit's ink a pale puff is a dark ring."""
    blob(draw, [Ell(x - 1.4, y + 0.6, 1.9, 1.6), Ell(x + 0.4, y - 0.5, 2.3, 2.0), Ell(x + 2.0, y + 0.7, 1.6, 1.4)],
         SMOKE, sh=(0.6, 0.6), line_color=(150, 152, 150), lw=0.7)


def _grenade(draw, x, y):
    cel(draw, RRect(x - 0.9, y - 3.3, x + 0.9, y - 1.6, 0.3), BRASS, sh=None, lw=0.6)
    cel(draw, Ell(x, y, 1.9, 2.3), GRENADE, sh=(0.6, 0.6), hi=(0.4, 0.4), lw=0.8)


def _scarf(r, draw):
    """The red neckerchief: a bib of it under his chin, and its knot at his nape with the tails
    hanging, blown about."""
    cx, sy, d = r.cx, r.sh_y, r.d
    w = r.wind
    idle = r.pose.idle
    sway = w * (1.6 if idle else 0.9)
    if r.back:
        for (x0, x1, y1) in ((-0.9, -2.6, 5.4), (0.9, 2.0, 4.2)):
            cel(draw, Limb([(cx + x0, sy - 0.8), (cx + (x0 + x1) / 2.0 + sway * 0.5, sy + y1 * 0.5),
                            (cx + x1 + sway, sy + y1)], [1.5, 1.4, 0.9]), SCARF, sh=(0.5, 0.3), lw=0.8)
        cel(draw, Ell(cx, sy - 1.2, 2.2, 1.7), SCARF, sh=(0.5, 0.4), lw=0.8)
    elif d:
        ln = r.lean * 0.8
        back = abs(sway) if not r.act else (2.0 if r.pose.strike else 0.4)
        cel(draw, Limb([(cx - d * 3.6 + ln, sy - 1.0), (cx - d * (6.6 + back * 0.6) + ln, sy + 1.2 - back * 0.3),
                        (cx - d * (9.2 + back) + ln, sy + 3.4 - back * 0.8)], [1.5, 1.4, 0.8]), SCARF, sh=(0.5, 0.3),
            lw=0.8)
        cel(draw, Poly([(cx - d * 3.8 + ln, sy - 2.6), (cx + d * 3.4 + ln, sy - 2.2), (cx + d * 2.8 + ln, sy - 0.2),
                        (cx - d * 0.2 + ln, sy + 0.5), (cx - d * 4.0 + ln, sy - 0.5)]), SCARF, sh=(0.6, 0.5), lw=0.8)
    else:
        cel(draw, Poly([(cx - 4.4, sy - 2.4), (cx + 4.4, sy - 2.4), (cx + 3.4, sy - 0.4), (cx + 0.7 + sway * 0.3, sy + 3.4),
                        (cx - 0.7 + sway * 0.3, sy + 3.4), (cx - 3.4, sy - 0.4)]), SCARF, sh=(0.7, 0.6), lw=0.8)


def draw_soldier(draw, ox, oy, direction, frame):
    p = pose()                                              # every pose here is drawn on purpose
    r = rig(ox, oy, direction, frame, build=1.12, main=0)   # his hands are on the rifle, where it is
    d = r.d
    cx, sy, wy, b = r.cx, r.sh_y, r.waist_y, r.breath
    ln = r.lean * 0.8
    # The rifle. At rest it is at the ready: head-on it lies across him from the butt at his
    # right hip up to the muzzle past his left shoulder, his right hand at the grip and his left
    # under the fore-end (and so it does from behind, beyond him: its ends show either side);
    # in profile it is levelled ahead of him at the hip, the stock under his arm. To fire he
    # brings it up: to his shoulder in profile, at us head-on (seen end on, `kx` of its length),
    # up and out past his helmet from behind. Wherever it is, his hands are on it, and his
    # hands do not swing.
    kx, shot = 1.0, None
    if d:
        if p.strike:
            grip, tilt = (cx + d * 0.4 + ln, sy + 3.9), 0.0
        elif p.ready:
            grip, tilt = (cx - d * 0.4 + ln, sy + 3.5), -15.0
        else:
            grip, tilt = (cx + d * 0.6, wy + 0.6 - b * 0.7), 7.0 - b * 4.0
        ang = tilt if d > 0 else 180.0 - tilt
    elif r.back:
        if p.strike:
            grip, ang = (cx + 9.4, sy + 4.6), -62.0
        elif p.ready:
            grip, ang = (cx + 9.0, sy + 5.6), -50.0
        else:
            grip, ang = (cx + 5.2, wy + 1.2 - b * 0.6), 202.0 + b * 3.0
    else:
        if p.strike:
            grip, ang, kx = (cx - 2.0, sy + 3.0), 90.0, 0.5
        elif p.ready:
            grip, ang, kx = (cx - 2.0, sy + 1.4), 90.0, 0.42
        else:
            grip, ang = (cx - 5.2, wy + 1.2 - b * 0.6), -22.0 - b * 3.0
    flip = 1.0 if math.cos(math.radians(ang)) >= 0 else -1.0
    on = lambda u, v=0.0: xform([(u * kx, v)], grip[0], grip[1], ang, 1.0, flip)[0]
    fore = on(8.4 if d else 9.6, 0.9)
    muzzle = on(18.6)
    far_side = -d if d else (-1 if r.back else 1)           # the hand under the fore-end
    near_side = -far_side                                   # the hand at the grip: his right

    def arm(side, hand, far=False):
        if p.acting:
            el = arm_to(r, side, hand[0], hand[1])[1]
        elif d:
            el = (cx + d * 3.6, sy + 5.2) if far else (cx - d * 1.8, sy + 4.0)
        else:
            el = (cx + side * 9.6, sy + (4.6 if side == near_side else 5.6))
        _arm(r, draw, r.shoulder(side), el, hand, far=far)

    def effects():
        if p.strike:
            burst(draw, muzzle[0], muzzle[1], 8.2 if r.front else 4.6, MUZZLE, points=6, rot=ang, core=(255, 248, 200))
        elif p.ready:
            if r.front:
                _smoke(draw, muzzle[0] + 3.0, muzzle[1] - 1.6)
            else:
                _smoke(draw, muzzle[0] - (0.8 if r.back else 0.0), muzzle[1] - 2.6)

    # --- behind the body ---
    if d:
        arm(-d, fore, far=True)
        _tube(r, draw, (cx - d * 4.6, r.hip_y + 1.0), (cx - d * 12.6, sy - 6.4))
    elif r.back:
        _rifle(draw, grip[0], grip[1], ang, flip, kx)
        arm(near_side, grip)
        if not p.acting:
            arm(far_side, fore)
    rig_legs(r, draw, OLIVE, BOOT)
    rig_torso(r, draw, OLIVE)
    # tactical vest over the shirt
    if d:
        vest = Poly([(cx - d * 3.0 + ln, sy - 1.4), (cx + d * 3.4 + ln, sy - 1.0), (cx + d * 4.6, wy + 1.0),
                     (cx - d * 4.2, wy + 1.0)])
    else:
        w = r.sh_w - 0.6
        vest = Poly([(cx - w + 1.2, sy - 1.8), (cx - 2.2, sy - 1.8), (cx, sy + 1.0),
                     (cx + 2.2, sy - 1.8), (cx + w - 1.2, sy - 1.8), (cx + w + 0.2, wy + 1.2),
                     (cx - w - 0.2, wy + 1.2)]) if not r.back else \
            Poly([(cx - w + 1.2, sy - 1.8), (cx + w - 1.2, sy - 1.8), (cx + w + 0.2, wy + 1.2), (cx - w - 0.2, wy + 1.2)])
    cel(draw, vest, VEST, sh=(1.2, 0.8))
    if not r.back:
        for s in ((-1, 1) if not d else (d,)):
            px = cx + s * 3.4 if not d else cx + d * 1.8
            cel(draw, RRect(px - 1.7, sy + 1.6, px + 1.7, sy + 4.6, 0.6), shade(VEST, 0.6), sh=(0.0, 0.5))
            stroke(draw, [(px - 1.5, sy + 2.4), (px + 1.5, sy + 2.4)], 0.5, shade(VEST, 1.6))
    rig_belt(r, draw, KHAKI, buckle=(196, 196, 206))
    # two grenades on the belt, at his left hip
    if d:
        _grenade(draw, cx + d * 0.4, wy + 5.6)
    else:
        k = -1 if r.back else 1
        _grenade(draw, cx + k * 4.0, wy + 5.8)
        _grenade(draw, cx + k * 7.6, wy + 5.2)
    if r.back:
        w = r.sh_w
        for s in (-1, 1):
            pauldron(r, draw, s, HELMET, trim=BRASS, size=0.9, tiers=1)
        _tube(r, draw, (cx + w + 1.6, r.hip_y + 3.0), (cx - w - 2.6, sy - 5.6), hw=2.9)
        if p.acting:
            _hand(draw, fore)
            _hand(draw, grip)
    elif d:
        arm(d, grip)
    else:
        arm(near_side, grip)
        arm(far_side, fore)
        for s in (-1, 1):
            pauldron(r, draw, s, HELMET, trim=BRASS, size=0.9, tiers=1)
    _scarf(r, draw)
    if d:
        pauldron(r, draw, d, HELMET, trim=BRASS, size=0.9, tiers=1)
    head_skull(r, draw, SKIN)
    if not r.back:
        head_face(r, draw, SKIN, iris=IRIS, mood="sharp", mouth="open" if p.strike else "set", brows=True,
                  brow_color=shade(HAIR, 0.8), tilt=0.5 if p.acting else 0.0)
        # a sticking plaster on the cheek: a plaster's own tan, lined softly
        # (lined in ink it was a brown smudge)
        bx, by = r.hx + (5.8 if not d else d * 4.2), r.head_cy + 6.3
        cel(draw, Poly(xform([(-1.8, -0.9), (1.8, -0.9), (1.8, 0.9), (-1.8, 0.9)], bx, by, -14.0 if d >= 0 else 14.0)), PLASTER,
            sh=None, lw=0.5, line_color=shade(PLASTER, 1.8))
    rig_hair(r, draw, HAIR, "crop", hat=True, skin=SKIN)
    _helmet(r, draw)
    if r.back:
        effects()
        return
    _rifle(draw, grip[0], grip[1], ang, flip, kx)
    _hand(draw, grip)
    _hand(draw, fore, far=bool(d))
    effects()


def main():
    generate_character("soldier", draw_func=draw_soldier)


if __name__ == "__main__":
    main()
