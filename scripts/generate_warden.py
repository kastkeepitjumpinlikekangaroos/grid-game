#!/usr/bin/env python3
"""Generate sprites/warden.png -- the Warden.

A jailer in heavy plate, in a fantasy MMO's dress: a round great helm whose
visor is a barred cell window, two yellow eyes glowing between the bars, a
band of gold round its brow and a darker bevor under the window (so the helm
is plates, not a grey ball); big pauldrons rimmed in gold; a crimson tabard
and, on his back, a crimson half cape with a gold keyhole on it; one big gold
key at his belt, a gold padlock for a shield on his right arm and a length of
chain ending in an open manacle swinging from his left fist. In profile the
padlock is on the arm nearest the camera and covers him as a shield does, the
chain held out ahead of him.

He is never still (sprite_base, "Poses"): standing, the chain swings from his
fist, the light in his visor swells and the cape's hem stirs. His attack is
the chain: he whirls it up over his helm, the padlock brought in across him
("ready"), and lashes it out taut at the target, the manacle snapping open in
a flash of the visor's yellow and the padlock swung clear ("strike").
"""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sprite_base import (
    Ell, Limb, Poly, RRect, arc_pts, bez, blob, burst, cel, clipped, generate_character, glow, hand_at,
    head_skull, ink, lit, pauldron, rig, rig_arm_to, rig_arms, rig_belt, rig_cape, rig_hand, rig_hand_at,
    rig_legs, rig_torso, shade, stroke,
)

STEEL = (144, 152, 176)
DARK = (84, 88, 108)
GOLD = (242, 196, 84)
CHAIN = (184, 192, 210)
GLOW = (255, 224, 110)
TABARD = (132, 42, 56)
VOID = (26, 24, 34)
CAPE = (158, 46, 60)        # the half cape: the tabard's crimson, a step up so its back is not a dark slab
CAPE_IN = (104, 32, 50)
LIT_CHAIN = (236, 232, 200)  # the chain thrown: lit by the lock's own light


def _links(draw, pts, size=1.3, color=CHAIN):
    """Chain links along a polyline, alternating face-on and edge-on."""
    total = []
    for i in range(len(pts) - 1):
        (x0, y0), (x1, y1) = pts[i], pts[i + 1]
        seg = math.hypot(x1 - x0, y1 - y0)
        n = max(1, int(round(seg / (size * 1.5))))
        for j in range(n):
            t = j / float(n)
            total.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, math.atan2(y1 - y0, x1 - x0)))
    for k, (x, y, a) in enumerate(total):
        if k % 2 == 0:
            cel(draw, Ell(x, y, size, size * 0.85), color, sh=None, line_color=ink(color), lw=0.55)
            Ell(x, y, size * 0.42, size * 0.3).draw(draw, fill=shade(color, 2.4))
        else:
            ca, sa = math.cos(a), math.sin(a)
            stroke(draw, [(x - ca * size * 0.9, y - sa * size * 0.9), (x + ca * size * 0.9, y + sa * size * 0.9)],
                   size * 0.72, shade(color, 1.0))


def _manacle(draw, x, y, r=1.9, turn=0.0):
    """The open cuff on the end of the chain; `turn` (degrees) is which way its mouth faces."""
    cel(draw, Limb(arc_pts(x, y, r, r, -50 + turn, 230 + turn, 14), [0.8 * r / 1.9] * 15, cap=True, cap0=True), CHAIN,
        sh=None, lw=0.6)


def _curve(pts, n=5):
    """A chain's path through its points, rounded (each corner cut once)."""
    out = [pts[0]]
    for i in range(1, len(pts) - 1):
        a, b, c = pts[i - 1], pts[i], pts[i + 1]
        out += bez(((a[0] + b[0]) / 2.0, (a[1] + b[1]) / 2.0), b, ((b[0] + c[0]) / 2.0, (b[1] + c[1]) / 2.0), n)
    return out + [pts[-1]]


