#!/usr/bin/env python3
"""Generate sprites/wraith.png -- the Wraith.

A spectral assassin: a sharply peaked hood with nothing in it but two glowing
eyes, a cloak that frays into swaying tatters instead of legs, clawed ghost
hands held out in front of it, and two soul flames at its sides.

It floats: the tatters end three units and more over the ground in every
frame (the whole figure bobs on top of that), so there is daylight between it
and its shadow. It hangs high in its frame (RISE), a long shroud under the
great hood, not a head on a tuft of rags. From behind, where there is no face to carry it, the hood is
ridged down its seam (a lit plane and a shaded one) and two folds fall down
the cloak; in profile the hem is swept back, as if it were always drifting.

Its dress is a dead thing's finery: a ragged mantle of deep blue over the
shoulders, its ends standing out in points, a tone darker than anything else
on it, so the teal hood and the teal shroud are two things with a dark one
between them; a collar of pale metal round the hood's foot, clasped at the
throat round a soul's light, a rune of the same light on the mantle's back,
and a broken shackle of the pale metal on each wrist.

It is never still (sprite_base, "Poses"). Standing, it rises and sinks with
its breath, the tatters sway, the two souls bob by turns and flicker, and the
light in its eyes swells. Its attack is the soul bolt it throws: one of its
two souls is drawn into a raised claw, swollen and bright ("ready": beside
the hood head-on and from behind, drawn back behind it in profile), and
hurled, the claw thrust out with its fingers spread, a burst of soul light
where the flame left it, the eyes flaring ("strike").
"""

import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sprite_base import (
    Ell, Limb, Poly, arm_pts, arm_to, blob, burst, cel, clipped, face_anchor, gem, generate_character, glow,
    hood_opening, hood_shape, ink, pose, rig, rig_hood, rune, shade, stroke,
)

CLOAK = (56, 132, 138)
WISP = (118, 210, 204)
GLOW = (160, 255, 238)
HANDS = (178, 238, 230)
VOID = (18, 30, 40)
DEEP = (34, 64, 100)        # the mantle: the darkest cloth on it
BONE = (212, 236, 228)      # its pale metal: the clasp, the shackles

PEAK = 6.0          # how far the hood's point stands off its dome
RISE = 3.0          # it hangs this much higher in its frame than a figure on its feet would stand,
FLOAT = 9.6 - RISE  # and its shroud is that much longer: the tatters start this far under its "soles"


def _tick(r):
    """What sways and flickers goes by this: the walk's frame, or standing idle its step."""
    return r.frame if r.pose.kind == "walk" else r.pose.t


def _cloak(r, draw):
    cx, d = r.cx, r.d
    top = r.sh_y - 2.4
    notch = r.base_y - FLOAT
    ph = _tick(r) * math.pi / 2.0
    blown = r.wind if r.act else 0.0                # in an attack the hem streams
    fade = [Poly([(cx - 24, notch + 1.2), (cx + 24, notch + 1.2), (cx + 24, notch + 9), (cx - 24, notch + 9)])]
    if d:
        front = cx + d * 5.6
        pts = [(cx - d * 3.4, top), (cx + d * 2.6, top), (cx + d * 4.4, top + 1.8), (front, notch)]
        # swept back: each tatter longer than the one before it and its tip
        # behind its root, the last trailing
        for i, (u, drop, nu, ny) in enumerate(((2.2, 3.0, 3.8, 0.2), (6.4, 4.2, 7.8, 0.7), (10.8, 5.0, 11.6, 1.2),
                                               (15.4, 3.8, 0.0, 0.0))):
            pts.append((front - d * (u + blown * 0.45 * (i + 1)), notch + drop + math.sin(ph + i) * 0.8))
            if nu:
                pts.append((front - d * nu, notch + ny))
        pts += [(cx - d * 8.8, notch - 2.4), (cx - d * 4.6, top + 1.6)]
    else:
        w = r.sh_w
        xr, xl = cx + w + 6.0, cx - w - 6.0
        pts = [(cx - w + 1.8, top), (cx + w - 1.8, top), (cx + w - 0.3, top + 1.1), (cx + w, r.sh_y + 0.6),
               (xr, notch)]
        drops = (4.6, 3.2, 5.0, 3.2, 4.6)       # torn to different lengths
        n = len(drops)
        for i in range(n):
            x = xr + (xl - xr) * (i + 0.5) / n
            pts.append((x + r.wind * 0.6, notch + drops[i] + math.sin(ph + i * 1.3) * 0.9 + abs(blown) * 0.5))
            if i < n - 1:
                pts.append((xr + (xl - xr) * (i + 1.0) / n, notch + (0.8 if i % 2 else 0.0)))
        pts += [(xl, notch), (cx - w, r.sh_y + 0.6), (cx - w + 0.3, top + 1.1)]
    shape = Poly(pts)
    under = (Ell(r.hx - d * 1.0, top + 4.6, 10.5, 3.2), shade(CLOAK))      # the hood's shadow on it
    cel(draw, shape, CLOAK, sh=(1.6, 0.8), regions=[under] + [(f, WISP) for f in fade])
    if d:
        return
    if r.back:
        # two folds falling from the shoulders to the tears in the hem
        for s in (-1, 1):
            stroke(draw, [(cx + s * 2.6, r.sh_y + 7.0), (cx + s * 4.9, notch + 0.6)], 0.7, shade(CLOAK, 1.4))
    else:
        # the seam down the front, where the cloak closes
        stroke(draw, [(cx, r.sh_y + 7.0), (cx, notch + 0.4)], 0.7, shade(CLOAK, 1.4))


