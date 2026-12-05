#!/usr/bin/env python3
"""Generate sprites/plaguedoctor.png -- the Plague Doctor.

A wide-brimmed black hat (a brass buckle on its red band) over a bone-white
beaked mask with two round green lenses for eyes, strapped over a leather
cowl (the back of his head, with the strap's brass buckle); a long coat hemmed
in the band's red, with a shoulder cape and a belt of glowing vials, long
leather gauntlets; an alchemist's satchel on his back with a stoppered flask
of the green stuff strapped to either side of it (what his back carries); a
flask of it by the neck in his right hand; and in his left his focus, a big
brass lantern burning with sickly green flame, a halo of its light round it.

He is never still (sprite_base, "Poses"): standing, the lantern's flame leans
and gutters and its light swells, his lenses catch it, the coat's hem stirs.
His attack is the lantern's: he swings it up and back, the flame flaring
("ready"), and thrusts it out at the target, the fire bursting from it green
and his other hand thrown wide ("strike").
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sprite_base import (
    Ell, Limb, Poly, RRect, arm_pts, arm_to, burst, cel, generate_character, glow, head_skull, ink, lit, rig,
    rig_arm_to, rig_arms, rig_belt, rig_hand_at, rig_legs, rig_robe, shade, stroke, xform,
)

COAT = (70, 62, 84)
HAT = (50, 44, 60)
BAND = (170, 58, 60)
MASK = (238, 228, 202)
LENS = (132, 240, 120)
LEATHER = (132, 90, 62)
COWL = (116, 78, 56)
STRAP = (74, 50, 44)
BRASS = (216, 172, 82)
FLAME = (170, 255, 124)
VIAL = (120, 226, 110)
FLASH_RIM = (36, 124, 64)       # round the lantern's burst: a green deep enough to hold on grass


def _hat(r, draw):
    hx, hy, rx, ry, d = r.hx, r.head_cy, r.head_rx, r.head_ry, r.d
    cx0 = hx - d * 0.8
    by = hy - 5.8
    brim = Ell(cx0 + d * 1.2, by, 16.8 if not d else 15.4, 4.4)
    cel(draw, brim, HAT, sh=(0.0, 1.4))
    crown = Poly([(cx0 - 7.6, by + 0.4), (cx0 - 7.0, by - 9.2), (cx0 - 5.6, by - 10.6), (cx0 + 5.6, by - 10.6),
                  (cx0 + 7.0, by - 9.2), (cx0 + 7.6, by + 0.4)])
    cel(draw, crown, HAT, sh=(1.6, 0.6), hi=(0.6, 0.6))
    cel(draw, Poly([(cx0 - 7.6, by + 0.4), (cx0 + 7.6, by + 0.4), (cx0 + 7.4, by - 2.4), (cx0 - 7.4, by - 2.4)]),
        BAND, sh=None)
    if not r.back:
        # the band's buckle
        bx = cx0 + d * 4.4
        cel(draw, RRect(bx - 1.7, by - 2.9, bx + 1.7, by + 0.9, 0.5), BRASS, sh=(0.4, 0.4), lw=0.6)
        RRect(bx - 0.6, by - 1.8, bx + 0.6, by - 0.2, 0.2).draw(draw, fill=shade(BAND, 0.8))


def _mask(r, draw, light=0):
    """The head: a leather cowl, and strapped over the front of it the bone
    mask with its lenses and beak. From behind, the cowl and the buckle.
    `light` (0 to 2) is how far the lenses' glow has swelled."""
    hx, hy, rx, ry, d = r.hx, r.head_cy, r.head_rx, r.head_ry, r.d
    head_skull(r, draw, COWL, ears=False)
    if r.back:
        # a seam down the cowl, the mask's strap across it, buckled behind
        stroke(draw, [(hx, hy - 3.0), (hx, hy + ry - 1.0)], 0.6, shade(COWL, 1.4))
        stroke(draw, [(hx - rx + 0.7, hy + 1.2), (hx + rx - 0.7, hy + 1.2)], 1.7, STRAP)
        cel(draw, RRect(hx - 1.6, hy - 0.4, hx + 1.6, hy + 2.8, 0.5), BRASS, sh=(0.4, 0.4), lw=0.7)
        Ell(hx, hy + 1.2, 0.6, 0.8).draw(draw, fill=STRAP)
        return
    if d:
        # the strap, from the mask's edge round to the back of the head
        stroke(draw, [(hx - d * (rx - 0.7), hy + 1.6), (hx, hy + 1.6)], 1.6, STRAP)
        cel(draw, Ell(hx + d * 2.6, hy + 0.5, rx - 2.9, ry - 0.7), MASK, sh=(0.8, 0.9))
        # the beak in profile: long, curved, pointing forward and down
        bx = hx + d * (rx - 1.4)
        beak = Poly([(bx - d * 2.0, hy + 1.4), (bx + d * 5.0, hy + 3.6), (bx + d * 9.4, hy + 7.6),
                     (bx + d * 10.4, hy + 9.6), (bx + d * 6.4, hy + 9.4), (bx - d * 0.6, hy + 9.8)])
        cel(draw, beak, MASK, sh=(0.0, 1.2))
        stroke(draw, [(bx + d * 0.6, hy + 5.6), (bx + d * 8.4, hy + 8.6)], 0.5, shade(MASK, 1.6))
        Ell(bx + d * 2.6, hy + 4.4, 0.5, 0.4).draw(draw, fill=shade(MASK, 2.5))
        lenses = ((hx + d * 4.0, 3.2),)
    else:
        cel(draw, Ell(hx, hy + 0.6, rx - 1.4, ry - 0.8), MASK, sh=(0.9, 0.9))
        beak = Poly([(hx - 4.2, hy + 3.4), (hx + 4.2, hy + 3.4), (hx + 3.0, hy + 8.6), (hx + 1.0, hy + 13.4),
                     (hx, hy + 14.4), (hx - 1.0, hy + 13.4), (hx - 3.0, hy + 8.6)])
        cel(draw, beak, MASK, sh=(1.4, 0.6))
        stroke(draw, [(hx, hy + 5.0), (hx, hy + 12.4)], 0.5, shade(MASK, 1.5))
        for s in (-1, 1):
            Ell(hx + s * 1.4, hy + 5.4, 0.45, 0.35).draw(draw, fill=shade(MASK, 2.5))
        lenses = ((hx - 5.0, 3.4), (hx + 5.0, 3.4))
    for (lx, rad) in lenses:
        glow(draw, lx, hy + 1.6, rad + 1.6 + light * 0.6, LENS, 0.55 + light * 0.15, rings=2)
        cel(draw, Ell(lx, hy + 1.6, rad, rad), BRASS, sh=(0.5, 0.5))
        cel(draw, Ell(lx, hy + 1.6, rad - 1.0, rad - 1.0), LENS if light < 2 else lit(LENS, 1.2), sh=(0.6, 0.6),
            tone=shade(LENS, 0.8), line=False)
        # the catchlight slides across the glass as he stands
        Ell(lx - 0.9 + light * 0.5, hy + 0.6 + light * 0.15, 0.8, 0.8).draw(draw, fill=(255, 255, 255))