def _helm(r, draw, light=0):
    """The great helm. `light` (0 to 2) is how far the glow in its window has swelled."""
    hx, hy, rx, ry, d = r.hx, r.head_cy, r.head_rx, r.head_ry, r.d
    cx0 = hx - d * 0.4
    helm = Ell(cx0, hy + 0.2, rx + 1.2, ry + 1.4)
    # the plate under the window (the bevor; from behind, the neck guard): a tone darker
    low = hy + (6.4 if r.back else 6.9)
    regions = [(Poly([(cx0 - 20, low), (cx0 + 20, low), (cx0 + 20, hy + 20), (cx0 - 20, hy + 20)]), shade(STEEL, 0.8))]
    cel(draw, helm, STEEL, sh=(1.8, 1.4), hi=(0.9, 0.9), regions=regions)
    # ridge over the crown and a knob on top
    stroke(draw, [(cx0 - d * 2.0, hy - ry - 0.6), (cx0 - d * 2.0 if not d else cx0 + d * 6.0, hy - ry + 4.0)] if d
           else [(cx0, hy - ry - 0.8), (cx0, hy - 2.6)], 1.4, shade(STEEL, 0.8))
    # a band of gold round the brow, over the window
    y0, y1 = hy - 5.5, hy - 3.0
    top = bez((cx0 - rx - 2, y0 + 1.1), (cx0, y0 - 0.7), (cx0 + rx + 2, y0 + 1.1), 8)
    bottom = bez((cx0 + rx + 2, y1 + 1.1), (cx0, y1 - 0.7), (cx0 - rx - 2, y1 + 1.1), 8)

    def band(l):
        Poly(top + bottom).draw(l, fill=GOLD)
        Poly(bez((cx0 + rx * 0.4, y0 - 1), (cx0 + rx, y0 + 1), (cx0 + rx + 2, y0 + 1.1), 4) +
             [(cx0 + rx + 2, y1 + 1.1), (cx0 + rx * 0.55, y1)]).draw(l, fill=shade(GOLD, 0.8))
        stroke(l, top, 0.5, ink(GOLD))
        stroke(l, bottom, 0.5, ink(GOLD))

    clipped(draw, Ell(cx0, hy + 0.2, rx + 0.7, ry + 0.9), band)
    cel(draw, Ell(cx0 - d * 1.0, hy - ry - 1.8, 2.5, 2.0), GOLD, sh=(0.5, 0.5), hi=(0.4, 0.4))
    if r.back:
        y = hy + 6.4
        k = (1.0 - ((y - hy - 0.2) / (ry + 1.4)) ** 2) ** 0.5
        w = (rx + 1.2) * k - 0.8
        stroke(draw, [(cx0 - w, y), (cx0 + w, y)], 1.0, shade(STEEL, 1.3))
        for s in (-1, 0, 1):
            Ell(cx0 + s * w * 0.62, y - 1.7, 0.7, 0.7).draw(draw, fill=lit(STEEL, 1.4))
        return
    # the visor: a cell window. A dark opening, the eyes glowing in it, and
    # the bars set so that each eye shows whole between two of them
    vx = cx0 + d * 3.0
    w = (rx - 1.4) if not d else rx * 0.62
    slot = RRect(vx - w, hy - 1.7, vx + w, hy + 5.5, 1.8)
    cel(draw, slot, VOID, sh=None, line_color=shade(STEEL, 1.9), lw=1.1)
    eyes = ((-1, vx - 4.4), (1, vx + 4.4)) if not d else ((d, vx + d * 3.2),)
    for side, ex in eyes:
        clipped(draw, slot, lambda l, ex=ex: glow(l, ex, hy + 2.1, 3.6 + light * 0.7, GLOW, 0.7 + light * 0.15, rings=2))
        Poly([(ex - side * 1.6, hy + 1.3), (ex + side * 1.6, hy + 0.1), (ex + side * 1.6, hy + 3.2),
              (ex - side * 1.6, hy + 3.9)]).draw(draw, fill=GLOW)
        Ell(ex + side * 0.2, hy + 2.1, 0.85, 0.8).draw(draw, fill=(255, 255, 236))
    bars = (vx - 6.6, vx - 2.2, vx + 2.2, vx + 6.6) if not d else (vx - d * 4.9, vx + d * 0.5, vx + d * 5.9)
    for x in bars:
        stroke(draw, [(x, hy - 1.4), (x, hy + 5.2)], 1.2, STEEL)
        stroke(draw, [(x + 0.45, hy - 1.2), (x + 0.45, hy + 5.0)], 0.4, shade(STEEL, 1.2))
    # rivets beside the window, breath holes in the bevor
    for s in ((-1, 1) if not d else (-d,)):
        Ell(cx0 + s * (rx - 0.4) if not d else vx + s * (w + 1.6), hy + 1.9, 0.7, 0.7).draw(draw, fill=lit(STEEL, 1.4))
    for s in ((-1, 1) if not d else (d,)):
        for k in range(3):
            bx = (cx0 + s * (2.6 + k * 1.8)) if not d else (vx + d * (1.0 + k * 1.8))
            Ell(bx, hy + 8.6 - (k * 0.3 if not d else 0.0), 0.5, 0.6).draw(draw, fill=shade(STEEL, 2.2))