def _mantle(r, draw):
    """The ragged mantle on its shoulders, under the hood's drape: wider than the shroud, its ends
    standing out in points, its hem torn into more."""
    cx, d = r.cx, r.d
    top, y0 = r.sh_y - 1.5, r.sh_y + 6.2
    sway = r.wind * 0.5
    if d:
        ln = r.lean * 0.8
        hem = [(cx + d * 5.0, y0 + 2.6), (cx + d * 2.4, y0 - 0.4), (cx + d * 0.4, y0 + 1.8), (cx - d * 1.8, y0 - 0.6),
               (cx - d * 4.2, y0 + 3.0), (cx - d * 6.2, y0 - 0.4), (cx - d * 10.8, y0 - 0.2)]
        hem = [(x - d * abs(sway) * (0.4 + i * 0.12), y) for i, (x, y) in enumerate(hem)]
        pts = [(cx - d * 5.2 + ln, top), (cx + d * 4.4 + ln, top), (cx + d * 6.8 + ln * 0.6, r.sh_y + 3.4)] + hem + \
            [(cx - d * 7.4 + ln * 0.6, r.sh_y + 2.4)]
    else:
        w = r.sh_w + 4.4
        pts = [(cx - r.sh_w + 1.0, top), (cx + r.sh_w - 1.0, top), (cx + w - 1.6, r.sh_y + 1.8),
               (cx + w + 1.8, r.sh_y + 0.6), (cx + w, r.sh_y + 3.4)]
        n = 5
        for i in range(n):
            x = cx + w - 2.0 * w * (i + 0.5) / n
            pts.append((x + sway, y0 + (3.0 if i % 2 == 0 else 1.8)))
            if i < n - 1:
                pts.append((cx + w - 2.0 * w * (i + 1.0) / n, y0 - 0.5))
        pts += [(cx - w, r.sh_y + 3.4), (cx - w - 1.8, r.sh_y + 0.6), (cx - w + 1.6, r.sh_y + 1.8)]
    cel(draw, Poly(pts), DEEP, sh=(1.3, 0.7), lw=0.9)
    if r.back:
        # a rune of soul light on its back
        hot = r.act is not None
        glow(draw, cx, r.sh_y + 5.6, 4.0 if hot else 2.8 + 0.5 * r.pose.t, GLOW, 1.0 if hot else 0.7)
        rune(draw, cx, r.sh_y + 5.6, 2.3, GLOW, kind=3, width=0.9)


def _collar(r, draw):
    """A collar of pale metal round the foot of the hood, and at the throat its clasp, round a
    soul's light."""
    hx, d = r.hx, r.d
    if d:
        pts = [(hx + d * 5.2, r.sh_y + 0.9), (hx - d * 2.0, r.sh_y + 2.6), (hx - d * 7.4, r.sh_y + 1.3)]
    else:
        sw = r.sh_w + 1.7
        pts = [(hx - sw, r.sh_y + 1.7), (hx - 3.0, r.sh_y + 2.8), (hx + 3.0, r.sh_y + 2.8), (hx + sw, r.sh_y + 1.7)]
    cel(draw, Limb(pts, [1.05] * len(pts), cap=True, cap0=True), BONE, sh=(0.0, 0.5), lw=0.6)
    if r.front:
        x, y = hx, r.sh_y + 3.2
        cel(draw, Ell(x, y, 2.5, 2.5), BONE, sh=(0.5, 0.5), lw=0.7)
        gem(draw, x, y, 1.6, WISP)