def _capelet(r, draw):
    cx, d = r.cx + r.lean * 0.8, r.d
    y0 = r.sh_y - 2.6
    if d:
        shape = Poly([(cx - d * 4.6, y0), (cx + d * 4.0, y0), (cx + d * 6.0, r.sh_y + 4.4), (cx - d * 7.0, r.sh_y + 4.8)])
    else:
        w = r.sh_w + 2.4
        shape = Poly([(cx - w + 2.6, y0), (cx + w - 2.6, y0), (cx + w, r.sh_y + 4.2), (cx + 2.0, r.sh_y + 5.6),
                      (cx - 2.0, r.sh_y + 5.6), (cx - w, r.sh_y + 4.2)])
    cel(draw, shape, shade(COAT, 0.5), sh=(1.2, 0.8))


def _gauntlet(r, draw, side, pts):
    """The glove's long cuff up the forearm, so the hands are not two knobs
    on the ends of the belt."""
    _, e, w, _ = pts
    col = LEATHER if r.near(side) else shade(LEATHER, 0.6)
    top = ((e[0] + w[0]) / 2.0, (e[1] + w[1]) / 2.0 - 0.6)
    cel(draw, Limb([top, w], [2.9, 2.3]), col, sh=(0.5, 0.3))


def _vial(draw, x, y):
    """A stoppered vial hung from the belt, glowing."""
    cel(draw, RRect(x - 1.4, y + 0.9, x + 1.4, y + 5.2, 1.0), VIAL, sh=(0.5, 0.0), line_color=ink(VIAL), lw=0.6)
    Ell(x - 0.5, y + 2.2, 0.45, 0.9).draw(draw, fill=(232, 255, 214))
    cel(draw, RRect(x - 0.9, y - 0.2, x + 0.9, y + 1.1, 0.3), BRASS, sh=None, lw=0.5)