def _padlock(r, draw, x, y, k=1.0):
    """The shield: a big gold padlock, keyhole and all."""
    cel(draw, Limb(arc_pts(x, y - 4.6 * k, 3.6 * k, 4.4 * k, 180, 360, 14), [1.3 * k] * 15), CHAIN, sh=None)
    body = RRect(x - 5.8 * k, y - 4.4 * k, x + 5.8 * k, y + 5.0 * k, 1.8 * k)
    cel(draw, body, GOLD, sh=(1.2, 1.2), hi=(0.7, 0.7))
    cel(draw, Ell(x, y - 0.4 * k, 1.5 * k, 1.5 * k), VOID, sh=None, line=False)
    Poly([(x - 0.8 * k, y), (x + 0.8 * k, y), (x + 0.5 * k, y + 2.6 * k), (x - 0.5 * k, y + 2.6 * k)]).draw(
        draw, fill=VOID)


def _keyhole(draw, x, y, k=1.0):
    """The device on his cape: a keyhole in gold."""
    blob(draw, [Ell(x, y, 2.3 * k, 2.3 * k),
                Poly([(x - 1.1 * k, y + 1.0 * k), (x + 1.1 * k, y + 1.0 * k), (x + 2.1 * k, y + 5.6 * k), (x - 2.1 * k, y + 5.6 * k)])],
         GOLD, sh=(0.5, 0.5), lw=0.6)


def _key(draw, x, y, behind, turn=1):
    """One big key hanging by its bow from the belt at (x, y); `behind` is the
    colour seen through the bow."""
    blob(draw, [Ell(x, y + 2.0, 2.2, 2.2), RRect(x - 0.7, y + 3.6, x + 0.7, y + 9.0, 0.4),
                RRect(x, y + 6.0, x + turn * 2.4, y + 7.0, 0.2), RRect(x, y + 7.8, x + turn * 2.0, y + 8.9, 0.2)],
         GOLD, sh=(0.5, 0.5), lw=0.6)
    Ell(x, y + 2.0, 0.95, 0.95).draw(draw, fill=behind)


def _knees(r, draw):
    """A steel cop on each knee."""
    for side in ((-1, 1) if not r.d else (-r.d, r.d)):
        hx0, hy0 = r.hip(side)
        fx, fy = r.foot(side)
        near = r.near(side)
        kx, ky = hx0 + (fx - hx0) * 0.5, hy0 + (fy - hy0) * 0.5
        cel(draw, Ell(kx + r.d * 0.5, ky, 2.9, 2.1), STEEL if near else shade(STEEL, 0.6), sh=(0.6, 0.5), lw=0.8)


def _lash(draw, fist, end, turn):
    """The chain thrown taut from the fist to its manacle, which snaps open in a flash."""
    glow(draw, end[0], end[1], 7.0, GLOW, 0.8)
    burst(draw, end[0], end[1], 5.6, GLOW, points=6, rot=turn)
    _links(draw, [fist, end], 1.5, color=LIT_CHAIN)
    _manacle(draw, end[0], end[1], 2.8, turn=turn)