def _arm(r, draw, side, pts, ang=90.0, spread=1.0, claw=True):
    """A sleeve widening to its mouth, a broken shackle of pale metal on the wrist, and the claw
    hanging out of it: a pale hand of three pointed fingers, as one shape, pointing along `ang`
    (90 is down the screen)."""
    s, e, w, h = pts
    near = r.near(side)
    fx, fy = w[0] - e[0], w[1] - e[1]
    ln = math.hypot(fx, fy) or 1.0
    mouth = (w[0] + fx / ln * 0.8, w[1] + fy / ln * 0.8)
    cel(draw, Limb([s, e, mouth], [2.2, 2.5, 3.0], cap=False), CLOAK if near else shade(CLOAK, 0.6), sh=(0.8, 0.4))
    cel(draw, Limb([(w[0] - fx / ln * 0.6, w[1] - fy / ln * 0.6), mouth], [3.0, 3.2], cap=False),
        BONE if near else shade(BONE, 0.6), sh=(0.0, 0.5), lw=0.6)
    if not claw:
        return
    col = HANDS if near else shade(HANDS, 0.6)
    a = math.radians(ang)
    ux, uy = math.cos(a), math.sin(a)           # along the fingers
    px, py = -uy, ux                            # across the palm
    parts = [Ell(h[0], h[1], 2.4, 2.1)]
    for k in (-1, 0, 1):
        bx, by = h[0] + px * k * 1.5 + ux * 0.6, h[1] + py * k * 1.5 + uy * 0.6
        fa = a + math.radians(k * 16.0 * spread)
        ln2 = 4.2 - abs(k) * 0.7
        parts.append(Poly([(bx - px * 0.95, by - py * 0.95), (bx + px * 0.95, by + py * 0.95),
                           (bx + math.cos(fa) * ln2, by + math.sin(fa) * ln2)]))
    blob(draw, parts, col, sh=(0.5, 0.5), line_color=ink(CLOAK), lw=0.8)


def _soul(draw, x, y, flick, k=1.0):
    """A soul: a small flame of ghost light with a hot heart, in a halo of its own."""
    glow(draw, x, y - 1.0 * k, 5.2 * k, WISP, 0.75)
    cel(draw, Poly([(x - 2.8 * k, y), (x - 1.6 * k, y - 3.2 * k), (x + flick, y - 6.8 * k), (x + 1.8 * k, y - 3.0 * k),
                    (x + 2.8 * k, y), (x, y + 2.8 * k)]), WISP, sh=(0.8, 0.8), tone=shade(WISP, 0.8))
    Ell(x, y - 0.3 * k, 1.5 * k, 1.7 * k).draw(draw, fill=GLOW)
    Ell(x - 0.3 * k, y - 0.6 * k, 0.7 * k, 0.8 * k).draw(draw, fill=(255, 255, 255))


def _souls(r, draw, near, thrown=None):
    """Two souls at its waist, one either side, the far one drawn before the body and the near
    one after it: circling it as it drifts, bobbing by turns as it hangs in the air. `thrown` is
    the one an attack has taken (in a claw, or gone)."""
    p = r.pose
    if p.kind == "walk":
        a = r.frame * math.pi / 2.0 + 0.6
    else:
        a = 0.6 + 0.1 * p.t
    flick = [0.0, 0.9, 0.0, -0.9][_tick(r) % 4] if not r.act else 0.6
    for k in (0, 1):
        if k == thrown:
            continue
        ang = a + k * math.pi
        if (math.sin(ang) > 0) == near:
            bob = (1 - 2 * k) * (p.t - 1) * 0.9 if p.idle else 0.0
            _soul(draw, r.cx + math.cos(ang) * 15.0, r.base_y - 10.4 + math.sin(ang) * 2.0 + bob,
                  flick if k == 0 else -flick)


def _eyes(r, draw, k=1.0):
    e1, e2, ey, _, _ = face_anchor(r)
    d = r.d
    pairs = ((-1, e1), (1, e2)) if not d else ((-d, e1), (d, e2))
    for side, ex in pairs:
        w = (1.0 if (not d or side == -d) else 0.7) * k
        x = ex + d * 0.6
        glow(draw, x, ey - 0.3, (2.2 + 0.4 * r.pose.t) * k, GLOW, 0.34 * k)
        # slanted almonds, inner corners low: a glare, not a stare
        Poly([(x - side * 2.2 * w, ey + 0.2 * k), (x - side * 0.4 * w, ey - 1.6 * k), (x + side * 2.0 * w, ey - 1.9 * k),
              (x + side * 1.4 * w, ey + 0.9 * k), (x - side * 0.8 * w, ey + 1.4 * k)]).draw(draw, fill=GLOW)
        Ell(x + side * 0.2, ey - 0.3, 0.8 * w, 0.7 * k).draw(draw, fill=(255, 255, 255))


def _hood_back(r, draw):
    """The back of the hood: ridged down its seam from the point to the nape,
    the plane away from the light a tone darker."""
    hx, hy = r.hx, r.head_cy
    shape = hood_shape(r, PEAK)
    seam = [(hx, hy - 21.0), (hx + 0.5, hy - 10.0), (hx + 0.2, hy), (hx - 0.3, hy + 8.0), (hx, r.sh_y + 3.0)]
    plane = Poly(seam + [(hx + 30, r.sh_y + 3.0), (hx + 30, hy - 21.0)])
    clipped(draw, shape, lambda l: plane.draw(l, fill=shade(CLOAK, 0.75)))
    shape.draw(draw, fill=None, outline=ink(CLOAK), width=1.0)