def _flask(draw, x, y, k=1.0, near=True, lit_up=True):
    """A round-bottomed flask of the green stuff, held by its neck at (x, y): the cork and the
    neck's top over the hand, the fat bulb under it."""
    col = VIAL if near else shade(VIAL, 0.6)
    if lit_up and near:
        glow(draw, x, y + 4.0 * k, 4.8 * k, VIAL, 0.5, rings=2)
    cel(draw, RRect(x - 1.0 * k, y - 4.2 * k, x + 1.0 * k, y + 2.0 * k, 0.3), (226, 246, 214) if near else (150, 170, 150),
        sh=None, line_color=ink(VIAL), lw=0.6)
    cel(draw, Ell(x, y + 4.0 * k, 2.8 * k, 2.6 * k), col, sh=(0.6, 0.5), line_color=ink(VIAL), lw=0.7)
    if near:
        Ell(x - 0.9 * k, y + 3.2 * k, 0.6 * k, 0.9 * k).draw(draw, fill=(232, 255, 214))
    cel(draw, RRect(x - 1.2 * k, y - 5.4 * k, x + 1.2 * k, y - 3.9 * k, 0.3), LEATHER if near else shade(LEATHER, 0.6),
        sh=None, lw=0.5)


def _gout(draw, x, y, ang, length, w):
    """A tongue of the lantern's fire thrown out along `ang`: the cast, on the strike's frame."""
    def tongue(k, back=0.0):
        return Poly(xform([(back, -w * 0.5 * k), (length * 0.45 * k, -w * 0.66 * k), (length * 0.8 * k, -w * 0.2 * k),
                           (length * k, w * 0.1), (length * 0.6 * k, w * 0.5 * k), (back, w * 0.5 * k)], x, y, ang))
    tongue(1.0).draw(draw, fill=FLAME, outline=FLASH_RIM, width=0.8)
    tongue(0.62, 0.4).draw(draw, fill=(232, 255, 206))


def _satchel(r, draw):
    """On his back: a leather satchel, buckled, a flask strapped upright to each side of it."""
    cx, d = r.cx, r.d
    top = r.sh_y + 1.6
    if d:
        x0, x1 = cx - d * 3.4, cx - d * 9.6
        _flask(draw, cx - d * 8.0, top + 2.0, 0.8)
        cel(draw, RRect(min(x0, x1), top + 0.6, max(x0, x1), top + 8.4, 1.4), LEATHER, sh=(0.8, 0.8))
        cel(draw, RRect(min(x0, x1), top + 0.6, max(x0, x1), top + 3.6, 1.2), shade(LEATHER, 0.6), sh=None, lw=0.7)
        Ell(cx - d * 8.0, top + 3.7, 0.9, 0.9).draw(draw, fill=BRASS)
        return
    for side in (-1, 1):
        _flask(draw, cx + side * 7.0, top + 3.2, 0.86)
        stroke(draw, [(cx + side * 4.6, top - 2.6), (cx + side * 4.0, top + 1.6)], 1.3, STRAP)
    cel(draw, RRect(cx - 5.2, top, cx + 5.2, top + 8.6, 1.5), LEATHER, sh=(1.0, 0.8))
    cel(draw, RRect(cx - 5.2, top, cx + 5.2, top + 3.6, 1.3), shade(LEATHER, 0.6), sh=None, lw=0.7)
    cel(draw, RRect(cx - 1.3, top + 2.4, cx + 1.3, top + 5.2, 0.5), BRASS, sh=(0.4, 0.4), lw=0.6)