def draw_warden(draw, ox, oy, direction, frame):
    r = rig(ox, oy, direction, frame, build=1.25, main=0)        # he places his own arms
    p, d, cx = r.pose, r.d, r.cx
    swing = [0.0, 1.2, 0.0, -1.2][frame] if p.kind == "walk" else (0.0, 0.7, 1.3)[p.t]
    light = p.t if p.idle else (2 if p.strike else 0)
    if d:
        _draw_profile(r, draw, p, swing, light)
        return
    lock_side = -1 if not r.back else 1          # his right arm
    s = -lock_side                               # the chain's: his left fist
    crown = r.head_cy - r.head_ry - 1.2          # the top of the helm

    # --- the chain and the padlock, by pose ---
    fist = lock = whirl = lash = None
    if p.ready:
        # whirled up over the helm, the padlock in across him
        fist = (cx + s * (r.sh_w + 6.4), r.sh_y - 4.4)
        whirl = [fist, (cx + s * 17.0, crown + 6.0), (cx + s * 11.5, crown - 5.2), (cx + s * 1.5, crown - 8.6),
                 (cx - s * 4.5, crown - 7.4)]
        lock = (cx + lock_side * 3.6, r.waist_y - 1.6)
    elif p.strike and r.back:
        # lashed away up the screen, past the helm
        fist = (cx + s * (r.sh_w + 4.0), r.sh_y - 3.6)
        lash = (fist, (cx + s * 17.4, crown - 2.0), -90.0)
        lock = (cx + lock_side * (r.sh_w + 6.6), r.hip_y - 3.2)
    elif p.strike:
        # lashed at the camera: taut down the screen, the manacle at his feet
        fist = (cx + s * 7.6, r.waist_y + 0.4)
        lash = (fist, (cx + s * 18.4, r.base_y - 5.2), 60.0 if s > 0 else 120.0)
        lock = (cx + lock_side * (r.sh_w + 6.6), r.hip_y - 3.2)

    rig_cape(r, draw, CAPE, lining=CAPE_IN, layer="under", length=r.hip_y + 4.5)
    if lash and r.back:
        _lash(draw, *lash)                        # beyond him
    rig_legs(r, draw, DARK, shade(STEEL, 1.2), width=1.1)
    _knees(r, draw)
    rig_torso(r, draw, STEEL)
    cel(draw, Poly([(cx - 3.4, r.sh_y + 0.4), (cx + 3.4, r.sh_y + 0.4), (cx + 3.8, r.hip_y + 3.0), (cx, r.hip_y + 4.6),
                    (cx - 3.8, r.hip_y + 3.0)]), TABARD, sh=(0.8, 0.0))
    rig_belt(r, draw, shade(DARK, 1.2), buckle=GOLD)
    if r.back:
        rig_cape(r, draw, CAPE, lining=CAPE_IN, layer="over", length=r.hip_y + 4.5)
        _keyhole(draw, cx + r.wind * 0.4, r.sh_y + 3.6)
    # the key on his left hip
    _key(draw, cx + s * 4.4, r.waist_y + 2.0, TABARD if not r.back else CAPE, turn=s)

    if fist is None:
        rig_arms(r, draw, DARK, STEEL, layer="near", hands=False)
        h = hand_at(r, s)
        hl = hand_at(r, lock_side)
        lock = (hl[0] + lock_side * 1.6, hl[1] - 3.0)
    else:
        h = rig_arm_to(r, draw, s, fist[0], fist[1], DARK, hand=False)
        hl = rig_arm_to(r, draw, lock_side, lock[0] - lock_side * 1.2, lock[1] + 2.6, DARK, hand=False)
    for side in (-1, 1):
        pauldron(r, draw, side, STEEL, trim=GOLD, size=1.12, drop=0.8, out=1.2)
    head_skull(r, draw, STEEL, ears=False)
    _helm(r, draw, light)

    # the chain from his left fist, the manacle on its end
    if whirl:
        pts = _curve(whirl)
        _links(draw, pts, 1.4)
        _manacle(draw, pts[-1][0] - s * 1.6, pts[-1][1] + 1.2, 2.2, turn=90.0 * s)
    elif lash and not r.back:
        _lash(draw, *lash)
    elif not lash:
        end = (h[0] + s * 3.4 + swing * 1.3, h[1] + 5.8)
        _links(draw, [(h[0], h[1] + 1.0), ((h[0] + end[0]) / 2 - s * 0.6, h[1] + 4.0), end], 1.4)
        _manacle(draw, end[0] + s * 0.5, end[1] + 2.0)
    rig_hand_at(r, draw, s, h, STEEL)
    rig_hand_at(r, draw, lock_side, hl, STEEL)
    _padlock(r, draw, lock[0], lock[1], 1.0 if not r.back else 0.95)