def draw_wraith(draw, ox, oy, direction, frame):
    p = pose()                                           # it draws every pose itself
    # it hangs in the air: up with the breath, up as it gathers a soul, down into the throw
    bob = [0, -1, -2, -1][frame] - RISE - 0.8 * p.breath - (1.2 if p.ready else 0.0) + (0.8 if p.strike else 0.0)
    r = rig(ox, oy, direction, frame, bob=bob, step=0, main=0)
    d, cx = r.d, r.cx
    lift = [0.0, 0.6, 1.2, 0.6][frame]
    c = d if d else (1 if r.back else -1)               # the claw it throws with: its right, the near one in profile
    o = -c
    thrown = None
    if p.acting:
        thrown = 0 if (d or c) > 0 else 1               # the soul on that side is the one it throws

    # both claws held out in front: head-on at the chest, in profile ahead of it
    # (the far one further, so the two show); from behind the body hides them
    reach = {side: (0.7 if not d or r.near(side) else 1.15) for side in (-1, 1)}
    arms = {side: (arm_pts(r, side, reach[side], lift), 90.0 + (d * 12.0 if d else -side * 6.0), 1.0)
            for side in (-1, 1)}
    soul_at = flash_at = None
    if p.ready:
        if d:
            # drawn back behind it, the soul in the claw; the far claw points the prey out
            arms[c] = (arm_to(r, c, cx - d * 5.0, r.sh_y + 8.4), 90.0 + d * 50.0, 1.0)
            arms[o] = (arm_pts(r, o, 1.6, 1.0), 90.0 - d * 60.0, 1.0)
            soul_at = (cx - d * 11.0, r.sh_y + 6.0)
        else:
            arms[c] = (arm_to(r, c, cx + c * 14.6, r.sh_y - 0.6), -90.0, 1.3)
            soul_at = (cx + c * 15.4, r.sh_y - 6.6)
    elif p.strike:
        if d:
            arms[c] = (arm_to(r, c, cx + d * 10.6, r.sh_y + 5.4), 90.0 - d * 90.0, 2.2)
            flash_at = (cx + d * 16.6, r.sh_y + 5.2)
        elif r.back:
            arms[c] = (arm_to(r, c, cx + c * 15.6, r.sh_y - 6.4), -90.0 + c * 28.0, 2.2)
            flash_at = (cx + c * 16.6, r.sh_y - 11.0)
        else:
            arms[c] = (arm_to(r, c, cx + c * 2.6, r.sh_y + 8.8), 90.0, 2.4)
            arms[o] = (arm_to(r, o, cx + o * 11.4, r.sh_y + 4.2), 90.0 + o * -40.0, 1.4)
            flash_at = (cx + c * 2.4, r.sh_y + 15.0)

    def arm(side, claw=True):
        pts, ang, spread = arms[side]
        _arm(r, draw, side, pts, ang, spread, claw)

    _souls(r, draw, near=False, thrown=thrown)
    if d:
        arm(o)
    elif r.back:
        arm(o, claw=False)
        if not p.acting:
            arm(c, claw=False)
    _cloak(r, draw)
    if r.front:
        for side in (-1, 1):
            if not (p.acting and (side == c or p.strike)):
                arm(side, claw=False)                   # the upper arms are under the mantle
    _mantle(r, draw)
    if r.front:
        for side in (-1, 1):
            if p.acting and (side == c or p.strike):
                arm(side)
            else:
                pts, ang, spread = arms[side]
                _arm(r, draw, side, (pts[1], pts[1], pts[2], pts[3]), ang, spread)      # the forearm and the claw
    elif r.back:
        if p.acting:
            arm(c)
    else:
        arm(c)
    rig_hood(r, draw, CLOAK, dark=VOID, peak=PEAK)
    if r.back:
        _hood_back(r, draw)
    else:
        cel(draw, hood_opening(r), VOID, sh=None, line=False)
        _eyes(r, draw, 1.3 if p.strike else 1.0)
    _collar(r, draw)
    _souls(r, draw, near=True, thrown=thrown)
    if soul_at is not None:
        _soul(draw, soul_at[0], soul_at[1], 0.8 * (c if not d else -d), 1.4)
    if flash_at is not None:
        glow(draw, flash_at[0], flash_at[1], 8.0, WISP, 0.8)
        burst(draw, flash_at[0], flash_at[1], 8.2 if r.front else 7.2, GLOW, points=6, rot=15.0, strength=1.0)


def main():
    generate_character("wraith", draw_func=draw_wraith)


if __name__ == "__main__":
    main()