def _lantern(draw, x, y, k=1.0, flick=0.0, flare=0.0, light=0):
    """The lantern hung from a hand at (x, y): a brass cage round a green flame, its light a
    halo round it. `flick` leans the flame, `flare` (0 to 1) feeds it, `light` (0 to 2) swells
    the halo."""
    y += 1.4
    glow(draw, x, y + 5.4 * k, (6.6 + light * 0.8 + flare * 2.6) * k, FLAME, 0.5 + flare * 0.3)
    stroke(draw, [(x, y - 0.6), (x, y + 1.0 * k)], 0.8, BRASS)
    cel(draw, Poly([(x - 3.0 * k, y + 2.0 * k), (x + 3.0 * k, y + 2.0 * k), (x + 1.7 * k, y + 0.5 * k), (x - 1.7 * k, y + 0.5 * k)]),
        BRASS, sh=None)
    body = RRect(x - 3.2 * k, y + 2.0 * k, x + 3.2 * k, y + 8.9 * k, 0.9 * k)
    cel(draw, body, (220, 255, 200), sh=None, line_color=ink(BRASS))
    tip = y + (3.0 - flare * 0.8) * k
    Poly([(x - (1.9 + flare * 0.5) * k, y + 8.0 * k), (x + flick * k, tip), (x + (1.9 + flare * 0.5) * k, y + 8.0 * k)]).draw(
        draw, fill=FLAME)
    Ell(x + flick * 0.3 * k, y + 6.9 * k, (0.9 + flare * 0.4) * k, (1.2 + flare * 0.6) * k).draw(draw, fill=(250, 255, 236))
    for sx in (-3.2 * k, 3.2 * k):
        stroke(draw, [(x + sx, y + 2.0 * k), (x + sx, y + 8.9 * k)], 0.8, BRASS)
    cel(draw, RRect(x - 3.5 * k, y + 8.9 * k, x + 3.5 * k, y + 10.3 * k, 0.5), BRASS, sh=None)