def _draw_profile(r, draw, p, swing, light):
    """The padlock on the arm nearest the camera, covering him as a shield
    does; the chain held out ahead of him in the far fist."""
    d, cx = r.d, r.cx
    crown = r.head_cy - r.head_ry - 1.2
    lock = (cx + d * (0.6 - r.ph * 1.0), r.waist_y + 2.4)
    rig_cape(r, draw, CAPE, lining=CAPE_IN, layer="under", length=r.hip_y + 4.5)
    if p.ready:
        # the chain whirled up from behind the helm and over it
        fist = rig_arm_to(r, draw, -d, cx - d * 4.0, r.sh_y - 5.4, DARK, hand=False)
        pts = _curve([fist, (cx - d * 16.0, crown + 9.0), (cx - d * 12.0, crown - 4.6), (cx - d * 2.5, crown - 8.6),
                      (cx + d * 4.0, crown - 7.4)])
        _links(draw, pts, 1.4)
        _manacle(draw, pts[-1][0] + d * 1.6, pts[-1][1] + 1.2, 2.2, turn=-90.0 * d)
        lock = (cx + d * 2.4, r.waist_y + 1.2)
    elif p.strike:
        # and lashed out ahead, taut
        fist = rig_arm_to(r, draw, -d, cx + d * 6.4, r.sh_y + 3.2, DARK, hand=False)
        _lash(draw, fist, (cx + d * 18.6, r.sh_y + 2.6), 0.0 if d > 0 else 180.0)
        rig_hand_at(r, draw, -d, fist, STEEL)
        lock = (cx - d * 2.2, r.waist_y + 2.6)
    else:
        far = dict(reach=0.5, out=6.6)
        rig_arms(r, draw, DARK, STEEL, layer="far", **far)
        h = hand_at(r, -d, **far)
        end = (h[0] + d * 0.8 + swing, h[1] + 7.6)
        _links(draw, [(h[0], h[1] + 1.0), ((h[0] + end[0]) / 2 + swing * 0.4, h[1] + 4.4), end], 1.4)
        _manacle(draw, end[0] + swing * 0.2, end[1] + 2.0)
        rig_hand(r, draw, -d, STEEL, **far)
    rig_legs(r, draw, DARK, shade(STEEL, 1.2), width=1.1)
    _knees(r, draw)
    rig_torso(r, draw, STEEL)
    rig_belt(r, draw, shade(DARK, 1.2), buckle=GOLD)
    if p.acting:
        rig_arm_to(r, draw, d, lock[0] - d * 1.0, lock[1] + 1.0, DARK, hand=False)
    else:
        rig_arms(r, draw, DARK, STEEL, layer="near", hands=False)
    _padlock(r, draw, lock[0], lock[1], 0.92)
    pauldron(r, draw, d, STEEL, trim=GOLD, size=1.12)        # over the padlock's shackle: the shoulder is above the shield
    head_skull(r, draw, STEEL, ears=False)
    _helm(r, draw, light)


def main():
    generate_character("warden", draw_func=draw_warden)


if __name__ == "__main__":
    main()