def draw_plaguedoctor(draw, ox, oy, direction, frame):
    r = rig(ox, oy, direction, frame, head=0.95, main=0)        # he places his own arms
    p, d, cx = r.pose, r.d, r.cx
    s = (1 if not r.back else -1) if not d else d                 # the lantern's side: his left hand
    o = -s                                                         # the flask's
    out = 1.4 if not d else 0.6
    t = p.t if p.idle else 0
    flick = [0.0, 0.5, 0.0, -0.5][frame] if p.kind == "walk" else (0.0, 0.7, -0.6)[t]
    light = t if p.idle else (2 if p.strike else 1 if p.ready else 0)

    # --- a cast: where the lantern is swung to, and the other hand ---
    lamp = flask = flash = None
    lamp_k, flare = 1.0, 0.0
    if p.ready:
        flare = 0.6
        if d:
            lamp, flask = (cx - d * 7.6, r.sh_y - 3.8), (cx + d * 8.6, r.sh_y + 3.6)        # swung up behind him
        else:
            lamp = (cx + s * (r.sh_w + 7.0), r.sh_y - 8.6)                               # held up high beside him
            flask = (cx + o * (r.sh_w + 2.6), r.hip_y - 3.0)
    elif p.strike:
        flare = 1.0
        if d:
            lamp, flask = (cx + d * 9.6, r.sh_y + 0.4), (cx - d * 7.0, r.sh_y + 5.6)
            flash = (lamp[0] + d * 1.0, lamp[1] + 7.0, 7.6, 0.0 if d > 0 else 180.0)
        elif r.back:
            lamp, lamp_k = (cx + s * (r.sh_w + 4.8), r.sh_y - 6.6), 0.9                  # thrust away up the screen
            flask = (cx + o * (r.sh_w + 5.0), r.sh_y + 4.6)
            flash = (lamp[0] + s * 1.2, lamp[1] + 5.0, 7.4, -90.0)
        else:
            lamp, lamp_k = (cx + s * 3.6, r.waist_y - 3.4), 1.2                          # thrust at the camera
            flask = (cx + o * (r.sh_w + 5.4), r.sh_y + 4.0)
            flash = (lamp[0], lamp[1] + 8.4, 8.8, 90.0)

    def arm(side, at, lift=0.0):
        """One arm, its gauntlet; the hand is left for after what it holds."""
        if at is None:
            oo = out if side == s else 0.0
            pts = arm_pts(r, side, 0.0, lift, oo)
            rig_arms(r, draw, COAT, LEATHER, hands=False, out=oo, lift=lift, sides=(side,))
        else:
            pts = arm_to(r, side, at[0], at[1])
            rig_arm_to(r, draw, side, at[0], at[1], COAT, hand=False)
        _gauntlet(r, draw, side, pts)
        return pts[3]

    def held_flask(h, near=True):
        _flask(draw, h[0], h[1] + 0.6, 0.9, near=near)
        rig_hand_at(r, draw, o, h, LEATHER)

    def burst_out():
        if flash:
            burst(draw, flash[0], flash[1], flash[2], FLAME, points=6, rot=0, rim=FLASH_RIM)
            burst(draw, flash[0], flash[1], flash[2] * 0.8, FLAME, points=6, rot=30, rim=FLASH_RIM)

    # --- behind the body ---
    if d:
        if not r.back:
            _satchel(r, draw)
        held_flask(arm(o, flask), near=False)
    elif r.back and p.strike:
        burst_out()                                   # the fire is beyond him
    rig_legs(r, draw, shade(COAT, 1.0), shade(LEATHER, 1.0))
    rig_robe(r, draw, COAT, trim=shade(BAND, 0.4), flare=3.6, split=True)
    if r.back:
        # the coat's back vent
        stroke(draw, [(cx, r.waist_y + 3.6), (cx + r.wind * 0.6, r.base_y - 4.6)], 0.7, shade(COAT, 1.5))
    rig_belt(r, draw, STRAP, buckle=BRASS)
    if not r.back:
        for x in ((-4.0, 4.2) if not d else (d * 2.6,)):
            _vial(draw, cx + x, r.waist_y + 2.0)
    _capelet(r, draw)
    hands = {}
    for side in ((-1, 1) if not d else (d,)):
        hands[side] = arm(side, lamp if side == s else flask, lift=1.6 if side == s else 0.0)
    if r.back:
        _satchel(r, draw)                              # over his back, its flasks over his arms
    _mask(r, draw, light)
    _hat(r, draw)
    if not d:
        held_flask(hands[o])
    if not (r.back and p.strike):
        burst_out()
    _lantern(draw, hands[s][0], hands[s][1], lamp_k, flick, flare, light)
    rig_hand_at(r, draw, s, hands[s], LEATHER)
    if p.strike:
        # the fire thrown out of it at the target: ahead of him, at the camera, or away up the screen
        fx, fy, fr, ang = flash
        if d:
            _gout(draw, fx + d * 2.6, fy - 0.6, ang, 9.6, 5.4)
        elif r.back:
            _gout(draw, fx, fy - 5.6 * lamp_k, ang, 8.0, 5.0)
        else:
            _gout(draw, fx, fy + 3.2, ang, 7.6, 6.4)


def main():
    generate_character("plaguedoctor", draw_func=draw_plaguedoctor)


if __name__ == "__main__":
    main()
